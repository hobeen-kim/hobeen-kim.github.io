---
title: "데이터베이스"
description: "데이터베이스를 처음 배우는 사람을 위해 SQL, 설계, 인덱스, 트랜잭션, 운영까지 25장으로 풀어 쓰고, 장마다 맨 위에 백엔드 면접 질문과 답을 둔 스터디다."
date: 2026-04-14
tags: [데이터베이스, RDB, SQL, 정규화, 튜닝, 정보처리기사, 면접]
glossary: false
---

# 데이터베이스

데이터베이스를 처음 배우는 사람과 백엔드 개발자 면접(신입~3년 차)을 준비하는 사람을 위한 스터디다. 컴퓨터와 아주 기초적인 프로그래밍만 안다고 가정하고, "왜 파일 대신 데이터베이스를 쓰는가"에서 시작한다. 새 용어는 처음 나올 때 쉬운 말로 풀어 쓰고, 1장부터 순서대로 읽으면 앞 장에서 배운 것만으로 다음 장을 따라올 수 있게 짰다.

데이터를 행과 컬럼으로 된 표에 담는 관계형 데이터베이스를 중심으로 다룬다. 25장을 읽고 나면 다음을 할 수 있다.

- SQL로 원하는 데이터를 정확히 꺼내고 바꾼다: 조회와 변경, JOIN, 서브쿼리, 집계, 윈도우 함수
- 중복이 없고 고치기 쉬운 테이블을 설계한다: 정규화, 데이터 모델링
- 쿼리가 왜 느린지 설명하고 고친다: 페이지와 버퍼 풀, B+Tree 인덱스, 실행 계획, 쿼리 튜닝
- 여러 요청이 같은 데이터를 동시에 고칠 때 생기는 문제를 막는다: 트랜잭션, 격리 수준, 락과 MVCC
- 서비스를 운영하고 키우는 방법을 안다: 커넥션 풀, 복제, 보안, 샤딩, 데이터 웨어하우스
- 면접 질문에 한 문장으로 먼저 답하고, 이유와 꼬리 질문까지 이어서 설명한다

정보처리기사 데이터베이스 과목의 출제 범위(관계 대수, 정규형, 회복 기법 등)도 함께 다룬다.

## 이 스터디를 읽는 법

- 장마다 맨 위에 면접 질문이 있다. 질문을 누르면 답이 펼쳐진다. 먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 바로 아래 본문에서 처음부터 풀어 설명한다.
- 면접 질문 다음에는 학습 목표와 먼저 읽을 장이 있고, 장 끝에는 핵심 정리가 있다.
- 본문에서 점선 밑줄이 그어진 낱말을 누르면 용어 풀이가 뜬다. 전체 목록은 [용어 사전](/study/database/appendix-glossary)에 있다. DB 성능 최적화 스터디와 함께 쓰는 사전이다.
- 제목 끝에 "(심화)"가 붙은 절은 직접 구현하거나 운영할 때 필요한 세부다. 처음 읽을 때는 건너뛰어도 흐름을 놓치지 않는다.
- SQL 예제의 결과 표는 머릿속으로 계산한 것이 아니라 실제로 실행해서 얻은 것이다(MySQL 8.4, PostgreSQL 18, SQLite). DBMS마다 문법이나 결과가 다르면 본문에 밝혔다.

## 학습 로드맵

25장을 일곱 부로 묶으면 아래 흐름이 된다. 기초와 SQL로 데이터를 다루는 법을 익히고, 테이블 설계를 배운 뒤, 데이터가 디스크에 저장되는 구조와 인덱스로 들어간다. 그다음의 쿼리 성능(14~17장)과 트랜잭션과 동시성(18~21장)은 둘 다 12~13장을 바탕으로 하므로 어느 쪽을 먼저 읽어도 된다. 운영과 확장(22~25장)은 두 갈래를 모두 읽은 뒤에 보면 쉽다.

![데이터베이스 스터디 학습 로드맵: 일곱 부와 25장의 흐름](/images/study-database/00-roadmap-light.png)
![데이터베이스 스터디 학습 로드맵: 일곱 부와 25장의 흐름](/images/study-database/00-roadmap-dark.png)

