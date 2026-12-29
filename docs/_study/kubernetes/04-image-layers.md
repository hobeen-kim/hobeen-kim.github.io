---
title: "이미지는 층으로 쌓인다"
description: "이미지를 열어 층과 설정을 보고, 컨테이너가 고친 파일이 어디에 적히는지 따라간다. 이미지 여럿이 자리를 덜 차지하는 까닭과, 같은 태그가 어제와 오늘 다른 이미지를 가리키는 까닭을 실제 출력으로 확인한다."
date: 2026-12-24
tags: [도커, 이미지, 레이어, 태그, 다이제스트, 멀티 플랫폼]
prev: /study/kubernetes/03-namespaces-cgroups
next: /study/kubernetes/05-dockerfile
---

# 이미지는 층으로 쌓인다

## 면접 질문

::: details Q1. (기본) 이미지의 층이란 무엇이고, 층으로 나누면 무엇이 좋은가?
층은 바로 아래까지 쌓인 것에서 달라진 파일만 담은 묶음이다. 이미지는 이런 층 여러 장과, 무엇을 실행할지 같은 설정 한 장으로 이루어진다. 층으로 나누면 같은 층을 여러 이미지가 함께 쓸 수 있다. 그래서 디스크를 덜 차지하고, 받거나 올릴 때 이미 있는 층은 건너뛴다.
:::

::: details Q2. (기본) 같은 이미지로 컨테이너를 여럿 띄워도 파일이 섞이지 않는 까닭은 무엇인가?
이미지의 층은 읽기만 하고, 컨테이너마다 그 위에 자기만 쓰는 얇은 층을 하나씩 얹기 때문이다. 파일을 고치면 아래층의 것을 위로 베껴 와서 고치고, 지우면 위층에 가림 표시를 남긴다. 아래층은 그대로라서 다른 컨테이너에게는 아무 일도 없다. 컨테이너를 지우면 이 쓰기 계층도 함께 사라진다.
:::

::: details Q3. (기본) 운영에서 `latest` 태그를 쓰지 않는 까닭은 무엇인가?
`latest`는 가장 새것이라는 뜻이 아니라 태그를 적지 않았을 때 붙는 이름일 뿐이고, 다른 이미지로 옮겨 붙을 수 있다. 그래서 언제 받았느냐에 따라 서버마다 다른 판이 돌고, 문제가 생겨도 어느 판이었는지 알 수 없고, 앞의 판으로 되돌릴 이름도 없다. 판 번호를 적고, 한 글자도 달라지면 안 되는 곳에는 다이제스트까지 적는다.
:::

::: details Q4. (심화) 큰 파일을 받아서 쓰고 지웠는데 이미지가 작아지지 않는다. 왜 그런가?
받은 층과 지운 층이 다르기 때문이다. 지우는 일은 위층에 가림 표시를 남길 뿐, 아래층에 든 파일을 없애지 못한다. 겉으로는 보이지 않아도 이미지를 받는 사람은 그 파일까지 받는다. 비밀번호가 든 파일이라면 층을 풀어 꺼내 볼 수도 있다. 처음부터 넣지 않거나, 같은 층 안에서 받고 지워야 한다.
:::

::: details Q5. (심화) 맥에서 만든 이미지가 서버에서 `exec format error`를 내고 꺼진다. 무엇이 문제인가?
이미지에 든 실행 파일이 서버의 CPU와 맞지 않는 것이다. 애플 실리콘 맥은 arm64이고 서버는 amd64인 경우가 많다. 공식 이미지는 한 이름 아래에 CPU별 이미지를 모두 두고 인덱스가 맞는 것을 골라 주지만, 맥에서 그냥 구운 이미지에는 arm64용 하나만 들어 있다. 서버의 CPU에 맞춰 굽거나 둘 다 구워 한 이름에 담는다.
:::

::: info 학습 목표
- 이미지의 층과 설정을 명령으로 열어 보고, 어느 줄이 크기를 차지하는지 가려낼 수 있다.
- 컨테이너가 고치고 지운 파일이 어디에 적히는지 설명할 수 있다.
- 지운 파일이 이미지에 남는 경우를 알아볼 수 있다.
- 태그와 다이제스트를 견주어, 어디에 무엇을 적을지 고를 수 있다.
- CPU가 맞지 않아 뜨지 않는 이미지를 진단할 수 있다.
:::

소라와 개발자가 농장의 화면을 내줄 nginx의 설정을 함께 맞춰 보다가 이상한 것을 찾았다. 둘 다 같은 이미지를 쓰는 줄 알았는데 nginx의 판이 달랐다. 도커를 봄부터 써 온 개발자의 노트북에서는 이렇게 나온다.

