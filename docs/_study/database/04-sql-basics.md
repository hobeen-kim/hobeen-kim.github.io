---
title: "SQL 기초: 데이터를 읽고, 넣고, 고치고, 지우기"
description: "SELECT의 문법과 논리적 실행 순서, NULL과 3값 논리, 정렬과 페이지 나누기, 자주 쓰는 함수, INSERT·UPDATE·DELETE를 실행 결과와 함께 익힌다."
date: 2026-04-14
tags: [데이터베이스, SQL, SELECT, DML, NULL]
prev: /study/database/03-ddl-dcl
next: /study/database/05-join
---

# SQL 기초: 데이터를 읽고, 넣고, 고치고, 지우기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) SELECT 문은 어떤 순서로 실행되는가?
논리적 실행 순서는 FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT이다. 쓰는 순서(SELECT가 맨 앞)와 다르다.

1. FROM: 읽을 테이블을 정한다(JOIN도 여기서 처리한다).
2. WHERE: 조건에 맞는 행만 남긴다.
3. GROUP BY: 같은 값끼리 묶는다.
4. HAVING: 묶음 단위로 거른다.
5. SELECT: 보일 컬럼과 식을 계산하고 별칭을 붙인다. DISTINCT도 이 단계 끝에 적용된다.
6. ORDER BY: 정렬한다.
7. LIMIT: 개수를 자른다.

"논리적" 순서라는 점이 중요하다. 옵티마이저는 결과가 같다면 인덱스로 정렬을 건너뛰거나 조건을 먼저 적용하는 식으로 실제 실행 방법을 바꾼다. 하지만 어느 절에서 무엇을 참조할 수 있는지는 이 순서가 정한다. 자세한 설명은 2.3절.

면접 팁: 순서를 외웠는지보다 "그래서 WHERE에서 별칭을 못 쓰고, 집계 함수 조건은 HAVING에 쓴다"처럼 결과를 설명하는지를 본다.
:::

::: details Q2. (기본) WHERE 절에서 SELECT 절의 별칭을 쓸 수 없는 이유는?
WHERE가 SELECT보다 먼저 처리되어, WHERE를 평가하는 시점에는 별칭이 아직 만들어지지 않았기 때문이다.

```sql
SELECT emp_id, salary * 12 AS annual_salary
FROM   employees
WHERE  annual_salary > 60000;
-- MySQL: ERROR 1054 (42S22): Unknown column 'annual_salary' in 'where clause'
```

식을 WHERE에 다시 쓰거나(`WHERE salary * 12 > 60000`), 서브쿼리로 감싼 뒤 바깥 쿼리의 WHERE에서 별칭을 쓴다. ORDER BY는 SELECT 다음에 처리되므로 별칭을 쓸 수 있다.

DBMS마다 허용 범위가 조금 다르다. PostgreSQL은 GROUP BY에서는 별칭을 받지만 HAVING에서는 거부한다. MySQL은 GROUP BY와 HAVING 모두에서 받는 확장이 있고, SQLite는 WHERE에서도 받아 준다. 다른 DBMS로 옮길 때 깨지지 않으려면 별칭은 ORDER BY에서만 쓴다고 생각하는 편이 안전하다. 자세한 비교는 2.4절.
:::

::: details Q3. (기본) NULL은 왜 = 로 비교하면 안 되는가? 3값 논리란?
NULL은 "값을 모른다"는 표시라서, NULL과 비교한 결과는 참도 거짓도 아닌 UNKNOWN이 되고, WHERE는 결과가 TRUE인 행만 남기기 때문이다.

- `WHERE dept_id = NULL`은 모든 행에서 UNKNOWN이라 결과가 0행이다. `IS NULL`, `IS NOT NULL`로 비교한다.
- SQL의 조건식은 TRUE, FALSE, UNKNOWN 세 값 중 하나가 된다. 이것을 3값 논리라고 한다.
- AND는 FALSE가 하나라도 있으면 FALSE다. OR는 TRUE가 하나라도 있으면 TRUE다. 그 밖에 UNKNOWN이 섞이면 UNKNOWN이다. NOT UNKNOWN도 UNKNOWN이다.
- 흔한 함정: `WHERE dept_id <> 1`도 dept_id가 NULL인 행을 돌려주지 않는다. NULL까지 포함하려면 `dept_id <> 1 OR dept_id IS NULL`로 쓴다.

NULL끼리 같은 것으로 비교하는 연산자도 있다. MySQL은 `<=>`, PostgreSQL은 `IS NOT DISTINCT FROM`을 쓴다. 자세한 설명은 3.4절.

면접 팁: NOT IN 목록에 NULL이 섞이는 함정(Q6)으로 이어지는 경우가 많다.
:::

::: details Q4. (기본) DISTINCT와 GROUP BY의 차이는?
중복을 없앤 결과만 보면 같을 수 있지만 목적이 다르다. DISTINCT는 SELECT 결과에서 완전히 같은 행을 하나만 남기는 것이고, GROUP BY는 행을 묶어 묶음마다 집계(COUNT, SUM 등)를 하려는 것이다.

- `SELECT DISTINCT dept_id FROM employees`와 `SELECT dept_id FROM employees GROUP BY dept_id`는 같은 값 집합(1, 2, 3, NULL)을 돌려준다.
- 묶음별 개수나 합계가 필요하면 GROUP BY를, 겹치는 값만 없애려면 DISTINCT를 쓰는 편이 읽기 쉽다.
- DISTINCT는 SELECT한 컬럼 전체의 조합에 적용된다. `SELECT DISTINCT dept_id, job_title`은 (부서, 직무) 쌍이 겹치는 행을 지운다. 첫 번째 컬럼에만 적용된다고 오해하기 쉽다.
- 둘 다 NULL을 하나의 값으로 보고 한 행으로 모은다. 반면 `COUNT(DISTINCT dept_id)`는 NULL을 세지 않는다(실습 데이터에서 3).
- 둘 다 결과 순서를 보장하지 않는다. 순서가 필요하면 ORDER BY를 붙인다.

자세한 예는 4.3절, GROUP BY는 [7장 집계와 GROUP BY](/study/database/07-aggregation)에서 다룬다.
:::

::: details Q5. (기본) WHERE 없는 UPDATE/DELETE는 왜 위험하고, 어떻게 예방하는가?
WHERE를 빠뜨리면 테이블의 모든 행이 바뀌거나 지워지는데, 자동 커밋 모드에서는 실행 즉시 확정되어 ROLLBACK으로 되돌릴 수 없기 때문이다. MySQL의 autocommit 기본값은 1(켜짐)이다.

예방하는 방법:
1. 같은 WHERE로 SELECT를 먼저 실행해 대상 행과 행 수를 확인한다.
2. 트랜잭션 안에서 실행한다. START TRANSACTION, UPDATE 순으로 실행하고, 영향받은 행 수를 확인한 뒤 COMMIT이나 ROLLBACK을 고른다.
3. MySQL의 safe update 모드를 켠다. `SET sql_safe_updates = 1`(또는 mysql 클라이언트의 `--safe-updates` 옵션)이면 키 컬럼을 쓰는 WHERE나 LIMIT이 없는 UPDATE, DELETE를 ERROR 1175로 거부한다.
4. 운영 데이터에 접근하는 계정의 권한을 줄이고, 백업과 시점 복구 체계를 갖춰 둔다.

이 장의 실험에서 autocommit이 켜진 상태로 DELETE를 실행하고 ROLLBACK하자 지운 행이 돌아오지 않았다. 자세한 실험은 6.4절.

면접 팁: "조심한다"가 아니라 트랜잭션, safe update 모드, 권한, 백업처럼 구체적인 장치를 말하는지를 본다.
:::

::: details Q6. (심화) NOT IN 목록에 NULL이 섞이면 결과가 어떻게 되는가?
결과가 0행이 된다. `x NOT IN (1, NULL)`은 `x <> 1 AND x <> NULL`과 같은데, `x <> NULL`이 항상 UNKNOWN이라 전체가 TRUE가 될 수 없기 때문이다.

| 쿼리 | 결과 |
|---|---|
| `WHERE dept_id NOT IN (1)` | 박지훈, 최유진, 강이슬(3행) |
| `WHERE dept_id NOT IN (1, NULL)` | 0행 |

서브쿼리로 쓴 `NOT IN (SELECT ...)`도 서브쿼리 결과에 NULL이 하나라도 있으면 0행이 된다(MySQL, PostgreSQL, SQLite에서 확인). NOT EXISTS를 쓰거나 서브쿼리에 `WHERE 컬럼 IS NOT NULL`을 붙여 피한다. 자세한 내용은 3.4절과 [6장 서브쿼리](/study/database/06-subquery), [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)에서 다룬다.
:::

::: details Q7. (심화) LIKE '%키워드' 검색은 왜 느린가?
일반 인덱스(B+Tree)는 값이 앞 글자부터 정렬되어 있어서, 앞부분이 정해진 '키워드%'는 인덱스에서 시작 위치를 바로 찾지만, 앞에 아무 글자나 올 수 있는 '%키워드'는 시작 위치를 정할 수 없어 테이블이나 인덱스 전체를 처음부터 끝까지 훑어야 하기 때문이다.

이름순으로 정렬된 전화번호부를 생각하면 쉽다. '김'으로 시작하는 사람은 '김' 쪽을 펼쳐 바로 찾지만, 이름이 '준'으로 끝나는 사람은 처음부터 끝까지 다 봐야 한다.

대안은 다음과 같다.
- MySQL의 FULLTEXT 인덱스, PostgreSQL의 pg_trgm GIN 인덱스처럼 문자열 중간을 찾는 전용 인덱스
- Elasticsearch 같은 검색 엔진
- 끝부분 검색만 필요하면 문자열을 뒤집어 저장한 컬럼에 인덱스를 걸고 '앞부분 검색'으로 바꾸는 방법

자세한 방법은 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)과 [LIKE 검색 최적화 글](/posts/database/2025-09-30-likesearch)에서 다룬다.
:::

::: details Q8. (심화) OFFSET이 큰 페이지는 왜 느리고, 어떻게 개선하는가?
OFFSET N은 앞의 N행을 건너뛰는 것이 아니라 읽은 뒤 버리는 것이라서, 뒤 페이지로 갈수록 읽는 행이 늘기 때문이다.

이 장의 실험(MySQL 8.4, 20만 행, 기본 키 순서)에서 `LIMIT 10 OFFSET 199990`은 인덱스에서 20만 행을 읽어 0.02~0.03초 걸렸다. 같은 위치를 `WHERE id > 199990 ORDER BY id LIMIT 10`으로 읽으면 10행만 읽고 0.00초에 끝났다.

