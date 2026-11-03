---
title: "데이터 웨어하우스: OLTP와 OLAP"
description: "운영 DB와 분석 DB를 왜 나누는지, 스타 스키마와 ETL, OLAP 연산, 컬럼 지향 저장소를 예제로 익힌다."
date: 2026-04-14
tags: [데이터베이스, DW, OLAP, OLTP, ETL, 정보처리기사]
prev: /study/database/24-distributed-db
next: /study/database/appendix-glossary
---

# 데이터 웨어하우스: OLTP와 OLAP

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) OLTP와 OLAP의 차이는?
OLTP는 주문, 결제처럼 서비스가 돌아가며 생기는 짧은 트랜잭션을 빠르게 처리하는 일이고, OLAP는 쌓인 데이터를 크게 모아 분석하는 일이다.

OLTP 쿼리는 `WHERE order_id = ?`처럼 몇 행만 읽고 쓰며 수 ms 안에 끝나야 하고, 수천~수만 명이 동시에 쓴다. OLAP 쿼리는 몇 년 치 수백만 행을 읽어 `SUM`, `GROUP BY`로 집계하며 수 초~수 분이 걸려도 되고, 분석가 수십~수백 명이 쓴다.

| 구분 | OLTP | OLAP |
|---|---|---|
| 목적 | 트랜잭션 처리 | 분석 |
| 쿼리 | 몇 행 읽기와 쓰기 | 수백만 행 집계 |
| 데이터 | 현재 상태 | 수년 치 이력 |
| 설계 | 정규화 | 반정규화(스타 스키마) |

그래서 설계도 다르다. OLTP는 중복을 없애는 정규화로 쓰기를 안전하게 하고, OLAP는 조인을 줄이는 스타 스키마와 컬럼 지향 저장소로 읽기를 빠르게 한다.
:::

::: details Q2. (기본) 분석 쿼리를 운영 DB에서 바로 돌리면 왜 안 되는가?
큰 분석 쿼리가 운영 DB의 CPU, 디스크 I/O, 메모리를 오래 차지해 실시간 서비스가 느려지기 때문이다.

- 자원 경쟁: 수백만 행을 훑는 쿼리가 도는 동안 주문 쿼리들이 CPU와 디스크를 기다린다.
- 버퍼 풀 오염: 한 번 훑고 말 페이지들이 자주 쓰는 페이지를 밀어내 캐시 히트율이 떨어진다.
- 락: MyISAM의 테이블 락처럼 락으로 동시성을 다루는 환경에서는 오래 읽는 쿼리가 쓰기를 막는다. MVCC를 쓰는 MySQL(InnoDB)과 PostgreSQL에서는 일반 SELECT가 행 락을 잡지 않는다. 그래도 오래 도는 쿼리가 오래된 스냅샷을 붙잡아 언두 로그 정리나 VACUUM을 늦추고, 그동안 ALTER TABLE 같은 스키마 변경을 기다리게 만든다.
- 설계 차이: 운영 DB는 정규화돼 있어 분석에 조인이 많이 필요하고, 오래된 이력은 지워져 있기도 하다.

그래서 운영 DB(OLTP)와 분석용 데이터 웨어하우스(OLAP)를 나누고, ETL이나 CDC로 데이터를 옮긴다. 작은 서비스는 읽기 레플리카에서 분석 쿼리를 돌리는 것으로 시작하기도 한다.

면접 팁: "락 때문"만 말하면 MVCC를 쓰는 DB에서는 반쯤 틀린 답이 된다. 자원 경쟁과 버퍼 풀을 먼저 말하는 편이 안전하다.
:::

::: details Q3. (기본) 팩트 테이블과 디멘션 테이블은 무엇인가?
팩트 테이블은 분석할 사건(판매, 클릭, 결제)을 한 행씩 기록하고, 디멘션 테이블은 그 사건을 "언제, 무엇을, 누가, 어디서"로 설명하는 속성을 담는다.

팩트 테이블에는 수량, 금액 같은 측정값(measure)과 디멘션을 가리키는 FK가 들어 있다. 행 수가 매우 많고 계속 늘어난다. 디멘션 테이블에는 날짜의 연도·분기·월, 상품의 이름·분류·브랜드, 고객의 지역·등급 같은 속성이 들어 있다. 행 수가 적고 잘 바뀌지 않는다.

분석 쿼리는 팩트를 디멘션과 조인해 "분기별·지역별 매출"처럼 디멘션의 속성으로 묶고 측정값을 더한다. 영수증 한 줄이 팩트, 영수증에 적힌 날짜·상품·손님 정보가 디멘션이라고 생각하면 쉽다.
:::

::: details Q4. (기본) 스타 스키마와 스노플레이크 스키마의 차이는?
스타 스키마는 팩트 테이블 둘레에 디멘션 테이블을 한 단계로만 붙인 구조이고, 스노플레이크 스키마는 디멘션을 다시 정규화해 여러 단계로 나눈 구조다.

예를 들어 스타 스키마의 product_dim은 category 컬럼을 그대로 갖는다. 스노플레이크 스키마는 category를 category_dim으로 떼어 내고 product_dim이 FK로 가리킨다.

| 비교 | 스타 | 스노플레이크 |
|---|---|---|
| 디멘션 | 반정규화(한 단계) | 정규화(여러 단계) |
| 조인 | 적다, 쿼리가 단순하다 | 많다, 쿼리가 복잡하다 |
| 저장 공간 | 중복만큼 더 쓴다 | 아낀다 |

디멘션은 팩트보다 훨씬 작아서 중복으로 늘어나는 공간이 크지 않다. 그래서 실무에서는 대부분 조인이 적은 스타 스키마를 고른다.
:::

::: details Q5. (기본) ETL이란 무엇이고, ELT와는 무엇이 다른가?
ETL은 운영 시스템에서 데이터를 추출(Extract)하고, 분석하기 좋게 변환(Transform)한 뒤, 데이터 웨어하우스에 적재(Load)하는 과정이다. ELT는 순서를 바꿔 원본을 먼저 데이터 웨어하우스에 적재하고, 변환은 데이터 웨어하우스 안에서 SQL로 한다.

- ETL: 별도 서버나 도구에서 정제한 데이터만 넣으므로 DW가 깔끔하고, 개인정보를 적재 전에 가리거나 뺄 수 있다. 변환 규칙이 바뀌면 소스에서 다시 추출해야 한다.
- ELT: 원본이 DW에 남아 있어 변환 규칙이 바뀌어도 DW 안에서 다시 만들 수 있고, 적재가 빠르다. 대신 DW의 저장·계산 비용이 늘고 원본의 민감 정보도 DW에 들어간다.

BigQuery, Snowflake, Redshift 같은 클라우드 DW는 저장이 싸고 계산을 쉽게 늘릴 수 있어서 ELT가 널리 쓰인다. dbt가 DW 안의 변환(T)을 맡는 대표 도구다.
:::

::: details Q6. (기본) OLAP 연산 Roll-up, Drill-down, Slice, Dice, Pivot은 각각 무엇인가?
데이터를 여러 차원(시간, 지역, 상품)으로 이루어진 큐브로 보고, 그 큐브를 보는 각도를 바꾸는 연산이다.

| 연산 | 하는 일 | 예 | SQL로는 |
|---|---|---|---|
| Roll-up | 더 큰 단위로 묶어 요약 | 월별 → 연별 | GROUP BY 단위를 크게 |
| Drill-down | 더 자세한 단위로 내려감 | 연별 → 분기별 → 월별 | GROUP BY 단위를 작게 |
| Slice | 차원 하나를 한 값으로 고정 | 2024년 1분기만 | WHERE 조건 하나 |
| Dice | 여러 차원에 조건을 걸어 작은 큐브를 잘라 냄 | 전자제품, 서울·부산, 1~3분기 | WHERE 조건 여러 개 |
| Pivot | 행과 열을 바꿔 봄 | 지역을 행, 분기를 열로 펼친 표 | `SUM(CASE WHEN ...)` |

SQL의 `ROLLUP`은 Roll-up의 각 단계 소계와 총계를 한 번에 구해 준다(MySQL은 `WITH ROLLUP`, PostgreSQL은 `ROLLUP`, `CUBE`도 지원).
:::

::: details Q7. (심화) CDC란 무엇이고, 왜 쓰는가?
CDC(Change Data Capture)는 소스 DB에서 바뀐 행(INSERT, UPDATE, DELETE)만 잡아내 다른 시스템으로 보내는 기법이다.

