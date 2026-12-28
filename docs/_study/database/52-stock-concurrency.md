---
title: "마지막 한 판을 두 사람이 샀다"
description: "딸기 모종 40판을 두 농장이 30판씩 사고도 재고가 10판 남은 아침을 되짚는다. 조건을 붙인 UPDATE, FOR UPDATE, 버전 번호로 막아 보고, 손님 쉰 명이 몰리는 부하를 주어 무엇을 고를지 정한다."
date: 2026-12-24
tags: [데이터베이스, 동시성, 재고, 비관적 락, 낙관적 락]
prev: /study/database/51-serializable
next: /study/database/53-lock-wait-queue
---

# 마지막 한 판을 두 사람이 샀다

## 면접 질문

::: details Q1. (기본) 갱신 손실이란 무엇이고 왜 생기는가?
두 트랜잭션이 같은 값을 읽고 저마다 셈한 결과를 덮어써서, 한쪽의 변경이 사라지는 일이다. 재고 40판을 두 주문이 함께 읽고 둘 다 10판이라고 적으면, 60판이 팔렸는데 30판만 준다.

읽기와 셈과 쓰기가 나뉘어 있고 그 사이에 남이 끼어들 수 있어서 생긴다. 트랜잭션으로 묶어도 MySQL과 PostgreSQL의 기본 격리 수준에서는 그대로 생긴다. PostgreSQL은 REPEATABLE READ부터 나중 쪽을 오류로 되돌린다.
:::

::: details Q2. (기본) 재고를 빼는 코드를 어떻게 짜겠는가?
조건을 붙인 UPDATE 한 문장으로 뺀다. `UPDATE product SET stock = stock - 30 WHERE id = 4 AND stock >= 30`을 보내고 바뀐 행의 수를 본다. 1이면 팔았고 0이면 모자란 것이다. 확인과 셈을 데이터베이스가 그 행을 잠근 채로 하므로 남이 끼어들 틈이 없다.

같은 트랜잭션에서 주문과 담은 상품을 이어 적고, 모자라면 모두 롤백한다. 재고에는 `CHECK (stock >= 0)`도 걸어 두어, 조건을 빠뜨린 코드가 생겨도 음수가 되지 않게 한다.
:::

::: details Q3. (기본) 비관적 락과 낙관적 락은 무엇이 다르고, 언제 무엇을 쓰는가?
비관적 락은 부딪힐 것으로 보고 읽을 때 `SELECT … FOR UPDATE`로 미리 잠근다. 낙관적 락은 부딪힐 일이 드물 것으로 보고 잠그지 않다가, 쓸 때 버전 번호가 그대로인지 확인한다. 부딪혔을 때 앞의 것은 나중 쪽이 기다리고, 뒤의 것은 나중 쪽이 실패한다.

같은 행에 몰리고 고치기 전에 읽고 따질 것이 많으면 비관적 락이 맞다. 부딪힐 일이 드물고 사람이 화면을 오래 열어 두는 수정이면 낙관적 락이 맞다. 한 행의 수를 더하고 빼는 일이면 둘 다 필요 없이 UPDATE 한 문장으로 끝낸다.
:::

::: details Q4. (기본) JPA의 @Version은 어떻게 동작하는가?
엔티티를 고칠 때 `WHERE id = ? AND version = ?`을 붙인 UPDATE를 보내고 버전을 1 올린다. 바뀐 행이 0이면 남이 먼저 고친 것이므로 `OptimisticLockException`을 던진다. Spring에서는 `ObjectOptimisticLockingFailureException`으로 올라온다.

다시 하려면 새 트랜잭션에서 처음부터 읽어야 한다. `@Version`이 없으면 Hibernate는 고치지 않은 칸까지 처음 읽은 값으로 채워 보낸다. 이름만 고쳤는데 그 사이에 줄어든 재고가 되살아날 수 있다.
:::

::: details Q5. (심화) `SELECT … FOR UPDATE`로 재고를 지킬 때 조심할 것은?
트랜잭션 안에서, 맨 앞에서, 짧게 쥔다.

자동 커밋 상태에서 부르면 문장이 끝나는 순간 락이 풀린다. MySQL에서는 잠그기 전에 보통의 SELECT를 먼저 보내면 스냅샷이 그때 찍혀, 잠근 다음에 세어도 옛 값이 나온다. 재고를 보고 판단하는 코드는 모두 `FOR UPDATE`로 읽어야 한다. 보통의 SELECT는 락 앞에 서지 않는다. 락을 쥔 채 카드사의 답을 기다리지 않고, 상품이 여럿이면 번호가 작은 것부터 잠근다.
:::

