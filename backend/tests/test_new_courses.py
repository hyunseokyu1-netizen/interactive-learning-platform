"""신규 코스(pytorch-basics, ml-basics, llm-basics, data-analysis) 채점 검증.

각 채점 가능한 단계에 대해: 정답 풀이는 통과, 대표 오답은 불합격.
"""

import asyncio
from pathlib import Path

import pytest

from app import grading
from app.curriculum import COURSES
from app.executor import CodeExecutor

COURSES_DIR = Path(__file__).parent.parent / "app" / "courses"


def solution(course_id: str, stage_id: int) -> str:
    return (COURSES_DIR / course_id / "solutions" / f"stage{stage_id}.py").read_text(
        encoding="utf-8"
    )


def run_grade(course_id: str, stage_id: int, code: str) -> tuple[dict, str]:
    output: list[str] = []

    async def on_output(stream: str, text: str) -> None:
        output.append(text)

    async def main() -> dict:
        return await grading.grade(course_id, stage_id, code, on_output, CodeExecutor())

    return asyncio.run(main()), "".join(output)


@pytest.fixture(autouse=True)
def isolated_storage(tmp_path, monkeypatch):
    monkeypatch.setattr(grading, "STORAGE_DIR", tmp_path)


NEW_GRADABLE = [
    (course_id, stage.id)
    for course_id in ("pytorch-basics", "ml-basics", "llm-basics", "data-analysis")
    for stage in COURSES[course_id].stages
    if stage.gradable
]


@pytest.mark.parametrize("course_id,stage_id", NEW_GRADABLE)
def test_solution_passes(course_id, stage_id):
    result, output = run_grade(course_id, stage_id, solution(course_id, stage_id))
    assert result["passed"], (
        f"{course_id} stage{stage_id} 정답이 불합격: {result['feedback']}\n{output[-2000:]}"
    )


@pytest.mark.parametrize("course_id,stage_id", NEW_GRADABLE)
def test_empty_submission_fails(course_id, stage_id):
    result, _ = run_grade(course_id, stage_id, "print('나는 아무것도 하지 않았다')")
    assert not result["passed"], f"{course_id} stage{stage_id}가 빈 제출을 통과시킴"


# 대표 오답 케이스: 개념 오류가 피드백에 잡히는지
def test_pytorch_stage2_no_zero_grad_fails():
    wrong = solution("pytorch-basics", 2).replace(
        "    w.grad.zero_()\n    b.grad.zero_()\n", ""
    )
    result, _ = run_grade("pytorch-basics", 2, wrong)
    assert not result["passed"]


def test_llm_stage2_no_scaling_fails():
    wrong = solution("llm-basics", 2).replace(" / math.sqrt(d)", "")
    result, _ = run_grade("llm-basics", 2, wrong)
    assert not result["passed"]


def test_ml_stage2_wrong_gradient_sign_fails():
    wrong = solution("ml-basics", 2).replace(
        "w -= lr * X.T @ (p - y) / len(y)", "w += lr * X.T @ (p - y) / len(y)"
    )
    result, _ = run_grade("ml-basics", 2, wrong)
    assert not result["passed"]
