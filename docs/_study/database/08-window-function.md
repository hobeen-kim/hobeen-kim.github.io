---
title: "윈도우 함수: 행을 줄이지 않고 순위와 누계 구하기"
description: "OVER, PARTITION BY, ORDER BY, 프레임으로 행을 남긴 채 순위, 앞뒤 행 값, 누계, 이동 평균을 구하는 윈도우 함수를 실제 실행 결과로 익히고, 기본 프레임 함정을 짚는다."
date: 2026-04-14
tags: [데이터베이스, SQL, 윈도우함수, 순위, 누계]
prev: /study/database/07-aggregation
next: /study/database/09-db-objects
---

# 윈도우 함수: 행을 줄이지 않고 순위와 누계 구하기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 윈도우 함수란 무엇이고 GROUP BY와 무엇이 다른가?
윈도우 함수는 행을 줄이지 않고, 각 행마다 그 행과 관련된 행들의 묶음(윈도우)을 보고 계산한 값을 그 행 옆에 붙이는 함수다.

GROUP BY는 같은 값끼리 묶어 그룹마다 한 행으로 줄인다. 직원 7명을 부서별로 GROUP BY하면 3행이 남고 개별 직원은 결과에서 사라진다. 반면 AVG(salary) OVER (PARTITION BY dept_id)는 7행을 그대로 두고 직원마다 소속 부서의 평균을 붙인다.

그래서 "내 급여와 부서 평균을 나란히", "부서 안 순위", "처음부터 지금까지의 누계"처럼 개별 행과 집계를 함께 봐야 할 때 쓴다. 함수 뒤에 OVER 절이 붙으면 윈도우 함수다. SUM, AVG 같은 집계 함수도 OVER를 붙이면 윈도우 함수가 되고, ROW_NUMBER, RANK, LAG처럼 윈도우에서만 쓰는 함수도 있다. MySQL은 8.0부터 지원한다. 자세한 설명은 2~3절에 있다.
:::

::: details Q2. (기본) OVER 절의 PARTITION BY, ORDER BY, 프레임은 각각 무엇을 정하는가?
PARTITION BY는 어떤 행끼리 함께 볼지(창을 나누는 기준), ORDER BY는 창 안의 순서, 프레임은 그 순서에서 지금 행을 기준으로 어디부터 어디까지를 계산에 쓸지를 정한다.

- PARTITION BY dept_id: 부서마다 따로 계산한다. 생략하면 결과 전체가 창 하나다.
- ORDER BY: 순위 함수와 LAG, LEAD는 ORDER BY가 있어야 뜻이 생긴다. SUM 같은 집계 윈도우 함수에 ORDER BY를 넣으면 뜻이 "창 전체의 합"에서 "처음부터 지금 행까지의 누계"로 바뀐다.
- 프레임: ROWS BETWEEN 2 PRECEDING AND CURRENT ROW처럼 행 범위를 정한다. 이동 평균에 쓴다.

학교로 비유하면 PARTITION BY는 반 나누기, ORDER BY는 번호순으로 줄 세우기, 프레임은 "내 앞의 두 명과 나"처럼 계산에 넣을 사람 고르기다. 자세한 설명은 4절과 9절에 있다.
:::

::: details Q3. (기본) ROW_NUMBER, RANK, DENSE_RANK의 차이는?
셋 다 순서대로 번호를 매기지만 동점을 다루는 방식이 다르다. 급여가 900, 800, 800, 700이면 다음과 같다.

| 함수 | 900 | 800 | 800 | 700 |
|---|---|---|---|---|
| ROW_NUMBER | 1 | 2 | 3 | 4 |
| RANK | 1 | 2 | 2 | 4 |
| DENSE_RANK | 1 | 2 | 2 | 3 |

ROW_NUMBER는 동점에도 서로 다른 번호를 준다. 동점끼리 누가 앞 번호를 받을지는 정해져 있지 않으므로, 늘 같게 하려면 ORDER BY salary DESC, emp_id처럼 유일한 컬럼을 덧붙인다. RANK는 동점에 같은 순위를 주고 그 수만큼 다음 순위를 건너뛴다(올림픽 메달 순위와 같다). DENSE_RANK는 건너뛰지 않는다.

"딱 N개"가 필요하면 ROW_NUMBER, "N등까지 동점 포함"이면 RANK나 DENSE_RANK를 쓴다. 자세한 설명은 5절에 있다.
:::

::: details Q4. (기본) 그룹별 상위 N개(예: 부서별 급여 상위 2명)는 어떻게 구하는가?
PARTITION BY로 그룹마다 순위를 매긴 뒤, 바깥 쿼리에서 순위가 N 이하인 행만 고른다.

```sql
SELECT emp_name, dept_id, salary
FROM (
    SELECT emp_name, dept_id, salary,
           ROW_NUMBER() OVER (PARTITION BY dept_id
                              ORDER BY salary DESC, emp_id) AS rn
    FROM employees
) ranked
WHERE rn <= 2;
```

서브쿼리(또는 WITH로 쓰는 CTE)로 한 번 감싸야 하는 이유는 윈도우 함수가 WHERE, GROUP BY, HAVING이 모두 끝난 뒤에 계산되기 때문이다. 같은 쿼리의 WHERE에서는 rn이 아직 없다. MySQL은 Unknown column 'rn' 오류를, WHERE에 윈도우 함수를 직접 쓰면 오류 3593을 낸다.

동점 처리도 정해야 한다. ROW_NUMBER는 정확히 N명을 고르고, RANK는 N등 동점이 있으면 N명보다 많이 고른다. 그룹이 많고 그룹마다 행이 아주 많으면 LATERAL 조인이 더 빠를 수 있다. 자세한 설명은 6절에 있다.

면접 팁: "윈도우 함수는 WHERE 뒤에 계산된다"까지 말하면 왜 서브쿼리가 필요한지까지 답한 셈이다.
:::

::: details Q5. (기본) LAG와 LEAD는 무엇이고 언제 쓰는가?
LAG(컬럼, n, 기본값)는 정렬 순서에서 n행 앞의 값을, LEAD는 n행 뒤의 값을 현재 행으로 가져온다. n을 생략하면 1, 기본값을 생략하면 NULL이다.

월별 매출이 80000, 120000, 80000이면 LAG(total_amount)는 NULL, 80000, 120000이 된다. 그래서 전월 대비 증감률, 직전 주문과의 금액 차이, 다음 로그인까지 걸린 시간, 상태 변경 이력에서 "바로 전 상태"처럼 앞뒤 행과 비교하는 계산을 자기 자신과 조인하지 않고 한 번에 구할 수 있다.

주의할 점이 세 가지 있다. 기본값을 0으로 주면 첫 행의 증감이 "자기 값 - 0"이 되어 의미 없는 숫자가 나온다. ORDER BY 값이 같은 행이 있으면 그 사이의 앞뒤가 정해지지 않는다. 데이터가 없는 달이 있으면 "한 행 앞"이 "한 달 전"이 아니다. 자세한 설명은 7절과 11절의 실습 4에 있다.
:::

::: details Q6. (기본) 누적 합과 이동 평균은 어떻게 구하는가?
SUM과 AVG에 OVER를 붙이고 프레임으로 범위를 정한다.

```sql
SELECT order_date, amount,
       SUM(amount) OVER (ORDER BY order_date, order_id
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS running_total,
       AVG(amount) OVER (ORDER BY order_date, order_id
                         ROWS BETWEEN 2 PRECEDING AND CURRENT ROW) AS moving_avg_3
FROM orders;
```

누적 합은 "처음부터 지금 행까지", 3행 이동 평균은 "앞 2행과 지금 행"의 범위를 계산한다. 첫 행과 둘째 행은 앞 행이 모자라서 있는 행만으로 평균을 낸다. PARTITION BY customer_id를 더하면 고객마다 따로 누적한다.

누계는 ORDER BY만 써도 구해지지만, 이때 기본 프레임이 RANGE라서 정렬 값이 같은 행이 있으면 누계가 튄다(Q7). 그래서 ROWS를 명시하고 정렬 기준을 유일하게 만드는 편이 안전하다. 자세한 설명은 8~9절에 있다.
:::

