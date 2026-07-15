# 5단계: 모델 서빙 API (serve.py)
# 이 파일은 컨테이너에서 `uvicorn serve:app`으로 실행됩니다 — torch 없이 numpy만!
import json
import re

import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Music Duplicate Detector")

# ① 서빙 자산 로드 (모듈 최상위에서 한 번만)
weight = np.load("embedding.npz")["weight"]  # (vocab_size, D), 0번 행은 패딩
vocab: dict[str, int] = json.loads(open("vocab.json", encoding="utf-8").read())


def tokenize(text: str) -> list[str]:
    """1단계와 동일한 정규화 규칙."""
    return re.sub(r"[^a-z0-9가-힣]+", " ", text.lower()).split()


def embed(title: str, artist: str) -> np.ndarray:
    """곡 하나를 임베딩 벡터로. vocab에 없는 토큰은 건너뛴다."""
    # TODO: tokenize(title + " " + artist)의 각 토큰을 vocab에서 찾아
    #       weight의 해당 행들을 평균하세요.
    #       유효한 토큰이 하나도 없으면 np.zeros(weight.shape[1]) 반환.
    ...


class Song(BaseModel):
    title: str
    artist: str


class SongPair(BaseModel):
    song_a: Song
    song_b: Song


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/similarity")
def similarity(pair: SongPair):
    # TODO: 두 곡을 embed()한 뒤 코사인 유사도를 계산하세요.
    #       분모(노름의 곱)가 0이면 유사도는 0.0.
    #       반환: {"similarity": float, "duplicate": 유사도 >= 0.8}
    ...


# 자가 테스트 (▶ 실행 시에만 동작, 컨테이너에서는 실행되지 않습니다)
if __name__ == "__main__":
    from fastapi.testclient import TestClient

    client = TestClient(app)
    print(client.get("/health").json())

    response = client.post(
        "/similarity",
        json={
            "song_a": {"title": "the midnight dream", "artist": "luna park"},
            "song_b": {"title": "THE MIDNIGHT DREAM (remastered)", "artist": "luna park"},
        },
    )
    print(response.json())  # 같은 곡의 변형 → 높은 유사도가 나와야 합니다
