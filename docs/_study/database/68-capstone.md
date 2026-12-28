---
title: "종합: 모종 가게를 처음부터 다시"
description: "회원 30만 명의 모종 가게를 빈 종이에서 다시 짓는다. 요구 사항을 수로 적고, 테이블과 인덱스를 정하고, 결제가 낀 주문 한 건을 끝까지 따라간 다음, 운영 계획을 세우고 면접에서 설명하는 순서까지 잡는다."
date: 2026-12-24
tags: [데이터베이스, 설계, 트랜잭션, 면접]
prev: /study/database/67-olap-columnar
next: /study/database/appendix-glossary
---

# 종합: 모종 가게를 처음부터 다시

## 면접 질문

::: details Q1. (기본) 쇼핑몰의 주문을 담을 테이블을 설계해 보라.
회원, 상품, 주문, 주문 상품의 넷에서 시작한다. 주문 하나에 상품이 여럿 담기므로 주문 상품을 따로 두고, 거기에 수량과 그때 팔린 값을 적는다. 상품의 값은 나중에 바뀌기 때문이다. 배송지처럼 따라 바뀌면 안 되는 것도 주문에 베껴 두고, 총액처럼 셈해 낼 수 있는 것은 적지 않는다. 주문은 지우지 않고 상태를 바꾸며, 돈이 오간 일은 결제 테이블에 한 행씩 남긴다.
:::

::: details Q2. (기본) 인덱스는 무엇을 보고 정했는가?
자주 도는 쿼리를 먼저 늘어놓고, 쿼리마다 등호로 거르는 컬럼, 정렬하는 컬럼, 범위로 거르는 컬럼의 차례로 담았다. 한 회원의 주문을 최근 것부터 보는 화면이면 `(member_id, ordered_at)`이다. 만든 다음에는 실행 계획에서 읽은 행의 수가 보여 줄 행의 수와 비슷한지 본다. 인덱스마다 주문을 넣을 때의 일이 하나씩 늘어나므로, 밤에 한 번 도는 쿼리를 위해서는 만들지 않는다.
:::

::: details Q3. (심화) 재고 차감, 적립금 사용, 카드 결제가 주문 하나에 걸려 있다. 트랜잭션을 어떻게 나누겠는가?
데이터베이스 안의 일은 묶고, 카드 결제는 밖에 둔다. 첫째 트랜잭션에서 재고와 적립금을 빼고 주문을 `pending`으로 적어 커밋한다. 연결을 돌려준 채 카드 회사의 답을 받은 다음, 둘째 트랜잭션에서 주문을 `paid`로 바꾸거나 앞에서 뺀 것을 갚는다. 결제를 트랜잭션 안에서 기다리면 그동안 연결과 재고의 락을 쥐고 있어서, 카드 회사가 느려지는 만큼 가게가 멈춘다.
:::

::: details Q4. (심화) 결제를 부탁했는데 답이 오지 않으면 어떻게 하는가?
됐는지 안 됐는지 모르므로 취소도 확정도 하지 않고 `pending`으로 둔다. 몇 분마다 도는 프로그램이 오래된 `pending`을 찾아, 처음과 같은 멱등 키로 결제를 한 번 더 부탁한다. 이미 처리되었다면 처음의 답이 돌아오고, 부탁이 닿은 적이 없다면 그때 결제된다. 그 답을 적는 `UPDATE`에는 상태가 `pending`일 때만이라는 조건을 붙인다. 앱과 이 프로그램이 겹쳐도 한 번만 처리된다.
:::

::: details Q5. (심화) 손님이 열 배로 늘면 무엇부터 하겠는가?
무엇이 모자란지부터 잰다. 느린 쿼리를 고치고, 자주 읽는 것을 캐시에 두고, 읽기를 레플리카로 나누고, 서버를 더 좋은 것으로 바꾸는 것이 먼저다. 샤딩은 그다음이다. 하루 주문이 1,400건인 가게라면 열 배가 되어도 한 대로 넉넉하고, 나누고 나면 JOIN과 트랜잭션이 어려워진다. 대신 가장 바쁜 1분의 쓰기가 서버 힘의 몇 퍼센트인지를 해마다 재어 그때가 얼마나 남았는지 알아 둔다.
:::

::: info 학습 목표
- 요구 사항을 수로 적고, 그 수를 들어 설계를 고를 수 있다.
- 주문, 재고, 정산을 맡는 테이블을 까닭과 함께 설계할 수 있다.
- 화면의 쿼리마다 인덱스를 짝짓고 실행 계획으로 확인할 수 있다.
- 결제가 낀 주문을 트랜잭션 둘로 나누고, 중간에 끊긴 주문을 마저 처리할 수 있다.
- 자기 설계를 까닭과 버린 길까지 넣어 말로 설명할 수 있다.
:::

::: tip 시작하기 전에
앞의 장을 모두 지나왔다고 보고 쓴다. 기억이 흐리면 [29장](/study/database/29-logical-design), [37장](/study/database/37-index-design), [52장](/study/database/52-stock-concurrency), [64장](/study/database/64-distributed-transaction)을 먼저 훑는다.
:::

봄 장사가 끝날 무렵 가게에 새 개발자가 들어왔다. 며칠 동안 테이블을 들여다보던 그가 소라에게 물었다. "처음부터 다시 만드신다면 지금이랑 똑같이 하실 거예요?"

소라는 바로 대답하지 못했다. 지금의 가게는 곤란한 일이 생길 때마다 한 조각씩 고쳐 온 것이다. 주문 번호가 밖에 드러나 있어서 컬럼을 하나 더했고, 적립금이 비어서 기록을 남겼다. 하나하나의 까닭은 다 말할 수 있지만 한자리에 놓고 그려 본 적은 없었다. 그날 저녁 소라는 빈 종이를 꺼냈다.

## 1. 종이에 먼저 적은 것

[28장](/study/database/28-conceptual-design)에서 배운 대로 테이블보다 문장이 먼저다. 가게가 지켜야 하는 일을 적으니 일곱 줄이 되었다.

1. 회원은 이메일로 로그인해 모종과 비료를 주문하고, 제 주문만 본다.
2. 봄 예약이 열리면 주문이 한꺼번에 몰리고, 그마저 상품 하나에 쏠린다. 그래도 있는 것보다 많이 팔지 않는다.
3. 적립금을 섞어 쓰고 나머지는 카드로 낸다. 단추를 두 번 눌러도 주문은 한 건이다.
4. 주문은 지우지 않는다. 그때 팔린 값과 카드로 오간 돈이 남아, 월말에 카드 회사의 명세와 맞아야 한다.
5. 배송 담당은 보낼 주문을 오래된 것부터 보고, 지역을 맡은 택배사에 넘긴다.
6. 달별 매출은 어제까지의 것이면 된다.
7. 사고가 나도 주문은 5분 치까지만 잃고, 2시간 안에 다시 문을 연다.

