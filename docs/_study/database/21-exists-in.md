---
title: "EXISTS와 IN, 그리고 NOT IN의 함정"
description: "주문하지 않은 회원, 팔리지 않은 상품, 직원이 없는 부서를 찾는다. 모양이 같은 쿼리 셋 가운데 하나만 0행을 내놓은 까닭을 NULL에서 찾고, 없는 것을 찾는 네 가지 방법을 답과 빠르기로 견준다."
date: 2026-12-24
tags: [데이터베이스, SQL, 서브쿼리, EXISTS, NULL]
prev: /study/database/20-subquery
next: /study/database/22-cte-recursive
---

# EXISTS와 IN, 그리고 NOT IN의 함정

## 면접 질문

::: details Q1. (기본) `IN`과 `EXISTS`는 무엇이 다른가?
`IN`은 값이 목록에 있는지 견주고, `EXISTS`는 조건에 맞는 행이 하나라도 있는지만 본다. 컬럼 하나가 같은지만 보면 되는 물음에서는 답이 같고, 지금의 MySQL과 PostgreSQL은 둘을 같은 방법으로 실행한다. 여러 컬럼을 함께 보거나 크고 작음을 따져야 하면 `EXISTS`로 쓰는 편이 자연스럽다. 앞에 `NOT`이 붙으면 답도 달라질 수 있다. `NOT IN`은 목록에 NULL이 있으면 0행이 되지만 `NOT EXISTS`는 그렇지 않다.
:::

::: details Q2. (기본) 세미 조인이란 무엇이고, JOIN에 `DISTINCT`를 붙인 것과 무엇이 다른가?
저쪽에 짝이 있는지만 보고 이쪽 행을 한 번씩만 남기는 조인이다. `EXISTS`와 `IN`이 이 일을 한다. 주문한 적이 있는 회원을 JOIN으로 찾으면 주문의 수만큼 행이 늘고, `DISTINCT`로 도로 지워야 한다. 세미 조인은 짝을 하나 찾으면 그 회원은 끝이라 처음부터 늘지 않는다. 하는 일이 적고, 있는지만 묻는다는 뜻도 쿼리에 드러난다.
:::

::: details Q3. (기본) `NOT IN`의 서브쿼리 결과에 NULL이 섞이면 어떻게 되고, 왜 그런가?
언제나 0행이 된다. `x NOT IN (1, 2, NULL)`은 `x <> 1 AND x <> 2 AND x <> NULL`과 같다. NULL은 모르는 값이라 마지막 비교의 답이 모름이고, 하나라도 모름이면 `AND` 전체가 참이 될 수 없다. `WHERE`는 참인 행만 남기므로 아무것도 남지 않는다.

오류가 나지 않아 알아채기 어렵다. `NOT EXISTS`로 바꾸거나, 서브쿼리에서 `IS NOT NULL`로 NULL을 걸러 낸다.
:::

::: details Q4. (기본) 한 번도 주문하지 않은 회원을 찾는 방법을 아는 대로 말하고, 하나를 골라 보라.
`NOT EXISTS`, `LEFT JOIN` 뒤의 `IS NULL`, `EXCEPT`, `NOT IN`의 네 가지다. 하나를 고르면 `NOT EXISTS`다. 물음을 그대로 옮긴 모양이고, NULL이 섞여도 답이 맞고, MySQL과 PostgreSQL 모두 빠르게 실행한다. `LEFT JOIN`도 답은 맞지만 이은 다음 빈칸을 고른다는 뜻을 한 번 더 풀어야 한다. `EXCEPT`는 견준 컬럼만 남아 이름을 보려면 다시 찾아야 한다. `NOT IN`에는 NULL 함정이 있다.
:::

::: details Q5. (심화) 서브쿼리의 결과가 작으면 `IN`, 크면 `EXISTS`가 빠르다고 한다. 맞는 말인가?
지금은 아니다. 데이터베이스가 쿼리를 적힌 모양대로 돌리던 때의 말이다. MySQL 8.4와 PostgreSQL 18에서 같은 물음을 두 가지로 적고 실행 계획을 뽑아 보면 똑같은 세미 조인이 나온다.