매번 전체 테이블을 읽는 대신 변경분만 옮기므로 소스 DB 부하가 작고, 변경이 몇 초 안에 DW나 검색 엔진에 반영된다. 보통 DB의 변경 로그를 읽는다. MySQL은 바이너리 로그(binlog)를, PostgreSQL은 WAL의 논리 디코딩(logical decoding)을 쓴다. Debezium 같은 도구가 이 로그를 읽어 Kafka로 변경 이벤트를 흘려보낸다.

`updated_at > 마지막 실행 시각`으로 주기적으로 조회하는 방식보다 낫다. 그 방식은 DELETE로 지운 행을 알아채지 못하고, updated_at을 갱신하지 않은 변경도 놓치며, 조회할 때마다 소스 DB에 부하를 준다.

MySQL 8.4는 기본값으로 binlog가 켜져 있고 형식이 ROW라 Debezium의 요구 조건을 바로 만족한다. PostgreSQL은 `wal_level`을 기본값 replica에서 logical로 바꿔야 한다.
:::

::: details Q8. (심화) 컬럼 지향 저장소가 분석 쿼리에 유리한 이유는?
분석 쿼리는 컬럼 수십 개 중 몇 개만 쓰면서 행은 수백만 개를 읽는데, 컬럼 지향 저장소는 필요한 컬럼만 디스크에서 읽기 때문이다.

행 지향 저장소(MySQL InnoDB, PostgreSQL)는 한 행의 모든 컬럼을 페이지에 붙여 저장하므로, `SUM(amount)`에 필요 없는 컬럼까지 함께 읽는다. 컬럼 지향 저장소는 컬럼마다 따로 모아 저장하므로 amount 컬럼만 읽는다.

- 압축: 같은 컬럼 값은 형식이 같고 비슷한 값이 반복되어 압축이 아주 잘 된다. '서울'이 1,000번 이어지면 "서울 × 1000"으로 적는다.
- 건너뛰기: 블록마다 최솟값과 최댓값을 적어 두고, 조건에 맞지 않는 블록은 열어 보지도 않는다.
- 벡터 연산: 같은 형식의 값이 나란히 있어 CPU가 여러 값을 한 번에 계산하기 좋다.

반대로 한 행을 넣거나 고치려면 여러 컬럼 묶음을 건드려야 해서 OLTP에는 맞지 않는다. 대표 예는 BigQuery, Redshift, Snowflake, ClickHouse와 파일 형식 Parquet다.
:::

::: info 학습 목표
- OLTP와 OLAP의 목적과 특성 차이, 그리고 둘을 같은 DB에서 돌리면 안 되는 이유를 설명할 수 있다.
- 팩트 테이블과 디멘션 테이블을 구분하고, Star 스키마와 Snowflake 스키마로 분석 쿼리를 쓸 수 있다.
- ETL 파이프라인의 각 단계와 ELT, CDC를 설명할 수 있다.
- Roll-up, Drill-down, Slice, Dice, Pivot 연산을 SQL로 쓸 수 있다.
- 컬럼 지향 저장소가 분석에 유리한 이유를 설명할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [7장 집계와 GROUP BY](/study/database/07-aggregation), [10장 정규화](/study/database/10-normalization), [12장 데이터는 어떻게 저장되는가](/study/database/12-storage-structure)
- 이 장에서 처음 나오는 말
  - OLTP: 주문, 결제처럼 짧은 트랜잭션을 많이 처리하는 일. 운영 DB가 하는 일이다.
  - OLAP: 쌓인 데이터를 크게 모아 분석하는 일.
  - 데이터 웨어하우스(DW): 여러 시스템의 데이터를 분석용으로 모아 정리해 두는 DB.
  - 팩트와 디멘션: 분석할 사건(판매 한 건)과, 그 사건을 설명하는 속성(날짜, 상품, 고객).
  - ETL: 데이터를 추출하고, 변환하고, 적재하는 과정.
:::

편의점 계산대는 손님 한 명 한 명을 빨리 계산하는 것이 일이다. 월말에 본사가 "지난 3년간 어느 지역에서 어떤 상품이 잘 팔렸나"를 알고 싶다고 해서 계산대를 멈추고 영수증 더미를 뒤질 수는 없다. 그래서 영수증을 매일 밤 본사 창고로 보내 분석하기 좋게 정리해 둔다. 계산대가 운영 DB(OLTP)라면, 이 창고가 데이터 웨어하우스(OLAP)다. 데이터베이스 스터디의 마지막 장인 이 장은 그 창고를 어떻게 짓고, 어떻게 채우고, 어떻게 들여다보는지 본다.

## 1. OLTP와 OLAP

이 절에서는 데이터베이스가 하는 일을 성격이 전혀 다른 두 종류로 나눠 보고, 왜 둘을 같은 DB에서 함께 하면 안 되는지 본다.

### 두 종류의 일

쇼핑몰 DB가 받는 쿼리를 보면 성격이 다른 두 무리가 있다. 아래는 두 무리의 대표 쿼리다(MySQL 문법).

```sql
-- OLTP: 주문 한 건 넣기, 그 주문 하나 보기
INSERT INTO orders (order_id, customer_id, order_date, amount)
VALUES (9001, 42, '2024-05-17', 35000);
SELECT * FROM orders WHERE order_id = 9001;

-- OLAP: 3년 치 매출을 지역별, 분기별로 묶기
SELECT c.region, YEAR(o.order_date) AS yr, QUARTER(o.order_date) AS qtr,
       SUM(o.amount) AS total
FROM orders o
JOIN customers c ON o.customer_id = c.customer_id
WHERE o.order_date >= '2022-01-01'
GROUP BY c.region, YEAR(o.order_date), QUARTER(o.order_date);
```

첫 번째 무리는 행 하나를 콕 집어 읽고 쓴다. 두 번째 무리는 몇 년 치 행 수백만 개를 훑어 합친다. 앞의 일을 OLTP(Online Transaction Processing, 온라인 트랜잭션 처리), 뒤의 일을 OLAP(Online Analytical Processing, 온라인 분석 처리)라고 한다.

### 비교

| 구분 | OLTP (Online Transaction Processing) | OLAP (Online Analytical Processing) |
|---|---|---|
| 목적 | 일상적인 트랜잭션 처리 | 대규모 데이터 분석 |
| 데이터 | 현재 운영 데이터 (최신 상태) | 이력 데이터 (수년치 축적) |
| 쿼리 유형 | 단순 INSERT/UPDATE/SELECT (소량 행) | 복잡한 집계, 조인, 집합 연산 (수백만 행) |
| 정규화 | 높음 (중복 최소화) | 낮음 (읽기 최적화, 반정규화) |
| 응답 시간 | 수 ms | 수 초 ~ 수 분 |
| 동시 사용자 | 수천 ~ 수만 명 | 수십 ~ 수백 명 |
| 예시 | 주문 처리, 결제, 재고 관리 | 매출 분석, 고객 행동 분석, 경영 리포트 |

표의 숫자는 감을 잡기 위한 대략적인 값이다. "OLTP는 짧고 많다, OLAP는 길고 적다"를 기억하면 된다.

반정규화(denormalization)는 읽기를 빠르게 하려고 일부러 중복을 허용하는 설계다([10장](/study/database/10-normalization)). 같은 뜻으로 역정규화, 비정규화라고도 한다. OLAP에서는 조인을 줄이는 것이 중복을 줄이는 것보다 중요해서 반정규화를 많이 쓴다.

### 왜 같은 DB로 둘 다 하면 안 되는가

OLAP 쿼리는 수백만 건 이상의 데이터를 스캔하며 CPU와 I/O를 대량 소비한다. 같은 DB에서 OLTP와 OLAP을 함께 실행하면 다음 문제가 발생한다.

- OLAP 쿼리가 테이블 락 또는 공유 락을 오래 유지해 OLTP 트랜잭션이 대기 상태에 빠짐
- OLAP의 풀 테이블 스캔이 버퍼 풀의 OLTP용 캐시 데이터를 밀어내 캐시 히트율 급락
- 실시간 서비스 응답 시간이 증가해 사용자 경험 저하

이 때문에 운영 DB(OLTP)와 분석 DB(OLAP/DW)를 분리하는 것이 일반적이다.

하나씩 풀어 보면 다음과 같다.

