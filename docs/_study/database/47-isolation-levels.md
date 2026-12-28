---
title: "동시에 실행하면: 이상 현상과 격리 수준"
description: "출고 목록의 건수와 줄 수가 어긋난 까닭을 두 창에서 따라간다. 더티 읽기, 반복 불가능 읽기, 팬텀 읽기를 하나씩 만들어 보고, 격리 수준을 올릴 때마다 무엇이 사라지는지 확인한다."
date: 2026-12-24
tags: [데이터베이스, 트랜잭션, 격리 수준]
prev: /study/database/46-log-recovery
next: /study/database/48-mvcc
---

# 동시에 실행하면: 이상 현상과 격리 수준

## 면접 질문

::: details Q1. (기본) 격리 수준이란 무엇이고, 왜 단계를 나눠 두었는가?
함께 도는 트랜잭션이 서로의 변경을 얼마나 볼 수 있는지 정한 단계다. 트랜잭션을 하나씩 차례로 돌리면 어긋날 일이 없지만 모두 줄을 서서 기다려야 한다. 그래서 함께 돌리되, 끼어든 변경이 얼마나 보여도 되는지를 고르게 했다. 단계가 낮으면 이상 현상이 더 생기고, 높으면 기다리거나 다시 해야 하는 일이 는다. SQL 표준은 READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE의 넷을 정했다.
:::

::: details Q2. (기본) 더티 읽기, 반복 불가능 읽기, 팬텀 읽기는 무엇이 다른가?
더티 읽기는 남이 아직 커밋하지 않은 값을 읽는 것이다. 상대가 롤백하면 한 번도 확정된 적 없는 값을 믿은 셈이 된다. 나머지 둘은 커밋된 진짜 값을 읽지만, 한 트랜잭션에서 두 번 물었을 때 답이 달라진다. 반복 불가능 읽기는 이미 읽은 행의 값이 달라진 것이고, 팬텀 읽기는 같은 조건에 맞는 행이 새로 나타난 것이다. 앞의 것은 행 하나의 이야기이고 뒤의 것은 행의 모음에 관한 이야기다.
:::

::: details Q3. (기본) 격리 수준 네 단계는 저마다 무엇을 막는가?
한 단계 올라갈 때마다 막는 것이 하나씩 는다. READ UNCOMMITTED는 셋을 모두 허용하고, READ COMMITTED는 더티 읽기를, REPEATABLE READ는 거기에 더해 반복 불가능 읽기를 막는다. SERIALIZABLE은 팬텀 읽기까지 막고, 결과가 트랜잭션을 하나씩 차례로 돌린 것과 같다고 약속한다. 표준은 적어도 막아야 할 것을 정했을 뿐이라 제품이 더 막기도 한다.
:::

::: details Q4. (기본) MySQL과 PostgreSQL의 기본 격리 수준은 무엇이고, 다르면 앱에 무슨 일이 생기는가?
MySQL은 REPEATABLE READ, PostgreSQL은 READ COMMITTED다. 한 트랜잭션에서 건수를 세고 이어서 목록을 읽는 코드가 있다고 하자. MySQL에서는 둘이 늘 맞지만, PostgreSQL에서는 그 사이에 커밋된 행이 목록에만 나온다. 그래서 DBMS를 옮길 때는 한 트랜잭션에서 같은 것을 두 번 읽는 자리를 찾아보고, 필요한 트랜잭션만 REPEATABLE READ로 연다.
:::

::: details Q5. (심화) 표준의 표에는 REPEATABLE READ에서 팬텀 읽기가 생길 수 있다고 적혀 있다. MySQL에서 해 보니 보이지 않았다. 어느 쪽이 틀렸는가?
둘 다 맞다. 표준은 단계마다 적어도 무엇을 막아야 하는지 정했고, 제품이 그보다 더 막는 것은 자유다. MySQL과 PostgreSQL은 REPEATABLE READ에서 보통의 SELECT에 팬텀을 보여 주지 않는다. 다만 MySQL에서는 한 트랜잭션에 고치는 문장이 섞이면 새로 들어온 행이 보일 때가 있다. 까닭은 48장의 스냅샷에 있다.
:::

