---
title: "설치하고 첫 쿼리까지"
description: "MySQL과 PostgreSQL을 도커로 띄우고 모종 가게의 데이터를 넣어 첫 쿼리를 보낸다. 서버와 클라이언트는 무엇인지, 앱은 어떻게 접속하는지, 서버가 없는 SQLite는 언제 맞는지도 본다."
date: 2026-12-24
tags: [데이터베이스, MySQL, PostgreSQL, 도커]
prev: /study/database/01-why-database
next: /study/database/03-database-kinds
---

# 설치하고 첫 쿼리까지

## 면접 질문

::: details Q1. (기본) 브라우저, 앱 서버, DB 서버는 서로 어떤 관계인가?
서버는 부탁을 기다렸다가 답을 돌려주는 쪽이고, 클라이언트는 먼저 말을 거는 쪽이다. 브라우저는 앱 서버의 클라이언트이고, 앱 서버는 다시 DB 서버의 클라이언트다. 그래서 앱 서버는 상대에 따라 서버도 되고 클라이언트도 된다. 브라우저를 DB 서버에 바로 붙이지 않는 까닭은 둘이다. DB의 비밀번호를 손님에게 내줄 수 없고, 그 손님이 봐도 되는 것만 골라 묻는 일을 누군가 맡아야 한다.
:::

::: details Q2. (기본) 앱이 데이터베이스에 접속하려면 무엇이 필요한가?
드라이버와 접속 문자열과 계정이다. 드라이버는 그 DBMS가 알아듣는 규약으로 대신 말해 주는 라이브러리다. 접속 문자열에는 DBMS의 종류, 서버의 주소와 포트, 데이터베이스의 이름이 들어간다. `jdbc:mysql://localhost:3306/shop`이 그 예다. 자바는 어느 DBMS든 같은 코드로 부르도록 JDBC라는 약속을 두었다. 그래서 다른 DBMS로 바꿀 때도 드라이버와 접속 문자열과 계정을 갈아 끼우면 나머지 코드는 거의 그대로다.
:::

::: details Q3. (심화) 쿼리를 보낼 때마다 연결을 새로 맺으면 무엇이 문제인가?
연결을 맺는 일이 쿼리보다 훨씬 비싸다. 길을 트고, 암호화할 열쇠를 나누고, 비밀번호를 확인하고, 서버가 그 손님을 맡을 자리를 내는 일이 연결 한 번에 모두 들어 있다. 한 기계 안에서 재어도 번호로 한 행을 찾는 쿼리의 쉰 배쯤 걸린다. 그래서 앱은 연결을 몇 개 미리 맺어 두고 돌려 쓴다. 이것을 커넥션 풀이라고 한다.
:::

::: details Q4. (심화) MySQL에 넣은 한글이 앱에서 `ì–¸ë•ë†ì›`처럼 보인다. 무엇부터 확인하겠는가?
저장된 글자 수부터 센다. `CHAR_LENGTH`로 세어 네 글자짜리 이름이 12로 나오면 깨진 채 들어간 것이다. 데이터를 넣은 클라이언트가 문자 집합을 잘못 알렸을 때 이렇게 된다. UTF-8로 적힌 한글을 보내면서 서버에는 latin1이라고 알리면, 서버는 한글 한 글자를 엉뚱한 세 글자로 알고 저장한다. 오류가 나지 않고, 같은 설정의 창에서 다시 읽으면 멀쩡해 보여서 늦게 드러난다. 클라이언트가 UTF-8로 말하게 맞춘 다음 원본에서 다시 넣는다.
:::

::: details Q5. (심화) SQLite는 MySQL과 무엇이 다르고, 언제 고르는가?
SQLite에는 서버가 없다. 라이브러리로 앱 속에 들어가 파일 하나를 데이터베이스로 쓴다. 깔거나 켜 둘 것이 없어서 휴대폰 앱이나 데스크톱 프로그램처럼 한 기기에서 혼자 쓰는 데이터에 맞는다. 대신 쓰기는 한 번에 하나만 되고, 여러 컴퓨터가 네트워크 너머에서 함께 쓰기에는 맞지 않는다. 여럿이 같은 데이터를 고치는 서비스라면 MySQL이나 PostgreSQL처럼 서버가 있는 DBMS를 고른다.
:::

::: info 학습 목표
- 서버와 클라이언트를 구분하고, 브라우저와 앱 서버와 DB 서버의 관계를 설명할 수 있다.
- MySQL과 PostgreSQL을 컨테이너로 띄우고 SQL 파일을 넣을 수 있다.
- 첫 `SELECT`를 보내고, 돌아온 결과와 오류 메시지를 읽을 수 있다.
- 접속 문자열을 읽고, 앱이 데이터베이스에 접속해 답을 받는 과정을 설명할 수 있다.
- 서버가 없는 SQLite가 맞는 일을 고를 수 있다.
:::

