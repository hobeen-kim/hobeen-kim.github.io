---
title: "묶어서 세기: 집계와 GROUP BY"
description: "연말 보고서에 적을 숫자를 뽑으며 여러 행을 값 하나로 줄이는 법을 배운다. COUNT가 세지 않는 NULL, 같은 값끼리 묶는 GROUP BY, 묶은 뒤에 거르는 HAVING을 익히고 100만 행을 세는 시간을 잰다."
date: 2026-12-24
tags: [데이터베이스, SQL, 집계, GROUP BY]
prev: /study/database/15-dml
next: /study/database/17-join
---

# 묶어서 세기: 집계와 GROUP BY

## 면접 질문

::: details Q1. (기본) COUNT(*), COUNT(컬럼), COUNT(DISTINCT 컬럼)은 무엇이 다른가?
`COUNT(*)`는 행을 세고, `COUNT(컬럼)`은 그 칸이 NULL이 아닌 행을 센다. `COUNT(DISTINCT 컬럼)`은 NULL을 빼고 서로 다른 값이 몇 가지인지 센다. 회원 여섯 가운데 한 명이 이메일을 적지 않았다면 `COUNT(*)`는 6이고 `COUNT(email)`은 5다. 나머지 집계 함수도 NULL을 빼고 셈하므로 `AVG`는 값이 있는 행의 수로만 나눈다. 셀 행이 하나도 없으면 `COUNT`는 0이지만 `SUM`과 `AVG`는 NULL이다.
:::

::: details Q2. (기본) WHERE와 HAVING은 무엇이 다른가?
거르는 대상과 때가 다르다. `WHERE`는 묶기 전에 행을 하나씩 거르고, `HAVING`은 묶은 뒤에 묶음을 통째로 거른다. 그래서 `COUNT(*) >= 3`처럼 묶어 보아야 아는 조건은 `HAVING`에만 쓸 수 있다. 취소된 주문을 빼는 것처럼 행 하나만 보고 아는 조건은 `WHERE`에 둔다. 그래야 묶음에 든 수가 맞고 묶을 행도 줄어든다.
:::

::: details Q3. (기본) GROUP BY를 쓴 쿼리의 SELECT에는 무엇을 적을 수 있는가?
묶음마다 값이 하나로 정해지는 것만 적을 수 있다. `GROUP BY`에 적은 컬럼과 집계 함수로 감싼 식이 그렇다. 묶는 기준이 기본 키라면 같은 행의 다른 컬럼도 하나로 정해지므로 적을 수 있다. 종류로 묶어 놓고 상품 이름을 적으면, 한 묶음에 이름이 여럿이라 무엇을 보여 줄지 정할 수 없어 오류가 난다.
:::

::: details Q4. (심화) GROUP BY 오류를 없애려고 ONLY_FULL_GROUP_BY를 끄자고 한다. 어떻게 답하겠는가?
끄지 말자고 답한다. 오류는 사라지지만 MySQL이 묶음에서 아무 행의 값이나 골라 보여 주므로 틀린 답이 그럴듯하게 나온다. 종류마다 가장 비싼 값 옆에 이름을 적으면 그 값과 상관없는 상품의 이름이 붙는다. 무엇을 보려던 쿼리인지 확인해서 묶는 기준에 더하거나, 집계 함수로 감싸거나, 그 행을 따로 찾는 쿼리로 고친다. 정말 아무 값이나 괜찮다면 `ANY_VALUE()`로 그 뜻을 드러낸다.
:::

::: details Q5. (심화) COUNT(1)이 COUNT(*)보다 빠른가? 큰 테이블에서 행을 세는 일은 왜 부담이 되는가?
둘은 똑같다. MySQL 문서도 차이가 없다고 적었고, 100만 행에서 번갈아 재어도 같았다. 부담이 되는 까닭은 행의 수만큼 읽어야 해서다. InnoDB는 같은 순간에도 트랜잭션마다 보이는 행이 달라서 건수를 적어 두지 않고, 물을 때마다 처음부터 끝까지 훑어 센다. 목록 화면마다 전체 건수를 띄워야 한다면 정말 필요한지부터 묻고, 필요하면 미리 세어 둔다.
:::

