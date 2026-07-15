"""MLOps 학습 플랫폼 백엔드 API 서버.

실행: uvicorn app.main:app --reload --port 8000
"""

import asyncio
import logging

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware

from . import deploy, grading, k8s_sandbox
from .curriculum import COURSES, Stage
from .executor import CodeExecutor
from .k8s_sandbox import K8sSandboxError
from .terminal import TerminalSession

logger = logging.getLogger("uvicorn.error")

app = FastAPI(title="MLOps Learning Platform API")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1)(:\d+)?",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
async def health() -> dict:
    return {"status": "ok"}


@app.get("/api/courses")
async def list_courses() -> dict:
    return {
        "courses": [
            {
                "id": course.id,
                "title": course.title,
                "emoji": course.emoji,
                "level": course.level,
                "description": course.description,
                "tags": list(course.tags),
                "stageCount": len(course.stages),
                "gradableCount": sum(1 for s in course.stages if s.gradable),
            }
            for course in COURSES.values()
        ]
    }


@app.get("/api/courses/{course_id}")
async def get_course(course_id: str) -> dict:
    course = COURSES.get(course_id)
    if course is None:
        raise HTTPException(status_code=404, detail="코스를 찾을 수 없습니다.")
    return {
        "id": course.id,
        "title": course.title,
        "emoji": course.emoji,
        "intro": course.intro_md,
        "stages": [
            {
                "id": stage.id,
                "title": stage.title,
                "lesson": stage.lesson_md,
                "starterCode": stage.starter_code,
                "gradable": stage.gradable,
                "hasSolution": stage.has_solution,
                "submissionFilename": stage.submission_filename,
            }
            for stage in course.stages
        ],
    }


@app.get("/api/courses/{course_id}/stages/{stage_id}/solution")
async def get_solution(course_id: str, stage_id: int) -> dict:
    course = COURSES.get(course_id)
    stage = course.stage_map.get(stage_id) if course else None
    if stage is None or not stage.has_solution:
        raise HTTPException(status_code=404, detail="해당 단계의 정답이 없습니다.")
    return {"code": stage.solution_code}


def _find_stage(course_id: str | None, stage_id) -> Stage | None:
    course = COURSES.get(course_id) if course_id else None
    return course.stage_map.get(stage_id) if course else None


@app.websocket("/ws/execute")
async def ws_execute(websocket: WebSocket) -> None:
    """Monaco Editor의 코드를 받아 샌드박스에서 실행하고 출력을 스트리밍한다.

    수신: {"type": "run", "code": str} | {"type": "stop"}
    송신: {"type": "ready" | "start" | "stdout" | "stderr" | "exit" | "error", ...}
    """
    await websocket.accept()
    executor = CodeExecutor()
    send_lock = asyncio.Lock()
    run_task: asyncio.Task | None = None

    async def send(payload: dict) -> None:
        async with send_lock:
            await websocket.send_json(payload)

    async def on_output(stream: str, text: str) -> None:
        await send({"type": stream, "data": text})

    async def run_code(code: str, course_id: str | None, stage_id) -> None:
        try:
            # 단계가 지정되면 데이터셋·이전 산출물을 샌드박스에 준비해 준다
            setup = None
            stage = _find_stage(course_id, stage_id)
            if stage is not None:
                storage = grading.course_storage(course_id)
                if stage.derived_files and all(
                    (storage / a).exists() for a in stage.required_artifacts
                ):
                    deploy.ensure_serving_assets(storage)
                setup = stage.setup_files(storage)
            result = await executor.run(code, on_output, setup_files=setup)
            await send(
                {
                    "type": "exit",
                    "exitCode": result["exit_code"],
                    "durationMs": result["duration_ms"],
                    "timedOut": result["timed_out"],
                    "truncated": result["truncated"],
                }
            )
        except Exception:
            logger.exception("코드 실행 중 서버 오류")
            await send({"type": "error", "message": "서버 내부 오류로 실행에 실패했습니다."})

    async def grade_code(code: str, course_id: str, stage_id: int) -> None:
        try:
            result = await grading.grade(course_id, stage_id, code, on_output, executor)
            await send(
                {
                    "type": "grade_result",
                    "course": course_id,
                    "stage": stage_id,
                    "passed": result["passed"],
                    "feedback": result["feedback"],
                }
            )
        except Exception:
            logger.exception("채점 중 서버 오류")
            await send({"type": "error", "message": "서버 내부 오류로 채점에 실패했습니다."})

    async def build_image() -> None:
        async def on_build_output(text: str) -> None:
            await send({"type": "stdout", "data": text})

        try:
            await deploy.build_and_import(
                "default", grading.course_storage("mlops"), on_build_output
            )
            await send({"type": "build_result", "ok": True})
        except K8sSandboxError as e:
            await send({"type": "build_result", "ok": False, "message": str(e)})
        except Exception:
            logger.exception("이미지 빌드 중 서버 오류")
            await send(
                {"type": "build_result", "ok": False, "message": "서버 내부 오류로 빌드에 실패했습니다."}
            )

    await send({"type": "ready"})

    try:
        while True:
            message = await websocket.receive_json()
            msg_type = message.get("type")

            if msg_type in ("run", "grade"):
                if executor.is_running or (run_task and not run_task.done()):
                    await send({"type": "error", "message": "이미 실행 중입니다. 먼저 중지하세요."})
                    continue
                code = message.get("code", "")
                if not code.strip():
                    await send({"type": "error", "message": "실행할 코드가 비어 있습니다."})
                    continue
                course_id = message.get("course")
                stage_id = message.get("stage")
                if msg_type == "grade":
                    stage = _find_stage(course_id, stage_id)
                    if stage is None or not stage.gradable:
                        await send({"type": "error", "message": f"채점할 수 없는 단계입니다: {course_id}/{stage_id}"})
                        continue
                    await send({"type": "start", "mode": "grade"})
                    run_task = asyncio.create_task(grade_code(code, course_id, stage_id))
                else:
                    await send({"type": "start", "mode": "run"})
                    run_task = asyncio.create_task(run_code(code, course_id, stage_id))

            elif msg_type == "build":
                if executor.is_running or (run_task and not run_task.done()):
                    await send({"type": "error", "message": "이미 실행 중입니다. 먼저 중지하세요."})
                    continue
                await send({"type": "start", "mode": "build"})
                run_task = asyncio.create_task(build_image())

            elif msg_type == "stop":
                stopped = executor.stop()
                if not stopped:
                    await send({"type": "error", "message": "실행 중인 코드가 없습니다."})

            else:
                await send({"type": "error", "message": f"알 수 없는 메시지 타입: {msg_type}"})

    except WebSocketDisconnect:
        pass
    finally:
        executor.stop()
        if run_task is not None:
            run_task.cancel()


