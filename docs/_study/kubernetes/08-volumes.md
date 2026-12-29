---
title: "데이터 남기기: 볼륨"
description: "컨테이너를 지웠더니 작업 기록이 사라진 일에서 출발해, 볼륨으로 데이터를 남기고 내 폴더를 컨테이너에 붙인다. 권한에 막히는 까닭, 이름 없는 볼륨에서 기록을 되찾는 법, 백업까지 실제 출력으로 따라간다."
date: 2026-12-24
tags: [도커, 볼륨, 바인드 마운트, tmpfs, PostgreSQL]
prev: /study/kubernetes/07-container-network
next: /study/kubernetes/09-compose
---

# 데이터 남기기: 볼륨

## 면접 질문

::: details Q1. (기본) 컨테이너 안에서 만든 파일은 언제 사라지는가?
컨테이너를 지울 때 사라진다. 컨테이너가 쓴 것은 이미지 위에 얹힌 얇은 쓰기 계층에 쌓이는데, 이 계층은 그 컨테이너의 것이라 `docker rm`과 함께 없어진다. 멈추거나 다시 켜는 것만으로는 사라지지 않는다. 설정이나 이미지를 바꾸려면 컨테이너를 지우고 새로 만들어야 하므로, 남길 데이터는 처음부터 볼륨처럼 컨테이너 밖에 둔다.
:::

::: details Q2. (기본) 볼륨과 바인드 마운트는 무엇이 다르고, 각각 언제 쓰는가?
볼륨은 도커가 이름을 붙여 돌보는 자리이고, 바인드 마운트는 내가 고른 폴더를 그대로 붙이는 것이다. 데이터베이스처럼 컨테이너가 주인인 데이터는 볼륨에 둔다. 설정 파일이나 고치고 있는 소스처럼 사람이 주인인 파일은 바인드 마운트로 넣고, 컨테이너가 고칠 일이 없으면 읽기 전용으로 붙인다. 빈 볼륨을 붙이면 이미지에 있던 파일이 베껴지지만, 바인드 마운트는 이미지의 파일을 가린다는 점도 다르다.
:::

::: details Q3. (기본) `-v ./conf:/etc/app`에서 왼쪽 폴더 이름을 잘못 적으면 어떻게 되는가?
오류가 나지 않고 그 이름의 빈 폴더가 새로 생긴다. 컨테이너에는 빈 폴더가 붙어 이미지에 있던 파일까지 가려지므로, 앱은 설정이 없다며 엉뚱한 자리에서 죽는다. `--mount type=bind,src=…,dst=…`로 적으면 폴더가 없을 때 띄우기를 거절하고 어느 경로가 없는지 알려 준다.
:::

::: details Q4. (심화) root가 아닌 사용자로 도는 컨테이너가 붙인 폴더에 쓰지 못한다. 왜 그렇고 어떻게 고치는가?
리눅스는 파일의 주인을 이름이 아니라 번호로 따지고, 컨테이너 안의 번호는 서버의 번호와 같은 것이기 때문이다. 폴더의 주인은 1000번인데 컨테이너가 10001번으로 돌면 남의 폴더에 쓰는 셈이라 `Permission denied`가 난다. `--user`로 폴더의 주인과 같은 번호로 띄우거나, 폴더의 주인을 컨테이너의 번호로 바꾼다. root로 띄우면 써지기는 하지만 서버에 root의 파일이 남는다.
:::

::: details Q5. (심화) 도는 데이터베이스의 볼륨을 `tar`로 묶어 두면 백업이 되는가?
믿을 수 없다. 데이터베이스는 여러 파일을 조금씩 고치는데, `tar`는 파일을 차례로 읽으므로 앞에서 읽은 파일과 뒤에서 읽은 파일의 때가 어긋난다. PostgreSQL이면 `pg_dump`로 한 시점의 내용을 뽑거나, 컨테이너를 멈추고 나서 묶는다. 어느 쪽이든 백업은 다른 컴퓨터에 두고, 새 볼륨에 되살려 보아야 백업이라고 할 수 있다.
:::

::: info 학습 목표
- 컨테이너를 멈출 때와 지울 때 무엇이 남고 무엇이 사라지는지 설명할 수 있다.
- 볼륨을 만들어 붙이고, 컨테이너를 새로 만들어도 데이터가 이어지게 할 수 있다.
- 볼륨과 바인드 마운트와 tmpfs 가운데 데이터에 맞는 것을 고를 수 있다.
- 붙인 폴더에 쓰지 못하는 까닭을 주인의 번호로 진단하고 고칠 수 있다.
- 이름 없는 볼륨을 찾아 데이터를 되찾고, 데이터베이스를 백업해 되살릴 수 있다.
:::

::: tip 시작하기 전에
[7장](/study/kubernetes/07-container-network)에서 만든 `farm` 네트워크를 이어 쓴다. 없으면 `docker network create farm`으로 만든다. 이미지의 층과 쓰기 계층은 [4장](/study/kubernetes/04-image-layers)에 있다.
:::

