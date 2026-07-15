# 5단계: 모델 서빙 및 MLOps 통합 실습 🏁

마지막 단계입니다. 지금까지 만든 모든 것을 하나의 파이프라인으로 연결합니다:

```
3단계 모델(.pt) → 서빙 API 작성 → 이미지 빌드 → K3s 배포 → curl 검증
```

## 왜 서빙에는 torch가 없을까?

학습 프레임워크(PyTorch)를 통째로 컨테이너에 담으면 이미지가 **2GB**를 넘습니다.
우리 모델의 추론은 결국 *임베딩 행렬에서 행을 뽑아 평균 내고 코사인 유사도를
계산*하는 것뿐이므로, 행렬만 추출하면 **numpy만으로** 서빙할 수 있습니다.
플랫폼이 여러분의 `music_embedder.pt`에서 미리 추출해 둔 파일이 샌드박스에
준비되어 있습니다.

| 파일 | 내용 |
| --- | --- |
| `embedding.npz` | 임베딩 행렬 (`weight` 키, 0번 행은 패딩) |
| `vocab.json` | 1단계에서 만든 토큰 → id 사전 |

## ① 할 일: serve.py 작성

에디터의 시작 코드를 완성하세요. FastAPI 앱에 두 엔드포인트를 구현합니다.

- `GET /health` → `{"status": "ok"}`
- `POST /similarity` — 두 곡을 받아 코사인 유사도와 중복 여부를 반환

```json
// 요청
{"song_a": {"title": "the midnight dream", "artist": "luna park"},
 "song_b": {"title": "THE MIDNIGHT DREAM (remastered)", "artist": "luna park"}}
// 응답
{"similarity": 0.97, "duplicate": true}
```

- 토큰화는 **1단계와 같은 규칙**, vocab에 없는 토큰은 건너뜁니다.
- 곡 벡터 = 토큰 벡터들의 평균. 토큰이 하나도 없으면 영벡터 → 유사도 0.
- `duplicate`는 유사도가 **0.8 이상**일 때 `true`.

완성하면 **▶ 실행**으로 자가 테스트를 확인하고 **✓ 채점**하세요.

## ② 이미지 빌드 & 클러스터 주입

채점을 통과하면 에디터 상단에 **🐳 빌드** 버튼이 활성화됩니다. 누르면 플랫폼이:

1. `serve.py` + 서빙 자산 + `Dockerfile`로 이미지를 빌드하고 (`music-embedder:v1`)
2. 여러분의 K3s 클러스터 containerd에 주입합니다.

빌드 로그가 실행 로그 터미널에 흐릅니다. 실제 현장에서는 이 과정을 CI가
수행하고 이미지를 레지스트리에 푸시합니다 — 여기서는 레지스트리 없이 직접
주입하므로 배포 시 `imagePullPolicy: Never`가 필요합니다.

## ③ K8s 터미널에서 배포

**K8s 터미널** 탭에서 매니페스트 두 개를 작성해 적용하세요.

```bash
cat > deployment.yaml <<'EOF'
apiVersion: apps/v1
kind: Deployment
metadata:
  name: music-embedder
spec:
  replicas: 2
  selector:
    matchLabels:
      app: music-embedder
  template:
    metadata:
      labels:
        app: music-embedder
    spec:
      containers:
        - name: api
          image: music-embedder:v1
          imagePullPolicy: Never
          ports:
            - containerPort: 8080
EOF

cat > service.yaml <<'EOF'
apiVersion: v1
kind: Service
metadata:
  name: music-embedder
spec:
  type: LoadBalancer
  selector:
    app: music-embedder
  ports:
    - port: 80
      targetPort: 8080
EOF

kubectl apply -f deployment.yaml -f service.yaml
kubectl get pods -w        # 2개가 Running이 될 때까지 (Ctrl+C로 종료)
```

## ④ 로드밸런서로 API 테스트

```bash
kubectl get svc music-embedder    # EXTERNAL-IP 확인
IP=$(kubectl get svc music-embedder -o jsonpath='{.status.loadBalancer.ingress[0].ip}')

wget -qO- http://$IP/health

wget -qO- --header 'Content-Type: application/json' \
  --post-data '{"song_a":{"title":"the midnight dream","artist":"luna park"},"song_b":{"title":"THE MIDNIGHT DREAM (remastered)","artist":"luna park"}}' \
  http://$IP/similarity
```

같은 곡의 변형이므로 높은 유사도(`duplicate: true`)가 나와야 합니다.
전혀 다른 곡으로도 바꿔서 시험해 보세요.

## ⑤ 파이프라인 최종 검증

에디터 상단의 **🔍 배포 검증** 버튼을 누르면 플랫폼이 전체 파이프라인을
점검합니다: Deployment 존재 → 파드 Ready → Service 연결 → `/health` →
`/similarity` 실제 응답. 모든 항목에 ✔가 뜨면 **MLOps 파이프라인 완주**입니다! 🎉
