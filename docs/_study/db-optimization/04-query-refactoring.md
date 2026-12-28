---
title: "쿼리 리팩토링: 서브쿼리, 페이징, 커버링 인덱스, LATERAL"
description: "결과는 그대로 두고 쿼리 모양만 바꿔 DB가 읽는 양을 줄이는 네 가지 기법(상관 서브쿼리를 JOIN으로, OFFSET 대신 Keyset 페이징, 커버링 인덱스와 지연 조인, LATERAL JOIN)을 MySQL과 PostgreSQL 실행 계획으로 익힌다."
date: 2026-04-14
tags: [DB최적화, 쿼리리팩토링, 페이징, CoveringIndex]
prev: /study/db-optimization/03-n-plus-one
next: /study/db-optimization/05-soft-delete
---

# 쿼리 리팩토링: 서브쿼리, 페이징, 커버링 인덱스, LATERAL

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) OFFSET 페이징이 깊은 페이지에서 느린 이유는?
OFFSET은 앞의 행을 건너뛰는 것이 아니라 실제로 읽은 뒤 버리기 때문이다. `LIMIT 10 OFFSET 100000`은 정렬 순서대로 100,010행을 읽고, 앞의 100,000행을 버린 다음 10행만 돌려준다. 그래서 비용이 OFFSET + LIMIT에 비례하고, 페이지 번호가 커질수록 선형으로 느려진다.

정렬 컬럼에 인덱스가 있어도 마찬가지다. B+Tree 인덱스는 "n번째 항목"으로 바로 건너뛰는 기능이 없어서 정렬 순서대로 하나씩 세어 가야 한다. 주문 30만 행에서 재 보면 PostgreSQL 18은 OFFSET 0에서 10행, OFFSET 290,000에서 290,010행을 읽었다(0.03ms → 26ms). MySQL 8.4는 OFFSET이 10,000이 되자 옵티마이저가 인덱스를 버리고 30만 행 풀 테이블 스캔 + 정렬로 바꿨다. 읽은 인덱스 항목마다 테이블을 다시 찾아가는 비용을 크게 보기 때문이다.

해결책은 Keyset 페이징(마지막으로 본 값 다음부터 읽기)과, 임의 페이지 이동이 꼭 필요할 때 쓰는 커버링 인덱스 지연 조인이다.

면접 팁: "건너뛰는 게 아니라 읽고 버린다"는 한 문장이 핵심이다. 여기에 대안(Keyset)과 그 한계까지 이어서 말하면 좋다.
:::

::: details Q2. (기본) Keyset(Seek) 페이징은 어떻게 구현하고, 한계는 무엇인가?
마지막으로 읽은 행의 정렬 키 값을 기억했다가, 다음 페이지를 "그 값보다 뒤"라는 WHERE 조건으로 찾는 방식이다. 커서 기반 페이징이라고도 한다.

```sql
SELECT id, title FROM posts
WHERE id < :last_id       -- 앞 페이지의 마지막 id
ORDER BY id DESC
LIMIT 10;
```

정렬 키에 인덱스가 있으면 B+Tree에서 `:last_id` 위치로 바로 내려가 10행만 읽는다. 그래서 몇 번째 페이지든 일정하게 빠르다. 게시글 30만 행의 뒤쪽 위치에서 Keyset은 두 DBMS 모두 0.2ms 아래였고, 같은 위치를 OFFSET으로 읽으면 PostgreSQL 66ms, MySQL 1.6초였다.

한계는 세 가지다. (1) "37페이지로 이동"처럼 임의 페이지로 바로 갈 수 없다. 앞 페이지의 마지막 값이 있어야 하므로 무한 스크롤이나 "더 보기"에 맞다. (2) 정렬 키가 유일해야 한다. 같은 값이 페이지 경계에 걸리면 행이 빠지거나 두 번 나온다. 그래서 `(created_at, id)`처럼 유일한 컬럼을 덧붙인다. (3) 정렬 기준이 바뀌면 커서와 인덱스도 함께 바꿔야 하고, 전체 페이지 수를 보여 주기 어렵다.
:::

::: details Q3. (기본) 커버링 인덱스란 무엇이고 왜 빠른가?
쿼리에 필요한 컬럼(WHERE, ORDER BY, SELECT에 나오는 컬럼)을 모두 담고 있어서, 테이블을 읽지 않고 인덱스만으로 답할 수 있는 인덱스다.

보통 인덱스 조회는 두 단계다. 인덱스에서 조건에 맞는 행의 위치(MySQL InnoDB는 PK 값, PostgreSQL은 힙의 물리 위치)를 찾고, 그 위치로 테이블을 다시 찾아가 나머지 컬럼을 읽는다. 두 번째 단계는 행마다 흩어진 페이지를 읽는 랜덤 I/O라서 읽는 행이 많을수록 비싸다. 커버링 인덱스는 이 두 번째 단계를 없앤다.

실행 계획에서는 MySQL이 Extra 칸의 `Using index`, PostgreSQL이 `Index Only Scan`으로 보여 준다. 단점은 인덱스가 커지고, INSERT/UPDATE 때 고칠 인덱스가 늘어 쓰기가 느려진다는 점이다. InnoDB의 세컨더리 인덱스에는 PK 컬럼이 자동으로 들어 있어서 PK는 따로 넣지 않아도 덮인다. PostgreSQL은 그렇지 않으므로 필요한 컬럼을 명시하거나 `INCLUDE`로 덧붙인다.
:::

::: details Q4. (기본) 상관 서브쿼리를 JOIN으로 바꾸면 왜 빨라지는가?
상관 서브쿼리는 바깥 쿼리의 행마다 다시 실행되지만, JOIN으로 바꾸면 필요한 집계를 한 번만 계산해 붙이기 때문이다.

"자기 카테고리 평균보다 비싼 상품"을 상관 서브쿼리로 쓰면 상품 50,000개마다 그 카테고리의 평균을 다시 계산한다. 카테고리마다 500행이 있으니 서브쿼리 50,000번 × 500행 = 2,500만 행을 읽는다. 카테고리별 평균을 GROUP BY로 한 번 구해 파생 테이블(FROM 절의 서브쿼리 결과)로 만든 뒤 JOIN하면 집계는 1번이다. 실측에서 MySQL 8.4는 약 15~17초가 약 55ms로, PostgreSQL 18은 약 9~19초가 약 15~21ms로 줄었다.

모든 서브쿼리가 느린 것은 아니다. IN, EXISTS 서브쿼리는 두 DBMS 모두 세미 조인으로 바꿔 처리하는 경우가 많다. 느린 것은 주로 행마다 집계를 다시 하는 스칼라 상관 서브쿼리다. 바꾼 뒤에는 EXPLAIN ANALYZE에서 서브쿼리 실행 횟수(loops)가 줄었는지 확인한다.
:::

::: details Q5. (심화) 커버링 인덱스로 깊은 OFFSET 페이징을 빠르게 하는 방법은?
지연 조인(deferred join)이다. OFFSET으로 건너뛰는 일은 커버링 인덱스 안에서만 하고, 테이블에서는 마지막 10행만 읽도록 쿼리를 둘로 나눈다.

```sql
SELECT o.* FROM orders o
JOIN (SELECT id FROM orders
      ORDER BY created_at DESC
      LIMIT 10 OFFSET 100000) t ON o.id = t.id
ORDER BY o.created_at DESC;
```

안쪽 쿼리에는 정렬 컬럼과 id만 필요하므로 인덱스만 읽는다(InnoDB는 세컨더리 인덱스에 PK가 들어 있어 `(created_at)` 인덱스로 충분하고, PostgreSQL은 `(created_at, id)` 인덱스가 필요하다). 버리는 100,000건이 테이블 행이 아니라 인덱스 항목이라 가볍다. 바깥 JOIN은 PK로 10행만 테이블에서 읽는다. MySQL 8.4 실측에서 OFFSET 100,000이 약 0.5초(옵티마이저가 고른 풀 스캔 + 정렬)에서 19ms로 줄었다.

다만 인덱스를 OFFSET만큼 세어 가는 일은 남으므로 비용이 OFFSET에 비례한다는 성질은 그대로다. 페이지 번호로 이동하는 화면이 꼭 필요할 때 쓰는 차선책이고, 가능하면 Keyset 페이징이 낫다.
:::

::: details Q6. (심화) Keyset 페이징에서 정렬 키가 유일하지 않으면 무슨 문제가 생기는가?
페이지 경계에 같은 값이 걸리면 행이 빠지거나 두 번 나온다. 그래서 유일한 컬럼(보통 PK)을 정렬 기준과 커서에 덧붙인다.

`created_at`이 같은 주문 두 건(299997, 299996)이 있고 첫 페이지가 299997에서 끝났다고 하자. 다음 페이지를 `WHERE created_at < :last_created_at`으로 찾으면 299996은 `created_at`이 같아서 조건을 통과하지 못하고 영영 빠진다(실측). `<=`로 바꾸면 이번에는 299997이 두 번 나온다. 정답은 `(created_at, id)` 쌍으로 비교하는 것이다.

```sql
WHERE created_at < :c OR (created_at = :c AND id < :id)
ORDER BY created_at DESC, id DESC
```

PostgreSQL은 `(created_at, id) < (:c, :id)` 같은 행 비교를 인덱스 조건으로 그대로 쓴다. MySQL 8.4는 행 비교 형태에는 범위 스캔을 쓰지 않고 인덱스를 처음부터 훑었으므로(실측 29만 항목), 위처럼 OR로 풀어 쓴다. 인덱스도 `(created_at, id)` 순서로 만든다.
:::

::: details Q7. (심화) LATERAL JOIN은 무엇이고 언제 유용한가?
FROM 절의 서브쿼리가 앞에 나온 테이블의 현재 행을 참조할 수 있게 하는 조인이다. 바깥 행마다 서브쿼리를 한 번씩 실행하는 반복문처럼 동작한다.

