---
title: "Soft Delete와 아카이빙: 지우지 않고 지우기"
description: "행을 지우지 않고 삭제 표시만 하는 Soft Delete의 원리와 함정(조건 누락, 인덱스, 유니크 제약), JPA 자동화, 오래된 데이터를 치우는 아카이빙을 실행 결과와 함께 익힌다."
date: 2026-04-14
tags: [DB최적화, SoftDelete, PartialIndex, 아카이빙]
prev: /study/db-optimization/04-query-refactoring
next: /study/db-optimization/06-denormalization
---

# Soft Delete와 아카이빙: 지우지 않고 지우기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) Soft Delete란 무엇이고, 물리 삭제와 비교한 장단점은?
Soft Delete(논리 삭제)는 행을 `DELETE`로 지우지 않고 `is_deleted`나 `deleted_at` 같은 컬럼 값만 바꿔 "지워진 것으로 표시"하는 방식이다. 물리 삭제(Hard Delete)는 `DELETE`로 행을 테이블에서 실제로 없앤다.

| 구분 | 물리 삭제 | Soft Delete |
|---|---|---|
| 실행하는 SQL | `DELETE` | `UPDATE ... SET is_deleted = true` |
| 복구 | 백업에서 되살려야 한다 | 표시만 되돌리면 된다 |
| 감사 추적 | 행이 사라져 흔적이 없다 | 누가 언제 지웠는지 남는다 |
| 조회 | 따로 신경 쓸 것이 없다 | 모든 조회에 삭제 조건이 필요하다 |
| 테이블과 인덱스 크기 | 줄어든다 | 계속 커진다 |
| 유니크 제약 | 문제없다 | 지운 행과 새 행이 부딪힌다 |

장점은 복구와 감사 추적이고, 단점은 조건 누락 버그, 테이블과 인덱스 비대화, 유니크 제약 충돌이다. 그래서 실무에서는 Soft Delete로 지운 뒤 일정 기간이 지나면 아카이빙하거나 물리 삭제하는 식으로 둘을 섞는다. 자세한 설명은 1절.

면접 팁: "Soft Delete가 안전하다"에서 끝내지 말고, 조건 누락과 유니크 제약을 어떻게 막는지까지 말하면 좋다.
:::

::: details Q2. (기본) Soft Delete를 쓰면 조회에서 어떤 문제가 생기고, 어떻게 막는가?
삭제 조건(`is_deleted = false`)을 한 곳이라도 빠뜨리면 지운 데이터가 화면과 통계에 그대로 섞여 나온다. 단순 SELECT뿐 아니라 COUNT, SUM 같은 집계, JOIN한 다른 테이블, 직접 쓴 네이티브 SQL에도 같은 조건이 필요해서 빠뜨리기 쉽다.

막는 원칙은 "사람이 매번 쓰지 않게 한다"이다.
- ORM이 조건을 자동으로 붙이게 한다: Hibernate의 `@SQLRestriction`(6.3 전에는 `@Where`), `@SoftDelete`(6.4부터), Hibernate Filter.
- 삭제되지 않은 행만 보여 주는 뷰(`active_orders`)를 만들고 애플리케이션은 뷰만 읽게 한다.
- ORM이 손대지 않는 네이티브 SQL은 직접 조건을 쓰고, 테스트 데이터에 삭제된 행을 일부러 넣어 새어 나오는지 확인한다.

자세한 설명은 2절과 5절.
:::

::: details Q3. (기본) 탈퇴한(Soft Delete된) 회원의 이메일로 다시 가입하면 왜 실패하고, 어떻게 해결하는가?
email에 UNIQUE 제약이 있으면 탈퇴한 행도 테이블에 남아 있으므로, 같은 이메일로 새 행을 넣는 순간 중복 오류가 난다(MySQL `ERROR 1062 Duplicate entry`). 해결은 "삭제되지 않은 행끼리만 유일하다"를 DB가 검사하게 하는 것이고, DBMS마다 방법이 다르다.
- PostgreSQL: 부분 유니크 인덱스 `CREATE UNIQUE INDEX ... ON users (email) WHERE deleted_at IS NULL`.
- MySQL: 부분 인덱스가 없다. 함수 인덱스(8.0.13부터)나 생성 컬럼으로 "탈퇴한 행이면 NULL"인 값을 만들고 거기에 UNIQUE를 건다. UNIQUE는 NULL끼리 부딪히지 않는다는 성질을 이용한다.
- `UNIQUE(email, deleted_at)`도 흔한 답이지만 함정이 있다. 활성 회원은 deleted_at이 모두 NULL이고 NULL끼리는 같다고 보지 않으므로, 활성 회원 두 명이 같은 이메일을 가져도 막지 못한다. PostgreSQL 15부터는 `NULLS NOT DISTINCT`로, MySQL은 deleted_at에 NULL 대신 고정값을 넣어 푼다.
- 탈퇴 회원을 별도 테이블로 옮기는 방법도 있다.

자세한 설명과 실행 결과는 4절.

면접 팁: `UNIQUE(email, deleted_at)`만 답하면 "활성 회원 둘이 같은 이메일이면?"이라는 꼬리 질문이 나온다. NULL 함정까지 말한다.
:::

::: details Q4. (기본) 사용자가 개인정보 삭제를 요청하면 Soft Delete로 충분한가?
충분하지 않다. Soft Delete는 행을 그대로 두므로 개인정보가 DB에 남는다. 개인정보 보호법은 보유 기간이 지나거나 처리 목적을 이루면 지체 없이 파기하고, 복구하거나 재생할 수 없게 하라고 정한다(제21조). 정보주체는 자기 개인정보의 삭제를 요구할 수 있다(제36조). EU의 GDPR에도 삭제권(잊힐 권리)이 있다.

그래서 탈퇴나 삭제 요청이 오면 다음처럼 처리한다.
- 법으로 보관할 의무가 없는 개인정보는 물리 삭제하거나, 이름과 이메일 같은 컬럼 값을 NULL로 지워 개인을 알아볼 수 없게 한다.
- 전자상거래 거래 기록처럼 다른 법령이 보존을 요구하는 데이터는 그 기간 동안만 다른 개인정보와 분리해 보관하고(제21조 제3항), 기간이 끝나면 파기한다.

자세한 설명은 7절.
:::

::: details Q5. (기본) 계속 쌓이는 오래된 데이터는 어떻게 정리(아카이빙)하는가?
아카이빙은 자주 쓰지 않는 오래된 데이터를 운영 테이블에서 빼서 따로 보관하거나 지우는 일이다. 대표적인 방법은 두 가지다.
1. 배치 이관: `INSERT INTO 아카이브 SELECT ... WHERE 오래된 조건`으로 복사한 뒤 같은 조건으로 `DELETE`한다. 두 문장을 한 트랜잭션에 넣고 기준 시각을 고정해야 빠지는 행이 없다. 양이 많으면 1,000행씩 나눠 지워 락과 복제 지연을 줄인다.
2. 파티션: 테이블을 날짜 기준으로 나눠 두고(파티셔닝), 기간이 지난 파티션을 통째로 떼어 내거나(DETACH) 지운다(DROP).

떼어 낸 데이터는 S3 같은 저렴한 저장소에 Parquet 파일로 옮겨 두고 필요할 때만 조회하기도 한다. 단, 보존 기간이 끝난 개인정보는 보관하지 말고 파기해야 한다. 자세한 설명은 6절.
:::

::: details Q6. (심화) DROP PARTITION이 DELETE보다 빠른 이유는?
DELETE는 조건에 맞는 행을 하나씩 찾아 삭제 표시를 하고, 인덱스를 정리하고, 복구와 복제에 쓰는 로그(WAL, 언두 로그, 바이너리 로그)를 행마다 남긴다. 그래서 행 수에 비례해 느려지고, 끝난 뒤에도 파일 크기는 그대로다. 빈 공간은 나중에 재사용될 뿐이다.

DROP PARTITION은 파티션 하나를 이루는 파일을 통째로 지우고 메타데이터(테이블 정의 정보)만 바꾼다. 행을 하나씩 건드리지 않으므로 행 수와 거의 관계없이 끝나고, 디스크 공간도 바로 돌려준다.

PostgreSQL 18에서 30만 행을 DELETE하는 데 약 130~180ms, 같은 크기의 파티션을 DETACH하는 데 약 3~5ms가 걸렸다. 다만 DROP과 DETACH는 짧게나마 부모 테이블에 가장 강한 락(ACCESS EXCLUSIVE)을 잡으므로 한가한 시간에 하거나 PostgreSQL 14부터 있는 `DETACH ... CONCURRENTLY`를 쓴다.

면접 팁: "O(1)이라서"로 끝내지 말고 행 단위 처리, 로그, 공간 반환 세 가지로 나눠 말한다.
:::

::: details Q7. (심화) is_deleted 컬럼에 인덱스를 걸어도 잘 안 듣는 이유는?
is_deleted는 값이 true와 false 두 개뿐이라(카디널리티 2) `is_deleted = false`가 테이블의 거의 전부를 고르기 때문이다. 인덱스는 "조금만 골라낼 때" 빠르다. 대부분을 읽어야 하면 인덱스를 거쳐 행을 하나씩 찾아가는 비용이 테이블을 처음부터 끝까지 읽는 풀 테이블 스캔보다 커진다.

20만 행(삭제 3%) 실험에서 PostgreSQL 18은 is_deleted 단독 인덱스를 무시하고 풀 테이블 스캔을 골랐다. MySQL 8.4는 인덱스를 탔지만 19만 4천 행을 인덱스로 읽느라, 인덱스를 무시하게 했을 때보다 3배 이상 느렸다.

해결은 is_deleted를 혼자 인덱싱하지 않는 것이다. MySQL은 자주 쓰는 조건 컬럼과 묶은 복합 인덱스(`(user_id, is_deleted)` 등), PostgreSQL은 `WHERE is_deleted = false` 부분 인덱스를 쓴다. 반대로 소수인 삭제 행을 찾는 `is_deleted = true`(아카이빙 배치)에는 단독 인덱스가 잘 듣는다. 자세한 설명은 3절.
:::

::: details Q8. (심화) JPA에서 @SQLDelete로 Soft Delete를 자동화할 때 주의할 점은?
`@SQLDelete`는 엔티티를 한 건씩 지우는 `remove()`(Spring Data의 `delete()`)만 UPDATE로 바꾼다. 다음 경우는 걸러지지 않는다.
- JPQL 벌크 DELETE: `@Modifying @Query("delete ...")`, `deleteAllInBatch()`, `deleteAllByIdInBatch()`는 진짜 `DELETE`를 보낸다.
- 네이티브 SQL: 조회 조건도 붙지 않는다.

