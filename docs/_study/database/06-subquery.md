---
title: "서브쿼리: 쿼리 안의 쿼리"
description: "스칼라 서브쿼리, 인라인 뷰, 중첩 서브쿼리, 상관 서브쿼리를 5장과 같은 예제로 익히고, EXISTS와 IN의 차이, NOT IN과 NULL 함정, JOIN과의 선택, CTE까지 다룬다."
date: 2026-04-14
tags: [데이터베이스, SQL, 서브쿼리, CTE]
prev: /study/database/05-join
next: /study/database/07-aggregation
---

# 서브쿼리: 쿼리 안의 쿼리

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 서브쿼리란 무엇이고, 어떤 종류가 있는가?
서브쿼리는 SQL 문 안에 괄호로 넣은 또 하나의 SELECT 문이다. 바깥 쿼리가 쓸 값, 목록, 임시 테이블을 만들어 준다.

들어가는 위치에 따라 셋으로 나눈다.

| 위치 | 이름 | 돌려주는 것 |
|---|---|---|
| SELECT 절 | 스칼라 서브쿼리 | 값 하나 (한 행, 한 컬럼) |
| FROM 절 | 인라인 뷰 | 임시 테이블처럼 쓰는 결과 |
| WHERE, HAVING 절 | 중첩 서브쿼리 | 조건에 쓸 값이나 목록 |

결과 모양에 따라 단일 행, 다중 행, 다중 컬럼 서브쿼리로 나누고, 바깥 쿼리의 컬럼을 참조하는지에 따라 상관 서브쿼리와 비상관 서브쿼리로 나눈다. 스칼라 서브쿼리는 결과가 없으면 NULL이 되고, 두 행 이상이면 MySQL과 PostgreSQL에서 오류가 난다. 인라인 뷰에는 MySQL에서 반드시 별칭을 붙여야 한다(PostgreSQL은 16부터 생략할 수 있다). 자세한 설명은 1절.
:::

::: details Q2. (기본) 단일 행 서브쿼리와 다중 행 서브쿼리는 어떻게 다르게 쓰는가?
단일 행 서브쿼리는 결과가 한 행이라 `=`, `>`, `<` 같은 비교 연산자로 비교하고, 다중 행 서브쿼리는 여러 행을 돌려주므로 IN, ANY, ALL, EXISTS로 비교한다.

여러 행이 나오는 서브쿼리를 `=`로 비교하면 MySQL은 `Subquery returns more than 1 row`(ERROR 1242), PostgreSQL은 `more than one row returned by a subquery used as an expression` 오류를 낸다. SQLite는 오류 없이 첫 행만 써서 틀린 결과를 조용히 낸다. 지금은 한 행이어도 데이터가 늘면 여러 행이 될 수 있는 조건이면 처음부터 IN을 쓴다.

| 연산자 | 뜻 |
|---|---|
| `IN (...)` | 목록 중 하나와 같다 |
| `> ANY (...)` | 목록 중 하나보다라도 크다 (대체로 최솟값보다 크다와 같다) |
| `> ALL (...)` | 목록의 모든 값보다 크다 (대체로 최댓값보다 크다와 같다) |

"대체로"인 이유는 결과가 비었거나 NULL이 섞일 때 MIN, MAX와 다르게 동작하기 때문이다. 예를 들어 `> ALL`은 빈 결과에 대해 참이지만 `> (SELECT MAX(...))`는 MAX가 NULL이 되어 행을 거른다. 자세한 설명은 5절.
:::

::: details Q3. (기본) 상관 서브쿼리란 무엇이고 왜 느릴 수 있는가?
상관 서브쿼리는 바깥 쿼리의 컬럼을 참조하는 서브쿼리다. 바깥 행마다 참조하는 값이 달라지므로 개념상 바깥 행마다 서브쿼리를 다시 실행한다.

```sql
SELECT e.emp_name, e.salary
FROM employees e
WHERE e.salary > (SELECT AVG(e2.salary)
                  FROM employees e2
                  WHERE e2.dept_id = e.dept_id);  -- 바깥 행의 e.dept_id를 참조
```

바깥 행이 10만 개면 서브쿼리도 10만 번 실행된다. 서브쿼리 안에서 인덱스를 못 쓰면 매번 테이블을 처음부터 읽어 "바깥 행 수 × 안쪽 행 수"만큼 일한다. 옵티마이저가 IN, EXISTS 같은 서브쿼리는 조인으로 바꿔 주지만, 위처럼 집계(AVG)가 들어간 상관 서브쿼리는 MySQL 8.4와 PostgreSQL 18 모두 행마다 실행하는 계획으로 남았다(실행 계획에 각각 `dependent`, `SubPlan`으로 나온다). 이럴 때는 부서별 평균을 인라인 뷰로 한 번만 계산해 JOIN하거나 윈도우 함수를 쓴다. 자세한 설명은 6절, 변환 사례는 [DB 성능 최적화 4장](/study/db-optimization/04-query-refactoring).

면접 팁: "느리다"에서 멈추지 말고, 실행 계획으로 행마다 실행되는지 확인하는 법과 JOIN으로 바꾸는 법까지 말하면 좋다.
:::

::: details Q4. (기본) EXISTS와 IN의 차이는?
IN은 서브쿼리가 돌려준 값 목록에 바깥 값이 들어 있는지 비교하고, EXISTS는 조건을 만족하는 행이 하나라도 있는지만 확인한다.

| 구분 | IN | EXISTS |
|---|---|---|
| 보는 것 | 값 (목록과 비교) | 행이 있는지 (값은 안 본다) |
| 흔한 모양 | 비상관 서브쿼리 | 바깥 컬럼을 참조하는 상관 서브쿼리 |
| 결과 | 참, 거짓, UNKNOWN | 참, 거짓 (UNKNOWN 없음) |
| 부정형의 NULL | NOT IN은 목록에 NULL이 있으면 0행 | NOT EXISTS는 영향 없음 |

EXISTS는 행이 있는지만 보므로 서브쿼리의 SELECT 목록은 의미가 없어 관례로 `SELECT 1`이라고 쓰고, 짝을 하나 찾는 순간 멈춘다. 예전에는 "서브쿼리 결과가 작으면 IN, 크면 EXISTS"라는 경험칙이 있었다. 지금은 MySQL(EXISTS는 8.0.16부터)과 PostgreSQL이 둘 다 세미 조인으로 바꿔 같은 실행 계획을 만드는 경우가 많다. 이 장의 예제도 MySQL 8.4에서는 둘 다 `Hash semijoin`, PostgreSQL 18에서는 둘 다 `Hash Right Semi Join`으로 실행되었다. 성능은 경험칙보다 실행 계획으로 판단한다. 자세한 설명은 7절.
:::

::: details Q5. (기본) NOT IN의 서브쿼리 결과에 NULL이 섞이면 어떻게 되는가?
결과가 항상 0행이 된다.

`x NOT IN (10, 20, NULL)`은 `x <> 10 AND x <> 20 AND x <> NULL`과 같다. NULL과의 비교는 참도 거짓도 아닌 UNKNOWN이므로, 다른 비교가 모두 참이어도 전체가 참이 될 수 없다. WHERE는 참인 행만 남기므로 어떤 행도 통과하지 못한다.

예를 들어 "직원이 없는 부서"를 `WHERE dept_id NOT IN (SELECT dept_id FROM employees)`로 찾으면, 부서가 NULL인 직원이 한 명만 있어도 0행이 나온다. 고치는 방법은 둘이다.

- NOT EXISTS로 바꾼다. EXISTS는 행이 있는지만 보므로 NULL의 영향을 받지 않는다.
- 서브쿼리에 `WHERE dept_id IS NOT NULL`을 붙여 NULL을 빼고 비교한다.

성능 면에서도 NOT EXISTS가 낫다. NOT EXISTS는 MySQL 8.4와 PostgreSQL 18 모두 안티 조인으로 실행됐다. 반면 NOT IN은 MySQL에서 비교하는 컬럼이 NULL을 허용하면 안티 조인으로 바뀌지 않았고, PostgreSQL 18은 NOT NULL 컬럼이어도 바꾸지 않았다. 자세한 설명은 8절과 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used).

면접 팁: 3값 논리(TRUE, FALSE, UNKNOWN)로 이유를 설명하고 NOT EXISTS 대안을 함께 말하는 것이 모범 답이다.
:::

::: details Q6. (심화) 서브쿼리와 JOIN 중 무엇을 써야 하는가?
결과의 뜻에 맞는 쪽을 쓰고, 성능은 실행 계획으로 판단한다.

- 두 테이블의 컬럼을 함께 보여 줘야 하면 JOIN을 쓴다.
- 다른 테이블에 짝이 있는지(또는 없는지)만 보면 EXISTS, IN(또는 NOT EXISTS)이 뜻에 맞다. JOIN은 1:N에서 바깥 행을 짝 수만큼 반복해 DISTINCT가 필요해지지만, 세미 조인은 바깥 행을 한 번만 낸다.

