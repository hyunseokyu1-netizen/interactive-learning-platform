# 3단계 정답 풀이
import csv
import random

import torch
import torch.nn as nn


class MusicEmbedder(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        vectors = self.embedding(x)
        mask = (x != 0).unsqueeze(-1).float()
        summed = (vectors * mask).sum(dim=1)
        count = mask.sum(dim=1).clamp(min=1)
        return summed / count


def pad(batch: list[list[int]]) -> torch.Tensor:
    max_len = max(len(s) for s in batch)
    return torch.tensor([s + [0] * (max_len - len(s)) for s in batch])


if __name__ == "__main__":
    random.seed(0)
    torch.manual_seed(0)

    data = torch.load("tokens.pt")
    vocab, sequences, track_ids = data["vocab"], data["sequences"], data["track_ids"]
    row_index = {tid: i for i, tid in enumerate(track_ids)}

    with open("duplicate_pairs.csv", encoding="utf-8") as f:
        pairs = [
            (row_index[r["track_id_a"]], row_index[r["track_id_b"]])
            for r in csv.DictReader(f)
        ]
    print(f"양성(중복) 쌍: {len(pairs)}개")

    vocab_size = len(vocab) + 1
    embed_dim = 64
    model = MusicEmbedder(vocab_size, embed_dim)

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
            emb_neg = model(
                pad([sequences[random.randrange(len(sequences))] for _ in chunk])
            )

            ones = torch.ones(len(chunk))
            loss = loss_fn(emb_a, emb_b, ones) + loss_fn(emb_a, emb_neg, -ones)

            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            total += loss.item()
            n_batches += 1

        avg = total / n_batches
        loss_history.append(avg)
        print(f"epoch {epoch + 1}: loss = {avg:.4f}")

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
