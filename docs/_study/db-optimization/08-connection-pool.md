---
title: "커넥션 관리: HikariCP와 커넥션 풀러"
description: "DB 커넥션이 왜 비싼지부터 커넥션 풀의 원리, HikariCP 풀 크기 공식과 설정값, 커넥션 누수 탐지, 마이크로서비스의 커넥션 계산, PgBouncer와 ProxySQL 같은 커넥션 풀러까지 익힌다."
date: 2026-04-14
tags: [DB최적화, HikariCP, 커넥션풀, PgBouncer]
prev: /study/db-optimization/07-cache-redis
next: /study/db-optimization/09-migration
---

# 커넥션 관리: HikariCP와 커넥션 풀러

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 커넥션 풀은 왜 필요한가?
DB 커넥션을 만드는 비용이 쿼리 하나를 실행하는 비용보다 훨씬 크기 때문에, 미리 만들어 둔 커넥션을 빌려 쓰고 돌려받아 재사용하려고 쓴다.

커넥션 하나를 만들려면 TCP 연결, (암호화를 쓰면) TLS 핸드셰이크, 사용자 인증, 세션 준비를 거쳐야 한다. DB 서버도 커넥션마다 프로세스(PostgreSQL)나 스레드(MySQL)와 메모리를 준비한다. 같은 머신의 PostgreSQL 18에 TLS 없이 재 보니 연결 한 번에 3.5~6ms, 간단한 쿼리 하나에 0.04~0.06ms가 걸렸다. 요청마다 새로 연결하면 시간 대부분을 연결에 쓰는 셈이다.

풀은 이 비용을 애플리케이션 시작 때 한 번만 치르게 한다. 동시에 DB로 가는 커넥션 수에 상한을 두어 DB가 감당할 만큼만 일을 보내는 역할도 한다. Spring Boot는 기본 커넥션 풀로 HikariCP를 쓴다. 자세한 설명은 1~2절.
:::

::: details Q2. (기본) 커넥션 풀 크기를 크게 잡으면 왜 오히려 느려지는가?
DB 서버가 한순간에 실제로 처리할 수 있는 일의 양은 CPU 코어와 디스크 수로 정해져 있어서, 커넥션을 그보다 훨씬 많이 열면 일은 늘지 않고 서로 다투는 비용만 늘기 때문이다.

- 코어 하나는 한순간에 작업 하나만 한다. 활성 커넥션이 코어보다 훨씬 많으면 운영체제가 작업을 번갈아 실행하며 문맥 전환(context switching) 비용을 치른다.
- 같은 자원을 두고 락과 내부 잠금, CPU 캐시, 디스크를 다투는 시간이 늘어난다.
- 커넥션마다 메모리를 쓴다. PostgreSQL은 커넥션마다 프로세스가 하나씩 뜬다.

HikariCP 위키가 소개한 Oracle Real-World Performance 영상에서는 다른 것은 그대로 두고 커넥션만 2048개에서 96개로 줄였더니 응답 시간이 약 100ms에서 약 2ms로 50배 넘게 줄었다. 기다림은 DB 안이 아니라 풀 앞에서 하는 편이 싸다. 자세한 설명은 3절.

면접 팁: "풀이 크면 동시에 많이 처리한다"는 직관을 뒤집는 근거(코어 수, 문맥 전환, 줄을 서는 위치)를 말할 수 있는지 본다.
:::

::: details Q3. (기본) 커넥션 풀 크기는 어떻게 정하는가?
공식으로 출발점을 잡고, 부하 테스트로 조정하고, 전체 합이 DB 한도 안에 드는지 확인한다.

1. 출발점: PostgreSQL 프로젝트가 제시하고 HikariCP 위키가 소개한 `connections = (core_count * 2) + effective_spindle_count`다. core_count는 DB 서버의 물리 코어 수(하이퍼스레딩 제외), effective_spindle_count는 실제로 일하는 디스크 수다(데이터가 모두 메모리에 있으면 0). 4코어에 디스크 1개면 9, 반올림해 10이다.
2. 조정: 실제 부하로 처리량과 응답 시간을 재며 늘리고 줄인다.
3. 합계 확인: 앱 서버가 여러 대면 `인스턴스 수 × 풀 크기`의 합이 DB의 `max_connections`(PostgreSQL 기본 100, MySQL 8.4 기본 151)보다 여유 있게 작아야 한다. 배포 중에는 옛 인스턴스와 새 인스턴스가 함께 떠서 잠깐 늘어날 수 있다.

HikariCP의 `maximumPoolSize` 기본값은 10이다. 자세한 설명은 3절과 6절.
:::

::: details Q4. (기본) 커넥션 풀이 고갈되면 무슨 일이 생기는가?
커넥션을 달라는 요청이 빈 커넥션이 생길 때까지 기다리고, 정해진 시간(HikariCP `connectionTimeout`, 기본 30초) 안에 못 받으면 `SQLTransientConnectionException`이 난다.

```
HikariPool-1 - Connection is not available, request timed out after 30000ms
(total=10, active=10, idle=0, waiting=3)
```

웹 서버에서는 요청을 처리하던 스레드가 줄줄이 커넥션을 기다리며 멈춘다. 스레드가 모두 묶이면 DB를 쓰지 않는 요청까지 응답하지 못하고, 사용자는 30초를 기다린 끝에 에러를 받는다. 흔한 원인은 커넥션을 돌려주지 않는 누수, 트랜잭션 안에서 외부 API 호출처럼 느린 일을 해서 커넥션을 오래 쥐는 코드, 느린 쿼리다. 그래서 풀 크기를 키우기 전에 "누가 커넥션을 오래 쥐고 있나"부터 본다. 자세한 설명은 2절과 5절.
:::

::: details Q5. (기본) 커넥션 누수란 무엇이고 어떻게 찾는가?
빌린 커넥션을 풀에 돌려주지 않아, 쓸 수 있는 커넥션이 하나씩 줄어드는 현상이다. 쌓이면 풀이 고갈된다.

흔한 원인은 `getConnection()` 뒤에 예외가 나서 `close()`까지 가지 못하는 코드다. `try-with-resources`로 쓰면 예외가 나도 블록을 나갈 때 자동으로 반납된다.

```java
try (Connection conn = dataSource.getConnection()) {
    // 예외가 나도 conn.close()가 자동 호출된다
}
```

찾을 때는 HikariCP의 `leakDetectionThreshold`를 쓴다. 커넥션을 빌린 뒤 이 시간(예: 5000ms) 안에 돌려주지 않으면, 빌려 간 곳의 스택 트레이스를 경고 로그로 남긴다. 기본값은 0(꺼짐)이고 켤 때 최솟값은 2000ms다. 로그만 남기고 커넥션을 빼앗지는 않는다. 정상적으로 오래 걸리는 작업에도 경고가 뜨므로, 가장 긴 정상 작업보다 길게 잡는다. 자세한 설명은 5절.
:::

::: details Q6. (심화) HikariCP의 maxLifetime을 DB의 wait_timeout보다 짧게 잡는 이유는?
DB나 중간 네트워크 장비가 연결을 먼저 끊으면, 풀은 그 사실을 모른 채 죽은 커넥션을 애플리케이션에 빌려줄 수 있기 때문이다. 풀이 먼저 커넥션을 닫고 새로 만들게 하려는 것이다.

- MySQL은 `wait_timeout`(기본 28800초, 8시간) 동안 요청이 없는 커넥션을 끊는다.
- 방화벽, NAT, 로드 밸런서는 일정 시간 조용한 TCP 연결을 알리지 않고 끊는다.
- PostgreSQL은 기본적으로 쉬는 커넥션을 끊지 않지만, `idle_session_timeout`(PostgreSQL 14부터, 기본 0)을 켜면 끊는다.

HikariCP README는 `maxLifetime`을 "DB나 인프라가 정한 연결 시간 제한보다 몇 초 짧게" 잡으라고 강하게 권한다. 기본값은 1800000ms(30분)이다. 이미 끊긴 커넥션을 만나면 `Failed to validate connection ... Possibly consider using a shorter maxLifetime value.` 경고가 남거나 쿼리가 통신 오류로 실패한다. 쉬는 커넥션을 주기적으로 확인해 살려 두는 `keepaliveTime`(HikariCP 6.2.1부터 기본 2분)도 함께 쓴다. 자세한 설명은 4절.
:::