앞의 다섯은 무엇을 지킬지를 말하고, 뒤의 둘은 얼마나 늦어도 되고 얼마나 잃어도 되는지를 말한다. 봐줄 수 있는 것을 찾아 두면 뒤의 일이 한결 가벼워진다.

### 문장 옆에 수를 적는다

"몰린다"와 "많다"만으로는 아무것도 고를 수 없다. 그래서 줄마다 수를 붙였다. 회원은 30만 명이고 주문은 하루 1,400건쯤 들어온다. 그런데 서버가 견뎌야 하는 것은 하루의 평균이 아니라 가장 바쁜 순간이다. 소라는 봄 예약이 열리는 아침에 하루치가 첫 1분에 몰린다고 잡았다. 1초에 23건이다. 어림이 빗나갈 때를 생각해 열 배 가까이 올려, 1초에 200건을 목표로 삼았다.

쌓이는 양도 셈했다. 2절에서 만들 테이블에 지금의 데이터를 넣어 보니 두 해 치 주문과 담은 상품이 인덱스까지 327MB였다. 열 해를 모아도 2GB가 되지 않는다. 뜻밖에 큰 것은 [56장](/study/database/56-partitioning)의 방문 기록이었다. 30만 행이 28MB이고 하루에 40만 행이 쌓이니, 석 달 치면 3.3GB다. 열 해 치 주문의 두 배에 가깝다. 이렇게 얼마나 쌓일지 미리 셈하는 일을 정보처리기사에서는 용량 산정이라고 부른다.

수를 적고 나니 몇 가지는 벌써 정해졌다. 이만한 양과 이만한 쓰기는 서버 한 대로 넉넉하니 데이터를 여러 서버에 쪼개지 않는다. 주문과 재고와 돈을 함께 고쳐야 하니 [3장](/study/database/03-database-kinds)에서 고른 대로 관계형 하나로 시작한다. 달마다 나눠 둘 것은 주문이 아니라 방문 기록이다.

## 2. 테이블 열하나

문장에서 나온 이름을 상자에 넣고 선을 그었다. 기호를 읽는 법은 28장과 같다.

![회원, 주문, 주문 상품, 상품을 가운데 두고 지역, 결제, 적립금, 적립금 기록, 앞으로의 값을 이은 가게의 ERD](/images/study-database/68-erd-light.png)
![회원, 주문, 주문 상품, 상품을 가운데 두고 지역, 결제, 적립금, 적립금 기록, 앞으로의 값을 이은 가게의 ERD](/images/study-database/68-erd-dark.png)

회색 넷은 2장에서 처음 만난 그 테이블이다. 엑셀에서 옮겨 온 첫날의 뼈대가 회원 30만 명이 될 때까지 버틴 셈이다. 파란 일곱은 곤란한 일을 하나씩 겪으며 더한 것이다. 오른쪽 위의 둘에는 선이 없다. 밖으로 보낼 소식과 달별 매출은 다른 테이블이 가리킬 일이 없는 기록이라서다.

따라 해 보려면 대화창에서 `CREATE DATABASE shop2;`로 빈 데이터베이스를 만들고 `USE shop2;`로 옮겨 간다. 가리켜지는 쪽을 먼저 만들어야 하니 회원과 상품에서 시작한다.

::: details 지역, 회원, 상품, 앞으로의 값을 만드는 SQL
```sql
CREATE TABLE region (
  region  VARCHAR(20) PRIMARY KEY,
  courier VARCHAR(20) NOT NULL
);

CREATE TABLE member (
  id            BIGINT AUTO_INCREMENT PRIMARY KEY,
  name          VARCHAR(30) NOT NULL,
  region        VARCHAR(20),
  address       VARCHAR(200),
  phone         VARCHAR(20),
  email         VARCHAR(100),
  password_hash VARCHAR(255),
  joined_on     DATE NOT NULL,
  UNIQUE KEY uk_email (email),
  FOREIGN KEY (region) REFERENCES region (region)
);

CREATE TABLE product (
  id    BIGINT AUTO_INCREMENT PRIMARY KEY,
  name  VARCHAR(30) NOT NULL,
  kind  VARCHAR(10) NOT NULL,
  price INT NOT NULL,
  stock INT NOT NULL,
  CONSTRAINT price_positive CHECK (price > 0),
  CONSTRAINT stock_not_negative CHECK (stock >= 0)
);

CREATE TABLE product_price (
  product_id BIGINT NOT NULL,
  starts_on  DATE NOT NULL,
  price      INT NOT NULL,
  PRIMARY KEY (product_id, starts_on),
  FOREIGN KEY (product_id) REFERENCES product (id),
  CONSTRAINT next_price_positive CHECK (price > 0)
);
```
:::

번호는 모두 `BIGINT`로 맞췄다. 외래 키는 가리키는 컬럼과 크기까지 같아야 해서, 하나만 `INT`여도 언젠가 걸린다. 이메일에는 UNIQUE를 걸었으니 [34장](/study/database/34-btree-index)에서 로그인을 살린 인덱스가 저절로 따라온다. 들꽃마을처럼 이메일을 적지 않은 회원도 있어 NULL은 받는다. 그런 회원은 이메일을 적은 날부터 로그인할 수 있다. 지역은 배송 담당의 엑셀에만 있던 목록을 [31장](/study/database/31-normalization)에서 나눈 모양 그대로 옮겼다. 봄에 올릴 값처럼 아직 오지 않은 값은 `product_price`에 미리 적어 둔다.

### 결정이 가장 많이 모인 테이블

주문은 앞의 장에서 정한 것이 가장 많이 모이는 자리다.

```sql
CREATE TABLE orders (
  id          BIGINT AUTO_INCREMENT PRIMARY KEY,
  public_id   BINARY(16)  NOT NULL,
  request_id  VARCHAR(64),
  member_id   BIGINT      NOT NULL,
  ordered_at  DATETIME    NOT NULL,
  status      VARCHAR(10) NOT NULL,
  ship_to     VARCHAR(200),
  courier     VARCHAR(20),
  point_used  INT NOT NULL DEFAULT 0,
  UNIQUE KEY uk_public_id (public_id),
  UNIQUE KEY uk_request_id (request_id),
  INDEX idx_member_ordered (member_id, ordered_at),
  INDEX idx_status_ordered_member (status, ordered_at, member_id),
  INDEX idx_ordered (ordered_at),
  FOREIGN KEY (member_id) REFERENCES member (id),
  CONSTRAINT orders_status_known
    CHECK (status IN ('pending', 'paid', 'shipping', 'done', 'canceled'))
);

CREATE TABLE order_item (
  order_id   BIGINT NOT NULL,
  product_id BIGINT NOT NULL,
  qty        INT NOT NULL,
  price      INT NOT NULL,
  PRIMARY KEY (order_id, product_id),
  INDEX idx_product (product_id),
  FOREIGN KEY (order_id) REFERENCES orders (id),
  FOREIGN KEY (product_id) REFERENCES product (id),
  CONSTRAINT qty_positive CHECK (qty > 0)
);
```

