---
title: "이름 붙인 쿼리: CTE와 재귀"
description: "괄호가 겹친 쿼리를 WITH로 풀어 위에서 아래로 읽히게 고치고, 재귀로 조직도를 끝까지 따라 내려간다. 재귀가 끝나지 않는 때를 알아보고, 데이터베이스가 이름 붙인 쿼리를 몇 번 계산하는지 재 본다."
date: 2026-12-24
tags: [데이터베이스, SQL, CTE, 재귀]
prev: /study/database/21-exists-in
next: /study/database/23-window-ranking
---

# 이름 붙인 쿼리: CTE와 재귀

## 면접 질문

::: details Q1. (기본) CTE란 무엇이고, FROM에 넣는 서브쿼리와 무엇이 다른가?
쿼리 앞의 `WITH`에서 이름을 붙여 두고, 그 아래에서 테이블처럼 쓰는 쿼리다. 하는 일은 `FROM`에 괄호로 넣은 서브쿼리와 같다. 다른 것은 셋이다. 일하는 순서대로 위에서 아래로 적을 수 있고, 같은 결과를 이름으로 여러 번 부를 수 있고, `WITH RECURSIVE`로 자기 자신을 불러 조직도처럼 층이 있는 데이터를 따라갈 수 있다. 이름은 그 쿼리가 끝나면 사라진다. 여러 쿼리가 함께 쓸 이름이 필요하면 뷰를 만든다.
:::

::: details Q2. (기본) 재귀 CTE는 어떤 순서로 실행되는가?
`UNION ALL` 위의 쿼리가 먼저 돌아 첫 행을 만든다. 그다음 아래의 쿼리가 방금 나온 행을 받아 새 행을 만들고, 그 새 행을 다시 받아 되풀이한다. 새 행이 하나도 나오지 않으면 멈추고, 그동안 나온 행을 모두 모은 것이 결과다. 아래의 쿼리가 받는 것은 쌓인 전부가 아니라 바로 앞 바퀴에서 나온 행뿐이다.
:::

::: details Q3. (기본) 직원 테이블에 관리자의 번호만 적혀 있다. 준호와 그 아래의 모든 직원을 찾는 쿼리를 써 보라.
첫 행을 준호로 잡고, 방금 찾은 사람을 관리자로 둔 직원을 되풀이해 찾는다.

```sql
WITH RECURSIVE org AS (
  SELECT id, name
  FROM staff
  WHERE name = '준호'
  UNION ALL
  SELECT s.id, s.name
  FROM staff s
  JOIN org ON s.manager_id = org.id
)
SELECT name
FROM org;
```

몇 층인지 몰라도 되고, 층이 늘어도 쿼리를 고치지 않는다. 앱에서 한 층씩 되물으면 층마다 쿼리를 보내야 한다.
:::

::: details Q4. (심화) 재귀 CTE가 끝나지 않는 것은 어떤 때이고 어떻게 막는가?
새 행이 계속 나오는 때다. 날짜나 수를 늘려 가면서 멈출 조건을 빠뜨렸거나, 두 직원이 서로를 관리자로 가리키는 것처럼 데이터가 돌고 도는 경우다. 앞의 것은 조건을 적으면 되고, 뒤의 것은 `UNION`으로 이미 나온 행을 버리거나 깊이에 한도를 둔다. MySQL은 되풀이가 1,000번을 넘으면 오류를 내고 멈춘다. PostgreSQL에는 이런 한도가 없어서 처음 시험할 때는 `statement_timeout`을 걸어 둔다.
:::

::: details Q5. (심화) CTE를 쓰면 서브쿼리보다 느린가?
대개 차이가 없다. 데이터베이스는 CTE를 그 자리에 풀어 넣거나, 한 번 계산해 임시 테이블에 두고 읽는다. MySQL은 괄호로 적은 서브쿼리와 같은 규칙으로 둘 가운데 하나를 고르고, PostgreSQL은 한 번 부르면 풀어 넣고 두 번부터는 계산해 둔다. 무거운 집계를 두 번 써야 한다면 한 번만 계산하는 CTE가 오히려 빠르다. CTE는 느리다는 말은 무엇이든 따로 계산해 두던 PostgreSQL 11까지의 이야기다.
:::

::: info 학습 목표
- 괄호가 겹친 쿼리를 `WITH`로 풀어, 일하는 순서대로 읽히게 고쳐 쓸 수 있다.
- 재귀 CTE로 몇 층인지 모르는 조직도를 끝까지 따라갈 수 있다.
- 재귀가 끝나지 않는 두 경우를 설명하고 저마다 막는 법을 고를 수 있다.
- 이름 붙인 쿼리를 데이터베이스가 한 번 계산해 두는 때와 그 자리에 풀어 넣는 때를 구별할 수 있다.
:::

::: tip 시작하기 전에
쿼리의 결과를 `FROM`에 넣는 법은 [20장](/study/database/20-subquery)에, 테이블을 자기 자신과 잇는 법은 [18장](/study/database/18-join-pitfalls)에 있다.
:::

