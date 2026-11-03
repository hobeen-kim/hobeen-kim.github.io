---
title: "데이터베이스 객체: 뷰, 저장 프로시저, 트리거, 시퀀스"
description: "테이블 말고도 데이터베이스 안에 저장해 두고 쓰는 뷰, Materialized View, 저장 프로시저, 트리거, 시퀀스, 시노님, 사용자 정의 함수의 쓰임과 장단점을 실제 실행 결과로 익힌다."
date: 2026-04-14
tags: [데이터베이스, VIEW, 저장프로시저, 트리거, 시퀀스]
prev: /study/database/08-window-function
next: /study/database/10-normalization
---

# 데이터베이스 객체: 뷰, 저장 프로시저, 트리거, 시퀀스

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 뷰(View)란 무엇이고 장단점은?
뷰는 SELECT 쿼리에 이름을 붙여 저장해 둔 가상 테이블이다. 데이터를 따로 저장하지 않고, 뷰를 조회할 때마다 정의된 쿼리가 원래 테이블에서 실행된다.

장점은 세 가지다. 첫째, 보안이다. 급여 같은 민감한 컬럼을 뺀 뷰에만 SELECT 권한을 주면 그 사용자는 원래 테이블을 볼 수 없다. 둘째, 편의다. 복잡한 JOIN을 뷰로 저장해 두면 쓰는 쪽은 SELECT * FROM 뷰 한 줄이면 된다. 셋째, 독립성이다. 테이블 구조가 바뀌어도 뷰 정의만 고치면 뷰를 쓰는 쿼리는 그대로 둘 수 있다.

단점도 있다. 조회할 때마다 쿼리가 실행되므로 복잡한 뷰나 뷰 위에 쌓은 뷰는 느리고, 실제로 무엇이 실행되는지 보기 어렵다. MySQL과 PostgreSQL에서는 뷰에 인덱스를 만들 수 없다. 집계나 JOIN이 들어간 뷰로는 INSERT, UPDATE를 못 하는 경우가 많다. 자세한 설명은 2절에 있다.
:::

::: details Q2. (기본) 뷰로 INSERT, UPDATE, DELETE를 할 수 있는가?
조건을 갖춘 "업데이트 가능한 뷰"라면 할 수 있고, 변경은 원래 테이블에 반영된다.

가장 안전한 기준은 테이블 하나만 쓰고 DISTINCT, GROUP BY, HAVING, 집계 함수, UNION, SELECT 목록의 서브쿼리가 없는 뷰다. 뷰의 한 행이 원래 테이블의 한 행에 그대로 대응해야 DBMS가 어느 행을 바꿀지 정할 수 있기 때문이다. INSERT는 조건이 하나 더 있다. 뷰에 없는 컬럼은 기본값이나 NULL로 채워지므로, NOT NULL인데 기본값이 없는 컬럼이 뷰에서 빠져 있으면 MySQL은 오류 1423을 낸다.

DBMS마다 세부가 다르다. MySQL은 INNER JOIN 뷰에서 한 테이블의 컬럼만 바꾸는 UPDATE는 허용하지만 DELETE는 막고, LEFT JOIN 뷰는 업데이트할 수 없다. PostgreSQL은 FROM에 테이블이 하나인 뷰만 자동으로 업데이트할 수 있다. 뷰에 WITH CHECK OPTION을 붙이면 뷰 조건을 벗어나게 바꾸는 변경을 막는다. 자세한 설명은 2절에 있다.
:::

::: details Q3. (심화) 뷰와 Materialized View의 차이는?
일반 뷰는 쿼리만 저장하고 조회할 때마다 계산하며, Materialized View(구체화된 뷰)는 쿼리 결과를 실제로 저장해 두고 그 결과를 읽는다.

그래서 Materialized View는 무거운 집계도 저장된 결과만 읽어 빠르다. 대신 원래 테이블이 바뀌어도 REFRESH 하기 전까지는 옛 결과를 보여 준다. PostgreSQL에서 직원 급여를 올린 뒤 조회해도 합계가 그대로이고, REFRESH MATERIALIZED VIEW를 실행해야 바뀌는 것을 직접 확인할 수 있다.

PostgreSQL과 Oracle은 Materialized View를 지원하고 MySQL은 지원하지 않는다(CREATE MATERIALIZED VIEW가 문법 오류다). MySQL에서는 요약 테이블을 만들고 배치 작업으로 주기적으로 채워 같은 효과를 낸다. PostgreSQL의 REFRESH는 큰 갱신을 하는 동안 조회를 막을 수 있다. CONCURRENTLY 옵션을 쓰면 조회를 막지 않지만, 뷰에 UNIQUE 인덱스가 있어야 한다. 자세한 설명은 3절에 있다.
:::

::: details Q4. (기본) 저장 프로시저란 무엇이고 장단점은?
저장 프로시저는 여러 SQL 문과 조건문, 반복문을 하나로 묶어 이름을 붙여 DB 서버에 저장해 둔 프로그램이다. CALL 이름(인자)로 실행한다.

장점은 여러 SQL을 한 번의 호출로 실행해 네트워크 왕복을 줄이는 것, 여러 애플리케이션이 같은 로직을 재사용하는 것, 테이블 권한 대신 프로시저 실행 권한만 줘서 데이터에 접근하는 길을 좁히는 것이다.

단점은 비즈니스 로직이 애플리케이션 코드와 DB 두 곳으로 나뉘는 것이다. 버전 관리, 코드 리뷰, 단위 테스트, 배포, 디버깅이 애플리케이션 코드보다 어렵다. 문법이 DBMS마다 달라 DB를 바꾸기 어렵고, 계산이 늘리기 어려운 DB 서버의 CPU를 쓴다.

"프로시저는 미리 컴파일돼 빠르다"는 말은 DBMS마다 다르다. MySQL은 프로시저를 세션마다 한 번 해석해 그 세션 안에서만 캐시한다. 자세한 설명은 4절에 있다.
:::

::: details Q5. (기본) 실무에서 저장 프로시저와 트리거에 비즈니스 로직을 잘 두지 않는 이유는?
로직이 두 곳에 흩어지고, 테스트·배포·디버깅이 어렵고, 특정 DBMS에 묶이기 때문이다.

1. 로직 분산: 주문 규칙 일부는 Java 코드에, 일부는 프로시저에 있으면 전체 흐름을 한곳에서 볼 수 없다. 트리거는 부르는 코드에 흔적조차 없다.
2. 테스트와 배포: 애플리케이션 코드는 단위 테스트와 CI, 롤백이 익숙하다. DB 안의 코드는 마이그레이션으로 따로 배포하고, 테스트에도 실제 DB가 필요하다.
3. 디버깅: 중단점, 로그, 스택 트레이스 같은 도구가 빈약하다.
4. DB 종속: MySQL과 PostgreSQL의 프로시저 문법이 달라 DB를 바꾸면 다시 써야 한다.
5. 확장: 애플리케이션 서버는 늘리기 쉽지만 DB 서버는 늘리기 어렵다.

그래도 쓰는 곳이 있다. 대량 데이터 배치, 네트워크 왕복을 크게 줄여야 하는 처리, 어느 경로로 데이터가 바뀌든 꼭 남겨야 하는 감사 기록, DB 중심으로 만든 기존 시스템이다. 자세한 설명은 4절과 5절에 있다.

면접 팁: "쓰면 안 된다"고 잘라 말하기보다 장단점과 쓰는 경우를 함께 말하면 균형 잡힌 답이 된다.
:::

::: details Q6. (기본) 트리거란 무엇이고 사용할 때 주의할 점은?
트리거는 테이블에 INSERT, UPDATE, DELETE가 일어날 때 DB가 자동으로 실행하는 프로그램이다. 변경 전에 도는 BEFORE 트리거는 값 검증과 변환에, 변경 후에 도는 AFTER 트리거는 감사 로그와 연관 테이블 갱신에 주로 쓴다. 트리거 안에서 NEW는 바뀐 뒤의 값, OLD는 바뀌기 전의 값이다.

주의할 점은 다음과 같다.

- 숨은 동작: 코드에 보이지 않아 "누가 이 값을 바꿨나"를 추적하기 어렵다.
- 성능: MySQL 트리거는 행 단위라서 1만 행을 바꾸는 UPDATE 한 번에 1만 번 실행된다.
- 같은 트랜잭션: 트리거가 실패하면 원래 문장도 실패하고, 롤백하면 트리거가 남긴 기록도 사라진다.
- 제약: MySQL은 트리거가 자기를 실행시킨 테이블을 다시 바꾸면 오류 1442를 내고, 외래 키의 CASCADE로 지워진 행에는 트리거를 실행하지 않는다.
- NULL 비교: `IF OLD.salary <> NEW.salary`처럼 비교하면 NULL에서 값으로 바뀐 경우를 놓친다. MySQL에서는 NULL 안전 비교 `<=>`를 쓴다.

자세한 설명은 5절에 있다.
:::

::: details Q7. (기본) 시퀀스와 AUTO_INCREMENT의 차이는?
둘 다 겹치지 않는 번호를 만들지만, 시퀀스는 테이블과 따로 존재하는 독립 객체이고 AUTO_INCREMENT는 테이블의 컬럼 하나에 붙은 속성이다.

시퀀스(Oracle, PostgreSQL)는 nextval로 INSERT 전에 번호를 미리 받을 수 있고, 시퀀스 하나를 여러 테이블이 나눠 쓸 수도 있다. AUTO_INCREMENT(MySQL)는 INSERT할 때 번호가 정해지고, 넣은 뒤 LAST_INSERT_ID()로 확인한다. MySQL에는 CREATE SEQUENCE가 없다.

공통점은 둘 다 번호에 빈 곳이 생길 수 있다는 점이다. 시퀀스의 nextval은 트랜잭션을 롤백해도 되돌아가지 않고, AUTO_INCREMENT도 롤백한 INSERT의 번호를 다시 쓰지 않는다. 그래서 "번호가 빠짐없이 이어져야 한다"는 요구(예: 세금계산서 일련번호)에는 그대로 쓰면 안 된다.

