---
title: "반정규화 실전: 요약 테이블, 카운터 캐시, JSON 컬럼"
description: "읽기를 빠르게 하려고 일부러 중복을 두는 반정규화의 세 가지 실전 기법(요약 테이블, 카운터 캐시, JSON 컬럼)과 그 대가인 정합성 유지 방법, 적용 판단 기준을 실행 결과와 함께 익힌다."
date: 2026-04-14
tags: [DB최적화, 반정규화, 요약테이블, 카운터캐시, JSON]
prev: /study/db-optimization/05-soft-delete
next: /study/db-optimization/07-cache-redis
---

# 반정규화 실전: 요약 테이블, 카운터 캐시, JSON 컬럼

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 반정규화란 무엇이고, 언제 하는가?
반정규화(Denormalization)는 읽기 성능을 위해 정규화 원칙을 일부러 어기고, 데이터를 중복 저장하거나 미리 계산해 두는 것이다. 정규화가 "같은 사실은 한 곳에만 둔다"라면 반정규화는 "자주 묻는 답을 미리 만들어 둔다"이다. 일별 매출을 담은 요약 테이블, 게시글의 댓글 수 컬럼, 주문에 복사해 둔 상품명이 그 예다.

언제 하느냐가 핵심이다. 반정규화는 성능 문제가 실제로 생겼고, 실행 계획을 보고 인덱스와 쿼리를 고쳐도 해결되지 않을 때 쓰는 마지막 수단이다. 그때 다음 조건이 맞으면 도입한다.
- 읽기가 쓰기보다 압도적으로 많다.
- 원본 데이터가 자주 바뀌지 않는다.
- 약간의 지연이나 불일치를 허용할 수 있다(통계, 대시보드).

반대로 결제, 재고처럼 즉시 정확해야 하는 데이터에는 피한다. 자세한 설명은 1절과 5절.

면접 팁: "느리면 반정규화한다"가 아니라 "실행 계획 분석, 인덱스, 쿼리 튜닝 다음의 마지막 수단"이라는 순서를 말한다.
:::

::: details Q2. (기본) 반정규화의 대가는 무엇인가?
같은 정보가 두 곳 이상에 있으니 둘을 늘 같게 맞추는 비용(정합성 유지 비용)이 생긴다.
- 쓰기 비용: 원본을 바꿀 때마다 사본도 바꿔야 한다. 댓글 하나를 넣으면 posts의 댓글 수도 UPDATE해야 한다.
- 불일치 위험: 다른 경로(다른 서비스, 관리자 도구, 직접 쓴 SQL)에서 사본 갱신을 빠뜨리거나 배치가 실패하면 값이 어긋난다. 동시 갱신에서 값이 틀어지기도 한다.
- 복잡도: 사본을 누가 언제 갱신하는지(트리거, 애플리케이션, 배치) 관리해야 하고, 어긋난 값을 찾아 고치는 작업도 필요하다.
- 락 경합: 인기 게시글의 댓글 수처럼 한 행에 쓰기가 몰리면 그 행이 병목이 된다.

그래서 갱신 경로를 한 곳으로 모으고, 원본과 사본을 한 트랜잭션에서 바꾸고, 주기적으로 원본에서 다시 계산해 비교하는 대사(reconciliation) 작업을 둔다. 자세한 설명은 1절과 3.5절.
:::

::: details Q3. (기본) 게시글의 댓글 수를 컬럼으로 둘 때 생기는 동시성 문제와 해결 방법은?
여러 요청이 동시에 "현재 값을 읽고(SELECT), 1을 더해, 쓰는(UPDATE)" 방식으로 갱신하면 두 요청이 같은 값(10)을 읽고 같은 값(11)을 써서 증가 하나가 사라진다. 이를 갱신 손실(Lost Update)이라 하고, 이런 경쟁 조건(Race Condition) 때문에 생긴다. PostgreSQL 18에서 20개 연결이 1,000번 올렸더니 최종값이 50~76이었다.

해결 방법은 다음과 같다.
1. 원자적 UPDATE: `UPDATE posts SET comment_count = comment_count + 1 WHERE id = ?`. DB가 행에 락을 잡고 그 순간의 최신 값에 더하므로 정확히 1,000이 된다. 가장 먼저 쓰는 방법이다.
2. 비관적 락: `SELECT ... FOR UPDATE`로 행을 먼저 잠그고 읽고 쓴다. 정확하지만 락을 오래 잡아 처리량이 낮다.
3. 낙관적 락: version 컬럼으로 충돌을 감지하고 재시도한다.
4. 쓰기가 아주 많으면 Redis의 `INCR`로 받고 주기적으로 DB에 반영한다.

면접 팁: "트랜잭션으로 감싸면 되지 않나?"라는 꼬리 질문이 자주 나온다. 기본 격리 수준(PostgreSQL READ COMMITTED, MySQL REPEATABLE READ)에서 일반 SELECT는 락을 걸지 않으므로, 트랜잭션으로 감싸도 갱신 손실이 그대로 생긴다(실험으로 확인). 자세한 설명은 3.3절.
:::

::: details Q4. (기본) 요약 테이블은 어떻게 갱신하는가? 배치 방식과 실시간 방식의 차이는?
요약 테이블은 집계 결과를 미리 저장한 테이블이다(예: 날짜별 주문 수와 매출). 갱신은 UPSERT(있으면 UPDATE, 없으면 INSERT)로 한다. PostgreSQL은 `INSERT ... ON CONFLICT (키) DO UPDATE`, MySQL은 `INSERT ... ON DUPLICATE KEY UPDATE`다.

| 방식 | 동작 | 장점 | 단점 |
|---|---|---|---|
| 배치 | 매일 자정처럼 주기적으로 원본을 다시 집계해 UPSERT | 단순하다. 다시 돌려도 결과가 같다(멱등) | 배치 주기만큼 늦은 값 |
| 실시간(증분) | 주문마다 `order_count = order_count + 1`로 UPSERT | 늘 최신 값 | 쓰기마다 추가 작업, 오늘 날짜 행 하나에 쓰기가 몰림, 한 번 틀어지면 바로잡기 어렵다 |

실무에서는 실시간 증분으로 화면을 채우고 배치로 다시 계산해 바로잡는 식으로 섞는다. PostgreSQL은 머티리얼라이즈드 뷰(결과를 저장해 두는 뷰)와 `REFRESH MATERIALIZED VIEW`로 같은 일을 할 수 있다. 자세한 설명은 2절.
:::

::: details Q5. (기본) JSON 컬럼을 쓰면 좋은 점과 나쁜 점은?
좋은 점은 상품 종류마다 다른 속성처럼 모양이 제각각인 데이터를 스키마 변경 없이 한 컬럼에 담을 수 있다는 것이다. 한 행에서 바로 읽으니 조인이 없고, PostgreSQL의 JSONB는 GIN 인덱스로 내부 값 검색도 빠르다(10만 행에서 풀 테이블 스캔 약 8.7ms, GIN 사용 약 2ms).

나쁜 점은 DB가 지켜 주던 규칙을 잃는다는 것이다.
- 외래 키(FK) 제약을 걸 수 없다.
- 속성마다 NOT NULL이나 타입을 선언할 수 없다. 같은 키에 문자열 "5000mAh"와 숫자 10000이 섞여 들어가도 막지 않는다(실험으로 확인).
- 집계와 분석 쿼리가 복잡해진다.

그래서 자주 검색, 조인, 집계하는 핵심 속성은 일반 컬럼으로 두고, 카테고리별 확장 속성만 JSON에 넣는다. PostgreSQL의 JSON은 입력 텍스트를 그대로 저장하고, JSONB는 분해한 이진 형식으로 저장해 처리가 빠르고 인덱스를 지원하므로 보통 JSONB를 쓴다. 자세한 설명은 4절.
:::

::: details Q6. (심화) EAV 패턴은 무엇이고, 왜 문제가 되는가?
EAV(Entity-Attribute-Value)는 (엔티티 id, 속성 이름, 속성 값) 세 컬럼짜리 테이블에 속성 하나를 행 하나로 저장하는 방식이다. 새 속성은 행만 추가하면 되니 스키마를 바꿀 필요가 없다.

문제는 읽을 때 생긴다.
- 상품 하나를 한 줄로 보려면 행을 열로 돌리는 피벗 쿼리가 필요하고, 조건이 두 개면 같은 테이블을 두 번 조인해야 한다.
- 값이 모두 문자열 컬럼 하나에 들어가 타입 검사가 없고, 숫자 비교와 정렬이 어렵다.
- 속성별 NOT NULL, CHECK, FK를 걸 수 없다.
- 행 수가 "상품 수 × 속성 수"로 불어나 조인과 인덱스 비용이 커진다.