새해부터 모종 가게에 회원 등급을 두기로 했다. 지금까지 산 금액이 40만 원 이상이면 열매, 10만 원 이상이면 줄기, 그보다 적으면 씨앗이다. 등급마다 회원이 몇 명이고 모두 얼마를 샀는지 보려면 할 일이 셋이다. 회원마다 산 금액을 더하고, 그 금액으로 등급을 매기고, 등급마다 묶어서 센다. 소라는 20장에서 배운 대로 앞 단계의 결과를 괄호에 넣어 `FROM`에 두었다.

```sql
SELECT grade, COUNT(*) AS members, SUM(amount) AS total
FROM (
  SELECT name, amount,
    CASE
      WHEN amount >= 400000 THEN '열매'
      WHEN amount >= 100000 THEN '줄기'
      ELSE '씨앗'
    END AS grade
  FROM (
    SELECT m.name, COALESCE(SUM(i.qty * i.price), 0) AS amount
    FROM member m
    LEFT JOIN orders o ON o.member_id = m.id AND o.status <> 'canceled'
    LEFT JOIN order_item i ON i.order_id = o.id
    GROUP BY m.id, m.name
  ) spent
) graded
GROUP BY grade
ORDER BY total DESC;
```

| grade | members | total |
|---|---:|---:|
| 열매 | 3 | 1771500 |
| 줄기 | 1 | 180000 |
| 씨앗 | 2 | 45000 |

답은 맞다. 곤란해진 것은 며칠 뒤, 등급마다 전체 매출의 몇 퍼센트를 차지하는지도 보고 싶어졌을 때다. 쿼리를 다시 연 소라는 자기가 쓴 것인데도 어디부터 읽어야 할지 몰라 한참을 들여다보았다. 첫 줄의 `grade`가 무엇인지 알려면 괄호 안으로 들어가야 하고, 거기 나오는 `amount`가 무엇인지 알려면 한 겹 더 들어가야 한다. 게다가 퍼센트를 내려면 전체 매출이 있어야 한다. 그러자면 가장 안쪽의 다섯 줄을 통째로 한 번 더 적어야 할 판이다.

## 1. 괄호 속 쿼리를 위로 꺼내기

이 쿼리가 읽기 힘든 것은 적힌 순서와 일하는 순서가 거꾸로이기 때문이다. 맨 먼저 할 일이 가장 안쪽 괄호에 있고, 맨 나중에 할 일이 첫 줄에 있다. 그렇다면 안쪽 쿼리를 꺼내 맨 위에 두고, 원래 있던 자리에서는 이름으로 부르면 된다. 가장 안쪽 것부터 꺼내 보자.

```sql
WITH spent AS (
  SELECT m.name, COALESCE(SUM(i.qty * i.price), 0) AS amount
  FROM member m
  LEFT JOIN orders o ON o.member_id = m.id AND o.status <> 'canceled'
  LEFT JOIN order_item i ON i.order_id = o.id
  GROUP BY m.id, m.name
)
SELECT name, amount
FROM spent
WHERE amount >= 400000
ORDER BY amount DESC;
```

| name | amount |
|---|---:|
| 초록영농조합 | 721000 |
| 햇살농협 | 617500 |
| 민지네 농장 | 433000 |

열매 등급이 될 세 회원이 나왔다. `WITH spent AS ( … )`는 괄호 안의 결과를 `spent`라고 부르겠다는 말이고, 그 아래의 `SELECT`는 이 이름을 테이블처럼 쓴다. `FROM`에 적고, `WHERE`로 거르고, 필요하면 다른 테이블과 JOIN해도 된다. 이렇게 쿼리 앞에서 이름을 붙여 두고 쓰는 쿼리를 **CTE**(Common Table Expression)라고 한다. 우리말로는 공통 테이블 식이다.

괄호 안은 처음의 쿼리에서 한 글자도 바꾸지 않았다. 주문이 없는 들꽃마을도 0원으로 남기려고 LEFT JOIN을 썼고, 취소된 주문을 빼는 조건은 18장에서 본 대로 `ON`에 두었다. 달라진 것은 자리뿐이다. 남은 괄호까지 꺼내면 쿼리의 모양은 그림의 오른쪽처럼 바뀐다.

![괄호로 적으면 먼저 할 일이 가장 안쪽에 있고, WITH로 적으면 세 단계가 위에서 아래로 놓이는 모습](/images/study-database/22-read-order-light.png)
![괄호로 적으면 먼저 할 일이 가장 안쪽에 있고, WITH로 적으면 세 단계가 위에서 아래로 놓이는 모습](/images/study-database/22-read-order-dark.png)

번호는 일하는 순서다. 왼쪽을 위에서부터 읽으면 3번을 먼저 만나고, 1번까지 내려갔다가 다시 되짚어 나와야 한다. 오른쪽은 읽는 순서가 곧 일하는 순서다.

### 이름은 이 쿼리 안에서만 산다

`spent`라는 테이블이 새로 생긴 것은 아니다. 저장되는 것이 없고, 이름도 쿼리가 끝나면 사라진다. 바로 다음에 `SELECT * FROM spent;`를 돌리면 그런 테이블이 없다고 한다.

