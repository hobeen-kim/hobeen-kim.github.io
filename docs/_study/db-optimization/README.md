---
title: "DB 성능 최적화"
description: "슬로우 쿼리 진단부터 N+1, Redis 캐시, 커넥션 관리, 무중단 마이그레이션, PostgreSQL과 MySQL 운영까지 실전 DB 성능 문제를 처음 배우는 사람도 따라오게 풀어 쓰고, 장마다 맨 위에 백엔드 면접 질문과 답을 둔 스터디다."
date: 2026-04-14
tags: [데이터베이스, 성능최적화, 쿼리튜닝, Redis, PostgreSQL, MySQL, 면접]
glossary: false
---

# DB 성능 최적화

[데이터베이스](/study/database/) 스터디가 원리를 다진다면, 이 스터디는 실제 서비스에서 만나는 DB 성능 문제를 찾고 고치는 법을 다룬다. 데이터베이스를 막 배운 사람과 백엔드 개발자 면접(신입~3년 차)을 준비하는 사람을 위해 썼다. 장마다 무엇이 왜 느려지는지를 그림과 실제 실행 결과로 먼저 보여 주고, 고치는 방법과 그 대가를 이어서 설명한다.

데이터베이스 스터디를 44장(느린 쿼리 고치기)까지 읽었다면 1~4장을, 56장(파티셔닝)까지 읽었다면 모든 장을 따라올 수 있다. 장마다 먼저 읽을 데이터베이스 장은 아래 "연관 스터디" 절의 표에 모았다. 12장을 읽고 나면 다음을 할 수 있다.

- 느린 쿼리를 찾아내고, 실행 계획으로 인덱스를 타지 못하는 이유를 짚어 고친다
- ORM의 N+1 문제와 깊은 페이지에서 느려지는 OFFSET 페이징을 알아보고 푼다
- Soft Delete와 반정규화처럼 스키마를 바꿔 읽기를 빠르게 하는 방법과 그 대가를 따진다
- 캐시, 커넥션 풀, 무중단 마이그레이션으로 DB 앞뒤의 병목과 장애를 줄인다
- 모니터링 지표로 이상을 먼저 알아채고, PostgreSQL의 VACUUM과 MySQL InnoDB 설정을 운영한다
- "N+1 문제는 무엇이고 어떻게 푸는가?", "캐시 스탬피드는 어떻게 막는가?" 같은 실무형 면접 질문에 답한다

## 이 스터디를 읽는 법

- 장마다 맨 위에 면접 질문이 있다. 질문을 누르면 답이 펼쳐진다. 먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 바로 아래 본문에서 처음부터 풀어 설명한다.
- 면접 질문 다음에는 학습 목표와 먼저 읽을 장이 있고, 장 끝에는 핵심 정리가 있다. 먼저 읽을 장에는 데이터베이스 스터디의 장도 들어 있다.
- 본문에서 점선 밑줄이 그어진 낱말을 누르면 용어 풀이가 뜬다. 전체 목록은 [용어 사전](/study/database/appendix-glossary)에 있다. 데이터베이스 스터디와 함께 쓰는 사전이다.
- 제목 끝에 "(심화)"가 붙은 절은 직접 운영하거나 튜닝할 때 필요한 세부다. 처음 읽을 때는 건너뛰어도 흐름을 놓치지 않는다.
- SQL 예제의 결과 표와 실행 계획은 머릿속으로 짐작한 것이 아니라 실제로 실행해서 얻은 것이다(MySQL 8.4, PostgreSQL 18, SQLite). DBMS마다 결과가 다르면 본문에 밝혔다.

## 학습 로드맵

12장을 네 부로 묶으면 아래 흐름이 된다. 쿼리 하나를 빠르게 만드는 쿼리 최적화에서 시작해, 테이블 구조를 바꾸는 스키마 최적화, 캐시와 커넥션과 마이그레이션처럼 DB 앞뒤를 다루는 인프라 최적화, 지표를 보며 DB를 돌보는 모니터링과 운영으로 넓혀 간다. 장끼리 기대는 곳은 적다. 2·3장은 1장을, 7장은 6장을, 11장은 10장을 먼저 읽으면 좋고, 나머지는 필요한 장부터 골라 읽어도 된다.