대표 용도는 그룹별 상위 N개(Top-N)다. 카테고리마다 최신 상품 3개를 구할 때 LATERAL 안에서 `WHERE category_id = c.id ORDER BY created_at DESC LIMIT 3`을 쓰면, `(category_id, created_at)` 인덱스가 있을 때 카테고리마다 3행만 읽고 멈춘다. 윈도우 함수(ROW_NUMBER)는 모든 행에 순위를 매기려고 전체를 정렬한 뒤 걸러 낸다. 상품 50,000개, 카테고리 100개에서 PostgreSQL 18은 LATERAL 0.4ms, 윈도우 함수 21ms였다.

그룹 수가 많고 그룹마다 적은 수만 필요하며, (그룹 키, 정렬 키) 복합 인덱스가 있을 때 유리하다. PostgreSQL은 9.3, MySQL은 8.0.14부터 지원한다. MySQL 8.4 실측에서는 LATERAL 안의 `ORDER BY ... LIMIT`이 인덱스 순서를 쓰지 않고 카테고리마다 500행을 모두 읽어 정렬했으므로(약 25~29ms, 윈도우 함수 93ms), 실행 계획을 꼭 확인한다.
:::

::: details Q8. (심화) PostgreSQL에서 커버링 인덱스를 만들었는데 Index Only Scan이 안 나오거나 Heap Fetches가 큰 이유는?
PostgreSQL의 인덱스에는 "이 행이 지금 트랜잭션에게 보이는가(가시성)"라는 정보가 없기 때문이다. 그래서 Index Only Scan은 visibility map(테이블 페이지마다 "이 페이지의 행은 모두에게 보인다", 즉 all-visible인지 표시한 지도)이 all-visible이라고 표시한 페이지에서만 테이블 읽기를 건너뛴다. 표시가 없는 페이지는 결국 테이블(힙)을 읽어 확인하고, 그 횟수가 `Heap Fetches`다. visibility map은 VACUUM이 채운다.

실측에서 30만 행을 넣고 ANALYZE만 한 상태에서는 커버링 인덱스가 있어도 옵티마이저가 Bitmap Heap Scan을 골랐다. VACUUM 뒤에야 `Index Only Scan ... Heap Fetches: 0`이 나왔다. 그 뒤 해당 8행을 UPDATE하자 `Heap Fetches: 16`(옛 버전 8개 + 새 버전 8개)이 됐고, 다시 VACUUM하자 0으로 돌아왔다.

즉 갱신이 잦은 테이블에서 autovacuum이 따라잡지 못하면 Index Only Scan의 이득이 줄어든다. 대량 적재 직후에는 VACUUM(ANALYZE)를 직접 돌리고, `Heap Fetches` 값을 함께 본다.
:::

::: info 학습 목표
- 상관 서브쿼리가 느린 이유를 설명하고, 집계 파생 테이블 + JOIN으로 바꿀 수 있다.
- OFFSET 페이징이 깊은 페이지에서 느려지는 이유를 실행 계획으로 설명하고, Keyset 페이징으로 바꿀 수 있다.
- 커버링 인덱스로 테이블 접근을 없애고, 실행 계획에서 `Using index`와 `Index Only Scan`을 확인할 수 있다.
- 지연 조인으로 OFFSET 페이징을 빠르게 하는 원리를 설명할 수 있다.
- LATERAL JOIN으로 그룹별 상위 N개를 효율적으로 구할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 20장 쿼리 속의 쿼리: 서브쿼리](/study/database/20-subquery), [데이터베이스 41장 EXPLAIN 읽기](/study/database/41-explain), [데이터베이스 42장 예상 말고 실제: EXPLAIN ANALYZE](/study/database/42-explain-analyze), [데이터베이스 36장 여러 컬럼 인덱스와 커버링 인덱스](/study/database/36-composite-covering)
- 이 장에서 처음 나오는 말
  - 상관 서브쿼리: 바깥 쿼리의 컬럼을 참조해서, 바깥 행마다 다시 계산해야 하는 서브쿼리
  - 파생 테이블(derived table): FROM 절에 쓴 서브쿼리의 결과. 쿼리 안에서 임시 테이블처럼 쓴다
  - OFFSET 페이징: `LIMIT 10 OFFSET 20`처럼 앞의 행 수를 건너뛰어 페이지를 나누는 방식
  - Keyset 페이징: 마지막으로 본 행의 값 다음부터 읽어 페이지를 나누는 방식. Seek, 커서 기반 페이징이라고도 한다
  - 커버링 인덱스: 쿼리에 필요한 컬럼을 모두 담아 테이블을 읽지 않아도 되는 인덱스
  - LATERAL: FROM 절의 서브쿼리가 앞 테이블의 현재 행을 참조하게 하는 키워드
:::

두꺼운 책에서 100쪽을 펼 때 1쪽부터 한 장씩 넘기며 세는 사람은 없다. 쪽 번호를 보고 바로 펴거나, 어제 끼워 둔 책갈피로 바로 간다. 그런데 SQL은 쓰는 모양에 따라 DB에게 "1쪽부터 세어 와"라고 시키기도 한다. 쿼리 리팩토링은 결과는 그대로 두고 쿼리의 모양만 바꿔서 DB가 읽는 양을 줄이는 일이다. 이 장은 실무에서 효과가 큰 네 가지(상관 서브쿼리를 JOIN으로, OFFSET 대신 Keyset, 커버링 인덱스와 지연 조인, LATERAL JOIN)를 실제 실행 계획과 함께 본다.

::: info 이 장의 실험 환경
실행 계획과 시간은 MySQL 8.4.13과 PostgreSQL 18.6(둘 다 기본 설정, 버퍼 크기 128MB)으로 얻었다. Apple M3 맥의 Docker(CPU 2개, 메모리 약 2GB)에서 돌렸다. 데이터는 상품 50,000행(카테고리 100개, 카테고리마다 500행), 주문 300,000행, 게시글 300,000행(행마다 약 300바이트 본문)이다. 시간은 같은 쿼리를 세 번 실행한 최솟값이다(따로 적은 것 제외). 같은 장비에서 다른 작업이 함께 돌아 시간이 실행마다 몇 배씩 흔들렸으므로, 시간보다 실행 계획의 "읽은 행 수"를 먼저 본다. 실행 계획은 `(cost=...)` 부분과 설명에 쓰지 않는 몇몇 줄을 줄여서 옮겼다.
:::

## 1. 서브쿼리 → JOIN 변환

서브쿼리는 읽기 쉽지만, 모양에 따라 바깥 쿼리의 행마다 다시 실행되어 매우 느려진다. 이 절에서는 그런 서브쿼리(상관 서브쿼리)를 알아보는 법과, 같은 결과를 내는 JOIN으로 바꾸는 법을 본다.

### 바탕: 서브쿼리와 상관 서브쿼리

서브쿼리는 쿼리 안에 괄호로 넣은 또 하나의 쿼리다([데이터베이스 20장 쿼리 속의 쿼리: 서브쿼리](/study/database/20-subquery)). 서브쿼리는 바깥 쿼리와의 관계에 따라 둘로 나뉜다.

| 종류 | 뜻 | 실행 횟수(개념상) |
|---|---|---|
| 비상관 서브쿼리 | 바깥 쿼리와 상관없이 혼자 실행할 수 있다. 예: `WHERE price > (SELECT AVG(price) FROM products)` | 1번 |
| 상관 서브쿼리 | 바깥 쿼리의 현재 행 값을 참조한다. 예: `WHERE category_id = p.category_id` | 바깥 행마다 1번 |

상관 서브쿼리는 3장의 N+1과 닮았다. 바깥 행 N개마다 안쪽 쿼리를 한 번씩 다시 돌린다. 다른 점은 이 반복이 애플리케이션이 아니라 DB 안에서 일어난다는 것뿐이다.

작은 예로 보자. 상품 5개가 카테고리 2개에 나뉘어 있다.

| id | category_id | name | price |
|---|---|---|---|
| 1 | 1 | 키보드 | 100 |
| 2 | 1 | 마우스 | 300 |
| 3 | 1 | 모니터 | 200 |
| 4 | 2 | 의자 | 50 |
| 5 | 2 | 책상 | 150 |

카테고리 1의 평균은 200, 카테고리 2의 평균은 100이다. "자기 카테고리 평균보다 비싼 상품"은 마우스(300 > 200)와 책상(150 > 100)이다. 아래 두 쿼리(상관 서브쿼리 버전과 JOIN 버전) 모두 sqlite3에서 이 두 행을 돌려준다.

| id | name | price |
|---|---|---|
| 2 | 마우스 | 300 |
| 5 | 책상 | 150 |

### 상관 서브쿼리의 문제

상관 서브쿼리(Correlated Subquery)는 외부 쿼리의 각 행에 대해 서브쿼리를 반복 실행한다. 시간 복잡도는 O(N × M)이다. 여기서 N은 바깥 쿼리가 읽는 행 수, M은 서브쿼리 한 번이 읽는 행 수다.

```sql
-- 상관 서브쿼리: 각 상품에 대해 서브쿼리를 반복 실행
SELECT p.id, p.name, p.price
FROM products p
WHERE p.price > (
    SELECT AVG(price)
    FROM products
    WHERE category_id = p.category_id   -- 외부 쿼리의 p.category_id 참조
);
```

줄 단위로 읽으면, 바깥 쿼리가 상품 `p`를 한 행씩 꺼낼 때마다 괄호 안의 쿼리가 "그 상품과 같은 카테고리"의 평균 가격을 새로 계산한다. 같은 카테고리의 상품이 500개면 같은 평균을 500번 다시 계산하는 셈이다.

실행 계획에서 다음과 같이 나타난다(간추린 모양).

```
-> Filter: (p.price > (select #2))
    -> Table scan on p  (rows: 50000)
        -> Select #2 (correlated)
            -> Aggregate: avg(price)
                -> Index lookup on products using idx_category
```

50,000개 상품이 있고 카테고리가 100개라면 서브쿼리가 최대 50,000번 실행된다. 실제로 그런지 MySQL 8.4에서 EXPLAIN ANALYZE로 확인했다. EXPLAIN ANALYZE는 쿼리를 실제로 실행하고 단계마다 실제 행 수(`rows`)와 반복 횟수(`loops`)를 붙여 보여 준다.

