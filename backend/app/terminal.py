"""웹 터미널 ↔ K3s 컨테이너 셸의 PTY 스트리밍 세션."""

import asyncio
import codecs
import fcntl
import logging
import os
import pty
import signal
import struct
import termios
from collections.abc import Awaitable, Callable

logger = logging.getLogger("uvicorn.error")

# 출력 콜백: 디코딩된 텍스트
TextCallback = Callable[[str], Awaitable[None]]


class TerminalSession:
    """docker exec -it <container> sh 프로세스를 PTY로 감싸 스트리밍한다."""

    def __init__(self, container: str, prompt_label: str = "k8s") -> None:
        self._container = container
        self._prompt_label = prompt_label
        self._master_fd: int | None = None
        self._process: asyncio.subprocess.Process | None = None
        self._decoder = codecs.getincrementaldecoder("utf-8")(errors="replace")

    async def start(self, on_output: TextCallback, on_exit: Callable[[], Awaitable[None]]) -> None:
        master_fd, slave_fd = pty.openpty()
        self._master_fd = master_fd

        # 컨테이너에 bash가 없으므로(busybox 기반) sh(ash) 사용.
        # ash는 bash식 \w를 모르므로 $PWD와 리터럴 ANSI 코드로 프롬프트 구성.
        self._process = await asyncio.create_subprocess_exec(
            "docker", "exec", "-it",
            "-e", f"PS1=\x1b[1;32m{self._prompt_label}\x1b[0m:$PWD $ ",
            self._container, "sh",
            stdin=slave_fd,
            stdout=slave_fd,
            stderr=slave_fd,
            start_new_session=True,
        )
        os.close(slave_fd)

        loop = asyncio.get_running_loop()
        queue: asyncio.Queue[bytes | None] = asyncio.Queue()

        def on_readable() -> None:
            try:
                data = os.read(master_fd, 65536)
            except OSError:
                data = b""
            if data:
                queue.put_nowait(data)
            else:  # EOF: 셸 종료
                loop.remove_reader(master_fd)
                queue.put_nowait(None)

        loop.add_reader(master_fd, on_readable)

        async def pump() -> None:
            try:
                while True:
                    chunk = await queue.get()
                    if chunk is None:
                        break
                    await on_output(self._decoder.decode(chunk))
            finally:
                await on_exit()

        self._pump_task = asyncio.create_task(pump())

    def write(self, data: str) -> None:
        if self._master_fd is not None:
            try:
                os.write(self._master_fd, data.encode("utf-8"))
            except OSError:
                pass

    def resize(self, cols: int, rows: int) -> None:
        if self._master_fd is None:
            return
        cols = max(2, min(int(cols), 500))
        rows = max(2, min(int(rows), 300))
        winsize = struct.pack("HHHH", rows, cols, 0, 0)
        try:
            fcntl.ioctl(self._master_fd, termios.TIOCSWINSZ, winsize)
        except OSError:
            pass

    async def close(self) -> None:
        process = self._process
        if process is not None and process.returncode is None:
            try:
                os.killpg(os.getpgid(process.pid), signal.SIGKILL)
            except (ProcessLookupError, PermissionError):
                pass
            await process.wait()
        if self._master_fd is not None:
            asyncio.get_running_loop().remove_reader(self._master_fd)
            try:
                os.close(self._master_fd)
            except OSError:
                pass
            self._master_fd = None
