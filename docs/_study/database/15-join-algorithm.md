---
title: "조인 알고리즘: Nested Loop, Sort-Merge, Hash Join"
description: "DBMS가 두 테이블의 행을 실제로 짝짓는 세 가지 방법과 옵티마이저가 그중 하나를 고르는 기준을, MySQL과 PostgreSQL의 실행 계획으로 확인한다."
date: 2026-04-14
tags: [데이터베이스, 조인, 실행계획, 옵티마이저]
prev: /study/database/14-execution-plan
next: /study/database/16-index-strategy
---

# 조인 알고리즘: Nested Loop, Sort-Merge, Hash Join

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) Nested Loop, Sort-Merge, Hash Join은 어떻게 다르고, 각각 언제 유리한가?
셋 다 두 테이블에서 조인 조건이 맞는 행끼리 짝을 지어 주는 방법이고, 짝을 찾는 방식이 다르다. Nested Loop는 바깥 테이블의 행마다 안쪽 테이블에서 짝을 찾는다(이중 for문). Sort-Merge는 두 테이블을 조인 키로 정렬한 뒤 앞에서부터 나란히 훑으며 짝을 맞춘다. Hash Join은 작은 쪽 테이블로 메모리에 해시 테이블을 만들고, 큰 쪽 테이블을 한 번 훑으며 해시로 짝을 찾는다.

| | Nested Loop | Sort-Merge | Hash Join |
|---|---|---|---|
| 유리할 때 | 바깥 행이 적고, 안쪽 조인 키에 인덱스가 있을 때 | 두 입력이 이미 조인 키 순서로 정렬돼 있을 때 | 인덱스 없는 큰 테이블끼리 등호로 조인할 때 |
| 조인 조건 | 무엇이든 | 등호(Oracle은 `<`, `>` 같은 범위 비교도) | 등호만 |
| 비용의 핵심 | 안쪽을 찾는 횟수 | 정렬 | 해시 테이블 메모리 |

어느 것을 쓸지는 옵티마이저가 통계로 비용을 비교해 고른다.

면접 팁: 세 가지 설명 뒤에 "MySQL은 Sort-Merge Join이 없고 Nested Loop와 Hash Join만 쓴다"를 덧붙이면 실제 DBMS까지 아는 것으로 보인다.
:::

::: details Q2. (기본) Nested Loop Join에서 드라이빙 테이블을 작은 쪽으로 두는 이유는?
안쪽 테이블을 찾는 횟수가 드라이빙(바깥) 테이블의 행 수와 같기 때문이다. 안쪽 테이블의 조인 키에 인덱스가 있으면 한 번 찾는 비용은 B+Tree 높이만큼(보통 몇 페이지)이므로, 전체 비용은 대략 "바깥 행 수 × 한 번 찾는 비용"이다. 부서 1개를 바깥에 두면 직원 인덱스를 1번 찾으면 되지만, 직원 10만 명을 바깥에 두면 부서를 10만 번 찾는다.

여기서 "작다"는 테이블 전체 크기가 아니라 WHERE 조건으로 걸러진 뒤 남는 행 수다. 그리고 작은 쪽이 바깥에 오려면 큰 쪽(안쪽)의 조인 키에 인덱스가 있어야 한다. 이 장 실습의 MySQL에서 `employees.dept_id`에 인덱스가 없을 때는 옵티마이저가 직원 10만 행을 바깥에 두고 부서의 기본 키(PK)를 10만 번 찾았다(약 58~90ms). 인덱스를 만들자 1행으로 걸러진 부서를 바깥에 두도록 순서를 바꿨고, 약 1.6ms로 줄었다.
:::

::: details Q3. (기본) 조인 성능을 위해 인덱스는 어느 컬럼에 거는가?
Nested Loop에서 안쪽(드리븐) 테이블이 될 쪽의 조인 키 컬럼에 건다. 부모와 자식 관계라면 부모의 PK에는 이미 인덱스가 있으므로, 보통 자식 테이블의 외래 키 컬럼(`employees.dept_id`, `orders.customer_id`)에 만든다.

DBMS마다 기본 동작이 다르다. MySQL(InnoDB)은 외래 키 제약을 만들 때 그 컬럼에 쓸 만한 인덱스가 없으면 자동으로 만든다. PostgreSQL은 외래 키 컬럼에 인덱스를 자동으로 만들지 않으므로 직접 만들어야 한다.

WHERE 조건과 조인 키를 함께 쓰면 복합 인덱스(조인 키, 조건 컬럼)도 검토한다. 바깥(드라이빙) 테이블 쪽에는 조인 키보다 WHERE 조건 컬럼의 인덱스가 중요하다. Hash Join은 조인 키 인덱스를 쓰지 않으므로, 인덱스 대신 메모리 설정(MySQL `join_buffer_size`, PostgreSQL `work_mem`)이 성능을 좌우한다.
:::

::: details Q4. (심화) Hash Join은 왜 등호 조인에만 쓰이고, 메모리가 부족하면 어떻게 되는가?
해시 함수는 같은 값을 같은 버킷에 모을 뿐, 값의 크고 작은 순서는 보존하지 않기 때문이다. `a.x = b.y`는 `b.y`의 해시 값이 가리키는 버킷 하나만 보면 되지만, `a.x < b.y`를 만족하는 값은 모든 버킷에 흩어져 있어 해시로 좁힐 수 없다.

빌드 쪽 해시 테이블은 메모리 한도 안에 들어가야 빠르다. 한도는 MySQL이 `join_buffer_size`(8.4 기본 256KB), PostgreSQL이 `work_mem` × `hash_mem_multiplier`(18 기본 4MB × 2)다. 넘치면 두 입력을 같은 해시 규칙으로 여러 조각(배치)으로 나눠 디스크 임시 파일에 쓰고, 같은 번호 조각끼리 다시 조인한다. 결과는 같지만 디스크 쓰기와 읽기가 더해진다. 그래서 옵티마이저는 보통 작은 쪽을 빌드 입력으로 고른다.

참고로 MySQL 8.0.20부터는 등호 조건이 없는 조인도 실행 계획에 hash join으로 표시한다. 이때는 해시로 짝을 좁히지 못하고, 버퍼에 담은 행 전부와 비교한다.
:::

::: details Q5. (심화) MySQL은 어떤 조인 알고리즘을 지원하는가?
Nested Loop 계열과 Hash Join만 지원하고, Sort-Merge Join은 없다. 조인 조건에 쓸 수 있는 인덱스가 있으면 Nested Loop로 처리한다. EXPLAIN에서는 안쪽 테이블의 type이 eq_ref나 ref로 보인다.

쓸 수 있는 인덱스가 없을 때는 예전에 Block Nested Loop(BNL)를 썼다. BNL은 바깥 행을 조인 버퍼에 모아 두고 안쪽 테이블을 한 번 훑을 때 한꺼번에 비교하는 방식이다. MySQL 8.0.18에서 Hash Join이 들어왔고, 8.0.20부터 BNL을 없애고 BNL을 쓰던 자리에 모두 Hash Join을 쓴다. 8.0.20부터는 외부 조인, 세미 조인, 안티 조인에도 Hash Join을 쓴다.

실행 계획에서는 Extra의 `Using join buffer (hash join)`, `EXPLAIN FORMAT=TREE`의 `Inner hash join`으로 확인한다. PostgreSQL은 Nested Loop, Merge Join, Hash Join 세 가지를 모두 비용으로 비교해 고른다.
:::

::: details Q6. (심화) Sort-Merge Join은 언제 유리한가?
두 입력이 이미 조인 키 순서로 정렬되어 있을 때 가장 유리하다. 정렬 비용 없이 두 입력을 앞에서부터 한 번씩만 읽으면 되기 때문이다. 조인 키에 B-Tree 인덱스가 있어 인덱스 순서로 읽을 수 있을 때, 또는 결과를 어차피 조인 키 순서로 정렬해야 할 때(`ORDER BY 조인 키`)가 그렇다.

