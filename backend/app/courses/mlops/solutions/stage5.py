# 5단계 정답 풀이
import json
import re

import numpy as np
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Music Duplicate Detector")

weight = np.load("embedding.npz")["weight"]
vocab: dict[str, int] = json.loads(open("vocab.json", encoding="utf-8").read())


def tokenize(text: str) -> list[str]:
    return re.sub(r"[^a-z0-9가-힣]+", " ", text.lower()).split()


def embed(title: str, artist: str) -> np.ndarray:
    ids = [vocab[t] for t in tokenize(title + " " + artist) if t in vocab]
    if not ids:
        return np.zeros(weight.shape[1])
    return weight[ids].mean(axis=0)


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
    a = embed(pair.song_a.title, pair.song_a.artist)
    b = embed(pair.song_b.title, pair.song_b.artist)
    denom = float(np.linalg.norm(a) * np.linalg.norm(b))
    sim = float(a @ b / denom) if denom else 0.0
    return {"similarity": sim, "duplicate": sim >= 0.8}


if __name__ == "__main__":
    from fastapi.testclient import TestClient

    client = TestClient(app)
    print(client.get("/health").json())