::: info 학습 목표
- `COUNT`, `SUM`, `AVG`, `MIN`, `MAX`로 여러 행을 값 하나로 줄이고, NULL이 결과를 어떻게 바꾸는지 설명할 수 있다.
- `GROUP BY`로 묶은 결과가 몇 행이 될지 돌려 보기 전에 셈할 수 있다.
- 묶은 쿼리의 `SELECT`에 적을 수 있는 컬럼과 없는 컬럼을 가려낼 수 있다.
- 조건을 `WHERE`와 `HAVING` 가운데 어디에 둘지 까닭을 들어 고를 수 있다.
- 날짜를 달로 바꾸어 달마다 주문이 몇 건인지 셀 수 있다.
:::

::: tip 시작하기 전에
쿼리가 실행되는 순서는 [11장](/study/database/11-select-where)에, `NULLIF`와 `COALESCE`는 [12장](/study/database/12-null)에, 날짜를 달로 바꾸는 `DATE_FORMAT`은 [14장](/study/database/14-functions-case)에 있다. 쿼리는 `shop`에서 돌린다. 15장에서 쓰던 창이라면 `USE shop;`으로 돌아온다.
:::

한 해가 저물 무렵, 대표가 올해를 숫자로 정리해 달라고 했다. 회원은 몇이고 상품은 몇 가지인지, 달마다 주문이 몇 건이었는지, 그리고 얼마를 팔았는지. 소라는 보고서의 빈칸을 보며 난감해졌다. 지금까지 쓴 쿼리는 거의 모두 있는 행을 골라 보여 주는 것이었다. 그것으로 이 칸을 채우려면 목록을 뽑아 놓고 손으로 세어야 한다. 주문이 열세 건일 때는 그래도 된다. 천 건이면 하루가 간다.

여러 행을 읽어 값 하나를 내는 함수를 **집계 함수**(aggregate function)라고 한다. 14장에서 주문을 상태마다 센 `SUM`과 15장에서 지울 행을 센 `COUNT(*)`가 모두 집계 함수다. 이 함수들을 제대로 다루고 묶음마다 따로 셈하는 법을 익히면, 빈칸을 하나씩 채울 수 있다.

## 1. 여러 행을 값 하나로

쉬운 칸부터 채운다. 상품은 몇 가지이고, 재고는 모두 몇 개이고, 가장 싼 것과 비싼 것은 얼마인가.

```sql
SELECT
  COUNT(*)   AS products,
  SUM(stock) AS stock,
  MIN(price) AS cheapest,
  MAX(price) AS dearest
FROM product;
```

| products | stock | cheapest | dearest |
|---:|---:|---:|---:|
| 8 | 1705 | 800 | 12000 |

상품 여덟 행이 들어가 한 행이 나왔다. `COUNT(*)`는 행을 세고 `SUM`은 값을 더한다. `MIN`과 `MAX`는 가장 작은 값과 큰 값을 고르는데, 날짜나 글자에도 쓸 수 있다. `orders`에서 `MIN(ordered_at)`을 구하면, 데이터베이스로 받은 첫 주문이 7월 6일이었다는 답이 나온다. 평균은 `AVG`로 낸다.

### COUNT가 세지 않는 행

다음은 회원이다. 새해 인사를 이메일로 보낼 수 있는 회원이 몇인지, 회원이 몇 지역에 걸쳐 있는지도 궁금해서 셋을 나란히 세었다.

```sql
SELECT
  COUNT(*)               AS members,
  COUNT(email)           AS with_email,
  COUNT(DISTINCT region) AS regions
FROM member;
```

| members | with_email | regions |
|---:|---:|---:|
| 6 | 5 | 4 |

![회원 여섯 행에서 COUNT(*)는 여섯, COUNT(email)은 다섯, COUNT(DISTINCT region)은 넷을 세는 모습](/images/study-database/16-count-null-light.png)
![회원 여섯 행에서 COUNT(*)는 여섯, COUNT(email)은 다섯, COUNT(DISTINCT region)은 넷을 세는 모습](/images/study-database/16-count-null-dark.png)

`COUNT(*)`의 별표는 행 자체를 세라는 뜻이라 어느 칸이 비었는지 보지 않는다. 괄호에 컬럼을 적으면 그 칸에 값이 있는 행만 센다. 들꽃마을은 이메일이 NULL이라 빠졌다. `DISTINCT`를 붙이면 서로 다른 값이 몇 가지인지 센다. 전북은 민지네 농장에서 한 번 세었으니 들꽃마을에서는 세지 않는다. 지역을 모르는 바람골농장도 세지 않아 넷이다.

