---
title: "인덱스가 안 타는 경우: 함수, 형 변환, NOT IN, LIKE"
description: "인덱스가 있는데도 풀 테이블 스캔이 되는 대표 패턴(컬럼 가공, 묵시적 형 변환, NOT IN과 NULL, 부정 조건, OR, LIKE 선행 와일드카드)과 옵티마이저가 일부러 풀 스캔을 고르는 경우를 MySQL 8.4와 PostgreSQL 18의 실제 실행 계획으로 확인하고 고치는 법을 익힌다."
date: 2026-04-14
tags: [DB최적화, 인덱스, EXPLAIN, 함수인덱스, 선택도]
prev: /study/db-optimization/01-slow-query
next: /study/db-optimization/03-n-plus-one
---

# 인덱스가 안 타는 경우: 함수, 형 변환, NOT IN, LIKE

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 인덱스가 있는데도 인덱스를 타지 않는 대표적인 경우는?
조건이 인덱스의 정렬 순서(컬럼의 원래 값 순서)를 그대로 쓸 수 없는 모양이면 인덱스를 못 탄다. 대표적인 경우는 다음과 같다.

- 컬럼을 가공한다: `YEAR(created_at) = 2024`, `price + 100 > 500`
- 묵시적 형 변환이 일어난다: 문자열 컬럼을 숫자와 비교하는 `phone = 01012345678`
- 앞이 와일드카드인 LIKE를 쓴다: `name LIKE '%Watch%'`
- OR의 한쪽 컬럼에 인덱스가 없다: `user_id = 100 OR amount = 5000`
- 복합 인덱스의 앞 컬럼 없이 뒤 컬럼으로만 찾는다([데이터베이스 36장](/study/database/36-composite-covering))

인덱스를 쓸 수 있는데도 옵티마이저가 일부러 안 쓰는 경우도 있다. 조건에 맞는 행이 너무 많으면 풀 테이블 스캔이 더 싸기 때문이다. 확인은 `EXPLAIN`으로 한다. MySQL에서 `type`이 `ALL`이고 `key`가 `NULL`이면 인덱스를 쓰지 않은 것이다.

면접 팁: 인덱스를 "못 쓰는" 경우(조건 모양 문제)와 "안 쓰는" 경우(비용 판단)를 나눠 말하면 깊이가 드러난다.
:::

::: details Q2. (기본) WHERE 절에서 컬럼에 함수를 쓰면 왜 인덱스를 못 타는가? 어떻게 고치는가?
인덱스는 컬럼의 원래 값으로 정렬되어 있는데, `YEAR(created_at)`처럼 가공한 값은 그 순서로 찾을 수 없어서 모든 행에 함수를 적용해 비교해야 하기 때문이다.

고치는 방법은 두 가지다.

1. 컬럼은 그대로 두고 상수 쪽을 바꾼다. `YEAR(created_at) = 2024`를 `created_at >= '2024-01-01' AND created_at < '2025-01-01'`로 쓰면 인덱스 범위 탐색이 된다. 이 장의 실험(MySQL 8.4, 20만 행)에서 읽는 행이 200,000행에서 9,855행으로 줄었다.
2. 함수 인덱스를 만든다. MySQL은 8.0.13부터 `INDEX ((YEAR(created_at)))` 같은 함수 키 파트를, PostgreSQL은 `CREATE INDEX ... ON orders (EXTRACT(YEAR FROM created_at))` 같은 표현식 인덱스를 지원한다.

함수 인덱스는 쿼리의 식이 인덱스를 만들 때 쓴 식과 똑같아야 쓰인다. 실험에서 `YEAR(created_at)`로 만든 인덱스는 `EXTRACT(YEAR FROM created_at)`로 쓴 쿼리에서 쓰이지 않았다. 조건 변환이 가능하면 그쪽을 먼저 고른다. 인덱스를 하나 더 두지 않아도 되기 때문이다.
:::

::: details Q3. (기본) 묵시적 형 변환은 왜 인덱스를 못 타게 하는가?
문자열 컬럼을 숫자와 비교하면 MySQL은 컬럼 값을 행마다 숫자로 바꿔 비교해야 해서, 문자열 순서로 정렬된 인덱스를 쓸 수 없다. `'1'`, `' 1'`, `'1a'`처럼 서로 다른 문자열이 모두 숫자 1이 되므로, 인덱스에서 어디부터 어디까지 찾아야 할지 정할 수 없다.

방향이 중요하다. 반대로 숫자 컬럼을 문자열 상수와 비교하는 `id = '1001'`은 상수 하나만 숫자로 바뀌므로 인덱스를 그대로 쓴다. 이 장의 실험(MySQL 8.4)에서 `phone = 01012345678`은 풀 테이블 스캔(`type: ALL`)이었고, `id = '1001'`은 기본 키로 바로 찾았다(`type: const`).

`EXPLAIN` 뒤 `SHOW WARNINGS`를 실행하면 MySQL 8.4는 `Cannot use ref access on index ... due to type or collation conversion` 경고(1739)로 알려 준다. 예방은 애플리케이션에서 바인딩하는 값의 타입을 컬럼 타입과 맞추는 것이다. PostgreSQL은 문자열 컬럼과 정수를 비교하면 `operator does not exist` 오류를 내서, 조용히 느려지는 대신 바로 실패한다.

면접 팁: "형 변환이 일어나면 인덱스를 못 탄다"에서 멈추지 말고, 어느 쪽이 변환되느냐에 따라 다르다는 점까지 말하면 좋다.
:::

::: details Q4. (기본) LIKE '%검색어%'는 왜 느리고, 대안은 무엇인가?
B-Tree 인덱스는 문자열을 앞 글자부터 정렬해 두는데, 앞이 `%`이면 어디서 시작할지 알 수 없어 모든 행을 확인해야 하기 때문이다. `LIKE 'Apple%'`처럼 앞이 정해져 있으면 "Apple로 시작하는 구간"이 인덱스에서 한 덩어리로 모여 있어 범위 탐색이 된다.

대안은 다음과 같다.

- PostgreSQL: pg_trgm 확장의 GIN 인덱스. 문자열을 3글자 조각(트라이그램)으로 나눠 "이 조각이 든 행" 목록을 만들어 두므로 `LIKE '%검색어%'`, `ILIKE`도 인덱스로 찾는다. 검색어가 3글자보다 짧으면 효과가 거의 없다.
- MySQL: FULLTEXT 인덱스와 `MATCH ... AGAINST`. 단어 단위로 찾는다. 기본 파서는 공백으로 단어를 나누고 3글자보다 짧은 단어를 버리므로, 한국어는 `WITH PARSER ngram`으로 2글자 조각 단위 인덱스를 만든다.
- 검색 품질(형태소 분석, 오타 교정, 순위)이 중요하면 Elasticsearch 같은 검색 엔진을 따로 둔다.

실험(PostgreSQL 18, 10만 행)에서 `LIKE '%Watch 4%'`는 트라이그램 인덱스로 1.7ms, 풀 스캔으로 26ms 걸렸다.
:::

::: details Q5. (기본) NOT IN 목록이나 서브쿼리 결과에 NULL이 섞이면 어떻게 되는가?
결과가 항상 0행이 된다. `x NOT IN (a, NULL)`은 `x <> a AND x <> NULL`과 같은데, NULL과의 비교는 참도 거짓도 아닌 UNKNOWN이라 조건 전체가 TRUE가 될 수 없고, WHERE는 TRUE인 행만 남기기 때문이다.

```sql
-- canceled_orders.order_id에 NULL이 하나라도 있으면 0행
SELECT * FROM orders WHERE id NOT IN (SELECT order_id FROM canceled_orders);
-- 안전한 방법
SELECT * FROM orders o
WHERE NOT EXISTS (SELECT 1 FROM canceled_orders c WHERE c.order_id = o.id);
```

이 장의 실험에서 20만 행 테이블에 첫 쿼리를 실행하면 MySQL 8.4와 PostgreSQL 18 모두 0행이었고, `NOT EXISTS`는 196,000행을 정상으로 돌려줬다. 해결책은 `NOT EXISTS`, `LEFT JOIN ... WHERE 오른쪽.기본키 IS NULL`, 또는 서브쿼리에 `WHERE order_id IS NOT NULL`을 붙이는 것이다.

면접 팁: 이것은 성능 문제가 아니라 결과가 틀리는 문제라는 점을 먼저 짚는다.
:::

::: details Q6. (심화) OR 조건은 인덱스를 어떻게 쓰는가?
OR의 양쪽 컬럼에 모두 인덱스가 있으면 각 인덱스로 찾은 결과를 합쳐서 쓰고, 한쪽이라도 인덱스가 없으면 풀 테이블 스캔이 된다. 인덱스가 없는 쪽 조건에 맞는 행을 찾으려면 어차피 전체를 읽어야 하기 때문이다.

- 같은 컬럼의 OR(`user_id = 100 OR user_id = 200`)는 `IN (100, 200)`과 같아 인덱스 범위 탐색이 된다.
- 다른 컬럼의 OR는 MySQL이 인덱스 머지(`type: index_merge`, `Using union(...)`), PostgreSQL이 `BitmapOr`로 합친다.

실험(MySQL 8.4)에서 `user_id = 100 OR status = 'DELETED'`는 인덱스 머지로 2,010행만 읽어 3ms가 걸렸다. 인덱스가 없는 `amount`를 넣은 `user_id = 100 OR amount = 5000`은 20만 행을 다 읽어 34ms가 걸렸다. 해결책은 빠진 쪽에 인덱스를 만들거나, 각 조건을 따로 실행해 `UNION`으로 합치는 것이다. AND는 한쪽에만 인덱스가 있어도 그 인덱스로 후보를 줄일 수 있다는 점이 OR와 다르다.
:::

::: details Q7. (심화) 인덱스가 있는데 옵티마이저가 일부러 풀 테이블 스캔을 고르는 경우는?
조건에 맞는 행이 많을 때다. 세컨더리 인덱스로 찾으면 행마다 인덱스와 테이블 본문을 오가는 랜덤 읽기가 생기는데, 이런 행이 많아지면 테이블을 처음부터 순서대로 한 번 읽는 쪽이 더 싸다.

조건에 맞는 행의 비율을 선택도라고 한다. 선택도가 낮을수록(걸리는 행이 적을수록) 인덱스가 유리하다. 경계는 정해진 숫자가 아니라 옵티마이저의 비용 계산으로 정해진다. 실험(MySQL 8.4)에서 1%가 걸리는 `status = 'DELETED'`는 인덱스를 써서 4.65ms, 98%가 걸리는 `status != 'CANCELED'`는 인덱스가 있어도 풀 스캔을 골랐다. 90%가 걸리는 조건을 인덱스로 읽게 하면 94~99ms, 풀 스캔은 38~66ms로 인덱스 쪽이 더 느렸다.

