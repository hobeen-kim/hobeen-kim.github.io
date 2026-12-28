---
title: "누계와 전월 비교: 윈도우 프레임"
description: "월별 매출에 지난달과의 차이, 누계, 석 달 평균을 붙인다. 윈도우 함수가 어느 행까지 보는지 정하는 프레임을 익히고, 순서가 같은 행에서 누계가 튀는 까닭을 찾아 고친다."
date: 2026-12-24
tags: [데이터베이스, SQL, 윈도우 함수, 누계]
prev: /study/database/23-window-ranking
next: /study/database/25-views
---

# 누계와 전월 비교: 윈도우 프레임

## 면접 질문

::: details Q1. (기본) LAG와 LEAD는 무엇이고 어디에 쓰는가?
정해 준 순서에서 `LAG`는 앞 행의 값을, `LEAD`는 뒤 행의 값을 지금 행으로 가져오는 윈도우 함수다. 몇 칸 떨어진 행인지 적지 않으면 바로 옆 행이고, 그 자리에 행이 없으면 NULL이 나온다. 전월 대비 증감률이나 지난 주문에서 며칠 만에 다시 샀는지처럼 이웃한 행과 견주는 셈에 쓴다. 이 함수가 없다면 같은 테이블을 셀프 조인해 앞뒤 행을 짝지어야 한다.
:::

::: details Q2. (기본) 누계와 이동 평균은 무엇이 다르고 각각 어떻게 구하는가?
둘 다 집계 함수에 `OVER`를 붙여 구한다. 다른 것은 함께 셈하는 행의 범위, 곧 프레임이다. 누계는 맨 앞 행부터 지금 행까지라서 아래로 갈수록 범위가 넓어진다. 이동 평균은 폭이 정해져 있어 범위가 함께 내려간다. 석 달 평균이라면 `AVG`에 `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`를 적어, 앞의 두 행과 지금 행만 셈한다.
:::

::: details Q3. (기본) 전월 대비 증감률을 구하는 쿼리에서 챙겨야 할 것은?
첫 달은 견줄 달이 없으니 NULL로 남겨 둔다. 주문이 없던 달은 결과에 행이 아예 없어서 `LAG`가 두 달 전을 가져온다. 그래서 달을 모두 늘어놓고 빈 달을 0으로 채운 다음에 셈한다. 그러면 지난달이 0원인 달이 생기므로 나누는 값은 `NULLIF`로 감싼다. 읽을 때는 지난달이 작을수록 증감률이 크게 튄다는 것도 함께 본다.
:::

::: details Q4. (심화) `SUM(amount) OVER (ORDER BY ordered_at)`으로 누계를 냈더니 한 주문에 담긴 두 상품의 누계가 똑같다. 왜 그런가?
프레임을 적지 않으면 `RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`로 셈하는데, `RANGE`에서 지금 행까지라는 말은 정렬 값이 같은 행까지라는 뜻이기 때문이다. 두 상품은 주문한 시각이 같으니 서로의 누계에 함께 들어간다. 한 행씩 쌓으려면 프레임을 `ROWS`로 적고, `ORDER BY`의 끝에 상품 번호처럼 겹치지 않는 컬럼을 더한다. `ROWS`만 적으면 시각이 같은 두 행 가운데 무엇을 먼저 더할지가 정해지지 않는다.
:::

::: details Q5. (심화) `LAST_VALUE`로 마지막 달의 매출을 모든 행에 붙이려 했는데, 행마다 자기 매출이 나온다. 왜 그런가?
`LAST_VALUE`는 테이블의 마지막 값이 아니라 프레임의 마지막 값을 가져온다. 프레임을 적지 않으면 지금 행에서 끝나므로 마지막 값은 늘 자기 자신이다. `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`으로 끝까지 넓혀야 마지막 달이 보인다. `FIRST_VALUE`는 적지 않은 프레임도 맨 앞 행에서 시작하므로 이런 일이 없다.
:::

::: details Q6. (심화) 윈도우 함수 없이 누계를 구하려면 어떻게 하고, 무엇이 나쁜가?
테이블을 셀프 조인해, 행마다 자기보다 이르거나 같은 행을 모두 짝지은 다음 묶어서 더한다. 답은 같지만 행이 열 배가 되면 짝은 백 배 가까이 불어난다. 718행만 되어도 짝이 25만 개를 넘고, 재 보면 윈도우 함수보다 예순 배쯤 느리다. 윈도우 함수는 줄을 세워 놓고 한 번 훑으면서 앞의 합에 이번 값을 더해 간다.
:::