빠르기를 걱정할 것은 `NOT IN`이다. PostgreSQL 18은 `NOT IN`을 안티 조인으로 바꾸지 않아서, 목록이 크면 바깥 행마다 목록을 처음부터 훑는다. 회원 30만 명과 주문 100만 건으로 재 보니 `NOT EXISTS`는 0.1초였고 `NOT IN`은 20초가 지나도 끝나지 않았다.
:::

::: info 학습 목표
- `EXISTS`로 짝이 있는지만 묻는 쿼리를 쓰고, JOIN과 결과의 행 수가 다른 까닭을 설명할 수 있다.
- 없는 것을 찾는 네 가지 방법을 쓰고 그 가운데 하나를 까닭과 함께 고를 수 있다.
- 목록에 NULL이 있을 때 `NOT IN`이 0행이 되는 과정을 한 단계씩 풀어 쓸 수 있다.
- 컬럼에 NULL이 들어갈 수 있는지 보고 `NOT IN`이 위험한 자리를 찾아낼 수 있다.
:::

::: tip 시작하기 전에
NULL과 견준 답이 모름이 되는 까닭은 [12장](/study/database/12-null)에, 바깥 행을 들여다보는 상관 서브쿼리는 [20장](/study/database/20-subquery)에 있다.
:::

해가 바뀌기 전에 소라는 쓰이지 않는 것들을 찾아 두기로 했다. 아직 주문하지 않은 회원, 한 번도 팔리지 않은 상품, 그리고 직원이 없는 부서다. 목록에 있는지를 묻는 `IN`은 20장에서 배웠으니, 앞에 `NOT`만 붙이면 없는 것도 찾을 수 있을 것 같았다.

```sql
SELECT name
FROM member
WHERE id NOT IN (
  SELECT member_id
  FROM orders
);
```

| name |
|---|
| 들꽃마을 |

`orders`에 번호가 없는 회원은 들꽃마을뿐이다. 17장에서 `LEFT JOIN`으로 찾은 답과 같다. 상품도 같은 모양으로 `order_item`에 없는 번호를 찾으니 물뿌리개가 나왔다. 마지막은 부서였다.

```sql
SELECT name
FROM dept
WHERE id NOT IN (
  SELECT dept_id
  FROM staff
);
```

결과는 0행이었다. 그럴 리가 없다. 조직도를 고칠 때 기획 부서에 아직 직원이 없다는 것을 분명히 보았다. 오류도 경고도 없이 답만 틀린 것이다. 세 쿼리는 테이블과 컬럼의 이름만 다를 뿐 모양이 똑같은데, 무엇이 달랐을까?

## 1. 있는지만 묻기: EXISTS

없는 것을 찾는 일은 있는지를 묻고 그 답을 뒤집는 일이다. 그러니 있는지를 묻는 법부터 제대로 알아 두자. 한 번이라도 주문한 적이 있는 회원을 찾는다고 하자. `IN`으로도 되지만, SQL에는 이런 물음에만 쓰는 말이 따로 있다.

```sql
SELECT m.name
FROM member m
WHERE EXISTS (
  SELECT 1
  FROM orders o
  WHERE o.member_id = m.id
);
```

| name |
|---|
| 언덕농원 |
| 민지네 농장 |
| 초록영농조합 |
| 햇살농협 |
| 바람골농장 |

`EXISTS`는 뒤따르는 서브쿼리가 한 행이라도 돌려주면 참이고, 하나도 돌려주지 않으면 거짓이다. 괄호 안에서 `m.id`를 쓰고 있으니 20장에서 본 상관 서브쿼리다. 바깥에서 회원을 한 명씩 들고, 그 회원의 주문이 있는지 찾아본다.

![회원마다 주문을 찾다가 첫 짝에서 멈추고, 짝이 있는 다섯 회원만 한 행씩 남는 모습](/images/study-database/21-semi-join-light.png)
![회원마다 주문을 찾다가 첫 짝에서 멈추고, 짝이 있는 다섯 회원만 한 행씩 남는 모습](/images/study-database/21-semi-join-dark.png)