성능 차이는 옵티마이저의 변환 덕분에 많이 줄었다. IN과 EXISTS는 세미 조인으로, NOT EXISTS는 안티 조인으로, FROM 절의 인라인 뷰는 바깥 쿼리에 합쳐(merge) 실행되는 경우가 많다. "서브쿼리는 느리니 JOIN으로 바꿔라"는 말은 MySQL 5.5까지 IN 서브쿼리를 바깥 행마다 실행하던 시절에 퍼졌고, 5.6부터 세미 조인 최적화가 들어갔다. 그래도 바뀌지 않는 경우가 남는다. SELECT 절의 상관 스칼라 서브쿼리, 집계가 들어간 상관 서브쿼리, NULL을 허용하는 컬럼의 NOT IN이 대표적이다. 이럴 때 집계를 인라인 뷰로 한 번만 계산해 JOIN하면 빨라질 수 있다. 자세한 설명은 9절, 변환 사례는 [DB 성능 최적화 4장](/study/db-optimization/04-query-refactoring).
:::

::: details Q7. (심화) CTE(WITH 절)는 무엇이고 서브쿼리와 무엇이 다른가?
CTE는 쿼리 앞의 WITH 절에서 서브쿼리에 이름을 붙여 두고, 본문에서 테이블처럼 쓰는 문법이다.

```sql
WITH dept_avg AS (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
)
SELECT * FROM dept_avg WHERE avg_salary > 5000000;
```

인라인 뷰와 하는 일은 같지만 세 가지가 다르다. (1) 위에서 아래로 읽혀 겹겹이 싸인 괄호보다 읽기 쉽다. (2) 같은 결과를 한 쿼리 안에서 여러 번 참조할 수 있다. (3) WITH RECURSIVE로 조직도 같은 계층 구조를 끝까지 따라갈 수 있다.

성능은 DBMS와 버전에 따라 다르다. PostgreSQL은 12부터 한 번만 참조하는 CTE를 바깥 쿼리에 합쳐 함께 최적화하고, 여러 번 참조하면 한 번만 계산해 둔다(MATERIALIZED, NOT MATERIALIZED로 직접 정할 수도 있다). 11까지는 CTE를 항상 먼저 따로 계산해서 바깥 조건이 CTE 안으로 들어가지 못하는 "최적화 울타리"였다. MySQL은 8.0부터 CTE를 지원하고, 인라인 뷰처럼 바깥 쿼리에 합치거나 임시 테이블로 만든다. CTE는 그 쿼리 안에서만 살고, 뷰([9장](/study/database/09-db-objects))는 데이터베이스에 저장된다. 자세한 설명은 10절.
:::

::: info 학습 목표
- 서브쿼리를 위치(SELECT, FROM, WHERE)와 결과 모양(단일 행, 다중 행)으로 나눠 설명하고 직접 쓸 수 있다.
- 상관 서브쿼리가 바깥 행마다 다시 계산된다는 것을 알고, 느려지는 경우와 고치는 방법을 말할 수 있다.
- EXISTS와 IN의 차이, NOT IN에 NULL이 섞일 때의 함정을 설명하고 NOT EXISTS로 고칠 수 있다.
- 같은 문제를 서브쿼리와 JOIN으로 각각 써 보고, 결과와 실행 계획을 비교해 고를 수 있다.
- WITH 절(CTE)로 서브쿼리에 이름을 붙여 쓸 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [5장 JOIN](/study/database/05-join)(예제 테이블, LEFT JOIN, 1:N JOIN), [4장 SQL 기초](/study/database/04-sql-basics)(WHERE, NULL)
- 이 장에서 처음 나오는 말
  - 서브쿼리: SQL 문 안에 괄호로 넣은 또 하나의 SELECT 문이다.
  - 바깥 쿼리: 서브쿼리를 품고 있는 쿼리다. 메인 쿼리라고도 한다.
  - 상관 서브쿼리: 바깥 쿼리의 컬럼을 참조해서, 바깥 행마다 결과가 달라지는 서브쿼리다.
  - 세미 조인: 짝이 있는지만 확인하고 바깥 행을 한 번만 내보내는 조인이다. IN과 EXISTS가 이렇게 실행된다.
  - CTE: WITH 절에서 이름을 붙여 둔 임시 결과다.
:::

"우리 회사 평균보다 월급을 많이 받는 사람은 누구인가?"에 답하려면 먼저 "평균은 얼마인가?"를 알아야 한다. 사람이라면 평균을 계산해 메모지에 적어 두고, 그 숫자로 명단을 거른다. SQL에서는 메모지 대신 안쪽 질문을 괄호에 넣어 바깥 질문 안에 그대로 쓴다. 이렇게 쿼리 안에 들어간 쿼리가 서브쿼리다.

## 1. 서브쿼리란

이 절은 서브쿼리가 무엇이고, 어디에 넣을 수 있으며, 어떤 순서로 실행되는지 큰 그림을 잡는다.

### 왜 필요한가

평균보다 많이 받는 직원을 찾으려고 `WHERE salary > AVG(salary)`라고 쓰면 오류가 난다. WHERE는 행을 하나씩 거르는 단계라서, 여러 행을 모아 계산하는 AVG 같은 집계 함수를 쓸 수 없기 때문이다. 실제로 SQLite는 `misuse of aggregate function AVG()`, MySQL 8.4는 `ERROR 1111 (HY000): Invalid use of group function`, PostgreSQL 18은 `aggregate functions are not allowed in WHERE` 오류를 낸다.

평균을 먼저 구하고, 그 값을 조건에 써야 한다. 두 단계를 한 쿼리 안에 담는 방법이 서브쿼리다.

### 정의와 종류

<strong>서브쿼리(Subquery)</strong>는 다른 SQL 문 내부에 포함된 SELECT 문이다. 항상 괄호로 감싼다. 서브쿼리를 품은 쪽을 바깥 쿼리(메인 쿼리)라고 한다. 사용 위치에 따라 세 가지로 나뉜다.

![서브쿼리가 들어가는 세 자리: SELECT 절의 스칼라 서브쿼리, FROM 절의 인라인 뷰, WHERE 절의 중첩 서브쿼리](/images/study-database/06-subquery-positions-light.png)
![서브쿼리가 들어가는 세 자리: SELECT 절의 스칼라 서브쿼리, FROM 절의 인라인 뷰, WHERE 절의 중첩 서브쿼리](/images/study-database/06-subquery-positions-dark.png)

서브쿼리는 세 가지 기준으로 나눠 부른다. 같은 서브쿼리가 여러 이름을 동시에 가질 수 있다. 예를 들어 3절의 서브쿼리는 "스칼라 서브쿼리"이면서 "상관 서브쿼리"다.

| 기준 | 종류 | 설명 | 이 장의 절 |
|---|---|---|---|
| 위치 | 스칼라 서브쿼리 | SELECT 절에서 값 하나를 만든다 | 3절 |
| 위치 | 인라인 뷰 | FROM 절에서 임시 테이블 역할을 한다 | 4절 |
| 위치 | 중첩 서브쿼리 | WHERE, HAVING 절에서 조건 값이나 목록을 만든다 | 5절 |
| 결과 모양 | 단일 행 / 다중 행 / 다중 컬럼 | 한 행, 여러 행, 여러 컬럼을 돌려준다 | 5절 |
| 바깥 참조 | 비상관 / 상관 | 바깥 쿼리의 컬럼을 참조하지 않는다 / 참조한다 | 6절 |

### 실행 순서

서브쿼리가 언제 실행되는지는 바깥 쿼리를 참조하는지에 따라 다르다. 아래는 결과의 뜻을 설명하는 논리적인 순서이고, 실제 실행 방법은 옵티마이저가 바꿀 수 있다(9절).

- 비상관 서브쿼리: 서브쿼리가 먼저 한 번 실행되고, 그 결과(값이나 목록)를 바깥 쿼리가 쓴다. 평균 급여처럼 바깥 행과 상관없이 정해지는 값이다.
- 상관 서브쿼리: 바깥 쿼리의 행마다 서브쿼리가 그 행의 값을 받아 다시 실행된다. "그 직원이 속한 부서의 평균"처럼 행마다 답이 다른 값이다.

서브쿼리는 SELECT 문 말고도 INSERT, UPDATE, DELETE 안에 넣을 수 있다. 예를 들어 `UPDATE employees SET salary = salary * 1.1 WHERE dept_id IN (SELECT dept_id FROM departments WHERE location = '서울');`은 서울에 있는 부서의 직원만 급여를 10% 올린다.

## 2. 예제 테이블 다시 보기

이 장도 [5장](/study/database/05-join)과 같은 직원, 부서 테이블을 쓴다. 이번에는 salary(월 급여)와 manager_id가 중요하다.

`employees` 테이블(직원):

| emp_id | emp_name | dept_id | salary | manager_id |
|--------|----------|---------|--------|------------|
| 1 | 김철수 | 10 | 6000000 | NULL |
| 2 | 이영희 | 20 | 5500000 | 1 |
| 3 | 박민준 | 30 | 4800000 | 1 |
| 4 | 최지아 | NULL | 4200000 | 2 |
| 5 | 정다은 | 10 | 4500000 | 1 |