나머지 집계 함수도 [NULL을 빼고 셈한다](https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html). 합계에서는 티가 나지 않지만 평균에서는 나누는 수가 달라진다. 상품의 평균 재고를 내면서, 한쪽에는 0을 NULL로 바꾸는 `NULLIF`를 끼워 보았다.

```sql
SELECT
  ROUND(AVG(stock))            AS avg_all,
  ROUND(AVG(NULLIF(stock, 0))) AS avg_in_stock
FROM product;
```

| avg_all | avg_in_stock |
|---:|---:|
| 213 | 244 |

재고를 모두 더하면 어느 쪽이든 1,705다. 앞은 그것을 여덟로 나눴고, 뒤는 재고가 0인 물뿌리개를 빼고 일곱으로 나눴다. 어느 쪽이 맞는지는 무엇을 물었는지에 달렸다. 그러니 NULL이 든 컬럼의 평균을 낼 때는 빈칸을 빼고 나눠도 되는지부터 정한다.

### 셀 행이 하나도 없으면

가게는 내년에 씨앗도 팔아 볼 생각이다. 아직 한 가지도 없는 씨앗을 세면 무엇이 나올까?

```sql
SELECT COUNT(*) AS products, SUM(stock) AS stock
FROM product
WHERE kind = '씨앗';
```

| products | stock |
|---:|---:|
| 0 | NULL |

센 것은 0인데 더한 것은 NULL이다. 더할 값이 하나도 없으니 합을 모른다고 답한 것이다. 앱이 이 칸을 숫자로 알고 셈하다가 멈추는 일이 생긴다. 0이 필요하면 `COALESCE(SUM(stock), 0)`으로 받는다.

## 2. 같은 값끼리 묶기: GROUP BY

상품 값의 평균을 내면 4,250원이다. 800원짜리 상추 모종과 12,000원짜리 비료를 한데 섞은 수라 보고서에 적어도 쓸모가 없다. 종류마다 따로 내야 한다. `WHERE kind = '모종'`처럼 하나씩 골라 세 번 물을 수도 있지만, 종류가 늘 때마다 쿼리도 늘어난다. `GROUP BY`는 같은 값을 가진 행끼리 묶고, 묶음마다 집계 함수를 따로 셈한다.

```sql
SELECT kind, COUNT(*) AS products, ROUND(AVG(price)) AS avg_price
FROM product
GROUP BY kind
ORDER BY avg_price;
```

| kind | products | avg_price |
|---|---:|---:|
| 모종 | 4 | 1500 |
| 도구 | 2 | 5750 |
| 비료 | 2 | 8250 |

![상품 여덟 행이 모종 넷, 비료 둘, 도구 둘로 묶이고 묶음마다 결과의 한 행이 되는 모습](/images/study-database/16-groups-light.png)
![상품 여덟 행이 모종 넷, 비료 둘, 도구 둘로 묶이고 묶음마다 결과의 한 행이 되는 모습](/images/study-database/16-groups-dark.png)

`kind`가 같은 행이 한 묶음이 되고, 묶음 하나가 결과의 한 행이 된다. 그러니 결과가 몇 행일지는 `kind`에 서로 다른 값이 몇 가지인지 보면 안다. 1절의 쿼리가 모두 한 행이었던 것도 같은 이치다. 묶는 기준을 적지 않으면 테이블 전체가 한 묶음이다.