실무 예로 JPA(Hibernate)에서 IDENTITY 전략(AUTO_INCREMENT를 쓰는 방식)은 INSERT를 실행해야 id를 알 수 있어서 JDBC 배치 INSERT가 꺼진다. SEQUENCE 전략은 번호를 미리 받아 두므로 배치로 넣을 수 있다. 자세한 설명은 6절에 있다.
:::

::: details Q8. (기본) 저장 프로시저와 사용자 정의 함수의 차이는?
함수는 반드시 값 하나를 돌려주고 SELECT 같은 SQL 식 안에서 쓰며, 프로시저는 CALL로 따로 실행하고 OUT 매개변수나 결과 집합으로 여러 값을 돌려줄 수 있다.

| 구분 | 저장 프로시저 | 사용자 정의 함수 |
|---|---|---|
| 부르는 법 | `CALL 이름(...)` | `SELECT 이름(컬럼) FROM ...` |
| 돌려주는 것 | 없거나 여러 개(OUT, 결과 집합) | 값 하나(RETURN) |
| 트랜잭션 제어 | MySQL은 COMMIT, ROLLBACK 가능 | MySQL은 불가(오류 1422) |

함수는 SQL 문 안에서 행마다 불릴 수 있으므로 부작용이 없어야 안전하다. 그래서 MySQL은 함수 안의 COMMIT을 막고, 바이너리 로그가 켜져 있으면 DETERMINISTIC 같은 성격 선언을 요구한다(오류 1418). PostgreSQL도 함수 안에서 COMMIT하면 오류가 나고, 11 버전부터 생긴 프로시저에서만 트랜잭션을 제어할 수 있다. 자세한 설명은 8절에 있다.
:::

::: info 학습 목표
- 뷰가 무엇인지, 장단점과 뷰로 데이터를 바꿀 수 있는 조건을 설명할 수 있다.
- 뷰와 Materialized View의 차이를 설명할 수 있다.
- 저장 프로시저와 사용자 정의 함수를 만들어 부르고, IN/OUT/INOUT 매개변수와 둘의 차이를 설명할 수 있다.
- 트리거의 BEFORE/AFTER와 NEW/OLD를 이해하고, 감사 로그 예와 주의점을 설명할 수 있다.
- 시퀀스와 AUTO_INCREMENT의 차이를 설명하고, 실무에서 저장 프로시저와 트리거를 아끼는 이유를 균형 있게 말할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [3장 DDL과 DCL](/study/database/03-ddl-dcl)(CREATE, GRANT), [5장 JOIN](/study/database/05-join)(뷰 예제의 LEFT JOIN), [7장 집계와 GROUP BY](/study/database/07-aggregation)
- 이 장에서 처음 나오는 말
  - 데이터베이스 객체: 데이터베이스 안에 이름을 붙여 저장해 두고 CREATE, DROP으로 관리하는 대상이다. 테이블, 인덱스, 뷰가 모두 객체다.
  - 뷰(view): SELECT 쿼리에 이름을 붙여 저장한 가상 테이블이다.
  - 저장 프로시저(stored procedure): 여러 SQL을 묶어 DB 서버에 저장해 둔 프로그램이다. CALL로 실행한다.
  - 트리거(trigger): 테이블에 INSERT, UPDATE, DELETE가 일어나면 DB가 자동으로 실행하는 프로그램이다.
  - 시퀀스(sequence): 겹치지 않는 번호를 차례로 내주는 번호표 발급기다.
  - 사용자 정의 함수(UDF): 사용자가 만들어 SQL 식 안에서 쓰는, 값 하나를 돌려주는 함수다.
:::

회사 서류 보관실에 비유해 보자. 테이블은 실제 서류가 든 서랍이다. 뷰는 "자주 찾는 서류만 골라 보여 주는 안내 창구", 저장 프로시저는 "정해진 순서대로 일을 처리하는 업무 매뉴얼", 트리거는 "서류가 바뀌면 자동으로 사본을 남기는 장치", 시퀀스는 "번호표 발급기"다. 모두 데이터베이스 안에 이름을 붙여 저장해 두고 쓰는 것이라 데이터베이스 객체라고 부른다. 이 장은 각 객체를 MySQL과 PostgreSQL에서 직접 만들어 보고, 언제 쓰고 언제 아끼는지를 정리한다.

## 1. 데이터베이스 객체란

지금까지는 테이블과 그 테이블에 보내는 쿼리만 다뤘다. 실무 데이터베이스 안에는 테이블 말고도 이름이 붙은 것이 많다. 이 절은 그 지도를 먼저 그려 둔다.

<strong>데이터베이스 객체(database object)</strong>는 데이터베이스(스키마) 안에 이름을 붙여 저장해 두고, CREATE로 만들고 DROP으로 지우는 대상이다. 객체를 만들고 바꾸는 SQL은 [3장](/study/database/03-ddl-dcl)의 DDL(Data Definition Language, 데이터의 구조를 정의하는 SQL)이다.

![테이블을 중심으로 한 데이터베이스 객체: 뷰, 인덱스, 트리거, 시퀀스, 시노님, 저장 프로시저, 사용자 정의 함수](/images/study-database/09-db-objects-map-light.png)
![테이블을 중심으로 한 데이터베이스 객체: 뷰, 인덱스, 트리거, 시퀀스, 시노님, 저장 프로시저, 사용자 정의 함수](/images/study-database/09-db-objects-map-dark.png)

| 객체 | 저장하는 것 | 언제 실행되나 | 다루는 곳 |
|---|---|---|---|
| 테이블 | 실제 데이터(행) | 쿼리가 읽고 쓸 때 | 3~4장 |
| 인덱스 | 빨리 찾으려고 정렬해 둔 키와 행의 위치 | 검색할 때 DB가 골라 쓴다 | [13장](/study/database/13-index-structure) |
| 뷰 | SELECT 쿼리(데이터는 없다) | 뷰를 조회할 때 | 2절 |
| Materialized View | SELECT 쿼리와 그 결과 | REFRESH 할 때 계산하고, 조회는 저장된 결과를 읽는다 | 3절 |
| 저장 프로시저 | SQL 묶음(프로그램) | CALL로 부를 때 | 4절 |
| 트리거 | SQL 묶음(프로그램) | 테이블이 바뀔 때 자동으로 | 5절 |
| 시퀀스 | 다음에 내줄 번호 | nextval을 부를 때 | 6절 |
| 시노님 | 다른 객체의 별명 | 별명을 쓸 때 | 7절 |
| 사용자 정의 함수 | 값을 계산하는 프로그램 | SQL 식 안에서 부를 때 | 8절 |

예제는 7장의 employees(직원 7명)와 departments(부서 3개)를 쓴다. 강서아는 급여가 NULL이고, 윤시우는 부서가 NULL이며, 인사팀(30)에는 직원이 없다.

| emp_id | emp_name | dept_id | salary |
|---|---|---|---|
| 1 | 김민준 | 10 | 6000000 |
| 2 | 이서연 | 10 | 5200000 |
| 3 | 박도윤 | 10 | 5200000 |
| 4 | 최지우 | 20 | 3800000 |
| 5 | 정하준 | 20 | 2900000 |
| 6 | 강서아 | 20 | `NULL` |
| 7 | 윤시우 | `NULL` | 4500000 |

| dept_id | dept_name |
|---|---|
| 10 | 개발팀 |
| 20 | 영업팀 |
| 30 | 인사팀 |

예제는 따로 밝히지 않으면 MySQL 8.4 문법이고, 결과는 MySQL 8.4에서 실제로 실행해 얻었다. PostgreSQL 18로 실행한 예제는 코드 첫 줄에 적었다. 데이터를 바꾸는 실험은 트랜잭션 안에서 하고 ROLLBACK으로 되돌렸다. 그래서 다음 예제는 늘 위의 데이터에서 시작한다.

## 2. 뷰(VIEW)

### 가상 테이블

같은 JOIN 쿼리를 여러 화면과 보고서에서 되풀이해 쓴다면, 그 쿼리에 이름을 붙여 저장해 두고 싶어진다. 이 절은 그렇게 저장한 쿼리, 곧 뷰를 본다.

<strong>뷰(VIEW)</strong>는 하나 이상의 테이블에 대한 SELECT 쿼리를 저장해 둔 가상의 테이블이다. 실제 데이터를 저장하지 않고, 뷰를 조회할 때마다 정의된 쿼리가 실행된다.

![뷰를 조회하면 저장된 SELECT가 그때 원래 테이블에서 실행되어 결과가 돌아온다](/images/study-database/09-view-virtual-table-light.png)
![뷰를 조회하면 저장된 SELECT가 그때 원래 테이블에서 실행되어 결과가 돌아온다](/images/study-database/09-view-virtual-table-dark.png)

쇼핑몰의 "저장한 검색 조건"과 비슷하다. "10만 원 이하, 무료 배송" 조건을 저장해 두면 누를 때마다 그 순간의 상품으로 다시 검색한다. 뷰도 결과가 아니라 검색 조건(쿼리)을 저장하므로, 원래 테이블이 바뀌면 다음 조회부터 바뀐 결과가 나온다. 비유가 맞지 않는 점도 있다. 결과 자체를 저장해 두는 뷰도 있는데, 3절의 Materialized View가 그것이다.

### CREATE VIEW 문법

```sql
CREATE VIEW v_emp_dept AS
SELECT
    e.emp_id,
    e.emp_name,
    e.salary,
    d.dept_name
FROM employees e
LEFT JOIN departments d ON e.dept_id = d.dept_id;

-- 뷰 사용
SELECT * FROM v_emp_dept WHERE dept_name = '개발팀';

-- 뷰 수정
CREATE OR REPLACE VIEW v_emp_dept AS
SELECT ...;

-- 뷰 삭제
DROP VIEW v_emp_dept;
```

