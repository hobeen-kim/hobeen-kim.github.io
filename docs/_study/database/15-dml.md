---
title: "넣고, 고치고, 지우기: DML"
description: "똑같은 가게를 하나 더 만들어 상품을 넣고, 재고를 고치고, 행을 지워 본다. 조건을 빠뜨린 UPDATE를 기록에서 되살리며 안전하게 고치는 순서를 익히고, 많은 행을 넣고 지우는 시간을 잰다."
date: 2026-12-24
tags: [데이터베이스, SQL, DML]
prev: /study/database/14-functions-case
next: /study/database/16-aggregation
---

# 넣고, 고치고, 지우기: DML

## 면접 질문

::: details Q1. (기본) 운영 중인 테이블에 WHERE를 빠뜨린 UPDATE를 돌렸다. 무슨 일이 생기고, 어떻게 막는가?
테이블의 모든 행이 그 값으로 바뀐다. 따로 말하지 않으면 문장마다 저절로 확정되므로, 되돌리려면 백업이나 남겨 둔 기록이 있어야 한다. 막으려면 같은 조건의 `SELECT`로 고칠 행부터 보고, `BEGIN`으로 열고 고친 다음 바뀐 행의 수가 맞을 때만 `COMMIT`한다. MySQL의 안전 모드(`sql_safe_updates`)는 키를 쓰지 않은 UPDATE와 DELETE를 거절해 준다. 사람이 쓰는 계정에 읽는 권한만 주면 더 확실하다.
:::

::: details Q2. (기본) 방금 INSERT한 행의 자동 번호는 어떻게 알아내는가? 가장 큰 번호를 조회하면 왜 안 되는가?
MySQL에서는 같은 세션에서 `LAST_INSERT_ID()`를 부르고, PostgreSQL에서는 `INSERT` 끝에 `RETURNING id`를 붙인다. 자바 앱에서는 JDBC의 `getGeneratedKeys()`가 이 번호를 돌려준다. 주문을 넣고 그 번호로 주문 상품을 적을 때처럼, 방금 만든 행을 다른 행이 가리켜야 할 때 쓴다. 가장 큰 번호를 조회하면 내가 넣고 조회하는 사이에 다른 사람이 넣은 행의 번호를 집을 수 있다.
:::

::: details Q3. (기본) 있으면 고치고 없으면 넣는 일을, 먼저 SELECT로 확인하고 하면 무엇이 문제인가?
확인하고 나서 넣기까지의 틈에 다른 요청이 끼어든다. 두 요청이 거의 동시에 "없다"는 답을 받고 둘 다 넣으면, 겹침을 막는 약속이 있을 때는 한쪽이 오류를 만나고 없을 때는 같은 것이 두 행 생긴다. 그래서 겹치면 안 되는 컬럼에 기본 키나 UNIQUE를 걸고, 판단까지 데이터베이스에 맡기는 한 문장을 보낸다. MySQL은 `INSERT … ON DUPLICATE KEY UPDATE`, PostgreSQL은 `INSERT … ON CONFLICT … DO UPDATE`다.
:::

::: details Q4. (심화) 오래된 행 수백만 개를 지워야 한다. DELETE 한 문장으로 지우면 무엇이 곤란한가?
문장이 끝날 때까지 다른 요청이 기다린다. MySQL은 지울 행을 찾느라 훑은 행까지 잠그기 때문에, 지우지 않을 행을 고치는 요청도 함께 멈춘다. 도중에 끊기면 지운 것을 모두 되돌린 뒤 처음부터 다시 해야 한다. 그래서 1만 행쯤씩 끊어 지우고 문장마다 확정한다. 모두 합친 시간은 늘어도 남을 기다리게 하는 시간이 짧아진다. 날마다 되풀이할 일이라면 기간마다 파티션으로 나눠 저장해 두고 통째로 떼어 내는 편이 낫다.
:::

::: details Q5. (심화) 10만 행을 한꺼번에 넣는 프로그램이 한 행에 INSERT 하나씩 보낸다. 느리다면 무엇부터 고치겠는가?
문장마다 따로 확정하고 있는지부터 본다. 확정할 때마다 디스크에 적고 기다리는 시간이 대부분이기 때문이다. 1만 행을 문장마다 확정하며 넣으면 8.4초, 한 트랜잭션으로 묶으면 0.34초가 걸렸다. 천 행쯤을 `INSERT` 한 문장에 담아 오가는 횟수까지 줄이니 0.09초였다. 다만 한 문장에 전부 담지는 않는다. 한 행만 틀려도 모두 거절되고, 서버가 한 번에 받는 크기에도 한도가 있다.
:::

::: info 학습 목표
- 여러 행이나 쿼리의 결과를 `INSERT` 한 문장으로 넣고, 방금 매겨진 번호를 알아낼 수 있다.
- 다른 테이블의 값을 보고 고치는 `UPDATE`를 쓸 수 있다.
- 고칠 행을 먼저 세어 보고, `BEGIN`과 `ROLLBACK`으로 실수를 무를 수 있다.
- 있으면 고치고 없으면 넣는 문장을 쓰고, 왜 한 문장이어야 하는지 설명할 수 있다.
- 많은 행을 넣거나 지울 때 어떻게 나누어 보낼지 까닭을 들어 고를 수 있다.
:::