::: details Q7. (심화) PgBouncer는 언제 쓰고, transaction 모드에서는 무엇을 조심하는가?
PgBouncer는 애플리케이션과 PostgreSQL 사이에서 많은 클라이언트 커넥션을 적은 서버 커넥션으로 나눠 쓰게 하는 커넥션 풀러다. 인스턴스가 많은 마이크로서비스, 함수가 수천 개로 늘어나는 서버리스, 프로세스마다 풀을 따로 둘 수밖에 없는 환경에서 `max_connections`를 넘지 않으려고 쓴다.

transaction 모드는 트랜잭션이 끝나면 서버 커넥션을 다른 클라이언트에게 넘긴다. 그래서 같은 클라이언트의 다음 트랜잭션이 다른 서버 커넥션(다른 세션)에서 실행될 수 있고, 세션에 남기는 상태가 깨진다.

- 세션 단위 `SET`, `LISTEN`, 세션 수준 어드바이저리 락, `WITH HOLD` 커서, SQL 문 `PREPARE`는 쓰지 않는다. 트랜잭션 안의 `SET LOCAL`은 괜찮다.
- 드라이버가 쓰는 프로토콜 수준 prepared statement는 PgBouncer 1.21부터 `max_prepared_statements`를 켜면 지원하고, 1.24부터는 기본값이 200이라 켜져 있다. 그보다 옛 버전이면 PgJDBC에 `prepareThreshold=0`을 줘서 서버 쪽 prepared statement를 꺼야 `prepared statement "S_1" does not exist` 같은 오류를 피한다.

자세한 설명은 7절.
:::

::: info 학습 목표
- DB 커넥션을 만들 때 거치는 단계와 그 비용을 설명할 수 있다.
- 커넥션 풀이 커넥션을 빌려주고 돌려받는 과정과, 풀이 고갈될 때 생기는 일을 설명할 수 있다.
- 풀 크기 공식과 작은 풀이 더 빠른 이유를 설명하고, 서버 여러 대의 커넥션 합계를 계산할 수 있다.
- HikariCP의 주요 설정값과 기본값을 알고, 커넥션 누수를 leakDetectionThreshold로 찾을 수 있다.
- PgBouncer와 ProxySQL이 필요한 상황과 PgBouncer 풀 모드별 제약을 설명할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 54장 커넥션 풀](/study/database/54-connection-pool), [데이터베이스 55장 복제: 같은 데이터를 여러 대에](/study/database/55-replication), [데이터베이스 45장 트랜잭션: 다 되거나, 하나도 안 되거나](/study/database/45-transaction-acid)
- 이 장에서 처음 나오는 말
  - 커넥션(connection): 애플리케이션과 DB 사이에 열어 둔 통신 통로와, 그 통로마다 DB 서버에 생기는 세션
  - 커넥션 풀(connection pool): 커넥션을 미리 여러 개 만들어 두고 빌려주고 돌려받으며 재사용하는 장치
  - HikariCP: 자바에서 가장 많이 쓰는 커넥션 풀. Spring Boot의 기본값이다
  - 커넥션 누수(connection leak): 빌린 커넥션을 돌려주지 않아 쓸 수 있는 커넥션이 줄어드는 현상
  - 커넥션 풀러(connection pooler): 애플리케이션 밖에서 여러 앱의 커넥션을 모아 적은 DB 커넥션으로 나눠 쓰게 하는 별도 서버. PgBouncer, ProxySQL이 있다
  - 문맥 전환(context switching): CPU가 하던 작업을 멈추고 다른 작업으로 갈아타는 일. 갈아탈 때마다 비용이 든다
:::

고객센터에 전화를 걸면 번호를 누르고, 안내 음성을 듣고, 본인 확인을 마쳐야 비로소 상담원과 이야기할 수 있다. 정작 용건은 10초면 끝나는데 연결에 1분이 걸린다면, 한 번 연결한 회선을 끊지 않고 다음 사람이 이어서 쓰는 편이 낫다. 커넥션 풀이 바로 그 끊지 않고 돌려 쓰는 회선이다. 이 장은 회선을 몇 개 열어 둘지(풀 크기), 회선을 돌려주지 않으면 어떻게 되는지(누수), 회선이 몰래 끊기면 어떻게 하는지(maxLifetime), 지점이 수십 곳일 때 회선을 어떻게 나눌지(커넥션 풀러)를 차례로 본다.

## 1. 커넥션이란, 그리고 왜 비싼가

이 절에서는 커넥션 하나를 만들 때 실제로 무슨 일이 일어나는지 보고, 그 비용을 직접 재 본 결과로 확인한다.

### 커넥션이란

애플리케이션이 SQL을 보내려면 먼저 DB 서버와 통신 통로를 열어야 한다. 이 통로가 커넥션이다. DB 서버는 커넥션마다 세션을 만들고, 세션에 접속한 사용자, 진행 중인 트랜잭션, 시간대나 문자 인코딩 같은 설정값을 담는다. PostgreSQL은 커넥션마다 백엔드 프로세스를 하나씩 띄우고, MySQL은 커넥션마다 스레드를 하나씩 붙인다. 그래서 커넥션 하나는 곧 DB 서버의 프로세스나 스레드 하나, 그리고 메모리 한 덩어리다.

쉽게 말하면 전화 통화 한 통이다. 전화를 걸고, 본인 확인을 하고, 통화가 이어지는 동안 상담원 한 명이 붙어 있다.

### DB 커넥션 생성 비용

애플리케이션이 DB에 요청할 때마다 새로운 커넥션을 생성하면 다음 과정이 매번 반복된다.

1. TCP 3-way 핸드셰이크 (네트워크 왕복)
2. TLS 핸드셰이크 (암호화 사용 시)
3. DB 인증 (사용자명/비밀번호 검증)
4. 세션 초기화 (타임존, 인코딩 등)

![커넥션 하나를 만들 때 오가는 단계: TCP 연결, TLS 핸드셰이크, 인증, 세션 준비를 거친 뒤에야 SQL을 실행한다](/images/study-db-optimization/08-connection-setup-light.png)
![커넥션 하나를 만들 때 오가는 단계: TCP 연결, TLS 핸드셰이크, 인증, 세션 준비를 거친 뒤에야 SQL을 실행한다](/images/study-db-optimization/08-connection-setup-dark.png)

그림처럼 ①~④는 커넥션을 만들 때마다 반복되고, 실제로 하려던 SQL 실행(⑤)은 그 뒤에야 시작된다. 단계별로 풀면 다음과 같다.

| 단계 | 하는 일 | 네트워크 왕복 |
|---|---|---|
| ① TCP 연결 | SYN, SYN-ACK, ACK 세 번의 신호를 주고받아 통로를 연다. 그래서 3-way 핸드셰이크라고 부른다 | 1번 |
| ② TLS 핸드셰이크 | 암호화 방식과 키를 정하고 서버 인증서를 확인한다. 암호화하지 않으면 생략한다 | TLS 1.3은 1번, TLS 1.2는 2번 |
| ③ 인증 | 사용자 이름을 보내면 서버가 문제(챌린지)를 내고, 클라이언트가 비밀번호로 계산한 답을 보낸다. PostgreSQL 14부터 비밀번호 저장의 기본 방식이 된 SCRAM-SHA-256, MySQL 8.0부터 기본 인증 방식인 caching_sha2_password 모두 비밀번호를 그대로 보내지 않는다 | 방식에 따라 1~3번 |
| ④ 세션 준비 | 서버가 프로세스나 스레드, 메모리를 준비하고 세션 설정값을 알려 준다. 드라이버가 시간대 같은 설정 쿼리를 더 보내기도 한다 | 0번에서 몇 번 |

이 과정은 수십~수백 밀리초가 소요된다. 특히 DB가 다른 리전에 있어 왕복 한 번이 수십 ms이거나 TLS와 인증 왕복이 겹치면 그렇다. 같은 데이터센터 안이라도 수 ms는 든다. 요청마다 이를 반복하면 응답 지연이 심각해진다.

### 직접 재 보기: 유지할 때와 매번 새로 연결할 때

