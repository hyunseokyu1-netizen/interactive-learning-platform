# 2단계: 이미지와 Dockerfile

**이미지 = 컨테이너의 설계도**이자, 읽기 전용 **레이어들의 겹침**입니다.
Dockerfile의 명령 한 줄이 레이어 한 장이 되고, 안 바뀐 레이어는 캐시로
재사용됩니다 — 빌드가 빨라지는 비밀입니다.

## ① 이미지 뜯어보기

```bash
docker pull alpine
docker images                    # 크기 비교: alpine은 ~8MB
docker history nginx:alpine      # 이미지를 구성하는 레이어 목록
```

**확인 포인트:** `history` 출력의 각 줄이 레이어입니다. nginx:alpine도
결국 alpine 위에 레이어를 쌓은 것임을 볼 수 있습니다.

## ② 첫 Dockerfile

간단한 웹 페이지를 담은 나만의 nginx 이미지를 만듭니다.

```bash
mkdir /myapp && cd /myapp

cat > index.html <<'EOF'
<h1>my first docker image</h1>
EOF

cat > Dockerfile <<'EOF'
FROM nginx:alpine
COPY index.html /usr/share/nginx/html/index.html
EOF

docker build -t myweb:v1 .
docker images | head -3
```

- `FROM`: 어떤 이미지 위에 쌓을 것인가 (베이스 레이어)
- `COPY`: 빌드 컨텍스트(현재 폴더)의 파일을 이미지 안으로
- `-t myweb:v1`: 이름:태그

## ③ 만든 이미지 실행

```bash
docker run -d --name myweb myweb:v1
docker exec myweb wget -qO- http://localhost
```

**확인 포인트:** `<h1>my first docker image</h1>`가 출력되면, 여러분이 만든
이미지가 실제로 서비스 중입니다.

## ④ 레이어 캐시 체험

index.html만 바꾸고 다시 빌드해 보세요.

```bash
echo "<h1>version 2</h1>" > index.html
docker build -t myweb:v2 .
```

**확인 포인트:** `FROM` 단계에 `CACHED`가 표시됩니다. 바뀐 `COPY` 레이어만
다시 만들어졌습니다. **자주 바뀌는 파일일수록 Dockerfile 아래쪽에** 두는 것이
빌드 최적화의 제1원칙인 이유입니다.

```bash
docker images | grep myweb    # v1, v2가 대부분의 레이어를 공유
```

## ⑤ 정리

```bash
docker rm -f myweb
docker rmi myweb:v1 myweb:v2   # 이미지 삭제
```

## 핵심 정리

- 이미지는 읽기 전용 레이어의 스택, 컨테이너는 그 위의 쓰기 가능한 한 겹
- `docker build`는 Dockerfile을 위에서부터 실행하며 레이어 생성, 변경 없으면 캐시
- MLOps 코스 5단계의 🐳 빌드 버튼이 내부적으로 하는 일이 바로 이것입니다
