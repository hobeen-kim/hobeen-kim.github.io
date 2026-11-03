---
title: "데이터 모델링: 요구사항에서 테이블까지"
description: "수강 신청 시스템 하나를 요구사항 분석, 개념적 설계(ERD), 논리적 설계(테이블 변환), 물리적 설계(데이터 타입, 인덱스, 파티셔닝) 순서로 끝까지 설계하며 데이터 모델링을 익힌다."
date: 2026-04-14
tags: [데이터베이스, 모델링, ERD, 데이터타입, 정보처리기사]
prev: /study/database/10-normalization
next: /study/database/12-storage-structure
---

# 데이터 모델링: 요구사항에서 테이블까지

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 개념적, 논리적, 물리적 데이터 모델링은 각각 무엇을 하고 어떻게 다른가?
개념적 모델링은 업무에 필요한 대상(엔터티)과 그 관계를 DBMS와 상관없이 그리는 단계, 논리적 모델링은 이를 테이블·컬럼·키로 바꾸고 정규화하는 단계, 물리적 모델링은 특정 DBMS에 맞춰 데이터 타입·인덱스·파티셔닝까지 정해 실제 DDL을 만드는 단계다.

| 단계 | 정하는 것 | 결과물 | DBMS 의존 |
|---|---|---|---|
| 개념적 | 엔터티, 관계, 주요 속성 | 개념 ERD | 없음 |
| 논리적 | 테이블, 컬럼, 기본 키, 외래 키, 정규화 | 릴레이션 스키마 | 관계형이라는 것만 정한다 |
| 물리적 | 데이터 타입, NULL 허용, 인덱스, 파티션 | DDL 스크립트 | 특정 제품(MySQL, PostgreSQL 등) |

예를 들어 "교수가 강좌를 담당한다"는 개념 모델의 관계가, 논리 모델에서는 course 테이블의 외래 키 professor_id가 되고, 물리 모델에서는 `professor_id INT NOT NULL`과 인덱스가 된다. 단계를 나누면 업무 담당자와는 개념 모델로 이야기하고, DBMS를 바꿀 때는 물리 모델만 다시 만들면 된다. 자세한 설명은 1절.

면접 팁: 단계 이름을 외워 말하기보다, 예 하나가 단계마다 어떻게 구체화되는지 이어서 말하면 이해한 것이 드러난다.
:::

::: details Q2. (기본) N:M 관계는 테이블로 어떻게 구현하는가?
두 테이블 사이에 교차 테이블(연결 테이블)을 두고 양쪽의 기본 키를 외래 키로 가져와, N:M 하나를 1:N 두 개로 나눈다.

```sql
CREATE TABLE enrollment (
    student_id INT NOT NULL,
    course_id  INT NOT NULL,
    grade      CHAR(2),
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student (student_id),
    FOREIGN KEY (course_id)  REFERENCES course (course_id)
);
```

학생과 강좌는 서로 여러 개와 이어지는데, 한 칸에는 값을 하나만 넣어야 하므로(1NF) 어느 한쪽 테이블에 상대 키를 넣을 수 없다. 교차 테이블의 행 하나가 "학생 1001이 강좌 501을 수강한다" 같은 연결 하나다. 두 외래 키를 묶어 기본 키로 삼으면 같은 연결이 두 번 들어가지 않는다. 성적, 신청일처럼 관계 자체에 딸린 정보도 이 테이블에 둔다. 대리 키(enrollment_id)를 기본 키로 쓴다면 (student_id, course_id)에 UNIQUE 제약을 따로 건다. 자세한 설명은 4절.
:::

::: details Q3. (기본) 1:1과 1:N 관계에서 외래 키는 어느 테이블에 두는가?
1:N은 N 쪽(여러 개인 쪽) 테이블에 1 쪽의 기본 키를 외래 키로 둔다. 1:1은 어느 쪽에 둬도 되지만 외래 키에 UNIQUE 제약을 걸어야 하고, 보통 상대가 있어야만 존재하는 쪽에 둔다.

- 1:N 교수 : 강좌 → course 테이블에 professor_id를 둔다. 반대로 professor 테이블에 강좌 목록을 넣으면 한 칸에 여러 값이 들어가 1NF를 어긴다.
- 1:1 학생 : 학생증 → student_card 테이블에 student_id를 두고 UNIQUE를 건다. UNIQUE가 없으면 학생 한 명에 학생증이 여러 장 붙을 수 있어 사실상 1:N이 된다. 학생증은 학생 없이 존재할 수 없으므로 이쪽에 두면 외래 키가 NULL일 일이 없다.

관계가 필수인지 선택인지(선택성)는 외래 키의 NOT NULL로 나타낸다. 강좌에는 담당 교수가 반드시 있어야 하므로 `professor_id INT NOT NULL`이다. 자세한 설명은 3~4절.
:::

::: details Q4. (기본) 식별 관계와 비식별 관계의 차이는? 실무에서는 무엇을 더 많이 쓰는가?
식별 관계는 부모의 기본 키가 자식의 기본 키 일부가 되는 관계이고, 비식별 관계는 부모의 기본 키가 자식의 일반 컬럼(외래 키)으로만 들어가는 관계다.

| 구분 | 식별 관계 | 비식별 관계 |
|---|---|---|
| 부모 키의 자리 | 자식 기본 키의 일부 | 자식의 일반 컬럼 |
| 예 | enrollment의 기본 키 (student_id, course_id) | course의 professor_id |
| ERD 선 | 실선 | 점선 |

식별 관계는 자식의 자식으로 내려갈수록 기본 키 컬럼이 늘어난다. 출석 테이블은 기본 키가 (student_id, course_id, class_date)가 되고, 이를 참조하는 테이블은 더 길어진다. 부모 키가 바뀌면 자손 테이블이 모두 영향을 받는다. 그래서 실무에서는 자식에 대리 키를 기본 키로 두는 비식별 관계를 더 많이 쓰고, 업무상 유일해야 하는 조합에는 UNIQUE 제약을 건다. 다만 교차 테이블처럼 부모 없이는 의미가 없고 아래로 더 내려갈 자식이 없는 테이블은 식별 관계(복합 기본 키)도 흔히 쓴다. 자세한 설명은 4절.
:::

::: details Q5. (기본) 대리 키와 자연 키의 차이는? 기본 키로 무엇을 쓰는 게 좋은가?
자연 키는 이메일, ISBN, 사업자등록번호처럼 업무에서 원래 쓰는 의미 있는 값이고, 대리 키는 AUTO_INCREMENT 번호나 UUID처럼 행을 구별하려고만 만든 의미 없는 값이다.

| 구분 | 자연 키 | 대리 키 |
|---|---|---|
| 예 | 이메일, ISBN, 사업자등록번호 | 1, 2, 3 같은 일련번호, UUID |
| 장점 | 컬럼을 따로 만들 필요가 없고 뜻이 보인다 | 바뀌지 않고, 짧고, 형식이 일정하다 |
| 단점 | 바뀔 수 있고, 길거나 개인정보일 수 있다 | 그 자체로는 업무상 중복을 막지 못한다 |

자연 키는 생각보다 자주 바뀐다(이메일 변경, 번호 체계 개편). 기본 키 값이 바뀌면 그 값을 참조하는 모든 외래 키를 함께 고쳐야 한다. 그래서 실무에서는 기본 키로 대리 키를 쓰고, 자연 키에는 UNIQUE 제약을 걸어 중복을 막는 방식이 일반적이다. 대리 키를 AUTO_INCREMENT로 만들지 UUID로 만들지는 [13장](/study/database/13-index-structure)에서 비교한다. 자세한 설명은 4절.

면접 팁: "대리 키를 쓴다"에서 끝내지 말고 "자연 키에는 UNIQUE를 건다"까지 말해야 중복 데이터 문제를 이해한 답이 된다.
:::

::: details Q6. (기본) 돈을 FLOAT나 DOUBLE로 저장하면 안 되는 이유는?
FLOAT와 DOUBLE은 값을 2진 부동소수점으로 근사해 저장하므로 0.1 같은 10진 소수를 정확히 담지 못하고, 더하고 비교할 때 오차가 생긴다. 돈은 정확한 10진수를 저장하는 DECIMAL(NUMERIC)로 저장한다.

MySQL 8.4에서 0.1을 열 번 더한 결과다.

| FLOAT 합 | DOUBLE 합 | DECIMAL(10,2) 합 |
|---|---|---|
| 1.0000000149011612 | 0.9999999999999999 | 1.00 |

합이 1과 같은지 비교하면 FLOAT와 DOUBLE은 거짓(0)이 나온다. FLOAT는 유효 숫자가 7자리 정도라 12345678.91을 넣으면 12345679로 저장된다. DECIMAL(p, s)는 전체 p자리 중 소수점 아래 s자리를 정확히 저장한다. DECIMAL(12,2)의 최댓값은 9,999,999,999.99다. 원 단위만 다룬다면 BIGINT에 정수로 저장하는 방법도 있다. 자세한 설명은 5절.
:::

::: details Q7. (기본) CHAR와 VARCHAR의 차이는?
CHAR(n)은 길이가 n으로 고정된 문자열이라 짧은 값은 뒤를 공백으로 채워 저장하고, VARCHAR(n)은 최대 n까지 실제 길이만큼만 저장하는 가변 길이 문자열이다.

MySQL 8.4 기준으로 비교하면 다음과 같다.

| 구분 | CHAR(n) | VARCHAR(n) |
|---|---|---|
| 저장 | n자에 맞춰 오른쪽을 공백으로 채운다 | 실제 길이 + 길이 정보 1~2바이트 |
| n의 최대 | 255 | 65,535(행 전체 65,535바이트 한도를 함께 쓴다) |
| 끝 공백 | 꺼낼 때 지운다 | 넣은 그대로 둔다 |
| 알맞은 값 | 국가 코드('KR')처럼 길이가 늘 같은 값 | 이름, 이메일, 제목 |

