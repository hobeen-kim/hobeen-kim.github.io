---
title: "Dockerfile로 이미지 굽기"
description: "파일 셋으로 farm-api 이미지를 굽고, 줄마다 무슨 일을 하는지 읽는다. 끝내라는 신호가 앱에 닿지 않는 까닭, 두 번째 빌드가 빠른 까닭을 직접 재 보고 레지스트리에 올린다."
date: 2026-12-24
tags: [도커, Dockerfile, 이미지, 빌드 캐시, 레지스트리]
prev: /study/kubernetes/04-image-layers
next: /study/kubernetes/06-small-safe-images
---

# Dockerfile로 이미지 굽기

## 면접 질문

::: details Q1. (기본) Dockerfile의 `RUN`과 `CMD`는 무엇이 다른가?
실행되는 때가 다르다. `RUN`은 이미지를 구울 때 한 번 돌고, 그때 바뀐 파일이 층으로 남는다. 라이브러리를 까는 일이 여기에 든다. `CMD`는 구울 때는 적어 두기만 하고, 컨테이너를 띄울 때마다 실행된다. 그래서 `CMD`는 층을 만들지 않고 이미지의 설정에만 남는다.
:::

::: details Q2. (기본) `CMD`와 `ENTRYPOINT`는 어떻게 다른가?
`docker run`의 이미지 이름 뒤에 무엇인가 적었을 때 갈린다. `CMD`는 기본값이라 적은 것으로 통째로 바뀐다. `ENTRYPOINT`는 그대로 남고, 적은 것이 그 뒤에 인자로 붙는다. 둘을 함께 쓰면 `ENTRYPOINT`가 실행할 프로그램, `CMD`가 그 프로그램에 줄 기본 인자가 된다. 앱 하나를 돌리는 이미지는 `CMD`만으로 충분하고, 명령줄 도구처럼 쓰는 이미지에 `ENTRYPOINT`가 어울린다.
:::

::: details Q3. (기본) 라이브러리 목록을 소스보다 먼저 복사하는 까닭은 무엇인가?
빌드 캐시를 살리기 위해서다. 도커는 앞의 빌드에서 한 단계의 결과를 다시 쓰다가, 달라진 단계를 만나면 거기서부터 끝까지 새로 한다. 소스는 날마다 바뀌고 라이브러리 목록은 가끔 바뀐다. 목록을 먼저 넣고 설치까지 끝낸 다음 소스를 넣으면, 소스만 고친 날에는 설치를 건너뛴다.
:::

::: details Q4. (심화) `docker stop`을 치면 늘 10초가 걸리고 종료 코드 137로 끝난다. 무엇을 의심하는가?
끝내라는 신호(SIGTERM)가 앱에 닿지 않는 것을 의심한다. `docker stop`은 컨테이너의 1번 프로세스에게만 신호를 보낸다. 시작 스크립트가 1번이면 셸은 신호를 앱에 전하지 않고, 도커는 10초를 기다리다 SIGKILL로 강제로 끝낸다. `docker exec`로 `ps`를 쳐서 1번이 누구인지 본다. 스크립트라면 마지막 줄을 `exec python app.py`처럼 바꾸고, `CMD`는 대괄호를 쓰는 모양으로 적는다. 앱이 1번인데도 그렇다면 앱에 SIGTERM을 받아 정리하는 코드가 없는 것이다.
:::

::: details Q5. (심화) 매주 이미지를 새로 굽는데도 운영체제 패키지의 보안 수정이 들어오지 않는다. 왜 그런가?
`RUN`의 캐시는 명령의 글자만 보기 때문이다. `apk add curl`이라는 줄이 그대로면 몇 달 전에 받은 결과를 다시 쓴다. 내려받을 곳에 새 판이 나왔는지는 확인하지 않는다. 정기적으로 굽는 빌드에는 `--no-cache`와 `--pull`을 줘서 명령을 다시 돌리고 바탕 이미지도 새로 받는다.
:::

::: info 학습 목표
- 앱 하나를 Dockerfile로 구워 띄우고, 같은 Dockerfile로 두 판을 만들 수 있다.
- `docker history`를 보고 층을 만드는 줄과 설정만 바꾸는 줄을 가려낼 수 있다.
- `docker stop`이 10초씩 걸리는 컨테이너에서 까닭을 찾아 고칠 수 있다.
- 빌드 캐시가 살아남도록 줄의 순서를 정하고, 이미지에 들어가면 안 되는 파일을 뺄 수 있다.
- 이미지에 레지스트리의 이름을 붙여 올리고, 다른 곳에서 받아 띄울 수 있다.
:::

1장에서 farm-api를 서버에 올리던 날, 소라는 옛 파이썬에 한 번, 깔려 있지 않던 pg8000에 또 한 번 걸려 넘어졌다. 그 뒤로 개발자는 앱을 넘길 때 쪽지를 함께 건넨다. 파이썬 3.14를 깔고, pg8000의 1.31.5판을 깔고, `app.py`를 복사하고, `python app.py`로 띄우면 된다고 적혀 있다. 쪽지가 있어도 서버를 새로 세울 때마다 사람이 읽고 손으로 따라 해야 한다. 한 줄을 빠뜨리면 그 서버만 다르게 돈다.

같은 내용을 도커가 읽고 따라 하게 적은 것이 **Dockerfile**이다. 한 번 적어 두면 누가 어디서 굽든 같은 차례로 같은 일을 한다.

## 1. farm-api를 이미지로

필요한 파일은 셋이다. 앱의 소스 `app.py`, 쓰는 라이브러리를 적은 `requirements.txt`, 그리고 Dockerfile이다. 새 폴더를 만들어 받아 온다.

```bash
mkdir farm-api && cd farm-api
for f in app.py requirements.txt Dockerfile; do
  curl -O https://hobeen-kim.github.io/files/study-kubernetes/farm-api/$f
done
```