줄 단위로 읽어 보자.

- `CREATE VIEW 이름 AS SELECT ...`: SELECT에 이름을 붙여 저장한다. 이때 쿼리는 실행되지 않는다.
- 뷰 사용: 뷰는 테이블처럼 FROM에 쓰고 WHERE, ORDER BY도 붙인다.
- `CREATE OR REPLACE VIEW`: 같은 이름의 뷰가 있으면 정의를 바꾼다. MySQL과 PostgreSQL 모두 지원한다.
- `DROP VIEW`: 뷰만 지운다. 저장된 것이 쿼리뿐이므로 원래 테이블의 데이터는 그대로다.

뷰 전체를 조회한 결과다.

```sql
SELECT * FROM v_emp_dept;
```

| emp_id | emp_name | salary | dept_name |
|---|---|---|---|
| 1 | 김민준 | 6000000 | 개발팀 |
| 2 | 이서연 | 5200000 | 개발팀 |
| 3 | 박도윤 | 5200000 | 개발팀 |
| 4 | 최지우 | 3800000 | 영업팀 |
| 5 | 정하준 | 2900000 | 영업팀 |
| 6 | 강서아 | `NULL` | 영업팀 |
| 7 | 윤시우 | 4500000 | `NULL` |

LEFT JOIN이라 부서가 없는 윤시우도 남고 dept_name은 NULL이다. 직원이 없는 인사팀은 나오지 않는다. 왼쪽 테이블이 employees이기 때문이다([5장 JOIN](/study/database/05-join)). `WHERE dept_name = '개발팀'`을 붙인 결과는 김민준, 이서연, 박도윤 세 행이다.

### 뷰의 장점

- <strong>보안</strong>: 민감한 컬럼(급여, 주민번호 등)을 제외한 뷰를 사용자에게 제공해 직접 테이블 접근을 차단한다.
- <strong>편의성</strong>: 복잡한 JOIN 쿼리를 뷰로 정의해두면 사용자는 단순한 SELECT만 작성하면 된다.
- <strong>독립성</strong>: 테이블 구조가 바뀌어도 뷰 정의만 수정하면 기존 쿼리를 유지할 수 있다.

보안 장점을 직접 확인해 보자. 급여를 뺀 뷰를 만들고, 읽기 전용 계정에는 그 뷰의 SELECT 권한만 준다. GRANT는 [3장](/study/database/03-ddl-dcl)의 DCL(Data Control Language, 권한을 다루는 SQL)이다.

```sql
-- 급여(salary)를 뺀 뷰
CREATE VIEW v_emp_public AS
SELECT emp_id, emp_name, dept_id FROM employees;

-- 읽기 전용 계정에는 뷰만 보여 준다
CREATE USER 'd04_reader'@'%' IDENTIFIED BY '비밀번호';
GRANT SELECT ON d04.v_emp_public TO 'd04_reader'@'%';
```

d04_reader로 접속해 뷰를 조회하면 결과가 나온다.

```sql
SELECT * FROM v_emp_public WHERE emp_id <= 2;
```

| emp_id | emp_name | dept_id |
|---|---|---|
| 1 | 김민준 | 10 |
| 2 | 이서연 | 10 |

같은 계정으로 원래 테이블의 급여를 조회하면 거부된다.

```
SELECT emp_name, salary FROM employees;
ERROR 1142 (42000): SELECT command denied to user 'd04_reader'@'localhost' for table 'employees'
```

필요한 것만 보여 주는 이 방식이 최소 권한 원칙이다. 권한 설계는 [23장 데이터베이스 보안](/study/database/23-db-security)에서 다룬다.

### 뷰의 단점

- 뷰는 실행 시점에 쿼리가 다시 실행되므로, 복잡한 뷰는 성능이 저하될 수 있다.
- 일부 DBMS에서는 뷰에 대한 인덱스를 바로 활용하지 못한다.

두 단점을 MySQL에서 확인해 보자.

먼저 뷰에는 인덱스를 직접 만들 수 없다.

```
CREATE INDEX idx_v ON v_emp_dept (emp_name);
ERROR 1347 (HY000): 'd04.v_emp_dept' is not BASE TABLE
```

대신 단순한 뷰는 원래 테이블의 인덱스를 그대로 쓴다. MySQL은 뷰 정의와 바깥 쿼리를 하나로 합쳐(MERGE) 실행하기 때문이다. `EXPLAIN SELECT * FROM v_emp_dept WHERE emp_id = 1`의 실행 계획에서 주요 칸만 옮기면 다음과 같다.

| select_type | table | type | key |
|---|---|---|---|
| SIMPLE | e | const | PRIMARY |
| SIMPLE | d | const | PRIMARY |

SIMPLE은 서브쿼리 없는 쿼리 하나로 처리됐다는 뜻이고, `key`가 PRIMARY이므로 두 테이블 모두 기본 키 인덱스로 한 행씩만 읽었다. 실행 계획을 읽는 법은 [14장](/study/database/14-execution-plan)에서 다룬다.

집계가 들어간 뷰는 다르다. 부서별 통계 뷰 `v_dept_stats`(GROUP BY dept_id로 COUNT와 AVG를 구하는 뷰)를 `WHERE dept_id = 10`으로 조회하면 실행 계획이 이렇게 바뀐다.

| id | select_type | table | type | key |
|---|---|---|---|---|
| 1 | PRIMARY | `<derived2>` | system | `NULL` |
| 2 | DERIVED | employees | ALL | `NULL` |

DERIVED는 뷰의 결과를 임시 테이블로 먼저 만든다는 뜻이고, `type`이 ALL이라 employees를 처음부터 끝까지 읽었다. 원래 테이블이 크면 조회할 때마다 이 작업이 되풀이된다. 뷰 위에 다시 뷰를 쌓으면 겉으로는 `SELECT * FROM 뷰` 한 줄이지만 실제로는 큰 쿼리가 숨어 있어서, 느려진 원인을 찾기 어려워진다.

원래 테이블을 바꿀 때 뷰도 함께 챙겨야 한다는 점도 단점이다. 뷰가 쓰는 컬럼 이름을 바꿔 보면 DBMS마다 반응이 다르다.

- MySQL 8.4는 컬럼 이름 변경을 막지 않는다. 대신 뷰가 깨진 채로 남아, 다음 조회 때 `ERROR 1356: View ... references invalid table(s) or column(s)`가 난다.
- PostgreSQL 18은 이름 변경을 뷰가 알아서 따라가 계속 동작한다. 뷰가 쓰는 컬럼을 지우려 하면 `cannot drop column ... because other objects depend on it` 오류로 막는다.

### 업데이트 가능 뷰 조건

뷰는 조회만 하는 것이 아니다. 조건을 갖추면 뷰에 INSERT, UPDATE, DELETE를 해서 원래 테이블을 바꿀 수 있다. 이 절은 그 조건을 본다.

뷰를 통해 INSERT/UPDATE/DELETE를 수행하려면 다음 조건을 모두 만족해야 한다.

- 단일 테이블을 기반으로 한다.
- DISTINCT, GROUP BY, HAVING, 집계 함수를 사용하지 않는다.
- 서브쿼리를 포함하지 않는다.
- 모든 NOT NULL 컬럼이 뷰에 포함된다.

조건의 핵심은 하나다. 뷰의 한 행이 원래 테이블의 한 행에 그대로 대응해야 한다. 그래야 "뷰의 이 행을 바꾸라"는 요청을 "원래 테이블의 저 행을 바꾸라"로 옮길 수 있다. GROUP BY로 세 명을 한 행으로 묶은 뷰에서 "직원 수를 10으로 바꿔라"라고 하면, 원래 테이블의 무엇을 바꿔야 할지 정할 수 없다.

위 목록은 여러 DBMS에서 통하는 안전한 기준이고, 실제 규칙은 DBMS마다 조금씩 다르다. MySQL 8.4에서 뷰 다섯 개를 만들어 직접 바꿔 본 결과는 다음과 같다. `IS_UPDATABLE`은 MySQL이 `information_schema.VIEWS`에 적어 두는 "업데이트 가능 여부"다.

| 뷰 | 정의 | IS_UPDATABLE | 실험 결과 |
|---|---|---|---|
| v_emp_public | employees 한 테이블, 컬럼 일부 | YES | UPDATE, INSERT, DELETE 모두 된다 |
| v_emp_salary | employees 한 테이블, emp_id와 salary만 | YES | UPDATE는 된다. INSERT는 오류 1423(뷰에 없는 emp_name이 NOT NULL이고 기본값이 없다) |
| v_dept_stats | GROUP BY와 집계 함수 | NO | UPDATE 오류 1288(The target table ... is not updatable) |
| v_emp_dept | LEFT JOIN | NO | UPDATE 오류 1288 |
| v_emp_dept_inner | INNER JOIN | YES | 한 테이블의 컬럼만 바꾸는 UPDATE는 된다. DELETE는 오류 1395(Can not delete from join view) |

두 가지를 알 수 있다.

- "모든 NOT NULL 컬럼이 뷰에 포함된다"는 INSERT의 조건이다. 뷰로 INSERT하면 뷰에 없는 컬럼은 기본값이나 NULL로 채워지는데, NOT NULL이면서 기본값이 없는 컬럼은 채울 값이 없다. UPDATE는 이 조건과 상관없이 된다.
- MySQL은 INNER JOIN 뷰도 한 테이블만 바꾸는 UPDATE를 허용한다. MySQL 문서는 JOIN 뷰가 업데이트되려면 외부 조인이 아니라 내부 조인이어야 하고, SET에는 한 테이블의 컬럼만 와야 하며, JOIN 뷰에서 DELETE는 할 수 없다고 설명한다.

