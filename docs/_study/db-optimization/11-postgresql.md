---
title: "PostgreSQL 운영: VACUUM과 Autovacuum"
description: "PostgreSQL이 UPDATE와 DELETE 때 남기는 Dead Tuple을 VACUUM으로 치우는 원리부터 Autovacuum 튜닝, Table Bloat 대응, Transaction ID Wraparound 예방까지 운영에 필요한 것을 실험과 함께 익힌다."
date: 2026-04-14
tags: [DB최적화, PostgreSQL, VACUUM, Autovacuum, TableBloat]
prev: /study/db-optimization/10-monitoring
next: /study/db-optimization/12-mysql-innodb
---

# PostgreSQL 운영: VACUUM과 Autovacuum

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) PostgreSQL에는 왜 VACUUM이 필요한가?
PostgreSQL은 UPDATE와 DELETE 때 옛 행을 지우지 않고 테이블 안에 남겨 두므로, 이제 아무도 보지 않는 옛 버전(Dead Tuple)을 치워 그 자리를 다시 쓰게 하는 청소 작업이 필요하다.

PostgreSQL의 MVCC(다중 버전 동시성 제어)는 UPDATE를 "새 버전 추가 + 옛 버전에 삭제 표시"로 처리한다. 덕분에 읽기와 쓰기가 서로 기다리지 않지만, 옛 버전이 테이블 파일에 계속 쌓인다. VACUUM이 하는 일은 크게 셋이다.

1. Dead Tuple을 치워 빈자리를 같은 테이블에서 다시 쓸 수 있게 한다.
2. 오래된 행을 얼려(freeze) Transaction ID Wraparound를 막는다.
3. 가시성 맵(visibility map)을 갱신해 Index Only Scan이 테이블을 덜 읽게 돕는다.

VACUUM이 밀리면 테이블과 인덱스가 부풀어(Bloat) 쿼리가 느려지고, 최악에는 트랜잭션 번호가 바닥나 쓰기가 멈춘다. 자세한 설명은 1절과 2절.

면접 팁: "Dead Tuple을 치운다"에서 멈추지 말고 Wraparound 방지까지 말하면 운영을 아는 사람으로 보인다.
:::

::: details Q2. (기본) VACUUM과 VACUUM FULL의 차이는?
VACUUM은 서비스를 멈추지 않고 Dead Tuple 자리를 "재사용 가능"으로 바꾸기만 하고, VACUUM FULL은 테이블을 새 파일로 통째로 다시 써서 디스크를 운영체제에 돌려주는 대신 그동안 테이블을 완전히 잠근다.

| 항목 | VACUUM | VACUUM FULL |
|---|---|---|
| 락 | SHARE UPDATE EXCLUSIVE (SELECT, INSERT, UPDATE, DELETE 가능) | ACCESS EXCLUSIVE (SELECT도 기다린다) |
| 파일 크기 | 거의 그대로 (테이블 끝의 빈 페이지만 잘라 낸다) | 실제 데이터 크기로 줄어든다 |
| 추가 디스크 | 거의 필요 없다 | 새 사본만큼 필요하다 |

검증용 PostgreSQL 18.6에서 10만 행 테이블을 세 번 UPDATE하자 파일이 3544 kB에서 14 MB로 커졌다. VACUUM 뒤에도 14 MB 그대로였고, VACUUM FULL 뒤에야 3544 kB로 돌아왔다. 평소에는 autovacuum에 맡기고, 이미 부푼 테이블을 운영 중에 줄여야 하면 pg_repack을 쓴다. 자세한 설명은 2절과 4절.
:::

::: details Q3. (기본) 오래 열린 트랜잭션은 왜 문제인가?
열린 트랜잭션이 잡고 있는 스냅샷 이후에 생긴 Dead Tuple은 VACUUM이 지울 수 없어서, 트랜잭션 하나가 데이터베이스 전체의 청소를 멈춰 세우기 때문이다.

VACUUM은 "아직 누군가 볼 수도 있는 옛 버전"을 남겨 둔다. 몇 시간 도는 분석 쿼리나, 무언가를 고친 뒤 커밋하지 않고 방치된 커넥션(idle in transaction)이 있으면, 그 시작 시점 이후의 Dead Tuple이 모두 회수 대상에서 빠진다. 읽기만 한 커넥션은 격리 수준에 따라 다르다. 기본값인 READ COMMITTED에서는 문장이 끝나면 막지 않고, REPEATABLE READ로 열었다면 트랜잭션이 끝날 때까지 막는다([데이터베이스 48장](/study/database/48-mvcc)). 검증용 PostgreSQL 18.6에서 REPEATABLE READ 트랜잭션 하나를 열어 둔 채 10만 행을 UPDATE하고 VACUUM하자 `100000 are dead but not yet removable`이 나왔다. 그 트랜잭션을 커밋한 뒤에야 10만 개가 회수됐다.

그 결과 테이블이 부풀고, 오래된 행을 얼리지도 못해 XID 나이가 계속 오른다. `pg_stat_activity`의 `xact_start`와 `backend_xmin`으로 찾고, `idle_in_transaction_session_timeout`으로 방치된 트랜잭션을 자동으로 끊는다. MySQL(InnoDB)에서도 긴 트랜잭션은 언두 로그 정리(퍼지)를 막아 같은 종류의 문제를 만든다. 자세한 설명은 6절.
:::

::: details Q4. (심화) MySQL(InnoDB)과 PostgreSQL은 MVCC를 어떻게 다르게 구현하는가?
InnoDB는 행을 제자리에서 고치고 옛 값을 언두 로그에 따로 보관하며, PostgreSQL은 옛 행을 테이블 안에 그대로 두고 새 버전을 하나 더 추가한다.

| 항목 | MySQL(InnoDB) | PostgreSQL |
|---|---|---|
| UPDATE | 클러스터드 인덱스의 행을 고치고, 옛 값은 언두 로그에 쓴다 | 테이블에 새 버전을 추가하고, 옛 버전의 xmax에 표시한다 |
| 옛 버전 읽기 | 롤백 포인터를 따라 언두 로그에서 되돌려 만든다 | 테이블에 남은 옛 버전을 그대로 읽는다 |
| 청소 | 퍼지(purge) 스레드가 언두 기록을 지운다 | VACUUM(autovacuum)이 Dead Tuple을 치운다 |
| 대가 | 오래된 스냅샷은 언두 기록을 길게 따라가야 한다 | 청소가 밀리면 테이블과 인덱스가 부푼다 |

PostgreSQL은 롤백이 빠르다. 실패한 트랜잭션의 새 버전은 "무효"로 보면 끝이라 되돌릴 일이 없다. 대신 청소를 VACUUM에 맡기므로 Bloat 관리가 운영의 큰 몫이 된다. InnoDB는 테이블이 덜 부풀지만, 큰 트랜잭션의 롤백은 언두 기록을 하나씩 되돌려야 해서 느리다. 두 DBMS 모두 오래 열린 트랜잭션이 청소를 막는다는 점은 같다. 자세한 설명은 1절, 바탕 개념은 데이터베이스 48장.
:::

::: details Q5. (심화) Autovacuum이 못 따라가면 어떤 증상이 생기고 어떻게 튜닝하는가?
Dead Tuple이 계속 쌓여 테이블과 인덱스가 부풀고 쿼리가 느려지며, 심하면 XID 나이가 계속 오른다. 그래서 큰 테이블은 실행 기준을 낮추고, autovacuum이 한 번에 더 많이 일하게 조정한다.

증상: `pg_stat_user_tables`의 `n_dead_tup`이 줄지 않고 `last_autovacuum`이 오래됐다. 테이블 크기가 데이터 증가보다 빨리 커진다. `age(relfrozenxid)`가 2억을 넘어서도 계속 오른다.

튜닝 순서:

1. 오래 열린 트랜잭션부터 찾는다. 이것이 있으면 무엇을 바꿔도 회수되지 않는다.
2. 큰 테이블은 테이블별로 `autovacuum_vacuum_scale_factor`를 0.01 정도로 낮춘다. 기본값 0.2는 10억 행 테이블에서 Dead Tuple 2억 개를 기다린다(PostgreSQL 18은 `autovacuum_vacuum_max_threshold`로 1억에서 상한을 둔다).
3. `autovacuum_vacuum_cost_limit`을 올리거나 `autovacuum_vacuum_cost_delay`를 낮춰 쉬는 시간을 줄인다.
4. 바쁜 테이블이 많으면 `autovacuum_max_workers`를 늘린다. 비용 한도는 워커끼리 나눠 쓰므로 cost_limit도 함께 올린다.

자세한 설명은 3절.
:::

::: details Q6. (심화) Transaction ID Wraparound란 무엇이고 어떻게 막는가?
32비트 트랜잭션 ID(XID)가 한 바퀴 돌면서 오래된 행이 "미래에 쓰인 행"으로 보여 갑자기 안 보이게 되는 사고이고, VACUUM이 오래된 행을 미리 얼려(freeze) 막는다.

PostgreSQL은 XID를 2^32(약 42억) 크기의 원 위에서 비교한다. 현재 XID 기준으로 약 21억 개는 과거, 약 21억 개는 미래다. 그래서 얼리지 않은 행의 xmin이 약 21억 개 넘게 뒤처지면 미래로 뒤집혀 보이지 않게 된다. 얼린 행은 비교에서 빠져 언제나 과거로 보인다.

막는 장치는 단계별로 있다. 테이블의 XID 나이가 2억(`autovacuum_freeze_max_age`)이 되면 autovacuum이 강제로 VACUUM한다(autovacuum을 꺼 둬도 돈다). 16억(`vacuum_failsafe_age`)이면 VACUUM이 비상 모드로 빨리 끝낸다. 그래도 밀려 랩어라운드까지 300만 개만 남으면 새 XID 할당을 거부해 쓰기가 멈춘다.

운영에서는 `age(datfrozenxid)`를 감시하고, 나이가 줄지 않으면 오래 열린 트랜잭션, 오래된 준비된 트랜잭션(prepared transaction), 오래된 복제 슬롯부터 찾는다. 자세한 설명은 5절.