옵티마이저는 통계로 행 수를 추정하므로 추정이 틀리면 계획도 틀린다. 그럴 때는 통계를 새로 모으고(`ANALYZE TABLE`), 필요한 컬럼이 모두 든 커버링 인덱스를 검토한다. 힌트(`FORCE INDEX`)는 마지막 수단이다.

면접 팁: "인덱스는 항상 빠르다"는 답은 감점이다. 랜덤 I/O와 순차 I/O의 차이로 설명하면 좋다.
:::

::: details Q8. (심화) IS NULL과 != 조건은 인덱스를 쓸 수 있는가?
둘 다 쓸 수 있다. "IS NULL과 !=는 인덱스를 못 탄다"는 말은 반만 맞다.

- IS NULL: MySQL(InnoDB)과 PostgreSQL의 B-Tree 인덱스는 NULL도 인덱스에 담으므로 `col IS NULL`을 인덱스로 찾는다. 실험에서 MySQL은 `type: ref`, PostgreSQL은 `Index Cond: (shipped_at IS NULL)`이었다. 이 오해는 오라클에서 나왔다. 오라클의 B-Tree 인덱스는 키 컬럼이 모두 NULL인 행을 인덱스에 넣지 않는다.
- `!=`: MySQL은 `status != 'COMPLETED'`를 `status < 'COMPLETED' OR status > 'COMPLETED'` 두 구간으로 바꿔 인덱스 범위 탐색을 할 수 있다. PostgreSQL의 B-Tree는 `<>`를 인덱스 조건으로 쓰지 못해서, 남은 값들을 `IN (...)` 목록으로 바꿔야 인덱스를 쓴다.

다만 `!=`, `IS NOT NULL`은 보통 대부분의 행이 걸리는 조건이라, 쓸 수 있어도 옵티마이저가 풀 스캔을 고르는 경우가 많다.
:::

::: info 학습 목표
- "인덱스를 못 쓰는" 경우와 "옵티마이저가 안 쓰기로 고른" 경우를 구분할 수 있다.
- 컬럼 가공과 묵시적 형 변환이 인덱스를 막는 이유를 설명하고, 조건 변환이나 함수 인덱스로 고칠 수 있다.
- NOT IN과 NULL, !=, IS NULL, OR가 결과와 인덱스 사용에 주는 영향을 설명할 수 있다.
- LIKE '%검색어%'의 대안(pg_trgm GIN, MySQL FULLTEXT와 ngram 파서)을 고를 수 있다.
- EXPLAIN으로 인덱스 사용 여부를 확인할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [1장 슬로우 쿼리 진단](/study/db-optimization/01-slow-query), [데이터베이스 34장 인덱스: 책 뒤의 찾아보기](/study/database/34-btree-index), [데이터베이스 41장 EXPLAIN 읽기](/study/database/41-explain)
- 이 장에서 처음 나오는 말
  - 인덱스 레인지 스캔: 정렬된 인덱스에서 시작점을 찾아 필요한 구간만 읽는 방식.
  - 풀 테이블 스캔: 테이블을 처음부터 끝까지 모두 읽는 방식.
  - 함수 인덱스: 컬럼 값이 아니라 함수나 식을 적용한 결과로 만든 인덱스.
  - 묵시적 형 변환: 타입이 다른 두 값을 비교할 때 DB가 알아서 한쪽 타입을 바꾸는 일.
  - 선택도: 조건에 맞는 행이 전체에서 차지하는 비율.
  - 트라이그램: 문자열을 연속한 3글자씩 자른 조각.
:::

도서관의 색인 카드는 책 제목의 가나다순으로 꽂혀 있다. "'데이터'로 시작하는 책"은 그 칸만 뽑아 보면 되지만, "제목에 '데이터'가 들어간 책"이나 "제목의 둘째 글자가 '이'인 책"은 카드를 처음부터 끝까지 넘겨야 한다. 인덱스도 마찬가지로, 정렬된 순서를 쓸 수 있는 질문에만 빠르다. 이 장은 인덱스가 있는데도 처음부터 끝까지 넘기게 되는 질문의 모양을 하나씩 실제 실행 계획으로 확인하고 고친다.

## 1. 인덱스를 탔는지 확인하는 법

이 절에서는 "인덱스를 탄다"는 말의 정확한 뜻과, 그것을 실행 계획에서 확인하는 법을 먼저 정리한다. 뒤의 모든 절이 이 확인 방법을 쓴다.

### 인덱스는 정렬된 사본이다

인덱스(index)는 테이블의 특정 컬럼 값을 정렬해 따로 저장해 둔 자료 구조다. MySQL(InnoDB)과 PostgreSQL의 기본 인덱스는 B+Tree다. 값이 정렬되어 있으므로 "2024-01-01부터 2024-12-31까지"처럼 범위의 시작점을 바로 찾고, 거기서부터 끝점까지만 읽을 수 있다. 이 방식을 인덱스 레인지 스캔(index range scan)이라 한다. 인덱스의 각 항목에는 실제 행을 찾아갈 위치(InnoDB는 기본 키 값, PostgreSQL은 행의 물리 주소)가 붙어 있다. 구조는 [데이터베이스 34장](/study/database/34-btree-index)에서, 항목에 무엇이 붙는지는 [35장](/study/database/35-clustered-pk)에서 자세히 다룬다.

이 장 전체를 꿰는 원칙은 하나다.

::: tip 원칙
인덱스는 컬럼의 원래 값 순서로 정렬되어 있다. 조건이 이 순서를 그대로 쓸 수 있는 모양일 때만 인덱스로 찾을 수 있다.
:::

이렇게 인덱스로 찾을 수 있는 조건을 SARGable(Search ARGument ABLE, 검색 인자로 쓸 수 있는) 조건이라고도 부른다. 컬럼을 가공하거나, 다른 타입으로 바꾸거나, 앞부분을 모르는 패턴으로 찾으면 SARGable하지 않다.

### 실행 계획에서 확인하기

실행 계획(execution plan)은 DB가 쿼리를 어떤 방법으로 처리할지 정한 계획이고, 이것을 짜는 DB 안의 부품이 옵티마이저(optimizer)다. 쿼리 앞에 `EXPLAIN`을 붙이면 실행하지 않고 계획만 보여 준다. 읽는 법의 기초는 [데이터베이스 41장](/study/database/41-explain)에 있고, 여기서는 이 장에 필요한 칸만 본다.

MySQL `EXPLAIN`에서 볼 칸은 다음과 같다.

| 칸 | 뜻 | 이 장에서 볼 값 |
|---|---|---|
| `type` | 테이블에 접근한 방식 | `ALL`(풀 테이블 스캔), `range`(인덱스 범위), `ref`(인덱스로 같은 값 찾기), `const`(기본 키로 한 행), `index_merge`(인덱스 여러 개 합치기), `fulltext`(전문 검색 인덱스) |
| `possible_keys` | 쓸 수 있다고 본 인덱스 후보 | `NULL`이면 후보조차 없다 |
| `key` | 실제로 고른 인덱스 | `NULL`이면 인덱스를 쓰지 않았다 |
| `key_len` | 인덱스에서 쓴 부분의 길이(바이트) | 복합 인덱스에서 몇 번째 컬럼까지 썼는지 알 수 있다 |
| `rows` | 읽을 것으로 예상한 행 수 | 작을수록 좋다 |
| `filtered` | 읽은 행 가운데 조건을 통과할 것으로 예상한 비율(%) | |
| `Extra` | 추가 정보 | `Using where`(읽은 뒤 조건으로 거름), `Using index condition`(인덱스 단계에서 먼저 거름) |

`possible_keys`와 `key`를 함께 보면 두 경우가 갈린다.

- `possible_keys`가 `NULL`: 조건 모양 때문에 인덱스가 후보에도 오르지 못했다. 인덱스를 "못 쓰는" 경우다(2절, 6절).
- `possible_keys`에는 있는데 `key`가 `NULL`: 옵티마이저가 비용을 따져 "안 쓰기로" 했거나(7절), 형 변환처럼 실제로는 쓸 수 없는 경우다(3절, `SHOW WARNINGS`로 구분한다).

PostgreSQL에서는 계획의 노드 이름을 본다. `Seq Scan`은 풀 테이블 스캔, `Index Scan`과 `Bitmap Index Scan`은 인덱스를 쓴 것이다. `Index Cond`는 인덱스로 찾은 조건이고, `Filter`는 읽은 뒤에 거른 조건이다.

### 이 장의 실험 데이터

::: info 실험 환경
- MySQL 8.4.13, PostgreSQL 18.6. 노트북의 Docker 컨테이너에서 실행했다. 시간은 이 환경에서 잰 값이라 서버마다 다르다. 행 수와 실행 계획의 모양을 위주로 본다.
- `orders` 200,000행: `status`는 COMPLETED 90%, PENDING 4%, PROCESSING 3%, CANCELED 2%, DELETED 1%다. `created_at`은 2005~2024년에 고르게 퍼져 있다(2024년은 9,855행). `shipped_at`은 14,000행(7%)이 NULL이다. 인덱스는 `user_id`, `status`, `created_at`, `shipped_at`에 하나씩 있다.
- `products` 100,000행: `name`은 `Apple Watch 4013`처럼 브랜드 20종, 품목 8종, 번호로 되어 있다. `category`는 5종이다. `price`는 대부분 10~400이고 400 초과는 2,000행(2%)이다. 인덱스는 `price`, `name`, `(category, name)`에 있다.
- `users` 100,000행: `phone`은 `010`으로 시작하는 11자리 문자열(VARCHAR)이다. 인덱스는 `phone`에 있다.
:::

::: details 실험용 테이블 만들기 (MySQL 8.4)
PostgreSQL에도 같은 데이터를 `generate_series`로 만들었다.