대안은 JSONB 컬럼(+ GIN 인덱스), 자주 쓰는 속성의 일반 컬럼화, 카테고리별 테이블 분리다. 자세한 설명은 4.2절.

면접 팁: EAV의 장점(유연성)을 먼저 인정하고, 그 유연성 때문에 무엇을 잃는지로 답하면 균형 잡힌 답이 된다.
:::

::: details Q7. (심화) 카운터를 DB 트리거로 갱신할 때와 애플리케이션에서 갱신할 때의 차이는?
트리거(trigger)는 INSERT나 DELETE가 일어날 때 DB가 자동으로 실행하는 함수다.

| 구분 | DB 트리거 | 애플리케이션 |
|---|---|---|
| 누락 위험 | 어느 경로로 넣든 DB가 실행하므로 낮다 | 댓글을 넣는 경로가 여러 개면 빠뜨릴 수 있다 |
| 보이는 정도 | 코드에 안 보이는 숨은 동작이라 디버깅이 어렵다 | 코드에 드러나 읽고 테스트하기 쉽다 |
| 이식성 | DBMS마다 문법이 달라 낮다 | DB와 무관하다 |
| 확장 | DB 밖(Redis 등)과 함께 처리하기 어렵다 | 캐시, 메시지 큐와 함께 처리하기 쉽다 |

어느 쪽이든 증가는 원자적 UPDATE로 하고, 원본 INSERT와 카운터 UPDATE를 한 트랜잭션에 묶는다. 트리거는 정의한 이벤트에만 반응한다는 점도 주의한다. 댓글을 Soft Delete(UPDATE)로 지우면 DELETE 트리거가 돌지 않아 카운터가 어긋난다(실험으로 확인). 자세한 설명은 3.2절.
:::

::: info 학습 목표
- 반정규화가 무엇이고 언제 써야 하는지, 그 대가가 무엇인지 설명할 수 있다.
- 요약 테이블을 만들고 UPSERT(PostgreSQL `ON CONFLICT`, MySQL `ON DUPLICATE KEY UPDATE`)로 갱신할 수 있다.
- 카운터 캐시의 경쟁 조건을 원자적 UPDATE로 막을 수 있고, 트리거와 애플리케이션 갱신의 차이를 설명할 수 있다.
- PostgreSQL JSONB와 GIN 인덱스로 동적 속성을 저장하고, EAV와 비교해 장단점을 말할 수 있다.
- 읽기/쓰기 비율, 변경 빈도, 일관성 요구 수준으로 반정규화 적용 여부를 판단할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 31장 정규화: 제1정규형에서 BCNF까지](/study/database/31-normalization), [데이터베이스 32장 더 나누기와 일부러 겹치기](/study/database/32-beyond-bcnf), [데이터베이스 16장 묶어서 세기: 집계와 GROUP BY](/study/database/16-aggregation), [데이터베이스 25장 뷰와 구체화된 뷰](/study/database/25-views), [데이터베이스 26장 DB 안에서 도는 코드](/study/database/26-stored-programs)
- 이 장에서 처음 나오는 말
  - 반정규화(Denormalization): 읽기를 빠르게 하려고 일부러 데이터를 중복 저장하거나 미리 계산해 두는 설계.
  - 요약 테이블(Summary Table): 집계 결과를 미리 계산해 저장해 둔 테이블.
  - UPSERT: 같은 키의 행이 있으면 UPDATE, 없으면 INSERT하는 한 문장짜리 쓰기.
  - 카운터 캐시(Counter Cache): 댓글 수처럼 자주 세는 값을 컬럼에 저장해 두는 것.
  - 경쟁 조건(Race Condition): 여러 요청이 동시에 같은 데이터를 바꿀 때 실행 순서에 따라 결과가 틀어지는 문제.
  - EAV(Entity-Attribute-Value): 속성 하나를 행 하나로 저장하는 테이블 설계.
:::

동네 가게 사장님은 밤마다 그날 영수증을 다 더해 장부에 "11월 2일: 3건, 61,000원"이라고 한 줄 적는다. 한 달 매출이 궁금하면 영수증 수백 장을 다시 더하지 않고 장부 30줄만 더하면 된다. 대신 영수증 한 장을 고치면 장부도 고쳐야 한다. 반정규화는 이 장부를 데이터베이스 안에 두는 일이다. 이 장은 장부의 세 가지 형태(요약 테이블, 카운터 캐시, JSON 컬럼)를 실행해 보고, 장부와 영수증이 어긋나지 않게 지키는 방법과 장부를 둘지 말지 판단하는 기준을 다룬다.

## 1. 반정규화 다시 보기

이 절에서는 정규화와 반정규화가 무엇을 맞바꾸는지 짧게 정리하고, 이 장에서 다룰 세 기법을 한눈에 본다.

정규화(normalization)는 같은 사실을 한 곳에만 저장하도록 테이블을 나누는 설계다. 상품명이 상품 테이블에만 있으면 이름을 바꿀 때 한 곳만 고치면 되고, 곳곳에 다른 이름이 남는 이상 현상이 생기지 않는다. 대신 읽을 때 테이블을 조인하거나 행을 세고 더하는(집계) 일이 늘어난다. 정규화의 원리는 [데이터베이스 31장](/study/database/31-normalization)에서, 반정규화의 기본 개념은 [32장](/study/database/32-beyond-bcnf)에서 다룬다.

<strong>반정규화(Denormalization)</strong>는 그 반대 방향으로 한 걸음 물러서는 것이다. 자주 읽는 결과를 미리 만들어 두거나 데이터를 복사해 두어, 읽을 때 하는 일을 줄인다. 이 장의 세 기법이 무엇을 미리 만들어 두는지는 다음 그림과 같다.

![요약 테이블, 카운터 캐시, JSON 컬럼이 각각 원본에서 무엇을 미리 만들어 두는지와 그 대가](/images/study-db-optimization/06-denorm-overview-light.png)
![요약 테이블, 카운터 캐시, JSON 컬럼이 각각 원본에서 무엇을 미리 만들어 두는지와 그 대가](/images/study-db-optimization/06-denorm-overview-dark.png)

| 기법 | 미리 만들어 두는 것 | 어떻게 맞추나 | 대가 |
|---|---|---|---|
| 요약 테이블 | 날짜별 주문 수, 매출 같은 집계 결과 | 배치 또는 실시간 UPSERT | 배치 주기만큼 늦은 값 |
| 카운터 캐시 | 게시글별 댓글 수 | 트리거 또는 애플리케이션의 +1, -1 | 쓰기마다 추가 작업, 동시성 주의 |
| JSON 컬럼 | 여러 행에 흩어질 속성을 한 컬럼에 모은 것 | 쓸 때 한 번에 저장 | FK와 타입 검사가 약해짐 |

세 기법 모두 공통된 대가가 있다. 같은 정보가 두 곳에 있으면 언젠가 어긋난다. 그래서 반정규화를 할 때는 "얼마나 빨라지나"만큼 "어긋나면 어떻게 알아채고 고치나"를 함께 설계한다.

## 2. 요약 테이블(Summary Table)

대시보드의 "일별 매출 그래프"처럼 같은 집계를 계속 다시 계산하는 화면이 있다. 이 절에서는 그 집계를 미리 저장해 두는 요약 테이블을 만들고, UPSERT로 갱신하는 방법을 PostgreSQL과 MySQL에서 실행해 본다.

### 2.1 집계 쿼리의 비용

대용량 테이블에서 매번 집계 쿼리를 실행하면 성능 문제가 발생한다.

```sql
-- 매 요청마다 수억 건 orders를 스캔해 집계 (느림)
SELECT
    DATE(created_at) AS order_date,
    COUNT(*) AS order_count,
    SUM(amount) AS total_amount
FROM orders
WHERE created_at >= '2024-01-01'
GROUP BY DATE(created_at);
```

- `DATE(created_at)`: 주문 시각에서 날짜만 뽑는다.
- `GROUP BY DATE(created_at)`: 같은 날짜의 주문을 한 묶음으로 모은다.
- `COUNT(*)`, `SUM(amount)`: 묶음마다 주문 수와 금액 합계를 구한다. 집계와 GROUP BY는 [데이터베이스 16장](/study/database/16-aggregation)에서 다룬다.

주문 30만 건(2024-01-01부터 1,037일치)을 PostgreSQL 18.6에 넣고 실행한 결과의 앞부분은 다음과 같다.

| order_date | order_count | total_amount |
|---|---|---|
| 2024-01-01 | 289 | 7481500 |
| 2024-01-02 | 290 | 7477500 |
| 2024-01-03 | 290 | 7472500 |

결과는 1,037행뿐이지만, 그 1,037행을 만들려고 30만 행을 전부 읽는다. 이 실험에서 한 번에 약 28~39ms가 걸렸다. 주문이 늘수록 시간도 행 수에 비례해 늘고, 트래픽이 높은 서비스에서 이 쿼리를 실시간으로 실행하면 DB에 큰 부하가 발생한다.

