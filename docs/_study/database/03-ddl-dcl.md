---
title: "DDL과 DCL: 테이블 만들기와 권한 관리"
description: "SQL의 네 갈래를 구분하고, DDL로 테이블과 제약 조건을 만들고 바꾸고 지우는 법과 DCL로 권한을 주고 거두는 법을 MySQL과 PostgreSQL 실행 결과로 익힌다."
date: 2026-04-14
tags: [데이터베이스, SQL, DDL, DCL, 제약조건, 권한]
prev: /study/database/02-relational-model
next: /study/database/04-sql-basics
---

# DDL과 DCL: 테이블 만들기와 권한 관리

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) SQL의 DDL, DML, DCL, TCL은 각각 무엇인가?
SQL 명령을 무엇을 다루느냐에 따라 나눈 네 갈래다. DDL은 구조, DML은 데이터, DCL은 권한, TCL은 트랜잭션을 다룬다.

| 분류 | 다루는 것 | 대표 명령 |
|---|---|---|
| DDL(Data Definition Language) | 테이블, 인덱스 같은 객체의 구조 | CREATE, ALTER, DROP, TRUNCATE |
| DML(Data Manipulation Language) | 테이블 안의 행 | SELECT, INSERT, UPDATE, DELETE |
| DCL(Data Control Language) | 누가 무엇을 할 수 있는지(권한) | GRANT, REVOKE |
| TCL(Transaction Control Language) | 여러 명령을 한 단위로 확정하거나 취소 | COMMIT, ROLLBACK, SAVEPOINT |

SELECT만 따로 떼어 DQL(Data Query Language)이라고 부르는 책도 있다. 꼬리 질문으로 자주 나오는 점이 둘 있다. 첫째, TRUNCATE는 행을 지우지만 DML이 아니라 DDL로 분류한다(MySQL 문서 기준). 둘째, MySQL에서 DDL은 실행 직전에 열려 있던 트랜잭션을 자동으로 커밋하므로(암묵적 커밋) ROLLBACK으로 되돌릴 수 없다. 자세한 설명은 1절과 2절.

면접 팁: 분류 이름을 외웠는지보다 "TRUNCATE는 왜 DDL인가", "DDL은 롤백되는가"까지 이어서 답할 수 있는지를 본다.
:::

::: details Q2. (기본) DELETE, TRUNCATE, DROP의 차이는?
DELETE는 조건에 맞는 행을 하나씩 지우고, TRUNCATE는 구조를 남긴 채 테이블을 통째로 비우고, DROP은 테이블 자체를 없앤다.

| 구분 | DELETE | TRUNCATE | DROP |
|---|---|---|---|
| 분류 | DML | DDL | DDL |
| 지우는 범위 | WHERE로 고른 행(없으면 전부) | 모든 행 | 구조와 데이터 전부 |
| 롤백 | 트랜잭션 안이면 가능 | MySQL 불가, PostgreSQL 가능 | MySQL 불가, PostgreSQL 가능 |
| AUTO_INCREMENT | 이어서 증가 | MySQL은 처음 값으로 초기화 | 테이블과 함께 사라짐 |
| DELETE 트리거 | 지운 행마다 실행 | 실행 안 됨 | 실행 안 됨 |
| 큰 테이블에서 속도 | 느림(행마다 처리하고 기록) | 빠름(테이블을 새로 만듦) | 빠름 |

MySQL에서 TRUNCATE와 DROP은 암묵적 커밋을 일으키는 DDL이라 되돌릴 수 없다. PostgreSQL은 DDL도 트랜잭션 안에서 실행되므로 BEGIN 뒤의 TRUNCATE, DROP을 ROLLBACK으로 되돌린다. PostgreSQL의 TRUNCATE는 기본값으로 시퀀스를 초기화하지 않고 `RESTART IDENTITY`를 붙여야 초기화한다. 이 장의 실험(MySQL 8.4, 20만 행)에서 DELETE는 0.52~0.58초, TRUNCATE는 0.02~0.04초 걸렸다. 자세한 실험은 2.5절.

면접 팁: "TRUNCATE는 롤백이 안 된다"에서 멈추지 말고 DBMS마다 다르다는 점, AUTO_INCREMENT와 트리거 차이까지 말하면 좋다.
:::

::: details Q3. (기본) 제약 조건에는 어떤 것이 있고, 왜 쓰는가?
제약 조건은 테이블에 잘못된 데이터가 들어오지 못하게 DBMS가 직접 지키는 규칙이다. 애플리케이션 코드가 실수해도 데이터베이스가 마지막에 막아 준다.

| 제약 조건 | 막는 것 | MySQL 8.4 위반 오류 |
|---|---|---|
| NOT NULL | 값이 비어 있는(NULL) 컬럼 | ERROR 1048 Column ... cannot be null |
| UNIQUE | 같은 값의 중복 | ERROR 1062 Duplicate entry ... |
| PRIMARY KEY | 중복이거나 NULL인 식별자 | ERROR 1062 또는 1048 |
| FOREIGN KEY | 없는 부모 행을 가리키는 값 | ERROR 1452 Cannot add or update a child row |
| CHECK | 조건을 어기는 값(예: 음수 가격) | ERROR 3819 Check constraint ... is violated |
| DEFAULT | 막지 않고, 값을 안 주면 기본값을 채운다 | 없음 |

같은 데이터베이스에 여러 서비스, 배치 작업, 운영자가 접근한다. 앱 코드의 검증만으로는 빠지는 경로가 생기지만, 제약 조건은 모든 경로에 똑같이 적용된다. CHECK는 조건 결과가 NULL(UNKNOWN)이면 통과시킨다는 점도 함께 알아 둔다. 자세한 예는 3절.
:::

::: details Q4. (기본) 기본 키(PK)와 UNIQUE 제약의 차이는?
둘 다 중복을 막는다. 다만 기본 키는 NULL을 허용하지 않고, 테이블에 하나만 둘 수 있으며, 행을 대표하는 식별자 역할을 한다.

| 구분 | PRIMARY KEY | UNIQUE |
|---|---|---|
| 중복 | 불가 | 불가 |
| NULL | 불가(NOT NULL이 자동으로 붙음) | 허용(MySQL, PostgreSQL은 여러 개 허용) |
| 테이블당 개수 | 하나 | 여러 개 |
| 쓰임 | 행의 식별자, FK가 주로 가리키는 대상 | 이메일, 사번 같은 대체 키 |

UNIQUE의 NULL 처리는 DBMS마다 다르다. SQL Server는 UNIQUE 컬럼에 NULL을 하나만 허용하고, PostgreSQL 15부터는 `UNIQUE NULLS NOT DISTINCT`로 NULL을 하나만 허용하게 바꿀 수 있다. MySQL(InnoDB)에서는 기본 키가 곧 클러스터드 인덱스라서 행이 기본 키 순서로 저장된다([13장 인덱스의 구조](/study/database/13-index-structure)). 이 장의 실험에서 기본 키를 하나 더 만들려 하자 ERROR 1068 Multiple primary key defined가 났다.
:::

::: details Q5. (기본) 외래 키의 ON DELETE CASCADE, SET NULL, RESTRICT는 어떻게 다르고, 실무에서 무엇을 조심하는가?
부모 행을 지울 때 그 행을 가리키는 자식 행을 어떻게 할지 정하는 옵션이다. CASCADE는 자식도 함께 지우고, SET NULL은 자식의 FK 값을 NULL로 바꾸고, RESTRICT는 자식이 있으면 부모 삭제를 거부한다.

옵션을 생략하면 NO ACTION이 된다. MySQL(InnoDB)에서 NO ACTION은 RESTRICT와 같다. PostgreSQL에서는 NO ACTION만 검사를 트랜잭션 끝으로 미룰 수 있다(DEFERRABLE). SET DEFAULT는 PostgreSQL에서는 동작하지만 MySQL(InnoDB)에서는 쓸 수 없다.

실무에서 조심할 점:
- CASCADE는 연쇄로 퍼진다. 고객 하나를 지웠는데 주문, 결제, 배송 기록까지 사라질 수 있다. 중요한 기록은 RESTRICT로 막고 논리 삭제를 검토한다.
- MySQL은 CASCADE로 지워진 자식 행에서 트리거를 실행하지 않는다. 트리거로 감사 기록을 남긴다면 기록이 빠진다.
- PostgreSQL은 FK 컬럼에 인덱스를 자동으로 만들지 않는다. 인덱스가 없으면 부모 행을 지울 때마다 자식 테이블을 전부 훑는다. MySQL은 자동으로 만든다.

면접 팁: CASCADE의 편리함보다 "의도치 않은 대량 삭제"라는 위험을 먼저 말하는지를 본다.
:::

::: details Q6. (기본) GRANT, REVOKE, ROLE은 무엇이고, 권한은 어떻게 나눠 주는가?
GRANT는 권한을 주고 REVOKE는 거둔다. ROLE은 권한 여러 개를 묶어 이름을 붙인 것으로, 사람마다 권한을 하나씩 주는 대신 역할 하나를 준다.

원칙은 최소 권한이다. 일에 필요한 만큼만 준다. 예를 들어 웹 애플리케이션 계정에는 자기 데이터베이스의 SELECT, INSERT, UPDATE, DELETE만 주고 DROP과 GRANT는 주지 않는다. 테이블 구조 변경은 배포용 계정이 맡고, 분석가는 읽기 전용 역할을 받는다.

```sql
CREATE ROLE read_only;
GRANT SELECT ON shop.* TO read_only;          -- MySQL 문법
GRANT read_only TO 'analyst'@'%';
SET DEFAULT ROLE read_only TO 'analyst'@'%';  -- MySQL은 역할을 켜야 적용된다
```

MySQL 8.4는 역할을 받아도 세션에서 켜지 않으면 권한이 적용되지 않는다(`activate_all_roles_on_login` 기본값 OFF). PostgreSQL은 역할을 받는 즉시 그 권한을 물려받는다. 자세한 설명은 4절.
:::

::: details Q7. (심화) DDL은 트랜잭션으로 되돌릴 수 있는가?
DBMS마다 다르다. MySQL과 Oracle은 DDL이 암묵적 커밋을 일으켜 되돌릴 수 없고, PostgreSQL은 대부분의 DDL을 트랜잭션 안에서 ROLLBACK할 수 있다.

MySQL에서 START TRANSACTION 뒤에 INSERT를 하고 CREATE TABLE을 실행한 다음 ROLLBACK하면, 앞의 INSERT가 이미 커밋되어 남아 있다. DDL이 실행 직전에 열린 트랜잭션을 커밋하기 때문이다. MySQL 8.0부터 DDL은 원자적이라서 서버가 중간에 죽어도 반쯤 바뀐 상태로 남지 않는다. 하지만 이것은 사용자가 ROLLBACK할 수 있다는 뜻이 아니다.

PostgreSQL은 BEGIN 안에서 CREATE TABLE, ALTER TABLE, TRUNCATE를 실행한 뒤 ROLLBACK하면 모두 원래대로 돌아간다. 데이터베이스를 만들고 지우는 명령처럼 트랜잭션 블록 안에서 아예 실행할 수 없는 일부 명령만 예외다. 자세한 실험은 2.6절.

