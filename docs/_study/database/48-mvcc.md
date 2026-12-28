---
title: "읽는 사람과 쓰는 사람이 서로 막지 않게: MVCC"
description: "보고서를 뽑는 동안 주문이 멈추지 않는 까닭을 한 행의 여러 버전에서 찾는다. 스냅샷을 언제 찍는지, 옛 버전이 어디에 남는지, 오래 연 트랜잭션이 무엇을 쌓는지 두 DBMS에서 재 본다."
date: 2026-12-24
tags: [데이터베이스, 트랜잭션, MVCC, 스냅샷]
prev: /study/database/47-isolation-levels
next: /study/database/49-locks
---

# 읽는 사람과 쓰는 사람이 서로 막지 않게: MVCC

## 면접 질문

::: details Q1. (기본) MVCC란 무엇이고, 왜 읽기와 쓰기가 서로 막지 않는가?
한 행의 버전을 여럿 두고, 트랜잭션마다 제 스냅샷에 맞는 버전을 읽게 하는 방식이다. 남이 행을 고치는 중이어도 읽는 쪽은 이미 커밋된 옛 버전을 읽으면 되니 기다리지 않는다. 읽는 쪽은 아무것도 잠그지 않으므로 고치는 쪽도 기다리지 않는다. 그래서 긴 보고서를 뽑는 동안에도 주문이 들어온다. 다만 같은 행을 고치려는 둘은 여전히 서로를 기다린다.
:::

::: details Q2. (기본) MVCC에서 READ COMMITTED와 REPEATABLE READ는 무엇이 다른가?
스냅샷을 찍는 때가 다르다. READ COMMITTED는 `SELECT`마다 새로 찍고, REPEATABLE READ는 트랜잭션에서 처음 읽을 때 한 번 찍어 끝까지 쓴다. 그래서 앞의 것은 그 사이에 커밋된 값을 보고, 뒤의 것은 보지 못한다. 트랜잭션을 연 순간에 찍는 것이 아니라는 점도 자주 묻는다. MySQL에서 여는 순간에 찍으려면 `START TRANSACTION WITH CONSISTENT SNAPSHOT`을 쓴다.
:::

::: details Q3. (기본) InnoDB와 PostgreSQL은 옛 버전을 어디에 두고, 그 차이가 운영에 어떻게 드러나는가?
InnoDB는 행을 제자리에서 고치고 옛 내용을 언두 로그에 적는다. PostgreSQL은 새 버전을 테이블의 다른 자리에 적고 옛 버전을 그대로 남긴다. 그래서 치우는 일이 밀리면 InnoDB는 언두 로그가, PostgreSQL은 테이블과 인덱스가 커진다. 치우는 일은 InnoDB의 퍼지와 PostgreSQL의 VACUUM이 맡는다. 큰 트랜잭션을 롤백할 때는 거꾸로 언두 로그를 하나씩 되짚어야 하는 InnoDB가 더 오래 걸린다.
:::

::: details Q4. (심화) MySQL의 REPEATABLE READ에서 팬텀 읽기가 생기는가?
보통의 `SELECT`만 쓰면 생기지 않는다. 스냅샷을 찍은 뒤에 들어온 행은 그 안에 없기 때문이다. 그런데 `UPDATE`와 `DELETE`, `SELECT … FOR UPDATE`는 스냅샷이 아니라 지금 커밋돼 있는 가장 새 버전을 본다. 그래서 앞에서 못 본 행까지 함께 고치고, 고친 뒤에는 보통의 `SELECT`에도 그 행이 나타난다. 막으려면 처음부터 잠그며 읽거나, 읽어 둔 번호로만 고친다.
:::

::: details Q5. (심화) `SELECT … FOR UPDATE`로 잠근 행을 다른 세션이 읽으면 기다리는가?
보통의 `SELECT`는 기다리지 않는다. 읽는 쪽은 제 스냅샷에 맞는 버전을 보면 되기 때문이다. 기다리는 것은 그 행을 고치려는 쪽과, 똑같이 잠그며 읽으려는 쪽이다. MySQL의 SERIALIZABLE에서는 트랜잭션 안의 `SELECT`도 잠그며 읽으므로 이때는 기다린다.
:::

::: details Q6. (심화) 읽기만 하는 트랜잭션이라도 오래 열어 두면 왜 해로운가?
그 스냅샷이 볼 수도 있는 옛 버전을 아무도 치우지 못하기 때문이다. MySQL에서 트랜잭션을 열어 둔 동안 한 행을 1만 번 고치니, 그 세션이 같은 행을 읽는 시간이 서른 배 넘게 늘었다. PostgreSQL에서 REPEATABLE READ로 열어 두면 옛 버전이 테이블에 쌓이고, VACUUM을 돌려도 치워지지 않는다. 그 트랜잭션이 읽은 적 없는 테이블까지 그렇다. 그래서 읽기만 했더라도 볼일이 끝나면 커밋한다.
:::

