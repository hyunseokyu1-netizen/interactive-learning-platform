# 3단계: 첫 신경망 분류기
import torch
import torch.nn as nn


class TinyClassifier(nn.Module):
    """2차원 점 → 클래스 2개 logit"""

    def __init__(self):
        super().__init__()
        # TODO: nn.Linear(2, 16)과 nn.Linear(16, 2)를 정의하세요
        ...

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: layer1 → relu → layer2
        ...


if __name__ == "__main__":
    torch.manual_seed(7)

    # 데이터: 두 개의 가우시안 덩어리 (수정하지 마세요)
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

        # TODO: zero_grad → backward → step
        ...

        loss_history.append(loss.item())
        if epoch % 50 == 0:
            print(f"epoch {epoch:3d}: loss={loss.item():.4f}")

    # TODO: 정확도 계산 — argmax(dim=1)로 예측 레이블을 뽑아 y와 비교
    accuracy = ...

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
