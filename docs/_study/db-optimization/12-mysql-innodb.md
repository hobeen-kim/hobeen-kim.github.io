---
title: "MySQL InnoDB 튜닝: 버퍼 풀과 로그 설정"
description: "InnoDB 버퍼 풀 크기와 히트율, Change Buffer와 Adaptive Hash Index, innodb_flush_log_at_trx_commit과 sync_binlog, Online DDL과 binlog 포맷, 레플리카 지연을 MySQL 8.4에서 확인하며 익힌다."
date: 2026-04-14
tags: [DB최적화, MySQL, InnoDB, 버퍼풀, ChangeBuffer]
prev: /study/db-optimization/11-postgresql
next: null
---

# MySQL InnoDB 튜닝: 버퍼 풀과 로그 설정

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) InnoDB 버퍼 풀이란 무엇이고 크기는 어떻게 정하는가?
버퍼 풀은 InnoDB가 디스크의 데이터·인덱스 페이지를 메모리에 올려 두는 캐시이고, DB 전용 서버라면 물리 메모리의 70~80% 안팎을 주고 히트율을 보며 조정한다.

쿼리는 필요한 페이지를 먼저 버퍼 풀에서 찾고, 없을 때만 디스크를 읽는다. 그래서 자주 쓰는 데이터가 버퍼 풀에 다 들어가면 디스크 읽기가 거의 사라진다.

비율의 근거는 두 가지다. MySQL 매뉴얼은 "전용 서버에서는 물리 메모리의 최대 80%를 버퍼 풀에 주는 경우가 많다"고 한다. `innodb_dedicated_server`를 켜면 메모리가 4GB를 넘는 서버에서 75%, 1~4GB에서 50%로 자동 설정한다. 나머지 메모리는 OS, 커넥션마다 잡는 정렬·조인 버퍼, 로그 버퍼, 임시 테이블이 쓴다. 애플리케이션과 같은 서버라면 50~60%로 낮춘다.

정한 뒤에는 히트율(1 - 디스크 읽기 수 / 전체 읽기 요청 수)이 99% 이상인지 확인한다. MySQL 8.4의 기본값은 128MB라서 운영 서버에서는 반드시 바꿔야 한다. 크기는 재시작 없이 `SET GLOBAL`로 바꿀 수 있다. 자세한 설명은 1절.

면접 팁: 숫자만 말하지 말고 "나머지 메모리를 누가 쓰는지"와 "히트율로 검증한다"까지 말한다.
:::

::: details Q2. (기본) innodb_flush_log_at_trx_commit 값 0, 1, 2는 각각 무엇이고 어떤 트레이드오프가 있는가?
커밋할 때 리두 로그를 디스크까지 확실히 내릴지(1), OS에만 넘길지(2), 1초마다 몰아서 할지(0)를 정하는 설정이다. 1은 가장 안전하고 느리며, 0과 2는 빠른 대신 장애 때 최대 약 1초치 커밋을 잃을 수 있다.

| 값 | 커밋할 때 하는 일 | mysqld만 죽으면 | OS 장애·정전 |
|---|---|---|---|
| 1 (기본) | 로그를 쓰고 fsync까지 한다 | 잃지 않는다 | 잃지 않는다 |
| 2 | OS 페이지 캐시까지만 쓴다. fsync는 1초마다 | 잃지 않는다 | 최대 약 1초 |
| 0 | 아무것도 안 한다. 쓰기와 fsync 모두 1초마다 | 최대 약 1초 | 최대 약 1초 |

fsync는 OS가 메모리에 모아 둔 쓰기를 디스크에 확실히 내리게 하는 시스템 호출이다. 1초는 `innodb_flush_log_at_timeout`(기본 1)이 정하며, 공식 문서는 정확히 1초마다라고 보장하지 않는다고 밝힌다. 결제처럼 한 건도 잃으면 안 되는 데이터는 1, 다시 넣으면 되는 대량 적재는 0이나 2를 쓴다. 자세한 설명은 3절.
:::

::: details Q3. (기본) binlog 포맷 STATEMENT, ROW, MIXED의 차이는? STATEMENT는 왜 위험한가?
STATEMENT는 실행한 SQL 문장을, ROW는 바뀐 행의 값을 기록한다. MIXED는 평소 STATEMENT로 쓰다가 위험한 문장만 ROW로 쓴다. STATEMENT는 레플리카가 같은 SQL을 다시 실행하므로, 실행할 때마다 결과가 달라지는 문장이면 프라이머리와 레플리카의 데이터가 어긋난다.

위험한 예는 `UUID()`, `RAND()`, `SYSDATE()`를 쓰는 문장과 `LIMIT`이 붙은 UPDATE·DELETE다. MySQL 8.4.13에서 STATEMENT로 바꿔 실행하자 이런 문장마다 "Unsafe statement written to the binary log" 메시지(1592)가 났다. `NOW()`는 binlog에 원래 실행 시각이 함께 기록되므로 안전했다.

ROW는 결과가 정확한 대신 크다. 1,000행을 고친 UPDATE 한 문장이 STATEMENT로는 114바이트, ROW로는 223,071바이트였다. MySQL 8.4의 기본값은 ROW이고, `binlog_format` 설정 자체가 앞으로 없앨 예정(deprecated)이라 새 시스템은 ROW만 쓰면 된다. 자세한 설명은 5절.
:::

::: details Q4. (기본) 레플리카 지연(Replication Lag)은 왜 생기고 어떻게 줄이는가?
레플리카는 프라이머리가 커밋한 변경을 binlog로 받아 다시 실행하므로, 다시 실행하는 속도가 프라이머리가 변경을 만드는 속도를 못 따라가면 지연이 생긴다.

흔한 원인은 넷이다.

1. 큰 DDL: 프라이머리에서 10분 걸린 `ALTER TABLE`은 끝난 뒤에야 binlog에 기록되고, 레플리카가 다시 10분 동안 실행한다. 그동안 뒤의 트랜잭션은 기다린다.
2. 한 번에 수백만 행을 바꾸는 큰 트랜잭션.
3. 적용 병렬성 부족: 프라이머리는 여러 커넥션이 동시에 쓰는데 레플리카가 한 줄로 적용하면 밀린다. MySQL 8.4는 기본으로 워커 4개가 병렬 적용한다.
4. 레플리카의 하드웨어가 약하거나, 레플리카에서 무거운 조회가 돈다.

줄이는 법: 큰 작업은 잘게 나눠 한가할 때 하고, DDL은 가능하면 `ALGORITHM=INSTANT`로 한다. 큰 테이블 변경은 gh-ost처럼 지연을 보며 속도를 조절하는 도구를 쓰고, 필요하면 병렬 워커를 늘린다. 지연은 `SHOW REPLICA STATUS`의 `Seconds_Behind_Source`로 본다. 자세한 설명은 6절.
:::

::: details Q5. (심화) Change Buffer는 무슨 일을 하고, MySQL 8.4에서 기본값은 어떻게 바뀌었는가?
Change Buffer는 고유하지 않은 세컨더리 인덱스의 변경을, 그 인덱스 페이지가 버퍼 풀에 없을 때 바로 디스크에서 읽어 고치지 않고 따로 적어 두었다가 나중에 몰아서 반영하는 장치다. MySQL 8.4부터 기본값이 꺼짐(`innodb_change_buffering = none`)으로 바뀌었다. 8.0까지는 `all`이었다.

세컨더리 인덱스는 값 순서로 정렬돼 있어 INSERT마다 고칠 페이지가 여기저기 흩어져 있다. 그 페이지를 일일이 디스크에서 읽으면 랜덤 I/O가 많아지므로, 변경을 미뤄 두었다가 그 페이지가 다른 이유로 읽힐 때 병합한다. 고유 인덱스는 중복 검사를 하려면 어차피 페이지를 읽어야 해서 대상이 아니다.

기본값을 바꾼 이유를 공식 문서가 따로 밝히지는 않는다. 다만 문서가 드는 약점은 분명하다. 버퍼 풀 메모리를 나눠 쓴다. 많이 쌓이면 병합에 몇 시간이 걸리고 그동안 I/O가 늘어난다. 자주 쓰는 데이터가 버퍼 풀에 거의 다 들어가면 이득이 없다. 랜덤 읽기가 빠른 SSD에서는 효과가 더 작다. 쓰기 위주의 디스크 I/O 병목 환경이라면 `SET GLOBAL innodb_change_buffering = all`로 켜고 벤치마크로 확인한다. 자세한 설명은 2절.
:::

::: details Q6. (심화) Online DDL의 INSTANT, INPLACE, COPY는 어떻게 다른가?
INSTANT는 테이블 정의(메타데이터)만 고치고, INPLACE는 엔진 안에서 테이블을 고치거나 다시 만들되 그동안 DML을 받으며, COPY는 새 테이블에 행을 다 복사하는 동안 쓰기를 막는다.