면접 팁: "XID 나이가 2억을 넘으면 읽기 전용이 된다"는 흔한 오답이다. 2억은 강제 VACUUM이 시작되는 지점이고, 쓰기가 멈추는 것은 약 21억 근처다.
:::

::: details Q7. (심화) 서비스를 멈추지 않고 Table Bloat를 줄이려면 어떻게 하는가?
VACUUM FULL은 테이블을 잠그므로, 운영 중에는 pg_repack으로 새 테이블을 만들어 바꿔치기한다.

Bloat는 Dead Tuple이 치워진 뒤에도 파일이 커진 채로 남은 빈 공간이다. 먼저 `pgstattuple` 확장의 `free_percent`로 빈 공간 비율을 잰다. `n_dead_tup`이 0이어도 파일은 부풀어 있을 수 있다.

pg_repack은 다음 순서로 일한다.

1. 원본 테이블에 트리거를 달아 바뀌는 행을 로그 테이블에 적는다.
2. 새 테이블로 행을 복사하고 인덱스를 만든다.
3. 로그 테이블에 쌓인 변경을 새 테이블에 적용한다.
4. 시스템 카탈로그에서 두 테이블을 맞바꾸고 옛 테이블을 지운다.

ACCESS EXCLUSIVE 락은 처음과 마지막에 아주 잠깐만 잡는다. 대신 테이블 크기만큼 여유 디스크가 필요하다. 기본 키나 NOT NULL 고유 인덱스가 있어야 하고, 도중에 그 테이블에 DDL을 하면 안 된다. 근본 대책은 autovacuum 튜닝으로 Bloat가 다시 생기지 않게 하는 것이다. 자세한 설명은 4절.
:::

::: info 학습 목표
- PostgreSQL이 UPDATE와 DELETE 때 Dead Tuple을 남기는 이유를 InnoDB의 언두 로그 방식과 비교해 설명할 수 있다.
- VACUUM과 VACUUM FULL의 차이(락, 파일 크기)를 설명하고 상황에 맞게 고를 수 있다.
- autovacuum이 언제 도는지 계산하고, 큰 테이블에 맞게 테이블별로 조정할 수 있다.
- Table Bloat를 재고, pg_repack으로 서비스 중단 없이 줄이는 방법을 설명할 수 있다.
- Transaction ID Wraparound와 오래 열린 트랜잭션의 위험을 감지하고 대응할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 48장 읽는 사람과 쓰는 사람이 서로 막지 않게: MVCC](/study/database/48-mvcc), [데이터베이스 33장 데이터는 디스크에 어떻게 놓이나](/study/database/33-pages-buffer-pool), [10장 모니터링 지표](/study/db-optimization/10-monitoring)
- 이 장에서 처음 나오는 말
  - Dead Tuple: UPDATE나 DELETE 뒤에 남은 옛 행 버전 가운데, 이제 어떤 트랜잭션도 보지 않는 것.
  - VACUUM: Dead Tuple을 치워 그 자리를 다시 쓸 수 있게 하는 PostgreSQL의 청소 명령.
  - autovacuum: VACUUM을 알아서 돌려 주는 PostgreSQL의 백그라운드 프로세스.
  - Table Bloat: 빈 공간 때문에 테이블 파일이 실제 데이터보다 커진 상태.
  - XID(트랜잭션 ID): PostgreSQL이 트랜잭션마다 붙이는 32비트 번호.
  - 얼리기(freeze): 오래된 행에 "누구에게나 과거"라는 표시를 해서 XID 비교에서 빼는 일.
:::

도서관 대출 장부를 떠올려 보자. 연필로 지우고 고쳐 쓰는 대신, 옛 줄에 줄을 긋고 새 줄을 아래에 쓰는 장부가 있다. 누가 언제 무엇을 봤는지 따지기는 쉽지만, 줄 그은 줄이 쌓이면 장부가 금방 두꺼워진다. 그래서 가끔 아무도 안 보는 줄을 지워 빈칸으로 만들어 줄 사람이 필요하다. PostgreSQL에서 그 일을 하는 것이 VACUUM이다.

이 빈칸은 장부에서 뜯어내지 않고 남겨 두었다가 다음 기록에 쓴다. 그래서 장부(파일)의 두께는 그대로다. 장부를 새로 옮겨 적어 얇게 만드는 것은 VACUUM FULL이다.

## 1. Dead Tuple: PostgreSQL이 청소를 해야 하는 이유

이 절에서는 UPDATE 한 번이 테이블 안에서 실제로 무슨 일을 하는지 본다. 이것을 알면 VACUUM이 왜 필요한지, MySQL과 무엇이 다른지가 한 번에 보인다.

### MVCC에서 Dead Tuple이 발생하는 원리

MVCC(Multi-Version Concurrency Control, 다중 버전 동시성 제어)는 한 행의 여러 버전을 함께 두어, 읽는 트랜잭션과 쓰는 트랜잭션이 서로 기다리지 않게 하는 방식이다. 읽는 쪽은 스냅샷(어느 시점에 커밋돼 있던 데이터의 모습)에 맞는 버전을 고른다. MVCC의 바탕 개념은 [데이터베이스 48장](/study/database/48-mvcc)에서 다룬다.

PostgreSQL은 MVCC(Multi-Version Concurrency Control) 방식으로 동시성을 처리한다. 트랜잭션이 행을 UPDATE하거나 DELETE할 때 기존 행을 제자리에서 변경하지 않는다. 대신 새 버전의 행을 삽입하고 기존 행에 삭제 표시(xmax)를 남긴다.

모든 행에는 눈에 보이지 않는 시스템 컬럼(열)이 있다. 이 장에서 쓰는 것은 셋이다.

| 시스템 컬럼 | 뜻 |
|---|---|
| `xmin` | 이 버전을 만든 트랜잭션의 번호(XID) |
| `xmax` | 이 버전을 지우거나 새 버전으로 바꾼 트랜잭션의 번호. 아직 없으면 0 |
| `ctid` | 이 버전이 놓인 자리. (페이지 번호, 페이지 안 순번) |

XID(Transaction ID, 트랜잭션 ID)는 PostgreSQL이 데이터를 바꾸는 트랜잭션마다 붙이는 32비트 번호다. 직접 확인해 보자. 행 하나를 넣고 UPDATE한 뒤 시스템 컬럼을 함께 읽는다(PostgreSQL 18.6).

```sql
CREATE TABLE users (id int PRIMARY KEY, name text);
INSERT INTO users VALUES (1, 'Alice');
SELECT ctid, xmin, xmax, id, name FROM users;
```

| ctid | xmin | xmax | id | name |
|---|---|---|---|---|
| (0,1) | 1024 | 0 | 1 | Alice |

```sql
UPDATE users SET name = 'Bob' WHERE id = 1;
SELECT ctid, xmin, xmax, id, name FROM users;
```

| ctid | xmin | xmax | id | name |
|---|---|---|---|---|
| (0,2) | 1025 | 0 | 1 | Bob |

같은 `id = 1`인데 자리(ctid)가 (0,1)에서 (0,2)로 바뀌었다. 고친 것이 아니라 새 버전을 만들었다는 뜻이다. XID 숫자는 서버마다, 실행할 때마다 다르다.

옛 버전 (0,1)은 어디로 갔을까? `pageinspect` 확장으로 페이지 0을 그대로 들여다보면 두 버전이 함께 있다. 이 확장은 슈퍼유저만 쓸 수 있는 진단 도구다.

```sql
CREATE EXTENSION IF NOT EXISTS pageinspect;
SELECT lp, lp_flags, t_xmin, t_xmax, t_ctid
FROM heap_page_items(get_raw_page('users', 0));
```

| lp | lp_flags | t_xmin | t_xmax | t_ctid |
|---|---|---|---|---|
| 1 | 1 | 1024 | 1025 | (0,2) |
| 2 | 1 | 1025 | 0 | (0,2) |

- `lp`는 페이지 안 순번이다. 1번이 옛 버전('Alice'), 2번이 새 버전('Bob')이다.
- 1번의 `t_xmax = 1025`는 "트랜잭션 1025가 이 버전을 대체했다"는 표시다.
- 1번의 `t_ctid = (0,2)`는 다음 버전의 자리를 가리킨다.

![같은 UPDATE를 PostgreSQL은 새 버전 추가로, InnoDB는 제자리 수정과 언두 로그로 처리한다](/images/study-db-optimization/11-mvcc-update-light.png)
![같은 UPDATE를 PostgreSQL은 새 버전 추가로, InnoDB는 제자리 수정과 언두 로그로 처리한다](/images/study-db-optimization/11-mvcc-update-dark.png)

이렇게 남겨진 구버전 행을 Dead Tuple이라고 한다. 튜플(tuple)은 PostgreSQL 문서가 행 버전을 부르는 말이고, Dead Tuple은 "죽은 행 버전"이다. 정확히는 UPDATE한 트랜잭션이 커밋되고, 그 전에 시작한 트랜잭션이 모두 끝나서 이제 누구도 이 버전을 볼 수 없게 됐을 때 "죽었다"고 한다. 그 전까지는 옛 스냅샷을 쓰는 트랜잭션이 읽을 수 있으므로 지우면 안 된다. DELETE도 같다. 행을 바로 지우지 않고 xmax만 적어 두므로, 커밋 뒤 아무도 안 보게 되면 Dead Tuple이 된다.

Dead Tuple은 디스크 공간을 차지하고 순차 스캔 속도를 저하시킨다. 테이블을 처음부터 끝까지 읽는 쿼리는 죽은 버전이 든 페이지까지 읽어야 하고, 인덱스에도 죽은 버전을 가리키는 항목이 남는다. 이것을 치우는 일이 VACUUM이다.

### InnoDB는 같은 일을 어떻게 하는가

