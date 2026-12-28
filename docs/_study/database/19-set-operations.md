---
title: "결과를 위아래로 붙이기: 집합 연산"
description: "따로 뽑은 두 명단을 한 장으로 붙이고, 겹친 손님과 빠진 손님을 찾는다. UNION, INTERSECT, EXCEPT가 행을 어떻게 견주는지 익히고, MySQL에 없는 FULL JOIN을 직접 만들어 본다."
date: 2026-12-24
tags: [데이터베이스, SQL, UNION]
prev: /study/database/18-join-pitfalls
next: /study/database/20-subquery
---

# 결과를 위아래로 붙이기: 집합 연산

## 면접 질문

::: details Q1. (기본) UNION과 UNION ALL은 무엇이 다르고, 어느 쪽을 먼저 떠올려야 하는가?
둘 다 두 쿼리의 결과를 위아래로 붙인다. `UNION ALL`은 붙이기만 하고, `UNION`은 붙인 다음 모든 칸이 같은 행을 하나만 남긴다. 겹친 행을 찾으려면 결과를 모두 모아 견주어야 하므로, 지울 것이 하나도 없어도 `UNION`이 더 오래 걸린다. 그래서 `UNION ALL`을 먼저 떠올리고, 지워야 할 겹침이 있을 때만 `UNION`을 쓴다. 습관처럼 `UNION`을 쓰면 지우면 안 되는 행까지 사라질 수 있다.
:::

::: details Q2. (기본) JOIN과 UNION은 어떻게 다른가?
JOIN은 조건에 맞는 두 행을 옆으로 이어 칸을 늘리고, UNION은 두 결과를 아래로 붙여 행을 늘린다. 주문 옆에 회원의 이름을 놓으려면 번호로 짝을 찾아야 하니 JOIN이다. 회원 명단과 직원 명단을 한 장으로 모을 때는 짝지을 것이 없으니 UNION이다. UNION에는 `ON`이 없는 대신, 두 결과의 컬럼 수와 타입이 맞아야 한다.
:::

::: details Q3. (기본) 집합 연산으로 붙일 두 쿼리는 무엇이 맞아야 하는가?
컬럼의 수가 같고, 같은 자리에 있는 컬럼끼리 타입이 맞아야 한다. 이름이 아니라 자리로 맞추기 때문에 컬럼의 차례를 바꿔 적으면 오류 없이 엉뚱한 칸에 들어간다. 글자와 숫자처럼 타입이 다르면 PostgreSQL은 오류를 내지만 MySQL은 숫자를 글자로 바꿔 섞어 버린다. 결과의 컬럼 이름은 첫 쿼리에서 오고, 정렬은 맨 끝에 한 번만 적는다.
:::

::: details Q4. (심화) MySQL에는 FULL JOIN이 없다. 같은 결과를 어떻게 얻는가?
방향을 바꾼 LEFT JOIN 둘을 `UNION ALL`로 붙인다. 첫 쿼리는 한쪽 테이블을, 둘째 쿼리는 다른 쪽 테이블을 모두 남긴다. 그대로 붙이면 짝이 있는 행이 두 번 나오므로, 둘째 쿼리에는 `IS NULL` 조건을 달아 짝이 없는 행만 남긴다. `UNION`으로 겹침을 지워도 비슷한 결과가 나오지만, 이름과 부서가 모두 같은 두 직원처럼 원래 둘이어야 할 행까지 하나로 준다.
:::

::: details Q5. (심화) 한쪽에만 있는 것을 찾을 때 EXCEPT와 LEFT JOIN은 무엇이 다른가?
견주는 범위가 다르다. `EXCEPT`는 `SELECT`에 적은 칸을 모두 견주므로 견줄 칸만 뽑아야 하고, 결과에서 겹친 행은 하나로 준다. `LEFT JOIN`에 `IS NULL`을 붙이는 방법은 `ON`에 적은 조건으로만 짝을 찾는다. 그래서 견주지 않는 컬럼도 함께 보여 줄 수 있고, 겹친 행도 그대로 남는다. NULL도 다르게 본다. `EXCEPT`는 NULL끼리 같다고 치지만 `ON`의 등호는 그렇지 않다.
:::

