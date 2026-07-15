# 3단계: 롤링 업데이트와 헬스체크

운영의 두 가지 숙제: **배포 중에도 서비스가 끊기지 않아야 하고**(롤링 업데이트),
**죽은 컨테이너는 알아서 되살아나야 합니다**(헬스체크). 둘 다 쿠버네티스의
기본기입니다.

## ① 배포 준비

```bash
kubectl create deployment web --image=nginx:1.25-alpine --replicas=3
kubectl rollout status deployment/web --timeout=180s
kubectl get pods -l app=web
```

## ② 롤링 업데이트 — 한 번에 하나씩 교체

이미지 버전을 올리고, 교체 과정을 실시간으로 지켜봅니다.

```bash
kubectl set image deployment/web nginx=nginx:1.27-alpine
kubectl rollout status deployment/web
kubectl get pods -l app=web
```

**확인 포인트:** `rollout status` 출력에서 "1 out of 3 new replicas..." 처럼
**점진적으로** 교체되는 것을 볼 수 있습니다. 서비스는 한순간도 0개가 되지
않았습니다.

## ③ 롤백 — 실수했다면 되돌리기

존재하지 않는 이미지로 "사고"를 내 봅니다.

```bash
kubectl set image deployment/web nginx=nginx:does-not-exist
kubectl get pods -l app=web        # ImagePullBackOff 파드 등장
```

**확인 포인트:** 새 파드는 `ImagePullBackOff`지만 **기존 파드 3개는 여전히
Running** — 쿠버네티스는 새 버전이 정상임을 확인하기 전까지 옛 버전을
지우지 않습니다. 이제 되돌립니다.

```bash
kubectl rollout undo deployment/web
kubectl rollout status deployment/web
kubectl rollout history deployment/web
```

## ④ Liveness Probe — 죽으면 자동 재시작

30초 뒤 헬스 파일을 스스로 지워 "고장 나는" 파드를 만듭니다.

```bash
cat > liveness.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: flaky
spec:
  containers:
    - name: app
      image: busybox
      command: ["sh", "-c", "touch /tmp/healthy; sleep 30; rm /tmp/healthy; sleep 600"]
      livenessProbe:
        exec:
          command: ["cat", "/tmp/healthy"]
        initialDelaySeconds: 5
        periodSeconds: 5
EOF
kubectl apply -f liveness.yaml
```

40초쯤 기다린 뒤:

```bash
kubectl get pod flaky                  # RESTARTS 숫자 확인
kubectl describe pod flaky | tail -8   # "Liveness probe failed" 이벤트
```

**확인 포인트:** RESTARTS가 1 이상 — 헬스체크 실패를 감지하고 쿠버네티스가
**사람 개입 없이** 컨테이너를 재시작했습니다.

## 정리

```bash
kubectl delete deployment web
kubectl delete pod flaky
```

## 코스 완주 🎉

ConfigMap/Secret, 볼륨, 롤링 업데이트와 헬스체크 — 실전 운영의 핵심 3종을
모두 실습했습니다. 이 개념들은 MLOps 코스 5단계의 모델 서빙 배포에 그대로
적용할 수 있습니다 (예: 서빙 파드에 livenessProbe로 `/health` 지정).
