---
title: "직렬화와 쓰기 스큐"
description: "당직 두 사람이 같은 때에 빠져 온실이 비는 일을 만들어 보고, 차례로 한 것과 같은지 화살표로 따진다. SERIALIZABLE에서 MySQL과 PostgreSQL이 내는 오류를 받아 처음부터 다시 하는 코드를 쓴다."
date: 2026-12-24
tags: [데이터베이스, 트랜잭션, 격리 수준, 직렬 가능성, 쓰기 스큐]
prev: /study/database/50-deadlock
next: /study/database/52-stock-concurrency
---

# 직렬화와 쓰기 스큐

## 면접 질문

::: details Q1. (기본) 쓰기 스큐란 무엇이고, 갱신 손실과 무엇이 다른가?
두 트랜잭션이 같은 것을 읽고 판단한 다음 저마다 다른 행을 고쳐서, 함께 지켜야 할 규칙이 깨지는 일이다. 당직이 둘인 것을 함께 확인하고 저마다 자기를 빼면 당직이 0명이 되는 것이 대표적인 예다.

갱신 손실은 같은 행을 함께 고쳐서 한쪽의 변경이 사라지는 일이다. 쓰기 스큐에서는 고친 행이 서로 달라 락이 부딪히지 않고, 사라진 변경도 없다. 그래서 REPEATABLE READ에서도 오류 없이 지나가고 알아채기가 더 어렵다.
:::

::: details Q2. (기본) 직렬 가능하다는 것은 무슨 뜻인가?
트랜잭션들을 섞어 돌린 결과가, 하나씩 차례로 돌린 어느 한 경우와 같다는 뜻이다. 꼭 어느 차례여야 한다고 정해 두지는 않는다.

같은 행을 두고 누가 먼저였어야 하는지를 화살표로 그어 보면 가려낼 수 있다. 화살표가 고리를 이루지 않으면 직렬 가능하다. 고리가 있으면 그 화살표를 모두 지키는 차례가 없다. 격리 수준 SERIALIZABLE이 약속하는 것이 이 성질이다.
:::

::: details Q3. (기본) SERIALIZABLE에서 MySQL과 PostgreSQL은 어떻게 다르게 움직이는가?
MySQL은 잠가서 지키고, PostgreSQL은 지켜보다가 되돌린다.

MySQL은 트랜잭션 안의 보통 SELECT에도 공유 락을 건다. 읽은 행을 남이 고치려면 기다려야 하고, 서로 기다리게 되면 1213 오류로 한쪽이 되돌아간다. PostgreSQL은 스냅샷으로 읽으면서 무엇을 읽었는지만 적어 둔다. 아무도 기다리지 않지만, 차례로 한 것과 어긋날 수 있으면 커밋하는 순간에라도 40001 오류로 되돌린다. 어느 쪽이든 다시 시도하는 코드가 있어야 한다.
:::

::: details Q4. (기본) 직렬화 오류나 데드락을 받아 다시 시도하는 코드에서 지킬 것은?
`BEGIN`부터, 읽고 판단하는 코드까지 통째로 다시 한다. 앞에서 읽은 값을 들고 쓰기만 다시 하면 낡은 판단을 되풀이한다.

커밋도 실패할 수 있으니 커밋까지 감싼다. 다시 하면 나아질 오류(40001, 40P01, MySQL의 1205)만 골라 세 번쯤, 조금씩 다르게 쉬면서 한다. 그래도 안 되면 손님에게 알린다. 문자 보내기처럼 되돌릴 수 없는 일은 성공한 다음에 한다.
:::

::: details Q5. (심화) SERIALIZABLE을 쓰지 않고 쓰기 스큐를 막으려면?
판단에 쓴 행을 `FOR UPDATE`로 잠그며 읽는다. 당직이라면 내 행만이 아니라 당직인 사람의 행을 모두 잠근다. 나중에 온 쪽은 기다렸다가 바뀐 인원을 보고 판단한다.

없는 것을 확인하고 넣는 일이라면 잠글 행이 없다. 이때는 이미 있는 부모의 행을 잠그거나 UNIQUE로 막는다. 읽는 것이 여러 테이블에 흩어져 있어 무엇을 잠글지 정하기 어려우면 SERIALIZABLE이 낫다.
:::

::: details Q6. (심화) 안전하다면 왜 모든 트랜잭션을 SERIALIZABLE로 돌리지 않는가?
기다림이나 실패가 늘기 때문이다. MySQL에서는 읽기만 하는 보고서도 읽은 행을 잠가 주문을 세운다. PostgreSQL에서는 상관없는 두 트랜잭션도 가끔 되돌아간다. 모든 코드에 다시 시도하는 장치도 있어야 한다.