::: details Q7. (심화) 프레임을 생략한 SUM() OVER (ORDER BY ...)는 왜 누계가 예상과 다를 수 있는가? ROWS와 RANGE의 차이는?
OVER에 ORDER BY만 쓰고 프레임을 생략하면 기본 프레임이 RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW가 되기 때문이다. RANGE는 행의 위치가 아니라 ORDER BY 값으로 범위를 정한다. 그래서 현재 행과 정렬 값이 같은 행(동점, peer)을 모두 프레임에 넣는다.

같은 날(2026-02-03) 주문 두 건이 20,000원과 40,000원이면, SUM(amount) OVER (ORDER BY order_date)는 두 행 모두에 140,000을 보여 준다. 한 행씩 쌓이는 누계를 기대했다면 앞 행은 100,000이어야 한다. ROWS로 프레임을 쓰면 100,000과 140,000이 나온다.

ROWS는 "앞으로 2행"처럼 행 위치로, RANGE는 "같은 값까지", "30일 전까지"처럼 정렬 값으로 범위를 센다. 해결책은 ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW를 명시하거나 ORDER BY order_date, order_id처럼 동점을 없애는 것이다. LAST_VALUE가 파티션의 마지막 값이 아니라 현재 행의 값을 돌려주는 것도 같은 기본 프레임 때문이다. MySQL과 PostgreSQL 모두 이 규칙을 따른다. 자세한 설명은 10절에 있다.

면접 팁: 실행 결과 예와 함께 "기본 프레임이 RANGE라서 동점이 함께 더해진다"고 말하면 깊이 있는 답이 된다.
:::

::: info 학습 목표
- 윈도우 함수가 GROUP BY와 어떻게 다른지(행을 남긴다) 같은 데이터의 결과로 설명할 수 있다.
- OVER 절의 PARTITION BY, ORDER BY, 프레임이 각각 무엇을 정하는지 설명할 수 있다.
- ROW_NUMBER, RANK, DENSE_RANK로 순위를 매기고, 그룹별 상위 N개를 구할 수 있다.
- LAG, LEAD로 앞뒤 행 값을 가져오고, SUM과 AVG에 OVER를 붙여 누계와 이동 평균을 구할 수 있다.
- 기본 프레임 때문에 누계가 예상과 달라지는 경우를 알아보고 피할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [7장 집계와 GROUP BY](/study/database/07-aggregation), [6장 서브쿼리](/study/database/06-subquery)(6절과 실습에서 FROM 절 서브쿼리를 쓴다)
- 이 장에서 처음 나오는 말
  - 윈도우 함수(window function): 행을 줄이지 않고 각 행 옆에 관련된 행들로 계산한 값을 붙이는 함수다. OVER 절이 붙는다.
  - 윈도우(창): 한 행이 계산할 때 들여다보는 행들의 묶음이다.
  - 파티션(partition): PARTITION BY로 나눈 묶음이다. 7장의 바구니와 비슷하지만 행이 합쳐지지 않는다.
  - 프레임(frame): 파티션 안에서 지금 행을 기준으로 계산에 실제로 쓰는 범위다.
  - 동점(peer): ORDER BY 값이 서로 같은 행이다.
  - 누계와 이동 평균: 처음부터 지금까지의 합계, 그리고 최근 몇 개 값만으로 낸 평균이다.
:::

성적표를 떠올려 보자. 반 평균만 알고 싶으면 반별로 묶어 평균 한 줄을 내면 된다(7장의 GROUP BY). 그런데 학생 한 명 한 명의 점수 옆에 "반 평균"과 "반 등수"를 함께 적으려면, 학생 줄은 그대로 두고 각 줄에서 같은 반 학생들을 내다보며 계산해야 한다. 윈도우 함수가 바로 이 창문이다. 이 장은 직원과 주문 데이터에 창문을 내어 순위, 앞뒤 비교, 누계, 이동 평균을 구하고, 7장의 월별 매출 실습을 이어 간다.

## 1. 예제 데이터

7장과 같은 employees(직원)와 orders(주문) 테이블을 쓴다. 결과 표는 MySQL 8.4에서 실제로 실행해 얻은 값이다. 표준 SQL로 쓴 예제는 SQLite 3.43이나 PostgreSQL 18에서도 실행해 값을 맞춰 봤고, DBMS마다 다르게 나오는 곳은 본문에 밝혔다.

<strong>employees</strong>: 강서아는 급여가 아직 정해지지 않았고(NULL), 윤시우는 부서가 없다(NULL). 이서연과 박도윤은 급여가 같다.

| emp_id | emp_name | dept_id | salary |
|---|---|---|---|
| 1 | 김민준 | 10 | 6000000 |
| 2 | 이서연 | 10 | 5200000 |
| 3 | 박도윤 | 10 | 5200000 |
| 4 | 최지우 | 20 | 3800000 |
| 5 | 정하준 | 20 | 2900000 |
| 6 | 강서아 | 20 | `NULL` |
| 7 | 윤시우 | `NULL` | 4500000 |

<strong>orders</strong>: 테이블 구조는 다음과 같다.

```sql
-- 주문 테이블 예시
CREATE TABLE orders (
    order_id   INT PRIMARY KEY,
    order_date DATE,
    customer_id INT,
    amount     DECIMAL(12, 2)
);
```

2월 3일에 주문이 두 건(3번, 4번) 있다는 점을 기억해 둔다. 10절의 함정이 여기서 생긴다.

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

MySQL은 평균을 소수점 아래 네 자리(정수 컬럼)나 여섯 자리(`DECIMAL(12, 2)` 컬럼)까지 보여 준다. 7장 1절에서 설명한 표시 방식의 차이일 뿐 값은 같다.

## 2. 윈도우 함수란: 행을 남긴 채 주변 행을 본다

7장의 GROUP BY로 부서별 평균 급여를 구하면 부서마다 한 행만 남는다. 그런데 "직원마다 자기 급여와 부서 평균을 나란히 보고 싶다"면 직원 행을 지우면 안 된다. 이 절은 행을 지우지 않고 집계하는 방법을 본다.

쉽게 말하면 윈도우 함수는 각 행에 창문을 하나씩 달아 주는 것이다. 행마다 창문 너머로 관련된 행들(같은 부서 직원들, 자기보다 앞선 주문들)을 내다보고 계산한 값을 자기 옆에 적는다. 결과 행 수는 그대로다.

정확히 말하면 <strong>윈도우 함수(Window Function)</strong>는 행을 그룹으로 묶지 않고, 각 행이 자신의 결과를 유지하면서 주변 행들을 참조하는 함수이다.

```sql
함수명() OVER (
    PARTITION BY 그룹기준컬럼
    ORDER BY 정렬기준컬럼
    ROWS BETWEEN 시작 AND 끝
)
```

한 줄씩 읽어 보자.

- `함수명()`: 무엇을 계산할지다. `SUM`, `AVG`, `COUNT` 같은 집계 함수나 `ROW_NUMBER`, `RANK`, `LAG` 같은 윈도우 전용 함수가 온다.
- `OVER (...)`: 이 함수가 윈도우 함수라는 표시다. 괄호 안에서 창문의 모양을 정한다. 괄호 안이 비어도 된다.
- `PARTITION BY`: 어떤 행끼리 같은 창으로 볼지 정한다(4절).
- `ORDER BY`: 창 안에서 행의 순서를 정한다(4절).
- `ROWS BETWEEN 시작 AND 끝`: 그 순서에서 지금 행 기준 어디부터 어디까지를 계산에 쓸지 정한다. 이 범위를 프레임이라고 한다(9절).

가장 단순한 형태는 `OVER ()`다. 괄호가 비어 있으면 결과 전체가 창 하나가 된다.

```sql
SELECT emp_name, salary,
       AVG(salary) OVER () AS all_avg,
       COUNT(*)    OVER () AS all_cnt
FROM employees
ORDER BY emp_id;
```

| emp_name | salary | all_avg | all_cnt |
|---|---|---|---|
| 김민준 | 6000000 | 4600000.0000 | 7 |
| 이서연 | 5200000 | 4600000.0000 | 7 |
| 박도윤 | 5200000 | 4600000.0000 | 7 |
| 최지우 | 3800000 | 4600000.0000 | 7 |
| 정하준 | 2900000 | 4600000.0000 | 7 |
| 강서아 | `NULL` | 4600000.0000 | 7 |
| 윤시우 | 4500000 | 4600000.0000 | 7 |