이 장 실습의 PostgreSQL에서 10만 행 두 테이블을 PK로 조인하며 `ORDER BY e.id`를 붙이자 두 PK 인덱스를 순서대로 읽는 Merge Join을 골랐다. ORDER BY를 빼자 Hash Join을 골랐다.

정렬이 새로 필요하면 정렬 비용 O(N log N)이 들고, 조인 조건은 등호여야 한다(Oracle은 `<`, `<=`, `>`, `>=` 범위 조건에도 쓴다). MySQL에는 이 방식이 없다.
:::

::: details Q7. (심화) 실행 계획에서 어떤 조인 알고리즘이 쓰였는지 어떻게 확인하는가?
MySQL은 `EXPLAIN FORMAT=TREE`나 `EXPLAIN ANALYZE`가 가장 분명하다. `Nested loop inner join`, `Inner hash join`, `Left hash join` 같은 이름이 그대로 나온다. 표 형식 EXPLAIN에서는 Extra에 `Using join buffer (hash join)`이 있으면 Hash Join이고, 없이 안쪽 테이블의 type이 eq_ref나 ref면 인덱스를 쓰는 Nested Loop다.

PostgreSQL은 노드 이름이 `Nested Loop`, `Merge Join`, `Hash Join`이다. 두 DBMS 모두 Hash Join의 빌드 쪽은 `Hash` 노드 아래에 있는 테이블이다.

이름을 확인한 다음에는 EXPLAIN ANALYZE로 두 가지를 더 본다. 하나는 Nested Loop 안쪽 노드의 `loops`(안쪽을 몇 번 반복했는지)이고, 다른 하나는 PostgreSQL Hash 노드의 `Batches`다. Batches가 1보다 크면 해시 테이블이 메모리를 넘어 디스크를 썼다는 뜻이다.
:::

::: info 학습 목표
- 논리적 조인(무엇을 결합하나)과 물리적 조인 알고리즘(어떻게 결합하나)의 차이를 설명할 수 있다.
- Nested Loop, Sort-Merge, Hash Join이 짝을 찾는 과정을 단계별로 설명할 수 있다.
- 드라이빙 테이블의 선택과 안쪽 테이블의 인덱스가 Nested Loop 성능을 어떻게 바꾸는지 설명할 수 있다.
- 세 알고리즘의 장단점과, MySQL과 PostgreSQL이 지원하는 알고리즘의 차이를 말할 수 있다.
- 실행 계획에서 어떤 조인 알고리즘이 쓰였는지 찾아 읽을 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [5장 JOIN](/study/database/05-join), [13장 인덱스의 구조](/study/database/13-index-structure), [14장 실행 계획](/study/database/14-execution-plan)
- 이 장에서 처음 나오는 말
  - 물리적 조인 알고리즘: 두 테이블의 행을 실제로 짝지어 주는 방법. Nested Loop, Sort-Merge, Hash Join이 있다
  - 드라이빙 테이블(바깥 테이블): 조인에서 먼저 읽는 테이블. 이 테이블의 행마다 상대 테이블에서 짝을 찾는다
  - 드리븐 테이블(안쪽 테이블): 드라이빙 테이블의 행마다 짝을 찾으러 가는 테이블
  - 해시 테이블: 키를 해시 함수로 번호로 바꿔 그 번호의 칸(버킷)에 나눠 담은 구조. 같은 키를 거의 한 번에 찾는다
  - 빌드와 프로브: Hash Join에서 해시 테이블을 만드는 단계(빌드)와, 다른 테이블을 훑으며 해시 테이블에서 짝을 찾는 단계(프로브)
  - 등호 조인(동등 조인): 조인 조건이 `=`인 조인
:::

두 반의 학생 명단에서 같은 동아리 학생끼리 짝을 지어야 한다고 하자. 방법은 여러 가지다. 첫째, A반 학생 한 명마다 B반 명단을 처음부터 훑는다. B반 명단에 동아리별 색인이 붙어 있다면 바로 찾을 수 있다. 둘째, 두 명단을 동아리 이름순으로 정렬한 뒤 위에서부터 나란히 맞춰 내려간다. 셋째, B반 학생들을 동아리별 바구니에 나눠 담아 두고, A반 학생마다 자기 동아리 바구니만 들여다본다.

이 세 방법이 이 장에서 볼 Nested Loop, Sort-Merge, Hash Join이다. SQL에는 `JOIN ... ON`만 쓰고, 셋 중 무엇으로 짝을 지을지는 옵티마이저가 고른다. 그 선택은 [14장](/study/database/14-execution-plan)에서 배운 실행 계획에 드러난다.

## 1. 논리적 조인과 물리적 조인

조인에는 "무엇을 결합하는가"와 "어떻게 결합하는가"라는 두 층이 있다. 이 절에서 둘을 구분하고, 이 장의 실습 테이블을 준비한다.

옵티마이저는 JOIN을 실행할 때 여러 알고리즘 중 하나를 선택한다. PostgreSQL과 Oracle은 이 장의 세 가지를 모두 쓰고, MySQL은 그중 Nested Loop와 Hash Join 두 가지만 쓴다. 관계 대수의 조인(세타조인, 자연조인 등)이 "무엇을 결합하는가"라면, 물리적 조인 알고리즘은 "어떻게 결합하는가"에 해당한다.

- 무엇을 결합하는가(논리적 조인): INNER JOIN, LEFT JOIN 같은 SQL의 조인 종류와, 세타 조인(임의의 비교 조건으로 결합), 동등 조인(조건이 `=`인 세타 조인) 같은 관계 대수의 연산이다. 결과에 어떤 행이 들어가는지를 정한다([2장](/study/database/02-relational-model), [5장](/study/database/05-join)).
- 어떻게 결합하는가(물리적 조인 알고리즘): 정해진 결과를 실제로 만들어 내는 절차다. 같은 INNER JOIN도 Nested Loop로 할 수 있고 Hash Join으로 할 수도 있으며, 결과는 똑같다.

두 층은 서로 독립적이다. 이 장의 실습에서도 MySQL은 LEFT JOIN을 `Left hash join`으로 실행했다. 알고리즘을 바꿔도 결과는 바뀌지 않고, 속도만 바뀐다.

### 이 장의 실습 테이블

부서 50개, 직원 10만 명, 급여 등급 5개, 직원 상세 정보 10만 건을 MySQL 8.4와 PostgreSQL 18에 같은 규칙으로 넣었다. 처음에는 `employees.dept_id`에 인덱스를 만들지 않는다. 인덱스가 생기면 무엇이 바뀌는지 2절에서 본다.

::: details 실습 테이블 만들기 (MySQL 8.4 문법)
```sql
CREATE TABLE departments (
    id   INT         NOT NULL,
    name VARCHAR(20) NOT NULL,
    PRIMARY KEY (id)
);
CREATE TABLE employees (
    id      INT         NOT NULL,
    name    VARCHAR(20) NOT NULL,
    dept_id INT         NOT NULL,
    salary  INT         NOT NULL,
    PRIMARY KEY (id)
);
CREATE TABLE salary_grades (
    grade      INT NOT NULL,
    min_salary INT NOT NULL,
    max_salary INT NOT NULL,
    PRIMARY KEY (grade)
);
CREATE TABLE employee_details (
    emp_id  INT          NOT NULL,
    address VARCHAR(100) NOT NULL,
    PRIMARY KEY (emp_id)
);

-- 재귀 CTE의 반복 횟수 기본 한도(1000)를 늘린다
SET SESSION cte_max_recursion_depth = 200000;

INSERT INTO departments (id, name)
WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 50)
SELECT n, CONCAT('부서', LPAD(n, 2, '0')) FROM seq;

INSERT INTO employees (id, name, dept_id, salary)
WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 100000)
SELECT n, CONCAT('사원', n), n % 50 + 1, 3000 + (n * 7919) % 7000 FROM seq;

INSERT INTO salary_grades VALUES
    (1, 3000, 3999), (2, 4000, 5499), (3, 5500, 6999), (4, 7000, 8499), (5, 8500, 9999);

INSERT INTO employee_details (emp_id, address)
WITH RECURSIVE seq(n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 100000)
SELECT n, CONCAT('서울시 어딘가 ', n, '번지') FROM seq;

ANALYZE TABLE departments, employees, salary_grades, employee_details;
```

