---
title: "큐브와 컬럼 저장소"
description: "매출을 접고 펴고 잘라 보며 4분기에 줄어든 까닭을 찾고, ROLLUP으로 소계를 한 번에 구한다. 같은 매출을 컬럼끼리 모아 저장하면 보고서가 얼마나 빨라지고 무엇이 느려지는지 재 본다."
date: 2026-12-24
tags: [데이터베이스, OLAP, 컬럼 저장소]
prev: /study/database/66-data-warehouse
next: /study/database/68-capstone
---

# 큐브와 컬럼 저장소

## 면접 질문

::: details Q1. (기본) 롤업, 드릴다운, 슬라이스, 다이스, 피벗은 각각 무엇인가?
여러 기준으로 나눈 값을 큐브로 보고, 그 큐브를 다루는 동작에 붙인 이름이다. 롤업은 달을 분기로 접듯 더 큰 단위로 모으는 것이고, 드릴다운은 거꾸로 잘게 펴 내려가는 것이다. 슬라이스는 기준 하나를 한 값에 묶어 한 장을 떼어 보고, 다이스는 여러 기준에 조건을 걸어 작은 큐브를 떼어 낸다. 피벗은 행과 컬럼을 바꿔 놓는다. SQL로는 앞의 둘이 `GROUP BY`, 가운데 둘이 `WHERE`, 피벗이 `SUM(CASE …)`다.
:::

::: details Q2. (기본) ROLLUP의 결과에서 소계 행은 어떻게 알아보는가?
접혀서 없어진 기준의 칸이 NULL로 나온다. `ROLLUP (분기, 종류)`라면 종류가 NULL인 행이 분기의 소계이고, 둘 다 NULL인 행이 총계다. 그런데 원래 값이 NULL인 행도 똑같이 보인다. 그래서 `GROUPING(종류)`를 함께 뽑는다. 접혀서 생긴 NULL이면 1, 원래 값이면 0을 돌려준다.
:::

::: details Q3. (기본) 컬럼 저장소는 왜 분석 쿼리에 빠른가?
읽는 양이 줄기 때문이다. 분석 쿼리는 행은 아주 많이 읽지만 컬럼은 몇 개만 쓴다. 행 저장소는 한 행의 컬럼을 모두 붙여 두어 쓰지 않는 컬럼까지 함께 읽고, 컬럼 저장소는 필요한 컬럼만 읽는다. 같은 컬럼의 값은 서로 닮아 압축도 잘 된다. 컬럼 열둘 가운데 둘만 쓰는 쿼리에서 재 보니 읽는 양도 시간도 50분의 1쯤이었다.
:::

::: details Q4. (심화) 컬럼 저장소가 그렇게 빠르면 주문 데이터베이스도 바꾸면 되지 않는가?
안 된다. 주문을 받는 일은 한 행을 통째로 읽고 쓰는 일이라 거꾸로 느려진다. 한 행의 값이 컬럼마다 흩어져 있어 여러 곳에서 꺼내 이어야 하고, 촘촘히 압축한 조각은 한 값만 고치기 어렵다. 그래서 주문은 행 저장소가 받고, 밤마다 모아서 컬럼 저장소로 옮겨 보고서를 뽑는다. 하나를 고르는 것이 아니라 일을 나눠 맡긴다.
:::

::: details Q5. (심화) ROLLUP, CUBE, GROUPING SETS는 어떻게 다른가?
어떤 묶음을 내주느냐가 다르다. `ROLLUP (a, b)`는 뒤에서부터 하나씩 떼어 (a, b), (a), ()의 세 묶음을 낸다. `CUBE (a, b)`는 모든 조합이라 (b)까지 넷이고, 기준이 셋이면 여덟이다. `GROUPING SETS`는 원하는 묶음을 직접 적는다. 분기 아래 종류처럼 위아래가 있으면 `ROLLUP`이, 지역별 합과 종류별 합을 나란히 보고 싶으면 `GROUPING SETS`가 맞는다. MySQL 8.4에는 `ROLLUP`만 있다.
:::

