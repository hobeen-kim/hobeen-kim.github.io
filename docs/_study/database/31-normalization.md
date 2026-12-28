---
title: "정규화: 제1정규형에서 BCNF까지"
description: "30장의 주문서를 함수 종속을 따라 한 단계씩 나눈다. 부분 종속과 이행 종속을 떼어 내며 이상 현상이 사라지는지 확인하고, 재배 상담의 배정 테이블에서 BCNF가 필요한 때와 그 대가를 본다."
date: 2026-12-24
tags: [데이터베이스, 정규화, BCNF, 무손실 분해, 정보처리기사]
prev: /study/database/30-functional-dependency
next: /study/database/32-beyond-bcnf
---

# 정규화: 제1정규형에서 BCNF까지

## 면접 질문

::: details Q1. (기본) 정규화란 무엇이고 왜 하는가?
같은 사실이 한 곳에만 적히도록, 함수 종속을 따라 테이블을 나누는 일이다.

사실이 여러 행에 되풀이되면 넣고, 고치고, 지울 때 이상 현상이 생긴다. 결정자를 키로 삼아 나누면 사실마다 적히는 곳이 하나가 되어 셋이 함께 없어진다. 덤으로 "회원 번호가 같으면 이름도 같다" 같은 규칙이 기본 키로 바뀌어 데이터베이스가 지켜 준다. 대신 나눠 적은 것을 함께 보려면 읽을 때 다시 이어야 한다.
:::

::: details Q2. (기본) 제1, 제2, 제3정규형의 조건은 무엇인가?
제1정규형은 칸마다 값이 하나인 것, 제2정규형은 거기에 더해 부분 함수 종속이 없는 것, 제3정규형은 다시 이행 함수 종속까지 없는 것이다.

기본 키가 `(order_id, product_id)`인 주문서로 말하면, 상품 이름은 상품 번호 혼자 정하니 부분 종속이고 제2정규형에 어긋난다. 상품 테이블로 떼어 낸다. 주문 번호가 키인 테이블에 회원의 지역과 택배사가 함께 있으면, 지역이 택배사를 정하니 이행 종속이고 제3정규형에 어긋난다. 지역 테이블로 떼어 낸다.
:::

::: details Q3. (기본) 테이블을 나눌 때 정보를 잃지 않으려면 어떻게 나눠야 하는가?
두 테이블에 함께 남기는 컬럼이 적어도 한쪽의 키가 되게 나눈다. 함수 종속의 왼쪽을 양쪽에 남기고 오른쪽을 새 테이블로 옮기면 저절로 그렇게 된다.

나눈 것을 다시 이으면 원래 테이블이 그대로 돌아와야 하고, 이런 나누기를 무손실 분해라고 한다. 함께 남긴 컬럼이 어느 쪽의 키도 아니면 이을 때 짝이 여럿 생겨서, 원래 없던 행이 끼어든다.
:::

::: details Q4. (심화) 제3정규형과 BCNF는 어떻게 다른가?
제3정규형은 키가 아닌 컬럼이 제자리에 있는지만 보고, BCNF는 결정자가 모두 후보 키인지를 본다.

회원과 작물이 상담사를 정하고, 상담사가 작물을 정한다고 하자. 회원, 작물, 상담사를 한 테이블에 두면 상담사는 후보 키가 아닌데도 작물을 정한다. 하지만 작물이 키에 든 컬럼이라 제3정규형은 이것을 묻지 않고, BCNF에는 어긋난다. 둘이 갈리는 것은 여러 컬럼으로 된 후보 키가 둘 이상이고 서로 겹칠 때뿐이다.
:::

::: details Q5. (심화) BCNF로 나누면 잃을 수 있는 것은 무엇이고, 그럴 때는 어떻게 하는가?
여러 컬럼에 걸친 규칙을 키로 지킬 자리를 잃을 수 있다. 이것을 종속성 보존이 깨진다고 한다.

회원, 작물, 상담사를 회원과 상담사, 상담사와 작물로 나누면 "회원은 작물마다 상담사 한 명"이라는 규칙을 걸 테이블이 없어진다. 이럴 때는 나누지 않고 제3정규형에 머무르되, 상담사와 작물을 함께 가리키는 외래 키를 걸어 겹쳐 적은 값이 어긋나지 못하게 한다. 나누기로 했다면 그 규칙은 앱의 코드나 트리거가 맡아야 한다.
:::

::: details Q6. (심화) 테이블마다 번호 하나를 기본 키로 주면 제2정규형은 신경 쓰지 않아도 되는가?
그렇지 않다. 겹침은 그대로 남는다.