PostgreSQL 18은 더 엄격하다. FROM에 테이블이 하나인 뷰만 자동으로 업데이트할 수 있어서, v_emp_dept와 v_emp_dept_inner 모두 UPDATE가 거부된다.

```
-- PostgreSQL 18
ERROR:  cannot update view "v_emp_dept_inner"
DETAIL:  Views that do not select from a single table or view are not automatically updatable.
```

뷰로 데이터를 바꿀 때 생기는 함정이 하나 더 있다. 개발팀만 보여 주는 뷰로 직원의 부서를 영업팀으로 바꾸면, 그 직원은 뷰에서 사라진다.

```sql
CREATE VIEW v_dev_nocheck AS
SELECT emp_id, emp_name, dept_id, salary
FROM employees
WHERE dept_id = 10;

UPDATE v_dev_nocheck SET dept_id = 20 WHERE emp_id = 1;
SELECT emp_id, emp_name FROM v_dev_nocheck;
```

| emp_id | emp_name |
|---|---|
| 2 | 이서연 |
| 3 | 박도윤 |

뷰로 바꾼 행이 뷰에서 보이지 않게 된 것이다. 이런 변경을 막으려면 뷰 끝에 `WITH CHECK OPTION`을 붙인다. 그러면 뷰의 WHERE 조건을 벗어나게 만드는 INSERT와 UPDATE를 거부한다.

```sql
CREATE VIEW v_dev AS
SELECT emp_id, emp_name, dept_id, salary
FROM employees
WHERE dept_id = 10
WITH CHECK OPTION;

UPDATE v_dev SET dept_id = 20 WHERE emp_id = 1;
-- ERROR 1369 (HY000): CHECK OPTION failed 'd04.v_dev'
```

정리하면 뷰는 쿼리에 이름을 붙인 가상 테이블이다. 보안과 편의에 좋지만 조회할 때마다 계산되고, 뷰로 데이터를 바꾸려면 뷰의 행이 원래 테이블의 행에 그대로 대응해야 한다.

## 3. Materialized View: 결과를 저장해 두는 뷰

일반 뷰는 조회할 때마다 쿼리를 다시 실행한다. 쿼리가 수백만 행을 집계하는 무거운 것이라면 대시보드를 열 때마다 몇 초씩 기다려야 한다. 이 절은 결과를 저장해 두고 읽는 뷰를 본다.

<strong>Materialized View(구체화된 뷰)</strong>는 쿼리와 함께 그 실행 결과를 실제로 디스크에 저장해 두는 뷰다. 조회는 저장된 결과를 읽으므로 빠르다. 대신 원래 테이블이 바뀌어도 저장된 결과는 그대로이고, `REFRESH`(새로 고침)를 해야 다시 계산된다.

![일반 뷰는 조회할 때마다 계산하고, Materialized View는 REFRESH 때 계산해 저장한 결과를 조회한다](/images/study-database/09-view-vs-materialized-light.png)
![일반 뷰는 조회할 때마다 계산하고, Materialized View는 REFRESH 때 계산해 저장한 결과를 조회한다](/images/study-database/09-view-vs-materialized-dark.png)

PostgreSQL에서 부서별 인원과 급여 합계를 Materialized View로 만들어 보자.

```sql
-- PostgreSQL 18
CREATE MATERIALIZED VIEW mv_dept_stats AS
SELECT dept_id, COUNT(*) AS cnt, SUM(salary) AS total_salary
FROM employees
GROUP BY dept_id;

SELECT * FROM mv_dept_stats ORDER BY dept_id;
```

| dept_id | cnt | total_salary |
|---|---|---|
| 10 | 3 | 16400000 |
| 20 | 3 | 6700000 |
| `NULL` | 1 | 4500000 |

이제 김민준의 급여를 100만 원 올리고, REFRESH 전후로 조회해 보자.

```sql
-- PostgreSQL 18
BEGIN;
UPDATE employees SET salary = salary + 1000000 WHERE emp_id = 1;

SELECT * FROM mv_dept_stats ORDER BY dept_id;   -- 1) REFRESH 전
REFRESH MATERIALIZED VIEW mv_dept_stats;
SELECT * FROM mv_dept_stats ORDER BY dept_id;   -- 2) REFRESH 후
ROLLBACK;
```

| 시점 | 10번 부서 total_salary |
|---|---|
| UPDATE 직후, REFRESH 전 | 16400000 |
| REFRESH 후 | 17400000 |

원래 테이블은 바뀌었는데 REFRESH 전까지는 옛 합계(16,400,000)가 나왔다. REFRESH를 하자 새 합계(17,400,000)가 됐다. Materialized View는 결과가 "언제 기준인지"를 늘 함께 생각해야 한다. Materialized View는 직접 수정할 수도 없다. `UPDATE mv_dept_stats SET cnt = 1`은 `cannot change materialized view` 오류를 낸다.

REFRESH에도 비용이 있다. PostgreSQL 문서에 따르면 `REFRESH MATERIALIZED VIEW`는 저장된 내용을 통째로 다시 계산해 바꾸고, 갱신할 행이 많으면 그동안 이 뷰를 읽으려는 다른 연결을 막을 수 있다. `REFRESH MATERIALIZED VIEW CONCURRENTLY`를 쓰면 조회를 막지 않고 갱신하지만, 뷰에 UNIQUE 인덱스가 하나 이상 있어야 한다. 일반 뷰와 달리 Materialized View에는 인덱스를 만들 수 있다.

MySQL 8.4에는 Materialized View가 없다.

```
CREATE MATERIALIZED VIEW mv_x AS SELECT 1;
ERROR 1064 (42000): You have an error in your SQL syntax; ... near 'MATERIALIZED VIEW mv_x AS SELECT 1'
```

MySQL에서는 집계 결과를 담을 보통 테이블(요약 테이블)을 만들고, 배치 작업이 주기적으로 다시 채우게 해서 같은 효과를 낸다. 요약 테이블을 만들고 갱신하는 방법은 [DB 성능 최적화 6장](/study/db-optimization/06-denormalization)에서 다룬다. Oracle도 Materialized View를 지원한다.

| 구분 | 뷰 | Materialized View |
|---|---|---|
| 저장하는 것 | 쿼리만 | 쿼리와 결과 |
| 조회 속도 | 매번 계산하므로 쿼리만큼 걸린다 | 저장된 결과를 읽어 빠르다 |
| 데이터 신선도 | 늘 최신 | 마지막 REFRESH 기준 |
| 인덱스 | 만들 수 없다 | 만들 수 있다 |
| 지원 | MySQL, PostgreSQL, Oracle 등 | PostgreSQL, Oracle 등. MySQL은 없다 |

정리하면 Materialized View는 결과를 저장해 조회를 빠르게 하는 대신 REFRESH 전까지 옛 결과를 보여 준다. 약간 늦은 숫자가 괜찮은 통계 화면에 알맞다.

## 4. 저장 프로시저(Stored Procedure)

### 개념

"주문을 넣고, 재고를 줄이고, 포인트를 쌓는" 일처럼 여러 SQL을 정해진 순서로 실행해야 하는 작업이 있다. 이 SQL들을 애플리케이션이 하나씩 보내는 대신, DB 서버 안에 묶어 저장해 두고 이름만 불러 실행할 수 있다. 이 절은 그 묶음을 본다.

<strong>저장 프로시저</strong>는 서버에 미리 저장해 둔 SQL 문의 묶음이다. 클라이언트가 프로시저 이름만 호출하면 서버에서 실행된다.

![SQL을 하나씩 보내면 왕복이 세 번이고, 저장 프로시저를 부르면 서버 안에서 한 번에 실행해 왕복이 한 번이다](/images/study-database/09-procedure-call-light.png)
![SQL을 하나씩 보내면 왕복이 세 번이고, 저장 프로시저를 부르면 서버 안에서 한 번에 실행해 왕복이 한 번이다](/images/study-database/09-procedure-call-dark.png)

프로시저 안에는 SQL뿐 아니라 변수, 조건문(IF), 반복문(WHILE)도 쓸 수 있다. 그래서 DB 서버 안에서 도는 작은 프로그램이라고 보면 된다.

### CREATE PROCEDURE 문법

부서 번호를 받아 그 부서의 직원 목록을 보여 주고, 직원 수를 돌려주는 프로시저다.

```sql
DELIMITER $$

CREATE PROCEDURE sp_get_emp_by_dept (
    IN  p_dept_id   INT,
    OUT p_emp_count INT
)
BEGIN
    -- 해당 부서 직원 목록 조회
    SELECT emp_id, emp_name, salary
    FROM employees
    WHERE dept_id = p_dept_id;

    -- 직원 수를 OUT 매개변수에 저장
    SELECT COUNT(*) INTO p_emp_count
    FROM employees
    WHERE dept_id = p_dept_id;
END$$

DELIMITER ;
```

줄 단위로 읽어 보자.

- `DELIMITER $$`: mysql 클라이언트는 `;`를 만나면 거기까지를 한 문장으로 서버에 보낸다. 그런데 프로시저 본문 안에도 `;`가 있어서, 그대로 두면 CREATE PROCEDURE가 중간에 잘려 전송된다. 그래서 문장 끝 표시를 잠시 `$$`로 바꾼다. 마지막 `DELIMITER ;`로 되돌린다. DELIMITER는 SQL이 아니라 mysql 클라이언트의 명령이므로, JDBC처럼 문장을 하나씩 보내는 프로그램에서는 쓰지 않는다.
- `IN p_dept_id INT`: 호출할 때 받는 입력 값이다.
- `OUT p_emp_count INT`: 프로시저가 호출한 쪽에 돌려주는 출력 값이다.
- `BEGIN ... END`: 프로시저 본문이다.
- 첫 번째 SELECT는 결과 집합(행 목록)을 호출한 쪽에 그대로 돌려준다.
- `SELECT COUNT(*) INTO p_emp_count`: 결과를 화면에 내지 않고 변수에 담는다.

### 매개변수 유형

