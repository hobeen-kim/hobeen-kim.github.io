---
title: "모니터링 지표: 무엇을 보고 언제 알릴까"
description: "QPS, p99 지연, 커넥션 사용률, 복제 지연, 버퍼 풀 히트율 다섯 지표를 그림과 실측으로 이해하고, Exporter와 Prometheus, Grafana로 모아 보며, 알림 피로 없이 알리는 규칙을 설계한다."
date: 2026-04-14
tags: [DB최적화, 모니터링, Grafana, Prometheus, QPS]
prev: /study/db-optimization/09-migration
next: /study/db-optimization/11-postgresql
---

# 모니터링 지표: 무엇을 보고 언제 알릴까

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) DB 모니터링에서 가장 먼저 보는 핵심 지표는?
처리량(QPS), 응답 시간의 꼬리(p99 지연), 커넥션 사용률, 복제 지연, 버퍼 풀 히트율 다섯 가지를 먼저 본다. 각각 "얼마나 바쁜가, 느린 요청은 얼마나 느린가, 연결 자리가 남았나, 복사본이 최신인가, 메모리로 충분한가"에 답한다.

| 지표 | 묻는 것 | MySQL에서 읽는 곳 | PostgreSQL에서 읽는 곳 |
|---|---|---|---|
| QPS | 얼마나 바쁜가 | `Questions` 증가량 | 트랜잭션 수(`xact_commit + xact_rollback`), 쿼리 수는 pg_stat_statements |
| p99 지연 | 느린 요청은 얼마나 느린가 | 앱의 히스토그램, performance_schema | 앱의 히스토그램 |
| 커넥션 사용률 | 연결 자리가 남았나 | `Threads_connected` ÷ `max_connections` | `pg_stat_activity` 연결 수 ÷ `max_connections` |
| 복제 지연 | 레플리카가 최신인가 | `Seconds_Behind_Source` | `replay_lag`, WAL 위치 차이 |
| 버퍼 풀 히트율 | 메모리에서 찾았나 | `Innodb_buffer_pool_reads`와 `_read_requests` | `blks_hit`와 `blks_read` |

숫자 하나보다 평소 값(기준선)과의 차이, 지표끼리의 조합을 본다. QPS는 그대로인데 p99만 오르면 특정 쿼리나 락을 의심하고, QPS와 p99가 함께 오르면 부하 증가를 의심한다. 자세한 설명은 1절.

면접 팁: 지표 이름만 늘어놓지 말고 "사용자가 느끼는 느림"과 "장애 직전의 신호"로 짝지어 말한다.
:::

::: details Q2. (기본) 응답 시간을 평균 대신 p99로 보는 이유는?
평균은 빠른 다수가 느린 소수를 가려 버려서, 실제로 느림을 겪는 사용자를 보여 주지 못하기 때문이다. p99는 요청 100개를 빠른 순으로 세웠을 때 99번째 값이라 "100번 중 1번은 이보다 느렸다"는 경계를 알려 준다.

이 장의 예(20ms 90개, 80ms 5개, 300ms 4개, 3000ms 1개)를 PostgreSQL `percentile_disc`로 계산하면 평균은 64ms인데 p99는 300ms, 최댓값은 3000ms다. 평균만 보면 괜찮아 보이지만 5명은 300ms 이상 기다렸다.

화면 하나가 쿼리를 여러 번 부르면 꼬리는 더 자주 드러난다. 쿼리 10개를 부르는 화면이 p99보다 느린 쿼리를 하나 이상 만날 확률은 `1 - 0.99^10`, 약 9.6%다. p50(중앙값)은 보통 사용자를, p95와 p99는 느린 사용자를 보여 주므로 함께 본다. 자세한 설명은 1절과 4절.

면접 팁: "p99는 가장 느린 1명"이 아니라 "느린 1%가 시작되는 경계(99번째)"라고 정확히 말한다. 가장 느린 값은 최댓값이다.
:::

::: details Q3. (기본) 버퍼 풀 히트율은 어떻게 해석하고, 어떤 함정이 있는가?
데이터 페이지를 찾을 때 디스크에 가지 않고 메모리(버퍼 풀)에서 찾은 비율이다. MySQL은 `1 - Innodb_buffer_pool_reads / Innodb_buffer_pool_read_requests`로 구하고, 온라인 서비스(OLTP)는 99% 이상을 기대하는 경우가 많다. 하지만 숫자 하나만 믿으면 틀리기 쉽다.

1. 누적값의 함정: 서버가 시작한 뒤의 누적 값으로 계산하면 최근 급락이 묻힌다. 이 장의 예시 계산에서 최근 5분 비율이 95%로 떨어져도 누적값은 99.90%에서 99.89%로만 움직였다. 최근 구간의 비율(Prometheus의 `rate()`)로 본다.
2. 비율보다 양: 초당 1만 번 읽는 DB에서 히트율 95%는 초당 500번의 디스크 읽기다. 초당 디스크 읽기 수를 함께 본다.
3. 높다고 좋은 것은 아니다: 비효율적인 쿼리가 같은 페이지를 메모리에서 수없이 읽으면 히트율은 오히려 높게 나온다.
4. PostgreSQL의 `blks_read`는 자기 버퍼(shared_buffers)에 없어 운영체제에 요청한 횟수라, OS 캐시에서 바로 나왔을 수도 있다. 미스가 곧 디스크 읽기는 아니다.
5. 재시작 직후에는 메모리가 비어 낮게 나온다. MySQL 8.4는 종료할 때 버퍼 풀 목록을 저장하고 시작할 때 다시 읽는 설정이 기본으로 켜져 있다.

자세한 설명은 1절.
:::

::: details Q4. (기본) 커넥션 사용률 경보는 어떤 기준으로 거는가?
현재 연결 수 ÷ 최대 연결 수가 80%를 넘으면 경고, 90% 안팎이면 긴급으로 두는 것이 흔한 출발점이고, 몇 분 이상 이어질 때만 알린다.

최대치(`max_connections`, 기본값은 MySQL 8.4가 151, PostgreSQL 18이 100)에 닿으면 새 연결이 거부된다(MySQL `Too many connections`, PostgreSQL `sorry, too many clients already`). PostgreSQL은 그중 3개(`superuser_reserved_connections`)를 관리자용으로 남겨 두므로 일반 계정은 97개까지 쓴다. 놀고 있는(idle) 연결도 자리를 차지하므로, 한도와 비교할 때는 활성 연결이 아니라 전체 연결을 센다.

앱 쪽 커넥션 풀(HikariCP)에서 커넥션을 기다리는 요청(pending)이 생기는지도 함께 본다. DB 자리는 남았는데 풀이 바닥났을 수 있다. 경보가 울리면 `max_connections`부터 올리지 말고 커넥션 누수, 긴 트랜잭션, 풀 크기를 먼저 본다([8장](/study/db-optimization/08-connection-pool)). 자세한 설명은 1절.
:::

::: details Q5. (기본) Prometheus와 Grafana로 DB를 모니터링하는 구조는?
DB는 Prometheus 형식으로 지표를 직접 내보내지 않으므로, Exporter(번역기 역할의 작은 프로그램)가 DB에 SQL로 상태를 묻고 그 결과를 `/metrics` HTTP 주소로 내보낸다. Prometheus는 이 주소를 주기적으로(예: 15초마다) 가져가서(스크레이프) 시계열로 저장하고, Grafana는 PromQL로 그래프를 그리며, 알림 규칙이 조건을 만족하면 Alertmanager가 Slack이나 PagerDuty로 보낸다.

Exporter 기본 포트는 mysqld_exporter 9104, postgres_exporter 9187, redis_exporter 9121이다. 모니터링 계정은 최소 권한으로 만든다(PostgreSQL은 `pg_monitor` 역할, MySQL은 `PROCESS, REPLICATION CLIENT, SELECT` 권한과 `MAX_USER_CONNECTIONS 3`). 이 장의 실험에서 mysqld_exporter 0.21.0은 예전 방식인 `DATA_SOURCE_NAME` 환경 변수를 받지 않고 바로 종료했다(0.15.0부터 바뀌었다). 자세한 설명은 2~3절.

면접 팁: Prometheus는 대상이 보내 주길 기다리지 않고 직접 가져가는(pull) 방식이라는 점과, 계속 커지는 카운터는 `rate()`로 초당 값을 구한다는 점을 함께 말한다.
:::

::: details Q6. (심화) 복제 지연은 어떻게 재는가?
MySQL은 레플리카에서 `SHOW REPLICA STATUS`의 `Seconds_Behind_Source`(초)를 보고, PostgreSQL은 프라이머리의 `pg_stat_replication`에서 WAL 위치 차이(바이트)나 `replay_lag`(시간)를 보거나, 레플리카에서 `now() - pg_last_xact_replay_timestamp()`를 본다.

- `Seconds_Behind_Source`는 레플리카가 받아 둔 변경과 적용 중인 변경의 시간 차다. 네트워크가 느려 아직 받지 못한 부분은 드러나지 않는다(공식 문서). 복제 스레드가 멈추면 NULL이 되므로 NULL도 알림 대상이다.
- 끝에서 끝까지 정확히 재려면 프라이머리가 1초마다 현재 시각을 쓰는 하트비트 테이블을 두고, 레플리카에서 그 값과 현재 시각의 차이를 본다(pt-heartbeat, gh-ost가 이 방식을 쓴다).
- PostgreSQL 레플리카 쪽 계산은 프라이머리에 쓰기가 없으면 시간이 갈수록 커져 오탐이 난다. postgres_exporter의 `pg_replication_lag_seconds`는 받은 위치와 적용한 위치가 같으면 0으로 둔다.
- MySQL 8.4에서는 옛 명령 `SHOW SLAVE STATUS`가 없어져 문법 에러가 난다.

자세한 설명은 4절.
:::

::: details Q7. (심화) 알림 피로(alert fatigue)를 줄이는 방법은?
사람이 지금 행동해야 하는 것만 호출하고, 나머지는 등급을 낮추거나 대시보드로 돌린다. 구체적으로는 지속 시간 조건(`for`), 긴급도별 경로, 묶기와 반복 억제, 원인보다 증상(사용자 영향) 기준의 알림, 주기적인 정리를 쓴다.