맨 먼저 눈에 띄는 것은 주문 하나에 번호가 셋이나 붙는다는 점이다. `id`는 안에서 테이블을 잇는 번호라 작고 차례대로 붙는 것이 좋다. `public_id`는 주소창과 문자 메시지에 내보내는 번호다. 앱이 UUIDv7으로 만들어, 하루에 몇 건이 팔리는지 짐작하지 못하게 한다([35장](/study/database/35-clustered-pk)). `request_id`는 주문서를 여는 순간 손님의 화면이 만드는 멱등 키다(64장). 뒤의 둘을 하나로 합치고 싶어지지만 만드는 쪽이 다르다. 손님의 화면에서 온 값은 꾸며 낼 수도 있으니 밖에 내보일 번호로 쓰지 않는다.

`order_item.price`, `ship_to`, `courier`는 모두 그때의 것을 적는 칸이다. 앞의 둘은 주문할 때 적고, `courier`는 상자를 넘기며 상태를 `shipping`으로 바꿀 때 적는다. 상품의 값이 오르고, 농장이 이사하고, 지역을 맡은 택배사가 바뀌어도 지난 주문은 그대로 남아야 한다. 거꾸로 총액은 어디에도 없다. 담은 상품에서 언제든 셈해 낼 수 있어서다([32장](/study/database/32-beyond-bcnf)).

PostgreSQL이라면 `AUTO_INCREMENT`를 `GENERATED ALWAYS AS IDENTITY`로, `BINARY(16)`을 `UUID`로, `DATETIME`을 `TIMESTAMP`로 바꾼다. `UNIQUE KEY uk_email (email)`은 `CONSTRAINT uk_email UNIQUE (email)`이라고 쓴다. `INDEX`로 시작하는 줄은 테이블을 만든 다음 `CREATE INDEX`로 따로 적는다.

### 돈은 오갈 때마다 한 행

::: details 결제, 적립금, 보낼 소식, 달별 매출을 만드는 SQL
```sql
CREATE TABLE payment (
  order_id BIGINT      NOT NULL,
  kind     VARCHAR(10) NOT NULL,
  amount   INT         NOT NULL,
  paid_at  DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (order_id, kind),
  FOREIGN KEY (order_id) REFERENCES orders (id)
);

CREATE TABLE point_account (
  member_id BIGINT PRIMARY KEY,
  balance   INT NOT NULL,
  FOREIGN KEY (member_id) REFERENCES member (id),
  CONSTRAINT balance_not_negative CHECK (balance >= 0)
);

CREATE TABLE point_log (
  id        BIGINT AUTO_INCREMENT PRIMARY KEY,
  order_id  BIGINT,
  rental_id BIGINT,
  kind      VARCHAR(10) NOT NULL,
  member_id BIGINT      NOT NULL,
  amount    INT         NOT NULL,
  logged_at DATETIME(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  UNIQUE KEY uk_order_kind (order_id, kind),
  UNIQUE KEY uk_rental_kind (rental_id, kind),
  FOREIGN KEY (order_id) REFERENCES orders (id),
  FOREIGN KEY (member_id) REFERENCES point_account (member_id),
  CONSTRAINT order_or_rental
    CHECK ((order_id IS NULL) <> (rental_id IS NULL))
);

CREATE TABLE outbox (
  id      BIGINT AUTO_INCREMENT PRIMARY KEY,
  type    VARCHAR(30) NOT NULL,
  body    JSON NOT NULL,
  sent_at DATETIME(6)
);

CREATE TABLE monthly_summary (
  month    CHAR(7) PRIMARY KEY,
  sales    BIGINT NOT NULL,
  saved_at DATETIME NOT NULL
);
```
:::

32장에서는 쿠폰이 쓰이는 날 실제로 받은 돈을 적을 컬럼이 있어야 한다고 했다. 정산까지 놓고 보니 컬럼 하나로는 모자랐다. 7월에 결제하고 8월에 취소한 주문은 카드 회사의 명세에 두 번 나온다. 7월에 받은 돈으로 한 번, 8월에 돌려준 돈으로 한 번이다. 주문에 칸을 하나만 두면 둘 가운데 하나를 덮어쓰게 된다. 그래서 돈이 오갈 때마다 `payment`에 한 행을 적는다. 받은 것은 `pay`, 돌려준 것은 `refund`다. 돌려준 돈은 음수로 적어, 하루치를 더하기만 하면 명세와 맞대어 볼 값이 나오게 한다. 주문은 통째로만 취소하므로 종류마다 한 행이면 된다. 그래서 주문과 종류를 묶어 기본 키로 삼았고, 64장의 `point_log`처럼 같은 결제를 두 번 적지 못한다.

그 적립금은 다시 주문과 한 데이터베이스에 두었다. 64장에서는 농기계 대여에도 쓰려고 떼어 냈다가, 5,000원이 비는 일을 겪고 사가와 아웃박스를 배워야 했다. 다시 짓는다면 떼지 않는다. 한곳에 있으면 모종 주문은 `BEGIN`과 `COMMIT`으로 끝난다.

적립금을 대여에 쓰려면 대여 사이트가 이쪽에 부탁한다. 그런데 대여에는 모종 주문의 번호가 없으니 64장의 `point_log` 그대로는 적을 곳이 없다. 그래서 `order_id`를 비울 수 있게 하고, 대여 번호를 적을 `rental_id`를 나란히 두었다. 둘 가운데 꼭 하나만 적혔는지는 CHECK가 본다. 비울 수 있는 컬럼은 기본 키에 넣지 못하므로, 한 주문의 `use`는 한 행뿐이라는 약속은 UNIQUE로 옮겼다. UNIQUE는 빈칸끼리 겹친다고 보지 않아서([10장](/study/database/10-constraints)) 주문과 대여가 서로를 막지 않는다.

대여 기록은 여전히 다른 데이터베이스에 있으니 64장의 어려움이 그쪽에는 남는다. 답을 듣지 못한 대여 사이트는 같은 대여 번호로 다시 부탁한다. 두 번째 부탁은 `uk_rental_kind`에 걸려, 적립금은 한 번만 빠진다. 모든 주문이 치르던 수고를 이제 대여만 치른다.

나머지는 앞에서 만든 모양 그대로 붙는다. 직원과 부서는 2장의 것을 먼저 옮긴다. 상담사가 직원을 가리키기 때문이다. 재배 상담은 29장 6절의 테이블에서 세 가지만 고친다. `member_id`를 `BIGINT`로 맞추고, `advisor`에 `UNIQUE (staff_id, crop_id)`를 처음부터 걸고, `assignment`의 외래 키는 그 짝을 가리키게 한다(31장). 방문 기록은 56장의 파티션 테이블을 쓴다. 시각은 이번에도 서울 시각으로 적는다. 바다 건너에 팔 생각이 있었다면 UTC로 적었을 것이다([9장](/study/database/09-date-other-types)).