## 목차

### 기초 (1~2장)

- [1장 데이터베이스란: 파일 대신 데이터베이스를 쓰는 이유](/study/database/01-what-is-database): 데이터베이스와 DBMS가 무엇이고 왜 파일 대신 쓰는지, 클라이언트·서버 구조, 관계형과 NoSQL의 차이, 3단계 스키마와 데이터 독립성을 처음부터 익힌다.
- [2장 관계형 모델: 테이블, 키, 관계](/study/database/02-relational-model): 릴레이션·튜플·속성·도메인 같은 관계형 모델의 용어, 슈퍼 키에서 기본 키까지 키를 좁혀 가는 법, 무결성 제약, 1:1·1:N·N:M 관계와 ERD, 관계 대수와 관계 해석을 예제로 익힌다.

### SQL (3~9장)

- [3장 DDL과 DCL: 테이블 만들기와 권한 관리](/study/database/03-ddl-dcl): SQL의 네 갈래를 구분하고, DDL로 테이블과 제약 조건을 만들고 바꾸고 지우는 법과 DCL로 권한을 주고 거두는 법을 MySQL과 PostgreSQL 실행 결과로 익힌다.
- [4장 SQL 기초: 데이터를 읽고, 넣고, 고치고, 지우기](/study/database/04-sql-basics): SELECT의 문법과 논리적 실행 순서, NULL과 3값 논리, 정렬과 페이지 나누기, 자주 쓰는 함수, INSERT·UPDATE·DELETE를 실행 결과와 함께 익힌다.
- [5장 JOIN: 여러 테이블을 이어서 읽기](/study/database/05-join): 직원과 부서 두 테이블로 INNER, LEFT, RIGHT, FULL OUTER, CROSS, Self JOIN의 결과를 직접 비교하고, ON과 WHERE의 차이와 1:N JOIN의 함정을 익힌다.
- [6장 서브쿼리: 쿼리 안의 쿼리](/study/database/06-subquery): 스칼라 서브쿼리, 인라인 뷰, 중첩 서브쿼리, 상관 서브쿼리를 5장과 같은 예제로 익히고, EXISTS와 IN의 차이, NOT IN과 NULL 함정, JOIN과의 선택, CTE까지 다룬다.
- [7장 집계와 GROUP BY: 묶어서 세고 더하기](/study/database/07-aggregation): COUNT, SUM, AVG 같은 집계 함수와 GROUP BY, HAVING으로 행을 묶어 세고 더하는 법을 실제 실행 결과로 익히고, NULL과 실행 순서에서 생기는 함정을 짚는다.
- [8장 윈도우 함수: 행을 줄이지 않고 순위와 누계 구하기](/study/database/08-window-function): OVER, PARTITION BY, ORDER BY, 프레임으로 행을 남긴 채 순위, 앞뒤 행 값, 누계, 이동 평균을 구하는 윈도우 함수를 실제 실행 결과로 익히고, 기본 프레임 함정을 짚는다.
- [9장 데이터베이스 객체: 뷰, 저장 프로시저, 트리거, 시퀀스](/study/database/09-db-objects): 테이블 말고도 데이터베이스 안에 저장해 두고 쓰는 뷰, Materialized View, 저장 프로시저, 트리거, 시퀀스, 시노님, 사용자 정의 함수의 쓰임과 장단점을 실제 실행 결과로 익힌다.

### 설계 (10~11장)

- [10장 정규화: 중복을 없애는 테이블 설계](/study/database/10-normalization): 한 테이블에 여러 주제를 섞으면 생기는 삽입·갱신·삭제 이상을 실제 행으로 확인하고, 함수 종속을 따라 1NF에서 BCNF까지 테이블을 나누는 과정과 반정규화를 익힌다.
- [11장 데이터 모델링: 요구사항에서 테이블까지](/study/database/11-data-modeling): 수강 신청 시스템 하나를 요구사항 분석, 개념적 설계(ERD), 논리적 설계(테이블 변환), 물리적 설계(데이터 타입, 인덱스, 파티셔닝) 순서로 끝까지 설계하며 데이터 모델링을 익힌다.