- `for: 2m`: 조건이 2분 넘게 이어질 때만 발화한다. 이 장의 promtool 단위 테스트에서 15초 지연이 계속된 레플리카만 3분 시점에 발화했고, 30초짜리로 한 번 튄 레플리카는 발화하지 않았다.
- Alertmanager: 같은 종류의 알림을 묶고(`group_by`), 같은 알림을 다시 보내는 간격을 둔다(`repeat_interval`, 기본 4시간). DB가 통째로 죽었을 때는 그 아래 지연 알림들을 누른다(inhibition, 억제).
- 알림마다 무엇을 할지 적은 대응 문서(runbook) 링크를 붙인다.
- 한 달에 한 번 실제로 대응한 알림과 그냥 넘긴 알림을 나눠, 넘긴 알림은 지우거나 등급을 낮춘다.

자세한 설명은 4절.

면접 팁: "알림이 많을수록 안전하다"가 아니라 "울리면 반드시 행동하는 알림만 남긴다"가 핵심이다.
:::

::: info 학습 목표
- QPS, p99 지연, 커넥션 사용률, 복제 지연, 버퍼 풀 히트율이 각각 무엇을 묻는지 설명할 수 있다.
- 백분위수(p50, p95, p99)를 평균과 구별해 설명하고 해석할 수 있다.
- mysqld_exporter, postgres_exporter, redis_exporter를 띄우고 Prometheus와 Grafana로 지표를 모아 볼 수 있다.
- 계속 커지는 카운터 지표를 `rate()`로 바꿔 PromQL로 비율과 초당 값을 구할 수 있다.
- `for` 조건, 긴급도, 묶기로 알림 피로가 적은 알림 규칙을 설계할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 12장 데이터는 어떻게 저장되는가: 페이지, 버퍼 풀, 스토리지 엔진](/study/database/12-storage-structure), [데이터베이스 22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제](/study/database/22-connection-partition-replication), [옵저버빌리티 8장 Exporter와 애플리케이션 계측](/study/observability/08-exporters-instrumentation)
- 이 장에서 처음 나오는 말:
  - 지표(메트릭, metric): 시간에 따라 재는 숫자. 예: 초당 쿼리 수
  - QPS(Queries Per Second): 초당 처리한 쿼리 수
  - 백분위수(percentile): 값을 작은 순으로 줄 세웠을 때 몇 % 지점의 값. p99는 99% 지점
  - 기준선(baseline): 평소 값. 지금 값이 이상한지 판단하는 비교 기준
  - Exporter: DB의 상태를 Prometheus가 읽는 형식으로 바꿔 내보내는 작은 프로그램
  - 알림 피로(alert fatigue): 알림이 너무 잦아 사람들이 알림을 무시하게 되는 현상
:::

자동차 계기판에는 속도, 엔진 회전수, 연료, 냉각수 온도 같은 바늘 몇 개만 있다. 엔진 부품 수천 개를 다 보여 주지 않아도 운전자는 이 몇 개로 이상을 알아챈다. DB 모니터링도 같다. 지표 수백 개 가운데 꼭 볼 다섯 개를 고르고, 바늘이 위험 구간에 오래 머물 때만 경고등을 켠다. 계기판과 다른 점은, 경고등이 켜진 뒤 원인을 찾는 일은 슬로우 쿼리 로그([1장](/study/db-optimization/01-slow-query))나 실행 계획 같은 다른 도구가 맡는다는 것이다.

## 1. 핵심 메트릭 5가지

효과적인 DB 모니터링은 수십 개의 지표를 보는 것이 아니라 소수의 핵심 지표를 정확히 이해하는 것에서 시작한다. 이 절에서는 다섯 지표가 각각 무엇을 묻는지, DB의 어디에서 값을 읽는지 본다. 먼저 다섯 지표가 시스템의 어느 부분을 재는지 그림으로 보자.

![사용자 요청이 앱 서버의 커넥션 풀을 거쳐 프라이머리 DB로 가고 레플리카로 복제될 때, QPS, p99 지연, 커넥션 사용률, 버퍼 풀 히트율, 복제 지연이 각각 어디를 재는지 번호로 표시한 그림](/images/study-db-optimization/10-core-metrics-map-light.png)
![사용자 요청이 앱 서버의 커넥션 풀을 거쳐 프라이머리 DB로 가고 레플리카로 복제될 때, QPS, p99 지연, 커넥션 사용률, 버퍼 풀 히트율, 복제 지연이 각각 어디를 재는지 번호로 표시한 그림](/images/study-db-optimization/10-core-metrics-map-dark.png)

| 메트릭 | 설명 | 권장 임계값 | 초과 시 징후 |
|--------|------|-------------|--------------|
| QPS (Queries Per Second) | 초당 처리 쿼리 수 | 기준선 대비 2배 초과 | 트래픽 급증, 쿼리 폭풍 |
| Latency p99 | 상위 1% 쿼리의 응답시간 | 500ms 이상 경고 | 슬로우 쿼리, 락 경합 |
| Connection Usage | 활성 커넥션 / 최대 커넥션 비율 | 80% 이상 경고 | 커넥션 풀 고갈 위험 |
| Replication Lag | 레플리카가 프라이머리보다 뒤처진 시간(초) | 10초 이상 경고 | 레플리카 읽기 신뢰 불가 |
| Buffer Pool Hit Rate | 메모리에서 데이터 조회 비율 | 99% 미만 경고 | 디스크 I/O 병목, 메모리 부족 |

표의 임계값은 출발점일 뿐이다. 서비스마다 평소 값이 다르므로 몇 주 동안 기준선을 지켜본 뒤 조정한다. "상위 1% 쿼리의 응답시간"은 가장 느린 1%가 시작되는 경계를 말한다(아래 p99 절). 커넥션 사용률은 한도(`max_connections`)와 비교할 때 활성 연결이 아니라 전체 연결 수로 센다(아래 커넥션 절).

### 지표를 읽는 기본: 카운터, 게이지, 기준선

지표의 값은 크게 두 종류다. 둘을 구별하지 않으면 같은 숫자를 엉뚱하게 읽는다.

- 카운터(counter): 계속 커지기만 하는 누적 값이다. MySQL의 `Questions`(서버가 시작한 뒤 받은 문장 수)가 그렇다. 값 하나만으로는 뜻이 없고, 두 시점의 차이를 시간으로 나눠야 "초당 몇 개"가 된다. 예를 들어 `Questions`가 1,234,000에서 60초 뒤 1,264,000이 되었다면 (1,264,000 - 1,234,000) ÷ 60 = 500 QPS다(예시 숫자).
- 게이지(gauge): 지금 상태를 나타내는 값이다. 지금 연결 수(`Threads_connected`)처럼 올라가기도 내려가기도 한다. 읽은 값을 그대로 쓴다.

Prometheus에서는 카운터를 `rate(지표[5m])`처럼 써서 최근 5분 동안의 초당 증가량으로 바꾼다. 메트릭 종류는 [옵저버빌리티 6장](/study/observability/06-data-model), `rate()`는 [옵저버빌리티 9장](/study/observability/09-promql-basics)에서 자세히 다룬다.

기준선(baseline)은 평소 값이다. "지난주 같은 요일, 같은 시각"이 흔한 기준선이다. 같은 2,000 QPS라도 평소 500 QPS인 서비스에서는 이상 신호지만, 평소 1,800 QPS인 서비스에서는 정상이다.

### QPS

QPS 자체의 절대값보다 평소 기준선(baseline) 대비 변화율이 더 중요하다. 평소 500 QPS 서비스에서 갑자기 2,000 QPS가 발생하면 비정상적인 쿼리 패턴이나 장애 상황을 의심해야 한다. 흔한 원인은 배포와 함께 들어온 N+1 쿼리([3장](/study/db-optimization/03-n-plus-one)), 캐시가 한꺼번에 만료되어 DB로 몰린 요청([7장](/study/db-optimization/07-cache-redis)), 재시도가 재시도를 부르는 폭주다.

```sql
-- MySQL: 누적 QPS 확인
SHOW GLOBAL STATUS LIKE 'Questions';
SHOW GLOBAL STATUS LIKE 'Queries';

-- PostgreSQL: 초당 쿼리 수 (pg_stat_database)
SELECT datname,
       xact_commit + xact_rollback AS total_tx,
       blks_read, blks_hit
FROM pg_stat_database
WHERE datname = 'mydb';
```

MySQL 8.4 컨테이너에서 실행한 결과다(서버가 뜬 지 약 28분 뒤).

| Variable_name | Value |
|---|---|
| Questions | 3630 |
| Queries | 3663 |

- `Questions`: 클라이언트가 보낸 문장 수다. 저장 프로시저 안에서 실행된 문장은 세지 않는다. `COM_PING`, `COM_STATISTICS`, `COM_STMT_PREPARE`, `COM_STMT_CLOSE`, `COM_STMT_RESET` 명령도 세지 않는다.
- `Queries`: 저장 프로시저 안의 문장까지 센다. `COM_PING`, `COM_STATISTICS`는 세지 않는다.

둘 다 카운터라서 지금 값은 "서버가 뜬 뒤 모두 몇 개"다. QPS를 보려면 두 번 재서 차이를 구한다. 보통은 애플리케이션이 보낸 쿼리를 보는 `Questions`를 쓴다.

PostgreSQL 쪽 쿼리는 주석과 달리 쿼리 수가 아니라 트랜잭션 수(`xact_commit + xact_rollback`, 커밋과 롤백의 합)를 보여 준다. PostgreSQL에는 서버 전체의 쿼리 수를 세는 기본 카운터가 없어서, 초당 트랜잭션 수(TPS)를 처리량으로 쓰거나 pg_stat_statements 확장의 `calls`(쿼리별 실행 횟수)를 더한다. 실습 DB(`o05`)에서 실행한 결과다.

| datname | total_tx | blks_read | blks_hit |
|---|---|---|---|
| o05 | 50 | 53287 | 4476615 |

