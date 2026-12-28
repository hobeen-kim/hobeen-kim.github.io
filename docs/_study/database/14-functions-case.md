---
title: "값을 다듬는 함수와 CASE"
description: "저장된 값을 사람이 읽기 좋은 모양으로 바꾼다. 글자를 잇고 자르고, 날짜를 더하고 빼고, CASE로 상태와 재고를 말로 바꾼다. MySQL과 PostgreSQL이 다르게 답하는 자리와 함수로 감싼 조건이 느린 까닭도 본다."
date: 2026-12-24
tags: [데이터베이스, SQL, 함수, CASE]
prev: /study/database/13-sort-limit
next: /study/database/15-dml
---

# 값을 다듬는 함수와 CASE

## 면접 질문

::: details Q1. (기본) CASE는 조건을 어떤 순서로 보고, ELSE를 빠뜨리면 어떻게 되는가?
위에서부터 하나씩 묻고, 처음으로 참이 된 `WHEN`의 값을 돌려주고 멈춘다. 그래서 `stock < 50`을 `stock = 0`보다 먼저 적으면 재고가 0인 상품도 거기서 걸려 "품절"이 되지 못한다. 좁은 조건을 위에 둔다. 맞는 조건이 하나도 없는데 `ELSE`가 없으면 NULL이 나온다. 새로 생긴 상태가 화면에 빈칸으로 보인다면 이것부터 의심한다.
:::

::: details Q2. (기본) CHAR_LENGTH와 LENGTH는 무엇이 다른가?
`CHAR_LENGTH`는 글자의 수를 센다. `LENGTH`는 MySQL에서는 바이트의 수를, PostgreSQL에서는 글자의 수를 센다. UTF-8에서 한글은 한 글자에 3바이트라 "민지네 농장"은 여섯 글자이고 16바이트다. 이름이 같은데 세는 것이 다르니, 쿼리를 옮기면 오류 없이 다른 값이 나온다. 바이트를 셀 때는 두 곳에서 뜻이 같은 `OCTET_LENGTH`를 쓴다.
:::

::: details Q3. (기본) 완료된 주문과 취소된 주문의 수를 쿼리 하나로 한 행에 뽑아 보라.
행마다 `CASE`로 1이나 0을 적고 `SUM`으로 더한다.

```sql
SELECT
  SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END) AS done,
  SUM(CASE WHEN status = 'canceled' THEN 1 ELSE 0 END) AS canceled
FROM orders;
```

`WHERE`로 거르면 한 번에 한 가지만 셀 수 있지만, 이렇게 쓰면 테이블을 한 번 읽어 여러 조건의 수를 함께 얻는다. 1 대신 금액이나 재고를 적으면 조건에 맞는 것만 더한 합계가 된다.
:::

::: details Q4. (심화) WHERE DATE(ordered_at) = '2026-12-08'은 왜 느려질 수 있고, 어떻게 고치는가?
인덱스에는 `ordered_at`의 값이 차례대로 적혀 있을 뿐, 함수를 씌운 결과는 적혀 있지 않다. 어디서부터 읽을지 찾을 수 없으니 행마다 함수를 셈해 본다. 주문 30만 건에서 재 보니 하루치 1,393건을 세려고 30만 행을 모두 읽었다.

컬럼은 그대로 두고 견주는 값을 범위로 바꾼다. `ordered_at >= '2026-12-08' AND ordered_at < '2026-12-09'`로 쓰면 그 하루치만 읽는다. 값 쪽으로 옮길 수 없는 조건이라면 식에 거는 인덱스를 생각한다.
:::

::: details Q5. (심화) MySQL에서 쓰던 쿼리를 PostgreSQL로 옮긴다. 함수에서 무엇을 먼저 살피는가?
이름이 같은데 답이 다른 것을 먼저 살핀다. `DATE_FORMAT`이나 `DATEDIFF`는 PostgreSQL에 없어서 돌리는 즉시 오류가 나니 놓칠 일이 없다. `LENGTH`, NULL이 낀 `CONCAT`, `||`, 정수끼리의 나눗셈은 오류 없이 다른 값을 낸다. `1200 / 72`는 MySQL에서 16.6667이고 PostgreSQL에서 16이다. 그래서 옮긴 쿼리가 도는지만 보지 않고 두 곳의 결과를 견주어 본다.
:::