::: tip 시작하기 전에
MySQL과 PostgreSQL을 도커로 띄운다. 도커가 처음이면 [쿠버네티스와 도커](/study/kubernetes/) 스터디의 2장에서 도커를 깔고 첫 컨테이너를 띄워 본 다음에 온다.
:::

6월의 어느 오후, 개발자가 MySQL을 깔았다고 알려 왔다. 소라는 엑셀처럼 창이 하나 뜰 줄 알았다. 그런데 화면에는 아무것도 없었다. 검은 터미널에 글자가 몇 줄 지나가더니 `ready for connections`라는 말을 남기고 그대로 멈췄다. 고장 난 줄 알았는데, 그것이 다 된 모습이라고 했다. 접속을 기다린다는 말이다.

그 기다리는 프로그램을 내 컴퓨터에도 띄워 보자. 모종 가게의 데이터를 넣고 처음으로 말을 걸어 보는 데까지 간다. 뒤의 장들도 여기서 넣은 데이터를 쓴다.

## 1. 기다리는 프로그램

엑셀은 열면 창이 뜨고 닫으면 끝난다. DBMS에는 창이 없다. 한번 켜 두면 뒤에서 계속 돌면서, 부탁이 오면 처리해 답을 돌려주고 다시 기다린다. 이렇게 기다렸다가 답하는 프로그램을 **서버**(server)라 하고, 먼저 말을 거는 프로그램을 **클라이언트**(client)라고 한다.

MySQL에는 이름이 비슷한 프로그램이 둘 들어 있다. `mysqld`는 서버이고 `mysql`은 클라이언트다. 뒤에 붙은 d는 뒤에서 조용히 도는 프로그램을 뜻하는 데몬(daemon)의 첫 글자다. PostgreSQL에서는 서버가 `postgres`, 클라이언트가 `psql`이다. 사람이 SQL을 치는 창은 클라이언트이고, 데이터를 쥐고 있는 것은 서버다. 그래서 창을 몇 번 열었다 닫아도 데이터에는 아무 일도 생기지 않는다.

![앱 서버와 송장 프로그램과 소라의 대화창이 클라이언트로서 MySQL 서버와 말을 주고받는 모습](/images/study-database/02-who-connects-light.png)
![앱 서버와 송장 프로그램과 소라의 대화창이 클라이언트로서 MySQL 서버와 말을 주고받는 모습](/images/study-database/02-who-connects-dark.png)

서버가 보기에는 말을 거는 쪽이 사람이든 프로그램이든 똑같은 클라이언트다. 소라가 여는 대화창도, 송장 프로그램도, 브라우저의 요청을 받아 처리하는 앱 서버도 저마다 접속해서 SQL을 보낸다. 앱 서버는 상대에 따라 자리가 바뀐다. 민지의 브라우저에게는 서버이지만 MySQL에게는 클라이언트다.

그림에는 민지의 브라우저에서 MySQL로 곧장 가는 화살표가 없다. MySQL에 접속하려면 비밀번호가 있어야 하는데, 그것을 브라우저에 내려보내면 누구나 꺼내 들고 남의 주문까지 읽고 고칠 수 있다. 그래서 비밀번호는 앱 서버만 알고, 민지가 봐도 되는 것만 골라 대신 묻는다.

접속할 때는 어느 컴퓨터의 어느 프로그램에게 말을 거는지 밝혀야 한다. 컴퓨터는 주소로 찾고, 그 안의 프로그램은 **포트**(port)라는 번호로 가린다. MySQL은 3306번에서, PostgreSQL은 5432번에서 기다린다. 이렇게 맺어진 길 하나를 연결(connection)이라고 한다.

## 2. 컨테이너로 띄우기

DBMS를 깔고 지우는 가장 손쉬운 방법은 도커다. 도커가 띄우는 컨테이너에는 프로그램과 그것이 도는 데 필요한 파일이 한 묶음으로 들어 있어서, 내 컴퓨터를 어지르지 않고 띄웠다가 통째로 지울 수 있다. 디스크를 3GB쯤 비워 두고 MySQL부터 띄운다. 윈도우라면 WSL의 터미널에서 친다.

```bash
docker run -d --name shop-mysql \
  -p 127.0.0.1:3306:3306 \
  -e MYSQL_ROOT_PASSWORD=study \
  -e MYSQL_DATABASE=shop \
  -e LANG=C.UTF-8 \
  mysql:8.4
```

`-d`는 뒤에서 돌리라는 뜻이고, `--name`은 뒤의 명령에서 부를 이름이다. 끝의 `mysql:8.4`는 띄울 프로그램과 판이다. 처음에는 이것을 내려받느라 시간이 걸린다. `-e`로 시작하는 세 줄은 처음 뜰 때 알려 줄 것을 적는다.