| ALGORITHM | 하는 일 | 그동안 DML | 예 |
|---|---|---|---|
| INSTANT | 메타데이터만 고친다 | 가능 | 컬럼 추가·삭제 |
| INPLACE | 제자리에서 고치거나 다시 만든다 | 대부분 가능 (LOCK=NONE) | 세컨더리 인덱스 추가, 기본 키 추가 |
| COPY | 새 테이블로 전부 복사한다 | 쓰기 막힘 (LOCK=SHARED면 읽기만) | 컬럼 타입 변경 |

`ALGORITHM`과 `LOCK`을 명시하면, 그 방식이 안 될 때 MySQL이 느린 방식으로 몰래 바꾸지 않고 오류를 낸다. MySQL 8.4.13에서 컬럼 타입 변경을 `ALGORITHM=INPLACE`로 요청하자 `Cannot change column type INPLACE. Try ALGORITHM=COPY.` 오류가 났다. 외래 키 추가는 `foreign_key_checks=0`일 때만 INPLACE가 된다. INSTANT로 컬럼을 추가·삭제할 수 있는 횟수는 테이블마다 64번(행 버전 64개)이고, 넘으면 테이블을 한 번 다시 만들어야 한다. 자세한 설명은 4절.
:::

::: details Q7. (심화) sync_binlog=1과 innodb_flush_log_at_trx_commit=1을 함께 쓰는 이유는?
둘 다 1이어야 커밋된 트랜잭션이 리두 로그와 binlog 양쪽에서 디스크까지 내려가, 정전이 나도 데이터를 잃지 않고 프라이머리와 레플리카가 어긋나지도 않기 때문이다.

binlog를 켠 MySQL은 커밋 때 로그 두 개에 쓴다. InnoDB의 리두 로그(장애 복구용)와 서버의 binlog(복제와 시점 복구용)다. 둘을 맞추려고 내부에서 2단계 커밋을 한다. InnoDB에 먼저 준비(prepare)를 기록하고, binlog에 쓴 뒤, InnoDB에 커밋을 기록한다. `sync_binlog=1`이면 커밋 전에 binlog를 fsync하므로, 정전 뒤 binlog에 없는 트랜잭션은 준비 상태로만 남아 복구 때 롤백된다. 그래서 "데이터에는 있는데 binlog(레플리카)에는 없다" 같은 어긋남이 생기지 않는다.

한쪽이라도 1이 아니면 장애 뒤 프라이머리의 데이터와 레플리카로 간 binlog가 서로 다른 트랜잭션을 가질 수 있다. MySQL 8.4의 기본값은 둘 다 1이다. 대가는 커밋마다 fsync가 두 번 드는 것인데, 여러 커밋을 한 번의 fsync로 묶는 그룹 커밋이 비용을 줄인다. 자세한 설명은 3절.

면접 팁: "1/1이면 완벽하다"로 끝내지 말고, 디스크나 OS가 fsync 완료를 거짓으로 알리면 이 설정으로도 보장되지 않는다는 공식 문서의 주의까지 말하면 좋다.
:::

::: details Q8. (심화) Adaptive Hash Index란 무엇이고 언제 끄는가?
Adaptive Hash Index(AHI)는 자주 찾는 인덱스 페이지에 대해 B+Tree를 내려가지 않고 한 번에 찾도록 InnoDB가 메모리에 스스로 만드는 해시 인덱스이고, 이득보다 경합이 크면 끈다. MySQL 8.4부터 기본값이 OFF다. 8.0까지는 ON이었다.

B+Tree 검색은 루트에서 리프까지 여러 페이지를 거친다. InnoDB는 검색 패턴을 지켜보다가, 같은 페이지를 같은 방식으로 자주 찾으면 검색 키의 앞부분으로 해시를 만든다. 어느 페이지에 만들지는 InnoDB가 정하고, 사람은 기능 전체를 켜고 끄는 것(`innodb_adaptive_hash_index`)과 파티션 수(`innodb_adaptive_hash_index_parts`, 기본 8)만 정한다.

공식 문서에 따르면 동시 조인이 많은 무거운 워크로드에서는 해시를 지키는 래치가 경합 지점이 되고, `LIKE '%...'` 같은 조회는 이득이 없다. 그래서 실제 워크로드로 켠 경우와 끈 경우를 벤치마크해 고르라고 한다. `SET GLOBAL`로 재시작 없이 바꿀 수 있다. 자세한 설명은 2절.
:::

::: info 학습 목표
- 버퍼 풀이 하는 일을 설명하고, 서버 메모리에 맞는 크기를 정해 히트율로 확인할 수 있다.
- Change Buffer와 Adaptive Hash Index가 무엇인지 설명하고, MySQL 8.4에서 바뀐 기본값을 알고 켤지 판단할 수 있다.
- innodb_flush_log_at_trx_commit 0·1·2와 sync_binlog를 장애 종류별로 무엇을 잃는지로 비교할 수 있다.
- Online DDL 알고리즘(INSTANT, INPLACE, COPY)과 binlog 포맷(STATEMENT, ROW, MIXED)을 상황에 맞게 고를 수 있다.
- DDL이 레플리카 지연을 만드는 이유와 줄이는 방법을 설명할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 12장 데이터는 어떻게 저장되는가](/study/database/12-storage-structure), [데이터베이스 18장 트랜잭션과 ACID](/study/database/18-transaction-acid), [데이터베이스 22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제](/study/database/22-connection-partition-replication)
- 이 장에서 처음 나오는 말
  - 버퍼 풀: InnoDB가 디스크의 페이지를 올려 두는 메모리 캐시.
  - 히트율: 읽기 요청 가운데 디스크를 읽지 않고 버퍼 풀에서 끝난 비율.
  - 리두 로그: 커밋한 변경을 장애 뒤 다시 적용하려고 먼저 남기는 InnoDB의 로그.
  - fsync: OS가 메모리에 모아 둔 파일 쓰기를 디스크에 확실히 내리게 하는 시스템 호출.
  - 바이너리 로그(binlog): MySQL 서버가 데이터 변경을 순서대로 적는 로그. 복제와 시점 복구에 쓴다.
  - Online DDL: 테이블 구조를 바꾸는 동안에도 읽기와 쓰기를 받는 MySQL의 DDL 방식.
:::

책상과 책장을 떠올려 보자. 책장(디스크)의 책을 매번 가지러 가면 느리니, 자주 보는 책을 책상(버퍼 풀)에 펼쳐 둔다. 책상이 넓을수록 책장에 덜 가지만, 방(메모리)에는 다른 짐(OS, 커넥션)을 둘 자리도 남겨야 한다. 이 장은 그 책상의 크기를 정하는 일부터, 고친 내용을 공책(로그)에 언제 확실히 적어 둘지, 손님을 받으면서 책장 구조를 바꾸는 공사(DDL)를 어떻게 할지까지 MySQL(InnoDB)의 운영 설정을 다룬다.

[11장](/study/db-optimization/11-postgresql)이 PostgreSQL의 운영 과제를 다뤘다면, 이 장은 MySQL에서 같은 자리를 차지하는 설정들이다. 설정값과 기본값은 검증용 MySQL 8.4.13 컨테이너와 MySQL 8.4 공식 문서로 확인했다.

## 1. 버퍼 풀 설정

이 절에서는 InnoDB 성능에 가장 큰 영향을 주는 설정인 버퍼 풀 크기를 정하는 법과, 그 크기가 충분한지 확인하는 법을 본다.

### 버퍼 풀이란

InnoDB 버퍼 풀(Buffer Pool)은 디스크에서 읽은 데이터 페이지와 인덱스 페이지를 메모리에 캐싱하는 공간이다. 쿼리가 데이터를 읽을 때 디스크 대신 메모리에서 제공하므로, 버퍼 풀이 클수록 디스크 I/O가 줄어들고 성능이 향상된다.

페이지는 InnoDB가 디스크와 메모리 사이에서 데이터를 주고받는 단위로, 기본 16KB다(`innodb_page_size` = 16384). 행 하나를 읽어도 그 행이 든 페이지 전체를 버퍼 풀에 올린다. 필요한 페이지가 버퍼 풀에 있으면 캐시 히트, 없어서 디스크를 읽으면 캐시 미스다.

버퍼 풀이 가득 차면 오래 안 쓴 페이지부터 내보낸다(LRU 방식). InnoDB는 새로 읽은 페이지를 목록 맨 앞이 아니라 중간(뒤쪽 3/8 구간의 머리)에 넣는다. 한 번 크게 훑고 마는 풀 테이블 스캔이 자주 쓰는 페이지를 밀어내지 않게 하려는 장치다. 고친 페이지(더티 페이지)는 바로 디스크에 쓰지 않고 버퍼 풀에 두었다가 나중에 모아서 쓴다. 이런 바탕 개념은 [데이터베이스 12장](/study/database/12-storage-structure)에서 그림과 함께 다룬다.

### 권장 설정