### 2.2 daily_order_stats 예시

배치 잡으로 미리 집계 결과를 별도 테이블에 저장해두면 조회가 밀리초 단위로 줄어든다. 위 실험에서 같은 1,037일치를 요약 테이블에서 읽는 데는 약 0.1~0.3ms가 걸렸다. 아래는 PostgreSQL 문법이다.

```sql
-- 요약 테이블 생성
CREATE TABLE daily_order_stats (
    order_date   DATE PRIMARY KEY,
    order_count  INT NOT NULL DEFAULT 0,
    total_amount BIGINT NOT NULL DEFAULT 0,
    updated_at   TIMESTAMP NOT NULL DEFAULT NOW()
);

-- 매일 자정 배치로 전일 집계 데이터 UPSERT
INSERT INTO daily_order_stats (order_date, order_count, total_amount, updated_at)
SELECT
    DATE(created_at) AS order_date,
    COUNT(*) AS order_count,
    SUM(amount) AS total_amount,
    NOW()
FROM orders
WHERE DATE(created_at) = CURRENT_DATE - INTERVAL '1 day'
GROUP BY DATE(created_at)
ON CONFLICT (order_date) DO UPDATE SET
    order_count  = EXCLUDED.order_count,
    total_amount = EXCLUDED.total_amount,
    updated_at   = EXCLUDED.updated_at;
```

줄 단위로 읽으면 이렇다.

- `order_date DATE PRIMARY KEY`: 날짜 하나에 행 하나다. 기본 키(PK)라서 같은 날짜가 두 번 들어갈 수 없다.
- `INSERT ... SELECT ...`: 어제(`CURRENT_DATE - INTERVAL '1 day'`) 주문을 집계해 넣는다.
- `ON CONFLICT (order_date) DO UPDATE SET ...`: 같은 날짜 행이 이미 있으면 INSERT 대신 UPDATE한다.
- `EXCLUDED.order_count`: "넣으려다 충돌한 새 행"의 값이다. 새로 집계한 값으로 덮어쓴다는 뜻이다.

입력 주문은 다음 다섯 건이다. 실행한 날이 2026-11-03이므로 "어제"는 2026-11-02다.

| id | user_id | amount | created_at |
|---|---|---|---|
| 1 | 10 | 15000 | 2026-11-01 20:15:00 |
| 2 | 11 | 32000 | 2026-11-02 09:10:00 |
| 3 | 12 | 8000 | 2026-11-02 13:45:00 |
| 4 | 10 | 21000 | 2026-11-02 22:30:00 |
| 5 | 13 | 12000 | 2026-11-03 08:05:00 |

배치를 한 번 실행하면 어제 주문 세 건이 한 행으로 요약된다.

| order_date | order_count | total_amount | updated_at |
|---|---|---|---|
| 2026-11-02 | 3 | 61000 | 2026-11-03 08:30:34.604021 |

이제 배치가 끝난 뒤에 어제 날짜(2026-11-02 23:59:00, 5,000원)로 결제가 늦게 확정된 주문이 하나 더 들어왔다고 하자. 배치를 다시 돌려야 한다. `ON CONFLICT` 없이 평범한 INSERT로 다시 돌리면 같은 날짜가 이미 있어서 실패한다.

```text
ERROR:  duplicate key value violates unique constraint "daily_order_stats_pkey"
DETAIL:  Key (order_date)=(2026-11-02) already exists.
```

`ON CONFLICT`가 있는 원래 배치는 실패하지 않고 그 행을 새 집계로 덮어쓴다.

| order_date | order_count | total_amount | updated_at |
|---|---|---|---|
| 2026-11-02 | 4 | 66000 | 2026-11-03 08:30:34.611595 |

몇 번을 다시 돌려도 결과가 원본과 같아지는 이 성질을 멱등성(idempotency)이라고 한다. 배치는 실패하거나 중간에 끊겨 다시 돌리는 일이 잦으므로 멱등하게 만드는 것이 중요하다.

::: warning DATE(created_at) 조건은 인덱스를 못 탄다
예제의 `WHERE DATE(created_at) = ...`처럼 컬럼에 함수를 씌우면 created_at 인덱스를 쓸 수 없다. created_at에 인덱스가 있는 30만 행 테이블에서 실행 계획을 보면, 함수 조건은 풀 테이블 스캔(`Parallel Seq Scan`)이고 범위 조건은 인덱스(`Bitmap Index Scan on idx_orders_created_at`)를 썼다. 배치 쿼리라면 다음처럼 범위로 쓰는 편이 낫다. 이유는 [2장 인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used)에서 다룬다.

```sql
WHERE created_at >= CURRENT_DATE - INTERVAL '1 day'
  AND created_at <  CURRENT_DATE
```
:::

### 2.3 UPSERT 패턴

`ON CONFLICT ... DO UPDATE`(PostgreSQL) 또는 `INSERT ... ON DUPLICATE KEY UPDATE`(MySQL)을 사용하면 데이터가 없으면 INSERT, 있으면 UPDATE를 원자적으로 처리한다. "원자적"이란 중간 상태 없이 한 번에 처리된다는 뜻이다. SELECT로 먼저 확인하고 INSERT나 UPDATE를 고르는 두 문장 방식은, 확인과 쓰기 사이에 다른 요청이 같은 행을 넣으면 오류가 난다. UPSERT는 이 판단을 DB가 한 문장 안에서 한다.

MySQL에서는 같은 배치를 이렇게 쓴다. MySQL 8.0.19부터는 새 행에 별칭(`AS new`)을 붙여 참조할 수 있고, 8.0.20부터는 예전 방식인 `VALUES(컬럼)` 함수가 폐기 예정(deprecated)이다. 행 별칭은 `VALUES`나 `SET` 뒤에 붙이는 문법이라 `INSERT ... SELECT`에는 쓸 수 없다. 그래서 공식 문서가 안내하는 대로 SELECT를 파생 테이블(FROM 절 안의 서브쿼리)로 감싸고 그 컬럼을 참조한다. GROUP BY가 있는 SELECT의 결과를 UPDATE 절에서 쓰려면 이렇게 감싸야 한다.

```sql
-- MySQL 8.4: SELECT를 파생 테이블 s로 감싸고 s의 컬럼을 참조한다
INSERT INTO daily_order_stats (order_date, order_count, total_amount, updated_at)
SELECT * FROM (
    SELECT DATE(created_at) AS d, COUNT(*) AS cnt, SUM(amount) AS total, NOW() AS ts
    FROM orders
    WHERE created_at >= CURRENT_DATE - INTERVAL 1 DAY AND created_at < CURRENT_DATE
    GROUP BY DATE(created_at)
) AS s
ON DUPLICATE KEY UPDATE
    order_count  = s.cnt,
    total_amount = s.total,
    updated_at   = s.ts;
```

MySQL 8.4에서 같은 다섯 건으로 첫 배치는 예전 문법(`order_count = VALUES(order_count)`)으로, 늦은 주문을 넣은 뒤의 재실행은 위 문법으로 돌려 PostgreSQL과 같은 결과(3건 61000, 다시 실행 뒤 4건 66000)를 얻었다. 예전 문법도 동작은 하지만 실행할 때마다 다음 경고가 나온다.

```text
Warning 1287: 'VALUES function' is deprecated and will be removed in a future release.
Please use an alias (INSERT INTO ... VALUES (...) AS alias) and replace VALUES(col)
in the ON DUPLICATE KEY UPDATE clause with alias.col instead
```

MySQL의 UPSERT에는 알아 둘 점이 두 가지 더 있다.
- 영향받은 행 수(affected rows)가 새로 넣으면 1, 기존 행을 바꾸면 2, 기존 값과 같아 바뀐 것이 없으면 0이다. 실험에서도 갱신된 실행은 2를 돌려줬다. 애플리케이션이 이 숫자로 성공 여부를 판단한다면 헷갈리기 쉽다.
- 유니크 인덱스가 여러 개인 테이블에서는 어느 키가 충돌했는지에 따라 엉뚱한 행이 바뀔 수 있어, 공식 문서는 그런 테이블에서 이 문법을 피하라고 권한다.

요약 테이블과 매번 집계하는 방식을 비교하면 다음과 같다.

| 구분 | 장점 | 단점 |
|------|------|------|
| 요약 테이블 | 조회 속도 밀리초 단위 | 실시간 정확도 하락 (배치 주기만큼 지연) |
| 실시간 집계 | 항상 최신 데이터 | 대용량 테이블에서 집계 비용 높음 |

### 2.4 갱신 방법: 배치 vs 실시간