1. 자원 경쟁: DB 서버의 CPU, 디스크, 메모리는 한정돼 있다. 분석 쿼리 하나가 수백만 행을 읽는 동안 그 자원을 크게 차지하면, 같은 서버에서 도는 주문 쿼리들이 줄을 선다.
2. 락: 락의 영향은 DBMS와 설정에 따라 다르다. MyISAM처럼 테이블 락을 쓰는 엔진이나, 읽기에도 공유 락을 거는 높은 격리 수준에서는 오래 읽는 쿼리가 락을 쥐고 있는 동안 쓰기가 기다린다. MVCC(행의 옛 버전을 남겨 두고 읽기에 보여 주는 방식)를 쓰는 MySQL(InnoDB)과 PostgreSQL에서는 일반 SELECT가 행 락을 잡지 않는다([20장](/study/database/20-lock-mvcc)). 그래도 문제가 사라지지는 않는다. 오래 도는 쿼리는 테이블에 가벼운 락(MySQL의 메타데이터 락, PostgreSQL의 ACCESS SHARE 락)을 쥐고 있어서, 그동안 `ALTER TABLE`이 기다리고 그 뒤에 온 쿼리들까지 줄줄이 막힌다. 또 오래된 스냅샷을 붙잡고 있어서 InnoDB는 언두 로그를, PostgreSQL은 죽은 행(dead tuple)을 치우지 못한다([DB 성능 최적화 11장](/study/db-optimization/11-postgresql)).
3. 버퍼 풀 오염: 버퍼 풀은 자주 쓰는 페이지를 메모리에 올려 두는 캐시다([12장](/study/database/12-storage-structure)). 큰 테이블을 한 번 훑는 쿼리가 그 자리를 차지하면, 주문 쿼리가 쓰던 페이지가 밀려나 디스크를 다시 읽어야 한다. InnoDB는 이를 줄이려고 새로 읽은 페이지를 LRU 목록(가장 오래 안 쓴 페이지부터 내보내는 순서표)의 뒤쪽 37%(old 구간)에 먼저 넣고, 처음 읽은 뒤 1000ms가 지나서 다시 쓰일 때만 앞쪽으로 올린다(MySQL 8.4 기본값 `innodb_old_blocks_pct = 37`, `innodb_old_blocks_time = 1000`). 피해를 줄일 뿐, 디스크와 CPU를 나눠 쓰는 문제는 그대로다.
4. 설계가 다르다: 운영 DB는 쓰기를 안전하게 하려고 정규화돼 있어 분석하려면 조인이 많이 필요하다. 오래된 데이터는 지우거나 덮어써서 이력이 남지 않는 경우도 많다. 분석에는 반정규화된 구조와 수년 치 이력이 필요하다.

### 운영과 분석을 나누는 구조

그래서 보통 아래 그림처럼 나눈다.

![사용자는 운영 DB만 쓰고, 운영 DB의 데이터는 ETL이나 CDC로 데이터 웨어하우스에 옮겨져 분석가와 BI 대시보드가 쓰는 구조](/images/study-database/25-oltp-olap-split-light.png)
![사용자는 운영 DB만 쓰고, 운영 DB의 데이터는 ETL이나 CDC로 데이터 웨어하우스에 옮겨져 분석가와 BI 대시보드가 쓰는 구조](/images/study-database/25-oltp-olap-split-dark.png)

서비스는 운영 DB(OLTP)만 쓰고, 운영 DB의 데이터는 ETL이나 CDC(3절)로 데이터 웨어하우스에 옮겨진다. 분석가와 BI 도구(Business Intelligence, 대시보드와 리포트를 만드는 도구)는 데이터 웨어하우스만 쓴다. 분석 쿼리가 아무리 무거워도 주문 처리에는 영향이 없다.

작은 서비스는 처음부터 데이터 웨어하우스를 두기 부담스럽다. 그럴 때는 운영 DB의 읽기 레플리카([22장](/study/database/22-connection-partition-replication))에서 분석 쿼리를 돌리는 것으로 시작하기도 한다. 다만 레플리카의 구조는 여전히 OLTP용이고, 무거운 쿼리가 레플리카의 복제를 늦출 수 있다. PostgreSQL에서는 복제 반영과 충돌한 레플리카의 쿼리가 취소되기도 한다. 화면에 보여 줄 가벼운 통계만 필요하다면 운영 DB 안에 요약 테이블을 따로 두는 방법도 있다([DB 성능 최적화 6장 반정규화 실전](/study/db-optimization/06-denormalization)).

## 2. 데이터 웨어하우스 구조

이 절에서는 데이터 웨어하우스가 무엇이고, 그 안의 테이블을 어떤 모양(팩트와 디멘션, 스타 스키마)으로 짜는지 본다.

### 데이터 웨어하우스란

<strong>데이터 웨어하우스(Data Warehouse, DW)</strong>는 의사 결정을 돕는 분석을 위해 여러 운영 시스템의 데이터를 모아 정리해 둔 데이터베이스다. "데이터 창고"라는 이름 그대로, 주문 DB, 회원 DB, 상품 DB, 웹 로그에 흩어진 데이터를 한곳에 모은다. DW라는 개념을 정리한 빌 인먼(Bill Inmon)은 다음 네 가지 특징을 꼽았다.

| 특징 | 뜻 | 예 |
|---|---|---|
| 주제 지향(subject-oriented) | 업무 기능(주문 처리, 회원 가입)이 아니라 분석 주제(매출, 고객)별로 모은다 | 매출 분석용 테이블 |
| 통합(integrated) | 여러 시스템의 서로 다른 표기를 하나로 맞춘다 | 'M', '1', 'male'을 모두 '남성'으로 |
| 시계열(time-variant) | 시간에 따른 변화를 기록으로 남긴다 | 5년 치 월별 매출 |
| 비휘발(non-volatile) | 한번 적재한 데이터는 고치거나 지우지 않고 읽기만 한다 | 과거 매출을 덮어쓰지 않는다 |

비슷한 말도 함께 알아 두자.

- 데이터 마트(data mart): DW의 일부를 한 부서나 주제(예: 마케팅)용으로 떼어 낸 작은 DW.
- 데이터 레이크(data lake): 형식을 정리하지 않은 원본 데이터(로그 파일, JSON, 이미지 등)를 그대로 쌓아 두는 저장소. DW가 정리된 창고라면 데이터 레이크는 일단 다 넣어 두는 큰 호수다.

### 팩트 테이블과 디멘션 테이블

DW의 테이블은 크게 두 종류다. 영수증으로 비유하면 영수증의 한 줄(무엇을 몇 개, 얼마에 샀나)이 팩트이고, 영수증에 적힌 날짜, 상품 정보, 손님 정보가 디멘션이다.

<strong>팩트 테이블(Fact Table)</strong>은 분석 대상인 측정값(Measure)과 디멘션 테이블을 참조하는 FK의 집합이다. 행 수가 매우 많고 자주 집계된다.

<strong>디멘션 테이블(Dimension Table)</strong>은 팩트를 설명하는 속성(Attribute)과 계층(Hierarchy) 정보를 담는다. 팩트 테이블보다 행 수가 적고 잘 변하지 않는다.

```
팩트 테이블 예시 (sales_fact):
- sale_id (PK)
- date_id (FK → date_dim)
- product_id (FK → product_dim)
- customer_id (FK → customer_dim)
- quantity (측정값)
- amount (측정값)

디멘션 테이블 예시 (date_dim):
- date_id (PK)
- date, year, quarter, month, day_of_week
```

예시의 용어를 풀면 다음과 같다.

- 측정값(measure): 더하고 평균 내는 숫자다. quantity(수량)와 amount(금액)가 측정값이다.
- 계층(hierarchy): 디멘션 안의 크고 작은 단위의 관계다. date_dim의 연도 > 분기 > 월 > 일, 지역의 시·도 > 시·군·구가 계층이다. 4절의 Roll-up과 Drill-down이 이 계층을 타고 오르내린다.
- date_dim을 따로 두는 이유: 날짜에서 연도, 분기, 요일을 매번 함수로 계산하지 않고, 미리 계산해 둔 컬럼으로 바로 묶기 위해서다. 공휴일 여부처럼 날짜만으로는 계산할 수 없는 속성도 넣어 둘 수 있다.

팩트 테이블을 설계할 때 가장 먼저 정하는 것은 그레인(grain), 즉 "팩트 한 행이 무엇 하나를 뜻하는가"다. 이 예에서 sales_fact 한 행은 "판매 한 건"이다. 그레인을 "하루 상품별 합계"로 잡으면 행 수는 줄지만, 판매 한 건 단위의 분석은 할 수 없게 된다.

::: info 디멘션 값이 바뀌면
고객이 서울에서 부산으로 이사하면 customer_dim의 region을 어떻게 할까? 덮어쓰면 과거 매출까지 부산 매출로 집계된다. 그래서 옛 행은 남기고 유효 기간을 적은 새 행을 추가하는 방법을 쓰기도 한다. 이렇게 천천히 바뀌는 디멘션을 다루는 방법을 SCD(Slowly Changing Dimension)라고 하고, 덮어쓰기를 Type 1, 새 행 추가를 Type 2라고 부른다.
:::

### Star 스키마

