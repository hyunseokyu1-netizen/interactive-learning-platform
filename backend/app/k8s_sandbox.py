"""유저별 격리 K3s 클러스터 컨테이너의 라이프사이클 관리.

docker CLI로 rancher/k3s 서버 컨테이너를 세션당 1개 기동한다.
컨테이너는 웹 새로고침·백엔드 재시작에도 유지되어 실습 상태가 보존된다
(plan.md 3-4 '스테이지 저장 및 복구'). 초기화는 reset()으로 명시적으로 수행.
"""

import asyncio
import logging

logger = logging.getLogger("uvicorn.error")

K3S_IMAGE = "rancher/k3s:v1.33.5-k3s1"
CONTAINER_PREFIX = "mlops-k3s"
READY_TIMEOUT_SECONDS = 180


class K8sSandboxError(RuntimeError):
    """사용자에게 그대로 보여줄 수 있는 한국어 메시지를 담는다."""


async def _docker(*args: str, timeout: float = 60) -> tuple[int, str]:
    """docker CLI 명령을 실행하고 (exit_code, 출력)을 반환한다."""
    try:
        process = await asyncio.create_subprocess_exec(
            "docker",
            *args,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )
    except FileNotFoundError:
        raise K8sSandboxError(
            "docker CLI를 찾을 수 없습니다. 컨테이너 런타임(Colima 등)을 설치하세요."
        )
    try:
        stdout, _ = await asyncio.wait_for(process.communicate(), timeout=timeout)
    except asyncio.TimeoutError:
        process.kill()
        raise K8sSandboxError(f"docker {' '.join(args[:2])} 명령이 {timeout}초 안에 끝나지 않았습니다.")
    return process.returncode, stdout.decode("utf-8", errors="replace").strip()


def container_name(session_id: str) -> str:
    # 세션 id는 영숫자·하이픈만 허용 (docker 이름 규칙 + 인젝션 방지)
    safe = "".join(c for c in session_id if c.isalnum() or c == "-") or "default"
    return f"{CONTAINER_PREFIX}-{safe}"


async def _container_state(name: str) -> str:
    """'running' | 'exited' 등 docker 상태 문자열, 없으면 'absent'."""
    code, out = await _docker("inspect", "--format", "{{.State.Status}}", name)
    return out if code == 0 else "absent"


async def _wait_until_ready(name: str) -> None:
    """K3s API 서버가 응답할 때까지 kubectl get nodes로 폴링한다."""
    deadline = asyncio.get_running_loop().time() + READY_TIMEOUT_SECONDS
    while True:
        code, out = await _docker("exec", name, "kubectl", "get", "nodes", "--no-headers")
        if code == 0 and " Ready" in f" {out}":
            return
        if asyncio.get_running_loop().time() > deadline:
            raise K8sSandboxError(
                f"K3s 클러스터가 {READY_TIMEOUT_SECONDS}초 안에 준비되지 않았습니다. "
                f"마지막 상태: {out[:200]}"
            )
        await asyncio.sleep(2)


async def ensure_cluster(session_id: str, on_status=None) -> str:
    """세션의 K3s 컨테이너가 Ready 상태가 되도록 보장하고 컨테이너 이름을 반환한다."""

    async def status(message: str) -> None:
        if on_status is not None:
            await on_status(message)

    code, _ = await _docker("info", "--format", "{{.ServerVersion}}", timeout=10)
    if code != 0:
        raise K8sSandboxError(
            "docker 데몬에 연결할 수 없습니다. `colima start`(또는 Docker Desktop)를 실행하세요."
        )

    name = container_name(session_id)
    state = await _container_state(name)

    if state == "running":
        pass
    elif state == "absent":
        await status("K3s 클러스터 컨테이너를 생성하는 중입니다... (최초 1회는 이미지 다운로드로 오래 걸립니다)")
        code, out = await _docker(
            "run", "-d",
            "--privileged",
            "--name", name,
            "--hostname", name,
            "-e", "K3S_KUBECONFIG_MODE=666",
            K3S_IMAGE,
            "server", "--disable", "traefik", "--snapshotter", "native",
            timeout=600,  # 이미지 pull 포함
        )
        if code != 0:
            raise K8sSandboxError(f"K3s 컨테이너 생성 실패: {out[:300]}")
    else:  # exited 등 → 재시작 (실습 상태 보존)
        await status("기존 K3s 클러스터를 다시 시작하는 중입니다...")
        code, out = await _docker("start", name)
        if code != 0:
            raise K8sSandboxError(f"K3s 컨테이너 재시작 실패: {out[:300]}")

    await status("쿠버네티스 API 서버가 준비될 때까지 기다리는 중입니다...")
    await _wait_until_ready(name)
    return name


