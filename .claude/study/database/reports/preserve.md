# 옛 판에서 빠진 사실

`check_preserve.py database --base 0fd61190e18a11df1940c27ff358d9b301351962` (2026-12-28). 옛 장 스물다섯에서 뽑은 후보 2,687개 가운데 새 판에 없는 것이 1,023개다. 503개는 옛 예제(하루상점, 대학, 사원)의 수치이고 나머지는 식별자다. 겹치는 것과 예제의 테이블, 컬럼 이름을 빼고 166개를 하나씩 보았다.

## 되살린 것

- `DB_TRX_ID`, `DB_ROLL_PTR`: 면접에서 자주 묻는 이름이다. 48장에서 행의 포인터를 푸는 자리에 넣었다.

## 일부러 뺀 것

- 옛 예제의 이름과 값: 모종 가게 하나로 바꿨다.
- 서버 설정의 이름(`innodb_max_dirty_pages_pct`, `innodb_old_blocks_pct`, `checkpoint_timeout`, `max_wal_size`, `thread_handling`, `deadlock_timeout` 등): 처음 배우는 사람이 손댈 것이 아니다. 까닭은 본문이 풀고 설정은 공식 문서로 잇는다.
- JPA의 락 이름(`PESSIMISTIC_READ`, `OPTIMISTIC_FORCE_INCREMENT`)과 Redis의 Lua 스크립트: 52장과 53장은 SQL로 원리를 보이고, 앱의 코드는 하나만 든다.
- NoSQL과 분산 데이터베이스 제품의 목록(Couchbase, Riak, VoltDB, Megastore, Redshift 등)과 사람 이름: 이름만 늘어놓은 목록이었다.
- `application.yml` 꼴의 풀 설정 이름(`maximum-pool-size`, `connection-timeout`): 54장이 HikariCP의 설정 넷을 쓴다.
- 다치 종속의 영어 약자(MVD), 2단계 로킹의 갈래 이름(Rigorous): 32장과 49장이 우리말로 푼다.
