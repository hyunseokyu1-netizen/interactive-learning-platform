# 1단계: 선형회귀 밑바닥 구현 (numpy만 사용)
import numpy as np


def fit_linear(X: np.ndarray, y: np.ndarray) -> tuple[np.ndarray, float]:
    """정규방정식으로 선형회귀를 학습해 (w, b)를 반환한다.

    X: (n, d), y: (n,)  →  w: (d,), b: float
    """
    # TODO:
    # 1) X에 1로 채운 열을 붙여 X_aug를 만든다 (np.column_stack)
    # 2) np.linalg.solve(X_aug.T @ X_aug, X_aug.T @ y)로 w_aug를 구한다
    # 3) w_aug[:-1]이 w, w_aug[-1]이 b
    ...


def predict(X: np.ndarray, w: np.ndarray, b: float) -> np.ndarray:
    """y_hat = X @ w + b"""
    ...  # TODO


def mse(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """평균 제곱 오차"""
    ...  # TODO


# 자가 테스트 (채점 시에는 실행되지 않습니다)
if __name__ == "__main__":
    rng = np.random.default_rng(0)
    X = rng.normal(size=(200, 2))
    y = X @ np.array([2.0, -1.0]) + 0.5 + 0.05 * rng.normal(size=200)

    w, b = fit_linear(X, y)
    print(f"w = {w}  (목표: [2, -1])")
    print(f"b = {b:.3f}  (목표: 0.5)")
    print(f"MSE = {mse(y, predict(X, w, b)):.5f}  (0.0025 근처면 정상)")
