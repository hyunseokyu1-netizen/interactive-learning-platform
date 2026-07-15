# 대화형 학습 플랫폼

브라우저 안에서 코드를 실행하고, 채점받고, 나만의 쿠버네티스 클러스터에
배포까지 하는 멀티 코스 학습 플랫폼. 원 계획은 [Plan.md](./Plan.md) 참고
(MLOps 코스로 완료, 이후 멀티 코스로 확장).

## 실행 방법

```bash
# 0. 컨테이너 런타임 (K8s 실습용, 최초 1회 설치: brew install colima docker)
colima start --cpu 2 --memory 3

# 1. 백엔드 (FastAPI, 포트 8000)
cd backend
./venv/bin/uvicorn app.main:app --port 8000

# 2. 프론트엔드 (Next.js)
cd frontend
npm run dev -- --port 3001   # 3000은 다른 프로젝트가 사용 중이면 변경
```

브라우저에서 http://localhost:3001 접속 → 코스 카드를 선택.

## 코스 카탈로그

| 코스 | 수준 | 내용 |
| --- | --- | --- |
| 🔥 PyTorch 딥러닝 기초 | 입문 | 텐서 → autograd·경사하강법 → 첫 신경망 분류기 |
| 📈 머신러닝 기초 | 입문 | numpy만으로 선형회귀·로지스틱 회귀·KNN 밑바닥 구현 |
| 🤖 LLM 기초 | 중급 | 문자 토큰화·바이그램 → 어텐션 구현 → 미니 언어모델(제목 생성기) |
| 📊 Pandas 데이터 분석 + SQL | 입문 | 집계·전처리·조인 → 같은 질문을 sqlite3 SQL로 |
| 🐳 Docker & 컨테이너 기초 | 입문 | 컨테이너 라이프사이클 → Dockerfile 빌드 → 볼륨·네트워크·포트 (dind 터미널 실습) |
| ⛵ 쿠버네티스 기초 | 입문 | Pod와 kubectl → Deployment 셀프 힐링 → Service 트래픽 분산 (터미널 실습) |
| 🧪 MLOps 통합 실습 | 중급 | 임베딩 모델 학습 → 이미지 빌드 → K3s 배포 → curl 검증 |
| ☸️ 쿠버네티스 심화 | 중급 | ConfigMap/Secret, 볼륨 영속성, 롤링 업데이트·헬스체크 (터미널 실습) |

DevOps 추천 경로: Docker 기초 → 쿠버네티스 기초 → MLOps 통합 → 쿠버네티스 심화.

메인(`/`)이 카드형 카탈로그, `/course/{id}`가 3분할 실습 화면(지문·에디터·터미널).
채점 통과 기록은 localStorage에 저장되어 카탈로그에 진행률로 표시된다.

## 구조

| 경로 | 역할 |
| --- | --- |
| `frontend/` | Next.js 16 + Monaco Editor + Xterm.js |
| `backend/app/courses/{id}/` | 코스별 콘텐츠: `lessons/`(지문 md) `starters/`(시작 코드) `checks/`(채점기) `solutions/`(정답) |
| `backend/app/curriculum.py` | 코스·단계 정의 (새 코스는 여기 + 콘텐츠 4종 폴더만 추가하면 됨) |
| `backend/storage/{course}/` | 코스별 통과 산출물 (tokens.pt, music_embedder.pt 등) |

## API / 웹소켓

- `GET /api/courses` — 카탈로그, `GET /api/courses/{id}` — 커리큘럼 상세
- `GET /api/courses/{id}/stages/{n}/solution` — 정답 코드 (없으면 404)
- WS `/ws/execute` — `{type: run|grade, course, stage, code}` 실행·채점 스트리밍,
  `{type: build}` mlops 서빙 이미지 빌드
- WS `/ws/terminal?env=k8s|docker` — 실습 컨테이너(K3s 또는 dind) 셸 PTY 스트리밍
- `POST /api/devops/verify` — mlops 5단계 배포 파이프라인 검증
- `POST /api/devops/reset?env=k8s|docker` — 실습 환경 초기화

## 샌드박스

사용자 코드는 임시 디렉터리에서 `python -I`(isolated) 서브프로세스로 실행되며
CPU 30초 / 벽시계 60초 / 출력 512KB / 파일 쓰기 10MB 제한이 걸린다.
채점은 제출 코드 실행 → 같은 디렉터리에서 체커 실행 → `grade_result.json` 판정.

```bash
# 데이터셋 재생성 (시드 고정)
./venv/bin/python data/generate_dataset.py

# 채점 유닛 테스트 (정답은 통과, 오답은 불합격하는지 검증)
./venv/bin/python -m pytest tests/ -v
```

## 터미널 실습 환경

터미널 패널의 실습 탭은 코스에 따라 다른 컨테이너 셸에 PTY로 연결된다.
둘 다 첫 접속 시 자동 생성되고 재시작에도 유지된다.

| 탭 | 컨테이너 | 사용 코스 |
| --- | --- | --- |
| K8s 터미널 | `mlops-k3s-default` (rancher/k3s, privileged) | k8s-basics, mlops, k8s-advanced |
| Docker 터미널 | `mlops-dind-default` (docker:dind, privileged, TLS off) | docker-basics |

- 초기화: `curl -X POST "http://localhost:8000/api/devops/reset?env=k8s|docker"`
- 완전 삭제: `docker rm -f mlops-k3s-default mlops-dind-default`

## 진행 상황

- [x] Phase 1~5 — plan.md 마일스톤 전체 (2026-07-13): 3분할 UI, 코드 샌드박스,
      MLOps 커리큘럼·채점, K3s 웹 터미널, 모델 서빙 배포 파이프라인
- [x] 정답보기 (2026-07-13): 단계별 🔑 버튼 + 읽기전용 모달
- [x] 멀티 코스 카탈로그 (2026-07-14): 코스 6종, 카드형 메인, localStorage 진행률
- [x] Docker & K8s 기초 코스 (2026-07-14): dind 실습 터미널 추가, 코스 8종으로 확장

이후 과제: 멀티 유저 세션, 인증, Docker 기반 코드 실행 격리 강화(seccomp),
진행도 DB 저장.
