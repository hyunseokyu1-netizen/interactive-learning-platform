# 2단계 정답 풀이
import torch

torch.manual_seed(42)

x_data = torch.linspace(-2, 2, 100)
y_data = 3 * x_data - 2 + 0.1 * torch.randn(100)

w = torch.zeros(1, requires_grad=True)
b = torch.zeros(1, requires_grad=True)

lr = 0.1
loss_history = []

for step in range(200):
    pred = w * x_data + b
    loss = ((pred - y_data) ** 2).mean()

    loss.backward()

    with torch.no_grad():
        w -= lr * w.grad
        b -= lr * b.grad

    w.grad.zero_()
    b.grad.zero_()

    loss_history.append(loss.item())
    if step % 50 == 0:
        print(f"step {step:3d}: loss={loss.item():.4f}, w={w.item():.3f}, b={b.item():.3f}")

print(f"\n최종: w={w.item():.3f} (목표 3), b={b.item():.3f} (목표 -2)")

torch.save(
    {"w": w.detach(), "b": b.detach(), "loss_history": loss_history},
    "linear_fit.pt",
)
print("linear_fit.pt 저장 완료!")