헷갈리기 쉬운 점은 Spring Data의 `deleteAll(엔티티 목록)`이다. 이름과 달리 벌크가 아니라 내부에서 `delete()`를 한 건씩 부른다. 그래서 `@SQLDelete`는 적용되지만 UPDATE가 건수만큼 나간다.

조회 조건을 붙이는 `@Where`는 Hibernate 6.3부터 폐기 예정(deprecated)이고 `@SQLRestriction`을 쓰라고 안내한다. Hibernate 6.4부터는 `@SoftDelete` 하나로 삭제와 조회 조건을 함께 처리하고, JPQL 벌크 DELETE도 UPDATE로 바꿔 준다(아직 실험 단계 기능이다). 자세한 설명은 5절.
:::

::: info 학습 목표
- 물리 삭제와 Soft Delete의 차이와 장단점을 설명할 수 있다.
- Soft Delete가 조회 조건, 인덱스, 유니크 제약에 일으키는 문제와 DBMS별 해결책을 설명할 수 있다.
- JPA(Hibernate)로 Soft Delete를 자동화하고, 자동화가 걸러 내지 못하는 경우를 말할 수 있다.
- 배치 이관과 파티션으로 오래된 데이터를 아카이빙할 수 있다.
- Soft Delete로 충분하지 않고 진짜로 지워야 하는 데이터를 구분할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [데이터베이스 4장 SQL 기초](/study/database/04-sql-basics), [데이터베이스 16장 인덱스 설계](/study/database/16-index-strategy), [데이터베이스 22장 운영의 기본: 커넥션 풀, 파티셔닝, 복제](/study/database/22-connection-partition-replication)
- 이 장에서 처음 나오는 말
  - 물리 삭제(Hard Delete): `DELETE`로 행을 테이블에서 실제로 없애는 것.
  - Soft Delete(논리 삭제): 행은 남기고 "지워졌다"는 표시 컬럼만 바꾸는 것.
  - 감사 추적(audit trail): 누가, 언제, 무엇을 바꾸거나 지웠는지 나중에 확인할 수 있게 남긴 기록.
  - 카디널리티(cardinality): 컬럼에 들어 있는 서로 다른 값의 개수. is_deleted는 2다.
  - 부분 인덱스(Partial Index): 조건에 맞는 행만 담는 인덱스. PostgreSQL에 있다.
  - 아카이빙(archiving): 오래된 데이터를 운영 테이블에서 빼서 따로 보관하거나 지우는 일.
:::

컴퓨터에서 파일을 지우면 바로 사라지지 않고 휴지통으로 간다. 휴지통에 있는 동안은 언제든 되살릴 수 있고, 휴지통을 비워야 진짜로 사라진다. Soft Delete는 데이터베이스의 행에 이 휴지통을 만드는 방법이다. 이 장은 휴지통을 만들면 생기는 문제(지운 행이 다시 보이는 버그, 잘 안 듣는 인덱스, 같은 이메일로 다시 가입할 수 없는 문제)와 휴지통을 비우는 방법(아카이빙)을 차례로 다룬다.

## 1. 데이터를 지우는 두 가지 방법

데이터를 "삭제"하는 방법은 크게 두 가지다. 행을 실제로 없애는 물리 삭제와, 행은 남기고 표시만 바꾸는 Soft Delete다. 이 절에서는 두 방법을 같은 예제 테이블에 실행해 보고, 왜 굳이 지우지 않고 표시만 하는지 살펴본다.

예제는 주문 테이블 `orders`다. `is_deleted`는 삭제 여부(BOOLEAN), `deleted_at`은 삭제한 시각이다. 아직 아무것도 지우지 않은 상태는 다음과 같다(MySQL 8.4에서 실행).

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 40 | 100 | 15000 | 0 | NULL |
| 41 | 100 | 32000 | 0 | NULL |
| 42 | 100 | 8000 | 0 | NULL |
| 43 | 200 | 21000 | 0 | NULL |

MySQL은 BOOLEAN을 내부적으로 TINYINT(1)로 저장해서 false가 0, true가 1로 보인다. PostgreSQL은 `f`, `t`로 보인다.

### 1.1 물리 삭제: DELETE로 행을 없앤다

<strong>물리 삭제(Hard Delete)</strong>는 `DELETE` 문으로 행을 DB에서 완전히 제거한다. 42번 주문을 물리 삭제해 보자.

```sql
DELETE FROM orders WHERE id = 42;
```

실행 뒤 테이블에는 세 행만 남는다. 42번 행은 흔적 없이 사라졌다.

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 40 | 100 | 15000 | 0 | NULL |
| 41 | 100 | 32000 | 0 | NULL |
| 43 | 200 | 21000 | 0 | NULL |

트랜잭션을 커밋한 뒤에는 되돌릴 수 없다. 되살리려면 백업에서 복원해야 한다(트랜잭션과 커밋은 [데이터베이스 18장](/study/database/18-transaction-acid)에서 다룬다).

### 1.2 Soft Delete: 표시만 바꾼다

<strong>Soft Delete(논리 삭제)</strong>는 행을 실제로 지우지 않고, 삭제 여부를 나타내는 컬럼 값만 변경한다. 같은 42번 주문을 이번에는 Soft Delete한다.

```sql
UPDATE orders SET is_deleted = true, deleted_at = NOW() WHERE id = 42;
```

`DELETE` 대신 `UPDATE`를 쓴다는 점이 핵심이다. `is_deleted`를 true로 바꾸고, `deleted_at`에 지금 시각(`NOW()`)을 적는다. 실행 결과는 다음과 같다.

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 40 | 100 | 15000 | 0 | NULL |
| 41 | 100 | 32000 | 0 | NULL |
| 42 | 100 | 8000 | 1 | 2026-11-03 08:25:04 |
| 43 | 200 | 21000 | 0 | NULL |

42번 행은 그대로 있고 표시만 바뀌었다. 휴지통에 들어간 파일과 같다. 되살리려면 `is_deleted`를 다시 false로 바꾸면 된다.

다만 비유가 맞지 않는 곳이 하나 있다. 컴퓨터의 휴지통은 운영체제가 알아서 파일 목록에서 숨겨 준다. DB의 Soft Delete는 그렇지 않다. 조회할 때마다 "삭제 표시가 없는 행만" 달라고 직접 조건을 써야 한다. 이 차이가 2절의 버그를 만든다.

실무에서는 `is_deleted`와 `deleted_at`을 함께 두기도 하고, `deleted_at` 하나만 두고 "NULL이면 살아 있는 행"으로 쓰기도 한다. 이 장의 주문 예제는 둘 다 쓰고, 4절의 회원 예제는 `deleted_at`만 쓴다.

![물리 삭제와 Soft Delete의 흐름과 결과 행](/images/study-db-optimization/05-delete-strategy-light.png)
![물리 삭제와 Soft Delete의 흐름과 결과 행](/images/study-db-optimization/05-delete-strategy-dark.png)

### 1.3 왜 Soft Delete를 쓰는가: 복구와 감사 추적

지우지도 않을 거면서 왜 "삭제"라고 부르는 걸까? 사용자 눈에는 사라지지만 회사 입장에서는 남겨 둬야 할 이유가 있기 때문이다. Soft Delete를 사용하면 다음과 같은 이점을 얻는다.

- 삭제된 데이터를 언제든 복구할 수 있다. 실수로 지운 주문이나 게시글을 고객 센터에서 바로 되살린다.
- `deleted_at`, `deleted_by` 컬럼으로 누가 언제 삭제했는지 추적이 가능하다. 이렇게 나중에 확인할 수 있게 남긴 기록을 <strong>감사 추적(audit trail)</strong>이라고 한다.
- 규제 준수(금융, 의료) 환경에서 감사 이력을 유지해야 할 때 필수적으로 활용된다.
- 다른 데이터가 참조하는 행을 지키기 쉽다. 예를 들어 지난 주문들이 참조하는 상품을 물리 삭제하면 외래 키(FK) 제약 때문에 지울 수 없거나, 지우더라도 과거 주문 내역 화면에서 상품 정보가 사라진다. 상품을 Soft Delete하면 판매 목록에서는 빠지고 과거 주문 화면은 그대로 보인다.

### 1.4 Soft Delete의 대가

공짜는 아니다. 행을 지우지 않으니 테이블에는 "죽은 행"이 계속 쌓이고, 모든 기능이 죽은 행을 의식해야 한다. 이 장의 나머지는 이 대가를 하나씩 다룬다.

| 대가 | 무슨 일이 생기나 | 다루는 곳 |
|---|---|---|
| 조회 조건 누락 | 지운 데이터가 화면과 통계에 섞여 나온다 | 2절 |
| 인덱스 효율 | is_deleted 인덱스가 잘 듣지 않는다 | 3절 |
| 유니크 제약 | 탈퇴한 회원의 이메일로 다시 가입할 수 없다 | 4절 |
| 저장 공간 | 테이블과 인덱스가 계속 커진다 | 6절 |
| 개인정보 | 지웠다고 한 개인정보가 DB에 남아 있다 | 7절 |

그래서 Soft Delete는 복구와 감사가 정말 필요한 핵심 데이터(주문, 결제, 회원 등)에 쓰고, 로그처럼 다시 볼 일이 없는 데이터는 물리 삭제하는 편이 낫다.

## 2. 가장 흔한 버그: 삭제 조건 누락

Soft Delete의 핵심 문제는 모든 SELECT 쿼리에 `WHERE is_deleted = false` 조건이 필요하다는 점이다. 이 절에서는 조건을 빠뜨리면 어떤 결과가 나오는지 실제로 보고, 빠뜨리지 않게 막는 방법을 정리한다.

### 2.1 조건을 빠뜨리면 지운 행이 보인다

1.2절에서 42번 주문을 Soft Delete한 상태다. 100번 사용자의 주문 목록을 두 가지 방법으로 조회한다.

```sql
-- 모든 쿼리에 조건을 빠뜨리면 삭제된 데이터가 노출된다
SELECT * FROM orders WHERE user_id = 100;                        -- 위험
SELECT * FROM orders WHERE user_id = 100 AND is_deleted = false; -- 올바름
```

