---
title: "격리 수준과 이상 현상: Dirty Read, Non-Repeatable Read, Phantom Read"
description: "여러 트랜잭션이 동시에 돌 때 생기는 세 가지 이상 현상과 이를 막는 네 가지 격리 수준을, MySQL과 PostgreSQL에서 두 세션으로 직접 실행한 결과로 익힌다."
date: 2026-04-14
tags: [데이터베이스, 트랜잭션, 격리수준, MVCC, 정보처리기사]
prev: /study/database/18-transaction-acid
next: /study/database/20-lock-mvcc
---

# 격리 수준과 이상 현상: Dirty Read, Non-Repeatable Read, Phantom Read

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 격리 수준이란 무엇이고 왜 필요한가?
격리 수준은 동시에 실행되는 트랜잭션끼리 서로의 변경을 얼마나 볼 수 있게 할지 정한 단계다.

트랜잭션을 하나씩 차례로 실행하면 서로 끼어들 일이 없지만, 요청이 몰리면 모두 줄을 서서 기다려야 한다. 그래서 데이터베이스는 트랜잭션을 동시에 실행하되, 격리를 얼마나 엄격하게 할지 고를 수 있게 한다. 엄격할수록 이상한 결과(이상 현상)가 줄고, 대신 락 대기나 재시도가 늘어 동시에 처리하는 양이 준다.

SQL 표준은 READ UNCOMMITTED, READ COMMITTED, REPEATABLE READ, SERIALIZABLE의 네 단계를 정의한다. 격리 수준은 ACID의 I(격리성)를 얼마나 지킬지 조절하는 손잡이라고 볼 수 있다. 자세한 설명은 1절과 3절.
:::

::: details Q2. (기본) Dirty Read, Non-Repeatable Read, Phantom Read의 차이는?
Dirty Read는 커밋 안 된 값을 읽는 것, Non-Repeatable Read는 같은 행을 다시 읽었더니 값이 바뀐 것, Phantom Read는 같은 조건으로 다시 조회했더니 없던 행이 나타난 것이다.

| 이상 현상 | 무엇이 보이나 | 원인 |
|---|---|---|
| Dirty Read | 나중에 롤백될 수도 있는 값 | 상대의 커밋 전 변경 |
| Non-Repeatable Read | 같은 행의 다른 값 | 상대의 UPDATE + COMMIT |
| Phantom Read | 결과 집합에 새로 나타난 행 | 상대의 INSERT + COMMIT |

Non-Repeatable Read와 Phantom Read는 둘 다 "두 번 읽었는데 결과가 다르다"는 점이 같다. 차이는 대상이다. 앞의 것은 이미 읽은 행 하나의 값이 바뀌고, 뒤의 것은 조건에 맞는 행의 집합이 바뀐다. 그래서 읽은 행만 잠가서는 아직 없는 행을 막을 수 없고, Phantom Read를 막으려면 범위를 잠그는 갭 락이나 스냅샷이 필요하다. 자세한 설명은 2절.
:::

::: details Q3. (기본) 격리 수준 네 단계에서 각각 어떤 이상 현상이 생기는가?
SQL 표준 기준으로 아래 단계로 갈수록 막는 이상 현상이 하나씩 늘어난다.

| 격리 수준 | Dirty Read | Non-Repeatable Read | Phantom Read |
|---|---|---|---|
| READ UNCOMMITTED | 발생 | 발생 | 발생 |
| READ COMMITTED | 방지 | 발생 | 발생 |
| REPEATABLE READ | 방지 | 방지 | 발생 |
| SERIALIZABLE | 방지 | 방지 | 방지 |

READ UNCOMMITTED는 커밋 전 값도 읽는다. READ COMMITTED는 커밋된 값만 읽지만 문장마다 최신 커밋을 보므로, 같은 행을 다시 읽으면 값이 바뀔 수 있다. REPEATABLE READ는 트랜잭션 안에서 같은 행을 다시 읽어도 같은 값을 보장한다. SERIALIZABLE은 트랜잭션들을 어떤 순서로 하나씩 실행한 것과 같은 결과를 보장한다.

이 표는 표준이 "최소한 이것은 막아야 한다"고 정한 것이다. 실제 제품은 더 막기도 한다. PostgreSQL과 MySQL(InnoDB)의 REPEATABLE READ는 일반 SELECT에서 Phantom Read도 보이지 않는다. 자세한 설명은 3절과 5절.
:::

::: details Q4. (기본) MySQL과 PostgreSQL의 기본 격리 수준은 무엇인가?
MySQL(InnoDB)은 REPEATABLE READ, PostgreSQL과 Oracle은 READ COMMITTED가 기본이다.

SQL 표준(SQL-92)은 기본을 SERIALIZABLE로 정해 두었지만, 실제 제품은 동시 처리 성능을 위해 그보다 낮은 수준을 기본으로 쓴다. 현재 값은 이렇게 확인한다.

```sql
SELECT @@transaction_isolation;      -- MySQL: REPEATABLE-READ
SHOW default_transaction_isolation;  -- PostgreSQL: read committed
```

이름이 같아도 동작은 다를 수 있다. PostgreSQL은 READ UNCOMMITTED를 설정해도 READ COMMITTED처럼 동작해 Dirty Read가 없다. Oracle은 READ COMMITTED와 SERIALIZABLE, 그리고 읽기 전용 모드만 제공한다. 그래서 MySQL에서 PostgreSQL로 옮기면 기본 격리 수준이 한 단계 낮아지고, 트랜잭션 안에서 같은 값을 두 번 읽는 코드의 결과가 달라질 수 있다. 자세한 설명은 3절.

면접 팁: 기본값 다음에는 "그 수준에서 어떤 이상 현상이 생기는가", "InnoDB의 REPEATABLE READ에서 팬텀이 생기는가"(Q6)가 이어서 나오기 쉽다.
:::

::: details Q5. (기본) 격리 수준을 높이면 무엇을 잃는가?
동시성, 곧 같은 시간에 처리할 수 있는 트랜잭션 수를 잃는다.

격리 수준을 높이면 데이터베이스는 더 많은 것을 더 오래 잠그거나(락 방식), 충돌이 의심되는 트랜잭션을 실패시키고 다시 하게 하는(스냅샷 방식) 방법으로 이상 현상을 막는다. 그 결과 락 대기와 데드락이 늘거나, 애플리케이션이 직렬화 오류를 받아 재시도해야 한다.

예를 들어 MySQL의 SERIALIZABLE은 트랜잭션 안의 일반 SELECT까지 공유 락을 걸어서, 다른 트랜잭션이 그 행을 고치려면 읽은 쪽이 끝날 때까지 기다려야 한다. PostgreSQL의 SERIALIZABLE은 기다리게 하지 않는 대신 충돌이 의심되면 한쪽을 `could not serialize access` 오류로 실패시킨다. 그래서 보통은 기본 격리 수준을 쓰고, 꼭 필요한 곳만 `SELECT ... FOR UPDATE` 같은 락이나 낙관적 락으로 보강한다. 자세한 설명은 6절과 8절.
:::

::: details Q6. (심화) MySQL(InnoDB)의 REPEATABLE READ에서 Phantom Read가 생기는가?
일반 SELECT만 쓰면 생기지 않지만, 일반 SELECT와 잠금 읽기·UPDATE를 섞으면 팬텀처럼 보이는 경우가 있다.

InnoDB의 일반 SELECT(일관된 읽기)는 트랜잭션에서 처음 읽을 때 만든 스냅샷을 계속 읽는다. 다른 트랜잭션이 행을 새로 넣고 커밋해도 스냅샷에는 없으므로 보이지 않는다.