개선하는 방법:
- 키셋 페이지네이션(커서 기반): 앞 페이지의 마지막 키를 기억해 두고 `WHERE 키 > 마지막 값 ORDER BY 키 LIMIT n`으로 다음 페이지를 가져온다. 몇 페이지든 n행만 읽는다. 대신 "37페이지로 바로 가기"는 어렵다.
- 커버링 인덱스로 키만 먼저 찾고, 그 키로 필요한 행만 읽는 지연 조인

OFFSET 방식은 페이지를 넘기는 사이에 행이 추가되거나 지워지면 같은 행이 두 번 나오거나 빠지는 문제도 있는데, 키셋 방식은 이 문제도 줄인다. 자세한 내용은 4.2절과 [DB 성능 최적화 4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring)에서 다룬다.
:::

::: info 학습 목표
- SELECT 문의 절과 논리적 실행 순서를 설명하고, 별칭을 어느 절에서 쓸 수 있는지 판단할 수 있다.
- NULL을 IS NULL로 비교하고, 3값 논리 때문에 생기는 함정(<>, NOT IN)을 피할 수 있다.
- ORDER BY, LIMIT/OFFSET, DISTINCT로 결과를 정렬하고 나누고 중복을 없앨 수 있다.
- 문자열·날짜·조건 함수(CASE, COALESCE 등)를 쓰고, DBMS마다 다른 점을 짚을 수 있다.
- INSERT, UPDATE, DELETE를 안전하게(먼저 확인하고, 트랜잭션 안에서) 실행할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [2장 관계형 모델](/study/database/02-relational-model), [3장 DDL과 DCL](/study/database/03-ddl-dcl)
- 이 장에서 처음 나오는 말
  - 쿼리(query): 데이터베이스에 보내는 요청. 보통 데이터를 읽는 SELECT 문을 가리킨다
  - 절(clause): SQL 문을 이루는 부품. SELECT 절, FROM 절, WHERE 절처럼 부른다
  - 별칭(alias): 컬럼이나 테이블에 AS로 붙이는 임시 이름
  - NULL: 값이 없거나 모른다는 표시. 0이나 빈 문자열과 다르다
  - 3값 논리: 조건의 결과가 참(TRUE), 거짓(FALSE), 모름(UNKNOWN) 셋 중 하나라는 규칙
  - 페이지네이션(pagination): 많은 결과를 몇 개씩 나눠 페이지로 보여 주는 것
:::

도서관 사서에게 "소설 서가에서 2020년 이후에 나온 책만 골라, 제목과 저자만 적어서, 최신순으로 10권 알려 달라"고 부탁한다고 하자. SELECT 문은 이런 부탁을 정해진 문법으로 적은 것이다. 이 장은 데이터를 읽는 SELECT를 먼저 충분히 익히고, 마지막에 데이터를 넣고 고치고 지우는 INSERT, UPDATE, DELETE를 다룬다.

## 1. 실습 데이터

이 절에서는 장 전체에서 쓸 작은 테이블 두 개를 만든다. 결과를 머릿속으로 계산하지 않고 실제로 실행해서 얻었으므로, 같은 데이터를 넣으면 같은 결과를 볼 수 있다.

```sql
CREATE TABLE departments (
    dept_id   INT PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL
);
INSERT INTO departments VALUES (1, 'IT'), (2, 'Marketing'), (3, 'HR');

CREATE TABLE employees (
    emp_id    INT PRIMARY KEY,
    name      VARCHAR(100) NOT NULL,
    dept_id   INT,
    job_title VARCHAR(50),
    salary    DECIMAL(10, 2),
    hire_date DATE
);
INSERT INTO employees VALUES
 (1, '김민준', 1, '개발자', 5200, '2019-03-02'),
 (2, '이서연', 1, '개발자', 6100, '2021-07-15'),
 (3, '박지훈', 2, '마케터', 4300, '2018-11-20'),
 (4, '최유진', 2, '팀장', 8000, '2016-05-09'),
 (5, '강이슬', 3, '인사 담당', 3900, '2022-01-10'),
 (6, '한지민', NULL, '인턴', 2500, '2024-02-01');
```

departments

| dept_id | dept_name |
|---|---|
| 1 | IT |
| 2 | Marketing |
| 3 | HR |

employees

| emp_id | name | dept_id | job_title | salary | hire_date |
|---|---|---|---|---|---|
| 1 | 김민준 | 1 | 개발자 | 5200.00 | 2019-03-02 |
| 2 | 이서연 | 1 | 개발자 | 6100.00 | 2021-07-15 |
| 3 | 박지훈 | 2 | 마케터 | 4300.00 | 2018-11-20 |
| 4 | 최유진 | 2 | 팀장 | 8000.00 | 2016-05-09 |
| 5 | 강이슬 | 3 | 인사 담당 | 3900.00 | 2022-01-10 |
| 6 | 한지민 | NULL | 인턴 | 2500.00 | 2024-02-01 |

- salary는 월급이다(단위 천 원). DECIMAL(10, 2)라서 MySQL과 PostgreSQL은 5200.00처럼 소수점 아래 두 자리까지 보여 준다.
- 한지민은 아직 부서가 정해지지 않은 인턴이라 dept_id가 NULL이다. NULL 때문에 생기는 함정을 보여 주려고 일부러 넣었다.

::: info 이 장의 실행 환경
결과 표는 MySQL 8.4.13 컨테이너에서 실행한 것이다. 표준 SQL 예제는 PostgreSQL 18.6과 SQLite 3.43에서도 실행해 같은 결과를 확인했고, 다르게 나온 곳은 따로 적었다. 1~5절은 위의 6행짜리 표를 그대로 쓰고, 데이터를 바꾸는 6절만 표를 고친다.
:::

## 2. SELECT 기본: 문법과 실행 순서

이 절에서는 SELECT 문의 생김새를 익히고, SQL이 절을 어떤 순서로 처리하는지 본다. 이 순서를 알면 "왜 여기서는 별칭을 못 쓰지?" 같은 오류의 이유가 풀린다.

SELECT 문은 데이터베이스에서 원하는 데이터를 조회하는 가장 기본적인 명령이다.

### 2.1 기본 문법

```sql
SELECT column1, column2, ...
FROM   table_name
WHERE  condition
ORDER BY column ASC|DESC
LIMIT  n;
```

| 절 | 하는 일 | 꼭 써야 하나 |
|---|---|---|
| SELECT | 결과에 보일 컬럼이나 식을 고른다 | 필수 |
| FROM | 데이터를 가져올 테이블을 정한다 | 테이블에서 읽으려면 필수 |
| WHERE | 조건에 맞는 행만 남긴다 | 선택 |
| ORDER BY | 결과를 정렬한다. ASC는 작은 값부터(오름차순), DESC는 큰 값부터(내림차순) | 선택 |
| LIMIT | 결과 행 수를 제한한다 | 선택(MySQL, PostgreSQL, SQLite 문법) |

`column1, column2, ...`는 실제 컬럼 이름을 쉼표로 이어 쓰라는 뜻이고, `ASC|DESC`는 둘 중 하나를 고르라는 뜻이다. SQL을 쓸 때 알아 둘 규칙은 다음과 같다.

- 키워드(SELECT, FROM 등)는 대소문자를 가리지 않는다. 읽기 쉽게 키워드는 대문자, 이름은 소문자로 쓰는 경우가 많다.
- 문자열 값은 작은따옴표로 감싼다('IT'). PostgreSQL에서 큰따옴표는 문자열이 아니라 컬럼 이름 같은 식별자를 뜻한다.
- 문장 끝에는 세미콜론(;)을 붙인다. `--` 뒤는 주석이다.

### 2.2 첫 쿼리

월급이 5000 이상인 직원의 이름과 월급을, 많이 받는 사람부터 3명만 뽑아 본다.

```sql
SELECT name, salary
FROM   employees
WHERE  salary >= 5000
ORDER BY salary DESC
LIMIT  3;
```

| name | salary |
|---|---|
| 최유진 | 8000.00 |
| 이서연 | 6100.00 |
| 김민준 | 5200.00 |

한 줄씩 읽으면 "employees 테이블에서(FROM), 월급이 5000 이상인 행만(WHERE), 이름과 월급 컬럼을(SELECT), 월급이 큰 순서로(ORDER BY ... DESC), 3행만(LIMIT 3)" 가져온다는 뜻이다.

::: tip SELECT * 대신 컬럼 이름을 쓴다
`SELECT *`는 모든 컬럼을 가져온다. 테이블을 처음 살펴볼 때는 편하지만 애플리케이션 코드에서는 필요한 컬럼만 적는다. 쓰지 않는 컬럼까지 읽어 네트워크와 메모리를 쓰고, 테이블에 컬럼이 추가되면 결과 모양이 바뀌고, 인덱스만 읽고 끝내는 최적화(커버링 인덱스, [16장](/study/database/16-index-strategy))를 쓸 수 없기 때문이다.
:::

### 2.3 논리적 실행 순서

SQL은 작성 순서와 실행 순서가 다르다. 실행 순서를 이해하면 쿼리 오류를 줄일 수 있다. 사람이 읽기 좋게 SELECT를 맨 앞에 쓰지만, 데이터베이스는 어느 테이블에서(FROM) 어떤 행을(WHERE) 가져올지부터 정한다.

![SELECT 문의 작성 순서와 논리적 실행 순서](/images/study-database/04-select-order-light.png)
![SELECT 문의 작성 순서와 논리적 실행 순서](/images/study-database/04-select-order-dark.png)

| 순서 | 절 | 하는 일 | 이 단계에서 결과는 |
|---|---|---|---|
| ① | FROM | 읽을 테이블을 정한다(JOIN 포함) | 테이블의 모든 행 |
| ② | WHERE | 조건이 TRUE인 행만 남긴다 | 행이 줄어든다 |
| ③ | GROUP BY | 같은 값을 가진 행끼리 묶는다 | 행이 묶음으로 바뀐다 |
| ④ | HAVING | 묶음 단위로 조건을 걸어 거른다 | 묶음이 줄어든다 |
| ⑤ | SELECT | 보일 컬럼과 식을 계산하고 별칭을 붙인다. DISTINCT도 여기서 적용한다 | 컬럼이 정해진다 |
| ⑥ | ORDER BY | 정렬한다 | 순서가 정해진다 |
| ⑦ | LIMIT | 앞에서부터 개수를 자른다 | 행 수가 정해진다 |

실제 쿼리로 단계를 따라가 본다. GROUP BY, HAVING, COUNT, AVG는 [7장](/study/database/07-aggregation)에서 자세히 다루니 여기서는 "부서별로 묶어서 인원과 평균 월급을 구한다"고만 이해하면 된다.

```sql
SELECT dept_id, COUNT(*) AS cnt, AVG(salary) AS avg_salary
FROM   employees
WHERE  salary >= 3000
GROUP BY dept_id
HAVING COUNT(*) >= 2
ORDER BY avg_salary DESC
LIMIT  1;
```

