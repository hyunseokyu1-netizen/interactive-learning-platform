# 2단계는 채점 없는 터미널 실습입니다.
#
# 아래 Docker 터미널 탭에서 지문의 명령어를 직접 입력하세요.
#
#   cat > Dockerfile <<'DOCKER'
#   FROM nginx:alpine
#   COPY index.html /usr/share/nginx/html/index.html
#   DOCKER
#   docker build -t myweb:v1 .
#
# 레이어 캐시(CACHED 표시)를 직접 확인하는 것이 목표입니다.
print("Docker 터미널 탭에서 이미지 빌드 실습을 진행하세요!")
