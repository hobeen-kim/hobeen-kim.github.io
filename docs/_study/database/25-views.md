---
title: "뷰와 구체화된 뷰"
description: "여기저기 붙여 넣던 월별 매출 쿼리에 이름을 붙여 뷰로 만든다. 볼 것만 보여 주기, 뷰를 거쳐 고치기, 결과를 저장해 두는 구체화된 뷰, 뷰를 겹쳐 쌓으면 느려지는 까닭까지 익힌다."
date: 2026-12-24
tags: [데이터베이스, SQL, 뷰, 구체화된 뷰]
prev: /study/database/24-window-frame
next: /study/database/26-stored-programs
---

# 뷰와 구체화된 뷰

## 면접 질문

::: details Q1. (기본) 뷰란 무엇이고 왜 쓰는가?
쿼리에 이름을 붙여 데이터베이스에 저장해 두고 테이블처럼 읽는 것이다. 저장되는 것은 쿼리뿐이고, 결과는 읽을 때마다 원래 테이블에서 셈한다. 쓰는 까닭은 셋이다. 취소된 주문은 매출에서 뺀다는 규칙을 한 곳에만 둘 수 있다. 보여 줄 컬럼과 행만 골라 두고 그 뷰만 읽게 하면 나머지를 가릴 수 있다. 테이블의 모양이 바뀌어도 뷰의 정의만 고치면 쓰는 쪽의 쿼리는 그대로 둘 수 있다.
:::

::: details Q2. (기본) 뷰를 만들면 쿼리가 빨라지는가?
아니다. 뷰의 이름을 부르면 그 자리에서 원래 쿼리를 실행하므로 그 쿼리만큼 걸린다. 주문이 100만 건인 가게의 월별 매출은 뷰로 읽어도 쿼리를 그대로 돌려도 똑같이 1.3초였다. 빨라지는 것은 결과까지 저장해 두는 구체화된 뷰다. 보통의 뷰는 오히려 여러 겹 쌓으면 필요 없는 셈까지 하느라 느려질 수 있다.
:::

::: details Q3. (기본) 뷰를 거쳐 INSERT나 UPDATE를 할 수 있는가?
뷰의 한 행이 테이블의 한 행을 그대로 가리키면 할 수 있고, 고쳐지는 것은 원래 테이블이다. GROUP BY, 집계 함수, DISTINCT, UNION, 윈도우 함수가 든 뷰는 어느 행을 고쳐야 할지 정할 수 없어 거절된다. JOIN한 뷰는 DBMS마다 다르다. MySQL은 한 테이블의 컬럼만 고치는 UPDATE를 받아 주고, PostgreSQL은 FROM에 테이블이 하나인 뷰만 받아 준다. INSERT를 하려면 비울 수 없는 컬럼이 뷰에 모두 들어 있어야 한다.
:::

::: details Q4. (심화) WITH CHECK OPTION은 무엇을 막는가?
뷰를 거쳐 넣거나 고친 행이 그 뷰에서 보이지 않게 되는 일을 막는다. 모종만 보이는 뷰로 비료를 넣으면 오류 없이 들어가지만 목록에는 나타나지 않는다. 안 들어간 줄 알고 또 넣기 쉽다. 이 옵션을 붙이면 뷰의 조건에 맞지 않는 행을 그 자리에서 거절한다. 배송이 끝난 주문이 목록에서 사라지는 것처럼, 조건 밖으로 나가는 것이 정상인 뷰에는 붙이지 않는다.
:::

::: details Q5. (심화) 뷰와 구체화된 뷰는 무엇이 다르고, 어떤 화면에 무엇을 쓰겠는가?
뷰는 쿼리만 저장하고 구체화된 뷰는 결과까지 저장한다. 그래서 뷰는 늘 지금의 값을 보여 주는 대신 읽을 때마다 셈하고, 구체화된 뷰는 바로 읽히는 대신 마지막으로 새로 고친 때의 값을 보여 준다. 달마다의 매출 그래프처럼 조금 늦어도 되는 무거운 집계에는 구체화된 뷰를 쓴다. 남은 재고처럼 지금 값이 아니면 안 되는 화면에는 쓰지 않는다. MySQL에서는 요약 테이블을 만들고 정해진 때마다 다시 채워 같은 일을 한다.
:::