`departments` 테이블(부서):

| dept_id | dept_name | location |
|---------|-----------|----------|
| 10 | 개발팀 | 서울 |
| 20 | 기획팀 | 서울 |
| 40 | 운영팀 | 부산 |

5장에서 본 특징이 이 장에서도 결과를 가른다.

- 박민준의 dept_id 30은 부서 테이블에 없다.
- 최지아의 dept_id는 NULL이다. 8절의 NOT IN 함정을 일으키는 행이다.
- 운영팀(40)에는 직원이 없다.
- 개발팀(10)에는 직원이 두 명(김철수 6,000,000원, 정다은 4,500,000원)이라 부서 평균이 5,250,000원이다.

::: details 직접 실행해 보기: 테이블을 만들고 데이터 넣기
5장 2절과 같은 스크립트다. SQLite, MySQL, PostgreSQL에서 그대로 실행된다. 박민준의 30번 부서를 넣으려고 외래 키는 일부러 걸지 않았다.

```sql
CREATE TABLE departments (
    dept_id   INT PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL,
    location  VARCHAR(100)
);

CREATE TABLE employees (
    emp_id     INT PRIMARY KEY,
    emp_name   VARCHAR(50) NOT NULL,
    dept_id    INT,
    salary     DECIMAL(10, 2),
    manager_id INT
);

INSERT INTO departments (dept_id, dept_name, location) VALUES
    (10, '개발팀', '서울'),
    (20, '기획팀', '서울'),
    (40, '운영팀', '부산');

INSERT INTO employees (emp_id, emp_name, dept_id, salary, manager_id) VALUES
    (1, '김철수', 10,   6000000, NULL),
    (2, '이영희', 20,   5500000, 1),
    (3, '박민준', 30,   4800000, 1),
    (4, '최지아', NULL, 4200000, 2),
    (5, '정다은', 10,   4500000, 1);
```
:::

::: info 결과 표를 읽는 법
- 결과 표는 모두 SQLite 3.43에서 실제로 실행해 얻었다. SQLite가 지원하지 않는 문법(ANY, ALL)과 DBMS별 동작은 MySQL 8.4, PostgreSQL 18에서 실행했다고 밝힌다.
- ORDER BY가 없으면 결과 순서는 DBMS가 정하므로, 다른 DBMS에서는 순서가 다를 수 있다.
- 평균(AVG) 같은 숫자는 SQLite 출력 그대로다(5250000.0). MySQL은 5250000.000000, PostgreSQL은 5250000.000000000000처럼 소수 자리를 더 붙여 보여 준다. 값은 같다.
:::

## 3. 스칼라 서브쿼리 (SELECT 절)

직원 목록에 부서 이름 한 칸을 덧붙이고 싶다. 5장에서는 JOIN으로 했다. 이 절은 값 하나를 가져오는 서브쿼리로 같은 일을 하는 방법을 본다.

스칼라 서브쿼리는 SELECT 절에 사용하며, 반드시 단일 행 단일 열을 반환해야 한다. "스칼라(scalar)"는 값 하나라는 뜻이다. 결과가 표의 한 칸에 들어가야 하므로 값이 하나여야 한다. 정확히는 "많아야 한 행"이다. 0행이면 NULL이 되고, 두 행 이상이면 문제가 된다(아래에서 본다).

```sql
SELECT
    emp_name,
    dept_id,
    (SELECT dept_name
     FROM departments
     WHERE dept_id = e.dept_id) AS dept_name
FROM employees e;
```

- 바깥 쿼리는 employees를 e라는 이름으로 한 행씩 읽는다.
- 괄호 안의 서브쿼리는 그 행의 `e.dept_id`와 같은 번호의 부서 이름을 찾는다. 바깥 행의 값을 참조하므로 상관 서브쿼리다(6절).
- 찾은 값 하나가 결과의 dept_name 칸이 된다.

결과:

| emp_name | dept_id | dept_name |
|----------|---------|-----------|
| 김철수 | 10 | 개발팀 |
| 이영희 | 20 | 기획팀 |
| 박민준 | 30 | NULL |
| 최지아 | NULL | NULL |
| 정다은 | 10 | 개발팀 |

박민준은 30번 부서가 없어서, 최지아는 `dept_id = NULL`이 참이 될 수 없어서 서브쿼리 결과가 0행이다. 스칼라 서브쿼리는 결과가 0행이면 NULL이 된다. 그래서 dept_name 칸은 5장의 LEFT JOIN 결과와 같다.

### 결과가 두 행 이상이면

스칼라 서브쿼리가 두 행 이상을 돌려주면 한 칸에 넣을 수 없다. 아래 서브쿼리는 서울에 있는 부서(개발팀, 기획팀) 두 행을 돌려준다.

```sql
SELECT emp_name,
       (SELECT dept_name FROM departments WHERE location = '서울') AS x
FROM employees;
```

DBMS마다 대응이 다르다.

| DBMS | 동작 |
|---|---|
| MySQL 8.4 | `ERROR 1242 (21000): Subquery returns more than 1 row` |
| PostgreSQL 18 | `ERROR: more than one row returned by a subquery used as an expression` |
| SQLite 3.43 | 오류 없이 첫 행(개발팀)을 모든 직원에게 붙인다 |

SQLite처럼 조용히 넘어가는 DBMS도 있으므로, 스칼라 서브쿼리의 WHERE는 기본 키처럼 한 행만 고르는 조건으로 쓴다.

### 성능

행마다 서브쿼리가 실행되므로 데이터가 많을 때는 성능 주의가 필요하다. 직원이 10만 명이면 부서 이름을 찾는 서브쿼리도 개념상 10만 번 실행된다. departments.dept_id처럼 기본 키로 찾으면 한 번이 매우 짧아 견딜 만하지만, 서브쿼리 안에서 집계를 하거나 인덱스 없는 컬럼으로 찾으면 금방 느려진다. 같은 결과를 LEFT JOIN으로 쓸 수 있으면 JOIN이 옵티마이저에게 선택지를 더 준다(9절).

## 4. 인라인 뷰 (FROM 절)

부서별 평균 급여 가운데 500만 원을 넘는 부서만 보고 싶다. 평균은 여러 행을 묶어 계산한 값이라 WHERE에 바로 쓸 수 없다(1절). 먼저 "부서별 평균 표"를 만들고, 그 표를 거르면 된다. 이 절은 그 임시 표를 만드는 방법을 본다.

인라인 뷰는 FROM 절에 서브쿼리를 사용해 임시 테이블처럼 활용한다. 쿼리 안(inline)에 둔 뷰(view, 저장된 SELECT)라는 뜻이다. MySQL 문서는 같은 것을 파생 테이블(derived table)이라고 부른다.

먼저 안쪽 쿼리만 실행해 보자. `GROUP BY dept_id`는 dept_id가 같은 행끼리 묶고, `AVG(salary)`는 묶음마다 급여 평균을 낸다. GROUP BY와 집계 함수는 [7장](/study/database/07-aggregation)에서 자세히 다룬다.

```sql
SELECT dept_id, AVG(salary) AS avg_salary
FROM employees
GROUP BY dept_id;
```

| dept_id | avg_salary |
|---------|------------|
| NULL | 4200000.0 |
| 10 | 5250000.0 |
| 20 | 5500000.0 |
| 30 | 4800000.0 |

dept_id가 NULL인 최지아도 NULL이라는 묶음 하나를 이룬다. 이 결과를 FROM 절에 넣고 테이블처럼 거른다.

```sql
SELECT sub.dept_id, sub.avg_salary
FROM (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
) sub
WHERE sub.avg_salary > 5000000;
```

결과:

| dept_id | avg_salary |
|---------|------------|
| 10 | 5250000.0 |
| 20 | 5500000.0 |

- 괄호 안의 결과(4행)가 sub라는 이름의 임시 테이블이 된다.
- 바깥 쿼리는 sub를 보통 테이블처럼 읽고, 평균이 5,000,000원을 넘는 행만 남긴다.
- 안쪽에서 만든 별칭 avg_salary를 바깥 WHERE에서 컬럼 이름으로 쓸 수 있다. 같은 쿼리 단계 안에서는 SELECT의 별칭을 WHERE에 쓸 수 없지만([4장](/study/database/04-sql-basics)), 인라인 뷰의 결과는 바깥 쿼리에게 이미 만들어진 테이블이기 때문이다.

### 별칭은 붙여야 하나

MySQL에서는 인라인 뷰에 반드시 별칭(alias)을 붙여야 한다. 다른 DBMS는 규칙이 다르다.

| DBMS | 별칭 없는 인라인 뷰 |
|---|---|
| MySQL 8.4 | `ERROR 1248 (42000): Every derived table must have its own alias` |
| PostgreSQL 16 이후 | 허용 (15까지는 오류) |
| SQLite 3.43 | 허용 |

어디서나 동작하고 읽기도 쉬우니 항상 별칭을 붙인다.

