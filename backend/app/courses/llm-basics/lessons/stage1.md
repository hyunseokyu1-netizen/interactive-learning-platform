# 1단계: 토큰화와 바이그램 통계

언어모델의 첫 질문: **"a 다음에는 어떤 문자가 자주 올까?"** 신경망 없이
그냥 세기만 해도 답할 수 있습니다. 이것이 **바이그램(bigram) 모델** —
모든 언어모델의 조상입니다.

## 데이터

샌드박스에 `music_metadata.csv`가 있습니다. **title 컬럼만** 사용합니다.

## 핵심 개념

### 문자 단위 토큰화

LLM은 서브워드(BPE)를 쓰지만 원리는 문자 단위와 같습니다. 등장하는 모든
문자에 번호를 붙입니다. 특별 토큰 `.`(id 0)은 **제목의 시작과 끝**을 표시합니다.

```python
chars = sorted(set("".join(titles)))     # 등장 문자 정렬
stoi = {".": 0}                          # string-to-index
for i, ch in enumerate(chars):
    stoi[ch] = i + 1
```

### 바이그램 카운트 행렬

`counts[i][j]` = "문자 i 다음에 문자 j가 나온 횟수". 각 제목을
`. + 제목 + .`로 감싸서 셉니다 — 그래야 "제목이 어떤 문자로 시작/끝나는지"도
통계에 담깁니다.

```python
counts = torch.zeros(V, V, dtype=torch.long)   # V = len(stoi)
for title in titles:
    seq = "." + title + "."
    for a, b in zip(seq, seq[1:]):
        counts[stoi[a], stoi[b]] += 1
```

이 행렬의 각 행을 확률로 정규화하면 곧바로 "다음 문자 예측기"가 됩니다.
3단계에서 신경망이 배우는 것도 정확히 이 정보입니다.

## 할 일

1. CSV에서 title 목록을 읽는다 (순서 그대로)
2. 위 규칙대로 `stoi`를 만든다 (`.`이 0, 나머지는 정렬 순서로 1부터)
3. 바이그램 카운트 행렬 `counts`를 만든다
4. `{"stoi": stoi, "counts": counts}`를 `bigram.pt`로 저장

## 채점 기준

- `stoi` 구성 규칙(`.`=0, 정렬 순서)이 맞는가
- `counts`가 참조 구현과 **완전히** 일치하는가