소라는 앱에 이어 작업 기록을 담는 데이터베이스도 컨테이너로 옮겼다. PostgreSQL 18이고 컨테이너 이름은 farm-db다. 농장주 민지가 밭에서 한 일을 적으면 farm-api가 받아 여기에 넣는다. 다른 앱처럼 `docker run`으로 띄웠는데, 며칠 뒤 옵션 하나를 바꾸려고 컨테이너를 새로 만들었다가 그동안 쌓인 기록을 모두 잃었다.

## 1. 지웠더니 작업 기록이 사라졌다

그 일을 처음부터 따라가 보자. 데이터베이스와 앱을 7장에서 만든 네트워크에 차례로 띄운다.

```bash
docker run -d --name farm-db --network farm \
  -e POSTGRES_USER=farm -e POSTGRES_PASSWORD=sprout postgres:18
docker run -d --name farm-api --network farm -p 8080:8080 \
  -e DB_HOST=farm-db -e DB_PASSWORD=sprout farm-api:1.0
```

`-e`는 환경 변수를 넣는 옵션이다. `postgres` 이미지는 처음 뜰 때 `POSTGRES_USER`와 `POSTGRES_PASSWORD`를 보고 사용자와 데이터베이스를 만든다. farm-api에는 데이터베이스를 찾을 이름과 비밀번호를 준다. 데이터베이스가 첫 준비를 마치는 데는 몇 초가 걸리니, 접속을 받을 때까지 기다리는 줄을 하나 친 다음 기록을 두 건 적는다.

```bash
until docker exec farm-db pg_isready -q -h 127.0.0.1 -U farm; do sleep 1; done
curl -G localhost:8080/worklogs --data-urlencode "add=앞들 논 물 대기"
curl -G localhost:8080/worklogs --data-urlencode "add=언덕 밭 콩 심기"
```

```text
[{"id": 1, "body": "앞들 논 물 대기"}]
[{"id": 2, "body": "언덕 밭 콩 심기"}, {"id": 1, "body": "앞들 논 물 대기"}]
```

`until`로 시작하는 줄은 이 장에서 farm-db를 새로 띄울 때마다 다시 친다. 기록은 잘 들어갔고, `docker restart farm-db`로 껐다 켜도 두 건이 그대로다. 여기까지는 걱정할 것이 없어 보였다.

그러다 개발자가 노트북의 데이터베이스 도구로 farm-db를 들여다보고 싶다고 했다. 그러려면 `-p`로 문을 내야 하는데, 이미 만든 컨테이너에는 `-p`를 나중에 붙일 수 없다. 소라는 컨테이너를 지우고 같은 명령에 `-p`만 더해 다시 만들었다.

```bash
docker rm -f farm-db
docker run -d --name farm-db --network farm -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=farm -e POSTGRES_PASSWORD=sprout postgres:18
curl localhost:8080/worklogs
```

```text
…
[]
```

빈 목록이다. 오류는 하나도 없었다. 새 farm-db는 멀쩡히 떠서, 갓 태어난 데이터베이스답게 아무것도 없다고 답했을 뿐이다.

### 컨테이너와 함께 지워지는 자리

4장에서 이미지의 층은 읽기만 하고, 컨테이너가 쓴 것은 그 위에 얹힌 쓰기 계층에 쌓인다고 했다. 파일 하나를 적어 그 계층의 운명을 지켜보자.

```bash
docker exec farm-db sh -c 'echo "민지님께 전화하기" > /tmp/memo.txt'
docker diff farm-db
docker restart farm-db
docker exec farm-db cat /tmp/memo.txt
```

```text
C /run
C /run/postgresql
A /run/postgresql/.s.PGSQL.5432
A /run/postgresql/.s.PGSQL.5432.lock
C /tmp
A /tmp/memo.txt

farm-db

민지님께 전화하기
```

`docker diff`는 쓰기 계층에 쌓인 것을 보여 준다. 맨 아래에 방금 적은 메모가 있고, 껐다 켜도 남아 있다. 이번에는 지우고 새로 만든 다음 같은 파일을 찾아본다.

```bash
docker rm -f farm-db
docker run -d --name farm-db --network farm -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=farm -e POSTGRES_PASSWORD=sprout postgres:18
docker exec farm-db cat /tmp/memo.txt
```

```text
…
cat: /tmp/memo.txt: No such file or directory
```

이름이 같아도 새 컨테이너다. 이미지에서 새로 찍어 냈으니 쓰기 계층도 새것이고, 메모가 있던 옛 계층은 옛 컨테이너와 함께 지워졌다. 컨테이너를 지우는 일은 드물지 않다. 문을 하나 더 내거나, 환경 변수를 바꾸거나, 새 이미지로 올릴 때마다 지우고 새로 만든다. 그러니 남겨야 할 것을 컨테이너 안에 두면 언젠가는 잃는다.