`Dockerfile`은 확장자가 없는 글 파일이다. 열어 보면 열 줄이 전부다.

```dockerfile
FROM python:3.14-alpine
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app.py .
ARG APP_VERSION=1.0
ENV APP_VERSION=$APP_VERSION
USER 10001
EXPOSE 8080
CMD ["python", "app.py"]
```

처음 보는 줄이 있어도 개발자의 쪽지와 같은 차례라는 것은 알아볼 수 있다. 파이썬이 든 이미지에서 시작해, 라이브러리를 깔고, 소스를 넣고, 띄울 명령을 적었다. 줄마다의 뜻은 2절에서 읽기로 하고 굽기부터 한다. `-t`는 구운 이미지에 붙일 이름과 태그이고, 맨 끝의 점은 재료가 지금 이 폴더에 있다는 뜻이다. 점까지가 명령이니 빠뜨리지 않는다.

```bash
docker build -t farm-api:1.0 .
```

```text
[+] Building 5.1s (10/10) FINISHED
 …
 => [1/5] FROM docker.io/library/python:3.14-alpine@sha256:9d944bbbe74e157fd2489f44c5217fdf29c5edde…  0.0s
 …
 => [3/5] COPY requirements.txt .                                                                     0.0s
 => [4/5] RUN pip install --no-cache-dir -r requirements.txt                                          3.7s
 => [5/5] COPY app.py .                                                                               0.0s
 => exporting to image                                                                                1.1s
 …
```

줄이 많이 지나가지만 `[1/5]`에서 `[5/5]`까지만 보면 된다. Dockerfile을 위에서 아래로 따라가며 파일을 만지는 줄을 하나씩 해낸 기록이다. 시간은 거의 다 라이브러리를 내려받는 4단계에서 썼다. 처음 굽는 컴퓨터라면 1단계에서 파이썬 이미지를 받는 시간이 더 든다.

구운 이미지는 2장에서 받아 쓰던 이미지와 똑같이 띄운다. 앱이 켜지는 데 1초쯤 걸리므로, 띄우자마자 불러 빈 답(`Empty reply`)이 오면 한 번 더 부른다.

```bash
docker run -d --name farm-api -p 8080:8080 farm-api:1.0
curl localhost:8080
docker logs farm-api
```

```text
e898e928eab2ac0808292baf98e548a5bd48e7a4e35baf34f5e59e9bc7ee8da8

{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "e898e928eab2"}

{"time": "11:10:45", "pod": "e898e928eab2", "event": "started", "version": "1.0"}
{"time": "11:10:46", "pod": "e898e928eab2", "method": "GET", "path": "/", "status": 200}
```

소라의 컴퓨터에는 파이썬도 pg8000도 깔려 있지 않다. 그래도 앱이 답한다. 필요한 것이 모두 이미지 안에 들어 있기 때문이다. 답에 있는 `pod`는 앱이 도는 컴퓨터의 이름인데, 컨테이너 안에서는 컨테이너 ID의 앞자리가 나온다.

![폴더의 파일과 받아 온 파이썬 이미지로 이미지를 한 번 굽고, 그 이미지로 컨테이너를 여럿 띄우는 모습](/images/study-kubernetes/05-build-and-run-light.png)
![폴더의 파일과 받아 온 파이썬 이미지로 이미지를 한 번 굽고, 그 이미지로 컨테이너를 여럿 띄우는 모습](/images/study-kubernetes/05-build-and-run-dark.png)

그림의 가운데를 사이에 둔 두 명령을 갈라 두면 뒤의 이야기가 쉬워진다. `docker build`는 이미지를 만드는 일이고 한 번만 한다. `docker run`은 다 만든 이미지로 컨테이너를 띄우는 일이고 띄울 때마다 한다. Dockerfile의 줄은 대부분 앞쪽에서 할 일이고, 맨 끝의 `CMD`는 뒤쪽에서 할 일을 미리 적어 둔 것이다.

### 2.0도 굽기

뒤의 장에서 새 판으로 바꾸는 연습을 하려면 이미지가 하나 더 있어야 한다. farm-api는 자기 판 번호를 `APP_VERSION`에서 읽으므로, 그 값만 바꿔 한 번 더 굽는다. 끝줄의 `docker images`는 2장의 `docker image ls`와 같은 명령이다.

```bash
docker rm -f farm-api
docker build --build-arg APP_VERSION=2.0 -t farm-api:2.0 .
docker images farm-api
```

```text
farm-api

[+] Building 1.6s (10/10) FINISHED
 …
 => CACHED [2/5] WORKDIR /app                                                                         0.0s
 => CACHED [3/5] COPY requirements.txt .                                                              0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                                   0.0s
 => CACHED [5/5] COPY app.py .                                                                        0.0s
 …

IMAGE          ID             DISK USAGE   CONTENT SIZE   EXTRA
farm-api:1.0   5ba1e89cbe40       98.9MB         23.1MB
farm-api:2.0   99824b68c0fb       98.9MB         23.1MB
```

이번에는 2초도 걸리지 않았고 단계마다 `CACHED`가 붙었다. 앞에서 해 둔 결과를 다시 썼다는 표시인데, 언제 다시 쓰고 언제 새로 하는지는 4절에서 재 본다. 이 두 이미지는 지우지 않고 둔다. 9장에서 컴포즈(컨테이너 여럿을 파일 하나로 띄우는 도구)로 묶을 때도, 2부에서 쿠버네티스에 올릴 때도 이것을 쓴다.

## 2. 한 줄씩 읽기

이제 열 줄을 차례로 읽는다. 읽으면서 볼 것은 하나다. 이 줄은 이미지에 파일을 남기는가, 설정만 적는가?

