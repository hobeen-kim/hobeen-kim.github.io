# 47~53장 검증 보고

- 본문 59곳과 그림 둘(`50-first-order`, `53-four-waits`. light와 dark)을 고쳤다. 47장 9, 48장 16, 49장 8, 50장 8, 51장 6, 52장 5, 53장 7.
- 린트(`--pending --only` 일곱 장): ERROR 0, WARN 0.
- 독자 보고의 막힘 5곳과 걸림 25곳, 흐린 보기 둘을 모두 다뤘다. 다르게 푼 것과 넣지 않은 것은 아래에 적었다.
- 고친 뒤에 47장 첫 실험부터 53장 끝까지를 `e47`에서 세션을 끊지 않고 이어 돌렸다. 본문의 블록과 되돌리는 지시를 글에서 읽어 차례대로 쳤고, 적힌 답과 모두 같다. 장이 끝날 때마다 상품, 주문, 인덱스, 컬럼, 열린 트랜잭션이 처음과 같은 것을 보았다.
- 그림 26쌍을 light와 dark 모두 열었다. 다른 장을 말하는 문장은 양쪽으로 맞춰 보았다. 바깥 링크는 고친 줄의 것이 모두 200이다.

## 먼저 푼 두 자리

1. 잠금 읽기와 스냅샷(50장 5절, 52장 3절의 막힘). 48장 5절에는 `FOR UPDATE`가 가장 새 버전을 읽는다는 말이 이미 있었다. 빠져 있던 것은 잠금 읽기가 스냅샷을 찍지도 않는다는 것, 그래서 스냅샷은 기다림이 끝난 뒤의 첫 보통 `SELECT`에서 찍힌다는 것이다. 48장 5절에 한 문단으로 넣고 50장과 52장에서 한 문장씩 되짚었다.
   - 실험: `FOR UPDATE`로 시작한 뒤 남이 값을 고치면 그다음 `SELECT`가 1,300원을 읽는다(찍었다면 1,200원). `UPDATE`로 시작해도 같다. 기다렸다가 세면 앞사람의 주문이 나온다(쿠폰 1건, 산 양 20판).
   - 문서: "the snapshot established by the first such read"의 read는 잠그지 않는 consistent read다. https://dev.mysql.com/doc/refman/8.4/en/innodb-consistent-read.html
2. 47장에서 48장으로 넘어가는 상태. 고치기 전의 글을 따라 하면 48장의 첫 답이 1,300원, 14건, 1062였다(재현). 47장 3절에 되돌리는 두 문장을 블록으로 두고 4절 끝에서 한 번 더 돌리게 했다. 48장은 시작할 때 1,200원과 열세 건을 확인하게 한다.

### 장마다 시작과 끝의 상태

시작과 끝은 모두 지침 117줄의 `practice`다(딸기 모종은 40판). 되돌리는 자리는 이렇다.

| 장 | 되돌리는 자리 |
|---:|---|
| 47 | 1절 처음(재고 40), 1절 끝(20419번), 3절과 4절 끝(두 문장) |
| 48 | 2절에 적은 규칙(실험마다 되돌리고 시작한다), 5절(20419번과 20418번의 상태) |
| 49 | 실험마다 `ROLLBACK`, 3절 끝(`idx_kind`), 6절 끝(`memo`) |
| 50 | 3절(재고 480), 4절과 5절은 `ROLLBACK` |
| 51 | 1절 끝의 `UPDATE`를 실험마다. 3절 끝에 창을 새로 연다 |
| 52 | 2절 끝의 세 문장, 5절 끝(`version`과 재고 40) |
| 53 | `ROLLBACK`. `night_duty`, `sms_job`, `courier_file`은 남는다(집필 보고대로) |

글대로 하면 상태가 깨지던 자리를 넷 더 찾아 막았다. 모두 돌려서 확인했다.