그런데 위의 `docker diff`에는 이상한 점이 하나 있다. 데이터베이스가 도는 컨테이너인데 데이터 파일이 한 줄도 보이지 않는다. 작업 기록은 메모와는 다른 자리에 있었고, 실은 아직 거기 남아 있다. 4절에서 찾으러 간다.

## 2. 컨테이너 밖에 두기

잃지 않으려면 컨테이너보다 오래 사는 자리에 적어야 한다. 도커가 만들어 이름을 붙이고 돌봐 주는 저장 자리를 **볼륨**(volume)이라고 한다. 하나 만들어 farm-db에 붙인다.

```bash
docker rm -f farm-db
docker volume create farm-db
docker run -d --name farm-db --network farm -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=farm -e POSTGRES_PASSWORD=sprout \
  -v farm-db:/var/lib/postgresql postgres:18
```

새로 붙은 것은 마지막 줄의 `-v farm-db:/var/lib/postgresql`이다. 쌍점 앞이 볼륨의 이름, 뒤가 컨테이너 안에서 보일 경로다. 볼륨과 컨테이너의 이름이 같은 것은 알아보기 쉬우라고 그랬을 뿐이다. PostgreSQL 이미지가 데이터를 두는 자리가 바로 여기다. 이제 그 아래에 쓰는 것은 쓰기 계층이 아니라 볼륨에 쌓인다. 층을 거치지 않고 디스크에 바로 적으므로, 4장에서 본 대로 큰 파일을 통째로 베껴 오는 일도 없다.

민지에게 사과하고 받아 적은 두 건을 1절의 `curl`로 다시 넣었다. 그리고 앞에서 기록을 잃었던 그 일을 그대로 되풀이한다.

```bash
docker stop farm-db
docker rm farm-db
docker volume ls
```

```text
farm-db
farm-db

DRIVER    VOLUME NAME
…
local     farm-db
```

컨테이너는 없어졌지만 볼륨은 남았다. 앞에서와 달리 `docker stop`으로 먼저 멈춘 데에는 까닭이 있다. `rm -f`는 하던 일을 마칠 틈을 주지 않고 끊어 버린다. PostgreSQL은 그렇게 끊겨도 다음에 켜질 때 스스로 뒷정리를 하지만, 데이터를 다루는 것은 얌전히 끄는 버릇을 들이는 편이 낫다. 이제 볼륨을 붙이는 줄까지 그대로 적어 다시 띄운다.

```bash
docker run -d --name farm-db --network farm -p 127.0.0.1:5432:5432 \
  -e POSTGRES_USER=farm -e POSTGRES_PASSWORD=sprout \
  -v farm-db:/var/lib/postgresql postgres:18
docker logs farm-db
curl localhost:8080/worklogs
```

```text
…
PostgreSQL Database directory appears to contain a database; Skipping initialization
…
[{"id": 2, "body": "언덕 밭 콩 심기"}, {"id": 1, "body": "앞들 논 물 대기"}]
```

두 건이 그대로 돌아왔다. 로그의 `Skipping initialization`은 볼륨에 데이터베이스가 이미 있어서 첫 준비를 건너뛰었다는 말이다. 컨테이너는 바뀌었어도 데이터는 바뀌지 않았다.

![컨테이너를 지우면 쓰기 계층의 메모는 사라지고 볼륨의 작업 기록은 남아 새 컨테이너에 다시 붙는 모습](/images/study-kubernetes/08-write-layer-light.png)
![컨테이너를 지우면 쓰기 계층의 메모는 사라지고 볼륨의 작업 기록은 남아 새 컨테이너에 다시 붙는 모습](/images/study-kubernetes/08-write-layer-dark.png)

그림의 위쪽은 컨테이너와 함께 살고 죽는 것, 아래쪽은 그와 상관없이 남는 것이다. 이렇게 나누고 나면 컨테이너는 언제 지워도 되는 것이 된다. 이미지는 다시 받으면 되고, 잃으면 안 되는 것은 모두 볼륨에 있다.

### 붙일 때 걸리는 것 셋

첫째는 이름이다. `-v`에 적은 볼륨이 없으면 도커는 묻지 않고 새로 만든다. `docker volume create`를 빼먹어도 되니 편하지만, 이름을 잘못 적어도 알려 주지 않는다는 말이기도 하다. `farm-db`를 `farm-bd`로 적으면 새 빈 볼륨이 붙어 1절처럼 빈 목록이 나온다. 이때 기록은 원래 볼륨에 그대로 있으니 이름을 바로잡아 다시 띄우면 된다.

둘째는 환경 변수다. `POSTGRES_PASSWORD`는 볼륨이 비어 있어서 첫 준비를 할 때만 쓰인다. 이미 데이터가 든 볼륨에 `POSTGRES_PASSWORD=harvest`를 주고 띄우면 오류 없이 뜨지만, 비밀번호는 여전히 `sprout`이다. 새 비밀번호로 들어가 보면 거절당한다.

```text
… FATAL:  password authentication failed for user "farm"
```

비밀번호는 데이터베이스 안에 적혀 있으므로 `ALTER USER`로 안에서 바꾼다.

