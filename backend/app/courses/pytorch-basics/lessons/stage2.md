# 2단계: autograd와 경사하강법

딥러닝 "학습"의 정체는 단순합니다: **오차(loss)를 파라미터로 미분해서,
오차가 줄어드는 방향으로 파라미터를 조금씩 옮기는 것**. PyTorch의
autograd가 그 미분을 자동으로 해줍니다.

## 핵심 개념

### requires_grad와 backward()

```python
w = torch.zeros(1, requires_grad=True)   # "이 텐서로 미분할 거야"
loss = ((w * x - y) ** 2).mean()
loss.backward()                          # 미분 실행
w.grad                                   # d(loss)/d(w) 값이 여기 담긴다
```

### 경사하강법 한 스텝

```python
with torch.no_grad():          # 갱신 자체는 미분 추적에서 제외
    w -= lr * w.grad           # 기울기 반대 방향으로 이동
w.grad.zero_()                 # 다음 스텝을 위해 기울기 초기화 (누적되므로 필수!)
```

`zero_()`를 빼먹으면 기울기가 계속 더해져 학습이 폭주합니다 — 가장 흔한 실수입니다.

## 할 일

`y = 3x - 2`에 노이즈를 섞은 데이터가 주어집니다. 파라미터 `w`, `b`를
경사하강법으로 학습해 원래 기울기 3과 절편 -2를 찾아내세요.

1. `pred = w * x_data + b`로 예측
2. `loss = ((pred - y_data) ** 2).mean()` (MSE)
3. `backward()` → `no_grad()` 안에서 `w`, `b` 갱신 → `grad.zero_()`
4. 매 스텝의 `loss.item()`을 `loss_history`에 기록
5. `{"w", "b", "loss_history"}`를 `linear_fit.pt`로 저장

## 채점 기준

- 학습된 `w`가 3에, `b`가 -2에 충분히 가까운가 (오차 0.3 이내)
- `loss_history`가 실제로 감소했는가 (마지막 loss < 첫 loss의 10%)
