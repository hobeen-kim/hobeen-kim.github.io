---
title: "집계와 GROUP BY: 묶어서 세고 더하기"
description: "COUNT, SUM, AVG 같은 집계 함수와 GROUP BY, HAVING으로 행을 묶어 세고 더하는 법을 실제 실행 결과로 익히고, NULL과 실행 순서에서 생기는 함정을 짚는다."
date: 2026-04-14
tags: [데이터베이스, SQL, 집계, GROUP BY, HAVING]
prev: /study/database/06-subquery
next: /study/database/08-window-function
---

# 집계와 GROUP BY: 묶어서 세고 더하기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) COUNT(*), COUNT(컬럼), COUNT(DISTINCT 컬럼)의 차이는?
COUNT(*)는 행의 개수를, COUNT(컬럼)은 그 컬럼 값이 NULL이 아닌 행의 개수를, COUNT(DISTINCT 컬럼)은 NULL을 뺀 서로 다른 값의 개수를 센다.

직원 7명 중 1명의 급여가 아직 정해지지 않아 NULL이면 COUNT(*)는 7이고 COUNT(salary)는 6이다. 부서 번호가 10, 10, 10, 20, 20, 20, NULL이면 COUNT(DISTINCT dept_id)는 2다. NULL은 어느 COUNT(컬럼)에서도 세지 않는다.

그래서 "회원 수"처럼 행 자체를 셀 때는 COUNT(*), "이메일을 등록한 회원 수"처럼 값이 있는 행만 셀 때는 COUNT(email), "주문한 고객 수"처럼 중복을 빼야 할 때는 COUNT(DISTINCT customer_id)를 쓴다.

LEFT JOIN 뒤에서는 차이가 더 커진다. 직원이 없는 부서도 LEFT JOIN 결과에 한 행으로 남기 때문에 COUNT(*)는 1을 돌려주고, 직원 쪽 컬럼을 센 COUNT(e.emp_id)는 0을 돌려준다. 자세한 설명은 3절과 5절에 있다.

면접 팁: 차이를 말한 뒤 "NULL은 COUNT(컬럼)에서 빠진다"와 LEFT JOIN 예까지 덧붙이면 실제로 써 본 사람이라는 인상을 준다.
:::

::: details Q2. (기본) 집계 함수는 NULL을 어떻게 다루는가?
COUNT(*)를 뺀 집계 함수는 NULL을 무시하고 나머지 값만으로 계산한다.

AVG(salary)는 급여가 NULL인 사람을 분자와 분모에서 모두 뺀다. 급여 합계 27,600,000원을 급여가 있는 6명으로 나눠 4,600,000원이 나온다. NULL을 0원으로 보고 7명으로 나누고 싶다면 AVG(COALESCE(salary, 0))처럼 NULL을 0으로 바꾼 뒤 평균을 낸다(3,942,857.1429원). 어느 쪽이 맞는지는 데이터의 뜻에 달렸다. "급여 미정"이라면 빼는 것이 맞고 "무급"이라면 0이 맞다.

조건에 맞는 행이 하나도 없을 때도 다르다. COUNT는 0을 돌려주지만 SUM, AVG, MIN, MAX는 NULL을 돌려준다. 애플리케이션이 합계를 숫자로 받는다면 COALESCE(SUM(amount), 0)으로 기본값을 준다. 자세한 설명은 3절에 있다.
:::

::: details Q3. (기본) WHERE와 HAVING의 차이는?
WHERE는 묶기 전에 행을 거르고, HAVING은 GROUP BY로 묶은 뒤에 그룹을 거른다.

| 구분 | WHERE | HAVING |
|---|---|---|
| 거르는 대상 | 개별 행 | 그룹 |
| 집계 함수 조건 | 쓸 수 없다 | 쓸 수 있다 |
| 처리 시점 | GROUP BY 전 | GROUP BY 후 |

"직원이 3명 이상인 부서"처럼 집계값에 거는 조건은 HAVING COUNT(*) >= 3으로만 쓸 수 있다. WHERE AVG(salary) > 5000000처럼 WHERE에 집계 함수를 쓰면 MySQL은 Invalid use of group function 오류를 낸다. WHERE 단계에는 아직 그룹이 없기 때문이다.

dept_id = 10처럼 묶지 않아도 판단할 수 있는 조건은 HAVING에 써도 결과가 같다. 그래도 WHERE에 쓰는 편이 낫다. 먼저 걸러 내면 묶고 계산할 행이 줄어든다. 자세한 설명은 6절에 있다.
:::

::: details Q4. (기본) SQL의 논리적 실행 순서는? SELECT에서 붙인 별칭을 WHERE에서 쓸 수 없는 이유는?
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT 순서로 처리된다고 보면 된다.

SELECT는 쓰는 순서로는 맨 앞이지만 처리 순서로는 다섯 번째다. 그래서 SELECT에서 붙인 별칭(salary * 12 AS annual)은 WHERE를 처리할 때 아직 없다. MySQL에서 WHERE annual > 60000000을 실행하면 Unknown column 'annual' in 'where clause' 오류가 난다. 반대로 ORDER BY는 SELECT 뒤에 처리되므로 별칭을 쓸 수 있다.

MySQL은 표준을 넓혀 GROUP BY와 HAVING에서도 별칭을 받아 준다. PostgreSQL은 GROUP BY에서는 받아 주지만 HAVING에서는 오류를 낸다. 여러 DBMS에서 돌아야 하는 쿼리라면 HAVING COUNT(*) >= 3처럼 식을 다시 쓰는 편이 안전하다.

이 순서는 "이 순서대로 처리한 것과 같은 결과가 나온다"는 논리적 순서다. 실제 실행 방법은 옵티마이저(쿼리를 실행할 방법을 고르는 DBMS의 부분)가 결과가 같은 범위에서 바꿀 수 있다. 자세한 설명은 7절에 있다.
:::

::: details Q5. (기본) GROUP BY를 쓰면 SELECT 절에 어떤 컬럼을 쓸 수 있는가?
GROUP BY에 적은 컬럼, 집계 함수로 감싼 식, 그리고 GROUP BY 컬럼만으로 값이 하나로 정해지는 컬럼만 쓸 수 있다.

GROUP BY dept_id로 묶으면 개발팀 그룹에는 직원이 세 명 있다. 이때 SELECT에 emp_name을 그냥 쓰면 결과 한 행에 세 이름 중 무엇을 적을지 정할 수 없다. 그래서 MySQL 8.4(기본 설정)와 PostgreSQL은 오류를 낸다.

예외도 있다. GROUP BY에 기본 키를 쓰면 같은 테이블의 다른 컬럼은 그룹마다 값이 하나뿐이다. 그래서 departments를 GROUP BY d.dept_id로 묶은 뒤 d.dept_name을 SELECT에 써도 된다. 이런 관계를 함수 종속이라고 한다.

묶이지 않은 컬럼이 꼭 필요하면 MAX(emp_name)이나 GROUP_CONCAT(emp_name)(PostgreSQL은 STRING_AGG) 같은 집계 함수로 감싸거나, 그룹 결과를 원래 테이블과 다시 조인한다. 자세한 설명은 5절에 있다.
:::

::: details Q6. (심화) MySQL의 ONLY_FULL_GROUP_BY는 무엇이고 왜 켜 두는가?
GROUP BY 쿼리의 SELECT, HAVING, ORDER BY에 묶이지 않은 일반 컬럼이 나오면 오류를 내게 하는 sql_mode 설정이다. MySQL 5.7.5부터 기본으로 켜져 있고 MySQL 8.4의 기본 sql_mode에도 들어 있다.

