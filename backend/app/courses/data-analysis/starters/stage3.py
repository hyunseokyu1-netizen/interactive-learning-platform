# 3단계: SQL로 질의하기 (sqlite3)
import json
import sqlite3

import pandas as pd

# ① CSV → SQLite 테이블
df = pd.read_csv("music_metadata.csv")
conn = sqlite3.connect("music.db")
df.to_sql("tracks", conn, index=False, if_exists="replace")
print(f"tracks 테이블 생성: {len(df)}행")


def query(sql: str):
    return conn.execute(sql).fetchall()


# ② 2000년 이후(포함) rock 곡 수
n_rock_after_2000 = ...  # TODO:
# query("SELECT COUNT(*) FROM tracks WHERE genre = 'rock' AND year >= 2000")[0][0]

# ③ 연대별 평균 곡 길이 — (year / 10) * 10 으로 연대 계산
avg_duration_by_decade = ...  # TODO:
# rows = query("""
#     SELECT (year / 10) * 10 AS decade, AVG(duration_sec)
#     FROM tracks GROUP BY decade ORDER BY decade
# """)
# {str(d): avg for d, avg in rows}

# ④ 곡 수 상위 3개 장르 (내림차순)
top3_genres = ...  # TODO:
# [g for g, in query("""
#     SELECT genre FROM tracks GROUP BY genre ORDER BY COUNT(*) DESC LIMIT 3
# """)]

# ⑤ 곡이 10개 이상인 아티스트 수 — HAVING 사용
artists_with_10plus = ...  # TODO:
# len(query("""
#     SELECT artist FROM tracks GROUP BY artist HAVING COUNT(*) >= 10
# """))

result = {
    "n_rock_after_2000": n_rock_after_2000,
    "avg_duration_by_decade": avg_duration_by_decade,
    "top3_genres": top3_genres,
    "artists_with_10plus": artists_with_10plus,
}
print(result)

json.dump(result, open("sql_results.json", "w"), ensure_ascii=False)
print("sql_results.json 저장 완료!")