`FROM`은 어느 이미지 위에 쌓을지 정한다. `python:3.14-alpine`은 알파인이라는 작은 리눅스에 파이썬 3.14를 깔아 둔 이미지다. 빈 바닥에서 운영체제부터 깔지 않고, 남이 잘 만들어 둔 것 위에 우리 층만 얹는다. 이렇게 밑에 까는 이미지를 바탕 이미지(base image)라고 한다. 고르는 법은 [6장](/study/kubernetes/06-small-safe-images)에서 견주어 본다.

`WORKDIR /app`은 다음 줄부터 일할 폴더를 정한다. 그런 폴더가 없으면 만들어 준다. 셸에서 하던 버릇대로 `RUN cd /app`이라고 적으면 소용이 없다. `RUN`은 줄마다 새 셸에서 돌고 끝나서, 한 줄에서 옮긴 자리가 다음 줄로 이어지지 않는다.

`COPY requirements.txt .`는 내 폴더의 파일을 이미지 안으로 넣는다. 뒤의 점은 방금 정한 `/app`이다. 비슷한 명령으로 `ADD`가 있다. 인터넷 주소에서 내려받거나 압축된 tar를 풀어 넣는 일까지 하는데, 그럴 일이 없으면 [`COPY`를 쓰라고](https://docs.docker.com/build/building/best-practices/#add-or-copy) 도커 문서도 권한다. 하는 일이 하나뿐이라 읽는 사람이 헷갈리지 않는다.

`RUN pip install …`은 이미지 안에서 명령을 돌리고, 그때 바뀐 파일을 남긴다. 여기서는 라이브러리가 남는다. `--no-cache-dir`은 pip가 내려받은 원본을 보관하지 않게 하는 옵션이다. 컨테이너 안에서 다시 깔 일이 없으니 자리만 차지한다.

`ARG`와 `ENV`는 이름이 같은 변수를 두 번 적은 것처럼 보이지만 사는 곳이 다르다. `ARG`는 굽는 동안에만 쓰는 값이고, 아까 `--build-arg`로 바꾼 것이 이것이다. `ENV`는 띄운 컨테이너 안에서도 보이는 환경 변수다. farm-api는 도는 동안 판 번호를 알아야 하므로, 구울 때 받은 값을 `ENV`로 옮겨 적었다. 둘 다 비밀번호를 넣는 자리는 아니다. 이미지를 받은 사람이 값을 그대로 볼 수 있다는 것을 6장에서 확인한다.

`USER 10001`은 앱을 어느 사용자로 돌릴지 정한다. 적지 않으면 관리자인 root로 돈다. 왜 이름이 아니라 번호인지도 6장에 있다.

`EXPOSE 8080`은 이 앱이 8080번에서 듣는다고 적어 두는 메모다. 이 줄이 있다고 문이 열리지는 않는다. 밖에서 들어오게 하는 것은 `docker run`의 `-p`이고, `EXPOSE`를 지워도 `-p`로 여는 데는 아무 지장이 없다.

`CMD`는 띄울 때 실행할 명령이다. 할 이야기가 많아 3절로 미루고, 지금까지 읽은 줄이 이미지에 무엇을 남겼는지부터 본다. 4장에서 쓴 `docker history`에서 우리가 쌓은 부분만 잘라 냈다.

```bash
docker history --format 'table {{.CreatedBy}}\t{{.Size}}' farm-api:1.0
```

```text
CREATED BY                                      SIZE
CMD ["python" "app.py"]                         0B
EXPOSE [8080/tcp]                               0B
USER 10001                                      0B
ENV APP_VERSION=1.0                             0B
ARG APP_VERSION=1.0                             0B
COPY app.py . # buildkit                        16.4kB
RUN /bin/sh -c pip install --no-cache-dir -r…   16.9MB
COPY requirements.txt . # buildkit              12.3kB
WORKDIR /app                                    8.19kB
…
```

아래에서 위로 읽으면 Dockerfile과 같은 차례다. 크기가 있는 줄은 넷뿐이다. 파일을 바꾸는 `RUN`과 `COPY`, 폴더를 새로 만든 `WORKDIR`이 층을 하나씩 남겼다. 나머지는 `0B`로, 이미지에 딸린 설정만 고쳤다.

Dockerfile은 줄마다 층이 생긴다는 말이 널리 퍼져 있지만 이렇게 파일을 바꾸는 줄만 층이 된다. 1.0과 2.0의 차이도 여기서 드러난다. 둘은 `APP_VERSION`이라는 설정만 다르니 층은 하나도 빠짐없이 같다. 그래서 디스크에도 층은 한 벌만 있다.

## 3. 무엇을 실행할까

`CMD`에 적은 것은 기본값이다. `docker run`에서 이미지 이름 뒤에 다른 명령을 적으면 그것이 대신 실행된다. 이미지에 든 파이썬이 몇 판인지 궁금하면 이렇게 물어볼 수 있다.

```bash
docker run --rm farm-api:1.0 python --version
```

```text
Python 3.14.11
```

앱은 뜨지 않았다. `CMD ["python", "app.py"]` 자리에 `python --version`이 통째로 들어갔기 때문이다. 앱을 띄우는 이미지에는 이 성질이 편하다. 평소에는 이름만 적어 띄우고, 속을 들여다볼 때만 다른 명령을 준다.

반대로 명령은 늘 같고 인자만 바꾸고 싶은 이미지도 있다. 소라가 모종 철의 일정을 짜려고 달력을 찍는 작은 도구를 만든다고 하자. `farm-api` 폴더의 Dockerfile은 4절에서 다시 쓰니 건드리지 않고, 옆에 새 폴더를 만든다.

```bash
mkdir ../farm-calendar && cd ../farm-calendar
```

여기에 세 줄짜리 Dockerfile을 적는다.

```dockerfile
FROM python:3.14-alpine
ENTRYPOINT ["python", "-m", "calendar"]
CMD ["2027", "3"]
```

`ENTRYPOINT`는 이 이미지가 실행할 프로그램이고, `CMD`는 그 뒤에 붙일 기본 인자가 된다. 그냥 띄우면 3월이 나오고, 다른 달을 적으면 인자만 바뀐다.

```bash
docker build -t farm-calendar:1.0 .
docker run --rm farm-calendar:1.0
docker run --rm farm-calendar:1.0 2027 4
```

```text
…

     March 2027
Mo Tu We Th Fr Sa Su
 1  2  3  4  5  6  7
 8  9 10 11 12 13 14
…

     April 2027
Mo Tu We Th Fr Sa Su
          1  2  3  4
 5  6  7  8  9 10 11
…
```

두 이미지에 같은 자리에 같은 것을 적어도 하는 일이 갈린다.

| 띄울 때 적은 것 | `CMD`만 있는 farm-api | `ENTRYPOINT`가 있는 달력 |
|---|---|---|
| 없음 | `python app.py` | `python -m calendar 2027 3` |
| `2027 4` | `2027`이라는 명령을 찾다 실패 | `python -m calendar 2027 4` |
| `sh` | 셸이 열린다 | `sh`를 연도로 읽고 오류 |

오른쪽 아래 칸 때문에 `ENTRYPOINT`가 있는 이미지를 처음 만지는 사람이 자주 당황한다. 들어가 보려고 `sh`를 적었는데 엉뚱한 오류가 나온다. 이럴 때는 `docker run --rm -it --entrypoint sh farm-calendar:1.0`처럼 `ENTRYPOINT`까지 바꿔 띄운다. farm-api처럼 앱 하나를 돌리는 이미지라면 `CMD`만으로 충분하다.

### 끄는 데 10초가 걸린다

개발자가 앱을 띄우기 전에 준비할 일이 생겼다며 시작 스크립트를 넣었다. 하는 일은 한 줄을 찍고 앱을 띄우는 것뿐이다. 이번에도 `mkdir ../farm-start && cd ../farm-start`로 새 폴더를 만들고, 거기에 `start.sh`를 적는다.

```bash
# start.sh
echo "농장 설정을 읽는다"
python app.py
```

같은 폴더에 둘 Dockerfile은 이미 구운 farm-api 위에 두 줄만 얹는다. 우리가 구운 이미지도 이렇게 바탕으로 쓸 수 있다.

```dockerfile
FROM farm-api:1.0
COPY start.sh .
CMD ["sh", "start.sh"]
```

구워서 띄우니 앱은 잘 답한다. 그런데 끌 때가 이상하다. `docker stop`이 한참 멈춰 있다가 돌아온다.

```bash
docker build -t farm-api:start .
docker run -d --name farm-start farm-api:start
time docker stop farm-start
```

스크립트가 없는 1.0도 같은 방법으로 재서 나란히 놓았다.

| 이미지 | `docker stop`에 걸린 시간 | 종료 코드 |
|---|---:|---:|
| `farm-api:1.0` | 0.7초 | 0 |
| `farm-api:start` | 10.7초 | 137 |

로그를 보면 차이가 더 뚜렷하다. 위가 1.0, 아래가 스크립트로 띄운 것이다.

```text
{"time": "11:15:41", "pod": "47a3877cd6e0", "event": "started", "version": "1.0"}
{"time": "11:15:42", "pod": "47a3877cd6e0", "event": "stopping", "signal": "SIGTERM"}
{"time": "11:15:43", "pod": "47a3877cd6e0", "event": "stopped"}

농장 설정을 읽는다
{"time": "11:15:47", "pod": "cf7eec9b2f77", "event": "started", "version": "1.0"}
```

1.0은 SIGTERM(2장에서 본 15번 신호)을 받고 하던 일을 정리한 다음 스스로 끝났다. 아래쪽 앱은 끝내라는 말을 듣지 못했다. 아무것도 모른 채 돌다가 10초 뒤에 강제로 꺼졌다. 답하던 요청이 있었다면 그 자리에서 끊겼을 것이다. 누가 신호를 받았는지는 컨테이너 안의 프로세스를 보면 나온다. 꺼진 것을 다시 띄워 들여다본다.

```bash
docker start farm-start
docker exec farm-start ps -o pid,ppid,args
```

```text
farm-start

PID   PPID  COMMAND
    1     0 sh start.sh
    7     1 python app.py
    8     0 ps -o pid,ppid,args
```

앱이 7번이다. 3장에서 본 1번 자리에는 스크립트를 읽는 셸이 앉아 있다. `docker stop`은 컨테이너의 모든 프로세스가 아니라 1번에게만 신호를 보낸다.

![앱이 1번이면 SIGTERM을 받아 곧바로 끝나고, 셸이 1번이면 앱에 전해지지 않아 10초 뒤 강제로 끝나는 모습](/images/study-kubernetes/05-signal-light.png)
![앱이 1번이면 SIGTERM을 받아 곧바로 끝나고, 셸이 1번이면 앱에 전해지지 않아 10초 뒤 강제로 끝나는 모습](/images/study-kubernetes/05-signal-dark.png)

그림의 오른쪽에서 셸은 받은 신호를 자식인 앱에 전하지 않는다. 그렇다고 셸이 끝나지도 않는다. 보통의 프로세스라면 SIGTERM을 받고 그대로 끝났을 것이다. 리눅스는 1번을 특별히 다뤄서, 스스로 받겠다고 처리하는 코드를 달아 둔 신호만 [1번에게 전한다](https://man7.org/linux/man-pages/man7/pid_namespaces.7.html). 셸에는 그런 코드가 없으니 신호는 없던 일이 된다. 10초를 기다린 도커는 SIGKILL을 보낸다. 컨테이너 밖에서 보낸 SIGKILL은 1번도 막지 못하고, 컨테이너는 137(128에 SIGKILL의 번호 9를 더한 값)로 끝난다.

고치는 법은 낱말 하나다. 스크립트의 마지막 줄을 `exec python app.py`로 바꾼다. `exec`는 새 프로세스를 만들지 않고 셸이 자기 자리를 앱에게 넘기게 한다. 띄워 둔 것을 `docker rm -f farm-start`로 지우고 다시 구워 띄워 보면 1번이 `python app.py`로 바뀌고, `docker stop`도 1초 안에 끝난다.

### 대괄호로 적는 까닭

스크립트를 쓰지 않아도 같은 일이 생길 수 있다. `CMD`를 적는 모양이 둘이기 때문이다. 지금까지 쓴 것은 낱말을 대괄호로 묶은 배열이고, `CMD python app.py`처럼 문장으로 적을 수도 있다. 문장으로 적으면 도커는 앞에 `/bin/sh -c`를 붙여 저장한다. 앱을 셸이 띄우게 되니 1번이 셸이 될 수 있다.

될 수 있다고 쓴 것은 셸마다 달라서다. 데비안이 바탕인 `python:3.14-slim`에서 재 보니 1번이 `/bin/sh -c python app.py`였고, 끄는 데 10.3초가 걸려 137로 끝났다. 알파인의 셸은 할 일이 하나뿐이면 자리를 넘겨주어 앱이 1번이 되었다. 바탕 이미지에 따라 달라지는 일에 기댈 까닭이 없으니 대괄호로 적는다. 요즘 도커는 문장으로 적은 `CMD`를 보면 `JSONArgsRecommended`라는 경고로 알려 준다.

대신 대괄호로 적으면 셸이 해 주던 일도 없다. `CMD ["echo", "$HOME"]`은 홈 폴더가 아니라 `$HOME`이라는 글자를 그대로 찍는다. 변수를 풀어야 하면 앱이 환경 변수를 직접 읽게 하거나, `exec`로 끝나는 시작 스크립트를 쓴다.

### 앱이 1번인데도 10초가 걸리면

앱에 SIGTERM을 받는 코드가 없는 것이다. 앞에서 본 1번의 규칙은 앱에게도 똑같이 적용된다. 고칠 자리는 앱이다. farm-api는 신호를 받으면 새 요청을 막고, 하던 요청을 마친 뒤 끝나도록 짜여 있다.

남이 만든 프로그램이라 고칠 수 없다면 `docker run --init`을 쓴다. 도커가 아주 작은 프로그램을 1번에 앉히고, 그 프로그램이 받은 신호를 자식에게 넘긴다. 다만 넘겨주는 것은 바로 아래 자식까지다. `exec`로 고치기 전의 `farm-api:start`를 `--init`으로 띄워 보니 금방 꺼지기는 했는데 로그에 `stopping`이 없었다. 이제 셸은 1번이 아니라서 SIGTERM에 그대로 끝난다. 셸이 끝나면 1번의 작은 프로그램도 따라 끝나고, 1번이 없어진 컨테이너에 남은 프로세스는 커널이 모두 강제로 끝낸다. 앱은 여전히 신호를 듣지 못한 채 함께 사라진 것이다. 시작 스크립트가 있다면 `--init`이 아니라 `exec`가 답이다.

쿠버네티스도 파드를 끌 때 같은 신호를 같은 자리에 보낸다. 여기서 앱이 신호를 받게 해 두면 [18장](/study/kubernetes/18-pod-lifecycle)에서 요청을 흘리지 않고 끄는 이야기로 바로 이어진다.

## 4. 두 번째 빌드가 빠른 까닭

1절에서 2.0을 구울 때 단계마다 `CACHED`가 붙었다. 도커는 한 단계를 해낼 때마다 결과를 남겨 두고, 다음 빌드에서 그 단계가 전과 같으면 다시 하지 않는다. 이렇게 남겨 둔 결과가 **빌드 캐시**(build cache)다. 그런데 이 캐시는 줄의 순서에 따라 거의 쓸모가 없어지기도 한다.

farm-api의 Dockerfile은 `COPY`를 두 번 쓴다. 폴더를 한 번에 넣으면 한 줄이 줄어들 텐데 왜 나눴을까. 원본은 두고 폴더를 하나 복사해서 견주어 본다.

```bash
cp -r ../farm-api ../farm-cache && cd ../farm-cache
```

여기에 두 `COPY`를 합친 `Dockerfile.slow`를 만든다. 달라진 것은 가운데 세 줄이 두 줄이 된 것뿐이고, 나머지는 Dockerfile에서 그대로 옮긴다.

```dockerfile
FROM python:3.14-alpine
WORKDIR /app
COPY . .
RUN pip install --no-cache-dir -r requirements.txt
# … ARG부터 CMD까지는 같다
```

두 가지로 한 번씩 구워 캐시를 채운 다음, `app.py`에 주석 한 줄을 더해 다시 굽는다. 개발자가 날마다 하는 일이 이것이다. 이름이 `Dockerfile`이 아닌 파일로 구울 때는 `-f`로 알려 준다.

```bash
docker build -t farm-api:test .
docker build -f Dockerfile.slow -t farm-api:slow .
echo "# 한 줄 고침" >> app.py
docker build -t farm-api:test .
docker build -f Dockerfile.slow -t farm-api:slow .
```

```text
[+] Building 0.5s (10/10) FINISHED
 …
 => CACHED [2/5] WORKDIR /app                                                                         0.0s
 => CACHED [3/5] COPY requirements.txt .                                                              0.0s
 => CACHED [4/5] RUN pip install --no-cache-dir -r requirements.txt                                   0.0s
 => [5/5] COPY app.py .                                                                               0.0s
 …

[+] Building 5.5s (9/9) FINISHED
 …
 => CACHED [2/4] WORKDIR /app                                                                         0.0s
 => [3/4] COPY . .                                                                                    0.0s
 => [4/4] RUN pip install --no-cache-dir -r requirements.txt                                          3.3s
 …
```

소스를 고친 뒤에 구운 둘의 출력이다. 고친 것은 똑같이 한 줄인데 0.5초와 5.5초로 갈렸다. 아래쪽은 바뀌지도 않은 라이브러리를 처음부터 다시 깔았다. 컴퓨터가 한가할 때 세 번 더 재 보니 위쪽은 모두 0.1초, 아래쪽은 2.4초에서 3.8초였다.

![app.py 한 줄을 고쳤을 때, 목록을 먼저 넣으면 마지막 단계만 다시 하고 통째로 넣으면 설치까지 다시 하는 모습](/images/study-kubernetes/05-cache-order-light.png)
![app.py 한 줄을 고쳤을 때, 목록을 먼저 넣으면 마지막 단계만 다시 하고 통째로 넣으면 설치까지 다시 하는 모습](/images/study-kubernetes/05-cache-order-dark.png)

단계마다 바로 앞까지의 결과를 바탕으로 삼는다. 그래서 한 단계가 달라지면 그 뒤의 단계도 모두 새로 해야 한다. Dockerfile에서도 그림에서도 그 줄보다 아래에 있는 것들이다. 그림의 오른쪽은 폴더를 통째로 넣는 바람에 `app.py`가 바뀐 것을 둘째 칸에서 만났고, 그 아래의 설치까지 다시 했다. 왼쪽은 맨 끝에서야 만났다. 라이브러리가 이 앱처럼 다섯 개가 아니라 수백 개라면 이 차이는 몇 분이 된다.

여기서 줄을 놓는 기준이 나온다. 드물게 바뀌는 것을 위에, 자주 바뀌는 것을 아래에 둔다. 어느 언어든 라이브러리 목록(`package.json`, `build.gradle`, `go.mod`)을 먼저 넣고, 설치하고, 소스를 나중에 넣는 까닭이 이것이다.

### 캐시가 보는 것과 보지 않는 것

같은 단계인지 가리는 방법은 줄마다 다르다. `COPY`는 파일의 [내용과 권한을 본다](https://docs.docker.com/build/cache/invalidation/). `touch app.py`로 고친 시각만 바꾸면 캐시가 그대로 쓰이고, `chmod`로 권한을 바꾸면 그 단계부터 새로 한다.

`RUN`은 명령의 글자만 본다. 이쪽은 편하면서도 조심해야 한다. `RUN apk add curl`이라는 줄이 그대로면, 그사이 curl의 보안 구멍을 막은 판이 나왔어도 몇 달 전에 깐 것을 계속 쓴다. 그래서 정기적으로 새로 굽는 빌드에는 옵션 둘을 준다.

```bash
docker build --no-cache --pull -t farm-api:test .
```

`--no-cache`는 남겨 둔 결과를 쓰지 않게 하고, `--pull`은 바탕 이미지에 새것이 있는지 확인해 받게 한다. 데비안 계열에서 `apt-get update`와 `apt-get install`을 한 `RUN`에 묶어 쓰는 까닭도 같다. 둘을 나누면 몇 달 전에 받은 목록을 캐시에서 꺼내, 이제는 없는 판을 받으러 가기도 한다.

## 5. 빌드에 보내는 것 줄이기

`docker build` 끝의 점으로 돌아가 보자. 이 점이 가리키는 폴더를 **빌드 문맥**(build context)이라고 한다. 이미지를 굽는 것은 `docker` 명령이 아니라 그 뒤에 있는 도커 엔진이라, `COPY`할 파일은 문맥에서 엔진으로 보내야 한다. 문맥 밖의 파일은 보낼 수 없다. `COPY ../shared/app.py .`라고 적으면 그런 파일이 없다며 실패한다.

문제는 문맥 안에 넣고 싶지 않은 것도 있다는 점이다. 개발자의 폴더에는 데이터베이스 비밀번호를 적은 `.env`, 며칠 전에 떠 둔 30MB짜리 백업 `worklog-backup.dump`, Git의 기록이 든 `.git`이 함께 있었다. 4절의 `farm-cache` 폴더에 같은 것을 만들어 넣고 두 Dockerfile로 다시 구워 본다.

```bash
echo "DB_PASSWORD=mojong-2027" > .env
head -c 31457280 /dev/urandom > worklog-backup.dump
git init -q
docker build -t farm-api:test .
docker build -f Dockerfile.slow -t farm-api:slow .
```

출력에서 엔진으로 보낸 양이 적힌 줄만 뽑았다.

```text
 => => transferring context: 4.53kB          ← COPY app.py . 처럼 골라 넣을 때
 => => transferring context: 31.49MB         ← COPY . . 로 통째로 넣을 때
```

골라 넣은 쪽은 필요한 두 파일만 갔다. 앞의 빌드에서 보낸 것은 다시 보내지 않으므로, 4절에 이어서 구웠다면 이보다 작은 수가 나온다. 통째로 넣은 쪽은 백업까지 모두 갔고, 간 것은 그대로 이미지에 들어앉았다.

```bash
docker run --rm farm-api:slow ls -A
docker run --rm farm-api:slow cat .env
```

```text
.env
.git
Dockerfile
Dockerfile.slow
app.py
requirements.txt
worklog-backup.dump

DB_PASSWORD=mojong-2027
```

이미지는 99MB에서 162MB로 불었다. 보낸 것은 31MB 남짓이지만 백업 파일은 압축해도 줄지 않아서, 2장에서 본 대로 압축본과 푼 것을 더하면 두 배가 된다. 더 큰 일은 이제 이 이미지를 받는 사람이면 누구나 비밀번호와 백업을 읽을 수 있다는 것이다. 앱은 멀쩡히 돌기 때문에 아무도 알아채지 못한다.

막는 방법은 둘이고 함께 쓴다. 하나는 farm-api처럼 필요한 파일만 골라 `COPY`하는 것이다. 소스가 여러 폴더로 나뉜 앱이라면 `COPY src/ ./src/`처럼 폴더를 고른다. 다른 하나는 보내지 않을 것을 `.dockerignore`에 적어 두는 것이다. Dockerfile과 같은 폴더에 두고 `.gitignore`와 비슷하게 한 줄에 하나씩 적는다.

```text
.git
.env
*.dump
Dockerfile*
.dockerignore
```

이 파일을 두고 `COPY . .`로 다시 구우니 보낸 양이 4.51kB로 줄었고, 이미지에는 `app.py`와 `requirements.txt`만 들어갔다. 나중에 누가 Dockerfile을 고쳐 폴더를 통째로 넣더라도 `.env`는 따라 들어가지 않는다. 캐시에도 도움이 된다. `.git`은 커밋할 때마다 바뀌므로, 문맥에 들어 있으면 `COPY . .`의 캐시가 늘 깨진다.

## 6. 레지스트리에 올리기

여기까지 구운 이미지는 내 컴퓨터에만 있다. 서버가 받아 가려면 둘 다 닿을 수 있는 곳에 올려야 한다. 그곳이 2장에서 이미지를 받아 온 레지스트리다. 연습 삼아 하나를 내 컴퓨터에 띄운다. 레지스트리도 이미지로 나와 있다.

```bash
docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3
```

레지스트리는 5000번에서 듣는다. 맥에서는 AirPlay가 5000번을 쓰고 있을 때가 많아 5001로 이었다. 앞에 붙인 `127.0.0.1`은 내 컴퓨터에서만 닿게 한다는 뜻이고, 7장에서 자세히 본다.

어느 레지스트리로 올릴지는 따로 적는 칸이 없다. 이미지의 이름이 곧 주소다. 이름의 첫 토막에 레지스트리의 주소를 적으면 그리로 가고, `farm-api:1.0`처럼 주소가 없으면 도커 허브로 간다. 그래서 올리기 전에 주소가 든 이름을 하나 더 붙인다.

```bash
docker tag farm-api:1.0 localhost:5001/farm-api:1.0
docker tag farm-api:2.0 localhost:5001/farm-api:2.0
docker push localhost:5001/farm-api:1.0
docker push localhost:5001/farm-api:2.0
```

```text
The push refers to repository [localhost:5001/farm-api]
de91c0a2b556: Pushed
ff1f3b5cb1be: Pushed
…
1.0: digest: sha256:5ba1e89cbe400440b6156ede114d4201e3377ea14338b54c92a3ee406bd68e98 size: 856

The push refers to repository [localhost:5001/farm-api]
4f76ffead469: Pushed
8af6d9239477: Layer already exists
a41bd753a09b: Layer already exists
…
2.0: digest: sha256:99824b68c0fbe4a4106d1ab702fe318aaeda613323392c011a8a82ae3b52a3b9 size: 856
```

`docker tag`는 이미지를 복사하지 않고 이름표만 하나 더 단다. 올릴 때도 층 단위로 움직인다. 1.0을 올릴 때는 층마다 `Pushed`가 나왔지만, 2.0의 층은 모두 `Layer already exists`다. 2절에서 본 대로 두 판의 층이 같으니 다시 보낼 것이 없다. 하나 있는 `Pushed`는 층이 아니라 어떻게 구웠는지를 적은 기록이다. 새 판을 낼 때마다 이미지를 통째로 올리는 것이 아니라 달라진 층만 오간다.

끝줄의 다이제스트는 4장에서 본 내용의 해시다. 서버가 정말 같은 것을 받는지는 이 값으로 확인한다. 내 컴퓨터에서 이름을 지우고, 처음 보는 서버인 셈 치고 띄워 본다. `docker rmi`는 2장의 `docker image rm`과 같은 명령이다.

```bash
docker rmi localhost:5001/farm-api:2.0
docker run -d --name farm-server localhost:5001/farm-api:2.0
docker logs farm-server
```

```text
Untagged: localhost:5001/farm-api:2.0

Unable to find image 'localhost:5001/farm-api:2.0' locally
2.0: Pulling from farm-api
Digest: sha256:99824b68c0fbe4a4106d1ab702fe318aaeda613323392c011a8a82ae3b52a3b9
Status: Downloaded newer image for localhost:5001/farm-api:2.0
9f5cce5fb0cc9cc43d994d6933711f47e5db68c1f47b6cef62035dbce2e3b9d8

{"time": "11:20:26", "pod": "9f5cce5fb0cc", "event": "started", "version": "2.0"}
```

올릴 때와 받을 때의 다이제스트가 같다. 운영에서도 달라지는 것은 이름뿐이다. 회사의 레지스트리가 `registry.saessak.example`이라면 `docker login registry.saessak.example`로 로그인하고, `registry.saessak.example/farm-api:1.0`이라는 이름을 붙여 올린다. 도커 허브라면 `내아이디/farm-api:1.0`이다.

::: warning 맥에서 구워 서버에 올릴 때
`docker build`는 굽는 컴퓨터의 CPU에 맞춰 굽는다. 요즘 맥은 arm64이고 서버는 amd64(x86이라고도 한다)인 때가 많아서, 그대로 올리면 서버에서 [4장](/study/kubernetes/04-image-layers)의 `exec format error`를 만난다. 서버에 맞추려면 `docker build --platform linux/amd64 …`로 굽는다. 다른 CPU용으로 구울 때는 `RUN`을 [흉내 내며 돌리느라](https://docs.docker.com/build/building/multi-platform/) 훨씬 느리다. 그래서 배포할 이미지는 대개 서버와 같은 CPU를 쓰는 빌드 서버가 굽는다.
:::

연습이 끝났으면 띄운 것과 이름표와 폴더를 치운다. `-v`는 레지스트리가 받은 이미지를 담아 두던 자리까지 함께 지우게 한다. `farm-api:1.0`과 `farm-api:2.0`, 그리고 `farm-api` 폴더는 뒤에서 또 쓰니 남겨 둔다.

```bash
docker rm -f -v farm-start farm-server registry
docker rmi localhost:5001/farm-api:1.0 localhost:5001/farm-api:2.0 farm-api:start farm-api:test farm-api:slow farm-calendar:1.0
cd .. && rm -r farm-calendar farm-start farm-cache
```

::: tip 핵심 정리
- Dockerfile은 앱을 띄우기까지의 차례를 도커가 따라 하게 적은 것이다. `RUN`과 `COPY`는 구울 때 한 번, `CMD`는 띄울 때마다 일한다.
- 파일을 바꾸는 줄만 층을 만든다. `ENV`, `USER`, `EXPOSE`, `CMD`는 설정만 바꾼다.
- `docker stop`의 신호는 1번 프로세스에게만 간다. `CMD`는 대괄호로 적고, 시작 스크립트는 `exec`로 앱에 자리를 넘기며 끝낸다.
- 한 단계가 달라지면 그 아래는 모두 다시 한다. 드물게 바뀌는 라이브러리 목록을 위에, 자주 바뀌는 소스를 아래에 둔다.
- 필요한 파일만 골라 `COPY`하고, `.env`와 `.git`은 `.dockerignore`에 적어 둔다.
- 이미지의 이름이 곧 올릴 주소다. 올릴 때도 받을 때도 없는 층만 오간다.
:::

## 문제로 확인하기

::: quiz 확인
개발자가 `requirements.txt`에 라이브러리를 하나 더하고 `app.py`는 그대로 둔 채 `docker build -t farm-api:1.1 .`을 쳤다. Dockerfile은 1절의 것이고, 앞서 1.0을 구운 캐시가 남아 있다. `[1/5]`에서 `[5/5]`까지의 단계 가운데 이번에 새로 하는 것은 몇 개인가?

답: 3 | 3개 | 셋 | 세 개

`[3/5] COPY requirements.txt .`에서 파일의 내용이 달라졌다. 거기서부터 끝까지, 곧 3, 4, 5단계를 새로 한다. `app.py`는 바뀌지 않았지만 밑에 깔린 층이 달라졌으니 `[5/5] COPY app.py .`도 다시 쌓는다.

둘이라고 답했다면 바뀐 파일을 넣는 줄과 설치하는 줄만 센 것이다. 캐시는 파일마다가 아니라 단계의 차례대로 깨진다.
:::

::: quiz 확인
3절의 달력 이미지는 `ENTRYPOINT ["python", "-m", "calendar"]`와 `CMD ["2027", "3"]`으로 구웠다. 이 프로그램은 연도만 받으면 그해의 열두 달을 모두 찍는다. `docker run --rm farm-calendar:1.0 2028`을 치면 무엇이 나오는가?

1. 2028년 3월의 달력
2. 2028년 열두 달의 달력
3. 2027년 3월의 달력
4. `2028`이라는 명령이 없다는 오류

답: 2

적은 것이 `CMD`를 통째로 바꾸므로 실제로 도는 명령은 `python -m calendar 2028`이다. 달이 빠지고 연도만 남았으니 한 해가 모두 나온다.

2028년 3월이 나온다고 보기 쉽지만 `CMD`는 칸마다 채워 넣는 기본값이 아니다. 하나라도 적으면 `"3"`까지 함께 사라진다. 명령이 없다는 오류는 `ENTRYPOINT` 없이 `CMD`만 있는 이미지에서 나온다.
:::

::: quiz 확인
새벽마다 밭 통계를 내는 앱을 이렇게 구웠다. 앱에는 SIGTERM을 받으면 쓰던 파일을 닫는 코드가 있는데, 끌 때마다 파일이 깨져 있다.

```dockerfile
FROM python:3.14-slim
WORKDIR /app
COPY stats.py .
CMD python stats.py
```

```text
NAMES         STATUS
field-stats   Exited (137) 4 seconds ago
```

무엇을 고치는가?

1. `docker stop -t 60`으로 더 오래 기다리게 한다
2. `EXPOSE`를 더해 신호가 들어올 문을 연다
3. 앱에서 SIGTERM을 받는 코드를 뺀다
4. 마지막 줄을 `CMD ["python", "stats.py"]`로 적는다

답: 4

137은 끝내라는 신호로 끝나지 않아 SIGKILL로 강제로 끝났다는 뜻이다. `CMD`를 문장으로 적었고 바탕이 데비안 계열이라, 1번 자리에 `/bin/sh -c python stats.py`가 앉았다. 신호는 셸에게 갔고 앱의 코드는 불리지 않았다. 대괄호로 적으면 앱이 1번이 되어 신호를 직접 받는다.

기다리는 시간을 60초로 늘리면 60초 뒤에 똑같이 강제로 끝난다. 앱이 정리를 오래 하는 것이 아니라 정리를 시작도 못 했기 때문이다.
:::

## 다음 챕터

[작고 안전한 이미지](/study/kubernetes/06-small-safe-images)에서는 컴파일러가 필요한 라이브러리 하나 때문에 네 배 넘게 불어난 이미지를 다시 줄인다. root로 돌리지 않는 법과, 구울 때 쓴 비밀값이 이미지에 남지 않게 하는 법도 거기서 본다.