이 모드를 끄면 MySQL은 오류 대신 그룹 안에서 아무 행의 값이나 골라 보여 준다. 실제로 끄고 GROUP BY dept_id에 emp_name을 쓰면 개발팀 줄에 '김민준'이 나온다. 하지만 MySQL 문서는 이 값이 결정적이지 않다(nondeterministic)고 밝힌다. 데이터가 늘거나 실행 계획이 바뀌면 다른 이름이 나올 수 있다.

옛 MySQL에서 옮겨 온 쿼리가 오류를 낸다고 이 모드를 끄면 버그를 숨기는 셈이다. "그룹 안 어느 값이든 상관없다"는 뜻이 분명하면 ANY_VALUE(emp_name)로 그 뜻을 드러내고, 아니면 집계 함수나 조인으로 쿼리를 고친다. 자세한 설명은 5절에 있다.

면접 팁: "꺼서 해결했다"보다 "왜 오류가 나는지 이해하고 ANY_VALUE나 쿼리 수정으로 해결했다"가 좋은 답이다.
:::

::: details Q7. (기본) GROUP BY와 DISTINCT의 차이는?
DISTINCT는 결과에서 완전히 같은 행을 하나만 남기고, GROUP BY는 같은 값끼리 묶어 그룹마다 집계를 계산한다.

고유한 값 목록만 필요하면 둘의 결과는 같다. SELECT DISTINCT customer_id FROM orders와 SELECT customer_id FROM orders GROUP BY customer_id는 같은 네 행을 돌려준다. MySQL 문서도 대부분의 경우 DISTINCT를 GROUP BY의 특별한 경우로 처리한다고 설명한다.

차이는 집계에 있다. 고객마다 주문 수와 주문 합계를 구하려면 GROUP BY customer_id와 COUNT(*), SUM(amount)가 필요하다. DISTINCT로는 할 수 없다. 반대로 "어떤 값들이 있는가"만 궁금하면 DISTINCT가 뜻을 더 잘 드러낸다.

DISTINCT는 SELECT에 적은 컬럼 전체의 조합을 기준으로 중복을 없앤다는 점도 기억한다. SELECT DISTINCT dept_id, salary는 (부서, 급여) 쌍이 같은 행만 하나로 줄인다. 자세한 설명은 8절에 있다.
:::

::: details Q8. (심화) COUNT(*)와 COUNT(1)은 성능이 다른가? InnoDB에서 큰 테이블의 COUNT(*)가 느린 이유는?
MySQL(InnoDB)은 COUNT(*)와 COUNT(1)을 똑같이 처리한다. MySQL 공식 문서에 성능 차이가 없다고 나와 있다.

InnoDB는 테이블의 행 수를 따로 저장해 두지 않는다. 여러 트랜잭션이 동시에 돌면 트랜잭션마다 보이는 행이 다를 수 있어서, 숫자 하나로 저장해 둘 수가 없다. 그래서 COUNT(*)는 지금 트랜잭션에 보이는 행을 직접 센다. 이때 가장 작은 세컨더리 인덱스(보조 인덱스)를 훑고, 세컨더리 인덱스가 없으면 클러스터드 인덱스(테이블 본문)를 훑는다. 행이 수천만 개면 그만큼 읽어야 한다.

반대로 옛 스토리지 엔진인 MyISAM은 정확한 행 수를 저장해 두므로 WHERE 없는 COUNT(*)를 바로 돌려준다.

화면마다 전체 개수를 보여 줘야 한다면 매번 세지 말고 카운터 컬럼이나 요약 테이블에 미리 세어 둔다([DB 성능 최적화 6장](/study/db-optimization/06-denormalization)). 자세한 설명은 10절에 있다.
:::

::: info 학습 목표
- COUNT, SUM, AVG, MIN, MAX 집계 함수로 여러 행을 값 하나로 요약할 수 있다.
- COUNT(*), COUNT(컬럼), COUNT(DISTINCT 컬럼)의 차이와 집계 함수가 NULL을 다루는 방식을 설명할 수 있다.
- GROUP BY로 행을 묶어 그룹별 집계를 구하고, HAVING으로 그룹을 거를 수 있다.
- WHERE와 HAVING의 차이를 SQL의 논리적 실행 순서로 설명할 수 있다.
- GROUP BY를 쓸 때 SELECT에 올 수 있는 컬럼과 MySQL의 ONLY_FULL_GROUP_BY를 설명할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [4장 SQL 기초](/study/database/04-sql-basics)(SELECT, WHERE, ORDER BY), [5장 JOIN](/study/database/05-join)(5절의 LEFT JOIN 예제)
- 이 장에서 처음 나오는 말
  - 집계(aggregation): 여러 행을 개수, 합계, 평균 같은 값 하나로 요약하는 일이다.
  - 집계 함수: 집계를 해 주는 함수다. COUNT, SUM, AVG, MIN, MAX가 대표다.
  - 그룹: GROUP BY에 적은 컬럼 값이 같은 행끼리 모은 묶음이다. 이 장에서는 바구니에 비유한다.
  - HAVING: 그룹에 조건을 걸어 그룹을 거르는 절이다.
  - 논리적 실행 순서: SQL의 각 절이 어떤 순서로 처리된다고 보면 되는지를 정한 약속이다.
:::

편의점 점장이 하루 장사를 마치고 영수증 더미를 정리한다고 하자. 영수증을 한 장씩 다시 읽는 대신 "오늘 판매 52건, 매출 38만 원"처럼 요약한 숫자가 필요하다. 영수증을 카드와 현금 두 더미로 나눠 따로 더하면 결제 수단별 매출이 된다. 앞의 요약이 집계 함수, 뒤의 "나눠서 따로 요약"이 GROUP BY다. 이 장은 직원 테이블과 주문 테이블을 실제로 집계해 보며 두 도구와 HAVING을 익히고, 헷갈리기 쉬운 NULL과 실행 순서를 짚는다.

## 1. 예제 데이터

이 장의 모든 예제는 아래 세 테이블을 쓴다. 결과 표는 MySQL 8.4에서 실제로 실행해 얻은 값이다. 표준 SQL로 쓴 예제는 SQLite 3.43에서도 같은 값이 나오는지 확인했다.

<strong>employees(직원)</strong>: 직원 7명이다. salary는 월급(원)이다. 강서아는 막 입사해서 급여가 아직 정해지지 않았고(NULL), 윤시우는 아직 부서에 배치되지 않았다(dept_id가 NULL). NULL은 "값이 없음, 모름"을 뜻하는 표시이고 0이나 빈 문자열과 다르다.

| emp_id | emp_name | dept_id | salary |
|---|---|---|---|
| 1 | 김민준 | 10 | 6000000 |
| 2 | 이서연 | 10 | 5200000 |
| 3 | 박도윤 | 10 | 5200000 |
| 4 | 최지우 | 20 | 3800000 |
| 5 | 정하준 | 20 | 2900000 |
| 6 | 강서아 | 20 | `NULL` |
| 7 | 윤시우 | `NULL` | 4500000 |

<strong>departments(부서)</strong>: 부서 3개다. 인사팀(30)에는 아직 직원이 없다.

| dept_id | dept_name |
|---|---|
| 10 | 개발팀 |
| 20 | 영업팀 |
| 30 | 인사팀 |

<strong>orders(주문)</strong>: 2026년 1~5월의 주문 10건이다. 테이블 구조는 다음과 같다.