- `n % 50 + 1`: 직원 번호를 50으로 나눈 나머지에 1을 더해 부서 1~50에 2,000명씩 고르게 나눈다.
- `3000 + (n * 7919) % 7000`: 급여를 3000~9999 사이에 고르게 흩뜨리는 계산이다.
:::

::: details 실습 테이블 만들기 (PostgreSQL 18 문법)
```sql
CREATE TABLE departments (id INT PRIMARY KEY, name VARCHAR(20) NOT NULL);
CREATE TABLE employees (id INT PRIMARY KEY, name VARCHAR(20) NOT NULL, dept_id INT NOT NULL, salary INT NOT NULL);
CREATE TABLE salary_grades (grade INT PRIMARY KEY, min_salary INT NOT NULL, max_salary INT NOT NULL);
CREATE TABLE employee_details (emp_id INT PRIMARY KEY, address TEXT NOT NULL);

INSERT INTO departments SELECT n, '부서' || lpad(n::text, 2, '0') FROM generate_series(1, 50) n;
INSERT INTO employees SELECT n, '사원' || n, n % 50 + 1, 3000 + (n * 7919) % 7000 FROM generate_series(1, 100000) n;
INSERT INTO salary_grades VALUES (1, 3000, 3999), (2, 4000, 5499), (3, 5500, 6999), (4, 7000, 8499), (5, 8500, 9999);
INSERT INTO employee_details SELECT n, '서울시 어딘가 ' || n || '번지' FROM generate_series(1, 100000) n;

VACUUM ANALYZE departments;
VACUUM ANALYZE employees;
VACUUM ANALYZE salary_grades;
VACUUM ANALYZE employee_details;
```
:::

데이터는 다음과 같다. `departments`의 앞 3행과 `employees`의 앞 5행, `salary_grades` 전체다.

| id | name |
|---|---|
| 1 | 부서01 |
| 2 | 부서02 |
| 3 | 부서03 |

| id | name | dept_id | salary |
|---|---|---|---|
| 1 | 사원1 | 2 | 3919 |
| 2 | 사원2 | 3 | 4838 |
| 3 | 사원3 | 4 | 5757 |
| 4 | 사원4 | 5 | 6676 |
| 5 | 사원5 | 6 | 7595 |

| grade | min_salary | max_salary |
|---|---|---|
| 1 | 3000 | 3999 |
| 2 | 4000 | 5499 |
| 3 | 5500 | 6999 |
| 4 | 7000 | 8499 |
| 5 | 8500 | 9999 |

`employee_details`는 `emp_id`마다 "서울시 어딘가 1번지" 같은 주소를 한 줄씩 가진다. 직원과 부서를 조인하면 이렇게 나온다.

```sql
SELECT e.name, d.name AS dept_name
FROM employees e
JOIN departments d ON d.id = e.dept_id
ORDER BY e.id
LIMIT 3;
```

| name | dept_name |
|---|---|
| 사원1 | 부서02 |
| 사원2 | 부서03 |
| 사원3 | 부서04 |

이 결과는 어떤 알고리즘으로 만들어도 같다. 이제 알고리즘마다 이 짝을 어떻게 찾는지 본다.

## 2. Nested Loop Join (중첩 반복)

가장 단순하고, 가장 자주 쓰이는 방법이다. 인덱스와 함께 쓰면 소량 조인에서 가장 빠르고, 인덱스 없이 쓰면 가장 느리다. 이 절에서 그 차이가 어디서 오는지 본다.

### 이중 for문으로 이해하기

바깥 테이블(Driving Table)의 각 행마다 안쪽 테이블(Driven Table)을 탐색한다. 이중 for문과 같은 원리다.

```
employees (10행) × departments (5행)

for each row in employees:         -- 바깥: 10번 반복
    for each row in departments:   -- 안쪽: 매번 5번 반복
        if employees.dept_id = departments.id:
            결과에 추가

→ 총 비교 횟수: 10 × 5 = 50회
```

![Nested Loop: 바깥 테이블의 한 행마다 안쪽 테이블의 모든 행과 비교](/images/study-database/15-nested-loop-light.png)
![Nested Loop: 바깥 테이블의 한 행마다 안쪽 테이블의 모든 행과 비교](/images/study-database/15-nested-loop-dark.png)

그림에서 바깥 테이블의 첫 행(김철수, dept_id 2)을 집으면, 안쪽 테이블의 5행과 하나씩 비교한다. id 2인 개발부와 값이 같으므로 결과에 한 줄을 추가한다. 그다음 바깥의 둘째 행으로 넘어가 같은 일을 반복한다. 바깥 10행 × 안쪽 5행이므로 비교는 50번이다.

이 방식은 조인 조건이 무엇이든 쓸 수 있다는 장점이 있다. 행 두 개를 나란히 놓고 조건을 검사할 뿐이므로 `=`든 `<`든 `LIKE`든 상관없다. 대신 인덱스가 없으면 비교 횟수가 두 테이블 행 수의 곱(N × M)이라, 1만 행끼리만 조인해도 1억 번을 비교한다.

### 안쪽 테이블에 인덱스가 있으면: Index Nested Loop

안쪽 테이블에 인덱스가 있으면 매번 풀 스캔 대신 인덱스 룩업(O(log N))으로 대체할 수 있다. 이를 <strong>Index Nested Loop Join</strong>이라 한다.

```
Index Nested Loop:

for each row in employees:         -- 바깥: 10번 반복
    index_lookup(departments.id)   -- 안쪽: O(log 5) ≈ 3회
        if 매치: 결과에 추가

→ 총 비교 횟수: 10 × 3 = 30회 (풀 스캔 50회보다 적음)
```

![Nested Loop에서 안쪽 테이블에 인덱스가 있으면 인덱스 룩업, 없으면 풀 스캔](/images/study-database/15-nl-inner-index-light.png)
![Nested Loop에서 안쪽 테이블에 인덱스가 있으면 인덱스 룩업, 없으면 풀 스캔](/images/study-database/15-nl-inner-index-dark.png)

5행짜리 예에서는 30회와 50회로 차이가 작다. 차이는 안쪽 테이블이 커질 때 드러난다. 실제 B+Tree는 노드 하나에 키를 수백 개씩 담으므로, 안쪽 테이블이 수백만 행이어도 루트에서 리프까지 보통 3~4페이지만 거친다([13장](/study/database/13-index-structure)). 바깥 1,000행을 안쪽 100만 행과 조인한다면 다음과 같다.

| 안쪽 테이블 | 바깥 한 행당 하는 일 | 전체 |
|---|---|---|
| 인덱스 없음 | 100만 행 비교 | 1,000 × 1,000,000 = 10억 번 비교 |
| 조인 키에 인덱스 있음 | 3~4페이지 탐색 | 1,000 × 3~4 = 3,000~4,000페이지 탐색 |

(행 수는 설명을 위한 예시다.) 그래서 Nested Loop의 성능은 사실상 "안쪽 테이블의 조인 키에 인덱스가 있는가"로 결정된다. MySQL의 EXPLAIN에서 안쪽 테이블의 type이 eq_ref나 ref로 나오면 이 Index Nested Loop가 쓰이고 있는 것이다.

### 드라이빙 테이블은 왜 작은 쪽인가

Index Nested Loop의 비용은 대략 "바깥 행 수 × 안쪽을 한 번 찾는 비용"이다. 한 번 찾는 비용은 인덱스가 있으면 몇 페이지로 거의 일정하므로, 결국 바깥 행 수가 적을수록 싸다. 그래서 걸러진 뒤 행이 적은 쪽을 드라이빙(바깥) 테이블로 둔다.

실습으로 확인한다. 부서07에 속한 직원을 찾는 쿼리다.

```sql
SELECT e.name, d.name
FROM departments d
JOIN employees e ON e.dept_id = d.id
WHERE d.name = '부서07';
```

결과는 2,000행이다. SQL에는 `departments`를 먼저 썼지만, 어느 테이블을 바깥에 둘지는 SQL을 쓴 순서와 상관없이 옵티마이저가 정한다. `employees.dept_id`에 인덱스가 없는 지금, MySQL 8.4의 실행 계획은 다음과 같다.