::: details Q6. (심화) 모든 트랜잭션을 SERIALIZABLE로 돌리면 안전하지 않은가?
어긋나는 일은 없어지지만 기다림이나 실패가 는다. MySQL의 SERIALIZABLE에서는 읽기만 해도 그 행을 잠그므로, 같은 행을 고치려는 쪽이 읽은 트랜잭션이 끝날 때까지 기다린다. PostgreSQL은 기다리게 하는 대신 어긋날 수 있는 트랜잭션을 오류로 끝내서, 앱이 처음부터 다시 해야 한다. 그래서 보통은 DBMS의 기본값을 쓰고, 꼭 필요한 트랜잭션만 올리거나 락으로 지킨다.
:::

::: info 학습 목표
- 두 창에서 문장을 번갈아 돌려 더티 읽기, 반복 불가능 읽기, 팬텀 읽기를 만들어 보이고 차이를 설명할 수 있다.
- 격리 수준 네 단계가 저마다 어떤 이상 현상을 허용하는지 말할 수 있다.
- 세션과 트랜잭션의 격리 수준을 확인하고 바꿀 수 있다.
- 같은 코드가 MySQL과 PostgreSQL에서 다른 답을 내는 자리를 찾아낼 수 있다.
:::

::: tip 시작하기 전에
트랜잭션을 열고 커밋하고 롤백하는 법은 [45장](/study/database/45-transaction-acid)에 있다.
:::

배송 담당이 출고 목록을 들고 왔다. 맨 위에는 보낼 주문이 214건이라고 적혀 있는데, 줄을 세어 보니 215줄이었다. 두 번을 다시 세어도 215줄이다. 목록을 새로 뽑아 주자 이번에는 둘 다 215로 맞았다.

개발자가 프로그램을 열어 보니 쿼리 둘이 차례로 나가고 있었다. 먼저 보낼 주문이 몇 건인지 세고, 그다음에 목록을 읽는다. 두 쿼리 모두 틀린 데가 없었다. 건수를 셀 때는 정말 214건이었고, 목록을 읽을 때는 정말 215건이었다. 봄날 아침 아홉 시에는 그 짧은 사이에도 주문이 들어온다.

회원이 여섯이던 때에는 볼 수 없던 일이다. 30만 명이 드나드는 지금은 누군가 읽고 있는 데이터를 다른 누군가가 늘 고치고 있다. 그럴 때 무엇이 어긋나는지, 일부러 하나씩 만들어 보자.

## 1. 두 사람이 같은 때에

혼자서 두 사람 노릇을 하려면 터미널 창을 둘 열면 된다. 값을 고치는 실험이니 `shop`은 그대로 두고, 7장부터 연습에 쓰던 `practice`에 두 창 모두 접속한다.

```bash
docker exec -it shop-mysql mysql -uroot -pstudy practice
```

이렇게 접속해서 끊을 때까지 이어지는 대화 하나를 **세션**(session)이라고 한다. 사람이 연 창이든 앱이 맺은 연결이든, 데이터베이스가 보기에는 저마다 하나의 세션이다. 어느 창인지 헷갈리지 않게 한쪽에는 `prompt A> `를, 다른 쪽에는 `prompt B> `를 쳐 둔다. `mysql>`이 있던 자리에 `A>`와 `B>`가 나온다. psql에서는 `\set PROMPT1 'A> '`가 같은 일을 한다.

15장에서 딸기 모종의 재고를 고쳐 놓았으니 처음 값으로 되돌리고 시작한다. 아무 창에서나 한 번만 돌리면 된다.

```sql
UPDATE product
SET stock = 40
WHERE id = 4;
```

세션 A는 출고 목록 프로그램을 맡고, 세션 B는 그 사이에 들어온 주문을 맡는다. `practice`는 회원이 여섯이던 2026년 12월의 가게라서, 넣는 주문의 날짜도 그때로 맞췄다. 아래 글에서 `A>`로 시작하는 줄은 A의 창에, `B>`로 시작하는 줄은 B의 창에 친다. 위에서 아래로 한 문장씩 번갈아 치면 되고, `--` 뒤에는 돌아온 답을 적어 두었다.

```text
A> SELECT COUNT(*) FROM orders WHERE status = 'paid';
   -- 1

B> INSERT INTO orders (id, member_id, ordered_at, status)
   VALUES (20419, 1043, '2026-12-24 09:03:00', 'paid');

A> SELECT id FROM orders WHERE status = 'paid';
   -- 20418
   -- 20419
```

