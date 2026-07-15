"""5단계 채점: serve.py의 FastAPI 앱을 TestClient로 검증."""

import json
import os
import re
import sys


def fail(*feedback: str) -> None:
    json.dump(
        {"passed": False, "feedback": list(feedback)},
        open("grade_result.json", "w", encoding="utf-8"),
        ensure_ascii=False,
    )
    print("채점 결과: 불합격")
    sys.exit(0)


import numpy as np  # noqa: E402

sys.path.insert(0, os.getcwd())

try:
    import serve
except Exception as e:
    fail(f"serve.py를 import하는 중 오류가 발생했습니다: {type(e).__name__}: {e}")

app = getattr(serve, "app", None)
if app is None:
    fail("serve.py에 FastAPI 인스턴스 `app`이 없습니다.")

from fastapi.testclient import TestClient  # noqa: E402

# 서버 오류를 예외 대신 500 응답으로 받아 사용자에게 피드백을 준다
client = TestClient(app, raise_server_exceptions=False)

# 1) /health
response = client.get("/health")
if response.status_code != 200 or response.json().get("status") != "ok":
    fail(
        f"GET /health가 기대와 다릅니다: {response.status_code} {response.text[:100]}",
        '기대: 200, {"status": "ok"}',
    )
print("✓ GET /health 확인")

# 2) 참조 구현으로 기대 유사도 계산
weight = np.load("embedding.npz")["weight"]
vocab = json.loads(open("vocab.json", encoding="utf-8").read())


def ref_embed(title: str, artist: str) -> np.ndarray:
    tokens = re.sub(r"[^a-z0-9가-힣]+", " ", (title + " " + artist).lower()).split()
    ids = [vocab[t] for t in tokens if t in vocab]
    if not ids:
        return np.zeros(weight.shape[1])
    return weight[ids].mean(axis=0)


def ref_similarity(a: dict, b: dict) -> float:
    va, vb = ref_embed(**a), ref_embed(**b)
    denom = float(np.linalg.norm(va) * np.linalg.norm(vb))
    return float(va @ vb / denom) if denom else 0.0


CASES = [
    # (song_a, song_b, 설명)
    (
        {"title": "the midnight dream", "artist": "luna park"},
        {"title": "THE MIDNIGHT DREAM (remastered)", "artist": "luna park"},
        "표기만 다른 같은 곡",
    ),
    (
        {"title": "storm of heart", "artist": "aria kim"},
        {"title": "neon star memory", "artist": "dj ruby"},
        "전혀 다른 두 곡",
    ),
    (
        {"title": "golden river", "artist": "max stone"},
        {"title": "golden river", "artist": "max stone"},
        "완전히 동일한 곡",
    ),
    (
        {"title": "???", "artist": "!!!"},
        {"title": "storm of heart", "artist": "aria kim"},
        "vocab에 없는 토큰만 있는 곡 (영벡터 → 유사도 0)",
    ),
    (
        {"title": "storm of heart zzzxqvnew", "artist": "aria kim"},
        {"title": "storm of heart", "artist": "aria kim"},
        "vocab에 없는 신규 토큰이 섞인 곡 (건너뛰어야 함)",
    ),
]

for song_a, song_b, description in CASES:
    expected = ref_similarity(song_a, song_b)
    response = client.post("/similarity", json={"song_a": song_a, "song_b": song_b})
    if response.status_code != 200:
        fail(
            f"POST /similarity가 {response.status_code}를 반환했습니다 ({description}).",
            f"응답: {response.text[:200]}",
        )
    body = response.json()
    got = body.get("similarity")
    if not isinstance(got, (int, float)):
        fail(f"응답에 숫자 similarity 필드가 없습니다: {body}")
    if abs(got - expected) > 1e-4:
        fail(
            f"유사도가 기대와 다릅니다 ({description}).",
            f"기대: {expected:.4f}, 결과: {got:.4f}",
            "토큰화 규칙(1단계와 동일), vocab에 없는 토큰 건너뛰기, "
            "평균/코사인 계산을 확인하세요.",
        )
    if body.get("duplicate") != (expected >= 0.8):
        fail(
            f"duplicate 판정이 틀렸습니다 ({description}): "
            f"유사도 {expected:.4f} → 기대 {expected >= 0.8}, 결과 {body.get('duplicate')}",
            "duplicate는 유사도 0.8 이상일 때 true입니다.",
        )
    print(f"✓ {description}: similarity={got:.4f}, duplicate={body.get('duplicate')}")

json.dump(
    {
        "passed": True,
        "feedback": [
            "서빙 API 완성! 이제 🐳 빌드 버튼으로 이미지를 만들어 클러스터에 배포하세요.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
