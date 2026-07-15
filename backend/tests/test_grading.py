"""채점 엔진 유닛 테스트: 정답 풀이는 통과, 오답은 구체적 피드백과 함께 불합격.

실행: backend 디렉터리에서 ./venv/bin/python -m pytest tests/ -v
"""

import asyncio
from pathlib import Path

import pytest

from app import grading
from app.executor import CodeExecutor

COURSES_DIR = Path(__file__).parent.parent / "app" / "courses"


def solution(stage_id: int, course_id: str = "mlops") -> str:
    return (COURSES_DIR / course_id / "solutions" / f"stage{stage_id}.py").read_text(
        encoding="utf-8"
    )


def run_grade(
    stage_id: int, code: str, course_id: str = "mlops"
) -> tuple[dict, str]:
    """채점을 실행하고 (결과, 스트리밍된 전체 출력)을 반환한다."""
    output: list[str] = []

    async def on_output(stream: str, text: str) -> None:
        output.append(text)

    async def main() -> dict:
        return await grading.grade(course_id, stage_id, code, on_output, CodeExecutor())

    return asyncio.run(main()), "".join(output)


@pytest.fixture()
def storage(tmp_path, monkeypatch):
    """테스트마다 격리된 산출물 저장소를 쓴다. 반환값은 mlops 코스 저장소."""
    monkeypatch.setattr(grading, "STORAGE_DIR", tmp_path)
    return tmp_path / "mlops"


# ── 1단계 ──────────────────────────────────────────────


def test_stage1_reference_passes(storage):
    result, output = run_grade(1, solution(1))
    assert result["passed"], f"피드백: {result['feedback']}\n출력: {output}"
    assert (storage / "tokens.pt").exists(), "통과 시 tokens.pt가 보존되어야 한다"


def test_stage1_wrong_normalization_fails(storage):
    # 소문자 변환을 빠뜨린 오답
    wrong = solution(1).replace("text.lower()", "text")
    result, _ = run_grade(1, wrong)
    assert not result["passed"]
    assert any("토큰화가 규칙과 다릅니다" in f for f in result["feedback"])
    assert not (storage / "tokens.pt").exists(), "불합격 시 산출물을 보존하면 안 된다"


def test_stage1_zero_based_vocab_fails(storage):
    # 패딩용 0번을 침범한 오답
    wrong = solution(1).replace("len(vocab) + 1", "len(vocab)")
    result, _ = run_grade(1, wrong)
    assert not result["passed"]
    assert any("0은 패딩용" in f for f in result["feedback"])


def test_stage1_crash_fails(storage):
    result, output = run_grade(1, "raise RuntimeError('boom')")
    assert not result["passed"]
    assert "RuntimeError" in output


# ── 2단계 ──────────────────────────────────────────────


def test_stage2_reference_passes(storage):
    result, output = run_grade(2, solution(2))
    assert result["passed"], f"피드백: {result['feedback']}\n출력: {output}"


def test_stage2_no_padding_mask_fails(storage):
    # 마스킹 없이 mean(dim=1)만 쓰는 오답 — 패딩 검증에 걸려야 한다
    wrong = solution(2).replace(
        """        vectors = self.embedding(x)
        mask = (x != 0).unsqueeze(-1).float()
        summed = (vectors * mask).sum(dim=1)
        count = mask.sum(dim=1).clamp(min=1)
        return summed / count""",
        """        return self.embedding(x).mean(dim=1)""",
    )
    result, _ = run_grade(2, wrong)
    assert not result["passed"]
    assert any("패딩" in f for f in result["feedback"])


def test_stage2_missing_class_fails(storage):
    result, _ = run_grade(2, "import torch\nprint('no class here')")
    assert not result["passed"]
    assert any("MusicEmbedder" in f for f in result["feedback"])


# ── 3단계 ──────────────────────────────────────────────


def pass_stage1(storage) -> None:
    result, output = run_grade(1, solution(1))
    assert result["passed"], f"전제 조건(1단계) 실패: {result['feedback']}\n{output}"


def test_stage3_requires_stage1(storage):
    result, _ = run_grade(3, solution(3))
    assert not result["passed"]
    assert any("1단계" in f for f in result["feedback"])


def test_stage3_reference_passes(storage):
    pass_stage1(storage)
    result, output = run_grade(3, solution(3))
    assert result["passed"], f"피드백: {result['feedback']}\n출력: {output}"
    assert (storage / "music_embedder.pt").exists(), "통과 시 모델이 보존되어야 한다"


def test_stage3_untrained_model_fails(storage):
    # 학습 루프를 돌지 않고 저장만 하는 오답 — loss 기록/유사도 기준에 걸려야 한다
    pass_stage1(storage)
    wrong = solution(3).replace("for epoch in range(4):", "for epoch in range(0):")
    result, _ = run_grade(3, wrong)
    assert not result["passed"]


# ── 5단계 ──────────────────────────────────────────────


def pass_through_stage3(storage) -> None:
    pass_stage1(storage)
    result, output = run_grade(3, solution(3))
    assert result["passed"], f"전제 조건(3단계) 실패: {result['feedback']}\n{output}"


def test_stage5_requires_stage3(storage):
    result, _ = run_grade(5, solution(5))
    assert not result["passed"]
    assert any("3단계" in f for f in result["feedback"])


def test_stage5_reference_passes(storage):
    pass_through_stage3(storage)
    result, output = run_grade(5, solution(5))
    assert result["passed"], f"피드백: {result['feedback']}\n출력: {output}"
    assert (storage / "serve.py").exists(), "통과 시 serve.py가 보존되어야 한다"
    assert (storage / "embedding.npz").exists(), "서빙 자산이 생성되어야 한다"
    assert (storage / "vocab.json").exists()


def test_stage5_skip_unknown_token_fails(storage):
    # vocab에 없는 토큰을 건너뛰지 않고 KeyError가 나는 오답
    pass_through_stage3(storage)
    wrong = solution(5).replace(
        "ids = [vocab[t] for t in tokenize(title + \" \" + artist) if t in vocab]",
        "ids = [vocab[t] for t in tokenize(title + \" \" + artist)]",
    )
    result, _ = run_grade(5, wrong)
    assert not result["passed"]


def test_stage5_wrong_threshold_fails(storage):
    # duplicate 기준(0.8)을 잘못 잡은 오답
    pass_through_stage3(storage)
    wrong = solution(5).replace("sim >= 0.8", "sim >= 0.99999")
    result, _ = run_grade(5, wrong)
    assert not result["passed"]
    assert any("duplicate" in f for f in result["feedback"])