'ab  '(뒤 공백 2칸)를 넣으면 CHAR(5)에서는 'ab'(2자)로, VARCHAR(5)에서는 'ab  '(4자)로 꺼내진다. n은 바이트가 아니라 글자 수라서 VARCHAR(5)에는 한글도 5자까지 들어간다. InnoDB에서 둘의 속도 차이는 크지 않으므로, 길이가 정말 고정인 값에만 CHAR를 쓴다. 자세한 설명은 5절.
:::

::: details Q8. (심화) MySQL의 DATETIME과 TIMESTAMP는 어떻게 다른가?
TIMESTAMP는 저장할 때 세션 시간대에서 UTC로 바꿔 저장하고 읽을 때 다시 세션 시간대로 바꿔 보여 주며 범위가 1970~2038년이다. DATETIME은 넣은 값을 시간대 변환 없이 그대로 저장하고 범위가 1000~9999년이다.

| 구분 | DATETIME | TIMESTAMP |
|---|---|---|
| 시간대 변환 | 없다(넣은 값 그대로) | 저장할 때 UTC로, 읽을 때 세션 시간대로 |
| 범위 | 1000-01-01 00:00:00 ~ 9999-12-31 23:59:59 | 1970-01-01 00:00:01 ~ 2038-01-19 03:14:07 (UTC) |
| 저장 크기 | 5바이트 + 소수 초 | 4바이트 + 소수 초 |

세션 시간대가 +09:00일 때 '2026-11-03 12:00:00'을 넣고 +00:00 세션에서 읽으면 DATETIME은 12:00:00, TIMESTAMP는 03:00:00으로 나온다. TIMESTAMP에는 2038-01-19 03:14:07(UTC)보다 늦은 값을 넣을 수 없다(2038년 문제). 그래서 먼 미래의 만료일이나 1970년 이전 날짜에는 DATETIME을 쓴다. PostgreSQL은 timestamp(변환 없음)와 timestamptz(UTC로 저장하고 세션 시간대로 보여 줌)로 나뉜다. 자세한 설명은 5절.

면접 팁: "TIMESTAMP는 시간대를 함께 저장한다"는 흔한 오해다. 시간대 정보를 저장하는 것이 아니라 UTC로 바꿔 저장할 뿐이다.
:::

::: info 학습 목표
- 데이터베이스 설계 4단계(요구사항 분석, 개념적·논리적·물리적 설계)에서 각각 무엇을 정하는지 설명할 수 있다.
- 요구사항에서 엔터티, 속성, 관계를 찾아 ERD로 그리고, 카디널리티와 선택성을 읽을 수 있다.
- 1:1, 1:N, N:M 관계를 테이블로 바꾸고, 식별 관계와 비식별 관계, 대리 키와 자연 키를 구분할 수 있다.
- CHAR와 VARCHAR, DECIMAL과 FLOAT, DATETIME과 TIMESTAMP 중에서 근거를 들어 데이터 타입을 고를 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [2장 관계형 모델](/study/database/02-relational-model)(키와 관계), [3장 DDL과 DCL](/study/database/03-ddl-dcl)(CREATE TABLE과 제약 조건), [10장 정규화](/study/database/10-normalization)
- 이 장에서 처음 나오는 말
  - 데이터 모델링: 업무에서 다룰 데이터를 찾아 저장 구조를 설계하는 과정.
  - 엔터티: 따로 관리할 대상(학생, 강좌 등). 나중에 테이블이 된다.
  - ERD: 엔터티와 관계를 그린 설계도(Entity Relationship Diagram).
  - 카디널리티와 선택성: 관계에서 상대가 최대 몇 개인지(1 또는 N), 반드시 있어야 하는지(필수 또는 선택).
  - 식별 관계: 부모의 기본 키가 자식의 기본 키 안에 들어가는 관계.
  - 대리 키: 행을 구별하려고만 만든 의미 없는 번호.
:::

집을 지을 때 벽돌부터 쌓지 않는다. 먼저 살 사람에게 방이 몇 개 필요한지 묻고(요구사항), 방 배치를 스케치하고(개념 설계), 치수를 적은 설계도를 그리고(논리 설계), 자재와 공법을 정한 시공 도면을 만든다(물리 설계). 데이터베이스 설계도 같은 순서를 밟는다. 다만 집과 달리 데이터베이스는 서비스가 운영되는 동안 계속 고쳐 쓰므로, 처음 설계에서 바꾸기 어려운 것(키, 관계, 타입)을 신중하게 정해야 한다. 이 장은 대학의 수강 신청 시스템 하나를 요구사항에서 CREATE TABLE까지 끝까지 설계한다.

## 1. 데이터베이스 설계 4단계

이 절에서는 설계 전체의 흐름을 먼저 본다. 단계마다 무엇을 정하고 무엇을 남기는지 알면, 뒤의 절에서 지금 어느 단계를 하고 있는지 길을 잃지 않는다.

데이터베이스를 설계하는 과정은 요구사항에서 실제 테이블까지 4단계를 거친다.

![데이터베이스 설계 4단계: 요구사항 분석, 개념적 설계, 논리적 설계, 물리적 설계와 단계별 산출물](/images/study-database/11-design-stages-light.png)
![데이터베이스 설계 4단계: 요구사항 분석, 개념적 설계, 논리적 설계, 물리적 설계와 단계별 산출물](/images/study-database/11-design-stages-dark.png)

| 단계 | 산출물 | 도구/표기법 |
|------|--------|------------|
| 요구사항 분석 | 요구사항 명세서 | 인터뷰, 설문, 문서 분석 |
| 개념적 설계 | ERD | Chen 표기, IE 표기 |
| 논리적 설계 | 릴레이션 스키마 | 정규화 |
| 물리적 설계 | DDL 스크립트 | DBMS 종속적 최적화 |

단계마다 하는 일을 한 줄씩 보면 다음과 같다.

1. 요구사항 분석: 업무 담당자에게 무엇을 저장하고 어떻게 쓰는지 묻고, 말로 된 요구를 정리한다.
2. 개념적 설계: 무엇(엔터티)이 있고 서로 어떻게 이어지는지(관계)를 그림(ERD)으로 그린다. 아직 테이블이나 DBMS는 생각하지 않는다.
3. 논리적 설계: 그림을 테이블, 컬럼, 기본 키, 외래 키로 바꾸고 정규화한다. 관계형 데이터베이스를 쓴다는 것까지만 정한다. 릴레이션 스키마는 테이블 이름과 컬럼 목록, 키를 적은 것이다.
4. 물리적 설계: 실제로 쓸 DBMS(MySQL, PostgreSQL 등)에 맞춰 데이터 타입, 인덱스, 파티셔닝을 정하고 DDL(Data Definition Language, CREATE TABLE 같은 구조 정의 SQL)을 만든다.

### 개념, 논리, 물리 모델은 무엇이 다른가

세 단계의 결과물을 각각 개념 모델, 논리 모델, 물리 모델이라 한다. 같은 "교수가 강좌를 담당한다"는 사실이 단계마다 어떻게 구체화되는지 그림으로 보자.

![같은 교수-강좌 관계가 개념 모델에서는 이름과 관계만, 논리 모델에서는 컬럼과 키, 물리 모델에서는 MySQL 타입과 인덱스까지 그려진다](/images/study-database/11-model-levels-light.png)
![같은 교수-강좌 관계가 개념 모델에서는 이름과 관계만, 논리 모델에서는 컬럼과 키, 물리 모델에서는 MySQL 타입과 인덱스까지 그려진다](/images/study-database/11-model-levels-dark.png)

| 구분 | 개념 모델 | 논리 모델 | 물리 모델 |
|---|---|---|---|
| 정하는 것 | 엔터티, 관계, 주요 속성 | 테이블, 컬럼, 기본 키, 외래 키, 정규화 | 데이터 타입, NULL 허용, 인덱스, 파티션 |
| 함께 보는 사람 | 업무 담당자, 기획자 | 개발자, 설계자 | 개발자, DBA |
| DBMS 의존 | 없음 | 관계형이라는 것만 | 특정 제품과 버전(예: MySQL 8.4) |
| 이 장의 예 | 교수가 강좌를 담당한다 | course.professor_id가 professor를 가리킨다 | professor_id INT NOT NULL, 인덱스 |

단계를 나누는 이유는 이야기할 상대와 바뀌는 이유가 다르기 때문이다. 업무 담당자와 규칙을 맞출 때 VARCHAR(50) 같은 말을 꺼낼 필요가 없다. 반대로 MySQL에서 PostgreSQL로 옮겨도 개념 모델과 논리 모델은 그대로 두고 물리 모델만 다시 만들면 된다. 실무에서는 ERD 도구 하나에서 개념, 논리, 물리 단계를 이어서 작업하는 경우가 많다.

## 2. 1단계 요구사항 분석: 무엇을 저장할지 묻는다

이 절에서는 설계의 재료인 요구사항을 모은다. 요구사항 문장 하나하나가 뒤에서 엔터티, 관계, 제약 조건이 되므로, 애매한 부분을 이 단계에서 질문으로 확정해 둔다.

### 1단계: 요구사항 분석

시스템에서 다루어야 할 데이터와 처리 방식을 파악한다.

- 어떤 데이터를 저장해야 하는가?
- 데이터 간에 어떤 관계가 있는가?
- 어떤 조회와 처리가 자주 발생하는가?

이 단계에서 엔터티 후보, 속성 후보, 관계 후보를 도출한다.

### 이 장의 예: 수강 신청 시스템

학교 담당자와 이야기해 다음 요구사항을 정리했다고 하자.

1. 학생은 학생 번호, 이름, 전공, 생년월일로 관리한다.
2. 교수는 교수 번호, 이름, 소속 학과로 관리한다.
3. 강좌는 강좌 번호, 강좌명, 학점이 있고, 교수 한 명이 담당한다. 교수는 여러 강좌를 맡을 수 있고, 이번 학기에 맡은 강좌가 없는 교수도 있다.
4. 학생은 여러 강좌를 수강 신청할 수 있고, 한 강좌에는 여러 학생이 신청한다. 신청한 날짜와 학기말 성적을 기록한다.
5. 학생에게는 학생증이 최대 한 장 발급된다. 학생증에는 발급일을 적는다.
6. 자주 하는 조회는 학생별 수강 목록, 강좌별 수강생 명단, 교수별 담당 강좌다.