::: details Q6. (심화) 인기 상품의 재고를 버전으로 확인하며 빼면 어떻게 되는가?
한 사람이 성공할 때마다 같은 버전을 읽은 나머지가 모두 실패한다. 다시 하는 사람끼리 또 부딪혀 일이 불어난다. 손님 쉰 명이 한 상품에 주문 2,000건을 넣게 해 보니, 세 번까지 다시 하게 했는데도 628건이 오류로 끝났고 모종은 128판이 남았다.

같은 주문을 상품 천 가지에 흩어 놓으면 오류가 하나도 없었다. 낙관적 락은 부딪힐 일이 드물 때 쓰는 방법이다. 재고처럼 몰리는 행에는 조건을 붙인 UPDATE나 `FOR UPDATE`를 쓴다.
:::

::: info 학습 목표
- 읽고 셈해서 쓰는 코드에서 갱신 손실이 생기는 순서를 설명할 수 있다.
- 조건을 붙인 `UPDATE`와 바뀐 행의 수로 재고를 넘겨 팔지 않는 주문을 쓸 수 있다.
- `FOR UPDATE`가 필요한 일과 그때 지킬 것을 가려낼 수 있다.
- 버전 번호로 오래 열어 둔 화면의 덮어쓰기를 막을 수 있다.
- 얼마나 몰리는지와 무엇을 따지는지를 보고 방법을 고를 수 있다.
:::

::: tip 시작하기 전에
잠그며 읽는 `FOR UPDATE`는 [49장](/study/database/49-locks)에, 다시 시도하는 코드는 [51장](/study/database/51-serializable)에 있다.
:::

딸기 모종이 40판 남은 아침, 민지네 농장과 초록영농조합이 저마다 30판을 주문했다. 두 농장 모두 주문이 끝났다는 문자를 받았다. 점심에 모종을 꺼내러 간 준호는 난감해졌다. 보내야 할 것은 60판인데 온실에는 40판뿐이다.

더 이상한 것은 앱에 적힌 재고였다. 모자란다고 하기는커녕 아직 10판이 남았다고 한다. 음수였다면 [10장](/study/database/10-constraints)의 CHECK가 막았을 텐데, 10은 멀쩡한 수라 아무 데도 걸리지 않았다. 소라가 기록을 뒤져 보니 두 주문은 1초도 안 되는 사이에 겹쳐 있었다.

## 1. 읽고, 셈하고, 쓰는 사이

주문을 받는 코드는 이렇게 생겼다. `inTransaction`은 51장에서 만든, 트랜잭션을 열고 닫아 주는 함수다.

```java
inTransaction(db, con -> {
  int stock = readStock(con, 4);        // SELECT stock FROM product WHERE id = 4
  if (stock < 30) return "재고가 모자란다";
  writeStock(con, 4, stock - 30);       // UPDATE product SET stock = ? WHERE id = 4
  writeOrder(con, memberId, 4, 30);     // orders와 order_item에 적는다
  return "주문이 끝났다";
});
```

재고를 읽고, 넉넉한지 보고, 30을 뺀 값을 적는다. 혼자 돌면 틀릴 데가 없다. 그날 아침처럼 두 주문이 겹치면 어떻게 되는지 `practice`에서 문장만 뽑아 따라가 보자. A가 민지네 농장, B가 초록영농조합이고, 딸기 모종은 4번 상품이다.

```text
A> BEGIN;
A> SELECT stock FROM product WHERE id = 4;
   -- 40

B> BEGIN;
B> SELECT stock FROM product WHERE id = 4;
   -- 40

A> UPDATE product SET stock = 10 WHERE id = 4;
   -- 1 row affected
A> COMMIT;

B> UPDATE product SET stock = 10 WHERE id = 4;
   -- 0 rows affected
B> COMMIT;
```

![두 주문이 재고 40판을 함께 읽고 저마다 10판이라고 적어서 60판이 팔렸는데 30판만 줄어드는 순서](/images/study-database/52-lost-update-light.png)
![두 주문이 재고 40판을 함께 읽고 저마다 10판이라고 적어서 60판이 팔렸는데 30판만 줄어드는 순서](/images/study-database/52-lost-update-dark.png)

두 앱은 저마다 40에서 30을 빼 10을 적었다. 그런데 6번이 적은 10은 A가 30판을 판 것을 모르고 셈한 값이다. B의 창에 나온 `0 rows affected`가 이 사고를 그대로 보여 준다. 이미 10인 칸에 10을 적으라고 했으니 바뀐 것이 없다. 30판을 뺐다고 여긴 문장이 실제로는 아무 일도 하지 않은 것이다.