```bash
docker run --rm nginx:alpine sh -c 'nginx -v'
```

```text
nginx version: nginx/1.29.8
```

소라는 이번 주에 도커를 깔았다. 글자 하나 다르지 않은 명령을 쳤는데 답은 이랬다.

```text
nginx version: nginx/1.31.11
```

1장에서 이미지를 쓰면 어디서나 같은 것이 뜬다고 했다. 이름이 같은데 속이 다르다면 그 말이 무너진다. 이름이 어떻게 붙는지 알려면 먼저 그 이름이 붙은 물건이 무엇인지 보아야 한다. 그래서 소라는 이미지를 하나 열어 보기로 했다.

## 1. 이미지 속을 열어 보기

열어 볼 것은 다음 장에서 farm-api의 바탕이 될 파이썬 이미지다. `docker history`는 이미지가 어떤 순서로 만들어졌는지 보여 준다. 옵션 없이 치면 칸이 많아서 두 칸만 골랐다.

```bash
docker pull python:3.14-alpine
docker history --format 'table {{.CreatedBy}}\t{{.Size}}' python:3.14-alpine
```

```text
…

CREATED BY                                      SIZE
CMD ["python3"]                                 0B
RUN /bin/sh -c set -eux;  for src in idle3 p…   16.4kB
RUN /bin/sh -c set -eux;   apk add --no-cach…   46.6MB
ENV PYTHON_SHA256=700b6544c39dab58dcde2d9358…   0B
ENV PYTHON_VERSION=3.14.11                      0B
RUN /bin/sh -c set -eux;  apk add --no-cache…   2.91MB
ENV LANG=C.UTF-8                                0B
ENV PATH=/usr/local/bin:/usr/local/sbin:/usr…   0B
CMD ["/bin/sh"]                                 0B
ADD alpine-minirootfs-3.25.1-aarch64.tar.gz …   9.31MB
```

새것이 위에 오므로 아래에서 위로 읽는다. 맨 아랫줄은 알파인 리눅스의 파일 9.31MB를 넣은 것이다. 그 위에 인증서와 시간대 정보를 2.91MB, 파이썬을 46.6MB 깔았고, 마지막으로 `python3`을 `python`으로도 부를 수 있게 짧은 이름을 몇 개 만들었다. 앞머리의 `RUN`이나 `ENV` 같은 말은 이미지를 만드는 파일에 적는 명령이고, 5장에서 직접 써 본다.

크기가 있는 줄은 넷이고 나머지는 모두 0B다. 크기가 있는 줄마다 **층**(layer)이 하나씩 생겼다. 층은 바로 아래까지 쌓인 것에서 달라진 파일만 담은 묶음이다. 2장에서 이미지를 받을 때 `Pull complete`가 여러 줄 찍힌 것도 층을 하나씩 받고 있어서였다. 0B인 줄은 파일을 건드리지 않고 설정만 바꾼 것이다. 환경 변수(`ENV`)나 띄우면 실행할 명령(`CMD`)이 여기에 든다.

층이 정말 파일 묶음인지는 풀어 보면 안다. `docker save`는 이미지를 통째로 파일로 꺼내 준다. 층이 하나뿐인 알파인으로 해 본다.

```bash
mkdir alpine && docker save alpine:3 | tar x -C alpine
cd alpine/blobs/sha256
tar tf $(ls -S | head -1) | head -5
```

```text
bin/
bin/arch
bin/ash
bin/base64
bin/bbconfig
```

가장 큰 파일이 층이다. 묶음을 푸는 `tar`로 바로 열리고, 안에는 `/bin/ash` 같은 리눅스의 파일들이 그대로 들어 있다. 파일과 폴더 519개를 묶은 압축 파일, 그것이 층이다. 같은 폴더에 있는 작은 파일 가운데 하나는 설정을 적은 글이다. 설정은 명령으로도 볼 수 있다.

```bash
docker image inspect -f '{{json .Config}}' alpine:3
```

```text
{"Env":["PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"],"Cmd":["/bin/sh"],"WorkingDir":"/"}
```

2장에서 알파인을 그냥 띄웠을 때 `/bin/sh`가 실행된 것은 여기에 그렇게 적혀 있어서였다. 이미지는 이렇게 층 몇 장과 설정 한 장이 전부다. 커널은 어디에도 없다. 그래서 이미지가 가상 머신보다 훨씬 작다.

## 2. 읽기만 하는 층과 쓰는 층

