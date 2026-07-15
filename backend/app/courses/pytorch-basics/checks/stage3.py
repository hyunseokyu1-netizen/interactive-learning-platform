"""pytorch-basics 3단계 채점: TinyClassifier 구조·학습 결과 검증."""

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

cls = getattr(main, "TinyClassifier", None)
if cls is None or not (isinstance(cls, type) and issubclass(cls, nn.Module)):
    fail("TinyClassifier 클래스(nn.Module 상속)를 찾을 수 없습니다. 모듈 최상위에 정의하세요.")

try:
    model = cls()
    out = model(torch.randn(8, 2))
except Exception as e:
    fail(f"forward 실행 중 오류: {type(e).__name__}: {e}")

if not isinstance(out, torch.Tensor) or tuple(out.shape) != (8, 2):
    got = tuple(out.shape) if isinstance(out, torch.Tensor) else type(out).__name__
    fail(f"출력 형태가 다릅니다: 입력 (8, 2) → 기대 (8, 2), 실제 {got}")
print("✓ 출력 형태 (8, 2)")

linears = [m for m in model.modules() if isinstance(m, nn.Linear)]
if len(linears) < 2:
    fail("Linear 레이어가 2개 이상이어야 합니다 (은닉층 + 출력층).")

out.sum().backward()
if linears[0].weight.grad is None:
    fail("역전파 시 grad가 흐르지 않습니다. forward에서 레이어를 실제로 사용했는지 확인하세요.")
print("✓ 2층 신경망 + 역전파 확인")

try:
    saved = torch.load("classifier.pt", weights_only=True)
except FileNotFoundError:
    fail("classifier.pt 파일이 없습니다. 학습·저장 코드까지 실행됐는지 확인하세요.")

missing = [k for k in ("state_dict", "accuracy", "loss_history") if k not in saved]
if missing:
    fail(f"classifier.pt에 키가 없습니다: {missing}")

history = saved["loss_history"]
if len(history) < 2 or not history[-1] < history[0]:
    fail(
        f"loss가 줄지 않았습니다: {history[0]:.4f} → {history[-1]:.4f}.",
        "zero_grad → backward → step 순서를 확인하세요.",
    )
print(f"✓ loss 감소: {history[0]:.4f} → {history[-1]:.4f}")

accuracy = float(saved["accuracy"])
if accuracy < 0.85:
    fail(f"정확도 {accuracy:.3f} < 기준 0.85. 학습이 충분한지, 활성화 함수(relu)를 넣었는지 확인하세요.")
print(f"✓ 정확도 {accuracy:.3f}")

# 저장된 가중치가 실제로 로드되는지
fresh = cls()
fresh.load_state_dict(saved["state_dict"])
print("✓ state_dict 로드 성공")

json.dump(
    {
        "passed": True,
        "feedback": [
            f"첫 신경망 완성! 정확도 {accuracy:.1%}.",
            "이제 MLOps 통합 실습 코스에서 실전 모델을 만들어 보세요.",
        ],
    },
    open("grade_result.json", "w", encoding="utf-8"),
    ensure_ascii=False,
)
print("채점 결과: 합격 🎉")