::: tip 시작하기 전에
기본 키와 외래 키는 [6장](/study/database/06-keys)에, 비워 둘 수 없는 컬럼과 겹치면 안 되는 컬럼은 [10장](/study/database/10-constraints)에 있다.
:::

가게 사이트에는 재고를 고치는 화면이 아직 없다. 모종이 새로 나오면 준호가 개발자에게 부탁하고, 개발자가 대신 고쳐 주었다. 그런데 개발자가 일주일 휴가를 떠난 사이에 오이와 가지와 참외 모종이 다 자랐다. 소라는 직접 넣어 보기로 했지만 손이 선뜻 움직이지 않았다. 지금까지 쓴 `SELECT`는 잘못 적어도 다시 물으면 그만이었다. 데이터를 바꾸는 문장은 잘못 적으면 잘못된 채로 남는다.

그래서 연습할 가게부터 마련했다. 2장에서 만든 `play`는 4장에서 모양을 바꿔 놓았으니, [7장](/study/database/07-ddl)에서 만든 `practice`에 가게의 데이터를 한 번 더 넣는다. [2장](/study/database/02-first-query)에서 파일을 넣던 명령의 `shop` 자리에 `practice`를 적으면 똑같은 상품과 주문이 든 가게가 생긴다. 이 장의 문장은 모두 거기서 돌린다. 마음껏 망가뜨려도 되고, 뒤의 장들이 이어 쓰는 `shop`은 처음 모습 그대로 남는다.

배울 문장은 셋이다. 행을 넣는 `INSERT`, 고치는 `UPDATE`, 지우는 `DELETE`다. 7장에서 DML이라고 부른 넷 가운데 `SELECT`를 뺀 나머지다.

## 1. 행 넣기: INSERT

상품 번호는 8번까지 썼으니 오이 모종을 9번으로 넣는다.

```sql
INSERT INTO product (id, name, kind, price, stock)
VALUES (9, '오이 모종', '모종', 1300, 200);
```

결과 표 대신 `Query OK, 1 row affected`라는 답이 온다. 한 행이 들어갔다는 말이다. 테이블 이름 뒤의 괄호에는 채울 컬럼을 적고, `VALUES` 뒤에는 같은 순서로 값을 적는다. 행이 여럿이면 값의 괄호를 쉼표로 잇는다.

```sql
INSERT INTO product (id, name, kind, price, stock)
VALUES
  (10, '가지 모종', '모종', 1400, 150),
  (11, '참외 모종', '모종', 1800, 90);
```

한 문장에 담은 행은 모두 들어가거나 하나도 들어가지 않는다. 11번이 이미 있어서 거절당하면 10번도 들어가지 않는다.

컬럼을 적은 괄호는 빼도 된다. 그러면 테이블에 적힌 순서대로 모든 칸을 채운다. 하지만 값과 재고의 자리를 바꿔 적어도 둘 다 정수라 그대로 들어간다. 1,300원짜리 200판이 200원짜리 1,300판으로 둔갑하는 것이다. 나중에 컬럼이 하나 늘면 그 문장은 그날부터 오류를 낸다. 그러니 번거로워도 늘 적는 편이 낫다.

괄호에 적지 않은 컬럼에는 기본값이 들어가고, 정해 둔 기본값이 없으면 NULL이 들어간다. `stock`처럼 기본값도 없고 NULL도 받지 않는 컬럼을 빠뜨리면 문장이 거절된다.

### 쿼리의 결과를 그대로 넣기

재고를 고치기 전에 소라는 한 가지를 더 해 두고 싶었다. 하루 장사가 끝나면 상품마다 재고가 얼마 남았는지 적어 두는 것이다. 상품 하나에 하루 한 행이면 되므로, 상품 번호와 날짜를 묶어 기본 키로 삼았다.

```sql
CREATE TABLE stock_log (
  product_id INT  NOT NULL,
  logged_on  DATE NOT NULL,
  stock      INT  NOT NULL,
  PRIMARY KEY (product_id, logged_on),
  FOREIGN KEY (product_id) REFERENCES product (id)
);
```

12월 23일의 재고를 적으려면 열한 행이 필요하다. 그런데 넣을 값은 이미 `product`에 있다. 눈으로 읽어 다시 적을 것 없이, `VALUES` 자리에 그 값을 읽는 `SELECT`를 둔다.

```sql
INSERT INTO stock_log (product_id, logged_on, stock)
SELECT id, '2026-12-23', stock
FROM product;
```

`SELECT`가 내놓은 열한 행이 그대로 들어갔다. 이때 컬럼은 이름이 아니라 자리로 짝을 맞춘다. 첫째로 적은 `id`가 `product_id`에, 둘째로 적은 날짜가 `logged_on`에 들어간다.

### 방금 매겨진 번호 알기

