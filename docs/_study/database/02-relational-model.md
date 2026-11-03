---
title: "관계형 모델: 테이블, 키, 관계"
description: "릴레이션·튜플·속성·도메인 같은 관계형 모델의 용어, 슈퍼 키에서 기본 키까지 키를 좁혀 가는 법, 무결성 제약, 1:1·1:N·N:M 관계와 ERD, 관계 대수와 관계 해석을 예제로 익힌다."
date: 2026-04-14
tags: [데이터베이스, 관계형, 키, 무결성, ERD, 관계대수]
prev: /study/database/01-what-is-database
next: /study/database/03-ddl-dcl
---

# 관계형 모델: 테이블, 키, 관계

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) 릴레이션, 튜플, 속성, 도메인은 각각 무엇인가?
릴레이션은 관계형 모델에서 테이블을 부르는 이름이고, 튜플은 행, 속성은 열(컬럼), 도메인은 한 속성이 가질 수 있는 값 전체의 집합이다.

학생 테이블로 보면 STUDENT 테이블 전체가 릴레이션, 학생 한 명의 데이터 한 줄이 튜플, `student_id`·`name`·`age` 같은 각 열이 속성이다. `age` 속성의 도메인을 "15 이상 100 이하의 정수"로 정하면 그 밖의 값은 들어올 수 없다. 속성의 개수를 차수(degree), 튜플의 개수를 카디널리티(cardinality)라고 한다. 속성 5개, 학생 4명인 STUDENT는 차수가 5, 카디널리티가 4다. 차수는 설계를 바꾸지 않는 한 그대로지만, 카디널리티는 행을 넣고 지울 때마다 바뀐다. 자세한 설명은 2절에 있다.

면접 팁: 카디널리티는 문맥마다 뜻이 다르다(릴레이션의 행 수, 관계의 1:N 같은 대응 수, 인덱스 컬럼의 서로 다른 값 개수). 어느 뜻인지 밝히고 답한다.
:::

::: details Q2. (기본) 키의 종류(슈퍼 키, 후보 키, 기본 키, 대체 키, 외래 키)와 차이는?
슈퍼 키는 행을 유일하게 식별하는 속성 집합, 후보 키는 그중 군더더기 없이 최소인 것, 기본 키는 후보 키 중 대표로 고른 하나, 대체 키는 기본 키가 되지 못한 나머지 후보 키, 외래 키는 다른 테이블의 기본 키를 가리키는 속성이다.

| 키 | 조건 | 학생 테이블의 예 |
|---|---|---|
| 슈퍼 키 | 유일성 | `{student_id}`, `{student_id, name}`, `{email, age}` |
| 후보 키 | 유일성 + 최소성 | `{student_id}`, `{email}` |
| 기본 키 | 후보 키 중 대표 하나, NULL 불가 | `{student_id}` |
| 대체 키 | 나머지 후보 키 | `{email}` (UNIQUE 제약으로 구현) |
| 외래 키 | 다른 테이블의 키를 참조 | 수강 테이블의 `student_id` |

포함 관계는 "슈퍼 키 ⊃ 후보 키 ⊃ 기본 키와 대체 키"이고, 외래 키는 이 줄과 별개로 테이블과 테이블을 잇는다. 자세한 설명은 4절에 있다.
:::

::: details Q3. (기본) 기본 키와 UNIQUE 제약의 차이는?
둘 다 중복을 막지만, 기본 키는 NULL을 허용하지 않고 테이블에 하나뿐인 대표 식별자이며, UNIQUE는 NULL을 허용하고 테이블에 여러 개 둘 수 있다.

| 구분 | 기본 키 | UNIQUE |
|---|---|---|
| NULL | 허용 안 함(자동으로 NOT NULL) | 허용. MySQL과 PostgreSQL은 NULL 여러 개를 허용하고, SQL Server는 하나만 허용 |
| 개수 | 테이블당 하나 | 여러 개 |
| 역할 | 행의 대표 식별자. 외래 키가 주로 가리킨다 | 대체 키. 중복만 막는다 |
| MySQL(InnoDB) 인덱스 | 클러스터드 인덱스(행이 기본 키 순서로 저장된다) | 세컨더리 인덱스(보조 인덱스) |

UNIQUE 컬럼에 NOT NULL까지 붙이면 식별 능력은 기본 키와 같지만, 기본 키로 지정하지 않으면 대표 식별자는 아니다. InnoDB는 기본 키가 없으면 모든 컬럼이 NOT NULL인 첫 번째 UNIQUE 인덱스를 클러스터드 인덱스로 쓰고, 그것도 없으면 숨은 행 ID로 만든다. 자세한 설명은 4절에 있다.
:::

::: details Q4. (기본) 기본 키에 NULL이 들어갈 수 없는 이유는?
기본 키는 행을 하나로 짚어 내는 이름표인데, NULL은 "값이 없거나 모른다"는 표시라서 NULL로는 행을 구별할 수 없기 때문이다.

NULL은 다른 NULL과 같은지조차 판단할 수 없다. SQL에서 `NULL = NULL`의 결과는 참이 아니라 NULL(알 수 없음)이다. 기본 키가 NULL인 행이 둘 있으면 두 행이 같은 대상인지 다른 대상인지 알 수 없고, 다른 테이블이 외래 키로 그 행을 가리킬 방법도 없다. 그래서 "기본 키 값은 반드시 있어야 하고 중복될 수 없다"는 규칙을 두며, 이것을 개체 무결성(entity integrity)이라 한다. 여러 컬럼을 묶은 복합 기본 키라면 그중 어느 컬럼도 NULL일 수 없다. MySQL은 기본 키 컬럼을 자동으로 NOT NULL로 만들고, NULL을 넣으면 `Column 'student_id' cannot be null` 오류를 낸다. 자세한 설명은 5절에 있다.
:::

::: details Q5. (기본) 외래 키와 참조 무결성이란 무엇인가?
외래 키는 다른 테이블의 기본 키(또는 UNIQUE 키)를 가리키는 컬럼이고, 참조 무결성은 외래 키 값이 참조 대상 테이블에 실제로 있는 값이거나 NULL이어야 한다는 규칙이다.

직원 테이블의 `dept_id`가 부서 테이블의 `dept_id`를 가리킨다면, 없는 부서 99로 직원을 넣는 것은 거부된다. 직원이 남아 있는 부서를 지우는 것도 기본 동작은 거부다. 부모 행을 지우거나 바꿀 때 자식 행을 어떻게 할지는 참조 동작으로 정한다.
- RESTRICT, NO ACTION: 거부한다(기본값).
- CASCADE: 자식 행도 함께 지운다(또는 바꾼다).
- SET NULL: 자식의 외래 키를 NULL로 바꾼다.
- SET DEFAULT: 자식의 외래 키를 기본값으로 바꾼다. PostgreSQL은 지원하고 MySQL(InnoDB)은 지원하지 않는다.

MySQL은 외래 키 컬럼에 인덱스가 없으면 자동으로 만들지만, PostgreSQL은 만들지 않으므로 필요하면 직접 만든다. 자세한 설명은 5절에 있다.

면접 팁: "실무에서 외래 키 제약을 걸지 않는 이유"를 묻기도 한다. InnoDB는 외래 키를 검사할 때 부모 행에 공유 락을 걸어 쓰기 부담과 락 경합이 생기고, 테이블을 여러 DB 서버로 나누면(샤딩) DB가 다른 서버의 행을 검사할 수 없다. 그래서 애플리케이션에서 검사하는 팀도 있지만, 그만큼 정합성을 지킬 책임이 코드로 넘어온다고 덧붙인다.
:::

::: details Q6. (기본) 무결성 제약 조건의 종류는?
DBMS가 잘못된 데이터를 막으려고 검사하는 규칙이다. 핵심은 개체 무결성, 참조 무결성, 도메인 무결성이다.

| 종류 | 규칙 | SQL 구현 |
|---|---|---|
| 개체 무결성 | 기본 키는 NULL과 중복을 허용하지 않는다 | `PRIMARY KEY` |
| 참조 무결성 | 외래 키는 참조 대상에 있는 값이거나 NULL이다 | `FOREIGN KEY` |
| 도메인 무결성 | 속성 값은 정해진 타입, 범위, 형식을 따른다 | 데이터 타입, `CHECK`, `NOT NULL`, `DEFAULT` |
| 키 무결성 | 한 릴레이션에 같은 키 값을 가진 튜플이 둘 이상 없다 | `PRIMARY KEY`, `UNIQUE` |
| 사용자 정의 무결성 | 업무 규칙을 따른다(예: 잔액은 0 이상) | `CHECK`, 트리거 |

제약 조건은 애플리케이션 코드가 아니라 DB가 검사하므로, 어느 프로그램이 데이터를 넣든 같은 규칙이 지켜진다. 한 가지 함정은 `CHECK`가 NULL을 통과시킨다는 점이다. 조건 결과가 거짓일 때만 거부하고 "알 수 없음"은 통과시키므로, 값이 꼭 있어야 하면 `NOT NULL`을 함께 건다. 자세한 설명은 5절에 있다.
:::

::: details Q7. (기본) N:M 관계는 테이블로 어떻게 표현하는가?
두 테이블 사이에 연결 테이블(junction table)을 두고 양쪽의 기본 키를 외래 키로 가지게 해서, N:M을 두 개의 1:N으로 나눈다.

학생과 강좌는 한 학생이 여러 강좌를 듣고 한 강좌를 여러 학생이 듣는 N:M 관계다. 한 칸에는 값 하나만 넣는다는 관계형 규칙 때문에 학생 행에 강좌 목록을 넣을 수 없다. 그래서 수강 테이블을 따로 만들고, `(student_id, course_id)`를 복합 기본 키로 잡아 같은 수강 신청이 두 번 들어가지 않게 한다. 성적이나 신청일처럼 관계 자체에 딸린 속성은 연결 테이블에 둔다.

```sql
CREATE TABLE enrollment (
  student_id INT, course_id INT, grade CHAR(2),
  PRIMARY KEY (student_id, course_id),
  FOREIGN KEY (student_id) REFERENCES student (student_id),
  FOREIGN KEY (course_id)  REFERENCES course (course_id)
);
```

연결 테이블에 별도의 대리 키(`id`)를 두는 설계도 있다. 그때도 `(student_id, course_id)`에 UNIQUE를 걸어 중복을 막는다. 자세한 설명은 6절에 있다.

면접 팁: JPA의 `@ManyToMany`는 연결 테이블에 성적 같은 컬럼을 더할 수 없다. 그래서 실무에서는 연결 테이블을 엔터티로 만들어 1:N 두 개로 매핑하는 경우가 많다고 덧붙이면 좋다.
:::

::: details Q8. (심화) SQL 테이블은 관계형 모델의 릴레이션과 무엇이 다른가?
릴레이션은 수학의 집합이라 중복 튜플과 순서가 없지만, SQL 테이블은 중복 행을 담을 수 있고 컬럼에 순서가 있으며 NULL과 3값 논리를 쓴다.