| dept_id | cnt | avg_salary |
|---|---|---|
| 2 | 2 | 6150.000000 |

이 결과가 나오기까지 행이 어떻게 줄어드는지 단계별로 보면 다음과 같다.

![실행 순서에 따라 6행이 1행으로 줄어드는 과정](/images/study-database/04-row-pipeline-light.png)
![실행 순서에 따라 6행이 1행으로 줄어드는 과정](/images/study-database/04-row-pipeline-dark.png)

① FROM employees: 1절의 6행 전체를 대상으로 잡는다.

② WHERE salary >= 3000: 월급 2500인 한지민이 빠져 5행이 남는다.

| emp_id | name | dept_id | salary |
|---|---|---|---|
| 1 | 김민준 | 1 | 5200.00 |
| 2 | 이서연 | 1 | 6100.00 |
| 3 | 박지훈 | 2 | 4300.00 |
| 4 | 최유진 | 2 | 8000.00 |
| 5 | 강이슬 | 3 | 3900.00 |

③ GROUP BY dept_id: 부서별로 묶여 3묶음이 된다. 묶음마다 인원(cnt)과 평균 월급(avg_salary)을 계산할 수 있다.

| dept_id | cnt | avg_salary |
|---|---|---|
| 1 | 2 | 5650.000000 |
| 2 | 2 | 6150.000000 |
| 3 | 1 | 3900.000000 |

④ HAVING COUNT(*) >= 2: 인원이 1명인 3번 부서가 빠져 2묶음이 남는다.

⑤ SELECT: dept_id, cnt, avg_salary 세 컬럼을 계산한다. 별칭 avg_salary가 이때 생긴다.

⑥ ORDER BY avg_salary DESC: 평균 월급이 큰 2번 부서(6150), 1번 부서(5650) 순서가 된다.

| dept_id | cnt | avg_salary |
|---|---|---|
| 2 | 2 | 6150.000000 |
| 1 | 2 | 5650.000000 |

⑦ LIMIT 1: 맨 앞 한 행(2번 부서)만 남아 처음에 본 결과가 된다.

이 순서는 "결과가 어떻게 정의되는가"를 설명하는 논리적인 순서다. 실제로는 옵티마이저가 결과가 같은 범위에서 실행 방법을 바꾼다. 예를 들어 ORDER BY 컬럼에 인덱스가 있으면 정렬하지 않고 인덱스 순서대로 읽어 LIMIT 개수만큼만 읽고 멈춘다. 실제 실행 방법은 [14장 실행 계획](/study/database/14-execution-plan)에서 다룬다.

### 2.4 별칭은 어느 절에서 쓸 수 있나

SELECT 절의 별칭(alias)은 ORDER BY에서는 사용할 수 있지만, WHERE에서는 사용할 수 없다. WHERE가 SELECT보다 먼저 처리되어, WHERE를 평가하는 시점에는 별칭이 아직 만들어지지 않았기 때문이다. 옛 글은 이유를 "FROM이 가장 먼저 처리되기 때문"이라고 적었는데, 정확한 이유는 SELECT보다 먼저 처리되는 WHERE에서 별칭이 아직 없다는 것이다.

연봉(월급 × 12)이 60000보다 큰 직원을 별칭으로 찾아 본다.

```sql
SELECT emp_id, salary * 12 AS annual_salary
FROM   employees
WHERE  annual_salary > 60000;
```

```text
MySQL 8.4:      ERROR 1054 (42S22): Unknown column 'annual_salary' in 'where clause'
PostgreSQL 18:  ERROR:  column "annual_salary" does not exist
```

식을 WHERE에 다시 쓰면 된다.

```sql
SELECT emp_id, salary * 12 AS annual_salary
FROM   employees
WHERE  salary * 12 > 60000;
```

| emp_id | annual_salary |
|---|---|
| 1 | 62400.00 |
| 2 | 73200.00 |
| 4 | 96000.00 |

식이 길어 두 번 쓰기 싫으면 별칭을 만드는 쿼리를 서브쿼리로 감싸고, 바깥 쿼리의 WHERE에서 별칭을 쓴다. 바깥 쿼리 입장에서 annual_salary는 이미 만들어진 컬럼이기 때문이다. 결과는 위와 같은 3행이다.

```sql
SELECT *
FROM (SELECT emp_id, salary * 12 AS annual_salary FROM employees) AS t
WHERE annual_salary > 60000;
```

절마다 별칭을 쓸 수 있는지는 DBMS마다 조금 다르다. 세 DBMS에서 실행해 확인한 결과다.

| 별칭을 쓴 곳 | PostgreSQL 18 | MySQL 8.4 | SQLite 3.43 |
|---|---|---|---|
| WHERE | 오류 | 오류(ERROR 1054) | 동작(SQLite만의 확장) |
| GROUP BY | 동작 | 동작 | 동작 |
| HAVING | 오류 | 동작(MySQL의 확장) | 동작 |
| ORDER BY | 동작 | 동작 | 동작 |

옛 글은 "WHERE나 HAVING에서는 사용할 수 없다"고 적었다. 표준 SQL과 PostgreSQL에서는 맞지만 MySQL은 HAVING에서 별칭을 허용한다. 여러 DBMS에서 똑같이 동작하게 하려면 별칭은 ORDER BY에서만 쓰고, 나머지 절에는 식을 다시 쓰는 습관이 안전하다.

## 3. WHERE: 조건으로 행 고르기

이 절에서는 WHERE에 쓰는 비교 연산자, 패턴 검색(LIKE), 논리 연산자(AND, OR, NOT)를 익히고, 마지막으로 초보자가 가장 많이 틀리는 NULL 비교를 다룬다.

### 3.1 비교 연산자

| 연산자 | 설명 | 예시 |
|--------|------|------|
| `=` | 같다 | `WHERE age = 25` |
| `<>` / `!=` | 같지 않다 | `WHERE status <> 'DELETED'` |
| `>`, `<` | 크다, 작다 | `WHERE salary > 3000` |
| `>=`, `<=` | 크거나 같다, 작거나 같다 | `WHERE age >= 18` |
| `BETWEEN a AND b` | a 이상 b 이하 | `WHERE age BETWEEN 20 AND 30` |
| `IN (...)` | 목록 중 하나 | `WHERE dept IN ('HR', 'IT')` |
| `LIKE` | 패턴 매칭 | `WHERE name LIKE '김%'` |
| `IS NULL` | NULL 여부 | `WHERE phone IS NULL` |
| `IS NOT NULL` | NULL이 아닌지 여부 | `WHERE email IS NOT NULL` |

`<>`가 표준 문법이고 `!=`도 MySQL, PostgreSQL, SQLite가 모두 받는다. 실습 데이터로 BETWEEN과 IN을 실행해 본다.

```sql
SELECT name, salary
FROM   employees
WHERE  salary BETWEEN 4300 AND 6100;
```

| name | salary |
|---|---|
| 김민준 | 5200.00 |
| 이서연 | 6100.00 |
| 박지훈 | 4300.00 |

BETWEEN은 양 끝 값을 포함한다. 4300(박지훈)과 6100(이서연)이 결과에 들어 있다. `salary >= 4300 AND salary <= 6100`과 같다.

```sql
SELECT name, dept_id
FROM   employees
WHERE  dept_id IN (2, 3);
```

| name | dept_id |
|---|---|
| 박지훈 | 2 |
| 최유진 | 2 |
| 강이슬 | 3 |

IN은 `dept_id = 2 OR dept_id = 3`을 짧게 쓴 것이다.

### 3.2 LIKE 패턴

LIKE는 문자열이 패턴과 맞는지 본다. 패턴에는 아무 글자나 대신하는 와일드카드 두 개를 쓴다.

| 와일드카드 | 의미 | 예시 |
|-----------|------|------|
| `%` | 0개 이상의 임의 문자 | `'%SQL%'`: SQL 포함하는 모든 값 |
| `_` | 정확히 1개의 임의 문자 | `'_이_'`: 3글자이고 가운데가 '이'인 값 |

```sql
SELECT name FROM employees WHERE name LIKE '김%';    -- '김'으로 시작
SELECT name FROM employees WHERE name LIKE '_이_';   -- 3글자, 가운데가 '이'
SELECT name FROM employees WHERE name LIKE '%지%';   -- 어디든 '지'가 들어 있음
```

| 패턴 | 결과 |
|---|---|
| `'김%'` | 김민준 |
| `'_이_'` | 강이슬 |
| `'%지%'` | 박지훈, 한지민 |

'이서연'은 '이'로 시작하므로 `'_이_'`(가운데가 '이')에 맞지 않는다. `_`는 정확히 한 글자라서 글자 수까지 맞아야 한다.

LIKE를 쓸 때 DBMS마다 다른 점이 있다.

| 항목 | MySQL 8.4 | PostgreSQL 18 | SQLite 3.43 |
|---|---|---|---|
| `'Apple' LIKE 'a%'` | 1(참). 기본 콜레이션이 대소문자를 구분하지 않는다 | f(거짓). 대소문자를 구분한다 | 1(참). 영문 대소문자를 구분하지 않는다 |
| 대소문자 무시 검색 | 기본 동작 | `ILIKE` 사용 | 기본 동작 |
| `%`, `_` 자체를 찾기 | `'50\%'` 또는 `ESCAPE` | `'50\%'` 또는 `ESCAPE` | `ESCAPE`만 동작 |

`%`나 `_` 글자 자체를 찾으려면 `LIKE '50!%' ESCAPE '!'`처럼 이스케이프 문자를 정해 주는 형태가 세 DBMS에서 모두 동작한다. 콜레이션(collation)은 문자를 비교하고 정렬하는 규칙이다.

::: warning '%키워드'는 인덱스를 타지 못한다
`LIKE '김%'`처럼 앞부분이 정해진 패턴은 인덱스에서 '김'으로 시작하는 구간만 읽는다. `LIKE '%민준'`처럼 앞에 `%`가 오면 시작 위치를 정할 수 없어 모든 행을 훑는다. 행이 많은 테이블에서 이런 검색이 느린 이유와 대안은 면접 질문 Q7, [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used), [LIKE 검색 최적화 글](/posts/database/2025-09-30-likesearch)에서 다룬다.
:::

### 3.3 논리 연산자

조건 여러 개를 AND(모두 참), OR(하나라도 참), NOT(반대)으로 잇는다. 아래 원래 예제는 부서를 번호(dept_id) 대신 이름(dept)으로 가진 employees를 쓴다. 내용은 실습 데이터와 같고 dept_id 자리에 부서 이름이 들어 있다.