7행이 그대로 남고, 행마다 전체 평균과 전체 인원이 붙었다. GROUP BY 없이 `AVG(salary)`만 쓰면 1행이 되는 7장의 결과와 비교해 보면 차이가 분명하다. 집계 함수 안의 NULL 처리 규칙(AVG는 NULL을 뺀다)은 윈도우 함수에서도 같다.

윈도우 함수는 MySQL 8.0, PostgreSQL 8.4, SQLite 3.25부터 쓸 수 있다. MySQL 5.7 이하에서는 쓸 수 없다.

정리하면 윈도우 함수는 함수 뒤에 `OVER`가 붙은 함수이고, 행을 줄이지 않고 각 행 옆에 계산 결과를 붙인다.

## 3. GROUP BY와의 차이

같은 데이터에 GROUP BY와 윈도우 함수를 각각 써서 결과를 나란히 보자. 이 비교가 윈도우 함수를 이해하는 가장 빠른 길이다.

```sql
-- GROUP BY: 부서별로 행이 합쳐짐 (결과 행 수 = 부서 수)
SELECT dept_id, AVG(salary)
FROM employees
GROUP BY dept_id;

-- 윈도우 함수: 원래 행 수 유지하면서 부서 평균을 각 행에 표시
SELECT emp_name, dept_id, salary,
       AVG(salary) OVER (PARTITION BY dept_id) AS dept_avg
FROM employees;
```

첫 번째 쿼리(GROUP BY)의 결과는 3행이다.

| dept_id | AVG(salary) |
|---|---|
| 10 | 5466666.6667 |
| 20 | 3350000.0000 |
| `NULL` | 4500000.0000 |

두 번째 쿼리(윈도우 함수)의 결과는 7행이다.

| emp_name | dept_id | salary | dept_avg |
|---|---|---|---|
| 윤시우 | `NULL` | 4500000 | 4500000.0000 |
| 김민준 | 10 | 6000000 | 5466666.6667 |
| 이서연 | 10 | 5200000 | 5466666.6667 |
| 박도윤 | 10 | 5200000 | 5466666.6667 |
| 최지우 | 20 | 3800000 | 3350000.0000 |
| 정하준 | 20 | 2900000 | 3350000.0000 |
| 강서아 | 20 | `NULL` | 3350000.0000 |

![GROUP BY는 7행을 3행으로 줄이고, 윈도우 함수는 7행을 남긴 채 부서 평균을 붙인다](/images/study-database/08-groupby-vs-window-light.png)
![GROUP BY는 7행을 3행으로 줄이고, 윈도우 함수는 7행을 남긴 채 부서 평균을 붙인다](/images/study-database/08-groupby-vs-window-dark.png)

두 결과의 평균값은 같다. 다른 점은 행 수다.

- GROUP BY는 바구니마다 한 행을 만들고 개별 직원을 지운다. 그래서 SELECT에 emp_name을 쓸 수 없다(7장 5절).
- 윈도우 함수는 직원 행을 모두 남기고, 행마다 같은 부서 직원들로 계산한 평균을 붙인다. 그래서 emp_name, salary와 dept_avg를 한 행에 함께 볼 수 있다.
- 급여가 NULL인 강서아도 행이 남고, 부서 평균 3,350,000을 받는다. 평균 계산에서는 강서아의 NULL이 빠진다.

이렇게 붙인 값으로 바로 비교할 수 있다. 예를 들어 `salary - AVG(salary) OVER (PARTITION BY dept_id)`는 "부서 평균보다 얼마 더 받는가"다. GROUP BY로 같은 결과를 얻으려면 부서별 평균을 따로 구해 원래 테이블과 다시 조인해야 한다.

정리하면 GROUP BY는 행을 줄이고, 윈도우 함수는 행을 남긴다. 개별 행과 집계를 함께 봐야 하면 윈도우 함수를 쓴다.

## 4. PARTITION BY와 ORDER BY

OVER 괄호 안에서 가장 많이 쓰는 두 가지가 PARTITION BY와 ORDER BY다. 이 절은 각각이 계산 결과를 어떻게 바꾸는지 본다.

<strong>PARTITION BY</strong>는 창을 나누는 기준이다. 7장의 GROUP BY처럼 같은 값끼리 묶지만, 묶음(파티션) 안의 행들을 합치지 않는다. `PARTITION BY dept_id`라고 쓰면 각 직원은 자기 부서 직원들만 내다본다. PARTITION BY를 생략하면 결과 전체가 파티션 하나다(2절의 `OVER ()`). GROUP BY처럼 NULL끼리도 한 파티션이 된다.

<strong>OVER 안의 ORDER BY</strong>는 파티션 안의 행 순서를 정한다. 두 가지 쓰임이 있다.

1. 순위 함수(ROW_NUMBER, RANK 등)와 LAG, LEAD는 순서가 있어야 뜻이 생긴다. "1등", "바로 앞 행"은 순서를 정해야 말할 수 있다.
2. SUM, AVG 같은 집계 함수에 ORDER BY를 넣으면 뜻이 바뀐다. "파티션 전체의 합"이 "파티션 처음부터 지금 행까지의 합", 곧 누계가 된다.

두 번째 쓰임을 같은 쿼리에서 비교해 보자.

```sql
SELECT emp_name, dept_id, salary,
       SUM(salary) OVER (PARTITION BY dept_id)                AS dept_total,
       SUM(salary) OVER (PARTITION BY dept_id ORDER BY emp_id) AS dept_running
FROM employees
ORDER BY dept_id, emp_id;
```

| emp_name | dept_id | salary | dept_total | dept_running |
|---|---|---|---|---|
| 윤시우 | `NULL` | 4500000 | 4500000 | 4500000 |
| 김민준 | 10 | 6000000 | 16400000 | 6000000 |
| 이서연 | 10 | 5200000 | 16400000 | 11200000 |
| 박도윤 | 10 | 5200000 | 16400000 | 16400000 |
| 최지우 | 20 | 3800000 | 6700000 | 3800000 |
| 정하준 | 20 | 2900000 | 6700000 | 6700000 |
| 강서아 | 20 | `NULL` | 6700000 | 6700000 |

- `dept_total`(ORDER BY 없음): 같은 부서의 모든 행이 같은 값, 곧 부서 합계를 받는다.
- `dept_running`(ORDER BY emp_id): 부서 안에서 emp_id 순으로 지금 행까지 더한 누계다. 10번 부서는 6,000,000 → 11,200,000 → 16,400,000으로 쌓인다. 부서가 바뀌면 누계가 0부터 다시 시작한다.
- 강서아의 누계는 6,700,000 그대로다. SUM은 NULL을 더하지 않는다.

ORDER BY가 들어가면 왜 누계가 되는지는 9~10절의 프레임에서 정확히 설명한다.

::: warning OVER 안의 ORDER BY와 쿼리 끝의 ORDER BY는 다르다
OVER 안의 ORDER BY는 계산 순서를 정할 뿐, 결과가 화면에 나오는 순서를 정하지 않는다. 결과 순서는 쿼리 맨 끝의 ORDER BY가 정한다. 3절의 윈도우 함수 결과가 부서 순으로 나온 것은 MySQL이 파티션을 나누려고 행을 정렬한 흔적일 뿐, 보장된 순서가 아니다. 순서가 중요하면 쿼리 끝에 ORDER BY를 쓴다.
:::

정리하면 PARTITION BY는 "누구와 함께 계산할지", OVER 안의 ORDER BY는 "어떤 순서로 계산할지"를 정한다. 집계 윈도우 함수에 ORDER BY를 넣으면 누계가 된다.

## 5. 순위 함수: ROW_NUMBER, RANK, DENSE_RANK

"급여 순위", "매출 순위"처럼 순서대로 번호를 매기는 일은 윈도우 함수의 대표적인 쓰임이다. 이 절은 세 순위 함수가 동점을 어떻게 다루는지 본다.

세 함수 모두 순위를 매기지만 동점 처리 방식이 다르다.

