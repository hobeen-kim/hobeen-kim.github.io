---
title: "DB 마이그레이션: 서비스를 멈추지 않고 스키마 바꾸기"
description: "스키마 변경 이력을 Flyway와 Liquibase로 관리하고, 큰 테이블을 서비스 중단 없이 바꾸는 Online DDL, pt-online-schema-change, gh-ost, expand-contract 순서를 실험과 그림으로 익힌다."
date: 2026-04-14
tags: [DB최적화, Flyway, Liquibase, gh-ost, 마이그레이션, ZeroDowntime]
prev: /study/db-optimization/08-connection-pool
next: /study/db-optimization/10-monitoring
---

# DB 마이그레이션: 서비스를 멈추지 않고 스키마 바꾸기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) DB 마이그레이션이란 무엇이고, 왜 Flyway 같은 도구로 관리하는가?
DB 마이그레이션(스키마 마이그레이션)은 테이블 구조를 바꾸는 SQL을 버전 번호가 붙은 파일로 쌓아 두고, 도구가 DB마다 어디까지 적용했는지 기록해서 남은 파일만 순서대로 실행하게 하는 방식이다. 데이터를 다른 DB로 옮기는 "데이터 이전"과는 다른 말이다.

사람이 운영 DB에 ALTER TABLE을 직접 실행하면 로컬, 스테이징, 운영 DB의 구조가 조금씩 어긋나고, 누가 언제 무엇을 바꿨는지 남지 않는다. Flyway는 DB 안의 `flyway_schema_history` 테이블에 적용한 버전, 파일 이름, 체크섬(파일 내용으로 계산한 값), 성공 여부를 적는다. 애플리케이션이 뜰 때 아직 적용하지 않은 파일만 실행하므로, 새 개발자의 PC나 테스트용 DB도 명령 하나로 같은 구조가 된다.

이미 적용한 파일을 고치면 체크섬이 달라져 검증 단계에서 멈춘다. 그래서 변경은 언제나 새 파일로 쌓는다. 자세한 설명은 1~2절.

면접 팁: "스키마도 코드처럼 Git으로 버전을 관리하고 코드 리뷰를 거친다"는 점을 함께 말하면 좋다.
:::

::: details Q2. (기본) Flyway와 Liquibase의 차이는?
둘 다 스키마 변경 이력을 버전으로 관리하는 도구다. Flyway는 SQL 파일과 파일 이름 규칙(`V1__설명.sql`) 중심이라 단순하고, Liquibase는 changeset(변경 묶음) 단위로 XML, YAML, JSON, SQL을 쓰며 되돌리는 방법(rollback)을 함께 적는 데 강하다.

| 항목 | Flyway | Liquibase |
|---|---|---|
| 변경 단위 | 파일 하나(버전 번호) | changeset(id와 author) |
| 형식 | SQL, Java | SQL, XML, YAML, JSON |
| 되돌리기 | 오픈소스판에는 undo 명령이 없다(Teams 등급 이상) | 무료판에도 rollback 명령이 있고, createIndex 같은 변경은 되돌리는 SQL을 자동으로 만든다 |
| 이력 테이블 | `flyway_schema_history` | `DATABASECHANGELOG` |

공통점도 있다. 이미 적용한 변경을 고치면 체크섬이 달라져 둘 다 기본적으로 에러를 내고 멈춘다. Spring Boot는 둘 다 자동 설정한다. SQL 위주의 단순한 프로젝트는 Flyway, 여러 DBMS를 같은 정의로 지원하거나 되돌리는 절차를 미리 정의해야 하면 Liquibase를 고르는 편이다. 자세한 설명은 2절.
:::

::: details Q3. (기본) 대량 UPDATE를 한 번에 하지 않고 나눠서 하는 이유는?
한 트랜잭션이 수십만~수백만 행을 바꾸면 커밋할 때까지 그 행들의 락(lock, 잠금)을 계속 쥐고, 되돌리기용 기록(언두 로그)이 크게 쌓이고, 레플리카도 그 큰 변경을 한꺼번에 받아 뒤처지기 때문이다.

수천 행씩 나눠 커밋하면 락을 쥐는 시간이 짧아져 다른 요청이 사이사이 지나갈 수 있고, 중간에 실패해도 그 묶음만 다시 하면 된다. 주의할 점은 "나눠서 실행"과 "나눠서 커밋"이 다르다는 것이다. PostgreSQL의 DO 블록 안에서 반복해도 COMMIT이 없으면 반복 전체가 한 트랜잭션이다. 이 장의 실험에서 반복 다섯 번의 트랜잭션 ID가 모두 같았고, COMMIT을 넣자 반복마다 달라졌다. MySQL은 자동 커밋 상태에서 `UPDATE ... ORDER BY id LIMIT 5000`을 되풀이하면 문장 하나가 트랜잭션 하나가 된다.

묶음 크기는 보통 5,000~10,000행에서 시작하고, 묶음 사이에 잠깐 쉬면서 복제 지연을 본다. 자세한 설명은 8절.

면접 팁: "나눴는데 한 트랜잭션이면 소용없다"까지 말하면 실제로 해 본 사람처럼 들린다.
:::

::: details Q4. (기본) 서비스를 멈추지 않고 큰 테이블의 스키마를 바꾸는 방법은?
먼저 DB가 제공하는 온라인 변경으로 되는지 보고, 안 되면 새 테이블에 복사한 뒤 바꿔치기하는 도구(pt-online-schema-change, gh-ost)를 쓴다. 애플리케이션 배포는 expand-contract 순서로 나눈다.

- MySQL Online DDL: 이 장의 실험(MySQL 8.4, 30만 행)에서 컬럼 추가는 `ALGORITHM=INSTANT`로 0.01초 안에 끝났고, 인덱스 추가는 `ALGORITHM=INPLACE, LOCK=NONE`으로 1.79초 걸리는 동안 UPDATE가 막히지 않았다. 컬럼 타입 변경은 COPY 방식만 되어 테이블 전체를 복사했고, 그동안 UPDATE가 14초 넘게 기다렸다.
- PostgreSQL: NULL 허용 컬럼이나 상수 기본값 컬럼 추가는 카탈로그(DB가 테이블 구조를 적어 두는 표)만 바꿔 바로 끝나고, 인덱스는 `CREATE INDEX CONCURRENTLY`로 쓰기를 막지 않고 만든다.
- 주의: INSTANT라도 시작할 때 메타데이터 락(테이블 구조를 보호하는 락)을 잠깐 배타로 잡아야 한다. 오래 열린 트랜잭션이 있으면 ALTER가 기다리고, 그 뒤로 오는 평범한 SELECT까지 줄을 선다. 그래서 `SET SESSION lock_wait_timeout = 3`처럼 짧게 걸고 실행한다(MySQL 기본값은 31536000초, 1년이다).

자세한 설명은 3~5절.

면접 팁: 도구 이름보다 "어떤 락이 언제, 얼마나 걸리는가"를 기준으로 설명하면 좋다.
:::

::: details Q5. (심화) pt-online-schema-change와 gh-ost의 차이는?
둘 다 새 구조의 빈 테이블을 만들어 원본 행을 조금씩 복사하고 마지막에 이름을 바꿔치기한다. 다른 점은 복사하는 동안 생긴 변경을 따라잡는 방법이다. pt-osc는 원본 테이블에 트리거를 달아 같은 트랜잭션 안에서 새 테이블에도 쓰고, gh-ost는 트리거 없이 바이너리 로그(binlog)를 레플리카처럼 받아 따로 적용한다.

| 항목 | pt-online-schema-change | gh-ost |
|---|---|---|
| 변경 따라잡기 | 트리거(동기) | binlog(비동기) |
| 앱의 쓰기에 붙는 일 | 쓰기마다 트리거 작업이 붙는다 | 없다(gh-ost가 따로 쓴다) |
| 잠시 멈추기 | 복사는 멈춰도 트리거는 계속 돈다 | 멈추면 새 테이블 쓰기도 멈춘다 |
| 요구 조건 | 트리거를 쓸 수 있어야 한다. 외래 키는 옵션이 필요하다 | ROW 형식 binlog, MySQL 5.7 이상. 외래 키는 지원하지 않는다 |
| 마지막 교체 | 원자적 RENAME | 테이블 잠금과 원자적 RENAME(컷오버) |

쓰기가 많고 부하에 따라 속도를 조절해야 하면 gh-ost, 외래 키가 얽혀 있거나 binlog를 ROW 형식으로 둘 수 없으면 pt-osc를 고른다. 자세한 설명은 4절.
:::

::: details Q6. (심화) expand-contract 패턴이란 무엇인가?
스키마 변경을 넓히기(expand), 옮기기(migrate), 좁히기(contract) 세 단계로 나눠서, 어느 순간에도 옛 코드와 새 코드가 함께 동작하게 만드는 무중단 변경 방법이다. 병렬 변경(parallel change)이라고도 부른다.

롤링 배포(서버를 한 대씩 새 버전으로 바꾸는 배포) 중에는 옛 버전 서버와 새 버전 서버가 같은 DB를 함께 쓴다. 그래서 DB 구조는 두 버전 모두와 맞아야 한다.

1. 넓히기: 새 컬럼이나 테이블을 추가만 한다. NULL을 허용하거나 기본값을 준다. 옛 코드는 아무것도 모른 채 그대로 돈다.
2. 옮기기: 새 컬럼에도 쓰는 코드를 배포하고, 기존 행을 채우고(백필), 읽기를 새 컬럼으로 바꾼다.
3. 좁히기: 아무도 쓰지 않는 옛 컬럼과 제약을 지운다.

좁히기 전까지는 코드만 되돌리면 롤백이 끝나므로 배포 위험이 작아진다. 자세한 설명은 5절.
:::

::: details Q7. (심화) 컬럼 이름을 무중단으로 바꾸는 순서는?
`RENAME COLUMN`을 바로 실행하지 않고, 새 컬럼 추가 → 두 컬럼에 함께 쓰기(이중 쓰기) → 기존 행 복사(백필) → 읽기를 새 컬럼으로 전환 → 옛 컬럼 쓰기 중단과 삭제의 다섯 단계로 나눈다.

`RENAME COLUMN` 자체는 MySQL 8.4에서 INSTANT라 0.01초에 끝난다. 하지만 그 순간부터 옛 이름으로 조회하는 서버는 모두 `Unknown column` 에러(1054)를 낸다. 롤링 배포 중이라면 옛 버전 서버가 아직 남아 있으므로 장애가 된다. 단계마다 배포를 한 번씩 하고, 다음 단계로 가기 전에 옛 코드와 새 코드가 함께 돌아도 문제없는지 확인한다.

코드에서 부르는 이름만 바꾸고 싶다면 ORM 매핑(예: JPA의 `@Column(name = "name")`)으로 필드 이름만 바꾸고 DB 컬럼은 그대로 두는 방법이 가장 간단하다. 자세한 설명은 5절.
:::

::: details Q8. (심화) 마이그레이션이 실패하거나 배포를 되돌려야 할 때 롤백 전략은?
운영에서는 스키마를 되감기보다 문제를 고치는 새 마이그레이션을 앞으로 추가하는 것(roll forward)이 기본이다. 그러려면 스키마 변경을 항상 이전 버전 코드와 맞게(expand-contract) 만들어, 문제가 생기면 코드만 되돌려도 되게 한다.

- Flyway 오픈소스판은 undo 명령을 지원하지 않는다(실행하면 "undo is not supported by OSS Edition" 에러). 되돌리는 SQL은 따로 준비하되 마이그레이션 폴더 밖에 둔다. 같은 폴더에 `V10__x.undo.sql`처럼 두면 버전 10이 두 개라며 Flyway가 멈춘다.
- 컬럼 삭제, 테이블 삭제, 타입 축소는 데이터가 사라져 되돌릴 수 없으니 실행 전에 백업한다.
- DBMS 차이: PostgreSQL은 DDL도 트랜잭션으로 되돌릴 수 있어서, 실패한 마이그레이션 파일이 통째로 취소된다. MySQL은 DDL이 암묵적으로 커밋되어, 파일 중간에서 실패하면 앞부분만 적용된 채 남는다. 이때 Flyway는 실패 기록을 남기고 다음 실행을 거부하므로, 사람이 남은 변경을 치우고 `flyway repair`를 해야 한다. 그래서 MySQL에서는 파일 하나에 DDL 하나를 두는 편이 안전하다.

자세한 설명은 6절.

면접 팁: "롤백 스크립트를 만든다"에서 끝내지 말고 "되돌릴 필요가 없게 호환되는 순서로 바꾼다"까지 말한다.
:::

::: info 학습 목표
- DB 마이그레이션이 "데이터 이전"이 아니라 "스키마 변경 이력 관리"라는 것을 설명할 수 있다.
- Flyway 파일 이름 규칙과 이력 테이블, Liquibase changeset을 읽고 쓸 수 있다.
- 큰 테이블 ALTER가 어떤 락을 얼마나 거는지(INSTANT, INPLACE, COPY, 메타데이터 락) 설명하고, pt-online-schema-change와 gh-ost의 동작 차이를 비교할 수 있다.
- 컬럼 추가, 삭제, 이름 바꾸기를 expand-contract 순서로 배포와 함께 계획할 수 있다.
- 롤백 전략, 마이그레이션 테스트, 대량 UPDATE 분할을 실무에 적용할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 3장 DDL과 DCL](/study/database/03-ddl-dcl), [데이터베이스 20장 동시성 제어: 락, MVCC, 데드락](/study/database/20-lock-mvcc), [데이터베이스 22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제](/study/database/22-connection-partition-replication)
- 이 장에서 처음 나오는 말:
  - 스키마 마이그레이션: 테이블 구조 변경을 버전 붙은 파일로 쌓아 순서대로 적용하는 방식
  - Online DDL: 테이블을 쓰는 동안에도 구조를 바꾸는 MySQL 기능(INSTANT, INPLACE, COPY)
  - 메타데이터 락: 테이블 구조가 쓰이는 도중에 바뀌지 않도록 MySQL이 거는 락
  - 롤링 배포: 서버 여러 대를 한 대씩 새 버전으로 바꾸는 배포. 그동안 옛 코드와 새 코드가 함께 돈다
  - 백필(backfill): 새로 만든 컬럼에 기존 행의 값을 뒤늦게 채워 넣는 작업
  - expand-contract: 넓히고, 옮기고, 좁히는 세 단계로 나눈 무중단 스키마 변경 순서