MySQL의 InnoDB도 MVCC를 쓰지만 방법이 다르다. 위 그림의 오른쪽처럼 InnoDB는 클러스터드 인덱스(행이 기본 키 순서로 저장된 B+Tree)의 행을 제자리에서 고친다. 고치기 전의 값은 언두 로그(undo log, 되돌리기용 기록)에 따로 적고, 행에는 그 기록을 가리키는 롤백 포인터를 남긴다. 옛 스냅샷으로 읽는 트랜잭션은 롤백 포인터를 따라가 옛 값을 되살려 읽는다. 아무도 옛 값을 안 보게 되면 퍼지(purge) 스레드가 언두 기록을 지운다.

| 항목 | MySQL(InnoDB) | PostgreSQL |
|---|---|---|
| 새 값 | 원래 자리에서 고친다 | 테이블 안 빈자리에 새 버전을 추가한다 |
| 옛 값 | 언두 로그로 옮긴다 | 테이블 안에 그대로 남는다 |
| 청소 담당 | 퍼지 스레드 | VACUUM(autovacuum) |
| 청소가 밀리면 | 언두 로그가 쌓인다 (`SHOW ENGINE INNODB STATUS`의 History list length가 커진다) | 테이블과 인덱스가 부푼다 (Table Bloat) |
| 롤백 | 언두 기록을 하나씩 되돌린다 | 새 버전을 무효로 보면 끝난다 |

어느 쪽이 낫다기보다 청소의 짐을 어디에 두느냐의 차이다. PostgreSQL은 쓰기와 롤백이 단순한 대신, 테이블 안의 청소를 VACUUM이 맡는다. 그래서 PostgreSQL 운영의 큰 몫이 VACUUM 관리다. MVCC와 언두 로그의 바탕 개념은 [데이터베이스 48장](/study/database/48-mvcc)에서 다룬다.

### pg_stat_user_tables로 Dead Tuple 확인

테이블마다 Dead Tuple이 얼마나 쌓였는지는 통계 뷰 `pg_stat_user_tables`에서 본다. PostgreSQL이 테이블마다 행이 몇 번 들어가고 고쳐지고 지워졌는지 세어 둔 값이다.

```sql
SELECT
    schemaname,
    relname AS table_name,
    n_live_tup,
    n_dead_tup,
    round(n_dead_tup * 100.0 / NULLIF(n_live_tup + n_dead_tup, 0), 2) AS dead_ratio_pct,
    last_autovacuum,
    last_vacuum
FROM pg_stat_user_tables
WHERE n_dead_tup > 0
ORDER BY n_dead_tup DESC
LIMIT 20;
```

- `n_live_tup`, `n_dead_tup`: 살아 있는 행 수와 Dead Tuple 수의 추정값이다.
- `dead_ratio_pct`: 전체 행 버전 가운데 Dead Tuple의 비율(%)이다. `NULLIF(..., 0)`은 빈 테이블에서 0으로 나누는 오류를 막는다.
- `last_autovacuum`, `last_vacuum`: autovacuum과 사람이 돌린 VACUUM이 마지막으로 끝난 시각이다. 한 번도 안 돌았으면 NULL이다.

아래 "직접 해 보기"의 `accounts` 테이블을 세 번 UPDATE한 직후 실행한 결과다(PostgreSQL 18.6).

| schemaname | table_name | n_live_tup | n_dead_tup | dead_ratio_pct | last_autovacuum | last_vacuum |
|---|---|---|---|---|---|---|
| public | accounts | 100000 | 300000 | 75.00 | NULL | NULL |

`dead_ratio_pct`가 10% 이상이면 VACUUM이 충분히 실행되지 않는다는 신호다. 다만 이것은 운영 경보 기준의 예시다. 3절에서 보듯 기본 설정의 autovacuum은 Dead Tuple이 살아 있는 행의 20%를 넘어야 돈다. 그 순간의 비율은 약 16.7%(0.2 ÷ 1.2)이므로, 기본 설정 테이블이라면 10%를 조금 넘었다고 바로 이상은 아니다. 비율과 함께 `last_autovacuum`이 얼마나 오래됐는지를 같이 본다.

### 직접 해 보기: UPDATE를 반복하면 Dead Tuple이 쌓인다

숫자로 확인해 보자. 10만 행 테이블을 만들고 모든 행을 세 번 고친다. 결과가 흔들리지 않도록 이 실험 테이블만 autovacuum을 껐다(`autovacuum_enabled = false`). 운영 테이블에서는 끄지 않는다.

```sql
CREATE TABLE accounts (id int PRIMARY KEY, balance int NOT NULL)
    WITH (autovacuum_enabled = false);
INSERT INTO accounts SELECT g, 1000 FROM generate_series(1, 100000) g;

-- 모든 행을 고친다. 세 번 따로 실행했다
UPDATE accounts SET balance = balance + 1;
UPDATE accounts SET balance = balance + 1;
UPDATE accounts SET balance = balance + 1;
```

- `generate_series(1, 100000)`은 1부터 100000까지 숫자 행을 만들어 내는 PostgreSQL 함수다.
- UPDATE 한 번에 10만 개의 새 버전이 생기고 10만 개의 옛 버전이 남는다.

단계마다 아래 쿼리로 행 수와 파일 크기를 쟀다. `pg_relation_size`는 인덱스를 뺀 테이블 본문 파일의 크기다.

```sql
SELECT relname, n_live_tup, n_dead_tup,
       round(n_dead_tup * 100.0 / NULLIF(n_live_tup + n_dead_tup, 0), 2) AS dead_ratio_pct,
       pg_size_pretty(pg_relation_size(relid)) AS table_size
FROM pg_stat_user_tables
WHERE relname = 'accounts';
```

| 시점 | n_live_tup | n_dead_tup | dead_ratio_pct | table_size |
|---|---|---|---|---|
| 적재 직후 | 100000 | 0 | 0.00 | 3544 kB |
| UPDATE 3번 뒤 | 100000 | 300000 | 75.00 | 14 MB |

살아 있는 행은 10만 개 그대로인데 Dead Tuple이 30만 개 쌓였고, 파일은 4배가 됐다. 세 번의 UPDATE가 남긴 옛 버전 30만 개가 모두 파일 안에 그대로 있기 때문이다. 다음 절에서 이 테이블에 VACUUM과 VACUUM FULL을 차례로 돌려 본다.

### HOT 업데이트: VACUUM 없이 치워지는 경우 (심화)

::: info 처음 읽는다면
이 절은 UPDATE가 많은 테이블을 튜닝할 때 필요한 세부다. 처음에는 건너뛰고 2절로 가도 된다.
:::

PostgreSQL에는 HOT(Heap-Only Tuple) 업데이트라는 최적화가 있다. 두 조건이 맞으면 새 버전을 만들 때 인덱스 항목을 새로 추가하지 않는다.

1. UPDATE가 어떤 인덱스에도 들어 있지 않은 컬럼만 바꾼다.
2. 새 버전이 옛 버전과 같은 페이지에 들어갈 빈자리가 있다.

HOT으로 생긴 옛 버전은 VACUUM을 기다리지 않고, 그 페이지를 읽는 평소 쿼리가 지나가면서 정리(pruning)할 수 있다. 그래서 자주 바뀌는 컬럼에는 인덱스를 함부로 걸지 않는 것이 좋다. 테이블의 fillfactor를 100보다 낮게(예: 90) 두면 페이지마다 빈자리가 남아 HOT 비율이 올라간다. HOT으로 처리된 UPDATE 수는 `pg_stat_user_tables.n_tup_hot_upd`에서 본다. 위 실험은 적재 직후 페이지가 꽉 차 있어서, UPDATE 30만 번 가운데 HOT은 75번(`n_tup_hot_upd`)뿐이었고 나머지 299,925번은 새 버전이 다른 페이지로 갔다(`n_tup_newpage_upd`).

## 2. VACUUM과 VACUUM FULL

이 절에서는 VACUUM이 정확히 무엇을 하고, VACUUM FULL과 무엇이 다른지 본다. 둘의 차이는 "서비스를 멈추느냐"와 "파일이 줄어드느냐"로 정리된다.

### VACUUM이 하는 일

VACUUM은 테이블을 훑으며 네 가지를 한다.

1. Dead Tuple을 치우고, 그 버전을 가리키던 인덱스 항목도 지운다.
2. 빈자리를 빈 공간 지도(FSM, Free Space Map)에 적는다. 다음 INSERT와 UPDATE가 이 지도를 보고 빈자리를 다시 쓴다.
3. 가시성 맵(visibility map)에 "이 페이지의 행은 모두 누구에게나 보인다"는 표시를 켠다. Index Only Scan은 이 표시가 켜진 페이지에서 테이블을 다시 읽지 않는다.
4. 충분히 오래된 행을 얼린다(freeze). 5절의 Transaction ID Wraparound를 막는 일이다.

`VACUUM ANALYZE`로 돌리면 옵티마이저가 쓰는 통계도 함께 갱신한다. 통계와 실행 계획의 관계는 [데이터베이스 40장](/study/database/40-optimizer)에서 다룬다.

### VACUUM vs VACUUM FULL

| 항목 | VACUUM | VACUUM FULL |
|------|--------|-------------|
| 동작 방식 | Dead Tuple 표시를 재사용 가능으로 변경 | 테이블을 새 파일로 완전 재작성 |
| 락 수준 | ShareUpdateExclusiveLock (DML 가능) | ACCESS EXCLUSIVE (모든 접근 차단) |
| 디스크 반환 | OS에 반환하지 않음 (재사용만 가능) | OS에 완전 반환 |
| 실행 시간 | 빠름 | 느림 (테이블 크기에 비례) |
| 서비스 영향 | 없음 | 실행 중 테이블 접근 불가 |
| 권장 용도 | 정기 운영 | 긴급 공간 회수, Table Bloat 해소 |

표의 락 이름을 풀어 보자. 락(lock, 잠금)은 여러 트랜잭션이 같은 테이블을 동시에 건드릴 때 순서를 정하는 장치다.

- SHARE UPDATE EXCLUSIVE(표의 ShareUpdateExclusiveLock): 같은 테이블에 VACUUM이나 스키마 변경이 동시에 도는 것만 막는 약한 락이다. SELECT, INSERT, UPDATE, DELETE는 그대로 돈다. 다만 그 사이 `ALTER TABLE`로 테이블 정의를 바꾸지는 못한다.
- ACCESS EXCLUSIVE: 가장 강한 락이다. SELECT까지 모든 접근이 VACUUM FULL이 끝날 때까지 기다린다.