DB 전용 서버에서는 전체 메모리의 70~80%를 버퍼 풀에 할당한다.

이 숫자에는 근거가 있다.

- MySQL 매뉴얼: "전용 서버에서는 물리 메모리의 최대 80%를 버퍼 풀에 주는 경우가 많다."
- `innodb_dedicated_server`: 이 옵션을 켜면 MySQL이 메모리를 보고 버퍼 풀을 스스로 정하는데, 4GB를 넘는 서버에서는 메모리의 75%를 준다(아래 표).

```ini
# /etc/mysql/mysql.conf.d/mysqld.cnf

# 16GB 서버 예시: 12GB 할당 (75%)
innodb_buffer_pool_size = 12G

# 버퍼 풀 인스턴스 수: 1GB당 1개, 최대 64개
# 12GB → 8개 (병렬 접근 시 락 경합 감소)
innodb_buffer_pool_instances = 8
```

- `innodb_buffer_pool_size`: 버퍼 풀 전체 크기다. MySQL 8.4의 기본값은 128MB(134217728바이트)로, 운영 서버에는 너무 작다. 서버가 도는 중에도 `SET GLOBAL innodb_buffer_pool_size = ...`로 바꿀 수 있다(5.7.5부터).
- `innodb_buffer_pool_instances`: 버퍼 풀을 몇 조각으로 나눌지다. 여러 스레드가 버퍼 풀을 동시에 쓸 때 조각마다 따로 잠가서 경합을 줄인다. 공식 문서의 기준은 "조각 하나가 1GB 이상이 되게"다. 주석의 "1GB당 1개"는 이 하한을 뜻하고, 12GB를 8개로 나누면 조각 하나가 1.5GB다. 이 값은 재시작해야 바뀐다.
- MySQL 8.4에서 `innodb_buffer_pool_instances`를 따로 정하지 않으면, 버퍼 풀이 1GB 이하일 때 1이고, 그보다 크면 "(버퍼 풀 크기 / 청크 크기 128MB)의 절반"과 "논리 CPU 수의 1/4" 가운데 작은 값(1~64)이다. 8.0까지는 8(버퍼 풀이 1GB 미만이면 1)이었다. 검증용 컨테이너는 버퍼 풀이 128MB라 1이었다.

메모리 할당 가이드:

| 서버 메모리 | 버퍼 풀 권장 크기 | innodb_buffer_pool_instances |
|------------|------------------|------------------------------|
| 4GB | 2~3GB | 2 |
| 16GB | 10~12GB | 8 |
| 32GB | 22~25GB | 16 |
| 64GB | 45~50GB | 32 |
| 128GB | 90~100GB | 64 |

DB와 애플리케이션이 같은 서버에 있는 경우에는 50~60%로 낮춘다. OS 커널 캐시, 연결 스레드, 정렬 버퍼 등에 사용할 메모리를 남겨야 한다.

![16GB 서버에서 버퍼 풀에 주는 메모리: DB 전용 서버와 애플리케이션과 함께 쓰는 서버](/images/study-db-optimization/12-memory-split-light.png)
![16GB 서버에서 버퍼 풀에 주는 메모리: DB 전용 서버와 애플리케이션과 함께 쓰는 서버](/images/study-db-optimization/12-memory-split-dark.png)

버퍼 풀 밖에서 메모리를 쓰는 것을 구체적으로 보면 다음과 같다.

- 커넥션마다 잡는 버퍼: 정렬(`sort_buffer_size`), 조인(`join_buffer_size`) 버퍼는 쿼리가 필요할 때 커넥션마다 따로 잡는다. 커넥션이 수백 개면 합이 커진다.
- 로그 버퍼(`innodb_log_buffer_size`): 리두 로그를 디스크에 쓰기 전에 모으는 곳이다. MySQL 8.4 기본값은 64MB다.
- 내부 임시 테이블: 큰 GROUP BY나 정렬 중간 결과를 담는다. 8.4 기본 상한(`temptable_max_ram`)은 전체 메모리의 3%(1~4GB 범위)다.
- OS 자체와 파일 캐시.

리눅스에서 MySQL 8.4의 기본 `innodb_flush_method`는 `O_DIRECT`다. 데이터 파일을 OS 파일 캐시를 거치지 않고 읽고 쓰므로, 같은 페이지를 버퍼 풀과 OS 캐시에 두 번 담는 낭비가 없다. 버퍼 풀에 메모리를 크게 주는 것이 합리적인 이유 가운데 하나다.

### innodb_dedicated_server로 자동 설정 (심화)

::: info 처음 읽는다면
이 절은 버퍼 풀을 MySQL이 스스로 정하게 하는 옵션의 세부다. 처음에는 건너뛰고 "히트율 확인"으로 가도 된다.
:::

`innodb_dedicated_server`를 켜고 서버를 시작하면 InnoDB가 서버 메모리와 CPU를 보고 두 값을 정한다(MySQL 8.4 기준).

| 감지한 서버 메모리 | innodb_buffer_pool_size |
|---|---|
| 1GB 미만 | 128MB (기본값) |
| 1GB ~ 4GB | 메모리 × 0.5 |
| 4GB 초과 | 메모리 × 0.75 |

- `innodb_redo_log_capacity`(리두 로그 전체 크기): 논리 CPU 수 / 2 GB, 최대 16GB. 기본값은 100MB다.
- MySQL 8.0에서는 `innodb_flush_method`도 정했지만, 8.4에서는 정하지 않는다.
- 설정 파일에 값을 직접 적은 항목은 그 값이 이기고, 시작할 때 경고가 로그에 남는다.
- 시작할 때 한 번만 계산한다. 공식 문서는 다른 프로그램과 자원을 나눠 쓰는 서버에서는 쓰지 말라고 한다.

검증용 MySQL 8.4.13은 이 옵션이 꺼져 있었다(`OFF`, 기본값).

### 히트율 확인

버퍼 풀 히트율이 99% 미만이면 빈번한 디스크 I/O가 발생하고 있으므로 버퍼 풀 확장을 검토한다. 히트율은 "읽기 요청 가운데 디스크를 안 읽고 끝난 비율"이고, 계산식은 `1 - (디스크에서 읽은 횟수 / 전체 읽기 요청 수)`다.

```sql
-- 버퍼 풀 히트율 확인
SELECT
    variable_name,
    variable_value
FROM performance_schema.global_status
WHERE variable_name IN (
    'Innodb_buffer_pool_read_requests',   -- 총 읽기 요청
    'Innodb_buffer_pool_reads'            -- 디스크에서 읽은 횟수 (캐시 미스)
);

-- 히트율 계산 쿼리
SELECT
    round(
        (1 - (
            (SELECT variable_value FROM performance_schema.global_status
             WHERE variable_name = 'Innodb_buffer_pool_reads') /
            (SELECT variable_value FROM performance_schema.global_status
             WHERE variable_name = 'Innodb_buffer_pool_read_requests')
        )) * 100, 4
    ) AS buffer_pool_hit_rate_pct;
```

- `performance_schema.global_status`는 서버의 상태 카운터를 표로 보여 준다. `SHOW GLOBAL STATUS`와 같은 내용이다.
- 두 번째 쿼리는 위 계산식을 그대로 SQL로 옮긴 것이다. `round(..., 4)`로 소수 넷째 자리까지 남긴다.

여러 실습 데이터베이스가 함께 돌던 검증용 MySQL 8.4.13(버퍼 풀 128MB)에서 실행한 결과다.

| variable_name | variable_value |
|---|---|
| Innodb_buffer_pool_read_requests | 75742226 |
| Innodb_buffer_pool_reads | 96756 |

| buffer_pool_hit_rate_pct |
|---|
| 99.8723 |

7,574만 번 읽기 요청 가운데 디스크를 읽은 것은 9만 6천여 번이라 히트율이 99.87%다. 두 가지를 주의한다.

- 이 카운터는 서버가 켜진 뒤의 누적값이라, 지금 상태가 아니라 평균이다. 최근 상태를 보려면 1분쯤 간격으로 두 번 재서 차이로 계산한다. `SHOW ENGINE INNODB STATUS`의 `BUFFER POOL AND MEMORY` 절에 있는 `Buffer pool hit rate 994 / 1000`처럼, 최근 구간의 1000분율을 보여 주는 줄도 있다(같은 서버에서 99.4%였다).
- 히트율이 높아도 느릴 수 있다. 히트율은 "읽은 페이지를 어디서 가져왔나"만 말해 준다. 필요 없는 페이지를 많이 읽는 쿼리는 히트율이 100%여도 느리다.

99% 미만 대응 방법:
1. 버퍼 풀 크기 증설 (서버 메모리 여유가 있는 경우)
2. 서버 메모리 증설 후 버퍼 풀 재조정
3. 자주 접근하는 테이블/인덱스를 식별하여 불필요한 풀 스캔 제거

세 번째 방법에서 "버퍼 풀을 누가 차지하는지"는 아래 쿼리로 본다.