팩트 테이블이 중심에 있고 디멘션 테이블이 방사형으로 연결된 구조이다. 쿼리가 단순하고 직관적이며 조인 횟수가 적어 분석 성능이 좋다.

![가운데 SALES_FACT가 date_id, product_id, customer_id로 DATE_DIM, PRODUCT_DIM, CUSTOMER_DIM을 가리키는 스타 스키마](/images/study-database/25-star-schema-light.png)
![가운데 SALES_FACT가 date_id, product_id, customer_id로 DATE_DIM, PRODUCT_DIM, CUSTOMER_DIM을 가리키는 스타 스키마](/images/study-database/25-star-schema-dark.png)

모양이 별(star)을 닮아 스타 스키마라고 부른다. 가운데의 SALES_FACT가 바깥의 세 디멘션을 FK로 가리킨다. 선 끝의 N과 1은 "디멘션 행 하나에 팩트 행 여러 개"라는 뜻이다. 디멘션끼리는 연결되지 않으므로, 어떤 분석이든 "팩트에서 필요한 디멘션으로 한 번씩 조인"하면 된다.

### 스타 스키마로 매출 묶어 보기

작은 예제로 확인해 보자. 디멘션 세 개와 판매 다섯 건이다. 금액 단위는 만 원이다. 테이블을 만드는 SQL은 접어 두었다.

::: details 예제 테이블을 만드는 SQL (SQLite, MySQL, PostgreSQL 공통)
```sql
CREATE TABLE date_dim (
    date_id     INT PRIMARY KEY,      -- 20240110처럼 날짜를 숫자로 쓴 키
    full_date   DATE,
    year        INT,
    quarter     INT,
    month       INT,
    day_of_week VARCHAR(10)
);

CREATE TABLE product_dim (
    product_id   INT PRIMARY KEY,
    product_name VARCHAR(50),
    category     VARCHAR(20),
    brand        VARCHAR(20),
    unit_price   DECIMAL(10, 2)       -- 단위: 만 원
);

CREATE TABLE customer_dim (
    customer_id   INT PRIMARY KEY,
    customer_name VARCHAR(50),
    region        VARCHAR(20),
    grade         VARCHAR(10)
);

CREATE TABLE sales_fact (
    sale_id     INT PRIMARY KEY,
    date_id     INT,
    product_id  INT,
    customer_id INT,
    quantity    INT,                  -- 측정값
    amount      DECIMAL(12, 2),       -- 측정값(만 원)
    FOREIGN KEY (date_id)     REFERENCES date_dim (date_id),
    FOREIGN KEY (product_id)  REFERENCES product_dim (product_id),
    FOREIGN KEY (customer_id) REFERENCES customer_dim (customer_id)
);

INSERT INTO date_dim VALUES
    (20240110, '2024-01-10', 2024, 1, 1, '수'),
    (20240205, '2024-02-05', 2024, 1, 2, '월'),
    (20240312, '2024-03-12', 2024, 1, 3, '화'),
    (20240408, '2024-04-08', 2024, 2, 4, '월'),
    (20240517, '2024-05-17', 2024, 2, 5, '금');

INSERT INTO product_dim VALUES
    (1, '노트북', '전자제품', '한빛', 30),
    (2, '이어폰', '전자제품', '소리', 10),
    (3, '티셔츠', '의류',     '무명', 2);

INSERT INTO customer_dim VALUES
    (101, '김하늘', '서울', 'VIP'),
    (102, '이바다', '부산', '일반'),
    (103, '박산',   '서울', '일반');

INSERT INTO sales_fact VALUES
    (1, 20240110, 1, 101,  2, 60),
    (2, 20240205, 3, 103, 20, 40),
    (3, 20240312, 2, 102,  8, 80),
    (4, 20240408, 1, 101,  3, 90),
    (5, 20240517, 2, 103,  6, 60);
```
:::

date_dim

| date_id | full_date | year | quarter | month | day_of_week |
|---|---|---|---|---|---|
| 20240110 | 2024-01-10 | 2024 | 1 | 1 | 수 |
| 20240205 | 2024-02-05 | 2024 | 1 | 2 | 월 |
| 20240312 | 2024-03-12 | 2024 | 1 | 3 | 화 |
| 20240408 | 2024-04-08 | 2024 | 2 | 4 | 월 |
| 20240517 | 2024-05-17 | 2024 | 2 | 5 | 금 |

product_dim

| product_id | product_name | category | brand | unit_price |
|---|---|---|---|---|
| 1 | 노트북 | 전자제품 | 한빛 | 30 |
| 2 | 이어폰 | 전자제품 | 소리 | 10 |
| 3 | 티셔츠 | 의류 | 무명 | 2 |

customer_dim

| customer_id | customer_name | region | grade |
|---|---|---|---|
| 101 | 김하늘 | 서울 | VIP |
| 102 | 이바다 | 부산 | 일반 |
| 103 | 박산 | 서울 | 일반 |

sales_fact

| sale_id | date_id | product_id | customer_id | quantity | amount |
|---|---|---|---|---|---|
| 1 | 20240110 | 1 | 101 | 2 | 60 |
| 2 | 20240205 | 3 | 103 | 20 | 40 |
| 3 | 20240312 | 2 | 102 | 8 | 80 |
| 4 | 20240408 | 1 | 101 | 3 | 90 |
| 5 | 20240517 | 2 | 103 | 6 | 60 |

팩트 테이블에는 숫자(키와 측정값)만 있다. "언제, 무엇을, 누가"의 뜻은 디멘션을 조인해야 알 수 있다. 이제 2024년 분기별, 고객 지역별, 상품 분류별 매출을 구한다. 팩트에서 출발해 디멘션 세 개를 한 번씩 조인하고, 디멘션의 속성으로 묶어 측정값을 더한다.

```sql
SELECT d.year, d.quarter, c.region, p.category,
       SUM(f.amount) AS total_amount
FROM sales_fact f
JOIN date_dim d     ON f.date_id = d.date_id
JOIN product_dim p  ON f.product_id = p.product_id
JOIN customer_dim c ON f.customer_id = c.customer_id
GROUP BY d.year, d.quarter, c.region, p.category
ORDER BY d.year, d.quarter, c.region, p.category;
```

결과(SQLite 3.43에서 실행):

| year | quarter | region | category | total_amount |
|---|---|---|---|---|
| 2024 | 1 | 부산 | 전자제품 | 80 |
| 2024 | 1 | 서울 | 의류 | 40 |
| 2024 | 1 | 서울 | 전자제품 | 60 |
| 2024 | 2 | 서울 | 전자제품 | 150 |

PostgreSQL 18에서도 같은 행이 같은 순서로 나온다. 다만 amount가 DECIMAL(12, 2)라서 80.00처럼 소수 둘째 자리까지 보인다.

줄 단위로 읽으면 다음과 같다.

- `FROM sales_fact f`: 출발점은 팩트 테이블이다.
- `JOIN ... ON f.date_id = d.date_id` 세 줄: 팩트의 FK로 디멘션을 하나씩 붙인다. 스타 스키마에서는 조인이 늘 "팩트와 디멘션 하나" 사이에서만 일어난다.
- `GROUP BY d.year, d.quarter, c.region, p.category`: 디멘션의 속성으로 묶는다.
- `SUM(f.amount)`: 측정값을 더한다.

마지막 행의 150은 판매 4번(90)과 5번(60)을 더한 값이다. 4번은 고객 101, 5번은 고객 103의 구매인데, 두 고객 모두 region이 서울이라 한 묶음이 되었다.

### Snowflake 스키마

Star 스키마에서 디멘션 테이블을 추가로 정규화한 구조이다. 예를 들어 `product_dim`의 `category`를 별도 `category_dim`으로 분리한다. 데이터 중복은 줄어들지만 조인이 많아져 쿼리가 복잡해진다.

![PRODUCT_DIM의 분류를 CATEGORY_DIM으로 떼어 내 디멘션이 한 단계 더 뻗은 스노플레이크 스키마](/images/study-database/25-snowflake-schema-light.png)
![PRODUCT_DIM의 분류를 CATEGORY_DIM으로 떼어 내 디멘션이 한 단계 더 뻗은 스노플레이크 스키마](/images/study-database/25-snowflake-schema-dark.png)

디멘션이 가지를 치며 뻗은 모양이 눈송이(snowflake)를 닮아 붙은 이름이다. 앞 예제를 스노플레이크로 바꾸면 product_dim의 category 컬럼 자리에 category_id(FK)가 들어가고, 분류 이름은 category_dim에 한 번만 저장된다. 같은 결과를 얻으려면 조인이 하나 는다.