pgbench(PostgreSQL에 들어 있는 부하 측정 도구)로 같은 쿼리를 두 방식으로 실행해 비교했다. `pgbench -i -s 1`로 10만 행짜리 시험용 테이블을 먼저 만들고, 기본 키로 한 행을 읽는 `select-only` 시나리오를 클라이언트 1개로 8초씩 돌렸다. `-C`는 트랜잭션마다 새로 연결하라는 옵션이다.

```
# 커넥션 하나를 유지하며 실행
pgbench -n -b select-only -T 8 -c 1 -h <DB 주소> -U postgres bench
# 트랜잭션마다 새 커넥션을 만들며 실행
pgbench -n -C -b select-only -T 8 -c 1 -h <DB 주소> -U postgres bench
```

측정 조건은 Apple M3 맥의 Docker(CPU 2개 할당), PostgreSQL 18.6, 같은 머신 안의 TCP 연결, TLS 없음, SCRAM-SHA-256 인증이고, 여러 번 돌린 범위를 적었다.

| 방식 | 쿼리 1개 평균 지연 | 초당 처리 건수(TPS) | 연결에 걸린 시간 |
|---|---|---|---|
| 커넥션 유지 | 0.044~0.059ms | 약 17,000~22,600 | 처음 한 번 약 4.4ms |
| 매번 새로 연결(`-C`) | 4.3~6.6ms | 약 150~230 | 매번 3.9~6.0ms |

네트워크 지연도 TLS도 없는 같은 머신 안에서조차 연결 한 번이 쿼리 한 번의 약 100배다. 비밀번호 인증을 생략하는 trust 방식으로 재도 연결에 약 3.5ms가 걸렸다. 연결 비용의 상당 부분이 인증 밖, 곧 서버가 새 프로세스를 띄우고 준비하는 데서 나온다는 뜻이다. 실제 운영 환경에서는 여기에 네트워크 왕복과 TLS가 더해진다.

정리하면, 커넥션 생성은 여러 번의 네트워크 왕복과 서버 쪽 준비가 필요한 비싼 작업이다. 그래서 한 번 만든 커넥션을 오래 재사용해야 한다.

## 2. 커넥션 풀의 원리

이 절에서는 커넥션 풀이 커넥션을 빌려주고 돌려받는 과정, 그리고 커넥션이 모자랄 때 생기는 일을 본다.

### 풀링: 미리 생성 → 재사용 → 반환

커넥션 풀은 커넥션을 미리 생성해두고 요청 시 빌려주고, 사용 후 반환받아 재사용하는 방식이다.

쉽게 말하면 고객센터가 회선 몇 개를 늘 연결해 두고, 상담이 끝난 회선을 끊지 않은 채 다음 손님에게 넘기는 방식이다.

![커넥션 풀의 동작: 시작할 때 커넥션을 미리 만들고, 빌려주고, 돌려받아 다시 쓴다](/images/study-db-optimization/08-pool-lifecycle-light.png)
![커넥션 풀의 동작: 시작할 때 커넥션을 미리 만들고, 빌려주고, 돌려받아 다시 쓴다](/images/study-db-optimization/08-pool-lifecycle-dark.png)

1. 애플리케이션이 시작할 때 풀이 커넥션 N개를 미리 만든다. HikariCP는 `minimumIdle`만큼 만들고, 이 값의 기본값은 `maximumPoolSize`와 같은 10이다.
2. 요청을 처리하는 스레드가 `getConnection()`으로 커넥션을 빌린다. 쉬고 있는(유휴) 커넥션이 있으면 바로 받는다.
3. SQL을 실행하고 결과를 받는다.
4. `close()`를 부르면 커넥션이 풀로 돌아간다. 이름은 close지만 실제 연결은 끊지 않는다. 풀이 건네준 커넥션은 진짜 커넥션을 감싼 대리 객체(프록시)라서 close()가 "반납"으로 바뀌어 동작한다.

커넥션을 재사용하면 생성 비용이 한 번만 발생하므로 응답 속도가 극적으로 향상된다.

Spring에서는 보통 `getConnection()`과 `close()`를 직접 부르지 않는다. `@Transactional`이 붙은 메서드가 시작될 때 커넥션을 빌리고 트랜잭션이 끝날 때 돌려준다. JPA나 JdbcTemplate도 안에서 같은 일을 한다.

### 커넥션이 모자라면: 대기와 connectionTimeout

![커넥션이 모두 빌려 나가면 다음 요청은 기다리고, 반환되면 이어서 쓰며, connectionTimeout을 넘기면 예외가 난다](/images/study-db-optimization/08-pool-wait-light.png)
![커넥션이 모두 빌려 나가면 다음 요청은 기다리고, 반환되면 이어서 쓰며, connectionTimeout을 넘기면 예외가 난다](/images/study-db-optimization/08-pool-wait-dark.png)

그림의 풀에는 커넥션이 2개뿐이다. 요청이 3개 동시에 오면 요청 1과 2가 커넥션을 빌려 가고 요청 3은 기다린다. 요청 1이 conn1을 돌려주는 순간 요청 3이 conn1을 이어서 쓴다.

기다림에는 한도가 있다. HikariCP는 `connectionTimeout`(기본 30000ms, 30초)까지 기다려도 커넥션을 받지 못하면 `SQLTransientConnectionException`을 던진다. HikariCP 7.x 소스 기준으로 메시지는 다음과 같다(괄호 안 숫자는 예).

```
HikariPool-1 - Connection is not available, request timed out after 30000ms (total=10, active=10, idle=0, waiting=3)
```

`total`은 전체 커넥션, `active`는 빌려 나간 커넥션, `idle`은 쉬는 커넥션, `waiting`은 커넥션을 기다리는 스레드 수다. `active`가 `total`과 같고 `waiting`이 쌓여 있으면 풀이 고갈된 것이다.

### 풀이 고갈되면 생기는 일

- 웹 서버의 요청 스레드가 커넥션을 기다리며 줄줄이 멈춘다. Spring Boot 내장 톰캣의 최대 스레드는 기본 200개인데, 커넥션이 10개라면 나머지 스레드는 모두 기다린다.
- 스레드가 모두 묶이면 DB를 쓰지 않는 요청까지 처리하지 못한다. 상태 확인(헬스 체크) 요청까지 실패해 서버가 죽은 것으로 판단되기도 한다.
- 사용자는 30초를 기다린 끝에 에러를 받는다. 사용자나 클라이언트가 재시도하면 요청이 더 몰린다.

원인은 다음 순서로 찾는다.

1. 누수: 빌리고 돌려주지 않는 코드가 있다(5절).
2. 오래 쥐기: 트랜잭션 안에서 외부 API를 부르거나 파일을 올리는 등 DB와 상관없는 느린 일을 해서 그동안 커넥션이 묶인다(5절).
3. 느린 쿼리: 쿼리 자체가 느려 커넥션을 오래 쓴다([1장 슬로우 쿼리 진단](/study/db-optimization/01-slow-query)).
4. 동시 요청이 정말 많다: 이때에야 풀 크기와 DB 용량을 함께 본다(3절).

빨리 실패해서 스레드를 풀어 주려고 `connectionTimeout`을 몇 초로 줄이기도 한다. 30초 동안 스레드를 묶어 두면 그사이 장애가 다른 기능으로 번지기 때문이다. 커넥션 사용률을 지표로 보고 알림을 거는 방법은 [10장 모니터링 지표](/study/db-optimization/10-monitoring)에서 본다.

## 3. 풀 크기 정하기

이 절에서는 풀을 몇 개로 잡아야 하는지 본다. 결론은 "생각보다 작게"다.

### 왜 작은 풀이 빠른가

쉽게 말하면 상담원(CPU 코어)이 4명뿐인데 회선을 2048개 열어 두면, 상담원이 회선 사이를 오가느라 정작 상담을 끝내지 못한다. 회선을 줄이고 나머지 손님은 대기 음악을 들으며 기다리게 하면, 상담원은 쉬지 않고 한 명씩 끝내고 손님의 평균 대기 시간도 줄어든다.

정확히는 다음과 같다.