첫 번째 쿼리(위험)의 결과에는 지운 42번 주문이 섞여 있다.

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 40 | 100 | 15000 | 0 | NULL |
| 41 | 100 | 32000 | 0 | NULL |
| 42 | 100 | 8000 | 1 | 2026-11-03 08:25:04 |

두 번째 쿼리(올바름)는 살아 있는 주문만 돌려준다.

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 40 | 100 | 15000 | 0 | NULL |
| 41 | 100 | 32000 | 0 | NULL |

목록만 틀리는 게 아니다. 주문 수와 금액 합계 같은 통계도 틀린다.

```sql
SELECT COUNT(*) AS cnt, SUM(amount) AS total FROM orders WHERE user_id = 100;
SELECT COUNT(*) AS cnt, SUM(amount) AS total FROM orders WHERE user_id = 100 AND is_deleted = false;
```

| 쿼리 | cnt | total |
|---|---|---|
| 조건 없음 | 3 | 55000 |
| 조건 있음 | 2 | 47000 |

이 조건을 빠뜨리면 삭제된 데이터가 조회 결과에 포함되는 버그가 발생한다. 쿼리가 수백 개로 늘면 어딘가에서 반드시 빠진다. 특히 다음 자리에서 자주 빠진다.

- 관리자 화면이나 통계 배치처럼 나중에 덧붙인 쿼리
- JOIN한 다른 테이블의 삭제 조건(주문은 걸렀는데 탈퇴한 회원의 주문이 섞이는 경우)
- ORM(자바 객체와 테이블을 자동으로 이어 주는 도구, 5절)을 거치지 않고 직접 쓴 네이티브 SQL

### 2.2 막는 방법: 사람이 매번 쓰지 않게 한다

조건 누락은 실수하기 쉬우므로, ORM 레벨에서 자동화하는 방법이 권장된다. 방법을 정리하면 다음과 같다.

1. ORM이 조건을 자동으로 붙이게 한다. JPA를 쓴다면 5절의 `@SQLRestriction`, `@SoftDelete`, Hibernate Filter가 이 역할을 한다.
2. 살아 있는 행만 보여 주는 뷰를 만들고, 애플리케이션은 원본 테이블 대신 뷰를 읽게 한다. 뷰(view)는 SELECT 결과에 이름을 붙여 테이블처럼 쓰는 객체다([데이터베이스 9장](/study/database/09-db-objects)).
3. 테스트 데이터에 삭제된 행을 일부러 넣고, 화면과 통계에 새어 나오지 않는지 확인한다.

뷰 방법을 PostgreSQL에서 실행해 보자. 같은 4행에서 42번을 Soft Delete한 상태다.

```sql
CREATE OR REPLACE VIEW active_orders AS
SELECT * FROM orders WHERE is_deleted = false;

SELECT id, user_id, amount FROM active_orders WHERE user_id = 100;
```

| id | user_id | amount |
|---|---|---|
| 40 | 100 | 15000 |
| 41 | 100 | 32000 |

뷰를 쓰는 쪽은 삭제 조건을 신경 쓰지 않아도 된다. 다만 원본 테이블을 직접 읽는 쿼리가 남아 있으면 소용없으므로, 계정 권한으로 원본 테이블 읽기를 막는 방법까지 쓰기도 한다.

::: tip 정리
조건 누락은 "조심하자"로 막을 수 없다. ORM 자동화나 뷰처럼 사람이 조건을 쓰지 않아도 되는 구조를 만들고, ORM이 손대지 않는 네이티브 SQL만 따로 점검한다.
:::

## 3. 인덱스와 Soft Delete

삭제 조건은 거의 모든 쿼리에 붙으므로 "그럼 is_deleted에 인덱스를 걸면 빨라지겠지"라고 생각하기 쉽다. 이 절에서는 그 생각이 왜 틀리는지 실행 계획으로 확인하고, PostgreSQL과 MySQL에서 각각 어떤 인덱스를 써야 하는지 본다.

### 3.1 카디널리티 문제: 값이 두 개뿐인 컬럼

인덱스의 효율은 <strong>카디널리티(Cardinality)</strong>, 즉 컬럼이 가질 수 있는 고유 값의 수에 크게 의존한다. `is_deleted` 컬럼은 `true` 또는 `false` 두 가지 값만 가지므로 카디널리티가 2에 불과하다.

전화번호부로 비유하면 이렇다. 이름 순 색인은 "김민준"을 찾을 때 몇 쪽만 넘기면 된다. 그런데 "성별" 색인이 있다고 해 보자. "남자"를 찾으면 색인이 전화번호부의 절반을 가리킨다. 색인을 보고 한 명씩 찾아가느니 처음부터 끝까지 넘기는 편이 빠르다.

Soft Delete에서는 사정이 더 나쁘다. 서비스마다 다르지만 삭제된 데이터 비율이 예를 들어 1~5% 수준이라면, 전체 행의 95~99%가 `is_deleted = false`다. 이렇게 조건에 맞는 행의 비율(선택도)이 크면, DB 옵티마이저(실행 방법을 고르는 DB의 두뇌)는 인덱스가 있어도 인덱스를 타지 않고 풀 테이블 스캔을 선택할 가능성이 높다. 카디널리티와 선택도는 [데이터베이스 16장](/study/database/16-index-strategy), 실행 계획 읽는 법은 [데이터베이스 14장](/study/database/14-execution-plan)에서 자세히 다룬다.

```sql
-- 이 인덱스는 is_deleted의 카디널리티가 낮아 효과가 거의 없다
CREATE INDEX idx_orders_deleted ON orders(is_deleted);

-- 옵티마이저가 풀 스캔을 선택할 수 있다
EXPLAIN SELECT * FROM orders WHERE is_deleted = false AND user_id = 100;
```

`EXPLAIN`은 쿼리를 실제로 돌리지 않고 실행 계획만 보여 준다. 실제 시간까지 재려면 `EXPLAIN ANALYZE`를 쓴다.

정말 그런지 실험했다. 20만 행짜리 주문 테이블(사용자 2,000명이 100건씩, 사용자마다 3건이 삭제되어 전체의 3%가 삭제)을 PostgreSQL 18.6과 MySQL 8.4.13 컨테이너에 만들고 `EXPLAIN ANALYZE`로 쟀다. 시간은 노트북에서 몇 번 잰 값이고, 환경마다 달라지므로 크기 비교로만 본다.

| 쿼리 | DBMS | 실제로 고른 방법 | 읽은 행 | 시간 |
|---|---|---|---|---|
| `SUM(amount) WHERE is_deleted = false` | PostgreSQL | 풀 테이블 스캔(인덱스 무시) | 200,000 | 약 15ms |
| 같은 쿼리 | MySQL | is_deleted 인덱스 | 194,000 | 약 80~170ms |
| 같은 쿼리, 인덱스 무시 지시 | MySQL | 풀 테이블 스캔 | 200,000 | 약 28~31ms |
| `is_deleted = false AND user_id = 100` | PostgreSQL | 풀 테이블 스캔(인덱스 무시) | 200,000 | 약 5ms |
| 같은 쿼리 | MySQL | is_deleted 인덱스 | 194,000 | 약 75~105ms |

PostgreSQL은 예상대로 인덱스를 무시했다. MySQL은 인덱스를 골랐지만(실행 계획의 예상 행 수 99,750), 실제로는 19만 4천 행을 인덱스를 거쳐 한 행씩 찾아가느라 풀 테이블 스캔보다 3배 이상 느렸다. 어느 쪽이든 is_deleted 단독 인덱스는 도움이 안 된다. 인덱스를 거쳐 행을 찾아가는 과정은 [데이터베이스 13장](/study/database/13-index-structure)의 세컨더리 인덱스(보조 인덱스) 설명을 참고한다.

반대 방향은 다르다. 삭제된 3%만 고르는 `WHERE is_deleted = true`에는 PostgreSQL도 이 인덱스를 썼다(약 0.5ms). 오래된 삭제 행을 찾는 아카이빙 배치(6절)라면 쓸모가 있다.

### 3.2 PostgreSQL 부분 인덱스(Partial Index)

PostgreSQL은 특정 조건을 만족하는 행만 인덱싱하는 Partial Index(부분 인덱스)를 지원한다. "is_deleted를 인덱스 키로 넣는" 대신 "삭제되지 않은 행만 인덱스에 담는" 발상이다.

```sql
-- is_deleted = false인 행만 인덱싱
CREATE INDEX idx_orders_active_user ON orders(user_id)
WHERE is_deleted = false;
```

- `ON orders(user_id)`: 인덱스 키는 user_id다.
- `WHERE is_deleted = false`: 이 조건을 만족하는 행만 인덱스에 들어간다. 삭제된 행은 인덱스에 아예 없다.

이 인덱스는 삭제되지 않은 행만 포함하므로 `WHERE is_deleted = false AND user_id = ?` 쿼리를 매우 효율적으로 처리한다. 20만 행 실험에서 실행 계획은 다음과 같았다(실험용 테이블 이름은 big_p, 줄 일부 생략).

```text
Bitmap Heap Scan on big_p (actual time=0.030..0.130 rows=97.00 loops=1)
  Recheck Cond: ((user_id = 100) AND (NOT is_deleted))
  ->  Bitmap Index Scan on idx_orders_active_user (actual time=0.021..0.021 rows=97.00 loops=1)
        Index Cond: (user_id = 100)
Execution Time: 0.148 ms
```

`Bitmap Index Scan on idx_orders_active_user`가 부분 인덱스를 썼다는 뜻이고, 사용자 100의 살아 있는 주문 97건만 읽었다.

부분 인덱스에는 지켜야 할 규칙이 하나 있다. 쿼리의 WHERE 절이 인덱스 조건(`is_deleted = false`)을 포함해야 쓸 수 있다. 같은 테이블에 `WHERE user_id = 100`만 주면 삭제된 행까지 찾아야 하므로 PostgreSQL은 이 인덱스를 쓰지 못하고 풀 테이블 스캔을 했다. Soft Delete 쿼리는 어차피 삭제 조건을 붙이므로 보통 문제가 되지 않는다.

크기는 어떨까? 부분 인덱스는 삭제된 행을 빼므로 그만큼 작다. 삭제 비율이 작을 때는 차이가 거의 없고, 삭제된 행이 쌓일수록 차이가 커진다. 20만 행에서 잰 인덱스 크기는 다음과 같다.

| 삭제 비율 | 일반 인덱스 (user_id) | 복합 인덱스 (is_deleted, user_id) | 부분 인덱스 (user_id) WHERE is_deleted = false |
|---|---|---|---|
| 3% | 1,352kB | 1,464kB | 1,352kB |
| 50% | 1,352kB | 1,472kB | 712kB |

