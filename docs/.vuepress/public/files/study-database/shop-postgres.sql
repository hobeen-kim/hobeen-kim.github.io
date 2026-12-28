-- 새싹농장 모종 가게 (PostgreSQL 18)
CREATE TABLE dept (
  id   INT PRIMARY KEY,
  name VARCHAR(20) NOT NULL
);

CREATE TABLE staff (
  id         INT PRIMARY KEY,
  name       VARCHAR(20) NOT NULL,
  dept_id    INT,
  manager_id INT,
  salary     INT NOT NULL,
  hired_on   DATE NOT NULL,
  FOREIGN KEY (dept_id) REFERENCES dept (id),
  FOREIGN KEY (manager_id) REFERENCES staff (id)
);

CREATE TABLE member (
  id        INT PRIMARY KEY,
  name      VARCHAR(30) NOT NULL,
  region    VARCHAR(20),
  email     VARCHAR(100) UNIQUE,
  joined_on DATE NOT NULL
);

CREATE TABLE product (
  id    INT PRIMARY KEY,
  name  VARCHAR(30) NOT NULL,
  kind  VARCHAR(10) NOT NULL,
  price INT NOT NULL CHECK (price > 0),
  stock INT NOT NULL CHECK (stock >= 0)
);

CREATE TABLE orders (
  id         INT PRIMARY KEY,
  member_id  INT NOT NULL,
  ordered_at TIMESTAMP NOT NULL,
  status     VARCHAR(10) NOT NULL,
  FOREIGN KEY (member_id) REFERENCES member (id)
);

CREATE TABLE order_item (
  order_id   INT NOT NULL,
  product_id INT NOT NULL,
  qty        INT NOT NULL CHECK (qty > 0),
  price      INT NOT NULL,
  PRIMARY KEY (order_id, product_id),
  FOREIGN KEY (order_id) REFERENCES orders (id),
  FOREIGN KEY (product_id) REFERENCES product (id)
);

INSERT INTO dept (id, name) VALUES
  (1, '운영'), (2, '재배'), (3, '배송'), (4, '기획');

INSERT INTO staff (id, name, dept_id, manager_id, salary, hired_on) VALUES
  (1, '유진', NULL, NULL, 520, '2021-03-02'),
  (2, '소라', 1,    1,    430, '2021-05-10'),
  (3, '준호', 2,    1,    380, '2022-02-14'),
  (4, '하은', 1,    2,    350, '2023-07-03'),
  (5, '도윤', 2,    3,    320, '2024-03-18'),
  (6, '서연', 3,    1,    360, '2022-09-01'),
  (7, '지우', 3,    6,    300, '2025-04-21'),
  (8, '민서', 2,    3,    320, '2025-10-13');

INSERT INTO member (id, name, region, email, joined_on) VALUES
  (1041, '언덕농원',     '강원', 'hill@customer.example',   '2025-11-03'),
  (1042, '민지네 농장',  '전북', 'minji@customer.example',  '2026-01-15'),
  (1043, '초록영농조합', '충남', 'order@green-coop.example', '2026-02-02'),
  (1044, '햇살농협',     '경남', 'buy@sunny-coop.example',  '2026-02-20'),
  (1045, '들꽃마을',     '전북', NULL,                      '2026-05-08'),
  (1046, '바람골농장',   NULL,   'wind@customer.example',   '2026-08-30');

INSERT INTO product (id, name, kind, price, stock) VALUES
  (1, '토마토 모종',   '모종', 1200,  480),
  (2, '고추 모종',     '모종', 1500,  300),
  (3, '상추 모종',     '모종',  800,  650),
  (4, '딸기 모종',     '모종', 2500,   40),
  (5, '퇴비 20kg',     '비료', 4500,  120),
  (6, '요소 비료 20kg', '비료', 12000,  35),
  (7, '모종삽',        '도구', 3000,   80),
  (8, '물뿌리개',      '도구', 8500,    0);

INSERT INTO orders (id, member_id, ordered_at, status) VALUES
  (20406, 1042, '2026-07-06 09:12:00', 'done'),
  (20407, 1043, '2026-07-21 14:30:00', 'done'),
  (20408, 1041, '2026-08-04 11:05:00', 'done'),
  (20409, 1044, '2026-08-19 16:48:00', 'canceled'),
  (20410, 1042, '2026-09-02 08:20:00', 'done'),
  (20411, 1043, '2026-09-15 10:41:00', 'done'),
  (20412, 1044, '2026-09-28 13:15:00', 'done'),
  (20413, 1041, '2026-10-07 09:55:00', 'done'),
  (20414, 1042, '2026-10-23 17:02:00', 'done'),
  (20415, 1043, '2026-11-11 10:10:00', 'done'),
  (20416, 1046, '2026-11-27 15:33:00', 'done'),
  (20417, 1044, '2026-12-08 11:27:00', 'shipping'),
  (20418, 1042, '2026-12-19 18:40:00', 'paid');

INSERT INTO order_item (order_id, product_id, qty, price) VALUES
  (20406, 3,  50,   800), (20406, 7,  2,  3000),
  (20407, 1, 200,  1100), (20407, 5, 10,  4500),
  (20408, 2,  60,  1500),
  (20409, 4,  80,  2500),
  (20410, 3, 120,   800), (20410, 5,  4,  4500),
  (20411, 1, 150,  1200), (20411, 2, 40,  1500), (20411, 6, 3, 12000),
  (20412, 4, 100,  2500),
  (20413, 5,  20,  4500),
  (20414, 4,  60,  2500), (20414, 7,  1,  3000),
  (20415, 1, 100,  1200), (20415, 6, 5, 12000),
  (20416, 2,  30,  1500),
  (20417, 4, 120,  2500), (20417, 5, 15,  4500),
  (20418, 1, 100,  1200);