```sql
SELECT
    emp_name,
    salary,
    ROW_NUMBER() OVER (ORDER BY salary DESC) AS row_num,
    RANK()       OVER (ORDER BY salary DESC) AS rnk,
    DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_rnk
FROM employees;
```

숫자를 단순하게 해서 직원이 A, B, C, D 네 명이고 급여가 900, 800, 800, 700인 경우를 보자.

| emp_name | salary | ROW_NUMBER | RANK | DENSE_RANK |
|----------|--------|-----------|------|-----------|
| A | 900 | 1 | 1 | 1 |
| B | 800 | 2 | 2 | 2 |
| C | 800 | 3 | 2 | 2 |
| D | 700 | 4 | 4 | 3 |

- `ROW_NUMBER`: 동점도 서로 다른 번호 (순서는 비결정적)
- `RANK`: 동점이면 같은 순위, 다음 순위를 건너뜀 (2, 2, 4)
- `DENSE_RANK`: 동점이면 같은 순위, 다음 순위를 건너뛰지 않음 (2, 2, 3)

이 표는 SQLite에서 위 쿼리를 실제로 실행한 결과와 같다. RANK는 올림픽 메달 순위와 같다. 은메달이 두 명이면 동메달 없이 다음 사람이 4위가 된다. DENSE_RANK는 "몇 번째로 높은 급여 수준인가"를 센다고 보면 된다.

ROW_NUMBER의 "순서는 비결정적"이라는 말은 실제로 확인할 수 있다. 같은 네 명을 C, A, D, B 순서로 테이블에 넣고 같은 쿼리를 실행하면 B와 C의 번호가 바뀐다.

| emp_name | salary | row_num | rnk | dense_rnk |
|---|---|---|---|---|
| A | 900 | 1 | 1 | 1 |
| C | 800 | 2 | 2 | 2 |
| B | 800 | 3 | 2 | 2 |
| D | 700 | 4 | 4 | 3 |

동점끼리 누가 먼저인지는 DBMS가 행을 읽은 순서에 따라 달라진다. 페이지 번호나 "1등 한 명"처럼 결과가 늘 같아야 하는 곳에 ROW_NUMBER를 쓸 때는 `ORDER BY salary DESC, emp_id`처럼 유일한 컬럼을 끝에 덧붙인다.

### NULL은 몇 등인가

예제 employees로 같은 쿼리를 실행하면 급여가 NULL인 강서아가 어디에 서는지가 DBMS마다 다르다.

| emp_name | salary | MySQL 8.4 RANK | PostgreSQL 18 RANK |
|---|---|---|---|
| 김민준 | 6000000 | 1 | 2 |
| 이서연 | 5200000 | 2 | 3 |
| 박도윤 | 5200000 | 2 | 3 |
| 윤시우 | 4500000 | 4 | 5 |
| 최지우 | 3800000 | 5 | 6 |
| 정하준 | 2900000 | 6 | 7 |
| 강서아 | `NULL` | 7 | 1 |

MySQL은 NULL을 가장 작은 값처럼 다뤄 내림차순에서 맨 뒤에 둔다. PostgreSQL은 NULL을 가장 큰 값처럼 다뤄 내림차순(DESC)에서 맨 앞에 둔다. 그래서 PostgreSQL에서는 급여가 정해지지 않은 사람이 급여 1등이 된다. PostgreSQL에서는 `ORDER BY salary DESC NULLS LAST`로 NULL을 뒤로 보낸다. MySQL은 `NULLS LAST` 문법을 지원하지 않는다. 여러 DBMS에서 같은 결과가 필요하면 `WHERE salary IS NOT NULL`로 NULL을 미리 빼는 편이 가장 확실하다.

정리하면 ROW_NUMBER는 동점에도 다른 번호를, RANK는 같은 순위를 주고 건너뛰고, DENSE_RANK는 같은 순위를 주고 건너뛰지 않는다. 동점과 NULL의 순서를 늘 직접 정해 둔다.

## 6. 윈도우 함수가 계산되는 때와 그룹별 상위 N개

"부서별 급여 상위 2명", "카테고리별 최신 글 3개"처럼 그룹마다 상위 N개를 뽑는 일은 실무와 면접에서 모두 자주 나온다. 이 절은 그 방법과, 왜 그렇게 써야 하는지를 윈도우 함수의 계산 시점으로 설명한다.

먼저 부서별로 순위를 매겨 보자. PARTITION BY를 쓰면 순위가 부서마다 1부터 다시 시작한다.

```sql
SELECT emp_name, dept_id, salary,
       ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rn,
       RANK()       OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
FROM employees;
```

| emp_name | dept_id | salary | rn | rnk |
|---|---|---|---|---|
| 윤시우 | `NULL` | 4500000 | 1 | 1 |
| 김민준 | 10 | 6000000 | 1 | 1 |
| 이서연 | 10 | 5200000 | 2 | 2 |
| 박도윤 | 10 | 5200000 | 3 | 2 |
| 최지우 | 20 | 3800000 | 1 | 1 |
| 정하준 | 20 | 2900000 | 2 | 2 |
| 강서아 | 20 | `NULL` | 3 | 3 |

이제 rn이 2 이하인 행만 남기면 될 것 같다. 그런데 WHERE에 바로 쓰면 오류가 난다.

```sql
SELECT emp_name, ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rn
FROM employees
WHERE rn <= 2;   -- 오류

SELECT emp_name
FROM employees
WHERE ROW_NUMBER() OVER (ORDER BY salary DESC) <= 2;   -- 오류
```

```
-- MySQL 8.4
ERROR 1054 (42S22): Unknown column 'rn' in 'where clause'
ERROR 3593 (HY000): You cannot use the window function 'row_number' in this context.'

-- PostgreSQL 18
ERROR:  window functions are not allowed in WHERE
```

이유는 계산 순서에 있다. MySQL 문서는 결과 행이 FROM에서 시작해 WHERE, GROUP BY, HAVING 처리를 거쳐 정해지고, 윈도우 함수는 그 뒤, ORDER BY와 LIMIT과 SELECT DISTINCT보다 앞에서 계산된다고 설명한다. 7장의 실행 순서에 넣으면 다음과 같다.

```
FROM → WHERE → GROUP BY → HAVING → 윈도우 함수(SELECT 목록 계산) → DISTINCT → ORDER BY → LIMIT
```

WHERE가 행을 거르는 시점에는 순위가 아직 없다. 그래서 윈도우 함수 결과로 거르려면 쿼리를 한 번 감싸서, 순위가 다 계산된 결과를 바깥 쿼리의 WHERE로 거른다.

```sql
SELECT emp_name, dept_id, salary, rn
FROM (
    SELECT emp_name, dept_id, salary,
           ROW_NUMBER() OVER (PARTITION BY dept_id
                              ORDER BY salary DESC, emp_id) AS rn
    FROM employees
) ranked
WHERE rn <= 2
ORDER BY dept_id, rn;
```

| emp_name | dept_id | salary | rn |
|---|---|---|---|
| 윤시우 | `NULL` | 4500000 | 1 |
| 김민준 | 10 | 6000000 | 1 |
| 이서연 | 10 | 5200000 | 2 |
| 최지우 | 20 | 3800000 | 1 |
| 정하준 | 20 | 2900000 | 2 |

`FROM (...) ranked`는 괄호 안 쿼리의 결과를 ranked라는 이름의 임시 테이블처럼 쓰는 FROM 절 서브쿼리다([6장 서브쿼리](/study/database/06-subquery)). 같은 쿼리를 WITH 절로 쓰는 CTE(Common Table Expression, 쿼리 앞에서 이름을 붙여 두고 쓰는 임시 결과)로 바꾸면 위에서 아래로 읽혀서 더 읽기 쉽다. 결과는 같다.

```sql
WITH ranked AS (
    SELECT emp_name, dept_id, salary,
           ROW_NUMBER() OVER (PARTITION BY dept_id
                              ORDER BY salary DESC, emp_id) AS rn
    FROM employees
)
SELECT emp_name, dept_id, salary, rn
FROM ranked
WHERE rn <= 2
ORDER BY dept_id, rn;
```

개발팀은 이서연과 박도윤의 급여가 같다. ROW_NUMBER는 emp_id가 작은 이서연에게 2를 줘서 정확히 2명만 남겼다. 동점자를 모두 넣고 싶다면 RANK를 쓴다.

