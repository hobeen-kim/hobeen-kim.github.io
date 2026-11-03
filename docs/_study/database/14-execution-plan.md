---
title: "실행 계획: 옵티마이저와 EXPLAIN 읽기"
description: "옵티마이저가 여러 실행 방법 중 하나를 고르는 원리와 EXPLAIN 결과의 각 칸을 읽는 법을, 인덱스 추가 전후 실습으로 익힌다."
date: 2026-04-14
tags: [데이터베이스, EXPLAIN, 실행계획, 옵티마이저]
prev: /study/database/13-index-structure
next: /study/database/15-join-algorithm
---

# 실행 계획: 옵티마이저와 EXPLAIN 읽기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 실행 계획이란 무엇이고, 왜 확인하는가?
실행 계획은 DBMS(데이터베이스 관리 시스템)가 SQL 한 문장을 어떤 순서와 방법으로 처리할지 정한 작업 순서표다. SQL에는 "무엇을" 원하는지만 쓰고 "어떻게" 찾을지는 쓰지 않는다. 그래서 같은 SQL도 테이블을 처음부터 끝까지 읽어서 처리할 수도 있고, 인덱스로 필요한 몇 행만 골라 읽어서 처리할 수도 있다. 어느 쪽을 고르느냐에 따라 속도가 수백 배 넘게 달라지기도 한다(이 장의 실습에서는 약 13~16ms와 약 0.03ms).

실행 계획을 보면 어떤 테이블을 어떤 순서로, 어떤 인덱스로, 몇 행쯤 읽을 예정인지 알 수 있다. 그래서 느린 쿼리의 원인을 찾을 때, 새로 만든 인덱스가 실제로 쓰이는지 확인할 때 가장 먼저 본다. MySQL과 PostgreSQL 모두 SQL 앞에 `EXPLAIN`을 붙이면 실행 계획을 보여 준다.

면접 팁: 정의만 말하고 끝내지 말고 "EXPLAIN에서 type이 ALL인 것을 보고 인덱스를 추가해 ref로 바꿨다"처럼 직접 확인해 본 경험을 붙이면 좋다.
:::

::: details Q2. (기본) 옵티마이저는 무엇을 기준으로 실행 계획을 고르는가? RBO와 CBO는 어떻게 다른가?
지금의 MySQL, PostgreSQL, Oracle은 비용 기반 옵티마이저(CBO)를 쓴다. 가능한 실행 방법마다 예상 비용을 계산해 가장 싼 것을 고른다. 비용은 읽어야 할 페이지 수(디스크 I/O)와 처리할 행 수(CPU 일)를 하나의 점수로 바꾼 값이다.

이 계산의 재료가 통계 정보다. 테이블 행 수, 컬럼의 고유값 수(카디널리티), 값이 어떻게 퍼져 있는지(히스토그램) 같은 요약 데이터다. 예전의 규칙 기반 옵티마이저(RBO)는 "인덱스가 있으면 풀 테이블 스캔보다 인덱스를 쓴다" 같은 정해진 우선순위만 따랐고, 데이터가 얼마나 있는지는 보지 않았다.

CBO는 데이터 양과 분포에 맞춰 고르지만, 통계가 오래되거나 틀리면 나쁜 계획을 고른다. 그래서 데이터가 크게 바뀐 뒤에는 통계를 갱신한다(MySQL `ANALYZE TABLE`, PostgreSQL `ANALYZE`).
:::

::: details Q3. (기본) EXPLAIN 결과에서 무엇부터 보는가?
MySQL이라면 `type` → `key` → `rows`와 `filtered` → `Extra` 순서로 본다.

| 칸 | 확인할 것 |
|---|---|
| type | 행을 찾는 방법. `ALL`(풀 테이블 스캔), `index`(인덱스 전체 읽기)면 먼저 의심한다 |
| key | 실제로 고른 인덱스. `NULL`이면 인덱스를 쓰지 않았다 |
| rows, filtered | 읽을 예상 행 수와 그중 조건을 통과할 비율. 결과 행 수보다 훨씬 크면 낭비다 |
| Extra | `Using filesort`, `Using temporary` 같은 추가 작업 |

결과는 몇 행인데 rows가 수만~수십만이면 인덱스가 없거나 조건과 맞지 않는 것이다. 조인 쿼리는 테이블마다 한 줄씩 나오고, 위에서부터 MySQL이 읽는 순서대로 적힌다. PostgreSQL은 표 대신 트리로 보여 주므로 들여쓰기가 가장 깊은 노드부터 읽고, `Seq Scan`(풀 테이블 스캔)과 예상 rows를 먼저 본다.
:::

::: details Q4. (기본) type 칸의 const, eq_ref, ref, range, index, ALL은 어떻게 다른가?
한 테이블에서 행을 찾는 방법(접근 방법)이고, 표의 위에서 아래로 갈수록 대체로 읽는 양이 많다.

| type | 뜻 | 예 |
|---|---|---|
| const | 기본 키(PK)나 UNIQUE 인덱스로 딱 1행을 찾는다 | `WHERE id = 42` |
| eq_ref | 조인에서 앞 테이블의 행마다 PK나 UNIQUE 인덱스로 1행씩 찾는다 | `JOIN customers c ON c.id = o.customer_id` |
| ref | 고유하지 않은 인덱스로 같은 값을 가진 여러 행을 찾는다 | `WHERE customer_id = 42` |
| range | 인덱스의 한 구간만 읽는다 | `BETWEEN`, `>`, `IN`, `LIKE 'ab%'` |
| index | 인덱스 전체를 처음부터 끝까지 읽는다 | 인덱스 컬럼만 조회하는데 조건이 없을 때 |
| ALL | 테이블 전체를 읽는다(풀 테이블 스캔) | 조건 컬럼에 쓸 인덱스가 없을 때 |

ALL과 index가 나오면 먼저 의심한다. 다만 작은 테이블이나 대부분의 행을 읽어야 하는 쿼리에서는 ALL이 오히려 맞는 선택이다.
:::

::: details Q5. (기본) Extra의 Using filesort와 Using temporary는 무슨 뜻인가?
둘 다 "인덱스 순서만으로 끝내지 못해 추가 작업을 한다"는 신호다. Using filesort는 ORDER BY가 요구하는 순서를 인덱스로 얻지 못해 읽은 행을 따로 정렬한다는 뜻이다. 이름과 달리 꼭 파일을 쓰지는 않는다. 정렬할 데이터가 정렬 버퍼(`sort_buffer_size`, MySQL 8.4 기본 256KB)에 들어가면 메모리에서 정렬하고, 넘치면 디스크 임시 파일을 쓴다.

Using temporary는 GROUP BY, DISTINCT, UNION 같은 작업의 중간 결과를 담으려고 임시 테이블을 만든다는 뜻이다. 행이 적으면 문제없지만, 수십만 행을 정렬하거나 임시 테이블에 담으면 느려진다. 해결은 보통 ORDER BY나 GROUP BY 컬럼 순서에 맞는 인덱스를 만들어, 이미 정렬된 순서로 읽게 하는 것이다([16장](/study/database/16-index-strategy)). 반대로 `Using index`는 테이블을 읽지 않고 인덱스만으로 끝냈다는 좋은 신호다(커버링 인덱스).
:::

::: details Q6. (심화) EXPLAIN과 EXPLAIN ANALYZE는 어떻게 다른가?
EXPLAIN은 쿼리를 실행하지 않고 옵티마이저가 세운 예상 계획만 보여 준다. EXPLAIN ANALYZE는 쿼리를 실제로 실행한 뒤, 단계마다 실제 행 수와 걸린 시간을 예상치 옆에 붙여 보여 준다. MySQL은 8.0.18부터 지원하고 결과를 트리 형식으로 보여 준다. PostgreSQL은 `EXPLAIN (ANALYZE, BUFFERS)`로 캐시와 디스크에서 읽은 페이지 수까지 볼 수 있다(PostgreSQL 18은 ANALYZE만 써도 BUFFERS 정보가 붙는다).

예상 rows와 실제 rows가 크게 다르면 통계 정보가 틀렸다는 신호다. 주의할 점이 있다. 실제로 실행하므로 오래 걸리는 쿼리는 그만큼 기다려야 하고, UPDATE나 DELETE에 쓰면 데이터가 실제로 바뀐다. 그래서 데이터를 바꾸는 문장은 `BEGIN; EXPLAIN ANALYZE ...; ROLLBACK;`처럼 트랜잭션으로 감싸서 되돌린다.

면접 팁: "EXPLAIN은 예상, EXPLAIN ANALYZE는 실제"라는 차이와 함께 "그래서 둘을 비교해 통계가 틀렸는지 본다"까지 말하면 왜 쓰는지 아는 것으로 보인다.
:::

::: details Q7. (심화) 인덱스가 있는데도 옵티마이저가 쓰지 않는 경우는?
크게 두 가지다. 첫째, 인덱스를 쓸 수 없는 모양으로 조건을 쓴 경우다. 컬럼에 함수나 연산을 씌운 조건(`WHERE customer_id + 1 = 43`, `WHERE DATE(created_at) = ...`), 문자열 컬럼을 숫자와 비교해 형 변환이 일어나는 조건, `LIKE '%abc'`처럼 앞이 와일드카드인 조건, 복합 인덱스의 첫 컬럼을 빼고 쓴 조건이 그렇다.

둘째, 쓸 수는 있지만 쓰지 않는 편이 싸다고 판단한 경우다. 조건에 맞는 행이 전체의 큰 비율이면, 인덱스로 한 행씩 찾아가는 것보다 테이블을 순서대로 다 읽는 편이 싸다. 이 장의 실습에서도 10만 행 테이블에서 `customer_id > 100`(약 99%)은 인덱스가 있어도 ALL로, `customer_id > 9900`(약 1%)은 range로 실행됐다. 통계가 틀려 비율을 잘못 짐작해도 같은 일이 생긴다.

EXPLAIN에서 `possible_keys`에는 인덱스가 있는데 `key`가 `NULL`이면 둘째 경우다. 사례별 해결책은 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)에서 다룬다.
:::