### 3.3 MySQL 대안: 복합 인덱스

MySQL은 Partial Index를 지원하지 않는다. 대신 `(is_deleted, user_id)` 복합 인덱스를 사용한다. 복합 인덱스는 컬럼 여러 개를 순서대로 묶은 인덱스다.

```sql
CREATE INDEX idx_orders_deleted_user ON orders(is_deleted, user_id);
```

`is_deleted` 값으로 먼저 필터링한 뒤 `user_id`로 범위를 좁히는 방식이다. 3.1절의 단독 인덱스와 달리 두 조건을 한 번에 인덱스에서 찾으므로 잘 듣는다. 같은 20만 행에서 MySQL 실행 계획은 다음과 같았다(실험용 테이블 이름은 orders_big).

```text
-> Index lookup on orders_big using idx_orders_deleted_user (is_deleted=false, user_id=100)
   (cost=34 rows=97) (actual time=0.0608..0.064 rows=97 loops=1)
```

97행만 읽고 약 0.1~1ms에 끝났다(단독 인덱스는 194,000행, 약 75~105ms). "카디널리티가 낮은 컬럼이 앞에 있으면 복합 인덱스가 안 듣는다"는 말은 틀렸다. 두 컬럼 모두 등호(`=`) 조건이면 인덱스는 (false, 100) 위치로 바로 찾아간다.

PostgreSQL Partial Index에 비해 인덱스 크기는 크지만, 없는 것보다는 쿼리 성능이 향상된다.

::: tip 컬럼 순서 팁
`(user_id, is_deleted)`처럼 순서를 바꿔도 같은 쿼리는 똑같이 97행만 읽는다(실험 결과 같음). 차이는 다른 쿼리에서 난다. `WHERE user_id = 100`만 있는 쿼리에서 `(is_deleted, user_id)` 인덱스는 맨 앞 컬럼 조건이 없어 쓰이지 못했고(풀 테이블 스캔), `(user_id, is_deleted)`는 그대로 쓰였다. 삭제 행도 함께 보는 관리자 쿼리가 있다면 user_id를 앞에 두는 편이 쓸모가 넓다. 복합 인덱스의 컬럼 순서 규칙은 [데이터베이스 16장](/study/database/16-index-strategy)에서 다룬다.
:::

세 인덱스를 한 그림으로 비교하면 다음과 같다.

![is_deleted 단독 인덱스, MySQL 복합 인덱스, PostgreSQL 부분 인덱스 비교](/images/study-db-optimization/05-index-options-light.png)
![is_deleted 단독 인덱스, MySQL 복합 인덱스, PostgreSQL 부분 인덱스 비교](/images/study-db-optimization/05-index-options-dark.png)

| 인덱스 | DBMS | `is_deleted = false AND user_id = 100` | 비고 |
|---|---|---|---|
| is_deleted 단독 | 둘 다 | 거의 전부 읽음 | 삭제 행만 찾는 배치에는 쓸모 있음 |
| (is_deleted, user_id) 또는 (user_id, is_deleted) | 둘 다 | 97행 | MySQL의 기본 해법 |
| 부분 인덱스 (user_id) WHERE is_deleted = false | PostgreSQL | 97행 | 삭제가 쌓일수록 크기 이득이 크다 |

## 4. 유니크 제약과 Soft Delete: 탈퇴한 회원의 이메일로 다시 가입하기

면접에서 자주 나오는 문제다. 회원 테이블의 email에 유니크 제약(UNIQUE, 같은 값이 두 번 들어가지 못하게 막는 규칙)을 걸어 두었는데, 회원 탈퇴를 Soft Delete로 처리하면 탈퇴한 사람이 같은 이메일로 다시 가입할 수 없다. 이 절에서는 문제를 재현하고, DBMS마다 가능한 해결책을 실제로 실행해 본다. UNIQUE 제약 자체는 [데이터베이스 3장](/study/database/03-ddl-dcl)에서 다룬다.

### 4.1 문제 재현

회원 테이블 `users`는 `deleted_at`만으로 탈퇴를 표시한다. NULL이면 활성 회원, 값이 있으면 그 시각에 탈퇴한 회원이다.

```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY,
  email VARCHAR(200) NOT NULL UNIQUE,
  deleted_at DATETIME NULL
);

INSERT INTO users VALUES (1, 'kim@example.com', NULL);   -- 가입
UPDATE users SET deleted_at = NOW() WHERE id = 1;          -- 탈퇴(Soft Delete)
INSERT INTO users VALUES (2, 'kim@example.com', NULL);   -- 같은 이메일로 재가입
```

MySQL 8.4에서 마지막 INSERT는 다음 오류로 실패한다.

```text
ERROR 1062 (23000): Duplicate entry 'kim@example.com' for key 'users.email'
```

PostgreSQL 18(`deleted_at TIMESTAMP`)도 마찬가지다.

```text
ERROR:  duplicate key value violates unique constraint "users_email_key"
DETAIL:  Key (email)=(kim@example.com) already exists.
```

이유는 간단하다. UNIQUE 제약은 테이블의 모든 행을 검사하는데, 탈퇴한 1번 행이 여전히 테이블에 있고 이메일을 쥐고 있기 때문이다. 우리가 원하는 규칙은 "모든 행에서 유일"이 아니라 "활성 회원끼리만 유일"이다.

![일반 UNIQUE와 부분 유니크 인덱스에서 재가입이 어떻게 처리되는지 비교](/images/study-db-optimization/05-unique-conflict-light.png)
![일반 UNIQUE와 부분 유니크 인덱스에서 재가입이 어떻게 처리되는지 비교](/images/study-db-optimization/05-unique-conflict-dark.png)

### 4.2 해결 1: PostgreSQL 부분 유니크 인덱스

3.2절의 부분 인덱스에 UNIQUE를 붙이면 "조건에 맞는 행끼리만 유일"을 검사한다. 활성 회원만 담는 유니크 인덱스를 만든다.

```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY,
  email VARCHAR(200) NOT NULL,
  deleted_at TIMESTAMP NULL
);
CREATE UNIQUE INDEX uq_users_email_active ON users (email) WHERE deleted_at IS NULL;

INSERT INTO users VALUES (1, 'kim@example.com', NULL);
UPDATE users SET deleted_at = NOW() WHERE id = 1;
INSERT INTO users VALUES (2, 'kim@example.com', NULL);   -- 재가입: 성공
INSERT INTO users VALUES (3, 'kim@example.com', NULL);   -- 활성 회원 중복: 실패
```

재가입은 성공하고, 활성 회원끼리의 중복은 여전히 막는다.

```text
ERROR:  duplicate key value violates unique constraint "uq_users_email_active"
DETAIL:  Key (email)=(kim@example.com) already exists.
```

| id | email | deleted_at |
|---|---|---|
| 1 | kim@example.com | 2026-11-03 08:27:59.135359 |
| 2 | kim@example.com | NULL |

가장 깔끔한 해법이라 PostgreSQL을 쓴다면 이 방법을 먼저 고른다.

### 4.3 해결 2: MySQL 함수 인덱스 또는 생성 컬럼

MySQL에는 부분 인덱스가 없다. 대신 UNIQUE의 성질 하나를 이용한다. <strong>UNIQUE 인덱스는 NULL을 여러 개 허용한다.</strong> NULL은 "모르는 값"이라서 NULL끼리는 같다고 보지 않기 때문이다. 그러니 "활성 회원이면 email, 탈퇴 회원이면 NULL"인 값을 만들어 거기에 UNIQUE를 걸면 된다.

MySQL 8.0.13부터는 식(expression)에 바로 인덱스를 거는 함수 인덱스(functional key part)를 쓸 수 있다. 4.1절의 테이블을 고쳐 보자.

```sql
ALTER TABLE users DROP INDEX email,
  ADD UNIQUE INDEX uq_users_email_active ((CASE WHEN deleted_at IS NULL THEN email END));
```

- `DROP INDEX email`: 원래의 UNIQUE(email) 인덱스를 지운다(MySQL은 컬럼 이름을 인덱스 이름으로 썼다).
- `CASE WHEN deleted_at IS NULL THEN email END`: 활성 회원이면 email, 아니면 NULL이 되는 식이다.
- 식을 괄호로 한 번 더 감싸야 함수 인덱스로 인식한다.

같은 순서로 실행한 결과다. 재가입(2번)은 성공했고, 2번이 활성인 동안 3번이 같은 이메일로 가입하려 하자 막혔다.

```text
ERROR 1062 (23000): Duplicate entry 'kim@example.com' for key 'users.uq_users_email_active'
```

| id | email | deleted_at |
|---|---|---|
| 1 | kim@example.com | 2026-11-03 08:27:33 |
| 2 | kim@example.com | NULL |

2번까지 탈퇴한 뒤에는 3번이 같은 이메일로 가입할 수 있었다. 탈퇴 행이 몇 개든 모두 NULL로 계산되어 서로 부딪히지 않는다.

MySQL 5.7부터 있는 생성 컬럼(Generated Column, 다른 컬럼 값으로 자동 계산되는 컬럼)으로도 같은 일을 할 수 있다. 계산된 값이 테이블에 보여서 확인하기 쉽다.

```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY,
  email VARCHAR(200) NOT NULL,
  deleted_at DATETIME NULL,
  active_email VARCHAR(200) AS (IF(deleted_at IS NULL, email, NULL)) VIRTUAL,
  UNIQUE KEY uq_users_active_email (active_email)
);
```

1번이 탈퇴하고 2번이 재가입한 상태다. 3번의 중복 가입은 같은 `ERROR 1062`로 막혔다.

| id | email | deleted_at | active_email |
|---|---|---|---|
| 1 | kim@example.com | 2026-11-03 08:27:44 | NULL |
| 2 | kim@example.com | NULL | kim@example.com |

### 4.4 해결 3: deleted_at을 유니크 키에 넣기와 NULL 함정

가장 많이 떠올리는 방법은 유니크 키에 deleted_at을 함께 넣는 것이다. 탈퇴한 행은 deleted_at 값이 있으니 새 행(deleted_at NULL)과 다른 키가 된다는 생각이다.

```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY,
  email VARCHAR(200) NOT NULL,
  deleted_at TIMESTAMP NULL,
  UNIQUE (email, deleted_at)
);

INSERT INTO users VALUES (1, 'kim@example.com', NULL);
INSERT INTO users VALUES (2, 'kim@example.com', NULL);   -- 활성 회원 중복
```

