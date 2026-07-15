# 🧪 대화형 학습 플랫폼 (Interactive Learning Platform)

> 브라우저 안에서 코드를 실행하고, 채점받고, 나만의 쿠버네티스 클러스터에 배포까지 —
> 딥러닝과 쿠버네티스를 공부하려고 직접 만든 실습 중심 학습 사이트입니다.

| 코스 카탈로그 | 실습 화면 |
| --- | --- |
| ![코스 카탈로그 — 8개 코스 카드와 진행률](docs/catalog.png) | ![실습 화면 — 지문·에디터·터미널 3분할](docs/workspace.png) |

## 왜 만들었나

책과 강의 영상만으로는 손이 기억하지 못합니다. 지문을 읽고 → 코드를 직접 짜고 →
즉시 채점받고 → 진짜 클러스터에 배포해 보는 사이클을 한 화면에서 돌리고 싶어서,
학습 사이트 자체를 프로젝트로 만들었습니다. 이 저장소를 만드는 과정 자체가
MLOps 커리큘럼(모델 학습 → 컨테이너화 → K8s 배포)의 실전판이었습니다.

## 핵심 기능

- **3분할 워크스페이스** — 마크다운 지문 · Monaco 에디터 · Xterm.js 터미널,
  모든 경계는 드래그로 크기 조절
- **격리 샌드박스 실행** — 제출 코드는 임시 디렉터리에서 `python -I` 서브프로세스로
  실행 (CPU 30초 / 벽시계 60초 / 출력 512KB / 파일 쓰기 10MB 제한, 프로세스 그룹 단위 강제 종료),
  출력은 웹소켓으로 실시간 스트리밍
- **자동 채점 + 한국어 피드백** — 제출 코드가 실행된 샌드박스에서 체커 스크립트가 돌아
  "기대: (4, 32), 결과: (4, 12)" 수준의 구체적 피드백 제공. 통과 산출물(토큰·모델 가중치)은
  다음 단계로 자동 전달
- **진짜 쿠버네티스 터미널** — 유저 전용 K3s 클러스터 컨테이너의 셸을 PTY로 웹 터미널에
  1:1 연결. `kubectl get nodes`가 실제 API 서버의 응답을 돌려줌. Docker 코스는 별도의
  dind(Docker-in-Docker) 환경 사용
- **MLOps 전체 파이프라인** — 직접 학습시킨 PyTorch 모델을 torch 없이 numpy만으로
  추론하는 경량 서빙 이미지(325MB)로 빌드 → K3s containerd에 주입 → deployment.yaml /
  service.yaml 작성·배포 → LoadBalancer IP로 curl 검증
- **정답보기 · 진행률** — 단계별 🔑 정답 모달(읽기 전용 에디터 + 붙여넣기),
  localStorage 기반 코스 진행률

## 코스 카탈로그 (8종)

| 코스 | 수준 | 내용 |
| --- | --- | --- |
| 🔥 PyTorch 딥러닝 기초 | 입문 | 텐서 → autograd·경사하강법 → 첫 신경망 분류기 |
| 📈 머신러닝 기초 | 입문 | numpy만으로 선형회귀·로지스틱 회귀·KNN 밑바닥 구현 |
| 🤖 LLM 기초 | 중급 | 문자 토큰화·바이그램 → 어텐션 구현 → 미니 언어모델(음악 제목 생성기) |
| 📊 Pandas 데이터 분석 + SQL | 입문 | 집계·전처리·조인 → 같은 질문을 sqlite3 SQL로 |
| 🐳 Docker & 컨테이너 기초 | 입문 | 컨테이너 라이프사이클 → Dockerfile 빌드 → 볼륨·네트워크·포트 |
| ⛵ 쿠버네티스 기초 | 입문 | Pod와 kubectl → Deployment 셀프 힐링 → Service 트래픽 분산 |
| 🧪 MLOps 통합 실습 | 중급 | 중복 음악 탐지 모델 학습 → 이미지 빌드 → K3s 배포 → curl 검증 |
| ☸️ 쿠버네티스 심화 | 중급 | ConfigMap/Secret · 볼륨 영속성 · 롤링 업데이트와 헬스체크 |

딥러닝 코스들은 UCI 스타일로 시드 고정 생성한 음악 메타데이터 1만 건을 공용 교재로 씁니다.
DevOps 추천 경로: Docker 기초 → 쿠버네티스 기초 → MLOps 통합 → 쿠버네티스 심화.

## 아키텍처

