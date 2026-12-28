# 용어 사전과 부록 보고

## 바꾼 파일

- `docs/.vuepress/data/glossary/db.js`: 449항목에서 600항목. 새로 넣은 것 154, 뺀 것 3.
- `docs/_study/database/appendix-glossary.md`: 머리말, 소개 글, 분야 15개(새 분야 table, search, security, dist).
- `docs/_study/database/appendix-references.md`: 새로 만듦. 링크 66개, 갈래 10개.

## 뺀 항목

- `synonym`: 두 스터디 어디에도 나오지 않는다.
- `query-cache`, `bi`: 마찬가지로 새 글에 나오지 않는다. 사전 항목을 가리키는 링크도 없다.

## see를 새 데이터베이스 장으로 옮긴 최적화 쪽 항목

- 38장: function-index, partial-index, gin, full-text-search
- 13장: pagination, offset-paging, keyset-paging / 23장: top-n / 15장: upsert / 09장: json-column
- 33장: hit-rate / 46장: binlog, fsync / 48장: long-transaction / 49장: metadata-lock
- 54장: connection-pool, pool-size, throughput, round-trip / 64장: idempotency

보고는 옮기라 했지만 그대로 둔 것(최적화 쪽이 더 자세하다)

- pg-trgm(2장), adaptive-hash-index(12장), index-only-scan(4장), jsonb(6장), slow-query와 slow-query-log(1장)
- max-connections(8장. 54장 본문에는 `max_connections`라는 말이 없다), connection-leak, connection-pooler, hikaricp(8장)

## 틀리거나 어긋나 고친 풀이

- 사실이 틀렸던 것: `drop`(PostgreSQL은 커밋 전이면 되돌린다), `tde`(덤프 파일은 지켜 주지 못한다), `rollup-cube`(MySQL 8.4는 ROLLUP 문법도 된다), `materialized-view`(HeatWave 예외), `view`(JOIN 뷰도 한 테이블의 컬럼만이면 고친다), `explain-analyze`(MySQL의 UPDATE와 DELETE는 고치지 않는다), `nested-loop-join`(8.0.20부터 BNL 대신 해시 조인), `sort-merge-join`(PostgreSQL은 등호에만), `cardinality`(카디널리티가 낮다고 인덱스가 소용없는 것은 아니다), `partial-functional-dependency`와 `composite-key`와 `second-normal-form`(후보 키가 기준), `constraint`(DEFAULT는 제약 조건이 아니다), `lag-lead`, `string-date-function`(LENGTH는 PostgreSQL에서 글자 수), `nosql`(트랜잭션이 되는 제품이 있다), `optimizer-hint`(FORCE INDEX는 없어질 예정), `locking-read`(MySQL은 스냅샷도 찍지 않는다), `merge`(PostgreSQL 15부터 된다)
- 본문과 말이 달라 맞춘 것: `redo-log`, `wal`, `explain-columns`, `access-type`, `selectivity`, `buffer-pool`, `disk-io`, `page-split`, `leftmost-prefix`, `collation`(문자 집합과 가름), `optionality`(참여도를 선택성으로), `coffman-conditions`, `two-phase-locking`, `replication-mode`, `anomaly`(31장과 47장), `three-schema`, `scalar-subquery`, `password-hashing`, `audit-log`
- 한 항목에 섞여 있던 것을 나눈 것: 팬아웃과 이진 탐색 트리, PACELC(CAP에서), 아웃박스(사가에서), 버킷(해시 테이블에서), 다중 값 인덱스(JSON 컬럼에서), 역색인(전문 검색에서), 문자 집합(콜레이션에서), 릴레이 로그와 GTID(복제에서), 승격(장애 조치에서), 풀 데드락(풀 크기에서)
- 예시는 학생과 학번에서 회원, 주문, 상품으로 바꿨다. 이름은 본문 표기를 따랐다(중첩 루프, 더티 읽기, 반복 불가능 읽기, 갱신 손실, 쓰기 스큐, 커서 방식, 업서트, 사가, 눈송이 스키마 등).

## match에서 빼거나 좁힌 표기와 까닭

