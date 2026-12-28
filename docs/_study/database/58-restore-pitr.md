---
title: "되살리기: 어제 오후 3시로"
description: "오후 3시 10분에 비워진 회원 테이블을 새벽의 백업과 그 뒤의 바이너리 로그로 되살린다. 사고가 난 자리를 로그에서 찾아 그 바로 앞에서 멈추고, 잃은 행만 옮기고, 연습하며 시간을 잰다."
date: 2026-12-24
tags: [데이터베이스, 시점복구, PITR, 바이너리로그, 백업]
prev: /study/database/57-backup
next: /study/database/59-accounts-privileges
---

# 되살리기: 어제 오후 3시로

## 면접 질문

::: details Q1. (기본) 시점 복구란 무엇이고 무엇이 있어야 하는가?
지난 어느 순간의 모습으로 데이터베이스를 되살리는 일이다. 그 순간보다 먼저 뜬 백업과, 백업 뒤에 바뀐 것을 빠짐없이 적은 로그가 있어야 한다.

백업을 되살린 다음 로그에 적힌 변경을 차례로 다시 하다가 원하는 순간에서 멈춘다. 백업이 로그의 어느 자리에서 뜬 것인지도 알아야 이어 붙일 수 있다.
:::

::: details Q2. (기본) 오후 3시에 누가 회원을 모두 지웠다. 새벽 4시의 백업이 있다면 어떻게 하겠는가?
앱의 쓰기를 멈추고, 지금 상태와 바이너리 로그를 먼저 떠 둔다. 그다음 다른 서버에 새벽 백업을 되살리고, 지운 문장 바로 앞까지 로그를 따라가게 한다.

거기서 회원의 행만 꺼내 원래 서버로 옮긴다. 원래 서버를 통째로 되돌리면 새벽 뒤에 들어온 주문까지 사라진다.
:::

::: details Q3. (심화) MySQL에서 사고가 난 문장 바로 앞에서 멈추려면 어떻게 하는가?
바이너리 로그에서 그 트랜잭션이 시작되는 자리를 찾아, 거기까지만 다시 하게 한다.

되살린 서버를 원래 서버의 레플리카로 붙이고 `START REPLICA UNTIL`에 그 자리를 적거나, `mysqlbinlog`에 `--stop-position`으로 적어 풀어 넣는다. 시각으로 자르지 않는다. 같은 1초 안에 다른 주문이 있을 수 있어서, 시각은 자리를 찾을 때만 쓴다.
:::

::: details Q4. (심화) PostgreSQL에서 pg_dump로 뜬 백업에 WAL을 이어 붙일 수 있는가?
없다. WAL에는 몇 번 페이지의 어디가 바뀌었는지가 적혀 있는데, 덤프를 다시 넣으면 행이 다른 페이지에 놓인다.

그래서 시점 복구를 하려면 `pg_basebackup`처럼 파일째 뜬 물리 백업이 있어야 하고, 그 뒤의 WAL을 `archive_command`로 모아 두어야 한다.
:::

::: details Q5. (기본) 백업이 제대로 되고 있는지 어떻게 확인하는가?
되살려 본다. 파일이 있다는 것과 되살아난다는 것은 다르다.

정기적으로 빈 서버에 되살려 행의 수와 마지막 주문의 시각을 맞춰 보고, 처음부터 끝까지 걸린 시간을 잰다. 그 시간이 정해 둔 RTO 안에 드는지도 이때 알게 된다.
:::

::: info 학습 목표
- 백업과 로그로 원하는 시점의 데이터베이스를 만드는 원리를 설명할 수 있다.
- 바이너리 로그에서 사고가 난 트랜잭션을 찾아 멈출 자리를 고를 수 있다.
- 빈 서버에 되살려 사고 바로 앞까지 따라가게 하고, 잃은 행만 원래 서버로 옮길 수 있다.
- 되살리기를 연습하며 걸리는 시간을 재고, 전체 백업의 주기를 셈할 수 있다.
:::

::: tip 시작하기 전에
덤프를 뜨는 옵션과 RPO, RTO는 [57장](/study/database/57-backup)에, 레플리카가 로그를 따라 하는 과정은 [55장](/study/database/55-replication)에 있다.
:::

오후 3시 10분이 조금 지나자 전화가 잇달아 울렸다. 로그인이 되지 않는다는 것이다. 소라는 회원부터 세어 보았다. 30만이 나와야 할 자리에 0이 나왔다. 레플리카에서도 0이었다.

[10장](/study/database/10-constraints)에서 본 외래 키가 막았어야 하는 일이다. 주문이 가리키고 있는 회원은 지울 수 없다. 그런데 문장이 들어온 창은 외래 키 검사를 꺼 둔 채였다. 연습용 데이터베이스를 비울 때 흔히 하는 대로 한 것인데, 그 창이 붙어 있던 곳은 진짜 가게였다.

```sql
SET foreign_key_checks = 0;
DELETE FROM member;
```

