---
title: "계정과 권한"
description: "앱도 사람도 root로 접속하던 가게에서 계정을 나눈다. GRANT와 REVOKE로 권한을 주고 거두고, 역할로 묶고, 앱과 배치와 사람에게 저마다 얼마만큼 줄지 정한다."
date: 2026-12-24
tags: [데이터베이스, 권한, GRANT, 역할, 접근 제어]
prev: /study/database/58-restore-pitr
next: /study/database/60-sql-injection
---

# 계정과 권한

## 면접 질문

::: details Q1. (기본) GRANT, REVOKE, 역할은 무엇이고 권한은 어떻게 나눠 주는가?
`GRANT`는 계정에 권한을 주고 `REVOKE`는 거둔다. 역할은 권한 여럿을 묶어 이름을 붙인 것이다. 새 계정은 아무것도 하지 못하는 데서 시작하므로, 맡은 일에 꼭 필요한 것만 하나씩 더한다. 범위도 데이터베이스 전체보다는 테이블로, 테이블보다는 컬럼으로 좁힐수록 실수와 공격이 닿는 곳이 줄어든다. 같은 일을 하는 사람이 여럿이면 권한을 역할에 담고 사람에게는 역할을 준다. 그러면 사람이 들고 나도 역할 하나만 주고 거두면 된다.
:::

::: details Q2. (기본) 앱이 root로 데이터베이스에 접속하면 왜 안 되는가?
앱에 생긴 구멍이나 실수 하나가 데이터베이스 전체에 닿기 때문이다. root는 테이블을 없애고 새 계정을 만들고 서버를 끌 수도 있는데, 주문을 받는 앱에는 어느 것도 필요 없다. 앱에는 쓰는 테이블의 행을 읽고 쓰는 권한만 가진 계정을 따로 준다. 테이블의 구조는 배포할 때만 쓰는 계정이 바꾼다. 계정이 나뉘면 서버의 기록에서 누가 한 일인지 가려지고, 비밀번호도 한 곳씩 바꿀 수 있다.
:::

::: details Q3. (기본) DAC, MAC, RBAC은 어떻게 다른가?
권한을 누가 무엇을 보고 정하는지가 다르다. 임의 접근 제어(DAC)는 대상의 주인이 상대가 누구인지 보고 제 뜻대로 준다. 강제 접근 제어(MAC)는 사람과 데이터에 등급을 매겨 두고 시스템이 둘을 견주어 정하므로, 주인도 예외를 만들지 못한다. 역할 기반 접근 제어(RBAC)는 관리자가 맡은 일마다 역할을 만들어 권한을 담고, 사람에게 역할을 준다. SQL의 `GRANT`는 DAC이고, 역할을 함께 쓰면 RBAC처럼 관리할 수 있다.
:::

::: details Q4. (심화) MySQL에서 계정에 역할을 주었는데도 권한이 없다는 오류가 난다. 무엇을 보겠는가?
역할이 켜져 있는지부터 본다. MySQL에서는 받은 역할이 접속할 때 저절로 켜지지 않는다. `SELECT CURRENT_ROLE()`이 `NONE`이면 꺼져 있는 것이다. `SET DEFAULT ROLE`로 접속할 때 켤 역할을 정해 두거나, 서버 전체에서 `activate_all_roles_on_login`을 켠다. 켜져 있는데도 막히면 `SHOW GRANTS FOR 계정 USING 역할`로 그 역할에 정말 그 권한이 들었는지 본다. PostgreSQL에서는 받은 역할의 권한이 바로 통해서 이런 일이 없다.
:::

::: details Q5. (심화) 그만둔 직원이 알던 앱의 DB 비밀번호를 서비스를 멈추지 않고 바꾸려면?
옛 비밀번호와 새 비밀번호가 함께 통하는 동안을 둔다. MySQL에서는 `ALTER USER`에 `RETAIN CURRENT PASSWORD`를 붙여 둘 다 받게 하고, 앱 서버를 한 대씩 새 비밀번호로 다시 띄운 다음, `DISCARD OLD PASSWORD`로 옛것을 버린다. 비밀번호를 바꾸거나 계정을 지워도 이미 이어진 연결은 끊기지 않으므로 `SHOW PROCESSLIST`로 남은 연결까지 확인한다. 사람이 앱의 계정을 쓰지 않게 해 두면 애초에 이럴 일이 줄어든다.
:::

::: info 학습 목표
- 계정을 만들고, `GRANT`와 `REVOKE`로 테이블과 컬럼의 권한을 주고 거둘 수 있다.
- 권한을 역할로 묶고, 역할을 주었는데도 막히는 까닭을 찾아낼 수 있다.
- 앱과 배치와 사람의 계정에 저마다 필요한 권한만 골라 줄 수 있다.
- 계정을 지운 뒤에도 남아 있는 연결을 찾아 끊을 수 있다.
- 임의, 강제, 역할 기반 접근 제어를 누가 무엇을 보고 정하는지로 구분할 수 있다.
:::