요약 테이블을 언제 갱신하느냐에 따라 방식이 나뉜다. 2.2절의 배치는 하루 한 번 통째로 다시 계산했다. 화면에 오늘 매출까지 바로 보여야 한다면 주문이 들어올 때마다 요약 행에 더하는 실시간(증분) 방식을 쓴다.

```sql
-- PostgreSQL: 주문이 들어올 때마다 오늘 행에 1건과 금액을 더한다
INSERT INTO daily_order_stats (order_date, order_count, total_amount)
VALUES (CURRENT_DATE, 1, 12000)
ON CONFLICT (order_date) DO UPDATE SET
    order_count  = daily_order_stats.order_count + 1,
    total_amount = daily_order_stats.total_amount + EXCLUDED.total_amount,
    updated_at   = NOW();
```

- 오늘 행이 없으면 (오늘, 1건, 12000)으로 새로 만든다.
- 있으면 기존 값(`daily_order_stats.order_count`)에 1을, 기존 금액에 새 주문 금액(`EXCLUDED.total_amount`)을 더한다.

12,000원, 7,000원 주문 두 건으로 두 번 실행한 결과다.

| 실행 | order_date | order_count | total_amount |
|---|---|---|---|
| 첫 번째(12,000원) | 2026-11-03 | 1 | 12000 |
| 두 번째(7,000원) | 2026-11-03 | 2 | 19000 |

MySQL은 행 별칭을 쓴다. 별칭(`new`)을 쓰면 별칭 쪽에도 같은 이름의 컬럼이 생기므로, 기존 값은 테이블 이름을 붙여 가리켜야 한다. 붙이지 않으면 `ERROR 1052 (23000): Column 'order_count' in field list is ambiguous`가 났다.

```sql
-- MySQL 8.0.19 이상
INSERT INTO daily_order_stats (order_date, order_count, total_amount)
VALUES (CURRENT_DATE, 1, 12000) AS new
ON DUPLICATE KEY UPDATE
    order_count  = daily_order_stats.order_count + 1,
    total_amount = daily_order_stats.total_amount + new.total_amount;
```

같은 두 건으로 실행해 영향받은 행 수 1, 2와 함께 (2026-11-03, 2, 19000)을 얻었다.

PostgreSQL에는 집계 결과를 저장해 두는 머티리얼라이즈드 뷰(materialized view)도 있다. 일반 뷰는 읽을 때마다 SELECT를 다시 실행하지만, 머티리얼라이즈드 뷰는 결과를 테이블처럼 저장해 두고 `REFRESH`할 때만 다시 계산한다. 요약 테이블과 배치를 DB가 대신 관리해 주는 셈이다. MySQL에는 이 기능이 없다. 오라클의 클라우드 서비스인 HeatWave만 예외다.

```sql
CREATE MATERIALIZED VIEW daily_order_stats_mv AS
SELECT DATE(created_at) AS order_date, COUNT(*) AS order_count, SUM(amount) AS total_amount
FROM orders
GROUP BY DATE(created_at);

-- CONCURRENTLY로 갱신하려면 유니크 인덱스가 필요하다
CREATE UNIQUE INDEX uq_daily_order_stats_mv ON daily_order_stats_mv (order_date);

REFRESH MATERIALIZED VIEW CONCURRENTLY daily_order_stats_mv;
```

뷰를 만든 뒤 오늘 날짜 주문(9,000원)을 하나 더 넣었다. `REFRESH` 전에는 뷰가 옛 값을 보여 주고, `REFRESH` 뒤에야 바뀐다.

| order_date | REFRESH 전 order_count | REFRESH 전 total_amount | REFRESH 뒤 order_count | REFRESH 뒤 total_amount |
|---|---|---|---|---|
| 2026-11-01 | 1 | 15000 | 1 | 15000 |
| 2026-11-02 | 4 | 66000 | 4 | 66000 |
| 2026-11-03 | 1 | 12000 | 2 | 21000 |

`CONCURRENTLY`를 붙이면 갱신하는 동안에도 뷰를 읽을 수 있다. 대신 매번 전체를 다시 계산하므로 원본이 크면 갱신 자체가 무겁다.

| 방식 | 최신성 | 쓰기 부담 | 틀어졌을 때 | 어울리는 곳 |
|---|---|---|---|---|
| 배치 UPSERT | 배치 주기만큼 늦다 | 없음(배치 때만) | 다시 돌리면 바로잡힌다 | 일별 통계, 정산 |
| 실시간 증분 UPSERT | 즉시 | 주문마다 추가 쓰기, 한 행에 몰림 | 누락이나 중복을 바로잡기 어렵다 | 오늘 실시간 매출 |
| 머티리얼라이즈드 뷰(PostgreSQL) | REFRESH 주기만큼 늦다 | 없음 | REFRESH하면 바로잡힌다 | 전체 재계산이 감당되는 크기 |

실무에서는 실시간 증분으로 화면을 채우고, 밤 배치로 전날 값을 원본에서 다시 계산해 덮어쓰는 식으로 섞는다. 실시간 쪽이 어긋나도 다음 날이면 바로잡힌다. 더 큰 규모에서는 DB의 변경 내역을 스트림으로 받아 집계하는 CDC(Change Data Capture, 변경 데이터 캡처) 방식도 쓴다([데이터베이스 64장](/study/database/64-distributed-transaction)).

요약 테이블은 통계 대시보드처럼 약간의 지연이 허용되는 곳에 적합하다. 정확한 실시간 수치가 필요하면 실시간 집계 또는 카운터 캐시를 사용한다.

## 3. 카운터 캐시(Counter Cache)

게시판 목록에는 글마다 댓글 수가 붙는다. 목록 한 화면에 글이 20개면 댓글 수를 20번 세야 한다. 이 절에서는 댓글 수를 게시글 테이블의 컬럼에 저장해 두는 카운터 캐시를 만들고, 갱신 방법(트리거, 애플리케이션)과 가장 큰 함정인 동시성 문제를 실험으로 확인한다.

### 3.1 posts.comment_count 예시

댓글 수를 조회할 때마다 집계 쿼리를 실행하는 대신, 게시물 테이블에 `comment_count` 컬럼을 두고 댓글 변경 시마다 갱신하는 방식이다.

```sql
-- 정규화 방식: 매번 집계 (느림)
SELECT COUNT(*) FROM comments WHERE post_id = 42;

-- 카운터 캐시 방식: 미리 저장된 값 조회 (빠름)
SELECT comment_count FROM posts WHERE id = 42;
```

3.2절의 트리거로 42번 글에 댓글 세 개를 달고 하나를 지운 뒤 두 쿼리를 실행하면 둘 다 2가 나온다. 결과는 같지만 첫 번째는 댓글 행을 세고, 두 번째는 게시글 행 하나만 읽는다. 댓글이 수천 개인 글이 목록에 수십 개 있으면 차이가 커진다.

| 쿼리 | 결과 |
|---|---|
| `SELECT COUNT(*) FROM comments WHERE post_id = 42` | 2 |
| `SELECT comment_count FROM posts WHERE id = 42` | 2 |

### 3.2 트리거 vs 애플리케이션 레벨 업데이트

카운터를 동기화하는 방법은 두 가지다. 첫째는 DB 트리거다. 트리거는 테이블에 INSERT, UPDATE, DELETE가 일어날 때 DB가 자동으로 실행하는 함수다([데이터베이스 26장](/study/database/26-stored-programs)).

```sql
-- DB 트리거 방식 (PostgreSQL)
CREATE OR REPLACE FUNCTION update_comment_count()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE posts SET comment_count = comment_count + 1 WHERE id = NEW.post_id;
    ELSIF TG_OP = 'DELETE' THEN
        UPDATE posts SET comment_count = comment_count - 1 WHERE id = OLD.post_id;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_comment_count
AFTER INSERT OR DELETE ON comments
FOR EACH ROW EXECUTE FUNCTION update_comment_count();
```

- `TG_OP`: 트리거를 일으킨 작업 이름('INSERT', 'DELETE' 등)이다.
- `NEW`, `OLD`: 새로 들어온 행과 지워진 행이다. 댓글이 달린 게시글 id(`post_id`)를 꺼내 쓴다.
- `AFTER INSERT OR DELETE ... FOR EACH ROW`: 댓글 행 하나가 들어오거나 지워질 때마다, 그 작업 뒤에 함수를 실행한다.
- `RETURN NULL`: AFTER 트리거는 반환값을 쓰지 않으므로 NULL을 돌려준다.

PostgreSQL 18에서 42번 글에 댓글 세 개를 넣고 하나를 지웠다.

```sql
INSERT INTO comments (id, post_id, content) VALUES (1, 42, '좋은 글이네요'), (2, 42, '질문 있습니다'), (3, 42, '감사합니다');
DELETE FROM comments WHERE id = 2;
```