### 규칙을 확인하는 질문

요구사항 문장만으로는 정해지지 않는 규칙이 있다. 설계자는 이런 부분을 질문으로 확정한다. 10장에서 본 것처럼 함수 종속과 키는 데이터가 아니라 업무 규칙에서 나오기 때문이다.

| 질문 | 학교의 답 | 설계에 주는 영향 |
|---|---|---|
| 강좌 하나를 여러 교수가 함께 맡을 수 있는가? | 아니다, 한 명이다 | 교수 : 강좌 = 1 : N |
| 맡은 강좌가 없는 교수가 있는가? | 있다 | 교수 쪽에서 강좌는 없어도 된다(선택) |
| 같은 강좌를 두 번 신청할 수 있는가? | 없다 | (학생, 강좌) 조합이 유일하다 → 기본 키 |
| 성적은 언제 들어오는가? | 학기말 | 신청할 때는 성적이 비어 있다 → grade는 NULL 허용 |
| 학생증을 두 장 이상 받을 수 있는가? | 없다 | 학생 : 학생증 = 1 : 1 |

질문을 건너뛰고 짐작으로 설계하면, 운영 중에 "한 강좌를 두 교수가 함께 맡는 경우가 있다"는 사실을 알게 됐을 때 테이블 구조를 바꿔야 한다. 구조 변경은 데이터가 쌓일수록 비싸진다.

::: tip 실제 수강 신청에는 학기가 있다
같은 과목이 학기마다 다시 열리므로, 실제 시스템은 "과목"과 "개설 강좌(과목 + 학기 + 분반)"를 따로 둔다. 이 장은 설계 흐름을 보여 주려고 학기를 뺐다.
:::

## 3. 2단계 개념적 설계: 엔터티, 속성, 관계

이 절에서는 요구사항에서 엔터티, 속성, 관계를 뽑아 ERD로 그린다. ERD를 읽는 기호(카디널리티와 선택성)도 여기서 익힌다.

### 핵심 개념

- <strong>엔터티(Entity)</strong>: 독립적으로 존재하는 사물이나 개념. 테이블의 원형. 예: 학생, 강좌, 교수
- <strong>속성(Attribute)</strong>: 엔터티의 특성. 컬럼의 원형. 예: 학생의 학번, 이름, 학과
- <strong>관계(Relationship)</strong>: 엔터티 간의 연관. 예: 학생이 강좌를 수강한다

엔터티가 틀이라면, 그 틀에 맞춰 실제로 존재하는 하나하나를 인스턴스라 한다. 학생 엔터티의 인스턴스는 김민준, 이서연 같은 학생 한 명 한 명이다. 테이블로 바꾸면 엔터티는 테이블, 인스턴스는 행(row), 속성은 컬럼(열)이 된다.

### 엔터티 도출 기준

요구사항 문서에서 명사를 추출하면 엔터티 후보가 된다. 이 중 독립적으로 관리할 필요가 있는 것이 엔터티이다.

```
요구사항: "학생은 여러 강좌를 수강할 수 있고, 각 강좌는 교수 한 명이 담당한다."

엔터티 후보: 학생, 강좌, 교수
관계 후보: 수강(학생-강좌), 담당(교수-강좌)
```

명사는 엔터티 후보, 동사는 관계 후보다. 후보가 엔터티인지는 다음 기준으로 거른다.

1. 업무에 필요한 정보인가?
2. 인스턴스가 여럿인가? (학교가 하나뿐인 시스템에서 "학교"는 엔터티로 둘 필요가 없다)
3. 스스로 설명할 속성을 둘 이상 가지는가?
4. 인스턴스 하나하나를 구별할 수 있는가(식별자가 있는가)?

2절의 요구사항에서 나온 명사를 걸러 보면 다음과 같다.

| 요구사항의 명사 | 판단 | 이유 |
|---|---|---|
| 학생, 교수, 강좌 | 엔터티 | 여럿이고, 번호와 이름 같은 속성을 가진다 |
| 학생증 | 엔터티 | 발급일을 가지며 학생과 따로 관리한다 |
| 학생 번호, 이름, 학점 | 속성 | 다른 대상을 설명하는 값 하나다 |
| 성적, 신청일 | 관계의 속성 | 학생 혼자도, 강좌 혼자도 아닌 "수강"에 딸린 값이다 |
| 학과 | 속성 | 이 시스템은 학과의 다른 정보를 관리하지 않아 이름만 적는다. 학과 사무실까지 관리하면 엔터티가 된다(10장) |

### 속성의 종류

속성은 생김새에 따라 몇 가지로 나뉜다. 종류에 따라 테이블로 옮기는 방법이 다르다.

| 종류 | 뜻 | 예 | 테이블에서 |
|---|---|---|---|
| 단일 속성 | 더 나눌 필요가 없는 값 | 이름, 학점 | 컬럼 하나 |
| 복합 속성 | 여러 값으로 나눌 수 있는 값 | 주소(시, 구, 도로명) | 쓰임새에 따라 컬럼 하나 또는 여럿 |
| 다중값 속성 | 값이 여러 개일 수 있는 속성 | 학생의 연락처 여러 개 | 별도 테이블(10장의 1NF) |
| 유도 속성 | 다른 속성에서 계산되는 값 | 생년월일에서 계산한 나이 | 보통 저장하지 않는다(저장하면 10장의 반정규화) |

### 기수성(Cardinality)

엔터티 간 관계에서 몇 개의 인스턴스가 대응되는지를 나타낸다. 카디널리티라고도 부르며, 이 장에서는 카디널리티로 쓴다.

| 기수성 | 설명 | 예시 | 이 장의 예 |
|--------|------|------|------|
| 1:1 | 한 인스턴스가 정확히 하나에 대응 | 직원 : 사원증 | 학생 : 학생증 |
| 1:N | 한 인스턴스가 여러 개에 대응 | 부서 : 직원 | 교수 : 강좌 |
| N:M | 양쪽 모두 여러 개에 대응 | 학생 : 강좌 | 학생 : 강좌 |

::: warning 카디널리티는 세 가지 뜻으로 쓰인다
여기서 카디널리티는 "관계에서 상대가 최대 몇 개인가"다. 2장에서는 릴레이션의 행 수를, 16장에서는 인덱스 컬럼의 서로 다른 값 개수를 같은 말로 부른다. 어느 뜻인지 앞뒤를 보고 판단한다.
:::

### 선택성: 상대가 반드시 있어야 하는가

카디널리티가 "최대 몇 개"라면, 선택성(참여도, Optionality)은 "최소 몇 개", 즉 상대가 반드시 있어야 하는지를 나타낸다.

| 구분 | 뜻 | 이 장의 예 | 테이블에서 |
|---|---|---|---|
| 필수(최소 1) | 상대가 반드시 있다 | 강좌에는 담당 교수가 반드시 있다 | 외래 키를 NOT NULL로 둔다 |
| 선택(최소 0) | 상대가 없어도 된다 | 교수는 맡은 강좌가 없어도 된다 | 따로 막지 않는다 |

교수 : 강좌 관계를 완전하게 말하면 "강좌 하나에는 교수가 정확히 한 명(최소 1, 최대 1), 교수 한 명에게는 강좌가 0개 이상(최소 0, 최대 N)"이다. "교수는 강좌를 반드시 하나 이상 맡는다"처럼 N 쪽의 최소가 1인 규칙은 외래 키 제약만으로 막을 수 없어, 애플리케이션 코드나 트리거로 지킨다.

### ERD 표기법

<strong>Chen 표기</strong>: 엔터티는 사각형, 속성은 타원, 관계는 마름모로 표현한다. 학술적 문서에서 많이 사용한다.

<strong>IE(Information Engineering) 표기</strong>: 실무에서 주로 사용하는 표기법으로, Crow's Foot 기호로 관계의 기수성(Cardinality)을 표현한다. Crow's Foot은 "까마귀 발"이라는 뜻으로, 여러 개를 나타내는 기호가 세 갈래로 벌어진 발 모양이라 붙은 이름이다.

IE 표기는 관계선의 양 끝에 기호를 둘씩 붙인다. 엔터티에 가까운 기호가 최대(세로줄 = 1, 까마귀 발 = 여러 개), 먼 기호가 최소(세로줄 = 1, 동그라미 = 0)다.

![IE 표기 읽는 법: 교수 쪽 기호는 강좌 하나의 교수 수, 강좌 쪽 기호는 교수 한 명의 강좌 수를 나타내며, 아래에 기호 네 가지가 있다](/images/study-database/11-crows-foot-light.png)
![IE 표기 읽는 법: 교수 쪽 기호는 강좌 하나의 교수 수, 강좌 쪽 기호는 교수 한 명의 강좌 수를 나타내며, 아래에 기호 네 가지가 있다](/images/study-database/11-crows-foot-dark.png)

헷갈리기 쉬운 점은 기호를 읽는 방향이다. 강좌 쪽 끝의 기호(o<)는 "교수 한 명에 강좌가 몇 개인가"를 말하고, 교수 쪽 끝의 기호(||)는 "강좌 하나에 교수가 몇 명인가"를 말한다. 기호는 자기가 붙은 쪽 엔터티의 개수를 나타낸다고 기억하면 된다. 2장에서 본 Mermaid의 `||--o{` 표기도 같은 규칙이다.

### ERD 예시: 학교 수강 시스템

다음은 학교 수강 시스템의 ERD이다.

![학교 수강 시스템 ERD: PROFESSOR, COURSE, STUDENT, ENROLLMENT 네 엔터티와 담당, 포함, 수강신청 관계](/images/study-database/11-erd-school-light.png)
![학교 수강 시스템 ERD: PROFESSOR, COURSE, STUDENT, ENROLLMENT 네 엔터티와 담당, 포함, 수강신청 관계](/images/study-database/11-erd-school-dark.png)