`SELECT ... FOR UPDATE` 같은 잠금 읽기와 UPDATE, DELETE는 스냅샷이 아니라 지금 커밋돼 있는 최신 행을 읽는다. 이때 InnoDB는 읽은 범위에 넥스트 키 락(행 락과 그 앞 틈을 잠그는 갭 락을 합친 것)을 걸어, 그 범위에 다른 트랜잭션이 행을 넣지 못하게 한다.

문제는 순서가 "일반 SELECT, 상대의 INSERT와 커밋, 잠금 읽기나 UPDATE"일 때다. 일반 SELECT는 3건을 봤는데 FOR UPDATE는 4건을 보고, 그 행을 UPDATE한 뒤에는 일반 SELECT에도 4건이 보인다. MySQL 문서도 REPEATABLE READ 트랜잭션 하나에서 잠금 문장과 일반 SELECT를 섞지 말라고 권한다. 참고로 PostgreSQL의 REPEATABLE READ는 잠금 읽기도 스냅샷 기준이라 팬텀이 없다. 대신 남이 고친 행을 고치려 하면 직렬화 오류가 난다. 자세한 설명은 5절.

면접 팁: "MVCC로 막는다"에서 멈추지 말고 일관된 읽기와 잠금 읽기를 나눠 답하면 깊이 있게 들린다.
:::

::: details Q7. (심화) Lost Update란 무엇이고 어떻게 막는가?
Lost Update(갱신 손실)는 두 트랜잭션이 같은 값을 읽고 각자 계산해 덮어써서, 먼저 쓴 쪽의 변경이 사라지는 현상이다.

재고 10개를 두 주문이 동시에 읽고, 둘 다 애플리케이션에서 10 - 1 = 9를 계산해 9로 쓰면 두 개가 팔렸는데 재고는 9가 된다. MySQL(InnoDB)은 READ COMMITTED와 REPEATABLE READ 모두 이것을 막지 않는다(실험에서 둘 다 최종 9). PostgreSQL은 READ COMMITTED에서는 생기고, REPEATABLE READ에서는 뒤에 쓴 트랜잭션을 `could not serialize access due to concurrent update` 오류로 실패시켜 막는다.

막는 방법은 다음과 같다.

1. 읽고 계산하지 말고 DB 안에서 계산한다: `UPDATE products SET stock = stock - 1 WHERE id = 1`
2. 비관적 락: 읽을 때 `SELECT ... FOR UPDATE`로 잠근다.
3. 낙관적 락: `version` 컬럼을 두고 `WHERE version = ?` 조건으로 고쳐, 바뀐 행이 0개면 다시 시도한다.
4. 격리 수준을 높인다(PostgreSQL REPEATABLE READ 이상 등). 이때는 재시도 로직이 필요하다.

2와 3은 [21장](/study/database/21-optimistic-pessimistic-lock)에서 다룬다. 자세한 설명은 7절.
:::

::: details Q8. (심화) SERIALIZABLE은 어떻게 동작하는가?
SERIALIZABLE은 동시에 실행한 트랜잭션들의 결과가 어떤 순서로 하나씩 실행한 결과와 같도록 보장하는 가장 엄격한 수준이고, 구현은 DBMS마다 다르다.

- MySQL(InnoDB)은 락으로 구현한다. 자동 커밋이 꺼진 트랜잭션 안의 일반 SELECT를 `SELECT ... FOR SHARE`(공유 락을 거는 읽기)로 바꿔 실행한다. 그래서 읽은 행을 다른 트랜잭션이 고치려면 읽은 트랜잭션이 끝날 때까지 기다려야 하고, 서로 기다리면 데드락으로 한쪽이 롤백된다.
- PostgreSQL은 SSI(Serializable Snapshot Isolation, 직렬화 가능 스냅샷 격리)로 구현한다. 스냅샷으로 읽고 서로 기다리게 하지 않되, 트랜잭션 사이의 읽기·쓰기 의존을 추적하다가 직렬 실행과 어긋날 수 있으면 한쪽을 `could not serialize access due to read/write dependencies among transactions` 오류로 실패시킨다.

어느 쪽이든 애플리케이션은 실패한 트랜잭션을 처음부터 다시 실행하는 재시도 로직을 갖춰야 한다. 두 의사가 동시에 당직을 빼는 Write Skew 같은, REPEATABLE READ로는 못 막는 이상 현상도 SERIALIZABLE에서는 막힌다. 자세한 설명은 6절과 7절.
:::

::: info 학습 목표
- 동시에 실행되는 트랜잭션에서 생기는 Dirty Read, Non-Repeatable Read, Phantom Read를 시간 흐름으로 설명할 수 있다.
- 격리 수준 네 단계가 각각 무엇을 막는지 표로 정리할 수 있다.
- MySQL(InnoDB)과 PostgreSQL의 기본 격리 수준과 동작 차이를 설명할 수 있다.
- 격리 수준을 바꾸는 SQL을 쓰고, 두 세션 실험으로 결과를 확인할 수 있다.
- Lost Update와 Write Skew가 무엇인지 알고 막는 방법을 고를 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [18장 트랜잭션과 ACID](/study/database/18-transaction-acid)
- 이 장에서 처음 나오는 말
  - 동시성(concurrency): 여러 트랜잭션이 같은 시간대에 함께 실행되는 것
  - 격리 수준(isolation level): 동시에 도는 트랜잭션끼리 서로의 변경을 얼마나 볼지 정한 단계
  - 이상 현상(anomaly): 격리가 불완전해서 생기는, 혼자 실행했다면 없었을 결과
  - 스냅샷(snapshot): 어느 한 시점까지 커밋된 데이터의 사진. 그 뒤의 변경은 보이지 않는다
  - 잠금 읽기(locking read): 읽으면서 락(lock, 잠금)을 거는 `SELECT ... FOR UPDATE`, `SELECT ... FOR SHARE`
:::

여러 사람이 한 사무실에서 같은 장부를 함께 고친다고 해 보자. 옆 사람이 쓰다 만 숫자까지 다 보이면 틀린 숫자로 계산하게 되고, 한 사람이 장부를 쓰는 동안 모두 기다리게 하면 일이 밀린다. 격리 수준은 동시에 일하는 트랜잭션 사이에 칸막이를 얼마나 높이 세울지 정하는 설정이다. 비유와 다른 점도 있다. 데이터베이스는 칸막이를 높여도 반드시 기다리게 하지는 않는다. 남의 작업 대신 "조금 전에 찍어 둔 사진(스냅샷)"을 보여 주는 방법이 있기 때문이다(4절).

## 1. 동시에 실행하면 무엇이 문제인가

이 절에서는 트랜잭션을 동시에 실행할 때 무엇이 섞이는지, 그리고 이 장의 실험을 어떻게 읽는지 본다.

데이터베이스 서버는 여러 클라이언트의 요청을 동시에 처리한다. 트랜잭션 A가 문장 세 개를, 트랜잭션 B가 문장 두 개를 실행하면, 두 트랜잭션의 문장은 시간 순서로 서로 끼어들며 실행된다. 각 트랜잭션은 혼자 실행될 때를 가정하고 짜였는데, 끼어든 상대의 변경이 보이면 혼자일 때는 나올 수 없는 결과가 나온다. 이것이 이상 현상이다.

### 1.1 실험과 그림 읽는 법

이 장의 예제는 MySQL 8.4.13과 PostgreSQL 18.6에서 세션 두 개로 직접 실행했다. 세션은 데이터베이스에 연결한 클라이언트 하나다. 트랜잭션 A는 세션 A에서, 트랜잭션 B는 세션 B에서 실행한다. 두 세션의 순서는 `SELECT SLEEP(초)`(MySQL)나 `SELECT pg_sleep(초)`(PostgreSQL)로 기다리게 해서 맞췄다. 코드는 MySQL 문법으로 싣고, PostgreSQL에서는 `BEGIN ISOLATION LEVEL ...`로 트랜잭션을 열어 같은 순서를 실행했다. 그림은 왼쪽이 세션 A, 오른쪽이 세션 B이고 시간은 위에서 아래로 흐른다.