| 시점 | posts.comment_count |
|---|---|
| 댓글 3개 INSERT 뒤 | 3 |
| 댓글 1개 DELETE 뒤 | 2 |

둘째는 애플리케이션 코드에서 직접 갱신하는 방법이다.

```java
// 애플리케이션 레벨 업데이트 (Spring)
@Transactional
public Comment addComment(Long postId, String content) {
    Comment comment = commentRepository.save(new Comment(postId, content));
    postRepository.incrementCommentCount(postId); // UPDATE posts SET comment_count = comment_count + 1
    return comment;
}
```

`@Transactional`은 메서드 전체를 한 트랜잭션으로 묶는 스프링 어노테이션이다. 댓글 저장과 카운터 증가가 함께 커밋되거나 함께 롤백되므로, 둘 중 하나만 반영되는 일이 없다.

트리거는 DB에서 보장하므로 누락 위험이 없지만, 숨겨진 동작으로 인해 디버깅이 어렵다. 애플리케이션 레벨은 코드가 명시적이나 여러 서비스에서 댓글을 추가하는 경우 누락 가능성이 있다.

트리거에는 숨은 함정이 하나 더 있다. 트리거는 정의한 이벤트에만 반응한다. 5장의 Soft Delete로 댓글을 지우면(`UPDATE comments SET is_deleted = true`) DELETE가 아니라 UPDATE이므로 위 트리거는 돌지 않는다. 실제로 3번 댓글을 Soft Delete하자 카운터와 실제 댓글 수가 어긋났다.

| 확인 | 값 |
|---|---|
| `posts.comment_count` | 2 |
| 삭제되지 않은 댓글 수(`COUNT(*) ... AND is_deleted = false`) | 1 |

Soft Delete를 쓴다면 트리거가 `is_deleted`의 변경에도 반응해야 한다(심화). 다음 함수는 Soft Delete와 복구까지 처리한다.

```sql
CREATE OR REPLACE FUNCTION update_comment_count_v2()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        UPDATE posts SET comment_count = comment_count + 1 WHERE id = NEW.post_id;
    ELSIF TG_OP = 'DELETE' AND OLD.is_deleted = false THEN
        UPDATE posts SET comment_count = comment_count - 1 WHERE id = OLD.post_id;
    ELSIF TG_OP = 'UPDATE' AND OLD.is_deleted = false AND NEW.is_deleted = true THEN
        UPDATE posts SET comment_count = comment_count - 1 WHERE id = NEW.post_id;
    ELSIF TG_OP = 'UPDATE' AND OLD.is_deleted = true AND NEW.is_deleted = false THEN
        UPDATE posts SET comment_count = comment_count + 1 WHERE id = NEW.post_id;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER trg_comment_count_v2
AFTER INSERT OR DELETE OR UPDATE OF is_deleted ON comments
FOR EACH ROW EXECUTE FUNCTION update_comment_count_v2();
```

별도 테이블로 실험한 결과, 댓글 3개 INSERT 뒤 3, Soft Delete 뒤 2, 복구 뒤 3, 물리 삭제 뒤 2로 카운터가 정확히 따라갔다. 이벤트가 늘수록 트리거도 복잡해진다는 점이 트리거 방식의 비용이다.

### 3.3 동시성 문제(Race Condition)

동시에 여러 요청이 `comment_count`를 갱신하면 Race Condition(경쟁 조건)이 발생할 수 있다. 문제는 "읽고, 더하고, 쓰는" 세 단계 사이에 다른 요청이 끼어들 때 생긴다.

```sql
-- 두 트랜잭션이 동시에 실행되면 1만 증가할 수 있다
-- TX1: SELECT comment_count → 10, TX2: SELECT comment_count → 10
-- TX1: UPDATE SET comment_count = 11
-- TX2: UPDATE SET comment_count = 11  -- 12가 되어야 하지만 여전히 11

-- 해결: 원자적 INCREMENT 사용
UPDATE posts SET comment_count = comment_count + 1 WHERE id = ?;
```

두 요청 A, B의 시간 순서를 표로 그리면 다음과 같다. 왼쪽은 애플리케이션이 값을 읽어 와서 더한 뒤 쓰는 방식이고, 오른쪽은 더하기를 DB에 맡기는 원자적 UPDATE다.

![읽고 더하고 쓰기에서 갱신 하나가 사라지는 과정과 원자적 UPDATE가 락으로 순서를 지키는 과정](/images/study-db-optimization/06-lost-update-light.png)
![읽고 더하고 쓰기에서 갱신 하나가 사라지는 과정과 원자적 UPDATE가 락으로 순서를 지키는 과정](/images/study-db-optimization/06-lost-update-dark.png)

왼쪽에서 B는 A가 쓰기 전의 값 10을 읽었기 때문에 A의 증가를 덮어쓴다. 이렇게 한 요청의 갱신이 다른 요청의 갱신에 덮여 사라지는 현상을 갱신 손실(Lost Update)이라고 한다. 오른쪽의 `comment_count = comment_count + 1` 방식은 DB 레벨에서 원자적으로 처리되어 Race Condition을 방지한다. UPDATE가 행에 배타 락(X 락)을 잡으므로 B는 A가 커밋할 때까지 기다리고, 기다린 뒤에는 그때의 최신 값(11)에 1을 더한다. 락과 갱신 손실은 [데이터베이스 49장](/study/database/49-locks)과 [52장](/study/database/52-stock-concurrency)에서 자세히 다룬다.

정말 그런지 실제 동시 실행으로 확인했다. PostgreSQL 18.6 컨테이너 안의 부하 도구 pgbench로 여러 연결이 같은 게시글의 comment_count를 합계 1,000번 올리게 하고, 끝난 뒤의 값을 봤다. 방식마다 다음 스크립트를 썼다(`\gset`은 SELECT 결과를 `:cnt` 변수에 담는 pgbench 명령이다).

```sql
-- 읽고 더하고 쓰기 (rmw.sql)
SELECT comment_count AS cnt FROM posts_rc WHERE id = 42 \gset
UPDATE posts_rc SET comment_count = :cnt + 1 WHERE id = 42;

-- 원자적 UPDATE (atomic.sql)
UPDATE posts_rc SET comment_count = comment_count + 1 WHERE id = 42;

-- 비관적 락 (forupdate.sql)
BEGIN;
SELECT comment_count AS cnt FROM posts_rc WHERE id = 42 FOR UPDATE \gset
UPDATE posts_rc SET comment_count = :cnt + 1 WHERE id = 42;
END;
```

| 방식 | 동시 연결 2개(각 500번) | 동시 연결 20개(각 50번) |
|---|---|---|
| 읽고 더하고 쓰기 | 500 | 50~76 |
| 읽고 더하고 쓰기를 BEGIN/END로 감쌈(READ COMMITTED) | (재지 않음) | 51 |
| 원자적 UPDATE | 1,000 | 1,000 |
| `SELECT ... FOR UPDATE` 후 쓰기 | 1,000 | 1,000 |

읽고 더하고 쓰기는 연결 2개일 때 정확히 절반(500)이 사라졌다. 두 요청이 번갈아 같은 값을 읽고 같은 값을 쓴 것이다. 연결이 20개면 1,000번 중 50~76번만 남았다. 트랜잭션으로 감싸도 그대로였다. PostgreSQL의 기본 격리 수준인 READ COMMITTED에서 일반 SELECT는 락을 걸지 않기 때문이다. MySQL도 같다. 클라이언트 10개가 100번씩 올리게 했더니 읽고 더하고 쓰기는 114~140, MySQL 기본인 REPEATABLE READ 트랜잭션으로 감싸도 115였고, 원자적 UPDATE는 1,000이었다.

참고로 PostgreSQL에서 격리 수준을 REPEATABLE READ로 올리면 갱신 손실 대신 오류가 난다. 같은 실험을 두 번 했더니 1,000번 중 성공은 162번, 106번뿐이었고 나머지는 `ERROR:  could not serialize access due to concurrent update`(동시 갱신 때문에 직렬화할 수 없음) 오류로 실패했다. 최종값은 성공한 횟수와 정확히 같아 갱신 손실은 없었지만, 실패한 요청을 애플리케이션이 다시 시도해야 한다. 격리 수준별 동작은 [데이터베이스 47장](/study/database/47-isolation-levels)에서 다룬다.

`SELECT ... FOR UPDATE`(비관적 락)도 정확하지만, 읽기부터 쓰기까지 락을 잡고 있어 처리량이 낮다. 이 실험에서 20개 연결 기준 초당 처리 건수는 원자적 UPDATE가 약 4,900~7,200, FOR UPDATE가 약 2,500~4,500이었다. 그래서 단순 증감은 원자적 UPDATE를 먼저 쓰고, 읽은 값을 보고 판단해야 하는 경우(재고가 0보다 클 때만 차감 등)에 FOR UPDATE나 낙관적 락을 쓴다. 재고 차감이라면 `UPDATE ... SET stock = stock - 1 WHERE id = ? AND stock > 0`처럼 조건을 UPDATE에 넣어 원자적으로 처리할 수도 있다.

