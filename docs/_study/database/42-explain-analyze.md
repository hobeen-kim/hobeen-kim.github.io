---
title: "예상 말고 실제: EXPLAIN ANALYZE"
description: "쿼리를 정말로 돌려 단계마다 읽은 행과 걸린 시간을 잰다. 트리를 안쪽부터 읽으며 어림이 처음 빗나간 줄을 찾고, PostgreSQL의 실행 계획과 BUFFERS, 돌리기 전에 조심할 것까지 익힌다."
date: 2026-12-24
tags: [데이터베이스, EXPLAIN ANALYZE, 실행 계획, PostgreSQL]
prev: /study/database/41-explain
next: /study/database/43-join-algorithms
---

# 예상 말고 실제: EXPLAIN ANALYZE

## 면접 질문

::: details Q1. (기본) `EXPLAIN`과 `EXPLAIN ANALYZE`는 어떻게 다른가?
`EXPLAIN`은 쿼리를 돌리지 않고 어림한 계획만 보여 준다. `EXPLAIN ANALYZE`는 정말로 돌리면서 단계마다 나온 행의 수와 걸린 시간을 재어 어림 옆에 적는다.

그래서 어림이 빗나간 자리와 시간이 든 단계를 찾을 수 있다. 대신 쿼리가 걸리는 만큼 기다려야 하고, PostgreSQL에서는 `UPDATE`나 `DELETE`에 붙이면 행이 정말 바뀐다. 고치는 문장이라면 트랜잭션으로 감싸 되돌린다.
:::

::: details Q2. (기본) 트리로 나온 실행 계획은 어디서부터 읽는가?
안쪽에서 바깥쪽으로 읽는다. 안쪽 단계가 만든 행을 바깥 단계가 받아 쓰기 때문이다. 갈래가 둘이면 위 갈래를 안쪽부터 끝까지 읽은 다음 아래 갈래로 간다. 해시 조인만은 아래에 적힌 `Hash` 갈래가 먼저 돈다.

시간은 거꾸로 바깥 줄에 모인다. 줄마다 적힌 시간에는 안쪽 단계의 시간이 들어 있어서, 맨 윗줄의 시간이 쿼리 전체의 시간이다.
:::

::: details Q3. (기본) PostgreSQL 실행 계획의 `Buffers: shared hit=24 read=3`은 무슨 뜻인가?
이 단계까지 페이지를 27번 찾았는데 24번은 공유 버퍼에 있었고 3번은 밖에서 읽어 왔다는 뜻이다. 운영체제가 담아 둔 것을 받을 때도 있어서 `read`가 꼭 디스크까지 간 것은 아니다.

시간은 잴 때마다 흔들리지만 찾은 페이지의 수는 같은 계획이면 거의 같다. 그래서 고치기 전과 뒤를 견줄 때 시간보다 믿을 만하다.
:::

::: details Q4. (심화) 어떤 줄의 `actual time`이 0.004밀리초다. 이 줄은 넘어가도 되는가?
`loops`를 보기 전에는 알 수 없다. MySQL도 PostgreSQL도 시간과 행의 수를 한 번 돌 때의 평균으로 적는다.

9만 번 되풀이한 줄이라면 0.004밀리초가 0.36초가 된다. 두 테이블을 이을 때 안쪽 단계가 흔히 이렇다. 줄마다 시간에 `loops`를 곱해 보고 가장 큰 것부터 줄인다.
:::

::: details Q5. (심화) 어림한 행과 실제 행이 크게 다르면 무엇을 하는가?
안쪽 줄부터 올라오며 처음으로 크게 벌어진 줄을 찾는다. 바깥 줄의 어림은 안쪽의 어림을 곱해 만든 것이라, 안쪽이 틀리면 위는 저절로 틀린다.

그 줄의 조건에 어떤 통계가 있는지 본다. 인덱스가 없는 컬럼이면 히스토그램을 만들고, 통계가 낡았으면 새로 모으고, 두 조건이 얽혀 있으면 함께 담은 인덱스를 생각해 본다. 어림이 틀렸어도 고른 길이 맞으면 그냥 둔다.
:::