![DB 성능 최적화 스터디 학습 로드맵: 네 부와 12장의 흐름](/images/study-db-optimization/00-roadmap-light.png)
![DB 성능 최적화 스터디 학습 로드맵: 네 부와 12장의 흐름](/images/study-db-optimization/00-roadmap-dark.png)

## 목차

### 쿼리 최적화 (1~4장)

- [1장 슬로우 쿼리 진단: 느린 쿼리를 찾아내는 법](/study/db-optimization/01-slow-query): 느린 쿼리 하나가 서비스 전체를 멈추게 하는 과정을 이해하고, MySQL 슬로우 쿼리 로그와 pt-query-digest, PostgreSQL pg_stat_statements로 먼저 고칠 쿼리를 골라내는 방법을 익힌다.
- [2장 인덱스가 안 타는 경우: 함수, 형 변환, NOT IN, LIKE](/study/db-optimization/02-index-not-used): 인덱스가 있는데도 풀 테이블 스캔이 되는 대표 패턴(컬럼 가공, 묵시적 형 변환, NOT IN과 NULL, 부정 조건, OR, LIKE 선행 와일드카드)과 옵티마이저가 일부러 풀 스캔을 고르는 경우를 MySQL 8.4와 PostgreSQL 18의 실제 실행 계획으로 확인하고 고치는 법을 익힌다.
- [3장 N+1 쿼리 문제: 쿼리 1번이 N+1번이 되는 이유](/study/db-optimization/03-n-plus-one): ORM의 지연 로딩 때문에 쿼리 1번이 N+1번으로 불어나는 원리를 실제 SQL 로그로 확인하고, Fetch Join, @EntityGraph, Batch Size, DTO 조회로 푸는 방법과 그 함정을 익힌다.
- [4장 쿼리 리팩토링: 서브쿼리, 페이징, 커버링 인덱스, LATERAL](/study/db-optimization/04-query-refactoring): 결과는 그대로 두고 쿼리 모양만 바꿔 DB가 읽는 양을 줄이는 네 가지 기법(상관 서브쿼리를 JOIN으로, OFFSET 대신 Keyset 페이징, 커버링 인덱스와 지연 조인, LATERAL JOIN)을 MySQL과 PostgreSQL 실행 계획으로 익힌다.

### 스키마 최적화 (5~6장)

- [5장 Soft Delete와 아카이빙: 지우지 않고 지우기](/study/db-optimization/05-soft-delete): 행을 지우지 않고 삭제 표시만 하는 Soft Delete의 원리와 함정(조건 누락, 인덱스, 유니크 제약), JPA 자동화, 오래된 데이터를 치우는 아카이빙을 실행 결과와 함께 익힌다.
- [6장 반정규화 실전: 요약 테이블, 카운터 캐시, JSON 컬럼](/study/db-optimization/06-denormalization): 읽기를 빠르게 하려고 일부러 중복을 두는 반정규화의 세 가지 실전 기법(요약 테이블, 카운터 캐시, JSON 컬럼)과 그 대가인 정합성 유지 방법, 적용 판단 기준을 실행 결과와 함께 익힌다.

### 인프라 최적화 (7~9장)

- [7장 캐시 전략과 Redis](/study/db-optimization/07-cache-redis): 캐시가 왜 빠른지부터 Cache-Aside, Write-Through, Write-Behind 패턴, DB와 캐시의 정합성, 캐시 스탬피드와 관통·눈사태, TTL 전략, Redis 메모리 정책과 영속성까지 예제와 그림으로 익힌다.
- [8장 커넥션 관리: HikariCP와 커넥션 풀러](/study/db-optimization/08-connection-pool): DB 커넥션이 왜 비싼지부터 커넥션 풀의 원리, HikariCP 풀 크기 공식과 설정값, 커넥션 누수 탐지, 마이크로서비스의 커넥션 계산, PgBouncer와 ProxySQL 같은 커넥션 풀러까지 익힌다.
- [9장 DB 마이그레이션: 서비스를 멈추지 않고 스키마 바꾸기](/study/db-optimization/09-migration): 스키마 변경 이력을 Flyway와 Liquibase로 관리하고, 큰 테이블을 서비스 중단 없이 바꾸는 Online DDL, pt-online-schema-change, gh-ost, expand-contract 순서를 실험과 그림으로 익힌다.

