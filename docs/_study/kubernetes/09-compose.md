---
title: "도커 컴포즈로 한꺼번에 띄우기"
description: "화면과 API와 데이터베이스를 파일 하나에 적어 한 번에 띄운다. 데이터베이스가 준비되기 전에 온 기록이 사라지는 것을 재 보고, 기다리게 고치고, 비밀번호를 파일 밖으로 빼낸다."
date: 2026-12-24
tags: [도커, 도커 컴포즈, healthcheck, 비밀값, nginx]
prev: /study/kubernetes/08-volumes
next: /study/kubernetes/10-container-runtime
---

# 도커 컴포즈로 한꺼번에 띄우기

## 면접 질문

::: details Q1. (기본) 도커 컴포즈는 무엇이고, `docker run`을 여러 번 치는 것과 무엇이 다른가?
함께 도는 컨테이너들의 이미지, 환경 변수, 포트, 볼륨을 파일 하나에 적어 두고 한 명령으로 띄우고 치우는 도구다. `docker run`은 옵션이 사람의 기억이나 셸 기록에 남지만, 컴포즈는 파일에 남아 누가 쳐도 같은 것이 뜬다. 파일을 고치고 `docker compose up -d`를 다시 치면 달라진 컨테이너만 새로 만든다. 네트워크도 저절로 만들어 묶어 준다.
:::

::: details Q2. (기본) 컴포즈로 띄운 컨테이너끼리는 서로를 어떻게 부르는가?
`services` 아래에 적은 이름으로 부른다. 컴포즈는 프로젝트마다 네트워크를 하나 만들어 컨테이너를 모두 거기에 넣고, 도커의 DNS가 그 이름을 지금의 주소로 풀어 준다. 포트는 컨테이너 안의 번호를 쓴다. `ports`는 서버 밖에서 들어오는 문을 여는 것이라, 안에서만 부르는 데이터베이스에는 적지 않는다.
:::

::: details Q3. (기본) `docker compose down`을 치면 데이터베이스에 넣은 것은 어떻게 되는가?
이름 붙인 볼륨에 두었다면 남는다. `down`은 컨테이너와 네트워크만 지우므로, 다시 `up`을 치면 같은 볼륨이 붙어 데이터가 이어진다. `-v`를 붙이면 볼륨까지 지워져 되살릴 수 없다.
:::

::: details Q4. (심화) `depends_on`에 데이터베이스를 적었는데도 앱이 처음에 연결 오류를 낸다. 왜 그런가?
이름만 적은 `depends_on`은 띄우는 순서만 지키기 때문이다. 데이터베이스 컨테이너가 시작되면 곧바로 앱을 띄우는데, 그때 데이터베이스는 아직 첫 준비를 하고 있다. 데이터베이스에 `healthcheck`를 달고 `condition: service_healthy`를 적으면 확인이 통과한 뒤에 앱을 띄운다. 다만 이것은 띄울 때의 이야기다. 도는 중에 데이터베이스가 다시 시작될 수도 있으니 앱에도 다시 연결하는 코드가 있어야 한다.
:::

::: details Q5. (심화) 비밀번호를 환경 변수로 넘기면 무엇이 문제이고, 컴포즈에서는 어떻게 넘기는가?
환경 변수는 컨테이너의 설정에 적히므로 `docker inspect`를 칠 수 있는 사람에게 그대로 보인다. 앱이 띄운 다른 프로그램에도 물려지고, 오류 보고에 환경 변수를 통째로 싣는 도구를 만나면 바깥으로 나간다. 컴포즈의 `secrets`를 쓰면 값이 `/run/secrets/` 아래에 파일로 들어가고 설정에는 경로만 남는다. 어느 쪽이든 값이 든 파일은 Git에 올리지 않는다.
:::

::: info 학습 목표
- `docker run` 명령 여러 줄을 컴포즈 파일 하나로 옮길 수 있다.
- 컴포즈가 이름을 붙이고 저절로 만드는 것(네트워크, 볼륨, 컨테이너)을 찾아볼 수 있다.
- 앱이 데이터베이스보다 먼저 떠서 생기는 오류를 진단하고, 준비될 때까지 기다리게 고칠 수 있다.
- 곳마다 다른 값은 `.env`로, 비밀번호는 `secrets`로 나눠 넘길 수 있다.
- 컴포즈가 해 주지 않는 일을 들어, 서버가 여러 대일 때 모자란 까닭을 설명할 수 있다.
:::

::: tip 시작하기 전에
[5장](/study/kubernetes/05-dockerfile)에서 구운 `farm-api:1.0`과 `farm-api:2.0`을 쓴다. 앞 장에서 띄운 컨테이너가 남아 있으면 `docker rm -f farm-api farm-db`로 먼저 치운다.
:::

