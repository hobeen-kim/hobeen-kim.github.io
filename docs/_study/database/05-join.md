---
title: "JOIN: 여러 테이블을 이어서 읽기"
description: "직원과 부서 두 테이블로 INNER, LEFT, RIGHT, FULL OUTER, CROSS, Self JOIN의 결과를 직접 비교하고, ON과 WHERE의 차이와 1:N JOIN의 함정을 익힌다."
date: 2026-04-14
tags: [데이터베이스, SQL, JOIN]
prev: /study/database/04-sql-basics
next: /study/database/06-subquery
---

# JOIN: 여러 테이블을 이어서 읽기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) JOIN이란 무엇이고 왜 필요한가?
JOIN은 두 테이블의 행을 조건에 맞게 짝지어, 짝 하나를 결과 행 하나로 이어 붙이는 연산이다.

관계형 데이터베이스는 같은 정보를 여러 곳에 반복해 적지 않으려고 데이터를 여러 테이블로 나눠 저장한다(정규화). 예를 들어 직원 테이블에는 부서 번호만 두고, 부서 이름은 부서 테이블에 한 번만 적는다. 그래서 "직원 이름과 부서 이름"을 함께 보려면 부서 번호를 기준으로 두 테이블을 다시 이어야 한다. 짝을 정하는 조건은 보통 "외래 키 = 기본 키" 꼴이고 ON 절에 쓴다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id;
```

나눠 저장하면 부서 이름을 바꿀 때 한 행만 고치면 되는 대신, 읽을 때마다 JOIN 비용이 든다. 자세한 설명은 1절.
:::

::: details Q2. (기본) INNER JOIN과 OUTER JOIN의 차이는?
INNER JOIN은 양쪽 테이블에 짝이 있는 행만 남기고, OUTER JOIN은 짝이 없는 행도 남기면서 짝이 없는 쪽 컬럼을 NULL로 채운다.

OUTER JOIN은 어느 쪽 행을 모두 남기느냐에 따라 셋으로 나뉜다.

| 종류 | 모두 남기는 행 |
|---|---|
| LEFT JOIN | 왼쪽(FROM 쪽) 테이블의 행 |
| RIGHT JOIN | 오른쪽(JOIN 쪽) 테이블의 행 |
| FULL OUTER JOIN | 양쪽 테이블의 행 |

예를 들어 직원 5명 중 2명이 부서와 짝이 없으면 INNER JOIN 결과에는 3명만 나오고, LEFT JOIN 결과에는 5명이 모두 나온다(짝 없는 2명의 부서 이름은 NULL). JOIN 조건에서 NULL은 어떤 값과도 같지 않으므로(NULL = NULL도 참이 아니다) dept_id가 NULL인 행은 INNER JOIN에서 항상 빠진다. RIGHT JOIN은 테이블 순서를 바꾼 LEFT JOIN과 같아서 실무에서는 LEFT JOIN으로 통일해 쓰는 경우가 많다. 자세한 설명은 4절과 5절.

면접 팁: "어느 테이블의 행이 하나도 빠지면 안 되는가"를 기준으로 INNER와 LEFT를 고른다고 말하면 좋다.
:::

::: details Q3. (기본) LEFT JOIN에서 오른쪽 테이블 조건을 ON에 둘 때와 WHERE에 둘 때 결과는 어떻게 다른가?
ON에 두면 왼쪽 행은 모두 남고 조건에 맞는 오른쪽 행만 짝으로 붙지만, WHERE에 두면 JOIN이 끝난 뒤 다시 걸러서 짝이 없던 행까지 사라진다.

ON은 "어떤 행끼리 짝지을지"를 정하고, WHERE는 "JOIN 결과에서 어떤 행을 남길지"를 정한다. LEFT JOIN은 ON 조건에 맞는 짝이 없어도 왼쪽 행을 NULL과 함께 남긴다. 그런데 WHERE에 `d.dept_name = '개발팀'`을 쓰면 NULL로 채워진 행은 이 조건을 통과하지 못하므로 결국 INNER JOIN과 같은 결과가 된다. MySQL 8.4와 PostgreSQL 18의 옵티마이저도 이런 쿼리를 실제로 내부 조인으로 바꿔 실행한다.

| 조건 위치 (직원 LEFT JOIN 부서) | 결과 |
|---|---|
| `ON e.dept_id = d.dept_id AND d.dept_name = '개발팀'` | 직원 5명 모두. 개발팀 직원 2명만 부서 이름이 붙고 나머지 3명은 NULL |
| `ON e.dept_id = d.dept_id` 뒤에 `WHERE d.dept_name = '개발팀'` | 개발팀 직원 2명만 |

INNER JOIN에서는 어디에 두든 결과가 같다. 반대로 `WHERE d.dept_id IS NULL`처럼 NULL을 찾는 조건은 "짝이 없는 행만" 고르려고 일부러 WHERE에 둔다. 자세한 설명은 6절.

면접 팁: 결과 표를 그려 가며 "ON은 짝짓기, WHERE는 거르기"라고 설명하면 동작 순서까지 이해했다는 것이 드러난다.
:::

::: details Q4. (기본) 1:N 관계의 테이블을 JOIN하면 왜 행이 늘어나고, 집계할 때 무엇을 조심해야 하는가?
JOIN 결과는 짝 하나가 행 하나이므로, 1쪽 행은 짝이 되는 N쪽 행의 수만큼 반복해서 나온다.

부서 하나에 직원이 2명이면 그 부서는 JOIN 결과에 두 번 나온다. 그래서 JOIN 결과로 1쪽을 세거나 1쪽의 숫자를 더하면 값이 부풀려진다. 예를 들어 "직원이 있는 부서 수"를 JOIN 뒤 `COUNT(*)`로 세면 행 수인 3이 나오지만 실제 부서는 2개다. 피하는 방법은 다음과 같다.

- `COUNT(DISTINCT d.dept_id)`처럼 1쪽의 키로 센다.
- N쪽을 먼저 GROUP BY로 묶어 한 행으로 줄인 뒤 JOIN한다.
- 짝이 있는지만 알면 되면 JOIN 대신 EXISTS나 IN을 쓴다. 이들은 바깥 행을 한 번만 내보낸다.
- LEFT JOIN 뒤에는 `COUNT(*)` 대신 `COUNT(e.emp_id)`처럼 N쪽 컬럼을 센다. `COUNT(*)`는 NULL로 채운 행도 1로 센다.

`SUM(DISTINCT 금액)`은 해결책이 아니다. 서로 다른 행의 금액이 우연히 같으면 그 금액도 한 번만 더해 버린다. 자세한 설명은 9절.
:::

::: details Q5. (기본) CROSS JOIN의 결과는 몇 행이고, 언제 쓰는가?
결과 행 수는 두 테이블 행 수의 곱이다. 직원 5행과 부서 3행을 CROSS JOIN하면 15행이 된다. 이렇게 모든 행을 빠짐없이 짝지은 조합을 카르테시안 곱이라고 한다.

일부러 쓰는 경우는 모든 조합의 뼈대가 필요할 때다. "날짜 × 매장" 조합을 먼저 만들고 실제 매출을 LEFT JOIN하면, 매출이 없는 날도 0으로 채운 보고서를 만들 수 있다. 상품 옵션(색상 × 크기) 조합을 만들 때도 쓴다.

더 흔한 것은 실수로 생기는 경우다. `FROM a, b`처럼 쉼표로 테이블을 나열하고 WHERE의 JOIN 조건을 빠뜨리면 카르테시안 곱이 된다. MySQL은 `JOIN`에 ON을 빠뜨려도 오류 없이 CROSS JOIN으로 실행하지만, PostgreSQL은 문법 오류를 낸다. 10만 행끼리 곱하면 100억 행이므로 서버가 멈출 수도 있다. 자세한 설명은 7절.
:::

::: details Q6. (기본) Self JOIN은 무엇이고 언제 쓰는가?
같은 테이블을 별칭 두 개로 두 번 읽어 JOIN하는 것이다. 한 테이블의 행이 같은 테이블의 다른 행을 가리킬 때 쓴다.

대표 예는 직원 테이블의 manager_id가 같은 테이블의 emp_id를 가리키는 조직도다.

```sql
SELECT e.emp_name AS 직원, m.emp_name AS 관리자
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.emp_id;
```

e는 "직원 역할의 행", m은 "관리자 역할의 행"이다. 별칭이 없으면 어느 쪽 컬럼인지 구분할 수 없으므로 별칭이 꼭 필요하다. 최상위 관리자는 manager_id가 NULL이므로, 결과에서 빠뜨리지 않으려면 INNER JOIN이 아니라 LEFT JOIN을 쓴다. 사장에서 팀장, 팀원까지 여러 단계를 따라가야 하면 단계 수만큼 JOIN을 이어야 하므로 재귀 CTE(6장)를 쓴다. 같은 부서 동료 쌍 찾기처럼 같은 테이블 안의 행끼리 비교할 때도 쓴다. 자세한 설명은 8절.
:::

::: details Q7. (심화) MySQL에는 FULL OUTER JOIN이 없다. 같은 결과를 어떻게 얻는가?
LEFT JOIN 결과와 RIGHT JOIN 결과를 UNION으로 합친다. 짝이 있는 행은 두 결과에 똑같이 들어 있으므로 UNION이 중복을 지워 한 번만 남긴다.

다만 UNION은 원래 결과에 두 번 있어야 할 똑같은 행(같은 부서의 동명이인)까지 하나로 합친다. 정확히 흉내 내려면 두 번째 쿼리에서 왼쪽에 짝이 없는 행만 고르고 UNION ALL로 붙인다. UNION ALL은 중복을 지우는 작업을 하지 않아 더 빠르기도 하다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e LEFT JOIN departments d ON e.dept_id = d.dept_id
UNION ALL
SELECT e.emp_name, d.dept_name
FROM employees e RIGHT JOIN departments d ON e.dept_id = d.dept_id
WHERE e.emp_id IS NULL;
```