:::

영업 중인 가게를 리모델링한다고 해 보자. 문을 닫고 한 번에 뜯어고치면 빠르지만 그동안 손님을 받지 못한다. 그래서 칸막이를 치고 한 구역씩 고치며, 공사 일지에 언제 무엇을 바꿨는지 적는다. DB 스키마 변경도 같다. 이 장은 공사 일지에 해당하는 마이그레이션 도구와, 서비스를 멈추지 않고 고치는 방법을 차례로 다룬다.

## 1. 마이그레이션이란: 스키마 변경 이력 관리

이 절에서는 이 장의 "마이그레이션"이 무엇을 뜻하는지부터 정한다. 마이그레이션(migration)은 일상에서 "이주, 옮기기"라는 뜻이라 데이터를 다른 DB로 옮기는 일로 오해하기 쉽다. 이 장에서 말하는 마이그레이션은 테이블 구조가 바뀌어 온 이력을 관리하는 일이다.

### 왜 필요한가

개발자 A가 새 기능을 만들며 로컬 DB의 `orders` 테이블에 `memo` 컬럼(열)을 추가하고, 코드도 `memo`를 쓰도록 고쳤다고 하자. 코드는 Git을 거쳐 운영 서버까지 배포되지만, 스테이징 DB와 운영 DB에 `memo` 컬럼을 추가하는 일은 누가 기억할까? 배포 담당자가 깜빡하면 새 코드는 운영에서 `Unknown column 'memo'` 에러를 낸다. 반대로 누군가 운영 DB에서 급하게 인덱스를 추가하고 기록을 남기지 않으면, 다음에 새로 만든 테스트 DB에는 그 인덱스가 없어 성능 테스트 결과가 운영과 달라진다.

문제는 DB가 여러 벌이라는 데서 온다.

- 개발자마다 PC에 있는 로컬 DB
- CI(지속적 통합, 코드를 올릴 때마다 자동으로 빌드하고 테스트하는 시스템)가 테스트마다 새로 만드는 DB
- 배포 전에 확인하는 스테이징 DB
- 실제 서비스가 쓰는 운영 DB

이 DB들이 같은 구조를 가지려면 구조 변경도 코드처럼 파일로 남기고, 리뷰하고, 같은 순서로 적용해야 한다.

### 쉽게 말하면

Git이 코드의 변경을 커밋으로 차곡차곡 쌓듯, 마이그레이션 도구는 DB 구조의 변경을 번호 붙은 SQL 파일로 쌓는다. 그리고 DB마다 "몇 번 파일까지 적용했다"는 책갈피를 DB 안에 꽂아 둔다. 새 파일이 생기면 책갈피 다음 파일부터 실행하고 책갈피를 옮긴다.

비유와 다른 점도 있다. Git 커밋은 언제든 되돌릴 수 있지만, 이미 실행한 DDL은 되돌리기 어렵고 데이터가 사라지기도 한다. 그래서 6절에서 롤백을 따로 다룬다.

### 정확한 정의

스키마(schema)는 테이블, 컬럼, 인덱스, 제약 조건처럼 데이터를 담는 그릇의 구조다. 스키마를 바꾸는 SQL을 DDL(Data Definition Language, 테이블 구조를 만들고 바꾸고 지우는 SQL. `CREATE`, `ALTER`, `DROP` 등)이라고 한다. DDL 문법은 [데이터베이스 3장](/study/database/03-ddl-dcl)에서 다룬다.

스키마 마이그레이션은 DDL을 버전 순서가 있는 파일로 저장해 두고, 도구가 다음 일을 하게 하는 방식이다.

1. 파일을 버전 순서로 줄 세운다.
2. DB 안의 이력 테이블(Flyway는 `flyway_schema_history`)을 읽어 이미 적용한 버전을 확인한다.
3. 아직 적용하지 않은 파일만 순서대로 실행하고, 결과를 이력 테이블에 적는다.

![마이그레이션 파일 네 개를 로컬, 스테이징, 운영 DB에 적용할 때 DB마다 이력 테이블을 보고 남은 버전만 실행하는 모습](/images/study-db-optimization/09-migration-history-light.png)
![마이그레이션 파일 네 개를 로컬, 스테이징, 운영 DB에 적용할 때 DB마다 이력 테이블을 보고 남은 버전만 실행하는 모습](/images/study-db-optimization/09-migration-history-dark.png)

그림의 세 DB는 같은 파일 네 개를 보지만 책갈피 위치가 다르다. 로컬 DB는 이미 V4까지 적용해서 할 일이 없고, 스테이징 DB는 V4만, 운영 DB는 V3와 V4를 실행한다. 명령은 똑같이 `flyway migrate` 하나다.

이 장의 마이그레이션과 자주 헷갈리는 말을 나눠 둔다.

| 구분 | 스키마 마이그레이션 (이 장) | 데이터 이전 |
|---|---|---|
| 무엇을 하나 | 테이블 구조 변경 이력을 버전으로 관리한다 | 데이터를 다른 DB나 시스템으로 옮긴다 |
| 예 | 컬럼 추가, 인덱스 추가, 테이블 생성 | Oracle에서 PostgreSQL로 옮기기, 사내 서버에서 클라우드로 옮기기 |
| 도구 | Flyway, Liquibase | DB 덤프와 복원, 클라우드 이전 서비스, CDC 도구 |
| 얼마나 자주 | 기능을 배포할 때마다 | 몇 년에 한 번 |

"데이터 마이그레이션"이 스키마 변경에 딸린 데이터 수정(예: 새 컬럼에 기존 행의 값을 채우는 일)을 가리킬 때도 있다. 5절의 백필과 8절의 배치 업데이트가 그런 작업이다.

### 예시: Flyway가 남기는 이력

실제로 어떤 기록이 남는지 보자. PostgreSQL 18 컨테이너에 Flyway 13.12.0(오픈소스판) 명령줄 도구로 파일 네 개를 적용했다. 실험용 스키마 이름은 `fw3`이다.

```text
V1__create_users.sql       CREATE TABLE users (id bigint PRIMARY KEY, name text NOT NULL);
V2__add_email_column.sql   ALTER TABLE users ADD COLUMN email text;
V3__add_email_index.sql    CREATE INDEX CONCURRENTLY idx_users_email ON users(email);
R__active_users_view.sql   CREATE OR REPLACE VIEW active_users AS SELECT id, name FROM users;
```

`flyway migrate`의 출력이다(앞부분의 접속 정보는 뺐다).

```text
Creating Schema History table "fw3"."flyway_schema_history" ...
Current version of schema "fw3": null
Migrating schema "fw3" to version "1 - create users"
Migrating schema "fw3" to version "2 - add email column"
Migrating schema "fw3" to version "3 - add email index" [non-transactional]
Migrating schema "fw3" with repeatable migration "active users view"
Successfully applied 4 migrations to schema "fw3", now at version v3 (execution time 00:00.024s)
```

이력 테이블을 조회했다.

```sql
SELECT installed_rank, version, description, type, script, checksum, success
FROM fw3.flyway_schema_history
ORDER BY installed_rank;
```

| installed_rank | version | description | type | script | checksum | success |
|---|---|---|---|---|---|---|
| 0 | NULL | `<< Flyway Schema Creation >>` | SCHEMA | "fw3" | NULL | t |
| 1 | 1 | create users | SQL | V1__create_users.sql | 327137088 | t |
| 2 | 2 | add email column | SQL | V2__add_email_column.sql | -596222700 | t |
| 3 | 3 | add email index | SQL | V3__add_email_index.sql | 403048683 | t |
| 4 | NULL | active users view | SQL | R__active_users_view.sql | -888303411 | t |

한 줄씩 읽으면 이렇다.

- `installed_rank`: 적용한 순서다. 0번은 Flyway가 스키마를 새로 만들었다는 기록이다.
- `version`: 파일 이름의 버전이다. `R`로 시작하는 반복 마이그레이션은 버전이 없어 NULL이다.
- `description`: 파일 이름에서 `__` 뒤를 읽고 밑줄을 띄어쓰기로 바꾼 것이다.
- `checksum`: 파일 내용으로 계산한 값이다. 다음 실행 때 파일이 바뀌었는지 이 값으로 알아챈다(2절).
- `success`: 성공했는지다. PostgreSQL은 `t`(참), MySQL은 `1`로 보인다.

같은 명령을 한 번 더 실행하면 이미 적용한 버전은 건너뛰고 `Schema "fw3" is up to date. No migration necessary.` 같은 안내만 남긴다. 정리하면, 마이그레이션 도구는 "무엇을 바꿨는가(파일)"와 "어디까지 바꿨는가(이력 테이블)"를 따로 관리해서 어느 DB든 같은 상태로 맞춘다.

## 2. 마이그레이션 도구: Flyway와 Liquibase

이 절에서는 Java와 Spring 진영에서 가장 많이 쓰는 두 도구를 비교하고, 파일 이름 규칙, 설정, 자주 걸리는 함정을 본다.

### Flyway vs Liquibase

스키마 마이그레이션 도구는 SQL 변경 이력을 버전으로 관리하여 환경 간 일관성을 보장한다. 두 도구 모두 동일한 목적을 수행하지만 철학과 사용 방식이 다르다. 쉽게 말해 Flyway는 "SQL 파일을 번호 순서대로 실행해 주는 도구"이고, Liquibase는 "변경을 구조화된 문서(changeset)로 적고 되돌리는 법까지 적어 두는 도구"다.

| 항목 | Flyway | Liquibase |
|------|--------|-----------|
| 변경 정의 방식 | SQL 파일 또는 Java 클래스 | SQL, XML, YAML, JSON |
| 롤백 지원 | 유료 플랜(Teams 이상)에서만 지원 | 오픈소스에서도 rollback 태그 제공 |
| Spring Boot 통합 | `spring-boot-starter` 자동 설정 | `spring-boot-starter` 자동 설정 |
| 체크섬 검증 | 기존 파일 수정 시 오류 발생 | 기존 changeset 수정 시 오류 발생 (runOnChange, validCheckSum으로 예외 지정) |
| 실무 선호도 | 단순 SQL 위주 프로젝트에서 선호 | 복잡한 롤백, 다중 DB 지원이 필요한 경우 선호 |
| 학습 비용 | 낮음 | 중간 (XML/YAML 포맷 학습 필요) |

표의 몇 칸은 풀어 둔다.

- 롤백 지원: Flyway의 되돌리기 기능(undo)은 Teams 등급 이상에서 쓰는 유료 기능이다. 오픈소스판 Flyway 13.12.0으로 `flyway undo`를 실행하자 `ERROR: Flyway Redgate Edition Required: undo is not supported by OSS Edition`이 나왔다. Liquibase는 무료판에도 `rollback`(지정한 태그까지), `rollback-count`(최근 몇 개), `rollback-to-date`(지정한 시각까지) 명령이 있다. 순서와 상관없이 changeset 하나만 골라 되돌리는 `rollback-one-changeset`은 Pro 전용이다.
- Spring Boot 통합: 라이브러리를 넣으면 Spring Boot가 애플리케이션을 시작할 때 마이그레이션을 실행한다. Spring Boot 3에서는 `org.flywaydb:flyway-core`와 함께 쓰는 DB에 맞는 모듈(예: `flyway-mysql`, `flyway-database-postgresql`)을 넣는다. 최근 Flyway는 DB별 지원을 이런 모듈로 나눠 두었다. Liquibase는 `org.liquibase:liquibase-core`를 넣는다. Spring Boot 4부터는 `spring-boot-starter-flyway`, `spring-boot-starter-liquibase` 스타터가 따로 있다.
- 체크섬 검증: Liquibase도 이미 실행한 changeset이 바뀌면 경고로 넘어가지 않고 멈춘 뒤 에러를 낸다(공식 문서). 내용이 바뀔 때마다 다시 실행하려는 changeset에는 `runOnChange="true"`를 주고, 일부러 고친 것을 인정하려면 `<validCheckSum>`에 체크섬을 적는다.

실무에서는 Flyway가 더 널리 쓰이는 편이다. Spring Boot가 자동 설정을 기본으로 제공하고(Liquibase도 마찬가지다), SQL 파일만으로 대부분의 요구를 채울 수 있어 배우기 쉽기 때문이다.

### Flyway 파일명 규칙

Flyway는 파일 이름만 보고 실행 순서와 종류를 정한다.

```
V{version}__{description}.sql     -- 버전 마이그레이션 (한 번만 실행)
R__{description}.sql              -- 반복 마이그레이션 (내용 변경 시 재실행)
U{version}__{description}.sql     -- Undo 마이그레이션 (Teams 플랜)
```

