# 데이터베이스 다시 쓰기용 사실 자료

조사일: 2026-12-24. 실습 기준 판: **MySQL 8.4.13, PostgreSQL 18.7**. 지금 나온 최신 판: MySQL 9.7.4(LTS)와 26.10.0, PostgreSQL 19.0. 장 번호는 새 목차(`toc.md`, 68장)를 따른다.

## 0. 새 장마다 볼 곳
A는 지금의 사실, B는 빠진 주제와 목차, C는 잘못 알려진 것, D는 실습 출력이다.

| 장 | 볼 절 | 꼭 가져갈 것 |
|---|---|---|
| 01 | A7, A8 | 순위는 재는 방법에 따라 1등이 다르다 |
| 02 | A1, A4, A17 | 설치할 판은 8.4와 18. 최신 LTS 9.7과 PostgreSQL 19가 있다고 한 줄 적는다 |
| 03 | A7~A10, C40, C41, C44 | 제품마다 판, 라이선스, 트랜잭션. MySQL 커뮤니티판의 VECTOR는 저장만 된다 |
| 04 | B3 | 시험에서는 시스템 카탈로그를 "데이터 사전"이라고도 부른다 |
| 05 | B3 | 차수, 카디널리티 같은 시험 용어 |
| 06 | A3, C16, C17, D14 | 8.4에서 컬럼 옆에 적은 `REFERENCES`는 조용히 무시된다 |
| 07 | A2, C18~C20, D15~D17, B4 | "운영 중에 고칠 때"는 락을 배우기 전이라 경고만 적는다 |
| 08 | C10~C13, D10, D11 | utf8mb4에서는 VARCHAR(63)과 (64) 사이가 경계다 |
| 09 | C14, D12 | 시간대와 TIMESTAMP의 끝 |
| 10 | A2, A5, C4, C15~C17, D4, D13, D14 | NOT ENFORCED, 겹치지 않는 기간 제약(PostgreSQL 18) |
| 11 | D3 | 바뀐 것은 없다. LIKE의 앞쪽 `%`는 37장에서 다시 만난다 |
| 12 | C3~C5, D3~D5 | NULL 비교의 실제 결과 |
| 13 | C6, C7, C26, D6, D7, D23, B4 | 건너뛸 행도 읽는다. 인덱스 이야기는 36장으로 넘긴다 |
| 14 | A3 | `MD5()`와 `SHA1()`은 9.6부터 따로 설치해야 한다 |
| 15 | A5, A6, D32, B2 | `RETURNING old, new`(18), `ON CONFLICT DO SELECT`(19), 대량 처리 |
| 16 | C1, C7, D1, D7, B3 | `COUNT(1)`은 빠르지 않다. 소계(ROLLUP)는 실기에 나온다 |
| 17 | C9, D9 | JOIN 한 번에 0.18ms인 예 |
| 18 | C9 | JOIN에서 틀리기 쉬운 것 |
| 19 | B2 | 집합 연산. 시험 범위다 |
| 20 | C8, D8 | IN 서브쿼리와 EXISTS의 계획이 똑같이 나온다 |
| 21 | A6, C5, D5, D8 | PostgreSQL 18의 NOT IN은 안티 조인이 되지 않는다. 19부터 된다 |
| 22 | B2 | 계층 데이터를 담는 방법과 잇는다 |
| 23 | B3 | 정보처리기사 실기의 단골 |
| 24 | A6 | `IGNORE NULLS`(PostgreSQL 19) |
| 25 | C22, D19 | `REFRESH ... CONCURRENTLY`에는 유일 인덱스가 있어야 한다 |
| 26 | A3, C21, D18, D31, B3 | 연쇄 삭제는 트리거를 부르지 않는다. 이벤트와 커서와 예외 처리가 빠졌다 |
| 27 | B2, B3 | SQL의 UNION, INTERSECT, EXCEPT와 짝지으려면 그 앞에서 배워야 한다 |
| 28 | B3 | 데이터 모델의 세 요소, 데이터 표준화 |
| 29 | B2 | 상속과 계층 구조, 소프트 삭제 |
| 30 | B3 | 함수 종속의 추론 규칙(암스트롱) |
| 31 | B3 | 시험에서 가장 많이 묻는 장. 바뀐 것은 없다 |
| 32 | B3 | CRUD 매트릭스, 물리 모델의 품질 기준 |
| 33 | A2, A3, A5, A17, B3 | InnoDB 기본값이 8.4에서 크게 바뀌었다. 체인지 버퍼는 9.5에서 다시 켜졌다 |
| 34 | B4, D24 | EXPLAIN의 세 칸(type, key, rows)만 여기서 먼저 알려 준다 |
| 35 | C27, C28, D24, D25 | 기본 키 타입에 따른 크기와 시간 |
| 36 | C2, C24, D2, D21 | 스킵 스캔은 MySQL과 PostgreSQL의 조건이 다르다 |
| 37 | C3, C17, C23, D3, D20, D24 | 인덱스가 풀 스캔보다 세 배 느린 예 |
| 38 | C25, D22 | InnoDB에서 `USING HASH`는 B-Tree가 된다 |
| 39 | A10, C44 | pgvector 1.0 |
| 40 | A3, A6, D20 | **옵티마이저가 느린 길을 고른 실제 예**. 힌트의 새 소식(`pg_plan_advice`) |
| 41 | A3, D1, D2, D20 | **9.5부터(9.7 LTS 포함) `EXPLAIN`의 기본 출력이 표가 아니라 트리다** |
| 42 | A5, C29, D20, D26 | PostgreSQL 18은 BUFFERS가 저절로 나온다 |
| 43 | C9, D8, D9 | 조인 방식이 드러나는 실제 계획 |
| 44 | B2, D20, D23 | N+1을 여기서 한 절로 다루고 다른 스터디로 잇는다 |
| 45 | C35, D30, B3 | 오류가 난 뒤의 트랜잭션은 두 DBMS가 다르다. 시험의 "트랜잭션의 상태" |
| 46 | A2, B3 | 지연 갱신, 즉시 갱신, 그림자 페이징이 옛 글과 목차에 모두 없다 |
| 47 | C30, D27, A17 | 현상만 말하고 막는 장치는 48, 49장에 맡긴다 |
| 48 | A6, C19, C32, D16, D27 | 지워도 파일은 줄지 않는다. PostgreSQL 19의 `REPACK` |
| 49 | A6, C32, C33, D27, D29 | 인덱스가 없는 UPDATE가 1,000행을 모두 잠근다 |
| 50 | C34, A17 | 데드락은 다시 시도하면 되는 일이다 |
| 51 | A11, D28 | CockroachDB의 기본 격리 수준은 SERIALIZABLE이다 |
| 52 | C31, D28 | 트랜잭션으로 묶어도 재고가 틀리는 실제 출력 |
| 53 | A12 | Redis 공식 문서의 락 명령, 번호표(fencing token) |
| 54 | A15, C36, D33 | HikariCP 7.1.0, 기본값, 가상 스레드 |
| 55 | A2, A6, C37, D34 | 복제 용어, "방금 쓴 값 읽기"를 돕는 명령 둘 |
| 56 | B4 | 바뀐 것은 없다. 62장과 겹치지 않게 나눈다 |
| 57 | A14, C37, C38 | 옛 글이 없다. A14를 뼈대로 쓴다 |
| 58 | A14 | 시점 복구의 지금 절차 |
| 59 | A16, B3 | DAC, MAC, RBAC는 시험 범위다 |
| 60 | A16, C42 | 인젝션 |
| 61 | A3, A16, C42, C43 | OWASP의 지금 값, TDE |
| 62 | A11, B2, B3 | 분산 DB의 투명성, 여러 서버에서 겹치지 않는 번호 만들기 |
| 63 | A11, A12, C39 | Raft와 Paxos를 쓰는 제품 표 |
| 64 | A12 | 아웃박스의 공식 설명, 중복 전달 |
| 65 | A13, B3 | 데이터 전환과 정제는 시험 범위다 |
| 66 | A12, A13 | 창고와 CDC |
| 67 | A13, B3 | 소계와 총계, 컬럼 저장소 |
| 68 | B1 | 면접 주제 표로 빠진 것이 없는지 본다 |

### 읽는 법
- **실습**은 위 판의 서버에서 직접 돌린 결과이고 D절에 출력이 있다. 표는 주문 30만 행, 회원 3만 행이다. 시간은 여럿이 함께 쓰는 가상 머신에서 한 번 잰 값이라 **비율만** 본다. 글에 옮길 때는 `shop`에서 다시 돌린다.
- 출처 줄임말: [MY84 이름]은 `https://dev.mysql.com/doc/refman/8.4/en/이름.html`(MY97, MY2610도 같은 꼴), [RN 9.5.0]은 `https://dev.mysql.com/doc/relnotes/mysql/9.5/en/news-9-5-0.html` 꼴, [PG18 이름]은 `https://www.postgresql.org/docs/18/이름.html`, [PGRN18]과 [PGRN19]는 `https://www.postgresql.org/docs/release/18.0/`과 `.../19.0/`이다.
- "태그"는 공식 저장소에서 `git ls-remote --tags`로 본 것이다(2026-12-24).
- "보조"는 공식이 아닌 출처, "불일치"와 "미확인"은 E절에 모았다.

## 1. 여러 장이 함께 정해야 할 것
1. **예제의 기준 판.** 실습은 8.4와 18이지만 최신은 9.7 LTS(2026-04-21)와 19(2026-11-19)다. 본문은 8.4와 18로 쓰고, 결과가 달라지는 자리에만 "9.7에서는", "19에서는"을 적는 것을 권한다. 이 목차에 걸리는 자리는 아래와 같다.

| 자리 | 8.4 / 18 | 9.7 / 19 | 장 |
|---|---|---|---|
| `EXPLAIN`의 기본 출력 | 표(TRADITIONAL) | 트리. 표로 보려면 `EXPLAIN FORMAT=TRADITIONAL` | 36~44 |
| 컬럼 옆의 `REFERENCES` | 무시된다 | 외래 키가 된다(9.0부터) | 06, 10 |
| `MD5()`, `SHA1()` | 그냥 된다 | 컴포넌트를 설치해야 한다(9.6부터) | 14, 60 |
| 연쇄 삭제와 트리거 | 부르지 않는다 | 부르게 할 수 있다(기본은 꺼짐) | 26 |
| 연쇄 삭제와 바이너리 로그 | 자식 행의 변경이 남지 않는다 | 남는다(9.6부터) | 55, 66 |
| 체인지 버퍼 | 꺼짐(`none`) | 켜짐(`all`) | 33 |
| PostgreSQL의 `NOT IN` | 안티 조인이 안 된다 | NULL이 없다고 증명되면 된다 | 21, 43 |
| PostgreSQL의 JIT | 켜짐 | 꺼짐 | 42 |
| PostgreSQL의 `log_lock_waits` | 꺼짐 | 켜짐 | 49, 50 |

2. **ROLLBACK, 인덱스, EXPLAIN은 정의되기 전에 쓰인다.** 앞당겨 알려 줄 자리를 B4에 적었다.
3. **팬텀을 설명하는 장이 넷이다**(44, 45, 46, 48). 나누는 법을 B4에 적었다.

## A. 지금의 사실
### A1. MySQL의 판과 지원
| 줄 | 종류 | 첫 판 | 지금 판 | 지원 |
|---|---|---|---|---|
| 8.0 | 옛 방식 | 2018-04-19 | 8.0.46 (2026-04-21, 마지막) | 2026-04-21에 끝나 Sustaining Support(새 수정 없음)로 넘어갔다 |
| 8.4 | LTS | 2024-04-30 | 8.4.13 (2026-10-20) | 기본 2029-04-30, 연장 2032-04-30 (날짜는 보조) |
| 9.0~9.6 | 혁신판 | 2024-07-01~2026-01-20 | | 모두 끝났다 |
| 9.7 | **LTS** | 2026-04-21 | 9.7.4 (2026-10-20) | 기본 2031-04-30, 연장 2034-04-30 (날짜는 보조) |
| 26.7 | 혁신판 | 2026-07-28 | 26.7.1 (2026-08-18) | 26.10이 나오며 끝났다 |
| 26.10 | 혁신판 | 2026-10-20 | 26.10.0 | 다음 혁신판이 나올 때까지 |

