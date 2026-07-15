# 2단계: Deployment와 셀프 힐링

쿠버네티스의 진짜 힘은 **"원하는 상태(desired state)를 선언하면, 현실을
거기에 맞춰 준다"**는 것입니다. Deployment는 "이 파드가 N개 떠 있어야 한다"는
선언이고, 쿠버네티스는 그 약속을 지키기 위해 끊임없이 일합니다.

## ① Deployment 만들기

```bash
kubectl create deployment web --image=nginx:alpine --replicas=3
kubectl rollout status deployment/web --timeout=180s
kubectl get pods -l app=web -o wide
```

**확인 포인트:** 파드 3개가 Running이고, 이름이 `web-<해시>-<랜덤>` 형태입니다.
Deployment가 파드들을 찍어내는 공장이라는 뜻입니다.

## ② 셀프 힐링 — 파드를 죽여보자

```bash
VICTIM=$(kubectl get pods -l app=web -o name | head -1)
echo "삭제할 파드: $VICTIM"
kubectl delete $VICTIM
kubectl get pods -l app=web
```

**확인 포인트:** 하나를 지웠는데 **여전히 3개**입니다 (하나는 AGE가 어린 새
파드). 1단계에서 파드를 지우면 끝이었지만, Deployment 소속 파드는 "3개
유지" 약속 때문에 즉시 재생됩니다. 이것이 **셀프 힐링**이며, 새벽에 서버가
죽어도 알람이 안 울리는 이유입니다.

## ③ 스케일링 — 숫자 하나 바꾸기

```bash
kubectl scale deployment web --replicas=6
kubectl get pods -l app=web
kubectl scale deployment web --replicas=2
kubectl get pods -l app=web
```

**확인 포인트:** 6개로 늘 때는 새 파드가 생기고, 2개로 줄 때는 잉여 파드가
Terminating 됩니다. 트래픽이 몰릴 때 서버를 늘리는 일이 명령 한 줄입니다.

## ④ 선언이 저장되는 곳

```bash
kubectl get deployment web -o yaml | head -25
kubectl describe deployment web | head -15
```

**확인 포인트:** `spec.replicas: 2` — 여러분이 선언한 "원하는 상태"가 API
서버에 저장되어 있고, 컨트롤러가 현실과 이 값을 계속 비교합니다.

## ⑤ 정리 (다음 단계에서 다시 만듭니다)

```bash
kubectl delete deployment web
kubectl get pods    # 소속 파드들이 함께 사라진다
```

## 핵심 정리

- 파드는 필멸자, Deployment는 파드를 원하는 개수로 유지하는 관리자
- `delete pod` → 즉시 재생, `scale` → 숫자만 바꾸면 증설/축소
- 문제 해결 순서: `get pods` → `describe`(Events) → `logs`