이 작은 가게에 보낼 주문은 20418번 하나뿐이었으니 건수는 1이다. 그런데 이어서 읽은 목록은 두 줄이다. 배송 담당이 들고 온 종이와 똑같은 일이 벌어졌다.

![출고 목록의 건수를 세는 쿼리와 목록을 읽는 쿼리 사이에 새 주문이 끼어드는 순서](/images/study-database/47-two-queries-light.png)
![출고 목록의 건수를 세는 쿼리와 목록을 읽는 쿼리 사이에 새 주문이 끼어드는 순서](/images/study-database/47-two-queries-dark.png)

이런 그림이 앞으로 자주 나온다. 시간은 위에서 아래로 흐르고, 양쪽의 세로줄이 두 세션, 가운데가 데이터베이스다. 실선은 보낸 문장이고 점선은 돌아온 답이다. A가 보낸 1번과 5번 사이에 B의 3번이 끼어든 것이 보인다. 데이터베이스는 A의 볼일이 끝날 때까지 B를 세워 두지 않는다. 온 문장부터 처리하니 두 세션의 일은 이렇게 섞이기 마련이다.

저마다 혼자 돌 때는 맞던 일이 섞여 돌면서 틀어지는 것을 **이상 현상**(anomaly)이라고 한다. [30장](/study/database/30-functional-dependency)에서 본 삽입, 갱신, 삭제 이상과 이름이 같지만 생기는 까닭이 다르다. 그쪽은 테이블을 잘못 나눠서 생기고, 이쪽은 때가 겹쳐서 생긴다.

### 트랜잭션으로 묶으면 될까

두 쿼리를 `START TRANSACTION`과 `COMMIT`으로 묶으면 B가 끼어들지 못할 것 같다. 45장에서 본 네 약속 가운데 격리성은 함께 도는 트랜잭션이 서로를 방해하지 않게 하겠다는 약속이었다.

그런데 이 약속은 지키거나 어기거나 둘 중 하나가 아니다. 얼마나 지킬지를 고르게 되어 있고, 그 단계를 **격리 수준**(isolation level)이라고 한다. 낮은 단계에서는 남이 하는 일이 많이 보이고, 높은 단계로 갈수록 덜 보인다. 묶어서 나아질지는 어느 단계에서 묶었느냐에 달렸다.

단계는 모두 넷이다. 가장 낮은 데서 시작해 하나씩 올려 가며, 무엇이 사라지고 무엇이 남는지 보기로 한다. 다음 실험에 앞서 방금 넣은 주문은 `DELETE FROM orders WHERE id = 20419;`로 지워 둔다.

## 2. 커밋하지 않은 값을 읽다

준호가 온실에서 나온 딸기 모종 200판을 재고에 더하려다 0을 하나 더 눌렀다. 40판이던 재고가 2,040판이 되었다. [15장](/study/database/15-dml)에서 조건을 빠뜨려 혼이 난 뒤로 준호는 늘 `BEGIN`으로 열고 고친다. 이번에도 커밋하기 전에 알아차리고 `ROLLBACK`으로 물렀다. 틀린 값이 있었던 시간은 10초 남짓이고, 확정된 적은 한 번도 없다.

문제는 그 10초 사이에 햇살농협이 주문 화면을 열었다는 것이다. 화면은 재고를 읽어 2,040판이 있다고 보여 주었고, 햇살농협은 마음 놓고 300판을 담아 결제까지 마쳤다.

두 창에서 그대로 따라 해 보자. A가 햇살농협의 주문 화면이고 B가 준호다. 먼저 A를 가장 낮은 단계인 READ UNCOMMITTED로 내린다.

```text
A> SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;

B> BEGIN;
B> UPDATE product SET stock = stock + 2000 WHERE id = 4;

A> SELECT stock FROM product WHERE id = 4;
   -- 2040

B> ROLLBACK;

A> SELECT stock FROM product WHERE id = 4;
   -- 40
```