Prometheus에서는 Exporter가 내보내는 카운터에 `rate()`를 씌운다(지표 이름은 2절의 Exporter로 직접 확인했다).

```promql
# MySQL: 최근 5분 평균 QPS
rate(mysql_global_status_questions[5m])

# PostgreSQL: DB별 초당 트랜잭션 수(TPS)
sum by (datname) (rate(pg_stat_database_xact_commit[5m]) + rate(pg_stat_database_xact_rollback[5m]))
```

### Latency p99

평균 레이턴시(지연, 요청에서 응답까지 걸린 시간)는 느린 소수를 빠른 다수 속에 묻어 버린다. p99는 100명을 빠른 순으로 줄 세웠을 때 99번째 사람의 응답 시간이다. 100명 중 1명은 이보다 오래 기다렸다는 뜻이라 실제 사용자 경험과 더 가깝다. p99가 높으면 특정 쿼리 패턴이나 데이터 분포 편향을 의심한다.

백분위수(percentile)는 값을 작은 순으로 세웠을 때 몇 % 지점에 있는 값이다.

- p50(중앙값): 50% 지점. 절반은 이보다 빠르고 절반은 느리다. "보통 사용자"의 경험이다.
- p95: 95% 지점. 20명 중 1명은 이보다 느리다.
- p99: 99% 지점. 100명 중 1명은 이보다 느리다.
- 최댓값: 가장 느린 한 명이다. p100이라고도 한다.

요청 100개를 예로 들어 실제로 계산해 보자. 90개는 20ms, 5개는 80ms, 4개는 300ms, 1개는 3000ms 걸렸다.

```sql
-- PostgreSQL: 응답 시간 100개 만들기
CREATE TABLE resp (n int PRIMARY KEY, ms int NOT NULL);
INSERT INTO resp
SELECT n, CASE WHEN n <= 90 THEN 20 WHEN n <= 95 THEN 80 WHEN n <= 99 THEN 300 ELSE 3000 END
FROM generate_series(1, 100) AS n;

SELECT round(avg(ms), 1) AS avg_ms,
       percentile_disc(0.50) WITHIN GROUP (ORDER BY ms) AS p50_ms,
       percentile_disc(0.95) WITHIN GROUP (ORDER BY ms) AS p95_ms,
       percentile_disc(0.99) WITHIN GROUP (ORDER BY ms) AS p99_ms,
       max(ms) AS max_ms
FROM resp;
```

`percentile_disc(0.99) WITHIN GROUP (ORDER BY ms)`는 "ms를 작은 순으로 세웠을 때 99% 지점에 있는 실제 값"을 돌려준다. 입력 분포와 결과는 다음과 같다(PostgreSQL 18에서 실행).

| 응답 시간(ms) | 요청 수 |
|---|---|
| 20 | 90 |
| 80 | 5 |
| 300 | 4 |
| 3000 | 1 |

| avg_ms | p50_ms | p95_ms | p99_ms | max_ms |
|---|---|---|---|---|
| 64.0 | 20 | 80 | 300 | 3000 |

![응답 시간 100개를 빠른 순으로 줄 세운 막대그래프. 50번째가 p50 20ms, 95번째가 p95 80ms, 99번째가 p99 300ms, 100번째가 최대 3000ms이고, 평균 64ms 선은 대부분의 막대보다 높고 느린 막대들보다는 한참 낮다](/images/study-db-optimization/10-percentile-lineup-light.png)
![응답 시간 100개를 빠른 순으로 줄 세운 막대그래프. 50번째가 p50 20ms, 95번째가 p95 80ms, 99번째가 p99 300ms, 100번째가 최대 3000ms이고, 평균 64ms 선은 대부분의 막대보다 높고 느린 막대들보다는 한참 낮다](/images/study-db-optimization/10-percentile-lineup-dark.png)

평균 64ms는 어느 사용자의 경험도 아니다. 90명은 그보다 훨씬 빨랐고(20ms), 5명은 300ms 이상 기다렸다. 평균만 보는 대시보드는 "64ms, 괜찮다"고 말하지만, p99는 "100명 중 1명은 300ms 넘게 기다린다"고 말해 준다. 화면 하나가 쿼리를 여러 번 부르면 꼬리는 더 자주 드러난다. 쿼리 10개를 부르는 화면이 p99보다 느린 쿼리를 하나 이상 만날 확률은 `1 - 0.99^10`으로 약 9.6%, 쿼리 30개면 약 26%다.

계산 방법은 도구마다 조금씩 다르다. `percentile_disc`는 실제 있는 값 중 하나를 고르고, `percentile_cont`는 두 값 사이를 보간한다. Prometheus의 `histogram_quantile()`은 구간(버킷)별 개수로 추정한다(4절). 뜻은 같으므로 같은 대시보드 안에서는 한 가지 방법을 꾸준히 쓴다.

#### p99는 어디서 얻나 (심화)

::: info 처음 읽는다면
이 절은 p99 값을 실제로 어디서 모으는지에 대한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

DB Exporter의 기본 지표에는 쿼리 응답 시간의 분포가 들어 있지 않다. 그래서 보통 다음 중 하나를 쓴다.

1. 애플리케이션에서 잰다: 쿼리마다 걸린 시간을 히스토그램(구간별 개수를 세는 지표)으로 기록한다. 사용자가 느끼는 시간에 가장 가깝다. 4절의 `db_query_duration_seconds`가 이런 지표의 예시 이름이다.
2. MySQL 안에서 본다: MySQL 8.0 이상은 `performance_schema.events_statements_summary_by_digest`에 쿼리 유형별 `QUANTILE_95`, `QUANTILE_99`(단위는 피코초, 1조 분의 1초)를 적어 둔다.

   ```sql
   SELECT LEFT(DIGEST_TEXT, 60) AS digest, COUNT_STAR,
          ROUND(AVG_TIMER_WAIT / 1000000000, 3) AS avg_ms,
          ROUND(QUANTILE_95 / 1000000000, 3) AS p95_ms,
          ROUND(QUANTILE_99 / 1000000000, 3) AS p99_ms
   FROM performance_schema.events_statements_summary_by_digest
   WHERE SCHEMA_NAME = 'o05'
   ORDER BY COUNT_STAR DESC
   LIMIT 3;
   ```

3. PostgreSQL 안에서 본다: pg_stat_statements는 쿼리별 평균, 표준편차, 최솟값, 최댓값만 주고 백분위수는 주지 않는다. 그래서 p99는 애플리케이션 쪽 히스토그램으로 보는 경우가 많다.

### Connection Usage

커넥션(connection)은 애플리케이션과 DB 사이의 연결 하나다. DB는 연결마다 스레드(MySQL)나 프로세스(PostgreSQL)와 메모리를 쓰기 때문에 받을 수 있는 수에 한도(`max_connections`)를 둔다. 한도에 닿으면 새 연결이 에러로 거부되고, 그 순간 그 연결을 기다리던 요청이 모두 실패한다. 그래서 한도에 얼마나 가까운지를 본다. 커넥션과 커넥션 풀의 기초는 [데이터베이스 22장](/study/database/22-connection-partition-replication)에서 다룬다.

```sql
-- MySQL: 현재 커넥션 상태
SHOW STATUS LIKE 'Threads_connected';
SHOW VARIABLES LIKE 'max_connections';

-- PostgreSQL: 커넥션 사용률
SELECT count(*) AS active,
       (SELECT setting::int FROM pg_settings WHERE name = 'max_connections') AS max_conn,
       round(count(*) * 100.0 /
             (SELECT setting::int FROM pg_settings WHERE name = 'max_connections'), 2) AS usage_pct
FROM pg_stat_activity
WHERE state != 'idle';
```

MySQL 8.4 결과다(실습 컨테이너라 연결이 적다).

| Variable_name | Value |
|---|---|
| Threads_connected | 1 |
| max_connections | 151 |

`Threads_connected`는 지금 열린 연결 수(게이지)이고, 비슷한 이름의 `Threads_running`은 그중 지금 실제로 일하고 있는 연결 수다. `Max_used_connections`는 서버가 뜬 뒤 동시에 가장 많았던 연결 수라, 한도를 얼마나 남기고 쓰는지 볼 때 좋다. MySQL 8.4의 `max_connections` 기본값은 151이다.

PostgreSQL 18 결과다.

| active | max_conn | usage_pct |
|---|---|---|
| 1 | 100 | 1.00 |

이 쿼리는 `state != 'idle'`이라 일하고 있는 연결만 센다. 그런데 놀고 있는 연결도 `max_connections`의 자리를 차지하므로, 한도에 얼마나 가까운지 보려면 전체 연결을 세야 한다. 또 `pg_stat_activity`에는 백그라운드 프로세스도 보인다. PostgreSQL 18에서 종류별로 세어 보면 이렇다.

| backend_type | state | count |
|---|---|---|
| autovacuum launcher | NULL | 1 |
| background writer | NULL | 1 |
| checkpointer | NULL | 1 |
| client backend | active | 1 |
| io worker | NULL | 3 |
| logical replication launcher | NULL | 1 |
| walwriter | NULL | 1 |

`max_connections`를 차지하는 것은 `client backend`(클라이언트 연결)다. 한도와 비교하는 쿼리는 다음처럼 쓴다.

```sql
-- PostgreSQL: 전체 클라이언트 연결 수와 한도
SELECT count(*) FILTER (WHERE backend_type = 'client backend') AS connected,
       count(*) FILTER (WHERE backend_type = 'client backend' AND state = 'active') AS active,
       current_setting('max_connections')::int AS max_conn,
       current_setting('superuser_reserved_connections')::int AS reserved
FROM pg_stat_activity;
```

| connected | active | max_conn | reserved |
|---|---|---|---|
| 1 | 1 | 100 | 3 |

PostgreSQL 18은 100개 중 3개(`superuser_reserved_connections`)를 관리자용으로 남겨 둔다. 일반 계정은 97개에 닿으면 연결이 거부된다(`reserved_connections`도 쓰면 그만큼 더 줄어든다. PostgreSQL 18 기본값은 0).