- CPU 코어 하나는 한순간에 스레드 하나만 실행한다. 코어보다 많은 작업은 운영체제가 아주 짧은 시간씩 번갈아 실행한다. 갈아탈 때마다 레지스터와 CPU 캐시 내용을 바꾸는 문맥 전환 비용이 든다.
- DB 작업은 디스크나 네트워크를 기다리는 동안 CPU를 놓는다. 그래서 코어 수보다 조금 많은 커넥션까지는 이득이다. 아래 공식의 `× 2`와 `+ 디스크 수`가 그 여유다.
- 그 이상은 일을 더 하지 못하고 다툼만 는다. PostgreSQL 위키는 커넥션이 많을수록 문맥 전환, 공유 자원을 지키는 내부 잠금(spinlock) 경쟁, CPU 캐시에서 데이터가 밀려났다 다시 올라오는 비용, 커넥션마다 쓰는 메모리(`work_mem`)가 함께 커진다고 설명한다.

### 공식 사이징 공식

HikariCP 공식 위키(About Pool Sizing)에서 소개하는 커넥션 풀 크기 공식이다. 원래는 PostgreSQL 프로젝트가 여러 벤치마크에서 잘 맞았던 출발점으로 제시한 것이다.

```
connections = (core_count * 2) + effective_spindle_count
```

- `core_count`: DB 서버의 물리 CPU 코어 수. 하이퍼스레딩(코어 하나를 둘처럼 보이게 하는 기술)으로 늘어난 논리 코어는 세지 않는다.
- `effective_spindle_count`: 실제로 동시에 일하는 디스크 수. 스핀들(spindle)은 하드 디스크의 회전축, 곧 디스크 한 장을 뜻한다. 자주 쓰는 데이터가 모두 메모리(버퍼 풀)에 올라와 있으면 디스크를 기다릴 일이 없으니 0이고, 캐시 히트율이 떨어질수록 실제 디스크 수에 가까워진다. SSD에 이 공식이 얼마나 맞는지는 아직 분석된 적이 없다고 위키가 밝힌다. 이 글의 예처럼 1로 두고 계산을 시작하면 된다.

HikariCP 위키의 계산 예시는 4코어 서버에 하드 디스크 1개다.

```
connections = (4 * 2) + 1 = 9 ≈ 약 10개
```

이 공식은 직관에 반해 작은 값을 권장한다. DB는 I/O 바운드(계산보다 디스크나 네트워크를 기다리는 시간이 긴) 작업이고, 커넥션 수가 많아지면 컨텍스트 스위칭 오버헤드가 증가해 오히려 성능이 저하된다. 위키는 이 정도 설정으로도 간단한 쿼리를 하는 사용자 3000명을 초당 6000건으로 너끈히 처리할 수 있으리라고 본다. 위키는 또 "SSD가 빠르니 스레드를 더 늘려도 된다"는 생각이 정반대라고 강조한다. 기다림이 적은 저장 장치일수록 커넥션은 더 적게 필요하다.

이 공식을 쓸 때 두 가지를 기억한다.

1. 공식은 DB 서버의 코어와 디스크로 계산한다. 곧 DB 서버 하나가 동시에 처리하기 좋은 "실제로 일하는" 커넥션 수다. PostgreSQL 위키도 모니터링용처럼 거의 쉬는 커넥션은 빼고 센다. 앱 서버가 여러 대라면 각 풀의 합이 이 숫자에 가깝도록 나누는 것이 원래 뜻에 맞다(6절에서 계산한다).
2. 위키 스스로 이 공식을 출발점이라고 부른다. 실제 부하로 재며 조정한다.

### 2048 → 96개로 줄여서 응답 100ms → 2ms (50배) 사례

실제 성능 개선 사례에서 커넥션 수를 크게 줄인 것이 오히려 성능을 극적으로 향상시킨 경우가 있다. 커넥션 2048개를 96개로 줄였을 때 평균 응답 시간이 100ms에서 2ms로 50배 개선됐다. 원인은 DB 서버의 스레드 컨텍스트 스위칭 오버헤드였다.

출처는 Oracle Real-World Performance 그룹이 공개한 약 10분짜리 시연 영상이다. HikariCP 위키 About Pool Sizing이 이 영상을 인용해 "다른 변경 없이 풀 크기만 줄여 응답 시간이 약 100ms에서 약 2ms로, 50배 넘게 줄었다"고 정리했다. 대상은 Oracle DB지만, 코어 수보다 훨씬 많은 동시 작업이 손해라는 원리는 MySQL과 PostgreSQL에도 그대로 적용된다.

![커넥션이 2048개면 DB 안에서 코어를 두고 다투고, 96개면 나머지 요청은 앱 쪽 풀 앞에서 기다린다](/images/study-db-optimization/08-pool-size-queue-light.png)
![커넥션이 2048개면 DB 안에서 코어를 두고 다투고, 96개면 나머지 요청은 앱 쪽 풀 앞에서 기다린다](/images/study-db-optimization/08-pool-size-queue-dark.png)

그림 왼쪽처럼 커넥션이 2048개면 모든 요청이 DB 안으로 들어가 코어를 차지하려고 다툰다. 오른쪽처럼 96개면 나머지 요청은 앱 쪽 풀 앞에서 기다린다. 풀 앞에서 기다리는 비용은 거의 없지만, DB 안에서 다투는 비용은 모든 요청을 함께 느리게 한다. 기다리는 줄이 사라지는 것이 아니라, 줄을 세우는 위치가 DB 안에서 풀 앞으로 옮겨 가는 것이다. HikariCP 위키는 이를 "작은 풀에, 커넥션을 기다리는 스레드가 가득한 상태"가 바람직하다고 표현한다.

### 데드락을 피하는 최소 크기 (심화)

::: info 처음 읽는다면
이 절은 한 스레드가 커넥션을 둘 이상 동시에 쥐는 코드가 있을 때만 필요한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

한 스레드가 커넥션을 동시에 둘 이상 쥐는 코드가 있다고 하자. 예를 들어 Spring에서 트랜잭션 안에서 `REQUIRES_NEW`로 새 트랜잭션을 열면, 바깥 트랜잭션의 커넥션을 쥔 채 커넥션을 하나 더 빌린다. 풀이 10개인데 스레드 10개가 모두 커넥션 1개씩 쥔 채 두 번째 커넥션을 기다리면, 아무도 커넥션을 돌려주지 않으니 모두 멈춘다. 서로가 가진 것을 기다리는 이런 교착 상태를 데드락이라 한다. HikariCP 위키는 이를 피하는 최소 크기를 다음 식으로 준다.

```
pool size = Tn x (Cm - 1) + 1
```

`Tn`은 최대 스레드 수, `Cm`은 한 스레드가 동시에 쥐는 최대 커넥션 수다. 스레드 8개가 각각 커넥션을 최대 2개 쥔다면 8 × (2 - 1) + 1 = 9개가 최소다. 이 값은 최적값이 아니라 데드락을 피하는 최솟값이다. 가능하면 한 스레드가 커넥션을 여러 개 쥐지 않도록 코드를 고치는 편이 낫다.

## 4. HikariCP 설정

이 절에서는 Spring Boot에서 HikariCP를 설정하는 방법과 각 값의 뜻, 기본값을 본다.

### YAML 설정 예시

Spring Boot에서 HikariCP 설정이다.

```yaml
spring:
  datasource:
    hikari:
      # 최대 풀 크기 (공식: core * 2 + spindle)
      maximum-pool-size: 10
      # 최소 유휴 커넥션 수 (성능 중시 시 maximum과 동일하게 설정)
      minimum-idle: 10
      # 커넥션 획득 대기 최대 시간 (ms) - 초과 시 SQLException
      connection-timeout: 30000
      # 커넥션 최대 유지 시간 (ms) - DB 타임아웃보다 짧게 설정
      max-lifetime: 1800000
      # 유휴 커넥션 유지 시간 (ms)
      idle-timeout: 600000
      # 커넥션 누수 탐지 임계값 (ms) - 0이면 비활성화
      leak-detection-threshold: 5000
```

Spring Boot는 `spring.datasource.hikari.` 아래에 HikariCP 설정을 적는다. 이름은 하이픈으로 잇는 케밥 표기(`maximum-pool-size`)로 쓰고, HikariCP 문서의 카멜 표기(`maximumPoolSize`)와 같은 설정이다. 위 예의 `connection-timeout`을 넘기면 나는 예외는 `SQLException`의 한 종류인 `SQLTransientConnectionException`이다.

### 설정값 한눈에 보기

뜻과 기본값은 HikariCP README와 소스(7.x) 기준이다.