::: warning 원자적 UPDATE도 만능은 아니다
인기 글 하나에 댓글이 몰리면 모든 UPDATE가 같은 행의 락을 차례로 기다린다. 정확하지만 그 행이 병목(핫스팟)이 된다. 쓰기가 아주 많다면 다음 절의 Redis를 쓰거나, 댓글 수를 여러 행에 나눠 더한 뒤 합치는 방법을 검토한다.
:::

### 3.4 Redis INCR 대안

높은 동시성이 요구되는 경우 Redis의 `INCR` 명령어가 더 효율적이다. Redis는 데이터를 메모리에 두는 키-값 저장소로, 캐시 용도로 많이 쓴다([7장 캐시 전략과 Redis](/study/db-optimization/07-cache-redis)).

```
# Redis INCR은 단일 명령으로 원자적 증가 보장
INCR post:42:comment_count
```

`INCR`은 키에 담긴 숫자를 1 올리고 올린 값을 돌려준다. 키가 없으면 0에서 시작하고, 64비트 정수 범위까지 쓸 수 있다. 위 명령을 두 번 실행하면 1, 2가 돌아온다.

Redis는 단일 스레드 모델로 `INCR`이 원자적으로 동작한다. Redis 공식 문서는 Redis가 "대부분 단일 스레드" 설계라서 한 프로세스가 모든 요청을 하나씩 순서대로 처리한다고 설명한다. 명령 하나가 실행되는 도중에 다른 명령이 끼어들 수 없으니, 읽고 더하고 쓰기가 한 덩어리로 일어난다. Redis 컨테이너에서 50개 연결로 `INCR`을 합계 10,000번 보냈더니 값은 정확히 10000이었고, 초당 약 24만 건을 처리했다.

배치로 DB에 주기적으로 동기화하는 패턴과 함께 사용하면 DB 부하를 크게 줄일 수 있다. 예를 들어 Redis에서 댓글 수를 올리고, 1분마다 바뀐 게시글의 값만 `UPDATE posts SET comment_count = ?`로 DB에 반영한다. 대신 다음을 감수한다.

- DB의 값은 동기화 주기만큼 늦다.
- Redis가 죽거나 재시작하면 마지막 동기화 이후의 증가분을 잃을 수 있다. 영속화 설정에 따라 다르다(7장).
- 결국 원본(comments 테이블)에서 다시 세어 맞추는 대사 작업이 필요하다(3.5절).

### 3.5 어긋난 카운터 바로잡기: 대사

어떤 방법을 쓰든 카운터는 언젠가 어긋난다. 갱신 경로 누락, 배치 실패, 3.2절의 Soft Delete 같은 이유다. 그래서 원본에서 다시 세어 카운터와 비교하고, 다르면 고치는 대사(reconciliation) 작업을 주기적으로 돌린다.

3.2절에서 Soft Delete 때문에 어긋난 상태(comment_count 2, 실제 1)에서 실행했다. 먼저 어긋난 게시글을 찾는다.

```sql
SELECT p.id, p.comment_count, COUNT(c.id) AS actual_count
FROM posts p
LEFT JOIN comments c ON c.post_id = p.id AND c.is_deleted = false
GROUP BY p.id, p.comment_count
HAVING p.comment_count <> COUNT(c.id);
```

| id | comment_count | actual_count |
|---|---|---|
| 42 | 2 | 1 |

- `LEFT JOIN`: 댓글이 하나도 없는 게시글도 결과에 남겨 0으로 센다.
- `HAVING p.comment_count <> COUNT(c.id)`: 저장된 값과 실제 개수가 다른 게시글만 남긴다.

그다음 어긋난 행만 고친다(PostgreSQL의 `UPDATE ... FROM` 문법이다. MySQL은 `UPDATE ... JOIN`으로 쓴다).

```sql
UPDATE posts p
SET comment_count = s.actual_count
FROM (
    SELECT p2.id, COUNT(c.id) AS actual_count
    FROM posts p2
    LEFT JOIN comments c ON c.post_id = p2.id AND c.is_deleted = false
    GROUP BY p2.id
) s
WHERE p.id = s.id AND p.comment_count <> s.actual_count;
```

실행 뒤 42번 글의 comment_count는 1이 되었다. 게시글이 많으면 최근에 댓글이 바뀐 글만 골라 돌리고, 고친 건수를 모니터링해 어긋남이 자주 생기는 경로를 찾는다.

## 4. JSON 컬럼 활용

상품마다 속성이 다른 쇼핑몰을 생각해 보자. 이 절에서는 이런 "모양이 제각각인" 데이터를 저장하는 두 방법, EAV 테이블과 JSON 컬럼을 비교하고, PostgreSQL JSONB와 GIN 인덱스로 검색을 빠르게 하는 방법을 실행해 본다.

### 4.1 동적 속성 저장

전자상거래 서비스에서 상품 카테고리마다 속성이 다르다. 의류는 색상, 사이즈가 필요하고, 전자기기는 배터리 용량, 해상도가 필요하다. 이를 정규 테이블로 모델링하면 카테고리마다 별도 테이블이 필요하거나 EAV(Entity-Attribute-Value) 패턴을 사용해야 한다.

PostgreSQL JSONB 컬럼을 사용하면 동적 속성을 유연하게 저장할 수 있다. JSON(JavaScript Object Notation)은 `{"키": 값}` 모양으로 데이터를 적는 텍스트 형식이고, JSONB는 PostgreSQL이 JSON을 이진(binary) 형태로 저장하는 타입이다.

```sql
CREATE TABLE products (
    id         BIGINT PRIMARY KEY,
    name       VARCHAR(200) NOT NULL,
    category   VARCHAR(50) NOT NULL,
    price      BIGINT NOT NULL,
    attributes JSONB
);

-- 의류 상품
INSERT INTO products VALUES (1, '반팔티', 'clothing', 29000,
    '{"color": "white", "sizes": ["S", "M", "L"], "material": "cotton"}');

-- 전자기기 상품
INSERT INTO products VALUES (2, '스마트폰', 'electronics', 990000,
    '{"battery": "5000mAh", "storage": "256GB", "os": "Android"}');
```

비교를 위해 의류(3번 후드티)와 전자기기(4번 태블릿)를 하나씩 더 넣은 뒤 테이블을 조회했다.

| id | name | category | price | attributes |
|---|---|---|---|---|
| 1 | 반팔티 | clothing | 29000 | {"color": "white", "sizes": ["S", "M", "L"], "material": "cotton"} |
| 2 | 스마트폰 | electronics | 990000 | {"os": "Android", "battery": "5000mAh", "storage": "256GB"} |
| 3 | 후드티 | clothing | 59000 | {"color": "black", "sizes": ["M", "L", "XL"], "material": "cotton"} |
| 4 | 태블릿 | electronics | 650000 | {"os": "Android", "battery": "7000mAh", "storage": "128GB"} |

같은 테이블인데 행마다 속성의 종류가 다르다. 2번 행을 보면 넣을 때의 키 순서(battery, storage, os)와 출력 순서(os, battery, storage)가 다르다. JSONB는 키를 자기 방식대로 정렬해 저장하기 때문이다(4.3절).

### 4.2 EAV 패턴

EAV 패턴은 (entity_id, attribute_name, attribute_value) 형태로 동적 속성을 저장하는 방식이다. 속성 하나가 행 하나다. 같은 상품을 EAV로 저장하면 다음과 같다.

```sql
CREATE TABLE product_attributes (
    product_id      BIGINT NOT NULL REFERENCES products(id),
    attribute_name  VARCHAR(50) NOT NULL,
    attribute_value VARCHAR(200) NOT NULL,
    PRIMARY KEY (product_id, attribute_name)
);
```

| product_id | attribute_name | attribute_value |
|---|---|---|
| 1 | color | white |
| 1 | material | cotton |
| 1 | sizes | S,M,L |
| 2 | battery | 5000mAh |
| 2 | os | Android |
| 2 | storage | 256GB |
| 3 | color | black |
| 3 | material | cotton |
| 3 | sizes | M,L,XL |

새 속성이 생겨도 행만 넣으면 되니 유연하다. 문제는 읽을 때다. 의류의 색상, 소재, 사이즈를 한 줄로 보려면 행을 열로 돌리는 피벗(pivot) 쿼리가 필요하다.

