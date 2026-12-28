---
title: "JOIN에서 자주 틀리는 것"
description: "LEFT JOIN을 썼는데 회원이 사라지고, 네 번 주문한 손님이 일곱 번 주문했다고 나온다. 조건을 ON과 WHERE 가운데 어디에 둘지 가르고, 불어난 행을 바르게 세고 더해 월별 매출을 구한다."
date: 2026-12-24
tags: [데이터베이스, SQL, JOIN]
prev: /study/database/17-join
next: /study/database/19-set-operations
---

# JOIN에서 자주 틀리는 것

## 면접 질문

::: details Q1. (기본) LEFT JOIN에서 조건을 ON에 두는 것과 WHERE에 두는 것은 무엇이 다른가?
`ON`은 짝을 고를 때 보는 조건이고, `WHERE`는 다 이은 뒤에 행을 거르는 조건이다. 회원에 이번 달 주문을 이을 때 이번 달이라는 조건을 `ON`에 두면, 이번 달에 주문하지 않은 회원도 주문 칸이 NULL인 채로 남는다. `WHERE`에 두면 그 NULL이 조건을 통과하지 못해 회원까지 사라지고, INNER JOIN과 같은 결과가 된다. 왼쪽 테이블의 행을 거르는 조건은 거꾸로 `WHERE`에 두어야 한다. INNER JOIN이라면 어디에 두어도 결과가 같다.
:::

::: details Q2. (기본) 회원별 주문 수를 구하면서 주문 상품까지 JOIN했더니 주문 수가 실제보다 많다. 왜 그런가?
결과의 한 행이 주문 하나가 아니라 주문에 담긴 상품 하나가 되었기 때문이다. 상품이 둘 담긴 주문은 두 행이 되어 두 번 세어진다. 세는 것만 고치면 될 때는 `COUNT(DISTINCT o.id)`로 주문 번호를 겹치지 않게 센다. 주문 한 건의 평균 금액처럼 주문이 한 행이어야 하는 값도 필요하면, 주문 상품을 주문마다 먼저 묶어 한 행으로 만든 다음 잇는다.
:::

::: details Q3. (기본) LEFT JOIN한 뒤에 COUNT(*)와 COUNT(컬럼)의 결과가 다른 까닭은?
`COUNT(*)`는 행을 세고 `COUNT(컬럼)`은 그 컬럼이 NULL이 아닌 행만 세기 때문이다. LEFT JOIN은 짝이 없는 회원도 주문 칸을 NULL로 채워 한 행 남긴다. 그래서 `COUNT(*)`로 세면 주문한 적 없는 회원의 주문 수가 1이 되고, 주문의 기본 키를 `COUNT(o.id)`로 세면 0이 나온다.
:::

::: details Q4. (기본) 셀프 조인은 무엇이고 언제 쓰는가?
한 테이블을 서로 다른 별칭으로 두 번 읽어 자기 자신과 잇는 것이다. 직원의 관리자도 직원이라 이름이 같은 테이블에 있을 때처럼, 한 행이 같은 테이블의 다른 행을 가리키면 쓴다. 월급이 같은 직원을 찾는 것처럼 같은 테이블의 행끼리 견줄 때도 쓴다. 이때는 `s1.id < s2.id`를 붙여 자기 자신과의 짝과 앞뒤만 바뀐 짝을 뺀다.
:::

::: details Q5. (기본) CROSS JOIN은 몇 행을 돌려주고, 일부러 쓰는 때는 언제인가?
조건 없이 모든 행을 모든 행과 짝지으므로 두 테이블의 행 수를 곱한 만큼 나온다. 주문이 없는 달까지 0으로 보이는 보고서처럼, 데이터에 없는 조합도 빠짐없이 나와야 할 때 쓴다. 회원과 달을 CROSS JOIN해 칸을 모두 만든 다음 실제 주문을 LEFT JOIN으로 채우는 식이다. 잇는 조건을 빠뜨려도 같은 일이 벌어지므로, 결과가 터무니없이 많으면 먼저 의심한다.
:::

::: details Q6. (심화) JOIN 때문에 부풀려진 합계를 SUM(DISTINCT 금액)으로 고쳐도 되는가?
안 된다. `DISTINCT`는 서로 다른 주문인지 묻지 않고 숫자가 같은지만 본다. 금액이 우연히 같은 두 주문이 있으면 한 번만 더해서 이번에는 모자라게 나온다. 행이 불어난 까닭을 없애야 하므로, 여러 행이 있는 쪽을 먼저 묶어 한 행으로 줄인 다음 이어서 더한다.
:::

::: info 학습 목표
- LEFT JOIN의 조건을 `ON`과 `WHERE` 가운데 어디에 둘지 고를 수 있다.
- 이은 결과의 한 행이 무엇 하나인지 말하고, 그대로 세거나 더해도 되는 값을 가려낼 수 있다.
- 불어난 행에 속지 않고 회원별 주문 수와 월별 매출을 구할 수 있다.
- 한 테이블을 자기 자신과 잇는 쿼리를 쓸 수 있다.
- CROSS JOIN으로 빠진 칸이 없는 뼈대를 만들고 그 위에 실제 값을 채울 수 있다.
:::