층이 묶음으로 따로 있다면 컨테이너는 어떻게 파일 시스템 하나를 보는 것일까. 게다가 2장에서는 `web`의 화면을 고쳐도 `web2`는 그대로였다. 이번에는 컨테이너 안에서 파일을 하나 만들고, 하나 고치고, 하나 지운 다음 무엇이 달라졌는지 도커에게 물어본다.

```bash
docker run -d --name memo python:3.14-alpine sleep 3600
docker exec memo sh -c 'echo hello > /memo.txt; echo "# changed" >> /etc/profile; rm /etc/motd'
docker diff memo
```

```text
31d6c9988f8b6adfcac3e51ff367496837ecc2851252ffed603fe73748b04027

A /memo.txt
C /etc
C /etc/profile
D /etc/motd
```

`A`는 새로 생긴 것(added), `C`는 바뀐 것(changed), `D`는 지워진 것(deleted)이다. 도커가 이것을 바로 아는 까닭은 바뀐 것만 따로 모아 두기 때문이다. 이미지의 층은 모두 읽기만 할 수 있고, 컨테이너를 만들 때 그 위에 빈 층을 하나 더 얹는다. 컨테이너가 쓰는 것은 모두 이 층에 적힌다. 이것을 **쓰기 계층**(writable layer)이라고 한다.

![이미지의 층 넷 위에 쓰기 계층이 얹혀 있고, 만들고 고치고 지운 흔적이 쓰기 계층에만 적힌 모습](/images/study-kubernetes/04-overlay-light.png)
![이미지의 층 넷 위에 쓰기 계층이 얹혀 있고, 만들고 고치고 지운 흔적이 쓰기 계층에만 적힌 모습](/images/study-kubernetes/04-overlay-dark.png)

투명한 필름을 겹쳐 놓고 위에서 내려다보는 것과 같다. 컨테이너가 파일을 찾으면 위층부터 살펴 먼저 나온 것을 보여 준다. 이렇게 여러 폴더를 겹쳐 하나로 보이게 하는 것이 리눅스 커널의 오버레이 파일 시스템(OverlayFS)이다.

셋을 하나씩 따라가 보자. `/memo.txt`는 아래에 없던 것이니 위층에 적으면 그만이다. `/etc/profile`은 아래층에 있지만 거기에는 쓸 수 없다. 그래서 커널이 파일을 통째로 위층에 베껴 온 다음 그것을 고친다. 고칠 때 비로소 베낀다고 해서 이 방식을 카피 온 라이트(copy-on-write)라고 부른다. 큰 파일은 한 글자만 고쳐도 전부 베끼게 되므로, 데이터베이스처럼 큰 파일을 자꾸 고치는 앱은 여기에 두지 않는다. 그런 데이터를 둘 곳은 [8장](/study/kubernetes/08-volumes)에서 배운다.

`/etc/motd`를 지운 것이 가장 묘하다. 아래층의 파일은 지울 수 없으니, 위층에 "이 이름은 없는 것으로 친다"는 가림 표시(whiteout)를 남긴다. 컨테이너에게는 사라진 것으로 보이지만 파일은 아래에 그대로 있다. 같은 이미지로 하나를 더 띄워 보면 드러난다.

```bash
docker run -d --name memo2 python:3.14-alpine sleep 3600
docker exec memo2 ls /memo.txt /etc/motd
```

```text
f4810b3a1d152a933e8989e8c4e3003ae24b66c0626d8e4c0522aa7685f32b2d

/etc/motd
ls: /memo.txt: No such file or directory
```

`memo`가 지운 `/etc/motd`가 `memo2`에는 멀쩡히 있고, `memo`가 만든 파일은 없다. 아래의 층은 함께 보고 위의 쓰기 계층은 저마다 갖고 있으니 섞일 일이 없다.

### 지운 파일은 아래에 남는다

가림 표시는 이미지를 만들 때 골칫거리가 된다. 이미지의 층도 처음에는 누군가의 쓰기 계층이었다. `docker commit`은 컨테이너의 쓰기 계층을 굳혀 이미지의 새 층으로 만드는 명령이다. 이것으로 50MB짜리 로그가 든 이미지를 만들고, 그 로그를 지운 이미지를 하나 더 만든다.

```bash
docker run --name writer alpine:3 dd if=/dev/zero of=/big.log bs=1M count=50
docker commit writer log:1
docker run --name cleaner log:1 rm /big.log
docker commit cleaner log:2
docker run --rm log:2 ls /big.log
docker history --format 'table {{.CreatedBy}}\t{{.Size}}' log:2
```

```text
…
ls: /big.log: No such file or directory

CREATED BY                                      SIZE
rm /big.log                                     4.1kB
dd if=/dev/zero of=/big.log bs=1M count=50      52.4MB
CMD ["/bin/sh"]                                 0B
ADD alpine-minirootfs-3.25.1-aarch64.tar.gz …   9.31MB
```