상품 이름까지 적은 주문 상품에 `id`를 새로 주고 기본 키로 삼아도, 이름을 정하는 것은 여전히 상품 번호다. 팔릴 때마다 같은 이름이 또 적힌다. 정규형은 기본 키만이 아니라 후보 키를 모두 놓고 따지는데, `(order_id, product_id)`는 번호를 붙인 뒤에도 후보 키다. 그러니 부분 종속도 그대로다. 번호를 붙일지와 테이블을 나눌지는 따로 정할 일이다.
:::

::: info 학습 목표
- 테이블과 함수 종속을 보고 어느 정규형까지 지켰는지 판별할 수 있다.
- 부분 종속과 이행 종속을 떼어 내 제3정규형까지 나누고, 다시 이어 잃은 것이 없는지 확인할 수 있다.
- 제3정규형과 BCNF가 갈리는 테이블을 알아보고, 나눌지 남길지 까닭을 들어 고를 수 있다.
- 정규화한 뒤에 기본 키와 외래 키가 어떤 규칙을 대신 지켜 주는지 설명할 수 있다.
:::

::: tip 시작하기 전에
[30장](/study/database/30-functional-dependency)의 주문서와 함수 종속 다섯을 이어서 쓴다. 4절의 배정 테이블은 [29장](/study/database/29-logical-design)에서 만들었다. 모두 `shop`에 있고, 주문서와 그것을 나눈 테이블은 이 장을 마치면 지워도 된다.
:::

소라는 배송 담당에게 주문서에서 난 세 가지 사고를 보여 주었다. 들꽃마을은 적을 곳이 없고, 초록영농조합은 이름이 둘이 되고, 언덕농원은 주문과 함께 사라졌다. 배송 담당이 고개를 끄덕이며 물었다. "그러면 몇 장으로 나눠야 하는데요?"

감으로 나눌 필요는 없다. 무엇이 무엇을 정하는지는 30장에서 이미 다 적어 두었다. 그 화살표를 따라가면 누가 나누어도 거의 같은 테이블이 나온다.

```text
1. order_id → member_id
2. member_id → member_name, region
3. region → courier
4. product_id → product_name, kind
5. (order_id, product_id) → qty, price
```

이렇게 함수 종속을 따라 테이블을 나누는 일을 **정규화**(Normalization)라고 한다. 한꺼번에 하지 않고, 지킬 규칙을 하나씩 더해 가며 나눈다. 규칙을 어디까지 지켰는지에 따라 테이블에 붙는 이름이 **정규형**(Normal Form)이다.

## 1. 칸마다 값 하나: 제1정규형

나누기 전에 확인할 것이 하나 있다. 5장에서 20406번 주문을 한 줄로 모아 상품 칸에 "상추 모종 50, 모종삽 2"라고 적었더니, 모종삽이 모두 몇 개 팔렸는지 셀 수가 없었다. 그래서 한 칸에는 더 쪼갤 것이 없는 값, 곧 원자값 하나만 두기로 했다. 이 약속을 지킨 테이블이 **제1정규형**(1NF)이고, 아직 지키지 않은 테이블은 비정규형이라고 부른다.

한 칸에 몰아 적지 않고도 약속을 어기는 방법이 있다. `item1`, `item2`, `item3`처럼 같은 컬럼을 옆으로 늘어놓는 것이다. 칸마다 값은 하나지만, 네 가지를 산 주문은 적을 칸이 없고 모종삽이 든 주문을 찾으려면 세 컬럼을 모두 뒤져야 한다. 여럿인 것은 옆이 아니라 아래로, 곧 행으로 늘린다.

무엇이 더 쪼갤 것 없는 값인지는 쓰임이 정한다. "퇴비 20kg"은 오랫동안 값 하나였다. 그러다 29장에서 준호가 비료를 무게로 골라 보고 싶다고 한 날부터 이름과 무게, 둘이 되었다.

`order_sheet`는 상품마다 한 행이고 칸마다 값이 하나라 이미 제1정규형이다. 그런데도 30장의 사고 셋은 모두 이 테이블에서 났다. 여기는 출발선일 뿐이다.

## 2. 부분 종속 떼어 내기: 제2정규형

주문서의 기본 키는 `(order_id, product_id)`다. 다섯 화살표 가운데 키의 반쪽에서 나온 것이 둘 있다. 1번은 주문 번호에서, 4번은 상품 번호에서 나온다. 반쪽이 혼자 정하는 컬럼은, 그 반쪽을 키로 삼는 새 테이블로 내보낸다.

4번부터 해 보자. 상품 이름과 종류를 상품 번호와 함께 새 테이블로 옮기고, 원래 테이블에는 상품 번호만 남긴다. 남긴 번호는 새 테이블을 가리키는 외래 키가 된다. 새 테이블에 들어갈 내용은 주문서에서 겹친 행을 한 번만 뽑으면 나온다.

```sql
SELECT DISTINCT product_id, product_name, kind
FROM order_sheet
ORDER BY product_id;
```