::: tip 시작하기 전에
짝이 몇 개 생기는지 셈하는 법은 [17장](/study/database/17-join)에, `COUNT(*)`와 `COUNT(컬럼)`의 차이는 [16장](/study/database/16-aggregation)에 있다.
:::

연말이 되자 소라는 회원 여섯 곳에 인사 전화를 돌리기로 했다. 이번 달에 주문한 곳에는 고맙다는 말을, 아직 하지 않은 곳에는 봄 모종 소식을 전할 생각이다. 그러려면 회원 이름 옆에 이번 달 주문이 보여야 한다. 주문이 없는 회원도 빠지면 안 되니 17장에서 배운 대로 `LEFT JOIN`을 쓰고, 12월 주문만 보려고 조건을 하나 붙였다.

```sql
SELECT m.name, o.id, o.ordered_at
FROM member m
LEFT JOIN orders o ON o.member_id = m.id
WHERE o.ordered_at >= '2026-12-01'
ORDER BY m.id;
```

| name | id | ordered_at |
|---|---:|---|
| 민지네 농장 | 20418 | 2026-12-19 18:40:00 |
| 햇살농협 | 20417 | 2026-12-08 11:27:00 |

여섯 곳에 전화하려던 명단에 두 곳만 남았다. 오류는 나지 않았고, 나온 두 행만 보면 틀린 데도 없다. JOIN의 실수는 대개 이런 모습으로 온다. 쿼리는 잘 돌고 결과도 그럴듯한데, 있어야 할 행이 없거나 같은 것이 여러 번 세어져 있다. 알아서 드러나지 않으니 어느 자리에서 틀리는지를 미리 알아 두어야 한다.

## 1. ON에 둘까, WHERE에 둘까

17장에서 보았듯 `WHERE`는 JOIN이 끝난 다음에 일한다. 그러니 위의 쿼리도 회원과 주문부터 모두 이었다. 17장 5절에서 센 열네 행이다. `WHERE`는 이 열네 행을 하나씩 보며 12월의 주문인지 묻는다.

언덕농원의 두 행은 8월과 10월의 주문이라 둘 다 떨어진다. 언덕농원이라는 이름도 그 행에 적혀 있었으니 함께 사라진다. 들꽃마을은 주문이 없어 `ordered_at`이 NULL이다. 12장에서 본 대로 NULL과 견준 답은 모름이고, `WHERE`는 참인 행만 남기므로 이 행도 떨어진다. `LEFT JOIN`이 버리지 않고 남겨 둔 행을 `WHERE`가 도로 버린 것이다.

