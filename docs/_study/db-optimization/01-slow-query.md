---
title: "슬로우 쿼리 진단: 느린 쿼리를 찾아내는 법"
description: "느린 쿼리 하나가 서비스 전체를 멈추게 하는 과정을 이해하고, MySQL 슬로우 쿼리 로그와 pt-query-digest, PostgreSQL pg_stat_statements로 먼저 고칠 쿼리를 골라내는 방법을 익힌다."
date: 2026-04-14
tags: [DB최적화, 슬로우쿼리, EXPLAIN, pt-query-digest, pg_stat_statements]
prev: null
next: /study/db-optimization/02-index-not-used
---

# 슬로우 쿼리 진단: 느린 쿼리를 찾아내는 법

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 슬로우 쿼리란 무엇이고, 운영 중인 서비스에서 어떻게 찾는가?
정해 둔 기준 시간보다 오래 걸린 쿼리를 슬로우 쿼리라고 하고, DBMS가 남기는 로그나 누적 통계에서 찾는다. MySQL은 `long_query_time`(MySQL 8.4 기본값 10초)보다 오래 걸린 쿼리를 슬로우 쿼리 로그 파일에 남긴다. 운영 환경에서는 이 기준을 1초나 0.5초로 낮추는 경우가 많다. PostgreSQL은 `pg_stat_statements` 확장이 쿼리 모양별로 호출 수, 총 실행 시간, 평균 실행 시간을 모은다.

찾는 순서는 다음과 같다.

1. 수집: MySQL은 `slow_query_log`를 켜고, PostgreSQL은 `pg_stat_statements`를 설치한다.
2. 식별: 값만 다른 같은 모양의 쿼리를 하나로 묶어 총 실행 시간 순으로 줄 세운다. MySQL은 pt-query-digest, PostgreSQL은 `total_exec_time` 정렬을 쓴다.
3. 분석: 상위 쿼리를 `EXPLAIN ANALYZE`로 실행해 원인을 찾는다.
4. 고친 뒤 같은 조건에서 다시 잰다.

설정은 2절과 3절, 진단 순서는 5절에서 자세히 다룬다.
:::

::: details Q2. (기본) 슬로우 쿼리 하나가 어떻게 서비스 전체 장애로 번지는가?
느린 쿼리가 DB 커넥션을 오래 붙잡아 커넥션 풀이 바닥나고, 그 뒤에 온 요청이 모두 커넥션을 기다리다 타임아웃으로 실패하면서 번진다.

1. 느린 쿼리가 실행되는 동안 그 커넥션은 다른 요청이 쓸 수 없다.
2. 같은 쿼리가 동시에 여러 번 들어오면 풀의 커넥션이 전부 묶인다. 스프링 부트의 기본 커넥션 풀인 HikariCP는 기본 풀 크기가 10개라서, 5초짜리 쿼리 10개가 몰리면 5초 동안 빈 커넥션이 하나도 없다.
3. 새 요청은 빈 커넥션을 기다리며 요청 처리 스레드를 붙잡는다. HikariCP는 기본 30초를 기다린 뒤 예외를 던진다.
4. 스레드까지 바닥나면 DB를 쓰지 않는 요청도 처리하지 못하고, 사용자와 클라이언트의 재시도가 부하를 더한다.

느린 쿼리가 행에 락을 오래 잡고 있으면 그 행을 쓰려는 다른 트랜잭션도 줄줄이 기다린다. 근본 대응은 원인 쿼리를 고치는 것이고, 쿼리 타임아웃과 커넥션 대기 시간을 알맞게 짧게 두어 피해가 퍼지는 것을 함께 막는다. 과정은 1절 그림에서 본다.

면접 팁: 원인(느린 쿼리 하나)에서 결과(전체 장애)까지 어떤 단계를 거치는지 순서대로 말하면 구조를 이해했다는 것이 드러난다.
:::

::: details Q3. (기본) 평균 실행 시간과 총 실행 시간 중 무엇을 먼저 보는가?
총 실행 시간(호출 수 × 평균 실행 시간)을 먼저 본다. DB가 그 쿼리에 실제로 쓴 시간의 합이라서, 줄였을 때 서버 전체 부하가 가장 많이 준다.

이 장의 실험(PostgreSQL 18, pgbench 20초)에서 평균 0.27ms인 `UPDATE pgbench_branches`는 83,977번 불려 총 23초로 1위였다. 평균 624.73ms로 가장 느린 `LIKE` 검색은 5번만 불려 총 3.1초였다. 평균만 보면 `LIKE`를 먼저 고치게 되지만, 총 시간으로 보면 `UPDATE`가 7배 넘게 크다.

평균도 버리지 않는다. 평균이 큰 쿼리는 사용자 한 명의 응답을 느리게 하고 커넥션을 오래 붙잡는다. 그래서 사용자가 기다리는 화면의 쿼리라면 총 시간이 작아도 따로 챙긴다. 편차가 큰 쿼리는 가끔만 느려서 평균에 숨으니 표준편차나 V/M을 함께 본다. 기준은 4절에서 자세히 다룬다.

면접 팁: "자주 불리는 빠른 쿼리"가 "가끔 불리는 느린 쿼리"보다 더 큰 부하일 수 있다는 점을 숫자 예로 말하면 좋다.
:::

::: details Q4. (기본) pt-query-digest와 pg_stat_statements는 각각 어떤 정보를 주는가?
둘 다 값만 다른 같은 모양의 쿼리를 하나로 묶어 호출 수, 총 시간, 평균 시간, 편차를 보여 준다. 다른 점은 데이터를 어디서 가져오느냐다.

| 구분 | pt-query-digest | pg_stat_statements |
|---|---|---|
| 대상 | MySQL 슬로우 쿼리 로그 파일 등 | PostgreSQL 서버 |
| 수집 방식 | 이미 쌓인 로그 파일을 읽어 사후에 분석 | 서버가 공유 메모리의 누적 통계를 계속 갱신 |
| 보는 법 | 명령을 실행해 텍스트 리포트를 받는다 | SQL로 뷰를 조회한다 |
| 담기는 쿼리 | 기준 시간을 넘어 로그에 남은 쿼리 | 기준 시간 없이 실행된 쿼리 전부(기본은 클라이언트가 직접 보낸 문장) |
| 주요 항목 | Response time, Calls, R/Call, V/M, Rows examine | calls, total_exec_time, mean_exec_time, stddev_exec_time, shared_blks_read |

pt-query-digest는 쿼리마다 살펴본 행 수(Rows examine)와 돌려준 행 수(Rows sent)를 함께 보여 준다. 두 값 차이가 크면 인덱스를 못 탔다고 짐작할 수 있다. pg_stat_statements는 메모리에서 찾은 블록 수(shared_blks_hit)와 밖에서 읽어 온 블록 수(shared_blks_read)를 보여 주어 I/O가 많은 쿼리를 찾기 좋다.
:::

::: details Q5. (기본) EXPLAIN과 EXPLAIN ANALYZE의 차이는?
`EXPLAIN`은 쿼리를 실행하지 않고 옵티마이저가 세운 실행 계획과 예상 행 수만 보여 주고, `EXPLAIN ANALYZE`는 쿼리를 실제로 실행해 단계마다 실제 행 수와 걸린 시간을 함께 보여 준다. MySQL은 8.0.18부터 `EXPLAIN ANALYZE`를 지원하고, PostgreSQL은 `EXPLAIN (ANALYZE, BUFFERS)`처럼 옵션으로 쓴다.

예상 행 수와 실제 행 수가 크게 다르면 통계 정보가 실제 데이터와 어긋나 옵티마이저가 잘못된 계획을 골랐을 수 있다는 신호다.

주의할 점은 정말로 실행한다는 것이다. 10초 걸리는 쿼리는 `EXPLAIN ANALYZE`도 10초 걸리고 그만큼 부하를 준다. PostgreSQL에서 `UPDATE`나 `DELETE`에 쓰면 데이터가 실제로 바뀌므로 `BEGIN;`과 `ROLLBACK;` 사이에서 실행한다.
:::

::: details Q6. (심화) 평균은 빠른데 가끔 아주 느린 쿼리는 어떻게 찾고, 원인은 무엇인가?
평균 대신 편차와 분포를 본다. pt-query-digest는 V/M(분산을 평균으로 나눈 값), 실행 시간 분포 막대, 95% 값을 보여 주고, pg_stat_statements는 `stddev_exec_time`(표준편차)과 `max_exec_time`을 준다. `stddev_exec_time / mean_exec_time`이 크면 "대부분 빠르고 가끔 아주 느린" 쿼리다.

흔한 원인은 다음과 같다.

