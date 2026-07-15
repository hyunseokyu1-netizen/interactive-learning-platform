"""llm-basics 3단계 채점: 미니 언어모델 구조·학습·생성 검증."""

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

sys.path.insert(0, os.getcwd())

try:
    import main
except Exception as e:
    fail(f"제출 코드를 import하는 중 오류: {type(e).__name__}: {e}")

cls = getattr(main, "CharLM", None)
if cls is None or not (isinstance(cls, type) and issubclass(cls, nn.Module)):
    fail("CharLM 클래스(nn.Module 상속)를 모듈 최상위에 정의하세요.")

try:
    saved = torch.load("lm.pt", weights_only=True)
except FileNotFoundError:
    fail("lm.pt 파일이 없습니다. 학습·저장 코드까지 실행됐는지 확인하세요.")

missing = [k for k in ("state_dict", "stoi", "loss_history", "generated") if k not in saved]
if missing:
    fail(f"lm.pt에 키가 없습니다: {missing}")

stoi = saved["stoi"]
V = len(stoi)

try:
    model = cls(V)
    out = model(torch.randint(0, V, (4, 3)))
except Exception as e:
    fail(f"CharLM 생성/forward 중 오류: {type(e).__name__}: {e}")

if not isinstance(out, torch.Tensor) or tuple(out.shape) != (4, V):
    got = tuple(out.shape) if isinstance(out, torch.Tensor) else type(out).__name__
    fail(f"출력 형태가 다릅니다: 입력 (4, 3) → 기대 (4, {V}), 실제 {got}")
out.sum().backward()
embeddings = [m for m in model.modules() if isinstance(m, nn.Embedding)]
if not embeddings or embeddings[0].weight.grad is None:
    fail("nn.Embedding이 없거나 grad가 흐르지 않습니다.")
print(f"✓ CharLM 구조 확인 (vocab {V})")

model_fresh = cls(V)
model_fresh.load_state_dict(saved["state_dict"])
print("✓ state_dict 로드 성공")

history = saved["loss_history"]
if len(history) < 50:
    fail("loss_history가 너무 짧습니다. 스텝마다 loss를 기록했는지 확인하세요.")
if not (history[-1] < history[0] * 0.8 and history[-1] < 2.8):
    fail(
        f"loss가 충분히 줄지 않았습니다: {history[0]:.3f} → {history[-1]:.3f} (기준: 처음의 80% 미만, 2.8 미만).",
        "zero_grad → backward → step 순서를 확인하세요.",
    )
print(f"✓ loss 감소: {history[0]:.3f} → {history[-1]:.3f}")

generated = saved["generated"]
if not isinstance(generated, list) or len(generated) < 5:
    fail("generated에 제목 5개 이상이 있어야 합니다.")
vocab_chars = set(stoi.keys())
for g in generated:
    if not isinstance(g, str) or not g.strip():
        fail(f"빈 제목이 생성되었습니다: {generated}")
    bad = set(g) - vocab_chars
    if bad:
        fail(f"vocab에 없는 문자가 생성됐습니다: {bad}")
print("✓ 생성된 제목:", ", ".join(generated[:3]) + " ...")

json.dump(
    {
        "passed": True,
        "feedback": [
            "미니 언어모델 완성! 생성된 제목: " + " / ".join(f"🎵{g}" for g in generated[:3]),
            "LLM 기초 코스 완주 🎓 GPT도 이 원리의 확장판입니다.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