![준호가 커밋하지 않은 재고 2,040판을 주문 화면이 읽고, 준호는 롤백하는 순서](/images/study-database/47-dirty-read-light.png)
![준호가 커밋하지 않은 재고 2,040판을 주문 화면이 읽고, 준호는 롤백하는 순서](/images/study-database/47-dirty-read-dark.png)

3번에서 받은 2,040판은 4번에서 없던 일이 되었다. 하지만 A는 그 사실을 알 길이 없어, 가게에 있지도 않은 모종 300판을 팔기로 약속해 버렸다. 이렇게 남이 아직 커밋하지 않은 값을 읽는 것을 **더티 읽기**(Dirty Read)라고 한다. 정보처리기사에서는 비완료 의존성(Uncommitted Dependency)이라고도 부른다. 33장의 더티 페이지와는 이름만 비슷하다. 그쪽은 디스크에 아직 옮겨 적지 않은 페이지였고, 이쪽은 아직 확정하지 않은 값이다.

이번에는 A를 한 단계 올린다. 첫 줄의 이름만 READ COMMITTED로 바꾸고 같은 차례로 다시 돌리면, 준호가 고치는 중에 읽어도 40이고 되돌린 뒤에 읽어도 40이다. 이름 그대로 커밋된 것만 읽는 단계다. 확정되지 않은 재고를 믿고 주문을 받는 일은 이것으로 사라진다. READ UNCOMMITTED는 [대강의 수만 알면 되는 큰 집계](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)에나 어울리고, 재고와 돈을 다루는 가게에서는 쓸 자리가 없다.

## 3. 다시 읽었더니 다르다

커밋된 것만 읽는데도 어긋나는 일이 있다. 한 트랜잭션에서 같은 것을 두 번 물을 때다.

### 한 주문에 값이 둘

초록영농조합이 토마토 모종 100판을 주문했다. 앱은 트랜잭션을 열고 두 가지 일을 한다. 하나는 결제할 금액을 셈하는 일이고, 하나는 그때의 값을 `order_item`에 적는 일이다. 두 일을 맡은 함수가 저마다 상품의 값을 읽도록 짜여 있었다. 하필 그 사이에 준호가 토마토 모종의 값을 1,200원에서 1,300원으로 올렸다.

A가 주문이고 B가 준호다. A는 READ COMMITTED에 그대로 둔다.

```text
A> START TRANSACTION;
A> SELECT price FROM product WHERE id = 1;
   -- 1200

B> UPDATE product SET price = 1300 WHERE id = 1;

A> SELECT price FROM product WHERE id = 1;
   -- 1300
A> COMMIT;
```

![한 주문의 트랜잭션이 토마토 모종의 값을 두 번 읽는 사이에 준호가 값을 올리는 순서](/images/study-database/47-two-prices-light.png)
![한 주문의 트랜잭션이 토마토 모종의 값을 두 번 읽는 사이에 준호가 값을 올리는 순서](/images/study-database/47-two-prices-dark.png)

B는 `BEGIN` 없이 보냈으니 문장이 끝나는 대로 커밋되었다. 그래서 7번의 1,300원은 더티 읽기로 얻은 값이 아니라 확정된 진짜 값이다. 2번의 1,200원도 읽을 때는 맞는 값이었다. 틀린 값을 읽은 적이 없는데도 결제는 12만 원, 주문서는 13만 원이 되었다. 한 트랜잭션에서 같은 행을 다시 읽었을 때 값이 달라지는 것, 이것이 **반복 불가능 읽기**(Non-Repeatable Read)다. 되풀이해 읽으면 같은 답이 나온다고 믿을 수 없다는 말이다. 정보처리기사의 모순성(Inconsistency)은 이보다 조금 넓은 말이다. 여러 번 읽는 도중에 남이 고쳐서, 이 주문처럼 서로 다른 때의 값이 한 일에 섞이는 것을 가리킨다.

### 유령처럼 나타난 주문

이제 1절의 출고 목록으로 돌아간다. 이번에는 두 쿼리를 트랜잭션으로 묶었다. A는 여전히 READ COMMITTED다.

```text
A> START TRANSACTION;
A> SELECT COUNT(*) FROM orders WHERE status = 'paid';
   -- 1

B> INSERT INTO orders (id, member_id, ordered_at, status)
   VALUES (20419, 1043, '2026-12-24 09:03:00', 'paid');

A> SELECT id FROM orders WHERE status = 'paid';
   -- 20418
   -- 20419
A> COMMIT;
```

