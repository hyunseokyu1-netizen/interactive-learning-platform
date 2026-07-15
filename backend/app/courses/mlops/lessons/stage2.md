# 2단계: Embedding 신경망 정의

이제 토큰 id 시퀀스를 **고정 길이 벡터 하나**로 요약하는 신경망을 만듭니다.
곡 하나 = 벡터 하나가 되면, 두 벡터의 코사인 유사도로 "같은 곡인지"를 잴 수 있습니다.

## 핵심 개념

### nn.Embedding — 학습 가능한 룩업 테이블

`nn.Embedding(vocab_size, embed_dim)`은 `(vocab_size × embed_dim)` 크기의 행렬입니다.
토큰 id를 넣으면 해당 행(벡터)을 돌려주고, 이 벡터들은 **학습을 통해 갱신**됩니다.

```python
emb = nn.Embedding(100, 64, padding_idx=0)
x = torch.tensor([[3, 17, 42]])   # (batch=1, length=3)
emb(x).shape                      # → (1, 3, 64)
```

`padding_idx=0`을 주면 0번(패딩) 벡터는 항상 0으로 고정되어 학습되지 않습니다.

### 평균 풀링(Mean Pooling) — 단, 패딩은 빼고!

시퀀스의 토큰 벡터들을 평균 내면 곡 전체를 나타내는 벡터가 됩니다.
그런데 배치에는 길이를 맞추려 채운 **패딩(0)이 섞여 있으므로, 패딩 위치를
제외하고 평균**해야 합니다. 그렇지 않으면 패딩이 많은 짧은 곡의 벡터가 왜곡됩니다.

```python
mask = (x != 0).unsqueeze(-1).float()   # (B, L, 1) 패딩이 아니면 1
summed = (vectors * mask).sum(dim=1)    # 실제 토큰 벡터만 합산
count = mask.sum(dim=1).clamp(min=1)    # 실제 토큰 개수 (0 나눗셈 방지)
mean = summed / count                   # (B, D)
```

## 할 일

아래 명세에 맞는 `MusicEmbedder` 클래스를 정의하세요.

- 클래스명: `MusicEmbedder` (`nn.Module` 상속)
- 생성자: `__init__(self, vocab_size, embed_dim)` — `padding_idx=0`인 `nn.Embedding` 포함
- `forward(self, x)`: `(B, L)` LongTensor → **패딩 제외 평균 풀링** → `(B, embed_dim)` 반환

작성 후 **▶ 실행**으로 자가 테스트 출력을 확인하고 **✓ 채점**하세요.

## 채점 기준

- `MusicEmbedder(100, 32)`에 `(4, 12)` 입력 → `(4, 32)` 출력이 나오는가
- 모델 안에 `nn.Embedding`이 있고, 역전파 시 embedding 가중치에 grad가 흐르는가
- `[5, 7, 3]`과 `[5, 7, 3, 0, 0, 0]`(패딩 추가)의 출력이 같은가 — **패딩 마스킹 검증**

> 💡 `if __name__ == "__main__":` 아래의 자가 테스트는 채점 시 다시 실행되지 않습니다.
> 클래스 정의는 반드시 그 바깥(모듈 최상위)에 두세요.