::: info 학습 목표
- 글자를 잇고, 자르고, 바꾸는 함수를 골라 쓸 수 있다.
- 시각에 며칠을 더하거나 빼고, 날짜에서 필요한 부분만 남긴 글자를 만들 수 있다.
- `CASE`로 값을 말로 바꾸고, 여러 조건에 맞는 행의 수를 쿼리 하나로 셀 수 있다.
- 이름이 같은 함수가 MySQL과 PostgreSQL에서 다르게 답하는 자리를 짚을 수 있다.
- 컬럼을 함수로 감싼 조건이 느려지는 까닭을 설명하고 범위 조건으로 바꿔 쓸 수 있다.
:::

::: tip 시작하기 전에
날짜를 범위로 거르는 법은 [11장](/study/database/11-select-where)에, `COALESCE`와 NULL이 낀 셈은 [12장](/study/database/12-null)에 있다.
:::

민지가 주문 내역 화면을 사진으로 찍어 보냈다. 맨 위에 있는 주문의 `paid`라는 글자에 동그라미를 치고, 돈을 더 내라는 말이냐고 물었다. 화면에는 이렇게 나와 있었다.

| id | ordered_at | status |
|---:|---|---|
| 20418 | 2026-12-19 18:40:00 | paid |

개발자가 저장된 값을 그대로 찍어 둔 것이다. 값에는 잘못이 없다. 초까지 적은 시각은 줄을 세우고 셈하기에 좋고, `paid`는 짧은 데다 누가 적어도 한 가지로 적힌다. 저장하기 좋은 모양과 읽기 좋은 모양이 다를 뿐이다. 그러니 저장된 것은 그대로 두고 꺼낼 때 다듬으면 된다.

그 일을 하는 것이 함수다. 데이터베이스가 미리 만들어 둔 함수는 값을 받아 다른 값을 돌려준다. 12장에서 쓴 `COALESCE`도 함수였다. `SELECT` 뒤에 적으면 행마다 한 번씩 셈해서 보여 준다. 글자와 날짜를 다루는 함수부터 손에 익히고, 3절에서 민지의 화면을 고친다.

## 1. 글자 다루기

12장에서 만든 이름표에서는 지역을 모르는 바람골농장의 이름까지 사라졌다. `CONCAT`은 이을 토막 가운데 하나만 NULL이어도 NULL을 내놓기 때문이다. 그때는 `COALESCE`로 빈자리를 메웠지만, 지역과 이름 사이에 빈칸 하나를 끼워 잇는 일이라면 더 짧은 길이 있다.

```sql
SELECT id, CONCAT_WS(' ', region, name) AS label
FROM member
WHERE id >= 1044
ORDER BY id;
```

| id | label |
|---:|---|
| 1044 | 경남 햇살농협 |
| 1045 | 전북 들꽃마을 |
| 1046 | 바람골농장 |

`CONCAT_WS`는 첫 자리에 적은 글자를 토막 사이마다 끼운다. WS는 구분하는 글자와 함께(with separator)라는 뜻이다. NULL인 토막은 끼울 글자까지 함께 건너뛰므로, 바람골농장 앞에는 빈칸도 남지 않았다.

### 여섯 글자인데 칸을 넘었다

회원의 이름을 택배사의 프로그램에 올렸더니 두 곳이 거절됐다. 받는 사람 칸은 15바이트까지라는 것이다. [8장](/study/database/08-number-text-types)에서 `CHAR_LENGTH`로 글자를, `OCTET_LENGTH`로 바이트를 세어 보았다. 한글은 한 글자에 3바이트, 빈칸은 1바이트였다. 함수는 `WHERE`에도 쓸 수 있으니 15바이트를 넘는 이름만 골라 본다.

```sql
SELECT name, CHAR_LENGTH(name) AS chars, OCTET_LENGTH(name) AS bytes
FROM member
WHERE OCTET_LENGTH(name) > 15
ORDER BY id;
```

| name | chars | bytes |
|---|---:|---:|
| 민지네 농장 | 6 | 16 |
| 초록영농조합 | 6 | 18 |

