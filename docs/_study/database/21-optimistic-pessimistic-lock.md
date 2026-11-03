---
title: "애플리케이션의 동시성 제어: 낙관적 락과 비관적 락"
description: "재고 차감처럼 여러 요청이 같은 행을 고칠 때 생기는 갱신 손실을 원자적 UPDATE, 비관적 락, 낙관적 락, 분산 락으로 막는 방법과 고르는 기준을 MySQL과 PostgreSQL 실습으로 익힌다."
date: 2026-04-14
tags: [데이터베이스, 트랜잭션, 락, 낙관적락, 비관적락, 분산락]
prev: /study/database/20-lock-mvcc
next: /study/database/22-connection-partition-replication
---

# 애플리케이션의 동시성 제어: 낙관적 락과 비관적 락

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 갱신 손실(Lost Update)이란 무엇이고 왜 생기는가?
두 트랜잭션이 같은 값을 읽고 각자 계산해 덮어써서, 먼저 쓴 쪽의 변경이 사라지는 현상이다. 재고 10을 두 요청이 동시에 읽고 둘 다 9를 쓰면, 두 개가 팔렸는데 재고는 하나만 준다.

원인은 "읽기, 애플리케이션에서 계산, 쓰기"가 세 단계로 나뉘어 있고 그 사이에 다른 트랜잭션이 끼어들 수 있기 때문이다. 격리 수준만으로는 막히지 않는 경우가 많다.

| DBMS와 격리 수준 | 결과 |
|---|---|
| MySQL(InnoDB) REPEATABLE READ(기본) | 갱신 손실이 생긴다. 평범한 SELECT는 스냅샷을 읽고, UPDATE는 계산된 값을 그대로 덮어쓴다 |
| PostgreSQL READ COMMITTED(기본) | 갱신 손실이 생긴다 |
| PostgreSQL REPEATABLE READ 이상 | 나중 UPDATE가 `could not serialize access due to concurrent update` 오류로 실패한다. 재시도가 필요하다 |

해결 방법은 계산을 UPDATE 안으로 넣는 원자적 UPDATE, 읽을 때 잠그는 비관적 락, 쓸 때 확인하는 낙관적 락이다. 자세한 설명은 1절.
:::

::: details Q2. (기본) 낙관적 락과 비관적 락의 차이는? 언제 무엇을 쓰는가?
비관적 락은 충돌이 날 것이라 보고 읽을 때 미리 잠그는 방식(`SELECT ... FOR UPDATE`)이고, 낙관적 락은 충돌이 드물 것이라 보고 잠그지 않고 진행한 뒤 쓸 때 다른 트랜잭션이 먼저 바꿨는지 version으로 확인하는 방식이다.

| | 비관적 락 | 낙관적 락 |
|---|---|---|
| 충돌을 다루는 때 | 읽을 때 잠근다 | 쓸 때 확인한다 |
| 충돌하면 | 나중 요청이 기다린다 | 나중 요청이 실패하고 재시도한다 |
| 약점 | 대기, 데드락, 처리량 저하 | 충돌이 잦으면 재시도가 폭증한다 |

충돌이 잦고 재시도 비용이 크면(인기 상품 재고, 좌석 예약) 비관적 락, 충돌이 드물거나 사용자가 화면을 오래 열어 두는 작업(게시글, 프로필 수정)이면 낙관적 락이 맞다. 다만 값을 더하고 빼는 것뿐이라면 둘 다 쓰지 않고 원자적 UPDATE 한 문장으로 끝내는 것이 가장 간단하다. 자세한 설명은 7절.

면접 팁: "재고 차감에는 무엇을 쓰겠는가?"에 바로 비관적 락이라고 답하기보다, 원자적 UPDATE로 충분한지부터 따지고, 검증 로직이 복잡하면 비관적 락, 여러 서버와 외부 자원이 얽히면 분산 락으로 넓혀 가며 답하면 좋다.
:::

::: details Q3. (기본) 재고 차감 동시성 문제를 푸는 방법들을 비교하라.
조건이 단순하면 원자적 UPDATE, 판단 로직이 복잡하면 비관적 락, 충돌이 드물면 낙관적 락, 데이터베이스 하나로 끝나지 않으면 분산 락을 쓴다.

| 방법 | 핵심 코드 | 특징 |
|---|---|---|
| 원자적 UPDATE | `UPDATE products SET stock = stock - 1 WHERE id = ? AND stock > 0` | 쿼리 한 번. 영향받은 행이 0이면 품절이다 |
| 비관적 락 | `SELECT ... FOR UPDATE` 뒤 UPDATE | 잠근 채 복잡한 검증을 할 수 있다. 대기와 데드락에 주의한다 |
| 낙관적 락 | `UPDATE ... WHERE id = ? AND version = ?` 뒤 재시도 | 락 대기가 없다. 인기 상품처럼 충돌이 잦으면 재시도가 폭증한다 |
| 분산 락 | Redis `SET 키 토큰 NX PX 30000` | 여러 서버와 여러 자원을 묶을 수 있다. 만료와 장애를 조심해야 한다 |

어느 방법이든 마지막 방어선으로 `CHECK (stock >= 0)` 같은 제약 조건을 함께 두면, 코드에 실수가 있어도 재고가 음수가 되지 않는다(MySQL은 8.0.16부터 CHECK 제약을 실제로 검사한다). 자세한 설명은 2~6절.
:::

::: details Q4. (기본) JPA의 @Version은 어떻게 동작하는가?
엔티티에 `@Version` 필드를 두면, JPA 구현체(Hibernate)가 그 엔티티를 UPDATE할 때 `WHERE id = ? AND version = ?` 조건을 붙이고 version을 1 올린다. 영향받은 행이 0이면 다른 트랜잭션이 먼저 고친 것으로 보고 예외를 던진다.

```sql
update products set name=?, stock=?, version=? where id=? and version=?
-- 바인딩 예: stock=9, version=2, id=1, 조건의 version=1
```

예외는 JPA 표준으로 `OptimisticLockException`이고, 스프링에서는 `ObjectOptimisticLockingFailureException`(`OptimisticLockingFailureException`의 하위 클래스)으로 바뀌어 올라온다. 트랜잭션은 롤백되므로, 재시도는 새 트랜잭션에서 처음부터 다시 읽고 실행해야 한다. version 필드는 애플리케이션이 읽기만 하고 직접 바꾸지 않는다. 타입은 보통 `Long`이나 `Integer` 같은 정수를 쓴다. 자세한 설명은 4절.
:::

::: details Q5. (심화) SELECT ... FOR UPDATE를 쓸 때 주의할 점은?
트랜잭션 안에서 짧게, 인덱스를 탄 조건으로, 대기 시간을 정해 두고 쓴다.

- 트랜잭션 밖(오토커밋)에서 실행하면 문장이 끝나는 순간 락이 풀려 아무것도 지키지 못한다.
- MySQL(InnoDB)은 검색하며 훑은 인덱스 레코드를 모두 잠그므로, 조건 컬럼에 인덱스가 없으면 테이블의 모든 행과 갭이 잠긴다.
- 락을 쥔 채 외부 API를 부르면 그동안 같은 행을 원하는 요청이 모두 기다리고, 커넥션 풀까지 바닥날 수 있다.
- 여러 행을 잠글 때 순서가 다르면 데드락이 생긴다. `ORDER BY id FOR UPDATE`처럼 정렬해서 잠근다.
- 기다리는 시간의 기본값이 길다. MySQL 8.4의 `innodb_lock_wait_timeout`은 50초, PostgreSQL 18의 `lock_timeout`은 0(무제한)이다. 필요하면 줄이거나 `NOWAIT`을 쓴다.
- 평범한 SELECT는 막지 못한다. 다른 코드가 평범한 SELECT로 읽어 판단하면 그 코드는 여전히 옛 값을 볼 수 있다.

자세한 설명은 3절과 5절.
:::