순서는 `ORDER BY`가 정했다. 빼고 돌리면 MySQL은 모종, 비료, 도구의 순서로, PostgreSQL은 비료, 도구, 모종의 순서로 내놓는다. 13장의 `DISTINCT`가 그랬듯, 묶어 준다고 [줄까지 세워 주기로 약속한 것은 아니다](https://dev.mysql.com/doc/refman/8.4/en/order-by-optimization.html).

NULL은 NULL끼리 한 묶음이 된다. 회원을 지역으로 묶으면 네 지역에 NULL 하나를 더해 다섯 행이 나온다. `COUNT(DISTINCT region)`이 4였던 것보다 하나 많다.

기준을 여럿 적으면 그 값이 모두 같은 행끼리 묶인다. 주문을 `GROUP BY member_id, status`로 묶으면 회원과 상태의 짝마다 한 행이 된다. 13장에서 `DISTINCT member_id, status`로 보았던 여덟 행이 저마다 건수를 달고 나오는 셈이다. 묶기만 하고 아무것도 세지 않으면 `DISTINCT`와 하는 일이 같고, [실행하는 방법도 대개 같다](https://dev.mysql.com/doc/refman/8.4/en/distinct-optimization.html).

## 3. 묶고 나면 적을 수 없는 컬럼

종류마다 가장 비싼 상품이 무엇인지도 적어 두면 좋겠다. 소라는 가장 큰 값 옆에 이름을 달라고 했다.

```sql
SELECT kind, name, MAX(price) AS dearest
FROM product
GROUP BY kind;
```

```text
ERROR 1055 (42000): Expression #2 of SELECT list is not in GROUP BY clause and contains nonaggregated column 'shop.product.name' which is not functionally dependent on columns in GROUP BY clause; this is incompatible with sql_mode=only_full_group_by
```

길지만 앞만 읽으면 된다. 둘째로 적은 `name`이 묶는 기준에도 없고 집계 함수로 감싸지도 않았다는 말이다. 모종 묶음은 결과에서 한 행이 되는데 그 안에는 이름이 넷이다. 한 칸에 무엇을 적을지 정할 수 없어 거절한 것이다. 소라는 가장 비싼 상품의 이름이 나오리라고 생각했지만, `MAX(price)`는 가장 큰 값을 구할 뿐 그 값이 어느 행에서 왔는지는 남기지 않는다.

오류의 끝에 `only_full_group_by`라는 이름이 보인다. MySQL이 SQL을 얼마나 깐깐하게 볼지 정하는 설정인 `sql_mode`에 들어 있는 검사다. 인터넷을 찾아보면 이 검사를 끄라는 답이 많다. 지금 쓰는 세션에서만 꺼 보자. `@@sql_mode`는 지금의 설정을 글자로 꺼내는 표기이고, 14장의 `REPLACE`가 거기서 이 검사의 이름만 지운다. 그 글자를 `sql_mode`에 도로 넣으면 나머지 설정은 그대로 남는다.

```sql
SET SESSION sql_mode = REPLACE(@@sql_mode, 'ONLY_FULL_GROUP_BY', '');

SELECT kind, name, MAX(price) AS dearest
FROM product
GROUP BY kind;
```

| kind | name | dearest |
|---|---|---:|
| 모종 | 토마토 모종 | 2500 |
| 비료 | 퇴비 20kg | 12000 |
| 도구 | 모종삽 | 8500 |

정말 오류는 사라졌다. 그런데 세 행이 모두 틀렸다. 2,500원인 모종은 토마토가 아니라 딸기다. 12,000원은 요소 비료, 8,500원은 물뿌리개의 값이다. 검사를 끄면 MySQL은 묶음에서 [아무 행의 값이나 골라](https://dev.mysql.com/doc/refman/8.4/en/group-by-handling.html) 적는다. 오류를 내고 멈추는 쿼리보다 틀린 답을 그럴듯하게 내놓는 쿼리가 훨씬 위험하다.

그러니 검사는 켜 두고 쿼리를 고친다. 따라 해 보았다면 접속을 끊었다가 다시 들어온다. 새 세션에서는 검사가 되살아난다. PostgreSQL에는 이 검사를 끄는 설정이 없다.

묶은 다음 `SELECT`에 적을 수 있는 것은 묶음마다 값이 하나로 정해지는 것이다. 묶는 기준으로 적은 컬럼과 집계 함수가 그렇다. 묶는 기준이 기본 키라면 같은 행의 다른 컬럼도 하나로 정해지므로 받아 준다. 오류에 적힌 `functionally dependent`가 그런 사이를 가리키는 말이고, [30장](/study/database/30-functional-dependency)에서 함수 종속이라는 이름으로 배운다.

이름 넷을 모두 보고 싶으면 한 칸에 이어 붙이는 집계 함수를 쓴다. MySQL은 `GROUP_CONCAT(name)`, PostgreSQL은 `STRING_AGG(name, ',')`다. 넷 가운데 아무것이나 괜찮다면 `ANY_VALUE(name)`이라고 적어 그런 뜻임을 밝힌다. 소라가 보려던 가장 비싼 상품의 이름은 [20장](/study/database/20-subquery)에서 제대로 구한다.

## 4. 묶은 뒤에 거르기: HAVING

새해 달력은 주문한 적이 있는 회원 모두에게 보내기로 했다. 세 번 이상 주문한 단골에게는 선물을 하나 더 넣으려고 한다. 회원마다 주문을 세고, 그 수가 셋보다 적은 회원을 빼면 된다. 거르는 조건이니 `WHERE`에 적어 보았다.

```sql
SELECT member_id, COUNT(*) AS order_count
FROM orders
WHERE COUNT(*) >= 3
GROUP BY member_id;
```

```text
ERROR 1111 (HY000): Invalid use of group function
```

11장의 실행 순서를 떠올리면 까닭이 보인다. `WHERE`는 `GROUP BY`보다 먼저 일한다. 아직 묶지도 않았으니 묶음이 몇 행인지 알 수 없다. 묶음을 거르는 절은 따로 있다. `GROUP BY` 뒤에 적는 `HAVING`이다.

```sql
SELECT member_id, COUNT(*) AS order_count
FROM orders
GROUP BY member_id
HAVING COUNT(*) >= 3
ORDER BY member_id;
```

| member_id | order_count |
|---:|---:|
| 1042 | 4 |
| 1043 | 3 |
| 1044 | 3 |

세 회원이 나왔다. 그런데 1044번 햇살농협의 주문 셋 가운데 하나는 8월에 취소된 20409번이다. 취소한 것까지 세어 단골이라고 할 수는 없다. 이 조건은 어디에 적어야 할까? 취소됐는지는 주문 하나만 보아도 안다. 묶을 때까지 기다릴 것 없이 `WHERE`에서 뺀다.

```sql
SELECT member_id, COUNT(*) AS order_count
FROM orders
WHERE status <> 'canceled'
GROUP BY member_id
HAVING COUNT(*) >= 3
ORDER BY member_id;
```

| member_id | order_count |
|---:|---:|
| 1042 | 4 |
| 1043 | 3 |

![WHERE가 취소된 20409번을 빼고, HAVING이 주문이 세 건보다 적은 회원 셋을 묶음째 빼는 모습](/images/study-database/16-where-having-light.png)
![WHERE가 취소된 20409번을 빼고, HAVING이 주문이 세 건보다 적은 회원 셋을 묶음째 빼는 모습](/images/study-database/16-where-having-dark.png)

`WHERE`는 주문 하나를 뺐고, 그 바람에 두 건이 된 햇살농협을 `HAVING`이 묶음째 뺐다. 행 하나를 보고 정할 수 있는 조건은 `WHERE`에, 묶어 보아야 아는 조건은 `HAVING`에 둔다. `member_id = 1042`처럼 어느 쪽에 적어도 결과가 같은 조건도 있다. 그럴 때도 `WHERE`에 두면 묶고 셀 행이 처음부터 줄어든다.

11장에서 본 대로 MySQL은 `HAVING order_count >= 3`처럼 별칭을 적어도 받아 주지만 PostgreSQL은 오류를 낸다. 식을 다시 적으면 어디서나 된다.

## 5. 합계 한 줄과 100만 건

종류마다 낸 수를 보고서에 옮기다 보면 맨 아래에 합계가 필요해진다. 쿼리를 하나 더 보낼 것 없이 묶는 기준을 `ROLLUP`으로 감싼다.

```sql
SELECT kind, COUNT(*) AS products, SUM(stock) AS stock
FROM product
GROUP BY ROLLUP (kind)
ORDER BY GROUPING(kind), kind;
```

| kind | products | stock |
|---|---:|---:|
| 도구 | 2 | 80 |
| 모종 | 4 | 1470 |
| 비료 | 2 | 155 |
| NULL | 8 | 1705 |

마지막 행이 종류를 가리지 않고 모두 묶은 합계다. 어느 종류도 아니므로 `kind` 칸은 NULL이다. `GROUPING(kind)`는 이렇게 덧붙은 행에서만 1을 돌려준다. 이것으로 먼저 줄을 세워 합계를 맨 아래에 두었다. 오래된 MySQL 코드에서는 같은 일을 `GROUP BY kind WITH ROLLUP`이라고 적는다. 기준을 둘 이상 감싸면 소계도 함께 나오는데, 그 모양은 [67장](/study/database/67-olap-columnar)에서 본다.

`ROLLUP`처럼 소계와 합계를 덧붙이는 것을 정보처리기사에서는 그룹 함수라고 부른다. 4절의 오류에 나온 group function은 `COUNT`나 `SUM` 같은 집계 함수를 가리키는 말이라 이것과 다르다.

### 100만 건을 세면

열세 건을 세는 일은 눈 깜짝할 사이에 끝난다. 주문이 100만 건이면 어떨까? `shop_big`에서 재 보니 조건 없이 모두 세는 데 0.01초, `WHERE status <> 'canceled'`를 붙여 세는 데 0.06초가 걸렸다. 조건이 없으면 행을 세기만 하면 되지만, 붙으면 행마다 상태를 들여다보아야 한다.

이만하면 빠르다고 생각하기 쉽다. 하지만 행이 늘면 늘어난 만큼 더 걸린다. 주문 목록을 열 때마다 전체 건수를 띄우려고 이 쿼리를 돌리면, 사람이 몰리는 날에는 세는 일만으로도 서버가 바빠진다. 그러니 화면에 정확한 건수가 꼭 있어야 하는지부터 묻는다. 꼭 있어야 한다면 [미리 세어 두는 방법](/study/db-optimization/06-denormalization)이 있다.

데이터베이스가 건수를 스스로 적어 두면 될 텐데 왜 물을 때마다 셀까? MySQL에서 데이터를 저장하는 부품인 InnoDB는 [건수를 따로 적어 두지 않는다](https://dev.mysql.com/doc/refman/8.4/en/aggregate-functions.html#function_count). 모두에게 맞는 수가 없기 때문이다. 15장에서처럼 `BEGIN`으로 열어 주문을 하나 넣고 아직 `COMMIT`하지 않았다면, 그 주문은 넣은 세션에만 보인다. 같은 순간에 세어도 그 세션은 다른 세션보다 한 건을 더 센다. 어떻게 저마다 다른 행을 보게 하는지는 [48장](/study/database/48-mvcc)에서 배운다.

`COUNT(*)` 대신 `COUNT(1)`을 쓰면 빠르다는 말도 떠돈다. 번갈아 열 번씩 재 보니 둘 다 0.01초였고, 같은 문서에도 차이가 없다고 적혀 있다. 별표는 모든 컬럼을 읽으라는 뜻이 아니라 행을 세라는 뜻이다.

## 6. 달마다 주문 세기

이제 달마다 주문이 몇 건이었는지를 적을 차례다. `orders`에는 달을 적은 컬럼이 없지만, 14장에서 주문한 때를 `2026-07` 같은 글자로 바꿔 보았다. 같은 달의 주문은 같은 글자가 되니 그것으로 묶는다. 취소된 주문은 앞에서처럼 뺀다.

::: tabs

@tab MySQL
```sql
SELECT DATE_FORMAT(ordered_at, '%Y-%m') AS month, COUNT(*) AS order_count
FROM orders
WHERE status <> 'canceled'
GROUP BY month
ORDER BY month;
```

@tab PostgreSQL
```sql
SELECT TO_CHAR(ordered_at, 'YYYY-MM') AS month, COUNT(*) AS order_count
FROM orders
WHERE status <> 'canceled'
GROUP BY month
ORDER BY month;
```

:::

| month | order_count |
|---|---:|
| 2026-07 | 2 |
| 2026-08 | 1 |
| 2026-09 | 3 |
| 2026-10 | 2 |
| 2026-11 | 2 |
| 2026-12 | 2 |

`GROUP BY`에는 `SELECT`에서 지은 이름 `month`를 적었다. 여기까지는 두 데이터베이스가 모두 별칭을 받아 준다. 8월이 한 건인 것은 20409번이 빠져서이고, 여섯 달을 더하면 열두 건이다. 6월까지의 주문은 아직 엑셀 파일에 있어서 `orders`에는 행이 아예 없다. 행이 없으면 묶음도 생기지 않으니, 0이라고 적힌 행도 나오지 않는다. 회원마다 주문이 없던 달을 0으로 채우는 법은 [18장](/study/database/18-join-pitfalls)에, 주문이 아예 없던 때까지 목록에 넣는 법은 [22장](/study/database/22-cte-recursive)에 있다.

### 매출 칸

마지막 빈칸은 매출이다. 건수를 세던 자리에 수량과 값을 곱해 더하라고 적으면 될 것 같았다.

```sql
SELECT DATE_FORMAT(ordered_at, '%Y-%m') AS month, SUM(qty * price) AS sales
FROM orders
WHERE status <> 'canceled'
GROUP BY month;
```

```text
ERROR 1054 (42S22): Unknown column 'qty' in 'field list'
```

`orders`에는 `qty`도 `price`도 없다. 누가 언제 주문했고 지금 어떤 상태인지만 적혀 있다. 몇 판을 얼마에 팔았는지는 `order_item`에 있다. 소라는 그쪽에서 더해 보았다.

```sql
SELECT SUM(qty * price) AS sales
FROM order_item;
```

답은 2,196,500원이다. 숫자는 나왔지만 보고서에 적을 수가 없다. 여기에는 취소된 20409번의 20만 원도 들어 있다. 취소됐는지는 `orders`에만 적혀 있으니, 번호를 하나씩 손으로 적어 빼지 않는 한 빼낼 방법이 없다. 달마다 나누려 해도 `order_item`에는 날짜가 없다. 언제 팔았는지는 `orders`에, 얼마에 팔았는지는 `order_item`에 있으니, 두 테이블을 나란히 놓고 보지 않으면 달마다의 매출은 구할 수 없다. 소라는 건수까지 채운 보고서를 앞에 두고 매출 칸에서 멈췄다.

## 7. 직접 써 보기

묶는 기준에 서로 다른 값이 몇 가지인지 먼저 어림해서 결과가 몇 행일지 적어 두고, 나온 것과 견준다.

### 뜸해진 회원 찾기

회원마다 마지막으로 주문한 때를 구해서, 그때가 11월 1일보다 앞인 회원만 보여라. 안부 전화를 걸 곳이다.

::: details 답 보기
```sql
SELECT member_id, MAX(ordered_at) AS last_order
FROM orders
GROUP BY member_id
HAVING MAX(ordered_at) < '2026-11-01';
```

| member_id | last_order |
|---:|---|
| 1041 | 2026-10-07 09:55:00 |

마지막 주문이 언제인지는 묶어 보아야 아니까 `HAVING`에 적는다. `WHERE ordered_at < '2026-11-01'`로 먼저 거르면 11월 뒤의 주문이 사라진 채로 묶인다. 그러면 12월에도 주문한 민지네 농장까지 마지막 주문이 10월이라고 나온다. 한 번도 주문하지 않은 들꽃마을은 `orders`에 행이 없으니 어느 쪽에서도 보이지 않는다.
:::

### 많이 나간 상품 셋

`order_item`에서 상품마다 모두 몇 개가 나갔는지 더하고, 많은 것부터 셋만 보여라.

::: details 답 보기
```sql
SELECT product_id, SUM(qty) AS sold
FROM order_item
GROUP BY product_id
ORDER BY sold DESC
LIMIT 3;
```

| product_id | sold |
|---:|---:|
| 1 | 550 |
| 4 | 360 |
| 3 | 170 |

`COUNT(*)`로 세면 몇 번의 주문에 들어 있었는지가 나온다. 몇 개가 나갔는지는 `qty`를 더해야 한다. 4번 딸기 모종의 360판에는 취소된 주문의 80판이 섞여 있다. 6절의 매출처럼, 그것을 빼려면 `orders`를 함께 보아야 한다.
:::

### 둘 이상을 이끄는 관리자

`staff`의 `manager_id`에는 그 직원을 이끄는 사람의 번호가 적혀 있다. 이끄는 직원이 둘 이상인 관리자의 번호와 그 수를 보여라.

::: details 답 보기
```sql
SELECT manager_id, COUNT(*) AS people
FROM staff
GROUP BY manager_id
HAVING COUNT(*) >= 2
ORDER BY manager_id;
```

| manager_id | people |
|---:|---:|
| 1 | 3 |
| 3 | 2 |

직원 여덟을 `manager_id`로 묶으면 1, 2, 3, 6번과 NULL의 다섯 묶음이 된다. NULL 묶음에 든 사람은 이끄는 사람이 없는 대표 한 명이라 `HAVING`에서 빠졌다. 아무도 이끌지 않는 직원은 0명이라고 나오지 않는다. 그 번호가 `manager_id`에 적힌 행이 없어 묶음이 생기지 않는다.
:::

::: tip 핵심 정리
- 집계 함수는 여러 행을 값 하나로 줄인다. `COUNT(*)`만 행을 그대로 세고, 나머지는 NULL을 빼고 셈한다.
- `GROUP BY`는 같은 값끼리 묶고 묶음마다 한 행을 낸다. NULL도 한 묶음이 되고, 순서는 `ORDER BY`를 적어야 생긴다.
- 묶은 쿼리의 `SELECT`에는 묶는 기준과 집계 함수만 적는다. 오류가 난다고 `ONLY_FULL_GROUP_BY`를 끄면 틀린 답이 조용히 나온다.
- 행 하나로 정할 수 있는 조건은 `WHERE`에, 묶어 보아야 아는 조건은 `HAVING`에 둔다.
- 셀 행이 없으면 `COUNT`는 0, `SUM`은 NULL이다. 묶는 기준이 있으면 묶을 행이 없는 값은 아예 나오지 않는다.
- 행을 세는 일은 행의 수만큼 걸린다. `COUNT(1)`로 바꿔도 빨라지지 않는다.
:::

## 문제로 확인하기

::: quiz 확인
`product`에는 모종 넷, 비료 둘, 도구 둘이 있다. 모종은 모두 3,000원보다 싸고, 비료는 4,500원과 12,000원, 도구는 3,000원과 8,500원이다. 다음 쿼리의 결과는 몇 행인가?

```sql
SELECT kind, COUNT(*) AS products
FROM product
WHERE price > 3000
GROUP BY kind
HAVING COUNT(*) >= 2;
```

답: 1 | 1행 | 한 행

`WHERE`가 먼저 일해서 모종 넷과 3,000원짜리 모종삽을 뺀다. 남은 세 행을 묶으면 비료가 둘, 도구가 하나다. `HAVING`이 하나뿐인 도구를 묶음째 빼면 비료 한 행이 남는다.

2라고 답했다면 도구를 두 행으로 센 것이다. `HAVING`이 세는 것은 테이블에 있는 행이 아니라 `WHERE`를 통과한 행이다.
:::

::: quiz 확인
`order_item`에는 20500번 주문이 없다. 다음 두 쿼리의 결과는 각각 몇 행인가?

```sql
-- (ㄱ)
SELECT COUNT(*)
FROM order_item
WHERE order_id = 20500;

-- (ㄴ)
SELECT order_id, COUNT(*)
FROM order_item
WHERE order_id = 20500
GROUP BY order_id;
```

답: ㄱ = 1 | 1행 | 한 행 / ㄴ = 0 | 0행 | 없음

(ㄱ)에는 묶는 기준이 없어 테이블 전체가 한 묶음이다. 그 안에 센 행이 하나도 없어도 묶음은 있으니, 0이라고 적힌 한 행이 나온다.

(ㄴ)은 `order_id`의 값마다 묶음을 만든다. 조건에 맞는 행이 없으면 묶음도 생기지 않아 결과가 비어 있다. 앱에서 (ㄴ)의 첫 행을 당연히 있는 것으로 알고 꺼내면 거기서 멈춘다.
:::

::: quiz 확인
지역마다 가장 먼저 가입한 회원의 이름을 보려고 아래 쿼리를 돌렸더니 1055 오류가 났다. 까닭은 무엇인가?

```sql
SELECT region, name, MIN(joined_on) AS first_joined
FROM member
GROUP BY region;
```

1. `MIN`은 숫자에만 쓸 수 있는데 `joined_on`은 날짜라서
2. 지역을 적지 않은 회원이 있으면 `region`으로 묶을 수 없어서
3. `ORDER BY`가 없어 누가 먼저 가입했는지 알 수 없어서
4. 한 지역에 회원이 여럿일 수 있어 이름이 하나로 정해지지 않아서

답: 4

전북 묶음에는 민지네 농장과 들꽃마을이 함께 있다. 결과는 한 행인데 이름이 둘이니 무엇을 적을지 정할 수 없다. `MIN(joined_on)`은 가장 이른 날짜를 구할 뿐, 그날 가입한 회원이 누구인지는 남기지 않는다.

`MIN`은 날짜와 글자에도 쓸 수 있고, NULL은 NULL끼리 한 묶음이 된다. `ORDER BY`는 결과의 순서를 정할 뿐 묶음에서 한 행을 골라 주지 않는다.
:::

## 다음 챕터

매출 칸을 채우려면 `orders`와 `order_item`을 나란히 놓아야 한다. [테이블 잇기: JOIN](/study/database/17-join)에서는 두 테이블의 행을 번호로 짝짓는 법을, 주문 목록에 회원의 이름을 붙이는 일부터 배운다.