```text
-> Filter: (p.price > (select #2))  (actual time=57.9..17256 rows=24999 loops=1)
    -> Table scan on p  (actual time=4.19..30.3 rows=50000 loops=1)
    -> Select #2 (subquery in condition; dependent)
        -> Aggregate: avg(products.price)  (actual time=0.342..0.342 rows=1 loops=50000)
            -> Index lookup on products using idx_category (category_id=p.category_id)  (actual time=0.0315..0.315 rows=500 loops=50000)
```

`Select #2`가 `dependent`(바깥에 의존하는) 서브쿼리로 표시되고, 평균 계산(`Aggregate`)이 `loops=50000`, 즉 50,000번 돌았다. 한 번에 500행씩 읽었으니 모두 2,500만 행이다. 마지막 단계까지 17,256ms(약 17초)가 걸렸다. PostgreSQL 18도 같은 모양이다.

```text
Seq Scan on products p (actual time=21.329..19201.458 rows=24999.00 loops=1)
  Filter: (price > (SubPlan 1))
  Rows Removed by Filter: 25001
  SubPlan 1
    ->  Aggregate (actual time=0.382..0.382 rows=1.00 loops=50000)
          ->  Bitmap Heap Scan on products (actual time=0.047..0.322 rows=500.00 loops=50000)
                Recheck Cond: (category_id = p.category_id)
                Heap Blocks: exact=20840000
                ->  Bitmap Index Scan on idx_category (actual time=0.025..0.025 rows=500.00 loops=50000)
                      Index Cond: (category_id = p.category_id)
                      Index Searches: 50000
Execution Time: 19208.608 ms
```

PostgreSQL은 상관 서브쿼리를 `SubPlan`으로 표시한다. `loops=50000`이고, 테이블 페이지를 2,084만 번(`Heap Blocks: exact=20840000`) 읽었다. PostgreSQL 18의 행 수가 `24999.00`처럼 소수점으로 나오는 것은 18부터 바뀐 표시 방식이다.

### JOIN으로 변환

같은 카테고리의 평균은 몇 번을 계산해도 같다. 그러니 카테고리별 평균을 먼저 한 번만 계산해 두고, 상품에 붙여서 비교하면 된다.

```sql
-- JOIN + 집계로 변환: 카테고리별 평균을 1번만 계산
SELECT p.id, p.name, p.price
FROM products p
INNER JOIN (
    SELECT category_id, AVG(price) AS avg_price
    FROM products
    GROUP BY category_id
) cat_avg ON p.category_id = cat_avg.category_id
WHERE p.price > cat_avg.avg_price;
```

서브쿼리를 Derived Table로 먼저 집계한 후 JOIN한다. 집계는 1번만 실행되므로 O(N + M)이다. 파생 테이블(Derived Table)은 FROM 절에 쓴 서브쿼리의 결과로, 쿼리 안에서 이름(`cat_avg`)을 붙여 임시 테이블처럼 쓴다. 앞의 5행 예제라면 `cat_avg`는 다음 2행이다.

| category_id | avg_price |
|---|---|
| 1 | 200.0 |
| 2 | 100.0 |

이 2행을 상품 5행과 카테고리로 이어 붙인 뒤 `price > avg_price`인 행만 남기면, 앞의 결과(마우스, 책상)와 같다.

<strong>EXPLAIN 비교</strong>

변환 전후의 실행 계획을 EXPLAIN으로 비교한다. 아래 주석은 실행 계획에서 어디를 보면 되는지 간추린 것이다.

```sql
-- 변환 전 실행 계획
EXPLAIN SELECT p.id, p.name, p.price FROM products p
WHERE p.price > (SELECT AVG(price) FROM products WHERE category_id = p.category_id);
-- type: ALL, Extra: Using where; Correlated subquery

-- 변환 후 실행 계획
EXPLAIN SELECT p.id, p.name, p.price FROM products p
INNER JOIN (SELECT category_id, AVG(price) avg_price FROM products GROUP BY category_id) a
ON p.category_id = a.category_id WHERE p.price > a.avg_price;
-- type: ref, Extra: Using index, Hash Join
```

::: warning 실제 출력은 주석과 조금 다르다
MySQL 8.4.13에서 실제로 돌려 보면 두 가지가 주석과 다르다.
- 변환 전: "상관 서브쿼리"라는 표시는 Extra 칸이 아니라 `select_type` 칸에 `DEPENDENT SUBQUERY`로 나온다. 바깥 테이블 `p`의 줄은 `type: ALL`, `Extra: Using where`다.
- 변환 후: MySQL 8.4는 Hash Join이 아니라 Nested Loop로 붙였다. 파생 테이블을 한 번 만든 뒤(Materialize), 그 100행을 하나씩 돌며 `idx_category` 인덱스로 상품을 찾았다. 같은 쿼리를 PostgreSQL 18은 Hash Join으로 처리했다.

어느 쪽이든 핵심은 같다. 집계가 50,000번에서 1번으로 줄었다.
:::

변환 전 쿼리의 MySQL EXPLAIN은 다음과 같다(칸 일부만 옮겼고, ref 칸 앞의 데이터베이스 이름은 뺐다).

| id | select_type | table | type | key | ref | rows | Extra |
|---|---|---|---|---|---|---|---|
| 1 | PRIMARY | p | ALL | NULL | NULL | 48429 | Using where |
| 2 | DEPENDENT SUBQUERY | products | ref | idx_category | p.category_id | 444 | NULL |

`rows`는 옵티마이저의 예상치라서 실제(50,000행, 500행)와 조금 다르다. 변환 후 쿼리를 EXPLAIN ANALYZE로 실행하면 다음과 같다.

```text
-> Nested loop inner join  (actual time=27.8..54.6 rows=24999 loops=1)
    -> Table scan on a  (actual time=27..27.1 rows=100 loops=1)
        -> Materialize  (actual time=27..27 rows=100 loops=1)
            -> Group aggregate: avg(products.price)  (actual time=1.47..26.6 rows=100 loops=1)
                -> Index scan on products using idx_category  (actual time=0.559..23.4 rows=50000 loops=1)
    -> Filter: (p.price > a.avg_price)  (actual time=0.027..0.266 rows=250 loops=100)
        -> Index lookup on p using idx_category (category_id=a.category_id)  (actual time=0.0201..0.225 rows=500 loops=100)
```

아래에서 위로 읽는다. 상품 50,000행을 한 번 읽어 카테고리별 평균 100행을 만들고(`Group aggregate`, `loops=1`), 그 결과를 임시 테이블로 만든다(`Materialize`). 그다음 평균 100행을 하나씩 돌며(`loops=100`) 같은 카테고리의 상품 500행을 인덱스로 찾아 가격을 비교한다. 전체 54.6ms다. PostgreSQL 18의 계획은 다음과 같다.

```text
Hash Join (actual time=9.599..19.590 rows=24999.00 loops=1)
  Hash Cond: (p.category_id = products.category_id)
  Join Filter: (p.price > (avg(products.price)))
  Rows Removed by Join Filter: 25001
  ->  Seq Scan on products p (actual time=0.005..2.295 rows=50000.00 loops=1)
  ->  Hash (actual time=9.584..9.586 rows=100.00 loops=1)
        ->  HashAggregate (actual time=9.552..9.567 rows=100.00 loops=1)
              Group Key: products.category_id
              ->  Seq Scan on products (actual time=0.002..2.218 rows=50000.00 loops=1)
Execution Time: 20.683 ms
```

카테고리별 평균 100행으로 해시 테이블(메모리 안의 찾아보기 표)을 만들고, 상품 50,000행을 한 번 훑으며 해시 테이블에서 자기 카테고리 평균을 찾아 비교한다(Hash Join, [데이터베이스 43장 JOIN은 어떻게 실행되나](/study/database/43-join-algorithms)). 정리하면 다음과 같다.

| 쿼리 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| 상관 서브쿼리 | 약 15~17초 (서브쿼리 50,000번) | 약 9~19초 (SubPlan 50,000번) |
| JOIN 변환 | 약 55ms (집계 1번, Nested Loop) | 약 15~21ms (집계 1번, Hash Join) |

시간을 범위로 적은 것은 두 번 잰 값이 그만큼 흔들렸기 때문이다(실험 환경 상자 참고). 흔들림을 감안해도 수백 배 차이다.

![상관 서브쿼리는 상품 행마다 평균을 다시 계산하고, JOIN 변환은 평균을 한 번 계산해 붙인다](/images/study-db-optimization/04-correlated-vs-join-light.png)
![상관 서브쿼리는 상품 행마다 평균을 다시 계산하고, JOIN 변환은 평균을 한 번 계산해 붙인다](/images/study-db-optimization/04-correlated-vs-join-dark.png)

### 옵티마이저가 알아서 바꿔 주지 않나 (심화)

::: info 처음 읽는다면
이 절은 DBMS가 서브쿼리를 스스로 다시 쓰는 기능에 대한 세부다. 처음에는 건너뛰고 2절로 가도 된다.
:::

옵티마이저도 일부 서브쿼리는 스스로 JOIN 모양으로 바꾼다. `WHERE id IN (SELECT ...)`, `WHERE EXISTS (SELECT ...)` 같은 서브쿼리는 MySQL과 PostgreSQL 모두 세미 조인(semi join, 짝이 있는지만 확인하는 조인)으로 바꿔 처리하는 경우가 많다. 그래서 "서브쿼리는 무조건 느리다"는 말은 틀리다. 이 절의 예처럼 행마다 집계를 다시 하는 스칼라(값 하나를 돌려주는) 상관 서브쿼리가 대표적으로 느린 모양이다.

MySQL에는 이 모양까지 바꿔 주는 옵티마이저 스위치 `subquery_to_derived`가 있다. MySQL 8.4.13의 기본값은 off다. 세션에서 켜고 같은 상관 서브쿼리를 실행해 보았다.

```sql
SET SESSION optimizer_switch = 'subquery_to_derived=on';
```

```text
-> Nested loop inner join  (actual time=64.9..90.8 rows=24999 loops=1)
    -> Filter: (derived_1_2.category_id is not null)  (actual time=64.1..64.1 rows=100 loops=1)
        -> Table scan on derived_1_2  (actual time=64.1..64.1 rows=100 loops=1)
            -> Materialize  (actual time=64.1..64.1 rows=100 loops=1)
                -> Group aggregate: avg(products.price)  (actual time=13.7..60.6 rows=100 loops=1)
                    -> Index scan on products using idx_category  (actual time=8.91..55.1 rows=50000 loops=1)
    -> Filter: (p.price > derived_1_2.`AVG(price)`)  (actual time=0.0273..0.258 rows=250 loops=100)
        -> Index lookup on p using idx_category (category_id=derived_1_2.category_id)  (actual time=0.0198..0.217 rows=500 loops=100)
```