PostgreSQL, Oracle, SQL Server, SQLite(3.39부터)는 FULL OUTER JOIN을 그대로 지원한다. MySQL에서 `FROM employees FULL JOIN departments USING (dept_id)`라고 쓰면 오류 없이 실행되는데, FULL이 employees의 별칭으로 해석되어 INNER JOIN 결과가 나오니 주의한다. 자세한 설명은 5절.
:::

::: details Q8. (심화) JOIN이 느릴 때 무엇을 확인하는가?
먼저 실행 계획(EXPLAIN)으로 어떤 조인 알고리즘을 쓰는지, 어느 테이블을 먼저 읽는지, JOIN 컬럼의 인덱스를 쓰는지를 본다.

DBMS는 같은 JOIN을 아래 방법 중 하나로 실행한다.

| 알고리즘 | 방식 | 지원 |
|---|---|---|
| Nested Loop Join | 먼저 읽는 테이블의 행마다 다른 테이블에서 짝을 찾는다 | MySQL, PostgreSQL |
| Hash Join | 한쪽으로 해시 테이블을 만들고 다른 쪽 행을 대어 본다 | MySQL(8.0.18부터), PostgreSQL |
| Sort-Merge Join | 양쪽을 JOIN 키로 정렬해 나란히 훑는다 | PostgreSQL (MySQL에는 없다) |

가장 흔한 원인은 JOIN 컬럼에 인덱스가 없어 Nested Loop가 상대 테이블을 매번 처음부터 읽는 경우다. MySQL(InnoDB)은 외래 키를 만들 때 그 컬럼에 인덱스가 없으면 자동으로 만들지만, PostgreSQL은 만들지 않으므로 직접 만들어야 한다. 그 밖에 먼저 읽는 테이블(드라이빙 테이블)이 너무 큰지, 1:N JOIN으로 불어난 행을 집계하는지, 양쪽 JOIN 컬럼의 타입이 달라 인덱스를 못 쓰는지 확인한다. 자세한 내용은 [15장 조인 알고리즘](/study/database/15-join-algorithm)에서 다룬다.
:::

::: info 학습 목표
- 데이터를 여러 테이블로 나눠 두는 이유와, 나뉜 데이터를 JOIN으로 다시 잇는 방법을 설명할 수 있다.
- INNER, LEFT, RIGHT, FULL OUTER JOIN이 어떤 행을 남기는지 같은 데이터로 비교하고, 상황에 맞게 고를 수 있다.
- LEFT JOIN에서 조건을 ON에 둘 때와 WHERE에 둘 때 결과가 왜 달라지는지 설명할 수 있다.
- 1:N JOIN에서 행이 늘어나는 이유를 알고, 집계 값이 부풀지 않게 쿼리를 쓸 수 있다.
- CROSS JOIN과 Self JOIN이 무엇이고 언제 쓰는지 말할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [4장 SQL 기초](/study/database/04-sql-basics)(SELECT, WHERE, NULL), [2장 관계형 모델](/study/database/02-relational-model)(기본 키, 외래 키)
- 이 장에서 처음 나오는 말
  - JOIN: 두 테이블의 행을 조건에 맞게 짝지어 한 행으로 이어 붙이는 연산이다.
  - JOIN 조건: 어떤 행끼리 짝지을지 정하는 조건이다. ON 절에 쓴다.
  - 테이블 별칭: `employees e`의 e처럼, 쿼리 안에서 테이블을 짧게 부르는 이름이다.
  - OUTER JOIN: 짝이 없는 행도 버리지 않고 남기는 JOIN이다. 비는 칸은 NULL로 채운다.
  - 카르테시안 곱: 두 테이블의 행을 빠짐없이 하나씩 짝지은 모든 조합이다.
:::

학교에 학생 명단과 반 안내표가 따로 있다고 하자. 학생 명단에는 이름과 반 번호만 있고, 반 안내표에는 반 번호와 교실 위치가 있다. "김철수의 교실은 어디인가?"에 답하려면 명단에서 김철수의 반 번호를 찾고, 그 번호로 안내표의 줄을 찾아 두 줄을 나란히 붙여 읽는다. 데이터베이스에서 이렇게 두 테이블의 행을 짝지어 붙이는 일이 JOIN이다.

## 1. 왜 JOIN이 필요한가

이 절에서는 데이터를 왜 여러 테이블로 나눠 두는지, 그래서 왜 다시 이어서 읽어야 하는지 본다.

### 나눠서 저장하는 이유

관계형 데이터베이스는 데이터를 여러 테이블에 나눠 저장한다. 중복을 줄이고 무결성을 유지하기 위해서이다. 그런데 실제로 필요한 데이터는 여러 테이블에 흩어져 있다. 직원 이름은 `employees` 테이블에, 소속 부서 이름은 `departments` 테이블에 있을 때, 이 두 정보를 한 번에 조회하려면 <strong>JOIN</strong>이 필요하다.

나누지 않으면 어떻게 될까? 직원 행마다 부서 이름을 그대로 적어 두었다고 하자. 개발팀 이름을 "플랫폼팀"으로 바꾸려면 개발팀 직원 행을 모두 고쳐야 한다. 한 행이라도 빠뜨리면 같은 부서가 이름을 두 개 갖게 된다. 이런 문제를 갱신 이상이라고 하며 [10장 정규화](/study/database/10-normalization)에서 자세히 다룬다.

그래서 부서 이름은 부서 테이블에 한 번만 적고, 직원 테이블에는 부서 번호(dept_id)만 둔다. 직원 테이블의 dept_id는 부서 테이블의 기본 키(PK, 행 하나를 콕 집어 가리키는 컬럼)를 가리키는 외래 키(FK, 다른 테이블의 행을 가리키는 컬럼)다. 이렇게 나눠 둔 데이터를 읽을 때 다시 이어 붙이는 도구가 JOIN이다.

### JOIN의 정의

JOIN은 두 테이블의 행을 JOIN 조건에 맞게 짝지어, 짝 하나를 결과 행 하나로 이어 붙이는 연산이다. 영어 join은 "잇다, 합치다"라는 뜻이다. 기본 꼴은 다음과 같다.

```sql
SELECT 컬럼 목록
FROM 왼쪽_테이블 별칭
[INNER | LEFT | RIGHT | FULL OUTER] JOIN 오른쪽_테이블 별칭
    ON JOIN_조건;
```

- FROM 바로 뒤의 테이블을 왼쪽 테이블, JOIN 뒤의 테이블을 오른쪽 테이블이라고 부른다. LEFT JOIN, RIGHT JOIN의 LEFT와 RIGHT는 이 위치를 가리킨다.
- ON 뒤에 짝을 정하는 조건을 쓴다. 보통 `왼쪽.외래_키 = 오른쪽.기본_키` 꼴이다.
- JOIN 앞의 단어(INNER, LEFT 등)는 짝이 없는 행을 어떻게 할지 정한다. 아무 단어도 쓰지 않으면 INNER JOIN이다.