면접 팁: 마이그레이션 스크립트가 중간에 실패하면 어떻게 되는지로 이어 묻는 경우가 많다. MySQL에서는 이미 실행된 DDL을 되돌리는 스크립트를 따로 준비해야 한다.
:::

::: details Q8. (심화) 운영 중인 큰 테이블에 ALTER TABLE을 실행하면 왜 위험한가?
변경 종류에 따라 테이블 전체를 복사하거나 다시 써야 하고, 그동안 쓰기가 막히거나, 잠깐이라도 테이블 단위 잠금을 기다리느라 다른 쿼리가 줄줄이 멈출 수 있기 때문이다.

- 테이블 재작성: MySQL 8.4에서 컬럼 타입 변경은 테이블 복사(ALGORITHM=COPY)로만 되고 그동안 다른 쓰기(DML)를 막는다. 이 장의 실험에서 20만 행 테이블의 INT 컬럼을 BIGINT로 바꾸는 데 MySQL 0.70초, PostgreSQL 1.6초가 걸렸다. 시간은 행 수에 비례해 늘어난다.
- 메타데이터 락 대기: 컬럼 추가처럼 즉시 끝나는(INSTANT) 변경도 잠깐 배타 메타데이터 락이 필요하다. 그 테이블을 쓰는 오래된 트랜잭션이 있으면 ALTER가 기다리고, ALTER 뒤에 온 SELECT까지 "Waiting for table metadata lock" 상태로 줄을 선다. MySQL의 `lock_wait_timeout` 기본값은 31,536,000초(1년)다.
- 복제 지연: 프라이머리에서 오래 걸린 ALTER는 레플리카에서도 다시 실행되므로 그동안 레플리카 반영이 늦어진다.

그래서 운영에서는 변경 종류별 동작(INSTANT, INPLACE, COPY)을 먼저 확인하고, 락 대기 시간을 짧게 설정해 실행하고, 큰 변경은 pt-online-schema-change나 gh-ost 같은 온라인 스키마 변경 도구를 쓴다. 자세한 방법은 [DB 성능 최적화 9장 DB 마이그레이션](/study/db-optimization/09-migration)에서 다룬다.
:::

::: info 학습 목표
- SQL 명령을 DDL, DML, DCL, TCL로 나누고 각각 무엇을 다루는지 설명할 수 있다.
- CREATE, ALTER, DROP, TRUNCATE로 테이블을 만들고 바꾸고 지울 수 있다.
- DELETE, TRUNCATE, DROP의 차이(롤백, AUTO_INCREMENT, 트리거, 속도)를 MySQL과 PostgreSQL 기준으로 말할 수 있다.
- 제약 조건 6가지를 쓰고, 어떤 INSERT가 어떤 오류로 막히는지 예상할 수 있다.
- GRANT, REVOKE, ROLE로 계정에 필요한 만큼만 권한을 줄 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [1장 데이터베이스란](/study/database/01-what-is-database), [2장 관계형 모델](/study/database/02-relational-model)
- 이 장에서 처음 나오는 말
  - SQL: 관계형 데이터베이스에 일을 시키는 표준 언어
  - 스키마(schema): 테이블의 컬럼, 타입, 규칙을 정한 설계. 테이블을 담는 이름 공간을 가리키기도 한다(MySQL에서는 데이터베이스와 같은 말)
  - 제약 조건(constraint): 테이블에 들어올 수 있는 값을 제한하는 규칙
  - 트랜잭션: 여러 SQL을 묶어 전부 반영하거나 전부 취소하는 작업 단위([18장](/study/database/18-transaction-acid)에서 자세히)
  - 권한(privilege): 어떤 계정이 어떤 객체에 할 수 있는 일(읽기, 쓰기, 삭제 등)
  - 역할(role): 권한 여러 개를 묶어 이름을 붙인 것
:::

건물을 짓는다고 하자. 먼저 설계도를 그려 방의 크기와 개수를 정하고, 그 방에 가구를 넣고 옮기고 뺀다. 누가 어느 방에 들어갈 수 있는지는 출입 카드로 정한다. SQL도 같은 식으로 나뉜다. 이 장은 설계도(DDL)와 출입 카드(DCL)를 다루고, 가구 넣고 빼기(DML)는 [4장 SQL 기초](/study/database/04-sql-basics)에서 다룬다.

## 1. SQL의 네 갈래: DDL, DML, DCL, TCL

이 절에서는 SQL 명령을 무엇을 다루느냐에 따라 넷으로 나눈다. 갈래마다 되돌릴 수 있는지, 누가 언제 실행하는지가 달라서, 분류를 알면 처음 보는 명령의 성격도 짐작할 수 있다.

SQL(Structured Query Language)은 관계형 데이터베이스를 다루기 위한 표준 언어다. 기능에 따라 4가지로 분류한다. 먼저 건물 비유로 보면 다음과 같다.

| 분류 | 건물에 비유하면 | 다루는 것 |
|---|---|---|
| DDL | 설계도를 그리고 고친다(방을 만들고, 넓히고, 허문다) | 테이블 같은 객체의 구조 |
| DML | 방에 가구를 넣고, 옮기고, 뺀다 | 테이블 안의 행(데이터) |
| DCL | 출입 카드를 발급하고 회수한다 | 계정과 역할의 권한 |
| TCL | 가구 여러 개의 배치를 한 번에 확정하거나 통째로 무른다 | 트랜잭션 |

비유가 맞지 않는 곳도 있다. 실제 건물은 허물면 되돌리기 어렵지만, PostgreSQL에서는 테이블을 지우는 DROP도 트랜잭션 안이라면 되돌릴 수 있다(2.6절).

정확한 이름과 역할은 다음 표와 같다.

| 분류 | 전체 명칭 | 역할 | 주요 명령어 |
|------|----------|------|------------|
| DDL | Data Definition Language | 데이터 구조(스키마) 정의 및 변경 | CREATE, ALTER, DROP, TRUNCATE |
| DML | Data Manipulation Language | 데이터 삽입, 수정, 삭제, 조회 | INSERT, UPDATE, DELETE, SELECT |
| DCL | Data Control Language | 접근 권한 관리 | GRANT, REVOKE |
| TCL | Transaction Control Language | 트랜잭션 제어 | COMMIT, ROLLBACK, SAVEPOINT |

![SQL 명령의 네 갈래와 대표 명령](/images/study-database/03-sql-categories-light.png)
![SQL 명령의 네 갈래와 대표 명령](/images/study-database/03-sql-categories-dark.png)

- DDL(Data Definition Language, 데이터 정의어)은 테이블, 인덱스, 뷰 같은 객체를 만들고(CREATE), 바꾸고(ALTER), 없앤다(DROP).
- DML(Data Manipulation Language, 데이터 조작어)은 테이블 안의 행을 읽고(SELECT), 넣고(INSERT), 고치고(UPDATE), 지운다(DELETE).
- DCL(Data Control Language, 데이터 제어어)은 계정에 권한을 주고(GRANT) 거둔다(REVOKE).
- TCL(Transaction Control Language, 트랜잭션 제어어)은 여러 명령을 한 단위로 확정하거나(COMMIT) 취소한다(ROLLBACK). SAVEPOINT는 트랜잭션 중간에 "여기까지는 되돌리지 않겠다"는 표시를 남긴다.

::: warning 헷갈리기 쉬운 점
- TRUNCATE는 행을 지우지만 DML이 아니라 DDL이다. 행을 하나씩 지우지 않고 테이블을 새로 만드는 방식으로 비우기 때문이다. MySQL 문서는 TRUNCATE를 "모든 행을 지우는 DELETE, 또는 DROP TABLE 뒤에 CREATE TABLE을 하는 것과 비슷하다"고 설명하고 DDL로 분류한다.
- SELECT를 DQL(Data Query Language, 데이터 질의어)로 따로 떼어 다섯 갈래로 나누는 책도 있다. 이 스터디는 SELECT를 DML에 넣는다.
- MySQL에서 DDL은 열려 있던 트랜잭션을 자동으로 커밋한다(암묵적 커밋). 그래서 DDL 앞에서 한 INSERT까지 확정되어 버린다(2.6절).
:::

갈래마다 실행하는 사람과 시점도 대체로 다르다. 작은 팀에서는 개발자가 모두 맡기도 하니 일반적인 경향으로 보면 된다.

| 분류 | 주로 실행하는 쪽 | 실행 시점 |
|---|---|---|
| DDL | 개발자, DBA(데이터베이스 관리자) | 배포할 때(마이그레이션 스크립트) |
| DML | 애플리케이션 | 요청을 처리할 때마다 |
| DCL | DBA, 운영자 | 계정을 만들거나 권한을 바꿀 때 |
| TCL | 애플리케이션 | 여러 DML을 한 단위로 묶을 때 |

::: info 이 장의 실행 환경
예제는 MySQL 8.4.13(InnoDB) 컨테이너에서 실행한 결과다. PostgreSQL 18.6과 다르게 동작하는 곳은 따로 적었다. 오류 메시지에 보이는 `d02`는 실습용 데이터베이스 이름이다. 예제마다 같은 이름의 테이블(users, products 등)을 새로 만든다고 보고 썼으므로, 직접 따라 할 때는 앞 예제의 테이블을 지우고 실행한다.
:::

## 2. DDL: 테이블의 구조를 정한다

이 절에서는 테이블을 만들고(CREATE), 고치고(ALTER), 없애고(DROP), 비우는(TRUNCATE) 명령을 차례로 본다. 이어서 면접 단골인 DELETE, TRUNCATE, DROP의 차이를 MySQL과 PostgreSQL에서 직접 실험해 비교한다.

DDL은 데이터베이스 객체(테이블, 인덱스, 뷰 등)의 구조를 정의하고 변경하는 언어다. DDL 명령은 즉시 커밋되며 롤백이 불가능한 경우가 많다. MySQL과 Oracle이 그렇다. PostgreSQL은 대부분의 DDL을 트랜잭션 안에서 되돌릴 수 있다(2.6절).

### 2.1 CREATE TABLE: 테이블 만들기

테이블을 생성한다. 컬럼명, 데이터 타입, 제약 조건을 함께 정의한다. 아래 employees(직원) 테이블은 소속 부서를 departments(부서) 테이블에서 찾아 확인하므로, departments를 먼저 만들어 둔다.

```sql
CREATE TABLE departments (
    dept_id   INT PRIMARY KEY,
    dept_name VARCHAR(50) NOT NULL
);
```

이제 직원 테이블을 만든다.

```sql
CREATE TABLE employees (
    emp_id      INT             NOT NULL,
    name        VARCHAR(100)    NOT NULL,
    email       VARCHAR(200)    UNIQUE,
    dept_id     INT,
    hire_date   DATE            DEFAULT (CURRENT_DATE),
    salary      DECIMAL(10, 2)  CHECK (salary > 0),
    PRIMARY KEY (emp_id),
    FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
);
```

한 줄씩 읽으면 다음과 같다. 컬럼 하나는 "이름, 데이터 타입, 제약 조건" 순서로 적는다.

