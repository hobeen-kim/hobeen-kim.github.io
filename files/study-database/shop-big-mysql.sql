-- 새싹농장 모종 가게의 큰 판 (MySQL 8.4): 회원 30만, 상품 1천, 주문 100만, 주문 상품 약 150만 행
-- 난수를 쓰지 않는다. CRC32로 고르게 흩어 놓아서 누가 돌려도 같은 자료가 나온다.
SET SESSION cte_max_recursion_depth = 1000000;

CREATE TABLE member (
  id        BIGINT AUTO_INCREMENT PRIMARY KEY,
  name      VARCHAR(30)  NOT NULL,
  region    VARCHAR(20),
  email     VARCHAR(100) NOT NULL,
  joined_on DATE         NOT NULL
);
INSERT INTO member (id, name, region, email, joined_on)
WITH RECURSIVE seq (n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 300000)
SELECT n, CONCAT('농장', LPAD(n, 6, '0')),
       CASE WHEN h < 30 THEN '전남' WHEN h < 48 THEN '경북' WHEN h < 62 THEN '전북'
            WHEN h < 74 THEN '충남' WHEN h < 84 THEN '경남' WHEN h < 92 THEN '경기'
            WHEN h < 97 THEN '강원' WHEN h < 99 THEN '제주' END,
       CONCAT('user', n, '@customer.example'),
       DATE_ADD('2021-01-01', INTERVAL FLOOR((n - 1) * 1460 / 300000) DAY)
FROM (SELECT n, CRC32(CONCAT('region', n)) % 100 AS h FROM seq) s;

CREATE TABLE product (
  id    INT PRIMARY KEY,
  name  VARCHAR(30) NOT NULL,
  kind  VARCHAR(10) NOT NULL,
  price INT NOT NULL,
  stock INT NOT NULL
);
INSERT INTO product (id, name, kind, price, stock)
WITH RECURSIVE seq (n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 1000)
SELECT n, CONCAT('상품', LPAD(n, 4, '0')),
       CASE WHEN n % 20 < 12 THEN '모종' WHEN n % 20 < 17 THEN '비료' ELSE '도구' END,
       500 + (CRC32(CONCAT('price', n)) % 195) * 100, CRC32(CONCAT('stock', n)) % 500
FROM seq;

CREATE TABLE orders (
  id         BIGINT AUTO_INCREMENT PRIMARY KEY,
  member_id  BIGINT      NOT NULL,
  ordered_at DATETIME    NOT NULL,
  status     VARCHAR(10) NOT NULL
);
INSERT INTO orders (id, member_id, ordered_at, status)
WITH RECURSIVE seq (n) AS (SELECT 1 UNION ALL SELECT n + 1 FROM seq WHERE n < 1000000)
SELECT n,
       1 + FLOOR(300000 * POW((CRC32(CONCAT('member', n)) % 1000000) / 1000000, 2)),
       DATE_ADD('2025-01-01', INTERVAL (n - 1) * 62 SECOND),
       CASE WHEN n > 995000 THEN 'paid' WHEN n > 980000 THEN 'shipping'
            WHEN CRC32(CONCAT('status', n)) % 100 < 3 THEN 'canceled' ELSE 'done' END
FROM seq;

CREATE TABLE order_item (
  order_id   BIGINT NOT NULL,
  product_id INT    NOT NULL,
  qty        INT    NOT NULL,
  price      INT    NOT NULL,
  PRIMARY KEY (order_id, product_id)
);
INSERT INTO order_item (order_id, product_id, qty, price)
WITH line (k) AS (SELECT 0 UNION ALL SELECT 1 UNION ALL SELECT 2),
     o AS (SELECT id, CASE WHEN CRC32(CONCAT('lines', id)) % 10 < 6 THEN 1
                           WHEN CRC32(CONCAT('lines', id)) % 10 < 9 THEN 2 ELSE 3 END AS cnt
           FROM orders)
SELECT o.id, p.id, 1 + CRC32(CONCAT('qty', o.id, '-', line.k)) % 50, p.price
FROM o JOIN line ON line.k < o.cnt
JOIN product p ON p.id = 1 + (CRC32(CONCAT('product', o.id)) + line.k * 337) % 1000;

ANALYZE TABLE member, product, orders, order_item;