이렇게 같은 값을 읽고 저마다 셈해서 덮어쓰는 바람에 한쪽의 변경이 사라지는 일을 **갱신 손실**(Lost Update)이라고 한다. 정보처리기사에서는 갱신 분실이라고 부른다. [1장](/study/database/01-why-database)에서 둘이 재고 10을 함께 읽고 저마다 9로 고치던 일이 이것이었다.

### 트랜잭션으로 묶었는데도

두 주문은 `BEGIN`으로 열고 `COMMIT`으로 닫았다. 그런데도 막지 못한 까닭은 B가 셈에 쓴 40이 낡았다는 것을 데이터베이스가 모르기 때문이다. 읽은 뒤에 앱에서 무엇을 했는지는 보이지 않고, `stock`을 10으로 고치라는 말만 들린다. A는 이미 커밋하고 락을 놓았으니 B를 세울 것도 없었다.

격리 수준을 하나씩 바꿔 가며 같은 차례로 돌려 보았다.

| 격리 수준 | MySQL | PostgreSQL |
|---|---|---|
| READ COMMITTED | 사라진다 | 사라진다(기본값) |
| REPEATABLE READ | 사라진다(기본값) | B가 40001을 받는다 |
| SERIALIZABLE | 한쪽이 1213을 받는다 | B가 40001을 받는다 |

두 DBMS 모두 기본값에서는 조용히 사라진다. PostgreSQL이 REPEATABLE READ에서 내는 오류는 [48장](/study/database/48-mvcc)에서 본 그것이다. 내 스냅샷을 찍은 뒤에 남이 고친 행은 고치지 못하게 한다. 이렇게 단계를 올려 막을 수도 있지만, 그러면 부딪힐 때마다 51장처럼 처음부터 다시 해야 한다. 재고 한 칸을 줄이는 일에는 훨씬 간단한 길이 있다.

## 2. 셈까지 맡기기

사고는 셈을 앱이 해서 났다. 읽어 간 값으로 셈하는 동안 진짜 재고가 달라질 수 있기 때문이다. 그렇다면 10이라고 적으라는 대신 30을 빼라고 부탁하면 된다. [15장](/study/database/15-dml)에서 재고를 200판 늘릴 때 쓴 방법이다. 이번에는 모자라지 않은지 보는 일까지 `WHERE`에 넣어 함께 맡긴다.

```sql
UPDATE product
SET stock = stock - 30
WHERE id = 4
  AND stock >= 30;
```

확인하고, 셈하고, 적는 일이 문장 하나에 들어갔다. 재고를 40으로 되돌리고 같은 아침을 다시 살아 본다.

```text
A> BEGIN;
A> UPDATE product SET stock = stock - 30 WHERE id = 4 AND stock >= 30;
   -- 1 row affected

B> BEGIN;
B> UPDATE product SET stock = stock - 30 WHERE id = 4 AND stock >= 30;
   -- 답이 오지 않는다

A> COMMIT;
```

A가 커밋하는 순간 멈춰 있던 B의 창에 답이 온다. `0 rows affected`다.

![30판을 빼라는 두 문장 가운데 나중 것이 앞의 커밋을 기다렸다가 10판을 보고 0행을 고치는 순서](/images/study-database/52-one-statement-light.png)
![30판을 빼라는 두 문장 가운데 나중 것이 앞의 커밋을 기다렸다가 10판을 보고 0행을 고치는 순서](/images/study-database/52-one-statement-dark.png)