::: details Q8. (심화) 옵티마이저의 행 수 추정이 틀리면 어떤 일이 생기고, 어떻게 바로잡는가?
추정이 틀리면 비용 계산이 틀어져 나쁜 계획을 고른다. 인덱스를 써야 할 곳에서 풀 테이블 스캔을 하거나, 조인 순서를 거꾸로 잡거나, 수십만 번 반복하는 조인 방법을 고른다. 확인은 EXPLAIN ANALYZE로 예상 rows와 실제 rows를 나란히 비교한다.

바로잡는 순서는 다음과 같다.
1. 통계를 갱신한다: MySQL `ANALYZE TABLE 테이블`, PostgreSQL `ANALYZE 테이블`.
2. 인덱스가 없는 컬럼의 값 분포를 알려 준다: MySQL은 `ANALYZE TABLE 테이블 UPDATE HISTOGRAM ON 컬럼`으로 히스토그램을 만든다. PostgreSQL의 ANALYZE는 컬럼마다 분포 통계를 자동으로 모은다.
3. 그래도 안 되면 힌트로 인덱스나 조인 순서를 지정한다(최후의 수단).

이 장의 실습에서 MySQL은 인덱스도 히스토그램도 없는 `status = 'DONE'` 조건을 10%로 어림했다가, 히스토그램을 만든 뒤에는 33.54%(실제 33.56%)로 정확히 추정했다.
:::

::: info 학습 목표
- 옵티마이저가 하는 일과, 규칙 기반 옵티마이저(RBO)와 비용 기반 옵티마이저(CBO)의 차이를 설명할 수 있다.
- 통계 정보(행 수, 카디널리티, 선택도, 히스토그램)가 실행 계획을 어떻게 바꾸는지 설명할 수 있다.
- MySQL EXPLAIN 결과의 주요 컬럼(type, key, rows, filtered, Extra)을 읽을 수 있다.
- 접근 방법(ALL, index, range, ref, eq_ref, const)의 성능 차이를 설명할 수 있다.
- 인덱스 추가 전후의 EXPLAIN과 EXPLAIN ANALYZE 결과를 비교하고, PostgreSQL 실행 계획도 읽을 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [12장 데이터는 어떻게 저장되는가](/study/database/12-storage-structure), [13장 인덱스의 구조](/study/database/13-index-structure)
- 이 장에서 처음 나오는 말
  - 실행 계획: DBMS(데이터베이스 관리 시스템)가 SQL을 처리할 순서와 방법을 적은 작업 순서표
  - 옵티마이저: 여러 실행 방법 중 가장 싸 보이는 것을 골라 실행 계획을 만드는 DBMS 안의 부품
  - 통계 정보: 테이블 행 수, 컬럼의 고유값 수처럼 옵티마이저가 비용을 계산할 때 쓰는 요약 데이터
  - EXPLAIN: SQL 앞에 붙여 실행 계획을 보여 달라고 하는 명령
  - 접근 방법(type): 한 테이블에서 행을 찾는 방식. 전체 읽기, 인덱스로 한 구간 읽기 등이 있다
  - 풀 테이블 스캔: 테이블의 모든 페이지를 처음부터 끝까지 읽는 방법
:::

자동차 내비게이션에 목적지만 입력하면, 내비게이션이 고속도로, 국도, 골목길 가운데 가장 빨리 도착할 길을 골라 안내한다. 데이터베이스도 같다. SQL에는 "무엇을" 원하는지만 쓰고, "어떻게" 찾을지는 DBMS 안의 옵티마이저가 정한다. 옵티마이저가 고른 길이 실행 계획이고, `EXPLAIN`은 그 경로 안내를 출발 전에 화면에 띄워 보는 기능이다.

비유가 어긋나는 곳이 하나 있다. 내비게이션은 지금 막히는 정도를 실시간으로 보지만, 옵티마이저는 미리 모아 둔 통계 정보를 본다. 지난주에 찍어 둔 교통 지도를 보고 길을 고르는 셈이라, 통계가 오래되면 막히는 길을 고를 수 있다. 이 장에서는 옵티마이저가 길을 고르는 원리와, 그 결과인 실행 계획을 읽는 법을 익힌다.

## 1. 옵티마이저: 실행 방법을 고르는 부품

같은 SQL을 실행하는 방법이 여러 가지라는 사실부터 확인한다. 그래야 "누가, 무엇을 보고, 어떻게 고르는가"라는 질문이 생긴다.

### SQL은 "무엇"만 말한다

주문 10만 건이 든 `orders` 테이블에서 고객 42번의 주문을 찾는 SQL을 보자.

```sql
SELECT * FROM orders WHERE customer_id = 42;
```

이 SQL을 처리하는 방법은 적어도 두 가지다.

1. 테이블의 10만 행을 처음부터 끝까지 읽으면서 `customer_id`가 42인 행만 남긴다.
2. `customer_id`에 인덱스가 있으면, 인덱스에서 42를 찾아 그 행 11개만 읽는다.

두 방법의 결과는 똑같다. 하지만 1번은 10만 행을, 2번은 11행을 읽는다. SQL은 결과만 정의하고 방법은 정하지 않으므로, DBMS가 방법을 골라야 한다. 이 일을 하는 부품이 옵티마이저다.

SQL 한 문장은 DBMS 안에서 다음 순서로 처리된다.

![SQL이 파서, 옵티마이저, 실행 엔진을 거쳐 결과가 되는 흐름](/images/study-database/14-query-flow-light.png)
![SQL이 파서, 옵티마이저, 실행 엔진을 거쳐 결과가 되는 흐름](/images/study-database/14-query-flow-dark.png)

1. 파서(parser)가 SQL의 문법을 검사하고, 다루기 쉬운 구조로 바꾼다.
2. 옵티마이저가 가능한 실행 방법(후보 계획)을 만들고, 통계 정보를 보며 각 후보의 비용을 계산해 가장 싼 것을 고른다. 고른 결과가 실행 계획이다.
3. 실행 엔진이 실행 계획대로 스토리지 엔진에서 행을 읽어 결과를 만든다.

`EXPLAIN`은 2번까지만 하고 멈춘 뒤, 고른 실행 계획을 보여 준다. 그림의 비용 숫자 10,084와 3.85는 이 장 실습에서 MySQL이 실제로 계산한 값이다.

### 옵티마이저란

옵티마이저(Query Optimizer)는 SQL 쿼리를 받아 실제 실행 계획(Execution Plan)을 결정하는 DBMS 내부 컴포넌트다. 같은 결과를 반환하는 여러 실행 방법 중에서 비용이 가장 낮은 방법을 선택한다.

여기서 "비용"은 돈이 아니라 일의 양을 어림한 점수다. 디스크에서 페이지를 몇 개 읽어야 하는지, 행을 몇 개 비교해야 하는지를 더해 숫자 하나로 만든다. 점수의 단위는 DBMS마다 다르므로, 같은 DBMS 안에서 후보끼리 비교하는 데만 쓴다.

### 옵티마이저가 하는 일

- <strong>조인 순서 결정</strong>: 여러 테이블을 조인할 때 어떤 테이블을 먼저 읽을지 결정한다. 고객 1만 명과 주문 10만 건을 조인한다면, 고객부터 읽을지 주문부터 읽을지에 따라 일의 양이 크게 달라진다([15장](/study/database/15-join-algorithm)).
- <strong>인덱스 선택</strong>: 여러 인덱스 중 어떤 인덱스를 사용할지 결정한다. 인덱스가 있어도 안 쓰는 편이 싸면 쓰지 않는다.
- <strong>접근 방법 결정</strong>: 풀 테이블 스캔, 인덱스 스캔, 인덱스 룩업 등 데이터 접근 방법을 선택한다. 이 장의 3절에서 하나씩 본다.

조인할 때 두 테이블을 실제로 이어 붙이는 방법(Nested Loop, Hash Join 등)도 옵티마이저가 고른다. 이 내용은 [15장 조인 알고리즘](/study/database/15-join-algorithm)에서 따로 다룬다.

### 규칙 기반 옵티마이저(RBO)

규칙 기반 옵티마이저(Rule-Based Optimizer)는 미리 정해진 우선순위 규칙에 따라 실행 계획을 선택한다. 통계 정보를 사용하지 않고 규칙만으로 판단하므로 단순하지만 데이터 분포를 반영하지 못한다. 오래된 Oracle 버전에서 사용했으며 현재는 거의 쓰이지 않는다. Oracle도 10g부터 RBO를 공식 지원하지 않는다.

규칙의 예를 들면 "기본 키(PK)로 1행을 찾는 방법이 가장 좋고, 그다음은 인덱스, 마지막이 풀 테이블 스캔"처럼 방법마다 순위를 매겨 둔다. 이 규칙은 테이블에 행이 10개뿐이어도, 조건에 맞는 행이 전체의 90%여도 똑같이 인덱스를 고른다. 데이터를 보지 않기 때문이다.

### 비용 기반 옵티마이저(CBO)

비용 기반 옵티마이저(Cost-Based Optimizer)는 통계 정보를 활용하여 각 실행 방법의 예상 비용(디스크 I/O, CPU 연산량 등)을 계산하고 비용이 최소인 계획을 선택한다. MySQL, PostgreSQL, Oracle 최신 버전 모두 CBO를 사용한다.

CBO는 "조건에 맞는 행이 몇 개쯤 될까?"를 먼저 어림한다. 몇 개면 인덱스를, 대부분이면 풀 테이블 스캔을 고른다. 이 어림의 재료가 통계 정보다.

옵티마이저가 사용하는 주요 통계 정보:

| 통계 항목 | 설명 | 이 장 실습의 예 |
|----------|------|------|
| <strong>카디널리티(Cardinality)</strong> | 컬럼의 고유값 수. 높을수록 인덱스 효율이 높다. | `customer_id` 약 10,067, `status` 3 |
| <strong>선택도(Selectivity)</strong> | 조건을 만족하는 행의 비율. 낮을수록 인덱스가 유리하다. | `customer_id = 42`는 약 0.01%, `status = 'DONE'`은 약 33% |
| 테이블 행 수 | 전체 데이터 규모 추정 기반 | 약 99,783행(추정치) |
| 인덱스 깊이 | B+Tree 높이로 탐색 비용 추정 | 루트에서 리프까지 몇 페이지를 거치는가 |

두 용어를 조금 더 풀어 본다.