Prometheus에서는 다음처럼 비율을 구한다.

```promql
# MySQL: 연결 사용률 (0~1)
mysql_global_status_threads_connected / mysql_global_variables_max_connections

# PostgreSQL: 연결 사용률 (0~1)
sum by (instance) (pg_stat_activity_count) / on (instance) pg_settings_max_connections

# MySQL: 한도 때문에 거부된 연결 수 (초당)
rate(mysql_global_status_connection_errors_total{error="max_connections"}[5m])
```

`on (instance)`는 왼쪽과 오른쪽의 시계열을 `instance` 라벨(어느 서버인가)로 짝지어 나누라는 뜻이다. 마지막 식이 0보다 크면 이미 연결이 거부되고 있다는 뜻이라, 사용률보다 급한 신호다.

DB만 보면 안 되는 경우도 있다. 애플리케이션의 커넥션 풀(HikariCP)은 풀이 바닥나면 요청을 줄 세워 기다리게 한다. DB의 연결 자리는 남았는데 앱이 느려졌다면 풀의 대기 수(`hikaricp_connections_pending`)를 본다. 경보가 울렸다고 `max_connections`부터 올리면 DB의 메모리와 문맥 교환만 늘 수 있다. 커넥션 누수, 긴 트랜잭션, 풀 크기를 먼저 본다([8장](/study/db-optimization/08-connection-pool)).

### Replication Lag

레플리카에서 읽기 분산을 구성한 경우 Replication Lag이 커지면 오래된 데이터를 읽게 된다. 금융이나 재고 데이터는 레플리카 읽기를 사용하지 않거나 Lag 임계값을 엄격하게 설정해야 한다.

복제(replication)는 프라이머리의 변경을 레플리카가 받아 따라 적용하는 것이고, 복제 지연(replication lag)은 레플리카가 프라이머리보다 뒤처진 정도다. 예전에는 Master/Slave라고 불렀다. 지연이 생기는 원인과 "방금 쓴 글이 목록에 없다" 같은 증상은 [데이터베이스 22장](/study/database/22-connection-partition-replication)에서 다룬다. 이 장에서는 어떻게 재고 언제 알릴지를 본다.

- MySQL: 레플리카에서 `SHOW REPLICA STATUS`를 실행해 `Seconds_Behind_Source`(초)를 본다. MySQL 8.4에서 옛 명령 `SHOW SLAVE STATUS`를 실행하면 `ERROR 1064 (42000): You have an error in your SQL syntax`가 난다. 이 명령은 8.0.22에서 새 이름으로 바뀌었고 8.4에서 사라졌다. 레플리카가 아닌 서버에서 `SHOW REPLICA STATUS`를 실행하면 결과가 비어 있다.
- PostgreSQL: 프라이머리의 `pg_stat_replication` 뷰에서 레플리카마다 WAL(Write-Ahead Log, 변경을 데이터보다 먼저 적는 로그) 위치와 지연 시간을 본다. 4절에서 자세히 다룬다.

### Buffer Pool Hit Rate

버퍼 풀(buffer pool)은 디스크의 데이터 페이지(DB가 데이터를 읽고 쓰는 단위 블록, InnoDB는 16KB)를 메모리에 올려 두는 공간이다. 쿼리가 페이지를 찾을 때 버퍼 풀에 있으면 바로 쓰고(히트), 없으면 디스크에서 읽어 온다(미스). 메모리는 디스크보다 훨씬 빠르므로 히트가 많을수록 쿼리가 빠르다. 버퍼 풀이 어떻게 동작하는지는 [데이터베이스 12장](/study/database/12-storage-structure), 크기를 정하는 법은 [12장](/study/db-optimization/12-mysql-innodb)에서 다룬다.

```sql
-- MySQL InnoDB Buffer Pool Hit Rate
SELECT
    (1 - (
        (SELECT variable_value FROM performance_schema.global_status
         WHERE variable_name = 'Innodb_buffer_pool_reads') /
        (SELECT variable_value FROM performance_schema.global_status
         WHERE variable_name = 'Innodb_buffer_pool_read_requests')
    )) * 100 AS hit_rate_pct;

-- PostgreSQL Buffer Hit Rate
SELECT
    sum(blks_hit) * 100.0 / (sum(blks_hit) + sum(blks_read)) AS hit_rate_pct
FROM pg_stat_database;
```

- `Innodb_buffer_pool_read_requests`: 버퍼 풀에 페이지를 달라고 한 논리적 읽기 요청 수
- `Innodb_buffer_pool_reads`: 그중 버퍼 풀에 없어 디스크에서 직접 읽어야 했던 수
- `blks_hit`, `blks_read`: PostgreSQL의 같은 개념. `blks_hit`는 shared_buffers(PostgreSQL의 버퍼 풀)에서 찾은 수, `blks_read`는 없어서 운영체제에 읽어 달라고 한 수

MySQL 8.4 결과(서버가 뜬 지 1,670초 뒤)는 `hit_rate_pct = 99.98398083828864`이었다. 바탕이 된 값은 다음과 같다.

| variable_name | variable_value |
|---|---|
| Innodb_buffer_pool_read_requests | 65140737 |
| Innodb_buffer_pool_reads | 10435 |
| Uptime | 1670 |

1 - 10,435 ÷ 65,140,737 = 0.99984, 곧 99.98%다. PostgreSQL 18 결과는 `99.7211146006309071`이었다.

이 숫자를 읽을 때 걸리기 쉬운 함정이 있다.

1. 누적값의 함정: 위 쿼리는 서버가 시작한 뒤의 누적 카운터로 계산한다. 오래 떠 있는 서버라면 최근에 히트율이 무너져도 숫자가 거의 움직이지 않는다.
2. 비율보다 양: 같은 99%라도 초당 1,000번 읽는 DB와 초당 100만 번 읽는 DB는 디스크 읽기가 초당 10번과 1만 번으로 다르다.
3. 높다고 좋은 쿼리가 아니다: 인덱스 없이 같은 페이지를 메모리에서 수없이 훑는 쿼리는 히트율을 오히려 올린다. 히트율이 높은데 CPU가 바쁘면 이런 쿼리를 의심한다.
4. PostgreSQL의 미스는 디스크가 아닐 수 있다: PostgreSQL은 shared_buffers를 보통 메모리의 일부(기본 128MB)로 두고 나머지는 운영체제 캐시에 맡긴다. `blks_read`로 센 읽기도 OS 캐시에서 바로 나왔을 수 있다.
5. 재시작 직후는 낮다: 메모리가 비어 있어 한동안 미스가 많다(워밍업). MySQL 8.4는 `innodb_buffer_pool_dump_at_shutdown`과 `innodb_buffer_pool_load_at_startup`이 기본으로 켜져 있어, 종료할 때 버퍼 풀에 있던 페이지 목록을 저장하고 시작할 때 다시 읽는다(실습 컨테이너에서도 둘 다 1이었다).

첫 번째 함정을 숫자로 보자(예시 데이터). 이미 논리 읽기 10억 번, 디스크 읽기 100만 번이 쌓인 서버(99.9%)가 초당 1만 번 읽는다. 40분째부터 디스크 읽기가 초당 10번에서 500번으로 늘었다.

![버퍼 풀 히트율을 누적값과 최근 5분 비율로 비교한 선 그래프. 40분째에 디스크 읽기가 늘자 최근 5분 비율은 99.9%에서 95%로 떨어지지만, 누적값은 60분째에도 99.84%로 거의 그대로다](/images/study-db-optimization/10-hit-rate-window-light.png)
![버퍼 풀 히트율을 누적값과 최근 5분 비율로 비교한 선 그래프. 40분째에 디스크 읽기가 늘자 최근 5분 비율은 99.9%에서 95%로 떨어지지만, 누적값은 60분째에도 99.84%로 거의 그대로다](/images/study-db-optimization/10-hit-rate-window-dark.png)

최근 5분 비율은 95%로 떨어졌는데, 누적값은 5분 뒤 99.89%, 20분 뒤에도 99.84%다. 누적값으로 "99% 미만이면 경고"를 걸면 이 사고를 놓친다. 그래서 Prometheus에서는 `rate()`로 최근 구간의 비율을 구하고, 디스크 읽기의 양도 따로 본다.

```promql
# MySQL: 최근 5분 버퍼 풀 히트율 (0~1)
1 - rate(mysql_global_status_innodb_buffer_pool_reads[5m])
  / rate(mysql_global_status_innodb_buffer_pool_read_requests[5m])

# MySQL: 버퍼 풀에서 못 찾아 디스크로 간 읽기 (초당)
rate(mysql_global_status_innodb_buffer_pool_reads[5m])

# PostgreSQL: 최근 5분 버퍼 히트율 (0~1)
sum(rate(pg_stat_database_blks_hit[5m]))
  / (sum(rate(pg_stat_database_blks_hit[5m])) + sum(rate(pg_stat_database_blks_read[5m])))
```

## 2. Prometheus Exporter

이 절에서는 1절의 값을 사람이 쿼리로 보는 대신 자동으로 모으는 길을 본다. Prometheus(프로메테우스)는 지표를 시간 순서로 저장하는 시계열 DB이자 수집기다. 대상이 보내 주기를 기다리지 않고, 정해진 주기마다 대상의 HTTP 주소(`/metrics`)를 찾아가 값을 가져간다. 이것을 스크레이프(scrape, 긁어 가기)라고 한다. 그런데 MySQL이나 PostgreSQL은 이런 주소를 갖고 있지 않다. 그래서 둘 사이에 Exporter를 둔다.

### Exporter 종류

각 DB는 전용 Exporter를 통해 Prometheus 메트릭을 노출한다. Exporter는 번역기다. DB에 접속해 `SHOW GLOBAL STATUS`, `pg_stat_database` 같은 SQL로 상태를 묻고, 그 결과를 Prometheus가 읽는 글자 형식으로 바꿔 `/metrics`에 내놓는다. Exporter 패턴 자체는 [옵저버빌리티 8장](/study/observability/08-exporters-instrumentation)에서 자세히 다룬다.