::: info 학습 목표
- 두 결과를 옆으로 이을지 아래로 붙일지 가려 JOIN과 UNION 가운데 고를 수 있다.
- UNION과 UNION ALL의 결과와 비용이 어떻게 다른지 설명할 수 있다.
- 컬럼의 수, 자리, 타입이 맞지 않는 두 쿼리를 붙이면 어떤 일이 생기는지 예측할 수 있다.
- INTERSECT와 EXCEPT로 겹친 손님과 빠진 손님을 찾을 수 있다.
- FULL JOIN이 없는 MySQL에서 같은 결과를 내는 쿼리를 쓸 수 있다.
:::

::: tip 시작하기 전에
묶음을 거르는 `HAVING`은 [16장](/study/database/16-aggregation)에, 짝이 없는 행만 고르는 법과 직원과 부서를 이은 아홉 행은 [17장](/study/database/17-join)에 있다.
:::

전화를 다 돌린 소라는 연말 카드도 보내기로 했다. 지금까지 세 번 이상 주문한 오래된 손님에게는 고맙다는 카드를, 5월부터 가입한 새 손님에게는 반갑다는 카드를 보낸다. 앞의 명단은 주문을 세어야 나오고 뒤의 명단은 가입한 날만 보면 나오니 쿼리가 서로 다르다. 그런데 인쇄소는 명단을 한 장으로 달라고 한다.

두 결과를 엑셀에 이어 붙이는 방법이 먼저 떠오른다. 한 번이라면 그래도 되지만, 손으로 붙일 때마다 빠지거나 겹치는 줄이 생긴다. 17장에서 배운 JOIN을 쓰려고 해도 `ON`에 적을 것이 없다. 오래된 손님과 새 손님은 서로를 가리키지 않기 때문이다. 억지로 이으면 두 손님이 한 행에 나란히 놓일 뿐이다. 필요한 것은 옆으로 잇는 일이 아니라, 첫 명단 아래에 둘째 명단을 붙이는 일이다.

## 1. JOIN은 옆으로, UNION은 아래로

두 쿼리를 그대로 두고 사이에 `UNION ALL`이라고 적으면 된다. 누구에게 어느 카드를 보낼지도 알아야 하니, `SELECT`에 카드의 종류를 글자로 적어 넣었다. 이렇게 적은 글자는 그 쿼리가 내는 모든 행에 똑같이 들어간다.

```sql
SELECT m.id, m.name, '감사' AS card
FROM member m
JOIN orders o ON o.member_id = m.id
WHERE o.status <> 'canceled'
GROUP BY m.id, m.name
HAVING COUNT(*) >= 3
UNION ALL
SELECT id, name, '환영'
FROM member
WHERE joined_on >= '2026-05-01';
```

| id | name | card |
|---:|---|---|
| 1042 | 민지네 농장 | 감사 |
| 1043 | 초록영농조합 | 감사 |
| 1045 | 들꽃마을 | 환영 |
| 1046 | 바람골농장 | 환영 |

위의 두 행은 첫 쿼리에서, 아래의 두 행은 둘째 쿼리에서 왔다. 두 결과는 차례로 놓였을 뿐 짝을 짓거나 섞이지 않았다. JOIN과 견주어 그리면 자라는 방향이 다르다.

![JOIN은 두 테이블의 칸을 이어 넓은 두 행을 만들고, UNION ALL은 두 명단의 행을 쌓아 네 행을 만드는 모습](/images/study-database/19-side-down-light.png)
![JOIN은 두 테이블의 칸을 이어 넓은 두 행을 만들고, UNION ALL은 두 명단의 행을 쌓아 네 행을 만드는 모습](/images/study-database/19-side-down-dark.png)

JOIN의 결과에서는 한 행이 짝 하나였다. 주문의 칸 옆에 회원의 칸이 이어져 행이 넓어진다. UNION의 결과에서는 한 행이 어느 한쪽 명단에 있던 행 그대로다. 칸의 수는 변하지 않고 행이 늘어난다. 짝을 찾지 않으니 `ON`도 없다.

같은 테이블에서 조건만 다르게 뽑는 것이라면 이렇게까지 하지 않아도 된다. 조건 둘을 `OR`로 이으면 쿼리 하나로 끝난다. `UNION ALL`은 지금처럼 뽑는 방법이 서로 다른 결과나, 서로 다른 테이블에서 온 결과를 한데 모을 때 쓴다.