- 카디널리티는 "값의 가짓수"다. 고객 번호처럼 값이 1만 가지면 높고, 주문 상태처럼 PENDING, DONE, CANCELLED 3가지뿐이면 낮다.
- 선택도는 "조건이 남기는 비율"이다. 같다(`=`) 조건이라면 대략 1 ÷ 카디널리티다. 고객 번호 = 42는 1만 명 중 1명이니 약 0.01%만 남고, 상태 = 'DONE'은 3가지 중 1가지니 약 33%가 남는다.

조건이 남기는 비율이 작을수록 인덱스로 몇 행만 골라 읽는 방법이 이긴다. 비율이 크면 인덱스로 수만 번 찾아가느니 테이블을 한 번에 훑는 편이 싸다. 이 판단이 2절 이후 EXPLAIN 결과의 `type`과 `key`로 드러난다.

MySQL에서는 `ANALYZE TABLE` 명령으로 통계 정보를 갱신할 수 있다. PostgreSQL에서는 `ANALYZE` 명령이 같은 일을 한다. 둘 다 평소에는 자동으로 갱신된다. MySQL(InnoDB)은 테이블 행의 10%가 넘게 바뀌면 통계를 다시 계산하고(`innodb_stats_auto_recalc`, 기본 켜짐), PostgreSQL은 autovacuum이 자동으로 ANALYZE를 실행한다. 대량으로 데이터를 넣거나 지운 직후처럼 자동 갱신을 기다릴 수 없을 때 직접 실행한다.

::: warning 통계는 표본으로 만든 추정치다
InnoDB는 통계를 만들 때 테이블 전체를 읽지 않고 인덱스 페이지 일부(MySQL 8.4 기본 20개, `innodb_stats_persistent_sample_pages`)만 표본으로 읽어 추정한다. 그래서 EXPLAIN의 행 수는 정확한 값이 아니고, 통계를 다시 계산할 때마다 조금씩 달라진다. 이 장 실습에서도 같은 10만 행 테이블의 추정 행 수가 99,783과 99,958로 나왔다.
:::

### 비용 숫자는 어떻게 나오나 (심화)

::: info 처음 읽는다면
이 절은 실행 계획에 찍히는 비용 숫자의 계산 방식을 보는 세부다. 처음에는 건너뛰고 2절로 가도 된다.
:::

PostgreSQL은 비용 계산식을 공식 문서에 밝혀 두어서 손으로 따라가 볼 수 있다. 이 장 실습의 PostgreSQL `orders` 테이블(10만 행, 799페이지)을 인덱스 없이 조회하면 비용이 `2049.00`으로 나온다(5절에서 실제 출력을 본다). 이 숫자는 다음처럼 나온다.

| 항목 | 계산 | 값 |
|---|---|---|
| 페이지를 순서대로 읽는 비용 | 799페이지 × `seq_page_cost` 1.0 | 799 |
| 행을 하나씩 처리하는 비용 | 100,000행 × `cpu_tuple_cost` 0.01 | 1,000 |
| WHERE 조건을 행마다 검사하는 비용 | 100,000행 × `cpu_operator_cost` 0.0025 | 250 |
| 합계 | | 2,049 |

표의 단가 1.0, 0.01, 0.0025는 PostgreSQL 18의 기본 설정값이다. 디스크에서 아무 위치나 골라 읽는 비용(`random_page_cost`)은 기본 4.0으로, 순서대로 읽는 비용 1.0의 네 배로 잡는다. 인덱스로 찾아가면 이렇게 흩어진 위치를 읽게 되므로, 많은 행을 인덱스로 읽는 계획은 비싸게 계산된다. 이것이 "조건에 맞는 행이 많으면 풀 테이블 스캔이 이긴다"의 숫자상 이유다.

MySQL도 비슷한 원리로 페이지 읽기와 행 평가에 단가를 매겨 더한다. 다만 단가가 다르므로 MySQL의 비용과 PostgreSQL의 비용을 서로 비교하면 안 된다.

## 2. EXPLAIN 읽기

옵티마이저가 고른 실행 계획을 눈으로 보는 도구가 EXPLAIN이다. 이 절에서는 EXPLAIN 결과 표의 칸을 하나씩 읽는 법을 익힌다. 예시는 MySQL 8.4 기준이고, PostgreSQL은 5절에서 따로 본다.

### EXPLAIN 사용법

```sql
EXPLAIN SELECT * FROM orders WHERE customer_id = 100;
```

SQL 앞에 `EXPLAIN`을 붙이면 쿼리를 실행하지 않고 실행 계획만 출력한다. 데이터를 읽지 않으므로 아무리 느린 쿼리도 곧바로 결과가 나온다. 그래서 운영 중인 데이터베이스에서도 부담 없이 쓸 수 있다.

MySQL에서 EXPLAIN 결과는 표 한 장으로 나온다. 테이블 하나를 읽는 쿼리라면 한 줄, 조인이나 서브쿼리가 있으면 읽는 테이블마다 한 줄씩이다. 실제 출력은 다음과 같다(4절 실습에서 인덱스를 만들기 전에 얻은 값이다).

```
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
| id | select_type | table  | partitions | type | possible_keys | key  | key_len | ref  | rows  | filtered | Extra       |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
|  1 | SIMPLE      | orders | NULL       | ALL  | NULL          | NULL | NULL    | NULL | 99783 |    10.00 | Using where |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
```

칸이 12개나 되지만 처음부터 다 볼 필요는 없다. 아래 그림의 네 곳을 이 순서로 먼저 본다.

![EXPLAIN 결과 한 줄에서 먼저 볼 칸 네 곳: type, key, rows와 filtered, Extra](/images/study-database/14-explain-reading-light.png)
![EXPLAIN 결과 한 줄에서 먼저 볼 칸 네 곳: type, key, rows와 filtered, Extra](/images/study-database/14-explain-reading-dark.png)

1. `type`: 행을 어떻게 찾는가. `ALL`이면 테이블 전체를 읽는다.
2. `key`: 실제로 어떤 인덱스를 썼는가. `NULL`이면 인덱스를 쓰지 않았다.
3. `rows`와 `filtered`: 몇 행을 읽을 예정이고, 그중 몇 %가 조건을 통과할 것 같은가.
4. `Extra`: 정렬이나 임시 테이블 같은 추가 작업이 있는가.

위 출력을 이 순서로 읽으면 "인덱스 없이(`key` NULL) 테이블 전체(`type` ALL) 약 10만 행을 읽고, 그중 10%쯤 남을 것으로 보며, 읽은 행에 WHERE 조건을 적용한다(`Using where`)"가 된다.

### 주요 컬럼 설명

| 컬럼 | 설명 | 위 출력의 값 |
|------|------|------|
| `id` | SELECT 식별자. 서브쿼리가 있으면 각기 다른 id를 가진다. | 1 |
| `select_type` | SELECT의 유형. SIMPLE(단순 쿼리), PRIMARY(최외곽), SUBQUERY, DERIVED 등 | SIMPLE |
| `table` | 접근하는 테이블 이름 | orders |
| `partitions` | 읽는 파티션. 파티션을 나누지 않은 테이블은 NULL | NULL |
| `type` | 접근 방법(Access Type). 성능에 가장 직접적인 영향을 미치는 컬럼 | ALL |
| `possible_keys` | 사용 가능한 인덱스 목록 | NULL |
| `key` | 실제로 선택된 인덱스 | NULL |
| `key_len` | 사용된 인덱스의 바이트 수 | NULL |
| `ref` | 인덱스와 비교한 값이 어디서 왔는지. 상수면 `const`, 조인이면 상대 테이블의 컬럼 | NULL |
| `rows` | 옵티마이저가 예상하는 검사 행 수(실제 수가 아닌 추정치) | 99783 |
| `filtered` | rows 중 WHERE 조건을 통과할 것으로 예상되는 비율(%) | 10.00 |
| `Extra` | 추가 정보. Using index, Using filesort, Using temporary 등 | Using where |

`possible_keys`와 `key`의 차이를 기억해 두면 좋다. `possible_keys`는 "쓸 수 있는 후보", `key`는 "실제로 고른 것"이다. 후보가 있는데 `key`가 NULL이면, 옵티마이저가 인덱스를 쓰는 편이 더 비싸다고 판단한 것이다(4절 끝에서 실제 예를 본다).

### id와 select_type: 쿼리가 몇 덩어리인가

`id`와 `select_type`은 쿼리 안에 SELECT가 여러 개 있을 때 의미가 생긴다. 서브쿼리가 있는 두 쿼리의 실제 출력을 보자(인덱스를 만든 뒤 얻은 값이라 rows가 앞의 출력과 조금 다르다).

평균보다 큰 주문을 찾는 쿼리는 바깥 SELECT와 괄호 안 SELECT로 나뉜다.

```sql
EXPLAIN SELECT id, amount FROM orders WHERE amount > (SELECT AVG(amount) FROM orders);
```

```
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
| id | select_type | table  | partitions | type | possible_keys | key  | key_len | ref  | rows  | filtered | Extra       |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
|  1 | PRIMARY     | orders | NULL       | ALL  | NULL          | NULL | NULL    | NULL | 99958 |    33.33 | Using where |
|  2 | SUBQUERY    | orders | NULL       | ALL  | NULL          | NULL | NULL    | NULL | 99958 |   100.00 | NULL        |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
```

- id 1, PRIMARY: 가장 바깥의 SELECT다.
- id 2, SUBQUERY: WHERE 절 안의 서브쿼리다. 평균을 한 번 계산해 두고 바깥 쿼리가 그 값을 쓴다.

FROM 절에 쓴 서브쿼리(인라인 뷰)는 DERIVED로 나온다. 고객별 주문 수를 먼저 세고, 그중 20건이 넘는 고객만 고르는 쿼리다.

```sql
EXPLAIN SELECT * FROM (SELECT customer_id, COUNT(*) AS cnt FROM orders GROUP BY customer_id) t WHERE cnt > 20;
```