async def reset_cluster(session_id: str) -> None:
    """컨테이너를 삭제해 클러스터를 초기 상태로 되돌린다."""
    name = container_name(session_id)
    code, out = await _docker("rm", "-f", name)
    if code != 0 and "No such container" not in out:
        raise K8sSandboxError(f"클러스터 초기화 실패: {out[:300]}")


# ── Docker 기초 실습용 dind(Docker-in-Docker) 환경 ──────────────

DIND_IMAGE = "docker:dind"
DIND_PREFIX = "mlops-dind"


def dind_container_name(session_id: str) -> str:
    safe = "".join(c for c in session_id if c.isalnum() or c == "-") or "default"
    return f"{DIND_PREFIX}-{safe}"


async def ensure_docker_env(session_id: str, on_status=None) -> str:
    """세션의 dind 컨테이너(내부에 독립 docker 데몬)를 보장하고 이름을 반환한다."""

    async def status(message: str) -> None:
        if on_status is not None:
            await on_status(message)

    code, _ = await _docker("info", "--format", "{{.ServerVersion}}", timeout=10)
    if code != 0:
        raise K8sSandboxError(
            "docker 데몬에 연결할 수 없습니다. `colima start`(또는 Docker Desktop)를 실행하세요."
        )

    name = dind_container_name(session_id)
    state = await _container_state(name)

    if state == "running":
        pass
    elif state == "absent":
        await status("Docker 실습 환경을 생성하는 중입니다... (최초 1회는 이미지 다운로드로 오래 걸립니다)")
        code, out = await _docker(
            "run", "-d",
            "--privileged",
            "--name", name,
            "--hostname", "docker-lab",
            "-e", "DOCKER_TLS_CERTDIR=",  # 로컬 실습이므로 TLS 비활성화
            DIND_IMAGE,
            timeout=600,  # 이미지 pull 포함
        )
        if code != 0:
            raise K8sSandboxError(f"Docker 실습 컨테이너 생성 실패: {out[:300]}")
    else:
        await status("기존 Docker 실습 환경을 다시 시작하는 중입니다...")
        code, out = await _docker("start", name)
        if code != 0:
            raise K8sSandboxError(f"Docker 실습 컨테이너 재시작 실패: {out[:300]}")

    await status("내부 Docker 데몬이 준비될 때까지 기다리는 중입니다...")
    deadline = asyncio.get_running_loop().time() + READY_TIMEOUT_SECONDS
    while True:
        code, out = await _docker("exec", name, "docker", "info", "--format", "{{.ServerVersion}}")
        if code == 0 and out.strip():
            return name
        if asyncio.get_running_loop().time() > deadline:
            raise K8sSandboxError(
                f"Docker 실습 데몬이 {READY_TIMEOUT_SECONDS}초 안에 준비되지 않았습니다. "
                f"마지막 상태: {out[:200]}"
            )
        await asyncio.sleep(2)


async def reset_docker_env(session_id: str) -> None:
    """dind 컨테이너를 삭제해 Docker 실습 환경을 초기화한다."""
    name = dind_container_name(session_id)
    code, out = await _docker("rm", "-f", name)
    if code != 0 and "No such container" not in out:
        raise K8sSandboxError(f"Docker 실습 환경 초기화 실패: {out[:300]}")