- 특정 입력값에 데이터가 몰려 있다. 예를 들어 주문이 수십만 건인 대형 고객의 `user_id`로 조회할 때만 느리다.
- 락을 기다린다. 이 장의 실험에서 같은 10개 행을 여러 클라이언트가 번갈아 고치는 `UPDATE pgbench_branches`는 평균 0.27ms에 표준편차 3.80ms였다.
- 처음 읽을 때만 디스크에서 읽고, 그다음부터는 메모리(캐시)에서 읽는다.
- 입력값에 따라 실행 계획이 달라진다.

찾은 뒤에는 느렸던 순간의 실제 입력값으로 `EXPLAIN ANALYZE`를 돌린다. 개선 효과는 평균보다 p95, p99(느린 쪽 5%, 1%가 시작되는 경계값)로 확인한다.
:::

::: details Q7. (심화) 운영 DB에서 슬로우 쿼리를 진단할 때 주의할 점은?
진단 작업 자체가 운영 DB에 부하나 사고를 만들지 않게 하는 것이 핵심이다.

- `long_query_time = 0`이나 `log_queries_not_using_indexes`는 로그를 폭발적으로 늘린다. 짧게만 켜고, 필요하면 `log_throttle_queries_not_using_indexes`로 분당 기록 수를 제한한다.
- `SET GLOBAL`로 바꾼 값은 서버를 재시작하면 사라진다. 계속 쓸 값은 설정 파일(`my.cnf`)이나 MySQL 8.0부터 있는 `SET PERSIST`로 남긴다. 또 `long_query_time`의 새 전역 값은 새로 맺은 커넥션부터 적용되므로, 커넥션 풀에 이미 열려 있던 커넥션은 예전 기준을 계속 쓴다.
- `EXPLAIN ANALYZE`는 쿼리를 실제로 실행한다. 느린 쿼리를 여러 번 돌리지 말고, 가능하면 레플리카(복제 서버)에서 확인한다.
- `pg_stat_statements_reset()`은 서버 전체의 통계를 지운다. 지우기 전에 결과를 저장해 두고, 다른 사람이 보는 모니터링에 영향이 없는지 확인한다.
- 슬로우 쿼리 로그에는 쿼리에 들어간 실제 값이 남는다(비밀번호는 서버가 가려서 쓴다). 개인정보가 담길 수 있으니 로그 파일의 접근 권한을 관리한다.

면접 팁: 도구를 켜는 방법에서 끝내지 말고 켜는 비용과 위험까지 말하면 운영 경험이 있다는 인상을 준다.
:::

::: info 학습 목표
- 슬로우 쿼리가 무엇인지, 느린 쿼리 하나가 서비스 전체를 멈추게 하는 과정을 설명할 수 있다.
- MySQL 슬로우 쿼리 로그를 켜고, 로그 한 건과 pt-query-digest 리포트를 읽을 수 있다.
- PostgreSQL pg_stat_statements를 설치하고 총 실행 시간이 큰 쿼리를 찾을 수 있다.
- 총 시간, 평균, 편차를 보고 먼저 고칠 쿼리를 고를 수 있다.
- 수집 → 식별 → EXPLAIN ANALYZE → 원인 파악 → 개선 → 재측정 순서로 진단할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: 준비물 없음. 인덱스와 실행 계획이 처음이면 [데이터베이스 34장 인덱스: 책 뒤의 찾아보기](/study/database/34-btree-index)와 [데이터베이스 41장 EXPLAIN 읽기](/study/database/41-explain)를 먼저 훑어 두면 5절이 쉽다.
- 이 장에서 처음 나오는 말
  - 슬로우 쿼리: 정해 둔 기준 시간보다 오래 걸린 쿼리.
  - 커넥션 풀: 애플리케이션이 DB 연결을 미리 여러 개 만들어 두고 빌려 쓰는 묶음.
  - p99: 요청 100개를 응답이 빠른 순서로 세웠을 때 99번째 요청의 응답 시간. 가장 느린 1%가 시작되는 경계다.
  - 쿼리 지문(fingerprint): 쿼리에서 값을 지우고 모양만 남긴 것. 값만 다른 쿼리를 한 종류로 묶는 데 쓴다.
  - 실행 계획: DB가 쿼리를 어떤 순서와 방법으로 처리할지 정한 계획. `EXPLAIN`으로 본다.
:::

테이블이 10개뿐인 식당을 떠올려 보자. 손님 몇 명이 커피 한 잔으로 몇 시간씩 앉아 있으면, 밥만 빨리 먹고 갈 손님도 문 앞에서 기다리다 돌아간다. 데이터베이스의 커넥션이 그 테이블이고, 슬로우 쿼리가 오래 앉아 있는 손님이다. 이 장은 누가 테이블을 오래 차지했는지 장부(로그와 통계)로 찾아내고, 누구부터 손볼지(무엇부터 고칠지) 정하는 방법을 다룬다.

## 1. 슬로우 쿼리란

이 절에서는 슬로우 쿼리의 정확한 뜻을 정하고, 느린 쿼리가 "그 쿼리 하나만 느린 일"로 끝나지 않는 이유 세 가지를 본다.

### 정의

"느리다"는 느낌은 사람마다 다르다. 그래서 DB는 숫자로 기준을 정해 둔다.

슬로우 쿼리(Slow Query)는 설정된 임계값(`long_query_time`)을 초과하는 쿼리를 말한다. 임계값은 "이보다 오래 걸리면 느리다고 보자"고 정한 기준 시간이다. MySQL의 기본값은 10초이지만 실제 운영 환경에서는 1초 또는 0.5초로 낮추는 것이 일반적이다.

슬로우 쿼리는 단순히 "느린 쿼리"가 아니라 <strong>일정 기준을 넘겨 로그에 기록된 쿼리</strong>를 가리킨다. 이 기준을 낮출수록 더 많은 쿼리가 수집된다. 대신 로그 파일이 빨리 커진다.

여기서 시간은 CPU가 일한 시간이 아니라 쿼리가 시작해서 끝날 때까지 실제로 흐른 시간이다. 그래서 같은 쿼리도 서버가 한가할 때는 기준 아래였다가, 서버가 바쁠 때는 기준을 넘을 수 있다.

### 위험 1. 테일 레이턴시가 커진다

레이턴시(latency, 지연 시간)는 요청을 보낸 뒤 응답을 받기까지 걸린 시간이다. 요청 100개의 응답 시간을 빠른 순서로 줄 세웠을 때 50번째를 p50(중앙값), 99번째를 p99라고 부른다. 1,000개 중 999번째는 p999다. 테일 레이턴시(tail latency)는 이 줄의 맨 끝, 즉 가장 느린 꼬리 쪽 요청의 응답 시간이다.

p99, p999 레이턴시는 평균 레이턴시보다 훨씬 크게 나타난다. 예를 들어(설명용 숫자) 요청 대부분이 50ms 안에 끝나는데 상위 1% 요청이 5초를 소요한다고 하자. 평균은 약 100ms(0.99 × 50ms + 0.01 × 5,000ms ≈ 99.5ms)라서 지표로는 그럭저럭 괜찮아 보인다. 하지만 트래픽이 몰릴 때 그 1%가 전체 사용자 경험을 망가뜨린다.

꼬리가 1%뿐이어도 사용자가 겪는 비율은 더 크다. 화면 하나를 그리려고 쿼리 10개를 부른다면, 그중 하나라도 느린 1%에 걸릴 확률은 1 - 0.99<sup>10</sup> ≈ 9.6%다(각 쿼리가 서로 독립이라고 단순하게 가정한 계산). 사용자는 열 번에 한 번꼴로 느린 화면을 본다.

### 위험 2. 커넥션을 오래 붙잡는다

커넥션(connection)은 애플리케이션과 DB 사이에 열어 둔 통신 통로다. 연결을 새로 맺는 데 시간이 들어서, 애플리케이션은 보통 커넥션 풀(connection pool)에 커넥션을 미리 몇 개 만들어 두고 쿼리를 보낼 때마다 빌렸다가 돌려준다.

DB 커넥션은 제한된 자원이다. 슬로우 쿼리가 실행되는 동안 해당 커넥션은 점유 상태가 유지된다. 동시에 여러 슬로우 쿼리가 발생하면 커넥션 풀이 고갈되고, 새 요청이 커넥션을 획득하지 못해 타임아웃이 발생한다.

![커넥션 풀 고갈 과정: 느린 쿼리가 커넥션을 모두 붙잡자 새 요청이 대기하다 타임아웃된다](/images/study-db-optimization/01-pool-exhaustion-light.png)
![커넥션 풀 고갈 과정: 느린 쿼리가 커넥션을 모두 붙잡자 새 요청이 대기하다 타임아웃된다](/images/study-db-optimization/01-pool-exhaustion-dark.png)

