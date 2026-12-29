---
title: "작고 안전한 이미지"
description: "컴파일러 때문에 448MB로 불어난 이미지를 여러 단계 빌드로 80MB까지 줄인다. 바탕 이미지를 고르는 기준, root로 돌리지 않는 법, 구울 때 쓴 비밀값이 남는 곳을 직접 확인한다."
date: 2026-12-24
tags: [도커, 여러 단계 빌드, 바탕 이미지, distroless, 빌드 비밀값]
prev: /study/kubernetes/05-dockerfile
next: /study/kubernetes/07-container-network
---

# 작고 안전한 이미지

## 면접 질문

::: details Q1. (기본) 여러 단계 빌드는 무엇이고 왜 쓰는가?
한 Dockerfile에 `FROM`을 둘 이상 두고, 앞 단계에서 만든 결과물만 마지막 단계로 옮기는 방법이다. 컴파일러처럼 만들 때만 필요한 도구가 최종 이미지에 남지 않는다. 그래서 받는 시간이 줄고, 취약점을 살펴야 할 패키지도 줄어든다. 마지막 단계에는 결과물이 도는 데 필요한 라이브러리를 따로 깔아 줘야 한다.
:::

::: details Q2. (기본) 컨테이너를 root로 돌리면 왜 안 되는가?
앱에 구멍이 있어 누가 들어오면 앱이 가진 권한을 그대로 갖기 때문이다. root라면 이미지 안의 파일을 고치고 도구를 깔 수 있고, 호스트의 폴더를 붙여 두었다면 그 안의 파일도 root로 다룬다. 컨테이너의 root는 따로 막지 않는 한 호스트의 0번 사용자와 같은 번호다. Dockerfile에 `USER 10001:10001`처럼 적어 두면 처음부터 권한이 없는 사용자로 돈다.
:::

::: details Q3. (기본) 앞의 `RUN`에서 깐 도구를 다음 `RUN`에서 지웠는데 이미지가 작아지지 않는다. 왜인가?
층은 쌓이기만 하고 고쳐지지 않기 때문이다. 다음 층에서 지우면 파일을 가린다는 표시만 더해지고, 앞 층의 파일은 그대로 남아 함께 옮겨진다. 줄이려면 한 `RUN` 안에서 깔고 쓰고 지우거나, 단계를 나눠 결과물만 옮긴다.
:::

::: details Q4. (심화) 알파인 이미지가 가장 작은데 왜 늘 알파인을 쓰지 않는가?
C 표준 라이브러리가 다르기 때문이다. 데비안과 우분투는 glibc를, 알파인은 musl을 쓴다. glibc에 맞춰 컴파일된 프로그램이나 라이브러리는 알파인에서 돌지 않을 수 있다. 미리 컴파일된 것이 musl용으로 나와 있지 않으면 구울 때마다 직접 컴파일해야 해서 빌드도 느려진다. 쓰는 라이브러리가 모두 알파인에서 문제없는지 확인했을 때 고르고, 아니면 데비안 계열의 slim에서 시작한다.
:::

::: details Q5. (심화) 빌드할 때만 쓰는 토큰은 어떻게 넘겨야 하는가?
빌드 비밀값 마운트(`RUN --mount=type=secret`)를 쓴다. 그 `RUN`이 도는 동안만 파일로 보이고 층에도 기록에도 남지 않는다. `ARG`로 넘기면 `docker history`에 값이 그대로 찍히고, 파일로 넣었다가 다음 줄에서 지우면 앞 층에 남는다. 이미 그렇게 구워 올린 이미지가 있다면 이미지를 지우는 것으로 끝내지 말고 토큰부터 새로 발급받는다.
:::

::: info 학습 목표
- 이미지가 커진 까닭을 `docker history`에서 찾고, 여러 단계 빌드로 줄일 수 있다.
- slim, alpine, distroless의 차이를 견주어 앱에 맞는 바탕 이미지를 고를 수 있다.
- 앱을 root가 아닌 사용자로 돌리고, 써야 하는 폴더에만 권한을 줄 수 있다.
- 구울 때 쓴 비밀값이 이미지 어디에 남는지 확인하고, 남지 않게 넘길 수 있다.
:::