::: info 인라인 뷰, 뷰, LATERAL
- 인라인 뷰는 그 쿼리 안에서만 산다. 같은 SELECT를 여러 쿼리에서 쓰려면 데이터베이스에 이름을 붙여 저장하는 뷰(VIEW)를 만든다([9장](/study/database/09-db-objects)).
- 이 예는 7장에서 배울 HAVING으로도 풀 수 있다(`GROUP BY dept_id HAVING AVG(salary) > 5000000`).
- 인라인 뷰는 보통 같은 FROM 절의 다른 테이블 컬럼을 참조할 수 없다. 앞에 LATERAL을 붙이면 참조할 수 있어서 "부서마다 급여 상위 N명"처럼 행마다 다른 서브쿼리를 FROM 절에서 돌릴 수 있다(PostgreSQL, MySQL 8.0.14부터). 사용법과 성능 비교는 [DB 성능 최적화 4장](/study/db-optimization/04-query-refactoring)과 [Lateral Join 글](/posts/database/2025-04-20-leteraljoin)에서 다룬다.
:::

## 5. 중첩 서브쿼리 (WHERE 절)

이 장 도입의 질문 "평균보다 많이 받는 직원은?"을 드디어 풀어 본다. 중첩 서브쿼리는 WHERE 절에 사용해 조건을 동적으로 지정한다. 가장 많이 사용하는 형태이다. 조건의 기준값을 쿼리를 실행할 때 계산하므로 "동적"이라고 한다.

```sql
-- 평균 급여보다 많이 받는 직원 조회
SELECT emp_name, salary
FROM employees
WHERE salary > (SELECT AVG(salary) FROM employees);
```

1. 괄호 안의 서브쿼리가 먼저 전체 평균을 구한다. 5명의 급여 합 25,000,000원을 5로 나눈 5000000.0이다.
2. 바깥 쿼리는 `WHERE salary > 5000000`처럼 동작한다.

결과:

| emp_name | salary |
|----------|--------|
| 김철수 | 6000000 |
| 이영희 | 5500000 |

이 서브쿼리는 바깥 행을 참조하지 않는 비상관 서브쿼리라서 한 번만 실행된다. 결과도 한 행(평균값 하나)이라 단일 행 서브쿼리다.

### 단일 행 서브쿼리

결과가 한 행인 서브쿼리는 `=`, `<>`, `>`, `>=`, `<`, `<=` 같은 비교 연산자와 함께 쓴다. 기획팀 직원을 부서 이름으로 찾아보자.

```sql
SELECT emp_name
FROM employees
WHERE dept_id = (SELECT dept_id FROM departments WHERE dept_name = '기획팀');
```

| emp_name |
|----------|
| 이영희 |

서브쿼리가 20 하나를 돌려주므로 `WHERE dept_id = 20`과 같다. 조건을 `location = '서울'`로 바꾸면 서브쿼리가 10과 20 두 행을 돌려준다. 그러면 MySQL 8.4는 `ERROR 1242 (21000): Subquery returns more than 1 row`, PostgreSQL 18은 `more than one row returned by a subquery used as an expression` 오류를 낸다. SQLite는 오류 없이 첫 행(10)만 써서 김철수와 정다은만 돌려주는데, 서울 부서 직원인 이영희가 빠진 틀린 결과다.

### 다중 행 서브쿼리: IN, ANY, ALL

결과가 여러 행이면 목록과 비교하는 연산자를 쓴다. 가장 흔한 것은 IN이다. 서울에 있는 부서의 직원을 찾아보자.

```sql
SELECT emp_name, dept_id
FROM employees
WHERE dept_id IN (SELECT dept_id FROM departments WHERE location = '서울');
```

| emp_name | dept_id |
|----------|---------|
| 김철수 | 10 |
| 이영희 | 20 |
| 정다은 | 10 |

서브쿼리가 (10, 20)을 돌려주고, IN은 dept_id가 목록의 값 중 하나와 같으면 참이다.

ANY와 ALL은 비교 연산자와 함께 쓴다. `> ANY`는 "목록의 값 중 하나보다라도 크면 참", `< ALL`은 "목록의 모든 값보다 작으면 참"이다. 개발팀 급여 목록(6,000,000, 4,500,000)과 비교해 보자. SQLite는 ANY와 ALL을 지원하지 않으므로 아래 결과는 MySQL 8.4와 PostgreSQL 18에서 실행했다(두 DBMS의 결과가 같다).

```sql
-- 개발팀의 누군가보다 급여가 많은 직원
SELECT emp_name, salary
FROM employees
WHERE salary > ANY (SELECT salary FROM employees WHERE dept_id = 10);
```

| emp_name | salary |
|----------|--------|
| 김철수 | 6000000.00 |
| 이영희 | 5500000.00 |
| 박민준 | 4800000.00 |

```sql
-- 개발팀의 모든 직원보다 급여가 적은 직원
SELECT emp_name, salary
FROM employees
WHERE salary < ALL (SELECT salary FROM employees WHERE dept_id = 10);
```

| emp_name | salary |
|----------|--------|
| 최지아 | 4200000.00 |

`> ANY`는 결국 "개발팀 최저 급여(4,500,000)보다 크다"이고, `< ALL`은 "개발팀 최저 급여보다 작다"다. 정리하면 다음과 같다.

| 연산자 | 같은 뜻 | 예의 기준값 |
|---|---|---|
| `= ANY` | `IN` | 목록 중 하나와 같다 |
| `> ANY` | 최솟값보다 크다 | 4,500,000 초과 |
| `< ANY` | 최댓값보다 작다 | 6,000,000 미만 |
| `> ALL` | 최댓값보다 크다 | 6,000,000 초과 |
| `< ALL` | 최솟값보다 작다 | 4,500,000 미만 |
| `<> ALL` | `NOT IN` | 목록의 어떤 값과도 다르다 |

::: warning ALL과 MIN, MAX가 달라지는 경우 (심화)
서브쿼리 결과가 비어 있으면 `> ALL`은 참이다("모든 값보다 크다"를 어기는 값이 없으므로). 실제로 직원이 없는 운영팀(40)의 급여 목록으로 `salary > ALL (...)`을 실행하면 MySQL 8.4와 PostgreSQL 18 모두 직원 5명을 다 돌려준다. 반면 `salary > (SELECT MAX(salary) ... WHERE dept_id = 40)`은 MAX가 NULL이 되어 0행이다. 목록에 NULL이 섞여도 다르다. PostgreSQL 18에서 1과 NULL을 돌려주는 서브쿼리와 비교하면 `5 > ALL (서브쿼리)`는 NULL(UNKNOWN)이지만, 같은 서브쿼리의 MAX와 비교한 `5 > (SELECT MAX(...))`는 참이다. MAX는 NULL을 빼고 계산하기 때문이다. `<> ALL`이 곧 NOT IN이므로, 8절의 NOT IN 함정도 같은 원리다.
:::

### 다중 컬럼 서브쿼리

서브쿼리가 컬럼 여러 개를 돌려주면, 바깥에서도 컬럼을 괄호로 묶어 한꺼번에 비교한다. "부서별 최고 급여를 받는 직원"을 찾아보자.

```sql
SELECT emp_name, dept_id, salary
FROM employees
WHERE (dept_id, salary) IN (
    SELECT dept_id, MAX(salary)
    FROM employees
    GROUP BY dept_id
);
```

| emp_name | dept_id | salary |
|----------|---------|--------|
| 김철수 | 10 | 6000000 |
| 이영희 | 20 | 5500000 |
| 박민준 | 30 | 4800000 |

서브쿼리는 (부서, 그 부서의 최고 급여) 쌍의 목록을 만들고, 바깥 쿼리는 자기 (부서, 급여) 쌍이 그 목록에 있는 직원만 남긴다. MySQL 8.4, PostgreSQL 18, SQLite에서 같은 결과가 나왔다. 최지아가 빠진 이유는 11절 실습 3에서 본다.

## 6. 상관 서브쿼리: 바깥 행마다 다시 계산

부서마다 평균 급여가 다르다. "자기 부서 평균보다 많이 받는 직원"을 찾으려면 직원마다 그 직원이 속한 부서의 평균을 따로 구해야 한다. 이 절은 바깥 행의 값을 받아 행마다 다시 계산하는 서브쿼리를 본다.

상관 서브쿼리(correlated subquery, 연관 서브쿼리라고도 한다)는 바깥 쿼리의 컬럼을 참조하는 서브쿼리다. 바깥 행이 바뀌면 참조하는 값이 바뀌므로, 서브쿼리도 바깥 행마다 다시 계산된다.

```sql
SELECT e.emp_name, e.dept_id, e.salary
FROM employees e
WHERE e.salary > (
    SELECT AVG(e2.salary)
    FROM employees e2
    WHERE e2.dept_id = e.dept_id
);
```

- 같은 employees를 바깥에서는 e, 서브쿼리에서는 e2라고 부른다. 별칭이 달라야 "바깥 행의 dept_id"와 "서브쿼리가 훑는 행의 dept_id"를 구분할 수 있다.
- `e2.dept_id = e.dept_id`의 `e.dept_id`가 바깥 행의 값이다. 이 참조 때문에 상관 서브쿼리가 된다.