```sql
SET SESSION cte_max_recursion_depth = 1000000;
CREATE TABLE seq (n INT PRIMARY KEY);
INSERT INTO seq WITH RECURSIVE s(n) AS (SELECT 1 UNION ALL SELECT n+1 FROM s WHERE n < 200000) SELECT n FROM s;

CREATE TABLE orders (
  id INT PRIMARY KEY AUTO_INCREMENT,
  user_id INT NOT NULL,
  status VARCHAR(20) NOT NULL,
  amount INT NOT NULL,
  created_at DATETIME NOT NULL,
  shipped_at DATETIME NULL,
  INDEX idx_user (user_id),
  INDEX idx_status (status),
  INDEX idx_created_at (created_at),
  INDEX idx_shipped_at (shipped_at)
);
INSERT INTO orders (id, user_id, status, amount, created_at, shipped_at)
SELECT n,
       1 + (n * 7919) % 20000,
       CASE WHEN n % 100 < 90 THEN 'COMPLETED'
            WHEN n % 100 < 94 THEN 'PENDING'
            WHEN n % 100 < 97 THEN 'PROCESSING'
            WHEN n % 100 < 99 THEN 'CANCELED'
            ELSE 'DELETED' END,
       1000 + (n * 31) % 99000,
       TIMESTAMP('2005-01-01') + INTERVAL (n * 3153) SECOND,
       CASE WHEN n % 100 >= 90 AND n % 100 < 97 THEN NULL
            ELSE TIMESTAMP('2005-01-01') + INTERVAL (n * 3153 + 172800) SECOND END
FROM seq;

CREATE TABLE products (
  id INT PRIMARY KEY AUTO_INCREMENT,
  name VARCHAR(100) NOT NULL,
  category VARCHAR(30) NOT NULL,
  price INT NOT NULL,
  INDEX idx_price (price),
  INDEX idx_name (name),
  INDEX idx_category_name (category, name)
);
INSERT INTO products (id, name, category, price)
SELECT n,
       CONCAT(ELT(1 + n % 20, 'Apple','Samsung','LG','Sony','Dell','Lenovo','Asus','Xiaomi','Bose','Canon',
                              'Nikon','Philips','Logitech','Razer','Huawei','Acer','HP','Microsoft','Google','Nintendo'),
              ' ', ELT(1 + (n DIV 20) % 8, 'Phone','Laptop','Monitor','Watch','Tablet','Earbuds','Speaker','Keyboard'),
              ' ', n),
       ELT(1 + (n DIV 7) % 5, 'ELECTRONICS','BOOKS','FASHION','FOOD','SPORTS'),
       CASE WHEN n % 50 = 0 THEN 401 + (n * 13) % 1600 ELSE 10 + (n * 7919) % 391 END
FROM seq WHERE n <= 100000;

CREATE TABLE users (
  id INT PRIMARY KEY AUTO_INCREMENT,
  phone VARCHAR(20) NOT NULL,
  email VARCHAR(100) NOT NULL,
  INDEX idx_phone (phone),
  INDEX idx_email (email)
);
INSERT INTO users (id, phone, email)
SELECT n,
       CONCAT('010', LPAD((n * 7919 + 12345678) % 100000000, 8, '0')),
       CONCAT('user', n, '@example.com')
FROM seq WHERE n <= 100000;
UPDATE users SET phone = '01012345678' WHERE id = 7;

ANALYZE TABLE orders, products, users;
```
:::

정리하면, 인덱스를 탔는지는 `EXPLAIN`의 `type`, `possible_keys`, `key`(PostgreSQL은 노드 이름과 `Index Cond`)로 확인한다. 이제 인덱스를 못 쓰게 만드는 조건을 하나씩 본다.

## 2. 컬럼에 함수/연산 적용

이 절에서는 가장 흔한 실수인 "컬럼을 가공한 조건"을 보고, 조건 변환과 함수 인덱스로 고친다.

### 문제 패턴

WHERE 절에서 인덱스가 걸린 컬럼에 함수나 연산을 적용하면, 옵티마이저가 인덱스를 활용하지 못하고 전체 행을 스캔한다.

```sql
-- 인덱스: created_at에 인덱스 존재
-- 인덱스를 타지 않는다
SELECT * FROM orders WHERE YEAR(created_at) = 2024;
SELECT * FROM orders WHERE DATE(created_at) = '2024-01-01';

-- 인덱스: price에 인덱스 존재
-- 인덱스를 타지 않는다
SELECT * FROM products WHERE price + 100 > 500;
SELECT * FROM products WHERE price * 1.1 > 1000;
```

- `YEAR(created_at)`은 날짜에서 연도만 꺼내는 함수, `DATE(created_at)`은 시각을 떼고 날짜만 남기는 함수다.
- `price + 100`, `price * 1.1`은 컬럼 값으로 계산한 새 값이다.

B-Tree 인덱스는 컬럼의 원본 값으로 정렬되어 있다. 함수를 적용하면 인덱스에 저장된 값과 비교 대상이 달라지므로 인덱스 탐색이 불가능하다. 인덱스에는 `2024-03-15 10:20:00` 같은 원래 값이 순서대로 들어 있을 뿐, `YEAR()`를 적용한 결과(2024)는 어디에도 없다. 그래서 DB는 모든 행을 꺼내 하나씩 `YEAR()`를 계산해 본다.

![컬럼에 함수를 씌우면 모든 인덱스 항목에 함수를 적용해야 하고, 범위 조건으로 바꾸면 시작점부터 필요한 구간만 읽는다](/images/study-db-optimization/02-function-on-column-light.png)
![컬럼에 함수를 씌우면 모든 인덱스 항목에 함수를 적용해야 하고, 범위 조건으로 바꾸면 시작점부터 필요한 구간만 읽는다](/images/study-db-optimization/02-function-on-column-dark.png)

MySQL 8.4에서 네 쿼리의 `EXPLAIN`은 모두 같은 모양이었다.

| 조건 | type | possible_keys | key | rows | Extra |
|---|---|---|---|---:|---|
| `YEAR(created_at) = 2024` | ALL | NULL | NULL | 199584 | Using where |
| `DATE(created_at) = '2024-01-01'` | ALL | NULL | NULL | 199584 | Using where |
| `price + 100 > 500` | ALL | NULL | NULL | 99934 | Using where |
| `price * 1.1 > 1000` | ALL | NULL | NULL | 99934 | Using where |

`possible_keys`가 `NULL`이다. `created_at`, `price`에 인덱스가 있는데도 후보에조차 오르지 못했다. `rows`는 테이블 전체 행 수의 추정치다.

### 해결책 1: 조건 변환

함수를 제거하고 범위 조건으로 변환한다. 방법은 "컬럼은 그대로 두고, 계산은 상수 쪽으로 옮긴다"이다.

```sql
-- YEAR(created_at) = 2024 → 범위 조건으로 변환
SELECT * FROM orders
WHERE created_at >= '2024-01-01' AND created_at < '2025-01-01';

-- price + 100 > 500 → 상수를 이동
SELECT * FROM products WHERE price > 400;
```

- 2024년 전체는 "2024-01-01 0시 이상, 2025-01-01 0시 미만"이다. 끝을 `< 다음 해 첫날`로 쓰는 반열림 구간이 안전하다. `BETWEEN '2024-01-01' AND '2024-12-31'`로 쓰면 `DATETIME` 컬럼에서 12월 31일 0시 이후(예: `2024-12-31 10:00:00`)가 빠진다. `'2024-12-31'`이 `2024-12-31 00:00:00`으로 바뀌어 비교되기 때문이다.
- `price + 100 > 500`은 양쪽에서 100을 빼면 `price > 400`이다. `price * 1.1 > 1000`도 `price > 1000 / 1.1`처럼 상수 쪽을 계산하게 쓰면 된다. 실험에서 `price > 1000 / 1.1`도 `range`로 인덱스를 썼다.

| 조건 | type | possible_keys | key | rows | Extra |
|---|---|---|---|---:|---|
| `created_at >= '2024-01-01' AND created_at < '2025-01-01'` | range | idx_created_at | idx_created_at | 9855 | Using index condition |
| `price > 400` | range | idx_price | idx_price | 2000 | Using index condition |

이번에는 `type`이 `range`이고 `key`에 인덱스가 들어갔다. `EXPLAIN ANALYZE`로 실제로 읽은 행과 시간을 비교하면 차이가 분명하다(같은 쿼리를 두 번씩 실행).

| 조건 | 실제로 읽은 행 | 실행 시간 |
|---|---:|---:|
| `YEAR(created_at) = 2024` | 200,000 | 31.7~96.6ms |
| `created_at >= '2024-01-01' AND created_at < '2025-01-01'` | 9,855 | 4.5~5.3ms |

`YEAR()` 쪽은 테이블 전체를 읽은 뒤 `Filter`로 9,855행을 남겼고, 범위 조건은 인덱스에서 9,855행만 읽었다. 결과는 같다.

### 해결책 2: 함수 인덱스

조건 변환이 불가능한 경우, 함수 인덱스(Function-Based Index)를 생성한다. 예를 들어 이메일을 대소문자 구분 없이 찾는 `LOWER(email) = ?`는 상수 쪽으로 옮길 방법이 없다. 함수 인덱스는 컬럼 값 대신 함수를 적용한 결과로 정렬한 인덱스다.

```sql
-- MySQL 8.0+ 함수 인덱스
ALTER TABLE orders ADD INDEX idx_year_created ((YEAR(created_at)));

-- PostgreSQL 함수 인덱스
CREATE INDEX idx_year_created ON orders (EXTRACT(YEAR FROM created_at));
CREATE INDEX idx_lower_email ON users (LOWER(email));
```

- MySQL에서는 식을 괄호로 한 번 더 감싼다(`((YEAR(created_at)))`). 괄호가 없으면 컬럼 이름으로 읽는다. 정확히는 MySQL 8.0.13부터 이 기능(함수 키 파트)을 지원한다. MySQL은 내부적으로 숨은 가상 컬럼(값을 저장하지 않고 필요할 때 계산하는 컬럼)을 만들고 그 컬럼에 인덱스를 건다.
- PostgreSQL은 표현식 인덱스(expression index)라고 부른다. `EXTRACT(YEAR FROM created_at)`는 PostgreSQL에서 연도를 꺼내는 표준 SQL 문법이다.

함수 인덱스를 사용하려면 WHERE 절의 표현식이 인덱스 정의와 정확히 일치해야 한다. 실험으로 확인했다.

| DBMS | 인덱스 | 쿼리 조건 | 결과 |
|---|---|---|---|
| MySQL 8.4 | `(YEAR(created_at))` | `YEAR(created_at) = 2024` | `ref`, key `idx_year_created`, rows 9855 |
| MySQL 8.4 | `(YEAR(created_at))` | `EXTRACT(YEAR FROM created_at) = 2024` | `ALL`, possible_keys `NULL` |
| PostgreSQL 18 | `(EXTRACT(YEAR FROM created_at))` | `EXTRACT(YEAR FROM created_at) = 2024` | `Index Scan using idx_year_created` |
| PostgreSQL 18 | `(EXTRACT(YEAR FROM created_at))` | `date_part('year', created_at) = 2024` | `Seq Scan` |
| PostgreSQL 18 | `(LOWER(email))` | `LOWER(email) = 'user7@example.com'` | `Index Scan using idx_lower_email` |
| PostgreSQL 18 | `(LOWER(email))` | `email = 'user7@example.com'` | `Seq Scan` |

`EXTRACT(YEAR FROM ...)`와 `YEAR(...)`, `EXTRACT`와 `date_part`는 사람이 보기에 같은 뜻이지만 옵티마이저는 식이 다르면 다른 것으로 본다. 함수 인덱스로 MySQL의 `YEAR()` 쿼리를 실행하면 9,855행을 5.8ms에 읽었다.

함수 인덱스도 인덱스라서 쓰기(INSERT, UPDATE)마다 갱신 비용이 들고 공간을 차지한다. 조건 변환으로 기존 인덱스를 쓸 수 있으면 그쪽이 먼저다.

### 함수 인덱스의 제약 (심화)

::: info 처음 읽는다면
이 절은 함수 인덱스를 만들다 오류를 만났을 때 필요한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