표를 읽을 때 알아 둘 점이 셋 있다.

- 디스크 반환의 예외: 일반 VACUUM도 테이블 맨 끝의 페이지가 통째로 비면 그 부분을 잘라 OS에 돌려준다. 이때 ACCESS EXCLUSIVE 락을 아주 잠깐 잡아야 해서, 락을 바로 얻지 못하면 건너뛴다. PostgreSQL 18부터는 이 동작을 서버 설정 `vacuum_truncate`로도 끌 수 있다(기본값 on).
- "서비스 영향 없음"은 DML을 막지 않는다는 뜻이다. VACUUM도 디스크를 읽고 쓰므로 I/O 부하는 있다. 부하 조절은 4절의 `vacuum_cost_delay`에서 다룬다.
- VACUUM FULL은 새 파일을 다 쓴 뒤에 옛 파일을 지운다. 그래서 실행하는 동안 테이블(살아 있는 행)과 인덱스 크기만큼 여유 디스크가 더 필요하다. 디스크가 꽉 차서 VACUUM FULL을 하려다 실패하는 일이 흔하다.

### 명령 예

```sql
-- 일반 VACUUM (DML 차단 없음)
VACUUM VERBOSE users;

-- Dead Tuple 회수 + 통계 갱신
VACUUM ANALYZE users;

-- 테이블 완전 재작성 (서비스 중단 필요)
VACUUM FULL users;
```

- `VERBOSE`는 무엇을 얼마나 치웠는지 자세히 출력한다. 괄호를 쓴 `VACUUM (VERBOSE) users;`도 같은 뜻이다.
- 세 명령 모두 트랜잭션 블록(BEGIN ~ COMMIT) 안에서는 실행할 수 없다.
- 테이블 이름을 빼면 현재 데이터베이스의 모든 테이블을 처리한다.

### 직접 해 보기: VACUUM 뒤에도 파일은 줄지 않는다

1절에서 Dead Tuple 30만 개를 쌓은 `accounts` 테이블에 VACUUM을 돌린다. `VERBOSE` 출력에서 중요한 줄만 옮겼다.

```sql
VACUUM (VERBOSE) accounts;
```

```
tuples: 300000 removed, 100000 remain, 0 are dead but not yet removable
removable cutoff: 16619, which was 0 XIDs old when operation ended
index scan needed: 1328 pages from table (75.03% of total) had 300000 dead item identifiers removed
```

- `tuples: 300000 removed`: Dead Tuple 30만 개를 치웠다. `100000 remain`은 살아 있는 행이다.
- `0 are dead but not yet removable`: 죽었지만 누가 아직 볼 수 있어 못 치운 버전이 0개다. 6절에서 이 숫자가 0이 아닌 경우를 본다.
- `removable cutoff`: 이 XID보다 먼저 끝난 트랜잭션이 남긴 버전만 치울 수 있다는 기준선이다.
- `index scan needed`: Dead Tuple이 있던 페이지가 전체의 75%였고, 인덱스에서도 그 항목을 지웠다.

이어서 단계마다 1절의 측정 쿼리와 `pgstattuple`(4절에서 설명하는 정밀 측정 확장)의 빈 공간 비율을 쟀다.

| 단계 | n_dead_tup | 파일 크기 | 빈 공간(pgstattuple free_percent) |
|---|---|---|---|
| ① 적재 직후 | 0 | 3544 kB | 0.5% |
| ② UPDATE 3번 뒤 | 300000 | 14 MB | 0.4% (Dead Tuple이 66.2%를 차지) |
| ③ VACUUM 뒤 | 0 | 14 MB | 74.8% |
| ④ 다시 UPDATE 1번 | 100000 | 14 MB | 안 쟀다 |
| ⑤ VACUUM FULL 뒤 | 100000 (통계가 아직 안 바뀜) | 3544 kB | 0.5% |
| ⑥ ANALYZE 뒤 | 0 | 3544 kB | 안 쟀다 |

![10만 행 테이블을 UPDATE, VACUUM, VACUUM FULL 하는 동안 테이블 파일의 모양](/images/study-db-optimization/11-vacuum-pages-light.png)
![10만 행 테이블을 UPDATE, VACUUM, VACUUM FULL 하는 동안 테이블 파일의 모양](/images/study-db-optimization/11-vacuum-pages-dark.png)

표와 그림에서 읽을 것은 네 가지다.

1. ③ VACUUM은 Dead Tuple을 0으로 만들었지만 파일은 14 MB 그대로다. 그 대신 파일의 74.8%가 빈 공간이 됐다. 이렇게 파일이 실제 데이터보다 커진 상태가 Table Bloat다.
2. ④ 다시 UPDATE해도 파일이 커지지 않았다. 새 버전이 VACUUM이 만든 빈자리에 들어갔기 때문이다. VACUUM의 목적은 파일을 줄이는 것이 아니라 "더 커지지 않게" 하는 것이다.
3. ⑤ VACUUM FULL은 살아 있는 행만 새 파일에 옮겨 써서 3544 kB로 돌아왔다.
4. ⑤에서 `n_dead_tup`이 100000으로 남은 것은 VACUUM FULL이 통계 카운터를 갱신하지 않기 때문이다. 실제 Dead Tuple은 0이다(`pgstattuple`로 확인했다). ⑥ ANALYZE를 돌리자 0으로 맞춰졌다. 숫자 하나만 보고 판단하지 말아야 하는 예다.

## 3. Autovacuum 튜닝

사람이 테이블마다 VACUUM을 챙길 수는 없다. 그래서 PostgreSQL은 autovacuum이라는 백그라운드 프로세스가 테이블을 돌아보며 필요한 곳에 VACUUM과 ANALYZE를 알아서 돌린다. 이 절에서는 autovacuum이 "언제" 도는지 계산해 보고, 큰 테이블에서 기본값이 왜 모자란지, 어떻게 고치는지 본다.

### 기본값의 한계

autovacuum은 데이터베이스마다 1분(`autovacuum_naptime`, 기본 60초)에 한 번씩 둘러보며, 테이블마다 Dead Tuple 수가 기준선을 넘었는지 본다. 기준선은 두 설정값으로 만든다. 고정 개수인 threshold와 테이블 크기에 비례하는 scale factor다.

```
VACUUM 실행 조건:
  n_dead_tup >= autovacuum_vacuum_threshold + autovacuum_vacuum_scale_factor * n_live_tup

기본값:
  autovacuum_vacuum_threshold    = 50
  autovacuum_vacuum_scale_factor = 0.2  (20%)
```

정확히는 `n_live_tup` 대신 `pg_class.reltuples`(마지막 VACUUM이나 ANALYZE가 추정한 행 수)를 쓴다. 뜻은 같다. "행 수의 20%에 50개를 더한 만큼 Dead Tuple이 쌓이면 VACUUM한다."

PostgreSQL 18에서는 여기에 상한이 하나 더 붙었다. 새 설정 `autovacuum_vacuum_max_threshold`(기본값 1억)가 기준선의 최댓값이다.

```
PostgreSQL 18의 VACUUM 실행 조건:
  n_dead_tup >= min(autovacuum_vacuum_max_threshold,
                    autovacuum_vacuum_threshold + autovacuum_vacuum_scale_factor * reltuples)

기본값: autovacuum_vacuum_max_threshold = 100000000 (1억, -1이면 상한 없음)
```

10억 건 테이블의 경우:
```
50 + 0.2 × 1,000,000,000 = 200,000,050
```

PostgreSQL 17까지는 Dead Tuple이 2억 건 이상 쌓여야 autovacuum이 실행된다. 10억 건 테이블에 초당 수천 건의 UPDATE가 발생하면 2억 건에 도달하는 데 오래 걸리지 않으며, 그동안 Table Bloat가 심각해진다. 예를 들어 초당 5,000건이면 약 11시간이다. PostgreSQL 18은 상한 덕분에 1억 건에서 돌지만, 그래도 1억 개의 Dead Tuple을 한 번에 치우는 큰 작업이 된다.

| 테이블 행 수 | 기준선 (17까지) | 기준선 (18 기본값) | 테이블별 설정 (scale 0.01, threshold 1000) |
|---|---|---|---|
| 1만 | 2,050 | 2,050 | 1,100 |
| 100만 | 200,050 | 200,050 | 11,000 |
| 1억 | 20,000,050 | 20,000,050 | 1,001,000 |
| 10억 | 200,000,050 | 100,000,000 | 10,001,000 |

표처럼 작은 테이블에서는 기본값이 적당하고, 큰 테이블일수록 기다리는 양이 커진다. 그래서 큰 테이블만 골라 기준을 낮춘다.

### 테이블별 Autovacuum 오버라이드

대형 테이블은 테이블 수준의 스토리지 파라미터로 기본값을 재정의한다. 스토리지 파라미터는 `ALTER TABLE ... SET (...)`으로 테이블 하나에만 주는 설정이다.

```sql
-- 1억 건 이상 테이블: scale_factor를 1%로 낮춤
ALTER TABLE orders SET (
    autovacuum_vacuum_scale_factor = 0.01,   -- 1%
    autovacuum_vacuum_threshold = 1000,
    autovacuum_analyze_scale_factor = 0.005,
    autovacuum_analyze_threshold = 500
);

-- 초고빈도 업데이트 테이블: 고정 건수 기반
ALTER TABLE user_sessions SET (
    autovacuum_vacuum_scale_factor = 0,      -- scale 비례 비활성화
    autovacuum_vacuum_threshold = 10000,     -- 10,000건마다 실행
    autovacuum_vacuum_cost_delay = 2         -- I/O 부하 조절 (ms)
);
```

