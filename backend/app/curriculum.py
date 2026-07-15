"""커리큘럼 정의: 코스 목록과 코스별 단계(지문, 시작 코드, 채점 체커, 입출력 파일).

파일 구조: app/courses/{course_id}/{lessons,starters,checks,solutions}/stageN.*
"""

from dataclasses import dataclass, field
from pathlib import Path

APP_DIR = Path(__file__).parent
DATA_DIR = APP_DIR.parent / "data"
COURSES_DIR = APP_DIR / "courses"


@dataclass(frozen=True)
class Stage:
    id: int
    course_id: str
    title: str
    input_files: tuple[str, ...] = ()  # DATA_DIR에서 샌드박스로 복사할 파일
    required_artifacts: tuple[str, ...] = ()  # 이전 단계 산출물 (채점 전제 조건)
    output_artifacts: tuple[str, ...] = ()  # 통과 시 저장소에 보존할 산출물
    gradable: bool = True  # False면 채점 없는 실습 단계 (예: K8s 터미널 실습)
    submission_filename: str = "main.py"  # 샌드박스에 저장될 제출 코드 파일명
    derived_files: tuple[str, ...] = ()  # 채점 전 storage에 생성되는 파생 자산

    @property
    def _course_dir(self) -> Path:
        return COURSES_DIR / self.course_id

    @property
    def lesson_md(self) -> str:
        return (self._course_dir / "lessons" / f"stage{self.id}.md").read_text(
            encoding="utf-8"
        )

    @property
    def starter_code(self) -> str:
        return (self._course_dir / "starters" / f"stage{self.id}.py").read_text(
            encoding="utf-8"
        )

    @property
    def checker_code(self) -> str:
        return (self._course_dir / "checks" / f"stage{self.id}.py").read_text(
            encoding="utf-8"
        )

    @property
    def has_solution(self) -> bool:
        return (self._course_dir / "solutions" / f"stage{self.id}.py").exists()

    @property
    def solution_code(self) -> str:
        return (self._course_dir / "solutions" / f"stage{self.id}.py").read_text(
            encoding="utf-8"
        )

    def setup_files(self, storage_dir: Path) -> dict[str, Path]:
        """샌드박스에 복사할 {파일명: 원본 경로}. 아직 없는 산출물은 건너뛴다."""
        files = {name: DATA_DIR / name for name in self.input_files}
        for name in self.required_artifacts + self.derived_files:
            path = storage_dir / name
            if path.exists():
                files[name] = path
        return files


@dataclass(frozen=True)
class Course:
    id: str
    title: str
    emoji: str
    level: str  # 입문 | 중급
    description: str
    tags: tuple[str, ...]
    stages: tuple[Stage, ...]

    @property
    def stage_map(self) -> dict[int, Stage]:
        return {stage.id: stage for stage in self.stages}

    @property
    def intro_md(self) -> str:
        return (COURSES_DIR / self.id / "lessons" / "intro.md").read_text(
            encoding="utf-8"
        )

    @property
    def artifact_source_stage(self) -> dict[str, int]:
        """산출물 → 만들어지는 단계 (전제 조건 미충족 안내용)."""
        return {
            artifact: stage.id
            for stage in self.stages
            for artifact in stage.output_artifacts
        }


def _stage(course_id: str, id: int, title: str, **kwargs) -> Stage:
    return Stage(id=id, course_id=course_id, title=title, **kwargs)