```sql
-- 주문 테이블 예시
CREATE TABLE orders (
    order_id   INT PRIMARY KEY,
    order_date DATE,
    customer_id INT,
    amount     DECIMAL(12, 2)
);
```

`DECIMAL(12, 2)`는 전체 12자리 중 소수점 아래 2자리까지 정확하게 저장하는 숫자 타입이다. 돈처럼 오차가 나면 안 되는 값에 쓴다. 2월 3일에는 주문이 두 건(3번, 4번) 있고, 고객 101은 2월에 두 번 주문했다.

| order_id | order_date | customer_id | amount |
|---|---|---|---|
| 1 | 2026-01-05 | 101 | 30000.00 |
| 2 | 2026-01-20 | 102 | 50000.00 |
| 3 | 2026-02-03 | 101 | 20000.00 |
| 4 | 2026-02-03 | 103 | 40000.00 |
| 5 | 2026-02-25 | 101 | 60000.00 |
| 6 | 2026-03-14 | 101 | 80000.00 |
| 7 | 2026-04-02 | 103 | 25000.00 |
| 8 | 2026-04-18 | 101 | 35000.00 |
| 9 | 2026-05-09 | 102 | 90000.00 |
| 10 | 2026-05-27 | 104 | 60000.00 |

::: details 예제 데이터를 만드는 SQL (MySQL 8.4, PostgreSQL 18, SQLite에서 그대로 실행된다)
```sql
CREATE TABLE departments (
    dept_id   INT PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL
);
INSERT INTO departments VALUES (10, '개발팀'), (20, '영업팀'), (30, '인사팀');

CREATE TABLE employees (
    emp_id   INT PRIMARY KEY,
    emp_name VARCHAR(50) NOT NULL,
    dept_id  INT,
    salary   INT
);
INSERT INTO employees VALUES
 (1, '김민준', 10, 6000000),
 (2, '이서연', 10, 5200000),
 (3, '박도윤', 10, 5200000),
 (4, '최지우', 20, 3800000),
 (5, '정하준', 20, 2900000),
 (6, '강서아', 20, NULL),
 (7, '윤시우', NULL, 4500000);

CREATE TABLE orders (
    order_id    INT PRIMARY KEY,
    order_date  DATE,
    customer_id INT,
    amount      DECIMAL(12, 2)
);
INSERT INTO orders VALUES
 (1, '2026-01-05', 101, 30000),
 (2, '2026-01-20', 102, 50000),
 (3, '2026-02-03', 101, 20000),
 (4, '2026-02-03', 103, 40000),
 (5, '2026-02-25', 101, 60000),
 (6, '2026-03-14', 101, 80000),
 (7, '2026-04-02', 103, 25000),
 (8, '2026-04-18', 101, 35000),
 (9, '2026-05-09', 102, 90000),
 (10, '2026-05-27', 104, 60000);
```
:::

::: info 평균의 소수 자릿수
MySQL은 평균(AVG)을 정수 컬럼이면 소수점 아래 네 자리까지(4600000.0000), `DECIMAL(12, 2)` 컬럼이면 여섯 자리까지(40000.000000) 보여 준다. 나눗셈 결과에 소수 자릿수를 몇 자리 더할지 정하는 설정(`div_precision_increment`)의 기본값이 4이기 때문이다. 값은 같고 보이는 모양만 DBMS마다 다르다. SQLite는 같은 평균을 4600000.0으로 보여 준다.
:::

## 2. 집계 함수: 여러 행을 값 하나로

직원 목록을 다 보여 주는 대신 "직원은 몇 명이고 급여 합계는 얼마인가"처럼 한 줄 요약이 필요할 때가 많다. 이 절은 그 요약을 해 주는 다섯 함수를 본다.

쉽게 말하면 집계 함수는 여러 행을 한데 모아 숫자 하나로 줄이는 계산기다. 7행이 들어가면 1행이 나온다.

정확히 말하면 <strong>집계 함수(Aggregate Function)</strong>는 여러 행의 값을 하나의 결과로 요약한다.

| 함수 | 설명 |
|------|------|
| COUNT(*) | 전체 행 수 (NULL 포함) |
| COUNT(column) | 해당 컬럼이 NULL이 아닌 행 수 |
| SUM(column) | 합계 |
| AVG(column) | 평균 (NULL 제외) |
| MIN(column) | 최솟값 |
| MAX(column) | 최댓값 |

직원 테이블 전체를 한 번에 요약해 보자.

```sql
SELECT
    COUNT(*)         AS 전체행수,
    COUNT(salary)    AS 급여있는직원수,
    SUM(salary)      AS 급여합계,
    AVG(salary)      AS 급여평균,
    MIN(salary)      AS 최저급여,
    MAX(salary)      AS 최고급여
FROM employees;
```

| 전체행수 | 급여있는직원수 | 급여합계 | 급여평균 | 최저급여 | 최고급여 |
|---|---|---|---|---|---|
| 7 | 6 | 27600000 | 4600000.0000 | 2900000 | 6000000 |

결과를 하나씩 읽어 보자.

- `COUNT(*)`는 7이다. 행이 7개다.
- `COUNT(salary)`는 6이다. 강서아의 급여가 NULL이라 빠졌다.
- `SUM(salary)`는 급여가 있는 6명의 합계 27,600,000이다.
- `AVG(salary)`는 27,600,000을 6으로 나눈 4,600,000이다. 7로 나누지 않았다는 점이 중요하다(3절).
- `MIN`과 `MAX`는 가장 작은 값(정하준 2,900,000)과 가장 큰 값(김민준 6,000,000)이다.
- `AS 전체행수`처럼 `AS` 뒤에 쓴 이름은 결과 컬럼에 붙이는 별칭이다.

GROUP BY가 없는데 SELECT에 집계 함수만 있으면, 테이블 전체를 그룹 하나로 보고 결과 1행을 돌려준다. MIN과 MAX는 숫자뿐 아니라 날짜와 문자열에도 쓸 수 있다. `SELECT MIN(order_date), MAX(order_date) FROM orders;`는 첫 주문일 2026-01-05와 마지막 주문일 2026-05-27을 돌려준다.

정리하면 집계 함수는 여러 행을 값 하나로 줄인다. 다만 NULL을 어떻게 세는지가 함수마다 다르다. 다음 절에서 이 차이를 본다.

## 3. 집계 함수와 NULL

집계에서 가장 많이 틀리는 곳이 NULL이다. 이 절은 NULL이 섞였을 때 개수와 평균이 어떻게 달라지는지, 행이 하나도 없으면 무엇이 나오는지를 본다.

집계 함수는 기본적으로 NULL을 무시한다. 단, `COUNT(*)`는 예외이다.

```sql
-- salary가 NULL인 행이 3개 있을 때
COUNT(*)       -- 전체 행 수 (NULL 행도 포함)
COUNT(salary)  -- NULL이 아닌 행 수 (3 적음)
AVG(salary)    -- NULL 제외한 행들의 평균 (NULL을 0으로 보지 않음)
```

NULL을 0으로 처리하려면 `COALESCE`를 사용한다.

```sql
AVG(COALESCE(salary, 0))  -- NULL을 0으로 대체 후 평균
```

`COALESCE(a, b)`는 a가 NULL이 아니면 a를, NULL이면 b를 돌려주는 함수다. 예제 데이터로 두 평균을 나란히 구해 보자.

```sql
SELECT AVG(salary)              AS avg_ignore_null,
       AVG(COALESCE(salary, 0)) AS avg_null_as_zero
FROM employees;
```

| avg_ignore_null | avg_null_as_zero |
|---|---|
| 4600000.0000 | 3942857.1429 |