그래서 기본값을 쓰고 필요한 트랜잭션만 챙긴다. 다만 SERIALIZABLE로 지키기로 했다면 같은 규칙에 기대는 트랜잭션은 모두 올려야 한다. 한쪽만 올리면 두 DBMS 모두 막지 못한다.
:::

::: info 학습 목표
- 트랜잭션이 읽은 행과 고친 행을 견주어 쓰기 스큐가 날 수 있는지 가려낼 수 있다.
- 섞여 돈 스케줄에 화살표를 그어 직렬 가능한지 판단할 수 있다.
- SERIALIZABLE에서 MySQL과 PostgreSQL이 언제, 왜 오류를 내는지 비교할 수 있다.
- 실패한 트랜잭션을 처음부터 다시 하는 코드를 쓸 수 있다.
- 락이나 SERIALIZABLE이 필요한 트랜잭션을 고를 수 있다.
:::

::: tip 시작하기 전에
[48장](/study/database/48-mvcc)의 스냅샷, [49장](/study/database/49-locks)의 공유 락과 2단계 로킹, [50장](/study/database/50-deadlock)의 데드락을 이어서 쓴다.
:::

한겨울 밤의 온실은 비워 둘 수 없다. 온풍기가 멈추면 모종이 얼기 때문이다. 새싹농장은 밤마다 당직을 둘 세우고 규칙을 하나 두었다. 사정이 생기면 앱에서 당직을 빠질 수 있지만, 적어도 한 사람은 남아야 한다.

그런데 어느 날 아침 소라가 당직표를 열어 보니 간밤에 남은 사람이 아무도 없었다. 준호와 도윤이 저녁에 같은 때에 빠지기를 눌렀고, 앱은 두 사람 모두에게 빠져도 된다고 답한 것이다. 온풍기가 밤새 돌아 준 것이 다행이었다. 개발자가 코드를 열어 보았지만 틀린 데가 없었다. 당직이 몇 명인지 세어 보고, 둘 이상일 때만 빼 주고 있었다.

## 1. 저마다 옳은 두 신청

그 저녁을 `practice`에서 되풀이해 보자. 당직표를 작게 하나 만든다.

```sql
CREATE TABLE night_duty (
  name    VARCHAR(20) PRIMARY KEY,
  on_duty BOOLEAN NOT NULL
);

INSERT INTO night_duty (name, on_duty)
VALUES ('준호', TRUE), ('도윤', TRUE);
```

47장처럼 창 둘을 연다. A가 준호의 신청, B가 도윤의 신청이다. 격리 수준은 건드리지 않았으니 둘 다 MySQL의 기본인 REPEATABLE READ다. `on_duty`는 그 자체로 참이나 거짓이라 `WHERE`에 이름만 적으면 당직인 사람이 골라진다.

```text
A> BEGIN;
A> SELECT COUNT(*) FROM night_duty WHERE on_duty;
   -- 2

B> BEGIN;
B> SELECT COUNT(*) FROM night_duty WHERE on_duty;
   -- 2

A> UPDATE night_duty SET on_duty = FALSE WHERE name = '준호';
A> COMMIT;

B> UPDATE night_duty SET on_duty = FALSE WHERE name = '도윤';
B> COMMIT;
B> SELECT COUNT(*) FROM night_duty WHERE on_duty;
   -- 0
```

![준호와 도윤의 신청이 당직 두 명을 함께 확인하고 저마다 자기를 빼서 당직이 0명이 되는 순서](/images/study-database/51-night-duty-light.png)
![준호와 도윤의 신청이 당직 두 명을 함께 확인하고 저마다 자기를 빼서 당직이 0명이 되는 순서](/images/study-database/51-night-duty-dark.png)

기다림도 오류도 없이 둘 다 끝났고, 남은 당직은 0명이다. 지금까지 배운 장치가 왜 하나도 걸리지 않았을까?

먼저 [47장](/study/database/47-isolation-levels)의 세 이상 현상이 하나도 없었다. 커밋하지 않은 값을 읽은 사람도, 같은 것을 두 번 읽어 다른 답을 본 사람도 없다. 락도 부딪히지 않았다. 5번은 준호의 행을, 6번은 도윤의 행을 고쳤으니 서로 기다릴 일이 없다. 4번에서 B가 본 2명은 스냅샷에 담긴 맞는 값이고, 그 순간에는 정말 둘이 당직이었다.

저마다는 옳았는데 함께 돌자 틀렸다. 이렇게 두 트랜잭션이 같은 것을 읽고 판단한 다음 서로 다른 행을 고쳐서, 함께 지켜야 할 규칙이 깨지는 일을 **쓰기 스큐**(Write Skew)라고 한다. 같은 행을 함께 고치다가 한쪽의 변경이 사라지는 일은 갱신 손실이라고 따로 부르고, [52장](/study/database/52-stock-concurrency)에서 다룬다.

