# 3단계: SQL로 질의하기

1단계에서 pandas로 했던 일을 이제 **SQL**로 합니다. 데이터가 데이터베이스에
있을 때(실무의 대부분), 분석의 첫 언어는 SQL입니다. 파이썬 표준 라이브러리
`sqlite3`면 설치 없이 바로 실습할 수 있습니다.

## 핵심 개념

### 테이블 만들고 데이터 넣기

```python
import sqlite3
conn = sqlite3.connect("music.db")
df.to_sql("tracks", conn, index=False, if_exists="replace")   # pandas → SQL 한 줄!
```

### SELECT의 뼈대

```sql
SELECT genre, COUNT(*) AS n, AVG(duration_sec) AS avg_dur
FROM tracks
WHERE year >= 2000          -- 행 필터 (집계 전)
GROUP BY genre              -- 묶기
HAVING COUNT(*) >= 100      -- 그룹 필터 (집계 후)
ORDER BY n DESC             -- 정렬
LIMIT 5;                    -- 상위 N개
```

`WHERE`는 묶기 **전** 행을 거르고, `HAVING`은 묶은 **후** 그룹을 거릅니다 —
면접 단골 질문입니다.

### 연대(decade) 구하기

```sql
(year / 10) * 10 AS decade    -- 정수 나눗셈: 1987 → 1980
```

## 할 일

`music.db`에 `tracks` 테이블을 만들고, SQL **만으로** 다음을 구해
`sql_results.json`으로 저장하세요.

1. `n_rock_after_2000`: 2000년 이후(포함) rock 곡 수
2. `avg_duration_by_decade`: 연대별 평균 곡 길이
   (dict, 키는 `"1970"` 같은 문자열)
3. `top3_genres`: 곡 수 상위 3개 장르 이름 리스트 (곡 수 내림차순)
4. `artists_with_10plus`: 곡이 10개 이상인 아티스트 수
   (`GROUP BY` + `HAVING` + 서브쿼리 또는 `COUNT(*)`)

## 채점 기준

- 채점기가 같은 SQL을 실행해 비교합니다. pandas로 계산해도 결과만 같으면
  통과지만, SQL로 푸는 것이 이 단계의 목적입니다.