::: info 학습 목표
- `LAG`로 지난달의 값을 옆에 놓고 증감률을 구할 수 있다.
- 누계와 이동 평균을 프레임만 바꿔 구할 수 있다.
- 정렬 값이 같은 행에서 누계가 튀는 까닭을 설명하고, 한 행씩 쌓이게 고칠 수 있다.
- 최근 세 행과 최근 30일 가운데 무엇을 재려는지 보고 `ROWS`와 `RANGE`를 고를 수 있다.
:::

::: tip 시작하기 전에
`OVER`와 `PARTITION BY`는 [23장](/study/database/23-window-ranking)에, 쿼리에 이름을 붙이는 `WITH`는 [22장](/study/database/22-cte-recursive)에 있다.
:::

연말 보고를 앞두고 소라는 18장에서 만든 월별 매출을 다시 뽑아 대표에게 건넸다.

```sql
SELECT DATE_FORMAT(o.ordered_at, '%Y-%m') AS month,
  SUM(i.qty * i.price) AS sales
FROM orders o
JOIN order_item i ON i.order_id = o.id
WHERE o.status <> 'canceled'
GROUP BY month
ORDER BY month;
```

| month | sales |
|---|---:|
| 2026-07 | 311000 |
| 2026-08 | 90000 |
| 2026-09 | 640000 |
| 2026-10 | 243000 |
| 2026-11 | 225000 |
| 2026-12 | 487500 |

대표는 숫자 여섯 개를 훑어보더니 세 가지를 물었다. "달마다 지난달보다 얼마나 늘고 줄었어요? 매출은 지금까지 얼마나 쌓였고요? 그리고 12월은 좋은 달인가요, 아니면 늘 이 정도인가요?"

답에 쓸 숫자는 모두 이 안에 있다. 그런데 어느 물음도 한 행만 보아서는 답할 수 없다. 첫째 물음에는 바로 앞 행이, 둘째에는 앞의 모든 행이, 셋째에는 앞의 몇 행이 함께 있어야 한다. 23장의 윈도우 함수는 행을 줄이지 않은 채 창 안의 다른 행을 둘러보게 해 주었다. 이제 그 창에서 어디까지 볼지를 정할 차례다.

PostgreSQL에서 따라 한다면 `DATE_FORMAT(o.ordered_at, '%Y-%m')`을 `TO_CHAR(o.ordered_at, 'YYYY-MM')`으로 바꿔 적는다([14장](/study/database/14-functions-case)). 이 장의 쿼리는 이 한 곳만 바꾸면 똑같이 돌고, 다른 데가 더 있으면 그 자리에서 밝힌다.

## 1. 지난달을 옆에 놓기: LAG

8월의 매출이 얼마나 줄었는지 알려면 8월 행에서 7월 행의 값을 보아야 한다. 18장의 셀프 조인으로 한 달 앞선 행과 짝지어도 되지만, 윈도우 함수에는 이 일만 하는 것이 따로 있다. **LAG**는 정해 준 순서에서 바로 앞 행의 값을 가져온다.

![가운데 월별 매출이 한 칸 내려가 LAG 열이 되고 한 칸 올라가 LEAD 열이 되는 모습](/images/study-database/24-lag-shift-light.png)
![가운데 월별 매출이 한 칸 내려가 LAG 열이 되고 한 칸 올라가 LEAD 열이 되는 모습](/images/study-database/24-lag-shift-dark.png)

오른쪽 열은 매출을 한 칸씩 아래로 내려 적은 것과 같다. 8월 행에는 7월의 311,000원이 와 있고, 7월은 앞에 행이 없으니 NULL이다. 왼쪽 열은 거꾸로 바로 뒤 행의 값을 가져오는 **LEAD**다. 이쪽은 마지막 12월이 빈다.

지난달의 값이 옆에 오면 견주는 일은 셈 한 번이다. 이번 달 매출을 지난달 매출로 나눠 100을 곱하면 지난달을 100으로 보았을 때의 값이 나오고, 거기서 100을 빼면 늘거나 준 만큼이 남는다. 이것이 증감률이다.

```sql
WITH monthly AS (
  SELECT DATE_FORMAT(o.ordered_at, '%Y-%m') AS month,
    SUM(i.qty * i.price) AS sales
  FROM orders o
  JOIN order_item i ON i.order_id = o.id
  WHERE o.status <> 'canceled'
  GROUP BY month
)
SELECT month, sales,
  LAG(sales) OVER (ORDER BY month) AS prev_sales,
  ROUND(sales * 100.0 / LAG(sales) OVER (ORDER BY month) - 100, 1) AS rate
FROM monthly
ORDER BY month;
```

| month | sales | prev_sales | rate |
|---|---:|---:|---:|
| 2026-07 | 311000 | NULL | NULL |
| 2026-08 | 90000 | 311000 | -71.1 |
| 2026-09 | 640000 | 90000 | 611.1 |
| 2026-10 | 243000 | 640000 | -62.0 |
| 2026-11 | 225000 | 243000 | -7.4 |
| 2026-12 | 487500 | 225000 | 116.7 |