| 접두사 | 이름 | 언제 실행되나 | 쓰임 |
|---|---|---|---|
| `V` | 버전 마이그레이션 | 아직 적용하지 않은 버전만, 버전 순서대로 한 번 | 테이블 생성, 컬럼 추가처럼 한 번만 하는 변경 |
| `R` | 반복 마이그레이션 | 버전 마이그레이션이 모두 끝난 뒤, 파일 내용(체크섬)이 바뀔 때마다 다시 | 뷰, 함수처럼 통째로 다시 만들어도 되는 정의 |
| `U` | Undo 마이그레이션 | 같은 버전의 `V`를 되돌릴 때(`flyway undo`) | Teams 등급 이상에서만 쓴다 |

예시:

```
V1__init.sql
V2__add_users_table.sql
V3__add_email_index.sql
V20240101120000__add_created_at_column.sql   -- 타임스탬프 방식
```

버전은 숫자로 비교한다. 그래서 `V10`은 `V2`보다 뒤다. 여러 사람이 동시에 파일을 만들면 같은 번호가 겹치기 쉬워서, 마지막 예처럼 날짜와 시각을 버전으로 쓰는 팀도 많다.

버전 구분자는 `__` (언더스코어 두 개)이다. 밑줄을 하나만 쓰면 어떻게 될까? `V4_add_phone.sql`이라는 파일을 두고 실행해 보면(실험용 스키마 `fw2`, 이미 V3까지 적용된 상태) 에러 없이 이런 안내만 나온다.

```text
1 SQL migrations were detected but not run because they did not follow the filename convention.
Set 'validateMigrationNaming' to true to fail fast and see a list of the invalid file names.
Schema "fw2" is up to date. No migration necessary.
```

기본 설정에서는 이름 규칙에 맞지 않는 파일을 실행하지 않고 넘어간다. 파싱 오류로 멈추는 것이 아니라 조용히 빠지는 것이라 더 위험하다. 개발자는 컬럼이 추가된 줄 알고 배포했는데 실제로는 아무 일도 일어나지 않는다. `validateMigrationNaming`을 켜면 바로 에러로 멈춘다.

```text
ERROR: Invalid SQL filenames found:
Invalid versioned migration name format: V4_add_phone.sql (could not recognise version number 4_add_phone)
```

Spring Boot에서는 `spring.flyway.validate-migration-naming: true`로 켠다. 처음부터 켜 두는 편이 안전하다.

이미 적용한 파일을 고치면 어떻게 될까? 적용이 끝난 `V2` 파일의 컬럼 타입을 `text`에서 `varchar(320)`으로 바꾼 뒤 다시 실행했다.

```text
ERROR: Validate failed: Migrations have failed validation
Migration checksum mismatch for migration version 2
-> Applied to database : -596222700
-> Resolved locally    : -1606704506
Either revert the changes to the migration, or run repair to update the schema history.
```

DB에 적힌 체크섬과 지금 파일의 체크섬이 달라 멈췄다. 이미 적용한 파일은 원래대로 되돌리고, 바꾸고 싶은 내용은 새 버전 파일로 쓴다. `flyway repair`는 이력 테이블의 체크섬을 지금 파일 기준으로 고쳐 주지만, DB 구조는 바꾸지 않는다. 주석만 고친 경우처럼 실제 구조에 영향이 없을 때만 쓴다.

버전이 엇갈리는 경우도 흔하다. 두 개발자가 각자 브랜치에서 `V5`와 `V10`을 만들었는데 `V10`이 먼저 운영에 나갔다고 하자. 나중에 `V5`가 합쳐지면 Flyway는 이미 적용한 `V10`보다 낮은 `V5`를 보고 멈춘다.

```text
ERROR: Validate failed: Migrations have failed validation
Detected resolved migration not applied to database: 5.
To ignore this migration, set -ignoreMigrationPatterns='*:ignored'. To allow executing this migration, set -outOfOrder=true.
```

`outOfOrder=true`(Spring Boot는 `spring.flyway.out-of-order: true`)로 두면 `V5`를 `[out of order]` 표시와 함께 실행한다. 다만 DB마다 적용 순서가 달라질 수 있어 Flyway도 `may not be reproducible`(같은 결과를 다시 만든다는 보장이 없다)이라고 경고한다. 보통은 파일 번호를 새로 매겨 `V11`로 올리는 편이 안전하다.

V3 파일 안에는 다음과 같은 SQL이 들어간다. PostgreSQL 문법이다.

```sql
-- V3__add_email_index.sql
CREATE INDEX CONCURRENTLY idx_users_email ON users(email);
```

`CONCURRENTLY`는 테이블의 쓰기를 막지 않고 인덱스를 만드는 PostgreSQL 옵션이다(3절). 대신 트랜잭션 블록 안에서는 실행할 수 없다. `BEGIN;` 뒤에 실행하면 `ERROR: CREATE INDEX CONCURRENTLY cannot run inside a transaction block`이 난다. Flyway는 이런 문장을 알아보고 트랜잭션 없이 실행한다. 1절의 출력에서 V3 옆에 붙은 `[non-transactional]`이 그 표시다. MySQL에는 `CONCURRENTLY`가 없고, 같은 목적으로 `ALGORITHM=INPLACE, LOCK=NONE`을 쓴다(3절).

### Spring Boot에서 쓰기

```yaml
# application.yml (Spring Boot)
spring:
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false   # 기존 DB에 처음 적용할 때만 true
```

파일은 `src/main/resources/db/migration/` 아래에 둔다. 자주 쓰는 속성과 Spring Boot 기본값은 다음과 같다.

| 속성 | 기본값 | 뜻 |
|---|---|---|
| `spring.flyway.enabled` | `true` | 애플리케이션을 시작할 때 마이그레이션을 실행한다 |
| `spring.flyway.locations` | `classpath:db/migration` | 마이그레이션 파일을 찾을 위치 |
| `spring.flyway.baseline-on-migrate` | `false` | 이력 테이블 없이 테이블만 있는 DB에 처음 붙일 때, 지금 상태를 기준 버전으로 기록한다 |
| `spring.flyway.validate-on-migrate` | `true` | 실행 전에 체크섬과 버전 순서를 검증한다 |
| `spring.flyway.validate-migration-naming` | `false` | 이름 규칙에 맞지 않는 파일을 에러로 볼지 정한다 |
| `spring.flyway.out-of-order` | `false` | 이미 적용한 버전보다 낮은 버전을 나중에 실행할지 정한다 |

`baseline-on-migrate`가 왜 필요한지도 실험으로 보자. 테이블이 이미 있는 MySQL DB에 Flyway를 처음 붙이면 이렇게 멈춘다.

```text
ERROR: Found non-empty schema(s) `o05` but no schema history table. Use baseline() or set baselineOnMigrate to true to initialize the schema history table.
```

"이 DB에는 테이블이 있는데 이력이 없으니, 어디서부터 적용해야 할지 모르겠다"는 뜻이다. `baselineOnMigrate=true`로 실행하면 `Successfully baselined schema with version: 1`과 함께 지금 상태를 버전 1로 기록하고, 버전 2부터 실행한다. 그래서 주석에 "기존 DB에 처음 적용할 때만 true"라고 적혀 있다. 늘 켜 두면 잘못된 DB에 접속했을 때도 그대로 진행해 버리므로 평소에는 끈다.

서버 여러 대가 동시에 뜨면 어떻게 될까? Flyway는 마이그레이션하는 동안 DB에 락을 잡아 한 대만 실행하고 나머지는 기다리게 한다(PostgreSQL에서는 advisory lock, 애플리케이션이 이름 붙여 쓰는 잠금을 쓴다). 그래도 큰 테이블을 바꾸는 마이그레이션이 애플리케이션 시작 시간을 잡아먹으면 헬스 체크에 실패할 수 있어서, 운영에서는 마이그레이션을 배포 파이프라인의 별도 단계로 먼저 실행하는 팀도 많다.

### Flyway로 CREATE INDEX CONCURRENTLY를 실행할 때 (심화)

::: info 처음 읽는다면
이 절은 PostgreSQL에서 Flyway로 `CREATE INDEX CONCURRENTLY`를 쓸 때 필요한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

1절의 실험은 처음에 Flyway 기본 설정으로 실행했을 때 멈췄다. 1분이 지나도 끝나지 않아 DB의 세션 상태를 보니 이랬다(1절의 출력은 아래 설정을 바꾼 뒤 다시 실행해 얻었다).

| pid | state | wait_event_type | wait_event | query |
|---|---|---|---|---|
| 19923 | idle in transaction | Client | ClientRead | `SELECT COUNT(*) FROM pg_namespace WHERE nspname=$1` |
| 19924 | active | Lock | virtualxid | `CREATE INDEX CONCURRENTLY idx_users_email ON users(email)` |

Flyway는 기본 설정에서 다른 서버가 끼어들지 못하게 트랜잭션 안에서 advisory lock을 잡는다. 19923이 그 Flyway 연결로, 트랜잭션을 연 채 기다리고 있다. 그런데 `CREATE INDEX CONCURRENTLY`는 인덱스를 만들기 전에 그보다 먼저 시작한 트랜잭션이 모두 끝나기를 기다린다(19924, `virtualxid` 대기). 두 연결이 서로를 기다리는 꼴이라 끝나지 않는다.

Flyway 공식 문서는 이런 문장에는 `postgresql.transactional.lock`을 `false`로 두라고 안내한다. 그러면 트랜잭션 대신 세션 단위 락을 쓰고, 같은 마이그레이션이 바로 끝났다. Spring Boot에서는 `spring.flyway.postgresql.transactional-lock: false`다.

```bash
flyway -postgresql.transactional.lock=false migrate
```

또 Flyway 기본 설정(`mixed: false`)에서는 한 파일에 트랜잭션 없이 돌아야 하는 문장과 일반 문장을 섞을 수 없다. `CREATE INDEX CONCURRENTLY`는 파일 하나에 따로 둔다.

### Liquibase 예시

Liquibase는 변경을 changeset이라는 단위로 적는다. changeset은 `id`와 `author`로 구별하고, 실행 기록은 DB의 `DATABASECHANGELOG` 테이블에 남는다(id, author, 파일 이름, 실행 시각, 체크섬 등). 동시에 여러 서버가 실행하지 않도록 `DATABASECHANGELOGLOCK` 테이블로 잠근다.

```xml
<!-- db/changelog/003-add-email-index.xml -->
<databaseChangeLog>
  <changeSet id="003" author="team">
    <createIndex tableName="users" indexName="idx_users_email">
      <column name="email"/>
    </createIndex>
    <rollback>
      <dropIndex tableName="users" indexName="idx_users_email"/>
    </rollback>
  </changeSet>
</databaseChangeLog>
```

줄 단위로 읽으면 이렇다.

- `changeSet id="003" author="team"`: 이 변경의 이름표다. 같은 id와 author가 이미 실행되었으면 건너뛴다.
- `createIndex`: `users.email`에 `idx_users_email` 인덱스를 만든다. Liquibase가 DBMS에 맞는 `CREATE INDEX` 문을 만들어 준다.
- `rollback`: 이 changeset을 되돌릴 때 실행할 내용이다.

Liquibase는 `rollback` 블록을 명시적으로 작성할 수 있어 복잡한 롤백 시나리오에 유리하다. 사실 `createIndex`, `addColumn`, `createTable`, `renameColumn` 같은 변경은 Liquibase가 되돌리는 SQL을 스스로 만들 수 있어서, 이 예의 `rollback` 블록은 자동으로 만들어지는 것과 같다. 반대로 `dropTable`, `insert`, `sql`(직접 쓴 SQL)처럼 원래 상태를 알 수 없는 변경은 `rollback`을 직접 적어야 한다. SQL 형식 changelog는 모든 changeset에 직접 적어야 한다.

되돌리기는 명령으로 한다.

```bash
# 가장 최근에 실행한 changeset 1개를 되돌린다
liquibase rollback-count --count=1
```

## 3. 큰 테이블 ALTER가 위험한 이유

마이그레이션 파일은 결국 DB에서 ALTER TABLE 같은 DDL로 실행된다. 작은 테이블에서는 눈 깜짝할 새 끝나지만, 수천만 행짜리 테이블에서는 몇 분에서 몇 시간이 걸리기도 한다. 그동안 어떤 락이 걸리느냐가 장애가 나느냐를 가른다. 이 절은 MySQL(InnoDB)을 중심으로 보고 끝에 PostgreSQL을 짧게 비교한다.

락은 여러 요청이 같은 데이터를 동시에 고치다 꼬이지 않도록 DB가 거는 잠금이다. 읽기끼리는 함께 해도 되는 공유 락(S 락)과 혼자만 쓰는 배타 락(X 락)이 기본이고, 락을 못 잡은 요청은 기다린다. 자세한 원리는 [데이터베이스 20장](/study/database/20-lock-mvcc)에서 다룬다.

### 대형 테이블 ALTER의 테이블 락 문제

수천만 건 이상의 테이블에 `ALTER TABLE`을 실행하면, 방식에 따라 스키마 변경이 끝날 때까지 테이블 쓰기가 막힌다. 가장 오래된 방식은 테이블 복사다. 새 구조의 빈 테이블을 만들고 모든 행을 옮겨 담은 뒤 원래 테이블과 바꿔치기한다. 복사하는 동안 원본에 쓰기가 들어오면 복사본과 어긋나므로, MySQL은 메타데이터 락(MDL, Metadata Lock: 테이블을 쓰는 동안 구조가 바뀌지 않도록, 또 구조를 바꾸는 동안 테이블이 쓰이지 않도록 보호하는 락)을 걸어 변경이 끝날 때까지 INSERT, UPDATE, DELETE를 막는다. MySQL 5.5까지는 대부분의 ALTER가 이 방식이었고, 지금도 컬럼 타입 변경 같은 작업은 이 방식(`ALGORITHM=COPY`)만 된다.