| 줄 | 뜻 |
|---|---|
| `emp_id INT NOT NULL` | 정수 컬럼이고, 비워 둘 수 없다 |
| `name VARCHAR(100) NOT NULL` | 최대 100글자 문자열이고, 비워 둘 수 없다 |
| `email VARCHAR(200) UNIQUE` | 다른 직원과 같은 이메일을 가질 수 없다 |
| `dept_id INT` | 소속 부서 번호. 아무 규칙이 없으니 비워 둘 수 있다 |
| `hire_date DATE DEFAULT (CURRENT_DATE)` | 입사일. 값을 주지 않으면 오늘 날짜가 들어간다 |
| `salary DECIMAL(10, 2) CHECK (salary > 0)` | 전체 10자리, 소수점 아래 2자리 숫자이고, 0보다 커야 한다 |
| `PRIMARY KEY (emp_id)` | emp_id가 행을 구별하는 기본 키다 |
| `FOREIGN KEY (dept_id) REFERENCES departments(dept_id)` | dept_id에는 departments에 실제로 있는 부서 번호만 넣을 수 있다 |

::: warning MySQL에서는 기본값에 쓰는 식을 괄호로 감싼다
옛 글은 `DEFAULT CURRENT_DATE`로 썼다. PostgreSQL은 이 문장을 받지만 MySQL 8.4는 ERROR 1064(문법 오류)를 낸다. MySQL에서 기본값에 함수 같은 식을 쓰려면 `DEFAULT (CURRENT_DATE)`처럼 괄호로 감싼다. 괄호를 쓴 형태는 PostgreSQL에서도 동작하므로 위 예제는 괄호를 썼다. 예외로 DATETIME, TIMESTAMP 컬럼의 `DEFAULT CURRENT_TIMESTAMP`는 MySQL에서도 괄호 없이 쓴다(3.6절 예제).
:::

자주 쓰는 데이터 타입은 다음과 같다.

| 타입 | 뜻 | 값의 예 |
|---|---|---|
| INT | 정수(약 -21억 ~ 21억) | 101, -5 |
| VARCHAR(n) | 최대 n글자의 문자열 | '홍길동' |
| DECIMAL(p, s) | 전체 p자리, 소수점 아래 s자리의 정확한 숫자. 돈 계산에 쓴다 | 4000.00 |
| DATE | 날짜 | '2026-04-14' |
| DATETIME(MySQL), TIMESTAMP | 날짜와 시각 | '2026-04-14 09:30:00' |
| BOOLEAN | 참과 거짓. MySQL은 TINYINT(1)로 저장해 1과 0으로 보여 준다 | TRUE, FALSE |

만든 테이블의 정의는 MySQL에서 `SHOW CREATE TABLE employees`로 볼 수 있다. 실행 결과는 다음과 같다.

```text
CREATE TABLE `employees` (
  `emp_id` int NOT NULL,
  `name` varchar(100) NOT NULL,
  `email` varchar(200) DEFAULT NULL,
  `dept_id` int DEFAULT NULL,
  `hire_date` date DEFAULT (curdate()),
  `salary` decimal(10,2) DEFAULT NULL,
  PRIMARY KEY (`emp_id`),
  UNIQUE KEY `email` (`email`),
  KEY `dept_id` (`dept_id`),
  CONSTRAINT `employees_ibfk_1` FOREIGN KEY (`dept_id`) REFERENCES `departments` (`dept_id`),
  CONSTRAINT `employees_chk_1` CHECK ((`salary` > 0))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_0900_ai_ci
```

이 결과에서 세 가지를 읽을 수 있다.

1. 이름을 주지 않은 제약 조건에 MySQL이 이름을 지어 붙였다(`employees_ibfk_1`, `employees_chk_1`). PostgreSQL은 같은 테이블에 `employees_pkey`, `employees_email_key`, `employees_salary_check`, `employees_dept_id_fkey`라는 이름을 붙인다. 오류 메시지에 이 이름이 나오고, 나중에 제약 조건을 지울 때도 이 이름을 쓰므로 `CONSTRAINT 이름`으로 직접 붙이는 편이 좋다(3.2절 예).
2. PRIMARY KEY와 UNIQUE는 인덱스를 함께 만든다. 중복을 빨리 검사하려면 인덱스가 필요하기 때문이다.
3. MySQL은 FK 컬럼(dept_id)에도 인덱스(`KEY dept_id`)를 자동으로 만들었다. PostgreSQL은 FK 컬럼에 인덱스를 만들지 않는다(3.4절).

### 2.2 ALTER TABLE: 이미 만든 테이블 고치기

기존 테이블의 구조를 변경한다. 컬럼을 더하거나 빼고, 타입이나 이름을 바꾸고, 제약 조건을 붙이거나 뗀다.

```sql
-- 컬럼 추가
ALTER TABLE employees ADD COLUMN phone VARCHAR(20);

-- 컬럼 타입 변경 (MySQL)
ALTER TABLE employees MODIFY COLUMN name VARCHAR(200) NOT NULL;

-- 컬럼 이름 변경 (MySQL)
ALTER TABLE employees RENAME COLUMN phone TO mobile;

-- 컬럼 삭제
ALTER TABLE employees DROP COLUMN mobile;

-- 제약 조건 추가
ALTER TABLE employees ADD CONSTRAINT chk_salary CHECK (salary >= 0);

-- 제약 조건 삭제
ALTER TABLE employees DROP CONSTRAINT chk_salary;
```

MySQL 8.4에서 여섯 문장 모두 `Query OK, 0 rows affected`로 끝났다. PostgreSQL은 문법이 조금 다르다. MODIFY를 쓰면 문법 오류가 나고, 타입과 NOT NULL을 따로 바꾼다. 다음 표의 PostgreSQL 문법도 18.6에서 실행해 확인했다.

| 하려는 일 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| 컬럼 추가 | `ADD COLUMN phone VARCHAR(20)` | 같다 |
| 타입 변경 | `MODIFY COLUMN name VARCHAR(200) NOT NULL` | `ALTER COLUMN name TYPE VARCHAR(200)` |
| NOT NULL 붙이기 | MODIFY에 함께 쓴다 | `ALTER COLUMN name SET NOT NULL` |
| 컬럼 이름 변경 | `RENAME COLUMN phone TO mobile` | 같다 |
| 컬럼 삭제 | `DROP COLUMN mobile` | 같다 |
| 제약 조건 추가, 삭제 | `ADD CONSTRAINT ...`, `DROP CONSTRAINT ...` | 같다 |

제약 조건을 나중에 붙일 때는 이미 들어 있는 데이터도 그 조건을 지켜야 한다. 음수 가격이 들어 있는 테이블에 CHECK를 붙이면 MySQL이 거부한다.

```sql
CREATE TABLE price_demo (price INT);
INSERT INTO price_demo VALUES (100), (-5);
ALTER TABLE price_demo ADD CONSTRAINT chk_price CHECK (price >= 0);
```

```text
ERROR 3819 (HY000): Check constraint 'chk_price' is violated.
```

::: warning 운영 중인 큰 테이블의 ALTER TABLE은 따로 계획한다
개발 환경의 빈 테이블에서는 ALTER TABLE이 눈 깜짝할 새 끝나지만, 운영의 큰 테이블에서는 사정이 다르다. 20만 행 테이블로 실험한 결과는 다음과 같다.

| 변경 | MySQL 8.4 | PostgreSQL 18 |
|---|---|---|
| 컬럼 추가 | `0 rows affected`(행을 복사하지 않음) | 13ms(기본값이 있어도 다시 쓰지 않음) |
| INT를 BIGINT로 타입 변경 | `200000 rows affected`, 0.70초(테이블 복사) | 1.6초(테이블 재작성) |

MySQL 8.4에서 컬럼 추가, 삭제, 이름 변경은 기본으로 INSTANT(메타데이터만 바꿈) 방식이지만, 타입 변경은 테이블을 통째로 복사하고 그동안 쓰기를 막는다. 또 어떤 ALTER든 잠깐은 테이블 단위의 메타데이터 락이 필요해서, 오래 열린 트랜잭션이 있으면 그 뒤로 쿼리가 줄을 선다. 자세한 원리는 면접 질문 Q8과 [DB 성능 최적화 9장 DB 마이그레이션](/study/db-optimization/09-migration)에서 다룬다.
:::

### 2.3 DROP TABLE: 테이블 없애기

테이블과 모든 데이터를 영구적으로 삭제한다. 복구가 불가능하므로 주의해야 한다.

```sql
-- 테이블 삭제
DROP TABLE employees;

-- 테이블이 존재할 때만 삭제 (에러 방지)
DROP TABLE IF EXISTS employees;
```

- DROP TABLE은 테이블 정의, 데이터, 인덱스, 트리거, 제약 조건을 함께 지운다.
- IF EXISTS를 붙이면 테이블이 없어도 오류 없이 넘어간다. MySQL은 오류 대신 NOTE(참고 메시지)를 남긴다. 배포 스크립트를 여러 번 실행해도 안전하게 만들 때 쓴다.
- "복구가 불가능"하다는 말은 DBMS마다 정도가 다르다. MySQL에서 DROP TABLE은 암묵적 커밋을 일으키므로 ROLLBACK으로 되돌릴 수 없고 백업으로만 되살린다. PostgreSQL은 BEGIN 안에서 실행했다면 COMMIT 전까지 ROLLBACK으로 되돌릴 수 있다. 커밋한 뒤에는 둘 다 백업으로만 되살린다.
- 다른 테이블이 FK로 가리키는 테이블은 바로 지울 수 없다. MySQL 문서에 따르면 FK 검사(`foreign_key_checks`)를 끈 뒤에야 지울 수 있다. PostgreSQL은 `DROP TABLE ... CASCADE`로 지울 수 있는데, 이때 자식 테이블은 남고 FK 제약 조건만 사라진다. MySQL의 DROP TABLE에도 CASCADE 키워드를 쓸 수 있지만 아무 일도 하지 않는다(다른 DBMS 문법과 호환하려고 받아 주기만 한다).
- MySQL에서는 테이블을 지워도 그 테이블에 따로 준 권한(GRANT)은 자동으로 지워지지 않는다. 필요하면 REVOKE로 따로 정리한다.

### 2.4 TRUNCATE TABLE: 구조는 두고 데이터만 비우기

테이블의 모든 데이터를 삭제하되 테이블 구조는 유지한다. `DELETE FROM` 보다 빠르며 되돌리기 어렵다. 여기서 "되돌리기 어렵다"는 MySQL에서는 아예 되돌릴 수 없고, PostgreSQL에서는 트랜잭션 안이면 되돌릴 수 있다는 뜻이다(2.5절 실험).

```sql
TRUNCATE TABLE employees;
```

서랍에 든 서류를 치우는 일에 빗대면 세 명령의 차이가 잘 보인다.

- DELETE는 서류를 한 장씩 꺼내 확인하고, 무엇을 버렸는지 장부에 적은 뒤 버린다. 원하는 서류만 골라 버릴 수 있고, 장부가 있으니 되돌릴 수 있다. 대신 서류가 많으면 오래 걸린다.
- TRUNCATE는 서랍을 통째로 빼서 새 빈 서랍으로 바꾼다. 빠르지만 골라 버릴 수 없다. MySQL에서는 서랍에 붙은 번호표(AUTO_INCREMENT)도 1번부터 다시 시작한다.
- DROP은 서랍장 자체를 치운다. 서류를 넣을 곳까지 사라진다.