- 중복: 기본 키나 UNIQUE가 없는 SQL 테이블은 똑같은 행을 여러 번 담는다. SELECT 결과도 중복을 지우지 않으므로 필요하면 `DISTINCT`를 쓴다.
- 행 순서: 릴레이션처럼 SQL 테이블도 행 순서를 보장하지 않는다. 순서가 필요하면 반드시 `ORDER BY`를 쓴다.
- 컬럼 순서: 릴레이션의 속성에는 순서가 없지만, SQL은 컬럼에 순서가 있어 `SELECT *`와 `INSERT ... VALUES`가 그 순서를 따른다.
- NULL: SQL은 값이 없음을 NULL로 표시하고, 조건의 결과를 참, 거짓, 알 수 없음(UNKNOWN)의 세 가지로 다룬다.

그래서 모든 테이블에 기본 키를 두는 것이 관계형 모델에 가깝게 쓰는 첫걸음이다. 자세한 설명은 3절에 있다.
:::

::: info 학습 목표
- 릴레이션, 튜플, 속성, 도메인, 차수, 카디널리티를 실제 표에 짚어 가며 설명할 수 있다.
- 한 테이블에서 슈퍼 키, 후보 키, 기본 키, 대체 키를 순서대로 찾아낼 수 있다.
- 기본 키, UNIQUE, 외래 키로 개체 무결성, 참조 무결성, 도메인 무결성을 지키는 법을 설명할 수 있다.
- 1:1, 1:N, N:M 관계를 테이블로 옮기고 Crow's Foot 표기의 ERD로 그릴 수 있다.
- 관계 대수의 셀렉트, 프로젝트, 조인이 SQL의 어느 부분에 해당하는지 말할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [1장 데이터베이스란](/study/database/01-what-is-database)
- 이 장에서 처음 나오는 말
  - 릴레이션: 관계형 모델에서 테이블을 부르는 이름
  - 튜플과 속성: 릴레이션의 행 하나와 열 하나
  - 키: 행 하나를 정확히 짚어 내거나, 다른 테이블과 이어 주는 컬럼(또는 컬럼 묶음)
  - 무결성 제약: 잘못된 데이터가 들어오지 못하게 DBMS가 검사하는 규칙
  - 관계(Relationship): 학생과 강좌처럼 두 대상 사이의 연관
  - ERD: 대상과 관계를 상자와 선으로 그린 설계도
:::

학교 행정실이 학생 명단을 관리한다고 해 보자. 이름으로 학생을 찾으면 동명이인 때문에 엉뚱한 학생의 성적을 고치게 된다. 그래서 학번처럼 절대 겹치지 않는 번호를 붙이고, 수강 신청서에는 이름 대신 학번을 적는다. 관계형 모델은 이 상식을 정확한 규칙으로 만든 것이다. 데이터를 표에 담고, 표의 행을 짚어 내는 기준(키)을 정하고, 표와 표를 키로 잇는다. 이 장에서 그 규칙과 용어를 하나씩 익히고 나면, 3장부터 나오는 SQL이 왜 그렇게 생겼는지 보인다.

## 1. 관계형 모델이란: 데이터를 표로 담는 약속

이 절에서는 관계형 모델이 무엇이고, "관계형"이라는 이름이 어디서 왔는지 본다.

관계형 모델(Relational Model)은 데이터를 2차원 테이블 형태로 표현한다. 이 테이블을 <strong>릴레이션</strong>(Relation)이라 한다.

관계형 모델은 1970년 IBM 연구원 E. F. Codd가 논문 "A Relational Model of Data for Large Shared Data Banks"로 제안했다. 그 전의 데이터베이스는 데이터를 포인터(저장 위치)로 줄줄이 연결해 두어서, 프로그램이 그 연결을 따라가는 순서를 알아야 데이터를 꺼낼 수 있었다. Codd는 데이터를 값만으로 이루어진 표로 담고, 표를 수학의 집합 연산으로 다루자고 했다. 그러면 프로그램은 저장 위치를 몰라도 "이런 조건의 데이터"라고 값으로 요청하면 된다. 1장에서 본 데이터 독립성이 여기서 나온다.

"관계형"의 관계(relation)는 테이블과 테이블 사이의 연결이 아니라 수학의 관계에서 온 말이다. 수학에서 관계는 여러 집합에서 값을 하나씩 골라 만든 묶음(튜플)들의 집합이다. 표의 한 행이 바로 그런 묶음이므로, 표 하나가 곧 하나의 관계(릴레이션)다. 테이블 사이의 연결은 영어로 relationship이라고 따로 부르며 6절에서 다룬다. 두 낱말이 우리말로 모두 "관계"라 헷갈리기 쉽다.

이 장은 이론 용어와 SQL 용어를 짝지어 쓴다. 릴레이션은 테이블, 튜플은 행(row), 속성은 컬럼(열)과 같은 것을 가리킨다. 3장부터는 실무에서 쓰는 테이블, 행, 컬럼이라는 말을 쓴다.

## 2. 릴레이션의 구성 요소

이 절에서는 릴레이션 하나를 이루는 부품의 이름을 실제 표에 짚어 가며 익힌다.

### 기본 용어

| 용어 | 다른 표현 | 설명 |
|------|----------|------|
| 릴레이션(Relation) | 테이블(Table) | 동일한 구조를 가진 튜플의 집합 |
| 튜플(Tuple) | 행(Row), 레코드(Record) | 릴레이션의 각 행. 하나의 개체(entity) 인스턴스를 나타낸다. |
| 속성(Attribute) | 열(Column), 필드(Field) | 릴레이션의 각 열. 데이터의 특성을 나타낸다. |
| 도메인(Domain) | - | 각 속성이 가질 수 있는 원자적(Atomic) 값의 집합 |
| 카디널리티(Cardinality) | - | 릴레이션의 튜플 수 |
| 차수(Degree) | - | 릴레이션의 속성 수 |

표의 "개체(entity) 인스턴스"는 학생 한 명, 주문 한 건처럼 데이터로 표현하려는 대상 하나를 뜻한다. "원자적 값"은 더 쪼갤 수 없는 값 하나라는 뜻이며 3절에서 자세히 본다.

### 그림으로 보는 릴레이션

이 장 전체에서 쓸 학생 릴레이션 STUDENT를 보자. 속성은 학번(`student_id`), 이메일(`email`), 이름(`name`), 학과(`major`), 나이(`age`)이고, 학생 네 명이 들어 있다.

![STUDENT 릴레이션 그림. 머리글 줄(student_id, email, name, major, age)이 릴레이션 스키마이고, 그 아래 네 행(2024001 김민준 컴퓨터공학 21, 2024002 이서연 경영학 20, 2024003 김민준 수학 23, 2024004 최지우 컴퓨터공학 22)이 릴레이션 인스턴스다. 2024002 이서연 행 하나가 튜플(행), name 열 하나가 속성(컬럼)이고, age 속성의 도메인은 15~100의 정수다. 속성이 5개라 차수는 5, 튜플이 4개라 카디널리티는 4다](/images/study-database/02-relation-anatomy-light.png)
![STUDENT 릴레이션 그림. 머리글 줄(student_id, email, name, major, age)이 릴레이션 스키마이고, 그 아래 네 행(2024001 김민준 컴퓨터공학 21, 2024002 이서연 경영학 20, 2024003 김민준 수학 23, 2024004 최지우 컴퓨터공학 22)이 릴레이션 인스턴스다. 2024002 이서연 행 하나가 튜플(행), name 열 하나가 속성(컬럼)이고, age 속성의 도메인은 15~100의 정수다. 속성이 5개라 차수는 5, 튜플이 4개라 카디널리티는 4다](/images/study-database/02-relation-anatomy-dark.png)

- 릴레이션: STUDENT 표 전체다.
- 튜플: 학생 한 명의 데이터 한 줄이다. 그림에서 강조한 `2024002, sy.lee@univ.ac.kr, 이서연, 경영학, 20`이 튜플 하나다.
- 속성: 세로 한 줄이다. 그림에서 강조한 `name`은 모든 학생의 이름을 담는 속성이다.
- 도메인: 한 속성에 들어올 수 있는 값 전체의 집합이다. `age`의 도메인을 "15 이상 100 이하의 정수"로 정하면 -3이나 '스무 살' 같은 값은 들어올 수 없다. `major`의 도메인은 학교에 있는 학과 이름 전체다.
- 차수: 속성의 개수다. STUDENT의 차수는 5다.
- 카디널리티: 튜플의 개수다. STUDENT의 카디널리티는 4다.

::: warning 카디널리티는 뜻이 셋이다
같은 낱말이 문맥마다 다른 것을 가리킨다.
- 릴레이션의 카디널리티: 튜플(행) 수. 이 절의 뜻이다.
- 관계의 카디널리티: 1:1, 1:N, N:M 같은 대응 수. 6절의 뜻이며, 대응 수(cardinality ratio)라고도 한다.
- 인덱스와 실행 계획의 카디널리티: 한 컬럼에 들어 있는 서로 다른 값의 개수. [13장](/study/database/13-index-structure)과 [16장](/study/database/16-index-strategy)에서 쓰는 뜻이다.
:::

### 릴레이션 스키마와 릴레이션 인스턴스

1장에서 스키마는 설계도, 인스턴스는 지금 담긴 데이터라고 했다. 릴레이션에도 같은 구분이 있다.

| 구분 | 뜻 | STUDENT의 예 | 바뀌는 빈도 |
|---|---|---|---|
| 릴레이션 스키마 | 릴레이션 이름과 속성(그리고 각 속성의 도메인)으로 된 틀 | STUDENT(student_id, email, name, major, age) | 설계를 바꿀 때만 바뀐다 |
| 릴레이션 인스턴스 | 어느 순간 실제로 들어 있는 튜플의 집합 | 위 그림의 네 행 | 행을 넣고 지울 때마다 바뀐다 |

그래서 차수(속성 수)는 스키마의 성질이라 잘 변하지 않고, 카디널리티(튜플 수)는 인스턴스의 성질이라 계속 변한다.

### 도메인을 SQL로 표현하기

SQL에서는 컬럼의 데이터 타입과 CHECK 제약으로 도메인을 표현한다. 아래는 `age`를 정수로 정하고, 15 이상 100 이하만 받도록 한 예다(MySQL, PostgreSQL 공통).

```sql
age INT CHECK (age BETWEEN 15 AND 100)
```

PostgreSQL은 도메인을 이름 붙은 객체로 따로 만들 수도 있다. 한 번 만들어 두면 여러 테이블의 컬럼 타입으로 다시 쓸 수 있다. MySQL에는 이 기능이 없다.

```sql
-- PostgreSQL
CREATE DOMAIN student_age AS INT CHECK (VALUE BETWEEN 15 AND 100);
```

PostgreSQL 18.6에서 `age` 컬럼을 `student_age` 타입으로 만들고 나이 7을 넣으면 `value for domain student_age violates check constraint "student_age_check"` 오류로 거부된다.

## 3. 릴레이션의 특성

이 절에서는 어떤 표가 릴레이션이 되려면 지켜야 하는 네 가지 성질을 본다. 엑셀 시트는 아무렇게나 적어도 되지만, 릴레이션은 이 규칙을 지켜야 한다.