함수 인덱스에는 같은 입력이면 언제나 같은 결과를 내는 함수만 쓸 수 있다. 결과가 바뀌면 이미 정렬해 둔 인덱스가 틀려지기 때문이다.

- PostgreSQL은 이런 함수를 `IMMUTABLE`이라 부른다. `created_at`이 `timestamp with time zone`(timestamptz) 타입이면 `EXTRACT(YEAR FROM created_at)`의 결과가 세션의 시간대 설정에 따라 달라질 수 있어서, 인덱스를 만들 때 `ERROR: functions in index expression must be marked IMMUTABLE`이 난다(PostgreSQL 18에서 확인). 이때는 `EXTRACT(YEAR FROM created_at AT TIME ZONE 'Asia/Seoul')`처럼 시간대를 고정한 식으로 인덱스를 만들고 쿼리도 같은 식으로 쓴다.
- MySQL은 생성 컬럼에 쓸 수 있는 함수만 함수 키 파트에 쓸 수 있다. `NOW()`처럼 부를 때마다 결과가 달라지는 함수, 서브쿼리, 사용자 변수는 안 된다. 함수 키 파트는 기본 키에 넣을 수 없다.

## 3. 묵시적 형 변환

이 절에서는 타입이 다른 값을 비교할 때 DB가 몰래 타입을 바꾸면서 인덱스를 못 쓰게 되는 경우를 본다. 어느 쪽이 바뀌느냐에 따라 결과가 정반대라는 점이 핵심이다.

### 문제 패턴

컬럼 타입과 비교값의 타입이 다르면 MySQL이 자동으로 타입을 변환한다. 이것을 묵시적 형 변환(implicit type conversion)이라 한다. 이때 컬럼 값이 변환되면 인덱스를 사용하지 못한다. 상수만 변환되면 인덱스를 그대로 쓴다.

```sql
-- phone 컬럼이 VARCHAR인 경우
-- 숫자와 비교 → 컬럼 값을 행마다 숫자(DOUBLE)로 바꿔 비교 → Full Scan
SELECT * FROM users WHERE phone = 01012345678;

-- id 컬럼이 INT인 경우
-- 문자열 상수와 비교 → 상수 '1001'만 숫자로 바뀐다 → 인덱스 사용(const)
SELECT * FROM orders WHERE id = '1001';
```

<strong>규칙</strong>: MySQL은 숫자 ↔ 문자열 비교 시 문자열을 숫자로 변환한다. 더 정확히는 둘 다 실수(DOUBLE)로 바꿔 비교한다(MySQL 매뉴얼의 형 변환 규칙). VARCHAR 컬럼에 숫자 리터럴을 넣으면 VARCHAR 컬럼의 모든 값이 숫자로 변환되어 인덱스가 무력화된다.

왜 컬럼 쪽이 변환되면 인덱스를 못 쓸까? 문자열 인덱스는 `'01012345678'`, `'1'`, `'10'`, `'9'`처럼 글자 순서로 정렬되어 있다. 그런데 숫자로 바꾸면 `'1'`, `' 1'`(앞에 공백), `'1a'`가 모두 1이 된다. 숫자 1에 해당하는 문자열이 인덱스 여기저기에 흩어져 있으니, 어디부터 어디까지 읽어야 할지 정할 수 없다. 반대로 `id = '1001'`은 상수 `'1001'` 하나만 1001로 바꾸면 되므로 숫자 순서로 정렬된 인덱스에서 바로 찾는다.

![문자열 컬럼을 숫자와 비교하면 모든 행의 값을 숫자로 바꿔야 하고, 숫자 컬럼을 문자열과 비교하면 상수 하나만 바꾼다](/images/study-db-optimization/02-implicit-conversion-light.png)
![문자열 컬럼을 숫자와 비교하면 모든 행의 값을 숫자로 바꿔야 하고, 숫자 컬럼을 문자열과 비교하면 상수 하나만 바꾼다](/images/study-db-optimization/02-implicit-conversion-dark.png)

MySQL 8.4에서 확인한 결과다.

| 조건 | 무엇이 변환되나 | type | possible_keys | key | rows |
|---|---|---|---|---|---:|
| `phone = 01012345678` | 컬럼(행마다) | ALL | idx_phone | NULL | 99882 |
| `phone = '01012345678'` | 없음 | ref | idx_phone | idx_phone | 1 |
| `id = '1001'` | 상수 하나 | const | PRIMARY | PRIMARY | 1 |
| `user_id = '100'` | 상수 하나 | ref | idx_user | idx_user | 10 |

첫 줄은 `possible_keys`에 `idx_phone`이 있는데 `key`가 `NULL`이다. 후보로는 보였지만 실제로는 쓸 수 없었다는 뜻이고, 이유는 다음 절의 경고가 알려 준다.

형 변환은 속도만 망치지 않는다. 결과도 바꾼다. 숫자 리터럴 `01012345678`은 앞의 0이 사라진 1012345678이므로, MySQL에서 `'01012345678'`, `'1012345678'`, `' 1012345678'`이 모두 이 숫자와 같다고 나온다. 하이픈이 든 `'010-1234-5678'`은 앞의 `010`까지만 숫자로 읽혀 10이 되므로 같지 않다고 나오고, `Truncated incorrect DOUBLE value: '010-1234-5678'` 경고가 붙는다(MySQL 8.4에서 확인).

### SHOW WARNINGS로 확인

```sql
EXPLAIN SELECT * FROM users WHERE phone = 01012345678;
SHOW WARNINGS;
```

`SHOW WARNINGS`는 바로 앞 문장이 남긴 경고와 메모를 보여 준다. `EXPLAIN` 뒤에 실행하면 옵티마이저가 남긴 메모를 볼 수 있다. MySQL 8.4.13의 실제 출력이다(Note의 SELECT 목록은 줄였다).

```text
Level   | Code | Message
Warning | 1739 | Cannot use ref access on index 'idx_phone' due to type or collation conversion on field 'phone'
Warning | 1739 | Cannot use range access on index 'idx_phone' due to type or collation conversion on field 'phone'
Note    | 1003 | /* select#1 */ select ... from `o01`.`users` where (`o01`.`users`.`phone` = 1012345678)
```

- Warning 1739는 말 그대로 "형 변환이나 콜레이션 변환 때문에 `idx_phone`으로 같은 값 찾기(ref)도, 범위 찾기(range)도 못 한다"는 뜻이다. 이 경고가 보이면 컬럼 쪽이 변환되고 있는 것이다.
- Note 1003은 옵티마이저가 다시 쓴 쿼리다. 비교 대상이 따옴표 없는 숫자 `1012345678`로 남아 있다.

경고 문구의 "collation conversion"처럼, 문자 집합이나 콜레이션(문자열을 비교하고 정렬하는 규칙)이 다른 두 문자열 컬럼을 조인할 때도 같은 이유로 인덱스를 못 쓸 수 있다. 조인이 이유 없이 느리면 양쪽 컬럼의 타입, 문자 집합, 콜레이션이 같은지 확인한다.

### 해결책: 타입 일치

```sql
-- 올바른 방법: 문자열 리터럴 사용
SELECT * FROM users WHERE phone = '01012345678';

-- ORM 사용 시 파라미터 타입 명시 (MyBatis 예시)
-- #{phone, jdbcType=VARCHAR}
```

애플리케이션 레이어에서 파라미터 바인딩 타입을 컬럼 타입과 일치시키는 것이 근본 해결책이다. SQL을 직접 쓰지 않는 ORM에서도 같은 일이 생긴다. 예를 들어 JPA 엔티티의 전화번호 필드를 `Long`으로 선언하면 숫자로 바인딩되어 VARCHAR 컬럼과 비교된다. 전화번호, 우편번호, 주민번호처럼 숫자로만 된 "코드"는 계산에 쓰지 않으므로 컬럼도 필드도 문자열로 맞춘다.

PostgreSQL은 이 상황을 다르게 다룬다. 타입 검사가 엄격해서 `phone = 01012345678`(VARCHAR와 정수 비교)은 실행 전에 `ERROR: operator does not exist: character varying = integer`로 실패한다. 조용히 느려지는 대신 바로 오류가 나므로 오히려 찾기 쉽다. 따옴표로 쓴 `id = '1001'`은 타입이 정해지지 않은 상수로 보고 정수로 해석해 `Index Scan using orders_pkey`가 된다(PostgreSQL 18에서 확인).

## 4. NOT IN, !=, IS NULL

이 절에서는 "~이 아닌" 행을 찾는 조건 세 가지를 본다. NOT IN은 인덱스보다 먼저 결과가 틀릴 수 있다는 점, `!=`와 IS NULL은 생각보다 인덱스를 잘 쓴다는 점이 핵심이다.

### NOT IN에 NULL 포함 시 결과가 0행이 된다

먼저 NULL의 성질을 짚자. NULL은 "값이 없음, 모름"을 뜻한다. NULL과 무엇을 비교하든 결과는 참(TRUE)도 거짓(FALSE)도 아닌 UNKNOWN(알 수 없음)이다. 그리고 WHERE 절은 조건이 TRUE인 행만 남긴다. 이 세 값 논리 때문에 `NOT IN` 목록에 NULL이 포함되면 예상치 못한 결과가 나온다.

```sql
-- status_list에 NULL이 포함된 경우
SELECT * FROM orders WHERE status NOT IN ('CANCELED', NULL, 'DELETED');
-- 결과: 0건 (항상 빈 결과)
```

작은 테이블로 확인해 보자(sqlite3로 실행, MySQL 8.4와 PostgreSQL 18도 같은 결과).

입력 `orders`:

| id | status |
|---:|---|
| 1 | PENDING |
| 2 | COMPLETED |
| 3 | CANCELED |
| 4 | DELETED |
| 5 | COMPLETED |

`status NOT IN ('CANCELED', NULL, 'DELETED')`의 결과: (결과 없음, 0행)

NULL을 뺀 `status NOT IN ('CANCELED', 'DELETED')`의 결과:

| id | status |
|---:|---|
| 1 | PENDING |
| 2 | COMPLETED |
| 5 | COMPLETED |

`NOT IN (a, b, NULL)`은 내부적으로 `value != a AND value != b AND value != NULL`로 처리된다. `value != NULL`은 항상 UNKNOWN이므로, 전체 조건은 FALSE가 되거나 UNKNOWN이 될 뿐 TRUE가 될 수 없다. 행마다 따져 보면 다음과 같다.

| status | `<> 'CANCELED'` | `<> NULL` | `<> 'DELETED'` | 셋의 AND | 남는가 |
|---|---|---|---|---|---|
| PENDING | TRUE | UNKNOWN | TRUE | UNKNOWN | 아니오 |
| COMPLETED | TRUE | UNKNOWN | TRUE | UNKNOWN | 아니오 |
| CANCELED | FALSE | UNKNOWN | TRUE | FALSE | 아니오 |
| DELETED | TRUE | UNKNOWN | FALSE | FALSE | 아니오 |

