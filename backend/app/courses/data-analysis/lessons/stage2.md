# 2단계: 전처리와 조인

현실 데이터는 지저분합니다. `THE MIDNIGHT DREAM (Remastered)`과
`the midnight dream`은 같은 곡이지만 컴퓨터에겐 다른 문자열입니다.
**정규화**로 표기를 통일하고, **조인(merge)**으로 두 테이블을 붙입니다.

## 핵심 개념

### 문자열 정규화 — .str 액세서

```python
df["title_norm"] = (
    df["title"]
    .str.lower()                                  # 소문자
    .str.replace(r"[^a-z0-9가-힣]+", " ", regex=True)  # 특수문자 → 공백
    .str.strip()                                  # 양끝 공백 제거
)
```

### 조인 — merge

`duplicate_pairs.csv`(track_id_a, track_id_b)는 "같은 곡" 쌍의 목록입니다.
track_id로 원본 테이블과 붙이면 쌍의 상세 정보를 볼 수 있습니다.

```python
pairs = pd.read_csv("duplicate_pairs.csv")
merged = pairs.merge(
    df.add_suffix("_a"), left_on="track_id_a", right_on="track_id_a"
)
```

> 💡 SQL의 `JOIN`과 같은 개념입니다. `how=` 파라미터(inner/left/outer)가
> JOIN 종류에 해당합니다.

## 할 일

다음 4가지를 계산해 `cleaning.json`으로 저장하세요.

1. `n_unique_norm_titles`: 정규화된 제목(`title_norm`)의 고유 개수
2. `n_dup_tracks`: 중복 쌍에 등장하는 고유 track_id 수
   (a·b 양쪽을 합쳐 중복 제거)
3. `dup_same_genre_ratio`: 중복 쌍 중 두 곡의 장르가 같은 비율 (0~1 float)
4. `longest_track_per_genre`: 장르별 가장 긴 곡의 **track_id** (dict)
   — 힌트: `df.loc[df.groupby("genre")["duration_sec"].idxmax()]`

## 채점 기준

- 채점기가 같은 계산을 수행해 비교합니다 (비율은 오차 1e-6 허용)