그림을 문장으로 읽으면 다음과 같다.

- 교수 한 명은 강좌를 0개 이상 담당하고, 강좌 하나는 교수 정확히 한 명이 담당한다.
- 강좌 하나에는 수강 신청이 0건 이상 들어온다.
- 학생 한 명은 수강 신청을 0건 이상 한다.

학생과 강좌는 N:M 관계인데, 그림에서는 ENROLLMENT(수강)를 사이에 둔 1:N 두 개로 그렸다. 이렇게 바꾸는 이유는 4절에서 본다. 각 엔터티 칸의 PK, FK는 기본 키와 외래 키 표시다. 교수와 강좌 사이는 점선이고 나머지는 실선인데, 이 차이(비식별 관계와 식별 관계)도 4절에서 다룬다.

## 4. 3단계 논리적 설계: ERD를 테이블로 바꾸기

개념적 설계에서 만든 ERD를 실제 테이블 구조(릴레이션 스키마)로 변환한다. 이 절에서는 관계 종류별 변환 규칙을 익히고, 키를 어떻게 잡을지(식별 관계, 대리 키) 정한 뒤 정규화로 마무리한다.

### 변환 규칙 한눈에

| ERD의 요소 | 테이블에서 |
|---|---|
| 엔터티 | 테이블 |
| 속성 | 컬럼 |
| 식별자 | 기본 키 |
| 1:N 관계 | N 쪽 테이블에 외래 키 |
| 1:1 관계 | 한쪽 테이블에 외래 키 + UNIQUE |
| N:M 관계 | 교차 테이블(외래 키 두 개) |
| 다중값 속성 | 별도 테이블 |

![관계를 테이블로 바꾸는 규칙: 1:N은 N 쪽에 외래 키, 1:1은 외래 키와 UNIQUE, N:M은 교차 테이블](/images/study-database/11-relationship-mapping-light.png)
![관계를 테이블로 바꾸는 규칙: 1:N은 N 쪽에 외래 키, 1:1은 외래 키와 UNIQUE, N:M은 교차 테이블](/images/study-database/11-relationship-mapping-dark.png)

가장 흔한 1:N부터 보고, 1:N에 제약을 더한 1:1, 1:N 두 개로 바꾸는 N:M 순서로 간다. 이 절의 SQL은 MySQL 8.4에서 실행했다.

### 1:N 관계 변환

N 쪽 엔터티에 1 쪽의 기본 키를 외래 키로 추가한다.

왜 N 쪽인가? 부서 하나에는 직원이 여럿이다. 부서 테이블에 직원 번호를 넣으려면 한 칸에 여러 값을 넣어야 해서 1NF를 어긴다. 반대로 직원 한 명의 부서는 하나뿐이라 직원 테이블의 칸에는 값이 하나만 들어간다.

```sql
-- 부서(1) : 직원(N)
-- EMPLOYEE(N) 쪽에 DEPT_ID 외래키 추가
CREATE TABLE department (dept_id INT PRIMARY KEY, dept_name VARCHAR(50));

CREATE TABLE employee (
    emp_id  INT PRIMARY KEY,
    emp_name VARCHAR(50),
    dept_id INT,
    FOREIGN KEY (dept_id) REFERENCES department(dept_id)
);
```

`FOREIGN KEY (dept_id) REFERENCES department(dept_id)`는 "직원의 dept_id는 department 테이블에 실제로 있는 dept_id여야 한다"는 제약이다. 부서 10(개발팀)만 있을 때 없는 부서 99를 넣으면 거부된다.

```sql
INSERT INTO department VALUES (10, '개발팀');
INSERT INTO employee VALUES (3, '박지호', 99);
```

```
ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (...)
```

MySQL(InnoDB)은 외래 키 컬럼에 인덱스가 없으면 자동으로 만든다. 위 테이블의 `SHOW CREATE TABLE` 결과에는 `KEY dept_id (dept_id)`가 생겨 있다. PostgreSQL은 외래 키 인덱스를 자동으로 만들지 않으므로, 부모 테이블 기준으로 자주 조회하거나 부모 행을 지울 일이 있으면 직접 만든다.

수강 신청 예에서는 교수(1) : 강좌(N)이므로 course 테이블에 professor_id를 둔다. 강좌에는 교수가 반드시 있으므로(필수) `professor_id INT NOT NULL`로 정의한다. 완성된 DDL은 5절 끝에 있다.

### 1:1 관계 변환

두 엔터티 중 어느 한쪽에 상대방의 기본 키를 외래 키로 추가한다. 주로 접근 빈도가 낮은 쪽에 외래 키를 둔다.

아래 코드는 사원증 테이블을 참조하므로, 사원증 테이블이 먼저 있어야 한다. 없으면 `ERROR 1824 (HY000): Failed to open the referenced table`이 난다.

```sql
-- 참조할 사원증 테이블을 먼저 만든다
CREATE TABLE id_card (card_id INT PRIMARY KEY, issued_at DATE);
```

```sql
-- 직원(1) : 사원증(1)
-- EMPLOYEE 테이블에 ID_CARD_ID 외래키 추가 (또는 반대 방향)
CREATE TABLE employee (
    emp_id     INT PRIMARY KEY,
    emp_name   VARCHAR(50),
    id_card_id INT UNIQUE,  -- 1:1이므로 UNIQUE 제약 추가
    FOREIGN KEY (id_card_id) REFERENCES id_card(card_id)
);
```

1:1을 만드는 것은 UNIQUE다. 외래 키만 있으면 직원 여러 명이 같은 사원증을 가리킬 수 있어 1:N이 된다. 사원증 9001을 두 직원에게 연결해 보면 두 번째가 거부된다.

```sql
INSERT INTO id_card VALUES (9001, '2026-03-02');
INSERT INTO employee VALUES (1, '김민준', 9001);
INSERT INTO employee VALUES (2, '이서연', 9001);
```

```
ERROR 1062 (23000): Duplicate entry '9001' for key 'employee.id_card_id'
```

사원증이 없는 직원은 id_card_id를 NULL로 둔다. UNIQUE 컬럼에도 NULL은 여러 개 들어갈 수 있어서, 사원증 없는 직원이 몇 명이든 문제없다.

외래 키를 어느 쪽에 둘지는 이렇게 정한다. 위 코드는 직원 쪽에 뒀지만, 주석대로 반대 방향도 된다. 보통은 상대가 있어야만 존재하는 쪽에 둔다. 사원증은 직원 없이 존재할 수 없지만, 직원은 사원증 없이도 존재한다. 사원증 쪽에 외래 키를 두면 그 외래 키를 NOT NULL로 만들 수 있어 NULL이 생기지 않는다. 이런 부가 정보 테이블은 대개 덜 자주 읽으므로 "접근 빈도가 낮은 쪽"이라는 기준과 보통 같은 결론이 난다.

수강 신청 예의 학생 : 학생증이 그런 경우다. 학생증 쪽에 외래 키를 두고 UNIQUE를 건다.

```sql
CREATE TABLE student_card (
    card_id    INT  NOT NULL,
    student_id INT  NOT NULL,
    issued_at  DATE NOT NULL,
    PRIMARY KEY (card_id),
    UNIQUE KEY uq_student_card_student (student_id),  -- 학생 한 명에 학생증 한 장
    FOREIGN KEY (student_id) REFERENCES student (student_id)
);
```

학생 1001에게 두 번째 학생증(9002)을 발급하려 하면 `ERROR 1062 (23000): Duplicate entry '1001' for key 'student_card.uq_student_card_student'`로 거부된다.

::: tip 1:1이면 한 테이블로 합치면 되지 않을까
합쳐도 된다. 그래도 나누는 이유가 있다. 일부 행에만 있는 정보(학생증이 없는 학생)라 합치면 NULL이 많아지는 경우, 크고 드물게 읽는 컬럼을 떼어 자주 읽는 테이블을 가볍게 하려는 경우, 민감한 정보만 따로 권한을 주려는 경우다.
:::

### N:M 관계 변환

N:M 관계는 직접 표현할 수 없으므로, 별도의 <strong>교차 테이블(Junction Table)</strong>을 생성한다. 교차 테이블의 기본 키는 두 엔터티의 기본 키를 합성한 복합 키이다. 교차 테이블은 연결 테이블, 매핑 테이블이라고도 부른다.

직접 표현할 수 없는 이유는 1:N과 같다. 학생 테이블에 강좌 목록을 넣어도, 강좌 테이블에 학생 목록을 넣어도 한 칸에 여러 값이 들어간다. 그래서 "누가 무엇을 듣는다"는 연결 자체를 행으로 만드는 테이블을 따로 둔다.

```sql
-- 학생(N) : 강좌(M) → 수강(교차 테이블)
CREATE TABLE student (student_id INT PRIMARY KEY, name VARCHAR(50));
CREATE TABLE course  (course_id  INT PRIMARY KEY, course_name VARCHAR(100));

CREATE TABLE enrollment (
    student_id INT,
    course_id  INT,
    grade      CHAR(2),
    enrolled_at DATE,
    PRIMARY KEY (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student(student_id),
    FOREIGN KEY (course_id)  REFERENCES course(course_id)
);
```

데이터를 넣어 확인한다. 학생 셋, 강좌 둘, 수강 신청 세 건이다.

```sql
INSERT INTO student VALUES (1001, '김민준'), (1002, '이서연'), (1003, '박지호');
INSERT INTO course VALUES (501, '데이터베이스'), (502, '알고리즘');
INSERT INTO enrollment VALUES
  (1001, 501, 'A+', '2026-03-02'),
  (1001, 502, 'B0', '2026-03-02'),
  (1002, 501, 'A0', '2026-03-03');

SELECT s.name, c.course_name, e.grade
FROM enrollment e
JOIN student s ON s.student_id = e.student_id
JOIN course  c ON c.course_id  = e.course_id
ORDER BY s.student_id, c.course_id;
```

