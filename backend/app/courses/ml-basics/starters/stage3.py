# 3단계: KNN과 모델 평가 (numpy만 사용)
import numpy as np


def euclidean_distances(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    """(m, d)와 (n, d) 사이의 모든 유클리드 거리 → (m, n)"""
    # TODO: 브로드캐스팅 — A[:, None, :] - B[None, :, :]
    ...


def knn_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, k: int = 5
) -> np.ndarray:
    """각 테스트 점에 대해 가장 가까운 k개 이웃의 다수결 레이블을 반환한다."""
    dist = euclidean_distances(X_test, X_train)  # (m, n)
    labels = []
    for i in range(len(X_test)):
        # TODO:
        # nearest = np.argsort(dist[i])[:k]
        # 다수결: np.bincount(y_train[nearest]).argmax()
        ...
    return np.array(labels)


def accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    """맞힌 비율"""
    ...  # TODO


# 자가 테스트 (채점 시에는 실행되지 않습니다)
if __name__ == "__main__":
    rng = np.random.default_rng(2)
    n = 150
    X = np.vstack([rng.normal(-1.2, 1, (n, 2)), rng.normal(1.2, 1, (n, 2))])
    y = np.array([0] * n + [1] * n)

    # train/test 분리 — 평가는 반드시 안 본 데이터로!
    perm = rng.permutation(len(y))
    split = int(len(y) * 0.8)
    train_idx, test_idx = perm[:split], perm[split:]

    pred = knn_predict(X[train_idx], y[train_idx], X[test_idx], k=5)
    print(f"테스트 정확도: {accuracy(y[test_idx], pred):.3f}  (0.85 이상이면 정상)")