`log:2`로 띄운 컨테이너에는 로그가 보이지 않는다. 그런데 이력에는 52.4MB가 그대로 있고, 지운 일은 그 위에 층을 하나 더 얹었을 뿐이다. 지웠는데 오히려 4.1kB가 늘었다. 이 이미지를 받는 사람은 보이지도 않는 로그까지 받게 된다. 로그가 아니라 비밀번호가 든 파일이었다면 더 큰 일이다. 1절처럼 층을 풀면 누구나 꺼내 볼 수 있다. 크기를 줄이는 법과 비밀값을 넣지 않는 법은 [6장](/study/kubernetes/06-small-safe-images)이 맡는다.

`docker commit`은 층이 생기는 모습을 보려고 썼다. 실제로 이미지를 만들 때는 무엇을 했는지 글로 남는 Dockerfile을 쓰고, 그것이 5장의 이야기다.

## 3. 층을 나눠 쓰기

층은 읽기만 하니 여럿이 함께 써도 탈이 없다. 컨테이너끼리만 그런 것이 아니라 이미지끼리도 그렇다. 알파인 이미지와 파이썬 이미지의 층을 차례로 뽑아 본다. 층의 이름은 길어서 앞부분만 남겼다.

```bash
docker image inspect -f '{{range .RootFS.Layers}}{{println .}}{{end}}' alpine:3
docker image inspect -f '{{range .RootFS.Layers}}{{println .}}{{end}}' python:3.14-alpine
```

```text
sha256:9a47fce9f536…

sha256:9a47fce9f536…
sha256:3b77ae6f3d61…
sha256:47f62ceead18…
sha256:ccb8f8eb5609…
```

첫 줄이 같다. 파이썬 이미지는 알파인 위에 층 셋을 더 쌓은 것이고, 도커는 이름이 같은 층을 디스크에 한 벌만 둔다. 두 이미지를 만든 날이 다르면 바탕의 알파인도 달라서 첫 줄이 어긋날 수 있다. 그때는 따로 둔다.

받을 때도 마찬가지다. 같은 알파인 위에 세운 다른 파이썬을 받아 본다. 이 이미지도 층은 넷이다.

```bash
docker pull python:3.13-alpine
```

```text
3.13-alpine: Pulling from library/python
f8259ceda25d: Pulling fs layer
fa9a4e31eea4: Pulling fs layer
daadc1835af6: Pulling fs layer
…
Status: Downloaded newer image for python:3.13-alpine
```

받는다고 나온 층은 셋이다. 맨 아래의 알파인은 이미 있어서 건너뛰었다. 이미지를 모아 두는 레지스트리에 올릴 때도 저쪽에 있는 층은 보내지 않고, 12장부터 쿠버네티스로 묶을 서버들도 자기에게 없는 층만 받아 간다.

![알파인의 층 하나를 이미지 셋이 함께 바탕으로 쓰고, 컨테이너 둘이 저마다 쓰기 계층을 얹은 모습](/images/study-kubernetes/04-shared-layers-light.png)
![알파인의 층 하나를 이미지 셋이 함께 바탕으로 쓰고, 컨테이너 둘이 저마다 쓰기 계층을 얹은 모습](/images/study-kubernetes/04-shared-layers-dark.png)

그림의 맨 아래에 있는 칸은 하나뿐이다. 얼마나 아끼는지 셈해 보자. 파이썬 이미지의 층을 모두 더하면 58.8MB이고, 5장에서 만들 farm-api는 그 위에 17MB쯤을 얹는다. 이런 앱이 열 개면 따로 셀 때 758MB지만, 바탕을 함께 쓰면 58.8MB 한 벌에 17MB 열 개를 더한 229MB로 끝난다. `DISK USAGE`는 2장에서 본 대로 여기에 압축본까지 더한 값이다. farm-api 하나라면 층이 75.8MB, 압축본이 23.1MB라서 1장의 표에 99MB로 적었다. 압축본도 층마다 한 벌만 두니 아끼는 셈은 똑같다. 앱마다 바탕 이미지를 제각각 고르지 않고 하나로 맞추면 좋은 까닭이 여기에 있다.

컨테이너는 더 가볍다. `docker ps`에 `-s`를 붙이면 컨테이너가 차지하는 크기를 보여 준다.

```bash
docker ps -s
```

```text
CONTAINER ID   IMAGE                …   NAMES   SIZE
f4810b3a1d15   python:3.14-alpine   …   memo2   4.1kB (virtual 58.9MB)
31d6c9988f8b   python:3.14-alpine   …   memo    20.5kB (virtual 58.9MB)
```