![PostgreSQL, MySQL, Redis를 각 Exporter가 조회해 /metrics로 내놓고, Prometheus가 스크레이프해 저장한 뒤 Grafana는 PromQL로 대시보드를 그리고 Alertmanager는 알림 규칙이 발화하면 Slack과 PagerDuty로 보내는 구조](/images/study-db-optimization/10-monitoring-pipeline-light.png)
![PostgreSQL, MySQL, Redis를 각 Exporter가 조회해 /metrics로 내놓고, Prometheus가 스크레이프해 저장한 뒤 Grafana는 PromQL로 대시보드를 그리고 Alertmanager는 알림 규칙이 발화하면 Slack과 PagerDuty로 보내는 구조](/images/study-db-optimization/10-monitoring-pipeline-dark.png)

| Exporter | 대상 DB | 주요 메트릭 |
|----------|---------|-------------|
| postgres_exporter | PostgreSQL | pg_stat_user_tables, pg_stat_bgwriter, replication lag |
| mysqld_exporter | MySQL / MariaDB | innodb_buffer_pool, slow_queries, replication_lag |
| redis_exporter | Redis | connected_clients, used_memory, keyspace_hits |

표의 "주요 메트릭"은 Exporter가 읽어 오는 원천(DB의 뷰와 상태 변수)이다. Prometheus에서 실제로 쓰는 이름은 따로 있다. 이 장에서는 mysqld_exporter 0.21.0, postgres_exporter 0.20.1, redis_exporter 1.96.0을 실습 DB에 붙여 `/metrics`를 직접 받아 이름을 확인했다.

| 무엇을 보나 | MySQL (mysqld_exporter) | PostgreSQL (postgres_exporter) | Redis (redis_exporter) |
|---|---|---|---|
| 살아 있나 | `mysql_up` | `pg_up` | `redis_up` |
| 처리량 (카운터) | `mysql_global_status_questions` | `pg_stat_database_xact_commit`, `pg_stat_database_xact_rollback` | `redis_commands_processed_total` |
| 연결 수 (게이지) | `mysql_global_status_threads_connected` | `pg_stat_activity_count` | `redis_connected_clients` |
| 최대 연결 수 | `mysql_global_variables_max_connections` | `pg_settings_max_connections` | |
| 버퍼와 캐시 | `mysql_global_status_innodb_buffer_pool_read_requests`, `mysql_global_status_innodb_buffer_pool_reads` | `pg_stat_database_blks_hit`, `pg_stat_database_blks_read` | `redis_keyspace_hits_total`, `redis_keyspace_misses_total` |
| 복제 지연 | `mysql_slave_status_seconds_behind_source` | `pg_replication_lag_seconds`(레플리카), `pg_stat_replication_pg_wal_lsn_diff`(프라이머리) | |
| 락 | `mysql_global_status_innodb_row_lock_waits` | `pg_locks_count`, `pg_stat_activity_count{wait_event_type="Lock"}` | |
| 메모리 | `mysql_global_variables_innodb_buffer_pool_size` | `pg_settings_shared_buffers_bytes` | `redis_memory_used_bytes` |

복제 지연 줄은 실습 DB에 레플리카가 없어 소스 코드로 확인했다. mysqld_exporter는 `SHOW REPLICA STATUS`의 칸 이름을 소문자로 바꿔 `mysql_slave_status_` 뒤에 붙이므로, MySQL 8.0.22 이상(칸 이름 `Seconds_Behind_Source`)에서는 `mysql_slave_status_seconds_behind_source`, 그 이전 버전(`Seconds_Behind_Master`)에서는 `mysql_slave_status_seconds_behind_master`가 된다.

Prometheus는 수집 대상마다 `instance`(주소)와 `job`(작업 이름) 라벨을 붙인다. 그래서 위 지표들은 모두 "어느 서버의 값인가"로 나눠 볼 수 있다.

### postgres_exporter 설정

```bash
# Docker로 실행
docker run -d \
  --name postgres_exporter \
  -p 9187:9187 \
  -e DATA_SOURCE_NAME="postgresql://monitor_user:secret@localhost:5432/mydb?sslmode=disable" \
  quay.io/prometheuscommunity/postgres-exporter
```

- `-p 9187:9187`: postgres_exporter의 기본 포트 9187을 밖으로 연다.
- `DATA_SOURCE_NAME`: 접속할 DB 주소다. postgres_exporter 0.20.1은 이 방식을 그대로 받는다.
- 주의: 컨테이너 안의 `localhost`는 컨테이너 자신이다. DB가 다른 컨테이너나 서버에 있으면 그 주소를 쓴다. 실습에서는 DB 컨테이너의 IP를 넣었고 `pg_up 1`(접속 성공)을 확인했다.

```yaml
# prometheus.yml
scrape_configs:
  - job_name: 'postgresql'
    static_configs:
      - targets: ['localhost:9187']
    scrape_interval: 15s
```

Prometheus가 15초마다 `localhost:9187/metrics`를 가져가게 하는 설정이다. 이렇게 모은 지표에는 `job="postgresql"` 라벨이 붙는다.

모니터링 전용 계정 생성 (최소 권한):

```sql
CREATE USER monitor_user WITH PASSWORD 'secret';
GRANT pg_monitor TO monitor_user;  -- PostgreSQL 10+
```

`pg_monitor`는 PostgreSQL 10부터 있는 기본 역할로, 통계 뷰와 설정을 읽을 권한만 묶어 둔 것이다. 슈퍼유저로 접속하지 않아도 모든 세션의 상태를 볼 수 있다. 최소 권한 원칙은 [데이터베이스 23장](/study/database/23-db-security)에서 다룬다.

postgres_exporter 0.20.1의 수집기(collector) 중 `database`, `locks`, `replication`, `replication_slots`, `stat_activity`, `stat_replication`, `stat_user_tables` 등은 기본으로 켜져 있고, `stat_statements`(pg_stat_statements 기반)와 `long_running_transactions`는 기본으로 꺼져 있다. `--collector.stat_statements`처럼 켠다.

### mysqld_exporter 설정

```sql
# MySQL 모니터링 계정 생성
CREATE USER 'exporter'@'localhost' IDENTIFIED BY 'secret';
GRANT PROCESS, REPLICATION CLIENT, SELECT ON *.* TO 'exporter'@'localhost';
FLUSH PRIVILEGES;
```

- `PROCESS`: 다른 세션 목록(processlist)과 InnoDB 상태를 볼 권한
- `REPLICATION CLIENT`: 복제 상태(`SHOW REPLICA STATUS`)를 볼 권한
- `SELECT ON *.*`: performance_schema 등의 표를 읽을 권한
- `FLUSH PRIVILEGES`: `CREATE USER`와 `GRANT`는 바로 반영되므로 없어도 된다. 권한 테이블을 직접 고쳤을 때만 필요하다.

mysqld_exporter 공식 문서는 계정에 `WITH MAX_USER_CONNECTIONS 3`을 붙여, DB가 바쁠 때 모니터링이 연결을 너무 많이 잡지 않게 하라고 권한다. 또 `'exporter'@'localhost'`는 같은 서버에서 소켓으로 붙을 때의 계정이다. Exporter가 다른 컨테이너나 서버에서 TCP로 붙으면 MySQL이 보는 그 주소로 계정을 만든다.

```bash
# Docker로 실행
docker run -d \
  --name mysqld_exporter \
  -p 9104:9104 \
  -e DATA_SOURCE_NAME="exporter:secret@(localhost:3306)/" \
  prom/mysqld-exporter \
  --collect.global_status \
  --collect.info_schema.innodb_metrics \
  --collect.slave_status
```

이 명령은 mysqld_exporter 0.14 이하의 방식이다. 0.15.0(2023년 6월)부터 `DATA_SOURCE_NAME` 환경 변수를 지원하지 않는다. 지금 이미지(0.21.0)로 그대로 실행하면 접속 정보를 찾지 못하고 곧바로 종료한다.

```text
level=ERROR source=config.go:403 msg="failed to validate config" section=client err="no user specified in section or parent"
level=INFO source=mysqld_exporter.go:382 msg="Error parsing host config" file=.my.cnf err="no configuration found"
```

0.15.0 이상에서는 주소와 계정을 명령줄 옵션으로, 비밀번호를 `MYSQLD_EXPORTER_PASSWORD` 환경 변수로 넘긴다(또는 `.my.cnf` 형식의 설정 파일을 쓴다). 실습에서 이 방식으로 띄워 `mysql_up 1`을 확인했다.

```bash
# mysqld_exporter 0.15.0 이상
docker run -d \
  --name mysqld_exporter \
  -p 9104:9104 \
  -e MYSQLD_EXPORTER_PASSWORD=secret \
  prom/mysqld-exporter \
  --mysqld.address=mysql-host:3306 \
  --mysqld.username=exporter \
  --collect.global_status \
  --collect.info_schema.innodb_metrics \
  --collect.slave_status
```

- `--collect.global_status`: `SHOW GLOBAL STATUS`를 `mysql_global_status_*` 지표로 바꾼다(기본으로 켜져 있다).
- `--collect.info_schema.innodb_metrics`: `information_schema.innodb_metrics`의 InnoDB 내부 지표를 모은다(기본으로 꺼져 있다).
- `--collect.slave_status`: 복제 상태를 모은다. 이름은 옛 명령을 따르지만, MySQL 8.4처럼 `SHOW SLAVE STATUS`가 없으면 `SHOW REPLICA STATUS`로 읽는다.

### redis_exporter 설정

```bash
docker run -d \
  --name redis_exporter \
  -p 9121:9121 \
  -e REDIS_ADDR="redis://localhost:6379" \
  oliver006/redis_exporter
```

기본 포트는 9121이다. 실습에서 Redis에 키 하나를 넣고 한 번은 있는 키를, 한 번은 없는 키를 읽은 뒤 `/metrics`를 보니 `redis_keyspace_hits_total 1`, `redis_keyspace_misses_total 1`, `redis_connected_clients 1`, `redis_memory_used_bytes`가 나왔다. 캐시 히트율은 DB의 버퍼 풀 히트율과 같은 방식으로 구한다. 캐시 전략은 [7장](/study/db-optimization/07-cache-redis)에서 다룬다.