이렇게 두 쿼리의 결과를 통째로 합치거나 견주어 빼는 것을 **집합 연산**(set operation)이라고 한다. 정보처리기사에서는 `UNION`, `UNION ALL`, `INTERSECT`, `EXCEPT`를 묶어 집합 연산자(set operator)라고 부른다. 넷은 저마다 남기는 행이 다르다. 나머지 셋도 하나씩 만나 보자.

## 2. 겹친 행을 지우는 데 드는 비용

카드가 몇 장 남아서, 이번 달에 주문한 손님에게도 고맙다는 카드를 보내기로 했다. 오래된 손님의 명단 아래에 12월에 주문한 손님의 명단을 붙인다. 이번에는 맨 끝에 `ORDER BY`를 적어, 붙인 결과를 번호로 세웠다. 붙이고 나면 `m`이라는 별칭은 남지 않으므로 `m.id`가 아니라 `id`라고 적는다.

```sql
SELECT m.id, m.name
FROM member m
JOIN orders o ON o.member_id = m.id
WHERE o.status <> 'canceled'
GROUP BY m.id, m.name
HAVING COUNT(*) >= 3
UNION ALL
SELECT m.id, m.name
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.ordered_at >= '2026-12-01'
ORDER BY id;
```

| id | name |
|---:|---|
| 1042 | 민지네 농장 |
| 1042 | 민지네 농장 |
| 1043 | 초록영농조합 |
| 1044 | 햇살농협 |

민지네 농장이 두 번 나왔다. 네 번이나 주문한 오래된 손님이면서 12월에도 주문했기 때문이다. 이대로 넘기면 같은 카드가 두 장 간다. `UNION ALL`에서 `ALL`을 빼고 `UNION`이라고만 적으면 1042번이 하나로 줄어 세 행이 나온다.

`UNION`은 두 결과를 붙인 다음 똑같은 행을 하나만 남긴다. 붙인 결과 전체에 13장의 `DISTINCT`를 건 것과 같다. 그래서 두 명단 사이에서 겹친 행만이 아니라 한 명단 안에서 되풀이된 행도 지우고, NULL끼리는 같은 값으로 친다.

똑같은 행이란 모든 칸이 같은 행이다. 1절처럼 카드의 종류를 적는 칸이 있고 두 명단에 서로 다른 글자를 넣었다면, 민지네 농장의 두 행은 그 칸이 달라 둘 다 남는다. 거꾸로 칸을 너무 줄여도 탈이 난다. 새해가 되면 이름이 언덕농원인 회원이 둘이 되는데(6장), 이름만 뽑아 붙이면 두 농장이 한 행이 되어 카드가 한 장만 나간다. 번호를 함께 뽑아 둔 것은 그래서다.

글자가 같은지는 글자를 견주는 규칙인 콜레이션([8장](/study/database/08-number-text-types))에 달렸다. MySQL은 기본으로 대문자와 소문자를 같게 보므로 `Farm-1`과 `farm-1`도 하나로 줄이고, PostgreSQL은 둘 다 남긴다.

### 지울 것이 없어도 찾아본다

알아서 지워 주는 쪽이 안전해 보이니 늘 `UNION`을 쓰면 되지 않을까? 먼저 시간을 재 보았다. `shop_big`의 주문 100만 건을 2025년 것과 2026년 것으로 나눈 다음 도로 붙이는 쿼리다.

```sql
SELECT id, member_id, ordered_at, status
FROM orders
WHERE ordered_at < '2026-01-01'
UNION
SELECT id, member_id, ordered_at, status
FROM orders
WHERE ordered_at >= '2026-01-01';
```

화면에 찍는 시간을 빼면 `UNION`은 1.7초, `UNION ALL`로 바꾼 것은 0.65초가 걸렸다. PostgreSQL에서는 0.83초와 0.1초로 차이가 더 벌어진다. 주문 번호가 저마다 다르니 겹친 행이 있을 리 없고, 실제로 지워진 행도 없다. 그래도 `UNION`이라고 적은 이상 데이터베이스는 정말 없는지 찾아본다. 100만 행을 한곳에 모아 두고, 새 행이 올 때마다 이미 있는 것인지 확인하는 것이다. 이번에는 모아 둘 것이 메모리에 다 들어가지 않아 디스크까지 썼다. `UNION ALL`은 모아 둘 필요 없이 읽는 대로 내보낸다.