실제로 무엇이 막히는지 MySQL 8.4.13 컨테이너에서 확인했다. 30만 행 테이블(행마다 약 400바이트 문자열을 넣어 테이블을 키웠다)의 컬럼 타입을 COPY 방식으로 바꾸고, 1초쯤 뒤에 다른 세션에서 같은 테이블로 SELECT와 UPDATE를 하나씩 보냈다.

```sql
-- 세션 1: 컬럼 타입 변경 (COPY만 된다)
ALTER TABLE orders MODIFY COLUMN amount INT NOT NULL, ALGORITHM=COPY;
-- 세션 2: 1초 뒤 읽기
SELECT id, amount FROM orders WHERE id = 10;
-- 세션 3: 1초 뒤 쓰기
UPDATE orders SET status = 'shipped' WHERE id = 10;
```

| 세션 | 시작 | 끝 | 걸린 시간 |
|---|---|---|---|
| ALTER (COPY) | 08:45:34.095 | 08:45:49.162 | 15.07초 |
| SELECT | 08:45:35.058 | 08:45:35.061 | 0.003초 |
| UPDATE | 08:45:35.066 | 08:45:49.171 | 14.1초 (ALTER가 끝날 때까지 대기) |

그 사이(ALTER 시작 2초 뒤) 세션 목록과 메타데이터 락을 보면 이유가 보인다.

```sql
SELECT ID, TIME, STATE, INFO FROM information_schema.PROCESSLIST WHERE DB = 'o05';
SELECT OBJECT_NAME, LOCK_TYPE, LOCK_STATUS, OWNER_THREAD_ID
FROM performance_schema.metadata_locks WHERE OBJECT_SCHEMA = 'o05';
```

| ID | TIME | STATE | INFO |
|---|---|---|---|
| 366 | 2 | copy to tmp table | `ALTER TABLE orders MODIFY COLUMN amount INT NOT NULL, ALGORITHM=COPY` |
| 368 | 1 | Waiting for table metadata lock | `UPDATE orders SET status = 'shipped' WHERE id = 10` |

| OBJECT_NAME | LOCK_TYPE | LOCK_STATUS | OWNER_THREAD_ID |
|---|---|---|---|
| orders | SHARED_NO_WRITE | GRANTED | 523 |
| orders | SHARED_WRITE | PENDING | 525 |

![ALGORITHM=COPY ALTER가 15초 동안 테이블을 복사하는 사이 SELECT는 바로 끝나고 UPDATE는 메타데이터 락을 기다리는 타임라인](/images/study-db-optimization/09-alter-copy-timeline-light.png)
![ALGORITHM=COPY ALTER가 15초 동안 테이블을 복사하는 사이 SELECT는 바로 끝나고 UPDATE는 메타데이터 락을 기다리는 타임라인](/images/study-db-optimization/09-alter-copy-timeline-dark.png)

ALTER가 쥔 `SHARED_NO_WRITE`는 이름 그대로 "읽기는 함께 해도 되지만 쓰기는 안 된다"는 락이다. 그래서 SELECT는 그대로 지나갔고, UPDATE가 요청한 `SHARED_WRITE`는 `PENDING`(대기)이 되었다. 쿼리 상태에는 `Waiting for table metadata lock`이 찍힌다. 테이블이 수천만 행이면 이 대기가 수십 분이 되고, 그동안 주문 생성 같은 쓰기 요청이 전부 쌓여 커넥션 풀이 바닥난다([8장](/study/db-optimization/08-connection-pool)).

### MySQL Online DDL: INSTANT, INPLACE, COPY

MySQL 5.6부터는 테이블을 쓰는 동안에도 구조를 바꾸는 Online DDL을 지원하고, 8.0.12부터는 메타데이터만 고치는 INSTANT까지 생겼다. ALTER 끝에 `ALGORITHM`과 `LOCK`을 붙여 방식을 고른다. 버전별 지원 범위와 binlog의 관계는 [DB 성능 최적화 12장](/study/db-optimization/12-mysql-innodb)에서 다루고, 여기서는 마이그레이션에 필요한 만큼만 본다.

| 방식 | 하는 일 | 쓰기 허용 | 실험 (MySQL 8.4, 30만 행) |
|---|---|---|---|
| INSTANT | 데이터 사전(테이블 구조 정보)만 고친다. 행은 건드리지 않는다 | 예 | 컬럼 추가, 이름 변경, 삭제가 0.00~0.01초 |
| INPLACE | 새 테이블로 옮기지 않고 그 자리에서 처리한다(인덱스 만들기, 필요하면 테이블 재구성). 시작과 끝에만 잠깐 배타 락을 잡는다 | 예 (`LOCK=NONE`) | 인덱스 추가 0.27초 (행을 키운 뒤 1.79초) |
| COPY | 새 테이블로 전부 복사한다 | 아니오 (읽기만) | 컬럼 타입 변경 0.81초, `300000 rows affected` (행을 키운 뒤 15.07초) |

실험에 쓴 문장과 걸린 시간이다.

```sql
ALTER TABLE orders ADD COLUMN memo TEXT NULL, ALGORITHM=INSTANT;                              -- 0.01 sec
ALTER TABLE orders ADD COLUMN channel VARCHAR(20) NOT NULL DEFAULT 'web', ALGORITHM=INSTANT;  -- 0.00 sec
ALTER TABLE orders ADD COLUMN coupon_id INT NULL AFTER customer_id, ALGORITHM=INSTANT;        -- 0.00 sec
ALTER TABLE orders RENAME COLUMN coupon_id TO coupon_no, ALGORITHM=INSTANT;                   -- 0.01 sec
ALTER TABLE orders DROP COLUMN coupon_no, ALGORITHM=INSTANT;                                  -- 0.00 sec
ALTER TABLE orders ADD INDEX idx_customer (customer_id), ALGORITHM=INPLACE, LOCK=NONE;        -- 0.27 sec
ALTER TABLE orders MODIFY COLUMN amount BIGINT NOT NULL, ALGORITHM=COPY;                      -- 0.81 sec, 300000 rows affected
```

INSTANT와 INPLACE는 `0 rows affected`인데 COPY만 `300000 rows affected`다. 행을 전부 새 테이블로 옮겼다는 뜻이다. INPLACE로 인덱스를 만드는 1.79초 동안 다른 세션의 UPDATE는 0.024초, SELECT는 0.006초에 끝났다. COPY일 때 UPDATE가 14초를 기다린 것과 대조된다.

안 되는 방식을 고르면 MySQL은 실행하지 않고 에러를 낸다.

```text
ALTER TABLE orders ADD INDEX idx_customer (customer_id), ALGORITHM=INSTANT;
ERROR 1845 (0A000): ALGORITHM=INSTANT is not supported for this operation. Try ALGORITHM=COPY/INPLACE.

ALTER TABLE orders MODIFY COLUMN amount BIGINT NOT NULL, ALGORITHM=INPLACE;
ERROR 1846 (0A000): ALGORITHM=INPLACE is not supported. Reason: Cannot change column type INPLACE. Try ALGORITHM=COPY.

ALTER TABLE orders MODIFY COLUMN amount BIGINT NOT NULL, ALGORITHM=COPY, LOCK=NONE;
ERROR 1846 (0A000): LOCK=NONE is not supported. Reason: COPY algorithm requires a lock. Try LOCK=SHARED.
```

이 에러가 오히려 안전장치다. `ALGORITHM`을 적지 않으면 MySQL은 INSTANT를 먼저 쓰고, 안 되면 INPLACE, 그것도 안 되면 COPY로 넘어간다. 개발 PC의 작은 테이블에서는 COPY여도 눈치채지 못하고, 운영의 큰 테이블에서 몇십 분 동안 쓰기가 막힌다. 마이그레이션 파일에 `ALGORITHM=INSTANT`나 `ALGORITHM=INPLACE, LOCK=NONE`을 적어 두면, 원하는 방식으로 안 될 때 운영에 나가기 전에 에러로 알 수 있다.

`ALGORITHM`을 빼고 실행하면 MySQL 8.4가 작업마다 무엇을 고르는지 20만 행 테이블로 확인했다. `rows affected`가 행 수만큼 나오면 COPY로 전부 복사한 것이고, 0이면 INSTANT나 INPLACE다. INSTANT 중 컬럼 추가와 삭제는 아래 "INSTANT의 한계" 절에서 볼 행 버전(`TOTAL_ROW_VERSIONS`)을 하나씩 올린다.

| 작업 (ALGORITHM 생략) | MySQL 8.4가 고른 방식 | 근거 |
|---|---|---|
| 컬럼 추가 (NULL 허용, NOT NULL과 기본값, 중간 위치) | INSTANT | 0 rows affected, 0.00~0.01초, 행 버전이 1씩 올라감 |
| 컬럼 이름 변경 | INSTANT | 0 rows affected, 0.01초, 행 버전은 그대로 |
| 컬럼 삭제 | INSTANT | 0 rows affected, 0.00초, 행 버전이 1 올라감 |
| 기본값 바꾸기 (`ALTER COLUMN ... SET DEFAULT`) | INSTANT | 0 rows affected, 0.01초 |
| VARCHAR 늘리기, 길이를 적는 바이트 수가 그대로일 때 (utf8mb4 `VARCHAR(20)`에서 `VARCHAR(63)`까지) | INPLACE (메타데이터만) | 0 rows affected, 0.01~0.02초 |
| 세컨더리 인덱스 추가 | INPLACE | 0 rows affected, 0.14초 |
| NULL 허용에서 NOT NULL로 | INPLACE (테이블 재구성) | 0 rows affected, 0.26초, 행 버전이 0으로 돌아감 |
| 컬럼 타입 바꾸기 (`INT`에서 `BIGINT`로) | COPY | 200000 rows affected |
| VARCHAR를 255바이트 넘게 늘리기 (`VARCHAR(63)`에서 `VARCHAR(80)`으로) | COPY | 200000 rows affected, `ALGORITHM=INPLACE`를 주면 ERROR 1846 |

VARCHAR가 갈리는 까닭은 값의 길이를 적어 두는 바이트 수다. utf8mb4는 글자 하나에 최대 4바이트라 `VARCHAR(63)`은 252바이트로 길이를 1바이트에 적고, `VARCHAR(80)`은 320바이트라 2바이트가 필요하다. 이 바이트 수가 바뀌면 모든 행을 다시 써야 해서 COPY가 된다. 정리하면 "MySQL 기본 DDL은 테이블을 복사한다"는 MySQL 5.5까지의 이야기이고, MySQL 8.4에서는 작업에 따라 INSTANT, INPLACE, COPY가 갈린다.

INSTANT와 INPLACE도 공짜는 아니다. 프라이머리에서는 쓰기를 막지 않아도, 레플리카는 같은 ALTER를 받아 다시 실행하는 동안 그만큼 복제가 밀린다(12장). 큰 테이블을 바꿀 때는 [10장](/study/db-optimization/10-monitoring)의 복제 지연 지표를 함께 본다.

### INSTANT의 한계 (심화)

::: info 처음 읽는다면
이 절은 MySQL INSTANT DDL을 자주 쓰는 운영자에게 필요한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

- 버전: 컬럼 추가 INSTANT는 MySQL 8.0.12에 생겼고 처음에는 맨 끝에만 추가할 수 있었다. 8.0.29부터 아무 위치에나 추가하고 삭제까지 INSTANT로 된다. MySQL 8.4에서는 컬럼 추가와 삭제의 기본 방식이 INSTANT다.
- 안 되는 테이블: `ROW_FORMAT=COMPRESSED` 테이블, FULLTEXT 인덱스가 있는 테이블, 임시 테이블에는 INSTANT로 컬럼을 추가하거나 지울 수 없다.
- 횟수 제한: INSTANT로 컬럼을 추가하거나 지울 때마다 테이블의 행 버전(row version)이 하나씩 올라가고, 최대 64개까지다(MySQL 9.1.0부터는 255개).

횟수 제한을 실제로 확인했다. 작은 테이블에 INSTANT 컬럼 추가를 65번 반복하자 65번째에서 멈췄다.

```text
ERROR 4092 (HY000): Maximum row versions reached for table o05/rv_test. No more columns can be added or dropped instantly. Please use COPY/INPLACE.
```

```sql
SELECT NAME, TOTAL_ROW_VERSIONS FROM information_schema.INNODB_TABLES WHERE NAME = 'o05/rv_test';
```

| NAME | TOTAL_ROW_VERSIONS |
|---|---|
| o05/rv_test | 64 |

이때 `ALGORITHM`을 빼고 실행하면 MySQL이 테이블을 다시 만들며 컬럼을 추가하고, `TOTAL_ROW_VERSIONS`는 0으로 돌아간다. 큰 테이블이라면 이 재구성이 곧 긴 작업이므로, INSTANT 변경이 잦은 테이블은 이 숫자를 지켜보다가 한가한 시간에 미리 재구성해 둔다.

### 메타데이터 락 대기 줄: INSTANT도 서비스를 멈출 수 있다

INSTANT는 행을 건드리지 않으니 언제 실행해도 안전할까? 그렇지 않다. INSTANT도 구조 정보를 바꾸는 그 짧은 순간에는 테이블을 쓰는 다른 세션이 없어야 해서, 시작할 때 배타 메타데이터 락(`EXCLUSIVE`)을 잡는다. 문제는 그 락을 바로 잡지 못할 때다.

