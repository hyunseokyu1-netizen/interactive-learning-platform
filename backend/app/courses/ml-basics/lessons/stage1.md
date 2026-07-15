# 1단계: 선형회귀 밑바닥 구현

**선형회귀**는 데이터에 가장 잘 맞는 직선(평면)을 찾는 것입니다:
`y ≈ Xw + b`. "가장 잘 맞는"의 기준은 **MSE**(평균 제곱 오차)입니다.

## 핵심 개념

### 절편 트릭 (bias trick)

X에 1로 채운 열을 붙이면 절편 b를 가중치 w에 흡수시킬 수 있습니다.

```python
X_aug = np.column_stack([X, np.ones(len(X))])   # (n, d) → (n, d+1)
# 이제 y ≈ X_aug @ w_aug  (w_aug의 마지막 원소가 절편)
```

### 정규방정식 (Normal Equation)

MSE를 미분해서 0이 되는 지점을 직접 풀면 닫힌 해가 나옵니다:

```
w = (XᵀX)⁻¹ Xᵀ y
```

```python
w_aug = np.linalg.solve(X_aug.T @ X_aug, X_aug.T @ y)
```

> 💡 `np.linalg.inv()`로 역행렬을 구해 곱하는 것보다 `solve()`가 수치적으로
> 안정적입니다. 실무에서도 역행렬은 거의 직접 구하지 않습니다.

## 할 일

세 함수를 완성하세요.

1. `fit_linear(X, y)` — 정규방정식으로 `(w, b)`를 반환 (w는 shape `(d,)`, b는 float)
2. `predict(X, w, b)` — `X @ w + b` 반환
3. `mse(y_true, y_pred)` — 평균 제곱 오차 반환

## 채점 기준

- 시드 고정 데이터(진짜 w=[2, -1], b=0.5)에서 학습된 파라미터가 정답에 가까운가
- `predict`와 `mse`가 참조 구현과 일치하는가
