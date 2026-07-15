# 3단계: 유사도 학습 및 모델 저장

마지막 단계입니다. 2단계의 `MusicEmbedder`를 **"같은 곡은 가깝게, 다른 곡은 멀게"**
학습시키고, 학습된 가중치를 `.pt` 파일로 저장합니다. 이 파일은 이후 쿠버네티스
배포 실습(Phase 5)에서 서빙할 모델이 됩니다.

## 준비된 파일

| 파일 | 내용 |
| --- | --- |
| `tokens.pt` | 1단계에서 통과한 여러분의 토큰화 결과 |
| `duplicate_pairs.csv` | 같은 곡 쌍의 track_id 정답지 800쌍 (`track_id_a,track_id_b`) |
| `music_metadata.csv` | 원본 메타데이터 |

## 핵심 개념

### CosineEmbeddingLoss

두 벡터와 레이블 `y`를 받아, `y=1`(같은 곡)이면 코사인 유사도를 1로,
`y=-1`(다른 곡)이면 margin 이하로 낮추도록 학습시키는 손실 함수입니다.

```python
loss_fn = nn.CosineEmbeddingLoss(margin=0.2)
loss = loss_fn(emb_a, emb_b, y)   # y: 1(양성) 또는 -1(음성)
```

### 음성 쌍(Negative Pair)이 꼭 필요한 이유

양성 쌍만 학습하면 모델은 **모든 곡을 같은 벡터로** 뭉개버리는 지름길을 배웁니다.
배치마다 무작위로 고른 다른 곡을 음성 쌍(`y=-1`)으로 함께 넣어 주세요.

### 패딩(Padding)으로 배치 만들기

길이가 다른 시퀀스들을 한 텐서로 묶으려면 가장 긴 길이에 맞춰 0을 채웁니다.

```python
def pad(batch: list[list[int]]) -> torch.Tensor:
    max_len = max(len(s) for s in batch)
    return torch.tensor([s + [0] * (max_len - len(s)) for s in batch])
```

## 할 일

1. `tokens.pt`와 `duplicate_pairs.csv`를 로드하고, track_id → 행 인덱스 맵을 만드세요.
2. 2단계의 `MusicEmbedder` 클래스를 그대로 가져와 `vocab_size = len(vocab) + 1`
   (0번 패딩 몫)로 생성하세요. `embed_dim`은 64를 권장합니다.
3. 에포크마다: 양성 쌍 배치 + 무작위 음성 쌍으로 loss를 계산해 역전파하고,
   **에포크 평균 loss를 `loss_history` 리스트에 기록**하세요. (3~5 에포크면 충분)
4. 아래 형식으로 저장하세요.

```python
torch.save(
    {
        "state_dict": model.state_dict(),
        "loss_history": loss_history,   # 에포크별 평균 loss
        "vocab_size": vocab_size,
        "embed_dim": embed_dim,
    },
    "music_embedder.pt",
)
```

## 채점 기준

- `music_embedder.pt`가 위 4개의 키를 갖고, state_dict가 `MusicEmbedder`에 로드되는가
- `loss_history`가 2개 이상이며 **마지막 loss < 첫 loss** (학습이 실제로 진행됐는가)
- 학습된 모델에서 **중복 쌍 평균 유사도 ≥ 0.6**, **중복 쌍과 무작위 쌍의 유사도 차이 ≥ 0.2**

> ⏱ 샌드박스 제한(CPU 30초) 안에서 충분히 학습됩니다. 에포크를 너무 늘리지 마세요.
