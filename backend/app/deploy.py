"""Phase 5 배포 파이프라인: 서빙 자산 변환 → 이미지 빌드 → K3s 주입 → 배포 검증.

서빙 컨테이너는 torch 없이 numpy만으로 추론한다 — 학습 프레임워크를 통째로
담으면 이미지가 2GB를 넘지만, 임베딩 행렬만 npz로 추출하면 수백 MB로 줄어든다.
"""

import asyncio
import json
import shutil
import tempfile
from pathlib import Path

from .k8s_sandbox import K8sSandboxError, _docker, container_name

IMAGE_TAG = "music-embedder:v1"
BUILD_TIMEOUT_SECONDS = 900

DOCKERFILE = """\
FROM python:3.12-slim

WORKDIR /app

# 의존성 레이어를 먼저 만들어 재빌드 시 캐시를 활용한다
RUN pip install --no-cache-dir fastapi uvicorn numpy

COPY embedding.npz vocab.json serve.py ./

EXPOSE 8080
CMD ["uvicorn", "serve:app", "--host", "0.0.0.0", "--port", "8080"]
"""


def ensure_serving_assets(storage: Path) -> None:
    """music_embedder.pt에서 embedding.npz(가중치)와 vocab.json을 추출한다."""
    model_file = storage / "music_embedder.pt"
    npz_file = storage / "embedding.npz"
    vocab_file = storage / "vocab.json"

    if (
        npz_file.exists()
        and vocab_file.exists()
        and npz_file.stat().st_mtime >= model_file.stat().st_mtime
    ):
        return

    import numpy as np
    import torch

    saved = torch.load(model_file, weights_only=True)
    # state_dict에서 임베딩 행렬(2차원, vocab_size 행)을 찾는다
    weight = None
    for tensor in saved["state_dict"].values():
        if tensor.dim() == 2 and tensor.shape[0] == saved["vocab_size"]:
            weight = tensor
            break
    if weight is None:
        raise K8sSandboxError(
            "모델에서 임베딩 행렬을 찾지 못했습니다. 3단계를 다시 통과해 주세요."
        )
    np.savez(npz_file, weight=weight.numpy())

    tokens = torch.load(storage / "tokens.pt", weights_only=True)
    vocab_file.write_text(json.dumps(tokens["vocab"], ensure_ascii=False))


async def _stream(cmd: list[str], on_output, timeout: float, stdin_file=None) -> int:
    """서브프로세스 출력을 실시간 스트리밍하고 exit code를 반환한다."""
    process = await asyncio.create_subprocess_exec(
        *cmd,
        stdin=stdin_file,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.STDOUT,
    )

    async def pump() -> None:
        while True:
            chunk = await process.stdout.read(4096)
            if not chunk:
                break
            await on_output(chunk.decode("utf-8", errors="replace"))

    try:
        await asyncio.wait_for(asyncio.gather(pump(), process.wait()), timeout=timeout)
    except asyncio.TimeoutError:
        process.kill()
        raise K8sSandboxError(f"명령이 {timeout}초 안에 끝나지 않았습니다: {cmd[0]}")
    return process.returncode


async def build_and_import(session_id: str, storage: Path, on_output) -> None:
    """serve.py + 서빙 자산으로 이미지를 빌드하고 K3s containerd에 주입한다."""
    serve_file = storage / "serve.py"
    if not serve_file.exists():
        raise K8sSandboxError("serve.py가 없습니다. 먼저 5단계 채점을 통과하세요.")
    if not (storage / "music_embedder.pt").exists():
        raise K8sSandboxError("music_embedder.pt가 없습니다. 먼저 3단계를 통과하세요.")

    ensure_serving_assets(storage)

    name = container_name(session_id)
    code, _ = await _docker("inspect", "--format", "{{.State.Status}}", name)
    if code != 0:
        raise K8sSandboxError(
            "K3s 클러스터가 없습니다. 먼저 K8s 터미널에 접속해 클러스터를 만드세요."
        )

    with tempfile.TemporaryDirectory(prefix="build_") as context:
        ctx = Path(context)
        (ctx / "Dockerfile").write_text(DOCKERFILE, encoding="utf-8")
        for asset in ("serve.py", "embedding.npz", "vocab.json"):
            shutil.copy(storage / asset, ctx / asset)

        await on_output(f"[1/2] 이미지 빌드: {IMAGE_TAG}\n")
        code = await _stream(
            ["docker", "build", "-t", IMAGE_TAG, str(ctx)],
            on_output,
            timeout=BUILD_TIMEOUT_SECONDS,
        )
        if code != 0:
            raise K8sSandboxError("이미지 빌드에 실패했습니다. 위 로그를 확인하세요.")

    await on_output("\n[2/2] K3s 클러스터에 이미지 주입 중... (수십 초 소요)\n")
    with tempfile.TemporaryDirectory(prefix="imgsave_") as tmp:
        tar_file = Path(tmp) / "image.tar"
        code = await _stream(
            ["docker", "save", "-o", str(tar_file), IMAGE_TAG],
            on_output,
            timeout=BUILD_TIMEOUT_SECONDS,
        )
        if code != 0:
            raise K8sSandboxError("이미지 내보내기(docker save)에 실패했습니다.")
        with open(tar_file, "rb") as f:
            code = await _stream(
                ["docker", "exec", "-i", name, "ctr", "-n", "k8s.io", "images", "import", "-"],
                on_output,
                timeout=BUILD_TIMEOUT_SECONDS,
                stdin_file=f,
            )
        if code != 0:
            raise K8sSandboxError("이미지를 클러스터에 주입하지 못했습니다. 위 로그를 확인하세요.")

    await on_output(
        f"\n✔ 완료! 이제 K8s 터미널에서 {IMAGE_TAG} 이미지로 배포할 수 있습니다.\n"
        "  (deployment.yaml에 imagePullPolicy: Never를 잊지 마세요)\n"
    )