묶었는데도 나아진 것이 없다. READ COMMITTED는 커밋된 것이면 보여 준다. A의 트랜잭션이 열린 뒤에 커밋됐는지는 따지지 않는다. 그러니 이 단계에서 묶는 것만으로는 배송 담당의 목록을 고칠 수 없다.

앞의 값 이야기와 다른 점도 있다. A가 읽은 20418번은 조금도 바뀌지 않았고, 없던 행이 하나 나타났다. 유령(phantom)처럼 나타났다고 해서 **팬텀 읽기**(Phantom Read)라는 이름이 붙었다. 새로 넣은 행만 유령이 되는 것은 아니다. 배송 중이던 주문을 누가 `paid`로 되돌려 놓아도 A의 눈에는 없던 줄이 하나 생긴다.

둘 다 다시 읽었더니 다르다는 이야기인데 왜 이름을 나눴을까? 막는 방법이 다르기 때문이다. 이미 읽은 행이 바뀌는 것은 그 행을 남이 고치지 못하게 잠그면 막을 수 있다. 하지만 유령은 아직 있지도 않은 행이라 잠글 대상이 없다. 없는 것을 어떻게 잠그는지는 [49장](/study/database/49-locks)에서 만난다.

### 한 단계 더 올리면

두 실험이 남긴 것부터 되돌린다.

```sql
UPDATE product
SET price = 1200
WHERE id = 1;

DELETE FROM orders
WHERE id = 20419;
```

이제 A를 REPEATABLE READ로 올려 두 실험을 되풀이한다. 토마토 모종의 값이 이번에는 두 번 다 1,200원이다. 보낼 주문은 1건이고 목록도 한 줄이다. B가 그 사이에 커밋한 것은 A의 트랜잭션이 끝날 때까지 보이지 않는다. 되풀이해 읽어도 같은 답이 나온다는 이름 그대로다.

이번에도 B는 기다리지 않고 값을 고쳤다. 아무도 잠가 세우지 않았는데 A에게만 옛 값이 보인 것이다. 어떻게 그럴 수 있는지는 [48장](/study/database/48-mvcc)에서 본다.

늦게 들어온 20419번이 사라진 것은 아니다. A가 커밋하고 다시 세면 2건이 나오고, 그 주문은 다음 출고 목록에 실린다. 배송 담당에게 필요했던 것은 가장 새로운 목록이 아니었다. 건수와 줄이 같은 순간을 가리키는 목록이면 되었다.

## 4. 네 단계

지금까지 올라온 셋에 맨 위의 하나를 더하면 SQL 표준이 정한 격리 수준 넷이 된다. 표준은 단계마다 세 이상 현상 가운데 무엇이 생겨도 되는지를 적어 두었다.

| 격리 수준 | 더티 읽기 | 반복 불가능 읽기 | 팬텀 읽기 |
|---|---|---|---|
| READ UNCOMMITTED | 허용 | 허용 | 허용 |
| READ COMMITTED | 막음 | 허용 | 허용 |
| REPEATABLE READ | 막음 | 막음 | 허용 |
| SERIALIZABLE | 막음 | 막음 | 막음 |