::: info 학습 목표
- `EXPLAIN ANALYZE`의 트리를 안쪽부터 읽고 단계마다 든 시간을 셈할 수 있다.
- 쿼리가 정말 읽은 행의 수를 두 가지 방법으로 셀 수 있다.
- 어림과 실제를 견주어 처음 빗나간 줄을 찾고 까닭을 진단할 수 있다.
- PostgreSQL의 실행 계획에서 노드의 이름과 비용과 `Buffers`를 읽을 수 있다.
- 운영 중인 데이터베이스에서 돌릴 때 조심할 것을 설명할 수 있다.
:::

::: tip 시작하기 전에
`rows`와 `filtered`를 곱해 읽는 법은 [41장](/study/database/41-explain)에, 옵티마이저가 행의 수를 어림하는 법과 히스토그램은 [40장](/study/database/40-optimizer)에 있다.
:::

전남으로 가는 트럭에 실을 주문을 뽑는 쿼리는 히스토그램을 만들고 나서 다섯 배 빨라졌다. 그때 소라는 전남 회원이 3만 명이 아니라 9만 명이라는 것을 이미 알고 있었다. 지역마다 회원을 세어 본 적이 있어서다. 처음 보는 쿼리가 느렸다면 어디가 빗나갔는지 짚지 못했을 것이다.

`EXPLAIN`이 알려 주는 것은 옵티마이저의 생각뿐이고, 그 생각이 맞았는지는 적혀 있지 않다. 맞았는지 보려면 쿼리를 정말로 돌려 보아야 한다.

## 1. 실제로 돌려 재기

40장의 끝에서 히스토그램을 지웠으니 트럭 쿼리는 다시 느리다. 앞에 `EXPLAIN ANALYZE`를 붙여 돌린다.

```sql
EXPLAIN ANALYZE
SELECT o.id, m.name
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.status = 'paid'
  AND m.region = '전남';
```

표 대신 들여 쓴 글이 나온다. 줄이 길어서 괄호 부분은 아랫줄로 내렸다.

```text
-> Nested loop inner join
       (cost=69103 rows=11097) (actual time=2.27..427 rows=1507 loops=1)
    -> Filter: (m.region = '전남')
           (cost=30262 rows=29869) (actual time=0.0445..52.3 rows=90024 loops=1)
        -> Table scan on m
               (cost=30262 rows=298685) (actual time=0.0431..29.5 rows=300000 loops=1)
    -> Filter: (o.`status` = 'paid')
           (cost=0.929 rows=0.372) (actual time=0.00408..0.00408 rows=0.0167 loops=90024)
        -> Index lookup on o using idx_member_ordered (member_id=m.id)
               (cost=0.929 rows=3.72) (actual time=0.00302..0.00389 rows=3.36 loops=90024)
```

화살표 하나가 한 단계다. 안쪽으로 들여 쓴 단계가 행을 만들면 바깥 단계가 받아 쓴다. 그래서 읽을 때도 안쪽에서 바깥쪽으로 나온다. 이 트리처럼 갈래가 둘이면 위 갈래를 안쪽부터 끝까지 읽고, 그다음에 아래 갈래를 같은 방법으로 읽는다. 읽는 차례대로 번호를 붙이면 이렇게 된다.

![회원을 읽어 전남만 남기고, 회원마다 주문을 찾아 결제된 것만 남긴 뒤 이어서 1,507행을 내는 다섯 단계](/images/study-database/42-tree-order-light.png)
![회원을 읽어 전남만 남기고, 회원마다 주문을 찾아 결제된 것만 남긴 뒤 이어서 1,507행을 내는 다섯 단계](/images/study-database/42-tree-order-dark.png)

1번에서 회원을 통째로 읽고 2번에서 전남만 남긴다. 남은 회원 하나마다 3번이 인덱스에서 그 회원의 주문을 찾고, 4번이 결제된 것만 통과시킨다. 5번은 회원과 주문을 이어 답으로 내보낸다. 바깥에서 한 행을 들고 안쪽을 찾아가는 일을 되풀이한다고 해서 중첩 루프(nested loop)라고 부르는데, [43장](/study/database/43-join-algorithms)에서 자세히 본다.