| product_id | product_name | kind |
|---:|---|---|
| 1 | 토마토 모종 | 모종 |
| 2 | 고추 모종 | 모종 |
| 3 | 상추 모종 | 모종 |
| 5 | 퇴비 20kg | 비료 |
| 6 | 요소 비료 20kg | 비료 |

여덟 번 적혀 있던 상품 이름이 다섯 번으로 줄었고, 이제 한 상품은 한 번만 나온다.

주문 번호 쪽도 방법은 같다. 다만 회원 번호 하나만 옮기고 끝낼 수는 없다. 회원 번호가 떠나면 그것이 정하던 이름과 지역이 따라가고, 지역이 정하던 택배사도 따라가야 한다. 30장에서 모은 `order_id`의 폐포가 그대로 새 테이블이 되는 셈이다. 이렇게 나온 셋에 `sheet_order`, `sheet_product`, `sheet_item`이라는 이름을 붙였다.

![주문서가 주문 쪽 네 행, 상품 쪽 다섯 행, 수량과 값만 남은 테이블로 나뉘고 주문 쪽에는 되풀이된 칸 셋이 남은 모습](/images/study-database/31-split-2nf-light.png)
![주문서가 주문 쪽 네 행, 상품 쪽 다섯 행, 수량과 값만 남은 테이블로 나뉘고 주문 쪽에는 되풀이된 칸 셋이 남은 모습](/images/study-database/31-split-2nf-dark.png)

아래의 `sheet_item`에는 주문 번호와 상품 번호, 그리고 둘이 함께 정하는 수량과 값만 남았다. 이렇게 제1정규형이면서 키가 아닌 컬럼이 모두 키 전체에 완전 함수 종속인 것이 **제2정규형**(2NF)이다. 후보 키가 컬럼 하나짜리뿐인 테이블에는 반쪽이라는 것이 없으니, 제1정규형이면 저절로 제2정규형이다.

그렇다면 나누지 말고 주문서의 행마다 번호를 붙여, 기본 키를 컬럼 하나로 만들면 어떨까? 그래도 겹침은 그대로다. 퇴비라는 이름을 정하는 것은 여전히 상품 번호라서, 퇴비를 산 주문마다 그 이름이 또 적힌다. 주문 번호와 상품 번호의 짝도 되풀이되지 않으니 후보 키로 남아 있다. 정규형은 기본 키만이 아니라 후보 키를 모두 놓고 따지므로, 기본 키를 갈아 끼우는 것으로는 벗어날 수 없다.

셋으로 나눈 그림으로 돌아가 보자. 나아진 것은 상품 쪽이다. 새로 들일 모종은 팔리기 전에도 적어 둘 수 있고, 퇴비의 이름은 한 곳에서 고치면 된다. 회원 쪽은 아직 풀리지 않았다. 바탕이 다른 칸이 남아 있고, 초록영농조합의 이름과 지역과 택배사가 두 번 적혀 있다. 들꽃마을은 주문이 없어 여전히 넣을 수 없고, 20413번을 지우면 언덕농원도 사라진다. 회원의 이야기가 주문 번호에 매달려 있기 때문이다.

## 3. 이행 종속 떼어 내기: 제3정규형

`sheet_order`의 키는 주문 번호 하나다. 그런데 이름과 지역을 정하는 것은 회원 번호이고(2번), 택배사를 정하는 것은 지역이다(3번). 둘 다 이 테이블의 키가 아니다. 키가 아닌 컬럼을 거쳐 정해지는 것이니 30장에서 본 이행 종속이다. 고치는 방법은 앞에서와 같다. 화살표의 왼쪽을 키로 삼아 새 테이블로 내보내고, 원래 테이블에는 왼쪽만 남긴다. 이렇게 이행 함수 종속까지 없앤 것이 **제3정규형**(3NF)이다.

2번을 따라 `sheet_member`가, 3번을 따라 `sheet_region`이 나오면 테이블은 다섯이 된다.

![주문서가 주문, 회원, 지역, 상품, 주문 상품의 다섯 테이블로 나뉘어 외래 키로 이어진 모습](/images/study-database/31-split-3nf-light.png)
![주문서가 주문, 회원, 지역, 상품, 주문 상품의 다섯 테이블로 나뉘어 외래 키로 이어진 모습](/images/study-database/31-split-3nf-dark.png)

바탕이 다른 칸이 하나도 없다. 화살표 다섯이 저마다 테이블 하나를 얻었고, 화살표의 왼쪽은 모두 그 테이블의 기본 키가 되었다.

이름 앞의 `sheet_`를 떼면 낯이 익다. `sheet_item`은 `order_item`이고, `sheet_order`는 `orders`다. 회원과 상품도 그대로 있다. 모종 가게의 테이블이 왜 그렇게 나뉘어 있었는지가 여기서 드러난다. 처음 보는 것은 `sheet_region` 하나뿐이다. 배송 담당의 엑셀에만 있던 목록이 제자리를 얻었다.

