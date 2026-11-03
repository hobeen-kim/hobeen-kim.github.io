---
title: "인덱스 설계: 복합 인덱스와 커버링 인덱스"
description: "인덱스의 비용, 복합 인덱스의 최좌선 접두사 규칙과 컬럼 순서, 커버링 인덱스, 안 쓰는 인덱스 정리를 MySQL 8.4 실행 계획으로 직접 확인하며 익힌다."
date: 2026-04-14
tags: [데이터베이스, 인덱스, 복합인덱스, 커버링인덱스]
prev: /study/database/15-join-algorithm
next: /study/database/17-query-tuning
---

# 인덱스 설계: 복합 인덱스와 커버링 인덱스

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 인덱스를 많이 만들면 안 되는 이유는?
인덱스는 읽기를 빠르게 하는 대신 쓰기 성능과 저장 공간을 대가로 치르기 때문이다. 행을 INSERT하면 테이블에만 쓰는 것이 아니라 그 테이블의 인덱스마다 항목을 하나씩 넣어야 한다. 인덱스에 든 컬럼 값을 UPDATE하면 인덱스에서 옛 항목을 지우고 새 자리에 다시 넣어야 하고, DELETE도 모든 인덱스에서 지워야 한다. 인덱스마다 B+Tree가 따로 있으니 디스크와 메모리(버퍼 풀)도 그만큼 더 쓴다. 이 장의 실험(MySQL 8.4, 10만 행)에서 보조 인덱스 5개를 단 테이블은 PK만 있는 테이블보다 INSERT가 약 2.6배 느렸고(388ms → 1,026ms), 보조 인덱스가 차지한 공간이 테이블 본체의 3배를 넘었다. 그래서 자주 실행되는 쿼리에 꼭 필요한 인덱스만 만들고, 쓰지 않는 인덱스는 지운다.

면접 팁: "인덱스는 읽기 이득과 쓰기 비용을 맞바꾸는 거래"라고 정리하고, 주문이나 로그처럼 쓰기가 많은 테이블일수록 신중해야 한다는 예를 붙이면 좋다.
:::

::: details Q2. (기본) 복합 인덱스의 최좌선 접두사 규칙이란?
복합 인덱스 (a, b, c)는 왼쪽 컬럼부터 빈틈없이 이어지는 조건에만 탐색에 쓰인다는 규칙이다. 복합 인덱스는 a로 먼저 정렬하고, a가 같으면 b로, b까지 같으면 c로 정렬해 둔다. 그래서 `a = 1`이나 `a = 1 AND b = 2`처럼 앞에서부터 이어지는 조건은 정렬된 한 구간으로 바로 찾아간다. 반면 `b = 2`만 있으면 b가 2인 항목이 a 값마다 흩어져 있어서 처음부터 훑어야 한다. 전화번호부가 "성, 이름" 순서로 정렬돼 있으면 성으로는 금방 찾지만 이름만으로는 찾기 어려운 것과 같다. 중간 컬럼이 빠지면(`a = 1 AND c = 3`) a까지만 탐색에 쓰고, c는 찾은 구간 안에서 거르는 데만 쓴다. WHERE에 조건을 적는 순서는 상관없다. `b = 2 AND a = 1`이라고 적어도 옵티마이저가 인덱스 순서에 맞춰 처리한다.

면접 팁: MySQL 8.0.13부터는 선두 컬럼 조건이 없어도 Index Skip Scan으로 인덱스를 쓰는 예외가 있다는 것까지 알면 꼬리 질문(Q7)에 대비된다.
:::

::: details Q3. (기본) 복합 인덱스의 컬럼 순서는 어떤 기준으로 정하는가?
기본 원칙은 등호(=) 조건 컬럼을 앞에, 범위 조건(>, <, BETWEEN) 컬럼을 뒤에 두는 것이다. 등호 조건 컬럼끼리는 어떤 순서로 두어도 함께 탐색 범위를 좁히지만, 범위 조건 컬럼 뒤에 놓인 컬럼은 탐색 범위를 좁히지 못하기 때문이다. 그다음은 쿼리 패턴이다. 단독으로도 자주 조회되는 컬럼을 앞에 두면 인덱스 하나로 여러 쿼리를 처리할 수 있다. 예를 들어 (a, b) 인덱스는 `a = ?` 쿼리와 `a = ? AND b = ?` 쿼리를 모두 처리하므로 (a)를 따로 만들 필요가 없다. ORDER BY까지 인덱스로 처리하려면 "등호 컬럼 → 정렬 컬럼" 순서로 이어지게 둔다. 흔히 말하는 "카디널리티(서로 다른 값의 개수)가 높은 컬럼을 앞에"는 앞 컬럼만으로 조회하는 쿼리가 있을 때 그 쿼리가 잘 걸러지게 하려는 조언이다. 등호 조건이 모든 컬럼에 붙는 쿼리라면 순서를 바꿔도 찾는 항목 수는 같다.

면접 팁: "카디널리티 높은 순"만 답하면 범위 조건과 정렬을 묻는 꼬리 질문에서 막힌다. 등호, 범위, 정렬의 관계를 함께 말한다.
:::

::: details Q4. (기본) 커버링 인덱스란 무엇이고, 적용됐는지 어떻게 확인하는가?
커버링 인덱스는 쿼리에 필요한 컬럼이 모두 인덱스 안에 있어서, 테이블 본체를 읽지 않고 인덱스만으로 답하는 경우다. 보조 인덱스로 행을 찾으면 보통 인덱스에서 얻은 PK로 테이블(InnoDB에서는 클러스터드 인덱스)을 한 번 더 찾아가야 한다. 이 왕복은 행마다 일어나고 디스크 여기저기를 읽는 랜덤 I/O라서 비싸다. 예를 들어 `SELECT amount FROM orders WHERE customer_id = 100`에 인덱스를 (customer_id)가 아니라 (customer_id, amount)로 만들면 이 왕복이 사라진다. MySQL은 EXPLAIN의 Extra 칸에 `Using index`로, `EXPLAIN FORMAT=TREE`에는 `Covering index lookup`으로 보여 준다. PostgreSQL에서는 `Index Only Scan`으로 보인다. InnoDB 보조 인덱스에는 PK가 함께 들어 있어서 `SELECT id, customer_id`처럼 PK만 더 읽는 쿼리도 커버링이 된다. 이 장의 실험(2만 행 합계)에서 커버링 인덱스로 바꾸자 29.3ms가 4.9ms로 줄었다.

면접 팁: `Using index condition`은 커버링이 아니라 인덱스 컨디션 푸시다운이라는 다른 기능이다. 이름이 비슷해서 자주 헷갈리는 지점이다.
:::

::: details Q5. (기본) 성별처럼 카디널리티가 낮은 컬럼에 인덱스를 거는 것은 좋은가?
대개 효과가 없거나 오히려 손해다. 인덱스로 행을 찾으면 행마다 테이블을 다시 찾아가야 하는데, 값이 둘뿐인 성별이면 전체의 절반을 그렇게 읽게 된다. 그러면 테이블을 처음부터 순서대로 읽는 풀 테이블 스캔보다 느려지기 쉽다. 이 장의 실험(MySQL 8.4, 10만 행, 데이터가 모두 메모리에 있는 상태)에서 `gender = 'M'`(50%)은 인덱스로 27.3ms, 풀 스캔으로 22.3ms였다. 전체의 90%인 `status = 'DONE'`은 인덱스가 66.4ms, 풀 스캔이 20.9ms로 인덱스가 3배 느렸다. 다만 값이 한쪽으로 치우쳐 있고 드문 값을 찾는 쿼리라면 쓸모가 있다. 3%인 `status = 'CANCELLED'`는 인덱스가 3.1ms, 풀 스캔이 26.4ms였다. 그래서 판단 기준은 컬럼의 카디널리티 하나보다 "그 쿼리가 전체에서 몇 %를 고르는가(선택도)"다. 낮은 카디널리티 컬럼도 복합 인덱스의 한 부분으로는 충분히 쓸 수 있다.
:::