```sql
SELECT d.year, d.quarter, c.region, cat.category_name AS category,
       SUM(f.amount) AS total_amount
FROM sales_fact f
JOIN date_dim d       ON f.date_id = d.date_id
JOIN product_dim p    ON f.product_id = p.product_id
JOIN category_dim cat ON p.category_id = cat.category_id   -- 한 번 더 조인
JOIN customer_dim c   ON f.customer_id = c.customer_id
GROUP BY d.year, d.quarter, c.region, cat.category_name
ORDER BY d.year, d.quarter, c.region, cat.category_name;
```

category_dim에 (10, '전자제품'), (20, '의류') 두 행을 두고 product_dim이 category_id로 가리키게 바꿔 실행하면(SQLite, PostgreSQL), 결과는 스타 스키마 때와 같은 네 행이다.

| 비교 | Star 스키마 | Snowflake 스키마 |
|---|---|---|
| 정규화 수준 | 낮음 (디멘션 반정규화) | 높음 (디멘션 정규화) |
| 쿼리 복잡도 | 낮음 | 높음 (다단계 조인) |
| 저장 공간 | 많이 사용 | 절약 |
| 쿼리 성능 | 빠름 | 상대적으로 느림 |

실무에서는 대부분 Star 스키마를 선호한다.

이유는 크기 차이에 있다. 디멘션 테이블은 팩트 테이블보다 훨씬 작다. 상품이 1만 개라면 분류 이름 '전자제품'(UTF-8로 12바이트)이 1만 번 중복돼도 120KB쯤이다. 반면 팩트 테이블은 수억 행이 흔하다. 디멘션을 정규화해 아끼는 공간보다, 쿼리마다 조인이 하나씩 느는 비용이 더 크다. 분석가가 쿼리를 쓰기도 스타 스키마가 쉽다.

## 3. ETL (Extract-Transform-Load)

이 절에서는 운영 DB의 데이터를 데이터 웨어하우스로 옮기는 과정인 ETL과, 순서를 바꾼 ELT, 변경분만 옮기는 CDC를 본다.

### ETL 개념

<strong>ETL</strong>은 운영 시스템(OLTP DB, 로그, 외부 API 등)에서 데이터를 추출하고, 분석에 적합한 형태로 변환하며, 데이터 웨어하우스에 적재하는 과정이다.

<strong>Extract (추출)</strong>: 소스 시스템에서 데이터를 읽는다. 전체 추출(Full Extract) 또는 변경분만 추출(Incremental Extract)을 사용한다.

<strong>Transform (변환)</strong>: 데이터를 정제, 통합, 집계한다. 중복 제거, 결측값 처리, 코드 변환(예: 'M' → '남성'), 여러 소스 통합, 집계 계산 등이 포함된다.

<strong>Load (적재)</strong>: 변환된 데이터를 DW에 저장한다. 전체 교체(Full Load) 또는 증분 추가(Incremental Load) 방식이 있다.

예를 들어 매일 새벽에 도는 ETL 작업은 다음 일을 한다.

1. 추출: 주문 DB에서 어제 주문을, 회원 DB에서 회원 정보를, 상품 DB에서 상품 정보를 읽는다.
2. 변환: 시스템마다 다른 성별 표기를 '남성'/'여성'으로 맞추고, 비어 있는 값을 채우거나 걸러 낸다. 주문 날짜는 date_dim의 date_id(20240110 형태)로 바꾼다.
3. 적재: 변환한 행을 sales_fact에 추가하고, 새 상품이 있으면 product_dim에 넣는다.

### 변환 단계 예제: 표기 맞추기

변환이 실제로 무슨 일인지 작은 예로 보자. 웹 회원 DB는 성별을 'M'/'F'로, 앱 회원 DB는 '1'/'2'로 적는다. 지역도 '서울특별시'와 '서울'이 섞여 있고, 비어 있는 값도 있다. 두 시스템에서 추출한 행을 임시 테이블(staging_customers)에 모았다.

| source | customer_id | gender | region |
|---|---|---|---|
| web | 101 | M | 서울특별시 |
| web | 102 | F | 부산광역시 |
| app | 103 | 1 | 서울 |
| app | 104 | 2 | NULL |

표기를 하나로 맞추는 변환 SQL이다.

```sql
SELECT customer_id,
       CASE gender WHEN 'M' THEN '남성' WHEN '1' THEN '남성'
                   WHEN 'F' THEN '여성' WHEN '2' THEN '여성' END AS gender,
       CASE WHEN region LIKE '서울%' THEN '서울'
            WHEN region LIKE '부산%' THEN '부산'
            ELSE '미상' END AS region
FROM staging_customers;
```

결과(SQLite 3.43, MySQL 8.4, PostgreSQL 18에서 같은 결과):

| customer_id | gender | region |
|---|---|---|
| 101 | 남성 | 서울 |
| 102 | 여성 | 부산 |
| 103 | 남성 | 서울 |
| 104 | 여성 | 미상 |

- 첫 번째 CASE: 두 시스템의 성별 코드를 한 가지 표기로 통합한다(코드 변환).
- 두 번째 CASE: '서울특별시'와 '서울'을 같은 값으로 맞춘다. region이 NULL이면 `LIKE` 비교가 참이 되지 않아 ELSE로 가서 '미상'이 된다(결측값 처리).

### ETL 파이프라인

여러 소스에서 추출한 데이터가 변환을 거쳐 DW의 팩트와 디멘션으로 들어가는 흐름이다.

![주문 DB, 고객 DB, 상품 DB에서 Extract, Transform, Load를 거쳐 데이터 웨어하우스의 팩트 테이블과 디멘션 테이블로 들어가는 ETL 파이프라인](/images/study-database/25-etl-pipeline-light.png)
![주문 DB, 고객 DB, 상품 DB에서 Extract, Transform, Load를 거쳐 데이터 웨어하우스의 팩트 테이블과 디멘션 테이블로 들어가는 ETL 파이프라인](/images/study-database/25-etl-pipeline-dark.png)

### ETL과 ELT

ETL은 변환(T)을 DW에 넣기 전에, DW 밖의 별도 서버나 ETL 도구에서 한다. <strong>ELT(Extract-Load-Transform)</strong>는 순서를 바꿔, 원본을 먼저 DW에 그대로 적재하고 변환은 DW 안에서 SQL로 한다.

![ETL은 별도 서버에서 변환한 뒤 정제된 데이터만 적재하고, ELT는 원본 테이블을 먼저 적재한 뒤 DW 안에서 SQL로 정제된 테이블을 만든다](/images/study-database/25-etl-vs-elt-light.png)
![ETL은 별도 서버에서 변환한 뒤 정제된 데이터만 적재하고, ELT는 원본 테이블을 먼저 적재한 뒤 DW 안에서 SQL로 정제된 테이블을 만든다](/images/study-database/25-etl-vs-elt-dark.png)

| 구분 | ETL | ELT |
|---|---|---|
| 순서 | 추출 → 변환 → 적재 | 추출 → 적재 → 변환 |
| 변환하는 곳 | DW 밖의 별도 서버나 ETL 도구 | DW 안(SQL) |
| DW에 들어가는 것 | 정제된 데이터만 | 원본과 정제된 데이터 모두 |
| 장점 | DW가 깔끔하다. 개인정보를 적재 전에 가리거나 뺄 수 있다 | 적재가 빠르다. 원본이 남아 변환 규칙이 바뀌면 DW 안에서 다시 만들 수 있다 |
| 단점 | 변환 규칙이 바뀌면 소스에서 다시 추출해야 한다. 변환 서버가 병목이 되기 쉽다 | DW의 저장·계산 비용이 늘고, 원본의 민감 정보까지 DW에 들어가므로 접근 관리가 필요하다 |
| 잘 맞는 곳 | 계산 자원이 한정된 DW, 규제가 엄격한 데이터 | BigQuery, Snowflake, Redshift 같은 클라우드 DW |

클라우드 DW가 퍼지면서 저장은 싸고 계산은 필요할 때 늘릴 수 있게 되었다. 그래서 "일단 다 넣고 DW 안에서 고치는" ELT가 널리 쓰인다. dbt는 DW 안에서 SQL로 변환(T)을 정의하고 실행하는 대표 도구다.

### CDC (Change Data Capture)

<strong>CDC</strong>는 소스 DB의 변경 사항(INSERT, UPDATE, DELETE)만 실시간 또는 주기적으로 감지해 ETL에 활용하는 기법이다. 전체 테이블을 매번 읽지 않으므로 소스 시스템 부하가 낮고 지연 시간이 짧다.

MySQL에서는 바이너리 로그(binlog)를 활용한 CDC가 일반적이다. Debezium 같은 오픈소스 툴이 binlog를 읽어 Kafka로 변경 이벤트를 스트리밍한다.