```
┌─────────────────────────── Frontend (Next.js 16) ───────────────────────────┐
│  코스 카탈로그(/)  ·  실습 화면(/course/[id])                                  │
│  마크다운 지문 │ Monaco Editor │ Xterm.js (실행 로그 탭 · K8s/Docker 터미널 탭)  │
└──────────────┬────────────────────────────────┬─────────────────────────────┘
               │ WS /ws/execute (run·grade·build)│ WS /ws/terminal?env=k8s|docker
┌──────────────▼────────────────────────────────▼─────────────────────────────┐
│                        Backend (FastAPI, Python)                            │
│  executor.py  코드 실행 샌드박스 (python -I + rlimit + 프로세스 그룹 kill)      │
│  grading.py   제출 실행 → 체커 실행 → 판정 → 산출물 보존(storage/{course}/)     │
│  deploy.py    .pt → npz 추출, docker build → ctr import, 배포 검증            │
│  terminal.py  docker exec 셸을 PTY로 감싸 스트리밍 (resize 동기화)              │
└──────────────┬────────────────────────────────┬─────────────────────────────┘
               │ docker CLI                      │ docker CLI
     ┌─────────▼──────────┐            ┌─────────▼──────────┐
     │  K3s 클러스터 컨테이너 │            │  dind 컨테이너       │
     │  (rancher/k3s)      │            │  (docker:dind)     │
     └────────────────────┘            └────────────────────┘
```

코스 콘텐츠는 코드가 아니라 **폴더 규약**입니다 — 새 코스는 `curriculum.py`에 정의 하나
등록하고 `backend/app/courses/{id}/` 아래 4종 폴더만 채우면 됩니다:

```
courses/{course-id}/
├── lessons/    intro.md, stage1.md ...   # 마크다운 지문
├── starters/   stage1.py ...             # TODO 방식 시작 코드
├── checks/     stage1.py ...             # 채점 스크립트 (grade_result.json 출력)
└── solutions/  stage1.py ...             # 정답 (🔑 정답보기 + 회귀 테스트 공용)
```

## 시작하기

요구사항: Python 3.12+, Node.js 18+, Docker 데몬 (macOS는 [Colima](https://github.com/abiosoft/colima) 권장 — K8s/Docker 실습 코스에만 필요)

```bash
# 0. (K8s/Docker 실습용) 컨테이너 런타임
brew install colima docker && colima start --cpu 2 --memory 3

# 1. 백엔드 (포트 8000)
cd backend
python3 -m venv venv
./venv/bin/pip install -r requirements.txt
./venv/bin/uvicorn app.main:app --port 8000

# 2. 프론트엔드
cd frontend
npm install
npm run dev
```

브라우저에서 http://localhost:3000 → 코스 카드를 선택하면 됩니다.
K8s/Docker 터미널 첫 접속 시 실습 컨테이너가 자동 생성됩니다 (최초 1회는 이미지
다운로드로 수십 초 소요).

```bash
# 실습 환경 초기화 (컨테이너 삭제 → 다음 접속 시 재생성)
curl -X POST "http://localhost:8000/api/devops/reset?env=k8s"     # K3s
curl -X POST "http://localhost:8000/api/devops/reset?env=docker"  # dind

# 데이터셋 재생성 (시드 고정이라 결과 동일)
./venv/bin/python data/generate_dataset.py
```

## 테스트

정답 풀이는 통과하고, 대표 오답(패딩 마스킹 누락, 어텐션 스케일링 누락, 기울기 부호
오류 등)은 구체적 피드백과 함께 불합격하는지를 41개 케이스로 검증합니다.

```bash
cd backend
./venv/bin/python -m pytest tests/ -v
```

## API

| 엔드포인트 | 설명 |
| --- | --- |
| `GET /api/courses` | 코스 카탈로그 |
| `GET /api/courses/{id}` | 코스 상세 (지문·시작 코드) |
| `GET /api/courses/{id}/stages/{n}/solution` | 정답 코드 (없으면 404) |
| `WS /ws/execute` | `{type: run\|grade\|build, course, stage, code}` 실행·채점·빌드 스트리밍 |
| `WS /ws/terminal?env=k8s\|docker` | 실습 컨테이너 셸 PTY 스트리밍 |
| `POST /api/devops/verify` | MLOps 배포 파이프라인 검증 (Deployment → 파드 → Service → API 응답) |
| `POST /api/devops/reset?env=` | 실습 환경 초기화 |

## 기술 스택

**Frontend** Next.js 16 · TypeScript · Monaco Editor · Xterm.js · react-resizable-panels · Tailwind CSS
**Backend** FastAPI · PyTorch · pandas · WebSocket · pytest
**Infra** Docker (Colima) · K3s · dind

## 한계와 다음 단계

현재는 단일 유저 로컬 환경 기준입니다 (샌드박스 격리는 rlimit 수준, 세션은 `default` 고정).
멀티 유저 세션 분리, 인증, 코드 실행의 컨테이너 격리(seccomp), 진행도 서버 저장이
다음 과제입니다.