- <strong>튜플의 유일성</strong>: 릴레이션 내에 동일한 튜플이 두 개 이상 존재할 수 없다.
- <strong>튜플의 무순서성</strong>: 튜플 간에 순서는 의미가 없다.
- <strong>속성의 무순서성</strong>: 속성 간에 순서는 의미가 없다.
- <strong>속성값의 원자성</strong>: 각 속성값은 더 이상 분해할 수 없는 원자값(Atomic Value)이어야 한다.

하나씩 풀면 다음과 같다.

- 튜플의 유일성: 릴레이션은 수학의 집합이고, 집합에는 같은 원소가 두 번 들어가지 않는다. 그래서 모든 값이 똑같은 학생 행이 두 줄 있을 수 없다. 이 성질 덕분에 "행을 구별하는 기준(키)"이 항상 존재한다(4절).
- 튜플의 무순서성: 김민준이 첫 줄에 있든 셋째 줄에 있든 같은 릴레이션이다. 순서가 필요하면 조회할 때 정렬해서 본다.
- 속성의 무순서성: `name`이 둘째 열이든 넷째 열이든 같은 릴레이션이다. 속성은 위치가 아니라 이름으로 구별한다.
- 속성값의 원자성: 한 칸에 값 하나만 넣는다. 전화번호 칸에 `010-1111-2222, 010-3333-4444`처럼 두 번호를 넣으면 원자값이 아니다. 이런 표를 원자값만 갖도록 고치는 것이 [10장 정규화](/study/database/10-normalization)의 제1정규형이다.

::: warning SQL 테이블은 릴레이션과 조금 다르다
실제 SQL 테이블은 위 성질을 완전히 지키지 않는다.
- 기본 키나 UNIQUE 제약이 없으면 같은 행이 여러 번 들어간다(아래 실행 결과).
- 행에 순서가 없는 것은 같다. SQL도 `ORDER BY` 없이 조회한 결과의 순서를 보장하지 않는다.
- 컬럼에는 순서가 있다. `SELECT *`는 테이블을 만들 때 정한 컬럼 순서대로 결과를 내고, `INSERT INTO ... VALUES (...)`도 그 순서로 값을 받는다.
- 값이 없음을 뜻하는 NULL이 있다. NULL은 5절에서 자세히 본다.
:::

키가 없는 테이블에 같은 행을 두 번 넣어 보자.

```sql
CREATE TABLE memo (writer VARCHAR(20), content VARCHAR(100));
INSERT INTO memo VALUES ('김민준', '과제 제출 완료');
INSERT INTO memo VALUES ('김민준', '과제 제출 완료');
SELECT * FROM memo;
```

| writer | content |
|---|---|
| 김민준 | 과제 제출 완료 |
| 김민준 | 과제 제출 완료 |

두 행은 완전히 같아서, 나중에 "둘 중 하나만 지우기"를 할 방법도 마땅치 않다. 그래서 실무에서는 모든 테이블에 기본 키를 둔다. 기본 키가 있으면 튜플의 유일성이 DBMS 차원에서 지켜진다.

## 4. 키: 행을 하나로 짚어 내는 기준

이 절에서는 키가 무엇인지, 그리고 한 테이블에서 슈퍼 키부터 기본 키까지 어떻게 좁혀 가는지 한 예제로 따라간다.

키(Key)는 릴레이션에서 특정 튜플을 유일하게 식별하거나, 다른 릴레이션과의 연관 관계를 표현하기 위해 사용하는 속성(또는 속성의 집합)이다.

주민등록번호나 학번을 떠올리면 쉽다. 이름은 겹칠 수 있지만 학번은 학생마다 다르므로, 학번만 알면 학생 한 명을 정확히 찾는다. 키를 판단하는 기준은 두 가지다.

- 유일성(uniqueness): 키 값이 같은 튜플이 둘 이상 없다.
- 최소성(minimality): 키를 이루는 속성 중 하나라도 빼면 유일성이 깨진다. 군더더기 속성이 없다는 뜻이다.

### 예제 테이블

2절의 STUDENT를 다시 쓴다. 학번(`student_id`)과 이메일(`email`)은 학교가 학생마다 다르게 발급한다고 하자.

| student_id | email | name | major | age |
|---|---|---|---|---|
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 |
| 2024002 | sy.lee@univ.ac.kr | 이서연 | 경영학 | 20 |
| 2024003 | minjun@univ.ac.kr | 김민준 | 수학 | 23 |
| 2024004 | jw.choi@univ.ac.kr | 최지우 | 컴퓨터공학 | 22 |

### 1단계: 슈퍼 키

<strong>슈퍼 키(Super Key)</strong>는 튜플을 유일하게 식별할 수 있는 속성 또는 속성의 집합이다. 불필요한 속성이 포함될 수 있다. 예를 들어 `{학번}`, `{학번, 이름}`, `{학번, 이름, 학과}` 모두 슈퍼 키가 될 수 있다.

STUDENT에서 슈퍼 키를 찾아보자. 학번(`student_id`)은 학생마다 다르므로 `{student_id}`는 슈퍼 키다. 여기에 아무 속성이나 더한 `{student_id, name}`, `{student_id, name, major}`도 여전히 행을 하나로 짚으므로 슈퍼 키다. 이메일도 학생마다 다르므로 `{email}`과 `{email, age}`도 슈퍼 키다.

반대로 `{name}`은 슈퍼 키가 아니다. 김민준이 두 명이기 때문이다. 이름이 겹치는지는 SQL로 확인할 수 있다(`GROUP BY`는 [7장](/study/database/07-aggregation)에서 배운다).

```sql
SELECT name, COUNT(*) AS cnt
FROM student
GROUP BY name
HAVING COUNT(*) > 1;
```

| name | cnt |
|---|---|
| 김민준 | 2 |

여기서 중요한 함정이 있다. `{name, major}`는 지금 데이터만 보면 겹치는 쌍이 없다(김민준-컴퓨터공학, 김민준-수학처럼 모두 다르다). 그래도 슈퍼 키가 아니다. 내년에 컴퓨터공학과에 김민준이 또 입학할 수 있기 때문이다. 키는 지금 들어 있는 데이터가 아니라 "앞으로도 절대 겹치지 않는다"는 업무 규칙으로 정한다.

속성 5개로 만들 수 있는 조합은 빈 집합을 빼면 31가지다. 그중 `student_id`나 `email`을 하나라도 포함한 조합 24가지가 슈퍼 키이고, 나머지 7가지(`name`, `major`, `age`로만 만든 조합)는 슈퍼 키가 아니다.

### 2단계: 후보 키

<strong>후보 키(Candidate Key)</strong>는 슈퍼 키 중에서 최소성을 만족하는 키다. 즉, 어떤 속성도 제거하면 유일성이 깨지는 키다. 하나의 릴레이션에 여러 후보 키가 존재할 수 있다.

슈퍼 키 24가지에서 군더더기를 덜어 낸다. `{student_id, name}`에서 `name`을 빼도 `{student_id}`만으로 유일하므로, `{student_id, name}`은 최소가 아니다. 이렇게 덜어 내면 더는 뺄 것이 없는 키 두 개가 남는다.

- `{student_id}`
- `{email}`

이 둘이 STUDENT의 후보 키다. 후보 키가 꼭 속성 하나일 필요는 없다. 6절의 수강 테이블처럼 `{student_id, course_id}` 두 속성을 묶어야 비로소 유일해지는 후보 키도 있다. 이렇게 여러 속성으로 된 키를 복합 키(composite key)라고 한다.

### 3단계: 기본 키

<strong>기본 키(Primary Key, PK)</strong>는 후보 키 중에서 데이터베이스 설계자가 선택한 키다. 기본 키는 NULL 값을 가질 수 없고(개체 무결성), 유일해야 한다. 릴레이션당 하나만 지정한다.

후보 키가 둘 이상이면 하나를 대표로 고른다. 고르는 기준은 대략 다음과 같다.

- 값이 바뀌지 않는다. 기본 키가 바뀌면 그 값을 가리키는 다른 테이블의 외래 키까지 모두 바꿔야 한다.
- 항상 값이 있다. NULL이 될 수 있는 속성은 기본 키가 될 수 없다.
- 짧고 단순하다. 기본 키는 다른 테이블에 외래 키로 복사되고 인덱스에도 들어가므로 짧을수록 좋다.
- 개인정보가 아니다. 주민등록번호처럼 민감한 값은 여기저기 복사되면 안 된다.

이메일은 학생이 바꿀 수 있으므로, STUDENT의 기본 키로는 학번 `{student_id}`를 고른다.

### 4단계: 대체 키

<strong>대체 키(Alternate Key)</strong>는 후보 키 중에서 기본 키로 선택되지 않은 나머지 키다. UNIQUE 제약으로 구현되는 경우가 많다.

STUDENT에서는 `{email}`이 대체 키다. 기본 키는 아니어도 여전히 겹치면 안 되므로 UNIQUE 제약을 걸어 중복을 막는다.

### 외래 키

<strong>외래 키(Foreign Key, FK)</strong>는 다른 릴레이션의 기본 키를 참조하는 속성이다. 참조 무결성(Referential Integrity)을 유지하기 위해 사용한다. 외래 키의 값은 참조하는 릴레이션의 기본 키 값에 존재하거나 NULL이어야 한다.

수강 신청을 담는 ENROLLMENT 테이블에는 학생의 이름 대신 학번 `student_id`를 적는다. 이 `student_id`는 STUDENT의 기본 키를 가리키는 외래 키다. 외래 키 덕분에 ENROLLMENT에는 STUDENT에 실제로 있는 학번만 들어올 수 있다. 외래 키가 기본 키가 아닌 UNIQUE 키를 가리키게 할 수도 있다. 다만 유일성이 보장되지 않은 컬럼을 참조하는 외래 키는 만들 수 없다. PostgreSQL 18.6은 `there is no unique constraint matching given keys` 오류로 막고, MySQL 8.4.13도 기본 설정(`restrict_fk_on_non_standard_key`가 `ON`)에서 `Missing unique key` 오류로 막는다. 예전 MySQL은 고유하지 않은 인덱스 컬럼도 참조하게 허용했는데, 표준에 없는 확장이라 지금은 쓰지 않을 기능으로 분류되어 있다.

### 키 간의 관계

지금까지의 과정을 한 그림으로 모으면 다음과 같다. 속성 조합 전체에서 유일성을 만족하는 것이 슈퍼 키, 그중 최소성까지 만족하는 것이 후보 키, 후보 키 중 대표가 기본 키이고 나머지가 대체 키다. 외래 키는 다른 테이블에서 이 기본 키를 가리킨다.