```
[MySQL binlog] → [Debezium] → [Kafka] → [ETL 소비자] → [DW]
```

흐름에 나오는 것들을 풀면 다음과 같다.

- 바이너리 로그(binlog): MySQL이 데이터 변경을 순서대로 적어 두는 로그다. 원래는 레플리카로 보내 복제([22장](/study/database/22-connection-partition-replication))하려고 남기는 로그인데, CDC 도구는 자기가 레플리카인 것처럼 이 로그를 받아 읽는다.
- Debezium: binlog를 읽어 "주문 9001이 INSERT됨, 값은 ..." 같은 변경 이벤트로 바꿔 주는 오픈소스 CDC 도구다. Kafka Connect 위에서 돈다.
- Kafka: 이벤트를 순서대로 쌓아 두고 여러 소비자가 나눠 읽게 해 주는 메시지 스트리밍 플랫폼이다. DW 적재기, 검색 엔진, 캐시 갱신기가 같은 변경 이벤트를 각자 읽을 수 있다.

Debezium의 MySQL 커넥터는 binlog 형식이 ROW(바뀐 행의 값을 통째로 기록)이고 `binlog_row_image`가 FULL(바뀌기 전과 후의 모든 컬럼을 기록)이어야 한다. MySQL 8.4는 기본값이 이미 그렇다. 검증용 MySQL 8.4.13에서 `log_bin = 1`, `binlog_format = ROW`, `binlog_row_image = FULL`을 확인했다. `binlog_format`은 8.4에서 사용 중단 예고 상태라, 값을 바꾸려 하면 경고가 나온다.

PostgreSQL에서는 WAL(Write-Ahead Log, 변경을 데이터 파일보다 먼저 적어 두는 로그)을 논리 디코딩(logical decoding)으로 읽는다. 이를 위해 `wal_level`을 기본값 replica에서 logical로 바꾸고 서버를 재시작해야 한다(검증용 PostgreSQL 18.6의 기본값은 replica).

CDC를 다른 추출 방식과 비교하면 다음과 같다.

| 방식 | 동작 | 약점 |
|---|---|---|
| 전체 추출 | 매번 테이블 전체를 읽는다 | 느리고 소스 DB 부하가 크다 |
| 타임스탬프 증분 추출 | `WHERE updated_at > 마지막 실행 시각`으로 바뀐 행만 읽는다 | DELETE로 지운 행을 알 수 없다. updated_at을 갱신하지 않은 변경을 놓친다. 두 실행 사이에 여러 번 바뀐 행은 마지막 값만 보인다 |
| 로그 기반 CDC | DB의 변경 로그(binlog, WAL)를 읽는다 | Kafka 같은 추가 구성과 운영이 필요하다. 로그가 지워지기 전에 읽어야 한다 |

## 4. OLAP 연산

OLAP에서는 다차원 데이터 큐브를 다양한 각도로 분석하는 연산을 사용한다. 온라인 쇼핑몰의 매출 데이터(상품, 지역, 시간 차원)를 예로 든다.

### 데이터 큐브

상품, 지역, 시간을 세 축으로 하는 정육면체를 떠올린다. 작은 칸 하나는 "어떤 상품이, 어느 지역에서, 어느 분기에 팔린 금액"이다. 축이 셋보다 많아도 같은 방식으로 생각하며, 모두 큐브(cube)라고 부른다. OLAP 연산은 이 큐브를 접고, 펼치고, 자르고, 돌려 보는 동작이다.

![상품, 지역, 시간 축의 큐브와 시간을 한 분기로 고정한 Slice, 세 차원에서 두 칸씩 잘라 낸 Dice](/images/study-database/25-olap-cube-light.png)
![상품, 지역, 시간 축의 큐브와 시간을 한 분기로 고정한 Slice, 세 차원에서 두 칸씩 잘라 낸 Dice](/images/study-database/25-olap-cube-dark.png)

### 예제 데이터

이 절의 SQL은 옛 예제를 따라 MySQL 문법(`YEAR()`, `MONTH()`)으로 쓰고, 결과는 MySQL 8.4에서 실행해 얻었다. 표준 SQL만 쓰는 Slice, Dice, Pivot은 SQLite 3.43에서도 같은 값이 나오는 것을 확인했다.

::: warning 이 절의 sales_fact는 넓힌 버전이다
2절의 sales_fact는 FK만 가진 스타 스키마의 팩트 테이블이었다. 이 절은 조인을 빼고 연산 자체에 집중하려고, 디멘션의 속성(판매일, 연도, 분기, 분류, 지역)을 팩트 행에 미리 붙여 둔 넓은 테이블을 같은 이름 sales_fact로 쓴다. 2절의 테이블에 디멘션을 조인해 둔 결과라고 생각하면 된다. 실무에서도 분석을 빠르게 하려고 이렇게 미리 조인해 둔 넓은 테이블(One Big Table)을 따로 만들기도 한다.
:::

::: details 예제 테이블을 만드는 SQL (MySQL, SQLite 공통)
```sql
CREATE TABLE sales_fact (
    sale_id    INT PRIMARY KEY,
    sale_date  DATE,
    year       INT,
    quarter    INT,
    product_id INT,
    category   VARCHAR(20),
    region     VARCHAR(20),
    amount     INT              -- 단위: 만 원
);

INSERT INTO sales_fact VALUES
    ( 1, '2023-11-15', 2023, 4, 1, '전자제품', '서울',  60),
    ( 2, '2023-12-20', 2023, 4, 3, '의류',     '부산',  30),
    ( 3, '2024-01-10', 2024, 1, 1, '전자제품', '서울',  60),
    ( 4, '2024-02-05', 2024, 1, 3, '의류',     '서울',  40),
    ( 5, '2024-03-12', 2024, 1, 2, '전자제품', '부산',  80),
    ( 6, '2024-03-25', 2024, 1, 2, '전자제품', '대구',  50),
    ( 7, '2024-04-08', 2024, 2, 1, '전자제품', '서울',  90),
    ( 8, '2024-05-17', 2024, 2, 2, '전자제품', '서울',  60),
    ( 9, '2024-06-02', 2024, 2, 3, '의류',     '부산',  90),
    (10, '2024-08-21', 2024, 3, 2, '전자제품', '부산',  70),
    (11, '2024-09-30', 2024, 3, 1, '전자제품', '서울', 120),
    (12, '2024-11-11', 2024, 4, 1, '전자제품', '서울', 150);
```
:::

| sale_id | sale_date | year | quarter | product_id | category | region | amount |
|---|---|---|---|---|---|---|---|
| 1 | 2023-11-15 | 2023 | 4 | 1 | 전자제품 | 서울 | 60 |
| 2 | 2023-12-20 | 2023 | 4 | 3 | 의류 | 부산 | 30 |
| 3 | 2024-01-10 | 2024 | 1 | 1 | 전자제품 | 서울 | 60 |
| 4 | 2024-02-05 | 2024 | 1 | 3 | 의류 | 서울 | 40 |
| 5 | 2024-03-12 | 2024 | 1 | 2 | 전자제품 | 부산 | 80 |
| 6 | 2024-03-25 | 2024 | 1 | 2 | 전자제품 | 대구 | 50 |
| 7 | 2024-04-08 | 2024 | 2 | 1 | 전자제품 | 서울 | 90 |
| 8 | 2024-05-17 | 2024 | 2 | 2 | 전자제품 | 서울 | 60 |
| 9 | 2024-06-02 | 2024 | 2 | 3 | 의류 | 부산 | 90 |
| 10 | 2024-08-21 | 2024 | 3 | 2 | 전자제품 | 부산 | 70 |
| 11 | 2024-09-30 | 2024 | 3 | 1 | 전자제품 | 서울 | 120 |
| 12 | 2024-11-11 | 2024 | 4 | 1 | 전자제품 | 서울 | 150 |

product_id 1은 노트북, 2는 이어폰, 3은 티셔츠다(2절의 product_dim과 같다).

### Roll-up (합산/상위 집계)

데이터를 상위 계층으로 집계한다. 세부 수준에서 요약 수준으로 올라간다.

```
일별 매출 → 월별 매출 → 분기별 매출 → 연별 매출
도시별 매출 → 지역별 매출 → 전국 매출
```

판매 한 건(일 단위)을 월 단위로 묶어 올라가 보자.

```sql
-- 일별 → 월별 Roll-up
SELECT YEAR(sale_date), MONTH(sale_date), SUM(amount)
FROM sales_fact
GROUP BY YEAR(sale_date), MONTH(sale_date);
```

결과(MySQL 8.4):

