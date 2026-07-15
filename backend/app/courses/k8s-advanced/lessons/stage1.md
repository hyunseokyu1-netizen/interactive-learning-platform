# 1단계: ConfigMap과 Secret

설정값을 이미지에 구워 넣으면 환경(개발/운영)마다 이미지를 다시 빌드해야
합니다. 쿠버네티스는 설정을 **ConfigMap**(일반 설정)과 **Secret**(민감 정보)으로
분리해 **배포 시점에 주입**합니다.

## ① ConfigMap 만들기

```bash
kubectl create configmap app-config \
  --from-literal=APP_MODE=production \
  --from-literal=LOG_LEVEL=info

kubectl get configmap app-config -o yaml
```

## ② Secret 만들기

```bash
kubectl create secret generic db-secret \
  --from-literal=DB_PASSWORD=s3cr3t-pw

kubectl get secret db-secret -o yaml
```

**확인 포인트:** Secret의 값이 평문이 아니라 base64로 인코딩되어 있습니다.
디코딩해 보세요 (인코딩이지 암호화가 아니라는 것도 확인!):

```bash
kubectl get secret db-secret -o jsonpath='{.data.DB_PASSWORD}' | base64 -d; echo
```

## ③ 파드에 환경변수로 주입

```bash
cat > envtest.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: envtest
spec:
  containers:
    - name: app
      image: busybox
      command: ["sh", "-c", "env | grep -E 'APP_MODE|LOG_LEVEL|DB_PASSWORD'; sleep 3600"]
      envFrom:
        - configMapRef:
            name: app-config
      env:
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: DB_PASSWORD
EOF
kubectl apply -f envtest.yaml
kubectl wait --for=condition=Ready pod/envtest --timeout=120s
kubectl logs envtest
```

**확인 포인트:** 로그에 `APP_MODE=production`, `DB_PASSWORD=s3cr3t-pw`가 보이면
성공 — 이미지는 그대로인데 설정이 주입됐습니다.

## ④ 설정 변경이 반영되는가?

```bash
kubectl create configmap app-config --from-literal=APP_MODE=staging \
  --from-literal=LOG_LEVEL=debug -o yaml --dry-run=client | kubectl apply -f -
kubectl logs envtest | head -3
```

**확인 포인트:** 로그는 여전히 `production`입니다. 환경변수 주입은 **파드 시작
시점**에 고정되기 때문 — 반영하려면 파드를 재시작해야 합니다. (볼륨 마운트
방식은 자동 갱신됩니다 — 2단계에서 볼륨을 배웁니다.)

## 정리

```bash
kubectl delete pod envtest
kubectl delete configmap app-config
kubectl delete secret db-secret
```
