---
title: "참고 자료"
description: "데이터베이스 스터디의 본문이 근거로 든 공식 문서와 논문, 사고 보고 가운데 다시 찾아 읽을 만한 것을 골라, 무엇이 담겼고 어느 장에서 썼는지 적었다."
date: 2026-12-28
tags: [데이터베이스, 참고 자료]
prev: /study/database/appendix-glossary
next: false
---

# 참고 자료

본문이 문장에 건 바깥 링크는 400개가 넘는다. 그 가운데 다시 찾아 읽을 만한 것을 66개 골라 갈래로 나눴다. 줄마다 무엇이 담겼는지 적고, 괄호에 그 이야기가 나오는 장의 번호를 붙였다. 링크는 2026년 12월 28일에 확인했다.

자료는 거의 영어로 되어 있다. 처음부터 다 읽을 필요는 없다. 본문을 읽다가 더 알고 싶은 자리가 생겼을 때, 그 장의 번호가 붙은 것부터 펴 보면 된다.

::: details 이 쪽의 차례
[[toc]]
:::

## 1. 매뉴얼과 판

무엇이 정말 되는지 알고 싶을 때 가장 먼저 펴는 곳이다. 같은 기능도 판마다 다르니, 주소에 적힌 판이 내가 쓰는 것과 같은지부터 본다.