COURSES: dict[str, Course] = {
    course.id: course
    for course in (
        Course(
            id="pytorch-basics",
            title="PyTorch 딥러닝 기초",
            emoji="🔥",
            level="입문",
            description="텐서 연산부터 autograd, 경사하강법, 첫 신경망 분류기까지. 딥러닝의 토대를 코드로 다진다.",
            tags=("딥러닝", "PyTorch"),
            stages=(
                _stage("pytorch-basics", 1, "텐서 연산 기초"),
                _stage("pytorch-basics", 2, "autograd와 경사하강법"),
                _stage("pytorch-basics", 3, "첫 신경망 분류기"),
            ),
        ),
        Course(
            id="ml-basics",
            title="머신러닝 기초",
            emoji="📈",
            level="입문",
            description="라이브러리 없이 numpy만으로 선형회귀·로지스틱 회귀·KNN을 밑바닥부터 구현하며 원리를 이해한다.",
            tags=("머신러닝", "AI", "numpy"),
            stages=(
                _stage("ml-basics", 1, "선형회귀 밑바닥 구현"),
                _stage("ml-basics", 2, "로지스틱 회귀 분류"),
                _stage("ml-basics", 3, "KNN과 모델 평가"),
            ),
        ),
        Course(
            id="llm-basics",
            title="LLM 기초",
            emoji="🤖",
            level="중급",
            description="문자 토큰화, 어텐션 메커니즘, 미니 언어모델 학습까지 — LLM의 핵심 개념을 음악 제목 생성기로 배운다.",
            tags=("LLM", "AI", "PyTorch"),
            stages=(
                _stage(
                    "llm-basics", 1, "토큰화와 바이그램 통계",
                    input_files=("music_metadata.csv",),
                ),
                _stage("llm-basics", 2, "어텐션 메커니즘 구현"),
                _stage(
                    "llm-basics", 3, "미니 언어모델 학습",
                    input_files=("music_metadata.csv",),
                ),
            ),
        ),
        Course(
            id="data-analysis",
            title="Pandas 데이터 분석 + SQL",
            emoji="📊",
            level="입문",
            description="음악 메타데이터 1만 건을 pandas로 탐색·집계하고, 같은 질문을 SQL(sqlite3)로도 풀어본다.",
            tags=("데이터 분석", "Pandas", "SQL"),
            stages=(
                _stage(
                    "data-analysis", 1, "Pandas 탐색과 집계",
                    input_files=("music_metadata.csv",),
                ),
                _stage(
                    "data-analysis", 2, "전처리와 조인",
                    input_files=("music_metadata.csv", "duplicate_pairs.csv"),
                ),
                _stage(
                    "data-analysis", 3, "SQL로 질의하기",
                    input_files=("music_metadata.csv",),
                ),
            ),
        ),
        Course(
            id="docker-basics",
            title="Docker & 컨테이너 기초",
            emoji="🐳",
            level="입문",
            description="컨테이너 실행부터 Dockerfile 빌드, 볼륨·네트워크·포트까지 — 나만의 Docker 환경에서 컨테이너의 밑바닥을 만져본다.",
            tags=("Docker", "DevOps", "컨테이너"),
            stages=(
                _stage("docker-basics", 1, "컨테이너 실행과 라이프사이클", gradable=False),
                _stage("docker-basics", 2, "이미지와 Dockerfile", gradable=False),
                _stage("docker-basics", 3, "볼륨·네트워크·포트", gradable=False),
            ),
        ),
        Course(
            id="k8s-basics",
            title="쿠버네티스 기초",
            emoji="⛵",
            level="입문",
            description="Pod·Deployment·Service 삼총사 — 죽은 파드가 되살아나고 트래픽이 분산되는 과정을 내 클러스터에서 직접 관찰한다.",
            tags=("Kubernetes", "DevOps"),
            stages=(
                _stage("k8s-basics", 1, "Pod와 kubectl", gradable=False),
                _stage("k8s-basics", 2, "Deployment와 셀프 힐링", gradable=False),
                _stage("k8s-basics", 3, "Service와 트래픽 분산", gradable=False),
            ),
        ),
        Course(
            id="mlops",
            title="MLOps 통합 실습",
            emoji="🧪",
            level="중급",
            description="딥러닝 모델링부터 쿠버네티스 배포까지 — 중복 음악 탐지 모델을 만들고 K3s 클러스터에 서빙하는 전체 파이프라인.",
            tags=("MLOps", "PyTorch", "Kubernetes", "Docker"),
            stages=(
                _stage(
                    "mlops", 1, "데이터 전처리 및 토큰화",
                    input_files=("music_metadata.csv",),
                    output_artifacts=("tokens.pt",),
                ),
                _stage("mlops", 2, "Embedding 신경망 정의"),
                _stage(
                    "mlops", 3, "유사도 학습 및 모델 저장",
                    input_files=("music_metadata.csv", "duplicate_pairs.csv"),
                    required_artifacts=("tokens.pt",),
                    output_artifacts=("music_embedder.pt",),
                ),
                _stage(
                    "mlops", 4, "쿠버네티스 실습 — 나만의 클러스터",
                    gradable=False,
                ),
                _stage(
                    "mlops", 5, "모델 서빙 및 MLOps 통합 실습",
                    required_artifacts=("tokens.pt", "music_embedder.pt"),
                    output_artifacts=("serve.py",),
                    submission_filename="serve.py",
                    derived_files=("embedding.npz", "vocab.json"),
                ),
            ),
        ),
        Course(
            id="k8s-advanced",
            title="쿠버네티스 심화",
            emoji="☸️",
            level="중급",
            description="ConfigMap·Secret, 볼륨과 영속성, 롤링 업데이트와 헬스체크 — 실전 운영에 필요한 K8s 핵심 기능을 내 클러스터에서 실습한다.",
            tags=("Kubernetes", "DevOps"),
            stages=(
                _stage("k8s-advanced", 1, "ConfigMap과 Secret", gradable=False),
                _stage("k8s-advanced", 2, "볼륨과 데이터 영속성", gradable=False),
                _stage("k8s-advanced", 3, "롤링 업데이트와 헬스체크", gradable=False),
            ),
        ),
    )
}