| YEAR(sale_date) | MONTH(sale_date) | SUM(amount) |
|---|---|---|
| 2023 | 11 | 60 |
| 2023 | 12 | 30 |
| 2024 | 1 | 60 |
| 2024 | 2 | 40 |
| 2024 | 3 | 130 |
| 2024 | 4 | 90 |
| 2024 | 5 | 60 |
| 2024 | 6 | 90 |
| 2024 | 8 | 70 |
| 2024 | 9 | 120 |
| 2024 | 11 | 150 |

판매 12건이 11개 달로 줄었다. 2024년 3월이 130인 것은 3월 12일 부산(80)과 3월 25일 대구(50)가 한 달로 합쳐졌기 때문이다. 한 단계 더 올라가 연 단위로 묶으면 두 행만 남는다.

```sql
SELECT year, SUM(amount) AS total
FROM sales_fact
GROUP BY year
ORDER BY year;
```

| year | total |
|---|---|
| 2023 | 90 |
| 2024 | 810 |

Roll-up은 SQL에서 GROUP BY에 쓰는 단위를 더 크게 바꾸는 것이다.

### Drill-down (하위 상세)

Roll-up의 반대. 상위 집계에서 세부 데이터로 내려간다.

```
연별 매출 → 분기별 → 월별 → 일별
전국 매출 → 지역별 → 도시별 → 구별
```

2024년 매출이 810이라는 것을 보고 "어느 분기가 많았지?"가 궁금해지면 분기 단위로 내려간다.

```sql
-- 연별 → 분기별 Drill-down
SELECT year, quarter, SUM(amount) AS total
FROM sales_fact
WHERE year = 2024
GROUP BY year, quarter
ORDER BY year, quarter;
```

| year | quarter | total |
|---|---|---|
| 2024 | 1 | 230 |
| 2024 | 2 | 240 |
| 2024 | 3 | 190 |
| 2024 | 4 | 150 |

1분기를 더 자세히 보려면 월 단위로 한 번 더 내려간다.

```sql
-- 2024년 1분기를 월별로 Drill-down
SELECT MONTH(sale_date) AS month, SUM(amount) AS total
FROM sales_fact
WHERE year = 2024 AND quarter = 1
GROUP BY MONTH(sale_date)
ORDER BY month;
```

| month | total |
|---|---|
| 1 | 60 |
| 2 | 40 |
| 3 | 130 |

Drill-down을 하려면 그만큼 자세한 데이터가 DW에 있어야 한다. 처음부터 월별 합계만 적재했다면 일 단위로는 내려갈 수 없다. 2절에서 본 그레인을 작게 잡는 이유다.

### Slice (한 차원 고정)

여러 차원 중 하나의 차원을 특정 값으로 고정해 2차원 단면을 추출한다.

```
전체 매출 데이터(상품 x 지역 x 시간) 중
시간 차원 = "2024년 1분기"로 고정
→ 2024년 1분기의 상품 x 지역 매출표
```

```sql
SELECT product_id, region, SUM(amount)
FROM sales_fact
WHERE year = 2024 AND quarter = 1
GROUP BY product_id, region;
```

결과(MySQL 8.4):

| product_id | region | SUM(amount) |
|---|---|---|
| 1 | 서울 | 60 |
| 3 | 서울 | 40 |
| 2 | 부산 | 80 |
| 2 | 대구 | 50 |

시간 차원을 2024년 1분기 하나로 고정하자, 남은 두 차원(상품 × 지역)만으로 된 표가 나왔다. 큐브를 빵 썰듯 한 장 잘라 낸 것이다.

이 SQL에는 ORDER BY가 없어서 행 순서가 정해져 있지 않다. 같은 SQL을 SQLite에서 돌리면 (1, 서울), (2, 대구), (2, 부산), (3, 서울) 순서로 나온다. 순서가 중요하면 ORDER BY를 붙인다.

### Dice (여러 차원 조건)

Slice가 하나의 차원을 고정하는 반면, Dice는 여러 차원에 조건을 적용해 더 작은 하위 큐브를 추출한다.

```
상품 = "전자제품"
지역 = "서울, 부산"
시간 = "2024년 1~3분기"
→ 위 세 조건을 모두 만족하는 데이터
```

```sql
SELECT product_id, region, quarter, SUM(amount)
FROM sales_fact
WHERE category = '전자제품'
  AND region IN ('서울', '부산')
  AND year = 2024 AND quarter IN (1, 2, 3)
GROUP BY product_id, region, quarter;
```

결과(MySQL 8.4):

| product_id | region | quarter | SUM(amount) |
|---|---|---|---|
| 1 | 서울 | 1 | 60 |
| 2 | 부산 | 1 | 80 |
| 1 | 서울 | 2 | 90 |
| 2 | 서울 | 2 | 60 |
| 2 | 부산 | 3 | 70 |
| 1 | 서울 | 3 | 120 |

12건 중 6건만 남았다. 빠진 행을 보면 조건이 하나씩 걸러 냈다는 것을 알 수 있다.

- 4번(서울 의류)과 9번(부산 의류): 상품이 전자제품이 아니다.
- 6번(대구 이어폰): 지역이 서울이나 부산이 아니다.
- 12번(서울 노트북, 4분기): 시간이 1~3분기가 아니다.
- 1번과 2번: 2023년이다.

### Pivot (축 회전)

행과 열의 축을 바꿔 데이터를 재배치한다. 행으로 나열된 데이터를 열로 펼치거나 그 반대를 수행해 가독성 높은 크로스탭 형태로 만든다.

```
Pivot 전:
region  | quarter | amount
서울    | Q1      | 100
서울    | Q2      | 150
부산    | Q1      | 80
부산    | Q2      | 90

Pivot 후:
region  | Q1  | Q2
서울    | 100 | 150
부산    | 80  | 90
```

크로스탭(cross tab)은 한 차원을 행에, 다른 차원을 열에 놓고 칸마다 값을 채운 표다. 엑셀의 피벗 테이블과 같은 모양이다.

```sql
-- MySQL에서 CASE WHEN으로 Pivot 구현
SELECT region,
    SUM(CASE WHEN quarter = 1 THEN amount ELSE 0 END) AS Q1,
    SUM(CASE WHEN quarter = 2 THEN amount ELSE 0 END) AS Q2,
    SUM(CASE WHEN quarter = 3 THEN amount ELSE 0 END) AS Q3,
    SUM(CASE WHEN quarter = 4 THEN amount ELSE 0 END) AS Q4
FROM sales_fact
WHERE year = 2024
GROUP BY region;
```

결과(MySQL 8.4):

| region | Q1 | Q2 | Q3 | Q4 |
|---|---|---|---|---|
| 서울 | 100 | 150 | 120 | 150 |
| 부산 | 80 | 90 | 70 | 0 |
| 대구 | 50 | 0 | 0 | 0 |

위 Pivot 전/후 예시의 숫자(서울 Q1 100, Q2 150, 부산 Q1 80, Q2 90)와 같다. 줄 단위로 읽으면 다음과 같다.

- `SUM(CASE WHEN quarter = 1 THEN amount ELSE 0 END) AS Q1`: 1분기 행이면 금액을, 아니면 0을 더한다. 그래서 지역마다 1분기 금액만 합친 Q1 컬럼이 생긴다. 분기마다 한 줄씩 쓰면 행으로 나열돼 있던 분기가 열로 펼쳐진다.
- `ELSE 0`: 판매가 없는 칸(부산 4분기)이 NULL이 아니라 0이 된다.
- 이 SQL은 표준 SQL이라 PostgreSQL과 SQLite에서도 돈다. SQLite에서는 대구, 부산, 서울 순으로 나온다. SQL Server와 Oracle은 `PIVOT` 전용 문법도 제공한다.

### ROLLUP으로 소계와 총계 한 번에 구하기 (심화)

::: info 처음 읽는다면
이 절은 Roll-up의 여러 단계를 SQL 한 번으로 구하는 문법이다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

Roll-up의 단계마다 쿼리를 따로 돌리는 대신, SQL의 `ROLLUP`으로 분기별 합계, 연도별 소계, 전체 합계를 한 번에 구할 수 있다.

```sql
-- MySQL 8.4 (PostgreSQL은 GROUP BY ROLLUP (year, quarter))
SELECT year, quarter, SUM(amount) AS total
FROM sales_fact
GROUP BY year, quarter WITH ROLLUP;
```

결과(MySQL 8.4):

| year | quarter | total |
|---|---|---|
| 2023 | 4 | 90 |
| 2023 | NULL | 90 |
| 2024 | 1 | 230 |
| 2024 | 2 | 240 |
| 2024 | 3 | 190 |
| 2024 | 4 | 150 |
| 2024 | NULL | 810 |
| NULL | NULL | 900 |