### 직접 나눠 보기

30장의 `order_sheet`를 만들어 두었다면 그대로 따라 할 수 있다. 가리켜지는 테이블을 먼저 만들어야 하므로 지역에서 시작한다.

::: details 다섯 테이블을 만드는 SQL
```sql
CREATE TABLE sheet_region (
  region  VARCHAR(20) PRIMARY KEY,
  courier VARCHAR(20) NOT NULL
);

CREATE TABLE sheet_member (
  member_id   INT PRIMARY KEY,
  member_name VARCHAR(30) NOT NULL,
  region      VARCHAR(20),
  FOREIGN KEY (region) REFERENCES sheet_region (region)
);

CREATE TABLE sheet_product (
  product_id   INT PRIMARY KEY,
  product_name VARCHAR(30) NOT NULL,
  kind         VARCHAR(10) NOT NULL
);

CREATE TABLE sheet_order (
  order_id  INT PRIMARY KEY,
  member_id INT NOT NULL,
  FOREIGN KEY (member_id) REFERENCES sheet_member (member_id)
);

CREATE TABLE sheet_item (
  order_id   INT NOT NULL,
  product_id INT NOT NULL,
  qty        INT NOT NULL,
  price      INT NOT NULL,
  PRIMARY KEY (order_id, product_id),
  FOREIGN KEY (order_id) REFERENCES sheet_order (order_id),
  FOREIGN KEY (product_id) REFERENCES sheet_product (product_id)
);
```
:::

```sql
INSERT INTO sheet_region
SELECT DISTINCT region, courier FROM order_sheet;

INSERT INTO sheet_member
SELECT DISTINCT member_id, member_name, region FROM order_sheet;

INSERT INTO sheet_product
SELECT DISTINCT product_id, product_name, kind FROM order_sheet;

INSERT INTO sheet_order
SELECT DISTINCT order_id, member_id FROM order_sheet;

INSERT INTO sheet_item
SELECT order_id, product_id, qty, price FROM order_sheet;
```

차례로 3행, 3행, 5행, 4행, 8행이 들어갔다. 나누다가 잃은 것은 없을까? 다섯을 모두 이어 원래 주문서와 견주어 보자. 19장의 `EXCEPT`로 주문서에는 있는데 이은 결과에는 없는 행을 찾는다.

```sql
SELECT * FROM order_sheet
EXCEPT
SELECT o.order_id, i.product_id, m.member_id, m.member_name, m.region,
       r.courier, p.product_name, p.kind, i.qty, i.price
FROM sheet_item i
JOIN sheet_order o ON i.order_id = o.order_id
JOIN sheet_member m ON o.member_id = m.member_id
JOIN sheet_region r ON m.region = r.region
JOIN sheet_product p ON i.product_id = p.product_id;
```

아무 행도 나오지 않는다. 위아래를 바꿔 물어도 마찬가지다. 여덟 행이 빠진 것도 보탠 것도 없이 돌아왔다. 이렇게 다시 이으면 원래대로 돌아오는 나누기를 **무손실 분해**(Lossless Decomposition)라고 한다. 지역이 비어 있는 바람골농장의 주문까지 옮긴다면 `sheet_region`에는 짝이 될 행이 없으니, 이을 때 `LEFT JOIN`을 써야 돌아온다.

아무렇게나 나누면 이렇게 되지 않는다. 회원 쪽에 지역 대신 택배사를 남겼다고 해 보자.

```sql
SELECT m.member_id, m.member_name, r.region
FROM (SELECT DISTINCT member_id, member_name, courier FROM order_sheet) m
JOIN sheet_region r ON m.courier = r.courier
ORDER BY m.member_id, r.region;
```

| member_id | member_name | region |
|---:|---|---|
| 1041 | 언덕농원 | 강원 |
| 1041 | 언덕농원 | 충남 |
| 1042 | 민지네 농장 | 전북 |
| 1043 | 초록영농조합 | 강원 |
| 1043 | 초록영농조합 | 충남 |

회원은 셋인데 다섯 행이 나왔다. 언덕농원이 강원에 있는지 충남에 있는지 이제 알 수 없다. 산들택배가 두 지역을 맡고 있어서, 택배사로 이으면 짝이 둘씩 생긴다. 17장에서 본 대로 찾아가는 컬럼이 키가 아니면 짝이 여럿일 수 있다. 화살표의 왼쪽을 남기고 나누면 그 컬럼이 새 테이블의 키가 되므로 짝은 언제나 하나다. 지금까지 해 온 방법이 곧 손실 없이 나누는 방법이다.

### 세 가지 일을 다시 해 보면