![NOT IN 목록에 NULL이 섞이면 모든 행의 조건이 FALSE나 UNKNOWN이 되어 0행이 된다](/images/study-db-optimization/02-not-in-null-light.png)
![NOT IN 목록에 NULL이 섞이면 모든 행의 조건이 FALSE나 UNKNOWN이 되어 0행이 된다](/images/study-db-optimization/02-not-in-null-dark.png)

목록에 NULL을 직접 쓰는 일은 드물다. 실무에서 문제가 되는 것은 서브쿼리 결과에 NULL이 섞이는 경우다. `canceled_orders.order_id`에 NULL인 행이 하나라도 있으면 `WHERE id NOT IN (SELECT order_id FROM canceled_orders)`는 항상 0행이다. 실험용 20만 행 테이블에서 이 쿼리는 MySQL 8.4와 PostgreSQL 18 모두 0행을 돌려줬다. 오류가 나지 않고 빈 결과만 나오므로 알아채기 어렵다.

<strong>NOT EXISTS 대안</strong>

```sql
-- NOT IN 대신 NOT EXISTS 사용
SELECT * FROM orders o
WHERE NOT EXISTS (
    SELECT 1 FROM canceled_orders c WHERE c.order_id = o.id
);
```

`NOT EXISTS (서브쿼리)`는 서브쿼리 결과가 한 행도 없을 때 TRUE다. 각 주문마다 "이 주문 번호와 같은 `order_id`가 있는가"만 묻는다. NULL은 어떤 값과도 같지 않으므로 NULL 행은 아무 주문과도 짝이 되지 않고, 결과를 망치지 않는다.

입력 `canceled_orders`:

| id | order_id |
|---:|---|
| 1 | 3 |
| 2 | NULL |

결과:

| id | status |
|---:|---|
| 1 | PENDING |
| 2 | COMPLETED |
| 4 | DELETED |
| 5 | COMPLETED |

같은 데이터에서 `WHERE o.id NOT IN (SELECT order_id FROM canceled_orders)`는 0행이다. 20만 행 실험에서도 `NOT EXISTS`는 196,000행을 돌려줬다. 서브쿼리에 `WHERE order_id IS NOT NULL`을 붙이거나 컬럼을 `NOT NULL`로 정의해도 해결된다. 서브쿼리 문법은 [데이터베이스 20장](/study/database/20-subquery)에서, `NOT IN`이 NULL을 만났을 때의 이야기는 [21장](/study/database/21-exists-in)에서 다룬다.

성능도 나쁘지 않다. MySQL 8.4의 `EXPLAIN FORMAT=TREE`로 보면 `NOT EXISTS`는 `Nested loop antijoin`으로 실행됐다. 안티 조인(anti join)은 "짝이 없는 행만 남기는" 조인이다. PostgreSQL 18은 같은 쿼리를 `Hash Anti Join`으로 실행했다. 반면 NULL이 들어갈 수 있는 컬럼에 대한 `NOT IN`은 NULL 처리 규칙을 지켜야 해서 안티 조인으로 바뀌지 않았다(MySQL은 서브쿼리 필터, PostgreSQL은 `hashed SubPlan`).

### LEFT JOIN ... WHERE IS NULL 패턴

```sql
-- 특정 조건을 만족하지 않는 행을 찾을 때
SELECT o.*
FROM orders o
LEFT JOIN order_items oi ON o.id = oi.order_id
WHERE oi.id IS NULL;   -- 주문 아이템이 없는 주문
```

LEFT JOIN은 왼쪽 테이블의 행을 모두 남기고, 오른쪽에 짝이 없으면 오른쪽 컬럼을 NULL로 채운다. 그래서 오른쪽의 기본 키(`oi.id`)가 NULL인 행이 "짝이 없는" 행이다. JOIN은 [데이터베이스 17장](/study/database/17-join)에서 다룬다.

입력 `order_items`(위 `orders`와 함께):

| id | order_id |
|---:|---:|
| 1 | 1 |
| 2 | 2 |
| 3 | 2 |
| 4 | 5 |

결과:

| id | status |
|---:|---|
| 3 | CANCELED |
| 4 | DELETED |

이 패턴은 Anti-Join으로, NOT IN이나 NOT EXISTS보다 옵티마이저가 최적화하기 유리한 경우가 있다. 다만 MySQL 8.4에서 확인하면 이 쿼리도 `NOT EXISTS`와 같은 `Nested loop antijoin` 계획이 됐다. 요즘 옵티마이저에서는 두 방법의 차이가 거의 없으니, 읽기 쉬운 쪽을 고르고 `EXPLAIN`으로 확인한다.

`IS NULL`로 검사할 컬럼은 오른쪽 테이블의 기본 키처럼 원래 NULL이 될 수 없는 컬럼이어야 한다. NULL이 들어갈 수 있는 컬럼을 쓰면, 짝은 있는데 그 컬럼 값이 NULL인 행까지 "짝 없음"으로 잘못 잡힌다.

### != 와 인덱스

`!=`(또는 `<>`)는 "이 값이 아닌 행"을 찾는다. 흔히 "`!=`는 B-Tree 인덱스에서 범위 탐색이 불가능해 풀 스캔이 된다"고 하지만, 실제로는 DBMS마다 다르다.

- MySQL(InnoDB)은 `!=`를 두 구간으로 바꿔 인덱스 범위 탐색을 할 수 있다. 매뉴얼의 범위 최적화 설명도 B-Tree 인덱스에서 `!=`, `<>`를 범위 조건으로 꼽는다. 실험에서 `FORCE INDEX`로 확인한 계획은 `Index range scan on orders using idx_status over (status < 'COMPLETED') OR ('COMPLETED' < status)`였다.
- PostgreSQL의 B-Tree는 비교 연산자 가운데 `<`, `<=`, `=`, `>=`, `>`(그리고 이것들로 바꿀 수 있는 `BETWEEN`, `IN`)와 `IS NULL`을 인덱스 조건으로 쓴다. `<>`는 여기에 없어서 인덱스로 찾지 못한다.

그래도 `!=`가 풀 스캔이 되기 쉬운 이유는 전체 행의 대부분을 반환하는 조건이기 때문이다. 대부분의 행이 걸리면 인덱스를 쓸 수 있어도 풀 스캔이 더 싸다(7절).

```sql
-- 인덱스를 타지 않거나 효율이 낮다
SELECT * FROM orders WHERE status != 'CANCELED';

-- 대안: IN으로 변환
SELECT * FROM orders WHERE status IN ('PENDING', 'PROCESSING', 'COMPLETED');
```

실험 데이터에서 두 쿼리는 모두 97~98%의 행이 걸린다. 그래서 MySQL은 둘 다 풀 테이블 스캔을 골랐다. IN으로 바꿔도 걸리는 행 수가 같으면 결과도 같다.

| DBMS | 조건 | 걸리는 행 | 계획 |
|---|---|---:|---|
| MySQL 8.4 | `status != 'CANCELED'` | 98% | ALL (possible_keys에 idx_status) |
| MySQL 8.4 | `status IN ('PENDING', 'PROCESSING', 'COMPLETED')` | 97% | ALL (possible_keys에 idx_status) |
| MySQL 8.4 | `status != 'COMPLETED'` | 10% | range (idx_status) |
| MySQL 8.4 | `status NOT IN ('COMPLETED', 'PENDING')` | 6% | range (idx_status), rows 12000 |
| PostgreSQL 18 | `status <> 'CANCELED'` | 98% | Seq Scan |
| PostgreSQL 18 | `status <> 'COMPLETED'` | 10% | Seq Scan |
| PostgreSQL 18 | `status IN ('PENDING', 'PROCESSING', 'CANCELED', 'DELETED')` | 10% | Bitmap Index Scan on idx_status |

IN 변환이 효과를 보는 경우는 두 가지가 겹칠 때다. 첫째, 남는 값들이 전체에서 적은 비율이어야 한다. 둘째, PostgreSQL처럼 `<>`를 인덱스로 찾지 못하는 DBMS여야 효과가 크다. 위 표에서 PostgreSQL은 같은 10%를 `<>`로 쓰면 풀 스캔, IN 목록으로 쓰면 인덱스를 썼다. IN 목록은 나중에 상태 값이 추가되면 조건을 함께 고쳐야 한다는 점도 기억해 둔다.

MySQL의 10% 행(`status != 'COMPLETED'`)은 데이터를 넣은 직후에는 `ALL`이었고, 인덱스 페이지가 메모리(버퍼 풀)에 올라온 뒤에는 `range`가 됐다. 경계에 가까운 조건은 이렇게 상황에 따라 계획이 바뀐다. 이유는 7절에서 본다.

선택도가 낮은 경우, 즉 조건에 맞는 행이 전체의 5% 이하처럼 적을 때는 옵티마이저가 인덱스를 사용할 수도 있다. 5%는 어림값이고, 실제로는 옵티마이저가 비용을 계산해 정한다. EXPLAIN으로 실제 실행 계획을 확인한다. 옵티마이저의 판단이 틀렸다는 확신이 있으면 MySQL의 `FORCE INDEX` 같은 인덱스 힌트를 검토할 수 있지만, 데이터 분포가 바뀌면 오히려 독이 되므로 마지막 수단으로 둔다. PostgreSQL에는 기본 힌트 기능이 없다.

![부정 조건 정리: NULL이 섞인 NOT IN은 0행, NULL 없는 NOT IN과 !=는 걸리는 행이 적을 때만 인덱스 범위 탐색](/images/study-db-optimization/02-negation-summary-light.png)
![부정 조건 정리: NULL이 섞인 NOT IN은 0행, NULL 없는 NOT IN과 !=는 걸리는 행이 적을 때만 인덱스 범위 탐색](/images/study-db-optimization/02-negation-summary-dark.png)

### IS NULL과 인덱스

"IS NULL은 인덱스를 못 탄다"는 말도 흔하다. MySQL과 PostgreSQL에서는 사실이 아니다. 두 DBMS의 B-Tree 인덱스는 NULL 값도 인덱스에 담기 때문에, MySQL 매뉴얼의 표현대로 `col_name IS NULL`을 `col_name = 상수`와 같은 방식으로 인덱스와 범위로 찾을 수 있다.

실험 데이터에서 `shipped_at`(배송 시각)은 아직 배송되지 않은 7%가 NULL이다.

| DBMS | 조건 | 걸리는 행 | 계획 |
|---|---|---:|---|
| MySQL 8.4 | `shipped_at IS NULL` | 7% | ref (idx_shipped_at), rows 14000 |
| MySQL 8.4 | `shipped_at IS NOT NULL` | 93% | ALL (possible_keys에 idx_shipped_at) |
| PostgreSQL 18 | `shipped_at IS NULL` | 7% | Index Scan using idx_shipped_at, `Index Cond: (shipped_at IS NULL)` |
| PostgreSQL 18 | `shipped_at IS NOT NULL` | 93% | Seq Scan |