```sql
SELECT p.id, p.name,
       MAX(CASE WHEN a.attribute_name = 'color'    THEN a.attribute_value END) AS color,
       MAX(CASE WHEN a.attribute_name = 'material' THEN a.attribute_value END) AS material,
       MAX(CASE WHEN a.attribute_name = 'sizes'    THEN a.attribute_value END) AS sizes
FROM products p
JOIN product_attributes a ON a.product_id = p.id
WHERE p.category = 'clothing'
GROUP BY p.id, p.name
ORDER BY p.id;
```

| id | name | color | material | sizes |
|---|---|---|---|---|
| 1 | 반팔티 | white | cotton | S,M,L |
| 3 | 후드티 | black | cotton | M,L,XL |

`CASE WHEN`으로 속성마다 열을 하나씩 만들고, `MAX`로 상품별 한 줄로 모은다. 속성이 10개면 CASE도 10개다. 조건 검색도 번거롭다. "흰색이면서 면 소재인 상품"을 찾으려면 같은 테이블을 두 번 조인해야 한다.

```sql
SELECT a1.product_id
FROM product_attributes a1
JOIN product_attributes a2 ON a2.product_id = a1.product_id
WHERE a1.attribute_name = 'color'    AND a1.attribute_value = 'white'
  AND a2.attribute_name = 'material' AND a2.attribute_value = 'cotton';
```

| product_id |
|---|
| 1 |

조건이 세 개면 세 번 조인한다. 값도 모두 문자열 컬럼 하나에 들어가므로 "배터리 6000mAh 이상" 같은 숫자 비교가 어렵다. JSONB로는 같은 검색을 한 줄로 쓴다.

```sql
SELECT id, name FROM products WHERE attributes @> '{"color": "white", "material": "cotton"}';
```

| id | name |
|---|---|
| 1 | 반팔티 |

![EAV의 행 구조와 JSONB의 한 컬럼 구조, 같은 검색을 하는 방법 비교](/images/study-db-optimization/06-eav-vs-jsonb-light.png)
![EAV의 행 구조와 JSONB의 한 컬럼 구조, 같은 검색을 하는 방법 비교](/images/study-db-optimization/06-eav-vs-jsonb-dark.png)

### 4.3 PostgreSQL JSONB + GIN 인덱스

JSONB는 이진 형태로 저장되어 JSON보다 조회가 빠르다. PostgreSQL 공식 문서에 따르면 `json` 타입은 입력 텍스트를 그대로 저장해 처리할 때마다 다시 해석(parse)하고, `jsonb`는 분해한 이진 형식으로 저장해 입력은 조금 느리지만 처리는 훨씬 빠르며 인덱스를 지원한다. 그래서 `jsonb`는 공백, 키 순서, 중복 키를 보존하지 않는다.

```sql
SELECT '{"b": 1, "a": 2, "a": 3}'::json AS as_json, '{"b": 1, "a": 2, "a": 3}'::jsonb AS as_jsonb;
```

| as_json | as_jsonb |
|---|---|
| {"b": 1, "a": 2, "a": 3} | {"a": 3, "b": 1} |

`json`은 입력 그대로, `jsonb`는 키를 정렬하고 중복 키 중 마지막 값(3)만 남겼다.

GIN(Generalized Inverted Index) 인덱스를 사용하면 JSONB 컬럼 내부 값으로 빠르게 검색할 수 있다. GIN은 역 인덱스(inverted index), 즉 책 뒤의 찾아보기처럼 "이 키와 값이 들어 있는 행은 어디인가"를 모아 둔 인덱스다. 일반 B-Tree 인덱스가 컬럼 값 전체를 한 덩어리로 정렬하는 것과 달리, GIN은 JSON 안의 키와 값 하나하나를 따로 색인한다.

```sql
-- GIN 인덱스 생성
CREATE INDEX idx_products_attributes ON products USING GIN(attributes);

-- 특정 색상 상품 검색 (GIN 인덱스 활용)
SELECT * FROM products WHERE attributes @> '{"color": "white"}';

-- JSON 경로로 특정 필드 조회
SELECT name, attributes->>'battery' AS battery FROM products
WHERE category = 'electronics';
```

연산자를 먼저 읽어 두자.

| 연산자 | 뜻 | 예 | 결과 타입 |
|---|---|---|---|
| `@>` | 왼쪽 JSON이 오른쪽 JSON을 포함하는가 | `attributes @> '{"color": "white"}'` | true/false |
| `->` | 키의 값을 JSON으로 꺼낸다 | `attributes->'sizes'` | jsonb |
| `->>` | 키의 값을 문자열로 꺼낸다 | `attributes->>'battery'` | text |
| `?` | 이 키가 있는가 | `attributes ? 'battery'` | true/false |

예제 네 상품에서 두 쿼리의 결과는 다음과 같다. 첫 번째(흰색 상품)는 반팔티 한 행 전체이고, 두 번째는 다음 표다.

| name | battery |
|---|---|
| 스마트폰 | 5000mAh |
| 태블릿 | 7000mAh |

`@>`는 배열 안의 원소도 포함 관계로 찾는다. `attributes @> '{"sizes": ["XL"]}'`는 XL 사이즈가 있는 후드티(3번)를 찾았고, `attributes ? 'battery'`는 배터리 속성이 있는 2번과 4번을 찾았다.

네 행으로는 인덱스 효과를 볼 수 없으니, 상품 10만 개(절반은 의류, 절반은 전자기기, 흰색은 5,000개)를 넣은 실험용 테이블(products_big2, products_big3)로 실행 계획을 봤다.

| 조건 | GIN 인덱스 없음 | GIN 인덱스 있음 |
|---|---|---|
| `attributes @> '{"color": "white"}'` | 풀 테이블 스캔, 약 8.7ms | `Bitmap Index Scan on idx_products_big3_attributes`, 약 1.7~2.4ms |

GIN을 쓸 수 없는 조건도 있다. `attributes->>'color' = 'white'`처럼 값을 꺼내 비교하면 GIN 인덱스가 있어도 풀 테이블 스캔을 했다. GIN은 `@>`, `?` 같은 연산자를 위한 인덱스이기 때문이다. 이런 비교를 자주 한다면 꺼낸 값에 일반 인덱스(식 인덱스)를 따로 만든다. 그러면 실행 계획이 `Bitmap Index Scan on idx_products_big2_color`로 바뀌었다.

```sql
CREATE INDEX idx_products_color ON products ((attributes->>'color'));
```

GIN 인덱스에는 두 종류(연산자 클래스)가 있다. 기본값 `jsonb_ops`는 `@>`, `?` 등을 모두 지원한다. `jsonb_path_ops`(`USING GIN (attributes jsonb_path_ops)`)는 `?` 같은 키 존재 연산자를 지원하지 않는 대신 더 작고 `@>` 검색이 빠른 편이다. 같은 10만 행에서 크기는 `jsonb_ops`가 1,064kB, `jsonb_path_ops`가 680kB였다. `@>`만 쓴다면 `jsonb_path_ops`가 낫다.

MySQL에도 JSON 타입이 있다(내부는 이진 형식). 다만 GIN은 없고, JSON 안의 값에 인덱스를 걸려면 생성 컬럼(5장 4.3절)이나 함수 인덱스로 값을 꺼내 일반 인덱스를 만든다. JSON 배열의 원소마다 인덱스 항목을 만드는 다중 값 인덱스(multi-valued index)는 MySQL 8.0.17부터 지원한다.

### 4.4 EAV 패턴 대비 장점

두 방식을 비교하면 다음과 같다.

| 구분 | EAV 패턴 | JSONB 컬럼 |
|------|----------|-----------|
| 조회 쿼리 | 여러 행 조인 필요, 복잡 | 단일 컬럼 조회, 단순 |
| 인덱스 | 개별 속성 인덱싱 어려움 | GIN 인덱스로 전체 검색 |
| 스키마 변경 | 불필요 (속성 추가 자유) | 불필요 (속성 추가 자유) |
| 성능 | 피벗 쿼리로 느림 | JSONB 직접 접근으로 빠름 |

둘 다 새 속성에 스키마 변경이 필요 없다는 장점은 같다. 차이는 읽는 쪽에서 난다. 4.2절에서 본 피벗 쿼리와 다중 조인이 JSONB에서는 `@>` 한 번과 `->>` 꺼내기로 바뀐다.

### 4.5 단점: FK 제약 불가, 타입 검증 불가

JSONB 컬럼의 한계도 명확하다.

- FK(외래 키) 제약을 걸 수 없어 참조 무결성이 보장되지 않는다. 예를 들어 attributes 안에 `"brand_id": 7`을 넣어도, 7번 브랜드가 실제로 있는지 DB가 확인해 주지 않는다.
- 컬럼 레벨의 NOT NULL, CHECK 제약을 속성별로 설정할 수 없다. 일반 컬럼처럼 "color는 필수, 문자열" 같은 선언을 할 수 없다는 뜻이다.
- JSONB 내부 값의 타입이 런타임에 결정되어 예상치 못한 타입이 저장될 수 있다.
- 복잡한 분석 쿼리 작성이 어렵다.