![키를 좁혀 가는 겹친 상자 그림. 가장 바깥은 속성 조합 전체 31가지이고, {name}, {major}, {name, major, age} 같은 조합은 값이 겹칠 수 있어 키가 아니다. 그 안의 슈퍼 키(유일성 만족, 24가지)에는 {student_id, name}, {email, age}, {student_id, email} 등이 있다. 그 안의 후보 키(유일성과 최소성)는 두 개로, 대체 키 {email}(UNIQUE 제약)과 기본 키 {student_id}(PRIMARY KEY)다. 오른쪽 enrollment 테이블의 student_id 컬럼이 외래 키로 기본 키를 가리킨다](/images/study-database/02-key-narrowing-light.png)
![키를 좁혀 가는 겹친 상자 그림. 가장 바깥은 속성 조합 전체 31가지이고, {name}, {major}, {name, major, age} 같은 조합은 값이 겹칠 수 있어 키가 아니다. 그 안의 슈퍼 키(유일성 만족, 24가지)에는 {student_id, name}, {email, age}, {student_id, email} 등이 있다. 그 안의 후보 키(유일성과 최소성)는 두 개로, 대체 키 {email}(UNIQUE 제약)과 기본 키 {student_id}(PRIMARY KEY)다. 오른쪽 enrollment 테이블의 student_id 컬럼이 외래 키로 기본 키를 가리킨다](/images/study-database/02-key-narrowing-dark.png)

### SQL로 키 선언하기

지금까지 고른 키를 SQL로 선언한다. 기본 키는 `PRIMARY KEY`, 대체 키는 `UNIQUE`, 도메인은 타입과 `CHECK`로 적는다. 아래 SQL은 MySQL과 PostgreSQL에서 똑같이 동작한다(문법은 [3장](/study/database/03-ddl-dcl)에서 자세히 배운다).

```sql
CREATE TABLE student (
  student_id INT          PRIMARY KEY,
  email      VARCHAR(100) NOT NULL UNIQUE,
  name       VARCHAR(50)  NOT NULL,
  major      VARCHAR(50),
  age        INT CHECK (age BETWEEN 15 AND 100)
);

INSERT INTO student VALUES
  (2024001, 'mj.kim@univ.ac.kr',  '김민준', '컴퓨터공학', 21),
  (2024002, 'sy.lee@univ.ac.kr',  '이서연', '경영학',     20),
  (2024003, 'minjun@univ.ac.kr',  '김민준', '수학',       23),
  (2024004, 'jw.choi@univ.ac.kr', '최지우', '컴퓨터공학', 22);
```

이제 규칙을 어기는 행을 넣어 보면 DBMS가 거부한다. MySQL 8.4.13에서 실행한 결과다.

```sql
-- 1) 이미 있는 학번 (기본 키 중복)
INSERT INTO student VALUES (2024001, 'new@univ.ac.kr', '정하은', '경영학', 19);
-- 2) 학번 없음 (기본 키에 NULL)
INSERT INTO student VALUES (NULL, 'new@univ.ac.kr', '정하은', '경영학', 19);
-- 3) 이미 있는 이메일 (대체 키 중복)
INSERT INTO student VALUES (2024005, 'sy.lee@univ.ac.kr', '정하은', '경영학', 19);
-- 4) 나이 7 (도메인 위반)
INSERT INTO student VALUES (2024005, 'ha.jung@univ.ac.kr', '정하은', '경영학', 7);
```

```text
ERROR 1062 (23000): Duplicate entry '2024001' for key 'student.PRIMARY'
ERROR 1048 (23000): Column 'student_id' cannot be null
ERROR 1062 (23000): Duplicate entry 'sy.lee@univ.ac.kr' for key 'student.email'
ERROR 3819 (HY000): Check constraint 'student_chk_1' is violated.
```

네 행 모두 거부되어 테이블에는 처음 네 행만 남는다. PostgreSQL 18.6에서도 같은 순서로 `duplicate key value violates unique constraint "student_pkey"`, `null value in column "student_id" of relation "student" violates not-null constraint`, `duplicate key value violates unique constraint "student_email_key"`, `new row for relation "student" violates check constraint "student_age_check"` 오류가 난다.

### 기본 키와 UNIQUE의 차이

기본 키와 UNIQUE는 둘 다 중복을 막아서 자주 비교된다.

| 구분 | 기본 키(PRIMARY KEY) | UNIQUE |
|---|---|---|
| NULL | 허용하지 않는다. 기본 키 컬럼은 자동으로 NOT NULL이 된다 | 허용한다 |
| NULL 여러 개 | 해당 없음 | MySQL과 PostgreSQL은 여러 행이 NULL이어도 된다. SQL Server는 NULL을 하나만 허용한다 |
| 테이블당 개수 | 하나 | 여러 개 |
| 의미 | 행의 대표 식별자 | 겹치면 안 되는 다른 후보 키(대체 키) |
| 외래 키의 참조 대상 | 된다(가장 흔하다) | 된다 |
| MySQL(InnoDB) 저장 | 클러스터드 인덱스. 행 자체가 기본 키 순서로 저장된다 | 세컨더리 인덱스(보조 인덱스) |

UNIQUE의 NULL 처리는 실제로 확인했다. `phone VARCHAR(20) UNIQUE` 컬럼에 NULL인 행 두 개를 넣으면 MySQL 8.4.13과 PostgreSQL 18.6 모두 받아들이고, 같은 전화번호를 두 번 넣으면 거부한다. NULL은 "모르는 값"이라 서로 같다고 보지 않기 때문이다. PostgreSQL은 15 버전부터 `UNIQUE NULLS NOT DISTINCT`라고 쓰면 NULL도 하나만 받게 할 수 있다.

InnoDB의 저장 방식도 알아 두면 좋다. InnoDB는 기본 키로 클러스터드 인덱스를 만든다. 기본 키가 없으면 모든 컬럼이 NOT NULL인 첫 번째 UNIQUE 인덱스를 대신 쓰고, 그것도 없으면 숨은 행 ID 컬럼으로 `GEN_CLUST_INDEX`라는 클러스터드 인덱스를 만든다. 클러스터드 인덱스와 기본 키 타입 고르기는 [13장](/study/database/13-index-structure)에서 다룬다.

### 자연 키와 대리 키

기본 키로 쓸 값을 어디서 가져오느냐에 따라 두 가지로 나눈다.

- 자연 키(natural key): 업무에 원래 있는 값이다. 학번, 이메일, 사업자등록번호가 그 예다. 뜻이 있어 알아보기 쉽지만, 업무 규칙이 바뀌면 값이 바뀌거나 겹칠 수 있다.
- 대리 키(surrogate key): 기본 키로 쓰려고 따로 만든 의미 없는 번호다. MySQL의 `AUTO_INCREMENT`, PostgreSQL의 `GENERATED ... AS IDENTITY`로 1, 2, 3처럼 자동으로 붙인다. 바뀔 일이 없어 안정적이다.

실무에서는 대리 키를 기본 키로 쓰고, 자연 키에는 UNIQUE를 거는 설계가 흔하다. 어느 쪽을 고를지는 [11장 데이터 모델링](/study/database/11-data-modeling)에서 더 본다.

## 5. 무결성 제약: 잘못된 데이터를 막는 규칙

키를 정했으면 DBMS가 그 키를 지키게 해야 한다. 이 절에서는 DBMS가 검사하는 무결성 제약을 종류별로 보고, 특히 NULL과 외래 키를 자세히 본다.

무결성(integrity)은 데이터가 정확하고 서로 모순이 없는 상태다. 무결성 제약 조건(integrity constraint)은 이 상태를 깨는 데이터가 들어오지 못하게 DBMS가 검사하는 규칙이다. 규칙을 애플리케이션 코드에만 두면 다른 프로그램이나 사람이 직접 넣은 데이터는 검사를 피해 간다. DB에 제약을 걸면 누가 넣든 같은 규칙이 지켜진다.

| 종류 | 규칙 | SQL 구현 |
|---|---|---|
| 개체 무결성(Entity Integrity) | 기본 키는 NULL일 수 없고 중복될 수 없다 | `PRIMARY KEY` |
| 참조 무결성(Referential Integrity) | 외래 키 값은 참조 대상에 있는 값이거나 NULL이다 | `FOREIGN KEY ... REFERENCES` |
| 도메인 무결성(Domain Integrity) | 속성 값은 정해진 도메인(타입, 범위, 형식) 안에 있다 | 데이터 타입, `CHECK`, `NOT NULL`, `DEFAULT` |
| 키 무결성(Key Integrity) | 한 릴레이션에 같은 키 값을 가진 튜플이 둘 이상 없다 | `PRIMARY KEY`, `UNIQUE` |
| 사용자 정의 무결성 | 업무 규칙을 따른다. 예: 잔액은 0 이상, 종료일은 시작일 이후 | `CHECK`, 트리거([9장](/study/database/09-db-objects)) |

시험에서는 이 밖에 NULL 무결성(특정 속성은 NULL이면 안 된다), 고유 무결성(특정 속성 값은 서로 달라야 한다)을 따로 들기도 한다. 각각 `NOT NULL`과 `UNIQUE`에 해당한다.

### 개체 무결성과 NULL

NULL은 "값이 없음" 또는 "아직 모름"을 나타내는 표시다. 0이나 빈 문자열('')과 다르다. 나이가 0인 것과 나이를 모르는 것은 다른 사실이기 때문이다.

NULL의 가장 큰 특징은 다른 값과 비교할 수 없다는 점이다. NULL끼리 같은지 물어도 참이 나오지 않는다.

```sql
SELECT NULL = NULL AS eq, NULL IS NULL AS is_null;
```

| eq | is_null |
|---|---|
| NULL | 1 |

`NULL = NULL`의 결과는 참(1)이 아니라 NULL(알 수 없음)이다. NULL인지 확인하려면 `IS NULL`을 쓴다. 이 결과는 MySQL 8.4.13에서 실행한 것이다(MySQL은 참을 1로 보인다).

기본 키에 NULL을 허용하지 않는 이유가 여기서 나온다. 기본 키가 NULL인 행이 둘 있으면 두 행이 같은 학생인지 다른 학생인지 알 수 없고, 다른 테이블이 외래 키로 그 행을 가리킬 수도 없다. 그래서 기본 키는 반드시 값이 있고(NOT NULL) 겹치지 않아야(UNIQUE) 한다. 이것이 개체 무결성이다. 복합 기본 키라면 구성하는 모든 컬럼에 같은 규칙이 적용된다.

### 참조 무결성

외래 키가 엉뚱한 값을 가리키면, 예를 들어 없는 부서에 소속된 직원이 생기면 데이터가 서로 모순된다. 참조 무결성은 이것을 막는 규칙이다. 직원(employee) 테이블의 `dept_id`가 부서(department) 테이블의 기본 키 `dept_id`를 가리키는 예로 보자. 가리키는 쪽(employee)을 자식 테이블, 가리켜지는 쪽(department)을 부모 테이블이라고 한다.

```sql
CREATE TABLE department (
  dept_id   INT         PRIMARY KEY,
  dept_name VARCHAR(50) NOT NULL
);

CREATE TABLE employee (
  emp_id  INT         PRIMARY KEY,
  name    VARCHAR(50) NOT NULL,
  dept_id INT,
  FOREIGN KEY (dept_id) REFERENCES department (dept_id)
);

INSERT INTO department VALUES (10, '개발팀'), (20, '영업팀');
INSERT INTO employee VALUES
  (1, '한도윤', 10), (2, '윤서아', 10), (3, '오지훈', 20), (4, '신유나', NULL);
```