::: details Q6. (심화) NOWAIT과 SKIP LOCKED는 무엇이고 어디에 쓰는가?
둘 다 잠금 읽기가 락을 기다리지 않게 하는 옵션이다. `NOWAIT`은 잠긴 행을 만나면 바로 오류를 내고, `SKIP LOCKED`는 잠긴 행을 결과에서 빼고 나머지만 잠가 돌려준다. MySQL 8.4와 PostgreSQL 18 모두 지원한다.

- `NOWAIT`: "다른 사람이 처리 중이니 잠시 뒤 다시 시도하라"고 바로 응답하고 싶을 때 쓴다. MySQL은 `ERROR 3572`, PostgreSQL은 `could not obtain lock on row`(SQLSTATE 55P03) 오류를 낸다.
- `SKIP LOCKED`: 여러 워커가 작업 큐 테이블에서 일감을 나눠 가질 때 쓴다. 모든 워커가 `... ORDER BY id LIMIT 10 FOR UPDATE SKIP LOCKED`를 실행해도 서로 다른 행을 받으므로 기다리지도, 같은 일을 두 번 하지도 않는다.

`SKIP LOCKED`는 잠긴 행을 빼고 보여 주므로 일관된 결과가 아니다. 그래서 일반 조회나 집계에는 쓰지 않고 큐처럼 "아무 일감이나 하나 가져오기"에만 쓴다. MySQL에서는 두 옵션 모두 statement 기반 복제에 안전하지 않다. 자세한 설명은 5절.
:::

::: details Q7. (심화) 분산 락은 언제 필요하고, 쓸 때 무엇을 조심해야 하는가?
여러 서버가 데이터베이스 하나의 행만으로는 지킬 수 없는 자원(외부 결제 API 호출, 여러 데이터베이스에 걸친 작업, 배치 작업의 중복 실행)을 한 번에 하나만 다루게 해야 할 때 쓴다. 지킬 대상이 DB 행 하나라면 DB 락으로 충분하다.

Redis에서는 `SET lock:product:1 <랜덤 토큰> NX PX 30000`처럼 키가 없을 때만(NX) 만료 시간(PX, 밀리초)과 함께 저장해 락을 얻는다. 조심할 점은 세 가지다.

1. 해제할 때 토큰을 확인한다. 그냥 DEL하면 내 락이 만료된 뒤 다른 서버가 얻은 락을 지울 수 있다. 토큰이 같을 때만 지우는 Lua 스크립트를 쓴다.
2. 만료를 조심한다. GC 멈춤이나 네트워크 지연으로 작업이 만료 시간보다 길어지면 락이 풀려 두 서버가 동시에 일한다. 락을 줄 때마다 커지는 번호(펜싱 토큰)를 주고, 저장소가 더 작은 번호의 쓰기를 거부하게 하면 막을 수 있다.
3. 락 서비스도 장애가 난다. Redis 하나가 죽거나 복제가 늦어 락이 사라질 수 있다. 정확성이 중요하면 유니크 키나 version 조건 같은 DB 쪽 방어선을 함께 둔다.

면접 팁: 락을 쓰는 목적이 "중복 작업을 줄이는 효율"인지 "절대 동시에 하면 안 되는 정확성"인지 나눠 말하면 좋다. 효율이 목적이면 Redis 하나로 충분하고, 정확성이 목적이면 펜싱 토큰이나 DB 제약이 꼭 필요하다. 자세한 설명은 6절.
:::

::: info 학습 목표
- 락 없이 재고를 차감할 때 갱신 손실이 어떻게 생기는지 예로 설명할 수 있다.
- 원자적 UPDATE, 비관적 락(`SELECT ... FOR UPDATE`), 낙관적 락(version 컬럼)으로 갱신 손실을 막는 SQL을 쓸 수 있다.
- JPA의 `@Version`과 `@Lock`이 보내는 SQL과 던지는 예외를 설명할 수 있다.
- 락 대기 시간 제한, `NOWAIT`, `SKIP LOCKED`를 상황에 맞게 고를 수 있다.
- 분산 락이 필요한 경우와, 만료와 펜싱 토큰 같은 주의점을 설명할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [20장 동시성 제어: 락, MVCC, 데드락](/study/database/20-lock-mvcc), [19장 격리 수준과 이상 현상](/study/database/19-isolation-level)
- 이 장에서 처음 나오는 말
  - 갱신 손실(Lost Update): 두 트랜잭션이 같은 값을 읽고 덮어써서 한쪽의 변경이 사라지는 현상
  - 원자적 UPDATE: 읽기, 계산, 쓰기를 UPDATE 한 문장 안에서 끝내는 방법
  - 비관적 락: 충돌이 날 것이라 보고 읽을 때 미리 잠그는 방법
  - 낙관적 락: 잠그지 않고 진행한 뒤, 쓸 때 version으로 충돌을 확인하는 방법
  - 분산 락: 여러 서버가 함께 보는 외부 저장소(예: Redis)에 두는 락
:::

한정판 운동화가 1켤레 남았는데 두 사람이 같은 순간 "구매" 버튼을 누른다. 두 요청이 모두 "재고 1"을 확인하고 결제까지 성공하면, 한 사람은 받을 수 없는 운동화를 산 셈이다. [20장](/study/database/20-lock-mvcc)이 DBMS 안에서 일하는 장치를 봤다면, 이 장은 이런 문제를 막으려고 애플리케이션 개발자가 코드에서 직접 고르는 방법을 본다.

## 1. 동시성 문제는 어떻게 터지는가: 갱신 손실

이 절에서는 락 없이 재고를 차감하는 평범한 코드가 동시 요청에서 어떻게 틀어지는지 실제로 재현한다.

예제 테이블은 상품과 재고다. `version` 컬럼은 4절의 낙관적 락에서 쓴다.

```sql
CREATE TABLE products (
  id      BIGINT PRIMARY KEY,
  name    VARCHAR(50) NOT NULL,
  stock   INT NOT NULL,
  version BIGINT NOT NULL DEFAULT 1
);
INSERT INTO products (id, name, stock, version) VALUES
  (1, '키보드', 10, 1), (2, '마우스', 1, 1), (3, '모니터', 0, 1);
```

| id | name | stock | version |
|---|---|---|---|
| 1 | 키보드 | 10 | 1 |
| 2 | 마우스 | 1 | 1 |
| 3 | 모니터 | 0 | 1 |

주문을 처리하는 코드는 보통 이렇게 생겼다. 재고를 읽고, 남아 있는지 확인하고, 1을 빼서 저장한다.

```java
@Transactional
public void order(Long productId) {
    Product product = productRepository.findById(productId).orElseThrow(); // SELECT로 재고를 읽는다
    if (product.getStock() <= 0) {
        throw new IllegalStateException("품절");
    }
    product.setStock(product.getStock() - 1);  // 애플리케이션에서 계산한다
}                                               // 커밋할 때 계산된 값으로 UPDATE한다
```

요청이 하나씩 오면 문제없다. 하지만 키보드(재고 10) 주문 두 건이 동시에 들어오면 두 요청의 SQL이 다음 순서로 섞일 수 있다.

![두 요청이 재고 10을 함께 읽고 둘 다 9를 써서 주문 2건 중 1건의 차감이 사라진다](/images/study-database/21-lost-update-light.png)
![두 요청이 재고 10을 함께 읽고 둘 다 9를 써서 주문 2건 중 1건의 차감이 사라진다](/images/study-database/21-lost-update-dark.png)

두 요청의 SQL을 실제로 실행되는 순서대로 펼쳐 MySQL 8.4에서 실행하면 같은 결과가 나온다.

```sql
SELECT stock FROM products WHERE id = 1;     -- 요청 A가 읽음: 10
SELECT stock FROM products WHERE id = 1;     -- 요청 B가 읽음: 10
UPDATE products SET stock = 9 WHERE id = 1;  -- 요청 A: 10 - 1
UPDATE products SET stock = 9 WHERE id = 1;  -- 요청 B: 10 - 1
SELECT id, name, stock FROM products WHERE id = 1;
```

| id | name | stock |
|---|---|---|
| 1 | 키보드 | 9 |

