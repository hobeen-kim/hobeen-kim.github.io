---
title: "락"
description: "재고를 고치다 자리를 비운 직원 때문에 토마토 모종의 주문이 멈춘 까닭을 따라간다. 락의 두 종류와 쥐고 있는 시간, 잠기는 범위를 배우고, 누가 막고 있는지 찾아 푸는 법을 익힌다."
date: 2026-12-24
tags: [데이터베이스, 락, 2단계 로킹, 갭 락]
prev: /study/database/48-mvcc
next: /study/database/50-deadlock
---

# 락

## 면접 질문

::: details Q1. (기본) 공유 락과 배타 락은 무엇이 다른가?
함께 걸 수 있느냐가 다르다. 공유 락은 여러 트랜잭션이 같은 행에 함께 걸고, 배타 락은 한 트랜잭션만 건다.

둘이 만나면 공유 락끼리만 바로 걸리고, 한쪽이라도 배타 락이면 나중에 온 쪽이 기다린다. MySQL에서는 `UPDATE`, `DELETE`, `SELECT … FOR UPDATE`가 배타 락을, `SELECT … FOR SHARE`와 외래 키 검사가 공유 락을 건다. 평범한 `SELECT`는 스냅샷을 읽으므로 행에 락을 걸지도 않고 기다리지도 않는다.
:::

::: details Q2. (기본) 2단계 로킹이란 무엇인가? 실제 DBMS는 왜 커밋할 때까지 락을 쥐는가?
락을 하나라도 풀었으면 새 락을 잡지 않는다는 규칙이다. 그래서 트랜잭션이 락을 잡기만 하는 확장 단계와 풀기만 하는 축소 단계로 나뉜다.

모든 트랜잭션이 지키면 섞여 돌아도 하나씩 차례로 돈 것과 결과가 같다. 다만 커밋하기 전에 락을 풀면, 그 값을 읽은 남까지 함께 되돌려야 하는 연쇄 복귀가 생길 수 있다. 그래서 MySQL과 PostgreSQL은 커밋하거나 롤백할 때까지 쥐고 있는 엄격한 2단계 로킹을 쓴다. 이 규칙이 데드락까지 막아 주지는 않는다.
:::

::: details Q3. (심화) 조건에 쓴 컬럼에 인덱스가 없는 UPDATE는 왜 위험한가?
고칠 행만이 아니라 훑은 행을 모두 잠그기 때문이다. 두 행을 고치면서 테이블 전체를 세울 수 있다.

InnoDB는 고치려고 읽는 행을 읽는 대로 잠그고, REPEATABLE READ에서는 조건에 맞지 않아도 커밋할 때까지 풀지 않는다. 인덱스가 없으면 맞는 행이 어디 있는지 몰라 처음부터 끝까지 읽으니, 모든 행과 그 사이의 틈이 잠긴다. 그동안 다른 트랜잭션은 어떤 행도 고치지 못하고 새 행도 넣지 못한다. 조건에 맞는 인덱스를 만들거나, 기본 키를 먼저 찾아 그것으로 고친다.
:::

::: details Q4. (심화) 갭 락과 넥스트 키 락은 무엇이고 왜 필요한가?
갭 락은 인덱스의 항목과 항목 사이를 잠가 새 행이 들어오지 못하게 한다. 넥스트 키 락은 항목 하나를 잠그는 레코드 락에 그 바로 앞의 갭 락을 더한 것이다.

이미 있는 행만 잠가서는 없던 행이 끼어드는 팬텀을 막을 수 없다. 그래서 InnoDB는 REPEATABLE READ에서 잠금 읽기와 UPDATE, DELETE가 훑은 범위에 넥스트 키 락을 건다. 기본 키나 UNIQUE로 한 행을 짚으면 레코드 락만 건다. 대가로, 상관없는 INSERT도 같은 틈에 들어가야 하면 함께 기다린다. READ COMMITTED와 PostgreSQL에서는 이런 조회에 갭 락을 걸지 않는다.
:::

::: details Q5. (심화) 컬럼 하나를 더하는 ALTER TABLE을 돌렸더니 조회까지 모두 멈췄다. 무슨 일이 일어났고 어떻게 막는가?
메타데이터 락을 기다리는 줄이 생긴 것이다. 오래 걸리는 조회가 테이블의 정의에 락을 쥐고 있어서 ALTER가 기다리고, 그 뒤에 온 조회는 ALTER 뒤에 줄을 섰다.

SELECT도 테이블의 정의에 함께 쓰는 락을 걸고 트랜잭션이 끝날 때까지 쥔다. ALTER는 그 락을 혼자 걸어야 하고, 기다리는 동안 뒤에 온 요청보다 먼저 차례를 받는다. 그래서 0.1초짜리 ALTER라도 앞의 조회가 끝날 때까지 모두 멈춘다. ALTER를 보내는 세션에서 `lock_wait_timeout`을 몇 초로 줄여 두면 제때 물러나고 조회가 풀린다. PostgreSQL에서는 `lock_timeout`이 같은 일을 한다.
:::

::: info 학습 목표
- 두 트랜잭션이 같은 행을 찾을 때 누가 기다리고 누가 지나가는지 락의 종류로 가려낼 수 있다.
- 락을 커밋할 때까지 쥐고 있는 까닭을 2단계 로킹으로 설명할 수 있다.
- 고치는 문장이 어느 행과 어느 틈을 잠글지 인덱스를 보고 예상할 수 있다.
- 남을 막고 있는 세션을 찾아 끊고, 테이블을 고치는 문장이 조회를 세우지 않게 할 수 있다.
:::