::: details Q6. (심화) 뷰 위에 뷰를 쌓으면 무엇이 문제인가?
무엇이 얼마나 실행되는지 겉에서 보이지 않는다. 회원 한 곳의 합계를 달라는 짧은 쿼리가 안에서는 주문 97만 건의 합계를 모두 낸 다음 한 곳을 고를 수 있다. MySQL 8.4에서 재 보니 테이블에서 바로 구할 때보다 서른 배쯤 느렸다. PostgreSQL은 같은 모양에서 조건을 안쪽으로 밀어 넣어 차이가 없었다. 이렇게 뷰의 모양과 DBMS에 따라 달라지므로, 뷰는 되도록 테이블을 바로 읽게 하고 느려지면 한 겹씩 벗겨 본다.
:::

::: info 학습 목표
- 되풀이하는 쿼리를 뷰로 만들고, 뷰를 읽을 때 무슨 일이 일어나는지 설명할 수 있다.
- 필요한 컬럼과 행만 보이는 뷰를 만들어 나머지를 가릴 수 있다.
- 어떤 뷰를 거쳐 고칠 수 있는지를 뷰의 정의만 보고 판단할 수 있다.
- 지금의 값이어야 하는지, 조금 늦어도 되는지를 따져 뷰와 구체화된 뷰 가운데 하나를 고를 수 있다.
:::

::: tip 시작하기 전에
뷰는 [4장](/study/database/04-schema-levels)에서 한 번 만났고, 이 장이 쓰는 월별 매출은 [24장](/study/database/24-window-frame)에서 이어진다. 뷰와 테이블을 새로 만드니 `shop`에서 하지 않고, 연습용 데이터베이스 `play2`를 만들어 거기서 따라 한다. [2장](/study/database/02-first-query) 3절에서 `play`를 만들던 명령에서 이름만 바꾸면 된다. 4절의 앞부분은 PostgreSQL에서 돌린다.
:::

24장의 보고서를 본 대표는 매출을 더 자주 묻기 시작했다. 소라는 그때마다 월별 매출을 구하는 쿼리를 붙여 넣었다. 보고서에도, 회의 자료에도, 개발자가 만든 통계 화면에도 같은 여섯 줄이 들어갔다. 어느 날 대표가 화면 둘을 나란히 놓고 물었다. "8월 매출이 보고서에는 9만 원인데 통계 화면에는 29만 원이네요. 어느 쪽이 맞아요?"

통계 화면에 붙인 쿼리에는 `WHERE o.status <> 'canceled'` 한 줄이 빠져 있었다. 햇살농협이 취소한 20409번 주문의 200,000원이 8월에 그대로 더해진 것이다. 붙여 넣은 쿼리는 저마다 따로 사는 사본이라, 하나가 틀려도 나머지는 모른다. 규칙을 바꾸는 날에는 어디에 붙여 넣었는지부터 모두 찾아야 한다. 회원의 이름을 주문마다 적어 두면 고칠 때 한 곳을 놓쳐 이름이 둘이 된다고 했는데(17장), 이번에는 쿼리에서 그런 일이 일어났다.

## 1. 쿼리에 이름 붙여 두기

그러면 여섯 줄을 한 곳에만 적어 두고 모두가 그것을 부르면 된다. 22장의 `WITH`도 쿼리에 이름을 붙였지만, 그 이름은 쿼리 하나가 끝나면 사라졌다. 여러 화면이 두고두고 부를 이름이라면 데이터베이스에 저장해 두어야 한다. 4장에서 송장 프로그램이 읽도록 만들어 준 뷰가 바로 그런 이름이다.

```sql
CREATE VIEW monthly_sales AS
SELECT DATE_FORMAT(o.ordered_at, '%Y-%m') AS month,
  SUM(i.qty * i.price) AS sales
FROM orders o
JOIN order_item i ON i.order_id = o.id
WHERE o.status <> 'canceled'
GROUP BY month;
```

`CREATE VIEW monthly_sales AS` 뒤에 쓰던 쿼리를 그대로 적었다. PostgreSQL이라면 24장에서처럼 `TO_CHAR(o.ordered_at, 'YYYY-MM')`으로 바꿔 적는다. 이렇게 이름을 붙여 데이터베이스에 저장해 둔 쿼리가 **뷰**(View)다. 이제부터는 테이블처럼 `FROM`에 적는다. 어느 행을 어떤 순서로 볼지는 읽는 쪽에서 `WHERE`와 `ORDER BY`로 정한다.

```sql
SELECT month, sales
FROM monthly_sales
WHERE month >= '2026-10'
ORDER BY month;
```

| month | sales |
|---|---:|
| 2026-10 | 243000 |
| 2026-11 | 225000 |
| 2026-12 | 487500 |

