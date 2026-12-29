---
title: "도커로 첫 컨테이너 띄우기"
description: "노트북에 도커를 깔고 nginx를 띄운다. 이미지 하나로 컨테이너를 여럿 만들고, 들여다보고, 멈추고, 지워 본 다음, 띄우자마자 꺼지는 컨테이너의 까닭을 종료 코드와 로그에서 찾는다."
date: 2026-12-24
tags: [도커, 컨테이너, 이미지, nginx, 종료 코드]
prev: /study/kubernetes/01-why-containers
next: /study/kubernetes/03-namespaces-cgroups
---

# 도커로 첫 컨테이너 띄우기

## 면접 질문

::: details Q1. (기본) 이미지와 컨테이너는 어떻게 다른가?
이미지는 앱이 쓰는 파일과 처음 실행할 명령을 묶어 둔 틀이고, 컨테이너는 그 틀로 찍어 낸 것이다. 이미지는 스스로 돌지 않고 한번 만들면 바뀌지 않는다. 컨테이너는 도는 프로세스이고, 안에서 고친 파일은 그 컨테이너에만 남는다. 그래서 이미지 하나로 컨테이너를 여럿 띄워도 서로 섞이지 않는다. 컨테이너를 지우면 그 안에서 고친 것도 함께 사라지고 이미지는 그대로다.
:::

::: details Q2. (기본) `docker run`을 치면 어떤 일이 차례로 일어나는가?
`docker` 명령이 도커 엔진에 부탁을 전하고, 엔진이 받기, 만들기, 시작하기를 차례로 한다. 먼저 이미지가 자기에게 있는지 보고, 없으면 레지스트리에서 받는다. 그 이미지로 컨테이너를 만든 다음 이미지에 적힌 명령을 주 프로세스로 실행한다. 이미지가 이미 있으면 받는 일은 건너뛰므로 두 번째부터는 1초도 걸리지 않는다.
:::

::: details Q3. (기본) 컨테이너가 뜨자마자 꺼졌다. 무엇부터 보는가?
`docker ps -a`로 종료 코드를 보고 `docker logs`로 마지막에 남긴 말을 읽는다. 0이면 주 프로세스가 할 일을 마치고 끝난 것이므로, 무엇을 실행했는지를 본다. 셸처럼 입력이 없으면 끝나는 프로그램이었거나, 앱이 스스로 뒤로 물러나 버린 경우가 많다. 1이면 앱이 낸 오류가 로그에 있다. 127이면 실행하라고 준 명령이 이미지 안에 없다.
:::

::: details Q4. (심화) `docker run`, `docker start`, `docker exec`는 무엇이 다른가?
`run`은 이미지로 컨테이너를 새로 만들어 시작한다. `start`는 멈춰 있는 컨테이너를 다시 켠다. 새로 만드는 것이 아니라서 안에서 고친 파일이 남아 있다. `exec`는 이미 도는 컨테이너 안에서 명령을 하나 더 돌린다. 그 명령이 끝나도 컨테이너는 그대로 돈다. 컨테이너의 목숨은 처음에 시작한 주 프로세스에 달려 있기 때문이다.
:::

::: details Q5. (심화) `docker version`에 Client와 Server가 따로 나오는 까닭은 무엇인가?
도커가 두 프로그램이기 때문이다. 우리가 치는 `docker`는 부탁을 전하는 쪽이고, 이미지를 받고 컨테이너를 돌리는 일은 뒤에서 도는 도커 엔진이 한다. 맥이라면 앞의 것은 맥에서, 뒤의 것은 리눅스 가상 머신에서 돈다. Client만 나오고 연결하지 못했다는 오류가 붙으면 명령은 멀쩡하고 엔진이 꺼져 있는 것이다.
:::

::: info 학습 목표
- 도커를 깔고, 연결 오류가 나왔을 때 엔진이 꺼진 것인지 가려낼 수 있다.
- `docker run`의 출력을 보고 받기, 만들기, 시작하기 가운데 어디까지 갔는지 말할 수 있다.
- 컨테이너를 멈췄다 켤 때와 지우고 다시 만들 때 무엇이 남는지 설명할 수 있다.
- 뜨자마자 꺼진 컨테이너의 까닭을 종료 코드와 로그로 찾을 수 있다.
:::