```
+----+-------------+-------+------------+--------+---------------+---------+---------+---------------+--------+----------+-------------+
| id | select_type | table | partitions | type   | possible_keys | key     | key_len | ref           | rows   | filtered | Extra       |
+----+-------------+-------+------------+--------+---------------+---------+---------+---------------+--------+----------+-------------+
|  1 | SIMPLE      | e     | NULL       | ALL    | NULL          | NULL    | NULL    | NULL          | 100184 |   100.00 | NULL        |
|  1 | SIMPLE      | d     | NULL       | eq_ref | PRIMARY       | PRIMARY | 4       | d07.e.dept_id |      1 |    10.00 | Using where |
+----+-------------+-------+------------+--------+---------------+---------+---------+---------------+--------+----------+-------------+
```

`d07`은 실습에 쓴 데이터베이스 이름이다. 첫 줄이 `e`(employees)이므로 직원 10만 행이 바깥이다. 직원마다 부서의 기본 키(PK)로 부서를 1개씩 찾고(eq_ref), 그 부서가 부서07인지 거른다(`Using where`). 부서가 바깥에 오지 못한 이유는, 부서를 바깥에 두면 부서07의 id로 직원을 찾아야 하는데 `employees.dept_id`에 인덱스가 없어 직원 10만 행을 다 훑어야 하기 때문이다. EXPLAIN ANALYZE로 실제를 보면 다음과 같다.

```
-> Nested loop inner join  (cost=45155 rows=10018) (actual time=0.104..57.6 rows=2000 loops=1)
    -> Table scan on e  (cost=10091 rows=100184) (actual time=0.0669..8.81 rows=100000 loops=1)
    -> Filter: (d.`name` = '부서07')  (cost=0.25 rows=0.1) (actual time=431e-6..432e-6 rows=0.02 loops=100000)
        -> Single-row index lookup on d using PRIMARY (id=e.dept_id)  (cost=0.25 rows=1) (actual time=270e-6..286e-6 rows=1 loops=100000)
```

안쪽 노드의 `loops=100000`이 핵심이다. 부서 PK 찾기를 10만 번 했다. 한 번은 0.0003ms(`270e-6`ms)로 아주 빠르지만, 10만 번 쌓이니 전체 57.6ms가 되었다. 5번 쟀을 때 4번은 58~90ms였고, 한 번은 215ms까지 튀었다.

이제 `employees.dept_id`에 인덱스를 만든다.

```sql
CREATE INDEX idx_dept_id ON employees (dept_id);
```

같은 쿼리의 실행 계획이 이렇게 바뀐다.

```
+----+-------------+-------+------------+------+---------------+-------------+---------+----------+------+----------+-------------+
| id | select_type | table | partitions | type | possible_keys | key         | key_len | ref      | rows | filtered | Extra       |
+----+-------------+-------+------------+------+---------------+-------------+---------+----------+------+----------+-------------+
|  1 | SIMPLE      | d     | NULL       | ALL  | PRIMARY       | NULL        | NULL    | NULL     |   50 |    10.00 | Using where |
|  1 | SIMPLE      | e     | NULL       | ref  | idx_dept_id   | idx_dept_id | 4       | d07.d.id | 2090 |   100.00 | NULL        |
+----+-------------+-------+------------+------+---------------+-------------+---------+----------+------+----------+-------------+
```

```
-> Nested loop inner join  (cost=2134 rows=10450) (actual time=0.325..1.57 rows=2000 loops=1)
    -> Filter: (d.`name` = '부서07')  (cost=5.25 rows=5) (actual time=0.0259..0.033 rows=1 loops=1)
        -> Table scan on d  (cost=5.25 rows=50) (actual time=0.0105..0.0142 rows=50 loops=1)
    -> Index lookup on e using idx_dept_id (dept_id=d.id)  (cost=259 rows=2090) (actual time=0.297..1.47 rows=2000 loops=1)
```

이번에는 `d`(departments)가 바깥이다. 부서 50행을 읽어 부서07 한 행만 남기고, 그 부서 id로 `idx_dept_id`를 한 번(`loops=1`) 찾아 직원 2,000행을 가져온다. 3번 재면 모두 1.6~1.7ms였다.

![같은 조인에서 바깥 테이블에 따라 안쪽 찾기 횟수가 100,000번에서 1번으로 바뀜](/images/study-database/15-driving-order-light.png)
![같은 조인에서 바깥 테이블에 따라 안쪽 찾기 횟수가 100,000번에서 1번으로 바뀜](/images/study-database/15-driving-order-dark.png)

| 항목 | 인덱스 전 | 인덱스 후 |
|---|---|---|
| 바깥(드라이빙) 테이블 | employees (10만 행) | departments (50행 → 1행) |
| 안쪽 테이블과 type | departments, eq_ref | employees, ref |
| 안쪽 찾기 횟수(loops) | 100,000 | 1 |
| 실제 시간(MySQL 8.4, 데이터가 모두 메모리에 있음) | 58~90ms | 1.6~1.7ms |

정리하면 "작은 쪽을 바깥에 둔다"는 규칙은 "큰 쪽의 조인 키에 인덱스가 있다"는 조건과 한 쌍이다. 인덱스가 없으면 옵티마이저는 작은 쪽을 바깥에 둘 수 없다. 조인 순서는 옵티마이저가 고르지만, 좋은 순서를 고를 수 있게 인덱스를 마련하는 것은 사람의 몫이다.

PostgreSQL 18에서 같은 쿼리를 돌리면 인덱스가 없을 때는 Hash Join(18.0ms)을, `idx_dept_id`를 만든 뒤에는 부서를 바깥에 둔 Nested Loop(1.0ms)를 골랐다. 인덱스가 없을 때의 선택은 다르지만, 인덱스가 생긴 뒤의 선택은 같다.

### EXPLAIN에서의 표시

MySQL 표 형식 EXPLAIN에서는 안쪽 테이블이 `type: eq_ref` 또는 `type: ref`로 나오고, Extra에 `Using join buffer`가 없다. `Using join buffer (hash join)`이 붙으면 4절의 Hash Join이다. `EXPLAIN FORMAT=TREE`로 보면 이름이 그대로 나온다. 모든 직원과 부서 이름을 조인하는 쿼리(`employees.dept_id` 인덱스를 만들기 전)의 결과다.

```sql
EXPLAIN FORMAT=TREE
SELECT e.name, d.name
FROM employees e
JOIN departments d ON d.id = e.dept_id;
```

```
-> Nested loop inner join  (cost=45155 rows=100184)
    -> Table scan on e  (cost=10091 rows=100184)
    -> Single-row index lookup on d using PRIMARY (id=e.dept_id)  (cost=0.25 rows=1)
```

트리에서 `Nested loop inner join` 바로 아래 첫 번째 자식이 바깥 테이블(`e`), 두 번째 자식이 안쪽 테이블(`d`)이다. `Single-row index lookup`은 PK로 1행을 찾는다는 뜻이고, 표 형식의 eq_ref에 해당한다.

PostgreSQL에서는 `Nested Loop` 노드로 나온다. 직원 10명의 상세 주소를 조인하는 쿼리다.

```sql
EXPLAIN SELECT e.name, x.address
FROM employees e
JOIN employee_details x ON x.emp_id = e.id
WHERE e.id <= 10;
```

```
 Nested Loop  (cost=0.58..91.57 rows=10 width=42)
   ->  Index Scan using employees_pkey on employees e  (cost=0.29..8.47 rows=10 width=15)
         Index Cond: (id <= 10)
   ->  Index Scan using employee_details_pkey on employee_details x  (cost=0.29..8.31 rows=1 width=35)
         Index Cond: (emp_id = e.id)
```

바깥은 직원 PK로 10명을 읽고(`id <= 10`), 안쪽은 직원마다 상세 정보 PK로 1행씩 찾는다(`emp_id = e.id`). 바깥이 10행이고 안쪽에 인덱스가 있는, Nested Loop에 딱 맞는 모양이다. 같은 쿼리를 MySQL도 Nested Loop(`Single-row index lookup on x using PRIMARY`)로 실행했다.

