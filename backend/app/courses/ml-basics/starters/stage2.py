# 2단계: 로지스틱 회귀 분류 (numpy만 사용)
import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    """σ(z) = 1 / (1 + e^(-z))"""
    ...  # TODO


def fit_logistic(
    X: np.ndarray, y: np.ndarray, lr: float = 0.5, steps: int = 500
) -> tuple[np.ndarray, float]:
    """경사하강법으로 로지스틱 회귀를 학습해 (w, b)를 반환한다.

    X: (n, d), y: (n,) 0 또는 1
    """
    w = np.zeros(X.shape[1])
    b = 0.0
    for _ in range(steps):
        # TODO:
        # p = sigmoid(X @ w + b)
        # w -= lr * X.T @ (p - y) / len(y)
        # b -= lr * np.mean(p - y)
        ...
    return w, b


def predict_labels(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    """확률 0.5 이상이면 1, 아니면 0"""
    ...  # TODO (힌트: (sigmoid(...) >= 0.5).astype(int))


# 자가 테스트 (채점 시에는 실행되지 않습니다)
if __name__ == "__main__":
    rng = np.random.default_rng(1)
    n = 200
    X = np.vstack([rng.normal(-1.5, 1, (n, 2)), rng.normal(1.5, 1, (n, 2))])
    y = np.array([0] * n + [1] * n)

    w, b = fit_logistic(X, y)
    acc = (predict_labels(X, w, b) == y).mean()
    print(f"sigmoid(0) = {sigmoid(np.array([0.0]))[0]}  (0.5여야 정상)")
    print(f"정확도: {acc:.3f}  (0.9 이상이면 정상)")