첫 번째는 27,600,000을 6명으로, 두 번째는 7명으로 나눴다. 둘 중 무엇이 맞는지는 SQL이 아니라 데이터의 뜻이 정한다. 강서아의 급여가 "아직 모름"이라면 평균에서 빼는 첫 번째가 맞다. "무급"이라는 뜻으로 NULL을 넣었다면 두 번째가 맞다. 그런 뜻이라면 처음부터 0을 저장하는 편이 낫다.

### COUNT의 세 가지 형태

COUNT는 괄호 안에 무엇을 쓰느냐에 따라 세는 대상이 달라진다.

```sql
SELECT COUNT(*)                AS cnt_all,
       COUNT(salary)           AS cnt_salary,
       COUNT(dept_id)          AS cnt_dept,
       COUNT(DISTINCT dept_id) AS cnt_distinct_dept
FROM employees;
```

| cnt_all | cnt_salary | cnt_dept | cnt_distinct_dept |
|---|---|---|---|
| 7 | 6 | 6 | 2 |

![COUNT(*), COUNT(salary), COUNT(DISTINCT dept_id)가 각각 세는 행](/images/study-database/07-count-null-light.png)
![COUNT(*), COUNT(salary), COUNT(DISTINCT dept_id)가 각각 세는 행](/images/study-database/07-count-null-dark.png)

| 형태 | 세는 것 | 예제 결과 |
|---|---|---|
| `COUNT(*)` | 행 자체. 컬럼 값이 NULL이어도 센다 | 7 |
| `COUNT(컬럼)` | 그 컬럼이 NULL이 아닌 행 | salary 6, dept_id 6 |
| `COUNT(DISTINCT 컬럼)` | NULL을 뺀 서로 다른 값의 가짓수 | dept_id는 10과 20, 2 |

`DISTINCT`는 "중복을 뺀"이라는 뜻의 키워드다. `COUNT(DISTINCT dept_id)`는 10이 세 번, 20이 세 번 나와도 10과 20을 한 번씩만 센다. 윤시우의 NULL은 값이 아니므로 세지 않는다. `COUNT(1)`처럼 괄호 안에 상수를 쓰면 모든 행에서 값이 1이라 NULL이 없으므로 `COUNT(*)`와 결과가 같다.

### 행이 하나도 없을 때

조건에 맞는 행이 없으면 집계 함수는 무엇을 돌려줄까? 직원이 없는 인사팀(30)으로 확인해 보자.

```sql
SELECT COUNT(*)                 AS cnt,
       SUM(salary)              AS total,
       AVG(salary)              AS avg_sal,
       MAX(salary)              AS max_sal,
       COALESCE(SUM(salary), 0) AS total_or_zero
FROM employees
WHERE dept_id = 30;
```

| cnt | total | avg_sal | max_sal | total_or_zero |
|---|---|---|---|---|
| 0 | `NULL` | `NULL` | `NULL` | 0 |

COUNT는 0을 돌려주지만 SUM, AVG, MAX는 NULL을 돌려준다. 더할 값이 하나도 없으니 합계를 "모른다"고 답하는 셈이다.

::: warning 합계가 0이 아니라 NULL로 온다
"이번 달 매출 합계"를 구하는데 이번 달 주문이 아직 없으면 SUM은 NULL이다. 애플리케이션이 이 값을 숫자로 받으면 예상하지 못한 오류가 날 수 있다(예: Java에서 `Long` 값이 null인데 `long`으로 꺼내려 하면 NullPointerException이 난다). 합계를 숫자로 쓸 곳이라면 `COALESCE(SUM(amount), 0)`처럼 기본값을 준다.
:::

정리하면, COUNT(*)만 NULL이 든 행도 세고 나머지 집계 함수는 NULL을 빼고 계산한다. 행이 하나도 없으면 COUNT만 0이고 나머지는 NULL이다.

## 4. GROUP BY: 같은 값끼리 바구니에 담기

지금까지는 테이블 전체를 한 덩어리로 요약했다. "부서별 직원 수", "월별 매출"처럼 무엇별로 나눠 요약하려면 GROUP BY를 쓴다.

쉽게 말하면 GROUP BY는 같은 값끼리 바구니에 담는 일이다. `GROUP BY dept_id`라고 쓰면 dept_id가 10인 행은 10번 바구니에, 20인 행은 20번 바구니에 담는다. 그다음 바구니마다 집계 함수를 따로 계산해서 바구니 하나당 결과 한 행을 만든다.

![GROUP BY는 dept_id가 같은 행끼리 바구니에 담고 바구니마다 결과 한 행을 만든다](/images/study-database/07-group-by-baskets-light.png)
![GROUP BY는 dept_id가 같은 행끼리 바구니에 담고 바구니마다 결과 한 행을 만든다](/images/study-database/07-group-by-baskets-dark.png)

정확히 말하면 GROUP BY는 특정 컬럼의 값이 같은 행끼리 묶어 그룹을 만든다. 집계 함수는 각 그룹에 적용된다.

```sql
-- 부서별 직원 수와 평균 급여
SELECT
    dept_id,
    COUNT(*)      AS 직원수,
    AVG(salary)   AS 평균급여
FROM employees
GROUP BY dept_id;
```

| dept_id | 직원수 | 평균급여 |
|---|---|---|
| 10 | 3 | 5466666.6667 |
| 20 | 3 | 3350000.0000 |
| `NULL` | 1 | 4500000.0000 |

결과를 읽어 보자.

- 행 7개가 바구니 3개로 묶여 결과도 3행이다.
- 10번 바구니의 평균은 세 사람 급여 합계 16,400,000을 3으로 나눈 값이다.
- 20번 바구니는 직원수가 3인데 평균은 3,800,000과 2,900,000만 더해 2로 나눈 3,350,000이다. `COUNT(*)`는 강서아를 세지만 `AVG(salary)`는 강서아의 NULL을 뺀다(3절).
- 부서가 없는 윤시우는 `NULL` 바구니에 따로 담겼다. WHERE 조건에서 `NULL = NULL`은 참이 아니지만, GROUP BY는 NULL끼리를 같은 그룹으로 모은다.

여러 집계를 한 번에 붙일 수도 있다.

```sql
SELECT dept_id,
       COUNT(*)      AS 직원수,
       COUNT(salary) AS 급여있는직원수,
       SUM(salary)   AS 급여합계,
       AVG(salary)   AS 평균급여
FROM employees
GROUP BY dept_id
ORDER BY dept_id;
```

| dept_id | 직원수 | 급여있는직원수 | 급여합계 | 평균급여 |
|---|---|---|---|---|
| `NULL` | 1 | 1 | 4500000 | 4500000.0000 |
| 10 | 3 | 3 | 16400000 | 5466666.6667 |
| 20 | 3 | 2 | 6700000 | 3350000.0000 |

### 여러 컬럼으로 묶기

GROUP BY에 컬럼을 여러 개 쓰면 그 값의 조합이 같은 행끼리 묶인다. 1~2월 주문을 "월 + 고객" 조합으로 묶어 보자. `DATE_FORMAT(order_date, '%Y-%m')`은 날짜를 '2026-02' 같은 "연-월" 문자열로 바꾸는 MySQL 함수다(9절에서 다시 본다).

```sql
SELECT DATE_FORMAT(order_date, '%Y-%m') AS month,
       customer_id,
       COUNT(*)    AS order_cnt,
       SUM(amount) AS total_amount
FROM orders
WHERE order_date < '2026-03-01'
GROUP BY DATE_FORMAT(order_date, '%Y-%m'), customer_id
ORDER BY month, customer_id;
```