- `orders`: Dead Tuple이 행 수의 1%(+1000)를 넘으면 VACUUM한다. `autovacuum_analyze_*`는 같은 방식으로 ANALYZE(통계 갱신) 기준을 정한다. 기본값은 threshold 50, scale factor 0.1이다.
- `user_sessions`: scale factor를 0으로 두면 테이블 크기와 상관없이 Dead Tuple 10,000건마다 돈다. 다만 autovacuum은 1분마다 둘러보므로 "정확히 10,000건마다"가 아니라 "둘러볼 때 10,000건을 넘었으면"이다.
- `autovacuum_vacuum_cost_delay = 2`는 이 테이블의 VACUUM이 일정량 일할 때마다 2ms 쉰다는 뜻이다(4절). PostgreSQL 12부터 기본값이 2ms라서 이 줄은 기본값을 명시한 것과 같다.

PostgreSQL 18부터는 상한도 테이블별로 줄 수 있다. 검증용 PostgreSQL 18.6에서 다음 문장이 그대로 들어갔다.

```sql
ALTER TABLE orders SET (autovacuum_vacuum_max_threshold = 500000);
```

### 현재 Autovacuum 설정 확인

```sql
-- 전역 설정
SELECT name, setting, unit
FROM pg_settings
WHERE name LIKE 'autovacuum%'
ORDER BY name;

-- 테이블별 오버라이드 설정
SELECT
    relname,
    reloptions
FROM pg_class
WHERE reloptions IS NOT NULL
  AND relkind = 'r'
ORDER BY relname;
```

첫 쿼리를 PostgreSQL 18.6 기본 설정에서 실행한 결과다.

| name | setting | unit |
|---|---|---|
| autovacuum | on | NULL |
| autovacuum_analyze_scale_factor | 0.1 | NULL |
| autovacuum_analyze_threshold | 50 | NULL |
| autovacuum_freeze_max_age | 200000000 | NULL |
| autovacuum_max_workers | 3 | NULL |
| autovacuum_multixact_freeze_max_age | 400000000 | NULL |
| autovacuum_naptime | 60 | s |
| autovacuum_vacuum_cost_delay | 2 | ms |
| autovacuum_vacuum_cost_limit | -1 | NULL |
| autovacuum_vacuum_insert_scale_factor | 0.2 | NULL |
| autovacuum_vacuum_insert_threshold | 1000 | NULL |
| autovacuum_vacuum_max_threshold | 100000000 | NULL |
| autovacuum_vacuum_scale_factor | 0.2 | NULL |
| autovacuum_vacuum_threshold | 50 | NULL |
| autovacuum_worker_slots | 16 | NULL |
| autovacuum_work_mem | -1 | kB |

- `autovacuum_max_workers = 3`: 동시에 도는 autovacuum 워커는 최대 3개다. PostgreSQL 18의 새 설정 `autovacuum_worker_slots`(기본 16)는 워커 자리를 미리 잡아 두는 수로, 이 범위 안에서는 `autovacuum_max_workers`를 재시작 없이 바꿀 수 있다.
- `autovacuum_vacuum_cost_limit = -1`: -1은 "일반 VACUUM의 `vacuum_cost_limit`(기본 200)을 쓴다"는 뜻이다.
- `autovacuum_work_mem = -1`: -1은 `maintenance_work_mem`(기본 64MB)을 쓴다는 뜻이다.
- `autovacuum_vacuum_insert_*`: INSERT만 많은 테이블을 위한 기준이다. 아래 "autovacuum_vacuum_threshold 활용"에서 다룬다.

두 번째 쿼리는 위에서 바꾼 테이블들을 보여 준다(실험용 테이블 행은 뺐다).

| relname | reloptions |
|---|---|
| audit_logs | {autovacuum_enabled=false} |
| large_table | {autovacuum_vacuum_cost_delay=20} |
| orders | {autovacuum_vacuum_scale_factor=0.01,autovacuum_vacuum_threshold=1000,autovacuum_analyze_scale_factor=0.005,autovacuum_analyze_threshold=500,autovacuum_vacuum_max_threshold=500000} |
| user_sessions | {autovacuum_vacuum_scale_factor=0,autovacuum_vacuum_threshold=10000,autovacuum_vacuum_cost_delay=2} |

### autovacuum_vacuum_threshold 활용

`autovacuum_vacuum_threshold`는 scale_factor 계산과 독립적으로 더해지는 최솟값이다. 소형 테이블에서 50건으로는 너무 자주 VACUUM이 실행될 수 있으므로, 테이블 특성에 맞게 조정한다. 예를 들어 행이 100개뿐인 설정 테이블은 기준선이 50 + 20 = 70이라 조금만 고쳐도 VACUUM이 돈다. 이런 테이블은 threshold를 올려도 된다.

```sql
-- 로그성 테이블: 삽입만 하고 UPDATE/DELETE 없음 → Autovacuum 비활성화
ALTER TABLE audit_logs SET (autovacuum_enabled = false);
```

::: warning INSERT만 하는 테이블도 VACUUM이 필요하다
위 예처럼 autovacuum을 끄기 전에 두 가지를 알아 둔다.

- INSERT만 해도 VACUUM이 할 일이 있다. 새 행을 얼리고(5절) 가시성 맵을 켜는 일이다. 그래서 PostgreSQL 13부터 autovacuum은 INSERT 수로도 돈다(`autovacuum_vacuum_insert_threshold` 1000 + `autovacuum_vacuum_insert_scale_factor` 0.2). PostgreSQL 18은 여기에 "아직 얼리지 않은 페이지의 비율"을 곱해, 이미 얼린 부분이 많으면 덜 돈다.
- `autovacuum_enabled = false`로도 Wraparound를 막는 강제 VACUUM은 막을 수 없다. 얼리기를 미뤄 둔 만큼, 나중에 XID 나이 2억이 됐을 때 큰 테이블 전체를 한꺼번에 훑는 무거운 VACUUM이 돈다.

그래서 INSERT만 하는 테이블도 보통은 autovacuum을 그대로 두는 편이 낫다. 끈다면 한가한 시간에 직접 `VACUUM`을 돌리는 계획을 함께 세운다.
:::

### autovacuum이 못 따라갈 때

기준을 낮춰도 autovacuum이 쌓이는 속도를 못 따라가는 경우가 있다. 증상은 다음과 같다.

- `n_dead_tup`이 내려가지 않고 `last_autovacuum`이 몇 시간, 며칠 전이다.
- 테이블 크기가 데이터가 느는 속도보다 빨리 커진다.
- 지금 도는 VACUUM이 늘 워커 수만큼 꽉 차 있다.

지금 도는 VACUUM과 진행 정도는 `pg_stat_progress_vacuum`에서 본다.

```sql
SELECT pid, relid::regclass AS table_name, phase, heap_blks_total, heap_blks_scanned
FROM pg_stat_progress_vacuum;
```

`phase`는 지금 단계(테이블 훑기, 인덱스 정리 등)이고, `heap_blks_scanned / heap_blks_total`이 진행률이다. 아무것도 안 돌고 있으면 결과가 0행이다.

원인과 조치는 순서대로 본다.

1. 오래 열린 트랜잭션이 있는지 먼저 본다(6절). 이것이 있으면 VACUUM이 돌아도 회수하지 못한다.
2. 큰 테이블의 기준선을 낮춘다(위 "테이블별 Autovacuum 오버라이드").
3. 한 번에 더 많이 일하게 한다. `autovacuum_vacuum_cost_limit`을 올리거나(예: 1000~2000) `autovacuum_vacuum_cost_delay`를 낮춘다. 4절의 비용 계산을 참고한다.
4. 바쁜 테이블이 많으면 `autovacuum_max_workers`를 늘린다. 단, 비용 한도는 워커 전체가 나눠 쓰므로 워커만 늘리면 워커 하나하나는 오히려 느려진다. cost_limit을 함께 올린다.

PostgreSQL 18에서는 `pg_stat_user_tables`에 `total_vacuum_time`, `total_autovacuum_time` 컬럼이 새로 생겨, 테이블마다 VACUUM에 쓴 시간을 누적으로 볼 수 있다. 또 기본 설정에서 10분(`log_autovacuum_min_duration` = 600000ms) 이상 걸린 autovacuum은 서버 로그에 기록된다. 0으로 바꾸면 모든 autovacuum이 기록된다.

## 4. Table Bloat 대응

2절의 실험에서 VACUUM 뒤에도 파일이 14 MB 그대로였다. 이렇게 빈 공간 때문에 파일이 실제 데이터보다 커진 상태를 Table Bloat라고 한다. 빈자리는 같은 테이블이 다시 쓰므로 당장 문제는 아니지만, Bloat가 크면 순차 스캔과 파일 단위 백업이 그만큼 많이 읽고, 빈 공간이 많은 페이지가 공유 버퍼(shared buffers, PostgreSQL의 버퍼 풀)를 차지해 메모리도 낭비된다. 이 절에서는 Bloat를 재는 법과, 서비스를 멈추지 않고 줄이는 법을 본다.

### Table Bloat 측정

먼저 큰 테이블부터 크기와 행 수를 훑어본다.

```sql
-- 테이블 Bloat 추정 쿼리 (pg_stat_user_tables에는 tablename 컬럼이 없어 relname, relid를 쓴다)
SELECT
    schemaname,
    relname AS tablename,
    pg_size_pretty(pg_total_relation_size(relid)) AS total_size,
    pg_size_pretty(
        pg_total_relation_size(relid) -
        pg_relation_size(relid)
    ) AS index_size,
    n_dead_tup,
    n_live_tup
FROM pg_stat_user_tables
ORDER BY pg_total_relation_size(relid) DESC
LIMIT 10;
```

- `pg_total_relation_size`: 테이블 본문 + 인덱스 + TOAST(큰 값을 따로 담는 보조 테이블)까지 합친 크기다.
- `pg_relation_size`: 테이블 본문만의 크기다.
- 둘의 차이를 `index_size`라고 부르지만, 정확히는 인덱스에 TOAST와 빈 공간 지도 같은 부속 파일까지 더한 크기다.

2절과 같은 방식으로 10만 행을 세 번 UPDATE한 뒤 VACUUM ANALYZE까지 마친 `accounts` 테이블에서 실행한 결과다(위 2행).