| 유형 | 방향 | 설명 |
|------|------|------|
| IN | 호출자 → 프로시저 | 입력값. 프로시저 내에서 변경해도 호출자에 반영 안 됨 |
| OUT | 프로시저 → 호출자 | 출력값. 초기값은 NULL |
| INOUT | 양방향 | 입력값으로 받아 수정 후 반환 |

```sql
-- 프로시저 호출
CALL sp_get_emp_by_dept(10, @cnt);
SELECT @cnt;  -- OUT 매개변수 확인
```

`@cnt`처럼 `@`로 시작하는 이름은 MySQL의 사용자 변수다. 접속(세션)이 끝날 때까지 값을 담아 둔다. 실행 결과는 다음과 같다. CALL은 개발팀 직원 목록을 결과 집합으로 돌려준다.

| emp_id | emp_name | salary |
|---|---|---|
| 1 | 김민준 | 6000000 |
| 2 | 이서연 | 5200000 |
| 3 | 박도윤 | 5200000 |

이어서 `SELECT @cnt`는 OUT 매개변수에 담긴 직원 수 `3`을 돌려준다.

표의 세 가지 설명이 정말 그런지 매개변수 세 종류를 다 받는 프로시저로 확인해 보자. 프로시저는 받은 값을 먼저 보여 준 뒤 세 매개변수를 모두 바꾼다.

```sql
DELIMITER $$

CREATE PROCEDURE sp_param_demo (
    IN    p_in    INT,
    OUT   p_out   INT,
    INOUT p_inout INT
)
BEGIN
    SELECT p_in AS in_received, p_out AS out_received, p_inout AS inout_received;
    SET p_in    = p_in * 100;
    SET p_out   = 7;
    SET p_inout = p_inout * 2;
END$$

DELIMITER ;

SET @a = 1, @b = 5, @c = 10;
CALL sp_param_demo(@a, @b, @c);
SELECT @a, @b, @c;
```

프로시저 안에서 받은 값:

| in_received | out_received | inout_received |
|---|---|---|
| 1 | `NULL` | 10 |

호출이 끝난 뒤 변수의 값:

| @a | @b | @c |
|---|---|---|
| 1 | 7 | 20 |

- IN: 프로시저가 p_in을 100으로 바꿨지만 `@a`는 1 그대로다. 입력 전용이다.
- OUT: `@b`에 5를 넣고 불렀지만 프로시저는 NULL을 받았다. 출력 전용이라 들어오는 값은 버린다. 호출이 끝나면 프로시저가 넣은 7이 `@b`에 담긴다.
- INOUT: 10을 받아 두 배로 바꾼 20이 `@c`에 돌아왔다.

### 저장 프로시저의 장점

- <strong>네트워크 비용 절감</strong>: 여러 SQL 문을 하나의 호출로 실행해 네트워크 왕복을 줄인다.
- <strong>재사용성</strong>: 공통 로직을 프로시저로 정의해 여러 애플리케이션에서 재사용한다.
- <strong>보안</strong>: 직접 테이블 접근 없이 프로시저를 통해서만 데이터를 처리하도록 제한할 수 있다.
- <strong>성능</strong>: 프로시저를 미리 해석해 두거나 실행 계획을 캐시해 두는 DBMS에서는 다시 부를 때 준비 작업이 줄어든다. 얼마나 이득인지는 DBMS마다 다르다.

성능 항목은 흔히 "최초 실행 시 컴파일된 실행 계획이 캐시되어 이후 호출이 빠르다"고 설명되는데, MySQL에는 그대로 맞지 않는다. MySQL 문서에 따르면 MySQL은 저장 프로그램의 본문을 내부 구조로 바꿔 캐시하되 세션마다 따로 캐시하고, 한 세션이 캐시한 것을 다른 세션은 쓰지 못한다. 실행 계획을 모든 연결이 함께 쓰는 구조가 아니다. 게다가 일반 SQL도 Prepared Statement(미리 준비해 두고 값만 바꿔 실행하는 SQL)로 해석 비용을 줄일 수 있어서, 요즘은 성능을 프로시저를 쓰는 주된 이유로 보지 않는다. 네트워크 왕복을 줄이는 효과는 여전히 크다.

### 단점과 실무에서 아끼는 이유

장점이 분명한데도 요즘 웹 서비스 개발에서는 비즈니스 로직을 저장 프로시저에 잘 두지 않는다. 이유는 다음과 같다.

1. <strong>로직이 두 곳에 흩어진다</strong>: 주문 처리 규칙의 일부는 Java 코드에, 일부는 프로시저에 있으면 전체 흐름을 한곳에서 읽을 수 없다. 기능을 고칠 때 두 곳을 함께 바꿔야 한다.
2. <strong>테스트와 배포가 어렵다</strong>: 애플리케이션 코드는 단위 테스트, 코드 리뷰, CI, 무중단 배포, 롤백이 익숙하다. 프로시저는 실제 DB가 있어야 테스트할 수 있고, 마이그레이션 도구로 따로 배포해야 한다. 새 버전 애플리케이션과 새 버전 프로시저를 동시에 바꾸는 일도 까다롭다.
3. <strong>디버깅이 어렵다</strong>: 중단점, 상세 로그, 스택 트레이스 같은 도구가 애플리케이션보다 빈약하다.
4. <strong>DB에 묶인다</strong>: MySQL의 프로시저 문법과 PostgreSQL의 PL/pgSQL은 서로 다르다. DB를 바꾸면 프로시저를 모두 다시 써야 한다.
5. <strong>늘리기 어려운 곳에 일을 몰아준다</strong>: 애플리케이션 서버는 대수를 늘리기 쉽지만 DB 서버는 그렇지 않다. 계산을 DB에 몰면 DB가 먼저 병목이 된다.

그렇다고 쓰지 말아야 하는 것은 아니다. 다음과 같은 곳에서는 지금도 잘 쓴다.

- 대량 데이터를 옮기거나 정리하는 배치 작업: 데이터를 애플리케이션으로 가져왔다가 다시 보내는 왕복을 없앤다.
- 데이터와 가까이에서 여러 번 오가야 하는 처리: 왕복이 수천 번이라면 프로시저 한 번 호출이 훨씬 빠르다.
- 데이터 접근 경로를 DB가 통제해야 하는 환경: 테이블 권한 없이 프로시저 실행 권한만 주는 방식이다.
- DB 중심으로 만들어 온 기존 시스템: 금융권처럼 로직이 이미 프로시저에 쌓여 있는 곳이다.

판단 기준은 "이 로직이 바뀔 때 누가, 어떻게 고치고 배포하는가"다. 자주 바뀌는 업무 규칙은 애플리케이션에 두고, 데이터 가까이에서 대량으로 도는 고정된 처리는 프로시저를 고려한다.

## 5. 트리거(Trigger)

### 개념

"급여가 바뀌면 누가 언제 얼마에서 얼마로 바꿨는지 꼭 남겨라." 이런 규칙은 급여를 바꾸는 코드가 열 군데라면 열 군데 모두에 넣어야 한다. 하나라도 빠뜨리면 기록이 빈다. 이 절은 데이터가 바뀌는 순간 DB가 알아서 실행하는 프로그램을 본다.

<strong>트리거</strong>는 테이블에서 특정 이벤트(INSERT, UPDATE, DELETE)가 발생할 때 자동으로 실행되는 프로시저이다. 명시적으로 호출하지 않아도 이벤트가 발생하면 자동 실행된다.

이름 그대로 방아쇠(trigger)다. 테이블의 변경이 방아쇠를 당기면 정해 둔 동작이 저절로 실행된다. 저장 프로시저는 CALL로 직접 불러야 하지만, 트리거는 아무도 부르지 않는다.

### BEFORE vs AFTER

| 구분 | BEFORE | AFTER |
|------|--------|-------|
| 실행 시점 | 이벤트 실행 전 | 이벤트 실행 후 |
| 주요 용도 | 데이터 검증, 변환 | 감사 로그, 연관 테이블 갱신 |
| NEW 값 수정 | 가능 (`SET NEW.컬럼 = 값`) | 불가 |

트리거 안에서 `NEW`는 INSERT/UPDATE 후의 새 값, `OLD`는 UPDATE/DELETE 전의 기존 값을 참조한다.

값을 바꿀 수 있는 것은 BEFORE 트리거의 `NEW`뿐이다. `OLD`는 BEFORE든 AFTER든 읽기만 할 수 있다. MySQL 8.4에서 확인한 결과는 다음과 같다.

```
CREATE TRIGGER trg_bad1 AFTER UPDATE ON employees FOR EACH ROW SET NEW.salary = 1;
ERROR 1362 (HY000): Updating of NEW row is not allowed in after trigger

CREATE TRIGGER trg_bad2 BEFORE UPDATE ON employees FOR EACH ROW SET OLD.salary = 1;
ERROR 1362 (HY000): Updating of OLD row is not allowed in trigger
```

이벤트마다 쓸 수 있는 것도 다르다. INSERT에는 바뀌기 전의 행이 없고, DELETE에는 바뀐 뒤의 행이 없다.

| 이벤트 | NEW | OLD |
|---|---|---|
| INSERT | 새로 들어갈 행 | 없다(쓰면 오류 1363) |
| UPDATE | 바뀐 뒤의 값 | 바뀌기 전의 값 |
| DELETE | 없다 | 지워질 행 |

UPDATE 한 번에 트리거가 도는 순서를 그림으로 보면 다음과 같다. 옛 글의 흐름도에 "모두 한 트랜잭션 안"이라는 사실을 더했다.

![UPDATE가 오면 BEFORE 트리거, 실제 변경, AFTER 트리거가 하나의 트랜잭션 안에서 차례로 실행된다](/images/study-database/09-trigger-flow-light.png)
![UPDATE가 오면 BEFORE 트리거, 실제 변경, AFTER 트리거가 하나의 트랜잭션 안에서 차례로 실행된다](/images/study-database/09-trigger-flow-dark.png)

