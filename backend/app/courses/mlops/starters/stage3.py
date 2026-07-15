# 3단계: 유사도 학습 및 모델 저장
import csv
import random

import torch
import torch.nn as nn


# ── 2단계에서 완성한 MusicEmbedder를 그대로 붙여넣으세요 ──
class MusicEmbedder(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int):
        super().__init__()
        # TODO
        ...

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO
        ...


def pad(batch: list[list[int]]) -> torch.Tensor:
    """길이가 다른 시퀀스들을 0으로 채워 (B, L) 텐서로 만든다."""
    max_len = max(len(s) for s in batch)
    return torch.tensor([s + [0] * (max_len - len(s)) for s in batch])


if __name__ == "__main__":
    random.seed(0)
    torch.manual_seed(0)

    # ① 1단계 산출물과 정답 쌍 로드
    data = torch.load("tokens.pt")
    vocab, sequences, track_ids = data["vocab"], data["sequences"], data["track_ids"]
    row_index = {tid: i for i, tid in enumerate(track_ids)}

    with open("duplicate_pairs.csv", encoding="utf-8") as f:
        pairs = [
            (row_index[r["track_id_a"]], row_index[r["track_id_b"]])
            for r in csv.DictReader(f)
        ]
    print(f"양성(중복) 쌍: {len(pairs)}개")

    # ② 모델 준비 (0번은 패딩이므로 vocab_size는 len(vocab) + 1)
    vocab_size = len(vocab) + 1
    embed_dim = 64
    model = MusicEmbedder(vocab_size, embed_dim)

    # ③ 학습 루프
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_fn = nn.CosineEmbeddingLoss(margin=0.2)
    loss_history = []

    for epoch in range(4):
        random.shuffle(pairs)
        total, n_batches = 0.0, 0
        for i in range(0, len(pairs), 64):
            chunk = pairs[i : i + 64]
            emb_a = model(pad([sequences[a] for a, _ in chunk]))
            emb_b = model(pad([sequences[b] for _, b in chunk]))
            # 음성 쌍: 무작위로 고른 다른 곡
            emb_neg = model(
                pad([sequences[random.randrange(len(sequences))] for _ in chunk])
            )

            ones = torch.ones(len(chunk))
            # TODO: 양성 loss(emb_a↔emb_b, y=1) + 음성 loss(emb_a↔emb_neg, y=-1)
            loss = ...

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total += loss.item()
            n_batches += 1

        avg = total / n_batches
        loss_history.append(avg)
        print(f"epoch {epoch + 1}: loss = {avg:.4f}")

    # ④ 저장
    torch.save(
        {
            "state_dict": model.state_dict(),
            "loss_history": loss_history,
            "vocab_size": vocab_size,
            "embed_dim": embed_dim,
        },
        "music_embedder.pt",
    )
    print("music_embedder.pt 저장 완료!")