::: details shop_big의 데이터를 옮겨 담는 SQL
주문과 담은 상품이 250만 행이라 2분쯤 걸린다. 옛 주문의 `public_id`는 앱 대신 SQL로 만든다. 주문한 시각으로 앞의 열두 자리를, `MD5`로 나머지를 채워 UUIDv7의 모양을 맞춘다. 실습 파일에 없는 전화번호, 주소, 결제 기록은 비워 둔다. 민지네 농장과 딸기 모종과 적립금을 적는 세 문장은 4절을 위한 것이고, 맨 끝의 `ANALYZE TABLE`은 3절의 실행 계획이 맞게 나오도록 통계를 새로 모은다([40장](/study/database/40-optimizer)).

```sql
SET time_zone = '+09:00';

INSERT INTO region (region, courier) VALUES
  ('전북', '들판택배'), ('전남', '들판택배'), ('경북', '들판택배'), ('경남', '들판택배'),
  ('제주', '들판택배'), ('경기', '산들택배'), ('강원', '산들택배'), ('충남', '산들택배');

INSERT INTO member (id, name, region, email, joined_on)
SELECT id, name, region, email, joined_on
FROM shop_big.member;

INSERT INTO product (id, name, kind, price, stock)
SELECT id, name, kind, price, stock
FROM shop_big.product;

INSERT INTO orders (id, public_id, member_id, ordered_at, status)
SELECT id,
       UNHEX(CONCAT(LPAD(HEX(UNIX_TIMESTAMP(ordered_at) * 1000), 12, '0'),
                    '7', SUBSTR(MD5(id), 1, 3), '8', SUBSTR(MD5(id), 4, 15))),
       member_id, ordered_at, status
FROM shop_big.orders;

INSERT INTO order_item (order_id, product_id, qty, price)
SELECT order_id, product_id, qty, price
FROM shop_big.order_item;

UPDATE member SET name = '민지네 농장' WHERE id = 1042;
INSERT INTO product (id, name, kind, price, stock) VALUES (1001, '딸기 모종', '모종', 2500, 40);
INSERT INTO point_account (member_id, balance) VALUES (1042, 50000);
ANALYZE TABLE region, member, product, orders, order_item;
```
:::

## 3. 화면 셋을 받치는 인덱스

`orders`에는 `INDEX`로 시작하는 줄이 셋 있다. 하나하나가 날마다 수없이 열리는 화면의 짝이다. 첫째는 손님이 보는 "내 주문"이다([36장](/study/database/36-composite-covering)).

```sql
SELECT id, ordered_at, status, point_used
FROM orders
WHERE member_id = 1
ORDER BY ordered_at DESC
LIMIT 5;
```

둘째는 배송 담당의 "보낼 주문"이다. 새로 생긴 지역 테이블 덕에 어느 택배사에 넘길지까지 한 번에 나온다.

```sql
SELECT o.id, m.name, m.region, r.courier
FROM orders o
JOIN member m ON o.member_id = m.id
LEFT JOIN region r ON m.region = r.region
WHERE o.status = 'paid'
ORDER BY o.ordered_at
LIMIT 20;
```

스무 행 가운데 앞의 셋과 끝의 하나를 옮겼다.

| id | name | region | courier |
|---:|---|---|---|
| 995001 | 농장048761 | 전남 | 들판택배 |
| 995002 | 농장253593 | 전남 | 들판택배 |
| 995003 | 농장000125 | 전남 | 들판택배 |
| … | … | … | … |
| 995020 | 농장069010 | 전남 | 들판택배 |

지역을 이을 때만 `LEFT JOIN`을 쓴 데에는 까닭이 있다. 줄인 행 가운데 995011번은 지역이 비어 있는 회원의 주문이다. `JOIN`이었다면 화면에서 빠져 아무도 보내지 않았을 것이다. 택배사가 NULL로 나온 주문은 배송 담당이 전화로 확인한다.

셋째는 모든 회원의 최근 주문 스무 건에 이름과 총액을 붙인 목록이다. 쿼리는 [44장](/study/database/44-query-tuning) 5절에서 고친 것을 그대로 쓴다. 스무 건을 먼저 고르고 나서 잇는 그 쿼리다.

::: details 최근 주문 목록의 쿼리
```sql
WITH recent AS (
  SELECT id, member_id, ordered_at
  FROM orders
  ORDER BY ordered_at DESC
  LIMIT 20
)
SELECT r.id, m.name, r.ordered_at, SUM(i.qty * i.price) AS total
FROM recent r
JOIN member m ON r.member_id = m.id
JOIN order_item i ON i.order_id = r.id
GROUP BY r.id, m.name, r.ordered_at
ORDER BY r.ordered_at DESC;
```
:::

셋에 `EXPLAIN`을 붙여, 차례로 필요한 칸만 모았다.

```text
화면            table       type    key                        rows  Extra
내 주문         orders      ref     idx_member_ordered         1923  Backward index scan
보낼 주문       o           ref     idx_status_ordered_member  5000  Using index
                m           eq_ref  PRIMARY                       1
                r           eq_ref  PRIMARY                       1
최근 주문 목록  orders      index   idx_ordered                  20  Backward index scan
                <derived2>  ALL     NULL                         20  Using temporary; Using filesort
                m           eq_ref  PRIMARY                       1
                i           ref     PRIMARY                       1
```

셋 모두 제 짝인 인덱스를 골랐다. 하나 있는 `ALL`은 먼저 골라 둔 스무 행(`<derived2>`)을 훑는 줄이다. 그 줄의 `Using temporary`와 `Using filesort`도 스무 건을 묶고 세우는 일이라 걱정할 것이 없다. 앞의 두 화면은 `rows`가 화면의 행보다 훨씬 크다. 이 칸은 조건에 맞는 행을 어림한 것이라 `LIMIT`에서 멈추는 것을 셈에 넣지 않는다. 정말 얼마나 읽는지는 [42장](/study/database/42-explain-analyze)의 `EXPLAIN ANALYZE`로 센다.

| 화면 | 보여 주는 행 | 읽은 행 |
|---|---:|---:|
| 내 주문 | 5 | 5 |
| 보낼 주문 | 20 | 59 |
| 최근 주문 목록 | 20 | 67 |

이은 테이블에서 읽은 것까지 모두 더한 수다. 주문이 100만 건인데 읽은 것은 많아야 예순일곱 행이고, 셋 다 1밀리초가 걸리지 않았다. 주문이 열 배로 늘어도 이 수는 그대로다.

### 만들지 않은 인덱스

