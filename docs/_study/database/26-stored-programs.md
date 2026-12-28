---
title: "DB 안에서 도는 코드"
description: "주문 취소를 프로시저로 묶고, 값이 바뀔 때마다 저절로 남는 기록을 트리거로 만든다. 자동 번호에 구멍이 나는 까닭을 따라가 보고, 이런 코드를 요즘은 왜 아껴 쓰는지와 그래도 맞는 자리를 가려 본다."
date: 2026-12-24
tags: [데이터베이스, 저장 프로시저, 트리거, 시퀀스]
prev: /study/database/25-views
next: /study/database/27-relational-algebra
---

# DB 안에서 도는 코드

## 면접 질문

::: details Q1. (기본) 저장 프로시저와 함수는 무엇이 다른가?
프로시저는 일을 시킬 때, 함수는 값을 물을 때 쓴다.

프로시저는 `CALL cancel_order(20418, @result)`처럼 따로 부르고, 결과를 `OUT`으로 여럿 돌려줄 수도 있고 하나도 돌려주지 않을 수도 있다. 함수는 반드시 값 하나를 돌려주고 `SELECT id, order_total(id) FROM orders`처럼 쿼리 속에서 부른다. 쿼리가 도는 중간에 불리므로 함수 안에서는 커밋할 수 없고, 결과의 행마다 한 번씩 불린다는 것을 셈에 넣어야 한다.
:::

::: details Q2. (기본) 트리거란 무엇이고, 쓸 때 무엇을 조심해야 하는가?
테이블의 행이 들어오거나 바뀌거나 지워질 때 데이터베이스가 스스로 실행하는 코드다. 값을 고치는 길이 여럿이어도 기록이 빠지지 않게 할 때 쓴다.

조심할 것은 셋이다. 앱의 코드에는 보이지 않으므로 같은 일을 앱이 또 하기 쉽다. 바뀐 행마다 돌기 때문에 만 행을 고치면 만 번 돈다. 원래 문장과 한 트랜잭션이라 트리거가 실패하면 원래 문장도 실패한다. MySQL이라면 외래 키의 연쇄로 지워진 행에는 돌지 않는다는 것까지 챙긴다.
:::

::: details Q3. (기본) AUTO_INCREMENT로 매긴 번호에 구멍이 나는 까닭은 무엇인가?
한 번 내준 번호는 트랜잭션을 되돌려도 돌려받지 않기 때문이다.

돌려받으려면 앞 트랜잭션이 커밋될지 되돌아갈지 정해질 때까지 뒤의 INSERT가 모두 기다려야 한다. 데이터베이스는 구멍을 남기고 기다리지 않는 쪽을 골랐고, PostgreSQL과 Oracle의 시퀀스도 같다. 그래서 번호로 건수를 세지 않는다. 세금계산서처럼 빠짐없이 이어져야 하는 번호는 마지막 번호를 적은 행을 따로 두고, 그 행을 잠근 채 하나씩 올려 쓴다.
:::

::: details Q4. (심화) 시퀀스와 AUTO_INCREMENT는 무엇이 다르고, 앱에는 어떤 차이를 만드는가?
시퀀스는 테이블 밖에 따로 있는 번호표 기계이고, AUTO_INCREMENT는 테이블의 컬럼 하나에 붙은 속성이다.

시퀀스를 쓰면 행을 넣기 전에 번호를 받아 둘 수 있고, 여러 테이블이 같은 기계에서 번호를 받을 수도 있다. 이 차이가 Hibernate에서 드러난다. Hibernate는 저장하는 객체마다 번호를 바로 알아야 한다. 넣어 봐야 번호를 아는 `IDENTITY` 방식에서는 그래서 하나씩 넣을 수밖에 없고, 번호를 미리 받는 시퀀스 방식에서는 INSERT를 모아 보낸다. MySQL에는 시퀀스가 없다.
:::

::: details Q5. (심화) 업무 규칙을 저장 프로시저에 두자는 의견에 어떻게 답하겠는가?
자주 바뀌는 규칙이라면 앱의 코드에 두자고 답한다.

프로시저에 두면 규칙이 앱과 데이터베이스 두 곳에 나뉘어 한쪽만 고치기 쉽고, 리뷰와 시험과 배포의 도구가 잘 닿지 않고, 늘리기 어려운 데이터베이스 서버가 셈까지 맡는다. 잘라 반대하지는 않는다. 많은 행을 옮기거나 지우면서 왕복을 줄여야 하는 일, 테이블의 권한은 주지 않고 정해진 일만 시켜야 하는 곳에는 프로시저가 맞는다. 가르는 기준은 그 규칙이 바뀌는 날 누가 어디를 고치느냐다.
:::

::: info 학습 목표
- 한 벌인 SQL 문장을 프로시저로 묶어 부르고, 함수와 무엇이 다른지 설명할 수 있다.
- 값이 바뀔 때마다 기록을 남기는 트리거를 만들고, 기록이 빠지는 경우를 짚을 수 있다.
- 자동 번호에 구멍이 나는 까닭을 두 사람이 함께 쓰는 장면으로 설명할 수 있다.
- 어떤 일을 앱에 두고 어떤 일을 데이터베이스에 맡길지 까닭을 들어 고를 수 있다.
:::

::: tip 시작하기 전에
`ON DELETE CASCADE`는 [10장](/study/database/10-constraints)에, 여러 행을 고치는 UPDATE와 `ROLLBACK`은 [15장](/study/database/15-dml)에 있다.
:::