| month | customer_id | order_cnt | total_amount |
|---|---|---|---|
| 2026-01 | 101 | 1 | 30000.00 |
| 2026-01 | 102 | 1 | 50000.00 |
| 2026-02 | 101 | 2 | 80000.00 |
| 2026-02 | 103 | 1 | 40000.00 |

2월의 고객 101은 주문이 두 건(20,000원, 60,000원)이라 한 바구니에 담겨 80,000원이 됐다. 같은 고객 101이라도 1월 주문은 월이 달라서 다른 바구니다.

### GROUP BY 결과의 순서

앞의 첫 결과에서 `NULL` 바구니는 맨 뒤에 나왔는데, `ORDER BY dept_id`를 붙이자 맨 앞으로 왔다. GROUP BY는 결과 순서를 약속하지 않는다. MySQL 8.4 문서도 GROUP BY가 이제 결과를 몰래 정렬하지 않으니 순서가 필요하면 ORDER BY를 쓰라고 안내한다.

NULL이 정렬되는 자리도 DBMS마다 다르다. MySQL은 NULL을 가장 작은 값처럼 다뤄 오름차순에서 맨 앞에 두고, PostgreSQL은 가장 큰 값처럼 다뤄 맨 뒤에 둔다.

정리하면 GROUP BY는 같은 값끼리 바구니에 담고 바구니마다 결과 한 행을 만든다. NULL도 하나의 바구니가 되고, 결과 순서가 필요하면 ORDER BY를 따로 쓴다.

## 5. GROUP BY와 SELECT: 바구니마다 값이 하나여야 한다

GROUP BY를 쓰면 SELECT에 아무 컬럼이나 쓸 수 없다. 이 절은 왜 그런지, 무엇을 쓸 수 있는지, MySQL의 ONLY_FULL_GROUP_BY가 무엇인지를 본다.

GROUP BY 절에 없는 컬럼은 SELECT 절에서 집계 함수 없이 사용할 수 없다.

```sql
-- 오류: emp_name은 GROUP BY에 없고 집계 함수도 아님
SELECT dept_id, emp_name, COUNT(*)
FROM employees
GROUP BY dept_id;  -- 오류 발생
```

바구니 그림으로 생각하면 이유가 보인다. 결과는 바구니마다 한 행인데, 10번 바구니에는 이름이 세 개(김민준, 이서연, 박도윤) 들어 있다. 결과 한 칸에 세 이름 중 무엇을 적을지 정할 방법이 없다. 그래서 DBMS는 오류를 낸다.

```
-- MySQL 8.4
ERROR 1055 (42000): Expression #2 of SELECT list is not in GROUP BY clause and contains
nonaggregated column 'd04.employees.emp_name' which is not functionally dependent on
columns in GROUP BY clause; this is incompatible with sql_mode=only_full_group_by

-- PostgreSQL 18
ERROR:  column "employees.emp_name" must appear in the GROUP BY clause or be used in an aggregate function
```

SQLite는 오류 없이 실행하고 바구니마다 행 하나의 이름을 골라 보여 준다. 어떤 행을 고를지는 약속이 없으므로 이 결과에 기대면 안 된다.

GROUP BY를 쓸 때 SELECT에 쓸 수 있는 것은 세 가지다.

1. GROUP BY에 적은 컬럼(예: `dept_id`)
2. 집계 함수로 감싼 식(예: `COUNT(*)`, `MAX(emp_name)`)
3. GROUP BY 컬럼만으로 값이 하나로 정해지는 컬럼

세 번째를 함수 종속이라고 한다. 예를 들어 departments의 기본 키인 dept_id로 묶으면, 바구니마다 부서는 하나뿐이니 dept_name도 하나로 정해진다.

```sql
SELECT d.dept_id,
       d.dept_name,
       COUNT(*)        AS cnt_star,
       COUNT(e.emp_id) AS cnt_emp
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.dept_id
GROUP BY d.dept_id
ORDER BY d.dept_id;
```

| dept_id | dept_name | cnt_star | cnt_emp |
|---|---|---|---|
| 10 | 개발팀 | 3 | 3 |
| 20 | 영업팀 | 3 | 3 |
| 30 | 인사팀 | 1 | 0 |

GROUP BY에 `d.dept_name`이 없어도 MySQL 8.4와 PostgreSQL 18 모두 이 쿼리를 실행한다. dept_id가 기본 키라서 dept_name이 하나로 정해진다는 것을 알기 때문이다. 반대로 `GROUP BY d.dept_name`으로 묶고 `d.dept_id`를 SELECT에 쓰면 MySQL은 오류 1055를 낸다. dept_name에는 UNIQUE 제약이 없어서 같은 이름의 부서가 둘일 수도 있기 때문이다.

이 결과에는 COUNT의 함정도 하나 숨어 있다. 직원이 없는 인사팀도 LEFT JOIN 결과에는 직원 쪽 컬럼이 모두 NULL인 행 하나로 남는다. 그래서 `COUNT(*)`는 그 행을 세어 1이 되고, 직원 쪽 컬럼을 센 `COUNT(e.emp_id)`는 NULL을 빼고 0이 된다. "부서별 직원 수"를 구할 때는 `COUNT(e.emp_id)`가 맞다.

묶이지 않은 컬럼의 값이 꼭 필요하면 집계 함수로 감싼다.

```sql
SELECT dept_id,
       MAX(emp_name)                          AS 이름_최댓값,
       GROUP_CONCAT(emp_name ORDER BY emp_id) AS 이름_목록,
       COUNT(*)                               AS 직원수
FROM employees
GROUP BY dept_id
ORDER BY dept_id;
```

| dept_id | 이름_최댓값 | 이름_목록 | 직원수 |
|---|---|---|---|
| `NULL` | 윤시우 | 윤시우 | 1 |
| 10 | 이서연 | 김민준,이서연,박도윤 | 3 |
| 20 | 최지우 | 최지우,정하준,강서아 | 3 |

`MAX(emp_name)`은 가나다순으로 가장 뒤의 이름이다. `GROUP_CONCAT`은 바구니 안의 값을 쉼표로 이어 붙이는 MySQL 함수다. PostgreSQL에서는 `STRING_AGG(emp_name, ',' ORDER BY emp_id)`로 같은 결과를 얻는다.

### MySQL의 ONLY_FULL_GROUP_BY

MySQL은 이 규칙을 `sql_mode`라는 설정으로 켜고 끈다. sql_mode는 MySQL이 SQL을 얼마나 엄격하게 검사할지 정하는 설정 묶음이다. 그중 `ONLY_FULL_GROUP_BY`가 앞의 오류 1055를 내게 하는 항목이다. MySQL 5.7.5부터 기본으로 켜져 있고, MySQL 8.4의 기본값은 다음과 같다.

```
ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION
```

이 항목을 끄면 어떻게 될까? 지금 세션에서만 꺼서 오류가 났던 쿼리를 다시 실행해 보자.

```sql
SET SESSION sql_mode = REPLACE(@@sql_mode, 'ONLY_FULL_GROUP_BY', '');

SELECT dept_id, emp_name, COUNT(*)
FROM employees
GROUP BY dept_id;
```

| dept_id | emp_name | COUNT(*) |
|---|---|---|
| 10 | 김민준 | 3 |
| 20 | 최지우 | 3 |
| `NULL` | 윤시우 | 1 |

