"""data-analysis 1단계 채점: pandas 집계 결과 검증."""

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
    result = json.load(open("analysis.json", encoding="utf-8"))
except FileNotFoundError:
    fail("analysis.json 파일이 없습니다. json.dump까지 실행됐는지 확인하세요.")
except Exception as e:
    fail(f"analysis.json을 읽을 수 없습니다: {e}")

df = pd.read_csv("music_metadata.csv")
ref = {
    "n_rows": len(df),
    "genre_counts": df["genre"].value_counts().to_dict(),
    "avg_duration_by_genre": df.groupby("genre")["duration_sec"].mean().to_dict(),
    "top_artist": df["artist"].value_counts().idxmax(),
}

missing = [k for k in ref if k not in result]
if missing:
    fail(f"analysis.json에 키가 없습니다: {missing}")

if int(result["n_rows"]) != ref["n_rows"]:
    fail(f"n_rows가 다릅니다: 기대 {ref['n_rows']}, 결과 {result['n_rows']}")
print(f"✓ n_rows = {ref['n_rows']}")

got_counts = {k: int(v) for k, v in dict(result["genre_counts"]).items()}
if got_counts != ref["genre_counts"]:
    fail(
        "genre_counts가 다릅니다.",
        "df['genre'].value_counts().to_dict()와 비교해 보세요.",
    )
print(f"✓ genre_counts ({len(got_counts)}개 장르)")

got_avg = dict(result["avg_duration_by_genre"])
for genre, want in ref["avg_duration_by_genre"].items():
    got = got_avg.get(genre)
    if got is None or abs(float(got) - want) > 0.01:
        fail(f"avg_duration_by_genre['{genre}']가 다릅니다: 기대 {want:.2f}, 결과 {got}")
print("✓ avg_duration_by_genre")

if str(result["top_artist"]) != ref["top_artist"]:
    fail(f"top_artist가 다릅니다: 기대 {ref['top_artist']!r}, 결과 {result['top_artist']!r}")
print(f"✓ top_artist = {ref['top_artist']}")

json.dump(
    {"passed": True, "feedback": ["집계 4종 모두 정확합니다! 다음은 전처리와 조인입니다."]},
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