그림은 커넥션 4개짜리 풀과 짧은 대기 한도로 단순하게 그린 것이다. 느린 쿼리 네 개가 커넥션을 하나씩 차지하자, 그사이에 들어온 요청은 빈 커넥션을 얻지 못하고 기다리다 한도를 넘겨 실패한다. 장애로 번지는 과정을 실제 기본값과 함께 따라가 보자. 숫자는 스프링 부트의 기본 커넥션 풀인 HikariCP의 기본값(풀 크기 10개, 커넥션 대기 30초)을 썼다.

1. 평소에는 쿼리가 수 ms 만에 끝난다. 쿼리 하나가 5ms라면 커넥션 10개로 초당 2,000건(10 × 1,000ms ÷ 5ms)을 처리한다.
2. 5초 걸리는 쿼리가 몰려 들어와 커넥션 10개를 모두 차지한다. 그 5초 동안 풀에는 빈 커넥션이 없다.
3. 새 요청은 빈 커넥션을 기다린다. HikariCP는 `connectionTimeout`(기본 30초)만큼 기다려도 커넥션을 얻지 못하면 예외를 던진다.
4. 기다리는 동안 그 요청을 처리하던 스레드도 묶여 있다. 스레드가 바닥나면 DB를 쓰지 않는 요청까지 응답하지 못한다.
5. 응답이 늦으니 사용자가 새로 고치고 클라이언트가 재시도한다. 같은 느린 쿼리가 또 들어와 상황이 더 나빠진다.

풀 크기를 무작정 키운다고 해결되지 않는다. DB가 동시에 처리할 수 있는 양에도 한계가 있어서, 커넥션만 늘리면 느린 쿼리가 DB 자체를 더 바쁘게 만든다. 커넥션 풀의 구조와 설정은 [8장 커넥션 관리](/study/db-optimization/08-connection-pool)와 [데이터베이스 54장](/study/database/54-connection-pool)에서 다룬다.

### 위험 3. 락을 오래 잡는다

락(lock, 잠금)은 여러 트랜잭션이 같은 데이터를 동시에 고쳐 꼬이지 않도록 "지금 내가 쓰는 중"이라고 걸어 두는 표시다. 트랜잭션은 커밋이나 롤백으로 끝날 때까지 잡은 락을 대부분 놓지 않는다.

슬로우 쿼리가 테이블이나 행 락을 오래 잡고 있으면, 다른 트랜잭션이 블로킹되어 연쇄적인 지연이 발생한다. 블로킹(blocking)은 락이 풀릴 때까지 다음 일을 못 하고 멈춰 기다리는 상태다.

특히 인덱스를 못 타는 `UPDATE`, `DELETE`가 위험하다. MySQL 매뉴얼은 InnoDB에서 알맞은 인덱스가 없어 테이블 전체를 훑는 문장이 테이블의 모든 행을 잠가, 다른 사용자의 `INSERT`까지 막는다고 설명한다(기본 격리 수준인 REPEATABLE READ 기준). 기다리는 쪽은 `innodb_lock_wait_timeout`(MySQL 8.4 기본값 50초)이 지나면 오류를 받는다. 락의 종류와 동작은 [데이터베이스 49장](/study/database/49-locks)에서 다룬다.

정리하면, 느린 쿼리는 사용자 한 명을 느리게 하는 데서 끝나지 않는다. 꼬리 응답 시간, 커넥션, 락을 통해 서비스 전체에 영향을 준다. 그래서 느린 쿼리를 미리 찾아 두는 장치가 필요하다.

## 2. MySQL 슬로우 쿼리 로그

이 절에서는 MySQL이 느린 쿼리를 파일에 기록하게 만드는 설정, 기록 한 건을 읽는 법, 그리고 수많은 기록을 쿼리 종류별로 묶어 주는 pt-query-digest를 본다.

### 설정

슬로우 쿼리 로그는 기본으로 꺼져 있다(MySQL 8.4 기본값 `slow_query_log = OFF`). 먼저 켜야 기록이 쌓인다. 주요 변수는 네 개다.

| 변수 | 뜻 | MySQL 8.4 기본값 |
|---|---|---|
| `slow_query_log` | 슬로우 쿼리 로그를 켤지 정한다 | `OFF` |
| `long_query_time` | 기준 시간(초). 이보다 오래 걸린 쿼리를 기록한다. 마이크로초 단위까지 정할 수 있다 | `10` |
| `log_queries_not_using_indexes` | 인덱스로 행을 찾지 못한 쿼리도 시간과 상관없이 기록한다 | `OFF` |
| `slow_query_log_file` | 로그 파일 경로 | 데이터 디렉터리의 `호스트이름-slow.log` |

설정은 `my.cnf` 또는 런타임에서 한다. 런타임 설정은 서버를 끄지 않고 바로 바꾸는 방법이고, `my.cnf`는 서버가 시작할 때 읽는 설정 파일이다.

```sql
-- 런타임 설정
SET GLOBAL slow_query_log = 'ON';
SET GLOBAL long_query_time = 1;          -- 1초 초과 쿼리 기록
SET GLOBAL log_queries_not_using_indexes = 'ON';  -- 인덱스 미사용 쿼리도 기록
SET GLOBAL slow_query_log_file = '/var/log/mysql/slow.log';
```

- `SET GLOBAL`은 서버 전체에 적용되는 값(전역 값)을 바꾼다.
- `long_query_time = 1`은 1초보다 오래 걸린 쿼리를 남긴다는 뜻이다. `0.5`처럼 소수도 된다.
- `slow_query_log_file`은 로그를 쓸 파일이다. 이 디렉터리가 없거나 MySQL 서버 계정이 쓸 수 없으면 오류가 난다. 실제로 공식 MySQL 8.4 Docker 이미지에는 `/var/log/mysql`이 없어서 위 마지막 줄이 `ERROR 1231 (42000): Variable 'slow_query_log_file' can't be set to the value of '/var/log/mysql/slow.log'`로 실패했다.

```ini
# my.cnf
[mysqld]
slow_query_log = 1
long_query_time = 1
log_queries_not_using_indexes = 1
slow_query_log_file = /var/log/mysql/slow.log
```

`log_queries_not_using_indexes`는 실행 시간과 무관하게 인덱스를 사용하지 않는 쿼리를 모두 기록한다. 초기 진단 시 활성화하면 인덱스 누락 쿼리를 빠르게 발견할 수 있다. 실제로 MySQL 8.4.13에서 기준을 1초로 둔 채 이 변수를 켜자, 0.036초 만에 끝난 풀 테이블 스캔 쿼리도 기록됐다(아래 "로그 한 건 읽기" 절의 예). 다만 이런 쿼리가 많은 서버에서는 로그가 순식간에 커지므로 오래 켜 두지 않는다.

::: warning 헷갈리기 쉬운 점
- `SET GLOBAL`로 바꾼 값은 서버를 재시작하면 사라진다. 계속 쓸 값은 `my.cnf`에 적거나, MySQL 8.0부터 있는 `SET PERSIST long_query_time = 1;`처럼 저장한다. `SET PERSIST`는 값을 데이터 디렉터리의 `mysqld-auto.cnf`에 남겨 재시작 뒤에도 적용한다.
- `long_query_time`은 커넥션(세션)마다 따로 값을 가진다. 세션 값은 연결할 때 전역 값을 복사해 정해지므로, 전역 값을 바꿔도 이미 열려 있던 커넥션은 예전 기준을 계속 쓴다. 커넥션 풀은 커넥션을 오래 열어 두므로, 새 기준이 바로 반영되지 않는 것처럼 보일 수 있다.
:::

### 그 밖의 슬로우 로그 변수 (심화)

::: info 처음 읽는다면
이 절은 로그 양을 조절하거나 더 자세히 남길 때 필요한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

| 변수 | 뜻 | MySQL 8.4 기본값 |
|---|---|---|
| `min_examined_row_limit` | 살펴본 행이 이 수보다 적은 쿼리는 기록하지 않는다 | `0` |
| `log_throttle_queries_not_using_indexes` | 인덱스 없이 실행된 쿼리를 분당 몇 개까지 기록할지 정한다. `0`은 제한 없음 | `0` |
| `log_slow_admin_statements` | `ALTER TABLE`, `CREATE INDEX` 같은 관리용 문장도 기록할지 정한다 | `OFF` |
| `log_slow_extra` | `Thread_id`, `Bytes_sent`, `Read_key` 같은 추가 항목을 파일 로그에 더 쓴다 | `OFF` |
| `log_output` | 로그를 파일(`FILE`)에 쓸지, 테이블(`TABLE`, `mysql.slow_log`)에 쓸지 정한다 | `FILE` |

MySQL은 쿼리를 슬로우 쿼리 로그에 쓸지 다음 순서로 판단한다(MySQL 8.4 매뉴얼의 슬로우 쿼리 로그 설명).