| name | course_name | grade |
|---|---|---|
| 김민준 | 데이터베이스 | A+ |
| 김민준 | 알고리즘 | B0 |
| 이서연 | 데이터베이스 | A0 |

김민준은 두 강좌를, 데이터베이스 강좌는 두 학생을 가진다. 양쪽 모두 여러 개인 관계가 교차 테이블의 행으로 표현됐다. 강좌별 수강생 수를 세면 다음과 같다.

```sql
SELECT c.course_name, COUNT(e.student_id) AS students
FROM course c LEFT JOIN enrollment e ON e.course_id = c.course_id
GROUP BY c.course_id, c.course_name
ORDER BY c.course_id;
```

| course_name | students |
|---|---|
| 데이터베이스 | 2 |
| 알고리즘 | 1 |

복합 기본 키 (student_id, course_id)는 "같은 강좌를 두 번 신청할 수 없다"는 규칙을 지킨다. 김민준이 데이터베이스를 다시 신청하면 `ERROR 1062 (23000): Duplicate entry '1001-501' for key 'enrollment.PRIMARY'`로 거부된다. 성적(grade)과 신청일(enrolled_at)처럼 학생에도 강좌에도 속하지 않고 "수강"이라는 관계에 딸린 속성은 교차 테이블에 둔다.

### 식별 관계와 비식별 관계

외래 키를 자식 테이블의 어디에 두느냐에 따라 관계를 두 가지로 나눈다.

- 식별 관계(Identifying Relationship): 부모의 기본 키가 자식의 기본 키 일부가 된다. 부모 없이는 자식을 식별할 수 없다. 수강(enrollment)의 기본 키 (student_id, course_id)가 그렇다. ERD에서는 실선으로 그린다.
- 비식별 관계(Non-Identifying Relationship): 부모의 기본 키가 자식의 일반 컬럼(외래 키)으로만 들어간다. 자식은 자기 기본 키로 스스로 식별된다. 강좌(course)의 professor_id가 그렇다. ERD에서는 점선으로 그린다.

식별 관계를 아래로 이어 가면 무슨 일이 생기는지 보자. 수강마다 수업일별 출석을 기록하는 출석(attendance) 테이블을 더한다.

![식별 관계는 내려갈수록 기본 키 컬럼이 1개, 2개, 3개로 늘고, 비식별 관계는 기본 키가 늘 한 컬럼이며 업무상 중복은 UNIQUE로 막는다](/images/study-database/11-identifying-light.png)
![식별 관계는 내려갈수록 기본 키 컬럼이 1개, 2개, 3개로 늘고, 비식별 관계는 기본 키가 늘 한 컬럼이며 업무상 중복은 UNIQUE로 막는다](/images/study-database/11-identifying-dark.png)

식별 관계로 만들면 출석의 기본 키에 수강의 기본 키가 통째로 들어간다.

```sql
-- 식별 관계: 출석의 기본 키 = 수강의 기본 키 + 수업일
CREATE TABLE attendance (
    student_id INT         NOT NULL,
    course_id  INT         NOT NULL,
    class_date DATE        NOT NULL,
    status     VARCHAR(10) NOT NULL,
    PRIMARY KEY (student_id, course_id, class_date),
    FOREIGN KEY (student_id, course_id) REFERENCES enrollment (student_id, course_id)
);
```

여러 컬럼으로 된 외래 키는 그 조합이 부모에 있어야 한다. 수강 신청을 하지 않은 학생 1003의 출석을 넣으면 `ERROR 1452`로 거부된다. 출석을 참조하는 테이블이 또 생기면 기본 키는 네 컬럼이 된다.

비식별 관계로 만들면 자식마다 대리 키(일련번호)를 기본 키로 두고, 부모 키는 일반 외래 키로 둔다. 업무상 유일해야 하는 조합(같은 강좌 중복 신청 금지)은 UNIQUE로 지킨다.

```sql
-- 비식별 관계: 대리 키 + UNIQUE
CREATE TABLE enrollment (
    enrollment_id BIGINT  NOT NULL AUTO_INCREMENT,
    student_id    INT     NOT NULL,
    course_id     INT     NOT NULL,
    grade         CHAR(2) NULL,
    enrolled_at   DATE    NOT NULL,
    PRIMARY KEY (enrollment_id),
    UNIQUE KEY uq_enrollment (student_id, course_id),
    FOREIGN KEY (student_id) REFERENCES student (student_id),
    FOREIGN KEY (course_id)  REFERENCES course (course_id)
);
```

`AUTO_INCREMENT`는 행을 넣을 때 번호를 1, 2, 3처럼 자동으로 매기는 MySQL 문법이다(PostgreSQL은 `GENERATED ALWAYS AS IDENTITY`). 두 건을 넣으면 enrollment_id가 1, 2로 매겨지고, 같은 (1001, 501)을 다시 넣으면 `ERROR 1062 (23000): Duplicate entry '1001-501' for key 'enrollment.uq_enrollment'`로 거부된다. 기본 키가 바뀌어도 중복을 막는 규칙은 그대로 지켜진다.

| 구분 | 식별 관계 | 비식별 관계 |
|---|---|---|
| 장점 | 부모 없이는 자식이 없다는 규칙이 키에 드러난다. 부모 키로 자식을 바로 찾는다 | 자식의 키가 짧고 일정하다. 부모 쪽 구조가 바뀌어도 자식 키는 그대로다 |
| 단점 | 내려갈수록 키가 길어진다. 부모 키 변경이 자손 전체로 번진다 | 업무상 유일성을 UNIQUE로 따로 지켜야 한다. 손자 테이블에서 부모 기준으로 찾으려면 JOIN이 하나 더 필요할 수 있다 |

실무에서는 비식별 관계와 대리 키를 기본으로 쓰는 팀이 많다. JPA 같은 ORM(객체와 테이블을 이어 주는 도구)에서 복합 키는 별도 키 클래스를 만들어야 해서 번거롭다는 이유도 있다. 다만 수강처럼 부모 둘을 잇기만 하고 더 내려갈 자식이 없는 교차 테이블은 복합 기본 키(식별 관계)로 두는 경우도 흔하다. 이 장의 최종 설계는 원래 코드대로 수강을 식별 관계로 둔다.

### 대리 키와 자연 키

기본 키로 무엇을 쓸지도 논리 설계에서 정한다. 후보는 두 종류다.

- 자연 키(Natural Key): 업무에서 원래 쓰는 의미 있는 값. 이메일, ISBN, 사업자등록번호 같은 것이다.
- 대리 키(Surrogate Key): 행을 구별하려고만 만든 의미 없는 값. AUTO_INCREMENT 번호나 UUID 같은 것이다. 인조 키라고도 한다.

| 구분 | 자연 키 | 대리 키 |
|---|---|---|
| 예 | 이메일, ISBN, 사업자등록번호 | 1, 2, 3 같은 일련번호, UUID |
| 장점 | 컬럼을 따로 만들 필요가 없고 뜻이 보인다 | 바뀌지 않고, 짧고, 형식이 일정하다 |
| 단점 | 바뀔 수 있고, 길거나 개인정보일 수 있다 | 그 자체로는 업무상 중복을 막지 못한다 |

자연 키의 문제는 생각보다 자주 바뀐다는 것이다. 회원은 이메일을 바꾸고, 기관은 번호 체계를 개편한다. 기본 키가 바뀌면 그 값을 외래 키로 가진 모든 행을 함께 고쳐야 한다. 주민등록번호는 법령에 근거가 있을 때만 처리할 수 있는 개인정보라(개인정보 보호법) 키로 쓰기 어렵다.

대리 키의 문제는 의미가 없다는 것이다. 이메일이 같은 회원이 두 번 가입해도 번호만 다르면 기본 키는 막지 못한다. 그래서 실무에서는 다음처럼 둘을 함께 쓴다.

1. 기본 키는 대리 키로 한다(예: `BIGINT AUTO_INCREMENT`).
2. 업무상 유일해야 하는 자연 키에는 UNIQUE 제약을 건다(예: `email VARCHAR(255) NOT NULL UNIQUE`).

이 장의 student_id, course_id는 학교 시스템이 매기는 번호라 대리 키에 가깝다. 대리 키를 순서대로 증가하는 정수로 할지 UUID로 할지는 인덱스 구조와 관련이 있어 [13장](/study/database/13-index-structure)에서 비교한다.

### 정규화 적용

변환된 릴레이션 스키마에 정규화를 적용해 이상 현상을 제거한다. 10장에서 학습한 1NF → BCNF 과정을 거친다.

예를 들어 강좌 목록 화면에 교수 이름을 자주 보여 준다고 course 테이블에 professor_name 컬럼을 넣었다고 하자. course_id → professor_id → professor_name이라는 이행 종속이 생겨 3NF를 어긴다. 교수 이름이 바뀌면 그 교수의 강좌 행을 모두 고쳐야 한다(갱신 이상). 교수 이름은 professor 테이블에만 두고 JOIN으로 읽는다.

이 장의 테이블들은 모두 결정자가 기본 키뿐이라 BCNF를 만족한다. 정리하면 다음과 같다.

| 테이블 | 기본 키 | 외래 키 | 나머지 컬럼 |
|---|---|---|---|
| professor | professor_id | | name, department |
| student | student_id | | name, major, birth_date |
| course | course_id | professor_id → professor | course_name, credits |
| student_card | card_id | student_id → student (UNIQUE) | issued_at |
| enrollment | (student_id, course_id) | student_id → student, course_id → course | grade, enrolled_at |

이것이 논리적 설계의 결과물인 릴레이션 스키마다. 아직 VARCHAR(50) 같은 타입은 없다. 타입은 다음 단계에서 정한다.

## 5. 4단계 물리적 설계: 타입, 인덱스, 파티셔닝

논리적 설계 결과를 특정 DBMS에 최적화된 실제 테이블로 구현한다. 이 절에서는 MySQL 8.4를 기준으로 데이터 타입을 고르고, 인덱스와 파티셔닝을 정한 뒤, 수강 신청 시스템의 최종 DDL을 완성한다. 데이터 타입은 면접에서도 자주 묻는 부분이라 차이를 실행 결과로 확인한다.

