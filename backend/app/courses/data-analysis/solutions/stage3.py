# 3단계 정답 풀이
import json
import sqlite3

import pandas as pd

df = pd.read_csv("music_metadata.csv")
conn = sqlite3.connect("music.db")
df.to_sql("tracks", conn, index=False, if_exists="replace")
print(f"tracks 테이블 생성: {len(df)}행")


def query(sql: str):
    return conn.execute(sql).fetchall()


n_rock_after_2000 = query(
    "SELECT COUNT(*) FROM tracks WHERE genre = 'rock' AND year >= 2000"
)[0][0]

rows = query(
    """
    SELECT (year / 10) * 10 AS decade, AVG(duration_sec)
    FROM tracks GROUP BY decade ORDER BY decade
    """
)
avg_duration_by_decade = {str(d): avg for d, avg in rows}

top3_genres = [
    g
    for g, in query(
        "SELECT genre FROM tracks GROUP BY genre ORDER BY COUNT(*) DESC LIMIT 3"
    )
]

artists_with_10plus = len(
    query("SELECT artist FROM tracks GROUP BY artist HAVING COUNT(*) >= 10")
)

result = {
    "n_rock_after_2000": n_rock_after_2000,
    "avg_duration_by_decade": avg_duration_by_decade,
    "top3_genres": top3_genres,
    "artists_with_10plus": artists_with_10plus,
}
print(result)

json.dump(result, open("sql_results.json", "w"), ensure_ascii=False)
print("sql_results.json 저장 완료!")