::: info 학습 목표
- 한 행의 버전 여럿을 놓고, 세션마다 어느 버전을 읽을지 스냅샷을 근거로 짚을 수 있다.
- 스냅샷을 찍는 때로 READ COMMITTED와 REPEATABLE READ의 차이를 설명할 수 있다.
- InnoDB와 PostgreSQL이 옛 버전을 두는 자리와 치우는 방법을 비교할 수 있다.
- 한 트랜잭션에서 `SELECT`와 `UPDATE`가 서로 다른 행을 보는 자리를 찾아 고칠 수 있다.
- 오래 열린 트랜잭션을 찾아내고 왜 해로운지 설명할 수 있다.
:::

::: tip 시작하기 전에
격리 수준과 팬텀 읽기는 [47장](/study/database/47-isolation-levels)에, 언두 로그는 [46장](/study/database/46-log-recovery)에 있다.
:::

출고 목록을 고친 방법으로 소라는 연말 결산 보고서도 고쳤다. 보고서에는 표가 다섯 개 들어가는데, 달마다의 매출과 많이 팔린 상품과 많이 산 회원을 저마다 다른 쿼리가 셈한다. 셈하는 도중에 주문이 들어오면 표끼리 합계가 어긋난다. 그래서 다섯 쿼리를 트랜잭션 하나로 묶었다. MySQL의 기본값은 REPEATABLE READ라 이것으로 합계가 맞았다.

고쳐 놓고 보니 신기한 점이 있었다. 보고서가 도는 동안에도 주문은 평소처럼 들어왔다. 보고서는 그 주문들을 보지 못했고, 주문은 보고서를 기다리지 않았다. 한쪽은 멈춰 있는 가게를 보고 있는데 다른 쪽은 움직이는 가게에서 장사를 한다. 이 둘이 어떻게 함께 될 수 있을까?

## 1. 보고서를 뽑는 동안 주문이 멈춘다면

같은 답을 보장하는 가장 단순한 방법은 읽은 것을 아무도 고치지 못하게 막는 것이다. MySQL에도 그렇게 읽는 길이 있다. `SELECT` 끝에 `FOR SHARE`를 붙이면 읽은 행이 트랜잭션이 끝날 때까지 잠기고, 그 사이에 새 행이 끼어들 틈도 함께 잠긴다. 어떻게 잠그는지는 [49장](/study/database/49-locks)에서 배우니 여기서는 결과만 보자. 주문 20만 건을 옮겨 놓고 보고서의 다섯 쿼리에 모두 이것을 붙인 다음, 첫 쿼리가 끝났을 때 다른 세션에서 새 주문을 한 건 넣었다.

| 보고서가 읽은 방법 | 보고서(초) | 그 사이의 새 주문(초) |
|---|---:|---:|
| 모두 `FOR SHARE`를 붙여서 | 3.4 | 1.9 |
| 그냥 `SELECT`로 | 0.9 | 0.01 |

행마다 잠그느라 보고서 자신도 더 걸렸고, 새 주문은 보고서가 끝날 때까지 들어가지 못했다. 주문이 100만 건이고 보고서가 10분짜리라면 가게는 10분 동안 주문을 받지 못한다. 거꾸로도 마찬가지다. 누가 주문을 고치는 중이면 이번에는 보고서가 그 사람을 기다린다. 읽는 사람과 쓰는 사람이 서로 발목을 잡는 것이다. 47장에서 A를 SERIALIZABLE로 올렸을 때 B가 기다린 것도, 그 단계에서는 MySQL이 모든 `SELECT`를 [이렇게 바꿔 읽기](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html) 때문이다.

둘째 줄은 다르다. 주문은 0.01초 만에 들어갔고, 그러면서도 보고서의 합계는 서로 맞았다. 아무것도 잠그지 않았으니 주문이 기다릴 일은 없다. 그렇다면 보고서는 방금 들어온 주문을 어떻게 모른 척했을까? 열쇠는 고치기 전의 모습을 버리지 않는 데 있다.

## 2. 한 행의 여러 버전

가게 벽에는 모종마다 가격표가 걸려 있다. 값이 바뀌면 준호는 옛 가격표를 떼지 않고 그 위에 새것을 겹쳐 건다. 새로 온 손님은 맨 위의 것을 본다. 값이 바뀌기 전부터 주문하고 있던 손님에게는 위의 것을 들추고 그때의 가격표를 보여 주면 된다. 손님이 보고 있다고 준호가 기다릴 일도, 준호가 바꿔 단다고 손님이 기다릴 일도 없다.

데이터베이스도 행을 이렇게 고친다. 고칠 때마다 새 버전을 만들고 옛 버전을 남겨 둔다. 정말 여러 버전이 함께 있는지 보려면 창이 하나 더 필요하다. 47장에서 쓰던 창은 닫고, `practice`에 접속한 창을 셋 새로 열어 `prompt`로 A, B, C를 붙인다. 새 세션은 기본값인 REPEATABLE READ에서 시작한다. 토마토 모종은 1,200원이고 주문은 열세 건이어야 한다. 다르다면 47장의 실험이 남은 것이니, 47장 3절에서 되돌릴 때 쓴 두 문장을 먼저 돌린다.

