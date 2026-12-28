---
title: "테이블 만들고 고치기: DDL"
description: "재입고 알림을 적을 테이블을 직접 만들고, 쓰면서 고치고, 치운다. 행이 많을 때 무엇이 달라지는지, 실수했을 때 무엇이 되돌아오는지를 돌려 보며 확인한다."
date: 2026-12-24
tags: [데이터베이스, SQL, DDL]
prev: /study/database/06-keys
next: /study/database/08-number-text-types
---

# 테이블 만들고 고치기: DDL

## 면접 질문

::: details Q1. (기본) DDL, DML, DCL, TCL은 각각 무엇을 다루는가?
SQL 문장이 무엇을 다루는지에 따라 붙인 이름이다. DDL은 테이블 같은 틀을 만들고 고치고 없앤다(`CREATE`, `ALTER`, `DROP`). DML은 틀 안의 행을 넣고 읽고 고치고 지운다(`INSERT`, `SELECT`, `UPDATE`, `DELETE`). DCL은 권한을 주고 거두며(`GRANT`, `REVOKE`), TCL은 한 묶음의 일을 확정하거나 취소한다(`COMMIT`, `ROLLBACK`).

`TRUNCATE`는 행을 비우는 문장인데도 DDL로 친다. 행을 하나씩 지우지 않고 빈 테이블을 새로 만들기 때문이다.
:::

::: details Q2. (기본) DELETE, TRUNCATE, DROP은 무엇이 다른가?
치운 뒤에 남는 것이 다르다. DELETE는 고른 행만 지우고, TRUNCATE는 테이블을 남긴 채 행을 모두 비우고, DROP은 테이블까지 없앤다.

DELETE는 자동 번호와 파일 크기를 그대로 두며, 트랜잭션 안에서라면 되돌릴 수 있다. MySQL의 TRUNCATE는 번호를 1로 되돌리고 자리도 돌려주지만 되돌릴 수 없다. PostgreSQL은 TRUNCATE와 DROP도 트랜잭션 안에서 되돌리고, TRUNCATE를 해도 번호는 이어진다.
:::

::: details Q3. (심화) DDL도 ROLLBACK으로 되돌릴 수 있는가?
DBMS마다 다르다. PostgreSQL은 되돌리고 MySQL은 되돌리지 못한다.

MySQL은 DDL의 앞뒤에서 저절로 커밋한다. 그래서 DDL만이 아니라 같은 트랜잭션에서 앞서 넣은 행까지 확정된다. 테이블 여럿을 고치는 스크립트가 중간에 실패하면 앞의 것만 반영된 채 남으므로, 문장을 작게 나누고 되돌리는 문장을 따로 준비한다. PostgreSQL에서는 스크립트를 트랜잭션 하나로 묶어 통째로 되돌리면 된다.
:::

::: details Q4. (심화) 행이 수천만인 테이블에 ALTER TABLE을 돌리기 전에 무엇을 확인하는가?
테이블의 정의만 고치면 되는 일인지, 모든 행을 다시 적어야 하는 일인지를 먼저 확인한다.

MySQL 8.4에서 컬럼을 더하고 빼고 이름을 바꾸는 일은 정의만 고치므로 행이 몇이든 바로 끝난다. 타입을 바꾸는 일은 새 테이블에 모든 행을 옮겨 적고, 그동안 쓰기가 기다린다. 문장 끝에 `ALGORITHM=INSTANT`를 붙이면 옮겨 적어야 하는 일일 때 시작하지 않고 오류를 낸다. 옮겨 적어야 한다면 같은 크기의 사본에서 시간을 재 보고, 쓰기를 막지 않는 방법을 따로 찾는다.
:::

::: details Q5. (심화) 오래된 행을 DELETE로 많이 지웠는데 디스크의 빈 공간이 늘지 않는다. 왜 그런가?
DELETE는 행이 있던 자리에 비었다고 표시만 하고 파일을 줄이지 않기 때문이다. 그 자리는 나중에 들어오는 행이 다시 쓴다.

회원 30만 명을 모두 지워 보아도 32MB짜리 파일은 그대로 32MB였다. 파일을 줄이려면 테이블을 통째로 다시 써야 한다. 모두 비워도 되는 테이블이라면 처음부터 TRUNCATE를 쓴다.
:::

::: info 학습 목표
- SQL 문장을 보고 DDL, DML, DCL, TCL 가운데 어느 갈래인지 가를 수 있다.
- `CREATE TABLE`을 한 줄씩 읽고, 필요한 테이블을 직접 만들 수 있다.
- 컬럼을 더하거나 바꿀 때 이미 있던 행이 어떻게 되는지, 행을 모두 옮겨 적는 일인지 예측할 수 있다.
- 다음 번호와 파일 크기를 근거로 DELETE, TRUNCATE, DROP 가운데 하나를 고를 수 있다.
- 트랜잭션 안에서 돌린 DDL이 MySQL과 PostgreSQL에서 어떻게 되는지 비교할 수 있다.
:::

