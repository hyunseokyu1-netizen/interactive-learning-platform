"""ml-basics 2단계 채점: 로지스틱 회귀 구현 검증."""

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

for name in ("sigmoid", "fit_logistic", "predict_labels"):
    if not callable(getattr(main, name, None)):
        fail(f"{name} 함수를 찾을 수 없습니다.")

z = np.array([-2.0, 0.0, 3.0])
got = np.asarray(main.sigmoid(z), dtype=float)
ref = 1 / (1 + np.exp(-z))
if got.shape != ref.shape or not np.allclose(got, ref, atol=1e-6):
    fail(f"sigmoid가 참조와 다릅니다: sigmoid({z.tolist()}) = {np.round(got, 4).tolist()}, 기대 {np.round(ref, 4).tolist()}")
print("✓ sigmoid 일치")

rng = np.random.default_rng(20260714)
n = 250
X = np.vstack([rng.normal(-1.5, 1, (n, 2)), rng.normal(1.5, 1, (n, 2))])
y = np.array([0] * n + [1] * n)
perm = rng.permutation(len(y))
X, y = X[perm], y[perm]

try:
    w, b = main.fit_logistic(X, y)
    labels = np.asarray(main.predict_labels(X, w, float(b))).ravel()
except Exception as e:
    fail(f"학습/예측 실행 중 오류: {type(e).__name__}: {e}")

if set(np.unique(labels)) - {0, 1}:
    fail(f"predict_labels는 0/1 레이블을 반환해야 합니다. 발견된 값: {np.unique(labels)[:5]}")

accuracy = float((labels == y).mean())
if accuracy < 0.9:
    fail(
        f"분류 정확도 {accuracy:.3f} < 기준 0.9.",
        "기울기 부호(빼기 방향)와 X.T @ (p - y) / n 수식을 확인하세요.",
    )
print(f"✓ 정확도 {accuracy:.3f}")

json.dump(
    {"passed": True, "feedback": [f"로지스틱 회귀 완성! 정확도 {accuracy:.1%}. 다음은 KNN입니다."]},
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