`IS NULL`은 인덱스를 썼고, `IS NOT NULL`은 93%가 걸리니 풀 스캔이 됐다. `!=`와 같은 이야기다. MySQL은 `col = 값 OR col IS NULL`도 한 번에 인덱스로 찾고, 이때 `EXPLAIN`의 `type`에 `ref_or_null`이 보인다.

이 오해는 오라클에서 왔다. 오라클의 B-Tree 인덱스는 키 컬럼이 모두 NULL인 행을 인덱스에 넣지 않아서, 단일 컬럼 인덱스로는 `IS NULL`을 찾을 수 없다. DBMS마다 다르니 쓰는 DBMS에서 `EXPLAIN`으로 확인하는 습관이 중요하다.

## 5. OR 조건과 인덱스

이 절에서는 OR로 묶인 조건이 인덱스를 쓰는 방식을 본다. 결론은 "OR는 양쪽 모두 인덱스가 있어야 한다"이다.

AND와 비교하면 이해가 쉽다. `user_id = 100 AND amount = 5000`은 `user_id` 인덱스로 10행을 찾은 뒤 `amount`를 확인하면 된다. 한쪽 인덱스만으로 후보를 줄일 수 있다. 반면 `user_id = 100 OR amount = 5000`은 `amount = 5000`인 행도 모두 찾아야 하는데, `amount`에 인덱스가 없으면 그 행들을 찾으려고 결국 전체를 읽어야 한다.

| 조건 | MySQL 8.4 계획 | 실제로 읽은 행 | 실행 시간 |
|---|---|---:|---:|
| `user_id = 100 OR user_id = 200` | range (idx_user), rows 20 | | |
| `user_id = 100 OR status = 'DELETED'` | index_merge, `Using union(idx_user,idx_status)` | 2,010 | 3.3ms |
| `user_id = 100 OR amount = 5000` | ALL (possible_keys에 idx_user) | 200,000 | 34ms |

- 같은 컬럼의 OR는 `IN (100, 200)`과 같아서 그냥 인덱스 범위 탐색이 된다.
- 다른 컬럼이 둘 다 인덱스를 가지면 MySQL은 인덱스 머지(index merge)를 쓴다. 각 인덱스로 행 위치를 찾은 뒤 합집합을 만들고, 중복을 빼서 행을 읽는다. 실험에서는 `user_id = 100`인 10행과 `status = 'DELETED'`인 2,000행을 합쳐 2,010행만 읽었다.
- PostgreSQL 18도 같은 쿼리를 `BitmapOr`로 실행했다. 두 `Bitmap Index Scan`의 결과(행 위치 목록)를 OR로 합친 뒤 테이블을 읽는다.
- `amount`에는 인덱스가 없어서 MySQL은 `ALL`, PostgreSQL은 `Parallel Seq Scan`이 됐다. 12행을 돌려주려고 20만 행을 읽었다.

![OR의 양쪽에 인덱스가 있으면 각 인덱스의 결과를 합치고, 한쪽이라도 없으면 테이블 전체를 읽는다](/images/study-db-optimization/02-or-index-light.png)
![OR의 양쪽에 인덱스가 있으면 각 인덱스의 결과를 합치고, 한쪽이라도 없으면 테이블 전체를 읽는다](/images/study-db-optimization/02-or-index-dark.png)

고치는 방법은 두 가지다.

1. 인덱스가 없는 쪽 컬럼에 인덱스를 만든다. 그러면 인덱스 머지나 BitmapOr로 바뀔 수 있다.
2. 조건을 나눠 각각 인덱스를 타게 하고 `UNION`으로 합친다. 옵티마이저가 인덱스 머지를 고르지 않을 때 쓴다.

```sql
SELECT * FROM orders WHERE user_id = 100
UNION
SELECT * FROM orders WHERE status = 'DELETED';
```

`UNION`은 두 결과를 합치면서 중복 행을 없앤다. 양쪽 조건을 모두 만족하는 행이 두 번 나오면 안 되므로 OR를 바꿀 때는 `UNION`을 쓴다. `UNION ALL`은 중복을 없애지 않아 더 빠르지만, 두 조건이 겹칠 수 없을 때만 쓴다.

## 6. LIKE 선행 와일드카드

이 절에서는 문자열 검색에서 가장 자주 만나는 `LIKE '%검색어%'`가 인덱스를 못 타는 이유와 대안을 본다. `%`는 "아무 글자나 0개 이상"을 뜻하는 와일드카드다.

### 인덱스를 타지 못하는 이유

```sql
-- 인덱스 사용 불가: 선행 와일드카드
SELECT * FROM products WHERE name LIKE '%keyword%';
SELECT * FROM products WHERE name LIKE '%keyword';

-- 인덱스 사용 가능: 후행 와일드카드
SELECT * FROM products WHERE name LIKE 'keyword%';
```

B-Tree 인덱스는 접두사(prefix) 기반으로 정렬된다. `'keyword%'`는 `'keyword'`로 시작하는 범위를 탐색할 수 있지만, `'%keyword'`는 시작점을 알 수 없으므로 전체를 스캔해야 한다. 사전에서 "사과"로 시작하는 낱말은 한곳에 모여 있지만, "과"로 끝나는 낱말은 사전 전체에 흩어져 있는 것과 같다.

실험용 `products`(10만 행, `name`에 인덱스)에서 확인한 MySQL 8.4 결과다.

| 조건 | type | possible_keys | key | rows | 실제로 읽은 행 | 실행 시간 |
|---|---|---|---|---:|---:|---:|
| `name LIKE '%Watch%'` | ALL | NULL | NULL | 99934 | 100,000 | 46ms |
| `name LIKE '%Watch'` | ALL | NULL | NULL | 99934 | | |
| `name LIKE 'Apple%'` | range | idx_name | idx_name | 8112 | | |
| `name LIKE 'Apple Watch%'` | range | idx_name | idx_name | 625 | 625 | 1.1ms |

앞이 정해진 LIKE는 옵티마이저가 범위 조건으로 바꿔서 처리한다. `EXPLAIN ANALYZE`에 `Index range scan ... over ('Apple Watch' <= name <= 'Apple Watch...')`처럼 나온다. PostgreSQL은 이 변환을 더 분명하게 보여 준다. `name LIKE 'Apple Watch%'`가 `Index Cond: ((name ~>=~ 'Apple Watch') AND (name ~<~ 'Apple Watci'))`, 즉 "Apple Watch 이상, Apple Watci 미만"이라는 범위로 바뀐다.

![앞이 정해진 LIKE는 정렬된 인덱스에서 한 구간만 읽고, 앞이 와일드카드인 LIKE는 흩어진 항목을 찾으려 전체를 읽는다](/images/study-db-optimization/02-like-prefix-light.png)
![앞이 정해진 LIKE는 정렬된 인덱스에서 한 구간만 읽고, 앞이 와일드카드인 LIKE는 흩어진 항목을 찾으려 전체를 읽는다](/images/study-db-optimization/02-like-prefix-dark.png)

::: warning PostgreSQL에서는 'keyword%'도 인덱스를 못 탈 수 있다
PostgreSQL은 데이터베이스의 콜레이션이 `C`가 아니면 일반 B-Tree 인덱스로 `LIKE 'keyword%'`를 처리하지 못한다. 실험 컨테이너의 콜레이션은 `en_US.utf8`이었고, `name` 인덱스가 있어도 `LIKE 'Apple Watch%'`가 `Seq Scan`이었다. 패턴 검색용 연산자 클래스로 인덱스를 따로 만들어야 한다.

```sql
CREATE INDEX idx_name_pattern ON products (name varchar_pattern_ops);  -- text 컬럼이면 text_pattern_ops
```

이 인덱스를 만든 뒤에는 `Bitmap Index Scan on idx_name_pattern`으로 바뀌었다. 다만 이 인덱스는 글자 코드 순서로 정렬하므로, 콜레이션 순서가 필요한 `ORDER BY name`이나 `<`, `>` 비교에는 원래 인덱스를 쓴다.
:::

### 대안 1: PostgreSQL pg_trgm GIN 인덱스

[LIKE 검색 최적화 포스트](/posts/database/2025-09-30-likesearch)에서 pg_trgm GIN 인덱스를 상세히 다룬다. 약 98만 건의 리뷰 데이터로 적용 전후의 실행 계획을 비교한 글이다.

```sql
-- 확장 설치
CREATE EXTENSION IF NOT EXISTS pg_trgm;

-- GIN 인덱스 생성
CREATE INDEX idx_products_name_trgm ON products USING GIN (name gin_trgm_ops);

-- 이제 LIKE '%keyword%' 쿼리도 인덱스를 사용한다
SELECT * FROM products WHERE name LIKE '%keyword%';
SELECT * FROM products WHERE name ILIKE '%keyword%';  -- 대소문자 무시
```

pg_trgm은 문자열을 3-gram으로 분해하여 GIN 인덱스에 저장한다. 검색어도 동일하게 3-gram으로 분해한 후 교집합을 찾는 방식이다. 단계별로 풀어 보자.

1. 트라이그램(trigram, 3-gram)은 문자열에서 연속한 3글자씩 자른 조각이다. pg_trgm은 낱말마다 앞에 공백 2개, 뒤에 공백 1개를 붙여 자르고, 기본 설정에서 소문자로 바꾼다. 실제로 `SELECT show_trgm('Watch');`를 실행하면 `{"  w"," wa",atc,"ch ",tch,wat}` 여섯 조각이 나온다.
2. GIN(Generalized Inverted Index, 역색인)은 "조각 → 그 조각이 든 행 목록" 모양의 인덱스다. 책 뒤의 찾아보기(낱말 → 쪽 번호 목록)와 같다.
3. `LIKE '%Watch%'`를 받으면 검색어에서 트라이그램(소문자로 바꾼 `wat`, `atc`, `tch`)을 뽑고, 각 조각의 행 목록을 인덱스에서 꺼내 모두에 들어 있는 행(교집합)만 후보로 남긴다. 앞뒤가 `%`라 낱말의 시작과 끝을 알 수 없으므로 공백이 붙은 조각은 쓰지 않는다.
4. 조각이 다 들어 있다고 원래 순서대로 붙어 있다는 보장은 없다. 그림의 `Batch Watt`는 `bat`, `atc`, `tch`, `wat`를 모두 갖지만 `Watch`는 없다. 그래서 후보 행을 실제로 읽어 LIKE 조건을 다시 확인한다. 실행 계획의 `Recheck Cond`가 이 단계다.

![트라이그램 GIN 인덱스: 검색어를 3글자 조각으로 나눠 조각별 행 목록의 교집합을 구한 뒤 원래 조건으로 다시 확인한다](/images/study-db-optimization/02-trigram-gin-light.png)
![트라이그램 GIN 인덱스: 검색어를 3글자 조각으로 나눠 조각별 행 목록의 교집합을 구한 뒤 원래 조건으로 다시 확인한다](/images/study-db-optimization/02-trigram-gin-dark.png)