| schemaname | tablename | total_size | index_size | n_dead_tup | n_live_tup |
|---|---|---|---|---|---|
| public | accounts | 19 MB | 5400 kB | 0 | 100000 |
| public | users | 64 kB | 56 kB | 0 | 1 |

`n_dead_tup`은 0인데 테이블은 19 MB다. 10만 행에 비해 큰지 작은지는 이 쿼리로 알 수 없다. 이 쿼리는 "어느 테이블이 큰가"를 찾는 출발점이고, 실제 빈 공간 비율은 `pgstattuple` 확장으로 잰다. `pgstattuple`은 PostgreSQL에 함께 들어 있는 확장(contrib)이다.

```sql
CREATE EXTENSION IF NOT EXISTS pgstattuple;
SELECT table_len, tuple_count, dead_tuple_count,
       round(dead_tuple_percent::numeric, 1) AS dead_pct,
       round(free_percent::numeric, 1) AS free_pct
FROM pgstattuple('accounts');
```

| table_len | tuple_count | dead_tuple_count | dead_pct | free_pct |
|---|---|---|---|---|
| 14499840 | 100000 | 0 | 0.0 | 74.8 |

- `table_len`: 테이블 본문 파일 크기(바이트)다. 14,499,840바이트는 약 14 MB다.
- `dead_pct`: Dead Tuple이 차지하는 비율이다. VACUUM 뒤라 0이다.
- `free_pct`: 빈 공간 비율이다. 74.8%가 비어 있으니 Bloat가 크다.

`pgstattuple`은 테이블 전체를 실제로 읽으므로 큰 테이블에서는 무겁다. 운영 서버에서는 가시성 맵을 이용해 덜 읽는 `pgstattuple_approx('accounts')`를 먼저 쓴다. 같은 테이블에서 `approx_free_percent`가 74.7로 거의 같게 나왔다. 빈 공간이 크다고 늘 줄여야 하는 것은 아니다. 곧 다시 채워질 테이블(매일 지우고 다시 쌓는 테이블 등)이라면 그대로 두는 편이 낫다.

### pg_repack으로 락 없이 테이블 재구성

VACUUM FULL은 ACCESS EXCLUSIVE 락으로 서비스를 중단시킨다. pg_repack은 PostgreSQL 확장으로, 실행 중에도 DML이 가능한 상태로 테이블을 재구성한다. 공식 문서가 설명하는 순서를 다섯 단계로 묶으면 아래 그림과 같다.

![pg_repack이 테이블을 다시 만드는 순서와 단계별 락](/images/study-db-optimization/11-pg-repack-flow-light.png)
![pg_repack이 테이블을 다시 만드는 순서와 단계별 락](/images/study-db-optimization/11-pg-repack-flow-dark.png)

1. 로그 테이블을 만들고, 원본 테이블에 트리거를 단다. 이때부터 원본에 들어오는 INSERT, UPDATE, DELETE가 로그 테이블에도 적힌다.
2. 새 테이블을 만들어 원본의 행을 모두 복사한다.
3. 새 테이블에 인덱스를 만든다.
4. 그동안 로그 테이블에 쌓인 변경을 새 테이블에 적용한다. 남은 변경이 충분히 줄 때까지 반복한다.
5. 시스템 카탈로그(PostgreSQL이 테이블 정보를 담아 두는 내부 테이블)에서 두 테이블의 파일을 맞바꾸고, 옛 테이블을 지운다.

ACCESS EXCLUSIVE 락은 1단계와 5단계에서 아주 잠깐만 잡는다. 나머지 동안은 SHARE UPDATE EXCLUSIVE 락이라 읽기와 쓰기가 계속된다. 다만 1단계와 5단계에서 락을 얻으려면 그 테이블을 쓰던 트랜잭션이 끝나기를 기다려야 한다. 기다리는 시간은 `--wait-timeout`(기본 60초)으로 정한다. 그 시간이 지나도 락을 못 얻으면 pg_repack은 기본적으로 막고 있는 쿼리를 취소하고, 두 배의 시간이 지나도 남아 있으면 그 세션을 끊는다. 서비스 쿼리를 건드리고 싶지 않으면 `--no-kill-backend`를 준다. 그러면 락을 못 얻은 테이블은 건너뛴다.

```bash
# pg_repack 설치 (PostgreSQL 확장)
apt-get install postgresql-15-repack  # Ubuntu (PGDG 저장소. 15 자리에 서버의 메이저 버전을 쓴다)
# 또는
brew install pgxnclient && pgxn install pg_repack   # macOS (Homebrew에는 pg_repack 패키지가 없다)

# 확장 등록 (DB에 한 번만)
psql -d mydb -c "CREATE EXTENSION pg_repack;"
```

- `postgresql-15-repack`은 PostgreSQL 공식 APT 저장소(PGDG)의 패키지 이름이다. PostgreSQL 18 서버라면 `postgresql-18-repack`을 설치한다.
- macOS의 Homebrew에는 `pg_repack` 패키지가 없다. PGXN 클라이언트(`pgxnclient`)로 설치하거나 소스에서 빌드한다.
- `CREATE EXTENSION`은 대상 데이터베이스마다 한 번 실행한다. 명령줄 도구 `pg_repack`과 확장의 버전이 같아야 한다.

```bash
# 테이블 재구성 (DML 차단 없음)
pg_repack --host=localhost --username=postgres --dbname=mydb --table=orders

# 특정 스키마 전체
pg_repack --host=localhost --username=postgres --dbname=mydb --schema=public

# 인덱스만 재구성
pg_repack --host=localhost --username=postgres --dbname=mydb --table=orders --only-indexes
```

- `--table`: 지정한 테이블만 다시 만든다.
- `--schema`: 지정한 스키마의 테이블을 모두 다시 만든다.
- `--only-indexes`: 테이블은 두고 인덱스만 다시 만든다. 인덱스만 부풀었을 때 쓴다.

쓰기 전에 확인할 것:

- 대상 테이블에 기본 키나, NOT NULL 컬럼에 건 고유 인덱스가 있어야 한다. 로그의 변경을 새 테이블의 어느 행에 적용할지 찾아야 하기 때문이다.
- 새 테이블을 다 만들 때까지 옛 테이블이 남으므로, 테이블과 인덱스 크기만큼 여유 디스크가 필요하다.
- 실행 중에는 그 테이블에 DDL(`ALTER TABLE` 등)을 하면 안 된다.
- 슈퍼유저나 테이블 소유자만 실행할 수 있다.

### vacuum_cost_delay로 I/O 부하 조절

VACUUM이 디스크 I/O를 과도하게 사용하면 서비스 쿼리 성능이 저하된다. `vacuum_cost_delay`로 VACUUM이 일정 I/O를 수행한 후 잠시 대기하도록 설정한다.

```sql
-- 전역 설정: VACUUM I/O 제한
SET vacuum_cost_delay = 10;       -- 10ms 대기 (단위: ms, 0이면 비활성)
SET vacuum_cost_limit = 200;      -- 비용 누적 한계 (기본값 200)

-- 특정 테이블만 조절
ALTER TABLE large_table SET (autovacuum_vacuum_cost_delay = 20);
```

여기서 "전역"은 테이블을 가리지 않는다는 뜻이다. `SET`은 지금 세션에만 적용되므로, 이 세션에서 직접 돌리는 VACUUM에 쓰인다. 서버 전체에 적용하려면 `postgresql.conf`에 쓴다. 두 번째 문장은 `large_table`의 autovacuum만 20ms씩 쉬게 한다.

비용 방식은 이렇다. VACUUM은 페이지를 다룰 때마다 점수를 쌓는다. 공유 버퍼에 이미 있던 페이지는 1점(`vacuum_cost_page_hit`), 디스크에서 읽은 페이지는 2점(`vacuum_cost_page_miss`), 새로 더럽힌(고친) 페이지는 20점(`vacuum_cost_page_dirty`)이다. 점수가 `vacuum_cost_limit`(기본 200)에 이르면 `vacuum_cost_delay`만큼 쉬고 다시 0부터 센다. 예를 들어 페이지를 고치기만 한다면 10개마다 한 번 쉰다.

| 설정 | PostgreSQL 18 기본값 | 쓰이는 곳 |
|---|---|---|
| `vacuum_cost_delay` | 0 (쉬지 않음) | 사람이 직접 돌리는 VACUUM |
| `autovacuum_vacuum_cost_delay` | 2ms | autovacuum |
| `vacuum_cost_limit` | 200 | 둘 다 (autovacuum은 `autovacuum_vacuum_cost_limit`이 -1일 때) |

`vacuum_cost_delay`를 높이면 VACUUM이 느려지지만 서비스 쿼리에 미치는 영향이 줄어든다. 야간 배치처럼 부하가 낮은 시간대에는 0으로 설정하여 빠르게 처리할 수 있다. 사람이 돌리는 VACUUM은 기본값이 이미 0이라 최대 속도로 돈다는 점도 기억해 둔다. 낮 시간에 큰 테이블을 수동으로 VACUUM할 때는 오히려 `SET vacuum_cost_delay`로 속도를 늦추는 편이 안전하다.

## 5. Transaction ID Wraparound

이 절은 PostgreSQL 운영에서 가장 무서운 장애를 다룬다. 원인은 트랜잭션 번호가 32비트라는 단순한 사실이다. 원리를 알면 "왜 VACUUM이 꼭 돌아야 하는지"가 Dead Tuple 때와는 다른 각도에서 보인다.

### 원리

PostgreSQL의 트랜잭션 ID(XID)는 32비트 정수다. 최대값은 약 42억(2^32)이며, 이 값에 도달하면 다시 0으로 돌아간다(Wraparound).

번호가 한 바퀴 돌 수 있으니, PostgreSQL은 XID를 직선이 아니라 원 위에서 비교한다. 어떤 XID를 기준으로 원의 절반(약 21억 개)은 "과거", 나머지 절반(약 21억 개)은 "미래"로 본다. 행의 xmin이 과거 쪽에 있으면 그 행은 보이고, 미래 쪽에 있으면 "아직 일어나지 않은 트랜잭션이 쓴 행"이라 보이지 않는다.