### 테이블 별칭과 컬럼 이름 앞의 점

`FROM employees e`의 e는 테이블 별칭이다. 쿼리 안에서 employees를 e라는 짧은 이름으로 부르겠다는 뜻이다. MySQL과 PostgreSQL에서는 `employees AS e`처럼 AS를 넣어 써도 된다.

`e.dept_id`처럼 "별칭.컬럼"으로 쓰면 어느 테이블의 컬럼인지 분명해진다. 두 테이블에 같은 이름의 컬럼(dept_id)이 있을 때 별칭을 붙이지 않으면 DBMS가 어느 쪽인지 몰라 오류를 낸다. 아래는 MySQL 8.4에서 실행한 결과다.

```sql
SELECT emp_name, dept_id, dept_name
FROM employees e
JOIN departments d ON e.dept_id = d.dept_id;
-- ERROR 1052 (23000): Column 'dept_id' in field list is ambiguous
```

한쪽 테이블에만 있는 컬럼(emp_name, dept_name)은 별칭 없이도 동작한다. 하지만 나중에 다른 테이블에 같은 이름의 컬럼이 생기면 깨지므로, JOIN 쿼리에서는 모든 컬럼에 별칭을 붙이는 습관이 좋다.

::: tip 정리
테이블을 나누면 중복이 줄고, 나뉜 테이블은 JOIN으로 다시 잇는다. JOIN 조건은 ON에 쓰고, 컬럼 앞에는 테이블 별칭을 붙인다.
:::

## 2. 예제 테이블: 직원과 부서

이 절은 이 장 전체에서 쓰는 두 테이블을 소개한다. JOIN 종류마다 결과가 어떻게 다른지 보이려고 일부러 짝이 맞지 않는 행을 넣었다. 6장 서브쿼리도 같은 테이블을 쓴다.

![직원 테이블과 부서 테이블, 짝이 맞는 행과 짝이 없는 행](/images/study-database/05-example-tables-light.png)
![직원 테이블과 부서 테이블, 짝이 맞는 행과 짝이 없는 행](/images/study-database/05-example-tables-dark.png)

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

컬럼의 뜻은 다음과 같다.

- emp_id: 직원 번호. employees의 기본 키다.
- dept_id: 소속 부서 번호. departments의 dept_id(기본 키)를 가리킨다.
- salary: 월 급여(원). 9절의 집계 예와 6장에서 쓴다.
- manager_id: 관리자의 emp_id. 같은 employees 테이블의 행을 가리킨다. 8절 Self JOIN에서 쓴다.
- location: 부서가 있는 도시.

JOIN 결과를 가르는 행은 다음 넷이다.

| 행 | 특징 | 결과에 미치는 영향 |
|---|---|---|
| 박민준 (dept_id 30) | 부서 테이블에 30번이 없다 | INNER JOIN에서 빠진다 |
| 최지아 (dept_id NULL) | 부서가 정해지지 않았다 | INNER JOIN에서 빠진다 |
| 운영팀 (dept_id 40) | 소속 직원이 없다 | INNER JOIN과 LEFT JOIN에서 빠진다 |
| 개발팀 (dept_id 10) | 직원이 두 명(김철수, 정다은)이다 | JOIN 결과에 두 번 나온다 |

dept_id에 외래 키 제약을 걸면 박민준의 30처럼 부서 테이블에 없는 번호는 처음부터 들어갈 수 없다(12절에서 확인한다). 그래도 이 행을 넣은 이유는 현실에 이런 행이 있기 때문이다. 외래 키 제약을 걸지 않고 운영하는 서비스가 많고, 그런 테이블에서는 부서 행을 지운 뒤에도 직원 행에 옛 부서 번호가 남는다.

::: details 직접 실행해 보기: 테이블을 만들고 데이터 넣기
SQLite, MySQL, PostgreSQL에서 그대로 실행된다. 박민준의 30번 부서를 넣으려고 외래 키는 일부러 걸지 않았다.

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
- 이 장의 결과 표는 모두 SQLite 3.43에서 실제로 실행해 얻었다. MySQL에서 얻은 결과는 따로 밝힌다.
- ORDER BY가 없는 쿼리는 결과 순서를 DBMS가 정한다. 같은 쿼리라도 MySQL이나 PostgreSQL에서는 순서가 다를 수 있다. 행의 내용은 같다.
- 숫자는 SQLite 출력 그대로다. MySQL과 PostgreSQL에서는 salary가 DECIMAL(10, 2)라서 6000000.00처럼 소수 둘째 자리까지 보인다.
:::

## 3. 벤 다이어그램으로 보는 JOIN

JOIN 종류를 처음 익힐 때는 벤 다이어그램(원 두 개가 겹친 그림)이 편하다. 이 절에서 그림으로 큰 틀을 잡고, 4절부터 실제 실행 결과로 하나씩 확인한다.

JOIN을 집합 연산으로 이해하면 직관적이다. 원 A는 직원 테이블의 행, 원 B는 부서 테이블의 행이다. 두 원이 겹친 부분은 서로 짝이 있는 행, 곧 두 테이블의 공통 부분(교집합)이다. 두 테이블에서 어느 부분의 행을 가져올지에 따라 JOIN 유형이 달라진다.

![벤 다이어그램: 테이블 A, 테이블 B, 공통(교집합)과 JOIN 종류별로 남는 영역](/images/study-database/05-venn-light.png)
![벤 다이어그램: 테이블 A, 테이블 B, 공통(교집합)과 JOIN 종류별로 남는 영역](/images/study-database/05-venn-dark.png)

| JOIN | 칠한 영역 | 이 장 예제에서 남는 행 |
|---|---|---|
| INNER JOIN | 겹친 부분만 | 짝이 있는 직원 3명 |
| LEFT JOIN | A 전체 | 직원 5명 모두 |
| RIGHT JOIN | B 전체 | 부서 3개 모두 |
| FULL OUTER JOIN | A와 B 전체 | 직원 5명과 직원 없는 부서 |

::: warning 벤 다이어그램이 맞지 않는 지점
벤 다이어그램은 "어느 쪽 행이 살아남는가"를 외우는 데만 쓴다. JOIN 결과는 원소의 모음이 아니라 행끼리 맺은 "짝"의 목록이다. 그래서 같은 행이 여러 번 나오기도 하고(1:N), 원 두 개로는 그릴 수 없는 결과(CROSS JOIN)도 생긴다. 9절에서 실제 결과로 확인한다.
:::

## 4. INNER JOIN: 양쪽에 짝이 있는 행만