옵티마이저가 `derived_1_2`라는 파생 테이블을 스스로 만들어 손으로 바꾼 쿼리와 같은 계획을 세웠다(90.8ms). PostgreSQL 18에서는 같은 쿼리가 그대로 SubPlan 50,000번으로 실행됐다. 기본값이 꺼져 있고 DBMS마다 다르므로, 옵티마이저에 기대기보다 쿼리를 직접 JOIN 모양으로 쓰는 편이 안전하다.

## 2. OFFSET 페이징 vs Keyset 페이징

게시판, 주문 내역처럼 목록을 조금씩 나눠 보여 주는 화면은 거의 모든 서비스에 있다. 이 절에서는 가장 흔한 OFFSET 페이징이 뒤쪽 페이지에서 왜 느려지는지 실행 계획으로 확인하고, 이를 피하는 Keyset 페이징을 본다.

### 바탕: 페이징과 LIMIT/OFFSET

페이징(paging)은 전체 결과를 일정한 개수(페이지 크기)씩 나눠 보여 주는 것이다. SQL에서는 정렬한 결과에서 "앞의 몇 행을 건너뛰고, 그다음 몇 행만" 가져오는 방식으로 구현한다. 페이지 크기가 10일 때 n번째 페이지는 OFFSET (n - 1) × 10이다.

| DBMS | 문법 | 비고 |
|---|---|---|
| MySQL 8.4 | `LIMIT 10 OFFSET 20` 또는 `LIMIT 20, 10` | 두 형태가 같은 뜻이다. `LIMIT 20, 10`은 (건너뛸 수, 가져올 수) 순서다 |
| PostgreSQL 18 | `LIMIT 10 OFFSET 20` 또는 `OFFSET 20 ROWS FETCH FIRST 10 ROWS ONLY` | 뒤의 것은 SQL 표준 문법이다 |

MySQL 8.4에서 표준 문법(`OFFSET ... FETCH FIRST ...`)을 쓰면 문법 오류(ERROR 1064)가 난다. 페이징에는 항상 `ORDER BY`를 함께 쓴다. 정렬이 없으면 DB가 돌려주는 순서가 정해져 있지 않아 페이지마다 행이 겹치거나 빠질 수 있다.

### OFFSET이 깊은 페이지에서 느린 이유

```sql
-- 10,000번째 페이지 (페이지당 10건)
SELECT * FROM orders ORDER BY created_at DESC LIMIT 10 OFFSET 100000;
```

(페이지당 10건이면 OFFSET 100000은 정확히는 10,001번째 페이지의 시작이다. 어림으로 1만 페이지째라고 보면 된다.)

OFFSET은 결과를 건너뛰는 것이 아니라 <strong>앞의 행을 모두 읽은 후 버리는</strong> 방식이다. OFFSET 100,000은 정렬 순서대로 100,010개 행을 읽은 뒤, 앞의 100,000개를 버리고 10개만 반환한다.

```
실행 비용 ∝ OFFSET + LIMIT
OFFSET 0    → 10행 읽기
OFFSET 1000 → 1,010행 읽기
OFFSET 100000 → 100,010행 읽기
```

인덱스가 있어도 인덱스를 100,010번 탐색해야 하므로 페이지 번호가 커질수록 선형적으로 느려진다. B+Tree 인덱스는 값으로는 바로 찾아 내려갈 수 있지만 "100,001번째 항목"으로 바로 갈 수는 없다. 그래서 맨 앞에서부터 순서대로 세어 가야 한다.

책으로 비유하면 OFFSET 페이징은 100쪽을 펴려고 1쪽부터 한 장씩 넘기며 세는 것이고, 다음 절의 Keyset 페이징은 어제 끼워 둔 책갈피로 바로 펴는 것이다. 인덱스에는 책과 달리 쪽 번호가 없어서, DB에게는 책갈피(마지막으로 본 값)가 유일한 지름길이다.

![OFFSET은 앞의 100,000개를 읽고 버린 뒤 10개를 돌려주고, Keyset은 마지막으로 본 값의 위치로 바로 가서 10개만 읽는다](/images/study-db-optimization/04-offset-vs-keyset-light.png)
![OFFSET은 앞의 100,000개를 읽고 버린 뒤 10개를 돌려주고, Keyset은 마지막으로 본 값의 위치로 바로 가서 10개만 읽는다](/images/study-db-optimization/04-offset-vs-keyset-dark.png)

### 실제로 재 보기: OFFSET 깊이와 실행 계획

주문 30만 행에 `created_at` 인덱스를 두고, `SELECT * FROM orders ORDER BY created_at DESC LIMIT 10 OFFSET n`의 n을 바꿔 가며 실행했다. MySQL에서는 옵티마이저가 고른 계획과, `FORCE INDEX`로 인덱스를 강제한 계획을 함께 쟀다.

| OFFSET | MySQL 8.4 (옵티마이저 선택) | MySQL 8.4 (인덱스 강제) | PostgreSQL 18 |
|---|---|---|---|
| 0 | 인덱스 10행, 0.04ms | (같음) | 인덱스 10행, 0.03ms |
| 1,000 | 인덱스 1,010행, 0.7ms | (같음) | 인덱스 1,010행, 0.13ms |
| 10,000 | 풀 스캔 30만 행 + 정렬, 448ms | 인덱스 10,010행, 6.8ms | 인덱스 10,010행, 1.2ms |
| 100,000 | 풀 스캔 30만 행 + 정렬, 519ms | 인덱스 100,010행, 61ms | 인덱스 100,010행, 9.3ms |
| 290,000 | 풀 스캔 30만 행 + 정렬, 302ms | 인덱스 290,010행, 328ms | 인덱스 290,010행, 26ms |

표에서 볼 것은 두 가지다.
1. 인덱스를 쓰는 한, 읽는 행 수는 정확히 OFFSET + 10이다. 시간도 대략 그에 비례해 늘었다(PostgreSQL: 1.2ms → 9.3ms → 26ms).
2. MySQL은 OFFSET이 10,000이 되자 인덱스를 버리고 풀 테이블 스캔 + 정렬로 바꿨다. 이후에는 OFFSET과 상관없이 매번 30만 행을 다 읽는다. 풀 스캔 쪽 시간(0.3~0.5초)은 실행마다 크게 흔들려 순서가 뒤바뀌기도 했다.

MySQL의 계획이 바뀌는 순간을 EXPLAIN ANALYZE로 보면 다음과 같다. OFFSET 1,000일 때는 인덱스를 거꾸로(`reverse`) 1,010개 읽고 끝났다.

```text
-> Limit/Offset: 10/1000 row(s)  (actual time=0.898..0.898 rows=10 loops=1)
    -> Index scan on orders using idx_orders_created_at (reverse)  (actual time=0.39..0.879 rows=1010 loops=1)
```

OFFSET 10,000에서는 테이블 전체 30만 행을 읽고(`Table scan`), 정렬해서(`Sort`) 앞의 10,010행을 추렸다.

```text
-> Limit/Offset: 10/10000 row(s)  (actual time=611..611 rows=10 loops=1)
    -> Sort: orders.created_at DESC, limit input to 10010 row(s) per chunk  (actual time=610..611 rows=10010 loops=1)
        -> Table scan on orders  (actual time=103..481 rows=300000 loops=1)
```

같은 쿼리를 보통의 EXPLAIN으로 보면 `type: ALL`(풀 테이블 스캔), `key: NULL`, `Extra: Using filesort`(따로 정렬함)다. 옵티마이저가 이렇게 바꾼 이유는 세컨더리 인덱스를 쓰면 읽은 인덱스 항목마다 클러스터드 인덱스(테이블)를 다시 찾아가야 하기 때문이다. 그 비용이 10,010번 쌓이면 차라리 테이블을 처음부터 끝까지 읽고 정렬하는 편이 싸다고 계산한 것이다. 이번 측정에서는 인덱스를 강제한 쪽(6.8ms)이 더 빨랐지만, 어느 쪽이든 OFFSET이 클수록 일이 많아진다는 사실은 같다.

PostgreSQL은 끝까지 인덱스를 썼다. 이 데이터는 `created_at` 순서와 테이블에 저장된 순서가 같아서 인덱스를 따라 테이블을 읽어도 같은 페이지를 연달아 읽기 때문이다. 그래도 OFFSET 290,000에서는 290,010행을 읽었다.

```text
Limit (actual time=25.737..25.746 rows=10.00 loops=1)
  ->  Index Scan Backward using idx_orders_created_at_id on orders (actual time=0.009..20.618 rows=290010.00 loops=1)
        Index Searches: 1
Execution Time: 25.765 ms
```

### Keyset(Seek) 페이징

마지막으로 읽은 행의 기준값을 다음 페이지의 시작점으로 사용한다. "몇 개를 건너뛰어라" 대신 "이 값보다 뒤부터 읽어라"라고 말하는 것이다. 인덱스는 값으로는 바로 찾아 내려갈 수 있으므로, 건너뛸 행을 하나도 읽지 않는다.

```sql
-- 첫 번째 페이지
SELECT id, title, created_at
FROM posts
ORDER BY id DESC
LIMIT 10;
-- 마지막 행의 id = 9991

-- 두 번째 페이지: 마지막 id보다 작은 값부터
SELECT id, title, created_at
FROM posts
WHERE id < 9991        -- :last_id 파라미터
ORDER BY id DESC
LIMIT 10;
```

예를 들어 글이 10,000개라면 첫 페이지는 id 10000~9991이고, 마지막 행의 id가 9991이다. 두 번째 페이지는 "9991보다 작은 id"를 큰 순서로 10개 가져온다. 애플리케이션은 응답에 마지막 id(커서)를 함께 내려 주고, 클라이언트는 다음 요청에 그 값을 `:last_id`로 보낸다.

