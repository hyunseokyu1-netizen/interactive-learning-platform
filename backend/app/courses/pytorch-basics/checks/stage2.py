"""pytorch-basics 2단계 채점: 경사하강법으로 학습된 w, b 검증."""

import json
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

try:
    saved = torch.load("linear_fit.pt", weights_only=True)
except FileNotFoundError:
    fail("linear_fit.pt 파일이 없습니다. 저장 코드까지 실행됐는지 확인하세요.")
except Exception as e:
    fail(f"linear_fit.pt를 열 수 없습니다: {e}")

missing = [k for k in ("w", "b", "loss_history") if k not in saved]
if missing:
    fail(f"linear_fit.pt에 키가 없습니다: {missing}")

w, b = float(saved["w"]), float(saved["b"])
history = saved["loss_history"]

if not isinstance(history, (list, tuple)) or len(history) < 10:
    fail("loss_history에 스텝별 loss가 기록되지 않았습니다.")
if not history[-1] < history[0] * 0.1:
    fail(
        f"loss가 충분히 줄지 않았습니다: {history[0]:.4f} → {history[-1]:.4f}.",
        "파라미터 갱신(w -= lr * w.grad)과 grad.zero_() 호출을 확인하세요.",
    )
print(f"✓ loss 감소: {history[0]:.4f} → {history[-1]:.4f}")

if abs(w - 3) > 0.3 or abs(b + 2) > 0.3:
    fail(
        f"학습된 파라미터가 목표와 멉니다: w={w:.3f} (목표 3), b={b:.3f} (목표 -2).",
        "학습률과 갱신 방향(기울기의 반대 방향, 즉 빼기)을 확인하세요.",
    )
print(f"✓ w={w:.3f} ≈ 3, b={b:.3f} ≈ -2")

json.dump(
    {
        "passed": True,
        "feedback": [
            f"경사하강법으로 w={w:.3f}, b={b:.3f}를 찾았습니다! 다음은 진짜 신경망입니다."
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