데이터베이스도 이 사실을 알아본다. MySQL과 PostgreSQL은 NULL로 채운 행이 하나도 살아남지 못할 쿼리를 받으면 `LEFT JOIN`을 아예 [`JOIN`으로 바꿔 실행한다](https://dev.mysql.com/doc/refman/8.4/en/outer-join-simplification.html). 답이 같다면 `JOIN` 쪽이 낫기 때문이다. 왼쪽 행을 모두 남길 필요가 없으니, 두 테이블 가운데 먼저 읽는 편이 빠른 쪽부터 읽을 수 있다.

12월이라는 조건을 `ON`으로 옮겨 보자.

```sql
SELECT m.name, o.id, o.ordered_at
FROM member m
LEFT JOIN orders o ON o.member_id = m.id AND o.ordered_at >= '2026-12-01'
ORDER BY m.id;
```

| name | id | ordered_at |
|---|---:|---|
| 언덕농원 | NULL | NULL |
| 민지네 농장 | 20418 | 2026-12-19 18:40:00 |
| 초록영농조합 | NULL | NULL |
| 햇살농협 | 20417 | 2026-12-08 11:27:00 |
| 들꽃마을 | NULL | NULL |
| 바람골농장 | NULL | NULL |

이번에는 여섯 곳이 모두 나왔다. `ON`의 조건은 [다 이은 뒤가 아니라 짝을 고를 때](https://www.postgresql.org/docs/18/queries-table-expressions.html#QUERIES-JOIN) 쓰인다. 이제 짝이 되려면 회원 번호가 같고 12월의 주문이기도 해야 한다. 언덕농원은 그런 주문을 하나도 찾지 못했으니, 주문이 아예 없는 들꽃마을과 똑같이 주문 칸이 NULL인 한 행으로 남는다.

같은 조건이 자리에 따라 하는 일이 이렇게 다르다. 회원 셋만 골라 두 길을 나란히 그렸다.

![조건을 WHERE에 두면 이은 여섯 행 가운데 하나만 남고, ON에 두면 회원 셋이 모두 남는 모습](/images/study-database/18-on-where-light.png)
![조건을 WHERE에 두면 이은 여섯 행 가운데 하나만 남고, ON에 두면 회원 셋이 모두 남는 모습](/images/study-database/18-on-where-dark.png)

왼쪽은 이어 놓은 행을 하나씩 심사해 참인 것만 남긴다. 오른쪽은 짝을 고를 때 이미 12월만 보았으므로 나중에 거를 것이 없다.

### 왼쪽 테이블의 조건은 반대다

소라는 여섯 곳 가운데 전북의 회원에게 먼저 전화하기로 했다. 방금 배운 대로 `ON`의 끝에 `AND m.region = '전북'`을 이어 적었는데, 결과는 여전히 여섯 행이었다. 게다가 조금 전까지 20417번이 보이던 햇살농협의 주문 칸이 NULL로 바뀌었다.

`ON`은 짝을 고를 뿐 왼쪽 행을 버리지 않는다. 경남에 있는 햇살농협은 지역이 맞지 않아 어떤 주문과도 짝이 되지 못했고, 그 바람에 이번 달에 주문하지 않은 곳처럼 보이게 되었다. 빼려던 회원은 그대로 남고 멀쩡한 주문만 가려졌으니 앞의 실수보다 더 나쁘다. 어느 회원을 볼지 정하는 조건은 `WHERE`에 적는다.

```sql
SELECT m.name, m.region, o.id
FROM member m
LEFT JOIN orders o ON o.member_id = m.id AND o.ordered_at >= '2026-12-01'
WHERE m.region = '전북'
ORDER BY m.id;
```

| name | region | id |
|---|---|---:|
| 민지네 농장 | 전북 | 20418 |
| 들꽃마을 | 전북 | NULL |

조건의 자리가 헷갈릴 때는 그 조건으로 무엇을 고르려는지 묻는다. 남길 행을 고르면 `WHERE`, 옆에 붙일 것을 고르면 `ON`이다. 그래서 `LEFT JOIN`에서는 대개 왼쪽 테이블의 조건이 `WHERE`로, 오른쪽 테이블의 조건이 `ON`으로 간다.

17장에서 짝이 없는 회원을 찾던 `WHERE o.id IS NULL`은 오른쪽 테이블의 컬럼인데도 `WHERE`에 있었다. 이것도 남길 행을 고르는 조건이다. 짝을 다 지어 보기 전에는 누구에게 짝이 없는지 알 수 없으니 `ON`에 적어서는 뜻이 통하지 않는다.

`LEFT`가 없는 `JOIN`이라면 어디에 적어도 결과가 같다. 짝이 없는 행을 어차피 남기지 않으므로, 짝을 고를 때 빼든 이은 뒤에 빼든 빠지는 행은 똑같다. 그래도 잇는 조건은 `ON`에, 거르는 조건은 `WHERE`에 나눠 적는 것이 좋다. 읽는 사람이 두 가지를 구별할 수 있고, 나중에 `LEFT JOIN`으로 바꿀 때 덜 틀린다.

## 2. 네 번 주문한 손님이 일곱 번으로 나온다

전화를 걸려다 보니 지금까지 몇 번이나 주문한 손님인지도 알고 싶어졌다. 네 번째 주문을 한 손님과 아직 한 번도 하지 않은 손님에게는 할 말이 다르다. 취소한 주문은 빼고 세기로 했다. 옆에 붙일 주문을 고르는 조건이니 `ON`에 둔다. 이름이 같은 농장끼리 섞이지 않도록 `GROUP BY`에는 번호를 함께 적었다.

```sql
SELECT m.name, COUNT(*) AS order_count
FROM member m
LEFT JOIN orders o ON o.member_id = m.id AND o.status <> 'canceled'
WHERE m.region = '전북'
GROUP BY m.id, m.name
ORDER BY m.id;
```

| name | order_count |
|---|---:|
| 민지네 농장 | 4 |
| 들꽃마을 | 1 |

한 번도 주문한 적 없는 들꽃마을이 한 번이라고 나왔다. `COUNT(*)`는 행을 센다. 들꽃마을에도 `LEFT JOIN`이 NULL로 채워 남긴 행이 하나 있으니 1이 된 것이다. 세려던 것은 행이 아니라 주문이므로 주문의 번호를 센다. `COUNT(*)`를 `COUNT(o.id)`로 바꾸면 NULL은 빼고 세어서 들꽃마을이 0이 된다. 17장에서 짝이 없는 행을 찾을 때처럼, 비어 있을 수 없는 기본 키를 골라야 안전하다.

17장의 끝에서 회원을 열넷으로 센 것도 같은 실수다. 회원을 세려다가 행을 세었다. 다만 그때는 한 회원이 여러 행에 되풀이되어 있었으므로 `COUNT(m.id)`로 바꿔도 여전히 열넷이다. `COUNT(DISTINCT m.id)`로 같은 번호를 한 번씩만 세어야 여섯이 나온다.

### 테이블을 하나 더 이었더니

이번에는 주문 수 옆에 그동안 산 금액을 붙여 보자. 금액은 `order_item`의 수량에 값을 곱해 구하므로 `LEFT JOIN`을 한 줄 더 적는다. 이때 왼쪽이 되는 것은 `member`가 아니라 앞줄까지 이은 결과다.

```sql
SELECT m.name, COUNT(o.id) AS order_count, SUM(i.qty * i.price) AS amount
FROM member m
LEFT JOIN orders o ON o.member_id = m.id AND o.status <> 'canceled'
LEFT JOIN order_item i ON i.order_id = o.id
WHERE m.region = '전북'
GROUP BY m.id, m.name
ORDER BY m.id;
```

| name | order_count | amount |
|---|---:|---:|
| 민지네 농장 | 7 | 433000 |
| 들꽃마을 | 0 | NULL |

들꽃마을은 바로잡혔는데 이번에는 민지네 농장이 틀렸다. 주문이 넷에서 일곱으로 늘었다. `order_item`을 잇기 전에는 `COUNT(o.id)`도 넷을 돌려주었으니, 원인은 새로 이은 테이블에 있다.

![민지네 농장의 주문 넷이 상품과 그대로 이으면 일곱 행이 되고, 먼저 묶고 이으면 네 행인 모습](/images/study-database/18-fanout-light.png)
![민지네 농장의 주문 넷이 상품과 그대로 이으면 일곱 행이 되고, 먼저 묶고 이으면 네 행인 모습](/images/study-database/18-fanout-dark.png)

왼쪽이 지금 쿼리에서 벌어진 일이다. 20406번 주문에는 상추 모종과 모종삽이 담겨 있어 짝이 둘이고, 주문 하나가 두 행이 된다. 20410번과 20414번도 둘씩이고 20418번만 하나라서 모두 일곱 행이다. `COUNT(o.id)`는 그 일곱 행에 적힌 번호를 하나하나 세었다.

그런데 433,000원이라는 금액은 맞다. 한 결과에서 하나는 맞고 하나는 틀린 까닭은 행의 뜻이 바뀐 데 있다. 이은 결과의 한 행은 이제 주문 하나가 아니라 주문에 담긴 상품 하나다. 수량과 값은 그 상품의 것이라 한 번씩만 나오니 그대로 더해도 된다. 주문 번호는 한 주문에 담긴 상품의 수만큼 되풀이되니 그대로 세면 부푼다. JOIN한 결과를 세거나 더하기 전에, 한 행이 무엇 하나인지부터 말해 보는 것이 좋다. 그 하나에 딸린 값만 그대로 셈할 수 있다.

세는 것은 고치기 쉽다. 회원을 셀 때처럼 `COUNT(DISTINCT o.id)`로 바꾸면 민지네 농장은 다시 넷이 된다. 더하는 것은 그렇지 않다. 지금은 금액이 맞지만, 상품의 재고처럼 `product`에 한 번만 적힌 값을 여기에 이어 더하면 그 상품이 팔린 횟수만큼 합계도 부푼다. 그때 같은 요령으로 `SUM`에 `DISTINCT`를 붙이면 이번에는 모자라게 나올 수 있다. 언덕농원은 8월에 고추 모종 60판을, 10월에 퇴비 20포대를 샀는데 우연히 둘 다 90,000원이다. 이 금액을 `SUM(DISTINCT i.qty * i.price)`로 더하면 같은 수는 한 번만 더해져, 180,000원이어야 할 것이 90,000원으로 나온다. `DISTINCT`는 서로 다른 주문인지 묻지 않고 숫자가 같은지만 본다.

### 먼저 묶고 잇기

주문 한 건에 평균 얼마를 사는 손님인지도 궁금하다. 그런데 앞의 쿼리에 `AVG(i.qty * i.price)`를 더하면 민지네 농장이 61,857원으로 나온다. 433,000원을 주문 넷이 아니라 상품 일곱으로 나눈 값이다. 주문의 평균을 내려면 주문 하나가 한 행이어야 한다.

그렇다면 불어난 뒤에 고칠 것이 아니라 불어나지 않게 이으면 된다. 그림의 오른쪽처럼 `order_item`을 주문마다 한 행으로 먼저 묶어 금액을 내고, 그 결과를 `orders`에 잇는 것이다. 묶은 결과도 행과 컬럼으로 되어 있으니 테이블처럼 이을 수 있다. 쿼리를 괄호로 감싸 `LEFT JOIN` 뒤에 두고 `t`라는 이름을 붙인다. 이번에는 회원을 모두 본다.

```sql
SELECT m.name, COUNT(o.id) AS order_count,
  SUM(t.amount) AS amount, ROUND(AVG(t.amount)) AS average
FROM member m
LEFT JOIN orders o ON o.member_id = m.id AND o.status <> 'canceled'
LEFT JOIN (
  SELECT order_id, SUM(qty * price) AS amount
  FROM order_item
  GROUP BY order_id
) t ON t.order_id = o.id
GROUP BY m.id, m.name
ORDER BY m.id;
```

| name | order_count | amount | average |
|---|---:|---:|---:|
| 언덕농원 | 2 | 180000 | 90000 |
| 민지네 농장 | 4 | 433000 | 108250 |
| 초록영농조합 | 3 | 721000 | 240333 |
| 햇살농협 | 2 | 617500 | 308750 |
| 들꽃마을 | 0 | NULL | NULL |
| 바람골농장 | 1 | 45000 | 45000 |

`t`에는 주문마다 한 행뿐이라 주문을 들고 찾아가도 짝이 하나이고, 행이 불어나지 않는다. 그래서 `DISTINCT`가 없어도 민지네 농장의 주문은 넷이고, 평균은 433,000원을 넷으로 나눈 108,250원이다. 가장 자주 사는 곳은 민지네 농장이지만 한 번에 가장 많이 사는 곳은 햇살농협이라는 것도 보인다. 더할 것이 하나도 없는 들꽃마을의 금액은 NULL이다. 0으로 보이고 싶으면 12장의 `COALESCE`로 감싼다.

괄호 속에 넣은 쿼리를 서브쿼리라고 한다. 쓰는 자리와 모양이 여러 가지라 [20장](/study/database/20-subquery)에서 차례로 배운다. 지금은 묶어 둔 결과를 테이블 하나처럼 썼다고만 알면 된다.

### 달마다 얼마를 팔았나

16장에서 미뤄 둔 월별 매출도 이제 구할 수 있다. 언제 팔았는지는 `orders`에, 얼마를 팔았는지는 `order_item`에 있다. 둘을 이은 결과의 한 행은 주문에 담긴 상품 하나이고, 더하려는 금액도 바로 그 상품의 것이다. 그러니 금액은 그대로 더하고 주문만 `DISTINCT`로 센다.

```sql
SELECT DATE_FORMAT(o.ordered_at, '%Y-%m') AS month,
  COUNT(DISTINCT o.id) AS order_count,
  SUM(i.qty * i.price) AS sales
FROM orders o
JOIN order_item i ON i.order_id = o.id
WHERE o.status <> 'canceled'
GROUP BY month
ORDER BY month;
```

| month | order_count | sales |
|---|---:|---:|
| 2026-07 | 2 | 311000 |
| 2026-08 | 1 | 90000 |
| 2026-09 | 3 | 640000 |
| 2026-10 | 2 | 243000 |
| 2026-11 | 2 | 225000 |
| 2026-12 | 2 | 487500 |

취소한 주문은 이번에는 `WHERE`로 뺐다. 짝이 없어도 남겨야 할 행이 없으니 `JOIN`이면 되고, `JOIN`에서는 어디에 두어도 결과가 같다.

[14장](/study/database/14-functions-case)에서 본 대로 PostgreSQL에서는 `DATE_FORMAT(o.ordered_at, '%Y-%m')`을 `TO_CHAR(o.ordered_at, 'YYYY-MM')`으로 바꿔 적는다. 4절의 쿼리도 그렇게 바꾸면 결과가 같다.

이런 숫자는 남에게 건네기 전에 다른 길로 한 번 더 셈해 본다. 여섯 달의 매출을 모두 더하면 1,996,500원이다. 앞의 결과에서 회원 여섯 곳의 금액을 더해도 1,996,500원이다. 한 번은 달로, 한 번은 회원으로 나눠 더한 같은 돈이니, 어느 한쪽에서 행이 불어나거나 빠졌다면 여기서 어긋난다.

## 3. 직원의 관리자도 직원이다

17장에서 직원 명단에 부서를 붙였다. 조직도를 마저 그리려면 관리자의 이름도 있어야 한다. `staff`에는 관리자의 번호가 `manager_id`로 적혀 있다. 그런데 그 번호의 이름은 어느 테이블에 있을까? 관리자도 직원이니 같은 `staff`에 있다.

그래서 `staff`에 `staff`를 잇는다. 같은 이름을 두 번 그냥 적으면 어느 쪽을 말하는지 알 수 없다는 오류가 나므로, 별칭을 서로 다르게 준다. 직원으로 읽는 쪽은 `s`, 관리자로 읽는 쪽은 `mgr`이라고 부르자.

```sql
SELECT s.name AS staff, mgr.name AS manager
FROM staff s
LEFT JOIN staff mgr ON s.manager_id = mgr.id
ORDER BY s.id;
```

| staff | manager |
|---|---|
| 유진 | NULL |
| 소라 | 유진 |
| 준호 | 유진 |
| 하은 | 소라 |
| 도윤 | 준호 |
| 서연 | 유진 |
| 지우 | 서연 |
| 민서 | 준호 |

테이블이 정말 둘로 늘어난 것은 아니다. 같은 테이블을 두 번 읽어 나란히 놓고, 왼쪽의 `manager_id`를 들고 오른쪽의 `id`를 찾아간다고 보면 된다.

![staff를 직원과 관리자로 두 번 놓고, manager_id가 가리키는 행을 찾아가 결과 여덟 행이 되는 모습](/images/study-database/18-self-join-light.png)
![staff를 직원과 관리자로 두 번 놓고, manager_id가 가리키는 행을 찾아가 결과 여덟 행이 되는 모습](/images/study-database/18-self-join-dark.png)

2번, 3번, 6번 화살표가 모두 유진에게 가므로 소라, 준호, 서연의 관리자는 유진이다. 1번 유진은 `manager_id`가 NULL이라 찾아갈 곳이 없다. `LEFT JOIN`을 쓴 덕에 관리자 칸이 빈 채로 남았고, 그냥 `JOIN`이었다면 일곱 행만 나와 조직도에서 대표가 사라졌을 것이다.

이렇게 한 테이블을 자기 자신과 잇는 것을 **셀프 조인**(self join)이라고 한다. 따로 배울 문법은 없고, 별칭 둘이 두 역할을 갈라 줄 뿐이다. 한 번 이으면 한 단계 위까지만 보인다. 지우 위에 서연, 서연 위에 유진처럼 몇 단계인지 모르는 길을 끝까지 따라가는 법은 [22장](/study/database/22-cte-recursive)에서 배운다.

### 같은 테이블의 행끼리 견주기

셀프 조인이 위아래를 따질 때만 쓰이는 것은 아니다. 같은 테이블의 행을 서로 견줄 때도 쓴다. 월급이 같은 직원을 찾아보자.

```sql
SELECT s1.name AS staff, s2.name AS other, s1.salary
FROM staff s1
JOIN staff s2 ON s1.salary = s2.salary AND s1.id < s2.id;
```

도윤과 민서가 한 행으로 나온다. 둘 다 320만 원이다.

뒤에 붙인 `s1.id < s2.id`는 왜 있을까? 이 조건을 빼고 돌리면 열 행이 나온다. 누구나 자기 자신과는 월급이 같으니 유진과 유진 같은 짝이 여덟이고, 도윤과 민서는 앞뒤를 바꿔 한 번 더 나온다. 번호가 작은 쪽을 앞에 세우기로 정하면 이런 짝이 모두 걸러지고 한 번씩만 남는다.

## 4. 주문이 없는 달도 나오게: CROSS JOIN

매출을 본 소라는 회원마다 달마다 주문이 몇 건인지도 세어 보았다. 한동안 소식이 없는 손님을 찾으려는 것이다. 그런데 취소한 주문을 빼고 회원과 달로 묶으니 열두 행만 나왔다. 언덕농원은 8월과 10월 두 행뿐이고 그다음은 곧바로 민지네 농장이다. 정작 알고 싶던 것, 언덕농원이 11월과 12월에 조용했다는 사실은 어디에도 적혀 있지 않다. 주문이 없으면 행이 없고, 없는 행은 0으로 셀 수도 없다.

`LEFT JOIN`으로 남기면 되지 않을까? 그러려면 왼쪽에 언덕농원의 11월이라는 행이 있어야 하는데, 그런 행은 어느 테이블에도 없다. 그 행부터 만들어야 한다. 학교의 출석부를 떠올리면 쉽다. 출석부에는 학생마다 날마다 칸이 미리 그려져 있어서, 결석한 날이 빈칸으로 드러난다. 회원 여섯과 달 여섯을 하나도 빠짐없이 짝지으면 가게의 출석부가 생긴다.

조건 없이 모든 행을 모든 행과 짝짓는 것이 **CROSS JOIN**이다. 결과는 양쪽의 행 수를 곱한 만큼이고, 이것을 카테시안 곱(Cartesian product)이라고 부른다. 17장에서 `ON`을 빠뜨렸을 때 6 곱하기 13으로 78행이 나온 것도 이것이었다. 모르고 만들면 탈이지만 일부러 만들면 뼈대가 된다.

달의 목록은 `orders`에서 뽑는다. `DISTINCT`로 달을 하나씩만 남긴 쿼리를 2절에서 했듯 괄호로 감싸고 `c`라고 부른다. 이렇게 만든 뼈대에 주문을 `LEFT JOIN`으로 붙여 센다.

```sql
SELECT m.name, c.month, COUNT(o.id) AS order_count
FROM member m
CROSS JOIN (
  SELECT DISTINCT DATE_FORMAT(ordered_at, '%Y-%m') AS month
  FROM orders
) c
LEFT JOIN orders o ON o.member_id = m.id
  AND DATE_FORMAT(o.ordered_at, '%Y-%m') = c.month
  AND o.status <> 'canceled'
GROUP BY m.id, m.name, c.month
ORDER BY m.id, c.month;
```

서른여섯 행이 나왔고, 언덕농원의 여섯 행만 남기고 줄였다.

| name | month | order_count |
|---|---|---:|
| 언덕농원 | 2026-07 | 0 |
| 언덕농원 | 2026-08 | 1 |
| 언덕농원 | 2026-09 | 0 |
| 언덕농원 | 2026-10 | 1 |
| 언덕농원 | 2026-11 | 0 |
| 언덕농원 | 2026-12 | 0 |
| … | … | … |

11월과 12월이 0이 되어 나타났다. 앞에서 배운 것이 여기 다 들어 있다. 옆에 붙일 주문을 고르는 조건 셋은 모두 `ON`에 두었고, 빈칸이 1로 세어지지 않도록 `COUNT(o.id)`를 썼다. 서른여섯 행을 달이 가로로 가게 펼치면 정말 출석부처럼 보인다.

![회원 여섯을 세로로, 달 여섯을 가로로 놓고 서른여섯 칸에 주문 수를 채운 모습](/images/study-database/18-month-grid-light.png)
![회원 여섯을 세로로, 달 여섯을 가로로 놓고 서른여섯 칸에 주문 수를 채운 모습](/images/study-database/18-month-grid-dark.png)

언덕농원은 10월 뒤로 두 달째 소식이 없다. 민지네 농장은 두 달을 내리 쉰 적이 없고, 들꽃마을은 여섯 칸이 모두 0이다. 안부를 물어야 할 손님이 한눈에 들어온다.

이 뼈대에도 빈틈은 있다. 달의 목록을 `orders`에서 뽑았으니, 주문이 한 건도 들어오지 않은 달은 목록에서부터 빠진다. 16장에서 행이 없던 6월까지의 달이 그렇다. 주문과 상관없이 달력을 직접 만드는 법도 [22장](/study/database/22-cte-recursive)에 있다.

## 5. 네 테이블로 주문서 한 장

17장에서 뽑은 20407번 주문서에는 상품과 금액만 있고 누구의 주문인지가 없었다. 손님에게 보낼 주문서라면 이름도 있어야 한다. 이번에는 초록영농조합이 9월에 넣은 20411번으로 온전한 주문서를 만들어 보자. 이름은 `member`에, 상품은 `product`에, 수량과 값은 `order_item`에 있다. `orders`까지 테이블 넷이 있어야 한 장이 된다.

```sql
SELECT m.name AS member, p.name AS product, i.qty, i.qty * i.price AS amount
FROM orders o
JOIN member m ON o.member_id = m.id
JOIN order_item i ON i.order_id = o.id
JOIN product p ON i.product_id = p.id
WHERE o.id = 20411;
```

| member | product | qty | amount |
|---|---|---:|---:|
| 초록영농조합 | 토마토 모종 | 150 | 180000 |
| 초록영농조합 | 고추 모종 | 40 | 60000 |
| 초록영농조합 | 요소 비료 20kg | 3 | 36000 |

JOIN이 셋이어도 한 번에 하나씩, 앞줄까지 이은 결과에 다음 테이블을 붙인다. 그러니 한 줄 내려갈 때마다 행이 몇이 되는지 따라가 볼 수 있다. 20411번 주문 한 행에 `member`를 이어도 한 행이다. 회원은 기본 키로 찾아가니 짝이 하나뿐이고, 옆으로 칸만 늘어난다. `order_item`을 이으면 담긴 상품이 셋이라 세 행이 된다. `product`도 기본 키로 찾아가므로 세 행 그대로다.

행이 불어난 자리는 `order_item`을 이은 한 줄뿐이다. JOIN을 한 줄 더할 때마다 찾아가는 컬럼이 기본 키인지 보고, 아니라면 거기서부터 한 행의 뜻이 달라졌다고 여기면 2절의 실수를 미리 막을 수 있다. `LEFT`가 없는 `JOIN`끼리는 적는 차례를 바꿔도 결과가 같다. 어느 테이블부터 읽는 것이 빠른지는 데이터베이스가 알아서 정한다. 그 이야기는 [43장](/study/database/43-join-algorithms)에 있다.

### LEFT JOIN으로 시작했으면 끝까지

테이블을 셋 이상 이을 때는 틀리기 쉬운 자리가 하나 더 있다. 2절에서 회원별 금액을 구할 때 `LEFT JOIN`을 두 번 썼다. 둘째 것을 그냥 `JOIN`으로 적으면 들꽃마을이 사라진다.

첫 `LEFT JOIN`을 지난 들꽃마을의 행에는 `o.id`가 NULL로 채워져 있다. 이 NULL을 들고 `order_item`을 찾아가면 짝이 있을 리 없는데, `JOIN`은 짝이 없는 행을 버린다. 1절에서 `WHERE`가 한 일을 이번에는 뒤따라온 `JOIN`이 한 셈이다. 왼쪽 행을 끝까지 남기고 싶다면 그 뒤로 잇는 테이블도 모두 `LEFT JOIN`으로 잇는다.

## 6. 직접 써 보기

돌리기 전에 결과가 몇 행일지, 그 한 행이 무엇 하나인지 먼저 적어 본다.

### 이번 달에 조용한 회원

12월에 주문하지 않은 회원의 이름과 가입한 날을 보여라. 지금까지 한 번도 주문하지 않은 회원도 들어가야 한다.

::: details 답 보기
```sql
SELECT m.name, m.joined_on
FROM member m
LEFT JOIN orders o ON o.member_id = m.id AND o.ordered_at >= '2026-12-01'
WHERE o.id IS NULL
ORDER BY m.id;
```

| name | joined_on |
|---|---|
| 언덕농원 | 2025-11-03 |
| 초록영농조합 | 2026-02-02 |
| 들꽃마을 | 2026-05-08 |
| 바람골농장 | 2026-08-30 |

12월이라는 조건은 붙일 주문을 고르니 `ON`에, 짝이 없다는 조건은 남길 행을 고르니 `WHERE`에 둔다. 둘 다 `WHERE`에 적으면 한 행도 나오지 않는다. 12월의 주문이면서 주문이 없는 행은 있을 수 없기 때문이다.
:::

### 종류마다 남은 것과 팔린 것

준호가 봄에 들일 양을 정하려고 한다. 모종, 비료, 도구마다 지금 재고의 합과 그동안 팔린 수량의 합을 나란히 보여라. 취소한 주문은 뺀다.

::: details 답 보기
```sql
SELECT p.kind, SUM(p.stock) AS stock, SUM(t.sold) AS sold
FROM product p
LEFT JOIN (
  SELECT i.product_id, SUM(i.qty) AS sold
  FROM order_item i
  JOIN orders o ON i.order_id = o.id
  WHERE o.status <> 'canceled'
  GROUP BY i.product_id
) t ON t.product_id = p.id
GROUP BY p.kind
ORDER BY stock DESC;
```

| kind | stock | sold |
|---|---:|---:|
| 모종 | 1470 | 1130 |
| 비료 | 155 | 57 |
| 도구 | 80 | 3 |

재고는 `product`의 값이라 상품 하나가 한 행일 때만 더할 수 있다. 그래서 팔린 기록을 상품마다 먼저 묶어 놓고 잇는다. `product`와 `order_item`을 그대로 이으면 모종의 재고가 4,280으로 나온다. 네 번 팔린 토마토 모종의 재고 480이 네 번 더해지는 식이다. 물뿌리개처럼 팔린 적 없는 상품의 재고도 빠지면 안 되니 `LEFT JOIN`으로 잇는다.
:::

::: tip 핵심 정리
- `ON`은 옆에 붙일 짝을 고르고 `WHERE`는 이은 뒤에 남길 행을 고른다. `LEFT JOIN`에서 오른쪽 테이블의 조건을 `WHERE`에 두면 짝이 없는 행까지 사라진다.
- JOIN한 결과를 세거나 더하기 전에 한 행이 무엇 하나인지 말해 본다. 그 하나에 딸린 값만 그대로 셈할 수 있다.
- 되풀이된 것은 `COUNT(DISTINCT 기본 키)`로 센다. 합계와 평균은 여러 행이 있는 쪽을 먼저 묶어 한 행으로 만든 다음 이어서 구한다.
- `LEFT JOIN` 뒤에 수를 셀 때는 `COUNT(*)` 대신 오른쪽 테이블의 기본 키를 센다.
- 한 테이블을 별칭 둘로 두 번 읽으면 자기 자신과 이을 수 있다.
- 데이터에 없는 조합까지 나와야 하면 `CROSS JOIN`으로 모든 짝을 만들고 그 위에 `LEFT JOIN`으로 채운다.
:::

## 문제로 확인하기

::: quiz 확인
같은 부서에서 일하는 직원을 둘씩 짝지으려고 한다. 운영에는 두 명, 재배에는 세 명, 배송에는 두 명이 있고 대표 유진은 `dept_id`가 NULL이다. 다음 쿼리의 결과는 몇 행인가?

```sql
SELECT s1.name AS staff, s2.name AS other
FROM staff s1
JOIN staff s2 ON s1.dept_id = s2.dept_id AND s1.id < s2.id;
```

답: 5 | 5행 | 5개 | 다섯

두 명인 부서에서는 짝이 하나씩 나오고, 세 명인 재배에서는 준호와 도윤, 준호와 민서, 도윤과 민서로 셋이 나온다. 더하면 다섯이다.

`s1.id < s2.id`가 없으면 자기 자신과의 짝과 앞뒤만 바뀐 짝까지 17행이 된다. 유진은 어느 쪽에도 나오지 않는다. NULL은 NULL과 견주어도 참이 되지 않으므로 자기 자신과도 짝이 되지 못한다.
:::

::: quiz 확인
상품 여덟 가지를 모두 보이면서, 한 번에 100개 이상 담긴 주문이 있으면 그 번호를 옆에 붙이려고 한다. 그런데 아래 쿼리에는 고추 모종, 퇴비, 요소 비료, 모종삽, 물뿌리개가 나오지 않는다. 어떻게 고치는가?

```sql
SELECT p.name, i.order_id
FROM product p
LEFT JOIN order_item i ON i.product_id = p.id
WHERE i.qty >= 100;
```

1. `LEFT JOIN`을 `RIGHT JOIN`으로 바꾼다
2. `WHERE`를 없애고 `ON`에 `AND i.qty >= 100`을 붙인다
3. `WHERE`에 `OR i.order_id IS NULL`을 덧붙인다
4. `SELECT` 뒤에 `DISTINCT`를 붙인다

답: 2

수량은 옆에 붙일 주문을 고르는 조건이므로 `ON`에 둔다. 그러면 100개 이상 담긴 적이 없는 상품도 주문 번호가 NULL인 채로 남는다.

3번은 한 번도 팔리지 않은 물뿌리개만 되살린다. 고추 모종은 60, 40, 30판씩 팔린 적이 있어 짝이 있고, 그 짝이 모두 100에 못 미쳐 여전히 걸러진다. 1번은 `order_item`의 행을 모두 남기라는 말이라 결과가 그대로다. 4번은 나온 행에서 겹친 것을 지울 뿐이다.
:::

::: quiz 확인
퇴비 20kg(상품 5)의 재고는 120포대이고, 지금까지 주문 네 건에 10, 4, 20, 15포대가 담겨 팔렸다. 다음 쿼리에서 `stock`은 얼마로 나오는가?

```sql
SELECT SUM(p.stock) AS stock, SUM(i.qty) AS sold
FROM product p
JOIN order_item i ON i.product_id = p.id
WHERE p.id = 5;
```

답: 480 | 480포대

퇴비 한 행이 주문 상품 넷과 짝이 되어 네 행이 되고, 재고 120이 행마다 되풀이된다. 120을 네 번 더해 480이다. `sold`는 `order_item`의 값이라 10, 4, 20, 15를 한 번씩 더한 49로 맞게 나온다.

`SUM(DISTINCT p.stock)`으로 바꾸면 여기서는 120이 나온다. 하지만 재고가 똑같은 두 상품을 함께 더하는 날 다시 틀린다.
:::

## 다음 챕터

[결과를 위아래로 붙이기: 집합 연산](/study/database/19-set-operations)에서는 옆으로 잇는 대신 두 쿼리의 결과를 아래로 붙인다. 겹친 회원과 빠진 회원을 찾고, 17장에서 미뤄 둔 MySQL의 FULL JOIN도 만들어 본다.
