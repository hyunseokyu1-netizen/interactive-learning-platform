"""ml-basics 1단계 채점: 선형회귀 구현을 참조 구현과 비교."""

import json
import os
import sys


def fail(*feedback: str) -> None:
    json.dump(
        {"passed": False, "feedback": list(feedback)},
        open("grade_result.json", "w", encoding="utf-8"),
        ensure_ascii=False,
    )
    print("채점 결과: 불합격")
    sys.exit(0)


import numpy as np  # noqa: E402

sys.path.insert(0, os.getcwd())

try:
    import main
except Exception as e:
    fail(f"제출 코드를 import하는 중 오류: {type(e).__name__}: {e}")

for name in ("fit_linear", "predict", "mse"):
    if not callable(getattr(main, name, None)):
        fail(f"{name} 함수를 찾을 수 없습니다.")

rng = np.random.default_rng(20260714)
X = rng.normal(size=(300, 2))
true_w, true_b = np.array([2.0, -1.0]), 0.5
y = X @ true_w + true_b + 0.05 * rng.normal(size=300)

try:
    w, b = main.fit_linear(X, y)
except Exception as e:
    fail(f"fit_linear 실행 중 오류: {type(e).__name__}: {e}")

w = np.asarray(w, dtype=float).ravel()
if w.shape != (2,):
    fail(f"w의 형태가 다릅니다: 기대 (2,), 결과 {w.shape}. 절편은 b로 분리해 반환하세요.")
if not (np.allclose(w, true_w, atol=0.1) and abs(float(b) - true_b) < 0.1):
    fail(
        f"학습된 파라미터가 정답과 멉니다: w={np.round(w, 3)}, b={float(b):.3f}",
        "기대: w≈[2, -1], b≈0.5. 정규방정식 X_aug 구성과 solve 인자를 확인하세요.",
    )
print(f"✓ fit_linear: w={np.round(w, 3)}, b={float(b):.3f}")

pred = np.asarray(main.predict(X, w, float(b)), dtype=float).ravel()
ref_pred = X @ w + float(b)
if pred.shape != ref_pred.shape or not np.allclose(pred, ref_pred, atol=1e-6):
    fail("predict 결과가 X @ w + b와 다릅니다.")
print("✓ predict 일치")

got_mse = float(main.mse(y, ref_pred))
ref_mse = float(np.mean((y - ref_pred) ** 2))
if abs(got_mse - ref_mse) > 1e-6:
    fail(f"mse 결과가 다릅니다: 기대 {ref_mse:.6f}, 결과 {got_mse:.6f}")
print(f"✓ mse = {got_mse:.6f}")

json.dump(
    {"passed": True, "feedback": ["정규방정식 선형회귀 완성! 다음은 분류 문제입니다."]},
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