`UPDATE`는 고칠 행을 잠그고, 스냅샷이 아니라 지금의 값을 본다. 그래서 B는 4번에서 기다렸다가 A가 남긴 10판을 놓고 조건을 따졌다. 30판이 안 되니 고칠 행이 없다. 같은 0행이라도 1절의 것과는 뜻이 다르다. 이번에는 팔지 않았다는 답이다. PostgreSQL도 기본값에서 [기다린 뒤에 조건을 다시 따져](https://www.postgresql.org/docs/18/transaction-iso.html#XACT-READ-COMMITTED) 똑같이 0행을 낸다.

앱은 바뀐 행의 수만 보면 된다. 1이면 팔았고, 0이면 모자란 것이다.

### 주문 한 건을 끝까지

재고만 빼서는 주문이 되지 않는다. 주문과 담은 상품까지 한 트랜잭션에 적는다. 차례는 [50장](/study/database/50-deadlock)에서 정한 대로 재고가 먼저다. 두 창을 닫고 재고를 40으로 되돌린 다음 돌려 본다.

```sql
BEGIN;

UPDATE product
SET stock = stock - 30
WHERE id = 4
  AND stock >= 30;

-- 바뀐 행이 0이면 여기서 ROLLBACK하고, 재고가 모자란다고 알린다

INSERT INTO orders (id, member_id, ordered_at, status)
VALUES (20419, 1042, '2026-12-24 09:10:00', 'paid');

INSERT INTO order_item (order_id, product_id, qty, price)
VALUES (20419, 4, 30, 2500);

COMMIT;
```

담은 상품이 여럿이면 번호가 작은 것부터 하나씩 뺀다. 하나라도 0행이 나오면 앞에서 뺀 것까지 모두 롤백한다. 재고보다 많이 담지 못하게 하는 규칙을 10장이 주문 받는 코드에 맡겼는데, 그 일을 하는 것이 `stock >= 30`이라는 조건이다.

그렇다고 `stock`에 걸린 CHECK를 뗄 것은 아니다. 언젠가 누가 조건을 빠뜨린 코드를 짜면, 10판에서 30판을 빼려는 순간 데이터베이스가 막아 준다.

```text
ERROR 3819 (HY000): Check constraint 'product_chk_2' is violated.
```

조건은 손님에게 모자란다고 말해 주려고 붙이고, CHECK는 코드가 틀렸을 때를 대비해 둔다. 실험이 끝났으면 넣은 주문을 지우고 재고를 되돌린다.

```sql
DELETE FROM order_item WHERE order_id = 20419;
DELETE FROM orders WHERE id = 20419;
UPDATE product SET stock = 40 WHERE id = 4;
```

## 3. 미리 잠그기

딸기 모종을 찾는 농장이 늘자 소라가 규칙을 하나 더했다. 고루 돌아가도록 한 농장이 한 달에 30판까지만 사게 한 것이다. 이제 재고만 봐서는 팔 수 있는지 알 수 없다. 그 농장이 이번 달에 산 딸기 모종을 `orders`와 `order_item`에서 더해 보고, 쿠폰을 쓸 수 있는지도 따져야 한다. `UPDATE` 한 문장에 담기에는 읽을 것이 많다.

이럴 때는 다 따질 때까지 남이 끼어들지 못하게 한다. 재고의 행을 읽으면서 잠그는 것이다.

```text
A> BEGIN;
A> SELECT stock FROM product WHERE id = 4 FOR UPDATE;
   -- 40

B> BEGIN;
B> SELECT stock FROM product WHERE id = 4 FOR UPDATE;
   -- 답이 오지 않는다
```

A는 딸기 모종의 행을 쥔 채로 이번 달에 산 것을 더해 본다.

```sql
SELECT COALESCE(SUM(i.qty), 0) AS bought
FROM orders o
JOIN order_item i ON i.order_id = o.id
WHERE o.member_id = 1042
  AND i.product_id = 4
  AND o.status <> 'canceled'
  AND o.ordered_at >= '2026-12-01';
```

답은 0이다. 재고도 넉넉하니 A는 30판을 빼고 주문을 적고 커밋한다. 그제야 B가 깨어나 10판을 읽는다. 보통의 `SELECT`였다면 40을 보았겠지만, 잠그며 읽으면 지금의 값이 보인다. 덕분에 B의 앱은 0행이라는 답보다 나은 말을 할 수 있다. 10판이 남았는데 그만큼만 사겠느냐고 물어보는 것이다.

부딪힐 것으로 보고 읽을 때부터 잠가 두는 이 방법을 **비관적 락**(Pessimistic Lock)이라고 한다. 규칙이 하나 늘었어도 틈은 생기지 않는다. 같은 농장이 두 창에서 한꺼번에 주문해도 나중 것은 앞의 것이 끝난 다음에야 산 양을 더하므로, 둘이 합쳐 30판을 넘기지 못한다. 51장의 당직표를 지킨 방법과 같다. 따라 해 보았으면 두 창 모두 `ROLLBACK;`으로 닫고, A를 커밋까지 했다면 2절 끝의 세 문장으로 되돌린다.

### 잠글 때 지킬 것

락은 트랜잭션이 끝나면 풀린다. 자동 커밋 상태에서 `FOR UPDATE`를 부르면 문장이 끝나는 순간 트랜잭션도 끝난다. 재고를 읽자마자 [49장](/study/database/49-locks)의 방법으로 행에 건 락을 세어 보니, `BEGIN` 안에서는 하나가 남아 있었고 밖에서는 하나도 없었다.

잠그는 문장은 맨 앞에 둔다. 차례를 바꿔 산 양부터 더하고 나서 재고를 잠그게 해 보았다. 앞의 주문이 20판을 사고 커밋했는데도, 기다리다 들어온 B가 다시 더한 값은 0이었다. 처음 더하던 순간에 MySQL이 스냅샷을 찍어 두었기 때문이다. 잠그는 문장이 먼저면 스냅샷은 기다림이 끝난 뒤에야 찍히므로, 앞의 주문이 산 20판까지 더해진다. 50장에서 첫 주문을 셀 때 조심한 것과 같은 까닭이다.

재고를 보고 판단하는 코드는 빠짐없이 `FOR UPDATE`로 읽어야 한다. 보통의 `SELECT`는 락 앞에 서지 않고 지나가므로, 옛 코드가 하나라도 남아 있으면 1절의 사고가 그 코드에서 다시 난다.

그리고 짧게 쥔다. 락을 쥔 채 카드사의 답을 기다리면, 딸기 모종을 사려는 사람이 모두 그 답을 함께 기다린다. 얼마나 기다리게 둘지는 [53장](/study/database/53-lock-wait-queue)에서 정한다.

## 4. 쓸 때 확인하기

준호가 딸기 모종의 이름에 품종을 적으려고 상품 화면을 열었다. 이름을 고치다가 전화를 받았고, 5분 뒤에 저장을 눌렀다. 그 사이에 민지네 농장이 30판을 사서 재고는 10판이 되어 있었다. 그런데 준호가 저장하자 재고가 다시 40판으로 돌아왔다. 화면이 이름만이 아니라 열 때 읽어 둔 값과 재고까지 모두 적어 보냈기 때문이다. 1절의 갱신 손실이 5분에 걸쳐 일어난 셈이다.

이번에는 `FOR UPDATE`로 지킬 수 없다. 화면을 여는 요청과 저장하는 요청은 서로 다른 트랜잭션이다. 둘을 하나로 묶어 5분을 열어 두면, 49장의 점심때처럼 딸기 모종 주문이 모두 준호를 기다린다. 그래서 잠그는 대신, 저장할 때 그 사이에 바뀌었는지를 확인한다. 행마다 고친 횟수를 적어 두면 알 수 있다.

```sql
ALTER TABLE product
ADD COLUMN version INT NOT NULL DEFAULT 1;
```

행을 고치는 문장은 모두 이 버전을 1씩 올린다. 화면은 열 때 읽은 버전을 들고 있다가, 저장할 때 아직 그대로인지를 조건에 넣는다. A가 준호의 화면, B가 민지네 농장의 주문이다.

```text
A> SELECT name, price, stock, version FROM product WHERE id = 4;
   -- 딸기 모종, 2500, 40, 1

B> UPDATE product SET stock = stock - 30, version = version + 1
   WHERE id = 4 AND stock >= 30;
   -- 1 row affected

A> UPDATE product
   SET name = '딸기 모종(설향)', price = 2500, stock = 40, version = version + 1
   WHERE id = 4 AND version = 1;
   -- 0 rows affected
```

![준호가 화면을 열어 둔 사이에 주문이 재고를 빼고 버전을 올려, 저장할 때 버전이 달라 0행이 되는 순서](/images/study-database/52-stale-screen-light.png)
![준호가 화면을 열어 둔 사이에 주문이 재고를 빼고 버전을 올려, 저장할 때 버전이 달라 0행이 되는 순서](/images/study-database/52-stale-screen-dark.png)

6번의 0행은 그 사이에 누가 고쳤다는 뜻이다. 앱은 덮어쓰지 않고, 바뀐 내용을 다시 읽어 준호에게 보여 준다. 부딪힐 일이 드물 것으로 보고 일단 하게 두었다가 쓸 때 확인하는 이 방법이 **낙관적 락**(Optimistic Lock)이다. 이름은 락이지만 화면이 열려 있는 동안 아무것도 잠그지 않는다. 49장에서 본 낙관적 검증을 앱이 하는 것이다.

버전은 지키려는 칸을 고치는 코드가 빠짐없이 올려야 듣는다. 하나라도 빠뜨리면 그 변경은 아무도 모르게 덮인다. 그런데 주문마다 올리게 하면, 잘 팔리는 상품은 준호가 저장할 때마다 0행이 된다. 그래서 가게는 둘을 나눴다. 화면은 사람이 고친 이름과 값만 보내고 버전으로 확인한다. 재고는 화면이 보내는 칸에서 아예 빼고 2절의 문장에 맡긴다. 32장에서 여러 일이 함께 고치는 자리라고 표시해 둔 `product`를, 일마다 고치는 칸으로 갈라 놓은 것이다.

버전 대신 마지막으로 고친 시각을 견주기도 한다. MySQL의 `DATETIME`은 따로 적지 않으면 초까지만 담으므로, 같은 초에 두 번 고치면 바뀐 것을 놓친다. 1씩 오르는 수가 안전하다.

### JPA에 맡기면

행을 객체로 다루게 해 주는 JPA를 쓰면 이 사고가 더 쉽게 난다. 객체의 이름만 고쳤는데 Hibernate 7.4가 보낸 문장은 이랬다.

```text
update product set kind=?,name=?,price=?,stock=? where id=?
```

고치지 않은 칸까지 처음 읽은 값으로 채워 보낸다. 읽은 뒤에 다른 트랜잭션이 30판을 빼게 해 보니, 줄어든 재고가 이 문장과 함께 40판으로 되살아났다. 버전을 담을 필드를 두고 `@Version`을 붙이면 달라진다.

```java
@Entity
public class Product {
  @Id private Long id;
  private String name;
  private String kind;
  private int price;
  private int stock;
  @Version private int version;    // 앱은 읽기만 한다. 올리는 일은 JPA가 한다
}
```

```text
update product set kind=?,name=?,price=?,stock=?,version=? where id=? and version=?
```

바뀐 행이 0이면 JPA는 `OptimisticLockException`을 던지고, Spring에서는 `ObjectOptimisticLockingFailureException`으로 바뀌어 올라온다. 이때 트랜잭션은 되돌아간다. 다시 할 것이면 51장의 코드처럼 바깥에서 새 트랜잭션으로 처음부터 읽는다. 사람이 고치던 화면이라면 다시 하지 말고, 무엇이 바뀌었는지 보여 주고 물어본다.

2절과 3절의 방법도 JPA로 쓸 수 있다. Spring Data JPA에서는 메서드의 이름과 쿼리만 적은 인터페이스를 두면, 그것을 실제로 돌리는 코드를 [대신 만들어 준다](https://docs.spring.io/spring-data/jpa/reference/jpa.html). 이런 인터페이스를 저장소(repository)라고 한다.

```java
public interface ProductRepository extends JpaRepository<Product, Long> {

  // 2절: 바뀐 행의 수가 돌아온다. 0이면 모자란 것이다
  @Modifying
  @Query("update Product p set p.stock = p.stock - :qty where p.id = :id and p.stock >= :qty")
  int takeStock(long id, int qty);

  // 3절: SELECT … FOR UPDATE로 나간다
  @Lock(LockModeType.PESSIMISTIC_WRITE)
  @Query("select p from Product p where p.id = :id")
  Optional<Product> findForUpdate(long id);
}
```

두 메서드 모두 `@Transactional`이 붙은 메서드 안에서 부른다. 저장소에 새로 적은 메서드는 [스스로 트랜잭션을 열지 않고](https://docs.spring.io/spring-data/jpa/reference/jpa/transactions.html), 3절에서 보았듯 락은 트랜잭션이 끝나면 풀리기 때문이다.

## 5. 고르기

51장의 SERIALIZABLE까지 치면 막는 방법이 넷이 되었다. 무엇을 고를지는 사람이 몰렸을 때 갈린다. 실습 서버와 따로 띄운 MySQL 8.4에 딸기 모종 1,500판을 들여놓고, 손님 쉰 명이 한 판씩 주문을 이어 넣어 모두 2,000건이 되게 했다. 맞게 처리했다면 1,500건이 팔리고 500건은 모자란다는 답을 받아야 한다. 버전과 SERIALIZABLE은 51장의 코드처럼 세 번까지 다시 하게 했다.

![재고 1,500판에 주문 2,000건이 몰렸을 때 다섯 방법에서 팔린 주문, 모자란 주문, 오류로 끝난 주문의 수](/images/study-database/52-load-light.png)
![재고 1,500판에 주문 2,000건이 몰렸을 때 다섯 방법에서 팔린 주문, 모자란 주문, 오류로 끝난 주문의 수](/images/study-database/52-load-dark.png)

맨 위가 1절의 코드다. 2,000건이 모두 팔렸는데 재고에는 1,460판이 남았다. 쉰 명이 같은 수를 읽고 같은 수를 적기를 되풀이하는 바람에, 쉰 건이 팔릴 때마다 한 판씩만 줄었다. 아래의 넷은 아무도 재고를 넘겨 팔지 않았다. 그런데 그 가운데 둘은 많은 손님을 오류로 돌려보냈다.

버전 확인에서는 한 사람이 성공할 때마다 같은 버전을 읽은 나머지가 모두 0행을 받는다. 다시 하는 사람끼리 또 부딪혀서 628건은 세 번 만에도 되지 않았다. 살 사람은 줄을 섰는데 모종은 128판이 남았으니 가게로서는 답답한 일이다. SERIALIZABLE에서는 여럿이 재고의 행에 공유 락을 함께 건 채 고치려 하다가 데드락을 되풀이했다.

2,000건을 다 처리하는 데 걸린 시간도 재었다. 오른쪽 칸은 같은 주문을 상품 천 가지에 고루 흩어 놓았을 때다.

| 방법 | 한 상품에 몰릴 때(초) | 천 가지에 흩어질 때(초) |
|---|---:|---:|
| 조건을 붙인 `UPDATE` | 2.5 | 0.7 |
| `FOR UPDATE` | 3.2 | 0.9 |
| 버전 확인 | 4.1 | 1.1 |
| SERIALIZABLE | 3.7 | 1.4 |

한 문장으로 끝내는 쪽이 가장 빨랐다. `FOR UPDATE`는 읽고 나서 고치라고 한 번 더 오가는 동안에도 락을 쥐고 있으니 그만큼 늦다. 흩어지면 부딪힐 일이 거의 없어 차이도 작아진다. 버전 확인에서 다시 한 주문은 52건뿐이었고, 오류로 끝난 손님은 한 명도 없었다. 낙관적이어도 되는 것은 이럴 때다.

### 가게가 정한 차례

먼저 한 행의 수를 더하거나 빼는 일인지 본다. 재고와 적립금이 그렇다. 그러면 조건을 붙인 `UPDATE` 한 문장이 첫째 선택이다. 짧고, 다시 할 일도 없다.

고치기 전에 읽고 따질 것이 많으면 `FOR UPDATE`로 잠그고 시작한다. 한 농장에 30판까지라는 규칙이 여기에 든다. 무엇을 잠가야 할지 콕 집을 수 없을 때에야 SERIALIZABLE을 생각한다.

사람이 화면을 열어 두고 고치는 일이라면 버전으로 확인한다. 사람을 기다리며 락을 쥘 수는 없고, 다행히 이런 화면은 부딪힐 일도 드물다.

어느 방법을 써도 한 행은 한 번에 한 사람만 고친다. 이 실험에서 딸기 모종 한 행이 받아 낸 주문은 가장 빠른 방법으로도 1초에 800건쯤이었다. 이보다 많이 몰리는 선착순 판매라면 고치는 방법을 바꿔서 될 일이 아니다. 주문을 일단 줄로 세워 두고 뒤에서 차례로 처리하는 길로 가야 하고, 그 줄을 만드는 법은 53장에서 본다.

같은 손님이 단추를 두 번 누른 것도 막지 못한다. 재고만 넉넉하면 30판이 두 번 빠진다. 같은 부탁이 또 온 것인지 알아보는 방법은 [64장](/study/database/64-distributed-transaction)에 있다.

실험이 끝났으면 더한 컬럼을 치우고 재고를 되돌려, 53장을 처음 모습에서 시작한다.

```sql
ALTER TABLE product
DROP COLUMN version;

UPDATE product SET stock = 40 WHERE id = 4;
```

::: tip 핵심 정리
- 같은 값을 읽고 저마다 셈해서 덮어쓰면 한쪽의 변경이 사라진다. 트랜잭션으로 묶어도 두 DBMS의 기본값에서는 막지 못한다.
- 한 행의 수를 더하고 빼는 일은 조건을 붙인 `UPDATE` 한 문장에 맡기고 바뀐 행의 수를 본다. 0이면 모자란 것이다.
- 주문은 재고를 먼저 빼고 주문과 담은 상품을 적는다. CHECK는 코드가 틀렸을 때를 위해 남겨 둔다.
- 읽고 따질 것이 많으면 `FOR UPDATE`로 잠그고 시작한다. 트랜잭션 안에서, 맨 앞에서, 짧게 쥔다.
- 사람이 오래 열어 두는 화면은 버전으로 확인한다. 0행이면 덮어쓰지 말고 바뀐 것을 보여 준다.
- 한 행에 몰리면 버전 확인은 실패가 쏟아진다. 흩어져 있으면 어느 방법이든 차이가 작다.
:::

## 문제로 확인하기

::: quiz 확인
상추 모종(3번)은 750판이다. A는 50판을, B는 100판을 산다. B의 앱은 조건을 붙인 `UPDATE`로 고쳤는데 A의 앱은 아직 옛 코드다. 아래 차례대로 처리되고 나면 재고에는 몇 판이라고 적혀 있는가?

```text
A> BEGIN;
A> SELECT stock FROM product WHERE id = 3;
   -- 750

B> UPDATE product SET stock = stock - 100 WHERE id = 3 AND stock >= 100;

A> UPDATE product SET stock = 700 WHERE id = 3;
A> COMMIT;
```

답: 700 | 700판

B가 650으로 줄여 놓은 것을 A가 700으로 덮어썼다. 150판이 팔렸으니 600판이어야 맞는데, B의 100판이 사라졌다.

한쪽만 고쳐서는 소용이 없다. 읽어서 셈하는 옛 코드가 하나라도 남아 있으면, 제대로 뺀 다른 주문의 변경까지 지워 버린다. A도 `stock = stock - 50`으로 바꾸면 차례와 상관없이 600판이 된다.
:::

::: quiz 확인
상품의 값을 고치는 코드를 이렇게 짰다. 0행이 나오면 버전을 다시 읽어 또 해 보려는 것이다. MySQL의 기본 격리 수준에서, 첫 줄로 버전을 읽은 직후에 남이 그 행을 고치고 커밋했다. 이 코드는 어떻게 되는가?

```java
con.setAutoCommit(false);
while (true) {
  int version = readVersion(con, 4);               // SELECT version FROM product WHERE id = 4
  int changed = savePrice(con, 4, 2600, version);  // UPDATE … WHERE id = 4 AND version = ?
  if (changed == 1) break;
}
con.commit();
```

1. 두 번째에 새 버전을 읽어 성공한다
2. 몇 번을 돌아도 0행이라 끝나지 않는다
3. 데드락이 나서 1213 오류로 끝난다
4. 남이 고친 값을 덮어쓰고 끝난다

답: 2

MySQL의 기본값인 REPEATABLE READ에서는 첫 읽기 때의 스냅샷을 트랜잭션이 끝날 때까지 본다. 다시 읽어도 옛 버전이 나오니 조건은 언제나 거짓이다. 트랜잭션을 닫고 새로 열어 처음부터 읽어야 새 버전이 보인다. 51장의 코드가 `BEGIN`부터 다시 하는 까닭이기도 하다.

PostgreSQL의 기본값인 READ COMMITTED라면 문장마다 새로 읽으므로 1번처럼 된다. 어느 쪽이든 남의 것을 덮어쓰지는 않는다. 버전이 맞지 않으면 한 행도 고치지 않기 때문이다.
:::

::: quiz 확인
배송 담당 여럿이 주문마다 메모를 적는 화면이 있다. 한 사람이 화면을 열어 두고 10분쯤 고치는데, 가끔 둘이 같은 주문을 열었다가 나중에 저장한 사람이 앞사람의 메모를 지워 버린다. 알맞은 방법은?

1. 화면을 열 때 `FOR UPDATE`로 잠그고 저장할 때 커밋한다
2. 두 요청의 격리 수준을 SERIALIZABLE로 올린다
3. 화면이 들고 있던 버전을 조건에 넣고, 0행이면 바뀐 메모를 보여 준다
4. 저장할 때 1205 오류가 나면 세 번까지 다시 한다

답: 3

드물게 부딪히고 사람이 오래 열어 두는 화면이라 버전으로 확인하는 것이 맞다. 0행이 나오면 그 사이에 누가 적은 것이니, 덮어쓰지 않고 보여 주어 사람이 합치게 한다.

1번은 한 사람이 10분 동안 락을 쥐어 그 주문을 고치는 다른 일까지 세운다. 2번은 듣지 않는다. 화면을 여는 요청과 저장하는 요청은 서로 다른 트랜잭션이라, 단계를 올려도 둘 사이는 이어지지 않는다. 4번의 오류는 애초에 나지 않는다. 저장은 저마다 순식간에 끝나 기다릴 일이 없다.
:::

## 다음 챕터

딸기 모종의 행을 잠그는 법은 정했다. 그런데 앞사람이 오래 쥐고 있으면 뒷사람은 언제까지 기다려야 할까? [기다리기, 건너뛰기, DB 밖의 락](/study/database/53-lock-wait-queue)에서는 기다리는 시간을 정하고, 밀린 일을 여럿이 나눠 하는 줄을 만든다.