::: details Q6. (심화) 범위 조건이 섞인 쿼리에서 복합 인덱스는 어디까지 쓰이는가?
등호 조건 컬럼들과 첫 번째 범위 조건 컬럼까지만 탐색 범위를 좁히는 데 쓰이고, 그 뒤 컬럼은 탐색 범위를 좁히는 데도, 정렬에도 쓰이지 않는다. 인덱스 (dept_id, salary, hire_date)로 `WHERE dept_id = 5 AND salary > 50000 ORDER BY hire_date`를 실행하면 dept_id가 5인 구간 안의 행이 salary 순서로 나오므로 hire_date는 뒤섞여 있다. 그래서 MySQL EXPLAIN에 `Using filesort`(따로 정렬)가 뜨고, key_len이 8바이트로 dept_id와 salary 두 컬럼만 탐색에 쓰였음을 보여 준다. 정렬을 인덱스에 맡기려면 (dept_id, hire_date, salary)처럼 정렬 컬럼을 범위 조건 컬럼보다 앞에 둔다. 그러면 salary 조건은 탐색 범위를 좁히지 못하고 인덱스 안에서 거르기만 하지만, `LIMIT 10` 같은 목록 조회에서는 10행만 읽고 멈출 수 있다. 이 장의 실험에서는 1,429행을 읽고 정렬하던 쿼리(1.74ms)가 10행만 읽고 끝났다(0.28ms). 어느 쪽이 나은지는 범위 조건이 얼마나 많이 걸러 내는지와 LIMIT 유무에 달렸으므로 EXPLAIN과 실측으로 고른다.
:::

::: details Q7. (심화) 선두 컬럼 조건이 없으면 복합 인덱스를 전혀 못 쓰는가?
대개는 못 쓰지만, MySQL 8.0.13부터는 Index Skip Scan으로 쓰는 예외가 있다. 인덱스 (a, b, c)에 `WHERE b = 2`만 있으면 원래는 인덱스 전체나 테이블 전체를 훑어야 한다. Skip Scan은 a의 값마다 "a = 그 값 AND b = 2" 구간을 따로 찾아 이어 붙이는 방식이라, 선두 컬럼의 서로 다른 값이 적을수록 유리하다. 조건이 까다롭다. 테이블 하나만 읽어야 하고, GROUP BY와 DISTINCT가 없어야 하며, 쿼리가 인덱스에 든 컬럼만 써야 한다. 그래서 `SELECT *`에는 적용되지 않는다. 쓰이면 EXPLAIN의 Extra에 `Using index for skip scan`이 보인다. 이 장의 실험에서는 a의 값이 100가지인데도 Skip Scan이 쓰였고, 3.5ms로 끈 경우(인덱스 전체 스캔, 14.3ms)보다 빨랐다. PostgreSQL도 18부터 B-tree 인덱스의 skip scan을 지원한다. 그래도 자주 쓰는 조건 컬럼을 앞에 두는 것이 기본이고, Skip Scan은 보조 수단이다.
:::

::: details Q8. (심화) 안 쓰는 인덱스는 어떻게 찾고, 어떻게 안전하게 지우는가?
DBMS가 모아 둔 인덱스 사용 통계에서 한 번도 읽히지 않은 인덱스를 찾고, 바로 지우지 말고 먼저 옵티마이저가 못 보게 숨겨서 영향을 확인한 뒤 지운다. MySQL은 `sys.schema_unused_indexes` 뷰가 서버 시작 뒤 한 번도 쓰이지 않은 보조 인덱스를 보여 주고, `sys.schema_redundant_indexes` 뷰가 다른 인덱스에 포함되는 중복 인덱스를 보여 준다. PostgreSQL은 `pg_stat_user_indexes`에서 `idx_scan = 0`인 인덱스를 찾는다. 주의할 점이 셋 있다. 첫째, MySQL의 이 통계는 서버를 재시작하면 0부터 다시 쌓인다. 둘째, 월말 정산처럼 가끔 도는 쿼리와 레플리카(읽기용 복제 서버)에서만 도는 쿼리가 있으니 충분히 긴 기간 동안 모든 서버를 본다. 셋째, UNIQUE 인덱스는 중복을 막는 제약 조건이라 조회에 쓰이지 않아도 지우면 안 된다. MySQL 8.0부터는 `ALTER TABLE ... ALTER INDEX ... INVISIBLE`로 인덱스를 숨겼다가, 문제가 생기면 `VISIBLE`로 바로 되돌릴 수 있다.
:::

::: info 학습 목표
- 인덱스가 읽기를 빠르게 하는 대신 쓰기와 저장 공간에 어떤 비용을 물리는지 설명할 수 있다.
- 복합 인덱스의 최좌선 접두사 규칙을 설명하고, EXPLAIN의 key_len으로 몇 개 컬럼이 쓰였는지 읽을 수 있다.
- 등호 조건, 범위 조건, 정렬을 보고 복합 인덱스의 컬럼 순서를 정할 수 있다.
- 커버링 인덱스를 만들고 EXPLAIN에서 `Using index`로 확인할 수 있다.
- 안 쓰는 인덱스와 중복 인덱스를 찾아 안전하게 정리할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [13장 인덱스의 구조](/study/database/13-index-structure), [14장 실행 계획](/study/database/14-execution-plan)
- 이 장에서 처음 나오는 말
  - 복합 인덱스: 컬럼 두 개 이상을 묶어 만든 인덱스.
  - 최좌선 접두사 규칙: 복합 인덱스는 왼쪽 컬럼부터 이어지는 조건에만 탐색에 쓰인다는 규칙.
  - 커버링 인덱스: 쿼리에 필요한 컬럼이 모두 들어 있어서 테이블을 읽지 않아도 되는 인덱스.
  - 카디널리티: 컬럼에 들어 있는 서로 다른 값의 개수. 성별은 2, 이메일은 행 수만큼이다.
  - 선택도: 조건이 전체 행 가운데 고르는 비율. 비율이 작을수록 인덱스가 잘 걸러 낸다.
  - key_len: EXPLAIN에서 인덱스의 앞쪽 몇 바이트를 탐색에 썼는지 보여 주는 값.
:::

책 뒤의 찾아보기를 떠올려 보자. 찾아보기가 있으면 낱말이 몇 쪽에 있는지 금방 알지만, 원고가 바뀔 때마다 찾아보기도 고쳐야 하고 종이도 더 든다. 또 찾아보기 항목을 무엇으로, 어떤 순서로 만드느냐에 따라 쓸모가 크게 달라진다. 13장에서 인덱스가 B+Tree로 어떻게 생겼는지 봤다면, 이 장은 어떤 인덱스를 어떤 컬럼 순서로 만들지 정하는 법을 다룬다.

::: info 이 장의 실험 환경
이 장의 EXPLAIN 결과와 시간은 MySQL 8.4.13(Docker 컨테이너, InnoDB, 버퍼 풀 128MB 기본값)에서 직접 실행해 얻었다. 실험 테이블은 각각 10만 행이고, 시간은 같은 쿼리를 5번 실행한 중앙값이다(따로 적은 곳 제외). 데이터가 모두 메모리(버퍼 풀)에 올라온 상태에서 잰 값이고, 다른 작업과 같은 컨테이너를 함께 쓰며 쟀으므로 절댓값보다 차이의 방향과 크기를 본다. EXPLAIN의 `rows`는 통계로 어림한 추정치라 실제 행 수와 다를 수 있다.
:::

::: details 실험용 테이블과 데이터 만들기 (MySQL 8.4)
```sql
-- 한글 데이터가 있으므로 utf8mb4로 접속한다 (mysql --default-character-set=utf8mb4)
SET SESSION cte_max_recursion_depth = 1000000;

-- 2절: 복합 인덱스 (a, b, c) 실험용. a, b, c는 각각 1~100 무작위
CREATE TABLE t_abc (
  id INT PRIMARY KEY AUTO_INCREMENT,
  a  INT NOT NULL,
  b  INT NOT NULL,
  c  INT NOT NULL,
  d  VARCHAR(20) NOT NULL,
  INDEX idx_abc (a, b, c)
);
INSERT INTO t_abc (a, b, c, d)
WITH RECURSIVE seq AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 100000)
SELECT FLOOR(RAND(1)*100)+1, FLOOR(RAND(2)*100)+1, FLOOR(RAND(3)*100)+1, CONCAT('row-', n) FROM seq;

-- 2·4·5절: 성 10가지, 이름 20가지, 부서 50개, 급여 30,000~99,999, 입사일 2010~2024
CREATE TABLE employees (
  emp_id     INT PRIMARY KEY AUTO_INCREMENT,
  last_name  VARCHAR(20) NOT NULL,
  first_name VARCHAR(20) NOT NULL,
  gender     CHAR(1)     NOT NULL,
  dept_id    INT         NOT NULL,
  salary     INT         NOT NULL,
  hire_date  DATE        NOT NULL,
  email      VARCHAR(50) NOT NULL
);
INSERT INTO employees (last_name, first_name, gender, dept_id, salary, hire_date, email)
WITH RECURSIVE seq AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 100000)
SELECT ELT(FLOOR(RAND(11)*10)+1, '김','이','박','최','정','강','조','윤','장','임'),
       ELT(FLOOR(RAND(12)*20)+1, '민준','서연','도윤','하은','시우','지우','서준','하윤','예준','지민',
                                 '주원','수아','지호','지유','준서','서윤','건우','채원','현우','민서'),
       ELT(FLOOR(RAND(13)*2)+1, 'M', 'F'),
       FLOOR(RAND(14)*50)+1,
       30000 + FLOOR(RAND(15)*70000),
       DATE '2010-01-01' + INTERVAL FLOOR(RAND(16)*5479) DAY,
       CONCAT('user', n, '@example.com')
FROM seq;

-- 3·4절: 고객 1만 명이 주문을 정확히 10건씩. status는 DONE 90%, SHIPPING 7%, CANCELLED 3%
CREATE TABLE orders (
  id          INT PRIMARY KEY AUTO_INCREMENT,
  customer_id INT         NOT NULL,
  status      VARCHAR(20) NOT NULL,
  amount      INT         NOT NULL,
  created_at  DATETIME    NOT NULL
);
INSERT INTO orders (customer_id, status, amount, created_at)
WITH RECURSIVE seq AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 100000)
SELECT (n - 1) % 10000 + 1,
       CASE WHEN RAND(21) < 0.90 THEN 'DONE' WHEN RAND(22) < 0.70 THEN 'SHIPPING' ELSE 'CANCELLED' END,
       1000 + FLOOR(RAND(23) * 99000),
       TIMESTAMP '2024-01-01 00:00:00' + INTERVAL FLOOR(RAND(24) * 63072000) SECOND
FROM seq;

ANALYZE TABLE t_abc, employees, orders;
```
`RAND(1)`처럼 씨앗 값을 주면 실행할 때마다 같은 값이 나오므로, 같은 MySQL 버전이라면 이 장과 같은 데이터가 만들어진다.
:::