인덱스를 더할 때마다 읽기만 빨라지는 것은 아니다. `orders`를 재어 보니 행이 든 테이블이 70MB, 인덱스 다섯이 133MB다. 주문 한 건을 넣으면 여기서 B+Tree 여섯, `order_item`에서 둘을 고친다. 그래서 화면이 없는 것은 만들지 않았다. 결제한 날로 찾는 정산은 밤에 한 번 도니 `payment.paid_at`에 인덱스를 두지 않는다. 오래된 손님의 취소를 찾는 화면은 "보낼 주문"의 인덱스를 함께 쓴다(37장). 이 인덱스는 다음 절에서 한 번 더 일한다.

## 4. 주문 한 건을 끝까지

봄 예약이 열린 아침, 민지네 농장이 딸기 모종 30판을 담았다. 75,000원 가운데 5,000원은 적립금으로, 70,000원은 카드로 낸다. 재고와 적립금과 주문은 함께 되거나 함께 안 되어야 한다. 카드 결제는 남의 회사에서 일어나는 일이라 그 안에 넣을 수 없다. 그래서 결제를 가운데 두고 트랜잭션을 둘로 나눈다([45장](/study/database/45-transaction-acid)).

![앱이 재고와 적립금을 빼며 pending으로 커밋하고, 카드 회사의 승인을 받아 둘째 트랜잭션에서 paid로 바꾸는 흐름](/images/study-database/68-order-flow-light.png)
![앱이 재고와 적립금을 빼며 pending으로 커밋하고, 카드 회사의 승인을 받아 둘째 트랜잭션에서 paid로 바꾸는 흐름](/images/study-database/68-order-flow-dark.png)

3번에서 하는 일을 SQL로 옮겼다. `UUID_TO_BIN`은 36글자로 적은 UUID를 16바이트로 바꾸는 함수다. 손으로 치느라 썼을 뿐, 앱은 만든 16바이트를 바로 넣는다. 대화창을 새로 열었다면 `SET time_zone = '+09:00';`부터 보낸다.

```sql
BEGIN;

UPDATE product
SET stock = stock - 30
WHERE id = 1001
  AND stock >= 30;       -- 0행이면 재고가 모자란다

UPDATE point_account
SET balance = balance - 5000
WHERE member_id = 1042
  AND balance >= 5000;   -- 0행이면 적립금이 모자란다

INSERT INTO orders (public_id, request_id, member_id, ordered_at, status, ship_to, point_used)
VALUES (UUID_TO_BIN('01a2a558-f95c-7c31-9b2e-5f0d8a61c4e7'), 'c0f6e1d2-83ab-4f57-a1c9-2b7e64d0953f',
        1042, NOW(), 'pending', '전북 새싹군 모종로 12', 5000);

SET @order_id = LAST_INSERT_ID();

INSERT INTO order_item (order_id, product_id, qty, price)
SELECT @order_id, id, 30, price
FROM product
WHERE id = 1001;

INSERT INTO point_log (order_id, kind, member_id, amount)
VALUES (@order_id, 'use', 1042, -5000);

COMMIT;
```

재고가 맨 앞이다. 담은 상품을 먼저 적으면 [50장](/study/database/50-deadlock)의 데드락을 만난다. 적립금도 같은 까닭으로 잔액부터 빼고 기록은 나중에 적는다. 상품이 여럿이면 번호가 작은 것부터 뺀다. 앱은 `UPDATE`가 바꾼 행의 수를 보고, 0이면 롤백한 다음 무엇이 모자란지 알린다. 팔린 값은 앱이 보내지 않고 방금 잠근 상품의 행에서 베꼈다. 화면을 열어 둔 사이에 값이 바뀌었다면 카드에 부탁할 돈이 달라진다. 그래서 커밋하기 전에 손님이 본 금액과 견주고, 다르면 롤백한 다음 새 값을 보여 주며 다시 묻는다.

커밋하고 나면 연결을 풀에 돌려주고 5번에서 카드 회사에 부탁한다. 승인이 오면 8번의 둘째 트랜잭션이 주문을 끝낸다. 방금 만든 주문은 1000001번이다.

```sql
BEGIN;

UPDATE orders
SET status = 'paid'
WHERE id = 1000001
  AND status = 'pending';   -- 0행이면 이미 끝난 주문이다

INSERT INTO payment (order_id, kind, amount)
VALUES (1000001, 'pay', 70000);

INSERT INTO outbox (type, body)
VALUES ('order.paid', '{"order_id": 1000001}');

COMMIT;
```

마지막에 적은 것은 밖으로 보낼 소식이다. 민지에게 갈 문자는 따로 도는 프로그램이 이 테이블을 읽어 보낸다(64장). 문자 회사가 멈춰 있어도 주문은 끝난다.

두 트랜잭션은 모두 [51장](/study/database/51-serializable) 4절의 `inTransaction`으로 감싼다. 데드락으로 되돌아가면 `BEGIN`부터 세 번까지 다시 한다. 락을 기다리다 시간이 다 된 1205는 손님이 화면을 보고 있으니 다시 하지 않고 바로 알린다([53장](/study/database/53-lock-wait-queue)). 다시 할 오류인지는 51장의 `canRetry`가 가린다. 거기서 1205를 받아 주는 마지막 줄만 지우면 될 것 같지만 그것으로는 모자란다. MySQL의 자바 드라이버가 1205에도 데드락과 같은 `40001`을 붙여 올리기 때문이다. 오류 번호가 1205인지부터 보고, 맞으면 거짓을 돌려주게 한다.

### 결제를 안에서 기다렸다면

트랜잭션 하나로 묶고 그 안에서 카드 회사를 부르면 코드는 훨씬 짧다. 그래도 나눈 까닭은 1절에서 적은 수에 있다. 앱 서버 세 대가 프라이머리에 연결을 열 개씩 쥐면 모두 서른 개다. 카드 회사가 0.3초 만에 답한다면 연결 하나가 1초에 세 건쯤을 치르니, 서른 개로는 100건이 끝이다. 목표의 절반이다.

정말 그런지 새 설계를 따로 띄운 MySQL에 옮기고, 카드 회사 대신 0.3초를 쉬게 해서, 여러 상품에 흩은 주문을 1초에 200건씩 8초 동안 넣어 보았다. 안에서 기다린 코드는 1,600건 가운데 568건을 받지 못했다. 모두 연결을 3초 기다리다 돌아간 손님이다. 주문이 들어온 8초에 마지막 손님이 기다린 3초를 더해도 11초이니, 셈으로도 1,100건이 끝이다. 밖에서 기다린 코드는 1,600건을 모두 받았다. 카드 회사의 답을 기다리는 동안 연결을 돌려주어, 다른 주문이 그것을 쓰기 때문이다.