### 적합한 상황

- 한쪽 테이블이 작을 때 (바깥 테이블). 정확히는 WHERE로 걸러진 뒤 행이 적을 때다.
- 안쪽 테이블에 조인 키 인덱스가 있을 때
- MySQL InnoDB는 대부분의 조인에서 이 방식을 기본으로 사용한다. 조인 조건에 쓸 수 있는 인덱스가 있으면 Nested Loop를 쓴다.
- `LIMIT 10`처럼 결과 몇 행만 필요할 때. 바깥 행을 하나씩 처리하며 바로 결과를 내보내므로, 필요한 만큼 나오면 일찍 멈출 수 있다.

### Nested Loop의 변형 (심화)

::: info 처음 읽는다면
이 절은 DBMS(데이터베이스 관리 시스템)가 Nested Loop를 조금씩 바꿔 쓰는 방식의 이름을 정리한 세부다. 처음에는 건너뛰고 3절로 가도 된다.
:::

| 이름 | DBMS | 하는 일 |
|---|---|---|
| Block Nested Loop(BNL) | MySQL 8.0.19까지 | 바깥 행을 조인 버퍼에 여러 개 모아 두고, 안쪽 테이블을 한 번 훑을 때 버퍼의 행 전부와 비교한다. 안쪽 테이블을 훑는 횟수가 바깥 행 수에서 "바깥 행 수 ÷ 버퍼에 담기는 행 수"로 줄어든다. 8.0.20부터 없어지고 Hash Join으로 바뀌었다 |
| Batched Key Access(BKA) | MySQL | 바깥 행의 조인 키를 모아 정렬한 뒤 안쪽 인덱스를 한꺼번에 찾는다. MySQL 8.4에서 기본으로 꺼져 있다(`optimizer_switch`의 `batched_key_access=off`) |
| Materialize | PostgreSQL | 안쪽 입력을 한 번 읽어 메모리에 담아 두고, 바깥 행마다 그 사본을 다시 읽는다. 4절 끝의 범위 조인 예에서 보인다 |

## 3. Sort-Merge Join (정렬 병합)

인덱스 없이도 N × M번 비교하지 않는 방법이 있다. 미리 정렬해 두면 앞에서부터 한 번씩만 훑어도 짝을 다 찾을 수 있다는 생각이다.

### 정렬한 뒤 나란히 훑기

두 테이블을 조인 키로 각각 정렬한 뒤, 양쪽을 동시에 순차 스캔하며 매칭한다. 두 줄로 나란히 서 있는 학생 명단을 이름순으로 대조하는 것과 같다.

```
1단계 정렬:
  employees:   [1, 3, 5, 7, 9]     ← dept_id 기준 정렬
  departments: [1, 2, 3, 5, 7, 9]  ← id 기준 정렬

2단계 병합:
  포인터 A → employees[0] = 1
  포인터 B → departments[0] = 1  → 매치! 결과 추가
  포인터 A → employees[1] = 3
  포인터 B → departments[1] = 2  → 2 < 3, B 전진
  포인터 B → departments[2] = 3  → 매치! 결과 추가
  ...

→ 정렬 후 한 번의 스캔으로 완료 (각 포인터는 앞으로만 이동)
```

![Sort-Merge: 두 입력을 각각 정렬한 뒤 포인터 A와 B로 나란히 훑으며 같은 값을 짝지음](/images/study-database/15-sort-merge-light.png)
![Sort-Merge: 두 입력을 각각 정렬한 뒤 포인터 A와 B로 나란히 훑으며 같은 값을 짝지음](/images/study-database/15-sort-merge-dark.png)

병합 단계의 규칙은 세 가지뿐이다.

1. 두 포인터가 가리키는 값이 같으면 짝을 결과에 넣는다.
2. 값이 다르면 작은 쪽 포인터를 한 칸 앞으로 옮긴다. 정렬되어 있으므로 작은 값의 짝은 뒤에 있을 수 없다.
3. 어느 한쪽이 끝나면 멈춘다.

포인터가 뒤로 돌아가지 않으므로 병합은 두 입력을 한 번씩만 읽는다(O(N + M)). 비용의 대부분은 1단계 정렬(O(N log N), O(M log M))에서 나온다. 입력이 이미 정렬되어 있다면, 예를 들어 조인 키 인덱스를 순서대로 읽을 수 있다면, 정렬을 건너뛰어 병합 비용만 남는다.

실제 직원 테이블처럼 한쪽에 같은 키가 여러 번 나오면(부서 1에 직원 2,000명), 같은 키의 묶음끼리 모두 짝지은 뒤 다음 키로 넘어간다. 원리는 같다.

### EXPLAIN에서의 표시

PostgreSQL에서는 `Merge Join`으로 표시된다. MySQL에는 Sort-Merge Join이 없다. MySQL은 같은 쿼리를 Nested Loop나 Hash Join으로 처리한다.

PostgreSQL에서 직원 10만 행과 상세 정보 10만 행을 PK로 조인하면서 결과를 직원 번호 순으로 정렬해 달라고 하면 Merge Join이 나온다.

```sql
EXPLAIN SELECT e.name, x.address
FROM employees e
JOIN employee_details x ON x.emp_id = e.id
ORDER BY e.id;
```

```
 Merge Join  (cost=0.65..8185.47 rows=100000 width=46)
   Merge Cond: (e.id = x.emp_id)
   ->  Index Scan using employees_pkey on employees e  (cost=0.29..3244.29 rows=100000 width=15)
   ->  Index Scan using employee_details_pkey on employee_details x  (cost=0.29..3441.29 rows=100000 width=35)
```

두 입력 모두 PK 인덱스를 순서대로 읽어(`Index Scan using ..._pkey`) 이미 정렬된 상태로 들어오므로 정렬 단계가 없다. 병합 결과도 `e.id` 순서라 ORDER BY를 위해 따로 정렬할 필요도 없다. Sort-Merge가 가장 유리한 모양이다. 같은 조인에서 `ORDER BY`를 빼면 PostgreSQL은 Hash Join을 고른다.

```
 Hash Join  (cost=2887.00..4983.51 rows=100000 width=42)
   Hash Cond: (x.emp_id = e.id)
   ->  Seq Scan on employee_details x  (cost=0.00..1834.00 rows=100000 width=35)
   ->  Hash  (cost=1637.00..1637.00 rows=100000 width=15)
         ->  Seq Scan on employees e  (cost=0.00..1637.00 rows=100000 width=15)
```

정렬된 순서가 필요 없으니 두 테이블을 순서대로 훑는 편(`Seq Scan`)이 인덱스를 따라 읽는 것보다 싸다고 본 것이다. 같은 두 쿼리를 MySQL은 모두 Nested Loop(PK로 1행씩 찾기)로 실행했고, ORDER BY가 있는 쪽은 조인 뒤에 정렬(`Sort: e.id`)을 붙였다.

정렬 단계가 눈에 보이는 Merge Join도 확인해 본다. PostgreSQL의 `enable_hashjoin`, `enable_nestloop` 설정을 꺼서 다른 방법을 막으면, 직원과 부서의 조인도 Merge Join으로 실행된다. 이 설정은 실험과 문제 분석용이고 운영에서 끄는 것은 아니다.

```sql
SET enable_hashjoin = off;
SET enable_nestloop = off;
EXPLAIN SELECT e.name, d.name FROM employees e JOIN departments d ON d.id = e.dept_id;
```

```
 Merge Join  (cost=9944.73..11444.98 rows=100000 width=20)
   Merge Cond: (e.dept_id = d.id)
   ->  Sort  (cost=9941.82..10191.82 rows=100000 width=15)
         Sort Key: e.dept_id
         ->  Seq Scan on employees e  (cost=0.00..1637.00 rows=100000 width=15)
   ->  Sort  (cost=2.91..3.04 rows=50 width=13)
         Sort Key: d.id
         ->  Seq Scan on departments d  (cost=0.00..1.50 rows=50 width=13)
```

