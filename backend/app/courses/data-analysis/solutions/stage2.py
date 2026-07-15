# 2단계 정답 풀이
import json

import pandas as pd

df = pd.read_csv("music_metadata.csv")
pairs = pd.read_csv("duplicate_pairs.csv")
print(f"곡 {len(df)}개, 중복 쌍 {len(pairs)}개")

df["title_norm"] = (
    df["title"]
    .str.lower()
    .str.replace(r"[^a-z0-9가-힣]+", " ", regex=True)
    .str.strip()
)
n_unique_norm_titles = int(df["title_norm"].nunique())

n_dup_tracks = int(pd.concat([pairs["track_id_a"], pairs["track_id_b"]]).nunique())

genre_of = df.set_index("track_id")["genre"]
dup_same_genre_ratio = float(
    (pairs["track_id_a"].map(genre_of).values == pairs["track_id_b"].map(genre_of).values).mean()
)

rows = df.loc[df.groupby("genre")["duration_sec"].idxmax()]
longest_track_per_genre = dict(zip(rows["genre"], rows["track_id"]))

result = {
    "n_unique_norm_titles": n_unique_norm_titles,
    "n_dup_tracks": n_dup_tracks,
    "dup_same_genre_ratio": dup_same_genre_ratio,
    "longest_track_per_genre": longest_track_per_genre,
}
print(result)

json.dump(result, open("cleaning.json", "w"), ensure_ascii=False)
print("cleaning.json 저장 완료!")