```text
A> START TRANSACTION;
A> SELECT price FROM product WHERE id = 1;
   -- 1200

B> UPDATE product SET price = 1300 WHERE id = 1;

C> START TRANSACTION;
C> UPDATE product SET price = 1400 WHERE id = 1;
```

B는 고치고 커밋까지 했고, C는 고치기만 하고 아직 커밋하지 않았다. 이제 세 창에서 똑같이 토마토 모종의 값을 묻는다.

```text
A> SELECT price FROM product WHERE id = 1;
   -- 1200
B> SELECT price FROM product WHERE id = 1;
   -- 1300
C> SELECT price FROM product WHERE id = 1;
   -- 1400
```

같은 행을 거의 같은 때에 읽었는데 답이 셋 다 다르다. 기다린 창은 하나도 없다.

![토마토 모종 행의 세 버전을 세션 A, B, C가 맨 위부터 내려가며 저마다 다른 버전을 읽는 모습](/images/study-database/48-versions-light.png)
![토마토 모종 행의 세 버전을 세션 A, B, C가 맨 위부터 내려가며 저마다 다른 버전을 읽는 모습](/images/study-database/48-versions-dark.png)

맨 위가 가장 새 버전이다. 세션은 위에서부터 하나씩 내려가며 이 버전을 봐도 되는지 따진다. 빈 동그라미가 보고 지나친 버전이다. 봐도 되는 것은 둘뿐이다. 내가 만든 버전이거나, 내가 기준으로 삼은 순간에 이미 커밋돼 있던 버전이다.

A를 따라가 보자. 1,400원은 C가 만들었는데 아직 커밋되지 않았다. 1,300원은 커밋됐지만 A가 처음 읽은 뒤의 일이다. 둘을 지나쳐 1,200원에서 멈춘다. B는 1,400원을 지나쳐 1,300원에서 멈추고, C는 자기가 만든 1,400원을 바로 읽는다.

A가 기준으로 삼은 순간, 곧 어디까지 커밋된 것을 볼지 정해 둔 것을 **스냅샷**(snapshot)이라고 한다. 그 순간의 데이터베이스를 찍은 사진이라는 뜻이다. 그렇다고 데이터를 베껴 두지는 않는다. 버전마다 그것을 만든 [트랜잭션의 번호가 적혀 있기](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html) 때문이다. 그때 어떤 트랜잭션까지 커밋돼 있었는지만 적어 두면, 어느 버전을 볼지는 위의 규칙이 가려 준다. 그래서 주문이 열 건이든 100만 건이든 사진은 눈 깜짝할 사이에 찍힌다.