```sql
SELECT emp_name, dept_id, salary, rnk
FROM (
    SELECT emp_name, dept_id, salary,
           RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
    FROM employees
) ranked
WHERE rnk <= 2
ORDER BY dept_id, rnk;
```

| emp_name | dept_id | salary | rnk |
|---|---|---|---|
| 윤시우 | `NULL` | 4500000 | 1 |
| 김민준 | 10 | 6000000 | 1 |
| 이서연 | 10 | 5200000 | 2 |
| 박도윤 | 10 | 5200000 | 2 |
| 최지우 | 20 | 3800000 | 1 |
| 정하준 | 20 | 2900000 | 2 |

개발팀에서 3명이 나왔다. "상위 2명"이 정확히 2명이어야 하는지, 2등 동점자를 모두 보여 줘야 하는지는 요구 사항이 정한다. 쿼리를 쓰기 전에 확인한다.

::: info QUALIFY와 LATERAL
일부 분석용 DBMS(BigQuery, Snowflake 등)는 `QUALIFY rn <= 2`처럼 윈도우 함수 결과를 바로 거르는 절을 지원한다. PostgreSQL 18은 QUALIFY를 모르고, MySQL 8.4는 일반 배포판에서 "하이퍼그래프 옵티마이저를 켜야 한다"는 오류를 내며 거부한다. 두 DBMS에서는 서브쿼리나 CTE로 감싼다.

그룹이 아주 많고 그룹마다 행이 많으면, 그룹마다 인덱스로 상위 N개만 읽는 LATERAL 조인이 윈도우 함수보다 빠를 수 있다. MySQL 8.4와 PostgreSQL 모두 지원한다. 자세한 비교는 [DB 성능 최적화 4장](/study/db-optimization/04-query-refactoring)과 [Lateral Join 글](/posts/database/2025-04-20-leteraljoin)에 있다.
:::

정리하면 윈도우 함수는 WHERE, GROUP BY, HAVING 뒤에 계산된다. 그래서 그룹별 상위 N개는 PARTITION BY로 순위를 매긴 쿼리를 감싸고 바깥에서 거른다.

## 7. LAG와 LEAD: 앞 행과 뒤 행 가져오기

"지난달보다 매출이 늘었나?", "직전 주문보다 얼마를 더 썼나?"처럼 바로 앞이나 뒤 행과 비교하는 일이 많다. 이 절은 앞뒤 행의 값을 현재 행으로 가져오는 두 함수를 본다.

이전 행(`LAG`)과 다음 행(`LEAD`)의 값을 현재 행에서 참조한다.

![LAG는 앞 행의 값을 한 칸 내려 받고, LEAD는 뒤 행의 값을 한 칸 올려 받는다](/images/study-database/08-lag-lead-light.png)
![LAG는 앞 행의 값을 한 칸 내려 받고, LEAD는 뒤 행의 값을 한 칸 올려 받는다](/images/study-database/08-lag-lead-dark.png)

그림은 11절 실습의 월별 매출로 그렸다. LAG 열은 매출 열을 한 칸 아래로 민 것이고, LEAD 열은 한 칸 위로 민 것이다. 밀려서 비는 칸은 NULL이다. 주문 테이블에 써 보자.

```sql
SELECT
    order_date,
    amount,
    LAG(amount, 1, 0)  OVER (ORDER BY order_date) AS prev_amount,
    LEAD(amount, 1, 0) OVER (ORDER BY order_date) AS next_amount,
    amount - LAG(amount, 1, 0) OVER (ORDER BY order_date) AS mom_diff
FROM orders;
```

`LAG(컬럼, 오프셋, 기본값)`: 오프셋 이전 행의 값. 없으면 기본값 반환.

| order_date | amount | prev_amount | next_amount | mom_diff |
|---|---|---|---|---|
| 2026-01-05 | 30000.00 | 0.00 | 50000.00 | 30000.00 |
| 2026-01-20 | 50000.00 | 30000.00 | 20000.00 | 20000.00 |
| 2026-02-03 | 20000.00 | 50000.00 | 40000.00 | -30000.00 |
| 2026-02-03 | 40000.00 | 20000.00 | 60000.00 | 20000.00 |
| 2026-02-25 | 60000.00 | 40000.00 | 80000.00 | 20000.00 |
| 2026-03-14 | 80000.00 | 60000.00 | 25000.00 | 20000.00 |
| 2026-04-02 | 25000.00 | 80000.00 | 35000.00 | -55000.00 |
| 2026-04-18 | 35000.00 | 25000.00 | 90000.00 | 10000.00 |
| 2026-05-09 | 90000.00 | 35000.00 | 60000.00 | 55000.00 |
| 2026-05-27 | 60000.00 | 90000.00 | 0.00 | -30000.00 |

줄 단위로 읽어 보자.

- `LAG(amount, 1, 0)`: 날짜순으로 1행 앞의 amount를 가져온다. 첫 행은 앞 행이 없어 기본값 0이 들어갔다.
- `LEAD(amount, 1, 0)`: 1행 뒤의 amount를 가져온다. 마지막 행은 뒤 행이 없어 0이 들어갔다.
- `mom_diff`: 지금 금액에서 앞 행 금액을 뺀 값이다. 별칭은 "전월 대비(month over month)"라는 뜻이지만, 여기서는 행이 주문 하나씩이므로 실제로는 "직전 주문 대비"다. 월 단위 비교는 11절의 실습 4에서 한다.
- 오프셋을 2로 주면 2행 앞을 가져온다. 오프셋과 기본값을 생략하면 각각 1과 NULL이다.

이 결과에는 눈여겨볼 점이 두 가지 있다.

첫째, 첫 행의 `mom_diff`가 30000이다. 앞 주문이 없는데 기본값 0을 빼서 "직전보다 30,000원 늘었다"는 뜻이 됐다. 비교할 대상이 없으면 NULL이 더 정직하다. 기본값을 생략하면 첫 행은 NULL이 된다.

```sql
SELECT order_id, order_date, amount,
       LAG(amount) OVER (ORDER BY order_date, order_id) AS prev_amount
FROM orders
WHERE order_id <= 4;
```

| order_id | order_date | amount | prev_amount |
|---|---|---|---|
| 1 | 2026-01-05 | 30000.00 | `NULL` |
| 2 | 2026-01-20 | 50000.00 | 30000.00 |
| 3 | 2026-02-03 | 20000.00 | 50000.00 |
| 4 | 2026-02-03 | 40000.00 | 20000.00 |

둘째, 2월 3일 주문 두 건(3번, 4번)은 order_date가 같아서 둘 중 무엇이 "앞"인지 정해져 있지 않다. 이번 실행에서는 3번이 먼저 나왔지만 보장되지 않는다. 바로 위 쿼리처럼 `ORDER BY order_date, order_id`로 순서를 완전히 정해 두면 늘 같은 결과가 나온다.

정리하면 LAG는 앞 행, LEAD는 뒤 행의 값을 가져온다. 비교 대상이 없을 때 무엇을 돌려줄지(기본값)와 동점의 순서를 정해 두고 쓴다.

## 8. 집계 함수를 윈도우로: SUM, AVG OVER

7장에서 배운 SUM, AVG, COUNT, MIN, MAX도 그대로 윈도우 함수로 쓸 수 있다. 이 절은 누적 합계와 그룹 합계를 행마다 붙이는 두 예를 본다.

집계 함수에 OVER를 붙이면 윈도우 함수가 된다.

```sql
-- 누적 합계 (Running Total)
SELECT
    order_date,
    amount,
    SUM(amount) OVER (ORDER BY order_date) AS running_total
FROM orders;

-- 부서별 급여 합계를 각 행에 표시
SELECT
    emp_name,
    dept_id,
    salary,
    SUM(salary) OVER (PARTITION BY dept_id) AS dept_total
FROM employees;
```

첫 번째 쿼리(누적 합계)의 결과다.

