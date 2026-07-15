# 2단계: 전처리와 조인
import json

import pandas as pd

df = pd.read_csv("music_metadata.csv")
pairs = pd.read_csv("duplicate_pairs.csv")
print(f"곡 {len(df)}개, 중복 쌍 {len(pairs)}개")

# ① 제목 정규화 → 고유 개수
df["title_norm"] = (
    df["title"]
    .str.lower()
    .str.replace(r"[^a-z0-9가-힣]+", " ", regex=True)
    .str.strip()
)
n_unique_norm_titles = ...  # TODO: df["title_norm"].nunique()

# ② 중복 쌍에 등장하는 고유 track_id 수 (a·b 합쳐서)
n_dup_tracks = ...  # TODO: pd.concat([pairs["track_id_a"], pairs["track_id_b"]]).nunique()

# ③ 중복 쌍 중 두 곡의 장르가 같은 비율
#    힌트: track_id → genre 매핑을 만들어 쌍의 양쪽에 적용
genre_of = df.set_index("track_id")["genre"]
dup_same_genre_ratio = ...  # TODO: (pairs["track_id_a"].map(genre_of).values
#                                    == pairs["track_id_b"].map(genre_of).values).mean()

# ④ 장르별 가장 긴 곡의 track_id (dict)
longest_track_per_genre = ...  # TODO:
# rows = df.loc[df.groupby("genre")["duration_sec"].idxmax()]
# dict(zip(rows["genre"], rows["track_id"]))

result = {
    "n_unique_norm_titles": n_unique_norm_titles,
    "n_dup_tracks": n_dup_tracks,
    "dup_same_genre_ratio": dup_same_genre_ratio,
    "longest_track_per_genre": longest_track_per_genre,
}
print(result)

json.dump(result, open("cleaning.json", "w"), ensure_ascii=False)
print("cleaning.json 저장 완료!")
