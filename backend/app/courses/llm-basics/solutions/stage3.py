# 3단계 정답 풀이
import csv

import torch
import torch.nn as nn
import torch.nn.functional as F

CONTEXT = 3


class CharLM(nn.Module):
    def __init__(self, vocab_size: int, embed_dim: int = 16, hidden: int = 64):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim)
        self.fc1 = nn.Linear(CONTEXT * embed_dim, hidden)
        self.fc2 = nn.Linear(hidden, vocab_size)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        emb = self.embedding(x)               # (B, 3, E)
        flat = emb.view(x.shape[0], -1)       # (B, 3E)
        return self.fc2(torch.tanh(self.fc1(flat)))


if __name__ == "__main__":
    torch.manual_seed(0)

    titles = [r["title"] for r in csv.DictReader(open("music_metadata.csv", encoding="utf-8"))]
    titles = titles[:2000]
    chars = sorted(set("".join(titles)))
    stoi = {".": 0, **{ch: i + 1 for i, ch in enumerate(chars)}}
    itos = {i: ch for ch, i in stoi.items()}
    V = len(stoi)

    X, y = [], []
    for title in titles:
        seq = [0] * CONTEXT + [stoi[ch] for ch in title] + [0]
        for i in range(len(seq) - CONTEXT):
            X.append(seq[i : i + CONTEXT])
            y.append(seq[i + CONTEXT])
    X, y = torch.tensor(X), torch.tensor(y)
    print(f"학습 예제 {len(X):,}개, vocab {V}개")

    model = CharLM(V)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_history = []

    for step in range(300):
        idx = torch.randint(0, len(X), (256,))
        logits = model(X[idx])
        loss = F.cross_entropy(logits, y[idx])

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        loss_history.append(loss.item())
        if step % 100 == 0:
            print(f"step {step:3d}: loss={loss.item():.3f}")

    generated = []
    while len(generated) < 5:
        context = [0] * CONTEXT
        out = []
        for _ in range(60):
            logits = model(torch.tensor([context]))
            probs = F.softmax(logits, dim=-1)
            next_id = torch.multinomial(probs, num_samples=1).item()
            if next_id == 0:
                break
            out.append(itos[next_id])
            context = context[1:] + [next_id]
        if out:
            generated.append("".join(out))

    print("\n생성된 제목:")
    for g in generated:
        print(f"  🎵 {g}")

    torch.save(
        {"state_dict": model.state_dict(), "stoi": stoi,
         "loss_history": loss_history, "generated": generated},
        "lm.pt",
    )
    print("lm.pt 저장 완료!")