지난 8월, 햇살농협이 딸기 모종 80판을 취소했다. 소라는 20409번 주문을 찾아 상태를 `canceled`로 고치고 일이 끝난 줄 알았다. 며칠 뒤 선반을 세어 본 준호가, 데이터베이스에 적힌 재고가 실제보다 80판 적다고 알려 왔다. 주문을 받을 때 뺐던 재고를 되돌려 놓지 않은 것이다. 취소는 UPDATE 두 문장이 한 벌인데, 그렇다는 것이 어디에도 적혀 있지 않았다.

25장에서는 자주 쓰는 쿼리에 이름을 붙여 뷰로 만들었다. 일의 차례에도 그렇게 이름을 붙여 둘 수 있다. SQL 여러 문장을 데이터베이스 안에 저장해 두고, 이름으로 부르거나 정해 둔 때에 저절로 돌게 하는 것이다.

이번에는 값을 고치고 테이블도 새로 만드니 `shop`에서 하지 않는다. 15장에서 쓴 `practice`도 상품과 재고가 이미 달라져 있어 결과가 맞지 않는다. `practice2`를 새로 만들고 2장의 `shop` 파일을 한 번 더 넣어 거기서 따라 한다.

## 1. 한 벌인 문장에 이름 붙이기

소라는 취소할 때 할 일을 `cancel_order`라는 이름으로 묶었다. 주문의 상태를 바꾸고, 그 주문에 담긴 상품마다 수량만큼 재고를 되돌린다.

```sql
DELIMITER $$

CREATE PROCEDURE cancel_order(IN p_order_id INT, OUT p_result VARCHAR(20))
BEGIN
  UPDATE orders
  SET status = 'canceled'
  WHERE id = p_order_id AND status = 'paid';

  IF ROW_COUNT() = 1 THEN
    UPDATE product p
    JOIN order_item i ON i.product_id = p.id
    SET p.stock = p.stock + i.qty
    WHERE i.order_id = p_order_id;
    SET p_result = '취소했다';
  ELSE
    SET p_result = '취소할 수 없다';
  END IF;
END$$

DELIMITER ;
```

이렇게 묶어 데이터베이스에 저장해 둔 것을 **저장 프로시저**(Stored Procedure)라고 한다. 흔히 프로시저라고 줄여 부른다. 이름 뒤의 괄호에는 밖과 주고받을 값을 적는다. `IN`은 부르는 쪽이 넣어 주는 값이고, `OUT`은 끝날 때 돌려줄 값이다. `BEGIN`과 `END` 사이가 할 일을 적는 몸이다.

첫 UPDATE는 상태가 `paid`인 주문만 고친다. 이미 취소했거나 배송이 시작된 주문이라면 고칠 행이 없다. `ROW_COUNT()`가 방금 고친 행의 수를 알려 주므로, 그 수가 1일 때만 재고를 되돌린다. 실수로 두 번 불러도 재고가 두 번 늘지 않는다.

위아래에 적은 `DELIMITER`는 SQL이 아니라 mysql 대화창에 하는 말이다. 대화창은 세미콜론을 만날 때마다 한 문장이 끝났다고 보고 서버로 보낸다. 몸 안에도 세미콜론이 있으니 그대로 두면 프로시저가 중간에서 잘린다. 그래서 만드는 동안만 문장의 끝을 `$$`로 바꿔 둔다.

만들어 둔 프로시저는 `CALL`로 부른다. 소라는 토마토 모종 100판이 담긴 20418번 주문으로 시험해 보고 되돌리기로 했다. 지금 재고는 480판이다.

```sql
START TRANSACTION;

CALL cancel_order(20418, @result);

SELECT @result AS result, stock
FROM product
WHERE id = 1;

ROLLBACK;
```

| result | stock |
|---|---:|
| 취소했다 | 580 |

`@result`는 지금 쓰는 세션 안에서만 사는 변수다. 프로시저가 `OUT`으로 돌려준 값을 여기에 받았다. 되돌리기 전에 같은 주문으로 한 번 더 부르면 "취소할 수 없다"가 나오고 재고는 580판 그대로다.

이름으로 묶었다고 두 UPDATE가 저절로 한 몸이 되지는 않는다. MySQL에서 프로시저만 부르면, 15장에서 본 것처럼 몸 안의 문장이 하나하나 따로 확정된다. 상태를 바꾼 다음 재고를 되돌리기 전에 오류가 나면 지난 8월의 일이 그대로 되풀이된다. 그래서 정말로 취소할 때도 위처럼 `START TRANSACTION`으로 열고, `ROLLBACK` 자리에 `COMMIT`을 적는다. 둘 다 되거나 하나도 안 되게 하는 이 묶음은 [45장](/study/database/45-transaction-acid)에서 제대로 배운다.

PostgreSQL의 프로시저는 적는 법이 꽤 다르다. 몸을 적은 언어를 `LANGUAGE plpgsql`로 밝히고, 몸 전체를 `$$` 둘로 감싸 글자로 넘긴다. 변수에 값을 넣을 때도 `SET` 대신 `:=`을 쓴다. 프로시저만 불러도 몸 전체가 한 트랜잭션으로 돈다는 것도 다르다. 하는 일이 같아도 MySQL에서 만든 것을 그대로 옮길 수는 없다.

### 값 하나를 물을 때는 함수

배송 담당이 주문 목록에 금액도 보고 싶다고 했다. 금액은 따로 적어 둔 곳이 없고, `order_item`의 수량과 값을 곱해서 더해야 나온다. 이런 셈에도 이름을 붙일 수 있다.

```sql
CREATE FUNCTION order_total(p_order_id INT) RETURNS INT
READS SQL DATA
RETURN (SELECT SUM(qty * price) FROM order_item WHERE order_id = p_order_id);
```