![XID는 원 위에서 비교되므로 약 21억 개가 지나면 오래된 행이 미래 쪽으로 넘어간다](/images/study-db-optimization/11-xid-circle-light.png)
![XID는 원 위에서 비교되므로 약 21억 개가 지나면 오래된 행이 미래 쪽으로 넘어간다](/images/study-db-optimization/11-xid-circle-dark.png)

문제는 현재 XID가 계속 앞으로 나아간다는 점이다. 오래전에 쓴 행 A의 xmin은 그대로인데 현재 XID가 약 21억 개 넘게 나아가면, 행 A가 원의 미래 쪽으로 넘어간다. MVCC에서 과거 버전과 현재 버전을 구분하는 기준이 XID이므로, Wraparound가 발생하면 얼리지 않은 오래된 행들이 "미래에 쓰인 것"으로 보여 조회 불가 상태가 된다. 데이터는 디스크에 그대로 있지만 보이지 않으니, 사실상 데이터 유실과 같다.

### 얼리기(Freeze)

이를 방지하기 위해 VACUUM은 오래된 행을 얼리는 작업(Freeze)을 수행한다. 얼린 행은 XID 비교에서 빠져 "모든 트랜잭션보다 과거"로 취급된다. 그러면 현재 XID가 아무리 나아가도 미래로 넘어가지 않는다.

- PostgreSQL 9.3까지는 행의 xmin을 특별한 번호 FrozenTransactionId(2)로 바꿔 써서 얼렸다.
- 9.4부터는 xmin을 그대로 두고 "얼었다"는 표시 비트만 켠다. 그래서 지금은 `xmin`을 조회해도 원래 번호가 보인다.

테이블마다 "이 번호보다 오래된 XID는 모두 얼렸다"는 기준선이 `pg_class.relfrozenxid`에, 데이터베이스마다 그 가운데 가장 오래된 값이 `pg_database.datfrozenxid`에 기록된다. `age(xid)` 함수는 그 XID가 현재로부터 몇 트랜잭션 전인지를 돌려준다. 이것을 XID 나이라고 부른다. 나이가 약 21억에 가까워질수록 위험하다.

### 위험 감지

```sql
-- 각 테이블의 XID 나이 확인
SELECT
    s.schemaname,
    s.relname AS table_name,
    age(c.relfrozenxid) AS xid_age,
    pg_size_pretty(pg_total_relation_size(s.relid)) AS table_size,
    s.last_autovacuum,
    s.last_vacuum
FROM pg_stat_user_tables s
JOIN pg_class c ON s.relid = c.oid
ORDER BY age(c.relfrozenxid) DESC
LIMIT 20;

-- 전체 DB 최대 XID 나이
SELECT max(age(datfrozenxid)) AS max_age,
       datname
FROM pg_database
GROUP BY datname
ORDER BY max_age DESC;
```

- 첫 쿼리는 테이블별 나이다. `pg_stat_user_tables`와 `pg_class`에 모두 `relname` 컬럼이 있으므로 별칭(s, c)을 붙여 어느 쪽 컬럼인지 밝혀야 한다. 별칭 없이 쓰면 `column reference "relname" is ambiguous` 오류가 난다.
- 두 번째 쿼리는 데이터베이스별 나이다. 운영에서 감시할 값은 보통 이것 하나다.

검증용 PostgreSQL 18.6에서 실행한 결과의 일부다. 막 만든 서버라 나이가 아주 작다.

| schemaname | table_name | xid_age | table_size | last_autovacuum | last_vacuum |
|---|---|---|---|---|---|
| public | users | 13 | 64 kB | NULL | 2026-11-03 08:33:02.492191+00 |
| public | orders | 12 | 16 kB | NULL | 2026-11-03 08:33:02.57206+00 |
| public | accounts | 2 | 5752 kB | NULL | 2026-11-03 08:33:15.200965+00 |

| max_age | datname |
|---|---|
| 15877 | d08 |
| 15877 | d01 |
| 15877 | o04 |

나이를 2억(`autovacuum_freeze_max_age`)과 비교해 본다. 15,877은 2억의 0.01%도 안 되므로 걱정할 일이 없다.

XID 나이가 2억(200,000,000)에 가까워지는 것은 그 자체로 장애가 아니다. 나이 2억은 autovacuum이 그 테이블을 강제로 VACUUM해 얼리기 시작하는 지점이다(`autovacuum_freeze_max_age = 200000000`). 이 강제 VACUUM은 autovacuum을 꺼 둔 테이블에서도 돈다. 정말 위험한 것은 2억을 넘고도 나이가 계속 오르는 경우다. 강제 VACUUM이 무언가에 막혀 있다는 뜻이기 때문이다. 로그 경고 메시지는 그보다 훨씬 뒤, 랩어라운드까지 4천만 개가 남았을 때부터 나온다.

### XID 나이에 따라 일어나는 일

PostgreSQL 18의 기본값으로 나이에 따라 일어나는 일을 차례로 정리하면 다음과 같다.

![테이블의 XID 나이에 따라 PostgreSQL 18이 하는 일](/images/study-db-optimization/11-xid-age-stages-light.png)
![테이블의 XID 나이에 따라 PostgreSQL 18이 하는 일](/images/study-db-optimization/11-xid-age-stages-dark.png)

| XID 나이 | 관련 설정 (기본값) | 일어나는 일 |
|---|---|---|
| 1.5억 | `vacuum_freeze_table_age` (150000000) | 평소 VACUUM이 공격적 모드로 바뀌어, Dead Tuple이 없더라도 얼리지 않은 행이 있을 수 있는 페이지를 모두 훑어 얼린다 |
| 2억 | `autovacuum_freeze_max_age` (200000000) | autovacuum이 랩어라운드 방지용 VACUUM을 강제로 시작한다. autovacuum을 꺼 둬도 돈다 |
| 16억 | `vacuum_failsafe_age` (1600000000) | VACUUM이 비상 모드로 바뀐다. 비용 지연을 끄고 인덱스 정리 같은 필수가 아닌 일을 건너뛰어 빨리 끝낸다 |
| 약 21억 - 4천만 | (고정) | 로그에 `WARNING: database "mydb" must be vacuumed within ... transactions`가 나온다 |
| 약 21억 - 300만 | (고정) | `ERROR: database is not accepting commands that assign new transaction IDs ...`. 새 XID를 주지 않으므로 쓰기가 모두 실패하고 읽기만 된다 |

운영 경보는 이보다 앞에 둔다. 예를 들어 나이 1억에서 주의, 1.5억에서 경고를 보내고, 경고가 오면 오래 열린 트랜잭션이 없는지 확인하며 수동 `VACUUM FREEZE`를 검토한다. 경보 기준은 서비스의 트랜잭션 속도에 맞춰 정한다. 하루에 XID를 1억 개 쓰는 서비스라면 2억까지 이틀밖에 없다.

### 긴급 대응

나이가 경고 수준인데 autovacuum이 따라가지 못하면 직접 얼린다.

```sql
-- 특정 테이블 즉시 Freeze
VACUUM FREEZE VERBOSE orders;

-- DB 전체 Freeze (시간 소요, 장기 유지보수 모드)
VACUUM FREEZE;

-- 같은 효과: FREEZE는 vacuum_freeze_min_age = 0으로 VACUUM하는 것과 같다 (슈퍼유저가 아니어도 된다)
SET vacuum_freeze_min_age = 0;
VACUUM FREEZE orders;
```

- `VACUUM FREEZE`는 `vacuum_freeze_min_age`와 `vacuum_freeze_table_age`를 0으로 두고 VACUUM하는 것과 같다. 나이와 상관없이 지금 얼릴 수 있는 행을 모두 얼린다. 그래서 세 번째 예의 `SET`은 없어도 결과가 같다.
- `vacuum_freeze_min_age`는 일반 사용자도 세션에서 바꿀 수 있는 설정이다(`pg_settings.context`가 `user`). PostgreSQL 18에서 VACUUM은 테이블 소유자나, 그 테이블에 MAINTAIN 권한을 받은 사용자가 실행할 수 있다.
- 검증용 PostgreSQL 18.6에서 `VACUUM FREEZE VERBOSE orders`는 `aggressively vacuuming "o06.public.orders"`라는 줄로 시작했다. 얼리지 않은 행이 있을 수 있는 페이지를 모두 훑는 공격적 모드라는 뜻이다.

이미 마지막 단계(새 XID 할당 거부)까지 갔다면 순서가 다르다. PostgreSQL 공식 문서가 권하는 복구 순서는 다음과 같다.

1. 오래된 준비된 트랜잭션(prepared transaction, 2단계 커밋 중간에 멈춘 트랜잭션)을 `pg_prepared_xacts`에서 찾아 커밋하거나 롤백한다.
2. 오래 열린 트랜잭션을 `pg_stat_activity`에서 찾아 끝내거나 `pg_terminate_backend`로 끊는다.
3. 오래된 복제 슬롯을 `pg_replication_slots`에서 찾아 지운다.
4. 그 데이터베이스에서 일반 `VACUUM`을 실행한다. 이때 `VACUUM FULL`은 XID가 필요해 실패하고, `VACUUM FREEZE`는 꼭 필요한 것보다 많은 일을 해 복구가 늦어지므로 쓰지 않는다.

예전에는 서버를 내리고 단일 사용자 모드로 들어가라는 안내가 흔했지만, 지금의 공식 문서는 그럴 필요가 없고 바람직하지도 않다고 말한다.

## 6. 장시간 열린 트랜잭션이 VACUUM을 막는 문제

VACUUM을 아무리 튜닝해도 소용없게 만드는 원인이 있다. 커밋하지 않고 오래 열려 있는 트랜잭션이다. 이 절에서는 그 원리를 실험으로 확인하고, 찾아서 정리하는 법을 본다.

### 왜 막히는가

VACUUM은 활성 트랜잭션이 사용 중인 XID보다 오래된 버전을 회수하지 못한다. 장시간 열린 트랜잭션이 있으면 그 트랜잭션이 시작된 시점 이후의 모든 Dead Tuple이 회수 불가 상태가 된다.