두 이름 모두 앞의 다섯 글자만 남기면 칸에 들어간다. `LEFT(name, 5)`가 그렇게 자른다. 가운데를 떼어 낼 때는 `SUBSTRING(name, 5, 2)`처럼 시작하는 자리와 글자 수를 적는다. 자리는 0이 아니라 [1부터 세고](https://dev.mysql.com/doc/refman/8.4/en/string-functions.html) 빈칸도 한 자리를 차지하므로, 민지네 농장이라면 "농장"이 나온다. 이메일의 `@`처럼 자를 자리가 행마다 다르면 `POSITION('@' IN email)`로 몇 번째 글자인지 먼저 찾는다.

### 붙여 쓴 이름으로 찾기

배송 담당이 "민지네농장"으로 찾으면 그런 회원이 없다고 나온다며 찾아왔다. 저장된 이름에는 빈칸이 있으니 등호로는 맞지 않는다. `REPLACE`는 둘째 자리에 적은 글자를 찾아 모두 셋째 자리의 글자로 바꾼다. 빈칸을 빈 글자로 바꾸면 빈칸이 사라지니, 그렇게 바꾼 이름과 견주면 찾을 수 있다.

```sql
SELECT id, name
FROM member
WHERE REPLACE(name, ' ', '') = '민지네농장';
```

| id | name |
|---:|---|
| 1042 | 민지네 농장 |

결과의 이름에는 빈칸이 그대로 있다. 함수는 견주는 동안에만 값을 바꾸었고 저장된 이름은 건드리지 않았다. 다만 `WHERE`에서 컬럼을 함수로 감싸면 행이 많아졌을 때 비용이 든다. 얼마나 드는지는 5절에서 재 본다.

앞뒤에 붙은 빈칸만 떼려면 `TRIM`을, 영문을 모두 소문자나 대문자로 맞추려면 `LOWER`나 `UPPER`를 쓴다. 엑셀에서 옮겨 온 이름이나 사람이 손으로 친 이메일을 견줄 때 자주 만난다.

## 2. 숫자와 날짜

연말을 맞아 모종을 7퍼센트 싸게 팔기로 했다. 값에 0.93을 곱하니 1,116원, 744원처럼 끝자리가 어수선하다. 10원 단위로 맞추려고 `ROUND`를 썼다.

```sql
SELECT name, price, price * 0.93 AS exact, ROUND(price * 0.93, -1) AS sale
FROM product
WHERE kind = '모종'
ORDER BY id;
```

| name | price | exact | sale |
|---|---:|---:|---:|
| 토마토 모종 | 1200 | 1116.00 | 1120 |
| 고추 모종 | 1500 | 1395.00 | 1400 |
| 상추 모종 | 800 | 744.00 | 740 |
| 딸기 모종 | 2500 | 2325.00 | 2330 |

`ROUND`의 둘째 자리에는 소수점 아래를 몇 자리 남길지 적는다. 비워 두면 원 단위까지 남고, -1이면 거꾸로 일의 자리에서 반올림해 10원 단위가 된다. 그런데 깎아 준다면서 셋은 오히려 4원이나 5원씩 더 받게 됐다. 끝자리를 버리는 쪽이 낫다면 `FLOOR(price * 0.93 / 10) * 10`으로 적는다. `FLOOR`는 소수점 아래를 내리고 `CEIL`은 올린다.

8장에서 돈을 `DOUBLE`로 두지 말라고 한 까닭이 여기에도 하나 있다. `DECIMAL`의 2.5는 3으로 반올림되는데, `DOUBLE`의 2.5는 [2가 되기도 한다](https://dev.mysql.com/doc/refman/8.4/en/mathematical-functions.html). `DOUBLE`을 반올림할 때 꼭 절반인 수를 가까운 짝수로 보내는 컴퓨터가 많기 때문이다.

### 사흘 안에 보내기

모종은 살아 있어서 오래 두지 못한다. 결제를 받으면 사흘 안에 보내는 것이 가게의 약속이다. 오늘이 12월 21일이라면, 아직 보내지 않은 주문은 언제까지 보내야 하고 며칠이나 기다린 걸까?

```sql
SELECT id, ordered_at + INTERVAL 3 DAY AS due,
  DATEDIFF('2026-12-21', ordered_at) AS days
FROM orders
WHERE status = 'paid';
```

| id | due | days |
|---:|---|---:|
| 20418 | 2026-12-22 18:40:00 | 2 |

이틀이 지났고, 내일 저녁까지 보내면 약속을 지킨다. `INTERVAL 3 DAY`는 사흘이라는 길이다. `DAY` 자리에는 `HOUR`나 `MONTH`도 올 수 있고, 앞으로 가려면 더하고 뒤로 가려면 뺀다. `DATEDIFF`는 시각은 보지 않고 날짜만 빼서 며칠 차이인지 알려 준다. 앱에 넣을 쿼리라면 날짜를 박아 두지 않고 오늘을 뜻하는 `CURRENT_DATE`를 적는다. 여기서는 언제 따라 해도 같은 값이 나오도록 박아 두었다.

`INTERVAL` 없이 그냥 `ordered_at + 3`이라고 쓰면 안 된다. PostgreSQL은 시각에 수를 더할 수 없다며 막지만, MySQL은 오류도 없이 `20261219184003`을 내놓는다. 시각을 이어 붙여 하나의 큰 수로 읽고 3을 더한 것이다. 달을 더할 때도 알아 둘 것이 있다. 1월 31일의 한 달 뒤는 2월 31일이 아니라 그 달의 [마지막 날](https://dev.mysql.com/doc/refman/8.4/en/date-and-time-functions.html)인 28일이다.

### 달만 남기기

날짜를 어떤 모양으로 보여 줄지는 `DATE_FORMAT`이 정한다. 둘째 자리에 적은 글자에서 `%`가 붙은 것은 날짜의 조각으로 바뀌고 나머지는 그대로 남는다. `%c`는 달의 수, `%e`는 날의 수라서 `'%c월 %e일'`이라고 적으면 "12월 19일"이 나온다. 이 함수는 보기 좋게 다듬는 것 말고도 쓸모가 있다.

```sql
SELECT id, ordered_at, DATE_FORMAT(ordered_at, '%Y-%m') AS month
FROM orders
ORDER BY id DESC
LIMIT 4;
```

| id | ordered_at | month |
|---:|---|---|
| 20418 | 2026-12-19 18:40:00 | 2026-12 |
| 20417 | 2026-12-08 11:27:00 | 2026-12 |
| 20416 | 2026-11-27 15:33:00 | 2026-11 |
| 20415 | 2026-11-11 10:10:00 | 2026-11 |

날짜와 시각이 달라도 같은 달의 주문은 같은 글자가 된다. [16장](/study/database/16-aggregation)에서 달마다 주문을 셀 때 이 글자로 묶는다. 연도를 앞에 두고 달을 두 자리로 적었으니, 글자로 줄을 세워도 시간의 순서와 어긋나지 않는다. `EXTRACT(MONTH FROM ordered_at)`으로 달의 수만 뽑을 수도 있지만, 해가 바뀌면 올해 12월과 내년 12월이 한데 섞인다.

`%` 뒤의 글자는 대문자와 소문자의 뜻이 다르다. `%m`은 `%c`와 같은 달의 수를 09처럼 두 자리로 맞춘 것이고, `%M`은 달의 영어 이름이다. 분은 `%i`다. 시각을 `%H:%m`으로 찍으면 저녁 6시 40분에 들어온 주문이 `18:12`로 나온다. 12는 분이 아니라 12월이다. 그럴듯해 보여서 한참 뒤에야 알아채는 실수다.

## 3. 조건에 따라 다른 값: CASE

이제 민지가 동그라미 친 `paid`를 고칠 수 있다. 상태마다 보여 줄 말을 정해 두고, 행의 상태를 보아 고르게 하면 된다. 날짜는 2절에서 본 대로 달과 날만 남겼다.

```sql
SELECT DATE_FORMAT(ordered_at, '%c월 %e일') AS day,
  CASE status
    WHEN 'paid' THEN '결제됨'
    WHEN 'shipping' THEN '배송 중'
    WHEN 'done' THEN '완료'
    WHEN 'canceled' THEN '취소'
  END AS state
FROM orders
WHERE member_id = 1042
ORDER BY id DESC;
```

| day | state |
|---|---|
| 12월 19일 | 결제됨 |
| 10월 23일 | 완료 |
| 9월 2일 | 완료 |
| 7월 6일 | 완료 |

`CASE`는 뒤에 적은 `status`를 `WHEN`의 값과 위에서부터 견주어, 처음으로 같은 곳의 `THEN`을 돌려준다. 끝은 `END`로 닫는다. 이제 민지의 화면에는 이미 돈을 냈다는 말이 나온다. 저장된 값은 여전히 `paid`다.

맞는 `WHEN`이 하나도 없으면 NULL이 나온다. 나중에 환불이라는 상태가 생기면 그 주문만 빈칸으로 보일 것이다. `END` 앞에 `ELSE status`를 적어 두면 적어도 원래 값이 보인다.

### 위에서부터 묻고 멈춘다

상품 화면에는 재고를 수 대신 말로 보여 주기로 했다. 다른 가게에 몇 판이 남았는지까지 알려 줄 까닭은 없다. 0이면 품절, 50보다 적으면 곧 떨어짐, 나머지는 넉넉함이다. 이번에는 같은지가 아니라 많고 적음을 따져야 하니 `WHEN`마다 조건을 온전히 적는다.

```sql
SELECT name, stock,
  CASE
    WHEN stock = 0 THEN '품절'
    WHEN stock < 50 THEN '곧 떨어짐'
    ELSE '넉넉함'
  END AS state
FROM product
ORDER BY stock
LIMIT 4;
```

| name | stock | state |
|---|---:|---|
| 물뿌리개 | 0 | 품절 |
| 요소 비료 20kg | 35 | 곧 떨어짐 |
| 딸기 모종 | 40 | 곧 떨어짐 |
| 모종삽 | 80 | 넉넉함 |

![재고가 0, 35, 80인 상품이 조건을 위에서부터 만나 처음 참이 된 곳에서 멈추는 모습](/images/study-database/14-case-flow-light.png)
![재고가 0, 35, 80인 상품이 조건을 위에서부터 만나 처음 참이 된 곳에서 멈추는 모습](/images/study-database/14-case-flow-dark.png)

물뿌리개의 0은 50보다도 적으니 둘째 조건에도 맞는다. 하지만 첫 조건에서 이미 참이 되었으므로 그 아래는 묻지 않는다. 두 줄의 차례를 바꾸면 물뿌리개는 "곧 떨어짐"이 된다. 오류가 나지 않아 눈치채기도 어렵다. 그래서 좁은 조건을 위에 둔다.

`CASE status`처럼 값 하나를 견주는 모양을 단순 CASE, `WHEN`마다 조건을 적는 모양을 검색 CASE라고 부른다. 단순 CASE는 등호로 견주므로 `WHEN NULL`에는 아무것도 맞지 않는다. NULL은 NULL과도 같다고 하지 않는다고 12장에서 보았다. NULL을 가려내야 하면 검색 CASE에 `WHEN region IS NULL`이라고 적는다.

### 조건에 따라 세기

소라는 아침마다 여는 화면의 맨 위에 완료된 주문, 취소된 주문, 아직 진행 중인 주문이 몇 건인지 띄우고 싶었다. `WHERE`로 거르면 한 번에 한 가지만 셀 수 있어 쿼리를 세 번 보내야 한다. 행마다 `CASE`로 1이나 0을 적어 놓고 더하면 한 번에 끝난다.

```sql
SELECT
  SUM(CASE WHEN status = 'done' THEN 1 ELSE 0 END) AS done,
  SUM(CASE WHEN status = 'canceled' THEN 1 ELSE 0 END) AS canceled,
  SUM(CASE WHEN status IN ('paid', 'shipping') THEN 1 ELSE 0 END) AS active
FROM orders;
```

| done | canceled | active |
|---:|---:|---:|
| 10 | 1 | 2 |

![주문마다 CASE 셋이 1이나 0을 적고 SUM이 세로로 더해 10, 1, 2의 한 행이 되는 모습](/images/study-database/14-case-count-light.png)
![주문마다 CASE 셋이 1이나 0을 적고 SUM이 세로로 더해 10, 1, 2의 한 행이 되는 모습](/images/study-database/14-case-count-dark.png)

맨 위의 20418번은 `paid`라서 앞의 두 칸에는 0을, `active`에는 1을 적었다. 열세 행이 모두 이렇게 적고 나면 `SUM`이 칸마다 세로로 더한다. 지금까지 쓴 함수는 행 하나에서 값 하나를 냈지만, `SUM`은 여러 행에서 값 하나를 낸다. 그래서 결과가 한 행이다. 이런 함수는 16장에서 본격적으로 배운다.

## 4. DBMS마다 다른 이름

여기까지의 쿼리를 PostgreSQL에서 돌리면 날짜를 다룬 데서 걸린다. 달만 남기던 2절의 쿼리에는 이런 답이 온다.

```text
ERROR:  function date_format(timestamp without time zone, unknown) does not exist
```

같은 일을 하는 함수가 있기는 한데 이름이 다르다. 날짜를 다루는 함수가 특히 그렇다. 자주 쓰는 것만 짝을 지었다. `d` 자리에는 시각이, `s` 자리에는 글자가 든 컬럼이 온다.

| 하는 일 | MySQL | PostgreSQL |
|---|---|---|
| 달만 남긴 글자 | `DATE_FORMAT(d, '%Y-%m')` | `TO_CHAR(d, 'YYYY-MM')` |
| 사흘 뒤 | `d + INTERVAL 3 DAY` | `d + INTERVAL '3 days'` |
| 며칠 차이 | `DATEDIFF(a, b)` | `a::date - b::date` |
| 글자의 위치 | `LOCATE('@', s)` | `POSITION('@' IN s)` |
| 바이트의 수 | `LENGTH(s)` | `OCTET_LENGTH(s)` |
| NULL 대신 쓸 값 | `IFNULL(a, b)` | `COALESCE(a, b)` |

`::date`는 시각을 떼고 날짜로 바꾸라는 PostgreSQL의 표기다. 아래 세 줄은 PostgreSQL 쪽의 이름을 MySQL도 알아듣는다. 두 곳에서 다 도는 이름이 있으면 그쪽을 쓰는 편이 옮기기 쉽고, 1절에서 `POSITION`과 `OCTET_LENGTH`를 쓴 까닭도 이것이다. 민지의 화면에 쓴 `'%c월 %e일'`은 `TO_CHAR(ordered_at, 'FMMM월 FMDD일')`이 된다. `FM`은 앞자리의 0을 떼라는 뜻이다. `MM`이 달이고 `MI`가 분이라, `18:12`로 찍히는 실수는 `TO_CHAR`에서도 똑같이 난다.

### 이름이 같은데 답이 다르다

이름이 다르면 오류가 나니 그 자리에서 안다. 정말 조심할 것은 이름이 같은데 답이 다른 쪽이다.

| 식 | MySQL | PostgreSQL |
|---|---:|---:|
| `LENGTH('민지네 농장')` | 16 | 6 |
| `CONCAT('전북', NULL)` | NULL | 전북 |
| `'전북' \|\| '농장'` | 0 | 전북농장 |
| `1200 / 72` | 16.6667 | 16 |

`LENGTH`는 MySQL에서 바이트를, PostgreSQL에서 글자를 센다. `||`는 표준 SQL에서 글자를 잇는 기호인데, MySQL은 기본 설정에서 `OR`로 읽는다. 11장의 과제에서 보았듯 MySQL은 글자를 조건으로 읽으면 거짓으로 치므로, 거짓 `OR` 거짓이 되어 0이 나온다. 맨 아래는 72포기가 심긴 토마토 모종 한 판에서 한 포기가 얼마꼴인지 셈한 것이다. PostgreSQL은 정수끼리 나누면 소수점 아래를 버린다. 버리지 않으려면 한쪽을 `72.0`으로 적는다.

넷 다 오류가 나지 않으니, 옮긴 쿼리는 도는지만 보지 말고 두 곳의 결과를 나란히 견주어야 한다.

같은 MySQL이라도 판이 올라가며 달라지는 함수가 있다. 글자를 짧은 지문으로 바꾸는 `MD5`와 `SHA1`은 MySQL 8.4에서 그냥 쓸 수 있지만, 9.6부터는 [따로 떼어 낸 부품을 설치해야](https://dev.mysql.com/doc/relnotes/mysql/9.6/en/news-9-6-0.html) 한다. 판을 올리기 전에 쓰고 있는 함수부터 훑어보는 까닭이다.

## 5. 컬럼을 함수로 감싸면

1절에서는 `REPLACE`로 감싼 이름을 견주어 회원을 찾았다. 날짜로도 같은 일을 할 수 있다. 9장에서 본 `DATE`로 시각을 떼어 내면, 12월 8일의 주문은 `WHERE DATE(ordered_at) = '2026-12-08'`로 찾는다. 작은 가게에서 돌리면 20417번이 나온다. 맞는 답이고, 열세 행에서는 빠르고 느리고를 따질 일도 없다.

행이 많아져도 괜찮을까? 큰 가게의 최근 주문 30만 건을 옮겨 담고 `ordered_at`에 인덱스를 만들었다. 인덱스는 값을 차례대로 적어 두고 행의 자리를 붙여 놓은 찾아보기다([34장](/study/database/34-btree-index)). 그다음 12월 8일에 들어온 주문을 두 가지 조건으로 세었다. 답은 똑같이 1,393건인데 읽은 양이 달랐다.

| 조건 | 읽은 행 | 시간(밀리초) |
|---|---:|---:|
| `DATE(ordered_at)`이 12월 8일 | 300,000 | 18 |
| `ordered_at`이 8일 0시부터 9일 0시 앞까지 | 1,393 | 0.2 |

![함수로 감싼 조건은 30만 행을 모두 셈해 견주고, 범위 조건은 12월 8일의 자리로 바로 가서 1,393행만 읽는 모습](/images/study-database/14-wrap-range-light.png)
![함수로 감싼 조건은 30만 행을 모두 셈해 견주고, 범위 조건은 12월 8일의 자리로 바로 가서 1,393행만 읽는 모습](/images/study-database/14-wrap-range-dark.png)

청록으로 칠한 곳이 읽은 자리다. 찾아보기에는 `ordered_at`의 값이 이른 것부터 적혀 있다. 범위로 물으면 8일 0시의 자리를 찾아가 9일이 나올 때까지만 읽으면 된다. 그런데 `DATE(ordered_at)`을 셈한 결과는 찾아보기 어디에도 없다. 어느 것이 맞는지 알려면 30만 개를 하나씩 셈해 보아야 한다. 책 뒤의 찾아보기가 가나다순이라도 "병"으로 끝나는 낱말을 찾으려면 처음부터 끝까지 읽어야 하는 것과 같다.

그래서 컬럼은 그대로 두고 견주는 값 쪽을 고친다. 11장에서 쓴, 시작은 넣고 끝은 넣지 않는 조건이 바로 그 모양이다.

```sql
SELECT id, ordered_at
FROM orders
WHERE ordered_at >= '2026-12-08' AND ordered_at < '2026-12-09';
```

| id | ordered_at |
|---:|---|
| 20417 | 2026-12-08 11:27:00 |

`SELECT` 뒤에 쓰는 함수는 걱정하지 않아도 된다. 골라낸 행에만 셈하기 때문이다. 조심할 곳은 행을 고르는 `WHERE`다. `REPLACE`로 감싼 이름처럼 값 쪽으로 옮길 수 없는 조건이라면, 셈한 결과를 적어 두는 인덱스를 따로 만든다([38장](/study/database/38-other-indexes)). 인덱스를 못 쓰게 만드는 다른 조건은 [37장](/study/database/37-index-design)에서 모아 보고, 실제로 고치는 과정은 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)에 있다.

## 6. 직접 써 보기

쿼리를 치기 전에, 저장된 값과 보여 주고 싶은 값을 나란히 적어 보면 어떤 함수가 필요한지 드러난다.

### 이메일 가려서 보여 주기

상담 화면에는 회원의 이메일을 다 보여 주지 않는다. 앞의 두 글자만 남기고 `@` 앞을 `***`로 가려라. 이메일이 없으면 "이메일 없음"이라고 나와야 한다. 번호가 1044부터인 세 회원만 보여도 된다.

::: details 답 보기
```sql
SELECT name,
  CASE
    WHEN email IS NULL THEN '이메일 없음'
    ELSE CONCAT(LEFT(email, 2), '***', SUBSTRING(email, POSITION('@' IN email)))
  END AS masked
FROM member
WHERE id >= 1044
ORDER BY id;
```

| name | masked |
|---|---|
| 햇살농협 | bu***@sunny-coop.example |
| 들꽃마을 | 이메일 없음 |
| 바람골농장 | wi***@customer.example |

`SUBSTRING`에 글자 수를 적지 않으면 그 자리부터 끝까지 가져온다. `COALESCE(CONCAT(…), '이메일 없음')`으로 줄여 쓰면 MySQL에서는 결과가 같다. PostgreSQL의 `CONCAT`은 NULL을 건너뛰므로 들꽃마을이 `***`로 나온다.
:::

### 급한 주문부터 줄 세우기

배송 담당의 화면에는 결제된 주문이 맨 위에, 배송 중인 주문이 그다음에 와야 한다. 나머지는 그 뒤에 번호 순서로 선다. 맨 위의 네 건을 보여라.

::: details 답 보기
```sql
SELECT id, status
FROM orders
ORDER BY
  CASE status
    WHEN 'paid' THEN 1
    WHEN 'shipping' THEN 2
    ELSE 3
  END, id
LIMIT 4;
```

| id | status |
|---:|---|
| 20418 | paid |
| 20417 | shipping |
| 20406 | done |
| 20407 | done |

`CASE`는 값이 올 수 있는 자리면 어디든 쓸 수 있다. 상태마다 급한 정도를 수로 매겨 그 수로 세운 것이다. `ORDER BY status`라고만 쓰면 알파벳순이 되어 취소된 20409번이 맨 위에 온다.
:::

### 종류별 재고를 한 행에

모종, 비료, 도구의 재고가 저마다 모두 얼마인지 한 행 세 칸으로 보여라. 칸의 이름은 `seedling`, `fertilizer`, `tool`로 한다.

::: details 답 보기
```sql
SELECT
  SUM(CASE WHEN kind = '모종' THEN stock ELSE 0 END) AS seedling,
  SUM(CASE WHEN kind = '비료' THEN stock ELSE 0 END) AS fertilizer,
  SUM(CASE WHEN kind = '도구' THEN stock ELSE 0 END) AS tool
FROM product;
```

| seedling | fertilizer | tool |
|---:|---:|---:|
| 1470 | 155 | 80 |

3절에서는 1을 적어 행의 수를 셌고, 여기서는 `stock`을 적어 재고를 더했다. 1을 그대로 두면 재고가 아니라 상품의 가짓수인 4, 2, 2가 나온다.
:::

::: tip 핵심 정리
- 함수는 꺼내 보일 때만 값을 바꾼다. 저장된 값은 그대로다.
- 글자는 `CONCAT_WS`로 잇고, `LEFT`와 `SUBSTRING`으로 자르고, `REPLACE`로 바꾼다. 자리는 1부터 센다.
- 날짜에는 `INTERVAL`을 붙여 더하고 뺀다. `'%Y-%m'`으로 달만 남긴 글자는 달마다 묶어 셀 때 쓴다.
- `CASE`는 위에서부터 묻고 처음 참이 된 곳에서 멈춘다. 좁은 조건을 위에 두고, 맞는 것이 없을 때를 `ELSE`로 정한다.
- 이름이 같은 함수도 MySQL과 PostgreSQL에서 답이 다를 수 있다. `LENGTH`, `CONCAT`, `||`, 정수 나눗셈을 먼저 살핀다.
- `WHERE`에서 컬럼을 함수로 감싸면 인덱스로 자리를 찾지 못한다. 컬럼은 그대로 두고 견주는 값을 범위로 바꾼다.
:::

## 문제로 확인하기

::: quiz 확인
12월 30일 밤 11시 50분에 결제된 주문이 있다. 1월 1일 0시 10분에 며칠이 지났는지 세려고 아래 쿼리를 돌렸다. 답은 얼마인가?

```sql
SELECT DATEDIFF('2027-01-01 00:10:00', '2026-12-30 23:50:00');
```

답: 2 | 2일 | 이틀

`DATEDIFF`는 시각을 보지 않고 날짜만 뺀다. 12월 30일에서 1월 1일까지는 이틀이다.

1이라고 답했다면 실제로 흐른 시간인 24시간 20분으로 셈한 것이다. 사흘 안에 보낸다는 약속을 시각까지 지켜야 한다면 날짜의 차이 대신 `ordered_at + INTERVAL 3 DAY`와 지금 시각을 견준다.
:::

::: quiz 확인
상품 여덟 가지 가운데 5,000원이 넘는 것은 요소 비료(12,000원)와 물뿌리개(8,500원)다. 다음 쿼리에서 `level`이 "비쌈"으로 나오는 상품은 몇 가지인가?

```sql
SELECT name,
  CASE
    WHEN price >= 1000 THEN '보통'
    WHEN price >= 5000 THEN '비쌈'
    ELSE '쌈'
  END AS level
FROM product;
```

답: 0 | 0가지 | 0개 | 없다 | 없음 | 하나도 없다

5,000원이 넘는 상품은 1,000원도 넘는다. 두 상품 모두 첫 조건에서 "보통"으로 정해지고, 둘째 조건까지 내려가지 않는다.

둘을 "비쌈"으로 만들려면 `price >= 5000`을 위에 둔다. 좁은 조건이 먼저 와야 한다.
:::

::: quiz 확인
`ordered_at`에 인덱스가 있는 큰 테이블에서 2026년 9월에 들어온 주문을 찾는다. 빠지는 주문이 없으면서 인덱스로 9월의 자리만 읽을 수 있는 조건은 무엇인가?

1. `EXTRACT(MONTH FROM ordered_at) = 9`
2. `ordered_at BETWEEN '2026-09-01' AND '2026-09-30'`
3. `DATE_FORMAT(ordered_at, '%Y-%m') = '2026-09'`
4. `ordered_at >= '2026-09-01' AND ordered_at < '2026-10-01'`

답: 4

컬럼을 그대로 두었으니 인덱스에서 9월 1일 0시의 자리를 바로 찾고, 10월이 나오면 멈춘다. 끝을 다음 달 1일의 앞으로 잡아 30일의 주문도 모두 들어온다.

2번도 인덱스는 쓰지만 끝이 30일 0시라서 그날 낮에 들어온 주문이 빠진다. 1번과 3번은 컬럼을 함수로 감싸 모든 행을 셈하게 하고, 1번은 다른 해의 9월까지 섞는다.
:::

## 다음 챕터

[넣고, 고치고, 지우기: DML](/study/database/15-dml)에서는 읽기만 하던 데이터베이스에 행을 넣고, 저장된 값을 고치고, 지운다.