::: tip 시작하기 전에
두 창으로 실험하는 법은 [47장](/study/database/47-isolation-levels)에, 락 없이 읽는 스냅샷은 [48장](/study/database/48-mvcc)에 있다.
:::

점심때 토마토 모종만 주문이 되지 않는다는 전화가 걸려 왔다. 상품 화면은 잘 열리고 고추 모종도 잘 팔린다. 토마토 모종을 담은 주문만 한참을 돌다가 실패한다. 개발자가 앱의 기록에서 찾아낸 오류는 이것이었다.

```text
ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction
```

락을 기다리다 시간이 다 됐다는 말이다. 그 시각 준호는 창고에 있었다. 토마토 모종을 세어 재고를 460판으로 고쳐 놓고, 한 번 더 세어 본 다음 커밋할 생각으로 트랜잭션을 열어 둔 채 나간 것이다. 연 채로 자리를 비우지 말자고 [15장](/study/database/15-dml)에서 정해 두었지만 바쁜 날에는 잊기 쉽다.

준호가 고친 것은 한 행이고, 고치는 일은 오전에 이미 끝났다. 그런데 왜 손님의 주문이 점심때까지 기다려야 했을까?

## 1. 나눠 쓰는 락과 혼자 쓰는 락

그날의 일을 되풀이해 보자. 47장처럼 창 둘을 열어 `practice`에 접속한다. A는 준호, B는 토마토 모종을 사려는 초록영농조합이다. 두 창 모두 `BEGIN`으로 열어 두면 실험이 끝날 때마다 `ROLLBACK;`을 쳐서 없던 일로 돌릴 수 있다.

```text
A> BEGIN;
A> UPDATE product SET stock = 460 WHERE id = 1;

B> BEGIN;
B> SELECT stock FROM product WHERE id = 1;
   -- 480
B> UPDATE product SET stock = stock - 50 WHERE id = 1;
   -- 답이 오지 않는다
```

B가 재고를 읽을 때는 답이 바로 왔다. 그런데 50판을 빼는 문장에서는 커서만 깜빡인다. 그대로 두면 50초 뒤에 앞의 오류가 나오고, 그 전에 `Ctrl+C`로 끊을 수도 있다.

![준호가 고친 행을 읽는 조회는 바로 답을 받고, 같은 행을 고치려는 주문은 50초를 기다리다 오류를 받는 순서](/images/study-database/49-lunch-wait-light.png)
![준호가 고친 행을 읽는 조회는 바로 답을 받고, 같은 행을 고치려는 주문은 50초를 기다리다 오류를 받는 순서](/images/study-database/49-lunch-wait-dark.png)

준호의 문장을 받은 데이터베이스는 토마토 모종의 행에 쓰는 중이라는 표시를 걸었다. 이 표시가 **락**(lock)이다. 다른 트랜잭션이 그 행을 고치려 하면 락이 풀릴 때까지 세워 둔다. 5번의 주문이 그래서 멈췄다. 고추 모종을 사는 손님은 다른 행을 고치니 아무 일도 없다. 3번처럼 읽기만 하는 조회도 지나간다. 48장에서 본 대로 커밋된 옛 값을 읽으면 되므로 락을 볼 일이 없다. 상품 화면이 멀쩡했던 까닭이다.

준호가 건 락은 **배타 락**(Exclusive Lock)이다. 걸려 있는 동안 다른 트랜잭션은 그 행에 어떤 락도 걸지 못한다. 줄여서 X 락이라고도 한다. `UPDATE`와 `DELETE`는 고치는 행에 이 락을 건다. 재고를 빼는 주문도 같은 행에 배타 락을 걸어야 하니, 앞사람이 풀기를 기다린 것이다.

### 여럿이 함께 거는 락

앱의 기록에는 이상한 점이 하나 더 있었다. 주문은 재고를 빼기도 전에, 담은 상품을 `order_item`에 적는 데서 멈춰 있었다. A는 그대로 두고 B를 롤백한 다음 주문을 차례대로 넣어 보면 정말 그렇다.

```text
B> BEGIN;
B> INSERT INTO orders (id, member_id, ordered_at, status)
   VALUES (20419, 1043, '2026-12-24 12:10:00', 'paid');
B> INSERT INTO order_item (order_id, product_id, qty, price)
   VALUES (20419, 1, 50, 1200);
   -- 답이 오지 않는다
```

`product`를 고치지도 않는 문장이 왜 `product`의 락을 기다릴까? [10장](/study/database/10-constraints)의 외래 키 때문이다. MySQL은 1번 상품이 정말 있는지 확인하고, 이 주문이 끝나기 전에 그 상품이 사라지지 않도록 [확인한 행에도 락을 건다](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html). 첫 문장이 `orders`에 주문을 적을 때는 1043번 회원의 행에도 똑같이 걸었다. 그런데 이 락까지 혼자 쓰는 것이라면 토마토 모종을 담는 주문은 한 번에 하나만 받을 수 있다. 있는지 보기만 하는 일은 여럿이 함께 해도 탈이 없는데 말이다.

그래서 락이 한 종류 더 있다. **공유 락**(Shared Lock), 줄여서 S 락은 여러 트랜잭션이 같은 행에 함께 걸 수 있다. 두 손님이 저마다 토마토 모종을 담으면 그 행에는 공유 락 둘이 나란히 걸린다. 이때 준호가 재고를 고치려 하면 이번에는 준호가 두 주문이 끝나기를 기다린다. 이미 걸린 락과 새로 걸려는 락이 만났을 때의 규칙은 네 칸으로 끝난다. 이런 표를 락 호환표라고 한다.