이렇게 버전을 여럿 두고 트랜잭션마다 제 스냅샷에 맞는 것을 읽게 하는 방식이 **MVCC**(Multi-Version Concurrency Control, 다중 버전 동시성 제어)다. MySQL의 InnoDB와 PostgreSQL이 모두 이렇게 읽는다. 덕분에 [읽기는 쓰기를 막지 않고 쓰기는 읽기를 막지 않는다](https://www.postgresql.org/docs/18/mvcc-intro.html). 남는 것은 쓰기와 쓰기 사이의 기다림이다. C가 커밋하기 전에 B가 같은 값을 또 고치려 하면 이번에는 C가 끝날 때까지 답이 오지 않는다. 그렇게 줄을 서는 이야기는 49장이 맡는다.

A에서 `COMMIT`을, C에서 `ROLLBACK`을 쳐서 열어 둔 것을 닫고, 값을 1,200원으로 되돌려 둔다. 이 장의 실험은 모두 이 상태에서 시작한다. 하나를 마칠 때마다 열어 둔 트랜잭션을 끝내고, 고친 값은 되돌리고 넣은 주문은 지운다.

### 행의 수도 보는 사람마다 다르다

스냅샷이 다르면 행의 수도 다르게 보인다. A가 트랜잭션을 열고 주문을 한 번 센 뒤에 B가 주문을 하나 넣었다. 그 직후 두 창에서 `SELECT COUNT(*) FROM orders;`를 물으니 A는 13, B는 14라고 답을 받았다. [16장](/study/database/16-aggregation)에서 InnoDB가 건수를 따로 적어 두지 않는다고 한 까닭이 이것이다. 모두에게 맞는 수가 하나로 정해지지 않으니, 물을 때마다 [그 세션에 보이는 행을 센다](https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html#function_count).

## 3. 사진을 언제 찍나

47장에서 READ COMMITTED는 값이 1,200원에서 1,300원으로 바뀌는 것을 보았고, REPEATABLE READ는 보지 못했다. 두 단계가 버전을 고르는 규칙은 똑같다. 다른 것은 사진을 찍는 때 하나다.

![READ COMMITTED는 SELECT마다 스냅샷을 새로 찍고, REPEATABLE READ는 첫 스냅샷을 끝까지 보는 모습](/images/study-database/48-snapshot-time-light.png)
![READ COMMITTED는 SELECT마다 스냅샷을 새로 찍고, REPEATABLE READ는 첫 스냅샷을 끝까지 보는 모습](/images/study-database/48-snapshot-time-dark.png)

READ COMMITTED는 `SELECT`를 보낼 때마다 [사진을 새로 찍는다](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html). 그래서 그때까지 커밋된 것이 모두 보인다. REPEATABLE READ는 트랜잭션에서 처음 읽을 때 한 번 찍고, 끝날 때까지 그 사진만 본다. 47장의 유령이 이 단계에서 사라진 까닭도 여기에 있다. 사진을 찍은 뒤에 들어온 주문은 사진 속에 없다. 들어오지 못하게 막은 것이 아니라, 들어왔는데 보이지 않는 것이다.

### 트랜잭션을 연 때가 아니다

소라가 아침 아홉 시에 `START TRANSACTION`을 쳐 두고, 커피를 한 잔 타 와서 아홉 시 십 분에 보고서의 첫 쿼리를 돌렸다고 하자. 이 보고서는 몇 시의 가게를 찍은 것일까?

```text
A> START TRANSACTION;

B> UPDATE product SET price = 1300 WHERE id = 1;

A> SELECT price FROM product WHERE id = 1;
   -- 1300
```

A가 먼저 열었는데도 B가 고친 1,300원이 보인다. 사진은 트랜잭션을 연 때가 아니라 [처음 읽은 때](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html) 찍히기 때문이다. 그러니 소라의 보고서에는 아홉 시 십 분의 가게가 담긴다. 여는 순간에 찍고 싶으면 `START TRANSACTION WITH CONSISTENT SNAPSHOT`이라고 연다. 같은 실험을 이것으로 하면 1,200원이 나온다. PostgreSQL의 REPEATABLE READ도 `BEGIN`이 아니라 그다음의 첫 문장에서 찍는다.

사진에는 그때 읽은 테이블만 담기는 것이 아니다. 회원을 먼저 읽고 한참 뒤에 상품을 처음 읽어도, 회원을 읽던 순간의 상품이 보인다. 데이터베이스가 통째로 한 장에 찍히는 셈이다. 보고서의 표 다섯 개가 서로 맞는 것도 그 덕이다.

## 4. 옛 버전은 어디에 두나

옛 버전을 남겨 두려면 둘 자리가 있어야 한다. 이 자리가 DBMS마다 다르고, 그 차이가 운영하는 사람의 일까지 갈라놓는다.

MySQL의 InnoDB는 테이블의 행을 그 자리에서 고치고, 고치기 전의 내용은 언두 로그에 적는다. 46장에서 본, 롤백할 때 되돌리려고 적던 바로 그 기록이다. 행에는 그 기록이 있는 곳을 가리키는 포인터가 붙어 있어서, 옛 버전을 읽어야 하는 세션은 포인터를 따라가 [예전 내용을 되살린다](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html). 한 번 적은 것을 롤백과 읽기에 함께 쓰는 것이다. 이 포인터(`DB_ROLL_PTR`)와 행을 마지막으로 고친 트랜잭션의 번호(`DB_TRX_ID`)는 InnoDB가 행마다 덧붙이는 숨은 컬럼이라, `SELECT *`로는 나오지 않는다.

PostgreSQL은 행을 제자리에서 고치지 않는다. 새 버전을 테이블의 빈자리에 한 행 더 적고, 옛 버전은 있던 자리에 그대로 둔다. 행마다 숨어 있는 [컬럼 셋](https://www.postgresql.org/docs/18/ddl-system-columns.html)을 함께 읽으면 눈으로 볼 수 있다. `ctid`는 그 버전이 놓인 페이지와 그 안의 순번이다. `xmin`은 그 버전을 만든 트랜잭션의 번호이고, `xmax`는 그것을 지우거나 새 버전으로 바꾼 트랜잭션의 번호다.

```sql
SELECT ctid, xmin, xmax, price
FROM product
WHERE id = 1;
```

A가 REPEATABLE READ로 열어 한 번 읽고, B가 값을 1,300원으로 고쳤다. 그다음 두 세션이 이 쿼리를 똑같이 돌렸다. 위가 A의 결과, 아래가 B의 결과다.

| ctid | xmin | xmax | price |
|---|---:|---:|---:|
| (0,1) | 2287 | 2290 | 1200 |
| (0,9) | 2290 | 0 | 1300 |

같은 1번 상품인데 놓인 자리가 다르다. 실습 파일을 갓 넣은 테이블이라 여덟 상품이 앞의 여덟 자리를 쓰고 있었고, 새 버전은 아홉째 자리에 들어갔다. 위의 `xmax`와 아래의 `xmin`이 같은 2290인 것은, B의 트랜잭션이 옛것을 끝내고 새것을 만들었다는 뜻이다. 아래의 `xmax`가 0인 것은 아직 아무도 지우거나 바꾸지 않았다는 뜻이다. 번호와 자리는 서버마다 다르게 나온다.

읽는 세션은 버전을 만날 때마다 이 두 번호를 제 스냅샷과 견주어, 볼 것인지 지나칠 것인지 정한다. [36장](/study/database/36-composite-covering)에서 `Index Only Scan`이 가끔 테이블까지 다녀온 까닭도 이것이다. 두 번호는 인덱스가 아니라 테이블의 행에 적혀 있다.

![InnoDB는 행을 고치고 옛 값을 언두 로그에 두며, PostgreSQL은 같은 테이블의 다른 자리에 새 버전을 두는 모습](/images/study-database/48-where-old-light.png)
![InnoDB는 행을 고치고 옛 값을 언두 로그에 두며, PostgreSQL은 같은 테이블의 다른 자리에 새 버전을 두는 모습](/images/study-database/48-where-old-dark.png)

왼쪽에서는 새 버전이 옛 버전을 가리키고, 오른쪽에서는 옛 버전이 새 버전의 자리를 가리킨다. 그 [자리도 행에 적혀 있지만](https://www.postgresql.org/docs/18/storage-page-layout.html) 위의 쿼리로는 보이지 않는다. 두 방식이 무엇을 얻고 잃는지도 이 그림에서 나온다. InnoDB의 테이블은 고쳐도 커지지 않지만 PostgreSQL의 테이블은 고칠 때마다 한 행만큼 자리를 더 쓴다. 되돌릴 때는 PostgreSQL이 유리하다. 새로 적은 버전을 없는 셈 치면 그만이라, 10만 행을 고친 뒤의 `ROLLBACK`이 3밀리초에 끝났다. 언두 로그를 하나씩 되짚어야 하는 MySQL은 0.23초가 걸렸다.

어느 쪽이든 아무도 보지 않게 된 옛 버전은 치워야 한다. InnoDB에서는 **퍼지**(purge)가, PostgreSQL에서는 **VACUUM**이 그 일을 한다. 둘 다 서버 뒤편에서 저절로 돈다. VACUUM은 사람이 명령으로 돌릴 수도 있어서, 저절로 도는 쪽을 autovacuum이라고 따로 부른다. 36장에서 본, 누구나 보아도 되는 행만 든 페이지에 표시([visibility map](https://www.postgresql.org/docs/18/routine-vacuuming.html#VACUUM-FOR-VISIBILITY-MAP))를 붙이는 것도 VACUUM이다. 치우는 일이 밀리면 옛 버전이 있는 곳이 커진다.

| 견줄 것 | InnoDB | PostgreSQL |
|---|---|---|
| 새 값을 적는 곳 | 있던 자리 | 새 자리 |
| 옛 버전이 남는 곳 | 언두 로그 | 같은 테이블 |
| 치우는 일꾼 | 퍼지 | VACUUM |
| 밀리면 커지는 것 | 언두 로그 | 테이블과 인덱스 |

## 5. 고치려고 읽을 때

지금까지는 읽기만 했다. 고칠 때는 사정이 다르다. 이미 지나간 버전을 고칠 수는 없으니, MySQL의 `UPDATE`와 `DELETE`는 스냅샷을 보지 않고 지금 커밋돼 있는 가장 새 버전을 찾아간다. 이 차이를 잊으면 묘한 사고가 난다.

### 목록에 없는 주문이 배송 중이 되었다

출고 목록 프로그램은 목록을 뽑은 다음, 뽑은 주문을 배송 중으로 바꾼다. 같은 트랜잭션에서 하는 일이니 안전해 보인다. 두 창에서 따라 해 보자.

```text
A> START TRANSACTION;
A> SELECT id FROM orders WHERE status = 'paid';
   -- 20418

B> INSERT INTO orders (id, member_id, ordered_at, status)
   VALUES (20419, 1043, '2026-12-24 09:03:00', 'paid');

A> SELECT id FROM orders WHERE status = 'paid';
   -- 20418
A> UPDATE orders SET status = 'shipping' WHERE status = 'paid';
   -- Query OK, 2 rows affected
A> COMMIT;
```

![출고 목록은 한 줄인데 상태를 바꾸는 문장이 그 뒤에 들어온 주문까지 두 행을 고치는 순서](/images/study-database/48-missing-order-light.png)
![출고 목록은 한 줄인데 상태를 바꾸는 문장이 그 뒤에 들어온 주문까지 두 행을 고치는 순서](/images/study-database/48-missing-order-dark.png)

목록은 두 번을 읽어도 한 줄인데 고친 행은 둘이다. 5번의 `UPDATE`가 가장 새 버전을 보느라, 목록에는 없던 20419번까지 배송 중으로 바꿔 버렸다. 종이에 없으니 아무도 싣지 않는다. 이미 배송 중이니 다음 출고 목록에도 나오지 않는다. 초록영농조합이 모종이 왜 안 오느냐고 전화할 때까지 아무도 모른다.

커밋하기 전에 A가 배송 중인 주문을 `SELECT`로 읽어 보면 20419번도 나온다. 스냅샷에는 없던 행이지만, 고치는 순간 A가 만든 버전이 되었기 때문이다. MySQL의 REPEATABLE READ에서 유령이 보이는 드문 경우가 이것이다. [MySQL의 문서](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html)도 이 단계의 한 트랜잭션에서 그냥 읽기와 고치기를 섞지 말라고 권한다.

출고 목록이라면 고치는 방법이 간단하다. 조건으로 다시 찾지 말고, 목록에 적은 번호로 고친다.

```sql
UPDATE orders
SET status = 'shipping'
WHERE id IN (20418)
  AND status = 'paid';
```

번호를 적었으니 그 뒤에 들어온 주문은 건드리지 않는다. `status = 'paid'`를 남긴 것은 목록을 뽑은 뒤에 취소된 주문을 가려내려는 것이다. 고친 행이 목록의 줄보다 적으면 그 사이에 바뀐 주문이 있다는 뜻이니, 싣기 전에 확인한다. 실험이 끝났으면 20419번을 지우고 20418번을 `paid`로 되돌려 둔다.

PostgreSQL의 REPEATABLE READ는 고칠 행도 스냅샷에서 찾는다. 같은 실험에서 한 행만 고쳐졌고, 20419번은 `paid`로 남아 다음 목록에 실렸다. 대신 찾은 행을 그 사이에 남이 고쳐 놓았으면 오류를 내고 트랜잭션을 끝낸다. 앱은 처음부터 다시 해야 한다.

```text
ERROR:  could not serialize access due to concurrent update
```

기본값인 READ COMMITTED에서는 PostgreSQL에서도 두 행이 고쳐진다. 어느 DBMS를 쓰든 번호로 고치는 편이 안전하다.

### 잠그며 읽기

처음부터 가장 새 버전을 읽는 길도 있다. `SELECT` 끝에 `FOR UPDATE`를 붙이면 `UPDATE`가 볼 버전을 읽으면서 그 행을 잠가 둔다. 스냅샷을 보는 보통의 `SELECT`와 갈라 **잠금 읽기**(locking read)라고 부르고, 1절의 `FOR SHARE`도 여기에 든다. A가 값을 한 번 읽은 뒤에 B가 1,300원으로 고치고 커밋했다. A의 트랜잭션에서 두 가지로 읽어 보면 차이가 그대로 드러난다.

```text
A> SELECT price FROM product WHERE id = 1;
   -- 1200
A> SELECT price FROM product WHERE id = 1 FOR UPDATE;
   -- 1300
```

한 트랜잭션 안에서 끝에 붙인 두 낱말로 답이 갈렸다. 읽은 값을 바탕으로 고칠 생각이라면 뒤의 것으로 읽어야 지금의 값을 놓고 셈하게 된다. 재고를 빼는 일이 바로 그런 일이고, [52장](/study/database/52-stock-concurrency)이 이 이야기를 이어 간다.

MySQL의 잠금 읽기는 사진을 보지 않을 뿐 아니라 찍지도 않는다. 3절에서 사진을 찍는다고 한 첫 읽기는 [보통의 `SELECT`](https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html)다. 그러니 트랜잭션을 `FOR UPDATE`로 시작하면 아직 사진이 없고, 그다음에 보낸 첫 `SELECT`가 찍는다. `FOR UPDATE`가 앞사람을 기다리느라 한참 멈춰 있었다면, 그동안 앞사람이 커밋한 것까지 사진에 담긴다. 먼저 잠그고 나서 세라는 [50장](/study/database/50-deadlock)과 52장의 방법이 이 성질에 기댄다.

이렇게 잠근 행은 남이 읽지도 못한다고 여기기 쉬운데 그렇지 않다. A가 `FOR UPDATE`로 잠근 행을 B가 보통의 `SELECT`로 읽으면 답이 바로 온다. B는 제 스냅샷에 맞는 버전을 보면 되기 때문이다. B가 기다리는 것은 그 행을 고치거나, 똑같이 잠그며 읽으려 할 때다.

## 6. 오래 열어 둔 트랜잭션

치우는 일꾼은 아무도 보지 않을 버전만 치운다. 누군가의 스냅샷이 볼 수도 있는 버전은 그대로 둔다. 소라가 보고서를 뽑던 창에서 커밋을 잊고 점심을 먹으러 갔다면, 그 한 시간 동안 고쳐진 행의 옛 버전은 하나도 치워지지 않는다.

얼마나 해로운지 재 보았다. MySQL에서 A가 트랜잭션을 열고 토마토 모종의 재고를 읽는 데 0.09밀리초가 걸렸다. 그 뒤로 B가 그 재고를 1만 번 고쳤다. A가 같은 칸을 다시 읽으니 3.3밀리초가 걸렸다. 맨 위에서부터 버전 1만 개를 지나 내려가야 했으니, 한 칸을 읽는 데 서른 배가 넘게 걸린 것이다. 그동안 치우지 못한 기록도 쌓인다. `SHOW ENGINE INNODB STATUS;`가 보여 주는 `History list length`가 그 수인데, 이 실험에서 14이던 것이 10,030이 되었다.

PostgreSQL에서는 테이블이 부푼다. 한 세션이 REPEATABLE READ로 트랜잭션을 열어 둔 동안 다른 세션이 회원 30만 명을 모두 한 번씩 고치고, 옛 버전을 치우려고 `VACUUM (VERBOSE) member;`를 돌렸다.

```text
tuples: 0 removed, 600000 remain, 300000 are dead but not yet removable
```

튜플(tuple)은 여기서 행의 버전 하나를 가리킨다. 치운 것은 하나도 없고, 죽은 버전 30만 개를 아직 치울 수 없다는 말이다. 27MB이던 파일은 53MB가 되었고, 한 번 더 고치자 80MB가 되었다. 열어 둔 세션은 회원 테이블을 한 번도 읽지 않았다. 그래도 나중에 읽을지 모르니 버릴 수가 없다.

READ COMMITTED에서는 문장이 끝나면 사진도 버리므로, 읽기만 하고 놀고 있는 세션은 치우는 일을 막지 않는다. PostgreSQL의 기본값이 이 단계라고 마음을 놓을 수는 없다. 한 행이라도 고친 채 열어 두면 이 단계에서도 똑같이 막힌다. 고친 트랜잭션에는 번호가 붙고, `VACUUM`은 아직 끝나지 않은 번호 가운데 가장 이른 것에 선을 긋기 때문이다. 그 선 뒤에 죽은 버전은 어느 테이블에 있든 치우지 않는다.

누가 트랜잭션을 오래 열어 두었는지는 데이터베이스에 물어보면 된다. 가장 먼저 연 것부터 나온다.

::: tabs

@tab MySQL
```sql
SELECT trx_mysql_thread_id AS session_id, trx_started, trx_state
FROM information_schema.innodb_trx
ORDER BY trx_started
LIMIT 3;
```

@tab PostgreSQL
```sql
SELECT pid AS session_id, xact_start, state
FROM pg_stat_activity
WHERE xact_start IS NOT NULL
ORDER BY xact_start
LIMIT 3;
```

:::

연 때가 몇 시간 전이라면 대개 누군가 커밋을 잊은 것이다. PostgreSQL에서는 `state`에 `idle in transaction`이라고 나온다. 열어만 두고 놀고 있다는 뜻이다. MySQL의 문서는 [읽기만 하는 트랜잭션도 제때 커밋하라](https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html)고 권한다. 앱에서 트랜잭션을 짧게 끊는 법은 [45장](/study/database/45-transaction-acid)에 있다.

### 지워도 파일은 줄지 않는다

[7장](/study/database/07-ddl)에서 회원 30만 명을 모두 지웠는데도 파일은 32MB 그대로였다. 이제 까닭을 말할 수 있다. 누군가의 스냅샷이 아직 그 행을 볼지 모르니, `DELETE`는 지웠다는 표시만 남기고 돌아온다. 행을 걷어 내는 것은 나중에 일꾼이 할 일이다. 그런데 일꾼이 다녀간 뒤에도 파일은 짧아지지 않는다. 회원 열 명 가운데 아홉을 지우며 크기를 재 보았다.

| 한 일 | MySQL(MB) | PostgreSQL(MB) |
|---|---:|---:|
| 지우기 전 | 32 | 27 |
| 27만 명을 지운 뒤 | 32 | 27 |
| 옛 버전을 치운 뒤 | 32 | 27 |
| 테이블을 다시 쓴 뒤 | 9 | 2.7 |

남은 3만 명이 페이지마다 조금씩 흩어져 있어서 잘라 낼 토막이 없다. PostgreSQL은 파일 끝의 페이지가 통째로 비었을 때만 [그만큼을 돌려준다](https://www.postgresql.org/docs/18/routine-vacuuming.html). InnoDB는 통째로 비어도 돌려주지 않고 다음에 들어올 행의 몫으로 쥐고 있어서, 7장에서는 모두 지우고도 그대로였다.

파일을 줄이려면 남은 행을 새 파일에 옮겨 적어야 한다. MySQL에서는 `OPTIMIZE TABLE`이, PostgreSQL에서는 `VACUUM FULL`이 그 일을 한다. `VACUUM FULL`은 끝날 때까지 그 테이블을 읽지도 못하게 하므로 장사하는 중에는 돌리지 않는다. PostgreSQL 19에는 읽기와 쓰기를 거의 막지 않고 같은 일을 하는 [`REPACK (CONCURRENTLY)`](https://www.postgresql.org/docs/19/sql-repack.html)가 들어왔다.

### 트랜잭션의 번호가 바닥나면

PostgreSQL에는 치우는 일을 미루면 안 되는 까닭이 하나 더 있다. 행의 버전에 적는 트랜잭션 번호가 32비트라서, 40억쯤에서 처음으로 돌아간다. 번호가 돌고 도니 크기만으로는 옛것과 새것을 가릴 수 없다. 그래서 지금 번호에서 뒤로 20억 개는 지난 것, 앞으로 20억 개는 [아직 오지 않은 것](https://www.postgresql.org/docs/18/routine-vacuuming.html#VACUUM-FOR-WRAPAROUND)으로 친다. 만들어진 뒤로 트랜잭션이 20억 개 넘게 지나간 버전은, 이 셈에서 지난 것의 자리를 벗어나 미래의 것으로 읽힌다. 멀쩡하던 행이 갑자기 보이지 않게 되는 것이다.

`VACUUM`은 이 일도 막아 준다. 충분히 오래된 버전에는 누구에게나 보인다는 표시를 해서, 더는 번호를 견주지 않게 한다. 대개는 autovacuum이 알아서 하지만, 오래 열린 트랜잭션은 이것까지 막는다. 남은 번호가 정말 얼마 되지 않으면 PostgreSQL은 쓰기를 거절해서 데이터를 지킨다. 그 전에 알아차리는 법과 autovacuum을 맞추는 법은 [DB 성능 최적화 11장](/study/db-optimization/11-postgresql)에 있다.

::: tip 핵심 정리
- MVCC는 한 행의 버전을 여럿 두고 트랜잭션마다 제 스냅샷에 맞는 것을 읽게 한다. 읽기와 쓰기는 서로를 막지 않고, 쓰기끼리만 기다린다.
- 내가 만든 버전과 스냅샷을 찍을 때 이미 커밋돼 있던 버전만 보인다. 그 가운데 가장 새것을 읽는다.
- READ COMMITTED는 `SELECT`마다, REPEATABLE READ는 트랜잭션에서 처음 읽을 때 한 번 스냅샷을 찍는다.
- InnoDB는 옛 버전을 언두 로그에 두고 퍼지가 치운다. PostgreSQL은 같은 테이블에 두고 VACUUM이 치운다.
- MySQL의 `UPDATE`, `DELETE`, `FOR UPDATE`는 스냅샷을 찍지도 보지도 않고 가장 새 버전을 본다. 목록을 읽고 고칠 때는 읽어 둔 번호로 고친다.
- 트랜잭션을 오래 열어 두면 읽기만 했더라도 옛 버전이 쌓인다. 치운 뒤에도 파일은 저절로 줄지 않는다.
:::

## 문제로 확인하기

::: quiz 확인
고추 모종(2번)의 재고는 330이다. MySQL의 기본 격리 수준에서 두 세션이 다음 차례로 문장을 보냈다. A의 마지막 `SELECT`는 얼마를 돌려주는가?

```text
A> START TRANSACTION;

B> UPDATE product SET stock = 250 WHERE id = 2;

A> SELECT stock FROM product WHERE id = 2;

B> UPDATE product SET stock = 200 WHERE id = 2;

A> SELECT stock FROM product WHERE id = 2;
```

답: 250 | 250판

기본 격리 수준은 REPEATABLE READ이고, 스냅샷은 A가 처음 읽을 때 찍힌다. 그때는 B의 첫 고치기가 이미 커밋돼 있었으니 사진 속의 재고는 250이다. 그 뒤의 200은 사진에 없다.

330이라고 답했다면 트랜잭션을 여는 순간에 찍는다고 본 것이다. 200은 `SELECT`마다 새로 찍는 READ COMMITTED의 답이다.
:::

::: quiz 확인
이번에도 고추 모종의 재고 330에서, MySQL의 기본 격리 수준으로 시작한다. A의 마지막 `SELECT`는 얼마를 돌려주는가?

```text
A> START TRANSACTION;
A> SELECT stock FROM product WHERE id = 2;

B> UPDATE product SET stock = stock - 50 WHERE id = 2;

A> UPDATE product SET stock = stock - 10 WHERE id = 2;
A> SELECT stock FROM product WHERE id = 2;
```

답: 270 | 270판

A의 스냅샷에서는 330이지만 `UPDATE`는 가장 새 버전인 280을 찾아가 10을 뺀다. 그렇게 만들어진 270은 A가 만든 버전이므로 이어지는 `SELECT`에도 보인다.

스냅샷의 330에서 뺐다면 320이 되어 B가 판 50판이 사라졌을 것이다. 셈을 `UPDATE` 안에 두면 이런 일이 없다. PostgreSQL의 REPEATABLE READ에서는 A의 `UPDATE`가 오류로 끝난다.
:::

::: quiz 확인
PostgreSQL의 회원 테이블이 날마다 커진다. `VACUUM (VERBOSE) member;`를 돌리니 이렇게 나왔다. 가장 먼저 할 일은 무엇인가?

```text
tuples: 0 removed, 600000 remain, 300000 are dead but not yet removable
```

1. `VACUUM FULL member;`로 테이블을 새 파일에 옮겨 적는다
2. `VACUUM`을 여러 번 더 돌린다
3. 회원 테이블의 인덱스를 지웠다가 다시 만든다
4. 오래 열려 있는 트랜잭션을 찾아 끝낸다

답: 4

죽은 버전이 30만 개 있는데 아직 치울 수 없다고 했다. 누군가의 스냅샷이 그것을 볼 수도 있다는 뜻이다. `pg_stat_activity`에서 `xact_start`가 가장 이른 세션을 찾아 끝내면 다음 `VACUUM`이 치운다.

그 전에는 몇 번을 돌려도 결과가 같다. `VACUUM FULL`도 볼 사람이 남은 버전은 버리지 못해서 새 파일에 그대로 옮겨 적는다. 그동안 테이블만 막힌다. 인덱스를 다시 만들어도 테이블에 쌓인 버전은 그대로다.
:::

## 다음 챕터

읽는 사람과 쓰는 사람은 서로를 막지 않지만, 쓰는 사람끼리는 여전히 줄을 선다. [락](/study/database/49-locks)에서는 누가 무엇을 잠그고 언제 놓는지를 보고, 아직 있지도 않은 행을 어떻게 잠그는지까지 풀어 본다.