비유가 맞지 않는 곳도 있다. PostgreSQL의 TRUNCATE는 트랜잭션 안에서라면 바꾼 서랍을 원래 서랍으로 되돌릴 수 있다.

### 2.5 DELETE, TRUNCATE, DROP 비교

이 절은 면접에서 가장 자주 묻는 비교를 표로 정리하고, 표의 각 줄을 MySQL과 PostgreSQL에서 실험으로 확인한다.

![DELETE, TRUNCATE, DROP 실행 뒤 테이블에 남는 것](/images/study-database/03-delete-truncate-drop-light.png)
![DELETE, TRUNCATE, DROP 실행 뒤 테이블에 남는 것](/images/study-database/03-delete-truncate-drop-dark.png)

| 구분 | DROP | TRUNCATE | DELETE |
|------|------|----------|--------|
| 테이블 구조 | 삭제됨 | 유지됨 | 유지됨 |
| 데이터 | 삭제됨 | 전체 삭제 | 조건부 삭제 가능 |
| 롤백 | MySQL 불가, PostgreSQL 가능(트랜잭션 안) | MySQL 불가, PostgreSQL 가능(트랜잭션 안) | 가능(트랜잭션 안) |
| 속도 | 빠름 | 빠름 | 느림 |
| 분류 | DDL | DDL | DML |
| WHERE 조건 | 없음 | 없음(쓰면 문법 오류) | 있음 |
| AUTO_INCREMENT, 시퀀스 | 테이블과 함께 사라짐 | MySQL은 처음 값으로 초기화. PostgreSQL은 기본으로 유지하고 `RESTART IDENTITY`를 주면 초기화 | 이어서 증가 |
| ON DELETE 트리거 | 실행 안 됨 | 실행 안 됨(PostgreSQL은 ON TRUNCATE 트리거가 실행됨) | 지운 행마다 실행 |
| 디스크 공간 | 반환 | 반환 | 바로 반환하지 않음(빈자리는 나중에 재사용) |
| 다른 테이블이 FK로 가리킬 때 | 거부(PostgreSQL은 CASCADE를 주면 FK만 지우고 진행) | 거부(PostgreSQL은 CASCADE를 주면 자식 테이블까지 비움) | FK 옵션대로(RESTRICT면 거부, CASCADE면 자식도 삭제) |
| 필요한 권한 | MySQL은 DROP. PostgreSQL은 테이블 소유자만 가능 | MySQL은 DROP, PostgreSQL은 TRUNCATE | DELETE |

옛 글의 표는 롤백 줄을 "DROP 불가, TRUNCATE 불가(대부분)"로 적었다. MySQL과 Oracle에서는 맞지만 PostgreSQL에서는 둘 다 트랜잭션 안에서 롤백되므로 DBMS별로 나눠 적었다. DELETE의 "가능"도 트랜잭션 안에서 실행했을 때의 이야기다. MySQL은 기본으로 자동 커밋(autocommit)이 켜져 있어서, START TRANSACTION 없이 실행한 DELETE는 바로 확정된다([4장 SQL 기초](/study/database/04-sql-basics)의 실험).

#### 실험 1: ROLLBACK으로 되돌릴 수 있는가

행 3개짜리 board 테이블에서 DELETE와 TRUNCATE를 각각 트랜잭션 안에서 실행하고 ROLLBACK했다.

```sql
CREATE TABLE board (id INT AUTO_INCREMENT PRIMARY KEY, title VARCHAR(20));
INSERT INTO board (title) VALUES ('a'), ('b'), ('c');

START TRANSACTION;
DELETE FROM board;
ROLLBACK;
SELECT COUNT(*) FROM board;

START TRANSACTION;
TRUNCATE TABLE board;
ROLLBACK;
SELECT COUNT(*) FROM board;
```

| 트랜잭션 안에서 실행한 명령 | ROLLBACK 뒤 COUNT(*) (MySQL 8.4) | 같은 실험 (PostgreSQL 18) |
|---|---|---|
| DELETE FROM board | 3 (되돌아옴) | 3 (되돌아옴) |
| TRUNCATE TABLE board | 0 (되돌아오지 않음) | 3 (되돌아옴) |

PostgreSQL에서는 START TRANSACTION 대신 BEGIN을 써도 되고, AUTO_INCREMENT 대신 `GENERATED ALWAYS AS IDENTITY`로 자동 번호 컬럼을 만든다. MySQL의 TRUNCATE는 실행 직전에 트랜잭션을 커밋해 버리므로 그 뒤의 ROLLBACK에는 되돌릴 것이 없다.

#### 실험 2: 자동 번호는 어디서 다시 시작하는가

행 3개(id 1, 2, 3)를 넣고 모두 지운 뒤 새 행을 하나 넣어 id를 확인했다.

```sql
INSERT INTO board (title) VALUES ('a'), ('b'), ('c');   -- id 1, 2, 3
DELETE FROM board;                                      -- 또는 TRUNCATE TABLE board;
INSERT INTO board (title) VALUES ('new');
SELECT * FROM board;
```

| 지운 방법 | 새 행의 id (MySQL 8.4) | 새 행의 id (PostgreSQL 18) |
|---|---|---|
| DELETE FROM board | 4 | 4 |
| TRUNCATE TABLE board | 1 | 4 |
| TRUNCATE TABLE board RESTART IDENTITY | (MySQL에는 이 문법이 없다) | 1 |

DELETE는 번호표를 건드리지 않는다. MySQL의 TRUNCATE는 테이블을 새로 만드는 것과 같아서 번호가 처음 값으로 돌아간다. PostgreSQL의 TRUNCATE는 기본이 `CONTINUE IDENTITY`(번호 유지)라서 `RESTART IDENTITY`를 붙여야 1부터 다시 시작한다.

::: tip 롤백해도 자동 번호는 돌아오지 않는다
실험 중 AUTO_INCREMENT 컬럼이 있는 다른 테이블(실험 3의 board_log)에서, 트랜잭션 안에서 INSERT된 3행이 ROLLBACK으로 사라진 뒤 다음 INSERT가 1번이 아니라 4번을 받았다. 행은 롤백돼도 이미 나눠 준 번호는 돌아오지 않는다. 그래서 id에 빈 번호가 생기는 것은 정상이고, id가 빠짐없이 이어진다고 가정하는 코드를 짜지 않는다.
:::

#### 실험 3: 트리거가 실행되는가

트리거는 어떤 테이블에 INSERT, UPDATE, DELETE가 일어날 때 자동으로 실행되는 작은 프로그램이다([9장](/study/database/09-db-objects)에서 자세히 다룬다). board에서 행이 지워질 때마다 board_log에 기록을 남기는 트리거를 만들었다.

```sql
CREATE TABLE board_log (log_id INT AUTO_INCREMENT PRIMARY KEY, msg VARCHAR(50));
CREATE TRIGGER trg_board_del AFTER DELETE ON board
FOR EACH ROW INSERT INTO board_log (msg) VALUES (CONCAT('deleted id=', OLD.id));
```

id 1, 2, 3이 들어 있는 board에서 `DELETE FROM board`를 실행하자 board_log에 다음 세 행이 생겼다.

| msg |
|---|
| deleted id=1 |
| deleted id=2 |
| deleted id=3 |

이어서 board에 다시 행을 넣고 `TRUNCATE TABLE board`를 실행했을 때 board_log는 그대로 3행이었다. TRUNCATE는 ON DELETE 트리거를 실행하지 않는다. PostgreSQL도 TRUNCATE에서 ON DELETE 트리거를 실행하지 않지만, `AFTER TRUNCATE` 트리거를 따로 만들 수 있고 그 트리거는 실행된다(실험으로 확인). 삭제 이력을 트리거로 남기는 테이블을 TRUNCATE로 비우면 기록이 남지 않는다는 점을 기억한다.

#### 실험 4: 속도와 디스크 공간

같은 데이터 20만 행이 든 테이블 두 개를 만들고, 하나는 DELETE로, 하나는 TRUNCATE로 비웠다. 행 하나에 100자 문자열이 들어 있어 테이블 파일이 약 36MB다. 환경은 Apple Silicon 노트북의 Docker 컨테이너(MySQL 8.4.13)이고 두 번 쟀다.

| 명령 | 걸린 시간(1회, 2회) | 실행 뒤 테이블 파일 크기 |
|---|---|---|
| `DELETE FROM big_del` | 0.52초, 0.58초 | 37,748,736바이트(약 36MB) 그대로 |
| `TRUNCATE TABLE big_trunc` | 0.04초, 0.02초 | 114,688바이트(112KB) |

이 환경에서 TRUNCATE가 열 배 넘게 빨랐다. 차이가 나는 이유는 다음과 같다.

- DELETE는 행을 하나씩 찾아 지운다. 지울 때마다 롤백에 쓸 이전 값(언두 로그), 장애 복구에 쓸 변경 기록(리두 로그), 복제에 쓸 기록(바이너리 로그)을 남기고, 인덱스를 고치고, 트리거를 실행한다. 행이 많을수록 일이 많아진다.
- TRUNCATE는 행을 보지 않는다. MySQL 문서는 TRUNCATE가 테이블을 지우고 다시 만들기 때문에 행을 하나씩 지우는 것보다 훨씬 빠르다고 설명한다. 바이너리 로그에도 문장 하나로 기록된다.

DELETE 뒤에도 파일 크기가 줄지 않은 점도 눈여겨본다. 지운 행의 자리는 비어 있을 뿐 운영체제에 돌려주지 않고, 나중에 들어오는 행이 다시 쓴다. MySQL에서 파일을 줄이려면 OPTIMIZE TABLE처럼 테이블을 다시 만드는 작업이 필요하다.

#### 실험 5: FK로 참조되는 테이블은 비울 수 있는가

child_t의 FK가 parent_t를 가리키게 만들었다. child_t에는 행을 하나도 넣지 않았다.

```sql
CREATE TABLE parent_t (id INT PRIMARY KEY);
CREATE TABLE child_t (id INT PRIMARY KEY, parent_id INT, FOREIGN KEY (parent_id) REFERENCES parent_t(id));
INSERT INTO parent_t VALUES (1), (2);
TRUNCATE TABLE parent_t;
DELETE FROM parent_t WHERE id = 2;
```

```text
ERROR 1701 (42000): Cannot truncate a table referenced in a foreign key constraint (`d02`.`child_t`, CONSTRAINT `child_t_ibfk_1`)
Query OK, 1 row affected
```

MySQL은 자식 테이블이 비어 있어도 FK로 참조되는 테이블의 TRUNCATE를 거부한다. 같은 테이블 안에서 자기 자신을 가리키는 FK만 예외다. DELETE는 가리키는 자식 행이 없는 부모 행을 지울 수 있다.

PostgreSQL도 기본으로 거부하지만 힌트를 함께 준다(이 실험에서는 child_t에 parent_id가 1인 행을 하나 넣었다).

