---
title: "틀린 값이 못 들어오게: 제약 조건"
description: "없는 회원의 주문, 겹친 이메일, 모자란 재고를 일부러 넣어 보며 데이터베이스가 무엇으로 막는지 본다. 부모 행을 지울 때의 동작을 고르고, 규칙을 앱과 데이터베이스 가운데 어디에 둘지 정한다."
date: 2026-12-24
tags: [데이터베이스, 제약 조건, 무결성, 외래 키]
prev: /study/database/09-date-other-types
next: /study/database/11-select-where
---

# 틀린 값이 못 들어오게: 제약 조건

## 면접 질문

::: details Q1. (기본) 무결성에는 어떤 것이 있고, SQL로는 무엇으로 지키는가?
무결성은 데이터가 정해진 규칙에 맞고 서로 어긋나지 않는 상태다. 개체 무결성은 기본 키가 비지 않고 겹치지 않는다는 약속이고 `PRIMARY KEY`로 지킨다. 참조 무결성은 외래 키가 가리키는 행이 실제로 있다는 약속이고 `FOREIGN KEY`로 지킨다. 도메인 무결성은 칸의 값이 그 컬럼에 정해진 범위를 벗어나지 않는다는 약속이고 타입, `NOT NULL`, `CHECK`로 지킨다.
:::

