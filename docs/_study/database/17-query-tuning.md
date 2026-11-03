---
title: "쿼리 튜닝: 느린 쿼리를 찾고 고치기"
description: "느린 쿼리를 찾고, 실행 계획으로 원인을 읽고, 고친 뒤 다시 재는 튜닝의 전체 흐름을 자주 보는 안티패턴과 MySQL 8.4 실습으로 익힌다."
date: 2026-04-14
tags: [데이터베이스, 쿼리튜닝, 슬로우쿼리, 안티패턴]
prev: /study/database/16-index-strategy
next: /study/database/18-transaction-acid
---

# 쿼리 튜닝: 느린 쿼리를 찾고 고치기

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 느린 쿼리는 어떤 순서로 찾고 고치는가?
느린 쿼리를 모아 우선순위를 정하고, 실행 계획으로 원인을 찾고, 고친 뒤 다시 재서 확인하는 순서를 반복한다.

1. 찾기: MySQL은 슬로우 쿼리 로그(`slow_query_log`, 기준 시간 `long_query_time`)를, PostgreSQL은 `pg_stat_statements`를 쓴다. 한 번 가장 느린 쿼리보다 "호출 수 × 평균 시간"이 큰 쿼리부터 본다.
2. 실행 계획 보기: EXPLAIN으로 type(접근 방식), key(쓴 인덱스), rows(예상 행 수), Extra(정렬, 임시 테이블 등)를 본다.
3. 원인 찾기: 풀 테이블 스캔, 컬럼을 감싼 함수, 타입 불일치, 불필요한 정렬처럼 계획이 나빠진 이유를 찾는다.
4. 고치기: 인덱스를 추가하거나 쿼리를 다시 쓴다.
5. 다시 재기: EXPLAIN ANALYZE와 실제 실행 시간으로 효과를 확인하고, 결과가 같은지도 확인한다. 목표에 못 미치면 2번으로 돌아간다.

면접 팁: "인덱스를 추가한다"에서 끝내지 말고 우선순위를 정하는 기준과 고친 뒤 재서 확인하는 단계까지 말하면 경험이 있어 보인다.
:::

::: details Q2. (기본) 인덱스가 있는데도 인덱스를 못 타는 대표적인 경우는?
컬럼을 가공하는 경우와 비교하는 값의 타입이 컬럼과 다른 경우가 대표적이다. `WHERE YEAR(order_date) = 2024`나 `WHERE price * 1.1 > 10000`처럼 컬럼을 함수나 연산으로 감싸면, 인덱스에는 가공하기 전 값이 정렬돼 있으므로 그 순서를 쓸 수 없다. MySQL EXPLAIN에서 possible_keys가 NULL로 나온다. VARCHAR 컬럼을 숫자와 비교하면(`phone_number = 01012345678`) DBMS가 컬럼 값을 숫자로 바꿔 비교하므로 역시 인덱스를 못 쓴다. 이 밖에 `LIKE '%abc'`처럼 앞에 와일드카드가 붙은 검색, 복합 인덱스의 선두 컬럼이 빠진 조건, 인덱스가 없는 컬럼과 OR로 묶인 조건이 있다. 고치는 원칙은 "컬럼은 그대로 두고 상수 쪽을 바꾼다"이다. `order_date >= '2024-01-01' AND order_date < '2025-01-01'`처럼 범위로 바꾸고, 비교 값의 타입을 컬럼에 맞춘다. MySQL 8.0.13부터는 식 자체에 거는 함수 인덱스도 쓸 수 있다.
:::

::: details Q3. (기본) SELECT *를 쓰지 말라고 하는 이유는?
필요 없는 컬럼까지 읽고 보내느라 자원을 낭비하고, 커버링 인덱스를 쓸 수 없게 만들기 때문이다. 쓰지 않는 컬럼도 디스크에서 읽고, 네트워크로 보내고, 애플리케이션 메모리에 올린다. 긴 TEXT나 BLOB 컬럼이 있으면 그 낭비가 특히 크다. 또 인덱스에 든 컬럼만 조회하면 테이블을 읽지 않고 인덱스만으로 답할 수 있는데(커버링 인덱스), `SELECT *`는 모든 컬럼을 요구하므로 이 길을 막는다. 이 장의 실험에서 같은 조건이라도 `SELECT *`는 Extra가 NULL(테이블을 다시 찾음), 필요한 컬럼만 고르면 `Using index`(인덱스만 읽음)였다. 그 밖에 테이블에 컬럼이 추가되거나 순서가 바뀌면 결과 모양이 달라져 애플리케이션 코드가 깨질 수 있고, 쿼리만 보고 무엇을 쓰는지 알기 어렵다는 문제도 있다.
:::

::: details Q4. (기본) OR 조건이 느릴 때 어떻게 고치는가?
같은 컬럼의 OR는 IN으로 바꾸고, 서로 다른 컬럼의 OR는 각 조건에 쓸 인덱스가 있는지 확인한 뒤 UNION ALL로 나누는 것을 검토한다. MySQL은 같은 컬럼의 OR(`status = 'A' OR status = 'B'`)를 IN과 똑같은 범위 조건으로 처리하므로 실행 계획은 같다. IN이 짧고, AND와 섞일 때 괄호 실수를 줄여 주므로 권한다. 서로 다른 컬럼의 OR(`customer_id = 100 OR status = 'X'`)는 두 조건 모두 인덱스로 잘 걸러지면 MySQL이 스스로 인덱스 머지(Using union)로 처리한다. 그렇지 않으면 풀 테이블 스캔이 된다. 이때 UNION ALL로 나누면 갈래마다 자기 인덱스를 쓰고, 두 번째 갈래에 `customer_id != 100` 같은 조건을 넣어 중복을 막는다. 다만 한 갈래가 전체의 많은 부분을 고르면 오히려 느려진다. 이 장의 실험에서 70%를 고르는 조건과 OR한 쿼리는 UNION ALL로 나누자 43.0ms에서 70.4ms로 느려졌다. 그래서 고친 뒤 반드시 잰다.
:::

::: details Q5. (기본) 페이징에서 OFFSET이 커지면 왜 느려지고, 어떻게 고치는가?
OFFSET은 건너뛸 행도 모두 읽은 뒤 버리기 때문이고, 마지막으로 본 키 다음부터 찾는 커서 기반 페이징(Keyset 페이징)으로 고친다. `ORDER BY order_id LIMIT 90000, 10`은 앞의 90,000행을 순서대로 읽어 버리고 다음 10행만 돌려준다. 페이지가 뒤로 갈수록 읽는 양이 늘어난다. `WHERE order_id > 90000 ORDER BY order_id LIMIT 10`은 인덱스에서 90000 다음 위치로 바로 가서 10행만 읽는다. 이 장의 실험(10만 행)에서 앞쪽은 90,010행을 읽어 10.8ms, 뒤쪽은 10행을 읽어 0.16ms였다. 대신 커서 방식은 정렬 키에 인덱스가 있어야 하고, 정렬 키가 겹치지 않아야 하며(겹치면 PK를 함께 쓴다), "37페이지로 바로 가기"처럼 임의의 페이지로 건너뛰기 어렵다. 그래서 무한 스크롤이나 "다음" 버튼 방식에 잘 맞는다.
:::

::: details Q6. (심화) 대량 UPDATE·DELETE를 나눠서 처리하는 이유는?
한 트랜잭션이 너무 많은 행을 너무 오래 잠그고, 언두 로그와 복제 지연을 키우기 때문이다. 이 장의 실험(MySQL 8.4, 20만 행 로그 테이블)에서 6만 6천여 행을 한 번에 DELETE하자, 커밋 전까지 그 트랜잭션이 테이블 대부분인 20만여 행에 락을 잡고 있었다. 테이블 전체를 훑으면서 훑은 행을 모두 잠갔기 때문이다. 1,000행씩 나누면 한 번에 잠그는 행이 2천여 개로 줄고, 묶음 사이사이에 다른 트랜잭션이 끼어들 수 있다. 또 큰 트랜잭션은 되돌리기 위한 언두 로그가 커서 롤백도 오래 걸리고, 복제 환경에서는 레플리카가 그 큰 트랜잭션을 한꺼번에 다시 실행하느라 복제 지연이 생긴다. 실패하면 처음부터 다시 해야 하는 것도 부담이다. 방법은 `DELETE ... WHERE ... LIMIT 1000`을 반복하며 묶음마다 커밋하는 것이다. 이때 WHERE 조건 컬럼에 인덱스가 있어야 매번 테이블 전체를 훑지 않는다. PostgreSQL은 DELETE에 LIMIT을 쓸 수 없어 PK를 서브쿼리로 골라 지운다.

면접 팁: 나눠 처리하면 전체 시간은 오히려 길어질 수 있다. 목적이 "빨리 끝내기"가 아니라 "다른 작업을 막지 않기"라는 점을 말하면 좋다.
:::

