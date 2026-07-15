# 1단계: Pandas 탐색과 집계
import json

import pandas as pd

df = pd.read_csv("music_metadata.csv")
print(df.head())
print(f"\n형태: {df.shape}")

# ① 전체 행 수
n_rows = ...  # TODO: len(df)

# ② 장르별 곡 수 (dict)
genre_counts = ...  # TODO: df["genre"].value_counts().to_dict()

# ③ 장르별 평균 곡 길이 (dict)
avg_duration_by_genre = ...  # TODO: groupby("genre")["duration_sec"].mean().to_dict()

# ④ 곡을 가장 많이 낸 아티스트
top_artist = ...  # TODO: df["artist"].value_counts().idxmax()

result = {
    "n_rows": n_rows,
    "genre_counts": genre_counts,
    "avg_duration_by_genre": avg_duration_by_genre,
    "top_artist": top_artist,
}
print(f"\n장르 수: {len(genre_counts) if isinstance(genre_counts, dict) else '?'}")
print(f"최다 아티스트: {top_artist}")

json.dump(result, open("analysis.json", "w"), ensure_ascii=False)
print("analysis.json 저장 완료!")