### 모니터링과 운영 (10~12장)

- [10장 모니터링 지표: 무엇을 보고 언제 알릴까](/study/db-optimization/10-monitoring): QPS, p99 지연, 커넥션 사용률, 복제 지연, 버퍼 풀 히트율 다섯 지표를 그림과 실측으로 이해하고, Exporter와 Prometheus, Grafana로 모아 보며, 알림 피로 없이 알리는 규칙을 설계한다.
- [11장 PostgreSQL 운영: VACUUM과 Autovacuum](/study/db-optimization/11-postgresql): PostgreSQL이 UPDATE와 DELETE 때 남기는 Dead Tuple을 VACUUM으로 치우는 원리부터 Autovacuum 튜닝, Table Bloat 대응, Transaction ID Wraparound 예방까지 운영에 필요한 것을 실험과 함께 익힌다.
- [12장 MySQL InnoDB 튜닝: 버퍼 풀과 로그 설정](/study/db-optimization/12-mysql-innodb): InnoDB 버퍼 풀 크기와 히트율, Change Buffer와 Adaptive Hash Index, innodb_flush_log_at_trx_commit과 sync_binlog, Online DDL과 binlog 포맷, 레플리카 지연을 MySQL 8.4에서 확인하며 익힌다.

### 부록

- [용어 사전](/study/database/appendix-glossary): 데이터베이스 스터디와 함께 쓰는 사전이다. 두 스터디에 나오는 약어와 전문 용어를 분야별로 모아 쉬운 말로 풀었다.

## 면접 준비로 읽는다면

면접이 얼마 남지 않았다면 아래 장부터 읽는다. 백엔드 면접에 자주 나오는 주제부터 차례로 골랐다.

1. [3장 N+1 쿼리 문제](/study/db-optimization/03-n-plus-one): JPA를 쓰는 백엔드 면접에서 가장 자주 나오는 실무 질문이다. 원인과 Fetch Join, Batch Size 같은 해결책을 함께 묻는다.
2. [2장 인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used): "인덱스가 있는데 왜 안 타는가"는 인덱스 질문의 단골 꼬리 질문이다.
3. [7장 캐시 전략과 Redis](/study/db-optimization/07-cache-redis): Cache-Aside 패턴, DB와 캐시의 정합성, 캐시 스탬피드를 묻는다.
4. [8장 커넥션 관리](/study/db-optimization/08-connection-pool): 커넥션 풀이 필요한 이유, 풀 크기를 크게 잡으면 왜 오히려 느려지는지 묻는다.
5. [4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring): OFFSET 페이징이 깊은 페이지에서 느린 이유와 Keyset 페이징, 커버링 인덱스를 묻는다.
6. [1장 슬로우 쿼리 진단](/study/db-optimization/01-slow-query): "느린 쿼리를 어떻게 찾고 고쳤는가"는 경험을 확인하는 질문으로 나온다.
7. [6장 반정규화 실전](/study/db-optimization/06-denormalization): 반정규화를 언제 하고 무엇을 잃는지, 댓글 수 같은 카운터의 동시성 문제를 묻는다.
8. [9장 DB 마이그레이션](/study/db-optimization/09-migration): 서비스를 멈추지 않고 큰 테이블의 스키마를 바꾸는 방법을 묻는다.

경력 면접(3년 차 안팎)이라면 [10장 모니터링 지표](/study/db-optimization/10-monitoring), [11장 PostgreSQL 운영](/study/db-optimization/11-postgresql), [12장 MySQL InnoDB 튜닝](/study/db-optimization/12-mysql-innodb)까지 읽는다. 인덱스, 트랜잭션, 격리 수준처럼 원리를 묻는 질문은 [데이터베이스](/study/database/) 스터디에서 다룬다.