```
+----+-------------+------------+------------+-------+-----------------+-----------------+---------+------+-------+----------+-------------+
| id | select_type | table      | partitions | type  | possible_keys   | key             | key_len | ref  | rows  | filtered | Extra       |
+----+-------------+------------+------------+-------+-----------------+-----------------+---------+------+-------+----------+-------------+
|  1 | PRIMARY     | <derived2> | NULL       | ALL   | NULL            | NULL            | NULL    | NULL | 99958 |   100.00 | NULL        |
|  2 | DERIVED     | orders     | NULL       | index | idx_customer_id | idx_customer_id | 4       | NULL | 99958 |   100.00 | Using index |
+----+-------------+------------+------------+-------+-----------------+-----------------+---------+------+-------+----------+-------------+
```

`<derived2>`는 "id 2가 만든 임시 결과"라는 뜻이다. id 2가 서브쿼리 결과를 만들고, id 1이 그 결과를 읽는다. 서브쿼리 자체는 [6장 서브쿼리](/study/database/06-subquery)에서 다룬다.

### rows와 filtered: 몇 행을 읽고 몇 %가 남나

`rows`는 이 테이블에서 검사할 것으로 예상하는 행 수이고, `filtered`는 그중 WHERE 조건을 통과할 것으로 예상하는 비율이다. 두 값을 곱하면 다음 단계(조인이면 다음 테이블, 아니면 결과)로 넘어갈 것으로 예상하는 행 수가 된다.

앞의 출력에서 rows 99,783 × filtered 10% ≈ 9,978행이 남는다고 예상했다. 실제로 `customer_id = 42`인 주문은 11행이다. 예상이 이렇게 크게 빗나간 이유는 이 시점에 `customer_id`에 인덱스도 히스토그램도 없어서, 옵티마이저가 데이터를 보지 않고 정해 둔 비율로 어림했기 때문이다. 이 실습에서는 같다(`=`) 조건이 10%, 크다(`>`) 조건이 33.33%로 나왔다. 통계를 주면 이 비율이 정확해지는 모습은 4절 끝에서 본다.

두 값은 모두 추정치다. 실제로 몇 행을 읽었는지는 5절의 EXPLAIN ANALYZE로 확인한다.

### key_len: 인덱스를 얼마나 썼나 (심화)

::: info 처음 읽는다면
이 절은 복합 인덱스의 몇 번째 컬럼까지 쓰였는지 확인할 때 필요한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

`key_len`은 사용한 인덱스 키의 바이트 수다. 숫자 자체보다, 여러 컬럼으로 만든 복합 인덱스에서 앞의 몇 컬럼까지 썼는지 알아내는 데 쓴다. 컬럼 타입별 크기는 다음과 같다.

| 컬럼 타입 | key_len |
|---|---|
| `INT NOT NULL` | 4 |
| `INT NULL` | 4 + 1 = 5 (NULL 여부 표시 1바이트) |
| `VARCHAR(20) NOT NULL`, 문자셋 utf8mb4 | 20 × 4 + 2 = 82 (글자당 최대 4바이트, 길이 표시 2바이트) |

`(a INT NOT NULL, b INT NULL, c VARCHAR(20) NOT NULL)` 순서로 만든 복합 인덱스 `idx_abc`에서 실제로 얻은 값이다.

| 조건 | key_len | 쓴 컬럼 |
|---|---|---|
| `WHERE a = 1` | 4 | a |
| `WHERE a = 1 AND b = 2` | 9 | a, b |
| `WHERE a = 1 AND b = 2 AND c = 'y'` | 91 | a, b, c |

조건에 c를 넣었는데 key_len이 9에 머문다면, c는 인덱스에서 찾을 범위를 좁히는 데 쓰이지 못하고 찾은 뒤에 따로 검사된다는 뜻이다. 복합 인덱스의 컬럼 순서가 왜 중요한지는 [16장 인덱스 설계](/study/database/16-index-strategy)에서 다룬다.

### type 컬럼 성능 순서

`type`은 성능에 가장 직접적인 영향을 주는 칸이다. 대표적인 여섯 값을 좋은 것부터 나열하면 다음과 같다.

```
const > eq_ref > ref > range > index > ALL
(빠름 ←────────────────────────→ 느림)
```

표의 UNIQUE 인덱스는 같은 값이 두 번 들어갈 수 없게 만든 인덱스다.

| type 값 | 설명 | 이 장 실습의 예 |
|---------|------|------|
| `const` | PK 또는 UNIQUE 인덱스를 상수값으로 정확히 1행 조회. 가장 빠름. | `WHERE id = 42` |
| `eq_ref` | 조인에서 드리븐 테이블을 PK/UNIQUE 인덱스로 1행씩 조회. | 주문마다 고객 PK로 고객 1명 찾기 |
| `ref` | 비고유(Non-Unique) 인덱스를 이용한 동등 조회. 여러 행이 반환될 수 있음. | `WHERE customer_id = 42` |
| `range` | 인덱스를 이용한 범위 스캔(BETWEEN, >, <, IN 등). | `WHERE customer_id BETWEEN 40 AND 50` |
| `index` | 인덱스 전체 스캔. 풀 테이블 스캔보다 낫지만 인덱스가 크면 느릴 수 있음. | `SELECT customer_id FROM orders` |
| `ALL` | 풀 테이블 스캔. 인덱스를 전혀 사용하지 않음. 가장 느림. | 인덱스 없는 컬럼으로 거르기 |

드리븐 테이블은 조인에서 앞 테이블의 행마다 짝을 찾으러 가는 테이블이다([15장](/study/database/15-join-algorithm)). 각 값이 인덱스나 테이블의 어느 부분을 읽는지 그림으로 보면 차이가 분명하다.

![type 값별로 인덱스 리프 또는 테이블 페이지의 어느 부분을 읽는지 비교](/images/study-database/14-access-types-light.png)
![type 값별로 인덱스 리프 또는 테이블 페이지의 어느 부분을 읽는지 비교](/images/study-database/14-access-types-dark.png)

- const와 eq_ref는 한 칸만 읽는다. 차이는 eq_ref가 조인에서 "앞 테이블의 행마다" 한 칸씩 읽는다는 점이다.
- ref는 같은 값이 모인 몇 칸, range는 연속된 한 구간을 읽는다.
- index는 인덱스 전체, ALL은 테이블 전체를 읽는다. 인덱스는 테이블보다 작으므로 index가 ALL보다 조금 낫지만, 둘 다 "전부 읽는다"는 점은 같다.

순서는 "대체로"의 이야기다. range라도 범위가 넓으면 수만 행을 읽고, ALL이라도 테이블에 10행뿐이면 아무 문제가 없다. type과 rows를 함께 봐야 하는 이유다.

### type의 나머지 값 (심화)

::: info 처음 읽는다면
이 절은 자주 보지 않는 type 값의 목록이다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

MySQL 공식 문서는 type 값을 좋은 것부터 이렇게 나열한다: system, const, eq_ref, ref, fulltext, ref_or_null, index_merge, unique_subquery, index_subquery, range, index, ALL. 위에서 다루지 않은 값만 짧게 보면 다음과 같다.

| type | 뜻 |
|---|---|
| system | 행이 딱 1개인 테이블. const의 특별한 경우 |
| fulltext | 전문 검색(FULLTEXT) 인덱스를 쓴다 |
| ref_or_null | ref와 같은데 `OR 컬럼 IS NULL`인 행도 함께 찾는다 |
| index_merge | 인덱스 여러 개를 각각 읽고 결과를 합친다 |
| unique_subquery, index_subquery | `IN (서브쿼리)`를 인덱스 조회로 바꿔 처리한다 |

### Extra 컬럼 주요 값

`Extra`는 type만으로는 드러나지 않는 추가 작업을 알려 준다. 좋은 신호와 나쁜 신호가 섞여 있으니 구분해서 읽는다.

| Extra 값 | 설명 | 이 장 실습에서 나온 쿼리 |
|----------|------|------|
| `Using index` | 인덱스만으로 쿼리 완성(커버링 인덱스). 테이블 접근 없음. 매우 좋음. | `SELECT customer_id FROM orders WHERE customer_id = 42` |
| `Using where` | 스토리지 엔진에서 읽은 행에 MySQL이 추가 WHERE 필터링을 적용함. | 인덱스 없이 `WHERE customer_id = 42` |
| `Using filesort` | 인덱스를 사용하지 못하고 별도 정렬 처리가 필요함. 성능에 나쁜 신호. | `WHERE customer_id = 42 ORDER BY amount` |
| `Using temporary` | 임시 테이블 사용(GROUP BY, DISTINCT 등). 성능에 나쁜 신호. | `SELECT status, COUNT(*) FROM orders GROUP BY status` |
| `Using index condition` | 인덱스 컨디션 푸시다운(ICP) 적용. 스토리지 엔진 수준에서 필터링. | `WHERE customer_id BETWEEN 40 AND 50` |

용어 몇 가지를 풀어 둔다.

- 커버링 인덱스: 쿼리에 필요한 컬럼이 전부 인덱스 안에 있어서, 테이블을 읽으러 갈 필요가 없는 인덱스다. 위 예에서 `customer_id`만 조회하므로 인덱스만 읽으면 끝난다([16장](/study/database/16-index-strategy)).
- filesort: MySQL이 행을 따로 정렬하는 작업의 이름이다. 이름과 달리 정렬할 데이터가 정렬 버퍼(`sort_buffer_size`, MySQL 8.4 기본 256KB)에 들어가면 메모리에서 정렬하고, 넘칠 때만 디스크 임시 파일을 쓴다. 정렬 대상이 몇 행이면 문제없고, 수십만 행이면 느려진다.
- 인덱스 컨디션 푸시다운(ICP, Index Condition Pushdown): 인덱스에 있는 컬럼으로 거를 수 있는 조건을 스토리지 엔진에 미리 넘겨, 테이블 행을 읽기 전에 인덱스 단계에서 걸러 내는 최적화다. 읽지 않아도 될 행을 덜 읽는다.

`Using where`는 나쁜 신호가 아니다. 다만 type이 ALL인데 `Using where`가 붙어 있으면 "전부 읽은 뒤 대부분을 버린다"는 뜻이므로, 조건 컬럼에 인덱스가 필요한지 살펴본다.

## 3. 접근 방법(Access Type)

2절의 type 값은 결국 "테이블이나 인덱스를 어떻게 읽는가"를 나타낸다. 이 절에서는 대표적인 읽는 방법 네 가지를 그림으로 보고, 왜 풀 테이블 스캔을 경계하는지 이해한다. 페이지와 B+Tree가 낯설다면 [12장](/study/database/12-storage-structure)과 [13장](/study/database/13-index-structure)을 먼저 본다.