그림의 두 단계가 그대로 보인다. 아래쪽 `Sort` 두 개가 1단계 정렬이고, 위의 `Merge Join`이 2단계 병합이다. 전체 비용 11,445가 원래 고른 Hash Join(1,924, 4절)보다 훨씬 크다. 그래서 평소에는 이 계획을 고르지 않는다.

### 적합한 상황

- 대용량 테이블 양쪽 모두 인덱스가 없을 때. 특히 Hash Join을 쓰기에 메모리가 모자랄 만큼 클 때 후보가 된다.
- 조인 키로 이미 정렬되어 있을 때 (인덱스 스캔 순서와 일치)
- 결과를 조인 키 순서로 정렬해야 할 때. 정렬을 조인과 함께 해결한다.
- 범위 조인(θ-Join, `<`, `>` 같은 비교로 결합하는 조인)에도 쓸 수 있다. 단 이것은 Oracle 이야기다. PostgreSQL의 Merge Join은 등호 조건에만 쓴다.
- PostgreSQL, Oracle에서 주로 사용

## 4. Hash Join (해시)

정렬도 인덱스도 없이 큰 테이블 두 개를 빠르게 조인하는 방법이다. 장 첫머리의 비유로 말하면 "동아리별 바구니"를 메모리에 만드는 방식이다.

### 해시 테이블 다시 보기

해시 함수는 키를 받아 정해진 범위의 번호로 바꾸는 함수다. 예를 들어 `hash(id) = id를 4로 나눈 나머지`라면 1은 1번, 2는 2번, 5는 다시 1번이 된다. 해시 테이블은 이 번호마다 칸(버킷)을 두고, 키를 자기 번호의 칸에 담는 구조다. 키 42를 찾을 때 모든 칸을 뒤질 필요 없이 `hash(42)`번 칸만 보면 된다. 그래서 찾는 비용이 테이블 크기와 상관없이 거의 일정하다(O(1)). 해시 인덱스도 같은 원리다([13장](/study/database/13-index-structure)).

중요한 성질이 하나 있다. 해시 함수는 같은 키를 같은 칸에 보낼 뿐, 키의 크고 작은 순서는 보존하지 않는다. 이 성질이 Hash Join의 장점이자 한계가 된다.

### 빌드와 프로브

작은 쪽 테이블로 메모리에 해시 테이블을 만들고(Build), 큰 쪽 테이블을 스캔하며 해시 테이블에서 매칭한다(Probe).

```
예시: employees(10만 행) JOIN departments(50행) ON dept_id = id

1단계 Build: 작은 테이블(departments)로 해시 테이블 생성
  hash(1) → {id:1, name:"영업부"}
  hash(2) → {id:2, name:"개발부"}
  hash(3) → {id:3, name:"인사부"}
  ...
  → 메모리에 50개 엔트리 생성

2단계 Probe: 큰 테이블(employees)을 한 행씩 스캔
  for each row in employees:
      key = hash(row.dept_id)
      해시 테이블에서 key 검색 → O(1) 매칭
      매치되면 결과에 추가

→ 총 비교: 해시 테이블 생성 O(50) + 프로브 O(100,000) = O(100,050)
   (Nested Loop라면 100,000 × 50 = 5,000,000회)
```

![Hash Join: 빌드 단계에서 작은 테이블로 해시 테이블을 만들고, 프로브 단계에서 큰 테이블의 행마다 해당 버킷만 확인](/images/study-database/15-hash-join-light.png)
![Hash Join: 빌드 단계에서 작은 테이블로 해시 테이블을 만들고, 프로브 단계에서 큰 테이블의 행마다 해당 버킷만 확인](/images/study-database/15-hash-join-dark.png)

그림의 해시 함수는 "id를 4로 나눈 나머지"다. 직원 김철수의 dept_id 2를 같은 함수에 넣으면 2번 버킷이 나오고, 그 버킷에서 개발부를 찾는다. 다른 버킷은 보지 않는다. 같은 버킷에 키가 여러 개 들어갈 수도 있으므로(1번 버킷의 영업부와 재무부), 버킷 안에서는 실제 키 값이 같은지 한 번 더 비교한다.

빌드 쪽을 작은 테이블로 하는 이유는 해시 테이블이 메모리에 올라가야 하기 때문이다. 50행으로 만든 해시 테이블은 몇 KB면 되지만, 10만 행으로 만들면 수 MB가 든다(아래 실측). 큰 테이블은 프로브 쪽에서 한 행씩 흘려보내므로 메모리를 거의 쓰지 않는다.

### EXPLAIN에서의 표시

`Hash Join`으로 표시된다(MySQL 8.0.18+, PostgreSQL). PostgreSQL에서 모든 직원과 부서 이름을 조인한 결과다.

```sql
EXPLAIN (ANALYZE, COSTS OFF)
SELECT e.name, d.name FROM employees e JOIN departments d ON d.id = e.dept_id;
```

```
 Hash Join (actual time=0.100..17.242 rows=100000.00 loops=1)
   Hash Cond: (e.dept_id = d.id)
   Buffers: shared hit=638
   ->  Seq Scan on employees e (actual time=0.006..6.440 rows=100000.00 loops=1)
         Buffers: shared hit=637
   ->  Hash (actual time=0.083..0.084 rows=50.00 loops=1)
         Buckets: 1024  Batches: 1  Memory Usage: 11kB
         Buffers: shared hit=1
         ->  Seq Scan on departments d (actual time=0.060..0.063 rows=50.00 loops=1)
               Buffers: shared hit=1
 Planning:
   Buffers: shared hit=4
 Planning Time: 0.066 ms
 Execution Time: 19.591 ms
```

`COSTS OFF`는 비용 숫자를 빼고 실제 값만 보여 달라는 옵션이다. 읽는 법은 다음과 같다.

- `Hash` 노드 아래의 `departments`가 빌드 쪽이다. 50행으로 해시 테이블을 만들었다.
- `Buckets: 1024  Batches: 1  Memory Usage: 11kB`: 버킷 1,024개짜리 해시 테이블이 메모리 11kB에 들어갔고, 디스크로 나누지 않았다(Batches 1).
- `Hash Join` 바로 아래 첫 자식 `employees`가 프로브 쪽이다. 10만 행을 순서대로 읽으며 해시 테이블에서 짝을 찾았다.
- 전체 실행 시간은 19.6ms다. 실행 전 계획에서 이 조인의 비용은 1,923.88이었다.

MySQL은 이 쿼리를 2절에서 본 Nested Loop로 실행한다. 조인 조건에 쓸 수 있는 인덱스(departments의 PK)가 있으면 MySQL의 기본 옵티마이저는 Nested Loop를 쓰고, 쓸 수 있는 인덱스가 없을 때 Hash Join을 쓰기 때문이다. 같은 조건을 만들려고 `IGNORE INDEX (PRIMARY)` 힌트로 departments의 PK를 못 쓰게 하면 Hash Join이 나온다(`employees.dept_id` 인덱스를 만들기 전에 얻은 결과다).

```sql
EXPLAIN FORMAT=TREE
SELECT e.name, d.name
FROM employees e
JOIN departments d IGNORE INDEX (PRIMARY) ON d.id = e.dept_id;
```

```
-> Inner hash join (e.dept_id = d.id)  (cost=500999 rows=500920)
    -> Table scan on e  (cost=21.5 rows=100184)
    -> Hash
        -> Table scan on d  (cost=5.25 rows=50)
```

PostgreSQL과 마찬가지로 `Hash` 아래의 `d`가 빌드 쪽, 첫 자식 `e`가 프로브 쪽이다. 표 형식 EXPLAIN에서는 다음처럼 보인다.

```
+----+-------------+-------+------------+------+---------------+------+---------+------+--------+----------+--------------------------------------------+
| id | select_type | table | partitions | type | possible_keys | key  | key_len | ref  | rows   | filtered | Extra                                      |
+----+-------------+-------+------------+------+---------------+------+---------+------+--------+----------+--------------------------------------------+
|  1 | SIMPLE      | d     | NULL       | ALL  | NULL          | NULL | NULL    | NULL |     50 |   100.00 | NULL                                       |
|  1 | SIMPLE      | e     | NULL       | ALL  | NULL          | NULL | NULL    | NULL | 100184 |    10.00 | Using where; Using join buffer (hash join) |
+----+-------------+-------+------------+------+---------------+------+---------+------+--------+----------+--------------------------------------------+
```

