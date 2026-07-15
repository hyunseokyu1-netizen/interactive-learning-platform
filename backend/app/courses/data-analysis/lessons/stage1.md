# 1단계: Pandas 탐색과 집계

새 데이터를 받으면 가장 먼저 하는 일: **훑어보고, 세고, 묶는다.**

## 핵심 개념

### 로드와 훑어보기

```python
import pandas as pd
df = pd.read_csv("music_metadata.csv")
df.head()       # 처음 5행
df.shape        # (10000, 7)
df.dtypes       # 컬럼별 타입
```

### 세기 — value_counts

```python
df["genre"].value_counts()          # 장르별 곡 수 (내림차순)
df["genre"].value_counts().idxmax() # 최다 장르 이름
```

### 묶기 — groupby

```python
df.groupby("genre")["duration_sec"].mean()   # 장르별 평균 곡 길이
df.groupby("artist").size().sort_values(ascending=False)
```

> 💡 `groupby`는 "쪼개고(split) → 적용하고(apply) → 합친다(combine)"의 준말입니다.
> SQL의 `GROUP BY`와 같은 개념 — 3단계에서 확인하게 됩니다.

## 할 일

다음 4가지를 계산해 `analysis.json`으로 저장하세요.

```python
{
  "n_rows": 전체 행 수 (int),
  "genre_counts": 장르별 곡 수 (dict, 예: {"rock": 1023, ...}),
  "avg_duration_by_genre": 장르별 평균 곡 길이 (dict, 소수점 그대로),
  "top_artist": 곡을 가장 많이 낸 아티스트 이름 (str)
}
```

```python
import json
json.dump(result, open("analysis.json", "w"), ensure_ascii=False)
```

## 채점 기준

- 채점기가 pandas로 같은 집계를 수행해 값을 비교합니다 (평균은 오차 0.01 허용)