재가입은 된다. 그런데 활성 회원끼리의 중복도 그냥 들어간다. MySQL 8.4와 PostgreSQL 18 모두 두 INSERT가 성공했다.

| id | email | deleted_at |
|---|---|---|
| 1 | kim@example.com | NULL |
| 2 | kim@example.com | NULL |

4.3절에서 이용한 성질이 여기서는 독이 된다. 활성 회원은 deleted_at이 모두 NULL이고, NULL끼리는 같다고 보지 않으므로 (kim@example.com, NULL) 두 개가 "서로 다른 키"로 통과한다. 고치는 방법은 DBMS마다 다르다.

PostgreSQL 15부터는 NULL끼리도 같다고 보라는 `NULLS NOT DISTINCT` 옵션이 있다.

```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY,
  email VARCHAR(200) NOT NULL,
  deleted_at TIMESTAMP NULL,
  UNIQUE NULLS NOT DISTINCT (email, deleted_at)
);
```

이제 활성 회원 중복은 막히고, 탈퇴 뒤 재가입은 된다.

```text
ERROR:  duplicate key value violates unique constraint "users_email_deleted_at_key"
DETAIL:  Key (email, deleted_at)=(kim@example.com, null) already exists.
```

| id | email | deleted_at |
|---|---|---|
| 1 | kim@example.com | 2026-11-03 08:27:59.138636 |
| 2 | kim@example.com | NULL |

MySQL에는 이 옵션이 없다. deleted_at에 NULL 대신 "탈퇴하지 않음"을 뜻하는 고정값을 넣어 NULL을 없앤다.

```sql
CREATE TABLE users (
  id BIGINT PRIMARY KEY,
  email VARCHAR(200) NOT NULL,
  deleted_at DATETIME NOT NULL DEFAULT '1970-01-01 00:00:00',
  UNIQUE KEY uq_users_email_deleted (email, deleted_at)
);
```

활성 회원은 모두 deleted_at이 `1970-01-01 00:00:00`이라 서로 부딪힌다(`ERROR 1062 ... Duplicate entry 'kim@example.com-1970-01-01 00:00:00'`). 1번이 탈퇴해 deleted_at이 실제 시각으로 바뀐 뒤에는 2번이 가입할 수 있었다.

| id | email | deleted_at |
|---|---|---|
| 2 | kim@example.com | 1970-01-01 00:00:00 |
| 1 | kim@example.com | 2026-11-03 08:27:44 |

이 방법은 "활성 회원" 조건이 `deleted_at IS NULL`에서 `deleted_at = '1970-01-01 00:00:00'`으로 바뀌어 쿼리가 덜 자연스럽다. 같은 이메일이 같은 초에 두 번 탈퇴하면 부딪히는 이론상의 빈틈도 있다. MySQL이라면 4.3절의 함수 인덱스가 더 깔끔하다.

### 4.5 그 밖의 방법과 정리

DB 기능 말고 데이터 흐름을 바꾸는 방법도 있다.

- 탈퇴 회원을 별도 테이블(예: `deleted_users`)로 옮기고 원본에서는 물리 삭제한다. 원본에는 활성 회원만 남으므로 평범한 UNIQUE(email)로 충분하다.
- 탈퇴할 때 email 값을 NULL로 지운다. UNIQUE는 NULL을 여러 개 허용하므로 충돌이 사라지고, 7절의 개인정보 파기와도 맞아떨어진다.

| 방법 | PostgreSQL | MySQL(InnoDB) | 비고 |
|---|---|---|---|
| 부분 유니크 인덱스 (WHERE deleted_at IS NULL) | 가능 | 불가 | 가장 깔끔하다 |
| 함수 인덱스로 탈퇴 행을 NULL로 | 가능(식 인덱스) | 8.0.13부터 | UNIQUE가 NULL을 여러 개 허용하는 성질을 이용 |
| 생성 컬럼 + UNIQUE | 가능 | 5.7부터 | 계산된 값이 보여 확인하기 쉽다 |
| UNIQUE(email, deleted_at) | 15부터 `NULLS NOT DISTINCT`를 붙여야 안전 | deleted_at을 NOT NULL 고정값으로 | 그냥 쓰면 활성 중복을 못 막는다 |
| 탈퇴 회원을 다른 테이블로 옮김 | 가능 | 가능 | 원본은 평범한 UNIQUE로 충분 |
| 탈퇴 시 email을 NULL로 | 가능 | 가능 | 개인정보 파기와 함께 처리 |

::: warning 파티션 테이블에서는 전체 유니크를 걸기 어렵다
6절의 파티셔닝을 쓰면 PostgreSQL과 MySQL 모두 유니크 키와 기본 키(PK)에 파티션 키 컬럼을 포함해야 한다. 날짜로 나눈 테이블에서 "모든 파티션에 걸쳐 email이 유일"하다는 제약은 걸 수 없다는 뜻이다. MySQL은 파티션 컬럼이 빠진 기본 키로 파티션 테이블을 만들면 `ERROR 1503 (HY000): A PRIMARY KEY must include all columns in the table's partitioning function`으로 거부했다. 회원처럼 유일성이 중요한 테이블은 날짜 파티셔닝 대상으로 잘 맞지 않는다.
:::

## 5. JPA로 Soft Delete 자동화하기

2절에서 조건 누락을 막는 가장 좋은 방법은 ORM이 조건을 자동으로 붙이게 하는 것이라고 했다. 이 절에서는 자바 진영에서 가장 많이 쓰는 JPA(Hibernate)로 그 방법을 살펴보고, 자동화가 걸러 내지 못하는 빈틈을 실제 SQL 로그로 확인한다.

용어부터 정리한다. JPA(Jakarta Persistence API)는 자바 객체와 테이블을 이어 주는 ORM(객체와 관계형 테이블을 자동으로 연결해 주는 도구)의 표준이고, Hibernate는 그 표준을 구현한 대표 라이브러리다. Spring Data JPA는 그 위에서 `save()`, `delete()` 같은 메서드를 자동으로 만들어 주는 리포지토리(repository) 기능이다. 엔티티(entity)는 테이블 행 하나에 대응하는 자바 객체다. JPA를 처음 본다면 [3장 N+1 쿼리 문제](/study/db-optimization/03-n-plus-one)를 먼저 읽으면 좋다.

이 절의 SQL 로그는 Hibernate 6.4.4와 PostgreSQL 18.6으로 실제로 실행해 Hibernate가 보낸 SQL을 그대로 옮긴 것이다. 스프링 부트와 같은 이름 규칙(`deletedAt` 필드를 `deleted_at` 컬럼으로)을 켰다.

### 5.1 @SQLDelete + @Where 조합

JPA에서 엔티티에 `@SQLDelete`와 `@Where` 어노테이션을 사용하면, 삭제 조건 추가를 자동화할 수 있다.

```java
@Entity
@Table(name = "orders")
@SQLDelete(sql = "UPDATE orders SET is_deleted = true, deleted_at = NOW() WHERE id = ?")
@Where(clause = "is_deleted = false")
public class Order {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private Long userId;

    @Column(name = "is_deleted")
    private boolean deleted = false;

    private LocalDateTime deletedAt;
}
```

- `@SQLDelete`: `repository.delete(order)` 호출 시 실제 DELETE 대신 지정한 UPDATE 문이 실행된다. 맨 끝 `?` 자리에 엔티티의 id가 들어간다.
- `@Where`: 이 엔티티를 조회하는 모든 JPQL/HQL에 자동으로 `is_deleted = false` 조건이 추가된다. JPQL은 테이블 대신 엔티티를 대상으로 쓰는 JPA의 쿼리 언어이고, HQL은 Hibernate의 같은 언어다.

### 5.2 Hibernate 6.3부터는 @SQLRestriction

`@Where`는 Hibernate 6.3부터 폐기 예정(deprecated)이다. 공식 API 문서는 대신 `@SQLRestriction`을 쓰라고 안내한다. 실제로 6.4.4에서 `@Where`를 쓰면 컴파일할 때 다음 경고가 나온다.

```text
warning: [deprecation] Where in org.hibernate.annotations has been deprecated
```

`@Where`도 아직 같은 동작을 하지만(실험 결과 같았다), 새 코드는 다음처럼 쓴다. 스프링 부트 3.2 이상처럼 Hibernate 6.3 이상을 쓰는 환경이 대상이다.

```java
@Entity
@Table(name = "orders")
@SQLDelete(sql = "UPDATE orders SET is_deleted = true, deleted_at = NOW() WHERE id = ?")
@SQLRestriction("is_deleted = false")   // Hibernate 6.3부터 @Where 대신 쓴다
public class Order {
    // 필드는 위와 같다
}
```

이 엔티티로 주문 4건(사용자 100이 3건, 200이 1건)을 넣고 몇 가지 동작을 실행했을 때 Hibernate가 보낸 SQL은 다음과 같다.

```text
-- 1) 한 건 삭제: em.remove(order), Spring Data의 orderRepository.delete(order)
select o1_0.id,o1_0.is_deleted,o1_0.deleted_at,o1_0.user_id from orders o1_0 where o1_0.id=? and (o1_0.is_deleted = false)
UPDATE orders SET is_deleted = true, deleted_at = NOW() WHERE id = ?

-- 2) JPQL 조회: select o from Order o where o.userId = 100  -> 결과 2건
select o1_0.id,o1_0.is_deleted,o1_0.deleted_at,o1_0.user_id from orders o1_0 where (o1_0.is_deleted = false) and o1_0.user_id=100

-- 3) 지운 주문을 id로 찾기: em.find(Order.class, 1L)  -> 결과 null
select o1_0.id,o1_0.is_deleted,o1_0.deleted_at,o1_0.user_id from orders o1_0 where o1_0.id=? and (o1_0.is_deleted = false)

-- 4) 네이티브 SQL: select count(*) from orders  -> 결과 4 (지운 행도 셈)
select count(*) from orders
```

1번은 `DELETE` 대신 `@SQLDelete`의 UPDATE가 나갔다. 2번과 3번은 조회 조건이 자동으로 붙었다. 4번처럼 직접 쓴 네이티브 SQL에는 아무것도 붙지 않는다. 네이티브 SQL은 Hibernate가 내용을 고치지 않고 그대로 보내기 때문이다.

### 5.3 벌크 삭제 함정: 어떤 메서드가 UPDATE로 바뀌나

