---
title: "순위 매기기: 윈도우 함수"
description: "직원마다 월급 옆에 부서 평균과 순위를 붙이며 윈도우 함수를 배운다. OVER의 괄호로 창을 나누고, 월급이 같은 두 사람에게 세 순위 함수가 주는 번호를 견주고, 부서마다 상위 두 명을 뽑는다."
date: 2026-12-24
tags: [데이터베이스, SQL, 윈도우 함수]
prev: /study/database/22-cte-recursive
next: /study/database/24-window-frame
---

# 순위 매기기: 윈도우 함수

## 면접 질문

::: details Q1. (기본) 윈도우 함수란 무엇이고 GROUP BY와 무엇이 다른가?
행을 합치지 않은 채, 행마다 관련된 다른 행들을 둘러보고 계산한 값을 그 행에 붙이는 함수다. `GROUP BY`는 묶음마다 한 행만 남긴다. 직원 일곱 명을 부서로 묶으면 세 행이 되고 이름은 사라진다. `AVG(salary) OVER (PARTITION BY dept_id)`라고 쓰면 일곱 행이 그대로 남고 저마다 제 부서의 평균이 붙는다. 한 행의 값과 묶음의 값을 나란히 보거나 순위를 매길 때 쓴다.
:::

::: details Q2. (기본) ROW_NUMBER, RANK, DENSE_RANK는 어떻게 다른가?
정렬한 값이 같은 행을 만났을 때 다르다. 다섯 번째 자리에 같은 값이 둘 있다면 `ROW_NUMBER`는 5와 6을 하나씩 주고, 그다음 행은 7이다. `RANK`는 둘 다 5를 주고 6을 건너뛰어 그다음 행이 7이다. `DENSE_RANK`는 둘 다 5를 주고 건너뛰지 않아 그다음 행이 6이다. 묶음마다 꼭 몇 개를 뽑을 때는 `ROW_NUMBER`, 같은 값을 똑같이 대해야 하면 `RANK`, 몇 번째로 높은 값인지를 셀 때는 `DENSE_RANK`를 쓴다.
:::

::: details Q3. (기본) 부서마다 월급이 많은 직원 두 명을 뽑는 쿼리를 써 보라.
부서마다 번호를 매기고, 한 겹 감싼 다음 바깥에서 2번까지만 남긴다.

```sql
WITH ranked AS (
  SELECT name, dept_id, salary,
    ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC, id) AS rn
  FROM staff
  WHERE dept_id IS NOT NULL
)
SELECT dept_id, name, salary
FROM ranked
WHERE rn <= 2;
```

공동 2등을 모두 넣어야 한다면 `RANK()`를 쓰고 `ORDER BY`에서 `id`를 뺀다. 어느 쪽이 맞는지는 요구 사항이 정하므로 먼저 물어본다.
:::

::: details Q4. (심화) 윈도우 함수의 결과를 같은 쿼리의 WHERE에서 거를 수 없는 까닭은?
`WHERE`가 먼저 실행되기 때문이다. 창은 `WHERE`, `GROUP BY`, `HAVING`을 거치고 남은 행으로 만든다. `WHERE`가 행을 거르는 때에는 번호가 아직 없다. 그래서 번호를 붙이는 쿼리를 CTE나 `FROM`의 서브쿼리로 감싸고, 바깥의 `WHERE`에서 거른다. `ORDER BY`와 `LIMIT`은 창보다 나중이라 같은 쿼리에서 번호로 정렬할 수는 있다.
:::

::: details Q5. (심화) ROW_NUMBER로 묶음마다 한 행씩 뽑았더니 어제와 오늘 결과가 다르다. 왜 그런가?
정렬 기준이 같은 행이 있어서다. 값이 같은 행끼리는 누가 앞인지 정해져 있지 않아서, 데이터베이스가 그때 읽은 순서를 따른다. 데이터가 그대로여도 인덱스를 하나 만드는 것만으로 번호가 뒤바뀔 수 있다. 정렬 기준의 끝에 기본 키처럼 겹치지 않는 컬럼을 더하면 순서가 하나로 정해진다.
:::