실험에 쓴 테이블은 세 개다.

```sql
-- MySQL 문법. PostgreSQL은 orders.id를 GENERATED BY DEFAULT AS IDENTITY로 만들었다
CREATE TABLE accounts (id INT PRIMARY KEY, owner VARCHAR(10) NOT NULL, balance INT NOT NULL);
CREATE TABLE products (id INT PRIMARY KEY, name VARCHAR(20) NOT NULL,
                       price INT NOT NULL, stock INT NOT NULL);
CREATE TABLE orders   (id INT AUTO_INCREMENT PRIMARY KEY, status VARCHAR(20) NOT NULL);
CREATE INDEX idx_orders_status ON orders (status);   -- 5.2절의 잠금 읽기 실험(MySQL)에 쓴다
```

accounts

| id | owner | balance |
|---|---|---|
| 1 | A | 10000 |

products

| id | name | price | stock |
|---|---|---|---|
| 1 | 키보드 | 10000 | 10 |

orders

| id | status |
|---|---|
| 1 | PENDING |
| 2 | SHIPPED |
| 3 | PENDING |
| 4 | PENDING |
| 5 | SHIPPED |

실험마다 데이터를 위 상태로 되돌린 뒤 실행했다. 실험에서 바꾼 격리 수준은 그 세션에만 적용된다(바꾸는 방법은 3.2절).

## 2. 세 가지 이상 현상

동시에 여러 트랜잭션이 실행될 때 격리가 불완전하면 다음 세 가지 이상 현상이 발생할 수 있다. 셋 다 "읽는 트랜잭션 A"가 "쓰는 트랜잭션 B"의 변경을 보아서는 안 될 때 보는 문제다.

### 2.1 Dirty Read(더티 읽기): 커밋 안 된 값을 읽는다

Dirty Read는 커밋되지 않은 데이터를 읽는 현상이다. 상대 트랜잭션이 롤백하면 읽은 데이터가 애초에 존재하지 않았던 것이 된다.

```
트랜잭션 A                          트랜잭션 B
─────────                          ─────────
                                   UPDATE accounts SET balance = 0
                                   WHERE id = 1;  (커밋 전)

SELECT balance FROM accounts
WHERE id = 1;
→ balance = 0  ← 커밋 안 된 값을 읽음!

                                   ROLLBACK;  ← 취소됨. balance는 원래 10000

트랜잭션 A는 존재하지 않는 값(0)을 기반으로 로직을 수행한 셈이다.
```

![Dirty Read: 세션 B가 커밋하기 전의 값 0을 세션 A가 읽고, B는 롤백한다](/images/study-database/19-dirty-read-light.png)
![Dirty Read: 세션 B가 커밋하기 전의 값 0을 세션 A가 읽고, B는 롤백한다](/images/study-database/19-dirty-read-dark.png)

<strong>어떤 사고가 나나.</strong> 결제 서비스가 잔액 0을 보고 "잔액 부족"으로 결제를 거절했는데, 사실 그 0은 곧 취소될 변경이었다. 반대로 커밋 전의 큰 금액을 보고 결제를 승인했는데 그 입금이 롤백되면 없는 돈으로 결제한 셈이 된다.

<strong>실험.</strong> 세션 A가 1초 기다린 뒤 읽고, 그 사이 세션 B는 UPDATE를 하고 3초 뒤 롤백한다(MySQL).

```sql
-- 세션 A
SET SESSION TRANSACTION ISOLATION LEVEL READ UNCOMMITTED;
SELECT SLEEP(1);
START TRANSACTION;
SELECT balance FROM accounts WHERE id = 1;   -- 첫 읽기 (B가 커밋하기 전)
SELECT SLEEP(3);
SELECT balance FROM accounts WHERE id = 1;   -- B가 롤백한 뒤 다시 읽기
COMMIT;

-- 세션 B
START TRANSACTION;
UPDATE accounts SET balance = 0 WHERE id = 1;
SELECT SLEEP(3);
ROLLBACK;
```

| DBMS와 세션 A의 격리 수준 | 첫 읽기 | B가 롤백한 뒤 |
|---|---|---|
| MySQL, READ UNCOMMITTED | 0 | 10000 |
| MySQL, READ COMMITTED | 10000 | 10000 |
| PostgreSQL, READ UNCOMMITTED | 10000 | 10000 |

MySQL의 READ UNCOMMITTED에서만 커밋 전 값 0이 읽혔다. PostgreSQL은 READ UNCOMMITTED를 설정해도(`SHOW transaction_isolation`은 `read uncommitted`라고 답한다) READ COMMITTED처럼 동작해 Dirty Read가 생기지 않는다.

### 2.2 Non-Repeatable Read(반복 불가능 읽기): 같은 행을 다시 읽었더니 값이 다르다

Non-Repeatable Read는 같은 행을 두 번 읽었는데 값이 달라지는 현상이다. 상대 트랜잭션이 해당 행을 UPDATE + COMMIT 했기 때문에 발생한다.

```
트랜잭션 A                          트랜잭션 B
─────────                          ─────────
SELECT price FROM products
WHERE id = 1;
→ price = 10000

                                   UPDATE products SET price = 15000
                                   WHERE id = 1;
                                   COMMIT;

SELECT price FROM products
WHERE id = 1;
→ price = 15000  ← 같은 행인데 값이 바뀜!
```

![Non-Repeatable Read: 세션 A가 같은 행을 두 번 읽는 사이 세션 B가 UPDATE하고 커밋한다](/images/study-database/19-non-repeatable-read-light.png)
![Non-Repeatable Read: 세션 A가 같은 행을 두 번 읽는 사이 세션 B가 UPDATE하고 커밋한다](/images/study-database/19-non-repeatable-read-dark.png)

Dirty Read와 달리 A가 읽은 15000은 커밋된 진짜 값이다. 문제는 한 트랜잭션 안에서 같은 질문에 다른 답을 받았다는 것이다.

<strong>어떤 사고가 나나.</strong> 주문 트랜잭션이 상품 가격을 읽어 화면에 보여 주고(10000원), 결제 금액을 계산할 때 다시 읽었더니 15000원이다. 주문서 금액과 결제 금액이 서로 맞지 않는다.

<strong>실험.</strong> 세션 A가 가격을 읽고 2초 기다렸다 다시 읽는다. 그 사이 세션 B가 가격을 15000으로 바꾸고 커밋한다(자동 커밋).

| DBMS와 세션 A의 격리 수준 | 첫 읽기 | 두 번째 읽기 |
|---|---|---|
| MySQL, READ COMMITTED | 10000 | 15000 |
| MySQL, REPEATABLE READ | 10000 | 10000 |
| PostgreSQL, READ COMMITTED | 10000 | 15000 |
| PostgreSQL, REPEATABLE READ | 10000 | 10000 |

REPEATABLE READ에서는 B가 커밋한 뒤에도 A의 두 번째 읽기가 10000이다. MySQL에서 A가 커밋한 다음 새로 읽으면 그제야 15000이 보였다. 트랜잭션이 끝나야 새 값을 본다.

### 2.3 Phantom Read(팬텀 읽기): 같은 조건으로 다시 조회했더니 없던 행이 생겼다

Phantom Read는 같은 조건으로 조회했는데 행의 수가 달라지는 현상이다. 상대 트랜잭션이 INSERT 또는 DELETE + COMMIT 했기 때문에 발생한다.

```
트랜잭션 A                          트랜잭션 B
─────────                          ─────────
SELECT * FROM orders
WHERE status = 'PENDING';
→ 3건 반환

                                   INSERT INTO orders (status)
                                   VALUES ('PENDING');
                                   COMMIT;

SELECT * FROM orders
WHERE status = 'PENDING';
→ 4건 반환  ← 유령 행(Phantom)이 나타남!
```