```sql
-- AND: 두 조건 모두 참
SELECT * FROM employees WHERE dept = 'IT' AND salary > 5000;

-- OR: 하나 이상 참
SELECT * FROM employees WHERE dept = 'IT' OR dept = 'HR';

-- NOT: 조건 부정
SELECT * FROM employees WHERE NOT dept = 'IT';
```

입력 데이터(이 예제의 employees)

| emp_id | name | dept | salary |
|---|---|---|---|
| 1 | 김민준 | IT | 5200.00 |
| 2 | 이서연 | IT | 6100.00 |
| 3 | 박지훈 | Marketing | 4300.00 |
| 4 | 최유진 | Marketing | 8000.00 |
| 5 | 강이슬 | HR | 3900.00 |
| 6 | 한지민 | NULL | 2500.00 |

AND의 결과

| emp_id | name | dept | salary |
|---|---|---|---|
| 1 | 김민준 | IT | 5200.00 |
| 2 | 이서연 | IT | 6100.00 |

OR의 결과

| emp_id | name | dept | salary |
|---|---|---|---|
| 1 | 김민준 | IT | 5200.00 |
| 2 | 이서연 | IT | 6100.00 |
| 5 | 강이슬 | HR | 3900.00 |

NOT의 결과

| emp_id | name | dept | salary |
|---|---|---|---|
| 3 | 박지훈 | Marketing | 4300.00 |
| 4 | 최유진 | Marketing | 8000.00 |
| 5 | 강이슬 | HR | 3900.00 |

NOT의 결과에 한지민이 없다. "IT가 아닌 사람"이니 부서가 없는 한지민도 나올 것 같지만, dept가 NULL이면 `dept = 'IT'`가 UNKNOWN이고 `NOT UNKNOWN`도 UNKNOWN이라 걸러진다. 이유는 3.4절에서 다룬다.

AND와 OR를 섞을 때는 우선순위를 조심한다. AND가 OR보다 먼저 묶인다. "IT나 HR 부서이면서 월급이 5500보다 큰 사람"을 괄호 없이 쓰면 뜻이 달라진다.

```sql
-- 괄호 없음: dept = 'IT' OR (dept = 'HR' AND salary > 5500)으로 해석된다
SELECT * FROM employees WHERE dept = 'IT' OR dept = 'HR' AND salary > 5500;

-- 괄호 있음: 의도한 대로
SELECT * FROM employees WHERE (dept = 'IT' OR dept = 'HR') AND salary > 5500;
```

| 쿼리 | 결과 |
|---|---|
| 괄호 없음 | 김민준(IT, 5200), 이서연(IT, 6100) |
| 괄호 있음 | 이서연(IT, 6100) |

괄호가 없으면 IT 부서는 월급과 상관없이 모두 나온다. AND와 OR를 함께 쓸 때는 항상 괄호로 의도를 밝힌다.

### 3.4 NULL 비교와 3값 논리

이 절은 이 장에서 가장 중요하다. NULL을 잘못 비교하면 오류 없이 엉뚱한 결과가 나오기 때문이다.

NULL은 "값이 없다" 또는 "값을 모른다"는 표시다. 설문지에서 나이 칸을 비워 둔 사람을 떠올리면 된다. 그 사람의 나이가 30인지 물으면 "모른다"가 답이다. 빈칸끼리 같은 나이인지 물어도 "모른다"가 답이다. SQL도 같다. NULL과 무엇을 비교하든 결과는 참(TRUE)도 거짓(FALSE)도 아닌 UNKNOWN이 된다. 0이나 빈 문자열('')은 "0이라는 값", "빈 글자라는 값"이 있는 것이므로 NULL과 다르다.

먼저 NULL이 섞인 비교가 어떤 값이 되는지 직접 본다.

```sql
SELECT NULL = NULL AS a, NULL <> 1 AS b, NULL + 100 AS c, NULL IS NULL AS d;
```

| a | b | c | d |
|---|---|---|---|
| NULL | NULL | NULL | 1 |

NULL끼리 비교해도(a) NULL과 다른지 물어도(b) 결과는 NULL(UNKNOWN)이다. 계산에 NULL이 섞여도 결과가 NULL이다(c). NULL인지 물을 때는 `IS NULL`을 쓰고, 그 결과만 1(참)로 나왔다(d). MySQL은 참을 1, 거짓을 0으로 보여 준다. PostgreSQL은 t, f로 보여 준다.

WHERE는 조건이 TRUE인 행만 남기고 FALSE와 UNKNOWN은 모두 버린다. 그래서 다음과 같은 결과가 나온다.

![WHERE dept_id <> 1을 평가할 때 각 행의 TRUE, FALSE, UNKNOWN 결과](/images/study-database/04-where-unknown-light.png)
![WHERE dept_id <> 1을 평가할 때 각 행의 TRUE, FALSE, UNKNOWN 결과](/images/study-database/04-where-unknown-dark.png)

| 쿼리 | 결과 | 설명 |
|---|---|---|
| `WHERE dept_id = NULL` | (결과 없음, 0행) | 모든 행에서 UNKNOWN |
| `WHERE dept_id IS NULL` | 한지민 | NULL인지 묻는 올바른 방법 |
| `WHERE dept_id <> 1` | 박지훈, 최유진, 강이슬 | 한지민은 `NULL <> 1`이 UNKNOWN이라 빠진다 |
| `WHERE dept_id IS NOT NULL` | 김민준, 이서연, 박지훈, 최유진, 강이슬 | NULL이 아닌 5행 |

`WHERE dept_id = NULL`은 문법 오류가 나지 않고 조용히 0행을 돌려준다는 점이 위험하다. "1번 부서가 아닌 사람"에 부서 없는 사람까지 넣고 싶다면 `WHERE dept_id <> 1 OR dept_id IS NULL`로 쓴다.

조건을 AND, OR, NOT으로 이을 때 UNKNOWN이 섞이면 다음 규칙을 따른다. 이것을 3값 논리(three-valued logic)라고 한다.

| A | B | A AND B | A OR B |
|---|---|---|---|
| TRUE | UNKNOWN | UNKNOWN | TRUE |
| FALSE | UNKNOWN | FALSE | UNKNOWN |
| UNKNOWN | UNKNOWN | UNKNOWN | UNKNOWN |

| A | NOT A |
|---|---|
| TRUE | FALSE |
| FALSE | TRUE |
| UNKNOWN | UNKNOWN |

외우기 쉽게 정리하면 이렇다. AND는 하나라도 FALSE면 FALSE다(다른 쪽을 몰라도 결론이 난다). OR는 하나라도 TRUE면 TRUE다. 그 밖에 UNKNOWN이 끼면 UNKNOWN이다. 표의 일부를 MySQL에서 실행해 확인했다.

```sql
SELECT TRUE AND NULL, FALSE AND NULL, TRUE OR NULL, FALSE OR NULL, NOT NULL;
```

| TRUE AND NULL | FALSE AND NULL | TRUE OR NULL | FALSE OR NULL | NOT NULL |
|---|---|---|---|---|
| NULL | 0 | 1 | NULL | NULL |

#### NOT IN과 NULL의 함정

3값 논리를 모르면 가장 크게 당하는 곳이 NOT IN이다.

```sql
SELECT name, dept_id FROM employees WHERE dept_id NOT IN (1);
SELECT name, dept_id FROM employees WHERE dept_id NOT IN (1, NULL);
```

| 쿼리 | 결과 |
|---|---|
| `NOT IN (1)` | 박지훈(2), 최유진(2), 강이슬(3) |
| `NOT IN (1, NULL)` | (결과 없음, 0행) |

`dept_id NOT IN (1, NULL)`은 `dept_id <> 1 AND dept_id <> NULL`과 같다. 뒤쪽 `dept_id <> NULL`이 어느 행에서나 UNKNOWN이므로, AND 전체는 FALSE이거나 UNKNOWN이 될 뿐 TRUE가 될 수 없다. 그래서 0행이다. 반대로 `IN (1, NULL)`은 OR로 풀리므로 dept_id가 1인 김민준, 이서연은 정상으로 나온다.

목록을 직접 적을 때는 NULL을 넣을 일이 드물지만, 서브쿼리로 목록을 만들면 모르는 사이에 NULL이 섞인다. 월급이 4000 미만인 직원이 있는 부서를 빼고 부서 목록을 뽑아 보자.

```sql
SELECT dept_id, dept_name FROM departments
WHERE  dept_id NOT IN (SELECT dept_id FROM employees WHERE salary < 4000);
```

서브쿼리 결과는 3(강이슬)과 NULL(한지민)이다. NULL이 섞였으므로 바깥 쿼리 결과는 0행이다. MySQL, PostgreSQL, SQLite 모두 같았다. NOT EXISTS로 바꾸면 의도대로 나온다.

```sql
SELECT d.dept_id, d.dept_name FROM departments d
WHERE  NOT EXISTS (SELECT 1 FROM employees e
                   WHERE e.salary < 4000 AND e.dept_id = d.dept_id);
```

| dept_id | dept_name |
|---|---|
| 1 | IT |
| 2 | Marketing |

서브쿼리와 EXISTS는 [6장 서브쿼리](/study/database/06-subquery)에서 자세히 다룬다.

### 3.5 NULL을 값처럼 비교하기 (심화)

::: info 처음 읽는다면
이 절은 NULL끼리도 같은 값으로 비교하고 싶을 때 쓰는 연산자다. DBMS마다 문법이 달라 처음에는 건너뛰어도 된다.
:::

"NULL과 NULL은 같다"고 보고 비교하는 연산자가 있다. 둘 다 NULL이면 참, 한쪽만 NULL이면 거짓이 되어 UNKNOWN이 생기지 않는다.

| DBMS | 같다 | 다르다 |
|---|---|---|
| 표준 SQL, PostgreSQL 18 | `a IS NOT DISTINCT FROM b` | `a IS DISTINCT FROM b` |
| MySQL 8.4 | `a <=> b` | `NOT (a <=> b)` |
| SQLite 3.43 | `a IS b` | `a IS NOT b` |

MySQL 8.4.13은 `IS DISTINCT FROM`을 받지 않아 문법 오류가 났다. `NULL <=> NULL`은 1, `1 <=> NULL`은 0이다. 세 DBMS에서 "1번 부서가 아닌 사람"을 이 연산자로 구하면 한지민까지 4명이 나왔다.

```sql
SELECT name, dept_id FROM employees WHERE NOT (dept_id <=> 1);         -- MySQL
SELECT name, dept_id FROM employees WHERE dept_id IS DISTINCT FROM 1;   -- PostgreSQL
```

| name | dept_id |
|---|---|
| 박지훈 | 2 |
| 최유진 | 2 |
| 강이슬 | 3 |
| 한지민 | NULL |

## 4. 정렬과 제한: ORDER BY, LIMIT, DISTINCT

이 절에서는 결과를 원하는 순서로 정렬하고, 몇 개씩 잘라 페이지로 나누고, 겹치는 값을 없애는 법을 본다.