주문은 두 건 성공했는데 재고는 1만 줄었다. 요청 A의 차감이 요청 B의 덮어쓰기에 묻혀 사라졌다. 이것이 [20장](/study/database/20-lock-mvcc)에서 본 갱신 손실(Lost Update)이다. 원인은 "읽기, 애플리케이션에서 계산, 쓰기"가 나뉘어 있고, 읽은 값이 쓰는 순간에도 그대로라는 보장이 없다는 데 있다.

"격리 수준을 높이면 되지 않나?"라는 생각이 들 수 있다. 두 연결이 위 순서로 번갈아 실행될 때의 결과는 DBMS와 격리 수준마다 다르다. PostgreSQL은 18.6에서 두 연결로 직접 실행했고, MySQL은 공식 문서가 설명하는 일관된 읽기와 락 동작으로 정리했다.

| DBMS와 격리 수준 | 결과 |
|---|---|
| MySQL(InnoDB) REPEATABLE READ(기본) | 갱신 손실이 생긴다. 평범한 SELECT는 스냅샷을 읽고, B의 UPDATE는 A가 커밋할 때까지 기다렸다가 9를 그대로 덮어쓴다 |
| MySQL(InnoDB) SERIALIZABLE | 평범한 SELECT가 S 락을 걸므로, 두 요청이 S 락을 쥔 채 서로의 X 락을 기다리다 데드락이 나고 한쪽이 롤백된다 |
| PostgreSQL READ COMMITTED(기본) | 갱신 손실이 생긴다(PostgreSQL 18.6에서 확인한 최종 재고 9) |
| PostgreSQL REPEATABLE READ 이상 | 나중 UPDATE가 `ERROR: could not serialize access due to concurrent update`로 실패한다(PostgreSQL 18.6에서 확인). 애플리케이션이 트랜잭션을 다시 실행해야 한다 |

기본 격리 수준에서는 MySQL과 PostgreSQL 모두 이 코드를 지켜 주지 않는다. 격리 수준을 올리는 방법은 데드락이나 직렬화 오류를 받아 재시도하는 코드가 어차피 필요하고, 다른 모든 쿼리에도 영향을 준다. 그래서 보통은 이 코드 자체를 고친다. 방법은 세 가지다.

1. 계산을 데이터베이스에 맡긴다: 원자적 UPDATE(2절)
2. 읽을 때 미리 잠근다: 비관적 락(3절)
3. 쓸 때 바뀌었는지 확인한다: 낙관적 락(4절)

여러 서버와 데이터베이스 밖의 자원까지 지켜야 하면 분산 락(6절)을 쓴다. 정리하면, 갱신 손실은 "읽고 계산해서 쓰는" 코드가 동시에 실행될 때 생기고, 기본 격리 수준은 이것을 막아 주지 않는다.

## 2. 가장 간단한 해결: 원자적 UPDATE

이 절에서는 읽기와 계산과 쓰기를 UPDATE 한 문장으로 합쳐 갱신 손실을 없애는 방법을 본다.

문제는 계산이 애플리케이션에서 일어난다는 것이었다. 은행 창구로 비유하면, 통장을 들고 와서 "잔액이 10만 원이니 9만 원으로 고쳐 주세요"라고 하는 대신 "1만 원을 빼 주세요"라고 말하는 것이다. 창구 직원(데이터베이스)이 지금 잔액을 보고 직접 빼므로, 그사이 다른 입출금이 있었어도 틀리지 않는다.

```sql
-- 재고가 남아 있을 때만 1 줄인다
UPDATE products SET stock = stock - 1 WHERE id = 2 AND stock > 0;
```

- `stock = stock - 1`: 애플리케이션이 계산한 값이 아니라, 지금 저장된 값에서 1을 뺀다.
- `AND stock > 0`: 재고가 없으면 조건에 맞는 행이 없어 아무것도 바꾸지 않는다.

재고가 1인 마우스(id 2)에 이 UPDATE를 두 번 실행하고, 매번 영향받은 행 수를 `ROW_COUNT()`로 확인했다(MySQL 8.4).

| 실행 | 영향받은 행 | 실행 뒤 재고 |
|---|---|---|
| 첫 번째 주문 | 1 | 0 |
| 두 번째 주문 | 0 | 0 |

애플리케이션은 영향받은 행 수만 보면 된다. 1이면 주문 성공, 0이면 품절이다.

이 방법이 안전한 이유는 UPDATE가 [20장](/study/database/20-lock-mvcc)에서 본 잠금 읽기처럼 동작하기 때문이다. UPDATE는 고칠 행에 X 락을 걸고, 스냅샷이 아니라 지금 커밋된 최신 값을 읽어 계산한다. 두 요청이 동시에 오면 나중 요청은 X 락을 기다렸다가, 앞 요청이 커밋한 재고 0을 보고 조건 `stock > 0`에서 걸러진다. PostgreSQL의 READ COMMITTED도 기다린 뒤 바뀐 행으로 WHERE 조건을 다시 검사하므로 같은 결과가 나온다.

JPA에서는 벌크 UPDATE 쿼리로 쓴다.

```java
@Modifying(clearAutomatically = true)
@Query("update Product p set p.stock = p.stock - 1 where p.id = :id and p.stock > 0")
int decreaseStock(@Param("id") Long id);   // 0이 돌아오면 품절로 처리한다
```

벌크 UPDATE는 영속성 컨텍스트(JPA가 읽어 둔 엔티티 보관함)를 거치지 않고 바로 DB를 고친다. 같은 트랜잭션에서 미리 읽어 둔 엔티티는 옛 재고를 들고 있으므로, `clearAutomatically = true`로 실행 뒤 보관함을 비워 다음 조회가 DB에서 새로 읽게 한다. 댓글 수 같은 카운터를 `count = count + 1`로 올리는 것도 같은 원리다([DB 성능 최적화 6장 반정규화 실전](/study/db-optimization/06-denormalization)).

원자적 UPDATE로 부족한 경우도 있다.

- 판단이 복잡할 때: "1인당 구매 한도", "쿠폰과 포인트를 함께 확인"처럼 여러 테이블을 읽고 판단해야 하면 UPDATE 한 문장에 담기 어렵다.
- 읽은 값을 사용자에게 보여 주고 확인받은 뒤 바꿀 때: 화면에 보여 준 값이 저장 순간에도 그대로인지 확인해야 한다(4절의 낙관적 락).
- 데이터베이스 밖의 일(외부 결제 승인 등)과 묶일 때.

정리하면, 값을 더하고 빼는 정도라면 원자적 UPDATE가 가장 간단하고 빠르다. 판단 로직이 복잡해지면 3절과 4절의 락으로 넘어간다.

## 3. 비관적 락: 읽을 때 미리 잠근다

이 절에서는 읽는 순간 행을 잠가 다른 요청이 끼어들지 못하게 하는 비관적 락을 본다.

### 비관적 락(Pessimistic Lock)이란

공용 회의실 화이트보드를 고칠 때 문을 잠그고 들어가는 것과 같다. 내가 나올 때까지 아무도 들어와 고치지 못하므로, 안에서는 마음 놓고 읽고 판단하고 고칠 수 있다.

"충돌이 자주 발생할 것"이라고 가정하고 데이터를 읽는 시점에 미리 락을 건다.

- `SELECT FOR UPDATE`로 행에 배타적 락을 건다.
- 다른 트랜잭션은 락이 풀릴 때까지 대기한다.
- 장점: 충돌을 원천 차단하여 데이터 정합성이 높다.
- 단점: 대기 시간 발생, 데드락 위험, 처리량 저하.

```sql
-- 비관적 락 예제: 락을 걸고 재고를 차감한다
START TRANSACTION;
SELECT * FROM products WHERE id = 1 FOR UPDATE;
UPDATE products SET stock = stock - 1 WHERE id = 1;
COMMIT;
```

줄 단위로 읽으면 다음과 같다.