PostgreSQL 18에서 실행한 결과다(10만 행).

```text
 Bitmap Heap Scan on products  (cost=51.72..88.53 rows=10 width=34) (actual time=0.884..1.602 rows=1380.00 loops=1)
   Recheck Cond: ((name)::text ~~ '%Watch 4%'::text)
   Heap Blocks: exact=81
   Buffers: shared hit=109
   ->  Bitmap Index Scan on idx_products_name_trgm  (cost=0.00..51.71 rows=10 width=0) (actual time=0.866..0.867 rows=1380.00 loops=1)
         Index Cond: ((name)::text ~~ '%Watch 4%'::text)
 Execution Time: 1.699 ms
```

`~~`는 PostgreSQL이 내부에서 `LIKE`를 나타내는 연산자다(`~~*`는 `ILIKE`). 인덱스를 쓰지 못하게 하고(`enable_bitmapscan`, `enable_indexscan`을 끔) 같은 쿼리를 풀 스캔으로 실행하면 98,620행을 걸러 내느라 25.997ms가 걸렸다. `ILIKE '%watch 4%'`도 같은 인덱스를 썼다.

한국어도 된다. 한국어 낱말도 같은 방식으로 3글자 조각이 되고(여러 바이트 글자의 조각은 내부에서 짧은 코드로 바꿔 저장한다), 실험에서 `LIKE '%이어폰%'`이 트라이그램 인덱스로 찾았다. 다만 주의할 점이 있다.

- 검색어가 3글자보다 짧으면 뽑을 트라이그램이 없다. 이때는 인덱스 전체를 훑게 되어 효과가 거의 없다(PostgreSQL 문서도 트라이그램을 뽑을 수 없는 패턴은 인덱스 전체 스캔이 된다고 설명한다). 실험에서 `'%가방%'`처럼 두 글자 검색어는 인덱스 비용 추정이 세 글자 검색어보다 약 18배 컸다. 두 글자 낱말이 많은 한국어에서는 이 한계를 알아 두어야 한다.
- 트라이그램 GIN 인덱스는 글이 길수록 조각이 많아져 커지고, 행을 넣고 고칠 때마다 조각 목록을 갱신하므로 쓰기가 느려진다. 앞이 정해진 검색(`'keyword%'`)만 필요하면 B-Tree가 더 낫다.

### 대안 2: MySQL Full-Text Search

MySQL에는 pg_trgm이 없다. 대신 FULLTEXT(전문 검색) 인덱스가 있다. 전문 검색은 긴 글에서 낱말을 찾는 검색이고, FULLTEXT 인덱스는 "낱말 → 그 낱말이 든 행" 모양의 역색인이다.

```sql
-- Full-Text 인덱스 생성
ALTER TABLE products ADD FULLTEXT INDEX ft_name (name);

-- MATCH ... AGAINST 사용
SELECT * FROM products
WHERE MATCH(name) AGAINST('keyword' IN BOOLEAN MODE);

-- 부분 일치
SELECT * FROM products
WHERE MATCH(name) AGAINST('+key*' IN BOOLEAN MODE);
```

- `MATCH(컬럼) AGAINST(검색어)`가 전문 검색 문법이다. FULLTEXT 인덱스가 있어야 쓸 수 있다.
- `IN BOOLEAN MODE`에서는 연산자를 쓸 수 있다. `+`는 "반드시 포함", `*`는 "이 글자로 시작하는 낱말"(접두어 검색)이다. 그래서 `'+key*'`는 key로 시작하는 낱말이 반드시 든 행이다. 이 부분 일치는 낱말의 앞부분 일치이고, 낱말 가운데를 찾는 `LIKE '%ey%'`와는 다르다.

실험에서 `MATCH(name) AGAINST('Watch' IN BOOLEAN MODE)`의 `EXPLAIN`은 `type: fulltext`, `key: ft_name`이었다.

MySQL의 기본 Full-Text 파서는 공백과 문장 부호로 낱말을 나눌 뿐 형태소 분석은 하지 않는다. 그리고 InnoDB는 `innodb_ft_min_token_size`(MySQL 8.4 기본값 3)보다 짧은 낱말을 인덱스에 넣지 않는다. 한국어에서는 이 두 가지가 문제가 된다. 작은 상품 테이블로 확인했다(MySQL 8.4, 기본 파서).

입력:

| id | name |
|---:|---|
| 1 | 무선 블루투스 이어폰 |
| 2 | 블루투스이어폰 케이스 |
| 3 | 유선 이어폰 |
| 4 | 노트북 가방 |
| 5 | 여행용 백팩 |

| 검색 | 찾은 id | 이유 |
|---|---|---|
| `MATCH(name) AGAINST('이어폰' IN BOOLEAN MODE)` | 1, 3 | 2번은 `블루투스이어폰`이 한 낱말이라 `이어폰`과 다르다 |
| `MATCH(name) AGAINST('가방' IN BOOLEAN MODE)` | (결과 없음, 0행) | `가방`은 2글자라 인덱스에 들어가지 않았다 |
| `name LIKE '%이어폰%'` | 1, 2, 3 | 풀 스캔으로 글자를 직접 비교 |

조사가 붙고 띄어쓰기가 들쭉날쭉하며 두 글자 낱말이 많은 한국어에는 기본 파서가 맞지 않는다. 그래서 MySQL은 ngram 파서를 기본으로 내장하고 있다. ngram 파서는 공백을 지우고 글을 n글자씩 잘라 인덱스에 넣는다(`ngram_token_size`, 기본값 2). `블루투스이어폰`은 `블루`, `루투`, `투스`, `스이`, `이어`, `어폰`으로 잘린다.

아래처럼 쓰는 예가 많지만, 첫 줄만 맞다.

```sql
-- MySQL n-gram parser (한국어 지원)
ALTER TABLE products ADD FULLTEXT INDEX ft_name (name) WITH PARSER ngram;
SET GLOBAL innodb_ft_min_token_size = 2;
SET GLOBAL ngram_token_size = 2;
```

MySQL 8.4에서 둘째 줄을 실행하면 다음 오류가 난다.

```text
ERROR 1238 (HY000): Variable 'innodb_ft_min_token_size' is a read only variable
```

두 변수는 실행 중에 바꿀 수 없고 서버 시작 옵션이나 설정 파일로만 정한다. 게다가 MySQL 매뉴얼에 따르면 `innodb_ft_min_token_size`는 ngram 파서를 쓰는 인덱스에는 적용되지 않는다. `ngram_token_size`는 기본값이 이미 2라서 한국어에는 보통 바꿀 필요가 없다. 꼭 바꿔야 하면 설정 파일에 적고 재시작한 뒤 FULLTEXT 인덱스를 다시 만든다.

```ini
# my.cnf
[mysqld]
ngram_token_size = 2
```

ngram 파서로 만든 인덱스에서 같은 검색을 하면 결과가 달라진다.

| 검색 (`WITH PARSER ngram` 인덱스) | 찾은 id |
|---|---|
| `MATCH(name) AGAINST('이어폰' IN BOOLEAN MODE)` | 1, 2, 3 |
| `MATCH(name) AGAINST('가방' IN BOOLEAN MODE)` | 4 |

BOOLEAN MODE에서 ngram 검색어는 조각들이 순서대로 붙어 있는 구절 검색으로 바뀐다(`이어폰` → `"이어 어폰"`). 그래서 `LIKE '%이어폰%'`과 같은 결과가 나왔다. 형태소 분석, 오타 교정, 검색 순위가 중요하다면 데이터베이스 대신 Elasticsearch(한국어용 nori 분석기 등) 같은 검색 엔진을 따로 두는 것이 일반적이다.

### 복합 인덱스와 LIKE 전략

[데이터베이스 36장 여러 컬럼 인덱스와 커버링 인덱스](/study/database/36-composite-covering)에서 복합 인덱스 기초를 다룬다. 복합 인덱스는 컬럼 여러 개를 묶어 앞 컬럼부터 차례로 정렬한 인덱스다. `(category, name)` 인덱스는 category로 먼저 정렬하고, category가 같은 행끼리는 name으로 정렬한다.

LIKE를 복합 인덱스와 함께 사용할 때는 LIKE 컬럼을 인덱스 마지막에 배치한다.

```sql
-- (category, name) 복합 인덱스
-- category = 'ELECTRONICS' 조건으로 먼저 범위를 좁힌 후 name LIKE 'Apple%' 탐색
SELECT * FROM products
WHERE category = 'ELECTRONICS' AND name LIKE 'Apple%';
```

앞이 정해진 LIKE는 범위 조건이다. 복합 인덱스에서 범위 조건을 만난 컬럼 다음부터는 위치를 찾는 데 쓰이지 못하고, 읽은 항목을 걸러 내는 데만 쓰인다. 그래서 같다(`=`) 조건 컬럼을 앞에, 범위 조건 컬럼을 뒤에 둔다. MySQL 8.4에서 인덱스 컬럼 순서만 바꿔 읽은 인덱스 항목 수(`Handler_read_next`)를 비교했다.

| 인덱스 | 찾는 방법 | 읽은 인덱스 항목 | 결과 행 |
|---|---|---:|---:|
| `(category, name)` | ELECTRONICS 안에서 Apple로 시작하는 구간만 읽는다 | 1,429 | 1,429 |
| `(name, category)` | Apple로 시작하는 구간을 모두 읽으며 category를 하나씩 확인한다 | 5,000 | 1,429 |

`(category, name)` 인덱스의 `EXPLAIN`에서 `key_len`은 524였다. category(`VARCHAR(30)`, utf8mb4라 최대 30 × 4 + 2 = 122바이트)와 name(`VARCHAR(100)`, 100 × 4 + 2 = 402바이트)을 모두 위치 찾기에 썼다는 뜻이다.

## 7. 옵티마이저가 일부러 풀 스캔을 고를 때: 선택도

지금까지는 인덱스를 "못 쓰는" 경우였다. 이 절에서는 인덱스를 쓸 수 있는데도 옵티마이저가 "안 쓰기로" 고르는 경우를 본다. 이것은 고장이 아니라 대개 옳은 판단이다.

### 왜 인덱스가 더 느릴 수 있나

세컨더리 인덱스(보조 인덱스, 기본 키가 아닌 컬럼에 만든 인덱스)로 행을 읽는 과정은 두 단계다. 인덱스에서 조건에 맞는 항목을 찾고, 항목마다 테이블 본문으로 가서 나머지 컬럼을 읽는다. 본문의 행들은 인덱스 순서와 상관없이 흩어져 있어서, 이 두 번째 단계는 이리저리 건너뛰는 랜덤 읽기다. 반면 풀 테이블 스캔은 테이블을 처음부터 순서대로 한 번 읽는다(순차 읽기). 같은 양이면 순차 읽기가 훨씬 싸다.