2번의 민지네 농장은 주문이 네 건이지만 첫 건을 찾은 순간 답이 정해진다. 점선으로 그린 나머지 세 건은 [볼 필요가 없고](https://www.postgresql.org/docs/18/functions-subquery.html#FUNCTIONS-SUBQUERY-EXISTS), 민지네 농장은 결과에 한 번만 나온다. 5번의 들꽃마을은 찾아도 없으니 빠진다.

회원과 주문을 JOIN했다면 짝마다 한 행이라 열세 행이 나왔을 것이다. `EXISTS`는 짝을 이어 붙이지 않고 짝이 있는지만 보아 회원을 한 번씩만 남긴다. 이렇게 짝을 찾기는 하되 이쪽 행만 남기는 것을 **세미 조인**(Semi Join)이라고 한다. 절반만 잇는다는 뜻이다. MySQL과 PostgreSQL에 `SEMI JOIN`이라고 적는 문법은 없고, `EXISTS`와 `IN`이 이 일을 한다.

`SELECT 1`의 1에는 뜻이 없다. `EXISTS`는 행이 있는지만 보고 그 안의 값은 보지 않으므로, `SELECT *`로 쓰든 `SELECT NULL`로 쓰든 답이 같다. 값을 쓰지 않는다고 읽는 사람에게 알리려고 1을 적는 것이 관례다.

### IN으로는 묻기 어려운 것

회원 번호 하나만 맞추면 되는 물음에서는 `IN`으로 쓰든 `EXISTS`로 쓰든 답이 같다. 차이는 견줄 것이 늘어날 때 드러난다. 준호가 카탈로그에서 값이 오른 상품에 표시를 하고 싶다고 했다. 19장의 과제에서 `EXCEPT`로 찾은 것은 값이 달라진 상품이었는데, 이번에는 오른 것만 골라야 한다. 지금 값보다 싸게 팔린 적이 있으면 오른 것이다.

```sql
SELECT p.name, p.price
FROM product p
WHERE EXISTS (
  SELECT 1
  FROM order_item i
  WHERE i.product_id = p.id
    AND i.price < p.price
);
```

| name | price |
|---|---:|
| 토마토 모종 | 1200 |

초록영농조합이 7월에 1,100원을 주고 산 토마토 모종이 걸렸다. `IN`이 맞추어 주는 것은 목록의 값과 같은지뿐인데, 여기서는 상품이 같은지와 그때의 값이 더 낮은지를 함께 보아야 한다. `EXISTS`의 괄호 안에는 `WHERE`에 적을 수 있는 조건을 무엇이든 적을 수 있다. 그래서 바깥과 견줄 조건이 여럿이거나 크고 작음을 따져야 하면 `EXISTS`가 자연스럽다.

## 2. 없는 것 찾기

이제 뒤집는다. `EXISTS` 앞에 `NOT`을 붙이면 짝이 하나도 없는 행만 남는다. 주문이 하나도 없는 회원을 찾는 쿼리는 이렇게 된다.

```sql
SELECT m.name
FROM member m
WHERE NOT EXISTS (
  SELECT 1
  FROM orders o
  WHERE o.member_id = m.id
);
```

| name |
|---|
| 들꽃마을 |

이로써 없는 것을 찾는 방법이 넷으로 늘었다. 17장의 `LEFT JOIN`, 19장의 `EXCEPT`, 처음에 쓴 `NOT IN`, 그리고 `NOT EXISTS`다. 한 번도 팔리지 않은 상품을 네 가지로 찾아 나란히 놓아 보자.

::: tabs

@tab NOT EXISTS
```sql
SELECT p.id
FROM product p
WHERE NOT EXISTS (
  SELECT 1
  FROM order_item i
  WHERE i.product_id = p.id
);
```

@tab LEFT JOIN
```sql
SELECT p.id
FROM product p
LEFT JOIN order_item i ON i.product_id = p.id
WHERE i.order_id IS NULL;
```

@tab EXCEPT
```sql
SELECT id
FROM product
EXCEPT
SELECT product_id
FROM order_item;
```

@tab NOT IN
```sql
SELECT id
FROM product
WHERE id NOT IN (
  SELECT product_id
  FROM order_item
);
```

:::

네 쿼리 모두 물뿌리개의 번호인 8을 돌려준다. 답은 같아도 묻는 방식은 저마다 다르다. `NOT EXISTS`는 상품을 하나씩 들고 짝이 없는지 묻는다. `LEFT JOIN`은 일단 이어 붙인 다음, 짝이 없어 빈칸이 된 행을 고른다. `EXCEPT`는 상품 번호 전체에서 팔린 번호를 뺀다. `NOT IN`은 팔린 번호를 목록으로 모으고 거기에 없는 번호를 남긴다.

| 방법 | 보여 줄 수 있는 컬럼 | 목록에 NULL이 섞이면 |
|---|---|---|
| `NOT EXISTS` | 상품의 모든 컬럼 | 답이 맞다 |
| `LEFT JOIN`과 `IS NULL` | 상품의 모든 컬럼 | 답이 맞다 |
| `EXCEPT` | 견준 컬럼만 | 답이 맞다 |
| `NOT IN` | 상품의 모든 컬럼 | 0행이 된다 |

넷 가운데 먼저 떠올릴 것은 `NOT EXISTS`다. 물음을 그대로 옮긴 모양이라 읽기 쉽고, 마지막 칸의 함정도 없다. `LEFT JOIN`도 답은 맞지만, 이어 붙인 다음 `IS NULL`로 거른다는 뜻을 한 번 더 풀어야 한다. 검사할 컬럼을 잘못 고르면 짝이 있는 행까지 섞이기도 한다. `EXCEPT`는 두 목록을 통째로 견줄 때 가장 짧지만, 견준 컬럼만 남으므로 이름까지 보려면 그 번호로 상품을 다시 찾아야 한다.

표의 마지막 줄이 부서에서 0행을 낸 쿼리다. NULL이 무슨 일을 했기에 그렇게 되었을까?

## 3. NULL 하나에 결과가 사라진다

괄호 안만 떼어 돌려 보면 실마리가 나온다. 직원 여덟 명의 `dept_id`는 차례대로 NULL, 1, 2, 1, 2, 3, 3, 2다. 맨 앞의 NULL은 대표 유진의 것이다. 어느 부서에도 속하지 않아 비워 두었다.

겹친 값을 빼면 목록은 NULL, 1, 2, 3이고 기획의 번호는 4다. `4 NOT IN (NULL, 1, 2, 3)`은 4가 목록의 어느 것과도 같지 않은지를 묻는다. 하나씩 견주는 식으로 풀어 쓰면 이런 뜻이다.

```text
4 <> NULL AND 4 <> 1 AND 4 <> 2 AND 4 <> 3
```

![4 NOT IN은 4 <> NULL이 모름이라 기획이 빠지고, NOT EXISTS는 짝이 없어 기획이 남는 과정](/images/study-database/21-not-in-null-light.png)
![4 NOT IN은 4 <> NULL이 모름이라 기획이 빠지고, NOT EXISTS는 짝이 없어 기획이 남는 과정](/images/study-database/21-not-in-null-dark.png)

그림의 위쪽이 이 식이다. 뒤의 셋은 참이고, 걸리는 것은 맨 앞이다. 12장에서 보았듯 NULL은 모르는 값이라 4와 같다고도 다르다고도 할 수 없다. 그래서 답은 모름이다. `AND`는 모두 참이어야 참이 되니, 셋이 참이어도 하나가 모름이면 전체가 모름이다. `WHERE`는 참인 행만 남기므로 기획은 여기서 빠졌다.

사람의 말로 옮기면 이런 대화가 된다. "기획에는 아무도 없죠?" "유진이 어느 부서인지 몰라요. 기획일지도 모르니 없다고는 못 하겠어요." 소라는 부서가 없다는 뜻으로 비워 두었는데, 데이터베이스는 그 빈칸을 모른다는 뜻으로 읽은 것이다.

다른 부서도 남지 못하기는 마찬가지다. 운영은 1번이라 `1 <> 1`이 거짓이고, 하나가 거짓이면 전체가 거짓이다. 목록에 있는 번호는 거짓이 되고 없는 번호는 모름이 되니, 참이 되는 부서가 하나도 없다. 목록에 NULL이 하나만 섞여도 `NOT IN`은 [어떤 행도 남기지 못한다](https://www.postgresql.org/docs/18/functions-subquery.html#FUNCTIONS-SUBQUERY-NOTIN).

앞의 두 쿼리가 무사했던 까닭도 여기에 있다. `orders.member_id`와 `order_item.product_id`는 비워 둘 수 없는 컬럼이라 목록에 NULL이 들어올 길이 없다. `staff.dept_id`는 비워 둘 수 있다. 세 쿼리를 가른 것은 쿼리의 모양이 아니라 컬럼에 걸린 약속이었다.

그러면 `IN`은 왜 괜찮을까? 사실 `IN`에서도 같은 일이 일어난다. `4 IN (NULL, 1, 2, 3)`의 답도 모름이다. 그런데 목록에 없는 번호는 거짓이어도 빠지고 모름이어도 빠진다. `IN`에서는 빠져야 할 행이 빠졌으니 티가 나지 않고, `NOT IN`에서는 남아야 할 행이 빠졌으니 답이 틀린다.

### 고치는 방법

`NOT EXISTS`로 쓰면 이런 일이 생기지 않는다.

```sql
SELECT d.name
FROM dept d
WHERE NOT EXISTS (
  SELECT 1
  FROM staff s
  WHERE s.dept_id = d.id
);
```

| name |
|---|
| 기획 |

그림의 아래쪽이 이 쿼리다. 기획을 들고 직원을 하나씩 대어 볼 때, 유진의 행에서는 `NULL = 4`를 묻게 된다. 답은 이번에도 모름이다. 하지만 모름은 참이 아니니 유진은 짝이 되지 않고 지나갈 뿐이다. 여덟 행을 모두 지나도 짝이 없으면 없다고 답한다. `EXISTS`는 찾은 행이 있는지만 보므로 답이 참 아니면 거짓이고, 모름이 끼어들 자리가 없다.

`NOT IN`을 그대로 쓰려면 목록에서 NULL을 걸러 낸다. 괄호 안에 `WHERE dept_id IS NOT NULL`을 더하면 기획이 나온다. 다만 이 한 줄은 잊기 쉽고, 잊어도 아무도 알려 주지 않는다. 지금 NULL이 없다고 안심할 수도 없다. 비워 둘 수 있는 컬럼이라면 언젠가 빈칸이 하나 들어오고, 잘 돌던 쿼리가 그날부터 0행을 내놓는다.

NULL이 목록이 아니라 견주는 쪽에 있을 때도 `NOT IN`과 `NOT EXISTS`는 답이 다르다. `dept`에서 짝을 찾을 수 없는 직원을 찾는다고 하자. `dept_id NOT IN (SELECT id FROM dept)`로 쓰면 0행이고, `NOT EXISTS`로 쓰면 유진이 나온다. 앞의 것은 12장에서처럼 유진의 부서를 모르니 답을 미루었고, 뒤의 것은 짝이 되는 부서를 찾지 못했으니 없다고 답했다. 어느 쪽이 맞는지는 물음에 달렸다. 부서를 비워 둔 직원까지 챙기려면 `NOT EXISTS`가 맞고, 없는 부서의 번호를 잘못 적은 직원만 찾으려면 `NOT IN`의 0행이 맞다.

## 4. 어느 것이 빠른가

`IN`과 `EXISTS` 가운데 무엇이 빠르냐는 물음은 면접에도 자주 나온다. 예전에는 서브쿼리의 결과가 작으면 `IN`, 크면 `EXISTS`라고 외웠다. 지금도 그런지 회원이 30만 명, 주문이 100만 건인 `shop_big`에서 재 보았다. 한 번이라도 주문한 회원 270,255명을 세는 데 MySQL은 어느 쪽으로 쓰든 0.7초, PostgreSQL은 어느 쪽으로 쓰든 0.1초가 걸렸다.

우연히 같은 것이 아니다. 데이터베이스는 쿼리를 적힌 모양대로 돌리지 않는다. 같은 답을 내는 여러 방법 가운데 빠를 듯한 것으로 실행 계획을 세우고, 그 계획대로 돈다. 계획을 세우는 부품을 옵티마이저(optimizer)라고 하고, 자세한 것은 [40장](/study/database/40-optimizer)에서 배운다. 두 쿼리의 실행 계획을 뽑아 보니 MySQL에서도 PostgreSQL에서도 테이블의 별칭만 빼고 똑같았다. `IN`으로 적든 `EXISTS`로 적든 옵티마이저는 둘 다 1절의 세미 조인이라는 것을 알아본다. MySQL이 `EXISTS`까지 이렇게 다룬 것은 [8.0.16부터](https://dev.mysql.com/doc/refman/8.0/en/semijoins.html)라서, 그 전에 배운 말이 아직 돌아다닌다.

### 하나만 끝나지 않았다

없는 것을 찾는 네 가지는 어떨까. 한 번도 주문하지 않은 회원 29,745명을 세어 보니 하나가 달랐다.

| 방법 | MySQL 8.4(초) | PostgreSQL 18(초) |
|---|---:|---:|
| `NOT EXISTS` | 0.7 | 0.1 |
| `LEFT JOIN`과 `IS NULL` | 0.2 | 0.1 |
| `EXCEPT` | 0.3 | 0.3 |
| `NOT IN` | 0.8 | 20 넘음 |

PostgreSQL의 `NOT IN`은 20초를 기다려도 끝나지 않아 멈춰 세웠다. 회원을 100명만 골라 돌려 보니 3초쯤 걸렸다. 30만 명이면 두 시간이 넘을 셈이다.

![회원마다 주문의 번호를 처음부터 훑는 방법과, 번호를 한 번 모아 두고 회원마다 한 번씩 대어 보는 방법](/images/study-database/21-scan-vs-lookup-light.png)
![회원마다 주문의 번호를 처음부터 훑는 방법과, 번호를 한 번 모아 두고 회원마다 한 번씩 대어 보는 방법](/images/study-database/21-scan-vs-lookup-dark.png)

왼쪽이 그때 벌어진 일이다. 회원을 한 명 들 때마다 주문 100만 건의 번호를 앞에서부터 대어 보고, 주문이 없는 회원이면 끝까지 간다. 오른쪽은 MySQL이 `NOT EXISTS`와 `NOT IN`에 똑같이 고른 방법이다. 1번에서 주문을 한 번 읽어 회원 번호를 모아 두고, 2번에서 회원마다 거기에 있는지 한 번씩만 본다. PostgreSQL의 `NOT EXISTS`도 두 테이블을 한 번씩만 읽는다. 이렇게 짝이 없는 행만 남기는 것을, 세미 조인의 반대라는 뜻으로 **안티 조인**(Anti Join)이라고 한다.

PostgreSQL은 왜 `NOT IN`만 안티 조인으로 바꾸지 않았을까? 까닭은 3절에 있다. `NOT IN`은 목록에 NULL이 하나라도 있으면 0행을 내야 하는데, 안티 조인은 짝이 없으면 그냥 남긴다. 함부로 바꾸면 답이 달라질 수 있다. MySQL은 견주는 두 컬럼이 [모두 비워 둘 수 없는 것을 보고](https://dev.mysql.com/doc/refman/8.4/en/semijoins-antijoins.html) 바꾸었다. PostgreSQL 18은 그런 확인을 하지 않는다. 목록이 작을 때는 그래도 번호를 모아 두고 금방 끝내지만, 100만 개는 쿼리 하나에 허락된 메모리를 넘는다고 보고 처음부터 훑는 길로 갔다. PostgreSQL 19부터는 NULL이 없다는 것이 확인되면 [안티 조인으로 바꾼다](https://www.postgresql.org/docs/release/19.0/).

MySQL에서 `LEFT JOIN`이 가장 빨랐다는 것까지 외울 필요는 없다. `shop_big`은 그대로 두고, 주문 30만 건만 담은 테이블을 따로 만들어 회원 번호에 [인덱스](/study/database/34-btree-index)를 걸어 보았다. 이번에는 `NOT EXISTS`와 `LEFT JOIN`과 `NOT IN`이 모두 0.12초 안팎으로 차이가 사라졌다. 어느 방법이 앞서는지는 이렇게 데이터의 양과 인덱스에 따라 달라진다. 기억할 것은 `NOT EXISTS`로 쓰면 NULL이 섞여도 답이 맞고, 두 데이터베이스가 모두 안티 조인으로 돌린다는 점이다. 그래도 느리다 싶으면 그때 실행 계획을 뽑아 본다. 읽는 법은 [41장](/study/database/41-explain)에서 배우고, `NOT IN`처럼 적은 모양 탓에 느려지는 조건은 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)에 모아 두었다.

## 5. 직접 써 보기

괄호 안에 바깥과 잇는 조건이 있는지부터 보고 돌린다.

### 한 번에 100판 이상 산 회원

준호가 많이 사는 회원에게 봄 물량을 미리 물어보려고 한다. 한 상품을 한 번에 100판 이상 산 적이 있는 회원의 이름을 한 번씩만 보여라.

::: details 답 보기
```sql
SELECT m.name
FROM member m
WHERE EXISTS (
  SELECT 1
  FROM orders o
  JOIN order_item i ON i.order_id = o.id
  WHERE o.member_id = m.id
    AND i.qty >= 100
)
ORDER BY m.id;
```

| name |
|---|
| 민지네 농장 |
| 초록영농조합 |
| 햇살농협 |

서브쿼리 안에서도 JOIN을 쓸 수 있다. 바깥에서 세 테이블을 바로 이었다면 그런 적이 있는 횟수만큼 이름이 되풀이되어 일곱 행이 나온다.
:::

### 10월부터 팔리지 않은 상품

봄에 덜 들일 상품을 고르려고 한다. 2026년 10월 1일부터 한 번도 팔리지 않은 상품의 이름을 보여라.

::: details 답 보기
```sql
SELECT p.name
FROM product p
WHERE NOT EXISTS (
  SELECT 1
  FROM order_item i
  JOIN orders o ON i.order_id = o.id
  WHERE i.product_id = p.id
    AND o.ordered_at >= '2026-10-01'
)
ORDER BY p.id;
```

| name |
|---|
| 상추 모종 |
| 물뿌리개 |

상추 모종은 7월과 9월에 팔렸지만 10월부터는 팔리지 않았다. 날짜 조건은 괄호 안에 있어야 한다. 없다고 말하려는 것이 '10월부터의 주문'이기 때문이다. `LEFT JOIN`으로 풀면 이 조건을 `ON`과 `WHERE` 가운데 어디에 둘지 따져야 하는데([18장](/study/database/18-join-pitfalls)), `NOT EXISTS`에서는 괄호가 그 자리를 정해 준다.
:::

### 아무도 맡고 있지 않은 직원

직원마다 `manager_id`에 자기 관리자의 번호가 적혀 있다. 누구의 관리자도 아닌 직원의 이름을 보여라.

::: details 답 보기
```sql
SELECT s.name
FROM staff s
WHERE NOT EXISTS (
  SELECT 1
  FROM staff s2
  WHERE s2.manager_id = s.id
)
ORDER BY s.id;
```

| name |
|---|
| 하은 |
| 도윤 |
| 지우 |
| 민서 |

`WHERE id NOT IN (SELECT manager_id FROM staff)`로 썼다면 0행을 보았을 것이다. 대표 유진은 위에 아무도 없어 `manager_id`가 NULL이다. 맨 위에 누군가 있는 조직도라면 이런 NULL이 하나는 있기 마련이라, 이 물음은 `NOT IN`으로 틀리기 가장 쉬운 자리다.
:::

::: tip 핵심 정리
- `EXISTS`는 서브쿼리가 한 행이라도 돌려주는지만 본다. 짝을 붙이지 않으므로 JOIN처럼 행이 늘지 않는다. 이것이 세미 조인이다.
- 없는 것을 찾을 때는 `NOT EXISTS`를 먼저 떠올린다. `LEFT JOIN`과 `IS NULL`, `EXCEPT`로도 같은 답을 얻는다.
- `NOT IN`의 목록에 NULL이 하나라도 있으면 결과는 0행이다. NULL과 견준 답이 모름이라 전체가 참이 될 수 없다.
- 비워 둘 수 있는 컬럼으로 만든 목록에는 `NOT IN`을 쓰지 않는다. 지금 NULL이 없어도 하나 들어오는 날부터 틀린다.
- `IN`과 `EXISTS`는 같은 실행 계획으로 돌아 빠르기가 같다. PostgreSQL 18에서 목록이 큰 `NOT IN`은 끝나지 않을 만큼 느릴 수 있다.
:::

## 문제로 확인하기

::: quiz 확인
주문 열세 건 가운데 열두 건에 모종이 들어 있다. 20411번에는 토마토 모종과 고추 모종이 함께 들어 있고, 나머지 열한 건에는 모종이 한 종류씩만 들어 있다. (ㄱ)과 (ㄴ)의 결과는 저마다 얼마인가?

```sql
-- (ㄱ)
SELECT COUNT(*)
FROM orders o
JOIN order_item i ON i.order_id = o.id
JOIN product p ON i.product_id = p.id
WHERE p.kind = '모종';

-- (ㄴ)
SELECT COUNT(*)
FROM orders o
WHERE EXISTS (
  SELECT 1
  FROM order_item i
  JOIN product p ON i.product_id = p.id
  WHERE i.order_id = o.id
    AND p.kind = '모종'
);
```

답: ㄱ = 13 | 13행 | 13건 / ㄴ = 12 | 12행 | 12건

(ㄱ)은 짝을 센다. 20411번은 모종 두 종류와 짝이 되어 두 번 세어지므로 11 더하기 2, 곧 13이다. (ㄴ)은 주문을 하나씩 들고 모종이 있는지만 묻는다. 20411번도 한 번만 남아 12다.

모종이 든 주문이 몇 건이냐는 물음에 맞는 것은 (ㄴ)이다. (ㄱ)으로 답하려면 `COUNT(DISTINCT o.id)`로 세어야 한다.
:::

::: quiz 확인
11월부터 주문이 들어온 지역을 빼고, 나머지 지역의 회원을 찾으려고 한다. 괄호 안만 돌려 보니 충남, NULL, 경남, 전북이 나왔다. 회원의 지역은 언덕농원이 강원, 민지네 농장과 들꽃마을이 전북, 초록영농조합이 충남, 햇살농협이 경남이고, 바람골농장은 비어 있다. 이 쿼리의 결과는 몇 행인가?

```sql
SELECT name
FROM member
WHERE region NOT IN (
  SELECT m.region
  FROM member m
  JOIN orders o ON o.member_id = m.id
  WHERE o.ordered_at >= '2026-11-01'
);
```

답: 0 | 0행 | 0개 | 영 | 없다 | 한 행도 없다

목록에 NULL이 섞여 있다. 강원은 목록에 없으니 언덕농원이 나올 것 같지만, `'강원' <> NULL`이 모름이라 전체가 모름이 되어 빠진다. 다른 회원은 제 지역이 목록에 있거나 제 지역부터 비어 있다.

11월에 주문한 바람골농장이 지역을 적지 않은 것이 까닭이다. 괄호 안에 `AND m.region IS NOT NULL`을 더하면 언덕농원 한 행이 나온다.
:::

::: quiz 확인
소라가 주문을 취소한 적이 있는 회원을 찾으려고 아래 쿼리를 썼다. 취소된 주문은 햇살농협의 20409번 하나뿐이다. 무엇이 나오는가?

```sql
SELECT m.name
FROM member m
WHERE EXISTS (
  SELECT 1
  FROM orders o
  WHERE o.status = 'canceled'
);
```

1. 햇살농협 한 행
2. 회원 여섯 곳 모두
3. 아무 행도 나오지 않는다
4. 괄호 안에서 회원을 가리키지 않아 오류가 난다

답: 2

괄호 안에 `o.member_id = m.id`가 없다. 서브쿼리는 누구의 주문인지 묻지 않고 취소된 주문이 있는지만 본다. 어느 회원을 들고 있어도 20409번을 찾게 되니 여섯 회원이 모두 참이다.

바깥을 들여다보지 않아도 문법으로는 멀쩡한 서브쿼리라 오류도 나지 않는다. 바깥과 잇는 조건을 더하면 햇살농협만 남는다.
:::

## 다음 챕터

[이름 붙인 쿼리: CTE와 재귀](/study/database/22-cte-recursive)에서는 괄호가 겹쳐 읽기 힘들어진 쿼리를 풀어 단계마다 이름을 붙이고, 대표 유진에서 시작해 조직도를 끝까지 따라 내려간다.
