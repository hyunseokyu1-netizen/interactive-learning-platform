"""pytorch-basics 1단계 채점: 텐서 연산 결과 검증."""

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
    results = torch.load("results.pt", weights_only=True)
except FileNotFoundError:
    fail("results.pt 파일이 없습니다. torch.save(...)까지 실행됐는지 확인하세요.")
except Exception as e:
    fail(f"results.pt를 열 수 없습니다: {e}")

torch.manual_seed(0)
w = torch.randn(4, 2)
x = torch.arange(12).reshape(3, 4).float()
expected = {
    "x": x,
    "row_sums": x.sum(dim=1),
    "col_means": x.mean(dim=0),
    "scaled": x * 10,
    "proj": x @ w,
}

HINTS = {
    "x": "torch.arange(12).reshape(3, 4).float()",
    "row_sums": "x.sum(dim=1) — dim=1이 행 방향 합입니다",
    "col_means": "x.mean(dim=0) — dim=0이 열 방향 평균입니다",
    "scaled": "x * 10",
    "proj": "x @ w",
}

for key, want in expected.items():
    got = results.get(key)
    if not isinstance(got, torch.Tensor):
        fail(f"'{key}'가 텐서가 아닙니다 (TODO를 채웠는지 확인하세요). 힌트: {HINTS[key]}")
    if got.shape != want.shape:
        fail(
            f"'{key}'의 형태가 다릅니다: 기대 {tuple(want.shape)}, 결과 {tuple(got.shape)}.",
            f"힌트: {HINTS[key]}",
        )
    if not torch.allclose(got.float(), want, atol=1e-4):
        fail(f"'{key}'의 값이 기대와 다릅니다. 힌트: {HINTS[key]}")
    print(f"✓ {key}: {tuple(want.shape)} 일치")

json.dump(
    {"passed": True, "feedback": ["텐서 연산 5종 모두 정확합니다! 다음은 autograd입니다."]},
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