::: info 학습 목표
- 행을 합칠 때와 남길 때를 가려 `GROUP BY`와 윈도우 함수 가운데 알맞은 쪽을 고를 수 있다.
- `OVER`의 괄호에 `PARTITION BY`와 `ORDER BY`를 적어 창을 나누고 줄 세울 수 있다.
- 값이 같은 행에 세 순위 함수가 주는 번호를 돌려 보기 전에 맞힐 수 있다.
- 묶음마다 상위 몇 개를 뽑는 쿼리를 쓰고, 한 겹 감싸야 하는 까닭을 설명할 수 있다.
:::

::: tip 시작하기 전에
묶어서 평균을 구하는 법은 [16장](/study/database/16-aggregation)에, `WITH`로 쿼리에 이름을 붙이는 법은 [22장](/study/database/22-cte-recursive)에 있다.
:::

새싹농장은 해가 바뀔 때 직원들의 월급을 다시 정한다. 소라는 그 회의에서 볼 표를 만들고 있다. 직원마다 이름과 월급을 적고, 그 옆에 같은 부서의 평균을 나란히 적으려고 한다. 부서가 없는 대표 유진은 빼기로 했다. 평균이라면 16장에서 배운 대로 부서끼리 묶으면 된다.

```sql
SELECT dept_id, ROUND(AVG(salary)) AS dept_avg
FROM staff
WHERE dept_id IS NOT NULL
GROUP BY dept_id
ORDER BY dept_id;
```

| dept_id | dept_avg |
|---:|---:|
| 1 | 390 |
| 2 | 340 |
| 3 | 330 |

평균은 나왔는데 사람이 사라졌다. 일곱 명이 부서마다 한 행으로 합쳐졌기 때문이다. `SELECT`에 `name`을 더해 보아도, 한 행에 여러 사람의 이름을 담을 수 없으니 16장에서 만난 오류만 돌아온다. 소라가 바란 것은 일곱 명이 그대로 남고 그 옆에 평균이 붙은 표다.

## 1. 행을 남긴 채 옆을 본다

지금까지 배운 것으로도 만들 수는 있다. 방금 구한 부서 평균에 22장처럼 이름을 붙이고 `staff`와 다시 JOIN하면 된다. 그런데 한 사람의 값 옆에 묶음의 값을 놓는 일은 워낙 잦아서, SQL에는 이 일을 하는 문법이 따로 있다. 집계 함수 뒤에 `OVER`를 붙인다.

```sql
SELECT name, dept_id, salary,
  ROUND(AVG(salary) OVER (PARTITION BY dept_id)) AS dept_avg
FROM staff
WHERE dept_id IS NOT NULL
ORDER BY dept_id, salary DESC, id;
```

| name | dept_id | salary | dept_avg |
|---|---:|---:|---:|
| 소라 | 1 | 430 | 390 |
| 하은 | 1 | 350 | 390 |
| 준호 | 2 | 380 | 340 |
| 도윤 | 2 | 320 | 340 |
| 민서 | 2 | 320 | 340 |
| 서연 | 3 | 360 | 330 |
| 지우 | 3 | 300 | 330 |

`GROUP BY`가 없는데도 부서마다 다른 평균이 나왔고, 사람은 한 명도 사라지지 않았다. 준호의 행을 어떻게 셈했는지 따라가 보자. 데이터베이스는 준호의 행에 선 채로 같은 부서의 행을 둘러본다. 준호, 도윤, 민서의 월급 380, 320, 320을 평균 내어 340을 얻고, 그 값을 준호의 행에 적는다. 도윤의 행에서도 같은 세 행을 둘러보고 같은 340을 적는다.

이렇게 한 행에서 둘러보는 행의 모음을 창(window)이라고 하고, 창을 둘러보며 계산하는 함수를 **윈도우 함수**(window function)라고 한다. 창밖을 내다본다고 해서 거리의 사람들이 한 덩어리가 되지는 않는다. 윈도우 함수도 행을 보기만 할 뿐 합치지 않는다.