::: info 학습 목표
- 롤업, 드릴다운, 슬라이스, 다이스, 피벗을 `GROUP BY`와 `WHERE`와 `CASE`로 바꿔 쓸 수 있다.
- `ROLLUP`이 돌려줄 행의 수를 미리 셈하고, `GROUPING()`으로 소계와 진짜 NULL을 가려낼 수 있다.
- 컬럼끼리 모아 저장하면 읽는 양이 얼마나 줄어드는지 셈할 수 있다.
- 행 저장소와 컬럼 저장소에 맞는 일을 가려낼 수 있다.
:::

::: tip 시작하기 전에
[66장](/study/database/66-data-warehouse)에서 `practice`에 지은 매출 창고를 이어서 쓴다.
:::

소라가 하반기 매출 보고서를 대표에게 건넸다. 3분기가 1,041,000원, 4분기가 955,500원이다. 대표가 물었다. "왜 줄었어요?" 답하려면 지역으로 나눠 보아야 하고, 나눠 보면 이번에는 그 지역이 왜 줄었느냐고 묻게 된다. 분석은 답 하나로 끝나지 않는다. 답이 다음 물음을 낳는다. 66장에서 지은 매출 창고에서 이 물음을 따라가 보자.

## 1. 돌려 보고 잘라 보기

매출을 나누는 기준은 셋이다. 언제, 어디서, 무엇을 팔았나. 셋을 가로와 세로와 깊이로 놓으면 상자가 하나 생기고, 작은 칸마다 충남에서 3분기에 모종을 판 금액 같은 값이 하나씩 든다. 이 상자를 **큐브**(cube)라고 한다. 기준이 넷이나 다섯으로 늘어도 똑같이 큐브라고 부른다.

![종류와 지역과 분기로 나눈 큐브, 충남만 자른 슬라이스, 두 지역의 두 종류만 떼어 낸 다이스](/images/study-database/67-cube-light.png)
![종류와 지역과 분기로 나눈 큐브, 충남만 자른 슬라이스, 두 지역의 두 종류만 떼어 낸 다이스](/images/study-database/67-cube-dark.png)

보고서를 보는 일은 이 상자를 이리저리 펴고 접고 잘라 보는 일이다. 정보처리기사에서는 그 동작 하나하나의 이름을 묻는다.

### 펴고 접기

4분기가 왜 줄었는지 보려고 분기마다의 매출을 지역으로 한 번 더 나눴다.

```sql
SELECT m.region,
  SUM(CASE WHEN d.quarter = 3 THEN f.amount ELSE 0 END) AS q3,
  SUM(CASE WHEN d.quarter = 4 THEN f.amount ELSE 0 END) AS q4
FROM sales_fact f
JOIN date_dim d ON f.date_id = d.date_id
JOIN member_dim m ON f.member_id = m.member_id
GROUP BY m.region
ORDER BY q3 DESC;
```

| region | q3 | q4 |
|---|---:|---:|
| 충남 | 541000 | 180000 |
| 경남 | 250000 | 367500 |
| 전북 | 160000 | 273000 |
| 강원 | 90000 | 90000 |
| 모름 | 0 | 45000 |

충남이 541,000원에서 180,000원으로 줄었다. 나머지는 모두 늘거나 그대로다. 합계만 보았을 때는 보이지 않던 것이 한 번 더 나누자 드러났다. 이렇게 더 잘게 펴 내려가는 것을 **드릴다운**(Drill-down)이라고 한다. 거꾸로 달을 분기로, 분기를 해로 접어 올라가는 것은 **롤업**(Roll-up)이다. SQL에서는 `GROUP BY`의 기준을 더하거나 빼고, 달을 분기로 바꾸듯 단위를 바꿀 뿐이다.

이 표에는 동작이 하나 더 숨어 있다. 그냥 묶었다면 분기는 아래로 늘어섰을 것이다. 그것을 옆으로 눕혀 두 분기를 나란히 견주게 했다. 같은 값을 두고 행과 컬럼의 방향을 바꾸는 이 동작이 **피벗**(Pivot)이다. [14장](/study/database/14-functions-case)의 `CASE`를 `SUM` 안에 넣으면 된다.

### 자르고 떼어 내기

다음 물음은 충남이 왜 줄었느냐다. 이제 다른 지역은 볼 것 없이 충남만 잘라 달과 종류로 편다.