farm-api를 이미지로 만들기 전에 소라에게는 미심쩍은 것이 하나 있었다. 서버에 무엇을 깔 때마다 따라오던 걱정이다. 프로그램은 깔기보다 지우기가 어렵다. 지난번에 시험 삼아 깔았던 웹 서버는 지운 뒤에도 설정 폴더와 로그가 여기저기 남았다. 컨테이너는 정말 자국 없이 지워질까.

마침 farm-api 앞에서 화면을 내줄 웹 서버를 고르던 참이다. 후보인 nginx를 노트북에 띄워 망가뜨리고 지워 보기로 했다. 우리 이미지는 [5장](/study/kubernetes/05-dockerfile)에서 굽고, 여기서는 남이 만들어 둔 이미지로 손을 익힌다.

## 1. 깔고 확인하기

무엇을 깔지는 운영체제에 따라 다르다. 리눅스는 컨테이너를 바로 띄울 수 있으니 도커 엔진(Docker Engine)만 있으면 된다. 맥과 윈도우에는 1장에서 본 리눅스 가상 머신까지 챙겨 주는 도구가 있어야 한다. Docker Desktop이 가상 머신과 엔진과 관리 화면을 한데 묶은 앱이다. 맥에는 명령줄로만 다루는 가벼운 대안으로 Colima도 있다. 맥이라면 둘 가운데 하나만 깐다.

```bash
# 맥, Docker Desktop: 깐 다음 앱을 한 번 연다
brew install --cask docker-desktop

# 맥, Colima
brew install colima docker
colima start --memory 4

# 리눅스, 도커 엔진
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh
```

