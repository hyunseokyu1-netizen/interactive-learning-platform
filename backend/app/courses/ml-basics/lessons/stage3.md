# 3단계: KNN과 모델 평가

**KNN(K-Nearest Neighbors)**은 학습이라는 게 없는 게으른(lazy) 알고리즘입니다.
새 점이 오면 그냥 **가장 가까운 K개의 이웃에게 투표**를 시킵니다. 단순하지만
"모델 평가를 왜 학습에 안 쓴 데이터로 해야 하는가"를 배우기에 최고의 재료입니다.

## 핵심 개념

### 유클리드 거리 행렬 — 반복문 없이

테스트 점 m개와 학습 점 n개 사이의 모든 거리를 브로드캐스팅으로 한 번에:

```python
# X_test: (m, d), X_train: (n, d)
diff = X_test[:, None, :] - X_train[None, :, :]   # (m, n, d)
dist = np.sqrt((diff ** 2).sum(axis=2))           # (m, n)
```

### K개 이웃의 다수결

```python
nearest = np.argsort(dist[i])[:k]        # 가장 가까운 k개의 인덱스
votes = y_train[nearest]
label = np.bincount(votes).argmax()      # 최빈값
```

### train/test 분리

학습에 쓴 데이터로 평가하면 성능이 부풀려집니다. 항상 **본 적 없는 데이터**로
평가해야 진짜 일반화 성능을 알 수 있습니다.

## 할 일

세 함수를 완성하세요.

1. `euclidean_distances(A, B)` — `(m, d) × (n, d) → (m, n)` 거리 행렬
2. `knn_predict(X_train, y_train, X_test, k)` — 다수결 예측 레이블 `(m,)`
3. `accuracy(y_true, y_pred)` — 정확도

## 채점 기준

- 거리 행렬이 참조 구현과 일치하는가
- 시드 고정 데이터에서 `k=5` 예측이 참조 구현과 **완전히** 일치하는가
- 테스트 정확도 ≥ 0.85
