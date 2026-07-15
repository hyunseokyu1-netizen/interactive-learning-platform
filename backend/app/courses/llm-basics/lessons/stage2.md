# 2단계: 어텐션 메커니즘 구현

바이그램은 딱 한 글자 앞만 봅니다. 트랜스포머의 **어텐션(attention)**은
"지금까지의 **모든** 토큰 중 어디를 얼마나 참고할지"를 배웁니다.
GPT의 G(generative)를 가능하게 하는 핵심 부품입니다.

## 수식 — 이게 전부입니다

```
Attention(Q, K, V) = softmax(QKᵀ / √d) V
```

- **Q**(query): "내가 찾는 것" — shape `(L, d)`
- **K**(key): "각 토큰이 가진 것의 색인" — shape `(L, d)`
- **V**(value): "실제로 가져올 내용" — shape `(L, d)`
- `QKᵀ`: 모든 쌍의 유사도 점수 `(L, L)`
- `/ √d`: 차원이 클수록 점수가 커지는 것을 보정 (스케일링)
- `softmax`: 점수를 합이 1인 가중치로
- `... V`: 가중 평균으로 내용을 섞어 가져옴

## 인과 마스크 (Causal Mask)

언어모델은 **미래를 봐선 안 됩니다**. i번째 토큰은 0~i번째까지만 참고하도록,
미래 위치의 점수를 softmax 전에 `-inf`로 막습니다.

```python
mask = torch.triu(torch.ones(L, L, dtype=torch.bool), diagonal=1)  # 위삼각 True
scores = scores.masked_fill(mask, float("-inf"))
```

`-inf`는 softmax를 지나면 정확히 0이 됩니다 — "그쪽은 아예 안 본다".

## 할 일

`scaled_dot_product_attention(Q, K, V, causal=False)`를 완성하세요.

1. `scores = Q @ K.T / sqrt(d)` — d는 `Q.shape[-1]`
2. `causal=True`면 위삼각(미래) 위치를 `-inf`로 마스킹
3. `weights = softmax(scores, dim=-1)`
4. `weights @ V`와 `weights`를 함께 반환

## 채점 기준

- 출력이 PyTorch 내장 참조 구현과 일치하는가 (causal 켜고/끄고 모두)
- 어텐션 가중치의 각 행 합이 1인가, causal일 때 위삼각이 0인가