직원 이름 옆에 부서 이름을 붙이되, 부서가 확인되는 직원만 보고 싶을 때 쓴다. INNER JOIN은 두 테이블 모두에 일치하는 행만 반환한다. `dept_id`가 양쪽에 모두 존재하는 행만 포함된다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
INNER JOIN departments d ON e.dept_id = d.dept_id;
```

한 줄씩 읽으면 다음과 같다.

- `FROM employees e`: 직원 테이블을 e라는 이름으로 읽는다.
- `INNER JOIN departments d`: 부서 테이블을 d라는 이름으로 이어 붙인다.
- `ON e.dept_id = d.dept_id`: 직원의 부서 번호와 부서의 번호가 같은 행끼리 짝짓는다.
- `SELECT e.emp_name, d.dept_name`: 짝지어진 행에서 직원 이름과 부서 이름만 보여 준다.

결과:

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 이영희 | 기획팀 |
| 정다은 | 개발팀 |

행마다 왜 남거나 빠졌는지 보면 다음과 같다.

- 김철수, 정다은(dept_id=10): 개발팀과 짝 → 포함. 개발팀은 짝이 둘이라 결과에 두 번 나온다.
- 이영희(dept_id=20): 기획팀과 짝 → 포함
- 박민준(dept_id=30): `departments`에 30번 없음 → 제외
- 최지아(dept_id=NULL): NULL은 일치 조건 불만족 → 제외
- 운영팀(dept_id=40): `employees`에 40번 없음 → 제외

![INNER JOIN은 행끼리 짝을 짓고, 짝 하나가 결과 행 하나가 된다](/images/study-database/05-row-pairing-light.png)
![INNER JOIN은 행끼리 짝을 짓고, 짝 하나가 결과 행 하나가 된다](/images/study-database/05-row-pairing-dark.png)

그림처럼 JOIN은 왼쪽 행과 오른쪽 행 사이에 선을 긋는 일이다. 선 하나가 결과 행 하나가 된다. 개발팀에는 선이 두 개 닿으므로 결과에도 두 번 나온다.

최지아가 빠지는 이유는 NULL의 성질 때문이다. NULL은 "값을 모른다"는 표시라서 다른 값과 비교한 결과가 참도 거짓도 아닌 UNKNOWN(알 수 없음)이 된다. `NULL = NULL`조차 UNKNOWN이다. JOIN은 ON 조건이 참인 짝만 남기므로 dept_id가 NULL인 행은 어떤 부서와도 짝이 되지 않는다([4장](/study/database/04-sql-basics)의 NULL 비교와 같은 규칙이다).

::: info 같은 결과를 내는 다른 쓰기
- `INNER`는 생략할 수 있다. `JOIN departments d ON ...`은 INNER JOIN이다.
- 옛 문법: `FROM employees e, departments d WHERE e.dept_id = d.dept_id`처럼 FROM에 쉼표로 테이블을 나열하고 JOIN 조건을 WHERE에 써도 같은 결과(위의 3행)가 나온다. 오래된 코드에서 자주 보인다. JOIN 조건과 거르는 조건이 WHERE에 섞여 읽기 어렵고, 조건을 빠뜨리면 7절의 카르테시안 곱이 되므로 새 코드에서는 JOIN ... ON을 쓴다.
- USING: 두 테이블의 JOIN 컬럼 이름이 같으면 `JOIN departments d USING (dept_id)`라고 줄여 쓸 수 있다(MySQL, PostgreSQL, SQLite). 결과는 같다.
- NATURAL JOIN은 이름이 같은 컬럼을 모두 자동으로 JOIN 조건으로 쓴다. 나중에 두 테이블에 같은 이름의 컬럼(예: created_at)이 생기면 조건이 몰래 바뀌므로 실무에서는 피한다. 관계 대수의 자연 조인은 [2장](/study/database/02-relational-model)에서 다룬다.
:::

## 5. OUTER JOIN: 짝이 없는 행도 남기기

INNER JOIN은 짝이 없는 행을 버린다. 그런데 "전체 직원 목록"처럼 한 명도 빠지면 안 되는 화면이 많다. OUTER JOIN은 짝이 없는 행도 남기고, 짝이 없는 쪽 컬럼을 NULL로 채운다. 어느 쪽 행을 모두 남기느냐에 따라 LEFT, RIGHT, FULL로 나뉜다. `OUTER`라는 단어는 생략할 수 있다(`LEFT JOIN` = `LEFT OUTER JOIN`).

### LEFT JOIN (LEFT OUTER JOIN)

왼쪽 테이블(FROM 절의 테이블)의 모든 행을 반환하고, 오른쪽에 일치하는 행이 없으면 NULL로 채운다. "모든 직원과, 있으면 그 부서 이름"을 보고 싶을 때 쓴다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.dept_id;
```

결과:

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 이영희 | 기획팀 |
| 박민준 | NULL |
| 최지아 | NULL |
| 정다은 | 개발팀 |

INNER JOIN에서 빠졌던 박민준과 최지아가 돌아왔다. 짝이 없으니 부서 쪽 컬럼(dept_name)은 NULL이다. 직원 테이블에 없는 운영팀은 여전히 나오지 않는다. 왼쪽 테이블의 행 수(5)가 결과 행 수의 최솟값이 되고, 1:N으로 짝이 여러 개면 그보다 많아질 수 있다.

### RIGHT JOIN (RIGHT OUTER JOIN)

오른쪽 테이블의 모든 행을 반환하고, 왼쪽에 일치하는 행이 없으면 NULL로 채운다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
RIGHT JOIN departments d ON e.dept_id = d.dept_id;
```

결과:

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 이영희 | 기획팀 |
| 정다은 | 개발팀 |
| NULL | 운영팀 |

이번에는 부서 3개가 모두 남는다. 직원이 없는 운영팀은 직원 이름이 NULL이다. 부서와 짝이 없는 박민준과 최지아는 빠진다.

RIGHT JOIN은 테이블 순서를 바꾼 LEFT JOIN과 같다. 아래 쿼리는 위와 같은 4행을 낸다(SQLite에서 순서만 다르게 나왔다).

```sql
SELECT e.emp_name, d.dept_name
FROM departments d
LEFT JOIN employees e ON e.dept_id = d.dept_id;
```

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 정다은 | 개발팀 |
| 이영희 | 기획팀 |
| NULL | 운영팀 |

쿼리를 읽는 사람은 보통 "FROM 테이블이 주인공"이라고 생각하며 읽는다. 그래서 실무에서는 RIGHT JOIN 대신 주인공 테이블을 FROM에 두고 LEFT JOIN으로 통일하는 경우가 많다.

### FULL OUTER JOIN

양쪽 테이블의 모든 행을 반환한다. 일치하지 않는 쪽은 NULL로 채운다. PostgreSQL, SQLite(3.39부터), Oracle, SQL Server는 아래 문법을 그대로 지원한다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
FULL OUTER JOIN departments d ON e.dept_id = d.dept_id;
```

결과:

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 이영희 | 기획팀 |
| 박민준 | NULL |
| 최지아 | NULL |
| 정다은 | 개발팀 |
| NULL | 운영팀 |

LEFT JOIN 결과 5행에 직원이 없는 운영팀 1행이 더해졌다. 두 테이블을 맞춰 보며 "어느 쪽에만 있는 데이터"를 찾을 때(예: 옛 시스템과 새 시스템의 회원 목록 비교) 쓴다.

MySQL은 FULL OUTER JOIN을 지원하지 않으므로 LEFT JOIN과 RIGHT JOIN을 `UNION`으로 결합해 구현한다. UNION은 두 SELECT의 결과를 위아래로 이어 붙이고, 똑같은 행은 하나만 남긴다. 짝이 있는 행(김철수 개발팀 등)은 LEFT JOIN과 RIGHT JOIN 결과에 모두 들어 있지만 UNION이 하나로 합쳐 준다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.dept_id
UNION
SELECT e.emp_name, d.dept_name
FROM employees e
RIGHT JOIN departments d ON e.dept_id = d.dept_id;
```

결과(MySQL 8.4에서 실행):

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 이영희 | 기획팀 |
| 박민준 | NULL |
| 최지아 | NULL |
| 정다은 | 개발팀 |
| NULL | 운영팀 |

같은 쿼리를 SQLite에서 실행하면 행 내용은 같고 순서만 다르다(UNION이 중복을 지우는 과정에서 순서가 바뀌었다). 순서가 중요하면 마지막에 ORDER BY를 붙인다.

### UNION으로 흉내 낼 때 주의할 점 (심화)

::: info 처음 읽는다면
이 절은 MySQL에서 FULL OUTER JOIN을 정확히 흉내 내야 할 때 필요한 세부다. 처음에는 건너뛰고 6절로 가도 된다.
:::

UNION은 중복을 지우므로, 원래 FULL OUTER JOIN 결과에 두 번 있어야 할 행까지 하나로 합친다. 예를 들어 개발팀에 "김철수"라는 직원이 두 명 있으면 FULL OUTER JOIN은 "김철수, 개발팀"을 두 번 내지만, 위의 UNION 쿼리는 한 번만 낸다. 정확히 흉내 내려면 두 번째 쿼리에서 왼쪽에 짝이 없는 행(`e.emp_id IS NULL`)만 고르고, 중복을 지우지 않는 UNION ALL로 붙인다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.dept_id
UNION ALL
SELECT e.emp_name, d.dept_name
FROM employees e
RIGHT JOIN departments d ON e.dept_id = d.dept_id
WHERE e.emp_id IS NULL;
```

MySQL 8.4에서 실행한 결과는 위의 UNION 결과와 같은 6행이다. 첫 쿼리가 직원 5행을, 두 번째 쿼리가 직원 없는 운영팀 1행을 낸다. UNION ALL은 중복을 지우는 작업(임시 테이블이나 정렬)을 하지 않아 더 빠르기도 하다.