1. 관리용 문장이 아니어야 한다. 관리용 문장이면 `log_slow_admin_statements`가 켜져 있어야 한다.
2. `long_query_time` 이상 걸렸어야 한다. 또는 `log_queries_not_using_indexes`가 켜져 있고 인덱스로 행을 찾지 않은 쿼리여야 한다.
3. 살펴본 행이 `min_examined_row_limit` 이상이어야 한다.
4. `log_throttle_queries_not_using_indexes` 제한에 걸려 생략되지 않아야 한다.

`log_throttle_queries_not_using_indexes`에 양수를 주면, 인덱스 없는 쿼리가 처음 기록된 때부터 60초 동안 그 수만큼만 기록하고 나머지는 건너뛴다. 60초가 끝나면 건너뛴 쿼리 수와 걸린 시간 합계를 요약 한 줄로 남긴다.

### 슬로우 쿼리 로그 한 건 읽기

기록이 어떻게 생겼는지 보자. 아래는 MySQL 8.4.13에서 `long_query_time = 1`, `log_queries_not_using_indexes = ON`으로 두고 얻은 실제 기록 두 건이다. 첫 번째는 1.2초를 쉬는 `SLEEP`이라 기준 1초를 넘었고, 두 번째는 0.036초로 기준에 한참 못 미치지만 인덱스 없이 테이블 전체를 훑어 기록됐다.

```text
# Time: 2026-11-03T08:29:37.159727Z
# User@Host: root[root] @ localhost []  Id:    13
# Query_time: 1.211761  Lock_time: 0.000000 Rows_sent: 1  Rows_examined: 1
use o01;
SET timestamp=1793694575;
SELECT SLEEP(1.2);
# Time: 2026-11-03T08:29:49.567363Z
# User@Host: root[root] @ localhost []  Id:    14
# Query_time: 0.036100  Lock_time: 0.000001 Rows_sent: 1  Rows_examined: 200000
SET timestamp=1793694589;
SELECT id FROM orders WHERE YEAR(created_at) = 2024 AND amount = 1234;
```

| 항목 | 뜻 |
|---|---|
| `Time` | 기록을 쓴 시각. 기본은 UTC(협정 세계시)다 |
| `User@Host` | 쿼리를 보낸 계정과 접속한 곳. `Id`는 커넥션 번호다 |
| `Query_time` | 실행 시간(초) |
| `Lock_time` | 락을 얻는 데 걸린 시간(초). 처음 락을 얻는 시간은 기준 시간과 비교하는 실행 시간에 넣지 않는다 |
| `Rows_sent` | 클라이언트에 돌려준 행 수 |
| `Rows_examined` | 결과를 만들려고 서버가 살펴본 행 수 |
| `SET timestamp` | 쿼리가 시작된 시각(유닉스 시간, 초 단위). 1793694589는 2026-11-03 08:29:49 UTC다 |

가장 먼저 볼 곳은 `Rows_examined`와 `Rows_sent`의 차이다. 두 번째 기록은 1행을 돌려주려고 200,000행을 살펴봤다. 테이블 전체를 훑었다는 뜻이고, 인덱스가 있어도 못 탔을 가능성이 크다. 이 쿼리가 왜 인덱스를 못 탔는지는 [2장 인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used)에서 다룬다.

로그는 쿼리가 끝나고 락을 모두 놓은 뒤에 쓰인다. 그래서 로그에 적힌 순서가 실제로 실행된 순서와 다를 수 있다.

### pt-query-digest로 분석

로그에는 쿼리가 한 건씩 쌓인다. 하루치 로그에는 같은 쿼리가 값만 바뀐 채 수만 번 들어 있기도 해서, 눈으로 훑어서는 무엇이 문제인지 알 수 없다. 묶어서 세는 도구가 필요하다.

Percona Toolkit의 pt-query-digest는 슬로우 쿼리 로그를 집계하여 우선순위를 매겨준다. Percona Toolkit은 Percona라는 회사가 만든 MySQL 운영용 명령줄 도구 모음이다. pt-query-digest가 하는 일은 두 가지다.

1. 쿼리를 지문(fingerprint)으로 묶는다. 숫자와 따옴표 안의 값을 `?`로 바꾸고, 공백을 하나로 줄이고, 소문자로 바꾼다. 그러면 값만 다른 쿼리가 같은 모양이 된다.
2. 묶음마다 호출 수, 총 시간, 평균 시간 같은 통계를 내고, 기본으로 총 실행 시간(`Query_time:sum`)이 큰 순서로 줄 세운다.

| 로그에 남은 쿼리 | 지문 |
|---|---|
| `SELECT * FROM orders WHERE user_id = 7` | `select * from orders where user_id = ?` |
| `SELECT * FROM orders WHERE user_id = 1523` | `select * from orders where user_id = ?` |
| `SELECT * FROM products WHERE name LIKE '%Watch 7%'` | `select * from products where name like ?` |

```bash
# 기본 분석
pt-query-digest /var/log/mysql/slow.log

# 최근 1시간 로그만 분석
pt-query-digest --since 3600 /var/log/mysql/slow.log

# 상위 10개 쿼리만 출력
pt-query-digest --limit 10 /var/log/mysql/slow.log
```

- `--since 3600`은 "지금부터 3600초 전 이후"의 기록만 읽는다. `1h`, `2d`처럼 단위를 붙여도 되고(`s`, `m`, `h`, `d`), `2026-11-01` 같은 날짜도 된다.
- `--limit 10`은 상위 10개 묶음만 보여 준다. 기본값은 `95%:20`으로, 총 시간의 95%를 채울 때까지 또는 20개까지 보여 준다.

<strong>출력 예시</strong>

아래는 설명용 숫자로 만든 예시다. 최신 버전(3.7.2)은 Query ID를 32자리로 보여 주는 등 모양이 조금 다르다. 실제로 돌린 결과는 아래 "직접 돌려 본 결과" 절에 있다.

```
# Profile
# Rank Query ID           Response time  Calls  R/Call  V/M   Item
# ==== ================== ============== ====== ======= ===== ====
#    1 0xA9E4D1B2C3F5E6A7  128.3231 42.3%   1523  0.0842  0.14  SELECT orders
#    2 0xB1C2D3E4F5A6B7C8   87.1092 28.7%    342  0.2547  0.31  SELECT products
#    3 0xC2D3E4F5A6B7C8D9   45.2341 14.9%   4821  0.0094  0.05  UPDATE user_sessions
```

각 컬럼의 의미는 다음과 같다.

| 컬럼 | 설명 |
|------|------|
| Rank | 총 응답 시간 기준 순위 |
| Query ID | 쿼리 지문으로 만든 해시값. 같은 지문이면 같은 ID다 |
| Response time | 해당 쿼리 패턴의 누적 실행 시간 및 비율 |
| Calls | 해당 기간 동안의 총 실행 횟수 |
| R/Call | 호출당 평균 응답 시간 (초) |
| V/M | 분산/평균 비율 (높을수록 실행 시간 편차가 크다) |
| Item | 쿼리 종류와 대상 테이블 |

1번 줄을 읽어 보자. `SELECT orders` 모양의 쿼리가 1,523번 실행됐고, 한 번에 평균 0.0842초 걸려 모두 128.3231초를 썼다. 분석한 전체 시간의 42.3%다. 실제로 1,523 × 0.0842 ≈ 128.2초로, Response time은 Calls × R/Call과 거의 같다.

V/M(variance-to-mean ratio)은 실행 시간의 분산을 평균으로 나눈 값이다. 0에 가까우면 매번 비슷하게 걸리고, 클수록 어떤 때는 빠르고 어떤 때는 느리다.

<strong>해석 포인트</strong>

- Response time 비율이 높은 쿼리를 먼저 최적화한다.
- Calls가 많은데 R/Call이 낮더라도 누적 시간이 크면 우선순위가 높다.
- V/M이 높은 쿼리는 특정 파라미터 값에서만 느린 경우가 많다.

예시에서 평균이 가장 느린 쿼리는 2번(0.2547초)이지만, 1위는 1번이다. 호출이 4배 넘게 많아서 총 시간이 더 크기 때문이다. 이 감각은 4절에서 그림으로 다시 본다.

### 직접 돌려 본 결과

MySQL 8.4.13 컨테이너에서 `long_query_time`을 0으로 낮춰 3초 동안 모든 쿼리를 기록한 뒤, pt-query-digest 3.7.2로 분석했다. 기준을 0으로 두면 모든 쿼리가 기록되므로 실제 운영에서는 아주 짧게만 쓴다. 보낸 쿼리는 네 종류다.

| 쿼리 | 횟수 | 성격 |
|---|---|---|
| `UPDATE user_sessions SET last_seen = NOW() WHERE session_id = ?` | 3,000 | 기본 키로 한 행을 고친다 |
| `SELECT * FROM orders WHERE user_id = ?` | 1,500 | 인덱스로 10행을 찾는다 |
| `SELECT * FROM products WHERE name LIKE ?` | 30 | `'%Watch 7%'` 같은 값으로 찾는다. 인덱스를 못 타고 10만 행을 훑는다 |
| `SELECT COUNT(*) FROM orders WHERE YEAR(created_at) = ? AND amount > 50000` | 10 | 인덱스를 못 타고 20만 행을 훑는다 |