이유는 스냅샷이다. 열린 트랜잭션은 자기 스냅샷 시점의 데이터를 볼 권리가 있다. 그 뒤에 다른 세션이 행을 고쳐 옛 버전이 생기면, 열린 트랜잭션은 그 옛 버전을 읽어야 할 수 있다. 그래서 VACUUM은 그 옛 버전을 남겨 둔다. 이 트랜잭션이 몇 시간 열려 있으면 데이터베이스 전체에서 몇 시간치 Dead Tuple이 쌓인다. 얼리기도 같은 이유로 막혀, XID 나이까지 함께 오른다.

검증용 PostgreSQL 18.6에서 두 세션으로 재현했다. 세션 A는 REPEATABLE READ 트랜잭션을 열고 한 번 읽은 뒤(이때 스냅샷이 잡힌다) 아무것도 하지 않는다. 그동안 세션 B가 10만 행을 UPDATE하고 VACUUM한다.

![세션 A가 트랜잭션을 연 채로 두면 세션 B의 VACUUM이 Dead Tuple을 지우지 못한다](/images/study-db-optimization/11-long-tx-vacuum-light.png)
![세션 A가 트랜잭션을 연 채로 두면 세션 B의 VACUUM이 Dead Tuple을 지우지 못한다](/images/study-db-optimization/11-long-tx-vacuum-dark.png)

```sql
-- 세션 A
BEGIN ISOLATION LEVEL REPEATABLE READ;
SELECT count(*) FROM accounts;      -- 스냅샷이 잡힌다. 이후 커밋하지 않고 둔다

-- 세션 B
UPDATE accounts SET balance = balance + 1;
VACUUM (VERBOSE) accounts;
```

세션 A가 열려 있을 때 세션 B의 VACUUM 출력:

```
tuples: 0 removed, 200000 remain, 100000 are dead but not yet removable
removable cutoff: 1103, which was 16 XIDs old when operation ended
```

세션 A가 COMMIT한 뒤 다시 VACUUM한 출력:

```
tuples: 100000 removed, 100000 remain, 0 are dead but not yet removable
removable cutoff: 1129, which was 0 XIDs old when operation ended
```

- 첫 VACUUM은 하나도 치우지 못했다. 10만 개가 "죽었지만 아직 치울 수 없음"으로 남았다. `removable cutoff`가 세션 A의 스냅샷(XID 1103)에 묶여 있다.
- 세션 A가 끝나자 같은 10만 개가 바로 회수됐다.

격리 수준이 READ COMMITTED여도 쿼리 하나가 몇 시간 돌면 그 쿼리가 끝날 때까지 같은 일이 생긴다. 격리 수준과 스냅샷의 관계는 [데이터베이스 48장](/study/database/48-mvcc)에서 다룬다.

### 오래 열린 트랜잭션 찾기

```sql
-- 장시간 실행 중인 트랜잭션 확인
SELECT
    pid,
    usename,
    state,
    query_start,
    extract(epoch FROM (now() - query_start)) AS duration_sec,
    left(query, 100) AS query_preview
FROM pg_stat_activity
WHERE state != 'idle'
  AND query_start < now() - interval '10 minutes'
ORDER BY duration_sec DESC;

-- 유휴 트랜잭션도 확인 (BEGIN 후 방치된 커넥션)
SELECT pid, usename, state, xact_start,
       extract(epoch FROM (now() - xact_start)) AS idle_tx_sec
FROM pg_stat_activity
WHERE state = 'idle in transaction'
ORDER BY idle_tx_sec DESC;
```

- `pg_stat_activity`는 지금 서버에 붙은 커넥션마다 한 행씩 보여 주는 뷰다.
- 첫 쿼리는 10분 넘게 도는 쿼리를 찾는다. `query_start`는 지금 쿼리가 시작한 시각이다.
- 두 번째 쿼리는 BEGIN 뒤 아무것도 안 하고 있는 커넥션(`idle in transaction`)을 찾는다. `xact_start`는 트랜잭션이 시작한 시각이다.

위 실험에서 세션 A가 열려 있던 2초쯤에 두 번째 쿼리를 실행한 결과다(검증용 서버를 함께 쓰는 다른 데이터베이스의 커넥션은 뺐다).

| pid | usename | state | xact_start | idle_tx_sec |
|---|---|---|---|---|
| 1394 | postgres | idle in transaction | 2026-11-03 08:20:30.023694+00 | 2.649631 |

VACUUM을 실제로 막는 커넥션을 더 정확히 찾으려면 `backend_xmin`을 본다. 이 커넥션이 붙잡고 있는 가장 오래된 XID이고, `age(backend_xmin)`이 클수록 오래 막고 있다.

```sql
SELECT pid, datname, state, backend_xmin, age(backend_xmin) AS xmin_age
FROM pg_stat_activity
WHERE backend_xmin IS NOT NULL
ORDER BY age(backend_xmin) DESC
LIMIT 5;
```

같은 시점에 세션 A는 `backend_xmin = 1103`, `xmin_age = 16`이었다. 위 VACUUM 출력의 `removable cutoff: 1103`과 같은 번호다.

애플리케이션에서 이런 커넥션이 생기는 흔한 원인은 트랜잭션 안에서 외부 API를 호출하거나, 예외가 났는데 커밋도 롤백도 하지 않은 채 커넥션을 오래 들고 있는 코드다. 커넥션 풀 설정은 [8장 커넥션 관리](/study/db-optimization/08-connection-pool)에서 다룬다.

### 방치된 트랜잭션 자동 정리

`idle_in_transaction_session_timeout`을 설정하면 BEGIN 후 방치된 트랜잭션을 자동으로 종료한다.

```sql
-- postgresql.conf 설정 (권장: 30분~1시간)
idle_in_transaction_session_timeout = '30min'

-- 런타임 설정
ALTER SYSTEM SET idle_in_transaction_session_timeout = '30min';
SELECT pg_reload_conf();

-- 세션 수준 설정
SET idle_in_transaction_session_timeout = '30min';
```

- 첫 줄은 SQL이 아니라 설정 파일 `postgresql.conf`에 쓰는 형식이다.
- `ALTER SYSTEM`은 서버 전체 설정을 바꾸고(슈퍼유저 필요), `pg_reload_conf()`로 재시작 없이 적용한다.
- `SET`은 지금 세션에만 적용된다. 사용자별로 주려면 `ALTER ROLE app_user SET idle_in_transaction_session_timeout = '30min';`처럼 쓴다.
- PostgreSQL 18의 기본값은 0(끔)이다. 시간이 지나면 그 세션은 끊기고 트랜잭션은 롤백된다. 애플리케이션은 끊긴 커넥션을 다시 받을 수 있어야 한다.

PostgreSQL 17부터는 `transaction_timeout`도 있다. 이 설정은 놀고 있는지와 상관없이 트랜잭션 전체가 정한 시간을 넘으면 끊는다(기본값 0, 끔). 쿼리 하나의 시간을 묶는 `statement_timeout`과 함께 쓰면, 쿼리가 길어도 트랜잭션이 길어도 막을 수 있다.

### 트랜잭션 말고도 VACUUM을 막는 것 (심화)

::: info 처음 읽는다면
이 절은 오래 열린 트랜잭션이 없는데도 Dead Tuple이 안 치워질 때 볼 세부다. 처음에는 건너뛰고 핵심 정리로 가도 된다.
:::

`removable cutoff`를 붙잡는 것은 열린 트랜잭션만이 아니다.

| 원인 | 확인하는 곳 | 설명 |
|---|---|---|
| 준비된 트랜잭션 | `SELECT gid, prepared, age(transaction) FROM pg_prepared_xacts;` | 2단계 커밋(`PREPARE TRANSACTION`)을 하다 멈춘 트랜잭션은 커넥션이 끊겨도 남는다 |
| 복제 슬롯 | `SELECT slot_name, age(xmin), age(catalog_xmin) FROM pg_replication_slots;` | 받아 가는 쪽이 멈춘 복제 슬롯이 오래된 XID(`xmin`, `catalog_xmin`)를 붙잡는다 |
| 레플리카의 긴 쿼리 | 레플리카의 `pg_stat_activity` | 레플리카가 `hot_standby_feedback = on`이면 레플리카의 긴 쿼리가 프라이머리의 VACUUM까지 막는다 |

검증용 서버(레플리카 없음)에서 앞의 두 쿼리는 모두 0행이었다. 운영 서버에서 XID 나이가 줄지 않으면 이 표의 순서대로 확인한다. 복제 구성은 [데이터베이스 55장](/study/database/55-replication)에서 다룬다.

::: tip 핵심 정리
- PostgreSQL은 UPDATE와 DELETE 때 옛 버전을 테이블 안에 남긴다. 아무도 안 보게 된 옛 버전이 Dead Tuple이다. InnoDB는 같은 옛 값을 언두 로그에 둔다.
- VACUUM은 DML을 막지 않고 Dead Tuple 자리를 재사용 가능하게 하지만 파일은 거의 줄지 않는다. VACUUM FULL은 파일을 줄이지만 테이블을 완전히 잠그고 여유 디스크가 필요하다.
- 대형 테이블은 autovacuum_vacuum_scale_factor를 0.01~0.02로 낮춰야 한다. PostgreSQL 18은 autovacuum_vacuum_max_threshold(기본 1억)로 기준선에 상한을 둔다.
- pg_repack은 VACUUM FULL의 대안으로, 트리거로 변경을 모으며 서비스 중단 없이 테이블을 다시 만든다.
- XID 나이 2억에서 autovacuum이 강제로 얼리기를 시작하고, 랩어라운드까지 300만 개가 남으면 쓰기가 멈춘다. age(datfrozenxid)를 감시한다.
- 오래 열린 트랜잭션은 청소와 얼리기를 모두 막는다. idle_in_transaction_session_timeout으로 방치된 트랜잭션을 자동 정리한다.
:::

## 다음 챕터

- 다음: [12장 MySQL InnoDB 튜닝: 버퍼 풀과 로그 설정](/study/db-optimization/12-mysql-innodb)