두 테이블 모두 type이 ALL이고, 둘째 줄 Extra에 `Using join buffer (hash join)`이 붙는다. 첫 줄의 테이블이 빌드 쪽, `Using join buffer (hash join)`이 붙은 줄의 테이블이 프로브 쪽이다.

### 인덱스가 있어도 Hash Join이 빠를 때

"인덱스가 있으니 Nested Loop가 빠르겠지"는 늘 맞지 않는다. 모든 직원 10만 명과 부서를 조인하는 위 쿼리를 MySQL에서 두 방법으로 각각 3번씩 재 보았다(`employees.dept_id` 인덱스를 만들기 전).

| 방법 | 하는 일 | 실제 시간 |
|---|---|---|
| Nested Loop (MySQL이 고른 계획) | 직원 10만 명마다 부서 PK를 1번씩, 모두 10만 번 찾기 | 56~58ms |
| Hash Join (`IGNORE INDEX`로 유도) | 부서 50행으로 해시 테이블을 만들고 직원을 한 번 훑기 | 16~18ms |

PK 찾기 한 번은 아주 빠르지만 10만 번이면 B+Tree를 10만 번 내려가야 한다. 거의 모든 행을 조인할 때는 한 번 훑으며 메모리에서 짝을 찾는 Hash Join이 이긴다. PostgreSQL이 같은 쿼리에 처음부터 Hash Join(약 17ms)을 고른 이유다. 반대로 2절의 "부서07 직원"처럼 일부만 필요하면 인덱스를 쓰는 Nested Loop가 이긴다(1.6ms). 몇 행을 조인하느냐가 갈림길이다.

### 적합한 상황

- 대용량 테이블 간 동등조인(`=`)
- 조인 키에 인덱스가 없을 때
- 한쪽 테이블이 메모리에 올라갈 수 있을 때
- 결과 행이 많아 Nested Loop로는 안쪽을 너무 많이 찾아야 할 때

### 제약

- 동등조인(`=`)에서만 사용 가능 (범위 비교 `>`, `<` 불가). 해시 함수가 값의 순서를 보존하지 않으므로, `a < b`를 만족하는 짝이 어느 버킷에 있는지 알 수 없다.
- Build 테이블이 메모리를 초과하면 디스크로 스필(Spill)이 발생하여 느려진다. 스필은 메모리에 다 담지 못한 데이터를 디스크 임시 파일로 흘려 쓰는 것이다.
- 빌드 단계가 끝나야 첫 결과가 나온다. `LIMIT 10`처럼 앞의 몇 행만 필요하면 바로바로 결과를 내는 Nested Loop가 유리할 수 있다.

### 메모리가 부족할 때: 배치로 나누기 (심화)

::: info 처음 읽는다면
이 절은 해시 테이블이 메모리 한도를 넘을 때 DBMS가 어떻게 처리하는지 보는 세부다. 처음에는 건너뛰고 5절로 가도 된다.
:::

해시 테이블이 메모리 한도를 넘으면, DBMS는 두 입력을 같은 해시 규칙으로 여러 조각(배치)으로 나눈다. 같은 키는 반드시 같은 번호의 배치로 가므로, 1번 배치끼리, 2번 배치끼리만 조인하면 된다. 첫 배치는 메모리에서 바로 처리하고, 나머지는 디스크 임시 파일에 써 두었다가 하나씩 불러와 처리한다.

![해시 테이블이 메모리를 넘칠 때 빌드와 프로브 입력을 같은 해시로 배치에 나누고, 같은 번호 배치끼리 조인](/images/study-database/15-hash-batches-light.png)
![해시 테이블이 메모리를 넘칠 때 빌드와 프로브 입력을 같은 해시로 배치에 나누고, 같은 번호 배치끼리 조인](/images/study-database/15-hash-batches-dark.png)

PostgreSQL에서 직원 10만 행으로 해시 테이블을 만드는 조인(3절에서 본, 정렬 없는 직원과 상세 정보의 조인)으로 확인했다. 메모리 한도는 `work_mem` × `hash_mem_multiplier`이고, 기본값은 4MB × 2다.

| work_mem | 해시 노드 출력 | 임시 파일 | 실행 시간 |
|---|---|---|---|
| 4MB (기본) | `Buckets: 131072  Batches: 1  Memory Usage: 5712kB` | 없음 | 39.9ms |
| 256kB | `Buckets: 16384  Batches: 16  Memory Usage: 424kB` | `temp read=1065 written=1065` | 41.3ms |

기본값에서는 5,712kB짜리 해시 테이블이 한도(8MB) 안에 들어갔다. work_mem을 256kB로 줄이자 16개 배치로 나뉘었고, 1,065블록을 임시 파일에 쓰고 다시 읽었다. 이 실험에서는 임시 파일이 운영체제의 파일 캐시에 머물러 시간 차이가 작았다. 하지만 데이터가 커서 실제 디스크까지 내려가면 쓰고 읽는 시간이 그대로 더해진다. EXPLAIN ANALYZE에서 `Batches`가 1보다 크면 이 상황이다.

MySQL은 해시 테이블 메모리를 `join_buffer_size`(MySQL 8.4 기본 256KB)로 제한한다. 필요한 메모리가 이보다 크면 디스크 파일을 써서 처리한다. 공식 문서는 이때 만들어지는 파일 수가 `open_files_limit`을 넘으면 조인이 실패할 수 있다고 경고한다.

### 등호 조건이 없는 조인 (심화)

::: info 처음 읽는다면
이 절은 `BETWEEN` 같은 범위 조건으로 조인할 때 두 DBMS가 실제로 무엇을 하는지 보는 세부다. 처음에는 건너뛰고 5절로 가도 된다.
:::

직원마다 급여 등급을 붙이는 쿼리는 등호가 아니라 범위로 조인한다.

```sql
SELECT e.name, e.salary, g.grade
FROM employees e
JOIN salary_grades g ON e.salary BETWEEN g.min_salary AND g.max_salary;
```

| name | salary | grade |
|---|---|---|
| 사원1 | 3919 | 1 |
| 사원2 | 4838 | 2 |
| 사원3 | 5757 | 3 |

(앞 3행만 보였다. 전체 결과는 직원 수와 같은 10만 행이다.) PostgreSQL 18은 Nested Loop를 고른다.

```
 Nested Loop  (cost=0.00..10388.06 rows=55556 width=15)
   Join Filter: ((e.salary >= g.min_salary) AND (e.salary <= g.max_salary))
   ->  Seq Scan on employees e  (cost=0.00..1637.00 rows=100000 width=15)
   ->  Materialize  (cost=0.00..1.07 rows=5 width=12)
         ->  Seq Scan on salary_grades g  (cost=0.00..1.05 rows=5 width=12)
```

등급 5행을 메모리에 담아 두고(`Materialize`), 직원 10만 명마다 5행과 비교한다(`Join Filter`). EXPLAIN ANALYZE로 보면 50만 쌍을 비교해 40만 쌍을 버렸다(`Rows Removed by Join Filter: 400000`). `enable_nestloop`를 꺼도 이 쿼리는 `Disabled: true`라는 표시와 함께 여전히 Nested Loop로 실행된다. 범위 조건에는 Hash Join도 Merge Join도 쓸 수 없어서 다른 선택지가 없기 때문이다. PostgreSQL 문서도 해시 조인과 병합 조인에 쓰는 연산자는 사실상 같음(`=`)이어야 한다고 설명한다.

MySQL 8.4의 결과는 이름이 다르다.

```
-> Filter: (e.salary between g.min_salary and g.max_salary)  (cost=50235 rows=55730) (actual time=0.579..74 rows=100000 loops=1)
    -> Inner hash join (no condition)  (cost=50235 rows=55730) (actual time=0.548..53.1 rows=500000 loops=1)
        -> Table scan on e  (cost=237 rows=100324) (actual time=0.41..28.9 rows=100000 loops=1)
        -> Hash
            -> Table scan on g  (cost=0.75 rows=5) (actual time=0.0825..0.084 rows=5 loops=1)
```