24장의 보고서도 `WITH` 토막을 통째로 지우고 `FROM monthly`를 `FROM monthly_sales`로 바꾸면 같은 결과가 나온다. 통계 화면도 이 이름을 부르게 고쳤다. 취소된 주문은 매출이 아니라는 규칙은 이제 뷰 한 곳에만 적혀 있다.

### 저장된 것은 결과가 아니다

뷰를 만들 때 매출을 셈해 어딘가에 적어 둔 것은 아니다. 데이터베이스가 간직하는 것은 `SELECT` 문장뿐이다. 그래서 뷰를 가상 테이블(Virtual Table)이라고도 부른다. 이름을 불렀을 때 벌어지는 일을 따라가 보자.

![보낸 쿼리가 뷰의 이름을 부르자 저장된 쿼리가 orders와 order_item을 읽어 결과를 돌려주는 과정](/images/study-database/25-view-expand-light.png)
![보낸 쿼리가 뷰의 이름을 부르자 저장된 쿼리가 orders와 order_item을 읽어 결과를 돌려주는 과정](/images/study-database/25-view-expand-dark.png)

1번에서 `monthly_sales`라는 이름을 만난 데이터베이스는 저장해 둔 문장을 꺼낸다. 2번에서 그 문장대로 `orders`와 `order_item`을 읽어 셈하고, 3번에서 결과를 돌려준다. 읽을 때마다 이 셋을 처음부터 되풀이한다.

그러니 테이블이 바뀌면 뷰의 답도 바로 바뀐다. 언덕농원이 12월 22일에 고추 모종 40판을 더 주문했다고 해 보자.

```sql
START TRANSACTION;

INSERT INTO orders (id, member_id, ordered_at, status)
VALUES (20419, 1041, '2026-12-22 10:15:00', 'paid');

INSERT INTO order_item (order_id, product_id, qty, price)
VALUES (20419, 2, 40, 1500);

SELECT month, sales
FROM monthly_sales
WHERE month = '2026-12';

ROLLBACK;
```

| month | sales |
|---|---:|
| 2026-12 | 547500 |

뷰에는 손대지 않았는데 12월이 487,500원에서 60,000원 늘었다. 시험 삼아 넣은 주문이라 `ROLLBACK`으로 없던 일로 했다.

읽을 때마다 새로 셈하니, 뷰로 만들었다고 빨라지지는 않는다. 주문이 100만 건 든 `shop_big`에서 월별 매출을 구해 보니, 쿼리를 그대로 돌려도 뷰로 읽어도 1.3초로 같았다.

뷰를 고칠 때는 `CREATE OR REPLACE VIEW`로 정의를 다시 적고, 지울 때는 `DROP VIEW`를 쓴다. 지워도 사라지는 것은 이름 붙은 쿼리뿐이고 주문은 그대로다. 이렇게 `CREATE`로 만들어 이름으로 부르고 `DROP`으로 지우는 것을 통틀어 **데이터베이스 객체**(Database Object)라고 한다. 테이블과 뷰가 객체이고, 데이터베이스 안에 저장해 두는 코드(26장)와 빨리 찾으려고 만드는 인덱스(34장)도 객체다.

## 2. 볼 것만 보여 주기

배송 담당에게는 보낼 주문의 목록이 필요하다. 농장의 이름과 지역이 `member`에 있으니 이 테이블을 읽게 해 주면 되지만, 그러면 회원의 이메일까지 보인다. 4장에서는 사람이나 앱마다 보는 모습이 다르고, 그 모습을 외부 스키마라고 부른다고 했다. 배송 담당이 볼 모습도 뷰로 만들어 준다.

```sql
CREATE VIEW delivery_list AS
SELECT o.id, m.name, m.region, o.ordered_at, o.status
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.status IN ('paid', 'shipping');

SELECT id, name, region, status
FROM delivery_list
ORDER BY id;
```

| id | name | region | status |
|---:|---|---|---|
| 20417 | 햇살농협 | 경남 | shipping |
| 20418 | 민지네 농장 | 전북 | paid |

![orders와 member의 칸 가운데 고른 칸만 모여 배송 목록 두 행이 되고 이메일과 끝난 주문은 가려진 모습](/images/study-database/25-view-columns-light.png)
![orders와 member의 칸 가운데 고른 칸만 모여 배송 목록 두 행이 되고 이메일과 끝난 주문은 가려진 모습](/images/study-database/25-view-columns-dark.png)

두 테이블에서 색을 칠한 칸만 배송 담당에게 보인다. 이메일과 가입한 날은 컬럼을 고를 때 빠졌고, 끝난 주문은 `WHERE`에서 빠졌다.

