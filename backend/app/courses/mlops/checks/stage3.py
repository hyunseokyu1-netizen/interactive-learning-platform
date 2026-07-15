"""3단계 채점: 학습된 임베딩 모델의 중복 판별 성능 검증."""

import csv
import json
import os
import random
import sys


def fail(*feedback: str) -> None:
    json.dump(
        {"passed": False, "feedback": list(feedback)},
        open("grade_result.json", "w", encoding="utf-8"),
        ensure_ascii=False,
    )
    print("채점 결과: 불합격")
    sys.exit(0)


import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

sys.path.insert(0, os.getcwd())

try:
    saved = torch.load("music_embedder.pt", weights_only=True)
except FileNotFoundError:
    fail("music_embedder.pt 파일이 없습니다. 지문의 저장 형식대로 저장했는지 확인하세요.")
except Exception as e:
    fail(f"music_embedder.pt를 열 수 없습니다: {e}")

missing = [
    k for k in ("state_dict", "loss_history", "vocab_size", "embed_dim") if k not in saved
]
if missing:
    fail(f"music_embedder.pt에 키가 없습니다: {missing}. 지문의 저장 형식을 확인하세요.")

loss_history = saved["loss_history"]
if not isinstance(loss_history, (list, tuple)) or len(loss_history) < 2:
    fail("loss_history에는 에포크별 평균 loss가 2개 이상 기록되어야 합니다.")
if not loss_history[-1] < loss_history[0]:
    fail(
        f"loss가 줄지 않았습니다: {loss_history[0]:.4f} → {loss_history[-1]:.4f}.",
        "역전파(optimizer.zero_grad → backward → step)가 제대로 도는지 확인하세요.",
    )
print(f"✓ loss 감소 확인: {loss_history[0]:.4f} → {loss_history[-1]:.4f}")

try:
    import main

    model = main.MusicEmbedder(saved["vocab_size"], saved["embed_dim"])
    model.load_state_dict(saved["state_dict"])
    model.eval()
except Exception as e:
    fail(f"모델을 복원할 수 없습니다: {type(e).__name__}: {e}")
print("✓ state_dict 로드 성공")

tokens = torch.load("tokens.pt", weights_only=True)
sequences, track_ids = tokens["sequences"], tokens["track_ids"]
row_index = {tid: i for i, tid in enumerate(track_ids)}

with open("duplicate_pairs.csv", encoding="utf-8") as f:
    dup_pairs = [
        (row_index[r["track_id_a"]], row_index[r["track_id_b"]])
        for r in csv.DictReader(f)
    ]


def pad(batch: list[list[int]]) -> torch.Tensor:
    max_len = max(len(s) for s in batch)
    return torch.tensor([s + [0] * (max_len - len(s)) for s in batch])


def mean_similarity(pairs: list[tuple[int, int]]) -> float:
    sims = []
    with torch.no_grad():
        for i in range(0, len(pairs), 128):
            chunk = pairs[i : i + 128]
            emb_a = model(pad([sequences[a] for a, _ in chunk]))
            emb_b = model(pad([sequences[b] for _, b in chunk]))
            sims.append(F.cosine_similarity(emb_a, emb_b))
    return torch.cat(sims).mean().item()


rng = random.Random(20260713)
sample_dups = rng.sample(dup_pairs, 300)
dup_set = set(dup_pairs)
random_pairs = []
while len(random_pairs) < 300:
    a, b = rng.randrange(len(sequences)), rng.randrange(len(sequences))
    if a != b and (a, b) not in dup_set and (b, a) not in dup_set:
        random_pairs.append((a, b))

dup_mean = mean_similarity(sample_dups)
rand_mean = mean_similarity(random_pairs)
print(f"중복 쌍 평균 유사도: {dup_mean:.3f} | 무작위 쌍 평균 유사도: {rand_mean:.3f}")

if dup_mean < 0.6:
    fail(
        f"중복 쌍 평균 유사도가 {dup_mean:.3f}로 기준(0.6)에 못 미칩니다.",
        "양성 쌍(y=1) 학습이 충분한지, 에포크·학습률을 확인하세요.",
    )
if dup_mean - rand_mean < 0.2:
    fail(
        f"중복 쌍({dup_mean:.3f})과 무작위 쌍({rand_mean:.3f})의 유사도 차이가 "
        f"{dup_mean - rand_mean:.3f}로 기준(0.2)에 못 미칩니다.",
        "음성 쌍(y=-1)을 함께 학습해 서로 다른 곡을 밀어내야 합니다.",
    )

json.dump(
    {
        "passed": True,
        "feedback": [
            f"학습 성공! 중복 쌍 유사도 {dup_mean:.3f}, 무작위 쌍 {rand_mean:.3f}.",
            "music_embedder.pt가 저장되어 Phase 5 서빙 실습에서 사용됩니다.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