## 1. 인덱스 기본 원리

인덱스를 설계하려면 먼저 인덱스가 무엇을 빠르게 하고, 그 대가로 무엇을 치르는지 알아야 한다. 이 절은 13장의 내용을 짧게 되짚고, 비용 쪽을 실제 숫자로 확인한다.

### 왜 인덱스가 빠른가

인덱스가 없는 테이블에서 특정 행을 찾으려면 처음부터 끝까지 모든 행을 확인해야 한다. 이것을 풀 테이블 스캔(Full Table Scan)이라고 하고, 일의 양이 행 수 N에 비례해 늘어난다는 뜻으로 O(N)이라고 적는다. B+Tree 인덱스를 사용하면 트리 높이만큼만 노드를 이동하여 원하는 위치를 찾는다.

```
테이블 행 수(N)    트리 높이(≈ log_m N, m = 차수)
1,000             ~3
100,000           ~4
10,000,000        ~5
1,000,000,000     ~6
```

여기서 차수(m)는 노드 하나가 가리킬 수 있는 자식 노드의 수다. 행이 1,000배 늘어도 높이는 한두 칸만 늘어난다는 것이 이 표의 요점이다.

페이지 하나에 수백 개의 키를 저장하는 B+Tree는 실제로 수백만 건 테이블도 3~5번의 페이지 읽기로 탐색을 완료한다. 이것이 인덱스의 핵심 이점이다.

위 표는 차수를 작게 잡은 어림값이라 실제 InnoDB보다 높게 나온다. InnoDB는 16KB 페이지 하나에 INT 키를 천 개 안팎 담기 때문에 트리가 더 낮다. 이 장의 MySQL 8.4에서 인덱스의 루트 페이지를 직접 읽어 높이를 재 보니 다음과 같았다.

| 테이블 행 수 | 인덱스 | 실제 높이 |
|---|---|---|
| 1,000 | INT 컬럼 하나의 보조 인덱스 | 1 (루트 페이지 하나에 1,000개가 다 들어간다) |
| 1,000 | PK(클러스터드 인덱스, 행 전체를 담는다) | 2 |
| 100,000 | PK, 보조 인덱스 (a, b, c) | 2 |
| 1,000,000 | PK, INT 컬럼 하나의 보조 인덱스 | 3 |

높이가 3이면 루트에서 리프까지 페이지 3개만 읽으면 된다. 게다가 루트처럼 위쪽 페이지는 자주 쓰이므로 대개 버퍼 풀([12장](/study/database/12-storage-structure))에 이미 올라와 있다.

::: tip 높이를 잰 방법 (참고)
`information_schema.INNODB_INDEXES`의 `PAGE_NO` 칸이 인덱스 루트 페이지의 번호다. 테이블 파일(.ibd)에서 그 페이지 머리에 적힌 PAGE_LEVEL 값을 읽어 1을 더하면 트리 높이다(리프의 레벨이 0이다).
:::

### 인덱스의 비용

인덱스는 공짜가 아니다. 다음과 같은 비용이 따른다.

| 작업 | 인덱스 없음 | 인덱스 있음 |
|------|-----------|-----------|
| INSERT | 테이블에만 쓰기 | 테이블 + 모든 인덱스 갱신 |
| UPDATE(인덱스 컬럼) | 테이블만 수정 | 인덱스 삭제 후 재삽입 |
| DELETE | 테이블에서만 삭제 | 테이블 + 인덱스에서 모두 삭제 |
| 저장 공간 | 테이블만 | 테이블 + 인덱스 파일 |

UPDATE 줄이 "삭제 후 재삽입"인 이유는 인덱스가 값 순서로 정렬돼 있기 때문이다. 급여 50,000이 70,000으로 바뀌면 그 항목은 인덱스 안에서 50,000 근처에서 70,000 근처로 자리를 옮겨야 한다.

인덱스가 많을수록 쓰기 성능은 저하된다. 읽기 빈도가 높고 쓰기 빈도가 낮은 컬럼에 인덱스를 만드는 것이 합리적이다.

직접 재 보면 차이가 분명하다. 같은 10만 행을 PK만 있는 테이블(emp_idx0)과 보조 인덱스 5개를 단 테이블(emp_idx5)에 넣고 고쳐 봤다(3번 잰 중앙값).

| 작업 (10만 행) | PK만 | PK + 보조 인덱스 5개 |
|---|---|---|
| `INSERT INTO ... SELECT` | 388ms | 1,026ms |
| `UPDATE ... SET salary = salary + 1` | 221ms | 769ms |

UPDATE한 salary 컬럼은 보조 인덱스 5개 중 2개에 들어 있다. 그래서 행마다 그 두 인덱스에서 항목을 빼서 새 자리에 다시 넣는다.

저장 공간도 확인할 수 있다. MySQL은 인덱스마다 차지한 페이지 수를 `mysql.innodb_index_stats`에 기록한다.

```sql
SELECT index_name,
       stat_value AS pages,
       ROUND(stat_value * @@innodb_page_size / 1024 / 1024, 1) AS mb
FROM mysql.innodb_index_stats
WHERE database_name = 'd08' AND table_name = 'emp_idx5' AND stat_name = 'size';
```

| index_name | pages | mb |
|---|---|---|
| PRIMARY (테이블 본체) | 481 | 7.5 |
| idx_dept_salary_hire (dept_id, salary, hire_date) | 461 | 7.2 |
| idx_email (email) | 417 | 6.5 |
| idx_dept_hire_salary (dept_id, hire_date, salary) | 404 | 6.3 |
| idx_name (last_name, first_name) | 289 | 4.5 |
| idx_gender (gender) | 97 | 1.5 |

보조 인덱스 5개를 합하면 약 26MB로, 테이블 본체(7.5MB)의 3배가 넘는다. 이 값은 인덱스에 할당된 페이지 수 기준이라 빈 공간까지 포함한다. 그래도 인덱스가 늘면 디스크뿐 아니라 버퍼 풀 메모리도 나눠 써야 한다는 점은 같다.

### 무조건 만드는 게 정답이 아닌 이유

쓰기 쿼리 하나가 내부에서 몇 군데를 고치는지 그림으로 보면 이렇다.

![쓰기 쿼리 하나가 테이블과 모든 인덱스를 갱신하는 흐름](/images/study-database/16-write-cost-light.png)
![쓰기 쿼리 하나가 테이블과 모든 인덱스를 갱신하는 흐름](/images/study-database/16-write-cost-dark.png)

인덱스가 10개인 테이블에 INSERT 하나를 실행하면 내부적으로 최대 11번의 B+Tree 갱신이 발생한다(테이블 본체인 클러스터드 인덱스 1번 + 보조 인덱스 10번). 이커머스처럼 주문이 초당 수천 건씩 들어오는 환경에서 과도한 인덱스는 오히려 심각한 성능 문제를 유발한다.

## 2. 복합 인덱스(Composite Index)

실제 쿼리는 조건이 하나가 아닌 경우가 많다. "김씨 중에서 이름이 민준인 사람", "5번 부서에서 급여가 5만 이상인 사람"처럼 컬럼 여러 개를 함께 거른다. 이 절은 컬럼 여러 개를 묶은 인덱스가 어떻게 정렬되고, 그 정렬 때문에 어떤 조건에 쓰이고 어떤 조건에 못 쓰이는지 본다.