```text
ERROR:  cannot truncate a table referenced in a foreign key constraint
DETAIL:  Table "child_t" references "parent_t".
HINT:  Truncate table "child_t" at the same time, or use TRUNCATE ... CASCADE.
```

힌트대로 `TRUNCATE TABLE parent_t CASCADE`를 실행하자 `NOTICE: truncate cascades to table "child_t"`가 나오고 child_t까지 0행이 되었다. CASCADE는 연결된 테이블을 모두 비우므로 운영에서는 특히 조심한다.

#### 실험 6: 필요한 권한

SELECT와 DELETE 권한만 받은 계정으로 같은 테이블에 DELETE와 TRUNCATE를 실행했다. DELETE는 성공했고 TRUNCATE는 `ERROR 1142 (42000): DROP command denied`로 막혔다. MySQL에서 TRUNCATE를 하려면 DELETE가 아니라 DROP 권한이 필요하다. PostgreSQL은 TRUNCATE라는 권한이 따로 있다. 애플리케이션 계정에 DROP 권한을 주지 않으면 실수로 테이블을 비우는 사고도 함께 막힌다(4절).

::: tip 무엇을 쓸까
- 개발이나 테스트에서 테이블을 통째로 비울 때는 TRUNCATE를 쓴다.
- 운영에서 일부 행을 지울 때는 WHERE를 붙인 DELETE를 쓴다. 지울 행이 수십만 행 이상이면 한 번에 지우지 말고 나눠서 지운다. 한 트랜잭션이 너무 크면 언두 로그가 커지고, 락이 오래 잡히고, 레플리카 반영이 늦어진다. 오래된 데이터를 정리하는 방법은 [DB 성능 최적화 5장 Soft Delete와 아카이빙](/study/db-optimization/05-soft-delete)에서 다룬다.
- 테이블 자체가 더는 필요 없을 때만 DROP을 쓰고, 그 전에 백업을 확인한다.
:::

### 2.6 DDL과 트랜잭션: 되돌릴 수 있는가

2.5절에서 MySQL의 TRUNCATE가 롤백되지 않는 것을 봤다. 이 절에서는 원인인 암묵적 커밋(implicit commit)을 확인한다. 암묵적 커밋은 사용자가 COMMIT을 쓰지 않았는데 특정 명령이 실행되면서 트랜잭션이 자동으로 커밋되는 것이다.

MySQL에서 트랜잭션 안에 INSERT를 하고, DDL인 CREATE TABLE을 실행한 뒤 ROLLBACK했다.

```sql
START TRANSACTION;
INSERT INTO board (title) VALUES ('tx-row');
CREATE TABLE board_tmp (x INT);   -- DDL
ROLLBACK;
SELECT * FROM board;
```

실험 직전 board에는 id 1인 'new' 한 행이 있었다. 실행 결과는 다음과 같다.

| id | title |
|---|---|
| 1 | new |
| 2 | tx-row |

ROLLBACK을 했는데도 'tx-row'가 남았고, board_tmp 테이블도 그대로 있었다. MySQL 문서는 이런 명령이 "실행 전에 COMMIT을 한 것처럼 현재 트랜잭션을 끝내고, 대부분은 실행 뒤에도 커밋한다"고 설명한다. 암묵적 커밋을 일으키는 주요 명령은 다음과 같다.

- 테이블과 객체의 DDL: CREATE TABLE, ALTER TABLE, DROP TABLE, RENAME TABLE, TRUNCATE TABLE, CREATE INDEX, DROP INDEX, CREATE VIEW 등
- 계정과 권한 명령: CREATE USER, DROP USER, GRANT, REVOKE 등
- 트랜잭션과 잠금 명령: 트랜잭션 도중에 START TRANSACTION, BEGIN, LOCK TABLES 등을 실행할 때

MySQL 8.0부터 DDL은 원자적이다. 서버가 DDL 도중에 죽어도 테이블이 반쯤 바뀐 상태로 남지 않고, 전부 반영되거나 전혀 반영되지 않는다. 다만 이것은 장애에 대한 보호이고, 사용자가 ROLLBACK으로 DDL을 되돌릴 수 있다는 뜻은 아니다.

PostgreSQL에서 같은 실험을 하고 ALTER TABLE도 하나 더했다.

```sql
BEGIN;
INSERT INTO board (title) VALUES ('tx-row');
CREATE TABLE board_tmp (x INT);
ALTER TABLE board ADD COLUMN memo TEXT;
ROLLBACK;
```

ROLLBACK 뒤에 board에는 'tx-row'가 없었고, board_tmp 테이블도 없었고, board에 memo 컬럼도 생기지 않았다. PostgreSQL은 CREATE DATABASE처럼 트랜잭션 블록 안에서 실행할 수 없는 일부 명령을 빼면 DDL도 트랜잭션과 함께 되돌린다.

| DBMS | DDL을 ROLLBACK할 수 있는가 |
|---|---|
| MySQL 8.4 | 없다. DDL이 앞뒤로 암묵적 커밋을 일으킨다 |
| Oracle | 없다. DDL이 트랜잭션을 끝낸다 |
| PostgreSQL 18 | 있다. CREATE DATABASE 같은 일부 명령만 트랜잭션 블록 안에서 실행할 수 없다 |

실무에서는 마이그레이션 스크립트(배포 때 실행하는 DDL 묶음)에서 이 차이가 드러난다. MySQL에서 스크립트가 중간에 실패하면 앞에서 실행된 DDL은 이미 반영되어 있다. 그래서 스크립트를 작게 나누고, 되돌리는 스크립트를 따로 준비한다. PostgreSQL은 스크립트 전체를 트랜잭션으로 감싸 실패하면 통째로 되돌릴 수 있다.

### 2.7 TRUNCATE와 동시 접근 (심화)

::: info 처음 읽는다면
이 절은 운영 중인 테이블을 TRUNCATE할 때 다른 세션에 어떤 영향이 가는지에 대한 세부다. 처음에는 건너뛰고 3절로 가도 된다.
:::

- PostgreSQL의 TRUNCATE는 테이블에 ACCESS EXCLUSIVE 락(가장 강한 테이블 락)을 잡는다. 그동안 그 테이블의 SELECT까지 모든 작업이 기다린다. PostgreSQL 문서는 동시 접근이 필요하면 DELETE를 쓰라고 권한다.
- PostgreSQL의 TRUNCATE는 MVCC(여러 버전을 보관해 읽기와 쓰기가 서로 막지 않게 하는 방식, [20장](/study/database/20-lock-mvcc))를 지키지 않는다. TRUNCATE 전에 스냅샷을 잡은 트랜잭션도 TRUNCATE 뒤에는 테이블이 빈 것으로 본다.
- MySQL의 TRUNCATE는 DDL이라서 그 테이블을 쓰는 트랜잭션이 끝날 때까지 메타데이터 락을 기다린다. LOCK TABLES로 테이블 락을 쥔 세션에서는 TRUNCATE를 실행할 수 없다. 바이너리 로그와 복제에서도 DML이 아니라 DDL로 다룬다.

## 3. 제약 조건: 잘못된 데이터를 막는다

이 절에서는 테이블에 규칙을 걸어 잘못된 데이터를 입구에서 막는 법을 본다. 각 제약 조건을 일부러 어기는 INSERT를 실행해서 어떤 오류가 나는지 직접 확인한다.

제약 조건(Constraint)은 테이블에 저장되는 데이터의 무결성을 보장하기 위한 규칙이다. 무결성(integrity)은 데이터가 정확하고 서로 모순이 없는 상태를 말한다. 테이블 생성 시 또는 ALTER TABLE로 추가할 수 있다.

관공서 서류 접수 창구를 떠올리면 쉽다. 창구 직원은 "이름 칸은 비우면 안 된다", "같은 주민번호로 두 번 등록할 수 없다", "주소에는 실제로 있는 지역 코드만 쓴다", "나이는 0 이상이다" 같은 규칙에 맞지 않는 서류를 돌려보낸다. 제약 조건이 바로 이 창구 규칙이다. 규칙을 하나라도 어긴 행은 저장되지 않고 오류가 돌아온다.

![INSERT한 행이 제약 조건 검사를 거쳐 저장되거나 거부되는 흐름](/images/study-database/03-constraint-check-light.png)
![INSERT한 행이 제약 조건 검사를 거쳐 저장되거나 거부되는 흐름](/images/study-database/03-constraint-check-dark.png)

| 제약 조건 | 규칙 | 어기면(MySQL 8.4) |
|---|---|---|
| NOT NULL | 이 컬럼은 비울 수 없다 | ERROR 1048 또는 1364 |
| UNIQUE | 이 컬럼(조합)의 값은 겹칠 수 없다 | ERROR 1062 |
| PRIMARY KEY | NOT NULL과 UNIQUE를 합친 행의 식별자 | ERROR 1062 또는 1048 |
| FOREIGN KEY | 다른 테이블에 실제로 있는 값만 가리킨다 | ERROR 1452(자식 쪽), 1451(부모 쪽) |
| CHECK | 조건식을 만족해야 한다 | ERROR 3819 |
| DEFAULT | 값을 주지 않으면 기본값을 채운다 | 오류 없음 |

"애플리케이션에서 검사하면 되지 않나?"라는 의문이 들 수 있다. 앱의 검증은 사용자에게 친절한 메시지를 보여 주는 데 필요하다. 하지만 같은 데이터베이스에 여러 서비스, 배치 작업, 운영자의 수동 SQL이 함께 들어온다. 앱 검증은 그중 한 경로만 지키고, 제약 조건은 모든 경로를 지킨다. 그래서 둘 다 둔다.

### 3.1 NOT NULL

해당 컬럼에 NULL 값이 저장되는 것을 허용하지 않는다. NULL은 "값이 없다" 또는 "모른다"는 표시다([4장](/study/database/04-sql-basics)에서 자세히 다룬다).

```sql
CREATE TABLE users (
    user_id  INT          NOT NULL,
    username VARCHAR(50)  NOT NULL
);
```

네 가지 INSERT를 실행했다.

```sql
INSERT INTO users (user_id, username) VALUES (1, 'kim');   -- 정상
INSERT INTO users (user_id, username) VALUES (2, NULL);    -- NULL을 직접 넣음
INSERT INTO users (user_id) VALUES (3);                    -- username을 빼먹음
INSERT INTO users (user_id, username) VALUES (4, '');      -- 빈 문자열
```

```text
Query OK, 1 row affected
ERROR 1048 (23000): Column 'username' cannot be null
ERROR 1364 (HY000): Field 'username' doesn't have a default value
Query OK, 1 row affected
```

`SELECT * FROM users`의 결과는 다음과 같다.

| user_id | username |
|---|---|
| 1 | kim |
| 4 | `''`(빈 문자열) |

- 컬럼을 아예 빼먹으면 "기본값이 없다"는 다른 오류(1364)가 난다. NOT NULL 컬럼에 DEFAULT도 없으니 채울 값이 없기 때문이다.
- 빈 문자열('')은 NULL이 아니라서 NOT NULL을 통과한다. 빈 값까지 막으려면 `CHECK (username <> '')` 같은 CHECK를 더한다.
- 이 결과는 MySQL 8.4의 기본 sql_mode에 들어 있는 엄격 모드(STRICT_TRANS_TABLES) 기준이다. 엄격 모드를 끄고 실험하자 username을 빼먹은 INSERT가 오류 대신 경고만 내고 빈 문자열을 넣었다. 운영 서버의 sql_mode에서 엄격 모드를 빼지 않는다.

