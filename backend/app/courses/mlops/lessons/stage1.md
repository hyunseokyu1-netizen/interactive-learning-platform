# 1단계: 데이터 전처리 및 토큰화

신경망은 문자열을 직접 이해하지 못합니다. 텍스트를 **숫자 시퀀스**로 바꾸는 것이
모든 자연어 처리의 첫걸음입니다.

## 데이터셋

샌드박스 작업 디렉터리에 `music_metadata.csv` (10,000행)가 준비되어 있습니다.

| 컬럼 | 예시 |
| --- | --- |
| track_id | T00001 |
| title | storm of heart |
| artist | aria kim |
| album | burning rain |
| genre | electronic |
| year | 1974 |
| duration_sec | 287 |

```python
import csv
rows = list(csv.DictReader(open("music_metadata.csv", encoding="utf-8")))
print(rows[0])
```

## 할 일

### ① 정규화(Normalize)

`THE MIDNIGHT DREAM (Remastered)`과 `the midnight dream`이 같은 토큰이 되도록,
**title과 artist를 이어 붙인 문자열**을 다음 규칙으로 정규화하세요.

1. 소문자로 변환
2. 영문 소문자·숫자·한글이 아닌 모든 문자를 공백으로 치환
3. 공백 기준으로 분리(split)

```python
import re

def tokenize(text: str) -> list[str]:
    return re.sub(r"[^a-z0-9가-힣]+", " ", text.lower()).split()

tokenize("THE MIDNIGHT DREAM (Remastered!) luna park")
# → ['the', 'midnight', 'dream', 'remastered', 'luna', 'park']
```

각 행의 입력 텍스트는 반드시 `title + " " + artist` 입니다 (album, genre는 사용하지 않음).

### ② 어휘 사전(Vocabulary) 만들기

등장하는 모든 토큰에 **1부터 시작하는 고유 정수 id**를 부여하세요.
**0은 패딩(padding)용으로 비워 둡니다** — 2단계에서 길이가 다른 시퀀스를
같은 크기 텐서로 묶을 때 빈칸을 0으로 채우기 위해서입니다.

### ③ 시퀀스 인코딩 & 저장

모든 행을 CSV 순서 그대로 토큰 id 리스트로 변환한 뒤, 아래 형식으로 저장하세요.

```python
torch.save(
    {
        "track_ids": track_ids,   # list[str], CSV 행 순서 그대로 10,000개
        "vocab": vocab,           # dict[str, int], id는 1 이상
        "sequences": sequences,   # list[list[int]], track_ids와 같은 순서
    },
    "tokens.pt",
)
```

## 채점 기준

- `tokens.pt`가 위 3개의 키를 가진 딕셔너리인가
- `track_ids`가 CSV 행 순서와 일치하는 10,000개인가
- vocab의 id가 모두 1 이상이고 중복이 없는가
- 무작위 샘플 행의 시퀀스를 vocab으로 되돌렸을 때 정규화 규칙과 일치하는가

> 💡 vocab의 id 부여 순서는 자유입니다. 채점은 id를 다시 토큰으로 되돌려 검사합니다.
