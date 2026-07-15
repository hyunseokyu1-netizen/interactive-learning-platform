# 4단계: 쿠버네티스 실습 — 나만의 클러스터

이제 화면 아래 터미널의 **K8s 터미널** 탭으로 이동하세요. 여러분만을 위한
격리된 K3s 쿠버네티스 클러스터의 셸에 연결됩니다. 여기서 치는 명령은
실제 쿠버네티스 API 서버가 처리합니다 — 시뮬레이션이 아닙니다.

> ⏳ 처음 접속하면 클러스터 준비에 수십 초가 걸릴 수 있습니다.

## ① 클러스터 살펴보기

```bash
kubectl get nodes
kubectl get pods -A
```

- `get nodes`: 클러스터를 구성하는 노드 목록. 여러분의 클러스터는 노드 1개짜리 K3s입니다.
- `get pods -A`: 모든 네임스페이스의 파드. `kube-system`에 쿠버네티스 자신을 구성하는
  파드(coredns, metrics-server 등)가 보입니다.

## ② 첫 배포: nginx 웹서버 2개

```bash
kubectl create deployment web --image=nginx:alpine --replicas=2
kubectl get pods -w
```

`-w`(watch)로 파드가 `ContainerCreating` → `Running`으로 바뀌는 과정을 지켜보세요.
(멈추려면 `Ctrl+C`)

**Deployment**는 "nginx 파드가 항상 2개 떠 있어야 한다"는 선언입니다.
파드 하나를 지워 보세요 — 쿠버네티스가 즉시 새 파드를 만들어 2개를 유지합니다.

```bash
kubectl delete pod $(kubectl get pods -l app=web -o name | head -1)
kubectl get pods
```

## ③ 서비스로 노출하고 접속하기

파드는 언제든 죽고 다시 생기므로 IP가 바뀝니다. **Service**는 파드 집합에
고정된 주소를 부여합니다.

```bash
kubectl expose deployment web --port=80
kubectl get service web
```

`CLUSTER-IP` 열의 주소(예: 10.43.x.x)로 접속해 봅시다.

```bash
wget -qO- http://$(kubectl get svc web -o jsonpath='{.spec.clusterIP}') | head -4
```

nginx의 HTML이 출력되면 성공입니다. 이 고정 IP가 요청을 두 파드로 분산합니다.

> 💡 파드 안에서는 `http://web` 같은 DNS 이름으로 서비스를 찾을 수 있습니다.
> 지금 우리의 셸은 파드가 아니라 **노드** 위에 있어서 클러스터 DNS를 쓰지 못하고
> ClusterIP로 직접 접속한 것입니다. 직접 확인해 보세요:
>
> ```bash
> kubectl run tester --rm -it --image=busybox --restart=Never -- wget -qO- http://web
> ```

## ④ 스케일링과 정리

```bash
kubectl scale deployment web --replicas=4
kubectl get pods
kubectl delete deployment web
kubectl delete service web
```

## 상태가 유지됩니다

이 클러스터는 브라우저를 새로고침해도 살아 있습니다. 처음부터 다시 하고
싶다면 클러스터 초기화 API를 호출하세요:

```bash
# (호스트 머신 터미널에서)
curl -X POST http://localhost:8000/api/devops/reset
```

## 다음 단계 예고

Phase 5에서는 3단계에서 학습한 `music_embedder.pt` 모델을 컨테이너 이미지로
패키징하고, 방금 배운 Deployment/Service로 이 클러스터에 직접 배포합니다.