### 4.1 ORDER BY: 정렬

```sql
-- 단일 컬럼 오름차순 정렬 (ASC는 기본값이므로 생략 가능)
SELECT * FROM employees ORDER BY salary ASC;

-- 내림차순 정렬
SELECT * FROM employees ORDER BY salary DESC;

-- 다중 컬럼 정렬: dept_id 오름차순, 같은 부서 내에서 salary 내림차순
SELECT * FROM employees ORDER BY dept_id ASC, salary DESC;

-- 별칭(alias)으로 정렬
SELECT emp_id, salary * 12 AS annual_salary
FROM   employees
ORDER BY annual_salary DESC;
```

첫 번째 쿼리(salary 오름차순)의 결과다.

| emp_id | name | dept_id | job_title | salary | hire_date |
|---|---|---|---|---|---|
| 6 | 한지민 | NULL | 인턴 | 2500.00 | 2024-02-01 |
| 5 | 강이슬 | 3 | 인사 담당 | 3900.00 | 2022-01-10 |
| 3 | 박지훈 | 2 | 마케터 | 4300.00 | 2018-11-20 |
| 1 | 김민준 | 1 | 개발자 | 5200.00 | 2019-03-02 |
| 2 | 이서연 | 1 | 개발자 | 6100.00 | 2021-07-15 |
| 4 | 최유진 | 2 | 팀장 | 8000.00 | 2016-05-09 |

두 번째 쿼리(salary 내림차순)는 이 표를 정확히 거꾸로 한 순서(최유진 8000부터 한지민 2500까지)로 나왔다.

세 번째 쿼리는 dept_id로 먼저 정렬하고, dept_id가 같은 행끼리는 salary가 큰 순서로 정렬한다.

| emp_id | name | dept_id | job_title | salary | hire_date |
|---|---|---|---|---|---|
| 6 | 한지민 | NULL | 인턴 | 2500.00 | 2024-02-01 |
| 2 | 이서연 | 1 | 개발자 | 6100.00 | 2021-07-15 |
| 1 | 김민준 | 1 | 개발자 | 5200.00 | 2019-03-02 |
| 4 | 최유진 | 2 | 팀장 | 8000.00 | 2016-05-09 |
| 3 | 박지훈 | 2 | 마케터 | 4300.00 | 2018-11-20 |
| 5 | 강이슬 | 3 | 인사 담당 | 3900.00 | 2022-01-10 |

네 번째 쿼리는 SELECT에서 만든 별칭으로 정렬한다. ORDER BY는 SELECT 다음에 처리되므로 별칭을 쓸 수 있다.

| emp_id | annual_salary |
|---|---|
| 4 | 96000.00 |
| 2 | 73200.00 |
| 1 | 62400.00 |
| 3 | 51600.00 |
| 5 | 46800.00 |
| 6 | 30000.00 |

세 번째 결과에서 dept_id가 NULL인 한지민이 맨 앞에 왔다. NULL을 어디에 둘지는 DBMS마다 다르다. PostgreSQL에서 같은 쿼리를 실행하자 한지민이 맨 뒤에 왔다.

| DBMS | 오름차순(ASC)에서 NULL 위치 | 위치를 바꾸는 법 |
|---|---|---|
| MySQL 8.4 | 맨 앞 | `ORDER BY dept_id IS NULL, dept_id`로 NULL을 뒤로 보낸다 |
| PostgreSQL 18 | 맨 뒤 | `ORDER BY dept_id NULLS FIRST` 또는 `NULLS LAST` |
| SQLite 3.43 | 맨 앞 | `NULLS FIRST` 또는 `NULLS LAST` |

MySQL의 `dept_id IS NULL`은 NULL이면 1, 아니면 0이 되므로, 이 값으로 먼저 정렬하면 NULL인 행이 뒤로 간다.

::: warning ORDER BY가 없으면 순서는 보장되지 않는다
ORDER BY를 쓰지 않은 결과가 기본 키 순서로 나오는 것처럼 보여도 우연일 뿐이다. 같은 쿼리도 실행 계획이나 DBMS가 바뀌면 순서가 달라진다. 4.3절의 DISTINCT 예에서 MySQL과 PostgreSQL이 서로 다른 순서로 결과를 냈다. 또 정렬 키가 같은 행끼리의 순서도 정해지지 않으므로, 페이지를 나눌 때는 emp_id처럼 겹치지 않는 컬럼을 마지막 정렬 키로 붙인다.
:::

### 4.2 LIMIT / OFFSET: 결과 수 제한

```sql
-- 상위 10개만 조회
SELECT * FROM employees ORDER BY salary DESC LIMIT 10;

-- 11번째부터 20번째까지 조회 (OFFSET은 건너뛸 행 수)
SELECT * FROM employees ORDER BY salary DESC LIMIT 10 OFFSET 10;

-- 페이지네이션 패턴 (페이지 크기 = 10, page = 3)
-- OFFSET = (page - 1) * page_size = (3 - 1) * 10 = 20
SELECT * FROM employees ORDER BY emp_id LIMIT 10 OFFSET 20;
```

실습 테이블은 6행뿐이라 첫 쿼리는 6행 전부(salary 내림차순)를, 두 번째와 세 번째 쿼리는 0행을 돌려준다. 건너뛸 행이 남지 않기 때문이다. 페이지 크기를 2로 줄여 실행하면 페이지가 나뉘는 모습이 보인다.

```sql
SELECT emp_id, name FROM employees ORDER BY emp_id LIMIT 2 OFFSET 0;   -- 1페이지
SELECT emp_id, name FROM employees ORDER BY emp_id LIMIT 2 OFFSET 2;   -- 2페이지
SELECT emp_id, name FROM employees ORDER BY emp_id LIMIT 2 OFFSET 4;   -- 3페이지
```

| 페이지 | OFFSET | 결과 |
|---|---|---|
| 1 | 0 | 1 김민준, 2 이서연 |
| 2 | 2 | 3 박지훈, 4 최유진 |
| 3 | 4 | 5 강이슬, 6 한지민 |

LIMIT 문법은 DBMS마다 다르다.