앞의 숫자가 쓰기 계층의 크기이고, `virtual`은 이미지까지 더한 크기다. 둘이 저마다 58.9MB를 차지하는 것이 아니다. 이미지는 한 벌이고, 컨테이너마다 늘어난 것은 몇 kB뿐이다. 2장에서 두 번째 nginx가 0.3초도 안 되어 뜬 것도 베낄 것이 없어서였다.

## 4. 태그는 옮겨 붙는 이름표다

이제 처음의 수수께끼로 돌아간다. 이미지가 층과 설정이라면 `nginx:alpine`이라는 이름은 어디에 붙어 있을까. 2절의 컨테이너 `memo`를 굳혀 `memo:1.0`이라는 이미지를 만들고, 그것으로 컨테이너를 하나 띄워 둔다. `docker commit`에는 컨테이너의 이름을 먼저, 새 이미지의 이름을 뒤에 적는다. 그다음 `memo`에 한 줄을 더 적어 똑같은 이름으로 다시 만든다.

```bash
docker commit memo memo:1.0
docker run -d --name old memo:1.0 sleep 3600
docker exec memo sh -c 'echo bye >> /memo.txt'
docker commit memo memo:1.0
```

```text
sha256:bb51613b87262143cd5847f723619a69ddb03637038c59fb9bbbc94f4d409550

9f46a8f6c7e1e093071d63499cced49c063a113029165a77066c7965baa7705f

sha256:3026ddbb715159ee55072650fa453b575f9f63436952e09c315c7787f09ae3be
```

두 번째 `commit`은 이미 있는 이름이라고 거절하지 않았다. 덮어쓰겠느냐고 묻지도 않았다. 지금 `memo:1.0`은 어느 쪽일까. 그 이름으로 새로 띄운 컨테이너와 아까 띄워 둔 `old`에게 같은 파일을 읽게 하고, 도는 컨테이너의 목록도 본다.

```bash
docker run --rm memo:1.0 cat /memo.txt
docker exec old cat /memo.txt
docker ps --format 'table {{.Names}}\t{{.Image}}'
```

```text
hello
bye

hello

NAMES      IMAGE
old        bb51613b8726
memo2      python:3.14-alpine
memo       python:3.14-alpine
```

