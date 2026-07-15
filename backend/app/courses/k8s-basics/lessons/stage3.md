# 3단계: Service와 트래픽 분산

파드는 죽고 다시 태어날 때마다 **IP가 바뀝니다**. 바뀌는 IP를 쫓아다닐 수는
없으니, 쿠버네티스는 **Service**라는 고정된 문패를 세우고 뒤의 파드들에게
트래픽을 나눠 줍니다.

## ① 배포 + 파드 IP 확인

```bash
kubectl create deployment web --image=nginx:alpine --replicas=2
kubectl rollout status deployment/web --timeout=180s
kubectl get pods -l app=web -o wide     # IP 열을 눈여겨보세요
```

## ② Service 만들기

```bash
kubectl expose deployment web --port=80
kubectl get service web
kubectl get endpoints web
```

**확인 포인트:** `endpoints`에 파드 2개의 IP가 등록되어 있습니다. Service는
**라벨 셀렉터**(`app=web`)로 파드를 찾아 목록을 실시간 유지합니다.

## ③ 고정 주소로 접속

```bash
IP=$(kubectl get svc web -o jsonpath='{.spec.clusterIP}')
echo "Service IP: $IP"
wget -qO- http://$IP | head -4
```

**확인 포인트:** nginx HTML이 나옵니다. 파드가 아니라 **Service의 고정 IP**로
접속했고, 요청은 뒤의 두 파드 중 하나로 분산됐습니다.

## ④ 파드가 바뀌어도 문패는 그대로

```bash
kubectl delete pod $(kubectl get pods -l app=web -o name | head -1)
kubectl get endpoints web       # 새 파드 IP로 자동 갱신됨
wget -qO- http://$IP | head -1  # 여전히 접속됨
```

**확인 포인트:** 파드 IP는 바뀌었지만 Service IP로의 접속은 끊기지 않았습니다.
이것이 "계속 바뀌는 파드에 어떻게 접속하는가"의 답입니다.

## ⑤ 클러스터 안에서는 이름으로

파드 안에서는 DNS로 Service를 찾을 수 있습니다 (Docker 기초 3단계의
`--network` 이름 통신과 같은 원리).

```bash
kubectl run tester --rm -it --restart=Never --image=busybox -- \
  wget -qO- http://web | head -4
```

**확인 포인트:** `http://web` — IP 없이 서비스 이름만으로 접속됐습니다.

## ⑥ 정리

```bash
kubectl delete deployment web
kubectl delete service web
```

## 코스 완주 🎉

Pod(최소 단위) → Deployment(원하는 상태 유지) → Service(고정 접점과 분산)
— 쿠버네티스의 뼈대를 모두 다뤘습니다. 다음 추천:

- **MLOps 통합 실습**: 직접 학습시킨 모델을 이 삼총사로 배포
- **쿠버네티스 심화**: ConfigMap/Secret, 볼륨, 롤링 업데이트와 헬스체크