### 복합 인덱스란

두 개 이상의 컬럼을 조합하여 만드는 인덱스다.

```sql
-- (last_name, first_name) 복합 인덱스
CREATE INDEX idx_name ON employees (last_name, first_name);
```

B+Tree는 첫 번째 키로 정렬한 뒤, 같은 첫 번째 키 안에서 두 번째 키로 정렬하는 방식으로 저장된다.

종이 전화번호부를 떠올리면 쉽다. 전화번호부는 성으로 먼저 정렬하고, 성이 같으면 이름으로 정렬한다. 그래서 "김"씨를 찾으면 김씨가 한곳에 모여 있고, 그 안에서 "김 민준"도 바로 찾는다. 하지만 성을 모른 채 이름이 "민준"인 사람을 찾으면, 민준이 강씨 칸에도 김씨 칸에도 박씨 칸에도 흩어져 있어서 처음부터 끝까지 넘겨 봐야 한다.

![복합 인덱스 (last_name, first_name)의 정렬과 세 조건이 찾는 위치](/images/study-database/16-phonebook-light.png)
![복합 인덱스 (last_name, first_name)의 정렬과 세 조건이 찾는 위치](/images/study-database/16-phonebook-dark.png)

실험용 employees 테이블(10만 행)은 다음과 같이 생겼다(앞 5행).

| emp_id | last_name | first_name | gender | dept_id | salary | hire_date | email |
|---|---|---|---|---|---|---|---|
| 1 | 임 | 하은 | M | 33 | 93557 | 2012-05-16 | user1@example.com |
| 2 | 최 | 지호 | F | 7 | 56730 | 2019-06-29 | user2@example.com |
| 3 | 이 | 지유 | M | 35 | 42980 | 2020-04-30 | user3@example.com |
| 4 | 윤 | 지민 | M | 1 | 84711 | 2018-03-05 | user4@example.com |
| 5 | 이 | 예준 | F | 3 | 54616 | 2019-11-21 | user5@example.com |

성은 10가지가 약 10%씩, 이름은 20가지가 약 5%씩 들어 있다. 김씨는 10,084명, 김민준은 490명, 성과 상관없이 민준은 4,930명이다. 위 인덱스를 만들고 세 조건의 실행 계획을 보면 전화번호부 비유가 그대로 나온다.

| WHERE 조건 | type | key | key_len | rows(추정) | Extra |
|---|---|---|---|---|---|
| `last_name = '김' AND first_name = '민준'` | ref | idx_name | 164 | 490 | NULL |
| `last_name = '김'` | ref | idx_name | 82 | 18496 | NULL |
| `first_name = '민준'` | ALL | NULL | NULL | 99806 | Using where |
| `last_name = '김' ORDER BY first_name LIMIT 10` | ref | idx_name | 82 | 18496 | NULL |

- 첫 줄: 성과 이름을 모두 써서(key_len 164) 김민준 구간으로 바로 간다.
- 둘째 줄: 성만 써서(key_len 82) 김씨 구간을 읽는다. rows는 18,496으로 실제(10,084)와 다르다. 통계로 어림한 값이기 때문이다.
- 셋째 줄: 이름만으로는 인덱스를 쓰지 못해 type이 `ALL`(풀 테이블 스캔)이다.
- 넷째 줄: 김씨 구간 안은 이미 이름 순서라서 ORDER BY first_name을 위해 따로 정렬하지 않는다. Extra에 `Using filesort`가 없는 것이 그 증거다.

### 최좌선 접두사(Leftmost Prefix) 규칙

전화번호부에서 본 성질을 일반 규칙으로 적으면 이렇다. 복합 인덱스 `(a, b, c)`는 다음 조건에서 인덱스를 사용할 수 있다. 오른쪽 세 칸은 10만 행 t_abc 테이블(a, b, c가 각각 1~100 무작위인 INT NOT NULL 컬럼)에서 `SELECT *`로 실제 EXPLAIN을 돌린 결과다.

| WHERE 조건 | 인덱스 사용 여부 | 실제 type | key_len | Extra |
|-----------|----------------|---|---|---|
| `WHERE a = 1` | 사용(a만 사용) | ref | 4 | NULL |
| `WHERE a = 1 AND b = 2` | 사용(a, b 사용) | ref | 8 | NULL |
| `WHERE a = 1 AND b = 2 AND c = 3` | 사용(a, b, c 모두 사용) | ref | 12 | NULL |
| `WHERE b = 2` | 미사용(a가 없으므로) | ALL | NULL | Using where |
| `WHERE b = 2 AND c = 3` | 미사용(a가 없으므로) | ALL | NULL | Using where |
| `WHERE a = 1 AND c = 3` | 부분 사용(a만 사용, c는 인덱스 범위 내 필터링) | ref | 4 | Using index condition |
| `WHERE a = 1 AND b > 2 AND c = 3` | 부분 사용(a, b까지만, c는 미사용) | range | 8 | Using index condition |

범위 조건(>, <, BETWEEN, `LIKE 'abc%'`) 뒤의 컬럼은 탐색 범위를 좁히는 데 쓰이지 못한다. 마지막 줄에서 key_len이 8(a, b 두 컬럼)에서 멈춘 것이 그 뜻이다. b가 2보다 큰 항목은 b 순서로 늘어서 있고, 그 안에서 c = 3인 항목은 여기저기 흩어져 있기 때문이다.

다만 "c는 미사용"이 c를 전혀 안 본다는 뜻은 아니다. MySQL은 인덱스 컨디션 푸시다운(Index Condition Pushdown, ICP)이라는 기능으로, 찾은 구간 안에서 c = 3이 아닌 항목을 인덱스 단계에서 먼저 걸러 낸다. 그러면 테이블을 다시 찾아가는 횟수가 줄어든다. Extra의 `Using index condition`이 이 기능이 쓰였다는 표시다. 여섯째 줄의 "인덱스 범위 내 필터링"도 같은 기능이다.

두 가지를 더 알아 둔다.

- WHERE에 적는 순서는 상관없다. `WHERE b = 2 AND a = 1`도 type ref, key_len 8로 둘째 줄과 같다. 옵티마이저가 인덱스 컬럼 순서에 맞춰 조건을 짝짓는다.
- IN은 등호 여러 개로 처리된다. `WHERE a IN (1, 2) AND b = 2`는 type이 range로 나오지만 key_len이 8이다. "a = 1 AND b = 2"와 "a = 2 AND b = 2" 두 구간을 찾기 때문에 뒤 컬럼 b까지 탐색에 쓰인다.

### EXPLAIN의 key_len으로 확인하기

위 표에서 key_len은 인덱스의 앞에서부터 몇 바이트를 탐색에 썼는지 보여 준다. 컬럼 크기를 알면 몇 번째 컬럼까지 썼는지 거꾸로 계산할 수 있다.

| 컬럼 타입 | key_len에 더해지는 바이트 |
|---|---|
| INT NOT NULL | 4 |
| INT (NULL 허용) | 5 (NULL인지 표시하는 1바이트가 붙는다) |
| VARCHAR(20), utf8mb4, NOT NULL | 82 (20글자 × 최대 4바이트 + 길이 정보 2바이트) |

t_abc의 a, b, c는 INT NOT NULL이므로 key_len 4는 a까지, 8은 b까지, 12는 c까지 썼다는 뜻이다. employees의 last_name, first_name은 VARCHAR(20)이라 82는 성까지, 164는 이름까지다. NULL을 허용하는 INT 컬럼 두 개로 만든 인덱스를 두 컬럼 모두 쓰면 key_len은 10(5 + 5)이 된다.

### (a, b) vs (b, a) 차이

`WHERE a = 1 AND b = 2` 쿼리에서 두 인덱스 모두 사용 가능하다. 그러나 `WHERE a = 1`만 있는 쿼리는 `(a, b)` 인덱스만 사용할 수 있고, `WHERE b = 2`만 있는 쿼리는 `(b, a)` 인덱스만 사용할 수 있다.

![인덱스 (a, b)와 (b, a)에서 WHERE a = 1, WHERE b = 2가 찾는 위치](/images/study-database/16-ab-vs-ba-light.png)
![인덱스 (a, b)와 (b, a)에서 WHERE a = 1, WHERE b = 2가 찾는 위치](/images/study-database/16-ab-vs-ba-dark.png)

그림에서 (a, b) 인덱스는 a 순서로 정렬돼 있으므로 a = 1인 항목이 한 구간에 모여 있다. 같은 인덱스에서 b = 2인 항목은 a 값마다 하나씩 흩어져 있다. (b, a) 인덱스는 반대다.