![Phantom Read: 세션 A가 같은 조건으로 두 번 조회하는 사이 세션 B가 새 행을 넣고 커밋한다](/images/study-database/19-phantom-read-light.png)
![Phantom Read: 세션 A가 같은 조건으로 두 번 조회하는 사이 세션 B가 새 행을 넣고 커밋한다](/images/study-database/19-phantom-read-dark.png)

팬텀(phantom)은 유령이라는 뜻이다. 처음 조회에는 없던 행이 유령처럼 나타난다고 해서 이 이름이 붙었다. 새로 나타난 행을 팬텀 행이라 부른다.

<strong>어떤 사고가 나나.</strong> 배치 작업이 대기 주문 수를 세어(3건) 통계에 기록하고, 이어서 대기 주문 목록을 가져와 처리했더니 4건이다. 기록한 건수와 처리한 건수가 맞지 않는다.

<strong>실험.</strong> 세션 A가 대기 주문을 세고 2초 뒤 다시 센다. 그 사이 세션 B가 대기 주문 하나를 넣고 커밋한다(새 행의 id는 6).

| DBMS와 세션 A의 격리 수준 | 첫 조회 | 두 번째 조회 |
|---|---|---|
| MySQL, READ COMMITTED | 3건 (1, 3, 4) | 4건 (1, 3, 4, 6) |
| MySQL, REPEATABLE READ | 3건 (1, 3, 4) | 3건 (1, 3, 4) |
| PostgreSQL, READ COMMITTED | 3건 (1, 3, 4) | 4건 (1, 3, 4, 6) |
| PostgreSQL, REPEATABLE READ | 3건 (1, 3, 4) | 3건 (1, 3, 4) |

SQL 표준은 REPEATABLE READ에서 Phantom Read가 생겨도 된다고 정했지만, 두 DBMS 모두 REPEATABLE READ의 일반 SELECT에서는 팬텀 행이 보이지 않았다. 이유는 4절에서, MySQL에서 예외가 생기는 경우는 5절에서 본다.

### 2.4 세 이상 현상 비교

| 구분 | Dirty Read | Non-Repeatable Read | Phantom Read |
|------|-----------|-------------------|--------------|
| 변하는 것 | 읽은 값 자체가 무효(롤백) | 기존 행의 값 | 결과 집합의 행 수 |
| 원인 | 상대의 미커밋 변경 | 상대의 UPDATE + COMMIT | 상대의 INSERT/DELETE + COMMIT |
| 방어 수단(락 방식) | 커밋된 데이터만 읽기 | 행 단위 락(공유 락 유지) | 범위 락 / 갭 락 |
| 방어 수단(스냅샷 방식) | 커밋된 버전만 읽기 | 트랜잭션 내내 같은 스냅샷 읽기 | 트랜잭션 내내 같은 스냅샷 읽기 |
| 해결 격리 수준 | READ COMMITTED 이상 | REPEATABLE READ 이상 | SERIALIZABLE (InnoDB의 REPEATABLE READ는 일반 SELECT는 스냅샷으로, 잠금 읽기는 갭 락으로 방어. 5절) |

표의 "락 방식"과 "스냅샷 방식"은 4절에서 설명한다. 락은 다른 트랜잭션이 같은 데이터에 손대지 못하게 거는 잠금이다. 공유 락(S 락)은 읽는 동안 다른 트랜잭션이 그 행을 고치지 못하게 거는 락이고, 갭 락은 행과 행 사이의 빈 구간을 잠가 그 사이에 새 행이 들어오지 못하게 하는 락이다. 락의 종류는 [20장](/study/database/20-lock-mvcc)에서 자세히 다룬다.

::: info Non-Repeatable Read vs Phantom Read
둘 다 "두 번 읽었는데 결과가 다른" 현상이지만, Non-Repeatable Read는 <strong>이미 존재하는 행의 값</strong>이 바뀌는 것이고, Phantom Read는 <strong>존재하지 않던 행이 나타나는</strong> 것이다. REPEATABLE READ 격리 수준에서 행 단위 락은 기존 행만 잠글 수 있고 아직 존재하지 않는 행(INSERT 대상)은 잠글 수 없기 때문에, Phantom Read는 별도의 갭 락이 필요하다.
:::

::: info 지워진 행은 어느 쪽인가 (심화)
SQL 표준(SQL-92)의 문장으로는, 한 번 읽은 행을 상대가 고치거나 지우고 커밋해서 다시 읽을 때 값이 바뀌었거나 행이 사라졌으면 Non-Repeatable Read다. 같은 조건을 만족하는 행을 상대가 새로 만들어서 다시 조회한 결과 집합이 달라지면 Phantom이다. 새 행은 INSERT로도 생기지만, 다른 행을 UPDATE해 조건에 맞게 바꿔도 생긴다. PostgreSQL 문서는 Phantom Read를 "조건을 만족하는 행의 집합이 바뀌는 것"으로 넓게 정의해서 지워진 행도 포함한다. 위 표의 "INSERT/DELETE"는 이 넓은 정의를 따른 것이다. 면접에서는 "앞의 것은 행 하나의 값, 뒤의 것은 행의 집합"이라는 차이를 말하면 충분하다.
:::

## 3. 격리 수준 네 단계

이 절에서는 SQL 표준이 정한 격리 수준 네 단계와, 실제 DBMS에서 격리 수준을 확인하고 바꾸는 방법을 본다.

### 3.1 표준이 정한 네 단계

SQL 표준은 격리 수준을 4단계로 정의한다. 단계마다 2절의 이상 현상 중 무엇이 생겨도 되는지가 정해져 있다.

| 격리 수준 | Dirty Read | Non-Repeatable Read | Phantom Read |
|----------|-----------|---------------------|-------------|
| READ UNCOMMITTED | 발생 | 발생 | 발생 |
| READ COMMITTED | 방지 | 발생 | 발생 |
| REPEATABLE READ | 방지 | 방지 | 발생(표준 기준. PostgreSQL과 InnoDB의 일반 SELECT는 방지, 5절) |
| SERIALIZABLE | 방지 | 방지 | 방지 |

![SQL 표준 격리 수준 네 단계와 각 단계에서 막는 이상 현상, MySQL과 PostgreSQL의 기본값](/images/study-database/19-isolation-levels-light.png)
![SQL 표준 격리 수준 네 단계와 각 단계에서 막는 이상 현상, MySQL과 PostgreSQL의 기본값](/images/study-database/19-isolation-levels-dark.png)

- <strong>READ UNCOMMITTED</strong>: 커밋되지 않은 데이터도 읽는다. 성능은 가장 높지만 데이터 정합성이 가장 낮다.
- <strong>READ COMMITTED</strong>: 커밋된 데이터만 읽는다. Oracle, PostgreSQL의 기본값.
- <strong>REPEATABLE READ</strong>: 트랜잭션 안에서 처음 읽을 때 만든 스냅샷을 기준으로 읽는다. 흔히 "트랜잭션 시작 시점의 스냅샷"이라고 말하지만, 정확히는 `START TRANSACTION`이 아니라 첫 읽기(PostgreSQL은 첫 문장) 때다(4.2절). MySQL InnoDB의 기본값.
- <strong>SERIALIZABLE</strong>: 트랜잭션을 순차적으로 실행한 것과 동일한 결과를 보장한다. 가장 안전하지만 성능 비용이 크다.

표준(SQL-92)은 따로 정하지 않으면 SERIALIZABLE을 기본으로 쓰라고 정했지만, 실제 제품은 더 낮은 수준을 기본으로 쓴다(3.3절). READ UNCOMMITTED에 대해 MySQL 문서는 정확한 일관성보다 락 부담을 줄이는 것이 중요한 대량 보고서 같은 경우에나 쓸 만하다고 소개한다. Dirty Read 위험 때문에 일반 서비스에서는 쓰지 않는다.

