# 1단계 정답 풀이
import csv
import re

import torch

rows = list(csv.DictReader(open("music_metadata.csv", encoding="utf-8")))
print(f"로드된 행 수: {len(rows)}")


def tokenize(text: str) -> list[str]:
    return re.sub(r"[^a-z0-9가-힣]+", " ", text.lower()).split()


vocab: dict[str, int] = {}
token_lists = []
for row in rows:
    tokens = tokenize(row["title"] + " " + row["artist"])
    token_lists.append(tokens)
    for token in tokens:
        if token not in vocab:
            vocab[token] = len(vocab) + 1

sequences = [[vocab[t] for t in tokens] for tokens in token_lists]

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