| 설정 | 뜻 | 기본값 | 위 예의 값 |
|---|---|---|---|
| maximumPoolSize | 풀이 가질 수 있는 커넥션의 최대 수(쉬는 것과 쓰는 것을 합친 수) | 10 | 10 |
| minimumIdle | 쉬는 커넥션을 최소 몇 개 유지할지 | maximumPoolSize와 같음 | 10 |
| connectionTimeout | 커넥션을 빌릴 때 기다리는 최대 시간. 넘으면 예외 | 30000ms(30초). 최소 250ms | 30000 |
| idleTimeout | 쉬는 커넥션을 닫기까지의 시간. minimumIdle이 maximumPoolSize보다 작을 때만 동작 | 600000ms(10분). 최소 10000ms | 600000 |
| maxLifetime | 커넥션의 최대 수명 | 1800000ms(30분). 최소 30000ms | 1800000 |
| keepaliveTime | 쉬는 커넥션이 살아 있는지 이 주기로 확인해 연결을 유지 | 120000ms(2분). 최소 30000ms. maxLifetime보다 작아야 한다 | 없음 |
| leakDetectionThreshold | 빌린 뒤 이 시간 안에 반납하지 않으면 누수 경고 | 0(꺼짐). 켤 때 최소 2000ms | 5000 |
| validationTimeout | 커넥션이 살아 있는지 확인할 때 기다리는 최대 시간 | 5000ms. connectionTimeout보다 작아야 한다 | 없음 |

`minimumIdle`은 README가 "설정하지 말고 고정 크기 풀로 쓰라"고 권한다. 위 예처럼 `maximum-pool-size`와 같게 두는 것도 같은 효과다. 커넥션 수가 늘었다 줄었다 하지 않으므로, 트래픽이 갑자기 몰릴 때 커넥션을 새로 만드느라 늦어지지 않는다.

### max-lifetime과 DB 타임아웃

`max-lifetime`은 DB 서버나 중간 네트워크 장비가 커넥션을 끊는 시간보다 짧게 설정해야 DB가 먼저 커넥션을 끊는 상황을 방지한다. 누가 커넥션을 끊는지 정리하면 다음과 같다.

| 끊는 쪽 | 설정 | 기본값 |
|---|---|---|
| MySQL | `wait_timeout`: 이 시간 동안 요청이 없는 커넥션을 끊는다 | 28800초(8시간) |
| PostgreSQL | `idle_session_timeout`(14부터): 트랜잭션 밖에서 쉬는 세션을 끊는다 | 0(꺼짐) |
| PostgreSQL | `idle_in_transaction_session_timeout`: 트랜잭션을 열어 둔 채 쉬는 세션을 끊는다 | 0(꺼짐) |
| 방화벽, NAT, 로드 밸런서 | 일정 시간 조용한 TCP 연결을 알리지 않고 끊는다 | 장비마다 다르다 |

DB 쪽 기본값은 검증용 MySQL 8.4.13과 PostgreSQL 18.6에서 직접 확인했다. PostgreSQL의 `tcp_keepalives_idle`은 이름이 비슷해 헷갈리지만 커넥션을 끊는 설정이 아니다. 조용한 연결에 "살아 있나" 확인 신호(TCP keepalive)를 보내기 시작할 때까지의 시간이고, 기본값 0은 운영체제 설정을 따른다는 뜻이다.

![maxLifetime이 DB나 장비의 제한보다 길면 끊긴 커넥션을 빌려주게 되고, 짧으면 풀이 먼저 커넥션을 바꾼다](/images/study-db-optimization/08-max-lifetime-light.png)
![maxLifetime이 DB나 장비의 제한보다 길면 끊긴 커넥션을 빌려주게 되고, 짧으면 풀이 먼저 커넥션을 바꾼다](/images/study-db-optimization/08-max-lifetime-dark.png)

그림 위쪽처럼 maxLifetime이 DB나 장비의 제한보다 길면, 제한 시각에 DB나 방화벽이 연결을 끊어도 풀은 그 사실을 모른다. 그 커넥션을 빌려 간 요청이 오류를 만난다. HikariCP는 마지막 사용 뒤 500ms가 지난 커넥션을 빌려주기 전에 살아 있는지 확인하므로 대개는 걸러 내지만, 그때마다 다음 경고를 남기고 새 커넥션을 만드느라 그 요청이 느려진다.

```
HikariPool-1 - Failed to validate connection ... Possibly consider using a shorter maxLifetime value.
```

방화벽이 패킷을 조용히 버리는 경우에는 확인 자체가 `validationTimeout`(기본 5초)까지 걸리기도 한다. 그림 아래쪽처럼 maxLifetime이 제한보다 짧으면 풀이 먼저 커넥션 A를 닫고 새 커넥션 B로 바꾸므로 이런 일이 없다.

HikariCP README는 maxLifetime을 "DB나 인프라가 정한 연결 시간 제한보다 몇 초 짧게" 잡으라고 강하게 권한다. 사용 중인 커넥션은 수명이 다해도 바로 닫지 않고 반납될 때 닫는다. 또 커넥션마다 수명을 조금씩 줄여 두어 모든 커넥션이 한꺼번에 교체되지 않게 한다. 기본값 30분은 MySQL의 8시간보다 충분히 짧지만, 30분보다 먼저 끊는 장비가 중간에 있다면 그보다 짧게 잡는다.

### keepaliveTime

쉬는 커넥션은 방화벽 입장에서 조용한 연결이라 끊기기 쉽다. keepaliveTime은 쉬는 커넥션을 주기적으로 풀에서 잠깐 꺼내 가벼운 확인(JDBC4의 `isValid()` 또는 `connectionTestQuery`)을 보내고 다시 넣어, 연결이 오래 조용해지지 않게 한다. HikariCP 4.0.0에서 생긴 설정이고, 6.2.1부터 기본값이 2분이다. 그 전의 기본값은 0(꺼짐)이었으므로 옛 버전을 쓴다면 직접 켠다.

## 5. 커넥션 누수 탐지

이 절에서는 빌린 커넥션을 돌려주지 않는 누수를 찾는 방법과 흔한 원인, 그리고 누수는 아니지만 커넥션을 오래 쥐는 코드를 본다.

### leakDetectionThreshold 설정

커넥션을 빌려간 스레드가 설정된 시간 내에 반환하지 않으면 HikariCP가 경고 로그를 출력한다.

쉽게 말하면 도서관의 반납 기한과 같다. 기한이 지나도 책이 돌아오지 않으면 누가, 어느 창구에서 빌려 갔는지 적힌 대출 기록을 보여 준다.

```yaml
hikari:
  leak-detection-threshold: 5000  # 5초 이상 미반환 시 경고
```

```
WARN  com.zaxxer.hikari.pool.ProxyLeakTask - Connection leak detection triggered for
      com.zaxxer.hikari.pool.HikariProxyConnection@1234abcd on thread http-nio-8080-exec-3,
      stack trace follows
      java.lang.Exception: Apparent connection leak detected
        at com.example.UserService.getUsers(UserService.java:42)  ← 누수 발생 위치
        at ...
```

스택 트레이스에서 누수가 발생한 코드 위치를 정확히 찾을 수 있다. 이 스택 트레이스는 "커넥션을 빌린 순간"의 호출 경로다. 위 예는 `http-nio-8080-exec-3` 스레드가 `UserService.getUsers`의 42번째 줄에서 빌린 커넥션을 5초가 넘도록 돌려주지 않았다는 뜻이다.

HikariCP 소스를 보면 동작은 다음과 같다.

- 커넥션을 빌려줄 때 타이머를 건다. 임계값 안에 반납되면 타이머를 취소한다.
- 임계값이 지나면 위 WARN 로그를 남긴다.
- 경고만 할 뿐 커넥션을 빼앗지 않는다. 나중에 반납되면 `Previously reported leaked connection ... was returned to the pool (unleaked)`를 INFO로 남긴다. 이 로그가 뒤따르면 진짜 누수가 아니라 커넥션을 오래 쥐었던 것이다.
- 0이면 꺼진다(기본값). 켤 때 최솟값은 2000ms다.

임계값은 정상 요청이 커넥션을 쥐는 가장 긴 시간보다 길게 잡는다. 너무 짧으면 정상적인 배치 작업마다 경고가 떠서 진짜 누수를 놓친다.

### 커넥션 누수 원인과 해결