뷰를 만들었다고 원래 테이블이 저절로 가려지지는 않는다. 배송 담당의 계정에 이 뷰를 읽을 권한만 주어야 한다. 계정을 만들고 권한을 나누는 법은 [59장](/study/database/59-accounts-privileges)에서 배우니, 여기서는 눈으로만 따라가도 된다.

```sql
GRANT SELECT ON play2.delivery_list TO 'delivery'@'%';
```

`play2`에 있는 `delivery_list`를 읽게 해 준다는 말이다. `'delivery'@'%'`가 배송 담당의 계정이고, `%`는 어디서 접속하든 같은 계정으로 본다는 뜻이다. PostgreSQL에서는 `ON delivery_list TO delivery`처럼 이름만 적는다. 이 계정으로 접속해 뷰를 읽으면 위의 두 행이 나온다. `member`를 직접 읽으려고 하면 거절당한다.

```text
ERROR 1142 (42000): SELECT command denied to user 'delivery'@'localhost' for table 'member'
```

뷰는 `member`를 읽어서 답하는데, `member`를 읽을 권한이 없는 사람에게도 답이 나온다. 데이터베이스가 뷰를 부른 사람이 아니라 [만든 사람의 권한으로](https://dev.mysql.com/doc/refman/8.4/en/create-view.html) 테이블을 읽기 때문이다. 덕분에 창구 하나만 열어 두고 나머지를 모두 닫을 수 있다.

목록을 쓰는 사람은 테이블이 어떻게 생겼는지 몰라도 된다. 나중에 지역을 떼어 내 배송지 테이블로 옮기더라도, 뷰의 정의에서 그 테이블을 `JOIN`으로 이어 주면 배송 담당의 쿼리는 그대로다. 4장에서 말한 논리적 독립성이다. 대신 테이블을 고치는 사람은 그 테이블을 읽는 뷰가 있는지부터 보아야 한다. 컬럼의 이름을 바꾸자 송장 프로그램이 멈춘 일도, 그런 뷰를 미리 찾는 쿼리도 4장에 있다.

## 3. 뷰를 거쳐 고치기

목록을 받아 쓰던 배송 담당이 물었다. "민지네 농장 것을 보냈는데, 이 목록에서 바로 상태를 바꿔도 돼요?" 뷰에는 데이터가 없다. 그런 뷰에 `UPDATE`를 하면 어떻게 될까?

```sql
START TRANSACTION;

UPDATE delivery_list
SET status = 'shipping'
WHERE id = 20418;

SELECT id, status
FROM orders
WHERE id = 20418;

ROLLBACK;
```

| id | status |
|---:|---|
| 20418 | shipping |

뷰에 대고 고쳤는데 `orders`의 행이 바뀌었다. 목록의 한 행은 주문 한 건이고 `status`는 `orders`의 컬럼이니, 어느 칸을 고치라는 말인지 분명하다. 데이터베이스는 이 문장을 `orders`를 고치는 문장으로 바꿔 실행한다.

월별 매출은 사정이 다르다. 9월 매출을 700,000원으로 고쳐 달라고 해 보았다.

```sql
UPDATE monthly_sales
SET sales = 700000
WHERE month = '2026-09';
```

```text
ERROR 1288 (HY000): The target table monthly_sales of the UPDATE is not updatable
```

9월의 640,000원은 어디에도 적혀 있지 않은 값이다. 주문 세 건에 담긴 여섯 상품의 수량과 값을 곱해서 더한 것이라, 700,000원으로 만들려면 무엇을 얼마나 고쳐야 하는지 알 수 없다.

고칠 수 있는 뷰를 가르는 기준은 여기서 나온다. 뷰의 한 행이 테이블의 한 행을 그대로 가리켜야 한다. `GROUP BY`와 집계 함수, `DISTINCT`, `UNION`, 윈도우 함수는 이 짝을 끊어 놓으므로, 이런 것이 든 뷰로는 [고칠 수 없다](https://dev.mysql.com/doc/refman/8.4/en/view-updatability.html). 새 행을 넣을 때는 조건이 하나 더 붙는다. 뷰에 없는 컬럼에는 값을 줄 수 없으니, 비울 수 없고 기본값도 없는 컬럼이 뷰에서 빠져 있으면 넣지 못한다.

`JOIN`한 뷰는 DBMS마다 다르게 다룬다. MySQL은 배송 목록처럼 이어진 뷰라도 한 테이블의 컬럼만 고치면 받아 준다. PostgreSQL은 `FROM`에 [하나만 적은 뷰](https://www.postgresql.org/docs/18/sql-createview.html)만 저절로 고칠 수 있어서, 방금 성공한 `UPDATE`도 `cannot update view "delivery_list"`라며 거절한다.

### 넣었는데 보이지 않는 행

고칠 수 있는 뷰에도 함정이 있다. 재고를 고치는 준호에게는 모종만 보이는 뷰를 만들어 주었다.

```sql
CREATE VIEW seedling AS
SELECT id, name, kind, price, stock
FROM product
WHERE kind = '모종';
```

준호가 봄에 팔 오이 모종을 이 뷰로 넣다가 종류를 비료로 잘못 골랐다.

```sql
START TRANSACTION;

INSERT INTO seedling (id, name, kind, price, stock)
VALUES (9, '오이 모종', '비료', 900, 200);

SELECT id, name, kind, stock
FROM seedling
ORDER BY id;

ROLLBACK;
```

| id | name | kind | stock |
|---:|---|---|---:|
| 1 | 토마토 모종 | 모종 | 480 |
| 2 | 고추 모종 | 모종 | 300 |
| 3 | 상추 모종 | 모종 | 650 |
| 4 | 딸기 모종 | 모종 | 40 |

오류 없이 들어갔는데 목록은 여전히 네 행이다. 오이 모종은 `product`에 잘 들어갔지만 종류가 모종이 아니라서 이 뷰에 보이지 않는다. 안 들어간 줄 알고 종류를 바로잡아 다시 넣으면, 이번에는 번호가 겹친다는 오류를 만난다.

뷰의 끝에 `WITH CHECK OPTION`을 붙이면 이런 일을 막는다. 뷰에 보이지 않게 될 행은 넣지도, 그렇게 고치지도 못하게 하는 말이다.

```sql
CREATE OR REPLACE VIEW seedling AS
SELECT id, name, kind, price, stock
FROM product
WHERE kind = '모종'
WITH CHECK OPTION;
```

같은 `INSERT`를 다시 보내면 이제는 그 자리에서 거절당한다.

```text
ERROR 1369 (HY000): CHECK OPTION failed 'play2.seedling'
```

그렇다고 모든 뷰에 붙일 것은 아니다. 배송 목록에 붙이면 배송 담당이 상태를 `done`으로 바꾸는 순간 막힌다. 끝난 주문이 목록에서 사라지는 것은 그 뷰가 바라던 일이다. 보이지 않게 되는 것이 실수일 때만 붙인다.

## 4. 결과를 저장해 두기: 구체화된 뷰

가게가 자라 주문이 `shop_big`만큼 쌓였다고 하자. 통계 화면을 열 때마다 1초가 넘게 걸린다. 한 사람이 가끔 연다면 참을 만하다. 하지만 여럿이 아침마다 열면 데이터베이스는 같은 100만 건을 그때마다 다시 읽는다. 지난달까지의 매출은 이제 달라질 일도 거의 없다. 한 번 셈한 결과를 저장해 두고 그것을 읽으면 되지 않을까?

PostgreSQL에는 그런 뷰가 따로 있다. `VIEW` 앞에 `MATERIALIZED`를 붙인다.

```sql
CREATE MATERIALIZED VIEW monthly_saved AS
SELECT TO_CHAR(o.ordered_at, 'YYYY-MM') AS month,
  SUM(i.qty * i.price) AS sales
FROM orders o
JOIN order_item i ON i.order_id = o.id
WHERE o.status <> 'canceled'
GROUP BY month;
```

쿼리와 함께 결과까지 저장해 두는 이런 뷰를 **구체화된 뷰**(Materialized View)라고 한다. 22장에서 CTE를 두고 말한 계산해 두기와 같은 일인데, 그쪽은 쿼리가 끝나면 사라지고 이쪽은 데이터베이스에 남는다. 주문은 100만 건이어도 결과는 스물네 달, 스물네 행뿐이다. 그 스물네 행만 읽으면 되니 1초쯤 걸리던 답이 0.1밀리초 만에 나온다.

대신 저장해 둔 결과는 저장한 때에 멈춰 있다. PostgreSQL에도 1절의 뷰를 만들어 두고, 언덕농원의 12월 22일 주문을 넣은 다음 두 뷰에 12월의 매출을 물었다. `monthly_sales`는 547,500원이라고 답했다. `monthly_saved`의 답은 그대로 487,500원이었다. 새 값을 보려면 결과를 다시 셈하라고 시켜야 한다.

```sql
REFRESH MATERIALIZED VIEW monthly_saved;
```

두 뷰가 하루 동안 보여 주는 12월 매출을 시간의 순서로 그리면 틈이 보인다.

![새 주문이 들어오자 뷰는 바로 547,500이 되고 구체화된 뷰는 다음 날 새벽까지 옛 값을 보여 주는 시간표](/images/study-database/25-stale-gap-light.png)
![새 주문이 들어오자 뷰는 바로 547,500이 되고 구체화된 뷰는 다음 날 새벽까지 옛 값을 보여 주는 시간표](/images/study-database/25-stale-gap-dark.png)

테두리를 두른 곳이 옛 값이 보이는 동안이다. 이 틈은 저절로 메워지지 않는다. 구체화된 뷰는 [누군가 시켜야](https://www.postgresql.org/docs/18/sql-refreshmaterializedview.html) 새로워지고, PostgreSQL 19에서도 그렇다. 그래서 새벽마다 도는 작업이 `REFRESH`를 부르게 하고, 화면에는 "오늘 새벽 3시 기준"처럼 언제 셈한 값인지 함께 적는다. 하루나 늦으면 곤란한 화면에서는 더 자주 부른다. 앱의 별점순 목록을 1분마다 새로 고쳐 쓴 기록이 [부하 테스트 글](/posts/infra/2025-09-29-loadtest)에 있다.

### 읽는 사람을 막지 않고 새로 고치기

`REFRESH`는 쿼리를 처음부터 다시 돌려 결과를 통째로 갈아 끼운다. 그동안 이 뷰를 읽으려는 사람은 기다려야 할 수 있다. `CONCURRENTLY`를 붙이면 읽는 사람을 막지 않는데, 그냥 붙이면 이런 답이 돌아온다.

```text
ERROR:  cannot refresh materialized view "public.monthly_saved" concurrently
HINT:  Create a unique index with no WHERE clause on one or more columns of the materialized view.
```

통째로 갈아 끼우지 않으려면 옛 결과와 새 결과를 맞대어 달라진 행만 고쳐야 한다. 그런데 어느 행이 어느 행의 새 값인지 짝지을 기준이 없다는 말이다. 달은 겹치지 않으니 `month`에 유니크 인덱스(Unique Index)를 만들어 준다. 인덱스는 34장에서 배운다. 지금은 10장의 `UNIQUE`처럼 값이 겹치지 않는다는 약속으로 읽으면 된다. 저장된 행이 없는 보통의 뷰에는 이런 것을 걸 수 없다.

```sql
CREATE UNIQUE INDEX ON monthly_saved (month);

REFRESH MATERIALIZED VIEW CONCURRENTLY monthly_saved;
```

### MySQL에서는 요약 테이블로

우리가 쓰는 MySQL에는 구체화된 뷰가 없다. 오라클이 클라우드에서 파는 [HeatWave에만 있다](https://dev.mysql.com/doc/refman/26.10/en/create-view.html). 대신 결과를 담을 테이블을 직접 만들고, 1절의 뷰를 읽어 채운다.

```sql
CREATE TABLE monthly_summary (
  month CHAR(7) PRIMARY KEY,
  sales BIGINT NOT NULL,
  saved_at DATETIME NOT NULL
);

INSERT INTO monthly_summary (month, sales, saved_at)
SELECT month, sales, NOW()
FROM monthly_sales;
```

이렇게 셈해 둔 결과를 담는 테이블을 요약 테이블(Summary Table)이라고 한다. 새로 고치는 문장도 직접 적어야 하는데, 그 덕에 달라질 만한 달만 고를 수 있다. 이번 달과 지난달만 다시 셈해 보자. 15장에서 배운, 있으면 고치고 없으면 넣는 문장이다.

```sql
INSERT INTO monthly_summary (month, sales, saved_at)
SELECT v.month, v.sales, NOW()
FROM monthly_sales v
WHERE v.month >= '2026-11'
ON DUPLICATE KEY UPDATE sales = v.sales, saved_at = NOW();
```

`shop_big`에서 재 보니 모든 달을 셈하면 1.3초, 두 달만 셈하면 0.3초가 걸렸다. 달은 이 뷰가 묶는 기준이라서, MySQL이 바깥에 적은 조건을 [뷰 안으로 넣어](https://dev.mysql.com/doc/refman/8.4/en/derived-condition-pushdown-optimization.html) 그 두 달의 주문만 더한다. 대신 석 달 전의 주문이 뒤늦게 취소되면 이 문장으로는 바로잡히지 않는다. 그래서 가끔은 조건을 빼고 모든 달을 다시 셈한다. 정해진 때에 저절로 돌게 하는 법은 [26장](/study/database/26-stored-programs)에, 요약 테이블을 원본과 어긋나지 않게 지키는 법은 [DB 성능 최적화 6장](/study/db-optimization/06-denormalization)에 있다.

## 5. 뷰 위에 뷰를 쌓으면

뷰가 손에 익자 소라는 뷰를 읽는 뷰도 만들었다. 주문마다 합계를 낸 뷰를 먼저 만들고, 그것을 읽어 회원마다 합계를 낸 뷰를 그 위에 얹었다.

```sql
CREATE VIEW order_amount AS
SELECT o.id, o.member_id, SUM(i.qty * i.price) AS amount
FROM orders o
JOIN order_item i ON i.order_id = o.id
WHERE o.status <> 'canceled'
GROUP BY o.id;

CREATE VIEW member_amount AS
SELECT m.id, m.name, COUNT(*) AS cnt, SUM(a.amount) AS amount
FROM order_amount a
JOIN member m ON a.member_id = m.id
GROUP BY m.id, m.name;

SELECT name, cnt, amount
FROM member_amount
WHERE id = 1042;
```

| name | cnt | amount |
|---|---:|---:|
| 민지네 농장 | 4 | 433000 |

회원 한 곳의 합계가 세 줄로 나온다. 그런데 `shop_big`에 같은 뷰 둘을 만들어 돌려 보니 3.7초가 걸렸다. 뷰를 거치지 않고 테이블에서 바로 구하면 0.12초다. 서른 배의 차이는 고르는 일과 더하는 일의 순서에서 났다.

![뷰를 두 겹 거치면 주문 97만 건의 합계를 낸 뒤 고르고, 바로 구하면 21건을 먼저 고른 뒤 더하는 모습](/images/study-database/25-view-stack-light.png)
![뷰를 두 겹 거치면 주문 97만 건의 합계를 낸 뒤 고르고, 바로 구하면 21건을 먼저 고른 뒤 더하는 모습](/images/study-database/25-view-stack-dark.png)

MySQL은 뷰를 [22장의 CTE와 같은 규칙으로](https://dev.mysql.com/doc/refman/8.4/en/derived-table-optimization.html) 다룬다. 고르기만 하는 뷰는 바깥 쿼리에 풀어 넣고, 묶거나 더하는 뷰는 먼저 계산해 둔다. `order_amount`는 더하는 뷰다. 4절의 달처럼 묶는 기준에 바로 건 조건이라면 안으로 넣어 주었겠지만, 여기서는 회원에 건 조건이 주문으로 묶는 `order_amount`까지 닿지 않는다. 그래서 취소되지 않은 주문 97만 건의 합계를 모두 낸 다음에야 1042번의 21건을 골랐다. 테이블에서 바로 구하는 쿼리는 21건을 먼저 고르고 그것만 더한다.

PostgreSQL에서는 같은 모양인데도 두 쿼리의 시간이 비슷했다. 바깥의 조건을 안쪽까지 밀어 넣어 주었기 때문이다. 그러니 뷰를 겹치면 늘 느리다고 할 수는 없다. 곤란한 것은 어느 쪽이 될지가 겉에서 보이지 않는다는 점이다. 세 줄짜리 쿼리는 자기가 97만 건을 더하게 될지 알려 주지 않는다. 느려진 뒤에 한 겹씩 벗겨 보아야 까닭이 나온다.

소라는 그 뒤로 뷰가 테이블을 바로 읽게 하고, 다른 뷰는 되도록 읽지 않게 했다. 이름도 한 행이 무엇인지 드러나게 짓는다. `order_amount`라면 주문 한 건이 한 행이다. 이것을 모르고 뷰끼리 이으면 18장에서처럼 행이 불어난다.

### 무엇을 고를까

쿼리 하나에서만 부를 이름이라면 `WITH`로 충분하다. 여럿이 함께 부를 이름이면 뷰를 만든다. 그 뷰가 무거워서 결과를 저장해 두고 싶어지면, 옛 값이 보여도 되는지부터 묻는다.

| 견주는 점 | 뷰 | 구체화된 뷰, 요약 테이블 |
|---|---|---|
| 저장하는 것 | 쿼리 | 셈한 결과 |
| 읽는 시간 | 쿼리를 돌리는 만큼 | 저장된 행을 읽는 만큼 |
| 보이는 값 | 지금의 값 | 마지막으로 새로 고친 때의 값 |

달마다의 매출 그래프는 새벽에 셈한 값이어도 괜찮다. 배송 목록이나 남은 재고는 그렇지 않다. 옛 목록을 보고 일하면 이미 보낸 모종을 또 보내고, 다 팔린 모종을 판다.

::: tip 핵심 정리
- 뷰는 이름을 붙여 데이터베이스에 저장해 둔 쿼리다. 결과를 저장하지 않으므로 늘 지금의 값을 보여 주고, 빨라지지도 않는다.
- 뷰에 필요한 컬럼과 행만 담고 그 뷰를 읽을 권한만 주면 나머지를 가릴 수 있다. 테이블이 바뀌어도 뷰의 정의만 고치면 된다.
- 뷰의 한 행이 테이블의 한 행을 그대로 가리켜야 뷰를 거쳐 고칠 수 있다. `WITH CHECK OPTION`은 뷰에서 보이지 않게 될 행을 막는다.
- 구체화된 뷰는 결과까지 저장해 빨리 읽히지만, `REFRESH`를 부를 때까지 옛 값을 보여 준다. MySQL에서는 요약 테이블이 이 일을 한다.
- 뷰 위에 뷰를 쌓으면 무엇이 실행되는지 보이지 않는다. 뷰는 되도록 테이블을 바로 읽게 한다.
:::

## 문제로 확인하기

::: quiz 확인
새벽 3시에 구체화된 뷰 `monthly_saved`를 새로 고쳤고, 그때 12월 매출은 487,500원이었다. 오전 10시에 민지네 농장이 20418번 주문(토마토 모종 100판, 120,000원)을 취소해 `status`가 `canceled`로 바뀌었다. 오전 11시에 12월의 `sales`를 물으면 뷰 `monthly_sales`는 (ㄱ)원, `monthly_saved`는 (ㄴ)원이라고 답한다. 빈칸에 들어갈 수를 적어라.

답: ㄱ = 367500 | 367,500 | 367500원 | 367,500원 / ㄴ = 487500 | 487,500 | 487500원 | 487,500원

뷰는 읽을 때마다 테이블에서 다시 셈한다. 취소된 주문은 정의의 `WHERE`에서 빠지므로 487,500원에서 120,000원을 뺀 367,500원이 나온다.

구체화된 뷰는 새벽에 저장한 결과를 읽는다. 다음에 `REFRESH`를 부르기 전까지는 취소된 주문이 들어 있는 487,500원 그대로다.
:::

::: quiz 확인
다음 쿼리로 뷰를 하나씩 만들었다. `UPDATE`로 원래 테이블을 고칠 수 있는 뷰는 어느 것인가?

1. `SELECT kind, SUM(stock) AS stock FROM product GROUP BY kind`
2. `SELECT id, name, stock FROM product WHERE stock < 100`
3. `SELECT DISTINCT region FROM member`
4. `SELECT id, price, RANK() OVER (ORDER BY price DESC) AS rnk FROM product`

답: 2

2번은 뷰의 한 행이 상품 하나를 그대로 가리킨다. `WHERE`는 보일 행을 고를 뿐이라 이 짝을 끊지 않는다.

1번의 한 행은 여러 상품의 재고를 더한 것이고, 3번의 한 행은 지역이 같은 여러 회원을 합친 것이라 어느 행을 고칠지 정할 수 없다. 4번은 `price`만 고치면 될 것처럼 보이지만, 윈도우 함수가 든 뷰는 MySQL과 PostgreSQL이 모두 통째로 거절한다.
:::

::: quiz 확인
새싹농장은 무거운 집계 몇 개를 새벽마다 셈해 저장해 두고, 화면은 저장된 값을 읽게 하려고 한다. 이렇게 하면 안 되는 화면은?

1. 지난해 달마다의 매출을 그린 그래프
2. 지역마다 회원이 몇 곳인지 보여 주는 월간 보고서
3. 지난 분기에 종류마다 몇 판이 나갔는지 보여 주는 표
4. 주문 단추 옆에 보여 주는 남은 재고

답: 4

남은 재고는 방금 팔린 것까지 빼야 맞는 값이다. 새벽에 저장한 40판을 낮까지 보여 주면, 이미 다 팔린 모종의 주문을 받게 된다.

나머지 셋은 지나간 기간이나 천천히 바뀌는 수를 센다. 하루 늦어도 뜻이 달라지지 않으므로, 언제 셈한 값인지만 함께 적으면 된다.
:::

## 다음 챕터

[DB 안에서 도는 코드](/study/database/26-stored-programs)에서는 쿼리 하나가 아니라 여러 문장을 묶어 이름을 붙이고, 값이 바뀔 때마다 저절로 도는 코드를 만든다.