이튿날인 24일 아침, 온실에서 딸기 모종 200판이 나왔다. 준호는 모종이 나올 때마다 입고 기록을 한 행씩 남기고, 그 기록의 번호를 상자에 써 붙이기로 했다. 이 번호는 사람이 고르지 않는다. 두 사람이 같은 때에 같은 번호를 고르면 한쪽은 거절당하기 때문이다. 7장에서처럼 `AUTO_INCREMENT`를 붙여 데이터베이스에 맡긴다. PostgreSQL에서는 그 자리에 `GENERATED ALWAYS AS IDENTITY`를 적는다.

```sql
CREATE TABLE stock_in (
  id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  product_id INT  NOT NULL,
  qty        INT  NOT NULL,
  came_on    DATE NOT NULL,
  FOREIGN KEY (product_id) REFERENCES product (id)
);
```

이제 `id`를 빼고 나머지만 넣은 다음, 매겨진 번호를 돌려받는다.

::: tabs

@tab MySQL
```sql
INSERT INTO stock_in (product_id, qty, came_on)
VALUES (4, 200, '2026-12-24');

SELECT LAST_INSERT_ID();
```

@tab PostgreSQL
```sql
INSERT INTO stock_in (product_id, qty, came_on)
VALUES (4, 200, '2026-12-24')
RETURNING id;
```

:::

답은 1이다. MySQL의 `LAST_INSERT_ID()`는 지금 쓰는 세션에서 마지막으로 매겨진 번호를 돌려준다. PostgreSQL에서는 `RETURNING`을 붙여 방금 넣은 행의 컬럼을 그 자리에서 돌려받는다.