| order_date | amount | running_total |
|---|---|---|
| 2026-01-05 | 30000.00 | 30000.00 |
| 2026-01-20 | 50000.00 | 80000.00 |
| 2026-02-03 | 20000.00 | 140000.00 |
| 2026-02-03 | 40000.00 | 140000.00 |
| 2026-02-25 | 60000.00 | 200000.00 |
| 2026-03-14 | 80000.00 | 280000.00 |
| 2026-04-02 | 25000.00 | 305000.00 |
| 2026-04-18 | 35000.00 | 340000.00 |
| 2026-05-09 | 90000.00 | 430000.00 |
| 2026-05-27 | 60000.00 | 490000.00 |

날짜순으로 금액이 쌓여 마지막 행에서 전체 합계 490,000이 된다. 그런데 2월 3일 두 행이 모두 140,000이다. 한 행씩 쌓였다면 앞 행은 80,000 + 20,000 = 100,000이어야 한다. 이 차이가 10절에서 볼 기본 프레임 함정이다.

두 번째 쿼리(부서 합계)의 결과다.

| emp_name | dept_id | salary | dept_total |
|---|---|---|---|
| 윤시우 | `NULL` | 4500000 | 4500000 |
| 김민준 | 10 | 6000000 | 16400000 |
| 이서연 | 10 | 5200000 | 16400000 |
| 박도윤 | 10 | 5200000 | 16400000 |
| 최지우 | 20 | 3800000 | 6700000 |
| 정하준 | 20 | 2900000 | 6700000 |
| 강서아 | 20 | `NULL` | 6700000 |

OVER 안에 ORDER BY가 없으니 같은 부서의 모든 행이 부서 합계를 받는다. 이 값으로 `salary / SUM(salary) OVER (PARTITION BY dept_id)`처럼 "부서 급여 총액에서 내 급여가 차지하는 비율"을 바로 구할 수 있다.

정리하면 집계 함수에 OVER를 붙이면 행을 남긴 채 집계값을 붙일 수 있다. ORDER BY가 없으면 파티션 전체, 있으면 처음부터 지금 행까지를 집계한다.

## 9. 프레임: ROWS BETWEEN으로 계산 범위 정하기

누계는 "처음부터 지금까지", 이동 평균은 "최근 몇 개만"을 계산한다. 이렇게 계산에 넣을 행의 범위를 직접 정하는 것이 프레임이다. 이 절은 프레임을 쓰는 법과 키워드를 본다.

ROWS BETWEEN은 윈도우 범위를 직접 지정한다.

```sql
-- 3행 이동 평균 (현재 행 포함, 앞 2행)
SELECT
    order_date,
    amount,
    AVG(amount) OVER (
        ORDER BY order_date
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS moving_avg_3
FROM orders;
```

| order_date | amount | moving_avg_3 |
|---|---|---|
| 2026-01-05 | 30000.00 | 30000.000000 |
| 2026-01-20 | 50000.00 | 40000.000000 |
| 2026-02-03 | 20000.00 | 33333.333333 |
| 2026-02-03 | 40000.00 | 36666.666667 |
| 2026-02-25 | 60000.00 | 40000.000000 |
| 2026-03-14 | 80000.00 | 60000.000000 |
| 2026-04-02 | 25000.00 | 55000.000000 |
| 2026-04-18 | 35000.00 | 46666.666667 |
| 2026-05-09 | 90000.00 | 50000.000000 |
| 2026-05-27 | 60000.00 | 61666.666667 |

`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`는 "앞의 2행부터 지금 행까지", 곧 최근 3행이다. 다섯 번째 행(2026-02-25)은 20,000, 40,000, 60,000의 평균 40,000이다. 첫 행은 앞 행이 없어 자기 값 하나(30,000)로, 둘째 행은 두 값(30,000, 50,000)으로 평균을 냈다. 행이 모자라면 있는 행만으로 계산한다.

이동 평균은 값이 들쭉날쭉할 때 흐름을 보는 데 쓴다. 주문 금액은 25,000에서 90,000까지 크게 오르내리지만, 3행 이동 평균은 33,333에서 61,667 사이로 한결 완만하다.

주요 범위 키워드:

| 키워드 | 의미 |
|--------|------|
| UNBOUNDED PRECEDING | 파티션의 첫 번째 행 |
| N PRECEDING | 현재 행에서 N행 앞 |
| CURRENT ROW | 현재 행 |
| N FOLLOWING | 현재 행에서 N행 뒤 |
| UNBOUNDED FOLLOWING | 파티션의 마지막 행 |

![프레임 키워드가 가리키는 행과, 이동 평균(2 PRECEDING ~ CURRENT ROW)과 누계(UNBOUNDED PRECEDING ~ CURRENT ROW)의 범위](/images/study-database/08-window-frame-light.png)
![프레임 키워드가 가리키는 행과, 이동 평균(2 PRECEDING ~ CURRENT ROW)과 누계(UNBOUNDED PRECEDING ~ CURRENT ROW)의 범위](/images/study-database/08-window-frame-dark.png)

그림은 5번 주문을 현재 행으로 놓았을 때 각 키워드가 가리키는 행이다. 키워드를 조합하면 다양한 범위를 만들 수 있다.

| 프레임 | 뜻 | 쓰임 |
|---|---|---|
| `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` | 처음부터 지금 행까지 | 누계 |
| `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW` | 앞 2행과 지금 행 | 3행 이동 평균 |
| `ROWS BETWEEN 1 PRECEDING AND 1 FOLLOWING` | 앞 1행, 지금 행, 뒤 1행 | 가운데 맞춘 이동 평균 |
| `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` | 파티션 전체 | 전체 합계, 마지막 값 |

프레임은 SUM, AVG, MIN, MAX, COUNT 같은 집계 함수와 FIRST_VALUE, LAST_VALUE에 적용된다. ROW_NUMBER, RANK, DENSE_RANK, LAG, LEAD는 언제나 파티션 전체를 보므로 프레임을 쓰지 않는다. MySQL 문서는 이런 함수에 프레임을 적어도 무시한다고 밝힌다.

정리하면 프레임은 지금 행을 기준으로 계산에 넣을 범위다. 누계와 이동 평균은 같은 SUM, AVG에 프레임만 달리 준 것이다.

## 10. 기본 프레임의 함정: 같은 값이 있으면 누계가 튄다

8절의 누계에서 2월 3일 두 행이 모두 140,000으로 나왔다. 이 절은 그 이유를 실행 결과로 확인하고, 피하는 법을 본다. 면접에서도 자주 나오는 내용이다.

프레임을 생략하면 DBMS가 기본 프레임을 쓴다. 기본값은 OVER 안에 ORDER BY가 있느냐에 따라 다르다. MySQL 문서의 설명을 옮기면 다음과 같다.

| OVER 안 | 기본 프레임 | 뜻 |
|---|---|---|
| ORDER BY 있음 | `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW` | 파티션 처음부터 현재 행까지. 현재 행과 정렬 값이 같은 행(동점)을 모두 포함한다 |
| ORDER BY 없음 | `RANGE BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING` | 파티션 전체 |

4절에서 ORDER BY를 넣자 합계가 누계로 바뀐 이유가 이것이다. 함정은 첫 줄의 RANGE에 있다. RANGE는 행의 위치가 아니라 ORDER BY 값으로 범위를 정한다. 그래서 "현재 행까지"가 "현재 행과 같은 날짜인 행까지"가 된다.

세 가지 누계를 나란히 놓고 확인해 보자.

```sql
SELECT order_id, order_date, amount,
       SUM(amount) OVER (ORDER BY order_date) AS default_frame,
       SUM(amount) OVER (ORDER BY order_date
                         ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW) AS rows_frame,
       SUM(amount) OVER (ORDER BY order_date, order_id) AS unique_order
FROM orders
ORDER BY order_date, order_id;
```

| order_id | order_date | amount | default_frame | rows_frame | unique_order |
|---|---|---|---|---|---|
| 1 | 2026-01-05 | 30000.00 | 30000.00 | 30000.00 | 30000.00 |
| 2 | 2026-01-20 | 50000.00 | 80000.00 | 80000.00 | 80000.00 |
| 3 | 2026-02-03 | 20000.00 | 140000.00 | 100000.00 | 100000.00 |
| 4 | 2026-02-03 | 40000.00 | 140000.00 | 140000.00 | 140000.00 |
| 5 | 2026-02-25 | 60000.00 | 200000.00 | 200000.00 | 200000.00 |
| 6 | 2026-03-14 | 80000.00 | 280000.00 | 280000.00 | 280000.00 |
| 7 | 2026-04-02 | 25000.00 | 305000.00 | 305000.00 | 305000.00 |
| 8 | 2026-04-18 | 35000.00 | 340000.00 | 340000.00 | 340000.00 |
| 9 | 2026-05-09 | 90000.00 | 430000.00 | 430000.00 | 430000.00 |
| 10 | 2026-05-27 | 60000.00 | 490000.00 | 490000.00 | 490000.00 |