::: details Q7. (심화) 상관 서브쿼리를 조인으로 바꾸면 왜 빨라지는가? 서브쿼리는 항상 조인보다 느린가?
상관 서브쿼리는 바깥 쿼리의 행마다 다시 실행되기 쉬운데, 조인으로 바꾸면 필요한 집계를 한 번만 하기 때문이다. "자기 부서 평균보다 급여가 높은 직원"을 상관 서브쿼리로 쓰면, 직원 1만 명마다 그 부서의 평균을 새로 계산한다. 이 장의 실험(MySQL 8.4, 직원 1만 명, 부서 10개)에서 서브쿼리가 10,000번 실행되어 8.1초가 걸렸다. 부서별 평균을 파생 테이블로 한 번 구해 조인하면 29.4ms였다. EXPLAIN의 select_type에 `DEPENDENT SUBQUERY`가 보이면 이 위험 신호다. 하지만 서브쿼리가 항상 느린 것은 아니다. MySQL 5.6부터 옵티마이저는 `IN (서브쿼리)`를 세미 조인으로 바꿔 조인처럼 처리하므로, MySQL 8.4에서 IN 서브쿼리와 같은 뜻의 조인은 실행 계획이 똑같았다. "서브쿼리는 느리다"는 옛 버전에서 생긴 조언이니, 쿼리 모양이 아니라 EXPLAIN을 보고 판단한다.
:::

::: details Q8. (심화) 튜닝 효과는 어떻게 검증하는가?
실행 계획의 변화, 실제 실행 시간과 읽은 행 수, 결과가 같은지, 운영 지표를 함께 확인한다. EXPLAIN으로 계획이 바뀌었는지 보고, EXPLAIN ANALYZE로 단계별 실제 행 수와 시간을 본다. 시간은 한 번이 아니라 여러 번 재서 중앙값으로 비교하고, 캐시가 데워진 상태인지 함께 적는다. 개발 PC의 작은 데이터에서는 옵티마이저가 운영과 다른 계획을 고를 수 있으니 운영과 비슷한 양의 데이터로 잰다. 고친 쿼리의 결과가 원래 쿼리와 똑같은지도 확인한다. 범위 경계를 잘못 옮기면 몇 행이 빠지는 일이 흔하다. 새 인덱스가 쓰기를 느리게 하거나 다른 쿼리의 계획을 바꾸지 않았는지도 본다. 배포 뒤에는 슬로우 로그에 남는 횟수와 p95, p99 응답 시간 같은 지표로 확인한다. 이 장의 실습에서는 인덱스를 추가해도 옵티마이저가 풀 스캔을 골라 시간이 그대로였는데, 재 보지 않았다면 고쳤다고 착각했을 것이다.

면접 팁: "빨라졌다"를 숫자와 조건(데이터 양, 캐시 상태, 반복 횟수)으로 말한다.
:::

::: info 학습 목표
- 슬로우 쿼리 로그를 켜고, 로그에 남은 기록을 읽어 느린 쿼리를 찾을 수 있다.
- EXPLAIN의 type, key, rows, Extra를 보고 느린 원인을 짐작할 수 있다.
- 인덱스를 못 쓰게 만드는 안티패턴(함수, 연산, 형 변환, OR, 상관 서브쿼리)을 알아보고 고칠 수 있다.
- 인덱스, 조인 순서, 페이징, 배치 처리, 캐시 같은 개선 기법을 상황에 맞게 고를 수 있다.
- 튜닝 전후를 EXPLAIN과 실제 실행 시간으로 비교해 효과를 검증할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [14장 실행 계획](/study/database/14-execution-plan), [16장 인덱스 설계](/study/database/16-index-strategy)
- 이 장에서 처음 나오는 말
  - 쿼리 튜닝: 같은 결과를 더 적은 시간과 자원으로 얻도록 쿼리와 인덱스를 고치는 일.
  - 슬로우 쿼리: 정해 둔 시간보다 오래 걸린 쿼리. MySQL은 슬로우 쿼리 로그에 기록한다.
  - 안티패턴: 흔히 쓰지만 성능이나 정확성을 해치는 작성 습관.
  - 암시적 형 변환: 비교하는 두 값의 타입이 다를 때 DBMS가 몰래 한쪽 타입을 바꾸는 것.
  - 배치 처리: 많은 행을 한 번에 처리하지 않고 작은 묶음으로 나눠 처리하는 것.
  - EXPLAIN ANALYZE: 쿼리를 실제로 실행해, 실행 계획과 함께 단계별 실제 행 수와 시간을 보여 주는 명령.
:::

병원에서 진료를 받는 과정을 떠올려 보자. 증상을 듣고, 검사를 하고, 검사 결과로 원인을 찾고, 처방한 뒤, 다시 검사해서 나았는지 확인한다. 쿼리 튜닝도 같다. 느린 쿼리를 찾고(증상), EXPLAIN으로 실행 계획을 보고(검사), 원인을 찾아(진단), 인덱스나 쿼리를 고친 뒤(처방), 다시 잰다(재검사). 이 장은 이 다섯 단계의 전체 흐름을 잡는 장이다. 단계별 세부 도구와 더 깊은 기법은 DB 성능 최적화 스터디의 [슬로우 쿼리 진단](/study/db-optimization/01-slow-query), [인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used), [쿼리 리팩토링](/study/db-optimization/04-query-refactoring)에서 이어서 다룬다.

::: info 이 장의 실험 환경
EXPLAIN 결과와 시간은 MySQL 8.4.13(Docker 컨테이너, InnoDB, 버퍼 풀 128MB 기본값, 격리 수준 REPEATABLE READ 기본값)에서 직접 실행해 얻었다. 테이블 크기는 절마다 적었다(대부분 10만 행). 시간은 같은 쿼리를 5번 실행한 중앙값이고(따로 적은 곳 제외), 데이터가 모두 메모리에 올라온 상태에서 쟀다. 다른 작업과 같은 컨테이너를 함께 쓰며 쟀으므로 절댓값보다 차이의 방향과 크기를 본다.
:::

## 1. 튜닝의 전체 흐름

"느린 것 같으니 인덱스를 하나 만들어 보자"는 짐작으로 고치면, 엉뚱한 곳을 고치거나 고친 것이 효과가 있었는지 모른 채 끝난다. 튜닝은 재고, 원인을 찾고, 고치고, 다시 재는 순환이다. 이 절은 그 순환을 먼저 보여 주고, 2절부터 각 단계를 차례로 본다.

![쿼리 튜닝의 순서: 찾기, 실행 계획, 원인, 고치기, 다시 재기](/images/study-database/17-tuning-cycle-light.png)
![쿼리 튜닝의 순서: 찾기, 실행 계획, 원인, 고치기, 다시 재기](/images/study-database/17-tuning-cycle-dark.png)

1. 느린 쿼리 찾기: 슬로우 쿼리 로그로 오래 걸린 쿼리를 모은다(2절).
2. 실행 계획 보기: EXPLAIN으로 그 쿼리를 DBMS가 어떻게 실행하려는지 본다(3절).
3. 원인 찾기: type이 `ALL`(풀 테이블 스캔)이나 `index`(인덱스 풀 스캔)면 인덱스로 읽을 범위를 좁히지 못한 것이다. 쓸 인덱스가 없는지, 있는데 4절의 안티패턴 때문에 못 쓰는지 살핀다. type이 `range`나 `ref`(인덱스 사용 중)인데도 느리면 읽는 행이 너무 많거나 정렬, 임시 테이블 같은 다른 일이 문제다. 쿼리 로직을 살핀다.
4. 고치기: 인덱스를 추가하거나(5절, [16장](/study/database/16-index-strategy)) 쿼리를 다시 쓴다(4절, 5절).
5. 다시 재기: EXPLAIN으로 계획이 바뀌었는지, EXPLAIN ANALYZE와 실행 시간으로 실제로 빨라졌는지 확인한다. 목표에 못 미치면 2단계로 돌아간다. 6절의 실습이 이 순환을 한 바퀴 도는 예다.

### 무엇부터 고칠까

느린 쿼리가 여러 개라면 "한 번 실행에 가장 오래 걸리는 쿼리"보다 "서버 시간을 가장 많이 쓰는 쿼리"부터 고친다. 예를 들어 다음 두 쿼리가 있다고 하자(설명용 예시 숫자다).

| 쿼리 | 평균 시간 | 하루 호출 수 | 하루 합계 |
|---|---|---|---|
| 월말 정산 보고서 | 10초 | 10번 | 100초 |
| 상품 목록 조회 | 0.05초 | 10만 번 | 5,000초 |

한 번은 보고서가 200배 느리지만, 서버 전체로 보면 상품 목록 조회가 50배 많은 시간을 쓴다. 상품 목록을 0.05초에서 0.01초로 줄이면 하루 4,000초가 준다. 이런 합계를 쿼리 모양별로 묶어 계산해 주는 도구(pt-query-digest, pg_stat_statements)는 [슬로우 쿼리 진단](/study/db-optimization/01-slow-query)에서 다룬다.

## 2. 느린 쿼리 찾기: 슬로우 쿼리 로그

무엇이 느린지 알아야 고칠 수 있다. 이 절은 MySQL이 느린 쿼리를 기록하게 하는 설정과, 기록된 내용을 읽는 법을 본다.

### slow_query_log 설정