오류 없이 실행되고 바구니마다 이름 하나가 나왔다. 하지만 MySQL 문서는 이때 서버가 그룹 안에서 아무 값이나 고를 수 있으며, 고른 값은 결정적이지 않다고 밝힌다. 지금은 우연히 각 바구니의 첫 행이 나왔을 뿐이다. 데이터가 늘거나 실행 방식이 바뀌면 "개발팀, 이서연"이 나올 수도 있다. 이런 쿼리가 화면에 "부서 대표자"를 보여 주고 있었다면 언젠가 조용히 틀린 값을 보여 준다.

"그룹 안의 어느 값이든 상관없다"는 뜻이 분명할 때는 모드를 끄지 말고 `ANY_VALUE()`로 그 뜻을 드러낸다.

```sql
SELECT dept_id,
       ANY_VALUE(emp_name) AS 아무나,
       COUNT(*)            AS 직원수
FROM employees
GROUP BY dept_id
ORDER BY dept_id;
```

| dept_id | 아무나 | 직원수 |
|---|---|---|
| `NULL` | 윤시우 | 1 |
| 10 | 김민준 | 3 |
| 20 | 최지우 | 3 |

::: warning 오류가 난다고 ONLY_FULL_GROUP_BY를 끄지 않는다
MySQL 5.6 이하에서 쓰던 쿼리를 옮기면 오류 1055가 쏟아지는 경우가 많다. 서버 설정에서 이 모드를 빼면 당장은 조용해지지만, 결과가 우연에 맡겨진 쿼리를 그대로 두는 셈이다. 쿼리마다 원래 의도를 확인해서 GROUP BY에 컬럼을 더하거나, 집계 함수나 ANY_VALUE로 감싸거나, 그룹 결과를 원래 테이블과 다시 조인한다.
:::

정리하면 SELECT에는 바구니마다 값이 하나로 정해지는 것만 쓸 수 있다. MySQL은 ONLY_FULL_GROUP_BY로 이 규칙을 검사하고, 이 모드는 켜 둔다.

## 6. HAVING: 바구니를 거르기

부서별 직원 수를 구한 뒤 "직원이 3명 이상인 부서만" 보고 싶다고 하자. 이 조건은 개별 행이 아니라 바구니의 집계값(직원 수)에 걸려 있다. 이런 조건을 거는 곳이 HAVING이다.

HAVING은 그룹에 대한 조건을 지정한다. WHERE는 개별 행에 대한 조건, HAVING은 그룹에 대한 조건이다.

```sql
-- 직원이 3명 이상인 부서만 조회
SELECT dept_id, COUNT(*) AS 직원수
FROM employees
GROUP BY dept_id
HAVING COUNT(*) >= 3;
```

| dept_id | 직원수 |
|---|---|
| 10 | 3 |
| 20 | 3 |

바구니 3개 중 직원이 1명인 `NULL` 바구니가 빠졌다.

같은 조건을 WHERE에 쓰면 어떻게 될까?

```sql
SELECT dept_id, AVG(salary)
FROM employees
WHERE AVG(salary) > 5000000   -- 오류
GROUP BY dept_id;
```

```
-- MySQL 8.4
ERROR 1111 (HY000): Invalid use of group function

-- PostgreSQL 18
ERROR:  aggregate functions are not allowed in WHERE
```

WHERE는 행을 바구니에 담기 전에 한 행씩 검사한다. 그 시점에는 바구니가 없으니 바구니의 평균도 없다. 그래서 집계 함수 조건은 HAVING에만 쓸 수 있다.

### WHERE vs HAVING 비교

| 구분 | WHERE | HAVING |
|------|-------|--------|
| 적용 대상 | 개별 행 | 그룹 |
| 집계 함수 사용 | 불가 | 가능 |
| 실행 순서 | GROUP BY 이전 | GROUP BY 이후 |

둘을 함께 쓰는 경우가 많다. "3만 원 이상인 주문만 따져서, 그런 주문이 2건 이상인 고객"을 구해 보자.

```sql
SELECT customer_id,
       COUNT(*)    AS order_cnt,
       SUM(amount) AS total_amount
FROM orders
WHERE amount >= 30000
GROUP BY customer_id
HAVING COUNT(*) >= 2
ORDER BY customer_id;
```

| customer_id | order_cnt | total_amount |
|---|---|---|
| 101 | 4 | 205000.00 |
| 102 | 2 | 140000.00 |

처리 순서대로 읽으면 다음과 같다.

1. WHERE가 3만 원 미만인 주문 두 건(3번 20,000원, 7번 25,000원)을 먼저 뺀다.
2. 남은 8건을 고객별 바구니에 담는다. 101은 4건, 102는 2건, 103은 1건, 104는 1건이다.
3. HAVING이 주문이 2건 미만인 바구니(103, 104)를 뺀다.

고객 101의 전체 주문은 5건이지만, WHERE에서 20,000원짜리가 빠져 4건으로 셌다. WHERE가 바구니의 내용물 자체를 바꾼다는 점을 기억한다.

묶지 않아도 판단할 수 있는 조건은 어디에 써야 할까?

```sql
-- 1) WHERE로 먼저 거른다
SELECT dept_id, COUNT(*) AS 직원수 FROM employees WHERE dept_id = 10 GROUP BY dept_id;
-- 2) 묶은 뒤 HAVING으로 거른다
SELECT dept_id, COUNT(*) AS 직원수 FROM employees GROUP BY dept_id HAVING dept_id = 10;
```

두 쿼리 모두 결과는 `10 | 3` 한 행으로 같다. 그래도 WHERE에 쓰는 편이 낫다. 1번은 개발팀 3행만 묶고, 2번은 7행을 모두 바구니 3개에 담은 뒤 2개를 버린다. 행이 수백만 개라면 이 차이가 커진다. HAVING에는 집계값에 거는 조건만 쓴다고 기억하면 된다.

정리하면 WHERE는 바구니에 담기 전에 행을 거르고, HAVING은 바구니를 다 채운 뒤에 바구니를 거른다.

## 7. SQL 실행 순서

SQL은 쓰는 순서와 처리되는 순서가 다르다. 쓸 때는 SELECT가 맨 앞이지만, 처리는 FROM부터 시작한다. 이 순서를 알면 "왜 WHERE에서 집계 함수를 못 쓰나", "왜 별칭을 WHERE에서 못 쓰나" 같은 질문에 한 번에 답할 수 있다.

```
FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
```

```sql
SELECT dept_id, AVG(salary) AS avg_sal   -- 5. SELECT 컬럼 계산
FROM employees                            -- 1. 테이블 접근
WHERE salary > 3000000                    -- 2. 행 필터링
GROUP BY dept_id                          -- 3. 그룹화
HAVING AVG(salary) > 5000000             -- 4. 그룹 필터링
ORDER BY avg_sal DESC                     -- 6. 정렬
LIMIT 5;                                  -- 7. 행 수 제한
```

| dept_id | avg_sal |
|---|---|
| 10 | 5466666.6667 |

이 쿼리가 단계마다 어떻게 줄어드는지 따라가 보자.

![SQL 논리적 실행 순서: WHERE는 행을, HAVING은 그룹을 거른다](/images/study-database/07-execution-order-light.png)
![SQL 논리적 실행 순서: WHERE는 행을, HAVING은 그룹을 거른다](/images/study-database/07-execution-order-dark.png)