윈도우는 [설치 파일](https://docs.docker.com/desktop/setup/install/windows-install/)을 받아 Docker Desktop을 깐다. 이 앱은 직원이 250명을 넘거나 한 해 매출이 1천만 달러를 넘는 회사에서는 [돈을 내고 써야 한다](https://docs.docker.com/desktop/setup/install/mac-install/). Colima에 준 `--memory 4`는 가상 머신에 메모리를 4GB 떼어 주라는 뜻이다. [기본은 2GB](https://github.com/abiosoft/colima)인데, 12장에서 쿠버네티스의 클러스터(서버 여러 대를 하나로 묶은 것)를 노트북에 만들 때 모자란다. 리눅스에서 받은 스크립트는 [연습용](https://docs.docker.com/engine/install/ubuntu/)이다. 운영 서버에는 도커의 패키지 저장소를 등록해서 깐다.

다 깔았으면 도커에게 몇 판인지 물어본다. 맥에서 친 화면이고, 볼 줄만 남겼다.

```bash
docker version
```

```text
Client:
 Version:           29.4.2
 …
 OS/Arch:           darwin/arm64
 …

Server: Docker Engine - Community
 Engine:
  Version:          29.2.1
  …
  OS/Arch:          linux/arm64
 …
```

대답이 두 쪽으로 나뉘어 있다. 위의 Client는 우리가 치는 `docker` 명령이고, 아래의 Server는 도커 엔진이다. 명령은 부탁을 전하기만 하고, 이미지를 받고 컨테이너를 띄우는 일은 뒤에서 늘 켜져 있는 엔진이 한다. `OS/Arch`를 보면 둘이 있는 곳도 다르다. 명령은 맥(darwin)에 있고 엔진은 리눅스에 있다. 1장의 숨은 가상 머신이 여기서 모습을 드러낸 것이다. 리눅스에서 치면 둘 다 `linux`로 나온다. 두 쪽의 판 번호가 조금 달라도 괜찮다.

둘로 나뉜 것을 알아 두면 처음에 가장 자주 만나는 오류가 쉽게 읽힌다. 엔진을 끈 채로 같은 명령을 치면 이렇게 나온다.

```text
Client:
 Version:           29.4.2
 …
failed to connect to the docker API at unix:///…/docker.sock; check if the path is correct and if the daemon is running: …
```

Client는 멀쩡히 나오는데 Server가 있을 자리에 연결하지 못했다는 말이 있다. 끝의 `daemon`은 뒤에서 늘 켜져 있는 프로그램을 부르는 말로, 도커의 오류에서는 도커 엔진을 가리킨다. 그러니 도커를 다시 깔 일이 아니라 엔진을 켤 일이다. 맥에서는 Docker Desktop을 열거나 `colima start`를 치고, 리눅스에서는 `sudo systemctl start docker`를 친다.

리눅스에서는 `permission denied`가 나올 수도 있다. 엔진은 켜져 있지만 지금 사용자가 말을 걸 수 없다는 뜻이다. `sudo usermod -aG docker $USER`로 자기를 `docker` 그룹에 넣고 로그아웃했다가 다시 들어오면 된다. 이 그룹에 든 사람은 [root와 맞먹는 권한](https://docs.docker.com/engine/install/linux-postinstall/)을 갖게 되니 아무나 넣지 않는다. 왜 그런지는 [3장](/study/kubernetes/03-namespaces-cgroups)에서 본다.

## 2. nginx를 1분 만에

이제 nginx를 띄운다. 까는 일도 설정하는 일도 없이 한 줄이면 된다.

```bash
docker run -d --name web -p 8080:80 nginx:1.29-alpine
```

```text
Unable to find image 'nginx:1.29-alpine' locally
1.29-alpine: Pulling from library/nginx
a89d14ef5abe: Pull complete
…
Digest: sha256:5616878291a2eed594aee8db4dade5878cf7edcb475e59193904b198d9b830de
Status: Downloaded newer image for nginx:1.29-alpine
dcf9be9464f3e9ba0eca278d0ed466bedadab5fedcaf4819dfad465b72e44b7d
```

맨 끝에 긴 글자가 나왔으면 뜬 것이다. 브라우저로 `http://localhost:8080`을 열면 nginx의 환영 화면이 나온다. 터미널에서는 이렇게 확인한다.

```bash
curl -s localhost:8080 | grep h1
```

```text
<h1>Welcome to nginx!</h1>
```

명령을 뒤에서부터 읽어 보자. 맨 끝의 `nginx:1.29-alpine`이 띄울 이미지다. `-p 8080:80`은 노트북의 8080번으로 온 요청을 컨테이너의 80번으로 넘기라는 뜻으로, 앞이 바깥이고 뒤가 안이다. 이 길이 어떻게 나는지는 [7장](/study/kubernetes/07-container-network)에서 본다. `--name web`은 컨테이너의 이름이고, 적지 않으면 도커가 아무 이름이나 지어 준다. `-d`는 뒤에서 돌게 하고 터미널을 돌려 달라는 뜻이다.

`port is already allocated`처럼 포트를 쓸 수 없다는 오류가 났다면 노트북의 8080을 이미 다른 것이 쓰고 있는 것이다. 이때 컨테이너는 만들어지기만 하고 시작하지 못한 채 남는다. `docker rm web`으로 지운 다음 `-p 18080:80`처럼 앞의 번호를 바꿔 다시 친다.

친 것은 한 줄이지만 그사이에 여러 일이 지나갔다.

![docker 명령이 도커 엔진에 부탁하고, 엔진이 도커 허브에서 이미지를 받아 컨테이너를 만들고 시작하는 순서](/images/study-kubernetes/02-docker-run-light.png)
![docker 명령이 도커 엔진에 부탁하고, 엔진이 도커 허브에서 이미지를 받아 컨테이너를 만들고 시작하는 순서](/images/study-kubernetes/02-docker-run-dark.png)

출력은 이 순서대로 찍힌 것이다. 첫 줄의 `Unable to find image … locally`는 오류처럼 보이지만 2번에서 찾아보니 없더라는 말이고, 그래서 3번과 4번에서 받아 온다. `Pull complete`가 붙은 줄은 이미지를 이루는 조각으로, 조각이 왜 여럿인지는 [4장](/study/kubernetes/04-image-layers)에 있다. 받기가 끝나면 5번에서 컨테이너를 만들고 6번에서 시작한다. 마지막의 긴 글자는 7번에서 돌려받은 컨테이너의 ID다. 받기, 만들기, 시작하기는 `docker pull`, `docker create`, `docker start`로 하나씩 칠 수도 있다. `docker run`은 셋을 묶은 명령이다.

### 이미지의 이름 읽기

우리는 `nginx:1.29-alpine`이라고만 적었는데 도커는 어디서 받을지 알았다. 빠진 앞부분을 [정해진 값으로 채우기](https://docs.docker.com/reference/cli/docker/image/tag/) 때문이다. 모두 적으면 `docker.io/library/nginx:1.29-alpine`이다. 맨 앞의 `docker.io`는 이미지를 모아 두고 나눠 주는 서버인 **레지스트리**(registry)의 주소다. 적지 않으면 도커가 운영하는 도커 허브(Docker Hub)로 본다. 가운데의 `library`는 도커가 관리하는 공식 이미지가 모인 자리라서, 이름 앞에 아무것도 없으면 여기서 찾는다. 쌍점 뒤의 `1.29-alpine`은 같은 이미지의 여러 판을 가르는 태그(tag)다. 태그를 빼면 `latest`가 붙는데, 그러면 몇 판을 쓰는지 모르게 되므로 늘 적는 버릇을 들인다. 회사가 따로 운영하는 레지스트리에서 받을 때는 `registry.saessak.example/farm-api:1.0`처럼 주소부터 적는다.

도커 허브에서 받는 횟수에는 제한이 있다. 로그인하지 않으면 인터넷 주소 하나에 [6시간 동안 100번](https://docs.docker.com/docker-hub/usage/)이고, 이 값은 바뀔 수 있다. 혼자 쓰는 노트북으로는 닿기 어렵지만, 사무실 전체가 주소 하나를 함께 쓰면 금방 찬다. 그때는 `docker login`으로 로그인하면 한도가 늘어난다.

## 3. 이미지와 컨테이너

nginx를 하나 더 띄워 본다. 노트북의 8080은 `web`이 쓰고 있으니 이름과 바깥쪽 포트만 바꾼다. 이어서 `docker ps`로 지금 도는 컨테이너를 본다.

```bash
docker run -d --name web2 -p 8081:80 nginx:1.29-alpine
docker ps
```

```text
aba079177746ef21ed0e063a22896d3dc1aed760e15ffe5f9b359f34123e2a2e

CONTAINER ID   IMAGE               …   STATUS                  PORTS                      NAMES
aba079177746   nginx:1.29-alpine   …   Up Less than a second   0.0.0.0:8081->80/tcp, …   web2
dcf9be9464f3   nginx:1.29-alpine   …   Up 15 seconds           0.0.0.0:8080->80/tcp, …   web
```

이번에는 받는 줄이 하나도 없이 ID만 나왔다. 재 보니 0.3초도 걸리지 않았다. 이미지가 이미 노트북에 있어 그림의 3번과 4번을 건너뛴 것이다. 둘은 같은 이미지에서 나왔지만 ID가 다르고 이름이 다르다.

이미지가 틀이라면 컨테이너는 그 틀로 찍어 낸 것이다. 코드로 치면 클래스와 인스턴스의 사이다. 이미지에는 앱이 쓰는 파일과 처음 실행할 명령이 들어 있을 뿐 스스로 돌지는 않고, 한번 만들면 바뀌지 않는다. 도는 것은 언제나 컨테이너다. 그러면 찍어 낸 것 하나를 고치면 다른 하나는 어떻게 될까. `docker exec`는 도는 컨테이너 안에서 명령을 하나 더 돌려 준다. 이것으로 `web`의 첫 화면을 바꿔 본다.

```bash
docker exec web sh -c 'echo "새싹농장 준비 중" > /usr/share/nginx/html/index.html'
curl -s localhost:8080
curl -s localhost:8081 | grep h1
```

```text
새싹농장 준비 중

<h1>Welcome to nginx!</h1>
```

`web`만 바뀌고 `web2`는 그대로다. 고친 파일이 이미지에 적힌 것이 아니라 `web`에게만 딸린 자리에 적혔기 때문이다.

![이미지 하나에서 컨테이너 web과 web2가 나오고, 고친 화면은 web에만 남은 모습](/images/study-kubernetes/02-image-containers-light.png)
![이미지 하나에서 컨테이너 web과 web2가 나오고, 고친 화면은 web에만 남은 모습](/images/study-kubernetes/02-image-containers-dark.png)

컨테이너는 저마다 자기 자리를 얇게 하나씩 갖고, 나머지 파일은 이미지의 것을 함께 읽는다. 그래서 컨테이너를 늘려도 이미지는 늘지 않는다. 노트북에 있는 이미지를 물어보면 하나뿐이다.

```bash
docker image ls nginx:1.29-alpine
```

```text
IMAGE               ID             DISK USAGE   CONTENT SIZE   EXTRA
nginx:1.29-alpine   5616878291a2       92.7MB         26.7MB    U
```

`CONTENT SIZE`는 받아 온 압축본의 크기이고, `DISK USAGE`는 거기에 그것을 푼 것까지 더한 크기다. 이 nginx는 압축본이 26.7MB, 푼 것이 66MB라서 92.7MB가 된다. 도커는 압축본도 버리지 않고 [함께 보관한다](https://docs.docker.com/engine/storage/containerd/#disk-space-usage). 끝의 `U`는 이 이미지를 쓰는 컨테이너가 있다는 표시다. 컨테이너들이 이미지 하나를 어떻게 나눠 쓰는지는 4장에서 이미지의 속을 열어 확인한다.

## 4. 들여다보고 다루기

서버에 직접 깐 프로그램은 로그가 쌓이는 자리도, 끄는 방법도 저마다 달랐다. 컨테이너는 무엇이 들었든 같은 명령으로 다룬다.

### 로그 읽기와 안에 들어가기

`docker logs`는 컨테이너가 지금까지 화면에 찍은 것을 보여 준다. nginx가 뜨면서 남긴 줄은 덜어 냈다.

```bash
docker logs web
```

```text
…
172.17.0.1 - - [28/Dec/2026:11:06:51 +0000] "GET / HTTP/1.1" 200 896 "-" "curl/8.7.1" "-"
172.17.0.1 - - [28/Dec/2026:11:07:06 +0000] "GET / HTTP/1.1" 200 24 "-" "curl/8.7.1" "-"
```

앞에서 `curl`로 보낸 요청 둘이 남아 있다. `200` 뒤의 숫자는 보낸 크기로, 화면을 고치기 전에는 896바이트였고 고친 뒤에는 24바이트다. 시각이 우리 시계보다 아홉 시간 이른 것은 컨테이너의 시간대가 세계 표준시(UTC)이기 때문이다. 끝의 백 줄만 보려면 `docker logs --tail 100 web`, 새로 찍히는 줄을 계속 보려면 `docker logs -f web`을 친다. 앱이 로그를 화면이 아니라 파일에 적으면 여기에는 아무것도 나오지 않는다. 컨테이너에 담을 앱은 로그를 화면으로 내보내게 만든다.

안을 직접 보고 싶으면 3절에서 쓴 `docker exec`를 다시 쓴다. 명령 하나만 돌려도 되고, 셸을 열어 돌아다녀도 된다.

```bash
docker exec web ls /usr/share/nginx/html
docker exec -it web sh
```

첫 명령은 `50x.html`과 `index.html`을 보여 주고 끝난다. 둘째의 `-it`는 키보드와 화면을 컨테이너에 이어 달라는 뜻이다. 셸이 열리면 서버에 접속한 것처럼 둘러보다가 `exit`로 나온다. `bash`가 아니라 `sh`를 적은 것은 이 이미지에 `bash`가 없어서다. 크기를 줄인 이미지에는 흔히 빠져 있다. 셸로 들어가 고친 것은 그 컨테이너에만 남으니, 들여다보는 데 쓰고 고치는 데는 쓰지 않는다. 고칠 것은 이미지에 담는다.

### 멈추고, 다시 켜고, 지우기

이제 `web`을 멈춘다. `docker ps`는 도는 것만 보여 주므로, 멈춘 것까지 보려면 `-a`를 붙인다.

```bash
docker stop web
docker ps -a
```

```text
web

CONTAINER ID   IMAGE               …   STATUS                              PORTS                      NAMES
aba079177746   nginx:1.29-alpine   …   Up 1 second                         0.0.0.0:8081->80/tcp, …   web2
dcf9be9464f3   nginx:1.29-alpine   …   Exited (0) Less than a second ago                             web
```

`docker stop`은 먼저 끝내 달라고 부탁하고 [10초를 기다렸다가](https://docs.docker.com/reference/cli/docker/container/stop/), 그래도 돌고 있으면 강제로 끝낸다. nginx는 0.2초 만에 스스로 끝났다. 멈추는 데 늘 10초를 꽉 채우는 컨테이너가 있다면 부탁을 못 알아듣는 앱이다. 까닭과 고치는 법은 5장에서 다룬다.

`web`은 멈췄을 뿐 사라지지 않았다. 다시 켤 생각으로 처음의 명령을 또 치면 거절당한다. 컨테이너의 긴 ID는 줄여 적었다.

```bash
docker run -d --name web -p 8080:80 nginx:1.29-alpine
```

```text
docker: Error response from daemon: Conflict. The container name "/web" is already in use by container "dcf9be9464f3…". You have to remove (or rename) that container to be able to reuse that name.
…
```

`docker run`은 언제나 새 컨테이너를 만든다. 그런데 `web`이라는 이름은 멈춰 있는 컨테이너가 아직 쥐고 있다. 있던 것을 다시 켜는 명령은 `docker start`다.

```bash
docker start web
curl -s localhost:8080
```

```text
web

새싹농장 준비 중
```

고쳐 둔 화면이 그대로 나온다. 멈췄다 켜는 동안 안의 파일은 남아 있었다. 그러면 지우고 새로 만들면 어떨까. 도는 컨테이너는 `docker rm`이 지워 주지 않으니 먼저 멈추거나, `-f`를 붙여 멈추기와 지우기를 한 번에 한다.

```bash
docker rm -f web
docker run -d --name web -p 8080:80 nginx:1.29-alpine
curl -s localhost:8080 | grep h1
```

```text
web

4b4704ce81c7fa21fdb2ec873460f573675c50dc1e0996324dde9eed5e95d3e5

<h1>Welcome to nginx!</h1>
```

이름은 같지만 ID가 다른 새 컨테이너이고, 화면도 처음으로 돌아갔다. 소라가 궁금해하던 답이 여기에 있다. 컨테이너를 지우면 안에서 생긴 것은 자국 없이 사라진다. 반가운 일이지만 뒤집어 보면 남겨야 할 것도 함께 사라진다는 뜻이다. 작업 기록처럼 지키고 싶은 데이터를 컨테이너 밖에 두는 법은 [8장](/study/kubernetes/08-volumes)에서 배운다.

![컨테이너가 만들어지고, 돌고, 끝나고, 지워지는 네 자리와 그 사이를 옮기는 도커 명령](/images/study-kubernetes/02-lifecycle-light.png)
![컨테이너가 만들어지고, 돌고, 끝나고, 지워지는 네 자리와 그 사이를 옮기는 도커 명령](/images/study-kubernetes/02-lifecycle-dark.png)

상자 안의 영어는 `docker ps -a`의 `STATUS`에 나오는 글자다. `Up`과 `Exited` 사이는 몇 번이고 오갈 수 있고 파일도 남는다. 돌아올 수 없는 것은 `docker rm` 하나다. 그림에는 `docker stop`을 치지 않았는데도 `Exited`로 가는 길이 하나 더 있다. 주 프로세스가 스스로 끝나는 길인데, 처음 배울 때 가장 많이 헤매는 곳이 여기다.

## 5. 주 프로세스가 끝나면 컨테이너도 끝난다

nginx가 잘 떴으니 이번에는 알파인을 같은 방법으로 띄워 본다. 도는 목록에 보이지 않아서 `-a`를 붙이고 이름으로 골라 보았다.

```bash
docker run -d --name hello alpine:3
docker ps -a --filter name=hello
```

```text
d725fa5188e1a984f516eba3551598393a89e42f665be8814bc5d78c36218b2f

CONTAINER ID   IMAGE      COMMAND     …   STATUS                    …   NAMES
d725fa5188e1   alpine:3   "/bin/sh"   …   Exited (0) 1 second ago   …   hello
```

벌써 끝나 있다. 오류가 난 것도 아니고 `docker logs hello`도 비어 있다. 고장이 아니라 할 일이 없어서 끝난 것이다.

1장에서 컨테이너는 컴퓨터가 아니라 프로세스라고 했다. 이미지에는 띄우면 실행할 명령이 하나 적혀 있고, `COMMAND` 칸이 그것을 보여 준다. 이 명령으로 시작한 것을 주 프로세스라고 하자. 컨테이너는 주 프로세스와 함께 시작하고, 주 프로세스가 끝나면 함께 끝난다. 알파인의 명령은 셸(`/bin/sh`)이다. 셸은 사람이 치는 글자를 기다리는 프로그램인데, `-d`로 띄우면 키보드가 이어져 있지 않다. 읽을 것이 없으니 셸은 곧바로 끝나고 컨테이너도 끝난다. 반면 nginx는 요청을 기다리느라 스스로 끝나지 않는다.

이미지 이름 뒤에 다른 명령을 적으면 그것이 주 프로세스가 된다. 1장에서 `docker run --rm alpine:3 uname -r`로 커널을 물었을 때가 그랬다. `uname`이 답을 찍고 끝나자 컨테이너도 끝났고, `--rm`을 붙였으니 지워지기까지 했다. 일 하나를 시키고 버리는 쓰임새다.

### 서버 프로그램인데도 꺼질 때

그렇다면 nginx는 언제나 떠 있을까. 서버에 직접 깔았을 때는 `nginx`라고만 쳐서 켰으니, 이미지 이름 뒤에도 그렇게 적어 본다. `--no-trunc`는 긴 칸을 자르지 말라는 옵션이다.

```bash
docker run -d --name bg nginx:1.29-alpine nginx
docker ps -a --no-trunc --filter name=bg
```

```text
…

…   COMMAND                         …   STATUS                     …   NAMES
…   "/docker-entrypoint.sh nginx"   …   Exited (0) 2 seconds ago   …   bg
```

이번에는 nginx인데도 꺼졌다. nginx는 [따로 말하지 않으면](https://nginx.org/en/docs/ngx_core_module.html#daemon) 요청을 받을 프로세스를 뒤에 따로 띄워 두고, 처음에 실행한 자기는 끝난다. 서버에서는 그래야 터미널을 돌려받는다. 컨테이너에서는 처음에 실행한 그것이 주 프로세스라서, 그것이 끝나는 순간 뒤에 띄워 둔 것까지 함께 꺼진다. 그래서 nginx 이미지에는 본디 `nginx -g 'daemon off;'`가 적혀 있다. 뒤로 물러나지 말고 앞에서 돌라는 옵션이다. 서버에서 쓰던 앱을 컨테이너로 옮겼는데 오류 없이 꺼진다면 이것부터 의심한다. 컨테이너에서는 앱이 앞에서 돌아야 한다.

### 왜 끝났는지는 숫자가 말해 준다

`Exited` 뒤 괄호 속의 숫자는 주 프로세스가 끝나면서 남긴 종료 코드(exit code)다. 0은 탈 없이 끝났다는 뜻이고, 다른 수는 저마다 까닭이 있다. 1장에서 소라를 괴롭힌 일을 컨테이너로 다시 만들어 보자. pg8000이 들어 있지 않은 파이썬 이미지에서 pg8000을 부른다.

```bash
docker run -d --name app python:3.14-alpine python -c 'import pg8000'
docker ps -a --filter name=app
docker logs app
```

```text
…

…   STATUS                              …   NAMES
…   Exited (1) Less than a second ago   …   app

Traceback (most recent call last):
  File "<string>", line 1, in <module>
    import pg8000
ModuleNotFoundError: No module named 'pg8000'
```

종료 코드가 1이고 까닭은 로그에 있다. 꺼진 컨테이너라도 지우기 전까지는 로그가 남아 있어서 이렇게 읽을 수 있다. 까닭을 찾기 전에는 지우지 않는 것이 좋고, 끝나자마자 지워 버리는 `--rm`도 이럴 때는 뺀다.

자주 만나는 숫자는 많지 않다.

| 종료 코드 | 무슨 일이 있었나 | 먼저 볼 것 |
|---:|---|---|
| 0 | 할 일을 마쳤다 | 주 프로세스로 무엇을 돌렸나 |
| 1 | 앱이 오류를 내고 끝났다 | `docker logs` |
| 125 | 도커가 띄우지 못했다 | 이름, 포트, 옵션 |
| 126 | 실행할 수 없는 파일이다 | 실행 권한, 경로 |
| 127 | 그런 명령이 없다 | 명령의 철자 |
| 137 | 강제로 끝냈다 | 메모리, 10초를 넘긴 `stop` |
| 143 | 부탁을 받고 끝났다 | 대개 정상이다 |

125는 컨테이너가 돌기도 전에 난 오류다. 주 프로세스가 없었으니 이 숫자는 컨테이너가 아니라 `docker run` 명령이 남긴 것이고, 까닭도 `docker ps -a`가 아니라 명령을 친 자리에 나온다. 숫자는 바로 뒤에 `echo $?`를 쳐서 본다. 4절에서 이름이 겹쳤을 때나, 이미 쓰는 포트를 또 열려고 할 때가 그렇다.

137과 143은 128에 신호의 번호를 더한 값이다. 신호는 리눅스가 프로세스에게 보내는 짧은 알림으로, 끝내 달라는 부탁이 15번, 묻지 않고 끝내는 것이 9번이다. 부탁을 받고 끝난 앱이 모두 143을 남기지는 않는다. nginx는 정리를 마치고 0으로 끝났고, 자바로 만든 앱은 대개 143으로 끝난다. 메모리를 넘겨 137로 끝나는 모습은 3장에서 직접 만들어 본다.

앞으로 컨테이너가 꺼져 있으면 `docker ps -a`로 숫자를 보고, `docker logs`로 마지막 말을 읽고, 0인데 꺼졌다면 주 프로세스가 무엇이었는지를 따진다.

다 해 보았으면 치운다. 이미지는 남겨 두면 다음에 바로 뜬다. 자리가 아까우면 둘째 줄까지 친다.

```bash
docker rm -f web web2 hello bg app
docker image rm nginx:1.29-alpine
```

`docker ps -a`가 비어 있으면 끝이다. 지난번 웹 서버처럼 설정 폴더와 로그를 찾아다닐 일은 없다.

::: tip 핵심 정리
- `docker` 명령은 부탁을 전하고 일은 도커 엔진이 한다. 연결하지 못했다는 오류가 나오면 엔진이 켜져 있는지부터 본다.
- `docker run`은 이미지를 받고, 컨테이너를 만들고, 시작하는 일을 묶은 명령이다. 칠 때마다 새 컨테이너가 생긴다.
- 이미지는 바뀌지 않는 틀이고 컨테이너는 그것으로 찍어 낸 것이다. 안에서 고친 파일은 그 컨테이너에만 있다.
- 멈춘 컨테이너는 `docker start`로 다시 켜면 파일이 남아 있고, `docker rm`으로 지우면 함께 사라진다.
- 주 프로세스가 끝나면 컨테이너도 끝난다. 까닭은 `docker ps -a`의 종료 코드와 `docker logs`에서 찾는다.
:::

## 문제로 확인하기

::: quiz 확인
노트북을 껐다 켠 다음 `docker version`을 쳤더니 이렇게 나왔다. 무엇을 하면 되는가?

```text
Client:
 Version:           29.4.2
 …
 OS/Arch:           darwin/arm64
 Context:           default
failed to connect to the docker API at unix:///…/docker.sock; check if the path is correct and if the daemon is running: …
```

1. `docker` 명령을 지우고 다시 깐다
2. 멈춘 컨테이너를 모두 지우고 새로 띄운다
3. Docker Desktop이나 Colima를 켠다
4. `docker login`으로 도커 허브에 로그인한다

답: 3

Client가 나왔으니 `docker` 명령은 멀쩡하다. 답하지 않는 것은 엔진인데, 맥에서는 엔진이 리눅스 가상 머신 안에서 돈다. 노트북을 다시 켠 뒤 그 가상 머신이 아직 켜지지 않은 것이다.

컨테이너를 지우는 일도 엔진이 하므로 지금은 할 수 없다. 로그인은 이미지를 받을 때의 이야기다.
:::

::: quiz 확인
다음 명령을 차례로 쳤다. 그 뒤에 `docker ps`를 치면 컨테이너가 몇 개 나오는가?

```bash
docker run -d --name a -p 8080:80 nginx:1.29-alpine
docker run -d --name b -p 8081:80 nginx:1.29-alpine
docker run -d --name c alpine:3 echo hi
docker stop a
docker start c
```

답: 1 | 1개 | 한 개 | 하나

도는 것은 `b`뿐이다. `a`는 멈췄고, `c`는 `echo hi`가 끝나면서 함께 끝났다. `docker start c`로 다시 켜도 같은 명령을 한 번 더 돌리고 곧바로 끝난다.

`docker ps -a`라면 셋이 모두 나온다. 멈추거나 끝난 컨테이너는 지우기 전까지 남아 있다.
:::

::: quiz 확인
개발자가 파이썬 앱을 컨테이너로 띄우려고 `docker run -d --name py python:3.14-alpine`을 쳤다. 로그는 비어 있고 상태는 아래와 같다. 까닭은 무엇인가?

```text
NAMES     COMMAND     STATUS
py        "python3"   Exited (0) 1 second ago
```

1. 이미지를 받다가 끊겨 파일이 깨졌다
2. `-p`로 포트를 열지 않아 도커가 껐다
3. 메모리가 모자라 강제로 끝났다
4. 실행할 파일을 주지 않아 파이썬이 할 일 없이 끝났다

답: 4

`COMMAND`가 `python3`뿐이다. 파이썬은 실행할 파일이 없으면 사람이 치는 글자를 기다리는데, `-d`로 띄워 이어진 키보드가 없으니 바로 끝났다. 종료 코드 0이 탈 없이 끝났다고 말해 준다. 앱의 파일을 이미지에 담고 무엇을 실행할지 적는 일은 5장에서 한다.

메모리가 모자랐다면 137이 남는다. 포트를 열지 않아도 컨테이너는 돈다. 바깥에서 들어갈 길이 없을 뿐이다.
:::

## 다음 챕터

[컨테이너의 속: 네임스페이스와 cgroup](/study/kubernetes/03-namespaces-cgroups)에서는 1장에서 말로만 들은 칸막이를 열어 본다. 컨테이너 안의 프로세스가 밖에서는 어떻게 보이는지, 쓸 수 있는 메모리와 CPU는 어디에 적혀 있는지 직접 읽는다.