시간이 더 없다면 1장부터 12장까지 맨 위의 면접 질문만 훑는다. 질문만 보고 소리 내어 답해 본 뒤 펼쳐서 맞춰 보고, 막힌 질문만 본문으로 내려가 읽는다. 면접 질문은 장마다 7~8개, 모두 80여 개다. (기본)은 신입 면접의 단골 질문이고, (심화)는 꼬리 질문이나 경력 면접에서 나오는 깊은 질문이다.

## 연관 스터디: 데이터베이스

이 스터디는 [데이터베이스](/study/database/) 스터디의 원리(인덱스 구조, 실행 계획, 트랜잭션, 락, 복제 등)를 바탕으로 한다. 각 장을 읽기 전에 아래 데이터베이스 장을 먼저 읽으면 좋다.

| DB 성능 최적화 장 | 먼저 읽을 데이터베이스 장 |
|---|---|
| 1장 슬로우 쿼리 진단 | 없음. [34장 인덱스](/study/database/34-btree-index)와 [41장 EXPLAIN 읽기](/study/database/41-explain)를 훑어 두면 쉽다 |
| 2장 인덱스가 안 타는 경우 | [34장 인덱스](/study/database/34-btree-index), [41장 EXPLAIN 읽기](/study/database/41-explain) |
| 3장 N+1 쿼리 문제 | [17장 JOIN](/study/database/17-join) |
| 4장 쿼리 리팩토링 | [20장 서브쿼리](/study/database/20-subquery), [36장 커버링 인덱스](/study/database/36-composite-covering), [41장 EXPLAIN 읽기](/study/database/41-explain), [42장 EXPLAIN ANALYZE](/study/database/42-explain-analyze) |
| 5장 Soft Delete와 아카이빙 | [15장 DML](/study/database/15-dml), [37장 어떤 인덱스를 만들까](/study/database/37-index-design), [56장 파티셔닝](/study/database/56-partitioning) |
| 6장 반정규화 실전 | [16장 집계와 GROUP BY](/study/database/16-aggregation), [25장 뷰](/study/database/25-views), [26장 트리거](/study/database/26-stored-programs), [31장 정규화](/study/database/31-normalization), [32장 반정규화](/study/database/32-beyond-bcnf) |
| 7장 캐시 전략과 Redis | [33장 페이지와 버퍼 풀](/study/database/33-pages-buffer-pool) |
| 8장 커넥션 관리 | [45장 트랜잭션](/study/database/45-transaction-acid), [54장 커넥션 풀](/study/database/54-connection-pool), [55장 복제](/study/database/55-replication) |
| 9장 DB 마이그레이션 | [7장 DDL](/study/database/07-ddl), [49장 락](/study/database/49-locks), [55장 복제](/study/database/55-replication) |
| 10장 모니터링 지표 | [33장 페이지와 버퍼 풀](/study/database/33-pages-buffer-pool), [54장 커넥션 풀](/study/database/54-connection-pool), [55장 복제](/study/database/55-replication). Prometheus가 처음이면 [옵저버빌리티 스터디 8장](/study/observability/08-exporters-instrumentation)도 본다 |
| 11장 PostgreSQL 운영 | [33장 페이지와 버퍼 풀](/study/database/33-pages-buffer-pool), [48장 MVCC](/study/database/48-mvcc) |
| 12장 MySQL InnoDB 튜닝 | [33장 페이지와 버퍼 풀](/study/database/33-pages-buffer-pool), [46장 로그와 회복](/study/database/46-log-recovery), [55장 복제](/study/database/55-replication) |

## 연관 블로그 포스트

- [Lateral Join을 사용해보자](/posts/database/2025-04-20-leteraljoin): 4장 쿼리 리팩토링에서 다룬 LATERAL JOIN의 동작 원리를 예제로 정리하고, 윈도우 함수와 실행 계획을 비교한다.
- [실행 계획으로 확인하는 Like 검색 최적화](/posts/database/2025-09-30-likesearch): 2장 인덱스가 안 타는 경우의 `LIKE '%검색어%'` 문제를 PostgreSQL의 pg_trgm GIN 인덱스로 풀고, 약 98만 건의 리뷰 데이터로 적용 전후의 실행 계획을 비교한다.