- 49장 3절: 롤백하지 않은 창에서 `DROP INDEX`를 치면 암묵적 커밋으로 비료 값이 500원 오른 채 남는다. 두 창을 먼저 롤백하라고 적었다.
- 53장 2절: 두 창을 열어 둔 채 `CREATE INDEX`를 치면 메타데이터 락에 걸려 멈춘다. 먼저 닫으라고 적었다.
- 50장 1절: "이어서 커밋까지 할 수 있다"를 따라 커밋하면 3절의 430판이 나오지 않는다. 그대로 두라고 적었다.
- 52장 3절: A를 커밋까지 한 사람은 `ROLLBACK`으로 되돌아가지 않는다. 2절 끝의 세 문장을 가리켰다.

## 사실이 틀려 고친 것과 근거

1. 50장 5절: 회원의 행부터 잠그는 방법이 "PostgreSQL에서도 똑같이 통한다"고 했다. 기본값인 READ COMMITTED에서만 맞다. REPEATABLE READ로 열면 첫 문장이 기다리기 전에 스냅샷을 찍어, 기다렸다가 세어도 0이 나온다(실험). https://www.postgresql.org/docs/18/transaction-iso.html#XACT-REPEATABLE-READ , https://www.postgresql.org/docs/18/applevel-consistency.html
2. 47장 3절: 정보처리기사의 모순성을 반복 불가능 읽기의 다른 이름이라고 했다. 여러 값을 다루는 도중에 남이 고쳐 서로 다른 때의 값이 섞이는 것으로, 조금 넓은 말이다. IT위키는 둘을 같다고 적었지만 대학 강의 자료의 그림은 x와 y 두 값을 다루는 사이에 남이 끼어드는 것이다. http://elearning.kocw.net/document/lec/2011/AnDong/SongHeeHeon/09.pdf
3. 53장 2절: 일꾼끼리의 데드락에서 누가 어느 틈을 쥐는지가 흐렸다. 건너뛴 항목의 틈은 잠그지 않는다. 3번을 막 끝내고 5번을 집은 일꾼(3번이 떠난 자리부터 훑는다)과 4번을 쥔 일꾼이 같은 경계의 틈을 쥔다. `data_locks`와 데드락의 기록으로 확인한 차례로 다시 썼다.
4. `50-first-order` 그림: A가 1213을 받는다고 그렸다. 글의 문장을 그대로 치면 열네 번 모두 나중에 넣은 B가 받는다. 다시 그렸다.
5. `53-four-waits` 그림: "10판을 읽는다"가 본문(재고를 맞추는 프로그램, 40)과 달랐다. "A가 남긴 재고를 읽는다"로 바꿨다.
6. 51장 5절: 48장이 0.01초라고 적은 것을 6밀리초라고 했다. 0.01초로 맞췄다.
7. 47장과 48장의 문제: 고추 모종을 300판이라고 했는데 `practice`는 330판이다. 330으로 바꾸고 답(280, 270)과 풀이를 다시 돌려 맞췄다.
8. 49장 6절: "혼자 걸려는 쪽에 먼저 차례를 준다"의 링크를 그 말이 실제로 적힌 문서로 바꿨다. https://dev.mysql.com/doc/refman/8.4/en/metadata-locking.html

## 장마다 고친 것(위에 적지 않은 것)