```java
// 누수 원인 1: try-finally 없이 직접 커넥션 사용
Connection conn = dataSource.getConnection();
// 예외 발생 시 conn.close()가 호출되지 않아 누수
conn.close();

// 올바른 방법: try-with-resources로 자동 반환
try (Connection conn = dataSource.getConnection()) {
    // 예외 발생해도 conn.close() 자동 호출
}

// 누수 원인 2: @Transactional 없이 EntityManager 직접 사용
// 트랜잭션 범위 밖에서 EntityManager를 장시간 유지하면 커넥션이 묶임
```

- 원인 1: `getConnection()`과 `close()` 사이에서 예외가 나면 `close()`까지 가지 못한다. 돌려받지 못한 커넥션은 풀 입장에서 영원히 "사용 중"이다.
- 해결: try-with-resources(Java 7부터 있는 문법으로, 괄호 안에서 만든 자원을 블록이 끝날 때 자동으로 닫는다)로 쓴다. 예외가 나도 닫힌다. `PreparedStatement`와 `ResultSet`도 같은 괄호 안에 넣는다.
- 원인 2: `@Transactional` 없이 EntityManager를 직접 열어 오래 들고 있으면, 그 EntityManager가 쓴 커넥션이 함께 묶인다. 트랜잭션 경계는 Spring의 `@Transactional`에 맡긴다.

### 누수는 아니지만 커넥션을 오래 쥐는 코드

결국 돌려주기는 하지만 너무 오래 쥐어서 풀을 고갈시키는 코드도 흔하다. leakDetectionThreshold 경고 뒤에 "unleaked" 로그가 따라오면 대개 이 경우다.

| 경우 | 왜 오래 쥐나 | 해결 |
|---|---|---|
| 트랜잭션 안에서 외부 API 호출, 파일 업로드 | 트랜잭션이 열린 동안 커넥션을 계속 쥔다. 외부 API가 10초 걸리면 커넥션도 10초 묶인다 | 느린 작업은 트랜잭션 밖으로 뺀다 |
| OSIV(Open Session In View) | Spring Boot의 `spring.jpa.open-in-view`는 기본 true다. JPA 영속성 컨텍스트를 HTTP 응답이 끝날 때까지 열어 두므로, 한 번 쓴 커넥션을 요청이 끝날 때까지 쥔다 | 트래픽이 많은 API 서버는 false로 두고, 필요한 데이터는 서비스 계층에서 다 읽어 온다 |
| 긴 배치 트랜잭션 | 수십만 행을 한 트랜잭션으로 처리한다 | 작은 묶음으로 나눠 커밋한다 |

OSIV를 켠 채 Spring Boot를 띄우면 시작 로그에 `spring.jpa.open-in-view is enabled by default`로 시작하는 경고가 나온다. 이 경고를 없애려면 값을 명시적으로 정해야 한다.

### tcpKeepAlive

DB와 애플리케이션 서버 사이에 방화벽이 있으면 장기간 유휴 커넥션이 방화벽에 의해 강제로 끊길 수 있다. tcpKeepAlive 설정으로 주기적으로 패킷을 전송해 커넥션을 유지한다. TCP keepalive는 운영체제가 조용한 TCP 연결에 작은 확인 패킷을 보내 연결이 살아 있음을 알리는 기능이다.

```yaml
spring:
  datasource:
    url: jdbc:postgresql://localhost:5432/mydb?tcpKeepAlive=true
```

두 가지를 함께 알아 둔다.

- 드라이버마다 기본값이 다르다. PostgreSQL JDBC 드라이버(PgJDBC)의 `tcpKeepAlive`는 기본 false라 위처럼 켜야 하고, MySQL Connector/J의 `tcpKeepAlive`는 기본 true다.
- 확인 패킷을 보내는 주기는 드라이버가 아니라 운영체제가 정한다. 리눅스의 기본값(`net.ipv4.tcp_keepalive_time`)은 7200초(2시간)라서, 이보다 빨리 끊는 방화벽에는 효과가 없다. 운영체제 값을 줄이거나, 4절의 HikariCP `keepaliveTime`(애플리케이션 수준 확인, 기본 2분)을 함께 쓴다.

## 6. 마이크로서비스 커넥션 계산

이 절에서는 앱 서버가 여러 대일 때 DB가 받는 커넥션 수를 계산하고, 한도를 넘을 때의 선택지를 본다.

마이크로서비스 환경에서는 각 인스턴스가 독립적으로 커넥션 풀을 관리하므로 전체 DB 커넥션 수에 주의해야 한다. 인스턴스는 같은 애플리케이션을 띄운 서버(또는 컨테이너) 한 대를 말한다.

쉽게 말하면 회선 10개짜리 고객센터 지점이 35곳이면 본사 교환기로 350회선이 들어온다. 교환기가 100회선까지만 받으면 나머지는 통화 중 신호를 듣는다.

```
전체 DB 커넥션 = 인스턴스 수 × 커넥션 풀 크기

예시:
- 서비스 A: 인스턴스 10개 × 풀 10개 = 100 커넥션
- 서비스 B: 인스턴스 5개 × 풀 10개 = 50 커넥션
- 서비스 C: 인스턴스 20개 × 풀 10개 = 200 커넥션
- 총합: 350 커넥션
```

![세 서비스의 인스턴스가 만드는 커넥션 350개가 PostgreSQL 기본 max_connections 100을 넘는다](/images/study-db-optimization/08-microservice-connections-light.png)
![세 서비스의 인스턴스가 만드는 커넥션 350개가 PostgreSQL 기본 max_connections 100을 넘는다](/images/study-db-optimization/08-microservice-connections-dark.png)

PostgreSQL의 기본 `max_connections`는 100이다. 마이크로서비스 환경에서는 이 한계를 쉽게 초과하므로 PgBouncer 같은 커넥션 풀러가 필요하다. 한도를 넘는 새 연결은 거절된다. PostgreSQL에서 일반 계정은 관리자 몫으로 남겨 둔 자리만 남았을 때부터 `FATAL: remaining connection slots are reserved for roles with the SUPERUSER attribute`를 받고, 자리가 하나도 없으면 `FATAL: sorry, too many clients already`가 난다. MySQL은 에러 1040 `Too many connections`로 거절한다.

검증용 컨테이너에서 두 DB의 기본값을 확인한 결과는 다음과 같다(`SHOW max_connections;`, `SHOW VARIABLES LIKE 'max_connections';` 등).

| 설정 | PostgreSQL 18.6 | MySQL 8.4.13 |
|---|---|---|
| 최대 커넥션 | `max_connections` = 100 | `max_connections` = 151 |
| 관리자용 예약 | `superuser_reserved_connections` = 3 (100개 중 3개) | 관리 권한(CONNECTION_ADMIN) 계정용으로 1개를 더 받는다 |
| 쉬는 커넥션 끊기 | `idle_session_timeout` = 0 (꺼짐) | `wait_timeout` = 28800 (8시간) |

계산할 때 챙길 것은 다음과 같다.

- 한도를 앱에 다 줄 수 없다. 관리자 예약분이 있고, 모니터링, 마이그레이션, 사람이 접속하는 콘솔도 커넥션을 쓴다. PostgreSQL 위키도 `max_connections`를 풀이 쓰는 수보다 조금 크게 잡으라고 한다.
- 순간적으로 더 늘어나는 때를 기준으로 계산한다. 롤링 배포(새 인스턴스를 띄운 뒤 옛 인스턴스를 하나씩 내리는 배포) 중에는 두 버전이 함께 떠 있어 커넥션이 잠깐 늘고, 오토스케일링으로 인스턴스가 늘면 그만큼 는다.

```
가장 많이 뜰 때의 인스턴스 수 × maximumPoolSize + 관리·모니터링 몫 < max_connections
```

한도를 넘을 때의 선택지는 세 가지다.

1. 인스턴스마다 풀을 줄인다(예: 10 → 5). 3절에서 봤듯 작은 풀이 꼭 느린 것은 아니다.
2. `max_connections`를 늘린다. 다만 커넥션마다 메모리를 쓰고(PostgreSQL은 프로세스가 하나씩 뜬다) 3절의 다툼 문제가 커지므로 무작정 늘리지 않는다.
3. 앞단에 커넥션 풀러를 둔다(7절).