![GROUP BY는 직원 일곱 행을 부서마다 한 행으로 합치고, OVER는 일곱 행에 부서 평균을 붙이는 모습](/images/study-database/23-group-vs-over-light.png)
![GROUP BY는 직원 일곱 행을 부서마다 한 행으로 합치고, OVER는 일곱 행에 부서 평균을 붙이는 모습](/images/study-database/23-group-vs-over-dark.png)

가운데의 일곱 행이 왼쪽에서는 세 행으로 줄었고, 오른쪽에서는 그대로 남은 채 칸이 하나 늘었다. 평균의 값은 양쪽이 같다. 그러니 묶음의 값만 필요하면 `GROUP BY`를 쓰고, 한 행 한 행도 함께 보아야 하면 윈도우 함수를 쓴다.

평균이 같은 행에 있으면 바로 견줄 수도 있다. `salary - ROUND(AVG(salary) OVER (PARTITION BY dept_id))`라고 적으면 준호는 40, 도윤과 민서는 -20이 나온다. 부서 평균보다 얼마나 높고 낮은지다.

## 2. 창 나누기

창을 어떻게 낼지는 `OVER` 뒤의 괄호에 적는다. 비워 두면 결과 전체가 창 하나가 된다. 부서가 있는 직원 모두의 평균과 부서 평균을 함께 붙여 보자.

```sql
SELECT name, salary,
  ROUND(AVG(salary) OVER ()) AS all_avg,
  ROUND(AVG(salary) OVER (PARTITION BY dept_id)) AS dept_avg
FROM staff
WHERE dept_id IS NOT NULL
ORDER BY salary DESC
LIMIT 3;
```

| name | salary | all_avg | dept_avg |
|---|---:|---:|---:|
| 소라 | 430 | 351 | 390 |
| 준호 | 380 | 351 | 340 |
| 서연 | 360 | 351 | 330 |

`all_avg`는 세 사람이 같고 `dept_avg`는 부서마다 다르다. 함수마다 괄호가 따로 있으니, 한 쿼리에서 서로 다른 창을 함께 쓸 수 있다. 결과에는 세 행만 나왔지만 351은 일곱 명의 평균이다. `LIMIT`은 창을 다 계산한 다음에 자르기 때문이다.

`PARTITION BY`는 창을 나누는 기준이다. `GROUP BY`처럼 값이 같은 행끼리 모으지만 합치지는 않는다. 이렇게 나뉜 하나하나를 파티션(partition)이라고 한다. 부서로 나누면 한 부서의 행이 파티션 하나가 되고, 그 부서 사람은 누구나 그 파티션을 창으로 삼는다. 큰 테이블을 쪼개어 저장하는 [56장](/study/database/56-partitioning)의 파티션과는 이름만 같다.

### 창 안에 줄 세우기

평균을 낼 때는 창 안의 순서가 상관없다. 그런데 부서에서 월급이 몇 번째로 많은지를 적으려면, 창 안의 행을 먼저 줄 세워야 한다. 그래서 괄호 안에 `ORDER BY`를 더한다.

```sql
SELECT name, dept_id, salary,
  RANK() OVER (PARTITION BY dept_id ORDER BY salary DESC) AS rnk
FROM staff
WHERE dept_id IS NOT NULL
ORDER BY dept_id, rnk, id;
```

| name | dept_id | salary | rnk |
|---|---:|---:|---:|
| 소라 | 1 | 430 | 1 |
| 하은 | 1 | 350 | 2 |
| 준호 | 2 | 380 | 1 |
| 도윤 | 2 | 320 | 2 |
| 민서 | 2 | 320 | 2 |
| 서연 | 3 | 360 | 1 |
| 지우 | 3 | 300 | 2 |

