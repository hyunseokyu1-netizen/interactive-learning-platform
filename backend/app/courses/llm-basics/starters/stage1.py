# 1단계: 토큰화와 바이그램 통계
import csv

import torch

# ① 음악 제목 로드 (CSV 순서 그대로)
titles = [row["title"] for row in csv.DictReader(open("music_metadata.csv", encoding="utf-8"))]
print(f"제목 {len(titles)}개 로드. 예시: {titles[:3]}")

# ② 문자 vocab: '.'(시작/끝 토큰)이 0, 나머지 문자는 정렬 순서로 1부터
stoi: dict[str, int] = {}
# TODO:
# chars = sorted(set("".join(titles)))
# stoi = {".": 0} 에서 시작해 chars에 1부터 번호 부여

V = len(stoi)
print(f"vocab 크기: {V}")

# ③ 바이그램 카운트: counts[i][j] = 문자 i 다음에 j가 나온 횟수
counts = torch.zeros(V, V, dtype=torch.long)
# TODO: 각 제목을 "." + title + "." 로 감싸고,
#       zip(seq, seq[1:])로 인접 문자쌍을 세세요

# ④ 저장
torch.save({"stoi": stoi, "counts": counts}, "bigram.pt")
print("bigram.pt 저장 완료!")

# 재미로: 't' 다음에 가장 자주 오는 문자 5개
if V > 0 and "t" in stoi:
    top = counts[stoi["t"]].topk(5)
    itos = {i: ch for ch, i in stoi.items()}
    print("'t' 다음에 자주 오는 문자:", [(itos[i.item()], c.item()) for c, i in zip(*top)])