[10장](/study/database/10-constraints)의 CHECK로 막을 수도 없다. CHECK는 고치는 그 행만 보는데, 이 규칙은 여러 행을 세어 보아야 알 수 있다. PostgreSQL이라고 나을 것도 없었다. 기본값에서도, REPEATABLE READ로 올려도 0명이 되었다.

### 의심할 자리

개발자가 코드를 뒤져 보니 같은 모양이 더 있었다. 하루 다섯 건까지만 받는 상담 신청은 그날의 신청을 세어 보고 한 행을 넣는다. 49장의 첫 주문 쿠폰은 주문이 없는 것을 보고 한 행을 넣는다. 모두 무언가를 읽고, 그 답을 믿고, 읽은 것과는 다른 행을 쓴다.

그러니 코드를 볼 때 물을 것은 하나다. 판단에 쓴 것 가운데 내가 고치지 않는 것이 있는가? 있다면 내가 커밋하기 전에 남이 그것을 바꿀 수 있고, 그 순간 내 판단은 낡은 것이 된다. 준호의 신청에서는 도윤의 행이 그랬다.

다음 실험에 앞서 두 사람을 당직으로 되돌려 둔다. 뒤에서도 실험이 끝날 때마다 이 문장을 한 번씩 돌린다.

```sql
UPDATE night_duty
SET on_duty = TRUE
WHERE name IN ('준호', '도윤');
```

## 2. 차례로 했다면

두 신청이 차례로 들어왔다면 이런 일은 없었다. 준호가 먼저 빠졌다면 도윤은 한 명을 보고 거절당한다. 도윤이 먼저였다면 준호가 거절당한다. 남는 사람은 달라져도 한 명은 남는다.

![차례로 한 두 경우에는 당직이 한 명 남고, 섞여 돈 경우에는 0명이 되는 세 스케줄](/images/study-database/51-three-schedules-light.png)
![차례로 한 두 경우에는 당직이 한 명 남고, 섞여 돈 경우에는 0명이 되는 세 스케줄](/images/study-database/51-three-schedules-dark.png)

그림은 위에서 아래로 시간이 흐른다. 이렇게 여러 트랜잭션의 읽기와 쓰기를 처리한 순서대로 적은 것을 **스케줄**(Schedule)이라고 한다. 왼쪽과 가운데처럼 하나가 끝난 뒤에 다음 것을 시작하면 직렬 스케줄(Serial Schedule), 오른쪽처럼 섞이면 비직렬 스케줄(Non-serial Schedule)이다.

섞이는 것 자체는 나쁘지 않다. 서로 다른 상품을 사는 두 주문은 어떻게 섞어 돌려도 차례로 돌린 것과 결과가 같다. 이렇게 섞였더라도 결과가 어느 직렬 스케줄과 같으면 **직렬 가능**(serializable)하다고 하고, 정보처리기사에서는 이 성질을 직렬 가능성(Serializability)이라고 부른다. 준호가 먼저든 도윤이 먼저든 둘 가운데 하나와 같으면 된다. 당직 0명은 어느 쪽과도 같지 않다. 47장에서 SERIALIZABLE이 약속한다던 것이 바로 이 성질이다.

### 화살표로 확인하기

둘이면 차례가 두 가지뿐이라 결과를 다 견주어 볼 수 있다. 트랜잭션이 열 개만 되어도 차례는 360만 가지가 넘는다. 그래서 결과를 견주는 대신 누가 먼저였어야 하는지를 따진다.

두 트랜잭션이 같은 행을 만졌고 한쪽이라도 고쳤다면 둘의 차례가 정해진다. 준호의 신청은 도윤이 아직 당직인 것을 보았다. 도윤이 빠지기 전이라야 볼 수 있는 모습이니, 차례로 했다면 A가 먼저다. 그런데 도윤의 신청도 준호가 아직 당직인 것을 보았다. 이번에는 B가 먼저여야 한다.

![둘이 서로 빠지기 전의 모습을 보면 화살표가 고리가 되고, B가 바뀐 모습을 보면 A에서 B로 가는 화살표 하나가 되는 그림](/images/study-database/51-who-first-light.png)
![둘이 서로 빠지기 전의 모습을 보면 화살표가 고리가 되고, B가 바뀐 모습을 보면 A에서 B로 가는 화살표 하나가 되는 그림](/images/study-database/51-who-first-dark.png)