### 괄호 둘

줄마다 괄호가 둘씩 있다. 앞의 것은 어림이고, `actual`로 시작하는 뒤의 것이 실제다.

앞 괄호의 `rows`는 그 단계가 내놓을 행의 수다. 41장의 그림에서는 회원을 읽는 줄 하나에 298,685와 10퍼센트가 함께 적혀 있었다. 여기서는 두 줄로 풀려서, 1번이 298,685행을 내놓고 2번이 그 가운데 29,869행을 내놓는다.

뒤 괄호의 `actual time`에는 수가 둘이다. 첫 행이 나올 때까지와 마지막 행이 나올 때까지 걸린 시간이고, 단위는 밀리초다. 안쪽 단계의 시간이 바깥에 모두 들어 있으므로 맨 윗줄의 427이 쿼리 전체의 시간이다.

끝의 `loops`는 그 단계를 몇 번 되풀이했는지다. 여기서 실수하기 쉽다. 시간과 행의 수는 [한 번 돌 때의 평균](https://dev.mysql.com/doc/refman/8.4/en/explain.html)으로 적히기 때문이다. 4번 줄의 0.00408밀리초는 아주 작아 보이지만 90,024번 돌았으니 곱하면 367밀리초가 된다.

![전체 427밀리초 가운데 회원을 읽는 데 52밀리초, 주문을 9만 번 찾는 데 367밀리초가 든 막대](/images/study-database/42-where-time-light.png)
![전체 427밀리초 가운데 회원을 읽는 데 52밀리초, 주문을 9만 번 찾는 데 367밀리초가 든 막대](/images/study-database/42-where-time-dark.png)

전체의 9할 가까이가 가장 작아 보이던 줄에서 들었다. 행의 수도 마찬가지다. 0.0167은 회원 하나에 결제된 주문이 평균 0.0167건이라는 말이고, 90,024를 곱해야 답인 1,507에 가까워진다.

### 정말 몇 행을 읽었나

13장에서 `OFFSET 100000`이 100,020행을 읽는다고 적고, 묻는 법은 뒤로 미뤘다. 이제 물어볼 수 있다.

```sql
EXPLAIN ANALYZE
SELECT id, member_id, ordered_at, status
FROM orders
ORDER BY id DESC
LIMIT 20 OFFSET 100000;
```

```text
-> Limit/Offset: 20/100000 row(s)
       (cost=1076 rows=20) (actual time=14.5..14.5 rows=20 loops=1)
    -> Index scan on orders using PRIMARY (reverse)
           (cost=1076 rows=100020) (actual time=0.184..11.9 rows=100020 loops=1)
```

안쪽 줄이 테이블에서 100,020행을 읽었고, 바깥 줄이 그 가운데 스무 행만 남겼다. 읽은 행이 궁금하면 이렇게 가장 안쪽 줄에서 실제 `rows`에 `loops`를 곱한다. 11장에서 `LIMIT 2`가 일곱 행 만에 멈춘 것도 같은 방법으로 확인된다. 상품을 읽는 줄에 어림은 1,000, 실제는 7이라고 나온다.

이 명령을 붙일 수 없는 문장도 있다. 4절에서 볼, 테이블 하나를 고치는 `UPDATE`와 `DELETE`가 그렇다. 그럴 때는 스토리지 엔진에 행을 달라고 한 횟수를 본다. 연결마다 따로 쌓이는 값이라 문장을 돌리기 전과 뒤에 한 번씩 읽어 뺀다.

```sql
SHOW SESSION STATUS LIKE 'Handler_read%';
```

`OFFSET` 쿼리의 앞뒤로 읽어 보니 인덱스를 거꾸로 읽은 횟수인 [`Handler_read_prev`](https://dev.mysql.com/doc/refman/8.4/en/server-status-variables.html)가 100,019만큼 늘었다. 맨 끝으로 찾아가 읽은 첫 행은 `Handler_read_last`가 따로 센다. 둘을 더하면 100,020이다. 풀 테이블 스캔이라면 `Handler_read_rnd_next`가 는다.

## 2. 예상이 빗나간 자리

트럭 쿼리로 돌아가 어림과 실제를 나란히 놓아 보자. 3번과 4번은 한 번에 나온 행의 수다.

| 단계 | 어림한 행 | 실제 행 |
|---|---:|---:|
| 1. 회원을 읽는다 | 298,685 | 300,000 |
| 2. 전남만 남긴다 | 29,869 | 90,024 |
| 3. 주문을 찾는다 | 3.72 | 3.36 |
| 4. 결제된 것만 남긴다 | 0.372 | 0.0167 |
| 5. 둘을 잇는다 | 11,097 | 1,507 |

맨 윗단계인 5번이 일곱 배 빗나갔지만 거기부터 볼 일은 아니다. 바깥 단계의 어림은 안쪽 단계의 어림을 곱해 만든 것이라, 안쪽이 틀리면 저절로 틀린다. 안쪽부터 올라오며 처음 벌어진 자리를 찾는다. 1번은 맞았고 2번에서 세 배가 벌어졌다. 3번은 맞았고 4번에서 스물두 배가 벌어졌다.

빗나간 두 단계에는 같은 점이 있다. `region`도 `status`도 인덱스와 히스토그램이 없는 컬럼이다. 옵티마이저는 둘 다 10퍼센트로 찍었다. 소라가 미리 알고 있지 않았더라도 이 표가 그 자리를 짚어 준다.

2번의 까닭부터 없애 본다. `region`에 히스토그램을 만들고 다시 돌리면 트리가 통째로 바뀐다.

```sql
ANALYZE TABLE member UPDATE HISTOGRAM ON region;
```

```text
-> Nested loop inner join
       (cost=135606 rows=30001) (actual time=129..139 rows=1507 loops=1)
    -> Filter: (o.`status` = 'paid')
           (cost=100642 rows=99897) (actual time=129..130 rows=5000 loops=1)
        -> Table scan on o
               (cost=100642 rows=998966) (actual time=0.135..92.7 rows=1e+6 loops=1)
    -> Filter: (m.region = '전남')
           (cost=0.25 rows=0.3) (actual time=0.00172..0.00174 rows=0.301 loops=5000)
        -> Single-row index lookup on m using PRIMARY (id=o.member_id)
               (cost=0.25 rows=1) (actual time=0.0015..0.00151 rows=1 loops=5000)
```

이번에는 주문을 먼저 읽어 결제된 5,000건을 남기고, 그 주문마다 회원을 찾아갔다. `1e+6`은 100만을 짧게 적은 것이다. 되풀이가 9만 번에서 5천 번으로 줄었고, 전남을 남기는 줄은 0.3과 0.301로 맞아떨어졌다.

`status`를 거르는 줄은 여전히 99,897과 5,000으로 스무 배 어긋나 있다. 하지만 고른 길이 맞으니 그냥 둔다. 어림이 틀린 곳을 모두 고치려는 것이 아니다. 틀린 어림 때문에 느린 길로 갔을 때 고친다.

### 얼마나 벌어지면 의심하나

넓은 구간은 원래 두 배쯤 크게 어림한다(40장). 그러니 두세 배는 흔하고, 글쓴이는 열 배를 넘으면 까닭을 찾아본다. 문서에 적힌 기준이 아니라 어림잡는 눈금이다. 전남처럼 세 배로도 길이 뒤집히는 일이 있으니, 배수만 보지 말고 시간이 많이 든 줄부터 본다.

`LIMIT`이 있으면 읽는 법이 조금 다르다. 스무 행이 차서 일찍 멈췄다면 실제가 어림보다 훨씬 작게 나오는 것이 정상이다. 걱정할 것은 반대쪽이다. 40장에서 `LIMIT 20`을 붙여 느려진 단골의 주문을 이렇게 돌려 보면, 번호의 차례로 읽는 줄에 어림은 543, 실제는 996,064라고 나온다. 멈출 줄 알았는데 멈추지 못한 것이 한눈에 보인다.

## 3. PostgreSQL의 실행 계획

PostgreSQL의 `EXPLAIN`은 처음부터 트리로 나오고, 실제로 재려면 괄호 안에 `ANALYZE`를 적는다. 1042번 회원의 주문을 물어보자.

```sql
EXPLAIN (ANALYZE)
SELECT id, ordered_at, status
FROM orders
WHERE member_id = 1042;
```

```text
Bitmap Heap Scan on orders
    (cost=4.48..31.92 rows=7 width=21) (actual time=0.015..0.034 rows=21.00 loops=1)
  Recheck Cond: (member_id = 1042)
  Heap Blocks: exact=21
  Buffers: shared hit=24
  ->  Bitmap Index Scan on idx_member_ordered
          (cost=0.00..4.48 rows=7 width=0) (actual time=0.008..0.009 rows=21.00 loops=1)
        Index Cond: (member_id = 1042)
        Index Searches: 1
        Buffers: shared hit=3
Planning Time: 0.041 ms
Execution Time: 0.042 ms
```

읽는 차례는 같다. 안쪽의 `Bitmap Index Scan`이 인덱스에서 1042번의 항목 21개를 찾아, 그 행이 있는 자리마다 표시를 해 둔다. 자리 하나에 한 칸씩 표시하는 이런 표가 비트맵(bitmap)이다. 바깥의 `Bitmap Heap Scan`은 표시된 곳을 [페이지의 차례로](https://www.postgresql.org/docs/18/using-explain.html) 읽는다. 찾는 행이 한 페이지에 여럿 있어도 그 페이지를 한 번만 펴면 된다. 힙(heap)은 PostgreSQL이 테이블을 저장하는 모양의 이름이다(35장). 이렇게 단계 하나하나를 PostgreSQL에서는 노드(node)라고 부른다.

`Heap Blocks`는 그렇게 편 테이블 페이지의 수다. `exact`는 어느 행인지까지 표시했다는 말이다. 찾은 행이 아주 많아 메모리가 모자라면 어느 페이지인지만 표시해 둔다. 그때는 페이지에 있는 행을 모두 조건에 다시 대어 보아야 하는데, 그 조건이 `Recheck Cond`에 적혀 있다. 여기서는 스물한 행뿐이라 다시 볼 일이 없었다.

괄호에서 다른 것은 둘이다. `cost`에 수가 둘인 것은 첫 행을 내놓기까지와 끝까지의 비용을 나눠 적어서다. `width`는 한 행의 평균 바이트 수다. 시간과 행의 수가 되풀이한 평균인 것은 MySQL과 같다. 실제 행이 `21.00`처럼 소수로 나오는 것도 그래서다.

### Buffers: 페이지로 세기

`Buffers`는 그 노드까지 페이지를 몇 번 찾았는지다. `hit`는 공유 버퍼에 있던 것이고, 밖에서 읽어 온 것이 있으면 `read`로 따로 적힌다(33장). 인덱스에서 3번, 테이블에서 21번을 찾아 24번이다. 시간처럼 여기에도 안쪽 노드의 수가 들어 있다.

PostgreSQL 18부터는 `ANALYZE`만 적어도 이 줄이 [저절로 나온다](https://www.postgresql.org/docs/18/using-explain.html). 그 전 판에서는 `EXPLAIN (ANALYZE, BUFFERS)`라고 적는다. 걸린 시간은 잴 때마다 흔들리지만 찾은 페이지의 수는 같은 계획이면 거의 같다. 고치기 전과 뒤를 견줄 때는 이쪽이 더 믿을 만하다.

### 같은 트럭, 다른 길

트럭 쿼리도 물어본다. 그냥 돌리면 여러 일꾼이 테이블을 나눠 읽는 모양이 나와 복잡해지니, 이 연결에서만 혼자 읽게 해 두었다. 계획을 세우는 데 든 시간을 적은 줄은 뺐다.

```sql
SET max_parallel_workers_per_gather = 0;

EXPLAIN (ANALYZE)
SELECT o.id, m.name
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.status = 'paid'
  AND m.region = '전남';
```

```text
Hash Join
    (cost=8281.00..28213.79 rows=1688 width=21) (actual time=52.930..53.919 rows=1507.00 loops=1)
  Hash Cond: (o.member_id = m.id)
  Buffers: shared hit=10825
  ->  Seq Scan on orders o
          (cost=0.00..19918.00 rows=5633 width=16) (actual time=32.801..33.046 rows=5000.00 loops=1)
        Filter: ((status)::text = 'paid'::text)
        Rows Removed by Filter: 995000
        Buffers: shared hit=7418
  ->  Hash
          (cost=7157.00..7157.00 rows=89920 width=21) (actual time=20.105..20.105 rows=90024.00 loops=1)
        Buckets: 131072  Batches: 1  Memory Usage: 5948kB
        Buffers: shared hit=3407
        ->  Seq Scan on member m
                (cost=0.00..7157.00 rows=89920 width=21) (actual time=0.010..13.324 rows=90024.00 loops=1)
              Filter: ((region)::text = '전남'::text)
              Rows Removed by Filter: 209976
              Buffers: shared hit=3407
Execution Time: 53.980 ms
```

`Seq Scan`은 MySQL의 `ALL`과 같은 풀 테이블 스캔이다. 거른 조건은 `Filter`에, 읽고 나서 버린 행의 수는 `Rows Removed by Filter`에 적힌다. 결제된 5,000건을 얻으려고 995,000건을 버렸다. MySQL에서는 두 줄을 견주어 알아내던 수를 그대로 적어 주는 것이다.

길도 다르다. 두 테이블을 한 번씩만 읽고 `Hash Join`으로 이었다. 전남 회원을 메모리에 모아 두고 주문을 대어 보는 방법이라, 아래에 적힌 `Hash` 갈래가 먼저 돈다. 자세한 것은 43장의 이야기다. 여기서 눈여겨볼 것은 어림이다. 회원은 89,920과 90,024, 주문은 5,633과 5,000으로 거의 맞았다. 컬럼마다 통계를 저절로 모아 두니(40장) 히스토그램을 따로 만들지 않아도 처음부터 이만큼 맞힌다.

비용도 손으로 맞춰 볼 수 있다. 주문을 읽는 노드의 19,918은 페이지 7,418개에 1을 곱하고, 100만 행에 행을 다루는 0.01과 조건을 셈하는 0.0025를 곱해 모두 더한 값이다.

자주 나오는 노드를 41장에서 배운 말과 짝지어 두면 어느 쪽의 계획이든 읽을 수 있다.

| PostgreSQL의 노드 | 하는 일 | MySQL의 표에서는 |
|---|---|---|
| Seq Scan | 테이블 전체를 읽는다 | `ALL` |
| Index Scan | 인덱스로 찾아 테이블에 간다 | `const`, `ref`, `range` |
| Index Only Scan | 인덱스만 읽는다 | `Using index` |
| Bitmap Heap Scan | 자리를 모아 차례로 읽는다 | 짝이 없다 |
| Sort | 따로 정렬한다 | `Using filesort` |

비싼 쿼리에는 맨 끝에 `JIT`라는 덩어리가 붙기도 한다. 조건 같은 식을 기계어로 바꿔 빨리 셈하는 기능의 기록이고, PostgreSQL 19부터는 [기본으로 꺼져 있다](https://www.postgresql.org/docs/release/19.0/).

## 4. 조심할 것: 정말 실행된다

이름은 설명이지만 하는 일은 실행이다. 돌리기 전에 세 가지를 생각한다.

첫째, 쿼리가 걸리는 만큼 걸린다. 10분짜리 쿼리는 여기서도 10분이다. 그래서 `EXPLAIN`으로 계획부터 보고, 끝이 보이지 않는 쿼리라면 시간을 정해 두고 돌린다.

```sql
SET SESSION max_execution_time = 2000;
```

단위는 밀리초다. MySQL은 2초가 지나면 멈추고 그때까지 잰 트리를 보여 준다. 끝까지 가지 않아도 어느 줄이 되풀이되며 시간을 쓰는지는 대개 이만해도 보인다. 다 보았으면 0으로 되돌린다. PostgreSQL에는 `statement_timeout`이 있는데, 시간이 다 되면 트리 없이 오류만 낸다.

### 고치는 문장에 붙이면

둘째, PostgreSQL에서는 고치는 문장이 정말 고친다. 상품 2번의 재고는 27이다.

```sql
BEGIN;

EXPLAIN (ANALYZE)
UPDATE product
SET stock = stock + 1
WHERE id = 2;

SELECT stock
FROM product
WHERE id = 2;

ROLLBACK;
```

계획을 보려고 했을 뿐인데 가운데의 `SELECT`에서 28이 나온다. `ROLLBACK`으로 되돌렸으니 27로 돌아온다. `BEGIN` 없이 돌렸다면 28로 남는다. `DELETE`였다면 행이 없어졌을 것이다. PostgreSQL의 문서도 고치는 문장은 [이렇게 감싸라고](https://www.postgresql.org/docs/18/using-explain.html) 권한다.

MySQL은 사정이 다르다. 테이블 하나를 고치는 `UPDATE`와 `DELETE`에는 붙일 수 없어서 `<not executable by iterator executor>`라는 한 줄만 나온다. 이럴 때 1절의 `Handler_read`가 쓸모 있다. 여러 테이블을 잇는 `UPDATE`와 `DELETE`에는 붙일 수 있는데, 8.4에서 돌려 보니 읽는 일만 하고 행은 바꾸지 않았다. 소스에도 [지금은 고치지 않는다](https://github.com/mysql/mysql-server/blob/mysql-8.4.13/sql/sql_update.cc)고 적혀 있다.

그렇다고 마음 놓고 돌릴 것은 아니다. 고치지 않아도 고칠 행을 잠그기 때문에, 운영 중이라면 같은 행을 고치려는 손님이 기다린다([49장](/study/database/49-locks)). "지금은"이라는 말은 나중에 달라질 수 있다는 뜻이기도 하다. 어느 데이터베이스에서든 고치는 문장이면 `BEGIN`과 `ROLLBACK`으로 감싸는 버릇을 들인다.

### 재는 일에도 품이 든다

셋째, 재느라 조금 더 걸린다. 히스토그램을 만든 뒤의 트럭 쿼리는 그냥 돌리면 0.09초인데, 앞에 실은 트리의 맨 윗줄은 139밀리초였다. 100만 행이 단계를 지날 때마다 시계를 들여다보아서다. 히스토그램을 만들기 전의 느린 쪽도 번갈아 여러 번 재어 보면 1할 남짓 늘지만, 잴 때마다 흔들리는 폭이 그보다 커서 티가 나지 않는다. 1절의 트리가 40장에서 그냥 돌린 0.47초보다 짧은 427밀리초로 나온 것도 그래서다. 답을 앱까지 보내는 시간은 반대로 빠져 있다. 그러니 트리의 시간은 쿼리의 속도로 옮겨 적지 않는다. 어느 단계에서 많이 들었는지 비율을 볼 때 쓴다.

만들었던 히스토그램은 지우고 다음 장으로 간다.

```sql
ANALYZE TABLE member DROP HISTOGRAM ON region;
```

::: tip 핵심 정리
- `EXPLAIN ANALYZE`는 쿼리를 정말로 돌려, 단계마다 어림 옆에 실제로 나온 행과 걸린 시간을 적는다.
- 트리는 안쪽에서 바깥쪽으로 읽고, 갈래가 나뉘면 위 갈래부터 끝까지 읽는다. 시간과 행의 수는 한 번의 평균이므로 `loops`를 곱해야 한다.
- 읽은 행은 가장 안쪽 줄의 실제 `rows`에 `loops`를 곱한 수다. 붙일 수 없는 문장이면 `Handler_read`의 앞뒤 차이를 본다.
- 어림과 실제는 안쪽부터 견주어 처음 벌어진 줄을 찾는다. 틀린 어림 때문에 느린 길로 갔을 때만 고친다.
- PostgreSQL은 찾은 페이지의 수를 `Buffers`로 알려 준다. 시간보다 덜 흔들려 전과 뒤를 견주기 좋다.
- PostgreSQL에서는 고치는 문장이 정말 고친다. `BEGIN`과 `ROLLBACK`으로 감싼다.
:::

## 문제로 확인하기

::: quiz 확인
어떤 쿼리의 트리에 아래 줄이 있다. 이 단계에서 모두 몇 밀리초가 들었는가?

```text
-> Index lookup on i using PRIMARY (order_id=o.id)
       (cost=0.35 rows=1.5) (actual time=0.002..0.005 rows=2 loops=40000)
```

답: 200 | 200밀리초 | 200ms | 0.2초

`actual time`의 뒤쪽 수인 0.005밀리초가 한 번 도는 데 걸린 평균이다. 40,000번 되풀이했으니 곱하면 200밀리초다.

0.005라고 답했다면 `loops`를 빠뜨린 것이다. 읽은 행도 2가 아니라 80,000이다.
:::

::: quiz 확인
최근에 가입한 회원의 주문을 뽑는 쿼리를 돌렸다. 괄호에서 행의 수만 남겼다. 까닭을 찾으려면 어느 줄부터 보아야 하나?

```text
-> Nested loop inner join                      (rows=369880) (actual rows=10346 loops=1)
    -> Filter: (m.joined_on >= '2024-12-01')   (rows=99552)  (actual rows=6164 loops=1)
        -> Table scan on m                     (rows=298685) (actual rows=300000 loops=1)
    -> Covering index lookup on o              (rows=3.72)   (actual rows=1.68 loops=6164)
```

1. `Filter`. 안쪽부터 올라올 때 처음으로 크게 벌어진 줄이다
2. `Nested loop inner join`. 가장 크게 빗나갔다
3. `Table scan on m`. 가장 많은 행을 읽었다
4. `Covering index lookup on o`. 가장 여러 번 되풀이했다

답: 1

회원을 읽는 줄은 거의 맞았고, 가입한 날로 거르는 줄에서 열여섯 배가 벌어졌다. `joined_on`에는 인덱스도 히스토그램도 없어서 정해 둔 비율인 33.33퍼센트로 찍은 것이다.

맨 윗줄이 서른여섯 배 빗나간 것은 이 어림이 곱해져 올라온 결과다. 되풀이한 횟수와 읽은 행이 많은 것은 시간이 어디서 들었는지 볼 때 쓰고, 어림이 왜 틀렸는지는 알려 주지 않는다.
:::

::: quiz 확인
개발자가 운영 중인 PostgreSQL에서 오래된 취소 주문을 지우는 문장이 얼마나 걸릴지 궁금해졌다. `BEGIN` 없이 아래를 한 번 돌렸다. 무슨 일이 생기는가?

```text
EXPLAIN (ANALYZE)
DELETE FROM orders
WHERE status = 'canceled'
  AND ordered_at < '2026-01-01';
```

1. 계획만 나오고 행은 그대로다
2. 시간을 잰 다음 데이터베이스가 스스로 되돌려 행은 그대로다
3. 조건에 맞는 주문을 읽기만 하고 지우는 단계는 건너뛴다
4. 계획과 시간이 나오고, 조건에 맞는 주문이 정말 지워진다

답: 4

`ANALYZE`가 붙으면 문장을 끝까지 실행한다. 트랜잭션으로 감싸지 않았으니 끝나는 대로 확정되어 되돌릴 수도 없다. 재 보고 싶다면 `BEGIN`으로 열고, 결과를 본 다음 `ROLLBACK`한다. 그동안 지울 행이 잠긴다는 것도 생각해야 한다.

1번은 `ANALYZE`를 뺀 `EXPLAIN`의 이야기다. 읽기만 하고 고치는 단계를 건너뛰는 것은 MySQL 8.4가 여러 테이블을 잇는 문장에서 보이는 모습이고, PostgreSQL은 그렇지 않다.
:::

## 다음 챕터

트럭 쿼리를 MySQL은 중첩 루프로, PostgreSQL은 해시 조인으로 이었다. [JOIN은 어떻게 실행되나](/study/database/43-join-algorithms)에서는 이 두 방법과 정렬 병합까지 셋을 견주고, 언제 어느 것이 빠른지 재어 본다.