한 상품에 몰리면 차이는 더 벌어진다. 안에서 기다리는 코드는 딸기 모종의 행을 0.3초 동안 쥔다. 한 행은 한 번에 한 사람만 고치니, 연결이 몇 개든 1초에 세 건을 넘길 수 없다. 넣어 보아도 그보다 적었다. 밖에서 기다리면 행을 쥐는 시간이 문장 몇 개와 커밋 한 번으로 준다. 그래도 끝은 있다. 52장에서 딸기 모종 한 행이 받아 낸 주문이 1초에 800건쯤이었는데, 이 주문은 그때보다 적는 것이 많아 그만큼은 받지 못한다. 봄이 오기 전에 진짜 서버에서 한 상품에 200건을 넣어 보고, 모자라면 53장에서처럼 주문을 줄로 세워 차례로 처리한다.

### 끝까지 가지 못한 주문

남은 것은 일이 틀어졌을 때다. 네 가지를 미리 정해 두었다.

카드가 거절되면 뺀 것을 갚는다. 둘째 트랜잭션에서 상태를 `canceled`로 바꾸고, 재고 30판과 적립금 5,000원을 더하고, `point_log`에 `refund`를 적는다. 여기서도 첫 문장에 `status = 'pending'`이라는 조건을 붙이고, 0행이면 거기서 멈춘다. 같은 주문에 두 번 해 보아도 재고는 한 번만 돌아왔다. 손님이 다른 카드로 내겠다고 하면 새 멱등 키로 주문을 새로 넣는다. 같은 키로는 취소된 주문과 거절이라는 처음의 답만 돌아온다.

단추를 두 번 누르면 둘째 요청은 `orders`에 넣는 문장에서 `uk_request_id`에 걸린다. 앞에서 뺀 재고와 적립금은 롤백으로 돌아온다. 그런데 재고가 40판뿐이면 거기까지 가지도 못한다. 첫째 요청이 30판을 가져갔으니 둘째는 맨 앞의 `UPDATE`에서 0행을 받고, 이미 산 손님에게 모자란다고 답하게 된다. 그래서 어디서 실패했든 답하기 전에 그 멱등 키의 주문이 있는지부터 찾는다. 있으면 그 주문을 돌려준다. 찾을 때는 회원 번호도 함께 보아, 남의 키를 들고 온 요청에 남의 주문을 내주지 않는다. 같은 요청 둘을 한꺼번에 보내기를 재고 40판과 100판에서 200번씩 해 보았더니 언제나 주문은 하나였고 둘 다 같은 번호를 받았다.

카드 회사의 답이 오지 않으면 주문은 `pending`으로 남는다. 앱이 그 사이에 꺼져도 마찬가지다. 5분마다 도는 프로그램이 이런 주문을 찾는다.

```sql
SELECT id, request_id
FROM orders
WHERE status = 'pending'
  AND ordered_at < NOW() - INTERVAL 5 MINUTE
ORDER BY ordered_at
LIMIT 100;
```

민지네 농장의 주문은 벌써 끝났으니 지금은 아무 행도 나오지 않는다. 나온 것이 있으면 그 주문의 멱등 키로 결제를 한 번 더 부탁한다. 카드 회사가 이미 처리했다면 처음의 답이 돌아오고, 부탁이 닿은 적이 없다면 그때 결제된다(64장). 승인이면 확정하고 거절이면 갚는다. 뒤늦게 깨어난 앱이 같은 일을 하더라도 상태의 조건이 하나만 통과시킨다. 이 쿼리는 "보낼 주문"의 인덱스를 탄다. 등호가 상태이고 그다음이 시각인 것까지 똑같아서, 새로 만들 것이 없었다.

마지막은 우리가 모르는 채로 샌 것이다. 밤마다 두 가지를 맞대어 본다. 먼저 하루 동안 `payment`에 적힌 돈을 카드 회사의 명세와 견준다. 다음으로 취소하지 않은 주문의 `point_used`를 모두 더한다. 이 값은 `point_log`에서 주문 번호가 있는 `use`와 `refund`를 더해 부호만 바꾼 것과 같아야 한다. 대여에 쓴 것은 대여 사이트의 기록과 따로 맞대어 본다.

## 5. 문을 연 뒤의 계획

설계가 끝나도 가게는 돌아가야 한다. 소라는 서버와 드나드는 사람을 그림 한 장에 그렸다.

![앱 서버 셋이 프라이머리와 레플리카에 나눠 붙고, 백업이 가게 안의 서버와 바깥 저장소로 가는 구조](/images/study-database/68-servers-light.png)
![앱 서버 셋이 프라이머리와 레플리카에 나눠 붙고, 백업이 가게 안의 서버와 바깥 저장소로 가는 구조](/images/study-database/68-servers-dark.png)

앱 서버는 세 대다. 서버마다 풀을 둘 둔다. 하나는 프라이머리에, 하나는 레플리카에 붙고, 저마다 연결을 열 개씩 쥔다. 연결과 락을 기다리는 시간은 모두 3초로 줄여, 어디 하나가 막히면 일찍 물러나게 한다([54장](/study/database/54-connection-pool)). 연결을 맺을 때 시간대도 서울로 맞춘다.

주문과 재고와 적립금은 프라이머리에서 읽고 쓴다. 상품 목록과 지난 주문과 보고서는 조금 늦어도 되니 레플리카에서 읽는다. 방금 주문한 손님의 "내 주문"만은 5초 동안 프라이머리에서 읽어, 넣은 주문이 빠져 보이지 않게 한다([55장](/study/database/55-replication)).

레플리카가 막아 주는 것은 서버가 망가진 날뿐이다. 누가 회원을 잘못 지우면 레플리카에서도 똑같이 지워진다. 그날을 위한 백업은 1절에 적은 5분과 2시간이 모양을 정한다. 새벽 4시마다 전체를 뜨고, 그 뒤에 바뀐 것을 적은 바이너리 로그는 5분마다 옮긴다([57장](/study/database/57-backup)). 둘 다 가게 안의 백업 서버에 두고, 바깥 저장소에도 한 벌씩 더 보낸다. 전체와 로그가 있으면 잘못 보낸 문장 바로 앞까지 되돌릴 수 있다([58장](/study/database/58-restore-pitr)). 매일의 것은 두 주, 매달 1일의 것은 한 해 동안 남긴다. 한 달에 한 번은 바깥 저장소의 파일만 가지고 빈 서버에 어제 오후 3시의 가게를 만들어 보고, 2시간 안에 되는지 시간을 잰다.

계정은 하는 일마다 나눈다([59장](/study/database/59-accounts-privileges)).

| 계정이나 역할 | 쓰는 곳 | 하지 못하는 일 |
|---|---|---|
| `shop_app` | 앱 서버 | 행 지우기, 구조 바꾸기 |
| `shop_batch` | 밤의 집계 | 회원 읽기 |
| `shop_deploy` | 배포 도구 | 다른 데이터베이스 보기 |
| `delivery_team` | 배송 담당 | 이메일 보기 |
| `reader`, `fixer` | 소라와 개발자 | `fixer`를 켜기 전에 고치기 |