quarter가 NULL인 행은 그 연도의 소계, 둘 다 NULL인 행은 전체 합계다. 원래 데이터에 있던 NULL과 구분하려면 `GROUPING(quarter)` 함수를 쓴다. 소계 행이면 1, 아니면 0을 돌려준다.

DBMS마다 지원 범위가 다르다.

| DBMS | ROLLUP | CUBE, GROUPING SETS |
|---|---|---|
| MySQL 8.4 | `WITH ROLLUP`, `GROUP BY ROLLUP (...)` 둘 다 된다 | 일반 테이블에서는 안 된다(CUBE는 HeatWave 같은 보조 엔진이 없으면 ERROR 3889) |
| PostgreSQL 18 | `GROUP BY ROLLUP (...)` | 된다 |
| SQLite 3.43 | 안 된다 | 안 된다 |

`CUBE`는 모든 차원 조합의 소계를 만든다. 위 예에 `GROUP BY CUBE (year, quarter)`를 쓰면(PostgreSQL 18) ROLLUP의 8행에 "연도와 상관없는 분기별 합계" 4행이 더해져 12행이 나온다.

### OLAP 연산 요약

![3차원 데이터 큐브에 Roll-up, Drill-down, Slice, Dice, Pivot을 적용하는 OLAP 연산 요약](/images/study-database/25-olap-operations-light.png)
![3차원 데이터 큐브에 Roll-up, Drill-down, Slice, Dice, Pivot을 적용하는 OLAP 연산 요약](/images/study-database/25-olap-operations-dark.png)

| 연산 | 하는 일 | SQL로는 | 이 절의 예 |
|---|---|---|---|
| Roll-up | 더 큰 단위로 묶어 요약 | GROUP BY 단위를 크게 | 월별 → 연별 |
| Drill-down | 더 작은 단위로 내려감 | GROUP BY 단위를 작게 | 연별 → 분기별 → 월별 |
| Slice | 차원 하나를 한 값으로 고정 | WHERE 조건 하나 | 2024년 1분기 |
| Dice | 여러 차원에 조건 | WHERE 조건 여러 개 | 전자제품, 서울·부산, 1~3분기 |
| Pivot | 행과 열을 바꿈 | `SUM(CASE WHEN ...)` | 지역 × 분기 표 |

## 5. 행 지향 저장소와 컬럼 지향 저장소

분석 DB가 빠른 이유는 스키마 모양만이 아니다. 데이터를 디스크에 놓는 방식부터 다르다. 이 절에서는 행 지향 저장소와 컬럼 지향 저장소를 비교하고, 분석에 컬럼 지향이 유리한 이유를 본다.

### 같은 표, 다른 저장 방식

<strong>행 지향 저장소(row-oriented storage)</strong>는 한 행의 컬럼 값을 붙여서 저장한다. 페이지 하나에 "1번 판매의 모든 값, 2번 판매의 모든 값, ..."이 차례로 들어간다. MySQL(InnoDB)과 PostgreSQL이 이렇게 저장한다([12장](/study/database/12-storage-structure)).

<strong>컬럼 지향 저장소(column-oriented storage)</strong>는 컬럼마다 값을 따로 모아 저장한다. "모든 판매의 sale_date", "모든 판매의 region", "모든 판매의 amount"가 각각 따로 놓인다. Amazon Redshift, Google BigQuery, Snowflake, ClickHouse 같은 분석 DB와, 데이터 레이크에서 많이 쓰는 파일 형식 Apache Parquet가 이렇게 저장한다. 같은 뜻으로 컬럼형 저장소, 열 지향 저장소라고도 한다.

![같은 네 행을 행 지향은 페이지째 모두 읽고, 컬럼 지향은 region과 amount 묶음만 읽는 집계 쿼리](/images/study-database/25-row-vs-column-light.png)
![같은 네 행을 행 지향은 페이지째 모두 읽고, 컬럼 지향은 region과 amount 묶음만 읽는 집계 쿼리](/images/study-database/25-row-vs-column-dark.png)

### 분석에 컬럼 지향이 유리한 이유

`SELECT region, SUM(amount) FROM sales_fact GROUP BY region` 같은 분석 쿼리를 생각해 보자. 쓰는 컬럼은 region과 amount 둘뿐인데 행은 수백만 개다.

1. 필요한 컬럼만 읽는다. 행 지향 저장소는 region과 amount만 필요해도 같은 페이지에 붙어 있는 나머지 컬럼까지 함께 읽는다. 컬럼 지향 저장소는 region과 amount 묶음만 읽는다. 예를 들어 크기가 비슷한 컬럼 50개짜리 테이블이라면 읽는 양이 25분의 1 정도로 준다(압축 전 기준으로 단순 계산한 예시).
2. 압축이 잘 된다. 한 컬럼에는 같은 형식의 비슷한 값이 모여 있다. region 컬럼에 '서울'이 1,000번 이어지면 "서울 × 1000"으로 줄여 적을 수 있다(런 렝스 인코딩, run-length encoding). 값의 종류가 적으면 '서울' = 0, '부산' = 1처럼 작은 번호로 바꿔 적는다(사전 인코딩, dictionary encoding). 디스크에서 읽을 양이 더 준다.
3. 건너뛸 수 있다. 블록마다 그 안 값의 최솟값과 최댓값을 적어 두면, `WHERE sale_date >= '2024-01-01'`일 때 최댓값이 2023년인 블록은 열어 보지도 않는다.
4. 한 번에 많이 계산한다. 같은 형식의 값이 메모리에 나란히 있으므로, CPU가 여러 값을 명령 하나로 처리하는 벡터 연산을 쓰기 좋다.

### 컬럼 지향이 OLTP에 맞지 않는 이유

반대로 주문 한 건을 넣는 경우를 보자. 행 지향은 페이지 한 곳에 행 하나를 쓰면 끝이지만, 컬럼 지향은 컬럼 수만큼 여러 묶음에 값을 하나씩 나눠 써야 한다. `SELECT * FROM orders WHERE order_id = 9001`처럼 한 행의 모든 컬럼을 읽을 때도 여러 묶음을 뒤져야 한다. 압축된 블록 중간의 값 하나를 고치기도 어렵다. 그래서 컬럼 지향 DB는 보통 데이터를 큰 묶음으로 적재하고, 한 행씩 자주 고치는 일은 잘 하지 못한다.

| 구분 | 행 지향 | 컬럼 지향 |
|---|---|---|
| 저장 단위 | 한 행의 모든 컬럼을 붙여 저장 | 컬럼별로 따로 저장 |
| 잘하는 일 | 한 행 읽기, 쓰기, 수정(OLTP) | 적은 컬럼으로 많은 행 집계(OLAP) |
| 압축 | 보통 | 매우 잘 된다 |
| 대표 예 | MySQL(InnoDB), PostgreSQL, Oracle | Redshift, BigQuery, Snowflake, ClickHouse, Parquet |

정리하면 OLTP와 OLAP는 쿼리 모양이 반대라서 저장 방식까지 반대로 고른다. 운영 DB와 데이터 웨어하우스를 나누는 또 하나의 이유다.

데이터베이스 스터디의 본문은 이 장으로 끝난다. 본문에 나온 용어는 다음 페이지의 용어 사전에서 다시 찾아볼 수 있다. 실무에서 느린 쿼리를 찾고 고치는 방법은 [DB 성능 최적화 스터디](/study/db-optimization/)에서 이어진다.

::: tip 핵심 정리
- OLTP는 짧은 트랜잭션을 빠르게, OLAP는 큰 데이터를 모아 분석한다. 한 DB에서 함께 돌리면 자원 경쟁, 버퍼 풀 오염, 락 때문에 OLTP가 느려지므로 데이터 웨어하우스를 따로 둔다.
- 팩트 테이블은 측정값과 FK를, 디멘션 테이블은 속성과 계층을 담는다. Star 스키마는 조인이 적어 빠르고, Snowflake 스키마는 디멘션을 정규화해 중복이 적다.
- ETL은 추출 → 변환 → 적재, ELT는 원본을 먼저 적재하고 DW 안에서 변환한다. CDC는 binlog나 WAL에서 변경분만 읽어 옮긴다.
- OLAP 연산: Roll-up(상위 집계), Drill-down(하위 상세), Slice(1차원 고정), Dice(다차원 조건), Pivot(축 회전). SQL로는 GROUP BY 단위, WHERE, `SUM(CASE WHEN ...)`으로 쓴다.
- 분석 DB는 컬럼 지향 저장소로 필요한 컬럼만 읽고 잘 압축해 대량 집계를 빠르게 한다.
:::

## 다음 챕터

- 다음: [용어 사전](/study/database/appendix-glossary)
