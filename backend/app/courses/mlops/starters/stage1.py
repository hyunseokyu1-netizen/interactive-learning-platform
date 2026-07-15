# 1단계: 데이터 전처리 및 토큰화
import csv
import re

import torch

# ① CSV 로드 (작업 디렉터리에 music_metadata.csv가 준비되어 있습니다)
rows = list(csv.DictReader(open("music_metadata.csv", encoding="utf-8")))
print(f"로드된 행 수: {len(rows)}")
print(f"첫 번째 행: {rows[0]}")


# ② 정규화 + 토큰화: 소문자 → 특수문자를 공백으로 → split
def tokenize(text: str) -> list[str]:
    # TODO: re.sub(r"[^a-z0-9가-힣]+", " ", ...) 를 이용해 완성하세요
    ...


# ③ 어휘 사전: 토큰 → 1부터 시작하는 고유 id (0은 패딩용으로 비워둡니다)
vocab: dict[str, int] = {}
token_lists = []
for row in rows:
    # TODO: title과 artist를 "title artist" 로 이어 붙여 tokenize 하세요
    tokens = ...
    token_lists.append(tokens)
    # TODO: 처음 보는 토큰이면 vocab에 새 id(len(vocab) + 1)를 부여하세요

# ④ 시퀀스 인코딩: 각 행의 토큰들을 id 리스트로
sequences = []  # TODO: token_lists를 vocab을 이용해 list[list[int]]로 변환

# ⑤ 저장
torch.save(
    {
        "track_ids": [row["track_id"] for row in rows],
        "vocab": vocab,
        "sequences": sequences,
    },
    "tokens.pt",
)
print(f"어휘 사전 크기: {len(vocab)}")
print("tokens.pt 저장 완료!")