```sql
-- 버퍼 풀에서 가장 많은 페이지를 차지하는 테이블
SELECT table_name, index_name,
       count(*) AS pages,
       count(*) * 16 / 1024 AS size_mb   -- 기본 페이지 크기 16KB
FROM information_schema.innodb_buffer_page
GROUP BY table_name, index_name
ORDER BY pages DESC
LIMIT 20;
```

::: warning 운영 서버에서는 조심해서 쓴다
`information_schema.innodb_buffer_page`는 버퍼 풀의 페이지를 하나하나 훑어 만드는 표다. 공식 문서는 성능 영향을 알고 받아들일 수 있다고 판단한 경우가 아니면 운영 서버에서 조회하지 말고, 테스트 서버에서 문제를 재현해 조회하라고 권한다. 버퍼 풀이 수십 GB면 이 쿼리 자체가 무겁다.
:::

같은 검증용 서버에서 실행한 결과의 위 3행이다(다른 실습 데이터베이스 이름이 보인다).

| table_name | index_name | pages | size_mb |
|---|---|---|---|
| \`o02\`.\`orders\` | PRIMARY | 5571 | 87.0469 |
| NULL | NULL | 1988 | 31.0625 |
| \`d07\`.\`employee_details\` | PRIMARY | 360 | 5.6250 |

- 128MB 버퍼 풀(8192페이지) 가운데 한 테이블의 기본 키(클러스터드 인덱스)가 87MB를 차지하고 있다. 이 테이블을 크게 훑는 쿼리가 돌았다는 뜻이다.
- `NULL` 행은 테이블 이름이 붙지 않은 페이지를 모은 것이다. 테이블 이름은 인덱스 페이지(`page_type = INDEX`)에만 붙고, 서버가 아직 그 테이블을 연 적이 없으면 인덱스 페이지도 NULL이다. 같은 서버에서 NULL 페이지의 종류를 세어 보니 UNKNOWN, 언두 로그(UNDO_LOG), 시스템 페이지(SYSTEM), INDEX 등이었다.

## 2. Change Buffer와 Adaptive Hash Index

이 절의 두 기능은 InnoDB가 알아서 성능을 높이려고 넣어 둔 장치다. 둘 다 MySQL 8.4에서 기본값이 꺼짐으로 바뀌었으므로, "무엇을 하는 장치이고 언제 켤 만한가"를 알아 둔다.

| 설정 | MySQL 8.0까지 기본값 | MySQL 8.4 기본값 (검증용 8.4.13에서 확인) |
|---|---|---|
| `innodb_change_buffering` | all | none |
| `innodb_adaptive_hash_index` | ON | OFF |

### Change Buffer

세컨더리 인덱스(보조 인덱스, 기본 키가 아닌 컬럼에 만든 인덱스)를 업데이트할 때, 해당 인덱스 페이지가 버퍼 풀에 없으면 디스크에서 읽어야 한다. 이 랜덤 I/O는 쓰기 성능의 병목이 된다.

왜 랜덤 I/O가 되는지 예를 들어 보자. `orders` 테이블에 행을 넣으면 기본 키(클러스터드 인덱스)는 보통 끝에 차례로 붙지만, `user_id` 세컨더리 인덱스는 값 순서로 정렬돼 있어 이번 행의 `user_id`가 들어갈 페이지가 매번 다른 곳이다. 버퍼 풀에 그 페이지가 없으면 INSERT 하나에 디스크 랜덤 읽기가 하나씩 붙는다.

Change Buffer는 Non-unique 세컨더리 인덱스 변경을 즉시 반영하지 않고 버퍼에 누적했다가, 나중에 해당 인덱스 페이지가 버퍼 풀에 로드될 때 일괄 적용하는 기법이다.

![Change Buffer: 세컨더리 인덱스 페이지가 버퍼 풀에 없으면 변경을 적어 두었다가 나중에 병합한다](/images/study-db-optimization/12-change-buffer-light.png)
![Change Buffer: 세컨더리 인덱스 페이지가 버퍼 풀에 없으면 변경을 적어 두었다가 나중에 병합한다](/images/study-db-optimization/12-change-buffer-dark.png)

- 대상은 INSERT, UPDATE, DELETE가 만드는 세컨더리 인덱스 변경이다.
- 병합(merge)은 그 페이지가 다른 쿼리 때문에 버퍼 풀에 올라올 때, 서버가 한가할 때 백그라운드에서, 느린 종료(slow shutdown) 때 일어난다.
- Change Buffer는 메모리에서는 버퍼 풀의 일부를 쓰고, 디스크에서는 시스템 테이블스페이스에 저장된다.

```ini
# my.cnf: Change Buffer 설정
innodb_change_buffer_max_size = 25   # 버퍼 풀 대비 최대 비율 (기본 25%)
innodb_change_buffering = all        # all / inserts / deletes / purges / none
```

- `innodb_change_buffer_max_size`: Change Buffer가 버퍼 풀의 몇 %까지 쓸 수 있는지다. 기본 25, 최대 50이다.
- `innodb_change_buffering`: 어떤 변경을 미룰지다. 주석의 값 외에 `changes`(INSERT와 삭제 표시를 함께)도 있다. 위 설정은 Change Buffer를 켜는 예이고, MySQL 8.4의 기본값은 `none`(끔)이다. 둘 다 재시작 없이 `SET GLOBAL`로 바꿀 수 있다.

Change Buffer가 비효율적인 워크로드:
- 읽기 위주 서비스: 쓰기가 적어 Change Buffer의 이점이 없다
- SSD 환경: 랜덤 I/O 비용이 HDD에 비해 크지 않아 효과가 제한적이다
- Unique 인덱스: Unique 검증이 필요해 Change Buffer를 사용할 수 없다

공식 문서는 여기에 몇 가지를 더한다.

- Change Buffer는 버퍼 풀 메모리를 나눠 쓰므로, 자주 쓰는 데이터가 버퍼 풀에 거의 다 들어가는 서버나 세컨더리 인덱스가 적은 테이블에서는 끄는 편이 낫다.
- 많이 쌓인 변경을 병합하는 데 몇 시간이 걸릴 수 있고, 그동안 디스크 I/O가 늘어 디스크를 많이 쓰는 쿼리가 느려진다.
- 고유 인덱스의 예외: 대량 적재 때 `SET unique_checks=0;`으로 중복 검사를 끄면, 큰 테이블에서 고유 세컨더리 인덱스도 Change Buffer로 모아 쓸 수 있다. 데이터에 중복이 없다고 확신할 때만 쓴다.

### Adaptive Hash Index (AHI)

InnoDB는 B+Tree 인덱스를 기본으로 사용한다. 자주 조회되는 B+Tree 경로를 내부적으로 해시 구조로 캐싱하여 탐색 단계를 단축하는 것이 Adaptive Hash Index다.

B+Tree에서 행 하나를 찾으려면 루트 페이지에서 시작해 리프 페이지까지 여러 단계를 내려간다(B+Tree의 구조는 [데이터베이스 13장](/study/database/13-index-structure)). InnoDB는 검색 패턴을 지켜보다가 같은 페이지를 같은 방식으로 자주 찾으면, 검색 키의 앞부분으로 해시 인덱스를 만들어 리프의 행 위치로 바로 간다.

![B+Tree는 루트에서 리프까지 내려가고, Adaptive Hash Index는 해시로 리프 위치를 바로 찾는다](/images/study-db-optimization/12-adaptive-hash-light.png)
![B+Tree는 루트에서 리프까지 내려가고, Adaptive Hash Index는 해시로 리프 위치를 바로 찾는다](/images/study-db-optimization/12-adaptive-hash-dark.png)

누가 무엇을 정하는지 구분해 둔다. 어느 페이지에 해시를 만들고 지울지는 InnoDB가 자동으로 정한다. DBA가 정하는 것은 기능 전체를 켜고 끄는 `innodb_adaptive_hash_index`와, 해시를 몇 조각으로 나눠 따로 잠글지 정하는 `innodb_adaptive_hash_index_parts`(기본 8, 최대 512)다.

```sql
-- AHI 사용 현황 확인
SHOW ENGINE INNODB STATUS\G
-- INSERT BUFFER AND ADAPTIVE HASH INDEX 섹션에서 확인