| 문법 | MySQL 8.4 | PostgreSQL 18 | SQLite 3.43 |
|---|---|---|---|
| `LIMIT 2 OFFSET 2` | 동작 | 동작 | 동작 |
| `LIMIT 2, 2`(앞 숫자가 OFFSET) | 동작 | 오류(LIMIT #,# syntax is not supported) | 동작 |
| `OFFSET 2 ROWS FETCH FIRST 2 ROWS ONLY`(표준 SQL) | 문법 오류 | 동작 | 문법 오류 |

Oracle과 SQL Server도 표준에 가까운 `OFFSET ... FETCH` 문법을 쓴다.

OFFSET이 커질수록 쿼리 성능이 저하된다. 대용량 테이블의 페이지네이션에는 커서(Cursor) 기반 페이지네이션을 검토한다. OFFSET 10000은 1만 행을 건너뛰어 주는 것이 아니라, 1만 행을 실제로 읽고 버린 뒤 다음 행부터 돌려주기 때문이다.

![OFFSET 방식은 앞 행을 모두 읽고 버리고, 키셋 방식은 인덱스로 바로 찾아간다](/images/study-database/04-offset-keyset-light.png)
![OFFSET 방식은 앞 행을 모두 읽고 버리고, 키셋 방식은 인덱스로 바로 찾아간다](/images/study-database/04-offset-keyset-dark.png)

20만 행 테이블에서 마지막 페이지를 두 방법으로 읽어 비교했다(MySQL 8.4.13 Docker 컨테이너, id가 기본 키).

```sql
-- OFFSET 방식
SELECT id, title FROM page_test ORDER BY id LIMIT 10 OFFSET 199990;
-- 키셋 방식: 앞 페이지의 마지막 id(199990)를 기억해 두었다가 그다음부터 읽는다
SELECT id, title FROM page_test WHERE id > 199990 ORDER BY id LIMIT 10;
```

| 방식 | 걸린 시간(2회) | 실제로 읽은 행(EXPLAIN ANALYZE) |
|---|---|---|
| OFFSET 199990 | 0.03초, 0.02초 | 200,000행 |
| `WHERE id > 199990` | 0.00초, 0.00초 | 10행 |

키셋(keyset) 페이지네이션은 "마지막으로 본 키 다음부터 n개"를 가져오는 방식이고, 커서 기반 페이지네이션이라고도 부른다. 실습 테이블로 쓰면 2페이지(마지막 id 4)의 다음 페이지는 다음과 같다.

```sql
SELECT emp_id, name FROM employees WHERE emp_id > 4 ORDER BY emp_id LIMIT 2;
```

| emp_id | name |
|---|---|
| 5 | 강이슬 |
| 6 | 한지민 |

키셋 방식은 몇 번째 페이지든 읽는 양이 같지만 "37페이지로 바로 가기"를 만들기 어렵다. 그래서 무한 스크롤이나 "다음" 버튼만 있는 화면에 잘 맞는다. 자세한 설계는 [DB 성능 최적화 4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring)에서 다룬다.

### 4.3 DISTINCT: 중복 제거

```sql
-- 중복 값을 제거하고 유일한 dept_id만 조회
SELECT DISTINCT dept_id FROM employees;

-- 여러 컬럼 조합의 중복 제거
SELECT DISTINCT dept_id, job_title FROM employees;
```

첫 번째 쿼리 결과

| dept_id |
|---|
| 1 |
| 2 |
| 3 |
| NULL |

두 번째 쿼리 결과

| dept_id | job_title |
|---|---|
| 1 | 개발자 |
| 2 | 마케터 |
| 2 | 팀장 |
| 3 | 인사 담당 |
| NULL | 인턴 |

- 첫 번째 쿼리에서 6행이 4행이 됐다. NULL도 하나의 값처럼 한 행으로 모였다.
- 두 번째 쿼리는 (dept_id, job_title) 조합이 겹치는 행만 지운다. 김민준과 이서연이 둘 다 (1, 개발자)라서 한 행이 됐고, 2번 부서는 직무가 달라 두 행이 남았다. DISTINCT는 맨 앞 컬럼 하나가 아니라 SELECT한 컬럼 전체에 적용된다.
- PostgreSQL에서 첫 번째 쿼리는 NULL, 3, 2, 1 순서로 나왔다. 순서가 필요하면 ORDER BY를 붙인다.

DISTINCT와 GROUP BY는 같은 결과를 낼 때가 있다. `SELECT dept_id FROM employees GROUP BY dept_id`도 1, 2, 3, NULL 네 행을 돌려준다. 겹치는 값만 없애려면 DISTINCT를, 묶음마다 개수나 합계를 구하려면 GROUP BY를 쓴다. 개수를 셀 때는 NULL 처리가 다르다는 점도 알아 둔다.

```sql
SELECT COUNT(DISTINCT dept_id) AS dept_cnt, COUNT(*) AS all_rows FROM employees;
```

| dept_cnt | all_rows |
|---|---|
| 3 | 6 |

DISTINCT 결과에는 NULL이 한 행으로 나오지만, `COUNT(DISTINCT dept_id)`는 NULL을 세지 않아 3이다.

## 5. 연산자와 함수

이 절에서는 SELECT 안에서 값을 계산하고 다듬는 연산자와 함수를 본다. 함수 이름과 동작이 DBMS마다 가장 많이 다른 영역이라, 원래 예제(MySQL 문법)의 결과와 함께 PostgreSQL과 다른 점을 표로 정리한다.

### 5.1 산술 연산

```sql
SELECT
    salary,
    salary * 12          AS annual_salary,
    salary * 1.1         AS raised_salary,
    salary - 1000        AS adjusted_salary,
    salary / 160         AS hourly_rate
FROM employees;
```

| salary | annual_salary | raised_salary | adjusted_salary | hourly_rate |
|---|---|---|---|---|
| 5200.00 | 62400.00 | 5720.000 | 4200.00 | 32.500000 |
| 6100.00 | 73200.00 | 6710.000 | 5100.00 | 38.125000 |
| 4300.00 | 51600.00 | 4730.000 | 3300.00 | 26.875000 |
| 8000.00 | 96000.00 | 8800.000 | 7000.00 | 50.000000 |
| 3900.00 | 46800.00 | 4290.000 | 2900.00 | 24.375000 |
| 2500.00 | 30000.00 | 2750.000 | 1500.00 | 15.625000 |

월급에 12를 곱해 연봉을, 1.1을 곱해 10% 인상액을, 160(한 달 근무 시간)으로 나눠 시급을 구했다. 결과의 소수점 자릿수는 DBMS가 계산 규칙에 따라 정한다.

::: warning 정수끼리 나누면 소수점 아래가 사라질 수 있다
나눗셈 결과는 DBMS와 타입에 따라 다르다.

| 식 | MySQL 8.4 | PostgreSQL 18 | SQLite 3.43 |
|---|---|---|---|
| `7 / 2` | 3.5000 | 3 | 3 |
| `salary / 160`(salary = 5200) | 32.500000 | 32.5000000000000000 | 32 |
| `7 * 1.0 / 2` | 3.50000 | 3.5000000000000000 | 3.5 |

PostgreSQL과 SQLite는 정수끼리 나누면 소수점 아래를 버린다. SQLite는 DECIMAL로 만든 컬럼이라도 값이 정수면 정수로 저장해 `salary / 160`까지 32가 됐다. 소수점까지 필요하면 한쪽에 1.0을 곱해 실수 계산으로 바꾼다.
:::

산술 연산에 NULL이 하나라도 섞이면 결과는 NULL이다. `5200 + NULL`도, `NULL * 0`도 NULL이다. 5.4절의 IFNULL, COALESCE가 이 문제를 푼다.

### 5.2 문자열 함수

이 예제의 employees는 이름(name) 외에 first_name, last_name, email, phone 컬럼을 가진다고 하자.

```sql
SELECT
    CONCAT(first_name, ' ', last_name) AS full_name,  -- 문자열 연결
    SUBSTRING(email, 1, 10)            AS email_short, -- 부분 문자열 (시작 인덱스=1)
    LENGTH(name)                       AS name_length, -- 문자열 길이 (바이트)
    CHAR_LENGTH(name)                  AS name_chars,  -- 문자 수
    UPPER(name)                        AS name_upper,  -- 대문자 변환
    LOWER(name)                        AS name_lower,  -- 소문자 변환
    TRIM(name)                         AS name_trim,   -- 앞뒤 공백 제거
    REPLACE(phone, '-', '')            AS phone_clean  -- 문자 치환
FROM employees;
```

입력 데이터

| emp_id | name | first_name | last_name | email | phone |
|---|---|---|---|---|---|
| 1 | 홍길동 | Gildong | Hong | gildong.hong@example.com | 010-1234-5678 |
| 2 | `' Alice '`(앞뒤 공백) | Alice | Kim | alice@example.com | NULL |

실행 결과(MySQL 8.4). 컬럼이 많아 행과 열을 바꿔 적었고, 공백이 보이도록 일부 값을 작은따옴표로 감쌌다.

| 별칭 | 1행 결과 | 2행 결과 |
|---|---|---|
| full_name | Gildong Hong | Alice Kim |
| email_short | gildong.ho | alice@exam |
| name_length | 9 | 7 |
| name_chars | 3 | 7 |
| name_upper | 홍길동 | `' ALICE '` |
| name_lower | 홍길동 | `' alice '` |
| name_trim | 홍길동 | `'Alice'` |
| phone_clean | 01012345678 | NULL |

- SUBSTRING의 시작 위치는 0이 아니라 1부터 센다. `SUBSTRING(email, 1, 10)`은 첫 글자부터 10글자다.
- LENGTH는 바이트 수, CHAR_LENGTH는 글자 수다. MySQL의 utf8mb4에서 한글 한 글자는 3바이트라 '홍길동'은 9바이트, 3글자다. 영문과 공백은 1바이트라 둘이 같다.
- UPPER, LOWER는 영문에만 효과가 있다. TRIM은 앞뒤 공백만 지우고 가운데 공백은 그대로 둔다.
- phone이 NULL인 2행은 REPLACE 결과도 NULL이다. 문자열 함수도 NULL을 넣으면 대개 NULL을 돌려준다.

DBMS마다 다른 점은 다음과 같다(각 DBMS에서 실행해 확인).

| 항목 | MySQL 8.4 | PostgreSQL 18 | SQLite 3.43 |
|---|---|---|---|
| `LENGTH('홍길동')` | 9(바이트) | 3(글자) | 3(글자) |
| 바이트 수 구하기 | `LENGTH(...)` → 9 | `OCTET_LENGTH(...)` → 9 | `LENGTH(CAST(... AS BLOB))` → 9 |
| `CONCAT('Alice', ' ', NULL)` | NULL | `'Alice '`(NULL을 건너뜀) | 함수 없음(no such function) |
| `'Alice' \|\| 'Kim'` | 0과 경고(\|\|를 OR로 해석) | AliceKim | AliceKim |
| `'Alice' \|\| NULL` | NULL(OR로 해석) | NULL | NULL |

MySQL에서 `||`는 기본으로 문자열 연결이 아니라 논리 OR다. `'Alice' || 'Kim'`을 실행하자 0과 함께 "곧 사라질 문법"이라는 경고가 나왔다. MySQL에서는 CONCAT을 쓰고, NULL을 건너뛰며 연결하려면 `CONCAT_WS(' ', 'Alice', NULL, 'Kim')`(결과 'Alice Kim')처럼 구분자를 지정하는 CONCAT_WS를 쓴다.

### 5.3 날짜 함수

아래는 MySQL 함수다. 2026-11-03에 실행한 결과이고, 컨테이너 시간대는 UTC다. 실행하는 날에 따라 값이 달라진다.

```sql
SELECT
    NOW()                              AS current_datetime,   -- 현재 날짜와 시간
    CURDATE()                          AS `current_date`,     -- 현재 날짜
    DATE_FORMAT(hire_date, '%Y-%m-%d') AS formatted_date,    -- 날짜 포맷 변환
    DATEDIFF(NOW(), hire_date)         AS days_employed,      -- 날짜 차이(일 수)
    DATE_ADD(hire_date, INTERVAL 1 YEAR) AS anniversary       -- 날짜 연산
FROM employees;
```

| current_datetime | current_date | formatted_date | days_employed | anniversary |
|---|---|---|---|---|
| 2026-11-03 08:46:45 | 2026-11-03 | 2019-03-02 | 2803 | 2020-03-02 |
| 2026-11-03 08:46:45 | 2026-11-03 | 2021-07-15 | 1937 | 2022-07-15 |
| 2026-11-03 08:46:45 | 2026-11-03 | 2018-11-20 | 2905 | 2019-11-20 |
| 2026-11-03 08:46:45 | 2026-11-03 | 2016-05-09 | 3830 | 2017-05-09 |
| 2026-11-03 08:46:45 | 2026-11-03 | 2022-01-10 | 1758 | 2023-01-10 |
| 2026-11-03 08:46:45 | 2026-11-03 | 2024-02-01 | 1006 | 2025-02-01 |

::: warning 예약어는 별칭으로 그냥 쓸 수 없다
옛 글은 `CURDATE() AS current_date`로 썼는데, MySQL 8.4에서 실행하면 ERROR 1064(문법 오류)가 난다. current_date가 SQL이 문법에 쓰려고 남겨 둔 예약어이기 때문이다. 위 예제처럼 백틱으로 감싸거나 today 같은 다른 이름을 쓴다. PostgreSQL은 백틱 대신 큰따옴표로 감싼다(`AS "current_date"`).
:::

DATE_FORMAT의 형식 문자를 바꾸면 원하는 모양으로 바꿀 수 있다. `%Y`는 네 자리 연도, `%m`은 두 자리 월, `%d`는 두 자리 일이다.

```sql
SELECT name,
       DATE_FORMAT(hire_date, '%Y년 %m월 %d일') AS hired_kr,
       DATE_FORMAT(hire_date, '%y/%c/%e')      AS hired_short
FROM   employees WHERE emp_id IN (1, 6);
```

| name | hired_kr | hired_short |
|---|---|---|
| 김민준 | 2019년 03월 02일 | 19/3/2 |
| 한지민 | 2024년 02월 01일 | 24/2/1 |

날짜 함수는 DBMS마다 이름이 가장 많이 다른 영역이다. PostgreSQL 열은 18.6에서 실행해 같은 값을 얻었다.

| 하려는 일 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| 현재 날짜와 시각 | `NOW()` | `NOW()` |
| 오늘 날짜 | `CURDATE()` 또는 `CURRENT_DATE` | `CURRENT_DATE` |
| 날짜를 문자열로 | `DATE_FORMAT(hire_date, '%Y-%m-%d')` | `TO_CHAR(hire_date, 'YYYY-MM-DD')` |
| 두 날짜 사이의 일 수 | `DATEDIFF(NOW(), hire_date)` | `CURRENT_DATE - hire_date` |
| 1년 뒤 | `DATE_ADD(hire_date, INTERVAL 1 YEAR)` | `hire_date + INTERVAL '1 year'` |

PostgreSQL에서 DATE에 INTERVAL을 더하면 시각까지 붙은 값(2020-03-02 00:00:00)이 나온다.

### 5.4 조건 함수: CASE, COALESCE, IFNULL

조건에 따라 다른 값을 내는 함수다. 프로그래밍 언어의 if 문과 비슷하다.

#### CASE WHEN

CASE는 두 가지 형태가 있다. 단순 CASE는 값 하나를 여러 후보와 같은지 비교하고, 검색 CASE는 WHEN마다 조건식을 따로 쓴다.

```sql
-- 단순 CASE
SELECT name,
       CASE dept_id
           WHEN 1 THEN 'Engineering'
           WHEN 2 THEN 'Marketing'
           ELSE 'Other'
       END AS dept_name
FROM employees;

-- 검색 CASE
SELECT name, salary,
       CASE
           WHEN salary >= 8000 THEN 'High'
           WHEN salary >= 5000 THEN 'Medium'
           ELSE 'Low'
       END AS salary_grade
FROM employees;
```

단순 CASE 결과

| name | dept_name |
|---|---|
| 김민준 | Engineering |
| 이서연 | Engineering |
| 박지훈 | Marketing |
| 최유진 | Marketing |
| 강이슬 | Other |
| 한지민 | Other |

검색 CASE 결과

| name | salary | salary_grade |
|---|---|---|
| 김민준 | 5200.00 | Medium |
| 이서연 | 6100.00 | Medium |
| 박지훈 | 4300.00 | Low |
| 최유진 | 8000.00 | High |
| 강이슬 | 3900.00 | Low |
| 한지민 | 2500.00 | Low |

- WHEN은 위에서부터 차례로 검사해 처음 맞는 것 하나만 쓴다. 최유진(8000)은 `salary >= 5000`에도 맞지만 앞의 `>= 8000`에서 먼저 걸려 High가 됐다. 그래서 범위 조건은 큰 값부터 적는다.
- ELSE를 빼면 맞는 WHEN이 없을 때 NULL이 나온다. `CASE dept_id WHEN 1 THEN 'Engineering' END`로 실행하자 박지훈과 한지민은 NULL이었다.

단순 CASE로 NULL을 찾으려 하면 함정에 빠진다. `CASE dept_id WHEN NULL THEN ...`은 내부적으로 `dept_id = NULL`을 검사하므로 절대 맞지 않는다.

```sql
SELECT name, dept_id,
       CASE dept_id WHEN NULL THEN '부서 없음' ELSE '부서 있음' END AS wrong,
       CASE WHEN dept_id IS NULL THEN '부서 없음' ELSE '부서 있음' END AS correct
FROM   employees WHERE emp_id IN (1, 6);
```

| name | dept_id | wrong | correct |
|---|---|---|---|
| 김민준 | 1 | 부서 있음 | 부서 있음 |
| 한지민 | NULL | 부서 있음 | 부서 없음 |

NULL을 검사할 때는 검색 CASE에 `IS NULL`을 쓴다.

#### COALESCE: 첫 번째 비NULL 값 반환

COALESCE(a, b, c, ...)는 인자를 앞에서부터 보며 처음으로 NULL이 아닌 값을 돌려준다. 표준 SQL 함수라서 MySQL, PostgreSQL, SQLite 모두 같다.

```sql
-- phone이 NULL이면 mobile, 둘 다 NULL이면 'N/A' 반환
SELECT name, COALESCE(phone, mobile, 'N/A') AS contact
FROM employees;
```

입력 데이터(이 예제의 employees)

| emp_id | name | phone | mobile |
|---|---|---|---|
| 1 | 김민준 | 02-111-2222 | 010-1111-2222 |
| 2 | 이서연 | NULL | 010-3333-4444 |
| 3 | 박지훈 | NULL | NULL |

| name | contact |
|---|---|
| 김민준 | 02-111-2222 |
| 이서연 | 010-3333-4444 |
| 박지훈 | N/A |

#### IFNULL: NULL 대체 (MySQL)

IFNULL(a, b)는 a가 NULL이면 b를, 아니면 a를 돌려준다. 인자가 두 개뿐인 COALESCE라고 보면 된다.

```sql
-- bonus가 NULL이면 0으로 대체
SELECT name, salary + IFNULL(bonus, 0) AS total_pay
FROM employees;
```

입력 데이터(이 예제의 employees)

| emp_id | name | salary | bonus |
|---|---|---|---|
| 1 | 김민준 | 5200.00 | 500.00 |
| 2 | 이서연 | 6100.00 | NULL |
| 3 | 박지훈 | 4300.00 | 0.00 |

| name | total_pay |
|---|---|
| 김민준 | 5700.00 |
| 이서연 | 6100.00 |
| 박지훈 | 4300.00 |

IFNULL 없이 `salary + bonus`로 계산하면 이서연의 total_pay가 NULL이 된다. 산술 연산에 NULL이 섞이면 결과가 NULL이 되기 때문이다. 보너스가 없을 뿐인데 총급여가 사라지는 셈이다.

![IFNULL과 COALESCE가 NULL을 만났을 때 값을 고르는 흐름](/images/study-database/04-null-functions-light.png)
![IFNULL과 COALESCE가 NULL을 만났을 때 값을 고르는 흐름](/images/study-database/04-null-functions-dark.png)

NULL을 다루는 함수는 DBMS마다 이름이 다르다.

| 함수 | 뜻 | 쓸 수 있는 곳 |
|---|---|---|
| `COALESCE(a, b, ...)` | 처음으로 NULL이 아닌 값 | 표준. MySQL, PostgreSQL, SQLite, Oracle, SQL Server |
| `IFNULL(a, b)` | a가 NULL이면 b | MySQL, SQLite. PostgreSQL에는 없다(실행하면 함수가 없다는 오류가 난다) |
| `NVL(a, b)` | 같은 뜻 | Oracle |
| `ISNULL(a, b)` | 같은 뜻 | SQL Server |
| `NULLIF(a, b)` | a와 b가 같으면 NULL, 아니면 a | 표준. 0으로 나누기 방지에 쓴다 |

NULLIF는 반대로 NULL을 만든다. `100 / NULLIF(0, 0)`은 분모가 NULL이 되어 결과가 NULL이다. PostgreSQL에서 `100 / 0`은 `ERROR: division by zero`로 쿼리 전체가 실패하므로, 분모가 0일 수 있는 계산을 NULLIF로 감싸 오류 대신 NULL을 받는다(MySQL은 `100 / 0`에 경고와 함께 NULL을 돌려준다). 여러 DBMS를 쓸 일이 있다면 COALESCE를 기본으로 쓰는 편이 옮기기 쉽다.

## 6. DML: 데이터를 넣고, 고치고, 지우기

이 절에서는 테이블의 데이터를 바꾸는 INSERT, UPDATE, DELETE를 본다. 읽기와 달리 실수가 바로 데이터 손상으로 이어지므로, 마지막에 안전하게 실행하는 법을 따로 다룬다.

DML은 테이블의 데이터를 삽입, 수정, 삭제하는 언어다. SELECT도 넓은 의미의 DML에 포함되지만, 일반적으로는 INSERT/UPDATE/DELETE를 DML이라 한다. 이 절의 예제는 1절의 employees에서 시작해 순서대로 실행한 결과다.

### 6.1 INSERT INTO: 데이터 삽입

```sql
-- 단일 행 삽입 (컬럼 명시)
INSERT INTO employees (emp_id, name, dept_id, salary)
VALUES (101, '홍길동', 1, 4000.00);

-- 여러 행 동시 삽입
INSERT INTO employees (emp_id, name, dept_id, salary)
VALUES
    (102, '이순신', 2, 5000.00),
    (103, '강감찬', 1, 4500.00);

-- 다른 테이블에서 조회하여 삽입
INSERT INTO emp_backup
SELECT * FROM employees WHERE hire_date < '2020-01-01';
```

첫 INSERT는 1행, 두 번째 INSERT는 2행이 들어갔다(`1 row affected`, `2 rows affected`). 이어서 `SELECT * FROM employees`의 결과는 다음과 같다.

| emp_id | name | dept_id | job_title | salary | hire_date |
|---|---|---|---|---|---|
| 1 | 김민준 | 1 | 개발자 | 5200.00 | 2019-03-02 |
| 2 | 이서연 | 1 | 개발자 | 6100.00 | 2021-07-15 |
| 3 | 박지훈 | 2 | 마케터 | 4300.00 | 2018-11-20 |
| 4 | 최유진 | 2 | 팀장 | 8000.00 | 2016-05-09 |
| 5 | 강이슬 | 3 | 인사 담당 | 3900.00 | 2022-01-10 |
| 6 | 한지민 | NULL | 인턴 | 2500.00 | 2024-02-01 |
| 101 | 홍길동 | 1 | NULL | 4000.00 | NULL |
| 102 | 이순신 | 2 | NULL | 5000.00 | NULL |
| 103 | 강감찬 | 1 | NULL | 4500.00 | NULL |

컬럼 목록에 없는 job_title과 hire_date는 기본값이 없어서 NULL이 들어갔다. 기본값이 있는 컬럼이었다면 기본값이 들어갔을 것이다([3장](/study/database/03-ddl-dcl)의 DEFAULT).

세 번째 INSERT는 SELECT 결과를 그대로 다른 테이블에 넣는다. 받을 테이블이 먼저 있어야 하므로 MySQL에서는 `CREATE TABLE emp_backup LIKE employees;`로 같은 구조의 빈 테이블을 만들어 두었다. 실행하자 3행이 들어갔다.

| emp_id | name | dept_id | job_title | salary | hire_date |
|---|---|---|---|---|---|
| 1 | 김민준 | 1 | 개발자 | 5200.00 | 2019-03-02 |
| 3 | 박지훈 | 2 | 마케터 | 4300.00 | 2018-11-20 |
| 4 | 최유진 | 2 | 팀장 | 8000.00 | 2016-05-09 |

방금 넣은 101~103번은 hire_date가 NULL이라 `hire_date < '2020-01-01'`이 UNKNOWN이 되어 빠졌다. 3.4절의 3값 논리가 여기서도 그대로 적용된다.

::: tip
컬럼 목록을 생략하면 테이블의 모든 컬럼 순서대로 값을 제공해야 한다. 유지보수를 위해 컬럼 목록을 명시하는 것을 권장한다. 값 개수가 맞지 않으면 바로 오류가 난다.

```sql
INSERT INTO employees VALUES (104, '유관순', 4100.00);
```

```text
ERROR 1136 (21S01): Column count doesn't match value count at row 1
```

컬럼 목록을 빼려면 모든 컬럼의 값을 테이블 정의 순서대로 준다. 다음 문장은 성공했고, 6.3절에서 이 104번 행이 다시 나온다.

```sql
INSERT INTO employees VALUES (104, '유관순', 3, '인사 담당', 4100.00, '2023-03-01');
```

더 위험한 경우는 개수는 맞는데 순서가 어긋날 때다. 오류 없이 엉뚱한 컬럼에 값이 들어간다. 나중에 테이블에 컬럼이 추가되면 컬럼 목록 없는 INSERT는 모두 깨진다.
:::

### 6.2 UPDATE SET: 데이터 수정

```sql
-- 조건에 맞는 행 수정
UPDATE employees
SET    salary = salary * 1.1,
       dept_id = 3
WHERE  emp_id = 101;

-- 다른 테이블을 참조하여 수정 (MySQL)
UPDATE employees e
JOIN   departments d ON e.dept_id = d.dept_id
SET    e.salary = e.salary * 1.05
WHERE  d.dept_name = 'IT';
```

첫 UPDATE는 101번 행 하나를 고친다. `SET salary = salary * 1.1`의 오른쪽 salary는 고치기 전의 값이다.

| 시점 | emp_id | name | dept_id | salary |
|---|---|---|---|---|
| 실행 전 | 101 | 홍길동 | 1 | 4000.00 |
| 실행 후 | 101 | 홍길동 | 3 | 4400.00 |

두 번째 UPDATE는 departments와 이어 붙여(JOIN, [5장](/study/database/05-join)) 부서 이름이 'IT'인 직원의 월급을 5% 올린다. 홍길동은 방금 3번 부서로 옮겼으므로 대상이 아니다. 3행이 바뀌었다.

| emp_id | name | dept_name | 실행 전 salary | 실행 후 salary |
|---|---|---|---|---|
| 1 | 김민준 | IT | 5200.00 | 5460.00 |
| 2 | 이서연 | IT | 6100.00 | 6405.00 |
| 103 | 강감찬 | IT | 4500.00 | 4725.00 |

`UPDATE ... JOIN`은 MySQL 문법이라 PostgreSQL에서는 문법 오류가 난다. PostgreSQL은 FROM 절로 같은 일을 한다(실행해 확인).

```sql
UPDATE employees e
SET    salary = e.salary * 1.05
FROM   departments d
WHERE  e.dept_id = d.dept_id
  AND  d.dept_name = 'IT';
```

::: tip
WHERE 절을 생략하면 테이블의 <strong>모든</strong> 행이 수정된다. 반드시 WHERE 조건을 확인하고 실행해야 한다. 실행하기 전에 같은 WHERE로 SELECT를 먼저 돌려 대상 행을 눈으로 확인하는 습관을 들인다(6.4절).
:::

### 6.3 DELETE FROM: 데이터 삭제

```sql
-- 조건에 맞는 행 삭제
DELETE FROM employees
WHERE  emp_id = 101;

-- 특정 날짜 이전 데이터 삭제
DELETE FROM logs
WHERE  created_at < '2023-01-01';
```

첫 DELETE로 101번이 지워졌다. 6.1절에서 넣은 행 가운데 102, 103, 104번이 남았다.

| emp_id | name |
|---|---|
| 102 | 이순신 |
| 103 | 강감찬 |
| 104 | 유관순 |

두 번째 DELETE는 오래된 로그를 지운다. logs 테이블은 다음과 같이 준비했다.

```sql
CREATE TABLE logs (log_id INT PRIMARY KEY, created_at DATETIME, message VARCHAR(50));
INSERT INTO logs VALUES
 (1, '2022-06-01 09:00:00', 'login'),
 (2, '2022-12-31 23:59:59', 'logout'),
 (3, '2023-01-01 00:00:00', 'login'),
 (4, '2024-05-10 14:30:00', 'order');
```

| log_id | created_at | message |
|---|---|---|
| 1 | 2022-06-01 09:00:00 | login |
| 2 | 2022-12-31 23:59:59 | logout |
| 3 | 2023-01-01 00:00:00 | login |
| 4 | 2024-05-10 14:30:00 | order |

실행하자 2행이 지워지고(`2 rows affected`) 다음이 남았다.

| log_id | created_at | message |
|---|---|---|
| 3 | 2023-01-01 00:00:00 | login |
| 4 | 2024-05-10 14:30:00 | order |

`'2023-01-01'`은 2023-01-01 00:00:00으로 해석된다. 그래서 정확히 그 시각인 3번은 "보다 작다"에 해당하지 않아 남았다. 날짜 경계를 다룰 때는 이처럼 시각까지 따져 본다.

::: tip
WHERE 절을 생략하면 테이블의 <strong>모든</strong> 행이 삭제된다. MySQL의 TRUNCATE TABLE과 달리 DELETE는 롤백이 가능하지만, 대용량 데이터의 경우 속도가 느리다. 여기서 "롤백이 가능"하다는 것은 트랜잭션 안에서 실행했을 때의 이야기다(6.4절). PostgreSQL은 TRUNCATE도 트랜잭션 안에서 롤백된다. 자세한 비교는 [3장의 DELETE, TRUNCATE, DROP 비교](/study/database/03-ddl-dcl)를 본다.
:::

실무에서는 행을 실제로 지우지 않고 `deleted_at` 같은 컬럼에 지운 시각만 적어 두는 논리 삭제(soft delete)도 많이 쓴다. 장단점은 [DB 성능 최적화 5장](/study/db-optimization/05-soft-delete)에서 다룬다.

### 6.4 안전하게 실행하기

UPDATE와 DELETE는 WHERE 하나를 빠뜨리면 테이블 전체가 망가진다. 이 절에서는 MySQL에서 실수가 어떻게 확정되는지 확인하고, 이를 막는 장치 세 가지를 본다.

#### 자동 커밋: 실행하는 순간 확정된다

MySQL은 기본으로 자동 커밋(autocommit) 모드다. 문장 하나를 실행할 때마다 바로 커밋한다. 이 상태에서 DELETE를 실행하고 ROLLBACK해 봤다.

```sql
SELECT @@autocommit;                         -- 결과: 1(켜짐)
DELETE FROM employees WHERE emp_id = 102;
ROLLBACK;
SELECT emp_id, name FROM employees WHERE emp_id >= 100;
```

| emp_id | name |
|---|---|
| 103 | 강감찬 |
| 104 | 유관순 |

ROLLBACK을 했지만 102번은 돌아오지 않았다. DELETE가 실행되는 순간 이미 커밋되었기 때문이다.

#### 장치 1: 트랜잭션 안에서 실행한다

START TRANSACTION으로 트랜잭션을 열면 COMMIT할 때까지 확정되지 않는다.

```sql
START TRANSACTION;
DELETE FROM employees WHERE emp_id = 103;
SELECT COUNT(*) FROM employees WHERE emp_id >= 100;   -- 결과: 1 (104번만 남음)
ROLLBACK;
SELECT emp_id, name FROM employees WHERE emp_id >= 100;
```

| emp_id | name |
|---|---|
| 103 | 강감찬 |
| 104 | 유관순 |

ROLLBACK으로 103번이 돌아왔다. 운영 데이터를 손으로 고칠 때는 다음 순서를 지킨다.

1. 같은 WHERE로 SELECT를 실행해 대상 행과 행 수를 확인한다.
2. START TRANSACTION을 실행한다.
3. UPDATE나 DELETE를 실행하고, 영향받은 행 수(`n rows affected`)가 1번에서 본 수와 같은지 확인한다.
4. 같으면 COMMIT, 다르면 ROLLBACK한다.

트랜잭션은 [18장 트랜잭션과 ACID](/study/database/18-transaction-acid)에서 자세히 다룬다. 트랜잭션을 오래 열어 두면 그동안 잡힌 락 때문에 다른 작업이 기다리므로, 확인이 끝나면 바로 COMMIT이나 ROLLBACK을 한다.

#### 장치 2: safe update 모드

MySQL의 safe update 모드는 키 컬럼을 쓰는 WHERE나 LIMIT이 없는 UPDATE, DELETE를 거부한다.

```sql
SET sql_safe_updates = 1;
UPDATE employees SET salary = 0;                 -- WHERE 없음
DELETE FROM employees WHERE salary > 9000;       -- WHERE는 있지만 키 컬럼이 아님
DELETE FROM employees WHERE emp_id = 999;        -- 기본 키로 조건을 걺
```

```text
ERROR 1175 (HY000): You are using safe update mode and you tried to update a table without a WHERE that uses a KEY column.
ERROR 1175 (HY000): You are using safe update mode and you tried to update a table without a WHERE that uses a KEY column.
Query OK, 0 rows affected
```

- WHERE가 아예 없거나, 인덱스가 없는 컬럼(salary)으로만 조건을 건 문장이 막혔다. 기본 키(emp_id)로 조건을 건 문장은 통과했다.
- LIMIT을 붙여도 통과한다(`DELETE ... WHERE salary > 9000 LIMIT 10`은 실행됐다).
- mysql 클라이언트를 `--safe-updates`(별명 `--i-am-a-dummy`) 옵션으로 실행하면 접속할 때 이 설정이 켜진다. 이 옵션은 결과가 1,000행을 넘는 SELECT도 1,000행으로 자르는 설정(`sql_select_limit=1000`)을 함께 켠다.
- MySQL Workbench 같은 GUI 도구에도 같은 안전 설정이 있다. 손으로 운영 데이터를 고칠 때는 켜 두는 편이 좋다.

#### 장치 3: 권한과 백업

마지막 방어선은 권한과 백업이다. 운영 데이터베이스에 접속하는 개인 계정에는 읽기 권한만 주고, 데이터를 고치는 작업은 검토를 거친 스크립트로 실행한다([3장 4절](/study/database/03-ddl-dcl)). 그래도 사고는 생기므로, 정기 백업과 특정 시점으로 되돌리는 복구(PITR) 체계를 갖춰 둔다.

::: tip 핵심 정리
- SELECT는 FROM → WHERE → GROUP BY → HAVING → SELECT → ORDER BY → LIMIT 순서로 논리적으로 처리된다. 그래서 WHERE에서는 별칭을 못 쓰고 ORDER BY에서는 쓸 수 있다.
- NULL은 "모르는 값"이다. NULL과의 비교는 UNKNOWN이 되어 WHERE에서 걸러지므로 `IS NULL`로 비교하고, `<>`와 NOT IN에 NULL이 섞이는 함정을 조심한다.
- ORDER BY 없이는 순서가 보장되지 않는다. LIMIT/OFFSET으로 페이지를 나누되, 큰 OFFSET은 앞 행을 모두 읽고 버리므로 대용량에서는 키셋 방식을 쓴다.
- CASE로 조건별 값을 만들고, COALESCE나 IFNULL로 NULL을 안전한 값으로 바꾼다. 함수 이름과 동작(LENGTH, 나눗셈, CONCAT)은 DBMS마다 다르다.
- UPDATE와 DELETE는 먼저 SELECT로 대상을 확인하고, 트랜잭션 안에서 실행하고, safe update 모드와 권한으로 실수를 막는다.
:::

## 다음 챕터

- 다음: [5장 JOIN: 여러 테이블을 이어서 읽기](/study/database/05-join)