`RANK()`는 창 안에서 몇 번째인지를 알려 준다. 부서가 바뀌면 1부터 다시 센다. 월급이 같은 도윤과 민서는 둘 다 2인데, 이 이야기는 3절에서 이어 간다. 별칭을 `rank`라고 붙이고 싶지만 MySQL에서는 [예약어](https://dev.mysql.com/doc/refman/8.4/en/keywords.html)라 문법 오류가 난다. 그래서 `rnk`로 줄였다.

괄호에 무엇을 적었는지에 따라 창의 모양이 달라진다. 굵은 테두리 하나가 창 하나다.

![OVER의 괄호가 비면 창이 하나, PARTITION BY를 적으면 부서마다 하나, ORDER BY까지 적으면 번호가 붙는 모습](/images/study-database/23-windows-light.png)
![OVER의 괄호가 비면 창이 하나, PARTITION BY를 적으면 부서마다 하나, ORDER BY까지 적으면 번호가 붙는 모습](/images/study-database/23-windows-dark.png)

가운데와 오른쪽은 창의 모양이 같다. 오른쪽에는 창 안에 순서가 생겼고, 동그라미의 번호가 그 순서로 매긴 순위다.

`ORDER BY`가 두 번 나와 헷갈리기 쉬운데, 둘은 하는 일이 다르다. 괄호 안의 것은 번호를 매길 때 세우는 줄이고, 쿼리 끝의 것은 결과를 내보낼 때 세우는 줄이다. 끝을 `ORDER BY name`으로 바꾸면 번호는 그대로인 채 이름 순서로 나온다. 끝의 것을 아예 빼면 13장에서 본 대로 나오는 순서를 믿을 수 없다. 번호 순서로 나온 것처럼 보여도 [약속된 것이 아니다](https://dev.mysql.com/doc/refman/8.4/en/window-functions-usage.html).

하나 더 알아 둘 것이 있다. `SUM`이나 `AVG`의 괄호에 `ORDER BY`를 넣으면 창 전체가 아니라 처음부터 지금 행까지만 계산해서, 합계가 누계로 바뀐다. 이 이야기는 [24장](/study/database/24-window-frame)에서 이어 간다.

## 3. 순위를 매기는 세 함수

이번에는 부서를 나누지 않고 일곱 명을 한 줄로 세운다. 도윤과 민서는 월급이 320만 원으로 같다. 두 사람은 몇 번이고, 그다음인 지우는 몇 번일까. 답은 어느 함수를 쓰느냐에 따라 셋으로 갈린다.

```sql
SELECT name,
  ROW_NUMBER() OVER (ORDER BY salary DESC) AS row_num,
  RANK() OVER (ORDER BY salary DESC) AS rnk,
  DENSE_RANK() OVER (ORDER BY salary DESC) AS dense_rnk
FROM staff
WHERE dept_id IS NOT NULL
ORDER BY row_num;
```

| name | row_num | rnk | dense_rnk |
|---|---:|---:|---:|
| 소라 | 1 | 1 | 1 |
| 준호 | 2 | 2 | 2 |
| 서연 | 3 | 3 | 3 |
| 하은 | 4 | 4 | 4 |
| 도윤 | 5 | 5 | 5 |
| 민서 | 6 | 5 | 5 |
| 지우 | 7 | 7 | 6 |

하은까지는 세 번호가 같다. 월급이 같은 두 사람에게서 갈라진다. 행을 옆으로 눕혀 월급과 함께 놓으면 갈라지는 자리가 잘 보인다.

![월급이 같은 도윤과 민서에게 ROW_NUMBER는 5와 6, RANK와 DENSE_RANK는 5를 주고 지우의 번호가 7, 7, 6이 되는 표](/images/study-database/23-three-ranks-light.png)
![월급이 같은 도윤과 민서에게 ROW_NUMBER는 5와 6, RANK와 DENSE_RANK는 5를 주고 지우의 번호가 7, 7, 6이 되는 표](/images/study-database/23-three-ranks-dark.png)

`ROW_NUMBER`는 은행의 번호표와 같다. 둘이 함께 들어와도 번호표는 한 장씩 뽑으니 같은 번호가 없다. 도윤이 5번, 민서가 6번, 지우가 7번이다.

`RANK`는 달리기의 등수다. 나란히 들어온 두 사람은 공동 5등이다. 지우는 앞에 여섯 명이 있으니 7등이고, 6등은 없다.

`DENSE_RANK`는 빈 번호를 남기지 않는다. dense는 빽빽하다는 뜻이다. 사람이 아니라 월급의 값이 몇 번째로 높은지를 센다고 보면 된다. 320만 원이 다섯 번째로 높은 값이고, 지우의 300만 원은 여섯 번째로 높은 값이다.

순위를 매기는 SQL은 정보처리기사 실기의 [출제기준](https://www.q-net.or.kr/cst006.do?id=cst00601&code=1202&gSite=Q&gId=)에도 들어 있다. 시험 준비를 겸한다면 이 표를 가리고 세 줄의 번호를 손으로 적어 본다.

### 월급이 같으면 누가 먼저인가

`ROW_NUMBER`는 왜 도윤에게 앞번호를 주었을까. 까닭이 없다. 월급으로만 줄을 세우라고 했으니 320만 원인 두 사람의 앞뒤는 [정해져 있지 않고](https://dev.mysql.com/doc/refman/8.4/en/window-functions-usage.html), 데이터베이스는 그때 읽은 순서를 따랐을 뿐이다. 그래서 이 번호는 바뀔 수 있다. PostgreSQL에서는 대표 유진까지 여덟 명으로 돌리기만 해도 민서가 도윤보다 앞번호를 받았다. MySQL에서는 34장에서 배울 인덱스를 하나 만들자 두 사람의 번호가 뒤바뀌었다. 직원의 데이터는 하나도 고치지 않았는데 그렇다.

번호가 늘 같아야 한다면 순서를 끝까지 정해 준다. `ORDER BY salary DESC, id`처럼 겹치지 않는 컬럼을 끝에 더하면, 월급이 같을 때 `id`가 작은 도윤이 언제나 앞선다. `RANK`와 `DENSE_RANK`에는 더하지 않는다. 같은 값이 하나도 없게 되어 공동 순위가 사라진다.

정렬하는 컬럼에 NULL이 있을 때도 살펴야 한다. 월급이 아직 정해지지 않은 사람이 있다면, 내림차순에서 MySQL은 그 사람을 맨 뒤에 세우고 PostgreSQL은 맨 앞에 세운다. PostgreSQL에서는 월급을 모르는 사람이 1등이 되는 셈이다. 순위를 매기기 전에 `WHERE salary IS NOT NULL`로 빼 두면 어디서나 결과가 같다.

## 4. 묶음마다 상위 몇 개

회의에서 일곱 명을 다 다룰 시간은 없어서, 부서마다 월급이 많은 두 명씩만 먼저 보기로 했다. 번호는 매길 줄 아니 2번까지만 고르면 될 것 같다.

```sql
SELECT name, dept_id, salary,
  ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC, id) AS rn
FROM staff
WHERE rn <= 2;
```

```text
ERROR 1054 (42S22): Unknown column 'rn' in 'where clause'
```

11장에서 보았듯 `WHERE`는 `SELECT`보다 먼저 실행되어 별칭을 모른다. 그렇다면 별칭 대신 `ROW_NUMBER() OVER (…) <= 2`를 통째로 `WHERE`에 적으면 될까. 이번에는 다른 오류가 난다.

```text
ERROR 3593 (HY000): You cannot use the window function 'row_number' in this context.'
```

별칭만의 문제가 아니었던 것이다. 창에는 `WHERE`가 거르고 남은 행이 들어간다. 그런데 누구를 남길지를 창에서 매긴 번호로 정하라고 하면, 번호는 거르기를 기다리고 거르기는 번호를 기다리게 된다. 그래서 SQL은 차례를 못 박아 두었다. 창은 `WHERE`, `GROUP BY`, `HAVING`이 [모두 끝난 다음에 계산한다](https://dev.mysql.com/doc/refman/8.4/en/window-functions-usage.html). 11장의 차례로 치면 다섯째인 `SELECT`가 일할 때이고, `ORDER BY`와 `LIMIT`은 그 뒤에 온다.

### 한 겹 감싸기

번호가 붙은 다음에 거르려면 일을 두 번에 나누면 된다. 번호를 붙이는 쿼리에 22장의 `WITH`로 이름을 주고, 바깥에서 그 이름을 읽으며 거른다.

```sql
WITH ranked AS (
  SELECT name, dept_id, salary,
    ROW_NUMBER() OVER (PARTITION BY dept_id ORDER BY salary DESC, id) AS rn
  FROM staff
  WHERE dept_id IS NOT NULL
)
SELECT dept_id, name, salary
FROM ranked
WHERE rn <= 2
ORDER BY dept_id, rn;
```

| dept_id | name | salary |
|---:|---|---:|
| 1 | 소라 | 430 |
| 1 | 하은 | 350 |
| 2 | 준호 | 380 |
| 2 | 도윤 | 320 |
| 3 | 서연 | 360 |
| 3 | 지우 | 300 |

![안쪽 쿼리가 직원 일곱 행에 번호를 붙이고, 바깥 쿼리의 WHERE가 그 번호를 보고 여섯 행을 남기는 과정](/images/study-database/23-filter-after-light.png)
![안쪽 쿼리가 직원 일곱 행에 번호를 붙이고, 바깥 쿼리의 WHERE가 그 번호를 보고 여섯 행을 남기는 과정](/images/study-database/23-filter-after-dark.png)

`WHERE`가 두 번 나오지만 맡은 일이 다르다. 안쪽의 `WHERE`는 누구에게 번호를 매길지 정하고, 바깥의 `WHERE`는 매긴 번호를 보고 거른다. 바깥 쿼리에게 `rn`은 `ranked`에 처음부터 있던 컬럼이라 이제는 오류가 나지 않는다.

### 두 명이냐, 2등까지냐

재배 부서에서는 준호와 도윤이 뽑혔다. 그런데 민서도 도윤과 똑같이 320만 원을 받는다. `id`가 뒤라는 것만으로 빠진 셈이다. 월급을 정하는 자리에서 이러면 곤란하다. `ROW_NUMBER()`를 `RANK()`로 바꾸고 `ORDER BY`에서 `id`를 빼면, 공동 2등인 두 사람이 함께 남아 모두 일곱 행이 된다.

어느 쪽이 맞는지는 SQL이 정해 주지 않는다. 부서마다 상품권이 두 장뿐이라면 꼭 두 명이어야 하니 `ROW_NUMBER`를 쓴다. 월급이 같은 사람을 똑같이 대해야 하는 자리라면 `RANK`를 쓴다. 그래서 묶음마다 상위 몇 개를 뽑아 달라는 부탁을 받으면, 같은 값이 있을 때 어떻게 할지부터 물어본다.

묶음마다 하나만 남기는 일도 같은 모양이다. 바깥의 조건을 `rn = 1`로 적으면 종류마다 가장 비싼 상품이나 회원마다 가장 최근 주문이 나온다. 13장에서 `DISTINCT`로는 되지 않아 미뤄 둔 일이 이것으로 풀린다. 20장에서 종류마다 최고가를 구해 두고 찾던 방법과는 값이 같은 상품이 둘일 때 갈린다. 그쪽은 둘 다 내놓고, `rn = 1`은 하나만 남긴다.

분석용 데이터베이스 가운데는 `QUALIFY rn <= 2`라고 적어 감싸지 않고 거르게 해 주는 것도 있다. MySQL 8.4와 PostgreSQL 18에서는 이렇게 쓸 수 없으니 감싸야 한다. 테이블이 아주 크면 모든 행에 번호를 매기는 일부터 부담이 된다. 그때는 묶음마다 앞의 몇 행만 따로 뽑아 오는 `LATERAL`을 쓰기도 한다. [DB 성능 최적화 4장](/study/db-optimization/04-query-refactoring)이 둘을 재어 견주었고, 문법은 [Lateral Join 글](/posts/database/2025-04-20-leteraljoin)에 풀어 두었다.

## 5. 직접 써 보기

윈도우 함수는 행을 줄이지 않는다. 결과의 행이 줄었다면 쿼리의 어느 줄이 줄였는지 짚어 본다.

### 종류의 평균보다 비싼 상품 찾기

준호가 봄에 값을 다시 볼 상품을 고르고 있다. 같은 종류의 평균 값보다 비싼 상품의 이름, 종류, 값을 보여라.

::: details 답 보기
```sql
WITH priced AS (
  SELECT name, kind, price,
    AVG(price) OVER (PARTITION BY kind) AS kind_avg
  FROM product
)
SELECT name, kind, price
FROM priced
WHERE price > kind_avg
ORDER BY price;
```

| name | kind | price |
|---|---|---:|
| 딸기 모종 | 모종 | 2500 |
| 물뿌리개 | 도구 | 8500 |
| 요소 비료 20kg | 비료 | 12000 |

순위가 아니어도 윈도우 함수의 결과로 거르려면 감싸야 한다. 고추 모종은 1,500원으로 모종의 평균과 똑같아서 빠진다. 평균과 같은 것까지 넣고 싶으면 `>=`로 적는다.
:::

### 회원마다 가장 최근 주문 하나

배송 담당이 회원마다 마지막 주문이 어떤 상태인지 물었다. 회원의 이름, 주문 번호, 주문한 시각, 상태를 최근 것부터 보여라. 한 번도 주문하지 않은 회원은 나오지 않아도 된다.

::: details 답 보기
```sql
WITH ranked AS (
  SELECT m.name, o.id, o.ordered_at, o.status,
    ROW_NUMBER() OVER (PARTITION BY o.member_id ORDER BY o.ordered_at DESC, o.id DESC) AS rn
  FROM orders o
  JOIN member m ON o.member_id = m.id
)
SELECT name, id, ordered_at, status
FROM ranked
WHERE rn = 1
ORDER BY ordered_at DESC;
```

| name | id | ordered_at | status |
|---|---:|---|---|
| 민지네 농장 | 20418 | 2026-12-19 18:40:00 | paid |
| 햇살농협 | 20417 | 2026-12-08 11:27:00 | shipping |
| 바람골농장 | 20416 | 2026-11-27 15:33:00 | done |
| 초록영농조합 | 20415 | 2026-11-11 10:10:00 | done |
| 언덕농원 | 20413 | 2026-10-07 09:55:00 | done |

회원으로 묶어 `MAX(ordered_at)`을 구하면 시각은 나와도 그 주문의 상태를 함께 얻을 수 없다. 번호를 매기면 행이 통째로 남으니 어느 컬럼이든 꺼낼 수 있다. 같은 시각에 들어온 주문이 둘이어도 결과가 흔들리지 않게 `o.id`를 정렬 기준의 끝에 더했다.
:::

### 많이 산 회원부터 순위 붙이기

회원마다 산 금액을 더하고, 많이 산 회원부터 순위를 붙여라. 취소된 주문은 뺀다.

::: details 답 보기
```sql
SELECT m.name, SUM(i.qty * i.price) AS amount,
  RANK() OVER (ORDER BY SUM(i.qty * i.price) DESC) AS rnk
FROM orders o
JOIN member m ON o.member_id = m.id
JOIN order_item i ON i.order_id = o.id
WHERE o.status <> 'canceled'
GROUP BY m.id, m.name
ORDER BY rnk;
```

| name | amount | rnk |
|---|---:|---:|
| 초록영농조합 | 721000 | 1 |
| 햇살농협 | 617500 | 2 |
| 민지네 농장 | 433000 | 3 |
| 언덕농원 | 180000 | 4 |
| 바람골농장 | 45000 | 5 |

창은 `GROUP BY`가 끝난 다음에 계산하므로, 묶어서 더한 값을 괄호 안의 `ORDER BY`에 쓸 수 있다. 여기서는 순위를 붙이기만 하고 그것으로 거르지 않으니 감싸지 않아도 된다. 3등까지만 보려면 그때 한 겹 감싼다.
:::

::: tip 핵심 정리
- 윈도우 함수는 행을 합치지 않는다. 행마다 창 안의 행을 둘러보고, 계산한 값을 그 행에 붙인다.
- `OVER ()`는 결과 전체가 창 하나다. `PARTITION BY`는 창을 나누고, `ORDER BY`는 창 안에 줄을 세운다.
- 값이 같은 행에 `ROW_NUMBER`는 다른 번호를, `RANK`와 `DENSE_RANK`는 같은 번호를 준다. 그다음 번호를 `RANK`는 건너뛰고 `DENSE_RANK`는 건너뛰지 않는다.
- `ROW_NUMBER`로 뽑을 때는 정렬 기준의 끝에 겹치지 않는 컬럼을 더한다. 그러지 않으면 같은 쿼리의 결과가 달라질 수 있다.
- 창은 `WHERE`, `GROUP BY`, `HAVING` 다음에 계산한다. 번호로 거르려면 한 겹 감싸고 바깥의 `WHERE`를 쓴다.
:::

## 문제로 확인하기

::: quiz 확인
취소된 것까지 세면 민지네 농장은 4건, 초록영농조합과 햇살농협은 3건씩, 언덕농원은 2건, 바람골농장은 1건을 주문했다. 아래 쿼리의 결과에서 언덕농원의 `rnk`는 얼마인가?

```sql
SELECT m.name, COUNT(*) AS cnt,
  RANK() OVER (ORDER BY COUNT(*) DESC) AS rnk
FROM orders o
JOIN member m ON o.member_id = m.id
GROUP BY m.id, m.name;
```

답: 4 | 4등 | 4위 | 4번 | 넷

3건인 두 회원이 공동 2등이고, `RANK`는 그만큼 건너뛰어 3등을 비워 둔다. 언덕농원 앞에 세 회원이 있으니 4등이라고 세어도 된다.

`DENSE_RANK`였다면 3이다. 4건, 3건, 2건으로 값을 세면 2건은 세 번째로 많은 값이기 때문이다.
:::

::: quiz 확인
`orders`의 주문 13건 가운데 상태가 `done`인 것은 10건이다. 아래 쿼리는 세 행을 돌려준다. 그 세 행의 `cnt`에는 얼마가 적혀 있는가?

```sql
SELECT id, COUNT(*) OVER () AS cnt
FROM orders
WHERE status = 'done'
ORDER BY id DESC
LIMIT 3;
```

답: 10 | 10건 | 10개 | 열

창은 `WHERE`가 거른 다음에, `LIMIT`이 자르기 전에 계산한다. 그래서 `done`인 10건을 모두 센 값이 세 행에 똑같이 붙는다.

3이라고 답했다면 `LIMIT`이 먼저 자른다고 본 것이고, 13이라고 답했다면 `WHERE`보다 창이 먼저라고 본 것이다. 목록은 세 건만 보여 주면서 모두 몇 건인지 함께 적을 때 이 모양을 쓴다.
:::

::: quiz 확인
상품의 종류는 모종, 비료, 도구 셋이다. 종류마다 가장 비싼 상품을 하나씩 뽑으려고 아래 쿼리를 썼는데, 세 행이 아니라 요소 비료 한 행만 나왔다. 어떻게 고치는가?

```sql
WITH ranked AS (
  SELECT name, kind, price,
    ROW_NUMBER() OVER (ORDER BY price DESC, id) AS rn
  FROM product
)
SELECT kind, name, price
FROM ranked
WHERE rn = 1;
```

1. `ROW_NUMBER()`를 `RANK()`로 바꾼다
2. 쿼리 끝에 `GROUP BY kind`를 붙인다
3. `OVER`의 괄호에 `PARTITION BY kind`를 더한다
4. `WHERE rn = 1`을 안쪽 쿼리로 옮긴다

답: 3

괄호에 `PARTITION BY`가 없으니 상품 여덟 개가 모두 한 창에 들어가 1번이 하나뿐이다. 종류로 창을 나누면 창마다 1부터 다시 세어 1번이 셋 나온다.

`RANK()`로 바꾸어도 창이 하나인 것은 그대로다. 바깥에서 묶는 것은 이미 한 행만 남은 뒤라 늦었고, 묶지 않은 `name`을 뽑으려 해서 오류까지 난다. `WHERE rn = 1`을 안쪽으로 옮기면 번호를 매기기 전이라 `rn`을 모른다는 오류가 난다.
:::

## 다음 챕터

[누계와 전월 비교: 윈도우 프레임](/study/database/24-window-frame)에서는 창 안에서 앞뒤 행의 값을 가져오고 계산에 넣을 범위를 정해, 달마다의 매출 옆에 지난달과 견준 값과 누계를 붙인다.
