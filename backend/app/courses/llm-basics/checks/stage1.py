"""llm-basics 1단계 채점: 문자 vocab과 바이그램 카운트 검증."""

import csv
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


import torch  # noqa: E402

try:
    saved = torch.load("bigram.pt", weights_only=True)
except FileNotFoundError:
    fail("bigram.pt 파일이 없습니다. 저장 코드까지 실행됐는지 확인하세요.")
except Exception as e:
    fail(f"bigram.pt를 열 수 없습니다: {e}")

if "stoi" not in saved or "counts" not in saved:
    fail("bigram.pt에 stoi/counts 키가 없습니다.")

stoi, counts = saved["stoi"], saved["counts"]

titles = [row["title"] for row in csv.DictReader(open("music_metadata.csv", encoding="utf-8"))]
chars = sorted(set("".join(titles)))
ref_stoi = {".": 0, **{ch: i + 1 for i, ch in enumerate(chars)}}

if stoi != ref_stoi:
    if stoi.get(".") != 0:
        fail(f"'.'의 id는 0이어야 합니다 (현재 {stoi.get('.')}).")
    fail(
        "stoi 구성이 규칙과 다릅니다.",
        "등장 문자를 sorted()로 정렬해 1부터 번호를 부여하세요.",
        f"vocab 크기: 기대 {len(ref_stoi)}, 결과 {len(stoi)}",
    )
print(f"✓ stoi 일치 (vocab {len(stoi)}개)")

V = len(ref_stoi)
ref_counts = torch.zeros(V, V, dtype=torch.long)
for title in titles:
    seq = "." + title + "."
    for a, b in zip(seq, seq[1:]):
        ref_counts[ref_stoi[a], ref_stoi[b]] += 1

if not isinstance(counts, torch.Tensor) or counts.shape != (V, V):
    got = tuple(counts.shape) if isinstance(counts, torch.Tensor) else type(counts).__name__
    fail(f"counts 형태가 다릅니다: 기대 ({V}, {V}), 결과 {got}")
if not torch.equal(counts.long(), ref_counts):
    diff = int((counts.long() != ref_counts).sum())
    fail(
        f"counts 값이 참조와 다릅니다 (불일치 {diff}칸).",
        '각 제목을 "." + title + "." 로 감쌌는지, zip(seq, seq[1:])로 셌는지 확인하세요.',
    )
print(f"✓ 바이그램 카운트 일치 (총 {int(ref_counts.sum())}쌍)")

json.dump(
    {
        "passed": True,
        "feedback": [
            "바이그램 통계 완성! 이 카운트 행렬이 곧 가장 원시적인 언어모델입니다.",
            "다음 단계에서 트랜스포머의 심장, 어텐션을 구현합니다.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