MySQL 8.4에서 세 세션으로 실험했다. 결과를 알아보기 쉽게 세션마다 이름과 시각을 찍는 SELECT를 앞뒤에 넣었다.

1. 세션 A: `BEGIN;` 후 `orders`를 한 번 읽고 10초 동안 커밋하지 않는다. 트랜잭션이 읽은 테이블의 메타데이터 락(`SHARED_READ`)은 커밋할 때까지 유지된다.
2. 세션 B: 1초 뒤 `ALTER TABLE orders ADD COLUMN memo3 INT NULL, ALGORITHM=INSTANT;`를 실행한다.
3. 세션 C: 또 1초 뒤 평범한 PK 조회 `SELECT id, amount FROM orders WHERE id = 2;`를 실행한다.

| 세션 | 한 일 | 시작 | 끝 | 기다린 시간 |
|---|---|---|---|---|
| A | 트랜잭션 안에서 읽고 10초 대기 | 08:20:23.496 | 08:20:33.505 (COMMIT) | 없음 |
| B | INSTANT로 컬럼 추가 | 08:20:24.444 | 08:20:33.531 | 약 9.1초 |
| C | id로 행 하나 조회 | 08:20:25.470 | 08:20:33.532 | 약 8.1초 |

행 하나를 읽는 C가 8초 넘게 걸렸다. 3초 시점의 세션 목록과 메타데이터 락이다.

| ID | TIME | STATE | INFO |
|---|---|---|---|
| 225 | 3 | User sleep | `DO SLEEP(10)` |
| 237 | 2 | Waiting for table metadata lock | `ALTER TABLE orders ADD COLUMN memo3 INT NULL, ALGORITHM=INSTANT` |
| 238 | 1 | Waiting for table metadata lock | `SELECT 'C read', id, amount FROM orders WHERE id = 2` |

| OBJECT_NAME | LOCK_TYPE | LOCK_DURATION | LOCK_STATUS | 누구의 락 |
|---|---|---|---|---|
| orders | SHARED_READ | TRANSACTION | GRANTED | A |
| orders | SHARED_UPGRADABLE | TRANSACTION | GRANTED | B |
| orders | EXCLUSIVE | TRANSACTION | PENDING | B |
| orders | SHARED_READ | TRANSACTION | PENDING | C |

![긴 트랜잭션 A 뒤에서 ALTER를 실행한 세션 B가 배타 메타데이터 락을 기다리고, 그 뒤의 SELECT와 INSERT까지 줄을 서는 모습](/images/study-db-optimization/09-mdl-queue-light.png)
![긴 트랜잭션 A 뒤에서 ALTER를 실행한 세션 B가 배타 메타데이터 락을 기다리고, 그 뒤의 SELECT와 INSERT까지 줄을 서는 모습](/images/study-db-optimization/09-mdl-queue-dark.png)

C의 `SHARED_READ`는 A의 `SHARED_READ`와 충돌하지 않는다. 그런데도 기다린 까닭은, MySQL이 먼저 와서 기다리는 배타 락 요청(B)을 굶기지 않으려고 그 뒤에 온 요청을 B 뒤에 세우기 때문이다. 결과적으로 A가 끝나야 B가 지나가고, B가 끝나야 C가 지나간다. 운영에서 이 줄이 생기면 몇 초 만에 모든 요청이 쌓이고 커넥션 풀이 바닥난다. "INSTANT ALTER 하나로 서비스가 멈췄다"는 사고는 대부분 이렇게 생긴다.

막는 방법은 ALTER가 오래 기다리지 않게 하는 것이다. MySQL의 `lock_wait_timeout` 기본값은 31536000초(1년)라서, 그대로 두면 ALTER는 1년 동안 기다릴 수 있다. 같은 실험을 ALTER 세션에서만 3초로 줄여 다시 했다.

```sql
SET SESSION lock_wait_timeout = 3;
ALTER TABLE orders ADD COLUMN memo4 INT NULL, ALGORITHM=INSTANT;
```

| 세션 | 시작 | 끝 | 결과 |
|---|---|---|---|
| B (lock_wait_timeout = 3) | 08:20:41.237 | 약 08:20:44.24 | `ERROR 1205 (HY000): Lock wait timeout exceeded; try restarting transaction` |
| C | 08:20:42.313 | 08:20:44.247 | 1.93초 만에 성공 |

B가 3초 만에 포기하자 C가 바로 지나갔다. ALTER는 나중에 다시 시도하면 된다. 정리하면 운영 DB의 ALTER는 다음 순서로 한다.

1. 오래 열린 트랜잭션이 있는지 먼저 본다.

   ```sql
   SELECT trx_id, trx_started, TIMESTAMPDIFF(SECOND, trx_started, NOW()) AS running_sec, trx_mysql_thread_id
   FROM information_schema.INNODB_TRX
   ORDER BY trx_started
   LIMIT 5;
   ```

2. ALTER 세션에 `lock_wait_timeout`을 몇 초로 건다. 실패하면 잠시 뒤 다시 시도한다.
3. 트래픽이 적은 시간을 고른다.

pt-online-schema-change와 gh-ost도 같은 이유로 락 대기 시간을 짧게 둔다. pt-osc는 자기 세션에 `lock_wait_timeout=60`, `innodb_lock_wait_timeout=1`을 걸고, gh-ost는 마지막 교체(컷오버) 때 락을 잡고 기다리는 시간이 기본 3초다(4절).

### PostgreSQL에서는

PostgreSQL 18 컨테이너의 50만 행 테이블로 같은 종류의 변경을 해 봤다.

| 작업 | 걸린 시간 | 이유 |
|---|---|---|
| `ADD COLUMN memo TEXT NULL` | 0.5ms | 카탈로그만 바꾼다 |
| `ADD COLUMN channel text NOT NULL DEFAULT 'web'` | 0.4ms | PostgreSQL 11 이상은 상수 기본값을 카탈로그에 적어 두고 행은 그대로 둔다 |
| `ADD COLUMN token text NOT NULL DEFAULT md5(random()::text)` | 1061ms | 행마다 값이 달라 테이블 전체를 다시 쓴다 |
| `ALTER COLUMN memo SET NOT NULL` | NULL이 있으면 에러 | 모든 행을 검사한다(`column "memo" of relation "orders" contains null values`) |
| `CREATE INDEX CONCURRENTLY` | 쓰기를 막지 않는다 | 대신 트랜잭션 블록 안에서는 실행할 수 없다 |

락 대기 줄도 똑같이 생긴다. 세션 A가 `orders_b`를 읽는 트랜잭션을 연 채 8초를 기다리는 동안, 세션 B의 `ALTER TABLE orders_b ADD COLUMN ...`은 `AccessExclusiveLock`을 기다렸고(7.07초), 그 뒤에 온 세션 C의 평범한 `SELECT count(*)`도 `AccessShareLock`을 기다렸다(5.96초). B에 `SET lock_timeout = '3s'`를 걸자 3초 뒤 `ERROR: canceling statement due to lock timeout`으로 B가 빠지고 C는 1.54초 만에 끝났다. PostgreSQL에서는 `lock_timeout`이 MySQL의 `lock_wait_timeout` 역할을 한다.

## 4. 온라인 스키마 변경 도구: pt-online-schema-change와 gh-ost

이 절에서는 Online DDL로 안 되는 변경(컬럼 타입 변경처럼 COPY만 되는 작업)이나, 되더라도 레플리카가 오래 밀릴까 걱정될 때 쓰는 외부 도구를 본다. 이런 무중단 DDL(Zero-Downtime DDL) 도구의 기본 아이디어는 같다. 새 구조의 빈 테이블을 만들고, 원본 행을 조금씩 복사하고, 그동안 생긴 변경을 따라잡은 뒤, 마지막에 이름을 바꿔치기한다.

쉽게 말하면 이사다. 짐을 옮기는 동안에도 택배는 계속 옛집으로 온다. pt-osc는 옛집 현관에 사람을 세워 택배가 오는 즉시 새집에도 같은 물건을 보내고(트리거), gh-ost는 택배 회사의 배송 기록(binlog)을 받아 보며 따로 새집에 옮겨 둔다. 비유와 다른 점은 마지막 바꿔치기가 아주 짧은 순간에 한 번에 일어난다는 것이다.

### pt-online-schema-change (pt-osc)

Percona Toolkit의 pt-osc는 트리거 기반으로 동작한다. 트리거(trigger)는 테이블에 INSERT, UPDATE, DELETE가 일어날 때 DB가 자동으로 실행하는 SQL이다([데이터베이스 9장](/study/database/09-db-objects)).

동작 원리:
1. 새 구조의 임시 테이블(`_orders_new`)을 생성한다. 원본과 같은 구조의 빈 테이블을 만들고 ALTER를 먼저 적용한다.
2. 원본 테이블에 INSERT/UPDATE/DELETE 트리거를 설치하여 변경사항을 임시 테이블에 동기화한다. 트리거 이름은 `pt_osc_<DB>_<테이블>_ins`, `_upd`, `_del`이고, INSERT와 UPDATE는 새 테이블에 `REPLACE INTO`로, DELETE는 `DELETE IGNORE`로 따라 한다.
3. 원본 데이터를 청크 단위로 임시 테이블에 복사한다.
4. 복사 완료 후 원본 테이블과 임시 테이블을 RENAME으로 교체한다. `RENAME TABLE orders TO _orders_old, _orders_new TO orders`처럼 두 이름을 한 번에 바꾼다.
5. 트리거를 제거하고 구 테이블을 삭제한다. 옛 테이블을 지우는 것이 기본값이다(`--no-drop-old-table`로 남길 수 있다).

![pt-online-schema-change가 원본 테이블의 트리거로 새 테이블에 변경을 따라 쓰고, 청크 단위로 행을 복사한 뒤 RENAME으로 바꿔치기하는 과정](/images/study-db-optimization/09-pt-osc-light.png)
![pt-online-schema-change가 원본 테이블의 트리거로 새 테이블에 변경을 따라 쓰고, 청크 단위로 행을 복사한 뒤 RENAME으로 바꿔치기하는 과정](/images/study-db-optimization/09-pt-osc-dark.png)

```bash
pt-online-schema-change \
  --alter "ADD COLUMN memo TEXT" \
  --host=localhost \
  --user=root \
  --password=secret \
  --chunk-size=1000 \
  --max-load="Threads_running=50" \
  --critical-load="Threads_running=100" \
  --execute \
  D=mydb,t=orders
```

| 옵션 | 뜻 |
|---|---|
| `--alter "ADD COLUMN memo TEXT"` | 적용할 변경. `ALTER TABLE orders` 뒤에 오는 부분만 쓴다 |
| `--chunk-size=1000` | 한 번에 복사할 행 수. 기본도 1000이고, 직접 정하면 청크 크기를 자동으로 조절하는 기능이 꺼진다 |
| `--max-load="Threads_running=50"` | 청크마다 `SHOW GLOBAL STATUS`를 보고 기준을 넘으면 잠시 멈춘다. 기본은 `Threads_running=25` |
| `--critical-load="Threads_running=100"` | 기준을 넘으면 작업을 아예 중단한다. 기본은 `Threads_running=50` |
| `--execute` | 이 옵션이 있어야 실제로 바꾼다. 먼저 `--dry-run`으로 새 테이블 생성과 ALTER만 시험해 본다 |
| `D=mydb,t=orders` | 대상 DB와 테이블 |

`Threads_running`은 지금 실제로 일하고 있는 스레드 수다(10장). 이 값이 높다는 것은 DB가 바쁘다는 뜻이라, 도구가 스스로 속도를 늦춘다. 레플리카 지연이 `--max-lag`(기본 1초)를 넘어도 멈춘다.

| 장점 | 단점 |
|------|------|
| 오랜 검증, 광범위한 사용 사례 | 트리거 오버헤드로 쓰기 성능 저하 |
| MySQL 5.5 이상 모두 지원 | 트리거가 이미 존재하는 테이블은 사용 불가 |
| 상대적으로 설정이 간단 | RENAME 시 짧은 락 발생 |

표를 보충한다.

- 지원 버전: 공식 문서는 트리거를 지원하는 MySQL 5.0.2 이상이면 동작한다고 적는다.
- 트리거 오버헤드: 애플리케이션의 INSERT 하나가 새 테이블의 `REPLACE INTO` 하나를 같은 트랜잭션 안에서 끌고 다닌다. 쓰기가 많은 테이블일수록 부담이 크고, 복사를 잠시 멈춰도 트리거는 계속 돈다.
- 이미 있는 트리거: 기본으로는 거부한다. MySQL 5.7.2부터는 같은 이벤트에 트리거를 여러 개 걸 수 있어서, `--preserve-triggers`로 기존 트리거를 새 테이블에 옮기며 진행할 수 있다.
- 외래 키: 다른 테이블이 이 테이블을 외래 키로 참조하면 기본으로 거부하고, `--alter-foreign-keys-method`로 처리 방법을 정해야 진행한다.

### gh-ost (GitHub)

gh-ost는 트리거 없이 MySQL binlog 스트림을 직접 파싱하여 변경사항을 동기화한다. GitHub이 수억 건 테이블을 운영하면서 개발하고 검증한 도구다. 바이너리 로그(binlog)는 MySQL이 데이터 변경을 일어난 순서대로 적어 두는 로그로, 레플리카는 이것을 받아 같은 변경을 따라 한다([데이터베이스 22장](/study/database/22-connection-partition-replication)). ROW 형식 binlog에는 바뀐 행의 값이 그대로 적혀서, gh-ost가 읽고 그대로 옮길 수 있다.

