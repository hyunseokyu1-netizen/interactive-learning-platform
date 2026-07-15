# 1단계 정답 풀이
import json

import pandas as pd

df = pd.read_csv("music_metadata.csv")
print(df.head())

n_rows = len(df)
genre_counts = df["genre"].value_counts().to_dict()
avg_duration_by_genre = df.groupby("genre")["duration_sec"].mean().to_dict()
top_artist = df["artist"].value_counts().idxmax()

result = {
    "n_rows": n_rows,
    "genre_counts": genre_counts,
    "avg_duration_by_genre": avg_duration_by_genre,
    "top_artist": top_artist,
}
print(f"최다 아티스트: {top_artist}")

json.dump(result, open("analysis.json", "w"), ensure_ascii=False)
print("analysis.json 저장 완료!")
