"""llm-basics 2단계 채점: 어텐션 구현을 내장 참조와 비교."""

import json
import os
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
import torch.nn.functional as F  # noqa: E402

sys.path.insert(0, os.getcwd())

try:
    import main
except Exception as e:
    fail(f"제출 코드를 import하는 중 오류: {type(e).__name__}: {e}")

fn = getattr(main, "scaled_dot_product_attention", None)
if not callable(fn):
    fail("scaled_dot_product_attention 함수를 찾을 수 없습니다.")

torch.manual_seed(20260714)
L, d = 7, 16
Q, K, V = torch.randn(L, d), torch.randn(L, d), torch.randn(L, d)

# 1) causal=False
try:
    result = fn(Q, K, V)
except Exception as e:
    fail(f"실행 중 오류: {type(e).__name__}: {e}")
if not (isinstance(result, tuple) and len(result) == 2):
    fail("(출력, 가중치) 튜플을 반환해야 합니다.")
out, weights = result

ref = F.scaled_dot_product_attention(Q, K, V)
if out.shape != (L, d) or not torch.allclose(out, ref, atol=1e-5):
    fail(
        "causal=False 출력이 참조와 다릅니다.",
        "스케일링(√d 나누기)과 softmax 축(dim=-1)을 확인하세요.",
    )
if not torch.allclose(weights.sum(dim=-1), torch.ones(L), atol=1e-5):
    fail("어텐션 가중치의 각 행 합이 1이 아닙니다. softmax(dim=-1)을 확인하세요.")
print("✓ 기본 어텐션 일치")

# 2) causal=True
out_c, weights_c = fn(Q, K, V, causal=True)
ref_c = F.scaled_dot_product_attention(Q, K, V, is_causal=True)
if not torch.allclose(out_c, ref_c, atol=1e-5):
    fail(
        "causal=True 출력이 참조와 다릅니다.",
        "triu(diagonal=1) 위삼각을 -inf로 마스킹한 뒤 softmax해야 합니다.",
    )
upper = torch.triu(torch.ones(L, L, dtype=torch.bool), diagonal=1)
if weights_c[upper].abs().max() > 1e-6:
    fail("causal 가중치의 위삼각(미래 위치)이 0이 아닙니다. 마스킹이 softmax 앞이어야 합니다.")
print("✓ 인과 마스크 어텐션 일치")

json.dump(
    {
        "passed": True,
        "feedback": [
            "어텐션 완성! 방금 트랜스포머의 핵심 부품을 직접 만들었습니다.",
            "다음 단계에서 진짜 언어모델을 학습시킵니다.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