| 표기 | 잘못 걸리던 자리 | 지금 |
|---|---|---|
| 권한 | "권한다"(권하다), 20곳 | '권한을', '권한이'처럼 조사를 붙인 꼴 |
| 왕복 | 33장의 비유 "왕복에 17분이 걸리는 창고" | '왕복이', '네트워크 왕복' 등 |
| 페이지(상품, 상세, 회원 페이지) | 웹 화면, 8곳 | `web-page` 항목이 먼저 받는다 |
| BASE | 4장의 출력 `BASE TABLE` | `table`이 'BASE TABLE'을 받는다 |
| 옛 버전, 이전 버전, 행 버전 | 최적화 8, 9, 12장의 배포 판과 INSTANT의 행 버전 | '행의 버전', '옛 행 버전' |
| 인덱스 전체 | "인덱스 전체에 흩어져" | '인덱스 전체 읽기', '인덱스 전체 스캔' |
| 퍼지 | "고르게 퍼지는" | '퍼지(purge)' |
| 배치 | "앞쪽에 배치한다" | '배치 프로그램', '야간 배치' 등 |
| 커서 | "훨씬 커서" | '커서 방식'과 CURSOR |
| 시간대, 브랜치, 스케줄, 인스턴스, 일꾼, 빌드, 창, 이벤트, 비용, 통계, 확장, 저장소, 충돌, 해시, 차원, 합의 | 흔한 뜻으로 쓰인 자리 | 긴 표기나 괄호 속 영어만 |

- 괄호 속 영어가 토막으로 걸리던 것(Record Lock의 Record가 '행'으로, Snowflake Schema의 Schema가 '스키마'로 등 20여 곳)은 온전한 이름을 제 항목에 넣어 막았다.
- '프레임워크'와 '인증서'는 '프레임', '인증'이 앞머리에 걸리지 않게 따로 항목을 두었다.
- '모순성'은 verify-47-53의 지적대로 넣지 않았다.
- 점선이 어디에도 생기지 않는 항목이 27개 있다(having, any-all, grant-revoke 등). 본문이 인라인 코드로만 적기 때문이고, 사전 목록 쪽에서는 볼 수 있다. 글 어디에도 말이 없는 것은 `failover`, `spof`, `pool-deadlock` 셋이다.

## 나중에 다시 볼 항목

- 57장(없음): `backup`, `dump`. 더할 후보는 논리 백업, 물리 백업, 증분 백업, RPO, RTO, 3-2-1 규칙.
- 58장(없음): `pitr`. 더할 후보는 로그 보관, 기준 백업.
- 68장(없음): 새 용어는 없을 것으로 보이나, '사가'가 "사 가다"에 걸리는지 본다.
- 57, 58, 68장이 나오면 `failover`와 `spof`를 쓰는지 보고, 안 쓰면 뺀다.
- 참고 자료의 백업 갈래 세 줄(57, 58장)은 장이 나온 뒤 실제로 그 자료를 쓰는지 확인한다.
- 54, 55장은 reports/54-55.md까지 반영했다. 그 뒤의 검증이 본문을 고치면 `connection`, `connection-pool`, `pool-size`, `throughput`, `thread`, `replication`, `replica`, `replication-lag`, `replication-mode`, `split-brain`, `fencing`, `read-your-writes`를 다시 본다.

## 링크 확인

- 2026-12-28에 꾸미지 않은 curl로 66개를 모두 확인했다. 65개는 200으로 열렸다.
- `https://doi.org/10.1145/362384.362685`(코드의 1970년 논문)는 dl.acm.org로 넘어간 다음 자동 요청을 거절한다(403). 브라우저로는 확인하지 않았다.
- law.go.kr은 200과 문서 제목까지만 확인했다. 본문은 스크립트로 불러온다.

## 본문에서 고칠 것

- DB 성능 최적화 6장 326줄 "MySQL에는 이 기능이 없다": HeatWave에는 있다(25장과 맞춘다).
- DB 성능 최적화의 옛 데이터베이스 주소 120곳이 깨졌다: README 27, 5장 14, 2장 10, 4장 10, 6장 10, 9장 10, 1장 8, 10장 8, 11장 7, 12장 7, 7장 5, 8장 3, 3장 1. "데이터베이스 12장", "15장 조인 알고리즘"처럼 글에 적은 장 번호도 함께 바꾼다. 장마다 어디로 갈지는 toc.md의 "바탕"을 거꾸로 보면 된다.
- 데이터베이스 README 165줄의 `/study/kubernetes/42-database-on-k8s`가 없다.

## 린트

`node --check` 통과. `lint_study.py database`의 glossary ERROR는 셋이고 모두 아직 없는 57, 58장을 가리킨다(backup, dump, pitr). 새 두 쪽의 ERROR는 appendix-glossary의 prev(68장) 하나다.