MySQL에서 FULL OUTER JOIN을 그대로 쓰면 문법 오류가 난다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
FULL OUTER JOIN departments d ON e.dept_id = d.dept_id;
-- ERROR 1064 (42000): You have an error in your SQL syntax; ... near 'FULL OUTER JOIN departments d ...'
```

더 위험한 것은 오류가 나지 않는 경우다. MySQL은 FULL을 예약어로 보지 않아서, 아래 쿼리의 FULL을 employees 테이블의 별칭으로 읽는다. 그러면 남는 것은 `JOIN departments USING (dept_id)`, 곧 INNER JOIN이다. MySQL 8.4에서 실행하면 FULL OUTER JOIN의 6행이 아니라 INNER JOIN의 3행(김철수, 이영희, 정다은)이 나온다.

```sql
SELECT emp_name, dept_name
FROM employees FULL JOIN departments USING (dept_id);
```

::: tip 정리
LEFT JOIN은 왼쪽 행을, RIGHT JOIN은 오른쪽 행을, FULL OUTER JOIN은 양쪽 행을 모두 남기고 빈 칸을 NULL로 채운다. RIGHT JOIN은 순서를 바꾼 LEFT JOIN으로 쓸 수 있고, MySQL의 FULL OUTER JOIN은 LEFT JOIN과 RIGHT JOIN을 UNION(정확히는 UNION ALL과 IS NULL)으로 합쳐 만든다.
:::

## 6. LEFT JOIN에서 ON과 WHERE의 차이

면접에 자주 나오는 질문이다. LEFT JOIN에 조건을 하나 더 붙일 때 ON에 쓰느냐 WHERE에 쓰느냐에 따라 결과 행 수가 달라진다. 이유는 두 절이 처리되는 시점이 다르기 때문이다.

쿼리는 논리적으로 다음 순서로 처리된다([4장](/study/database/04-sql-basics)의 SELECT 실행 순서와 같다).

1. FROM과 JOIN: ON 조건으로 행끼리 짝을 짓는다. LEFT JOIN이면 짝이 없는 왼쪽 행도 오른쪽 칸을 NULL로 채워 남긴다.
2. WHERE: 1단계 결과에서 조건이 참인 행만 남긴다. UNKNOWN(NULL과의 비교)도 탈락한다.
3. SELECT: 남은 행에서 보여 줄 컬럼을 고른다.

즉 ON은 "어떤 행끼리 짝지을지"를 정하는 조건이고, WHERE는 "JOIN이 끝난 결과에서 어떤 행을 남길지"를 정하는 조건이다.

### 조건을 ON에 둘 때

"모든 직원을 보여 주되, 개발팀인 경우에만 부서 이름을 붙인다"는 쿼리다.

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
LEFT JOIN departments d
       ON e.dept_id = d.dept_id
      AND d.dept_name = '개발팀';
```

결과:

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 이영희 | NULL |
| 박민준 | NULL |
| 최지아 | NULL |
| 정다은 | 개발팀 |

이영희의 부서 이름이 NULL이 된 점을 보자. 이영희의 부서(20번 기획팀)는 존재하지만, ON 조건 "부서 이름이 개발팀"을 만족하지 못해 짝이 되지 못했다. LEFT JOIN은 짝이 없는 왼쪽 행도 남기므로 이영희는 NULL과 함께 결과에 남는다.

### 조건을 WHERE에 둘 때

```sql
SELECT e.emp_name, d.dept_name
FROM employees e
LEFT JOIN departments d
       ON e.dept_id = d.dept_id
WHERE d.dept_name = '개발팀';
```

결과:

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 정다은 | 개발팀 |

먼저 LEFT JOIN이 5행(5절의 LEFT JOIN 결과)을 만든다. 그다음 WHERE가 `d.dept_name = '개발팀'`인 행만 남긴다. 이영희(기획팀)는 조건이 거짓이라 빠지고, 박민준과 최지아는 dept_name이 NULL이라 비교 결과가 UNKNOWN이 되어 빠진다. 결국 INNER JOIN에 같은 조건을 건 것과 결과가 같다. LEFT JOIN을 쓴 의미가 사라진 셈이다.

![조건을 ON에 두면 직원 5명이 모두 남고, WHERE에 두면 JOIN 뒤에 걸러져 2명만 남는다](/images/study-database/05-on-vs-where-light.png)
![조건을 ON에 두면 직원 5명이 모두 남고, WHERE에 두면 JOIN 뒤에 걸러져 2명만 남는다](/images/study-database/05-on-vs-where-dark.png)

옵티마이저(쿼리를 어떻게 실행할지 정하는 DBMS의 부품)도 이 사실을 안다. MySQL 8.4와 PostgreSQL 18에서 두 쿼리의 실행 계획을 보면, ON에 둔 쿼리는 외부 조인(이번 실행에서 MySQL은 `Left hash join`, PostgreSQL은 `Hash Left Join`)으로 실행하지만, WHERE에 둔 쿼리는 내부 조인(MySQL은 `Inner hash join`, PostgreSQL은 `Hash Join`)으로 바꿔 실행한다. 실행 계획 읽는 법은 [14장](/study/database/14-execution-plan)에서 다룬다.

### 왼쪽 테이블 조건을 ON에 두면

반대로 왼쪽 테이블(employees)의 조건을 ON에 넣으면 어떻게 될까? "급여가 500만 원 이상인 직원만 보고 싶다"는 뜻으로 아래처럼 쓰면 의도와 다른 결과가 나온다.

```sql
SELECT e.emp_name, e.salary, d.dept_name
FROM employees e
LEFT JOIN departments d
       ON e.dept_id = d.dept_id
      AND e.salary >= 5000000;
```

결과:

| emp_name | salary | dept_name |
|----------|--------|-----------|
| 김철수 | 6000000 | 개발팀 |
| 이영희 | 5500000 | 기획팀 |
| 박민준 | 4800000 | NULL |
| 최지아 | 4200000 | NULL |
| 정다은 | 4500000 | NULL |

직원 5명이 모두 나온다. ON 조건은 짝을 정할 뿐이고, LEFT JOIN은 짝이 없는 왼쪽 행을 버리지 않기 때문이다. 급여 조건에 맞지 않는 직원은 부서와 짝이 되지 못해 dept_name만 NULL이 되었다. 왼쪽 행을 거르려면 WHERE에 써야 한다. `WHERE e.salary >= 5000000`으로 바꾸면 김철수(개발팀)와 이영희(기획팀) 2행만 나온다.

### 정리: 조건은 어디에 쓰나

| 하고 싶은 일 | 조건 위치 |
|---|---|
| 왼쪽 행은 모두 남기고, 오른쪽에서 붙일 행만 고른다 | ON |
| JOIN 결과 전체에서 행을 거른다 | WHERE |
| 왼쪽 테이블의 행을 거른다 | WHERE (ON에 넣으면 걸러지지 않는다) |
| 오른쪽에 짝이 없는 행만 찾는다 | `WHERE 오른쪽.키 IS NULL` (12절 실습 2) |

INNER JOIN은 짝이 없는 행을 어차피 버리므로, 조건을 ON에 두든 WHERE에 두든 결과가 같다. 위의 개발팀 조건을 INNER JOIN에 걸면 두 위치 모두 김철수, 정다은 2행이 나온다. 이때는 "짝 조건은 ON, 거르는 조건은 WHERE"로 나눠 쓰면 읽기 좋다.

## 7. CROSS JOIN: 모든 짝 만들기

조건 없이 모든 행을 서로 짝지으면 어떻게 될까? 이 절은 그 결과인 카르테시안 곱과, 그것이 일부러 또는 실수로 생기는 경우를 본다.

`CROSS JOIN`은 두 테이블의 모든 행을 조합한다. A 테이블에 3행, B 테이블에 4행이 있으면 결과는 12행이 된다. 이를 <strong>카르테시안 곱(Cartesian Product)</strong>이라 한다. 같은 뜻으로 카티션 곱, 데카르트 곱이라고도 한다.

```sql
SELECT *
FROM employees
CROSS JOIN departments;
```

이 장의 예제라면 직원 5행 × 부서 3행 = 15행이 나온다. 위 쿼리는 `*`라서 두 테이블의 컬럼 8개가 모두 나오므로, 아래에서는 이름만 골라 결과를 본다.

![CROSS JOIN은 직원 5행과 부서 3행의 모든 조합 15행을 만들고, ON 조건에 맞는 칸만 고르면 INNER JOIN이 된다](/images/study-database/05-cross-join-light.png)
![CROSS JOIN은 직원 5행과 부서 3행의 모든 조합 15행을 만들고, ON 조건에 맞는 칸만 고르면 INNER JOIN이 된다](/images/study-database/05-cross-join-dark.png)

::: details CROSS JOIN 결과 15행 펼쳐 보기
```sql
SELECT e.emp_name, d.dept_name
FROM employees e
CROSS JOIN departments d;
```