한 줄 내려갈 때마다 막는 것이 하나씩 는다. 그런데 셋째 줄의 마지막 칸이 이상하다. 방금 REPEATABLE READ에서 유령이 사라졌는데 표에는 허용이라고 적혀 있다. 어느 쪽도 틀리지 않았다. 표준은 단계마다 [적어도 막아야 할 것](https://www.postgresql.org/docs/18/transaction-iso.html)을 정했을 뿐이라, 제품이 그보다 더 막아도 된다. MySQL은 그렇게 한다. 한 트랜잭션에 고치는 문장이 섞이면 MySQL에서도 유령이 보이는 드문 경우가 있는데, 그것은 [48장](/study/database/48-mvcc)이 맡는다.

맨 아래의 SERIALIZABLE은 셋을 모두 막는 데서 그치지 않는다. 트랜잭션을 함께 돌렸더라도 결과는 하나씩 차례로 돌린 것과 같아야 한다고 약속한다. 차례로 돌렸다면 나올 수 없는 일은 이름이 있든 없든 막겠다는 뜻이다. 이 약속을 어떻게 지키는지는 [51장](/study/database/51-serializable)에서 따로 본다.

네 이름을 외우는 것보다, 남이 고친 값이 언제부터 보이는지로 기억하는 편이 쉽다. B가 토마토 모종의 값을 고치고 잠시 뒤에 커밋하는 동안 A가 계속 값을 물었다고 하자.

![B가 값을 고치고 커밋하는 동안 A에게 1,300원이 보이기 시작하는 때를 세 격리 수준으로 견준 띠](/images/study-database/47-when-visible-light.png)
![B가 값을 고치고 커밋하는 동안 A에게 1,300원이 보이기 시작하는 때를 세 격리 수준으로 견준 띠](/images/study-database/47-when-visible-dark.png)

READ UNCOMMITTED에서는 B가 고치자마자 새 값이 보인다. READ COMMITTED에서는 B가 커밋해야 보이고, REPEATABLE READ에서는 A 자신의 트랜잭션이 끝나야 보인다. SERIALIZABLE은 이 그림에 넣을 수 없었다. MySQL에서는 A가 읽은 값을 B가 고치려 하면 A가 끝날 때까지 기다려야 해서, 띠가 이렇게 나뉘지 않는다.

### 단계를 확인하고 바꾸기

지금 세션이 어느 단계인지는 이렇게 묻는다.

```sql
SELECT @@transaction_isolation;
```

갓 연 창이라면 답은 `REPEATABLE-READ`다. 실험에서 쓴 `SET SESSION`은 이 세션에서 [다음에 여는 트랜잭션부터](https://dev.mysql.com/doc/refman/8.4/en/set-transaction.html) 단계를 바꾼다. 이미 열어 둔 트랜잭션은 그대로다. `SESSION`을 빼고 `SET TRANSACTION ISOLATION LEVEL …`이라고 쓰면 바로 다음 트랜잭션 하나에만 듣고, 그 뒤로는 원래 단계로 돌아온다.

PostgreSQL에서는 트랜잭션을 열면서 함께 적는다. 확인은 `SHOW transaction_isolation;`으로 한다.

```sql
BEGIN ISOLATION LEVEL REPEATABLE READ;
```

앱에서는 이 문장을 직접 보내지 않고 트랜잭션을 여는 자리에 적는다. Spring이라면 이런 꼴이다.

```java
@Transactional(isolation = Isolation.REPEATABLE_READ)
public PickingList makePickingList() {
  // 건수를 세고 목록을 읽는다
}
```

### 모두 맨 위로 올리면

이쯤이면 아예 모든 트랜잭션을 SERIALIZABLE로 돌리고 싶어진다. MySQL에서 A를 SERIALIZABLE로 올리고 토마토 모종의 값을 읽게 한 다음, B가 값을 고치게 해 보았다. B의 창에서 답이 오지 않았다. A는 읽기만 했을 뿐인데 B의 `UPDATE`는 A가 커밋하고 나서야 끝났다. A가 1초를 붙들면 B도 1초를 기다린다. 어긋남이 사라진 자리에 기다림이 들어온 것이다. 주문이 몰리는 봄날 아침에 모든 세션이 이렇게 서로를 기다리면 가게가 멈춘다.

PostgreSQL의 SERIALIZABLE은 아무도 기다리게 하지 않는다. 대신 차례로 돌렸을 때와 어긋날 수 있는 트랜잭션을 찾아내 [오류로 끝낸다](https://www.postgresql.org/docs/18/transaction-iso.html). 그러면 앱이 그 일을 처음부터 다시 해야 한다. 기다림이든 다시 하기든 높은 단계에는 이렇게 치르는 것이 있다.

그래서 대개는 쓰는 DBMS의 기본값을 그대로 두고, 꼭 필요한 트랜잭션만 따로 챙긴다. 어떤 트랜잭션이 거기에 드는지는 51장과 [52장](/study/database/52-stock-concurrency)에서 가려 본다.

따라 해 볼 실험은 여기까지다. 열어 둔 트랜잭션을 커밋하고, 3절에서 되돌릴 때 쓴 두 문장을 한 번 더 돌려 둔다. 48장은 토마토 모종이 1,200원이고 주문이 열세 건인 `practice`에서 시작한다.

## 5. DBMS마다 다르다

출고 목록 프로그램은 두 쿼리를 트랜잭션으로 묶는 것으로 고쳤다. MySQL은 따로 말하지 않으면 REPEATABLE READ로 열기 때문에 그것으로 충분했다.

그런데 똑같이 고친 프로그램을 PostgreSQL에 붙이면 건수와 줄이 다시 어긋난다. PostgreSQL은 따로 말하지 않으면 READ COMMITTED로 연다. 코드는 한 글자도 다르지 않은데, 한쪽에서는 3절에서 REPEATABLE READ로 돌린 실험이 되고, 다른 쪽에서는 READ COMMITTED로 돌린 실험이 되는 셈이다. 세 이상 현상을 두 DBMS에서 단계마다 만들어 보니 이렇게 갈렸다.

| 격리 수준 | MySQL에서 보인 것 | PostgreSQL에서 보인 것 |
|---|---|---|
| READ UNCOMMITTED | 셋 모두 | 반복 불가능, 팬텀 |
| READ COMMITTED | 반복 불가능, 팬텀 | 반복 불가능, 팬텀 |
| REPEATABLE READ | 없음 | 없음 |
| SERIALIZABLE | 없음 | 없음 |

첫 줄부터 다르다. PostgreSQL에는 더티 읽기가 없다. READ UNCOMMITTED라고 적어도 [READ COMMITTED처럼 움직인다](https://www.postgresql.org/docs/18/transaction-iso.html). Oracle도 커밋하지 않은 값은 [절대로 보여 주지 않는다](https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html). Oracle에서 고를 수 있는 것은 READ COMMITTED와 SERIALIZABLE, 그리고 고치는 문장을 받지 않는 읽기 전용뿐이다.

기본값도 표준을 따르지 않는다. 표준은 [SERIALIZABLE을 기본으로](https://www.postgresql.org/docs/18/sql-set-transaction.html) 정해 두었지만, PostgreSQL과 Oracle은 READ COMMITTED에서, MySQL은 REPEATABLE READ에서 시작한다. 앞 절에서 본 기다림을 생각하면 까닭을 짐작할 만하다.

그러니 낯선 데이터베이스를 만나면 기본 격리 수준부터 확인한다. 다른 DBMS로 옮길 때는 한 트랜잭션에서 같은 것을 두 번 읽는 자리를 찾아본다. 출고 목록이 바로 그런 자리다. PostgreSQL에서 이 프로그램을 바로잡으려면 이 트랜잭션 하나만 REPEATABLE READ로 열면 된다. 가게의 모든 트랜잭션을 올릴 까닭은 없다.

이름이 같다고 속까지 같지도 않다. 두 DBMS의 REPEATABLE READ는 읽기만 할 때는 똑같아 보인다. 하지만 남이 먼저 고치고 커밋한 행을 이어서 고치려 하면 MySQL은 그대로 고치고 PostgreSQL은 오류를 낸다. 재고를 읽어서 빼는 코드에서 이 차이가 크게 드러나고, 그 이야기는 52장이 맡는다.

::: tip 핵심 정리
- 여러 세션의 문장은 섞여서 처리된다. 혼자 돌 때는 맞던 일이 섞여 돌면서 틀어지는 것이 이상 현상이다.
- 더티 읽기는 남이 커밋하지 않은 값을 읽는 것, 반복 불가능 읽기는 읽은 행의 값이 달라지는 것, 팬텀 읽기는 조건에 맞는 행이 새로 나타나는 것이다.
- 격리 수준은 남의 변경이 언제부터 보이는지를 정한다. 단계를 올리면 고친 직후에서 커밋한 뒤로, 다시 내 트랜잭션이 끝난 뒤로 늦어진다.
- 표준의 표는 적어도 막아야 할 것을 정했다. MySQL과 PostgreSQL의 REPEATABLE READ는 보통의 SELECT에서 팬텀까지 보이지 않는다.
- 기본값은 MySQL이 REPEATABLE READ, PostgreSQL이 READ COMMITTED다. 트랜잭션으로 묶은 두 쿼리의 답이 맞을지는 여기에 달렸다.
- 가장 높은 SERIALIZABLE은 기다림이나 실패를 늘린다. 기본값을 쓰고 필요한 트랜잭션만 따로 챙긴다.
:::

## 문제로 확인하기

::: quiz 확인
고추 모종(2번)의 재고는 330이다. 세션 A는 READ COMMITTED이고, 두 세션이 다음 차례로 문장을 보냈다. A의 마지막 `SELECT`는 얼마를 돌려주는가?

```text
A> START TRANSACTION;
A> SELECT stock FROM product WHERE id = 2;

B> START TRANSACTION;
B> UPDATE product SET stock = stock - 50 WHERE id = 2;
B> COMMIT;
B> START TRANSACTION;
B> UPDATE product SET stock = stock - 30 WHERE id = 2;

A> SELECT stock FROM product WHERE id = 2;
```

답: 280 | 280판

READ COMMITTED는 커밋된 것만, 그 대신 언제 커밋됐든 보여 준다. 50판을 뺀 것은 커밋됐으니 보이고, 30판을 더 뺀 것은 아직 커밋 전이라 보이지 않는다.

A가 READ UNCOMMITTED였다면 250, REPEATABLE READ였다면 처음 읽은 330이 그대로 나온다.
:::

::: quiz 확인
PostgreSQL에서 도는 프로그램이 `BEGIN`과 `COMMIT` 사이에서 보낼 주문의 건수를 세고, 이어서 그 목록을 읽는다. 설정은 모두 기본값이다. 주문이 몰리면 건수와 줄 수가 어긋난다. 무엇을 바꾸면 늘 맞는가?

1. 이 트랜잭션을 `BEGIN ISOLATION LEVEL REPEATABLE READ`로 연다
2. 목록을 먼저 읽고 건수를 나중에 센다
3. 이 트랜잭션을 `BEGIN ISOLATION LEVEL READ UNCOMMITTED`로 연다
4. 두 쿼리를 저마다 다른 트랜잭션으로 나눈다

답: 1

PostgreSQL의 기본값은 READ COMMITTED라서, 묶어 두어도 두 쿼리 사이에 커밋된 주문이 뒤의 쿼리에 나온다. REPEATABLE READ로 열면 두 쿼리가 같은 순간의 주문을 읽는다.

차례를 바꾸면 이번에는 건수가 더 크게 나온다. PostgreSQL의 READ UNCOMMITTED는 READ COMMITTED와 똑같이 움직이니 달라지는 것이 없다. 트랜잭션을 나누는 것은 처음의 출고 목록으로 돌아가는 일이다.
:::

::: quiz 확인
세션 A가 READ COMMITTED에서 트랜잭션을 열고 값이 1,500원이 넘는 모종을 두 번 조회했다. 처음에는 딸기 모종 하나였는데 두 번째에는 토마토 모종도 함께 나왔다. 그 사이에 세션 B가 한 일은 토마토 모종의 값을 1,200원에서 1,600원으로 올리고 커밋한 것뿐이다. A가 겪은 것은 무엇인가?

1. 더티 읽기
2. 반복 불가능 읽기
3. 팬텀 읽기
4. 이상 현상이 아니다. A가 처음에 읽은 행은 하나도 바뀌지 않았다

답: 3

같은 조건으로 다시 물었더니 없던 행이 나타났으니 팬텀 읽기다. 새로 넣은 행이 아니라 남이 고쳐서 조건에 들어온 행이어도 A에게는 똑같이 유령이다.

반복 불가능 읽기는 이미 읽은 행의 값이 달라져야 하는데, A의 첫 결과에는 토마토 모종이 없었다. B가 커밋했으므로 더티 읽기도 아니다. 4번처럼 읽은 행이 그대로여도 결과가 몇 행인지는 달라졌다. 건수와 목록을 따로 읽는 프로그램이라면 바로 이것 때문에 어긋난다.
:::

## 다음 챕터

REPEATABLE READ의 A는 준호가 값을 이미 1,300원으로 고친 뒤에도 1,200원을 읽었고, 준호는 조금도 기다리지 않았다. 고쳐서 없어진 1,200원은 어디에 남아 있었을까? [읽는 사람과 쓰는 사람이 서로 막지 않게: MVCC](/study/database/48-mvcc)에서 그 자리를 찾아본다.
