"""2단계 채점: MusicEmbedder 클래스의 형태·역전파·패딩 마스킹 검증."""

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
import torch.nn as nn  # noqa: E402

sys.path.insert(0, os.getcwd())  # -I 모드에서는 cwd가 sys.path에 없다

try:
    import main  # 사용자가 제출한 코드
except Exception as e:
    fail(f"제출 코드를 import하는 중 오류가 발생했습니다: {type(e).__name__}: {e}")

cls = getattr(main, "MusicEmbedder", None)
if cls is None:
    fail("MusicEmbedder 클래스를 찾을 수 없습니다. 클래스명을 확인하세요.")
if not (isinstance(cls, type) and issubclass(cls, nn.Module)):
    fail("MusicEmbedder는 nn.Module을 상속한 클래스여야 합니다.")

try:
    model = cls(100, 32)  # (vocab_size, embed_dim)
except Exception as e:
    fail(f"MusicEmbedder(100, 32) 생성에 실패했습니다: {type(e).__name__}: {e}")

embeddings = [m for m in model.modules() if isinstance(m, nn.Embedding)]
if not embeddings:
    fail("모델 안에 nn.Embedding이 없습니다.")
if embeddings[0].padding_idx != 0:
    fail("nn.Embedding에 padding_idx=0을 지정하세요. 패딩 벡터가 학습되면 안 됩니다.")
print("✓ nn.Embedding(padding_idx=0) 확인")

torch.manual_seed(7)
x = torch.randint(1, 100, (4, 12))
try:
    out = model(x)
except Exception as e:
    fail(f"forward 실행 중 오류: {type(e).__name__}: {e}")

if not isinstance(out, torch.Tensor) or tuple(out.shape) != (4, 32):
    got = tuple(out.shape) if isinstance(out, torch.Tensor) else type(out).__name__
    fail(
        f"출력 형태가 다릅니다. 입력 (4, 12) → 기대 (4, 32), 실제: {got}.",
        "시퀀스 차원(L)을 평균 풀링으로 없애야 합니다.",
    )
if not torch.isfinite(out).all():
    fail("출력에 nan/inf가 있습니다. 0 나눗셈(clamp(min=1))을 확인하세요.")
print("✓ 출력 형태 (4, 32) 확인")

out.sum().backward()
if embeddings[0].weight.grad is None:
    fail("embedding 가중치에 grad가 흐르지 않습니다. 연산 그래프가 끊기지 않았는지 확인하세요.")
print("✓ 역전파 grad 확인")

# 패딩 마스킹: 패딩을 덧붙여도 결과가 같아야 한다
a = model(torch.tensor([[5, 7, 3]]))
b = model(torch.tensor([[5, 7, 3, 0, 0, 0]]))
if not torch.allclose(a, b, atol=1e-5):
    fail(
        "[5, 7, 3]과 [5, 7, 3, 0, 0, 0]의 출력이 다릅니다.",
        "패딩(0) 위치를 제외하고 평균해야 합니다. 지문의 마스킹 힌트를 참고하세요.",
    )
print("✓ 패딩 마스킹 검증 통과")

json.dump(
    {
        "passed": True,
        "feedback": ["MusicEmbedder 완성! 3단계에서 이 클래스를 그대로 사용합니다."],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