개발자가 farm-api의 데이터베이스 드라이버를 바꿔 보고 싶어 한다. 지금 쓰는 pg8000은 파이썬으로만 짠 라이브러리인데, C로 짠 psycopg2가 더 빠를지 견주어 보려는 것이다. 소스까지 고치는 것은 나중 일이고, 우선 깔리는지만 보기로 했다. 폴더를 복사해 `requirements.txt`의 한 줄을 `psycopg2==2.9.13`으로 바꾸고 5장의 Dockerfile로 구웠더니 이렇게 멈췄다.

```text
Error: pg_config executable not found.
…
ERROR: failed to build: failed to solve: process "/bin/sh -c pip install --no-cache-dir -r requirements.txt" did not complete successfully: exit code: 1
```

psycopg2는 깔리는 자리에서 C 소스를 컴파일한다. 그러려면 C 컴파일러와 PostgreSQL의 개발용 파일이 있어야 하는데, 작은 파이썬 이미지에는 둘 다 없다. 미리 컴파일해 둔 `psycopg2-binary`도 있지만, 만든 이들이 [운영에는 소스에서 짓기를 권한다](https://www.psycopg.org/docs/install.html). 그래서 Dockerfile에서 `pip install` 앞에 한 줄을 넣었다.

```dockerfile
RUN apk add --no-cache build-base libpq-dev
```

`apk`는 알파인의 패키지 도구이고, `build-base`에 컴파일러가 들어 있다. 이번에는 `farm-api:psycopg`라는 이름으로 구워졌다. 그런데 이미지를 받아 본 소라가 고개를 갸웃했다.

## 1. 큰 이미지가 왜 문제인가

받는 데 유난히 오래 걸렸기 때문이다. 5장에서 구운 것과 나란히 놓고 크기를 보았다.

```bash
docker images farm-api
```

```text
IMAGE              ID             DISK USAGE   CONTENT SIZE   EXTRA
farm-api:1.0       5ba1e89cbe40       98.9MB         23.1MB
…
farm-api:psycopg   7be0b729cb44        448MB          114MB
```

라이브러리 하나를 바꿨을 뿐인데 네 배 넘게 불었다. `CONTENT SIZE`는 압축해서 주고받는 크기이고, `DISK USAGE`는 2장에서 본 대로 거기에 푼 것까지 더한 크기다. 무엇이 그렇게 큰지는 `docker history`가 말해 준다.

```text
CREATED BY                                      SIZE
…
RUN /bin/sh -c pip install --no-cache-dir -r…   14.2MB
COPY requirements.txt . # buildkit              12.3kB
RUN /bin/sh -c apk add --no-cache build-base…   260MB
…
```

이력에 나오는 것은 푼 크기다. 4장에서 더해 본 바탕 이미지의 58.8MB까지 합치면 333MB이고, 여기에 압축본 114MB를 더한 것이 위의 448MB다(반올림한 수라 끝자리는 조금 어긋난다). 불어난 것은 거의 다 컴파일러다. 앱을 짓는 동안에만 필요했고, 앱이 도는 동안에는 한 번도 쓰이지 않는다. 디스크가 넉넉하면 그냥 두어도 될 것 같지만, 두 군데에서 값을 치른다.

먼저 받는 시간이다. 초당 100메가비트로 받는 서버라면 23.1MB는 2초, 114MB는 9초쯤 걸린다. 받은 다음에는 푸는 시간도 든다. 평소에는 티가 나지 않다가, 아침 아홉 시에 접속이 몰려 새 서버를 급히 더할 때 그대로 기다리는 시간이 된다.

더 무거운 쪽은 안전이다. 이미지에 든 패키지는 하나하나가 언젠가 취약점이 발견될 수 있는 프로그램이다. 세어 보니 1.0은 알파인 패키지가 30개인데, 컴파일러를 넣은 쪽은 55개였다. 쓰지도 않는 패키지의 보안 소식까지 쫓아다녀야 한다. 게다가 앱의 구멍으로 누가 들어왔을 때 컴파일러와 패키지 도구가 있으면 그 자리에서 필요한 것을 만들어 쓸 수 있다. 이미지에 알려진 취약점이 있는지 살피는 법은 [47장](/study/kubernetes/47-supply-chain-secrets)에서 본다.

### 다 쓰고 지우면 안 될까

소라가 떠올린 첫 방법은 지우는 것이었다. `pip install` 다음 줄에서 컴파일러를 지우고, 도는 데 필요한 `libpq`만 남긴다.

```dockerfile
RUN apk del build-base libpq-dev && apk add --no-cache libpq
```

구워서 들어가 보면 컴파일러는 분명히 없다. 그런데 크기는 448MB에서 454MB로 오히려 늘었다. 4장에서 본 층의 성질 때문이다. 층은 한번 쌓이면 고쳐지지 않는다. 뒤의 층에서 지우면 앞 층의 파일을 가린다는 표시가 더해질 뿐, 260MB짜리 층은 이미지에 그대로 들어 있다.

한 `RUN` 안에서 깔고, 짓고, 지우면 층에 남지 않는다. 하지만 `requirements.txt`가 한 줄만 바뀌어도 컴파일러를 내려받는 일부터 다시 하게 되고, 지울 것을 하나라도 빠뜨리면 그만큼 남는다. 더 깔끔한 방법이 있다.

## 2. 짓는 방과 쓰는 방

가구를 만드는 공방과 손님이 앉는 방은 따로 둔다. 톱과 대패는 공방에 두고 완성된 의자만 옮긴다. 이미지도 이렇게 구울 수 있다. 한 Dockerfile에 `FROM`을 두 번 적으면 방이 둘 생기고, 이미지가 되는 것은 마지막 방뿐이다. 이것을 **여러 단계 빌드**(multi-stage build)라고 한다.

먼저 짓는 방이다. `FROM` 줄 끝의 `AS build`가 이 방의 이름이다.

```dockerfile
FROM python:3.14-alpine AS build
RUN apk add --no-cache build-base libpq-dev
COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt
```

새로 나온 것은 `--prefix=/install`이다. pip는 라이브러리를 파이썬이 깔린 여러 폴더에 흩어 놓는데, 이 옵션을 주면 `/install` 한곳에 모아 둔다. 나중에 옮기기 쉽게 상자에 담아 두는 셈이다. 같은 파일에 이어서 쓰는 방을 적는다.

```dockerfile
FROM python:3.14-alpine
RUN apk add --no-cache libpq
WORKDIR /app
COPY --from=build /install /usr/local
COPY app.py .
USER 10001:10001
EXPOSE 8080
CMD ["python", "app.py"]
```

두 번째 `FROM`에서 빈 방이 새로 시작된다. 앞 방에서 한 일은 아무것도 따라오지 않는다. `COPY --from=build`가 유일한 통로로, 내 폴더가 아니라 `build`라는 방에서 파일을 가져온다. 상자에 담아 둔 `/install`을 파이썬이 라이브러리를 찾는 `/usr/local`에 풀어 놓으면 끝이다.

![짓는 방에서 컴파일한 psycopg2만 쓰는 방으로 옮기고, 컴파일러는 이미지에 남지 않는 모습](/images/study-kubernetes/06-multi-stage-light.png)
![짓는 방에서 컴파일한 psycopg2만 쓰는 방으로 옮기고, 컴파일러는 이미지에 남지 않는 모습](/images/study-kubernetes/06-multi-stage-dark.png)

명령은 달라지지 않는다. `docker build`가 두 방을 모두 거쳐 마지막 방에 이름을 붙여 준다. 한 방에서 지은 것과 견주면 이렇게 줄었다.

| 잰 것 | 한 단계 | 두 단계 |
|---|---:|---:|
| 디스크에서 차지하는 크기 | 448MB | 80.2MB |
| 주고받는 크기 | 114MB | 19.2MB |
| 알파인 패키지 | 55개 | 31개 |
| 컴파일러(gcc) | 있음 | 없음 |

pg8000을 쓰던 1.0의 98.9MB보다도 작다. psycopg2가 딸려 오는 라이브러리 없이 혼자 깔리기 때문이다.

쓰는 방에 `libpq`를 따로 깐 것을 빠뜨리기 쉽다. psycopg2는 PostgreSQL의 통신 라이브러리인 libpq를 도는 동안에도 부른다. 짓는 방에는 개발용 파일과 함께 깔려 있었지만 옮겨 온 상자에는 들어 있지 않다. 이 줄을 빼고 구우면 빌드는 멀쩡히 끝나고, 앱이 드라이버를 부르는 순간에 알게 된다.

```text
ImportError: Error loading shared library libpq.so.5: No such file or directory (needed by …/psycopg2/_psycopg.cpython-314-aarch64-linux-musl.so)
```

그래서 단계를 나눈 다음에는 구워졌는지가 아니라 도는지를 확인한다. `docker run --rm 이미지 python -c 'import psycopg2'`처럼 옮겨 온 것을 한 번 불러 보면 된다.

파이썬은 쓰는 방에도 파이썬이 있어야 하지만, Go나 Rust처럼 실행 파일 하나로 끝나는 언어는 효과가 더 크다. 수백 MB짜리 개발 도구에서 짓고, 거의 빈 이미지에 파일 하나만 옮긴다. 화면을 만드는 자바스크립트 앱도 Node.js로 지은 다음 나온 파일만 nginx 이미지로 옮긴다.

## 3. 바탕 이미지 고르기

쓰는 방을 줄였으니 남은 크기는 대부분 바탕 이미지다. 같은 파이썬 3.14라도 어디에 얹었느냐에 따라 받는 크기가 스무 배 넘게 차이 난다.

![파이썬 바탕 이미지 넷의 받는 크기를 견준 막대그래프](/images/study-kubernetes/06-base-sizes-light.png)
![파이썬 바탕 이미지 넷의 받는 크기를 견준 막대그래프](/images/study-kubernetes/06-base-sizes-dark.png)

amd64용 이미지를 2026년 12월에 잰 값이다. 꼬리표가 없는 `python:3.14`는 데비안에 컴파일러와 개발용 파일까지 다 들어 있다. 무엇을 깔든 잘 되니 짓는 방으로는 편하지만, 쓰는 방으로는 너무 크다. 나머지 셋은 저마다 다른 것을 덜어 냈다.

| 바탕 이미지 | C 표준 라이브러리 | 셸과 패키지 도구 |
|---|---|---|
| `python:3.14-slim` | glibc | 있음 |
| `python:3.14-alpine` | musl | 있음 |
| distroless `python3-debian13` | glibc | 없음 |

`slim`은 데비안에서 자주 쓰지 않는 것을 뺀 것이다. 무엇을 고를지 모르겠으면 여기서 시작한다. `alpine`은 애초에 작게 만든 다른 리눅스에 얹은 것이고, distroless는 앱이 도는 데 필요한 것만 남기고 셸까지 뺀 것이다.

### 알파인에서 걸리는 것

가장 작은 알파인을 늘 쓰지 않는 까닭은 가운데 칸에 있다. C로 짠 프로그램은 파일을 열고 메모리를 얻는 일을 C 표준 라이브러리에 맡긴다. 데비안과 우분투를 비롯한 대부분의 리눅스는 glibc를 쓰고, 알파인은 musl을 쓴다. 하는 일은 같아도 둘은 서로 바꿔 끼울 수 없다.

짓는 방을 slim으로, 쓰는 방을 알파인으로 하면 어떻게 되는지 해 보았다. 컴파일을 건너뛰려고 이번에는 `psycopg2-binary`를 깔았다.

```dockerfile
FROM python:3.14-slim AS build
RUN pip install --no-cache-dir --prefix=/install psycopg2-binary==2.9.13

FROM python:3.14-alpine
COPY --from=build /install /usr/local
```

빌드는 끝났지만 불러 보면 없다고 한다.

```text
ModuleNotFoundError: No module named 'psycopg2._psycopg'
```

파일은 분명히 옮겨졌다. 이름이 `_psycopg.cpython-314-aarch64-linux-gnu.so`일 뿐이다. 끝의 `gnu`는 glibc용이라는 표시인데, 알파인의 파이썬은 `musl.so`로 끝나는 파일만 찾는다. 그러니 짓는 방과 쓰는 방은 같은 계열로 맞춘다. slim에서 지었으면 slim이나 데비안 바탕의 distroless에서 쓰고, 알파인에서 지었으면 알파인에서 쓴다.

한 계열로 맞춰도 알파인에는 다른 부담이 남는다. 파이썬 라이브러리는 미리 컴파일한 파일을 glibc용과 musl용으로 [따로 내놓는데](https://peps.python.org/pep-0656/), glibc용만 있는 것도 있다. 그런 것을 알파인에서 깔면 구울 때마다 소스에서 컴파일하느라 몇 분씩 걸린다. 파이썬 이미지의 [안내문](https://hub.docker.com/_/python)도 musl 때문에 문제가 생길 수 있다고 적어 두었다. farm-api가 알파인을 쓰는 것은 라이브러리가 모두 파이썬으로만 짜여 있어 이런 걱정이 없고, 연습하면서 받기에 가볍기 때문이다.

### 셸이 없는 이미지

distroless는 구글이 내놓는 이미지로, 셸도 패키지 도구도 없다. 들어가 보려 하면 이렇게 나온다.

```bash
docker run --rm --entrypoint sh gcr.io/distroless/static-debian13:nonroot
```

```text
docker: Error response from daemon: … exec: "sh": executable file not found in $PATH
```

앱의 구멍으로 들어온 사람도 똑같이 셸을 찾지 못하니 할 수 있는 일이 크게 줄어든다. 그래도 앱과 라이브러리에 있는 취약점까지 없어지지는 않는다. 공격할 거리가 줄어들 뿐이다. 대신 우리도 불편해진다. 문제가 생겨 `docker exec … sh`로 들어가 볼 수가 없다. 셸이 든 [`debug` 태그](https://github.com/GoogleContainerTools/distroless#debug-images)로 바꿔 띄우거나, 쿠버네티스라면 도구가 든 컨테이너를 잠깐 곁에 붙여 본다([57장](/study/kubernetes/57-troubleshooting)).

세 이미지 가운데 하나를 고르는 순서는 이렇게 잡는다. 실행 파일 하나로 끝나는 앱이면 distroless의 `static-debian13`처럼 거의 빈 이미지를 쓴다. 파이썬이나 Node.js처럼 실행 환경이 있어야 하는 앱이면 slim에서 시작하고, 라이브러리가 모두 알파인에서 도는 것을 확인했을 때 alpine으로 줄인다. 운영하면서 셸 없이도 문제를 찾을 준비가 되면 distroless로 옮긴다.

::: warning 바탕 이미지에도 끝나는 날이 있다
인터넷의 예제에는 `node:20`이나 `gcr.io/distroless/static-debian12`가 아직 많다. 받아지기는 하지만 [Node.js 20](https://nodejs.org/en/about/previous-releases)은 2026년 4월에 지원이 끝났고, distroless는 이제 데비안 13을 바탕으로 한 것만 새로 굽는다. 지원이 끝난 이미지에는 새로 발견된 구멍을 막은 판이 나오지 않는다. 예제를 옮겨 올 때는 태그가 아직 지원되는 판인지부터 본다.
:::

## 4. root로 돌리지 않기

크기 다음은 권한이다. Dockerfile에 `USER`를 적지 않으면 앱은 누구로 돌까. 파이썬 이미지와 farm-api에게 같은 것을 물어보았다.

```bash
docker run --rm python:3.14-slim id
docker run --rm farm-api:1.0 id
```

```text
uid=0(root) gid=0(root) groups=0(root)

uid=10001 gid=0(root) groups=0(root)
```

적지 않으면 root다. 널리 쓰는 공식 이미지도 대부분 이 칸이 비어 있어서, 바탕 이미지가 챙겨 주리라 기대할 수 없다. 3장에서 본 대로 이 0번은 호스트의 root와 같은 번호다. 권한 일부가 막혀 있기는 하지만, 앱에 구멍이 있어 누가 들어오면 앱이 할 수 있는 일을 그대로 할 수 있다. root라면 앱의 소스를 바꿔 놓고 도구를 새로 깔 수 있다. 호스트의 폴더를 붙여 두었다면 그 안의 파일도 root로 고친다.

farm-api는 `USER 10001`로 돌기 때문에 같은 일을 하려 해도 막힌다.

```bash
docker run --rm farm-api:1.0 sh -c 'echo x > /app/memo.txt'
```

```text
sh: line 0: can't create /app/memo.txt: Permission denied
```

`WORKDIR`이 만든 `/app` 폴더도, `COPY`로 넣은 파일도 root의 것이다. 그래서 10001번은 이 폴더에 새 파일을 만들 수도, 있는 파일을 고칠 수도 없다. 앱은 소스를 읽기만 하면 되니 이대로가 좋다.

그런데 위의 출력에서 그룹은 여전히 `0(root)`이다. `USER 10001`은 사용자만 바꾼다. 그룹까지 바꾸려면 2절의 Dockerfile처럼 `USER 10001:10001`로 적는다(쿠버네티스는 이미지에 적은 그룹을 쓰지 않는다. 파드에 따로 적는 법은 [45장](/study/kubernetes/45-pod-security)에 있다). 그 번호의 사용자를 미리 만들어 둘 필요는 없다.

### 써야 하는 폴더만 열어 주기

앱이 파일을 적어야 할 때도 있다. 그럴 때 `USER`를 지우는 대신 적을 폴더 하나만 그 사용자에게 준다. `USER` 줄 앞에 이렇게 넣는다.

```dockerfile
RUN mkdir /app/data && chown 10001:10001 /app/data
USER 10001:10001
```

`/app/data`에는 적을 수 있고 `app.py`는 여전히 고칠 수 없다. 여기에 적은 것도 컨테이너를 지우면 사라지므로, 남겨야 할 파일이라면 [8장](/study/kubernetes/08-volumes)의 볼륨을 이 자리에 붙인다.

두 줄의 순서에는 까닭이 있다. `USER`는 그 아래에 있는 `RUN`에도 적용된다. `USER`를 먼저 적고 패키지를 깔려 하면 `ERROR: Unable to open log: Permission denied`로 멈춘다. 그래서 root가 필요한 일을 모두 마친 다음, 끝에서 사용자를 바꾼다.

root가 아니면 80번 같은 낮은 포트를 열지 못한다고 배운 사람도 있을 것이다. 리눅스의 기본은 그렇지만 도커는 컨테이너 안에서 이 제한을 풀어 둔다. farm-api를 `-e PORT=80`으로 띄워 보니 10001번 사용자로도 잘 열렸다.

### 이름이 아니라 번호로

`USER farmer`처럼 이름을 적어도 도커에서는 잘 돈다. 탈은 쿠버네티스에서 난다. 45장에서 쓸 `runAsNonRoot`는 root로 도는 컨테이너를 띄우지 않게 하는 설정인데, 이름만 보고는 그 사용자가 0번인지 아닌지 가릴 수 없다. 이미지에 이름이 적혀 있으면 이렇게 거절한다.

```text
container has runAsNonRoot and image has non-numeric user (farmer), cannot verify user is non-root
```

번호로 적으면 이런 일이 없다. 번호는 무엇이든 좋지만, 호스트의 진짜 사용자와 겹치지 않게 10000보다 큰 수를 많이 쓴다.

## 5. 비밀값은 층에 남는다

마지막은 이미지에 남으면 안 되는 것이다. 새싹농장이 직접 만든 파이썬 라이브러리를 회사의 저장소에 올려 두었다고 하자. `pip install`로 받으려면 저장소의 토큰이 있어야 한다. 구울 때만 쓰는 값이니 5장에서 배운 `ARG`가 떠오른다. 진짜 저장소 대신, 토큰이 들어왔는지만 보는 명령으로 흉내를 내 본다. 새 폴더를 하나 만들어 Dockerfile을 적는다.

```dockerfile
FROM python:3.14-alpine
ARG PIP_TOKEN
RUN test -n "$PIP_TOKEN"
```

```bash
docker build --build-arg PIP_TOKEN=tok-1234 -t token:arg .
docker run --rm token:arg env
docker history --no-trunc --format '{{.CreatedBy}}' token:arg
```

`env`의 출력에는 `PIP_TOKEN`이 없다. 여기까지만 보면 안심하게 된다. 그런데 `docker history`의 첫 두 줄은 이렇다.

```text
RUN |1 PIP_TOKEN=tok-1234 /bin/sh -c test -n "$PIP_TOKEN" # buildkit
ARG PIP_TOKEN=tok-1234
```

어떤 값으로 구웠는지가 이미지의 기록에 그대로 적혔다. 이미지를 받은 사람은 누구나 이 명령을 칠 수 있다. `ENV`로 넣으면 더 나쁘다. 기록에도 남고, 띄운 컨테이너의 환경 변수로도 보인다. 도커도 이런 Dockerfile을 구우면 `SecretsUsedInArgOrEnv`라는 [경고](https://docs.docker.com/reference/build-checks/secrets-used-in-arg-or-env/)를 띄운다.

파일로 넣었다가 지우는 것은 어떨까. 같은 폴더에서 `echo tok-1234 > token.txt`로 토큰을 적어 두고, Dockerfile에는 토큰을 넣고, 쓰고, 지우는 차례로 줄을 바꿔 적는다.

```dockerfile
FROM python:3.14-alpine
COPY token.txt /tmp/
RUN test -s /tmp/token.txt
RUN rm /tmp/token.txt
```

이것을 `docker build -t token:rm .`으로 구워 들어가 보면 파일은 없다. 그러나 1절에서 보았듯 지운 파일은 앞의 층에 남는다. `docker save`로 이미지를 파일로 꺼내 층을 하나씩 뒤져 보면 바로 나온다.

```bash
mkdir layers && docker save token:rm | tar -x -C layers
for f in layers/blobs/sha256/*; do tar -xzOf "$f" tmp/token.txt 2>/dev/null; done
```

```text
tok-1234
```

![토큰을 넣은 층 위에 지운 층을 쌓아도, 컨테이너에서만 안 보일 뿐 이미지에서 꺼내면 읽히는 모습](/images/study-kubernetes/06-secret-layer-light.png)
![토큰을 넣은 층 위에 지운 층을 쌓아도, 컨테이너에서만 안 보일 뿐 이미지에서 꺼내면 읽히는 모습](/images/study-kubernetes/06-secret-layer-dark.png)

컨테이너는 층을 위에서 내려다보기 때문에 가려진 파일을 보지 못한다. 이미지를 손에 넣은 사람은 가운데 층만 따로 꺼내 볼 수 있다.

### 그 줄에서만 보이게

이럴 때 쓰라고 있는 것이 **빌드 비밀값 마운트**(build secret mount)다. `RUN` 하나가 도는 동안만 토큰을 파일로 보여 주고, 끝나면 거둬 간다. Dockerfile을 한 번 더 바꿔 적는다.

```dockerfile
FROM python:3.14-alpine
RUN --mount=type=secret,id=pip_token \
    test -s /run/secrets/pip_token
```

```bash
docker build --secret id=pip_token,src=token.txt -t token:mount .
```

`--secret`에서 내 컴퓨터의 `token.txt`에 `pip_token`이라는 이름을 붙여 넘기고, `RUN`은 그 이름으로 받는다. 받은 값은 `/run/secrets/` 아래에 파일로 나타난다. 다 구운 이미지의 기록에는 명령만 남았고, 층을 모두 풀어 찾아봐도 `tok-1234`는 나오지 않았다. 띄운 컨테이너에는 `/run/secrets` 폴더도 없다.

마운트가 지켜 주는 것은 파일이 보이는 동안까지다. 그 `RUN` 안에서 토큰을 읽어 설정 파일에 적어 두면, 그 파일은 여느 파일처럼 층에 남는다. 토큰은 읽는 자리에서 쓰고 끝낸다.

이미 토큰이 든 이미지를 레지스트리에 올렸다면 이미지를 지우는 것만으로는 모자란다. 누가 벌써 받아 갔는지 알 수 없으니 토큰을 버리고 새로 발급받는 일이 먼저다.

지금까지의 이야기는 구울 때 쓰는 비밀값이다. 데이터베이스 비밀번호처럼 앱이 도는 동안 쓰는 값은 아예 이미지에 넣지 않고 띄울 때 준다. 컴포즈로 주는 법은 [9장](/study/kubernetes/09-compose)에, 쿠버네티스에서 주는 법은 [21장](/study/kubernetes/21-configmap-secret)에 있다.

이 장에서 구운 이미지는 모두 지워도 된다. 다음 장부터는 5장의 `farm-api:1.0`과 `farm-api:2.0`만 쓴다. Spring Boot처럼 JVM에서 도는 앱은 층을 나누는 법도 메모리를 정하는 법도 따로 챙길 것이 있어 [부록](/study/kubernetes/appendix-spring-boot)에 모아 두었다.

::: tip 핵심 정리
- 이미지에 든 것은 모두 받아야 하고 돌봐야 한다. 다음 줄에서 지워도 앞의 층에 남아 작아지지 않는다.
- 여러 단계 빌드는 짓는 방에서 결과물만 옮긴다. 도는 데 필요한 라이브러리는 쓰는 방에 따로 깔고, 불러 보아 확인한다.
- 바탕 이미지는 slim에서 시작한다. 알파인은 musl을 쓰므로 짓는 방과 쓰는 방을 같은 계열로 맞춘다.
- `USER 10001:10001`처럼 번호로 적어 root가 아닌 사용자로 돌리고, 써야 하는 폴더만 열어 준다.
- `ARG`로 넣은 값은 기록에, `COPY`했다가 지운 파일은 층에 남는다. 구울 때 쓰는 비밀값은 `RUN --mount=type=secret`으로 넘긴다.
:::

## 문제로 확인하기

::: quiz 확인
80MB짜리 바탕 이미지에 이렇게 세 줄을 더해 구웠다. `docker history`에서 새로 쌓인 줄만 옮긴 것이다(크기는 예시 값이다).

```text
CREATED BY                              SIZE
RUN /bin/sh -c rm /data/fields.zip      0B
RUN /bin/sh -c unzip /data/fields.zip   300MB
COPY fields.zip /data/                  120MB
```

압축을 푼 다음 원본을 지운 이 이미지의 층은 디스크에서 모두 몇 MB쯤 차지하는가? (압축한 사본은 세지 않는다.)

답: 500 | 500MB | 500메가바이트

80MB에 120MB와 300MB를 더한 500MB다. `rm`은 앞 층의 `fields.zip`을 가리기만 하므로 120MB는 줄지 않는다.

380이라고 답했다면 지운 만큼 빠진다고 본 것이다. 원본을 남기지 않으려면 짓는 방에서 압축을 풀고 풀린 파일만 `COPY --from`으로 옮긴다.
:::

::: quiz 확인
root로 돌리지 않으려고 Dockerfile에 한 줄을 더했더니 빌드가 멈췄다.

```dockerfile
FROM python:3.14-alpine
USER 10001:10001
WORKDIR /app
RUN apk add --no-cache libpq
COPY app.py .
CMD ["python", "app.py"]
```

```text
ERROR: Unable to open log: Permission denied
ERROR: failed to build: failed to solve: process "/bin/sh -c apk add --no-cache libpq" did not complete successfully: exit code: 99
```

어떻게 고치는가?

1. `USER` 줄을 `RUN` 아래로 내린다
2. `USER`를 지우고 root로 돌린다
3. `USER farmer`처럼 이름으로 바꾼다
4. `docker build --no-cache`로 다시 굽는다

답: 1

`USER`는 그 아래의 `RUN`에도 적용된다. 패키지를 까는 일은 root가 필요한데 벌써 10001번으로 바뀌어 있었다. root가 할 일을 마친 다음, `CMD` 앞에서 사용자를 바꾸면 구울 때는 root, 띄울 때는 10001번이 된다.

지우면 빌드는 되지만 앱이 root로 돈다. 이름으로 바꿔도 권한이 없는 것은 같고, 쿠버네티스의 `runAsNonRoot`에서 또 걸린다.
:::

::: quiz 확인
빌드 비밀값 마운트를 썼는데도 이미지를 검사하니 토큰이 나왔다. 까닭은 무엇인가?

```dockerfile
FROM python:3.14-alpine
RUN --mount=type=secret,id=pip_token \
    echo "index-url = https://__token__:$(cat /run/secrets/pip_token)@pypi.saessak.example/simple" > /etc/pip.conf
RUN pip install --no-cache-dir farm-lib
```

1. `--secret`으로 넘긴 파일은 언제나 층에 남는다
2. `RUN`을 둘로 나눠 마운트가 두 번 일어났다
3. 토큰을 읽어 `/etc/pip.conf`에 적었고, 그 파일이 층에 남았다
4. `docker history`가 `/run/secrets`의 내용을 기록했다

답: 3

마운트된 `/run/secrets/pip_token`은 그 `RUN`이 끝나면 사라진다. 하지만 거기서 읽은 값을 적어 넣은 `/etc/pip.conf`는 이미지 안의 보통 파일이라 층에 그대로 남는다. 이미지를 띄워 그 파일을 열면 토큰이 보인다.

기록에는 `$(cat /run/secrets/pip_token)`이라는 명령이 글자 그대로 적힐 뿐 값은 적히지 않는다. 설정 파일을 만드는 일과 `pip install`을 마운트를 붙인 한 `RUN`에서 하고, 토큰은 그 명령의 환경 변수로만 넘겨 파일로 적지 않으면 된다.
:::

## 다음 챕터

[컨테이너 네트워크](/study/kubernetes/07-container-network)에서는 이렇게 구운 컨테이너들이 서로를 찾고, 밖의 손님을 받는 길을 따라간다. `-p` 한 줄이 어디에 문을 여는지도 거기서 본다.
