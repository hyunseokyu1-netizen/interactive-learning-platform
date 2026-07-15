"""data-analysis 2단계 채점: 전처리·조인 결과 검증."""

import json
import sys


def fail(*feedback: str) -> None:
    json.dump(
        {"passed": False, "feedback": list(feedback)},
        open("grade_result.json", "w", encoding="utf-8"),
        ensure_ascii=False,
    )
    print("채점 결과: 불합격")
    sys.exit(0)


import pandas as pd  # noqa: E402

try:
    result = json.load(open("cleaning.json", encoding="utf-8"))
except FileNotFoundError:
    fail("cleaning.json 파일이 없습니다.")
except Exception as e:
    fail(f"cleaning.json을 읽을 수 없습니다: {e}")

df = pd.read_csv("music_metadata.csv")
pairs = pd.read_csv("duplicate_pairs.csv")

norm = (
    df["title"].str.lower().str.replace(r"[^a-z0-9가-힣]+", " ", regex=True).str.strip()
)
genre_of = df.set_index("track_id")["genre"]
rows = df.loc[df.groupby("genre")["duration_sec"].idxmax()]
ref = {
    "n_unique_norm_titles": int(norm.nunique()),
    "n_dup_tracks": int(pd.concat([pairs["track_id_a"], pairs["track_id_b"]]).nunique()),
    "dup_same_genre_ratio": float(
        (pairs["track_id_a"].map(genre_of).values == pairs["track_id_b"].map(genre_of).values).mean()
    ),
    "longest_track_per_genre": dict(zip(rows["genre"], rows["track_id"])),
}

missing = [k for k in ref if k not in result]
if missing:
    fail(f"cleaning.json에 키가 없습니다: {missing}")

if int(result["n_unique_norm_titles"]) != ref["n_unique_norm_titles"]:
    fail(
        f"n_unique_norm_titles: 기대 {ref['n_unique_norm_titles']}, 결과 {result['n_unique_norm_titles']}.",
        "정규화 순서(소문자 → 특수문자 치환 → strip)를 확인하세요.",
    )
print(f"✓ n_unique_norm_titles = {ref['n_unique_norm_titles']}")

if int(result["n_dup_tracks"]) != ref["n_dup_tracks"]:
    fail(f"n_dup_tracks: 기대 {ref['n_dup_tracks']}, 결과 {result['n_dup_tracks']}")
print(f"✓ n_dup_tracks = {ref['n_dup_tracks']}")

if abs(float(result["dup_same_genre_ratio"]) - ref["dup_same_genre_ratio"]) > 1e-6:
    fail(
        f"dup_same_genre_ratio: 기대 {ref['dup_same_genre_ratio']:.4f}, 결과 {result['dup_same_genre_ratio']}"
    )
print(f"✓ dup_same_genre_ratio = {ref['dup_same_genre_ratio']:.4f}")

if dict(result["longest_track_per_genre"]) != ref["longest_track_per_genre"]:
    fail(
        "longest_track_per_genre가 다릅니다.",
        "groupby('genre')['duration_sec'].idxmax()로 각 장르 최장 곡의 행을 뽑으세요.",
    )
print("✓ longest_track_per_genre")

json.dump(
    {"passed": True, "feedback": ["전처리·조인 완성! 마지막은 같은 질문을 SQL로 풉니다."]},
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