farm-api가 돌고 farm-db에는 작업 기록이 쌓인다. 이제 농장주가 볼 화면만 있으면 되는데, 개발자의 노트북에서 막혔다. 소라가 메신저로 보내 준 명령을 위에서부터 붙여 넣었더니 API가 데이터베이스를 찾지 못한다. 네트워크를 만드는 첫 줄이 화면 위로 밀려 올라가 보이지 않았던 것이다. 고쳐서 다시 치자 이번에는 볼륨을 붙이는 옵션이 빠졌다. 컨테이너가 셋으로 늘자 명령을 외워서 띄우는 일이 벅차졌다.

## 1. 명령 여섯 개가 파일 하나로

먼저 셋째 컨테이너부터 만들자. 화면을 맡을 farm-web은 2장에서 시험해 본 nginx다. 할 일은 둘이다. 화면 파일을 내주고, `/api/`로 시작하는 요청은 farm-api에게 넘긴다. 농장주의 브라우저는 farm-web 하나만 알면 되고, farm-api는 밖으로 문을 열지 않아도 된다.

작업할 폴더 `saessak`을 만들고 그 안에 `farm-web` 폴더를 둔다. 여기에 파일 셋이 들어간다. 첫째는 nginx의 설정이다.

```nginx
# farm-web/default.conf
server {
  listen 80;

  location / {
    root /usr/share/nginx/html;
  }
  location /api/ {
    proxy_pass http://farm-api:8080/;
  }
}
```

`location /`은 화면 파일이 든 폴더를 가리킨다. `location /api/`는 요청을 `farm-api`의 8080번으로 넘기는데, 주소 끝에 `/`를 붙였으므로 앞의 `/api`를 떼고 보낸다. 브라우저가 `/api/fields`를 부르면 farm-api는 `/fields`를 받는다. 이름만 적어도 되는 것은 7장에서 본 도커의 DNS 덕분이다.

둘째는 화면이고, 셋째는 이 둘을 담아 이미지를 굽는 Dockerfile이다. 화면은 지금은 제목 한 줄이면 된다.

```html
<!-- farm-web/index.html -->
<!doctype html>
<meta charset="utf-8">
<title>새싹농장</title>
<h1>새싹농장</h1>
```

```dockerfile
# farm-web/Dockerfile
FROM nginx:1.29-alpine
COPY default.conf /etc/nginx/conf.d/default.conf
COPY index.html /usr/share/nginx/html/
```

이 스터디는 끝까지 `nginx:1.29-alpine`을 쓴다. 지금 nginx의 안정판은 1.30이니 새로 만드는 앱이라면 그쪽을 고른다.

이제 셋을 띄우는 데 필요한 것을 7장과 8장에서 배운 대로 모두 적으면 이만큼이다. 치지 말고 읽기만 한다. 곧 파일 하나가 이 명령 여섯 개를 대신한다.

```bash
docker network create farm
docker volume create farm-db
docker build -t farm-web:1.0 ./farm-web
docker run -d --name farm-db --network farm -v farm-db:/var/lib/postgresql \
  -e POSTGRES_USER=farm -e POSTGRES_PASSWORD=sprout postgres:18
docker run -d --name farm-api --network farm \
  -e DB_HOST=farm-db -e DB_PASSWORD=sprout farm-api:1.0
docker run -d --name farm-web --network farm -p 127.0.0.1:8080:80 farm-web:1.0
```

한 줄만 빠지거나 차례가 바뀌어도 어긋난다. 비밀번호는 두 곳에 똑같이 적어야 한다. 무엇보다 이 명령들이 어디에도 남아 있지 않다. 지금 서버에 떠 있는 것이 어떤 옵션으로 뜬 것인지 알려면 셸의 기록을 뒤져야 한다.