::: tip 시작하기 전에
행을 하나로 짚는 기본 키는 [6장](/study/database/06-keys)에, 연습할 MySQL과 PostgreSQL을 띄우는 법은 [2장](/study/database/02-first-query)에 있다.
:::

물뿌리개는 언제 들어오느냐는 전화가 또 왔다. 상품 목록에 이름은 있는데 재고는 늘 0이다. 딸기 모종이 60판 필요하다는 손님도 있었다. 남은 것은 40판뿐이다. 소라는 그때마다 들어오면 알려 드리겠다고 하고, 쪽지에 적어 모니터 가장자리에 붙였다. 쪽지가 셋이 되자 누가 먼저 물었는지 헷갈리기 시작했다. 한 장은 책상 밑에서 찾았다.

엑셀 파일을 하나 새로 만들까 하다가 그만두었다. 그렇게 늘어난 파일이 서로 어긋나 애를 먹은 것이 지난봄이다. 그래서 데이터베이스에 적으려는데, 이번에는 적을 곳이 없다. 회원도 주문도 제 테이블이 있지만 누가 무엇을 기다리는지 적을 자리는 여섯 테이블 어디에도 없다. 2장에서는 받은 파일이 테이블을 만들어 주었다. 이제 직접 만들어 볼 차례다.

## 1. SQL의 네 갈래

만드는 문장은 이미 한 번 돌려 보았다. 2장에서 넣은 `shop-mysql.sql`을 편집기로 열면 앞뒤가 또렷하게 갈린다. 앞쪽에는 `CREATE TABLE`로 시작하는 문장이 여섯, 뒤쪽에는 `INSERT`로 시작하는 문장이 여섯이다. 그 가운데 부서 테이블의 것만 옮겼다.

```sql
CREATE TABLE dept (
  id   INT PRIMARY KEY,
  name VARCHAR(20) NOT NULL
);

INSERT INTO dept (id, name) VALUES
  (1, '운영'), (2, '재배'), (3, '배송'), (4, '기획');
```

앞의 문장은 부서를 적을 틀을 만들고, 뒤의 문장은 그 틀에 행 넷을 넣는다. SQL의 문장은 이렇게 무엇을 다루느냐에 따라 갈래가 나뉜다. 틀을 다루는 문장이 **DDL**(Data Definition Language, 데이터 정의어)이다. 만드는 `CREATE`, 고치는 `ALTER`, 없애는 `DROP`이 여기에 든다. 틀 안의 행을 다루는 문장은 **DML**(Data Manipulation Language, 데이터 조작어)이다. 행을 넣는 `INSERT`, 읽는 `SELECT`, 고치는 `UPDATE`, 지우는 `DELETE`가 모두 DML이다.

갈래는 둘이 더 있다. 누가 무엇을 해도 되는지 정하는 `GRANT`와 `REVOKE`는 **DCL**(Data Control Language, 데이터 제어어)이다. 배송 담당에게 주문을 읽는 권한만 주는 일이 그렇고, [59장](/study/database/59-accounts-privileges)에서 배운다. 여러 문장을 한 묶음으로 확정하는 `COMMIT`과 취소하는 `ROLLBACK`은 **TCL**(Transaction Control Language, 트랜잭션 제어어)이다. 이 둘은 5절에서 한 번 써 본다.

![DDL은 테이블의 머리칸에, DML은 행에 닿고, DCL은 테이블로 가는 길목에, TCL은 DML 둘레에 있는 모습](/images/study-database/07-sql-branches-light.png)
![DDL은 테이블의 머리칸에, DML은 행에 닿고, DCL은 테이블로 가는 길목에, TCL은 DML 둘레에 있는 모습](/images/study-database/07-sql-branches-dark.png)

DDL이 닿는 곳은 컬럼의 이름이 적힌 머리칸이고, DML이 닿는 곳은 그 아래의 행이다. DCL은 테이블로 가는 길목을 지키고, TCL은 DML이 한 일을 확정할지 말지를 정한다.

갈래를 알아 두면 얼마나 조심해야 하는지가 보인다. 앱이 손님을 맞을 때마다 보내는 문장은 거의 DML이고, 잘못되어도 건드린 행에서 그친다. DDL은 사람이 마음먹고 돌리는 문장이다. 하나를 잘못 돌리면 그 테이블의 모든 행과, 그 테이블을 쓰는 모든 코드에 탈이 난다.

나누는 선은 책마다 조금 다르다. `SELECT`만 떼어 DQL(Data Query Language)이라고 부르기도 하고, `COMMIT`과 `ROLLBACK`을 DCL에 넣기도 한다. 문장이 무엇을 다루는지 알고 있으면 이름이 달라져도 헷갈리지 않는다.

## 2. 쪽지를 테이블로: CREATE TABLE

연습은 `shop`에서 하지 않는다. 테이블을 고치고 비우다 보면 뒤의 장에서 쓸 데이터까지 건드리기 쉽다. 이번에는 가게의 데이터가 필요 없으니 빈 데이터베이스를 하나 만든다. 대화창에서 `CREATE DATABASE practice;`를 돌리고 `USE practice;`로 옮겨 간다. PostgreSQL의 psql에서는 `USE` 대신 `\c practice`를 쓴다.