사고가 났던 일을 그대로 되풀이해 본다. 들꽃마을을 넣고, 초록영농조합의 이름을 고치고, 언덕농원의 주문을 지운다.

```sql
START TRANSACTION;
INSERT INTO sheet_member VALUES (1045, '들꽃마을', '전북');
UPDATE sheet_member SET member_name = '초록들영농조합' WHERE member_id = 1043;
DELETE FROM sheet_item WHERE order_id = 20413;
DELETE FROM sheet_order WHERE order_id = 20413;

SELECT member_id, member_name, region
FROM sheet_member
ORDER BY member_id;
ROLLBACK;
```

| member_id | member_name | region |
|---:|---|---|
| 1041 | 언덕농원 | 강원 |
| 1042 | 민지네 농장 | 전북 |
| 1043 | 초록들영농조합 | 충남 |
| 1045 | 들꽃마을 | 전북 |

들꽃마을은 주문이 없어도 들어갔다. 이름은 한 행만 고쳤는데 어긋난 곳이 없다. 하나뿐이던 주문을 지웠는데도 언덕농원은 남아 있다.

달라진 것이 하나 더 있다. 1043번에 다른 이름을 또 적으려고 하면 이렇게 된다.

```sql
INSERT INTO sheet_member VALUES (1043, '초록들영농조합', '충남');
```

```text
ERROR 1062 (23000): Duplicate entry '1043' for key 'sheet_member.PRIMARY'
```

30장에서는 이름이 둘로 갈라져도 말이 없던 데이터베이스다. 회원 번호가 이름을 정한다는 규칙을 그때는 몰랐고, 이제는 기본 키로 알고 있다. 정규화는 겹침을 없애는 일이면서, 사람만 알던 규칙을 키로 바꿔 데이터베이스에 맡기는 일이기도 하다.

배송 담당이 바란 한 장은 이 다섯을 이은 쿼리에 이름을 붙여 뷰로 보여 주면 된다([25장](/study/database/25-views)). 적을 때는 나눠 적고, 볼 때만 한 장으로 본다.

## 4. 키가 아닌 것이 정할 때: BCNF

대개의 테이블은 여기서 끝난다. 그런데 29장에서 남겨 둔 숙제가 하나 있다. 고추를 맡은 도윤에게 들꽃마을의 토마토를 배정하는 행이 `assignment`에 말없이 들어갔다. 준호와 도윤이 맡은 배정만 이름을 붙여 펼쳐 보자.

```sql
SELECT a.member_id, c.name AS crop, s.name AS staff
FROM assignment a
JOIN crop c ON a.crop_id = c.id
JOIN staff s ON a.staff_id = s.id
WHERE a.staff_id IN (3, 5)
ORDER BY a.staff_id, a.member_id;
```

| member_id | crop | staff |
|---:|---|---|
| 1042 | 토마토 | 준호 |
| 1043 | 토마토 | 준호 |
| 1045 | 토마토 | 도윤 |
| 1046 | 고추 | 도윤 |

준호가 토마토를 맡는다는 사실은 두 번 적혔고, 도윤은 토마토도 맡고 고추도 맡은 사람이 되었다. 30장에서 초록영농조합의 이름이 둘로 갈라진 것과 같은 일이다. 28장에서 확인받은 규칙을 화살표로 옮겨 보면 까닭이 보인다.

- 회원의 작물마다 상담사가 한 명 정해진다: `(member_id, crop_id) → staff_id`
- 상담사는 작물 하나만 맡는다: `staff_id → crop_id`

한 작물을 여러 상담사가 맡을 수 있으니 작물이 상담사를 정하지는 않는다.

이 테이블을 지금까지의 잣대로 재면 모두 통과한다. 칸마다 값이 하나다. 후보 키는 둘이다. 기본 키인 `(member_id, crop_id)`가 있고, 상담사를 알면 작물도 알게 되니 `(member_id, staff_id)`로도 한 행을 짚는다. 세 컬럼이 모두 어느 후보 키에든 들어 있어서, 부분 종속이나 이행 종속을 따질 키가 아닌 컬럼은 하나도 없다. 그러니 제3정규형이다. `staff_id → crop_id`가 빠져나간 것은 오른쪽의 `crop_id`가 키에 들어 있어서다. 제2정규형과 제3정규형은 키가 아닌 컬럼이 제자리에 있는지만 따지고, 키에 든 컬럼이 무엇에 딸렸는지는 묻지 않는다.

그 빈틈을 막은 것이 **BCNF**(Boyce-Codd Normal Form, 보이스-코드 정규형)다. 잣대는 오히려 짧아진다. 화살표의 왼쪽에 서는 것은 모두 후보 키여야 한다. 정보처리기사에서는 모든 결정자가 후보 키인 정규형이라고 적는다. 후보 키는 되풀이되지 않으니, 그것이 정하는 사실도 한 번만 적힌다.