누가 보냈는지는 알 수 없었다. 서버의 기록에는 `root`라고만 남아 있었다. 범인을 찾는 일은 나중이고, 먼저 회원을 되찾아야 한다. 다행히 백업 서버에는 오늘 새벽 4시의 덤프가 있다.

## 1. 새벽으로는 돌아갈 수 없다

덤프를 그대로 넣으면 가게는 새벽 4시로 돌아간다. 새벽부터 사고까지는 열한 시간이다. 그동안 들어온 주문이 650건쯤 되는데, 이것을 모두 없던 일로 할 수는 없다.

회원 테이블만 새벽의 것으로 바꾸면 어떨까? 주문은 남는다. 그런데 오늘 가입한 회원은 새벽의 백업에 없다. 그 가운데 벌써 주문까지 한 사람이 있다면, 그 주문은 없는 회원을 가리키게 된다. 오늘 이메일을 고친 회원은 옛 이메일로 돌아가 로그인이 되지 않는다.

![새벽 4시의 백업 뒤로 가입, 이메일 고치기, 주문이 이어지다 오후 3시 10분에 회원이 비워진 하루와, 그 하루를 모두 적은 바이너리 로그](/images/study-database/58-eleven-hours-light.png)
![새벽 4시의 백업 뒤로 가입, 이메일 고치기, 주문이 이어지다 오후 3시 10분에 회원이 비워진 하루와, 그 하루를 모두 적은 바이너리 로그](/images/study-database/58-eleven-hours-dark.png)

필요한 것은 새벽 4시의 회원이 아니라 오후 3시 9분의 회원이다. 그 순간을 떠 둔 백업은 없다. 하지만 새벽부터 무엇이 어떻게 바뀌었는지는 한 줄도 빠짐없이 적혀 있다. 그림의 아래쪽에 놓인 바이너리 로그다.

## 2. 백업에 로그를 이어 붙이면

55장의 레플리카는 [46장](/study/database/46-log-recovery)에서 본 로그의 성질에 기댔다. 출발한 모습과 따라 한 로그가 같으면 닿는 모습도 같다. 되살릴 때도 이 성질을 쓴다. 새벽의 덤프를 빈 서버에 넣으면 새벽 4시의 가게가 되고, 거기서부터 로그를 따라 하면 4시 1분, 4시 2분의 가게가 차례로 만들어진다. 따라 하다가 멈추면 멈춘 순간의 가게가 남는다. 사고 바로 앞에서 멈추면 된다.

이렇게 지난 어느 순간의 모습으로 되살리는 일을 **시점 복구**(Point-in-Time Recovery, PITR)라고 한다. [15장](/study/database/15-dml)에서 틀리게 고친 재고를 어제저녁의 기록으로 되돌린 다음, 오늘 아침에 들어온 200판을 다시 더했다. 그 두 걸음을 데이터베이스 전체에 하는 것이다.

맞물려야 할 것이 셋이다. 되돌아갈 순간보다 먼저 뜬 백업이 있어야 하고, 그 뒤의 로그가 하나도 빠지지 않아야 한다. 그리고 백업이 로그의 어느 자리에서 뜬 것인지 알아야 한다. 겹치면 이미 있는 주문을 또 넣으려다 오류로 멈추고, 건너뛰면 그만큼 비기 때문이다. 57장에서 `--source-data=2`를 붙인 까닭이 이 셋째다.

### PostgreSQL의 짝은 다르다

