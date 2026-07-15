# 3단계: 미니 언어모델 학습

마지막 단계입니다. 1단계의 "세기"를 **신경망의 학습**으로 대체하고, 학습된
모델로 **존재하지 않는 음악 제목을 생성**합니다. GPT와 구조 철학이 같은,
세상에서 가장 작은 언어모델입니다.

## 모델 구조 — 컨텍스트 3글자로 다음 글자 예측

```
입력: 직전 3글자의 id (B, 3)
  → Embedding(V, 16)     : 각 글자를 16차원 벡터로     (B, 3, 16)
  → flatten              : 세 벡터를 이어붙임          (B, 48)
  → Linear(48, 64) + tanh: 은닉층                     (B, 64)
  → Linear(64, V)        : 각 글자가 다음에 올 점수     (B, V)
```

바이그램(직전 1글자)보다 두 글자를 더 봅니다. 진짜 LLM은 이 컨텍스트가
수십만 토큰까지 늘어난 것뿐입니다.

## 학습 데이터 만들기

각 제목을 `...제목.`으로 감싸(시작 패딩 3개) 슬라이딩 윈도우로 자릅니다.

```python
# "...the." → ("...", t), ("..t", h), (".th", e), ("the", .)
for title in titles:
    seq = [0, 0, 0] + [stoi[ch] for ch in title] + [0]
    for i in range(len(seq) - 3):
        X.append(seq[i : i + 3]); y.append(seq[i + 3])
```

## 생성 — 학습의 역재생

`...`에서 시작해 모델의 확률 분포에서 **샘플링**하고, 창을 밀며 반복합니다.
`.`이 나오면 제목 완성.

```python
probs = F.softmax(model(context), dim=-1)
next_id = torch.multinomial(probs, num_samples=1)   # argmax가 아니라 샘플링!
```

> 💡 argmax만 쓰면 매번 똑같은 제목이 나옵니다. 샘플링이 "창의성"의 원천입니다.

## 할 일

1. `CharLM` 클래스 완성 (위 구조 그대로)
2. 처음 2,000개 제목으로 데이터셋 구성, 미니배치 300스텝 학습,
   `loss_history`에 스텝별 loss 기록
3. 제목 5개를 생성해 `generated` 리스트에 저장
4. `{"state_dict", "stoi", "loss_history", "generated"}`를 `lm.pt`로 저장

## 채점 기준

- `CharLM(V)`: 입력 `(B, 3)` → 출력 `(B, V)`, 역전파 확인
- loss가 유의미하게 감소했는가 (마지막 < 처음의 80%, 절대값 < 2.8)
- 생성된 제목 5개가 비어 있지 않고 vocab 문자로만 이루어졌는가