MySQL은 지정한 시간보다 오래 걸리는 쿼리를 슬로우 쿼리 로그에 기록한다. 기본적으로 비활성화되어 있으므로 직접 설정해야 한다(MySQL 8.4에서 기본값 OFF를 확인했다).

```sql
-- 슬로우 쿼리 로그 활성화
SET GLOBAL slow_query_log = 'ON';

-- 슬로우 쿼리 기준 시간 설정 (초 단위, 기본 10초)
SET GLOBAL long_query_time = 1;

-- 로그 파일 경로 확인
SHOW VARIABLES LIKE 'slow_query_log_file';

-- 인덱스를 사용하지 않는 쿼리도 기록
SET GLOBAL log_queries_not_using_indexes = 'ON';
```

한 줄씩 읽으면 이렇다.

- `slow_query_log`: 슬로우 쿼리 로그를 켜고 끈다.
- `long_query_time`: 이 시간(초)보다 오래 걸린 쿼리만 기록한다. MySQL 8.4 기본값은 10초다. 운영에서는 1초나 0.5초처럼 낮추는 경우가 많다. 소수도 쓸 수 있고, `SET SESSION`으로 내 연결에만 다른 값을 줄 수도 있다.
- `slow_query_log_file`: 로그 파일 위치다. 기본값은 데이터 디렉터리의 `호스트이름-slow.log`다.
- `log_queries_not_using_indexes`: 인덱스로 읽을 행을 줄이지 못한 쿼리(풀 테이블 스캔, 인덱스 풀 스캔)를 실행 시간과 상관없이 기록한다. 작은 테이블의 풀 스캔까지 모두 남아 로그가 금방 커지므로, 진단할 때만 잠깐 켠다.

`SET GLOBAL`로 바꾼 값은 서버를 재시작하면 사라진다. 운영 환경에서는 `my.cnf`(my.ini)에 영구 설정한다. MySQL 8.0부터는 `SET PERSIST`로 바꾸면 재시작 뒤에도 유지된다.

```ini
[mysqld]
slow_query_log = 1
slow_query_log_file = /var/log/mysql/slow.log
long_query_time = 1
log_queries_not_using_indexes = 1
```

### 로그에 남는 내용

슬로우 로그를 켠 상태에서 내 연결의 기준만 0.01초로 낮추고, 6절 실습의 "튜닝 전" 쿼리와 인덱스로 금방 끝나는 쿼리를 하나씩 실행했다. 로그에는 튜닝 전 쿼리만 이렇게 남았다.

```
# Time: 2026-11-03T08:36:36.076388Z
# User@Host: root[root] @ localhost []  Id:   161
# Query_time: 0.038074  Lock_time: 0.000002 Rows_sent: 12  Rows_examined: 100012
use d08;
SET timestamp=1793694996;
SELECT YEAR(order_date) AS year, MONTH(order_date) AS month, SUM(total_amount) AS revenue FROM orders WHERE YEAR(order_date) = 2024 AND status = 'COMPLETED' GROUP BY YEAR(order_date), MONTH(order_date) ORDER BY month;
```

| 항목 | 뜻 | 이 기록에서 |
|---|---|---|
| Query_time | 실행에 걸린 시간(초) | 0.038초 |
| Lock_time | 락을 얻으려고 기다린 시간(초) | 거의 0 |
| Rows_sent | 클라이언트에 돌려준 행 수 | 12 (12개월) |
| Rows_examined | 결과를 만들려고 살펴본 행 수 | 100,012 |

가장 먼저 볼 것은 Rows_sent와 Rows_examined의 차이다. 12행을 돌려주려고 10만 행을 살펴봤다면 거의 확실히 풀 스캔이다. 인덱스로 금방 끝난 쿼리는 기준(0.01초)보다 빨라서 기록되지 않았다.

### mysqldumpslow로 요약하기

로그 파일은 쿼리가 실행될 때마다 한 건씩 쌓이므로, 같은 모양의 쿼리가 수천 번 기록된다. `mysqldumpslow` 도구로 슬로우 쿼리 로그를 요약해 볼 수 있다. mysqldumpslow는 숫자는 N, 문자열은 'S'로 바꿔서 값만 다른 쿼리를 하나로 묶고, 묶음마다 횟수와 시간을 보여 준다.

```bash
# 실행 시간 기준 상위 10개 슬로우 쿼리
mysqldumpslow -s t -t 10 /var/log/mysql/slow.log
```

- `-s t`: 걸린 시간 순으로 정렬한다. `-s c`는 횟수 순, `-s at`는 평균 시간 순이다(옵션을 주지 않으면 평균 시간 순).
- `-t 10`: 위에서 10개만 보여 준다.

mysqldumpslow는 MySQL 배포판에 함께 들어 있는 Perl 스크립트다. MySQL 공식 Docker 이미지에는 Perl이 없어 들어 있지 않으므로, 로그 파일을 꺼내 다른 곳에서 돌린다. 더 자세히 분석하는 pt-query-digest는 [슬로우 쿼리 진단](/study/db-optimization/01-slow-query)에서 다룬다.

## 3. 실행 계획으로 원인 읽기: EXPLAIN

찾은 쿼리가 왜 느린지는 실행 계획에 나온다. EXPLAIN 읽는 법은 [14장](/study/database/14-execution-plan)에서 자세히 다뤘으니, 이 절은 튜닝할 때 가장 먼저 보는 칸만 추려 예제로 읽는다.

### EXPLAIN 핵심 컬럼

| 컬럼 | 의미 |
|------|------|
| `type` | 접근 방식. `ALL`(풀스캔) < `index` < `range` < `ref` < `eq_ref` < `const` 순으로 성능 좋음 |
| `key` | 실제로 사용된 인덱스. NULL이면 인덱스 미사용 |
| `rows` | 옵티마이저가 스캔할 것으로 예상하는 행 수 |
| `Extra` | `Using index`(커버링 인덱스), `Using filesort`(정렬 비용 발생), `Using temporary`(임시 테이블 사용) |

여기에 두 칸을 더 보면 좋다. possible_keys는 옵티마이저가 후보로 본 인덱스다. possible_keys에는 있는데 key가 NULL이면 "쓸 수는 있지만 안 쓰기로 했다"는 뜻이다. filtered는 rows 가운데 나머지 WHERE 조건을 통과할 것으로 예상한 비율(%)이다.

### 예제로 읽어 보기

고객 100번의 완료된 주문을 찾는 쿼리다. 실습용 orders(10만 행, 6절에서 만드는 방법을 보인다)에서 고객 100번의 주문은 5건이다.

| order_id | customer_id | order_date | status | total_amount |
|---|---|---|---|---|
| 74284 | 100 | 2023-10-04 20:41:25 | COMPLETED | 369590.89 |
| 71691 | 100 | 2024-05-18 13:55:10 | CANCELLED | 180493.02 |
| 79468 | 100 | 2025-05-02 16:57:31 | COMPLETED | 158856.81 |
| 49964 | 100 | 2025-06-13 04:21:04 | COMPLETED | 215526.55 |
| 1806 | 100 | 2025-07-22 18:35:06 | COMPLETED | 269662.71 |

```sql
EXPLAIN
SELECT order_id, total_amount
FROM orders
WHERE customer_id = 100 AND status = 'COMPLETED';
```

결과는 4행(74284, 79468, 49964, 1806)이다. 보조 인덱스가 하나도 없을 때의 EXPLAIN은 다음과 같다.

| type | possible_keys | key | rows | filtered | Extra |
|---|---|---|---|---|---|
| ALL | NULL | NULL | 100066 | 1.00 | Using where |

- type `ALL`: 테이블 전체를 읽는다.
- key NULL, possible_keys NULL: 쓸 수 있는 인덱스가 아예 없다.
- rows 100066, filtered 1.00: 약 10만 행을 읽고 그중 1%쯤 남을 것으로 예상한다. 4행을 찾으려고 10만 행을 읽는 셈이다.

5절에서 볼 `(customer_id, order_date)` 인덱스를 만든 뒤 다시 보면 이렇게 바뀐다.

| type | possible_keys | key | key_len | rows | filtered | Extra |
|---|---|---|---|---|---|---|
| ref | idx_orders_customer_date | idx_orders_customer_date | 4 | 5 | 10.00 | Using where |

- type `ref`: 인덱스로 customer_id = 100인 항목만 찾아간다.
- key_len 4: 인덱스 앞 컬럼 customer_id(INT, 4바이트)만 탐색에 썼다.
- rows 5: 5행만 읽을 것으로 예상한다. status 조건은 읽은 뒤 거른다(Using where).

### EXPLAIN ANALYZE로 실제 값 보기

EXPLAIN은 실행하지 않고 계획과 추정치만 보여 준다. 실제로 몇 행을 읽었고 얼마나 걸렸는지는 EXPLAIN ANALYZE(MySQL 8.0.18부터, PostgreSQL은 `EXPLAIN (ANALYZE)`)로 본다. 같은 쿼리의 인덱스 전후 결과다.