### 3.2 UNIQUE

해당 컬럼(또는 컬럼 조합)에 중복 값이 저장되는 것을 허용하지 않는다. NULL은 중복으로 처리하지 않는 DBMS가 많다.

```sql
CREATE TABLE users (
    email VARCHAR(200) UNIQUE,
    -- 복합 UNIQUE 제약
    CONSTRAINT uq_name_dept UNIQUE (name, dept_id)
);
```

위 예는 제약 조건 부분만 보인 조각이라 name, dept_id 컬럼 정의가 빠져 있어 그대로는 실행되지 않는다. 컬럼을 채워 실행한 형태는 다음과 같다. `CONSTRAINT uq_name_dept`처럼 이름을 붙이면 오류 메시지에 그 이름이 나온다.

```sql
CREATE TABLE users (
    user_id  INT PRIMARY KEY,
    name     VARCHAR(50),
    dept_id  INT,
    email    VARCHAR(200) UNIQUE,
    CONSTRAINT uq_name_dept UNIQUE (name, dept_id)
);
INSERT INTO users VALUES (1, '김민준', 1, 'kim@example.com');      -- 정상
INSERT INTO users VALUES (2, '이서연', 1, 'kim@example.com');      -- email 중복
INSERT INTO users VALUES (3, '김민준', 1, 'minjun@example.com');   -- (name, dept_id) 중복
INSERT INTO users VALUES (4, '김민준', 2, 'minjun2@example.com');  -- 부서가 달라 정상
INSERT INTO users VALUES (5, '최유진', 1, NULL);                   -- email이 NULL
INSERT INTO users VALUES (6, '강이슬', 1, NULL);                   -- email이 NULL인 행 하나 더
```

```text
Query OK, 1 row affected
ERROR 1062 (23000): Duplicate entry 'kim@example.com' for key 'users.email'
ERROR 1062 (23000): Duplicate entry '김민준-1' for key 'users.uq_name_dept'
Query OK, 1 row affected
Query OK, 1 row affected
Query OK, 1 row affected
```

| user_id | name | dept_id | email |
|---|---|---|---|
| 1 | 김민준 | 1 | kim@example.com |
| 4 | 김민준 | 2 | minjun2@example.com |
| 5 | 최유진 | 1 | NULL |
| 6 | 강이슬 | 1 | NULL |

- 복합 UNIQUE(name, dept_id)는 두 컬럼의 조합이 겹치는 것만 막는다. 같은 이름이라도 부서가 다르면(4번) 들어간다.
- email이 NULL인 행이 두 개(5번, 6번) 모두 들어갔다. NULL은 "모르는 값"이라서 서로 같다고 보지 않기 때문이다.

UNIQUE와 NULL의 관계는 DBMS마다 다르다.

| DBMS | UNIQUE 컬럼에 NULL 여러 개 | 확인 방법 |
|---|---|---|
| MySQL 8.4 | 허용 | 위 실험 |
| PostgreSQL 18 | 기본은 허용. `UNIQUE NULLS NOT DISTINCT`(15부터)로 하나만 허용하게 바꿀 수 있다 | 실험(두 번째 NULL에서 duplicate key 오류) |
| SQL Server | 하나만 허용 | 공식 문서 |

### 3.3 PRIMARY KEY

기본 키 제약이다. NOT NULL + UNIQUE를 결합한 것이다. 테이블당 하나만 정의할 수 있다. 기본 키는 행 하나를 콕 집어 가리키는 이름표다. 주민등록번호가 사람 한 명을 가리키듯, 기본 키 값 하나는 행 하나만 가리킨다.

```sql
CREATE TABLE products (
    product_id INT PRIMARY KEY,
    -- 또는 복합 기본키
    -- PRIMARY KEY (col1, col2)
    name       VARCHAR(100) NOT NULL
);
```

기본 키 규칙을 하나씩 어겨 봤다.

```sql
INSERT INTO products VALUES (1, '키보드');       -- 정상
INSERT INTO products VALUES (1, '마우스');       -- 같은 product_id
INSERT INTO products VALUES (NULL, '모니터');    -- product_id가 NULL
ALTER TABLE products ADD PRIMARY KEY (name);     -- 기본 키를 하나 더
```

```text
Query OK, 1 row affected
ERROR 1062 (23000): Duplicate entry '1' for key 'products.PRIMARY'
ERROR 1048 (23000): Column 'product_id' cannot be null
ERROR 1068 (42000): Multiple primary key defined
```

- 중복은 UNIQUE와 같은 오류(1062)로, NULL은 NOT NULL과 같은 오류(1048)로 막힌다. 기본 키가 두 제약을 합친 것임을 오류 번호로도 확인할 수 있다.
- 복합 기본 키는 두 개 이상의 컬럼을 묶어 하나의 기본 키로 쓴다. 예를 들어 주문 상세 테이블은 `PRIMARY KEY (order_id, product_id)`로 "한 주문에 같은 상품은 한 줄"을 보장한다.
- 기본 키로 무엇을 고를지(자동 증가 번호, UUID 등)는 저장 구조와 성능에 영향을 준다. [13장 인덱스의 구조](/study/database/13-index-structure)에서 다룬다.

### 3.4 FOREIGN KEY

외래 키 제약이다. 다른 테이블의 기본 키(또는 UNIQUE 컬럼)를 참조하여 참조 무결성을 보장한다. 참조 무결성은 "가리키는 대상이 반드시 실제로 있어야 한다"는 규칙이다. 가리키는 쪽(orders)을 자식 테이블, 가리켜지는 쪽(customers)을 부모 테이블이라고 부른다.

```sql
CREATE TABLE orders (
    order_id   INT PRIMARY KEY,
    customer_id INT,
    FOREIGN KEY (customer_id)
        REFERENCES customers(customer_id)
        ON DELETE CASCADE      -- 부모 행 삭제 시 자식 행도 삭제
        ON UPDATE CASCADE      -- 부모 키 변경 시 자식 키도 변경
);
```

부모 테이블과 데이터를 다음처럼 준비했다(orders는 위 정의로 만들었다).

```sql
CREATE TABLE customers (customer_id INT PRIMARY KEY, name VARCHAR(50));
INSERT INTO customers VALUES (1, '김민준'), (2, '이서연');
INSERT INTO orders VALUES (101, 1), (102, 1), (103, 2);
```

customers(부모)

| customer_id | name |
|---|---|
| 1 | 김민준 |
| 2 | 이서연 |

orders(자식)

| order_id | customer_id |
|---|---|
| 101 | 1 |
| 102 | 1 |
| 103 | 2 |

먼저 없는 고객(99번)의 주문을 넣어 봤다.

```sql
INSERT INTO orders VALUES (104, 99);
```