### 데이터 타입 선택

타입은 저장 공간, 정확도, 넣을 수 있는 값의 범위를 정한다. 너무 크게 잡으면 디스크와 메모리를 낭비하고 인덱스도 커진다. 너무 작게 잡으면 값이 들어가지 않는다. 쇼핑몰의 주문 상품 테이블로 타입마다 무엇을 고르는지 보자.

```sql
CREATE TABLE order_item (
    item_id     INT          NOT NULL,       -- 정수 ID
    order_id    BIGINT       NOT NULL,       -- 대용량 ID는 BIGINT
    product_name VARCHAR(200) NOT NULL,      -- 가변 문자열
    price       DECIMAL(12, 2) NOT NULL,     -- 금액은 DECIMAL (부동소수점 오차 방지)
    quantity    SMALLINT     NOT NULL,       -- 작은 범위 정수는 SMALLINT
    ordered_at  DATETIME     NOT NULL,       -- 날짜+시간
    is_deleted  TINYINT(1)   DEFAULT 0,      -- 논리 삭제 플래그
    memo        TEXT,                        -- 긴 텍스트 (TEXT는 최대 65,535바이트)
    PRIMARY KEY (item_id)
);
```

컬럼마다 이유를 읽어 보면 다음과 같다.

- `item_id INT`, `order_id BIGINT`: INT는 약 21억까지 담는다. 주문처럼 계속 쌓여 21억을 넘을 수 있는 ID는 처음부터 BIGINT로 잡는다.
- `product_name VARCHAR(200)`: 상품명은 길이가 제각각이라 가변 길이 문자열을 쓴다.
- `price DECIMAL(12, 2)`: 전체 12자리 중 소수 2자리를 정확히 저장한다. 최댓값은 9,999,999,999.99이고, 그보다 큰 값은 `ERROR 1264 (22003): Out of range value`로 거부된다.
- `quantity SMALLINT`: -32,768 ~ 32,767을 담는다. 한 주문에 한 상품을 3만 개 넘게 사지 않는다면 충분하다.
- `is_deleted TINYINT(1)`: 0과 1만 쓰는 플래그다. 지우는 대신 표시만 하는 논리 삭제는 [DB 성능 최적화 5장](/study/db-optimization/05-soft-delete)에서 다룬다.
- `memo TEXT`: 긴 글을 담는다. TEXT도 상한이 있다(아래 '긴 텍스트와 파일' 절).

::: info TINYINT(1)의 괄호 숫자
정수 타입 뒤 괄호 숫자는 표시 폭일 뿐 저장 범위와 상관이 없다. MySQL 8.4에서 TINYINT(1)로 테이블을 만들면 "Integer display width is deprecated"(경고 1681)가 나온다. 참과 거짓을 담을 컬럼이면 같은 뜻의 `BOOLEAN`으로 써도 되고, 이때는 경고가 나지 않는다. MySQL은 BOOLEAN을 TINYINT(1)로 저장한다.
:::

| 데이터 유형 | 권장 타입 | 주의사항 |
|------------|----------|---------|
| 금액 | DECIMAL(p, s) | FLOAT/DOUBLE은 부동소수점 오차 발생 |
| 날짜+시간 | DATETIME / TIMESTAMP | TIMESTAMP는 2038년 문제 있음 |
| 짧은 코드 | CHAR(n) | 길이 고정이면 CHAR가 VARCHAR보다 빠름 |
| 긴 텍스트 | TEXT / CLOB | 인덱스 앞부분만 지원 |
| 바이너리 | BLOB | 파일은 파일시스템 저장 후 경로만 DB에 권장 |

표의 줄마다 아래 절에서 실행 결과로 확인한다.

### 정수 타입: 범위에 맞는 크기 고르기

MySQL의 정수 타입은 크기와 범위가 정해져 있다. `UNSIGNED`를 붙이면 음수를 버리는 대신 양수 범위가 두 배가 된다.

| 타입 | 크기 | 범위 | UNSIGNED 범위 |
|---|---|---|---|
| TINYINT | 1바이트 | -128 ~ 127 | 0 ~ 255 |
| SMALLINT | 2바이트 | -32,768 ~ 32,767 | 0 ~ 65,535 |
| INT | 4바이트 | -2,147,483,648 ~ 2,147,483,647 (약 21억) | 0 ~ 4,294,967,295 (약 42억) |
| BIGINT | 8바이트 | 약 -922경 ~ 922경 | 0 ~ 약 1,844경 |

ID 컬럼의 타입을 나중에 INT에서 BIGINT로 바꾸려면 MySQL은 테이블 전체를 새로 복사해 다시 쓴다. 행이 많을수록 오래 걸리므로 처음 설계할 때 늘어날 양을 보고 정한다. 운영 중인 테이블을 바꾸는 방법은 [DB 성능 최적화 9장](/study/db-optimization/09-migration)에서 다룬다.

### 문자열: CHAR와 VARCHAR

CHAR(n)은 길이가 n으로 고정된 문자열이다. 짧은 값을 넣으면 오른쪽을 공백으로 채워 n자로 맞춰 저장하고, 꺼낼 때는 끝 공백을 지운다. VARCHAR(n)은 최대 n자까지 실제 길이만큼만 저장하고, 앞에 길이 정보를 1바이트(컬럼에 들어갈 수 있는 최대 크기가 255바이트 이하일 때) 또는 2바이트 붙인다. 끝 공백은 넣은 그대로 둔다.

뒤에 공백 두 칸이 붙은 'ab  '를 두 타입에 넣고 꺼내 본다. 값 앞뒤에 대괄호를 붙여 공백이 보이게 했다.

```sql
CREATE TABLE t_char (c CHAR(5), v VARCHAR(5));
INSERT INTO t_char VALUES ('ab  ', 'ab  ');

SELECT CONCAT('[', c, ']') AS c_value, CONCAT('[', v, ']') AS v_value,
       CHAR_LENGTH(c) AS c_len, CHAR_LENGTH(v) AS v_len
FROM t_char;
```

| c_value | v_value | c_len | v_len |
|---|---|---|---|
| [ab] | [ab  ] | 2 | 4 |

CHAR는 끝 공백을 지워 'ab'(2자)를, VARCHAR는 'ab  '(4자)를 그대로 돌려준다. 길이를 넘는 값은 둘 다 거부된다. MySQL 8.4의 기본 SQL 모드(strict 모드)에서 'abcdef'를 CHAR(5)에 넣으면 `ERROR 1406 (22001): Data too long for column 'c'`가 난다.

괄호 안 숫자 n은 바이트가 아니라 글자 수다. VARCHAR(5)에 '가나다라마'(5자, utf8mb4로 15바이트)는 들어가고, '가나다라마바'(6자)는 같은 오류로 거부된다.

| 구분 | CHAR(n) | VARCHAR(n) |
|---|---|---|
| 저장 | n자로 맞춰 오른쪽을 공백으로 채운다 | 실제 길이 + 길이 정보 1~2바이트 |
| n의 최대 | 255 | 65,535(행 전체 65,535바이트 한도를 다른 컬럼과 함께 쓴다) |
| 꺼낼 때 끝 공백 | 지운다 | 그대로 둔다 |
| 알맞은 값 | 국가 코드('KR'), 길이가 정해진 코드 | 이름, 이메일, 제목 |

표의 "길이 고정이면 CHAR가 VARCHAR보다 빠름"은 저장 엔진에 따라 다르다. 예전 MyISAM 엔진은 가변 길이 컬럼이 없는 테이블을 고정 길이 행으로 저장해 빨랐다. InnoDB는 utf8mb4처럼 글자마다 바이트 수가 다른 문자 집합에서 CHAR(n)도 가변 길이로 저장하고 최소 n바이트를 잡아 둔다. 그래서 InnoDB에서 속도 차이는 거의 없다. 고를 때는 속도보다 "값의 길이가 정말 늘 같은가"를 본다.

::: info 끝 공백을 비교할 때 (심화)
'ab'와 'ab '(공백 하나)가 같은지는 콜레이션(문자열 비교 규칙)이 정한다. MySQL 8.4의 기본 콜레이션 utf8mb4_0900_ai_ci는 끝 공백도 글자로 보는 NO PAD 방식이라 `'ab' = 'ab '`가 0(거짓)이다. 예전 콜레이션 utf8mb4_general_ci는 끝 공백을 무시하는 PAD SPACE 방식이라 1(참)이다.
:::

### 숫자: 돈은 DECIMAL

FLOAT(4바이트)와 DOUBLE(8바이트)은 값을 2진 부동소수점으로 근사해 저장한다. 0.1은 2진수로 끝없이 이어지는 소수라 정확히 담을 수 없고, 가장 가까운 값이 저장된다. DECIMAL은 10진수 자릿수를 그대로 저장하는 고정 소수점 타입이라 정확하다. MySQL 매뉴얼도 DECIMAL을 "돈처럼 정확한 정밀도가 중요한 값"에 쓰라고 안내한다.

세 타입에 0.1을 열 번씩 넣고 더해 본다.

```sql
CREATE TABLE t_money (f FLOAT, d DOUBLE, m DECIMAL(10, 2));
-- (0.1, 0.1, 0.1)을 10행 넣는다
SELECT SUM(f) AS float_sum, SUM(d) AS double_sum, SUM(m) AS decimal_sum FROM t_money;
SELECT SUM(f) = 1 AS float_eq, SUM(d) = 1 AS double_eq, SUM(m) = 1 AS decimal_eq FROM t_money;
```

| float_sum | double_sum | decimal_sum |
|---|---|---|
| 1.0000000149011612 | 0.9999999999999999 | 1.00 |

| float_eq | double_eq | decimal_eq |
|---|---|---|
| 0 | 0 | 1 |

0.1원짜리 열 건을 더했는데 FLOAT와 DOUBLE은 1원이 아니다. "잔액이 1원인가?"를 비교하면 거짓이 나온다. 정산, 잔액 비교, 환불 금액 계산에서 이런 오차는 그대로 사고가 된다.