BEFORE 트리거로 검증과 변환을 해 보자. 급여가 음수면 변경을 거부하고, 이름 앞뒤의 공백은 지워서 저장한다.

```sql
DELIMITER $$
CREATE TRIGGER trg_salary_check
BEFORE UPDATE ON employees
FOR EACH ROW
BEGIN
    IF NEW.salary < 0 THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'salary must not be negative';
    END IF;
    SET NEW.emp_name = TRIM(NEW.emp_name);
END$$
DELIMITER ;
```

- `SIGNAL SQLSTATE '45000'`: 사용자 정의 오류를 일으킨다. 트리거가 오류를 내면 원래 UPDATE도 실패한다.
- `SET NEW.emp_name = TRIM(NEW.emp_name)`: 저장될 값을 바꾼다. BEFORE 트리거라서 가능하다.

```
UPDATE employees SET salary = -1 WHERE emp_id = 1;
ERROR 1644 (45000): salary must not be negative
```

이름에 공백을 넣어 바꿔도 저장된 값은 공백이 지워져 있다.

```sql
UPDATE employees SET emp_name = '  김민준  ' WHERE emp_id = 1;
SELECT emp_id, CONCAT('[', emp_name, ']') AS name_saved FROM employees WHERE emp_id = 1;
```

| emp_id | name_saved |
|---|---|
| 1 | [김민준] |

### 감사 로그 예제

AFTER 트리거의 대표적인 쓰임은 감사 로그(누가 언제 무엇을 바꿨는지 남기는 기록)다.

```sql
-- 감사 로그 테이블
CREATE TABLE salary_audit_log (
    log_id     INT AUTO_INCREMENT PRIMARY KEY,
    emp_id     INT,
    old_salary DECIMAL(10, 2),
    new_salary DECIMAL(10, 2),
    changed_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    changed_by VARCHAR(50)
);

-- 급여 변경 시 자동으로 로그 기록
DELIMITER $$

CREATE TRIGGER trg_salary_update
AFTER UPDATE ON employees
FOR EACH ROW
BEGIN
    IF OLD.salary <> NEW.salary THEN
        INSERT INTO salary_audit_log (emp_id, old_salary, new_salary, changed_by)
        VALUES (NEW.emp_id, OLD.salary, NEW.salary, USER());
    END IF;
END$$

DELIMITER ;
```

- `AFTER UPDATE ON employees`: employees에 UPDATE가 끝난 뒤 실행한다.
- `FOR EACH ROW`: 바뀐 행마다 한 번씩 실행한다. MySQL은 행 단위 트리거만 지원한다(`FOR EACH STATEMENT`는 문법 오류다).
- `IF OLD.salary <> NEW.salary`: 급여가 실제로 바뀐 경우에만 기록한다. 이름만 바꾼 UPDATE는 건너뛴다.
- `USER()`: 지금 접속한 계정이다.

트랜잭션 안에서 세 가지 UPDATE를 해 보고 로그를 확인하자.

```sql
START TRANSACTION;
UPDATE employees SET salary = 6300000 WHERE emp_id = 1;    -- 김민준: 6,000,000 → 6,300,000
UPDATE employees SET emp_name = '이서연' WHERE emp_id = 2;  -- 급여는 그대로
UPDATE employees SET salary = 3000000 WHERE emp_id = 6;    -- 강서아: NULL → 3,000,000
SELECT * FROM salary_audit_log;
ROLLBACK;
SELECT COUNT(*) AS log_rows FROM salary_audit_log;
```

ROLLBACK 전의 감사 로그:

| log_id | emp_id | old_salary | new_salary | changed_at | changed_by |
|---|---|---|---|---|---|
| 1 | 1 | 6000000.00 | 6300000.00 | 2026-11-03 08:44:06 | root@localhost |

ROLLBACK 뒤의 `log_rows`는 0이다.

이 결과에서 세 가지를 배울 수 있다.

1. 이서연의 UPDATE는 급여가 그대로라 기록되지 않았다. 의도대로다.
2. <strong>강서아의 급여 변경(NULL → 3,000,000)이 기록되지 않았다.</strong> `NULL <> 3000000`은 참이 아니라 "알 수 없음"(NULL)이라서 IF 조건을 통과하지 못했다. 급여가 처음 정해지는 순간이 감사 로그에서 빠진 것이다.
3. ROLLBACK을 하자 감사 로그도 함께 사라졌다. 트리거는 원래 UPDATE와 같은 트랜잭션 안에서 실행되기 때문이다([18장 트랜잭션과 ACID](/study/database/18-transaction-acid)).

2번은 옛 예제에 숨어 있던 버그다. NULL이 들어올 수 있는 컬럼은 MySQL의 NULL 안전 비교 연산자 `<=>`로 비교한다. `a <=> b`는 둘 다 NULL이면 참, 한쪽만 NULL이면 거짓을 돌려준다. 그래서 `NOT (OLD.salary <=> NEW.salary)`는 "값이 달라졌다"를 NULL까지 포함해 정확히 판단한다.

```sql
DELIMITER $$

CREATE TRIGGER trg_salary_update
AFTER UPDATE ON employees
FOR EACH ROW
BEGIN
    IF NOT (OLD.salary <=> NEW.salary) THEN
        INSERT INTO salary_audit_log (emp_id, old_salary, new_salary, changed_by)
        VALUES (NEW.emp_id, OLD.salary, NEW.salary, USER());
    END IF;
END$$

DELIMITER ;
```

같은 데이터를 복사한 테이블에 이 트리거를 걸고, 위의 세 UPDATE에 윤시우의 급여를 NULL로 바꾸는 UPDATE를 더해 실행했다.

| log_id | emp_id | old_salary | new_salary | changed_by |
|---|---|---|---|---|
| 1 | 1 | 6000000.00 | 6300000.00 | root@localhost |
| 2 | 6 | `NULL` | 3000000.00 | root@localhost |
| 3 | 7 | 4500000.00 | `NULL` | root@localhost |

NULL에서 값으로, 값에서 NULL로 바뀐 경우가 모두 기록됐고, 이름만 바꾼 UPDATE는 여전히 건너뛰었다. PostgreSQL에서는 `IS DISTINCT FROM`이 같은 역할을 한다.

`changed_by`에 `USER()`를 쓴 것도 이유가 있다. 트리거 안에서 `CURRENT_USER()`는 트리거를 만든 계정(DEFINER)을 돌려준다. d04_reader 계정으로 UPDATE를 실행해 두 함수를 함께 기록해 보면 `USER()`는 `d04_reader@localhost`, `CURRENT_USER()`는 트리거를 만든 `root@localhost`였다. "누가 바꿨나"를 남기려면 `USER()`가 맞다.

### 트리거 주의사항

- <strong>디버깅 어려움</strong>: 명시적 호출이 아니므로 어디서 실행됐는지 추적이 어렵다.
- <strong>성능</strong>: 모든 해당 이벤트마다 실행되므로 대량 DML 시 성능 저하가 생긴다.
- <strong>연쇄 트리거</strong>: 트리거가 또 다른 트리거를 실행하면 예측하기 어려운 동작이 발생할 수 있다.
- <strong>이식성</strong>: 트리거 문법은 DBMS마다 다르므로 이식성이 낮다.

DML(Data Manipulation Language)은 INSERT, UPDATE, DELETE처럼 데이터를 넣고 고치고 지우는 SQL이다. 위 네 가지에 MySQL 8.4에서 직접 확인한 주의점을 더한다.

- <strong>행 단위로 돈다</strong>: MySQL 트리거는 FOR EACH ROW만 있으므로 1만 행을 바꾸는 UPDATE 한 번에 트리거가 1만 번 실행된다. 대량 변경이 잦은 테이블에 무거운 트리거를 걸면 느려진다.
- <strong>같은 트랜잭션 안에서 돈다</strong>: 트리거가 실패하면 원래 문장도 실패하고, 원래 트랜잭션을 롤백하면 트리거가 한 일도 사라진다. 감사 로그 INSERT가 실패하면 급여 UPDATE도 실패한다는 뜻이다.
- <strong>자기 테이블을 다시 바꿀 수 없다</strong>: 트리거 안에서 자기를 실행시킨 테이블을 UPDATE하면 `ERROR 1442 (HY000): Can't update table 'trg_self_demo' in stored function/trigger because it is already used by statement which invoked this stored function/trigger.`가 난다. 같은 행의 값을 바꾸고 싶다면 BEFORE 트리거에서 `SET NEW.컬럼`을 쓴다.
- <strong>외래 키 CASCADE로 지워진 행에는 돌지 않는다</strong>: MySQL 문서는 외래 키 동작이 트리거를 실행시키지 않는다고 밝힌다. 아래 실험이 그 예다.

부모 테이블 fk_parent와, 부모가 지워지면 함께 지워지는(ON DELETE CASCADE) 자식 테이블 fk_child를 만들고, 자식이 지워질 때 로그를 남기는 트리거를 걸었다.

```sql
CREATE TABLE fk_parent (id INT PRIMARY KEY);
CREATE TABLE fk_child (
    id INT PRIMARY KEY,
    parent_id INT,
    FOREIGN KEY (parent_id) REFERENCES fk_parent (id) ON DELETE CASCADE
);
CREATE TABLE fk_child_log (msg VARCHAR(50));
CREATE TRIGGER trg_child_delete AFTER DELETE ON fk_child
FOR EACH ROW INSERT INTO fk_child_log VALUES (CONCAT('child ', OLD.id, ' deleted'));

INSERT INTO fk_parent VALUES (1), (2);
INSERT INTO fk_child VALUES (10, 1), (11, 1), (20, 2);

DELETE FROM fk_parent WHERE id = 1;   -- 자식 10, 11이 CASCADE로 지워진다
DELETE FROM fk_child WHERE id = 20;   -- 자식 20을 직접 지운다
SELECT * FROM fk_child_log;
```