14장에서 쓴 함수들은 DBMS가 미리 만들어 둔 것이고, 이렇게 직접 만든 것은 **사용자 정의 함수**(User-Defined Function)라고 한다. `RETURNS`에는 돌려줄 값의 타입을, `RETURN`에는 돌려줄 값을 적는다. 몸이 한 문장뿐이면 `BEGIN`과 `END`도, `DELIMITER`도 필요 없다. `READS SQL DATA`는 데이터를 읽기만 한다는 표시인데, MySQL은 이런 표시가 없는 함수를 [기본 설정에서 만들어 주지 않는다](https://dev.mysql.com/doc/refman/8.4/en/stored-programs-logging.html).

```sql
SELECT id, status, order_total(id) AS total
FROM orders
ORDER BY ordered_at DESC
LIMIT 3;
```

| id | status | total |
|---:|---|---:|
| 20418 | paid | 120000 |
| 20417 | shipping | 367500 |
| 20416 | done | 45000 |

목록을 뽑는 쿼리는 짧아졌지만 할 일이 줄어든 것은 아니다. 함수는 행마다 한 번씩 불리고, 불릴 때마다 `order_item`을 따로 찾아간다. 큰 가게 `shop_big`에서 주문 만 건의 총액을 더해 보니 함수로는 67밀리초, JOIN으로는 7밀리초가 걸렸다. 몇 행을 보여 줄 때는 함수가 편하고, 많은 행을 셈할 때는 18장처럼 이어서 더하는 편이 낫다.

프로시저와 함수는 부르는 자리가 다르고, 할 수 있는 일도 거기서 갈린다. 함수는 쿼리가 도는 한가운데에서 불린다. 거기서 커밋하면 아직 끝나지 않은 쿼리가 반만 확정되므로, 함수의 몸에는 `COMMIT`을 [적지 못하게 막아 둔다](https://dev.mysql.com/doc/refman/8.4/en/stored-program-restrictions.html).

| 다른 점 | 프로시저 | 함수 |
|---|---|---|
| 부르는 법 | `CALL`로 따로 부른다 | 쿼리 속에서 부른다 |
| 돌려주는 값 | 없어도, 여럿이어도 된다 | 반드시 하나다 |
| 몸 안의 `COMMIT` | 된다 | 안 된다 |

일을 시킬 때는 프로시저, 값을 물을 때는 함수라고 기억하면 된다. 정보처리기사에서는 이 둘과 다음 절의 트리거를 묶어 절차형 SQL이라고 부른다.

## 2. 값이 바뀌면 저절로 남는 기록: 트리거

초록영농조합에서 전화가 왔다. 7월에는 토마토 모종을 1,100원에 샀는데 9월에는 1,200원이더라며, 언제 올랐느냐고 물었다. 소라가 뒤져 본 `order_item`에는 그때그때 판 값만 남아 있었다. 7월 21일에는 1,100원, 9월 15일에는 1,200원이다. 그 사이 언제, 누가 올렸는지는 적힌 곳이 없었다.

값을 고칠 때마다 기록을 한 행씩 남기면 다음에는 답할 수 있다. 문제는 값을 고치는 길이 하나가 아니라는 것이다. 지금은 소라와 개발자가 저마다 대화창에서 고치고, 봄에는 한꺼번에 올리고, 언젠가는 관리 화면도 생길 것이다. 길마다 기록하는 문장을 붙이기로 약속해도, 한 곳이 빠지면 그 변경은 흔적 없이 지나간다. 그래서 기록하는 일을 고치는 쪽이 아니라 고쳐지는 테이블에 맡긴다.

```sql
CREATE TABLE price_log (
  id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  product_id INT NOT NULL,
  old_price  INT NOT NULL,
  new_price  INT NOT NULL,
  changed_by VARCHAR(100) NOT NULL,
  changed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

DELIMITER $$

CREATE TRIGGER product_price_log
AFTER UPDATE ON product
FOR EACH ROW
BEGIN
  IF NEW.price <> OLD.price THEN
    INSERT INTO price_log (product_id, old_price, new_price, changed_by)
    VALUES (NEW.id, OLD.price, NEW.price, USER());
  END IF;
END$$

DELIMITER ;
```

테이블의 행이 들어오거나 바뀌거나 지워질 때 데이터베이스가 스스로 실행하는 코드를 **트리거**(Trigger)라고 한다. 방아쇠라는 뜻이다. `AFTER UPDATE ON product`는 `product`의 행이 바뀐 다음에 돌라는 말이고, `FOR EACH ROW`는 바뀐 행마다 한 번씩 돌라는 말이다. 몸에서 `OLD`는 바뀌기 전의 행, `NEW`는 바뀐 뒤의 행을 가리킨다. `USER()`는 지금 접속한 계정의 이름이다.

재고만 바뀐 때까지 적을 필요는 없으니 값이 달라졌는지부터 본다. `price`는 비어 있을 수 없는 컬럼이라 `<>`로 견주었다. NULL이 들어갈 수 있는 컬럼이었다면 `<>`는 NULL이던 칸에 값이 처음 들어온 순간을 놓친다. 그럴 때는 12장의 `<=>`를 써서 `NOT (NEW.email <=> OLD.email)`처럼 견준다.

봄에 모종 값을 10퍼센트 올리면 기록이 어떻게 남을까. 소라는 이번에도 되돌릴 셈으로 시험해 보았다.

```sql
START TRANSACTION;

UPDATE product
SET price = price * 1.1
WHERE kind = '모종';

SELECT id, product_id, old_price, new_price
FROM price_log;

ROLLBACK;
```

| id | product_id | old_price | new_price |
|---:|---:|---:|---:|
| 1 | 1 | 1200 | 1320 |
| 2 | 2 | 1500 | 1650 |
| 3 | 3 | 800 | 880 |
| 4 | 4 | 2500 | 2750 |

보낸 UPDATE는 한 문장인데 기록은 네 행이다. 바뀐 행이 넷이라 트리거가 네 번 돌았다.

![모종 네 행이 바뀔 때마다 트리거가 한 번씩 돌아 price_log에 네 행이 남는 모습](/images/study-database/26-trigger-rows-light.png)
![모종 네 행이 바뀔 때마다 트리거가 한 번씩 돌아 price_log에 네 행이 남는 모습](/images/study-database/26-trigger-rows-dark.png)

바뀌지 않은 퇴비 쪽에서는 트리거도 돌지 않았다. 거꾸로 만 행을 고치는 UPDATE라면 만 번 돈다. 그러니 트리거의 몸은 짧을수록 좋다.

시험을 되돌린 뒤 `price_log`를 세어 보면 0행이다. 트리거가 한 일은 그것을 부른 UPDATE와 한 트랜잭션에 들어 있어서 함께 되돌아간다. [트리거 안에서 오류가 나면 UPDATE도 실패한다](https://dev.mysql.com/doc/refman/8.4/en/trigger-syntax.html). 그래서 값만 바뀌고 기록이 빠지는 일은 없다. 대신 기록하는 쪽에 탈이 나면 값을 고칠 수도 없게 된다.

`AFTER` 자리에 `BEFORE`를 적으면 행이 바뀌기 직전에 돈다. 아직 들어가기 전이라 `SET NEW.price = …`로 값을 손보거나, 일부러 오류를 내서 변경을 막을 수 있다. 끝난 일을 적을 때는 `AFTER`, 들어올 값을 살필 때는 `BEFORE`를 쓰면 된다. 값의 범위를 막는 정도라면 트리거까지 갈 것 없이 10장의 CHECK가 먼저다.

PostgreSQL에서는 할 일을 함수로 먼저 만들고, 트리거에는 그 함수의 이름만 적는다. 도는 때와 `OLD`, `NEW`의 뜻은 같다.

### 연쇄로 지워진 행은 남지 않는다

테이블에 걸어 두었으니 어느 길로 바뀌든 기록이 남을 것 같다. 그런데 MySQL에는 빠져나가는 길이 하나 있다. 손님이 장바구니에 담았다가 뺀 상품을 알고 싶다는 준호의 부탁으로, 이번에는 지워진 행을 적는 트리거를 만들어 보자. 장바구니 `cart`를 지우면 거기 담긴 `cart_item`도 함께 지워지도록 `ON DELETE CASCADE`를 걸었다.

```sql
CREATE TABLE cart (
  id        INT PRIMARY KEY,
  opened_at DATETIME NOT NULL
);

CREATE TABLE cart_item (
  cart_id    INT NOT NULL,
  product_id INT NOT NULL,
  PRIMARY KEY (cart_id, product_id),
  FOREIGN KEY (cart_id) REFERENCES cart (id) ON DELETE CASCADE
);

CREATE TABLE cart_log (
  cart_id    INT NOT NULL,
  product_id INT NOT NULL
);

CREATE TRIGGER cart_item_removed
AFTER DELETE ON cart_item
FOR EACH ROW
  INSERT INTO cart_log (cart_id, product_id)
  VALUES (OLD.cart_id, OLD.product_id);
```

장바구니 하나에 상품 셋을 담는다. 7번 모종삽은 직접 빼고, 나머지 둘은 장바구니째 지운다.

```sql
INSERT INTO cart VALUES (1, '2026-12-01 10:00:00');
INSERT INTO cart_item VALUES (1, 2), (1, 5), (1, 7);

DELETE FROM cart_item WHERE cart_id = 1 AND product_id = 7;
DELETE FROM cart WHERE id = 1;

SELECT * FROM cart_log;
```

| cart_id | product_id |
|---:|---:|
| 1 | 7 |

`cart_item`에서는 세 행이 모두 사라졌는데 기록은 한 행뿐이다.

![직접 지운 행은 트리거를 거쳐 기록되고, 장바구니를 따라 지워진 두 행은 기록이 없는 모습](/images/study-database/26-cascade-gap-light.png)
![직접 지운 행은 트리거를 거쳐 기록되고, 장바구니를 따라 지워진 두 행은 기록이 없는 모습](/images/study-database/26-cascade-gap-dark.png)

MySQL에서는 [외래 키의 연쇄 동작이 트리거를 부르지 않는다](https://dev.mysql.com/doc/refman/8.4/en/create-trigger.html). 장바구니를 따라 지워진 둘은 트리거를 거치지 않고 사라진 것이다. 같은 실험을 PostgreSQL에서 하면 세 행이 모두 남는다. MySQL 9.7에서는 [`enable_cascade_triggers`를 켜서](https://dev.mysql.com/doc/relnotes/mysql/9.7/en/news-9-7-0.html) 부르게 할 수 있지만 기본은 꺼져 있다. 빠지면 안 되는 기록이라면 연쇄 삭제에 기대지 말고 `cart_item`부터 직접 지운다.

## 3. 1번부터 4번은 어디로 갔나

이번에는 되돌리지 않고 기록을 남겨 보기로 했다. 소라는 모종삽의 값을 하나 올리고, 첫 기록이 잘 남았는지 열어 보았다.

```sql
UPDATE product
SET price = 3200
WHERE id = 7;

SELECT id, product_id, old_price, new_price
FROM price_log;
```

| id | product_id | old_price | new_price |
|---:|---:|---:|---:|
| 5 | 7 | 3000 | 3200 |

기록은 한 행인데 번호가 5다. 1번부터 4번은 모종 값을 올려 보던 시험이 받아 갔고, 그 기록들은 `ROLLBACK`과 함께 사라졌다. 행은 되돌아갔는데 번호는 왜 돌아오지 않았을까.

두 사람이 같은 때에 값을 고친다고 해 보면 까닭이 보인다. 소라가 모종 네 가지를 번호로 짚어(`WHERE id <= 4`) 올려 보는 사이에, 준호가 모종삽의 값을 고치는 장면이다.

![소라의 시험이 1~4번을 받은 채 끝나지 않은 사이 준호가 5번을 받고, 되돌린 뒤 5번만 남는 흐름](/images/study-database/26-number-gap-light.png)
![소라의 시험이 1~4번을 받은 채 끝나지 않은 사이 준호가 5번을 받고, 되돌린 뒤 5번만 남는 흐름](/images/study-database/26-number-gap-dark.png)

준호의 기록에 번호를 매기는 순간(그림의 넷째 걸음), 소라의 시험은 아직 끝나지 않았다. 커밋될지 되돌아갈지 데이터베이스도 모른다. 구멍을 내지 않으려면 소라가 마음을 정할 때까지 준호를 세워 두어야 한다. 주문이 몰리는 봄날에 이렇게 하면 모든 주문이 앞 주문의 결말을 기다리며 한 줄로 선다. 그래서 [MySQL](https://dev.mysql.com/doc/refman/8.4/en/innodb-auto-increment-handling.html)도 [PostgreSQL](https://www.postgresql.org/docs/18/functions-sequence.html)도 한 번 내준 번호는 돌려받지 않는다. 구멍이 나는 대신 번호 때문에 기다리는 사람은 없다. (소라가 2절처럼 `kind`로 골랐다면 준호는 다른 까닭으로 기다린다. 모종인지 보느라 읽은 행까지 MySQL이 모두 잠그기 때문이고, 이 이야기는 [49장](/study/database/49-locks)에 있다.)

구멍은 다른 때에도 난다. UNIQUE에 걸려 거절된 INSERT도 번호를 하나 쓰고, 행을 지워도 그 번호는 다시 나오지 않는다. 번호에서 믿을 것은 서로 다르다는 사실 하나뿐이다. 마지막 번호가 5라고 해서 기록이 다섯 행인 것은 아니다.

세금계산서처럼 빠진 번호가 있으면 안 되는 서류에는 자동 번호를 쓰지 않는다. 마지막 번호를 적어 둔 행을 따로 두고, 그 행을 잠근 채 하나씩 올려 쓴다. 대신 그 서류만은 정말로 한 줄로 서서 만들어진다. 행을 잠그는 법도 49장에 있다.

### 테이블 밖의 번호표: 시퀀스

`AUTO_INCREMENT`는 테이블의 컬럼 하나에 붙은 속성이다. PostgreSQL과 Oracle에서는 번호를 내주는 것이 테이블 밖에 따로 있다. 은행 입구의 번호표 기계처럼 누를 때마다 다음 번호가 나온다. 이것이 **시퀀스**(Sequence)다. 다음 주문 번호인 20419부터 내주는 기계를 PostgreSQL에 하나 놓아 보자.

```sql
CREATE SEQUENCE order_no START WITH 20419;

SELECT nextval('order_no');
```

첫 번호는 20419이고, 다시 부르면 20420이 나온다. 되돌린 번호가 돌아오지 않는 것은 여기서도 같다. 기계가 테이블 밖에 있으니 여러 테이블이 한 기계에서 번호를 받을 수 있고, 행을 넣기 전에 번호부터 받아 둘 수도 있다. PostgreSQL에서 `AUTO_INCREMENT` 대신 쓰는 IDENTITY 컬럼도 속에는 시퀀스가 하나씩 들어 있다. MySQL에는 시퀀스가 없다.

번호를 언제 아느냐는 앱에서 차이를 만든다. 자바 앱이 행을 객체처럼 다루게 해 주는 Hibernate는 INSERT 여러 개를 모아 한 번에 보낼 줄 안다. 다만 저장하는 객체마다 번호를 바로 달아 두어야 한다. 시퀀스 방식에서는 번호를 미리 받아 달아 놓고 INSERT는 나중에 모아 보낸다. 행을 넣어 봐야 번호를 아는 `IDENTITY` 방식에서는 하나를 넣고 번호를 받은 다음에야 다음 것으로 넘어갈 수 있어서 [모아 보내지 못한다](https://github.com/hibernate/hibernate-orm/blob/7.1/documentation/src/main/asciidoc/userguide/chapters/domain/identifiers.adoc). `IDENTITY`는 Hibernate가 번호 받는 방식에 붙인 이름이라, MySQL의 `AUTO_INCREMENT`도 PostgreSQL의 IDENTITY 컬럼도 여기에 든다.

## 4. 요즘은 왜 아껴 쓰나

취소를 프로시저로 묶어 본 소라가 한 걸음 더 나아갔다고 해 보자. `orders`의 상태가 `canceled`로 바뀌면 재고를 되돌리는 일까지 트리거에 맡긴 것이다. 얼마 뒤 개발자가 앱에 취소 단추를 달았다. 트리거가 있는 줄 몰랐던 개발자는 상태를 바꾸고 재고를 되돌리는 코드를 함께 짰다. 그 뒤로 토마토 모종 100판을 취소하면 480판이던 재고가 680판이 된다. 앱의 코드를 아무리 읽어도 100판이 더 늘어난 까닭은 나오지 않는다.

트리거와 프로시저를 아껴 쓰는 첫째 까닭이 여기에 있다. 규칙이 앱과 데이터베이스 두 곳에 나뉘면, 한쪽만 읽은 사람이 전체를 모른 채 고치게 된다. 프로시저는 부르는 문장이라도 앱에 남지만 트리거는 그마저 없다.

둘째는 코드를 다루는 도구가 잘 닿지 않는다는 것이다. 앱의 코드는 Git에 쌓이고, 리뷰와 시험을 거쳐 나가고, 탈이 나면 앞 버전으로 되돌아간다. 프로시저는 데이터베이스 안에 산다. 지금 도는 `cancel_order`가 어떤 모습인지도 `SHOW CREATE PROCEDURE cancel_order`로 물어봐야 안다. 만드는 SQL을 파일로 남겨 차례대로 적용하면([DB 성능 최적화 9장](/study/db-optimization/09-migration)) 한결 낫지만, 시험하려면 그때마다 데이터베이스를 띄우고 자료부터 넣어야 한다.

셋째는 규모다. 손님이 몰리면 앱 서버는 대수를 늘려 일을 나눈다. 주문을 받아 적는 데이터베이스는 대개 한 대라 그렇게 하기 어렵다. 계산을 프로시저로 옮기면 가장 늘리기 어려운 곳에 일을 더 얹게 된다. 1절에서 보았듯 적는 법이 DBMS마다 달라서, 제품을 바꾸는 날에는 모두 다시 써야 한다는 부담도 있다.

### 그래도 맞는 자리

쓰지 말라는 이야기는 아니다. 이런 부담을 지고도 얻는 것이 큰 자리가 있다.

프로시저는 많은 행을 옮기거나 지우는 일에 맞는다. 앱에서 하면 문장 하나마다 데이터베이스까지 다녀와야 한다. 한 번 다녀오는 데 1밀리초가 든다고 치면(예시 값이다) 문장 만 개는 길에서만 10초를 쓴다. 프로시저로 묶으면 한 번만 다녀오면 된다. 미리 컴파일해 두어서 빠르다는 말도 있지만, MySQL은 해석한 프로시저를 [세션마다 따로 담아 두고 세션이 끝나면 버린다](https://dev.mysql.com/doc/refman/8.4/en/statement-caching.html). 기대할 것은 줄어든 왕복이다.

권한을 좁힐 때도 쓸모가 있다. MySQL의 프로시저는 25장의 뷰처럼 [만든 사람의 권한으로 돈다](https://dev.mysql.com/doc/refman/8.4/en/stored-objects-security.html)(PostgreSQL에서는 `SECURITY DEFINER`를 적어야 한다). 그래서 어떤 계정에 `orders`를 고칠 권한은 주지 않고 `cancel_order`를 부를 권한만 줄 수 있다. 그 계정으로는 상태만 바꾸고 재고를 잊는 일이 아예 일어나지 않는다. 권한을 주는 법은 [59장](/study/database/59-accounts-privileges)에서 배운다.

트리거는 2절의 값 기록처럼 어느 길로 바뀌든 남아야 하는 기록에 맞는다. 다만 앱이 계정 하나로 접속한다면 `USER()`에도 그 계정만 남는다. 화면에서 누가 눌렀는지까지 알고 싶으면 앱이 적어야 한다. 겹쳐 적어 둔 값을 트리거로 맞추는 이야기는 [32장](/study/database/32-beyond-bcnf)에서 다른 방법과 견준다.

하려는 일마다 먼저 떠올릴 자리가 다르다.

| 하려는 일 | 먼저 볼 자리 |
|---|---|
| 값의 범위와 짝을 지키기 | 제약 조건(10장) |
| 자주 바뀌는 업무 규칙 | 앱의 코드 |
| 어느 길로 바뀌든 남길 기록 | 트리거 |
| 많은 행을 옮기고 지우기 | 프로시저 |

여기에 없는 일이라면 스스로 물어본다. 이 규칙이 바뀌는 날, 누가 어디를 고치게 될까. 앱을 짜는 사람이 앱과 함께 고칠 규칙이라면 앱에 있어야 한다.

## 5. 때맞춰 돌리기, 한 행씩 읽기, 오류 받기

데이터베이스 안의 코드에서 아직 보지 않은 것이 셋 남았다. 정보처리기사에서 절차형 SQL과 함께 나오는 문법이라, 짧은 예로 모양을 익혀 둔다.

### 새벽 3시의 이벤트

담아 두기만 하고 잊은 장바구니가 자꾸 쌓인다. 30일이 지난 것을 새벽마다 지우는 일을 데이터베이스에 맡겨 보자.

```sql
CREATE EVENT clear_old_carts
ON SCHEDULE EVERY 1 DAY
STARTS CURRENT_DATE + INTERVAL 1 DAY + INTERVAL 3 HOUR
DO
  DELETE FROM cart
  WHERE opened_at < NOW() - INTERVAL 30 DAY;
```

정해 둔 때가 되면 데이터베이스가 스스로 돌리는 이런 코드가 **이벤트**(Event)다. `ON SCHEDULE` 뒤에 때를, `DO` 뒤에 할 일을 적는다. 여기서는 내일 새벽 3시부터 하루에 한 번씩이다. `EVERY` 대신 `AT`과 시각 하나를 적으면 그때 한 번만 돌고 사라진다. MySQL은 때를 살피는 이벤트 스케줄러를 [기본으로 켜 두므로](https://dev.mysql.com/doc/refman/8.4/en/events-configuration.html) 만들어 두기만 하면 돈다. 연습이었다면 `ALTER EVENT clear_old_carts DISABLE;`로 재워 둔다.

맡기기 전에 볼 것이 둘 있다. 여기서 새벽 3시는 [이벤트를 만든 세션의 시간대로](https://dev.mysql.com/doc/refman/8.4/en/create-event.html) 3시다. 시간대를 따로 맞추지 않아 UTC였다면 서울에서는 낮 12시에 돈다([9장](/study/database/09-date-other-types)). 또 장바구니를 지우면 담긴 상품은 연쇄로 지워지므로, 2절의 `cart_log`에는 아무것도 남지 않는다.

PostgreSQL에는 이벤트가 없다. 그래서 [pg_cron](https://github.com/citusdata/pg_cron) 같은 확장을 더하거나, 앱이나 운영체제의 예약 기능에 맡긴다.

### 한 행씩 꺼내는 커서

준호는 재고가 100 아래인 상품을 문자 한 통으로 받고 싶어 한다. SELECT의 결과는 여러 행인데 필요한 것은 글 한 줄이다. 결과를 한 행씩 꺼내 이어 붙이는 프로시저를 만들어 본다.

```sql
DELIMITER $$

CREATE PROCEDURE low_stock_memo(OUT p_memo TEXT)
BEGIN
  DECLARE v_name  VARCHAR(30);
  DECLARE v_stock INT;
  DECLARE v_done  BOOLEAN DEFAULT FALSE;
  DECLARE low CURSOR FOR
    SELECT name, stock FROM product WHERE stock < 100 ORDER BY stock;
  DECLARE CONTINUE HANDLER FOR NOT FOUND SET v_done = TRUE;

  OPEN low;
  each_row: LOOP
    FETCH low INTO v_name, v_stock;
    IF v_done THEN
      LEAVE each_row;
    END IF;
    SET p_memo = CONCAT_WS(', ', p_memo, CONCAT(v_name, ' ', v_stock));
  END LOOP;
  CLOSE low;
END$$

DELIMITER ;

CALL low_stock_memo(@memo);
SELECT @memo;
```

"물뿌리개 0, 요소 비료 20kg 35, 딸기 모종 40, 모종삽 80"이라는 한 줄이 나온다. 여기서 `low`라고 이름 붙인 것이 **커서**(Cursor)다. 쿼리의 결과에서 지금 어느 행을 볼 차례인지 짚고 있는 손가락 같은 것이다. 13장의 커서 방식(쪽 나누기)과는 이름만 같다. 쓰는 차례는 늘 같다. `DECLARE`로 어떤 쿼리를 훑을지 정하고, `OPEN`으로 열고, `FETCH`로 한 행을 꺼내 변수에 담고, 다 쓰면 `CLOSE`로 닫는다.

`LOOP`는 `LEAVE`를 만날 때까지 되풀이하라는 말이다. 언제 그만둘지는 커서가 알려 준다. 꺼낼 행이 더 없으면 `NOT FOUND`라는 신호가 오는데, 그때 할 일을 미리 적어 둔 것이 `HANDLER`가 든 줄이다. 여기서는 `v_done`을 참으로 바꿔 되풀이를 끝낸다. 14장에서 쓴 `CONCAT_WS`는 비어 있는 토막을 건너뛰므로 맨 앞에 쉼표가 남지 않는다.

그런데 이 일은 사실 한 문장이면 된다. 16장의 집계 함수처럼 여러 행을 하나로 모으는데, 더하는 대신 글자로 잇는 함수가 있다.

```sql
SELECT GROUP_CONCAT(name, ' ', stock ORDER BY stock SEPARATOR ', ') AS memo
FROM product
WHERE stock < 100;
```

똑같은 한 줄이 나온다(PostgreSQL에서는 `STRING_AGG`를 쓴다). SQL은 행의 묶음을 한꺼번에 다루는 말이라, 한 행씩 도는 코드는 더 길 뿐 아니라 느리다. `shop_big`에서 주문 상품 10만 행의 금액을 더해 보니 커서로는 64밀리초, `SUM` 한 문장으로는 10밀리초가 걸렸다. 커서를 꺼내기 전에 한 문장으로 쓸 수 없는지 먼저 본다. 행마다 `cancel_order`를 불러야 할 때처럼 정말 하나씩 해야 하는 일에만 남겨 둔다.

### 오류를 받아 말로 바꾸기

INSERT가 제약에 걸리면 프로시저는 그 자리에서 멈추고 부른 쪽에 오류를 던진다. 가입 화면에 `Duplicate entry 'minji@customer.example' for key 'member.email'`을 그대로 띄울 수는 없으니, 오류를 받아 손님이 읽을 말로 바꿔 보자.

```sql
DELIMITER $$

CREATE PROCEDURE add_member(
  IN p_id INT, IN p_name VARCHAR(30), IN p_email VARCHAR(100),
  OUT p_result VARCHAR(30)
)
BEGIN
  DECLARE EXIT HANDLER FOR 1062
    SET p_result = '이미 쓰는 이메일이다';

  INSERT INTO member (id, name, email, joined_on)
  VALUES (p_id, p_name, p_email, CURRENT_DATE);
  SET p_result = '가입했다';
END$$

DELIMITER ;

CALL add_member(1047, '민지네 2호점', 'minji@customer.example', @result);
SELECT @result;
```

답은 "이미 쓰는 이메일이다"이다. 1062는 기본 키나 UNIQUE에 걸려, 겹친다고 거절당했을 때의 오류 번호다. 이메일이 아니라 회원 번호가 겹쳐도 똑같이 1062이니, 정말 쓸 때는 회원 번호를 데이터베이스가 매기게 해야 이 답이 맞는다. 이 오류를 만나면 `HANDLER`에 적은 문장을 실행하고 프로시저를 끝낸다. 끝낸다는 뜻의 `EXIT`가 붙어 있어서다. 커서의 예에 있던 `CONTINUE`는 할 일을 한 뒤 하던 곳으로 돌아간다. 이렇게 오류를 받아 다루는 것을 **예외 처리**(Exception Handling)라고 한다. PostgreSQL과 Oracle에서는 몸의 끝에 `EXCEPTION WHEN … THEN`으로 적는다.

정보처리기사에서는 프로시저를 여섯 부분으로 나눠 부른다. 방금 만든 `add_member`에는 그 가운데 넷이 들어 있다.

| 부분 | 맡은 일 | `add_member`에서 |
|---|---|---|
| 선언부(DECLARE) | 이름과 변수를 정한다 | 이름과 괄호 안의 넷 |
| 시작/종료부(BEGIN, END) | 몸을 여닫는다 | `BEGIN`과 `END` |
| 제어부(CONTROL) | 조건과 되풀이를 적는다 | 없다 |
| SQL | 데이터를 다룬다 | `INSERT` |
| 예외부(EXCEPTION) | 오류를 받는다 | `HANDLER`가 든 문장 |
| 실행부(TRANSACTION) | 커밋하거나 되돌린다 | 없다 |

제어부는 `cancel_order`의 `IF`나 커서를 돌린 `LOOP`가 맡았다. 실행부는 지금까지 만든 어느 프로시저에도 없다. 커밋할지 되돌릴지를 부르는 쪽에 맡긴 것이고, 덕분에 1절에서 시험한 취소를 되돌릴 수 있었다.

::: tip 핵심 정리
- 프로시저는 여러 문장을 묶어 `CALL`로 시킨다. 다 되거나 하나도 안 되게 하려면 부르는 쪽이 트랜잭션으로 감싼다. 함수는 쿼리 속에서 행마다 불려 값 하나를 돌려준다.
- 트리거는 바뀐 행마다 저절로 돈다. 원래 문장과 한 트랜잭션이라 함께 남고 함께 되돌아간다. MySQL에서는 연쇄로 지워진 행에 돌지 않는다.
- AUTO_INCREMENT도 시퀀스도 한 번 내준 번호를 돌려받지 않는다. 번호에서 믿을 것은 서로 다르다는 사실뿐이다.
- 데이터베이스 안의 코드는 앱에서 보이지 않고, 시험하고 되돌리기 어렵고, 늘리기 어려운 서버를 쓴다. 자주 바뀌는 규칙은 앱에 둔다.
- 어느 길로 바뀌든 남길 기록에는 트리거가, 많은 행을 옮기고 지우는 일에는 프로시저가 맞는다.
:::

## 문제로 확인하기

::: quiz 확인
2절의 `price_log`와 트리거를 새로 만들고 아래 두 문장을 차례로 돌려 커밋했다. 비료는 퇴비 20kg(4,500원)과 요소 비료 20kg(12,000원) 둘이고, 7번 모종삽의 값은 3,000원이다. `price_log`에는 몇 행이 남는가?

```sql
UPDATE product SET price = price + 500 WHERE kind = '비료';
UPDATE product SET price = 3000, stock = 60 WHERE id = 7;
```

답: 2 | 2행 | 2개 | 두 행

첫 문장은 비료 두 행의 값을 바꾼다. 트리거가 두 번 돌아 기록도 두 행이 남는다. 문장마다 한 번 돈다고 보았다면 1이라고 답하기 쉽다.

둘째 문장에서도 트리거는 돈다. 모종삽의 행이 바뀌었기 때문이다. 하지만 값은 3,000원 그대로이고 재고만 달라졌으니 `IF`를 지나지 못해 기록은 남지 않는다.
:::

::: quiz 확인
`notice`는 방금 만든 빈 테이블이고 `id`는 `AUTO_INCREMENT`다. MySQL에서 아래를 차례로 돌리고 나면 가장 큰 `id`는 얼마인가?

```sql
START TRANSACTION;
INSERT INTO notice (title) VALUES ('휴무 안내'), ('택배 안내'), ('봄 예약');
ROLLBACK;

INSERT INTO notice (title) VALUES ('휴무 안내'), ('봄 예약');
```

답: 5 | 5번

되돌린 INSERT가 1, 2, 3번을 받아 갔고, 되돌려도 그 번호는 돌아오지 않는다. 뒤에 넣은 두 행은 4번과 5번이 된다.

남은 행은 둘인데 가장 큰 번호는 5다. 번호를 보고 몇 건인지 세면 틀리는 까닭이다.
:::

::: quiz 확인
회원이 탈퇴하면 그 회원의 장바구니도 지워지도록 외래 키에 `ON DELETE CASCADE`를 걸었다. 지워진 장바구니를 기록하려고 `cart`에 `AFTER DELETE` 트리거도 만들었다. 그런데 MySQL 8.4에서 회원을 지우자 장바구니는 사라졌는데 기록이 한 행도 없다. 어떻게 하면 기록이 남는가?

1. 회원을 지우기 전에 그 회원의 장바구니를 `DELETE`로 직접 지운다
2. 트리거를 `BEFORE DELETE`로 바꾼다
3. 트리거에서 `FOR EACH ROW`를 뺀다
4. 회원을 지운 뒤에 `COMMIT`을 한 번 더 한다

답: 1

MySQL 8.4에서는 외래 키의 연쇄로 지워진 행에 트리거가 돌지 않는다. `cart`의 행을 직접 지우는 문장이 있어야 트리거가 돌고 기록이 남는다.

`BEFORE`로 바꿔도 연쇄로 지울 때 부르지 않는 것은 같다. MySQL의 트리거는 행마다 도는 것뿐이라 `FOR EACH ROW`를 빼면 만들어지지도 않는다. `COMMIT`은 이미 한 일을 확정할 뿐, 돌지 않은 트리거를 돌리지 못한다.
:::

## 다음 챕터

[SQL의 뿌리: 관계 대수와 관계 해석](/study/database/27-relational-algebra)에서는 같은 답을 내는 두 쿼리가 정말 늘 같은지를 돌려 보지 않고 식으로 따져 본다.
