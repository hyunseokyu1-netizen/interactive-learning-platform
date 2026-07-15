# 2단계 정답 풀이
import numpy as np


def sigmoid(z: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-z))


def fit_logistic(
    X: np.ndarray, y: np.ndarray, lr: float = 0.5, steps: int = 500
) -> tuple[np.ndarray, float]:
    w = np.zeros(X.shape[1])
    b = 0.0
    for _ in range(steps):
        p = sigmoid(X @ w + b)
        w -= lr * X.T @ (p - y) / len(y)
        b -= lr * np.mean(p - y)
    return w, b


def predict_labels(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    return (sigmoid(X @ w + b) >= 0.5).astype(int)


if __name__ == "__main__":
    rng = np.random.default_rng(1)
    n = 200
    X = np.vstack([rng.normal(-1.5, 1, (n, 2)), rng.normal(1.5, 1, (n, 2))])
    y = np.array([0] * n + [1] * n)

    w, b = fit_logistic(X, y)
    acc = (predict_labels(X, w, b) == y).mean()
    print(f"sigmoid(0) = {sigmoid(np.array([0.0]))[0]}")
    print(f"정확도: {acc:.3f}")