| msg |
|---|
| child 20 deleted |

자식 10과 11은 CASCADE로 지워졌는데 로그가 없다. 직접 지운 20만 기록됐다. "자식 행이 지워지면 반드시 기록"을 트리거로 구현했다면, CASCADE 경로에서 조용히 구멍이 난다.

정리하면 트리거는 "어느 경로로 바뀌든 꼭 해야 하는 일"에 강하지만, 보이지 않게 돌기 때문에 꼭 필요한 곳에만 짧게 쓴다. 트리거와 애플리케이션 코드 중 어디서 카운터를 갱신할지 비교하는 실전 예는 [DB 성능 최적화 6장](/study/db-optimization/06-denormalization)에 있다. 온라인 스키마 변경 도구 pt-online-schema-change가 트리거로 변경분을 옮기는 방식은 [DB 성능 최적화 9장](/study/db-optimization/09-migration)에서 다룬다.

## 6. 시퀀스와 AUTO_INCREMENT

기본 키에는 겹치지 않는 번호가 필요하다. 사람이 매번 "지금 가장 큰 번호 + 1"을 계산하면 두 사람이 동시에 같은 번호를 쓸 수 있다. 이 절은 DB가 번호를 대신 내주는 두 방법을 본다.

### 시퀀스(SEQUENCE)

<strong>시퀀스</strong>는 고유한 숫자 값을 자동으로 생성하는 객체이다. 주로 기본 키 값을 자동 증가시키는 데 사용한다.

은행 창구의 번호표 발급기와 같다. 누가 뽑든 1, 2, 3 순서로 겹치지 않는 번호가 나오고, 발급기는 창구(테이블)와 따로 서 있다.

```sql
-- Oracle / PostgreSQL
CREATE SEQUENCE seq_emp_id
    START WITH 1
    INCREMENT BY 1
    NOCACHE;

SELECT seq_emp_id.NEXTVAL FROM DUAL;  -- Oracle
SELECT nextval('seq_emp_id');         -- PostgreSQL
```

- `START WITH 1`: 첫 번호는 1이다.
- `INCREMENT BY 1`: 1씩 늘린다.
- `NOCACHE`: 번호를 미리 받아 메모리에 쌓아 두지 않는다(아래 설명).
- 다음 번호는 Oracle에서 `시퀀스.NEXTVAL`, PostgreSQL에서 `nextval('시퀀스')`로 받는다. `DUAL`은 Oracle에서 테이블 없이 값을 계산할 때 쓰는, 행이 하나뿐인 특별한 테이블이다.

::: warning NOCACHE는 Oracle 문법이다
위 CREATE SEQUENCE를 PostgreSQL 18에서 그대로 실행하면 `ERROR: syntax error at or near "NOCACHE"`가 난다. 두 줄의 SELECT는 각각 Oracle과 PostgreSQL의 올바른 문법이지만, CREATE 문의 NOCACHE는 Oracle에만 있다. PostgreSQL에서는 `CACHE 1`로 쓴다. PostgreSQL에서 CACHE의 기본값이 1이고, 1은 미리 받아 두지 않는다는 뜻이다.
:::

PostgreSQL에서 실제로 실행한 예다.

```sql
-- PostgreSQL 18
CREATE SEQUENCE seq_emp_id
    START WITH 1
    INCREMENT BY 1
    CACHE 1;

SELECT nextval('seq_emp_id');   -- 1
SELECT nextval('seq_emp_id');   -- 2
SELECT currval('seq_emp_id');   -- 2

BEGIN;
SELECT nextval('seq_emp_id');   -- 3
ROLLBACK;
SELECT nextval('seq_emp_id');   -- 4
```

| 호출 | 결과 |
|---|---|
| nextval 첫 번째 | 1 |
| nextval 두 번째 | 2 |
| currval | 2 |
| 트랜잭션 안 nextval(뒤에 ROLLBACK) | 3 |
| ROLLBACK 뒤 nextval | 4 |

- `currval`은 이 세션이 마지막으로 받은 번호를 다시 보여 준다. 번호를 새로 받지 않는다.
- 3번을 받은 트랜잭션을 롤백했는데 다음 번호는 4다. 시퀀스가 내준 번호는 롤백해도 돌아오지 않는다. 다른 트랜잭션들이 번호를 받으려고 기다리지 않게 하려는 설계다. 그래서 시퀀스 번호에는 빈 곳이 생길 수 있다.

CACHE는 번호 여러 개를 미리 받아 메모리에 두는 설정이다. `CACHE 20`이면 20개를 한 번에 받아 두고 하나씩 꺼내 쓰므로 빠르다. 대신 서버가 비정상 종료하면 받아 두고 못 쓴 번호가 버려져 빈 곳이 커진다. Oracle은 CACHE와 NOCACHE를 모두 생략하면 20개를 캐시한다.

PostgreSQL의 IDENTITY 컬럼도 안에서는 시퀀스를 쓴다.

```sql
-- PostgreSQL 18
CREATE TABLE member_demo (
    member_id INT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name      VARCHAR(20)
);
INSERT INTO member_demo (name) VALUES ('a'), ('b');
SELECT pg_get_serial_sequence('member_demo', 'member_id');
```

member_id에 1, 2가 들어가고, 마지막 SELECT는 자동으로 만들어진 시퀀스 이름 `public.member_demo_member_id_seq`를 돌려준다.

시퀀스는 테이블과 따로 있는 객체이므로 테이블 여러 개가 나눠 쓸 수도 있다. 청구서와 영수증이 한 번호 체계를 쓰는 예다.

```sql
-- PostgreSQL 18
CREATE SEQUENCE seq_doc_no;
CREATE TABLE invoice_demo (doc_no BIGINT DEFAULT nextval('seq_doc_no') PRIMARY KEY, memo TEXT);
CREATE TABLE receipt_demo (doc_no BIGINT DEFAULT nextval('seq_doc_no') PRIMARY KEY, memo TEXT);

INSERT INTO invoice_demo (memo) VALUES ('청구서1');
INSERT INTO receipt_demo (memo) VALUES ('영수증1');
INSERT INTO invoice_demo (memo) VALUES ('청구서2');
```

| 테이블 | doc_no | memo |
|---|---|---|
| invoice_demo | 1 | 청구서1 |
| receipt_demo | 2 | 영수증1 |
| invoice_demo | 3 | 청구서2 |

### MySQL의 AUTO_INCREMENT

MySQL에서는 `AUTO_INCREMENT` 속성이 시퀀스의 역할을 대신한다.

```sql
CREATE TABLE employees (
    emp_id INT AUTO_INCREMENT PRIMARY KEY,
    ...
);
```

MySQL 8.4에는 CREATE SEQUENCE가 없다. 실행하면 문법 오류(1064)가 난다. AUTO_INCREMENT는 테이블의 컬럼 하나에 붙는 속성이어서, INSERT할 때 그 컬럼을 비워 두면 MySQL이 다음 번호를 채운다. 방금 받은 번호는 `LAST_INSERT_ID()`로 확인한다. AUTO_INCREMENT도 롤백한 번호를 다시 쓰지 않는다.

```sql
CREATE TABLE ai_demo (
    id   INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(20)
);
INSERT INTO ai_demo (name) VALUES ('a');
SELECT LAST_INSERT_ID();   -- 1

START TRANSACTION;
INSERT INTO ai_demo (name) VALUES ('b');   -- 2번을 받는다
ROLLBACK;

INSERT INTO ai_demo (name) VALUES ('c');
SELECT * FROM ai_demo;
```

| id | name |
|---|---|
| 1 | a |
| 3 | c |

'b'를 넣은 트랜잭션은 롤백했지만 2번은 돌아오지 않았고, 'c'는 3번을 받았다. 이때 `SHOW CREATE TABLE ai_demo`에는 다음 번호가 `AUTO_INCREMENT=4`로 나온다.

### 시퀀스와 AUTO_INCREMENT 비교

![시퀀스는 테이블 밖의 독립된 번호 발급기라 여러 테이블이 나눠 쓰고, AUTO_INCREMENT는 테이블 하나에 붙은 카운터다. 둘 다 롤백한 번호는 빈 번호로 남는다](/images/study-database/09-sequence-vs-auto-increment-light.png)
![시퀀스는 테이블 밖의 독립된 번호 발급기라 여러 테이블이 나눠 쓰고, AUTO_INCREMENT는 테이블 하나에 붙은 카운터다. 둘 다 롤백한 번호는 빈 번호로 남는다](/images/study-database/09-sequence-vs-auto-increment-dark.png)

| 구분 | 시퀀스 | AUTO_INCREMENT |
|---|---|---|
| 정체 | 테이블과 따로 있는 객체 | 테이블 컬럼의 속성 |
| 지원 | Oracle, PostgreSQL 등(MySQL은 없다) | MySQL |
| 번호를 받는 때 | INSERT 전에도 `nextval`로 받을 수 있다 | INSERT할 때 정해진다 |
| 여러 테이블이 함께 쓰기 | 된다 | 안 된다 |
| 방금 받은 번호 확인 | `currval` | `LAST_INSERT_ID()` |
| 롤백한 번호 | 돌아오지 않는다(빈 곳 생김) | 돌아오지 않는다(빈 곳 생김) |

두 방식 모두 번호가 빠짐없이 이어진다고 약속하지 않는다. 세금계산서 일련번호처럼 "빈 번호가 있으면 안 되는" 요구는 시퀀스나 AUTO_INCREMENT만으로 풀 수 없고, 번호를 따로 관리하는 테이블과 락(lock, 잠금)으로 직접 구현해야 한다.

"번호를 언제 아는가"의 차이는 애플리케이션 성능에도 영향을 준다. Java의 JPA(Hibernate)에서 기본 키를 IDENTITY 전략(AUTO_INCREMENT)으로 만들면 INSERT를 실행해야 id를 알 수 있다. 그래서 Hibernate는 INSERT를 모아서 한 번에 보내는 JDBC 배치를 이 경우 끈다. SEQUENCE 전략은 INSERT 전에 번호를 받아 둘 수 있어 배치 INSERT가 된다.