### 3.2 격리 수준 확인하고 바꾸기

격리 수준은 서버 전체, 세션, 트랜잭션 하나 단위로 정할 수 있다. 먼저 MySQL이다.

```sql
SELECT @@transaction_isolation;                          -- REPEATABLE-READ (기본값)
SET SESSION TRANSACTION ISOLATION LEVEL READ COMMITTED;  -- 이 세션의 다음 트랜잭션부터
SET TRANSACTION ISOLATION LEVEL SERIALIZABLE;            -- 바로 다음 트랜잭션 하나만
SET GLOBAL TRANSACTION ISOLATION LEVEL READ COMMITTED;   -- 새로 연결하는 세션부터
```

- `SESSION`: 지금 세션에서 이후에 시작하는 트랜잭션에 적용된다. 진행 중인 트랜잭션은 바뀌지 않는다.
- 키워드 없음: 바로 다음 트랜잭션 하나에만 적용된다. 트랜잭션 도중에는 쓸 수 없다(`ERROR 1568 (25001): Transaction characteristics can't be changed while a transaction is in progress`).
- `GLOBAL`: 이후에 새로 연결하는 세션에 적용된다. 이미 연결된 세션은 바뀌지 않는다.

PostgreSQL은 트랜잭션을 열면서 정하는 방식을 많이 쓴다.

```sql
SHOW transaction_isolation;                              -- read committed (기본값)
BEGIN ISOLATION LEVEL REPEATABLE READ;                   -- 이 트랜잭션만
-- 또는 BEGIN; 다음에 SET TRANSACTION ISOLATION LEVEL REPEATABLE READ;
SET default_transaction_isolation = 'repeatable read';  -- 이 세션의 기본값
```

PostgreSQL에서 `SET TRANSACTION`은 트랜잭션의 첫 SELECT, INSERT, UPDATE, DELETE 같은 문장보다 먼저 실행해야 한다. 그 뒤에는 격리 수준을 바꿀 수 없다.

자바 애플리케이션에서는 JDBC(자바의 데이터베이스 연결 표준 API)나 Spring으로 이렇게 지정한다.

```java
// JDBC: 커넥션 단위
con.setTransactionIsolation(Connection.TRANSACTION_READ_COMMITTED);

// Spring: 메서드 단위. 지정하지 않으면(Isolation.DEFAULT) DB 기본값을 쓴다
@Transactional(isolation = Isolation.READ_COMMITTED)
public void placeOrder(...) { ... }
```

커넥션 풀 HikariCP의 `transactionIsolation` 설정도 있다. 지정하지 않으면 JDBC 드라이버의 기본값, 곧 DB의 기본 격리 수준을 쓴다.

### 3.3 DBMS별 기본값과 실제 동작

이름은 표준을 따르지만 구현은 DBMS마다 다르다. 이 장의 실험 결과를 모으면 다음과 같다.

| 항목 | MySQL 8.4 (InnoDB) | PostgreSQL 18 |
|---|---|---|
| 기본 격리 수준 | REPEATABLE READ | READ COMMITTED |
| READ UNCOMMITTED | 커밋 전 값을 읽는다(실험에서 0) | READ COMMITTED처럼 동작한다(실험에서 10000) |
| REPEATABLE READ의 일반 SELECT | 첫 읽기 때의 스냅샷을 읽는다. 팬텀 행이 보이지 않는다 | 첫 문장 때의 스냅샷을 읽는다. 팬텀 행이 보이지 않는다 |
| REPEATABLE READ에서 남이 커밋한 행을 고치면 | 커밋된 최신 값 위에 그대로 고친다(7.1절의 Lost Update) | `could not serialize access due to concurrent update` 오류로 실패한다 |
| SERIALIZABLE | 일반 SELECT에 공유 락을 건다. 기다리거나 데드락(교착 상태)이 난다 | 기다리지 않고, 충돌이 의심되면 오류로 실패시킨다 |

Oracle은 READ COMMITTED가 기본이고, READ COMMITTED와 SERIALIZABLE, 그리고 읽기 전용(READ ONLY) 모드만 제공한다. Dirty Read는 어떤 경우에도 허용하지 않는다.

## 4. 같은 값을 다시 읽게 하는 두 방법: 락과 스냅샷

이 절에서는 데이터베이스가 Non-Repeatable Read와 Phantom Read를 막는 두 가지 방법을 본다. 이 차이를 알면 2절의 실험 결과와 5절의 예외가 모두 설명된다.

### 4.1 락 방식과 스냅샷 방식

<strong>락 방식.</strong> 트랜잭션이 읽은 행에 공유 락(S 락)을 걸고 트랜잭션이 끝날 때까지 쥐고 있다. 그동안 다른 트랜잭션은 그 행을 고치지 못하고 기다린다. 아직 없는 행까지 막으려면 범위를 잠그는 갭 락도 건다. 확실하지만 읽기와 쓰기가 서로를 기다리게 만든다.

<strong>스냅샷 방식.</strong> 트랜잭션이 읽을 때 "그 순간까지 커밋된 데이터"의 사진을 정하고, 끝까지 그 사진을 읽는다. 다른 트랜잭션이 행을 고치고 커밋해도, 데이터베이스는 고치기 전 버전을 남겨 두었다가 보여 준다. MySQL은 [18장](/study/database/18-transaction-acid) 5절의 언두 로그로, PostgreSQL은 테이블에 그대로 둔 옛 버전 행으로 보여 준다. 행의 여러 버전을 함께 두고 트랜잭션마다 맞는 버전을 보여 주는 이 방식을 MVCC(Multi-Version Concurrency Control, 다중 버전 동시성 제어)라 한다. 읽기는 락을 걸지 않으므로 읽기와 쓰기가 서로를 막지 않는다.

MySQL(InnoDB)과 PostgreSQL은 일반 SELECT에 스냅샷 방식을 쓴다. MVCC가 옛 버전을 어떻게 만들고 보관하는지는 [20장](/study/database/20-lock-mvcc)에서 다룬다.

### 4.2 READ COMMITTED와 REPEATABLE READ의 차이: 사진을 언제 찍나

스냅샷 방식에서 두 격리 수준의 차이는 사진을 언제 새로 찍느냐 하나다.

| 격리 수준 | 스냅샷을 만드는 때 | 결과 |
|---|---|---|
| READ COMMITTED | SELECT 문장을 실행할 때마다 새로 | 문장마다 그때까지 커밋된 최신 값을 본다 |
| REPEATABLE READ | 트랜잭션의 첫 읽기(PostgreSQL은 첫 문장) 때 한 번 | 트랜잭션 내내 같은 사진을 본다 |

그래서 2.2절과 2.3절의 실험에서 READ COMMITTED는 B가 커밋한 새 값과 새 행을 두 번째 읽기에서 보았고, REPEATABLE READ는 보지 않았다.

<strong>사진을 찍는 정확한 순간 (심화).</strong> REPEATABLE READ의 스냅샷은 트랜잭션을 연 순간이 아니라 처음 읽는 순간에 만들어진다. 트랜잭션을 열기만 하고 아무것도 읽지 않은 채 기다리는 동안 세션 B가 가격을 15000으로 바꾸고 커밋했다. 그 뒤 세션 A가 처음으로 가격을 읽었다.

| DBMS | 트랜잭션을 연 방법 | 처음 읽은 가격 |
|---|---|---|
| MySQL | `START TRANSACTION` | 15000 |
| MySQL | `START TRANSACTION WITH CONSISTENT SNAPSHOT` | 10000 |
| PostgreSQL | `BEGIN ISOLATION LEVEL REPEATABLE READ` | 15000 |