```promql
# Redis: 최근 5분 캐시 히트율 (0~1)
rate(redis_keyspace_hits_total[5m])
  / (rate(redis_keyspace_hits_total[5m]) + rate(redis_keyspace_misses_total[5m]))
```

## 3. Grafana 대시보드

이 절에서는 모은 지표를 그래프로 보는 법을 본다. Grafana(그라파나)는 Prometheus 같은 저장소에 PromQL로 질의해 그래프와 표로 보여 주는 대시보드 도구다. 데이터소스 연결과 패널 종류는 [옵저버빌리티 31장](/study/observability/31-grafana-datasources-dashboards)에서 다룬다.

### 추천 공식 대시보드

Grafana.com의 공개 대시보드를 Import ID로 즉시 불러올 수 있다.

| Dashboard ID | 대상 | 주요 패널 |
|-------------|------|-----------|
| 9628 | PostgreSQL | Transaction rate, Tuple stats, Dead tuples, Cache hit ratio |
| 7362 | MySQL | QPS, InnoDB buffer pool, Replication lag, Slow queries |
| 763 | Redis | Memory usage, Connected clients, Keyspace hits/misses |

Import 방법: Grafana UI → Dashboards → Import → ID 입력 → Prometheus datasource 선택

grafana.com에서 세 ID를 확인하면 9628은 "PostgreSQL Database", 7362는 "MySQL Overview", 763은 "Redis Dashboard for Prometheus Redis Exporter 1.x"다. 7362는 설명에 "Percona Monitoring and Management 프로젝트에서 온 대시보드"라고 적혀 있고 2018년 이후 갱신되지 않았다. 지표 이름이 바뀐 패널은 비어 보일 수 있으니, Grafana Labs가 올린 14057("MySQL Exporter Quickstart and Dashboard")과 비교해 보고 고른다. 공개 대시보드는 출발점으로 쓰고, 1절의 다섯 지표를 맨 위 한 줄에 모은 팀 대시보드를 따로 만드는 편이 좋다.

### 커스텀 메트릭: Dead Tuple 비율

Dead Tuple이 많으면 테이블 스캔이 느려지고 VACUUM이 필요하다는 신호다. PostgreSQL은 행을 UPDATE하거나 DELETE할 때 옛 행을 바로 지우지 않고 남겨 둔다(MVCC, 여러 버전을 두고 읽기와 쓰기가 서로 기다리지 않게 하는 방식). 더는 아무도 볼 일이 없는 옛 행이 Dead Tuple(죽은 행)이고, VACUUM이 그 자리를 치운다. 원리는 [데이터베이스 20장](/study/database/20-lock-mvcc), 운영은 [11장](/study/db-optimization/11-postgresql)에서 다룬다.

```promql
# Dead Tuple 비율 (%) - PromQL
100 * pg_stat_user_tables_n_dead_tup
  / (pg_stat_user_tables_n_live_tup + pg_stat_user_tables_n_dead_tup + 1)
```

`pg_stat_user_tables_n_dead_tup`과 `n_live_tup`은 postgres_exporter가 `pg_stat_user_tables` 뷰를 읽어 테이블마다 내보내는 값이다(라벨 `datname`, `schemaname`, `relname`). 분모의 `+ 1`은 빈 테이블에서 0으로 나누지 않게 하려는 것이다. 실습 DB에서는 `pg_stat_user_tables_n_live_tup{datname="o05",relname="orders",schemaname="public"} 500000`처럼 나왔다(autovacuum이 이미 정리해 Dead Tuple은 0이었다).

Grafana 패널 설정:

```
- Visualization: Bar gauge 또는 Table
- Thresholds: 10% 이상 yellow, 20% 이상 red
- Legend: {{relname}} (테이블명별 구분)
```

Legend의 `relname`은 라벨 값을 범례에 넣으라는 Grafana 문법이라 테이블 이름별로 막대가 나뉜다.

### 커스텀 메트릭: Lock Wait 시간

락을 기다리는 쿼리가 늘면 응답 시간이 길어지고 결국 커넥션이 쌓인다. 락의 종류와 대기는 [데이터베이스 20장](/study/database/20-lock-mvcc)에서 다룬다.

```promql
# Lock Wait 쿼리 수
pg_locks_count{mode="ExclusiveLock", granted="false"}

# Lock Wait 지속 시간 상위 쿼리 (pg_stat_activity 필요)
# postgres_exporter custom query 등록 필요
```

첫 식은 postgres_exporter 0.20.1에서는 아무 값도 돌려주지 않는다. 실제 지표를 받아 보니 `pg_locks_count`의 라벨은 `datname`과 `mode` 둘뿐이고, `mode` 값은 소문자(`exclusivelock`, `accessexclusivelock` 등)였다. `granted` 라벨이 없으니 "기다리는 락"만 고를 수도 없다. 이 지표는 락 종류별로 지금 잡혀 있는(또는 요청된) 락의 개수다.

```text
pg_locks_count{datname="o05",mode="accessexclusivelock"} 1
pg_locks_count{datname="o05",mode="accesssharelock"} 1
```

락을 기다리는 세션 수는 `pg_stat_activity_count`의 `wait_event_type` 라벨로 셀 수 있다. 실습에서 한 세션이 테이블을 잠근 채 있는 동안 다른 세션의 SELECT가 기다리게 만들자 `pg_stat_activity_count{...,wait_event="relation",wait_event_type="Lock"} 1`이 나왔다.

```promql
# 락을 기다리는 세션 수 (postgres_exporter 기본 지표)
sum by (instance) (pg_stat_activity_count{wait_event_type="Lock"})
```

얼마나 오래 기다리는지까지 보려면 커스텀 쿼리를 등록한다. 커스텀 쿼리 등록 (`queries.yaml`):

```yaml
pg_lock_waits:
  query: |
    SELECT
      count(*) AS wait_count,
      max(extract(epoch FROM (now() - query_start))) AS max_wait_seconds
    FROM pg_stat_activity
    WHERE wait_event_type = 'Lock'
  metrics:
    - wait_count:
        usage: "GAUGE"
        description: "Number of queries waiting for locks"
    - max_wait_seconds:
        usage: "GAUGE"
        description: "Maximum lock wait duration in seconds"
```

- `pg_lock_waits`: 지표 이름의 앞부분이다. 결과 칸 이름이 뒤에 붙어 `pg_lock_waits_wait_count`, `pg_lock_waits_max_wait_seconds`가 된다.
- `usage: "GAUGE"`: 지금 상태를 나타내는 값(게이지)이라는 뜻이다.
- `now() - query_start`: 쿼리가 시작한 뒤 지난 시간이다. 락을 기다리기 시작한 시각과 정확히 같지는 않지만, 락 대기 중인 쿼리라면 거의 같다.

`PG_EXPORTER_EXTEND_QUERY_PATH` 환경 변수(또는 `--extend.query-path`)로 이 파일을 넘겨 실행하자, 락 대기를 만들었을 때 `pg_lock_waits_wait_count{server="..."} 1`, `pg_lock_waits_max_wait_seconds{server="..."} 2.974919`가 나왔다. 기다리는 쿼리가 없을 때는 `max()`가 NULL이라 `NaN`(숫자 아님)으로 나온다. 다만 0.20.1은 시작할 때 `The extended queries.yaml config is DEPRECATED`라고 경고한다. 앞으로 없어질 기능이니, 기본 지표로 되는 것은 기본 지표로 보고 꼭 필요한 것만 커스텀 쿼리로 둔다.

#### Exporter 수집도 락에 걸린다 (심화)

::: info 처음 읽는다면
이 절은 큰 DDL이나 긴 락이 모니터링까지 멈추게 하는 경우에 대한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

실습 중 한 세션이 `LOCK TABLE orders_b IN ACCESS EXCLUSIVE MODE`로 테이블을 9초 동안 잡고 있자, postgres_exporter의 `/metrics` 응답도 9초가 걸렸다. 그동안 Exporter의 세션을 보니 `stat_user_tables` 수집 쿼리가 `wait_event_type = Lock`으로 기다리고 있었다. 테이블 크기와 통계를 읽으려면 그 테이블에 약한 락이라도 잡아야 하기 때문이다. Prometheus는 정해진 시간(`scrape_timeout`, 기본 10초) 안에 응답이 없으면 그 회차를 실패로 기록한다(`up` 지표가 0). 큰 ALTER로 `ACCESS EXCLUSIVE` 락이 오래 잡히면 "DB가 죽었다"는 알림과 빈 그래프가 함께 나올 수 있다. 모니터링이 갑자기 비면 락부터 의심한다.

## 4. 알림 설계

이 절에서는 지표를 사람에게 알리는 규칙을 본다. Prometheus의 알림 규칙(alerting rule)은 PromQL 조건(`expr`)이 정해진 시간(`for`) 동안 참이면 알림을 만든다. 알림은 Alertmanager로 가고, Alertmanager가 묶고, 거르고, 경로를 정해 Slack이나 PagerDuty로 보낸다. 규칙의 구조는 [옵저버빌리티 11장](/study/observability/11-recording-alerting-rules), 묶기와 억제는 [옵저버빌리티 14장](/study/observability/14-routing-grouping-silence), 좋은 알림의 원칙은 [옵저버빌리티 15장](/study/observability/15-slo-sli-alerting)에서 자세히 다룬다.

### p50/p95/p99를 함께 봐야 하는 이유

단일 백분위수만 보면 문제를 놓칠 수 있다. 세 값을 함께 보면 문제의 모양이 보인다.

| 시나리오 | p50 | p95 | p99 | 해석 |
|----------|-----|-----|-----|------|
| 정상 | 20ms | 80ms | 150ms | 건강한 상태 |
| 소수 슬로우 쿼리 | 20ms | 100ms | 2000ms | p99 급등, 특정 쿼리 문제 |
| 전반적 성능 저하 | 200ms | 500ms | 1500ms | DB 전체 부하 증가 |
| 디스크 I/O 포화 | 500ms | 2000ms | 5000ms | 인프라 문제 의심 |