### Full Table Scan (ALL)

테이블의 모든 페이지를 처음부터 끝까지 순차적으로 읽는다. 인덱스가 없거나 옵티마이저가 인덱스보다 풀 스캔이 낫다고 판단할 때 발생한다.

![풀 테이블 스캔: 페이지 1부터 N까지 순서대로 모두 읽고 조건에 맞는 행만 반환](/images/study-database/14-full-table-scan-light.png)
![풀 테이블 스캔: 페이지 1부터 N까지 순서대로 모두 읽고 조건에 맞는 행만 반환](/images/study-database/14-full-table-scan-dark.png)

그림에서 조건에 맞는 행(테두리 친 행)은 몇 개 안 되지만, 어느 페이지에 있는지 모르므로 페이지를 하나도 빼놓지 않고 읽는다. 사전에 색인이 없어서 첫 장부터 끝 장까지 넘기며 단어를 찾는 것과 같다.

풀 스캔이 나쁜 이유: 테이블이 클수록 읽어야 할 페이지가 선형으로 증가한다. 1억 건 테이블에서 조건에 맞는 10건을 찾으려 해도 모든 페이지를 읽어야 한다.

### Index Scan (index)

인덱스 트리 전체를 순회한다. 테이블 전체를 읽는 것보다 인덱스가 작아서 빠를 수 있지만, 본질적으로 전체 스캔이므로 데이터가 많으면 느리다.

조회하는 컬럼이 모두 인덱스에 있으면(`Using index`) 인덱스만 읽고 끝나므로 ALL보다 확실히 낫다. 반대로 인덱스 순서대로 읽으면서 행마다 테이블을 다시 찾아가야 한다면 ALL보다 느릴 수도 있다.

### Range Scan (range)

인덱스에서 특정 범위에 해당하는 리프 노드 구간만 스캔한다. `BETWEEN`, `>`, `<`, `IN`, `LIKE 'prefix%'` 조건에서 발생한다. 범위가 좁을수록 효율적이다.

B+Tree의 리프 노드는 값 순서대로 정렬되어 서로 연결되어 있다. 그래서 범위의 시작점을 트리에서 한 번 찾은 뒤, 리프를 옆으로 따라가며 끝점까지 읽으면 된다. `LIKE 'kim%'`처럼 앞부분이 고정된 문자열 조건도 "kim으로 시작하는 구간"이라는 범위가 되므로 range로 처리된다. 반대로 `LIKE '%kim'`은 시작점을 정할 수 없어 인덱스를 범위로 쓰지 못한다([LIKE 검색 최적화](/posts/database/2025-09-30-likesearch)).

### Index Lookup (ref, eq_ref, const)

인덱스에서 값 하나를 콕 집어 찾아가는 방법이다. 아래 그림은 InnoDB에서 `customer_id = 100`인 행을 찾는 과정이다.

![세컨더리 인덱스에서 루트, 내부 노드, 리프를 거쳐 PK를 얻고 클러스터드 인덱스에서 행을 읽는 과정](/images/study-database/14-index-lookup-light.png)
![세컨더리 인덱스에서 루트, 내부 노드, 리프를 거쳐 PK를 얻고 클러스터드 인덱스에서 행을 읽는 과정](/images/study-database/14-index-lookup-dark.png)

동등 조건(`=`)으로 인덱스를 탐색하여 정확한 위치로 직접 이동한다. 트리 높이만큼만 I/O가 발생하므로 매우 효율적이다.

그림의 과정을 순서대로 적으면 다음과 같다.

1. 세컨더리 인덱스(보조 인덱스) `idx_customer_id`의 루트 노드에서 시작해, 내부 노드를 거쳐 `customer_id = 100`이 있는 리프 노드까지 내려간다. 거치는 노드 수는 트리 높이만큼이고, 데이터가 많아져도 천천히 늘어난다(O(log N)).
2. 리프에는 행 전체가 아니라 그 행의 PK 값이 들어 있다. InnoDB의 세컨더리 인덱스가 그렇게 만들어져 있기 때문이다.
3. 얻은 PK로 클러스터드 인덱스(PK 순서로 행 전체를 담은 B+Tree)를 한 번 더 내려가 실제 행을 읽는다.

그래서 `SELECT *`처럼 인덱스에 없는 컬럼까지 읽으면 트리를 두 번 탄다. 조회 컬럼이 모두 인덱스에 있으면 3번이 필요 없고, 이것이 커버링 인덱스(`Using index`)가 빠른 이유다. PK로 찾는 const와 eq_ref는 처음부터 클러스터드 인덱스를 타므로 3번 단계 없이 끝난다. UNIQUE 세컨더리 인덱스로 찾는 const와 eq_ref는 1행만 찾는다는 점은 같지만, 행 전체가 필요하면 3번 단계를 한 번 거친다.

### 왜 ALL이 나쁜가

단순 성능 문제를 넘어, 풀 테이블 스캔은 많은 페이지를 버퍼 풀에 올리므로 다른 쿼리가 사용하던 캐시를 밀어낼 수 있다. 동시 요청이 많은 운영 환경에서 ALL 타입 쿼리 하나가 전체 DB 성능을 저하시킬 수 있다.

버퍼 풀은 디스크의 페이지를 메모리에 올려 두는 캐시다([12장](/study/database/12-storage-structure)). 자주 쓰는 페이지가 메모리에 있어야 쿼리가 빠른데, 큰 테이블을 한 번 훑으면 한 번 쓰고 말 페이지들이 메모리 자리를 차지한다.

::: info InnoDB가 이 피해를 줄이는 방법
InnoDB는 버퍼 풀의 페이지를 LRU 목록(최근에 쓴 페이지를 앞에, 오래 안 쓴 페이지를 뒤에 두어 뒤에서부터 내보내는 목록)으로 관리한다. 새로 읽은 페이지는 이 목록의 맨 앞이 아니라 뒤쪽 약 3/8 구역(old 구역, `innodb_old_blocks_pct` 기본 37)에 먼저 들어간다. 그 페이지가 처음 읽힌 뒤 일정 시간(`innodb_old_blocks_time` 기본 1000ms)이 지나 다시 쓰여야 앞쪽(new 구역)으로 옮겨진다. 한 번 훑고 지나가는 풀 스캔이 자주 쓰는 페이지를 몽땅 밀어내지 않게 하려는 장치다. 그래도 큰 스캔이 자주 돌면 캐시 효율이 떨어진다. 버퍼 풀 설정은 [DB 성능 최적화 12장](/study/db-optimization/12-mysql-innodb)에서 다룬다.
:::

반대로 ALL이 오히려 나은 경우도 있다.

- 테이블이 작다: 수십~수백 행이면 인덱스를 거치는 것보다 한 번에 읽는 편이 빠르다.
- 조건에 맞는 행이 많다: 대부분의 행을 읽어야 한다면, 인덱스로 한 행씩 흩어진 위치를 찾아가느니 순서대로 한 번에 읽는 편이 싸다(1절 심화의 `random_page_cost` 이야기).

그래서 ALL을 보면 "rows가 크고, 결과는 작은가?"를 함께 확인한다. 둘 다 그렇다면 인덱스가 필요하다는 신호다.

## 4. 실습: EXPLAIN으로 쿼리 분석

이제 직접 테이블을 만들고 인덱스 추가 전후의 EXPLAIN을 비교한다. 아래 출력은 모두 MySQL 8.4.13 컨테이너에서 실제로 실행해 얻은 값이다.

### 테스트 환경 준비

주문 테이블을 만들고 무작위 주문 10만 건을 넣는다.

```sql
-- 테스트 테이블 생성
CREATE TABLE orders (
    id          INT          NOT NULL AUTO_INCREMENT,
    customer_id INT          NOT NULL,
    status      VARCHAR(20)  NOT NULL,
    amount      DECIMAL(10,2) NOT NULL,
    created_at  DATETIME     NOT NULL,
    PRIMARY KEY (id)
);

-- 샘플 데이터 삽입 (10만 건)
INSERT INTO orders (customer_id, status, amount, created_at)
SELECT
    FLOOR(RAND() * 10000) + 1,
    ELT(FLOOR(RAND() * 3) + 1, 'PENDING', 'DONE', 'CANCELLED'),
    ROUND(RAND() * 100000, 2),
    NOW() - INTERVAL FLOOR(RAND() * 365) DAY
FROM information_schema.columns c1
CROSS JOIN information_schema.columns c2
LIMIT 100000;
```

INSERT 문을 줄 단위로 읽어 본다(MySQL 문법이다).

- `FLOOR(RAND() * 10000) + 1`: `RAND()`는 0 이상 1 미만의 무작위 수다. 1만을 곱해 소수점을 버리고 1을 더하므로 1~10000 중 하나가 된다. 고객 1만 명이 고르게 주문한 셈이다.
- `ELT(n, 'PENDING', 'DONE', 'CANCELLED')`: n번째 문자열을 고른다. n이 1~3 중 무작위이므로 세 상태가 약 1/3씩 들어간다.
- `NOW() - INTERVAL ... DAY`: 지금부터 0~364일 전 사이의 날짜다.
- `FROM information_schema.columns c1 CROSS JOIN information_schema.columns c2`: 행을 많이 만들기 위한 장치다. MySQL에 기본으로 있는 시스템 테이블(이 컨테이너에서 3,556행)을 자기 자신과 CROSS JOIN하면 수백만 행이 생기고, 그중 10만 행만 `LIMIT`으로 잘라 쓴다. 시스템 테이블의 내용은 쓰지 않고 행 개수만 빌린다.

만들어진 데이터의 처음 5행은 다음과 같다. `RAND()`로 만들므로 실행할 때마다 값이 다르다.

| id | customer_id | status | amount | created_at |
|---|---|---|---|---|
| 1 | 8724 | CANCELLED | 60821.54 | 2026-05-03 08:37:21 |
| 2 | 7051 | PENDING | 92190.40 | 2026-04-03 08:37:21 |
| 3 | 1708 | PENDING | 94763.83 | 2026-05-19 08:37:21 |
| 4 | 4682 | CANCELLED | 36571.27 | 2025-11-16 08:37:21 |
| 5 | 7354 | CANCELLED | 68075.97 | 2026-10-08 08:37:21 |