먼저인 쪽에서 나중인 쪽으로 화살표를 그은 이런 그림을 선행 그래프(Precedence Graph)라고 한다. 왼쪽은 고리다. 둘 다 상대보다 먼저여야 하는데 그런 차례는 없으니 직렬 가능하지 않다. 오른쪽처럼 고리가 없으면 화살표를 따라 줄을 세울 수 있고, 그 줄이 곧 같은 결과를 내는 차례다. 책에서는 같은 행을 둘이 만지고 한쪽이라도 고치는 것을 충돌(conflict)이라고 한다. 충돌마다 그은 화살표에 고리가 없는 스케줄은 충돌 직렬 가능(Conflict Serializable)하다고 부르고, 그런 스케줄은 반드시 직렬 가능하다.

50장의 대기 그래프와 모양은 닮았지만 화살표의 뜻이 다르다. 그쪽은 지금 누가 누구를 기다리는지를, 이쪽은 차례로 했다면 누가 먼저였어야 하는지를 가리킨다.

### 2단계 로킹이 고리를 막는 까닭

49장에서 모든 트랜잭션이 2단계 로킹을 지키면 하나씩 차례로 돈 것과 같은 결과가 나온다고 했다. 까닭은 화살표의 방향에 있다. 2단계 로킹에서는 필요한 락을 다 모은 다음에야 놓기 시작한다. 그러니 트랜잭션마다 락을 모두 쥔 순간이 한 번씩 있다. 그 순간이 이른 것부터 줄을 세워 보자.

두 트랜잭션 A와 B가 한 행에서 부딪혔고, A가 놓은 락을 B가 이어서 잡았다고 하자. A는 놓기 시작했으니 락을 다 모은 순간이 이미 지났다. B는 이제야 하나를 더 잡았으니 그 순간이 빨라야 지금이다. 그래서 A가 줄의 앞에 서고, 화살표도 A에서 B로 간다. 어느 행에서 부딪히든 화살표는 이렇게 줄의 앞에서 뒤로만 간다. 모두 한쪽으로만 가는 화살표로는 고리를 만들 수 없다.

MySQL과 PostgreSQL도 고칠 때는 이 규칙을 지킨다. 그런데도 당직표가 틀어진 것은 읽기가 규칙 밖에 있었기 때문이다. 보통의 `SELECT`는 스냅샷을 볼 뿐 락을 걸지 않는다. B가 준호의 행을 읽었다는 흔적이 어디에도 없으니, 준호의 행을 고치는 A를 세울 까닭도 없었다. 그렇다면 읽은 것까지 챙기면 된다. SERIALIZABLE이 하는 일이 이것이고, 두 DBMS는 챙기는 방법이 다르다.

## 3. 읽은 것까지 챙기기: SERIALIZABLE

### MySQL은 잠근다

두 창을 모두 SERIALIZABLE로 올리고 같은 일을 다시 한다.

```text
A> SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;
A> BEGIN;
A> SELECT COUNT(*) FROM night_duty WHERE on_duty;
   -- 2

B> SET SESSION TRANSACTION ISOLATION LEVEL SERIALIZABLE;
B> BEGIN;
B> SELECT COUNT(*) FROM night_duty WHERE on_duty;
   -- 2

A> UPDATE night_duty SET on_duty = FALSE WHERE name = '준호';
   -- 답이 오지 않는다

B> UPDATE night_duty SET on_duty = FALSE WHERE name = '도윤';
   -- ERROR 1213 (40001): Deadlock found when trying to get lock; …
```

준호를 빼려던 A가 멈췄고, 이어서 도윤을 빼려던 B는 50장에서 본 데드락 오류를 받았다. B가 되돌아가면서 A의 문장은 끝난다. A를 커밋한 다음 B에서 `BEGIN`부터 다시 해 보면 당직이 이번에는 1명으로 보인다. 도윤은 빠질 수 없고, 규칙은 지켜졌다.

세어 보기만 했는데 왜 멈췄을까? SERIALIZABLE에서 MySQL은 트랜잭션 안의 보통 `SELECT`를 [`FOR SHARE`로 바꿔 돌린다](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html). 두 사람이 당직을 세는 순간 두 행에는 A와 B의 공유 락이 함께 걸렸다. 이제 A가 준호의 행을 고치려면 B의 공유 락이 풀려야 하고, B가 도윤의 행을 고치려면 A의 것이 풀려야 한다. 서로를 기다리니 데드락이다. 2절의 고리가 락을 기다리는 고리로 나타났고, 그래서 50장의 장치에 걸렸다. 확인했으면 두 창을 닫고 새로 열어 격리 수준을 기본값으로 돌려놓는다.

### PostgreSQL은 지켜본다

PostgreSQL에도 같은 테이블을 만들고 두 창에서 따라 한다.