실무 원칙: <strong>더 자주 단독으로 사용되는 컬럼을 앞에</strong> 배치한다. 두 컬럼이 모두 단독으로 자주 쓰인다면 (a, b)에 (b)를 하나 더 두는 방법이 있다. (b, a)를 하나 더 만드는 것보다 (b)가 작아서 저장 공간과 쓰기 비용이 적다.

### Index Skip Scan: 선두 컬럼이 없어도 쓰는 예외 (심화)

::: info 처음 읽는다면
이 절은 MySQL 8.0.13부터 생긴 예외 동작이다. 처음에는 건너뛰고 3절로 가도 된다. "선두 컬럼 조건이 없으면 복합 인덱스를 못 쓴다"는 기본 규칙만 알아도 설계에는 충분하다.
:::

MySQL 8.0.13부터 옵티마이저는 선두 컬럼 조건이 없어도 복합 인덱스를 쓰는 방법을 하나 더 안다. Skip Scan은 선두 컬럼 a의 값마다 "a = 1 AND b = 2", "a = 2 AND b = 2", ... 구간을 하나씩 찾아 이어 붙인다. 성을 모르고 이름이 민준인 사람을 찾을 때, 전화번호부를 처음부터 넘기는 대신 성마다 민준 칸만 펴 보는 것과 같다. 성의 종류가 적을수록 펴 볼 곳이 적어 유리하다.

t_abc에서 인덱스에 든 컬럼만 조회하면 Skip Scan이 쓰인다.

```sql
EXPLAIN SELECT a, b, c FROM t_abc WHERE b = 2;
```

| 경우 | type | key_len | rows(추정) | Extra | 실제 시간 |
|---|---|---|---|---|---|
| Skip Scan 사용(기본값) | range | 8 | 9595 | Using where; Using index for skip scan | 3.5ms |
| Skip Scan 끔 | index | 12 | 95957 | Using where; Using index | 14.3ms |
| `SELECT *`로 바꿈 | ALL | NULL | 95957 | Using where | |

`EXPLAIN FORMAT=TREE`로 보면 `Covering index skip scan on t_abc using idx_abc over b = 2`라고 나온다. Skip Scan을 끄면 인덱스 10만 항목을 처음부터 끝까지 읽는 인덱스 풀 스캔(type index)이 된다. 실제 시간은 EXPLAIN ANALYZE로 한 번씩 잰 값이다.

MySQL 공식 문서가 밝힌 Skip Scan의 조건을 쉽게 옮기면 다음과 같다.

- 쿼리가 테이블 하나만 읽는다.
- GROUP BY나 DISTINCT가 없다.
- 쿼리가 인덱스에 든 컬럼만 쓴다. 그래서 위 표처럼 `SELECT *`이면 쓰이지 않는다.
- 건너뛰는 선두 컬럼 뒤의 컬럼(여기서는 b)에 범위 조건이 있어야 한다. 등호도 한 점짜리 범위로 친다.

옵티마이저 스위치 `skip_scan`(기본값 on)으로 켜고 끄며, 쿼리 하나만 끄려면 `/*+ NO_SKIP_SCAN(t_abc idx_abc) */` 같은 힌트를 쓴다. PostgreSQL도 18부터 B-tree 인덱스에서 비슷한 skip scan을 한다. PostgreSQL 18에서 선두 컬럼 a의 값이 10가지인 (a, b) 인덱스(10만 행)로 `WHERE b = 5`를 조회하면, EXPLAIN ANALYZE에 `Index Only Scan`과 함께 `Index Searches: 11`이 나온다. 인덱스를 11번 나눠 찾았다는 뜻이다(a의 값 10가지 + 1).

## 3. 커버링 인덱스

보조 인덱스로 행을 찾은 뒤에도 일이 하나 더 남는다. 인덱스에 없는 컬럼을 읽으려면 테이블을 다시 찾아가야 한다. 이 절은 그 왕복을 없애는 방법을 본다.

### 커버링 인덱스란

커버링 인덱스(Covering Index)는 쿼리에서 필요한 모든 컬럼이 인덱스 안에 포함되어, 테이블 데이터에 접근하지 않고 인덱스만으로 쿼리를 완성할 수 있는 인덱스다. "덮는다(cover)"는 이름처럼, 쿼리가 필요로 하는 컬럼을 인덱스가 다 덮고 있다는 뜻이다.

13장에서 봤듯이 InnoDB의 보조 인덱스 리프에는 인덱스 컬럼 값과 그 행의 PK만 있다. 그래서 다른 컬럼이 필요하면 그 PK로 클러스터드 인덱스(테이블 본체)를 한 번 더 찾아간다. 찾은 행이 10개면 10번, 2만 개면 2만 번 왕복하고, 이 왕복은 디스크 여기저기를 읽는 랜덤 I/O다.

![일반 보조 인덱스 조회와 커버링 인덱스 조회 비교](/images/study-database/16-covering-light.png)
![일반 보조 인덱스 조회와 커버링 인덱스 조회 비교](/images/study-database/16-covering-dark.png)

### 일반 인덱스 vs 커버링 인덱스

```sql
-- 테이블: orders(id PK, customer_id, status, amount, created_at)
-- 인덱스: idx_customer_id ON (customer_id)

-- 일반 인덱스 조회: customer_id로 인덱스 탐색 후 테이블 접근하여 amount를 읽어야 함
SELECT amount FROM orders WHERE customer_id = 100;

-- 커버링 인덱스 조회: 인덱스에 customer_id와 amount가 모두 있으면 테이블 접근 불필요
-- idx_covering: (customer_id, amount)
SELECT amount FROM orders WHERE customer_id = 100;
```

실험용 orders(10만 행)에서 고객 100번의 주문은 10건이다. 그중 5건은 다음과 같다.

| id | customer_id | status | amount | created_at |
|---|---|---|---|---|
| 100 | 100 | DONE | 62073 | 2024-03-04 23:37:25 |
| 10100 | 100 | DONE | 17895 | 2024-01-07 08:52:27 |
| 20100 | 100 | DONE | 82065 | 2025-06-06 08:40:36 |
| 30100 | 100 | DONE | 18122 | 2025-01-06 20:45:42 |
| 60100 | 100 | SHIPPING | 17317 | 2025-07-23 10:22:44 |

커버링 인덱스를 적용하면:

1. 인덱스 트리를 탐색하여 `customer_id = 100`인 리프 노드 위치를 찾는다.
2. 리프 노드에 `amount` 값이 이미 있으므로 테이블을 읽지 않고 바로 반환한다.
3. 랜덤 I/O(테이블 접근)가 없으므로 성능이 크게 향상된다.

### EXPLAIN에서 확인

```sql
EXPLAIN SELECT amount FROM orders WHERE customer_id = 100;
```

커버링 인덱스가 적용되면 결과에서 다음 칸들을 본다(EXPLAIN 결과 중 일부 칸만 옮겼다).

```
+------+---------------+--------------+------+-------------+
| type | possible_keys | key          | rows | Extra       |
+------+---------------+--------------+------+-------------+
| ref  | idx_covering  | idx_covering |   10 | Using index |
+------+---------------+--------------+------+-------------+
```

`Extra: Using index`가 표시되면 커버링 인덱스가 적용된 것이다. 테이블을 전혀 읽지 않는다.

실제로 인덱스를 바꿔 가며 확인한 전체 결과는 다음과 같다.

| 인덱스 | type | possible_keys | key | key_len | rows | Extra |
|---|---|---|---|---|---|---|
| (customer_id)만 있을 때 | ref | idx_customer_id | idx_customer_id | 4 | 10 | NULL |
| (customer_id, amount)만 보일 때 | ref | idx_covering | idx_covering | 4 | 10 | Using index |

`EXPLAIN FORMAT=TREE`는 차이를 말로 보여 준다. 앞의 경우는 `Index lookup on orders using idx_customer_id (customer_id=100)`, 뒤의 경우는 `Covering index lookup on orders using idx_covering (customer_id=100)`이다.

두 인덱스가 모두 있으면 옵티마이저는 커버링이 되는 idx_covering을 고른다. 이때 idx_customer_id는 idx_covering의 앞부분과 똑같아서 쓸 일이 없는 중복 인덱스가 된다. 이 정리는 6절에서 한다.

### InnoDB 보조 인덱스에는 PK가 들어 있다

InnoDB 보조 인덱스의 리프에는 PK가 함께 저장된다. 그래서 인덱스 컬럼과 PK만 읽는 쿼리는 인덱스를 따로 넓히지 않아도 커버링이 된다.

```sql
EXPLAIN SELECT id, customer_id FROM orders WHERE customer_id = 100;
```

이 쿼리는 (customer_id) 인덱스만 있어도 type ref, key idx_customer_id, Extra `Using index`로 나온다. id가 PK이기 때문이다.