@app.post("/api/devops/verify")
async def verify_deployment() -> dict:
    """Phase 5 최종 검증: Deployment → Service → 서빙 API 응답까지 점검한다."""
    try:
        return await deploy.verify_deployment("default")
    except K8sSandboxError as e:
        return {"ok": False, "checks": [{"label": "클러스터 연결", "ok": False, "detail": str(e)}]}


@app.post("/api/devops/reset")
async def reset_environment(env: str = "k8s") -> dict:
    """실습 환경을 삭제해 초기 상태로 되돌린다. 다음 터미널 접속 시 재생성된다.

    env=k8s(기본): K3s 클러스터, env=docker: Docker 실습(dind) 환경.
    """
    try:
        if env == "docker":
            await k8s_sandbox.reset_docker_env("default")
            return {"ok": True, "message": "Docker 실습 환경이 초기화되었습니다. 터미널을 다시 연결하세요."}
        await k8s_sandbox.reset_cluster("default")
        return {"ok": True, "message": "클러스터가 초기화되었습니다. 터미널을 다시 연결하세요."}
    except K8sSandboxError as e:
        return {"ok": False, "message": str(e)}


@app.websocket("/ws/terminal")
async def ws_terminal(websocket: WebSocket) -> None:
    """Xterm.js ↔ 실습 컨테이너 셸의 1:1 PTY 스트리밍.

    쿼리 파라미터 env=k8s(기본)|docker 로 연결할 실습 환경을 고른다.
    수신: {"type": "stdin", "data": str} | {"type": "resize", "cols": int, "rows": int}
    송신: {"type": "stdout", "data": str} | {"type": "status", "message": str}
          | {"type": "ready"} | {"type": "exit"} | {"type": "error", "message": str}
    """
    await websocket.accept()
    env = websocket.query_params.get("env", "k8s")
    send_lock = asyncio.Lock()
    closed = asyncio.Event()

    async def send(payload: dict) -> None:
        if closed.is_set():
            return
        async with send_lock:
            try:
                await websocket.send_json(payload)
            except Exception:
                closed.set()

    async def on_status(message: str) -> None:
        await send({"type": "status", "message": message})

    try:
        if env == "docker":
            container = await k8s_sandbox.ensure_docker_env("default", on_status=on_status)
        else:
            container = await k8s_sandbox.ensure_cluster("default", on_status=on_status)
    except K8sSandboxError as e:
        await send({"type": "error", "message": str(e)})
        await websocket.close()
        return

    session = TerminalSession(container, prompt_label="docker" if env == "docker" else "k8s")

    async def on_exit() -> None:
        await send({"type": "exit"})

    await session.start(
        on_output=lambda text: send({"type": "stdout", "data": text}),
        on_exit=on_exit,
    )
    await send({"type": "ready"})

    try:
        while True:
            message = await websocket.receive_json()
            msg_type = message.get("type")
            if msg_type == "stdin":
                session.write(str(message.get("data", "")))
            elif msg_type == "resize":
                session.resize(message.get("cols", 80), message.get("rows", 24))
    except WebSocketDisconnect:
        pass
    finally:
        closed.set()
        await session.close()