| 장 | 고친 것 |
|---:|---|
| 47 | 실험의 날짜가 2026년 12월인 까닭, B를 잠가 막은 것이 아니라는 문장, 5절이 가리키는 3절의 실험, Oracle의 읽기 전용 |
| 48 | 버전마다 트랜잭션 번호가 있다는 것, `xmax`가 0인 뜻, 새 버전의 자리는 이 쿼리로 보이지 않는다는 것, 36장의 `Index Only Scan`과 visibility map(조율자가 넘긴 것), 고친 채 열어 둔 세션이 `VACUUM`을 막는 까닭, 번호가 20억에서 뒤집히는 까닭 |
| 49 | 세금계산서를 적는 자리, 레코드 락이라는 이름, `X,GAP`은 함께 쥔다는 것, NULL이 인덱스의 맨 앞에 서는 근거(13장) |
| 50 | 은행원 알고리즘이 하는 일, 행의 수가 같을 때의 희생자는 문서에 없다는 것, 상품 번호 순으로 맞춘 때, `ShareLock on transaction`의 뜻, 쿠폰을 쓴 회원의 기본 키로 막는 방법(면접 6번과 51장의 표가 기대던 것), 3번 문제의 보기에서 설정 이름을 뺌 |
| 51 | 충돌의 뜻과 충돌 직렬 가능, 2단계 로킹의 설명을 A와 B로, 직렬화 실패, 술어의 뜻, 실제 출력에 있는 `DETAIL` 줄 |
| 52 | 행에 건 락을 센다는 말, 저장소의 뜻, 두 메서드를 트랜잭션 안에서 부르는 까닭 |
| 53 | `lock_wait_timeout`과 `innodb_lock_wait_timeout`의 차이(둘을 함께 줄인다), 분산 락의 뜻을 처음 나오는 자리로, 번호표를 가리키는 문장. 52장이 넘긴 선착순 주문을 2절에 소제목 하나로 넣었다 |

근거 주소

- 갭 락은 X와 S가 다르지 않다, 레코드 락: https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html
- 버전의 트랜잭션 번호: https://dev.mysql.com/doc/refman/8.4/en/innodb-multi-versioning.html , `t_ctid`: https://www.postgresql.org/docs/18/storage-page-layout.html
- 20억 개씩 앞뒤로 나눈다, visibility map: https://www.postgresql.org/docs/18/routine-vacuuming.html
- 다른 트랜잭션이 끝나기를 기다릴 때 그 번호에 공유 락을 건다: https://www.postgresql.org/docs/18/view-pg-locks.html
- 희생자: https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlock-detection.html , 은행원 알고리즘: https://en.wikipedia.org/wiki/Banker%27s_algorithm
- 메타데이터 락의 시간은 조회에도 듣는다: https://dev.mysql.com/doc/refman/8.4/en/server-system-variables.html#sysvar_lock_wait_timeout , PostgreSQL은 하나로 된다: https://www.postgresql.org/docs/18/runtime-config-client.html#GUC-LOCK-TIMEOUT
- 저장소에 새로 적은 메서드에는 트랜잭션이 붙지 않는다: https://docs.spring.io/spring-data/jpa/reference/jpa/transactions.html
- Oracle의 읽기 전용: https://docs.oracle.com/en/database/oracle/oracle-database/19/cncpt/data-concurrency-and-consistency.html
- 집필 보고가 문서로만 보았다고 한 PostgreSQL 19의 `log_lock_waits`, `REPACK (CONCURRENTLY)`, Redis 8.4의 `DELEX`, Spring 7의 `@Retryable`은 공식 문서에서 다시 확인했다. 본문과 맞다.

### 정보처리기사의 용어

- 비직렬 스케줄: 남겨 두었다. 국립안동대의 공개 강의 자료(위의 09.pdf, 9.9쪽)가 직렬, 비직렬, 직렬 가능 스케줄을 본문과 같은 뜻으로 가르친다. 『데이터베이스 개론』(한빛아카데미) 10장을 정리한 글 셋도 같다. https://velog.io/@hylee/Database-System-회복과-병행-제어 , https://code-master-s.tistory.com/248 , https://byongho96.github.io/TIL/posts/Knowledge/Database/Ch10_회복과_병행_제어
- 비완료 의존성: 본문과 맞다. https://itwiki.kr/w/트랜잭션_병행제어 , https://devpanda.tistory.com/71

## 받아들이지 않은 지적과 까닭