- 출처: 8.0의 종료 https://www.mysql.com/support/eol-notice.html , 판의 날짜는 릴리스 노트, 지원 종료일은 https://endoflife.date/mysql (보조. 오라클의 지원 정책 PDF는 자동 요청을 거절한다)
- LTS는 기본 지원 5년에 연장 지원 3년이고, 혁신판은 다음 혁신판이 나올 때까지만 지원한다([MY2610 mysql-releases]).
- **판 번호를 매기는 방식이 바뀌었다.** 9.7이 옛 방식의 마지막이고, 26.7.0(2026년 7월)부터 `연도.달.패치`로 적는다. 번호만 보고 LTS인지 알 수 없다. LTS는 첫 판의 `연도.달`을 끝까지 쓰고 셋째 자리만 올린다([MY2610 mysql-releases], [RN 26.7.0]).
- 올리는 길: 8.0 → 8.4 → 9.7 → 26.x. LTS를 건너뛸 수 없다. 옛 방식의 판 가운데 26.x로 바로 갈 수 있는 것은 9.7뿐이다(같은 문서).
- 다음 LTS는 28.4(2028년 4월)로 계획돼 있다. 매뉴얼의 예문에 28.4가 나오고, 시기는 오라클 블로그의 글이다(원문은 자동 요청을 거절해 검색 요약으로만 확인).
- 태그에 `mysql-26.10.0.1`처럼 넷째 자리가 있다. 같은 패치 판을 다시 낸 번호이고 `VERSION_WITH_UPDATE()`로 본다. `VERSION()`은 셋째 자리까지만 낸다([MY84 mysql-nutshell]).
- RDS for MySQL은 8.0의 표준 지원을 2026-07-31에 끝냈고 9.7도 지원한다. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/MySQL.Concepts.VersionMgmt.html

### A2. MySQL 8.4에서 바뀐 것 (8.0과 견주어)
출처는 모두 [MY84 mysql-nutshell]. "실습"은 서버에서 값을 읽었다는 뜻이다.

| 갈래 | 바뀐 것 | 장 |
|---|---|---|
| 인증 | `mysql_native_password`가 기본으로 꺼져 있다(실습: `DISABLED`). 9.0에서는 아예 없어졌다. `default_authentication_plugin`은 없어지고 `authentication_policy`를 쓴다. 기본은 `caching_sha2_password` | 02, 55 |
| InnoDB 기본값 | `innodb_change_buffering` all → **none**, `innodb_adaptive_hash_index` ON → **OFF**, `innodb_io_capacity` 200 → **10000**, `innodb_log_buffer_size` 16 → **64MiB**, 리눅스의 `innodb_flush_method` fsync → **O_DIRECT**(모두 실습) | 31, 43 |
| 메모리 임시 표 | `temptable_max_ram`이 1GiB 고정에서 전체 메모리의 3%(1~4GiB)로 | 40 |
| 복제 문장 | 아래 표. 옛 문장은 폐기 예고가 아니라 **문법 오류**다(D34) | 52, 54 |
| 바이너리 로그 | `binlog_transaction_dependency_tracking`이 없어지고 언제나 WRITESET으로 동작한다. `expire_logs_days`가 없어졌다. 대신 `binlog_expire_logs_seconds`(기본 2,592,000초, 30일) | 52, 54 |
| 히스토그램 | `ANALYZE TABLE ... UPDATE HISTOGRAM ON 컬럼 WITH 16 BUCKETS AUTO UPDATE`(실습). 적지 않으면 MANUAL이라 저절로 갱신되지 않는다 | 37 |
| 외래 키 | 유일하지 않은 컬럼을 가리키는 외래 키를 막는다. `restrict_fk_on_non_standard_key=ON`(D14) | 06, 09 |
| 없어진 도구 | `mysqlpump`, `mysql_upgrade`, `mysql_ssl_rsa_setup` | 54 |
| 자동 번호 | `FLOAT`와 `DOUBLE` 컬럼에는 `AUTO_INCREMENT`를 붙일 수 없다 | 08, 24 |
| 새 예약어 | `MANUAL`, `PARALLEL`, `QUALIFY`, `TABLESAMPLE`. 컬럼 이름으로 쓰던 것은 백틱으로 감싼다 | 07 |

| 옛 문장(8.4에서 오류) | 지금 문장 |
|---|---|
| `SHOW MASTER STATUS` | `SHOW BINARY LOG STATUS` |
| `CHANGE MASTER TO MASTER_HOST=...` | `CHANGE REPLICATION SOURCE TO SOURCE_HOST=...` |
| `START SLAVE`, `STOP SLAVE` | `START REPLICA`, `STOP REPLICA` |
| `SHOW SLAVE STATUS` | `SHOW REPLICA STATUS` |
| `RESET MASTER` | `RESET BINARY LOGS AND GTIDS` |
| `PURGE MASTER LOGS` | `PURGE BINARY LOGS` |

### A3. MySQL 9.0부터 26.10까지 바뀐 것
| 판 | 바뀐 것 | 출처 | 장 |
|---|---|---|---|
| 9.0 | `VECTOR` 타입. 4바이트 실수의 줄이고 기본 2,048개, 최대 16,383개. **어떤 키로도 쓸 수 없고** 같은지만 비교한다. 거리를 재는 `DISTANCE()`는 HeatWave와 MySQL AI에만 있다(26.10에서도 그렇다) | [RN 9.0.0], [MY2610 vector], [MY2610 vector-functions] | 03, 36 |
| 9.0 | JavaScript 저장 프로그램. MLE 컴포넌트가 필요하고 이 컴포넌트는 **Enterprise Edition**에 들어 있다 | [MY2610 stored-routines-js], [MY2610 mle-component] | 24 |
| 9.0 | 컬럼 옆의 `REFERENCES 표(컬럼)`이 진짜 외래 키가 된다. 컬럼을 빼면 부모의 기본 키를 가리킨다 | [RN 9.0.0] | 06, 09 |
| 9.4, 9.6 | `MD5()`와 `SHA1()`이 폐기 예고(9.4)를 거쳐 `classic_hashing` 컴포넌트로 옮겨졌다(9.6). 설치하지 않으면 못 쓴다 | [RN 9.4.0], [RN 9.6.0] | 13, 56 |
| **9.5** | **`explain_format`의 기본이 TRADITIONAL에서 TREE로, `explain_json_format_version`이 1에서 2로** | [RN 9.5.0], [MY97 server-system-variables] | 38, 39 |
| 9.5 | `innodb_change_buffering`이 다시 `all`(최대 크기는 9.4부터 버퍼 풀의 5%) | [RN 9.5.0], [RN 9.4.0] | 31 |
| 9.5 | `caching_sha2_password_digest_rounds` 5,000 → 10,000. 반동기 복제의 옛 플러그인(`semisync_master`, `semisync_slave`)이 없어졌다 | [RN 9.5.0] | 52, 56 |
| 9.6 | 외래 키 검사와 연쇄 동작을 InnoDB가 아니라 SQL 계층이 한다. 그래서 **연쇄로 지워진 자식 행도 바이너리 로그에 남는다**. 8.4에서는 남지 않고 복제본의 InnoDB가 스스로 지운다. 옛 방식으로 되돌리는 변수는 `innodb_native_foreign_keys` | [RN 9.6.0], [MY97 create-table-foreign-keys], [MY84 innodb-and-mysql-replication] | 09, 52, 60 |
| 9.7 | 연쇄 동작이 트리거를 부르게 하는 `enable_cascade_triggers`(기본 OFF). 새 하이퍼그래프 옵티마이저가 커뮤니티판에 들어왔다(기본 off). 비밀번호를 PBKDF2(SHA-512)로 저장할 수 있다 | [RN 9.7.0], [MY97 switchable-optimizations] | 24, 37, 56 |
| 26.7 | 스레드 풀이 커뮤니티판에 들어왔다. 복제의 새 적용기(Change Stream Applier)를 골라 쓸 수 있다. TLS에 양자내성 키 교환 | [RN 26.7.0] | 51, 52, 56 |
| 26.10 | 보안 키로 접속하는 WebAuthn 인증이 커뮤니티판에 들어왔다. 서버 안에서 도는 REST 서비스 컴포넌트가 생겼다 | [RN 26.10.0] | 55 |

- 그대로인 기본값(9.7과 26.10의 매뉴얼): 격리 수준 REPEATABLE-READ, `max_connections` 151, `innodb_lock_wait_timeout` 50초, `innodb_buffer_pool_size` 128MiB, 데드락 감지 켜짐, `innodb_flush_log_at_trx_commit` 1, 적응형 해시 인덱스 OFF([MY97 innodb-parameters]).

### A4. PostgreSQL의 판과 지원
| 판 | 지금 | 첫 출시 | 지원 끝 |
|---|---|---|---|
| 19 | 19.0 | 2026-11-19 | 2031-11-19 |
| 18 | 18.7 | 2025-09-25 | 2030-11-14 |
| 17 | 17.12 | 2024-09-26 | 2029-11-08 |
| 16 | 16.16 | 2023-09-14 | 2028-11-09 |
| 15 | 15.20 | 2022-10-13 | 2027-11-11 |
| 14 | 14.25 | 2021-09-30 | 2026-11-12에 끝났다 |

해마다 큰 판이 하나 나오고 5년 동안 고쳐 준다. https://www.postgresql.org/support/versioning/

### A5. PostgreSQL 18에서 바뀐 것 ([PGRN18])
| 바뀐 것 | 실습에서 본 것 | 장 |
|---|---|---|
| 비동기 I/O. 순차 스캔, 비트맵 스캔, VACUUM이 여러 읽기를 한꺼번에 부탁한다 | `io_method=worker`, `io_workers=3`, `effective_io_concurrency=16` | 31 |
| B-Tree 스킵 스캔 | 앞 컬럼 조건이 없어도 `Index Searches: 6`으로 찾았다(D21) | 34 |
| `uuidv7()`. 시간 순서대로 커지는 UUID | D32, 크기는 D24 | 33 |
| 생성 컬럼의 기본이 VIRTUAL(읽을 때 계산). 저장하려면 `STORED` | 가상 생성 컬럼에는 인덱스를 만들 수 없다(D32) | 07, 09 |
| `EXPLAIN ANALYZE`에 BUFFERS가 저절로 나온다 | `Buffers: shared hit=10 read=11` | 39 |
| `RETURNING`에서 `old`와 `new` | D32 | 14 |
| 기간이 겹치지 않게 하는 `PRIMARY KEY (house, during WITHOUT OVERLAPS)`와 외래 키의 `PERIOD`. 정수 컬럼과 섞으려면 `btree_gist` 확장이 있어야 한다 | 겹치는 임대를 거절했다(D32) | 09 |
| CHECK와 외래 키를 `NOT ENFORCED`로 둘 수 있다 | | 09 |
| 새 클러스터의 데이터 체크섬이 기본으로 켜진다 | `data_checksums=on` | 31, 54 |
| MD5 비밀번호 폐기 예고, OAuth 인증 추가 | `password_encryption=scram-sha-256` | 55, 56 |
| `pg_upgrade`가 통계를 남긴다 | | 37 |

- 구체화된 뷰는 19에서도 저절로 갱신되지 않는다. `REFRESH MATERIALIZED VIEW`를 불러야 한다([PG18 sql-refreshmaterializedview], D19).

### A6. PostgreSQL 19에서 바뀐 것 ([PGRN19])
| 바뀐 것 | 장 |
|---|---|
| `REPACK` 명령이 `VACUUM FULL`과 `CLUSTER`를 대신한다. `REPACK (CONCURRENTLY)`는 읽기와 쓰기를 막지 않고 테이블을 다시 쓴다. 옛 명령도 남아 있다 | 33, 45 |
| 복제본에서 `WAIT FOR LSN '...'`으로 그 지점까지 따라오기를 기다린다. 방금 쓴 값을 읽는 문제의 공식 답이다. 문법은 https://www.postgresql.org/docs/19/sql-wait.html | 52 |
| `wal_level=replica`에서도 재시작 없이 논리 복제가 켜진다. 시퀀스 값도 복제한다 | 52 |
| NULL이 없다고 증명되면 `NOT IN`을 안티 조인으로 바꾼다 | 19, 40 |
| 윈도우 함수의 `IGNORE NULLS`(lead, lag, first_value, last_value, nth_value) | 22 |
| `INSERT ... ON CONFLICT DO SELECT ... RETURNING`. 있으면 그 행을 돌려준다 | 14 |
| `pg_plan_advice`와 `pg_stash_advice` 확장. 옵티마이저의 선택을 적어 두고 되풀이하게 하는 공식 모듈이라, 다른 DBMS의 힌트와 비슷한 일을 한다 | 37 |
| JIT가 기본으로 꺼졌다. `EXPLAIN ANALYZE`에 `IO` 옵션이 생겼다 | 39 |
| `log_lock_waits`가 기본으로 켜졌다 | 46, 47 |
| 외래 키 검사가 빨라졌다. 자동 VACUUM이 인덱스를 나란히 치우고, 급한 테이블부터 고른다 | 09, 45 |
| 큰 값의 압축 기본이 pglz에서 lz4로, `max_locks_per_transaction`이 64에서 128로 | 31, 46 |
| MD5 비밀번호로 접속하면 경고한다. RADIUS 인증이 없어졌다 | 55 |

