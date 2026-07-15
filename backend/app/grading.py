"""채점 오케스트레이션: 사용자 코드 실행 → 체커 실행 → 결과 판정 → 산출물 보존."""

import json
import shutil
import tempfile
from pathlib import Path

from . import deploy
from .curriculum import COURSES
from .executor import CodeExecutor, OutputCallback

STORAGE_DIR = Path(__file__).parent.parent / "storage"


def course_storage(course_id: str) -> Path:
    """코스별 산출물 저장소 경로."""
    return STORAGE_DIR / course_id


async def grade(
    course_id: str,
    stage_id: int,
    code: str,
    on_output: OutputCallback,
    executor: CodeExecutor,
) -> dict:
    """단계를 채점하고 {passed: bool, feedback: list[str]}를 반환한다."""
    course = COURSES[course_id]
    stage = course.stage_map[stage_id]
    storage = course_storage(course_id)
    storage.mkdir(parents=True, exist_ok=True)

    missing = [a for a in stage.required_artifacts if not (storage / a).exists()]
    if missing:
        source = course.artifact_source_stage
        steps = ", ".join(f"{source[a]}단계({a})" for a in missing)
        return {
            "passed": False,
            "feedback": [f"이전 단계 산출물이 없습니다. 먼저 {steps}를 통과하세요."],
        }

    if stage.derived_files:
        # 서빙 자산(embedding.npz 등)을 모델에서 추출해 storage에 준비
        deploy.ensure_serving_assets(storage)

    workdir = tempfile.mkdtemp(prefix="grade_")
    try:
        await on_output("stdout", "[채점] 제출 코드를 실행합니다...\n")
        run_result = await executor.run(
            code,
            on_output,
            workdir=workdir,
            filename=stage.submission_filename,
            setup_files=stage.setup_files(storage),
        )
        if run_result["timed_out"]:
            return {
                "passed": False,
                "feedback": ["제출 코드가 제한 시간(60초)을 초과했습니다."],
            }
        if run_result["exit_code"] != 0:
            return {
                "passed": False,
                "feedback": [
                    "제출 코드가 오류로 종료되었습니다. 터미널의 에러 로그를 확인하세요."
                ],
            }

        await on_output("stdout", "\n[채점] 검증을 시작합니다...\n")
        check_result = await executor.run(
            stage.checker_code,
            on_output,
            filename="_checker.py",
            workdir=workdir,
        )

        result_file = Path(workdir) / "grade_result.json"
        if check_result["exit_code"] != 0 or not result_file.exists():
            return {
                "passed": False,
                "feedback": ["채점기가 결과를 내지 못했습니다. 출력 로그를 확인하세요."],
            }
        result = json.loads(result_file.read_text(encoding="utf-8"))

        if result["passed"]:
            for artifact in stage.output_artifacts:
                src = Path(workdir) / artifact
                if src.exists():
                    shutil.copy(src, storage / artifact)
        return result
    finally:
        shutil.rmtree(workdir, ignore_errors=True)