### 인덱스 없는 상태에서 EXPLAIN

고객 42번의 주문을 찾는 쿼리의 실행 계획을 본다. 이 시점에 인덱스는 PK(`id`) 하나뿐이다.

```sql
EXPLAIN SELECT * FROM orders WHERE customer_id = 42;
```

```
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
| id | select_type | table  | partitions | type | possible_keys | key  | key_len | ref  | rows  | filtered | Extra       |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
|  1 | SIMPLE      | orders | NULL       | ALL  | NULL          | NULL | NULL    | NULL | 99783 |    10.00 | Using where |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
```

`type = ALL`, `key = NULL`: 인덱스 없이 약 10만 행 전체를 스캔한다.

`possible_keys`도 NULL이다. `customer_id`로 시작하는 인덱스가 없으니 후보조차 없다. 실제로 조건에 맞는 행은 11개뿐인데, 그 11개를 찾으려고 10만 행을 모두 읽는다.

::: details 이 글의 첫 판에 실었던 출력(칸 일부만)
이 장을 처음 쓸 때 같은 SQL로 얻은 출력이다. 몇 개 칸을 생략했고, 데이터를 `RAND()`로 새로 만들었으므로 rows 값도 다르다. rows는 통계 표본으로 만든 추정치라 실행할 때마다 조금씩 달라진다.

```
+----+-------------+--------+------+---------------+------+------+-------+
| id | select_type | table  | type | possible_keys | key  | rows | Extra |
+----+-------------+--------+------+---------------+------+------+-------+
|  1 | SIMPLE      | orders | ALL  | NULL          | NULL | 99856|Using where|
+----+-------------+--------+------+---------------+------+------+-------+
```
:::

### 인덱스 추가

`customer_id`에 인덱스를 만든다.

```sql
CREATE INDEX idx_customer_id ON orders (customer_id);
```

이 인덱스는 `customer_id` 값 순서로 정렬된 B+Tree이고, 리프마다 그 행의 PK(`id`)를 담는다(3절의 그림).

### 인덱스 추가 후 EXPLAIN

같은 쿼리의 실행 계획을 다시 본다.

```sql
EXPLAIN SELECT * FROM orders WHERE customer_id = 42;
```

```
+----+-------------+--------+------------+------+-----------------+-----------------+---------+-------+------+----------+-------+
| id | select_type | table  | partitions | type | possible_keys   | key             | key_len | ref   | rows | filtered | Extra |
+----+-------------+--------+------------+------+-----------------+-----------------+---------+-------+------+----------+-------+
|  1 | SIMPLE      | orders | NULL       | ref  | idx_customer_id | idx_customer_id | 4       | const |   11 |   100.00 | NULL  |
+----+-------------+--------+------------+------+-----------------+-----------------+---------+-------+------+----------+-------+
```

`type = ref`, `key = idx_customer_id`: 인덱스를 사용하여 약 10건(이번 실행에서는 11건)만 읽는다.

나머지 칸도 읽어 보면 다음과 같다.

- `key_len = 4`: INT 컬럼 하나(4바이트)를 인덱스로 썼다.
- `ref = const`: 인덱스와 비교한 값이 상수 42다.
- `filtered = 100.00`: 인덱스로 찾은 행이 모두 조건을 만족하므로 따로 거를 것이 없다.
- `Extra = NULL`: 추가 작업이 없다. 조건을 인덱스에서 모두 처리했으므로 `Using where`도 사라졌다.

::: details 이 글의 첫 판에 실었던 출력(칸 일부만)
```
+----+-------------+--------+------+-----------------+-----------------+------+-------+
| id | select_type | table  | type | possible_keys   | key             | rows | Extra |
+----+-------------+--------+------+-----------------+-----------------+------+-------+
|  1 | SIMPLE      | orders | ref  | idx_customer_id | idx_customer_id |   10 |       |
+----+-------------+--------+------+-----------------+-----------------+------+-------+
```
:::

### 전후 비교

예상 rows는 이 글을 처음 쓸 때 얻은 값과 다시 실행해 얻은 값을 함께 적는다. 실행 시간은 5절의 EXPLAIN ANALYZE로 같은 컨테이너에서 각각 3번 잰 값이다(10만 행이 모두 버퍼 풀에 올라 있는 상태).

| 항목 | 인덱스 없음 | 인덱스 있음 |
|------|-----------|-----------|
| type | ALL | ref |
| 예상 rows | 99,856 | 10 |
| 예상 rows, 다시 실행 | 99,783 | 11 |
| 사용 인덱스 | NULL | idx_customer_id |
| 디스크 I/O | 전체 페이지 스캔 | 트리 탐색 + 소수 페이지 |
| 실제 실행 시간 | 약 13~16ms | 약 0.03~0.04ms |

10만 행에서 이미 수백 배 차이다. 행이 1억 개로 늘면 풀 테이블 스캔은 행 수에 비례해 느려지지만, 인덱스 탐색은 트리 높이가 한두 단계 늘어날 뿐이라 거의 그대로다.

### 쿼리를 바꿔 가며 type과 Extra 보기

같은 테이블에서 쿼리 모양만 바꿔 실행 계획이 어떻게 달라지는지 본다. 모두 `idx_customer_id`를 만든 뒤 실제로 얻은 값이다(rows는 통계를 다시 계산한 뒤라 앞의 99,783과 조금 다른 99,958로 나온다).

| 쿼리 | type | key | rows | Extra |
|---|---|---|---|---|
| `SELECT * FROM orders WHERE id = 42` | const | PRIMARY | 1 | NULL |
| `SELECT * FROM orders WHERE customer_id = 42` | ref | idx_customer_id | 11 | NULL |
| `SELECT * FROM orders WHERE customer_id BETWEEN 40 AND 50` | range | idx_customer_id | 120 | Using index condition |
| `SELECT customer_id FROM orders` | index | idx_customer_id | 99958 | Using index |
| `SELECT customer_id FROM orders WHERE customer_id = 42` | ref | idx_customer_id | 11 | Using index |
| `SELECT * FROM orders WHERE customer_id = 42 ORDER BY amount` | ref | idx_customer_id | 11 | Using filesort |
| `SELECT status, COUNT(*) FROM orders GROUP BY status` | ALL | NULL | 99958 | Using temporary |
| `SELECT * FROM orders ORDER BY amount LIMIT 10` | ALL | NULL | 99958 | Using filesort |

표에서 읽을 점은 다음과 같다.

- 같은 `customer_id = 42`라도 `SELECT *`이면 Extra가 비고, `SELECT customer_id`이면 `Using index`다. 필요한 컬럼이 인덱스에 다 있어 테이블을 읽지 않기 때문이다.
- `ORDER BY amount`를 붙이면 `Using filesort`가 생긴다. 인덱스는 `customer_id` 순서일 뿐 `amount` 순서가 아니므로 찾은 11행을 따로 정렬한다. 11행 정렬은 아무 문제가 없지만, `ORDER BY amount LIMIT 10`처럼 10만 행 전체를 정렬해야 하는 쿼리는 비싸다.
- `GROUP BY status`는 status에 인덱스가 없어 전체를 읽으며 상태별 개수를 임시 테이블에 모은다(`Using temporary`).

`eq_ref`는 조인에서만 나오므로 고객 테이블을 하나 더 만들어 확인한다. 고객 1만 명을 넣는 SQL은 다음과 같다(MySQL 8.4 문법).

```sql
CREATE TABLE customers (
    id    INT          NOT NULL,
    name  VARCHAR(50)  NOT NULL,
    grade VARCHAR(10)  NOT NULL,
    PRIMARY KEY (id)
);

-- 재귀 CTE의 반복 횟수 기본 한도(1000)를 늘린다
SET SESSION cte_max_recursion_depth = 20000;

INSERT INTO customers (id, name, grade)
WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 10000)
SELECT n, CONCAT('customer', n), ELT(n % 3 + 1, 'VIP', 'GOLD', 'BASIC') FROM seq;
```

`WITH RECURSIVE seq(n)`은 1부터 10000까지 숫자를 한 행씩 만들어 내는 재귀 CTE(Common Table Expression, WITH 절로 이름을 붙인 임시 결과)다. 그 숫자를 고객 번호로 쓴다.

금액이 99,990원을 넘는 주문과 그 주문의 고객 이름을 조회하는 쿼리의 실행 계획이다.

```sql
EXPLAIN
SELECT o.id, c.name
FROM orders o
JOIN customers c ON c.id = o.customer_id
WHERE o.amount > 99990;
```

```
+----+-------------+-------+------------+--------+-----------------+---------+---------+-------------------+-------+----------+-------------+
| id | select_type | table | partitions | type   | possible_keys   | key     | key_len | ref               | rows  | filtered | Extra       |
+----+-------------+-------+------------+--------+-----------------+---------+---------+-------------------+-------+----------+-------------+
|  1 | SIMPLE      | o     | NULL       | ALL    | idx_customer_id | NULL    | NULL    | NULL              | 99958 |    33.33 | Using where |
|  1 | SIMPLE      | c     | NULL       | eq_ref | PRIMARY         | PRIMARY | 4       | d07.o.customer_id |     1 |   100.00 | NULL        |
+----+-------------+-------+------------+--------+-----------------+---------+---------+-------------------+-------+----------+-------------+
```

위에서부터 읽는다. `ref` 칸의 `d07`은 이 실습에 쓴 데이터베이스 이름이다.

1. 첫 줄 `o`(orders): `amount`에 인덱스가 없으므로 전체를 읽고(ALL), `amount > 99990` 조건으로 거른다.
2. 둘째 줄 `c`(customers): 남은 주문마다 `customer_id`로 고객 PK를 찾아 정확히 1명을 읽는다(eq_ref). `ref`가 `d07.o.customer_id`인 것은 "앞 테이블 o의 customer_id 값으로 찾는다"는 뜻이다.

### 인덱스가 있어도 쓰지 않는 경우

인덱스가 있다고 옵티마이저가 늘 쓰는 것은 아니다. 같은 `idx_customer_id`가 있는 상태에서 세 쿼리를 비교한다. `customer_id`는 1~10000이 고르게 들어 있으므로 `> 100`은 전체의 약 99%, `> 9900`은 약 1%다.