같은 이름으로 띄운 둘이 다른 파일을 갖고 있다. 이름표가 `bb5161…`에서 떨어져 `3026dd…`에 옮겨 붙은 것이다. `old`는 처음 이미지로 계속 돌고 있는데, 그 이미지에는 이제 이름이 없어서 `IMAGE` 칸에 태그 대신 번호가 찍힌다. 도커를 오래전에 깔아 판만 올려 온 컴퓨터에서는 이렇게 이름을 잃은 이미지가 `<none>`으로 목록에 남아 쌓이기도 한다. 그때는 `docker image prune`으로 치운다. 29부터 새로 깐 도커는 [저장하는 방식](https://docs.docker.com/engine/storage/containerd/)이 달라 목록에 남기지 않는다.

![memo:1.0이라는 이름표가 앞의 이미지에서 떨어져 새 이미지에 옮겨 붙고, 다이제스트는 저마다 그대로인 모습](/images/study-kubernetes/04-tag-moves-light.png)
![memo:1.0이라는 이름표가 앞의 이미지에서 떨어져 새 이미지에 옮겨 붙고, 다이제스트는 저마다 그대로인 모습](/images/study-kubernetes/04-tag-moves-dark.png)

nginx에서도 같은 일이 있었다. 지난 4월에 `nginx:alpine`은 1.29.8에 붙어 있었고, 그 뒤로 새 판이 나올 때마다 옮겨 다녀 지금은 1.31.11에 붙어 있다. 그런데 `docker run`은 그 이름의 이미지가 이미 있으면 받으러 가지 않는다. 그래서 개발자의 노트북은 봄에 받은 것을 여태 썼고, 이번 주에 처음 받은 소라는 새것을 썼다. 개발자가 `docker pull nginx:alpine`을 치면 새것을 받아 와 둘이 같아진다. 하지만 다음 달에 서버를 새로 세우면 또 어긋날 것이다.

### latest도 이름표일 뿐이다

2장에서 태그를 적지 않으면 `latest`가 붙는다고 했다. 이름 때문에 늘 가장 새것을 가리킬 것 같지만, 도커가 그렇게 맞춰 주는 것이 아니다. 태그를 빠뜨렸을 때 채워 넣는 글자일 뿐이다. 이미지를 올리는 사람이 `latest`를 옮겨 붙이지 않으면 몇 해 전 것을 가리킬 수도 있다. 거꾸로 부지런히 옮겨 붙이면 어제와 오늘이 다르다. 어느 쪽이든 이름만 보고는 몇 판인지 알 수 없고, 탈이 났을 때 돌아갈 앞의 판도 가리킬 수 없다. 그래서 새싹농장의 이미지에는 `latest`를 쓰지 않는다.

판 번호를 적으면 훨씬 낫지만, 자세히 적을수록 덜 움직일 뿐 붙박이가 되지는 않는다.

| 적은 이름 | 가리키는 것이 바뀌는 때 |
|---|---|
| `nginx`, `nginx:alpine` | 새 판이 나올 때마다 |
| `nginx:1.29-alpine` | 1.29의 고침 판이 나올 때 |
| `nginx:1.29.8-alpine` | 바탕을 고쳐 다시 구울 때 |
| `nginx@sha256:5616…` | 바뀌지 않는다 |

### 다이제스트는 내용에서 나온다

표의 마지막 줄은 태그가 아니다. 2장에서 nginx를 받을 때 `Digest: sha256:5616…`이라는 줄이 찍혔는데, 그 값이 **다이제스트**(digest)다. 이미지의 내용을 해시라는 셈에 넣어 얻은 지문으로, 내용이 한 글자만 달라도 전혀 다른 값이 나온다. 누가 붙여 주는 이름이 아니라 내용에서 저절로 나오는 값이라 옮겨 붙을 수가 없다.

정말 내용에서 나오는지는 1절에서 푼 폴더로 확인할 수 있다. 그 안의 파일들은 이름이 곧 자기 내용의 해시다. 알파인의 다이제스트를 묻고, 같은 이름의 파일을 골라 직접 셈해 본다. `cd`로 들어간 `alpine/blobs/sha256`에서 친다. 리눅스라면 `shasum -a 256` 대신 `sha256sum`을 쓴다.

```bash
docker image inspect -f '{{index .RepoDigests 0}}' alpine:3
shasum -a 256 deacde40308b*
```

```text
alpine@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e

deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e  deacde40308b…
```

도커가 말한 다이제스트와 내가 셈한 값이 같다. 받은 뒤에 이렇게 맞춰 볼 수 있으니, 다이제스트로 받으면 도중에 바뀐 이미지가 끼어들 수 없다. 도커는 받을 때마다 이 셈을 스스로 한다. 이미지를 다이제스트로 못 박으려면 태그 뒤에 이어 적는다.

```bash
docker run --rm nginx:1.29-alpine@sha256:5616878291a2eed594aee8db4dade5878cf7edcb475e59193904b198d9b830de sh -c 'nginx -v'
```

```text
nginx version: nginx/1.29.8
```

이렇게 적으면 도커는 다이제스트만 보고 고르고, 태그는 사람이 읽으라고 남겨 둔 것이 된다. 소라의 노트북에서도 개발자의 노트북에서도, 다음 달에 세울 서버에서도 같은 것이 뜬다.

못 박는 데에도 대가는 있다. 태그가 새 이미지로 옮겨 갈 때는 보안 구멍을 고친 것이 딸려 오는데, 다이제스트로 적어 두면 [그것도 함께 놓친다](https://docs.docker.com/build/building/best-practices/#pin-base-image-versions). 그래서 다이제스트를 쓰는 곳은 새것이 나왔는지 살펴 바꿔 적는 일까지 정해 둔다. 이 스터디는 읽기 쉽게 판 번호만 적고, 운영에서는 다이제스트까지 적기를 권한다. 받은 이미지가 정말 우리가 만든 것인지 확인하는 일은 [47장](/study/kubernetes/47-supply-chain-secrets)에서 이어진다.

## 5. 한 이름에 여러 이미지

아직 풀지 않은 것이 하나 있다. 1장에서 이미지는 CPU를 탄다고 했다. 개발자의 맥은 arm64이고 서버는 amd64인데, 둘이 같은 `alpine:3`을 받아도 양쪽에서 잘 돈다. 이미지가 하나라면 있을 수 없는 일이다. 이름 아래를 들춰 본다.

```bash
docker image ls --tree alpine:3
```

```text
IMAGE                   ID             DISK USAGE   CONTENT SIZE   EXTRA
alpine:3                deacde40308b       13.8MB         4.49MB   U
├─ linux/amd64          4982316723c1           0B             0B
├─ linux/arm/v6         8b9a409b7df5           0B             0B
├─ linux/arm/v7         b436c30db943           0B             0B
├─ linux/arm64/v8       b5ac4df5e996       13.5MB         4.21MB   U
├─ linux/386            1a661359594e           0B             0B
├─ linux/ppc64le        e94d26d050d2           0B             0B
├─ linux/riscv64        72343fead60c           0B             0B
└─ linux/s390x          b862f8f4429f           0B             0B
```

이름 하나에 이미지가 여덟 개 달려 있고, 크기가 있는 것은 이 컴퓨터의 CPU에 맞는 `linux/arm64/v8` 하나뿐이다. 인텔이나 AMD의 CPU라면 `linux/amd64` 줄에 크기가 나온다. `alpine:3`이 가리키는 것은 이미지가 아니라 이미지의 목록이었다. 이 목록을 **인덱스**(index)라고 한다. 도커는 인덱스를 먼저 받아 자기 CPU에 맞는 줄을 찾고, 거기에 적힌 층과 설정만 받는다.

![태그 alpine:3이 인덱스를 가리키고, 인덱스가 CPU별 이미지를, 이미지가 설정과 층을 가리키는 모습](/images/study-kubernetes/04-index-light.png)
![태그 alpine:3이 인덱스를 가리키고, 인덱스가 CPU별 이미지를, 이미지가 설정과 층을 가리키는 모습](/images/study-kubernetes/04-index-dark.png)

그림에서 이름으로 이어진 것은 맨 왼쪽의 태그뿐이고, 나머지 화살표는 모두 다이제스트다. 인덱스에는 이미지들의 다이제스트가 적혀 있고, 이미지마다 자기 층과 설정의 다이제스트를 적은 표가 있다. 이 표를 매니페스트라고 부르는데, 쿠버네티스에서 같은 이름으로 만날 파일과는 다른 것이다. 그림의 층은 `a41bd7…`인데 3절에서 본 알파인의 층은 `9a47fc…`였다. 같은 층이지만 앞의 것은 주고받는 압축 파일의 해시이고, 뒤의 것은 [압축을 푼 내용의 해시](https://github.com/opencontainers/image-spec/blob/main/config.md#layer-diffid)라서 값이 다르다. 아래의 어느 하나라도 바뀌면 위의 값도 따라 바뀐다. 4절에서 셈한 `deacde…`는 맨 위 인덱스의 다이제스트였다. 그래서 다이제스트로 못 박아도 맥과 서버는 저마다 자기 CPU의 것을 받는다.

### 맞지 않는 것을 띄우면

CPU가 맞지 않는 이미지를 억지로 띄우면 어떻게 될까. `--platform`은 목록에서 골라 받을 줄을 직접 정하는 옵션이다. 메인프레임에서 쓰는 s390x의 것을 받아 띄운다.

```bash
docker run --rm --platform linux/s390x alpine:3 uname -m
```

```text
…
exec /bin/uname: exec format error
```

받는 것까지는 잘 되고, 실행하는 순간 `exec format error`로 끝난다. 파일은 있는데 CPU가 읽을 줄 모르는 글자로 적혀 있다는 말이다. 같은 자리에 `linux/amd64`를 적으면 맥에서도 대개 `x86_64`라고 답한다. 맥용 도커가 띄운 가상 머신에 amd64를 흉내 내는 도구가 들어 있어서다. 대신 느리다.

이 오류는 우리가 만든 이미지에서 더 자주 만난다. 공식 이미지는 여러 CPU의 것을 모두 만들어 인덱스로 묶어 두지만, 맥에서 아무 말 없이 만든 이미지에는 arm64의 것 하나만 들어 있다. 그것을 amd64 서버에 올리면 "내 노트북에서는 됐는데"가 되풀이된다. 이미지를 만들 때 서버의 CPU를 `--platform linux/amd64`로 알려 주거나, [둘 다 만들어 한 이름에 담으면](https://docs.docker.com/build/building/multi-platform/) 된다. 이미지를 넘겨받는 쪽에서는 `docker image ls --tree`로 자기 CPU가 목록에 있는지부터 본다.

소라와 개발자는 `nginx:1.29-alpine`으로 이름을 맞춰 적기로 했다. 둘이 같은 이미지를 띄우고 있다는 것은 이제 다이제스트의 앞 몇 글자만 견주면 알 수 있다. 다 보았으면 1절에서 만든 폴더까지 치운다.

```bash
docker rm -f memo memo2 old writer cleaner
docker image rm memo:1.0 log:1 log:2 python:3.13-alpine
cd ../../.. && rm -r alpine
```

::: tip 핵심 정리
- 이미지는 층 여러 장과 설정 한 장이다. 층은 아래까지 쌓인 것에서 달라진 파일만 담은 묶음이고, 읽기만 한다.
- 컨테이너가 쓰는 것은 맨 위의 쓰기 계층에만 적힌다. 고치면 베껴 오고, 지우면 가림 표시를 남긴다.
- 아래층에 든 파일은 위층에서 지워도 이미지에 남는다. 크기도 비밀값도 그대로다.
- 같은 층은 한 벌만 두고, 받을 때도 없는 층만 받는다. 바탕 이미지를 맞추면 그만큼 아낀다.
- 태그는 옮겨 붙고 다이제스트는 바뀌지 않는다. `latest`를 쓰지 않고 판 번호를 적으며, 운영에서는 다이제스트까지 적는다.
- 한 이름 아래에 CPU별 이미지가 여럿 있다. `exec format error`가 나오면 CPU부터 맞춰 본다.
:::

## 문제로 확인하기

::: quiz 확인
개발자가 이미지에서 200MB짜리 설치 파일을 지웠다며 새 판을 보냈다. 띄워 보니 파일은 정말 없는데, 받는 시간은 앞 판과 똑같다. 이력은 아래와 같다. 까닭은 무엇인가?

```text
CREATED BY                      SIZE
rm /tmp/setup.bin               4.1kB
/tmp/setup.bin --install        35MB
curl -o /tmp/setup.bin …        210MB
ADD alpine-minirootfs…          9.31MB
```

1. 지운 것은 가림 표시로만 남고, 파일이 든 층은 그대로 있다
2. 도커가 앞 판의 파일을 캐시에서 되살렸다
3. 태그가 아직 앞 판의 이미지에 붙어 있다
4. 컨테이너의 쓰기 계층에 파일이 베껴졌다

답: 1

파일은 셋째 줄의 층에 들어 있고, 맨 윗줄은 그 위에 "없는 것으로 친다"는 표시를 얹었을 뿐이다. 받는 사람은 네 층을 모두 받으므로 210MB도 함께 받는다. 받고 깔고 지우는 일을 한 층 안에서 끝내야 이미지가 작아진다.

태그가 앞 판에 붙어 있었다면 띄웠을 때 파일이 보였을 것이다. 쓰기 계층은 컨테이너의 것이라 이미지를 받는 시간과 상관이 없다.
:::

::: quiz 확인
서버 두 대에 `registry.saessak.example/farm-web:stable`을 띄웠다. 한쪽에서만 새 화면이 나온다. 두 서버에서 다이제스트를 물었더니 앞부분이 `sha256:91ac…`와 `sha256:3f07…`로 달랐다. 바르게 본 것은 무엇인가?

1. 한쪽 서버의 이미지가 디스크에서 깨졌다
2. CPU가 같아도 서버마다 다이제스트는 다르게 나온다
3. 두 서버가 `stable`을 받은 때가 달라 서로 다른 이미지를 쓰고 있다
4. 컨테이너가 파일을 고쳐 다이제스트가 바뀌었다

답: 3

다이제스트는 이미지의 내용에서 나오므로, 다르면 다른 이미지다. `stable`이라는 이름표가 새 이미지로 옮겨 붙은 뒤에 받은 서버만 새 화면을 내준다. 먼저 받아 둔 서버는 같은 이름이 있으니 다시 받지 않았다. 판 번호가 든 태그로 바꿔 적으면 어느 서버가 무엇을 쓰는지 이름만 보고도 안다.

내용이 같으면 어느 서버에서나 다이제스트가 같다. 컨테이너가 고친 것은 쓰기 계층에 적힐 뿐 이미지를 바꾸지 못한다.
:::

::: quiz 확인
바탕 이미지의 층을 모두 더하면 60MB다. 이 위에 앱 다섯을 저마다 10MB씩 얹어 이미지 다섯을 만들었다. 한 서버에 모두 두면 층이 차지하는 디스크는 모두 몇 MB인가? (압축한 사본은 세지 않는다.)

답: 110 | 110MB | 110 MB

바탕의 60MB는 한 벌만 두고, 앱마다 다른 층 10MB가 다섯이다. 60에 50을 더해 110MB다. 이미지마다 70MB로 보인다고 다섯을 더해 350MB라고 하면 바탕을 다섯 번 센 것이다.

여기에 컨테이너를 스무 개 띄워도 거의 늘지 않는다. 컨테이너마다 얇은 쓰기 계층이 하나씩 얹힐 뿐이다.
:::

## 다음 챕터

[Dockerfile로 이미지 굽기](/study/kubernetes/05-dockerfile)에서는 드디어 farm-api를 이미지로 만든다. 오늘 `docker commit`으로 쌓아 본 층을 이번에는 파일에 적은 순서대로 쌓고, 두 번째 빌드가 훨씬 빠른 까닭을 층에서 찾는다.