MySQL은 트랜잭션의 첫 일관된 읽기 때, PostgreSQL은 첫 문장(트랜잭션 제어 문장 제외) 때 스냅샷을 만든다. MySQL에서 트랜잭션을 여는 순간에 스냅샷을 잡고 싶으면 `START TRANSACTION WITH CONSISTENT SNAPSHOT`을 쓴다. 이 옵션은 REPEATABLE READ에서만 뜻이 있고, 다른 격리 수준에서는 무시된다. PostgreSQL 실험에서는 SQL 문장 대신 psql의 셸 명령(`\! sleep 2`)으로 기다렸다. `SELECT pg_sleep(2)`로 기다리면 그 문장이 첫 문장이 되어 거기서 스냅샷이 잡히고, 처음 읽은 가격이 10000이 된다.

## 5. MySQL(InnoDB)의 REPEATABLE READ에서 Phantom Read는 생기는가

이 절은 면접 단골 질문을 정확하게 정리한다. 짧은 답은 "일반 SELECT로만 읽으면 생기지 않지만, 잠금 읽기나 UPDATE를 섞으면 팬텀처럼 보이는 경우가 있다"이다. 옛 교재에 흔한 "InnoDB는 MVCC로 Phantom Read를 막는다"는 일반 SELECT에 대해서만 맞는 말이다.

### 5.1 일반 SELECT: 스냅샷이라 보이지 않는다

InnoDB에서 락을 걸지 않는 일반 SELECT를 일관된 읽기(consistent read)라 한다. REPEATABLE READ에서 일관된 읽기는 모두 그 트랜잭션의 첫 읽기 때 만든 스냅샷을 읽는다. 다른 트랜잭션이 새 행을 넣고 커밋해도 스냅샷에는 없으므로 보이지 않는다. 2.3절의 실험(MySQL, REPEATABLE READ: 3건, 3건)이 이 경우다.

### 5.2 잠금 읽기와 UPDATE·DELETE: 넥스트 키 락으로 막는다

`SELECT ... FOR UPDATE`, `SELECT ... FOR SHARE` 같은 잠금 읽기와 UPDATE, DELETE는 스냅샷을 읽지 않는다. 고치거나 잠그려면 지금 실제로 있는 최신 행을 다뤄야 하기 때문이다. MySQL 문서도 최신 상태를 보려면 READ COMMITTED나 잠금 읽기를 쓰라고 안내한다.

최신 행을 읽으면 새로 들어온 행도 보이므로, InnoDB는 다른 방법으로 팬텀을 막는다. REPEATABLE READ의 잠금 읽기, UPDATE, DELETE는 훑은 인덱스 범위에 넥스트 키 락(경우에 따라 갭 락만)을 건다. 넥스트 키 락은 인덱스 레코드 락과 그 레코드 바로 앞 틈의 갭 락을 합친 것이다. 틈이 잠겨 있으니 다른 트랜잭션은 그 범위에 새 행을 넣지 못하고 기다린다. 유니크 인덱스로 한 행만 정확히 찾는 조건이면 그 행만 잠그고 틈은 잠그지 않는다.

<strong>실험.</strong> 세션 A가 대기 주문을 `FOR UPDATE`로 읽고 5초 동안 트랜잭션을 열어 둔다. 그 사이 세션 B가 배송 완료 주문 하나와 대기 주문 하나를 차례로 넣는다. 실험이 빨리 끝나도록 세션 B의 락 대기 시간을 2초로 줄였다(`SET SESSION innodb_lock_wait_timeout = 2`, 기본값은 50초).

```sql
-- 세션 A
START TRANSACTION;
SELECT id FROM orders WHERE status = 'PENDING' FOR UPDATE;   -- 1, 3, 4를 잠근다
SELECT SLEEP(5);
SELECT id FROM orders WHERE status = 'PENDING' FOR UPDATE;   -- 다시 읽기
COMMIT;

-- 세션 B (1초 뒤 시작)
SET SESSION innodb_lock_wait_timeout = 2;
INSERT INTO orders (status) VALUES ('SHIPPED');
INSERT INTO orders (status) VALUES ('PENDING');
```

| 세션 A의 격리 수준 | B의 SHIPPED INSERT | B의 PENDING INSERT | A가 다시 읽은 대기 주문 |
|---|---|---|---|
| REPEATABLE READ | 바로 성공 | 2초 기다린 뒤 `ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction` | 1, 3, 4 |
| READ COMMITTED | 바로 성공 | 바로 성공(id 7) | 1, 3, 4, 7 |

REPEATABLE READ에서는 'PENDING' 범위의 틈이 잠겨 새 대기 주문이 들어오지 못했고, A가 다시 읽어도 팬텀 행이 없다. 다른 범위인 'SHIPPED' 행은 바로 들어갔다. 테이블 전체가 아니라 인덱스로 훑은 범위만 잠근다는 뜻이다(어느 틈까지 잠기는지는 인덱스와 데이터에 따라 다르다. 20장). READ COMMITTED는 갭 락을 쓰지 않으므로(외래 키 검사와 중복 키 검사 때만 쓴다) 새 행이 바로 들어왔고, 잠금 읽기에서도 팬텀 행(7)이 보였다.

### 5.3 섞으면 팬텀처럼 보인다

일반 SELECT는 스냅샷을, 잠금 읽기와 UPDATE는 최신 행을 본다. 한 트랜잭션에서 둘을 섞으면, 일반 SELECT로 본 세계와 UPDATE가 고치는 세계가 달라진다.

<strong>실험.</strong> 세션 A(REPEATABLE READ)가 대기 주문을 일반 SELECT로 세는 사이, 세션 B가 대기 주문 하나를 넣고 커밋한다. 이어서 A가 잠금 읽기를 하고, 대기 주문을 모두 처리 중으로 바꾼 뒤 다시 센다.

```sql
-- 세션 A (REPEATABLE READ)
START TRANSACTION;
SELECT COUNT(*) FROM orders WHERE status = 'PENDING';            -- ①
SELECT SLEEP(2);                                                 -- 이 사이 B가 INSERT, 커밋
SELECT COUNT(*) FROM orders WHERE status = 'PENDING';            -- ②
SELECT id, status FROM orders WHERE status = 'PENDING' FOR UPDATE;  -- ③
UPDATE orders SET status = 'PROCESSING' WHERE status = 'PENDING';   -- ④
SELECT COUNT(*) FROM orders WHERE status = 'PROCESSING';         -- ⑤
ROLLBACK;
```

| 단계 | 읽는 방식 | 결과 |
|---|---|---|
| ① 일반 SELECT | 스냅샷 | 3건 (1, 3, 4) |
| ② 일반 SELECT (B가 id 6을 넣고 커밋한 뒤) | 스냅샷 | 3건 (1, 3, 4) |
| ③ SELECT ... FOR UPDATE | 최신 행 | 4건 (1, 3, 4, 6) |
| ④ UPDATE | 최신 행 | 4행 변경 |
| ⑤ 일반 SELECT | 스냅샷 + 자기가 고친 행 | 4건 (1, 3, 4, 6) |

![InnoDB REPEATABLE READ에서 일반 SELECT는 스냅샷이라 3건을 보지만, 잠금 읽기와 UPDATE는 최신 행 4건을 다루고, 그 뒤 일반 SELECT에도 6이 보인다](/images/study-database/19-innodb-rr-mixed-light.png)
![InnoDB REPEATABLE READ에서 일반 SELECT는 스냅샷이라 3건을 보지만, 잠금 읽기와 UPDATE는 최신 행 4건을 다루고, 그 뒤 일반 SELECT에도 6이 보인다](/images/study-database/19-innodb-rr-mixed-dark.png)