결과:

| emp_name | dept_id | salary |
|----------|---------|--------|
| 김철수 | 10 | 6000000 |

바깥 행 하나하나에 대해 서브쿼리가 무엇을 계산했는지 펼쳐 보면 다음과 같다(서브쿼리를 SELECT 절로 옮겨 실행한 값이다).

| emp_name | dept_id | salary | 서브쿼리 결과 (자기 부서 평균) | salary > 평균 |
|----------|---------|--------|------|------|
| 김철수 | 10 | 6000000 | 5250000.0 | 참 → 남김 |
| 이영희 | 20 | 5500000 | 5500000.0 | 거짓 (같다) → 제외 |
| 박민준 | 30 | 4800000 | 4800000.0 | 거짓 (같다) → 제외 |
| 최지아 | NULL | 4200000 | NULL | UNKNOWN → 제외 |
| 정다은 | 10 | 4500000 | 5250000.0 | 거짓 → 제외 |

![상관 서브쿼리는 바깥 행마다 그 행의 dept_id로 평균을 다시 계산하고 비교한다](/images/study-database/06-correlated-light.png)
![상관 서브쿼리는 바깥 행마다 그 행의 dept_id로 평균을 다시 계산하고 비교한다](/images/study-database/06-correlated-dark.png)

혼자인 부서(이영희, 박민준)는 평균이 자기 급여와 같아서 "크다"를 만족하지 못한다. 최지아는 `e2.dept_id = NULL`이 참이 될 수 없어 서브쿼리가 0행을 보고, 0행의 AVG는 NULL이다. NULL과의 비교는 UNKNOWN이라 제외된다.

### 왜 느릴 수 있나

개념상 서브쿼리가 바깥 행 수만큼 실행된다. 위 예는 5번이지만 직원이 10만 명이면 10만 번이다. 서브쿼리가 매번 employees 전체를 훑으면 일의 양은 "바깥 행 수 × 안쪽 행 수"가 된다. 실제로 이 쿼리의 실행 계획을 보면 두 DBMS 모두 행마다 실행하는 계획을 골랐다.

| DBMS | 실행 계획에 보이는 표시 | 뜻 |
|---|---|---|
| MySQL 8.4 | `Select #2 (subquery in condition; dependent)` | 바깥 행에 의존하는(dependent) 서브쿼리를 행마다 실행 |
| PostgreSQL 18 | `Filter: (salary > (SubPlan 1))` | 행마다 SubPlan 1을 실행해 비교 |

같은 결과를 부서별 평균을 먼저 한 번만 계산하는 JOIN으로 바꿀 수 있다.

```sql
SELECT e.emp_name, e.salary, d.dept_name
FROM employees e
INNER JOIN departments d ON e.dept_id = d.dept_id
INNER JOIN (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
) a ON a.dept_id = e.dept_id
WHERE e.salary > a.avg_salary;
```

| emp_name | salary | dept_name |
|----------|--------|-----------|
| 김철수 | 6000000 | 개발팀 |

PostgreSQL 18의 실행 계획에서 이 쿼리는 `HashAggregate`(부서별 평균을 한 번 계산)와 `Hash Join`으로 바뀌고 SubPlan이 사라진다. 데이터가 많을수록 차이가 커진다. 이 변환을 큰 데이터로 비교한 사례는 [DB 성능 최적화 4장](/study/db-optimization/04-query-refactoring), 같은 문제를 윈도우 함수로 푸는 법은 [8장](/study/database/08-window-function)에서 다룬다.

상관 서브쿼리가 늘 느린 것은 아니다. 서브쿼리가 인덱스로 몇 행만 읽고 끝나면 행마다 실행해도 빠르다. 7절의 EXISTS도 대개 상관 서브쿼리지만 옵티마이저가 조인으로 바꿔 실행한다.

## 7. EXISTS와 IN

"개발팀 직원"을 찾는 쿼리는 IN으로도, EXISTS로도 쓸 수 있다. 결과는 같지만 묻는 방식이 다르다. 이 절은 둘의 차이와, 둘이 공통으로 갖는 세미 조인의 성질을 본다.

| 구분 | IN | EXISTS |
|------|-----|--------|
| 동작 방식 | 서브쿼리 결과 목록과 비교 | 서브쿼리에서 행이 존재하는지 확인 |
| NULL 처리 | IN은 목록에 NULL이 있어도 결과가 같다. NOT IN은 목록에 NULL이 하나라도 있으면 0행이 된다(8절) | NULL 영향 없음 (NOT EXISTS도 안전) |
| 성능 | 서브쿼리 결과가 작을 때 유리 | 외부 테이블이 크고 서브쿼리 결과가 클 때 유리 |
| 요즘 옵티마이저 | 세미 조인으로 바꿔 실행하는 경우가 많다 | 세미 조인으로 바꿔 실행하는 경우가 많다(MySQL은 8.0.16부터) |
| 주로 사용 | 확정된 값 목록 비교 | 관련 행의 존재 여부 확인 |

```sql
-- IN 사용
SELECT emp_name
FROM employees
WHERE dept_id IN (SELECT dept_id FROM departments WHERE dept_name = '개발팀');

-- EXISTS 사용 (같은 결과, 다른 접근)
SELECT emp_name
FROM employees e
WHERE EXISTS (
    SELECT 1
    FROM departments d
    WHERE d.dept_id = e.dept_id AND d.dept_name = '개발팀'
);
```

두 쿼리의 결과:

| emp_name |
|----------|
| 김철수 |
| 정다은 |

![IN은 서브쿼리를 한 번 실행해 만든 목록과 값을 비교하고, EXISTS는 바깥 행마다 짝이 되는 행이 있는지 찾는다](/images/study-database/06-in-vs-exists-light.png)
![IN은 서브쿼리를 한 번 실행해 만든 목록과 값을 비교하고, EXISTS는 바깥 행마다 짝이 되는 행이 있는지 찾는다](/images/study-database/06-in-vs-exists-dark.png)

### IN: 값 목록과 비교한다

IN 쪽의 서브쿼리는 바깥 행을 참조하지 않는다. 먼저 한 번 실행해 개발팀의 부서 번호 목록 (10)을 만들고, 바깥 행마다 dept_id가 그 목록에 있는지 본다. 최지아는 `NULL IN (10)`이 UNKNOWN이라 빠진다.

### EXISTS: 행이 있는지만 본다

EXISTS 쪽의 서브쿼리는 `d.dept_id = e.dept_id`로 바깥 행을 참조하는 상관 서브쿼리다. 바깥 행마다 "이 직원의 부서 번호를 가진 개발팀 행이 하나라도 있는가?"를 묻고, 있으면 참이다. 짝을 하나 찾으면 더 볼 필요가 없으므로 그 자리에서 멈춘다.

EXISTS는 행이 있는지만 보고 값은 쓰지 않는다. 그래서 서브쿼리의 SELECT 목록에는 관례로 `SELECT 1`을 쓴다. `SELECT *`나 심지어 `SELECT NULL`을 써도 결과가 같다. 실제로 `WHERE EXISTS (SELECT NULL FROM employees e WHERE e.dept_id = d.dept_id)`로 부서를 고르면 NULL만 돌려주는 서브쿼리인데도 개발팀과 기획팀이 나온다. EXISTS의 결과는 참 아니면 거짓이고 UNKNOWN이 없다. 그래서 NOT EXISTS는 NULL 함정이 없다(8절).

### 세미 조인: 짝이 몇 개든 한 번만

"직원이 한 명 이상 있는 부서"를 JOIN으로 구하면 5장 9절처럼 개발팀이 두 번 나온다.

```sql
SELECT d.dept_name
FROM departments d
INNER JOIN employees e ON e.dept_id = d.dept_id;
```

| dept_name |
|-----------|
| 개발팀 |
| 기획팀 |
| 개발팀 |

같은 질문을 IN이나 EXISTS로 쓰면 부서가 한 번씩만 나온다.

```sql
SELECT dept_name
FROM departments
WHERE dept_id IN (SELECT dept_id FROM employees);

SELECT dept_name
FROM departments d
WHERE EXISTS (
    SELECT 1 FROM employees e WHERE e.dept_id = d.dept_id
);
```

두 쿼리의 결과:

| dept_name |
|-----------|
| 개발팀 |
| 기획팀 |

IN과 EXISTS는 바깥 행(부서)에 짝이 있는지만 보고, 짝이 몇 개든 바깥 행을 한 번만 낸다. 이런 연산을 세미 조인(semi join, 반쪽 조인)이라고 한다. 짝의 컬럼은 결과에 붙이지 않고 바깥 쪽 행만 남기기 때문에 "반쪽"이다. JOIN 뒤에 DISTINCT를 붙여도 같은 결과가 나오지만, 일단 행을 늘렸다가 다시 줄이는 셈이다.

### 성능: IN과 EXISTS 중 무엇이 빠른가