## 7. 시노님(SYNONYM)

긴 이름의 테이블을 짧은 이름으로 부르고 싶을 때가 있다. 이 절은 객체에 별명을 붙이는 방법을 본다.

<strong>시노님</strong>은 다른 객체(테이블, 뷰 등)에 별명을 붙이는 객체이다. Oracle에서 주로 사용한다. 스키마가 다른 테이블에 짧은 이름으로 접근하거나, 실제 객체 이름을 숨길 때 활용한다.

```sql
-- Oracle
CREATE SYNONYM emp FOR hr.employees;
SELECT * FROM emp;  -- hr.employees를 조회
```

`hr.employees`는 hr 스키마(사용자 hr이 가진 객체 묶음)의 employees 테이블이다. 시노님을 만들면 `hr.`을 붙이지 않고 `emp`로 부를 수 있다. 나중에 실제 테이블을 다른 스키마로 옮겨도 시노님만 고치면 `emp`를 쓰는 쿼리는 그대로 둘 수 있다.

시노님은 Oracle과 SQL Server에 있고, MySQL 8.4와 PostgreSQL 18에는 없다. 두 DBMS에서 `CREATE SYNONYM`을 실행하면 문법 오류가 난다. 비슷한 효과가 필요하면 다음 방법을 쓴다.

- 별명 역할을 하는 뷰를 만든다: `CREATE VIEW emp AS SELECT * FROM hr.employees;`
- PostgreSQL에서는 `search_path` 설정에 스키마를 넣으면 스키마 이름을 붙이지 않고 그 스키마의 테이블을 부를 수 있다.

## 8. 사용자 정의 함수(FUNCTION)

연봉 계산, 등급 판정처럼 같은 계산을 여러 쿼리에서 되풀이한다면, 계산을 함수로 만들어 SELECT 안에서 부를 수 있다.

<strong>사용자 정의 함수(UDF, User Defined Function)</strong>는 저장 프로시저와 비슷하지만 반드시 값을 반환하며, SELECT 문 안에서 직접 사용할 수 있다.

```sql
DELIMITER $$

CREATE FUNCTION fn_annual_salary(p_monthly DECIMAL(10,2))
RETURNS DECIMAL(12,2)
DETERMINISTIC
BEGIN
    RETURN p_monthly * 12;
END$$

DELIMITER ;

-- 함수 사용 (SELECT 절에서 바로 호출 가능)
SELECT emp_name, salary, fn_annual_salary(salary) AS annual_salary
FROM employees;
```

| emp_name | salary | annual_salary |
|---|---|---|
| 김민준 | 6000000 | 72000000.00 |
| 이서연 | 5200000 | 62400000.00 |
| 박도윤 | 5200000 | 62400000.00 |
| 최지우 | 3800000 | 45600000.00 |
| 정하준 | 2900000 | 34800000.00 |
| 강서아 | `NULL` | `NULL` |
| 윤시우 | 4500000 | 54000000.00 |

- `RETURNS DECIMAL(12,2)`: 돌려줄 값의 타입이다.
- `RETURN p_monthly * 12`: 돌려줄 값이다.
- 함수가 행마다 한 번씩 불려 7행 모두에 연봉이 붙었다. 강서아는 NULL × 12가 NULL이라 연봉도 NULL이다.
- `DETERMINISTIC`: 같은 입력이면 늘 같은 결과를 낸다는 선언이다. NOW()나 RAND()를 쓰는 함수는 결정적이지 않다.

이 선언은 장식이 아니다. MySQL 8.4는 기본으로 바이너리 로그(binlog, 데이터 변경을 기록해 복제와 복구에 쓰는 로그)를 켜 둔다(`log_bin = 1`). 이 상태에서 DETERMINISTIC, NO SQL, READS SQL DATA 중 어느 것도 선언하지 않은 함수를 만들면 거부된다.

```
ERROR 1418 (HY000): This function has none of DETERMINISTIC, NO SQL, or READS SQL DATA
in its declaration and binary logging is enabled (you *might* want to use the less safe
log_bin_trust_function_creators variable)
```

복제 서버가 같은 함수를 다시 실행했을 때 다른 값이 나오면 데이터가 어긋날 수 있어서, 함수의 성격을 밝히게 하는 것이다. 바이너리 로그와 복제는 [22장](/study/database/22-connection-partition-replication)에서 다룬다.

| 구분 | 저장 프로시저 | 사용자 정의 함수 |
|------|------------|--------------|
| 반환값 | 0개 이상 (OUT 매개변수) | 반드시 1개 |
| SELECT 절 사용 | 불가 | 가능 |
| CALL 호출 | CALL 필요 | SELECT 절에서 직접 호출 |
| 트랜잭션 제어 | 가능 (COMMIT, ROLLBACK) | 불가 (일부 DBMS) |

표의 내용을 MySQL 8.4에서 직접 확인한 결과다.

```
CALL fn_annual_salary(100);
ERROR 1305 (42000): PROCEDURE d04.fn_annual_salary does not exist

SELECT sp_get_emp_by_dept(10, @x);
ERROR 1305 (42000): FUNCTION d04.sp_get_emp_by_dept does not exist

-- 본문에 COMMIT이 있는 함수를 만들 때
ERROR 1422 (HY000): Explicit or implicit commit is not allowed in stored function or trigger.
```

함수를 CALL로 부르면 "그런 프로시저가 없다", 프로시저를 SELECT에서 부르면 "그런 함수가 없다"는 오류가 난다. MySQL은 둘을 다른 종류의 객체로 따로 찾는다. 함수와 트리거 안에서는 COMMIT, ROLLBACK을 쓸 수 없다. SELECT가 행을 읽는 도중에 트랜잭션을 끝내 버리면 결과를 믿을 수 없게 되기 때문이다.

PostgreSQL은 오랫동안 함수만 있었고, 11 버전부터 CALL로 부르는 프로시저가 생겼다. PostgreSQL 18에서 함수 안에 COMMIT을 쓰면 `ERROR: invalid transaction termination`이 나고, 같은 COMMIT을 프로시저에 쓰고 CALL로 부르면 실행된다. "트랜잭션을 나눠 커밋하는 배치는 프로시저, 값 계산은 함수"라는 구분이 두 DBMS에서 같다.

## 9. 어떤 객체를 언제 쓰나

지금까지 본 객체를 "이런 일이 필요할 때 무엇을 쓰나"로 묶어 정리한다.

| 하고 싶은 일 | 쓸 객체 | 주의할 점 |
|---|---|---|
| 복잡한 조회를 이름 하나로 재사용 | 뷰 | 뷰 위에 뷰를 쌓지 않는다. 느리면 실행 계획을 본다 |
| 민감한 컬럼을 숨기고 일부만 공개 | 뷰 + GRANT | 원래 테이블 권한은 주지 않는다 |
| 무거운 집계를 빠르게 조회 | Materialized View(PostgreSQL), 요약 테이블(MySQL) | REFRESH 주기만큼 늦은 숫자다 |
| 여러 SQL을 서버 안에서 한 번에 | 저장 프로시저 | 자주 바뀌는 업무 규칙은 애플리케이션에 둔다 |
| 어느 경로로 바뀌든 꼭 남길 기록 | 트리거(AFTER) | 짧게 쓰고, NULL 비교와 CASCADE 구멍을 챙긴다 |
| 저장 전 값 검증과 정리 | 트리거(BEFORE) 또는 CHECK 제약 | 단순 검증은 제약 조건이 더 드러나 보인다 |
| 겹치지 않는 번호 | 시퀀스(PostgreSQL, Oracle), AUTO_INCREMENT(MySQL) | 빈 번호가 생길 수 있다 |
| SQL 안에서 되풀이하는 계산 | 사용자 정의 함수 | WHERE의 컬럼에 함수를 씌우면 인덱스를 못 쓴다 |

마지막 줄은 [DB 성능 최적화 2장](/study/db-optimization/02-index-not-used)에서 자세히 다룬다. `WHERE fn_annual_salary(salary) > 60000000`처럼 컬럼을 함수로 감싸면, salary에 인덱스가 있어도 행마다 함수를 계산해야 한다.

::: tip 핵심 정리
- VIEW는 가상 테이블로 보안·편의성 목적으로 사용하며, 복잡한 뷰는 성능 저하가 있을 수 있다. 뷰로 데이터를 바꾸려면 뷰의 행이 원래 테이블의 행에 그대로 대응해야 한다.
- Materialized View는 결과를 저장해 조회가 빠르지만 REFRESH 전까지 옛 결과다. PostgreSQL과 Oracle에 있고 MySQL에는 없다.
- 저장 프로시저는 서버에 저장된 SQL 묶음으로, IN/OUT/INOUT 매개변수를 지원한다. 왕복을 줄이지만 로직 분산, 테스트·배포·디버깅의 어려움, DB 종속 때문에 실무에서는 필요한 곳에만 쓴다.
- 트리거는 DML 이벤트 발생 시 자동 실행되며, BEFORE는 데이터 검증, AFTER는 감사 로그에 주로 사용한다.
- 트리거는 디버깅이 어렵고 성능에 영향을 주므로 남용에 주의한다. 원래 문장과 같은 트랜잭션에서 돌고, MySQL에서는 CASCADE로 지워진 행에 돌지 않는다.
- 시퀀스는 자동 증가 번호 생성, 시노님은 객체 별명, UDF는 SELECT 절에서 사용 가능한 함수이다. 시퀀스와 AUTO_INCREMENT 모두 롤백한 번호는 돌아오지 않는다.
:::

## 다음 챕터

- 다음: [10장 정규화: 중복을 없애는 테이블 설계](/study/database/10-normalization)
