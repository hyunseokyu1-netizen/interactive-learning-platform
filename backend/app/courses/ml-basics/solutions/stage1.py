# 1단계 정답 풀이
import numpy as np


def fit_linear(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    X_aug = np.column_stack([X, np.ones(len(X))])
    w_aug = np.linalg.solve(X_aug.T @ X_aug, X_aug.T @ y)
    return w_aug[:-1], float(w_aug[-1])


def predict(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    return X @ w + b


def mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float(np.mean((y_true - y_pred) ** 2))


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 2))
    y = X @ np.array([2.0, -1.0]) + 0.5 + 0.05 * rng.normal(size=200)

    w, b = fit_linear(X, y)
    print(f"w = {w}  (목표: [2, -1])")
    print(f"b = {b:.3f}  (목표: 0.5)")
    print(f"MSE = {mse(y, predict(X, w, b)):.5f}")