::: tip 시작하기 전에
보일 것만 골라 뷰로 만드는 법은 [25장](/study/database/25-views)에, 앱이 데이터베이스에 접속하는 모습은 [2장](/study/database/02-first-query)에 있다.
:::

회원 테이블을 되살린 이튿날([58장](/study/database/58-restore-pitr)), 소라는 같은 일이 또 나지 않으려면 무엇을 바꿔야 할지 따져 보았다. 회원을 모두 지우는 문장을 보낼 수 있던 쪽이 몇이나 되는지부터 세었다. 소라와 준호와 개발자가 있고, 주문을 받는 앱 서버와 밤마다 매출을 셈하는 프로그램이 있다. 25장에서 계정을 따로 만들어 준 배송 담당만 빼면 모두 보낼 수 있었다. 다섯이 똑같이 `root`로 접속하고 있었기 때문이다.

## 1. 모두가 root였다

`root`는 MySQL을 처음 띄울 때 생기는 관리자 계정이다. 2장에서 컨테이너를 띄우며 비밀번호를 `study`로 정한 그 계정이고, 처음 짠 자바 코드도 연습이라며 이것으로 접속했다. 연습 때의 버릇은 가게를 열 때 그대로 따라왔고, 몇 해가 지나도록 아무도 손대지 않았다. 지금 어떤 계정이 있는지는 MySQL이 제 살림을 적어 두는 `mysql` 데이터베이스에서 볼 수 있다.

```sql
SELECT user, host
FROM mysql.user
ORDER BY user, host;
```

| user | host |
|---|---|
| mysql.infoschema | localhost |
| mysql.session | localhost |
| mysql.sys | localhost |
| root | % |
| root | localhost |

