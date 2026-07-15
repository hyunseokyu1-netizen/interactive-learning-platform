# 2단계: autograd와 경사하강법 — y = 3x - 2 를 찾아라
import torch

torch.manual_seed(42)

# 학습 데이터: y = 3x - 2 + 노이즈 (수정하지 마세요)
x_data = torch.linspace(-2, 2, 100)
y_data = 3 * x_data - 2 + 0.1 * torch.randn(100)

# ① 학습할 파라미터 (requires_grad=True 필수)
w = torch.zeros(1, requires_grad=True)
b = torch.zeros(1, requires_grad=True)

lr = 0.1
loss_history = []

for step in range(200):
    # ② 예측과 MSE loss
    pred = ...  # TODO: w * x_data + b
    loss = ...  # TODO: ((pred - y_data) ** 2).mean()

    # ③ 역전파
    loss.backward()

    # ④ 경사하강법 갱신 (no_grad 안에서!)
    with torch.no_grad():
        ...  # TODO: w -= lr * w.grad,  b -= lr * b.grad

    # ⑤ 기울기 초기화 (안 하면 누적됩니다)
    ...  # TODO: w.grad.zero_(), b.grad.zero_()

    loss_history.append(loss.item())
    if step % 50 == 0:
        print(f"step {step:3d}: loss={loss.item():.4f}, w={w.item():.3f}, b={b.item():.3f}")

print(f"\n최종: w={w.item():.3f} (목표 3), b={b.item():.3f} (목표 -2)")

torch.save(
    {"w": w.detach(), "b": b.detach(), "loss_history": loss_history},
    "linear_fit.pt",
)
print("linear_fit.pt 저장 완료!")
