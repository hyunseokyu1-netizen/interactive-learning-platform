"""1단계 채점: tokens.pt 형식과 토큰화 규칙 검증. 샌드박스 workdir에서 실행된다."""

import csv
import json
import random
import re
import sys


def fail(*feedback: str) -> None:
    json.dump(
        {"passed": False, "feedback": list(feedback)},
        open("grade_result.json", "w", encoding="utf-8"),
        ensure_ascii=False,
    )
    print("채점 결과: 불합격")
    sys.exit(0)


def reference_tokenize(text: str) -> list[str]:
    return re.sub(r"[^a-z0-9가-힣]+", " ", text.lower()).split()


import torch  # noqa: E402  (import 시간이 길어 실패 경로 뒤에 배치)

try:
    data = torch.load("tokens.pt", weights_only=True)
except FileNotFoundError:
    fail("tokens.pt 파일이 없습니다. torch.save(..., 'tokens.pt')로 저장했는지 확인하세요.")
except Exception as e:
    fail(f"tokens.pt를 열 수 없습니다: {e}")

if not isinstance(data, dict):
    fail(f"tokens.pt는 딕셔너리여야 하는데 {type(data).__name__}입니다.")

missing = [k for k in ("track_ids", "vocab", "sequences") if k not in data]
if missing:
    fail(f"tokens.pt에 키가 없습니다: {missing}. 지문의 저장 형식을 확인하세요.")

track_ids, vocab, sequences = data["track_ids"], data["vocab"], data["sequences"]

rows = list(csv.DictReader(open("music_metadata.csv", encoding="utf-8")))

if len(track_ids) != len(rows) or len(sequences) != len(rows):
    fail(
        f"행 수가 다릅니다: track_ids {len(track_ids)}개, sequences {len(sequences)}개 "
        f"(기대: {len(rows)}개). 모든 행을 처리했는지 확인하세요."
    )
print(f"✓ 행 수 {len(rows)}개 일치")

if track_ids != [r["track_id"] for r in rows]:
    fail("track_ids가 CSV 행 순서와 다릅니다. CSV를 읽은 순서 그대로 저장하세요.")
print("✓ track_ids 순서 일치")

if not isinstance(vocab, dict) or not vocab:
    fail("vocab은 비어 있지 않은 dict[str, int]여야 합니다.")
ids = list(vocab.values())
if min(ids) < 1:
    fail("vocab의 id에 1보다 작은 값이 있습니다. 0은 패딩용으로 비워 두세요.")
if len(set(ids)) != len(ids):
    fail("vocab의 id에 중복이 있습니다. 토큰마다 고유한 id를 부여하세요.")
print(f"✓ vocab 크기 {len(vocab)}, id 범위 [{min(ids)}, {max(ids)}]")

# 무작위 샘플 행의 시퀀스를 디코딩해 참조 토큰화와 비교
id_to_token = {i: t for t, i in vocab.items()}
rng = random.Random(20260713)
for row_idx in rng.sample(range(len(rows)), 30):
    row = rows[row_idx]
    expected = reference_tokenize(row["title"] + " " + row["artist"])
    seq = sequences[row_idx]
    if not all(isinstance(i, int) and i in id_to_token for i in seq):
        fail(f"{row['track_id']}의 시퀀스에 vocab에 없는 id가 있습니다: {seq}")
    decoded = [id_to_token[i] for i in seq]
    if decoded != expected:
        fail(
            f"{row['track_id']} 토큰화가 규칙과 다릅니다.",
            f"입력: {row['title']!r} + {row['artist']!r}",
            f"기대: {expected}",
            f"결과: {decoded}",
            "정규화 규칙(소문자 → 특수문자를 공백으로 → split)과 "
            "입력 필드(title + ' ' + artist)를 확인하세요.",
        )
print("✓ 무작위 30개 행의 토큰화 검증 통과")

json.dump(
    {
        "passed": True,
        "feedback": [
            f"토큰화 완료! 어휘 사전 {len(vocab)}개, 시퀀스 {len(sequences)}개.",
            "tokens.pt가 저장되어 3단계에서 사용됩니다.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