```text
ERROR 1146 (42S02): Table 'shop.spent' doesn't exist
```

그래서 다 쓰고 치울 것도 없다. 거꾸로 여러 쿼리가 두고두고 함께 쓸 이름이 필요하면, 데이터베이스에 저장되는 뷰를 만든다. [25장](/study/database/25-views)에서 배운다.

## 2. 여러 단계로 나눠 쓰기

이제 남은 괄호를 꺼내면서 퍼센트까지 구해 보자. CTE가 여럿이면 쉼표로 잇는다. `WITH`는 맨 앞에 한 번만 적는다.

```sql
WITH spent AS (
  SELECT m.name, COALESCE(SUM(i.qty * i.price), 0) AS amount
  FROM member m
  LEFT JOIN orders o ON o.member_id = m.id AND o.status <> 'canceled'
  LEFT JOIN order_item i ON i.order_id = o.id
  GROUP BY m.id, m.name
),
graded AS (
  SELECT name, amount,
    CASE
      WHEN amount >= 400000 THEN '열매'
      WHEN amount >= 100000 THEN '줄기'
      ELSE '씨앗'
    END AS grade
  FROM spent
)
SELECT grade, COUNT(*) AS members, SUM(amount) AS total,
  ROUND(100 * SUM(amount) / (SELECT SUM(amount) FROM spent), 1) AS pct
FROM graded
GROUP BY grade
ORDER BY total DESC;
```

| grade | members | total | pct |
|---|---:|---:|---:|
| 열매 | 3 | 1771500 | 88.7 |
| 줄기 | 1 | 180000 | 9.0 |
| 씨앗 | 2 | 45000 | 2.3 |

열매 등급 세 곳이 매출의 88.7퍼센트를 차지한다. 이 답이 나오기까지 회원 여섯 행이 거친 길을 그리면 단계마다 테이블이 하나씩 놓인다.

![회원 여섯 행에 금액이 붙고 등급이 붙은 다음, 등급마다 한 행씩 세 행으로 묶이는 과정](/images/study-database/22-grade-steps-light.png)
![회원 여섯 행에 금액이 붙고 등급이 붙은 다음, 등급마다 한 행씩 세 행으로 묶이는 과정](/images/study-database/22-grade-steps-dark.png)