번호가 가장 큰 행을 조회해서 알아내면 될 것 같지만, 넣고 나서 조회하는 사이에 다른 사람도 한 행을 넣었다면 그 사람의 번호를 상자에 붙이게 된다. `LAST_INSERT_ID()`는 [세션마다 따로 기억하므로](https://dev.mysql.com/doc/refman/8.4/en/information-functions.html#function_last-insert-id) 그럴 일이 없다. 주문을 받을 때도 똑같은 일이 필요하다. `orders`에 한 행을 넣은 다음, 방금 매겨진 주문 번호를 알아야 `order_item`에 그 번호로 상품을 적을 수 있다. 자바로 만든 앱에서는 JDBC의 `getGeneratedKeys()`가 이 번호를 돌려준다.

## 2. 행 고치기: UPDATE

상자에 1번을 써 붙였으니 재고를 올릴 차례다. 40판이던 딸기 모종에 200판을 더한다.

```sql
UPDATE product
SET stock = stock + 200
WHERE id = 4;
```

`WHERE`가 고칠 행을 고르고, `SET`이 어느 칸을 무엇으로 바꿀지 정한다. 등호 오른쪽의 `stock`은 고치기 전의 값이라서 40에 200을 더한 240이 들어간다. 머릿속으로 더해서 `SET stock = 240`이라고 적어도 지금은 결과가 같다. 하지만 40을 읽고 나서 고치기 전에 10판이 팔렸다면, 그 10판은 팔리지 않은 것이 되어 버린다. 지금 값에 더하라고 적으면 이런 일이 없다. 여럿이 같은 재고를 한꺼번에 고치는 이야기는 [52장](/study/database/52-stock-concurrency)에서 끝까지 본다.

### 조건을 빠뜨린 날

점심때 준호가 옆에 앉아 자기도 해 보겠다고 했다. 상추 모종이 100판 더 나왔으니 650을 750으로 고치면 된다. 준호는 두 줄을 적고 세미콜론을 찍은 다음 엔터를 눌렀다.

```sql
UPDATE product
SET stock = 750;
```

돌아온 답은 `11 rows affected`였다. 한 행을 고치려던 문장이 열한 행을 고쳤다. `WHERE`가 없으면 모든 행이 대상이 되기 때문이다. 재고를 다시 읽어 보니 토마토 모종도, 하나도 남지 않았던 물뿌리개도 750이다. 진짜 가게였다면 없는 물건의 주문을 받기 시작했을 것이다. 문법으로는 틀린 데가 없으니 데이터베이스는 정말 그럴 생각이냐고 되묻지 않는다. 고치기 전의 값이 얼마였는지도 `product`에는 남아 있지 않다.

### 다른 테이블을 보고 고치기

다행히 어제저녁에 남긴 기록이 있다. `stock_log`에서 번호가 같은 행을 찾아 그 재고를 `product`로 옮겨 적으면 된다. 상품마다 따로 고치면 열한 문장이 들지만, 다른 테이블을 보고 고치라고 하면 한 문장으로 끝난다.

::: tabs

@tab MySQL
```sql
UPDATE product p
JOIN stock_log l ON l.product_id = p.id
SET p.stock = l.stock
WHERE l.logged_on = '2026-12-23';
```

@tab PostgreSQL
```sql
UPDATE product p
SET stock = l.stock
FROM stock_log l
WHERE l.product_id = p.id
  AND l.logged_on = '2026-12-23';
```

:::

두 테이블을 잇는 `JOIN`은 [17장](/study/database/17-join)에서 배운다. 지금은 번호가 같은 행을 옆에 나란히 놓으라는 말로 읽으면 된다. PostgreSQL에서는 옆에 놓을 테이블을 `FROM`에 적는다. 테이블 이름 뒤의 `p`와 `l`은 이 문장 안에서만 쓰는 짧은 이름이다. `stock`이라는 컬럼이 두 테이블에 다 있으니, `p.stock`이나 `l.stock`처럼 점을 찍어 어느 쪽의 것인지 밝힌다.

![상품마다 번호가 같은 어제저녁의 기록이 옆에 놓이고 그 재고가 상품으로 옮겨지는 모습](/images/study-database/15-restore-light.png)
![상품마다 번호가 같은 어제저녁의 기록이 옆에 놓이고 그 재고가 상품으로 옮겨지는 모습](/images/study-database/15-restore-dark.png)

그림에는 다섯 가지만 그렸지만 열한 행이 모두 이렇게 고쳐진다. 상품 하나에 23일의 기록이 꼭 한 행씩 놓이니 어느 값을 옮길지도 분명하다. 날짜 조건을 빠뜨리면 상품 하나에 여러 날의 기록이 놓이고, 그 가운데 [어느 날의 재고가 들어갈지 알 수 없다](https://www.postgresql.org/docs/18/sql-update.html). 다른 테이블을 보고 고칠 때는 고칠 행 하나에 맞는 행이 하나뿐인지부터 확인한다.

되살린 재고를 읽어 보니 딸기 모종이 240판이 아니라 40판이다. 어제저녁의 기록은 오늘 아침에 더한 200판을 모른다. 그 200판은 `stock_in`에 적어 두었으니 아침의 문장을 한 번 더 돌려 더한다. 준호가 하려던 상추 100판도 이번에는 `WHERE id = 3`을 붙여 더한다.

떠 둔 것으로 되돌린 다음, 그 뒤에 바뀐 것을 이어 붙였다. 서버가 통째로 망가졌을 때 백업에서 되살리는 일도 이 두 걸음이다. [58장](/study/database/58-restore-pitr)에서 제대로 해 본다.

## 3. 행 지우기: DELETE

참외 모종은 봄에 내기로 해서 상품에서 빼야 한다. 지울 때도 `WHERE`로 행을 고른다.

```sql
DELETE FROM product
WHERE id = 11;
```

```text
ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`practice`.`stock_log`, CONSTRAINT `stock_log_ibfk_1` FOREIGN KEY (`product_id`) REFERENCES `product` (`id`))
```

10장에서 본 외래 키가 막았다. 어제저녁의 기록에 11번 상품이 있는데 상품이 사라지면, 그 기록은 없는 상품을 가리키게 된다. 그러니 기록을 먼저 지우고 상품을 지워야 한다.

소라는 점심때 일이 떠올라, 지우기 전에 몇 행인지 세어 보기로 했다. 참외의 기록은 23일에 적은 것이라 날짜로 골랐다. `COUNT(*)`는 조건에 맞는 행의 수를 돌려준다.

```sql
SELECT COUNT(*)
FROM stock_log
WHERE logged_on = '2026-12-23';
```

한 행이어야 하는데 답이 11이다. 그날은 모든 상품의 재고를 적었으니 당연하다. 이 조건으로 지웠다면 점심때 재고를 되살려 준 기록이 통째로 사라졌을 것이다. 조건을 `product_id = 11`로 바꾸어 다시 세니 1이 나왔다. 그 조건을 그대로 옮겨 지운다.

```sql
DELETE FROM stock_log
WHERE product_id = 11;

DELETE FROM product
WHERE id = 11;
```

이번에는 한 행씩 지워졌다. `DELETE`는 행을 통째로 지우므로 컬럼을 적지 않는다. 한 칸만 비우고 싶으면 `UPDATE`로 그 칸에 NULL을 넣는다. `WHERE`를 빼면 `UPDATE`와 똑같이 모든 행이 대상이 되어 빈 테이블만 남는다.

참외 모종은 한 판도 팔린 적이 없어서 지워도 탈이 없었다. 토마토 모종이었다면 `order_item`이 막았을 것이고, 막히는 것이 옳다. 상품이 사라지면 지난 주문에 무엇을 팔았는지 알 수 없게 된다. 그래서 주문이나 팔린 적 있는 상품은 지우지 않고 상태를 바꾸어 남긴다. 20409번 주문이 없어지지 않고 `canceled`로 남아 있는 것도 그래서다. 무엇을 지우고 무엇을 남길지는 [29장](/study/database/29-logical-design)에서 정한다.

## 4. 있으면 고치고, 없으면 넣기

24일 저녁에도 1절처럼 하루 재고를 남겼다.

```sql
INSERT INTO stock_log (product_id, logged_on, stock)
SELECT id, '2026-12-24', stock
FROM product;
```

그런데 문을 닫기 직전에 고추 모종 30판이 더 나왔다. 재고를 330판으로 고치고 나니 오늘의 기록도 고쳐야 했다. 새 재고를 `INSERT`로 한 번 더 보내면 막힌다. 고추 모종의 24일 기록은 방금 남겼기 때문이다.

```sql
UPDATE product
SET stock = stock + 30
WHERE id = 2;

INSERT INTO stock_log (product_id, logged_on, stock)
VALUES (2, '2026-12-24', 330);
```

```text
ERROR 1062 (23000): Duplicate entry '2-2026-12-24' for key 'stock_log.PRIMARY'
```

`UPDATE`로 보내면 이번에는 되겠지만, 그날의 기록이 아직 없는 상품이라면 고칠 행이 없어 아무 일도 일어나지 않는다. 그러니 재고를 고칠 때 오늘의 기록까지 맞춰 주는 화면을 만든다면, 기록이 있을 때는 `UPDATE`를, 없을 때는 `INSERT`를 보내야 한다. `SELECT`로 먼저 찾아보고 골라 보내면 될까? 혼자 쓸 때는 된다. 그런데 아직 아무도 기록을 남기지 않은 이튿날, 두 사람이 고추 모종의 재고를 거의 동시에 고친다고 하자. 10장에서 가입 단추가 두 번 눌렸을 때와 같은 틈이 생긴다.

![두 세션이 차례로 기록을 찾아 둘 다 없다는 답을 받고, 뒤에 넣은 쪽이 1062 오류를 만나는 순서](/images/study-database/15-two-inserts-light.png)
![두 세션이 차례로 기록을 찾아 둘 다 없다는 답을 받고, 뒤에 넣은 쪽이 1062 오류를 만나는 순서](/images/study-database/15-two-inserts-dark.png)

B가 3번에서 찾아볼 때 A는 아직 넣기 전이다. 둘 다 없다는 답을 받았으니 둘 다 넣고, 늦은 쪽이 오류를 만난다. 찾아보는 때와 넣는 때가 벌어져 있는 한 언젠가는 생기는 일이다. 이 틈을 없애려면 찾아보고 고르는 일까지 데이터베이스에 맡겨 한 문장으로 보낸다. 아까 막혔던 24일의 기록을 이 방법으로 다시 보내 보자.

::: tabs

@tab MySQL
```sql
INSERT INTO stock_log (product_id, logged_on, stock)
VALUES (2, '2026-12-24', 330) AS new
ON DUPLICATE KEY UPDATE stock = new.stock;
```

@tab PostgreSQL
```sql
INSERT INTO stock_log (product_id, logged_on, stock)
VALUES (2, '2026-12-24', 330)
ON CONFLICT (product_id, logged_on) DO UPDATE
SET stock = EXCLUDED.stock;
```

:::

같은 날 같은 상품의 행이 없으면 그대로 넣고, 있으면 뒤에 적은 대로 그 행을 고친다. MySQL 쪽의 `new`는 넣으려던 행에 붙인 이름이고, PostgreSQL은 그 행을 `EXCLUDED`라고 부른다. 몇 번을 보내도 고추 모종의 24일 기록은 한 행이고, 마지막에 보낸 330이 남는다. 고치기(update)와 넣기(insert)를 합친 이 일을 **업서트**(upsert)라고 한다.

MySQL은 이 문장에 `2 rows affected`라고 답한다. 두 행이 바뀌었다는 말이 아니다. [새로 넣으면 1, 있던 행을 고치면 2](https://dev.mysql.com/doc/refman/8.4/en/insert-on-duplicate.html)로 세어 어느 쪽이었는지 알려 주는 것이다. 이미 같은 값이라 고칠 것이 없으면 0이다.

행이 이미 있는지는 기본 키와 UNIQUE로 가린다. 그런 약속이 걸려 있지 않은 테이블이라면 MySQL은 겹친 줄 모르고 보낼 때마다 한 행씩 쌓고, PostgreSQL은 오류를 낸다. 그러니 업서트를 쓰기 전에 무엇이 겹치면 안 되는지부터 테이블에 걸어 둔다.

모양이 조금씩 다른 것도 만난다. 오래된 MySQL 코드에는 `new.stock` 대신 `VALUES(stock)`이라고 적혀 있다. 앞으로 없앨 문법이라고 하니 새로 쓸 때는 이름을 붙인다. PostgreSQL에서는 `DO UPDATE` 자리에 `DO NOTHING`을 적어 있던 행을 그대로 둘 수 있고, 19부터는 `DO SELECT`로 [그 행을 돌려받을 수도 있다](https://www.postgresql.org/docs/19/sql-insert.html). Oracle과 SQL Server에서는 이런 일을 `MERGE`라는 문장으로 한다.

## 5. 안전하게 고치는 순서

준호가 덮어쓴 재고는 마침 기록이 있어 되살릴 수 있었다. 늘 그렇지는 않을 테니, 두 사람은 데이터를 손으로 고칠 때의 순서를 정했다. 비료 두 가지의 값을 500원씩 올리는 일로 따라가 보자.

먼저 고칠 행을 `SELECT`로 본다.

```sql
SELECT id, name, price
FROM product
WHERE name LIKE '%비료%';
```

| id | name | price |
|---:|---|---:|
| 6 | 요소 비료 20kg | 12000 |

두 행이어야 하는데 하나뿐이다. 퇴비의 이름에는 비료라는 말이 없다. 바로 고쳤다면 하나를 빠뜨리고도 몰랐을 것이다. 조건을 `kind = '비료'`로 바꾸니 퇴비와 요소 비료가 함께 나왔다. 이제 고칠 행은 둘이다.

그다음에는 `BEGIN`을 적고 고친다. 7장에서 트랜잭션을 연 `START TRANSACTION`을 짧게 쓴 것이다. 트랜잭션 안에서 고친 것은 `COMMIT`을 적어야 확정되고, `ROLLBACK`을 적으면 없던 일이 된다. `BEGIN` 없이 보낸 문장은 하나하나가 끝나는 대로 저절로 확정된다. 점심때의 실수를 무를 수 없었던 까닭이다. 정말 무를 수 있는지, 이번에는 일부러 조건을 빠뜨려 보았다.

```sql
BEGIN;

UPDATE product
SET price = price + 500;

ROLLBACK;

SELECT id, name, price
FROM product
WHERE kind = '비료'
ORDER BY id;
```

| id | name | price |
|---:|---|---:|
| 5 | 퇴비 20kg | 4500 |
| 6 | 요소 비료 20kg | 12000 |

`UPDATE`의 답은 `10 rows affected`였다. 앞에서 본 두 행과 다르니 `ROLLBACK`으로 물렀고, 비료의 값은 그대로다. 조건을 붙여 다시 고쳤을 때 `2 rows affected`가 나오면 그때 `COMMIT`을 적는다. 이번은 순서를 익히는 연습이라, 두 사람은 값을 올리지 않고 넘어갔다.

트랜잭션을 연 채로 자리를 비우지는 않는다. 고친 행은 트랜잭션이 끝날 때까지 잠겨 있어서, 그동안 같은 상품을 주문하는 손님이 기다리게 된다. 보낼 문장을 미리 다 적어 두고 열었다가, 행의 수를 확인하는 대로 닫는다. 트랜잭션이 지켜 주는 것과 치르는 값은 [45장](/study/database/45-transaction-acid)부터 자세히 배운다.

### 조건이 없으면 거절하게 하기

순서를 정해 두어도 바쁜 날에는 건너뛰기 쉽다. MySQL에는 조건이 허술한 문장을 아예 받지 않는 안전 모드가 있다.

```sql
SET sql_safe_updates = 1;

UPDATE product
SET stock = 750;
```

```text
ERROR 1175 (HY000): You are using safe update mode and you tried to update a table without a WHERE that uses a KEY column.
```

기본 키처럼 인덱스가 있는 컬럼으로 행을 고르거나 `LIMIT`을 붙인 문장만 받아 준다. 앞에서 쓴 `kind = '비료'`도 인덱스가 없는 컬럼이라 거절당한다. 그럴 때는 `SELECT`로 본 번호를 `WHERE id IN (5, 6)`처럼 적는다. 끌 때는 `SET sql_safe_updates = 0;`을 보낸다. `mysql`을 띄울 때 `--safe-updates`를 붙이면 [처음부터 켜져 있다](https://dev.mysql.com/doc/refman/8.4/en/mysql-tips.html#safe-updates).

그래도 조건이 맞는지까지 봐 주지는 않는다. `WHERE id > 0`은 기본 키로 골랐으니 통과하고, 모든 행을 고친다.

PostgreSQL에는 이런 모드가 없다. 대신 `UPDATE` 끝에 `RETURNING name, old.price, new.price`를 붙이면 [고치기 전과 뒤의 값](https://www.postgresql.org/docs/18/dml-returning.html)이 바로 나와서, 확정하기 전에 눈으로 볼 수 있다. `old`와 `new`는 18부터 쓸 수 있다.

손님이 드나드는 진짜 가게라면 사람이 쓰는 계정에는 애초에 읽는 권한만 주는 것이 가장 확실하다([59장](/study/database/59-accounts-privileges)).

## 6. 한꺼번에 많이 넣고 지우기

가게가 자라 상품이 천 가지가 되면 재고 기록은 하루에 천 행씩 쌓인다. 행이 많아지면 같은 일이라도 어떻게 보내느냐에 따라 걸리는 시간이 크게 갈린다. 기록 1만 행을 세 가지 방법으로 넣어 보았다.

| 넣는 방법 | 시간(초) |
|---|---:|
| 한 행씩 1만 문장 | 8.4 |
| 같은 1만 문장을 `BEGIN`과 `COMMIT`으로 묶어서 | 0.34 |
| 1,000행씩 담은 열 문장 | 0.09 |

첫째 방법은 문장마다 저절로 확정되므로 1만 번 확정한다. 확정할 때마다 디스크에 적고 끝나기를 기다리느라([46장](/study/database/46-log-recovery)) 시간이 거의 다 갔다. 묶어서 한 번만 확정하니 25분의 1로 줄었고, 문장이 오가는 횟수까지 열 번으로 줄이자 거기서 다시 4분의 1이 됐다.

그렇다고 한 문장에 모두 담지는 않는다. 한 행만 틀려도 전부 거절당하고, 서버가 [한 번에 받아 주는 크기](https://dev.mysql.com/doc/refman/8.4/en/packet-too-large.html)에도 한도가 있다. 천 행쯤에서 끊으면 무난하다. 그보다 훨씬 많으면 [파일째 넣는 편이 빠르고](https://dev.mysql.com/doc/refman/8.4/en/insert-optimization.html), 그 방법은 [65장](/study/database/65-data-migration)에 있다.

### 나눠서 지우기

지울 때는 걸리는 시간보다 남을 기다리게 하는 시간이 문제가 된다. 천 가지 상품의 기록이 300일 동안 쌓이면 30만 행이다. 그만한 테이블을 만들어 최근 30일만 남기고 27만 행을 지우니 0.37초가 걸렸다. 그런데 지우기 시작한 직후에 다른 세션에서 오늘의 기록을 고치게 했더니, 지우기가 끝날 때까지 0.32초를 기다렸다. 지우지도 않을 행이 왜 막혔을까? 오래된 행을 찾느라 테이블을 훑으면서 MySQL이 [지나온 행을 모두 잠갔기](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html) 때문이다. 행이 백 배로 늘면 이 기다림도 그만큼 길어진다.

그래서 1만 행씩 끊어 지운다.

```sql
DELETE FROM stock_log
WHERE logged_on < '2026-11-25'
LIMIT 10000;
```

지운 행이 0이 될 때까지 이 문장을 되풀이한다. 문장 하나가 끝날 때마다 잠긴 행이 풀리므로, 기다리던 쪽이 그 틈에 들어간다.

![27만 행을 한 문장으로 지울 때는 다른 세션이 끝까지 기다리고, 1만 행씩 지울 때는 짧게 끊어 기다리는 모습](/images/study-database/15-split-delete-light.png)
![27만 행을 한 문장으로 지울 때는 다른 세션이 끝까지 기다리고, 1만 행씩 지울 때는 짧게 끊어 기다리는 모습](/images/study-database/15-split-delete-dark.png)

파란 막대 하나가 지우는 문장 하나고, 주황 막대가 다른 세션이 기다린 시간이다. 나눠 지우니 모두 합쳐 0.59초로 더 걸렸지만, 가장 오래 기다린 것이 0.02초였다. 도중에 끊겨도 그때까지 지운 것은 지워져 있다는 이점도 있다. 한 문장이었다면 모두 되돌린 뒤 처음부터 다시 해야 한다.

PostgreSQL은 지울 행만 잠그므로 같은 실험에서 오늘의 기록이 기다리지 않았다. 그래도 도중에 끊길 때를 생각하면 나눠 지우는 편이 낫다. PostgreSQL의 `DELETE`에는 `LIMIT`이 없으니 날짜의 구간을 조금씩 옮겨 가며 지운다. 지울 행을 다른 곳에 옮겨 두는 방법은 [DB 성능 최적화 5장](/study/db-optimization/05-soft-delete)에, 기간마다 나눠 저장해 두었다가 통째로 떼어 내는 파티션은 [56장](/study/database/56-partitioning)에 있다.

## 7. 직접 써 보기

`practice`에서 이어서 해 본다. 보내기 전에 몇 행이 바뀔지 먼저 적어 두고, 돌아온 답과 견준다.

### 물뿌리개 50개 들여놓기

손님들이 찾던 물뿌리개(상품 8번)가 12월 24일에 50개 들어왔다. 재고를 올리고 `stock_in`에 입고 기록을 남겨라. 둘 가운데 하나만 되는 일이 없도록 한 트랜잭션으로 묶는다.

::: details 답 보기
```sql
BEGIN;

UPDATE product
SET stock = stock + 50
WHERE id = 8;

INSERT INTO stock_in (product_id, qty, came_on)
VALUES (8, 50, '2026-12-24');

COMMIT;

SELECT name, stock
FROM product
WHERE id = 8;
```

| name | stock |
|---|---:|
| 물뿌리개 | 50 |

`BEGIN`을 빼고 보내면 재고만 오르고 기록은 남지 않은 채 연결이 끊길 수 있다. 묶어 두면 `COMMIT`하기 전에 끊긴 것은 모두 없던 일이 된다. 두 문장이 저마다 한 행씩 바꿨는지 확인한 다음 `COMMIT`을 적는다.
:::

### 하루 재고 다시 남기기

물뿌리개의 재고가 바뀌었으니 24일의 기록도 다시 남겨야 한다. 모든 상품의 지금 재고를 한 문장으로 `stock_log`에 남겨라. 이미 있는 기록은 고치고 없는 기록은 넣어서, 몇 번을 돌려도 상품마다 한 행이어야 한다.

::: details 답 보기
```sql
INSERT INTO stock_log (product_id, logged_on, stock)
SELECT id, '2026-12-24', stock
FROM product
ON DUPLICATE KEY UPDATE stock = product.stock;
```

두 번을 돌려도 24일의 기록을 세면 10이다. `VALUES` 대신 `SELECT`를 쓰면 `new` 같은 별칭을 붙일 자리가 없으니, `SELECT`가 읽은 테이블의 컬럼을 그대로 적는다. PostgreSQL에서는 마지막 줄만 4절처럼 `ON CONFLICT (product_id, logged_on) DO UPDATE SET stock = EXCLUDED.stock`으로 바꾼다.
:::

::: tip 핵심 정리
- `INSERT`는 컬럼을 적고 여러 행을 한 문장에 담는다. `VALUES` 자리에 `SELECT`를 두면 쿼리의 결과가 그대로 들어간다.
- `UPDATE`와 `DELETE`는 `WHERE`가 고른 행을 바꾼다. `WHERE`가 없으면 모든 행이 바뀌고, `BEGIN` 없이 보냈다면 무를 수 없다.
- 고치기 전에 같은 조건으로 `SELECT`해 본다. `BEGIN`으로 열고 바뀐 행의 수가 맞으면 `COMMIT`, 다르면 `ROLLBACK`한다.
- 있으면 고치고 없으면 넣는 일은 한 문장으로 보낸다. 겹치는지는 기본 키와 UNIQUE가 가린다.
- 많이 넣을 때는 천 행쯤씩 담아 확정하는 횟수를 줄이고, 많이 지울 때는 끊어 지워 남이 기다리는 시간을 줄인다.
:::

## 문제로 확인하기

::: quiz 확인
`order_item`에는 20411번 주문의 상품이 세 행 들어 있다. 토마토 모종(1번), 고추 모종(2번), 요소 비료(6번)다. 다음을 차례로 돌리면 20411번의 행은 몇 개 남는가?

```sql
BEGIN;

DELETE FROM order_item
WHERE order_id = 20411;

ROLLBACK;

DELETE FROM order_item
WHERE order_id = 20411
  AND product_id = 6;
```

답: 2 | 2행 | 2개 | 두 행

앞의 `DELETE`는 세 행을 지웠지만 `ROLLBACK`이 없던 일로 돌렸다. 뒤의 `DELETE`는 트랜잭션 밖에서 보냈으니 끝나는 대로 확정된다. 두 조건에 모두 맞는 요소 비료 한 행만 지워지고 두 행이 남는다.

뒤에 `ROLLBACK`을 한 번 더 적어도 요소 비료는 돌아오지 않는다. 이미 확정된 것은 무를 수 없다.
:::

::: quiz 확인
같은 상품을 장바구니에 또 담으면 행이 늘지 않고 수량만 늘어야 한다. 그런데 아래 문장을 두 번 보냈더니 딸기 모종이 두 행 생겼다. 무엇을 고쳐야 하나?

```sql
CREATE TABLE cart (
  id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  member_id  INT NOT NULL,
  product_id INT NOT NULL,
  qty        INT NOT NULL
);

INSERT INTO cart (member_id, product_id, qty)
VALUES (1042, 4, 30) AS new
ON DUPLICATE KEY UPDATE qty = cart.qty + new.qty;
```

1. `member_id`와 `product_id`를 묶어 UNIQUE를 건다
2. `qty = cart.qty + new.qty`를 `qty = new.qty`로 바꾼다
3. `INSERT`를 보내기 전에 `SELECT`로 같은 상품이 있는지 찾아본다
4. `INSERT`의 컬럼에 `id`도 적어 넣는다

답: 1

겹쳤는지는 기본 키와 UNIQUE로 가린다. 이 테이블의 기본 키인 `id`는 넣을 때마다 새 번호가 매겨지니 겹칠 일이 없다. 한 회원의 장바구니에 같은 상품이 두 번 있으면 안 된다는 약속을 테이블에 걸어야 두 번째 문장이 있던 행을 고친다.

먼저 찾아보는 방법은 두 요청이 동시에 오면 둘 다 없다는 답을 받는다. 수량을 셈하는 식을 바꾸는 것은 겹친 것을 알아챈 다음의 일이다.
:::

::: quiz 확인
MySQL에서 `SET sql_safe_updates = 1;`을 켜 둔 세션에서 다음 문장을 하나씩 보냈다. 거절당하지 않고 모든 상품의 재고를 0으로 만드는 것은?

1. `UPDATE product SET stock = 0 WHERE id >= 1;`
2. `UPDATE product SET stock = 0;`
3. `UPDATE product SET stock = 0 WHERE stock >= 0;`
4. `UPDATE product SET stock = 0 WHERE kind <> '씨앗';`

답: 1

안전 모드는 기본 키처럼 인덱스가 있는 컬럼으로 행을 골랐는지만 본다. `id`는 기본 키이고 모든 상품의 번호가 1 이상이니, 문장은 통과하고 전부 0이 된다. 안전 모드를 켰어도 `BEGIN`으로 열고 행의 수를 확인하는 일은 그대로 해야 한다.

나머지 셋도 모든 행을 고치려는 문장이지만, 조건이 없거나 인덱스가 없는 컬럼으로 골라서 거절당한다.
:::

## 다음 챕터

지울 행을 세어 본 `COUNT(*)`에는 형제가 여럿 있다. [묶어서 세기: 집계와 GROUP BY](/study/database/16-aggregation)에서는 더하고 평균을 내고, 같은 값끼리 묶어 달마다 주문이 몇 건인지 센다.