큰 값에서는 자릿수 자체가 사라진다. FLOAT는 유효 숫자가 7자리 정도뿐이다.

```sql
CREATE TABLE t_money2 (f FLOAT, m DECIMAL(12, 2));
INSERT INTO t_money2 VALUES (12345678.91, 12345678.91);
SELECT f, f + 0 AS f_as_double, m FROM t_money2;
```

| f | f_as_double | m |
|---|---|---|
| 12345700 | 12345679 | 12345678.91 |

FLOAT 컬럼에는 12345679가 저장됐고(화면에는 12345700으로 줄여 보인다), 0.91원은 사라졌다. DECIMAL은 넣은 값 그대로다.

DECIMAL(p, s)에서 p는 전체 자릿수(정밀도, 최대 65), s는 소수점 아래 자릿수(스케일)다. DECIMAL(5,2)는 -999.99 ~ 999.99를 담는다. 원화처럼 소수점이 필요 없는 통화만 다룬다면 BIGINT에 원 단위 정수로 저장하는 방법도 많이 쓴다. PostgreSQL에서는 같은 타입을 NUMERIC(p, s)로 쓴다.

### 날짜와 시간: DATETIME과 TIMESTAMP

MySQL에서 날짜와 시간을 함께 저장하는 타입은 DATETIME과 TIMESTAMP 두 가지다. 겉보기 값은 같지만 시간대를 다루는 방식과 범위가 다르다.

- DATETIME: 넣은 값을 그대로 저장하고 그대로 돌려준다. 시간대 변환이 없다.
- TIMESTAMP: 저장할 때 현재 세션의 시간대 설정(`time_zone`)에서 UTC(세계 표준시)로 바꿔 저장하고, 읽을 때 다시 세션 시간대로 바꿔 돌려준다.

세션 시간대를 한국 시간(+09:00)으로 두고 같은 값을 두 컬럼에 넣은 뒤, 세션 시간대를 +00:00으로 바꿔 읽어 본다.

```sql
CREATE TABLE t_time (dt DATETIME, ts TIMESTAMP NULL);

SET time_zone = '+09:00';
INSERT INTO t_time VALUES ('2026-11-03 12:00:00', '2026-11-03 12:00:00');
SELECT dt, ts FROM t_time;

SET time_zone = '+00:00';
SELECT dt, ts FROM t_time;
```

세션 시간대 +09:00에서 읽은 결과:

| dt | ts |
|---|---|
| 2026-11-03 12:00:00 | 2026-11-03 12:00:00 |

세션 시간대 +00:00에서 읽은 결과:

| dt | ts |
|---|---|
| 2026-11-03 12:00:00 | 2026-11-03 03:00:00 |

![같은 값을 +09:00 세션에서 넣고 +00:00 세션에서 읽으면 DATETIME은 그대로 12시, TIMESTAMP는 UTC로 저장된 3시가 나온다](/images/study-database/11-timestamp-timezone-light.png)
![같은 값을 +09:00 세션에서 넣고 +00:00 세션에서 읽으면 DATETIME은 그대로 12시, TIMESTAMP는 UTC로 저장된 3시가 나온다](/images/study-database/11-timestamp-timezone-dark.png)

TIMESTAMP는 한국 시간 12시를 UTC 3시로 바꿔 저장했고, +00:00 세션에는 3시로 보여 준다. 같은 순간을 각 세션의 시간대로 보여 주는 것이다. DATETIME은 시간대를 모르므로 어느 세션에서나 12시다. 서버 여러 대의 시간대 설정이 다르거나 해외 사용자가 있으면 이 차이가 버그로 나타난다.

범위도 다르다. TIMESTAMP는 1970-01-01 00:00:01 UTC부터 2038-01-19 03:14:07 UTC까지만 담는다. 1970년 1월 1일부터 지난 초를 32비트 정수로 세는 방식이라 2038년에 한계가 온다(2038년 문제). 경계 값을 넣어 확인한다(세션 시간대 +00:00).

| 넣은 값 | DATETIME | TIMESTAMP |
|---|---|---|
| '2038-01-19 03:14:07' | 들어간다 | 들어간다 |
| '2038-01-19 03:14:08' | 들어간다 | `ERROR 1292 (22007): Incorrect datetime value` |
| '1970-01-01 00:00:00' | 들어간다 | 같은 ERROR 1292 |
| '9999-12-31 23:59:59' | 들어간다 | 범위 밖 |

| 구분 | DATETIME | TIMESTAMP |
|---|---|---|
| 시간대 변환 | 없다 | 저장할 때 UTC로, 읽을 때 세션 시간대로 |
| 범위 | '1000-01-01 00:00:00' ~ '9999-12-31 23:59:59' | '1970-01-01 00:00:01' UTC ~ '2038-01-19 03:14:07' UTC |
| 저장 크기 | 5바이트 + 소수 초(0~3바이트) | 4바이트 + 소수 초(0~3바이트) |

고르는 기준은 이렇다.

1. 1970년 이전이나 2038년 이후 값이 들어올 수 있으면 DATETIME이다. 생년월일처럼 날짜만 필요하면 DATE를 쓴다.
2. 여러 시간대의 사용자를 다루면, 애플리케이션이 시각을 UTC로 바꿔 DATETIME에 저장하고 보여 줄 때만 사용자 시간대로 바꾸는 방식이 흔하다. 저장값이 세션 설정에 흔들리지 않는다.
3. TIMESTAMP를 쓴다면 모든 커넥션의 `time_zone` 설정을 같게 맞춘다.

생성 시각, 수정 시각 컬럼에 많이 쓰는 `DEFAULT CURRENT_TIMESTAMP`와 `ON UPDATE CURRENT_TIMESTAMP`는 두 타입 모두에 쓸 수 있다.

PostgreSQL은 이름이 비슷해 헷갈린다. `timestamp`(timestamp without time zone)는 MySQL의 DATETIME처럼 변환 없이 저장하고, `timestamptz`(timestamp with time zone)는 UTC로 저장하고 세션 시간대(`TimeZone`)로 보여 준다. PostgreSQL 18에서 같은 실험을 하면 `Asia/Seoul` 세션에서 넣은 12시가 `UTC` 세션에서 timestamp는 `2026-11-03 12:00:00`, timestamptz는 `2026-11-03 03:00:00+00`으로 나온다. 두 타입 모두 8바이트이고 범위가 기원전 4713년부터 서기 294276년까지라 2038년 문제가 없다.

### 긴 텍스트와 파일

TEXT도 상한이 있다. MySQL의 TEXT는 최대 65,535바이트(약 64KB)다. 영문은 65,535자, utf8mb4의 한글(글자당 3바이트)은 21,845자까지 들어가고, 넘으면 `ERROR 1406 (22001): Data too long`이 난다. 더 긴 글은 MEDIUMTEXT(약 16MB)나 LONGTEXT(약 4GB)를 쓴다.

표의 "인덱스 앞부분만 지원"은 TEXT 컬럼에 인덱스를 만들 때 앞 몇 글자만 쓸지 정해야 한다는 뜻이다.

```sql
CREATE INDEX idx_memo ON t_text2 (memo);
-- ERROR 1170 (42000): BLOB/TEXT column 'memo' used in key specification without a key length

CREATE INDEX idx_memo ON t_text2 (memo(100));   -- 앞 100자로 인덱스를 만든다
```

긴 글 안의 낱말을 찾는 일은 B+Tree 인덱스가 아니라 전문 검색(FULLTEXT 인덱스나 검색 엔진)의 몫이다. LIKE 검색을 빠르게 하는 방법은 [LIKE 검색 최적화 글](/posts/database/2025-09-30-likesearch)에서 다룬다.

이미지나 PDF 같은 파일은 BLOB에 넣을 수 있지만, 보통은 파일 저장소(파일시스템이나 S3 같은 객체 저장소)에 두고 데이터베이스에는 경로(URL)만 저장한다. 큰 바이너리가 테이블에 있으면 백업, 복제, 버퍼 풀이 모두 무거워진다.

### 인덱스 설계

인덱스는 책 뒤의 찾아보기처럼, 테이블 전체를 훑지 않고 원하는 행을 바로 찾게 해 주는 별도 구조다. 구조는 [13장](/study/database/13-index-structure), 설계 원칙은 [16장](/study/database/16-index-strategy)에서 자세히 다루고, 여기서는 물리 설계에서 무엇을 정하는지만 본다.

```sql
-- WHERE 절에 자주 사용되는 컬럼
CREATE INDEX idx_emp_dept ON employees(dept_id);

-- 복합 인덱스: 선택도 높은 컬럼을 앞에
CREATE INDEX idx_order_date_status ON orders(order_date, status);

-- 커버링 인덱스: SELECT 컬럼까지 인덱스에 포함
CREATE INDEX idx_covering ON employees(dept_id, emp_name, salary);
```

- 단일 인덱스: `WHERE dept_id = 10`처럼 자주 거르는 컬럼에 만든다.
- 복합 인덱스: 여러 컬럼을 묶은 인덱스다. 선택도가 높은 컬럼(값의 종류가 많아 조건 하나로 많은 행을 걸러 내는 컬럼)을 앞에 두는 것이 기본이다. 다만 순서는 쿼리 모양이 먼저 정한다. 같다(=)로 찾는 컬럼을 앞에, 범위(>, BETWEEN)로 찾는 컬럼을 뒤에 둬야 인덱스를 끝까지 쓴다. 자세한 규칙은 16장에서 다룬다.
- 커버링 인덱스: 쿼리가 읽는 컬럼이 모두 인덱스에 있어서 테이블을 다시 읽지 않아도 되는 인덱스다.

위 세 문장은 따로따로 보인 예다. idx_emp_dept와 idx_covering을 한 테이블에 함께 만들면 idx_covering의 앞부분(dept_id)이 idx_emp_dept와 겹쳐, idx_emp_dept는 쓸모가 거의 없어진다.