②까지는 스냅샷 덕분에 팬텀 행이 보이지 않았다. ③의 잠금 읽기는 최신 행이라 6이 보였고, ④의 UPDATE는 A가 본 적 없는 6까지 4행을 고쳤다. 트랜잭션은 자기가 고친 행을 볼 수 있으므로 ⑤의 일반 SELECT에도 6이 나타난다. A의 입장에서는 같은 트랜잭션 안에서 대기 주문이 3건이었다가 4건이 된 셈이다.

MySQL 문서는 이 상황을 두고, REPEATABLE READ 트랜잭션 하나에서 잠금 문장(UPDATE, INSERT, DELETE, `SELECT ... FOR ...`)과 일반 SELECT를 섞지 말라고 권한다. 그런 경우 보통 원하는 것은 SERIALIZABLE이라는 설명이다. 실무에서는 처리할 대상을 처음부터 `FOR UPDATE`로 읽어 잠그거나, UPDATE가 바꾼 행 수를 확인하는 식으로 대응한다.

### 5.4 PostgreSQL의 REPEATABLE READ: 스냅샷 격리

PostgreSQL의 REPEATABLE READ는 스냅샷 격리(Snapshot Isolation)라는 방식으로 구현돼 있다. 잠금 읽기와 UPDATE도 스냅샷을 기준으로 대상을 찾으므로, 남이 새로 넣은 행은 끝까지 보이지 않는다. 표준이 허용한 Phantom Read가 PostgreSQL의 REPEATABLE READ에서는 생기지 않는다.

대신 다른 규칙이 있다. REPEATABLE READ 트랜잭션은 자기가 시작한 뒤 다른 트랜잭션이 고친 행을 고치거나 잠글 수 없다. 그런 행을 UPDATE, DELETE, `SELECT ... FOR UPDATE`하려 하면 상대가 커밋한 경우 `ERROR: could not serialize access due to concurrent update`로 트랜잭션이 실패한다. 실험은 7.1절에 있다. 애플리케이션은 이 오류를 받으면 트랜잭션을 처음부터 다시 실행해야 한다.

## 6. SERIALIZABLE은 어떻게 동작하는가

이 절에서는 가장 엄격한 수준인 SERIALIZABLE이 실제로 어떻게 구현되는지 본다. 목표는 같다. 동시에 실행한 결과가 트랜잭션들을 어떤 순서로 하나씩 실행한 결과와 같아야 한다. 방법은 DBMS마다 다르다.

### 6.1 MySQL(InnoDB): 일반 SELECT에도 공유 락을 건다

InnoDB의 SERIALIZABLE은 REPEATABLE READ와 같되, 자동 커밋이 꺼진 트랜잭션 안의 일반 SELECT를 모두 `SELECT ... FOR SHARE`로 바꿔 실행한다. 읽은 행에 공유 락이 걸리므로 다른 트랜잭션은 그 행을 고치려면 기다려야 한다. 자동 커밋 상태의 SELECT는 그 자체로 끝나는 트랜잭션이라 락 없이 일관된 읽기로 처리한다.

<strong>실험.</strong> 세션 A가 트랜잭션 안에서 가격을 일반 SELECT로 읽고 4초 동안 열어 둔다. 세션 B가 1초 뒤 그 행의 가격을 바꾸려 한다(락 대기 시간 2초).

| 세션 A의 격리 수준 | 세션 B의 UPDATE |
|---|---|
| REPEATABLE READ | 바로 성공 |
| SERIALIZABLE | 2초 기다린 뒤 `ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction` |

같은 SELECT라도 SERIALIZABLE에서는 쓰기를 막는다. 서로의 공유 락을 기다리는 일이 생기면 데드락이 되고, InnoDB는 한쪽을 롤백한다(7.2절의 실험). MySQL 문서는 SERIALIZABLE을 XA 트랜잭션(여러 데이터베이스에 걸친 분산 트랜잭션, [24장](/study/database/24-distributed-db))이나 동시성·데드락 문제를 조사할 때처럼 특수한 경우에 주로 쓴다고 설명한다.

### 6.2 PostgreSQL: 기다리지 않고 충돌을 감지한다 (SSI)

PostgreSQL의 SERIALIZABLE은 SSI(Serializable Snapshot Isolation, 직렬화 가능 스냅샷 격리)로 구현돼 있다. REPEATABLE READ처럼 스냅샷으로 읽고, 여기에 "이 트랜잭션이 무엇을 읽었는지"를 추적하는 술어 락(predicate lock)을 더한다. 이름은 락이지만 다른 트랜잭션을 기다리게 하지 않고 데드락도 만들지 않는다. 기록만 해 두었다가, 동시에 실행된 트랜잭션들의 읽기와 쓰기가 어떤 순서로도 직렬 실행과 맞출 수 없게 얽히면 한쪽을 실패시킨다.

```
ERROR:  could not serialize access due to read/write dependencies among transactions
```

### 6.3 SERIALIZABLE을 쓰면 재시도는 필수다

두 구현 모두 일부 트랜잭션을 실패시키는 방식으로 직렬 가능성을 지킨다. MySQL은 락 대기 시간 초과나 데드락으로, PostgreSQL은 직렬화 오류로 실패시킨다. PostgreSQL의 직렬화 오류는 항상 SQLSTATE(SQL 표준의 다섯 자리 오류 코드) `40001`이고, MySQL의 데드락 오류도 SQLSTATE `40001`이다. 애플리케이션은 이 오류를 받으면 트랜잭션 전체를 처음부터 다시 실행해야 한다. 재시도 없이 SERIALIZABLE만 켜면 사용자에게 오류가 그대로 보인다.

## 7. 표준 밖의 이상 현상: Lost Update와 Write Skew (심화)

::: info 처음 읽는다면
이 절은 표준의 세 이상 현상 말고도 실무에서 자주 문제가 되는 두 현상을 보는 세부다. 처음에는 건너뛰고 8절로 가도 된다. 다만 Lost Update는 면접에 자주 나온다.
:::

SQL 표준의 세 이상 현상은 "읽기"에서 생기는 문제다. 실무에서는 "읽은 값을 바탕으로 쓰기"에서 생기는 문제가 더 자주 사고를 낸다.

### 7.1 Lost Update(갱신 손실)

Lost Update는 두 트랜잭션이 같은 값을 읽고 각자 계산해서 덮어써, 먼저 쓴 쪽의 변경이 사라지는 현상이다. 재고 차감, 포인트 적립, 조회수 증가처럼 "읽고, 계산하고, 쓰는" 코드에서 생긴다.

![Lost Update: 두 세션이 재고 10을 읽고 각자 9를 써서, 두 개가 팔렸는데 최종 재고가 9가 된다](/images/study-database/19-lost-update-light.png)
![Lost Update: 두 세션이 재고 10을 읽고 각자 9를 써서, 두 개가 팔렸는데 최종 재고가 9가 된다](/images/study-database/19-lost-update-dark.png)

<strong>실험.</strong> 세션 A와 B가 1초 간격으로 재고(10)를 읽고, 애플리케이션이 계산한 값 9를 쓰고 커밋한다.

```sql
-- 세션 A와 세션 B가 같은 순서로 실행한다 (B는 1초 늦게 시작)
START TRANSACTION;
SELECT stock FROM products WHERE id = 1;       -- 10
SELECT SLEEP(2);
UPDATE products SET stock = 9 WHERE id = 1;    -- 애플리케이션이 10 - 1 = 9를 계산해 넣는다
COMMIT;
```

| DBMS와 격리 수준 | 세션 B의 UPDATE | 최종 재고 |
|---|---|---|
| MySQL, READ COMMITTED | 성공 | 9 (Lost Update) |
| MySQL, REPEATABLE READ | 성공 | 9 (Lost Update) |
| PostgreSQL, READ COMMITTED | 성공 | 9 (Lost Update) |
| PostgreSQL, REPEATABLE READ | `ERROR: could not serialize access due to concurrent update` | 9 (B가 실패해 재시도해야 한다) |