앞에서 뽑은 쿼리는 `WITH`로 `monthly`라는 이름을 붙여 위에 올렸고, 새로 적은 것은 아래 `SELECT`의 두 줄이다. `LAG(sales) OVER (ORDER BY month)`는 달의 순서로 줄을 세웠을 때 앞 행의 `sales`를 달라는 말이다. 다음 줄은 이번 달을 그 값으로 나눈다. 방금 지은 `prev_sales`를 쓰지 않고 `LAG`를 한 번 더 적은 것은, 별칭을 같은 `SELECT`의 다른 칸에서는 쓸 수 없기 때문이다.

`100`이 아니라 `100.0`을 곱한 데도 까닭이 있다. PostgreSQL은 정수끼리 나누면 소수점 아래를 버린다. `100`을 곱하면 9,000,000을 311,000으로 나눈 28.9가 28로 잘리고, 거기서 100을 빼니 8월이 -71.1이 아니라 -72.0이 된다.

이제 첫째 물음에 답할 수 있다. 가장 크게 뛴 달은 611.1퍼센트 늘어난 9월이다. 놀랄 만한 숫자지만 9월이 그만큼 대단했다기보다, 견준 8월이 90,000원뿐이었던 탓이 크다. 증감률은 지난달이 작을수록 크게 튄다. 그러니 12월의 116.7퍼센트만 보고 좋은 달이라고 말하기는 이르다. 이 물음은 3절에서 다시 잡는다.

### 앞 행이 없거나 비어 있을 때

첫 행의 NULL은 그대로 두는 편이 낫다. `LAG(sales, 1, 0)`이라고 적으면 앞 행이 없을 때 NULL 대신 0을 넣어 주지만, 그러면 6월에 한 푼도 못 판 것처럼 읽힌다. 모르는 것과 0원은 다르다. 가운데의 1은 몇 칸 앞을 볼지 정하는 자리다. 한 해가 더 쌓이면 `LAG(sales, 12)`로 작년 같은 달과 견줄 수 있다.