PostgreSQL에서는 WAL이 이 일을 하는데, 짝이 되는 백업이 다르다. `pg_dump`로 뜬 것에는 [WAL을 이어 붙일 수 없다](https://www.postgresql.org/docs/18/continuous-archiving.html). WAL에는 몇 번 페이지의 어디가 바뀌었는지가 적혀 있는데, 덤프를 다시 넣으면 행이 전과 다른 페이지에 놓이기 때문이다. MySQL의 바이너리 로그에는 어느 행이 바뀌었는지가 적혀 있어서 덤프에도 붙는다.

그래서 시점 복구를 하려면 파일째 떠 두는 `pg_basebackup`을 쓰고, 그 뒤의 WAL을 다른 곳에 모아 둔다. 평소의 서버에는 이렇게 적어 둔다.

```text
archive_mode = on
archive_command = 'test ! -f /archive/%f && cp %p /archive/%f'
archive_timeout = 60
```

`%p`는 서버가 WAL의 조각을 둔 자리이고 `%f`는 그 조각의 이름이다. 앞의 `test`는 같은 이름이 이미 있으면 [덮어쓰지 않게](https://www.postgresql.org/docs/18/continuous-archiving.html#BACKUP-ARCHIVING-WAL) 막는다. WAL은 16MB짜리 조각이 다 차야 옮겨진다. 주문이 뜸한 가게에서는 몇 시간이 걸릴 수 있어서, 1분이 지나면 덜 찼어도 옮기라고 `archive_timeout`을 적는다. 되살릴 때는 떠 둔 파일을 새 폴더에 놓고, 조각을 어디서 가져올지와 어디까지 갈지를 적는다. 모아 둔 곳에서 서버로 가져오는 것이라 `%f`와 `%p`의 차례가 뒤바뀐다. 날짜는 3절에서 따라 할 사고에 맞췄다.

```text
restore_command = 'cp /archive/%f %p'
recovery_target_time = '2026-12-24 15:09:00+09'
```

`recovery.signal`이라는 빈 파일을 하나 만들고 켜면, 서버는 WAL을 그 시각까지 따라 한 다음 멈춰서 기다린다. 읽어 보고 맞으면 `SELECT pg_wal_replay_resume();`으로 쓰기를 연다.

## 3. 한 걸음씩 되살리기

회원 30만 명으로는 무엇이 돌아왔는지 눈으로 볼 수 없으니, 작은 가게에서 똑같은 사고를 내고 되살려 본다. 45장부터 쓰던 `practice`를 그대로 쓴다.

### 새벽의 백업과 그날 있었던 일

새벽 4시가 되었다 치고 덤프를 뜬다. 덤프에 적힌 로그의 자리도 확인해 둔다.

```bash
docker exec shop-mysql mysqldump -uroot -pstudy \
  --single-transaction --routines --events --source-data=2 \
  practice > practice.sql

grep 'CHANGE REPLICATION' practice.sql
```

```text
-- CHANGE REPLICATION SOURCE TO SOURCE_LOG_FILE='binlog.000002', SOURCE_LOG_POS=158;
```

파일의 이름과 숫자는 서버마다 다르다. 뒤에서는 자기 덤프에 적힌 것을 쓴다. 이제 하루가 지나간다. 달빛농원이 새로 가입하고, 이메일이 없던 들꽃마을이 이메일을 알려 주고, 달빛농원이 퇴비 열 포대를 주문한다.

```sql
INSERT INTO member (id, name, region, email, joined_on)
VALUES (1047, '달빛농원', '제주', 'moon@customer.example', '2026-12-24');

UPDATE member
SET email = 'flower@customer.example'
WHERE id = 1045;

START TRANSACTION;
UPDATE product SET stock = stock - 10 WHERE id = 5;
INSERT INTO orders (id, member_id, ordered_at, status)
VALUES (20419, 1047, '2026-12-24 14:20:00', 'paid');
INSERT INTO order_item (order_id, product_id, qty, price)
VALUES (20419, 5, 10, 4500);
COMMIT;
```

그리고 사고가 난다. 대화창을 하나 새로 열어 맨 앞에서 본 두 문장을 친다. 외래 키 검사를 끈 것은 그 창에만 남으니, 치고 나서 창을 닫는다. 아무도 눈치채지 못한 사이에 솔숲농장이 가입한다.

```sql
INSERT INTO member (id, name, region, email, joined_on)
VALUES (1048, '솔숲농장', '강원', 'pine@customer.example', '2026-12-24');
```

지금 회원은 솔숲농장 하나뿐이고, 주문 열네 건은 모두 없는 회원을 가리킨다.

### 사고가 난 자리 찾기

덤프에 적힌 자리부터 로그를 펼친다. 55장에서 본 `SHOW BINLOG EVENTS`에 파일과 자리를 적는다.

```sql
SHOW BINLOG EVENTS IN 'binlog.000002' FROM 158;
```

스물아홉 줄이 나왔다. 앞의 세 트랜잭션은 줄이고, 여섯 칸 가운데 셋만 옮겼다.

```text
+------+----------------+---------------------------------------------------------+
| Pos  | Event_type     | Info                                                    |
+------+----------------+---------------------------------------------------------+
|  158 | Anonymous_Gtid | SET @@SESSION.GTID_NEXT= 'ANONYMOUS'                    |
| …    |                |                                                         |
| 1469 | Xid            | COMMIT /* xid=9733 */                                   |
| 1500 | Anonymous_Gtid | SET @@SESSION.GTID_NEXT= 'ANONYMOUS'                    |
| 1579 | Query          | BEGIN                                                   |
| 1660 | Table_map      | table_id: 226 (practice.member)                         |
| 1731 | Delete_rows    | table_id: 226 flags: STMT_END_F NO_FOREIGN_KEY_CHECKS_F |
| 2136 | Xid            | COMMIT /* xid=9742 */                                   |
| 2167 | Anonymous_Gtid | SET @@SESSION.GTID_NEXT= 'ANONYMOUS'                    |
| …    |                |                                                         |
+------+----------------+---------------------------------------------------------+
```

`member`에서 행을 지운 `Delete_rows`가 1731에 있다. 끝에 외래 키 검사를 끄고 했다는 표시까지 남았다. 진짜 가게라면 하루에 몇만 줄이 쌓이니 눈으로 훑지 않고, 결과를 `grep -B 3 Delete_rows`로 걸러 지운 자리만 본다. 7장의 `TRUNCATE`로 비운 사고였다면 지운 행이 아니라 [문장이 그대로](https://dev.mysql.com/doc/refman/8.4/en/replication-features-truncate.html) 적혀 있으니 그 낱말로 거른다.

![로그의 자리 158부터 가입, 이메일, 주문의 세 트랜잭션이 이어지고, 사고의 트랜잭션이 시작되는 1500에서 멈추는 모습](/images/study-database/58-stop-line-light.png)
![로그의 자리 158부터 가입, 이메일, 주문의 세 트랜잭션이 이어지고, 사고의 트랜잭션이 시작되는 1500에서 멈추는 모습](/images/study-database/58-stop-line-dark.png)

멈출 자리는 1731이 아니라 1500이다. 지운 일은 1500에서 시작한 트랜잭션에 들어 있고, 다시 하는 일은 트랜잭션 단위로 한다. 1731을 적으면 그 트랜잭션을 [끝까지 마치고 선다](https://dev.mysql.com/doc/refman/8.4/en/start-replica.html). 정말 그렇게 해 보았더니 2167까지 가서 멈췄고, 애써 되살린 서버의 회원이 다시 0이 되었다. `Delete_rows`에서 위로 올라가 처음 만나는 `Gtid` 줄의 자리를 적는다. 55장처럼 GTID를 켜 둔 서버라면 자리 대신 그 트랜잭션의 번호를 `UNTIL SQL_BEFORE_GTIDS`에 적어도 된다.

### 빈 서버에 되살리고 따라가게 한다

사고 난 서버에 덤프를 바로 넣으면 안 된다. 덤프는 테이블마다 있던 것을 없애고 새로 만드는 문장으로 시작한다. 그대로 넣으면 사고 뒤에 가입한 솔숲농장도, 새벽 뒤에 들어온 주문도 함께 사라진다. 그래서 서버를 하나 더 띄운다. 두 서버가 이름으로 서로를 찾도록 같은 네트워크에 둔다. 처음 뜨는 서버라 10초쯤 기다렸다가 아래의 두 줄을 친다.

```bash
docker network create shop-net
docker network connect shop-net shop-mysql
docker run -d --name shop-restore --network shop-net \
  -e MYSQL_ROOT_PASSWORD=study -e LANG=C.UTF-8 mysql:8.4 --server-id=2

docker exec shop-restore mysql -uroot -pstudy -e 'CREATE DATABASE practice'
docker exec -i shop-restore mysql -uroot -pstudy practice < practice.sql
```

이 서버에는 새벽의 회원 여섯이 있다. 이제 로그를 따라 할 차례인데, 그 일을 할 줄 아는 것을 벌써 배웠다. 레플리카다. 되살린 서버를 잠깐 레플리카로 삼아 덤프에 적힌 자리에서 시작하게 하고, 사고 앞에서 멈추라고 한다. `shop-restore`에 접속해 이렇게 친다. 덤프에 이벤트가 들어 있었다면 이 서버에서도 저절로 돌기 시작하므로, 맞춰 보는 동안 행이 바뀌지 않게 첫 줄에서 꺼 둔다.

```sql
SET GLOBAL event_scheduler = OFF;

CHANGE REPLICATION SOURCE TO
  SOURCE_HOST = 'shop-mysql',
  SOURCE_USER = 'root',
  SOURCE_PASSWORD = 'study',
  SOURCE_LOG_FILE = 'binlog.000002',
  SOURCE_LOG_POS = 158,
  SOURCE_SSL = 1;

START REPLICA UNTIL
  SOURCE_LOG_FILE = 'binlog.000002',
  SOURCE_LOG_POS = 1500;
```

연습이라 `root`를 썼지만 진짜 가게라면 55장에서 만든 복제용 계정을 쓴다. `UNTIL`을 빠뜨리면 사고까지 충실히 따라 하니 엔터를 누르기 전에 한 번 더 본다. 다 따라 했는지는 `SHOW REPLICA STATUS\G`에서 확인한다. 옮긴 것은 그 가운데 넉 줄이다.

```text
  Replica_IO_Running: Yes
 Replica_SQL_Running: No
 Exec_Source_Log_Pos: 1500
      Last_SQL_Error:
```

받는 스레드는 돌고 있고, 따라 하는 스레드는 1500까지 하고 섰다. 오류가 나서 선 것이 아니라는 것은 맨 아래 칸이 비어 있는 것으로 안다. 회원을 읽어 본다.

```sql
SELECT id, name, email
FROM practice.member;
```

| id | name | email |
|---:|---|---|
| 1041 | 언덕농원 | hill@customer.example |
| 1042 | 민지네 농장 | minji@customer.example |
| 1043 | 초록영농조합 | order@green-coop.example |
| 1044 | 햇살농협 | buy@sunny-coop.example |
| 1045 | 들꽃마을 | flower@customer.example |
| 1046 | 바람골농장 | wind@customer.example |
| 1047 | 달빛농원 | moon@customer.example |

오늘 가입한 달빛농원이 있고, 들꽃마을의 이메일도 채워져 있다. 새벽에도 없었고 지금의 가게에도 없는, 오후 3시 9분의 회원이다.

### 잃은 것만 옮긴다

이 서버를 새 가게로 삼지는 않는다. 사고 뒤에 가입한 솔숲농장이 여기에는 없다. 원래 서버에서 잃은 것은 회원의 행뿐이니 그것만 옮긴다.

![새벽의 덤프와 사고 난 서버의 로그로 새 서버를 만들고, 되살린 회원의 행만 원래 서버로 옮기는 세 걸음](/images/study-database/58-two-servers-light.png)
![새벽의 덤프와 사고 난 서버의 로그로 새 서버를 만들고, 되살린 회원의 행만 원래 서버로 옮기는 세 걸음](/images/study-database/58-two-servers-dark.png)

```bash
docker exec shop-restore mysqldump -uroot -pstudy \
  --no-create-info practice member \
  | docker exec -i shop-mysql mysql -uroot -pstudy practice
```

`--no-create-info`가 중요하다. 테이블을 없애고 새로 만드는 문장을 빼고 행을 넣는 문장만 내보낸다. 그래서 솔숲농장은 그대로 있고 일곱이 옆에 더해진다. 원래 서버에서 회원을 세면 여덟이다. 없는 회원을 가리키는 주문이 남았는지도 본다.

```sql
SELECT COUNT(*)
FROM orders o
LEFT JOIN member m ON o.member_id = m.id
WHERE m.id IS NULL;
```

답은 0이다. 덤프는 행을 넣는 동안 외래 키 검사를 스스로 꺼 두고, 그때 들어간 행은 [나중에도 되짚어 주지 않는다](https://dev.mysql.com/doc/refman/8.4/en/server-system-variables.html#sysvar_foreign_key_checks). 그래서 이렇게 직접 세어 본다.

### 로그 파일만 남았다면

디스크가 망가져 원래 서버가 사라졌다면 레플리카로 붙을 곳이 없다. 57장에서 5분마다 베껴 둔 로그 파일이 이때 쓰인다. `mysqlbinlog`가 그 파일을 SQL로 풀어 주므로, 되살린 서버에 그대로 넘기면 된다. [매뉴얼이 싣고 있는 방법](https://dev.mysql.com/doc/refman/8.4/en/point-in-time-recovery-positions.html)이기도 하다.

`shop-restore`로 이 길도 가 본다. 이 서버는 벌써 사고 앞까지 따라간 뒤라, 로그를 또 넘기면 달빛농원이 두 번 가입하려다 겹친다는 오류로 멈춘다. 그러니 새벽으로 되돌려 놓고 시작한다. 먼저 `shop-restore`에 접속해 레플리카 노릇을 그만두게 한다.

```sql
STOP REPLICA;
RESET REPLICA ALL;
```

이제 덤프를 한 번 더 넣으면 다시 새벽의 회원 여섯이다. 로그 파일은 57장에서처럼 닫은 다음 꺼내서 `shop-restore`에 넣어 준다.

```bash
docker exec -i shop-restore mysql -uroot -pstudy practice < practice.sql

docker exec shop-mysql mysql -uroot -pstudy -e 'FLUSH BINARY LOGS'
docker cp shop-mysql:/var/lib/mysql/binlog.000002 .
docker cp binlog.000002 shop-restore:/tmp/
```

여기부터는 원래 서버가 없어도 된다. `mysqlbinlog`는 MySQL을 꾸러미로 깔면 함께 깔리지만 도커 이미지에는 빠져 있어서, 공식 저장소의 `mysql-community-client`를 연습용 컨테이너에만 더한다. 3.5MB를 받고, 서명을 확인할 열쇠가 없다는 경고가 한 줄 나온다.

```bash
docker exec shop-restore sh -c 'rpm -i --nodeps --replacefiles \
  https://repo.mysql.com/yum/mysql-8.4-community/el/9/$(uname -m)/mysql-community-client-8.4.13-1.el9.$(uname -m).rpm'
```

덤프에 적힌 자리부터 사고 앞까지를 풀어서 같은 컨테이너의 서버에 넘긴다.

```bash
docker exec shop-restore sh -c \
  'mysqlbinlog --start-position=158 --stop-position=1500 \
     /tmp/binlog.000002 | mysql -uroot -pstudy'
```

회원을 다시 읽어 보니 위와 똑같은 일곱이 나왔다. 5분마다 갈아탄 로그라면 파일이 여럿일 것이다. 파일의 이름을 차례대로 이어 적어 한 번에 넘기면, 시작할 자리는 첫 파일에 듣고 멈출 자리는 [마지막 파일에](https://dev.mysql.com/doc/refman/8.4/en/mysqlbinlog.html#option_mysqlbinlog_stop-position) 듣는다.

`-v`를 붙여 풀면 로그에 무엇이 적혀 있는지 사람이 읽을 수 있게 보여 준다. 시각은 이 명령을 돌린 컴퓨터의 시간대로 나오는데 컨테이너의 시계는 UTC이므로, `docker exec` 뒤에 `-e TZ=Asia/Seoul`을 붙여 서울 시각으로 읽는다. 사고가 난 자리는 이렇게 나온다.

```text
# at 1731
#261224 15:10:00 server id 1  end_log_pos 2136 …	Delete_rows: table id 226 flags: STMT_END_F NO_FOREIGN_KEY_CHECKS_F
### DELETE FROM `practice`.`member`
### WHERE
###   @1=1041
###   @2='언덕농원'
###   @3='강원'
###   @4='hill@customer.example'
###   @5='2025:11:03'
```

`SHOW BINLOG EVENTS`에는 없던 시각이 있고, 지운 행의 내용도 통째로 있다. 사고가 난 때를 대충 안다면 `--start-datetime`과 `--stop-datetime`으로 그 언저리만 펼쳐 볼 수 있다. 다만 시각은 찾을 때만 쓴다. 같은 1초 안에도 여러 트랜잭션이 있어서, 다시 할 때 시각으로 자르면 빠지거나 더 들어간다. 매뉴얼도 자를 때는 자리를 쓰라고 한다.

::: details 연습을 처음 상태로 되돌리기
새벽의 덤프를 `practice`에 한 번 더 넣으면 테이블이 모두 새벽의 모습으로 돌아간다. 이번에는 그것이 바라는 일이다.

```bash
docker exec -i shop-mysql mysql -uroot -pstudy practice < practice.sql

docker rm -f -v shop-restore
docker network disconnect shop-net shop-mysql
docker network rm shop-net
```
:::

## 4. 되살려 보지 않은 백업

여기까지는 순조로웠다. 덤프가 제대로 떠져 있었고, 로그가 남아 있었고, 붙일 자리도 적혀 있었다. 셋 가운데 하나라도 어긋나 있었다면 그 사실을 사고 난 날에 알게 된다.

2017년 1월 GitLab이 그랬다. 밤늦게 레플리카를 비우려던 명령이 프라이머리에 들어가 300GB쯤을 지웠다. 날마다 뜨던 `pg_dump`를 찾아보니 저장소가 비어 있었다. 서버는 9.6인데 [9.2의 `pg_dump`로 뜨고 있어서](https://about.gitlab.com/blog/2017/02/10/postmortem-of-database-outage-of-january-31/) 날마다 실패하고 있었던 것이다. 실패를 알리는 메일은 받는 쪽에서 거절당해 아무도 보지 못했다. 결국 시험 서버를 채우려고 여섯 시간 전에 떠 둔 디스크 스냅샷으로 되살렸고, 그 사이의 데이터를 잃은 채 열여덟 시간 만에 문을 열었다. 회사는 되살리기를 시험하는 일이 누구의 몫도 아니었다고 적었다.

소라는 한 달에 한 번 문제를 하나 내기로 했다. "어제 오후 3시의 가게를 빈 서버에 만들어라." 사고가 없는 날에도 풀 수 있고, 새벽이 아니라 한낮의 시각이라 백업과 로그가 모두 멀쩡해야 풀린다. 푸는 차례는 이렇다.

1. 바깥 저장소에서 파일을 받는다. 가까운 백업 서버의 것만 써 보면 불이 난 날에 쓸 것은 한 번도 시험하지 않은 셈이다. 파일을 잠가서 맡겼다면([61장](/study/database/61-encryption-audit)) 열쇠로 풀리는지도 여기서 드러난다.
2. 빈 서버에 되살리고 어제 오후 3시까지 따라가게 한다. 찾을 사고가 없으니, 멈출 자리는 `--start-datetime`으로 3시부터 펼쳐 처음 나오는 트랜잭션의 시작으로 정한다.
3. 쿼리 몇 개로 맞는지 본다.
4. 처음부터 끝까지 걸린 시간을 적는다.

셋째 걸음에는 답이 정해진 것을 묻는다. 3절에서 되살린 서버에 물었더니 이렇게 나왔다.

```sql
SELECT COUNT(*) AS members,
       (SELECT COUNT(*) FROM orders) AS orders,
       (SELECT MAX(ordered_at) FROM orders) AS last_order
FROM member;
```

| members | orders | last_order |
|---:|---:|---|
| 7 | 14 | 2026-12-24 14:20:00 |

행의 수가 크게 다르지 않은지, 마지막 주문이 고른 시각의 바로 앞인지를 본다. 새벽의 시각이 나오면 로그가 붙지 않은 것이다. 없는 회원을 가리키는 주문이 없는지도 3절의 쿼리로 센다.

### 시간은 어디에 드나

넷째 걸음의 시간이 57장에서 정한 RTO와 만난다. 회원 30만 명에 주문 30만 건이 담긴 덤프를 넣는 데는 57장에서 5.3초가 걸렸다. 그다음 로그를 따라가는 시간을 재어 보았다. 이 가게에는 주문이 1분에 하나꼴로 들어온다. 오른쪽 칸은 되살리는 서버가 커밋마다 디스크를 기다리지 않도록 풀어 준 것이다.

| 따라간 주문 | 기본 설정(초) | 풀어 준 서버(초) |
|---|---:|---:|
| 새벽부터 사고까지 650건 | 0.3 | 0.1 |
| 한 달 치 41,800건 | 13 | 1.9 |

그날은 로그가 짧아 티도 나지 않았다. 한 달 전의 백업에서 시작했다면 덤프를 넣는 시간의 두 배를 넘게 로그에 썼을 것이다. 덤프를 넣는 시간은 그대로인데 로그는 하루가 지날 때마다 하루 치가 더 쌓인다. 57장에서 덜 기다리려고 전체 백업을 자주 뜬다고 한 까닭이 이것이다.

따라가기가 느린 것은 셈이 많아서가 아니라 기다림이 잦아서다. 주문마다 커밋하고, 커밋마다 로그가 디스크에 닿기를 기다린다. 그래서 옆에서 같은 디스크를 쓰는 일이 있으면 크게 늘어진다. 컴퓨터가 붐비던 날에는 똑같은 한 달 치가 51초에서 222초까지 걸렸다. 되살리는 중인 서버는 꺼지면 처음부터 다시 하면 그만이니, 46장에서 말한 대로 이때만은 풀어도 된다.

```sql
SET GLOBAL innodb_flush_log_at_trx_commit = 0;
SET GLOBAL sync_binlog = 0;
```

그 서버를 새 가게로 쓸 것이라면 문을 열기 전에 둘 다 1로 되돌린다.

이제 전체 백업의 주기를 셈할 수 있다. 전체를 넣는 시간과 로그를 따라가는 시간에, 찾고 확인하고 옮기는 사람의 시간까지 더해서 RTO 안에 들어야 한다. 소라가 처음 연습한 날에는 서버가 일한 시간보다 사람이 헤맨 시간이 훨씬 길었다. 백업 서버의 비밀번호를 찾는 데만 이십 분을 썼다. 그런 것까지 미리 드러나는 것이 연습의 쓸모다.

## 5. 사고 난 날의 순서

연습한 것을 사고 난 날에 쓰려면 차례가 몸에 붙어 있어야 한다. 전화가 울리고 여럿이 뒤에 서 있으면 아는 것도 건너뛰게 된다. 소라는 네 걸음을 종이에 적어 책상 앞에 붙였다. 멈추고, 떠 두고, 다른 곳에 되살리고, 옮긴다.

### 멈춘다

앱을 점검 화면으로 돌려 쓰기를 막는다. 가게를 닫는 것이 아까워 보여도, 빈 테이블 위에서 계속 받으면 옮길 때 풀 것이 는다. 그날은 3시 14분에 닫았는데 그 4분 사이에 민지가 새로 가입해 있었다. 로그인이 되지 않으니 회원에서 지워진 줄 알았던 것이다. 이메일이 겹치지 않아야 한다는 규칙도 막지 못했다. 겹칠 상대가 모두 지워진 뒤였기 때문이다. 이대로 되살린 회원을 옮기면 이렇게 선다.

```text
ERROR 1062 (23000): Duplicate entry 'minji@customer.example' for key 'member.email'
```

덤프를 넣는 일은 겹치는 행에서 멈춘다. 새로 가입한 행에 딸린 주문이 없는 것을 확인하고 그 행을 지운 다음에야 옮길 수 있었다. 4분이라 하나였다. 한 시간을 열어 두었다면 수백 명을 하나씩 맞춰 봐야 했을 것이다.

### 떠 둔다

급할수록 지금 상태를 먼저 남긴다. 틀어진 가게라도 덤프를 뜨고, 바이너리 로그 파일을 다른 곳에 복사한다. 되살리다가 또 실수했을 때 돌아올 곳이 이것뿐이고, 사고 뒤에 들어온 것도 여기에만 있다. 디스크를 비우려고 로그를 지우거나 서버를 새로 까는 일은 끝날 때까지 하지 않는다.

### 다른 곳에 되살린다

3절의 걸음이다. 원래 서버에는 손대지 않으니 자리를 잘못 적어도 새 서버를 지우고 다시 하면 된다. 사고가 테이블 하나에 그치지 않고 여러 테이블에 걸친 버그였다면 옮길 행을 고르기가 어렵다. 그럴 때는 새 서버를 사고 앞까지 따라가게 한 다음 사고 난 트랜잭션만 [건너뛰고](https://dev.mysql.com/doc/refman/8.4/en/replication-administration-skip.html) 끝까지 따라가게 해, 그 서버를 새 가게로 삼기도 한다.

### 옮긴다

되살린 서버에서 먼저 맞는지 보고, 잃은 행만 옮기고, 원래 서버에서 한 번 더 센다. 둘 다 끝난 다음에 문을 연다. 그날 가게는 4시 50분에 다시 열었다. 한 시간 사십 분이 걸렸으니 2시간 안쪽이었고, 새벽부터 받은 주문은 하나도 잃지 않았다.

마지막으로 그날의 일을 시각과 함께 적어 둔다. 언제 알았고, 어디서 헤맸고, 무엇이 없어서 기다렸는지를 적으면 다음 연습에서 고칠 것이 보인다. 누구의 잘못인지를 적는 글이 아니다. 문장 하나에 회원이 모두 사라질 수 있었던 까닭을 적는 글이다.

::: tip 핵심 정리
- 백업을 되살리고 그 뒤의 로그를 따라 하다가 멈추면 지난 어느 순간이든 만들 수 있다. 이것이 시점 복구다.
- 백업, 빠짐없는 로그, 백업이 로그의 어느 자리에서 뜬 것인지, 이 셋이 있어야 한다.
- 멈출 자리는 지운 줄이 아니라 그 트랜잭션이 시작되는 자리다. 안쪽을 적으면 사고까지 다시 한다.
- 사고 난 서버에 덤프를 바로 넣지 않는다. 다른 서버에 되살려 잃은 행만 옮긴다.
- MySQL의 바이너리 로그는 덤프에도 붙지만, PostgreSQL의 WAL은 파일째 뜬 물리 백업에만 붙는다.
- 되살려 보지 않은 백업은 있는지 없는지 모르는 백업이다. 정기적으로 되살려 시간을 잰다.
:::

## 문제로 확인하기

::: quiz 확인
담은 상품(`order_item`)이 잘못 지워졌다. 백업을 되살린 서버를 사고 바로 앞까지 따라가게 하려고 로그를 펼쳤더니 이런 줄이 나왔다(예시 값이다).

```text
| Pos  | Event_type     | Info                                 |
| 4820 | Anonymous_Gtid | SET @@SESSION.GTID_NEXT= 'ANONYMOUS' |
| 4899 | Query          | BEGIN                                |
| 4989 | Table_map      | table_id: 229 (practice.product)     |
| 5059 | Update_rows    | table_id: 229 flags: STMT_END_F      |
| 5159 | Xid            | COMMIT /* xid=310 */                 |
| 5190 | Anonymous_Gtid | SET @@SESSION.GTID_NEXT= 'ANONYMOUS' |
| 5269 | Query          | BEGIN                                |
| 5350 | Table_map      | table_id: 231 (practice.order_item)  |
| 5413 | Delete_rows    | table_id: 231 flags: STMT_END_F      |
| 6120 | Xid            | COMMIT /* xid=315 */                 |
```

`START REPLICA UNTIL`의 `SOURCE_LOG_POS`에 무엇을 적어야 하는가?

답: 5190

지운 일은 5190에서 시작한 트랜잭션에 들어 있다. 그 앞의 트랜잭션은 재고를 고친 멀쩡한 일이므로 거기까지는 다시 해야 한다.

5413이나 5350을 적으면 트랜잭션의 한가운데라, 끝까지 마치느라 상품을 다시 지운다. 4820을 적으면 재고를 고친 일이 빠진다.
:::

::: quiz 확인
전체 백업을 되살리는 데 80분이 걸린다. 그 뒤의 로그를 따라가는 데는 하루 치에 40분이 든다. 사고가 나면 4시간 안에 다시 열기로 했다(확인하고 옮기는 시간은 셈하지 않는다). 전체 백업은 적어도 며칠에 한 번 떠야 하는가?

답: 4 | 4일 | 나흘

4시간은 240분이다. 되살리는 80분을 빼면 로그에 쓸 수 있는 것은 160분이고, 하루 치가 40분이니 나흘 치까지 따라갈 수 있다.

로그를 5분마다 옮기고 있다면 전체 백업을 드물게 떠도 잃는 주문은 늘지 않는다. 느는 것은 기다리는 시간이다.
:::

::: quiz 확인
오후 3시 10분에 회원이 모두 지워졌다. 마음이 급한 직원이 새벽 4시에 `mysqldump`로 뜬 `shop` 전체의 덤프를 사고 난 서버의 `shop`에 그대로 넣었다. 오류는 나지 않았다. 지금 이 서버의 모습은?

1. 지워진 회원만 채워지고, 나머지는 오후 3시 10분 그대로다
2. 새벽 뒤에 들어온 주문까지 사라지고 모두 새벽 4시의 모습이다
3. 이미 있던 주문은 두 번씩 들어가 있다
4. 오후 3시 9분의 모습으로 돌아왔다

답: 2

덤프는 테이블마다 있던 것을 없애고 새로 만든 다음 새벽의 행을 넣는다. 그래서 겹치지도 않고 오류도 나지 않으면서, 열한 시간 동안 들어온 주문이 조용히 사라진다.

1번처럼 되려면 다른 서버에 되살린 다음 `--no-create-info`로 회원의 행만 꺼내 옮겨야 한다. 4번은 거기에 로그까지 이어 붙였을 때의 모습이다. 바이너리 로그가 남아 있다면 이 실수도 아직 돌이킬 수 있다.
:::

## 다음 챕터

회원은 돌아왔다. 그런데 문장 하나로 회원을 모두 지울 수 있는 창이 가게에 몇 개나 열려 있을까? [계정과 권한](/study/database/59-accounts-privileges)에서는 모두가 함께 쓰던 `root`를 나누고, 저마다 꼭 필요한 일만 할 수 있게 한다.