1. `START TRANSACTION`: 트랜잭션을 연다. 락은 이 트랜잭션이 끝날 때까지 유지된다.
2. `SELECT ... FOR UPDATE`: 1번 행을 읽으면서 X 락을 건다. 다른 트랜잭션이 이미 이 행을 잠갔다면 풀릴 때까지 여기서 기다린다. 기다린 뒤에는 스냅샷이 아니라 최신 값을 읽는다.
3. 애플리케이션은 읽은 재고로 판단한다. 이 사이에는 아무도 이 행을 고치지 못한다.
4. `UPDATE`: 재고를 줄인다.
5. `COMMIT`: 변경을 확정하고 락을 푼다. 기다리던 트랜잭션이 이제 락을 얻는다.

두 클라이언트가 동시에 같은 상품을 주문하면 다음처럼 줄을 선다.

![클라이언트 1이 FOR UPDATE로 X 락을 얻는 동안 클라이언트 2는 기다리고, 커밋으로 락이 풀린 뒤 이어서 처리한다](/images/study-database/21-pessimistic-flow-light.png)
![클라이언트 1이 FOR UPDATE로 X 락을 얻는 동안 클라이언트 2는 기다리고, 커밋으로 락이 풀린 뒤 이어서 처리한다](/images/study-database/21-pessimistic-flow-dark.png)

클라이언트 2의 `SELECT ... FOR UPDATE`는 클라이언트 1이 커밋할 때까지 기다리고, 락을 얻은 뒤에는 클라이언트 1이 남긴 재고 9를 읽는다. 그래서 8로 정확히 줄어든다. 단, 다른 코드가 평범한 SELECT로 읽는 것은 막지 못한다. 평범한 SELECT는 MVCC로 기다리지 않고 옛 값을 읽기 때문이다. 같은 행을 보고 판단하는 코드는 모두 `FOR UPDATE`로 읽어야 한다.

내가 확인하는 동안 남이 그 행을 고치거나 지우지만 못하게 하면 되는 경우에는 `FOR SHARE`로 S 락을 건다. 예를 들어 부모 행이 지워지지 않았는지 확인한 뒤 자식 행을 넣을 때 쓴다. S 락끼리는 함께 걸리므로 여러 트랜잭션이 같은 부모 행을 동시에 확인할 수 있다.

JPA에서는 `@Lock`으로 비관적 락을 건다.

```java
public interface ProductRepository extends JpaRepository<Product, Long> {

    @Lock(LockModeType.PESSIMISTIC_WRITE)            // SELECT ... FOR UPDATE
    @Query("select p from Product p where p.id = :id")
    Optional<Product> findByIdForUpdate(@Param("id") Long id);
}
```

`PESSIMISTIC_WRITE`는 보통 `FOR UPDATE`로, `PESSIMISTIC_READ`는 보통 `FOR SHARE`로 바뀐다. 실제 SQL은 DB와 Hibernate 방언에 따라 다르므로 SQL 로그로 확인한다.

### 주의할 점

<strong>1. 트랜잭션 안에서만 의미가 있다.</strong> 오토커밋 상태에서는 문장 하나가 곧 트랜잭션이라, `FOR UPDATE`가 끝나는 순간 커밋되면서 락도 풀린다. MySQL 8.4에서 오토커밋 상태로 `SELECT * FROM products WHERE id = 1 FOR UPDATE`를 실행한 직후 `performance_schema.data_locks`를 보면 락이 0개였고, `START TRANSACTION` 안에서 실행하면 2개(테이블 의도 락과 행 락)가 남아 있었다. 스프링에서 `@Transactional`이 붙지 않은 메서드로 호출하면 이렇게 된다.

<strong>2. 인덱스가 없으면 넓게 잠긴다.</strong> MySQL(InnoDB)은 검색하면서 훑은 인덱스 레코드를 모두 잠근다. 인덱스가 없는 `name`으로 잠그면 결과는 한 행이어도 테이블 전체가 잠긴다. MySQL 8.4.13 REPEATABLE READ에서 확인한 결과다.

```sql
START TRANSACTION;
SELECT * FROM products WHERE name = '키보드' FOR UPDATE;   -- name에 인덱스가 없다
SELECT INDEX_NAME, LOCK_TYPE, LOCK_MODE, LOCK_STATUS, LOCK_DATA
FROM performance_schema.data_locks WHERE OBJECT_NAME = 'products';
ROLLBACK;
```

| INDEX_NAME | LOCK_TYPE | LOCK_MODE | LOCK_STATUS | LOCK_DATA |
|---|---|---|---|---|
| NULL | TABLE | IX | GRANTED | NULL |
| PRIMARY | RECORD | X | GRANTED | supremum pseudo-record |
| PRIMARY | RECORD | X | GRANTED | 1 |
| PRIMARY | RECORD | X | GRANTED | 2 |
| PRIMARY | RECORD | X | GRANTED | 3 |

세 행 모두에 넥스트 키 락(`X`)이 걸리고, 마지막 행 뒤(supremum)까지 잠겨 새 상품도 넣을 수 없다. 같은 데이터에 `CREATE INDEX idx_name ON products (name)`으로 인덱스를 만든 테이블에서 `WHERE name = '마우스' FOR UPDATE`로 마우스(id 2)를 잠그면 이렇게 줄어든다.

| INDEX_NAME | LOCK_TYPE | LOCK_MODE | LOCK_STATUS | LOCK_DATA |
|---|---|---|---|---|
| NULL | TABLE | IX | GRANTED | NULL |
| idx_name | RECORD | X,GAP | GRANTED | '모니터', 3 |
| idx_name | RECORD | X | GRANTED | '마우스', 2 |
| PRIMARY | RECORD | X,REC_NOT_GAP | GRANTED | 2 |

`idx_name`에서 '마우스' 항목과 그 앞뒤 틈, 기본 키 2번 행만 잠근다. 다른 상품의 주문은 기다리지 않는다. `LOCK_MODE`를 읽는 법은 [20장](/study/database/20-lock-mvcc)의 레코드 락, 갭 락, 넥스트 키 락 설명에 있다.

<strong>3. 락을 쥔 시간만큼 남이 기다린다.</strong> 락은 커밋할 때 풀리므로, 트랜잭션 안에서 외부 결제 API를 부르거나 파일을 올리면 그동안 같은 상품의 주문이 모두 멈춘다. 기다리는 요청들이 DB 커넥션을 하나씩 쥐고 있으므로 커넥션 풀이 바닥나 다른 기능까지 느려질 수 있다([DB 성능 최적화 8장 커넥션 관리](/study/db-optimization/08-connection-pool)). 외부 호출은 트랜잭션 밖으로 뺀다.

<strong>4. 여러 행을 잠그면 데드락을 조심한다.</strong> 장바구니의 상품 여러 개를 잠글 때 요청마다 순서가 다르면 데드락이 생긴다. `WHERE id IN (...) ORDER BY id FOR UPDATE`처럼 정렬해서 잠근다. InnoDB에서 없는 행을 `FOR UPDATE`로 확인한 뒤 INSERT하는 코드는 갭 락 때문에 데드락이 나기 쉽다. 두 경우 모두 [20장](/study/database/20-lock-mvcc)의 데드락 설명에 예가 있다.

<strong>5. 기다리는 시간의 기본값이 길다.</strong> 5절에서 줄이는 방법을 본다.

정리하면, 비관적 락은 확실하지만 기다림을 만든다. 트랜잭션 안에서, 인덱스를 탄 조건으로, 짧게 잡는다.

## 4. 낙관적 락: 쓸 때 확인한다

이 절에서는 락을 잡지 않고 진행한 뒤, 쓰는 순간 다른 요청이 먼저 바꿨는지 확인하는 낙관적 락을 본다.

### 낙관적 락(Optimistic Lock)이란

위키 문서를 편집해 저장할 때 "편집하는 사이 다른 사람이 문서를 먼저 고쳤습니다"라는 편집 충돌 안내를 본 적이 있을 것이다. 편집하는 동안 문서를 잠그지는 않지만, 저장할 때 "내가 편집을 시작한 판"이 아직 최신 판인지 확인한다. 낙관적 락이 이 방식이다.