셋째는 경로다. 인터넷에서 찾은 옛 예제에는 `/var/lib/postgresql/data`라고 적혀 있을 때가 많다.

::: warning PostgreSQL 18부터는 붙이는 경로가 다르다
17까지는 볼륨을 `/var/lib/postgresql/data`에 붙였다. 18부터는 한 칸 위인 `/var/lib/postgresql`에 붙인다. 18에 옛 경로를 그대로 쓰면 컨테이너가 곧바로 꺼지고, `docker logs`에 이런 말이 남는다.

```text
Error: in 18+, these Docker images are configured to store database data in a
       format which is compatible with "pg_ctlcluster" …
       The suggested container configuration for 18+ is to place a single mount
       at /var/lib/postgresql …
```

17에서 쓰던 볼륨에 18 이미지를 붙인다고 데이터가 저절로 옮겨 오지도 않는다. PostgreSQL은 큰 판이 바뀌면 파일의 모양이 달라져서 [따로 옮기는 일](https://www.postgresql.org/docs/18/upgrading.html)이 필요하다. 이미지의 태그를 `postgres:18`처럼 못 박아 두는 까닭이기도 하다.
:::

볼륨의 파일이 실제로 어디에 있는지는 `docker volume inspect farm-db`의 `Mountpoint`가 알려 준다. `/var/lib/docker/volumes/farm-db/_data`다. 맥과 윈도우에서는 가상 머신 속의 경로라 탐색기로는 보이지 않는다. 리눅스에서도 이 폴더를 직접 고치지는 않는다. 볼륨은 도커를 거쳐 다루는 자리다.

## 3. 내 폴더를 붙이기

내가 직접 고치는 파일이라면 이야기가 다르다. 개발자는 farm-api의 인사말을 다듬는 중인데, 한 글자를 고칠 때마다 이미지를 새로 굽고 있었다. 노트북의 폴더를 컨테이너에 그대로 붙이면 그 수고가 없어진다. 5장에서 받은 `farm-api` 폴더에서 이렇게 친다.

```bash
docker run -d --name farm-dev -p 8081:8080 -v "$PWD:/app:ro" farm-api:1.0
curl localhost:8081
```

`-v`의 앞이 이름이 아니라 경로이면 도커는 볼륨을 만들지 않고 그 폴더를 붙인다. 이것을 **바인드 마운트**(bind mount)라고 한다. `$PWD`는 지금 있는 폴더의 경로이고, 뒤의 `:ro`는 컨테이너가 읽기만 하게 한다(read-only). 이제 편집기로 `app.py`를 열어 `안녕하세요, 새싹농장입니다`를 `모종 철이 왔습니다`로 고치고, 컨테이너만 다시 켠다.

```bash
docker restart farm-dev
curl localhost:8081
```

두 번의 `curl`에 온 답은 이렇다.

```text
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "a2ddfe6b1064"}

{"message": "모종 철이 왔습니다", "version": "1.0", "pod": "a2ddfe6b1064"}
```

이미지는 굽지도 않았는데 새 인사말이 나온다. 컨테이너가 본 `/app/app.py`는 이미지에 든 것이 아니라 노트북의 그 파일이었다. 바인드 마운트는 이미지에 있던 파일을 덮어 가린다. 이미지의 `app.py`가 지워진 것은 아니어서, `-v` 없이 띄우면 원래 인사말이 나온다.

개발할 때만 쓰는 것은 아니다. 서버마다 다른 설정 파일 하나를 읽기 전용으로 넣는 일은 운영에서도 흔하다. 다만 소스를 붙여 돌리는 것은 노트북에서만 한다. 서버에서까지 그러면 이미지에 무엇이 들었든 그 서버의 폴더가 앱이 되어, 어디서나 같은 것이 돈다는 이미지의 장점이 사라진다.

### 경로를 잘못 적으면

소라가 서버에서 같은 일을 하다가 폴더 이름을 `farm-ap`로 잘못 적었다.

```bash
docker rm -f farm-dev
docker run -d --name farm-dev -v /home/sora/farm-ap:/app farm-api:1.0
docker ps -a --filter name=farm-dev --format 'table {{.Names}}\t{{.Status}}'
docker logs farm-dev
```

```text
…
NAMES      STATUS
farm-dev   Exited (2) Less than a second ago

python: can't open file '/app/app.py': [Errno 2] No such file or directory
```

도커는 폴더가 없다고 말해 주지 않았다. `/home/sora/farm-ap`라는 빈 폴더를 새로 만들어 붙였고, 그 빈 폴더가 이미지의 `/app`을 가렸다. 그래서 정작 오류는 앱이 자기 소스를 못 찾겠다는 엉뚱한 자리에서 났다. 이런 일을 막으려면 길더라도 `--mount`로 적는다. 방금 생긴 빈 폴더와 컨테이너를 지우고 같은 실수를 되풀이해 보면, 이번에는 띄우지 않고 무엇이 없는지 말해 준다.

```bash
docker run -d --name farm-dev \
  --mount type=bind,src=/home/sora/farm-ap,dst=/app farm-api:1.0
```

```text
docker: Error response from daemon: invalid mount config for type "bind": bind source path does not exist: /home/sora/farm-ap
```

도커의 공식 문서도 [`--mount`를 권한다](https://docs.docker.com/engine/storage/bind-mounts/#syntax). 손으로 잠깐 칠 때는 `-v`, 스크립트나 파일에 남길 때는 `--mount`가 무난하다.

### 쓰려는데 막힌다

읽기는 되는데 쓰기가 안 되는 일은 더 자주 만난다. 소라가 서버에 `export`라는 폴더를 만들고, farm-api 이미지로 기록을 그 안에 파일로 뽑으려 했다.

```bash
mkdir export
docker run --rm -v "$PWD/export:/export" farm-api:1.0 sh -c 'echo "id,body" > /export/worklog.csv'
```

```text
sh: line 0: can't create /export/worklog.csv: Permission denied
```

리눅스는 파일의 주인을 이름이 아니라 번호로 적어 둔다. 폴더를 만든 소라는 이 서버에서 1000번이다. 그런데 farm-api는 Dockerfile에 `USER 10001`이라고 적은 대로 10001번 사용자로 돈다. 3장에서 보았듯 도커는 사용자의 번호를 따로 나누지 않으므로, 컨테이너의 10001번은 서버에서도 10001번이다. 남의 폴더에 쓰려고 했으니 막힌 것이다.

이번 한 번만 소라의 번호로 돌리면 풀린다. `id -u`와 `id -g`가 자기 사용자 번호와 그룹 번호를 알려 준다.

```bash
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD/export:/export" \
  farm-api:1.0 sh -c 'echo "id,body" > /export/worklog.csv'
ls -ln export
```

```text
total 4
-rw-r--r-- 1 1000 1000 8 Dec 28 11:38 worklog.csv
```

앱이 늘 쓰는 폴더라면 반대로 폴더의 주인을 앱의 번호로 바꿔 둔다. `sudo chown 10001 export`다. root로 도는 이미지를 쓰면 이런 오류가 아예 나지 않지만 좋아할 일은 아니다. 서버에 root의 파일이 쌓여, 나중에 소라가 고치거나 지우지 못한다.

맥에서는 이 문제가 드러나지 않는다. 가상 머신과 폴더를 나누는 층이 파일의 주인을 컨테이너 쪽 사용자인 것처럼 보여 주기 때문이다. 노트북에서 되던 것이 서버에서 막힌다면 번호부터 견준다.

볼륨도 비슷한 일로 막힐 때가 있다. 이미지에 없던 경로에 볼륨을 붙이면 그 자리는 root의 것이 되어 10001번이 쓰지 못한다. `farm-api:1.0`에 `-v farm-data:/app/data`를 붙이면 그렇게 된다. 6장에서처럼 Dockerfile에 `/app/data`를 만들고 주인을 10001번으로 바꿔 둔 이미지라면 다르다. 빈 볼륨은 붙는 자리에 있던 폴더의 파일과 주인을 물려받으므로, 같은 옵션으로 붙여도 바로 써진다.

여기까지 본 둘은 주인이 누구인가에서 갈린다.

| 견줄 점 | 볼륨 | 바인드 마운트 |
|---|---|---|
| 자리를 정하는 쪽 | 도커 | 나 |
| 이미지에 있던 파일 | 빈 볼륨이면 베껴 넣는다 | 가려진다 |
| 없는 것을 적으면 | 새로 만든다 | `-v`는 빈 폴더를 만든다 |
| 알맞은 것 | 앱이 쌓는 데이터 | 내가 고치는 파일 |

## 4. 볼륨 돌보기

### 사라진 기록 찾기

1절에서 미뤄 둔 이야기로 돌아가자. 볼륨을 붙이지 않은 farm-db의 데이터는 쓰기 계층에 보이지 않았다. 까닭은 이미지에 적혀 있다.

```bash
docker image inspect -f '{{json .Config.Volumes}}' postgres:18
```

```text
{"/var/lib/postgresql":{}}
```

`postgres` 이미지는 이 경로를 볼륨에 두라고 스스로 적어 두었다. Dockerfile의 `VOLUME`이라는 명령이 남긴 것이다. 이런 이미지를 `-v` 없이 띄우면 도커가 볼륨을 하나 만들어 붙이는데, 부를 이름이 없어 긴 글자를 붙여 둔다. 이름 없는 볼륨(anonymous volume)이라고 부른다. 새 컨테이너에는 새 볼륨이 붙으니 앞의 기록은 보이지 않았던 것이고, 옛 볼륨은 아무도 쓰지 않는 채로 남았다. 그런 것만 골라 만든 때와 함께 본다.

```bash
docker volume inspect -f '{{.CreatedAt}}  {{.Name}}' $(docker volume ls -q -f dangling=true)
```

```text
2026-12-28T20:34:18+09:00  5a729dee2010…
2026-12-28T20:34:38+09:00  79494f366385…
2026-12-28T20:34:46+09:00  f447b1403f80…
```

1절에서 볼륨 없이 farm-db를 세 번 띄웠으므로 셋이다. 기록이 든 것은 가장 먼저 만들어진 것이다. 그 볼륨을 데이터베이스 컨테이너에 붙여 열어 보자. 여기서는 이름의 앞만 남겼지만 명령에는 끝까지 적어야 한다. 컨테이너와 달리 볼륨은 앞 글자 몇 개로는 찾아 주지 않는다.

```bash
docker run -d --name farm-old -v 5a729dee2010…:/var/lib/postgresql postgres:18
until docker exec farm-old pg_isready -q -h 127.0.0.1 -U farm; do sleep 1; done
docker exec farm-old psql -U farm -c 'SELECT id, body FROM worklog'
```

```text
…
 id |      body
----+-----------------
  1 | 앞들 논 물 대기
  2 | 언덕 밭 콩 심기
(2 rows)
```

잃은 줄 알았던 두 건이 그대로 있다. 이번에는 운이 좋았다. 이 볼륨을 지우는 명령이 여럿이고, 소라가 그 가운데 하나를 습관처럼 쳤다면 정말로 사라졌을 것이다.

### 지우는 명령

데이터베이스 이미지를 `-v` 없이 띄우고 지우기를 되풀이하면 이름 없는 볼륨이 그때마다 하나씩 쌓인다. 버릴 컨테이너라면 지울 때 `docker rm -v`로 볼륨까지 함께 지우거나, 띄울 때 `--rm`을 붙여 둔다. 둘 다 그 컨테이너를 띄우면서 저절로 생긴 볼륨만 지운다. `farm-db`처럼 이름을 적어 붙인 것은 남고, 방금 farm-old에 긴 글자를 적어 붙인 것도 이름을 적은 셈이라 남는다.

이미 쌓인 것은 `docker volume prune`이 한꺼번에 치운다. 아무 컨테이너도 쓰지 않는 이름 없는 볼륨이 [모두 지워진다](https://docs.docker.com/reference/cli/docker/volume/prune/). 여기에 `-a`를 붙이면 이름이 있는 것까지 지운다. 새 이미지로 올리려고 farm-db 컨테이너를 잠깐 지워 둔 사이에 `docker volume prune -a`를 치면, 그 순간 아무도 쓰지 않는 `farm-db` 볼륨도 함께 없어진다. 서버에서는 치지 않는 명령으로 정해 두는 편이 낫다.

쓰고 있는 볼륨은 도커가 지켜 준다. `-f`를 붙여도 마찬가지다.

```bash
docker volume rm farm-db
```

```text
Error response from daemon: remove farm-db: volume is in use - [fe94abdbf047…]
```

지켜 주는 것은 여기까지다. 컨테이너가 없으면 되묻지 않고 지우고, 되돌리는 명령은 없다.

### 백업하고 되살리기

볼륨은 컨테이너보다 오래 살지만 서버보다 오래 살지는 못한다. 그 서버의 디스크에 있는 폴더이기 때문이다. 그래서 밖에 사본을 둔다. 데이터베이스라면 데이터베이스가 주는 도구로 뽑는다.

```bash
docker exec farm-db pg_dump -U farm farm > farm.sql
```

`pg_dump`는 지금 이 순간의 내용을 SQL로 적어 낸다. 앱이 쓰고 있는 동안에 돌려도 앞뒤가 맞는 한 시점의 것이 나온다. 뽑았으면 되살아나는지 본다. 새 볼륨을 붙인 빈 데이터베이스를 하나 띄워 거기에 넣는다.

```bash
docker run -d --name farm-check -e POSTGRES_USER=farm -e POSTGRES_PASSWORD=sprout \
  -v farm-check:/var/lib/postgresql postgres:18
until docker exec farm-check pg_isready -q -h 127.0.0.1 -U farm; do sleep 1; done
docker exec -i farm-check psql -q -o /dev/null -U farm < farm.sql
docker exec farm-check psql -U farm -c 'SELECT id, body FROM worklog'
```

```text
…
 id |      body
----+-----------------
  1 | 앞들 논 물 대기
  2 | 언덕 밭 콩 심기
(2 rows)
```

`docker exec`의 `-i`는 `farm.sql`을 컨테이너 안의 `psql`에 흘려 넣으려고 붙였다. 되살아나는 것까지 보았으니 `farm.sql`을 다른 컴퓨터로 옮겨 둔다. 같은 서버에 두면 서버와 함께 사라진다. 언제 얼마나 자주 뜰지, 뜬 다음의 변경까지 어떻게 되살리는지는 데이터베이스 스터디의 백업 이야기가 [이어 맡는다](/study/database/57-backup).

데이터베이스가 아닌 볼륨, 이를테면 손님이 올린 사진을 모아 둔 것은 파일을 그대로 묶으면 된다. 볼륨을 읽기 전용으로 붙인 작은 컨테이너가 묶어서 내 쪽으로 흘려보낸다.

```bash
docker run --rm -v photos:/data:ro alpine:3 tar czf - -C /data . > photos.tgz
docker run --rm -i -v photos2:/data alpine:3 tar xzf - -C /data < photos.tgz
```

첫 줄이 묶고, 둘째 줄이 새 볼륨에 푼다. 도는 데이터베이스의 볼륨에는 이 방법을 쓰지 않는다. `tar`가 파일을 차례로 읽는 동안에도 데이터베이스는 계속 고치고 있어서, 앞에서 읽은 파일과 뒤에서 읽은 파일의 때가 어긋난다. 꼭 이렇게 해야 한다면 컨테이너를 멈추고 묶는다.

## 5. 메모리에만 두기

남기는 이야기만 했지만, 남기지 말아야 할 것도 있다. 잠깐 쓰고 버릴 파일이나 디스크에 적히면 곤란한 값이 그렇다. 이런 것은 **tmpfs**에 둔다. 메모리를 폴더처럼 쓰게 해 주는 리눅스의 파일 시스템이다. 컨테이너를 띄울 때 경로와 크기를 준다.

```bash
docker run --rm --tmpfs /cache:size=16m alpine:3 \
  sh -c 'dd if=/dev/zero of=/cache/big bs=1M count=20; df -h /cache'
```

```text
dd: error writing '/cache/big': No space left on device
…
Filesystem                Size      Used Available Use% Mounted on
tmpfs                    16.0M     16.0M         0 100% /cache
```

20MB를 쓰려다 정해 둔 16MB에서 멈췄다. 크기를 꼭 적는 까닭이 있다. 여기에 쓴 만큼은 컨테이너가 쓴 메모리로 친다. `/cache`에 10MB짜리 파일을 하나 적고 컨테이너의 cgroup에서 `memory.current`를 읽어 보니, 0.8MB이던 것이 10.9MB로 올라 있었다. 크기를 정하지 않고 마음껏 쓰게 두면 3장에서 본 대로 메모리 한도를 넘겨 앱이 죽는다.

그 컨테이너를 다시 켜자 `/cache`는 비어 있었다. 쓰기 계층과 달리 멈추기만 해도 사라진다. 다만 서버의 메모리가 모자라 [스왑으로 밀려나면](https://docs.docker.com/engine/storage/tmpfs/) 디스크에 흔적이 남을 수 있다.

tmpfs는 컨테이너를 읽기 전용으로 잠글 때도 짝이 된다. `--read-only`를 붙이면 쓰기 계층에 아무것도 쓸 수 없어서, 앱이 뚫려도 안에 새 파일을 심기 어렵다. 대신 `/tmp`에 잠깐 쓰던 앱까지 막히므로 그 자리만 메모리로 열어 준다.

```bash
docker run -d --name farm-ro --read-only --tmpfs /tmp farm-api:1.0
```

farm-api는 이렇게 띄워도 그대로 답한다. 쿠버네티스에서 같은 잠금을 거는 법은 [45장](/study/kubernetes/45-pod-security)에 있다.

이제 컨테이너 안의 경로를 보고 그것이 실제로 어디에 적히는지 셋으로 가를 수 있다.

![컨테이너 안의 세 경로가 저마다 볼륨, 내 폴더, 메모리로 이어지는 모습](/images/study-kubernetes/08-three-places-light.png)
![컨테이너 안의 세 경로가 저마다 볼륨, 내 폴더, 메모리로 이어지는 모습](/images/study-kubernetes/08-three-places-dark.png)

그림에 없는 나머지 경로는 모두 쓰기 계층에 적히고 컨테이너와 함께 지워진다. 앱을 컨테이너에 넣을 때는 무엇을 쓰는지부터 적어 보고, 줄마다 어느 자리에 둘지 고르면 된다. 앱이 쌓는 것은 볼륨에, 사람이 고치는 것은 내 폴더에, 남으면 안 되는 것은 메모리에 둔다. 이 물음은 쿠버네티스에서도 똑같이 되풀이된다. 다만 앱이 다른 서버로 옮겨 다니기 시작하면 한 서버의 디스크에 묶인 볼륨으로는 모자라고, 그 답은 [39장](/study/kubernetes/39-k8s-volumes)과 [40장](/study/kubernetes/40-pv-pvc)에 있다.

다 보았으면 치운다. farm-db와 `farm-db` 볼륨은 9장에서 컴포즈로 새로 띄우니 함께 지워도 된다. 1절의 이름 없는 볼륨은 앞에서 찾은 이름을 하나씩 적어 지운다.

```bash
docker rm -f farm-api farm-db farm-old farm-dev farm-check farm-ro
docker volume rm farm-db farm-check
```

::: tip 핵심 정리
- 컨테이너가 쓴 것은 쓰기 계층에 쌓이고 `docker rm`과 함께 사라진다. 멈추고 켜는 것으로는 사라지지 않는다.
- 앱이 쌓는 데이터는 이름을 붙인 볼륨에 둔다. 컨테이너를 지우고 새로 만들어도 같은 볼륨을 붙이면 이어진다. `postgres:18`은 `/var/lib/postgresql`에 붙인다.
- 내가 고치는 파일은 바인드 마운트로, 되도록 `:ro`를 붙여 넣는다. `-v`는 경로가 틀려도 빈 폴더를 만들 뿐이라, 남겨 둘 명령에는 `--mount`를 쓴다.
- 붙인 폴더에 쓰지 못하면 폴더의 주인과 컨테이너 사용자의 번호를 견준다.
- 볼륨은 서버의 디스크에 있다. 데이터베이스는 `pg_dump`로 뽑아 다른 곳에 두고, 되살려 본다. `docker volume prune -a`는 이름 붙인 볼륨까지 지운다.
:::

## 문제로 확인하기

::: quiz 확인
`html` 폴더에 화면 파일을 두고 nginx를 띄웠는데 `403 Forbidden`이 나온다. 살펴보니 이렇다. 무슨 일이 생긴 것인가?

```text
NAMES   STATUS         PORTS
page    Up 4 seconds   0.0.0.0:8082->80/tcp, [::]:8082->80/tcp

"Source": "/home/sora/htm",
"Destination": "/usr/share/nginx/html",
```

1. nginx가 80번이 아닌 다른 포트에서 듣고 있다
2. 볼륨이 비어 있어 이미지의 파일이 베껴졌다
3. 읽기 전용으로 붙여서 nginx가 파일을 읽지 못한다
4. 없던 `htm` 폴더가 새로 생겨 빈 채로 붙었다

답: 4

폴더 이름은 `html`인데 `htm`으로 적었다. `-v`는 없는 경로를 빈 폴더로 만들어 붙이므로, nginx가 보는 화면 폴더가 비었다. 이미지에 있던 기본 화면도 가려져서 보여 줄 것이 없다는 `403`이 나온다.

이미지의 파일을 베껴 오는 것은 볼륨이 비어 있을 때의 일이고, 바인드 마운트는 가리기만 한다. 읽기 전용은 쓰기만 막을 뿐 읽는 데는 지장이 없다. 포트가 틀렸다면 `403`이라는 대답조차 오지 않는다.
:::

::: quiz 확인
소라가 `farm-db` 볼륨을 붙인 farm-db에 작업 기록 세 건을 넣었다. 그 뒤 컨테이너를 `docker stop`과 `docker rm`으로 치우고, 볼륨을 붙이는 줄을 `-v farm-bd:/var/lib/postgresql`로 적어 다시 띄웠다. 여기에 기록을 한 건 더 넣고 목록을 읽으면 몇 건이 나오는가?

답: 1 | 1건 | 한 건 | 하나 | 한건

볼륨의 이름이 `farm-bd`로 바뀌었다. 그런 볼륨이 없으니 도커가 새로 만들어 붙였고, 데이터베이스는 빈 자리에서 첫 준비부터 다시 했다. 그래서 새로 넣은 한 건만 보인다.

앞의 세 건은 `farm-db` 볼륨에 그대로 있다. 컨테이너를 지우고 이름을 바로 적어 다시 띄우면 돌아온다. 대신 `farm-bd`에 넣은 한 건은 따로 옮겨야 한다.
:::

::: quiz 확인
리눅스 서버에서 farm-api가 붙인 폴더에 로그를 쓰지 못한다. farm-api는 10001번 사용자로 돌고, 이 폴더에는 앞으로도 farm-api만 쓴다. root로 돌리지 않으면서 고치는 방법은 무엇인가?

```text
drwxr-xr-x 2 1000 1000 4096 Dec 28 11:38 /srv/farm/log

PermissionError: [Errno 13] Permission denied: '/log/access.log'
```

1. `-v /srv/farm/log:/log:ro`로 고쳐 붙인다
2. `sudo chown 10001 /srv/farm/log`로 폴더의 주인을 바꾼다
3. `-v` 대신 `--mount`로 적어 다시 띄운다
4. `docker volume create /srv/farm/log`로 먼저 만들어 둔다

답: 2

폴더의 주인은 1000번이고 다른 사람에게는 읽는 권한만 있다. 컨테이너의 10001번은 서버에서도 10001번이라 쓰지 못한다. 앱이 늘 쓰는 폴더이니 주인을 앱의 번호로 맞춘다.

`:ro`는 거꾸로 쓰기를 막는 표시다. `--mount`는 경로가 틀렸을 때 알려 줄 뿐 권한에는 손대지 않는다. 볼륨의 이름에는 `/`를 쓸 수 없어 마지막 명령은 오류가 난다.
:::

## 다음 챕터

[도커 컴포즈로 한꺼번에 띄우기](/study/kubernetes/09-compose)에서는 이 장에서 길어진 명령을 파일 하나로 옮긴다. 네트워크와 볼륨과 컨테이너 셋을 한 번에 띄우고, 데이터베이스가 준비될 때까지 앱을 기다리게 한다.