인덱스는 조회 성능을 높이지만 INSERT/UPDATE/DELETE 시 인덱스 갱신 비용이 발생한다. 모든 컬럼에 인덱스를 만드는 것은 오히려 성능을 저하시킨다.

물리 설계에서는 2절에서 적어 둔 "자주 하는 조회"를 보고 인덱스를 고른다. 수강 신청 시스템의 강좌별 수강생 명단은 `WHERE course_id = ?`로 찾는다. 수강 테이블의 기본 키는 (student_id, course_id)라서 course_id만으로는 기본 키 인덱스의 앞부분을 쓸 수 없다. 그래서 `idx_enrollment_course (course_id)`를 따로 만든다. 만든 뒤 실행 계획을 보면 이 인덱스를 쓴다(5절 끝의 DDL로 실행했다).

```sql
EXPLAIN SELECT student_id FROM enrollment WHERE course_id = 501;
```

| type | key | rows | Extra |
|---|---|---|---|
| ref | idx_enrollment_course | 2 | Using index |

`key`가 쓴 인덱스이고, `Using index`는 테이블을 다시 읽지 않고 인덱스만으로 답했다는 뜻이다. 실행 계획 읽는 법은 [14장](/study/database/14-execution-plan)에서 다룬다.

### 파티셔닝

대용량 테이블을 여러 파티션으로 나눠 관리 및 조회 성능을 개선한다. 파티션은 하나의 테이블을 안에서 여러 조각으로 나눠 저장한 것이다. 쿼리는 여전히 테이블 하나에 대고 쓴다.

```sql
-- 연도별 범위 파티셔닝
CREATE TABLE orders (
    order_id   BIGINT,
    order_date DATE,
    amount     DECIMAL(12, 2)
)
PARTITION BY RANGE (YEAR(order_date)) (
    PARTITION p2023 VALUES LESS THAN (2024),
    PARTITION p2024 VALUES LESS THAN (2025),
    PARTITION p2025 VALUES LESS THAN (2026),
    PARTITION pmax  VALUES LESS THAN MAXVALUE
);
```

`PARTITION BY RANGE (YEAR(order_date))`는 주문 날짜의 연도로 파티션을 고른다는 뜻이다. `VALUES LESS THAN (2024)`는 "2024 미만", 즉 2023년 이하가 p2023에 들어간다는 뜻이고, `MAXVALUE`는 나머지 전부다. 2023~2026년 주문을 한 건씩 넣으면 파티션마다 한 행씩 들어간다(2026년 주문은 pmax). 2024년 주문만 찾는 쿼리의 실행 계획을 보면 p2024만 읽는다.

```sql
EXPLAIN SELECT * FROM orders WHERE order_date >= '2024-01-01' AND order_date < '2025-01-01';
```

| table | partitions | type | Extra |
|---|---|---|---|
| orders | p2024 | ALL | Using where |

조건에 맞지 않는 파티션을 건너뛰는 이 동작을 파티션 프루닝(Partition Pruning)이라 한다. 오래된 연도의 데이터를 지울 때도 행을 하나씩 DELETE하지 않고 파티션을 통째로 떼어 낼 수 있다.

MySQL에서는 기본 키와 UNIQUE 키에 파티셔닝 컬럼이 반드시 들어가야 한다. 위 테이블에 `order_id BIGINT PRIMARY KEY`를 두면 `ERROR 1503 (HY000): A PRIMARY KEY must include all columns in the table's partitioning function`이 난다. 그래서 파티셔닝할 테이블은 기본 키를 (order_id, order_date)처럼 잡는다. 파티셔닝의 종류(범위, 목록, 해시)와 언제 쓰는지는 [22장](/study/database/22-connection-partition-replication)에서 다룬다. 수강 신청 테이블은 이 정도 규모가 아니므로 파티셔닝하지 않는다.

### 성능 고려사항 요약

물리적 설계에서 정하는 것을 네 갈래로 모으면 다음과 같다.

![물리적 설계에서 정하는 네 가지: 데이터 타입, 인덱스 설계, 파티셔닝, 반정규화 검토](/images/study-database/11-physical-design-light.png)
![물리적 설계에서 정하는 네 가지: 데이터 타입, 인덱스 설계, 파티셔닝, 반정규화 검토](/images/study-database/11-physical-design-dark.png)

- 데이터 타입: 값을 담는 가장 작은 타입을 고른다. 금액은 DECIMAL이다.
- 인덱스 설계: 자주 거르는 조회 기준 컬럼에 만들고, 복합 인덱스는 컬럼 순서를 쿼리에 맞춘다.
- 파티셔닝: 범위, 해시, 목록으로 대용량 테이블을 나눈다.
- 반정규화 검토: JOIN이 잦아 느린 곳이 측정되면, 읽기 성능과 무결성을 저울질해 중복을 들일지 정한다(10장).

### 완성: 수강 신청 시스템의 DDL

지금까지 정한 것을 모아 MySQL 8.4용 DDL로 완성한다. 외래 키가 가리킬 테이블을 먼저 만든다.

```sql
CREATE TABLE professor (
    professor_id INT         NOT NULL,
    name         VARCHAR(50) NOT NULL,
    department   VARCHAR(50) NOT NULL,
    PRIMARY KEY (professor_id)
);

CREATE TABLE student (
    student_id INT         NOT NULL,
    name       VARCHAR(50) NOT NULL,
    major      VARCHAR(50) NOT NULL,
    birth_date DATE        NOT NULL,
    PRIMARY KEY (student_id)
);

CREATE TABLE course (
    course_id    INT          NOT NULL,
    course_name  VARCHAR(100) NOT NULL,
    credits      TINYINT      NOT NULL,
    professor_id INT          NOT NULL,             -- 강좌에는 담당 교수가 반드시 있다
    PRIMARY KEY (course_id),
    FOREIGN KEY (professor_id) REFERENCES professor (professor_id),
    INDEX idx_course_professor (professor_id)       -- 교수별 담당 강좌 조회
);

CREATE TABLE student_card (
    card_id    INT  NOT NULL,
    student_id INT  NOT NULL,
    issued_at  DATE NOT NULL,
    PRIMARY KEY (card_id),
    UNIQUE KEY uq_student_card_student (student_id),  -- 학생 한 명에 학생증 한 장 (1:1)
    FOREIGN KEY (student_id) REFERENCES student (student_id)
);

CREATE TABLE enrollment (
    student_id  INT     NOT NULL,
    course_id   INT     NOT NULL,
    grade       CHAR(2) NULL,                       -- 성적은 학기말에 들어온다
    enrolled_at DATE    NOT NULL,
    PRIMARY KEY (student_id, course_id),            -- 같은 강좌를 두 번 신청할 수 없다
    FOREIGN KEY (student_id) REFERENCES student (student_id),
    FOREIGN KEY (course_id)  REFERENCES course (course_id),
    INDEX idx_enrollment_course (course_id)         -- 강좌별 수강생 명단 조회
);
```

2절의 규칙이 DDL 어디에 들어갔는지 실행해 확인한다. 교수 셋, 학생 셋, 강좌 둘을 넣은 뒤 규칙을 어기는 INSERT를 하나씩 시도했다.

| 시도 | 결과 | 지킨 규칙 |
|---|---|---|
| 학생 1001에게 두 번째 학생증 발급 | `ERROR 1062`: Duplicate entry '1001' | 학생증은 한 장(UNIQUE) |
| 담당 교수가 NULL인 강좌 | `ERROR 1048`: Column 'professor_id' cannot be null | 강좌에는 교수가 반드시 있다(NOT NULL) |
| 같은 강좌 중복 신청 | `ERROR 1062`: Duplicate entry '1001-501' | 중복 신청 금지(복합 기본 키) |
| 없는 강좌 599 신청 | `ERROR 1452`: a foreign key constraint fails | 있는 강좌만 신청(외래 키) |

규칙을 지키는 데이터는 그대로 들어가고, 자주 하는 조회도 바로 쓸 수 있다. 맡은 강좌가 없는 교수도 0으로 나오게 LEFT JOIN으로 센다.

```sql
SELECT p.name, COUNT(c.course_id) AS courses
FROM professor p LEFT JOIN course c ON c.professor_id = p.professor_id
GROUP BY p.professor_id, p.name
ORDER BY p.professor_id;
```

| name | courses |
|---|---|
| 김교수 | 1 |
| 이교수 | 1 |
| 박교수 | 0 |

요구사항 문장 여섯 줄이 엔터티와 관계를 거쳐 다섯 테이블과 제약 조건이 됐다. 업무 규칙이 애플리케이션 코드가 아니라 테이블 정의 안에 들어 있으므로, 어떤 프로그램이 데이터를 넣어도 규칙이 지켜진다.

::: tip 핵심 정리
- 설계 4단계: 요구사항 분석 → 개념적 설계(ERD) → 논리적 설계(릴레이션 변환) → 물리적 설계(DDL). 개념은 무엇이 있는지, 논리는 테이블과 키, 물리는 타입과 인덱스를 정한다.
- 엔터티는 명사에서 도출, 관계는 동사로 표현한다. 기수성(1:1, 1:N, N:M)과 선택성(필수, 선택)을 명확히 한다.
- 1:N 관계는 N 쪽에 외래 키 추가, 1:1은 외래 키에 UNIQUE를 더하고, N:M 관계는 교차 테이블을 생성한다.
- 기본 키는 대리 키로 두고 업무상 유일한 자연 키는 UNIQUE로 지킨다. 깊은 식별 관계는 키를 길게 만든다.
- 금액에는 DECIMAL, 날짜+시간에는 DATETIME을 사용한다. TIMESTAMP는 UTC 변환과 2038년 한계를 알고 쓴다.
- 인덱스는 조회 성능을 높이지만 DML 비용이 증가하므로 신중히 설계한다.
:::

## 다음 챕터

- 다음: [12장 데이터는 어떻게 저장되는가: 페이지, 버퍼 풀, 스토리지 엔진](/study/database/12-storage-structure)