`WHERE id < :last_id`는 인덱스 Range Scan으로 처리되므로 항상 10건만 읽는다. 페이지 번호와 무관하게 일정한 성능을 보인다. 게시글 30만 행에서 뒤쪽 위치(`id < 10001`, OFFSET으로는 290,000)를 읽은 MySQL 8.4의 계획이다.

```text
-> Limit: 10 row(s)  (actual time=0.152..0.154 rows=10 loops=1)
    -> Filter: (posts.id < 10001)  (actual time=0.151..0.153 rows=10 loops=1)
        -> Index range scan on posts using PRIMARY over (id < 10001) (reverse)  (actual time=0.149..0.15 rows=10 loops=1)
```

`Index range scan`(인덱스의 한 구간만 읽기)으로 PK 인덱스의 `id < 10001` 구간을 거꾸로 10행 읽고 끝났다. PostgreSQL 18도 `Index Cond: (id < 10001)`로 10행만 읽었다. 같은 위치를 OFFSET으로 읽은 결과와 비교하면 차이가 분명하다.

| 같은 10행을 읽는 방법 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| `ORDER BY id DESC LIMIT 10 OFFSET 290000` | PK 290,010행, 1,636ms | PK 290,010행, 66ms |
| `WHERE id < 10001 ORDER BY id DESC LIMIT 10` | PK 10행, 0.15ms | PK 10행, 0.07ms |

MySQL의 OFFSET이 특히 느린 것은 InnoDB의 PK 인덱스(클러스터드 인덱스)가 행 전체(약 300바이트 본문 포함)를 담고 있어서 29만 행을 실제로 다 읽었기 때문이다.

<strong>벤치마크 비교</strong>

아래 표는 예시 수치다(데이터 양과 환경이 밝혀져 있지 않다). 위 실측과 같은 경향을 보여 준다. OFFSET은 깊어질수록 늘고, Keyset은 그대로다.

| 조건 | OFFSET 방식 | Keyset 방식 |
|------|------------|------------|
| 1페이지 (offset 0) | ~1ms | ~1ms |
| 100페이지 (offset 990) | ~5ms | ~1ms |
| 1,000페이지 (offset 9,990) | ~50ms | ~1ms |
| 10,000페이지 (offset 99,990) | ~500ms | ~1ms |

<strong>단점</strong>

- 임의 페이지 점프가 불가능하다. "5페이지로 이동" 같은 기능을 구현할 수 없다.
- 정렬 기준 컬럼이 고유해야 한다. 고유하지 않으면 복합 키를 사용한다.

첫 번째 단점 때문에 Keyset 페이징은 무한 스크롤, "더 보기" 버튼, API의 다음 페이지 커서처럼 앞으로만 넘기는 화면에 맞다. 이전 페이지는 부등호와 정렬 방향을 뒤집어(`id > :first_id ORDER BY id ASC LIMIT 10`) 읽은 뒤 결과를 다시 뒤집으면 된다. 페이지 번호 목록이 꼭 필요하면 OFFSET을 쓰되 뒤의 3절 지연 조인으로 비용을 줄이거나, 너무 깊은 페이지는 막는다(예: 100페이지까지만).

두 번째 단점은 다음과 같이 푼다.

```sql
-- created_at이 중복 가능한 경우: (created_at, id) 복합 커서 사용
SELECT id, title, created_at
FROM posts
WHERE (created_at, id) < (:last_created_at, :last_id)
ORDER BY created_at DESC, id DESC
LIMIT 10;
```

`(created_at, id) < (:last_created_at, :last_id)`는 두 값을 사전 순서로 비교하는 행 비교다. "created_at이 더 작거나, created_at이 같으면 id가 더 작은" 행이라는 뜻이다. 인덱스도 `(created_at, id)` 순서로 만들어야 이 조건과 정렬을 인덱스로 처리할 수 있다.

### 정렬 키가 유일하지 않으면 생기는 일

`created_at`만으로 커서를 만들면 어떻게 되는지 실제 데이터로 확인해 보자. 실험용 주문 데이터는 두 건씩 같은 `created_at`을 갖는다. 한 페이지를 4건으로 두고 MySQL 8.4에서 첫 페이지를 읽었다.

```sql
SELECT id, created_at FROM orders ORDER BY created_at DESC, id DESC LIMIT 4;
```

| id | created_at |
|---|---|
| 300000 | 2024-02-22 02:00:00 |
| 299999 | 2024-02-22 01:59:30 |
| 299998 | 2024-02-22 01:59:30 |
| 299997 | 2024-02-22 01:59:00 |

마지막 행은 299997이고 `created_at`은 01:59:00이다. 그런데 표에 없는 299996도 `created_at`이 01:59:00이다. 다음 페이지를 `created_at`만으로 찾으면 299996이 빠진다.

```sql
SELECT id, created_at FROM orders
WHERE created_at < '2024-02-22 01:59:00'
ORDER BY created_at DESC, id DESC LIMIT 4;
```

| id | created_at |
|---|---|
| 299995 | 2024-02-22 01:58:30 |
| 299994 | 2024-02-22 01:58:30 |
| 299993 | 2024-02-22 01:58:00 |
| 299992 | 2024-02-22 01:58:00 |

299996은 `created_at`이 커서 값과 같아서 `<` 조건을 통과하지 못했다. 이 행은 어느 페이지에도 나오지 않는다. `<=`로 바꾸면 이번에는 299997이 두 번째 페이지에 다시 나온다. `(created_at, id)`로 비교하면 정확하다.

```sql
SELECT id, created_at FROM orders
WHERE created_at < '2024-02-22 01:59:00'
   OR (created_at = '2024-02-22 01:59:00' AND id < 299997)
ORDER BY created_at DESC, id DESC LIMIT 4;
```

| id | created_at |
|---|---|
| 299996 | 2024-02-22 01:59:00 |
| 299995 | 2024-02-22 01:58:30 |
| 299994 | 2024-02-22 01:58:30 |
| 299993 | 2024-02-22 01:58:00 |

이번에는 299996부터 빠짐없이 이어진다. 위 SQL은 행 비교를 OR로 풀어 쓴 모양이다. 왜 이렇게 풀어 썼는지는 다음 절에 있다.

### MySQL에서는 행 비교를 OR로 풀어 쓴다 (심화)

::: info 처음 읽는다면
이 절은 MySQL에서 복합 커서의 실행 계획이 나빠지는 세부다. 처음에는 건너뛰고 3절로 가도 된다.
:::

복합 커서를 MySQL 8.4.13에서 행 비교 모양 그대로 쓰면 Keyset의 장점이 사라진다. 주문 테이블에서 OFFSET 290,000에 해당하는 위치를 커서로 삼아 실행했다.

```sql
SELECT * FROM orders
WHERE (created_at, id) < ('2024-01-02 17:40:00', 10001)
ORDER BY created_at DESC, id DESC
LIMIT 10;
```

```text
-> Limit: 10 row(s)  (actual time=489..489 rows=10 loops=1)
    -> Filter: ((orders.created_at,orders.id) < ('2024-01-02 17:40:00',10001))  (actual time=489..489 rows=10 loops=1)
        -> Index scan on orders using idx_orders_created_at (reverse)  (actual time=0.237..471 rows=290010 loops=1)
```

범위 스캔이 아니라 인덱스를 끝에서부터 훑으며(`Index scan`) 조건을 하나씩 검사했다(`Filter`). 290,010개를 읽었으니 OFFSET과 다를 바 없다(최솟값 309ms). 명시적인 `(created_at, id)` 인덱스를 따로 만들어도 보통의 EXPLAIN 결과는 같았다. 행 비교 쪽은 `type: index`(인덱스 전체 읽기), `possible_keys: NULL`이고, OR로 풀어 쓴 쪽은 `type: range`였다. OR 모양의 계획은 다음과 같다.

```text
-> Limit: 10 row(s)  (actual time=0.0257..0.193 rows=10 loops=1)
    -> Index range scan on orders using idx_orders_created_at over (created_at < '2024-01-02 17:40:00') OR (created_at = '2024-01-02 17:40:00' AND id < 10001) (reverse), with index condition: (...)  (actual time=0.0251..0.192 rows=10 loops=1)
```

10행만 읽고 0.1ms에 끝났다. MySQL 매뉴얼도 행 비교 식은 인덱스를 덜 쓰게 될 수 있으니, 같은 뜻의 AND/OR 식으로 바꿔 쓰라고 권한다. 반면 PostgreSQL 18은 행 비교를 인덱스 조건으로 그대로 썼다.

```text
Limit (actual time=0.024..0.028 rows=10.00 loops=1)
  ->  Index Scan Backward using idx_orders_created_at_id on orders (actual time=0.021..0.023 rows=10.00 loops=1)
        Index Cond: (ROW(created_at, id) < ROW('2024-01-02 17:40:00'::timestamp without time zone, 10001))
        Index Searches: 1
Execution Time: 0.070 ms
```

정리하면 PostgreSQL은 `(a, b) < (x, y)`를, MySQL은 `a < x OR (a = x AND b < y)`를 쓴다. 어느 쪽이든 실행 계획에서 읽은 행 수가 10 근처인지 확인한다.

## 3. 커버링 인덱스 활용

인덱스를 타는 쿼리도 인덱스에서 찾은 행마다 테이블을 다시 읽으러 가면 느려진다. 이 절에서는 테이블에 가지 않고 인덱스만으로 답하게 만드는 커버링 인덱스(covering index)와, 그것으로 깊은 페이지를 빠르게 하는 지연 조인을 본다.

### 바탕: 인덱스로 찾고, 테이블에서 읽는다

인덱스는 일부 컬럼을 정렬해 둔 복사본과, 원래 행으로 가는 주소를 함께 저장한 자료 구조다([데이터베이스 35장 클러스터드 인덱스와 기본 키 고르기](/study/database/35-clustered-pk)). 이 주소가 DBMS마다 다르다.

| DBMS | 세컨더리 인덱스(보조 인덱스)가 담은 주소 | 나머지 컬럼을 읽는 법 |
|---|---|---|
| MySQL(InnoDB) | 그 행의 PK 값 | PK로 클러스터드 인덱스(테이블)를 한 번 더 찾아 내려간다 |
| PostgreSQL | 힙(테이블 파일)의 물리 위치(페이지 번호와 칸 번호) | 그 위치의 힙 페이지를 읽는다 |