쪽지에 적혀 있던 것은 넷이다. 누가 물었나, 무엇을 기다리나, 언제 물었나, 덧붙인 말이 있나. 이것이 하나씩 컬럼이 되고, 맨 앞에는 쪽지를 하나로 짚어 줄 번호를 둔다.

::: tabs

@tab MySQL
```sql
CREATE TABLE restock_alert (
  id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  member_id  INT NOT NULL,
  product_id INT NOT NULL,
  asked_on   DATE NOT NULL,
  memo       VARCHAR(50)
);
```

@tab PostgreSQL
```sql
CREATE TABLE restock_alert (
  id         BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
  member_id  INT NOT NULL,
  product_id INT NOT NULL,
  asked_on   DATE NOT NULL,
  memo       VARCHAR(50)
);
```

:::

첫 줄은 재입고 알림을 적을 테이블을 `restock_alert`라는 이름으로 만들라는 말이다. 괄호 안에는 컬럼을 한 줄에 하나씩 적고 쉼표로 나눈다. 줄마다 이름, 타입, 지킬 규칙의 순서다. 마지막 줄 뒤에는 쉼표가 없다. 컬럼을 더하고 빼다가 여기에 쉼표를 남기면 문법 오류가 난다.

6장에서 번호는 데이터베이스가 매기게 한다고 했다. `id`에 붙은 `AUTO_INCREMENT`가 그 일을 시키는 말이다. 행을 넣을 때 값을 적지 않으면 1부터 차례로 채워 준다. PostgreSQL에서는 `GENERATED ALWAYS AS IDENTITY`라고 적는다. `BIGINT`는 아주 큰 수까지 담는 정수이고, `PRIMARY KEY`는 이 컬럼을 기본 키로 삼겠다는 뜻이다.

`member_id`와 `product_id`에는 회원과 상품의 번호를 적는다. 가리키는 쪽의 타입에 맞춰 `INT`로 했다. `NOT NULL`은 비워 둘 수 없다는 규칙이다. 누가 무엇을 기다리는지 모르는 쪽지는 쓸모가 없으니 둘 다 붙였다. `asked_on`은 날짜를 담는 `DATE`, `memo`는 쉰 글자까지 담는 `VARCHAR(50)`이다. 덧붙인 말은 없을 때도 있어 `NOT NULL`을 붙이지 않았다.

지금은 이만큼만 알고 넘어간다. 타입은 다음 장과 [9장](/study/database/09-date-other-types)에서, 규칙은 [10장](/study/database/10-constraints)에서 하나씩 따져 본다. 가게에 정말 들여놓을 때는 없는 회원의 번호가 들어오지 못하게 외래 키도 걸 텐데, 그것도 10장의 일이다.

이제 쪽지 세 장을 옮긴다. `INSERT`는 앞의 괄호에 컬럼을 적고, 뒤의 괄호마다 그 순서대로 값을 적는다. 자세한 것은 [15장](/study/database/15-dml)에 있다.

```sql
INSERT INTO restock_alert (member_id, product_id, asked_on, memo) VALUES
  (1042, 8, '2026-12-14', '파란색이면 좋겠다'),
  (1041, 8, '2026-12-16', NULL),
  (1046, 4, '2026-12-21', '60판이 필요하다');
```

```sql
SELECT id, member_id, product_id, memo
FROM restock_alert;
```

| id | member_id | product_id | memo |
|---:|---:|---:|---|
| 1 | 1042 | 8 | 파란색이면 좋겠다 |
| 2 | 1041 | 8 | NULL |
| 3 | 1046 | 4 | 60판이 필요하다 |

번호를 적지 않았는데도 1, 2, 3이 매겨졌다. 덧붙인 말이 없던 1041번 회원의 `memo`는 `NULL`이다. 값이 없다는 표시이고, [12장](/study/database/12-null)에서 깊이 들여다본다.

같은 `CREATE TABLE`을 한 번 더 돌리면 어떻게 될까? 방금 넣은 행이 지워질까 걱정하지 않아도 된다. 이름이 겹치면 아무것도 하지 않고 멈춘다.

```text
ERROR 1050 (42S01): Table 'restock_alert' already exists
```

여러 번 돌릴 파일이라면 `CREATE TABLE IF NOT EXISTS`라고 적어 이미 있을 때 지나가게 하기도 한다. 이때 보는 것은 이름뿐이다. 컬럼이 전혀 다른 테이블이 그 이름으로 있어도 조용히 지나가니, 새로 만들어졌다고 믿으면 안 된다.

### 있는 테이블의 정의 읽기

한 줄씩 적을 줄 알게 되었으니 남이 만든 테이블도 읽을 수 있다. `SHOW CREATE TABLE`은 그 테이블을 만드는 문장을 돌려준다. 가게의 상품 테이블을 물어보았다.

```sql
SHOW CREATE TABLE shop.product;
```