### 저장 구조와 인덱스 (12~13장)

- [12장 데이터는 어떻게 저장되는가: 페이지, 버퍼 풀, 스토리지 엔진](/study/database/12-storage-structure): 데이터베이스가 디스크와 메모리 사이에서 데이터를 페이지 단위로 옮기는 이유, 버퍼 풀이 디스크 I/O를 줄이는 원리, InnoDB와 MyISAM 같은 스토리지 엔진의 차이를 처음부터 익힌다.
- [13장 인덱스의 구조: B+Tree, 클러스터드 인덱스, 해시 인덱스](/study/database/13-index-structure): 인덱스가 빠른 이유를 B-Tree와 B+Tree의 구조, 팬아웃과 트리 높이로 풀고, 클러스터드 인덱스와 세컨더리 인덱스, 해시 인덱스, PK 타입 선택(AUTO_INCREMENT와 UUID)을 실측 예제로 익힌다.

### 쿼리 성능 (14~17장)

- [14장 실행 계획: 옵티마이저와 EXPLAIN 읽기](/study/database/14-execution-plan): 옵티마이저가 여러 실행 방법 중 하나를 고르는 원리와 EXPLAIN 결과의 각 칸을 읽는 법을, 인덱스 추가 전후 실습으로 익힌다.
- [15장 조인 알고리즘: Nested Loop, Sort-Merge, Hash Join](/study/database/15-join-algorithm): DBMS가 두 테이블의 행을 실제로 짝짓는 세 가지 방법과 옵티마이저가 그중 하나를 고르는 기준을, MySQL과 PostgreSQL의 실행 계획으로 확인한다.
- [16장 인덱스 설계: 복합 인덱스와 커버링 인덱스](/study/database/16-index-strategy): 인덱스의 비용, 복합 인덱스의 최좌선 접두사 규칙과 컬럼 순서, 커버링 인덱스, 안 쓰는 인덱스 정리를 MySQL 8.4 실행 계획으로 직접 확인하며 익힌다.
- [17장 쿼리 튜닝: 느린 쿼리를 찾고 고치기](/study/database/17-query-tuning): 느린 쿼리를 찾고, 실행 계획으로 원인을 읽고, 고친 뒤 다시 재는 튜닝의 전체 흐름을 자주 보는 안티패턴과 MySQL 8.4 실습으로 익힌다.

### 트랜잭션과 동시성 (18~21장)

- [18장 트랜잭션과 ACID: 전부 되거나 전혀 안 되거나](/study/database/18-transaction-acid): 여러 SQL을 하나로 묶는 트랜잭션과 ACID 네 성질을 계좌 이체 예로 익히고, 데이터베이스가 언두 로그와 WAL로 원자성과 지속성을 지키는 방법을 본다.
- [19장 격리 수준과 이상 현상: Dirty Read, Non-Repeatable Read, Phantom Read](/study/database/19-isolation-level): 여러 트랜잭션이 동시에 돌 때 생기는 세 가지 이상 현상과 이를 막는 네 가지 격리 수준을, MySQL과 PostgreSQL에서 두 세션으로 직접 실행한 결과로 익힌다.
- [20장 동시성 제어: 락, MVCC, 데드락](/study/database/20-lock-mvcc): 여러 트랜잭션이 같은 데이터를 동시에 다룰 때 DBMS가 충돌을 막는 방법인 락, 2단계 로킹, MVCC를 익히고, 데드락이 생기는 조건과 푸는 방법을 MySQL과 PostgreSQL 실습으로 확인한다.
- [21장 애플리케이션의 동시성 제어: 낙관적 락과 비관적 락](/study/database/21-optimistic-pessimistic-lock): 재고 차감처럼 여러 요청이 같은 행을 고칠 때 생기는 갱신 손실을 원자적 UPDATE, 비관적 락, 낙관적 락, 분산 락으로 막는 방법과 고르는 기준을 MySQL과 PostgreSQL 실습으로 익힌다.