### A7. 다른 관계형 제품의 지금 판
| 제품 | 지금 | 출처 |
|---|---|---|
| MariaDB | 최신 LTS는 12.3(2026-05-28 정식, 커뮤니티 지원 2029-06-12까지). 짧게 지원하는 판은 13.2(2026-11) | https://mariadb.org/about/#maintenance-policy |
| SQLite | 3.55.0 (2026-12-07) | https://www.sqlite.org/changes.html |
| Oracle | Oracle AI Database 26ai. 2026년 1월에 리눅스 x86-64 설치판이 나왔다(23.26.1). 이름은 26ai인데 내부 번호는 23.26이다 | https://www.dbta.com/Editorial/News-Flashes/Oracle-AI-Database-26ai-for-Linux-x86-64-On-Premises-Platforms-Is-Now-Generally-Available-173339.aspx , https://oracle-base.com/blog/2026/01/30/oracle-ai-database-26ai-on-prem-installations/ (둘 다 보조) |
| SQL Server | SQL Server 2025(2025-11-18). 누적 업데이트 11(17.0.5065.9). 기본 지원은 2031년 1월, 연장은 2036년 1월까지 | https://learn.microsoft.com/en-us/lifecycle/products/sql-server-2025 , https://support.microsoft.com/en-us/servicing/sql/sql-server-2025/kb5005684-build-versions |