### 얼마나 빨라지나

고객 2,000명(주문 2만 건)의 금액 합계로 차이를 쟀다. 두 인덱스를 각각 강제로 쓰게 하고 5번 잰 중앙값이다.

```sql
SELECT SUM(amount) FROM orders FORCE INDEX (idx_customer_id)
WHERE customer_id BETWEEN 1 AND 2000;   -- 29.3ms: 2만 번 테이블을 다시 찾는다

SELECT SUM(amount) FROM orders FORCE INDEX (idx_covering)
WHERE customer_id BETWEEN 1 AND 2000;   -- 4.9ms: 인덱스만 읽는다
```

데이터가 모두 메모리에 있는 상태에서도 약 6배 차이가 났다. 테이블을 디스크에서 읽어야 하는 상황이라면 랜덤 I/O 비용이 더해져 차이가 더 벌어진다.

### 커버링 인덱스 적용 기준

- SELECT 컬럼이 적고 WHERE 컬럼과 함께 인덱스로 묶을 수 있을 때
- 조회 빈도가 매우 높은 쿼리
- 테이블이 커서 랜덤 I/O 비용이 클 때

반대로 SELECT 컬럼이 많은 쿼리를 억지로 커버링하려고 인덱스에 컬럼을 잔뜩 넣으면, 인덱스가 커지고 1절에서 본 쓰기 비용이 늘어난다. 커버링 인덱스는 자주 실행되고 컬럼이 적은 쿼리에 아껴 쓴다. 페이징과 함께 쓰는 실전 예는 DB 성능 최적화 스터디의 [쿼리 리팩토링](/study/db-optimization/04-query-refactoring) 장에서 다룬다.

::: warning Using index와 Using index condition은 다르다
`Using index`는 커버링 인덱스(테이블을 읽지 않음)다. `Using index condition`은 2절에서 본 인덱스 컨디션 푸시다운으로, 인덱스 단계에서 일부 조건을 먼저 거른 뒤 테이블은 여전히 읽는다. 이름이 비슷해 자주 헷갈린다.
:::

## 4. 선택도와 카디널리티

어느 컬럼에 인덱스를 걸지 고를 때 가장 먼저 보는 것이 "이 컬럼으로 거르면 얼마나 줄어드는가"다. 이 절은 그것을 재는 두 말, 카디널리티와 선택도를 정하고, 값이 몇 가지 없는 컬럼의 인덱스가 왜 잘 안 통하는지 실제로 본다.

### 카디널리티와 선택도

- 카디널리티(cardinality): 컬럼에 들어 있는 서로 다른 값의 개수다. 성별은 2, 이메일은 행 수만큼이다.
- 선택도(selectivity): 조건이 전체 행 가운데 고르는 비율이다. `gender = 'M'`은 약 50%, `email = '...'`은 1행이다. 비율이 작을수록 인덱스가 잘 걸러 낸다.

선택도라는 말은 자료에 따라 "서로 다른 값의 수 ÷ 전체 행 수"를 가리키기도 한다. 이 뜻으로는 값이 1에 가까울수록 좋다. 이 장에서는 "조건이 고르는 비율"로 쓴다. 실험용 employees(10만 행)의 컬럼을 이 두 기준으로 보면 다음과 같다.

| 컬럼 | 카디널리티 | 값 하나가 고르는 비율(평균) |
|---|---|---|
| gender | 2 | 50% |
| last_name | 10 | 10% |
| dept_id | 50 | 2% |
| email | 100,000 | 0.001% (1행) |

MySQL에서 `SHOW INDEX FROM 테이블`의 Cardinality 칸으로 인덱스의 카디널리티를 볼 수 있다. 다만 이 값은 페이지 몇 개를 표본으로 어림한 추정치다. 이 실험에서는 gender가 1, last_name이 9로 나왔다(실제 2와 10).

### 카디널리티가 낮은 컬럼의 인덱스

인덱스로 찾은 행이 많으면 그만큼 테이블을 여러 번 다시 찾아가야 한다. 반면 풀 테이블 스캔은 테이블을 처음부터 순서대로 한 번 읽는다. 고르는 행이 전체에서 큰 비율을 차지하면, 왕복을 수만 번 하는 인덱스 쪽이 오히려 느려진다. 서랍장에서 절반의 서랍을 열어야 한다면, 목록을 보고 하나씩 찾아가기보다 처음부터 차례로 다 여는 편이 빠른 것과 같다.

실제로 재 봤다. 단일 컬럼 인덱스를 만들고, 인덱스를 쓴 경우와 `IGNORE INDEX`로 막아 풀 스캔하게 한 경우를 5번씩 쟀다.

| 조건 | 고르는 비율 | 인덱스 사용 | 풀 테이블 스캔 |
|---|---|---|---|
| employees `gender = 'M'` | 50% (49,985행) | 27.3ms | 22.3ms |
| orders `status = 'DONE'` | 90% (89,912행) | 66.4ms | 20.9ms |
| orders `status = 'CANCELLED'` | 3% (2,962행) | 3.1ms | 26.4ms |

- 50%와 90%를 고르는 조건에서는 인덱스가 오히려 느렸다. 데이터가 모두 메모리에 있는데도 그렇고, 디스크에서 읽어야 하면 랜덤 I/O 때문에 차이가 더 커진다.
- 3%만 고르는 'CANCELLED'에서는 인덱스가 8배 넘게 빨랐다. 같은 status 컬럼이라도 어떤 값을 찾느냐에 따라 결과가 갈린다.

그래서 판단 기준은 컬럼의 카디널리티 하나가 아니라 "그 쿼리가 몇 %를 고르는가"다. 주문 상태처럼 값이 몇 가지뿐이어도, 'CANCELLED'나 '결제 대기'처럼 드문 값을 자주 찾는다면 인덱스가 쓸모 있다. 또 카디널리티가 낮은 컬럼도 (status, created_at)처럼 복합 인덱스의 한 부분으로 넣으면 다른 컬럼과 함께 잘 거를 수 있다.

### 옵티마이저의 추정이 빗나갈 때 (심화)

::: info 처음 읽는다면
이 절은 옵티마이저가 왜 느린 계획을 고를 수 있는지 보여 주는 세부다. 처음에는 "옵티마이저도 틀릴 수 있으니 실제로 재 본다"만 기억하고 5절로 가도 된다.
:::

위 실험에서 MySQL 옵티마이저는 세 조건 모두 인덱스를 골랐다. 풀 스캔이 더 빠른 `gender = 'M'`과 `status = 'DONE'`에서도 그랬다. 'DONE'의 EXPLAIN을 보면 이유가 보인다.

| type | key | rows(추정) | 실제 행 수 |
|---|---|---|---|
| ref | idx_status | 50051 | 89,912 |

옵티마이저는 'DONE'이 약 5만 행(50%)이라고 어림했다. 실제는 9만 행(90%)이다. MySQL 8.4의 InnoDB 소스 코드를 보면, 범위에 든 행 수를 정확히 세지 못하고 어림할 때는 그 값이 테이블 전체 행 수 추정치의 절반을 넘지 않게 자른다. 옵티마이저 트레이스(옵티마이저가 비교한 후보와 비용을 보여 주는 MySQL 기능)로 다시 확인하니, 'DONE'의 추정치는 그 시점 테이블 전체 추정치 100,048행의 정확히 절반인 50,024행이었다(위 EXPLAIN은 다른 시점에 실행해 50,051로 조금 다르다). 그래서 90%짜리 값도 50%로 보이고, 그 정도면 인덱스가 싸다고 판단한 것이다.

이런 일이 있으므로 EXPLAIN의 rows만 믿지 않는다. EXPLAIN ANALYZE로 실제 행 수와 시간을 확인하고([17장](/study/database/17-query-tuning)), 필요하면 인덱스 구성을 바꾸거나 `IGNORE INDEX` 같은 힌트로 바로잡는다.

## 5. 인덱스 설계 원칙

지금까지 본 성질을 모아 복합 인덱스의 컬럼 순서를 정하는 원칙으로 정리한다. 그리고 많은 자료에 나오는 설계 예를 실제로 돌려 보며, 범위 조건과 정렬이 섞일 때 어디서 기대가 어긋나는지 확인한다.

### 좋은 인덱스를 만드는 원칙