| emp_name | dept_name |
|----------|-----------|
| 김철수 | 개발팀 |
| 김철수 | 기획팀 |
| 김철수 | 운영팀 |
| 이영희 | 개발팀 |
| 이영희 | 기획팀 |
| 이영희 | 운영팀 |
| 박민준 | 개발팀 |
| 박민준 | 기획팀 |
| 박민준 | 운영팀 |
| 최지아 | 개발팀 |
| 최지아 | 기획팀 |
| 최지아 | 운영팀 |
| 정다은 | 개발팀 |
| 정다은 | 기획팀 |
| 정다은 | 운영팀 |
:::

그림에서 칠한 세 칸은 `e.dept_id = d.dept_id`를 만족하는 짝이다. 이 세 칸만 남기면 4절의 INNER JOIN 결과와 같다. 그래서 INNER JOIN을 "카르테시안 곱을 만든 뒤 ON 조건으로 거른 것"이라고 이해해도 된다. 실제 DBMS는 15칸을 다 만들지 않고 인덱스나 해시로 짝만 바로 찾지만, 결과의 뜻은 같다.

실무에서는 의도적으로 사용하는 경우가 드물지만, JOIN 조건을 빠뜨리면 의도치 않게 카르테시안 곱이 발생하므로 주의해야 한다.

일부러 쓰는 경우는 "모든 조합"이 필요할 때다.

- 보고서의 뼈대: 날짜 목록과 매장 목록을 CROSS JOIN해 "날짜 × 매장" 칸을 모두 만든 뒤 실제 매출을 LEFT JOIN하면, 매출이 없는 날도 0으로 채운 표가 된다.
- 옵션 조합: 색상 3개 × 크기 4개 = 상품 옵션 12개를 한 번에 만든다.

실수로 생기는 경우는 다음과 같다.

- 쉼표 문법에서 WHERE의 JOIN 조건을 빠뜨린다: `FROM employees e, departments d`만 쓰면 15행이 나온다.
- MySQL에서 JOIN에 ON을 빠뜨린다: `SELECT COUNT(*) FROM employees e JOIN departments d;`는 MySQL 8.4와 SQLite에서 오류 없이 15를 돌려준다. MySQL에서는 JOIN, INNER JOIN, CROSS JOIN이 문법상 같은 말이라 ON이 없으면 CROSS JOIN이 된다. PostgreSQL 18은 같은 쿼리에 문법 오류(syntax error)를 낸다.

결과 행 수는 곱으로 커진다. 10만 행 테이블 둘을 조건 없이 이으면 100억 행이다. 쿼리가 끝나지 않거나 메모리를 다 쓰면 JOIN 조건이 빠지지 않았는지 먼저 본다.

## 8. Self JOIN: 같은 테이블끼리 잇기

직원의 관리자도 직원이다. 그래서 관리자 정보는 같은 employees 테이블 안에 있다. 이 절은 한 테이블을 자기 자신과 잇는 방법을 본다.

Self JOIN(셀프 조인)은 같은 테이블을 두 번 참조하는 JOIN이다. 조직도처럼 상위 관리자를 같은 테이블에서 찾을 때 사용한다. 별도의 문법이 있는 것은 아니고, 같은 테이블에 서로 다른 별칭을 붙여 두 테이블처럼 다룬다.

```sql
-- 직원과 그 직원의 관리자 이름을 함께 조회
SELECT e.emp_name AS 직원, m.emp_name AS 관리자
FROM employees e
LEFT JOIN employees m ON e.manager_id = m.emp_id;
```

- `employees e`: "직원 역할"로 읽는 employees다.
- `employees m`: "관리자 역할"로 읽는 같은 employees다.
- `ON e.manager_id = m.emp_id`: 직원 행의 manager_id가 가리키는 행을 관리자 행으로 짝짓는다.

결과:

| 직원 | 관리자 |
|------|--------|
| 김철수 | NULL |
| 이영희 | 김철수 |
| 박민준 | 김철수 |
| 최지아 | 이영희 |
| 정다은 | 김철수 |

김철수는 관리자가 없는(manager_id가 NULL인) 최상위 직원이다. LEFT JOIN을 썼기 때문에 관리자 칸이 NULL인 채로 결과에 남았다. INNER JOIN으로 바꾸면 김철수가 빠지고 4행만 나온다. 조직도 화면에서 대표가 사라지는 버그가 이렇게 생긴다.

### JOIN을 여러 번 이어 쓰기

JOIN은 여러 번 이어 쓸 수 있다. 앞의 JOIN 결과에 다음 테이블을 다시 잇는다고 생각하면 된다. 직원, 부서, 관리자를 한 번에 보자.

```sql
SELECT e.emp_name AS 직원, d.dept_name AS 부서, m.emp_name AS 관리자
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.dept_id
LEFT JOIN employees m ON e.manager_id = m.emp_id;
```

결과:

| 직원 | 부서 | 관리자 |
|------|------|--------|
| 김철수 | 개발팀 | NULL |
| 이영희 | 기획팀 | 김철수 |
| 박민준 | NULL | 김철수 |
| 최지아 | NULL | 이영희 |
| 정다은 | 개발팀 | 김철수 |

### 같은 테이블 안의 행끼리 비교하기

Self JOIN은 계층 구조 말고도, 같은 테이블의 행끼리 비교할 때 쓴다. "같은 부서에서 일하는 직원 쌍"을 찾아보자.

```sql
SELECT a.emp_name AS 직원1, b.emp_name AS 직원2, a.dept_id
FROM employees a
JOIN employees b
  ON a.dept_id = b.dept_id
 AND a.emp_id < b.emp_id;
```

결과:

| 직원1 | 직원2 | dept_id |
|-------|-------|---------|
| 김철수 | 정다은 | 10 |

`a.emp_id < b.emp_id`가 핵심이다. 이 조건이 없으면 자기 자신과의 짝(김철수, 김철수)과 순서만 바뀐 짝(정다은, 김철수)까지 나와서 6행이 된다. JOIN 조건에 `=`가 아닌 비교(`<`, `BETWEEN` 등)를 쓸 수 있다는 것도 이 예에서 볼 수 있다.

::: tip 여러 단계를 따라가려면
Self JOIN 한 번은 한 단계(직원 → 관리자)만 따라간다. "대표 아래의 모든 직원"처럼 단계 수를 미리 모르는 계층을 따라가려면 재귀 CTE를 쓴다. [6장](/study/database/06-subquery)에서 같은 데이터로 다룬다.
:::

## 9. JOIN은 행 짝짓기다: 벤 다이어그램이 맞지 않는 곳

3절의 벤 다이어그램은 어느 행이 살아남는지를 보여 줄 뿐, 결과가 몇 행인지는 알려 주지 않는다. JOIN 결과는 원소의 모음이 아니라 "짝"의 목록이기 때문이다. 이 절은 그 차이가 드러나는 두 경우와, 그 때문에 집계 값이 틀리는 함정을 본다.

### 1:N이면 1쪽 행이 여러 번 나온다

부서와 직원은 1:N 관계다. 부서 하나에 직원 여러 명이 속한다. 부서를 기준으로 직원을 붙여 보자.

```sql
SELECT d.dept_id, d.dept_name, e.emp_name
FROM departments d
INNER JOIN employees e ON d.dept_id = e.dept_id;
```

결과:

| dept_id | dept_name | emp_name |
|---------|-----------|----------|
| 10 | 개발팀 | 김철수 |
| 20 | 기획팀 | 이영희 |
| 10 | 개발팀 | 정다은 |

부서 테이블에는 개발팀이 한 행뿐인데 결과에는 두 번 나온다. 개발팀 행이 직원 2명과 각각 짝을 맺었기 때문이다(4절 그림의 선 두 개). 벤 다이어그램에서 겹친 부분의 원소는 한 번씩만 있으므로 이 반복을 그릴 수 없다. 결과 행 수는 "짝의 수"이고, 1:N JOIN이면 대체로 N쪽 행 수에 가까워진다.

### CROSS JOIN은 원 두 개로 그릴 수 없다

7절의 CROSS JOIN은 15행을 냈다. 두 테이블의 행을 모두 더해도 5 + 3 = 8행인데, 결과는 그보다 많다. 벤 다이어그램의 어느 영역을 칠해도 원래 원소보다 많은 결과는 나오지 않으므로, CROSS JOIN은 벤 다이어그램으로 나타낼 수 없다.

### 집계할 때의 함정

