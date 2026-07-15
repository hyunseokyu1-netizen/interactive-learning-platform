"""ml-basics 3단계 채점: KNN 구현을 참조 구현과 비교."""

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

for name in ("euclidean_distances", "knn_predict", "accuracy"):
    if not callable(getattr(main, name, None)):
        fail(f"{name} 함수를 찾을 수 없습니다.")

rng = np.random.default_rng(20260714)
A, B = rng.normal(size=(4, 3)), rng.normal(size=(6, 3))
ref_dist = np.sqrt(((A[:, None, :] - B[None, :, :]) ** 2).sum(axis=2))
got_dist = np.asarray(main.euclidean_distances(A, B), dtype=float)
if got_dist.shape != (4, 6) or not np.allclose(got_dist, ref_dist, atol=1e-6):
    fail(
        f"euclidean_distances가 참조와 다릅니다 (형태 {got_dist.shape}, 기대 (4, 6)).",
        "제곱합은 마지막 축(axis=2)으로 접어야 합니다.",
    )
print("✓ 거리 행렬 일치")

n = 150
X = np.vstack([rng.normal(-1.2, 1, (n, 2)), rng.normal(1.2, 1, (n, 2))])
y = np.array([0] * n + [1] * n)
perm = rng.permutation(len(y))
split = int(len(y) * 0.8)
tr, te = perm[:split], perm[split:]


def ref_knn(X_train, y_train, X_test, k):
    dist = np.sqrt(((X_test[:, None, :] - X_train[None, :, :]) ** 2).sum(axis=2))
    return np.array(
        [np.bincount(y_train[np.argsort(dist[i])[:k]]).argmax() for i in range(len(X_test))]
    )


ref_pred = ref_knn(X[tr], y[tr], X[te], 5)
try:
    got_pred = np.asarray(main.knn_predict(X[tr], y[tr], X[te], k=5)).ravel()
except Exception as e:
    fail(f"knn_predict 실행 중 오류: {type(e).__name__}: {e}")

if got_pred.shape != ref_pred.shape or not np.array_equal(got_pred, ref_pred):
    diff = int((got_pred != ref_pred).sum()) if got_pred.shape == ref_pred.shape else -1
    fail(
        f"knn_predict가 참조 구현과 다릅니다 (불일치 {diff}개).",
        "argsort로 k개 이웃을 뽑고 bincount().argmax()로 다수결하세요.",
    )
print("✓ k=5 예측 완전 일치")

acc = float(main.accuracy(y[te], got_pred))
ref_acc = float((y[te] == ref_pred).mean())
if abs(acc - ref_acc) > 1e-9:
    fail(f"accuracy 계산이 다릅니다: 기대 {ref_acc:.4f}, 결과 {acc:.4f}")
if acc < 0.85:
    fail(f"테스트 정확도 {acc:.3f} < 기준 0.85")
print(f"✓ 테스트 정확도 {acc:.3f}")

json.dump(
    {
        "passed": True,
        "feedback": [
            f"KNN 완성! 테스트 정확도 {acc:.1%}.",
            "머신러닝 기초 코스 완주 🎓 이제 PyTorch 딥러닝 기초로 넘어가 보세요.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