```
-- 인덱스 없음
-> Filter: ((orders.`status` = 'COMPLETED') and (orders.customer_id = 100))  (cost=10095 rows=1001) (actual time=2.44..29 rows=4 loops=1)
    -> Table scan on orders  (cost=10095 rows=100066) (actual time=1.95..20.5 rows=100000 loops=1)

-- (customer_id, order_date) 인덱스
-> Filter: (orders.`status` = 'COMPLETED')  (cost=1.3 rows=0.5) (actual time=0.015..0.0166 rows=4 loops=1)
    -> Index lookup on orders using idx_orders_customer_date (customer_id=100)  (cost=1.3 rows=5) (actual time=0.0131..0.0141 rows=5 loops=1)
```

아래 줄부터 위로 읽는다. 들여쓰기가 깊은 줄이 먼저 실행되고, 그 결과를 위 줄이 받는다. `actual time=처음..끝`은 첫 행과 마지막 행이 나온 시각(ms), `rows`는 실제로 나온 행 수다. 인덱스가 없을 때는 10만 행을 훑어 4행을 남기는 데 29ms, 인덱스가 있을 때는 5행을 읽어 4행을 남기는 데 0.017ms가 걸렸다.

EXPLAIN ANALYZE는 쿼리를 실제로 실행한다는 점을 기억한다. 오래 걸리는 쿼리는 그만큼 기다려야 하고, PostgreSQL에서 데이터를 바꾸는 문장에 쓰면 실제로 바뀌므로 `BEGIN; ... ROLLBACK;`으로 감싸 쓴다.

## 4. 쿼리 안티패턴

인덱스가 있어도 쿼리를 쓰는 습관 때문에 인덱스를 못 쓰거나, 필요 없는 일을 하는 경우가 있다. 이 절은 자주 보는 다섯 가지를 실제 실행 계획과 함께 본다.

::: info 이 절의 실험 데이터
orders(10만 행)에는 `(customer_id, order_date, total_amount)`, `(order_date)`, `(status, order_date)`, `(status, order_date, total_amount)` 인덱스가 있다. users(10만 행)는 phone_number에, products(100,003행)는 price에, employees(1만 행, 부서 10개)는 dept_id에 인덱스가 있다.
:::

### SELECT * (불필요한 컬럼 조회)

`SELECT *`는 필요하지 않은 컬럼까지 모두 가져온다. 네트워크 대역폭과 메모리를 낭비하며, 커버링 인덱스를 활용할 수 없게 만든다.

```sql
-- 안티패턴: 모든 컬럼 조회
SELECT * FROM orders WHERE customer_id = 100;

-- 개선: 필요한 컬럼만 명시
SELECT order_id, order_date, total_amount
FROM orders
WHERE customer_id = 100;
```

두 쿼리의 EXPLAIN을 비교하면 차이가 Extra 한 칸에 드러난다.

| 쿼리 | type | key | rows | Extra |
|---|---|---|---|---|
| `SELECT *` | ref | idx_orders_covering | 5 | NULL |
| `SELECT order_id, order_date, total_amount` | ref | idx_orders_covering | 5 | Using index |

인덱스 (customer_id, order_date, total_amount)에는 order_date와 total_amount가 있고, InnoDB 보조 인덱스에는 PK(order_id)도 들어 있다. 그래서 필요한 컬럼만 고르면 인덱스만 읽고 끝난다(커버링 인덱스, [16장](/study/database/16-index-strategy)). `SELECT *`는 status까지 요구하므로 행마다 테이블을 다시 찾아간다.

`SELECT *`의 문제는 성능만이 아니다. 테이블에 컬럼이 추가되거나 순서가 바뀌면 결과 모양이 달라져 애플리케이션 코드가 깨질 수 있고, 쿼리만 보고 어떤 컬럼을 쓰는지 알기 어렵다.

### 함수로 컬럼 감싸기

WHERE 절에서 컬럼에 함수를 적용하면 인덱스를 사용할 수 없다. 옵티마이저는 함수 결과를 미리 알 수 없어 모든 행에 함수를 적용하는 풀스캔을 수행한다.

```sql
-- 안티패턴: 컬럼에 함수 적용 → 인덱스 무력화
SELECT * FROM orders WHERE YEAR(order_date) = 2024;

-- 개선: 범위 조건으로 변환
SELECT * FROM orders
WHERE order_date >= '2024-01-01' AND order_date < '2025-01-01';
```

이유는 인덱스에 무엇이 정렬돼 있는지 보면 알 수 있다. order_date 인덱스에는 '2024-03-15 08:30:00' 같은 원래 값이 시각 순으로 정렬돼 있다. YEAR()나 DATE()를 씌운 값은 인덱스에 없으므로, 모든 항목을 꺼내 함수를 계산해 본 뒤에야 조건에 맞는지 안다.

![컬럼을 함수로 감싸면 인덱스의 정렬을 쓰지 못한다](/images/study-database/17-function-index-light.png)
![컬럼을 함수로 감싸면 인덱스의 정렬을 쓰지 못한다](/images/study-database/17-function-index-dark.png)

실제 EXPLAIN은 다음과 같다.

| 조건 | type | possible_keys | key | rows | Extra |
|---|---|---|---|---|---|
| `YEAR(order_date) = 2024` | ALL | NULL | NULL | 100144 | Using where |
| `order_date >= '2024-01-01' AND order_date < '2025-01-01'` | ALL | idx_order_date | NULL | 100144 | Using where |
| `DATE(order_date) = '2024-03-15'` | ALL | NULL | NULL | 100144 | Using where |
| `order_date >= '2024-03-15' AND order_date < '2024-03-16'` | range | idx_order_date | idx_order_date | 82 | Using index condition |

- 함수를 씌우면 possible_keys부터 NULL이다. 옵티마이저가 인덱스를 후보로도 보지 않는다.
- 1년 범위로 고친 둘째 줄은 possible_keys에 인덱스가 나오지만 key는 NULL이다. 이 데이터는 2023~2025년 3년치라 1년이 전체의 3분의 1이다. 그만큼을 인덱스로 하나씩 찾아가기보다 풀 스캔이 싸다고 판단했다([16장](/study/database/16-index-strategy)에서 본 선택도 문제다).
- 하루 범위로 좁히면 82행만 인덱스로 읽는다(type range).

컬럼을 꼭 가공해야 한다면 MySQL 8.0.13부터는 식 자체에 인덱스를 걸 수 있다. `CREATE INDEX idx_order_day ON orders ((DATE(order_date)));`를 만들면 `DATE(order_date) = '2024-03-15'`도 type ref, rows 82로 인덱스를 쓴다. 함수 인덱스와 PostgreSQL의 식 인덱스는 [인덱스가 안 타는 경우](/study/db-optimization/02-index-not-used)에서 자세히 다룬다.

컬럼에 산술 연산을 하는 것도 같은 문제를 일으킨다.

```sql
-- 안티패턴: 컬럼을 연산에 포함
SELECT * FROM products WHERE price * 1.1 > 10000;

-- 개선: 상수 쪽을 연산
SELECT * FROM products WHERE price > 9090.91;
```

`price * 1.1`은 인덱스에 없는 값이라 possible_keys가 NULL이 된다. 행 수만 세는 쿼리로 바꿔 보면 차이가 더 잘 보인다.

| 쿼리 | type | key | rows | Extra |
|---|---|---|---|---|
| `SELECT COUNT(*) ... WHERE price * 1.1 > 10000` | index | idx_price | 100040 | Using where; Using index |
| `SELECT COUNT(*) ... WHERE price > 9090.91` | range | idx_price | 50020 | Using where; Using index |

앞의 것은 인덱스 10만 항목을 처음부터 끝까지 읽으며 하나씩 곱해 본다(type index, 인덱스 풀 스캔). 뒤의 것은 9090.91보다 큰 구간부터 읽는다(type range).

::: warning 고친 쿼리는 결과가 같아야 한다
위 개선 예의 9090.91은 10000 ÷ 1.1 = 9090.9090...을 반올림한 값이라 경계에서 결과가 달라진다. price가 9090.91인 상품은 9090.91 × 1.1 = 10000.001이므로 원래 조건에는 걸리지만, `price > 9090.91`에는 걸리지 않는다. 경계 값을 넣은 products(100,003행)에서 세어 보면 차이가 난다.

| 조건 | 행 수 |
|---|---|
| `price * 1.1 > 10000` (원래) | 54,867 |
| `price > 9090.91` (반올림한 상수) | 54,866 |
| `price > 10000 / 1.1` (식을 상수 쪽에) | 54,867 |

상수 쪽에 식을 그대로 두면(`price > 10000 / 1.1`) 정확하면서도 인덱스를 쓸 수 있다. MySQL은 `10000 / 1.1`을 한 번만 계산해(9090.9091) 상수로 쓴다.
:::

### 암시적 타입 변환

컬럼 타입과 비교값의 타입이 다르면 MySQL이 내부적으로 타입 변환을 수행한다. 이 과정에서 인덱스가 무력화된다.

```sql
-- 안티패턴: phone_number가 VARCHAR인데 숫자와 비교
SELECT * FROM users WHERE phone_number = 01012345678;

-- 개선: 타입을 일치시킴
SELECT * FROM users WHERE phone_number = '01012345678';
```