```text
ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`d02`.`orders`, CONSTRAINT `orders_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`customer_id`) ON DELETE CASCADE ON UPDATE CASCADE)
```

PostgreSQL에서는 `ERROR: insert or update on table "orders" violates foreign key constraint "orders_customer_id_fkey"`와 함께 `DETAIL: Key (customer_id)=(99) is not present in table "customers".`가 나온다.

이제 부모 행을 지우거나 키를 바꿔 CASCADE를 확인한다.

```sql
DELETE FROM customers WHERE customer_id = 1;               -- 결과: Query OK, 1 row affected
UPDATE customers SET customer_id = 20 WHERE customer_id = 2;
SELECT * FROM orders;
```

| order_id | customer_id |
|---|---|
| 103 | 20 |

- 고객 1을 지우자 그 고객의 주문 101, 102가 함께 지워졌다(ON DELETE CASCADE). 그런데 결과 메시지는 `1 row affected`로 부모 행 수만 셌다. 자식 테이블에서 몇 행이 같이 지워졌는지는 메시지만 봐서는 알 수 없다.
- 고객 2의 번호를 20으로 바꾸자 주문 103의 customer_id도 20으로 바뀌었다(ON UPDATE CASCADE).

부모 행을 지울 때 자식 행을 어떻게 할지는 다음 옵션으로 정한다. 같은 데이터에서 옵션만 바꿔 고객 1을 지운 결과를 그림으로 보면 다음과 같다.

![외래 키 옵션별로 부모 행을 지웠을 때 자식 행의 변화](/images/study-database/03-fk-actions-light.png)
![외래 키 옵션별로 부모 행을 지웠을 때 자식 행의 변화](/images/study-database/03-fk-actions-dark.png)

| 옵션 | 설명 | MySQL 8.4(InnoDB) | PostgreSQL 18 |
|------|------|---|---|
| `CASCADE` | 부모 변경/삭제 시 자식도 함께 변경/삭제 | 지원 | 지원 |
| `SET NULL` | 부모 삭제 시 자식의 FK를 NULL로 설정 | 지원 | 지원 |
| `SET DEFAULT` | 부모 삭제 시 자식의 FK를 DEFAULT 값으로 설정 | 동작하지 않음(아래 설명) | 지원 |
| `RESTRICT` | 자식 행이 존재하면 부모 변경/삭제 금지 | 지원 | 지원(즉시 검사) |
| `NO ACTION` | RESTRICT와 유사 (DBMS마다 다소 차이 있음) | 옵션을 생략하면 이것. RESTRICT와 같다 | 옵션을 생략하면 이것. 검사를 트랜잭션 끝으로 미룰 수 있다 |

옵션별 실행 결과는 다음과 같다. 각 실험은 customers와 orders를 위와 같은 데이터로 새로 만들고 FK 옵션만 바꿔 `DELETE FROM customers WHERE customer_id = 1`을 실행했다. SET DEFAULT 실험만 기본값 0이 가리킬 부모 행(customer_id 0)을 하나 더 넣었다.

| FK 옵션 | MySQL 8.4 결과 | orders에 남은 행 |
|---|---|---|
| ON DELETE CASCADE | 성공 | (103, 2) |
| ON DELETE SET NULL | 성공 | (101, NULL), (102, NULL), (103, 2) |
| ON DELETE RESTRICT | ERROR 1451 Cannot delete or update a parent row: a foreign key constraint fails (...) | 그대로 3행 |
| 옵션 생략(NO ACTION) | ERROR 1451(위와 같다). UPDATE로 부모 키를 바꿔도 같은 오류 | 그대로 3행 |
| ON DELETE SET DEFAULT | 테이블은 만들어지지만 삭제 때 ERROR 1451 | 그대로 3행 |

SET DEFAULT에 대해 MySQL 문서는 "InnoDB가 이 정의를 거부한다"고 적었지만, 8.4.13에서 실험하자 테이블은 만들어지고 부모 행을 지울 때 ERROR 1451로 막혔다. 어느 쪽이든 MySQL에서는 SET DEFAULT를 쓸 수 없다. PostgreSQL에서는 같은 실험에서 주문 101, 102의 customer_id가 기본값 0으로 바뀌었다(103은 그대로 2). PostgreSQL도 옵션을 생략(NO ACTION)하거나 RESTRICT를 주면 MySQL처럼 삭제를 거부했다.

PostgreSQL의 NO ACTION과 RESTRICT는 검사 시점이 다르다. RESTRICT는 즉시 검사하고 미룰 수 없다. NO ACTION은 FK를 `DEFERRABLE INITIALLY DEFERRED`로 만들면 검사를 트랜잭션 끝(COMMIT)으로 미룬다. 실험에서 트랜잭션 안에서 부모 행을 먼저 지우고 자식 행의 FK를 NULL로 고친 뒤 COMMIT하자 오류 없이 끝났다. MySQL(InnoDB)은 FK 검사를 미루는 기능이 없다.

::: warning 외래 키를 쓸 때 조심할 점
1. CASCADE는 연쇄로 퍼진다. 고객을 지우면 주문이 지워지고, 주문을 가리키는 결제와 배송 기록까지 따라 지워질 수 있다. 결과 메시지에는 부모 행 수만 나오므로 얼마나 지워졌는지 알아채기 어렵다. 지우면 안 되는 기록은 RESTRICT로 막고, 지운 것처럼 표시만 하는 논리 삭제를 검토한다([DB 성능 최적화 5장](/study/db-optimization/05-soft-delete)).
2. MySQL은 CASCADE로 지워진 자식 행에서 트리거를 실행하지 않는다. orders에 삭제 기록용 AFTER DELETE 트리거를 걸고 고객 1을 지운 실험에서, MySQL은 기록이 0행이었고 PostgreSQL은 2행(101, 102)이었다.
3. FK 컬럼에는 인덱스가 필요하다. 부모 행을 지우거나 키를 바꿀 때 자식 테이블에서 그 값을 가진 행을 찾아야 하기 때문이다. MySQL은 FK 컬럼에 인덱스를 자동으로 만들지만, PostgreSQL은 만들지 않으므로 직접 만든다.
4. FK 검사에는 잠금이 따른다. InnoDB는 자식 행을 넣거나 고칠 때 확인한 부모 행에 공유 락을 건다. 주문이 몰리는 인기 상품의 부모 행처럼 한 행에 검사가 몰리면 동시성에 영향을 줄 수 있다.
5. 그래서 FK를 데이터베이스에 걸지 않고 애플리케이션에서만 관리하는 회사도 있다. 데이터를 여러 데이터베이스에 나눠 담으면(샤딩, [24장](/study/database/24-distributed-db)) 데이터베이스를 넘나드는 FK는 걸 수 없고, gh-ost 같은 온라인 스키마 변경 도구는 FK가 걸린 테이블을 지원하지 않는다. 대신 무결성을 지킬 책임이 애플리케이션으로 넘어간다는 점을 알고 선택한다.
:::

### 3.5 CHECK

컬럼 값이 특정 조건을 만족해야 함을 정의한다. 가격은 0 이상, 상태 값은 정해진 목록 중 하나처럼 업무 규칙을 데이터베이스에 적어 둔다.

```sql
CREATE TABLE products (
    price    DECIMAL(10, 2) CHECK (price >= 0),
    status   VARCHAR(20)    CHECK (status IN ('ACTIVE', 'INACTIVE', 'DELETED'))
);
```

```sql
INSERT INTO products (price, status) VALUES (15000, 'ACTIVE');    -- 정상
INSERT INTO products (price, status) VALUES (-500, 'ACTIVE');     -- 음수 가격
INSERT INTO products (price, status) VALUES (9900, 'SOLD_OUT');   -- 목록에 없는 상태
INSERT INTO products (price, status) VALUES (NULL, NULL);         -- 둘 다 NULL
```

```text
Query OK, 1 row affected
ERROR 3819 (HY000): Check constraint 'products_chk_1' is violated.
ERROR 3819 (HY000): Check constraint 'products_chk_2' is violated.
Query OK, 1 row affected
```

| price | status |
|---|---|
| 15000.00 | ACTIVE |
| NULL | NULL |

- 이름을 주지 않아 MySQL이 `products_chk_1`, `products_chk_2`처럼 "테이블 이름_chk_번호"로 지었다. 어떤 규칙을 어겼는지 오류만 보고 알기 어려우니 `CONSTRAINT chk_price CHECK (price >= 0)`처럼 이름을 붙이는 편이 좋다.
- NULL은 CHECK를 통과했다. CHECK는 조건이 FALSE일 때만 거부하고, TRUE이거나 UNKNOWN(NULL과 비교한 결과)이면 통과시킨다. `NULL >= 0`은 TRUE도 FALSE도 아닌 UNKNOWN이기 때문이다(3값 논리, [4장](/study/database/04-sql-basics)). NULL까지 막으려면 NOT NULL을 함께 건다.
- MySQL은 8.0.16부터 CHECK를 실제로 검사한다. 그 이전 버전은 CHECK 문법을 받기만 하고 검사하지 않았으므로, 오래된 MySQL에서 만든 테이블의 CHECK를 믿지 않는다.

### 3.6 DEFAULT

값이 삽입되지 않을 때 사용할 기본값을 지정한다. 엄밀히는 무언가를 막는 규칙이 아니지만, 테이블 정의에 함께 적는 규칙이라 제약 조건과 함께 다룬다.

```sql
CREATE TABLE logs (
    log_id     INT      PRIMARY KEY,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    is_deleted BOOLEAN  DEFAULT FALSE
);
```

기본값이 언제 쓰이는지 세 가지로 확인했다.

```sql
INSERT INTO logs (log_id) VALUES (1);                                     -- 컬럼을 생략
INSERT INTO logs (log_id, created_at, is_deleted) VALUES (2, NULL, NULL); -- NULL을 직접 넣음
INSERT INTO logs VALUES (3, DEFAULT, DEFAULT);                            -- DEFAULT 키워드
SELECT * FROM logs;
```

| log_id | created_at | is_deleted |
|---|---|---|
| 1 | 2026-11-03 08:17:57 | 0 |
| 2 | NULL | NULL |
| 3 | 2026-11-03 08:17:57 | 0 |

- 기본값은 컬럼을 생략했거나 DEFAULT 키워드를 썼을 때만 들어간다. NULL을 직접 넣으면(2번) 기본값 대신 NULL이 저장된다. "NULL이 들어오면 기본값으로 바꿔 준다"는 뜻이 아니다.
- created_at은 실행한 시각이다(컨테이너 시간대 UTC 기준이라 한국 시각보다 9시간 이르다).
- MySQL은 BOOLEAN을 TINYINT(1)로 저장해 FALSE를 0으로 보여 준다. PostgreSQL은 진짜 불리언 타입이 있어 f(false)로 보여 준다.

## 4. DCL: 권한을 주고 거둔다

이 절에서는 계정을 만들고, 필요한 권한만 주고, 필요 없어진 권한을 거두는 법을 본다. 권한이 없는 명령이 실제로 어떤 오류로 막히는지도 확인한다.

DCL은 데이터베이스 객체에 대한 접근 권한을 관리하는 언어다. 보안과 접근 제어의 핵심이다. 회사 건물의 출입 카드를 생각하면 쉽다. 관리실(DBA)은 직원에게 카드를 발급하고(계정 생성), 필요한 층만 열리게 설정하고(GRANT), 퇴사하거나 부서를 옮기면 권한을 지운다(REVOKE). 사람마다 층을 하나씩 설정하는 대신 "개발팀 카드", "방문자 카드"처럼 권한 묶음을 정해 두고 묶음째 주기도 한다. 이 묶음이 역할(ROLE)이다.

### 4.1 계정 만들기

권한을 주려면 먼저 계정이 있어야 한다. MySQL 8.4에서 없는 계정에 GRANT를 실행하면 `ERROR 1410 (42000): You are not allowed to create a user with GRANT`가 난다. GRANT가 계정을 자동으로 만들어 주지 않으므로 CREATE USER를 먼저 실행한다.

```sql
-- MySQL: 계정 이름은 '사용자'@'접속 호스트' 꼴이다. '%'는 어느 호스트에서든 접속 가능
CREATE USER 'user1'@'%' IDENTIFIED BY '비밀번호';

-- PostgreSQL: 로그인할 수 있는 역할을 만든다(CREATE ROLE user1 LOGIN과 같다)
CREATE USER user1 WITH PASSWORD '비밀번호';
```

MySQL은 같은 사용자 이름이라도 접속 호스트가 다르면 다른 계정이다. `'app'@'10.0.%'`처럼 접속을 허용할 주소 범위를 계정에 함께 적어, 사내망에서만 접속하게 제한할 수 있다.

### 4.2 GRANT: 권한 주기

```sql
-- 특정 테이블에 SELECT 권한 부여
GRANT SELECT ON employees TO user1;

-- 여러 권한 동시 부여
GRANT SELECT, INSERT, UPDATE ON employees TO user1;

-- 모든 권한 부여
GRANT ALL PRIVILEGES ON employees TO user1;

-- 다른 사용자에게 권한을 재부여(위임)할 수 있는 옵션
GRANT SELECT ON employees TO user1 WITH GRANT OPTION;

-- 데이터베이스 전체에 대한 권한
GRANT SELECT ON DATABASE mydb TO user1;   -- (X) 실제로는 오류가 나는 문법이다. 아래 설명 참고
```

`ON employees`처럼 데이터베이스 이름 없이 쓰면 MySQL은 지금 사용 중인 데이터베이스의 테이블로 본다. 첫 GRANT만 실행한 뒤 user1의 권한을 확인했다.

```sql
SHOW GRANTS FOR user1;
```

```text
GRANT USAGE ON *.* TO `user1`@`%`
GRANT SELECT ON `d02`.`employees` TO `user1`@`%`
```

USAGE는 "접속만 할 수 있고 아무 권한이 없다"는 표시다. 이제 user1으로 접속해 읽기와 쓰기를 해 봤다.

```sql
-- user1으로 접속해서 실행
SELECT emp_id, name FROM employees;
INSERT INTO employees (emp_id, name) VALUES (3, '박지훈');
```

| emp_id | name |
|---|---|
| 1 | 김민준 |
| 2 | 이서연 |

```text
ERROR 1142 (42000): INSERT command denied to user 'user1'@'localhost' for table 'employees'
```

SELECT는 되고 INSERT는 막혔다. PostgreSQL에서는 같은 상황에서 `ERROR: permission denied for table employees`가 난다.

나머지 GRANT 세 개(여러 권한, 모든 권한, WITH GRANT OPTION)를 실행한 뒤의 권한은 다음과 같다.

```text
GRANT USAGE ON *.* TO `user1`@`%`
GRANT ALL PRIVILEGES ON `d02`.`employees` TO `user1`@`%` WITH GRANT OPTION
```

WITH GRANT OPTION은 받은 권한을 다른 계정에게 다시 줄 수 있는 권한이다. 받은 사람이 또 다른 사람에게 줄 수 있으므로, 권한이 어디까지 퍼졌는지 관리하기 어려워진다. 꼭 필요한 관리자 계정에만 준다.

마지막 줄 `GRANT SELECT ON DATABASE mydb TO user1`은 옛 글에 있던 문장인데, 실제로는 두 DBMS 모두에서 오류가 난다.

| DBMS | 결과 |
|---|---|
| MySQL 8.4 | ERROR 1064(문법 오류). MySQL에는 `ON DATABASE` 문법이 없다 |
| PostgreSQL 18 | `ERROR: invalid privilege type SELECT for database`. 데이터베이스에 줄 수 있는 권한은 접속(CONNECT), 생성(CREATE), 임시 테이블(TEMPORARY)뿐이다 |

데이터베이스 안의 모든 테이블을 읽게 하려면 다음처럼 쓴다. 두 형태 모두 실행해 확인했다.

```sql
-- MySQL: mydb의 모든 테이블에 SELECT
GRANT SELECT ON mydb.* TO user1;