```text
CREATE TABLE `product` (
  `id` int NOT NULL,
  `name` varchar(30) NOT NULL,
  `kind` varchar(10) NOT NULL,
  `price` int NOT NULL,
  `stock` int NOT NULL,
  PRIMARY KEY (`id`),
  CONSTRAINT `product_chk_1` CHECK ((`price` > 0)),
  CONSTRAINT `product_chk_2` CHECK ((`stock` >= 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
```

2장의 파일에 적혀 있던 것과 모양이 조금 다르다. 기본 키가 따로 한 줄로 내려왔고, 가격은 0보다 커야 하고 재고는 0보다 작을 수 없다는 두 규칙에 `product_chk_1`, `product_chk_2`라는 이름이 붙었다. 지어 주지 않은 이름은 MySQL이 붙인다. 마지막 줄의 `ENGINE`은 행을 저장하는 방식이고([33장](/study/database/33-pages-buffer-pool)), `CHARSET`은 글자를 적는 방식, `COLLATE`는 글자를 견주고 줄 세우는 규칙이다(8장). psql에서는 `\d product`가 같은 일을 한다.

## 3. 쓰면서 고치기: ALTER TABLE

며칠 시험 삼아 써 보니 모자란 것이 눈에 띄었다. 물뿌리개가 들어와도 몇 개를 빼 두어야 할지 알 수 없었다. 수량을 적을 칸이 없으니 묻는 것도 자꾸 잊었다. 이미 있는 테이블을 고치는 문장은 `ALTER TABLE`이다.

```sql
ALTER TABLE restock_alert ADD COLUMN qty INT NOT NULL DEFAULT 1;
```

`ADD COLUMN` 뒤에는 `CREATE TABLE`의 한 줄을 적듯이 적는다. `DEFAULT 1`은 값을 적지 않으면 1을 넣으라는 뜻이다. 그렇다면 이 컬럼이 없던 때에 들어온 세 행에는 무엇이 들어 있을까?

```sql
SELECT id, member_id, qty
FROM restock_alert;
```

| id | member_id | qty |
|---:|---:|---:|
| 1 | 1042 | 1 |
| 2 | 1041 | 1 |
| 3 | 1046 | 1 |

옛 행도 기본값을 받았다. 60판이 필요한 바람골농장의 1은 고쳐야 하는데, 행을 고치는 `UPDATE`는 15장에서 배운다. `NOT NULL DEFAULT 1`을 떼고 더했다면 세 칸은 모두 NULL이 된다.

탈이 나기 쉬운 것은 `NOT NULL`은 적고 기본값은 빠뜨렸을 때다. PostgreSQL은 옛 행에 넣을 값이 없다며 거절한다. MySQL은 아무 말 없이 0을 넣는다. 0개를 기다리는 손님이 셋 생기는 셈이다. 비워 둘 수 없는 컬럼을 더할 때는 옛 행에 무엇을 넣을지도 함께 정한다.

### 타입과 이름 바꾸기

다음에 걸린 것은 덧붙인 말의 길이다. 한꺼번에 들어오지 않으면 나눠 받아도 괜찮으니 들어오는 대로 먼저 알려 달라는 부탁을 넣어 보니, 쉰 글자를 넘는다며 거절당했다.

```text
ERROR 1406 (22001): Data too long for column 'memo' at row 1
```

칸을 200글자로 넓힌다. 타입을 바꾸는 문장은 두 DBMS가 다르다.

::: tabs

@tab MySQL
```sql
ALTER TABLE restock_alert MODIFY COLUMN memo VARCHAR(200);
```

@tab PostgreSQL
```sql
ALTER TABLE restock_alert ALTER COLUMN memo TYPE VARCHAR(200);
```

:::

MySQL의 `MODIFY`는 타입만 바꾸는 말이 아니라 컬럼의 정의를 통째로 새로 적는 말이다. 그래서 [적지 않은 규칙은 이어지지 않는다](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html). 회원 번호를 더 큰 타입으로 바꾸겠다고 `MODIFY COLUMN member_id BIGINT`까지만 적으면, 붙어 있던 `NOT NULL`이 사라진다. 그날부터 누가 물었는지 모르는 행이 들어와도 막지 못한다.

`memo`라는 이름도 마음에 걸렸다. 배송 담당에게 보여 주었더니 자기가 볼 메모를 적는 칸이냐고 물었다. 손님이 남긴 말이라는 것이 드러나게 바꾼다.

```sql
ALTER TABLE restock_alert RENAME COLUMN memo TO customer_note;
```

이름은 바로 바뀐다. 그리고 옛 이름으로 묻던 쿼리는 그 순간부터 모두 오류를 낸다.

```text
ERROR 1054 (42S22): Unknown column 'memo' in 'field list'
```

소라 혼자 쓰는 테이블이라 다행이었다. 앱이 쓰는 컬럼이었다면 앱의 코드를 바꿔 올릴 때까지 그 화면이 멈춘다. 그러니 이름은 처음에 신경 써서 짓는 것이 가장 싸다. 더는 쓰지 않는 컬럼은 `DROP COLUMN`으로 빼는데, 그 컬럼에 들어 있던 값도 함께 없어진다.