### 운영과 확장 (22~25장)

- [22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제](/study/database/22-connection-partition-replication): 커넥션을 재사용하는 커넥션 풀, 큰 테이블을 나누는 파티셔닝, 데이터를 여러 서버에 복사하는 복제를 처음부터 실험과 그림으로 익힌다.
- [23장 데이터베이스 보안: 권한, SQL 인젝션, 암호화](/study/database/23-db-security): 계정 권한을 최소로 나누고, SQL 인젝션을 막고, 감사 로그를 남기고, 데이터를 암호화하고 비밀번호를 해시로 저장하는 방법을 실험과 함께 익힌다.
- [24장 분산 데이터베이스: CAP, 2PC, 샤딩](/study/database/24-distributed-db): 데이터를 여러 서버에 나눠 둘 때 생기는 문제를 CAP 정리, 2PC와 SAGA, 샤딩과 Consistent Hashing으로 차례로 풀어 본다.
- [25장 데이터 웨어하우스: OLTP와 OLAP](/study/database/25-data-warehouse): 운영 DB와 분석 DB를 왜 나누는지, 스타 스키마와 ETL, OLAP 연산, 컬럼 지향 저장소를 예제로 익힌다.

### 부록

- [용어 사전](/study/database/appendix-glossary): 데이터베이스 스터디와 DB 성능 최적화 스터디에 나오는 약어와 전문 용어를 분야별로 모아 쉬운 말로 풀었다.

## 면접 준비로 읽는다면

면접이 얼마 남지 않았다면 아래 장부터 읽는다. 백엔드 면접에 자주 나오는 주제부터 차례로 골랐다.

1. [13장 인덱스의 구조](/study/database/13-index-structure): "인덱스는 왜 빠른가", B+Tree, 클러스터드 인덱스는 데이터베이스 면접에서 가장 자주 나오는 주제다.
2. [18장 트랜잭션과 ACID](/study/database/18-transaction-acid): 트랜잭션의 뜻과 ACID 네 성질은 신입 면접의 단골 질문이다.
3. [19장 격리 수준과 이상 현상](/study/database/19-isolation-level): 네 격리 수준과 세 이상 현상, MySQL과 PostgreSQL의 기본 격리 수준 차이를 묻는다.
4. [20장 동시성 제어: 락, MVCC, 데드락](/study/database/20-lock-mvcc): 격리 수준의 꼬리 질문으로 공유 락과 배타 락, MVCC, 데드락 해결이 이어진다.
5. [10장 정규화](/study/database/10-normalization): 이상 현상과 1NF~3NF, 반정규화를 언제 하는지 묻는다.
6. [16장 인덱스 설계](/study/database/16-index-strategy): 복합 인덱스의 컬럼 순서와 커버링 인덱스는 인덱스 질문의 단골 꼬리 질문이다.
7. [21장 낙관적 락과 비관적 락](/study/database/21-optimistic-pessimistic-lock): "재고 차감 동시성 문제를 어떻게 푸는가"는 실무형 질문으로 자주 나온다.
8. [1장 데이터베이스란](/study/database/01-what-is-database): RDB와 NoSQL의 차이, 각각 언제 쓰는지를 묻는다.
9. [5장 JOIN](/study/database/05-join): INNER JOIN과 OUTER JOIN의 차이, ON과 WHERE의 차이를 SQL로 설명하게 한다.
10. [22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제](/study/database/22-connection-partition-replication): 커넥션 풀이 필요한 이유, 복제와 읽기·쓰기 분리를 묻는다.

경력 면접(3년 차 안팎)이라면 [14장 실행 계획](/study/database/14-execution-plan), [17장 쿼리 튜닝](/study/database/17-query-tuning), [24장 분산 데이터베이스](/study/database/24-distributed-db)까지 읽는다. N+1 문제, 슬로우 쿼리, 캐시처럼 실무 경험을 묻는 질문은 [DB 성능 최적화](/study/db-optimization/) 스터디에서 다룬다.