- 53장 2절에 "세 일꾼이 맨 앞의 `ready`를 찾으며 잠가 둔 틈이 바로 거기다"를 넣자는 제안: 처음 집을 때는 저마다 제 항목 앞의 틈만 쥔다. 위의 3번처럼 확인한 차례로 바꿔 썼다.
- 남는 질문 1번(READ COMMITTED가 맞지 않는 행의 락을 바로 푸는 것은 2단계 로킹을 어기는 것 아닌가): 맞는 지적이지만 49장 3절에 넣으면 잃는 것까지 풀어야 해서 길어진다. 넣지 않았다. 2번부터 5번까지는 본문에 답을 넣었다.
- 48장 첫머리에 되돌리는 SQL을 그대로 적자는 제안: 47장이 끝에서 되돌리고, 48장은 확인만 하고 47장 3절을 가리킨다. 같은 SQL이 두 장에 겹치지 않게 했다.

## 다른 묶음에서 고칠 것

- 54장 145줄: 53장이 손님의 세션에서는 두 설정을 함께 줄이라고 한다. `SET SESSION innodb_lock_wait_timeout = 3, lock_wait_timeout = 3`으로 맞추면 좋다(한 문장으로 둘 다 세션에 걸리는 것을 확인했다).
- 용어 사전 `db.js`: `locking-read`에 "MySQL에서는 스냅샷을 찍지도 않는다"를 더한다. "모순성"은 `non-repeatable-read`의 `match`에 넣지 않는다(47-48 보고의 제안과 다르다). 이 장들의 `see`는 아직 옛 19장을 가리킨다.
- `env/replay.py`: PostgreSQL에서는 문장마다 붙이는 표시용 `SELECT`가 REPEATABLE READ의 스냅샷을 먼저 찍는다. `BEGIN` 바로 뒤에 찍혀 실제와 다른 답이 나오므로, `pg`일 때는 `\echo`로 표시하는 편이 맞다. 두 DBMS 모두 오류 줄이 표시 줄보다 늦게 와서 다음 문장의 답에 섞일 때가 있다. 오류를 세는 실험은 다음 문장의 답까지 본다.
- 사실 파일에 더할 만한 것: 잠금 읽기는 스냅샷을 찍지 않는다(MySQL), 잠그고 세기는 PostgreSQL의 REPEATABLE READ에서 듣지 않는다, `VACUUM (VERBOSE)`의 `removable cutoff`는 열려 있는 트랜잭션의 번호와 같다.
- 47~53장이 미룬 장 가운데 아직 없는 것은 없다. 54장은 검증하는 동안 올라왔고 53장이 넘긴 약속을 지켰다.

## 끝내 확인하지 못한 사실

- 정보처리기사의 용어(비완료 의존성, 모순성, 비직렬 스케줄)는 시행기관의 자료에서 보지 못했다. 교재도 직접 보지 못하고 정리한 글로 보았다.
- 고친 채 열어 둔 세션이 `VACUUM`을 막는 까닭은 실험으로 확인했다(열린 트랜잭션이 2639번, `removable cutoff: 2639`). 문서에는 오래 열린 트랜잭션을 끝내라는 말만 있다.
- 행의 수가 같을 때의 희생자는 문서에 없다. 이 서버에서는 늘 나중에 부딪힌 쪽이었다.
- 53장의 선착순 문단은 재고의 행이 잠겨 있어도 신청이 바로 들어가는 것까지만 돌려 보았다. 100건씩 묶을 때의 처리량은 재지 않았고 본문에도 수를 적지 않았다.
- 52장의 저장소 인터페이스는 문서로만 확인했다(집필 때 컴파일만 했다).

## 실험 도구

`e47`은 두 서버에 남겨 두었다. 이어 돌리는 스크립트는 {임시 폴더}/e47/walk.py(블록과 되돌리는 문장을 글에서 읽는다)와 w47.py부터 w53.py까지다. 표시를 `\echo`로 바꾼 `replay_echo.py`도 거기에 있다. 고치기 전의 글과 그림은 {임시 폴더}/e47/backup에 있다.