| 새로 걸려는 락 | 공유 락이 걸린 행 | 배타 락이 걸린 행 |
|---|---|---|
| 공유 락 | 바로 건다 | 기다린다 |
| 배타 락 | 기다린다 | 기다린다 |

바로 걸리는 칸은 하나뿐이다. 지켜보기만 하는 쪽끼리는 함께 있을 수 있고, 한쪽이라도 고치려 하면 나중에 온 쪽이 기다린다.

PostgreSQL에서는 위의 `INSERT`가 멈추지 않는다. 외래 키를 확인할 때 행을 지우거나 번호를 바꾸는 일만 막는 [더 약한 락](https://www.postgresql.org/docs/18/explicit-locking.html#LOCKING-ROWS)을 걸어서, 재고를 고치는 락과는 함께 걸린다.

### 읽으면서 잠그기

48장에서 본 잠금 읽기도 이 두 락을 쓴다. `FOR SHARE`는 읽은 행에 공유 락을, `FOR UPDATE`는 배타 락을 건다. 47장에서 A를 SERIALIZABLE로 올리자 A가 읽기만 했는데도 B의 `UPDATE`가 멈춘 일이 있었다. A의 공유 락이 B의 배타 락을 세운 것이니, 위 표의 왼쪽 아래 칸이다.

[26장](/study/database/26-stored-programs)에서 미뤄 둔 세금계산서 번호가 `FOR UPDATE`를 쓰는 자리다. `serial_no`라는 테이블에 서류마다 마지막 번호를 한 행씩 적어 둔다고 하자. 그 행을 잠그며 읽고, 번호를 하나 올리고, 그 번호로 세금계산서까지 적은 다음 커밋한다.

```sql
BEGIN;

SELECT last_no
FROM serial_no
WHERE name = 'tax_invoice'
FOR UPDATE;

UPDATE serial_no
SET last_no = last_no + 1
WHERE name = 'tax_invoice';

-- 이 번호로 세금계산서를 적는다. 같은 트랜잭션이라야 함께 되돌아간다

COMMIT;
```

두 사람이 같은 때에 발행하면 나중 사람은 `SELECT`에서 멈췄다가, 앞사람이 커밋한 뒤에 하나 오른 번호를 읽는다. 앞사람이 롤백하면 번호도 제자리로 돌아가 있으니 빠진 번호가 생기지 않는다. 만약 앞사람이 번호를 올리자마자 락을 풀었다면 이 약속은 깨졌을 것이다. 이미 다음 번호를 받아 간 사람이 있을 테니 말이다.

## 2. 언제까지 쥐고 있나

준호의 `UPDATE`도 눈 깜짝할 사이에 끝났다. 그때 락을 풀었다면 주문이 멈출 일도 없었을 것이다. 그런데도 커밋할 때까지 쥐고 있는 까닭은, 일찍 풀었을 때 벌어지는 일을 따라가 보면 드러난다.

[45장](/study/database/45-transaction-acid)의 적립금 이야기를 다시 꺼내 보자. 민지네 농장의 50,000원에서 5,000원을 빼 초록영농조합의 20,000원에 더하는 중이다. 민지네 농장의 행을 고치자마자 그 락을 풀었다고 하자. 초록영농조합의 행은 아직 고치지 않았다. 바로 그 틈에 장부를 적는 트랜잭션이 와서, 두 행을 잠그며 읽어 합계를 낸다. 45,000원에 20,000원을 더하니 65,000원이다. 옮기는 중이던 5,000원이 장부에서 사라졌다.

고칠 때마다 락을 걸었는데도 틀어진 것은, 락 하나를 푼 뒤에 다른 락을 잡았기 때문이다. 그래서 규칙을 하나 둔다. 하나라도 풀었으면 새 락을 잡지 않는다. 그러면 트랜잭션은 락을 잡기만 하는 **확장 단계**(Growing Phase)와 풀기만 하는 **축소 단계**(Shrinking Phase)로 나뉜다. 이 규칙이 **2단계 로킹**(Two-Phase Locking)이다. 적립금을 옮기는 쪽은 이제 초록영농조합의 행을 잠그기 전에는 민지네 농장의 행을 놓을 수 없다. 장부를 적는 쪽은 두 행이 모두 고쳐진 다음에야 들어와 70,000원을 본다.

모든 트랜잭션이 이 규칙을 지키면, 섞여 돌아도 하나씩 차례로 돈 것과 같은 결과가 나온다. 이 성질은 [51장](/study/database/51-serializable)에서 자세히 본다. 다만 두 트랜잭션이 서로의 락을 기다리다 함께 멈추는 일까지 막아 주지는 않는다. 그 이야기는 [50장](/study/database/50-deadlock)이 맡는다.

### 커밋하기 전에 풀면

이 규칙만으로는 준호의 점심이 아직 설명되지 않는다. 한 행만 고치는 준호는 더 잡을 락이 없으니, 고치자마자 놓아도 규칙을 어기지 않는다. 정말 그렇게 했다고 해 보자.

초록영농조합의 주문이 460에서 50판을 빼 410이라고 적는다. 그때 창고에서 돌아온 준호가 상자 하나를 빠뜨리고 센 것을 알고 롤백한다. 재고를 480으로 되돌리면 방금 팔린 50판이 없던 일이 된다. 410으로 두면 준호가 취소한 460이 그 안에 그대로 남는다. 어느 쪽도 맞지 않으니 초록영농조합의 주문까지 함께 되돌려야 한다. 그 410을 읽고 움직인 트랜잭션이 또 있으면 그것도 되돌려야 한다. 되돌리기가 이렇게 번지는 것을 연쇄 복귀(Cascading Rollback)라고 한다.

그래서 실제 DBMS는 배타 락을 커밋하거나 롤백할 때까지 쥐고 있다. 이것이 **엄격한 2단계 로킹**(Strict Two-Phase Locking)이다. 적립금을 옮기는 트랜잭션이 쥔 락의 수를 시간에 따라 그려 보면 둘의 차이가 보인다.

![2단계 로킹은 락을 하나씩 놓고, 엄격한 2단계 로킹은 커밋할 때까지 둘 다 쥐고 있는 모습](/images/study-database/49-two-phase-light.png)
![2단계 로킹은 락을 하나씩 놓고, 엄격한 2단계 로킹은 커밋할 때까지 둘 다 쥐고 있는 모습](/images/study-database/49-two-phase-dark.png)

왼쪽은 필요한 락을 다 잡은 뒤로 하나씩 놓고, 오른쪽은 놓는 때를 모두 커밋으로 미뤘다. MySQL과 PostgreSQL은 오른쪽처럼 한다. 그러니 락을 쥐는 시간은 문장이 아니라 트랜잭션의 길이가 정한다. 준호의 문장은 순식간에 끝났지만 락은 점심시간 내내 걸려 있었다. 사람이 세어 보고 판단하는 시간은 `BEGIN` 앞에 두고, 열었으면 곧바로 닫는다.

## 3. 무엇을 잠그나

며칠 뒤에는 토마토 모종만이 아니라 모든 상품의 주문이 한꺼번에 멈췄다. 이번에도 준호였다. 비료 값을 500원씩 올려 놓고 커밋을 미룬 참이었다. A가 준호, B가 토마토 모종을 사는 손님이다.

```text
A> BEGIN;
A> UPDATE product SET price = price + 500 WHERE kind = '비료';
   -- 2 rows affected

B> BEGIN;
B> UPDATE product SET stock = stock - 50 WHERE id = 1;
   -- 답이 오지 않는다
```

A가 고친 것은 퇴비와 요소 비료 두 행이다. 토마토 모종은 비료가 아닌데도 잠겨 있었다.

까닭은 `kind`에 인덱스가 없다는 데 있다. 어느 행이 비료인지 알 길이 없으니 MySQL은 상품 열 가지를 처음부터 끝까지 읽으며 확인한다. InnoDB는 고치려고 읽는 행을 읽는 대로 잠그고, 알고 보니 비료가 아니어도 [그대로 쥐고 있다](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html). 두 행을 고치려고 열 행을 잠근 것이다. 15장에서 옛 기록을 지우는 동안 오늘의 기록까지 기다린 것도 이 때문이었다.

두 창을 롤백하고, 인덱스를 만든 다음 똑같이 해 본다.

```sql
CREATE INDEX idx_kind ON product (kind);
```

이번에는 비료 값을 올려 둔 채로도 B의 답이 바로 온다. 비료가 모여 있는 자리만 읽으니 잠근 상품도 둘뿐이다.

![인덱스가 없으면 상품 열 행이 모두 잠기고, idx_kind가 있으면 비료 두 행만 잠기는 모습](/images/study-database/49-scan-lock-light.png)
![인덱스가 없으면 상품 열 행이 모두 잠기고, idx_kind가 있으면 비료 두 행만 잠기는 모습](/images/study-database/49-scan-lock-dark.png)

[34장](/study/database/34-btree-index)에서 인덱스는 읽는 양을 줄여 주었다. 고치는 문장에서는 잠그는 범위까지 줄여 준다. 그러니 여럿이 함께 쓰는 테이블에 `UPDATE`나 `DELETE`를 보내기 전에는 `EXPLAIN`을 붙여 `type`이 `index`나 `ALL`이 아닌지 본다. 끝까지 읽는다는 뜻이던 두 값이, 고치는 문장에서는 끝까지 잠근다는 뜻도 된다. 실험이 끝났으면 두 창을 먼저 롤백하고 `DROP INDEX idx_kind ON product;`로 지워 둔다. 롤백하지 않은 A의 창에서 지우면, [7장](/study/database/07-ddl)에서 본 암묵적 커밋 때문에 비료 값이 정말로 오른다.

PostgreSQL은 열 행을 다 읽어도 고친 둘만 잠근다. MySQL도 격리 수준이 READ COMMITTED면 조건에 맞지 않는 행의 락을 [바로 푼다](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html#isolevel_read-committed).

### 행 하나와 테이블 통째

락을 거는 단위의 크기를 정보처리기사에서는 로킹 단위(Locking Granularity)라고 부른다. 데이터베이스, 테이블, 페이지, 행이 모두 단위가 될 수 있다. 단위가 크면 락의 수가 적어 관리하기 쉽지만, 함께 일할 수 있는 트랜잭션이 준다. 작으면 함께 일하기는 좋아지고 관리할 락이 는다. InnoDB와 PostgreSQL은 행을 단위로 삼는다. 행을 아무리 많이 잠가도 [테이블 락으로 바꾸지 않는다](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-model.html).

테이블을 통째로 잠그는 일도 있기는 하다. `LOCK TABLES product WRITE;`를 보내면 다른 세션은 `product`를 읽지도 못한다. 그런데 누가 이미 행 하나를 잠그고 있다면 이 문장은 기다려야 한다. 그것을 알려고 행을 하나하나 들춰 볼 수는 없으니, InnoDB는 행을 잠그기 전에 테이블에 "안에서 행을 잠그고 있다"는 표시를 먼저 건다. 이 표시가 **의도 락**(Intention Lock)이다. 의도 락끼리는 서로 막지 않고 [테이블을 통째로 잠그려는 쪽만 세운다](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html#innodb-intention-locks).

## 4. 틈까지 잠그기

47장에서 남겨 둔 물음이 있다. 유령처럼 나타나는 행은 아직 있지도 않은데 어떻게 막을까? 가게에서는 첫 주문 쿠폰이 이 물음을 던졌다.

[17장](/study/database/17-join)에서 들꽃마을에 보낸 쿠폰은 첫 주문에만 쓸 수 있다. 그래서 앱은 그 회원의 주문이 있는지 먼저 보고, 하나도 없으면 쿠폰을 써서 주문을 넣는다. 그런데 들꽃마을의 두 사람이 저마다 휴대폰으로 같은 때에 주문하면, 둘 다 주문이 없다는 답을 듣고 쿠폰을 두 번 쓴다. 없다는 것을 확인한 때부터 내 주문을 넣을 때까지, 그 회원의 새 주문이 끼어들지 못하게 해야 한다.

없는 행에는 락을 걸 수 없으니 InnoDB는 그 행이 들어올 자리를 잠근다. A에서 앱의 조회에 `FOR UPDATE`를 붙여 돌리고, B에서 들꽃마을(1045번)의 새 주문을 넣어 본다.

```text
A> BEGIN;
A> SELECT id FROM orders WHERE member_id = 1045 FOR UPDATE;
   -- 0행

B> BEGIN;
B> INSERT INTO orders (id, member_id, ordered_at, status)
   VALUES (20419, 1045, '2026-12-24 13:00:00', 'paid');
   -- 답이 오지 않는다
```

바라던 대로 새 주문이 A를 기다린다. 그런데 B를 `Ctrl+C`로 끊고 회원만 햇살농협(1044번)으로 바꿔 보내도 답이 오지 않는다. 쿠폰과 아무 상관이 없는 햇살농협의 주문까지 왜 멈췄을까?

`member_id` 인덱스에 항목이 선 차례를 보면 풀린다. 세컨더리 인덱스의 항목에는 기본 키가 함께 적혀 있어서([35장](/study/database/35-clustered-pk)), 회원 번호로 서고 회원이 같으면 주문 번호로 선다.

![1045번이 들어올 틈이 잠겨 들꽃마을과 햇살농협의 새 주문은 기다리고 다른 두 회원의 주문은 들어가는 모습](/images/study-database/49-gap-light.png)
![1045번이 들어올 틈이 잠겨 들꽃마을과 햇살농협의 새 주문은 기다리고 다른 두 회원의 주문은 들어가는 모습](/images/study-database/49-gap-dark.png)

1045는 인덱스에 없다. 있다면 햇살농협의 마지막 주문인 20417번과 바람골농장의 20416번 사이에 들어올 것이다. InnoDB는 두 항목 사이의 이 빈틈을 통째로 잠갔다. 햇살농협의 새 주문 20419번도 1044의 맨 뒤, 곧 같은 틈에 들어가야 해서 함께 걸린 것이다. 초록영농조합과 바람골농장의 새 주문은 들어갈 자리가 달라 그냥 지나간다.

항목과 항목 사이를 잠가 새 항목이 들어오지 못하게 하는 이 락이 **갭 락**(Gap Lock)이다. 3절까지 본, 항목 하나를 잠그는 락은 레코드 락(Record Lock)이라고 한다. InnoDB는 인덱스의 항목을 인덱스 레코드라고 부르고, 이 락은 [언제나 거기에 걸린다](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html#innodb-record-locks). 항목 하나와 그 바로 앞의 틈을 함께 잠그면 **넥스트 키 락**(Next-Key Lock)이다.

REPEATABLE READ의 MySQL은 넥스트 키 락을 기본으로 삼는다. 고치는 문장이나 `FOR UPDATE`가 인덱스를 훑고 지나가면 항목도 틈도 모두 잠겨서, 같은 조건으로 다시 찾아도 새 행이 끼어 있지 않다. 그러니 3절에서 상품을 끝까지 훑은 `UPDATE`는 새 상품을 넣는 일까지 세워 두고 있었다. 기본 키나 UNIQUE로 한 행을 딱 짚을 때만 레코드 락으로 끝난다.

PostgreSQL에는 갭 락이 없고, MySQL도 READ COMMITTED에서는 이런 조회에 [걸지 않는다](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html#innodb-gap-locks). 거기서는 같은 코드로도 쿠폰이 두 번 나간다. 게다가 갭 락은 넣는 일만 막기 때문에, 같은 틈을 두 트랜잭션이 함께 잠글 수도 있다. 들꽃마을의 두 사람이 모두 틈을 잠근 채 주문을 넣으려 하면 어떻게 될까? 이 너그러움이 말썽을 부리는 장면과 더 나은 방법은 50장에서 본다.

## 5. 지금 걸린 락 보기

점심때의 범인은 개발자가 찾아냈다. MySQL에는 누가 누구를 세워 두었는지 보여 주는 뷰가 있다. 1절의 두 창을 다시 그렇게 멈춰 놓고, 세 번째 창에서 돌려 본다.

```sql
SELECT waiting_pid, blocking_pid, blocking_trx_age
FROM sys.innodb_lock_waits
WHERE locked_table_schema = DATABASE();
```

| waiting_pid | blocking_pid | blocking_trx_age |
|---:|---:|---|
| 2676 | 2674 | 00:00:03 |

2674번 세션이 3초 전에 연 트랜잭션이 2676번 세션을 세워 두었다고 읽는다. `pid`는 세션마다 붙는 번호라 창을 열 때마다 다르다. 서버에는 다른 데이터베이스의 락도 함께 걸려 있으니 `WHERE`로 지금 쓰는 것만 남겼다. 함께 볼 만한 칸이 `blocking_query`다. 막고 있는 쪽이 지금 돌리는 문장이 적히는데, 이때는 NULL이었다. 아무 일도 하지 않으면서 락만 쥐고 있다는 뜻이다. 창을 열어 둔 채 나간 준호가 딱 그랬다.

전화도 닿지 않으면 그 세션을 끊는다.

```sql
KILL 2674;
```

끊긴 트랜잭션은 롤백되고 기다리던 주문이 곧바로 이어진다. B에서 재고를 읽으면 준호가 고친 460이 아니라, 480에서 50을 뺀 430이 나온다.

### 락 하나하나 읽기

무엇이 잠겼는지까지 보려면 `performance_schema.data_locks`를 연다. 4절의 A에서 쿠폰 조회에 이어 돌리면 방금 건 락이 나온다.

```sql
SELECT index_name, lock_mode, lock_data
FROM performance_schema.data_locks
WHERE object_schema = DATABASE();
```

| index_name | lock_mode | lock_data |
|---|---|---|
| NULL | IX | NULL |
| member_id | X,GAP | 1046, 20416 |

첫 행은 테이블에 걸린 의도 락이고, 둘째 행이 그림에서 빗금을 친 틈이다. 틈에는 이름이 없으니 바로 뒤에 선 항목으로 가리킨다. 1046번 회원의 20416번 주문, 그 앞의 틈이라는 뜻이다. `lock_mode`에 적히는 말은 넷을 알면 대개 읽힌다.

| lock_mode | 잠근 것 |
|---|---|
| IX | 테이블에 건 의도 락 |
| X,REC_NOT_GAP | 항목 하나(레코드 락) |
| X,GAP | 항목 바로 앞의 틈(갭 락) |
| X | 항목과 그 앞의 틈(넥스트 키 락) |

X 자리에 S가 적혀 있으면 공유 락이다. 다만 `X,GAP`은 배타 락처럼 혼자 쥐는 것이 아니다. 틈의 락은 넣는 일만 막으므로 [X든 S든 여럿이 함께 쥔다](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html#innodb-gap-locks). `lock_status` 칸이 `WAITING`이면 아직 얻지 못해 기다리는 락이다. 3절의 `UPDATE`를 인덱스 없이 돌리고 열어 보면 `X`가 열한 행이다. 상품 열 가지에 `supremum pseudo-record`라는 행이 하나 더 있다. 맨 뒤의 틈을 가리키려고 만든 가상의 항목이다.

PostgreSQL에서는 `pg_blocking_pids`가 누가 막고 있는지 알려 준다.

```sql
SELECT pid, pg_blocking_pids(pid) AS blocked_by, state
FROM pg_stat_activity
WHERE datname = current_database()
  AND pid <> pg_backend_pid();
```

| pid | blocked_by | state |
|---:|---|---|
| 14328 | {14320} | active |
| 14320 | {} | idle in transaction |

14328번을 막고 있는 것은 14320번이다. 트랜잭션을 열어만 두고 쉬고 있으니(`idle in transaction`) 이쪽이 준호다. 끊을 때는 `SELECT pg_terminate_backend(14320);`을 쓴다. 락의 목록은 `pg_locks`에 있지만 행에 건 락은 [거기에 나오지 않는다](https://www.postgresql.org/docs/18/view-pg-locks.html). PostgreSQL은 행의 락을 그 행에 적어 두기 때문이다. 대신 기다리는 쪽이 상대의 트랜잭션이 끝나기를 기다린다고 나온다. 1초 넘게 기다린 일을 서버의 로그에 남기는 `log_lock_waits`도 있다. 18에서는 직접 켜야 하고 [19에서는 기본으로 켜져 있다](https://www.postgresql.org/docs/release/19.0/).

## 6. 테이블을 고칠 때의 락

행에 거는 락만으로는 설명되지 않는 일도 있다. [7장](/study/database/07-ddl)에서 미뤄 둔 이야기다. 개발자가 `orders`에 배송 메모를 적을 컬럼을 더하기로 했다. 정의만 고치는 INSTANT라 금방 끝날 줄 알았는데, 문장을 보내자 주문을 조회하는 일까지 모두 멈췄다. 고친 행은 하나도 없고, 평범한 조회는 행의 락을 기다리지도 않는다.

이때 걸린 것은 테이블의 정의에 거는 락이다. 읽는 도중에 컬럼이 사라지거나 타입이 바뀌면 안 되므로, MySQL은 `SELECT`를 할 때도 그 테이블의 정의에 락을 걸고 [트랜잭션이 끝날 때까지 쥔다](https://dev.mysql.com/doc/refman/8.4/en/metadata-locking.html). 이것을 **메타데이터 락**(Metadata Lock)이라고 한다. 읽고 쓰는 문장끼리는 함께 걸 수 있고, 정의를 고치는 `ALTER TABLE`은 혼자 걸어야 한다. 1절의 공유 락과 배타 락 그대로다.

그날은 소라가 월말 보고서를 뽑는 긴 조회를 돌리고 있었다. 주문이 열셋뿐인 연습용 테이블에는 오래 걸릴 조회가 없으니, 주문 하나마다 1초씩 쉬게 해서 흉내 낸다. A가 보고서, B가 개발자, C가 주문을 조회하는 손님이다.

```text
A> SELECT COUNT(*), SUM(SLEEP(1)) FROM orders;
   -- 13초 동안 돈다

B> ALTER TABLE orders ADD COLUMN memo VARCHAR(100), ALGORITHM=INSTANT;
   -- 답이 오지 않는다

C> SELECT status FROM orders WHERE id = 20418;
   -- 답이 오지 않는다
```

세션마다 지금 무엇을 하고 있는지는 `performance_schema.processlist`에 나온다. 창을 하나 더 열어 들여다본다.

```sql
SELECT id, time, state, LEFT(info, 25) AS info
FROM performance_schema.processlist
WHERE db = DATABASE()
  AND id <> CONNECTION_ID()
ORDER BY id;
```

| id | time | state | info |
|---:|---:|---|---|
| 2889 | 10 | User sleep | SELECT COUNT(*), SUM(SLEE |
| 2890 | 8 | Waiting for table metadata lock | ALTER TABLE orders ADD CO |
| 2891 | 4 | Waiting for table metadata lock | SELECT status FROM orders |

`ALTER TABLE`이 보고서를 기다리는 것은 그럴 만하다. 이상한 것은 맨 아래다. 조회끼리는 함께 걸 수 있는데 손님의 조회는 왜 기다릴까? 조회가 끊이지 않는 가게에서 뒤에 온 조회를 계속 들여보내면 `ALTER TABLE`의 차례는 영영 오지 않는다. 그래서 MySQL은 [혼자 걸려는 쪽에 먼저 차례를 준다](https://dev.mysql.com/doc/refman/8.4/en/metadata-locking.html). 그 대신 뒤에 온 조회는 모두 `ALTER TABLE` 뒤에 선다. 기본 키로 한 건을 찾는 C의 조회가 이때 7.8초를 기다렸다.

보고서가 10분짜리였다면 가게가 10분 동안 멈췄을 것이다. 조회 한 번만 하고 열어 둔 트랜잭션도 똑같이 길을 막는다. 게다가 MySQL이 이 락을 기다리는 시간은 [기본이 1년](https://dev.mysql.com/doc/refman/8.4/en/server-system-variables.html#sysvar_lock_wait_timeout)이라 `ALTER TABLE`이 저절로 물러나지도 않는다. 그래서 테이블을 고치기 전에 기다릴 시간부터 짧게 정한다. 방금 더해진 `memo`를 `ALTER TABLE orders DROP COLUMN memo;`로 지우고 다시 해 본다.

```sql
SET SESSION lock_wait_timeout = 3;

ALTER TABLE orders ADD COLUMN memo VARCHAR(100), ALGORITHM=INSTANT;
```

이제는 3초 안에 차례가 오지 않으면 `ALTER TABLE`이 1205 오류를 내고 물러나고, 뒤에 섰던 조회가 곧바로 풀린다. 잠시 뒤에 다시 보내면 된다. 자꾸 물러난다면 오래 열려 있는 트랜잭션이 있는 것이다. 이 락을 누가 막고 있는지는 `sys.schema_table_lock_waits`에서 찾는다. PostgreSQL에서도 똑같이 줄이 서고, `SET lock_timeout = '3s';`로 막는다. 가게를 멈추지 않고 큰 테이블을 고치는 순서는 [DB 성능 최적화 9장](/study/db-optimization/09-migration)에 있다. 실험을 마쳤을 때 `memo`가 남아 있으면 한 번 더 지운다.

## 7. 락을 쓰지 않는 방법들

여러 트랜잭션이 함께 돌아도 결과가 틀어지지 않게 하는 일을 동시성 제어, 정보처리기사에서는 병행 제어(Concurrency Control)라고 한다. 지금까지 본 로킹은 부딪힐지 모르니 먼저 줄부터 세우는 방법이다. 부딪히는 일이 드물다면 그 기다림이 아깝다. 그래서 줄을 세우지 않는 방법도 여럿 나왔고, 시험은 그 이름과 차이를 묻는다.

| 기법 | 충돌을 살피는 때 | 충돌하면 |
|---|---|---|
| 로킹 | 손대기 전 | 기다린다 |
| 타임스탬프 순서 | 손댈 때마다 | 되돌리고 다시 한다 |
| 낙관적 검증 | 커밋 직전 | 되돌리고 다시 한다 |
| 다중 버전 | 읽을 때 | 옛 버전을 읽는다 |

타임스탬프 순서(Timestamp Ordering)는 트랜잭션이 시작할 때 번호표를 준다. 번호표 순서대로 하나씩 돈 것과 결과가 같아야 한다고 보고, 순서를 어긴 쪽을 되돌린다. 1번이 토마토 모종을 고치러 왔는데 2번이 이미 고쳐 놓았다면, 1번은 늦은 것이라 되돌리고 새 번호로 다시 시작한다. 기다리는 일이 없으니 서로 기다리다 멈출 일도 없지만, 되돌리는 일이 잦다.

낙관적 검증은 부딪힐 일이 드물다고 낙관하고 일단 끝까지 한다. 커밋하기 직전에 그사이 남이 같은 데이터를 고쳤는지 확인하고, 고쳤으면 되돌린다. 낙관적 병행 제어나 검증(Validation) 기법이라는 이름으로도 나온다. [52장](/study/database/52-stock-concurrency)에서 행마다 버전 번호를 적어 두고 확인하는 방법이 이 생각을 앱으로 옮긴 것이다. 다중 버전(Multi-Version) 기법은 48장의 MVCC다.

실제 DBMS는 이것들을 섞어 쓴다. MySQL과 PostgreSQL은 읽을 때는 다중 버전을, 고칠 때는 로킹을 쓴다. 준호가 자리를 비운 동안 상품 화면은 멀쩡하고 주문만 멈췄던 것은 이 둘이 함께 일한 결과였다.

::: tip 핵심 정리
- 공유 락끼리는 한 행에 함께 걸리고, 배타 락은 혼자만 걸린다. 평범한 `SELECT`는 행에 락을 걸지 않는다.
- 락은 문장이 아니라 트랜잭션이 끝날 때 풀린다. 일찍 풀면 합이 어긋나거나 되돌리기가 번지기 때문이다.
- InnoDB는 고치려고 훑은 행을 모두 잠근다. 조건에 맞는 인덱스가 없으면 테이블 전체가 잠긴다.
- MySQL의 REPEATABLE READ는 항목 사이의 틈까지 잠가 새 행이 끼어들지 못하게 한다. 상관없는 `INSERT`도 같은 틈이면 기다린다.
- 막고 있는 세션은 `sys.innodb_lock_waits`나 `pg_blocking_pids`로 찾아 끊는다.
- `ALTER TABLE`은 앞의 긴 조회를 기다리면서 뒤의 조회까지 세운다. 보내기 전에 `lock_wait_timeout`을 짧게 정한다.
:::

## 문제로 확인하기

::: quiz 확인
`product`에는 상품이 열 가지 있고, 재고가 100을 넘는 것은 여섯이다. `stock`에는 인덱스가 없다. MySQL의 기본 설정에서 아래를 돌리고 커밋하지 않았다. 이때 다른 세션이 고치려 하면 기다리게 되는 상품은 모두 몇 가지인가?

```sql
BEGIN;

UPDATE product
SET price = price + 100
WHERE stock > 100;
```

답: 10 | 10가지 | 열 가지 | 열

`stock`에 인덱스가 없으니 열 행을 모두 훑고, 훑은 행은 조건에 맞지 않아도 커밋할 때까지 잠겨 있다.

6이라고 답했다면 바뀐 행만 센 것이다. 격리 수준이 READ COMMITTED이거나 PostgreSQL이었다면 그 답이 맞다.
:::

::: quiz 확인
기획 부서(4번)에는 직원이 없다. MySQL에서 이것을 확인하려고 `BEGIN`으로 열고 아래 조회를 돌린 다음 커밋하지 않았다. `dept_id`에는 인덱스가 있다. 직원은 1번부터 8번까지이고, 부서는 1번, 2번, 3번 가운데 하나이거나 비어 있다. 이때 다른 세션이 9번 직원을 넣으면 기다리게 되는 것은?

```sql
SELECT id
FROM staff
WHERE dept_id = 4
FOR UPDATE;
```

1. 운영 부서(1번)에 넣을 때
2. 재배 부서(2번)에 넣을 때
3. 배송 부서(3번)에 넣을 때
4. 부서를 비워 두고(NULL) 넣을 때

답: 3

4번 부서의 항목은 인덱스의 맨 뒤에 들어올 것이므로, 배송 부서의 마지막 직원 뒤의 틈이 통째로 잠긴다. 배송 부서의 9번 직원도 바로 그 자리에 들어가야 해서 기다린다.

운영과 재배 부서의 새 직원은 같은 부서의 마지막 항목 뒤, 곧 인덱스의 가운데로 들어간다. MySQL은 [13장](/study/database/13-sort-limit)에서 본 대로 NULL을 맨 앞에 세우므로, 부서가 빈 직원은 인덱스의 맨 앞에 모여 있다. 셋 다 잠긴 틈과 자리가 다르다.
:::

::: quiz 확인
운영 중인 MySQL에서 주문을 조회하는 화면이 모두 멈췄다. 세션의 목록은 아래와 같다(예시 값이다). 31번은 5분은 더 걸릴 정산이라 끊으면 안 된다. 손님의 조회가 모두 곧바로 풀리게 하려면 몇 번 세션을 끊어야 하는가?

```text
+----+------+---------------------------------+---------------------------+
| id | time | state                           | info                      |
+----+------+---------------------------------+---------------------------+
| 31 |  420 | executing                       | SELECT o.member_id, SUM(i |
| 47 |   65 | Waiting for table metadata lock | ALTER TABLE orders ADD CO |
| 52 |   64 | Waiting for table metadata lock | SELECT status FROM orders |
| 58 |   61 | Waiting for table metadata lock | SELECT id, ordered_at FRO |
+----+------+---------------------------------+---------------------------+
```

답: 47 | 47번

52번과 58번은 조회라서 31번의 정산과 함께 락을 걸 수 있는 사이다. 둘을 세운 것은 그 앞에서 혼자 걸 차례를 기다리는 47번이다. 47번이 물러나면 둘은 정산이 도는 중에도 바로 답을 받는다.

컬럼은 정산이 끝난 다음 `lock_wait_timeout`을 짧게 잡고 다시 더한다. 52번을 끊으면 그 손님 하나만 사라지고 나머지는 그대로 멈춰 있다.
:::

## 다음 챕터

준호를 기다리던 주문은 준호가 돌아오면 풀린다. 그런데 준호도 그 주문을 기다리고 있다면 누가 먼저 놓을까? [데드락](/study/database/50-deadlock)에서 서로를 기다리는 두 주문을 만난다.