![기본 프레임(RANGE)은 같은 날짜의 4번 주문까지 함께 더하고, ROWS는 현재 행까지만 더한다](/images/study-database/08-range-vs-rows-light.png)
![기본 프레임(RANGE)은 같은 날짜의 4번 주문까지 함께 더하고, ROWS는 현재 행까지만 더한다](/images/study-database/08-range-vs-rows-dark.png)

- `default_frame`: 3번 주문의 누계가 140,000이다. 기본 프레임 RANGE는 3번과 날짜가 같은 4번 주문(40,000)을 "현재 행까지"에 함께 넣었다. 그래서 3번과 4번이 같은 누계를 받는다.
- `rows_frame`: ROWS는 행 위치로 센다. 3번 주문까지만 더해 100,000이다.
- `unique_order`: 프레임은 기본(RANGE) 그대로지만, ORDER BY에 order_id를 더해 동점을 없앴다. 같은 값인 행이 없으니 RANGE도 한 행씩 쌓인다.

기본 프레임이 정말 RANGE인지는 직접 써서 비교하면 확인된다. `SUM(amount) OVER (ORDER BY order_date RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW)`의 결과는 `default_frame`과 한 행도 다르지 않다. MySQL 8.4, PostgreSQL 18, SQLite 모두 같은 결과를 낸다. 기본 프레임은 SQL 표준이 정한 규칙이다.

::: warning 날짜나 점수처럼 겹칠 수 있는 값으로 누계를 낼 때
누계를 "한 행씩 쌓이는 합"으로 쓰려면 둘 중 하나를 꼭 한다.

1. 프레임을 `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`로 직접 쓴다.
2. ORDER BY 끝에 기본 키 같은 유일한 컬럼을 더한다(`ORDER BY order_date, order_id`).

1번만 하면 동점끼리의 순서가 여전히 정해지지 않아, 3번과 4번 중 누가 100,000을 받을지가 실행마다 달라질 수 있다. 둘 다 하는 것이 가장 안전하다.
:::

같은 함정이 LAST_VALUE에도 있다. LAST_VALUE는 프레임의 마지막 값을 돌려준다. 그런데 기본 프레임은 "현재 행까지"이므로, 프레임의 마지막은 언제나 현재 행이다.

```sql
SELECT order_id, order_date, amount,
       FIRST_VALUE(amount) OVER (ORDER BY order_date, order_id) AS first_amt,
       LAST_VALUE(amount)  OVER (ORDER BY order_date, order_id) AS last_default,
       LAST_VALUE(amount)  OVER (ORDER BY order_date, order_id
                                 ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING) AS last_whole
FROM orders
WHERE order_id <= 5
ORDER BY order_date, order_id;
```

| order_id | order_date | amount | first_amt | last_default | last_whole |
|---|---|---|---|---|---|
| 1 | 2026-01-05 | 30000.00 | 30000.00 | 30000.00 | 60000.00 |
| 2 | 2026-01-20 | 50000.00 | 30000.00 | 50000.00 | 60000.00 |
| 3 | 2026-02-03 | 20000.00 | 30000.00 | 20000.00 | 60000.00 |
| 4 | 2026-02-03 | 40000.00 | 30000.00 | 40000.00 | 60000.00 |
| 5 | 2026-02-25 | 60000.00 | 30000.00 | 60000.00 | 60000.00 |

`last_default`는 "마지막 주문 금액"을 기대했지만 매 행의 자기 금액이 나왔다. 프레임을 파티션 전체로 넓힌 `last_whole`이 기대한 값(5번 주문의 60,000)이다. FIRST_VALUE는 프레임이 언제나 첫 행에서 시작하므로 이 문제가 없다.

### ROWS와 RANGE (심화)

::: info 처음 읽는다면
이 절은 프레임 단위를 행 개수가 아닌 값의 범위로 정하는 세부다. 처음에는 건너뛰고 실습으로 가도 된다.
:::

| 단위 | 범위를 세는 기준 | `2 PRECEDING`의 뜻 | 동점 |
|---|---|---|---|
| ROWS | 행의 위치 | 2행 앞 | 행마다 따로 센다 |
| RANGE | ORDER BY 값 | 정렬 값이 2만큼 작은 곳 | 함께 묶는다 |

RANGE는 동점을 묶는 탓에 함정이 되지만, 값으로 범위를 정할 수 있어서 쓸모도 있다. "최근 30일 매출 합계"처럼 행 개수가 아니라 기간으로 창을 잡을 때다. MySQL에서는 날짜 간격을 `INTERVAL`로 쓴다.

```sql
SELECT order_id, order_date, amount,
       SUM(amount) OVER (ORDER BY order_date
                         RANGE BETWEEN INTERVAL 30 DAY PRECEDING AND CURRENT ROW) AS last_30d
FROM orders
ORDER BY order_date, order_id;
```

| order_id | order_date | amount | last_30d |
|---|---|---|---|
| 1 | 2026-01-05 | 30000.00 | 30000.00 |
| 2 | 2026-01-20 | 50000.00 | 80000.00 |
| 3 | 2026-02-03 | 20000.00 | 140000.00 |
| 4 | 2026-02-03 | 40000.00 | 140000.00 |
| 5 | 2026-02-25 | 60000.00 | 120000.00 |
| 6 | 2026-03-14 | 80000.00 | 140000.00 |
| 7 | 2026-04-02 | 25000.00 | 105000.00 |
| 8 | 2026-04-18 | 35000.00 | 60000.00 |
| 9 | 2026-05-09 | 90000.00 | 125000.00 |
| 10 | 2026-05-27 | 60000.00 | 150000.00 |

5번 주문(2월 25일)은 30일 전인 1월 26일 이후의 주문 3건(3번, 4번, 5번)을 더해 120,000이다. 1월 주문들은 30일보다 오래돼 빠졌다. ROWS로는 이런 계산을 할 수 없다. PostgreSQL은 `RANGE BETWEEN INTERVAL '30 days' PRECEDING AND CURRENT ROW`로 쓰고 결과는 같다.

정리하면 OVER에 ORDER BY만 쓰면 기본 프레임은 RANGE라서 동점이 함께 계산된다. 누계에는 ROWS를 명시하고 정렬 기준을 유일하게 만든다.

## 11. 실습 2~4: 월별 매출 분석

7장의 실습 1에서 월별 매출 합계를 구했다. 이제 그 결과를 놓고 순위, 이동 평균, 전월 대비 증감률을 구한다. 세 실습 모두 실습 1의 쿼리를 FROM 절 서브쿼리 `monthly`로 감싸고, 그 위에 윈도우 함수를 쓰는 같은 모양이다.

![실습 흐름: orders에서 월별로 GROUP BY한 결과에 RANK, AVG OVER ROWS, LAG를 각각 적용한다](/images/study-database/08-practice-flow-light.png)
![실습 흐름: orders에서 월별로 GROUP BY한 결과에 RANK, AVG OVER ROWS, LAG를 각각 적용한다](/images/study-database/08-practice-flow-dark.png)

서브쿼리 `monthly`의 결과는 다음 5행이다(7장 실습 1).

| month | total_amount |
|---|---|
| 2026-01 | 80000.00 |
| 2026-02 | 120000.00 |
| 2026-03 | 80000.00 |
| 2026-04 | 60000.00 |
| 2026-05 | 150000.00 |

### 실습 2: 월별 매출 순위

```sql
SELECT
    month,
    total_amount,
    RANK() OVER (ORDER BY total_amount DESC) AS sales_rank
FROM (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS month,
        SUM(amount) AS total_amount
    FROM orders
    GROUP BY DATE_FORMAT(order_date, '%Y-%m')
) monthly;
```