`@SQLDelete`는 엔티티 하나를 지우는 동작(`remove`)에만 적용된다. 한 문장으로 여러 행을 지우는 JPQL 벌크 DELETE는 `@SQLDelete`를 거치지 않고 실제 DELETE가 실행된다.

여기서 흔한 오해가 하나 있다. Spring Data JPA의 `deleteAll(orders)`는 이름 때문에 벌크 삭제처럼 보이지만, 내부에서 `delete()`를 한 건씩 부른다(Spring Data JPA의 `SimpleJpaRepository` 소스). 그래서 `@SQLDelete`가 적용된다. 진짜 벌크는 이름에 `InBatch`가 붙은 메서드와 `@Query`로 직접 쓴 DELETE다.

```java
// @SQLDelete 적용됨 (단건 삭제)
orderRepository.delete(order);

// @SQLDelete 적용됨: 내부에서 delete()를 한 건씩 부른다 (UPDATE가 건수만큼 나간다)
orderRepository.deleteAll(orders);

// @SQLDelete 미적용 (벌크 삭제) - 실제 DELETE 실행됨
orderRepository.deleteAllInBatch(orders); // 주의 필요

// 벌크 논리 삭제는 별도 쿼리를 작성해야 한다
@Modifying
@Query("UPDATE Order o SET o.deleted = true, o.deletedAt = :now WHERE o.id IN :ids")
void softDeleteByIds(@Param("ids") List<Long> ids, @Param("now") LocalDateTime now);
```

Spring Data JPA의 삭제 메서드를 정리하면 다음과 같다.

| 메서드 | 실제 동작 | @SQLDelete |
|---|---|---|
| `delete(entity)`, `deleteById(id)` | 한 건 remove | 적용 |
| `deleteAll(엔티티 목록)`, `deleteAll()`, `deleteAllById(id 목록)` | 한 건씩 반복해서 remove | 적용(UPDATE가 건수만큼) |
| 이름으로 만든 삭제 메서드 `deleteByUserId(...)` | 조회한 뒤 한 건씩 remove | 적용 |
| `deleteAllInBatch(...)`, `deleteAllByIdInBatch(...)` | JPQL 벌크 DELETE 한 문장 | 미적용 |
| `@Modifying @Query("delete from Order o ...")` | JPQL 벌크 DELETE 한 문장 | 미적용 |
| `@Query(nativeQuery = true)`로 쓴 DELETE | 네이티브 SQL 그대로 | 미적용 |

실험에서도 같았다. JPQL 벌크 DELETE는 진짜 DELETE를 보냈고 행이 4개에서 3개로 줄었다. `@SQLRestriction` 조건이 붙어 "아직 삭제되지 않은 행"만 지운다는 점은 눈여겨볼 만하다.

```text
-- JPQL 벌크 DELETE: delete from Order o where o.id = :id
delete from orders where id=? and (orders.is_deleted = false)

-- deleteAll(목록)과 같은 동작: 조회한 엔티티를 하나씩 remove (2건)
UPDATE orders SET is_deleted = true, deleted_at = NOW() WHERE id = ?
UPDATE orders SET is_deleted = true, deleted_at = NOW() WHERE id = ?

-- 위 softDeleteByIds의 JPQL 벌크 UPDATE (2건)
update orders set is_deleted=true,deleted_at=? where id in (?,?) and (orders.is_deleted = false)
```

`deleteAll(목록)`은 안전하지만 1만 건이면 UPDATE도 1만 번 나간다. 많이 지울 때는 마지막 `softDeleteByIds`처럼 UPDATE 한 문장으로 처리한다. 이렇게 `@Modifying`으로 실행한 벌크 쿼리는 영속성 컨텍스트(JPA가 읽어 온 엔티티를 메모리에 들고 있는 1차 캐시)를 거치지 않는다. 그래서 이미 읽어 둔 엔티티는 옛 값을 들고 있을 수 있다. Spring Data JPA 문서는 이럴 때 `@Modifying(clearAutomatically = true)`로 실행 뒤 영속성 컨텍스트를 비우라고 안내한다.

### 5.4 글로벌 필터 패턴

Hibernate Filter를 사용하면 `@Where`보다 유연하게 조건을 제어할 수 있다. 필터를 활성화/비활성화할 수 있어 관리자 기능처럼 삭제된 데이터도 조회해야 하는 경우에 유용하다.

```java
@Entity
@FilterDef(name = "deletedFilter", parameters = @ParamDef(name = "isDeleted", type = Boolean.class))
@Filter(name = "deletedFilter", condition = "is_deleted = :isDeleted")
public class Order { ... }

// 필터 활성화 (삭제된 데이터 제외)
Session session = entityManager.unwrap(Session.class);
session.enableFilter("deletedFilter").setParameter("isDeleted", false);
```

- `@FilterDef`: 필터의 이름과 매개변수(여기서는 Boolean 하나)를 정의한다.
- `@Filter`: 이 엔티티를 조회할 때 붙일 SQL 조건이다. `:isDeleted` 자리에 매개변수 값이 들어간다.
- `enableFilter(...)`: 이 세션(DB와의 작업 단위)에서 필터를 켠다. 켜지 않으면 조건이 붙지 않는다.

`@SQLRestriction`은 항상 붙고 끌 수 없지만, 필터는 요청마다 켜고 끌 수 있다. 실험 결과는 다음과 같다(살아 있는 주문 1건, 삭제된 주문 1건).

```text
-- 필터를 켜지 않은 JPQL 조회 -> 2건
select of1_0.id,of1_0.is_deleted,of1_0.user_id from orders_f of1_0

-- 필터를 켠 JPQL 조회 -> 1건
select of1_0.id,of1_0.is_deleted,of1_0.user_id from orders_f of1_0 where of1_0.is_deleted = ?

-- 필터를 켠 채 삭제된 주문을 em.find로 찾기 -> 찾아짐 (deleted=true)
select of1_0.id,of1_0.is_deleted,of1_0.user_id from orders_f of1_0 where of1_0.id=?
```

마지막 결과가 함정이다. 필터는 JPQL 같은 조회 쿼리에만 붙고, id로 한 건을 찾는 `find()`에는 붙지 않는다. 5.2절의 `@SQLRestriction`은 `find()`에도 붙었던 것과 다르다. Hibernate 6.6부터는 `@FilterDef(applyToLoadByKey = true)`로 id 조회에도 필터를 적용하는 옵션이 생겼지만 아직 실험 단계 기능이다. 필터는 조회 조건만 바꿀 뿐 삭제를 UPDATE로 바꾸지는 않으므로, 삭제 처리는 `@SQLDelete`와 함께 쓴다.

### 5.5 Hibernate 6.4의 @SoftDelete (심화)

::: info 처음 읽는다면
이 절은 최신 Hibernate의 새 기능을 소개하는 세부다. 처음에는 건너뛰고 6절로 가도 된다.
:::

Hibernate 6.4부터는 Soft Delete 전용 어노테이션 `@SoftDelete`가 생겼다. 공식 문서는 그전까지 필터, `@Where`, 삭제 이벤트 처리를 조합해 직접 만들어야 했던 일을 한 번에 지원한다고 설명한다. 아직 `@Incubating`(앞으로 바뀔 수 있는 실험 단계) 표시가 붙어 있다.

```java
@Entity
@Table(name = "orders_s")
@SoftDelete   // Hibernate 6.4부터. 기본값은 deleted 컬럼(true면 삭제됨)
public class OrderS {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private Long userId;
}
```

컬럼을 직접 선언하지 않아도 Hibernate가 `deleted` 컬럼을 관리한다. 실험에서 Hibernate가 보낸 SQL은 다음과 같다.

```text
-- 한 건 삭제: em.remove(order)
update orders_s set deleted=true where id=? and deleted=false

-- JPQL 조회 -> 3건 중 2건
select os1_0.id,os1_0.user_id from orders_s os1_0 where os1_0.deleted=false

-- JPQL 벌크 DELETE: delete from OrderS o where o.id = :id  -> UPDATE로 바뀜
update orders_s set deleted=true where id=? and deleted=false
```

`@SQLDelete`와 가장 큰 차이는 마지막 줄이다. JPQL 벌크 DELETE까지 UPDATE로 바꿔 준다. `strategy` 속성으로 방식을 고를 수 있다. 기본값 `DELETED`는 true가 삭제, `ACTIVE`는 반대로 true가 활성이다. Hibernate 7.0부터는 삭제 시각을 기록하는 `TIMESTAMP` 방식도 생겼다. 공식 문서에 따르면 `@OneToMany` 연관 관계에는 붙일 수 없다.

| 방법 | 한 건 삭제 | JPQL 조회 | `find()` | JPQL 벌크 DELETE | 네이티브 SQL |
|---|---|---|---|---|---|
| `@SQLDelete` + `@SQLRestriction`(또는 `@Where`) | UPDATE | 조건 자동 | 조건 적용 | 진짜 DELETE | 조건 없음 |
| Hibernate Filter | 필터는 조회 전용 | 켰을 때만 | 적용 안 됨(6.6 옵션 제외) | 필터는 조회 전용 | 조건 없음 |
| `@SoftDelete` (6.4부터) | UPDATE | 조건 자동 | 조건 적용 | UPDATE로 바뀜 | 조건 없음 |

어떤 방법이든 네이티브 SQL은 직접 조건을 써야 한다는 점은 같다.

## 6. 오래된 데이터 아카이빙

Soft Delete한 행은 휴지통에 쌓인다. 휴지통을 비우지 않으면 테이블과 인덱스가 계속 커지고, 백업과 복구 시간도 늘어난다. 이 절에서는 오래된 데이터를 운영 테이블에서 치우는 두 가지 방법(배치 이관, 파티션)을 실행해 보고, 왜 파티션이 압도적으로 빠른지 본다.

### 6.1 오래된 데이터 이관 전략

논리 삭제 데이터가 누적되면 테이블 크기가 계속 커진다. 조회 성능 저하와 인덱스 비대화를 막기 위해 오래된 데이터를 별도 저장소로 이관하는 아카이빙이 필요하다. 아카이빙 대상은 Soft Delete한 행만이 아니다. 몇 년 지난 주문처럼 살아 있지만 거의 조회되지 않는 행도 대상이 된다.

치우는 방법은 두 갈래다.

1. 배치 이관: 주기적으로 도는 작업(배치)이 오래된 행을 아카이브 테이블로 복사하고 원본에서 지운다.
2. 파티션: 처음부터 테이블을 기간별 조각으로 나눠 두고, 오래된 조각을 통째로 떼어 낸다.