| 원칙 | 설명 |
|------|------|
| <strong>카디널리티 높은 컬럼 우선</strong> | 고유값이 많은 컬럼(예: 이메일, 주문번호)일수록 인덱스 효율이 높다. 성별(M/F)처럼 카디널리티가 2인 컬럼은 효율이 매우 낮다. |
| <strong>범위 조건 컬럼은 뒤에</strong> | 범위 조건(>, <, BETWEEN) 이후 컬럼은 인덱스 효과가 없으므로, 범위 조건 컬럼은 복합 인덱스의 마지막에 배치한다. |
| <strong>자주 사용하는 쿼리 기준 설계</strong> | 인덱스는 특정 쿼리 패턴을 위해 설계된다. 슬로우 쿼리 로그와 EXPLAIN을 분석하여 실제 실행되는 쿼리를 기준으로 만든다. |
| <strong>동등 조건 → 범위 조건 순서, 정렬 컬럼은 범위 조건 앞</strong> | WHERE 동등 조건 컬럼을 앞에, 범위 조건 컬럼을 뒤에 둔다. ORDER BY 컬럼을 범위 조건 컬럼 뒤에 두면 정렬에 쓰이지 않는다(Using filesort). 정렬까지 인덱스로 처리하려면 동등 조건 → 정렬 컬럼 → 범위 조건 순서로 두고, 범위 조건은 인덱스 안에서 거르게 한다. |

표를 읽을 때 두 가지를 보탠다.

- 첫 줄의 "카디널리티 높은 컬럼 우선"은 어느 컬럼에 인덱스를 걸지 고를 때, 그리고 앞 컬럼만으로 조회하는 쿼리가 있을 때 중요하다. 모든 컬럼에 등호 조건이 붙는 쿼리라면 등호 컬럼끼리 순서를 바꿔도 찾는 항목 수는 같다. 이때는 "단독으로 자주 쓰이는 컬럼을 앞에"가 더 중요하다.
- 둘째 줄의 "인덱스 효과가 없다"는 탐색 범위를 좁히지 못한다는 뜻이다. 2절에서 봤듯이 MySQL은 그 뒤 컬럼도 인덱스 컨디션 푸시다운으로 인덱스 안에서 거르는 데는 쓴다.

### 실제 설계 예시

흔히 "동등 → 범위 → 정렬" 순서라며 아래처럼 설계한다.

```sql
-- 쿼리: WHERE dept_id = 5 AND salary > 50000 ORDER BY hire_date
-- 최적 인덱스: (dept_id, salary, hire_date)
-- 이유: dept_id 동등 조건 → salary 범위 조건 → hire_date 정렬

CREATE INDEX idx_dept_salary_hire
    ON employees (dept_id, salary, hire_date);
```

WHERE 절만 보면 맞는 설계다. dept_id 등호와 salary 범위로 읽을 구간을 가장 좁게 잡는다. 하지만 실제로 EXPLAIN을 돌려 보면 ORDER BY는 인덱스로 처리되지 않는다.

```sql
EXPLAIN SELECT * FROM employees
WHERE dept_id = 5 AND salary > 50000 ORDER BY hire_date;
```

| type | key | key_len | rows | Extra |
|---|---|---|---|---|
| range | idx_dept_salary_hire | 8 | 1429 | Using index condition; Using filesort |

key_len 8은 dept_id와 salary 두 컬럼(INT 4바이트씩)까지만 탐색에 썼다는 뜻이다. `Using filesort`는 인덱스 순서를 쓰지 못해 결과를 따로 정렬했다는 뜻이다(이름과 달리 메모리 안에서 끝나기도 한다). 인덱스 끝에 넣은 hire_date는 정렬에 아무 도움을 주지 못했다.

### 범위 조건 뒤 컬럼이 정렬에 못 쓰이는 이유

인덱스 (dept_id, salary, hire_date)에서 dept_id가 5인 구간은 salary 순서로 늘어서 있다. hire_date 순서는 salary가 같은 행끼리만 지켜진다. salary > 50000 구간을 처음부터 읽으면 hire_date는 2019년, 2012년, 2023년처럼 뒤섞여 나온다.

![범위 조건 뒤 컬럼은 정렬에 못 쓰인다: (dept_id, salary, hire_date)와 (dept_id, hire_date, salary)](/images/study-database/16-range-sort-light.png)
![범위 조건 뒤 컬럼은 정렬에 못 쓰인다: (dept_id, salary, hire_date)와 (dept_id, hire_date, salary)](/images/study-database/16-range-sort-dark.png)

규칙으로 말하면, 인덱스 순서가 ORDER BY에 그대로 쓰이려면 정렬 컬럼 앞의 컬럼이 모두 등호로 고정돼 있어야 한다. 같은 인덱스로 확인해 보면 이렇다.

| 쿼리 | Extra | 정렬 |
|---|---|---|
| `dept_id = 5 AND salary > 50000 ORDER BY hire_date` | Using index condition; Using filesort | 따로 정렬한다 |
| `dept_id = 5 AND salary = 50000 ORDER BY hire_date` | NULL | 인덱스 순서 그대로 |
| `dept_id = 5 AND salary > 50000 ORDER BY salary` | Using index condition | 인덱스 순서 그대로 |

salary가 등호로 고정되면 그 안은 hire_date 순서이므로 정렬이 필요 없다. 범위 조건 컬럼 자체(salary)로 정렬하는 것도 인덱스 순서 그대로다. MySQL 공식 문서도 `WHERE key_part1 = 상수 AND key_part2 > 상수 ORDER BY key_part2`는 인덱스로 정렬할 수 있는 예로 든다.

### 정렬 컬럼을 범위 조건 앞에 두면

정렬까지 인덱스로 처리하려면 정렬 컬럼을 범위 조건 컬럼보다 앞에 둔다.

```sql
CREATE INDEX idx_dept_hire_salary ON employees (dept_id, hire_date, salary);
```

두 인덱스가 다 있을 때 옵티마이저는 이쪽을 골랐다.

| type | key | key_len | rows | filtered | Extra |
|---|---|---|---|---|---|
| ref | idx_dept_hire_salary | 4 | 1969 | 33.33 | Using index condition |

- key_len 4: 탐색에는 dept_id만 쓴다. 5번 부서 1,969행 전체가 탐색 구간이다.
- `Using index condition`: salary > 50000은 인덱스 안에서 걸러 낸다. 테이블은 조건을 통과한 행만 읽는다.
- `Using filesort`가 없다: hire_date 순서로 읽으므로 정렬하지 않는다.

탐색 구간은 넓어졌지만 정렬이 사라졌다. 이 차이는 목록 화면처럼 `LIMIT`으로 앞의 몇 행만 가져올 때 크게 벌어진다. 두 인덱스를 각각 강제해 `LIMIT 10`을 붙여 쟀다.

| 인덱스 | 테이블에서 읽은 행 | 정렬 | 시간(중앙값) |
|---|---|---|---|
| (dept_id, salary, hire_date) | 1,429 | 1,429행을 정렬한 뒤 10행 | 1.74ms |
| (dept_id, hire_date, salary) | 10 | 없음, 10행을 채우면 멈춘다 | 0.28ms |

반대로 범위 조건이 아주 많이 걸러 내고 LIMIT이 없으면 앞 설계도 나쁘지 않다. `salary > 90000`(5번 부서에서 268행)으로 LIMIT 없이 한 번씩 재 보니, 268행을 읽고 정렬한 쪽이 0.38ms, 1,969항목을 인덱스에서 거른 쪽이 0.36ms로 비슷했다. 그래서 정답은 하나가 아니다. 자주 실행되는 쿼리의 범위 조건이 얼마나 걸러 내는지, LIMIT이 붙는지를 보고 EXPLAIN과 실측으로 고른다.

## 6. 안티패턴과 인덱스 정리

인덱스는 한 번 만들면 잘 지우지 않는다. 그래서 시간이 지나면 아무도 쓰지 않는 인덱스와 다른 인덱스와 겹치는 인덱스가 쌓인다. 이 절은 피해야 할 습관을 정리하고, 정리할 인덱스를 찾아 안전하게 지우는 방법을 본다.

### 안티패턴

| 안티패턴 | 문제 |
|---------|------|
| <strong>과도한 인덱스</strong> | 인덱스 수가 많을수록 쓰기(INSERT/UPDATE/DELETE) 성능이 저하된다. |
| <strong>사용되지 않는 인덱스</strong> | 공간을 차지하고 쓰기 비용은 발생하지만 읽기 성능에 기여하지 않는다. `sys.schema_unused_indexes`(MySQL 8.0+)로 확인 가능. |
| <strong>낮은 카디널리티 컬럼 단독 인덱스</strong> | `WHERE status IN ('ACTIVE', 'INACTIVE')` 같이 선택도가 50%인 컬럼은 풀 스캔보다 오히려 느릴 수 있다. |
| <strong>인덱스 컬럼에 함수 적용</strong> | `WHERE YEAR(created_at) = 2025`는 인덱스를 사용하지 못한다. `WHERE created_at >= '2025-01-01' AND created_at < '2026-01-01'`로 작성해야 한다. |
| <strong>묵시적 형변환</strong> | `WHERE phone = 01012345678` (phone이 VARCHAR인데 숫자로 비교)는 인덱스를 사용하지 못한다. 타입을 일치시켜야 한다. |