users(10만 행)의 phone_number는 '01012340001'부터 차례로 들어 있고, 5678번 사용자가 '01012345678'이다. 두 쿼리의 결과는 같은 한 행이지만 실행 계획은 다르다.

| 쿼리 | type | possible_keys | key | rows |
|---|---|---|---|---|
| `phone_number = 01012345678` (숫자) | ALL | idx_phone | NULL | 100147 |
| `phone_number = '01012345678'` (문자열) | ref | idx_phone | idx_phone | 1 |

숫자로 비교한 쿼리 바로 뒤에 `SHOW WARNINGS`를 실행하면 MySQL이 이유를 알려 준다.

```
Warning 1739: Cannot use ref access on index 'idx_phone' due to type or collation conversion on field 'phone_number'
Warning 1739: Cannot use range access on index 'idx_phone' due to type or collation conversion on field 'phone_number'
Note 1003: ... where (`d08`.`users`.`phone_number` = 1012345678)
```

문자열과 숫자를 비교하면 MySQL은 둘 다 숫자로 바꿔 비교한다. 상수 01012345678은 앞의 0이 떨어진 숫자 1012345678이 되고(Note 1003의 다시 쓴 쿼리에 보인다), 컬럼 값도 행마다 숫자로 바뀐다. 인덱스에는 문자열 순서로 정렬돼 있으므로 그 순서를 쓸 수 없다. 숫자로 바꾸면 다른 문자열이 같은 숫자가 되기도 해서 결과가 틀릴 위험도 있다. MySQL 8.4에서 `'1012345678' = 01012345678`과 `'01012345678' = 01012345678`은 둘 다 참(1)이지만, 두 문자열끼리 비교하면 거짓(0)이다.

방향이 반대면 괜찮다. INT 컬럼을 문자열과 비교하는 `WHERE user_id = '100'`은 type const로 PK를 그대로 쓴다. 컬럼은 그대로 두고 상수 '100'만 숫자로 바꾸기 때문이다. 정리하면 "문자열 컬럼을 숫자와 비교"하는 쪽이 위험하다. 애플리케이션에서 파라미터를 바인딩할 때 타입을 컬럼에 맞추는 것이 가장 확실하다.

### OR 남용

OR 조건은 옵티마이저가 인덱스를 효율적으로 사용하기 어렵게 만든다. 여러 인덱스를 병합(index merge)하는 비용이 발생하거나 풀스캔으로 처리된다.

```sql
-- 안티패턴: OR로 여러 컬럼 조건
SELECT * FROM orders WHERE customer_id = 100 OR status = 'COMPLETED';

-- 개선: UNION ALL로 분리 (각각 인덱스 활용)
SELECT * FROM orders WHERE customer_id = 100
UNION ALL
SELECT * FROM orders WHERE status = 'COMPLETED' AND customer_id != 100;
```

UNION ALL은 두 쿼리의 결과를 그대로 이어 붙인다. 고객 100번의 완료된 주문은 두 갈래에 모두 걸리므로, 두 번째 갈래에 `customer_id != 100`을 넣어 중복을 막았다. customer_id가 NULL일 수 있는 컬럼이라면 `!= 100`이 NULL인 행까지 빼 버리므로 이 방법을 그대로 쓰면 안 된다(여기서는 NOT NULL이다).

실제로 재 보면 결과가 기대와 다르다. 이 데이터에서 status = 'COMPLETED'는 전체의 70%다.

| 쿼리 | 실행 계획 | 결과 행 수 | 시간 |
|---|---|---|---|
| OR | ALL (풀 스캔) | 70,038 | 43.0ms |
| UNION ALL | 첫 갈래 ref 5행 + 둘째 갈래 ref (status 인덱스로 7만 행) | 70,038 | 70.4ms |

UNION ALL이 오히려 느렸다. 둘째 갈래가 7만 행을 인덱스로 하나씩 찾아가기 때문이다. 인덱스는 조건이 고르는 행이 적을 때만 이득이다. 반대로 두 조건이 모두 적은 행을 고르면 MySQL은 OR를 스스로 잘 처리한다. `customer_id = 100 OR (하루치 order_date 범위)`의 EXPLAIN은 type `index_merge`, Extra `Using sort_union(idx_orders_covering,idx_order_date)`로, 두 인덱스를 각각 읽어 합쳤다(예상 87행). 그래서 OR를 UNION ALL로 나누는 것은 두 갈래가 모두 인덱스로 적은 행을 고르는데도 옵티마이저가 풀 스캔을 고를 때 검토하고, 바꾼 뒤에는 반드시 잰다.

같은 컬럼의 OR는 `IN`으로 대체하면 인덱스를 정상 사용한다.

```sql
-- 안티패턴
SELECT * FROM orders WHERE status = 'PENDING' OR status = 'PROCESSING';

-- 개선
SELECT * FROM orders WHERE status IN ('PENDING', 'PROCESSING');
```

정확히 말하면 MySQL 옵티마이저는 같은 컬럼의 OR를 IN과 똑같이 처리한다. 두 쿼리의 EXPLAIN은 type, rows, Extra가 모두 같았다(이 데이터에서는 20%를 골라 둘 다 풀 스캔, order_id만 조회하면 둘 다 type range에 `Using index`). `EXPLAIN FORMAT=TREE`도 OR 쪽을 `range scan ... over (status = 'PENDING') OR (status = 'PROCESSING')`로, 두 구간을 찾는 범위 조건으로 보여 준다. 그래도 IN을 권하는 이유는 읽기 쉽고 실수가 줄기 때문이다. `WHERE customer_id = 100 AND status = 'PENDING' OR status = 'PROCESSING'`은 AND가 먼저 묶여 고객 100번과 상관없는 PROCESSING 주문까지 모두 나온다. `status IN (...)`으로 쓰면 이런 괄호 실수가 생기지 않는다.

### 서브쿼리 과용

WHERE 절의 서브쿼리는 외부 쿼리의 각 행마다 반복 실행(상관 서브쿼리)되는 경우가 많아 성능이 나쁘다. 상관 서브쿼리는 바깥 쿼리의 컬럼(아래의 e.dept_id)을 안에서 참조하는 서브쿼리다([6장 서브쿼리](/study/database/06-subquery)).

```sql
-- 안티패턴: 상관 서브쿼리 (행마다 서브쿼리 실행)
SELECT emp_name, salary
FROM employees e
WHERE salary > (
    SELECT AVG(salary) FROM employees WHERE dept_id = e.dept_id
);

-- 개선: 조인으로 변환 (한 번만 집계)
SELECT e.emp_name, e.salary
FROM employees e
INNER JOIN (
    SELECT dept_id, AVG(salary) AS avg_salary
    FROM employees
    GROUP BY dept_id
) dept_avg ON e.dept_id = dept_avg.dept_id
WHERE e.salary > dept_avg.avg_salary;
```

개선한 쿼리의 FROM 안 서브쿼리(dept_avg)는 파생 테이블이다. 부서별 평균을 한 번만 구해 임시 결과로 만든 뒤, 직원 테이블과 조인한다. employees(1만 행, 부서 10개에 약 1,000명씩)에서 두 쿼리의 EXPLAIN은 이렇다.

| 쿼리 | id | select_type | table | type | rows |
|---|---|---|---|---|---|
| 상관 서브쿼리 | 1 | PRIMARY | e | ALL | 10023 |
| | 2 | DEPENDENT SUBQUERY | employees | ref | 1002 |
| 조인으로 변환 | 1 | PRIMARY | e | ALL | 10023 |
| | 1 | PRIMARY | `<derived2>` | ref | 100 |
| | 2 | DERIVED | employees | index | 10023 |

select_type `DEPENDENT SUBQUERY`가 "바깥 행에 따라 다시 실행되는 서브쿼리"라는 표시다. EXPLAIN ANALYZE로 보면 서브쿼리 부분이 `loops=10000`, 즉 직원마다 한 번씩 1만 번 실행되며 매번 약 1,000행을 읽었다. 그 결과 상관 서브쿼리는 8.1초(1회 측정), 조인으로 바꾼 쿼리는 29.4ms였다. 두 쿼리 모두 결과는 5,050행으로 같다.

## 5. 개선 기법

4절이 "무엇이 문제인가"였다면 이 절은 "어떻게 고치는가"다. 인덱스, 조인 순서, 서브쿼리 변환, 페이징, 배치 처리, 캐시를 차례로 본다.

### 인덱스 활용

WHERE 절, JOIN 조건, ORDER BY, GROUP BY에 사용되는 컬럼에 인덱스를 추가한다. 복합 인덱스는 컬럼 순서가 중요하다. 등호(=) 조건 컬럼을 앞에, 범위 조건 컬럼을 뒤에 두고, 단독으로 자주 쓰이는 컬럼을 앞에 둔다. WHERE 절에 조건을 적는 순서는 상관없다. 옵티마이저가 인덱스 컬럼 순서에 맞춰 짝짓는다. 자세한 기준은 [16장](/study/database/16-index-strategy)에서 다뤘다.