(표의 숫자는 패턴을 보이기 위한 예시다.)

- 소수 슬로우 쿼리: p50은 그대로인데 p99만 튀었다. 대부분은 정상이고 일부 쿼리만 느리다. 특정 쿼리의 실행 계획이 바뀌었거나, 특정 데이터(예: 주문이 아주 많은 고객)만 느리거나, 락을 기다리는 쿼리를 의심한다. 슬로우 쿼리 로그로 범인을 찾는다([1장](/study/db-optimization/01-slow-query)).
- 전반적 성능 저하: p50까지 함께 올랐다. 모두가 느리다. QPS가 함께 올랐다면 부하, 그대로라면 CPU나 메모리 부족을 본다.
- 디스크 I/O 포화: 모든 백분위가 크게 올랐다. 1절의 버퍼 풀 미스나 디스크 지표를 함께 본다.

```promql
# Grafana PromQL: p50/p95/p99 함께 표시 (histogram 기반)
histogram_quantile(0.50, sum(rate(db_query_duration_seconds_bucket[5m])) by (le))
histogram_quantile(0.95, sum(rate(db_query_duration_seconds_bucket[5m])) by (le))
histogram_quantile(0.99, sum(rate(db_query_duration_seconds_bucket[5m])) by (le))
```

`db_query_duration_seconds`는 애플리케이션이 쿼리 시간을 히스토그램으로 기록한다고 가정한 예시 이름이다. 히스토그램은 "0.01초 이하 몇 개, 0.05초 이하 몇 개, ..."처럼 구간(버킷)마다 개수를 세는 지표이고, `_bucket` 시계열의 `le` 라벨이 구간의 위쪽 경계(less than or equal)다. 식을 안쪽부터 읽으면 이렇다.

1. `rate(..._bucket[5m])`: 구간별 개수가 최근 5분 동안 초당 얼마나 늘었는지 구한다.
2. `sum(...) by (le)`: 서버가 여러 대여도 같은 구간끼리 더한다. `le`는 남겨야 다음 단계에서 구간을 알 수 있다.
3. `histogram_quantile(0.99, ...)`: 구간별 개수로 99% 지점이 어느 구간에 들어가는지 찾고, 그 안에서 값을 추정한다.

추정값이라 버킷 경계를 촘촘하게 잡아야 정확하다. 자세한 내용은 [옵저버빌리티 9장](/study/observability/09-promql-basics)과 [10장](/study/observability/10-promql-advanced)에서 다룬다.

### Replication Lag: replay_lsn vs sent_lsn

PostgreSQL의 Replication Lag은 두 가지 방식으로 측정한다. 하나는 WAL 위치의 차이(바이트), 다른 하나는 시간이다. LSN(Log Sequence Number)은 WAL 안의 위치를 가리키는 번호다. `0/3000060`처럼 쓰고, 두 LSN을 빼면 그 사이의 바이트 수가 된다(PostgreSQL 18에서 `'0/3000060'::pg_lsn - '0/3000000'::pg_lsn`은 96).

```sql
-- 마스터에서: 각 레플리카의 Lag 확인
SELECT
    client_addr,
    state,
    sent_lsn,
    replay_lsn,
    (sent_lsn - replay_lsn) AS lag_bytes,
    write_lag,
    flush_lag,
    replay_lag
FROM pg_stat_replication;
```

주석의 "마스터"는 프라이머리를 말한다. 레플리카가 붙어 있지 않은 실습 DB에서 실행하면 (결과 없음, 0행)이다. 칸의 뜻은 PostgreSQL 공식 문서를 따르면 다음과 같다.

| 칸 | 뜻 |
|---|---|
| `sent_lsn` | 프라이머리가 이 연결로 보낸 마지막 WAL 위치 |
| `write_lsn` | 레플리카가 디스크에 쓴(아직 fsync 전) 마지막 위치 |
| `flush_lsn` | 레플리카가 디스크에 확실히 저장(fsync)한 마지막 위치 |
| `replay_lsn` | 레플리카가 DB에 적용해 조회에 보이게 된 마지막 위치 |
| `write_lag`, `flush_lag`, `replay_lag` | 프라이머리가 WAL을 저장한 뒤 레플리카가 쓰기, 저장, 적용을 마쳤다고 알려 오기까지 걸린 시간 |

- `sent_lsn - write_lsn`: 네트워크 버퍼에서 대기 중인 바이트
- `write_lsn - flush_lsn`: 디스크에 쓰였지만 fsync 미완료
- `flush_lsn - replay_lsn`: fsync 완료 후 적용 대기 중인 바이트

![WAL 위치를 한 줄에 놓고 replay_lsn, flush_lsn, write_lsn, sent_lsn, pg_current_wal_lsn() 순서로 표시한 그림. 구간마다 적용 대기, fsync 대기, 전송 중, 아직 안 보냄이라고 적었고 전체 복제 지연은 현재 위치에서 replay_lsn을 뺀 값이다](/images/study-db-optimization/10-replication-lsn-light.png)
![WAL 위치를 한 줄에 놓고 replay_lsn, flush_lsn, write_lsn, sent_lsn, pg_current_wal_lsn() 순서로 표시한 그림. 구간마다 적용 대기, fsync 대기, 전송 중, 아직 안 보냄이라고 적었고 전체 복제 지연은 현재 위치에서 replay_lsn을 뺀 값이다](/images/study-db-optimization/10-replication-lsn-dark.png)

위치는 언제나 `replay_lsn ≤ flush_lsn ≤ write_lsn ≤ sent_lsn ≤ pg_current_wal_lsn()` 순서다. 위 쿼리의 `sent_lsn - replay_lsn`은 "보낸 것 중 아직 적용하지 못한 양"이라, 프라이머리가 아직 보내지도 못한 부분이 빠진다. 사용자가 느끼는 지연 전체를 보려면 프라이머리의 현재 위치를 기준으로 뺀다.

```sql
-- 프라이머리에서: 현재 위치 기준 전체 지연(바이트)
SELECT client_addr, pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn) AS total_lag_bytes, replay_lag
FROM pg_stat_replication;

-- 레플리카에서: 마지막으로 적용한 트랜잭션이 프라이머리에서 커밋된 뒤 지난 시간
SELECT now() - pg_last_xact_replay_timestamp() AS replica_delay;
```

시간 칸을 읽을 때 주의할 점도 공식 문서에 있다. 레플리카가 완전히 따라잡고 더 보낼 WAL이 없으면 `replay_lag` 등은 마지막 측정값을 잠깐 보여 주다가 NULL이 된다. NULL을 "지연 0"이 아니라 "최근 측정 없음"으로 다룬다. 레플리카 쪽 `now() - pg_last_xact_replay_timestamp()`는 반대로, 프라이머리에 쓰기가 한동안 없으면 실제로는 지연이 없어도 시간이 갈수록 커진다.

```promql
# PromQL: 레플리카 Lag 바이트 수
pg_replication_slots_pg_wal_lsn_diff
# 또는 postgres_exporter의 pg_stat_replication 메트릭 활용
```

`pg_replication_slots_pg_wal_lsn_diff`는 postgres_exporter 0.20.1에도 있는 지표다. 실습에서 임시 복제 슬롯을 만들었다가 지우며 확인했더니, 슬롯마다(라벨 `slot_name`) 현재 WAL 위치와 슬롯이 아직 붙잡고 있는 위치(`restart_lsn`)의 차이를 바이트로 보여 줬다. 슬롯을 쓰는 레플리카가 멈추면 이 값이 끝없이 커지고 프라이머리의 디스크에 WAL이 쌓이므로, 슬롯을 쓴다면 꼭 본다. 레플리카별 지연은 다음 지표가 더 직접적이다.

```promql
# 프라이머리에서 본 레플리카별 지연(바이트): 현재 WAL 위치 - replay_lsn
max by (instance, application_name) (pg_stat_replication_pg_wal_lsn_diff)

# 레플리카에서 본 지연(초): Exporter를 레플리카에 붙여야 한다
pg_replication_lag_seconds

# MySQL 8.0.22 이상 레플리카의 지연(초)
mysql_slave_status_seconds_behind_source
```

`pg_replication_lag_seconds`는 postgres_exporter가 레플리카에서 `now() - pg_last_xact_replay_timestamp()`로 계산하되, 받은 WAL 위치와 적용한 위치가 같으면(따라잡았으면) 0으로 둔다. 위의 "쓰기가 없으면 계속 커지는" 오탐을 피하려는 처리다.

MySQL의 `Seconds_Behind_Source`에도 한계가 있다. 공식 문서에 따르면 이 값은 레플리카의 적용 스레드가 지금 처리 중인 변경이 프라이머리에서 기록된 시각과 현재 시각의 차이라, 네트워크가 느려 아직 받지 못한 변경은 반영되지 않는다. 복제 스레드가 멈추면 NULL이 되는데, mysqld_exporter는 숫자로 바꿀 수 없는 값을 건너뛰므로 지표 자체가 사라진다. 그래서 "지연이 크다"와 함께 "지표가 없다"도 알림 조건으로 둔다. 끝에서 끝까지 정확히 재려면 프라이머리가 1초마다 현재 시각을 쓰는 하트비트 테이블을 두고 레플리카에서 그 값을 비교한다(mysqld_exporter의 `--collect.heartbeat`가 pt-heartbeat 방식을 읽는다).

### 알림 피로 방지

알림이 너무 자주 발생하면 팀이 알림을 무시하게 된다(경보 피로, Alert Fatigue). 효과적인 알림 설계 원칙은 다음과 같다. 가장 먼저 할 일은 긴급도를 나누는 것이다.

![알림이 발생하면 긴급도를 분류해 Critical은 PagerDuty와 SMS로 즉시 호출하고 5분 이내에 응답하며, Warning은 업무 시간에 Slack 채널에서 처리하고 1시간 이내에 확인하고, Info는 알림 없이 대시보드에만 표시하는 경로](/images/study-db-optimization/10-alert-severity-light.png)
![알림이 발생하면 긴급도를 분류해 Critical은 PagerDuty와 SMS로 즉시 호출하고 5분 이내에 응답하며, Warning은 업무 시간에 Slack 채널에서 처리하고 1시간 이내에 확인하고, Info는 알림 없이 대시보드에만 표시하는 경로](/images/study-db-optimization/10-alert-severity-dark.png)