`Inner hash join (no condition)`이라고 나오지만 해시로 짝을 좁히지는 못한다. 해시 키로 쓸 등호 조건이 없으니, 등급 5행을 버퍼에 담아 두고 직원마다 5행과 모두 짝지어 50만 쌍(`rows=500000`)을 만든 뒤, 위의 `Filter`가 범위 조건으로 10만 쌍만 남긴다. 하는 일은 PostgreSQL의 Nested Loop와 같고, 옛 Block Nested Loop와도 같다. MySQL 8.0.20부터 Block Nested Loop 자리를 Hash Join이 대신하면서 이런 조인에도 hash join이라는 이름이 붙었다. "Hash Join은 등호 조인에만 쓴다"는 원리와 어긋나 보이지만, 이름만 그럴 뿐 실제로 해시로 짝을 찾지는 않는다.

## 5. 세 알고리즘 비교

| 항목 | Nested Loop | Sort-Merge | Hash Join |
|------|------------|------------|-----------|
| 시간 복잡도 | O(N × M) | O(N log N + M log M) | O(N + M) |
| 인덱스 필요 | 있으면 매우 유리 | 불필요 | 불필요 |
| 조인 조건 | 모든 조건 가능 | 등호(`=`). Oracle은 `<`, `>` 같은 범위 비교도 가능 | 동등조인(`=`)만 |
| 메모리 | 적게 사용 | 정렬 버퍼 필요 | 해시 테이블 메모리 필요 |
| 적합한 규모 | 소량 또는 인덱스 있을 때 | 대량 + 이미 정렬 | 대량 + 인덱스 없음 |
| 첫 결과가 나오는 시점 | 바로 | 정렬이 끝난 뒤(이미 정렬돼 있으면 바로) | 빌드가 끝난 뒤 |
| MySQL | 기본 사용 | 미지원 | 8.0.18+ 지원(8.0.20부터 Block Nested Loop 대체) |
| PostgreSQL | 지원 | 지원 | 지원 |

표의 시간 복잡도를 읽을 때 주의할 점이 있다.

- Nested Loop의 O(N × M)은 안쪽에 인덱스가 없을 때다. 안쪽 조인 키에 인덱스가 있으면 O(N × log M)으로 줄어든다(2절).
- Sort-Merge의 O(N log N + M log M)은 정렬 비용이다. 입력이 이미 정렬되어 있으면 병합 비용 O(N + M)만 남는다(3절).
- Hash Join의 O(N + M)은 해시 테이블이 메모리에 들어갈 때다. 넘치면 디스크 쓰기와 읽기가 더해진다(4절).

같은 쿼리에 두 DBMS가 실제로 고른 방법을 모으면 다음과 같다(이 장의 실습, 특별한 표시가 없으면 `employees.dept_id` 인덱스를 만들기 전).

| 쿼리 | PostgreSQL 18 | MySQL 8.4 |
|---|---|---|
| 모든 직원 + 부서 이름 (10만 × 50) | Hash Join (부서로 빌드) | Nested Loop (부서 PK, eq_ref) |
| 부서07의 직원 | Hash Join | Nested Loop (직원이 바깥) |
| 부서07의 직원, `idx_dept_id` 생성 후 | Nested Loop (부서가 바깥) | Nested Loop (부서가 바깥) |
| 직원 10명 + 상세 주소 | Nested Loop | Nested Loop |
| 직원 + 상세 주소 10만 × 10만, `ORDER BY e.id` | Merge Join | Nested Loop + 정렬 |
| 직원 + 상세 주소 10만 × 10만, 정렬 없음 | Hash Join | Nested Loop |
| 직원 + 급여 등급 (범위 조건) | Nested Loop | `Inner hash join (no condition)` + Filter |

## 6. 옵티마이저의 선택 기준

옵티마이저가 세 방법 중 하나를 고르는 대략의 흐름은 다음과 같다. 실제로는 이 순서대로 질문하는 것이 아니라 후보마다 비용을 계산해 비교하지만, 어떤 조건에서 무엇이 유리한지 감을 잡는 데 쓸 수 있다.

![옵티마이저의 조인 알고리즘 선택 기준: 인덱스와 바깥 행 수, 등호 조인 여부, 메모리 크기에 따른 분기](/images/study-database/15-join-choice-light.png)
![옵티마이저의 조인 알고리즘 선택 기준: 인덱스와 바깥 행 수, 등호 조인 여부, 메모리 크기에 따른 분기](/images/study-database/15-join-choice-dark.png)

1. 조인 키에 인덱스가 있고 바깥 행이 적으면 Nested Loop(인덱스 룩업)가 가장 싸다.
2. 그렇지 않고 등호 조인이 아니면(범위 조건) 해시도 병합도 쓸 수 없으니 Nested Loop로 한다. Oracle은 이때 Sort-Merge도 고려한다.
3. 등호 조인이고 빌드 쪽이 메모리에 들어가면 Hash Join이 유력하다.
4. 빌드 쪽이 메모리에 들어가지 않으면 PostgreSQL과 Oracle은 Sort-Merge를 고려한다. 입력이 이미 정렬되어 있다면 더 유리하다. MySQL은 Sort-Merge가 없으므로 디스크를 쓰는 Hash Join으로 처리한다.

실제로는 옵티마이저가 통계 정보(행 수, 카디널리티, 메모리 크기)를 바탕으로 각 알고리즘의 예상 비용을 계산하여 가장 저렴한 방법을 선택한다. EXPLAIN 결과에서 어떤 알고리즘이 선택되었는지 확인할 수 있다.

옵티마이저가 나쁜 선택을 했다면 다음 순서로 바로잡는다.

1. 통계를 갱신한다(MySQL `ANALYZE TABLE`, PostgreSQL `ANALYZE`). 행 수 추정이 틀리면 조인 순서와 방법이 모두 틀린다([14장](/study/database/14-execution-plan)).
2. 조인 키에 인덱스를 만든다. 특히 자식 테이블의 외래 키 컬럼이다([16장](/study/database/16-index-strategy)).
3. 그래도 안 되면 힌트를 쓴다. MySQL은 `JOIN_ORDER`, `STRAIGHT_JOIN`처럼 조인 순서를 정하는 힌트와, Hash Join을 켜고 끄는 `BNL`, `NO_BNL` 힌트를 제공한다. 힌트는 데이터가 바뀌어도 고정되므로 마지막 수단이다.

::: tip 핵심 정리
- 논리적 조인(INNER, LEFT 등)은 결과를, 물리적 조인 알고리즘은 그 결과를 만드는 방법을 정한다. 알고리즘이 달라도 결과는 같다.
- Nested Loop는 바깥 행마다 안쪽을 찾는다. 안쪽 조인 키에 인덱스가 있고 바깥 행이 적을 때 가장 빠르며, 그래서 걸러진 뒤 작은 쪽을 드라이빙 테이블로 둔다.
- Sort-Merge는 정렬한 두 입력을 나란히 훑는다. 이미 정렬된 입력에 유리하고, PostgreSQL에서는 등호 조건에만 쓰며 MySQL에는 없다.
- Hash Join은 작은 쪽으로 해시 테이블을 만들어 큰 쪽으로 짝을 찾는다. 인덱스 없는 대용량 등호 조인에 유리하고, 메모리를 넘치면 디스크로 나눠 처리한다.
- 물리적 조인 알고리즘: Nested Loop(인덱스 있을 때), Hash Join(대용량 동등조인), Sort-Merge(대용량 정렬 데이터).
- 옵티마이저가 인덱스 유무, 테이블 크기, 조인 조건을 보고 알고리즘을 자동 선택한다. 선택 결과는 EXPLAIN에서 확인한다.
:::

## 다음 챕터

- 다음: [16장 인덱스 설계: 복합 인덱스와 커버링 인덱스](/study/database/16-index-strategy)