```text
# Overall: 4.54k total, 6 unique, 1.51k QPS, 0.93x concurrency ___________
# Time range: 2026-11-03T08:30:27 to 2026-11-03T08:30:30
# Attribute          total     min     max     avg     95%  stddev  median
# ============     ======= ======= ======= ======= ======= ======= =======
# Exec time             3s     5us    50ms   611us     1ms     2ms   403us
# Lock time            3ms       0     2ms       0     1us    24us       0
# Rows sent         55.33k       0   1.37k   12.47    9.83  109.75       0
# Rows examine       4.79M       0 195.31k   1.08k    9.83  11.93k    0.99
# Query size       256.04k      27      76   57.73   65.89   11.93   65.89

# Profile
# Rank Query ID                            Response time Calls R/Call V/M 
# ==== =================================== ============= ===== ====== ====
#    1 0x8EC1C016D11A4401703E7C7B71360CB5   1.9299 69.5%  3000 0.0006  0.00 UPDATE user_sessions
#    2 0xFCC02444B99A1A03ACC9FDF5E487A4AE   0.5349 19.3%    30 0.0178  0.00 SELECT products
#    3 0xA220900BF30D63FE229C6A09AF3C66AC   0.1878  6.8%    10 0.0188  0.01 SELECT orders
#    4 0xF69DFF49583A694DD2EE8F6797393D7F   0.1239  4.5%  1500 0.0001  0.00 SELECT orders
#    5 0x0E7680C04FF2596BE3A3649C5FAC418D   0.0001  0.0%     1 0.0001  0.00 SELECT
#    6 0xEDBC971AEC392917AA353644DE4C4CB4   0.0000  0.0%     1 0.0000  0.00 ADMIN QUIT
```

- 맨 위 `Overall`은 전체 요약이다. 4,540개(4.54k) 쿼리, 지문 종류 6개였다.
- 1위는 한 번에 0.6ms(0.0006초)밖에 안 걸리는 `UPDATE user_sessions`다. 3,000번 불려 전체 시간의 69.5%를 차지했다. 기본 키로 한 행만 고치는 쿼리도 자주 불리면 1위가 된다.
- 한 번에 가장 오래 걸린 것은 3위(평균 0.0188초)와 2위(0.0178초)지만, 호출이 적어 총 시간은 1위보다 작다.
- 4위는 1,500번 불렸어도 인덱스를 잘 타서 평균 0.1ms라 4.5%에 그쳤다.

::: details 쿼리별 상세 보고서 읽기 (2위 쿼리, 실제 출력)
Profile 아래에는 쿼리마다 상세 보고서가 붙는다. 2위 `LIKE` 쿼리의 보고서를 줄여서 옮긴다.

```text
# Query 2: 10 QPS, 0.18x concurrency, ID 0xFCC02444B99A1A03ACC9FDF5E487A4AE at byte 10799
# Scores: V/M = 0.00
# Attribute    pct   total     min     max     avg     95%  stddev  median
# ============ === ======= ======= ======= ======= ======= ======= =======
# Count          0      30
# Exec time     19   535ms    15ms    35ms    18ms    24ms     4ms    16ms
# Lock time      0    14us       0     2us       0     1us       0       0
# Rows sent     73  40.67k   1.35k   1.37k   1.36k   1.33k       0   1.33k
# Rows examine  59   2.86M  97.66k  97.66k  97.66k  97.66k       0  97.66k
# Query size     0   1.46k      50      50      50      50       0      50
# Query_time distribution
#   1us
#  10us
# 100us
#   1ms
#  10ms  ################################################################
# 100ms
#    1s
#  10s+
SELECT * FROM products WHERE name LIKE '%Watch 7%'\G
```

- `pct`는 이 쿼리가 전체에서 차지하는 비율, `total`은 합계다. 그 오른쪽은 한 번 실행 기준의 최솟값, 최댓값, 평균, 95% 값, 표준편차, 중앙값이다.
- `Rows examine`의 평균이 97.66k, `Rows sent`의 평균이 1.36k다. pt-query-digest의 k는 1,024 단위라서 97.66k는 100,000행이다. 1,360행쯤 돌려주려고 매번 상품 10만 행을 전부 살펴봤다는 뜻이다.
- `Query_time distribution`은 실행 시간 분포 막대다. 칸은 10배 단위(1us, 10us, 100us, ...)이고, 이 쿼리는 모두 10ms 칸에 몰려 있다. 막대가 여러 칸에 넓게 퍼져 있으면 V/M도 크다.
- 맨 아래에는 이 지문에 속한 실제 쿼리 하나가 예로 붙는다. 이 쿼리를 그대로 `EXPLAIN`에 넣어 보면 된다.
:::

정리하면, MySQL에서는 슬로우 쿼리 로그로 느린 쿼리를 모으고, pt-query-digest로 같은 모양끼리 묶어 총 시간 순으로 본다. 쿼리별로는 `Rows examine`과 `Rows sent`의 차이가 첫 번째 단서다.

### MySQL 안의 누적 통계: performance_schema (심화)

::: info 처음 읽는다면
이 절은 로그 파일 없이 MySQL 서버 안에서 바로 통계를 보는 방법이다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

MySQL에도 다음 절의 pg_stat_statements와 비슷한 누적 통계가 있다. `performance_schema`(MySQL 8.4에서 기본으로 켜져 있다)의 `events_statements_summary_by_digest` 테이블은 쿼리 지문(digest)별로 호출 수와 시간 합계를 모은다. 시간 컬럼의 단위는 피코초(1조분의 1초)라서 `1e12`로 나눠 초로 바꾼다.

```sql
SELECT COUNT_STAR AS calls,
       ROUND(SUM_TIMER_WAIT/1e12, 3) AS total_s,
       ROUND(AVG_TIMER_WAIT/1e12, 4) AS avg_s,
       SUM_ROWS_EXAMINED AS rows_examined,
       SUM_ROWS_SENT AS rows_sent,
       SUM_NO_INDEX_USED AS no_index,
       LEFT(DIGEST_TEXT, 60) AS digest_text
FROM performance_schema.events_statements_summary_by_digest
WHERE SCHEMA_NAME = 'o01'
ORDER BY SUM_TIMER_WAIT DESC
LIMIT 5;
```

`SUM_NO_INDEX_USED`는 인덱스 없이 실행된 횟수다. 로그를 켜지 않아도 바로 볼 수 있다는 장점이 있지만, 서버를 재시작하면 통계가 비고 실제 값이 담긴 개별 기록은 남지 않는다. 그래서 둘을 함께 쓰는 경우가 많다.

## 3. PostgreSQL pg_stat_statements

이 절에서는 PostgreSQL에서 쿼리별 누적 통계를 모으는 pg_stat_statements를 설치하고, 총 시간과 I/O 기준으로 상위 쿼리를 뽑는 법을 본다.

먼저 두 방식의 차이를 그림으로 보자. MySQL 슬로우 쿼리 로그는 기준을 넘은 쿼리를 한 건씩 파일에 쓰고, 분석은 나중에 도구로 한다. pg_stat_statements는 서버가 모든 쿼리를 지문별로 바로 합산해 메모리에 들고 있다가, SQL로 조회하면 결과 표로 보여 준다.

![MySQL 슬로우 쿼리 로그와 PostgreSQL pg_stat_statements의 수집 방식 비교](/images/study-db-optimization/01-log-vs-stats-light.png)
![MySQL 슬로우 쿼리 로그와 PostgreSQL pg_stat_statements의 수집 방식 비교](/images/study-db-optimization/01-log-vs-stats-dark.png)

### 설치

`pg_stat_statements`는 PostgreSQL 배포판에 함께 들어 있는 확장(extension, PostgreSQL에 기능을 더하는 추가 모듈)이다. 따로 내려받지는 않지만 켜는 작업이 필요하다. `postgresql.conf`에 다음을 추가하고 재시작한다.

```ini
# postgresql.conf
shared_preload_libraries = 'pg_stat_statements'
pg_stat_statements.max = 10000
pg_stat_statements.track = all
```

| 설정 | 뜻 | PostgreSQL 18 기본값 |
|---|---|---|
| `shared_preload_libraries` | 서버가 시작할 때 미리 올릴 라이브러리. pg_stat_statements는 공유 메모리가 필요해서 여기에 넣어야 하고, 넣거나 뺄 때 서버를 재시작해야 한다 | 빈 값 |
| `pg_stat_statements.max` | 통계를 모을 쿼리 종류(지문)의 최대 수. 넘치면 가장 덜 실행된 것부터 버린다. 서버 시작 때만 바꿀 수 있다 | `5000` |
| `pg_stat_statements.track` | `top`은 클라이언트가 직접 보낸 문장만, `all`은 함수 안에서 실행된 문장까지 센다. `none`은 끈다 | `top` |