- `MYSQL_ROOT_PASSWORD`: 관리자 계정 `root`의 비밀번호
- `MYSQL_DATABASE`: 처음부터 만들어 둘 빈 데이터베이스의 이름
- `LANG`: 컨테이너 안의 프로그램이 쓸 글자. 빠뜨리면 한글이 깨지는데, 그 모습은 4절에서 본다

`-p` 줄은 포트를 잇는다. 내 컴퓨터의 3306번으로 온 접속을 컨테이너 안의 3306번으로 넘긴다. 맨 앞의 `127.0.0.1`은 이 컴퓨터에서 온 접속만 받겠다는 뜻이다. 빼면 [바깥에도 문이 열리는데](https://docs.docker.com/engine/network/port-publishing/), 비밀번호가 뻔한 연습용 서버를 그렇게 둘 수는 없다. 3306번을 벌써 쓰는 프로그램이 있다는 오류가 나면 `127.0.0.1:3307:3306`처럼 앞의 번호만 바꾼다.

명령은 금방 끝나지만 서버가 준비되기까지는 10초쯤 더 걸린다. 처음 한 번은 데이터를 담을 자리부터 만들기 때문이다. 다 되었는지는 서버가 남긴 기록에서 확인한다.

```bash
docker logs shop-mysql
```

```text
… [Server] /usr/sbin/mysqld: ready for connections. Version: '8.4.13'  socket: '/var/run/mysqld/mysqld.sock'  port: 3306  MySQL Community Server - GPL.
```

소라가 본 그 줄이다. 조금 위에 똑같은 말이 `port: 0`을 달고 먼저 나오는데, 자리를 만드느라 잠깐 띄운 서버가 남긴 것이니 지나친다. `port: 3306`이 보여야 끝난 것이다. 그보다 일찍 말을 걸면 `ERROR 2002`로 시작하는 오류가 돌아온다. 몇 초 뒤에 다시 치면 된다.

PostgreSQL도 같은 꼴로 띄운다. 이름과 포트만 다르고, 이쪽은 처음부터 한글을 알아듣게 되어 있어서 `LANG`을 적지 않는다.

```bash
docker run -d --name shop-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_PASSWORD=study \
  -e POSTGRES_DB=shop \
  postgres:18
```

컴퓨터를 껐다 켜면 두 컨테이너는 멈춰 있다. 다음에 이어서 할 때는 `docker start shop-mysql shop-postgres`로 깨운다. 넣어 둔 데이터는 그대로 남아 있다.

### 가장 새 판을 쓰지 않는 까닭

가장 새 판은 이 둘이 아니다. MySQL은 2026년 4월에 9.7이 나온 뒤로 판 번호를 [연도와 달로 매기기 시작해](https://dev.mysql.com/doc/refman/26.10/en/mysql-releases.html) 10월에는 26.10이 나왔고, PostgreSQL은 11월에 19가 나왔다. 그런데도 8.4와 18을 고른 것은, 회사에서 만나는 서버와 책이나 검색으로 만나는 글이 아직은 대개 이 언저리의 판일 것이기 때문이다. 낡은 판도 아니다. MySQL 8.4는 9.7과 마찬가지로 오래 고쳐 주기로 한 판(LTS)이라 [2029년 4월까지](https://endoflife.date/mysql), PostgreSQL 18은 [2030년 11월까지](https://www.postgresql.org/support/versioning/) 고쳐 준다. 여기서 배우는 것은 새 판에서도 거의 그대로 통하고, 결과가 달라지는 몇 자리에는 그때마다 새 판의 모습을 적어 둔다.

이미지 이름 뒤에 판을 꼭 적는 까닭도 여기에 있다. `mysql`이라고만 쓰면 그날 가장 새 판이 깔려서, 여기에 실은 결과와 어긋날 수 있다.

## 3. 모종 가게의 데이터 넣기

방금 만든 `shop`은 비어 있다. 모종 가게의 테이블과 데이터를 적어 둔 파일을 받아 여기에 넣는다.

```bash
curl -O https://hobeen-kim.github.io/files/study-database/shop-mysql.sql
docker exec -i shop-mysql mysql -uroot -pstudy shop < shop-mysql.sql
```

첫 줄은 파일을 받는다. 둘째 줄은 컨테이너 `shop-mysql` 안에 든 클라이언트 `mysql`을 불러, `root`로 접속해서 파일의 SQL을 데이터베이스 `shop`에 차례로 보낸다. 컨테이너의 것을 빌려 쓰므로 내 컴퓨터에 `mysql`을 따로 깔지 않아도 된다. `-i`는 `<`로 넘긴 파일이 컨테이너 안까지 들어가게 한다. `mysql` 뒤의 `-u`는 계정이고 `-p`는 비밀번호다. 포트를 잇던 도커의 `-p`와 글자만 같을 뿐이고, 비밀번호와 사이를 띄우지 않는다.

비밀번호를 명령에 적는 것은 안전하지 않다는 경고가 한 줄 나온다. 셸의 기록 같은 곳에 비밀번호가 남기 때문인데, 연습용이니 지나간다. 그 밖에 아무 말이 없으면 잘 들어간 것이다.

PostgreSQL에도 같은 데이터를 넣는다. 날짜와 시각을 담는 타입의 이름이 서로 달라서 파일이 따로 있다. 이쪽은 `INSERT 0 6`처럼 한 일을 하나씩 알려 준다. 끝의 6이 넣은 줄의 수이고, 앞의 0은 옛 기능이 남긴 자리라 [늘 0이다](https://www.postgresql.org/docs/18/sql-insert.html).

```bash
curl -O https://hobeen-kim.github.io/files/study-database/shop-postgres.sql
docker exec -i shop-postgres psql -U postgres shop < shop-postgres.sql
```

### 테이블 여섯 개

이제 `shop`에는 테이블이 여섯 개 있다. **테이블**(table)은 엑셀의 시트처럼 생겼다. 가로로 한 줄을 행(row)이라 하고, 이름이 붙은 세로줄 하나를 컬럼(column)이라고 한다. `member`의 행 하나가 회원 한 명이고, `orders`의 행 하나가 주문 한 건이다.

![회원, 주문, 담긴 상품, 상품, 직원, 부서 테이블의 컬럼과 서로를 가리키는 번호](/images/study-database/02-six-tables-light.png)
![회원, 주문, 담긴 상품, 상품, 직원, 부서 테이블의 컬럼과 서로를 가리키는 번호](/images/study-database/02-six-tables-dark.png)

1장의 주문서와 견주면 나눈 모양이 눈에 들어온다. 주문마다 되풀이해 적던 농장 이름과 지역은 `member`에 한 번만 있고, `orders`에는 회원의 번호 `member_id`만 남았다. 주문 하나에 상품이 여럿 담길 수 있어서, 무엇을 얼마에 몇 개 샀는지는 `order_item`에 한 행씩 따로 적는다. `staff`와 `dept`는 가게에서 일하는 사람들과 부서다. `staff`의 `manager_id`에는 윗사람의 번호를 적는데, 윗사람도 직원이라 화살표가 같은 테이블로 돌아온다. 번호로 서로를 가리키는 방법은 [6장](/study/database/06-keys)에서 자세히 본다.

주문 테이블만 이름이 `orders`로 복수인 것은 `order`가 SQL이 이미 쓰는 낱말이라서다. 말썽이던 전화번호는 아직 어디에도 없다. 파일마다 번호가 달랐으니, 손님에게 하나씩 확인한 다음에 넣기로 했다.

### 마음껏 고쳐 볼 자리

뒤에서는 테이블을 고치고 행을 지우는 연습도 한다. `shop`은 여러 장이 이어서 쓰니 처음 모습 그대로 두고, 데이터베이스를 하나 더 만들어 같은 파일을 넣는다. 이름은 `play`라고 하자.

```bash
docker exec -i shop-mysql mysql -uroot -pstudy -e 'CREATE DATABASE play'
docker exec -i shop-mysql mysql -uroot -pstudy play < shop-mysql.sql
```

`-e`는 대화창을 열지 않고 SQL 한 문장만 보내라는 옵션이고, `psql`에서는 `-c`가 같은 일을 한다. 뒤에서 연습용 데이터베이스를 새로 만들어 쓰라고 하면 이 두 줄에서 이름만 바꿔 치면 된다. 정말 처음으로 돌아가고 싶으면 `docker rm -f -v shop-mysql`로 컨테이너를 데이터까지 지우고, 띄우는 명령부터 다시 치면 된다. 1분이면 끝난다.

### 몇 해 뒤의 큰 가게

회원 여섯에 주문 열셋이면 무엇을 부탁해도 눈 깜짝할 사이에 답이 온다. 느려지는 까닭을 배우려면 데이터가 많아야 한다. 그래서 몇 해 뒤 회원 30만 명에 주문 100만 건으로 자란 가게를 하나 더 만들어 두었다. 이름은 `shop_big`이다.

::: tabs

@tab MySQL

```bash
curl -O https://hobeen-kim.github.io/files/study-database/shop-big-mysql.sql
docker exec -i shop-mysql mysql -uroot -pstudy -e 'CREATE DATABASE shop_big'
docker exec -i shop-mysql mysql -uroot -pstudy shop_big < shop-big-mysql.sql
```

@tab PostgreSQL

```bash
curl -O https://hobeen-kim.github.io/files/study-database/shop-big-postgres.sql
docker exec -i shop-postgres psql -U postgres -c 'CREATE DATABASE shop_big'
docker exec -i shop-postgres psql -U postgres shop_big < shop-big-postgres.sql
```

:::

주문 100만 건을 넣는 파일인데 크기는 3KB뿐이다. 데이터를 적어 둔 것이 아니라, 정해진 셈으로 데이터를 만들어 내는 SQL이 적혀 있어서다. 그 셈을 하느라 MySQL은 11초, PostgreSQL은 14초를 일했고, 저마다 250MB쯤 자리를 차지했다. 큰 가게는 33장부터 본격적으로 쓴다. 그 앞에서는 시간을 재어 볼 때만 잠깐 꺼내니, 지금 넣지 않아도 된다.

방금 적은 시간은 애플 실리콘 맥에 띄운 리눅스 가상 머신에서 쟀다. CPU가 4개, 메모리가 4GB다. 앞으로 나오는 시간도 모두 이 기계의 것이다. 다른 컴퓨터에서는 다른 값이 나오고, 같은 컴퓨터라도 바쁠 때는 몇 배씩 늘어난다. 그러니 몇 초인지보다 고치기 전과 뒤가 몇 배 차이인지를 본다.

## 4. 첫 SELECT

이제 말을 걸어 볼 차례다. 파일을 넘기지 않고 같은 명령을 치면 대화창이 열린다.

```bash
docker exec -it shop-mysql mysql -uroot -pstudy shop
```

`-i`에 붙은 `t`는 터미널을 이어 달라는 뜻이다. 인사말이 지나가고 `mysql>`이 나오면 접속된 것이다. 서버에게 자기 판부터 물어본다.

```text
mysql> SELECT VERSION();
+-----------+
| VERSION() |
+-----------+
| 8.4.13    |
+-----------+
1 row in set (0.01 sec)
```

답은 늘 이런 표로 온다. 첫 줄은 컬럼의 이름이고 그 아래가 내용이다. 맨 끝에는 몇 행이 나왔고 얼마나 걸렸는지가 적힌다. 판의 마지막 자리는 오류를 고칠 때마다 오르므로, 13보다 큰 수가 나와도 괜찮다.

이렇게 SQL로 적어 보내는 부탁 하나를 **쿼리**(query)라고 한다. 정보처리기사에서는 질의라고도 부른다.

첫 쿼리에 답을 받았으니 이번에는 가게의 회원을 만나 보자.

```sql
SELECT *
FROM member;
```

여섯 행이 나왔다. 컬럼은 모두 다섯인데, 가입한 날을 적은 `joined_on`은 넓어서 여기서는 뺐다.

| id | name | region | email |
|---:|---|---|---|
| 1041 | 언덕농원 | 강원 | hill@customer.example |
| 1042 | 민지네 농장 | 전북 | minji@customer.example |
| 1043 | 초록영농조합 | 충남 | order@green-coop.example |
| 1044 | 햇살농협 | 경남 | buy@sunny-coop.example |
| 1045 | 들꽃마을 | 전북 | NULL |
| 1046 | 바람골농장 | NULL | wind@customer.example |

`SELECT` 뒤에는 보고 싶은 컬럼을 적는데, 별표(`*`)는 모든 컬럼을 달라는 뜻이다. `FROM` 뒤에는 읽을 테이블을 적는다. 끝의 세미콜론(`;`)은 문장이 여기서 끝난다는 표시다. 모종 가게의 회원은 이 여섯이 전부이고, 앞으로 내내 만나게 된다.

들꽃마을의 이메일과 바람골농장의 지역에 적힌 `NULL`은 글자가 아니라 값이 없다는 표시다. 들꽃마을은 이메일이 없고, 바람골농장은 가입할 때 지역을 적지 않았다. 이 빈자리가 생각보다 말썽을 많이 부려서 [12장](/study/database/12-null)이 따로 다룬다.

별표 자리에 컬럼의 이름을 적으면 그것만 나온다. `SELECT name, joined_on FROM member;`를 보내면 이름과 가입한 날만 온다. 가장 오래된 손님인 민지네 농장이 언덕농원보다 늦게 가입한 것으로 나온다. 몇 해 전부터 전화로 주문해 왔지만, 새싹농장 사이트에 회원으로 가입한 것은 올해 초였기 때문이다.

### 잘못 쳤을 때

엔터를 눌렀는데 답 대신 `->`가 나오면 세미콜론을 빠뜨린 것이다. 대화창은 문장이 아직 끝나지 않은 줄 알고 다음 줄을 기다린다. `;`만 치고 엔터를 누르면 그제야 서버로 보낸다.

이름을 잘못 적으면 오류가 돌아온다.

```text
mysql> SELECT * FROM members;
ERROR 1146 (42S02): Table 'shop.members' doesn't exist
```

`shop`에 `members`라는 테이블은 없다는 말이다. 이름 끝에 s를 하나 더 붙였다. 오류가 나도 서버는 멀쩡하고 데이터도 그대로다. 무엇이 걸렸는지 한 문장으로 적혀 오니, 겁내지 말고 끝까지 읽는다.

다 보았으면 `exit`를 쳐서 대화창을 닫는다. 창만 닫힐 뿐 서버는 계속 돈다. PostgreSQL의 대화창은 `docker exec -it shop-postgres psql -U postgres shop`으로 열고 `\q`로 닫는다. `psql`은 NULL을 그냥 빈칸으로 보여 주므로, 가려 보고 싶으면 `\pset null NULL`을 한 번 쳐 둔다.

### 한글이 조용히 깨지는 자리

컨테이너를 띄울 때 `LANG=C.UTF-8`을 빠뜨렸다면 어떻게 될까. 그 답은 글자가 오가는 방식에 있다. 컴퓨터는 글자를 바이트로 바꿔 주고받는데, 어느 글자를 어떤 바이트로 적을지 정한 약속을 문자 집합이라고 한다([8장](/study/database/08-number-text-types)). 클라이언트 `mysql`은 어느 문자 집합으로 말할지를 [운영체제의 언어 설정에서 알아낸다](https://dev.mysql.com/doc/refman/8.4/en/charset-connection.html). 그런데 컨테이너 안에는 그 설정이 비어 있다. 그러면 `mysql`은 latin1이라는 옛 문자 집합으로 말하겠다고 서버에 알린다. 한글이 없고, 한 바이트가 곧 한 글자인 약속이다.

그래 놓고 실제로 보내는 것은 실습 파일의 한글이다. 파일은 UTF-8이라는 문자 집합으로 적혀 있어서 한글 한 글자가 세 바이트다. 서버는 들은 대로 한 바이트를 한 글자로 읽는다. 그래서 '언덕농원' 네 글자가 엉뚱한 열두 글자로 저장된다.

고약한 것은 오류가 나지 않는다는 점이다. 같은 창에서 다시 읽으면 열두 글자가 도로 열두 바이트로 바뀌어 멀쩡한 이름으로 보인다. 앱에서 읽을 때에야 `ì–¸ë•ë†ì›` 같은 글자로 드러난다. 대화창에 한글을 쳤는데 글자가 사라지고 빈칸만 남는 것도 같은 까닭이다.

깨졌는지는 글자 수를 세어 보면 안다.

```sql
SELECT CHAR_LENGTH(name)
FROM member
WHERE id = 1041;
```

번호가 1041인 회원의 이름이 몇 글자인지 묻는 쿼리다. 답이 4면 제대로 들어간 것이다. 12가 나오면 컨테이너를 지우고 `LANG`을 넣어 다시 띄운다.

## 5. 앱은 어떻게 접속하나

대화창은 사람이 쓰는 클라이언트다. 모종 가게 사이트의 앱 서버도 하는 일은 같다. 접속해서 SQL을 보내고 답을 받는다. 다만 서버와 주고받는 말의 규약은 DBMS마다 달라서, 앱이 그것을 직접 말하지는 않는다. 대신 말해 주는 라이브러리를 **드라이버**(driver)라고 한다. 자바는 어느 DBMS의 드라이버든 같은 코드로 부르도록 약속을 정해 두었고, 그 약속의 이름이 JDBC(Java Database Connectivity)다.

```java
import java.sql.DriverManager;

public class FirstQuery {
  public static void main(String[] args) throws Exception {
    String url = "jdbc:mysql://localhost:3306/shop";
    try (var con = DriverManager.getConnection(url, "root", "study");
         var stmt = con.createStatement();
         var rs = stmt.executeQuery("SELECT id, name FROM member")) {
      while (rs.next()) {
        System.out.println(rs.getInt("id") + " " + rs.getString("name"));
      }
    }
  }
}
```

하는 일은 셋이다. `getConnection`으로 연결을 맺고, `executeQuery`로 쿼리를 보내고, `rs.next()`로 돌아온 행을 하나씩 넘기며 읽는다. 대화창에서 손으로 하던 일을 코드로 옮긴 것이다.

`url`에 적은 것을 접속 문자열(connection string)이라고 한다. `jdbc:mysql:`은 어느 드라이버를 쓸지, `localhost:3306`은 어느 컴퓨터의 몇 번 포트인지, `shop`은 어느 데이터베이스인지를 알린다. PostgreSQL에 붙이려면 이것을 `jdbc:postgresql://localhost:5432/shop`으로 바꾸고 계정을 `postgres`로 적는다. 나머지 코드는 한 글자도 고치지 않는다.

돌려 보려면 드라이버 파일이 있어야 한다. 자바 11부터는 소스 파일을 컴파일하지 않고 바로 돌릴 수 있다.

```bash
curl -O https://repo1.maven.org/maven2/com/mysql/mysql-connector-j/26.10.0/mysql-connector-j-26.10.0.jar
java -cp mysql-connector-j-26.10.0.jar FirstQuery.java
```

`1041 언덕농원`부터 `1046 바람골농장`까지 여섯 줄이 찍힌다. 드라이버의 26.10도 2절에서 본 대로 연도와 달로 매긴 번호다. 서버와 번호가 달라도 괜찮다. 이 드라이버는 [MySQL 8.4부터 그 위의 판](https://dev.mysql.com/doc/connector-j/en/connector-j-versions.html)에 모두 맞는다.

![터미널은 컨테이너 안의 mysql을 거치고, 자바 프로그램은 열어 둔 3306번 포트를 거쳐 mysqld에 닿는 두 길](/images/study-database/02-container-port-light.png)
![터미널은 컨테이너 안의 mysql을 거치고, 자바 프로그램은 열어 둔 3306번 포트를 거쳐 mysqld에 닿는 두 길](/images/study-database/02-container-port-dark.png)

같은 서버에 닿는 길이 둘이었다. 1번은 `docker exec`로 컨테이너 안에 들어가 거기 있는 `mysql`을 쓰는 길이다. 2번은 컨테이너 밖에서 도는 자바 프로그램이 2절에서 `-p`로 열어 둔 포트를 지나는 길이다. 앱은 대개 2번으로 들어온다. 포트를 잇지 않고 띄운 컨테이너라면 대화창은 열려도 앱은 접속하지 못한다.

### 연결은 비싸다

코드에서 가장 비싼 줄은 쿼리가 아니라 연결을 맺는 줄이다. 같은 기계 안에서 재어 보니 연결 한 번에 4밀리초, 번호로 회원 하나를 찾는 쿼리 한 번에 0.08밀리초가 걸렸다. 쉰 배 차이다. 연결 한 번에는 길을 트고, 암호화할 열쇠를 나누고, 비밀번호를 맞춰 보고, 서버가 이 손님을 맡을 자리를 내는 일이 모두 들어 있다. 그래서 앱은 연결을 몇 개 미리 맺어 두고 돌려 쓴다. 그렇게 모아 둔 연결을 커넥션 풀(connection pool)이라고 하고, [54장](/study/database/54-connection-pool)에서 다룬다.

코드가 `root`로 접속한 것은 연습이라서다. 실제 앱에는 꼭 필요한 권한만 가진 계정을 따로 만들어 주고([59장](/study/database/59-accounts-privileges)), 비밀번호도 코드에 적지 않는다.

## 6. 서버가 없는 데이터베이스

산골의 밭에서는 휴대폰이 자주 끊긴다. 그래서 배송 담당의 휴대폰 앱은 오늘 보낼 목록을 휴대폰 안에 담아 두어야 한다. 1장에서 `배송.xlsx`가 하던 일이다. 그렇다고 휴대폰마다 MySQL 서버를 띄울 수는 없다. 이런 자리에 쓰는 것이 SQLite다.

SQLite에는 서버가 없다. 라이브러리로 앱 속에 들어가서 파일 하나를 열어 데이터베이스로 쓴다. 포트도 비밀번호도 없고, 깔거나 켜 둘 것도 없다. 그러면서도 묻는 말은 그대로 SQL이다.

![여러 클라이언트가 말을 거는 MySQL 서버와, 휴대폰 앱 속에서 파일 shop.db를 여는 SQLite](/images/study-database/02-server-or-file-light.png)
![여러 클라이언트가 말을 거는 MySQL 서버와, 휴대폰 앱 속에서 파일 shop.db를 여는 SQLite](/images/study-database/02-server-or-file-dark.png)

맥에는 `sqlite3`가 이미 깔려 있어서 바로 해 볼 수 있다. 3절에서 받은 MySQL용 파일이 고치지 않아도 그대로 들어간다.

```bash
sqlite3 shop.db < shop-mysql.sql
sqlite3 shop.db 'SELECT name FROM member WHERE id = 1042;'
```

민지네 농장이라는 답이 나온다. 여섯 테이블이 통째로 `shop.db`라는 57KB짜리 파일 하나에 들어갔다. 이 파일을 복사하면 데이터베이스를 복사한 것이 된다.

안드로이드와 아이폰, 크롬과 사파리가 모두 SQLite를 품고 있다. 만든 이들은 다른 데이터베이스를 모두 합친 것보다 [더 많이 쓰일 것](https://www.sqlite.org/mostdeployed.html)이라고 말한다. 대신 맡길 수 없는 일이 있다. 쓰기는 한 번에 하나만 된다. 서로 다른 행을 고치더라도 한쪽이 끝나기를 기다려야 한다. 여러 컴퓨터가 네트워크 너머에서 파일 하나를 함께 여는 것도 맞지 않는다. [공식 문서](https://www.sqlite.org/whentouse.html)도 그럴 때는 서버가 있는 DBMS를 쓰라고 권한다.

그러니 고를 때 물을 것은 하나다. 이 데이터를 한 기기에서 혼자 쓰는가, 여럿이 함께 쓰는가. 배송 담당의 휴대폰에 든 오늘 목록은 앞의 것이고, 모종 가게의 주문은 뒤의 것이다.

::: tip 핵심 정리
- DBMS는 창이 없는 서버다. 정해진 포트에서 기다리다가 클라이언트가 보낸 쿼리에 답한다.
- 대화창도, 송장 프로그램도, 앱 서버도 DB 서버에게는 모두 클라이언트다. 브라우저는 앱 서버까지만 간다.
- MySQL 컨테이너에는 `LANG=C.UTF-8`을 준다. 빠뜨리면 한글이 오류도 없이 깨져 들어간다.
- `SELECT`에 컬럼을, `FROM`에 테이블을 적고 세미콜론으로 끝낸다. NULL은 값이 없다는 표시다.
- 앱은 드라이버와 접속 문자열로 접속한다. 연결을 맺는 일은 쿼리보다 훨씬 비싸서, 맺어 둔 것을 돌려 쓴다.
- 한 기기에서 혼자 쓰는 데이터라면 서버 없이 파일 하나로 되는 SQLite가 맞다.
:::

## 문제로 확인하기

::: quiz 확인
내 컴퓨터의 3306번을 다른 프로그램이 쓰고 있어서 MySQL 컨테이너를 이렇게 띄웠다.

```bash
docker run -d --name shop-mysql \
  -p 127.0.0.1:3307:3306 \
  -e MYSQL_ROOT_PASSWORD=study \
  -e MYSQL_DATABASE=shop \
  -e LANG=C.UTF-8 \
  mysql:8.4
```

같은 컴퓨터에서 도는 자바 프로그램이 접속하려고 한다. 접속 문자열 `jdbc:mysql://localhost:____/shop`의 빈칸에 들어갈 번호는?

답: 3307 | 3307번

`-p`의 두 번호 가운데 앞의 것이 내 컴퓨터의 포트이고, 뒤의 것이 컨테이너 안에서 `mysqld`가 기다리는 포트다. 자바 프로그램은 컨테이너 밖에 있으니 내 컴퓨터의 3307번을 두드려야 한다.

3306을 적으면 엉뚱하게도 그 번호를 먼저 쓰고 있던 다른 프로그램에 말을 걸게 된다. `docker exec`로 여는 대화창은 컨테이너 안에서 바로 접속하므로, 포트를 바꿔도 명령을 고칠 것이 없다.
:::

::: quiz 확인
`LANG`을 적지 않고 띄운 MySQL 컨테이너에 실습 파일을 넣었다. 오류는 없었다. 같은 방법으로 대화창을 열어 `SELECT name FROM member;`를 보내니 농장 이름이 모두 제대로 보인다. 맞는 판단은?

1. 이름이 제대로 보이니 데이터도 제대로 들어간 것이다
2. 깨진 채 들어갔을 수 있으니 `CHAR_LENGTH(name)`으로 글자 수를 세어 본다
3. 앞으로 앱에서만 읽으면 되니 그대로 두어도 된다
4. PostgreSQL 컨테이너에도 `LANG`을 주고 다시 띄워야 한다

답: 2

넣을 때와 읽을 때 같은 잘못을 거꾸로 되풀이하면 화면에는 멀쩡한 이름이 나온다. 그래서 눈으로 보아서는 가려낼 수 없고, 글자 수를 세어야 한다. '언덕농원'이 4가 아니라 12로 나오면 깨진 것이다.

3번은 거꾸로다. 문자 집합을 제대로 알리는 앱에서 읽을 때 비로소 깨진 글자가 보인다. 4번의 PostgreSQL은 이미지가 처음부터 한글을 알아듣게 되어 있어 상관이 없다.
:::

::: quiz 확인
다음 가운데 SQLite를 고르기에 가장 알맞은 것은?

1. 지점 다섯 곳의 계산대가 본사 서버의 재고를 함께 고친다
2. 앱 서버 세 대가 손님의 주문을 쉴 새 없이 넣는다
3. 예매가 열리면 수천 명이 한꺼번에 좌석을 잡는다
4. 비행기 안에서도 열리는 여행 앱이 내 일정을 휴대폰에 담아 둔다

답: 4

일정은 그 휴대폰의 앱 하나만 읽고 쓴다. 네트워크가 없어도 되고 서버를 돌볼 사람도 필요 없으니, 앱 속에 들어가 파일 하나를 여는 SQLite가 맞는다.

나머지 셋은 모두 여럿이 한곳의 데이터를 함께 고치는 일이다. 1번은 네트워크 너머의 여러 컴퓨터가 함께 쓰고, 2번과 3번은 쓰기가 한꺼번에 몰린다. 쓰기를 한 번에 하나씩만 받는 SQLite에서는 모두 줄을 서게 된다.
:::

## 다음 챕터

[데이터베이스의 종류](/study/database/03-database-kinds)에서는 테이블에 담기 어색한 데이터를 만나, MySQL과 PostgreSQL 말고 어떤 데이터베이스가 있는지 둘러본다.