| emp_id | name | dept_id |
|---|---|---|
| 1 | 한도윤 | 10 |
| 2 | 윤서아 | 10 |
| 3 | 오지훈 | 20 |
| 4 | 신유나 | NULL |

4번 신유나 씨처럼 외래 키가 NULL인 것은 허용된다. "아직 부서가 정해지지 않았다"는 뜻이다. 부서가 꼭 있어야 한다면 `dept_id`에 `NOT NULL`을 더 건다.

![참조 무결성 그림. 자식 테이블 employee(emp_id, name, dept_id)의 행 1 한도윤 10, 2 윤서아 10, 3 오지훈 20이 부모 테이블 department(dept_id, dept_name)의 10 개발팀, 20 영업팀을 외래 키로 가리킨다. 4 신유나의 dept_id는 NULL로, 아직 부서가 없어 허용된다. 새로 넣으려는 행 5 강태오 99는 부서 99가 없어 거부되고, 직원이 참조 중인 부서 10을 지우려는 시도도 거부된다](/images/study-database/02-referential-integrity-light.png)
![참조 무결성 그림. 자식 테이블 employee(emp_id, name, dept_id)의 행 1 한도윤 10, 2 윤서아 10, 3 오지훈 20이 부모 테이블 department(dept_id, dept_name)의 10 개발팀, 20 영업팀을 외래 키로 가리킨다. 4 신유나의 dept_id는 NULL로, 아직 부서가 없어 허용된다. 새로 넣으려는 행 5 강태오 99는 부서 99가 없어 거부되고, 직원이 참조 중인 부서 10을 지우려는 시도도 거부된다](/images/study-database/02-referential-integrity-dark.png)

참조 무결성을 깨는 두 가지 시도를 해 본다.

```sql
-- 1) 없는 부서 99에 직원 넣기
INSERT INTO employee VALUES (5, '강태오', 99);
-- 2) 직원이 남아 있는 부서 10 지우기
DELETE FROM department WHERE dept_id = 10;
```

MySQL 8.4.13의 결과다.

```text
ERROR 1452 (23000): Cannot add or update a child row: a foreign key constraint fails (`d01`.`employee`, CONSTRAINT `employee_ibfk_1` FOREIGN KEY (`dept_id`) REFERENCES `department` (`dept_id`))
ERROR 1451 (23000): Cannot delete or update a parent row: a foreign key constraint fails (`d01`.`employee`, CONSTRAINT `employee_ibfk_1` FOREIGN KEY (`dept_id`) REFERENCES `department` (`dept_id`))
```

PostgreSQL 18.6은 각각 `Key (dept_id)=(99) is not present in table "department".`, `Key (dept_id)=(10) is still referenced from table "employee".`라고 이유를 알려 준다. 오류 메시지의 `employee_ibfk_1`은 MySQL이 외래 키 제약에 자동으로 붙인 이름이고, `d01`은 검증에 쓴 데이터베이스 이름이다.

### 부모 행을 지울 때: 참조 동작

부모 행을 지우거나 기본 키 값을 바꿀 때 자식 행을 어떻게 할지는 외래 키에 `ON DELETE`, `ON UPDATE`로 정한다. 이것을 참조 동작(referential action)이라고 한다.

| 참조 동작 | 부모 행을 지우면 | MySQL(InnoDB) | PostgreSQL |
|---|---|---|---|
| `NO ACTION` | 자식이 있으면 거부한다. 아무것도 적지 않았을 때의 기본값이다 | 지원(RESTRICT와 같다) | 지원(기본값) |
| `RESTRICT` | 자식이 있으면 즉시 거부한다 | 지원 | 지원 |
| `CASCADE` | 자식 행도 함께 지운다 | 지원 | 지원 |
| `SET NULL` | 자식의 외래 키를 NULL로 바꾼다 | 지원 | 지원 |
| `SET DEFAULT` | 자식의 외래 키를 컬럼 기본값으로 바꾼다 | 지원하지 않는다 | 지원 |

실제로 확인한 동작은 다음과 같다.

- `ON DELETE CASCADE`로 만든 자식 테이블에서는 부모 부서를 지우자 그 부서의 직원 행이 함께 지워졌다(MySQL 8.4.13).
- `ON DELETE SET NULL`에서는 부모 부서를 지우자 자식 행의 `dept_id`가 NULL로 바뀌었다(MySQL 8.4.13).
- `ON DELETE SET DEFAULT`는 PostgreSQL 18.6에서 부모를 지우자 자식의 `dept_id`가 기본값 20으로 바뀌었다. MySQL 문서는 InnoDB가 이 정의를 거부한다고 적고 있는데, 8.4.13에서 실행해 보면 테이블은 만들어지지만 부모 행을 지울 때 RESTRICT처럼 오류가 난다. 어느 쪽이든 MySQL에서는 쓸 수 없다.

`CASCADE`는 편하지만 위험하다. 부서 하나를 지우는 실수가 직원, 직원의 근태, 근태의 결재 기록으로 줄줄이 퍼질 수 있다. 그래서 중요한 데이터에는 기본값(거부)을 두고, 지우는 순서를 코드에서 명시하는 경우가 많다. 실무에서는 행을 실제로 지우지 않고 "삭제됨" 표시만 하는 방법도 쓴다([DB 성능 최적화 5장 Soft Delete](/study/db-optimization/05-soft-delete)).

::: warning 외래 키를 쓸 때 DBMS마다 다른 점
- 인덱스: MySQL은 외래 키 컬럼에 쓸 만한 인덱스가 없으면 자동으로 만든다. 위 예에서 `SHOW CREATE TABLE employee`를 보면 `KEY dept_id (dept_id)`가 생겨 있다. PostgreSQL은 자동으로 만들지 않으므로(위 예에서 `employee`에는 기본 키 인덱스만 있다), 부모 행을 지우거나 조인할 때 느리지 않게 하려면 직접 만든다.
- 컬럼 옆에 쓴 REFERENCES: `dept_id INT REFERENCES department (dept_id)`처럼 컬럼 정의 안에 쓰는 표준 문법을 MySQL은 읽기만 하고 무시한다. MySQL 8.4.13에서 이렇게 만든 테이블에는 외래 키가 생기지 않았고, 없는 고객 번호를 가진 행이 그대로 들어갔다. MySQL에서는 반드시 `FOREIGN KEY (...) REFERENCES ...` 절을 따로 쓴다. PostgreSQL은 두 문법을 모두 지원한다.
- 잠금: InnoDB는 외래 키를 검사할 때 확인하는 부모 행에 공유 락(S 락)을 건다. 자식 행을 많이 쓰는 시스템에서는 이 락이 경합의 원인이 되기도 한다([20장](/study/database/20-lock-mvcc)).
:::

### 도메인 무결성과 CHECK의 함정

도메인 무결성은 데이터 타입, `NOT NULL`, `CHECK`, `DEFAULT`로 지킨다. 4절에서 나이 7을 넣자 `CHECK (age BETWEEN 15 AND 100)` 위반으로 거부된 것이 그 예다.

`CHECK`에는 함정이 하나 있다. `CHECK`는 조건의 결과가 거짓(FALSE)일 때만 거부하고, 결과가 알 수 없음(UNKNOWN)이면 통과시킨다. 나이에 NULL을 넣으면 `NULL BETWEEN 15 AND 100`의 결과가 알 수 없음이 되어 그대로 저장된다. 값이 꼭 있어야 한다면 `NOT NULL`을 함께 건다. MySQL은 8.0.16부터 `CHECK`를 실제로 검사한다. 그보다 오래된 버전은 `CHECK`를 읽기만 하고 무시했으므로, 옛 자료를 볼 때 주의한다.

## 6. 관계: 테이블과 테이블을 잇는 선

지금까지는 테이블 하나를 봤다. 이 절에서는 테이블과 테이블 사이의 연결, 곧 관계(relationship)를 유형별로 보고 테이블로 옮기는 법을 익힌다.

관계(Relationship)는 두 개 이상의 개체(Entity) 사이의 연관성을 나타낸다. 관계의 유형은 두 개체 집합 사이에 존재하는 대응 수(Cardinality Ratio)에 따라 구분한다.

개체(entity)는 학생, 강좌, 부서처럼 데이터로 관리하려는 대상이다. 개체 하나가 보통 테이블 하나가 된다. 대응 수는 "한쪽의 하나가 다른 쪽의 몇 개와 이어지는가"를 뜻한다.

### 관계의 유형

<strong>1:1 (일대일)</strong>: 한 개체가 다른 개체와 정확히 하나씩 대응한다. 예: 사람과 여권(한 사람은 하나의 여권을 가진다). 실제로는 여권이 없는 사람도 있고 나라에 따라 여권을 둘 가질 수도 있으니, 여기서는 "한 사람에게 유효한 여권은 하나"라고 가정한 예다. 실무에서는 회원과 회원 상세 정보처럼 한 대상을 두 테이블로 나눈 경우가 흔하다.

<strong>1:N (일대다)</strong>: 한 개체가 여러 개체와 대응한다. 예: 부서와 직원(한 부서에 여러 직원이 속한다). 반대로 보면 직원 한 명은 부서 하나에만 속한다.

<strong>N:M (다대다)</strong>: 여러 개체가 여러 개체와 대응한다. 예: 학생과 강좌(한 학생은 여러 강좌를 수강하고, 한 강좌에는 여러 학생이 수강한다).

![관계의 대응 수 세 가지. 1:1 사람과 여권: 민준-여권 A, 서연-여권 B, 지우-여권 C가 하나씩 이어진다. 1:N 부서와 직원: 개발팀이 한도윤, 윤서아와, 영업팀이 오지훈과 이어진다. N:M 학생과 강좌: 2024001이 데이터베이스, 운영체제, 통계학과, 2024002가 데이터베이스와, 2024003이 데이터베이스, 통계학과 이어져 선이 서로 엇갈린다](/images/study-database/02-cardinality-ratio-light.png)
![관계의 대응 수 세 가지. 1:1 사람과 여권: 민준-여권 A, 서연-여권 B, 지우-여권 C가 하나씩 이어진다. 1:N 부서와 직원: 개발팀이 한도윤, 윤서아와, 영업팀이 오지훈과 이어진다. N:M 학생과 강좌: 2024001이 데이터베이스, 운영체제, 통계학과, 2024002가 데이터베이스와, 2024003이 데이터베이스, 통계학과 이어져 선이 서로 엇갈린다](/images/study-database/02-cardinality-ratio-dark.png)

관계에는 대응 수 말고 선택성(optionality)도 있다. "직원은 반드시 부서에 속해야 하는가(필수), 부서 없이도 있을 수 있는가(선택)"를 정하는 것이다. 5절의 신유나 씨처럼 외래 키에 NULL을 허용하면 선택 관계, `NOT NULL`을 걸면 필수 관계가 된다. 7절의 Crow's Foot 표기는 대응 수와 선택성을 함께 그린다.

### 관계를 테이블로 옮기는 법

관계형 데이터베이스에서 관계는 외래 키로 표현한다. 유형마다 외래 키를 두는 자리가 다르다.