### 6.2 배치 이관: INSERT ... SELECT 후 DELETE

일반적인 이관 방법은 배치 잡으로 오래된 데이터를 아카이브 테이블에 INSERT하고 원본에서 DELETE하는 것이다. 예제 입력은 다음 다섯 행이다. 실행 시각이 2026-11-03이므로 6개월 전 기준선은 2026-05-03이다.

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 40 | 100 | 15000 | f | NULL |
| 41 | 100 | 32000 | t | 2026-01-15 10:00:00 |
| 42 | 100 | 8000 | t | 2026-10-20 09:30:00 |
| 43 | 200 | 21000 | t | 2025-12-01 18:00:00 |
| 44 | 200 | 12000 | f | NULL |

다음은 PostgreSQL 문법이다. 6개월 이상 지난 Soft Delete 행(41, 43)을 옮긴다.

```sql
-- 아카이브 테이블 생성
CREATE TABLE orders_archive (LIKE orders);

-- 6개월 이상 된 논리 삭제 데이터 이관
INSERT INTO orders_archive
SELECT * FROM orders
WHERE is_deleted = true AND deleted_at < NOW() - INTERVAL '6 months';

DELETE FROM orders
WHERE is_deleted = true AND deleted_at < NOW() - INTERVAL '6 months';
```

- `CREATE TABLE orders_archive (LIKE orders)`: orders와 같은 컬럼 구조의 빈 테이블을 만든다. PostgreSQL은 `LIKE`를 괄호 안에 쓴다. 기본값과 인덱스까지 복사하려면 `(LIKE orders INCLUDING ALL)`처럼 쓴다.
- `INSERT INTO ... SELECT ...`: SELECT 결과를 그대로 다른 테이블에 넣는다.
- `NOW() - INTERVAL '6 months'`: 지금부터 6개월 전 시각이다.

두 문장을 한 트랜잭션(`BEGIN` ... `COMMIT`)으로 묶어 실행한 결과다.

`orders` (남은 행)

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 40 | 100 | 15000 | f | NULL |
| 42 | 100 | 8000 | t | 2026-10-20 09:30:00 |
| 44 | 200 | 12000 | f | NULL |

`orders_archive` (옮겨진 행)

| id | user_id | amount | is_deleted | deleted_at |
|---|---|---|---|---|
| 41 | 100 | 32000 | t | 2026-01-15 10:00:00 |
| 43 | 200 | 21000 | t | 2025-12-01 18:00:00 |

42번은 지운 지 6개월이 안 되어 남았다. MySQL에서는 문법이 조금 다르다. `CREATE TABLE ... LIKE`는 괄호 없이 쓰고, 기간은 `INTERVAL 6 MONTH`로 쓴다(MySQL에서 `INTERVAL '6 months'`는 문법 오류가 난다). 기준 시각을 변수에 담아 두 문장이 같은 값을 쓰게 한다.

```sql
CREATE TABLE orders_archive LIKE orders;

SET @cutoff = NOW() - INTERVAL 6 MONTH;
START TRANSACTION;
INSERT INTO orders_archive
SELECT * FROM orders
WHERE is_deleted = true AND deleted_at < @cutoff;
DELETE FROM orders
WHERE is_deleted = true AND deleted_at < @cutoff;
COMMIT;
```

MySQL 8.4에서도 같은 다섯 행으로 실행해 41, 43이 옮겨지고 40, 42, 44가 남았다(`@cutoff`는 2026-05-03 08:28:40).

::: warning 두 문장 사이에 기준선이 움직이면 행이 사라진다
INSERT와 DELETE가 다른 시각을 기준으로 하면, 그 사이에 6개월 경계를 넘은 행은 아카이브에 복사되지 않은 채 원본에서 지워진다. 그래서 두 문장을 한 트랜잭션에 넣고 기준 시각을 고정한다. DBMS마다 `NOW()`의 뜻이 다른 점도 알아 둔다. 실제로 확인한 결과는 다음과 같다.

| | 트랜잭션 안에서 1.1초 쉬고 다시 `NOW()` |
|---|---|
| PostgreSQL 18 | 같은 값(08:28:27.361313). `now()`는 트랜잭션 시작 시각이다 |
| MySQL 8.4 | 다른 값(08:28:28 → 08:28:30). `NOW()`는 문장 시작 시각이다 |

PostgreSQL은 한 트랜잭션 안의 `NOW()`가 같은 값이라 위 예제가 안전하다. MySQL은 문장마다 값이 달라지므로 `@cutoff`처럼 변수로 고정한다.
:::

PostgreSQL은 지우면서 지운 행을 돌려받는 `DELETE ... RETURNING`이 있어, 옮기기를 한 문장으로 쓸 수도 있다. 지운 행이 그대로 INSERT로 넘어가므로 두 문장의 조건이 어긋날 여지가 없다.

```sql
WITH moved AS (
    DELETE FROM orders
    WHERE is_deleted = true AND deleted_at < NOW() - INTERVAL '6 months'
    RETURNING *
)
INSERT INTO orders_archive SELECT * FROM moved;
```

같은 입력에서 orders에 3행, orders_archive에 2행이 남아 결과가 같았다. `WITH ... AS (...)`는 쿼리 안에서 임시 결과에 이름을 붙이는 CTE(Common Table Expression) 문법이다.

### 6.3 많이 지울 때는 나눠서 지운다 (심화)

::: info 처음 읽는다면
이 절은 수백만 행 이상을 배치로 지울 때 필요한 운영 세부다. 처음에는 건너뛰고 6.4절로 가도 된다.
:::

수백만 행을 DELETE 한 문장으로 지우면 트랜잭션 하나가 오래 돈다. 그동안 지우는 행마다 락(lock, 잠금)이 잡혀 다른 쓰기가 기다리고, 언두 로그(롤백에 쓰려고 바꾸기 전 값을 남기는 로그)와 리두 로그·WAL(장애 복구를 위해 변경 내용을 먼저 적어 두는 로그)이 크게 쌓이고, 레플리카(복제본)가 그만큼 늦게 따라온다. MySQL 공식 문서는 `DELETE ... WHERE`가 검색하며 만나는 모든 레코드에 배타적 넥스트 키 락을 걸고, 알맞은 인덱스가 없어 테이블 전체를 훑으면 테이블의 모든 행이 잠겨 다른 사용자의 INSERT까지 막힌다고 설명한다(락은 [데이터베이스 20장](/study/database/20-lock-mvcc), 복제는 [데이터베이스 22장](/study/database/22-connection-partition-replication)).

그래서 1,000행 정도씩 나눠 지우고, 지운 행이 0이 될 때까지 반복한다. MySQL은 DELETE에 `LIMIT`을 바로 쓸 수 있다.

```sql
-- MySQL: 한 번에 최대 1000행. 영향받은 행이 0이 될 때까지 반복한다
DELETE FROM orders
WHERE is_deleted = true AND deleted_at < @cutoff
ORDER BY id
LIMIT 1000;
```

PostgreSQL의 DELETE에는 `LIMIT`이 없으므로 지울 id를 서브쿼리로 고른다. 2,500행을 넣고 한 번 실행하니 1,500행이 남았다.

```sql
-- PostgreSQL: 지울 id 1000개를 먼저 고른다
DELETE FROM orders
WHERE id IN (
    SELECT id FROM orders
    WHERE is_deleted = true AND deleted_at < NOW() - INTERVAL '6 months'
    ORDER BY id
    LIMIT 1000
);
```

조건 컬럼(`deleted_at`)에 인덱스가 없으면 반복할 때마다 테이블을 훑으므로, 이런 배치에는 3.1절의 "삭제 행을 찾는 인덱스"가 쓸모 있다.

### 6.4 DROP PARTITION으로 공간 즉시 회수

파티션 테이블을 사용하면 아카이빙을 훨씬 효율적으로 처리할 수 있다. 파티셔닝(partitioning)은 큰 테이블 하나를 기준 값(여기서는 날짜)에 따라 여러 조각으로 나눠 저장하되, 쿼리할 때는 하나의 테이블처럼 쓰게 하는 기능이다. 조각 하나를 파티션이라고 부른다([데이터베이스 22장](/study/database/22-connection-partition-replication)).

DELETE는 각 행을 하나씩 처리해 느리고 디스크 공간도 즉시 반환되지 않는다. 반면 DROP PARTITION은 파티션 전체를 O(1)로 삭제하며 공간을 즉시 회수한다. O(1)은 "행 수와 관계없이 거의 일정한 시간"이라는 뜻이다. 파티션 하나는 디스크에서 별도의 파일이므로, 행을 하나씩 건드리지 않고 파일을 통째로 지우고 테이블 정의(메타데이터)만 고치면 된다.

```sql
-- 날짜 기반 파티셔닝으로 orders 테이블 생성 (PostgreSQL)
CREATE TABLE orders (
    id          BIGINT NOT NULL,
    user_id     BIGINT NOT NULL,
    created_at  TIMESTAMP NOT NULL,
    is_deleted  BOOLEAN DEFAULT false
) PARTITION BY RANGE (created_at);

CREATE TABLE orders_2023 PARTITION OF orders
    FOR VALUES FROM ('2023-01-01') TO ('2024-01-01');

CREATE TABLE orders_2024 PARTITION OF orders
    FOR VALUES FROM ('2024-01-01') TO ('2025-01-01');

-- 2023년 데이터 전체를 O(1)로 제거 (공간 즉시 반환)
DROP TABLE orders_2023;
```

- `PARTITION BY RANGE (created_at)`: created_at 값의 범위로 나누겠다는 선언이다.
- `PARTITION OF orders FOR VALUES FROM ... TO ...`: 그 범위를 담당하는 파티션을 만든다. FROM은 포함, TO는 포함하지 않는다.
- PostgreSQL에서 파티션은 그 자체로 테이블이므로 `DROP TABLE`로 지운다. MySQL은 `ALTER TABLE orders DROP PARTITION p2023;`처럼 쓴다.

얼마나 차이 나는지 PostgreSQL 18.6에서 쟀다. 2023년 파티션에 30만 행, 2024년 파티션에 3만 행을 넣은 같은 테이블 두 개를 준비하고, 하나는 2023년 행을 DELETE로, 다른 하나는 2023년 파티션을 `DETACH PARTITION`(파티션을 떼어 내 독립 테이블로 남김)으로 치웠다. DROP도 DETACH처럼 메타데이터만 바꾸는 작업이다.