오른쪽 칸이 나눈 까닭이다. 어느 하나가 새어 나가거나 실수하더라도 거기에 적힌 일은 일어나지 않는다. 새로 생긴 테이블의 권한은 59장의 것에 더한다. 앱은 `payment`와 적립금과 `outbox`에 적을 수 있어야 하고, 배송 담당은 `region`을 읽고 `orders.courier`를 고칠 수 있어야 한다.

회원의 비밀번호는 Argon2id로 해시해 `password_hash`에 담고, 밖에 두는 백업은 파일째 잠근다([61장](/study/database/61-encryption-audit)). 손님이 제 주문만 보게 하는 일은 계정으로 되지 않는다. 앱이 주문을 열 때마다 로그인한 회원의 것인지 확인한다.

밤에 할 일은 넷이다. 0시가 되자마자 그날부터 바뀌는 값을 `product_price`에서 상품으로 옮긴다. 그다음에 이번 달과 지난달의 매출을 다시 셈해 `monthly_summary`에 적고, 4절의 두 가지를 맞대어 보고, 방문 기록에 앞으로 쓸 파티션이 있는지 확인한다. 넷 모두 `shop_batch`가 맡으므로, 상품의 `price`를 고칠 권한과 맞대어 볼 테이블을 읽을 권한을 더해 준다.

### 자라면 할 일의 순서

새 개발자가 그림을 보다가 물었다. "손님이 더 늘면 이걸로 안 되지 않아요?" 소라는 [62장](/study/database/62-sharding)에서 적어 둔 순서를 꺼냈다. 무엇이 모자란지부터 재고, 값싼 것부터 한다.

1. 느린 쿼리를 찾아 고친다.
2. 상품 목록처럼 자주 읽는 것을 캐시에 둔다.
3. 레플리카를 더 붙인다.
4. 지난 기록을 파티션째 치운다.
5. 서버를 더 좋은 것으로 바꾼다.
6. 방문 기록을 다른 서버로 옮긴다.

레플리카 한 대와 방문 기록의 파티션은 이미 들어 있으니 셋째와 넷째는 반쯤 해 둔 셈이다. 샤딩은 여섯을 다 하고도 쓰기가 넘칠 때 꺼낸다. 그때가 얼마나 남았는지 알려고 봄마다 가장 바쁜 1분의 쓰기가 서버 힘의 몇 퍼센트인지 잰다.

새 그림에서 빠진 것도 하나 있다. [63장](/study/database/63-cap-consensus)에서 가게는 전기 공사로 두 시간을 멈춘 뒤 전주에 전산실을 빌리고, 재고를 MySQL 다섯 대에 함께 적었다. 소라는 이것을 거두었다. 1절에서 2시간까지는 멈춰도 된다고 정했으니, 서울이 꺼진 날에는 바깥 저장소의 백업으로 다른 곳에 가게를 다시 열면 된다. 다섯 대를 두어도 그날 멈추기는 마찬가지다. 서울의 셋이 꺼지면 전주의 둘은 과반수가 되지 못한다. 어느 한 곳을 잃어도 이어 가려면 전산실이 셋이어야 하고, 재고를 고칠 때마다 다른 전산실의 답을 기다려야 한다. 잠깐도 멈추면 안 된다는 문장이 1절에 더해지는 날, 그만한 비용을 치를지 다시 생각한다.

보고서는 주문과 다른 길로 자란다. 묻는 것이 정해져 있는 동안은 `monthly_summary`로 되고, 가끔 도는 무거운 쿼리는 레플리카가 받는다. 묻는 것이 날마다 달라지고 봐야 할 곳이 여럿이 되면 그때 매출 창고를 따로 짓고 밤마다 옮겨 담는다([66장](/study/database/66-data-warehouse)). 그 창고마저 답이 늦어 사람들이 묻기를 그만둘 때쯤이면, 컬럼끼리 모아 저장하는 제품으로 옮긴다([67장](/study/database/67-olap-columnar)).

## 6. 이 이야기를 말로 하기

그림을 다 그린 소라에게 새 개발자가 한 번 더 물었다. "면접에서 설계를 설명해 보라고 하면 이걸 어떻게 다 말해요?" 다 말하지 않는다. 듣는 사람이 따라올 수 있는 차례로 뼈대를 말하고, 묻는 자리에서 깊이 들어간다. 소라는 1분 남짓으로 이렇게 말했다.

> 회원 30만 명에 하루 주문이 1,400건인 모종 가게입니다. 봄 예약 때 하루치가 1분에 몰린다고 보고 1초에 200건을 목표로 잡았습니다. 이 정도면 관계형 데이터베이스 한 대로 충분해서 쪼개지 않았습니다. 테이블은 회원, 상품, 주문, 주문 상품이 중심이고, 팔린 값은 그때의 것을 주문 상품에 남깁니다. 가장 신경 쓴 곳은 주문 한 건입니다. 재고와 적립금은 조건을 붙인 UPDATE로 빼고 주문을 결제 대기로 커밋한 다음, 카드 결제는 트랜잭션 밖에서 부탁합니다. 안에서 기다리면 연결 서른 개로 1초에 100건밖에 받지 못하기 때문입니다. 두 번 누른 주문은 멱등 키로 막고, 답이 없는 결제는 5분 뒤에 같은 키로 다시 부탁합니다. 읽기 가운데 늦어도 되는 것은 레플리카로 보냈습니다. 손님이 열 배가 되면 쿼리와 캐시부터 보고, 샤딩은 맨 마지막에 하겠습니다.

수에서 시작해 테이블을 말하고, 한 곳을 골라 깊이 들어간 다음, 자랐을 때의 계획으로 끝났다. 가운데의 한 곳은 자기가 가장 잘 아는 자리로 고른다. 모든 것을 고르게 말하면 듣는 사람에게 남는 것이 없다.

고른 것마다 까닭이 하나씩 붙어 있다는 점도 본다. "멱등 키를 썼습니다"보다 "단추를 두 번 누르면 재고가 두 번 빠져서 썼습니다"가 낫다. 버린 길까지 말하면 더 좋다. 총액을 적지 않은 것, 적립금을 떼지 않은 것, 샤딩하지 않은 것은 몰라서 빠뜨린 것이 아니라 따져 보고 고른 것이다. 말하지 않으면 듣는 사람은 둘을 가리지 못한다. 재 보지 않은 것은 재 보지 않았다고 말하고, 어떻게 재겠다고 덧붙인다.

뼈대를 말하고 나면 물음이 따라온다. 어디를 다시 보면 되는지 적어 두었다.

