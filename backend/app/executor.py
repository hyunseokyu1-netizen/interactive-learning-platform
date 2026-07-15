"""사용자 파이썬 코드를 격리된 서브프로세스에서 실행하고 출력을 스트리밍한다.

Phase 2 격리 수준: 임시 디렉터리 + isolated 모드(-I) + CPU/파일 크기 rlimit
+ 벽시계 타임아웃 + 프로세스 그룹 단위 강제 종료.
프로덕션에서는 Docker/gVisor + seccomp으로 대체 예정 (plan.md 2.3절).
"""

import asyncio
import contextlib
import os
import shutil
import signal
import sys
import tempfile
import time
from collections.abc import Awaitable, Callable
from pathlib import Path

RUNNER_PATH = Path(__file__).parent / "runner.py"
WALL_TIMEOUT_SECONDS = 60
OUTPUT_LIMIT_BYTES = 512 * 1024  # 스트리밍 출력 총량 상한

# 이벤트 콜백: (stream 이름 "stdout"/"stderr", 텍스트)
OutputCallback = Callable[[str, str], Awaitable[None]]


class CodeExecutor:
    """웹소켓 세션 하나당 하나씩 만들어지는 실행기. 동시에 1개 프로세스만 허용."""

    def __init__(self) -> None:
        self._process: asyncio.subprocess.Process | None = None

    @property
    def is_running(self) -> bool:
        return self._process is not None and self._process.returncode is None

    async def run(
        self,
        code: str,
        on_output: OutputCallback,
        *,
        filename: str = "main.py",
        workdir: str | None = None,
        setup_files: dict[str, Path] | None = None,
        timeout: float = WALL_TIMEOUT_SECONDS,
    ) -> dict:
        """코드를 실행하고 {exit_code, duration_ms, timed_out, truncated}를 반환한다.

        workdir을 넘기면 해당 디렉터리를 재사용하고 삭제하지 않는다
        (채점처럼 사용자 실행 → 체커 실행이 같은 산출물을 공유해야 할 때).
        setup_files는 {샌드박스 내 파일명: 원본 경로} 형태로 실행 전에 복사된다.
        """
        if self.is_running:
            raise RuntimeError("이미 실행 중인 코드가 있습니다.")

        started = time.monotonic()
        timed_out = False
        truncated = False

        with contextlib.ExitStack() as stack:
            if workdir is None:
                workdir = stack.enter_context(
                    tempfile.TemporaryDirectory(prefix="sandbox_")
                )
            for name, src in (setup_files or {}).items():
                shutil.copy(src, Path(workdir) / name)

            user_file = Path(workdir) / filename
            user_file.write_text(code, encoding="utf-8")

            self._process = await asyncio.create_subprocess_exec(
                sys.executable,
                "-I",  # isolated: 환경변수/사용자 site-packages 무시
                "-u",  # unbuffered: 실시간 스트리밍
                str(RUNNER_PATH),
                str(user_file),
                cwd=workdir,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                start_new_session=True,  # 프로세스 그룹 분리 → 자식까지 일괄 kill
            )
            process = self._process

            sent_bytes = 0

            async def pump(stream: asyncio.StreamReader, name: str) -> None:
                nonlocal sent_bytes, truncated
                while True:
                    chunk = await stream.read(4096)
                    if not chunk:
                        break
                    if truncated:
                        continue  # 상한 초과 후에는 버리기만 한다
                    sent_bytes += len(chunk)
                    if sent_bytes > OUTPUT_LIMIT_BYTES:
                        truncated = True
                        await on_output(
                            "stderr",
                            "\n[출력이 512KB를 초과하여 이후 내용은 생략됩니다]\n",
                        )
                        self._kill(process)
                        continue
                    await on_output(name, chunk.decode("utf-8", errors="replace"))

            pumps = asyncio.gather(
                pump(process.stdout, "stdout"),
                pump(process.stderr, "stderr"),
            )

            try:
                await asyncio.wait_for(process.wait(), timeout=timeout)
            except asyncio.TimeoutError:
                timed_out = True
                self._kill(process)
                await process.wait()
            finally:
                await pumps
                self._process = None

        return {
            "exit_code": process.returncode,
            "duration_ms": int((time.monotonic() - started) * 1000),
            "timed_out": timed_out,
            "truncated": truncated,
        }

    def stop(self) -> bool:
        """실행 중인 프로세스를 강제 종료한다. 종료 대상이 있었으면 True."""
        if self.is_running:
            self._kill(self._process)
            return True
        return False

    @staticmethod
    def _kill(process: asyncio.subprocess.Process) -> None:
        if process.returncode is not None:
            return
        try:
            os.killpg(os.getpgid(process.pid), signal.SIGKILL)
        except (ProcessLookupError, PermissionError):
            pass