## 7. 커넥션 풀러: PgBouncer와 ProxySQL

이 절에서는 애플리케이션 밖에 두는 커넥션 풀러를 본다. 앱 안의 HikariCP가 앱 서버 한 대 안에서 커넥션을 돌려 쓰는 장치라면, 커넥션 풀러는 여러 앱 서버의 커넥션을 한곳에 모아 적은 수의 DB 커넥션으로 나눠 쓰게 하는 별도 서버다.

### PgBouncer Transaction 모드

PgBouncer는 PostgreSQL 전용 커넥션 풀러다. 애플리케이션과 DB 사이에 위치해 수천 개의 앱 커넥션을 소수의 실제 DB 커넥션으로 다중화한다. 다중화(multiplexing)는 여러 흐름을 하나의 통로에 번갈아 태우는 것이다. 앱은 PostgreSQL 대신 PgBouncer 주소(기본 포트 6432)로 접속하고, PgBouncer는 앱 쪽 커넥션(클라이언트 커넥션)과 PostgreSQL 쪽 커넥션(서버 커넥션)을 따로 관리한다.

쉽게 말하면 테이블(서버 커넥션)이 20개인 식당에 손님(클라이언트 커넥션) 1000명이 오는 상황이다. 손님이 메뉴를 고르는 동안에는 테이블을 비워 두고, 실제로 먹을 때(트랜잭션)만 자리에 앉힌다. 그러면 테이블 20개로 손님 1000명을 받을 수 있다.

![앱 인스턴스의 커넥션 1000개를 PgBouncer가 받아 PostgreSQL 커넥션 20개로 나눠 쓴다](/images/study-db-optimization/08-pgbouncer-light.png)
![앱 인스턴스의 커넥션 1000개를 PgBouncer가 받아 PostgreSQL 커넥션 20개로 나눠 쓴다](/images/study-db-optimization/08-pgbouncer-dark.png)

Transaction 모드는 트랜잭션 단위로 실제 DB 커넥션을 할당한다. 트랜잭션이 끝나면 커넥션을 즉시 반환하므로 다중화 효율이 가장 높다.

```ini
# pgbouncer.ini
[databases]
mydb = host=localhost port=5432 dbname=mydb

[pgbouncer]
pool_mode = transaction
max_client_conn = 1000
; ↑ 앱 측 최대 커넥션
default_pool_size = 20
; ↑ DB 측 실제 커넥션
```

PgBouncer 설정 파일에서는 줄 맨 앞의 `;`나 `#`만 주석이다. 줄 중간에 쓴 `#`은 주석으로 인식하지 않아 값의 일부가 되므로, 설명은 위처럼 따로 한 줄을 쓴다. 설정을 풀어 읽으면 다음과 같다.

- `[databases]`: 클라이언트가 접속할 이름(`mydb`)과 실제 PostgreSQL 주소를 잇는다.
- `pool_mode = transaction`: 풀 모드를 transaction으로 정한다. 기본값은 session이다.
- `max_client_conn = 1000`: 앱 쪽에서 받을 최대 커넥션 수(기본값 100). 늘릴 때는 운영체제의 파일 디스크립터 한도도 함께 늘린다.
- `default_pool_size = 20`: 사용자와 DB 쌍마다 PostgreSQL에 여는 서버 커넥션 수(기본값 20).

### PgBouncer의 세 가지 풀 모드

![session, transaction, statement 모드에서 서버 커넥션 하나를 클라이언트 A와 B가 나눠 쓰는 모습](/images/study-db-optimization/08-pgbouncer-modes-light.png)
![session, transaction, statement 모드에서 서버 커넥션 하나를 클라이언트 A와 B가 나눠 쓰는 모습](/images/study-db-optimization/08-pgbouncer-modes-dark.png)

| 모드 | 서버 커넥션을 돌려받는 때 | 장점 | 제약 |
|---|---|---|---|
| session(기본값) | 클라이언트가 연결을 끊을 때 | PostgreSQL 기능을 모두 쓸 수 있다 | 다중화 효과가 작다. 쉬고 있는 클라이언트도 서버 커넥션을 쥔다 |
| transaction | 트랜잭션이 끝날 때 | 다중화 효율이 가장 높다 | 세션 상태를 쓰는 기능을 쓸 수 없다(아래) |
| statement | 문장(쿼리) 하나가 끝날 때 | 가장 공격적으로 나눠 쓴다 | 여러 문장으로 된 트랜잭션을 쓸 수 없다 |

그림 맨 위의 session 모드에서는 A가 쉬는 동안에도 서버 커넥션을 붙잡아 B가 기다린다. 가운데 transaction 모드에서는 A와 B의 트랜잭션이 번갈아 같은 서버 커넥션을 쓴다. 맨 아래 statement 모드는 문장 단위로 번갈아 쓴다.

Transaction 모드에서는 SET, PREPARE 같은 세션 레벨 명령어를 사용할 수 없다는 제약이 있다. 같은 클라이언트의 다음 트랜잭션이 다른 서버 커넥션, 곧 다른 PostgreSQL 세션에서 실행될 수 있기 때문이다. 세션에 남긴 상태는 다음 트랜잭션에서 사라지거나, 같은 서버 커넥션을 이어받은 다른 클라이언트에게 새어 나간다. 식당 비유로는 식사 도중 자리를 비우면 다음에는 다른 테이블에 앉게 되어, 앞 테이블에 두고 온 물건이 없거나 다른 손님 손에 들어가는 셈이다.

### transaction 모드에서 못 쓰는 기능 (심화)

::: info 처음 읽는다면
이 절은 PgBouncer transaction 모드를 실제로 도입할 때 점검할 기능 목록이다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

PgBouncer 공식 문서에서 transaction 모드에 "Never"로 표시된 기능과 대안은 다음과 같다.

| 기능 | 왜 깨지나 | 대안 |
|---|---|---|
| 세션 단위 `SET`, `RESET` | 바꾼 설정이 다른 클라이언트에게 새거나 사라진다 | 트랜잭션 안에서 `SET LOCAL`을 쓴다. 접속할 때 정하는 시작 파라미터(client_encoding, DateStyle, TimeZone, application_name 등)는 PgBouncer가 추적해 맞춰 준다 |
| `LISTEN` | 알림을 받을 세션이 하나로 고정되지 않는다 | 알림 전용 커넥션은 PostgreSQL에 직접 붙거나 session 풀로 연결한다 |
| `WITH HOLD` 커서 | 트랜잭션이 끝나도 남는 커서는 세션에 묶인다 | 트랜잭션 안에서 끝나는 커서를 쓴다 |
| SQL 문 `PREPARE`, `DEALLOCATE` | 다른 세션에는 준비된 문장이 없다 | 드라이버의 프로토콜 수준 prepared statement를 쓴다(아래) |
| `PRESERVE ROWS`, `DELETE ROWS` 임시 테이블 | 세션에 묶인 임시 테이블이다 | `ON COMMIT DROP` 임시 테이블을 쓴다 |
| 세션 수준 어드바이저리 락 | 락이 세션에 묶인다 | 트랜잭션이 끝나면 풀리는 `pg_advisory_xact_lock`을 쓴다 |
| `LOAD` 문 | 세션에 확장 모듈을 올린다 | 서버 설정으로 올린다 |

어드바이저리 락(advisory lock)은 테이블 행이 아니라 애플리케이션이 정한 숫자에 거는 PostgreSQL의 락이다. 여러 서버가 같은 작업을 동시에 하지 않게 막는 용도로 쓴다.

### prepared statement와 PgBouncer

prepared statement는 SQL을 미리 서버에 준비(파싱)해 두고 값만 바꿔 여러 번 실행하는 방식이다. JDBC 드라이버는 같은 SQL을 여러 번 실행하면 서버에 이름 붙은 prepared statement를 만들어 재사용한다. PgJDBC는 같은 `PreparedStatement`를 다섯 번째 실행할 때부터 그렇게 한다(`prepareThreshold`, 기본 5).

문제는 이 준비된 문장이 서버 세션에 저장된다는 점이다. transaction 모드에서 다음 실행이 다른 서버 커넥션으로 가면, 그 세션에는 그런 이름의 문장이 없어 `prepared statement "S_1" does not exist` 같은 오류가 났다.

