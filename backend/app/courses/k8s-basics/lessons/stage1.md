# 1단계: Pod와 kubectl

**Pod = 쿠버네티스가 다루는 최소 단위**입니다. 컨테이너를 한 겹 감싼
포장이라고 생각하면 됩니다 (보통 파드 하나 = 컨테이너 하나).

## ① 클러스터 인사하기

**K8s 터미널** 탭에서:

```bash
kubectl get nodes                # 클러스터를 구성하는 머신 목록
kubectl get pods                 # 내 파드: 아직 없음
kubectl get pods -A              # 시스템 파드까지 전부
```

**확인 포인트:** `-A`(모든 네임스페이스)로 보면 `kube-system`에 coredns 등이
돌고 있습니다 — 쿠버네티스 자신도 파드로 움직입니다.

## ② 첫 파드 띄우기

```bash
kubectl run hello --image=nginx:alpine
kubectl get pods -w              # ContainerCreating → Running (Ctrl+C로 종료)
```

`docker run`과 비슷해 보이지만 결정적 차이: 명령은 **"이런 파드를 원한다"는
선언을 API 서버에 제출**한 것이고, 실제 실행은 쿠버네티스가 알아서 합니다.

## ③ 파드 관찰하기 — 운영의 4대 도구

```bash
kubectl describe pod hello       # 상세 정보 + 하단 Events가 디버깅의 핵심
kubectl logs hello               # 컨테이너 stdout (docker logs와 동일)
kubectl exec -it hello -- sh     # 안으로 들어가기 (docker exec와 동일)
# 안에서: hostname; exit
kubectl get pod hello -o yaml | head -20   # 쿠버네티스가 실제로 저장한 선언 전문
```

**확인 포인트:** `describe`의 Events 섹션에 Scheduled → Pulling → Created →
Started 흐름이 기록되어 있습니다. 문제가 생기면 항상 여기부터 봅니다.

## ④ 파드는 필멸자다

```bash
kubectl delete pod hello
kubectl get pods                 # 아무도 되살리지 않는다
```

**확인 포인트:** 삭제된 파드는 **그걸로 끝**입니다. `docker rm`과 같습니다.
"죽으면 자동으로 되살아나는" 마법은 파드가 아니라 다음 단계의
**Deployment**가 부립니다.

## 핵심 정리

| kubectl | docker 대응 | 역할 |
| --- | --- | --- |
| `run` / `delete pod` | `run` / `rm` | 파드 생성/삭제 |
| `logs` | `logs` | 로그 |
| `exec -it` | `exec -it` | 셸 접속 |
| `describe` | `inspect` | 상세 + **이벤트** |