async def verify_deployment(session_id: str) -> dict:
    """클러스터의 배포 상태와 서빙 API 응답을 검증한다."""
    name = container_name(session_id)
    checks: list[dict] = []

    def check(label: str, ok: bool, detail: str = "") -> bool:
        checks.append({"label": label, "ok": ok, "detail": detail})
        return ok

    # 1) music-embedder:v1 이미지를 쓰는 Ready 디플로이먼트 찾기
    code, out = await _docker(
        "exec", name, "kubectl", "get", "deployments", "-o", "json", timeout=30
    )
    if code != 0:
        check("클러스터 연결", False, out[:200])
        return {"ok": False, "checks": checks}

    deployment = None
    for item in json.loads(out).get("items", []):
        images = [
            c.get("image", "")
            for c in item["spec"]["template"]["spec"].get("containers", [])
        ]
        if IMAGE_TAG in images:
            deployment = item
            break
    if not check(
        f"{IMAGE_TAG} 이미지를 사용하는 Deployment",
        deployment is not None,
        "" if deployment else "kubectl apply -f deployment.yaml을 실행했는지 확인하세요.",
    ):
        return {"ok": False, "checks": checks}

    ready = deployment["status"].get("readyReplicas", 0)
    wanted = deployment["spec"].get("replicas", 1)
    pods_ok = ready >= wanted and ready > 0
    if not check(
        f"파드 준비 상태 ({ready}/{wanted})",
        pods_ok,
        ""
        if pods_ok
        else "kubectl get pods로 파드 상태를 확인하세요. ImagePullBackOff라면 imagePullPolicy: Never가 빠진 것입니다.",
    ):
        return {"ok": False, "checks": checks}

    # 2) 해당 파드를 가리키는 Service 찾기
    selector = deployment["spec"]["selector"].get("matchLabels", {})
    code, out = await _docker(
        "exec", name, "kubectl", "get", "services", "-o", "json", timeout=30
    )
    service = None
    for item in json.loads(out).get("items", []):
        svc_selector = item["spec"].get("selector") or {}
        if svc_selector and all(selector.get(k) == v for k, v in svc_selector.items()):
            service = item
            break
    if not check(
        "Deployment를 가리키는 Service",
        service is not None,
        "" if service else "kubectl apply -f service.yaml을 실행했는지 확인하세요.",
    ):
        return {"ok": False, "checks": checks}

    # 3) 로드밸런서(또는 ClusterIP)로 실제 API 호출
    spec = service["spec"]
    port = spec["ports"][0]["port"]
    lb_ingress = (service["status"].get("loadBalancer") or {}).get("ingress") or []
    ip = lb_ingress[0]["ip"] if lb_ingress else spec.get("clusterIP")
    base = f"http://{ip}:{port}"
    check(f"서비스 주소 확인 ({spec.get('type')}, {base})", bool(ip))

    code, out = await _docker(
        "exec", name, "wget", "-qO-", "--timeout=10", f"{base}/health", timeout=30
    )
    if not check(
        "GET /health 응답",
        code == 0 and "ok" in out,
        out[:200] if code != 0 else "",
    ):
        return {"ok": False, "checks": checks}

    payload = json.dumps(
        {
            "song_a": {"title": "the midnight dream", "artist": "luna park"},
            "song_b": {"title": "THE MIDNIGHT DREAM (remastered)", "artist": "luna park"},
        }
    )
    code, out = await _docker(
        "exec", name, "wget", "-qO-", "--timeout=10",
        "--header", "Content-Type: application/json",
        "--post-data", payload,
        f"{base}/similarity",
        timeout=30,
    )
    similarity = None
    if code == 0:
        try:
            similarity = json.loads(out).get("similarity")
        except (json.JSONDecodeError, AttributeError):
            pass
    check(
        "POST /similarity 응답",
        isinstance(similarity, (int, float)),
        f"응답: {out[:200]}" if similarity is None else f"similarity={similarity:.3f}",
    )

    return {"ok": all(c["ok"] for c in checks), "checks": checks}