### A8. 순위 (3장의 제품 비교)
**DB-Engines, 2026년 12월, 442개 제품** (https://db-engines.com/en/ranking )

| 순위 | 제품 | 점수 | 순위 | 제품 | 점수 |
|---|---|---|---|---|---|
| 1 | Oracle | 1068.77 | 9 | IBM Db2 | 101.18 |
| 2 | MySQL | 812.88 | 10 | Apache Cassandra | 95.61 |
| 3 | Microsoft SQL Server | 689.65 | 11 | SQLite | 95.06 |
| 4 | PostgreSQL | 689.23 | 12 | Elasticsearch | 87.83 |
| 5 | MongoDB | 366.21 | 13 | MariaDB | 74.49 |
| 6 | Snowflake | 216.53 | 18 | Amazon DynamoDB | 50.25 |
| 7 | Databricks | 183.79 | 19 | Google BigQuery | 46.76 |
| 8 | Redis | 168.06 | 20 | Neo4j | 45.15 |

- 한 해 전보다 Oracle은 165.63점, MySQL은 55.62점 내렸고 PostgreSQL은 29.81점 올랐다. 3위와 4위의 차이는 0.42점이다.
- 이 점수는 검색 결과 수, 질문 수, 구인 공고, 사회관계망의 언급으로 낸 **인기**이고 설치 수가 아니다. 누리집이 직접 그렇게 밝힌다. https://db-engines.com/en/ranking_definition

**Stack Overflow 개발자 조사 2026, 지난 한 해 동안 많이 써 본 DB, 응답 12,061명, 여러 개 고르기** (https://survey.stackoverflow.co/2026/technology/data )

PostgreSQL 57.9%, SQLite 42.1%, MySQL 35.1%, Redis 28.3%, SQL Server 27.1%, MariaDB 20.3%, MongoDB 19.0%, Elasticsearch 14.8%, Oracle 9.4%, DynamoDB 9.3%, Supabase 7.7%, BigQuery 6.7%, DuckDB 5.7%, Valkey 5.0%, Snowflake 4.5%, InfluxDB 3.6%, ClickHouse 3.6%, Neo4j 2.8%, Cassandra 2.5%.

두 조사의 1등이 다르다(Oracle과 PostgreSQL). 무엇을 재는지가 다르기 때문이라고 말해 주면 좋은 예가 된다.

### A9. NoSQL과 그 밖의 제품
| 제품 | 갈래 | 지금 판(태그) | 라이선스 | 트랜잭션과 한도 |
|---|---|---|---|---|
| Redis | 키-값 | 8.12.2 | 8부터 RSALv2, SSPLv1, **AGPLv3** 가운데 고른다. 7.4는 앞의 둘, 7.2까지는 BSD | 53장의 락 |
| Valkey | 키-값 | 9.2.2 | BSD 3-Clause, 리눅스 재단 | Redis와 같은 명령 |
| MongoDB | 문서 | 9.0.9 (9.0은 2026-09-28) | SSPL(2018-10-16부터) | 문서 하나는 언제나 원자적. **여러 문서 ACID 트랜잭션**은 복제 세트와 샤드 클러스터에서 된다. 문서 하나는 16MiB까지 |
| Cassandra | 넓은 컬럼 | 5.0.9 (2026-08-07). 6.0은 alpha2 | Apache 2.0 | 비교하고 바꾸는 경량 트랜잭션을 Paxos로 한다. 여러 파티션 트랜잭션(Accord)은 6.0 알파에 있다 |
| DynamoDB | 키-값, 문서 | 관리형 | | 항목 하나 400KB, 트랜잭션 하나에 항목 100개와 4MB. ACID는 한 리전 안에서만 |
| Neo4j | 그래프 | 2026.11.0, LTS 5.26.35 | 커뮤니티판 GPLv3 | 질의 언어 Cypher는 국제 표준 GQL(ISO/IEC 39075:2024)에 거의 맞춰졌다 |
| Elasticsearch | 검색 | 9.6.0 | 소스는 AGPLv3, SSPL, ELv2 가운데 고른다. 배포판은 ELv2 | |
| OpenSearch | 검색 | 3.10.1 | Apache 2.0, 리눅스 재단(2024-09-16) | Elasticsearch에서 2021년에 갈라졌다 |
| TimescaleDB | 시계열 | 2.32.3 | Apache 2.0과 Timescale License가 섞여 있다. 회사 이름은 Tiger Data로 바뀌었다 | PostgreSQL 확장이라 트랜잭션이 그대로 된다 |
| InfluxDB 3 Core | 시계열 | 3.12.4 | MIT 또는 Apache 2.0 | SQL과 InfluxQL. 파일은 Parquet |

- **Redis와 Valkey의 경위**: 2024년 3월에 Redis가 BSD를 버리고 RSALv2와 SSPLv1로 바꿨다 → 2024-03-28에 리눅스 재단이 Redis 7.2.4를 이어받아 Valkey를 냈다(AWS, Google Cloud, Oracle, Ericsson, Snap) → 2025-05-01에 Redis 8이 AGPLv3를 더해 다시 오픈소스가 됐다. 지금은 둘 다 살아 있고 저마다 새 판을 낸다. AWS도 관리형 Valkey를 판다. https://redis.io/legal/licenses/ , https://redis.io/blog/agplv3/ , https://www.linuxfoundation.org/press/linux-foundation-launches-open-source-valkey-community , https://aws.amazon.com/elasticache/what-is-valkey/
- **Elasticsearch와 OpenSearch**: 2021년에 Apache 2.0을 버렸고, 2024년 9월에 AGPLv3를 더했다. https://www.elastic.co/pricing/faq/licensing , https://opensearch.org/about/
- 나머지 출처: https://www.mongodb.com/docs/manual/core/transactions/ , https://www.mongodb.com/docs/manual/reference/limits/ , https://www.mongodb.com/legal/licensing/community-edition , https://cassandra.apache.org/_/download.html , https://cassandra.apache.org/doc/latest/cassandra/architecture/guarantees.html , https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Constraints.html , https://neo4j.com/docs/cypher-manual/current/appendix/gql-conformance/ , https://github.com/timescale/timescaledb/blob/main/LICENSE , https://github.com/influxdata/influxdb
- DynamoDB의 격리 수준: 트랜잭션과 `GetItem`, `PutItem` 하나 사이는 직렬화 가능이고, `Query`와 `Scan`은 READ COMMITTED다. 기본 읽기는 조금 늦은 값을 줄 수 있어, 최신 값은 `ConsistentRead`로 읽는다. https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html

**무엇에 쓰나 (한 줄씩, 처음 배우는 사람에게)**: 키-값은 로그인 세션과 캐시, 문서는 상품마다 항목이 다른 상세 정보, 넓은 컬럼은 끝없이 쌓이는 기록을 여러 대에, 그래프는 추천과 관계 따라가기, 검색은 글에서 낱말 찾기, 시계열은 센서와 지표, 벡터는 뜻이 비슷한 것 찾기. 모종 가게에는 처음부터 다 필요하지 않다는 말이 먼저다.

### A10. 벡터 검색
- **pgvector 1.0.0이 2026-12-08에 나왔다.** PostgreSQL 15부터 된다. HNSW의 반복 스캔이 기본으로 켜졌고 IVFFlat의 `probes` 기본값이 `sqrt(lists)`로 바뀌었다. https://github.com/pgvector/pgvector/blob/v1.0.0/CHANGELOG.md
- 인덱스는 둘이다. **HNSW**는 여러 층의 그래프라 빠르고 정확하지만 만드는 데 오래 걸리고 메모리를 많이 쓴다. **IVFFlat**은 벡터를 묶음으로 나누고 가까운 묶음만 뒤진다.
- 차원 한도: 저장은 16,000차원까지, 인덱스는 `vector` 2,000, `halfvec` 4,000, `bit` 64,000차원까지다.
- 인덱스가 없으면 정확한 결과를, 인덱스를 만들면 **근사 결과**를 낸다. 보통 인덱스와 달리 만든 뒤에 결과가 달라질 수 있다. 처음 배우는 사람에게 가장 중요한 차이다. (이상 https://github.com/pgvector/pgvector/blob/v1.0.0/README.md )
- MySQL 커뮤니티판은 벡터를 저장만 하고 거리 함수와 인덱스가 없다(A3).
- 전용 제품은 이름만 적는다(Pinecone, Milvus, Qdrant, Weaviate). DB-Engines에서 가장 높은 것이 46위 Pinecone이다(A8).

### A11. 여러 서버에 나누는 제품과 합의 알고리즘
| 제품 | 무엇인가 | 지금 판 | 라이선스 | 알아 둘 것 |
|---|---|---|---|---|
| Vitess | MySQL 여러 대 앞에 서서 샤딩을 감춘다 | 24.0 | Apache 2.0 | 앱은 VTGate에 붙고, MySQL마다 VTTablet이 곁에 있다. 유튜브가 쓰던 것이다 |
| Citus | PostgreSQL을 샤딩하는 확장 | 15.0.0 (2026-12-04) | AGPLv3 | 나눈 표(distributed)와 모든 서버에 복사한 표(reference). PostgreSQL 17~19 |
| CockroachDB | PostgreSQL 프로토콜을 쓰는 분산 SQL | 26.4 (2026-10-26) | 24.3부터 CockroachDB Software License(오픈소스가 아니다). 매출 1천만 달러 미만은 무료 키 | 기본 격리 수준이 SERIALIZABLE. 충돌하면 40001을 받고 앱이 다시 시도한다 |
| TiDB | MySQL 프로토콜을 쓰는 분산 SQL | 8.5 LTS (8.5.8, 2026-08-27) | Apache 2.0 | `REPEATABLE READ`라고 부르지만 실제로는 스냅샷 격리다 |
| Spanner | 구글의 관리형 | | | 시각과 그 오차의 폭을 함께 알려 주는 시계 TrueTime으로 외부 일관성(실제 시간 순서와 어긋나지 않는 직렬화)을 지킨다 |
| Aurora DSQL | AWS의 관리형. PostgreSQL 호환 | 정식 2025-05-27 | | 락 대신 커밋할 때 충돌을 본다(낙관적). 격리는 REPEATABLE READ 하나. 트랜잭션 하나에 3,000행, 10MiB, 5분까지 |

- 출처: https://vitess.io/docs/24.0/overview/whatisvitess/ , https://github.com/citusdata/citus/blob/v15.0.0/CHANGELOG.md , https://docs.cockroachlabs.com/docs/releases , https://docs.cockroachlabs.com/docs/stable/licensing-faqs , https://docs.cockroachlabs.com/docs/stable/transactions , https://docs.pingcap.com/releases/tidb-self-managed/ , https://docs.pingcap.com/tidb/stable/transaction-isolation-levels/ , https://docs.cloud.google.com/spanner/docs/true-time-external-consistency , https://docs.aws.amazon.com/aurora-dsql/latest/userguide/working-with-concurrency-control.html , https://docs.aws.amazon.com/aurora-dsql/latest/userguide/CHAP_quotas.html
- **Aurora DSQL에 외래 키가 없다는 말은 옛말이다.** 시퀀스(2026-02-11), 외래 키(2026-03-05), 트리거(2026-12-17)가 차례로 들어왔다. https://docs.aws.amazon.com/aurora-dsql/latest/userguide/doc-history.html

**합의 알고리즘을 쓰는 곳**

| 알고리즘 | 쓰는 곳 | 출처 |
|---|---|---|
| Raft | etcd(쿠버네티스의 저장소) | https://etcd.io/docs/v3.6/faq/ |
| Raft | CockroachDB, TiDB의 저장소 TiKV | https://docs.cockroachlabs.com/docs/stable/architecture/replication-layer , https://docs.pingcap.com/tidb/stable/tidb-storage/ |
| Raft | Kafka의 KRaft(KIP-595) | https://cwiki.apache.org/confluence/display/KAFKA/KIP-595%3A+A+Raft+Protocol+for+the+Metadata+Quorum |
| Paxos | Spanner | https://docs.cloud.google.com/spanner/docs/whitepapers/life-of-reads-and-writes |
| Paxos 계열 | MySQL Group Replication의 통신 엔진 XCom | [MY84 group-replication-plugin-architecture] |
| Paxos | Cassandra의 경량 트랜잭션 | https://cassandra.apache.org/doc/latest/cassandra/architecture/guarantees.html |

- 과반수: 서버가 n대면 n을 2로 나눈 몫에 1을 더한 수가 살아 있어야 한다. 3대는 1대, 5대는 2대까지 잃어도 된다. **4대로 늘려도 견디는 수는 3대와 같아서** 홀수로 둔다(etcd 문서). Raft의 뜻과 그림은 https://raft.github.io/

### A12. CAP, 2PC, 사가, 아웃박스, CDC, 분산 락
- **CAP을 낸 사람이 직접 고친 말**(에릭 브루어, 2012): "셋 가운데 둘"이라는 말은 언제나 오해를 불렀다. 네트워크가 끊기는 일은 드물어서 끊기지 않았을 때는 C와 A를 포기할 까닭이 없고, 고르는 일도 시스템 전체가 아니라 작업마다 다르게 할 수 있다. https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/
- **2PC**: PostgreSQL의 `PREPARE TRANSACTION`은 앱이 직접 쓰라고 만든 것이 아니다. 준비만 하고 오래 두면 락을 쥔 채 VACUUM까지 막으므로 트랜잭션 관리자가 없으면 기능을 꺼 두라고 한다(`max_prepared_transactions=0`)([PG18 sql-prepare-transaction]). MySQL은 `XA` 문장으로 한다([MY84 xa]).
- **사가**: 단계마다 저마다의 DB에 커밋하고, 뒤에서 실패하면 앞 단계를 되돌리는 거래(보상)를 차례로 실행한다. 서로 사건을 주고받는 방식과 지휘자를 두는 방식이 있다. **격리가 없어서** 중간 상태가 남에게 보인다. https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-choreography.html , https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/saga-orchestration.html
- **아웃박스**: 한 작업이 DB와 메시지 큐 두 곳에 써야 할 때 한쪽만 성공하는 문제를 푼다. 주문 행과 "보낼 사건" 행을 **같은 트랜잭션**으로 넣고, 다른 프로세스가 사건 표를 읽어 보낸다. 같은 메시지가 두 번 갈 수 있으므로 받는 쪽이 이미 처리한 것을 기억해 두 번째를 버려야 한다. https://docs.aws.amazon.com/prescriptive-guidance/latest/cloud-design-patterns/transactional-outbox.html
- **Debezium 3.8.0**(2026-12-17): DB의 변경 로그를 읽어 카프카 등으로 보내는 CDC 도구다. 아웃박스 표를 읽어 알맞은 토픽으로 보내는 변환기가 들어 있다. https://debezium.io/releases/3.8/ , https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html
- MySQL 8.4에서는 외래 키의 연쇄 삭제가 바이너리 로그에 남지 않아 CDC가 놓친다. 9.6부터 남는다(A3). 66장의 "바뀐 것만"에 넣을 만한 함정이다.
- **분산 락**: Redis 문서의 한 대짜리 락은 `SET 이름 무작위값 NX PX 30000`이고, 풀 때는 내 무작위 값일 때만 지운다. 여러 대에 나눠 거는 방법이 Redlock이다. https://redis.io/docs/latest/develop/clients/patterns/distributed-locks/ . 만료된 줄 모르고 늦게 쓰는 문제는 락만으로 막지 못하고, 락을 줄 때마다 커지는 번호표를 저장소가 확인해야 한다. https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html

### A13. 분석 쪽 (처음 배우는 사람에게 말할 만큼만)
| 이름 | 한 줄 | 지금 | 출처 |
|---|---|---|---|
| Parquet | 열끼리 모아 저장하는 **파일 형식**. 행 묶음(row group) 안에 열 조각(column chunk)이 있다 | | https://parquet.apache.org/docs/concepts/ |
| Iceberg | 파일 더미를 표처럼 다루게 하는 **표 형식**. 트랜잭션, 과거 시점 조회, 스키마 바꾸기 | 규격 3판이 채택돼 있고 4판은 개발하는 중. 라이브러리 1.12.0 | https://github.com/apache/iceberg/blob/main/format/spec.md |
| DuckDB | 설치 없이 프로그램 안에서 도는 분석용 DB. "분석용 SQLite" | 2.0.1 LTS (2026-11-20). 지금은 Quack 프로토콜로 프로그램 밖에서도 붙는다 | https://duckdb.org/why_duckdb , https://duckdb.org/release_calendar |
| ClickHouse | 열 저장 분석용 DB 서버 | 26.12, Apache 2.0 | https://clickhouse.com/docs/intro |
| BigQuery | 구글의 관리형 창고. 저장과 계산을 따로 늘린다 | | https://docs.cloud.google.com/bigquery/docs/storage_overview |
| Snowflake | 관리형 창고. 표를 50~500MB(압축 전) 조각으로 저절로 나누고, 조각마다 최솟값과 최댓값을 적어 두어 필요 없는 조각을 건너뛴다 | | https://docs.snowflake.com/en/user-guide/tables-clustering-micropartitions |

- "창고에서 호수로"를 세 문장으로: 창고(warehouse)는 정리해서 넣고 SQL로 묻는다. 호수(lake)는 원본 파일을 싼 저장소에 그냥 쌓는다. 레이크하우스는 호수의 파일(Parquet) 위에 표 형식(Iceberg)을 얹어 창고처럼 쓴다.

### A14. 백업과 되살리기 (57장, 옛 글에 없다)
**말의 뜻**

| 말 | 뜻 | 출처 |
|---|---|---|
| 논리 백업 | SQL이나 텍스트로 꺼낸다. 다른 판, 다른 기계로 옮기기 쉽지만 느리고 되살리는 데 오래 걸린다 | [MY84 backup-types] |
| 물리 백업 | 데이터 파일을 그대로 복사한다. 빠르지만 판과 환경이 맞아야 한다 | 같은 곳 |
| RPO | 되살렸을 때 돌아가 있을 시점. "얼마나 잃어도 되나" | https://csrc.nist.gov/glossary/term/recovery_point_objective |
| RTO | 되살리는 데 써도 되는 시간. "얼마나 멈춰도 되나" | https://csrc.nist.gov/glossary/term/recovery_time_objective |
| 3-2-1 | 사본을 셋(원본 하나와 백업 둘), 매체는 두 가지, 하나는 다른 장소에 | https://www.cisa.gov/sites/default/files/publications/data_backup_options.pdf |

**MySQL**

| 도구 | 지금 상태 |
|---|---|
| `mysqldump` | 지금도 기본 도구. `--single-transaction`은 InnoDB 표만 한 시점으로 맞추고, 도는 동안 `ALTER TABLE`이나 `TRUNCATE`를 하면 깨질 수 있다. **프로시저와 이벤트는 `--routines --events`를 붙여야 들어간다**(트리거는 저절로 들어간다). `--source-data=2`는 바이너리 로그의 위치를 주석으로 적어 준다([MY84 mysqldump]) |
| `mysqlpump` | 8.4에서 없어졌다. 옛 글이나 블로그의 명령을 그대로 쓰지 않는다 |
| MySQL Shell | `util.dumpInstance()`, `util.dumpSchemas()`, `util.loadDump()`. 스레드 4개로 나눠 꺼내고 zstd로 압축한다(조각 64MB). 로그까지 받아 두는 `util.dumpBinlogs()`와 `util.loadBinlogs()`도 생겼다(GTID가 켜져 있어야 한다). https://dev.mysql.com/doc/mysql-shell/26.10/en/mysql-shell-utilities-dump-instance-schema.html |
| Percona XtraBackup | 서버를 멈추지 않는 물리 백업. 파일을 복사하는 동안의 리두 로그를 함께 모아, 되살리기 전에 "준비(prepare)" 단계에서 맞춘다. **판을 맞춰 써야 한다**: 8.4용은 8.4.0-8이고 8.0이나 9.x 서버는 백업하지 못한다. 9.7용은 9.7.2-3이 나와 있다. https://docs.percona.com/percona-xtrabackup/8.4/ |

**MySQL에서 어제 오후 3시로 되돌리기** ([MY84 point-in-time-recovery-positions])

1. 그 시점보다 앞선 전체 백업을 **다른 서버**에 되살린다. 백업에 적힌 바이너리 로그의 위치를 적어 둔다.
2. 사고가 난 문장의 위치를 찾는다. `mysqlbinlog --start-datetime="..." --stop-datetime="..." --verbose binlog.000123 | grep -C 15 "DROP TABLE"`
3. 백업 위치부터 사고 바로 앞까지 다시 실행한다. `mysqlbinlog --start-position=155 --stop-position=232 binlog.000123 | mysql`
4. 필요하면 사고 다음 위치부터 이어서 실행한다.

- **시각은 찾을 때만 쓰고, 다시 실행할 때는 위치로 자른다.** 시각으로 자르면 빠지는 사건이 생길 수 있다고 매뉴얼이 권하지 않는다.
- 로그 파일이 여럿이면 `mysql` 접속 하나에 이어서 넣는다. 바이너리 로그는 8.4에서 기본으로 켜져 있고 30일 뒤에 지워진다([MY84 point-in-time-recovery-binlog], 실습). 지금 로그는 `SHOW BINARY LOG STATUS`로 본다.

**PostgreSQL**

| 도구 | 지금 상태 |
|---|---|
| `pg_dump` | 데이터베이스 하나를 한 시점으로 꺼내고 읽기와 쓰기를 막지 않는다. 역할과 테이블스페이스는 `pg_dumpall`로 따로 꺼낸다. 문서는 정기 백업의 주된 방법으로는 권하지 않는다([PG18 app-pgdump]) |
| `pg_basebackup` | 서버 전체의 물리 백업. 17부터 **증분 백업**이 된다(https://www.postgresql.org/docs/release/17.0/ ). `--incremental=앞선 백업의 manifest`로 받고, `pg_combinebackup`으로 합쳐 되살린다. 서버에서 `summarize_wal`을 켜 두어야 한다(실습 서버는 off)([PG18 app-pgbasebackup], [PG18 continuous-archiving]) |
| pgBackRest | **2026년 4월에 관리자가 그만두겠다고 했다가 5월 18일에 여러 회사의 후원으로 이어 가기로 했다.** 지금은 2.60.2(2026-12-21). "끝난 프로젝트"라는 봄의 글을 믿지 않는다. https://pgbackrest.org/news.html |
| Barman, WAL-G | 다른 선택지. 태그로 3.21.0과 3.0.11 |

- 시점 복구의 재료는 물리 백업과 그 뒤의 WAL이다. `archive_mode=on`과 `archive_command`로 WAL을 다른 곳에 모아 둔다. 되살릴 때는 `restore_command`와 `recovery_target_time`을 적고 `recovery.signal` 파일을 만들고 켠다. **`pg_dump` 결과로는 시점 복구를 할 수 없다**([PG18 continuous-archiving], [PG18 runtime-config-wal]).
- WAL은 조각이 다 차야 보관되므로, 쓰기가 적은 서버는 `archive_timeout`을 정해야 RPO가 짧아진다(같은 곳).

**관리형(RDS)**

- 자동 백업 보관은 0~35일이고 0이면 꺼진다. 콘솔로 만들면 7일, **CLI나 API로 만들면 하루**가 기본이다. Aurora는 1~35일이고 끌 수 없다. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_WorkingWithAutomatedBackups.BackupRetention.html , https://docs.aws.amazon.com/AmazonRDS/latest/AuroraUserGuide/Aurora.Managing.Backups.html
- 트랜잭션 로그를 5분마다 올리므로 보통 5분 전까지 되살릴 수 있다. 시점 복구는 원래 서버를 되돌리는 것이 아니라 **새 서버를 하나 만든다**. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html

**되살려 보기**: 백업이 있다는 것과 되살아난다는 것은 다르다. 장의 끝에 "한 달에 한 번 새 서버에 되살려 행 수를 세어 본다"는 연습을 둔다(근거: 위의 두 매뉴얼이 모두 되살린 뒤 내용을 확인하는 걸음을 두었다).

### A15. 커넥션 풀 (54장)
**HikariCP 7.1.0** (https://github.com/brettwooldridge/HikariCP , 기본값은 README)

| 설정 | 기본값 | 뜻 |
|---|---|---|
| `maximumPoolSize` | 10 | 쓰는 것과 쉬는 것을 합친 최대 개수 |
| `minimumIdle` | `maximumPoolSize`와 같음 | 따로 정하지 않고 크기를 고정하라고 권한다 |
| `connectionTimeout` | 30초 | 풀이 비었을 때 기다리는 시간. 넘으면 예외 |
| `idleTimeout` | 10분 | `minimumIdle`을 작게 잡았을 때만 쓰인다 |
| `maxLifetime` | 30분 | DB나 네트워크가 끊는 시간보다 **몇 초 짧게** 잡는다 |
| `keepaliveTime` | 2분 (6.2.1부터. 그 전에는 꺼짐) | 쉬는 접속을 깨워 끊기지 않게 한다. 최솟값 30초 |

- Spring Boot 4.2.1(2026-12)은 HikariCP 7.1.0을 쓰고 위 기본값을 바꾸지 않는다. `spring.jpa.open-in-view`가 기본으로 켜져 있어, 화면을 다 그릴 때까지 접속을 쥐고 있을 수 있다. 접속을 정말 필요할 때 빌리는 `spring.datasource.connection-fetch=lazy`가 있다. https://docs.spring.io/spring-boot/reference/data/sql.html
- 크기의 출발점: `(CPU 코어 수 × 2) + 디스크 수`. 여기서 시작해 부하를 주며 고친다. 스레드 하나가 접속을 여럿 쥐면 서로 기다리다 멈출 수 있다. 이것을 막는 최소 크기는 `스레드 수 × (한 스레드의 접속 수 - 1) + 1`이다. https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing
- **가상 스레드와 풀**: 가상 스레드는 풀에 담지 않지만, DB 접속은 여전히 풀이 필요하다. 접속 풀 자체가 동시에 몇 개까지인지 막는 신호등 노릇을 하므로 세마포어를 덧댈 필요가 없다. 가상 스레드 1만 개를 띄워도 DB에는 풀의 크기만큼만 간다. https://docs.oracle.com/en/java/javase/25/core/virtual-threads.html , https://openjdk.org/jeps/444

**서버 쪽**

| | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| 최대 접속 | `max_connections` 151. 관리자용으로 하나를 더 받는다 | 100 |
| 접속마다 | 스레드 하나 | **프로세스 하나**([PG18 tutorial-arch]) |
| 메모리 | 스택 1MiB, 접속 버퍼와 결과 버퍼 16KiB(최대 `max_allowed_packet`까지 커진다)([MY84 memory-use]). 실습: 갓 접속하면 74KB(스택 빼고), 무거운 쿼리를 돌린 뒤 1,509KB | |
| 놀고 있는 접속 | `wait_timeout` 28,800초(8시간)에 끊는다 | 끊지 않는다. `idle_in_transaction_session_timeout`도 기본은 0 |

- RDS for MySQL의 기본 최대 접속은 `메모리(바이트) / 12582880`이고 16,000을 넘지 않는다. https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/CHAP_Limits.html
- **PgBouncer 1.26.2**(2026-12-15, 인증 우회 여러 건을 고쳤다): `pool_mode` 기본은 session, `default_pool_size` 20, `max_client_conn` 100. transaction 방식에서는 `SET`, `LISTEN`, 세션 단위 권고 락, SQL의 `PREPARE`를 쓸 수 없다. https://www.pgbouncer.org/features.html , https://www.pgbouncer.org/changelog.html

### A16. 보안 (59, 60장)
**비밀번호 저장, OWASP의 지금 권고** (https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html , 2026-12-17 고침)

| 차례 | 알고리즘 | 매개변수 |
|---|---|---|
| 1 | Argon2id | 메모리 19MiB, 반복 2, 병렬 1 (같은 세기: 46MiB/1, 12MiB/3, 9MiB/4, 7MiB/5) |
| 2 | scrypt | N=2^17, r=8, p=1 |
| 3 | bcrypt(옛 시스템에서만) | 비용 10 이상. 비밀번호는 72바이트까지 |
| FIPS가 필요할 때 | PBKDF2 | HMAC-SHA-256 600,000번, HMAC-SHA-512 220,000번 |

- 계산 한 번이 1초를 넘지 않게 잡는다. 페퍼는 DB가 아닌 비밀 보관소에 둔다(같은 문서).

**SQL 인젝션** (https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html ): 값은 자리표시자로 넣는다. 표 이름, 컬럼 이름, `ASC`와 `DESC`는 자리표시자로 넣을 수 없으니 정해 둔 목록에서 고르게 한다. 따옴표를 직접 바꾸는 방법은 강하게 말린다. 앱 계정의 권한을 줄이는 것은 덧대는 방어다.

**MySQL의 계정**: 기본 인증은 `caching_sha2_password`. 비밀번호 규칙은 `validate_password` 컴포넌트를 **설치해야** 생기고, 기본은 8자 이상에 대소문자, 숫자, 특수문자 하나씩이다(정책 MEDIUM)([MY84 validate-password-options-variables]). 만료, 재사용 금지, 여러 번 틀리면 잠그기, 비밀번호 둘을 함께 쓰며 바꾸기도 된다([MY84 password-management]).

**저장된 데이터의 암호화**

| | 되는가 | 출처 |
|---|---|---|
| MySQL 커뮤니티판 | **된다.** 모든 판에 `component_keyring_file`이 있다. 다만 열쇠가 같은 서버의 파일에 있어 규정 준수용으로는 모자란다. 바깥 열쇠 보관소를 쓰는 것은 Enterprise | [MY2610 innodb-data-encryption] |
| PostgreSQL | **19까지도 본체에는 없다.** 파일 시스템이나 디스크를 암호화하거나 `pgcrypto`로 컬럼을 암호화한다. `pg_tde` 확장은 Percona가 고친 서버에서만 돈다 | [PG18 encryption-options], https://docs.percona.com/pg-tde/index.html |

- 저장 암호화는 디스크를 도둑맞았을 때를 막는다. 서버가 켜져 있는 동안 들어온 공격은 막지 못한다([PG18 encryption-options]).

### A17. 실습 서버의 기본값 (직접 읽음)
| MySQL 8.4.13 | 값 | PostgreSQL 18.7 | 값 |
|---|---|---|---|
| `transaction_isolation` | REPEATABLE-READ | `default_transaction_isolation` | read committed |
| `innodb_lock_wait_timeout` | 50초 | `lock_timeout` | 0(끝없이 기다린다) |
| `innodb_deadlock_detect` | ON | `deadlock_timeout` | 1초 |
| `innodb_page_size` | 16KiB | 페이지 | 8KiB |
| `innodb_flush_log_at_trx_commit`, `sync_binlog` | 1, 1 | `synchronous_commit`, `fsync` | on, on |
| `binlog_format`, `binlog_row_image` | ROW, FULL | `wal_level` | replica |
| `log_bin`, `gtid_mode` | ON, OFF | `archive_mode` | off |
| `character_set_server` | utf8mb4 | `server_encoding` | UTF8 |
| `collation_server` | utf8mb4_0900_ai_ci | `jit` | on (19에서는 off) |
| `sql_mode` | ONLY_FULL_GROUP_BY, STRICT_TRANS_TABLES 외 넷 | `password_encryption` | scram-sha-256 |

`innodb_buffer_pool_size`는 실습 서버에서 256MiB로 잡아 놓은 값이다(원래 기본은 128MiB). PostgreSQL의 `shared_buffers`는 128MB다.

## B. 빠진 주제와 목차 (초안 62장의 번호. 이미 목차에 반영했다)
### B1. 면접에서 자주 묻는 주제와 답하는 장
신입부터 3년 차 안팎까지다. **굵은 "없음"**은 어느 장에도 자리가 없는 것이다.

| 주제 | 장 | 주제 | 장 | 주제 | 장 |
|---|---|---|---|---|---|
| 파일 대신 DB를 쓰는 까닭, DBMS가 하는 일 | 01 | 관계형과 NoSQL의 차이와 고르는 기준 | 03 | 3단계 스키마와 데이터 독립성 | 04 |
| 키의 종류 | 06 | 자연 키와 대리 키 | 06, 33 | 무결성 제약의 종류 | 09 |
| 외래 키를 걸 것인가 | 09 | DELETE, TRUNCATE, DROP | 07 | DATETIME과 TIMESTAMP, 시간대 | 08 |
| CHAR와 VARCHAR, 문자 집합, 돈의 타입 | 08 | SELECT가 실행되는 순서 | 10 | WHERE와 HAVING | 15 |
| NULL을 다루는 법 | 11 | INNER JOIN과 OUTER JOIN | 16 | ON과 WHERE의 차이 | 17 |
| UNION과 UNION ALL의 차이 | **없음** | 서브쿼리와 JOIN | 18 | EXISTS, IN, NOT IN | 19 |
| ROW_NUMBER, RANK, DENSE_RANK | 21 | 지역마다 상위 N개 | 21 | 쪽 나누기(OFFSET과 커서) | 12, 34 |
| 있으면 고치고 없으면 넣기 | 14 | 뷰와 구체화된 뷰 | 23 | 저장 프로시저와 트리거를 쓸 것인가 | 24 |
| 이상 현상과 함수 종속 | 28 | 제1정규형에서 BCNF까지 | 29 | 반정규화는 언제 하나 | 30 |
| N:M을 표로 풀기 | 27 | 식별 관계와 비식별 관계 | 27 | 소프트 삭제의 좋은 점과 나쁜 점 | 27 |
| 상속 관계를 표로 옮기는 세 방법 | **없음** | 카테고리, 댓글 같은 계층 구조 | 20 일부 | 인덱스가 빠른 까닭 | 32 |
| B+Tree를 쓰는 까닭, 해시와의 차이 | 32, 36 | 클러스터드 인덱스와 보조 인덱스 | 33 | 복합 인덱스의 컬럼 순서 | 34 |
| 커버링 인덱스 | 34 | 인덱스를 못 쓰는 조건 | 35 | 선택도와 카디널리티 | 35 |
| 인덱스가 많으면 나쁜 점 | 32, 35 | UUID를 기본 키로 | 33 | 옵티마이저와 통계, 힌트 | 37 |
| EXPLAIN에서 무엇을 보나 | 38, 39 | 조인 알고리즘 셋 | 40 | 느린 쿼리를 찾고 고친 경험 | 41 |
| N+1 문제 | **없음** | `LIKE '%낱말%'`과 전문 검색 | 35, 36 | ACID | 42 |
| 커밋한 것이 왜 안 사라지나(WAL) | 43 | 격리 수준 넷과 이상 현상, 기본값 | 44 | InnoDB는 팬텀을 어떻게 막나 | 45, 46 |
| MVCC | 45 | 공유 락, 배타 락, 갭 락 | 46 | 데드락의 조건과 대처 | 47 |
| 낙관적 락과 비관적 락 | 49 | 재고 차감과 선착순 | 49, 50 | 분산 락 | 50 |
| 긴 트랜잭션이 해로운 까닭 | 42, 45 | `@Transactional`의 경계, 전파, 읽기 전용 | 42 일부 | 커넥션 풀의 크기 | 51 |
| 복제 지연과 읽기 나누기 | 52 | 주 서버가 죽었을 때 | 52, 58 | 파티셔닝과 샤딩의 차이 | 53, 57 |
| 샤드 키, 쏠림, 다시 나누기 | 57 | 여러 서버에서 겹치지 않는 번호 | **없음** | CAP | 58 |
| 2PC, 사가, 아웃박스, 멱등성 | 59 | 백업과 시점 복구 | 54 | 멈추지 않고 스키마 바꾸기 | 07 일부 |
| 캐시와 DB를 맞추기 | **없음** | SQL 인젝션 | 56 | 비밀번호와 개인정보 저장 | 56 |
| 한꺼번에 많이 넣고 지우기 | **없음** | OLTP와 OLAP, 열 저장 | 60, 61 |  |  |

### B2. 어느 장에도 없는 것과 넣을 자리
| 빠진 것 | 왜 | 권하는 자리 |
|---|---|---|
| **집합 연산(UNION, UNION ALL, INTERSECT, EXCEPT)** | 신입 면접의 기본 질문이고, 시험 기준에 "집합 연산자"가 따로 적혀 있다. 25장은 관계 대수로만 다룬다 | **17장 뒤에 새 장 하나**("결과를 위아래로 붙이기"). 25장보다 앞이어야 한다. MySQL에서 FULL JOIN을 흉내 내는 데도 쓴다 |
| N+1 | 백엔드 면접에서 빠지지 않는다 | 41장에 한 절. 자세한 것은 DB 성능 최적화 3장으로 잇는다 |
| 앱의 트랜잭션 경계 | 전파, 읽기 전용, 트랜잭션 안에서 바깥 API를 부르는 실수 | 42장의 "짧게" |
| 상속과 계층 구조를 표로 | 설계 질문의 단골 | 27장에 한 절. 계층은 20장과 잇는다 |
| 여러 서버에서 겹치지 않는 번호 | 샤딩하면 `AUTO_INCREMENT`를 못 쓴다 | 57장 "어려워지는 것들". 33장의 UUIDv7과 잇는다 |
| 한꺼번에 많이 넣고 지우기 | 나눠서 지우기, 묶어 넣기, 파일로 넣기 | 14장에 한 절. 53장의 "지우기가 밤을 넘긴다"와 잇는다 |
| 콜레이션 | 대소문자 비교, 정렬, 서로 다른 콜레이션끼리 이으면 인덱스를 못 쓰는 일 | 08장의 "글자와 문자 집합" |
| 멈추지 않고 스키마 바꾸기 | 락을 알아야 이해된다 | 46장 뒤에서 짧게, 자세한 것은 DB 성능 최적화 9장 |
| PostgreSQL의 VACUUM과 트랜잭션 번호 고갈 | 옛 글에도 고갈 이야기가 없다 | 45장 끝의 심화 |
| 행 단위 접근 제어와 가림(마스킹) | 옛 글에 없다 | 55장의 심화 |
| 캐시, 지표 보기 | 다른 스터디에 있다 | DB 성능 최적화 7장과 10장으로 잇기만 한다 |

### B3. 정보처리기사
**제도가 2027년 1월 1일에 바뀐다.**

| | 2026-12-31까지 | 2027-01-01부터 |
|---|---|---|
| 필기 과목 | 소프트웨어 설계, 소프트웨어 개발, 데이터베이스 구축, 프로그래밍 언어 활용, 정보시스템 구축관리 | 소프트웨어 개발, 데이터베이스 구축, 프로그래밍 언어 활용, 정보시스템 구축 관리 |
| 데이터베이스 구축 | **3과목** | **2과목** |
| 문항과 시간 | 100문항, 2시간 30분 | 80문항(네 과목에 20문항씩), 2시간 (시행기관 원문으로 확인. reports/verify-17-24.md) |
| 실기 | 정보처리 실무. 필답형 2시간 30분 | 과목과 시간이 같다(시행기관 원문으로 확인) |
| 출제기준의 기간 | 2026. 1. 1. ~ 2026. 12. 31. | 2027. 1. 1. ~ 2029. 12. 31. |

- 과목의 근거는 국가기술자격법 시행규칙 별표 8(고용노동부령 제483호, 2026. 9. 7. 개정, 2027. 1. 1. 시행)이다. **누리집에서 시행일을 2027. 1. 1.로 고른 판을 봐야 한다.** 2026. 9. 7. 시행 판에는 아직 다섯 과목으로 보인다. https://www.law.go.kr/법령/국가기술자격법시행규칙
- 기간의 근거는 시행기관의 출제기준 게시판 글 "정보처리기사(2027.1.1~2029.12.31)"(2026-10-01)이다. https://www.q-net.or.kr/cst006.do?id=cst00601&code=1202&gSite=Q&gId= . 시행기관의 종목 안내 쪽은 아직 다섯 과목이다. https://www.q-net.or.kr/crf005.do?id=crf00503&jmCd=1320
- 그래서 본문에 **"필기 3과목"이라고 쓰지 않는다.** "데이터베이스 구축 과목"이라고 쓰거나 "2027년부터 2과목"이라고 밝힌다.
- 합격선은 과목마다 40점 이상, 평균 60점 이상이고 실기는 60점 이상이다(종목 안내).
- 세부 항목은 2026년 기준의 PDF(대학 강의 자료로 올라온 사본, https://lily.mmu.ac.kr/lecture/IPE_2026_info.pdf )를 읽고 정리했다. 2027년 기준의 데이터베이스 구축은 큰 줄기가 같다고 한다(보조: https://www.itwiki.kr/w/정보처리기사/2027년_출제기준 ). DB와 가까운 변화는 소프트웨어 개발 과목에서 "데이터 입출력 구현"이 빠진 것이다(시행기관 원문으로 확인. 실기에는 그대로 있다).

**기준과 새 목차를 대어 본 표** (기준의 문장이 아니라 줄인 말이다)

| 기준의 묶음 | 새 장 | 모자란 것 |
|---|---|---|
| 절차형 SQL: 트리거, 이벤트, 사용자 정의 함수, 문법 | 24 | 정해진 때에 도는 **이벤트**, 커서, 예외 처리 |
| 응용 SQL: DML, DCL, 윈도우 함수, 그룹 함수, 오류 처리 | 14, 55, 21, 22, 15, 61 | 그룹 함수(ROLLUP, CUBE, GROUPING SETS)가 61장에만 있다. 오류 처리는 없다 |
| 기본 SQL: DDL, 트랜잭션, 데이터 사전 | 07, 42, 04 | "데이터 사전"이라는 말, 트랜잭션의 상태 |
| 고급 SQL: 뷰, 인덱스, 집합 연산자, 조인, 서브쿼리 | 23, 32~36, 16~19 | **집합 연산자** |
| 관계 모델, 관계 대수와 해석, 카탈로그 | 05, 06, 25, 04 | 없음 |
| 데이터 모델, E-R, 논리 모델링, 정규화, 품질 검증 | 26~30 | 데이터 모델의 세 요소(구조, 연산, 제약), 논리 모델의 품질 검증 |
| 저장 장치, 분산 DB, 이중화, 암호화, 접근 제어 | 31, 57~59, 52, 56, 55 | 저장 장치의 종류(DAS, NAS, SAN), **분산 DB의 투명성**(옛 24장 1절에 있다), 이중화 방식의 이름 |
| 파티셔닝, 클러스터링, 백업, 용량 산정, 지역화 | 53, 33, 54 | 용량 산정, "클러스터링"이라는 말, 지역화 |
| 무결성, 컬럼 속성, 키, 반정규화 | 09, 08, 06, 30 | 없음 |
| 물리 모델의 품질, 물리 ERD, CRUD 분석, SQL 튜닝 | 27, 30, 41 | **CRUD 매트릭스**, 품질 기준 |
| 데이터 전환: 초기 데이터, ETL, 파일 처리, 계획, 점검표, 검증, 정제, 품질 분석 | 60 | **거의 모두.** ETL만 있다 |
| 다른 과목의 DB 부분: 관리 기능, 표준화, 동향 | 01, 03 | 데이터 표준화(용어, 도메인, 코드) |
| 실기의 데이터 입출력: 논리 저장소 읽기, 물리 저장소 설계, 데이터를 다루는 프로시저와 그 성능 | 26, 27, 31, 24, 41 | 프로시저를 시험하고 재는 이야기 |
| 실기의 SQL 응용: 프로시저, 함수, 트리거, 순위와 소계와 총합계, 사용자와 권한 | 24, 21, 61, 55 | 소계와 총합계를 15장에서 맛보기 |
| 실기의 기초: DB의 종류, ERD로 표 만들기, CRUD | 03, 27, 14 | 없음 |

- **이름이 없어서 시험에서 못 알아볼 말.** 기준에는 "트랜잭션"으로만 적혀 있지만 그 아래에서 다뤄야 할 것들이다: 트랜잭션의 상태(활동, 부분 완료, 완료, 실패, 철회) → 42장, 회복 기법의 이름(지연 갱신, 즉시 갱신, 검사점, 그림자 페이징) → 43장, 병행 제어의 이름(로킹, 2단계 로킹, 타임스탬프, 낙관적 검증, 다중 버전) → 46장, 함수 종속의 추론 규칙(암스트롱의 공리) → 28장. 이 가운데 타임스탬프와 낙관적 검증만 옛 글(20장 4절)에 있다.
- **"정" 표시를 더할 장**: 07, 08, 14, 15, 16, 18, 21, 22, 23, 24, 27, 31, 32, 33, 41, 52, 53, 54, 55, 56, 57, 60.
- **데이터 전환**은 60장에 끼우기에 크다. 60장 앞에 한 장("옮겨 담기: 전환과 정제")을 두거나, 60장에서 창고 이야기와 절을 나눈다.

### B4. 순서, 크기, 겹치는 곳
**정의되기 전에 쓰이는 말**

| 어디서 | 무엇이 | 고치는 법 |
|---|---|---|
| **34, 35장**이 38장보다 앞 | "어디까지 쓰였나"는 EXPLAIN의 `key_len`을 읽어야 안다 | 32장 끝에 **EXPLAIN 첫걸음**(type, key, rows 세 칸)을 둔다. 38장은 나머지 칸을 맡는다 |
| 07장 "되돌릴 수 있나", 14장 "WHERE를 빠뜨리지 않는 습관" | ROLLBACK은 42장에서 배운다 | 07장에서 "되돌리기는 ROLLBACK, 자세한 것은 42장"이라고 두 줄로 정의한다 |
| 07장 "운영 중에 고칠 때" | 락(46장), 복사해서 다시 쓰기(31장) | 07장은 "큰 표를 고치면 서비스가 멈출 수 있다"는 경고와 INSTANT 한 가지만. 나머지는 46장 뒤로 |
| 12장 "느려지는 까닭" | 인덱스(32장) | "건너뛸 행도 읽는다"까지만(D23). 커서 방식은 34장에서 완성한다 |
| 15장 "큰 테이블의 COUNT(*)" | 인덱스, MVCC(45장) | 결론만 적고 45장으로 잇는다 |
| 44장 | MVCC(45장)와 락(46장) | 44장은 현상과 표준의 표만 |
| 52장 | 바이너리 로그 | 43장의 리두 로그와 다른 것이라고 52장에서 정의한다. 54장이 그것을 쓴다 |

**한 장에 담기에 큰 것**

| 장 | 왜 | 나누는 법 |
|---|---|---|
| 08 타입 | 정수, 돈, 글자, 문자 집합, 날짜, 시간대, 참거짓, JSON, 이진 | 숫자와 글자 / 날짜와 나머지. JSON은 03장과 36장으로 |
| 36 다른 인덱스 | 해시, 전문 검색, GIN과 GiST와 BRIN, 벡터 | 벡터를 떼어 심화 장으로. 1.0이 나와 쓸 것이 많아졌다 |
| 54 백업 | A14만으로도 한 장이 넘는다 | 백업하는 법 / 되살리는 법(시점 복구와 연습) |
| 56 보안 | 인젝션, 전송과 저장의 암호화, 비밀번호, 감사 | 인젝션 한 장 / 암호화와 비밀번호와 감사 한 장 |

**겹치는 곳과 맡을 장**

| 주제 | 나오는 장 | 맡을 장 |
|---|---|---|
| 팬텀 | 44, 45, 46, 48 | 현상은 44, 스냅샷은 45, 틈까지 잠그기는 46, 쓰기 스큐만 48 |
| NULL의 함정 | 09, 11, 19 | 규칙은 11. 09(CHECK)와 19(NOT IN)는 예만 |
| 번호와 UUID | 06, 24, 33 | 고르는 이야기는 33. 06은 자연 키와 대리 키, 24는 시퀀스의 동작 |
| 미리 계산해 두기 | 23, 30, 60 | 23은 도구, 30은 설계 판단, 60은 분석용 |
| 늦게 도착하는 값 | 52, 58 | 52는 겪는 일과 대처, 58은 일관성의 이름 |
| 나누기 | 53, 57 | 53은 한 서버 안, 57은 여러 서버 |
| 락의 만료와 합의 | 50, 58 | 50은 번호표까지, 58은 과반수 |

## C. 흔히 잘못 알려진 것
"D"로 시작하는 근거는 D절의 실습 출력이다.

| | 틀린 말 | 바른 설명 | 근거 | 장 |
|---|---|---|---|---|
| C1 | `COUNT(1)`이 `COUNT(*)`보다 빠르다 | 똑같이 센다. MySQL 매뉴얼이 차이가 없다고 적었고 계획도 같다. 달라지는 것은 NULL이 있는 컬럼을 셀 때의 **결과**다 | D1, [MY84 aggregate-functions] | 16 |
| C2 | WHERE의 조건은 인덱스의 컬럼 순서대로 적어야 한다 | 적는 순서는 상관없다. 순서가 중요한 것은 **인덱스를 만들 때**다 | D2 | 36 |
| C3 | NULL은 인덱스에 없어서 `IS NULL`은 느리다 | MySQL과 PostgreSQL의 B-Tree에는 NULL도 들어 있다 | D3 | 12, 37 |
| C4 | UNIQUE를 걸면 NULL도 하나만 들어간다 | 여러 개 들어간다. PostgreSQL은 `NULLS NOT DISTINCT`를 붙이면 하나만 받는다 | D4, [PG18 ddl-constraints] | 10, 12 |
| C5 | `NOT IN`과 `NOT EXISTS`는 같은 말이다 | 목록에 NULL이 하나라도 있으면 `NOT IN`은 0행을 낸다. 속도도 다를 수 있다 | D5, D8, [PGRN19] | 21 |
| C6 | GROUP BY를 하면 정렬돼 나온다. ORDER BY가 없으면 기본 키 순서다 | 둘 다 아니다. 어느 인덱스를 골랐는지에 따라 순서가 바뀐다 | D6, [MY84 order-by-optimization] | 13, 16 |
| C7 | GROUP BY가 DISTINCT보다 빠르다 | 같은 일이고 계획도 같다 | D7, [MY84 distinct-optimization] | 13, 16 |
| C8 | 서브쿼리는 언제나 JOIN보다 느리다 | 요즘 옵티마이저는 IN과 EXISTS를 세미 조인으로 바꾼다. 느린 것은 바깥 행마다 다시 도는 서브쿼리다 | D8, [MY84 semijoins] | 20, 21 |
| C9 | JOIN은 느리니 피한다 | 잇는 컬럼에 인덱스가 있고 몇 행만 가져오면 거의 공짜다. 앱에서 나눠 부르면 왕복이 늘어 더 느리다 | D9 | 17, 43 |
| C10 | `VARCHAR(255)`로 넉넉히 잡아도 손해가 없다 | 저장은 실제 글자만큼만 한다. 그러나 utf8mb4에서는 64자(256바이트)부터 길이를 적는 자리가 1바이트에서 2바이트가 되어, 63자에서 64자로 늘릴 때 표를 다시 쓴다. 인덱스 키는 3,072바이트(768자)를 넘지 못한다 | D10, [MY84 innodb-online-ddl-operations] | 7, 8 |
| C11 | `INT(11)`은 열한 자리까지 담는다 | 괄호 안은 보여 줄 너비이고 폐기 예고됐다. `INT(1)`에도 123456이 들어간다 | D11 | 8 |
| C12 | MySQL의 `utf8`이면 이모지도 들어간다 | `utf8`은 한 글자에 3바이트까지인 `utf8mb3`의 다른 이름이다. `utf8mb4`를 쓴다 | D11, [MY84 charset-unicode-utf8] | 8 |
| C13 | 시간대가 붙은 타입은 시간대를 저장한다 | `timestamptz`도 MySQL의 `TIMESTAMP`도 UTC로 바꿔 저장하고, 꺼낼 때 접속의 시간대로 바꿔 보여 준다. 어디서 적었는지는 남지 않는다 | D12, [PG18 datatype-datetime] | 8 |
| C14 | 돈은 `DOUBLE`로 충분하다 | 0.1과 0.2를 더하면 0.3이 아니다. 원이면 정수, 소수점이 있으면 `DECIMAL` | D11 | 8 |
| C15 | CHECK를 걸면 NULL도 막힌다. MySQL은 CHECK를 무시한다 | 거짓일 때만 막으므로 NULL은 지나간다. MySQL도 8.0.16부터 검사한다 | D13, [MY84 create-table-check-constraints] | 10 |
| C16 | 컬럼 옆에 `REFERENCES`를 적으면 외래 키가 걸린다 | MySQL 8.4까지는 문법만 받고 무시한다. 없는 회원의 주문이 그대로 들어간다. 9.0부터 걸린다 | D14, [RN 9.0.0] | 6, 10 |
| C17 | 외래 키를 걸면 인덱스도 저절로 생긴다 | MySQL은 자식 쪽에 만든다. PostgreSQL은 만들지 않으니 직접 만든다 | D14, [PG18 ddl-constraints] | 10, 37 |
| C18 | `TRUNCATE`는 DDL이라 어디서나 되돌릴 수 없다 | MySQL은 실행과 함께 커밋된다. PostgreSQL은 `TRUNCATE`도 `CREATE TABLE`도 되돌린다 | D15, [PG18 sql-truncate], [MY84 implicit-commit] | 7 |
| C19 | DELETE하면 디스크가 비고, VACUUM을 돌리면 파일이 준다 | 파일은 그대로이고 빈자리를 다시 쓸 뿐이다. 줄이려면 표를 다시 써야 한다(`OPTIMIZE TABLE`, `VACUUM FULL`, 19의 `REPACK`) | D16, [PG18 sql-vacuum] | 7, 48 |
| C20 | 컬럼을 더하면 표 전체를 다시 쓴다 | 기본값이 상수면 두 DBMS 모두 목록만 고친다. PostgreSQL에서 `random()`처럼 행마다 다른 기본값이면 다시 쓴다 | D17, [PG18 sql-altertable] | 7 |
| C21 | 자동 번호에는 빠진 번호가 없다 | ROLLBACK한 번호는 버려진다. 번호로 개수를 세지 않는다 | D18, [PG18 functions-sequence] | 26, 35 |
| C22 | 뷰를 만들면 빨라진다 | 보통의 뷰는 쿼리에 붙인 이름이다. 결과를 저장하는 것은 구체화된 뷰이고, 스스로 새로워지지 않는다. MySQL에는 구체화된 뷰가 없다(HeatWave에만 있다) | D19 | 25 |
| C23 | 인덱스를 타면 언제나 빠르다 | 많은 행을 가져올 때는 표를 통째로 읽는 편이 빠르다. 옵티마이저가 틀리게 고르기도 한다 | D20 | 37, 40 |
| C24 | 첫 컬럼 조건이 없으면 복합 인덱스를 절대 못 쓴다 | 대개는 맞다. 앞 컬럼의 값 종류가 적으면 건너뛰며 읽는다. MySQL은 인덱스만으로 답할 수 있는 쿼리일 때만, PostgreSQL 18은 표까지 가는 쿼리도 된다 | D21, [MY84 range-optimization], [PG18 indexes-multicolumn] | 36 |
| C25 | InnoDB에서 `USING HASH`로 해시 인덱스를 만든다 | 알림 한 줄만 남기고 B-Tree를 만든다 | D22 | 38 |
| C26 | `LIMIT 20`이면 언제나 빠르다 | `OFFSET 280000`이면 28만 행을 읽고 버린다 | D23, [PG18 queries-limit] | 13 |
| C27 | UUID는 기본 키로 쓰면 안 된다 | 나쁜 것은 **무작위**와 **글자로 저장하기**다. 시간 순서인 UUIDv7을 16바이트로 저장하면 훨씬 낫다 | D24 | 35 |
| C28 | 기본 키를 정하면 어느 DB나 그 순서로 저장한다 | InnoDB는 그렇다. PostgreSQL은 들어온 순서로 쌓고, 고친 행은 다른 자리로 간다 | D25 | 35 |
| C29 | EXPLAIN은 실행하지 않으니 언제나 안전하다 | `EXPLAIN ANALYZE`는 진짜로 실행한다. PostgreSQL에서 DELETE에 붙이면 지워진다. 트랜잭션으로 감싸고 되돌린다. MySQL 8.4는 행을 읽고 잠그기만 하고 고치지 않는다(sql_update.cc, sql_delete.cc와 8.4.13에서 확인) | D26, [PG18 sql-explain] | 42 |
| C30 | REPEATABLE READ에서는 팬텀이 생긴다 | 표준은 허용하지만 InnoDB의 보통 SELECT에는 보이지 않고, 잠그며 읽으면 틈까지 잠가 막는다. PostgreSQL에서도 생기지 않는다. 다만 InnoDB에서 보통 SELECT와 `FOR UPDATE`를 **섞으면** 보인다 | D27, [MY84 innodb-next-key-locking], [PG18 transaction-iso] | 47~49 |
| C31 | 트랜잭션으로 묶으면 재고가 틀리지 않는다 | 읽고 계산하고 쓰는 사이에 끼어들면 MySQL의 REPEATABLE READ에서도 하나가 사라진다. PostgreSQL의 REPEATABLE READ는 오류를 내 준다 | D28 | 52 |
| C32 | `SELECT ... FOR UPDATE`를 하면 남은 읽지도 못한다 | 보통의 SELECT는 막히지 않는다. 막히는 것은 고치기와 `FOR UPDATE`다 | D27 | 48, 49 |
| C33 | InnoDB는 고치는 행만 잠근다. 락이 많으면 표 전체로 커진다 | 인덱스가 없으면 훑은 행을 모두 잠근다. 표 락으로 커지는 일은 InnoDB에 없다 | D29, [MY84 innodb-locks-set], [MY84 innodb-transaction-model] | 49 |
| C34 | 데드락은 버그이니 아예 없애야 한다 | 매뉴얼은 너무 잦지 않으면 위험하지 않고 다시 시도하면 된다고 한다. 앱에 다시 시도하는 코드가 있어야 한다 | [MY84 innodb-deadlocks-handling] | 50 |
| C35 | 트랜잭션 안에서 오류가 나면 저절로 모두 취소된다 | MySQL은 그 문장만 취소하고 나머지는 커밋된다. PostgreSQL은 뒤의 문장을 모두 거절하고 COMMIT을 해도 되돌린다 | D30 | 45 |
| C36 | 커넥션 풀은 클수록 좋다 | DB의 코어 수를 크게 넘으면 서로 자리를 다툰다. 작게 잡고 기다리게 하는 편이 빠르다 | A15 | 54 |
| C37 | 복제가 있으니 백업은 없어도 된다 | 실수로 지운 것도 그대로 복제된다. 복제는 서버가 죽었을 때를, 백업은 데이터가 틀어졌을 때를 막는다 | A14, [MY84 replication] | 57 |
| C38 | `--single-transaction`을 붙인 덤프는 무엇이든 안전하다 | InnoDB 표만 맞추고, 도는 동안의 `ALTER TABLE`과 `TRUNCATE`는 막지 못한다. 프로시저와 이벤트도 따로 적어야 들어간다 | [MY84 mysqldump] | 57 |
| C39 | CAP에서 셋 가운데 둘을 고른다 | 네트워크가 끊겼을 때만 C와 A 사이에서 고른다. 낸 사람이 직접 오해라고 했다 | A12 | 63 |
| C40 | NoSQL은 트랜잭션이 없다 | MongoDB와 DynamoDB는 여러 항목을 묶는 ACID 트랜잭션이 된다. 한도와 비용이 있을 뿐이다 | A9 | 3 |
| C41 | Redis는 이제 오픈소스가 아니다 | 2024년 3월부터 한 해 남짓은 맞았다. 2025년 5월의 8판부터 AGPLv3를 고를 수 있다 | A9 | 3 |
| C42 | 비밀번호는 SHA-256에 솔트를 넣으면 된다 | 빠른 해시는 안 된다. 일부러 느린 Argon2id를 쓴다 | A16 | 60 |
| C43 | 저장 데이터를 암호화하면 SQL 인젝션에도 안전하다 | 서버는 풀린 데이터를 보고 답한다. 막는 것은 디스크 도둑이다 | A16 | 60 |
| C44 | MySQL도 `VECTOR`가 생겼으니 벡터 검색이 된다 | 커뮤니티판은 저장만 한다. 거리 함수도 인덱스도 없다 | A3 | 3, 38 |

## D. 실습 출력
MySQL 8.4.13과 PostgreSQL 18.7. `orders` 30만 행(완료 90%, 취소 5%, 배송중 5%), `customer` 3만 행. 긴 줄은 줄였다.

#### D1. COUNT
```
MySQL       EXPLAIN FORMAT=TREE SELECT COUNT(*) FROM orders;   -> Count rows in orders
            EXPLAIN FORMAT=TREE SELECT COUNT(1) FROM orders;   -> Count rows in orders
            EXPLAIN ANALYZE  COUNT(*) 14.5ms, COUNT(1) 12.7ms, COUNT(memo) 6.0ms  (차례로 돌렸고 memo는 NOT NULL)
PostgreSQL  둘 다 Parallel Index Only Scan using ix_status
            먼저 COUNT(*) 22.7ms(read=255), 뒤에 COUNT(1) 9.6ms(hit=258)  <- 차이는 메모리에 있었는지다
```
#### D2. WHERE의 순서
인덱스 `(customer_id, ordered_at)`
```
WHERE customer_id=5 AND ordered_at>'2025-06-01'   type=range key=ix_cust_date key_len=9 rows=5
WHERE ordered_at>'2025-06-01' AND customer_id=5   type=range key=ix_cust_date key_len=9 rows=5
```
`key_len=9`는 INT 4바이트와 DATETIME 5바이트다. 두 컬럼이 다 쓰였다는 뜻이라 36장의 예로 좋다.
#### D3. IS NULL과 LIKE
```
WHERE email IS NULL                     type=ref    key=ix_email  rows=3000
WHERE email LIKE 'm123%'                type=range  key=ix_email  rows=100
WHERE email LIKE '%123@shop.example'    type=ALL    key=NULL      rows=35342
```
#### D4. UNIQUE와 NULL
```
CREATE TABLE uq(a INT UNIQUE); INSERT INTO uq VALUES (NULL),(NULL),(1);      3행이 들어간다(PostgreSQL도 NULL 둘을 받는다)
PostgreSQL  a int UNIQUE NULLS NOT DISTINCT 에 NULL을 두 번 넣으면
ERROR:  duplicate key value violates unique constraint "uq2_a_key"
```
- **D5. NULL 비교** `SELECT NULL=NULL, NULL<=>NULL, 1 NOT IN (2,NULL), 1 IN (1,NULL);` → `NULL, 1, NULL, 1`
#### D6. ORDER BY가 없을 때
```
GROUP BY status                                    취소 2, 완료 1, 배송중 1    (정렬되지 않는다)
SELECT customer_id, id FROM orders LIMIT 3;        (1, 1) (1, 38939) (1, 65816)  (기본 키 순서가 아니라 고른 인덱스의 순서)
```
- **D7. DISTINCT와 GROUP BY** 둘 다 `-> Covering index skip scan for deduplication on orders using ix_status (rows=3)`
#### D8. IN, EXISTS, NOT IN의 계획
```
MySQL  c.id IN (SELECT o.customer_id ... WHERE o.status='취소') 와 EXISTS (...) 의 계획이 똑같다
-> Nested loop inner join
    -> Table scan on c
    -> Single-row index lookup on <subquery2> using <auto_distinct_key> (customer_id=c.id)
        -> Materialize with deduplication
            -> Index lookup on o using ix_status (status='취소')

NOT IN (두 컬럼 모두 NOT NULL)
MySQL 8.4       -> Nested loop antijoin
PostgreSQL 18   Filter: (NOT (ANY (id = (SubPlan 1).col1)))  /  Materialize  /  Seq Scan on orders o    <- 회원마다 뒤진다
                NOT EXISTS 로 쓰면 Parallel Hash Anti Join
```
- **D9. JOIN의 시간** 최근 주문 20건에 회원 이름을 붙이면 0.18ms(기본 키를 거꾸로 20행, 회원을 기본 키로 20번). 30만 건을 모두 이어 지역별로 더하면 434ms.
#### D10. VARCHAR의 길이(utf8mb4)
```
VARCHAR(50) → (60), ALGORITHM=INPLACE    된다
VARCHAR(63) → (64), ALGORITHM=INPLACE    ERROR 1846 (0A000): ... Cannot change column type INPLACE. Try ALGORITHM=COPY.
CREATE TABLE t(a VARCHAR(769), KEY(a))   ERROR 1071 (42000): Specified key was too long; max key length is 3072 bytes
```
#### D11. 타입의 함정
```
INT(1)에 123456                          그대로 들어간다. Warning 1681 Integer display width is deprecated ...
utf8mb3 컬럼에 새싹 이모지(4바이트)       ERROR 1366 (HY000): Incorrect string value: '\xF0\x9F\x8C\xB1' for column 'a' at row 1
SUM(0.1, 0.2)                            DOUBLE 0.30000000000000004 (0.3과 다르다)    DECIMAL(10,2) 0.30 (같다)
```
#### D12. 시간대
```
MySQL       +09:00 접속에서 '2026-03-01 09:00:00'을 넣고 +00:00 접속으로 읽으면   TIMESTAMP 00:00:00    DATETIME 09:00:00
PostgreSQL  Asia/Seoul에서 넣고 UTC로 읽으면                                   timestamptz 00:00:00+00   timestamp 09:00:00
```
- **D13. CHECK와 NULL** `price INT CHECK (price>=0)`에 -1을 넣으면 `ERROR 3819 (HY000): Check constraint 'ck_chk_1' is violated.` NULL은 두 DBMS 모두 들어간다.
#### D14. 외래 키(MySQL 8.4)
```
CREATE TABLE kid1(id INT PRIMARY KEY, customer_id INT REFERENCES customer(id));
INSERT INTO kid1 VALUES (1, 99999999);          없는 회원인데 들어간다. 만들어진 외래 키는 0개다
유일하지 않은 컬럼을 가리키면                      ERROR 6125 (HY000): Failed to add the foreign key constraint. Missing unique key ...
FOREIGN KEY를 건 자식 표의 인덱스                  MySQL: PRIMARY, customer_id     PostgreSQL: c3_pkey 하나뿐
```
- **D15. DDL 되돌리기** 트랜잭션 안에서 `TRUNCATE`한 뒤 ROLLBACK하면 MySQL은 0행, PostgreSQL은 1행(원래대로). PostgreSQL은 트랜잭션 안에서 만든 표도 ROLLBACK하면 없다.
#### D16. 지운 뒤의 파일 크기
```
MySQL       30만 행 40.0MB → 모두 DELETE 40.0MB → OPTIMIZE TABLE 0.1MB
PostgreSQL  30만 행 32MB → 90% DELETE 32MB → VACUUM 32MB → VACUUM FULL 3,200kB
```
#### D17. 컬럼 더하기(30만 행)
```
MySQL       ADD COLUMN channel VARCHAR(10) NOT NULL DEFAULT '웹', ALGORITHM=INSTANT     된다
PostgreSQL  ADD COLUMN channel text NOT NULL DEFAULT '웹'      1.1ms
            ADD COLUMN r float NOT NULL DEFAULT random()       629ms
```
- **D18. 자동 번호의 구멍** 넣기, 넣고 ROLLBACK, 넣기를 하면 남은 id는 1과 3이다.
- **D19. 뷰** MySQL에서 `EXPLAIN SELECT * FROM v_cancel WHERE customer_id=5`는 뷰가 아니라 `orders`를 `ix_customer`로 읽는다. PostgreSQL의 구체화된 뷰는 새 주문을 넣어도 그대로이고 `REFRESH` 뒤에야 보인다. 유일 인덱스 없이 `CONCURRENTLY`를 쓰면 `ERROR:  cannot refresh materialized view "public.mv_day" concurrently`.
#### D20. 인덱스가 더 느린 경우(MySQL)
`SELECT SUM(amount) FROM orders WHERE status='완료'`
```
풀 스캔(IGNORE INDEX)   Table scan on orders (rows=297945) (actual rows=300000)                       모두 75.8ms
인덱스(FORCE INDEX)     Index lookup on orders using ix_status (rows=148972) (actual rows=270000)     모두 218ms
그냥 두면               type=ref key=ix_status rows=148972                                          <- 느린 쪽을 골랐다
```
- 까닭(2026-12-25 고침): **테이블에 다녀오는 비용에 상한이 있어서다.** 값 하나를 찾는 길(ref)에서는 `min(행 / 10의 페이지, 풀 스캔 I/O × 3)`까지만 친다(sql_optimizer.cc의 `find_worst_seeks`, sql_planner.cc의 `find_cost_for_ref`). 맞는 행 수를 넣어도 같은 길을 고르고, 상한이 없는 구간 조건에서는 풀 스캔을 고른다(40장 담당이 100만 행으로 확인). InnoDB가 한 구간의 행 수를 표의 절반보다 많게 어림하지 않는 것도 사실이다(27만 행을 14만 9천으로 보았다). 다만 이 계획을 가른 것은 아니다. 소스에 그렇게 적혀 있다(https://github.com/mysql/mysql-server/blob/mysql-8.4.13/storage/innobase/btr/btr0cur.cc 의 `n_rows = table_n_rows / 2`). 히스토그램을 만들어도 이 컬럼에는 인덱스가 있어 계획이 바뀌지 않았다.
- PostgreSQL은 같은 쿼리에서 완료(90%)는 `Parallel Seq Scan`, 취소(5%)는 `Bitmap Index Scan`을 골랐다.
#### D21. 스킵 스캔
인덱스 `(region, no)`, region은 세 종류
```
MySQL 8.4       SELECT region, no ... WHERE no=777    type=range  Extra: Using where; Using index for skip scan
                SELECT * ... WHERE no=777             type=ALL    (인덱스에 없는 컬럼이 있으면 쓰지 않는다)
PostgreSQL 18   SELECT * FROM sk WHERE no = 777
                Index Scan using sk_ix on sk   Index Cond: (no = 777)   Index Searches: 6   Buffers: shared hit=10 read=11
```
- **D22. USING HASH(InnoDB)** `Note 3502 This storage engine does not support the HASH index algorithm, storage engine default was used instead.` 만들어진 인덱스의 종류는 BTREE다.
#### D23. OFFSET(MySQL)
```
ORDER BY id LIMIT 20                         0.66ms   20행을 읽었다
ORDER BY id LIMIT 20 OFFSET 280000           52.1ms   280,020행을 읽었다
WHERE id>280000 ORDER BY id LIMIT 20         0.06ms   20행을 읽었다
```
#### D24. 기본 키의 타입, 인덱스의 수
```
MySQL, 10만 행, 보조 인덱스 하나     넣는 시간    표        보조 인덱스
BIGINT AUTO_INCREMENT               691ms       9.5MB     2.5MB
BINARY(16) 무작위                    1,168ms     17.5MB    4.5MB
CHAR(36) 무작위                      2,327ms     20.6MB    7.5MB
PostgreSQL, 30만 행의 기본 키 인덱스    bigint 6,600kB(383ms)   uuidv7 9,264kB(498ms)   v4 11MB(666ms)
MySQL, 10만 행 INSERT                 보조 인덱스 0개 243ms    5개 1,197ms
```
- **D25. PostgreSQL의 저장 순서** 3, 1, 2의 차례로 넣으면 `SELECT *`도 3, 1, 2로 나온다. 3을 고치면 1, 2, 3의 차례가 되고 `ctid`가 (0,1)에서 (0,4)로 바뀐다.
- **D26. EXPLAIN ANALYZE가 지운다(PostgreSQL)** `EXPLAIN (ANALYZE) DELETE FROM stock WHERE id=9;`의 앞뒤로 행 수가 3에서 2가 된다.
#### D27. 팬텀
가운데에 다른 접속이 한 행을 넣고 커밋했다
```
MySQL REPEATABLE READ        보통 SELECT 3 → 3,  이어서 FOR UPDATE 4,  UPDATE 뒤 보통 SELECT 4
PostgreSQL REPEATABLE READ   보통 SELECT 3 → 3,  UPDATE 뒤에도 3
MySQL에서 처음부터 FOR UPDATE로 읽으면   다른 접속의 INSERT가 기다리다 ERROR 1205 (HY000): Lock wait timeout exceeded
                                      그동안 다른 접속의 보통 SELECT는 바로 답이 온다
```
#### D28. 갱신 손실
재고 10에서 두 접속이 저마다 SELECT로 읽고 하나를 빼서 UPDATE했다
```
MySQL REPEATABLE READ        둘 다 성공하고 재고는 9. 하나가 사라졌다
PostgreSQL REPEATABLE READ   두 번째가 ERROR:  could not serialize access due to concurrent update
```
#### D29. UPDATE 하나가 잡는 락(MySQL, 1,000행)
`UPDATE lk SET qty=9 WHERE name='회원7'`, `performance_schema.data_locks`
```
REPEATABLE READ, name에 인덱스 없음    행 락 1,003개 (행 1,000개와 페이지 끝의 가상 레코드 3개)
READ COMMITTED,  name에 인덱스 없음    행 락 1개
REPEATABLE READ, name에 인덱스 있음    3개 (인덱스 X, 틈 X,GAP, 기본 키 X,REC_NOT_GAP)
```
#### D30. 오류 뒤의 트랜잭션
1을 넣고, 1을 또 넣어 오류를 내고, 2를 넣고 COMMIT했다
```
MySQL       2행이 남는다
PostgreSQL  ERROR:  current transaction is aborted, commands ignored until end of transaction block
            COMMIT의 답이 ROLLBACK으로 나오고 0행이다
```
- **D31. 연쇄 삭제와 트리거(MySQL 8.4)** 부모를 지우면 `ON DELETE CASCADE`로 자식은 사라지지만, 자식 표의 `AFTER DELETE` 트리거가 적는 기록은 0행이다.
#### D32. PostgreSQL 18의 새 기능
```
SELECT uuidv7();                                                  01a2a5bd-d8fe-702a-9b34-87e0826fe30a
UPDATE gen SET price=3500 RETURNING old.price AS 전, new.price AS 후;      3000 | 3500
total int GENERATED ALWAYS AS (price*qty)                         적지 않으면 가상이다(attgenerated = v)
CREATE INDEX ON gen(total);                                       ERROR:  indexes on virtual generated columns are not supported
PRIMARY KEY (house, during WITHOUT OVERLAPS) 에 겹치는 기간을 넣으면  ERROR:  conflicting key value violates exclusion constraint "greenhouse_rent_pkey"
```
- **D33. 접속 하나의 메모리(MySQL)** `performance_schema.memory_summary_by_thread_by_event_name`의 합: 갓 접속 74KB, 무거운 쿼리를 여럿 돌린 접속 1,509KB(스택은 빼고).
- **D34. 옛 복제 문장(MySQL 8.4)** `SHOW MASTER STATUS;`와 `SHOW SLAVE STATUS;`는 `ERROR 1064 (42000)`. `SHOW BINARY LOG STATUS;`는 된다.

## E. 미확인과 불일치
| 무엇 | 상태 |
|---|---|
| MySQL 8.4와 9.7의 지원 종료일(2029-04-30, 2031-04-30과 연장) | 보조 출처(endoflife.date)로만 확인. 매뉴얼에는 "5년과 3년"만 있다. 본문에는 "2029년 4월까지"처럼 달까지만 쓴다 |
| 다음 MySQL LTS가 2028년 4월(28.4)이라는 것 | 계획이다. 오라클 블로그의 원문은 자동 요청을 거절해 읽지 못했다 |
| `explain_format`의 기본값 | 불일치. 9.7과 26.10 매뉴얼의 표는 TREE인데 같은 쪽의 설명은 TRADITIONAL이 기본이라고 적었다. 9.5.0 릴리스 노트가 TREE로 바꿨다고 하므로 TREE로 본다. 실습 서버(8.4)로는 확인할 수 없다 |
| GROUP BY의 암묵 정렬이 없어진 판 | 매뉴얼은 "8.3까지는 때에 따라 정렬했다"고 적었다. 옛 글과 다르면 "지금은 정렬하지 않는다"로만 쓴다 |
| TiDB의 판 | 불일치. 저장소 태그에는 26.x가 있으나 자체 설치용 안내는 8.5.8까지다. 8.5 LTS로 적는다 |
| Oracle 26ai가 장기 지원판인지 | 미확인. 오라클의 누리집이 자동 요청을 거절한다 |
| Cassandra 6.0의 정식 날짜 | 미확인. 태그는 alpha2까지다 |
| 정보처리기사 2027년 기준의 문항 수와 시간, 세세 항목 | 과목과 기간은 법령과 시행기관으로 확인. 나머지는 보조(IT위키). 시행기관의 원문 보기는 스크립트로 그려져 읽지 못했다. 글을 올리기 전에 사람이 한 번 열어 본다 |
| SQL 표준의 최신 판 | 미확인(국제표준화기구 누리집이 자동 요청을 거절). 판 번호를 본문에 쓰지 않는다 |
| 실습의 시간 | 한 번 잰 값이다. 본문에 숫자를 쓰려면 `shop`에서 세 번 이상 다시 잰다 |
| PostgreSQL 19의 동작 | 실습 서버가 18이라 문서로만 확인했다 |