```text
A> BEGIN ISOLATION LEVEL SERIALIZABLE;
A> SELECT COUNT(*) FROM night_duty WHERE on_duty;
   -- 2

B> BEGIN ISOLATION LEVEL SERIALIZABLE;
B> SELECT COUNT(*) FROM night_duty WHERE on_duty;
   -- 2

A> UPDATE night_duty SET on_duty = FALSE WHERE name = '준호';
B> UPDATE night_duty SET on_duty = FALSE WHERE name = '도윤';

A> COMMIT;
B> COMMIT;
   -- ERROR:  could not serialize access due to read/write dependencies among transactions
   -- DETAIL:  Reason code: …
   -- HINT:  The transaction might succeed if retried.
```

기다린 사람은 없다. 두 사람 모두 자기 행을 고치는 데까지 아무 일도 없다가, B가 커밋하려는 순간 거절당했다. 읽기와 쓰기가 얽혀서 차례를 세울 수 없다는 말이다. 이렇게 거절당하는 것을 직렬화 실패(serialization failure)라고 한다.

PostgreSQL은 이 단계에서도 스냅샷으로 읽는다. 대신 [무엇을 읽었는지를 따로 적어 둔다](https://www.postgresql.org/docs/18/transaction-iso.html#XACT-SERIALIZABLE). 이 기록을 술어 락(predicate lock)이라고 부른다. 술어는 `WHERE`에 적는 조건을 이르는 말이다. 이름은 락이지만 아무도 세우지 않는다. 남이 읽은 행을 누군가 고치면 2절의 화살표가 하나 생긴다. 화살표가 고리를 이룰 만한 모양이 되면 하나를 되돌린다. 이 방식의 이름이 직렬 가능 스냅샷 격리(Serializable Snapshot Isolation), 줄여서 SSI다.

![MySQL은 읽은 행을 잠가 A를 세우고 B를 1213으로 되돌리며, PostgreSQL은 세우지 않다가 B의 커밋을 40001로 거절하는 모습](/images/study-database/51-two-ways-light.png)
![MySQL은 읽은 행을 잠가 A를 세우고 B를 1213으로 되돌리며, PostgreSQL은 세우지 않다가 B의 커밋을 40001로 거절하는 모습](/images/study-database/51-two-ways-dark.png)

왼쪽에는 A가 B의 락 앞에 서 있던 시간이 있고, 오른쪽에는 그런 시간이 없다. 그 대신 오른쪽의 B는 맨 끝에 가서야 안 된다는 답을 들었다.

| 견줄 것 | MySQL | PostgreSQL |
|---|---|---|
| 읽은 행을 남이 고치려 하면 | 기다리게 한다 | 그냥 둔다 |
| 되돌리는 때 | 고치는 문장에서 | 커밋할 때나 그 앞에서 |
| 앱이 받는 오류 | 1213 | 40001 |

MySQL은 일찍 알려 주는 대신 세워 두고, PostgreSQL은 세우지 않는 대신 다 해 놓고 거절할 수 있다. 어느 쪽이든 되돌아간 쪽은 처음부터 다시 해야 한다.

### 한쪽만 올리면

준호의 신청만 SERIALIZABLE로 열고 도윤의 것은 기본값에 두면 어떻게 될까? 돌려 보니 두 DBMS 모두 다시 0명이 되었다. 올리지 않은 쪽은 읽은 흔적을 남기지 않으므로, 데이터베이스의 눈에는 화살표가 하나밖에 보이지 않는다.

그러니 같은 규칙에 기대는 트랜잭션은 [모두 올려야 한다](https://www.postgresql.org/docs/18/applevel-consistency.html#SERIALIZABLE-CONSISTENCY). 손님이 쓰는 앱만 올리고 직원이 쓰는 관리자 화면이나 밤에 도는 프로그램을 빠뜨리면, 규칙은 그쪽으로 샌다.

## 4. 다시 시도하기

SERIALIZABLE은 실패를 없애 주지 않는다. 조용히 틀리던 것을 오류로 바꿔 줄 뿐이다. 받아 줄 코드가 없으면 도윤의 화면에는 알 수 없는 영어 문장이 뜬다. 50장에서 말로만 적어 둔 다시 하는 방법을 이제 코드로 옮긴다. [2장](/study/database/02-first-query)에서 본 JDBC로 썼다.

```java
interface Work<T> { T run(Connection con) throws SQLException; }

static <T> T inTransaction(DataSource db, Work<T> work) throws Exception {
  for (int attempt = 1; ; attempt++) {
    try (Connection con = db.getConnection()) {
      con.setAutoCommit(false);
      try {
        T answer = work.run(con);    // 읽고, 판단하고, 고친다
        con.commit();                // 여기서도 실패할 수 있다
        return answer;
      } catch (Exception e) {
        con.rollback();
        if (attempt == 3 || !canRetry(e)) throw e;
      }
    }
    Thread.sleep(50 * attempt + ThreadLocalRandom.current().nextInt(50));
  }
}

static boolean canRetry(Exception e) {
  return e instanceof SQLException s
      && ("40001".equals(s.getSQLState())    // 직렬화 실패, MySQL의 데드락(1213)
       || "40P01".equals(s.getSQLState())    // PostgreSQL의 데드락
       || s.getErrorCode() == 1205);         // MySQL: 락을 기다리다 시간이 다 됨
}
```

`db`는 앱이 데이터베이스 연결을 빌려 오는 창구이고, 빌린 연결은 바깥쪽 `try`가 끝날 때 저절로 돌아간다. `work`가 트랜잭션 안에서 할 일이고, 끝까지 되면 커밋하고 답을 돌려준다. 오류가 나면 롤백한 다음, 다시 해 볼 만한 것이면 잠깐 쉬었다가 새 트랜잭션으로 처음부터 한다. 세 번째에도 안 되면 오류를 그대로 던져, 부른 쪽이 손님에게 알리게 한다.

당직을 빠지는 일은 이 함수에 넘길 조각이 된다. `countOnDuty`와 `leave`는 1절의 두 문장을 보내는 함수다.

```java
String answer = inTransaction(db, con -> {
  con.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
  if (countOnDuty(con) < 2) return "혼자라 빠질 수 없다";
  leave(con, "도윤");
  return "빠졌다";
});
```

두 사람의 신청을 같은 때에 넣고, 무엇을 했는지 한 줄씩 찍게 해 보았다. MySQL에서 나온 글이다.

```text
준호: 당직 2명을 보았다
도윤: 당직 2명을 보았다
도윤: 빠졌다
준호: 되돌아갔다(1213). 처음부터 다시 한다
준호: 당직 1명을 보았다
준호: 혼자라 빠질 수 없다
```

이번에는 준호가 되돌아갔고, 다시 세어 보니 한 명뿐이라 빠지지 못했다. 다시 시도한다는 것은 될 때까지 밀어붙이는 일이 아니다. 그 사이에 달라진 것을 보고 새로 판단하는 일이다. PostgreSQL에서도 1213이 40001로 바뀐 것 말고는 같은 글이 나왔다.

### 빠뜨리기 쉬운 자리

이 코드에는 자리를 옮기면 안 되는 것이 몇 있다. 먼저 당직을 세는 일이 `work` 안에 들어 있다. 앞에서 본 2명을 들고 고치는 문장만 다시 보내면 낡은 판단을 되풀이하게 된다. PostgreSQL의 문서도 [무엇을 고칠지 정하는 코드까지 통째로 다시 하라고](https://www.postgresql.org/docs/18/mvcc-serialization-failure-handling.html) 한다.

`commit`도 `try` 안에 있다. 3절에서 보았듯 PostgreSQL은 커밋하는 순간에 거절하기도 한다. 문장을 보내는 자리만 감싸면 정작 이 오류를 놓친다.

아무 오류나 다시 하지도 않는다. CHECK에 걸린 값은 세 번을 넣어도 걸린다. 다시 하면 나아질 수 있는 것은 남과 부딪혀서 난 오류뿐이다. `40001`은 SQL 표준이 정한 다섯 글자짜리 오류 코드인데, 그래서 PostgreSQL의 직렬화 실패와 MySQL의 1213이 같은 코드를 달고 온다.

`Thread.sleep`은 `try`가 끝난 다음에 있다. 연결을 돌려주고 나서 쉰다는 뜻이다. 연결을 쥔 채 쉬면 다른 손님이 쓸 연결이 그만큼 줄어든다([54장](/study/database/54-connection-pool)). 부딪힌 둘이 똑같이 쉬면 똑같이 다시 부딪히므로 길이는 조금씩 다르게 했다.

Spring에서는 `@Transactional`이 트랜잭션을 열고 닫으니, 다시 하는 코드는 그 메서드의 바깥에 둔다. 안에서 오류를 잡으면 이미 되돌아간 트랜잭션에서 일을 이어 가게 된다. [45장](/study/database/45-transaction-acid)에서 본 대로 다른 클래스에 두어야 부를 때마다 트랜잭션이 새로 열린다. 위의 오류들은 모두 `PessimisticLockingFailureException`이나 그 아래 예외로 바뀌어 올라온다. Spring Framework 7부터는 다시 하는 일을 맡기는 [`@Retryable`](https://docs.spring.io/spring-framework/reference/core/resilience.html)도 들어 있다.

## 5. 어디까지 올릴까

다시 하는 코드까지 갖췄으니 모든 트랜잭션을 SERIALIZABLE로 돌리면 마음이 편할 것 같다. 소라도 그렇게 물었다. 개발자가 고개를 저은 까닭은 두 DBMS가 치르는 비용에 있다.

MySQL에서는 읽는 사람이 쓰는 사람을 세운다. 48장에서 보고서를 `FOR SHARE`로 읽게 했더니 새 주문이 1.9초를 기다렸다. 그냥 `SELECT`로 읽을 때는 0.01초였다. SERIALIZABLE로 올린 보고서는 모두 앞의 것처럼 움직인다. 서로 막지 않으려고 마련한 스냅샷을 스스로 물리는 셈이다.

PostgreSQL에서는 억울한 실패가 생긴다. 토마토 모종을 사는 주문과 고추 모종을 사는 주문을 SERIALIZABLE로 겹쳐 보았다. 서로 부딪힐 것이 없는데도 나중에 커밋한 쪽이 40001을 받았다. 상품이 열 가지뿐이라 PostgreSQL은 인덱스 대신 테이블을 통째로 훑었고, 그러면 [읽었다는 기록이 테이블 전체에 남는다](https://www.postgresql.org/docs/18/transaction-iso.html#XACT-SERIALIZABLE). 고추 모종의 행을 고친 것이 토마토 모종 주문이 읽은 것을 고친 셈이 되었고, 거꾸로도 그랬다.

그래서 격리 수준은 기본값을 그대로 쓰고, 꼭 필요한 트랜잭션만 챙긴다. 어떻게 챙길지는 1절의 물음으로 돌아가면 정해진다. 판단에 쓰는 것과 고치는 것이 어떻게 다른지를 본다.

| 트랜잭션이 하는 일 | 가게의 예 | 고를 것 |
|---|---|---|
| 읽기만 한다 | 결산 보고서 | REPEATABLE READ |
| 읽은 그 행을 고친다 | 재고 빼기 | 조건을 붙인 `UPDATE` |
| 여러 행을 읽고 일부를 고친다 | 당직 빠지기 | 읽을 행을 `FOR UPDATE`로 |
| 없는 것을 보고 넣는다 | 첫 주문 쿠폰 | UNIQUE나 회원의 행 잠그기 |
| 읽을 행을 콕 집기 어렵다 | 여러 테이블을 보는 배정 | SERIALIZABLE과 다시 하기 |

보고서는 47장과 48장에서, 첫 주문 쿠폰은 50장에서 풀었다. 재고는 다음 장의 이야기다. 당직은 셋째 줄이다. 판단에 쓰는 행이 당직인 사람들의 행이라는 것을 알고 있으니, 세기 전에 그 행들을 잠그면 된다.

```sql
SELECT name
FROM night_duty
WHERE on_duty
FOR UPDATE;
```

격리 수준은 기본값에 두고 1절의 `SELECT`만 이것으로 바꿔 보았다. B는 첫 문장에서 기다렸다가, A가 커밋하자 도윤 한 행만 받았다. 한 명뿐이니 빠질 수 없다. 오류도, 다시 하는 일도 없이 끝난다. 수를 세지 않고 이름을 읽은 것은 PostgreSQL이 `COUNT(*)`에 `FOR UPDATE`를 붙이지 못하게 해서다.

판단에 쓸 행을 집어낼 수 있으면 이렇게 잠그는 편이 간단하다. SERIALIZABLE은 그럴 수 없을 때의 도구다. 규칙이 여러 테이블에 걸쳐 있어 하나쯤 빠뜨리기 쉽거나, 아직 없는 행을 지켜야 하는데 대신 잠글 행도 마땅치 않을 때다. 아예 이것을 기본값으로 삼은 제품도 있다. 여러 서버에 데이터를 나눠 두는 CockroachDB가 그렇고, 그 문서도 [앱이 다시 시도할 준비를 해야 한다고](https://docs.cockroachlabs.com/docs/stable/transactions) 적어 두었다.

::: tip 핵심 정리
- 쓰기 스큐는 두 트랜잭션이 같은 것을 읽고 서로 다른 행을 고쳐 규칙이 깨지는 일이다. REPEATABLE READ에서도 오류 없이 지나간다.
- 판단에 쓴 것 가운데 내가 고치지 않는 것이 있으면 의심한다.
- 섞여 돈 결과가 차례로 돈 어느 경우와 같으면 직렬 가능하다. 누가 먼저였어야 하는지 그은 화살표에 고리가 있으면 그렇지 않다.
- SERIALIZABLE에서 MySQL은 읽은 행을 잠가 기다리게 하고, PostgreSQL은 지켜보다가 되돌린다. 같은 규칙에 기대는 트랜잭션을 모두 올려야 듣는다.
- 실패하면 `BEGIN`부터, 읽고 판단하는 코드까지 다시 한다. 커밋도 감싸고, 세 번쯤 하고 멈춘다.
- 기본 격리 수준을 쓰고 필요한 트랜잭션만 챙긴다. 읽을 행을 집어낼 수 있으면 `FOR UPDATE`, 없으면 SERIALIZABLE이다.
:::

## 문제로 확인하기

::: quiz 확인
온실 견학은 하루에 다섯 건까지만 받는다. 앱은 그날의 신청을 세어 다섯 건이 안 될 때만 한 행을 넣는다. 28일의 신청이 네 건일 때 두 회원의 신청이 아래처럼 겹쳤다. MySQL의 기본 격리 수준이고, 건수를 막는 제약은 없다. 둘 다 끝난 뒤 28일의 신청은 모두 몇 건인가?

```text
A> BEGIN;
A> SELECT COUNT(*) FROM visit_request WHERE visit_on = '2026-12-28';
   -- 4

B> BEGIN;
B> SELECT COUNT(*) FROM visit_request WHERE visit_on = '2026-12-28';
A> INSERT INTO visit_request (id, member_id, visit_on) VALUES (5, 1042, '2026-12-28');
A> COMMIT;
B> INSERT INTO visit_request (id, member_id, visit_on) VALUES (6, 1043, '2026-12-28');
B> COMMIT;
```

답: 6 | 6건 | 여섯 | 여섯 건

B가 셀 때 A는 아직 넣지 않았으니 B도 네 건을 보았다. 넣은 행이 서로 달라 부딪힐 락이 없고, 둘 다 커밋된다. 당직과 모양이 같은 쓰기 스큐다.

A가 커밋한 뒤에 B가 다시 세어도 MySQL에서는 네 건으로 보인다. 처음 셀 때의 스냅샷을 계속 보기 때문이다. 날짜마다 한 행씩 둔 테이블이 있다면 그 행을 `FOR UPDATE`로 먼저 잠그고 세면 된다.
:::

::: quiz 확인
두 트랜잭션 A와 B가 섞여 돌고 둘 다 커밋했다. 1번과 2번은 상품이고, 적은 차례대로 처리되었다. 직렬 가능하지 **않은** 스케줄은?

1. A가 1번을 읽는다. B가 2번을 읽는다. A가 1번을 고친다. B가 2번을 고친다
2. A가 1번을 읽는다. B가 2번을 읽는다. A가 2번을 고친다. B가 1번을 고친다
3. A가 1번을 읽는다. B가 1번을 고친다. A가 2번을 고친다
4. A가 1번을 고치고 커밋한다. B가 1번을 읽고 2번을 고친다

답: 2

A는 B가 고치기 전의 1번을 읽었으니 A가 먼저여야 한다. B는 A가 고치기 전의 2번을 읽었으니 B가 먼저여야 한다. 화살표가 고리를 이룬다.

1번은 서로 다른 상품만 만져서 화살표가 없다. 3번은 A에서 B로 가는 화살표 하나뿐이라, A를 먼저 돌린 것과 같다. B가 A의 중간에 끼어들었어도 상관없다. 4번은 A가 끝난 뒤의 값을 B가 읽었으니 역시 A가 먼저인 줄 하나다.
:::

::: quiz 확인
당직을 빠지는 코드를 이렇게 고쳐 썼다. SERIALIZABLE로 열고 다시 시도까지 하는데도 가끔 당직이 0명이 된다. 까닭은?

```java
int count = countOnDuty(db.getConnection());
String answer = inTransaction(db, con -> {
  con.setTransactionIsolation(Connection.TRANSACTION_SERIALIZABLE);
  if (count < 2) return "혼자라 빠질 수 없다";
  leave(con, me);
  return "빠졌다";
});
```

1. 세 번만 다시 시도해서 모자랐다
2. 두 사람이 쉬는 시간이 서로 달랐다
3. 당직을 트랜잭션 밖에서 세었다
4. `leave`가 한 행만 고쳤다

답: 3

세는 문장이 다른 연결에서 따로 돌고 끝났으니, 데이터베이스는 이 트랜잭션이 당직 수에 기대고 있다는 것을 모른다. 두 트랜잭션이 저마다 자기 행만 고친 것으로 보여 둘 다 커밋된다. 다시 시도하더라도 `count`는 처음에 센 2 그대로다.

횟수를 늘려도 오류가 나지 않으니 다시 할 일부터가 없다. 세는 문장을 `inTransaction`에 넘기는 조각 안으로 옮기고, 받은 `con`으로 보내면 된다.
:::

## 다음 챕터

당직표에서는 두 사람이 서로 다른 행을 고쳤다. 같은 행을 함께 고치면 무슨 일이 생길까? [마지막 한 판을 두 사람이 샀다](/study/database/52-stock-concurrency)에서는 딸기 모종 40판을 두고 두 농장이 30판씩 주문한 아침을 따라간다.