```sql
-- 복합 인덱스: customer_id 조건 후 order_date 범위 검색에 최적화
CREATE INDEX idx_orders_customer_date ON orders(customer_id, order_date);

-- 커버링 인덱스: 쿼리에 필요한 모든 컬럼을 인덱스에 포함
CREATE INDEX idx_orders_covering ON orders(customer_id, order_date, total_amount);
```

두 인덱스를 함께 두면 첫째는 둘째의 앞부분과 같아 중복 인덱스가 된다. 둘째가 첫째의 쿼리를 모두 처리할 수 있으므로, 실제로는 둘 중 필요한 하나만 만든다([16장](/study/database/16-index-strategy)의 중복 인덱스 찾기).

### 조인 순서 최적화

MySQL 옵티마이저가 조인 순서를 자동으로 결정하지만, 힌트로 강제할 수 있다. 조인에서 먼저 읽는 테이블을 드라이빙 테이블이라고 한다. 일반적으로 조건으로 걸러진 결과 행 수가 적은 테이블을 드라이빙 테이블로 삼아 먼저 처리하는 것이 유리하다([15장 조인 알고리즘](/study/database/15-join-algorithm)).

```sql
-- STRAIGHT_JOIN: 작성 순서대로 조인 강제
SELECT STRAIGHT_JOIN e.emp_name, d.dept_name
FROM employees e
INNER JOIN departments d ON e.dept_id = d.dept_id
WHERE e.salary > 5000000;
```

같은 쿼리를 힌트 없이, 그리고 STRAIGHT_JOIN으로 EXPLAIN하면 순서가 바뀐다. EXPLAIN은 먼저 읽는 테이블을 위에 보여 준다.

| 경우 | 첫 번째 테이블 | 두 번째 테이블 |
|---|---|---|
| 힌트 없음(옵티마이저 선택) | d (departments, ALL, 10행) | e (employees, ref idx_dept, 부서당 1002행) |
| STRAIGHT_JOIN | e (employees, ALL, 10023행) | d (departments, eq_ref PRIMARY, 1행) |

옵티마이저는 행이 10개뿐인 departments를 먼저 읽었다. STRAIGHT_JOIN은 이 판단을 무시하고 FROM에 적은 순서대로 employees부터 읽게 한다. MySQL 8.0부터는 `/*+ JOIN_ORDER(e, d) */` 같은 옵티마이저 힌트로도 순서를 정할 수 있다(이 힌트를 넣자 EXPLAIN의 순서가 e, d로 바뀌었다). 힌트로 정한 순서는 데이터가 바뀌어도 그대로라서, 나중에 오히려 느려질 수 있다. 옵티마이저가 틀렸다는 것을 EXPLAIN ANALYZE로 확인했을 때만 쓴다.

### 서브쿼리 → 조인 변환

```sql
-- 서브쿼리 방식
SELECT order_id FROM orders
WHERE customer_id IN (
    SELECT customer_id FROM customers WHERE grade = 'VIP'
);

-- 조인 방식 (일반적으로 더 빠름)
SELECT o.order_id
FROM orders o
INNER JOIN customers c ON o.customer_id = c.customer_id
WHERE c.grade = 'VIP';
```

"서브쿼리보다 조인이 빠르다"는 조언은 MySQL 5.5까지 IN 서브쿼리를 상관 서브쿼리처럼 처리하던 시절에 널리 퍼졌다. MySQL 5.6부터 옵티마이저는 `IN (서브쿼리)`를 세미 조인(짝이 있는지만 확인하는 조인)으로 바꿔 처리한다. customers(1만 명 중 VIP 496명)로 확인하면 MySQL 8.4에서 두 쿼리의 EXPLAIN은 select_type이 모두 SIMPLE이고, customers를 먼저 읽은 뒤(ALL) orders를 인덱스로 찾는(ref) 계획까지 똑같았다. 결과도 4,930행으로 같다.

그래서 단순한 IN 서브쿼리를 굳이 조인으로 바꿀 필요는 없다. 오히려 조인은 서브쿼리 쪽 키가 중복되면 결과 행이 늘어나는 차이가 있다(여기서는 customer_id가 PK라 같다). 조인으로 바꿀 대상은 4절의 상관 서브쿼리처럼 EXPLAIN에 `DEPENDENT SUBQUERY`가 보이는 경우다. 상관 서브쿼리를 JOIN으로 바꾸는 더 많은 예는 [쿼리 리팩토링](/study/db-optimization/04-query-refactoring)에서 다룬다.

### LIMIT 활용

페이징 처리 시 `LIMIT`으로 처리 행 수를 줄인다. 단, 오프셋이 커지면(LIMIT 100000, 10) 성능이 떨어지므로 커서 기반 페이징을 사용한다. MySQL의 `LIMIT 100000, 10`은 "앞의 10만 행을 건너뛰고 10행"이라는 뜻이다. PostgreSQL은 이 쉼표 문법을 지원하지 않으므로(`LIMIT #,# syntax is not supported` 오류) `LIMIT 10 OFFSET 100000`으로 쓴다. MySQL도 이 형태를 지원한다.

```sql
-- 오프셋 기반 (오프셋이 크면 느림)
SELECT * FROM orders ORDER BY order_id LIMIT 100000, 10;

-- 커서 기반 (항상 빠름)
SELECT * FROM orders
WHERE order_id > 100000  -- 이전 페이지의 마지막 order_id
ORDER BY order_id
LIMIT 10;
```

실습용 orders는 정확히 10만 행이라 `LIMIT 100000, 10`은 0행을 돌려준다. 그래서 오프셋을 90,000으로 바꿔 쟀다.

![OFFSET 페이징은 앞의 9만 행을 읽고 버리고, 커서 페이징은 시작 위치로 바로 간다](/images/study-database/17-offset-vs-cursor-light.png)
![OFFSET 페이징은 앞의 9만 행을 읽고 버리고, 커서 페이징은 시작 위치로 바로 간다](/images/study-database/17-offset-vs-cursor-dark.png)

```
-- LIMIT 90000, 10
-> Limit/Offset: 10/90000 row(s)  (cost=8176 rows=10) (actual time=11..11 rows=10 loops=1)
    -> Index scan on orders using PRIMARY  (cost=8176 rows=90010) (actual time=0.0938..9.2 rows=90010 loops=1)

-- WHERE order_id > 90000 ORDER BY order_id LIMIT 10
-> Limit: 10 row(s)  (cost=3919 rows=10) (actual time=0.753..0.758 rows=10 loops=1)
    -> Filter: (orders.order_id > 90000)  (cost=3919 rows=19560) (actual time=0.753..0.758 rows=10 loops=1)
        -> Index range scan on orders using PRIMARY over (90000 < order_id)  (cost=3919 rows=19560) (actual time=0.0932..0.0975 rows=10 loops=1)
```

오프셋 방식은 PK 순서로 90,010행을 읽은 뒤 앞의 90,000행을 버렸고, 커서 방식은 90000 다음 위치로 바로 가서 10행만 읽었다. 5번 잰 중앙값은 10.8ms와 0.16ms였다. 오프셋 방식은 뒤 페이지로 갈수록 읽는 행이 늘어나 계속 느려지고, 커서 방식은 페이지 위치와 상관없이 일정하다.

코드 주석의 "항상 빠름"에는 조건이 있다. 정렬 키(여기서는 order_id)에 인덱스가 있어야 하고, 정렬 키 값이 겹치지 않아야 한다. 작성일처럼 겹칠 수 있는 컬럼으로 정렬한다면 `(created_at, id)`처럼 PK를 붙여 함께 비교한다. 또 "37페이지로 바로 가기"는 할 수 없으므로 "더 보기" 버튼이나 무한 스크롤에 맞는다. 자세한 구현은 [쿼리 리팩토링](/study/db-optimization/04-query-refactoring)에서 다룬다.

### 배치 처리

대량 UPDATE/DELETE는 한 번에 처리하면 락 경합과 언두 로그가 과도하게 증가한다. 소규모로 나눠 처리한다.

```sql
-- 안티패턴: 한 번에 대량 삭제
DELETE FROM logs WHERE created_at < '2023-01-01';

-- 개선: 배치로 나눠 삭제
DELETE FROM logs WHERE created_at < '2023-01-01' LIMIT 1000;
-- 위 쿼리를 애플리케이션에서 반복 실행
```

실제로 얼마나 차이가 나는지 logs(20만 행, 2022~2024년, created_at 인덱스 있음)에서 확인했다. 2023년 이전 로그는 66,293행이다. 트랜잭션 안에서 DELETE를 실행하고, 커밋하기 전에 `information_schema.INNODB_TRX`로 그 트랜잭션이 잡은 락을 본 뒤 롤백했다.

```sql
BEGIN;
DELETE FROM logs WHERE created_at < '2023-01-01';     -- 또는 ... LIMIT 1000
SELECT trx_rows_modified, trx_rows_locked
FROM information_schema.INNODB_TRX
WHERE trx_mysql_thread_id = CONNECTION_ID();
ROLLBACK;
```

| 방식 | 실행 계획 | 지운 행 (trx_rows_modified) | 잠근 행 (trx_rows_locked) |
|---|---|---|---|
| 한 번에 | ALL (풀 스캔) | 66,293 | 200,658 |
| `LIMIT 1000` | range (created_at 인덱스) | 1,000 | 2,002 |