같은 설정 파일의 `compute_query_id`(쿼리 지문 계산)는 기본값 `auto`로 두면 pg_stat_statements가 켜질 때 자동으로 동작한다.

```sql
-- 확장 활성화 (데이터베이스별 1회)
CREATE EXTENSION IF NOT EXISTS pg_stat_statements;
```

"데이터베이스별 1회"라는 말은 조회용 뷰를 그 데이터베이스에 만든다는 뜻이다. 통계 자체는 서버 전체의 모든 데이터베이스에서 모은다. 통계를 보고 싶은 데이터베이스마다 한 번씩 `CREATE EXTENSION`을 실행하면 된다.

자주 하는 실수는 `shared_preload_libraries`를 빼먹는 것이다. 이때 `CREATE EXTENSION`은 성공하지만, 뷰를 조회하면 PostgreSQL 18에서 다음 오류가 난다.

```text
ERROR:  pg_stat_statements must be loaded via "shared_preload_libraries"
```

### 주요 컬럼

`pg_stat_statements` 뷰에는 50개가 넘는 컬럼이 있다. 처음에는 아래만 알면 된다. 시간 단위는 모두 밀리초(ms)다.

| 컬럼 | 뜻 |
|---|---|
| `queryid` | 쿼리 지문의 해시값 |
| `query` | 대표 쿼리 문장. 상수는 `$1`, `$2`처럼 바뀌어 있다 |
| `calls` | 실행 횟수 |
| `total_exec_time` | 실행 시간 합계 |
| `mean_exec_time` | 평균 실행 시간 |
| `stddev_exec_time` | 실행 시간의 표준편차 |
| `min_exec_time`, `max_exec_time` | 가장 짧은, 가장 긴 실행 시간 |
| `rows` | 돌려주거나 바꾼 행 수의 합계 |
| `shared_blks_hit` | 공유 버퍼(PostgreSQL의 메모리 캐시)에서 찾은 블록 수 |
| `shared_blks_read` | 공유 버퍼에 없어 밖에서 읽어 온 블록 수 |
| `stats_since` | 이 쿼리의 통계를 모으기 시작한 시각 |

블록은 PostgreSQL이 데이터를 읽고 쓰는 단위(기본 8KB)다. 버전에 따라 이름이 다르니 옛 글의 쿼리를 그대로 쓸 때 주의한다. PostgreSQL 12까지는 `total_time`, `mean_time`이었고 13부터 `total_exec_time`, `mean_exec_time`이다(계획 시간 `total_plan_time`이 따로 생겼다). 17부터는 `blk_read_time`이 `shared_blk_read_time`으로 바뀌었다.

### 핵심 쿼리

<strong>total_exec_time 기준 TOP 10 쿼리</strong>

```sql
SELECT
    round(total_exec_time::numeric, 2)   AS total_exec_ms,
    round(mean_exec_time::numeric, 2)    AS mean_exec_ms,
    round(stddev_exec_time::numeric, 2)  AS stddev_exec_ms,
    calls,
    round((total_exec_time / sum(total_exec_time) OVER () * 100)::numeric, 2) AS pct,
    query
FROM pg_stat_statements
ORDER BY total_exec_time DESC
LIMIT 10;
```

- `round(x::numeric, 2)`는 소수 둘째 자리까지 반올림한다. `::numeric`은 `round`가 소수 자릿수를 받을 수 있게 숫자 타입을 바꾸는 표기다.
- `sum(total_exec_time) OVER ()`는 윈도우 함수로, 모든 행의 합계를 행마다 붙여 준다. 각 쿼리 시간을 합계로 나눠 백분율(`pct`)을 만든다.
- `ORDER BY total_exec_time DESC LIMIT 10`은 총 시간이 큰 순서로 10개만 보여 준다.

실제로 돌려 보자. PostgreSQL 18 컨테이너에서 pgbench(PostgreSQL에 들어 있는 부하 측정 도구)로 20초 동안 클라이언트 8개가 기본 거래 시나리오를 돌렸다. 시나리오는 계좌, 창구 직원, 지점 잔액을 고치는 `UPDATE` 세 개와 조회, 기록 `INSERT`로 되어 있다. 그 뒤 일부러 느린 `LIKE` 검색을 5번 돌렸다. 결과의 `query` 칸은 지면 때문에 앞부분만 옮겼고, `BEGIN`, `END` 같은 아래 4행은 뺐다.

| total_exec_ms | mean_exec_ms | stddev_exec_ms | calls | pct | query |
|---:|---:|---:|---:|---:|---|
| 23072.90 | 0.27 | 3.80 | 83977 | 54.82 | `UPDATE pgbench_branches SET bbalance = bbalance + $1 WHERE bid = $2` |
| 11054.64 | 0.13 | 1.15 | 83977 | 26.26 | `UPDATE pgbench_accounts SET abalance = abalance + $1 WHERE aid = $2` |
| 4063.62 | 0.05 | 0.58 | 83977 | 9.65 | `UPDATE pgbench_tellers SET tbalance = tbalance + $1 WHERE tid = $2` |
| 3123.65 | 624.73 | 534.41 | 5 | 7.42 | `SELECT count(*) FROM pgbench_accounts WHERE filler LIKE $1` |
| 387.79 | 0.00 | 0.04 | 83977 | 0.92 | `SELECT abalance FROM pgbench_accounts WHERE aid = $1` |
| 358.76 | 0.00 | 0.07 | 83977 | 0.85 | `INSERT INTO pgbench_history (tid, bid, aid, delta, mtime) VALUES ($1, ...` |

- 쿼리의 값 자리가 `$1`, `$2`로 바뀌어 있다. 값만 다른 쿼리 83,977개가 한 줄로 묶였다는 뜻이다.
- 1위 `UPDATE pgbench_branches`는 평균 0.27ms로 빠르지만 83,977번 불려 총 23초, 전체의 54.82%다.
- 한 번에 가장 느린 `LIKE` 검색(평균 624.73ms)은 5번만 불려 7.42%로 4위다.

<strong>I/O 병목 쿼리 식별</strong>

I/O(입출력)는 디스크 같은 저장 장치에서 데이터를 읽고 쓰는 일이다. 메모리에서 찾으면 빠르고, 밖에서 읽어 와야 하면 느리다.

```sql
SELECT
    calls,
    round(mean_exec_time::numeric, 2) AS mean_exec_ms,
    shared_blks_hit,
    shared_blks_read,
    round(shared_blks_read::numeric / nullif(calls, 0), 2) AS blks_read_per_call,
    query
FROM pg_stat_statements
WHERE shared_blks_read > 0
ORDER BY blks_read_per_call DESC
LIMIT 10;
```

- `shared_blks_read / calls`는 한 번 실행할 때 밖에서 읽어 온 블록 수다.
- `nullif(calls, 0)`은 `calls`가 0이면 NULL을 돌려줘서 0으로 나누는 오류를 막는다.

같은 실험의 결과다(`query` 칸은 줄였다).

| calls | mean_exec_ms | shared_blks_hit | shared_blks_read | blks_read_per_call | query |
|---:|---:|---:|---:|---:|---|
| 5 | 624.73 | 63967 | 19378 | 3875.60 | `SELECT count(*) FROM pgbench_accounts WHERE filler LIKE $1` |
| 1 | 0.29 | 66 | 1 | 1.00 | `vacuum pgbench_tellers` |
| 83977 | 0.13 | 579841 | 26120 | 0.31 | `UPDATE pgbench_accounts SET abalance = abalance + $1 WHERE aid = $2` |
| 83977 | 0.27 | 444209 | 4 | 0.00 | `UPDATE pgbench_branches SET bbalance = bbalance + $1 WHERE bid = $2` |

`LIKE` 검색은 한 번 실행에 평균 3,875.6블록(약 30MB)을 밖에서 읽었다. 계좌 100만 행을 처음부터 끝까지 훑었기 때문이다. 반대로 총 시간 1위인 `UPDATE pgbench_branches`는 밖에서 읽은 블록이 거의 없다. 이 쿼리의 시간은 I/O가 아니라 다른 데서(아래 해석 절의 락 대기) 나왔다는 단서다.

`shared_blks_read`가 운영체제의 파일 캐시에서 온 것일 수도 있어서, 이 값만으로 디스크를 정말 읽었다고 단정할 수는 없다. 그래도 "메모리 캐시에 없어서 밖에서 가져왔다"는 신호로는 충분하다.

### mean_exec_time 해석