연습용 서버에서 뽑은 것이라, 25장에서 눈으로만 따라가도 된다던 배송 담당의 계정은 없다. `mysql.`으로 시작하는 셋은 서버가 안에서 쓰는 계정이고, 밖에서 접속하지 못하게 [잠겨 있다](https://dev.mysql.com/doc/refman/8.4/en/reserved-accounts.html). 남은 둘이 `root`다. MySQL의 계정은 이름 하나가 아니라 이름과 접속하는 곳의 짝이라서 두 행이 되었다. `localhost`는 서버와 같은 컴퓨터에서 온 접속이고, `%`는 어디에서 왔든 받겠다는 뜻이다.

계정 하나를 다섯이 함께 쓰면 곤란한 일이 셋 생긴다. 먼저 저마다 필요한 것보다 훨씬 큰 힘을 쥔다. 앱은 주문을 읽고 적기만 하면 되는데, `root`로 접속했으니 테이블을 없애고 새 계정을 만들고 서버를 끌 수도 있다. 그래서 사람의 실수든 앱의 구멍이든 한 번 잘못되면 데이터베이스 전체에 닿는다.

누가 했는지도 알 수 없다. 지금 이어진 연결을 보여 주는 `SHOW PROCESSLIST`에도, 서버가 남기는 기록에도 `root`만 줄지어 나온다. 데이터베이스가 보기에는 다섯이 모두 같은 사람이다.

비밀번호를 바꾸지 못한다는 것이 셋째다. 다섯 곳에 똑같은 비밀번호가 적혀 있으니, 바꾸려면 다섯 곳을 같은 순간에 고쳐야 한다. 한 곳이라도 빠지면 그쪽이 멈춘다. 그래서 미루고 미루다 보니, 지난해에 그만둔 사람이 아는 비밀번호가 지금도 통한다.

셋을 한꺼번에 푸는 길은 쓰는 쪽마다 계정을 따로 만들고, 계정마다 해도 되는 일을 정해 주는 것이다. 어느 계정이 무엇에 무슨 일을 해도 된다는 허락을 **권한**(Privilege)이라고 한다.

## 2. 주고 거두기

소라는 배송 부서부터 손댔다. 25장에서 계정을 만들어 주기는 했지만, 하나를 지우와 서연이 함께 쓰고 있었다. 사람마다 나누기로 하고 지우의 것을 먼저 만들었다.

```sql
CREATE USER 'jiwoo'@'%' IDENTIFIED BY 'autumn-crate-08';
```

`IDENTIFIED BY` 뒤가 비밀번호다. 터미널을 하나 더 열어 이 계정으로 들어가 본다. `-p` 뒤를 비워 두면 비밀번호를 따로 물어 온다.

```bash
docker exec -it shop-mysql mysql -ujiwoo -p shop
```

```text
ERROR 1044 (42000): Access denied for user 'jiwoo'@'%' to database 'shop'
```

비밀번호가 틀린 것이 아니다. 새 계정은 아무 권한 없이 태어나서 `shop`을 고르는 것조차 허락받지 못했다. 덕분에 무엇을 뺄지 고민할 일이 없다. 꼭 필요한 것만 하나씩 더하면 된다. `root`의 창으로 돌아와 주문을 읽는 권한을 준다.

```sql
GRANT SELECT ON shop.orders TO 'jiwoo'@'%';
```

`GRANT` 뒤에는 할 일을, `ON` 뒤에는 대상을, `TO` 뒤에는 받을 계정을 적는다. 인터넷의 옛 글에는 이다음에 `FLUSH PRIVILEGES`를 치라고 적혀 있지만, `GRANT`로 준 것은 [서버가 바로 알아챈다](https://dev.mysql.com/doc/refman/8.4/en/privilege-changes.html). 이제 지우의 창이 열린다. 거기서 허락받은 일과 받지 않은 일을 섞어 시켜 보았다.

```text
mysql> SELECT id, status FROM orders WHERE id = 20418;
+-------+--------+
| id    | status |
+-------+--------+
| 20418 | paid   |
+-------+--------+

mysql> DELETE FROM member;
ERROR 1142 (42000): DELETE command denied to user 'jiwoo'@'localhost' for table 'member'

mysql> SHOW TABLES;
+----------------+
| Tables_in_shop |
+----------------+
| orders         |
+----------------+
```

회원을 모두 지우라는 문장은 한 행도 건드리지 못하고 돌아왔다. 문장이 틀려서가 아니라 이 계정에 지울 권한이 없어서다. 오류의 `@` 뒤에 찍힌 `localhost`는 지우가 접속해 온 곳이고, 계정은 그대로 `'jiwoo'@'%'`다. `root`에게는 모두 보이던 테이블도 지우에게는 하나만 보인다. 아무 권한이 없는 테이블은 [목록에도 나오지 않는다](https://dev.mysql.com/doc/refman/8.4/en/show-tables.html).

### 어디까지 열어 줄까

송장을 붙이려면 농장의 이름과 지역도 있어야 한다. 그렇다고 `member`를 통째로 열어 주면 이메일까지 보인다. 권한은 테이블보다 더 좁힐 수도 있다. 할 일 뒤의 괄호에 컬럼을 적으면 된다.

```sql
GRANT SELECT (id, name, region) ON shop.member TO jiwoo;
```

`@` 뒤를 빼고 이름만 적으면 MySQL이 `%`로 읽으니, 이제부터는 이렇게 짧게 쓴다. 지우의 창에서 다시 시켜 보았다.

```text
mysql> SELECT o.id, m.name, m.region
    -> FROM orders o JOIN member m ON o.member_id = m.id
    -> WHERE o.status = 'paid';
+-------+------------------+--------+
| id    | name             | region |
+-------+------------------+--------+
| 20418 | 민지네 농장      | 전북   |
+-------+------------------+--------+

mysql> SELECT name, email FROM member;
ERROR 1143 (42000): SELECT command denied to user 'jiwoo'@'localhost' for column 'email' in table 'member'

mysql> SELECT * FROM member;
ERROR 1142 (42000): SELECT command denied to user 'jiwoo'@'localhost' for table 'member'
```

이메일은 컬럼의 이름까지 짚어 거절당했다. 별표는 이메일도 달라는 말이라 통째로 막힌다. 엑셀로 일하던 봄에는 전화번호 열 하나를 가릴 수가 없어서, 아르바이트생에게 파일을 열어 주면 손님의 번호까지 모두 보였다([1장](/study/database/01-why-database)). 이제는 사람마다 보이는 칸이 다르다.

권한을 걸 수 있는 범위는 바깥에서 안으로 네 단계다. 바깥의 셋은 `ON` 뒤에 적고, 맨 안쪽인 컬럼은 방금처럼 할 일 뒤의 괄호에 적는다.

![서버 전체, 데이터베이스, 테이블, 컬럼의 네 범위 안에서 지우가 닿는 칸에만 테두리를 친 그림](/images/study-database/59-scope-light.png)
![서버 전체, 데이터베이스, 테이블, 컬럼의 네 범위 안에서 지우가 닿는 칸에만 테두리를 친 그림](/images/study-database/59-scope-dark.png)

굵은 테두리를 두른 칸이 지우가 닿는 곳이다. `root`의 권한은 맨 바깥의 `*.*`에 걸려 있어서 그림에 있는 모든 것에 닿는다. 범위를 고를 때는 안쪽에서 시작하고, 모자랄 때만 한 단계씩 밖으로 나간다.

컬럼은 이렇게 가려도 행까지 고르지는 못한다. 보낼 주문만 보여 주고 싶다면 25장처럼 뷰를 만들고, 테이블이 아니라 뷰의 권한만 준다. 목록을 보며 상태까지 바꾸게 하려면 그 뷰에 `SELECT, UPDATE (status)`를 함께 준다. 정해진 일 하나만 시키고 싶을 때는 프로시저가 있다. `GRANT EXECUTE ON PROCEDURE practice2.cancel_order TO jiwoo`라고 적으면, 지우는 [26장](/study/database/26-stored-programs)의 `cancel_order`를 불러 주문을 취소할 수는 있어도 `orders`를 직접 고치지는 못한다.

### 거두기

준 것은 `REVOKE`로 거둔다. `TO`가 `FROM`으로 바뀔 뿐 모양은 같다.

```sql
REVOKE SELECT ON shop.orders FROM jiwoo;

SHOW GRANTS FOR jiwoo;
```

```text
GRANT USAGE ON *.* TO `jiwoo`@`%`
GRANT SELECT (`id`, `name`, `region`) ON `shop`.`member` TO `jiwoo`@`%`
```

`SHOW GRANTS`는 지금 가진 권한을 `GRANT` 문장의 모양으로 보여 준다. 첫 줄의 `USAGE`는 접속만 할 수 있다는 뜻이라 권한이 하나도 없는 계정에도 나온다. 방금 거둔 주문은 사라졌고 회원의 세 컬럼은 남았다.

거둘 때 걸리기 쉬운 자리가 하나 있다. 서연에게는 가게의 테이블을 모두 읽게 하되, 월급이 적힌 `staff`만 빼고 싶다고 하자. 같은 방법으로 `seoyeon` 계정을 만들고, 통째로 준 다음 하나를 거두어 보았다.

```text
mysql> GRANT SELECT ON shop.* TO seoyeon;
Query OK, 0 rows affected (0.01 sec)

mysql> REVOKE SELECT ON shop.staff FROM seoyeon;
ERROR 1147 (42000): There is no such grant defined for user 'seoyeon' on host '%' on table 'staff'
```

`staff`에 따로 준 권한이 없으니 거둘 것도 없다는 말이다. 권한은 더한 것의 모음이라서, 데이터베이스째 준 것에서 테이블 하나를 [파낼 수는 없다](https://dev.mysql.com/doc/refman/8.4/en/partial-revokes.html). 소라는 방금 준 것을 `REVOKE SELECT ON shop.* FROM seoyeon`으로 통째로 거두었다. 빼야 할 것이 있으면 처음부터 필요한 테이블만 하나씩 준다.

## 3. 역할로 묶기

배송하는 데 필요한 것을 모두 모으니 넷이었다. 주문을 읽고 상태를 고치는 것, 담긴 상품과 수량을 읽는 것, 상품의 이름을 읽는 것, 농장의 이름과 지역을 읽는 것이다. 이 네 문장을 지우에게 주고, 서연에게 되풀이하고, 봄마다 오는 아르바이트생에게 또 되풀이해야 한다. 하나를 빠뜨리면 그 사람만 일이 막힌다. 거둘 때 빠뜨리면 더 곤란하다. 남은 권한은 아무도 불평하지 않아서 그대로 잊힌다.

그래서 권한을 사람이 아니라 맡은 일에 붙인다.

```sql
CREATE ROLE delivery_team;

GRANT SELECT, UPDATE (status) ON shop.orders TO delivery_team;
GRANT SELECT ON shop.order_item TO delivery_team;
GRANT SELECT (id, name) ON shop.product TO delivery_team;
GRANT SELECT (id, name, region) ON shop.member TO delivery_team;
```

이렇게 권한을 담아 이름을 붙여 둔 묶음이 **역할**(Role)이다. 사람에게는 이 묶음을 준다. 무엇을 하라는 권한이 아니라 역할을 건네는 문장이라 `ON`이 없다.

```sql
REVOKE ALL PRIVILEGES, GRANT OPTION FROM jiwoo;

GRANT delivery_team TO jiwoo, seoyeon;
```

첫 문장은 2절에서 지우에게 직접 준 것을 모두 거둔다. 남겨 두면 나중에 역할을 빼도 그것만은 남기 때문이다. 함께 적은 `GRANT OPTION`은 받은 권한을 남에게 나눠 줄 자격인데(5절), 모두 거둘 때는 이렇게 둘을 나란히 적는다.

![사람 셋과 권한 넷을 하나씩 이으면 선이 12개, 사이에 역할을 끼우면 7개가 되는 두 그림](/images/study-database/59-role-lines-light.png)
![사람 셋과 권한 넷을 하나씩 이으면 선이 12개, 사이에 역할을 끼우면 7개가 되는 두 그림](/images/study-database/59-role-lines-dark.png)

사람 셋에게 권한 넷을 하나씩 주면 관리할 선이 열둘이고, 사이에 역할을 끼우면 일곱이다. 사람이 바뀔 때 손댈 선은 하나뿐이다. 봄에 새로 온 사람은 계정을 만들어 역할 하나를 주면 되고, 떠나는 날에는 그 계정만 지우면 된다. 팀이 볼 것이 늘어나면 역할에 한 번만 더한다.

### 역할을 받았는데도 막힌다

지우에게 새로 접속해 보라고 했더니 들어가지지 않는다는 답이 왔다. 계정을 막 만들었을 때와 똑같은 `ERROR 1044`다. 데이터베이스 이름을 빼고 접속해서, 지금 켜진 역할이 무엇인지 물어보았다.

```text
mysql> SELECT CURRENT_ROLE();
+----------------+
| CURRENT_ROLE() |
+----------------+
| NONE           |
+----------------+
```

MySQL의 역할은 받기만 해서는 [켜지지 않는다](https://dev.mysql.com/doc/refman/8.4/en/roles.html). `SET ROLE delivery_team`을 치면 그 자리에서 켜지지만, 접속할 때마다 칠 수는 없는 노릇이다. 그래서 접속하면 저절로 켤 역할을 관리자가 정해 둔다.

```sql
SET DEFAULT ROLE delivery_team TO jiwoo, seoyeon;
```

지우가 다시 접속하자 `shop`이 열리고 테이블 넷이 보였다. 이 문장을 빠뜨리는 일이 잦아서, 받은 역할을 모두 저절로 켜는 설정(`activate_all_roles_on_login`)을 서버에 켜 두는 곳도 있다. 우리는 꺼 둔다. 꺼져 있다는 성질을 4절에서 쓸 데가 있다.

역할에 무엇이 들었는지는 `SHOW GRANTS FOR jiwoo USING delivery_team`으로 펼쳐 본다. `USING`을 빼면 역할의 이름만 나온다. 이제 둘이 함께 쓰던 옛 계정은 지웠고, 서버의 기록에도 지우와 서연이 따로 남는다.

::: info PostgreSQL에서는
문장은 거의 같다. 계정도 역할의 하나라서 `CREATE ROLE jiwoo LOGIN PASSWORD '…'`로 만든다. 받은 역할의 권한은 켜지 않아도 [바로 통한다](https://www.postgresql.org/docs/18/role-membership.html).

걸리는 자리는 다른 데 있다. `GRANT SELECT ON ALL TABLES IN SCHEMA public`은 그 순간에 있던 테이블에만 듣는다. 다음 날 만든 테이블을 읽으면 `permission denied`가 나온다. 앞으로 만들 것까지 열어 주려면 [`ALTER DEFAULT PRIVILEGES`](https://www.postgresql.org/docs/18/sql-alterdefaultprivileges.html)를 함께 적어 둔다. 구조를 바꾸는 권한은 아예 따로 없다. 테이블을 만든 역할이 주인이고, [주인만](https://www.postgresql.org/docs/18/ddl-priv.html) 고치거나 없앨 수 있다. 그러니 테이블은 앱의 계정으로 만들지 않는다.
:::

## 4. 누구에게 얼마나

배송 부서가 끝나고 앱과 밤의 프로그램과 사람이 남았다. 소라는 저마다 하는 일을 적고, 그 일에 꼭 필요한 만큼만 주기로 했다. 이런 생각에 붙은 이름이 **최소 권한의 원칙**(Principle of Least Privilege)이다. 계정을 빼앗기든 사람이 실수하든, 피해는 그 계정이 가진 권한 안에서 멈춘다.

![root는 모든 칸에 전부라고 적혀 있고, 나눈 계정 다섯은 저마다 필요한 칸에만 할 일이 적힌 그림](/images/study-database/59-who-reaches-light.png)
![root는 모든 칸에 전부라고 적혀 있고, 나눈 계정 다섯은 저마다 필요한 칸에만 할 일이 적힌 그림](/images/study-database/59-who-reaches-dark.png)

맨 위가 어제까지의 모습이고 아래가 나눈 뒤다. 빈칸 하나하나가 이제는 일어날 수 없는 사고다. 까닭을 차례로 보자.

### 앱의 계정

```sql
CREATE USER shop_app IDENTIFIED BY 'first-pass-1';

GRANT SELECT, INSERT, UPDATE ON shop.member TO shop_app;
GRANT SELECT, INSERT, UPDATE ON shop.orders TO shop_app;
GRANT SELECT, INSERT ON shop.order_item TO shop_app;
GRANT SELECT, UPDATE ON shop.product TO shop_app;
```

`DELETE`가 한 군데도 없다. 주문은 지우지 않고 상태를 바꾸기로 했으니([29장](/study/database/29-logical-design)) 앱의 코드에는 지우는 문장이 없고, 하지 않는 일에는 권한도 주지 않는다. 지울 일이 생기면 그 테이블에만 더한다. `staff`도 빠졌다. 손님의 요청을 받는 앱이 직원의 월급을 읽을 까닭은 없다. 이 계정으로 주문 한 건을 넣고 재고를 줄이는 일은 전과 똑같이 되었다. 그 밖의 일은 이렇게 막힌다.

```text
mysql> DELETE FROM member;
ERROR 1142 (42000): DELETE command denied to user 'shop_app'@'localhost' for table 'member'

mysql> SELECT name, salary FROM staff;
ERROR 1142 (42000): SELECT command denied to user 'shop_app'@'localhost' for table 'staff'

mysql> ALTER TABLE orders ADD COLUMN memo VARCHAR(100);
ERROR 1142 (42000): ALTER command denied to user 'shop_app'@'localhost' for table 'orders'
```

테이블이 많아 하나씩 주기 번거롭다면 `GRANT SELECT, INSERT, UPDATE, DELETE ON shop.*`로 시작해도 된다. 월급까지 가리지는 못하지만, 구조를 바꾸거나 다른 데이터베이스를 들여다보는 길은 닫힌다. 가장 큰 걸음은 `root`에서 나오는 것이다.

실제 서버라면 접속하는 곳도 좁힌다. 앱 서버들이 10.0.5로 시작하는 주소에 모여 있다면 계정을 `'shop_app'@'10.0.5.0/24'`로 만든다. `/24`는 앞의 세 토막까지 같으면 받는다는 표시다. 비밀번호가 새더라도 다른 주소에서는 들어오지 못한다. `'10.0.5.%'`처럼 적은 글도 많은데, 주소에 `%`를 쓰는 방법은 앞으로 [없어질 수 있다고](https://dev.mysql.com/doc/refman/8.4/en/account-names.html) 매뉴얼이 알린다. 비밀번호는 코드에 적지 않고 밖에서 받는다. 어디에 두는지는 보안 스터디 [8장](/study/security/08-secrets-and-leftover-access)에 있다.

### 배치와 배포의 계정

밤마다 매출을 셈하는 `shop_batch`는 `orders`와 `order_item`을 읽고, 25장에서 만든 요약 테이블에 결과를 적기만 한다. 매출에는 손님이 누구인지가 들어가지 않으니 `member`는 비웠다.

테이블의 구조는 `shop_deploy`만 바꾼다. `GRANT ALL ON shop.* TO shop_deploy`로 `shop` 안에서는 무엇이든 할 수 있게 하되, 비밀번호는 배포하는 도구만 안다. 구조를 바꾸는 문장을 쌓아 두고 차례로 적용하는 법은 [DB 성능 최적화 9장](/study/db-optimization/09-migration)에 있다.

### 사람의 계정

준호는 이제 앱의 관리 화면에서 재고를 고치므로 계정을 만들지 않았다. 권한이 가장 작은 계정은 없는 계정이다.

소라는 사정이 다르다. 평소에는 읽기만 하면 되지만, 잘못 적힌 지역을 바로잡듯 가끔은 값을 직접 고쳐야 한다. 고치는 권한을 늘 쥐고 있으면 조건을 빠뜨린 날에 막아 줄 것이 없다. 3절에서 골칫거리였던 성질이 여기서 쓸모가 있다. 켜지 않은 역할은 없는 것과 같으니, 고치는 역할을 주되 꺼 두는 것이다.

```sql
CREATE ROLE reader, fixer;

GRANT SELECT ON shop.* TO reader;
GRANT INSERT, UPDATE, DELETE ON shop.* TO fixer;

CREATE USER sora IDENTIFIED BY 'quiet-river-33';
GRANT reader, fixer TO sora;
SET DEFAULT ROLE reader TO sora;
```

소라가 접속하면 읽는 역할만 켜진다. 조건을 빠뜨린 문장을 보내도 그대로 돌아온다. 정말 고칠 일이 있으면 나머지 역할까지 스스로 켠다.

```text
mysql> UPDATE product SET stock = 0;
ERROR 1142 (42000): UPDATE command denied to user 'sora'@'localhost' for table 'product'

mysql> SET ROLE ALL;
Query OK, 0 rows affected (0.00 sec)

mysql> SELECT CURRENT_ROLE();
+--------------------------+
| CURRENT_ROLE()           |
+--------------------------+
| `fixer`@`%`,`reader`@`%` |
+--------------------------+
```

이제부터 `UPDATE`가 통한다. 15장의 습관대로 트랜잭션을 열어 고치고, 끝나면 `SET ROLE DEFAULT`로 다시 끈다. 위험한 일 앞에 한 번 멈추는 자리를 만든 셈이다. 개발자의 계정도 같은 모양으로 만들었다.

마지막으로 `root`를 치웠다. 서버 안에서만 들어올 수 있는 `'root'@'localhost'`는 계정을 만들 때처럼 꼭 필요한 일에만 쓰고, 어디서나 들어오는 `'root'@'%'`는 `ALTER USER 'root'@'%' ACCOUNT LOCK`으로 잠갔다. 연습용 컨테이너에서 이것까지 따라 하면 2장의 자바 코드가 접속하지 못하니 여기서는 그대로 둔다.

### 비밀번호를 멈추지 않고 바꾸기

계정을 나누니 1절의 셋째 문제도 작아졌다. 앱의 비밀번호를 바꿀 때 신경 쓸 곳은 앱 서버뿐이다. 그래도 서버가 여러 대면 같은 순간에 모두 바꿀 수는 없다. MySQL은 그 사이를 넘기라고 한 계정에 비밀번호를 [둘까지](https://dev.mysql.com/doc/refman/8.4/en/password-management.html) 두게 해 준다.

```sql
ALTER USER shop_app
  IDENTIFIED BY 'second-pass-2' RETAIN CURRENT PASSWORD;
```

이때부터 옛것과 새것이 모두 통한다. 앱 서버를 한 대씩 새 비밀번호로 다시 띄우고, 다 끝나면 옛것을 버린다. 어느 순간에도 접속이 막히는 서버는 없다.

```sql
ALTER USER shop_app DISCARD OLD PASSWORD;
```

### 지운 계정이 아직 읽고 있다

지난해에 그만둔 사람을 떠올리면 하나를 더 챙겨야 한다. 계정을 지우면 곧바로 막힐 것 같은데, 이미 이어져 있던 연결은 그렇지 않을 때가 있다. `shop.*`를 읽을 수 있는 계정으로 접속해 둔 채 `root`의 창에서 그 계정을 지워 보았다. 지운 뒤에도 그 연결은 주문 열세 건을 그대로 읽었다. 앱은 연결을 커넥션 풀에 모아 두고 오래 돌려 쓰니([54장](/study/database/54-connection-pool)) 이런 연결이 남기 쉽다.

거둔 것이 언제부터 듣는지는 [범위에 따라 다르다](https://dev.mysql.com/doc/refman/8.4/en/privilege-changes.html).

| 거두거나 바꾼 것 | 이미 이어진 연결에 듣는 때 |
|---|---|
| 테이블과 컬럼의 권한 | 바로 다음 문장부터 |
| `shop.*`의 권한 | `USE`로 데이터베이스를 다시 고를 때 |
| `*.*`의 권한, 비밀번호, 계정 잠그기 | 새로 접속할 때 |

계정을 지우면 가진 권한을 모두 거둔 것이 되니 이 표를 그대로 따른다. 테이블 하나의 권한만 있는 계정으로 다시 해 보면, 이어져 있던 연결도 지우자마자 1142로 막힌다. 방금 계속 읽힌 것은 `shop.*`에 준 권한이었기 때문이다. 그러니 사람이 떠난 날에는 계정을 지운 다음 `SHOW PROCESSLIST`에 그 이름이 남아 있는지 본다. 있으면 맨 앞의 번호를 적어 `KILL 91`처럼 끊는다. 끊긴 쪽에는 `Lost connection to MySQL server during query`가 뜬다.

## 5. 접근 제어의 세 모델

여기까지 오면서 권한을 정하는 방식을 둘 썼다. 하나를 더 알면 셋이 저마다 어떤 이름을 갖는지 분명해진다. 누가 무엇에 손댈 수 있는지를 가려 막는 일을 접근 제어(Access Control)라고 하고, 정보처리기사에서는 접근통제라고 적는다. 방식은 누가 무엇을 보고 정하느냐로 갈린다.

2절에서 쓴 것이 **임의 접근 제어**(DAC, Discretionary Access Control)다. 대상의 주인이 상대가 누구인지 보고 제 뜻대로 권한을 준다. SQL의 `GRANT`와 `REVOKE`, [7장](/study/database/07-ddl)에서 DCL이라고 부른 둘이 여기에 든다. 주인은 나눠 줄 자격까지 줄 수 있다. 문장 끝에 `WITH GRANT OPTION`을 붙이면, 받은 사람이 그 권한을 또 다른 사람에게 준다. 편한 만큼 권한이 어디까지 퍼졌는지는 알기 어려워진다.

퍼진 권한을 거두는 모습은 DBMS마다 다르다. 소라가 이렇게 받은 권한을 개발자에게 나눠 주게 한 다음, 소라의 것을 거두어 보았다. MySQL에서는 개발자의 권한이 그대로 남아서 따로 찾아 거두어야 했다. PostgreSQL은 딸린 권한이 있다며 거절했고, 끝에 `CASCADE`를 붙이자 나눠 준 것까지 [함께 거두었다](https://www.postgresql.org/docs/18/sql-revoke.html). 정보처리기사에서 `REVOKE … CASCADE`를 물으면 이 뜻이다.

**강제 접근 제어**(MAC, Mandatory Access Control)는 사람의 뜻을 빼고 등급으로 정한다. 문서에는 대외비나 2급 비밀 같은 등급을 붙이고, 사람에게도 어디까지 볼 수 있는지 등급을 준다. 열어 줄지는 시스템이 둘을 견주어 정하므로 문서를 쓴 사람도 예외를 만들지 못한다. 등급을 매기고 지키는 품이 커서, 군이나 정보기관처럼 한 번 새면 돌이킬 수 없는 곳에서 주로 쓴다. PostgreSQL에는 리눅스의 보안 등급표를 테이블에까지 적용하는 [모듈](https://www.postgresql.org/docs/18/sepgsql.html)이 있지만, 모종 가게가 쓸 일은 없다.

3절의 `delivery_team`은 **역할 기반 접근 제어**(RBAC, Role-Based Access Control)다. 관리자가 맡은 일마다 역할을 만들어 권한을 담고, 사람에게는 역할을 준다. 자리를 옮기면 역할만 바꿔 주면 되니 사람이 자주 바뀌는 회사에 맞는다.

| 모델 | 정하는 쪽 | 보는 것 | 권한이 바뀌는 때 |
|---|---|---|---|
| 임의(DAC) | 대상의 주인 | 누구인가 | 주인이 뜻을 바꿀 때 |
| 강제(MAC) | 시스템의 규칙 | 등급 | 등급을 다시 매길 때 |
| 역할 기반(RBAC) | 관리자 | 맡은 일 | 맡은 일이 바뀔 때 |

시험의 지문에는 가운데 두 칸이 실마리로 들어 있다. 주인이나 신분이 나오면 임의, 등급이 나오면 강제, 직무나 직책이 나오면 역할 기반이다. 모델마다의 약점과, 시각이나 장소까지 따지는 넷째 방식은 [정보보안기사 20장](/study/infosec-engineer/20-access-control-models)에서 자세히 다룬다.

::: tip 핵심 정리
- 앱과 사람이 `root` 하나를 함께 쓰면 실수가 어디에나 닿고, 누가 했는지 남지 않고, 비밀번호를 바꾸지 못한다. 쓰는 쪽마다 계정을 나눈다.
- 새 계정은 권한 없이 시작한다. `GRANT`로 필요한 것만 더하고 `REVOKE`로 거둔다. 데이터베이스째 준 것에서 테이블 하나만 뺄 수는 없다.
- 같은 일을 하는 사람이 여럿이면 권한을 역할에 담는다. MySQL에서는 `SET DEFAULT ROLE`까지 해야 접속할 때 켜진다.
- 앱에는 쓰는 테이블의 행을 읽고 쓰는 권한만 준다. 구조는 배포하는 계정만 바꾸고, 사람은 평소에 읽기만 한다.
- 권한을 거두거나 계정을 지워도 이어져 있던 연결은 남을 수 있다. `SHOW PROCESSLIST`로 찾아 `KILL`로 끊는다.
- 주인이 정하면 DAC, 등급이 정하면 MAC, 맡은 일이 정하면 RBAC이다.
:::

## 문제로 확인하기

::: quiz 확인
통계를 돕는 하은의 계정을 새로 만들고 `root`로 다음 문장을 차례로 돌렸다.

```sql
CREATE USER haeun IDENTIFIED BY 'blue-gate-52';
GRANT SELECT ON shop.orders TO haeun;
GRANT SELECT ON shop.product TO haeun;
GRANT SELECT (id, region) ON shop.member TO haeun;
REVOKE SELECT ON shop.product FROM haeun;
```

하은이 `shop`에 접속해 `SHOW TABLES;`를 치면 테이블이 몇 개 나오는가?

답: 2 | 2개 | 둘 | 두 개

`orders`와 `member`가 나온다. 목록에는 권한이 하나라도 있는 테이블만 보인다. `product`의 권한은 주었다가 거두었으니 빠진다.

`member`는 컬럼 둘만 열어 주었지만 그래도 목록에는 나온다. 열리지 않는 것은 나머지 컬럼과 `SELECT *`다.
:::

::: quiz 확인
민서에게 3절의 역할 `delivery_team`을 주었다. 민서가 맞는 비밀번호로 `shop`에 접속하자 이런 오류가 났다.

```text
ERROR 1044 (42000): Access denied for user 'minseo'@'%' to database 'shop'
```

민서가 배송 팀의 일만 할 수 있게 하려면 `root`로 무엇을 해야 하나?

1. `FLUSH PRIVILEGES`로 권한을 다시 읽힌다
2. `GRANT SELECT ON shop.* TO minseo`로 권한을 직접 준다
3. `ALTER USER minseo ACCOUNT UNLOCK`으로 잠긴 계정을 푼다
4. `SET DEFAULT ROLE delivery_team TO minseo`로 접속할 때 역할이 켜지게 한다

답: 4

MySQL의 역할은 주기만 해서는 켜지지 않는다. 켜진 권한이 없으니 `shop`을 고르는 것부터 막혔다.

2번을 하면 접속은 되지만 `staff`의 월급까지 모두 읽게 된다. 배송 팀의 일만 하게 하려던 것이니 맞지 않는다. `GRANT`로 준 것은 바로 반영되므로 1번은 바꾸는 것이 없다. 계정이 잠겼다면 오류에 `Account is locked`라고 적혀 나온다.
:::

::: quiz 확인
어느 연구소의 문서 시스템은 문서마다 1급에서 3급까지 등급을 매기고(1급이 가장 높다), 연구원에게도 볼 수 있는 등급을 정해 준다. 2급 문서를 쓴 연구원이 3급까지만 볼 수 있는 동료에게 그 문서를 열어 주려 했지만, 쓴 사람에게도 그럴 방법이 없었다. 이 시스템이 쓰는 방식은?

1. 임의 접근 제어(DAC)
2. 강제 접근 제어(MAC)
3. 역할 기반 접근 제어(RBAC)
4. `WITH GRANT OPTION`으로 권한을 넘기는 방식

답: 2

열어 줄지를 정하는 것이 사람의 뜻이 아니라 등급이고, 쓴 사람도 예외를 만들지 못한다. 강제 접근 제어의 모습이다.

임의 접근 제어라면 문서를 쓴 사람이 동료에게 바로 열어 줄 수 있었을 것이다. 4번은 그 권한을 남에게 넘길 자격까지 주는 것이라 임의 접근 제어에 든다. 역할 기반이라면 등급이 아니라 맡은 일을 보았을 것이다.
:::

## 다음 챕터

계정을 나눠 두어도 앱은 주문과 회원을 읽을 수 있어야 일을 한다. [SQL 인젝션](/study/database/60-sql-injection)에서는 손님이 적은 글자가 그 앱을 속여 남의 주문을 꺼내 가는 길과, 그 길을 없애는 법을 본다.