### 행이 셋이 아니라 30만이라면

지금까지의 `ALTER TABLE`은 모두 눈 깜짝할 새 끝났다. 행이 셋뿐이니 당연해 보인다. 33장부터 쓰는 큰 가게의 회원 30만 명을 다른 데이터베이스에 따로 베껴 놓고 같은 일을 해 보았다. 아래의 `member`는 그 사본이다.

```text
mysql> ALTER TABLE member ADD COLUMN phone VARCHAR(20);
Query OK, 0 rows affected (0.03 sec)

mysql> ALTER TABLE member MODIFY COLUMN name VARCHAR(100) NOT NULL;
Query OK, 300000 rows affected (1.56 sec)
```

시간보다 먼저 볼 것은 `rows affected`, 곧 손댄 행의 수다. 컬럼을 더할 때는 0이었다. 회원이 30만 명인데 한 행도 건드리지 않았다. MySQL은 테이블의 정의에 컬럼 하나를 적어 넣고, 옛 행을 읽을 때는 그 칸을 NULL로 치기로 하고 끝냈다. 이렇게 정의만 고쳐서 행이 몇이든 바로 끝내는 방식을 **INSTANT**라고 한다. 컬럼을 더하는 일만이 아니라 빼는 일과 이름을 바꾸는 일도 [이 방식으로 된다](https://dev.mysql.com/doc/refman/8.4/en/innodb-online-ddl-operations.html).

타입을 바꿀 때는 30만이었다. MySQL은 새 정의로 빈 테이블을 하나 만들고, 모든 행을 거기에 옮겨 적은 다음, 옛 테이블과 바꿔치기한다. 이 방식의 이름은 COPY다.

![컬럼을 더하면 정의에 phone 칸만 늘고, 타입을 바꾸면 모든 행을 새 테이블로 옮겨 적는 모습](/images/study-database/07-instant-copy-light.png)
![컬럼을 더하면 정의에 phone 칸만 늘고, 타입을 바꾸면 모든 행을 새 테이블로 옮겨 적는 모습](/images/study-database/07-instant-copy-dark.png)

왼쪽에서 달라진 것은 굵은 테두리를 두른 머리칸 하나다. 오른쪽은 화살표가 행의 수만큼 있다. 1.6초라면 기다릴 만하지만, 화살표가 1,000배로 늘면 셈만으로도 26분이다. 그러니 어느 쪽인지 돌리기 전에 알아야 한다. 문장 끝에 `ALGORITHM=INSTANT`를 붙이면 MySQL이 미리 가려 준다. 정의만 고쳐서 될 일이 아니면 시작하지 않고 거절한다. 방금 넓힌 이름 칸을 도로 줄여 달라고 해 보았다.

```text
mysql> ALTER TABLE member MODIFY COLUMN name VARCHAR(30) NOT NULL, ALGORITHM=INSTANT;
ERROR 1846 (0A000): ALGORITHM=INSTANT is not supported. Reason: Need to rebuild
the table to change column type. Try ALGORITHM=COPY/INPLACE.
```

끝에 나온 INPLACE는 새 테이블로 베끼지 않고 [있던 자리에서 고치는 방식](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html)이다. 칸을 줄이는 일은 이 방식으로도 되지 않으니 남는 길은 COPY뿐이다.

타입을 바꾼다고 늘 모든 행을 옮겨 적는 것은 아니다. 이름 칸을 30글자에서 100글자로 넓힐 때는 옮겨 적었지만, 글자의 길이를 늘리는 일은 행을 건드리지 않고 끝날 때도 있다. 어디서 갈리는지는 다음 장에서 본다.

PostgreSQL에는 이런 표시가 없지만 [사정은 비슷하다](https://www.postgresql.org/docs/18/sql-altertable.html). 기본값이 정해진 컬럼을 더하는 일은 30만 행에서도 2밀리초가 걸리지 않았고, `INT`를 `BIGINT`로 바꾸는 일은 모든 행을 다시 적느라 0.4초가 걸렸다.

## 4. 치우는 세 가지: DELETE, TRUNCATE, DROP

시험은 이만하면 되었다. 소라는 그동안 넣은 세 행을 치우고 쪽지를 처음부터 다시 옮기려고 한다. 이왕이면 번호도 1번부터였으면 좋겠다.

먼저 떠오르는 것은 `DELETE`다. 행을 지우는 DML로, 조건을 붙이면 골라 지우고 조건이 없으면 모두 지운다. 쓰는 법은 15장에서 배운다. 여기서는 모두 지우고 민지네 농장의 쪽지부터 다시 넣는다.

```sql
DELETE FROM restock_alert;

INSERT INTO restock_alert (member_id, product_id, asked_on)
VALUES (1042, 8, '2026-12-14');
```

`SELECT id FROM restock_alert;`로 번호를 물어보니 1이 아니라 4였다. `DELETE`는 행만 지운다. 다음에 내줄 번호는 행이 아니라 테이블에 딸려 있어서, 행이 하나도 없어도 이어서 센다.

번호까지 처음으로 돌리려면 `TRUNCATE`를 쓴다.

```sql
TRUNCATE TABLE restock_alert;

INSERT INTO restock_alert (member_id, product_id, asked_on)
VALUES (1042, 8, '2026-12-14');
```

이번에는 1번이다. `TRUNCATE`는 행을 하나씩 지우지 않는다. 테이블을 버리고 [똑같은 빈 테이블을 새로 만든다](https://dev.mysql.com/doc/refman/8.4/en/truncate-table.html). 번호를 처음부터 다시 세는 것도, 조건을 붙여 일부만 남길 수 없는 것도 그래서다. 행을 비우는 문장인데 DML이 아니라 DDL로 치는 까닭이기도 하다. 다만 PostgreSQL에서는 `TRUNCATE`를 해도 번호가 이어지고, 처음으로 돌리려면 끝에 `RESTART IDENTITY`를 붙인다.

셋째는 `DROP`이다. `DROP TABLE restock_alert;`를 돌리면 행만이 아니라 테이블이 없어진다. 컬럼도, 걸어 둔 규칙도 함께 사라진다. 다시 조회하면 2장에서 이름을 잘못 적었을 때 본 오류 1146이 나온다. 그런 테이블은 없다는 말이다. 앞으로 쓸 테이블이니 여기서는 돌리지 않는다.

![행 셋이 든 테이블에서 DELETE는 빈자리를, TRUNCATE는 빈 테이블을 남기고 DROP은 아무것도 남기지 않는 모습](/images/study-database/07-three-ways-light.png)
![행 셋이 든 테이블에서 DELETE는 빈자리를, TRUNCATE는 빈 테이블을 남기고 DROP은 아무것도 남기지 않는 모습](/images/study-database/07-three-ways-dark.png)

### 지웠는데 디스크는 그대로다

그림에서 `DELETE`와 `TRUNCATE`는 둘 다 행이 없다. 그런데 `DELETE` 쪽에는 빈자리가 남아 있다. 자리가 모자라서 지울 때는 이 차이가 크다.

3절에서 베껴 온 회원 30만 명의 파일은 32MB였다. `DELETE`로 모두 지우고 다시 재어도 32MB다. 행이 있던 자리에 비었다고 표시만 하고, 나중에 들어올 행이 쓰도록 남겨 두기 때문이다. `TRUNCATE`로 비우자 112KB로 줄었다. 걸린 시간도 `DELETE`가 1.4초, `TRUNCATE`는 그 10분의 1쯤이었다.

디스크가 가득 차서 옛 기록을 지웠는데 빈 공간이 늘지 않았다면 이것부터 떠올린다. 지운 뒤에 파일을 줄이려면 [테이블을 통째로 다시 써야 한다](https://dev.mysql.com/doc/refman/8.4/en/optimize-table.html). PostgreSQL도 마찬가지이고, 까닭은 [48장](/study/database/48-mvcc)에서 만난다.

MySQL에서 셋을 고를 때 볼 것을 모았다.

| 볼 것 | DELETE | TRUNCATE | DROP |
|---|---|---|---|
| 갈래 | DML | DDL | DDL |
| 남는 것 | 테이블과 고르지 않은 행 | 빈 테이블 | 없음 |
| 다음 번호 | 이어진다 | 1부터 다시 | 없음 |
| 파일 크기 | 그대로 | 줄어든다 | 없어진다 |

일부만 지울 수 있는 것은 `DELETE`뿐이다. 시험 자료를 통째로 비울 때는 `TRUNCATE`가 맞고, `DROP`은 테이블이 더는 필요 없을 때만 쓴다. 실수를 막아 주는 장치도 하나 있다. 다른 테이블이 외래 키로 가리키는 테이블은 비우려 해도, [없애려 해도](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) 거절된다. `orders`가 가리키는 동안에는 `member`를 잘못 비울 수 없다.

## 5. 되돌릴 수 있을까

방금 비운 것이 연습용이 아니라 진짜 테이블이었다면 어떻게 할까? 데이터베이스에는 한 일을 없던 것으로 돌리는 방법이 있다. `START TRANSACTION`을 먼저 돌리면 그 뒤의 문장들이 한 묶음이 된다. `COMMIT`을 하면 묶음이 확정되고, `ROLLBACK`을 하면 묶음 안에서 한 일이 모두 되돌아간다. 이 묶음을 **트랜잭션**(transaction)이라고 하며 [45장](/study/database/45-transaction-acid)에서 제대로 배운다. `DELETE`로 행을 모두 지웠어도 트랜잭션 안이었다면 `ROLLBACK` 한 번에 그대로 돌아온다.

틀을 고치는 DDL도 그럴까? 손님 한 명을 넣고 알림을 보낸 날짜를 적을 컬럼을 더한 다음, 되돌려 보았다.

```sql
START TRANSACTION;

INSERT INTO restock_alert (member_id, product_id, asked_on)
VALUES (1044, 8, '2026-12-22');

ALTER TABLE restock_alert ADD COLUMN sent_on DATE;

ROLLBACK;
```

MySQL은 `ROLLBACK`에 `Query OK`라고 답했다. 그런데 테이블을 열어 보면 되돌아간 것이 없다.

```sql
SELECT id, member_id, sent_on
FROM restock_alert;
```

| id | member_id | sent_on |
|---:|---:|---|
| 1 | 1042 | NULL |
| 2 | 1044 | NULL |

`sent_on` 컬럼만 남은 것이 아니다. 그보다 먼저 넣은 1044번 회원의 행까지 확정되었다. MySQL은 DDL을 만나면 [그때까지 한 일을 저절로 커밋하고](https://dev.mysql.com/doc/refman/8.4/en/implicit-commit.html), DDL을 마친 뒤에 한 번 더 커밋한다. 적지 않아도 일어나는 이 커밋을 암묵적 커밋(implicit commit)이라고 한다. `ROLLBACK`이 왔을 때는 되돌릴 것이 이미 하나도 없었다.

![MySQL은 ALTER TABLE 앞뒤에서 저절로 커밋해 모두 남고, PostgreSQL은 트랜잭션 전체가 되돌아가는 모습](/images/study-database/07-ddl-rollback-light.png)
![MySQL은 ALTER TABLE 앞뒤에서 저절로 커밋해 모두 남고, PostgreSQL은 트랜잭션 전체가 되돌아가는 모습](/images/study-database/07-ddl-rollback-dark.png)

색을 칠한 띠가 트랜잭션이 열려 있는 동안이다. PostgreSQL의 띠는 `ALTER TABLE`을 지나 `ROLLBACK`까지 이어진다. 그래서 같은 문장을 돌리면 1044번의 행도 `sent_on` 컬럼도 없던 일이 된다. `TRUNCATE`와 `DROP TABLE`도 [트랜잭션 안에서라면 되돌아온다](https://wiki.postgresql.org/wiki/Transactional_DDL_in_PostgreSQL:_A_Competitive_Analysis). 되돌릴 수 없는 것은 데이터베이스를 통째로 만들거나 없애는 일 정도다.

이 차이는 여러 테이블을 한꺼번에 고치는 날 드러난다. 문장 다섯 개짜리 파일이 셋째에서 실패했다고 하자. PostgreSQL에서는 통째로 되돌린 다음 고쳐서 다시 돌리면 된다. MySQL에서는 앞의 둘이 이미 반영되어 있다. 처음부터 다시 돌리면 이번에는 첫째 문장이 이미 있는 컬럼이라며 멈춘다. 그래서 MySQL에서는 파일을 작게 나누고, 문장마다 되돌리는 문장을 함께 적어 둔다.

그래도 없앤 행은 되돌리는 문장으로 살릴 수 없다. MySQL에서 `TRUNCATE`나 `DROP TABLE`을 돌린 뒤에 남는 길은 백업과 그 뒤의 로그뿐이다([58장](/study/database/58-restore-pitr)). 이 두 문장을 치기 전에는 지금 어느 데이터베이스에 들어와 있는지부터 본다. `SELECT DATABASE();`가 이름을 알려 준다.

## 6. 운영 중인 테이블을 고칠 때

연습용 테이블은 소라 혼자 쓴다. 가게의 테이블은 손님들이 함께 쓴다. 회원 30만 명의 사본에서 이름 칸을 넓히는 동안, 다른 창 둘을 열어 하나로는 회원을 조회하고 하나로는 새 회원을 넣어 보았다.

조회는 2밀리초 만에 답이 왔다. 새 회원은 달랐다. `ALTER TABLE`이 끝날 때까지 0.6초를 기다렸다가 들어갔다. 행을 옮겨 적는 사이에 원본이 바뀌면 새 테이블과 어긋나므로, MySQL이 [쓰기를 세워 둔 것이다](https://dev.mysql.com/doc/refman/8.4/en/alter-table.html). 26분이 걸리는 테이블이라면 26분 동안 아무도 가입하지 못한다. `orders`였다면 그동안 주문을 한 건도 받지 못한다.

INSTANT로 되는 일이라고 마음을 놓을 수도 없다. 정의를 고치는 짧은 순간에는 그 테이블을 혼자 써야 해서, 누가 오래 읽고 있으면 끝나기를 기다린다. 더 큰 문제는 그 뒤에 온 손님들까지 `ALTER TABLE` 뒤로 줄을 선다는 것이다. 내가 쓰는 동안 남이 함께 건드리지 못하게 잠그는 장치를 락이라고 하는데, 왜 그 뒤로 줄을 서는지는 [49장](/study/database/49-locks)에서 풀린다.

그때까지는 세 가지를 지킨다.

1. 같은 크기의 사본에서 먼저 돌려 `rows affected`와 걸린 시간을 본다.
2. 운영에서 돌릴 문장에는 `ALGORITHM=INSTANT`를 붙인다. 거절당하면 거기서 멈추고 다시 생각한다.
3. 손님이 적은 때에 돌리고, 돌린 문장은 파일로 남긴다.

모든 행을 다시 적어야 하는데 가게를 멈출 수 없다면, 새 컬럼을 더해 조금씩 옮기는 길이 있다. 그 순서와, 고친 문장들을 차례대로 관리하는 도구는 [DB 성능 최적화 9장](/study/db-optimization/09-migration)에서 다룬다.

::: tip 핵심 정리
- DDL은 테이블의 틀을, DML은 틀 안의 행을 다룬다. DCL은 권한을, TCL은 확정과 취소를 맡는다.
- `CREATE TABLE`의 한 줄은 이름, 타입, 지킬 규칙의 순서로 적는다. 번호는 `AUTO_INCREMENT`나 `IDENTITY`로 저절로 매긴다.
- 컬럼을 더하고 빼고 이름을 바꾸는 일은 정의만 고친다. 타입을 바꾸는 일은 모든 행을 옮겨 적고, 그동안 쓰기가 기다린다.
- DELETE는 행만 지워 다음 번호와 파일 크기가 그대로다. TRUNCATE는 빈 테이블을 새로 만들고, DROP은 테이블까지 없앤다.
- MySQL은 DDL의 앞뒤에서 저절로 커밋하므로 되돌릴 수 없다. PostgreSQL은 DDL도 트랜잭션 안에서 되돌린다.
:::

## 문제로 확인하기

::: quiz 확인
MySQL의 `visit_log`는 `id`가 `AUTO_INCREMENT`인 테이블이다. 새로 만든 이 테이블에 네 행을 넣고 `TRUNCATE TABLE visit_log;`로 비웠다. 다시 두 행을 넣고, 이번에는 `DELETE FROM visit_log;`로 모두 지웠다. 그다음에 넣은 한 행의 `id`는 얼마인가?

답: 3 | 3번 | 셋

`TRUNCATE`가 번호를 처음으로 돌려놓았으므로 이어서 넣은 두 행은 1번과 2번이다. `DELETE`는 행만 지우고 번호는 건드리지 않으니 다음은 3번이다.

1이라고 답했다면 `DELETE`도 번호를 되돌린다고 본 것이다. 7이라고 답했다면 `TRUNCATE`를 해도 번호가 이어진다고 본 것인데, PostgreSQL에서라면 그 답이 맞다.
:::

::: quiz 확인
행이 셋 있는 `coupon` 테이블에서 아래 SQL을 돌렸다. 끝난 뒤 `coupon`의 행은 MySQL에서 (ㄱ)개, PostgreSQL에서 (ㄴ)개다. 빈칸에 들어갈 수를 적어라.

```sql
START TRANSACTION;
INSERT INTO coupon (code) VALUES ('SPRING10');
INSERT INTO coupon (code) VALUES ('SPRING20');
ALTER TABLE coupon ADD COLUMN used_on DATE;
ROLLBACK;
```

답: ㄱ = 5 | 5개 | 5행 / ㄴ = 3 | 3개 | 3행

MySQL은 `ALTER TABLE`을 돌리기 전에 그때까지 한 일을 저절로 커밋한다. 두 행이 이때 확정되므로 뒤늦은 `ROLLBACK`은 되돌릴 것이 없고, 셋에 둘을 더한 다섯이 남는다.

PostgreSQL은 DDL까지 트랜잭션에 넣어 함께 되돌린다. 새로 넣은 두 행도 `used_on` 컬럼도 사라지고 처음의 셋만 남는다.
:::

::: quiz 확인
회원이 3,000만 명인 MySQL 8.4의 `member` 테이블에 할 일이 넷 있다. 이 가운데 모든 행을 옮겨 적느라 오래 걸리고, 그동안 가입을 막는 것은?

1. `ALTER TABLE member ADD COLUMN birthday DATE;`
2. `ALTER TABLE member MODIFY COLUMN visits BIGINT NOT NULL;` (지금은 `INT NOT NULL`)
3. `ALTER TABLE member RENAME COLUMN fax TO fax_no;`
4. `ALTER TABLE member DROP COLUMN fax;`

답: 2

타입을 바꾸면 새 정의로 만든 테이블에 3,000만 행을 모두 옮겨 적는다. 그동안 원본이 바뀌면 안 되므로 새 회원을 넣는 일은 끝날 때까지 기다린다.

나머지 셋은 테이블의 정의만 고치는 일이라 행이 몇이든 바로 끝난다. 다만 빠르다고 가벼운 것은 아니다. 3번을 돌리면 `fax`를 읽던 쿼리가 그 순간부터 오류를 내고, 4번을 돌리면 들어 있던 값을 되찾을 수 없다.
:::

## 다음 챕터

알림을 보내려면 손님의 전화번호가 있어야 한다. 전화번호는 숫자로만 되어 있으니 `INT`로 저장하면 될까? [알맞은 타입 고르기: 숫자와 글자](/study/database/08-number-text-types)는 그렇게 했다가 문자가 하나도 가지 않은 날에서 시작한다.