-- AHI 통계 (MySQL 8.4에는 Innodb_adaptive_hash% 상태 변수가 없어 INNODB_METRICS를 본다)
SELECT NAME, COUNT, STATUS
FROM information_schema.INNODB_METRICS
WHERE NAME IN ('adaptive_hash_searches', 'adaptive_hash_searches_btree');
```

- `SHOW ENGINE INNODB STATUS\G`는 InnoDB 내부 상태를 긴 글로 보여 준다. `\G`는 mysql 클라이언트에서 결과를 세로로 펼쳐 보이게 하는 표시다.
- 검증용 MySQL 8.4.13에서 `performance_schema.global_status`의 `Innodb_adaptive_hash%` 상태 변수를 찾으면 0행이 나온다. 그런 이름의 상태 변수가 없기 때문이다. AHI 수치는 `INNODB_METRICS`에 있다.

AHI가 꺼진(기본값) 검증용 MySQL 8.4.13에서 실행한 결과다.

```
INSERT BUFFER AND ADAPTIVE HASH INDEX
-------------------------------------
Ibuf: size 1, free list len 0, seg size 2, 0 merges
...
Hash table size 34679, node heap has 0 buffer(s)
0.00 hash searches/s, 35719.98 non-hash searches/s
```

| NAME | COUNT | STATUS |
|---|---|---|
| adaptive_hash_searches | 0 | enabled |
| adaptive_hash_searches_btree | 34275438 | enabled |

- `hash searches/s`는 AHI로 끝낸 검색, `non-hash searches/s`는 B+Tree를 내려간 검색의 초당 횟수다. AHI가 꺼져 있어 모두 B+Tree로 찾았다.
- `INNODB_METRICS`의 두 카운터도 같은 뜻의 누적값이다. AHI를 켠 서버라면 `adaptive_hash_searches / (adaptive_hash_searches + adaptive_hash_searches_btree)`가 AHI가 맞힌 비율이다.
- `Ibuf`는 Change Buffer(예전 이름 Insert Buffer)의 상태다. Change Buffer가 꺼져 있어 병합이 0번이다.

AHI를 OFF로 전환하는 것이 나은 워크로드:
- 다양한 쿼리 패턴이 섞여 캐시 히트율이 낮은 OLAP 워크로드
- AHI 락 경합이 심한 고동시성 쓰기 환경 (SHOW ENGINE INNODB STATUS에서 RW-latch contention이 보일 때)

공식 문서도 같은 쪽을 가리킨다. 동시 조인이 많은 무거운 워크로드에서는 AHI 접근이 경합 지점이 될 수 있고, `LIKE`와 `%`를 쓰는 조회는 이득이 없다. 경합은 `SHOW ENGINE INNODB STATUS`의 `SEMAPHORES` 절에서 `btr0sea.c`에서 만든 래치(rw-latch)를 기다리는 스레드가 많은지로 본다. 그럴 때는 파티션 수를 늘리거나 AHI를 끈다. 어느 쪽이 나을지 미리 알기 어려우므로, 실제 워크로드로 켠 경우와 끈 경우를 벤치마크해 고른다.

```ini
# AHI 비활성화 (재시작 없이 동적 변경 가능)
[mysqld]
innodb_adaptive_hash_index = OFF
```

```sql
-- 런타임 변경
SET GLOBAL innodb_adaptive_hash_index = OFF;
```

MySQL 8.4에서는 이미 기본값이 OFF이므로, 위 설정은 8.0 이하에서 끌 때 쓰는 예가 된다. 8.4에서는 반대로 `SET GLOBAL innodb_adaptive_hash_index = ON;`으로 켜 보고 이득이 있는지 확인하는 쪽이다. 끄면 해시 테이블이 바로 비워지고, 그 해시를 쓰던 쿼리는 B+Tree로 찾는다.

## 3. innodb_flush_log_at_trx_commit

이 절에서는 "커밋했다"는 말이 디스크 기준으로 정확히 무엇을 뜻하는지 본다. 커밋 응답을 받은 데이터가 정전 뒤에도 남아 있는지는 이 설정과 `sync_binlog`가 정한다.

### fsync 동작 원리

InnoDB의 Redo Log(WAL)는 트랜잭션 커밋 시 디스크에 기록된다. OS는 쓰기 요청을 즉시 디스크에 쓰지 않고 버퍼에 모았다가 처리한다(Page Cache). `fsync()`는 OS 버퍼를 디스크로 강제 플러시하는 시스템 콜이다.

용어를 하나씩 풀어 보자.

- WAL(Write-Ahead Logging): 데이터 페이지를 고치기 전에 "무엇을 고쳤는지"를 로그에 먼저 남기는 원칙이다. 장애가 나도 로그를 다시 적용하면 커밋된 변경을 되살릴 수 있다. 바탕 개념은 [데이터베이스 18장](/study/database/18-transaction-acid)에서 다룬다.
- 리두 로그(redo log): InnoDB가 WAL로 쓰는 로그다. 커밋한 변경을 장애 뒤 다시 적용(redo)하는 데 쓴다.
- 로그 버퍼: 리두 로그를 디스크에 쓰기 전에 mysqld 메모리에 모아 두는 곳이다(`innodb_log_buffer_size`, 8.4 기본 64MB).
- OS 페이지 캐시: 프로그램이 파일에 `write()`해도 OS는 일단 커널 메모리에 받아 두고 나중에 디스크에 쓴다. mysqld가 죽어도 이 내용은 OS가 살아 있으면 디스크에 쓰인다. 하지만 OS가 죽거나 전원이 나가면 사라진다.
- `fsync()`: "이 파일에 쓴 것을 지금 디스크에 확실히 내려라"라는 시스템 호출이다. 디스크까지 다녀와야 하므로 느리다.

서버가 갑자기 꺼질 때 fsync를 하지 않으면 OS 버퍼의 데이터가 유실된다. `innodb_flush_log_at_trx_commit` 설정은 이 fsync 타이밍을 제어한다.

### 값 비교

| 값 | 동작 | 성능 | 내구성 | 권장 환경 |
|----|------|------|--------|-----------|
| 1 | 커밋마다 로그 파일에 쓰고 fsync | 느림 | 완전 보장 (ACID) | 금융, 결제, 주문 시스템 |
| 2 | 커밋마다 OS 버퍼에 쓰고, 1초마다 fsync | 중간 | OS 크래시에는 최대 1초 유실 | 일반 서비스, 레플리카 |
| 0 | 1초마다 OS 버퍼에 쓰고 fsync | 빠름 | MySQL 크래시에도 최대 1초 유실 | 로그성 대량 적재, 비중요 데이터 |

![innodb_flush_log_at_trx_commit 값별로 리두 로그가 디스크까지 내려가는 시점과 장애 때 잃는 범위](/images/study-db-optimization/12-flush-log-light.png)
![innodb_flush_log_at_trx_commit 값별로 리두 로그가 디스크까지 내려가는 시점과 장애 때 잃는 범위](/images/study-db-optimization/12-flush-log-dark.png)

그림을 장애 종류별로 읽으면 다음과 같다.

| 장애 | 값 1 | 값 2 | 값 0 |
|---|---|---|---|
| mysqld 프로세스만 죽음 (OS는 살아 있음) | 잃지 않는다 | 잃지 않는다 (이미 OS에 넘겼다) | 최대 약 1초 (로그 버퍼에만 있던 것) |
| OS 장애, 커널 패닉, 정전 | 잃지 않는다 | 최대 약 1초 (OS 캐시에만 있던 것) | 최대 약 1초 |

공식 문서가 덧붙이는 사실도 알아 둔다.

- 기본값 1만 완전한 ACID(원자성, 일관성, 격리성, 지속성)를 지킨다.
- 0과 2의 "1초마다"는 100% 보장되지 않는다. DDL 같은 내부 작업 때문에 더 자주 쓰기도 하고, 스케줄링 때문에 늦기도 한다. 간격은 `innodb_flush_log_at_timeout`(기본 1초, 1~2700)으로 바꿀 수 있고, 늘리면 잃을 수 있는 양도 그만큼 는다.
- 어느 값이든 InnoDB의 장애 복구는 동작한다. 트랜잭션은 통째로 반영되거나 통째로 사라지고, 반쯤 반영되지는 않는다. 값이 정하는 것은 "커밋 응답을 받은 트랜잭션이 사라질 수 있는가"다.

```ini
# my.cnf
# 금융/결제: 완전 내구성
innodb_flush_log_at_trx_commit = 1

# 일반 서비스: 성능/내구성 균형
innodb_flush_log_at_trx_commit = 2