`staff_id`는 준호가 두 번 나오는 데서 보이듯 후보 키가 아니다. 그런데도 화살표의 왼쪽에 서 있으니 BCNF에 어긋난다. 이런 테이블을 만날 일은 드물다. 제3정규형과 BCNF가 갈리는 것은 여러 컬럼으로 된 후보 키가 둘 이상이고, 그 둘이 서로 겹칠 때뿐이다. 여기서는 앞에서 본 두 후보 키가 `member_id`에서 겹친다.

고치는 방법은 늘 같다. `staff_id`를 키로 삼아 `crop_id`를 내보낸다. 받아 줄 테이블은 이미 있는 `advisor`다.

![배정에서 상담사가 정하던 작물을 떼어 내, 회원과 상담사의 짝과 상담사와 작물의 짝으로 나눈 모습](/images/study-database/31-bcnf-light.png)
![배정에서 상담사가 정하던 작물을 떼어 내, 회원과 상담사의 짝과 상담사와 작물의 짝으로 나눈 모습](/images/study-database/31-bcnf-dark.png)

준호가 토마토를 맡는다는 사실은 이제 `advisor`에 한 번만 있다. 배정에는 상담사만 적으니, 도윤에게 토마토를 배정하는 일은 적을 방법부터 없다.

### 나누고 나서 잃은 규칙

그런데 이 모양에는 다른 구멍이 있다. 28장에서 배송 담당이 가장 힘주어 말한 것은 "처음 답한 사람이 그 농장 토마토는 계속 봐요"였다. 나누기 전에는 기본 키 `(member_id, crop_id)`가 이 규칙을 지켜 주었다. 봄에 사람이 늘어 하은(4번)도 토마토를 맡았다고 하고, 준호가 보던 민지네 농장을 하은에게도 맡겨 보자.

```sql
CREATE TABLE member_advisor (
  member_id INT NOT NULL,
  staff_id  INT NOT NULL,
  PRIMARY KEY (member_id, staff_id),
  FOREIGN KEY (staff_id) REFERENCES advisor (staff_id)
);

INSERT INTO member_advisor VALUES
  (1042, 3), (1042, 8), (1043, 3), (1044, 8), (1046, 5);
```

```sql
START TRANSACTION;
INSERT INTO advisor VALUES (4, 1);
INSERT INTO member_advisor VALUES (1042, 4);

SELECT c.name AS crop, s.name AS staff
FROM member_advisor a
JOIN advisor v ON a.staff_id = v.staff_id
JOIN crop c ON v.crop_id = c.id
JOIN staff s ON a.staff_id = s.id
WHERE a.member_id = 1042
ORDER BY c.id, s.id;
ROLLBACK;
```

| crop | staff |
|---|---|
| 토마토 | 준호 |
| 토마토 | 하은 |
| 딸기 | 민서 |