- [MySQL 8.4 매뉴얼](https://dev.mysql.com/doc/refman/8.4/en/): 이 스터디가 가장 자주 기댄 문서다. 문법과 설정, InnoDB의 속사정까지 한곳에 있다. (여러 장)
- [PostgreSQL 18 문서](https://www.postgresql.org/docs/18/): 설명이 차분해서 처음부터 읽어도 좋다. 데이터베이스 하나를 책처럼 배우고 싶을 때 권한다. (여러 장)
- [MySQL의 판과 LTS](https://dev.mysql.com/doc/refman/26.10/en/mysql-releases.html): 판의 번호를 매기는 법과, 오래 돌봐 주는 판이 어느 것인지 알려 준다. (2장)
- [PostgreSQL의 판 정책](https://www.postgresql.org/support/versioning/): 큰 판 하나를 다섯 해 동안 돌봐 준다는 약속과, 판마다 끝나는 날짜가 있다. (2장)
- [PostgreSQL 19의 바뀐 점](https://www.postgresql.org/docs/release/19.0/): 새 판에서 무엇이 달라졌는지 적은 목록이다. 판을 올리기 전에 옮길 때 주의할 점(Migration)부터 읽는다. (21, 42, 49장)
- [SQLite가 맞는 곳](https://www.sqlite.org/whentouse.html): 서버 없이 쓰는 데이터베이스가 어디에 맞고 어디에 맞지 않는지 만든 사람들이 솔직하게 적었다. (2장)
- [DB-Engines 순위](https://db-engines.com/en/ranking): 사람들의 관심이 어느 제품에 몰리는지 달마다 점수로 매긴다. 설치된 수를 센 것은 아니다. (3장)
- [Stack Overflow 개발자 조사 2026](https://survey.stackoverflow.co/2026/technology/data): 개발자들이 어떤 데이터베이스를 쓰고 있는지 물은 결과다. (3장)

## 2. 관계형 모델과 설계

테이블을 왜 그렇게 나누는지 더 깊이 알고 싶을 때 읽는다. 앞의 셋은 오래된 글이지만 지금 쓰는 말이 거기서 나왔다.

- [코드의 1970년 논문](https://doi.org/10.1145/362384.362685): 데이터를 표의 모양으로 다루자고 처음 제안한 글이다. 관계형이라는 말이 여기서 시작되었다. (5장)
- [첸의 1976년 논문](https://dspace.mit.edu/handle/1721.1/47432): 엔터티와 관계로 그림을 그려 설계하는 방법을 처음 내놓았다. (28장)
- [ANSI/SPARC 구조를 정리한 보고서](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nbsir85-3173.pdf): 외부, 개념, 내부의 세 스키마가 어떤 생각에서 나왔는지 볼 수 있다. (4장)
- [버지니아 공대의 함수 종속 강의 자료](https://courses.cs.vt.edu/cs4604/Spring21/pdfs/10-fd.pdf): 폐포를 구하고 키를 찾는 연습을 더 하고 싶을 때 맞는다. (30장)
- [버클리의 데이터베이스 설계 강의 노트](https://cs186berkeley.net/notes/note13/): BCNF까지 나누는 차례를 예제와 함께 짧게 정리했다. (31장)
- [공공기관의 데이터베이스 표준화 지침](https://www.law.go.kr/행정규칙/공공기관의데이터베이스표준화지침): 공공기관이 용어와 도메인과 코드를 어떻게 맞춰야 하는지 정한 규칙이다. (28장)
- [엑셀로 확진자를 세면 안 되는 까닭](https://theconversation.com/why-you-should-never-use-excel-to-count-coronavirus-cases-147681): 2020년에 영국에서 줄 수의 한도 때문에 확진자가 빠진 일을 다룬 글이다. (1장)

## 3. SQL

매뉴얼에서 자주 틀리는 자리를 다룬 쪽만 골랐다.

- [MySQL의 NULL에서 자주 틀리는 것](https://dev.mysql.com/doc/refman/8.4/en/problems-with-null.html): NULL을 =로 견주면 왜 아무 행도 나오지 않는지 예로 보여 준다. (12장)
- [MySQL의 WITH](https://dev.mysql.com/doc/refman/8.4/en/with.html): CTE와 재귀 쿼리의 문법과, 끝없이 도는 것을 막는 설정을 다룬다. (22장)
- [MySQL의 윈도우 프레임](https://dev.mysql.com/doc/refman/8.4/en/window-functions-frames.html): ROWS와 RANGE가 어디까지를 셈에 넣는지 알려 준다. (24장)

## 4. 저장 구조와 인덱스, 실행 계획

느린 쿼리를 고치다 막혔을 때 다시 펴 볼 만하다.

- [해마다의 지연 시간 어림](https://colin-scott.github.io/personal_website/research/interactive_latency.html): 메모리와 SSD와 디스크가 얼마나 다르게 빠른지, 연도를 옮겨 가며 볼 수 있다. 잰 값이 아니라 어림이다. (33장)
- [InnoDB의 클러스터드 인덱스와 세컨더리 인덱스](https://dev.mysql.com/doc/refman/8.4/en/innodb-index-types.html): 테이블이 곧 기본 키 인덱스라는 말이 무슨 뜻인지 짧게 설명한다. (4, 35장)
- [MySQL의 여러 컬럼 인덱스](https://dev.mysql.com/doc/refman/8.4/en/multiple-column-indexes.html): 어떤 WHERE가 인덱스를 타고 어떤 것이 못 타는지 예를 나란히 놓았다. (36장)
- [MongoDB의 ESR 안내](https://www.mongodb.com/docs/manual/tutorial/equality-sort-range-guideline/): 인덱스의 컬럼을 등호, 정렬, 범위의 차례로 놓으라는 안내다. 관계형에도 같은 생각이 통한다. (37장)
- [PostgreSQL의 인덱스만 읽는 스캔](https://www.postgresql.org/docs/18/indexes-index-only-scans.html): 커버링 인덱스를 만드는 법과, 테이블을 정말 안 읽게 되는 조건이 있다. (35, 36장)
- [UUID의 표준(RFC 9562)](https://www.rfc-editor.org/rfc/rfc9562.html): 시간 순서로 커지는 7판을 비롯해 UUID의 모양을 모두 정한 문서다. (35장)
- [HNSW 논문](https://arxiv.org/abs/1603.09320): 벡터를 빨리 찾게 하는 그래프를 어떻게 쌓고 어떻게 찾아 내려가는지 설명한다. (39장)
- [pgvector](https://github.com/pgvector/pgvector): PostgreSQL에서 벡터를 저장하고 찾게 하는 확장이다. 설명서에 인덱스를 고르는 법까지 있다. (39장)
- [MySQL의 EXPLAIN 읽기](https://dev.mysql.com/doc/refman/8.4/en/explain-output.html): type과 Extra에 나오는 말이 저마다 무슨 뜻인지 찾아볼 때 편다. (5, 41장)
- [PostgreSQL의 EXPLAIN 쓰기](https://www.postgresql.org/docs/18/using-explain.html): 실행 계획을 한 줄씩 읽어 주는 글이다. 처음 배울 때도 좋다. (42장)
- [PostgreSQL에 힌트가 없는 까닭](https://wiki.postgresql.org/wiki/OptimizerHintsDiscussion): 만드는 사람들이 힌트를 왜 반기지 않는지 까닭을 하나씩 적었다. (40장)
- [pg_stat_statements](https://www.postgresql.org/docs/18/pgstatstatements.html): 어떤 쿼리가 시간을 많이 쓰는지 모아 보는 확장의 설명서다. (44장)

## 5. 트랜잭션과 락, 회복

두 제품이 같은 이름을 다르게 지키는 자리가 많다. 둘을 나란히 놓고 읽으면 차이가 잘 보인다.

- [MySQL의 격리 수준](https://dev.mysql.com/doc/refman/8.4/en/innodb-transaction-isolation-levels.html): 단계마다 무엇을 읽고 무엇을 잠그는지 적었다. (47~49, 51장)
- [PostgreSQL의 격리 수준](https://www.postgresql.org/docs/18/transaction-iso.html): 단계마다 막아 주는 이상 현상을 표로 견주고, 예를 들어 풀었다. (47, 50~52장)
- [InnoDB의 락](https://dev.mysql.com/doc/refman/8.4/en/innodb-locking.html): 레코드 락, 갭 락, 넥스트 키 락, 의도 락을 차례로 설명한다. (49장)
- [SQL마다 거는 락](https://dev.mysql.com/doc/refman/8.4/en/innodb-locks-set.html): 이 문장이 무엇을 잠그는지 궁금할 때 찾아보는 목록이다. (10, 15, 49장)
- [데드락을 줄이고 다루는 법](https://dev.mysql.com/doc/refman/8.4/en/innodb-deadlocks-handling.html): 데드락은 위험하지 않으니 다시 시도하라는 말로 시작해서, 줄이는 방법을 하나씩 적었다. (50장)
- [PostgreSQL의 락](https://www.postgresql.org/docs/18/explicit-locking.html): 어떤 락끼리 부딪히는지를 표로 보여 주고, 사용자 락과 데드락까지 다룬다. (49, 50, 53장)
- [PostgreSQL의 VACUUM](https://www.postgresql.org/docs/18/routine-vacuuming.html): 옛 버전을 왜 치워야 하는지, 미루면 무슨 일이 생기는지 알려 준다. (48장)
- [Spring의 @Transactional](https://docs.spring.io/spring-framework/reference/data-access/transaction/declarative/annotations.html): 프록시를 거치지 않는 호출에는 트랜잭션이 걸리지 않는다는 주의가 여기에 있다. (45장)
- [분산 락을 바르게 쓰는 법](https://martin.kleppmann.com/2016/02/08/how-to-do-distributed-locking.html): 락이 만료된 줄 모르고 쓰는 일을 그림으로 보여 주고, 번호표로 막는 방법을 권한다. (53장)

## 6. 커넥션과 복제, 파티셔닝, 백업

운영을 맡게 되면 먼저 읽을 것들이다.

- [HikariCP의 풀 크기 안내](https://github.com/brettwooldridge/HikariCP/wiki/About-Pool-Sizing): 연결을 줄였더니 오히려 빨라진 까닭과, 크기를 정하는 출발점이 되는 식이 있다. (54장)
- [PgBouncer의 기능](https://www.pgbouncer.org/features.html): 연결을 빌려주는 세 방식을 설명하고, 트랜잭션 방식에서 쓸 수 없게 되는 기능을 표로 정리했다. (54장)
- [PostgreSQL의 대기 서버](https://www.postgresql.org/docs/18/warm-standby.html): WAL을 보내 레플리카를 두는 법과, 동기로 답하게 하는 설정을 다룬다. (55장)
- [GitHub의 2018년 사고 보고](https://blog.github.com/news-insights/company-news/oct21-post-incident-analysis/): 43초 끊긴 사이에 두 곳이 저마다 쓰기를 받은 일을 시간 순서로 적었다. 스플릿 브레인이 왜 무서운지 알 수 있다. (55장)
- [MySQL의 파티션 키와 기본 키](https://dev.mysql.com/doc/refman/8.4/en/partitioning-limitations-partitioning-keys-unique-keys.html): 파티션을 나누는 컬럼이 왜 기본 키에 들어가야 하는지 되는 예와 안 되는 예로 보여 준다. (56장)
- [MySQL의 백업과 복구](https://dev.mysql.com/doc/refman/8.4/en/backup-and-recovery.html): 백업의 종류부터 바이너리 로그로 원하는 때까지 되살리는 차례까지 묶은 장이다. (57, 58장)
- [PostgreSQL의 WAL 보관과 시점 복구](https://www.postgresql.org/docs/18/continuous-archiving.html): WAL을 따로 모아 두었다가 정한 때로 되돌리는 방법이다. (58장)
- [미국 정부의 백업 안내](https://www.cisa.gov/sites/default/files/publications/data_backup_options.pdf): 세 벌을, 두 가지 매체에, 한 벌은 다른 곳에 두라는 3-2-1 규칙을 여섯 쪽 안에 풀었다. (57장)

## 7. 보안

공격과 방어는 자주 바뀌니 새 판인지 확인하고 읽는다.

- [OWASP의 SQL 삽입 막기](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html): 막는 방법을 권하는 차례대로 적고, 언어마다 코드를 보여 준다. (60장)
- [OWASP의 비밀번호 저장](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): 어떤 해시를 어떤 값으로 써야 하는지 지금 권하는 숫자가 있다. (61장)
- [PostgreSQL의 행 단위 접근 제어](https://www.postgresql.org/docs/18/ddl-rowsecurity.html): 같은 테이블이라도 사람마다 제 행만 보이게 하는 방법을 다룬다. (61장)
- [개인정보의 안전성 확보조치 기준](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준): 무엇을 암호화하고 접속 기록을 얼마나 보관해야 하는지 정한 고시다. (61장)

## 8. 여러 서버로 나누기

말로만 들으면 헷갈리는 이야기라, 직접 겪은 회사의 글과 처음 내놓은 논문을 섞어 골랐다.

- [Notion이 PostgreSQL을 나눈 이야기](https://www.notion.com/blog/sharding-postgres-at-notion): 언제 나누기로 했고, 무엇을 기준으로 몇 조각을 냈고, 어떻게 옮겼는지 적었다. (62장)
- [아마존의 Dynamo](https://www.allthingsdistributed.com/2007/10/amazons_dynamo.html): 늘 답하는 쪽을 고른 키-값 저장소의 논문이다. 뒤에 나온 여러 NoSQL이 여기서 배웠다. (3장)
- [CAP을 증명한 논문](https://groups.csail.mit.edu/tds/papers/Gilbert/Brewer2.pdf): 길버트와 린치가 일관성과 가용성과 분할 내성을 셋 다 지킬 수 없음을 보였다. (63장)
- [열두 해 뒤에 다시 본 CAP](https://www.infoq.com/articles/cap-twelve-years-later-how-the-rules-have-changed/): CAP을 처음 말한 브루어가 "셋 중 둘"이라는 말이 부른 오해를 바로잡는다. (63장)
- [PACELC 논문](https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf): 끊기지 않았을 때도 지연 시간과 일관성 사이에서 고르게 된다고 말한다. (63장)
- [Raft](https://raft.github.io/): 리더를 뽑고 기록을 맞추는 모습을 움직이는 그림으로 볼 수 있다. 논문과 강의도 모아 두었다. (63장)
- [사가 논문](https://www.cs.cornell.edu/andru/cs711/2002fa/reading/sagas.pdf): 긴 일을 짧은 트랜잭션으로 나누고, 틀어지면 보상으로 되돌리자는 1987년의 글이다. (64장)
- [Debezium의 아웃박스 변환기](https://debezium.io/documentation/reference/stable/transformations/outbox-event-router.html): 아웃박스 테이블을 어떤 모양으로 만들어야 하는지 컬럼까지 볼 수 있다. (64장)
- [Stripe의 멱등 요청](https://docs.stripe.com/api/idempotent_requests): 같은 결제가 두 번 나가지 않게 멱등 키를 실제로 어떻게 쓰는지 보여 준다. (64장)

## 9. 데이터 분석

창고를 짓기 전에 말뜻부터 맞추고 싶을 때 읽는다.

- [킴벌의 차원 모델링 기법](https://www.kimballgroup.com/data-warehouse-business-intelligence-resources/kimball-techniques/dimensional-modeling-techniques/): 팩트와 차원, 그레인처럼 설계에 쓰는 말을 하나씩 짧게 풀었다. (66장)
- [오라클의 데이터 웨어하우스 개념](https://docs.oracle.com/en/database/oracle/oracle-database/19/dwhsg/introduction-data-warehouse-concepts.html): 인먼이 꼽은 네 가지 성질과 창고의 구조를 짧게 정리했다. (66장)
- [Iceberg의 규격](https://github.com/apache/iceberg/blob/main/format/spec.md): 파일 더미를 테이블처럼 고치고 물을 수 있게 하는 약속이 적혀 있다. (66장)
- [Parquet의 개념](https://parquet.apache.org/docs/concepts/): 행 묶음과 컬럼 조각이 파일 안에 어떻게 놓이는지 알려 준다. (67장)
- [DuckDB를 만든 까닭](https://duckdb.org/why_duckdb): 분석하는 쿼리에 컬럼 저장소가 왜 맞는지 만든 사람들의 말로 읽을 수 있다. (67장)

## 10. 정보처리기사

시험의 범위는 몇 해마다 바뀐다. 문제집을 사기 전에 올해의 것인지 본다.

- [Q-net의 출제기준](https://www.q-net.or.kr/cst006.do?id=cst00601&code=1202&gSite=Q&gId=): 종목마다 필기와 실기의 범위를 적은 파일을 내려받는 곳이다. (23장)