동작 원리:
1. 임시 테이블(`_orders_gho`)을 생성한다. 고스트(ghost) 테이블이라고 부르고, 진행 상황과 하트비트(살아 있다는 신호)를 적는 변경 기록 테이블 `_orders_ghc`도 함께 만든다.
2. MySQL 레플리카에 연결하여 binlog를 스트리밍으로 읽는다. gh-ost가 레플리카인 척 접속해 binlog를 받는다. 고스트 테이블과 행 복사는 프라이머리에서 일어난다.
3. binlog에서 원본 테이블에 대한 변경 이벤트를 파싱하여 임시 테이블에 적용한다.
4. 원본 데이터를 청크 단위로 복사한다(기본 1000행).
5. 두 테이블이 동기화되면 RENAME으로 교체한다. 이 마지막 단계를 컷오버(cut-over)라고 한다. 원본 테이블을 잠깐 잠그고, 아직 적용하지 못한 binlog 이벤트를 마저 적용한 뒤, 원자적 RENAME으로 바꾼다. 원본은 `_orders_del`이라는 이름으로 남는다(`--ok-to-drop-table`을 주면 지운다).

![gh-ost가 레플리카처럼 binlog를 받아 프라이머리의 고스트 테이블에 변경을 적용하고, 청크 복사를 반복한 뒤 남은 이벤트를 소진하고 RENAME으로 교체하는 흐름](/images/study-db-optimization/09-gh-ost-light.png)
![gh-ost가 레플리카처럼 binlog를 받아 프라이머리의 고스트 테이블에 변경을 적용하고, 청크 복사를 반복한 뒤 남은 이벤트를 소진하고 RENAME으로 교체하는 흐름](/images/study-db-optimization/09-gh-ost-dark.png)

```bash
gh-ost \
  --user="root" \
  --password="secret" \
  --host=replica.db.internal \
  --database="mydb" \
  --table="orders" \
  --alter="ADD COLUMN memo TEXT" \
  --allow-on-master \
  --execute
```

- `--host=replica.db.internal`: 접속할 레플리카 주소다. gh-ost는 레플리카에서 프라이머리를 스스로 찾아간다.
- `--allow-on-master`: 레플리카 대신 프라이머리에 바로 붙어 binlog를 읽을 때 붙이는 승인 옵션이다. 레플리카에 붙는 이 예에서는 없어도 되고, `--host`에 프라이머리를 줄 때 필요하다.
- `--execute`: 이 옵션이 없으면 테이블 생성과 변경 가능 여부만 점검하고 데이터는 건드리지 않는다.

| 장점 | 단점 |
|------|------|
| 트리거 없음, 쓰기 부하 없음 | binlog ROW 포맷 필수 |
| 실행 중 일시 중지/재개 가능 | 설정 복잡도 높음 |
| 부하 기반 자동 속도 조절 | MySQL 5.7 이상 필요 |
| GitHub 프로덕션 검증 완료 | 레플리카 연결 필요 (또는 --allow-on-master) |

표를 보충한다.

- 쓰기 부하 없음: 애플리케이션 트랜잭션에 붙는 추가 쓰기가 없다는 뜻이다. gh-ost가 고스트 테이블에 쓰는 작업은 따로 일어나고, 멈추면(스로틀, throttle) 그 쓰기도 멈춰 프라이머리는 평소 부하로 돌아간다. 변경 기록 테이블의 하트비트 쓰기만 남는다.
- 일시 중지와 재개: 실행 중에 소켓으로 `throttle`(멈춤), `no-throttle`(재개) 명령을 보내거나, `--throttle-flag-file`로 정한 파일이 있는 동안 멈추게 할 수 있다. `--postpone-cut-over-flag-file`로 정한 파일이 있는 동안은 컷오버를 미뤄, 교체 시점을 사람이 고를 수 있다.
- 부하 기반 속도 조절: `--max-load`, `--critical-load`(pt-osc와 같은 형식), `--max-lag-millis`로 조절한다. 복제 지연은 gh-ost가 변경 기록 테이블에 넣은 하트비트가 레플리카에 도착하는 시간으로 잰다.
- MySQL 5.7 이상: 공식 문서는 "MySQL 5.7 이상이 필요하다"고 적는다.
- 제약: 외래 키가 있는 테이블은 지원하지 않는다. 트리거도 오래 지원하지 않았는데, 최근 버전은 `--include-triggers`로 원본의 트리거를 새 테이블에 만들어 준다.

실무에서는 쓰기가 많은 테이블, 부하 조절이 중요한 환경에서 gh-ost를 선호한다. 트리거가 이미 있는 테이블은 두 도구 모두 기본으로는 다루지 않으므로, pt-osc의 `--preserve-triggers`나 gh-ost의 `--include-triggers`가 내 버전에서 되는지 먼저 확인한다.

### 무엇을 고를까

1. Online DDL의 INSTANT나 `INPLACE, LOCK=NONE`으로 되면 그것부터 쓴다. 단, INPLACE는 레플리카가 그 시간만큼 밀리는 것을 감당할 수 있을 때다.
2. COPY만 되는 변경이거나 레플리카 지연을 조절해야 하면 도구를 쓴다. 쓰기가 많고 멈췄다 갈 수 있어야 하면 gh-ost, 외래 키가 얽혀 있거나 binlog를 ROW 형식으로 둘 수 없으면 pt-osc를 쓴다.
3. 두 도구 모두 테이블을 통째로 한 벌 더 만들므로 테이블 크기만큼 디스크가 더 필요하다. 시작 전에 여유 공간을 확인한다.

## 5. 컬럼 추가·삭제 안전 순서: expand-contract

이 절에서는 ALTER 자체가 순식간에 끝나도 애플리케이션이 깨지는 경우를 본다. 무중단 배포 환경에서 컬럼 추가/삭제는 반드시 단계를 나누어 진행해야 한다. 코드와 DB 스키마는 항상 한 단계씩 차이나도 정상 동작해야 한다.

### 왜 한 번에 바꾸면 안 되나: 롤링 배포

서버가 4대라면 롤링 배포는 1대씩 내리고 새 버전으로 올린다. 몇 분 동안은 옛 버전(v1)과 새 버전(v2)이 함께 요청을 받는다. 그리고 DB는 하나다. 블루그린 배포(새 버전 서버 묶음을 따로 띄워 두고 트래픽을 한 번에 넘기는 방식)도 문제가 생겨 옛 버전으로 되돌리는 순간에는 옛 코드가 새 스키마를 만난다.

- DB를 먼저 바꾸면 v1이 새 스키마를 만난다. 예를 들어 컬럼을 먼저 지우면 그 컬럼을 읽는 v1의 SELECT가 실패한다.
- 코드를 먼저 바꾸면 v2가 옛 스키마를 만난다. 예를 들어 컬럼을 추가하기 전에 v2를 배포하면 v2의 INSERT가 실패한다.

그래서 스키마는 언제나 지금 도는 두 버전 모두와 맞아야 한다.

### expand-contract 패턴

expand-contract(넓히고 좁히기)는 이 원칙을 순서로 만든 것이다. 병렬 변경(parallel change)이라고도 부른다.

![expand-contract의 세 단계. 넓히기에서는 추가만 하고, 옮기기에서는 새 코드 배포와 백필과 읽기 전환을 하고, 좁히기에서는 옛 컬럼을 지운다. 좁히기 전까지는 코드만 되돌리면 롤백이 끝난다](/images/study-db-optimization/09-expand-contract-light.png)
![expand-contract의 세 단계. 넓히기에서는 추가만 하고, 옮기기에서는 새 코드 배포와 백필과 읽기 전환을 하고, 좁히기에서는 옛 컬럼을 지운다. 좁히기 전까지는 코드만 되돌리면 롤백이 끝난다](/images/study-db-optimization/09-expand-contract-dark.png)

1. 넓히기(expand): 새 컬럼이나 테이블을 추가만 한다. 옛 코드가 모르는 컬럼이 생겨도 옛 코드는 그대로 돈다. 그래서 새 컬럼은 NULL을 허용하거나 기본값을 준다.
2. 옮기기(migrate): 새 컬럼에도 쓰는 코드를 배포하고, 기존 행을 채우고, 읽기를 새 컬럼으로 바꾼다.
3. 좁히기(contract): 아무도 쓰지 않게 된 옛 컬럼과 제약을 지우고, 필요하면 NOT NULL 같은 제약을 건다.

1~2단계에서는 스키마가 옛 코드와 새 코드를 모두 받아 주므로, 배포에 문제가 생기면 코드만 이전 버전으로 되돌리면 된다. 3단계는 데이터가 사라지는 단계라 마지막에, 충분히 확인한 뒤 한다.

### 컬럼 추가 순서

`orders`에 `memo` 컬럼을 추가하는 순서다. 배포와 DDL이 번갈아 나온다.

![컬럼 추가 안전 순서. NULL 허용 컬럼 추가, 새 코드 배포, 백필, NULL 행 확인, 필요하면 NOT NULL 추가. 아래에는 앱 v1과 v2가 도는 구간과 롤링 배포 구간을 함께 표시했다](/images/study-db-optimization/09-add-column-steps-light.png)
![컬럼 추가 안전 순서. NULL 허용 컬럼 추가, 새 코드 배포, 백필, NULL 행 확인, 필요하면 NOT NULL 추가. 아래에는 앱 v1과 v2가 도는 구간과 롤링 배포 구간을 함께 표시했다](/images/study-db-optimization/09-add-column-steps-dark.png)

#### 1단계: NULL 허용 컬럼 추가

```sql
ALTER TABLE orders ADD COLUMN memo TEXT NULL;
-- gh-ost 또는 pt-osc 사용 권장 (대형 테이블인 경우)
```

NULL을 허용하면 기존 행을 수정하지 않아도 되므로 즉시 완료된다. (MySQL InnoDB는 NULL 허용 컬럼 추가 시 fast path를 사용한다.) 여기서 말하는 빠른 길이 3절의 `ALGORITHM=INSTANT`이고, MySQL 8.0.12 이상에서 쓸 수 있다. 그래서 주석의 "gh-ost 또는 pt-osc 사용 권장"은 INSTANT를 못 쓰는 경우(8.0.12 미만, FULLTEXT 인덱스가 있는 테이블 등)에 해당한다. PostgreSQL도 카탈로그만 바꿔 바로 끝난다.

v1 코드는 `memo`를 모르므로 그대로 돈다. 다만 v1이 이때부터 넣는 새 행의 `memo`는 NULL이다.

#### 2단계: 새 컬럼에 쓰는 코드 배포

새 행을 만들거나 고칠 때 `memo`에도 값을 쓰는 v2를 배포한다. 아직 옛 행은 `memo`가 NULL이므로, 읽을 때는 NULL일 수 있다고 보고 처리한다(예: NULL이면 빈 문자열로 보여 준다). 롤링 배포가 끝나면 더는 NULL인 새 행이 생기지 않는다.

#### 3단계: 배치로 기존 행 채우기

```sql
-- 청크 단위 업데이트로 트랜잭션 부하 분산
UPDATE orders
SET memo = ''
WHERE id BETWEEN 1 AND 10000
  AND memo IS NULL;
-- 다음 청크로 반복
```

청크(chunk)는 한 번에 처리할 묶음이다. 기본 키(id) 범위로 1만 행씩 나눠 UPDATE하고 커밋한다(8절). `AND memo IS NULL`이 있어서 이미 값이 있는 행은 건드리지 않는다.

백필을 2단계 배포보다 먼저 하면 안 된다. 그 사이에 v1이 넣은 행이 NULL로 남기 때문이다. MySQL 8.4에서 이 상황을 그대로 만들어 봤다. 행 3개에 컬럼을 추가하고 백필한 뒤, v1처럼 `memo` 없이 행 하나를 더 넣었다.

```sql
ALTER TABLE orders_s ADD COLUMN memo TEXT NULL;
UPDATE orders_s SET memo = '' WHERE id BETWEEN 1 AND 10000 AND memo IS NULL;  -- 3 rows affected
INSERT INTO orders_s (amount, legacy_field) VALUES (400, 'd');                  -- v1이 넣은 행
SELECT id, amount, memo IS NULL AS memo_is_null FROM orders_s;
```

| id | amount | memo_is_null |
|---|---|---|
| 1 | 100 | 0 |
| 2 | 200 | 0 |
| 3 | 300 | 0 |
| 4 | 400 | 1 |

4번 행이 NULL로 남았다. 이 상태로 NOT NULL을 걸면 실패한다(아래 5단계). 그래서 백필은 v2 배포가 끝난 뒤에 하고, 끝나면 확인한다.

#### 4단계: NULL이 남았는지 확인

```sql
SELECT COUNT(*) FROM orders WHERE memo IS NULL;  -- 0이어야 다음 단계로 간다
```

#### 5단계: NOT NULL 제약 추가 (필요할 때만)

```sql
ALTER TABLE orders ALTER COLUMN memo SET NOT NULL;
-- 또는
ALTER TABLE orders MODIFY COLUMN memo TEXT NOT NULL DEFAULT '';
```

첫 줄은 PostgreSQL 문법, 둘째 줄은 MySQL 문법이다. 둘째 줄은 MySQL 8.4에서 그대로는 실패한다. MySQL은 TEXT 컬럼에 `''` 같은 리터럴 기본값을 허용하지 않아 `ERROR 1101 (42000): BLOB, TEXT, GEOMETRY or JSON column 'memo' can't have a default value`가 난다. MySQL 8.0.13부터는 기본값을 괄호로 감싼 식으로 쓰면 된다.

```sql
-- MySQL 8.0.13 이상: TEXT 기본값은 괄호로 감싼 식으로 쓴다
ALTER TABLE orders MODIFY COLUMN memo TEXT NOT NULL DEFAULT ('');
```