시간이 더 없다면 1장부터 25장까지 맨 위의 면접 질문만 훑는다. 질문만 보고 소리 내어 답해 본 뒤 펼쳐서 맞춰 보고, 막힌 질문만 본문으로 내려가 읽는다. 면접 질문은 장마다 7~8개, 모두 190여 개다. (기본)은 신입 면접의 단골 질문이고, (심화)는 꼬리 질문이나 경력 면접에서 나오는 깊은 질문이다.

## 연관 스터디: DB 성능 최적화

이 스터디가 원리를 다진다면, [DB 성능 최적화](/study/db-optimization/) 스터디는 느린 쿼리, N+1, 캐시, 커넥션, 무중단 마이그레이션처럼 실제 서비스에서 만나는 성능 문제를 푼다. 이 스터디를 17장까지 읽었다면 DB 성능 최적화 1~4장으로, 22장까지 읽었다면 나머지 장으로 넘어가도 된다. 이 스터디의 장을 읽은 뒤 이어서 읽기 좋은 장은 아래와 같다.

| 데이터베이스 스터디에서 읽은 장 | 이어서 읽을 DB 성능 최적화 장 |
|---|---|
| 3장 DDL과 DCL | [9장 DB 마이그레이션](/study/db-optimization/09-migration) |
| 4장 SQL 기초 | [4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring), [5장 Soft Delete와 아카이빙](/study/db-optimization/05-soft-delete) |
| 5장 JOIN | [3장 N+1 쿼리 문제](/study/db-optimization/03-n-plus-one) |
| 6장 서브쿼리 | [4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring) |
| 7장 집계와 GROUP BY, 10장 정규화 | [6장 반정규화 실전](/study/db-optimization/06-denormalization) |
| 12장 데이터는 어떻게 저장되는가 | [7장 캐시 전략과 Redis](/study/db-optimization/07-cache-redis), [10장 모니터링 지표](/study/db-optimization/10-monitoring), [11장 PostgreSQL 운영](/study/db-optimization/11-postgresql), [12장 MySQL InnoDB 튜닝](/study/db-optimization/12-mysql-innodb) |
| 13장 인덱스의 구조, 14장 실행 계획 | [1장 슬로우 쿼리 진단](/study/db-optimization/01-slow-query), [2장 인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used) |
| 16장 인덱스 설계 | [4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring), [5장 Soft Delete와 아카이빙](/study/db-optimization/05-soft-delete) |
| 17장 쿼리 튜닝 | [1장 슬로우 쿼리 진단](/study/db-optimization/01-slow-query), [4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring) |
| 18장 트랜잭션과 ACID | [8장 커넥션 관리](/study/db-optimization/08-connection-pool), [12장 MySQL InnoDB 튜닝](/study/db-optimization/12-mysql-innodb) |
| 20장 동시성 제어: 락, MVCC, 데드락 | [9장 DB 마이그레이션](/study/db-optimization/09-migration), [11장 PostgreSQL 운영](/study/db-optimization/11-postgresql) |
| 22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제 | [8장 커넥션 관리](/study/db-optimization/08-connection-pool), [9장 DB 마이그레이션](/study/db-optimization/09-migration), [10장 모니터링 지표](/study/db-optimization/10-monitoring), [12장 MySQL InnoDB 튜닝](/study/db-optimization/12-mysql-innodb) |

## 연관 블로그 포스트

- [실행 계획으로 확인하는 Like 검색 최적화](/posts/database/2025-09-30-likesearch): 4장 SQL 기초와 13장 인덱스의 구조에서 본 `LIKE '%키워드'` 검색이 B-Tree 인덱스를 쓰지 못하는 문제를 PostgreSQL의 pg_trgm GIN 인덱스로 풀고 실행 계획으로 확인한다.
- [Lateral Join을 사용해보자](/posts/database/2025-04-20-leteraljoin): 6장 서브쿼리와 8장 윈도우 함수에서 소개한 LATERAL 조인의 동작 원리를 예제로 정리하고, 윈도우 함수와 실행 계획을 비교한다.