- 한 번에 지우는 DELETE는 지울 행이 전체의 3분의 1이라 풀 스캔을 골랐다. REPEATABLE READ(MySQL 기본 격리 수준)에서 InnoDB는 훑은 행을 모두 잠그므로, 지울 행은 6만여 개인데 테이블 거의 전체인 20만여 행이 잠겼다. 이 락은 커밋하거나 롤백할 때까지 풀리지 않는다. 그동안 그 행들을 고치려는 다른 트랜잭션은 기다린다. 락이 동작하는 방식은 [20장](/study/database/20-lock-mvcc)에서 다룬다.
- `LIMIT 1000`은 인덱스로 범위를 찾아 지울 1,000행(과 그 인덱스 항목)만 잠갔다. 묶음마다 커밋하면 락이 곧 풀려 다른 작업이 사이사이에 끼어든다.

![한 번에 지우면 락을 오래 쥐고, 나눠 지우면 사이사이에 다른 작업이 끼어든다](/images/study-database/17-batch-delete-light.png)
![한 번에 지우면 락을 오래 쥐고, 나눠 지우면 사이사이에 다른 작업이 끼어든다](/images/study-database/17-batch-delete-dark.png)

락 말고도 나눠야 하는 이유가 있다.

- 언두 로그: 롤백에 대비해 지운 행을 모두 언두 로그에 남긴다. 트랜잭션이 클수록 언두 로그가 커지고 롤백도 오래 걸린다(이 실험의 롤백에만 239ms).
- 복제 지연: 커밋된 큰 트랜잭션은 바이너리 로그에 한 덩어리로 기록되고, 레플리카도 그 덩어리를 한꺼번에 실행한다. 그동안 레플리카는 그만큼 뒤처진다([22장](/study/database/22-connection-partition-replication)).
- 실패 비용: 중간에 실패하면 처음부터 다시 해야 한다. 나눠 두면 끝난 묶음은 남는다.

나눠 지우면 전체 시간은 오히려 길어질 수 있다. 목적은 빨리 끝내는 것이 아니라 다른 작업을 막지 않는 것이다. 그래서 묶음 사이에 잠깐 쉬어 가기도 한다. 반복은 지운 행 수(MySQL의 `ROW_COUNT()`)가 0이 될 때까지 한다. 오래된 데이터를 주기적으로 지우거나 옮기는 운영 방법은 [Soft Delete와 아카이빙](/study/db-optimization/05-soft-delete)에서 다룬다.

PostgreSQL은 DELETE에 LIMIT을 쓸 수 없다(PostgreSQL 18에서 `syntax error at or near "LIMIT"`). 지울 PK를 서브쿼리로 골라 지운다.

```sql
-- PostgreSQL: 1,000행씩 지우기
DELETE FROM logs
WHERE id IN (SELECT id FROM logs WHERE created_at < '2023-01-01' LIMIT 1000);
```

### 캐시 활용

같은 결과를 여러 번 계산하지 않게 저장해 두는 것도 튜닝이다. 어디에 저장하느냐에 따라 세 가지가 있다.

| 캐시 유형 | 설명 |
|-----------|------|
| 쿼리 캐시 | MySQL 8.0에서 제거됨. 이전 버전에서는 동일 쿼리의 결과를 메모리에 캐시했으나 쓰기 시 무효화 비용이 커서 실효성 낮음 |
| InnoDB 버퍼 풀 | 자주 접근하는 데이터 페이지와 인덱스를 메모리에 캐시. `innodb_buffer_pool_size`를 서버 메모리의 70~80%로 설정 권장 |
| 애플리케이션 캐시 | Redis, Memcached를 사용해 빈번한 쿼리 결과를 애플리케이션 레벨에서 캐시. DB 부하를 근본적으로 줄임 |

- 쿼리 캐시: MySQL 8.4에는 query_cache로 시작하는 설정 변수가 하나도 없다(0개를 확인했다). 테이블에 쓰기가 한 번만 일어나도 그 테이블의 캐시 결과를 모두 버려야 해서, 쓰기가 잦은 서비스에서는 오히려 짐이 됐기 때문이다.
- 버퍼 풀: MySQL 공식 문서는 "DB 전용 서버에서는 물리 메모리의 80%까지 버퍼 풀에 주는 경우가 많다"고 설명한다. 같은 서버에서 다른 프로그램도 돈다면 그만큼 줄인다. 버퍼 풀은 [12장](/study/database/12-storage-structure), 크기를 정하는 법은 [MySQL InnoDB 튜닝](/study/db-optimization/12-mysql-innodb)에서 다룬다.
- 애플리케이션 캐시: DB에 오는 요청 자체를 줄이는 대신, 원본 데이터가 바뀔 때 캐시를 언제 지울지 정해야 한다. [캐시 전략과 Redis](/study/db-optimization/07-cache-redis)에서 다룬다.

## 6. 실습: 튜닝 전후 비교

10만 건의 주문 데이터에서 월별 매출을 집계하는 쿼리를 튜닝한다. 1절의 다섯 단계를 실제로 한 바퀴 돌며, 고친 것이 정말 효과가 있었는지까지 잰다.

### 테이블 구조

```sql
CREATE TABLE orders (
    order_id      INT PRIMARY KEY AUTO_INCREMENT,
    customer_id   INT NOT NULL,
    order_date    DATETIME NOT NULL,
    status        VARCHAR(20) NOT NULL,
    total_amount  DECIMAL(12, 2) NOT NULL
);

-- 10만 건 데이터 생성 (예시)
-- INSERT INTO orders ... (생략)
```

::: details 실험 데이터 만들기 (MySQL 8.4)
이 장의 실험은 아래 INSERT로 만든 데이터를 썼다. 주문일은 2023~2025년에 고르게, 상태는 COMPLETED 70%, PENDING, PROCESSING, CANCELLED 각 10%, 고객은 1만 명이다. `RAND(41)`처럼 씨앗 값을 주었으므로 같은 MySQL 버전이면 같은 데이터가 나온다.

```sql
SET SESSION cte_max_recursion_depth = 1000000;
INSERT INTO orders (customer_id, order_date, status, total_amount)
WITH RECURSIVE seq AS (SELECT 1 AS n UNION ALL SELECT n + 1 FROM seq WHERE n < 100000)
SELECT FLOOR(RAND(41) * 10000) + 1,
       TIMESTAMP '2023-01-01 00:00:00' + INTERVAL FLOOR(RAND(42) * 94608000) SECOND,
       ELT(FLOOR(RAND(43) * 10) + 1, 'COMPLETED','COMPLETED','COMPLETED','COMPLETED','COMPLETED',
                                      'COMPLETED','COMPLETED','PENDING','PROCESSING','CANCELLED'),
       ROUND(1000 + RAND(44) * 499000, 2)
FROM seq;
ANALYZE TABLE orders;
```

만들어진 데이터: 10만 행, 상태별로 COMPLETED 70,037행, PENDING 10,087행, PROCESSING 10,012행, CANCELLED 9,864행이다. 2024년 주문은 33,381행이고 그중 COMPLETED는 23,270행(전체의 23%)이다.
:::

### 튜닝 전 쿼리

```sql
-- 2024년 월별 매출 집계
SELECT
    YEAR(order_date)  AS year,
    MONTH(order_date) AS month,
    SUM(total_amount) AS revenue
FROM orders
WHERE YEAR(order_date) = 2024
  AND status = 'COMPLETED'
GROUP BY YEAR(order_date), MONTH(order_date)
ORDER BY month;
```

결과는 12행이다.

| year | month | revenue |
|---|---|---|
| 2024 | 1 | 531927737.21 |
| 2024 | 2 | 542306903.91 |
| 2024 | 3 | 541429953.81 |
| 2024 | 4 | 563479411.99 |
| 2024 | 5 | 556928344.96 |
| 2024 | 6 | 554883731.04 |
| 2024 | 7 | 542473670.31 |
| 2024 | 8 | 551385037.56 |
| 2024 | 9 | 514970455.02 |
| 2024 | 10 | 524566743.63 |
| 2024 | 11 | 492616108.74 |
| 2024 | 12 | 501390089.78 |

### 튜닝 전 EXPLAIN 결과

보조 인덱스가 없는 상태의 EXPLAIN이다.

| id | select_type | table | type | key | rows | Extra |
|----|-------------|-------|------|-----|------|-------|
| 1 | SIMPLE | orders | <strong>ALL</strong> | NULL | 100113 | Using where; Using temporary; Using filesort |

- `type: ALL` → 풀스캔
- `key: NULL` → 인덱스 미사용
- `Using temporary` → 월별로 묶으려고(GROUP BY) 임시 테이블을 만든다
- `Using filesort` → ORDER BY month를 위해 따로 정렬한다
- 실행 시간 21.1ms (5회 중앙값)

EXPLAIN ANALYZE로 보면 실제로 10만 행을 모두 읽어 23,270행을 남겼다(2절 슬로우 로그의 Rows_examined 100,012와 같은 이야기다).