느린 것보다 더 나쁜 일도 있다. 지우면 안 되는 행까지 지우는 것이다. 18장에서 보았듯 언덕농원의 8월 주문과 10월 주문은 둘 다 90,000원이었다. 달마다 이름과 금액만 뽑은 두 결과를 `UNION`으로 붙이면, 이름도 금액도 같은 두 행이 하나로 준다. 그 결과를 더하면 90,000원이 모자라는데 오류는 나지 않는다. 그러니 `UNION ALL`을 먼저 떠올리고, 지워야 할 겹침이 있을 때만 `ALL`을 뺀다.

## 3. 붙이려면 맞아야 하는 것

지난해에 처음 함께한 사람들에게는 카드에 작은 선물을 더하기로 했다. 손님도 있고 직원도 있으니 `member`와 `staff`에서 따로 뽑아 붙여야 한다. 회원에게서는 이름과 지역과 가입한 날을 뽑고, 직원에게는 지역이 없으니 이름과 들어온 날만 뽑았더니 오류가 났다.

```text
ERROR 1222 (21000): The used SELECT statements have a different number of columns
```

두 결과는 컬럼의 수가 같아야 붙는다. 한쪽에 칸이 하나 모자라면 어느 칸을 비워 두고 맞춰야 할지 알 수 없기 때문이다. 수만 맞추려고 지역 자리에 부서 번호인 `dept_id`를 넣어 보니 이번에는 MySQL이 받아 주었다. 그런데 결과의 지역 칸에는 강원 아래로 3과 2가 들어 있었다.

MySQL은 타입이 다른 두 컬럼을 만나면 양쪽을 다 담을 수 있는 타입을 골라 조용히 바꾼다. 여기서는 부서 번호를 글자로 바꾸어 지역 밑에 섞었다. PostgreSQL은 같은 쿼리를 거절한다.

```text
ERROR:  UNION types character varying and integer cannot be matched
```

막아 주는 편이 차라리 낫다. 섞인 채로 넘어가면 한참 뒤에 정렬이나 합계가 이상해지고 나서야 알게 된다. 글자가 된 번호는 10이 9보다 앞에 선다.

글자끼리 붙이는데 막히는 때도 있다. 두 컬럼의 콜레이션이 서로 다르면 어느 규칙으로 견줄지 정할 수 없어서, MySQL은 `Illegal mix of collations`, PostgreSQL은 `collation mismatch`라는 오류를 내기도 한다. 한쪽에 `COLLATE`를 적어 규칙을 맞추면 붙는다.

MySQL도 PostgreSQL도 막아 주지 않는 실수가 있다. 컬럼은 이름이 아니라 자리로 맞춘다. 첫째 칸은 첫째 칸끼리, 둘째 칸은 둘째 칸끼리 붙을 뿐이다. 한쪽에 `SELECT name, region`, 다른 쪽에 `SELECT region, name`이라고 적으면, 이름도 지역도 글자라서 아무 말 없이 이름 밑에 지역이 들어간다.

직원에게는 지역 대신 `'사내'`라는 글자를 넣기로 했다.

```sql
SELECT name, region, joined_on AS since
FROM member
WHERE joined_on >= '2025-01-01' AND joined_on < '2026-01-01'
UNION ALL
SELECT name, '사내', hired_on
FROM staff
WHERE hired_on >= '2025-01-01' AND hired_on < '2026-01-01'
ORDER BY since;
```

| name | region | since |
|---|---|---|
| 지우 | 사내 | 2025-04-21 |
| 민서 | 사내 | 2025-10-13 |
| 언덕농원 | 강원 | 2025-11-03 |

`ORDER BY`는 2절에서처럼 맨 끝에 한 번만 적는다. 이때 쓸 수 있는 이름은 첫 쿼리의 것뿐이다. 붙인 결과의 컬럼 이름을 첫 쿼리에서 가져오기 때문이다. `ORDER BY hired_on`이라고 적으면 그런 컬럼이 없다는 오류가 난다. 그래서 첫 쿼리에서 양쪽에 두루 맞는 이름을 지어 주는 것이 좋다. 여기서는 `since`라고 지었다.

### 저마다 잘라서 붙이기