`mean_exec_time`은 단순 평균이므로 편차가 큰 쿼리를 잡아내지 못할 수 있다. `stddev_exec_time`을 함께 확인한다.

- `mean_exec_time`이 낮아도 `calls`가 매우 크면 `total_exec_time`이 크다.
- `stddev_exec_time / mean_exec_time`(CV) 값이 크면 특정 입력값에서만 느린 쿼리다.
- `shared_blks_read`가 큰 쿼리는 캐시 히트율이 낮아 디스크 I/O가 병목이다.

CV(coefficient of variation, 변동 계수)는 표준편차를 평균으로 나눈 값이다. 평균에 비해 들쭉날쭉한 정도를 나타낸다. 실험 결과로 읽어 보자.

- `UPDATE pgbench_branches`: 평균 0.27ms, 표준편차 3.80ms로 CV가 약 14다. 대부분 0.1ms 안팎에 끝나지만 가끔 수십 ms씩 걸렸다는 뜻이다. 지점 행은 10개뿐인데 클라이언트 8개가 번갈아 같은 행을 고치므로, 앞 트랜잭션의 락을 기다린 시간이 섞였다고 볼 수 있다. 같은 모양의 `UPDATE pgbench_tellers`(행 100개)는 평균 0.05ms로 더 짧았다.
- `LIKE` 검색: 평균 624.73ms, 표준편차 534.41ms다. 첫 실행은 데이터를 밖에서 읽어 느렸고, 그 뒤로는 메모리에 올라온 데이터를 읽어 빨랐다.

그래서 CV가 클 때 원인은 특정 입력값만이 아니다. 데이터가 한쪽 값에 몰린 경우, 락 대기, 캐시에 있느냐 없느냐, 값에 따라 바뀌는 실행 계획까지 함께 의심한다.

통계를 초기화하려면 아래를 실행한다.

```sql
SELECT pg_stat_statements_reset();
```

인자 없이 부르면 서버 전체의 통계를 모두 지운다. 기본으로 슈퍼유저만 실행할 수 있다. 개선 전후를 비교할 때 유용하지만, 다른 사람이 같은 통계로 모니터링하고 있을 수 있으니 지우기 전에 결과를 따로 저장해 둔다.

## 4. 무엇부터 고칠까: 우선순위 정하기

수집한 목록에는 쿼리가 수십, 수백 개 있다. 시간은 한정되어 있으니 순서를 정해야 한다. 결론부터 말하면 "총 시간이 큰 쿼리부터" 본다.

![호출 수와 평균 시간을 곱한 면적이 총 실행 시간이다](/images/study-db-optimization/01-total-time-area-light.png)
![호출 수와 평균 시간을 곱한 면적이 총 실행 시간이다](/images/study-db-optimization/01-total-time-area-dark.png)

그림은 2절 출력 예시의 세 쿼리를 사각형으로 그린 것이다. 가로가 호출 수, 세로가 평균 시간이라 면적이 총 시간이다. 평균이 가장 긴 `SELECT products`는 키는 크지만 폭이 좁고, 가장 자주 불린 `UPDATE user_sessions`는 폭은 넓지만 납작하다. 면적이 가장 큰 것은 둘 다 아닌 `SELECT orders`다.

총 시간을 먼저 보는 이유는 DB가 실제로 쓴 시간의 합이기 때문이다. 예시의 1위 쿼리를 평균 0.0842초에서 10분의 1로 줄이면 128초 가운데 약 115초를 되찾는다. 같은 비율로 2위를 줄이면 약 78초다.

순서를 정하는 기준을 정리하면 다음과 같다.

1. 총 시간(호출 수 × 평균)이 큰 쿼리부터 본다. 줄였을 때 DB가 되찾는 시간이 가장 크다.
2. 평균이 큰 쿼리 가운데 사용자가 기다리는 화면의 쿼리, 타임아웃에 가까운 쿼리를 함께 챙긴다. 총 시간이 작아도 한 번 걸리면 커넥션을 오래 붙잡는다.
3. 편차가 큰 쿼리(V/M, `stddev_exec_time / mean_exec_time`)는 가끔 장애를 일으키므로 따로 표시해 둔다.
4. 비슷한 순위라면 고치기 쉬운 것부터 한다. `Rows_examined`가 `Rows_sent`보다 훨씬 큰 쿼리는 인덱스 하나로 끝나는 경우가 많다([2장](/study/db-optimization/02-index-not-used)).
5. 짧은 쿼리가 비정상적으로 많이 불리면 N+1 문제를 의심한다([3장](/study/db-optimization/03-n-plus-one)).

::: tip 평균과 총 시간
평균은 "사용자 한 명이 느끼는 느림"이고, 총 시간은 "DB가 그 쿼리에 쓴 시간"이다. 둘 다 보되, 순서는 총 시간으로 먼저 정한다.
:::

## 5. 진단 프로세스

이 절에서는 지금까지 본 도구를 하나의 흐름으로 묶는다. 슬로우 쿼리 진단은 일회성이 아닌 반복 사이클로 운영해야 한다. 하나를 고치면 다음 순위의 쿼리가 1위로 올라오고, 데이터가 늘거나 기능이 추가되면 새 느린 쿼리가 생기기 때문이다.

![슬로우 쿼리 진단 사이클: 수집, 식별, EXPLAIN ANALYZE, 원인 파악, 개선, 재측정](/images/study-db-optimization/01-diagnosis-cycle-light.png)
![슬로우 쿼리 진단 사이클: 수집, 식별, EXPLAIN ANALYZE, 원인 파악, 개선, 재측정](/images/study-db-optimization/01-diagnosis-cycle-dark.png)

### 각 단계별 체크포인트

<strong>1단계: 수집</strong>

- MySQL: `slow_query_log=ON`, `long_query_time` 1초 이하
- PostgreSQL: `pg_stat_statements` 활성화, 최소 1주일 수집

1주일을 모으는 이유는 요일마다 트래픽과 쿼리 구성이 다르기 때문이다. 월말 정산이나 주간 배치처럼 가끔 도는 쿼리도 놓치지 않으려면 그보다 길게 모으기도 한다.

<strong>2단계: 식별</strong>

- pt-query-digest Response time 상위 5개
- pg_stat_statements total_exec_time 상위 10개
- 호출 빈도 × 평균 시간의 곱으로 재정렬

마지막 줄의 "호출 빈도 × 평균 시간"이 곧 총 시간이다. 평균 시간만으로 정렬된 목록(예: 느린 쿼리만 모은 대시보드)을 받았다면 이 곱으로 다시 줄 세운다. 4절의 기준도 여기서 함께 쓴다.

<strong>3단계: EXPLAIN ANALYZE</strong>

[데이터베이스 41장 EXPLAIN 읽기](/study/database/41-explain)에서 EXPLAIN 기초를, [42장 예상 말고 실제: EXPLAIN ANALYZE](/study/database/42-explain-analyze)에서 EXPLAIN ANALYZE 읽는 법을 다룬다. EXPLAIN만으로는 예측값이고, EXPLAIN ANALYZE를 실행해야 실제 row 수와 실행 시간을 확인할 수 있다.

```sql
-- MySQL
EXPLAIN ANALYZE SELECT * FROM orders WHERE user_id = 1 AND status = 'PENDING';

-- PostgreSQL
EXPLAIN (ANALYZE, BUFFERS, FORMAT TEXT) 
SELECT * FROM orders WHERE user_id = 1 AND status = 'PENDING';
```

`ANALYZE`는 실제로 실행하라는 옵션이고, PostgreSQL의 `BUFFERS`는 블록을 메모리에서 찾았는지 밖에서 읽었는지까지 보여 달라는 옵션이다. `FORMAT TEXT`는 사람이 읽는 글 형태로 출력하라는 뜻이다.

주문 20만 행이 든 실험용 `orders` 테이블(`user_id`에 인덱스가 있다)에서 실행한 실제 결과다. 먼저 MySQL 8.4다.

```text
-> Filter: (orders.`status` = 'PENDING')  (cost=5.32 rows=0.74) (actual time=6.05..6.05 rows=0 loops=1)
    -> Index lookup on orders using idx_user (user_id=1)  (cost=5.32 rows=10) (actual time=5.98..6.02 rows=10 loops=1)
```

안쪽(아래) 줄부터 읽는다. `idx_user` 인덱스로 `user_id = 1`인 10행을 찾았고(`rows=10`), 바깥 `Filter`에서 `status`를 하나씩 확인해 0행이 남았다. `rows=0.74`는 옵티마이저의 예상, `actual ... rows=0`은 실제다. `actual time=5.98..6.02`는 첫 행이 나온 시각과 마지막 행이 나온 시각(ms)이다.

같은 쿼리를 PostgreSQL 18에서 처음 실행한 결과다.

