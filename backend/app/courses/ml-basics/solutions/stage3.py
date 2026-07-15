# 3단계 정답 풀이
import numpy as np


def euclidean_distances(A: np.ndarray, B: np.ndarray) -> np.ndarray:
    diff = A[:, None, :] - B[None, :, :]
    return np.sqrt((diff**2).sum(axis=2))


def knn_predict(
    X_train: np.ndarray, y_train: np.ndarray, X_test: np.ndarray, k: int = 5
) -> np.ndarray:
    dist = euclidean_distances(X_test, X_train)
    labels = []
    for i in range(len(X_test)):
        nearest = np.argsort(dist[i])[:k]
        labels.append(np.bincount(y_train[nearest]).argmax())
    return np.array(labels)


def accuracy(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    return float((y_true == y_pred).mean())


if __name__ == "__main__":
    rng = np.random.default_rng(2)
    n = 150
    X = np.vstack([rng.normal(-1.2, 1, (n, 2)), rng.normal(1.2, 1, (n, 2))])
    y = np.array([0] * n + [1] * n)

    perm = rng.permutation(len(y))
    split = int(len(y) * 0.8)
    train_idx, test_idx = perm[:split], perm[split:]

    pred = knn_predict(X[train_idx], y[train_idx], X[test_idx], k=5)
    print(f"테스트 정확도: {accuracy(y[test_idx], pred):.3f}")