- Critical: 지금 사용자가 피해를 보고 있거나 곧 본다. 사람을 깨운다(PagerDuty, SMS). 5분 이내 응답.
- Warning: 그대로 두면 문제가 된다. 업무 시간에 Slack 채널에서 처리한다. 1시간 이내 확인.
- Info: 알 필요는 있지만 할 일은 없다. 알림을 보내지 않고 대시보드에만 표시한다.

알림 규칙 예시 (Prometheus AlertManager):

```yaml
groups:
  - name: db_alerts
    rules:
      - alert: HighReplicationLag
        expr: pg_replication_lag_seconds > 10
        for: 2m          # 2분 이상 지속될 때만 발화
        labels:
          severity: warning
        annotations:
          summary: "Replication lag is {{ $value }}s"

      - alert: LowBufferPoolHitRate
        expr: pg_buffer_hit_rate < 0.99
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "Buffer pool hit rate dropped to {{ $value | humanizePercentage }}"

      - alert: ConnectionUsageHigh
        expr: pg_connection_usage_ratio > 0.80
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "DB connection usage at {{ $value | humanizePercentage }}"
```

이 파일은 정확히는 Prometheus가 읽는 알림 규칙 파일이다(Alertmanager는 만들어진 알림을 받아 보내는 쪽이다). 한 규칙씩 읽으면 이렇다.

- `alert`: 알림 이름
- `expr`: 참이 되면 알림 후보가 되는 PromQL 조건
- `for`: 조건이 이 시간 동안 계속 참이어야 발화한다. 그 전까지는 pending(대기) 상태다.
- `labels.severity`: 긴급도. Alertmanager가 이 값으로 경로를 고른다.
- `annotations.summary`: 사람이 읽을 요약. `$value`는 조건식의 현재 값이고, `humanizePercentage`는 0.83 같은 비율을 83%처럼 바꿔 보여 준다.

`pg_buffer_hit_rate`와 `pg_connection_usage_ratio`는 Exporter가 주는 지표가 아니다. 1절의 식을 미리 계산해 새 이름으로 저장하는 기록 규칙(recording rule)을 함께 둔다고 가정한 이름이다. 예를 들면 다음과 같다.

```yaml
groups:
  - name: db_recording
    rules:
      - record: pg_buffer_hit_rate
        expr: |
          sum by (instance) (rate(pg_stat_database_blks_hit[5m]))
          /
          (
            sum by (instance) (rate(pg_stat_database_blks_hit[5m]))
            + sum by (instance) (rate(pg_stat_database_blks_read[5m]))
          )
      - record: pg_connection_usage_ratio
        expr: |
          sum by (instance) (pg_stat_activity_count)
          / on (instance)
          pg_settings_max_connections
```

알림 규칙과 이 기록 규칙, 그리고 이 장에 나온 다른 PromQL을 promtool 3.15.1(Prometheus에 딸린 검사 도구)의 `promtool check rules`로 검사해 모두 문법 오류가 없음을 확인했다(규칙 20개).

`for`가 짧은 스파이크를 정말 거르는지도 promtool의 단위 테스트(`promtool test rules`)로 확인했다. 30초마다 평가한다고 두고, 레플리카 두 대의 지연 값을 다음처럼 넣었다.

- replica-1: 0, 0, 15, 15, 15, 15, 15, 15, 15초 (1분부터 15초 지연이 계속)
- replica-2: 0, 0, 30, 0, 0, 0, 0, 0, 0초 (1분에 한 번만 30초로 튐)

테스트는 "1분 30초에는 발화한 알림이 없고, 3분에는 replica-1만 `Replication lag is 15s`로 발화한다"는 기대를 통과했다.

![for 2m 조건의 동작. replica-1은 1분부터 기준 10초를 넘어 pending이 되고 2분을 채운 3분에 firing이 된다. replica-2는 1분에 한 번 30초로 튀어 pending이 되었다가 다음 평가에서 조건이 풀려 발화하지 않는다](/images/study-db-optimization/10-alert-for-light.png)
![for 2m 조건의 동작. replica-1은 1분부터 기준 10초를 넘어 pending이 되고 2분을 채운 3분에 firing이 된다. replica-2는 1분에 한 번 30초로 튀어 pending이 되었다가 다음 평가에서 조건이 풀려 발화하지 않는다](/images/study-db-optimization/10-alert-for-dark.png)

`for`를 너무 길게 잡으면 진짜 장애도 늦게 알게 된다. 연결이 거부되기 시작하는 것처럼 바로 사용자가 피해를 보는 조건은 짧게(예: 1분), 버퍼 풀 히트율처럼 천천히 나빠지는 조건은 길게(예: 5~15분) 둔다.

알림 피로 방지 체크리스트:
- `for` 조건으로 일시적 스파이크는 알림 제외
- 동일 알림 반복 전송은 `repeat_interval`로 억제
- 야간 Warning 알림은 업무 시간으로 라우팅
- 월 1회 알림 리뷰: 실제로 대응한 알림 vs 노이즈 구분

나머지 셋은 Alertmanager 설정으로 한다. Alertmanager의 기본값은 `group_wait` 30초(처음 알림을 묶어 보내기 전 기다리는 시간), `group_interval` 5분(같은 묶음에 새 알림이 생겼을 때 다시 보내는 간격), `repeat_interval` 4시간(같은 알림을 다시 보내는 간격)이다. 다음은 긴급도별 경로, 야간 Warning 미루기, 억제를 한꺼번에 보인 예다.

```yaml
route:
  receiver: slack-db                  # 기본: Slack 채널
  group_by: ['alertname', 'instance'] # 같은 알림 이름, 같은 서버끼리 묶는다
  group_wait: 30s
  group_interval: 5m
  repeat_interval: 4h
  routes:
    - matchers:
        - severity="critical"
      receiver: pagerduty-db          # Critical은 당번을 호출한다
    - matchers:
        - severity="warning"
      receiver: slack-db
      mute_time_intervals: [off-hours] # 밤과 주말에는 보내지 않고, 업무 시간에 아직 울리고 있으면 보낸다

time_intervals:
  - name: off-hours
    time_intervals:
      - weekdays: ['saturday', 'sunday']
      - times:
          - start_time: '00:00'
            end_time: '09:00'
          - start_time: '19:00'
            end_time: '24:00'
        location: 'Asia/Seoul'

inhibit_rules:
  - source_matchers:
      - alertname="PostgresDown"      # DB가 통째로 죽었으면
    target_matchers:
      - severity="warning"            # 같은 서버의 Warning 알림은 누른다
    equal: ['instance']

receivers:
  - name: slack-db
    slack_configs:
      - api_url: https://hooks.slack.com/services/EXAMPLE
        channel: '#db-alerts'
  - name: pagerduty-db
    pagerduty_configs:
      - routing_key: EXAMPLE-ROUTING-KEY
```

이 설정 파일은 Alertmanager에 딸린 `amtool check-config`(0.34.2)로 검사해 문법 오류가 없음을 확인했다(Slack 주소와 PagerDuty 키는 예시 값이다).

- `group_by`: 레플리카 10대가 한꺼번에 지연되면 알림 10개가 아니라 서버별로 묶인 알림이 간다.
- `mute_time_intervals`: 정한 시간에는 보내지 않는다. 알림이 그 뒤에도 울리고 있으면 업무 시간이 시작될 때 보낸다.
- `inhibit_rules`: 원인 알림(`PostgresDown`)이 울리는 동안 같은 서버(`equal: ['instance']`)의 결과 알림들(지연, 히트율 등 Warning)을 누른다. 하나의 장애로 알림 수십 개가 쏟아지는 것을 막는다.

마지막으로, 알림은 원인보다 증상에 건다. "CPU 80%"는 원인 후보일 뿐 사용자가 피해를 보는지 알려 주지 않는다. "p99 지연이 기준을 넘음", "연결이 거부됨"처럼 사용자가 느끼는 증상에 Critical을 걸고, 원인 지표는 대시보드와 Warning으로 둔다. 알림마다 annotations에 대응 문서(runbook) 링크를 넣어, 새벽에 깬 당번이 무엇부터 볼지 바로 알게 한다. 그리고 한 달에 한 번, 울렸지만 아무도 행동하지 않은 알림은 지우거나 등급을 낮춘다.

::: tip 핵심 정리
- 핵심 메트릭은 QPS, Latency p99, Connection Usage, Replication Lag, Buffer Pool Hit Rate 5가지다. 숫자 하나보다 기준선과의 차이, 지표끼리의 조합을 본다.
- p99는 100개를 줄 세운 99번째 값이다. 평균은 느린 소수를 가리므로 p50, p95, p99를 함께 본다.
- 카운터는 `rate()`로 바꿔 최근 구간의 값을 본다. 버퍼 풀 히트율을 누적값으로 보면 최근 급락을 놓친다.
- Exporter는 postgres_exporter(9187), mysqld_exporter(9104), redis_exporter(9121)를 사용한다. mysqld_exporter 0.15.0 이상은 `DATA_SOURCE_NAME` 대신 `--mysqld.address`와 `MYSQLD_EXPORTER_PASSWORD`를 쓴다.
- Grafana 공식 대시보드 ID 9628(PostgreSQL), 7362(MySQL)을 기반으로 시작하되, 지표 이름이 맞는지 확인하고 팀 대시보드를 따로 만든다.
- 알림은 긴급도별로 분류하고 `for` 조건으로 일시적 스파이크를 필터링한다. 묶기, 반복 간격, 억제로 알림 수를 줄이고, 울리면 반드시 행동하는 알림만 남긴다.
:::

## 다음 챕터

- 다음: [11장 PostgreSQL 운영: VACUUM과 Autovacuum](/study/db-optimization/11-postgresql)