# 로그성 대량 적재, 초기 데이터 이관
innodb_flush_log_at_trx_commit = 0
```

값 2를 사용하면 OS 크래시(서버 전원 차단, 커널 패닉)에만 데이터 유실이 발생한다. MySQL 프로세스 크래시에는 안전하므로, 성능이 중요한 일반 서비스는 값 2로 운영하는 경우가 많다. 다만 기본값은 1이고, 공식 문서는 복제 환경의 내구성과 일관성을 위해 1(과 아래의 `sync_binlog=1`)을 권한다. 결제·주문처럼 커밋 응답을 받은 거래를 하나도 잃으면 안 되는 데이터는 1을 유지한다. 값 0은 대량 적재처럼 실패하면 처음부터 다시 넣으면 되는 작업에 잠깐 쓰고, 끝나면 1로 돌린다.

### sync_binlog와 함께: 1/1의 의미

`sync_binlog = 1`과 함께 사용하면 binlog도 커밋마다 fsync를 수행하므로 완전한 내구성을 보장한다.

binlog(바이너리 로그)는 InnoDB가 아니라 MySQL 서버가 쓰는 또 하나의 로그다. 리두 로그가 "InnoDB가 장애 뒤 자기 데이터를 되살리는 용도"라면, binlog는 "변경을 다른 서버(레플리카)에 보내고, 백업 이후의 변경을 다시 적용하는(시점 복구) 용도"다. MySQL 8.4는 binlog가 기본으로 켜져 있다(`log_bin = ON`).

커밋 때 두 로그를 모두 써야 하므로, MySQL은 내부에서 2단계 커밋으로 둘을 맞춘다.

1. InnoDB에 "준비(prepare)됐다"를 리두 로그로 남긴다.
2. binlog에 트랜잭션을 쓴다.
3. InnoDB에 "커밋"을 남긴다.

| sync_binlog | 동작 | 정전·OS 장애 때 |
|---|---|---|
| 0 | MySQL은 fsync하지 않고 OS에 맡긴다 | 커밋됐지만 binlog에는 없는 트랜잭션이 생길 수 있다 |
| 1 (8.4 기본값) | 커밋 전에 binlog를 fsync한다 | binlog에 없는 트랜잭션은 준비 상태로만 남고, 복구 때 롤백된다. binlog에서 사라지는 트랜잭션이 없다 |
| N (2 이상) | 커밋 묶음 N개마다 fsync한다 | 커밋됐지만 binlog에는 없는 트랜잭션이 생길 수 있다 |

`innodb_flush_log_at_trx_commit = 1`과 `sync_binlog = 1`을 함께 두는 것을 흔히 "1/1"이라고 부른다. 공식 문서가 "InnoDB 트랜잭션을 쓰는 복제 환경에서 가능한 최고의 내구성과 일관성"을 위해 권하는 조합이고, MySQL 8.4의 기본값이 바로 이 조합이다(검증용 8.4.13에서 확인). 둘 가운데 하나라도 1이 아니면, 정전 뒤에 프라이머리의 데이터에는 있는 트랜잭션이 binlog(따라서 레플리카)에는 없거나 그 반대가 될 수 있다.

비용은 커밋마다 fsync가 두 번 드는 것이다. MySQL은 동시에 커밋하는 여러 트랜잭션을 한 번의 fsync로 묶는 그룹 커밋으로 이 비용을 줄인다. 그래서 동시 커밋이 많을수록 1/1의 상대적인 손해는 작아진다.

::: warning 1/1로도 보장되지 않는 경우
공식 문서는 많은 OS와 일부 디스크 하드웨어가 fsync를 "속인다"고 경고한다. 실제로 디스크에 쓰지 않았는데 다 썼다고 알려 주는 경우다. 그러면 위 설정으로도 지속성이 보장되지 않고, 최악에는 정전 때 InnoDB 데이터가 깨질 수 있다. 배터리로 보호되는 디스크 컨트롤러 캐시를 쓰거나, 하드웨어의 쓰기 캐시를 끄는 것이 대책으로 제시된다.
:::

## 4. Online DDL

이 절에서는 서비스 중에 테이블 구조를 바꾸는 법을 본다. DDL(Data Definition Language, 테이블 구조를 만들고 바꾸는 SQL)은 테이블 전체에 영향을 주므로, 잘못 고르면 몇십 분 동안 서비스가 멈춘다.

### 왜 DDL이 위험한가

`ALTER TABLE`이 테이블을 통째로 새로 만들어야 한다면, 수억 행 테이블에서는 몇 시간이 걸린다. 그동안 쓰기를 막으면 그 시간만큼 서비스가 멈춘다. 또 DDL은 시작과 끝에 메타데이터 락(MDL, 테이블 정의를 보호하는 락)을 잠깐 잡는데, 그 테이블에 오래 도는 트랜잭션이 있으면 DDL이 그 락을 기다리고, 그 뒤에 온 일반 쿼리까지 줄줄이 기다리는 일이 생긴다. 무중단 마이그레이션의 전체 흐름은 [9장 DB 마이그레이션](/study/db-optimization/09-migration)에서 다룬다.

Online DDL은 이 문제를 줄이려고, 바꾸는 내용에 따라 가장 가벼운 방법을 고른다. 방법(ALGORITHM)은 세 가지다.

![Online DDL 알고리즘 세 가지가 하는 일과 그동안의 서비스 쿼리](/images/study-db-optimization/12-online-ddl-light.png)
![Online DDL 알고리즘 세 가지가 하는 일과 그동안의 서비스 쿼리](/images/study-db-optimization/12-online-ddl-dark.png)

- INSTANT: 데이터 사전(테이블 정의를 담은 메타데이터)만 고친다. 행 데이터를 건드리지 않으므로 테이블 크기와 상관없이 바로 끝난다.
- INPLACE: 새 테이블을 따로 만들지 않고 InnoDB 안에서 고친다. 작업에 따라 테이블을 다시 만들기도 하지만, 그동안 들어온 DML을 임시 로그에 따로 기록해 두었다가 마지막에 반영하므로 DML을 계속 받는다. 이 로그의 상한이 `innodb_online_alter_log_max_size`(기본 128MB)이고, 넘으면 DDL이 실패하고 그동안의 커밋 안 된 DML은 롤백된다. 쓰기가 많은 테이블은 이 값을 넉넉히 둔다.
- COPY: 새 테이블을 만들어 행을 전부 복사한 뒤 바꿔치기한다. 복사하는 동안 쓰기를 막는 가장 오래된 방식이다.

### MySQL 8.0 Online DDL

MySQL 8.0은 DDL 작업 대부분을 Online으로 수행할 수 있다. `ALGORITHM`과 `LOCK` 절로 동작 방식을 명시할 수 있다.

```sql
-- INPLACE: 테이블 복사 없이 제자리 변경 (지원 범위 제한)
ALTER TABLE orders
  ADD COLUMN memo TEXT,
  ALGORITHM=INPLACE, LOCK=NONE;

-- COPY: 전통적 방식 (테이블 복사, 서비스 중단 위험)
ALTER TABLE orders
  CHANGE COLUMN old_name new_name VARCHAR(255),
  ALGORITHM=COPY, LOCK=SHARED;

-- INSTANT: MySQL 8.0.12+, 메타데이터만 변경 (가장 빠름)
ALTER TABLE orders
  ADD COLUMN memo TEXT,
  ALGORITHM=INSTANT;