`graded`의 마지막 줄을 보면 `FROM spent`다. 이렇게 뒤에 적은 CTE는 앞에서 붙인 이름을 부를 수 있다. [거꾸로는 안 된다](https://dev.mysql.com/doc/refman/8.4/en/with.html#common-table-expressions). `spent`가 `graded`를 부르면 아직 없는 이름이라 오류가 난다. 그래서 단계는 늘 위에서 아래로만 흐른다.

단계에 이름이 있으니 고치기가 쉽다. 열매의 기준을 50만 원으로 올리려면 `graded`의 숫자 하나만 바꾸면 된다. 틀린 곳을 찾기도 쉬워진다. 씨앗 두 곳이 누구인지 궁금하면, 위의 두 단계는 그대로 두고 마지막 `SELECT`만 `SELECT * FROM graded WHERE grade = '씨앗';`으로 바꿔 돌린다. 바람골농장과 들꽃마을이 나온다. 결과가 이상할 때도 이렇게 한 단계씩 들여다보면 어디서 어긋났는지 보인다.

### 같은 이름을 두 번 부르기

퍼센트를 구한 줄에는 `(SELECT SUM(amount) FROM spent)`가 들어 있다. 20장에서 본, 값 하나를 돌려주는 서브쿼리다. `graded`가 이미 부른 `spent`를 여기서 한 번 더 불렀다.

괄호로 적었다면 회원마다 금액을 더하는 다섯 줄이 두 곳에 있어야 했을 것이다. 같은 것이 두 곳에 있으면 언젠가 한쪽만 고치게 된다. 가령 취소된 주문을 빼는 조건을 한쪽에서 빠뜨리면 퍼센트를 다 더해도 100이 되지 않는다. 이름을 붙여 두면 고칠 곳이 하나뿐이라 이런 일이 생기지 않는다.

그런데 이름을 두 번 부르면 데이터베이스는 계산도 두 번 할까? 이 물음은 5절에서 직접 재어 답한다.

## 3. 조직도 따라 내려가기

이름을 붙이면 괄호로는 할 수 없던 일도 할 수 있다. 소라가 고치던 조직도로 돌아가 보자. 17장에서 직원마다 부서를 붙였고, 18장에서는 `manager_id`에 적힌 번호로 `staff`를 자기 자신과 이어 관리자의 이름을 붙였다. 남은 것은 누가 누구 아래인지, 맨 위에서부터 층층이 적는 일이다.

18장처럼 한 번 이어서는 한 층밖에 보지 못한다. 대표 유진에서 시작하면 바로 아래의 소라, 준호, 서연까지다. 그 아래를 보려면 한 번 더 잇고, 또 그 아래를 보려면 또 이어야 한다. 지금은 두 번이면 끝이지만, 지우 아래에 새 직원이 들어오는 날 쿼리를 고쳐야 한다. 몇 층인지 모르는 조직도를 몇 번 이을지 미리 적어 둘 수는 없다.

손으로 그린다면 어떻게 할까. 맨 위에 유진을 적는다. 그다음 방금 적은 사람을 관리자로 둔 직원을 찾아 아래에 적는다. 이 일을 되풀이하다가 더 적을 사람이 없으면 펜을 놓는다. SQL로도 똑같이 적을 수 있다.

```sql
WITH RECURSIVE org AS (
  SELECT id, name, 1 AS depth
  FROM staff
  WHERE manager_id IS NULL
  UNION ALL
  SELECT s.id, s.name, org.depth + 1
  FROM staff s
  JOIN org ON s.manager_id = org.id
)
SELECT name, depth
FROM org
ORDER BY depth, id;
```

| name | depth |
|---|---:|
| 유진 | 1 |
| 소라 | 2 |
| 준호 | 2 |
| 서연 | 2 |
| 하은 | 3 |
| 도윤 | 3 |
| 지우 | 3 |
| 민서 | 3 |

괄호 안에서 아직 다 만들지도 않은 `org`를 부르는 것이 낯설다. 이렇게 자기 자신을 다시 부르는 것을 재귀(recursion)라고 한다. 그래서 이런 CTE가 **재귀 CTE**이고, `WITH` 뒤에 `RECURSIVE`를 붙여 알린다.

괄호 안은 19장에서 배운 `UNION ALL`로 이은 두 토막이다. 위 토막은 첫 행을 만든다. 관리자가 없는 사람, 곧 유진이다. 아래 토막에는 되풀이할 일을 적는다. `org`에 있는 사람을 관리자로 둔 직원을 찾고, 깊이에 1을 더한다. 책에 따라 위 토막은 앵커 멤버, 아래 토막은 재귀 멤버라고 부른다.

### 한 바퀴씩 돌려 보면

여덟 행이 한꺼번에 나온 것 같지만 `org`는 한 층씩 채워진다.

![유진에서 시작해 1바퀴에 세 사람, 2바퀴에 네 사람이 들어오고 3바퀴에는 들어오는 사람이 없는 조직도](/images/study-database/22-org-rounds-light.png)
![유진에서 시작해 1바퀴에 세 사람, 2바퀴에 네 사람이 들어오고 3바퀴에는 들어오는 사람이 없는 조직도](/images/study-database/22-org-rounds-dark.png)

위 토막이 유진을 넣고 나면 아래 토막이 돌기 시작한다. 1바퀴에는 유진을 관리자로 둔 세 사람이 들어온다. 2바퀴에는 그 세 사람을 관리자로 둔 네 사람이 들어온다. 3바퀴에는 하은, 도윤, 민서, 지우를 관리자로 둔 사람을 찾는데 아무도 없다. 새로 들어온 행이 없으면 되풀이는 거기서 끝난다. 맨 아래의 `SELECT`는 그제야 여덟 행이 모인 `org`를 읽는다.

2바퀴에서 아래 토막이 보는 `org`에는 유진이 없다. 바퀴마다 보는 것은 쌓인 전부가 아니라 [바로 앞 바퀴에서 들어온 행뿐](https://dev.mysql.com/doc/refman/8.4/en/with.html#common-table-expressions-recursive)이다. 유진까지 다시 보았다면 소라를 두 번 적게 되었을 것이다.

쿼리 어디에도 몇 층인지 적지 않았다. 지우 아래에 새 직원이 들어와도 고칠 것이 없다. 3바퀴가 그 사람을 찾고, 4바퀴에서 끝날 뿐이다.

### 지나온 길 남기기

깊이만 보아서는 지우가 누구 아래인지 알 수 없다. 한 층 내려올 때마다 이름을 이어 붙이면 지나온 길이 남는다.

```sql
WITH RECURSIVE org AS (
  SELECT id, name, CAST(name AS CHAR(100)) AS path
  FROM staff
  WHERE manager_id IS NULL
  UNION ALL
  SELECT s.id, s.name, CONCAT(org.path, ' > ', s.name)
  FROM staff s
  JOIN org ON s.manager_id = org.id
)
SELECT path
FROM org
WHERE name = '지우';
```

답은 `유진 > 서연 > 지우`다. 유진에서 지우까지 가는 길에 서연이 있다.

`CAST(값 AS 타입)`은 값을 그 타입으로 바꾼다. 위 토막에서 이름을 백 글자까지 담는 `CHAR(100)`으로 바꾼 데는 까닭이 있다. MySQL은 컬럼에 담을 수 있는 길이를 [위 토막만 보고 정한다](https://dev.mysql.com/doc/refman/8.4/en/with.html#common-table-expressions-recursive). `name`은 스무 글자까지인 컬럼이라, 그대로 두면 `path`도 스무 글자가 한도다. 지금은 열두 글자라 괜찮지만 층이 깊어져 한도를 넘는 날 `Data too long for column 'path'` 오류가 난다. PostgreSQL에서는 `CAST(name AS TEXT)`라고 쓴다. 이쪽은 위 토막과 아래 토막의 타입이 다르면 짧은 이름이라도 처음부터 오류를 낸다.

이 방법은 조직도에만 쓰는 것이 아니다. 분류 안에 든 작은 분류도, 댓글에 달린 답글도 자기와 같은 테이블에 있는 다른 행을 가리킨다. 앱에서 한 층씩 되물으면 층마다 쿼리를 보내야 하지만, 재귀 CTE는 한 번에 끝까지 읽는다. 이런 데이터를 테이블에 담는 방법은 [29장](/study/database/29-logical-design)에서 고른다.

## 4. 달력 만들기와 끝나지 않는 재귀

재귀가 꼭 테이블의 행을 따라가야 하는 것도 아니다. 배송 담당이 12월 17일부터 21일까지 하루에 몇 건씩 주문이 들어왔는지 물었다. `orders`를 날짜로 묶으면 19일 한 행만 나온다. 주문이 없는 날도 0으로 보이려면 날짜의 목록이 먼저 있어야 한다. 18장에서는 달의 목록을 `orders`에서 뽑아 빈칸을 채웠지만 이번에는 그럴 수 없다. 주문이 없는 날은 `orders`에 날짜조차 없다. 그래서 목록을 직접 만든다. 첫날에서 시작해 하루씩 더해 가면 된다.

```sql
WITH RECURSIVE days AS (
  SELECT CAST('2026-12-17' AS DATE) AS day
  UNION ALL
  SELECT day + INTERVAL 1 DAY
  FROM days
  WHERE day < '2026-12-21'
)
SELECT days.day, COUNT(o.id) AS cnt
FROM days
LEFT JOIN orders o
  ON o.ordered_at >= days.day AND o.ordered_at < days.day + INTERVAL 1 DAY
GROUP BY days.day
ORDER BY days.day;
```

| day | cnt |
|---|---:|
| 2026-12-17 | 0 |
| 2026-12-18 | 0 |
| 2026-12-19 | 1 |
| 2026-12-20 | 0 |
| 2026-12-21 | 0 |

위 토막이 17일 한 행을 만들고, 아래 토막이 앞 바퀴의 날짜에 하루를 더한다. 따옴표 안의 날짜는 아직 글자라서 `CAST`로 날짜 타입으로 바꾸고 시작했다. MySQL은 글자인 채로 두어도 하루를 더해 주지만, PostgreSQL은 글자에 더할 수 없다며 오류를 낸다.

되풀이를 멈추게 하는 것은 `WHERE`다. 여기서 견주는 `day`는 새로 만들 날이 아니라 앞 바퀴에서 만든 날이다. 20일은 21일보다 앞이니 하루를 더해 21일을 만든다. 21일은 조건에 맞지 않아 새 행이 나오지 않고, 되풀이가 끝난다. `<`를 `<=`로 바꾸면 22일까지 나온다.

나머지는 이미 배운 것이다. 날짜를 왼쪽에 두고 LEFT JOIN해서 주문이 없는 날도 남겼고, `COUNT(*)` 대신 `COUNT(o.id)`로 세어 그런 날이 0이 되게 했다. `ON`의 두 조건은 그날 0시부터 다음 날 0시 앞까지라는 뜻이다. 하루가 아니라 `INTERVAL 1 MONTH`씩 더하면 달의 목록이 된다. 그러면 18장의 목록에서 빠지던 6월까지의 달도 0으로 채울 수 있다.

::: info PostgreSQL에서는
날짜나 수의 목록을 만들어 주는 [함수](https://www.postgresql.org/docs/18/functions-srf.html)가 있어 재귀를 쓰지 않아도 된다.

```sql
SELECT CAST(d AS DATE) AS day
FROM generate_series(DATE '2026-12-17', DATE '2026-12-21', INTERVAL '1 day') d;
```

재귀로 쓴다면 `day + INTERVAL 1 DAY`를 `day + 1`로 적는다.
:::

### 멈출 조건을 빠뜨리면

아래 토막의 `WHERE`를 지우면 22일, 23일, 24일이 끝없이 이어진다. 늘 새 행이 생기니 멈출 까닭이 없다. MySQL은 되풀이가 1,000번을 넘으면 포기하고 오류를 낸다.

```text
ERROR 3636 (HY000): Recursive query aborted after 1001 iterations. Try increasing @@cte_max_recursion_depth to a larger value.
```

잘못 쓴 쿼리가 서버를 붙들지 못하게 하는 [안전장치](https://dev.mysql.com/doc/refman/8.4/en/with.html#common-table-expressions-recursion-limits)다. 그런데 맞게 쓴 쿼리가 걸릴 때도 있다. 2026년부터 세 해 치 달력은 1,096일이라, 조건을 제대로 적어도 같은 오류가 난다. 그럴 때는 `SET SESSION cte_max_recursion_depth = 2000;`을 먼저 돌려, 지금 접속에서만 한도를 올린다.

PostgreSQL에는 이런 한도가 없다. 끝나지 않는 쿼리는 누가 취소할 때까지 돈다. 재귀를 처음 시험할 때는 먼저 `SET statement_timeout = '5s';`를 돌려, 5초가 지나면 저절로 취소되게 해 둔다.

### 서로를 가리키는 두 사람

3절의 조직도에는 멈출 조건을 적지 않았다. 더 내려갈 사람이 없으면 저절로 끝나기 때문이다. 그런데 데이터가 틀리면 이 믿음이 깨진다. 조직도를 고치다가 서연의 관리자를 지우로 잘못 적었다고 하자. 지우의 관리자는 그대로 서연이다. 이제 첫 행을 서연으로 바꿔 서연 아래의 사람을 찾으면, 서연 아래에서 지우가 나오고 지우 아래에서 다시 서연이 나온다. 바퀴마다 새 행이 생기니 끝나지 않는다. 이렇게 돌고 도는 연결을 순환(cycle)이라고 한다.

막는 방법은 둘이다. 하나는 `UNION ALL`을 `UNION`으로 바꾸는 것이다. `UNION`은 이미 나온 것과 똑같은 행을 버린다. 서연이 두 번째로 나오는 순간 새 행이 없어지므로 거기서 멈춘다. 그런데 모든 칸이 같아야 똑같은 행이다. `depth`를 함께 뽑으면 처음의 서연은 1, 두 번째 서연은 3이라 서로 다른 행이 되고, 되풀이는 끝나지 않는다.

그럴 때는 깊이에 한도를 둔다. 아래 토막에 `WHERE org.depth < 10`이라고 적으면 열 층에서 멈춘다. 이 가게의 조직도가 열 층을 넘을 일은 없으니 맞는 답이 잘려 나가지 않는다. 같은 이름이 되풀이해 나오면 데이터에 순환이 있다는 것도 알게 된다.

## 5. 한 번 계산해 둘까, 풀어 넣을까

2절에서 남겨 둔 물음이 있었다. 같은 이름을 두 번 부르면 계산도 두 번 할까. 회원이 여섯뿐인 `shop`에서는 티가 나지 않으니, 주문이 100만 건인 `shop_big`에서 주문을 가장 많이 한 회원을 찾아본다.

```sql
WITH per_member AS (
  SELECT member_id, COUNT(*) AS cnt
  FROM orders
  GROUP BY member_id
)
SELECT member_id, cnt
FROM per_member
WHERE cnt = (SELECT MAX(cnt) FROM per_member);
```

| member_id | cnt |
|---:|---:|
| 1 | 1923 |

회원마다 센 결과를 한 번은 거르는 데 쓰고, 한 번은 가장 큰 값을 구하는 데 썼다. 이 쿼리와, `per_member`가 있는 두 자리에 같은 쿼리를 괄호로 적은 것을 번갈아 여섯 번씩 돌려 가운데 값을 구했다.

| 적은 방법 | MySQL(초) | PostgreSQL(초) |
|---|---:|---:|
| `WITH`로 한 번 | 1.6 | 0.3 |
| 괄호로 두 번 | 3.2 | 0.6 |

괄호로 두 번 적은 쪽은 시간이 두 배다. 100만 행을 정말 두 번 셌기 때문이다. `WITH`로 적으면 [한 번만 세어 임시 테이블에 적어 두고](https://dev.mysql.com/doc/refman/8.4/en/derived-table-optimization.html) 그것을 두 번 읽는다.

그렇다고 언제나 임시 테이블을 만드는 것은 아니다. 이번에는 컬럼 셋만 고르는 CTE에서 주문 하나를 찾아보자.

```sql
WITH brief AS (
  SELECT id, member_id, ordered_at
  FROM orders
)
SELECT *
FROM brief
WHERE id = 900000;
```

| id | member_id | ordered_at |
|---:|---:|---|
| 900000 | 60643 | 2026-10-08 19:58:58 |

100만 행을 먼저 옮겨 적었다면 한참 걸렸을 텐데 0.03밀리초 만에 답이 나왔다. 데이터베이스가 `brief`라고 적힌 자리에 그 안의 쿼리를 풀어 넣었기 때문이다. 그러면 `orders`에서 900000번을 바로 찾는 쿼리가 된다.

![brief는 만들지 않고 한 행만 읽는 모습과, 한 번 센 per_member를 두고 두 번 읽는 모습](/images/study-database/22-merge-or-store-light.png)
![brief는 만들지 않고 한 행만 읽는 모습과, 한 번 센 per_member를 두고 두 번 읽는 모습](/images/study-database/22-merge-or-store-dark.png)

두 방법 가운데 무엇을 쓰는지는 데이터베이스가 정한다. 정하는 기준은 DBMS마다 다르다.

| CTE가 하는 일 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| 고르기만, 한 번 부름 | 풀어 넣기 | 풀어 넣기 |
| 고르기만, 두 번 부름 | 풀어 넣기 | 계산해 두기 |
| 묶거나 더함, 한 번 부름 | 계산해 두기 | 풀어 넣기 |
| 묶거나 더함, 두 번 부름 | 계산해 두기 | 계산해 두기 |
| 재귀 | 계산해 두기 | 계산해 두기 |

MySQL은 안에서 무엇을 하는지를 본다. 묶거나 더하거나 `LIMIT`으로 자르면 계산해 두고, 컬럼과 행을 고르기만 하면 풀어 넣는다. 괄호로 적은 서브쿼리도 같은 규칙을 따르므로, 한 번만 부를 때는 어느 쪽으로 적든 걸리는 시간이 같다. PostgreSQL은 [몇 번 부르는지](https://www.postgresql.org/docs/18/queries-with.html#QUERIES-WITH-CTE-MATERIALIZATION)를 본다. 한 번이면 풀어 넣고, 두 번부터는 계산해 둔다.

묶는 CTE를 풀어 넣는다고 묶고 세는 일이 없어지는 것은 아니다. 달라지는 것은 바깥의 조건이 안으로 들어갈 수 있다는 점이다. `per_member`를 한 번만 부르며 `WHERE member_id = 1`을 붙이면, PostgreSQL은 그 회원의 주문만 묶어 센다. MySQL도 계산해 두기 전에 이런 조건을 [안으로 밀어 넣는다](https://dev.mysql.com/doc/refman/8.4/en/derived-condition-pushdown-optimization.html). 묶는 기준에 건 조건이라면 어느 쪽에서든 100만 건을 다 묶지는 않는다.

조심할 것은 PostgreSQL에서 고르기만 하는 CTE를 두 번 부를 때다. 900000번 주문과 바로 다음 주문을 나란히 보려고 `brief`를 두 번 불렀더니 205밀리초가 걸렸다. 100만 행을 옮겨 적은 다음 거기서 두 행을 찾은 것이다. `AS` 뒤에 `NOT MATERIALIZED`를 적어 계산해 두지 말라고 하자 0.5밀리초로 줄었다.

오래된 글에서 CTE는 느리다는 말을 만나기도 한다. PostgreSQL 11까지는 한 번을 부르든 두 번을 부르든 늘 따로 계산해 두어서, 바깥에 적은 조건이 안쪽을 줄여 주지 못했다. [12에서 지금의 규칙으로 바뀌었다](https://www.postgresql.org/docs/release/12.0/). 그러니 먼저 읽기 쉬운 쪽으로 쓰고, 느리면 그때 재 본다.

## 6. 직접 써 보기

단계가 여럿인 쿼리는 한꺼번에 다 쓰지 않는다. CTE를 하나 적을 때마다 `SELECT * FROM 이름`으로 돌려 보고, 맞으면 다음 단계를 적는다.

### 달마다 첫 주문을 넣은 회원 세기

가게에 새 손님이 꾸준히 들어오는지 보려고 한다. 회원마다 첫 주문을 찾은 다음, 그 첫 주문이 들어온 달로 묶어 달마다 몇 명인지 세어라. 취소된 주문은 치지 않는다.

::: details 답 보기
```sql
WITH first_order AS (
  SELECT member_id, MIN(ordered_at) AS first_at
  FROM orders
  WHERE status <> 'canceled'
  GROUP BY member_id
)
SELECT DATE_FORMAT(first_at, '%Y-%m') AS month, COUNT(*) AS members
FROM first_order
GROUP BY month
ORDER BY month;
```

| month | members |
|---|---:|
| 2026-07 | 2 |
| 2026-08 | 1 |
| 2026-09 | 1 |
| 2026-11 | 1 |

회원으로 한 번, 달로 한 번 묶어야 하니 `GROUP BY` 하나로는 되지 않는다. 취소된 주문을 빼지 않으면 햇살농협의 첫 주문이 9월이 아니라 8월의 20409번이 되어, 8월이 2명이 되고 9월은 사라진다. PostgreSQL에서는 `DATE_FORMAT` 자리에 `TO_CHAR(first_at, 'YYYY-MM')`을 쓴다.
:::

### 지우의 결재선 따라 올라가기

휴가 신청서는 관리자를 차례로 거쳐 맨 위까지 올라간다. 지우가 낸 신청서가 누구를 거치는지, 지우를 1번으로 해서 순서를 붙여 보여라.

::: details 답 보기
```sql
WITH RECURSIVE approval AS (
  SELECT id, name, manager_id, 1 AS step
  FROM staff
  WHERE name = '지우'
  UNION ALL
  SELECT s.id, s.name, s.manager_id, approval.step + 1
  FROM staff s
  JOIN approval ON approval.manager_id = s.id
)
SELECT step, name
FROM approval
ORDER BY step;
```

| step | name |
|---:|---|
| 1 | 지우 |
| 2 | 서연 |
| 3 | 유진 |

3절과는 잇는 방향이 반대다. 내려갈 때는 앞 바퀴의 사람을 관리자로 둔 직원을 찾았고, 올라갈 때는 앞 바퀴의 `manager_id`가 가리키는 사람을 찾는다. 다음 바퀴가 쓸 수 있도록 `manager_id`도 함께 골라 두어야 한다. 유진은 `manager_id`가 NULL이라 아무와도 짝이 되지 않고, 거기서 끝난다.
:::

::: tip 핵심 정리
- `WITH 이름 AS ( … )`로 쿼리에 이름을 붙이면 일하는 순서대로 위에서 아래로 적을 수 있다. 이름은 그 쿼리 안에서만 산다.
- CTE가 여럿이면 쉼표로 잇는다. 뒤의 것은 앞의 것을 부를 수 있고, 같은 이름을 여러 번 불러도 된다.
- 재귀 CTE는 `UNION ALL` 위에서 첫 행을 만들고, 아래에서 바로 앞 바퀴의 행으로 다음 행을 만든다. 새 행이 없으면 끝난다.
- 멈출 조건을 빠뜨리거나 데이터가 서로를 가리키면 끝나지 않는다. MySQL은 1,000번을 넘으면 멈추고 PostgreSQL은 멈추지 않는다.
- 이름을 붙인다고 느려지지 않는다. 데이터베이스는 CTE를 그 자리에 풀어 넣거나, 한 번만 계산해 두고 여러 번 읽는다.
:::

## 문제로 확인하기

::: quiz 확인
12월 첫 주의 달력을 만들려고 아래 쿼리를 썼다. 결과는 몇 행인가?

```sql
WITH RECURSIVE days AS (
  SELECT CAST('2026-12-01' AS DATE) AS day
  UNION ALL
  SELECT day + INTERVAL 1 DAY
  FROM days
  WHERE day <= '2026-12-05'
)
SELECT day
FROM days;
```

답: 6 | 6행 | 6개 | 여섯 | 여섯 행

`WHERE`가 보는 것은 앞 바퀴에서 만든 날이다. 5일은 조건에 맞으므로 하루를 더한 6일이 한 행 더 나온다. 6일은 맞지 않아 거기서 끝나고, 1일부터 6일까지 여섯 행이다.

5일에서 끝내려면 `WHERE day < '2026-12-05'`로 적는다. 마지막 날을 조건에 적을 때는 그날에서 한 바퀴 더 도는지를 먼저 따진다.
:::

::: quiz 확인
회원마다 등급을 붙이려고 아래 쿼리를 돌렸더니 `Table 'shop.spent' doesn't exist`라는 오류가 났다. 이름과 등급이 나오게 하려면 어떻게 고치는가?

```sql
WITH graded AS (
  SELECT name,
    CASE WHEN amount >= 400000 THEN '열매' ELSE '씨앗' END AS grade
  FROM spent
),
spent AS (
  SELECT m.name, SUM(i.qty * i.price) AS amount
  FROM member m
  JOIN orders o ON o.member_id = m.id
  JOIN order_item i ON i.order_id = o.id
  WHERE o.status <> 'canceled'
  GROUP BY m.id, m.name
)
SELECT *
FROM graded;
```

1. `spent` 앞에도 `WITH`를 적는다
2. `spent`를 `graded`보다 앞으로 옮긴다
3. 마지막 `SELECT`를 `SELECT * FROM spent`로 바꾼다
4. `SELECT * FROM spent;`를 먼저 한 번 돌려 둔다

답: 2

CTE는 자기보다 앞에 적은 이름만 부를 수 있다. `graded`를 읽을 때는 아직 `spent`라는 이름이 없어서, MySQL은 그런 테이블이 있는지 찾다가 없다고 답한 것이다. 두 CTE의 자리를 바꾸면 된다.

`WITH`를 두 번 적으면 문법 오류가 난다. 마지막 `SELECT`만 바꾸면 금액은 나와도 등급이 나오지 않는다. CTE의 이름은 쿼리 하나가 끝나면 사라지므로 미리 돌려 두는 것도 소용이 없다.
:::

::: quiz 확인
조직도를 고치다가 서연의 관리자를 유진에서 지우로 잘못 바꾸었다. 지우의 관리자는 여전히 서연이다. 이 상태에서 `WHERE manager_id IS NULL`로 유진에서 시작해 내려가는 3절의 첫 쿼리를 돌리면 무엇이 나오는가?

1. 서연과 지우가 빠진 여섯 행이 나온다
2. 원래대로 여덟 행이 나온다
3. 아무 행도 나오지 않는다
4. 되풀이가 끝나지 않아 오류가 난다

답: 1

1바퀴는 유진을 관리자로 둔 사람을 찾는데, 서연의 관리자는 이제 지우라서 소라와 준호만 들어온다. 서연이 들어오지 못했으니 서연을 관리자로 둔 지우도 찾아질 길이 없다. 둘은 저희끼리만 이어진 채 떨어져 나갔고, 나머지 여섯 명은 그대로 나온다.

되풀이가 끝나지 않는 것은 순환 안에서 출발할 때다. 첫 행이 서연이나 지우라면 둘 사이를 오가느라 멈추지 못한다. 여기서는 오류도 없이 두 사람이 사라지니 더 알아채기 어렵다. 전체 직원 수와 견주어 보면 드러난다.
:::

## 다음 챕터

[순위 매기기: 윈도우 함수](/study/database/23-window-ranking)에서는 행을 합치지 않고 그 옆에 평균과 순위를 붙인다. 순위로 부서마다 두 명씩 고를 때 이 장의 `WITH`를 다시 쓴다.