"충돌이 드물 것"이라고 가정하고 락 없이 진행한 뒤, 커밋 시점에 충돌 여부를 검증한다.

- `version` 컬럼(또는 `updated_at`)을 사용한다.
- `UPDATE` 시 `version`을 조건에 포함한다. 변경되었으면 실패 → 재시도.
- JPA에서는 `@Version` 어노테이션으로 자동 처리한다.
- 장점: 락 없이 동작하여 처리량이 높다.
- 단점: 충돌 시 재시도 로직이 필요하고, 충돌이 빈번하면 오히려 비효율적이다.

```sql
-- 낙관적 락 예제: version이 일치할 때만 업데이트한다
UPDATE products
SET stock = stock - 1, version = version + 1
WHERE id = 1 AND version = 1;
-- 영향받은 행이 0이면 충돌 → 애플리케이션에서 재시도
```

- `WHERE ... AND version = 1`: 내가 읽었을 때의 version이 아직 그대로일 때만 고친다.
- `version = version + 1`: 고칠 때마다 version을 올려, 나보다 늦게 쓰려는 요청의 조건이 맞지 않게 만든다.

두 요청이 모두 version 1을 읽은 뒤 차례로 UPDATE하는 상황을 MySQL 8.4에서 실행했다.

| 순서 | 실행 | 영향받은 행 | 실행 뒤 stock, version |
|---|---|---|---|
| 1 | 요청 A, B가 모두 `SELECT`로 stock 10, version 1을 읽는다 | | 10, 1 |
| 2 | 요청 A: `... WHERE id = 1 AND version = 1` | 1 | 9, 2 |
| 3 | 요청 B: `... WHERE id = 1 AND version = 1` | 0 | 9, 2 |
| 4 | 요청 B 재시도: 다시 읽어 version 2를 얻고 `... AND version = 2` | 1 | 8, 3 |

3번에서 요청 B는 영향받은 행이 0인 것을 보고 "누군가 먼저 고쳤다"는 것을 안다. 최신 값을 다시 읽어 재시도하면 4번처럼 성공한다. 재고는 8로 정확히 두 번 줄었다. 흐름을 그림으로 보면 다음과 같다.

![두 클라이언트가 version 1을 읽은 뒤 먼저 쓴 쪽만 성공하고, 나중 쪽은 0행 변경으로 충돌을 알아채 version 2로 재시도한다](/images/study-database/21-optimistic-flow-light.png)
![두 클라이언트가 version 1을 읽은 뒤 먼저 쓴 쪽만 성공하고, 나중 쪽은 0행 변경으로 충돌을 알아채 version 2로 재시도한다](/images/study-database/21-optimistic-flow-dark.png)

version 대신 `updated_at` 같은 수정 시각 컬럼을 쓸 수도 있다. 다만 시각의 정밀도보다 짧은 간격으로 두 번 고치면 두 값이 같아져 충돌을 놓친다. MySQL의 DATETIME은 소수 초 자릿수를 정하지 않으면 초 단위까지만 저장한다. 그래서 고칠 때마다 1씩 오르는 정수 version이 더 안전하다.

### JPA의 @Version

JPA에서는 엔티티에 `@Version` 필드를 두기만 하면 위 SQL을 Hibernate가 대신 만든다.

```java
@Entity
@Table(name = "products")
public class Product {
    @Id
    private Long id;
    private String name;
    private int stock;

    @Version
    private Long version;   // JPA가 관리한다. 애플리케이션은 읽기만 하고 직접 바꾸지 않는다

    public void decrease() {
        if (stock <= 0) throw new IllegalStateException("품절");
        stock--;
    }
}
```

```java
@Transactional
public void order(Long productId) {
    Product product = productRepository.findById(productId).orElseThrow();
    product.decrease();   // 커밋할 때 Hibernate가 version 조건을 붙인 UPDATE를 보낸다
}
```

커밋할 때 Hibernate가 보내는 UPDATE는 대략 다음과 같다.

```sql
update products set name=?, stock=?, version=? where id=? and version=?
-- 읽을 때 version이 1이었다면: stock=9, version=2, id=1, 조건의 version=1
```

영향받은 행이 0이면 Hibernate는 다른 트랜잭션이 먼저 고친 것으로 보고 JPA 표준 예외인 `OptimisticLockException`을 던지고, 트랜잭션은 롤백된다. 스프링은 이 예외를 `ObjectOptimisticLockingFailureException`(`OptimisticLockingFailureException`의 하위 클래스)으로 바꿔 올린다.

재시도는 롤백된 트랜잭션 안에서 할 수 없으므로, 트랜잭션 바깥에서 새 트랜잭션으로 처음부터 다시 실행한다.

```java
@Service
public class OrderFacade {
    private final OrderService orderService;   // order()에 @Transactional이 붙은 다른 빈

    public OrderFacade(OrderService orderService) {
        this.orderService = orderService;
    }

    public void orderWithRetry(Long productId) {
        int maxAttempts = 3;
        for (int attempt = 1; ; attempt++) {
            try {
                orderService.order(productId);   // 호출할 때마다 새 트랜잭션에서 다시 읽는다
                return;
            } catch (ObjectOptimisticLockingFailureException e) {
                if (attempt == maxAttempts) {
                    throw e;                     // 여러 번 실패하면 포기하고 사용자에게 알린다
                }
            }
        }
    }
}
```

재시도 메서드를 `order()`와 같은 클래스에 두고 `this.order()`로 부르면 스프링의 트랜잭션 프록시를 거치지 않아 새 트랜잭션이 시작되지 않는다. 그래서 다른 빈으로 나눴다. Spring Retry의 `@Retryable`로도 같은 일을 할 수 있다.

JPA의 락 모드를 정리하면 다음과 같다.

| LockModeType | 하는 일 |
|---|---|
| (지정 안 함) | `@Version`이 있으면 고칠 때 version을 확인하고 올린다 |
| `OPTIMISTIC` | 읽기만 한 엔티티도 커밋할 때 version이 그대로인지 확인한다 |
| `OPTIMISTIC_FORCE_INCREMENT` | 고치지 않아도 커밋할 때 version을 올린다. 연관된 엔티티가 바뀐 것을 부모 version으로 알리고 싶을 때 쓴다 |
| `PESSIMISTIC_READ` | 공유 락(보통 `FOR SHARE`)을 건다 |
| `PESSIMISTIC_WRITE` | 배타 락(보통 `FOR UPDATE`)을 건다 |

### 낙관적 락이 맞는 곳과 맞지 않는 곳

낙관적 락은 충돌이 드물 때 빛난다. 대부분의 요청이 한 번에 성공하고, 락 대기가 없어 처리량이 높다. 또 HTTP 요청 여러 번에 걸친 긴 작업에도 쓸 수 있다. 관리자가 상품 수정 화면을 열어 둔 채 5분 뒤 저장하는 경우를 생각해 보자. DB 락은 트랜잭션이 끝나면 풀리므로 5분짜리 화면을 지킬 수 없다. 하지만 화면을 열 때 읽은 version을 폼에 담아 두었다가 저장할 때 `WHERE version = ?`로 확인하면, 그사이 다른 관리자가 고친 것을 알아챌 수 있다.

반대로 인기 상품의 재고처럼 같은 행에 요청이 몰리면 낙관적 락은 맞지 않는다. 100명이 동시에 사면 1명만 성공하고 99명이 재시도하며, 재시도끼리 또 충돌한다. 이런 곳에는 원자적 UPDATE나 비관적 락이 낫다.

정리하면, 낙관적 락은 version으로 "읽은 뒤 바뀌었는지"를 쓸 때 확인한다. 충돌이 드물고, 재시도를 감당할 수 있을 때 쓴다.

## 5. 락을 얼마나 기다릴까: 대기 시간 제한, NOWAIT, SKIP LOCKED

이 절에서는 비관적 락을 쓸 때 "락이 안 풀리면 얼마나 기다릴지"를 정하는 세 가지 도구를 본다.