표의 성능 행은 오래된 경험칙이다. 옵티마이저가 서브쿼리를 글자 그대로 실행하던 시절에는 IN이 서브쿼리 결과 목록을 통째로 만들고, EXISTS는 바깥 행마다 짝을 찾다가 멈췄다. 그래서 서브쿼리 결과가 작으면 IN, 크면 EXISTS가 낫다고들 했다.

지금의 MySQL과 PostgreSQL은 두 쿼리를 똑같이 세미 조인으로 바꿔 실행하는 경우가 많다. 위의 "직원이 있는 부서" 쿼리를 실행 계획으로 보면 다음과 같았다.

| DBMS | IN | EXISTS |
|---|---|---|
| MySQL 8.4 | `Hash semijoin` | `Hash semijoin` |
| PostgreSQL 18 | `Hash Right Semi Join` | `Hash Right Semi Join` |

MySQL은 IN 서브쿼리를 5.6부터, EXISTS 서브쿼리를 8.0.16부터 세미 조인으로 바꿀 수 있다. 그러니 "IN이 빠르다, EXISTS가 빠르다"를 외우기보다 실제 데이터로 실행 계획을 보고 판단한다. 더 깊은 이야기는 9절에서 한다.

## 8. NOT IN과 NULL 함정

5장 12절 실습 2에서 "직원이 한 명도 없는 부서"를 NOT EXISTS와 LEFT JOIN으로 찾았다. 같은 질문을 NOT IN으로 쓰면 이상한 일이 생긴다. 이 절은 그 이유와 고치는 방법을 본다. 면접에 자주 나오는 함정이다.

```sql
SELECT dept_name
FROM departments
WHERE dept_id NOT IN (SELECT dept_id FROM employees);
```

결과: (결과 없음, 0행)

운영팀(40)에는 직원이 없으니 운영팀이 나와야 할 것 같다. 서브쿼리가 돌려준 목록을 보자.

| dept_id |
|---------|
| 10 |
| 20 |
| 30 |
| NULL |
| 10 |

최지아의 NULL이 섞여 있다. `NOT IN`에서 서브쿼리 결과에 NULL이 포함되면 전체 결과가 빈 집합이 된다. 이 경우 `NOT EXISTS`를 사용하는 것이 안전하다.

### 왜 0행이 되나: 3값 논리

SQL의 조건식은 참(TRUE), 거짓(FALSE) 말고 알 수 없음(UNKNOWN)이라는 세 번째 결과를 가진다. 이를 3값 논리라고 한다. NULL은 "값을 모른다"는 표시라서 NULL과의 비교는 항상 UNKNOWN이다.

`x NOT IN (a, b, c)`는 `x <> a AND x <> b AND x <> c`와 같은 뜻이다. 운영팀 행(40)에 대입하면 다음과 같다.

![40 NOT IN 목록은 40 <> NULL이 UNKNOWN이라 전체가 UNKNOWN이 되어 제외되고, NOT EXISTS는 40번 직원 행이 없으므로 참이 되어 남는다](/images/study-database/06-not-in-null-light.png)
![40 NOT IN 목록은 40 <> NULL이 UNKNOWN이라 전체가 UNKNOWN이 되어 제외되고, NOT EXISTS는 40번 직원 행이 없으므로 참이 되어 남는다](/images/study-database/06-not-in-null-dark.png)

- `40 <> 10`, `40 <> 20`, `40 <> 30`은 참이다.
- `40 <> NULL`은 UNKNOWN이다.
- AND로 묶으면 "참 AND UNKNOWN"은 UNKNOWN이다. 하나라도 거짓이면 거짓, 거짓은 없고 UNKNOWN이 있으면 UNKNOWN이 된다.
- WHERE는 참인 행만 남긴다. UNKNOWN인 운영팀은 버려진다.

10번, 20번 부서는 목록에 자기 번호가 있어 원래대로 거짓이다. 결국 어떤 부서도 참이 되지 못해 0행이다. SQLite에서 식을 직접 계산해 보면 다음과 같다(SQLite는 참을 1, 거짓을 0, UNKNOWN을 NULL로 보여 준다).

| 식 | 결과 |
|---|---|
| `40 NOT IN (10, 20, 30, NULL)` | NULL (UNKNOWN) |
| `40 NOT IN (10, 20, 30)` | 1 (참) |
| `40 <> NULL` | NULL (UNKNOWN) |
| `NULL = NULL` | NULL (UNKNOWN) |
| `10 IN (10, NULL)` | 1 (참) |
| `40 IN (10, NULL)` | NULL (UNKNOWN) |

마지막 두 줄이 IN과 NOT IN의 차이를 보여 준다. IN은 일치하는 값이 있으면 참이고, 없으면 UNKNOWN이 되어 WHERE에서 빠진다. 빠져야 할 행이 빠지므로 결과는 기대와 같다. NOT IN은 그 UNKNOWN 때문에 남아야 할 행까지 빠진다.

### 고치는 방법

<strong>방법 1: NOT EXISTS로 바꾼다.</strong> 가장 권하는 방법이다.

```sql
SELECT dept_name
FROM departments d
WHERE NOT EXISTS (
    SELECT 1 FROM employees e WHERE e.dept_id = d.dept_id
);
```

| dept_name |
|-----------|
| 운영팀 |

운영팀에 대해 "dept_id가 40인 직원 행이 있는가?"를 물으면 답은 "없다"다. 최지아 행은 `NULL = 40`이 UNKNOWN이라 짝으로 세지 않을 뿐, 결과를 UNKNOWN으로 만들지 않는다. EXISTS는 참 아니면 거짓만 돌려주기 때문이다.

<strong>방법 2: 서브쿼리에서 NULL을 뺀다.</strong>

```sql
SELECT dept_name
FROM departments
WHERE dept_id NOT IN (SELECT dept_id FROM employees WHERE dept_id IS NOT NULL);
```

| dept_name |
|-----------|
| 운영팀 |

<strong>방법 3: LEFT JOIN과 IS NULL을 쓴다.</strong> 5장 12절 실습 2의 두 번째 쿼리다. 결과는 같다.

지금 데이터에 NULL이 없어도 NOT IN은 위험하다. 컬럼이 NULL을 허용하는 한 언젠가 NULL이 들어오는 날 결과가 조용히 0행이 된다. 오류가 나지 않으니 알아차리기도 어렵다.

### 바깥 값이 NULL일 때도 다르다 (심화)

::: info 처음 읽는다면
이 절은 NOT IN과 NOT EXISTS가 다르게 동작하는 또 하나의 경우다. 처음에는 건너뛰어도 된다.
:::

이번에는 반대로 "부서 테이블에 없는 부서 번호를 가진 직원"을 찾는다. 서브쿼리 쪽(departments.dept_id)은 기본 키라 NULL이 없다.

```sql
SELECT emp_name
FROM employees
WHERE dept_id NOT IN (SELECT dept_id FROM departments);
```

| emp_name |
|----------|
| 박민준 |

```sql
SELECT emp_name
FROM employees e
WHERE NOT EXISTS (
    SELECT 1 FROM departments d WHERE d.dept_id = e.dept_id
);
```

| emp_name |
|----------|
| 박민준 |
| 최지아 |

NOT IN은 바깥 값이 NULL인 최지아를 뺀다. `NULL NOT IN (10, 20, 40)`이 UNKNOWN이기 때문이다. NOT EXISTS는 "최지아의 부서 행이 있는가? 없다"로 판단해 최지아를 남긴다. 어느 쪽이 맞는지는 질문의 뜻에 달렸다. "부서가 확인되지 않는 직원"을 찾는다면 NOT EXISTS가 맞다. 덧붙여 서브쿼리 결과가 아예 비어 있으면 `NULL NOT IN (빈 목록)`은 참이다(SQLite에서 1). 비교할 값이 하나도 없으니 어긋날 일이 없다.

### 성능: 안티 조인으로 바뀌는가 (심화)

::: info 처음 읽는다면
이 절은 NOT IN이 큰 데이터에서 느려지는 이유를 실행 계획으로 확인하는 세부다. 처음에는 건너뛰고 9절로 가도 된다.
:::

NOT EXISTS처럼 "짝이 없는 바깥 행만 남기는" 연산을 안티 조인(anti join)이라고 한다. 세미 조인의 반대다. 옵티마이저가 안티 조인으로 바꾸면 해시나 인덱스로 한 번에 처리할 수 있다. 이 장의 "직원이 없는 부서" 쿼리를 실행 계획으로 보면 다음과 같았다.

| 쿼리 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| NOT EXISTS | `Hash antijoin` | `Hash Anti Join` |
| NOT IN (employees.dept_id는 NULL 허용) | 안티 조인으로 바뀌지 않음. 바깥 행마다 서브쿼리를 확인(`dependent`) | 안티 조인으로 바뀌지 않음. `hashed SubPlan` |
| NOT IN (양쪽 컬럼이 NOT NULL인 별도 테이블로 실험) | `Hash antijoin` | 여전히 `hashed SubPlan` |

MySQL 문서도 비교하는 식이 NULL을 허용하면 대부분 안티 조인으로 바꿀 수 없다고 밝힌다. NULL이 있을 때의 이상한 결과까지 똑같이 재현해야 하기 때문이다.