어느 쪽이든 "인덱스에서 찾기 → 테이블에서 읽기"의 두 단계다. 두 번째 단계는 찾은 행마다 한 번씩, 대개 서로 흩어진 페이지로 가는 랜덤 I/O다.

### Index Only Scan 원리

일반적인 인덱스 조회는 두 단계로 진행된다.

1. 인덱스에서 조건에 맞는 행의 위치(Primary Key 또는 ROWID) 탐색
2. 실제 테이블(Heap)에서 해당 행을 읽어 나머지 컬럼 조회

Covering Index는 <strong>SELECT 절에 필요한 컬럼까지 인덱스에 포함</strong>시켜 2단계(테이블 접근)를 제거한다. 인덱스만 읽고 끝내는 이 방식을 Index Only Scan이라고 한다. 책 뒤의 색인에 "트랜잭션 → 18장, 52쪽"처럼 찾는 답이 이미 적혀 있으면 본문을 펼 필요가 없는 것과 같다.

```sql
-- 인덱스: (user_id, status)만 있는 경우
SELECT id, user_id, status, created_at
FROM orders
WHERE user_id = 100 AND status = 'PENDING';
-- → 인덱스로 (user_id, status) 조건 탐색 후 테이블에서 id, created_at을 별도 조회

-- Covering Index: (user_id, status, created_at, id) 생성
CREATE INDEX idx_orders_covering ON orders (user_id, status, created_at, id);
-- → 인덱스만으로 모든 컬럼 반환 가능 (Index Only Scan)
```

첫 쿼리의 SELECT 목록에 있는 `created_at`이 `(user_id, status)` 인덱스에 없다. 그래서 조건에 맞는 행마다 테이블에 가서 읽어 와야 한다. 둘째 줄의 인덱스는 SELECT, WHERE에 나온 컬럼을 모두 담았으므로 테이블에 갈 일이 없다. (MySQL InnoDB에서는 `(user_id, status)` 인덱스에도 PK인 `id`가 숨어 있어서 `id`는 처음부터 덮여 있다. 문제는 `created_at`이다.)

![일반 인덱스는 찾은 행마다 테이블 페이지를 읽으러 가고, 커버링 인덱스는 인덱스 안에서 답을 끝낸다](/images/study-db-optimization/04-covering-index-light.png)
![일반 인덱스는 찾은 행마다 테이블 페이지를 읽으러 가고, 커버링 인덱스는 인덱스 안에서 답을 끝낸다](/images/study-db-optimization/04-covering-index-dark.png)

### EXPLAIN으로 확인

```sql
EXPLAIN SELECT id, user_id, status, created_at
FROM orders
WHERE user_id = 100 AND status = 'PENDING';
```

<strong>MySQL 출력 (Extra 컬럼)</strong>

```
Extra: Using index          -- Index Only Scan (테이블 미접근)
Extra: Using where          -- 테이블 접근 후 WHERE 필터
Extra: Using index condition -- ICP(Index Condition Pushdown) 적용
```

Extra 칸에 `Using index`가 보이면 커버링 인덱스로 끝냈다는 뜻이다. `Using index condition`은 인덱스에 있는 컬럼으로 조건 일부를 먼저 걸러 테이블 접근을 줄였다는 뜻(ICP, Index Condition Pushdown)이고, 테이블 접근 자체는 남아 있다. 실험 데이터(사용자 100의 PENDING 주문 8건)로 인덱스를 만들기 전과 후를 비교했다.

| 시점 | type | key | rows | Extra |
|---|---|---|---|---|
| `(user_id, status)` 인덱스만 있을 때 | ref | idx_orders_user_status | 8 | NULL |
| `idx_orders_covering`을 만든 뒤 | ref | idx_orders_covering | 8 | Using index |

EXPLAIN ANALYZE의 이름도 `Index lookup on orders using idx_orders_user_status`에서 `Covering index lookup on orders using idx_orders_covering`으로 바뀌었다. 시간은 상황에 따라 다르다. 테이블 페이지가 이미 버퍼 풀(메모리)에 있으면 둘 다 0.1ms 아래였다(0.04ms 대 0.018ms). 아직 읽은 적 없는 사용자로 재면 일반 인덱스 쪽이 27.9ms, 커버링 인덱스 쪽이 0.07ms였다. 행 8개를 위해 흩어진 테이블 페이지를 디스크에서 읽어 와야 했기 때문이다. 커버링 인덱스의 이득은 이렇게 테이블 페이지가 메모리에 없을 때, 그리고 찾는 행이 많을 때 커진다.

<strong>PostgreSQL 출력</strong>

```
Index Only Scan using idx_orders_covering on orders  (cost=0.43..4.45 rows=1)
  Index Cond: ((user_id = 100) AND (status = 'PENDING'))
  Heap Fetches: 0    -- 0이면 완전한 Index Only Scan
```

실제 실험(VACUUM을 마친 상태)에서는 다음과 같이 나왔다.

```text
Index Only Scan using idx_orders_covering on orders  (cost=0.42..4.58 rows=8 width=27) (actual time=0.011..0.014 rows=8.00 loops=1)
  Index Cond: ((user_id = 100) AND (status = 'PENDING'::text))
  Heap Fetches: 0
  Index Searches: 1
Execution Time: 0.027 ms
```

`Heap Fetches`는 Index Only Scan 도중 어쩔 수 없이 테이블(힙)을 읽은 횟수다. 왜 0이 아닐 수 있는지가 다음 절의 주제다.

### PostgreSQL의 visibility map과 Heap Fetches (심화)

::: info 처음 읽는다면
이 절은 PostgreSQL에서 Index Only Scan이 기대만큼 동작하지 않을 때 원인을 찾는 세부다. 처음에는 건너뛰고 "설계 원칙"으로 가도 된다.
:::

PostgreSQL은 같은 행의 여러 버전을 테이블에 함께 두고, 트랜잭션마다 어느 버전이 보이는지 판단한다(MVCC, [데이터베이스 48장](/study/database/48-mvcc)). 이 가시성 정보는 테이블의 행에만 있고 인덱스에는 없다. 그래서 인덱스만 읽어서는 "이 항목이 가리키는 행이 지금 나에게 보이는가"를 알 수 없다.

그래서 쓰는 것이 visibility map(가시성 맵)이다. 테이블 페이지마다 "이 페이지의 행은 모든 트랜잭션에게 보인다(all-visible)"는 비트를 하나씩 둔 작은 지도다. Index Only Scan은 이 비트가 켜진 페이지의 행만 테이블을 읽지 않고 넘어가고, 비트가 꺼진 페이지는 테이블을 읽어 확인한다. 그 횟수가 `Heap Fetches`다. 비트를 켜는 것은 VACUUM이다([11장 PostgreSQL 운영](/study/db-optimization/11-postgresql)).

실험에서는 주문 테이블의 autovacuum을 끄고 30만 행을 넣은 뒤 순서대로 확인했다. `relallvisible`은 all-visible로 표시된 페이지 수다(테이블은 6,184페이지).

| 단계 | relallvisible | 실행 계획 | Heap Fetches |
|---|---|---|---|
| 적재 + ANALYZE, `(user_id, status)` 인덱스만 | 0 | Bitmap Heap Scan (테이블 8페이지 읽음) | 해당 없음 |
| 커버링 인덱스 생성, VACUUM 전 | 0 | Bitmap Heap Scan (커버링 인덱스로 찾고 테이블 8페이지 읽음) | 해당 없음 |
| VACUUM 뒤 | 6,184 | Index Only Scan | 0 |
| 해당 8행 UPDATE 직후 | (일부 꺼짐) | Index Only Scan | 16 |
| 다시 VACUUM 뒤 | 6,184 | Index Only Scan | 0 |

읽는 법은 다음과 같다.
- VACUUM 전에는 커버링 인덱스가 있어도 옵티마이저가 Index Only Scan을 고르지 않았다. 모든 페이지가 all-visible이 아니니 어차피 테이블을 읽어야 한다고 계산했기 때문이다.
- UPDATE 직후 `Heap Fetches: 16`은 옛 버전 8개와 새 버전 8개를 가리키는 인덱스 항목이 모두 테이블 확인을 거쳤다는 뜻이다.
- VACUUM이 죽은 버전을 치우고 비트를 다시 켜자 0으로 돌아왔다.

실무에서는 두 가지를 기억한다. 대량 적재 직후에는 `VACUUM (ANALYZE)`를 직접 돌린다. 갱신이 잦은 테이블에서 `Heap Fetches`가 크게 나오면 autovacuum이 따라잡고 있는지 본다.

PostgreSQL 11부터는 검색 키가 아닌 컬럼을 인덱스에 얹는 `INCLUDE`도 쓸 수 있다. 얹은 컬럼은 정렬과 검색에는 쓰이지 않고 Index Only Scan의 재료로만 쓰인다.

```sql
-- PostgreSQL: (user_id, status)로 찾고, created_at, total_price는 얹어만 둔다
CREATE INDEX idx_orders_user_status_incl ON orders (user_id, status) INCLUDE (created_at, total_price);
```

이 인덱스로 `SELECT user_id, status, total_price, created_at ... WHERE user_id = 100 AND status = 'PENDING'`을 실행하면 `Index Only Scan using idx_orders_user_status_incl`, `Heap Fetches: 0`이 나왔다. MySQL에는 `INCLUDE`가 없으므로 컬럼을 인덱스 키 뒤에 붙인다.

### 설계 원칙

1. WHERE 조건 컬럼을 인덱스 앞쪽에 배치한다.
2. ORDER BY 컬럼을 그 다음에 배치한다.
3. SELECT 컬럼을 마지막에 추가한다.

1번의 WHERE 조건은 등호(`=`) 조건일 때의 이야기다. 앞쪽 컬럼에 범위 조건(`<`, `BETWEEN`)을 걸면, 그 뒤 컬럼의 정렬 순서는 ORDER BY에 쓰이지 못한다([데이터베이스 37장 어떤 인덱스를 만들까](/study/database/37-index-design)).

