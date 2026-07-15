"""data-analysis 3단계 채점: SQL 질의 결과 검증."""

import json
import sqlite3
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
    result = json.load(open("sql_results.json", encoding="utf-8"))
except FileNotFoundError:
    fail("sql_results.json 파일이 없습니다.")
except Exception as e:
    fail(f"sql_results.json을 읽을 수 없습니다: {e}")

# 참조 계산 (제출 코드와 무관하게 CSV에서 직접)
df = pd.read_csv("music_metadata.csv")
conn = sqlite3.connect(":memory:")
df.to_sql("tracks", conn, index=False)
q = lambda sql: conn.execute(sql).fetchall()  # noqa: E731

ref_rock = q("SELECT COUNT(*) FROM tracks WHERE genre = 'rock' AND year >= 2000")[0][0]
ref_decades = {
    str(d): avg
    for d, avg in q(
        "SELECT (year / 10) * 10 AS decade, AVG(duration_sec) FROM tracks GROUP BY decade"
    )
}
genre_counts = dict(q("SELECT genre, COUNT(*) FROM tracks GROUP BY genre"))
top3_counts = sorted(genre_counts.values(), reverse=True)[:3]
ref_artists = len(q("SELECT artist FROM tracks GROUP BY artist HAVING COUNT(*) >= 10"))

missing = [
    k
    for k in ("n_rock_after_2000", "avg_duration_by_decade", "top3_genres", "artists_with_10plus")
    if k not in result
]
if missing:
    fail(f"sql_results.json에 키가 없습니다: {missing}")

if int(result["n_rock_after_2000"]) != ref_rock:
    fail(
        f"n_rock_after_2000: 기대 {ref_rock}, 결과 {result['n_rock_after_2000']}.",
        "WHERE genre = 'rock' AND year >= 2000 조건을 확인하세요 (2000년 포함).",
    )
print(f"✓ n_rock_after_2000 = {ref_rock}")

got_decades = {str(k): float(v) for k, v in dict(result["avg_duration_by_decade"]).items()}
if set(got_decades) != set(ref_decades):
    fail(
        f"연대 키가 다릅니다: 기대 {sorted(ref_decades)}, 결과 {sorted(got_decades)}.",
        "(year / 10) * 10 정수 나눗셈으로 연대를 계산하세요.",
    )
for decade, want in ref_decades.items():
    if abs(got_decades[decade] - want) > 0.01:
        fail(f"avg_duration_by_decade['{decade}']: 기대 {want:.2f}, 결과 {got_decades[decade]}")
print(f"✓ avg_duration_by_decade ({len(ref_decades)}개 연대)")

top3 = list(result["top3_genres"])
if len(top3) != 3 or [genre_counts.get(g, -1) for g in top3] != top3_counts:
    fail(
        f"top3_genres가 곡 수 상위 3개가 아닙니다: {top3}",
        "GROUP BY genre ORDER BY COUNT(*) DESC LIMIT 3",
    )
print(f"✓ top3_genres = {top3}")

if int(result["artists_with_10plus"]) != ref_artists:
    fail(
        f"artists_with_10plus: 기대 {ref_artists}, 결과 {result['artists_with_10plus']}.",
        "GROUP BY artist HAVING COUNT(*) >= 10 — WHERE가 아니라 HAVING입니다.",
    )
print(f"✓ artists_with_10plus = {ref_artists}")

json.dump(
    {
        "passed": True,
        "feedback": [
            "SQL 질의 4종 모두 정확합니다!",
            "데이터 분석 코스 완주 🎓 pandas와 SQL, 두 언어를 모두 손에 넣었습니다.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