| 유형 | 테이블로 옮기는 법 | 예 |
|---|---|---|
| 1:1 | 한쪽 테이블에 외래 키를 두고, 그 외래 키에 UNIQUE를 건다(또는 두 테이블이 같은 기본 키를 쓴다) | `member_detail.member_id`가 `member.member_id`를 가리키고 UNIQUE |
| 1:N | N쪽(여러 개인 쪽) 테이블에 외래 키를 둔다 | `employee.dept_id`가 `department.dept_id`를 가리킨다 |
| N:M | 연결 테이블을 새로 만들고, 양쪽 기본 키를 외래 키로 둔다 | `enrollment(student_id, course_id)` |

1:N에서 외래 키를 N쪽에 두는 이유는 한 칸에 값 하나만 넣는 원자성 때문이다. 부서 테이블에 직원 번호를 넣으려면 한 칸에 여러 번호를 넣어야 하지만, 직원 테이블에 부서 번호를 넣으면 행마다 값이 하나다.

::: tip
N:M 관계는 관계형 데이터베이스에서 직접 구현할 수 없다. 중간에 <strong>연결</strong>테이블(Junction Table)을 두어 두 개의 1:N 관계로 분해한다.
:::

### N:M을 연결 테이블로 풀기

학생과 강좌의 N:M을 실제로 테이블로 옮긴다. 강좌 테이블과, 둘을 잇는 수강(enrollment) 테이블을 만든다. 학생 테이블은 4절의 `student`다.

```sql
CREATE TABLE course (
  course_id INT         PRIMARY KEY,
  title     VARCHAR(50) NOT NULL,
  credits   INT
);

CREATE TABLE enrollment (
  student_id INT,
  course_id  INT,
  grade      CHAR(2),
  PRIMARY KEY (student_id, course_id),
  FOREIGN KEY (student_id) REFERENCES student (student_id),
  FOREIGN KEY (course_id)  REFERENCES course (course_id)
);

INSERT INTO course VALUES (101, '데이터베이스', 3), (102, '운영체제', 3), (103, '통계학', 2);
INSERT INTO enrollment VALUES
  (2024001, 101, 'A+'), (2024001, 102, 'B0'), (2024001, 103, 'A0'),
  (2024002, 101, 'B+'),
  (2024003, 101, 'A0'), (2024003, 103, 'B+');
```

- `PRIMARY KEY (student_id, course_id)`: 두 컬럼을 묶은 복합 기본 키다. 같은 학생이 같은 강좌를 두 번 신청하는 것을 막는다.
- `FOREIGN KEY` 두 개: 수강 행은 실제로 있는 학생과 실제로 있는 강좌만 가리킬 수 있다.
- `grade`: 성적은 학생 혼자의 속성도, 강좌 혼자의 속성도 아니다. "이 학생이 이 강좌에서 받은 것"이라 관계 자체의 속성이므로 연결 테이블에 둔다.

`course`와 `enrollment`에 들어간 데이터는 다음과 같다.

| course_id | title | credits |
|---|---|---|
| 101 | 데이터베이스 | 3 |
| 102 | 운영체제 | 3 |
| 103 | 통계학 | 2 |

![N:M을 연결 테이블로 푼 그림. 가운데 enrollment(연결 테이블)에는 (2024001, 101, A+), (2024001, 102, B0), (2024001, 103, A0), (2024002, 101, B+), (2024003, 101, A0), (2024003, 103, B+) 여섯 행이 있고, student_id와 course_id를 묶은 것이 복합 기본 키다. enrollment.student_id는 외래 키로 왼쪽 student 테이블(2024001 김민준, 2024002 이서연, 2024003 김민준, 2024004 최지우)을, enrollment.course_id는 외래 키로 오른쪽 course 테이블(101 데이터베이스, 102 운영체제, 103 통계학)을 가리킨다](/images/study-database/02-junction-table-light.png)
![N:M을 연결 테이블로 푼 그림. 가운데 enrollment(연결 테이블)에는 (2024001, 101, A+), (2024001, 102, B0), (2024001, 103, A0), (2024002, 101, B+), (2024003, 101, A0), (2024003, 103, B+) 여섯 행이 있고, student_id와 course_id를 묶은 것이 복합 기본 키다. enrollment.student_id는 외래 키로 왼쪽 student 테이블(2024001 김민준, 2024002 이서연, 2024003 김민준, 2024004 최지우)을, enrollment.course_id는 외래 키로 오른쪽 course 테이블(101 데이터베이스, 102 운영체제, 103 통계학)을 가리킨다](/images/study-database/02-junction-table-dark.png)

"누가 어떤 강좌를 듣는가"는 세 테이블을 이어 읽는다(JOIN은 [5장](/study/database/05-join)에서 배운다).

```sql
SELECT e.student_id, s.name, c.title, e.grade
FROM enrollment e
JOIN student s ON s.student_id = e.student_id
JOIN course  c ON c.course_id  = e.course_id
ORDER BY e.student_id, e.course_id;
```

| student_id | name | title | grade |
|---|---|---|---|
| 2024001 | 김민준 | 데이터베이스 | A+ |
| 2024001 | 김민준 | 운영체제 | B0 |
| 2024001 | 김민준 | 통계학 | A0 |
| 2024002 | 이서연 | 데이터베이스 | B+ |
| 2024003 | 김민준 | 데이터베이스 | A0 |
| 2024003 | 김민준 | 통계학 | B+ |

이름이 같은 두 김민준(2024001, 2024003)이 학번으로 정확히 구별된다. 수강 테이블에 이름 대신 학번을 적은 덕분이다. 2024004 최지우는 수강 신청이 없어서 결과에 나오지 않는다.

## 7. ERD와 Crow's Foot 표기

테이블이 많아지면 글로 관계를 설명하기 어렵다. 이 절에서는 개체와 관계를 그림으로 그리는 ERD와, 가장 널리 쓰는 Crow's Foot 표기를 읽는 법을 본다.

ERD(Entity Relationship Diagram, 개체-관계 다이어그램)는 개체를 상자로, 관계를 선으로 그린 설계도다. 상자 안에는 속성을 적고, 선 끝의 기호로 대응 수와 선택성을 나타낸다. 선 끝 기호가 까마귀 발처럼 생겨서 Crow's Foot(까마귀 발) 표기라고 부른다.

### ERD 예시

아래는 부서(DEPARTMENT), 직원(EMPLOYEE), 강좌(COURSE), 수강(ENROLLMENT)의 ERD다. 직원이 사내 교육 강좌를 듣는 회사의 예다.

![ERD 예시. DEPARTMENT(int dept_id PK, string dept_name), EMPLOYEE(int emp_id PK, string name, int dept_id FK), COURSE(int course_id PK, string title, int credits), ENROLLMENT(int emp_id FK, int course_id FK, string grade) 네 엔터티가 있다. DEPARTMENT와 EMPLOYEE는 소속 관계로, DEPARTMENT 쪽은 정확히 하나, EMPLOYEE 쪽은 0 또는 다수다. EMPLOYEE와 COURSE 사이의 수강 관계는 양쪽 모두 0 또는 다수인 N:M이며 점선이다. EMPLOYEE와 ENROLLMENT, COURSE와 ENROLLMENT는 각각 등록 관계로, EMPLOYEE와 COURSE 쪽은 정확히 하나, ENROLLMENT 쪽은 0 또는 다수다](/images/study-database/02-erd-example-light.png)
![ERD 예시. DEPARTMENT(int dept_id PK, string dept_name), EMPLOYEE(int emp_id PK, string name, int dept_id FK), COURSE(int course_id PK, string title, int credits), ENROLLMENT(int emp_id FK, int course_id FK, string grade) 네 엔터티가 있다. DEPARTMENT와 EMPLOYEE는 소속 관계로, DEPARTMENT 쪽은 정확히 하나, EMPLOYEE 쪽은 0 또는 다수다. EMPLOYEE와 COURSE 사이의 수강 관계는 양쪽 모두 0 또는 다수인 N:M이며 점선이다. EMPLOYEE와 ENROLLMENT, COURSE와 ENROLLMENT는 각각 등록 관계로, EMPLOYEE와 COURSE 쪽은 정확히 하나, ENROLLMENT 쪽은 0 또는 다수다](/images/study-database/02-erd-example-dark.png)

그림을 읽는 법은 다음과 같다.

- 상자 하나가 엔터티(테이블) 하나다. 각 줄은 `타입 속성이름 키표시` 순서이고, PK는 기본 키, FK는 외래 키다.
- DEPARTMENT와 EMPLOYEE의 "소속" 선: 부서 쪽 끝은 "정확히 하나", 직원 쪽 끝은 "0 또는 다수"다. 직원은 반드시 부서 하나에 속하고, 부서에는 직원이 없을 수도 여럿일 수도 있다는 1:N이다.
- EMPLOYEE와 COURSE의 점선 "수강": 양쪽 모두 "0 또는 다수"인 N:M이다. 개념 설계에서는 이렇게 그리지만, 테이블로는 직접 만들 수 없다.
- 그래서 ENROLLMENT를 두어 N:M을 1:N 두 개(EMPLOYEE와 ENROLLMENT, COURSE와 ENROLLMENT의 "등록")로 나눴다. 6절의 연결 테이블과 같은 구조다.

### ERD 표기법 (Crow's Foot)

선 끝의 기호는 두 부분으로 읽는다. 엔터티에 붙은 안쪽 기호가 최대 개수(막대는 하나, 까마귀 발은 여럿)이고, 바깥쪽 기호가 최소 개수(원은 0, 막대는 1)다.