### 기본값은 생각보다 길다

| DBMS | 설정 | 기본값 | 넘으면 |
|---|---|---|---|
| MySQL 8.4(InnoDB) | `innodb_lock_wait_timeout` | 50초 | `ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction` |
| PostgreSQL 18 | `lock_timeout` | 0(무제한으로 기다린다) | `ERROR: canceling statement due to lock timeout` (SQLSTATE 55P03) |

웹 요청 하나가 락 때문에 50초를 기다리면 사용자는 이미 떠났고, 그동안 그 요청은 DB 커넥션과 스레드를 쥐고 있다. 그래서 요청 성격에 맞게 짧게 줄인다.

```sql
-- MySQL: 이 세션의 락 대기를 3초로 줄인다
SET SESSION innodb_lock_wait_timeout = 3;

-- PostgreSQL: 이 세션의 락 대기를 3초로 줄인다
SET lock_timeout = '3s';
```

MySQL에서 세션 값만 바꾸면 전역 값은 그대로다(실행해 보면 세션 3, 전역 50). PostgreSQL 공식 문서는 `lock_timeout`을 `postgresql.conf`에 넣어 모든 세션에 거는 것을 권하지 않는다. 필요한 세션이나 트랜잭션에만 건다.

::: warning MySQL의 락 대기 시간 초과는 문장만 롤백한다
MySQL에서 1205 오류가 나면 기본 설정(`innodb_rollback_on_timeout=OFF`)에서는 기다리던 그 문장만 롤백되고, 트랜잭션은 열린 채로 남는다. 앞에서 잡은 락도 그대로 쥐고 있다. 애플리케이션이 오류를 받고 아무것도 하지 않으면 락을 쥔 채 다음 일을 하게 되므로, 오류를 받으면 명시적으로 ROLLBACK하고 처음부터 다시 시도한다. 반면 데드락 오류(1213)는 트랜잭션 전체가 롤백된 상태다. PostgreSQL은 트랜잭션 안에서 오류가 나면(세이브포인트를 쓰지 않았다면) 그 트랜잭션 전체가 실패 상태가 되어 ROLLBACK할 수밖에 없다.
:::

### NOWAIT: 기다리지 말고 바로 알려 달라

`NOWAIT`을 붙인 잠금 읽기는 락을 기다리지 않는다. 잠긴 행을 만나면 바로 오류를 낸다. 좌석 예약에서 "다른 사람이 결제 중인 좌석입니다"를 즉시 보여 주고 싶을 때 쓴다.

```sql
SELECT * FROM products WHERE id = 1 FOR UPDATE NOWAIT;
```

| DBMS | 다른 트랜잭션이 이미 잠근 행이면 |
|---|---|
| MySQL 8.4 | `ERROR 3572 (HY000): Statement aborted because lock(s) could not be acquired immediately and NOWAIT is set.` |
| PostgreSQL 18 | `ERROR: could not obtain lock on row in relation "products"` (SQLSTATE 55P03) |

PostgreSQL 쪽은 PostgreSQL 18.6에서 다른 연결이 1번 행을 잠근 상태로 위 SQL을 실행해 얻은 메시지다. MySQL 쪽은 8.4 오류 메시지 목록의 문구다.

### SKIP LOCKED: 잠긴 행은 건너뛰고 나머지를 달라

`SKIP LOCKED`를 붙인 잠금 읽기는 잠긴 행을 결과에서 빼고, 잠글 수 있는 행만 잠가 돌려준다. 대표적인 쓰임은 작업 큐 테이블이다. 처리할 일감을 테이블에 쌓아 두고 워커 여러 개가 나눠 처리할 때, 모든 워커가 같은 쿼리를 실행해도 서로 다른 일감을 받는다.

```sql
CREATE TABLE jobs (
  id      BIGINT PRIMARY KEY,
  status  VARCHAR(10) NOT NULL,     -- READY, DONE
  payload VARCHAR(100)
);
-- id 1~6, 모두 READY 상태로 넣어 두었다

-- 워커마다 같은 쿼리로 처리할 일감 두 개를 가져온다
START TRANSACTION;
SELECT id, payload FROM jobs
WHERE status = 'READY'
ORDER BY id
LIMIT 2
FOR UPDATE SKIP LOCKED;
-- 가져온 일감을 처리한 뒤 상태를 바꾸고 커밋한다
UPDATE jobs SET status = 'DONE' WHERE id IN (1, 2);  -- 예: 워커 1이 받은 id
COMMIT;
```

![워커 1, 2, 3이 같은 SKIP LOCKED 쿼리를 차례로 실행해 각자 다른 두 행을 잠그고 가져간다](/images/study-database/21-skip-locked-light.png)
![워커 1, 2, 3이 같은 SKIP LOCKED 쿼리를 차례로 실행해 각자 다른 두 행을 잠그고 가져간다](/images/study-database/21-skip-locked-dark.png)

PostgreSQL 18.6에서 한 연결(워커 1)이 이 쿼리로 1, 2번을 잠근 채로 두고 다른 연결(워커 2)에서 같은 쿼리를 실행하자, 워커 2는 기다리지 않고 3, 4번을 받았다. `SKIP LOCKED`가 없었다면 워커 2는 워커 1이 커밋할 때까지 1번 행에서 기다렸다가 이미 처리된 일감을 다시 보게 된다.

`SKIP LOCKED`는 잠긴 행을 빼고 보여 주므로 결과가 일관되지 않다. MySQL과 PostgreSQL 공식 문서 모두 일반적인 작업에는 맞지 않고 큐처럼 생긴 테이블에서 경합을 줄일 때 쓰라고 말한다. MySQL에서는 `NOWAIT`과 `SKIP LOCKED`를 쓴 문장이 statement 기반 복제에 안전하지 않다는 점도 기억해 둔다. 두 옵션은 행 락에만 적용되고, 테이블 락은 평소처럼 기다린다.

JPA에도 `jakarta.persistence.lock.timeout` 힌트가 있지만, 공식 튜토리얼도 "약속이 아니라 힌트"라고 하고 DB와 방언에 따라 무시될 수 있다. MySQL이라면 세션의 `innodb_lock_wait_timeout`을 직접 설정하는 편이 확실하다.

정리하면, 락 대기의 기본값은 길다. 일반 요청은 대기 시간을 줄이고, 즉시 실패가 필요하면 `NOWAIT`, 일감 나누기에는 `SKIP LOCKED`를 쓴다.

## 6. 분산 락: 여러 서버가 데이터베이스 밖의 자원을 지킬 때

이 절에서는 DB 락으로는 지킬 수 없는 경우에 쓰는 분산 락과, 쓸 때 빠지기 쉬운 함정을 본다.

### 언제 필요한가

지금까지 본 락은 모두 데이터베이스 하나 안에서만 통한다. 다음과 같은 경우에는 DB 행 락만으로 부족하다.

- 지킬 대상이 DB 밖에 있을 때: 같은 주문에 외부 결제 승인 API를 두 번 호출하면 안 된다.
- 데이터가 여러 데이터베이스나 샤드에 나뉘어 있을 때: 한 DB의 락은 다른 DB를 막지 못한다.
- 같은 작업을 여러 서버가 중복 실행하면 안 될 때: 서버 3대에 배포된 정산 배치가 매일 0시에 동시에 돌면 안 된다. 인기 캐시가 만료되는 순간 모든 서버가 DB에서 다시 읽는 것을 막을 때도 쓴다([DB 성능 최적화 7장 캐시 전략과 Redis](/study/db-optimization/07-cache-redis)).

분산 락(distributed lock)은 여러 서버가 함께 보는 저장소(Redis, ZooKeeper, etcd, 데이터베이스)에 "지금 이 자원은 내가 쓰는 중"이라는 표시를 두는 방식이다.

### 데이터베이스 하나를 함께 쓴다면: 사용자 락

모든 서버가 같은 데이터베이스를 쓴다면 Redis를 새로 들이지 않아도 된다. MySQL과 PostgreSQL은 행이 아니라 이름(또는 숫자)에 거는 사용자 락을 제공한다.