```sql
-- 쿼리 패턴
SELECT id, total_price, created_at
FROM orders
WHERE user_id = ? AND status = ?
ORDER BY created_at DESC;

-- Covering Index 설계: (조건) + (정렬) + (SELECT)
CREATE INDEX idx_orders_cov ON orders (user_id, status, created_at DESC, id, total_price);
```

인덱스를 하나씩 바꿔 가며 MySQL 8.4에서 이 쿼리(사용자 100, PENDING)의 EXPLAIN을 봤다.

| 쓸 수 있는 인덱스 | Extra | 뜻 |
|---|---|---|
| `(user_id, status)` | Using filesort | 조건으로 찾은 뒤 따로 정렬하고, 테이블도 읽는다 |
| `(user_id, status, created_at, id)` | Backward index scan | 인덱스 순서로 정렬은 해결했지만 `total_price`를 읽으러 테이블에 간다 |
| `(user_id, status, created_at DESC, id, total_price)` | Using index | 조건, 정렬, SELECT를 인덱스 하나로 끝낸다 |

`Backward index scan`은 인덱스를 거꾸로 읽어 DESC 정렬을 얻었다는 뜻이다. 마지막 인덱스는 `created_at DESC`로 만들었으므로 앞에서부터 읽기만 하면 된다. 결과는 다음 8행이다.

| id | total_price | created_at |
|---|---|---|
| 280099 | 41287 | 2024-02-18 15:04:30 |
| 240099 | 21287 | 2024-02-11 16:24:30 |
| 200099 | 1287 | 2024-02-04 17:44:30 |
| 160099 | 81287 | 2024-01-28 19:04:30 |
| 120099 | 61287 | 2024-01-21 20:24:30 |
| 80099 | 41287 | 2024-01-14 21:44:30 |
| 40099 | 21287 | 2024-01-07 23:04:30 |
| 99 | 1287 | 2024-01-01 00:24:30 |

참고로 InnoDB에서는 `id`(PK)가 세컨더리 인덱스에 자동으로 들어가므로 정의에서 빼도 커버링이 된다. PostgreSQL에서는 `id`도 직접 넣어야 한다.

<strong>단점</strong>

- 인덱스 크기가 증가한다. 많은 컬럼을 포함할수록 인덱스 파일이 커진다.
- INSERT/UPDATE 성능이 저하된다. 인덱스 유지 비용이 늘어난다.
- 쓰기가 잦은 테이블에는 신중하게 적용해야 한다.

인덱스가 커지면 버퍼 풀에 올라갈 수 있는 다른 데이터의 자리도 줄어든다. 그래서 커버링 인덱스는 "자주 실행되고 느린" 몇몇 쿼리에만 맞춰 만든다. 비슷한 인덱스가 여러 개 생겼다면 하나로 합칠 수 있는지 본다(이 실험의 `idx_orders_covering`과 `idx_orders_cov`도 앞 두 컬럼이 같다).

### 커버링 인덱스로 깊은 페이지 빠르게 하기: 지연 조인

2절의 OFFSET 페이징이 느린 진짜 이유는 버리는 행마다 테이블 행 전체를 읽는다는 데 있다. 그렇다면 버리는 일은 작고 가벼운 인덱스 안에서만 하고, 테이블에서는 마지막에 남은 10행만 읽으면 된다. 이것이 지연 조인(deferred join)이다. 면접에서 "페이지 번호 이동을 유지하면서 깊은 페이지를 빠르게 하려면?"이라는 꼬리 질문으로 자주 나온다.

```sql
SELECT o.*
FROM orders o
JOIN (
    SELECT id                        -- 1단계: id만 뽑는다 (인덱스만 읽음)
    FROM orders
    ORDER BY created_at DESC
    LIMIT 10 OFFSET 100000
) AS t ON o.id = t.id                -- 2단계: 그 10개 id로만 테이블을 읽는다
ORDER BY o.created_at DESC;
```

줄 단위로 읽으면 다음과 같다.
- 안쪽 서브쿼리(파생 테이블 `t`)는 `created_at` 순서로 100,010번째까지 세어 id 10개만 남긴다. 필요한 컬럼이 `created_at`과 `id`뿐이라 인덱스만으로 처리된다. InnoDB는 `(created_at)` 인덱스에 PK인 id가 함께 들어 있어서 충분하고, PostgreSQL은 `(created_at, id)` 인덱스가 필요하다.
- 바깥 쿼리는 그 10개 id로 PK를 찾아 행 전체를 읽는다. 테이블 접근은 10번뿐이다.
- 파생 테이블과 JOIN을 거치면 순서가 보장되지 않으므로 바깥에서 다시 `ORDER BY`를 건다.

MySQL 8.4의 실행 계획에서 두 단계가 그대로 보인다.

```text
-> Sort: o.created_at DESC  (actual time=19.7..19.7 rows=10 loops=1)
    -> Stream results  (actual time=19.7..19.7 rows=10 loops=1)
        -> Nested loop inner join  (actual time=19.7..19.7 rows=10 loops=1)
            -> Table scan on t  (actual time=19.6..19.6 rows=10 loops=1)
                -> Materialize  (actual time=19.6..19.6 rows=10 loops=1)
                    -> Limit/Offset: 10/100000 row(s)  (actual time=19.6..19.6 rows=10 loops=1)
                        -> Covering index scan on orders using idx_orders_created_at (reverse)  (actual time=0.304..16.3 rows=100010 loops=1)
            -> Single-row index lookup on o using PRIMARY (id=t.id)  (actual time=0.00229..0.00231 rows=1 loops=10)
```

`Covering index scan`으로 인덱스 항목 100,010개를 읽고(테이블은 읽지 않음), `Single-row index lookup ... using PRIMARY`로 테이블 행을 10번(`loops=10`)만 읽었다.

| OFFSET | MySQL 8.4 그냥 OFFSET | MySQL 8.4 지연 조인 | PostgreSQL 18 그냥 OFFSET | PostgreSQL 18 지연 조인 |
|---|---|---|---|---|
| 100,000 | 519ms (풀 스캔 + 정렬) | 18.8ms | 9.3ms | 7.7ms |
| 290,000 | 302ms (풀 스캔 + 정렬) | 35.4ms | 25.8ms | 22.0ms |

MySQL에서는 10배 넘게 빨라졌다. PostgreSQL에서는 차이가 작았다. 이 데이터에서는 PostgreSQL의 그냥 OFFSET도 인덱스 순서와 테이블 저장 순서가 같아 테이블을 거의 순서대로 읽었기 때문이다. 테이블 행이 크거나, 저장 순서가 인덱스 순서와 다르거나, 테이블이 메모리에 다 올라오지 않을 때 지연 조인의 이득이 커진다. PostgreSQL에서는 안쪽 쿼리가 `Index Only Scan`으로 나오는지와 `Heap Fetches`가 0에 가까운지도 함께 본다(이 실험에서는 0이었다).

지연 조인도 인덱스 항목을 OFFSET만큼 세어 가는 일은 남는다. 비용이 "테이블 행 수"에서 "인덱스 항목 수"로 가벼워질 뿐 여전히 OFFSET에 비례한다. 그래서 페이지 번호 이동이 꼭 필요한 화면에 쓰는 차선책이고, 앞으로만 넘기는 화면이라면 Keyset이 낫다.

![지연 조인: 인덱스 안에서 100,000개를 건너뛰어 id 10개만 뽑고, 그 10개로만 테이블을 읽는다](/images/study-db-optimization/04-deferred-join-light.png)
![지연 조인: 인덱스 안에서 100,000개를 건너뛰어 id 10개만 뽑고, 그 10개로만 테이블을 읽는다](/images/study-db-optimization/04-deferred-join-dark.png)

## 4. Lateral Join

"카테고리마다 최신 상품 3개", "회원마다 최근 주문 5건"처럼 그룹마다 상위 몇 개를 뽑는 쿼리(Top-N 쿼리)는 자주 쓰이지만 쓰는 법에 따라 성능 차이가 크다. 이 절에서는 같은 결과를 내는 세 가지 방법을 비교하고, LATERAL JOIN이 왜 유리한지 본다.

### 바탕: LATERAL이란

보통 FROM 절의 서브쿼리(파생 테이블)는 혼자 실행할 수 있어야 하고, 같은 FROM 절의 다른 테이블을 참조할 수 없다. 서브쿼리 앞에 `LATERAL`을 붙이면 앞에 나온 테이블의 현재 행을 참조할 수 있다. 그래서 바깥 행마다 서브쿼리를 한 번씩 실행하는 반복문처럼 동작한다. PostgreSQL은 9.3, MySQL은 8.0.14부터 지원한다. 학생별 상위 과목 예제로 더 자세히 풀어 쓴 글이 [Lateral Join 포스트](/posts/database/2025-04-20-leteraljoin)에 있다.

### 활용 시나리오

각 카테고리별 최신 상품 3개를 조회하는 쿼리를 예로 든다.

```sql
-- 방법 1: 서브쿼리 (비효율)
SELECT * FROM products p
WHERE p.id IN (
    SELECT id FROM products
    WHERE category_id = p.category_id
    ORDER BY created_at DESC
    LIMIT 3
);
-- → 상관 서브쿼리로 카테고리마다 반복 실행

-- 방법 2: 윈도우 함수
SELECT * FROM (
    SELECT *, ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY created_at DESC) AS rn
    FROM products
) ranked
WHERE rn <= 3;
-- → 전체 테이블 스캔 후 윈도우 함수 적용
```

두 방법을 실제로 실행해 보면 다음과 같다.
- 방법 1은 MySQL 8.4에서 실행조차 되지 않는다. `ERROR 1235 (42000): This version of MySQL doesn't yet support 'LIMIT & IN/ALL/ANY/SOME subquery'`가 난다. IN 서브쿼리 안의 LIMIT을 지원하지 않기 때문이다. PostgreSQL 18에서는 실행되는데, 주석과 달리 카테고리마다가 아니라 상품 행마다(`loops=50000`) 서브쿼리를 실행했다(129ms).
- 방법 2의 `ROW_NUMBER() OVER (PARTITION BY category_id ORDER BY created_at DESC)`는 카테고리별로 최신순 순번(1, 2, 3, ...)을 매긴다([데이터베이스 23장 순위 매기기: 윈도우 함수](/study/database/23-window-ranking)). 순번을 매기려면 상품 50,000행을 모두 카테고리와 날짜 순으로 정렬해야 한다. PostgreSQL 18은 이 정렬이 작업 메모리(`work_mem` 4MB)를 넘어 디스크를 썼고(`Sort Method: external merge  Disk: 2488kB`) 21ms가 걸렸다. MySQL 8.4는 93ms였다.

