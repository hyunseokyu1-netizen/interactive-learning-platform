# 3단계: 첫 신경망 분류기

2단계의 직선 하나로는 곡선 경계를 그릴 수 없습니다. **은닉층 + 비선형 활성화
함수(ReLU)**를 쌓으면 신경망은 어떤 모양의 경계든 배울 수 있게 됩니다.

## 핵심 개념

### nn.Module로 모델 정의

```python
class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.layer1 = nn.Linear(2, 16)   # 입력 2차원 → 은닉 16차원
        self.layer2 = nn.Linear(16, 2)   # 은닉 → 클래스 2개 점수(logit)

    def forward(self, x):
        h = torch.relu(self.layer1(x))   # 비선형성이 핵심!
        return self.layer2(h)
```

### 분류 학습의 3종 세트

```python
loss_fn = nn.CrossEntropyLoss()                      # logit + 정답 레이블 → loss
optimizer = torch.optim.Adam(model.parameters(), lr=0.05)

optimizer.zero_grad(); loss.backward(); optimizer.step()   # 2단계의 수동 갱신을 대신함
```

### 정확도 평가

```python
pred_labels = logits.argmax(dim=1)          # 점수가 큰 클래스 선택
accuracy = (pred_labels == y).float().mean()
```

## 할 일

두 개의 가우시안 덩어리(클래스 0/1) 400개 점이 주어집니다.

1. `TinyClassifier` 클래스 완성: `Linear(2→16) → ReLU → Linear(16→2)`
2. CrossEntropyLoss + Adam으로 150 에포크 학습, 에포크별 loss를 `loss_history`에 기록
3. 학습 데이터 정확도 계산
4. `{"state_dict", "accuracy", "loss_history"}`를 `classifier.pt`로 저장

## 채점 기준

- `TinyClassifier(입력 (8,2)) → 출력 (8,2)`, 역전파 시 grad가 흐르는가
- 정확도 ≥ 0.85, loss가 실제로 감소했는가

> 💡 클래스 정의는 `if __name__ == "__main__":` **바깥**(모듈 최상위)에 두세요.
> 채점기가 import해서 검사합니다.