```sql
-- MySQL: 이름에 거는 락. 최대 5초 기다리고, 얻으면 1, 시간이 지나면 0
SELECT GET_LOCK('settlement:2026-11-03', 5);
-- ... 작업 ...
SELECT RELEASE_LOCK('settlement:2026-11-03');

-- PostgreSQL: 숫자 키에 거는 락. 트랜잭션이 끝나면 자동으로 풀린다
BEGIN;
SELECT pg_try_advisory_xact_lock(42);   -- 얻으면 true, 이미 누가 쥐고 있으면 false
-- ... 작업 ...
COMMIT;
```

두 락은 풀리는 때가 다르다. MySQL 8.4에서 `GET_LOCK`으로 락을 얻은 뒤 트랜잭션을 열고 ROLLBACK해도 락은 그대로 남아 있었다. `RELEASE_LOCK`을 부르거나 세션이 끝나야 풀린다. PostgreSQL 18.6에서 `pg_try_advisory_xact_lock`으로 얻은 락은 COMMIT 직후 `pg_locks`에서 사라졌다. 트랜잭션 단위 락이기 때문이다(세션 단위인 `pg_advisory_lock`은 MySQL처럼 직접 풀어야 한다). 커넥션 풀을 쓰는 애플리케이션에서 세션 단위 락을 풀지 않고 커넥션을 반납하면, 그 커넥션을 다음에 빌린 요청이 락을 쥔 채 시작하는 문제가 생긴다.

### Redis로 만드는 분산 락

Redis에서는 `SET` 명령 하나로 락을 얻는다.

```
SET lock:product:1 3f9a1c7e NX PX 30000
```

- `lock:product:1`: 락 이름. 지킬 자원마다 다른 키를 쓴다.
- `3f9a1c7e`: 락 주인을 구별할 랜덤 토큰. 서버마다, 획득할 때마다 다른 값을 쓴다.
- `NX`: 키가 없을 때만 저장한다. 이미 누가 락을 쥐고 있으면 저장하지 않고 nil을 돌려준다.
- `PX 30000`: 30,000밀리초(30초) 뒤 키를 자동으로 지운다. 락을 쥔 서버가 죽어도 락이 영원히 남지 않게 한다.

예전에는 `SETNX`(SET if Not eXists) 명령을 썼지만, `SETNX`는 만료 시간을 함께 정할 수 없어 저장과 만료 설정 사이에 서버가 죽으면 락이 영원히 남는다. 지금은 `SET`의 `NX`, `PX` 옵션으로 한 번에 처리한다. Redis 문서도 `SETNX`를 쓰는 옛 락 패턴 대신 이 방식을 안내한다.

락을 풀 때는 토큰을 확인한다. Redis 공식 문서에 나오는 해제 스크립트다.

```lua
if redis.call("get",KEYS[1]) == ARGV[1]
then
    return redis.call("del",KEYS[1])
else
    return 0
end
```

키의 값이 내 토큰과 같을 때만 지운다. 그냥 `DEL`로 지우면, 내 작업이 길어져 락이 만료되고 다른 서버가 새로 락을 얻은 뒤에, 내가 그 서버의 락을 지워 버릴 수 있다. 스크립트는 Redis 안에서 한 번에 실행되므로 확인과 삭제 사이에 끼어들 틈이 없다. Redis 8.4부터는 `DELEX lock:product:1 IFEQ 3f9a1c7e` 한 명령으로도 같은 일을 한다.

Java에서는 Redisson 같은 라이브러리를 많이 쓴다. Redisson의 `RLock`은 `tryLock(대기 시간, 임대 시간, 단위)`로 정해진 시간만 기다려 락을 얻고, 임대 시간이 지나면 자동으로 푼다. 락을 쥔 프로세스가 살아 있는 동안 만료를 계속 늘려 주는 watchdog(기본 30초)도 있고, 락을 잡은 스레드가 아닌 스레드가 풀려고 하면 `IllegalMonitorStateException`을 던진다.

### 주의 1: 만료와 펜싱 토큰

만료 시간은 서버가 죽었을 때를 대비한 장치지만, 서버가 죽지 않고 "잠깐 멈춘" 경우에는 오히려 문제를 만든다.

![클라이언트 1이 토큰 33으로 락을 얻은 뒤 오래 멈춘 사이 락이 만료되고, 클라이언트 2가 토큰 34로 락을 얻어 먼저 쓰며, 뒤늦게 깨어난 클라이언트 1의 토큰 33 쓰기는 저장소가 거부한다](/images/study-database/21-fencing-token-light.png)
![클라이언트 1이 토큰 33으로 락을 얻은 뒤 오래 멈춘 사이 락이 만료되고, 클라이언트 2가 토큰 34로 락을 얻어 먼저 쓰며, 뒤늦게 깨어난 클라이언트 1의 토큰 33 쓰기는 저장소가 거부한다](/images/study-database/21-fencing-token-dark.png)

1. 클라이언트 1이 락을 얻는다.
2. 클라이언트 1이 GC(가비지 컬렉션) 등으로 멈춘다. 자기 락이 만료된 줄 모른다.
3. 만료 시간이 지나 락이 풀리고, 클라이언트 2가 락을 얻어 저장소에 쓴다.
4. 깨어난 클라이언트 1은 아직 락을 쥐었다고 믿고 저장소에 쓴다. 두 클라이언트가 같은 자원을 동시에 고친 셈이다.

락 쪽에서만 막으려 하면 이 문제를 풀 수 없다. 클라이언트 1은 멈춰 있었으니 자기가 늦었다는 것을 알 길이 없다. 그래서 마지막 판정을 저장소에 맡긴다. 락을 줄 때마다 1씩 커지는 번호, 펜싱 토큰(fencing token)을 함께 주고, 저장소는 지금까지 본 가장 큰 토큰보다 작은 토큰의 쓰기를 거부한다. 그림에서 클라이언트 1은 토큰 33, 클라이언트 2는 토큰 34를 받았다. 저장소가 34를 먼저 받았으므로 뒤늦게 온 33은 거부된다. 이 예와 번호는 Martin Kleppmann의 글 "How to do distributed locking"(2016)에서 가져왔다.

저장소가 데이터베이스라면 펜싱 토큰 확인은 4절의 낙관적 락과 같은 모양의 조건으로 쓸 수 있다. 상품 테이블에 마지막으로 반영한 토큰을 담는 `fence_token` 컬럼을 두고 MySQL 8.4에서 실행했다.

```sql
-- 토큰 34를 받은 클라이언트 2가 먼저 쓴다
UPDATE products SET stock = stock - 1, fence_token = 34 WHERE id = 1 AND fence_token < 34;
-- 뒤늦게 깨어난 클라이언트 1이 토큰 33으로 쓴다
UPDATE products SET stock = stock - 1, fence_token = 33 WHERE id = 1 AND fence_token < 33;
```

| 쓰기 | 영향받은 행 | 실행 뒤 stock, fence_token |
|---|---|---|
| 토큰 34 | 1 | 9, 34 |
| 토큰 33 | 0 | 9, 34 |

토큰 33의 쓰기는 조건에 걸려 아무것도 바꾸지 못했다. Redis만으로 펜싱 토큰을 만들려면 락을 얻을 때 `INCR`로 별도 카운터를 올려 그 값을 토큰으로 쓰는 식으로 직접 구현해야 한다. Redisson의 watchdog처럼 만료를 늘려 주는 장치도 프로세스 전체가 멈추면 함께 멈추므로 이 문제를 완전히 없애지는 못한다.

### 주의 2: 락 서비스의 장애

Redis 한 대에 락을 두면 그 Redis가 죽을 때 락도 사라진다. 복제를 두어도 Redis의 복제는 비동기라, 프라이머리에 저장된 락이 레플리카로 넘어가기 전에 장애 조치가 일어나면 새 프라이머리에는 락이 없다. Redis 문서는 여러 대의 독립된 Redis 과반에서 락을 얻는 Redlock 알고리즘을 소개하지만, 펜싱 토큰을 주지 않고 시간 가정에 기댄다는 비판(위 Kleppmann의 글)도 있다.