![Crow's Foot 끝 기호 네 가지. A에서 B로 가는 선의 B쪽 끝에 그린다. || 는 막대 두 개로 정확히 하나(필수), o| 는 원과 막대로 0 또는 하나(선택), |{ 는 막대와 까마귀 발로 하나 이상(필수, 다수), o{ 는 원과 까마귀 발로 0 또는 다수(선택, 다수)다](/images/study-database/02-crows-foot-light.png)
![Crow's Foot 끝 기호 네 가지. A에서 B로 가는 선의 B쪽 끝에 그린다. || 는 막대 두 개로 정확히 하나(필수), o| 는 원과 막대로 0 또는 하나(선택), |{ 는 막대와 까마귀 발로 하나 이상(필수, 다수), o{ 는 원과 까마귀 발로 0 또는 다수(선택, 다수)다](/images/study-database/02-crows-foot-dark.png)

ERD를 글자로 적는 도구(예: Mermaid의 erDiagram 문법)는 이 기호를 문자로 적는다. 관계를 표현하는 기호는 다음과 같다.

```
||--||   1 대 1 (양쪽 정확히 하나)
||--o{   1 대 다 (0 포함)
||--|{   1 대 다 (1 이상)
}o--o{   다 대 다

기호 해석:
  ||  정확히 하나 (필수)
  o|  0 또는 하나 (선택)
  |{  하나 이상 (필수, 다수)
  o{  0 또는 다수 (선택, 다수)
```

`||--o{`는 왼쪽 엔터티 쪽이 `||`(정확히 하나), 오른쪽 엔터티 쪽이 `o{`(0 또는 다수)라는 뜻이다. 위 ERD의 "DEPARTMENT `||--o{` EMPLOYEE"가 바로 이 모양이다. 왼쪽 끝에 붙는 기호는 방향이 뒤집혀 `}o`(0 또는 다수)처럼 적는다.

ERD는 Crow's Foot 말고도 마름모로 관계를 그리는 Chen 표기법 등 여러 방식이 있다. 요구사항에서 ERD를 그리고 테이블로 옮기는 전체 과정, 식별 관계와 비식별 관계 같은 설계 판단은 [11장 데이터 모델링](/study/database/11-data-modeling)에서 다룬다.

## 8. 관계 대수 (심화)

::: info 처음 읽는다면
이 절은 SQL의 이론적 바탕과 정보처리기사 시험에 필요한 세부다. 실무에서 SQL을 쓰는 데는 몰라도 되므로, 처음에는 건너뛰고 [3장](/study/database/03-ddl-dcl)으로 가도 된다. 다만 "σ는 WHERE, π는 SELECT 컬럼 목록"이라는 대응 하나는 알아 두면 좋다.
:::

관계 대수(Relational Algebra)는 릴레이션을 처리하기 위한 연산의 집합이다. 절차적 언어로, 원하는 결과를 얻기 위한 연산 과정을 명시한다.

덧셈이 숫자 둘을 받아 숫자 하나를 내듯, 관계 대수의 연산은 릴레이션을 받아 릴레이션을 낸다. 결과도 릴레이션이라 연산을 이어 붙일 수 있다. "절차적"이라는 말은 "먼저 이 행들을 고르고, 그다음 이 열만 남겨라"처럼 연산의 순서를 적는다는 뜻이다. 실제 DBMS의 옵티마이저도 SQL을 받으면 내부적으로 이런 연산의 조합(실행 계획)으로 바꿔 실행한다([14장](/study/database/14-execution-plan)).

이 절의 SQL 결과는 4절의 `student`와 6절의 `course`, `enrollment` 데이터로 SQLite 3.43에서 실행한 것이다. 관계 대수 식에서는 관례대로 릴레이션 이름을 대문자(STUDENT, ENROLLMENT)로 적는다. SQLite와 PostgreSQL은 따옴표 없는 테이블 이름의 대소문자를 가리지 않지만, 리눅스에서 도는 MySQL은 기본 설정에서 테이블 이름의 대소문자를 구분하므로 만든 이름 그대로(`student`) 써야 한다.

![관계 대수 연산 세 가지. 셀렉트: σ age>20 (STUDENT)는 네 행 중 나이가 20보다 큰 2024001 김민준 21, 2024003 김민준 23, 2024004 최지우 22를 고른다(행 고르기). 프로젝트: π name, major (STUDENT)는 student_id, name, major 중 name과 major 열만 남긴다(열 고르기). 조인: STUDENT ⋈ ENROLLMENT는 학생 2024002 이서연, 2024003 김민준과 수강 (2024002, 101), (2024003, 101), (2024003, 103)을 같은 student_id끼리 이어 (2024002, 이서연, 101), (2024003, 김민준, 101), (2024003, 김민준, 103)을 만든다(행 잇기)](/images/study-database/02-algebra-ops-light.png)
![관계 대수 연산 세 가지. 셀렉트: σ age>20 (STUDENT)는 네 행 중 나이가 20보다 큰 2024001 김민준 21, 2024003 김민준 23, 2024004 최지우 22를 고른다(행 고르기). 프로젝트: π name, major (STUDENT)는 student_id, name, major 중 name과 major 열만 남긴다(열 고르기). 조인: STUDENT ⋈ ENROLLMENT는 학생 2024002 이서연, 2024003 김민준과 수강 (2024002, 101), (2024003, 101), (2024003, 103)을 같은 student_id끼리 이어 (2024002, 이서연, 101), (2024003, 김민준, 101), (2024003, 김민준, 103)을 만든다(행 잇기)](/images/study-database/02-algebra-ops-dark.png)

### 기본 연산

<strong>SELECT (σ, 시그마)</strong>: 조건을 만족하는 튜플을 선택한다. SQL의 `WHERE` 절에 대응한다.

```
σ(age > 20)(STUDENT)
→ SELECT * FROM STUDENT WHERE age > 20;
```

| student_id | email | name | major | age |
|---|---|---|---|---|
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 |
| 2024003 | minjun@univ.ac.kr | 김민준 | 수학 | 23 |
| 2024004 | jw.choi@univ.ac.kr | 최지우 | 컴퓨터공학 | 22 |

나이가 20인 2024002 이서연만 빠졌다. 셀렉트는 표를 가로로 잘라 행을 고른다.

::: warning 관계 대수의 SELECT와 SQL의 SELECT는 다르다
관계 대수의 SELECT(σ)는 행을 고르는 연산이라 SQL의 `WHERE`에 해당한다. SQL의 `SELECT` 절(컬럼 목록)에 해당하는 것은 다음의 PROJECT(π)다. 이름이 같아 헷갈리기 쉬우니 "σ는 WHERE, π는 SELECT 컬럼 목록"으로 외운다.
:::

<strong>PROJECT (π, 파이)</strong>: 릴레이션에서 특정 속성만 추출한다. SQL의 `SELECT` 절(컬럼 선택)에 대응한다.

```
π(name, major)(STUDENT)
→ SELECT name, major FROM STUDENT;
```

| name | major |
|---|---|
| 김민준 | 컴퓨터공학 |
| 이서연 | 경영학 |
| 김민준 | 수학 |
| 최지우 | 컴퓨터공학 |

프로젝트는 표를 세로로 잘라 열을 고른다. 여기에 차이가 하나 숨어 있다. 관계 대수의 결과는 릴레이션(집합)이라 같은 튜플이 생기면 하나로 합친다. 반면 SQL은 중복을 그대로 둔다. `π(major)(STUDENT)`로 확인해 보자.

```sql
SELECT major FROM student;           -- SQL 그대로: 4행
SELECT DISTINCT major FROM student;  -- 관계 대수 π와 같은 결과: 3행
```

첫 번째 SELECT의 결과(4행)다.

| major |
|---|
| 컴퓨터공학 |
| 경영학 |
| 수학 |
| 컴퓨터공학 |

두 번째 SELECT DISTINCT의 결과(3행)다.

| major |
|---|
| 컴퓨터공학 |
| 경영학 |
| 수학 |

관계 대수의 π와 결과를 맞추려면 SQL에서는 `DISTINCT`를 붙인다. 3절에서 본 "SQL 테이블은 중복을 허용한다"는 차이가 여기서도 드러난다.

<strong>JOIN (⋈)</strong>: 두 릴레이션을 조건에 따라 결합한다. JOIN은 조건의 종류에 따라 세분화된다.

```
세타조인 (θ-Join)       ← 가장 일반적. 임의의 비교 조건으로 결합
  └── 동등조인 (Equi-Join)  ← θ가 = 인 특수 경우
       └── 자연조인 (Natural Join)  ← 동등조인 + 중복 속성 자동 제거
```

<strong>세타조인(θ-Join)</strong>: 임의의 비교 연산자(=, <, >, ≤, ≥, ≠)를 조건으로 결합한다.

```
PRODUCT ⋈(PRODUCT.price > ORDER.budget) ORDER
→ 제품 가격이 주문 예산보다 큰 모든 조합
```

θ(세타)는 "아무 비교 연산자"를 뜻하는 자리 표시다. 같다(=)뿐 아니라 크다, 작다 같은 비교도 조건이 될 수 있다.

<strong>동등조인(Equi-Join)</strong>: 세타조인에서 조건이 `=`인 경우이다. 가장 자주 사용된다.

```
STUDENT ⋈(STUDENT.student_id = ENROLLMENT.student_id) ENROLLMENT
→ SELECT * FROM STUDENT, ENROLLMENT WHERE STUDENT.student_id = ENROLLMENT.student_id;
```

| student_id | email | name | major | age | student_id | course_id | grade |
|---|---|---|---|---|---|---|---|
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 | 2024001 | 101 | A+ |
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 | 2024001 | 102 | B0 |
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 | 2024001 | 103 | A0 |
| 2024002 | sy.lee@univ.ac.kr | 이서연 | 경영학 | 20 | 2024002 | 101 | B+ |
| 2024003 | minjun@univ.ac.kr | 김민준 | 수학 | 23 | 2024003 | 101 | A0 |
| 2024003 | minjun@univ.ac.kr | 김민준 | 수학 | 23 | 2024003 | 103 | B+ |

결과는 6행 8열이다. 양쪽에 있던 `student_id`가 두 번 나온 것에 주목한다. 동등조인은 조인 조건에 쓴 속성을 지우지 않는다. 수강 신청이 없는 2024004 최지우는 짝이 없어 결과에서 빠졌다.

<strong>자연조인(Natural Join)</strong>: 동등조인에서 같은 이름의 속성을 자동으로 매칭하고, 중복 속성을 결과에서 제거한다.

```
STUDENT ⋈ ENROLLMENT
→ SELECT * FROM STUDENT NATURAL JOIN ENROLLMENT;
  (student_id가 양쪽에 있으면 자동으로 매칭, 결과에는 student_id 한 번만 표시)
```

| student_id | email | name | major | age | course_id | grade |
|---|---|---|---|---|---|---|
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 | 101 | A+ |
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 | 102 | B0 |
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 | 103 | A0 |
| 2024002 | sy.lee@univ.ac.kr | 이서연 | 경영학 | 20 | 101 | B+ |
| 2024003 | minjun@univ.ac.kr | 김민준 | 수학 | 23 | 101 | A0 |
| 2024003 | minjun@univ.ac.kr | 김민준 | 수학 | 23 | 103 | B+ |

이번에는 7열이다. `student_id`가 한 번만 나온다. 실무에서는 `NATURAL JOIN`을 거의 쓰지 않는다. 나중에 두 테이블에 `created_at`처럼 이름이 같은 컬럼이 새로 생기면, 그 컬럼까지 조인 조건에 몰래 끼어들어 결과가 바뀌기 때문이다. 조인 조건은 `JOIN ... ON`으로 직접 적는다.

<strong>세미조인(⋉)</strong>: 조인 결과에서 한쪽 릴레이션의 속성만 반환한다. 분산 데이터베이스에서 전송량을 줄이기 위해 사용한다.

```
STUDENT ⋉ ENROLLMENT
→ ENROLLMENT과 매칭되는 STUDENT 튜플만 반환 (ENROLLMENT 속성은 미포함)
```

SQL에서는 `EXISTS`로 쓴다(서브쿼리는 [6장](/study/database/06-subquery)에서 배운다).

```sql
SELECT * FROM student s
WHERE EXISTS (SELECT 1 FROM enrollment e WHERE e.student_id = s.student_id);
```

| student_id | email | name | major | age |
|---|---|---|---|---|
| 2024001 | mj.kim@univ.ac.kr | 김민준 | 컴퓨터공학 | 21 |
| 2024002 | sy.lee@univ.ac.kr | 이서연 | 경영학 | 20 |
| 2024003 | minjun@univ.ac.kr | 김민준 | 수학 | 23 |

수강 신청이 하나라도 있는 학생만, 학생 테이블의 속성만으로 나온다. 동등조인과 달리 2024001이 세 번이 아니라 한 번만 나온다. 짝이 있는지만 보고 짝의 내용은 가져오지 않기 때문이다. 분산 데이터베이스에서는 다른 서버로 테이블 전체를 보내는 대신 조인에 필요한 키만 보내 짝이 있는 행을 먼저 추리는 데 이 연산을 쓴다([24장](/study/database/24-distributed-db)).

<strong>외부조인(⟕, ⟖, ⟗)</strong>: 매칭되지 않는 튜플도 NULL로 채워서 포함한다. SQL의 LEFT/RIGHT/FULL OUTER JOIN에 대응한다.

```sql
SELECT s.student_id, s.name, e.course_id, e.grade
FROM student s
LEFT JOIN enrollment e ON s.student_id = e.student_id;
```

| student_id | name | course_id | grade |
|---|---|---|---|
| 2024001 | 김민준 | 101 | A+ |
| 2024001 | 김민준 | 102 | B0 |
| 2024001 | 김민준 | 103 | A0 |
| 2024002 | 이서연 | 101 | B+ |
| 2024003 | 김민준 | 101 | A0 |
| 2024003 | 김민준 | 103 | B+ |
| 2024004 | 최지우 | NULL | NULL |

동등조인에서 빠졌던 2024004 최지우가 수강 정보 자리를 NULL로 채운 채 나온다. ⟕는 왼쪽(LEFT), ⟖는 오른쪽(RIGHT), ⟗는 양쪽(FULL) 외부조인이다.

다섯 가지 조인을 정리하면 다음과 같다.

| 조인 종류 | 조건 | 중복 속성 제거 | SQL 대응 |
|-----------|------|---------------|----------|
| 세타조인 | 임의 비교 (θ) | 안 함 | `JOIN ON A.x > B.y` |
| 동등조인 | = 비교 | 안 함 | `JOIN ON A.id = B.id` |
| 자연조인 | 같은 이름 자동 = | 함 | `NATURAL JOIN` |
| 세미조인 | = 비교 | 한쪽만 반환 | `WHERE EXISTS (...)` |
| 외부조인 | = 비교 + NULL 포함 | 안 함 | `LEFT/RIGHT/FULL JOIN` |

<strong>DIVISION (÷)</strong>: 한 릴레이션이 다른 릴레이션의 모든 튜플과 연관된 튜플을 반환한다. "모든 X에 대해 Y를 만족하는" 질의에 사용한다.

```
ENROLLMENT ÷ ALL_COURSES
→ 모든 강좌를 수강한 학생을 반환
```

나누기의 이름은 곱하기의 반대라서 붙었다. 학생 집합과 강좌 집합을 곱하면(모든 조합) 수강 표가 되는데, 거꾸로 수강 표를 강좌 집합으로 나누면 "모든 강좌와 짝을 이룬 학생"이 남는다. SQL에는 나누기 연산자가 없어서 "듣지 않은 강좌가 하나도 없는 학생"이라는 이중 부정으로 쓴다.

```sql
SELECT s.student_id, s.name
FROM student s
WHERE NOT EXISTS (
  SELECT * FROM course c
  WHERE NOT EXISTS (
    SELECT * FROM enrollment e
    WHERE e.student_id = s.student_id
      AND e.course_id  = c.course_id
  )
);
```

| student_id | name |
|---|---|
| 2024001 | 김민준 |

강좌 세 개(101, 102, 103)를 모두 들은 학생은 2024001 김민준뿐이다. 같은 질의를 "수강한 서로 다른 강좌 수가 전체 강좌 수와 같은 학생"으로 세어서 풀 수도 있다.

```sql
SELECT student_id
FROM enrollment
GROUP BY student_id
HAVING COUNT(DISTINCT course_id) = (SELECT COUNT(*) FROM course);
```

| student_id |
|---|
| 2024001 |

### 집합 연산

두 릴레이션이 같은 속성 집합(합집합 호환)을 가져야 사용할 수 있다.

합집합 호환(union compatible)은 두 릴레이션의 속성 개수가 같고, 같은 자리의 속성끼리 도메인이 같다는 뜻이다. 학번 목록과 학번 목록은 합칠 수 있지만, 학번 목록과 강좌 이름 목록은 합칠 수 없다. 카티션 프로덕트는 예외로, 아무 두 릴레이션에나 쓸 수 있다.

| 연산 | 기호 | 설명 | SQL |
|------|------|------|-----|
| 합집합 | ∪ | 두 릴레이션의 모든 튜플 (중복 제거) | `UNION` |
| 교집합 | ∩ | 두 릴레이션에 공통으로 존재하는 튜플 | `INTERSECT` |
| 차집합 | − | 첫 번째 릴레이션에만 있는 튜플 | `EXCEPT` / `MINUS` |
| 카티션 프로덕트 | × | 두 릴레이션의 모든 튜플 조합 | `CROSS JOIN` |

데이터베이스 강좌(101) 수강생과 통계학 강좌(103) 수강생으로 확인해 보자. 101 수강생은 2024001, 2024002, 2024003이고, 103 수강생은 2024001, 2024003이다.

```sql
SELECT student_id FROM enrollment WHERE course_id = 101
UNION
SELECT student_id FROM enrollment WHERE course_id = 103;
```

`UNION` 자리에 `INTERSECT`, `EXCEPT`를 넣어 세 번 실행한 결과다.

| 연산 | 결과(student_id) |
|---|---|
| `UNION` (101 또는 103을 들은 학생) | 2024001, 2024002, 2024003 |
| `INTERSECT` (둘 다 들은 학생) | 2024001, 2024003 |
| `EXCEPT` (101만 듣고 103은 안 들은 학생) | 2024002 |

`UNION`은 2024001과 2024003이 양쪽에 있어도 한 번씩만 낸다(중복을 지우지 않으려면 `UNION ALL`). 차집합은 Oracle에서 `MINUS`라고 쓴다. MySQL은 8.0.31부터 `INTERSECT`와 `EXCEPT`를 지원하며, 8.4.13에서 실행해 확인했다.

카티션 프로덕트(×)는 두 릴레이션의 튜플을 모든 조합으로 잇는다. 결과의 차수는 두 차수의 합, 카디널리티는 두 카디널리티의 곱이다. STUDENT(차수 5, 카디널리티 4)와 COURSE(차수 3, 카디널리티 3)의 카티션 프로덕트는 차수 5 + 3 = 8, 카디널리티 4 × 3 = 12다. 시험에 자주 나오는 계산이다.

```sql
SELECT COUNT(*) AS row_count FROM student CROSS JOIN course;
```

| row_count |
|---|
| 12 |

동등조인은 카티션 프로덕트로 모든 조합을 만든 뒤 조건(σ)으로 걸러 낸 것과 결과가 같다. 그래서 관계 대수에서 조인은 "× 다음에 σ"로 정의하기도 한다.

## 9. 관계 해석 (심화)

::: info 처음 읽는다면
이 절은 관계 대수와 짝을 이루는 이론과 시험용 세부다. 처음에는 건너뛰어도 된다.
:::

관계 해석은 비절차적 언어로, 원하는 결과가 무엇인지만 기술하고 방법은 시스템에 맡긴다. 두 종류가 있다.

관계 대수가 "이 표에서 행을 고르고, 그다음 열을 남겨라"처럼 순서를 적는다면, 관계 해석은 "나이가 20보다 큰 학생 전부"처럼 결과가 만족할 조건만 논리식으로 적는다. 요리로 치면 관계 대수는 조리 순서가 적힌 레시피, 관계 해석은 완성된 요리의 모습을 적은 주문서다.

- <strong>튜플 관계 해석(Tuple Relational Calculus)</strong>: 튜플 변수를 사용하여 결과를 기술한다. SQL의 이론적 기반이 된다.
- <strong>도메인 관계 해석(Domain Relational Calculus)</strong>: 도메인 변수를 사용하여 결과를 기술한다. QBE(Query By Example)의 기반이 된다.

"나이가 20보다 큰 학생"을 두 방식으로 적으면 다음과 같다.

```text
튜플 관계 해석:  { t | t ∈ STUDENT ∧ t.age > 20 }
도메인 관계 해석: { <i, e, n, m, a> | <i, e, n, m, a> ∈ STUDENT ∧ a > 20 }
```

- 튜플 관계 해석의 `t`는 튜플 하나를 가리키는 변수다. "STUDENT에 속하면서(∈) 나이가 20보다 큰(∧는 '그리고') 튜플 t 전부"라고 읽는다. SQL의 `SELECT * FROM student t WHERE t.age > 20`이 거의 그대로 이 모양이다.
- 도메인 관계 해석의 `i, e, n, m, a`는 속성 값 하나하나(학번, 이메일, 이름, 학과, 나이)를 가리키는 변수다. QBE는 표 모양의 빈칸에 이 변수와 조건을 채워 넣어 질의하는 방식으로, IBM이 1970년대에 만들었고 Microsoft Access의 쿼리 디자인 화면 같은 곳에 그 생각이 남아 있다.

관계 대수와 관계 해석은 표현력이 동등하다. 관계 대수로 표현 가능한 모든 질의는 관계 해석으로도 표현할 수 있고, 그 역도 성립한다. 정확히는 결과가 무한히 커지지 않는 "안전한(safe)" 해석 식으로 한정했을 때의 이야기다. 예를 들어 `{ t | ¬(t ∈ STUDENT) }`(STUDENT에 없는 모든 튜플)는 답이 끝없이 많아 의미가 없으므로 제외한다. 이 동등성을 처음 보인 사람도 Codd다.

::: tip 핵심 정리
- 관계형 모델은 데이터를 릴레이션(테이블)으로 담는다. 튜플은 행, 속성은 열, 도메인은 속성이 가질 수 있는 값의 집합이고, 차수는 속성 수, 카디널리티는 튜플 수다.
- 릴레이션은 집합이라 중복 튜플과 순서가 없고 값은 원자적이다. SQL 테이블은 키가 없으면 중복 행을 허용하므로 모든 테이블에 기본 키를 둔다.
- 키는 슈퍼 키(유일성) → 후보 키(+최소성) → 기본 키(대표 하나, NULL 불가)와 대체 키(나머지, UNIQUE) 순으로 좁히고, 외래 키는 다른 테이블의 기본 키를 가리킨다.
- 무결성 제약(개체, 참조, 도메인)은 DB가 직접 잘못된 데이터를 막는 규칙이다. 외래 키는 참조 동작(RESTRICT, CASCADE, SET NULL 등)으로 부모 삭제 시 처리를 정한다.
- 관계는 1:1, 1:N, N:M으로 나누고, N:M은 연결 테이블로 1:N 두 개로 푼다. ERD의 Crow's Foot 기호는 안쪽이 최대, 바깥쪽이 최소 개수다.
- 관계 대수(σ는 WHERE, π는 SELECT 컬럼, ⋈는 JOIN)는 SQL의 이론적 기반이며, 관계 해석과 표현력이 같다.
:::

## 다음 챕터

- 다음: [3장 DDL과 DCL: 테이블 만들기와 권한 관리](/study/database/03-ddl-dcl)