민지네 농장의 토마토를 두 사람이 보게 되었는데 오류는 없다. 회원과 작물이 상담사를 정한다는 규칙은 세 컬럼에 걸쳐 있다. 나누고 나니 세 컬럼을 다 가진 테이블이 없어서, 키로 적어 둘 곳도 사라졌다. 나눈 뒤에도 종속을 키로 지킬 수 있는 성질을 **종속성 보존**(Dependency Preservation)이라고 한다. 제3정규형까지는 손실도 없고 종속도 지키면서 나눌 길이 언제나 있지만, BCNF로 나누면 [종속을 잃을 수 있다](https://cs186berkeley.net/notes/note13/).

### 모종 가게의 선택

규칙 둘을 모두 데이터베이스에 맡기고 싶었던 소라는 `assignment`를 나누지 않고 세 컬럼 그대로 두기로 했다. 29장에서 상담이 배정의 `(member_id, crop_id)`를 가리키게 해 둔 것도 까닭이 되었다. 배정에서 작물을 떼어 내면 상담 테이블까지 뜯어고쳐야 한다. 나누지 않는 대신 새던 구멍은 외래 키로 막는다. 상담사와 작물의 짝을 통째로 `advisor`에서 확인하게 하는 것이다.

```sql
DELETE FROM assignment WHERE member_id = 1045 AND crop_id = 1;

ALTER TABLE advisor ADD UNIQUE (staff_id, crop_id);

ALTER TABLE assignment
ADD FOREIGN KEY (staff_id, crop_id) REFERENCES advisor (staff_id, crop_id);
```

잘못 들어간 행을 먼저 지웠다. 남겨 둔 채로는 제약을 걸 수 없다. `advisor`의 짝에는 UNIQUE를 걸었다. `staff_id`가 기본 키이니 짝도 저절로 겹치지 않지만, 외래 키로 가리키려면 그 짝 그대로 걸린 UNIQUE가 있어야 한다. 이제 29장에서 말없이 들어가던 행을 다시 넣어 본다.

```sql
INSERT INTO assignment (member_id, crop_id, staff_id)
VALUES (1045, 1, 5);
```

```text
ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`shop`.`assignment`, CONSTRAINT `assignment_ibfk_4` FOREIGN KEY (`staff_id`, `crop_id`) REFERENCES `advisor` (`staff_id`, `crop_id`))
```

도윤과 토마토라는 짝이 `advisor`에 없어서 막혔다. 회원의 작물마다 상담사 한 명이라는 규칙은 기본 키가, 상담사는 맡은 작물만 본다는 규칙은 외래 키가 지킨다. 준호의 작물은 여전히 여러 번 적히지만, 배정이 남아 있는 동안은 `advisor`만 따로 고칠 수도 없으니 서로 어긋나지 않는다. 겹침을 없애는 대신, 겹친 것이 언제나 같도록 묶어 둔 것이다.

BCNF에 어긋나는 테이블을 만나면, 나누었을 때 잃는 규칙이 있는지부터 본다. 없으면 나눈다. 있으면 나누지 않고 이렇게 묶어 두거나, 나눈 다음 잃은 규칙을 앱이나 트리거에 맡긴다.

## 5. 판별하는 순서

처음 보는 테이블을 만나면 네 가지를 차례로 묻는다.

![네 물음에 차례로 답하며 테이블이 어느 정규형까지 지켰는지 가르고 어긋난 자리에서 할 일을 고르는 순서도](/images/study-database/31-decision-light.png)
![네 물음에 차례로 답하며 테이블이 어느 정규형까지 지켰는지 가르고 어긋난 자리에서 할 일을 고르는 순서도](/images/study-database/31-decision-dark.png)

"예"가 나오면 나누고(네 번째에서는 잃는 규칙이 없을 때만), 나눈 테이블마다 처음부터 다시 묻는다. 두 번째와 세 번째 물음의 키는 기본 키만이 아니라 후보 키를 모두 가리킨다. 그래서 배정의 `crop_id`처럼 정해지는 쪽이 어느 후보 키에든 들어 있으면 거기서는 걸리지 않고, 네 번째에서 걸린다. 넷을 다 지나면 [함수 종속이 키에서만 나오는](https://www.postgresql.org/docs/18/planner-stats.html#PLANNER-STATS-EXTENDED-FUNCTIONAL-DEPS) 테이블만 남는다.

물음에 답하려면 화살표부터 있어야 한다. 세 테이블을 놓고 화살표를 찾는 것부터 연습해 보자. 어느 정규형까지 지켰고, 어긋났다면 어떻게 나눠야 할까?

### 모종이 들어온 기록

준호는 육묘장에서 들어온 모종을 `arrival(arrived_on, product_id, product_name, qty)`에 적는다. 같은 상품은 하루에 한 번만 들어온다.

::: details 답 보기
제1정규형까지만 지켰다. 하루에 상품마다 한 번이니 기본 키는 `(arrived_on, product_id)`이고, 들어온 수량은 둘이 함께 정한다. 그런데 `product_name`은 상품 번호 혼자 정한다. 키의 일부가 정하는 컬럼이므로 부분 종속이다.

`arrival(arrived_on, product_id, qty)`와 `product(product_id, product_name)`로 나눈다. 가게에는 상품 테이블이 이미 있으니, 실제로는 `product_name`을 빼기만 하면 된다.
:::

### 모종판이 놓인 하우스

모종판마다 번호를 붙여 `tray(tray_no, product_id, house_no, house_temp)`에 적는다. 모종판 하나에는 한 상품만 심고, 한 하우스에만 둔다. 하우스마다 맞춰 둔 온도가 하나다.

::: details 답 보기
제2정규형까지 지켰다. 후보 키가 `tray_no` 하나뿐이라 부분 종속은 있을 수 없다. 하지만 온도를 정하는 것은 하우스 번호이고, 하우스 번호는 키가 아니다. `tray_no → house_no → house_temp`로 이어지는 이행 종속이다.

`tray(tray_no, product_id, house_no)`와 `house(house_no, house_temp)`로 나눈다. 나누기 전이라면 1동의 온도를 올린 날 1동에 놓인 모종판의 행을 모두 고쳐야 하고, 모종판이 없는 빈 하우스의 온도는 적을 곳이 없다.
:::

### 종류가 되풀이되는 상품

모종 가게의 `product(id, name, kind, price, stock)`에는 `kind`가 "모종"인 행이 넷이다. 같은 글자가 네 번 되풀이되니 `kind`를 떼어 내야 할까?

::: details 답 보기
떼어 낼 것이 없다. BCNF까지 지켰다. 이름도 종류도 값도 재고도 모두 상품 번호가 정하고, 다른 곳에서 나오는 화살표는 없다.

같은 글자가 되풀이되는 것과 같은 사실이 되풀이되는 것은 다르다. 토마토 모종이 모종이라는 것과 고추 모종이 모종이라는 것은 서로 다른 사실이고, 저마다 한 번씩 적혀 있다. `kind`가 정하는 컬럼이 생기면 그때 나눈다. 이를테면 종류마다 배송비를 매겨 `shipping_fee`를 더하면 `kind → shipping_fee`가 생긴다.
:::

::: tip 핵심 정리
- 정규화는 함수 종속의 왼쪽을 키로 삼아 테이블을 나누는 일이다. 규칙이 키가 되므로 그때부터는 데이터베이스가 지켜 준다.
- 제1정규형은 칸마다 값 하나, 제2정규형은 부분 종속 없음, 제3정규형은 이행 종속 없음, BCNF는 모든 결정자가 후보 키인 것이다.
- 나눈 테이블을 다시 이으면 원래대로 돌아와야 한다(무손실 분해). 함께 남긴 컬럼이 한쪽의 키면 된다.
- BCNF로 나누면 여러 컬럼에 걸친 규칙을 키로 지키지 못할 수 있다. 그럴 때는 나누지 않고, 겹친 짝을 외래 키로 묶는 길이 있다.
- 같은 글자가 되풀이된다고 겹친 것은 아니다. 같은 사실이 되풀이되는지를 본다.
:::

## 문제로 확인하기

::: quiz 확인
30장의 `order_sheet`에 20406번 주문의 두 행을 더 옮겨 담는다. 민지네 농장이 상추 모종 50판과 모종삽 2개를 산 주문이다. 이것을 3절처럼 다섯 테이블로 나누면 `sheet_order`는 (ㄱ)행, `sheet_product`는 (ㄴ)행이 된다.

답: ㄱ = 5 | 5행 / ㄴ = 6 | 6행

주문은 넷에서 하나 늘어 다섯이다. 상품 다섯 가지에는 상추 모종이 이미 있으니 모종삽만 새로 들어와 여섯이 된다.

`sheet_product`가 7행이라고 답했다면 상추 모종을 두 번 적은 것이다. 한 번만 적으려고 나눈 것이다. 민지네 농장도 이미 있으므로 `sheet_member`는 3행 그대로다.
:::

::: quiz 확인
직원이 농장을 찾아간 기록 `visit(staff_id, visited_on, member_id, member_name, region)`이 있다. 직원 한 명은 하루에 농장 한 곳만 찾아가고, 회원 번호마다 이름과 지역이 하나다. 이 테이블은 어느 정규형까지 지켰는가?

1. 제1정규형
2. 제2정규형
3. 제3정규형
4. BCNF

답: 2

기본 키는 `(staff_id, visited_on)`이다. 직원만 알아서는, 또 날짜만 알아서는 정해지는 컬럼이 없으니 부분 종속은 없다. 키가 두 컬럼이라고 늘 부분 종속이 있는 것은 아니다.

그런데 이름과 지역을 정하는 것은 키가 아닌 `member_id`다. 이행 종속이 남아 있어 제3정규형에는 어긋난다. 이름과 지역을 회원 테이블로 옮기면 된다.
:::

::: quiz 확인
직원 명단 `staff_list(id, name, dept_id, dept_name)`이 있다. 직원 번호가 나머지를 모두 정하고, 부서 번호가 부서 이름을 정한다. 이름이 같은 직원이 있을 수 있다. 다음처럼 둘로 나눈 다음 다시 이었을 때, 원래 없던 행이 생길 수 있는 것은?

1. `(id, name, dept_id)`와 `(dept_id, dept_name)`
2. `(id, name)`과 `(id, dept_id, dept_name)`
3. `(id, name, dept_name)`과 `(id, dept_id)`
4. `(id, name)`과 `(name, dept_id, dept_name)`

답: 4

양쪽에 함께 남은 컬럼이 이름인데, 이름은 어느 쪽에서도 키가 아니다. 이름이 같은 직원 둘이 다른 부서에 있으면 저마다 두 부서와 짝이 되어 없던 행이 둘 생긴다.

1번은 부서 번호가 뒤 테이블의 키이고, 2번과 3번은 직원 번호가 양쪽의 키라 짝이 하나뿐이다. 다만 2번에는 `dept_id → dept_name`이라는 이행 종속이 그대로 남는다. 손실 없이 나누는 것과 겹침을 없애는 것은 따로 확인해야 한다.
:::

## 다음 챕터

[더 나누기와 일부러 겹치기](/study/database/32-beyond-bcnf)에서는 BCNF까지 나누고도 남는 겹침을 찾아내고, 거꾸로 주문 총액처럼 일부러 겹쳐 두고 싶은 값을 어떻게 할지 재 보고 정한다.