Kleppmann의 정리가 실무 판단에 도움이 된다. 락의 목적이 "같은 작업을 두 번 하지 않아 자원을 아끼는 효율"이라면, 가끔 락이 깨져도 손해가 작으므로 Redis 한 대로 충분하다. 목적이 "절대 동시에 하면 안 되는 정확성"이라면 펜싱 토큰을 저장소에서 확인하거나, 유니크 키, `CHECK` 제약, version 조건 같은 DB 쪽 방어선을 반드시 함께 둔다. 더 강한 보장이 필요하면 ZooKeeper나 etcd처럼 합의 알고리즘으로 동작하는 시스템을 검토한다.

### 주의 3: 락과 트랜잭션의 순서

분산 락과 DB 트랜잭션을 함께 쓸 때는 순서가 중요하다.

1. 분산 락을 얻는다.
2. 트랜잭션을 시작한다.
3. 읽고, 계산하고, 쓴다.
4. 트랜잭션을 커밋한다.
5. 분산 락을 푼다.

4와 5의 순서가 바뀌면, 락을 푼 직후 다른 서버가 락을 얻어 아직 커밋되지 않은 옛 값을 읽을 수 있다. 스프링에서 `@Transactional` 메서드 안에서 락을 얻고 `finally`에서 풀면, 락 해제가 커밋보다 먼저 일어나므로 이 문제가 생긴다. 락을 다루는 코드를 트랜잭션 메서드 바깥으로 빼서 "락 안에 트랜잭션"이 되게 한다.

정리하면, 분산 락은 DB 행 락으로 지킬 수 없는 자원을 여러 서버가 나눠 쓸 때 쓴다. 토큰으로 주인을 확인해 풀고, 만료와 장애에 대비해 펜싱 토큰이나 DB 제약을 마지막 방어선으로 둔다.

## 7. 어떤 방법을 고를까: 비교와 선택 기준

이 절에서는 지금까지 본 방법을 나란히 놓고, 상황에 따라 무엇을 고를지 정리한다.

### 두 방식의 흐름 비교

3절과 4절의 두 흐름 그림을 나란히 놓으면 차이가 분명하다. 비관적 락에서는 클라이언트 2가 기다렸다가 한 번에 성공하고, 낙관적 락에서는 클라이언트 2가 기다리지 않는 대신 한 번 실패하고 재시도한다.

| | 비관적 락 | 낙관적 락 |
|---|---|---|
| 가정 | 충돌이 자주 난다 | 충돌이 드물다 |
| 충돌을 다루는 때 | 읽을 때 미리 잠근다 | 쓸 때 version으로 확인한다 |
| 충돌하면 | 나중 요청이 기다린다 | 나중 요청이 실패하고 재시도한다 |
| 데이터베이스 락 | 트랜잭션 내내 X 락(`FOR UPDATE`) | UPDATE 순간의 행 락뿐 |
| 장점 | 충돌을 원천 차단한다. 재시도 코드가 필요 없다 | 락 대기가 없어 처리량이 높다. 여러 요청에 걸친 긴 작업에도 쓸 수 있다 |
| 단점 | 대기 시간, 데드락, 처리량 저하 | 충돌이 잦으면 재시도가 폭증한다. 재시도 코드가 필요하다 |
| 구현 | `SELECT ... FOR UPDATE`, JPA `PESSIMISTIC_WRITE` | version 컬럼, JPA `@Version` |

### 선택 기준

| 상황 | 권장 전략 | 이유 |
|------|----------|------|
| 재고 차감, 좌석 예약 등 충돌 빈도가 높은 경우 | Pessimistic Lock (비관적 락) | 낙관적 락이면 재시도가 몰린다. 단순 차감이면 원자적 UPDATE가 더 간단하다 |
| 게시글 수정, 프로필 변경 등 충돌 빈도가 낮은 경우 | Optimistic Lock (낙관적 락) | 대부분 한 번에 성공하고 락 대기가 없다 |
| 분산 환경에서 DB 락 사용이 어려운 경우 | Optimistic Lock (낙관적 락) | version 확인은 어느 서버에서 쓰든 저장소 한 곳에서 판정된다 |
| 트랜잭션 시간이 길어 락 보유 시간이 긴 경우 | Optimistic Lock (낙관적 락) | 락을 오래 쥐면 다른 요청이 모두 기다린다 |

이 표에 들어가기 전에 먼저 원자적 UPDATE 한 문장으로 끝나는지 본다. 끝나지 않으면 아래 흐름으로 고른다.

![충돌 빈도가 낮으면 낙관적 락, 높고 분산 환경이 아니면 비관적 락, 분산 환경이면 분산 락 인프라 유무에 따라 분산 락이나 낙관적 락을 고른다](/images/study-database/21-decision-flow-light.png)
![충돌 빈도가 낮으면 낙관적 락, 높고 분산 환경이 아니면 비관적 락, 분산 환경이면 분산 락 인프라 유무에 따라 분산 락이나 낙관적 락을 고른다](/images/study-database/21-decision-flow-dark.png)

그림의 "분산 환경"은 지킬 자원이 데이터베이스 하나로 끝나지 않는 경우(여러 DB, 외부 API, 여러 서버의 중복 실행)를 말한다. 애플리케이션 서버만 여러 대이고 데이터베이스는 하나라면, 모든 서버가 같은 DB의 행 락을 공유하므로 비관적 락을 그대로 쓸 수 있다.

마지막으로 네 방법을 한눈에 정리한다.

| 방법 | 잘 맞는 곳 | 조심할 점 |
|---|---|---|
| 원자적 UPDATE | 재고, 포인트, 카운터처럼 값을 더하고 빼는 일 | 영향받은 행 수를 꼭 확인한다 |
| 비관적 락 | 충돌이 잦고, 잠근 채 복잡한 판단이 필요한 일 | 트랜잭션 안에서, 인덱스를 탄 조건으로, 짧게. 대기 시간 제한 |
| 낙관적 락 | 충돌이 드물거나 사용자가 화면을 오래 들고 있는 수정 | 재시도 코드. 충돌이 잦은 곳에는 쓰지 않는다 |
| 분산 락 | DB 하나로 끝나지 않는 자원, 여러 서버의 중복 실행 방지 | 토큰으로 해제, 만료와 장애 대비, 락 안에 트랜잭션 |

정리하면, 가장 단순한 방법부터 고른다. 원자적 UPDATE, 그다음 충돌 빈도에 따라 비관적 락이나 낙관적 락, DB 하나로 끝나지 않을 때 분산 락이다.

::: tip 핵심 정리
- 갱신 손실은 "읽고, 애플리케이션에서 계산하고, 쓰는" 코드가 동시에 실행될 때 생긴다. MySQL과 PostgreSQL의 기본 격리 수준은 이것을 막아 주지 않는다.
- 값을 더하고 빼는 일은 `UPDATE ... SET stock = stock - 1 WHERE id = ? AND stock > 0` 같은 원자적 UPDATE 한 문장으로 끝내고, 영향받은 행 수로 성공을 판단한다.
- 비관적 락(`SELECT ... FOR UPDATE`)은 읽을 때 잠가 충돌을 막는다. 트랜잭션 안에서, 인덱스를 탄 조건으로, 짧게 쓰고 대기 시간을 제한한다. 큐 테이블에는 `SKIP LOCKED`가 맞다.
- 낙관적 락(version 컬럼, JPA `@Version`)은 쓸 때 충돌을 확인하고 재시도한다. 충돌이 드문 곳에 쓴다.
- 분산 락은 DB 하나로 지킬 수 없는 자원에 쓴다. 토큰으로 주인을 확인해 풀고, 만료와 장애에 대비해 펜싱 토큰이나 DB 제약을 함께 둔다.
:::

## 다음 챕터

- 다음: [22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제](/study/database/22-connection-partition-replication)
