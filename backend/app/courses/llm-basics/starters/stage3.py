# 3단계: 미니 언어모델 학습 — 음악 제목 생성기
import csv

import torch
import torch.nn as nn
import torch.nn.functional as F

CONTEXT = 3  # 직전 3글자를 보고 다음 글자를 예측


class CharLM(nn.Module):
    """(B, 3) 글자 id → (B, V) 다음 글자 점수"""

    def __init__(self, vocab_size: int, embed_dim: int = 16, hidden: int = 64):
        super().__init__()
        # TODO: nn.Embedding(vocab_size, embed_dim),
        #       nn.Linear(CONTEXT * embed_dim, hidden), nn.Linear(hidden, vocab_size)
        ...

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: embedding → view(B, -1)로 펼침 → tanh(은닉층) → 출력층
        ...


if __name__ == "__main__":
    torch.manual_seed(0)

    # ① 데이터 준비 (처음 2,000개 제목)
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

    # ② 학습: 미니배치 300스텝
    model = CharLM(V)
    optimizer = torch.optim.Adam(model.parameters(), lr=0.01)
    loss_history = []

    for step in range(300):
        idx = torch.randint(0, len(X), (256,))
        logits = model(X[idx])
        loss = F.cross_entropy(logits, y[idx])

        # TODO: zero_grad → backward → step
        ...

        loss_history.append(loss.item())
        if step % 100 == 0:
            print(f"step {step:3d}: loss={loss.item():.3f}")

    # ③ 제목 5개 생성 (빈 제목이 나오면 다시 뽑는다)
    generated = []
    while len(generated) < 5:
        context = [0] * CONTEXT
        out = []
        for _ in range(60):  # 안전 상한
            logits = model(torch.tensor([context]))
            probs = F.softmax(logits, dim=-1)
            # TODO: next_id = torch.multinomial(probs, num_samples=1).item()
            next_id = ...
            if next_id == 0:  # '.' = 제목 끝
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
