# 3단계 정답 풀이
import torch
import torch.nn as nn


class TinyClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1 = nn.Linear(2, 16)
        self.layer2 = nn.Linear(16, 2)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        h = torch.relu(self.layer1(x))
        return self.layer2(h)


if __name__ == "__main__":
    torch.manual_seed(7)

    n = 200
    class0 = torch.randn(n, 2) + torch.tensor([-2.0, 0.0])
    class1 = torch.randn(n, 2) + torch.tensor([2.0, 0.0])
    X = torch.cat([class0, class1])
    y = torch.cat([torch.zeros(n, dtype=torch.long), torch.ones(n, dtype=torch.long)])

    model = TinyClassifier()
    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.Adam(model.parameters(), lr=0.05)

    loss_history = []
    for epoch in range(150):
        logits = model(X)
        loss = loss_fn(logits, y)

        optimizer.zero_grad()
        loss.backward()
        optimizer.step()

        loss_history.append(loss.item())
        if epoch % 50 == 0:
            print(f"epoch {epoch:3d}: loss={loss.item():.4f}")

    with torch.no_grad():
        accuracy = (model(X).argmax(dim=1) == y).float().mean()

    print(f"\n정확도: {accuracy:.3f}")
    torch.save(
        {
            "state_dict": model.state_dict(),
            "accuracy": float(accuracy),
            "loss_history": loss_history,
        },
        "classifier.pt",
    )
    print("classifier.pt 저장 완료!")