| 방법 | 걸린 시간(두 번 잼) | 끝난 뒤 2023년 파티션 크기 |
|---|---|---|
| `DELETE ... WHERE created_at < '2024-01-01'` | 약 128ms, 175ms | 17MB 그대로 |
| `ALTER TABLE orders DETACH PARTITION orders_2023` | 약 4.6ms, 3.0ms | 떼어 내 독립 테이블로 남음 |

DELETE 시간은 지우는 행 수에 비례해 늘지만, DETACH와 DROP은 행 수와 거의 관계가 없다.

DELETE 뒤에 공간이 왜 안 줄어드는지도 확인했다. 파티션이 없는 테이블에 33만 행을 넣고 앞쪽 30만 행을 DELETE한 뒤 VACUUM까지 했다. VACUUM은 PostgreSQL에서 지운 행이 차지하던 자리를 재사용할 수 있게 정리하는 작업이다([11장](/study/db-optimization/11-postgresql)).

| 단계 | 행 수 | 테이블 파일 크기 |
|---|---|---|
| 처음 | 330,000 | 19MB |
| DELETE 뒤 | 30,000 | 19MB |
| VACUUM 뒤 | 30,000 | 19MB |

빈자리는 다음 INSERT가 재사용할 뿐 운영체제에 돌려주지 않는다. 파일을 실제로 줄이려면 테이블을 다시 쓰는 `VACUUM FULL`이나 `pg_repack`이 필요하다. 파티션 DROP은 파일 자체를 지우므로 공간이 즉시 돌아온다.

![행 단위 DELETE와 파티션 단위 DROP/DETACH 비교](/images/study-db-optimization/05-delete-vs-drop-light.png)
![행 단위 DELETE와 파티션 단위 DROP/DETACH 비교](/images/study-db-optimization/05-delete-vs-drop-dark.png)

운영에서 알아 둘 점이 세 가지 있다.

- 락: PostgreSQL 공식 문서에 따르면 파티션 `DROP TABLE`과 일반 `DETACH PARTITION`은 부모 테이블에 `ACCESS EXCLUSIVE` 락(가장 강한 락으로, 그동안 그 테이블의 읽기와 쓰기가 모두 기다린다)을 잡는다. 순간이지만 긴 쿼리가 돌고 있으면 그 뒤에서 기다리므로 한가한 시간에 실행한다. PostgreSQL 14부터 있는 `DETACH PARTITION ... CONCURRENTLY`는 더 약한 락(`SHARE UPDATE EXCLUSIVE`)만 잡는다.
- 백업 먼저: 같은 문서는 바로 DROP하기보다 DETACH로 떼어 낸 뒤 `COPY`나 `pg_dump`로 백업하고 지우는 방법을 권한다.
- 파티션 준비: 다음 달 파티션을 미리 만들어 두지 않으면 새 데이터를 넣을 곳이 없어 INSERT가 실패한다. 파티션 생성과 삭제를 배치로 자동화한다.

### 6.5 실무 사례: 주문 이력 아카이빙

대형 이커머스에서 주문 이력은 법적 보존 기간(보통 5년) 이후 아카이빙 대상이 된다. 한국의 전자상거래 등에서의 소비자보호에 관한 법률 시행령(제6조)은 사업자가 보존할 거래 기록과 기간을 다음처럼 정한다.

| 거래 기록 | 보존 기간 |
|---|---|
| 표시·광고에 관한 기록 | 6개월 |
| 계약 또는 청약철회 등에 관한 기록 | 5년 |
| 대금결제 및 재화등의 공급에 관한 기록 | 5년 |
| 소비자의 불만 또는 분쟁처리에 관한 기록 | 3년 |

아래는 실무에서 사용하는 파티션 기반 아카이빙 흐름이다. 주문 테이블을 월별 파티션으로 나눠 두고, 보존 기간이 지난 파티션마다 두 갈래 중 하나를 고른다.

![월별 파티션에서 보존 기간이 지난 파티션을 콜드 스토리지로 옮기거나 DROP하는 흐름](/images/study-db-optimization/05-partition-archiving-light.png)
![월별 파티션에서 보존 기간이 지난 파티션을 콜드 스토리지로 옮기거나 DROP하는 흐름](/images/study-db-optimization/05-partition-archiving-dark.png)

- 콜드 스토리지 필요: 통계나 분석에 계속 써야 하면 저렴한 저장소(콜드 스토리지)로 옮긴다. 예를 들어 AWS의 객체 저장소인 S3에 Parquet(컬럼 단위로 압축해 저장하는 분석용 파일 형식)로 내보내고, 필요할 때 Athena(S3의 파일에 SQL을 바로 실행하는 AWS 서비스)로 조회한다. 운영 DB는 가벼워지고 데이터는 싸게 남는다.
- 법적으로 삭제 가능: 보존 의무가 끝나고 쓸 일도 없으면 `DROP TABLE orders_2024_01`처럼 파티션을 지워 공간을 즉시 반환한다. 이때 그 데이터에 개인정보가 들어 있다면 콜드 스토리지로 옮기는 것이 아니라 파기해야 한다(7절).

파티션 없이 배치 DELETE를 사용하면 수억 건 삭제 시 오래 잡히는 락, 복제 지연, I/O 과부하가 발생할 수 있다. 파티션 기반 설계가 아카이빙을 안전하고 빠르게 만든다. 단, 4.5절의 경고처럼 파티션 테이블은 유니크 제약에 제한이 있고, 파티션 키(created_at)가 없는 쿼리는 모든 파티션을 뒤져야 하므로, 날짜 조건으로 조회하는 이력성 테이블에 잘 맞는다.

## 7. 진짜로 지워야 하는 데이터: 개인정보

지금까지는 "지우지 않고 지우는" 방법을 봤다. 마지막으로 Soft Delete로는 안 되고 정말로 지워야 하는 경우를 짧게 짚는다. 개인정보다.

Soft Delete는 행을 그대로 두므로, 사용자 눈에는 사라졌어도 이름, 이메일, 전화번호가 DB에 남아 있다. 한국의 개인정보 보호법은 이렇게 정한다.

- 제21조 제1항: 보유 기간이 지나거나 처리 목적을 이루는 등 개인정보가 불필요하게 되면 지체 없이 파기해야 한다. 다른 법령에 따라 보존해야 하는 경우는 예외다.
- 제21조 제2항: 파기할 때는 복구하거나 재생할 수 없도록 조치해야 한다.
- 제21조 제3항: 다른 법령 때문에 보존하는 개인정보는 다른 개인정보와 분리해서 저장·관리해야 한다.
- 제36조: 정보주체(그 정보의 주인)는 자기 개인정보의 정정이나 삭제를 요구할 수 있다. 다른 법령이 수집 대상으로 정한 개인정보는 예외다.

EU의 GDPR(일반 개인정보 보호 규정)에도 삭제권(제17조, 흔히 "잊힐 권리")이 있다. 회원 탈퇴를 `deleted_at`만 바꾸는 Soft Delete로 끝내면 이 의무를 지키지 못할 수 있다.

실무에서는 행은 남기되(주문 같은 다른 기록이 참조하므로) 개인을 알아볼 수 있는 컬럼 값을 지우는 방법을 많이 쓴다. PostgreSQL에서 실행해 보자.

```sql
-- 탈퇴: 행은 남기되 개인을 알아볼 수 있는 값은 지운다
UPDATE members
SET email = NULL, name = NULL, phone = NULL, deleted_at = NOW()
WHERE id = 1;
```

탈퇴 전:

| id | email | name | phone | deleted_at |
|---|---|---|---|---|
| 1 | kim@example.com | 김민준 | 010-1234-5678 | NULL |

탈퇴 뒤, 같은 이메일로 2번이 다시 가입한 상태:

| id | email | name | deleted_at |
|---|---|---|---|
| 1 | NULL | NULL | 2026-11-03 08:47:18.876102 |
| 2 | kim@example.com | 김민준 | NULL |

email 컬럼에는 평범한 UNIQUE 제약만 걸려 있었는데도 재가입이 성공했다. 1번의 email이 NULL이 되어 4.3절에서 본 대로 충돌이 사라졌기 때문이다.

정리하면 다음과 같다.

- 법으로 보관할 의무가 없는 개인정보는 탈퇴나 삭제 요청 때 물리 삭제하거나 값을 지운다.
- 거래 기록처럼 다른 법령이 보존을 요구하는 데이터는 6.5절의 기간 동안 다른 개인정보와 분리해 보관하고(아카이브 테이블이나 별도 저장소), 기간이 끝나면 파기한다.
- 백업과 아카이브에 남은 사본을 언제 어떻게 지울지도 정책으로 정해 둔다.

어떤 데이터를 얼마나 보관할지는 서비스와 법령에 따라 다르므로 개인정보 보호 담당자와 함께 정한다. 데이터베이스 보안 전반은 [데이터베이스 23장](/study/database/23-db-security)에서 다룬다.

::: tip 핵심 정리
- 물리 삭제는 행을 없애고, Soft Delete는 `is_deleted`나 `deleted_at` 표시만 바꾼다. Soft Delete는 복구와 감사 추적이 쉬운 대신 모든 조회에 삭제 조건이 필요하다.
- 삭제 조건 누락은 ORM 자동화(`@SQLRestriction`, `@SoftDelete`, Filter)나 뷰로 막고, 네이티브 SQL만 따로 점검한다.
- `is_deleted`는 값이 두 개뿐이라 단독 인덱스는 거의 듣지 않는다. PostgreSQL은 부분 인덱스, MySQL은 자주 쓰는 컬럼과 묶은 복합 인덱스를 쓴다.
- 탈퇴 회원 재가입 충돌은 "활성 행끼리만 유일"을 DB가 검사하게 해서 푼다. `UNIQUE(email, deleted_at)`은 NULL 함정이 있다.
- JPA의 `@SQLDelete`는 한 건 삭제만 UPDATE로 바꾼다. `deleteAllInBatch`와 `@Query` 벌크 DELETE는 진짜 DELETE다.
- 오래된 데이터는 배치 이관(한 트랜잭션, 고정 기준 시각, 나눠 지우기)이나 파티션 DROP/DETACH로 치운다. 보존 기간이 끝난 개인정보는 파기한다.
:::

## 다음 챕터

- 다음: [6장 반정규화 실전: 요약 테이블, 카운터 캐시, JSON 컬럼](/study/db-optimization/06-denormalization)