```sql
SELECT d.month, p.kind, SUM(f.amount) AS sales
FROM sales_fact f
JOIN date_dim d ON f.date_id = d.date_id
JOIN member_dim m ON f.member_id = m.member_id
JOIN product_dim p ON f.product_id = p.product_id
WHERE m.region = '충남'
GROUP BY d.month, p.kind
ORDER BY d.month, sales DESC;
```

| month | kind | sales |
|---:|---|---:|
| 7 | 모종 | 220000 |
| 7 | 비료 | 45000 |
| 9 | 모종 | 240000 |
| 9 | 비료 | 36000 |
| 11 | 모종 | 120000 |
| 11 | 비료 | 60000 |

까닭이 보인다. 충남의 손님은 초록영농조합 한 곳인데, 3분기에는 7월과 9월에 두 번 주문하고 4분기에는 11월에 한 번만 했다. 게다가 그 한 번에 산 모종도 9월의 절반이었다. 이제 초록영농조합에 전화를 걸어 볼 차례다.

기준 하나를 한 값에 묶어 큐브에서 한 장을 떼어 보는 것을 **슬라이스**(Slice)라고 한다. 식빵을 한 장 썰어 내는 모양이다. 여러 기준에 함께 조건을 걸면 작은 상자가 떨어져 나온다. 주사위만 하게 썬다고 해서 **다이스**(Dice)라고 부른다. 3분기에 충남과 전북이 산 모종과 비료만 견주어 보는 것이 그렇다.

```sql
SELECT m.region, p.kind, SUM(f.amount) AS sales
FROM sales_fact f
JOIN date_dim d ON f.date_id = d.date_id
JOIN member_dim m ON f.member_id = m.member_id
JOIN product_dim p ON f.product_id = p.product_id
WHERE m.region IN ('전북', '충남')
  AND p.kind IN ('모종', '비료')
  AND d.quarter = 3
GROUP BY m.region, p.kind
ORDER BY sales DESC;
```

| region | kind | sales |
|---|---|---:|
| 충남 | 모종 | 460000 |
| 전북 | 모종 | 136000 |
| 충남 | 비료 | 81000 |
| 전북 | 비료 | 18000 |

이름은 다섯이나 되지만 새로 배운 문법은 하나도 없다.

| 동작 | 하는 일 | SQL로는 |
|---|---|---|
| 롤업 | 더 큰 단위로 접는다 | `GROUP BY`의 기준을 빼거나 큰 단위로 바꾼다 |
| 드릴다운 | 더 잘게 편다 | `GROUP BY`에 기준을 더하거나 작은 단위로 바꾼다 |
| 슬라이스 | 한 기준을 한 값에 묶는다 | `WHERE`에 조건 하나 |
| 다이스 | 여러 기준으로 떼어 낸다 | `WHERE`에 조건 여럿 |
| 피벗 | 행과 컬럼을 바꿔 놓는다 | `SUM` 안에 `CASE` |