두 개가 팔렸으니 재고는 8이어야 한다. MySQL은 REPEATABLE READ에서도 Lost Update를 막지 않는다. B의 UPDATE는 최신 행(A가 커밋한 9)을 고치는데, 쓰는 값 9는 B가 A의 커밋 전에 읽어 둔 10으로 계산한 것이기 때문이다. PostgreSQL의 REPEATABLE READ는 5.4절의 규칙대로 B를 실패시켜 막는다.

<strong>막는 방법.</strong>

| 방법 | 어떻게 | 실험 결과와 참고 |
|---|---|---|
| DB 안에서 계산하기 | `UPDATE products SET stock = stock - 1 WHERE id = 1` | MySQL REPEATABLE READ에서 두 세션이 각자 이 문장을 실행하게 바꾸자, B의 UPDATE가 A의 커밋까지 기다렸다가 A가 남긴 9에서 1을 빼 최종 재고가 8이 됐다 |
| 비관적 락 | 읽을 때 `SELECT ... FOR UPDATE`로 잠근다 | 다른 트랜잭션은 A가 끝날 때까지 기다린다([21장](/study/database/21-optimistic-pessimistic-lock)) |
| 낙관적 락 | `version` 컬럼을 두고, 읽을 때 본 version과 같을 때만 고친다(`... WHERE id = 1 AND version = 1`) | 바뀐 행이 0개면 누군가 먼저 고친 것이니 다시 시도한다([21장](/study/database/21-optimistic-pessimistic-lock)) |
| 격리 수준 높이기 | PostgreSQL REPEATABLE READ 이상, SERIALIZABLE | 실패한 트랜잭션을 재시도하는 코드가 필요하다 |

카운터 컬럼을 `count = count + 1`로 고치는 실전 예는 [DB 성능 최적화 6장](/study/db-optimization/06-denormalization)에도 나온다.

### 7.2 Write Skew(쓰기 스큐)

Write Skew는 두 트랜잭션이 같은 조건을 읽고, 각자 서로 다른 행을 고쳐서 둘이 함께 지켜야 할 규칙이 깨지는 현상이다. 같은 행을 고치지 않으므로 Lost Update보다 알아채기 어렵다.

병원에 "당직 의사는 최소 한 명"이라는 규칙이 있다. 당직인 alice와 bob이 동시에 당직을 빼 달라고 요청한다. 두 트랜잭션은 각자 "당직이 2명이니 나 하나 빠져도 된다"고 확인하고, 자기 행만 고친다.

```sql
-- 세션 A (alice). 세션 B는 'bob'으로 같은 일을 0.5초 늦게 한다
CREATE TABLE doctors (name VARCHAR(10) PRIMARY KEY, on_call BOOLEAN NOT NULL);
-- ('alice', true), ('bob', true)
START TRANSACTION;
SELECT COUNT(*) FROM doctors WHERE on_call;                   -- 2
UPDATE doctors SET on_call = false WHERE name = 'alice';
COMMIT;
```

| DBMS와 격리 수준 | 결과 | 최종 당직 인원 |
|---|---|---|
| PostgreSQL, REPEATABLE READ | 둘 다 커밋 성공 | 0명 (규칙 깨짐) |
| PostgreSQL, SERIALIZABLE | B의 COMMIT이 `could not serialize access due to read/write dependencies among transactions`로 실패 | 1명 (bob) |
| MySQL, REPEATABLE READ | 둘 다 커밋 성공 | 0명 (규칙 깨짐) |
| MySQL, SERIALIZABLE | B의 UPDATE가 `ERROR 1213 (40001): Deadlock found when trying to get lock`으로 롤백 | 1명 (bob) |

REPEATABLE READ는 두 DBMS 모두 Write Skew를 막지 못했다. 각자 스냅샷에서 "2명"을 읽었고, 서로 다른 행을 고쳤으므로 쓰기 충돌도 없기 때문이다. SERIALIZABLE에서는 PostgreSQL이 SSI로 의존 관계를 찾아 B를 실패시켰고, MySQL은 두 트랜잭션이 SELECT로 건 공유 락 때문에 서로의 UPDATE가 막혀 데드락이 났고, InnoDB가 B를 롤백했다.

SERIALIZABLE을 쓰지 않고 막으려면, 규칙 판단에 쓰는 행을 모두 `SELECT ... FOR UPDATE`로 잠그고 읽는다(여기서는 당직인 행 전체). MySQL REPEATABLE READ에서 두 세션의 첫 SELECT를 `SELECT COUNT(*) FROM doctors WHERE on_call FOR UPDATE`로 바꾸자, 뒤에 온 B는 A가 커밋할 때까지 기다렸다가 바뀐 인원 1명을 읽었다. 애플리케이션은 이 값을 보고 bob의 당직 해제를 거절하면 된다.

## 8. 격리 수준 고르기

이 절에서는 지금까지의 내용을 실무 판단으로 정리한다.

1. 쓰는 DBMS의 기본값을 안다. MySQL(InnoDB)은 REPEATABLE READ, PostgreSQL과 Oracle은 READ COMMITTED다. 대부분의 서비스는 기본값으로 운영한다.
2. 격리 수준을 통째로 올리기보다, 위험한 곳만 콕 집어 막는다. 재고와 잔액은 원자적 UPDATE(`stock = stock - 1`)나 `SELECT ... FOR UPDATE`로, 동시 수정이 드문 데이터는 낙관적 락으로, 중복 생성은 유니크 제약으로 막는다.
3. 한 트랜잭션에서 같은 값을 여러 번 읽는다면 READ COMMITTED에서 값이 바뀔 수 있음을 기억한다. 필요하면 한 번만 읽어 변수에 두거나, 그 트랜잭션만 REPEATABLE READ로 연다.
4. MySQL을 READ COMMITTED로 바꾸면 갭 락을 거의 쓰지 않아 락 대기와 데드락이 줄 수 있다. 대신 Non-Repeatable Read와 Phantom Read를 감수해야 한다.
5. SERIALIZABLE은 Write Skew처럼 다른 방법으로 막기 어려운 규칙이 있을 때 쓰고, 반드시 재시도 로직과 함께 쓴다.
6. READ UNCOMMITTED는 쓰지 않는다.

::: tip 핵심 정리
- 동시에 실행되는 트랜잭션 사이에서는 Dirty Read(커밋 전 값 읽기), Non-Repeatable Read(같은 행의 값이 바뀜), Phantom Read(없던 행이 나타남)가 생길 수 있다.
- 격리 수준은 READ UNCOMMITTED < READ COMMITTED < REPEATABLE READ < SERIALIZABLE 순으로 높아지며, 높을수록 이상 현상은 줄고 성능 비용은 커진다.
- 기본값은 MySQL(InnoDB) REPEATABLE READ, PostgreSQL과 Oracle READ COMMITTED다. PostgreSQL의 READ UNCOMMITTED는 READ COMMITTED처럼 동작한다.
- MySQL과 PostgreSQL은 일반 SELECT를 스냅샷(MVCC)으로 읽는다. READ COMMITTED는 문장마다, REPEATABLE READ는 첫 읽기 때 스냅샷을 만든다.
- InnoDB의 REPEATABLE READ는 일반 SELECT에서는 스냅샷으로, 잠금 읽기와 UPDATE·DELETE에서는 넥스트 키 락으로 팬텀을 막지만, 둘을 섞으면 팬텀처럼 보일 수 있다.
- Lost Update와 Write Skew는 REPEATABLE READ로도 막지 못하는 경우가 있다. 원자적 UPDATE, 잠금 읽기, 낙관적 락, SERIALIZABLE과 재시도로 막는다.
:::

## 다음 챕터

- 다음: [20장 동시성 제어: 락, MVCC, 데드락](/study/database/20-lock-mvcc)