::: details Q2. (기본) UNIQUE를 건 컬럼에 NULL을 여러 번 넣을 수 있는가?
MySQL과 PostgreSQL에서는 넣을 수 있다. NULL은 모른다는 표시라서 둘이 같다고 말할 수 없고, 그래서 겹친 것으로 치지 않는다. 이메일이 없는 회원이 여럿이어도 UNIQUE에 걸리지 않는 까닭이다. SQL Server는 [하나만 받고](https://learn.microsoft.com/en-us/sql/relational-databases/tables/unique-constraints-and-check-constraints), PostgreSQL도 `NULLS NOT DISTINCT`를 붙이면 하나만 받는다. 겹쳐도 안 되고 비어도 안 되면 NOT NULL을 함께 건다.
:::

::: details Q3. (기본) 부모 행을 지우면 자식 행은 어떻게 되는가? 무엇을 보고 고르는가?
외래 키의 `ON DELETE`에 적은 대로 된다. 적지 않으면 자식이 남아 있는 부모는 지워지지 않는다. CASCADE는 자식도 함께 지우고, SET NULL은 자식을 남긴 채 가리키던 칸을 비운다. 부모가 없어진 뒤에 자식에게 뜻이 남는지를 보고 고른다. 주문에 담긴 상품처럼 부모의 일부면 CASCADE, 회원의 주문처럼 따로 남아야 할 기록이면 RESTRICT, 직원의 부서처럼 없어도 되는 정보면 SET NULL이다. CASCADE는 함께 지운 자식의 수를 알려 주지 않으므로 조심해서 쓴다.
:::

::: details Q4. (기본) 앱에서 이미 검사하는데 왜 데이터베이스에도 제약을 거는가?
앱의 검사를 거치지 않는 길이 있기 때문이다. 밤에 도는 프로그램, 다른 서비스, 사람이 직접 친 SQL이 그렇다. 동시에 들어온 요청도 앱의 검사만으로는 막지 못한다. 두 요청이 거의 같은 때에 같은 이메일을 찾아보면 둘 다 없다는 답을 듣고 둘 다 넣는다. UNIQUE가 있으면 나중에 넣은 쪽이 오류를 받는다. 앱의 검사는 손님에게 알려 주려고, 데이터베이스의 제약은 마지막 문으로 둔다.
:::

::: details Q5. (심화) 외래 키를 걸지 않는 회사가 있다. 까닭과 대가는 무엇인가?
까닭은 셋으로 모인다. 쓸 때마다 부모가 있는지 확인하는 비용이 들고, 데이터를 여러 서버에 나누면 서버를 넘는 외래 키를 걸 수 없고, 큰 테이블을 멈추지 않고 고치는 도구 가운데 외래 키를 지원하지 않는 것이 있다. 대가는 없는 회원의 주문 같은 어긋난 행을 코드가 책임져야 하고, 생겨도 아무도 알려 주지 않는다는 것이다. 서버 한 대로 감당되는 동안에는 걸어 두고, 정말 부담인지 재 본 다음에 떼는 것이 순서다.
:::

::: details Q6. (심화) `CHECK (price > 0)`을 걸었는데 값이 빈 행이 들어갔다. 왜인가?
CHECK는 조건이 거짓일 때만 막기 때문이다. 값이 NULL이면 0보다 큰지 알 수 없으므로 조건은 참도 거짓도 아닌 모름이 되고, 모르는 것은 틀렸다고 보지 않아 통과한다. 값이 꼭 있어야 하면 NOT NULL을 함께 건다. MySQL 8.0.16보다 오래된 판이라면 까닭이 하나 더 있다. 그때는 CHECK를 [읽기만 하고 검사하지 않았다](https://dev.mysql.com/doc/refman/8.0/en/create-table-check-constraints.html).
:::

::: info 학습 목표
- 개체, 참조, 도메인 무결성이 어떤 잘못을 막는지 SQL의 제약과 짝지어 설명할 수 있다.
- 제약이 걸린 테이블에 넣는 문장을 보고 어느 것이 왜 거절될지 예측할 수 있다.
- 부모 행을 지울 때의 동작을 두 테이블의 관계에 맞게 고를 수 있다.
- 앱의 검사만으로 막지 못하는 경우를 예로 들어 설명할 수 있다.
- 외래 키를 걸지 말지 까닭과 대가를 견주어 정할 수 있다.
:::

::: tip 시작하기 전에
기본 키와 외래 키는 [6장](/study/database/06-keys)에, 테이블을 만들고 고치는 법은 [7장](/study/database/07-ddl)에 있다.
:::

민지네 농장이 전화로 주문을 넣었다. 마침 주문 화면을 고치는 중이라, 소라는 SQL로 직접 적어 넣었다.

```sql
INSERT INTO orders (id, member_id, ordered_at, status)
VALUES (20419, 1402, '2026-12-22 10:05:00', 'paid');
```

```text
ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`shop`.`orders`, CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`member_id`) REFERENCES `member` (`id`))
```

민지네 농장은 1042번인데 숫자 둘을 바꿔 1402라고 쳤다. 그런 회원은 없다. 1장의 엑셀이었다면 그대로 적혔을 것이다. '민지농장'이라고 쓴 줄도 말없이 받던 파일이다. 모종을 싣고 나가는 날에야 누구의 주문인지 모르는 줄이 나왔을 텐데, 이번에는 적히기도 전에 거절당했다.

## 1. 무결성이라는 약속

누가 막았는지는 오류 문장의 끝에 적혀 있다. `FOREIGN KEY (member_id) REFERENCES member (id)`는 `orders`를 만들 때 적어 둔 줄이다. `member_id`에는 `member`에 있는 번호만 적겠다고 미리 약속해 두었고, 데이터베이스가 그 약속을 지켰다. 이렇게 테이블에 걸어 두고 어기는 값을 받지 않게 하는 규칙을 **제약 조건**(constraint)이라고 한다.

제약 조건이 지키려는 것은 데이터가 정해진 규칙에 맞고 서로 어긋나지 않는 상태다. 흠이 없다는 뜻으로 **무결성**(integrity)이라고 부르며, 무엇이 어긋나지 않아야 하는지에 따라 셋으로 나눈다.

- 개체 무결성(Entity Integrity): 기본 키는 비지 않고 겹치지 않는다
- 참조 무결성(Referential Integrity): 외래 키가 가리키는 행이 실제로 있다
- 도메인 무결성(Domain Integrity): 칸의 값이 그 컬럼의 도메인을 벗어나지 않는다

![주문의 상태는 도메인 무결성, 회원의 번호는 개체 무결성, 둘을 잇는 화살표는 참조 무결성이 지키는 모습](/images/study-database/10-integrity-light.png)
![주문의 상태는 도메인 무결성, 회원의 번호는 개체 무결성, 둘을 잇는 화살표는 참조 무결성이 지키는 모습](/images/study-database/10-integrity-dark.png)

소라가 넣으려던 20419번은 가운데의 약속을 어겼다. 1402번 회원이 없으니 화살표가 닿을 곳이 없다. 회원의 번호가 둘이 같았다면 오른쪽의 약속이, 상태에 `cancelled`가 적혔다면 왼쪽의 약속이 깨진다. 도메인은 5장에서 본 대로 한 컬럼에 들어와도 되는 값을 모두 모은 것이다.

정보처리기사에서는 이 셋의 이름을 그대로 묻는다. 여기에 고유 무결성(겹치지 않는다), NULL 무결성(비우지 않는다), 사용자 정의 무결성(업무에서 정한 규칙을 지킨다)을 더해 나누기도 한다. SQL에서 이 약속을 적는 말은 다섯이다.

| SQL의 제약 | 막는 것 | 지키는 무결성 |
|---|---|---|
| `NOT NULL` | 빈칸 | 도메인, NULL |
| `UNIQUE` | 겹친 값 | 고유 |
| `PRIMARY KEY` | 비거나 겹친 번호 | 개체 |
| `CHECK` | 조건에 어긋난 값 | 도메인, 사용자 정의 |
| `FOREIGN KEY` | 없는 행을 가리키는 값 | 참조 |

모두 실습 파일에 이미 들어 있으니 하나씩 일부러 어겨 보자. 거절당하지 않고 들어가는 값도 있어서 가게의 자료가 흐트러질 수 있다. `shop_test`라는 데이터베이스를 새로 만들고, 2장의 실습 파일을 한 번 더 넣어 거기서 한다. 오류 문장은 MySQL의 것을 싣는다. PostgreSQL은 말이 다를 뿐 막는 자리는 대개 같고, 다른 곳은 그때 밝힌다.

## 2. 비우지 않기, 겹치지 않기

회원 테이블은 이렇게 만들었다.

```sql
CREATE TABLE member (
  id        INT PRIMARY KEY,
  name      VARCHAR(30) NOT NULL,
  region    VARCHAR(20),
  email     VARCHAR(100) UNIQUE,
  joined_on DATE NOT NULL
);
```

`NOT NULL`이 붙은 컬럼은 비워 둘 수 없다. 이름을 빠뜨리고 회원을 넣어 보자.

```sql
INSERT INTO member (id, joined_on)
VALUES (1047, '2026-12-22');
```

```text
ERROR 1364 (HY000): Field 'name' doesn't have a default value
```

이름을 주지 않았고, 그럴 때 대신 넣을 값도 정해 두지 않았다는 말이다. 이름 자리에 `NULL`이라고 적어 넣으면 `Column 'name' cannot be null`이라고 조금 다르게 말하며 막는다. 반면 빈 글자 `''`는 통과한다. 길이가 0일 뿐 엄연한 글자라서 비어 있는 것으로 치지 않는다.

`region`과 `email`에는 `NOT NULL`이 없다. 지역을 적지 않은 바람골농장도, 이메일이 없는 들꽃마을도 회원으로 받겠다는 뜻이다. 비어도 되는 컬럼은 이렇게 까닭이 있을 때만 연다. 빈칸이 섞이면 조건을 쓰고 셈하는 일이 까다로워지기 때문인데, 그 이야기는 [12장](/study/database/12-null)에서 한다.

### 이메일은 하나씩, 빈칸은 여럿

`email`에 붙은 `UNIQUE`는 같은 값이 둘일 수 없다는 약속이다. 민지가 가입한 것을 잊고 같은 이메일로 다시 가입하려 하면 이렇게 막힌다.

```text
ERROR 1062 (23000): Duplicate entry 'minji@customer.example' for key 'member.email'
```

그렇다면 이메일이 없는 회원은 한 곳만 받을 수 있을까? 들꽃마을의 이메일이 이미 비어 있으니, 그런 회원을 하나 더 넣어 보면 안다.

```sql
INSERT INTO member (id, name, region, joined_on)
VALUES (1047, '솔밭농원', '전남', '2026-12-22');

SELECT id, name, email
FROM member
WHERE email IS NULL;
```

| id | name | email |
|---:|---|---|
| 1045 | 들꽃마을 | NULL |
| 1047 | 솔밭농원 | NULL |

둘 다 들어 있다. `IS NULL`은 비어 있는지를 묻는 조건이다. NULL은 값이 아니라 모른다는 표시라서, 두 곳의 이메일을 모두 모르는데 둘이 같다고 할 수는 없다. 그래서 겹친 것으로 치지 않는다. 어디서나 그런 것은 아니다. SQL Server는 빈칸도 하나만 받고, PostgreSQL에서는 [`UNIQUE NULLS NOT DISTINCT`](https://www.postgresql.org/docs/18/ddl-constraints.html)라고 적으면 그렇게 된다.

첫 글자만 대문자로 바꾼 `Minji@customer.example`에는 두 DBMS의 답이 갈린다. MySQL은 겹친다며 막고 PostgreSQL은 받는다. 대소문자를 같게 볼지를 정하는 8장의 콜레이션이 다르기 때문이다. PostgreSQL에서도 막으려면 인덱스를 직접 만든다. `UNIQUE`는 같은 값이 이미 있는지 빨리 찾으려고 속에 인덱스를 두는데, 그 인덱스를 손으로 만들면 무엇끼리 견줄지도 정할 수 있다. `CREATE UNIQUE INDEX member_email_lower ON member (lower(email));`이라고 적으면 소문자로 바꾼 값끼리 겹치는지 본다.

`id`의 `PRIMARY KEY`에는 지금까지 본 둘이 다 들어 있다. 비울 수도 겹칠 수도 없다. 6장에서 20418번 주문에 토마토 모종을 한 번 더 담으려다 `Duplicate entry '20418-1'`을 만난 것도 기본 키가 막은 것이었다.

## 3. 값의 범위: CHECK와 DEFAULT

딸기 모종은 40판이 남았는데 60판을 찾는 손님이 있었다. 준호가 재고를 확인하지 않고 60을 빼 버리면 어떻게 될까? 이미 있는 행의 값을 고치는 `UPDATE`는 [15장](/study/database/15-dml)에서 배우고, 여기서는 무엇이 막는지만 본다.

```sql
UPDATE product
SET stock = stock - 60
WHERE id = 4;
```

```text
ERROR 3819 (HY000): Check constraint 'product_chk_2' is violated.
```

재고가 -20판이 될 뻔했다. 막은 것은 `stock`에 붙은 `CHECK (stock >= 0)`이다. **CHECK**는 괄호 안의 조건이 거짓이 되는 값을 받지 않는다. 새 행을 넣을 때만이 아니라 있는 행을 고칠 때도 본다.

아쉬운 것은 오류 문장이다. `product_chk_2`는 7장에서 본 대로 MySQL이 붙인 이름이라, 이것만 보고는 무슨 규칙을 어겼는지 알 수 없다. 그래서 규칙을 달 때는 이름도 지어 준다.

### 주문 상태에 규칙 달기

9장에서 미뤄 둔 일이 있다. `orders.status`에는 아무 규칙이 없어서 `cancelled`도 들어갔다. 그때처럼 잘못 적힌 주문을 하나 넣어 두고, 이미 있는 테이블에 규칙을 달아 보자.

```sql
INSERT INTO orders (id, member_id, ordered_at, status)
VALUES (20419, 1041, '2026-12-22 10:05:00', 'cancelled');

ALTER TABLE orders
  ADD CONSTRAINT orders_status_known
  CHECK (status IN ('paid', 'shipping', 'done', 'canceled'));
```

```text
ERROR 3819 (HY000): Check constraint 'orders_status_known' is violated.
```

`IN`은 괄호 안의 넷 가운데 하나여야 한다는 조건이다. 그런데 규칙을 다는 문장부터 거절당했다. 새 규칙은 이미 들어 있는 행에도 맞아야 하는데 20419번이 어기고 있어서다. 그 행의 상태를 `canceled`로 고친 다음 다시 돌리면 규칙이 달리고, 그 뒤로는 `cancelled`가 들어오지 못한다. 이번에는 오류에 나온 이름만 보고도 무엇이 틀렸는지 안다.

고칠 행이 하나라서 쉬웠다. 규칙 없이 몇 해를 쌓은 테이블이라면 어긋난 행이 수천 개일 수 있고, 저마다 무엇으로 고쳐야 맞는지 아는 사람도 남아 있지 않다. 게다가 MySQL은 CHECK를 더할 때 7장에서 본 COPY 방식을 쓴다. 모든 행을 옮겨 적는 동안 주문을 받지 못한다. 규칙은 테이블을 만들 때 함께 적는 것이 가장 싸다.

대문자로 적은 `PAID`는 어떨까? MySQL에서는 통과한다. 이메일에서 본 것처럼 대소문자를 같게 견주기 때문이다. 이것까지 가려야 하면 `status` 컬럼의 콜레이션을 대소문자를 가리는 것으로 정해 둔다.

### 그 행 바깥은 보지 못한다

CHECK가 보는 것은 지금 넣거나 고치는 그 행뿐이다. 그래서 재고보다 많이 담지 못하게 하는 규칙은 적을 수 없다. 수량은 `order_item`에 있고 재고는 `product`에 있어서, [다른 테이블을 들여다봐야 하기 때문이다](https://dev.mysql.com/doc/refman/8.4/en/create-table-check-constraints.html). 이런 규칙은 주문을 받는 코드가 지키고, 그 방법은 [52장](/study/database/52-stock-concurrency)에서 다룬다.

같은 테이블의 다른 행도 보지 못한다. 온실 한 동을 같은 기간에 두 농장에 빌려주지 않는다는 규칙이 그렇다. PostgreSQL 18부터는 이런 규칙에 맞춘 문법이 생겼다. PostgreSQL에는 시작과 끝을 한 칸에 담는 기간 타입이 있는데, 그런 컬럼을 기본 키에 넣고 [`WITHOUT OVERLAPS`](https://www.postgresql.org/docs/18/sql-createtable.html)를 붙이면 기간이 겹치는 행을 받지 않는다. MySQL에는 없어서 코드가 지켜야 한다.

### 모르는 값은 틀렸다고 하지 않는다

CHECK에는 걸려 넘어지기 쉬운 자리가 하나 있다. 상품마다 한 번에 몇 판부터 팔지를 정하기로 하고, 1보다 작을 수 없다는 규칙과 함께 컬럼을 더했다.

```sql
ALTER TABLE product
  ADD COLUMN min_qty INT CHECK (min_qty >= 1);

SELECT id, name, min_qty
FROM product
WHERE id <= 3;
```

| id | name | min_qty |
|---:|---|---:|
| 1 | 토마토 모종 | NULL |
| 2 | 고추 모종 | NULL |
| 3 | 상추 모종 | NULL |

0을 넣으면 거절하면서 빈칸은 그대로 두었다. 몇 판부터 파는지 모르니 그 값이 1보다 작은지도 알 수 없다. CHECK는 조건이 거짓일 때만 막으므로, 참인지 거짓인지 모르는 값은 [틀렸다고 하지 않고 들여보낸다](https://www.postgresql.org/docs/18/ddl-constraints.html). 참도 거짓도 아닌 이 '모름'은 12장에서 제대로 배운다. 여기서는 값이 꼭 있어야 하는 컬럼이라면 CHECK만으로 모자라고 `NOT NULL`을 함께 걸어야 한다는 것만 가져간다. 실습 파일에서 `price`와 `stock`에 둘이 나란히 붙어 있는 까닭이다.

`NOT NULL`을 걸려면 이미 있는 상품 여덟 행의 칸부터 채워야 한다. 7장에서 `qty`에 붙였던 **DEFAULT**가 여기서도 그 일을 한다. 값을 적지 않으면 정해 둔 값을 대신 넣는다. 방금 만든 `min_qty`와 견주어 보려고, 이번에는 처음부터 기본값을 붙인 컬럼을 `min_order`라는 이름으로 하나 더 만든다.

```sql
ALTER TABLE product
  ADD COLUMN min_order INT NOT NULL DEFAULT 1 CHECK (min_order >= 1);
```

이렇게 더하면 여덟 행이 모두 1로 채워지고, 앞으로 넣는 상품도 따로 적지 않으면 1이 된다. DEFAULT는 값을 적지 않았을 때만 나선다. `NULL`이라고 적어 넣으면 1로 바꿔 주지 않고 `NOT NULL`에 걸린다.

## 4. 외래 키가 막는 것

처음의 1402번으로 돌아가자. 외래 키는 두 방향에서 온 잘못을 막는다. 없는 회원을 가리키는 주문이 들어오는 것이 하나이고, 주문이 가리키고 있는 회원을 지우는 것이 다른 하나다. 민지네 농장의 행을 지워 보자.

```sql
DELETE FROM member
WHERE id = 1042;
```

```text
ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`shop_test`.`orders`, CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`member_id`) REFERENCES `member` (`id`))
```

오류 문장은 가리키는 쪽을 자식(child), 가리켜지는 쪽을 부모(parent)라고 부른다. 주문이 자식이고 회원이 부모다. 소라의 실수를 막은 1452는 부모가 없는 자식이 들어오는 것을, 1451은 자식이 남은 부모가 나가는 것을 막은 오류다. 주문을 한 번도 하지 않은 들꽃마을은 가리키는 자식이 없으니 아무 말 없이 지워진다.

지워도 되는지 답하려면 그 회원의 주문이 남아 있는지부터 찾아야 한다. 이런 것을 빨리 찾게 해 주는 것이 [34장](/study/database/34-btree-index)에서 배울 인덱스다. 기본 키와 UNIQUE에는 두 DBMS가 모두 인덱스를 저절로 만든다. 외래 키에는 MySQL만 [만들어 주고](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html) PostgreSQL은 [만들지 않으므로](https://www.postgresql.org/docs/18/ddl-constraints.html), 주문이 많은 가게라면 직접 만든다.

### 부모가 사라질 때

막는 것만이 답은 아니다. 조직을 고쳐 재배 부서를 없애기로 했다면, 그 부서의 직원은 어떻게 되어야 할까? 외래 키를 걸 때 `FOREIGN KEY (dept_id) REFERENCES dept (id) ON DELETE SET NULL`처럼 `ON DELETE` 뒤에 적어 정한다.

![재배 부서를 지울 때 RESTRICT는 막고, CASCADE는 직원까지 지우고, SET NULL은 직원의 부서 칸을 비우는 모습](/images/study-database/10-fk-actions-light.png)
![재배 부서를 지울 때 RESTRICT는 막고, CASCADE는 직원까지 지우고, SET NULL은 직원의 부서 칸을 비우는 모습](/images/study-database/10-fk-actions-dark.png)

**RESTRICT**는 자식이 남아 있으면 부모를 지우지 못하게 한다. 아무것도 적지 않으면 이렇게 움직인다. **CASCADE**는 자식까지 함께 지우고, **SET NULL**은 자식을 남긴 채 가리키던 칸만 비운다.

어느 쪽으로 할지는 외래 키마다 따로 정한다. 그래서 실습 데이터의 `dept_id`에만 CASCADE를 걸고 재배 부서를 지우면 MySQL은 1451로 막는다. 도윤과 민서의 `manager_id`도 준호를 가리키는데, 그쪽 외래 키에는 아무것도 적지 않았기 때문이다. PostgreSQL은 문장이 다 끝난 다음에 살피므로, 세 사람이 함께 지워져 걸릴 것이 없다.

고를 때는 부모가 없어진 뒤에도 자식에게 뜻이 남는지를 본다. 주문이 사라지면 거기에 담긴 상품 목록만으로는 아무 뜻이 없다. 이렇게 부모의 일부인 자식에는 CASCADE가 어울린다. 회원이 떠나도 주문은 매출로 남아야 하니 `orders`에는 RESTRICT가 맞다. 그러면 주문이 있는 회원의 행은 지워지지 않으므로, 떠난 회원의 이름과 이메일을 어떻게 치울지는 따로 정해야 한다([29장](/study/database/29-logical-design)). 부서는 없어도 되는 정보라서 직원에게는 SET NULL을 쓸 수 있다. PostgreSQL의 문서도 [같은 기준을 권한다](https://www.postgresql.org/docs/18/ddl-constraints.html).

CASCADE는 편한 만큼 조심해서 쓴다. `order_item`의 외래 키를 CASCADE로 바꿔 걸고 20411번 주문을 지우면 MySQL은 이렇게 답한다.

```text
Query OK, 1 row affected
```

담긴 상품 세 행도 함께 사라졌는데 세어 준 것은 주문 한 행뿐이다. 지워진 자식이 또 다른 테이블의 부모이고 거기에도 CASCADE가 걸려 있으면 그 아래까지 번진다. 그래서 주문처럼 남아야 하는 기록은 아예 지우지 않고 상태만 바꾼다. 이 이야기도 29장에서 이어진다.

정보처리기사에서는 둘을 더해 다섯을 묻는다. NO ACTION은 아무것도 적지 않았을 때의 이름이다. 자식이 남은 부모를 막는 것은 RESTRICT와 같고, MySQL에서는 [다른 점이 없다](https://dev.mysql.com/doc/refman/8.4/en/create-table-foreign-keys.html). PostgreSQL에서는 NO ACTION일 때만 그 검사를 [트랜잭션의 끝으로 미룰 수 있다](https://www.postgresql.org/docs/18/ddl-constraints.html). SET DEFAULT는 자식의 칸을 기본값으로 바꾸는 것인데 MySQL에서는 쓸 수 없다.

### 적었는데 걸리지 않는 외래 키

7장에서 연습으로 만든 재입고 알림 테이블을 가게에 들여놓기로 했다. 그 전에 `shop_test`에서 먼저 만들어 보면서, 없는 회원의 번호가 들어오지 못하게 외래 키도 적었다. 그리고 첫머리의 실수를 그대로 해 보았다.

```sql
CREATE TABLE restock_alert (
  id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  member_id  INT NOT NULL REFERENCES member (id),
  product_id INT NOT NULL REFERENCES product (id),
  asked_on   DATE NOT NULL
);

INSERT INTO restock_alert (member_id, product_id, asked_on)
VALUES (1402, 8, '2026-12-24');

SELECT * FROM restock_alert;
```

| id | member_id | product_id | asked_on |
|---:|---:|---:|---|
| 1 | 1402 | 8 | 2026-12-24 |

없는 회원의 알림이 들어갔다. MySQL 8.4는 컬럼 옆에 적은 `REFERENCES`를 [읽기만 하고 버린다](https://dev.mysql.com/doc/refman/8.4/en/ansi-diff-foreign-keys.html). 오류도 경고도 없다. 외래 키는 컬럼을 다 적은 뒤에 줄을 따로 두어 `FOREIGN KEY (member_id) REFERENCES member (id)`라고 적어야 걸린다. 회원이 떠나면 보낼 곳도 없어지는 알림이니 끝에 `ON DELETE CASCADE`를 붙여도 좋다.

이 함정은 MySQL 9.0에서 없어져서, 이제는 [컬럼 옆에 적어도 걸린다](https://dev.mysql.com/doc/relnotes/mysql/9.0/en/news-9-0-0.html). PostgreSQL은 처음부터 그랬다. 그래서 다른 곳에서 돌던 `CREATE TABLE`을 8.4로 가져올 때가 위험하다. 만든 다음 `SHOW CREATE TABLE restock_alert;`를 돌려 외래 키가 남아 있는지 본다. 8.0.16보다 오래된 MySQL에서는 CHECK도 이렇게 읽기만 하고 버렸으니, 옛 서버를 만나면 함께 살핀다.

## 5. 앱에서 막을까, 데이터베이스에서 막을까

주문 화면은 이미 값을 검사한다. 이메일을 비우면 빨간 글씨로 알려 주고, 수량에 0을 적으면 단추가 눌리지 않는다. 그런데도 데이터베이스가 또 막아야 할까?

화면의 검사는 화면을 거친 값만 본다. 이 장의 첫머리에서 소라는 화면을 거치지 않았다. 밤마다 도는 정산 프로그램도, 내년에 만들 휴대폰 앱도 저마다 다른 길로 들어온다. 길마다 같은 검사를 빠짐없이 넣는 것보다 모두가 지나는 문 하나에 거는 편이 확실하다.

검사를 빠뜨리지 않아도 뚫리는 때가 있다. 앱은 대개 가입하려는 이메일이 이미 있는지 먼저 찾아보고, 없으면 넣는다. 같은 이메일로 가입 단추가 거의 같은 때에 두 번 눌리면 어떻게 될까?

![같은 이메일의 가입 두 건이 모두 없다는 답을 듣고 넣으려 하지만, UNIQUE가 나중 것을 막는 순서](/images/study-database/10-two-signups-light.png)
![같은 이메일의 가입 두 건이 모두 없다는 답을 듣고 넣으려 하지만, UNIQUE가 나중 것을 막는 순서](/images/study-database/10-two-signups-dark.png)

2번과 4번의 답은 둘 다 맞았다. 그때는 정말 없었다. 그래서 두 요청이 모두 검사를 통과해 넣으러 간다. `email`에 UNIQUE가 없는 테이블로 똑같이 해 보니 같은 이메일이 두 행 들어갔다. UNIQUE가 있으면 8번처럼 나중에 넣은 쪽이 오류를 받는다. 찾아본 때와 넣는 때 사이에는 틈이 있고, 앱은 그 틈에 누가 다녀갔는지 알 수 없다. 넣는 바로 그 순간에 겹치는지 볼 수 있는 것은 데이터베이스뿐이다.

그래서 둘 다 둔다. 앱의 검사는 손님에게 무엇을 고치면 되는지 알려 주려고, 데이터베이스의 제약은 어느 길로 왔든 틀린 값을 들이지 않으려고 둔다. 앱은 데이터베이스가 준 1062 오류를 받아 "이미 가입한 이메일입니다"라는 말로 바꿔 보여 준다.

### 외래 키를 걸지 않는 회사들

NOT NULL이나 UNIQUE를 두고는 다툼이 드물다. 외래 키는 다르다. 알리바바가 공개한 개발 지침은 외래 키와 CASCADE를 쓰지 말고 [앱에서 처리하라고 못 박았다](https://alibaba.github.io/Alibaba-Java-Coding-Guidelines/). 이런 회사들이 드는 까닭은 셋으로 모인다.

첫째는 쓰기의 비용이다. 주문을 넣을 때마다 그 회원이 있는지 찾아보아야 한다. 외래 키가 있느냐만 다른 두 테이블에 주문 10만 건을 한꺼번에 넣어 보니, 걸려 있는 쪽이 두 배쯤 걸렸다. 더 걸린 시간을 한 건으로 나누면 0.02밀리초다. 주문 화면에서는 느낄 수 없지만 1억 행을 한꺼번에 옮기는 밤이라면 30분이 더 든다. 게다가 MySQL은 확인한 회원의 행을 그 주문이 끝날 때까지 남이 고치지 못하게 [잠가 둔다](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html). 한 회원에게 일이 몰리면 서로 기다리게 된다. 잠그는 일은 [49장](/study/database/49-locks)에서 배운다.

둘째는 나누기다. 가게가 커져 회원과 주문을 서로 다른 서버에 두면([62장](/study/database/62-sharding)), 데이터베이스가 저쪽 서버의 회원까지 확인해 주지 못한다. 셋째는 도구다. 큰 테이블을 멈추지 않고 고쳐 주는 도구 가운데 gh-ost는 외래 키가 걸린 테이블을 [지원하지 않는다](https://github.com/github/gh-ost/blob/master/doc/requirements-and-limitations.md).

대가는 데이터베이스가 하던 일을 코드가 떠맡는 것이다. 회원을 지우는 코드가 주문을 확인하지 않으면 주인 없는 주문이 남고, 아무도 알려 주지 않는다. 걸지 않기로 했더라도 어느 컬럼이 무엇을 가리키는지는 적어 두어야 한다. PostgreSQL 18부터는 외래 키 끝에 [`NOT ENFORCED`](https://www.postgresql.org/docs/18/sql-createtable.html)를 붙여, 검사는 하지 않고 약속만 남길 수 있다.

모종 가게는 외래 키를 걸어 둔다. 서버 한 대로 넉넉하고, 재 본 비용도 한 건에 0.02밀리초였다. 부담이 되면 재 보고 떼면 된다. 떼는 것은 언제든 할 수 있지만, 없이 지낸 몇 해 동안 쌓인 어긋난 행을 바로잡는 일은 그렇지 않다.

::: tip 핵심 정리
- 제약 조건은 테이블에 걸어 두는 규칙이다. 개체 무결성은 기본 키, 참조 무결성은 외래 키, 도메인 무결성은 타입과 `NOT NULL`과 `CHECK`가 지킨다.
- UNIQUE는 겹친 값을 막지만 빈칸은 여럿 받는다. CHECK도 조건이 거짓일 때만 막아 빈칸을 들여보낸다. 꼭 있어야 하는 값에는 `NOT NULL`을 함께 건다.
- 제약은 이미 있는 행에도 맞아야 걸린다. 테이블을 만들 때 이름을 지어 함께 적는다.
- 부모를 지울 때는 자식에게 뜻이 남는지를 본다. 남아야 할 기록이면 RESTRICT, 부모의 일부면 CASCADE, 없어도 되는 정보면 SET NULL이다.
- MySQL 8.4에서 외래 키는 `FOREIGN KEY` 줄을 따로 적어야 걸린다. 컬럼 옆의 `REFERENCES`는 조용히 버려진다.
- 앱의 검사는 손님에게 알려 주려고, 데이터베이스의 제약은 마지막 문으로 둔다. 거의 같은 때에 들어온 두 요청은 앱의 검사로 막지 못한다.
:::

## 문제로 확인하기

::: quiz 확인
봄 할인 쿠폰을 적을 빈 테이블을 만들고, 여섯 줄을 차례로 하나씩 돌렸다. 오류가 난 줄은 그냥 넘어갔다. 테이블에는 몇 행이 남는가?

```sql
CREATE TABLE coupon (
  code      VARCHAR(10) PRIMARY KEY,
  member_id INT UNIQUE,
  rate      INT CHECK (rate >= 1 AND rate <= 50)
);

INSERT INTO coupon VALUES ('SPRING', 1042, 10);
INSERT INTO coupon VALUES ('SUMMER', NULL, 60);
INSERT INTO coupon VALUES ('AUTUMN', NULL, NULL);
INSERT INTO coupon VALUES ('WINTER', 1042, 20);
INSERT INTO coupon VALUES ('SPRING', 1043, 5);
INSERT INTO coupon VALUES ('NEWYEAR', NULL, 50);
```

답: 3 | 3행 | 세 행 | 셋

SPRING, AUTUMN, NEWYEAR가 남는다. SUMMER는 할인율 60이 1부터 50까지라는 CHECK를 어긴다. WINTER는 1042번 회원이 이미 있어 UNIQUE에 걸린다. 다섯째 줄은 `code`가 SPRING으로 겹쳐 기본 키에 걸린다.

AUTUMN에서 틀리기 쉽다. 할인율이 비어 있으면 50 이하인지 알 수 없어 CHECK가 들여보낸다. 회원 번호가 빈 행이 둘이 되는 NEWYEAR도 UNIQUE에 걸리지 않는다.
:::

::: quiz 확인
`staff`의 `dept_id`에 외래 키를 걸면서 `ON DELETE SET NULL`을 붙였다. 직원은 다음 여덟 명이다. 재배 부서(2번)를 지우고 나면 `dept_id`가 NULL인 직원은 몇 명인가?

| name | dept_id |
|---|---:|
| 유진 | NULL |
| 소라 | 1 |
| 준호 | 2 |
| 하은 | 1 |
| 도윤 | 2 |
| 서연 | 3 |
| 지우 | 3 |
| 민서 | 2 |

답: 4 | 4명 | 네 명 | 넷

재배 부서에 있던 준호, 도윤, 민서의 칸이 NULL로 바뀐다. 여기에 처음부터 부서가 없던 유진을 더해 넷이다.

직원은 한 명도 지워지지 않으므로 `staff`는 그대로 여덟 행이다. CASCADE였다면 세 사람의 행이 사라져 다섯 행이 남고, NULL인 직원은 유진 하나다.
:::

::: quiz 확인
쿠폰은 회원마다 한 장만 준다. 앱은 쿠폰을 넣기 전에 그 회원이 이미 받았는지 찾아보고, 없을 때만 넣는다. 그런데 민지네 농장이 두 장을 받았다. 기록을 보니 요청 둘이 0.01초 차이로 들어왔다. 다시는 이런 일이 없게 하려면?

1. 쿠폰의 `member_id`에 `member`를 가리키는 외래 키를 건다
2. 넣기 바로 앞에서 한 번 더 찾아본다
3. 쿠폰의 `member_id`에 `NOT NULL`을 건다
4. 쿠폰의 `member_id`에 `UNIQUE`를 건다

답: 4

두 요청이 모두 다른 하나가 넣기 전에 찾아보았으니 둘 다 없다는 답을 들었다. 넣는 순간에 겹치는지 보는 것은 데이터베이스만 할 수 있고, 그 일을 시키는 말이 UNIQUE다.

2번은 틈을 줄일 뿐 없애지 못한다. 두 요청이 두 번째로 찾아보는 때도 겹칠 수 있다. 외래 키는 없는 회원의 쿠폰을 막고 `NOT NULL`은 회원이 빈 쿠폰을 막는다. 1042번은 있는 회원이고 칸도 채워져 있으니 둘 다 지나간다.
:::

## 다음 챕터

믿을 수 있는 값만 쌓이게 되었으니 이제 꺼내 볼 차례다. [SELECT와 WHERE](/study/database/11-select-where)에서는 원하는 컬럼과 원하는 행만 골라 묻는 법을 배운다.