1. <strong>FROM</strong>: employees의 7행을 가져온다.
2. <strong>WHERE</strong> `salary > 3000000`: 7행 중 5행이 남는다. 정하준(2,900,000)은 조건이 거짓이라 빠진다. 강서아(NULL)는 `NULL > 3000000`이 참도 거짓도 아닌 "알 수 없음"이라 빠진다. WHERE는 조건이 참인 행만 남긴다.
3. <strong>GROUP BY</strong> `dept_id`: 5행이 바구니 3개가 된다.

   | dept_id | 담긴 직원 | AVG(salary) |
   |---|---|---|
   | 10 | 김민준, 이서연, 박도윤 | 5466666.6667 |
   | 20 | 최지우 | 3800000.0000 |
   | `NULL` | 윤시우 | 4500000.0000 |

4. <strong>HAVING</strong> `AVG(salary) > 5000000`: 평균이 500만 원을 넘는 10번 바구니만 남는다.
5. <strong>SELECT</strong>: 남은 바구니마다 `dept_id`와 `AVG(salary)`를 계산하고 `avg_sal`이라는 별칭을 붙인다.
6. <strong>ORDER BY</strong> `avg_sal DESC`: 평균이 큰 순서로 정렬한다. 별칭은 5단계에서 생겼으므로 여기서 쓸 수 있다.
7. <strong>LIMIT</strong> `5`: 앞에서 5행까지만 남긴다. 1행뿐이라 그대로다.

3단계의 20번 바구니 평균이 4절의 3,350,000이 아니라 3,800,000이라는 점을 눈여겨본다. WHERE가 정하준을 먼저 뺐기 때문에 최지우 혼자 남았다. WHERE는 그룹을 만들기 전에 재료를 고르는 단계다.

WHERE 절에서는 아직 그룹이 만들어지지 않았으므로 `AVG(salary)`와 같은 집계 함수를 사용할 수 없다.

### 별칭은 어디서 쓸 수 있나

같은 원리로, SELECT에서 붙인 별칭은 SELECT보다 먼저 처리되는 WHERE에서 쓸 수 없다.

```sql
SELECT emp_name, salary * 12 AS annual
FROM employees
WHERE annual > 60000000;   -- 오류
```

```
-- MySQL 8.4
ERROR 1054 (42S22): Unknown column 'annual' in 'where clause'
```

WHERE에는 별칭 대신 식을 그대로 쓴다.

```sql
SELECT emp_name, salary * 12 AS annual
FROM employees
WHERE salary * 12 > 60000000;
```

| emp_name | annual |
|---|---|
| 김민준 | 72000000 |
| 이서연 | 62400000 |
| 박도윤 | 62400000 |

GROUP BY와 HAVING에서 별칭을 쓸 수 있는지는 DBMS마다 다르다. 직접 실행해 확인한 결과는 다음과 같다.

| 별칭을 쓰는 곳 | 표준 SQL | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|---|
| WHERE | 안 된다 | 오류 | 오류 |
| GROUP BY | 안 된다 | 된다 | 된다 |
| HAVING | 안 된다 | 된다(예: `HAVING 직원수 >= 3`) | 오류(`column "직원수" does not exist`) |
| ORDER BY | 된다 | 된다 | 된다 |

SQLite는 WHERE에서도 별칭을 받아 주지만 표준이 아니다. 여러 DBMS에서 돌아야 하는 쿼리라면 WHERE와 HAVING에는 별칭 대신 식을 다시 쓴다.

::: info 논리적 순서와 실제 실행
이 순서는 "이 순서대로 처리한 것과 같은 결과가 나온다"는 논리적 순서다. DBMS 안의 옵티마이저(쿼리를 가장 빠르게 실행할 방법을 고르는 부분)는 결과가 같은 범위에서 실제 처리 방법을 바꿀 수 있다. 예를 들어 인덱스가 이미 정렬돼 있으면 ORDER BY의 정렬을 건너뛴다. 이 순서는 "어떤 이름을 어느 절에서 쓸 수 있나"를 판단하는 기준으로 쓴다. 실제 실행 방법은 [14장 실행 계획](/study/database/14-execution-plan)에서 다룬다.
:::

정리하면 SQL은 FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY, LIMIT 순서로 처리된다고 보면 된다. 어느 절에서 무엇을 쓸 수 있는지는 이 순서에서 그 이름이 이미 생겼는지로 판단한다.

## 8. GROUP BY와 DISTINCT

"주문한 고객 목록"처럼 중복 없는 값 목록만 필요할 때는 GROUP BY와 DISTINCT 둘 다 쓸 수 있다. 이 절은 둘이 언제 같고 언제 다른지 본다.

DISTINCT는 SELECT 결과에서 완전히 같은 행을 하나만 남기는 키워드다.

```sql
SELECT DISTINCT customer_id FROM orders ORDER BY customer_id;
SELECT customer_id FROM orders GROUP BY customer_id ORDER BY customer_id;
```

두 쿼리의 결과는 같다.

| customer_id |
|---|
| 101 |
| 102 |
| 103 |
| 104 |

MySQL 문서도 대부분의 경우 DISTINCT를 GROUP BY의 특별한 경우로 볼 수 있다고 설명한다. 실제로 옵티마이저가 둘을 같은 방식으로 처리하는 경우가 많다.

차이는 집계에 있다. 고객마다 주문 수와 합계를 구하는 일은 GROUP BY만 할 수 있다.

```sql
SELECT customer_id,
       COUNT(*)    AS order_cnt,
       SUM(amount) AS total_amount
FROM orders
GROUP BY customer_id
ORDER BY customer_id;
```

| customer_id | order_cnt | total_amount |
|---|---|---|
| 101 | 5 | 225000.00 |
| 102 | 2 | 140000.00 |
| 103 | 2 | 65000.00 |
| 104 | 1 | 60000.00 |

고객 "수"만 필요하다면 `COUNT(DISTINCT ...)`가 가장 짧다.

```sql
SELECT COUNT(*) AS order_cnt, COUNT(DISTINCT customer_id) AS customer_cnt
FROM orders;
```

| order_cnt | customer_cnt |
|---|---|
| 10 | 4 |

DISTINCT는 SELECT에 적은 컬럼 전체의 조합으로 중복을 판단한다. 개발팀 세 명의 (부서, 급여) 쌍을 중복 없이 뽑으면 이서연과 박도윤의 쌍이 같아서 2행이 된다.

```sql
SELECT DISTINCT dept_id, salary FROM employees WHERE dept_id = 10;
```

| dept_id | salary |
|---|---|
| 10 | 6000000 |
| 10 | 5200000 |

| 하고 싶은 일 | 쓸 것 |
|---|---|
| 중복 없는 값 목록 보기 | `SELECT DISTINCT 컬럼` (GROUP BY도 되지만 뜻이 덜 분명하다) |
| 중복 없는 값의 개수 세기 | `COUNT(DISTINCT 컬럼)` |
| 값마다 개수, 합계, 평균 구하기 | `GROUP BY 컬럼` + 집계 함수 |

정리하면 값 목록만 필요하면 DISTINCT와 GROUP BY는 같은 결과를 낸다. 값마다 무엇인가를 계산해야 하면 GROUP BY를 쓴다.

## 9. 실습 1: 월별 매출 합계

지금까지 배운 것을 모아 주문 테이블로 월별 매출 보고서를 만든다. 월마다 주문 건수, 매출 합계, 주문 평균 금액을 구한다.

```sql
SELECT
    DATE_FORMAT(order_date, '%Y-%m') AS month,
    COUNT(*)                          AS order_cnt,
    SUM(amount)                       AS total_amount,
    AVG(amount)                       AS avg_amount
FROM orders
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY month;
```