PostgreSQL 18의 `hashed SubPlan`은 서브쿼리 결과를 메모리의 해시 테이블로 만들어 두고 바깥 행을 대어 보는 방식이라, 결과가 작을 때는 빠르다. 하지만 결과가 작업 메모리(work_mem)에 들어가지 않는다고 예상되면 해시를 포기하고, 바깥 행마다 서브쿼리 결과를 처음부터 다시 훑는 일반 SubPlan을 고른다. 20만 행 테이블로 NOT IN을 실험해 보니 기본 work_mem(4MB)에서는 `hashed SubPlan`이었지만, work_mem을 64kB로 줄이자 `SubPlan`과 `Materialize`(결과를 저장해 두고 행마다 다시 읽기)로 바뀌었다. 바깥 행이 많으면 이 계획은 매우 느리다. 결과도 안전하고 실행 계획도 좋은 NOT EXISTS를 기본으로 쓴다. NOT IN, `!=`, IS NULL이 인덱스에 미치는 영향은 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)에서 다룬다.

## 9. 서브쿼리와 JOIN, 무엇을 쓸까

같은 질문을 서브쿼리로도 JOIN으로도 쓸 수 있는 경우가 많다. 이 절은 둘 중 무엇을 고를지, 그리고 옵티마이저가 서브쿼리를 어떻게 바꿔 실행하는지 본다.

### 먼저 결과의 뜻으로 고른다

| 하고 싶은 일 | 알맞은 쓰기 | 이유 |
|---|---|---|
| 두 테이블의 컬럼을 함께 보여 준다 | JOIN | 서브쿼리로는 상대 테이블의 컬럼을 결과에 붙이기 번거롭다 |
| 짝이 있는 행만 고른다 | EXISTS, IN | 짝이 여러 개여도 바깥 행을 한 번만 낸다(세미 조인) |
| 짝이 없는 행만 고른다 | NOT EXISTS (또는 LEFT JOIN ... IS NULL) | NOT IN은 NULL 함정이 있다 |
| 집계한 값과 비교한다 | 인라인 뷰를 JOIN, 또는 서브쿼리 | 행마다 다시 계산하지 않도록 한 번만 집계한다 |

7절에서 본 것처럼 JOIN은 1:N에서 바깥 행을 짝 수만큼 반복한다. "짝이 있는 부서 목록"을 JOIN으로 쓰고 DISTINCT로 중복을 지우는 것보다 EXISTS가 뜻이 바로 드러난다.

### 옵티마이저는 서브쿼리를 바꿔 실행한다 (심화)

::: info 처음 읽는다면
이 절은 "서브쿼리는 느리다"는 말이 어디서 왔고 지금은 어떤지 설명하는 세부다. 처음에는 건너뛰고 10절로 가도 된다.
:::

SQL은 "무엇을 원하는지"만 적는 언어다. 옵티마이저는 결과가 같다면 서브쿼리를 다른 모양으로 바꿔 실행한다. MySQL 8.4와 PostgreSQL 18이 하는 대표적인 변환은 다음과 같다.

| 변환 | 대상 | 하는 일 |
|---|---|---|
| 세미 조인 | `IN (SELECT ...)`, `EXISTS (SELECT ...)` | 서브쿼리를 조인으로 바꾸되, 바깥 행은 한 번만 낸다 |
| 안티 조인 | `NOT EXISTS`, 조건이 맞을 때의 `NOT IN` | 짝이 없는 바깥 행만 남기는 조인으로 바꾼다 |
| 인라인 뷰 합치기(merge) | FROM 절 서브쿼리 | 서브쿼리를 풀어 바깥 쿼리의 테이블과 바로 조인한다. GROUP BY처럼 합칠 수 없으면 임시 테이블로 만든다(materialize) |

MySQL은 세미 조인을 실행할 때 여러 전략 중 비용이 가장 낮은 것을 고른다. 서브쿼리 테이블을 바깥으로 끌어내 보통 조인처럼 실행하기(table pullout), 조인한 뒤 임시 테이블로 중복을 지우기(Duplicate Weedout), 짝을 하나 찾으면 다음 바깥 행으로 넘어가기(FirstMatch), 인덱스로 값마다 하나씩만 읽기(LooseScan), 서브쿼리 결과를 인덱스가 있는 임시 테이블로 만들어 조인하기(Materialization)가 있다. 이 장의 "개발팀 직원" IN 쿼리는 부서의 dept_id가 기본 키라 짝이 많아야 하나이므로, MySQL 8.4가 아예 `Inner hash join`으로 바꿔 실행했다.

"서브쿼리는 느리니 JOIN으로 바꿔라"는 말은 이런 변환이 없던 시절에 생겼다. MySQL 5.5까지는 IN 서브쿼리를 EXISTS 꼴의 상관 서브쿼리로 바꿔 바깥 행마다 실행했다. 5.6부터 IN 서브쿼리에 세미 조인 최적화가 들어갔고, 8.0.16부터는 EXISTS도 같은 변환을 받으며, 8.0.17부터 NOT IN과 NOT EXISTS를 안티 조인으로 바꿀 수 있다.

변환이 있어도 여전히 행마다 실행되기 쉬운 모양이 있다.

- SELECT 절의 상관 스칼라 서브쿼리(3절)
- 집계가 들어간 상관 서브쿼리(6절, 실행 계획의 `dependent`, `SubPlan`)
- NULL을 허용하는 컬럼의 NOT IN(8절)

이런 쿼리가 느리면 집계를 인라인 뷰로 한 번만 계산해 JOIN하는 식으로 바꿔 본다(6절의 JOIN 버전).

### 정리

1. 결과의 뜻에 맞는 쪽을 먼저 쓴다. 컬럼이 필요하면 JOIN, 존재 여부만 보면 EXISTS다.
2. 실행 계획([14장](/study/database/14-execution-plan))으로 행마다 실행되는 부분이 있는지 본다.
3. 느린 상관 서브쿼리는 JOIN이나 윈도우 함수로 바꾸고, 바꾼 뒤 결과가 같은지 확인한다.

## 10. CTE: 서브쿼리에 이름 붙이기 (WITH 절)

인라인 뷰가 겹겹이 들어가면 쿼리를 안쪽 괄호부터 거꾸로 읽어야 한다. 이 절은 서브쿼리에 이름을 붙여 위에서 아래로 읽게 해 주는 WITH 절을 본다. 면접에서 서브쿼리와 함께 자주 묻는다.

CTE(Common Table Expression, 공통 테이블 식)는 쿼리 앞의 WITH 절에서 이름을 붙여 정의한 임시 결과다. 본문에서는 그 이름을 테이블처럼 쓴다. MySQL은 8.0부터, PostgreSQL과 SQLite는 오래전부터 지원한다. 4절의 인라인 뷰를 CTE로 바꾸면 다음과 같다.

```sql
WITH dept_avg AS (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
)
SELECT dept_id, avg_salary
FROM dept_avg
WHERE avg_salary > 5000000;
```

| dept_id | avg_salary |
|---------|------------|
| 10 | 5250000.0 |
| 20 | 5500000.0 |

- `WITH dept_avg AS (...)`: 괄호 안의 결과에 dept_avg라는 이름을 붙인다.
- 본문의 `FROM dept_avg`: 그 결과를 테이블처럼 읽는다.

결과는 4절과 같다. 차이는 읽는 순서다. "부서별 평균을 만든다 → 그중 500만 원 초과만 고른다"가 위에서 아래로 적힌다.

### 같은 결과를 여러 번 쓰기

CTE는 한 쿼리 안에서 여러 번 참조할 수 있다. "부서 평균 급여가 가장 높은 부서"를 찾아보자. 부서별 평균 표가 두 번 필요하다. 한 번은 거를 대상, 한 번은 최댓값을 구할 대상이다.

```sql
WITH dept_avg AS (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
)
SELECT dept_id, avg_salary
FROM dept_avg
WHERE avg_salary = (SELECT MAX(avg_salary) FROM dept_avg);
```

| dept_id | avg_salary |
|---------|------------|
| 20 | 5500000.0 |

인라인 뷰로 쓰면 같은 GROUP BY 서브쿼리를 두 번 적어야 한다. CTE로는 한 번 정의하고 두 번 부른다.

### CTE의 성능 (심화)

::: info 처음 읽는다면
이 절은 CTE가 실행 계획에서 어떻게 처리되는지에 대한 DBMS별 세부다. 처음에는 건너뛰어도 된다.
:::

CTE를 "한 번 계산해 두는 임시 테이블"로 처리할지, 인라인 뷰처럼 바깥 쿼리에 합칠지는 DBMS와 버전마다 다르다.

