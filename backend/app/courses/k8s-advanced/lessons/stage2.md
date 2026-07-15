# 2단계: 볼륨과 데이터 영속성

파드의 파일시스템은 **파드가 죽으면 함께 사라집니다**. 데이터를 살리려면
볼륨이 필요합니다. 세 단계로 영속성이 강해지는 과정을 직접 확인합니다.

## ① 파드 파일시스템은 휘발성이다

```bash
kubectl run scratch --image=busybox --restart=Never -- sh -c \
  'echo "soon gone" > /tmp/data.txt; sleep 5'
kubectl wait --for=jsonpath='{.status.phase}'=Succeeded pod/scratch --timeout=60s
kubectl delete pod scratch
```

파드가 사라지는 순간 `/tmp/data.txt`도 사라졌습니다. 복구 방법은 없습니다.

## ② PVC로 진짜 영속성 확보

K3s에는 **local-path** 스토리지클래스가 내장되어 있습니다. PVC(PersistentVolumeClaim)는
"이만큼의 저장 공간을 주세요"라는 요청서입니다.

```bash
cat > pvc.yaml <<'EOF'
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: data-pvc
spec:
  accessModes: ["ReadWriteOnce"]
  storageClassName: local-path
  resources:
    requests:
      storage: 100Mi
EOF
kubectl apply -f pvc.yaml
kubectl get pvc          # STATUS가 Pending — 정상입니다 (아래 참고)
```

> 💡 local-path는 **첫 소비자가 나타날 때** 볼륨을 만듭니다
> (`WaitForFirstConsumer`). 파드가 붙기 전까지 Pending인 게 맞습니다.

## ③ 파드가 죽어도 데이터는 산다

```bash
cat > writer.yaml <<'EOF'
apiVersion: v1
kind: Pod
metadata:
  name: writer
spec:
  containers:
    - name: app
      image: busybox
      command: ["sh", "-c", "echo \"I survive! $(date)\" >> /data/log.txt; cat /data/log.txt; sleep 3600"]
      volumeMounts:
        - name: data
          mountPath: /data
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: data-pvc
EOF
kubectl apply -f writer.yaml
kubectl wait --for=condition=Ready pod/writer --timeout=120s
kubectl logs writer
```

이제 파드를 **죽이고 다시 만들어** 봅니다.

```bash
kubectl delete pod writer
kubectl apply -f writer.yaml
kubectl wait --for=condition=Ready pod/writer --timeout=120s
kubectl logs writer
```

**확인 포인트:** 로그에 `I survive!` 줄이 **2개** 보이면 성공 — 첫 파드가
쓴 데이터가 새 파드에서 살아 있습니다. 이것이 MLOps에서 모델 파일과
학습 데이터를 지키는 방법입니다.

## 정리

```bash
kubectl delete pod writer
kubectl delete pvc data-pvc
```
