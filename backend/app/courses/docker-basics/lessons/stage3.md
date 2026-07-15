# 3단계: 볼륨·네트워크·포트

컨테이너는 기본적으로 **고립**되어 있습니다. 파일은 컨테이너와 함께 사라지고,
컨테이너끼리는 서로를 모르고, 바깥에서 접속할 수도 없습니다. 이 셋을 뚫는
방법이 볼륨, 네트워크, 포트 매핑입니다.

## ① 볼륨 — 컨테이너가 죽어도 데이터는 산다

먼저 볼륨 없이:

```bash
docker run --name temp alpine sh -c 'echo "gone soon" > /data.txt'
docker rm temp        # 컨테이너와 함께 /data.txt도 소멸
```

이제 볼륨과 함께:

```bash
docker volume create mydata
docker run --rm -v mydata:/data alpine sh -c 'echo "I survive!" >> /data/log.txt'
docker run --rm -v mydata:/data alpine cat /data/log.txt
```

**확인 포인트:** 두 번째 컨테이너에서 `I survive!`가 읽힙니다. 컨테이너는
두 번 태어나고 죽었지만 볼륨의 데이터는 살아있습니다. 한 번 더 실행하면
줄이 2개가 됩니다 (`>>`는 append).

> 💡 쿠버네티스 심화 코스의 PVC가 이 개념의 클러스터 버전입니다.

## ② 네트워크 — 컨테이너끼리 이름으로 통신

```bash
docker network create mynet
docker run -d --name web --network mynet nginx:alpine
docker run --rm --network mynet alpine wget -qO- http://web | head -4
```

**확인 포인트:** alpine 컨테이너가 `http://web`이라는 **이름**으로 nginx에
접속했습니다. 같은 네트워크 안에서는 컨테이너 이름이 곧 DNS 이름입니다 —
쿠버네티스 Service 이름 통신의 원형입니다.

```bash
# 네트워크가 다르면? (기본 bridge에서 시도)
docker run --rm alpine wget -qO- --timeout=3 http://web
```

**확인 포인트:** `bad address 'web'` — 다른 네트워크에서는 이름이 안 풀립니다.
격리가 기본, 연결은 명시적으로.

## ③ 포트 매핑 — 바깥세상에 문 열기

```bash
docker run -d --name public-web -p 8080:80 nginx:alpine
wget -qO- http://localhost:8080 | head -4
```

**확인 포인트:** `-p 8080:80`은 "호스트(dind)의 8080 포트를 컨테이너의 80으로
연결"입니다. 이제 컨테이너 밖(여러분이 있는 셸)에서 localhost:8080으로
nginx에 닿습니다.

## ④ 정리

```bash
docker rm -f web public-web
docker network rm mynet
docker volume rm mydata
```

## 코스 완주 🎉

컨테이너 실행 → 이미지 빌드 → 볼륨·네트워크·포트까지, Docker의 뼈대를 모두
만졌습니다. 이제 **쿠버네티스 기초** 코스에서 이 컨테이너들을 자동으로
관리하는 법을 배워 보세요 — Pod는 컨테이너의 포장, Service는 `--network`의
진화형, PV는 볼륨의 클러스터 버전입니다.