NULL인 행이 하나라도 남아 있으면 이 문장도 `ERROR 1138 (22004): Invalid use of NULL value`로 실패한다(위 4번 행). 남은 NULL을 채운 뒤 다시 실행하자 0.02초에 끝났다. PostgreSQL에서도 NULL이 남아 있으면 `column "memo" of relation "orders" contains null values`로 실패한다.

기본값이 정해진 컬럼이라면 처음부터 더 간단하게 갈 수 있다. 1단계에서 `ADD COLUMN channel VARCHAR(20) NOT NULL DEFAULT 'web'`처럼 기본값을 함께 주면 MySQL 8.4에서 INSTANT(0.00초)이고 PostgreSQL 11 이상에서도 바로 끝난다. v1이 컬럼을 빼고 INSERT해도 기본값이 들어가므로 백필과 NOT NULL 단계가 필요 없다.

### PostgreSQL에서 NOT NULL을 짧은 락으로 거는 법 (심화)

::: info 처음 읽는다면
이 절은 PostgreSQL의 큰 테이블에 NOT NULL을 걸 때 필요한 세부다. 처음에는 건너뛰고 다음 절로 가도 된다.
:::

`ALTER COLUMN ... SET NOT NULL`은 가장 강한 락(`ACCESS EXCLUSIVE`)을 잡은 채 모든 행을 검사한다. 수천만 행이면 그동안 읽기까지 막힌다. 검사를 약한 락으로 미리 해 두면 마지막 단계가 짧아진다. 20만 행 테이블에서 실행한 결과다.

```sql
ALTER TABLE nn_test ADD CONSTRAINT memo_not_null CHECK (memo IS NOT NULL) NOT VALID;  -- 0.5ms
ALTER TABLE nn_test VALIDATE CONSTRAINT memo_not_null;                                   -- 6.7ms
ALTER TABLE nn_test ALTER COLUMN memo SET NOT NULL;                                      -- 0.5ms
```

1. `NOT VALID`: 제약을 만들되 기존 행은 검사하지 않는다. 새로 들어오는 행만 검사한다.
2. `VALIDATE CONSTRAINT`: 기존 행을 검사한다. 이때는 `SHARE UPDATE EXCLUSIVE` 락이라 읽기와 쓰기가 계속된다.
3. `SET NOT NULL`: PostgreSQL 12부터는 검증이 끝난 CHECK 제약으로 NULL이 없음을 알 수 있으면 전체 검사를 건너뛴다. 그래서 0.5ms에 끝났다.

PostgreSQL 18에서는 `ALTER TABLE nn_test ADD CONSTRAINT memo_nn2 NOT NULL memo NOT VALID;`처럼 NOT NULL 제약 자체도 NOT VALID로 걸 수 있다(실행해 보니 `pg_constraint.convalidated`가 `f`로 들어갔다).

### 컬럼 삭제 순서

컬럼 삭제는 추가보다 더 신중하게 진행해야 한다. 코드가 해당 컬럼을 참조하는 상태에서 컬럼을 먼저 삭제하면 즉시 오류가 발생한다. 순서는 추가의 거꾸로다. 코드가 먼저, DDL이 나중이다.

![컬럼 삭제 안전 순서. 필요하면 NOT NULL을 풀고, 코드에서 참조를 지우고, 배포를 끝내고, 안정화 기간을 둔 뒤, 마지막에 DROP한다. 안정화 기간까지는 v1으로 되돌릴 수 있다](/images/study-db-optimization/09-drop-column-steps-light.png)
![컬럼 삭제 안전 순서. 필요하면 NOT NULL을 풀고, 코드에서 참조를 지우고, 배포를 끝내고, 안정화 기간을 둔 뒤, 마지막에 DROP한다. 안정화 기간까지는 v1으로 되돌릴 수 있다](/images/study-db-optimization/09-drop-column-steps-dark.png)

1. (필요하면 먼저) 지울 컬럼이 `NOT NULL`이고 기본값이 없다면, NULL을 허용하거나 기본값을 준다. 그러지 않으면 컬럼을 모르는 새 코드의 INSERT가 실패한다. MySQL 8.4에서 `legacy_field VARCHAR(10) NOT NULL` 컬럼을 빼고 INSERT하자 `ERROR 1364 (HY000): Field 'legacy_field' doesn't have a default value`가 났다.
2. 코드에서 컬럼 참조 제거: SELECT, INSERT, UPDATE에서 지운다. JPA(Hibernate)는 엔티티에 있는 필드를 모두 INSERT 문에 넣으므로, 엔티티에서 필드를 지우는 것까지가 이 단계다.
3. 코드 배포 완료: 롤링 배포를 끝내고 모니터링한다.
4. 충분한 안정화 기간: 최소 1~2 스프린트를 둔다. 이 기간에는 문제가 생겨도 v1으로 되돌릴 수 있다(컬럼이 아직 있다).
5. 컬럼 DROP: `ALTER TABLE DROP COLUMN`으로 지운다.

```sql
-- 4단계: 컬럼 삭제
ALTER TABLE orders DROP COLUMN legacy_field;
```

코드 블록의 "4단계"는 위 목록의 5번(마지막 단계)이다. MySQL 8.0.29 이상에서는 DROP COLUMN도 INSTANT라 바로 끝난다. PostgreSQL의 DROP COLUMN은 컬럼을 카탈로그에서 숨기기만 해서 빠르고, 디스크 공간은 나중에 테이블을 다시 쓸 때 돌아온다. 운영 DB에서는 Hibernate가 스키마를 마음대로 바꾸지 않도록 `spring.jpa.hibernate.ddl-auto`를 `validate`나 `none`으로 둔다.

### 컬럼 이름 바꾸기: 다섯 단계

면접에서 자주 나오는 응용이다. `users.name`을 `full_name`으로 바꾸고 싶다고 하자. `ALTER TABLE users RENAME COLUMN name TO full_name`은 MySQL 8.4에서 INSTANT라 0.01초에 끝난다. 하지만 그 순간 `name`으로 조회하는 서버는 모두 이렇게 실패한다.

```text
ERROR 1054 (42S22): Unknown column 'coupon_id' in 'field list'
```

(실험에서는 `coupon_id`를 `coupon_no`로 바꾼 직후 옛 이름으로 조회했다.) 롤링 배포 중에는 옛 이름을 쓰는 서버가 남아 있으므로, 이름 바꾸기도 추가와 삭제로 나눠 expand-contract로 처리한다.

![컬럼 이름을 name에서 full_name으로 바꾸는 다섯 단계. 단계마다 두 컬럼의 상태와 앱이 읽고 쓰는 곳이 어떻게 바뀌는지 표로 보였다](/images/study-db-optimization/09-rename-column-light.png)
![컬럼 이름을 name에서 full_name으로 바꾸는 다섯 단계. 단계마다 두 컬럼의 상태와 앱이 읽고 쓰는 곳이 어떻게 바뀌는지 표로 보였다](/images/study-db-optimization/09-rename-column-dark.png)

1. 새 컬럼 추가(DDL): `full_name`을 NULL 허용으로 추가한다.
2. 이중 쓰기 배포: 쓰기는 `name`과 `full_name`에 함께 하고, 읽기는 아직 `name`에서 한다.
3. 백필: 옛 행의 `name`을 `full_name`으로 복사한다.
4. 읽기 전환 배포: 읽기를 `full_name`으로 바꾼다. 쓰기는 여전히 둘 다 한다. 그래야 이 배포를 되돌려도 3단계 상태(읽기는 `name`)가 그대로 맞는다.
5. 옛 컬럼 정리: `name` 쓰기를 멈추는 배포를 하고, 안정화 뒤 `name`을 지운다. `name`이 NOT NULL이면 쓰기를 멈추기 전에 NULL 허용으로 바꾼다(삭제 순서 1번과 같은 이유).

MySQL 8.4에서 실행한 SQL이다.

```sql
-- 1단계: 새 컬럼 추가 (넓히기)
ALTER TABLE users_rn ADD COLUMN full_name VARCHAR(100) NULL, ALGORITHM=INSTANT;

-- 3단계: 기존 행 복사 (백필, id 범위로 나눠 반복)
UPDATE users_rn SET full_name = name
WHERE id BETWEEN 1 AND 10000 AND full_name IS NULL;

-- 5단계: 옛 컬럼 쓰기를 멈추기 전에 NULL 허용으로, 안정화 뒤 삭제 (좁히기)
ALTER TABLE users_rn MODIFY COLUMN name VARCHAR(100) NULL;
ALTER TABLE users_rn DROP COLUMN name, ALGORITHM=INSTANT;
```

`name`이 원래 NOT NULL이었으므로, `MODIFY`로 NULL을 허용한 뒤에야 `full_name`만 쓰는 새 코드의 INSERT(`INSERT INTO users_rn (id, full_name) VALUES (5, 'jung')`)가 성공했다. 마지막 DROP은 0.01초에 끝났다.

두 가지 다른 길도 있다. 이중 쓰기를 애플리케이션 대신 DB 트리거로 할 수 있지만, 트리거는 코드에서 보이지 않아 잊히기 쉽다. 그리고 코드에서 부르는 이름만 바꾸고 싶은 것이라면, JPA의 `@Column(name = "name")`처럼 매핑으로 필드 이름만 바꾸고 DB 컬럼은 그대로 두는 것이 가장 싸다.

## 6. 롤백 전략

이 절에서는 마이그레이션을 되돌려야 할 때를 본다. 결론부터 말하면 운영에서는 "되감기"보다 "앞으로 고치기"가 기본이고, 되감기가 필요 없게 5절의 순서로 바꾸는 것이 가장 좋은 롤백 전략이다.

Flyway 오픈소스는 자동 롤백을 지원하지 않는다. 롤백 스크립트를 별도로 준비해야 한다. 이때 파일을 어디에 두는지가 중요하다. 다음처럼 마이그레이션 폴더에 같이 두면 안 된다.

```
db/migration/
  V10__add_memo_column.sql         -- 정방향 마이그레이션
  V10__add_memo_column.undo.sql    -- 수동 롤백 스크립트 (관리용)
```

Flyway는 `V10__add_memo_column.undo.sql`도 `V`로 시작하고 `.sql`로 끝나는 버전 10 마이그레이션으로 읽는다. 실제로 두 파일을 같은 폴더에 두고 실행하자 바로 멈췄다.

```text
ERROR: Found more than one migration with version 10
Offenders:
-> /flyway/sql/V10__add_memo_column.sql (SQL)
-> /flyway/sql/V10__add_memo_column.undo.sql (SQL)
```

수동 롤백 스크립트는 Flyway가 읽지 않는 폴더에 둔다. 폴더를 옮기자 V10이 정상 적용되었다.

```
src/main/resources/db/
  migration/
    V10__add_memo_column.sql         -- Flyway가 실행한다
  rollback/
    V10__add_memo_column.undo.sql    -- 필요할 때 사람이 손으로 실행한다
```

롤백 스크립트 예시:

```sql
-- V10__add_memo_column.undo.sql (Flyway Teams 또는 수동 실행)
ALTER TABLE orders DROP COLUMN memo;
```

Flyway Teams 이상이라면 이 파일 이름을 `U10__add_memo_column.sql`로 지어 `flyway undo`로 실행한다. 오픈소스판에서 `U` 파일을 migration 폴더에 두면 "이름 규칙에 맞지 않는 파일"로 보고 실행하지 않는다(2절과 같은 안내가 나온다).

롤백이 불가능한 마이그레이션도 있다. 컬럼 삭제, 테이블 삭제, 데이터 타입 축소 등은 데이터 손실이 발생하므로 실행 전 백업이 필수다. 위 롤백 스크립트도 `memo`에 쌓인 값을 함께 지운다는 점을 기억한다.

그래서 실무의 기본 전략은 다음과 같다.

1. 앞으로 고치기(roll forward): 문제가 된 V10을 되감지 않고, 고치는 V11을 새로 쓴다. 이력이 그대로 남고 모든 DB가 같은 길을 간다.
2. 코드만 되돌리기: 5절의 넓히기 단계에서 멈춘 상태라면 새 컬럼은 옛 코드에 해가 없다. 애플리케이션만 이전 버전으로 되돌리고 스키마는 둔다.
3. 백업에서 복구: 데이터가 사라지는 좁히기 단계에서 문제가 생겼을 때의 마지막 수단이다.

DBMS에 따라 "실패한 마이그레이션"의 뒷모습이 다르다. 트랜잭션 안에서 행을 넣고 컬럼을 추가한 뒤 ROLLBACK을 해 봤다.

```sql
BEGIN;
INSERT INTO tx_ddl VALUES (1, 1);
ALTER TABLE tx_ddl ADD COLUMN memo VARCHAR(10) NULL;
ROLLBACK;
```

| DBMS | ROLLBACK 뒤 남은 것 | 이유 |
|---|---|---|
| MySQL 8.4 | INSERT한 행과 `memo` 컬럼이 모두 남았다 | DDL을 실행하면 그 전까지의 작업이 암묵적으로 커밋되고, DDL 자체도 되돌릴 수 없다 |
| PostgreSQL 18 | 행도 컬럼도 없다 (0행, 컬럼 `id`, `v`만) | DDL도 트랜잭션의 일부라 함께 취소된다 |

트랜잭션과 커밋, 롤백은 [데이터베이스 18장](/study/database/18-transaction-acid)에서 다룬다. 이 차이 때문에 MySQL에서는 파일 하나에 DDL을 여러 개 넣으면 위험하다. MySQL에서 DDL 세 개 중 세 번째가 실패하는 파일(같은 컬럼을 두 번 추가)을 Flyway로 실행했다.