| month | order_cnt | total_amount | avg_amount |
|---|---|---|---|
| 2026-01 | 2 | 80000.00 | 40000.000000 |
| 2026-02 | 3 | 120000.00 | 40000.000000 |
| 2026-03 | 1 | 80000.00 | 80000.000000 |
| 2026-04 | 2 | 60000.00 | 30000.000000 |
| 2026-05 | 2 | 150000.00 | 75000.000000 |

줄 단위로 읽어 보자.

- `DATE_FORMAT(order_date, '%Y-%m')`은 2026-02-03 같은 날짜를 '2026-02'라는 문자열로 바꾼다. `%Y`는 네 자리 연도, `%m`은 두 자리 월이다. 같은 달의 주문은 모두 같은 문자열이 되므로 한 바구니에 담긴다.
- `GROUP BY`에 같은 식을 다시 썼다. MySQL은 `GROUP BY month`처럼 별칭도 받아 주지만, 식을 쓰면 다른 DBMS로 옮기기 쉽다.
- `COUNT(*)`, `SUM(amount)`, `AVG(amount)`는 바구니(월)마다 계산된다. 2월은 3건, 20,000 + 40,000 + 60,000 = 120,000원, 평균 40,000원이다.
- `ORDER BY month`는 SELECT의 별칭을 쓴다. ORDER BY는 SELECT 뒤에 처리되므로 쓸 수 있다.

`DATE_FORMAT`은 MySQL 함수다. 다른 DBMS에서는 이름이 다르다.

```sql
-- PostgreSQL
SELECT TO_CHAR(order_date, 'YYYY-MM') AS month, COUNT(*) AS order_cnt, SUM(amount) AS total_amount
FROM orders
GROUP BY TO_CHAR(order_date, 'YYYY-MM')
ORDER BY month;

-- SQLite
SELECT strftime('%Y-%m', order_date) AS month, COUNT(*) AS order_cnt, SUM(amount) AS total_amount
FROM orders
GROUP BY strftime('%Y-%m', order_date)
ORDER BY month;
```

이번에는 같은 보고서에 "그달에 주문한 고객 수"를 더해 보자. 주문 수와 고객 수는 다를 수 있다.

```sql
SELECT DATE_FORMAT(order_date, '%Y-%m') AS month,
       COUNT(*)                    AS order_cnt,
       COUNT(DISTINCT customer_id) AS customer_cnt
FROM orders
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY month;
```

| month | order_cnt | customer_cnt |
|---|---|---|
| 2026-01 | 2 | 2 |
| 2026-02 | 3 | 2 |
| 2026-03 | 1 | 1 |
| 2026-04 | 2 | 2 |
| 2026-05 | 2 | 2 |

2월은 주문이 3건이지만 고객 101이 두 번 주문해서 고객은 2명이다.

매출이 10만 원 이상인 달만 보려면 HAVING을 붙인다.

```sql
SELECT DATE_FORMAT(order_date, '%Y-%m') AS month,
       SUM(amount) AS total_amount
FROM orders
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
HAVING SUM(amount) >= 100000
ORDER BY month;
```

| month | total_amount |
|---|---|
| 2026-02 | 120000.00 |
| 2026-05 | 150000.00 |

::: tip 특정 기간만 집계할 때는 날짜 범위로 거른다
2월 매출만 구하려고 `WHERE DATE_FORMAT(order_date, '%Y-%m') = '2026-02'`처럼 쓰기 쉽다. 결과는 맞지만, 컬럼을 함수로 감싸면 order_date에 인덱스가 있어도 쓰지 못하고 모든 행을 검사하게 된다. 같은 조건을 범위로 쓰면 인덱스를 쓸 수 있다.

```sql
SELECT COUNT(*) AS order_cnt, SUM(amount) AS total_amount
FROM orders
WHERE order_date >= '2026-02-01' AND order_date < '2026-03-01';
```

결과는 `3 | 120000.00`이다. 이유는 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)에서 자세히 다룬다.
:::

월별 집계 결과를 놓고 "매출 순위는?", "3개월 이동 평균은?", "전월보다 몇 % 늘었나?"를 묻고 싶어질 것이다. 이 질문들은 월별 결과의 행끼리 비교해야 해서 GROUP BY만으로는 풀기 어렵다. 다음 장의 윈도우 함수로 실습 2~4에서 이어 간다.

## 10. 큰 테이블의 COUNT(*)는 왜 느린가 (심화)

::: info 처음 읽는다면
이 절은 수백만 행이 넘는 테이블에서 개수를 셀 때 필요한 세부다. 처음에는 건너뛰고 핵심 정리로 가도 된다.
:::

예제 테이블은 몇 행뿐이라 COUNT(*)가 바로 끝난다. 하지만 실무에서 수천만 행 테이블에 `SELECT COUNT(*) FROM orders`를 실행하면 몇 초씩 걸리기도 한다. MySQL 공식 문서에 나오는 InnoDB의 동작은 다음과 같다.

- InnoDB는 테이블의 행 수를 따로 저장해 두지 않는다. 여러 트랜잭션이 동시에 돌 때 트랜잭션마다 보이는 행 수가 다를 수 있기 때문이다. 그래서 COUNT(*)는 지금 트랜잭션에 보이는 행만 센다(이 구조는 [20장 락과 MVCC](/study/database/20-lock-mvcc)에서 다룬다).
- 행을 세려고 가장 작은 세컨더리 인덱스(보조 인덱스)를 처음부터 끝까지 훑는다. 세컨더리 인덱스가 없으면 클러스터드 인덱스, 곧 테이블 본문을 훑는다. 인덱스 구조는 [13장 인덱스의 구조](/study/database/13-index-structure)에서 다룬다.
- `COUNT(*)`와 `COUNT(1)`은 똑같이 처리되며 성능 차이가 없다.
- 옛 스토리지 엔진 MyISAM은 정확한 행 수를 저장해 두므로, 테이블 하나에서 WHERE 없이 다른 컬럼을 고르지 않는 `COUNT(*)`를 바로 돌려준다.

결국 InnoDB에서 개수 세기는 "행 수만큼 읽는 일"이다. 목록 화면마다 전체 개수를 보여 줘야 하거나 게시글마다 댓글 수를 보여 줘야 한다면, 매번 세지 말고 카운터 컬럼이나 요약 테이블에 미리 세어 두는 방법을 쓴다. 이 방법과 동시성 문제는 [DB 성능 최적화 6장](/study/db-optimization/06-denormalization)에서 다룬다.

::: tip 핵심 정리
- 집계 함수(COUNT/SUM/AVG/MIN/MAX)는 NULL을 무시한다. `COUNT(*)`만 NULL 포함이다.
- 조건에 맞는 행이 없으면 COUNT는 0, SUM·AVG·MIN·MAX는 NULL이다. 숫자가 필요하면 `COALESCE(SUM(...), 0)`으로 감싼다.
- GROUP BY는 같은 값끼리 바구니에 담고 바구니마다 결과 한 행을 만든다. NULL도 한 바구니가 되고, 결과 순서는 ORDER BY로 정한다.
- GROUP BY를 쓰면 SELECT에는 GROUP BY 컬럼, 집계 함수, 그 컬럼으로 값이 하나로 정해지는 컬럼만 쓴다. MySQL은 ONLY_FULL_GROUP_BY로 이를 검사한다.
- WHERE는 행 필터링(GROUP BY 전), HAVING은 그룹 필터링(GROUP BY 후)에 사용한다.
- SQL 실행 순서: FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT
:::

## 다음 챕터

- 다음: [8장 윈도우 함수: 행을 줄이지 않고 순위와 누계 구하기](/study/database/08-window-function)