```

- 첫 예와 셋째 예는 같은 일(컬럼 `memo` 추가)을 다른 알고리즘으로 하는 것이다. 둘 중 하나만 실행한다.
- `LOCK`은 DDL 도중 허용할 동시 접근이다. `NONE`은 읽기·쓰기 모두 허용, `SHARED`는 읽기만 허용, `EXCLUSIVE`는 모두 막는다.
- 이렇게 명시하면, 그 조합이 안 되는 작업일 때 MySQL이 조용히 무거운 방식으로 바꾸지 않고 오류를 낸다. 운영에서는 명시하는 습관이 안전하다.

검증용 MySQL 8.4.13에서 세 예를 차례로 실행하자(셋째 예는 이름을 `memo2`로 바꿔) 모두 성공했다. 반대로 안 되는 조합을 시켜 본 결과는 다음과 같다.

| 시도한 문장 | 결과 |
|---|---|
| `ADD COLUMN c6 INT, ALGORITHM=INSTANT, LOCK=NONE` | ERROR 1221: Incorrect usage of ALGORITHM=INSTANT and LOCK=NONE/SHARED/EXCLUSIVE |
| `MODIFY COLUMN amount BIGINT, ALGORITHM=INPLACE, LOCK=NONE` | ERROR 1846: ALGORITHM=INPLACE is not supported. Reason: Cannot change column type INPLACE. Try ALGORITHM=COPY. |
| `MODIFY COLUMN amount BIGINT, ALGORITHM=COPY, LOCK=NONE` | ERROR 1846: LOCK=NONE is not supported. Reason: COPY algorithm requires a lock. Try LOCK=SHARED. |
| `ADD CONSTRAINT fk_user FOREIGN KEY (user_id) REFERENCES users(id), ALGORITHM=INPLACE, LOCK=NONE` | ERROR 1846: ALGORITHM=INPLACE is not supported. Reason: Adding foreign keys needs foreign_key_checks=OFF. Try ALGORITHM=COPY. |
| 같은 외래 키 추가, `SET foreign_key_checks = 0` 뒤 | 성공 |
| `ADD COLUMN note VARCHAR(20) AFTER user_id, ALGORITHM=INSTANT` | 성공 (중간 위치에도 INSTANT) |

- INSTANT에는 `LOCK=NONE`, `SHARED`, `EXCLUSIVE`를 붙일 수 없다. 메타데이터만 바꾸므로 고를 락이 없다.
- COPY는 `LOCK=NONE`이 안 된다. 복사하는 동안 쓰기를 받을 방법이 없기 때문이다.

Online DDL 지원 여부 (MySQL 8.0 기준):

| DDL 작업 | ALGORITHM | LOCK |
|---------|-----------|------|
| 컬럼 추가 (nullable) | INSTANT | NONE |
| 컬럼 추가 (not null, 기본값 있음) | INSTANT | NONE |
| 인덱스 추가 | INPLACE | NONE |
| 인덱스 삭제 | INPLACE | NONE |
| 컬럼 타입 변경 | COPY | SHARED |
| Primary Key 추가 | INPLACE | NONE |
| Foreign Key 추가 | INPLACE (foreign_key_checks=0일 때만, 아니면 COPY) | NONE (COPY면 SHARED) |

- INSTANT 행의 LOCK 칸 `NONE`은 "DML을 막지 않는다"는 뜻이다. 위에서 봤듯 문법으로는 INSTANT에 `LOCK` 절을 쓰지 않는다.
- 인덱스 추가는 세컨더리 인덱스 기준이다. 기본 키(Primary Key) 추가는 INPLACE지만 테이블을 다시 만드는 무거운 작업이다.
- 외래 키 추가는 공식 문서와 검증 결과 모두 `foreign_key_checks`가 켜져 있으면 COPY만 된다. 끄고 INPLACE로 추가하면 기존 행의 참조 무결성은 검사하지 않으므로, 데이터가 맞는지 따로 확인한다.

INSTANT는 가장 빠르지만 제약이 있다. 일부 타입 변경은 INSTANT를 지원하지 않는다. 컬럼 위치는 버전에 따라 다르다. MySQL 8.0.12~8.0.28의 INSTANT는 맨 끝에만 컬럼을 추가할 수 있었고, 8.0.29부터는 중간 위치(`AFTER`, `FIRST`)에도 추가할 수 있다. 그 밖의 제약은 다음과 같다.

- 행 버전 한도: INSTANT로 컬럼을 추가하거나 지울 때마다 행 버전이 하나 늘고, 테이블마다 64개까지다(MySQL 9.1.0부터 255개). 넘으면 INSTANT가 거부되고 COPY나 INPLACE로 테이블을 다시 만들어야 하며, 다시 만들면 0으로 돌아간다. 지금 값은 `information_schema.INNODB_TABLES.TOTAL_ROW_VERSIONS`에서 본다. 위 검증에서 INSTANT로 컬럼을 세 번 추가한 `orders` 테이블은 3이었다.
- `ROW_FORMAT=COMPRESSED` 테이블, `FULLTEXT` 인덱스가 있는 테이블, 임시 테이블에는 INSTANT로 컬럼을 추가할 수 없다.
- INSTANT를 지원하지 않는 다른 변경과 한 문장에 섞으면 안 된다.

## 5. binlog 포맷

이 절에서는 binlog에 변경을 "어떤 모양으로" 적는지 정하는 포맷 세 가지를 비교한다. 포맷에 따라 복제가 정확한지, binlog가 얼마나 커지는지가 달라진다.

### 세 가지 포맷

MySQL binlog는 레플리케이션과 데이터 복구에 사용된다. 포맷은 세 가지다.

레플리케이션(복제)은 프라이머리의 변경을 레플리카가 binlog로 받아 그대로 다시 적용하는 구조다. 그래서 binlog에 "무엇을" 적느냐가 복제의 정확성을 정한다.

| 포맷 | 기록 방식 | 크기 | 안전성 | 사용 권장 |
|------|----------|------|--------|-----------|
| STATEMENT | 실행된 SQL 문장 | 작음 | Non-deterministic 함수(UUID(), RAND(), SYSDATE()) 결과 불일치 가능 | 레거시 |
| ROW | 변경된 행의 실제 값 | 큼 | 완전히 결정론적 | 권장 |
| MIXED | 기본 STATEMENT, 필요 시 ROW | 중간 | 조건부 안전 | 특수 케이스 |

- Non-deterministic(비결정적) 함수: 같은 입력으로 불러도 부를 때마다 결과가 다를 수 있는 함수다. 프라이머리와 레플리카에서 따로 실행하면 값이 달라진다.
- `NOW()`, `CURRENT_TIMESTAMP`도 부를 때마다 값이 다르지만, MySQL이 binlog에 프라이머리의 실행 시각을 함께 기록하므로 STATEMENT에서도 안전하다. 반면 `SYSDATE()`는 "실제로 함수를 부른 순간"의 시각이라 안전하지 않다.
- MIXED는 MySQL이 "안전하지 않다"고 판단한 문장만 ROW로 쓴다.
- MySQL 8.4의 기본값은 ROW다(검증용 8.4.13에서 확인). 공식 문서는 `binlog_format` 변수 자체를 앞으로 없앨 예정(deprecated)이라고 밝히고, 새 복제 구성에는 ROW만 쓰라고 한다. 검증용 서버에서 `SET SESSION binlog_format = 'STATEMENT'`를 실행하자 `'@@binlog_format' is deprecated and will be removed in a future release.` 경고가 났다.

두 포맷이 binlog에 어떻게 남는지 직접 보자. 검증용 MySQL 8.4.13에서 실습 테이블 `sbr_demo`에 같은 UPDATE를 STATEMENT와 ROW로 한 번씩 실행하고 `SHOW BINLOG EVENTS`로 binlog를 읽었다. 결과에서 BEGIN, COMMIT, GTID 줄과 서버를 함께 쓰는 다른 데이터베이스의 이벤트는 뺐다.

```sql
CREATE TABLE sbr_demo (id INT PRIMARY KEY, v VARCHAR(64), t DATETIME(6));
-- (아래 STATEMENT 실험으로 행 5개를 넣은 뒤 실행했다)
SET SESSION binlog_format = 'STATEMENT';
UPDATE sbr_demo SET v = 'stmt' WHERE id IN (1, 2);
SET SESSION binlog_format = 'ROW';
UPDATE sbr_demo SET v = 'row' WHERE id IN (1, 2);
SHOW BINLOG EVENTS IN 'binlog.000004';
```

| Pos | Event_type | End_log_pos | Info |
|---|---|---|---|
| 326 | Query | 459 | use \`o06\`; UPDATE sbr_demo SET v = 'stmt' WHERE id IN (1, 2) |
| 652 | Table_map | 715 | table_id: 498 (o06.sbr_demo) |
| 715 | Update_rows | 809 | table_id: 498 flags: STMT_END_F |

- STATEMENT: `Query` 이벤트 하나에 SQL 문장이 그대로 들어 있다. 레플리카는 이 문장을 다시 실행한다.
- ROW: 어느 테이블인지 알리는 `Table_map`과, 바뀐 행의 이전 값·이후 값을 담은 `Update_rows` 이벤트가 남는다. 레플리카는 SQL을 다시 실행하지 않고 그 값을 그대로 적용한다.

### STATEMENT가 위험한 이유

STATEMENT로 바꾼 세션에서 `sbr_demo`에 문장을 하나씩 실행하고, 실행 직후의 경고 수(`@@warning_count`)를 셌다.

| 문장 (binlog_format = STATEMENT) | 경고 수 |
|---|---|
| `INSERT INTO sbr_demo VALUES (1, 'a', NOW(6))` | 0 |
| `INSERT INTO sbr_demo VALUES (2, UUID(), NULL)` | 1 |
| `INSERT INTO sbr_demo VALUES (3, RAND(), NULL)` | 1 |
| `INSERT INTO sbr_demo VALUES (4, 'b', SYSDATE())` | 1 |
| `INSERT INTO sbr_demo VALUES (5, CURRENT_TIMESTAMP(6), NULL)` | 0 |
| `UPDATE sbr_demo SET v = 'x' ORDER BY id LIMIT 1` | 1 |
| `UPDATE sbr_demo SET v = 'y' LIMIT 1` | 1 |

경고 내용은 `Note 1592: Unsafe statement written to the binary log using statement format since BINLOG_FORMAT = STATEMENT.`이고, 함수 때문이면 `Statement is unsafe because it uses a system function that may return a different value on the replica.`, LIMIT 때문이면 `The statement is unsafe because it uses a LIMIT clause.`가 이어진다. 경고만 남기고 문장은 그대로 binlog에 기록된다. 즉 STATEMENT 포맷에서는 프라이머리와 레플리카가 다른 UUID, 다른 난수, 다른 행을 갖게 될 수 있다. `LIMIT`은 "어느 행 1개"를 고를지가 서버마다 다를 수 있어 위험하다고 본다. `ORDER BY id`를 붙여도 MySQL 8.4.13은 위험으로 표시했다.

### ROW 포맷의 크기와 binlog_row_image

```ini
# my.cnf
binlog_format = ROW                  # 권장
binlog_row_image = MINIMAL           # 변경된 컬럼만 기록 (크기 절감)
```

ROW 포맷은 `DELETE FROM large_table WHERE condition`처럼 다수의 행이 변경될 때 binlog 크기가 매우 커진다. `binlog_row_image = MINIMAL`을 설정하면 변경된 컬럼 값만 기록하여 크기를 줄일 수 있다.

`binlog_row_image`의 값은 셋이다(MySQL 8.4 기본값은 FULL).

| 값 | 이전 값(before image) | 이후 값(after image) |
|---|---|---|
| FULL | 모든 컬럼 | 모든 컬럼 |
| MINIMAL | 행을 찾는 데 필요한 컬럼(보통 기본 키)만 | SQL이 실제로 값을 준 컬럼만 |
| NOBLOB | FULL과 같되, 필요 없거나 바뀌지 않은 BLOB·TEXT 컬럼은 뺀다 | 같음 |

검증용 MySQL 8.4.13에서 1,000행 테이블(`id INT PRIMARY KEY, a INT, b VARCHAR(100)`, `b`에는 100글자씩)의 모든 행을 `UPDATE bulk_demo SET a = a + 1;` 한 문장으로 고치고, binlog에 남은 크기를 포맷별로 쟀다.

| 설정 | binlog에 남은 크기 | 이벤트 |
|---|---|---|
| STATEMENT | 114바이트 | Query 1개 (SQL 문장) |
| ROW, binlog_row_image = FULL | 223,071바이트 | Table_map 1개 + Update_rows 28개 |
| ROW, binlog_row_image = MINIMAL | 10,135바이트 | Table_map 1개 + Update_rows 2개 |

ROW(FULL)는 행마다 바뀌지 않은 `b`(100글자)까지 이전·이후 두 번 적어 STATEMENT의 약 2,000배가 됐다. MINIMAL은 기본 키와 바뀐 컬럼 `a`만 적어 FULL의 약 1/22로 줄었다.

MINIMAL에도 대가가 있다. binlog에 바뀐 컬럼만 남으므로, binlog를 읽어 다른 시스템으로 변경을 흘려보내는 CDC(Change Data Capture, 변경 데이터 수집) 도구가 행 전체를 알 수 없다. 대표적인 CDC 도구인 Debezium의 MySQL 커넥터는 `binlog_row_image = FULL`을 요구한다. CDC를 쓰거나 binlog로 행 단위 감사·복구를 하려면 FULL을 유지한다.

## 6. binlog와 레플리카 지연

이 절에서는 binlog가 레플리카로 흘러가는 길을 따라가며, 레플리카가 뒤처지는(지연되는) 이유와 줄이는 법을 본다. 특히 4절의 DDL이 지연을 크게 만드는 과정을 그림으로 확인한다.

### 복제가 흐르는 순서

MySQL 복제는 다음 순서로 흐른다. 이 장에서는 쓰기를 받는 서버를 프라이머리라고 부른다(MySQL 문서는 소스(source)라고 하고, 예전 이름은 마스터다).

1. 프라이머리가 트랜잭션을 커밋하면서 binlog에 쓴다.
2. 레플리카의 수신 스레드가 binlog를 받아 자기 디스크의 릴레이 로그(relay log)에 적는다.
3. 레플리카의 적용 스레드(워커)가 릴레이 로그를 읽어 같은 변경을 적용한다.

레플리카 지연(Replication Lag)은 3단계가 1단계를 못 따라갈 때 생긴다. 복제의 바탕 개념은 [데이터베이스 22장](/study/database/22-connection-partition-replication)에서 다룬다.

### binlog와 레플리카 지연의 관계

DDL은 지연을 특히 크게 만든다.

![큰 테이블의 DDL이 프라이머리에서 끝난 뒤 레플리카에서 다시 실행되며 지연을 만드는 과정](/images/study-db-optimization/12-replica-lag-ddl-light.png)
![큰 테이블의 DDL이 프라이머리에서 끝난 뒤 레플리카에서 다시 실행되며 지연을 만드는 과정](/images/study-db-optimization/12-replica-lag-ddl-dark.png)

- 프라이머리에서 `ALTER TABLE`이 10분 걸린다고 하자. DDL은 끝난 뒤에야 binlog에 기록되므로, 레플리카는 10분 뒤에야 DDL을 받는다.
- 레플리카도 같은 DDL을 다시 실행하는 데 약 10분이 걸린다. 그동안 프라이머리에서 커밋된 뒤의 트랜잭션들은 레플리카에서 DDL이 끝나기를 기다린다.
- 그래서 지연이 최대 약 10분까지 커졌다가, DDL이 끝나면 밀린 트랜잭션을 따라잡으며 줄어든다.

Online DDL(`ALGORITHM=INPLACE, LOCK=NONE`)은 프라이머리에서는 DML을 차단하지 않지만, 레플리카에서는 여전히 단일 스레드로 직렬 적용된다. 대형 테이블 DDL은 레플리카 지연을 유발하므로 [모니터링 지표](/study/db-optimization/10-monitoring)에서 배운 Replication Lag 알림과 함께 운영해야 한다.

레플리카가 병렬로 적용하더라도 DDL은 혼자 적용된다. DDL 앞의 트랜잭션이 모두 끝나야 시작하고, DDL이 끝나야 뒤의 트랜잭션이 시작한다. 반면 `ALGORITHM=INSTANT` DDL은 메타데이터만 바꾸므로 프라이머리와 레플리카 모두에서 금방 끝나 지연을 거의 만들지 않는다.

지연은 레플리카에서 `SHOW REPLICA STATUS\G`의 `Seconds_Behind_Source`로 본다. 레플리카가 적용 중인 이벤트가 프라이머리에서 언제 기록됐는지를 기준으로 계산한 초 단위 값이다.

### 레플리카 지연 줄이기

레플리카 지연 최소화 방법:
- DDL을 트래픽이 적은 시간대에 수행한다
- MySQL 8.0의 Multithreaded Replication으로 DDL 이외의 작업 병렬화
- gh-ost 사용 시 레플리카 측 binlog를 읽어 처리하므로 지연이 더 적다

각 방법을 조금 더 풀어 둔다.

- 멀티스레드 복제: MySQL 8.4는 기본으로 레플리카 워커 4개가 트랜잭션을 병렬로 적용한다(`replica_parallel_workers = 4`, `replica_parallel_type = LOGICAL_CLOCK`, 검증용 8.4.13에서 확인). 프라이머리가 binlog에 남긴 정보로 동시에 실행해도 되는 트랜잭션을 고른다. `replica_preserve_commit_order = ON`(기본값)이라 커밋 순서는 프라이머리와 같게 유지된다. 쓰기가 많으면 워커 수를 늘려 본다.
- gh-ost: [9장](/study/db-optimization/09-migration)에서 다룬 무중단 스키마 변경 도구다. 원본 테이블에 트리거를 달지 않고, 레플리카에서 binlog를 읽어 변경을 따라간다. 지연이 적은 핵심 이유는 거대한 DDL 한 방 대신 행을 작은 묶음으로 나눠 복사한다는 데 있다. 각 묶음은 작은 트랜잭션이라 레플리카에서 다른 트랜잭션과 섞여 병렬로 적용된다. 또 레플리카 지연이 `--max-lag-millis`로 정한 값을 넘으면 행 복사와 binlog 적용을 멈추고(throttle) 기다린다.
- 큰 DML도 나눈다: 수백만 행을 한 트랜잭션으로 지우면 레플리카도 그 트랜잭션 하나를 오래 적용한다. 몇천 행씩 나눠 커밋한다.

::: tip 핵심 정리
- 버퍼 풀은 전용 서버 기준 총 메모리의 70~80%로 설정하고(innodb_dedicated_server는 4GB 초과 서버에 75%), 히트율 99% 미만이면 확장을 검토한다. MySQL 8.4 기본값 128MB는 운영에 너무 작다.
- Change Buffer는 Non-unique 세컨더리 인덱스의 랜덤 I/O를 줄이며, SSD 환경이나 읽기 위주 서비스에서는 효과가 제한적이다. MySQL 8.4부터 Change Buffer와 AHI는 기본으로 꺼져 있다.
- innodb_flush_log_at_trx_commit은 금융=1, 일반 서비스=2, 대량 적재=0으로 설정한다. 1과 sync_binlog=1을 함께 써야(8.4 기본값) 정전에도 커밋을 잃지 않고 복제도 어긋나지 않는다.
- MySQL 8.0 ALGORITHM=INSTANT는 메타데이터만 변경하여 대부분의 컬럼 추가를 즉시 처리한다. 8.0.29부터 중간 위치에도 되고, 테이블마다 64번까지다.
- binlog는 ROW 포맷과 binlog_row_image=MINIMAL을 조합하면 안전성과 크기를 모두 확보할 수 있다. 다만 CDC 도구를 쓰면 FULL을 유지한다.
- Online DDL은 프라이머리에서 DML을 차단하지 않지만 레플리카에서는 지연을 유발한다.
:::

## 다음 챕터

- 함께 보기: [데이터베이스 스터디](/study/database/)