| DBMS | 처리 방식 |
|---|---|
| PostgreSQL 12 이후 | 재귀가 아니고 부작용이 없는 CTE를 한 번만 참조하면 바깥 쿼리에 합쳐 함께 최적화한다. 여러 번 참조하면 한 번 계산해 둔다. `AS MATERIALIZED`, `AS NOT MATERIALIZED`로 직접 정할 수 있다 |
| PostgreSQL 11 이전 | CTE를 항상 먼저 따로 계산했다. 바깥의 WHERE 조건이 CTE 안으로 들어가지 못해 "최적화 울타리"라고 불렸다 |
| MySQL 8.0 이후 | 인라인 뷰와 같은 규칙으로 바깥 쿼리에 합치거나 임시 테이블로 만든다. 임시 테이블로 만들면 여러 번 참조해도 한 번만 만든다. 재귀 CTE는 항상 임시 테이블로 만든다 |

그래서 요즘 버전에서는 같은 쿼리를 인라인 뷰로 쓰든 CTE로 쓰든 성능이 비슷한 경우가 많다. 읽기 쉬운 쪽을 고르고, 의심스러우면 실행 계획을 본다.

| 구분 | 인라인 뷰 | CTE | 뷰 |
|---|---|---|---|
| 정의 위치 | FROM 절 안 | 쿼리 앞 WITH 절 | 데이터베이스 객체로 저장 |
| 살아 있는 범위 | 그 쿼리 | 그 쿼리 | 지울 때까지 |
| 여러 번 참조 | 다시 적어야 한다 | 이름으로 여러 번 | 이름으로 어디서나 |
| 재귀 | 불가 | WITH RECURSIVE | 불가(재귀 CTE를 담은 뷰는 가능) |

### 재귀 CTE로 조직도 따라가기 (심화)

::: info 처음 읽는다면
이 절은 계층 구조를 끝까지 따라가는 방법이다. 처음에는 건너뛰고 11절 실습으로 가도 된다.
:::

5장 8절의 Self JOIN은 직원에서 관리자로 한 단계만 따라갔다. "김철수 아래의 모든 직원과 그 깊이"처럼 단계 수를 모르는 계층은 재귀 CTE로 구한다. 재귀 CTE는 자기 자신을 참조하는 CTE다.

```sql
WITH RECURSIVE org AS (
    SELECT emp_id, emp_name, manager_id, 1 AS depth
    FROM employees
    WHERE manager_id IS NULL
    UNION ALL
    SELECT e.emp_id, e.emp_name, e.manager_id, o.depth + 1
    FROM employees e
    JOIN org o ON e.manager_id = o.emp_id
)
SELECT emp_name, depth
FROM org
ORDER BY depth, emp_id;
```

| emp_name | depth |
|----------|-------|
| 김철수 | 1 |
| 이영희 | 2 |
| 박민준 | 2 |
| 정다은 | 2 |
| 최지아 | 3 |

1. UNION ALL 위의 첫 SELECT(시작 부분)가 출발점을 만든다. 관리자가 없는 김철수가 깊이 1이다.
2. UNION ALL 아래의 SELECT(재귀 부분)가 지금까지 찾은 org 행의 부하 직원을 찾는다. 김철수의 부하 이영희, 박민준, 정다은이 깊이 2가 된다.
3. 재귀 부분을 새로 찾은 행에 다시 적용한다. 이영희의 부하 최지아가 깊이 3이 된다.
4. 새로 찾은 행이 없으면 멈춘다.

MySQL 8.4, PostgreSQL 18, SQLite에서 같은 결과가 나온다. 데이터에 순환(A의 관리자가 B, B의 관리자가 A)이 있으면 끝나지 않는다. MySQL은 재귀 깊이가 `cte_max_recursion_depth`(MySQL 8.4 기본값 1000)를 넘으면 오류를 내고 멈춘다.

## 11. 실습: 직원-부서 조회 (서브쿼리)

5장 12절에 이어 같은 데이터로 서브쿼리가 필요한 두 가지 조회를 써 본다. 실습의 테이블 구조(외래 키를 건 설계)는 5장 12절에 있고, 결과는 외래 키 없이 넣은 2절 데이터로 얻었다.

### 실습 3: 부서별 최고 급여 직원 조회

부서마다 급여가 가장 높은 직원을 찾는다. 부서별 최고 급여를 인라인 뷰로 만들고, 직원 테이블과 "부서와 급여가 모두 같은" 행끼리 JOIN한다.

```sql
SELECT e.emp_name, e.dept_id, e.salary
FROM employees e
INNER JOIN (
    SELECT dept_id, MAX(salary) AS max_salary
    FROM employees
    GROUP BY dept_id
) m ON e.dept_id = m.dept_id AND e.salary = m.max_salary;
```

인라인 뷰 m의 결과(부서별 최고 급여):

| dept_id | max_salary |
|---------|------------|
| NULL | 4200000 |
| 10 | 6000000 |
| 20 | 5500000 |
| 30 | 4800000 |

최종 결과:

| emp_name | dept_id | salary |
|----------|---------|--------|
| 김철수 | 10 | 6000000 |
| 이영희 | 20 | 5500000 |
| 박민준 | 30 | 4800000 |

- 개발팀(10)의 최고 급여 6,000,000원과 부서, 급여가 모두 같은 직원은 김철수다. 정다은은 급여가 달라 빠진다.
- 인라인 뷰에는 dept_id가 NULL인 묶음(최고 4,200,000원)이 있지만 최지아는 결과에 없다. JOIN 조건 `e.dept_id = m.dept_id`가 `NULL = NULL`이 되어 참이 아니기 때문이다. 부서 없는 직원까지 원하면 NULL끼리도 같다고 보는 비교로 바꾼다. MySQL은 `e.dept_id <=> m.dept_id`, PostgreSQL은 `e.dept_id IS NOT DISTINCT FROM m.dept_id`라고 쓰며, 이렇게 바꾸면 두 DBMS 모두 최지아까지 4행이 나온다.
- 같은 부서에 최고 급여가 같은 직원이 둘이면 둘 다 나온다. 한 명만 원하면 정하는 기준(입사일 등)을 더해야 한다.

같은 결과를 내는 다른 쓰기도 있다.

- 다중 컬럼 서브쿼리: 5절의 `WHERE (dept_id, salary) IN (SELECT dept_id, MAX(salary) ... GROUP BY dept_id)`. 결과가 같다.
- 상관 서브쿼리: `WHERE e.salary = (SELECT MAX(e2.salary) FROM employees e2 WHERE e2.dept_id = e.dept_id)`. 결과가 같지만 행마다 실행될 수 있다(6절).
- 윈도우 함수: 부서마다 급여 순위를 매겨 1등만 고른다. [8장](/study/database/08-window-function)에서 다룬다.

### 실습 4: 자신의 부서 평균보다 급여가 높은 직원

6절의 상관 서브쿼리에 부서 이름을 붙인 것이다.

```sql
SELECT e.emp_name, e.salary, d.dept_name
FROM employees e
INNER JOIN departments d ON e.dept_id = d.dept_id
WHERE e.salary > (
    SELECT AVG(e2.salary)
    FROM employees e2
    WHERE e2.dept_id = e.dept_id
);
```

결과:

| emp_name | salary | dept_name |
|----------|--------|-----------|
| 김철수 | 6000000 | 개발팀 |

- INNER JOIN departments가 부서와 짝이 없는 박민준(30)과 최지아(NULL)를 먼저 걸러 낸다. 남은 김철수, 이영희, 정다은에 대해 WHERE의 상관 서브쿼리가 행마다 자기 부서 평균을 계산한다.
- 김철수는 6,000,000원 > 개발팀 평균 5,250,000원이라 남는다. 이영희는 기획팀에 혼자라 평균과 같아서, 정다은은 평균보다 적어서 빠진다(6절의 펼친 표와 같다).
- 서브쿼리 안의 e2는 departments와 JOIN하지 않은 employees 전체에서 평균을 낸다. 그래서 바깥에서 JOIN으로 거른 행이 평균 계산에서 빠지지는 않는다.

같은 결과를 내는 JOIN 버전(부서별 평균을 한 번만 계산)은 6절에 있다. 데이터가 많을 때는 그쪽이 유리할 수 있으니 실행 계획으로 비교한다.

::: tip 핵심 정리
- 서브쿼리는 SELECT 절(스칼라), FROM 절(인라인 뷰), WHERE 절(중첩)에 사용한다. 스칼라 서브쿼리는 값 하나만, 인라인 뷰는 별칭과 함께 쓴다.
- 결과가 여러 행이면 `=` 대신 IN, ANY, ALL, EXISTS로 비교한다.
- 상관 서브쿼리는 바깥 행마다 다시 계산된다. 집계가 든 상관 서브쿼리가 느리면 한 번만 집계해 JOIN한다.
- NOT IN에 NULL이 포함되면 결과가 빈 집합이 되므로 NOT EXISTS를 사용하는 것이 안전하다.
- EXISTS는 행의 존재 여부만 확인하고 첫 짝에서 멈춘다. IN과 EXISTS는 요즘 옵티마이저가 같은 세미 조인으로 바꾸는 경우가 많으니 실행 계획으로 판단한다.
- WITH 절(CTE)은 서브쿼리에 이름을 붙여 위에서 아래로 읽게 하고, 재사용과 재귀를 가능하게 한다.
:::

## 다음 챕터

- 다음: [7장 집계와 GROUP BY: 묶어서 세고 더하기](/study/database/07-aggregation)