함수 적용 줄의 고친 쿼리는 "이상, 미만" 형태로 쓴다. created_at이 DATETIME이면 `BETWEEN '2025-01-01' AND '2025-12-31'`의 끝값이 '2025-12-31 00:00:00'으로 해석되어, 12월 31일 0시 이후의 행을 빠뜨린다(MySQL 8.4에서 '2025-12-31 10:00:00'은 이 BETWEEN에 걸리지 않았다).

함수, 형 변환이 왜 인덱스를 막는지는 [17장 쿼리 튜닝](/study/database/17-query-tuning)에서 EXPLAIN으로 확인하고, LIKE와 NOT IN까지 포함한 전체 목록은 DB 성능 최적화 스터디의 [인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used)에서 다룬다. LIKE 검색은 [LIKE 검색 최적화](/posts/database/2025-09-30-likesearch) 글도 참고한다.

### 불필요한 인덱스 탐지

MySQL은 Performance Schema(서버 안에서 일어나는 일을 세어 두는 MySQL 기본 기능, 8.4에서 기본으로 켜져 있다)가 인덱스마다 읽힌 횟수를 센다. sys 스키마는 이 숫자를 보기 쉽게 정리한 뷰 모음이다.

```sql
-- MySQL 8.0+: 사용되지 않는 인덱스 조회
SELECT * FROM sys.schema_unused_indexes
WHERE object_schema = 'mydb';

-- 인덱스별 사용 통계 확인
SELECT * FROM sys.schema_index_statistics
WHERE table_schema = 'mydb'
ORDER BY rows_selected DESC;
```

이 장의 실험 데이터베이스(d08)에서 첫 쿼리를 실행한 결과다.

| object_schema | object_name | index_name |
|---|---|---|
| d08 | emp_idx5 | idx_name |
| d08 | emp_idx5 | idx_dept_salary_hire |
| d08 | emp_idx5 | idx_dept_hire_salary |
| d08 | emp_idx5 | idx_email |
| d08 | employees | idx_name |

- emp_idx5는 1절의 쓰기 비용 실험용 테이블이라 조회한 적이 없다. 그래서 보조 인덱스가 거의 다 나왔다. idx_gender만 빠졌는데, 행 수를 세려고 실행한 `COUNT(*)`가 가장 작은 인덱스인 idx_gender를 읽었기 때문이다.
- employees의 idx_name은 2절에서 EXPLAIN만 하고 실제로 실행하지는 않았다. EXPLAIN은 쿼리를 실행하지 않으므로 사용으로 세지 않는다.
- 이 뷰는 PK와 UNIQUE 인덱스를 처음부터 목록에서 뺀다. UNIQUE 인덱스는 중복을 막는 제약 조건이라 조회에 쓰이지 않아도 지우면 안 되기 때문이다.

둘째 쿼리(`sys.schema_index_statistics`)는 인덱스마다 읽은 행 수(rows_selected)와 쓴 행 수(rows_inserted, rows_updated, rows_deleted), 걸린 시간을 보여 준다. 많이 읽히는 인덱스와 거의 안 읽히는 인덱스를 함께 보며 판단할 때 쓴다.

이 통계를 볼 때 주의할 점이 있다.

- MySQL 서버를 재시작하면 0부터 다시 센다. 재시작 직후에는 모든 인덱스가 "안 쓰임"으로 보인다.
- 월말 정산, 연말 보고서처럼 가끔 도는 쿼리가 있다. 그런 주기를 한 번 이상 포함할 만큼 오래 지켜본다.
- 통계는 서버마다 따로 쌓인다. 읽기 쿼리를 레플리카([22장](/study/database/22-connection-partition-replication))로 보낸다면 레플리카의 통계도 봐야 한다.

### 중복 인덱스 찾기

다른 인덱스의 앞부분과 똑같은 인덱스는 지워도 그 인덱스가 대신한다. 3절에서 (customer_id, amount)를 만든 뒤의 (customer_id)가 그렇다. sys 스키마가 이런 인덱스도 찾아 준다.

```sql
SELECT table_name, redundant_index_name, redundant_index_columns,
       dominant_index_name, dominant_index_columns, sql_drop_index
FROM sys.schema_redundant_indexes
WHERE table_schema = 'd08';
```

| table_name | redundant_index_name | redundant_index_columns | dominant_index_name | dominant_index_columns | sql_drop_index |
|---|---|---|---|---|---|
| orders | idx_customer_id | customer_id | idx_covering | customer_id,amount | ``ALTER TABLE `d08`.`orders` DROP INDEX `idx_customer_id` `` |

redundant_index가 지워도 되는 쪽, dominant_index가 그 일을 대신할 쪽이다. 지우는 문장(sql_drop_index)까지 만들어 주지만, 바로 실행하지 말고 아래 방법으로 먼저 시험한다.

### 지우기 전에 숨겨 보기: 보이지 않는 인덱스

큰 테이블의 인덱스를 지웠다가 어떤 쿼리가 갑자기 느려지면, 인덱스를 다시 만드는 데 몇 분에서 몇 시간이 걸린다. MySQL 8.0부터는 인덱스를 지우지 않고 옵티마이저에게서 숨길 수 있다. 이것을 보이지 않는 인덱스(invisible index)라고 한다.

```sql
ALTER TABLE orders ALTER INDEX idx_customer_id INVISIBLE;   -- 숨기기
ALTER TABLE orders ALTER INDEX idx_customer_id VISIBLE;     -- 되돌리기
```

숨긴 뒤 3절의 쿼리를 다시 EXPLAIN하면 possible_keys에 idx_covering만 나온다. 옵티마이저가 idx_customer_id를 후보로도 보지 않는다. 숨김 상태는 `information_schema.STATISTICS`의 IS_VISIBLE 칸(NO)으로 확인한다.

- 숨긴 인덱스도 INSERT, UPDATE, DELETE 때는 계속 갱신된다. 그래서 VISIBLE로 바꾸면 즉시 다시 쓸 수 있다. 반대로 숨긴 동안에도 쓰기 비용은 그대로다.
- 운영에서는 숨긴 채로 충분히 지켜보고, 문제가 없으면 그때 지운다.
- PK는 숨길 수 없다(MySQL 8.4에서 "A primary key index cannot be invisible" 오류가 난다).

### PostgreSQL에서는

PostgreSQL은 `pg_stat_user_indexes` 뷰의 idx_scan 칸이 인덱스를 사용한 횟수다.

```sql
SELECT schemaname, relname, indexrelname, idx_scan
FROM pg_stat_user_indexes
WHERE idx_scan = 0;
```

PostgreSQL 18에서 orders(1만 행)에 (customer_id)와 (status) 인덱스를 만들고 customer_id로 한 번만 조회한 뒤 실행하면 다음과 같이 나온다.

| schemaname | relname | indexrelname | idx_scan |
|---|---|---|---|
| public | orders | idx_status | 0 |

PostgreSQL 16부터는 마지막으로 쓰인 시각을 last_idx_scan 칸에서도 볼 수 있다. PostgreSQL에는 MySQL의 보이지 않는 인덱스 같은 기능이 기본으로 없으므로, 지우기 전에 쿼리 기록을 더 꼼꼼히 확인한다.

::: tip 핵심 정리
- 인덱스는 읽기를 빠르게 하는 대신 쓰기와 저장 공간을 쓴다. 이 장의 실험에서 보조 인덱스 5개는 INSERT를 약 2.6배 느리게 했다.
- 복합 인덱스는 왼쪽 컬럼부터 이어지는 조건에만 탐색에 쓰인다(최좌선 접두사 규칙). EXPLAIN의 key_len으로 몇 개 컬럼을 썼는지 확인한다.
- 등호 조건 컬럼을 앞에, 범위 조건 컬럼을 뒤에 둔다. 범위 조건 뒤 컬럼은 정렬에도 못 쓰이므로, 정렬까지 인덱스로 하려면 정렬 컬럼을 범위 조건 앞에 둔다.
- 커버링 인덱스는 테이블을 다시 찾는 왕복을 없앤다. EXPLAIN Extra의 `Using index`로 확인한다.
- 판단 기준은 카디널리티 하나가 아니라 쿼리가 고르는 비율이다. 옵티마이저 추정도 틀릴 수 있으니 실제로 잰다.
- 안 쓰는 인덱스와 중복 인덱스는 통계로 찾고, 숨겨서 시험한 뒤 지운다.
:::

## 다음 챕터

- 다음: [17장 쿼리 튜닝: 느린 쿼리를 찾고 고치기](/study/database/17-query-tuning)