1. 실행 결과: `Migration of schema ... failed! Please restore backups and roll back database and code!`, 원인은 `Duplicate column name 'email'`(1060).
2. DB 상태: 앞의 두 문장(테이블 생성, `email` 추가)은 그대로 남았다. 이력 테이블에는 이 버전이 `success = 0`으로 기록되었다.
3. 다시 `migrate`: `Detected failed migration to version 2 ... Please remove any half-completed changes then run repair to fix the schema history.`로 거부한다.
4. `flyway repair`: 실패 기록을 지우지만 `Manual cleanup of the remaining effects of the failed migration may still be required.`라고 알린다. DB에 남은 테이블은 그대로다.
5. 파일을 고쳐 다시 실행: 남아 있던 테이블 때문에 `Table 'fw_users' already exists`로 또 실패했다.

결국 사람이 반쯤 적용된 변경을 직접 치워야 한다. MySQL에서는 파일 하나에 DDL 하나를 두면 이런 반쪽 상태가 생기지 않는다. PostgreSQL에서는 같은 실패가 파일 전체의 롤백으로 끝난다.

## 7. 마이그레이션 테스트

이 절에서는 운영에 내보내기 전에 무엇을 확인하는지 본다. 프로덕션에 바로 적용하지 않는다. 반드시 스테이징 환경에서 먼저 검증한다.

```bash
# 스테이징 DB에서 실행 시간 측정
time gh-ost \
  --host=staging.db.internal \
  --table="orders" \
  --alter="ADD COLUMN memo TEXT" \
  --execute
# 예상 실행 시간 파악 후 프로덕션 적용
```

`time`은 뒤의 명령이 끝날 때까지 걸린 시간을 재는 셸 명령이다. 스테이징 데이터가 운영보다 훨씬 작으면 이 숫자는 의미가 없으니, 데이터 양을 비슷하게 맞춘다.

검증 항목:
- 실행 시간 측정 (데이터 볼륨이 비슷한 스테이징 환경 필수)
- 마이그레이션 전후 Row 수 비교
- 애플리케이션 동작 검증 (통합 테스트)
- 롤백 스크립트 실행 가능 여부 확인

여기에 몇 가지를 더한다.

- 빈 DB에서 처음부터 끝까지: CI에서 Testcontainers(테스트할 때 실제 DB를 Docker 컨테이너로 띄우는 라이브러리)로 운영과 같은 버전의 MySQL이나 PostgreSQL을 띄우고 모든 마이그레이션을 실행한다. H2 같은 내장 DB는 `ALGORITHM=INSTANT`나 `CONCURRENTLY` 같은 DB 고유 문법을 그대로 검증하지 못한다.
- 이름과 체크섬 검사: `validate-migration-naming`을 켜고, CI에서 `flyway validate`나 `flyway info`로 이름 규칙 위반, 체크섬 불일치, 버전 엇갈림을 미리 잡는다(2절).
- 락 확인: 스테이징에서 실행하는 동안 `SHOW PROCESSLIST`에 `Waiting for table metadata lock`이 쌓이는지 본다(3절).
- 복제 지연 확인: 스테이징에도 레플리카가 있다면 실행 중 복제 지연을 본다([10장](/study/db-optimization/10-monitoring)).
- 운영에서 실행할 때: 오래 열린 트랜잭션을 확인하고, `lock_wait_timeout`(MySQL)이나 `lock_timeout`(PostgreSQL)을 짧게 걸고, 모니터링 화면을 띄워 둔 채 실행한다.

## 8. 큰 테이블 배치 업데이트 시 트랜잭션 분할

이 절에서는 5절의 백필처럼 많은 행을 고치는 작업을 안전하게 하는 법을 본다. 수백만 건 UPDATE를 하나의 트랜잭션으로 실행하면 언두 로그가 폭발적으로 증가하고 락 범위가 넓어진다.

- 언두 로그: 트랜잭션이 바꾸기 전의 값을 적어 두는 기록이다. ROLLBACK할 때와 다른 트랜잭션이 옛 값을 읽을 때(MVCC) 쓴다([데이터베이스 20장](/study/database/20-lock-mvcc)). 수백만 행을 한 트랜잭션에서 바꾸면 커밋할 때까지 수백만 행의 옛 값을 들고 있어야 한다. PostgreSQL은 언두 로그 대신 옛 행 버전을 테이블에 남기는데, 이 옛 버전(Dead Tuple)도 트랜잭션이 끝나야 정리할 수 있다([11장](/study/db-optimization/11-postgresql)).
- 락: UPDATE한 행에는 배타 락이 걸리고 커밋할 때 풀린다. 그동안 같은 행을 고치려는 요청(예: 그 주문의 상태 변경)은 모두 기다린다.
- 실패와 복제: 거의 다 하고 실패하면 전부 롤백되고, 롤백 자체도 오래 걸린다. 레플리카는 커밋된 큰 트랜잭션을 한꺼번에 받아 적용하느라 그만큼 뒤처진다.

![대량 UPDATE를 한 트랜잭션으로 하면 다른 요청이 커밋까지 기다리고, 청크마다 커밋하면 다른 요청이 청크 사이에 지나가는 모습](/images/study-db-optimization/09-batch-chunks-light.png)
![대량 UPDATE를 한 트랜잭션으로 하면 다른 요청이 커밋까지 기다리고, 청크마다 커밋하면 다른 요청이 청크 사이에 지나가는 모습](/images/study-db-optimization/09-batch-chunks-dark.png)

```sql
-- 잘못된 방식: 단일 트랜잭션으로 전체 업데이트
UPDATE orders SET status = 'archived' WHERE created_at < '2020-01-01';
-- 수백만 건이면 수 분간 락 유지, 언두 로그 폭증

-- 올바른 방식: 청크 단위 분할
DO $$
DECLARE
  batch_size INT := 5000;
  offset_val INT := 0;
  affected   INT;
BEGIN
  LOOP
    UPDATE orders
    SET status = 'archived'
    WHERE id IN (
      SELECT id FROM orders
      WHERE created_at < '2020-01-01'
        AND status != 'archived'
      LIMIT batch_size
    );
    GET DIAGNOSTICS affected = ROW_COUNT;
    EXIT WHEN affected = 0;
    PERFORM pg_sleep(0.1);  -- I/O 부하 조절
  END LOOP;
END $$;
```

아래쪽은 PostgreSQL의 DO 블록(이름 없는 PL/pgSQL 코드를 바로 실행하는 문법)이다. 줄 단위로 읽으면 이렇다.

- `DECLARE`: 변수를 만든다. `batch_size`는 한 번에 바꿀 행 수, `affected`는 방금 바꾼 행 수를 담는다. `offset_val`은 선언만 되고 쓰이지 않는다.
- `UPDATE ... WHERE id IN (SELECT id ... LIMIT batch_size)`: 아직 `archived`가 아닌 옛 주문 중 5,000개의 id를 골라 그 행만 바꾼다.
- `GET DIAGNOSTICS affected = ROW_COUNT`: 방금 UPDATE가 바꾼 행 수를 받는다.
- `EXIT WHEN affected = 0`: 바꿀 행이 없으면 반복을 끝낸다.
- `PERFORM pg_sleep(0.1)`: 0.1초 쉬어 디스크와 레플리카가 따라올 틈을 준다.

PostgreSQL 18에서 원문 그대로 실행하자 옛 주문 262,799행을 9.43초에 모두 바꿨다. 그런데 주석의 "올바른 방식"은 반만 맞다. 문장을 5,000행씩 나누기는 했지만, DO 블록 전체가 트랜잭션 하나라서 락과 옛 행 버전은 끝까지 쌓인다. 반복마다 트랜잭션 ID를 찍어 확인했다(2만 행 중 옛 주문 5,135행을 1,500행씩 처리).

```text
NOTICE:  no-commit: affected=1500, xid=1224
NOTICE:  no-commit: affected=1500, xid=1224
NOTICE:  no-commit: affected=1500, xid=1224
NOTICE:  no-commit: affected=635, xid=1224
NOTICE:  no-commit: affected=0, xid=1224
```

다섯 번 모두 같은 트랜잭션(1224)이다. 반복 안에 `COMMIT`을 넣으면 반복마다 새 트랜잭션이 된다(PostgreSQL 11 이상).

```text
NOTICE:  commit: affected=1500, xid=1226
NOTICE:  commit: affected=1500, xid=1227
NOTICE:  commit: affected=1500, xid=1228
NOTICE:  commit: affected=635, xid=1229
NOTICE:  commit: affected=0, xid=1230
```

실제로 트랜잭션을 나누는 블록은 다음과 같다. 20만 행 중 옛 주문 131,399행을 3.71초에 처리했다.

```sql
-- PostgreSQL 11 이상: 반복마다 COMMIT해서 트랜잭션을 실제로 나눈다
DO $$
DECLARE
  batch_size INT := 5000;
  affected   INT;
BEGIN
  LOOP
    UPDATE orders
    SET status = 'archived'
    WHERE id IN (
      SELECT id FROM orders
      WHERE created_at < '2020-01-01'
        AND status != 'archived'
      LIMIT batch_size
    );
    GET DIAGNOSTICS affected = ROW_COUNT;
    EXIT WHEN affected = 0;
    COMMIT;                 -- 여기서 한 묶음을 확정한다
    PERFORM pg_sleep(0.1);  -- I/O 부하 조절
  END LOOP;
END $$;
```

DO 블록 안의 `COMMIT`은 DO가 자기 트랜잭션에서 돌 때만 쓸 수 있다. `BEGIN;` 안에서 실행하면 `ERROR: invalid transaction termination`이 난다. Flyway는 마이그레이션을 트랜잭션 안에서 실행하므로, 이런 대량 백필은 마이그레이션 파일보다 별도 배치 작업으로 돌리는 편이 낫다.

MySQL은 같은 모양의 쿼리를 받지 않는다. `IN (SELECT ... LIMIT ...)`을 쓰면 `ERROR 1235 (42000): This version of MySQL doesn't yet support 'LIMIT & IN/ALL/ANY/SOME subquery'`가 난다. 대신 UPDATE에 바로 `LIMIT`를 붙인다. 자동 커밋 상태에서는 문장 하나가 트랜잭션 하나이고, 한 번에 5,000행이 0.07~0.09초에 바뀌었다.

```sql
UPDATE orders SET status = 'archived'
WHERE created_at < '2020-01-01' AND status != 'archived'
ORDER BY id LIMIT 5000;   -- 영향받은 행이 0이 될 때까지 반복한다
```

반복을 DB 안에서 하려면 프로시저로 감싼다. MySQL 8.4에서 30만 행 중 옛 주문 175,199행을 11.22초에 처리했다.

```sql
DELIMITER //
CREATE PROCEDURE archive_old_orders()
BEGIN
  DECLARE affected INT DEFAULT 1;
  WHILE affected > 0 DO
    UPDATE orders SET status = 'archived'
    WHERE created_at < '2020-01-01' AND status != 'archived'
    ORDER BY id LIMIT 5000;
    SET affected = ROW_COUNT();
    COMMIT;
    DO SLEEP(0.1);
  END WHILE;
END //
DELIMITER ;
CALL archive_old_orders();
```

애플리케이션 코드에서 반복한다면 반복 전체를 `@Transactional` 하나로 감싸지 않는다. 감싸면 다시 트랜잭션 하나가 된다.

청크 크기는 5,000~10,000 건이 일반적이다. 너무 작으면 오버헤드가, 너무 크면 락 경합이 증가한다. 테이블이 아주 크면 "아직 안 바뀐 행"을 매번 처음부터 찾는 대신, 5절의 백필처럼 기본 키 범위(`WHERE id BETWEEN ? AND ?`)로 차례로 나누는 편이 반복할수록 느려지지 않는다. 오래된 데이터를 옮기거나 지우는 일은 [5장 Soft Delete와 아카이빙](/study/db-optimization/05-soft-delete)과 [데이터베이스 17장 쿼리 튜닝](/study/database/17-query-tuning)에서 이어서 다룬다.

::: tip 핵심 정리
- 마이그레이션은 데이터 이전이 아니라 스키마 변경 이력 관리다. Flyway는 SQL 파일과 이력 테이블로 단순하게, Liquibase는 changeset과 rollback 정의로 관리한다.
- Flyway 파일 이름은 `V`, `R`, `U` 접두사와 `__` 구분자를 지킨다. 밑줄 하나면 에러 없이 건너뛰므로 `validate-migration-naming`을 켠다.
- 큰 테이블 ALTER는 ALGORITHM(INSTANT, INPLACE, COPY)을 적어 방식을 고정하고, `lock_wait_timeout`을 짧게 걸어 메타데이터 락 대기 줄을 막는다. COPY만 되면 pt-osc(트리거 방식)나 gh-ost(binlog 방식)를 쓴다.
- 컬럼 추가, 삭제, 이름 변경은 expand-contract로 나눈다. 추가는 DDL → 새 코드 배포 → 백필 → NOT NULL 순서, 삭제는 코드 먼저, DDL은 마지막이다.
- 롤백은 되감기보다 앞으로 고치기가 기본이다. MySQL은 DDL이 암묵적으로 커밋되므로 파일 하나에 DDL 하나를 둔다.
- 대량 UPDATE는 청크로 나누되 청크마다 커밋한다. 나눠서 실행해도 한 트랜잭션이면 소용없다.
:::

## 다음 챕터

- 다음: [10장 모니터링 지표: 무엇을 보고 언제 알릴까](/study/db-optimization/10-monitoring)