책으로 비유하면, 책 내용의 1%만 필요하면 찾아보기에서 쪽 번호를 찾아 그 쪽만 펼치는 것이 빠르다. 90%가 필요하면 찾아보기와 본문을 수천 번 오가느니 처음부터 끝까지 읽는 편이 낫다. 다만 이 비유는 데이터가 모두 메모리에 있을 때는 차이가 줄어든다는 점까지는 담지 못한다. 그래도 아래 실험처럼 메모리 안에서도 행이 많으면 인덱스 쪽이 느렸다.

![조건에 맞는 행의 비율이 커질수록 인덱스 경로의 비용은 가파르게 늘고, 풀 스캔은 거의 일정하다](/images/study-db-optimization/02-selectivity-light.png)
![조건에 맞는 행의 비율이 커질수록 인덱스 경로의 비용은 가파르게 늘고, 풀 스캔은 거의 일정하다](/images/study-db-optimization/02-selectivity-dark.png)

그림은 개념도다. 두 선이 만나는 지점은 데이터 크기, 행 길이, 메모리, DBMS에 따라 달라서 정해진 숫자가 없다. 책이나 글마다 5%, 20% 같은 어림값을 말하는 이유다.

### 선택도

선택도(selectivity)는 조건에 맞는 행이 전체에서 차지하는 비율이다. `status = 'DELETED'`는 1%, `status = 'COMPLETED'`는 90%다. 선택도가 낮을수록(걸리는 행이 적을수록) 인덱스가 유리하다. 옵티마이저는 통계 정보(테이블 행 수, 값의 분포 등)로 선택도를 추정해 인덱스 경로와 풀 스캔의 비용을 계산하고, 더 싼 쪽을 고른다. 이런 옵티마이저를 비용 기반 옵티마이저라고 한다.

::: warning "선택도가 높다"는 말은 반대로도 쓰인다
이 블로그는 [데이터베이스 37장](/study/database/37-index-design)처럼 선택도를 "조건에 맞는 행의 비율"로 쓴다. 그런데 자료에 따라 "서로 다른 값의 수 ÷ 전체 행 수"(1에 가까울수록 좋다)를 선택도라 부르기도 하고, 실무에서는 "선택도가 높다"를 "잘 골라낸다(걸리는 행이 적다)"는 뜻으로 쓰기도 한다. 그래서 높다와 낮다가 정반대로 쓰인다. 헷갈리면 "조건에 맞는 행이 몇 %인가"로 말하는 편이 안전하다. 면접에서도 그렇게 풀어 말하면 오해가 없다.
:::

비슷한 말로 카디널리티(cardinality)가 있다. 인덱스에서 카디널리티는 컬럼의 서로 다른 값의 개수다. `status`처럼 값이 5종뿐이면 카디널리티가 낮고, 값 하나당 걸리는 행이 많아지기 쉽다.

### 실험으로 보기

MySQL 8.4에서 같은 `status` 인덱스로 걸리는 비율만 다르게 했다. `IGNORE INDEX`는 그 인덱스를 쓰지 말라는 힌트로, 풀 스캔과 비교하려고 붙였다.

| 조건 | 걸리는 행 | 옵티마이저의 선택 | 인덱스로 읽기 | 풀 스캔(IGNORE INDEX) |
|---|---:|---|---:|---:|
| `status = 'DELETED'` | 1% (2,000행) | ref (인덱스) | 4.65ms | 41.6ms |
| `status != 'CANCELED'` | 98% | ALL (풀 스캔) | | |
| `shipped_at IS NOT NULL` | 93% | ALL (풀 스캔) | | |
| `status = 'COMPLETED'` | 90% (180,000행) | ref (인덱스) | 94~99ms | 38~66ms |

1%는 인덱스가 9배쯤 빨랐고, 옵티마이저도 인덱스를 골랐다. 98%, 93%는 인덱스가 후보(`possible_keys`)에 있었지만 풀 스캔을 골랐다. PostgreSQL 18도 `status = 'DELETED'`는 `Bitmap Index Scan`, `status = 'COMPLETED'`는 `Seq Scan`을 골랐다.

### 옵티마이저도 틀린다 (심화)

::: info 처음 읽는다면
이 절은 옵티마이저의 추정이 빗나가는 경우를 다룬다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

위 표의 마지막 줄이 이상하다. 90%가 걸리는 `status = 'COMPLETED'`에서 MySQL은 인덱스를 골랐고, 실제로는 풀 스캔보다 1.4~2.6배 느렸다. `EXPLAIN`을 보면 `rows`가 99,792다. 실제 180,000행을 테이블의 절반쯤으로 낮게 추정했다. InnoDB는 한 구간에 테이블의 절반이 넘게 들어 있다고는 추정하지 않는다. 그런데 이것만 바로잡아도 계획이 바뀐다는 보장은 없다. 값 하나를 찾는 길에서 MySQL은 테이블에 다녀오는 비용을 일정한 한도까지만 치므로, 행 수를 맞게 추정해도 인덱스 쪽이 싸게 나올 수 있다([데이터베이스 40장](/study/database/40-optimizer)에서 셈으로 확인한다). 같은 데이터에서 PostgreSQL은 180,107행으로 거의 정확히 추정하고 `Seq Scan`을 골랐다. 옵티마이저는 추정한 행 수를 비용으로 바꿔 고르므로, 추정이나 비용 계산이 실제와 어긋나면 계획도 어긋난다.

또 하나, 4절에서 본 MySQL의 `status != 'COMPLETED'`(10%)는 데이터를 넣은 직후에는 `ALL`이었다가, 인덱스 페이지가 버퍼 풀(MySQL이 디스크 페이지를 올려 두는 메모리 영역)에 올라온 뒤에는 `range`로 바뀌었다. MySQL 매뉴얼은 메모리에서 읽는 비용(`memory_block_read_cost`, 기본값 0.25)과 디스크에서 읽는 비용(`io_block_read_cost`, 기본값 1)을 다르게 보기 때문에, 데이터가 버퍼 풀에 올라오기 전과 후에 같은 쿼리의 계획이 달라질 수 있다고 설명한다. 경계 근처의 쿼리일수록 이런 흔들림이 생긴다.

옵티마이저가 틀린 계획을 고를 때 해 볼 순서는 다음과 같다.

1. 통계를 새로 모은다. MySQL은 `ANALYZE TABLE`, PostgreSQL은 `ANALYZE`다. 통계가 낡았을 때 듣는 방법이고, 위의 예처럼 비용 계산이 원인이면 나아지지 않는다.
2. 인덱스가 없는 컬럼의 분포를 알려 주는 히스토그램을 검토한다(MySQL 8.0의 `ANALYZE TABLE ... UPDATE HISTOGRAM ON 컬럼`). PostgreSQL은 `ANALYZE`가 컬럼 분포 통계를 기본으로 모은다.
3. 쿼리에 필요한 컬럼을 모두 담은 커버링 인덱스를 검토한다. 커버링 인덱스면 테이블 본문을 오가지 않으므로 걸리는 행이 많아도 인덱스가 유리할 수 있다([데이터베이스 36장](/study/database/36-composite-covering), [4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring)).
4. 마지막으로 힌트(`FORCE INDEX`, `IGNORE INDEX`)를 쓴다. 데이터 분포가 바뀌면 힌트가 오히려 해가 되니 이유를 주석으로 남긴다.

## 8. 한눈에 보기

이 장에서 확인한 패턴을 한 표로 모은다. 계획은 이 장의 실험 데이터 기준이다.

| 패턴 | 예 | MySQL 8.4 | PostgreSQL 18 | 고치는 법 |
|---|---|---|---|---|
| 컬럼에 함수, 연산 | `YEAR(created_at) = 2024` | ALL (후보에도 없음) | Seq Scan | 범위 조건으로 변환, 함수 인덱스 |
| 문자열 컬럼 = 숫자 | `phone = 01012345678` | ALL (경고 1739) | 오류(연산자 없음) | 바인딩 타입 일치 |
| 숫자 컬럼 = 문자열 상수 | `id = '1001'` | const (인덱스 사용) | Index Scan | 문제없음(그래도 타입을 맞춘다) |
| 앞이 와일드카드인 LIKE | `name LIKE '%Watch%'` | ALL | Seq Scan | pg_trgm GIN, FULLTEXT(한국어는 ngram) |
| 앞이 정해진 LIKE | `name LIKE 'Apple%'` | range | C 콜레이션이 아니면 `varchar_pattern_ops` 필요 | 복합 인덱스에서는 마지막 컬럼으로 |
| NOT IN에 NULL | `NOT IN (서브쿼리)` | 0행 (결과 오류) | 0행 (결과 오류) | NOT EXISTS, IS NOT NULL 조건 |
| `!=`, `<>` | `status != 'COMPLETED'` | 적게 걸리면 range | 인덱스 못 씀 | 적게 걸리면 IN 목록으로 |
| IS NULL | `shipped_at IS NULL` | ref | Index Scan | 원래 인덱스를 쓴다 |
| OR, 한쪽 인덱스 없음 | `user_id = 100 OR amount = 5000` | ALL | Seq Scan | 인덱스 추가, UNION |
| 걸리는 행이 많음 | `status != 'CANCELED'`(98%) | ALL (옵티마이저 선택) | Seq Scan | 정상. 필요하면 커버링 인덱스 |

::: tip 핵심 정리
- WHERE 절의 인덱스 컬럼에 함수/연산을 적용하면 인덱스가 무력화된다. 컬럼은 그대로 두고 상수 쪽을 바꾸거나, 식이 똑같은 함수 인덱스를 만든다.
- 묵시적 형 변환은 방향이 중요하다. 문자열 컬럼을 숫자와 비교하면 인덱스를 못 쓰고(MySQL 경고 1739), 숫자 컬럼을 문자열 상수와 비교하면 상수만 바뀌어 인덱스를 쓴다. 바인딩 타입을 컬럼 타입과 맞춘다.
- NOT IN 목록이나 서브쿼리에 NULL이 섞이면 항상 0행이다. NOT EXISTS 또는 LEFT JOIN ... WHERE IS NULL을 쓴다. `!=`와 IS NULL은 생각보다 인덱스를 잘 쓰지만, 걸리는 행이 많으면 풀 스캔이 된다.
- OR는 양쪽 컬럼 모두 인덱스가 있어야 인덱스를 쓴다. LIKE '%keyword%'는 B-Tree 인덱스를 사용할 수 없다. PostgreSQL은 pg_trgm GIN, MySQL은 Full-Text Search(한국어는 ngram 파서)로 대체한다.
- 걸리는 행이 많으면 옵티마이저는 일부러 풀 스캔을 고른다. 대개 옳지만 통계 추정이 틀리면 틀린 계획도 고르니 EXPLAIN ANALYZE로 확인한다.
:::

## 다음 챕터

- 다음: [3장 N+1 쿼리 문제: 쿼리 1번이 N+1번이 되는 이유](/study/db-optimization/03-n-plus-one)