저마다 정렬해 몇 행만 고른 다음 붙이고 싶을 때도 있다. 가장 최근에 가입한 회원 한 곳과 가장 최근에 들어온 직원 한 사람을 뽑아 보자.

```sql
(SELECT name, joined_on AS since
 FROM member
 ORDER BY joined_on DESC
 LIMIT 1)
UNION ALL
(SELECT name, hired_on
 FROM staff
 ORDER BY hired_on DESC
 LIMIT 1);
```

| name | since |
|---|---|
| 바람골농장 | 2026-08-30 |
| 민서 | 2025-10-13 |

괄호를 빼면 문법 오류가 난다. 괄호 속의 정렬은 `LIMIT`이 어느 행을 고를지 정하는 데까지만 쓰이고, 붙인 뒤의 차례를 정해 주지는 않는다. 차례가 중요하면 괄호 밖 맨 끝에 `ORDER BY`를 한 번 더 적는다. `LIMIT` 없이 괄호 속에 `ORDER BY`만 적으면 MySQL은 그 정렬을 [아예 하지 않는다](https://dev.mysql.com/doc/refman/8.4/en/set-operations.html). 같은 쿼리가 PostgreSQL에서는 정렬된 채로 나오기도 하니, 한쪽에서 맞아 보인다고 믿지 않는다.

## 4. 겹친 것과 빠진 것: INTERSECT와 EXCEPT

카드 명단을 들여다보던 소라에게 궁금한 것이 생겼다. 오래된 손님인데 이번 달에는 주문하지 않은 곳이 어디일까? 발길이 뜸해진 손님이라면 카드에 한마디를 더 적고 싶다. 답은 2절의 두 명단 안에 있다. 첫 명단에서, 둘째 명단에도 있는 손님을 빼면 된다. `UNION ALL`이 있던 자리에 `EXCEPT`를 적는다.

```sql
SELECT m.id, m.name
FROM member m
JOIN orders o ON o.member_id = m.id
WHERE o.status <> 'canceled'
GROUP BY m.id, m.name
HAVING COUNT(*) >= 3
EXCEPT
SELECT m.id, m.name
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.ordered_at >= '2026-12-01';
```

| id | name |
|---:|---|
| 1043 | 초록영농조합 |

11월에 주문하고는 소식이 없는 초록영농조합이다. 같은 자리에 `INTERSECT`를 적으면 두 명단에 모두 있는 민지네 농장만 나온다. 수학에서 배운 합집합, 교집합, 차집합이 차례로 `UNION`, `INTERSECT`, `EXCEPT`다. [27장](/study/database/27-relational-algebra)에서 기호로 다시 만난다. 두 명단은 그대로 두고 연산자만 바꾸면 남는 행이 이렇게 달라진다.

![오래된 손님과 이번 달 손님 명단에 UNION ALL, UNION, INTERSECT, EXCEPT를 걸어 남은 행](/images/study-database/19-four-ops-light.png)
![오래된 손님과 이번 달 손님 명단에 UNION ALL, UNION, INTERSECT, EXCEPT를 걸어 남은 행](/images/study-database/19-four-ops-dark.png)

앞의 셋은 두 명단의 자리를 바꿔도 같은 행이 나온다. `EXCEPT`에는 방향이 있다. 앞의 명단에서 뒤의 명단을 빼는 것이라, 자리를 바꾸면 이번 달에 주문했지만 아직 세 번을 채우지 않은 햇살농협이 나온다. 남기고 싶은 쪽을 앞에 적는다.

견주는 방법은 `UNION`과 같다. 모든 칸이 같아야 같은 행이고, NULL끼리는 같은 값으로 치고, 결과에서 겹친 행은 하나로 줄인다. 그래서 견줄 칸만 뽑는 것이 중요하다. 두 달의 손님을 견주면서 주문 번호까지 뽑으면, 두 달 모두 산 손님이라도 번호가 달라 서로 다른 행이 되고 하나도 빠지지 않는다.

셋 이상을 이을 때 MySQL과 PostgreSQL은 `INTERSECT`를 [먼저 셈한다](https://www.postgresql.org/docs/18/queries-union.html). 더하기와 곱하기가 섞인 식에서 곱하기를 먼저 하는 것과 같다. 하지만 오라클처럼 [적힌 차례대로](https://docs.oracle.com/en/database/oracle/oracle-database/23/sqlrf/The-UNION-ALL-INTERSECT-MINUS-Operators.html) 셈하는 데이터베이스도 있으니, 섞어 쓸 때는 괄호로 차례를 밝혀 두는 것이 안전하다. 오라클에서는 `EXCEPT`를 `MINUS`라고도 적는다. 책이나 시험 문제에서 `MINUS`를 만나면 `EXCEPT`로 읽으면 된다.

MySQL에는 `INTERSECT`와 `EXCEPT`가 [8.0.31부터](https://dev.mysql.com/doc/relnotes/mysql/8.0/en/news-8-0-31.html) 들어 있다. 그보다 낮은 판에서는 `INTERSECT` 대신 두 명단을 `JOIN`해 `DISTINCT`를 붙이고, `EXCEPT` 대신 17장처럼 `LEFT JOIN`과 `IS NULL`을 쓴다. `LEFT JOIN`은 `ON`에 적은 것만 견주므로, 가입한 날처럼 견주지 않을 컬럼도 함께 보여 줄 수 있다. 그 대신 겹친 행을 하나로 줄여 주지 않고, `ON`의 등호는 12장에서 본 대로 NULL끼리 같다고 치지 않는다. 없는 것을 찾는 여러 방법은 [21장](/study/database/21-exists-in)에서 나란히 놓고 고른다.

## 5. MySQL에서 FULL JOIN 만들기

17장에서 미뤄 둔 일이 하나 있다. 조직도에는 부서가 없는 유진도, 직원이 없는 기획도 있어야 했다. PostgreSQL은 `FULL JOIN`으로 아홉 행을 한 번에 내주었지만 MySQL에는 그 문법이 없다. 이제는 가진 것을 붙여서 만들 수 있다.

`staff`를 왼쪽에 두고 `LEFT JOIN`하면 유진까지 여덟 행이 나온다. 모자란 것은 기획 한 행이다. 이 한 행은 `dept`를 왼쪽에 두고, 17장에서 쿠폰을 받을 회원을 찾을 때처럼 짝이 없는 행만 고르면 나온다. 두 결과를 `UNION ALL`로 붙인다.

```sql
SELECT s.name AS staff, d.name AS dept
FROM staff s
LEFT JOIN dept d ON s.dept_id = d.id
UNION ALL
SELECT s.name, d.name
FROM dept d
LEFT JOIN staff s ON s.dept_id = d.id
WHERE s.id IS NULL;
```

| staff | dept |
|---|---|
| 유진 | NULL |
| 소라 | 운영 |
| 준호 | 재배 |
| 하은 | 운영 |
| 도윤 | 재배 |
| 서연 | 배송 |
| 지우 | 배송 |
| 민서 | 재배 |
| NULL | 기획 |

17장에서 PostgreSQL로 얻은 것과 같은 아홉 행이다. 둘째 쿼리의 `WHERE`가 하는 일은 그림으로 보면 분명하다.

![직원을 모두 남긴 여덟 행과, 부서를 모두 남긴 여덟 행 가운데 기획 한 행만 붙어 아홉 행이 되는 모습](/images/study-database/19-full-join-light.png)
![직원을 모두 남긴 여덟 행과, 부서를 모두 남긴 여덟 행 가운데 기획 한 행만 붙어 아홉 행이 되는 모습](/images/study-database/19-full-join-dark.png)

오른쪽의 흐린 일곱 행은 짝이 있는 행이라 첫 쿼리에서 이미 나왔다. `WHERE s.id IS NULL`을 빠뜨리면 이 일곱이 한 번씩 더 붙어 열여섯 행이 된다.

겹친 것을 지워 주는 `UNION`으로 붙이면 `WHERE`가 없어도 되지 않을까? 지금은 그래도 아홉 행이 나온다. 하지만 운영 부서에 하은이라는 직원이 한 명 더 들어오면 어긋난다. 두 하은은 이름도 부서도 같아서 똑같은 행이 되고, `UNION`은 한 사람을 지운다. 겹칠 행을 먼저 걸러 내고 `UNION ALL`로 붙이면 이런 일이 없다.

### 오류 없이 틀리는 FULL

MySQL에서 `FULL JOIN`을 그냥 적으면 어떻게 될까? 17장의 쿼리를 그대로 돌리면 문법 오류가 난다. 그런데 테이블에 별칭을 붙이지 않으면 오류가 사라지기도 한다.

```sql
SELECT COUNT(*)
FROM staff
FULL JOIN dept ON dept_id = dept.id;
```

PostgreSQL은 9, MySQL은 7이라고 답한다. MySQL의 JOIN에는 `FULL`이라는 낱말이 없다. 그래서 `orders o`의 `o`를 별칭으로 읽듯, `staff` 다음에 온 `FULL`도 `staff`의 별칭으로 읽는다. 그러고 나면 남는 것은 그냥 `JOIN`이라 짝이 있는 일곱 행만 센다. 다른 데이터베이스에서 쓰던 쿼리를 MySQL로 옮길 때는 `FULL`부터 찾아본다.

## 6. 직접 써 보기

돌리기 전에 두 쿼리가 저마다 몇 행을 내는지 적고, 붙이거나 뺀 뒤에 몇 행이 될지 셈해 본다.

### 지난달에 사고 이번 달에 사지 않은 회원

11월에는 주문했지만 12월에는 주문하지 않은 회원의 번호와 이름을 보여라.

::: details 답 보기
```sql
SELECT m.id, m.name
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.ordered_at >= '2026-11-01' AND o.ordered_at < '2026-12-01'
EXCEPT
SELECT m.id, m.name
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.ordered_at >= '2026-12-01' AND o.ordered_at < '2027-01-01'
ORDER BY id;
```

| id | name |
|---:|---|
| 1043 | 초록영농조합 |
| 1046 | 바람골농장 |

11월에 주문한 두 곳이 그대로 나왔다. 두 달 모두 산 회원이 없어 빠진 것도 없다는 뜻이고, `EXCEPT`를 `INTERSECT`로 바꾸면 한 행도 나오지 않는다. 두 쿼리의 자리를 바꾸면 이번 달에 새로 주문한 민지네 농장과 햇살농협이 나온다.
:::

### 지금과 다른 값에 팔린 상품

`order_item`의 `price`는 팔 때의 값이고 `product`의 `price`는 지금의 값이다. 지금과 다른 값에 팔린 적이 있는 상품의 번호와 그때의 값을 찾아라. JOIN은 쓰지 않는다.

::: details 답 보기
```sql
SELECT product_id, price
FROM order_item
EXCEPT
SELECT id, price
FROM product;
```

| product_id | price |
|---:|---:|
| 1 | 1100 |

토마토 모종이 1,100원에 팔린 적이 있다. 번호와 값을 함께 견주므로, 번호가 같아도 값이 다르면 빠지지 않고 남는다. 같은 번호와 값이 `order_item`에 여러 번 나와도 저절로 하나로 줄어드니 `DISTINCT`를 붙일 필요도 없다.
:::

### 맨 아래에 합계 붙이기

상품의 종류마다 매출을 구하고, 맨 아래에 합계를 한 행 붙여라. 취소한 주문은 뺀다.

::: details 답 보기
```sql
SELECT p.kind, SUM(i.qty * i.price) AS sales
FROM order_item i
JOIN orders o ON i.order_id = o.id
JOIN product p ON i.product_id = p.id
WHERE o.status <> 'canceled'
GROUP BY p.kind
UNION ALL
SELECT '합계', SUM(i.qty * i.price)
FROM order_item i
JOIN orders o ON i.order_id = o.id
WHERE o.status <> 'canceled'
ORDER BY sales;
```

| kind | sales |
|---|---:|
| 도구 | 9000 |
| 비료 | 316500 |
| 모종 | 1671000 |
| 합계 | 1996500 |

합계는 어느 종류의 매출보다 크니 매출로 세우면 맨 아래에 온다. 18장에서 구한 1,996,500원과도 맞는다. 둘째 쿼리에서 취소한 주문을 빼는 조건을 빠뜨리면 합계만 200,000원 커진다. 16장의 `ROLLUP`으로도 같은 합계가 나오는데, 그때는 첫 칸이 '합계'가 아니라 NULL이다. 묶는 기준이 둘 이상일 때 소계까지 내는 모양은 [67장](/study/database/67-olap-columnar)에 있다.
:::

::: tip 핵심 정리
- JOIN은 짝을 찾아 칸을 옆으로 잇고, 집합 연산은 두 결과의 행을 아래로 붙이거나 견주어 뺀다.
- `UNION ALL`은 붙이기만 하고 `UNION`은 모든 칸이 같은 행을 하나만 남긴다. 지워야 할 겹침이 있을 때만 `UNION`을 쓴다.
- 두 쿼리는 컬럼의 수와 타입이 맞아야 하고, 이름이 아니라 자리로 붙는다. 결과의 이름은 첫 쿼리에서 오고 정렬은 맨 끝에 한 번 적는다.
- `INTERSECT`는 양쪽에 모두 있는 행을, `EXCEPT`는 앞에만 있는 행을 남긴다. `EXCEPT`는 자리를 바꾸면 답이 달라진다.
- MySQL에서는 방향을 바꾼 `LEFT JOIN` 둘을 `UNION ALL`로 붙여 FULL JOIN을 만든다. 둘째 쿼리에는 짝이 없는 행만 남긴다.
:::

## 문제로 확인하기

::: quiz 확인
상품 여덟 가지 가운데 값이 3,000원보다 싼 것은 모종 네 가지이고, 재고가 0인 것은 도구인 물뿌리개 하나다. 다음 쿼리의 결과는 몇 행인가?

```sql
SELECT kind
FROM product
WHERE price < 3000
UNION
SELECT kind
FROM product
WHERE stock = 0;
```

답: 2 | 2행 | 2개 | 둘

첫 쿼리는 "모종"을 네 번, 둘째 쿼리는 "도구"를 한 번 내놓는다. `UNION`은 두 결과 사이에서 겹친 행만이 아니라 한 결과 안에서 되풀이된 행도 지우므로, "모종" 하나와 "도구" 하나가 남는다.

5라고 답했다면 `UNION ALL`의 결과를 센 것이다.
:::

::: quiz 확인
직원과 회원을 함께한 지 오래된 차례로 세우려고 아래 쿼리를 썼더니, `joined_on`이라는 컬럼이 없다는 오류가 났다. 까닭은 무엇인가?

```sql
SELECT name, hired_on
FROM staff
UNION ALL
SELECT name, joined_on
FROM member
ORDER BY joined_on;
```

1. 집합 연산으로 붙인 결과는 정렬할 수 없다
2. 두 쿼리의 컬럼 이름이 달라서 붙일 수 없다
3. `ORDER BY`는 쿼리마다 하나씩 적어야 한다
4. 붙인 결과의 컬럼 이름은 첫 쿼리를 따라 `hired_on`이다

답: 4

결과의 이름은 첫 쿼리에서 온다. `ORDER BY hired_on`으로 고치거나, 첫 쿼리에 `hired_on AS since`라고 이름을 지어 주고 `ORDER BY since`로 세운다.

컬럼은 이름이 아니라 자리로 맞추므로 이름이 달라도 붙는 데는 문제가 없다. 3번처럼 괄호 없이 쿼리마다 `ORDER BY`를 적으면 오히려 문법 오류가 난다.
:::

::: quiz 확인
`product`에는 상품이 8행, `order_item`에는 주문에 담긴 상품이 21행 있다. 한 번도 팔리지 않은 상품은 8번 물뿌리개뿐이다. 다음 쿼리의 결과는 몇 행인가?

```sql
SELECT product_id
FROM order_item
EXCEPT
SELECT id
FROM product;
```

답: 0 | 0행 | 0개 | 없다 | 없음

`order_item`의 `product_id`는 `product`를 가리키는 외래 키라서, 거기 적힌 번호는 모두 `product`에도 있다. 앞의 결과에서 그 번호를 모두 빼면 남는 것이 없다.

1이라고 답했다면 방향을 거꾸로 읽은 것이다. 팔린 적 없는 상품을 찾으려면 두 쿼리의 자리를 바꿔, `product`의 번호에서 `order_item`의 번호를 뺀다. 그러면 8번 한 행이 남는다.
:::

## 다음 챕터

[쿼리 속의 쿼리: 서브쿼리](/study/database/20-subquery)에서는 두 결과를 붙이는 대신 한 쿼리를 다른 쿼리 안에 넣는다. 18장에서 괄호로 감싸 이었던 쿼리도 거기서 제대로 배운다.