| 쿼리 | possible_keys | key | type | rows |
|---|---|---|---|---|
| `WHERE customer_id > 100` | idx_customer_id | NULL | ALL | 99958 |
| `WHERE customer_id > 9900` | idx_customer_id | idx_customer_id | range | 965 |
| `WHERE customer_id + 1 = 43` | NULL | NULL | ALL | 99958 |

- `> 100`: 후보(`possible_keys`)에는 인덱스가 있지만 고르지 않았다(`key` NULL). 99%의 행을 인덱스로 한 행씩 찾아가느니 테이블을 한 번에 읽는 편이 싸다고 계산했다.
- `> 9900`: 1%만 읽으면 되므로 인덱스로 그 구간만 읽는다(range).
- `customer_id + 1 = 43`: 뜻은 `customer_id = 42`와 같지만 후보조차 없다. 인덱스에는 `customer_id` 값이 정렬되어 있을 뿐 `customer_id + 1` 값은 없으므로, 컬럼에 연산을 씌우면 인덱스를 쓸 수 없다.

함수, 형 변환, 앞 와일드카드 LIKE 등 인덱스를 못 쓰게 만드는 조건과 고치는 법은 [DB 성능 최적화 2장 인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used)에서 자세히 다룬다.

### 통계 정보가 추정을 바꾸는 모습

1절에서 "CBO는 통계로 비율을 어림한다"고 했다. 인덱스가 없는 `status` 컬럼으로 이것을 확인한다. 실제 데이터에서 상태별 행 수는 다음과 같다.

| status | 행 수 |
|---|---|
| CANCELLED | 33,039 |
| DONE | 33,558 |
| PENDING | 33,403 |

`status = 'DONE'`인 행은 실제로 33.56%다. 그런데 EXPLAIN의 filtered는 10%로 나온다.

```sql
EXPLAIN SELECT * FROM orders WHERE status = 'DONE';
```

```
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
| id | select_type | table  | partitions | type | possible_keys | key  | key_len | ref  | rows  | filtered | Extra       |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
|  1 | SIMPLE      | orders | NULL       | ALL  | NULL          | NULL | NULL    | NULL | 99958 |    10.00 | Using where |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
```

`status`에는 인덱스도 히스토그램도 없으니, 옵티마이저는 "같다 조건이면 10%쯤 남겠지" 하고 정해 둔 비율을 쓴다. 이제 히스토그램을 만든다. 히스토그램은 컬럼 값이 어떻게 퍼져 있는지 구간별로 세어 둔 통계로, MySQL 8.0부터 쓸 수 있다.

```sql
ANALYZE TABLE orders UPDATE HISTOGRAM ON status;
EXPLAIN SELECT * FROM orders WHERE status = 'DONE';
```

```
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
| id | select_type | table  | partitions | type | possible_keys | key  | key_len | ref  | rows  | filtered | Extra       |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
|  1 | SIMPLE      | orders | NULL       | ALL  | NULL          | NULL | NULL    | NULL | 99958 |    33.54 | Using where |
+----+-------------+--------+------------+------+---------------+------+---------+------+-------+----------+-------------+
```

filtered가 10.00에서 33.54로 바뀌어 실제 비율 33.56%에 거의 맞았다. 이 쿼리는 어차피 전체를 읽어야 하니 type은 그대로지만, 조인에서는 이 비율이 "다음 테이블로 몇 행이 넘어가는가"를 정하므로 조인 순서와 방법이 바뀔 수 있다. 통계가 정확해야 옵티마이저가 좋은 길을 고른다.

## 5. EXPLAIN ANALYZE: 예상 대신 실제를 보기

EXPLAIN의 rows와 filtered는 모두 예상이다. 예상이 맞았는지, 실제로 어디서 시간이 걸렸는지 보려면 쿼리를 실제로 실행하며 재는 EXPLAIN ANALYZE를 쓴다.

### MySQL의 EXPLAIN ANALYZE

MySQL은 8.0.18부터 `EXPLAIN ANALYZE`를 지원한다. 결과는 표가 아니라 트리 형식이다. 같은 트리 형식의 예상 계획만 보고 싶으면 `EXPLAIN FORMAT=TREE`를 쓴다.

```sql
EXPLAIN FORMAT=TREE SELECT * FROM orders WHERE customer_id = 42;
```

```
-> Index lookup on orders using idx_customer_id (customer_id=42)  (cost=3.85 rows=11)
```

인덱스를 쓰는 경우와 쓰지 않는 경우를 같은 테이블에서 비교하려고 `IGNORE INDEX` 힌트를 쓴다. 이 힌트는 "이 인덱스는 없는 셈 치라"고 옵티마이저에 알려 준다.

```sql
EXPLAIN ANALYZE SELECT * FROM orders IGNORE INDEX (idx_customer_id) WHERE customer_id = 42;
EXPLAIN ANALYZE SELECT * FROM orders WHERE customer_id = 42;
```

```
-> Filter: (orders.customer_id = 42)  (cost=10084 rows=9.87) (actual time=2.74..14.2 rows=11 loops=1)
    -> Table scan on orders  (cost=10084 rows=99958) (actual time=0.321..11.4 rows=100000 loops=1)

-> Index lookup on orders using idx_customer_id (customer_id=42)  (cost=3.85 rows=11) (actual time=0.0262..0.0271 rows=11 loops=1)
```

트리는 들여쓰기가 깊은 줄, 즉 안쪽부터 실행된다. 첫 번째 결과는 "테이블 전체를 읽고(Table scan) → 조건으로 거른다(Filter)"는 두 단계다. 한 줄의 괄호를 읽는 법은 다음과 같다.

| 항목 | 뜻 | Table scan 줄의 값 |
|---|---|---|
| `cost=` | 옵티마이저의 예상 비용 | 10084 |
| `rows=` (앞 괄호) | 예상 행 수 | 99958 |
| `actual time=A..B` | 첫 행이 나오기까지 A ms, 이 단계가 끝나기까지 B ms (안쪽 단계 시간 포함) | 0.321..11.4 |
| `rows=` (뒤 괄호) | 실제로 나온 행 수 | 100000 |
| `loops=` | 이 단계를 몇 번 반복했는지 | 1 |

같은 쿼리를 3번씩 실행하면 인덱스 없이는 13~16ms, 인덱스로는 0.03~0.04ms가 걸렸다(MySQL 8.4.13, 10만 행이 모두 버퍼 풀에 있는 상태). 1절 그림의 비용 숫자 10,084와 3.85의 차이가 실제 시간에서도 그대로 드러난다.

`loops`는 조인에서 중요해진다. Nested Loop 조인의 안쪽 테이블은 바깥 행 수만큼 반복되므로 loops가 10만이 되기도 한다. 이때 actual time은 한 번 반복의 평균이다([15장](/study/database/15-join-algorithm)).

### 예상과 실제가 어긋나는 예

EXPLAIN ANALYZE의 진짜 쓸모는 예상과 실제를 나란히 보는 데 있다. 상태가 DONE이고 금액이 99,000을 넘는 주문을 찾아본다(4절의 히스토그램을 만든 뒤다).

```sql
EXPLAIN ANALYZE SELECT * FROM orders WHERE status = 'DONE' AND amount > 99000;
```

```
-> Filter: ((orders.`status` = 'DONE') and (orders.amount > 99000.00))  (cost=10084 rows=11173) (actual time=0.634..28.6 rows=314 loops=1)
    -> Table scan on orders  (cost=10084 rows=99958) (actual time=0.209..23 rows=100000 loops=1)
```

Filter 줄의 예상은 11,173행인데 실제는 314행이다. 35배 넘게 빗나갔다. 이유를 따라가 보면 다음과 같다.

- `status = 'DONE'`: 히스토그램 덕분에 33.54%로 정확히 어림했다.
- `amount > 99000`: 통계가 없어 정해 둔 비율 33.33%로 어림했다. 실제로는 금액이 0~100,000에 고르게 퍼져 있어 약 1%뿐이다.
- 99,958 × 33.54% × 33.33% ≈ 11,173이 예상이 되었다.

이 쿼리는 테이블 하나만 읽으니 피해가 없지만, 조인의 일부였다면 옵티마이저는 "1만 행이 넘어온다"고 믿고 조인 방법을 고른다. 이렇게 예상과 실제가 크게 다른 줄을 찾으면, 그 컬럼에 히스토그램이나 인덱스를 만들어 통계를 바로잡는다.

### PostgreSQL의 EXPLAIN (ANALYZE, BUFFERS)

PostgreSQL 18 컨테이너에 같은 모양의 테이블을 만들고 10만 행을 넣었다. 문법이 MySQL과 조금 다르다.

::: details PostgreSQL 실습 테이블 만들기 (PostgreSQL 18 문법)
```sql
CREATE TABLE orders (
    id          INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    customer_id INT           NOT NULL,
    status      VARCHAR(20)   NOT NULL,
    amount      NUMERIC(10,2) NOT NULL,
    created_at  TIMESTAMP     NOT NULL
);

SELECT setseed(0.42);  -- random()이 매번 같은 값을 내도록 씨앗을 정한다

INSERT INTO orders (customer_id, status, amount, created_at)
SELECT
    floor(random() * 10000)::int + 1,
    (ARRAY['PENDING', 'DONE', 'CANCELLED'])[floor(random() * 3)::int + 1],
    round((random() * 100000)::numeric, 2),
    now() - floor(random() * 365)::int * INTERVAL '1 day'
FROM generate_series(1, 100000);

ANALYZE orders;
```

- `GENERATED ALWAYS AS IDENTITY`: MySQL의 `AUTO_INCREMENT`에 해당하는 표준 문법이다.
- `generate_series(1, 100000)`: 1부터 100000까지 숫자 행을 만든다. MySQL 예제의 CROSS JOIN 장치 대신 쓴다.
- 이 데이터에서 `customer_id = 42`인 주문은 4건이다.
:::

PostgreSQL에서 쓰는 형식은 `EXPLAIN (ANALYZE, BUFFERS) SQL`이다. ANALYZE는 실제 실행과 시간 측정, BUFFERS는 페이지를 몇 개 읽었는지 보여 달라는 옵션이다. PostgreSQL 18부터는 ANALYZE만 써도 BUFFERS 정보가 함께 나온다. 인덱스가 없을 때의 결과다.

