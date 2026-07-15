# 1단계: 컨테이너 실행과 라이프사이클

**컨테이너 = 격리된 환경에서 도는 프로세스**입니다. 가상머신처럼 보이지만
부팅도 OS도 없이 프로세스 하나가 뜨는 것뿐이라 1초 만에 시작됩니다.

## ① 첫 컨테이너

**Docker 터미널** 탭에서:

```bash
docker run alpine echo "hello from container"
```

**확인 포인트:** 처음이라 `Unable to find image ... Pulling`이 뜬 뒤
메시지가 출력됩니다. 방금 일어난 일: 이미지 다운로드 → 컨테이너 생성 →
`echo` 실행 → 종료. 컨테이너의 수명 = 안에서 도는 명령의 수명입니다.

```bash
docker ps          # 실행 중인 컨테이너: 없음 (echo는 이미 끝났으니까)
docker ps -a       # 종료된 컨테이너까지: 방금 것이 Exited 상태로 보임
```

## ② 백그라운드 컨테이너와 로그

이번엔 계속 살아있는 프로세스(웹서버)를 띄웁니다.

```bash
docker run -d --name web nginx:alpine
docker ps                  # web이 Up 상태
docker logs web            # nginx 시작 로그
```

- `-d`: 백그라운드(detached) 실행
- `--name`: 이름 부여 (안 주면 랜덤 이름)

## ③ 실행 중인 컨테이너 안으로 들어가기

```bash
docker exec -it web sh
```

이제 컨테이너 **안**입니다. 둘러보세요:

```bash
hostname           # 컨테이너 ID가 곧 호스트명
ps aux             # 프로세스가 nginx 몇 개뿐 — 이게 격리의 실체
cat /etc/os-release # 호스트와 다른 OS (Alpine Linux)
exit               # 다시 바깥으로
```

**확인 포인트:** `ps aux`에 nginx 관련 프로세스만 보입니다. 컨테이너는
"자기만의 세계"에 있다고 착각하는 프로세스입니다.

## ④ 중지, 재시작, 삭제

```bash
docker stop web            # 정중히 종료 (SIGTERM)
docker ps -a               # Exited 상태
docker start web           # 같은 컨테이너를 다시 시작 (데이터 유지)
docker rm -f web           # 강제 삭제
docker container prune -f  # 종료된 컨테이너 일괄 정리
```

**확인 포인트:** `stop` 후에도 `start`로 되살릴 수 있지만, `rm` 하면 컨테이너의
쓰기 레이어(안에서 만든 파일)까지 완전히 사라집니다. 데이터를 지키는 방법은
3단계(볼륨)에서 배웁니다.

## 핵심 정리

| 명령 | 역할 |
| --- | --- |
| `docker run` | 이미지 → 새 컨테이너 생성·실행 |
| `docker ps` / `-a` | 실행 중 / 전체 컨테이너 목록 |
| `docker logs` | 컨테이너 stdout/stderr 확인 |
| `docker exec -it` | 실행 중인 컨테이너에 셸 접속 |
| `docker stop/start/rm` | 라이프사이클 제어 |