앞 행은 있는데 그 값이 비어 있어도 `LAG`는 NULL을 가져온다. 빈칸을 건너뛰고 마지막으로 적힌 값을 찾고 싶을 때가 있어서, PostgreSQL 19에는 함수 뒤에 붙이는 [`IGNORE NULLS`](https://www.postgresql.org/docs/19/functions-window.html)가 생겼다. MySQL에는 아직 없다.

## 2. 지금까지 쌓인 것: 누계

둘째 물음은 매출이 얼마나 쌓였느냐다. 더하는 일이니 `SUM`에 `OVER`를 붙이면 될 것 같다. 괄호를 비운 것과 달의 순서를 적은 것을 나란히 놓아 보았다. `monthly`는 1절에서 적은 그대로이고 뒤에서도 바뀌지 않으니, 아래의 `SELECT`만 보면 된다.

```sql
WITH monthly AS (
  SELECT DATE_FORMAT(o.ordered_at, '%Y-%m') AS month,
    SUM(i.qty * i.price) AS sales
  FROM orders o
  JOIN order_item i ON i.order_id = o.id
  WHERE o.status <> 'canceled'
  GROUP BY month
)
SELECT month, sales,
  SUM(sales) OVER () AS total,
  SUM(sales) OVER (ORDER BY month) AS running
FROM monthly
ORDER BY month;
```

| month | sales | total | running |
|---|---:|---:|---:|
| 2026-07 | 311000 | 1996500 | 311000 |
| 2026-08 | 90000 | 1996500 | 401000 |
| 2026-09 | 640000 | 1996500 | 1041000 |
| 2026-10 | 243000 | 1996500 | 1284000 |
| 2026-11 | 225000 | 1996500 | 1509000 |
| 2026-12 | 487500 | 1996500 | 1996500 |

괄호를 비우면 창이 결과 전체라서, `total`은 어느 행에서나 여섯 달을 모두 더한 값이다. `ORDER BY month`를 적은 `running`은 다르다. 7월 행에는 7월까지, 8월 행에는 8월까지 더한 값이 있다. 9월의 1,041,000원은 311,000원과 90,000원과 640,000원의 합이다. 순서를 정해 주자 전부 더하라는 말이 처음부터 이 행까지 더하라는 말로 바뀌었다. 이렇게 쌓아 가는 합을 **누계**(Running Total)라고 한다.

가게의 누계는 대개 해가 바뀌면 0에서 다시 시작한다. 그때는 23장의 `PARTITION BY`로 해마다 창을 나눈다. `SUM(sales) OVER (PARTITION BY LEFT(month, 4) ORDER BY month)`라고 적으면 2027년 1월의 행에는 1월의 매출만 적힌다. `SUM` 자리에 `MAX`를 쓰면 그때까지의 최고 기록이 된다.

윈도우 함수가 없던 때에는 누계도 셀프 조인으로 구했다. 달마다 자기보다 이르거나 같은 달을 모두 짝지은 다음, 묶어서 더하는 것이다. 여섯 달이면 짝이 스물하나로 끝나지만 행이 열 배가 되면 짝은 백 배 가까이 는다. `shop_big`에서 날마다의 매출 718행을 뽑아 재 보니 이 방법은 51밀리초, 윈도우 함수는 0.8밀리초가 걸렸다. 윈도우 함수는 줄을 세워 놓고 한 번 훑으면서, 앞의 합에 이번 값을 더해 가면 되기 때문이다.

## 3. 최근 석 달만 보기: 이동 평균

셋째 물음이 남았다. 12월은 좋은 달인가? 모종 가게의 한 달 매출은 주문 한두 건에 크게 출렁인다. 취소된 것을 빼면 8월에는 주문이 하나뿐이었고, 9월에는 셋이 몰렸다. 최근 석 달을 묶어 평균을 내면 이런 출렁임이 누그러져 흐름이 보인다.

그러려면 달마다 그달과 앞의 두 달, 모두 세 행만 셈에 넣어야 한다. 2절의 누계는 처음부터 지금 행까지를 보았는데, 이 범위는 `ORDER BY` 뒤에 직접 적어서 바꿀 수 있다.

```sql
WITH monthly AS (
  SELECT DATE_FORMAT(o.ordered_at, '%Y-%m') AS month,
    SUM(i.qty * i.price) AS sales
  FROM orders o
  JOIN order_item i ON i.order_id = o.id
  WHERE o.status <> 'canceled'
  GROUP BY month
)
SELECT month, sales,
  ROUND(AVG(sales) OVER (
    ORDER BY month
    ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
  )) AS avg3
FROM monthly
ORDER BY month;
```

| month | sales | avg3 |
|---|---:|---:|
| 2026-07 | 311000 | 311000 |
| 2026-08 | 90000 | 200500 |
| 2026-09 | 640000 | 347000 |
| 2026-10 | 243000 | 324333 |
| 2026-11 | 225000 | 369333 |
| 2026-12 | 487500 | 318500 |

`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`는 두 행 앞부터 지금 행까지라는 뜻이다. 10월의 324,333원은 8월, 9월, 10월의 평균이다. 11월로 내려가면 8월이 빠지고 11월이 들어온다. 이렇게 셈하는 행이 함께 옮겨 가는 평균을 **이동 평균**(Moving Average)이라고 한다. 그리고 지금 행에서 셈에 넣는 행의 범위가 **프레임**(Frame)이다.

![10월과 11월 행에서 본 프레임이 이동 평균에서는 세 칸 그대로 내려가고 누계에서는 아래로 늘어나는 모습](/images/study-database/24-frame-slide-light.png)
![10월과 11월 행에서 본 프레임이 이동 평균에서는 세 칸 그대로 내려가고 누계에서는 아래로 늘어나는 모습](/images/study-database/24-frame-slide-dark.png)

이동 평균의 프레임은 세 칸짜리 틀이 한 칸씩 내려가는 모양이다. 누계의 프레임은 위쪽 끝이 7월에 묶인 채 아래로만 늘어난다. 두 셈을 가르는 것은 `AVG`냐 `SUM`이냐가 아니라 이 모양이다. 프레임의 양쪽 끝에는 다음 말을 적을 수 있다.

- `UNBOUNDED PRECEDING`: 맨 앞 행
- `2 PRECEDING`: 두 행 앞
- `CURRENT ROW`: 지금 행
- `1 FOLLOWING`: 한 행 뒤
- `UNBOUNDED FOLLOWING`: 맨 뒤 행

프레임은 `SUM`이나 `AVG`처럼 여러 행을 모아 셈하는 함수와, 4절에서 볼 `FIRST_VALUE`와 `LAST_VALUE`에 쓰인다. `LAG`와 순위 함수는 볼 행이 이미 정해져 있어서, 프레임을 적어 주어도 [따르지 않는다](https://dev.mysql.com/doc/refman/8.4/en/window-functions-frames.html).

### 세 행이 곧 석 달은 아니다

결과를 다시 보면 7월과 8월의 `avg3`는 석 달의 평균이 아니다. 앞에 행이 모자라면 있는 행만으로 셈하므로, 7월은 자기 매출 그대로이고 8월은 두 달의 평균이다.

중간에 빠진 달이 있으면 더 조심해야 한다. 8월에 주문이 하나도 없었다면 `monthly`에는 8월 행이 아예 없다. 그러면 10월에서 본 세 행은 7월, 9월, 10월이라, 석 달 평균이라고 적어 놓고 넉 달에 걸친 평균을 내게 된다. `LAG`도 마찬가지다. 둘 다 달을 모르고 행만 센다. 그래서 쉬는 달이 있는 가게라면 22장처럼 달력을 먼저 만들고 매출을 `LEFT JOIN`으로 붙여, 빈 달을 0원으로 채운 다음에 셈한다.

채우고 나면 이번에는 지난달이 0원인 달이 생긴다. MySQL은 0으로 나눈 답을 NULL로 주지만 PostgreSQL은 `division by zero` 오류를 내고 멈춘다. 나누는 값을 12장의 `NULLIF`로 감싸 `NULLIF(LAG(sales) OVER (ORDER BY month), 0)`이라고 적으면, 어느 쪽에서든 그 달의 증감률만 NULL이 된다.

## 4. 순서가 같은 행이 있으면 누계가 튄다

보고서를 만드는 사이에 민지네 농장에서 전화가 왔다. 올해 산 것을 하나씩 모두 적고, 옆에는 그때까지의 합계도 적어 달라고 한다. 소라는 2절의 누계를 그대로 가져다 썼다. 이번에는 달이 아니라 산 상품 하나가 한 행이다.

```sql
SELECT DATE(o.ordered_at) AS day, p.name, i.qty * i.price AS amount,
  SUM(i.qty * i.price) OVER (ORDER BY o.ordered_at) AS running
FROM orders o
JOIN order_item i ON i.order_id = o.id
JOIN product p ON i.product_id = p.id
WHERE o.member_id = 1042
ORDER BY o.ordered_at, i.product_id;
```

| day | name | amount | running |
|---|---|---:|---:|
| 2026-07-06 | 상추 모종 | 40000 | 46000 |
| 2026-07-06 | 모종삽 | 6000 | 46000 |
| 2026-09-02 | 상추 모종 | 96000 | 160000 |
| 2026-09-02 | 퇴비 20kg | 18000 | 160000 |
| 2026-10-23 | 딸기 모종 | 150000 | 313000 |
| 2026-10-23 | 모종삽 | 3000 | 313000 |
| 2026-12-19 | 토마토 모종 | 120000 | 433000 |

첫 행부터 이상하다. 상추 모종 40,000원어치를 샀을 뿐인데 누계가 벌써 46,000원이다. 바로 다음 행의 모종삽 6,000원까지 미리 더한 것이다. 9월 2일의 두 행도 똑같이 160,000원이다. 달마다 쌓을 때는 멀쩡하던 누계가 왜 여기서는 튈까?

두 상품은 한 주문에 담겨 있어서 `ordered_at`이 같다. 줄을 세우는 값이 같으니 둘 가운데 누가 먼저인지 정할 수 없다. 이럴 때 SQL은 지금 행에서 딱 멈추지 않고, 정렬 값이 같은 행까지 함께 더한다. 그래야 누가 앞에 서든 답이 같다. 이렇게 정렬 값이 같은 행끼리를 **동점**(peer)이라고 부른다. 견주는 값에는 시각까지 들어 있으니, 같은 날 따로 들어온 주문끼리는 동점이 아니다.

그러고 보면 우리는 이 누계에 프레임을 적은 적이 없다. 적지 않았다고 프레임이 없는 것은 아니다. `ORDER BY`만 적으면 다음 프레임이 [기본값으로](https://dev.mysql.com/doc/refman/8.4/en/window-functions-frames.html) 들어간다.

```text
RANGE BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
```

3절의 `ROWS`는 행의 자리로 범위를 재고, `RANGE`는 정렬 값으로 잰다. 9월 2일의 상추 모종, 곧 셋째 행의 누계에 무엇이 들어가는지 둘로 셈해 보면 차이가 드러난다.

![셋째 행의 누계에 RANGE는 시각이 같은 넷째 행까지 더하고 ROWS는 셋째 행까지만 더하는 모습](/images/study-database/24-tie-total-light.png)
![셋째 행의 누계에 RANGE는 시각이 같은 넷째 행까지 더하고 ROWS는 셋째 행까지만 더하는 모습](/images/study-database/24-tie-total-dark.png)

`RANGE`는 셋째 행과 시각이 같은 퇴비 18,000원까지 더해 160,000원을 만든다. `ROWS`는 셋째 행에서 멈춰 142,000원이다. 월별 매출이 멀쩡했던 것은 달마다 행이 하나뿐이라 동점이 없었기 때문이다.

### 한 행씩 쌓이게 고치기

고칠 곳은 둘이다. 프레임을 `ROWS`로 적고, 한 주문 안에서도 순서가 정해지도록 `ORDER BY`에 상품 번호를 더한다.

```sql
SELECT DATE(o.ordered_at) AS day, p.name, i.qty * i.price AS amount,
  SUM(i.qty * i.price) OVER (
    ORDER BY o.ordered_at, i.product_id
    ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
  ) AS running
FROM orders o
JOIN order_item i ON i.order_id = o.id
JOIN product p ON i.product_id = p.id
WHERE o.member_id = 1042
ORDER BY o.ordered_at, i.product_id;
```

| day | name | amount | running |
|---|---|---:|---:|
| 2026-07-06 | 상추 모종 | 40000 | 40000 |
| 2026-07-06 | 모종삽 | 6000 | 46000 |
| 2026-09-02 | 상추 모종 | 96000 | 142000 |
| 2026-09-02 | 퇴비 20kg | 18000 | 160000 |
| 2026-10-23 | 딸기 모종 | 150000 | 310000 |
| 2026-10-23 | 모종삽 | 3000 | 313000 |
| 2026-12-19 | 토마토 모종 | 120000 | 433000 |

`ROWS`만 적고 상품 번호를 빠뜨려도 한 행씩 쌓이기는 한다. 하지만 상추 모종과 모종삽 가운데 무엇을 먼저 더할지가 정해지지 않아서, 같은 쿼리가 다른 날에는 다른 누계를 보일 수 있다. 23장에서 도윤과 민서의 번호가 뒤바뀐 것과 같은 까닭이고, 고치는 법도 같다. 기준의 끝에 겹치지 않는 컬럼을 더해 줄을 하나로 정한다. 거꾸로 상품 번호만 더하고 `ROWS`를 빠뜨려도 지금은 같은 답이 나온다. 동점이 사라졌기 때문이다. 그래도 `ROWS`를 적어 두면 한 행씩 쌓는다는 뜻이 쿼리에 드러난다.

같은 기본값에 걸리는 함수가 하나 더 있다. **LAST_VALUE**는 프레임의 마지막 값을 가져오는데, 적지 않은 프레임은 지금 행에서 끝난다. 그래서 `LAST_VALUE(sales) OVER (ORDER BY month)`는 12월의 매출이 아니라 행마다 자기 매출을 돌려준다. 끝까지 보게 하려면 `ROWS BETWEEN UNBOUNDED PRECEDING AND UNBOUNDED FOLLOWING`을 적는다. 맨 앞의 값을 가져오는 `FIRST_VALUE`는 탈이 없다. 적지 않은 프레임도 첫 행에서 시작하기 때문이다.

### 세 행이 아니라 30일을 보고 싶을 때

`RANGE`가 말썽만 부리는 것은 아니다. 배송 담당은 손이 모자랄 때를 미리 알고 싶어, 주문이 들어온 때마다 그 앞의 30일 동안 주문이 몇 건이었는지 물었다. 30일 안에 드는 행은 둘일 때도 있고 셋일 때도 있으니 `ROWS`로는 적을 수 없다. 값으로 재는 `RANGE`에는 기간을 그대로 적을 수 있다.

```sql
SELECT id, DATE(ordered_at) AS day,
  COUNT(*) OVER (
    ORDER BY ordered_at
    RANGE BETWEEN INTERVAL 30 DAY PRECEDING AND CURRENT ROW
  ) AS in_30_days
FROM orders
WHERE status <> 'canceled'
ORDER BY ordered_at
LIMIT 4;
```

| id | day | in_30_days |
|---:|---|---:|
| 20406 | 2026-07-06 | 1 |
| 20407 | 2026-07-21 | 2 |
| 20408 | 2026-08-04 | 3 |
| 20410 | 2026-09-02 | 2 |

9월 2일의 2는 그날의 주문과 8월 4일의 주문을 센 것이다. 7월의 두 건은 30일보다 오래되어 프레임 밖으로 나갔다. PostgreSQL에서는 기간을 `INTERVAL '30 days'`라고 적는다.

## 5. 매출 보고서 한 장

이제 세 물음의 답을 쿼리 하나에 모은다. 그대로 모으면 `ORDER BY month`를 네 번이나 적어야 하는데, 창에도 이름을 붙일 수 있다. 맨 아래의 `WINDOW w AS (ORDER BY month)`가 이름을 짓는 자리이고, 위에서는 `OVER w`라고만 쓴다. 프레임까지 정할 때는 괄호를 열고 이름 뒤에 이어 적는다.

```sql
WITH monthly AS (
  SELECT DATE_FORMAT(o.ordered_at, '%Y-%m') AS month,
    SUM(i.qty * i.price) AS sales
  FROM orders o
  JOIN order_item i ON i.order_id = o.id
  WHERE o.status <> 'canceled'
  GROUP BY month
)
SELECT month, sales,
  SUM(sales) OVER w AS running,
  ROUND(sales * 100.0 / LAG(sales) OVER w - 100, 1) AS rate,
  CASE
    WHEN ROW_NUMBER() OVER w >= 3
    THEN ROUND(AVG(sales) OVER (w ROWS BETWEEN 2 PRECEDING AND CURRENT ROW))
  END AS avg3
FROM monthly
WINDOW w AS (ORDER BY month)
ORDER BY month;
```

다섯 열이 나왔고, 앞에서 여러 번 본 `sales`는 빼고 실었다.

| month | running | rate | avg3 |
|---|---:|---:|---:|
| 2026-07 | 311000 | NULL | NULL |
| 2026-08 | 401000 | -71.1 | NULL |
| 2026-09 | 1041000 | 611.1 | 347000 |
| 2026-10 | 1284000 | -62.0 | 324333 |
| 2026-11 | 1509000 | -7.4 | 369333 |
| 2026-12 | 1996500 | 116.7 | 318500 |

석 달이 차지 않은 7월과 8월의 `avg3`는 비워 두었다. `ROW_NUMBER`로 몇째 행인지 보고, 셋째 행부터만 평균을 적은 것이다. 소라는 매출과 석 달 평균을 그래프로도 그려 붙였다.

![여섯 달의 매출 막대 위로 9월부터의 석 달 평균이 완만한 선으로 지나가는 그래프](/images/study-database/24-report-chart-light.png)
![여섯 달의 매출 막대 위로 9월부터의 석 달 평균이 완만한 선으로 지나가는 그래프](/images/study-database/24-report-chart-dark.png)

막대는 9만 원에서 64만 원까지 출렁이는데 선은 31만 원에서 37만 원 사이를 완만하게 지나간다. 12월의 막대는 그 선보다 훨씬 높다. 좋은 달이냐는 물음에는 그렇다고 답할 수 있다. 12월은 아직 한 주가 남은 달이기도 하다.

그런데 석 달 평균만 보면 12월은 11월보다 내려갔다. 12월이 나빠서가 아니라 640,000원이던 9월이 평균에서 빠졌기 때문이다. 증감률은 방금 무엇이 달라졌는지를, 이동 평균은 흐름이 어느 쪽인지를, 누계는 어디까지 왔는지를 말해 준다. 저마다 다른 물음에 답하는 값이라 보고서에는 셋을 함께 싣는다.

## 6. 직접 써 보기

이번에는 달이 아니라 주문을 한 건씩 세워 놓고 앞뒤를 본다.

### 며칠 만에 다시 주문했나

손님이 언제쯤 다시 올지 알면 모종을 미리 키워 둘 수 있다. 회원마다 지난 주문에서 며칠 만에 다시 주문했는지 보여라. 취소된 주문은 빼고, 회원 번호와 주문한 날과 날수를 적는다. 돌리기 전에 NULL이 몇 개 나올지 짐작해 본다.

::: details 답 보기
```sql
SELECT member_id, DATE(ordered_at) AS day,
  DATEDIFF(ordered_at, LAG(ordered_at) OVER (
    PARTITION BY member_id
    ORDER BY ordered_at
  )) AS days
FROM orders
WHERE status <> 'canceled'
ORDER BY member_id, ordered_at;
```

열두 행이 나왔고, 가운데 일곱 행은 줄였다.

| member_id | day | days |
|---:|---|---:|
| 1041 | 2026-08-04 | NULL |
| 1041 | 2026-10-07 | 64 |
| 1042 | 2026-07-06 | NULL |
| 1042 | 2026-09-02 | 58 |
| … | … | … |
| 1046 | 2026-11-27 | NULL |

주문한 회원이 다섯이니 저마다의 첫 주문에 NULL이 하나씩, 모두 다섯 개다. 줄인 행까지 보면 민지네 농장은 58일, 51일, 57일 만에 왔다. 다음 주문은 2월 중순쯤으로 짐작할 수 있다.

`PARTITION BY`를 빠뜨리면 바로 앞에 들어온 다른 회원의 주문과 견준다. 오류 없이 그럴듯한 날수가 나와서 알아채기 어려운데, NULL이 하나뿐인 것을 보면 알 수 있다.

PostgreSQL에는 `DATEDIFF`가 없다. 날짜끼리 바로 빼서 `DATE(ordered_at) - LAG(DATE(ordered_at)) OVER (…)`로 적는다.
:::

### 매출 100만 원을 넘긴 주문

쌓인 매출이 1,000,000원을 넘긴 순간의 손님에게 감사 선물을 보내기로 했다. 취소된 주문을 빼고 주문 번호의 순서로 더해 갈 때, 합이 처음으로 1,000,000원을 넘은 주문의 번호와 그때의 누계를 보여라.

::: details 답 보기
```sql
WITH per_order AS (
  SELECT o.id, SUM(i.qty * i.price) AS amount
  FROM orders o
  JOIN order_item i ON i.order_id = o.id
  WHERE o.status <> 'canceled'
  GROUP BY o.id
),
added AS (
  SELECT id, SUM(amount) OVER (ORDER BY id) AS running
  FROM per_order
)
SELECT id, running
FROM added
WHERE running > 1000000
ORDER BY id
LIMIT 1;
```

| id | running |
|---:|---:|
| 20412 | 1041000 |

햇살농협의 9월 28일 주문이다. 누계를 낸 쿼리에서 바로 `WHERE running > 1000000`을 걸면 오류가 난다. 윈도우 함수는 `WHERE`보다 뒤에 셈하므로, 23장처럼 한 겹 감싼 다음 바깥에서 거른다. 주문 번호는 겹치지 않으니 여기서는 프레임을 적지 않아도 누계가 튀지 않는다.
:::

::: tip 핵심 정리
- `LAG`는 정해 준 순서에서 앞 행의 값을, `LEAD`는 뒤 행의 값을 가져온다. 그 자리에 행이 없으면 NULL이다.
- 집계 함수에 `OVER (ORDER BY …)`를 붙이면 처음부터 지금 행까지의 누계가 된다.
- 프레임은 지금 행에서 셈에 넣는 행의 범위다. `ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`라고 적으면 최근 세 행의 이동 평균을 낼 수 있다.
- 프레임을 적지 않으면 정렬 값이 같은 행을 함께 더한다. 한 행씩 쌓으려면 `ROWS`로 적고, `ORDER BY`의 끝에 겹치지 않는 컬럼을 둔다.
- `LAG`와 `ROWS`는 행을 셀 뿐 달을 모른다. 빠진 달은 먼저 0으로 채운다. 기간으로 재려면 `RANGE`에 `INTERVAL`을 적는다.
:::

## 문제로 확인하기

::: quiz 확인
토마토 모종은 지금까지 네 주문에 담겼고, 수량은 주문 번호의 순서대로 200, 150, 100, 100판이다. 다음 쿼리에서 셋째 행인 20415번 주문의 `avg2`는 얼마인가?

```sql
SELECT order_id, qty,
  AVG(qty) OVER (
    ORDER BY order_id
    ROWS BETWEEN 1 PRECEDING AND CURRENT ROW
  ) AS avg2
FROM order_item
WHERE product_id = 1
ORDER BY order_id;
```

답: 125 | 125.0 | 125.0000 | 125판

프레임은 바로 앞 행과 지금 행, 두 행이다. 셋째 행에서는 150과 100을 더해 2로 나누므로 125가 된다.

150이라고 답했다면 첫 행부터 셋을 모두 더해 나눈 것이다. 프레임이 `UNBOUNDED PRECEDING`에서 시작할 때의 답이다.
:::

::: quiz 확인
재배 부서에는 도윤, 민서, 준호가 있고 월급은 차례로 320, 320, 380만 원이다. 다음 쿼리에서 도윤의 `running`은 얼마인가?

```sql
SELECT name, salary,
  SUM(salary) OVER (ORDER BY salary) AS running
FROM staff
WHERE dept_id = 2;
```

답: 640 | 640만 | 640만 원

프레임을 적지 않았으니 지금 행과 월급이 같은 행까지 함께 더한다. 도윤과 민서는 동점이라 둘 다 320에 320을 더한 640이고, 준호는 1020이다.

도윤에서 320이 나오게 하려면 `ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW`를 적고, `ORDER BY salary, id`처럼 둘의 순서까지 정해 주어야 한다. `ROWS`만 적으면 민서가 앞에 서서 320을 받을 수도 있다.
:::

::: quiz 확인
10월과 11월의 주문이 모두 취소되어 `monthly`에 네 행만 남았다고 하자. 7월 311,000원, 8월 90,000원, 9월 640,000원, 12월 487,500원이다. 12월 행에서 `LAG(sales) OVER (ORDER BY month)`는 무엇을 돌려주는가?

1. NULL
2. 0
3. 640000
4. 487500

답: 3

`LAG`는 한 달 전이 아니라 한 행 앞을 본다. 10월과 11월의 행이 없으니 12월의 바로 앞 행은 9월이다. 이 값으로 증감률을 구하면 석 달 사이의 변화를 한 달의 변화로 보고하게 된다.

NULL은 앞에 행이 하나도 없는 7월에서 나온다. 0을 받고 싶으면 달을 모두 늘어놓고 빈 달을 0으로 채운 다음에 `LAG`를 쓴다.
:::

## 다음 챕터

이 장에서만 월별 매출을 구하는 쿼리를 다섯 번 적었다. [뷰와 구체화된 뷰](/study/database/25-views)에서는 이 쿼리에 이름을 붙여 데이터베이스에 맡겨 두고, 테이블처럼 꺼내 쓴다.