행이 늘어난다는 사실을 잊고 JOIN 결과를 세거나 더하면 값이 부풀려진다. 아래 예에는 [7장](/study/database/07-aggregation)에서 자세히 배울 집계 함수가 나온다. 지금은 `COUNT(*)`는 행 수를 세고, `COUNT(DISTINCT x)`는 x의 서로 다른 값 개수를 세고, `SUM(x)`는 x를 모두 더한다는 정도로 읽으면 된다.

<strong>함정 1: 1쪽을 세면 부풀려진다.</strong> "직원이 한 명 이상 있는 부서는 몇 개인가?"를 JOIN 결과의 행 수로 세면 틀린다.

```sql
SELECT COUNT(*) AS 부서_수
FROM departments d
INNER JOIN employees e ON d.dept_id = e.dept_id;
```

| 부서_수 |
|---------|
| 3 |

실제 부서는 개발팀, 기획팀 2개다. 개발팀이 두 번 세어졌다. 1쪽의 키를 중복 없이 세면 맞는 답이 나온다.

```sql
SELECT COUNT(DISTINCT d.dept_id) AS 부서_수
FROM departments d
INNER JOIN employees e ON d.dept_id = e.dept_id;
```

| 부서_수 |
|---------|
| 2 |

<strong>함정 2: 1쪽의 숫자를 더하면 부풀려진다.</strong> "부하 직원이 있는 관리자들의 급여 합계"를 구한다고 하자. 8절의 Self JOIN에서 관리자 쪽(m)의 급여를 더하면 된다고 생각하기 쉽다. 먼저 JOIN 결과를 보자.

```sql
SELECT e.emp_name AS 직원, m.emp_name AS 관리자, m.salary AS 관리자_급여
FROM employees e
INNER JOIN employees m ON e.manager_id = m.emp_id;
```

| 직원 | 관리자 | 관리자_급여 |
|------|--------|-------------|
| 이영희 | 김철수 | 6000000 |
| 박민준 | 김철수 | 6000000 |
| 최지아 | 이영희 | 5500000 |
| 정다은 | 김철수 | 6000000 |

관리자와 직원은 1:N이다. 김철수는 부하가 3명이라 세 번 나온다. 이 상태로 더하면 김철수의 급여가 세 번 더해진다.

```sql
SELECT SUM(m.salary) AS 관리자_급여_합계
FROM employees e
INNER JOIN employees m ON e.manager_id = m.emp_id;
```

| 관리자_급여_합계 |
|------------------|
| 23500000 |

실제 관리자는 김철수(6,000,000원)와 이영희(5,500,000원) 둘이므로 답은 11,500,000원이다. "누군가의 관리자인 직원"만 한 번씩 고른 뒤 더하면 맞다. 아래 쿼리의 괄호 안 SELECT는 [6장](/study/database/06-subquery)에서 배울 서브쿼리이고, IN은 짝이 몇 개든 행을 한 번만 남긴다.

```sql
SELECT SUM(salary) AS 관리자_급여_합계
FROM employees
WHERE emp_id IN (SELECT manager_id FROM employees);
```

| 관리자_급여_합계 |
|------------------|
| 11500000 |

<strong>함정 3: LEFT JOIN 뒤 COUNT(*)는 빈 짝도 센다.</strong> "부서별 직원 수"를 구할 때 직원이 없는 부서도 0명으로 보여 주려고 LEFT JOIN을 쓴다. 이때 무엇을 세느냐가 중요하다. `GROUP BY d.dept_id, d.dept_name`은 같은 부서의 행끼리 묶어 묶음마다 한 행을 내라는 뜻이다(7장에서 자세히 다룬다).

```sql
SELECT d.dept_name, COUNT(*) AS cnt_star, COUNT(e.emp_id) AS cnt_emp
FROM departments d
LEFT JOIN employees e ON d.dept_id = e.dept_id
GROUP BY d.dept_id, d.dept_name;
```

| dept_name | cnt_star | cnt_emp |
|-----------|----------|---------|
| 개발팀 | 2 | 2 |
| 기획팀 | 1 | 1 |
| 운영팀 | 1 | 0 |

운영팀은 직원이 없지만 `COUNT(*)`는 1을 냈다. LEFT JOIN이 운영팀 행을 직원 칸이 NULL인 채로 하나 남겼고, `COUNT(*)`는 그 행도 센다. `COUNT(e.emp_id)`처럼 NULL이 아닌 값만 세는 N쪽 컬럼을 지정해야 0이 나온다.

정리하면 다음과 같다.

| 상황 | 틀리는 쿼리 | 고치는 방법 |
|---|---|---|
| 1쪽 개수 세기 | JOIN 뒤 `COUNT(*)` | `COUNT(DISTINCT 1쪽_키)`, 또는 EXISTS로 거른 뒤 세기 |
| 1쪽 숫자 더하기 | JOIN 뒤 `SUM(1쪽_컬럼)` | 1쪽만 IN이나 EXISTS로 고른 뒤 더하기, 또는 N쪽을 먼저 묶어 한 행으로 만든 뒤 JOIN |
| LEFT JOIN 뒤 개수 세기 | `COUNT(*)` | `COUNT(N쪽_컬럼)` |

::: warning SUM(DISTINCT)로 덮지 않는다
함정 2를 `SUM(DISTINCT m.salary)`로 고치면 이 데이터에서는 우연히 맞는다. 하지만 서로 다른 두 관리자의 급여가 같으면 그 금액이 한 번만 더해져 다시 틀린다. 중복을 만든 원인(1:N JOIN)을 없애는 쪽으로 고친다.
:::

JPA에서 1:N 컬렉션을 fetch join하면 부모 엔티티가 자식 수만큼 중복되는 것도 같은 이유다. 이 문제와 해결책은 [DB 성능 최적화 3장](/study/db-optimization/03-n-plus-one)에서 다룬다.

## 10. 어떤 JOIN을 쓸까

지금까지 본 JOIN을 고르는 기준을 한 장으로 정리한다. 먼저 짝이 없는 행을 남길지 정하고, 남긴다면 어느 쪽을 남길지 정한다.

![JOIN 선택 흐름: 짝 없는 행을 남길지, 남긴다면 어느 쪽인지에 따라 INNER, LEFT, RIGHT, FULL OUTER JOIN을 고른다](/images/study-database/05-join-guide-light.png)
![JOIN 선택 흐름: 짝 없는 행을 남길지, 남긴다면 어느 쪽인지에 따라 INNER, LEFT, RIGHT, FULL OUTER JOIN을 고른다](/images/study-database/05-join-guide-dark.png)

| JOIN | 남기는 행 | 이 장 예제의 결과 행 수 | 자주 쓰는 곳 |
|---|---|---|---|
| INNER JOIN | 양쪽에 짝이 있는 행 | 3 | 연결된 데이터만 필요할 때 |
| LEFT JOIN | 왼쪽 전부 + 짝 | 5 | 주인공 테이블의 행을 하나도 빠뜨리면 안 될 때 |
| RIGHT JOIN | 오른쪽 전부 + 짝 | 4 | 보통 순서를 바꾼 LEFT JOIN으로 쓴다 |
| FULL OUTER JOIN | 양쪽 전부 | 6 | 두 테이블을 맞춰 보며 한쪽에만 있는 데이터를 찾을 때 |
| CROSS JOIN | 모든 조합 | 15 | 모든 조합의 뼈대가 필요할 때 |
| Self JOIN | 같은 테이블끼리 위의 방식 중 하나로 | 5 (LEFT JOIN 기준) | 계층 구조, 같은 테이블 안의 비교 |

## 11. JOIN은 어떻게 실행되나 (심화)

::: info 처음 읽는다면
이 절은 JOIN이 느릴 때 원인을 찾는 데 필요한 맛보기다. 처음에는 건너뛰고 12절 실습으로 가도 된다. 자세한 내용은 14장과 15장에서 다룬다.
:::

지금까지 본 JOIN 종류는 "어떤 결과를 원하는가"를 정한다. "어떻게 계산하는가"는 옵티마이저가 정한다. 같은 INNER JOIN이라도 데이터 양과 인덱스에 따라 실행 방법이 달라진다.

| 조인 알고리즘 | 쉬운 설명 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|---|
| Nested Loop Join | 먼저 읽는 테이블의 행마다 다른 테이블에서 짝을 찾는다. 짝을 인덱스로 찾으면 빠르다 | 있음 | 있음 |
| Hash Join | 한쪽 테이블로 JOIN 키의 해시 테이블을 만들고, 다른 쪽 행을 하나씩 대어 본다 | 있음(8.0.18부터) | 있음 |
| Sort-Merge Join | 양쪽을 JOIN 키로 정렬한 뒤 지퍼를 잠그듯 나란히 훑는다 | 없음 | 있음 |