### Lateral Join 사용

```sql
-- PostgreSQL Lateral Join
SELECT c.id AS category_id, c.name AS category_name, p.*
FROM categories c
CROSS JOIN LATERAL (
    SELECT id, name, price, created_at
    FROM products
    WHERE category_id = c.id
    ORDER BY created_at DESC
    LIMIT 3
) p;
```

LATERAL은 서브쿼리가 외부 테이블(categories)의 각 행을 참조할 수 있게 한다. 각 카테고리에 대해 서브쿼리가 실행되지만, 서브쿼리 내부에서 인덱스를 활용한 LIMIT으로 3건만 읽는다.

줄 단위로 읽으면 다음과 같다.
- `FROM categories c`: 카테고리 100개를 하나씩 꺼낸다.
- `CROSS JOIN LATERAL ( ... ) p`: 꺼낸 카테고리마다 괄호 안의 쿼리를 실행해 그 결과를 옆에 붙인다. `CROSS JOIN`이므로 결과가 0행인 카테고리는 빠진다(남기려면 `LEFT JOIN LATERAL ... ON TRUE`).
- `WHERE category_id = c.id`: 괄호 안에서 바깥의 현재 카테고리 `c.id`를 참조한다. LATERAL이 없으면 이 참조가 오류다.
- `ORDER BY created_at DESC LIMIT 3`: 그 카테고리의 최신 3개만 가져온다.

실험 데이터에서 카테고리 1과 2의 결과는 다음과 같다(PostgreSQL 18, MySQL 8.4 결과 동일).

| category_id | category_name | id | name | price | created_at |
|---|---|---|---|---|---|
| 1 | category-1 | 26001 | product-26001 | 19.19 | 2025-12-31 12:13:57 |
| 1 | category-1 | 17301 | product-17301 | 66.19 | 2025-12-30 06:48:57 |
| 1 | category-1 | 43301 | product-43301 | 6.19 | 2025-12-29 18:02:17 |
| 2 | category-2 | 26002 | product-26002 | 98.38 | 2025-12-31 13:14:34 |
| 2 | category-2 | 17302 | product-17302 | 145.38 | 2025-12-30 07:49:34 |
| 2 | category-2 | 43302 | product-43302 | 85.38 | 2025-12-29 19:02:54 |

전체로는 카테고리 100개 × 3 = 300행이다. PostgreSQL 18의 실행 계획을 보면 카테고리마다 정확히 3행만 읽었다.

```text
Nested Loop (actual time=0.016..0.371 rows=300.00 loops=1)
  ->  Seq Scan on categories c (actual time=0.002..0.005 rows=100.00 loops=1)
  ->  Limit (actual time=0.003..0.003 rows=3.00 loops=100)
        ->  Index Scan Backward using idx_products_cat_created on products (actual time=0.003..0.003 rows=3.00 loops=100)
              Index Cond: (category_id = c.id)
              Index Searches: 100
Execution Time: 0.396 ms
```

`(category_id, created_at)` 복합 인덱스(`idx_products_cat_created`)에서 해당 카테고리 구간의 끝으로 내려가 거꾸로 3개를 읽고 멈췄다(`rows=3.00 loops=100`). 50,000행 중 300행만 읽은 셈이다.

<strong>MySQL에서의 Lateral Join</strong>

```sql
-- MySQL 8.0.14+
SELECT c.id, c.name, p.*
FROM categories c
JOIN LATERAL (
    SELECT id, name, price
    FROM products
    WHERE category_id = c.id
    ORDER BY created_at DESC
    LIMIT 3
) p ON TRUE;
```

MySQL은 `CROSS JOIN LATERAL` 대신 `JOIN LATERAL ... ON TRUE`로 쓴다. `ON TRUE`는 "붙일 조건은 따로 없다"는 뜻이다. 결과는 PostgreSQL과 같았지만 실행 방식이 달랐다.

```text
-> Nested loop inner join  (actual time=0.647..28.9 rows=300 loops=1)
    -> Invalidate materialized tables (row from c)  (actual time=0.0374..0.0702 rows=100 loops=1)
        -> Table scan on c  (actual time=0.0371..0.0665 rows=100 loops=1)
    -> Table scan on p  (actual time=0.287..0.288 rows=3 loops=100)
        -> Materialize (invalidate on row from c)  (actual time=0.287..0.287 rows=3 loops=100)
            -> Limit: 3 row(s)  (actual time=0.279..0.279 rows=3 loops=100)
                -> Sort: products.created_at DESC, limit input to 3 row(s) per chunk  (actual time=0.278..0.278 rows=3 loops=100)
                    -> Index lookup on products using idx_category (category_id=c.id)  (actual time=0.0218..0.25 rows=500 loops=100)
```

MySQL 8.4.13은 카테고리마다 해당 상품 500행을 인덱스로 모두 찾은 뒤(`rows=500 loops=100`) 정렬해서 3개를 골랐다. `FORCE INDEX (idx_products_cat_created)`로 복합 인덱스를 지정해도 500행을 읽고 정렬하는 모양은 같았다. 반면 같은 서브쿼리를 상수 조건(`WHERE category_id = 7`)으로 따로 실행하면 복합 인덱스를 거꾸로 읽어 3행에서 멈췄다(`Backward index scan`). LATERAL 안에서는 이 최적화가 적용되지 않은 것이다. 그래도 전체를 정렬하는 윈도우 함수(93ms)보다는 빨랐다(약 25~29ms).

### 윈도우 함수 대비 성능 이점

[Lateral Join 포스트](/posts/database/2025-04-20-leteraljoin)에서 실측 벤치마크(0.273ms vs 1.170ms)를 다룬다. 그 수치는 PostgreSQL에서 학생 3명, 수강 기록 9행의 작은 예제로 잰 것이다. 이 장의 데이터(상품 50,000행, 카테고리 100개)로 잰 결과는 다음과 같다.

| 방법 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| 방법 1: 상관 서브쿼리 (IN + LIMIT) | 지원하지 않음 (ERROR 1235) | 129ms (서브쿼리 50,000번) |
| 방법 2: 윈도우 함수 | 93ms (50,000행 정렬) | 21ms (50,000행 정렬) |
| LATERAL | 약 25~29ms (카테고리마다 500행 읽고 정렬) | 0.4ms (카테고리마다 3행) |

윈도우 함수는 파티션 내 모든 행에 순위를 매긴 후 필터링한다. 반면 Lateral Join은 각 파티션(카테고리)에서 인덱스로 TOP-N만 읽는다. 여기서 파티션은 `PARTITION BY`로 나눈 묶음, 이 예에서는 카테고리 하나다.

![윈도우 함수는 전체를 정렬해 순위를 매긴 뒤 거르고, LATERAL은 카테고리마다 인덱스에서 3개만 읽는다](/images/study-db-optimization/04-window-vs-lateral-light.png)
![윈도우 함수는 전체를 정렬해 순위를 매긴 뒤 거르고, LATERAL은 카테고리마다 인덱스에서 3개만 읽는다](/images/study-db-optimization/04-window-vs-lateral-dark.png)

<strong>성능이 유리한 경우</strong>

- 파티션(그룹) 수가 많고 각 파티션에서 소수의 행만 필요할 때
- 파티션 키 + 정렬 키로 구성된 복합 인덱스가 존재할 때

거꾸로 LATERAL이 불리한 경우도 있다. 그룹이 몇 개 안 되는데 그룹마다 대부분의 행이 필요하면, 그룹마다 인덱스를 따로 찾아가는 것보다 한 번 훑어 정렬하는 윈도우 함수가 낫다. `(category_id, created_at)` 같은 복합 인덱스가 없으면 LATERAL은 카테고리마다 테이블을 다시 훑는 상관 서브쿼리와 다를 바 없다. 그리고 MySQL처럼 DBMS에 따라 기대한 계획이 나오지 않을 수 있으니, 바꾼 뒤에는 EXPLAIN ANALYZE로 그룹마다 읽은 행 수를 확인한다.

LATERAL은 실행 계획으로 보면 바깥 테이블의 행마다 안쪽을 찾는 Nested Loop Join이다. 물리적 조인 알고리즘(Hash Join, Nested Loop Join, Merge Join)이 저마다 언제 빠른지는 [데이터베이스 43장 JOIN은 어떻게 실행되나](/study/database/43-join-algorithms)에서 다룬다.

::: tip 핵심 정리
- 상관 서브쿼리는 바깥 행마다 다시 실행되어 O(N × M) 비용이 든다. 집계를 파생 테이블로 한 번 만든 뒤 JOIN하면 집계가 1번으로 줄어든다(실측 수백 배).
- OFFSET 페이징은 앞의 행을 읽고 버리므로 깊은 페이지일수록 선형으로 느려진다. Keyset 페이징(`WHERE id < :last_id`)은 몇 번째 페이지든 10행만 읽는다. 정렬 키가 유일하지 않으면 `(created_at, id)`로 비교하고, MySQL에서는 OR로 풀어 쓴다.
- 커버링 인덱스는 SELECT 컬럼까지 인덱스에 담아 테이블 접근을 없앤다. MySQL은 `Using index`, PostgreSQL은 `Index Only Scan`과 `Heap Fetches: 0`으로 확인하고, PostgreSQL은 VACUUM이 visibility map을 채워야 효과가 난다.
- 페이지 번호 이동이 필요하면 지연 조인으로 버리는 일을 인덱스 안에서만 하게 만든다.
- LATERAL JOIN은 그룹마다 인덱스로 Top-N만 읽어 윈도우 함수보다 효율적이다. 복합 인덱스가 있을 때 특히 유리하고, DBMS마다 실행 계획을 확인한다.
:::

## 다음 챕터

- 다음: [5장 Soft Delete와 아카이빙: 지우지 않고 지우기](/study/db-optimization/05-soft-delete)