이렇게 물을 때마다 관계형 테이블에서 셈하는 방식을 ROLAP(Relational OLAP)이라고 한다. 큐브의 칸을 미리 셈해 큐브 모양 그대로 저장해 두는 방식은 MOLAP(Multidimensional OLAP)이다. HOLAP(Hybrid OLAP)은 [둘을 섞는다](https://learn.microsoft.com/en-us/analysis-services/multidimensional-models-olap-logical-cube-objects/partitions-partition-storage-modes-and-processing). 합계는 미리 셈해 둔 것에서 읽고, 더 잘게 펼 때는 관계형 테이블을 읽는다.

## 2. 소계를 한 번에

대표는 분기마다 소계가 있고 맨 아래에 총계가 있는 표를 바랐다. [16장](/study/database/16-aggregation)에서 합계 한 줄을 붙여 주던 `ROLLUP`으로 이번에는 기준을 둘 감싼다.

```sql
SELECT d.quarter, p.kind, SUM(f.amount) AS sales
FROM sales_fact f
JOIN date_dim d ON f.date_id = d.date_id
JOIN product_dim p ON f.product_id = p.product_id
GROUP BY ROLLUP (d.quarter, p.kind)
ORDER BY GROUPING(d.quarter), d.quarter, GROUPING(p.kind), p.kind;
```

| quarter | kind | sales |
|---:|---|---:|
| 3 | 도구 | 6000 |
| 3 | 모종 | 936000 |
| 3 | 비료 | 99000 |
| 3 | NULL | 1041000 |
| 4 | 도구 | 3000 |
| 4 | 모종 | 735000 |
| 4 | 비료 | 217500 |
| 4 | NULL | 955500 |
| NULL | NULL | 1996500 |

기준이 하나일 때는 합계 한 줄만 붙었는데, 둘이 되자 분기마다 소계가 하나씩 생겼다. 1절의 롤업을 한 단계씩 끝까지 하고, 단계마다 나온 행을 한 표에 모은 것이다. 접어 올라가는 모양으로 그리면 어느 행이 왜 나왔는지 보인다.

![분기와 종류로 나눈 여섯 행이 분기의 소계 둘로 접히고, 다시 총계 하나로 접히는 모습](/images/study-database/67-rollup-light.png)
![분기와 종류로 나눈 여섯 행이 분기의 소계 둘로 접히고, 다시 총계 하나로 접히는 모습](/images/study-database/67-rollup-dark.png)

`ROLLUP (분기, 종류)`는 적힌 기준을 뒤에서부터 하나씩 떼어 가며 묶는다. 처음에는 분기와 종류로, 다음에는 종류를 떼고 분기로, 마지막에는 분기까지 떼고 모두를 하나로 묶는다. 그러니 행의 수를 미리 셈할 수 있다. 여섯에 둘을 더하고 하나를 더해 아홉이다. 종류마다의 소계는 여기에 없다. 그것이 필요하면 `ROLLUP (p.kind, d.quarter)`로 순서를 바꾼다.

### 소계의 NULL과 모르는 NULL

접혀서 없어진 기준의 칸은 NULL로 나온다. 그러면 지역이 비어 있는 바람골농장은 어떻게 될까? 창고의 `member_dim` 대신 원본의 회원 테이블로 지역마다 묶어 보자.

```sql
SELECT m.region, SUM(f.amount) AS sales, GROUPING(m.region) AS is_total
FROM sales_fact f
JOIN shop.member m ON f.member_id = m.id
GROUP BY ROLLUP (m.region)
ORDER BY is_total, sales DESC;
```

| region | sales | is_total |
|---|---:|---:|
| 충남 | 721000 | 0 |
| 경남 | 617500 | 0 |
| 전북 | 433000 | 0 |
| 강원 | 180000 | 0 |
| NULL | 45000 | 0 |
| NULL | 1996500 | 1 |

NULL이 두 줄이다. 45,000원은 지역을 적지 않은 바람골농장의 매출이고, 1,996,500원은 총계다. `region`만 보아서는 둘을 가를 수 없다. `GROUPING()`은 접혀서 생긴 NULL이면 1을, 원래 있던 값이면 0을 돌려주어 둘을 갈라 준다. 66장에서 지역을 옮길 때 NULL 대신 '모름'을 적은 까닭도 여기에 있다. 차원에 NULL이 없으면 소계와 헷갈릴 일도 없다.

### 모든 조합과 고른 조합

지역마다의 합과 종류마다의 합을 한 표에서 보고 싶을 때도 있다. 둘은 위아래가 없는 기준이라 `ROLLUP`으로는 한쪽만 나온다. 원하는 묶음을 하나하나 적어 주는 것이 `GROUPING SETS`다. MySQL 8.4에는 없는 문법이라 PostgreSQL에서 돌렸다. 같은 답을 MySQL로 얻는 법은 이 절의 끝에 있다.

```sql
SELECT m.region, p.kind, SUM(f.amount) AS sales
FROM sales_fact f
JOIN member_dim m ON f.member_id = m.member_id
JOIN product_dim p ON f.product_id = p.product_id
GROUP BY GROUPING SETS ((m.region), (p.kind), ())
ORDER BY GROUPING(m.region), GROUPING(p.kind), sales DESC;
```

| region | kind | sales |
|---|---|---:|
| 충남 | NULL | 721000 |
| 경남 | NULL | 617500 |
| 전북 | NULL | 433000 |
| 강원 | NULL | 180000 |
| 모름 | NULL | 45000 |
| NULL | 모종 | 1671000 |
| NULL | 비료 | 316500 |
| NULL | 도구 | 9000 |
| NULL | NULL | 1996500 |

괄호 하나가 묶음 하나다. 빈 괄호 `()`는 아무 기준 없이 모두 묶으라는 뜻이라 총계가 된다. 하나하나 적는 대신 가능한 조합을 모두 달라고 하려면 `CUBE`를 쓴다. 1절의 상자를 어느 쪽으로 접든 나올 합이 다 들어 있다. 분기와 종류로 묶을 때 셋이 내주는 것은 저마다 다르다.

| 문법 | 내주는 묶음 | 행의 수 |
|---|---|---:|
| `ROLLUP` | (분기, 종류), (분기), () | 9 |
| `CUBE` | 위의 셋과 (종류) | 12 |
| `GROUPING SETS` | 괄호로 써 준 묶음만 | 묶음마다 다름 |

`CUBE`의 묶음은 기준이 하나 늘 때마다 곱절이 된다. 기준이 둘이면 넷, 셋이면 여덟, 넷이면 열여섯이다. 다 쓸 것이 아니라면 필요한 것만 적는 편이 낫다. MySQL 8.4에서는 `ROLLUP`만 된다. `GROUPING SETS`는 문법 오류가 나고 `CUBE`는 25장에서 본 [HeatWave에서만 돌아서](https://dev.mysql.com/doc/heatwave/en/mys-hw-group-by-modifiers.html), 우리 서버에서는 셈을 맡을 보조 엔진이 없다는 오류가 난다. 이때는 [19장](/study/database/19-set-operations)처럼 `GROUP BY` 셋을 `UNION ALL`로 이어 붙인다. 정보처리기사에서는 이 셋을 그룹 함수라고 부른다. 묶음을 하나씩 적어 보면 결과가 몇 행인지 틀리지 않고 셈할 수 있다.

## 3. 컬럼끼리 모아 저장하면

창고를 따로 지은 덕에 보고서가 주문을 느리게 하지는 않는다. 스타 스키마로 바꾸니 보고서도 조금은 빨라졌다. 큰 가게의 2026년 8월부터의 주문으로 재 보니 0.64초 걸리던 보고서가 0.33초가 됐다. 그래도 절반이다. 두 해 치를 모두 보려면 다섯 배쯤 되는 행을 읽어야 하니 2초 가까이 걸린다. 묻고 답하며 넷째, 다섯째 물음까지 가야 하는데 그때마다 멈춘다면 대표는 둘째 물음에서 그만둘 것이다.

[33장](/study/database/33-pages-buffer-pool)에서 본 페이지를 떠올려 보자. MySQL은 한 행의 컬럼을 모두 붙여 페이지에 담는다. 지역마다 금액을 더하는 데 쓰는 컬럼은 둘뿐이어도, 페이지째 읽으니 나머지 컬럼까지 함께 올라온다. 처음부터 컬럼마다 따로 모아 두면 어떨까?

![같은 네 행을 행으로 저장하면 모든 칸을 읽고, 컬럼으로 저장하면 region과 amount만 읽는 모습](/images/study-database/67-row-vs-column-light.png)
![같은 네 행을 행으로 저장하면 모든 칸을 읽고, 컬럼으로 저장하면 region과 amount만 읽는 모습](/images/study-database/67-row-vs-column-dark.png)

칠한 칸이 쿼리가 읽는 칸이다. 왼쪽처럼 저장하는 것을 행 저장소(row store), 오른쪽처럼 저장하는 것을 **컬럼 저장소**(column store)라고 한다. 컬럼 지향 저장소라고도 부른다. [3장](/study/database/03-database-kinds)에서 본 넓은 컬럼 저장소와는 이름만 비슷하다.

### 같은 자료로 재 보기

`shop_big`에서 2026년 8월부터의 주문에 회원과 상품을 이어 붙여, 컬럼이 열둘인 매출 테이블 `sales_wide`를 만들었다. 293,432행이다. 이것을 한 번은 MySQL에 담고, 한 번은 [Parquet](https://parquet.apache.org/docs/concepts/) 파일로 저장했다. Parquet(파케이)은 컬럼끼리 모아 저장하는 파일 형식이다. 이 파일은 [DuckDB](https://duckdb.org/why_duckdb)로 읽었다. SQLite처럼 서버 없이 프로그램 안에서 돌지만, 셈하는 일에 맞춰 만든 데이터베이스다. MySQL은 쿼리 하나에 코어 하나를 쓰므로 DuckDB에도 하나만 쓰게 했다.

```sql
SELECT region, SUM(amount) AS sales
FROM sales_wide
GROUP BY region;
```

| 재 본 것 | MySQL | Parquet |
|---|---:|---:|
| 저장한 크기(MB) | 30.0 | 7.0 |
| 이 쿼리가 읽는 양(MB) | 30.0 | 0.62 |
| 걸린 시간(밀리초) | 83 | 1.7 |

읽는 양이 50분의 1쯤으로 줄었고, 시간도 그쯤 줄었다. 무엇이 이렇게 줄였을까?

먼저 쓰는 컬럼만 읽었다. 파일 안에서 `region`이 0.12MB, `amount`가 0.50MB를 차지한다. 나머지 열 컬럼은 펴 보지도 않았다. 열두 컬럼을 모두 쓰는 쿼리로 바꾸자 19밀리초가 되었으니, 쓰는 컬럼이 늘면 이 이점은 그만큼 사라진다.

컬럼을 모아 두면 눌러 담기도 쉽다. 한 컬럼에는 비슷한 값이 모인다. 비어 있는 것을 빼면 지역은 여덟 가지뿐이라 번호를 매기면 0부터 7까지이고, 번호 하나는 3비트면 적는다. 29만 개를 3비트씩 적으면 110KB인데 실제로도 118KB였다. MySQL에서는 '전남'을 적는 데 한 행에 7바이트씩, 모두 2MB가 든다. 이렇게 값 대신 번호를 적는 방법을 사전 인코딩(dictionary encoding)이라고 한다. 같은 값이 이어질 때는 '`done`이 28번'처럼 횟수로 적는다. 런 렝스 인코딩(run-length encoding)이다. 거의 모두 `done`인 상태 컬럼은 29만 개가 14KB에 들어갔다.

아예 건너뛰는 자리도 있다. 이 파일은 행을 12만 개쯤씩 끊은 묶음(row group) 셋으로 나뉘고, 묶음마다 컬럼의 가장 작은 값과 가장 큰 값이 적혀 있다. 첫 묶음은 9월 29일 새벽에 끝나고 마지막 묶음은 11월 26일 밤에 시작한다. 그러니 10월 주문만 달라고 하면 가운데 하나만 열면 된다. [38장](/study/database/38-other-indexes)의 BRIN과 같은 생각이다.

셈하는 방법도 다르다. MySQL은 한 행씩 꺼내 더하는데, DuckDB는 한 컬럼의 값을 한 뭉치씩 받아 한꺼번에 더한다. 같은 타입의 값이 나란히 놓여 있어 할 수 있는 일이다. 행마다 되풀이하던 준비를 뭉치마다 한 번만 하게 되니 그만큼 빨라진다.

이제 66장의 보고서 차례다. `shop_big`의 주문, 주문 상품, 회원 테이블을 그대로 DuckDB에 옮기고 같은 쿼리를 돌렸다. JOIN도 곱셈도 똑같이 시켰는데 3.3초가 0.12초로 줄었다. 묻고 답하는 사이에 기다린다는 느낌이 없는 시간이다.

::: details 내 컴퓨터에서 재 보기
DuckDB 2.0.1로 돌렸다. 먼저 `practice`에 `sales_wide`를 만들고, 그것을 파일로 꺼낸다. 뒤의 문장은 65장의 `LOAD DATA`를 거꾸로 한 것이다.

```sql
CREATE TABLE sales_wide (PRIMARY KEY (order_id, product_id)) AS
SELECT o.id AS order_id, i.product_id, o.ordered_at, o.status, o.member_id,
  m.name AS member_name, m.region, p.name AS product_name, p.kind,
  i.qty, i.price, i.qty * i.price AS amount
FROM shop_big.orders o
JOIN shop_big.order_item i ON i.order_id = o.id
JOIN shop_big.member m ON o.member_id = m.id
JOIN shop_big.product p ON i.product_id = p.id
WHERE o.ordered_at >= '2026-08-01';

SELECT *
INTO OUTFILE '/var/lib/mysql-files/sales.csv'
CHARACTER SET utf8mb4
FIELDS TERMINATED BY ','
FROM sales_wide
ORDER BY order_id, product_id;
```

파일을 컨테이너에서 꺼내고 DuckDB를 깐다.

```bash
docker cp shop-mysql:/var/lib/mysql-files/sales.csv .
pip install duckdb
```

CSV를 Parquet으로 바꾸고, 같은 쿼리를 열한 번 돌린 가운데 값과 컬럼마다의 크기를 본다.

```python
import time
import duckdb

con = duckdb.connect()
con.execute("SET threads = 1")
con.execute("""
COPY (
  SELECT * FROM read_csv('sales.csv', header = false, nullstr = '\\N', names = [
    'order_id', 'product_id', 'ordered_at', 'status', 'member_id', 'member_name', 'region',
    'product_name', 'kind', 'qty', 'price', 'amount'])
) TO 'sales.parquet' (FORMAT parquet)
""")

times = []
for _ in range(11):
    start = time.perf_counter()
    con.execute("""
    SELECT region, SUM(amount) AS sales
    FROM 'sales.parquet'
    GROUP BY region
    """).fetchall()
    times.append((time.perf_counter() - start) * 1000)
print(sorted(times)[5], "밀리초")

con.sql("""
SELECT path_in_schema AS column_name, SUM(total_compressed_size) AS bytes
FROM parquet_metadata('sales.parquet')
GROUP BY path_in_schema
ORDER BY bytes DESC
""").show()
```
:::

## 4. 언제 쓰나

이만큼 빠르면 주문 데이터베이스도 이것으로 바꾸면 되지 않을까? 같은 `sales_wide`를 DuckDB 안에도 테이블로 담아 놓고, 이번에는 주문 화면이 하는 일을 시켜 보았다. 고치는 시간은 주문 1,000건의 상태를 한 트랜잭션에서 하나씩 바꾸고 나눈 값이다. 금액 더하기가 앞의 1.7밀리초보다 빠른 것은 Parquet 파일이 아니라 DuckDB가 제 방식으로 담은 테이블을 읽었기 때문이다.

| 시킨 일(밀리초) | MySQL | DuckDB |
|---|---:|---:|
| 지역마다 금액 더하기 | 83 | 0.9 |
| 주문 한 건 찾기 | 0.05 | 0.8 |
| 주문 한 건 고치기 | 0.05 | 0.3 |

첫 줄과 나머지 두 줄의 승부가 뒤집혔다. 주문 한 건을 보여 주려면 열두 곳에서 값을 하나씩 꺼내 다시 이어 붙여야 하고, 고치려면 눌러 담은 조각을 손대야 한다. 행을 통째로 붙여 두고 기본 키로 곧장 찾아가는 쪽이 이런 일에는 훨씬 낫다. 파일인 Parquet은 더하다. 한 행만 고쳐 적을 수가 없어, 주문 하나의 상태를 바꾸려고 7MB를 통째로 다시 쓰는 데 0.08초가 걸렸다. 1,000건이 저마다 그러면 80초다.

그래서 컬럼 저장소에는 한 행씩 넣지 않고 모아서 넣는다. 66장에서 밤마다 하루치를 옮기던 작업이 바로 그 모양이다. 주문은 MySQL이 받고, 밤에 모아 컬럼 저장소로 옮기고, 보고서는 거기서 뽑는다. 둘 가운데 하나를 고르는 일이 아니라 저마다 잘하는 일을 맡기는 것이다.

컬럼으로 저장하는 제품은 쓰는 자리가 조금씩 다르다.

- DuckDB: 내 컴퓨터에서 파일 몇 개를 바로 셈해 볼 때
- [ClickHouse](https://clickhouse.com/docs/intro): 방문 기록처럼 쉬지 않고 쌓이는 것을 서버에 모아 셈할 때
- [BigQuery](https://docs.cloud.google.com/bigquery/docs/storage_overview), [Snowflake](https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions): 서버를 돌보지 않고 회사의 창고로 쓸 때
- Parquet 파일: 66장의 데이터 레이크에 쌓아 두고 여러 도구로 읽을 때

몇 행부터 옮겨야 한다고 정해진 수는 없다. 옮기면 돌볼 것이 하나 늘고, 밤마다 맞춰 볼 숫자도 는다. 하루에 몇 번 도는 보고서라면 3.3초쯤은 레플리카에서 돌리며 참을 만하다. 기다리느라 묻기를 그만두는 때가 오면 그때 옮긴다.

::: tip 핵심 정리
- 큐브는 여러 기준으로 나눈 값의 상자다. 롤업과 드릴다운은 `GROUP BY`의 기준을 더 큰 단위나 더 작은 단위로 바꾸는 일, 슬라이스와 다이스는 `WHERE`로 거르는 일, 피벗은 행과 컬럼을 바꿔 놓는 일이다.
- `ROLLUP (a, b)`는 (a, b), (a), ()로 묶어 소계와 총계를 붙인다. `CUBE`는 모든 조합을, `GROUPING SETS`는 직접 써 준 묶음만 낸다.
- 소계의 빈칸은 NULL이다. 원래 비어 있던 값과는 `GROUPING()`으로 가려낸다.
- 컬럼 저장소는 쓰는 컬럼만 읽고, 비슷한 값을 눌러 담아 읽는 양을 크게 줄인다.
- 한 행을 찾고 고치는 일은 행 저장소가 빠르다. 주문은 행 저장소가 받고, 모아서 컬럼 저장소로 옮겨 셈한다.
:::

## 문제로 확인하기

::: quiz 확인
매출이 있는 지역은 다섯이고, 지역과 종류를 함께 묶으면 열 행이 나온다. 다음 쿼리의 결과는 모두 몇 행인가?

```sql
SELECT m.region, p.kind, SUM(f.amount) AS sales
FROM sales_fact f
JOIN member_dim m ON f.member_id = m.member_id
JOIN product_dim p ON f.product_id = p.product_id
GROUP BY ROLLUP (m.region, p.kind);
```

답: 16 | 16행 | 16개

`ROLLUP (m.region, p.kind)`는 (지역, 종류), (지역), ()의 세 묶음을 낸다. 10행에 지역마다의 소계 5행과 총계 1행을 더해 16행이다.

종류마다의 소계 3행까지 더해 19라고 답했다면 `CUBE`로 셈한 것이다. `ROLLUP`은 뒤에서부터 떼므로 지역 없이 종류만 남는 묶음은 생기지 않는다.
:::

::: quiz 확인
소라가 해마다의 매출을 보다가 2026년만 골라낸 다음, 그것을 다시 달로 나눠 보았다. 한 일을 차례대로 맞게 부른 것은?

1. 피벗한 다음 롤업했다
2. 드릴다운한 다음 다이스했다
3. 롤업한 다음 슬라이스했다
4. 슬라이스한 다음 드릴다운했다

답: 4

해라는 기준 하나를 2026년이라는 한 값에 묶었으니 슬라이스다. 그다음 해를 달로 더 잘게 폈으니 드릴다운이다. SQL로는 `WHERE`에 조건을 하나 넣고 `GROUP BY`에 달을 더한 것이다.

롤업은 달을 해로 접는 반대 방향이다. 다이스라고 부르려면 해와 지역처럼 둘 이상의 기준에 조건을 걸어야 한다.
:::

::: quiz 확인
방문 기록 테이블이 80GB다. 컬럼은 40개이고 크기가 모두 같다. 인덱스는 없다. 모든 행에서 컬럼 셋만 써서 셈하는 쿼리를 컬럼 저장소에서 돌리면 몇 GB를 읽는가? 압축은 하지 않는다고 본다.

답: 6 | 6GB | 6기가 | 6기가바이트

컬럼 하나가 80 ÷ 40, 곧 2GB이고 셋이면 6GB다. 행 저장소라면 한 행의 컬럼이 모두 붙어 있으니 80GB를 다 읽는다.

실제로는 압축이 되고 묶음을 건너뛰기도 하므로 이보다 더 적게 읽는다. 거꾸로 마흔 컬럼을 모두 달라는 쿼리라면 컬럼 저장소도 80GB를 읽어야 한다.
:::

## 다음 챕터

이제 배운 것을 한데 모을 차례다. [종합: 모종 가게를 처음부터 다시](/study/database/68-capstone)에서는 회원 30만 명의 가게를 설계부터 인덱스, 동시성, 운영까지 처음부터 다시 지어 본다.