-- PostgreSQL: 접속 권한, 스키마 사용 권한, 테이블 읽기 권한을 따로 준다
GRANT CONNECT ON DATABASE mydb TO user1;
GRANT USAGE ON SCHEMA public TO user1;
GRANT SELECT ON ALL TABLES IN SCHEMA public TO user1;
```

MySQL에서 권한을 주는 주요 범위는 서버 전체(`*.*`), 데이터베이스(`mydb.*`), 테이블(`mydb.employees`), 컬럼(`SELECT (name)`)의 네 단계다. 범위가 넓을수록 위험하므로 가장 좁은 범위로 준다.

### 4.3 REVOKE: 권한 거두기

```sql
-- 특정 권한 회수
REVOKE INSERT ON employees FROM user1;

-- 모든 권한 회수
REVOKE ALL PRIVILEGES ON employees FROM user1;
```

ALL PRIVILEGES를 받은 user1에게서 INSERT만 거두자, ALL PRIVILEGES가 풀려 남은 권한이 하나하나 나열되었다.

```text
GRANT USAGE ON *.* TO `user1`@`%`
GRANT SELECT, UPDATE, DELETE, CREATE, DROP, REFERENCES, INDEX, ALTER, CREATE VIEW, SHOW VIEW, TRIGGER ON `d02`.`employees` TO `user1`@`%` WITH GRANT OPTION
```

ALL PRIVILEGES가 실제로는 DROP, ALTER까지 포함한 큰 묶음이라는 것이 보인다. 이어서 REVOKE ALL PRIVILEGES를 실행한 결과는 다음과 같다.

```text
GRANT USAGE ON *.* TO `user1`@`%`
GRANT USAGE ON `d02`.`employees` TO `user1`@`%` WITH GRANT OPTION
```

권한은 사라졌지만 WITH GRANT OPTION이 남았다. MySQL에서 위임 권한은 `REVOKE GRANT OPTION ON employees FROM user1`로 따로 거둬야 한다. 이것까지 실행하자 `GRANT USAGE ON *.*` 한 줄만 남았다. 권한을 거둔 뒤에는 SHOW GRANTS로 결과를 꼭 확인한다.

### 4.4 역할(ROLE)

역할(ROLE)은 권한의 집합이다. 여러 사용자에게 동일한 권한 묶음을 일괄 부여·회수할 때 편리하다. 분석가가 열 명이면 열 명에게 같은 권한을 하나씩 주는 대신, 읽기 전용 역할 하나를 만들어 열 명에게 준다. 권한을 바꿀 때도 역할만 고치면 열 명에게 한꺼번에 적용된다.

![DBA가 역할에 권한을 묶어 주고 사용자에게 역할을 주는 흐름](/images/study-database/03-grant-role-light.png)
![DBA가 역할에 권한을 묶어 주고 사용자에게 역할을 주는 흐름](/images/study-database/03-grant-role-dark.png)

다음 예는 PostgreSQL 문법이다.

```sql
-- 역할 생성
CREATE ROLE read_only;

-- 역할에 권한 부여
GRANT SELECT ON ALL TABLES IN SCHEMA public TO read_only;

-- 사용자에게 역할 부여
GRANT read_only TO user1;
GRANT read_only TO user2;

-- 역할 회수
REVOKE read_only FROM user1;

-- 역할 삭제
DROP ROLE read_only;
```

`ON ALL TABLES IN SCHEMA public`은 PostgreSQL에만 있는 문법이라 MySQL에서는 ERROR 1064가 난다. MySQL에서는 역할에 권한을 줄 때 `GRANT SELECT ON mydb.* TO read_only`처럼 쓰고, 나머지 문장(CREATE ROLE, GRANT read_only TO ..., REVOKE, DROP ROLE)은 그대로 동작한다.

두 DBMS는 역할이 언제 효력을 내는지가 다르다. MySQL 8.4에서 read_only 역할을 받은 user2로 접속해 확인했다.

```sql
-- user2로 접속해서 실행
SELECT CURRENT_ROLE();                  -- 결과: NONE
SELECT COUNT(*) FROM d02.employees;     -- 결과: ERROR 1142 SELECT command denied
SET ROLE read_only;
SELECT CURRENT_ROLE();                  -- 결과: `read_only`@`%`
SELECT COUNT(*) FROM d02.employees;     -- 결과: 2
```

MySQL은 역할을 받아도 세션에서 켜지 않으면(활성화) 권한이 적용되지 않는다. `activate_all_roles_on_login`의 기본값이 OFF이기 때문이다. 접속할 때마다 SET ROLE을 실행하는 대신, 관리자가 `SET DEFAULT ROLE read_only TO user2`를 실행해 두면 다음 접속부터 역할이 자동으로 켜진다(실험으로 확인). "역할을 줬는데 권한이 없다"는 문의의 흔한 원인이다.

PostgreSQL은 역할을 받는 즉시 권한을 물려받아, 따로 켜지 않아도 SELECT가 됐다. 대신 PostgreSQL에는 다른 함정 두 가지가 있다.

1. `GRANT SELECT ON ALL TABLES IN SCHEMA public`은 실행한 시점에 있던 테이블에만 적용된다. 그 뒤에 만든 테이블은 `permission denied`가 났다. 앞으로 만들 테이블에도 적용하려면 `ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT ON TABLES TO read_only`를 함께 실행한다(실험으로 확인).
2. 권한을 받은 상태의 역할은 DROP ROLE로 바로 지울 수 없다. `ERROR: role "read_only" cannot be dropped because some objects depend on it`이 나온다. REVOKE로 권한을 모두 거두거나 `DROP OWNED BY read_only`로 정리한 뒤 지운다.

### 4.5 접근 제어 모델: DAC, MAC, RBAC

이 절에서는 "누가 누구에게 권한을 줄 수 있는가"를 정하는 세 가지 방식을 본다. 데이터베이스뿐 아니라 운영체제와 보안 전반에서 쓰는 말이다.

| 개념 | 설명 |
|------|------|
| 임의적 접근 제어(DAC) | 객체 소유자가 접근 권한을 부여한다. SQL의 GRANT/REVOKE가 이에 해당한다. |
| 강제적 접근 제어(MAC) | 시스템이 보안 등급에 따라 접근을 통제한다. 군사·정부 시스템에서 사용한다. |
| 역할 기반 접근 제어(RBAC) | 역할(ROLE)을 통해 권한을 관리한다. 대부분의 DBMS가 지원한다. |

- DAC(Discretionary Access Control, 임의적 접근 제어)는 집주인이 누구에게 열쇠를 복사해 줄지 마음대로 정하는 방식이다. 테이블을 만든 사람이 GRANT로 권한을 주고, WITH GRANT OPTION으로 받은 사람이 다시 남에게 줄 수도 있다. 유연하지만 권한이 어디까지 퍼졌는지 추적하기 어렵다.
- MAC(Mandatory Access Control, 강제적 접근 제어)는 문서마다 "대외비", "비밀" 같은 등급을 붙이고 사람마다 열람 등급을 정해, 시스템이 둘을 비교해서 허용하는 방식이다. 문서 소유자도 규칙을 바꿀 수 없다. 운영체제의 SELinux가 대표적인 예다.
- RBAC(Role-Based Access Control, 역할 기반 접근 제어)는 권한을 사람이 아니라 직무(역할)에 붙이고, 사람에게는 직무를 주는 방식이다. 4.4절의 ROLE이 이것이다. 사람이 부서를 옮기면 역할만 바꾸면 된다.

실제 DBMS는 하나만 쓰지 않는다. MySQL과 PostgreSQL은 GRANT(DAC)와 ROLE(RBAC)을 함께 쓰는 것이 보통이다.

### 4.6 실무: 최소 권한으로 계정을 나눈다

최소 권한 원칙(principle of least privilege)은 계정마다 일에 꼭 필요한 권한만 주는 것이다. 계정이 털리거나 실수로 잘못된 SQL을 실행해도 피해가 그 권한 안에서 멈춘다. 서비스 하나를 운영할 때 흔히 쓰는 계정 구성은 다음과 같다.

| 계정 | 하는 일 | 주는 권한(예) | 주지 않는 권한 |
|---|---|---|---|
| 애플리케이션 계정 | 요청 처리 | 자기 데이터베이스의 SELECT, INSERT, UPDATE, DELETE | DROP, ALTER, GRANT |
| 마이그레이션 계정 | 배포 때 테이블 구조 변경 | CREATE, ALTER, INDEX 등 DDL | 평소에는 쓰지 않도록 비밀번호를 따로 보관 |
| 읽기 전용 계정 | 분석, 조회 화면, 장애 조사 | SELECT(가능하면 레플리카에서) | 쓰기 권한 전부 |
| 관리자 계정 | 계정과 권한 관리 | 필요한 관리 권한 | 애플리케이션에서 이 계정을 쓰지 않는다 |

애플리케이션 계정에 DROP 권한이 없으면, 2.5절 실험 6처럼 TRUNCATE와 DROP을 실수로 실행해도 막힌다. SQL 인젝션 같은 공격으로 계정이 악용될 때도 피해 범위가 줄어든다. 보안 전반은 [23장 데이터베이스 보안](/study/database/23-db-security)에서 다룬다.

::: tip 핵심 정리
- SQL은 다루는 대상에 따라 DDL(구조), DML(데이터), DCL(권한), TCL(트랜잭션)으로 나눈다. TRUNCATE는 DDL이다.
- CREATE, ALTER, DROP, TRUNCATE로 테이블을 만들고 바꾸고 지우고 비운다. 운영 중인 큰 테이블의 ALTER는 테이블 복사와 메타데이터 락 때문에 따로 계획한다.
- DELETE는 행 단위로 지워 느리지만 트랜잭션 안에서 롤백되고 트리거가 실행된다. TRUNCATE는 빠르지만 MySQL에서는 롤백되지 않고 AUTO_INCREMENT를 초기화한다. PostgreSQL은 TRUNCATE와 DROP도 롤백된다.
- NOT NULL, UNIQUE, PK, FK, CHECK, DEFAULT 제약 조건으로 잘못된 데이터를 입구에서 막는다. NULL은 UNIQUE와 CHECK를 통과한다는 점을 기억한다.
- GRANT, REVOKE로 권한을 주고 거두고, ROLE로 권한 묶음을 관리한다. MySQL은 역할을 켜야 적용되고, 모든 계정은 최소 권한으로 만든다.
:::

## 다음 챕터

- 다음: [4장 SQL 기초: 데이터를 읽고, 넣고, 고치고, 지우기](/study/database/04-sql-basics)
