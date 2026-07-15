"""사용자 코드 실행 부트스트랩.

샌드박스 서브프로세스 안에서 가장 먼저 실행되어 리소스 제한을 건 뒤
사용자 코드 파일을 __main__으로 실행한다.

사용법: python -I runner.py <사용자_코드_경로>
"""

import resource
import runpy
import sys

CPU_SECONDS = 30
MAX_FILE_BYTES = 10 * 1024 * 1024  # 사용자 코드가 쓸 수 있는 파일 크기 상한


def main() -> None:
    user_file = sys.argv[1]

    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS, CPU_SECONDS))
    resource.setrlimit(resource.RLIMIT_FSIZE, (MAX_FILE_BYTES, MAX_FILE_BYTES))

    # 사용자 코드 입장에서는 자기 자신이 유일한 argv가 되도록 정리
    sys.argv = [user_file]

    try:
        runpy.run_path(user_file, run_name="__main__")
    except SystemExit:
        raise
    except BaseException:
        # runner 내부 프레임을 숨기고 사용자 코드 프레임부터 traceback 출력
        import traceback

        exc_type, exc_value, tb = sys.exc_info()
        while tb is not None and tb.tb_frame.f_code.co_filename != user_file:
            tb = tb.tb_next
        traceback.print_exception(exc_type, exc_value, tb or sys.exc_info()[2])
        sys.exit(1)


if __name__ == "__main__":
    main()