```sql
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE customer_id = 42;
```

```
 Seq Scan on orders  (cost=0.00..2049.00 rows=10 width=31) (actual time=0.033..3.158 rows=4.00 loops=1)
   Filter: (customer_id = 42)
   Rows Removed by Filter: 99996
   Buffers: shared hit=799
 Planning Time: 0.023 ms
 Execution Time: 3.168 ms
```

한 줄씩 읽는다.

- `Seq Scan on orders`: 테이블을 처음부터 순서대로 읽는다. MySQL의 type ALL과 같은 풀 테이블 스캔이다.
- `cost=0.00..2049.00`: 앞은 첫 행을 내놓기까지의 비용, 뒤는 끝까지의 비용이다. 2049가 나오는 계산은 1절 심화에서 보았다.
- `rows=10 width=31`: 예상 결과 행 수와 행 하나의 평균 바이트 수다.
- `actual time=0.033..3.158 rows=4.00 loops=1`: 실제로 3.158ms가 걸려 4행이 나왔다. PostgreSQL 18은 실제 행 수를 소수 둘째 자리까지 보여 준다. 여러 번 반복한 노드의 평균 행 수를 정확히 보이려는 것이다.
- `Rows Removed by Filter: 99996`: 읽고 나서 버린 행 수다. 4행을 얻으려고 99,996행을 버렸다.
- `Buffers: shared hit=799`: 공유 버퍼(PostgreSQL의 버퍼 풀)에서 799페이지를 읽었다. hit는 캐시에 이미 있어서 디스크를 읽지 않았다는 뜻이다. 캐시에 없어서 디스크에서 가져왔다면 `read=`로 나온다. 799는 이 테이블의 전체 페이지 수와 같다.
- `Planning Time`, `Execution Time`: 계획을 세우는 데 든 시간과 실행 시간이다.

인덱스를 만든 뒤 같은 쿼리다.

```sql
CREATE INDEX idx_customer_id ON orders (customer_id);
EXPLAIN (ANALYZE, BUFFERS) SELECT * FROM orders WHERE customer_id = 42;
```

```
 Bitmap Heap Scan on orders  (cost=4.37..41.14 rows=10 width=31) (actual time=0.024..0.029 rows=4.00 loops=1)
   Recheck Cond: (customer_id = 42)
   Heap Blocks: exact=4
   Buffers: shared hit=4 read=2
   ->  Bitmap Index Scan on idx_customer_id  (cost=0.00..4.37 rows=10 width=0) (actual time=0.017..0.017 rows=4.00 loops=1)
         Index Cond: (customer_id = 42)
         Index Searches: 1
         Buffers: shared read=2
 Planning Time: 0.020 ms
 Execution Time: 0.045 ms
```

`->`가 붙은 들여쓴 줄이 먼저 실행된다.

1. `Bitmap Index Scan`: 인덱스에서 `customer_id = 42`인 행의 위치 4개를 모은다. 인덱스 페이지 2개를 디스크에서 읽었다(`read=2`). `Index Searches: 1`은 인덱스를 위에서부터 한 번 탐색했다는 뜻으로, PostgreSQL 18부터 보이는 줄이다.
2. `Bitmap Heap Scan`: 모은 위치를 페이지 순서로 정리한 뒤 테이블 페이지 4개만 읽는다(`Heap Blocks: exact=4`). 힙(heap)은 PostgreSQL에서 테이블 데이터가 저장된 파일을 부르는 이름이다.

읽은 페이지가 799개에서 6개(hit 4 + read 2)로, 실행 시간이 3.168ms에서 0.045ms로 줄었다. PostgreSQL은 비용을 따져, 찾을 행이 여러 개면 이렇게 위치를 먼저 모아 페이지 순서대로 읽는 비트맵 방식을, 1행처럼 아주 적으면 바로 찾아가는 Index Scan을 고르는 경우가 많다. PK로 1행을 찾는 쿼리와 인덱스 컬럼만 읽는 쿼리의 결과다(아래 두 결과는 `VACUUM ANALYZE orders`를 실행한 뒤 얻었다).

```
 Index Scan using orders_pkey on orders  (cost=0.29..8.31 rows=1 width=31) (actual time=0.014..0.022 rows=1.00 loops=1)
   Index Cond: (id = 42)
   Index Searches: 1
   Buffers: shared hit=3

 Index Only Scan using idx_customer_id on orders  (cost=0.29..4.47 rows=10 width=4) (actual time=0.004..0.004 rows=4.00 loops=1)
   Index Cond: (customer_id = 42)
   Heap Fetches: 0
   Index Searches: 1
   Buffers: shared hit=3
```

첫 번째는 `SELECT * FROM orders WHERE id = 42`, 두 번째는 `SELECT customer_id FROM orders WHERE customer_id = 42`의 결과다. `Index Only Scan`은 MySQL의 `Using index`처럼 인덱스만 읽고 끝낸 것이다. `Heap Fetches: 0`은 테이블을 한 번도 읽지 않았다는 뜻이다. PostgreSQL은 VACUUM이 "이 페이지의 행은 모두 누구에게나 보인다"고 표시해 둔 페이지에 대해서만 테이블 확인을 건너뛰므로, VACUUM 상태에 따라 이 값이 0보다 커질 수 있다([DB 성능 최적화 11장](/study/db-optimization/11-postgresql)).

### PostgreSQL 노드와 MySQL type 비교

두 DBMS의 이름을 짝지어 두면 어느 쪽 실행 계획이든 읽을 수 있다.

| PostgreSQL 노드 | 하는 일 | MySQL에서 비슷한 것 |
|---|---|---|
| Seq Scan | 테이블 전체를 순서대로 읽는다 | type `ALL` |
| Index Scan | 인덱스로 찾고 행마다 테이블을 읽는다 | type `const`, `eq_ref`, `ref`, `range` |
| Index Only Scan | 인덱스만 읽는다 | Extra `Using index` |
| Bitmap Index Scan + Bitmap Heap Scan | 인덱스로 위치를 모은 뒤 페이지 순서대로 테이블을 읽는다 | 딱 맞는 짝은 없다 |
| Sort | 행을 정렬한다 | Extra `Using filesort` |

### 주의: ANALYZE는 쿼리를 실제로 실행한다

EXPLAIN ANALYZE는 이름과 달리 "설명"만 하지 않는다. 쿼리를 정말로 실행한다.

- 10분 걸리는 쿼리는 EXPLAIN ANALYZE도 10분 걸린다. 운영 DB에서는 먼저 EXPLAIN으로 예상을 보고, 필요할 때만 ANALYZE를 붙인다.
- `UPDATE`, `DELETE`, `INSERT`에 쓰면 데이터가 실제로 바뀐다. 바꾸지 않고 계획만 재려면 트랜잭션으로 감싸 되돌린다. PostgreSQL에서는 다음처럼 쓰고, 공식 문서도 이 방법을 권한다.

```sql
BEGIN;
EXPLAIN ANALYZE UPDATE orders SET status = 'DONE' WHERE customer_id = 42;
ROLLBACK;
```

MySQL의 EXPLAIN ANALYZE는 SELECT, 여러 테이블을 다루는 UPDATE와 DELETE, TABLE 문에만 쓸 수 있다. MySQL 8.4에서 위 예처럼 테이블 하나짜리 UPDATE에 쓰면 `<not executable by iterator executor>`라고만 나온다. 쓸 수 있는 문장이라면 실제로 실행되는 것은 같으므로 같은 주의가 필요하다.

## 6. 정리: EXPLAIN을 본 다음에 할 일

실행 계획을 읽었다면 다음 행동으로 이어져야 한다. 자주 보는 증상과 다음에 볼 곳을 모아 둔다.

| EXPLAIN에서 본 것 | 의심할 것 | 이어서 볼 곳 |
|---|---|---|
| type ALL, rows 큼, 결과는 작음 | 조건 컬럼에 인덱스가 없다 | [16장 인덱스 설계](/study/database/16-index-strategy) |
| possible_keys는 있는데 key가 NULL | 조건 모양이 인덱스를 막거나, 비율이 커서 포기했다 | [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used) |
| Using filesort, Using temporary에 rows 큼 | ORDER BY, GROUP BY와 맞는 인덱스가 없다 | [16장 인덱스 설계](/study/database/16-index-strategy), [17장 쿼리 튜닝](/study/database/17-query-tuning) |
| 예상 rows와 실제 rows가 크게 다름 | 통계가 틀렸다 | 이 장 4절의 통계 갱신, 히스토그램 |
| 조인에서 안쪽 테이블 loops가 매우 큼 | 조인 순서나 조인 키 인덱스가 잘못됐다 | [15장 조인 알고리즘](/study/database/15-join-algorithm) |

느린 쿼리를 어디서 찾아내는지(슬로우 쿼리 로그)는 [DB 성능 최적화 1장](/study/db-optimization/01-slow-query)에서 다룬다.

::: tip 핵심 정리
- SQL은 무엇을 원하는지만 말하고, 어떻게 찾을지는 옵티마이저가 정한다. 옵티마이저가 고른 방법이 실행 계획이다.
- CBO는 카디널리티, 선택도, 행 수 등 통계 정보를 바탕으로 최저 비용의 실행 계획을 선택한다. 통계가 틀리면 계획도 틀린다.
- EXPLAIN은 type, key, rows와 filtered, Extra 순서로 읽는다. type은 `const > eq_ref > ref > range > index > ALL` 순으로 대체로 좋으며, `ALL`은 풀 테이블 스캔이다.
- `Extra: Using index`는 커버링 인덱스로 좋은 신호이고, `Using filesort`, `Using temporary`는 행이 많을 때 성능 경고 신호다.
- 인덱스 추가 전후 EXPLAIN을 비교하면 `type`이 ALL에서 ref로 변하고 `rows`가 약 10만에서 11로 줄어든다.
- EXPLAIN은 예상, EXPLAIN ANALYZE는 실제다. 둘을 비교해 추정이 빗나간 곳을 찾는다.
:::

## 다음 챕터

- 다음: [15장 조인 알고리즘: Nested Loop, Sort-Merge, Hash Join](/study/database/15-join-algorithm)