```
-> Sort: `month`  (actual time=56.8..56.8 rows=12 loops=1)
    -> Table scan on <temporary>  (actual time=56.8..56.8 rows=12 loops=1)
        -> Aggregate using temporary table  (actual time=56.8..56.8 rows=12 loops=1)
            -> Filter: ((orders.`status` = 'COMPLETED') and (year(orders.order_date) = 2024))  (cost=10103 rows=33381) (actual time=0.491..51.9 rows=23270 loops=1)
                -> Table scan on orders  (cost=10103 rows=100144) (actual time=0.467..42.1 rows=100000 loops=1)
```

이 트리의 시간(56.8ms)은 이 한 번 실행에서 잰 값이다. 같은 쿼리도 실행할 때마다 시간이 달라서, 비교에는 5번 잰 중앙값(21.1ms)을 쓴다.

### 원인 분석

`YEAR(order_date) = 2024` 조건이 컬럼에 함수를 적용해 인덱스를 무력화한다. `status` 컬럼도 인덱스가 없어 풀스캔이 발생한다.

### 튜닝 적용

```sql
-- 1단계: 복합 인덱스 추가
CREATE INDEX idx_orders_status_date
    ON orders(status, order_date);

-- 2단계: 쿼리 개선 (함수 제거 → 범위 조건으로 변환)
SELECT
    YEAR(order_date)  AS year,
    MONTH(order_date) AS month,
    SUM(total_amount) AS revenue
FROM orders
WHERE order_date >= '2024-01-01'
  AND order_date <  '2025-01-01'
  AND status = 'COMPLETED'
GROUP BY YEAR(order_date), MONTH(order_date)
ORDER BY month;
```

인덱스 컬럼 순서는 16장의 원칙대로 등호 조건(status)을 앞에, 범위 조건(order_date)을 뒤에 두었다. 고친 쿼리의 결과도 위와 똑같은 12행이다.

### 튜닝 후 EXPLAIN 결과

기대와 달리 옵티마이저는 새 인덱스를 쓰지 않았다.

| type | possible_keys | key | rows | filtered | Extra |
|---|---|---|---|---|---|
| ALL | idx_orders_status_date | NULL | 100113 | 45.46 | Using where; Using temporary; Using filesort |

possible_keys에 인덱스가 있으니 "쓸 수는 있지만 안 쓰기로 했다"는 뜻이다. 고를 행이 23,270행(전체의 23%)이라, 인덱스로 찾은 뒤 행마다 테이블을 다시 찾아가는 비용이 테이블을 한 번 쭉 읽는 비용보다 크다고 판단했다. 실행 시간도 21.9ms로 튜닝 전과 같다.

`FORCE INDEX (idx_orders_status_date)`로 인덱스를 강제하면 이렇게 된다.

| type | key | key_len | rows | Extra |
|---|---|---|---|---|
| <strong>range</strong> | idx_orders_status_date | 87 | 45512 | Using index condition; Using temporary; Using filesort |

- `type: range` → 인덱스 범위 스캔
- `key: idx_orders_status_date` → 인덱스 사용
- key_len 87 → status(VARCHAR(20), 82바이트)와 order_date(DATETIME, 5바이트)를 모두 탐색에 썼다
- rows 45,512는 추정치이고, 실제로 읽은 행은 23,270이다(100,000에서 77% 감소)
- 실행 시간 20.5ms → 읽은 행은 크게 줄었는데 시간은 거의 그대로다

읽는 행이 4분의 1로 줄었는데도 빨라지지 않은 이유는, 그 23,270행을 테이블에서 하나씩 다시 찾아가기 때문이다. 쭉 이어서 읽는 10만 행과 여기저기 찾아가는 2만 3천 행의 비용이 비슷했던 셈이다. 읽는 행이 줄었다는 것만 보고 끝냈다면 시간은 그대로라는 것을 놓쳤을 것이다.

### 한 걸음 더: 커버링 인덱스

이 쿼리가 쓰는 컬럼은 status, order_date, total_amount 셋뿐이다. 셋을 모두 담은 인덱스를 만들면 테이블을 다시 찾아갈 필요가 없다.

```sql
CREATE INDEX idx_orders_status_date_amount
    ON orders(status, order_date, total_amount);
```

| type | key | key_len | rows | Extra |
|---|---|---|---|---|
| range | idx_orders_status_date_amount | 87 | 44548 | Using where; Using index; Using temporary; Using filesort |

```
-> Sort: `month`  (actual time=28.8..28.8 rows=12 loops=1)
    -> Table scan on <temporary>  (actual time=28.7..28.7 rows=12 loops=1)
        -> Aggregate using temporary table  (actual time=28.7..28.7 rows=12 loops=1)
            -> Filter: ((orders.`status` = 'COMPLETED') and (orders.order_date >= TIMESTAMP'2024-01-01 00:00:00') and (orders.order_date < TIMESTAMP'2025-01-01 00:00:00'))  (cost=9435 rows=44548) (actual time=0.147..22.2 rows=23270 loops=1)
                -> Covering index range scan on orders using idx_orders_status_date_amount over (status = 'COMPLETED' AND '2024-01-01 00:00:00' <= order_date < '2025-01-01 00:00:00')  (cost=9435 rows=44548) (actual time=0.145..16 rows=23270 loops=1)
```

옵티마이저가 스스로 이 인덱스를 골랐고, Extra에 `Using index`, 트리에 `Covering index range scan`이 보인다. 인덱스에서 23,270항목만 읽고 테이블은 읽지 않는다. 실행 시간은 10.5ms(5회 중앙값)로 튜닝 전의 절반이 됐다.

### 튜닝 전후 비교

![실습 튜닝 전후 비교: 실행 계획, 읽은 행, 실행 시간](/images/study-database/17-before-after-light.png)
![실습 튜닝 전후 비교: 실행 계획, 읽은 행, 실행 시간](/images/study-database/17-before-after-dark.png)

| 단계 | type | 실제로 읽은 것 | 시간(5회 중앙값) |
|---|---|---|---|
| 튜닝 전 (함수 조건, 인덱스 없음) | ALL | 테이블 100,000행 | 21.1ms |
| 인덱스 추가 + 범위 조건 (옵티마이저 선택) | ALL | 테이블 100,000행 | 21.9ms |
| 같은 쿼리, 인덱스 강제 | range | 인덱스 23,270항목 + 테이블 23,270행 | 20.5ms |
| 커버링 인덱스 | range | 인덱스 23,270항목만 | 10.5ms |

이 실습에서 얻을 교훈은 넷이다.

1. 인덱스를 만들어도 옵티마이저가 안 쓸 수 있다. 고를 행이 많으면 풀 스캔이 더 싸다.
2. EXPLAIN의 rows가 줄었다고 빨라진 것은 아니다. 실제 시간을 재야 한다.
3. 테이블을 다시 찾아가는 비용을 없애는 커버링 인덱스가 이 쿼리에는 효과가 컸다.
4. 효과의 크기는 쿼리가 고르는 비율에 달렸다. 같은 쿼리를 한 달치(2024년 3월, COMPLETED 1,881행)로 좁히면 (status, order_date) 인덱스만으로 3.7ms, 풀 스캔은 20.4ms였다. 1년치처럼 넓은 범위를 자주 집계해야 한다면 커버링 인덱스나 미리 집계해 둔 요약 테이블([반정규화 실전](/study/db-optimization/06-denormalization))을 검토한다.

마지막으로, 고친 쿼리의 결과가 원래 쿼리와 같은지 확인했다. 두 쿼리 모두 같은 12행(위 표)을 돌려줬다. 4절의 9090.91 경계 사례처럼 범위를 옮기다 몇 행을 빠뜨리는 실수가 흔하므로, 튜닝 뒤에는 결과 비교를 빼먹지 않는다.

::: tip 핵심 정리
- 슬로우 쿼리 분석 순서: 로그 식별 → EXPLAIN → 원인 파악 → 개선 → 재확인. 이 순환을 목표에 닿을 때까지 반복한다.
- 컬럼에 함수나 연산을 적용하거나 문자열 컬럼을 숫자와 비교하면 인덱스가 무력화된다. 컬럼은 그대로 두고 상수 쪽을 바꾼다.
- `SELECT *` 대신 필요한 컬럼만 명시하고, `DEPENDENT SUBQUERY`가 보이는 상관 서브쿼리는 조인으로 변환한다. 단순한 IN 서브쿼리는 MySQL이 이미 조인처럼 처리한다.
- 복합 인덱스 컬럼 순서는 등호 조건, 범위 조건, 정렬을 보고 정한다. WHERE에 적는 순서는 상관없다.
- 대량 DML은 배치로 나눠 처리해 락 경합과 언두 로그 증가를 억제한다. 깊은 페이지는 커서 기반 페이징으로 바꾼다.
- 튜닝 효과는 EXPLAIN ANALYZE, 여러 번 잰 시간, 결과 비교로 검증한다. rows가 줄어도 빨라지지 않을 수 있다.
:::

## 다음 챕터

- 다음: [18장 트랜잭션과 ACID: 전부 되거나 전혀 안 되거나](/study/database/18-transaction-acid)