| month | total_amount | sales_rank |
|---|---|---|
| 2026-05 | 150000.00 | 1 |
| 2026-02 | 120000.00 | 2 |
| 2026-01 | 80000.00 | 3 |
| 2026-03 | 80000.00 | 3 |
| 2026-04 | 60000.00 | 5 |

1월과 3월의 매출이 80,000원으로 같아 둘 다 3위이고, 다음 달(4월)은 4위가 아니라 5위다. RANK가 동점 수만큼 건너뛰었다. 결과가 순위 순으로 나온 것은 MySQL이 RANK를 계산하려고 정렬한 순서가 그대로 드러난 것이고, 보장된 순서는 아니다. 월 순서로 보려면 쿼리 끝에 `ORDER BY month`를 붙인다.

6절에서 본 계산 순서 덕분에 서브쿼리 없이 쓸 수도 있다. 윈도우 함수는 GROUP BY 뒤에 계산되므로, OVER 안에서 집계 결과 `SUM(amount)`를 바로 쓸 수 있다.

```sql
SELECT DATE_FORMAT(order_date, '%Y-%m') AS month,
       SUM(amount) AS total_amount,
       RANK() OVER (ORDER BY SUM(amount) DESC) AS sales_rank
FROM orders
GROUP BY DATE_FORMAT(order_date, '%Y-%m')
ORDER BY month;
```

| month | total_amount | sales_rank |
|---|---|---|
| 2026-01 | 80000.00 | 3 |
| 2026-02 | 120000.00 | 2 |
| 2026-03 | 80000.00 | 3 |
| 2026-04 | 60000.00 | 5 |
| 2026-05 | 150000.00 | 1 |

순위는 같고, 끝의 `ORDER BY month` 때문에 월 순서로 나왔다.

### 실습 3: 3개월 이동 평균

```sql
SELECT
    month,
    total_amount,
    AVG(total_amount) OVER (
        ORDER BY month
        ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
    ) AS moving_avg_3m
FROM (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS month,
        SUM(amount) AS total_amount
    FROM orders
    GROUP BY DATE_FORMAT(order_date, '%Y-%m')
) monthly
ORDER BY month;
```

| month | total_amount | moving_avg_3m |
|---|---|---|
| 2026-01 | 80000.00 | 80000.000000 |
| 2026-02 | 120000.00 | 100000.000000 |
| 2026-03 | 80000.00 | 93333.333333 |
| 2026-04 | 60000.00 | 86666.666667 |
| 2026-05 | 150000.00 | 96666.666667 |

3월의 이동 평균은 1~3월 매출(80,000, 120,000, 80,000)의 평균 93,333이다. 5월은 3~5월(80,000, 60,000, 150,000)의 평균 96,667이다. 1월과 2월은 앞 달이 모자라서 각각 1개월, 2개월 평균이다. 보고서에서는 이 두 달을 "3개월 평균"으로 읽지 않도록 비워 두거나 따로 표시한다.

::: warning ROWS는 "3개월"이 아니라 "3행"이다
주문이 하나도 없는 달은 monthly 결과에 행이 아예 없다. 예를 들어 4월 주문이 없었다면 5월의 `2 PRECEDING`은 2월과 3월을 가리킨다. 3개월 평균이 아니라 2~5월에 걸친 평균이 된다. 빠지는 달이 있을 수 있다면 모든 달이 든 달력 테이블(또는 재귀 CTE로 만든 월 목록)에 LEFT JOIN해서 빈 달을 0으로 채운 뒤 이동 평균을 낸다.
:::

### 실습 4: 전월 대비 증감률

```sql
SELECT
    month,
    total_amount,
    LAG(total_amount) OVER (ORDER BY month)  AS prev_month,
    ROUND(
        (total_amount - LAG(total_amount) OVER (ORDER BY month))
        / LAG(total_amount) OVER (ORDER BY month) * 100,
    2) AS growth_rate
FROM (
    SELECT
        DATE_FORMAT(order_date, '%Y-%m') AS month,
        SUM(amount) AS total_amount
    FROM orders
    GROUP BY DATE_FORMAT(order_date, '%Y-%m')
) monthly
ORDER BY month;
```

| month | total_amount | prev_month | growth_rate |
|---|---|---|---|
| 2026-01 | 80000.00 | `NULL` | `NULL` |
| 2026-02 | 120000.00 | 80000.00 | 50.00 |
| 2026-03 | 80000.00 | 120000.00 | -33.33 |
| 2026-04 | 60000.00 | 80000.00 | -25.00 |
| 2026-05 | 150000.00 | 60000.00 | 150.00 |

줄 단위로 읽어 보자.

- `LAG(total_amount) OVER (ORDER BY month)`: 바로 앞 달의 매출이다. 기본값을 주지 않았으므로 1월은 NULL이다.
- 증감률은 (이번 달 - 지난달) / 지난달 × 100이다. 2월은 (120,000 - 80,000) / 80,000 × 100 = 50.00%다.
- 1월은 지난달이 NULL이라 계산 결과도 NULL이다. NULL이 섞인 산술 연산의 결과는 NULL이다. "비교할 지난달이 없음"을 정확히 표현한다.
- `ROUND(..., 2)`는 소수점 아래 2자리로 반올림한다.

같은 `OVER (ORDER BY month)`를 세 번 썼다. MySQL 8.4와 PostgreSQL은 창에 이름을 붙여 한 번만 정의하는 WINDOW 절을 지원한다. 결과는 위와 같다.

```sql
SELECT month, total_amount,
       LAG(total_amount) OVER w AS prev_month,
       ROUND((total_amount - LAG(total_amount) OVER w) / LAG(total_amount) OVER w * 100, 2) AS growth_rate
FROM (
    SELECT DATE_FORMAT(order_date, '%Y-%m') AS month, SUM(amount) AS total_amount
    FROM orders
    GROUP BY DATE_FORMAT(order_date, '%Y-%m')
) monthly
WINDOW w AS (ORDER BY month)
ORDER BY month;
```

::: warning 지난달 매출이 0이면
지난달 매출이 0이면 0으로 나누게 된다. MySQL 8.4는 SELECT에서 0으로 나누면 NULL을 돌려주고 경고(1365 Division by 0)만 남긴다. PostgreSQL은 `ERROR: division by zero`를 내며 쿼리 전체가 실패한다. 어느 DBMS에서든 같게 동작하게 하려면 나누는 값을 `NULLIF(LAG(total_amount) OVER w, 0)`으로 감싼다. NULLIF(a, b)는 a와 b가 같으면 NULL을, 아니면 a를 돌려준다. 0 대신 NULL로 나누게 되어 결과가 NULL이 된다.
:::

세 실습을 마쳤다. GROUP BY로 "월별 한 행"을 만들고, 그 행들 사이의 관계(순위, 최근 평균, 앞 달과의 차이)를 윈도우 함수로 계산했다. 집계와 윈도우 함수를 함께 쓰는 전형적인 흐름이다.

::: tip 핵심 정리
- 윈도우 함수는 행을 합치지 않고 원래 행 수를 유지하면서 집계 결과를 각 행에 붙인다. GROUP BY는 행을 줄인다.
- OVER 안의 PARTITION BY는 함께 계산할 행을, ORDER BY는 순서를, 프레임(ROWS BETWEEN)은 계산 범위를 정한다.
- RANK는 동점 시 다음 순위를 건너뛰고, DENSE_RANK는 건너뛰지 않는다. ROW_NUMBER는 동점에도 다른 번호를 주므로 정렬 기준을 유일하게 만든다.
- 윈도우 함수는 WHERE, GROUP BY, HAVING 뒤에 계산된다. 그룹별 상위 N개는 서브쿼리나 CTE로 감싸 바깥에서 거른다.
- LAG/LEAD로 이전/다음 행을 참조하고, ROWS BETWEEN으로 이동 평균을 계산한다.
- ORDER BY만 쓰면 기본 프레임이 RANGE라 동점이 함께 더해진다. 누계는 ROWS를 명시하고 정렬 기준을 유일하게 만든다.
:::

## 다음 챕터

- 다음: [9장 데이터베이스 객체: 뷰, 저장 프로시저, 트리거, 시퀀스](/study/database/09-db-objects)