- PgBouncer 1.21.0(2023년 10월)부터 프로토콜 수준의 이름 붙은 prepared statement를 지원한다. `max_prepared_statements`를 0보다 크게 두면 PgBouncer가 클라이언트마다 다른 문장 이름을 자기 내부 이름으로 바꿔 추적하고, 다른 서버 커넥션으로 가면 그 커넥션에 문장을 먼저 준비해 준다.
- 1.24.0(2025년 1월)부터 `max_prepared_statements` 기본값이 200이라 따로 켜지 않아도 된다.
- 이 기능은 드라이버가 프로토콜로 보내는 prepared statement만 다룬다. SQL 문으로 쓰는 `PREPARE`, `EXECUTE`는 그대로 PostgreSQL에 넘길 뿐 추적하지 않는다.
- 옛 PgBouncer를 써야 한다면 PgJDBC 접속 URL에 `prepareThreshold=0`을 붙여 서버 쪽 prepared statement를 끈다.

```
jdbc:postgresql://pgbouncer-host:6432/mydb?prepareThreshold=0
```

PostgreSQL 앞의 커넥션 풀러로는 PgBouncer가 가장 널리 쓰이고, 클라우드에서는 AWS RDS Proxy 같은 관리형 풀러도 쓴다.

### ProxySQL 읽기 분산

ProxySQL은 MySQL용 프록시 서버로 읽기 쿼리를 레플리카로 자동 분산하는 기능이 핵심이다. 프록시(proxy)는 "대리인"이라는 뜻으로, 애플리케이션 대신 DB에 접속해 쿼리를 받아 넘기는 중간 서버다. ProxySQL도 자체 커넥션 풀을 가지고 있어 많은 앱 커넥션을 적은 수의 MySQL 커넥션으로 나눠 쓴다.

ProxySQL은 MySQL 서버들을 hostgroup(번호를 붙인 서버 묶음)으로 나누고, 쿼리 규칙 표(`mysql_query_rules`)에 따라 쿼리를 보낼 hostgroup을 고른다. 아래 예에서 10번은 프라이머리(쓰기), 20번은 레플리카(읽기)다. 프라이머리는 예전에 마스터(Master)라고 불렀다.

```sql
-- ProxySQL 읽기 분산 규칙 설정
INSERT INTO mysql_query_rules (rule_id, active, match_pattern, destination_hostgroup)
VALUES
    (1, 1, '^SELECT.*FOR UPDATE', 10), -- 쓰기 마스터로
    (2, 1, '^SELECT',            20);  -- 읽기 레플리카로

-- 맞은 규칙에서 검사를 멈추게 한다 (apply 기본값은 0)
UPDATE mysql_query_rules SET apply = 1 WHERE rule_id IN (1, 2);

-- 실행 중인 설정에 적용하고 디스크에 저장한다
LOAD MYSQL QUERY RULES TO RUNTIME;
SAVE MYSQL QUERY RULES TO DISK;
```

- 규칙은 `rule_id` 순서로 검사한다. `match_pattern`은 쿼리 문장에 맞춰 보는 정규식이다.
- `SELECT ... FOR UPDATE`(읽으면서 그 행에 배타 락을 거는 쿼리)는 락을 걸어야 하므로 프라이머리로 보낸다. 그래서 일반 SELECT 규칙보다 앞(rule_id 1)에 둔다.
- `apply = 1`은 "이 규칙에 맞으면 뒤 규칙은 보지 않는다"는 뜻이다. 기본값 0이면 맞은 뒤에도 다음 규칙을 계속 검사하고, 뒤에서 맞은 규칙이 목적지를 덮어쓴다. 그래서 apply를 켜지 않으면 `SELECT ... FOR UPDATE`가 2번 규칙(`^SELECT`)에도 맞아 레플리카로 가 버린다. 처음부터 INSERT에 `apply` 컬럼을 넣어도 된다.
- 어떤 규칙에도 맞지 않는 INSERT, UPDATE, DELETE는 사용자 설정(`mysql_users`)의 `default_hostgroup`으로 간다. 이 값을 프라이머리 hostgroup(10)으로 둔다.
- ProxySQL 설정은 메모리, 실행 중(runtime), 디스크 세 층으로 나뉜다. 표에 넣기만 해서는 적용되지 않고, `LOAD ... TO RUNTIME`으로 적용하고 `SAVE ... TO DISK`로 저장한다.

![ProxySQL이 쓰기와 SELECT FOR UPDATE는 프라이머리로, 일반 SELECT는 레플리카로 보낸다](/images/study-db-optimization/08-proxysql-light.png)
![ProxySQL이 쓰기와 SELECT FOR UPDATE는 프라이머리로, 일반 SELECT는 레플리카로 보낸다](/images/study-db-optimization/08-proxysql-dark.png)

ProxySQL 공식 문서는 이렇게 모든 SELECT를 정규식 하나로 레플리카에 보내는 규칙을 운영에 그대로 쓰지 말라고 경고한다. 트랜잭션, 세션 상태, 일관성 문제가 생기기 때문이다. 예를 들어 방금 쓴 데이터를 바로 읽는 SELECT가 레플리카로 가면 복제 지연 때문에 옛 값을 읽는다. 복제 지연은 [데이터베이스 55장](/study/database/55-replication)에서 다룬다. 공식 문서는 정규식보다 다이제스트(`match_digest`, 값만 다른 쿼리를 하나의 모양으로 묶은 것)로 규칙을 만들고, 레플리카로 보낼 쿼리를 하나씩 골라 정하라고 권한다.

### 커넥션 풀러가 필요한 상황

| 상황 | 이유 | 권장 솔루션 |
|------|------|------------|
| Serverless (Lambda, Cloud Run) | 함수 인스턴스 수가 수천 개로 급증 | PgBouncer, RDS Proxy |
| PHP (Apache MPM Prefork) | 프로세스마다 커넥션 풀 불가 | PgBouncer |
| 마이크로서비스 다수 인스턴스 | 총 커넥션이 DB 한계 초과 | PgBouncer, ProxySQL |
| MySQL 읽기 트래픽 분산 필요 | 레플리카로 SELECT 자동 라우팅 | ProxySQL |

표에 나온 말을 풀면 다음과 같다.

- 서버리스(Serverless): 서버를 직접 띄워 두지 않고, 요청이 올 때마다 함수 실행 환경이 자동으로 늘고 줄어드는 방식이다. AWS Lambda, Google Cloud Run이 대표적이다.
- Apache MPM Prefork: 요청마다 별도 프로세스가 처리하는 Apache 웹 서버의 동작 방식이다. 프로세스끼리 메모리를 나누지 않으므로 하나의 풀을 함께 쓸 수 없다.
- RDS Proxy: AWS가 운영해 주는 관리형 커넥션 풀러다.

Serverless 환경에서는 함수 인스턴스가 수천 개로 늘어날 수 있어 각 인스턴스가 커넥션을 최소 1개라도 유지하면 DB 커넥션 한계를 즉시 초과한다. AWS RDS Proxy나 PgBouncer를 반드시 앞에 배치해야 한다.

::: tip 핵심 정리
- DB 커넥션 생성은 TCP 핸드셰이크, 인증 등 수십~수백ms가 소요된다. 같은 머신 안에서도 쿼리 한 번의 약 100배다. 커넥션 풀로 미리 생성해 재사용한다.
- HikariCP 최적 풀 크기 공식: `(core_count * 2) + effective_spindle_count`. 4코어에 디스크 1개인 서버는 약 10개다. 풀 크기를 줄이면 응답 시간이 극적으로 개선될 수 있다.
- 풀이 고갈되면 connectionTimeout(기본 30초)까지 기다린 뒤 예외가 난다. 풀을 키우기 전에 누수와 커넥션을 오래 쥐는 코드부터 찾는다.
- `leak-detection-threshold` 설정으로 미반환 커넥션의 발생 위치를 스택 트레이스로 확인한다. maxLifetime은 DB와 네트워크 장비가 끊는 시간보다 몇 초 짧게 잡는다.
- 마이크로서비스 환경에서 총 커넥션 수(인스턴스 × 풀)가 DB 한계를 초과하면 PgBouncer를 앞단에 배치한다. transaction 모드에서는 세션 상태를 쓰지 않는다.
:::

## 다음 챕터

- 다음: [9장 DB 마이그레이션](/study/db-optimization/09-migration)