```text
 Bitmap Heap Scan on orders  (cost=4.37..42.19 rows=1 width=37) (actual time=4.634..4.647 rows=0.00 loops=1)
   Recheck Cond: (user_id = 1)
   Filter: ((status)::text = 'PENDING'::text)
   Rows Removed by Filter: 10
   Heap Blocks: exact=10
   Buffers: shared read=12
   ->  Bitmap Index Scan on idx_user  (cost=0.00..4.37 rows=10 width=0) (actual time=0.329..0.330 rows=10.00 loops=1)
         Index Cond: (user_id = 1)
         Index Searches: 1
         Buffers: shared read=2
 Planning Time: 17.559 ms
 Execution Time: 4.773 ms
```

- `Index Cond: (user_id = 1)`은 인덱스로 찾은 조건, `Filter`는 찾은 뒤 하나씩 걸러 낸 조건이다. `Rows Removed by Filter: 10`은 10행을 읽고 모두 버렸다는 뜻이다.
- `Buffers: shared read=12`는 블록 12개를 메모리 밖에서 읽었다는 뜻이다. 곧바로 한 번 더 실행하자 `shared hit=12`(12개 모두 메모리에서 찾음)로 바뀌고 실행 시간이 4.773ms에서 0.097ms로 줄었다. 같은 쿼리라도 캐시 상태에 따라 시간이 수십 배 달라진다. 개선 전후를 비교할 때 이 조건을 맞춰야 하는 이유다.

두 DBMS 모두 "인덱스로 10행을 찾은 뒤 `status`를 일일이 확인해 버렸다"는 같은 이야기를 한다. `(user_id, status)` 복합 인덱스가 있으면 처음부터 맞는 행만 찾는다. 복합 인덱스 설계는 [데이터베이스 37장](/study/database/37-index-design)에서 다룬다.

::: warning EXPLAIN ANALYZE는 진짜로 실행한다
- 10초 걸리는 쿼리는 `EXPLAIN ANALYZE`도 10초 걸린다. 운영 DB에서 느린 쿼리를 여러 번 돌리면 그 자체가 부하다.
- PostgreSQL에서 `UPDATE`, `DELETE`에 쓰면 데이터가 실제로 바뀐다. 아래처럼 트랜잭션 안에서 실행하고 되돌린다.

```sql
BEGIN;
EXPLAIN ANALYZE UPDATE orders SET status = 'CANCELED' WHERE id = 1;
ROLLBACK;
```

- MySQL 8.4에서는 단일 테이블 `UPDATE`에 `EXPLAIN ANALYZE`를 쓰면 실행하지 않고 `<not executable by iterator executor>`만 출력했다. MySQL에서는 주로 `SELECT`에 쓴다고 생각하면 된다.
:::

<strong>4단계: 원인 파악</strong>

실행 계획에서 자주 보이는 모양과 의심할 원인이다.

| 실행 계획 패턴 | 의심 원인 |
|---------------|----------|
| Full Table Scan / Seq Scan | 인덱스 없음, 인덱스 미사용 |
| Nested Loop + 큰 rows | N+1 또는 인덱스 없는 조인 |
| Hash Join + 큰 메모리 | 집계/조인 대상 데이터 과다 |
| Bitmap Heap Scan + 많은 블록 | 걸러 내는 힘이 약한 인덱스(조건에 맞는 행이 많다) |

- Full Table Scan(MySQL `type: ALL`)과 Seq Scan(PostgreSQL)은 테이블을 처음부터 끝까지 읽는 방식이다. 인덱스가 아예 없거나, 있어도 못 탄 경우다.
- Nested Loop는 바깥 테이블의 행마다 안쪽 테이블을 찾는 조인 방식이다. 안쪽에 인덱스가 없으면 행마다 전체를 훑는다. N+1은 한 쿼리의 실행 계획보다 "같은 짧은 쿼리가 수천 번 반복되는 모습"(Calls가 매우 큰 쿼리)으로 먼저 드러난다.
- Hash Join은 한쪽 테이블로 메모리에 해시 표를 만든 뒤 다른 쪽과 맞춰 보는 조인 방식이다. 다룰 데이터가 많으면 메모리를 많이 쓴다.
- Bitmap Heap Scan은 인덱스로 찾을 행의 위치를 먼저 모은 뒤 테이블을 읽는 PostgreSQL의 방식이다. 읽은 블록이 많다면 인덱스 조건에 걸리는 행이 너무 많은 것이다.

원인별로 다음에 볼 곳은 다음과 같다.

| 원인 | 볼 곳 |
|---|---|
| 인덱스가 있는데 못 탄다 | [2장 인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used) |
| 같은 쿼리가 수없이 반복된다 | [3장 N+1 쿼리 문제](/study/db-optimization/03-n-plus-one) |
| 서브쿼리, 페이징, 조인 모양이 비효율적이다 | [4장 쿼리 리팩토링](/study/db-optimization/04-query-refactoring) |
| 인덱스 자체가 없거나 컬럼 순서가 맞지 않다 | [데이터베이스 37장 어떤 인덱스를 만들까](/study/database/37-index-design) |
| 조인 방식이 이상하다 | [데이터베이스 43장 JOIN은 어떻게 실행되나](/study/database/43-join-algorithms) |

<strong>5단계: 재측정</strong>

개선 전후 `total_exec_time` 또는 평균 응답 시간을 비교한다. 단일 수치보다 p95, p99를 기준으로 판단한다.

재측정할 때는 조건을 맞춘다. 데이터 양, 캐시 상태(3단계에서 본 것처럼 첫 실행과 두 번째 실행이 수십 배 다를 수 있다), 동시에 도는 다른 부하가 같아야 비교가 된다. pg_stat_statements는 개선 직후 `pg_stat_statements_reset()`으로 지우거나, 지우기 전 값을 저장해 두고 차이를 본다. 개선이 확인되면 다음 순위 쿼리로 넘어가고, 개선되지 않았으면 3단계로 돌아간다.

## 6. 운영 DB에서 진단할 때 주의할 점

이 절에서는 진단 작업이 운영 DB를 해치지 않게 지킬 점을 모은다. 앞 절에서 하나씩 나온 내용을 한곳에 정리한 것이다.

1. 로그 양을 조절한다. `long_query_time = 0`이나 `log_queries_not_using_indexes = ON`은 로그 파일을 순식간에 키우고 디스크 쓰기를 늘린다. 짧게만 켜고 바로 되돌리며, 필요하면 `log_throttle_queries_not_using_indexes`로 분당 기록 수를 제한한다.
2. 설정을 남기는 방법을 안다. `SET GLOBAL`은 재시작하면 사라지고, 이미 열린 커넥션에는 새 `long_query_time`이 적용되지 않는다. 계속 쓸 값은 `my.cnf`나 `SET PERSIST`로 남긴다.
3. `EXPLAIN ANALYZE`는 실제로 실행한다. 느린 쿼리를 여러 번 돌리지 않는다. 가능하면 같은 데이터를 가진 레플리카(프라이머리의 데이터를 복제해 둔 서버)에서 확인하고, PostgreSQL의 DML은 `BEGIN`과 `ROLLBACK` 사이에서 실행한다.
4. 통계 초기화는 공유 자원을 건드리는 일이다. `pg_stat_statements_reset()`은 서버 전체의 통계를 지우므로 결과를 먼저 저장한다.
5. 로그는 민감 정보다. 슬로우 쿼리 로그에는 쿼리에 들어간 실제 값(이메일, 전화번호 등)이 그대로 남는다. 비밀번호는 서버가 가려서 쓰지만 나머지는 아니다. 로그 파일의 접근 권한과 보관 기간을 정한다.
6. 같은 조건에서 비교한다. 개선 전후는 같은 데이터 양과 캐시 상태에서, 평균보다 p95, p99로 비교한다.

::: tip 핵심 정리
- 슬로우 쿼리는 기준 시간(`long_query_time`, MySQL 8.4 기본 10초)을 넘은 쿼리다. 하나가 커넥션과 락을 오래 붙잡아 서비스 전체 장애로 번질 수 있다.
- MySQL은 `slow_query_log`와 pt-query-digest, PostgreSQL은 `pg_stat_statements`로 같은 모양의 쿼리를 묶어 본다.
- 우선순위는 총 시간(호출 수 × 평균)으로 먼저 정하고, 평균이 큰 쿼리와 편차가 큰 쿼리를 함께 챙긴다.
- `Rows_examined`와 `Rows_sent`의 차이, `shared_blks_read`가 원인을 찾는 첫 단서다.
- 진단은 수집 → 식별 → EXPLAIN ANALYZE → 원인 파악 → 개선 → 재측정을 반복하고, 진단 작업이 운영 DB에 부담이 되지 않게 한다.
:::

## 다음 챕터

- 다음: [2장 인덱스가 안 타는 경우: 함수, 형 변환, NOT IN, LIKE](/study/db-optimization/02-index-not-used)