JOIN 성능을 볼 때 먼저 확인할 것은 다음과 같다.

- JOIN 컬럼의 인덱스: Nested Loop Join은 상대 테이블에서 짝을 찾을 때 인덱스가 없으면 매번 테이블 전체를 읽는다. MySQL(InnoDB)은 외래 키를 만들 때 그 컬럼에 인덱스가 없으면 자동으로 만든다. PostgreSQL은 외래 키를 만들어도 참조하는 쪽 컬럼(employees.dept_id)에 인덱스를 만들지 않으므로 직접 만들어야 한다.
- 먼저 읽는 테이블(드라이빙 테이블): 결과를 적게 남기는 테이블을 먼저 읽을수록 짝을 찾는 횟수가 준다. 순서는 옵티마이저가 통계를 보고 정한다.
- JOIN 컬럼의 타입: 한쪽은 숫자, 한쪽은 문자처럼 타입이 다르면 형 변환 때문에 인덱스를 못 쓸 수 있다([DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)).
- 행이 불어나는 JOIN: 9절처럼 1:N JOIN으로 행이 늘어난 뒤 집계하면 그만큼 일이 많다. 먼저 줄이고 JOIN한다.

실행 계획은 [14장 실행 계획](/study/database/14-execution-plan), 알고리즘별 동작은 [15장 조인 알고리즘](/study/database/15-join-algorithm), JOIN 컬럼 인덱스 설계는 [16장 인덱스 설계](/study/database/16-index-strategy)에서 다룬다.

## 12. 실습: 직원-부서 조회

2절의 데이터로 실무에서 자주 쓰는 두 가지 조회를 직접 써 본다.

다음 테이블 구조를 기준으로 실습 예제를 작성한다. 2절의 테이블과 컬럼이 같고, 실무에서 처음 설계할 때처럼 외래 키(FOREIGN KEY 줄)까지 걸었다.

```sql
-- 테이블 생성
CREATE TABLE departments (
    dept_id   INT PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL,
    location  VARCHAR(100)
);

CREATE TABLE employees (
    emp_id    INT PRIMARY KEY,
    emp_name  VARCHAR(50) NOT NULL,
    dept_id   INT,
    salary    DECIMAL(10, 2),
    manager_id INT,
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);
```

이 구조라면 2절 데이터 중 박민준 행은 들어가지 않는다. 외래 키는 "dept_id에는 departments에 있는 번호나 NULL만 들어갈 수 있다"는 규칙이기 때문이다. 실제로 넣어 보면 MySQL 8.4는 `ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails`, PostgreSQL 18은 `Key (dept_id)=(30) is not present in table` 오류를 낸다. 최지아처럼 dept_id가 NULL인 행은 들어간다. SQLite는 기본 설정에서 외래 키를 검사하지 않고, `PRAGMA foreign_keys = ON;`을 실행한 뒤에야 같은 오류를 낸다.

그래서 외래 키가 있으면 INNER JOIN에서 빠지는 직원은 dept_id가 NULL인 직원뿐이다. 아래 실습 결과는 외래 키 없이 넣은 2절 데이터로 얻었다.

### 실습 1: 모든 직원과 소속 부서 조회 (부서 없는 직원 포함)

직원 목록 화면이다. 부서가 없는 직원도 빠짐없이 보여 주고, 부서 이름이 없으면 "미배정"이라고 쓴다.

```sql
SELECT
    e.emp_id,
    e.emp_name,
    COALESCE(d.dept_name, '미배정') AS dept_name
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.dept_id;
```

결과:

| emp_id | emp_name | dept_name |
|--------|----------|-----------|
| 1 | 김철수 | 개발팀 |
| 2 | 이영희 | 기획팀 |
| 3 | 박민준 | 미배정 |
| 4 | 최지아 | 미배정 |
| 5 | 정다은 | 개발팀 |

- 직원이 한 명도 빠지면 안 되므로 employees를 FROM에 두고 LEFT JOIN을 쓴다. INNER JOIN을 쓰면 박민준과 최지아가 목록에서 사라진다.
- `COALESCE(d.dept_name, '미배정')`은 첫 번째 값이 NULL이면 두 번째 값을 돌려준다([4장](/study/database/04-sql-basics)의 조건 함수). LEFT JOIN이 채운 NULL을 화면에 보여 줄 말로 바꾼다.

### 실습 2: 직원이 한 명도 없는 부서 조회

부서 정리 작업이다. 소속 직원이 없는 부서를 찾는다. 두 가지 방법이 있고 결과는 같다.

```sql
-- NOT EXISTS 활용
SELECT dept_name
FROM departments d
WHERE NOT EXISTS (
    SELECT 1 FROM employees e WHERE e.dept_id = d.dept_id
);

-- LEFT JOIN 활용 (동일 결과)
SELECT d.dept_name
FROM departments d
LEFT JOIN employees e ON d.dept_id = e.dept_id
WHERE e.emp_id IS NULL;
```

두 쿼리의 결과:

| dept_name |
|-----------|
| 운영팀 |

LEFT JOIN 방법부터 보자. WHERE를 빼고 LEFT JOIN 결과만 보면 다음과 같다.

| dept_name | emp_id | emp_name |
|-----------|--------|----------|
| 개발팀 | 1 | 김철수 |
| 개발팀 | 5 | 정다은 |
| 기획팀 | 2 | 이영희 |
| 운영팀 | NULL | NULL |

직원과 짝이 없는 운영팀만 직원 칸이 NULL이다. 그래서 `WHERE e.emp_id IS NULL`로 "짝이 없는 행"만 고를 수 있다. 6절에서 본 "오른쪽에 짝이 없는 행만 찾는다"가 바로 이 패턴이다. 검사할 컬럼으로는 emp_id 같은 기본 키를 고른다. 기본 키는 실제 행에서 절대 NULL이 아니므로, 이 칸이 NULL이면 확실히 "짝이 없어서 채운 NULL"이다. 원래 NULL을 담을 수 있는 컬럼을 검사하면 짝이 있는 행까지 섞여 나온다. 예를 들어 조건을 `WHERE e.manager_id IS NULL`로 바꾸면, 관리자가 없는 김철수와 짝인 개발팀까지 나와서 결과가 개발팀, 운영팀 2행이 된다.

NOT EXISTS 방법은 괄호 안에 또 하나의 SELECT를 넣는다. "이 부서 번호를 가진 직원 행이 하나도 없으면 참"이라고 읽으면 된다. 이런 쿼리 안의 쿼리를 서브쿼리라고 하며 6장에서 자세히 다룬다.

::: warning NOT IN으로 쓰면 결과가 0행이 된다
같은 문제를 `WHERE dept_id NOT IN (SELECT dept_id FROM employees)`로 쓰면 운영팀이 나오지 않고 결과가 0행이다. 최지아의 dept_id가 NULL이기 때문이다. 이유와 해결책은 [6장 서브쿼리](/study/database/06-subquery)의 NOT IN 함정에서 다룬다.
:::

::: tip 핵심 정리
- JOIN은 나눠 저장한 테이블의 행을 조건에 맞게 짝지어 다시 잇는다. 짝 하나가 결과 행 하나다.
- INNER JOIN은 양쪽 테이블에 모두 일치하는 행만, LEFT JOIN은 왼쪽 테이블의 모든 행을 반환한다. RIGHT JOIN은 오른쪽, FULL OUTER JOIN은 양쪽을 모두 남기고 빈 칸을 NULL로 채운다. MySQL에는 FULL OUTER JOIN이 없어 UNION으로 만든다.
- LEFT JOIN에서 ON은 짝짓기, WHERE는 JOIN 뒤 거르기다. 오른쪽 테이블 조건을 WHERE에 두면 INNER JOIN처럼 된다.
- 1:N JOIN은 1쪽 행을 반복시키므로 COUNT와 SUM이 부풀 수 있다. 1쪽 키로 세거나, 먼저 줄이고 JOIN하거나, EXISTS를 쓴다.
- CROSS JOIN은 카르테시안 곱으로, 조건 없이 JOIN하면 의도치 않게 발생한다. Self JOIN은 같은 테이블에 별칭 두 개를 붙여 계층이나 행끼리의 관계를 읽는다.
:::

## 다음 챕터

- 다음: [6장 서브쿼리: 쿼리 안의 쿼리](/study/database/06-subquery)