타입 문제를 실제로 확인했다. battery를 숫자 10000으로 넣은 보조배터리 상품을 추가했더니 아무 오류 없이 들어갔고, 같은 키에 문자열과 숫자가 섞였다.

```sql
SELECT id, name, attributes->'battery' AS battery, jsonb_typeof(attributes->'battery') AS type
FROM products WHERE attributes ? 'battery' ORDER BY id;
```

| id | name | battery | type |
|---|---|---|---|
| 2 | 스마트폰 | "5000mAh" | string |
| 4 | 태블릿 | "7000mAh" | string |
| 6 | 보조배터리 | 10000 | number |

이 상태에서 "배터리 큰 순 정렬" 같은 기능을 만들면 문자열과 숫자를 어떻게 비교할지부터 막힌다.

완전히 막을 방법이 없는 것은 아니다. 테이블 단위 CHECK 제약에 JSON 식을 쓰면 일부 규칙은 DB가 검사한다. products를 복사한 실험 테이블 `products_chk`에 "의류는 color 키가 있어야 한다"는 제약을 걸었다.

```sql
ALTER TABLE products_chk ADD CONSTRAINT chk_clothing_color
    CHECK (category <> 'clothing' OR attributes ? 'color');

INSERT INTO products_chk VALUES (5, '양말', 'clothing', 5000, '{"sizes": ["F"]}');
```

```text
ERROR:  new row for relation "products_chk" violates check constraint "chk_clothing_color"
DETAIL:  Failing row contains (5, 양말, clothing, 5000, {"sizes": ["F"]}).
```

color를 넣은 `{"color": "gray", "sizes": ["F"]}`는 통과했다. 다만 규칙마다 이런 식을 직접 써야 해서, 규칙이 많아지면 일반 컬럼으로 두는 편이 낫다.

중요한 비즈니스 속성은 정규 컬럼으로, 카테고리별 확장 속성은 JSONB로 저장하는 혼합 전략이 일반적이다. 위 products 테이블도 그렇게 설계되어 있다. 이름, 카테고리, 가격처럼 모든 상품에 있고 자주 검색하는 속성은 일반 컬럼이고, 카테고리마다 다른 속성만 attributes에 들어 있다.

## 5. 반정규화 판단 기준

지금까지 세 기법을 봤다. 마지막으로 "그래서 언제 반정규화를 하나"를 정리한다. 이 절의 기준과 흐름도는 면접 Q1에 대한 긴 답이기도 하다.

### 5.1 언제 깨야 하는가

반정규화는 성능 문제가 실제로 발생했을 때 도입한다. 사전에 성능을 예측해 미리 도입하면 복잡성만 높아지고 실익이 없다.

반정규화 적용 여부를 판단하는 세 가지 기준이다.

<strong>읽기/쓰기 비율</strong>: 읽기가 압도적으로 많으면(예: 100:1) 중복 저장으로 쓰기 비용이 늘어도 전체 성능이 향상된다. 쓰기가 잦으면 중복 데이터 동기화 비용이 이익을 상쇄한다.

<strong>데이터 변경 빈도</strong>: 자주 변경되는 데이터를 반정규화하면 동기화 오버헤드가 크다. 변경이 드문 데이터(상품명, 카테고리 등)는 반정규화 효과가 크다.

<strong>일관성 요구 수준</strong>: 결제, 재고처럼 즉각적인 일관성이 필요한 데이터는 반정규화를 피한다. 통계, 집계처럼 약간의 지연이 허용되는 데이터에 적합하다.

세 기준은 모두 "사본을 맞추는 비용이 읽기에서 얻는 이익보다 작은가"를 묻는다. 읽기가 많을수록 이익이 크고, 원본이 자주 바뀔수록 맞추는 비용이 크고, 즉시 정확해야 할수록 어긋남의 피해가 크다.

### 5.2 반정규화 판단 플로우

판단 순서를 흐름도로 그리면 다음과 같다. 위에서부터 내려가며, 오른쪽으로 빠지는 화살표는 "반정규화 말고 다른 방법을 먼저 검토하라"는 뜻이다.

![성능 문제에서 실행 계획 분석, 읽기/쓰기 비율, 변경 빈도, 일관성 요구 수준을 거쳐 반정규화 적용에 이르는 판단 흐름](/images/study-db-optimization/06-decision-flow-light.png)
![성능 문제에서 실행 계획 분석, 읽기/쓰기 비율, 변경 빈도, 일관성 요구 수준을 거쳐 반정규화 적용에 이르는 판단 흐름](/images/study-db-optimization/06-decision-flow-dark.png)

1. 성능 문제가 생기면 먼저 쿼리 실행 계획을 분석한다([1장 슬로우 쿼리 진단](/study/db-optimization/01-slow-query)). 인덱스나 쿼리 최적화로 해결되면 정규화를 유지한다.
2. 해결되지 않으면 읽기/쓰기 비율을 본다. 쓰기가 많으면 사본을 맞추는 비용이 크므로 캐시 레이어를 먼저 검토한다.
3. 읽기가 많으면 데이터 변경 빈도를 본다. 자주 바뀌는 카운터 같은 값이면 DB 컬럼보다 Redis 카운터 캐시를 검토한다.
4. 변경이 드물면 일관성 요구 수준을 본다. 즉시 정확해야 하면 반정규화 대신 쓰기 경로 자체를 최적화한다.
5. 약간의 지연이 허용되면 반정규화를 적용한다. 요약 테이블, 카운터 캐시, JSON 컬럼 중 데이터 패턴에 맞는 것을 고른다.

### 5.3 기법 고르기

데이터 패턴별로 어떤 기법을 고르는지는 다음과 같다.

![데이터 패턴(집계 통계, 카운트 조회, 동적 속성)에 따라 요약 테이블, 카운터 캐시, JSON 컬럼을 고르는 흐름](/images/study-db-optimization/06-technique-map-light.png)
![데이터 패턴(집계 통계, 카운트 조회, 동적 속성)에 따라 요약 테이블, 카운터 캐시, JSON 컬럼을 고르는 흐름](/images/study-db-optimization/06-technique-map-dark.png)

| 데이터 패턴 | 기법 | 구현 | 이 장에서 |
|---|---|---|---|
| 집계 통계를 반복해서 본다 | 요약 테이블 | 배치 UPSERT 구현 | 2절 |
| 개수를 자주 조회한다 | 카운터 캐시 | 트리거 / Redis INCR | 3절 |
| 속성의 종류가 제각각이다 | JSON 컬럼 | JSONB + GIN 인덱스 | 4절 |

### 5.4 정합성 지키기 체크리스트

반정규화를 도입했다면 다음을 함께 갖춘다.

- 갱신 경로를 한 곳으로 모은다. 카운터를 트리거로 갱신한다면 애플리케이션에서 또 갱신하지 않는다.
- 원본 변경과 사본 갱신을 한 트랜잭션에 묶는다(3.2절의 `@Transactional`).
- 증감은 원자적 UPDATE나 UPSERT로 한다(3.3절, 2.4절).
- 원본에서 다시 계산해 비교하는 대사 작업을 주기적으로 돌리고, 고친 건수를 모니터링한다(3.5절).
- 배치는 멱등하게 만들어 언제든 다시 돌릴 수 있게 한다(2.2절).

::: tip 핵심 정리
- 반정규화는 읽기를 빠르게 하려고 일부러 중복을 두는 설계다. 실행 계획, 인덱스, 쿼리 튜닝으로 안 될 때 쓰는 마지막 수단이고, 대가는 사본을 원본과 맞추는 정합성 유지 비용이다.
- 요약 테이블은 집계 결과를 미리 저장해 조회를 밀리초 단위로 줄인다. UPSERT(PostgreSQL `ON CONFLICT`, MySQL `ON DUPLICATE KEY UPDATE`)로 멱등하게 갱신하고, 실시간 증분과 배치 재계산을 섞어 쓴다.
- 카운터는 "읽고 더하고 쓰기"로 갱신하면 동시 요청에서 증가가 사라진다. `comment_count = comment_count + 1` 원자적 UPDATE로 막고, 쓰기가 아주 많으면 Redis INCR과 주기적 동기화를 쓴다.
- PostgreSQL JSONB와 GIN 인덱스는 동적 속성 저장에 EAV보다 효율적이지만 FK와 타입 검증을 잃는다. 핵심 속성은 일반 컬럼, 확장 속성만 JSONB에 둔다.
- 반정규화는 읽기 비율이 높고, 변경 빈도가 낮고, 지연 일관성이 허용될 때 적용한다.
:::

## 다음 챕터

- 다음: [7장 캐시 전략과 Redis](/study/db-optimization/07-cache-redis)