| 따라오는 물음 | 한마디로 | 다시 볼 곳 |
|---|---|---|
| 왜 관계형인가 | 물음이 바뀌고, 묶어 고칠 일이 있다 | [3장](/study/database/03-database-kinds) |
| 상품에 있는 값을 왜 또 적나 | 지금 값과 팔린 값은 다르다 | [29장](/study/database/29-logical-design) |
| 총액은 왜 없나 | 셈해 낼 수 있고 빠르다 | [32장](/study/database/32-beyond-bcnf) |
| UUID를 기본 키로 쓰면 | 무작위로 흩어지는 것이 느리다 | [35장](/study/database/35-clustered-pk) |
| 인덱스 컬럼의 차례는 | 등호, 정렬, 범위 | [37장](/study/database/37-index-design) |
| 느린 쿼리는 어떻게 고치나 | 읽은 행의 수부터 본다 | [44장](/study/database/44-query-tuning) |
| 데드락이 나면 | 차례를 맞추고 처음부터 다시 | [50장](/study/database/50-deadlock) |
| 격리 수준은 무엇을 쓰나 | 기본값. 필요한 곳만 락 | [51장](/study/database/51-serializable) |
| 재고는 어떻게 지키나 | 조건을 붙인 `UPDATE` 한 문장 | [52장](/study/database/52-stock-concurrency) |
| 풀은 왜 열 개인가 | 코어 수와 쥐는 시간으로 셈한다 | [54장](/study/database/54-connection-pool) |
| 방금 넣은 것이 안 보이면 | 그 화면만 프라이머리에서 읽는다 | [55장](/study/database/55-replication) |
| 회원을 잘못 지웠다면 | 백업과 바이너리 로그로 되살린다 | [58장](/study/database/58-restore-pitr) |
| 보고서가 주문을 늦추면 | 레플리카로, 그다음은 창고로 | [66장](/study/database/66-data-warehouse) |
| 왜 샤딩하지 않나 | 백 배로 커져도 한 대에 담긴다 | [62장](/study/database/62-sharding) |
| 결제 답이 없으면 | 같은 멱등 키로 다시 부탁한다 | [64장](/study/database/64-distributed-transaction) |

::: tip 핵심 정리
- 설계는 문장과 수에서 시작한다. 가장 바쁜 1초에 몇 건인지, 한 해에 얼마나 쌓이는지가 서버와 테이블의 모양을 정한다.
- 따라 바뀌면 안 되는 값은 그때의 것을 적고, 셈해 낼 수 있는 값은 적지 않는다. 돈은 오갈 때마다 한 행을 남긴다.
- 인덱스는 화면마다 짝을 지어 만들고, 읽은 행의 수가 보여 줄 행의 수에 가까운지로 확인한다.
- 바깥일이 낀 주문은 트랜잭션 둘로 나눈다. 가운데에 `pending`을 두고, 상태에 조건을 붙인 `UPDATE`로 한 번만 끝낸다.
- 설명할 때는 수, 테이블, 깊이 들어갈 한 곳, 자랐을 때의 계획 순서로 말하고, 고른 것마다 까닭과 버린 길을 붙인다.
:::

## 문제로 확인하기

::: quiz 확인
앱 서버 네 대가 연결을 열 개씩 쥐고 있다. 새로 온 개발자가 주문과 카드 결제를 트랜잭션 하나로 묶었다. 카드 회사가 답하는 데 0.5초가 걸리고 데이터베이스가 일하는 시간은 무시해도 될 만큼 짧다. 가게는 1초에 많아야 몇 건의 주문을 받을 수 있는가?

답: 80 | 80건 | 팔십

연결은 모두 마흔 개다. 연결 하나가 주문 하나에 0.5초씩 묶이니 1초에 두 건을 치르고, 마흔 개면 여든 건이다.

앱 서버를 늘리면 수는 오르지만 데이터베이스가 받아 줄 연결에는 한도가 있다. 결제를 트랜잭션 밖으로 빼면 카드 회사가 1초를 끌든 2초를 끌든 연결은 그동안 다른 주문을 받는다.
:::

::: quiz 확인
답을 듣지 못한 주문을 치우는 프로그램을 누가 고쳤다. 5분이 지난 `pending`은 카드 회사에 다시 부탁해 보지 않고 곧바로 `canceled`로 바꾸고 재고와 적립금을 돌려준다. 무엇이 잘못되는가?

1. 카드로는 70,000원이 나갔는데 가게에는 취소된 주문만 남을 수 있다
2. 앱이 뒤늦게 승인을 받으면 주문이 다시 `paid`로 바뀌어 재고가 어긋난다
3. 같은 주문이 두 번 취소되어 재고가 두 번 돌아온다
4. `pending`을 찾는 쿼리가 100만 행을 모두 읽게 된다

답: 1

답이 오지 않았다는 것은 실패했다는 뜻이 아니다. 카드 회사가 결제를 마친 뒤 돌아오던 답만 사라졌을 수 있다. 확인하지 않고 취소하면 돈을 받고 모종을 보내지 않은 가게가 된다. 그날 밤 `payment`를 명세와 맞대어 보면 가게에는 없는 70,000원이 명세에 나온다.

2번과 3번은 상태의 조건이 막는다. 이미 `canceled`인 주문은 `status = 'pending'`에 걸리지 않아 0행이 된다. 4번의 쿼리는 달라진 것이 없다. 상태와 시각으로 시작하는 인덱스를 그대로 쓴다.
:::

::: quiz 확인
재배 상담에서 처음 묻는 작물의 배정은 첫 상담을 남길 때 함께 만든다. 토마토(작물 1)를 맡은 상담사는 셋이고, 3번은 농장 둘을, 4번은 하나를 맡았고, 9번은 이번 주에 와서 아직 맡은 곳이 없다. 들꽃마을이 토마토를 처음 물어 아래 문장이 돌았다. 몇 번 직원에게 배정되는가?

```sql
INSERT INTO assignment (member_id, crop_id, staff_id)
SELECT 1045, v.crop_id, v.staff_id
FROM advisor v
LEFT JOIN assignment a ON a.staff_id = v.staff_id
WHERE v.crop_id = 1
GROUP BY v.crop_id, v.staff_id
ORDER BY COUNT(a.member_id)
LIMIT 1;
```

답: 9 | 9번

`LEFT JOIN`이 맡은 농장이 없는 9번도 남기고, `COUNT(a.member_id)`는 짝이 없는 행을 0으로 센다. 그래서 9번이 맨 앞에 선다. `JOIN`으로 이었다면 9번이 빠져 4번에게 갔을 것이고, `COUNT(*)`로 세었다면 9번과 4번이 똑같이 1이 되어 누가 뽑힐지 알 수 없다.

상추처럼 상담사가 없는 작물이면 고른 행이 없어 아무것도 들어가지 않는다. 이어서 상담을 적는 문장이 외래 키에 막히므로, 화면에서 아예 고르지 못하게 해 둔다.
:::

## 다음 챕터

본문은 여기까지다. 엑셀 파일 하나로 시작한 가게가 회원 30만 명을 받는 설계가 되었다. 낱말의 뜻이 흐릿해지면 [용어 사전](/study/database/appendix-glossary)에서 찾아본다. 실제 서비스에서 겪는 느린 쿼리와 캐시와 마이그레이션은 [DB 성능 최적화](/study/db-optimization/) 스터디가 이어받는다.