**도커 컴포즈**(Docker Compose)는 이 명령들을 파일로 옮겨 놓고 한 번에 띄우는 도구다. 파일이 있으니 Git에 넣어 누가 무엇을 바꿨는지 볼 수 있고, 개발자의 노트북에서도 같은 것이 뜬다. `docker compose version`을 쳐서 판 번호가 나오면 이미 깔린 것이다. 지금 판은 5.8이다. 인터넷의 글에 자주 나오는 컴포즈 v2와는 [번호만 다를 뿐](https://docs.docker.com/compose/intro/history/) 쓰는 법이 같다.

## 2. 파일을 한 덩어리씩

`saessak` 폴더에 `compose.yaml`을 만들고 데이터베이스부터 옮긴다.

```yaml
# compose.yaml
name: saessak

services:
  farm-db:
    image: postgres:18
    environment:
      POSTGRES_USER: farm
      POSTGRES_PASSWORD: sprout
    volumes:
      - farm-db:/var/lib/postgresql
```

`services` 아래에 띄울 것을 하나씩 적는다. 쿠버네티스에도 서비스라는 말이 나오는데 뜻이 전혀 다르니, 여기서는 컨테이너 하나를 어떻게 띄울지 적은 묶음이라고만 보면 된다. 안의 칸은 `docker run`의 옵션과 짝이 맞는다. `environment`가 `-e`이고 `volumes`가 `-v`다. 맨 위의 `name`은 이 파일이 띄우는 것 전체를 부르는 이름으로, 컴포즈는 이것을 프로젝트라고 한다.

이어서 farm-api와 farm-web을 적는다.

```yaml
  farm-api:
    image: farm-api:1.0
    environment:
      DB_HOST: farm-db              # 위에 적은 이름으로 부른다
      DB_PASSWORD: sprout
    depends_on:
      - farm-db

  farm-web:
    build: ./farm-web               # 이 폴더의 Dockerfile로 굽고
    image: farm-web:1.0             # 이 이름을 붙인다
    ports:
      - "127.0.0.1:8080:80"
    depends_on:
      - farm-api

volumes:
  farm-db:
```

`ports`가 `-p`다. 밖으로 문을 여는 것은 farm-web 하나뿐이다. `depends_on`은 옵션에 없던 칸인데, 앞에 적은 것이 뜬 다음에 띄우라는 순서다. farm-web에는 특히 필요하다. nginx는 켜질 때 설정에 적힌 이름을 모두 찾아보고, `farm-api`라는 이름이 없으면 켜지지 않는다.

맨 아래의 `volumes`에는 쓸 볼륨의 이름을 적는다. 이름 뒤가 비어 있는 것은 기본 설정으로 만들라는 뜻이다. 여섯 명령 가운데 `docker network create`의 짝은 어디에도 없다. 컴포즈가 프로젝트마다 네트워크를 하나 만들어 모두 넣어 주기 때문이다.

![compose.yaml 하나가 네트워크와 볼륨과 컨테이너 셋을 만들고, 브라우저의 요청이 farm-web에서 farm-api와 farm-db로 이어지는 모습](/images/study-kubernetes/09-one-file-light.png)
![compose.yaml 하나가 네트워크와 볼륨과 컨테이너 셋을 만들고, 브라우저의 요청이 farm-web에서 farm-api와 farm-db로 이어지는 모습](/images/study-kubernetes/09-one-file-dark.png)

네트워크와 볼륨의 이름이 `saessak`으로 시작한다. 컴포즈가 프로젝트의 이름을 앞에 붙여서 만들기 때문에, 한 서버에서 여러 프로젝트를 돌려도 이름이 부딪히지 않는다. 컨테이너의 진짜 이름도 `saessak-farm-db-1`처럼 붙는다. 끝의 1은 같은 것을 여럿 띄울 때 매기는 번호다. 그래도 서로 부를 때는 `farm-db`면 된다. 컴포즈가 `services`에 적은 이름을 도커의 DNS에 함께 올려 두기 때문이다. 볼륨도 `saessak_farm-db`라는 새것이라 8장에서 쓰던 `farm-db` 볼륨과는 다르다.

### 띄우고, 보고, 치우기

폴더 안에서 한 줄을 친다. `-d`는 `docker run`에서처럼 뒤에서 돌리라는 뜻이다.

```bash
docker compose up -d
docker compose ps
```

```text
…
 Network saessak_default  Created
 Volume saessak_farm-db  Created
 Container saessak-farm-db-1  Started
 Container saessak-farm-api-1  Started
 Container saessak-farm-web-1  Started

NAME                 IMAGE          …   SERVICE    STATUS         PORTS
saessak-farm-api-1   farm-api:1.0   …   farm-api   Up 2 seconds   8080/tcp
saessak-farm-db-1    postgres:18    …   farm-db    Up 3 seconds   5432/tcp
saessak-farm-web-1   farm-web:1.0   …   farm-web   Up 2 seconds   127.0.0.1:8080->80/tcp
```

처음에는 farm-web을 굽는 출력이 앞에 길게 지나가는데 덜어 냈다. 네트워크와 볼륨을 만들고, `depends_on`에 적은 차례대로 데이터베이스, API, 화면을 띄웠다. `PORTS`를 보면 서버로 문이 열린 것은 farm-web뿐이다. 그 문으로 화면과 API를 차례로 불러 본다.

```bash
curl localhost:8080
curl localhost:8080/api/
curl -G localhost:8080/api/worklogs --data-urlencode "add=앞들 논 물 대기"
```

```text
<!doctype html>
…
<h1>새싹농장</h1>

{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "99d75d54327a"}

[{"id": 1, "body": "앞들 논 물 대기"}]
```

브라우저가 부른 곳은 하나인데 첫째는 nginx가, 나머지는 farm-api가 답했다. 셋째 요청은 farm-db까지 다녀왔다.

앞에서 배운 명령은 모두 `docker compose`로도 칠 수 있다. 긴 컨테이너 이름 대신 파일에 적은 이름을 쓰면 된다. `docker compose logs -f farm-api`는 로그를 따라가고, `docker compose exec farm-db psql -U farm`은 데이터베이스 안으로 들어간다. 파일을 고쳤을 때도 새로 배울 것이 없다. `docker compose up -d`를 다시 치면 컴포즈가 떠 있는 것과 파일을 견주어, 달라진 컨테이너만 지우고 새로 만든다.

치울 때는 `down`이다.

```bash
docker compose down
docker volume ls
```

```text
…
 Container saessak-farm-db-1  Removed
 Network saessak_default  Removed

DRIVER    VOLUME NAME
…
local     saessak_farm-db
```

컨테이너와 네트워크는 지웠지만 볼륨은 남겼다. 다시 `up -d`를 치면 앞의 기록이 그대로 나온다. 데이터까지 버리려면 `docker compose down -v`를 친다.

::: warning `down -v`는 연습할 때만
`-v`는 파일의 `volumes`에 적은 볼륨을 묻지 않고 지운다. 이 장에서는 처음 상태로 돌아가려고 여러 번 치지만, 작업 기록이 든 서버에서 버릇처럼 치면 8장의 첫 장면이 되풀이된다.
:::

## 3. 준비될 때까지 기다리기

파일 하나로 줄이고 나니 띄우고 치우는 일이 가벼워졌다. 그런데 개발자가 이상한 것을 찾았다. 새로 띄우자마자 기록을 보내면 앞의 몇 건이 사라진다. 처음 상태에서 띄우고, 곧바로 다섯 건을 보내 재 본다.

```bash
docker compose down -v
docker compose up -d
for i in 1 2 3 4 5; do
  curl -s -o /dev/null -w "$i: %{http_code}\n" "localhost:8080/api/worklogs?add=log-$i"
  sleep 0.3
done
curl localhost:8080/api/worklogs
```

```text
…
1: 000
2: 502
3: 200
4: 200
5: 200
[{"id": 3, "body": "log-5"}, {"id": 2, "body": "log-4"}, {"id": 1, "body": "log-3"}]
```

`curl`에 붙인 옵션은 답의 내용 대신 상태 코드만 찍으라는 것이다. 다섯 건을 보냈는데 셋만 남았다. `000`은 상태 코드를 받지 못했다는 표시로, 첫째는 farm-web이 아직 문을 열지 않아 연결조차 되지 않았다. 둘째는 farm-web까지는 닿았지만 `502`가 돌아왔다. 뒤쪽이 제대로 답하지 못했다는 뜻이니 farm-api의 로그를 본다. 몇 건이 사라지는지는 컴퓨터마다, 칠 때마다 조금씩 다르다.

```bash
docker compose logs farm-api | grep Error
```

```text
farm-api-1  | ConnectionRefusedError: [Errno 111] Connection refused
farm-api-1  | pg8000.exceptions.InterfaceError: Can't create a connection to host farm-db and port 5432 …
```

farm-api가 farm-db의 5432번을 두드렸는데 아무도 듣고 있지 않았다. `depends_on`에 farm-db를 적어 두었는데도 그렇다. 이 칸이 지키는 것은 띄우는 순서뿐이다. 컨테이너가 시작된 것을 보면 할 일을 다 했다고 여기고 다음 것을 띄운다. 그때 PostgreSQL은 빈 볼륨에 데이터베이스를 만드느라 아직 접속을 받지 못한다. 떠 있는 것과 준비된 것은 다르다.

### 준비됐는지 물어보게 하기

그러면 무엇을 보고 준비됐다고 할까. 도커는 PostgreSQL이 무엇인지 모르니 확인하는 방법을 사람이 적어 준다. 이것이 **헬스체크**(healthcheck)다. 컨테이너 안에서 적어 둔 명령을 되풀이해 돌려 보고, 종료 코드가 0이면 건강하다고(`healthy`) 친다. `compose.yaml`의 `farm-db` 묶음에 더한다.

```yaml
    healthcheck:                    # farm-db에 더한다
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "farm"]
      interval: 10s                 # 10초마다 물어보고
      timeout: 3s                   # 3초 안에 답이 없으면 실패
      retries: 3                    # 세 번 이어서 실패하면 unhealthy
      start_period: 30s             # 처음 30초의 실패는 세지 않는다
      start_interval: 1s            # 그동안은 1초마다 물어본다
```

`test`의 맨 앞에 적은 `CMD`는 뒤의 명령을 셸 없이 그대로 돌리라는 표시다. Dockerfile의 `CMD`와는 다른 것이다. `pg_isready`는 PostgreSQL이 접속을 받는지 알려 주는 명령으로, 이미지에 이미 들어 있다. 아래의 두 줄이 없으면 10초가 지나야 처음 물어보므로 띄울 때마다 그만큼 기다리게 된다. 켜지는 동안만 자주 물어보게 한 것이다.

farm-api에도 같은 것을 단다. 준비가 됐으면 200을 돌려주는 `/readyz`라는 주소가 있으니 그것을 부른다. 나머지 다섯 줄은 똑같이 적는다.

```yaml
    healthcheck:                    # farm-api에 더한다
      test: ["CMD", "wget", "-qO-", "http://127.0.0.1:8080/readyz"]
      # interval부터 start_interval까지는 farm-db와 같다
```

이제 기다리는 쪽에 조건을 적는다. farm-api의 `depends_on`은 이렇게 바꾸고, farm-web의 것도 `farm-api`가 건강해지기를 기다리도록 같은 꼴로 고친다.

```yaml
    depends_on:
      farm-db:
        condition: service_healthy
```

처음부터 다시 띄운다. 이번에는 `--wait`를 붙여, 모두 뜨고 건강해진 다음에 명령이 끝나게 했다. 헬스체크를 달지 않은 farm-web은 떠 있는지만 보는데, nginx는 금방 문을 열어서 그것으로 넉넉하다. 화면이 돌아오면 앞의 `for` 줄을 다시 친다.

```bash
docker compose down -v
docker compose up -d --wait
```

```text
…
 Container saessak-farm-db-1  Started
 Container saessak-farm-db-1  Healthy
 Container saessak-farm-api-1  Started
 Container saessak-farm-api-1  Healthy
 Container saessak-farm-web-1  Started
 …

1: 200
2: 200
3: 200
4: 200
5: 200
[{"id": 5, "body": "log-5"}, {"id": 4, "body": "log-4"}, …, {"id": 1, "body": "log-1"}]
```

앞의 것이 `Healthy`가 된 다음에야 뒤의 것이 `Started`로 넘어간다. 다섯 건이 모두 들어갔다. 띄우는 데는 5초쯤으로 전보다 조금 더 걸린다. 사라지던 기록 대신 치르는 값이다.

![이름만 적은 depends_on은 farm-db가 준비되기 전에 farm-api를 띄우고, service_healthy를 적으면 준비된 뒤에 띄우는 모습](/images/study-kubernetes/09-wait-ready-light.png)
![이름만 적은 depends_on은 farm-db가 준비되기 전에 farm-api를 띄우고, service_healthy를 적으면 준비된 뒤에 띄우는 모습](/images/study-kubernetes/09-wait-ready-dark.png)

위쪽에서는 farm-api가 뜬 때와 farm-db가 준비된 때 사이에 빈틈이 있고, 그 사이에 온 요청이 실패한다. 아래쪽에서는 그 빈틈이 없다.

### 너무 일찍 준비됐다고 하는 헬스체크

인터넷의 예제에는 `pg_isready -U farm`처럼 `-h 127.0.0.1`이 빠진 것이 많다. 대개는 이래도 탈이 없지만, 처음 띄울 때 넣는 자료가 많으면 틀린 답을 한다. 준비에 12초가 걸리도록 꾸민 farm-db에, 준비가 한창일 때 두 가지로 물어보았다.

```text
pg_isready -U farm                 /var/run/postgresql:5432 - accepting connections
pg_isready -h 127.0.0.1 -U farm    127.0.0.1:5432 - no response
```

PostgreSQL 이미지는 처음 뜰 때 임시 서버를 하나 켜서 사용자를 만들고 자료를 넣은 다음, 그 서버를 끄고 진짜 서버를 켠다. 임시 서버는 컨테이너 안의 소켓 파일로만 접속을 받는다. `-h`를 빼면 그 소켓에 물어보게 되어, 다른 컨테이너에서는 아직 들어갈 수 없는데도 준비됐다는 답이 나온다. 다른 컨테이너가 들어올 길, 곧 네트워크 주소로 물어봐야 맞는 답을 듣는다.

헬스체크가 해 주지 않는 일도 있다. 도는 중에 `unhealthy`가 되어도 도커는 표시만 할 뿐 컨테이너를 다시 띄우지 않는다. 쿠버네티스에서는 같은 물음이 요청을 끊거나 다시 띄우는 데까지 이어지는데, [19장](/study/kubernetes/19-probes)의 프로브가 그것이다. 또 조건은 띄울 때만 본다. 한 달 뒤 farm-db가 잠깐 꺼졌다 켜질 때는 farm-api가 스스로 다시 연결해야 한다. 이 앱은 요청마다 새로 연결하므로 괜찮지만, 연결을 하나 열어 두고 계속 쓰는 앱이라면 끊겼을 때 다시 여는 코드가 있어야 한다.

## 4. 설정과 비밀값

이제 `compose.yaml`을 Git에 올리고 싶은데 마음에 걸리는 것이 둘 있다. 개발자는 새로 구운 2.0으로 띄워 보고 싶고 서버는 1.0으로 두어야 하니, 같은 파일로는 둘을 다 맞출 수 없다. 그리고 비밀번호가 글자 그대로 두 번 적혀 있다.

### 곳마다 다른 값은 `.env`에

컴포즈는 파일을 읽을 때 `${이름}`이라고 적힌 자리를 값으로 바꿔 넣는다. 값은 같은 폴더의 `.env`라는 파일에서 찾는다. 바뀌는 값 둘을 이리로 옮긴다.

```bash
# .env
API_VERSION=1.0
DB_PASSWORD=sprout
```

`compose.yaml`에서는 farm-api의 이미지를 `farm-api:${API_VERSION}`으로, 두 곳에 적힌 `sprout`을 `${DB_PASSWORD}`로 고친다. 값이 제대로 들어갔는지는 띄우지 않고도 볼 수 있다. `docker compose config`가 값을 채운 뒤의 파일을 찍어 준다.

```bash
docker compose config | grep -E 'image|PASSWORD'
```

```text
      DB_PASSWORD: sprout
    image: farm-api:1.0
      POSTGRES_PASSWORD: sprout
    image: postgres:18
    image: farm-web:1.0
```

셸에 같은 이름의 변수가 있으면 `.env`보다 그것을 먼저 쓴다. 그래서 개발자는 파일을 고치지 않고 `API_VERSION=2.0 docker compose up -d`로 한 번만 2.0을 띄워 볼 수 있다. 거꾸로 값이 어디에도 없으면 경고만 하고 빈 글자를 넣는다. 비밀번호가 빈 채로 뜨는 것은 곤란하니 `${DB_PASSWORD:?.env에 비밀번호를 적는다}`처럼 `:?`를 붙여 둔다. 그러면 값이 없을 때 그 말을 보여 주고 멈춘다.

```text
error while interpolating services.farm-api.environment.DB_PASSWORD: required variable DB_PASSWORD is missing a value: .env에 비밀번호를 적는다
```

이제 `compose.yaml`은 Git에 올려도 된다. `.env`는 올리지 않는다. `.gitignore`에 적어 두고, 어떤 이름이 필요한지는 값을 비운 `.env.example`을 함께 올려 알린다.

### 비밀번호는 파일로 건넨다

Git에서는 빠졌지만 비밀번호가 보이는 곳이 하나 더 있다. 띄운 컨테이너의 설정이다.

```bash
docker inspect saessak-farm-api-1 | grep PASSWORD
```

```text
                "DB_PASSWORD=sprout",
```

환경 변수로 준 값은 컨테이너의 설정에 그대로 적힌다. 서버에서 도커를 쓸 수 있는 사람이면 누구나 이 한 줄로 읽는다. 앱이 다른 프로그램을 띄우면 거기에도 함께 넘어간다. 오류가 날 때 환경 변수를 통째로 모아 보내는 도구도 흔해서, 비밀번호가 오류 기록에 섞여 바깥으로 나가기도 한다.

그래서 컴포즈에는 비밀값을 따로 건네는 **시크릿**(secrets)이 있다. 값을 환경 변수에 넣지 않고 컨테이너 안의 `/run/secrets/` 아래에 파일로 놓아 준다. `compose.yaml`의 맨 아래에 이름을 하나 정하고, 값을 어디서 가져올지 적는다.

```yaml
secrets:
  db_password:
    environment: DB_PASSWORD        # .env에 적은 이름
```

`environment`는 `.env`나 셸에 있는 변수에서 값을 가져오라는 뜻이다. 컨테이너에 환경 변수로 넣으라는 말이 아니다. 그다음 이 비밀값을 받을 컨테이너에 이름을 적는다. farm-db부터 고친다.

```yaml
    environment:
      POSTGRES_USER: farm
      POSTGRES_PASSWORD_FILE: /run/secrets/db_password
    secrets:
      - db_password
```

`POSTGRES_PASSWORD`를 `POSTGRES_PASSWORD_FILE`로 바꾸고 값 대신 경로를 적었다. 이름 끝에 `_FILE`을 붙이면 파일에서 읽는 것은 [이 이미지가 정해 둔 약속](https://hub.docker.com/_/postgres)이고, 널리 쓰이는 이미지들은 대개 이렇게 받아 준다.

farm-api는 우리가 만든 앱이라 그런 약속이 없다. 비밀번호를 `DB_PASSWORD`라는 환경 변수로만 읽는다. 앱을 고쳐 파일에서 읽게 하는 것이 가장 좋지만, 고치기 전까지는 앱을 켜는 명령에서 파일을 읽어 넘겨줄 수 있다. `environment`에서 `DB_PASSWORD`를 지우고 다음을 더한다.

```yaml
    command: ["sh", "-c", "DB_PASSWORD=$$(cat /run/secrets/db_password) exec python app.py"]
    secrets:
      - db_password
```

`command`는 이미지의 `CMD` 대신 돌릴 명령이다. `$`를 둘 겹쳐 쓴 것은 컴포즈에게 이 `$`는 바꿔 넣을 자리가 아니라고 알리는 표시로, 컨테이너의 셸에는 하나로 전해진다. `exec`는 5장에서 본 대로 셸이 물러나고 앱이 1번 프로세스가 되게 한다. 이것이 없으면 끄라는 신호가 앱에 닿지 않는다.

다시 띄우고 앞의 명령으로 찾아본다.

```text
            "DB_PASSWORD=$(cat /run/secrets/db_password) exec python app.py"
                "DB_PASSWORD=$(cat /run/secrets/db_password) exec python app.py"
```

값이 있던 자리에 파일의 경로만 남았다. 같은 줄이 둘인 것은 켜는 명령이 설정의 두 곳에 적히기 때문이다.

그렇다고 다 가린 것은 아니다. 도커를 쓸 수 있는 사람은 `docker exec`로 컨테이너에 들어가 이 파일을 읽을 수 있다. farm-api는 켜질 때 값을 환경 변수에 옮겨 담으니, 오류 보고에 섞여 나가는 길도 앱을 고칠 때까지 남는다. 값이 적힌 `.env` 역시 서버에 그대로 있다. 그래서 서버에 들어올 수 있는 사람을 줄이고, `.env`는 `chmod 600 .env`로 주인만 읽게 해 둔다. 원본을 잠가서 보관하는 법은 클러스터로 옮긴 뒤 [47장](/study/kubernetes/47-supply-chain-secrets)에서 다룬다.

## 5. 컴포즈로 모자라는 때

이제 서버에 올릴 차례다. 옮기기 전에 고칠 것이 둘 있다. 서버에는 노트북에서 구운 이미지가 없으니, 5장처럼 레지스트리에 올리고 `image`에 그 주소까지 적는다. 그리고 노트북에서는 나만 보려고 `ports`에 `127.0.0.1`을 적었는데, 서버에서는 농장주가 들어와야 하므로 farm-web의 것을 `"80:80"`으로 바꾼다. 그런 다음 폴더를 옮기고 `docker compose up -d`를 치면 노트북과 같은 것이 뜬다. 달라지는 것은 곁에서 지켜보는 사람이 없다는 점이다. 밤에 farm-api가 죽으면 어떻게 될까. 이 앱에는 부르면 스스로 죽는 `/crash`라는 주소가 있어서 미리 겪어 볼 수 있다.

```bash
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/api/crash
docker compose ps -a --format 'table {{.Service}}\t{{.Status}}'
```

```text
502

SERVICE    STATUS
farm-api   Exited (1) 8 seconds ago
farm-db    Up 54 minutes (healthy)
farm-web   Up 54 minutes
```

farm-api는 꺼진 채로 있다. 화면은 떠도 작업 기록은 적히지 않고, 누가 알아채고 다시 띄울 때까지 이대로다. `compose.yaml`의 서비스 셋에 한 줄씩 더한다.

```yaml
    restart: unless-stopped         # 셋에 모두 더한다
```

`restart`는 컨테이너가 끝났을 때 도커가 할 일을 정한다. `unless-stopped`는 다시 띄우되 사람이 일부러 멈춘 것은 그대로 두라는 뜻이다. 서버를 껐다 켰을 때도 도커가 켜지면서 함께 되살린다. 다시 띄운 뒤 한 번 더 죽이고, 0.5초마다 불러 본다.

```bash
docker compose up -d --wait
curl -s -o /dev/null -w '%{http_code}\n' localhost:8080/api/crash
for i in 1 2 3 4; do
  curl -s -o /dev/null -w "$i: %{http_code}\n" localhost:8080/api/
  sleep 0.5
done
```

```text
…
502
1: 502
2: 502
3: 200
4: 200
```

아무도 손대지 않았는데 1초 남짓 만에 돌아왔다.

### 새 판으로 바꾸는 동안

다음은 이미지를 바꾸는 날이다. 창을 하나 더 열어 0.2초마다 farm-api를 부르게 해 두고, 원래 창에서 2.0으로 올린다.

```bash
# 창 1
for i in $(seq 1 60); do
  curl -s -m 1 -o /dev/null -w '%{http_code}\n' localhost:8080/api/
  sleep 0.2
done | sort | uniq -c

# 창 2
API_VERSION=2.0 docker compose up -d
```

```text
   1 000
  58 200
   1 502
```

예순 번 가운데 두 번 실패했다. `-m 1`은 1초 안에 답이 없으면 그만두라는 옵션이고, `000`은 그렇게 그만둔 것이다. 컴포즈는 옛 컨테이너를 끄고 나서 새것을 띄우므로, 그 사이에는 요청을 받을 farm-api가 없다. 뜨는 데 1분이 걸리는 앱이라면 1분 동안 이렇게 된다. 새 이미지가 잘못 구워져 뜨지 않으면 더 곤란하다. 옛것은 이미 꺼졌으니 사람이 판 번호를 되돌려 다시 띄울 때까지 멈춰 있다.

### 서버가 한 대라서

`restart`로도 막지 못하는 일이 하나 남는다. 서버가 통째로 꺼지는 것이다. 컨테이너를 되살려 주던 도커가 바로 그 서버에서 돌고 있으니, 서버가 죽으면 되살릴 이도 함께 사라진다. 서버를 한 대 더 빌려 두어도 저절로 나아지지는 않는다. 컴포즈는 자기가 도는 서버밖에 모른다. 앱을 어느 쪽에 띄울지, 한쪽이 죽었을 때 누가 옮길지, 농장주의 요청을 어느 쪽으로 보낼지는 모두 사람이 정하고 손으로 해야 한다.

그래도 컴포즈가 모자란 도구라는 말은 아니다. 서버 한 대로 버틸 수 있고 가끔 몇 분 멈춰도 되는 서비스라면 이 파일 하나로 넉넉하다. 쿠버네티스로 옮긴 뒤에도 노트북에서 앱을 한꺼번에 띄워 볼 때는 여전히 쓴다. 새싹농장도 이 파일로 서버에 올렸고, 한동안은 아무 일이 없었다.

다 보았으면 치운다. 이미지 `farm-web:1.0`은 2부에서 다시 쓰니 남겨 둔다.

```bash
docker compose down -v
```

::: tip 핵심 정리
- 컴포즈는 함께 도는 컨테이너들의 옵션을 `compose.yaml` 하나에 적어 한 번에 띄우고 치운다. 파일을 고치고 `up -d`를 다시 치면 달라진 것만 새로 만든다.
- 컨테이너끼리는 `services`에 적은 이름으로 부른다. `ports`는 밖에서 들어올 것에만 적는다.
- 이름만 적은 `depends_on`은 띄우는 순서만 지킨다. 준비될 때까지 기다리게 하려면 `healthcheck`를 달고 `condition: service_healthy`를 적는다.
- 곳마다 다른 값은 `.env`에, 비밀번호는 `secrets`에 둔다. `.env`는 Git에 올리지 않는다.
- `down`은 볼륨을 남기고 `down -v`는 볼륨까지 지운다.
- `restart: unless-stopped`는 죽은 컨테이너를 되살리지만 죽은 서버는 되살리지 못한다. 판을 바꿀 때는 잠깐 끊긴다.
:::

## 문제로 확인하기

::: quiz 확인
`docker compose up -d`를 치자마자 들어온 요청 몇 건이 실패했다. farm-api의 로그에는 farm-db의 5432번에 연결하지 못했다는 `Connection refused`가 남아 있다. 몇 초 뒤부터는 멀쩡하다. 까닭은 무엇인가?

```yaml
services:
  farm-db:
    image: postgres:18
    healthcheck:
      test: ["CMD", "pg_isready", "-h", "127.0.0.1", "-U", "farm"]
      interval: 10s
      # …
  farm-api:
    image: farm-api:1.0
    depends_on:
      - farm-db
      # …
```

1. farm-db에 `ports`가 없어 farm-api가 들어갈 수 없다
2. `depends_on`에 이름만 적어서 헬스체크가 통과하기를 기다리지 않는다
3. `interval`이 10초라 10초 동안은 PostgreSQL이 접속을 받지 않는다
4. `networks`를 적지 않아 둘이 서로 다른 네트워크에 들어갔다

답: 2

헬스체크를 달아 두어도 그것을 기다리라고 적지 않으면 아무도 보지 않는다. 이름만 적은 `depends_on`은 컨테이너가 시작된 것까지만 본다. `condition: service_healthy`로 바꾸면 준비된 뒤에 farm-api가 뜬다.

`ports`는 서버 밖에서 들어오는 문이라 컨테이너끼리 부를 때는 필요 없다. `interval`은 물어보는 간격일 뿐 PostgreSQL이 준비되는 데는 영향을 주지 않는다. 네트워크는 컴포즈가 하나를 만들어 모두 넣어 준다. 포트나 네트워크의 문제였다면 몇 초 뒤에 저절로 나아지지도 않는다.
:::

::: quiz 확인
개발자가 farm-web의 설정을 고치다가 `proxy_pass http://farm-api:8080/;`의 끝에 있던 `/`를 지웠다. 브라우저가 `/api/fields`를 부르면 farm-api가 받는 경로는 무엇인가?

답: /api/fields | api/fields

끝에 `/`가 있으면 nginx는 `location`에 적은 `/api/`를 그 `/`로 바꿔서 보낸다. 그래서 farm-api가 `/fields`를 받았다. 지우고 나면 받은 경로를 그대로 넘긴다.

farm-api에는 `/api/fields`라는 주소가 없으니 `{"error": "없는 주소"}`와 함께 404가 돌아온다. 화면은 멀쩡한데 API만 모두 404라면 이 글자 하나부터 본다.
:::

::: quiz 확인
서버의 `.env`에는 `API_VERSION=1.0`이라고 적혀 있다. 소라의 셸에는 어제 시험하면서 친 `export API_VERSION=2.0`이 남아 있다. 이 셸에서 `docker compose up -d`를 치면 farm-api는 몇 판으로 뜨는가?

답: 2.0 | farm-api:2.0 | 2.0판 | 2

셸에 있는 변수가 `.env`보다 먼저다. 파일만 보고 1.0이 떴겠거니 하면 어긋난다. 띄우기 전에 `docker compose config | grep image`를 치면 무엇이 뜰지 미리 보인다. 남은 변수는 `unset API_VERSION`으로 지운다.
:::

## 다음 챕터

서버로 옮긴 새싹농장 이야기를 잇기 전에 한 걸음 멈춘다. [도커 아래의 부품들](/study/kubernetes/10-container-runtime)에서는 지금까지 친 `docker run` 한 줄이 어떤 프로그램들을 거쳐 컨테이너가 되는지 따라가 본다. 쿠버네티스의 노드에서 다시 만날 부품들이다.
