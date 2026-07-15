# 1단계 정답 풀이
import csv

import torch

titles = [row["title"] for row in csv.DictReader(open("music_metadata.csv", encoding="utf-8"))]
print(f"제목 {len(titles)}개 로드. 예시: {titles[:3]}")

chars = sorted(set("".join(titles)))
stoi = {".": 0}
for i, ch in enumerate(chars):
    stoi[ch] = i + 1

V = len(stoi)
print(f"vocab 크기: {V}")

counts = torch.zeros(V, V, dtype=torch.long)
for title in titles:
    seq = "." + title + "."
    for a, b in zip(seq, seq[1:]):
        counts[stoi[a], stoi[b]] += 1

torch.save({"stoi": stoi, "counts": counts}, "bigram.pt")
print("bigram.pt 저장 완료!")

top = counts[stoi["t"]].topk(5)
itos = {i: ch for ch, i in stoi.items()}
print("'t' 다음에 자주 오는 문자:", [(itos[i.item()], c.item()) for c, i in zip(*top)])
