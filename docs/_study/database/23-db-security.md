---
title: "데이터베이스 보안: 권한, SQL 인젝션, 암호화"
description: "계정 권한을 최소로 나누고, SQL 인젝션을 막고, 감사 로그를 남기고, 데이터를 암호화하고 비밀번호를 해시로 저장하는 방법을 실험과 함께 익힌다."
date: 2026-04-14
tags: [데이터베이스, 보안, SQL인젝션, 암호화, 권한]
prev: /study/database/22-connection-partition-replication
next: /study/database/24-distributed-db
---

# 데이터베이스 보안: 권한, SQL 인젝션, 암호화

## 면접 질문

먼저 스스로 답해 본 뒤 펼쳐서 확인한다. 답에 나온 개념은 아래 본문에서 처음부터 풀어 설명한다.

::: details Q1. (기본) SQL 인젝션이란 무엇이고 어떻게 막나?
SQL 인젝션은 입력값에 SQL 조각을 섞어 넣어, 개발자가 의도하지 않은 SQL을 DB가 실행하게 만드는 공격이다.

원인은 사용자 입력을 문자열 이어 붙이기로 SQL에 넣는 코드다. 예를 들어 `"... WHERE username = '" + id + "' AND password = '" + pw + "'"`의 비밀번호 칸에 `' OR '1'='1`을 넣으면 조건이 `... AND password = '' OR '1'='1'`이 된다. AND가 OR보다 먼저 묶이므로 뒤쪽 `'1'='1'`이 늘 참이 되어 모든 행이 나오고, 애플리케이션은 첫 행의 사용자로 로그인시킨다. 같은 방법으로 다른 테이블의 데이터를 빼내거나 데이터를 바꾸고 지울 수도 있다.

막는 방법은 다음과 같다.

1. PreparedStatement(파라미터 바인딩)로 SQL과 값을 따로 넘긴다. 가장 중요한 방어다. JPA의 `:name` 바인딩, MyBatis의 `#{}`도 같은 방식이다.
2. 바인딩할 수 없는 자리(테이블·컬럼 이름, ORDER BY, ASC/DESC)는 허용 목록으로 검사한다.
3. 뚫려도 피해가 작도록 애플리케이션 계정에 최소 권한만 준다.
4. DB 오류 메시지를 사용자에게 그대로 보여 주지 않는다.

OWASP는 입력값을 직접 이스케이프해 막는 방식을 "강하게 권하지 않는다"고 적는다. 자세한 설명은 3절.
:::

::: details Q2. (기본) PreparedStatement는 왜 SQL 인젝션을 막나?
SQL의 구조(어디가 명령이고 어디가 값인지)를 먼저 확정하고, 사용자 입력은 나중에 값 자리에만 데이터로 채우기 때문이다.

문자열 이어 붙이기는 입력이 SQL 문 안에 섞인 뒤 DB가 한꺼번에 해석한다. 그래서 입력에 든 따옴표나 OR가 SQL 문법으로 읽힌다. PreparedStatement는 `WHERE username = ? AND password = ?`처럼 값 자리를 `?`로 비운 틀을 먼저 보내고 값은 따로 넘긴다. 서버 측 준비문이면 DB가 틀을 먼저 파싱해 구조를 정해 두고, 나중에 온 값은 무엇이 들어 있든 문자열 한 덩어리로만 비교한다. 그래서 `' OR '1'='1`은 "비밀번호가 정확히 그 글자인 행"을 찾는 조건이 되어 0행이 나온다(이 장의 MySQL·PostgreSQL 실험).

MySQL Connector/J는 기본값(`useServerPrepStmts=false`)에서 서버 준비문 대신 드라이버가 값을 문자열 상수로 안전하게 감싸 SQL을 완성해 보낸다. 이때도 값 처리를 개발자가 아니라 드라이버가 규칙대로 하므로 입력이 구조를 바꾸지 못한다. 같은 틀을 재사용하면 파싱 비용을 아끼는 덤도 있다. 자세한 설명은 3절.

면접 팁: "PreparedStatement만 쓰면 무조건 안전한가?"라는 꼬리 질문에는 값 자리만 막아 준다고 답하고, ORDER BY나 테이블 이름 같은 자리는 허용 목록으로 따로 막아야 한다고 덧붙인다.
:::

::: details Q3. (기본) 최소 권한 원칙이란 무엇이고, 애플리케이션 계정에는 어떤 권한을 주나?
최소 권한 원칙은 계정마다 맡은 일에 꼭 필요한 권한만 주는 원칙이다. 계정이 털리거나 SQL 인젝션이 성공하거나 사람이 실수해도 피해가 그 권한 안에 머물게 하려는 것이다.

웹 애플리케이션 계정에는 보통 서비스 데이터베이스의 SELECT, INSERT, UPDATE, DELETE만 준다. 테이블 구조를 바꾸는 DDL 권한(CREATE, ALTER, DROP), 권한을 나눠 주는 GRANT 권한, 다른 데이터베이스의 권한은 주지 않는다. 스키마 변경은 배포 때만 쓰는 마이그레이션 계정이, 통계 조회는 SELECT만 가진 읽기 전용 계정이 맡는다. 접속할 수 있는 곳도 `'app_user'@'192.168.1.%'`처럼 애플리케이션 서버 대역으로 묶는다.

이 장의 MySQL 8.4 실험에서 이렇게 만든 계정으로 ALTER TABLE을 실행하자 `ALTER command denied` 오류로 거부됐다. 더 좁히려면 민감한 컬럼을 뺀 뷰에만 권한을 준다. 권한 문법(GRANT, REVOKE, 역할)은 [3장](/study/database/03-ddl-dcl).

면접 팁: "애플리케이션이 root 계정으로 DB에 붙으면 왜 안 되나?"도 같은 질문이다. OWASP 치트시트도 애플리케이션 계정에 DBA 권한을 주지 말라고 대문자로 강조한다.
:::

::: details Q4. (기본) 비밀번호는 DB에 어떻게 저장해야 하나?
비밀번호는 암호화하지 말고, 솔트를 넣어 bcrypt, Argon2id, scrypt처럼 일부러 느리게 만든 단방향 해시로 저장한다.

암호화는 키가 있으면 원래 값으로 되돌릴 수 있어서, 키가 새면 모든 비밀번호가 함께 샌다. 비밀번호는 되돌릴 필요가 없다. 로그인할 때 입력값을 같은 방식으로 해시해 저장된 값과 같은지만 보면 된다.

SHA-256 같은 빠른 해시는 공격자가 후보 비밀번호를 엄청난 속도로 대입해 볼 수 있어 맞지 않다. 이 장의 노트북 실험(파이썬, CPU 한 코어)에서 SHA-256은 초당 약 280만 번 계산됐지만 bcrypt(비용 10)는 초당 약 18번이었다. 솔트는 사용자마다 다른 무작위 값이다. 같은 비밀번호라도 해시가 달라지게 해서, 미리 계산해 둔 해시 표(레인보 테이블)를 쓸모없게 만든다. bcrypt와 Argon2는 솔트를 알아서 만들어 결과 문자열 안에 함께 넣는다.

OWASP 권장은 Argon2id(메모리 19MiB, 반복 2회, 병렬도 1 이상)이고, bcrypt를 쓴다면 비용 10 이상에 입력 72바이트 제한을 지킨다. Spring Security는 `BCryptPasswordEncoder`, `Argon2PasswordEncoder`를 제공한다. 자세한 설명은 6절.
:::

::: details Q5. (기본) 암호화와 해시의 차이는?
암호화는 키로 되돌릴 수 있는 양방향 변환이고, 해시는 되돌릴 수 없는 단방향 변환이다.

암호화는 나중에 원래 값이 필요한 데이터(주민등록번호, 카드 번호, 주소)에 쓴다. 키를 가진 쪽만 복호화할 수 있으므로 키 관리가 핵심이다. 해시는 원래 값을 몰라도 "같은지"만 확인하면 되는 데이터(비밀번호)나 데이터가 바뀌지 않았는지 확인하는 무결성 검사에 쓴다. 같은 입력은 늘 같은 해시가 나오고, 해시에서 입력을 거꾸로 계산할 수 없다.

| 구분 | 암호화 | 해시 |
|---|---|---|
| 방향 | 양방향(복호화 가능) | 단방향(되돌릴 수 없음) |
| 키 | 필요 | 필요 없음(솔트는 비밀이 아님) |
| 결과 길이 | 입력 길이에 따라 달라짐 | 입력과 상관없이 고정 |
| 쓰임 | 주민등록번호, 카드 번호 | 비밀번호, 파일 무결성 검사 |

해시도 후보를 하나씩 넣어 보는 대입 공격은 막지 못하므로, 비밀번호에는 솔트와 느린 해시를 함께 쓴다. 자세한 설명은 6절.
:::

::: details Q6. (심화) ORDER BY 컬럼이나 테이블 이름처럼 바인딩할 수 없는 자리는 어떻게 막나?
사용자 입력을 그대로 넣지 말고, 애플리케이션이 미리 정해 둔 허용 목록(allow-list)에서 골라 넣는다.

PreparedStatement의 `?`는 값(리터럴)만 대신할 수 있다. `ORDER BY ?`에 컬럼 이름 `'price'`를 바인딩하면 상수 문자열로 정렬하는 것이 되어 정렬이 되지 않는다. 테이블 이름이나 ASC, DESC 자리에는 `?`를 쓰면 문법 오류가 난다(이 장의 MySQL·PostgreSQL 실험).

그래서 화면에서 받은 정렬 키를 실제 컬럼 이름으로 바꾸는 맵(`"newest"` → `created_at`)을 두고, 맵에 없는 값은 거부한다. 방향도 입력이 `"desc"`일 때만 DESC, 그 밖에는 ASC처럼 둘 중 하나로 고른다. 이렇게 하면 SQL에 들어가는 글자는 늘 개발자가 쓴 글자다.

MyBatis의 `#{}`는 바인딩이고 `${}`는 글자를 그대로 끼워 넣는 치환이다. 그래서 `${}`에 사용자 입력을 넣으면 인젝션이 된다. `${}`는 허용 목록을 통과한 값에만 쓴다. JPQL이나 네이티브 쿼리를 문자열로 이어 붙이는 것도 같은 위험이 있다. 자세한 설명은 3절.

면접 팁: MyBatis를 쓰는 회사 면접에서는 "`#{}`와 `${}`의 차이"로 바로 묻는 경우가 많다.
:::

::: details Q7. (심화) 감사 로그란 무엇이고 무엇을 남기나?
감사 로그(audit log)는 누가, 언제, 어디서, 어떤 데이터에, 무엇을 했고, 성공했는지를 남기는 기록이다. 사고가 났을 때 원인과 범위를 밝히고, 내부자의 부정 접근을 찾고, 개인정보 관련 법규나 감사 요구를 맞추기 위해 둔다.

특히 로그인 실패, 권한 변경(GRANT, REVOKE), 스키마 변경(DDL), 민감한 테이블의 조회와 변경을 남긴다. 방법은 여러 가지다.

- DBMS 감사 기능: MySQL Enterprise Audit(상용), PostgreSQL의 pgAudit 확장
- 쿼리 로그: MySQL `general_log`, PostgreSQL `log_statement`. 모든 쿼리를 남기면 성능과 저장 공간 부담이 크다
- 트리거로 감사 테이블에 기록: 바뀐 내용은 남기지만 조회(SELECT)는 남기지 못한다
- 애플리케이션 로그

주의할 점이 있다. 애플리케이션이 계정 하나로 접속하면 DB 감사 로그에는 늘 그 계정만 찍히므로, 실제 사용자 ID는 애플리케이션이 따로 남긴다. 감사 로그는 DB 관리자도 고치거나 지울 수 없는 별도 저장소에 보관하고, 비밀번호 같은 민감한 값이 평문으로 남지 않게 한다. 자세한 설명은 4절.
:::

::: details Q8. (심화) DB 데이터를 암호화하는 방법과 TDE, 컬럼 암호화의 차이는?
데이터가 지나가는 길(전송 구간)과 머무는 곳(저장 데이터)을 나눠 암호화한다.

- 전송 구간 암호화(TLS): 애플리케이션과 DB 사이 통신을 암호화해 도청을 막는다. 서버 인증서 검증까지 켜야(MySQL Connector/J `sslMode=VERIFY_IDENTITY`, PostgreSQL `sslmode=verify-full`) 가짜 서버에 속지 않는다.
- TDE(Transparent Data Encryption, 투명한 데이터 암호화): DB가 데이터 파일을 디스크에 쓸 때 암호화하고 읽을 때 복호화한다. 애플리케이션은 아무것도 바꾸지 않아도 되어 "투명"하다. 디스크나 데이터 파일을 통째로 훔쳐 가도 못 읽게 하지만, DB 계정으로 SELECT하면 평문이 보인다. 그래서 SQL 인젝션이나 계정 탈취는 막지 못한다.
- 컬럼 암호화: 주민등록번호, 카드 번호처럼 특정 컬럼 값만 암호화해 저장한다. SELECT 권한이 있어도 키가 없으면 못 읽는다. 대신 그 컬럼으로 검색, 정렬, 인덱스 활용이 어렵다.

어느 방식이든 키는 DB 안에 두지 않고 AWS KMS, HashiCorp Vault 같은 키 관리 서비스에 둔다. MySQL은 InnoDB 테이블에 `ENCRYPTION = 'Y'`로 TDE를 쓰며 키링 컴포넌트가 있어야 한다. PostgreSQL 본체에는 TDE가 없어(18 기준) 디스크 암호화나 별도 배포판 기능을 쓴다. 자세한 설명은 5절.
:::

::: info 학습 목표
- 최소 권한 원칙에 따라 애플리케이션 계정의 권한을 정할 수 있다.
- SQL 인젝션이 일어나는 과정을 단계별로 따라가고, PreparedStatement가 막는 원리를 설명할 수 있다.
- 바인딩할 수 없는 자리(ORDER BY, 테이블 이름)를 허용 목록으로 막을 수 있다.
- 감사 로그로 무엇을 어떻게 남길지 말할 수 있다.
- 전송 구간 암호화, TDE, 컬럼 암호화를 구분하고, 비밀번호를 솔트와 느린 해시로 저장해야 하는 이유를 설명할 수 있다.
:::

::: tip 시작하기 전에
- 먼저 읽을 장: [3장 DDL과 DCL](/study/database/03-ddl-dcl), [4장 SQL 기초](/study/database/04-sql-basics), [9장 데이터베이스 객체](/study/database/09-db-objects)(뷰, 트리거)
- 이 장에서 처음 나오는 말
  - 권한(privilege): 계정이 어떤 객체에 어떤 SQL을 실행해도 되는지에 대한 허가.
  - 최소 권한 원칙: 계정마다 맡은 일에 꼭 필요한 권한만 주는 원칙.
  - SQL 인젝션: 입력값에 SQL 조각을 섞어 의도하지 않은 SQL을 실행시키는 공격.
  - PreparedStatement: SQL 틀과 값을 따로 넘기는 실행 방식. 값은 늘 데이터로만 다뤄진다.
  - 감사 로그: 누가 언제 어떤 데이터에 무엇을 했는지 남기는 기록.
  - 해시: 입력을 되돌릴 수 없는 고정 길이 값으로 바꾸는 단방향 계산.
:::

회사 건물을 지키는 방법을 떠올려 보자. 출입증마다 갈 수 있는 층이 다르고(권한), 누가 언제 어느 문을 지났는지 기록이 남고(감사 로그), 중요한 서류는 금고에 넣는다(암호화). 그런데 안내 데스크 직원이 방문객이 내민 쪽지를 확인하지 않고 그대로 사내 방송으로 읽어 준다면, "모든 문을 여시오"라고 적어 온 사람에게 문이 열린다. 이것이 SQL 인젝션이다. 이 장은 데이터베이스를 지키는 이 장치들을 하나씩 보고, 마지막으로 비밀번호를 저장하는 올바른 방법을 본다.

## 1. 데이터베이스 보안이 막는 것

이 절에서는 이 장 전체의 지도를 먼저 그린다. 어떤 위협이 있고, 어느 자리에서 무엇으로 막는지 본다.

| 위협 | 예 | 막는 방법 | 다루는 절 |
|---|---|---|---|
| 권한 남용과 실수 | 애플리케이션 계정이 털려 테이블이 지워진다 | 최소 권한 원칙 | 2절 |
| SQL 인젝션 | 로그인 칸에 SQL 조각을 넣어 로그인을 우회한다 | PreparedStatement, 허용 목록 | 3절 |
| 흔적 없는 접근 | 누가 고객 정보를 대량으로 조회했는지 모른다 | 감사 로그 | 4절 |
| 도청, 파일 유출 | 네트워크를 엿보거나 디스크·백업 파일을 훔친다 | TLS, TDE, 컬럼 암호화 | 5절 |
| 비밀번호 유출 | 회원 테이블이 통째로 새어 나간다 | 솔트를 넣은 느린 단방향 해시 | 6절 |

![사용자 입력부터 디스크까지, 위협이 들어오는 자리와 각 자리를 지키는 방어](/images/study-database/23-security-layers-light.png)
![사용자 입력부터 디스크까지, 위협이 들어오는 자리와 각 자리를 지키는 방어](/images/study-database/23-security-layers-dark.png)

그림처럼 방어는 한 겹으로 끝나지 않는다. 애플리케이션이 SQL 인젝션을 막지 못해도 계정 권한이 좁으면 테이블을 지우지는 못하고, 감사 로그가 있으면 무엇이 새어 나갔는지 알 수 있다. 이렇게 여러 겹을 두어 한 겹이 뚫려도 다음 겹이 피해를 줄이게 하는 생각을 심층 방어(defense in depth)라고 한다.

## 2. 접근 제어: 최소 권한 원칙

이 절에서는 DB 계정에 권한을 얼마나 줄지 정하는 원칙을 본다. 권한을 넉넉히 주면 편하지만, 계정 하나가 털렸을 때 잃는 것도 그만큼 커진다.

호텔 카드키를 생각하면 쉽다. 손님 카드는 자기 방만, 청소 직원 카드는 맡은 층의 객실만 열고, 금고실은 지배인 카드로만 열린다. 청소 직원 카드를 잃어버려도 금고실은 안전하다. 데이터베이스에서도 사용자에게는 업무에 필요한 최소한의 권한만 부여한다. 이것을 최소 권한 원칙(principle of least privilege)이라고 한다.

![계정마다 허용하는 작업과 거부하는 작업](/images/study-database/23-least-privilege-light.png)
![계정마다 허용하는 작업과 거부하는 작업](/images/study-database/23-least-privilege-dark.png)

### 계정 나누기

한 서비스에서도 쓰임새에 따라 계정을 나눈다.

| 계정 | 쓰는 곳 | 주는 권한 | 주지 않는 권한 |
|---|---|---|---|
| 애플리케이션 계정 | 웹·API 서버 | 서비스 DB의 SELECT, INSERT, UPDATE, DELETE | CREATE, ALTER, DROP, GRANT, 다른 DB |
| 읽기 전용 계정 | 통계, 데이터 분석, 운영 중 조회 | SELECT(필요하면 민감한 컬럼을 뺀 뷰에만) | 쓰기 전부 |
| 마이그레이션 계정 | 배포 때 스키마를 바꾸는 도구 | CREATE, ALTER, DROP, INDEX 같은 DDL과, 데이터 이전에 필요한 DML | GRANT, 다른 DB. 평소 애플리케이션은 이 계정을 쓰지 않는다 |
| 관리자 계정 | DBA의 관리 작업 | 전체 | 애플리케이션에서 쓰지 않는다. 원격 접속을 막는다 |

### MySQL에서 계정 만들기

MySQL에서 읽기 전용 계정과 애플리케이션 계정을 만드는 예다.

```sql
-- 읽기 전용 사용자 생성
CREATE USER 'readonly_user'@'%' IDENTIFIED BY 'strong_password';
GRANT SELECT ON mydb.* TO 'readonly_user'@'%';

-- 애플리케이션 전용 사용자 (특정 DB, 특정 권한만)
CREATE USER 'app_user'@'192.168.1.%' IDENTIFIED BY 'app_password';
GRANT SELECT, INSERT, UPDATE, DELETE ON mydb.* TO 'app_user'@'192.168.1.%';
-- DDL 권한(CREATE, DROP, ALTER)은 부여하지 않음

-- 권한 즉시 적용
FLUSH PRIVILEGES;
```

줄 단위로 읽으면 다음과 같다.

- `'readonly_user'@'%'`: MySQL 계정은 "이름@접속한 곳"이 한 쌍이다. `%`는 어느 곳에서든 접속할 수 있다는 뜻이다.
- `'app_user'@'192.168.1.%'`: 192.168.1.로 시작하는 주소(애플리케이션 서버 대역)에서만 접속할 수 있다. 비밀번호가 새어도 다른 곳에서는 접속하지 못한다.
- `GRANT SELECT ON mydb.*`: `mydb` 데이터베이스의 모든 테이블(`*`)에 SELECT만 허용한다.
- `GRANT SELECT, INSERT, UPDATE, DELETE`: 데이터를 읽고 쓰는 DML만 허용한다. 테이블을 만들고 바꾸고 지우는 DDL은 주지 않는다.

::: warning FLUSH PRIVILEGES는 사실 필요 없다
GRANT, REVOKE, CREATE USER 같은 계정 관리 문장을 쓰면 MySQL이 권한 정보를 곧바로 메모리에 다시 읽어 들인다. `FLUSH PRIVILEGES`는 권한 테이블(`mysql.user` 등)을 INSERT, UPDATE로 직접 고쳤을 때만 필요하다(MySQL 8.4 공식 문서). 직접 고치는 방법은 권하지 않는다. 위 예제의 마지막 줄은 지워도 결과가 같다.
:::

### 실제로 막히는지 확인하기

MySQL 8.4 컨테이너에서 위와 같은 권한의 계정 두 개를 만들고, 각 계정으로 접속해 여러 SQL을 실행했다. 대상은 회원 테이블 `users`(id, username, password, role 컬럼. 3절에서 다시 쓴다)다. 컨테이너 안에서 접속하려고 호스트는 `'%'`로 만들었다(오류 메시지의 `localhost`는 접속한 곳이다). 먼저 `SHOW GRANTS`로 권한을 확인하면 다음과 같다.

```
GRANT USAGE ON *.* TO `app_user`@`%`
GRANT SELECT, INSERT, UPDATE, DELETE ON `mydb`.* TO `app_user`@`%`
```

`USAGE`는 "접속만 할 수 있고 아무 권한이 없다"는 뜻이다. 각 계정으로 실행한 결과다.

| 계정 | 실행한 SQL | 결과 |
|---|---|---|
| app_user | `UPDATE users SET role = 'ADMIN' WHERE username = 'lee'` | 성공 |
| app_user | `ALTER TABLE users ADD COLUMN memo VARCHAR(10)` | `ERROR 1142 (42000): ALTER command denied to user 'app_user'@'localhost' for table 'users'` |
| app_user | `TRUNCATE TABLE users` | `ERROR 1142 (42000): DROP command denied to user 'app_user'@'localhost' for table 'users'` |
| app_user | `CREATE TABLE hack (id INT)` | `ERROR 1142 (42000): CREATE command denied to user 'app_user'@'localhost' for table 'hack'` |
| app_user | `SELECT * FROM mysql.user` | `ERROR 1142 (42000): SELECT command denied to user 'app_user'@'localhost' for table 'user'` |
| readonly_user | `SELECT id, username FROM users` | 성공 |
| readonly_user | `INSERT INTO users VALUES (9, 'x', 'x', 'USER')` | `ERROR 1142 (42000): INSERT command denied to user 'readonly_user'@'localhost' for table 'users'` |

TRUNCATE는 테이블을 지웠다가 다시 만드는 방식이라 DROP 권한이 필요하다. 그래서 오류 메시지에 DROP이 나온다. 이 계정으로 SQL 인젝션이 성공해도 테이블 구조를 바꾸거나 테이블을 지우거나 다른 데이터베이스를 엿보지는 못한다.

### 권한 관리에서 함께 지킬 것

- 비밀번호를 코드나 Git 저장소에 적지 않는다. 환경 변수나 시크릿 관리 서비스(AWS Secrets Manager, HashiCorp Vault 등)에 둔다.
- 관리자 계정(root)은 원격 접속을 막고, 애플리케이션 설정에 절대 넣지 않는다.
- 민감한 컬럼(급여, 주민등록번호)을 감춰야 하면 그 컬럼을 뺀 뷰를 만들고 뷰에만 권한을 준다([9장](/study/database/09-db-objects)).
- 여러 사람에게 같은 권한 묶음을 줄 때는 역할(ROLE)을 쓴다. GRANT, REVOKE, 역할 문법은 [3장](/study/database/03-ddl-dcl)에서 다룬다.
- 퇴사자 계정, 쓰지 않는 계정은 지우고, `SHOW GRANTS`로 권한을 정기적으로 점검한다.

### PostgreSQL에서 계정 만들기 (심화)

::: info 처음 읽는다면
이 절은 PostgreSQL에서 같은 원칙을 적용하는 문법이다. MySQL만 쓴다면 건너뛰어도 된다.
:::

PostgreSQL은 계정을 역할(role)이라고 부르고, 데이터베이스와 스키마와 테이블에 권한을 층층이 준다.

```sql
-- PostgreSQL 18
CREATE ROLE app_user LOGIN PASSWORD 'app_password';
GRANT CONNECT ON DATABASE mydb TO app_user;           -- 데이터베이스에 접속
GRANT USAGE ON SCHEMA public TO app_user;             -- 스키마 안의 객체에 접근
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app_user;
-- 앞으로 만들 테이블에도 같은 권한이 자동으로 붙게 한다
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app_user;
```

PostgreSQL 18 컨테이너에서 이 계정으로 실행하면 UPDATE는 성공하고, `ALTER TABLE`은 `ERROR: must be owner of table users`, `TRUNCATE`는 `ERROR: permission denied for table users`, `CREATE TABLE`은 `ERROR: permission denied for schema public`으로 거부된다. 마지막 오류는 PostgreSQL 15부터 public 스키마에 테이블을 만드는 권한을 모든 사용자에게서 거뒀기 때문이다. 반대로 데이터베이스 접속 권한(CONNECT)은 기본으로 모든 사용자(PUBLIC)에게 주어져 있으므로, 막으려면 `REVOKE CONNECT ON DATABASE mydb FROM PUBLIC;`을 실행한다.

## 3. SQL 인젝션

이 절에서는 웹 애플리케이션 공격 가운데 가장 유명한 SQL 인젝션이 어떻게 일어나는지 단계별로 따라가고, PreparedStatement와 허용 목록으로 막는 방법을 본다.

### 무엇이 문제인가

사용자 입력을 SQL 문에 직접 삽입할 때 발생한다. 공격자가 입력에 SQL 구문을 삽입해 인증 우회, 데이터 탈취, 삭제 등을 수행한다. 인젝션(injection)은 "주입"이라는 뜻이다. 값만 들어가야 할 자리에 SQL 문법을 주입한다.

```sql
-- 취약한 코드 (Java 예시)
String query = "SELECT * FROM users WHERE name = '" + userName + "'";
-- userName = "' OR '1'='1" 이면 모든 사용자 반환
-- userName = "'; DROP TABLE users; --" 이면 테이블 삭제
```

첫 번째 입력을 넣으면 완성된 SQL은 `SELECT * FROM users WHERE name = '' OR '1'='1'`이 된다. 입력의 첫 따옴표가 개발자가 열어 둔 문자열을 닫아 버리고, 그 뒤의 `OR '1'='1'`은 값이 아니라 SQL 조건이 된다. `'1'='1'`은 늘 참이므로 모든 행이 나온다.

두 번째 입력은 세미콜론으로 문장을 끝내고 새 문장(테이블 삭제)을 이어 붙이는 수법이다. 이렇게 문장을 쌓는다고 해서 스택 쿼리(stacked query)라고 부른다. 실제로 통하는지는 드라이버와 설정에 달렸다. MySQL Connector/J는 한 번에 여러 문장을 보내는 것을 기본으로 막는다(`allowMultiQueries` 기본값 false). 이 설정을 켰거나 여러 문장을 허용하는 환경이라면 테이블이 지워질 수 있다. 무엇보다 첫 번째 입력처럼 문장 하나 안에서도 충분히 위험하다.

### 로그인 우회를 단계별로 따라가기

인젝션이 실제로 어떻게 로그인을 뚫는지 따라가 보자. 회원 테이블에 세 사람이 있다.

| id | username | password | role |
|---|---|---|---|
| 1 | admin | S3cret!9 | ADMIN |
| 2 | kim | kim1234 | USER |
| 3 | lee | lee5678 | USER |

비밀번호를 평문으로 저장하고 SQL에서 직접 비교하는 이 설계 자체도 잘못이다(6절에서 바로잡는다). 여기서는 인젝션 원리를 보이려고 단순하게 썼다.

<strong>1단계: 개발자가 쓴 코드.</strong> 아이디와 비밀번호 입력을 문자열 이어 붙이기로 SQL에 넣는다.

```java
// 취약한 로그인 코드: 입력을 SQL 문자열에 그대로 이어 붙인다
String sql = "SELECT id, username, role FROM users "
           + "WHERE username = '" + username + "' AND password = '" + password + "'";
ResultSet rs = stmt.executeQuery(sql);
if (rs.next()) {
    // 첫 행의 사용자로 로그인 성공 처리
}
```

<strong>2단계: 정상 입력.</strong> 아이디 `kim`, 비밀번호 `kim1234`를 넣으면 `WHERE username = 'kim' AND password = 'kim1234'`가 되어 kim 한 행이 나온다. 비밀번호가 틀리면 0행이라 로그인이 실패한다. 여기까지는 의도대로다.

<strong>3단계: 공격 입력.</strong> 공격자가 아이디에 `admin`, 비밀번호에 `' OR '1'='1`을 넣는다. 완성된 SQL은 다음과 같다.

```sql
SELECT id, username, role FROM users WHERE username = 'admin' AND password = '' OR '1'='1'
```

<strong>4단계: DB가 읽는 방식.</strong> AND는 OR보다 먼저 묶인다. 그래서 DB는 조건을 `(username = 'admin' AND password = '') OR ('1' = '1')`로 읽는다. 앞쪽은 거짓이지만 뒤쪽 `'1' = '1'`이 늘 참이므로 모든 행이 조건을 통과한다.

<strong>5단계: 결과.</strong> 세 행이 모두 나오고, 애플리케이션은 첫 행인 admin으로 로그인시킨다. 공격자는 비밀번호 없이 관리자가 됐다.

| id | username | role |
|---|---|---|
| 1 | admin | ADMIN |
| 2 | kim | USER |
| 3 | lee | USER |

![문자열 이어 붙이기로 입력의 따옴표가 SQL 구조를 바꿔 모든 행이 나오는 과정](/images/study-database/23-sql-injection-light.png)
![문자열 이어 붙이기로 입력의 따옴표가 SQL 구조를 바꿔 모든 행이 나오는 과정](/images/study-database/23-sql-injection-dark.png)

주석으로 뒤쪽 조건을 지우는 변형도 있다. 아이디 칸에 `admin' -- `(끝에 공백 하나)를 넣으면 `WHERE username = 'admin' -- ' AND password = 'anything'`이 된다. `--` 뒤는 주석이라 비밀번호 조건이 사라지고 admin 한 행만 나온다. MySQL은 `--` 뒤에 공백이 있어야 주석으로 보므로, 공백 없이 `admin'--`를 넣으면 MySQL에서는 문법 오류가 나고 PostgreSQL에서는 통한다.

위 결과는 애플리케이션의 문자열 이어 붙이기를 SQL 안에서 그대로 흉내 내 확인했다. MySQL 8.4에서는 `CONCAT()`으로 SQL 문자열을 만든 뒤 `PREPARE ... FROM`으로 서버가 파싱하게 했고, PostgreSQL 18에서도 같은 문자열을 실행했다.

로그인 우회는 시작일 뿐이다. 같은 구멍으로 UNION을 붙여 다른 테이블의 데이터를 읽어 내거나, 오류 메시지로 테이블 구조를 알아내거나, 권한이 넓으면 데이터를 바꾸고 지울 수도 있다.

### PreparedStatement로 막기

<strong>PreparedStatement</strong>를 사용하면 입력값이 SQL 구조가 아닌 데이터로만 처리되어 인젝션이 불가능하다.

```java
// 안전한 코드 (PreparedStatement 사용)
String query = "SELECT * FROM users WHERE name = ?";
PreparedStatement pstmt = conn.prepareStatement(query);
pstmt.setString(1, userName);  // 입력값이 바인딩 파라미터로 처리됨
ResultSet rs = pstmt.executeQuery();
```

`?`는 "여기에 값 하나가 들어온다"는 자리 표시(placeholder)다. `setString(1, userName)`은 첫 번째 `?` 자리에 문자열 값을 묶는다(바인딩). 핵심은 SQL 구조와 값이 따로 전달된다는 것이다.

![SQL 틀을 먼저 파싱해 구조를 확정하고, 값은 나중에 값 자리에만 들어가는 PreparedStatement](/images/study-database/23-prepared-statement-light.png)
![SQL 틀을 먼저 파싱해 구조를 확정하고, 값은 나중에 값 자리에만 들어가는 PreparedStatement](/images/study-database/23-prepared-statement-dark.png)

1. 애플리케이션이 `?`가 든 SQL 틀을 DB에 보낸다.
2. DB가 틀을 파싱해 구조를 확정한다. "users 테이블에서 username 컬럼이 값1과 같고 password 컬럼이 값2와 같은 행"이라는 구조는 이제 바뀌지 않는다.
3. 애플리케이션이 값을 따로 보낸다.
4. DB는 값을 이미 정해진 자리에 넣고 비교만 한다. 값 안의 따옴표, OR, `--`는 그냥 글자다.

앞의 공격 입력을 준비문으로 넣어 확인했다. MySQL은 SQL에서 직접 `PREPARE`와 `EXECUTE ... USING`으로 서버 측 준비문을 쓸 수 있다.

```sql
-- MySQL 8.4
PREPARE login FROM
  'SELECT id, username, role FROM users WHERE username = ? AND password = ?';
SET @u = 'admin', @p = ''' OR ''1''=''1';   -- 공격 입력 그대로
EXECUTE login USING @u, @p;
```

SQL 문자열 안에서 따옴표 하나는 `''`처럼 두 번 써서 나타낸다. 그래서 `''' OR ''1''=''1'`은 `' OR '1'='1`이라는 글자를 담은 값이다. 결과는 (결과 없음, 0행)이다. DB는 "비밀번호가 정확히 `' OR '1'='1`인 admin"을 찾았고 그런 행은 없다. 아이디에 `admin' -- `를 넣어도 0행이고, 정상 입력(`kim`, `kim1234`)을 넣으면 kim 한 행이 나온다. PostgreSQL도 같다.

```sql
-- PostgreSQL 18
PREPARE login(text, text) AS
  SELECT id, username, role FROM users WHERE username = $1 AND password = $2;
EXECUTE login('admin', ''' OR ''1''=''1');
```

결과는 (결과 없음, 0행)이다.

드라이버마다 준비문을 처리하는 방식은 조금 다르다. PostgreSQL JDBC 드라이버는 기본으로 SQL과 값을 따로 보내는 방식(확장 쿼리 프로토콜)을 쓴다. MySQL Connector/J는 기본값(`useServerPrepStmts=false`)에서 서버 준비문을 쓰지 않는다. 대신 드라이버가 값을 문자열 상수로 감싸고 특수 문자를 이스케이프해 SQL을 완성한 뒤 보낸다. 이때도 값 처리를 드라이버가 규칙대로 하므로 입력이 구조를 바꾸지 못한다. `useServerPrepStmts=true`로 바꾸면 서버 준비문을 쓴다.

JPA/Hibernate의 파라미터 바인딩(`@Query("... WHERE name = :name")`)도 내부적으로 PreparedStatement를 사용한다. MyBatis의 `#{}`도 마찬가지다. 반대로 ORM을 써도 쿼리 문자열을 직접 이어 붙이면 똑같이 뚫린다.

```java
// 위험: JPQL도 문자열로 이어 붙이면 인젝션이 된다
em.createQuery("SELECT u FROM User u WHERE u.name = '" + name + "'");

// 안전: 이름 있는 파라미터로 바인딩한다
em.createQuery("SELECT u FROM User u WHERE u.name = :name", User.class)
  .setParameter("name", name);
```

LIKE 검색도 값 자리이므로 바인딩한다. `WHERE name LIKE ?`에 `"%" + keyword + "%"`를 바인딩하면 인젝션은 막힌다. 다만 입력에 든 `%`, `_`는 와일드카드로 동작하므로, 글자 그대로 찾게 하려면 이스케이프한다. LIKE 검색의 성능 문제는 [LIKE 검색 최적화](/posts/database/2025-09-30-likesearch) 글에서 다룬다.

### 바인딩할 수 없는 자리 막기: ORDER BY, 테이블 이름

PreparedStatement의 `?`는 값(리터럴) 하나만 대신할 수 있다. 테이블 이름, 컬럼 이름, ASC/DESC 같은 SQL 구조에는 쓸 수 없다. 목록 화면의 "가격순, 최신순" 정렬처럼 이런 자리를 사용자가 고르게 하려면 다른 방법이 필요하다.

먼저 바인딩하면 무슨 일이 생기는지 확인했다. 상품 3개를 가격순으로 정렬하려고 `ORDER BY ?`에 `'price'`를 바인딩했다.

| id | name | price |
|---|---|---|
| 1 | pear | 300 |
| 2 | apple | 500 |
| 3 | melon | 100 |

결과는 위와 같이 넣은 순서 그대로다. `ORDER BY 'price'`는 "모든 행에 똑같은 글자 'price'를 기준으로 정렬하라"는 뜻이라 순서가 바뀌지 않는다. 진짜 `ORDER BY price`라면 3, 1, 2 순서(100, 300, 500)가 나와야 한다. 테이블 이름 자리(`FROM ?`)나 정렬 방향 자리(`ORDER BY price ?`)에 `?`를 쓰면 MySQL 8.4에서 `ERROR 1064 (42000)` 문법 오류가 난다. PostgreSQL 18에서도 `ORDER BY $1`은 정렬되지 않았고, `FROM $1`은 `syntax error at or near "$1"`이었다.

그래서 이런 자리는 허용 목록(allow-list)으로 막는다. 화면에서 받은 값을 SQL에 그대로 넣지 않고, 애플리케이션이 미리 정해 둔 값 가운데 하나로 바꿔 넣는다. OWASP SQL 인젝션 방지 치트시트도 같은 방법을 권한다.

```java
// 화면에서 받은 정렬 키 → 실제 컬럼 이름. 여기 없는 값은 거부한다
private static final Map<String, String> SORT_COLUMNS = Map.of(
        "name",   "name",
        "price",  "price",
        "newest", "created_at");

String column = SORT_COLUMNS.get(sortKey);
if (column == null) {
    throw new IllegalArgumentException("허용하지 않는 정렬 기준: " + sortKey);
}
String direction = "desc".equalsIgnoreCase(sortDir) ? "DESC" : "ASC";

String sql = "SELECT id, name, price FROM products WHERE category = ? "
           + "ORDER BY " + column + " " + direction;  // 허용 목록을 통과한 값만 이어 붙인다
PreparedStatement pstmt = conn.prepareStatement(sql);
pstmt.setString(1, category);                         // 값 자리는 여전히 바인딩한다
```

이 코드에서 SQL에 이어 붙는 글자는 `name`, `price`, `created_at`, `ASC`, `DESC`뿐이다. 모두 개발자가 쓴 글자이므로 사용자가 무엇을 보내도 SQL 구조를 바꿀 수 없다.

MyBatis에서는 이 차이가 문법으로 드러난다.

```xml
<!-- 안전: #{}는 PreparedStatement의 ? 바인딩이 된다 -->
<select id="findByName" resultType="User">
  SELECT id, name FROM users WHERE name = #{name}
</select>

<!-- 위험: ${}는 글자를 그대로 끼워 넣는다. 사용자 입력을 넣으면 인젝션이 된다 -->
<select id="findAllSorted" resultType="User">
  SELECT id, name FROM users ORDER BY ${sortColumn}
</select>
```

`${}`가 꼭 필요한 자리(정렬 컬럼, 동적 테이블 이름)에는 위 자바 코드처럼 허용 목록을 통과한 값만 넘긴다.

### 그 밖의 방어

PreparedStatement와 허용 목록이 주된 방어이고, 다음은 피해를 줄이는 보조 수단이다.

- 최소 권한: 인젝션이 성공해도 DDL이나 다른 데이터베이스 접근은 막힌다(2절).
- 오류 메시지 숨기기: DB 오류 원문(테이블 이름, SQL 일부)을 사용자에게 보여 주지 않는다. 공격자에게 구조를 알려 주는 셈이다. 오류는 서버 로그에만 남긴다.
- 입력 형식 검사: 숫자여야 하는 값은 숫자인지, 길이는 적당한지 검사한다. 보조 수단일 뿐 바인딩을 대신하지 못한다.
- 직접 이스케이프하지 않기: 따옴표를 직접 바꿔 막는 방식은 DBMS 문법과 설정마다 규칙이 달라 빈틈이 생기기 쉽다. OWASP는 이 방식을 "강하게 권하지 않는다(STRONGLY DISCOURAGED)"고 적는다.
- 저장 프로시저도 조심하기: 프로시저를 바인딩으로 호출해도, 프로시저 안에서 SQL 문자열을 이어 붙여 실행하면 같은 구멍이 생긴다.
- 여러 문장 허용 끄기: `allowMultiQueries=true` 같은 설정은 꼭 필요할 때만 켠다.

## 4. 감사 로그

이 절에서는 사고가 난 뒤 "누가 무엇을 했는지" 밝혀 주는 감사 로그를 본다. 권한과 인젝션 방어가 문을 잠그는 일이라면, 감사 로그는 출입 기록과 CCTV다. 막지는 못해도 무슨 일이 있었는지 알 수 있게 하고, 기록이 남는다는 사실만으로 내부자의 부정을 줄인다.

감사 로그(audit log)는 누가 언제 어떤 데이터에 접근했는지 기록한다. 한 줄에 다음을 담는다.

| 항목 | 예 |
|---|---|
| 누가 | DB 계정, 접속한 곳(IP), 애플리케이션의 실제 사용자 ID |
| 언제 | 시각 |
| 무엇을 | SQL 종류(SELECT, UPDATE, GRANT 등), 대상 테이블과 행 |
| 결과 | 성공·실패, 영향받은 행 수 |

모든 것을 남기면 성능과 저장 공간 부담이 크므로 중요한 것부터 남긴다. 로그인 실패, 권한 변경(GRANT, REVOKE), 스키마 변경(DDL), 개인정보가 든 테이블의 조회와 변경이 우선이다.

### MySQL에서 남기는 방법

MySQL Enterprise Audit 플러그인 또는 일반 버전의 `general_log`를 활용한다. Enterprise Audit은 상용판(MySQL Enterprise Edition)에 들어 있는 감사 전용 기능이다. 커뮤니티판에서 쓸 수 있는 `general_log`는 서버가 받은 모든 SQL을 기록하는 로그로, 기본값은 꺼짐이다(MySQL 8.4 컨테이너에서 `general_log = 0` 확인).

```sql
-- general_log 활성화 (모든 쿼리 기록, 성능 영향 있음)
SET GLOBAL general_log = 'ON';
SET GLOBAL general_log_file = '/var/log/mysql/general.log';

-- 특정 이벤트만 기록하는 트리거 방식 (애플리케이션 레벨 감사)
CREATE TABLE audit_log (
    log_id      INT AUTO_INCREMENT PRIMARY KEY,
    user_name   VARCHAR(100),
    action      VARCHAR(50),
    table_name  VARCHAR(100),
    record_id   INT,
    changed_at  DATETIME DEFAULT CURRENT_TIMESTAMP
);
```

`general_log`는 모든 쿼리를 남기므로 문제를 추적할 때 잠깐 켜는 용도에 가깝다. 상시 감사용으로 켜 두기는 부담이 크다.

위의 `audit_log` 테이블은 트리거로 채운다. 트리거(trigger)는 테이블에 INSERT, UPDATE, DELETE가 일어날 때 자동으로 실행되는 SQL이다([9장](/study/database/09-db-objects)). `users` 테이블의 행이 바뀔 때마다 기록을 남기는 트리거다.

```sql
DELIMITER //
CREATE TRIGGER trg_users_update_audit
AFTER UPDATE ON users
FOR EACH ROW
BEGIN
    INSERT INTO audit_log (user_name, action, table_name, record_id)
    VALUES (USER(), 'UPDATE', 'users', NEW.id);
END//
DELIMITER ;
```

- `DELIMITER //`: 트리거 본문 안에 `;`가 있으므로, 문장 끝 표시를 잠시 `//`로 바꾼다(mysql 클라이언트 명령).
- `AFTER UPDATE ON users FOR EACH ROW`: users의 행이 UPDATE된 뒤, 바뀐 행마다 한 번씩 실행한다.
- `USER()`: 지금 접속한 계정이다. `NEW.id`는 바뀐 행의 새 값 가운데 id다.

MySQL 8.4 컨테이너에서 2절의 애플리케이션 계정으로 `UPDATE users SET role = 'ADMIN' WHERE username = 'lee';`를 실행하자 `audit_log`에 다음 행이 생겼다(`changed_at`은 생략).

| log_id | user_name | action | table_name | record_id |
|---|---|---|---|---|
| 1 | app_user@localhost | UPDATE | users | 3 |

트리거 안에서는 `CURRENT_USER()`가 아니라 `USER()`를 써야 한다. 같은 트리거에서 둘을 함께 기록해 보니 `USER()`는 `app_user@localhost`, `CURRENT_USER()`는 트리거를 만든 계정인 `root@localhost`였다. 트리거는 만든 사람의 권한으로 실행되기 때문이다.

트리거 방식은 무엇이 바뀌었는지 남기는 데는 좋지만 한계도 있다. SELECT에는 트리거가 없어서 누가 데이터를 "읽었는지"는 남기지 못한다. 트리거가 실패하면 원래 UPDATE도 실패하고, 쓰기마다 INSERT가 하나씩 더 붙는다.

### PostgreSQL에서 남기는 방법

PostgreSQL은 `log_statement` 설정으로 쿼리를 서버 로그에 남긴다. 값은 `none`(기본값, PostgreSQL 18 컨테이너에서 확인), `ddl`(스키마 변경만), `mod`(DDL과 데이터 변경), `all`(전부)이다. 감사 전용으로는 pgAudit 확장을 많이 쓴다. 어떤 계정이 어떤 테이블에 무엇을 했는지 감사용 형식으로 남기고, 읽기(SELECT)도 대상에 넣을 수 있다.

### 감사 로그를 둘 때 주의할 점

- 실제 사용자는 애플리케이션이 남긴다. 애플리케이션은 커넥션 풀의 계정 하나로 접속하므로 DB 감사 로그에는 늘 `app_user`만 찍힌다. "고객 상담원 홍길동이 회원 123번 정보를 봤다"는 기록은 애플리케이션 로그에 남긴다.
- 감사 로그는 고칠 수 없는 곳에 둔다. DB 관리자가 자기 흔적을 지울 수 있다면 감사 로그가 아니다. 별도 로그 서버나 쓰기만 되는 저장소로 보낸다.
- 민감한 값이 로그에 남지 않게 한다. 쿼리 원문을 남기는 방식은 SQL 안의 개인정보나 키도 함께 남긴다.
- 성능과 저장 공간을 계산한다. 무엇을 남길지 고르고, 보관 기간을 정한다.

## 5. 암호화

이 절에서는 데이터를 암호화하는 세 자리를 본다. 데이터가 오가는 길(전송 구간), 디스크에 놓인 파일(저장 데이터), 특정 컬럼의 값이다. 1절 그림에서 TLS, TDE, 컬럼 암호화가 놓인 자리를 다시 보면 좋다. 각각 막는 위협이 다르다.

| 방식 | 설명 | 적용 대상 |
|------|------|-----------|
| TDE (Transparent Data Encryption) | 데이터 파일을 디스크에 저장할 때 자동 암호화 | 파일 시스템 탈취 방어 |
| 컬럼 암호화 | 특정 컬럼 값을 암호화해 저장 | 주민번호, 카드번호 등 민감 정보 |
| 전송 암호화 | DB-애플리케이션 간 통신을 TLS/SSL로 암호화 | 네트워크 도청 방어 |

같은 세 방식을 "누가 평문을 볼 수 있나"로 비교하면 차이가 더 분명하다.

| 방식 | 막는 것 | 막지 못하는 것 |
|---|---|---|
| 전송 암호화(TLS) | 네트워크 중간에서 엿보기 | DB에 접속한 사람의 조회, 디스크 파일 탈취 |
| TDE | 디스크, 데이터 파일 탈취 | SELECT 권한을 가진 계정(SQL 인젝션 포함)의 조회 |
| 컬럼 암호화 | 키 없이 그 컬럼을 보는 모든 사람(DB 관리자 포함) | 키를 가진 애플리케이션이 털린 경우 |

MySQL에서 TDE와 컬럼 암호화를 쓰는 예다. 아래 두 절에서 하나씩 풀어 본다.

```sql
-- MySQL TDE 활성화 (InnoDB)
ALTER TABLE users ENCRYPTION = 'Y';

-- 컬럼 암호화 예시 (AES)
INSERT INTO users (name, ssn)
VALUES ('홍길동', AES_ENCRYPT('920101-1234567', 'encryption_key'));

-- 복호화 조회
SELECT name, AES_DECRYPT(ssn, 'encryption_key') AS ssn FROM users;
```

실제 운영 환경에서는 키를 DB 서버에 직접 저장하지 않고 AWS KMS, HashiCorp Vault 같은 키 관리 서비스를 사용한다. 키 관리 서비스(KMS, Key Management Service)는 암호화 키를 만들고 보관하고 바꾸는 일을 맡는 별도 서비스다. 키와 암호화된 데이터를 같은 곳에 두면, 둘을 함께 훔쳐 가는 순간 암호화는 의미가 없어진다.

### 전송 구간 암호화: TLS

애플리케이션과 DB가 다른 서버에 있으면 SQL과 결과가 네트워크를 지나간다. 암호화하지 않으면 중간에서 엿보는 사람이 SQL 안의 개인정보와 결과를 그대로 읽는다. TLS(Transport Layer Security)는 이 통신을 암호화하는 규약이다. 웹의 HTTPS가 쓰는 것과 같은 기술이고, 예전 이름은 SSL이다.

MySQL 8.4 컨테이너에서 TCP로 접속하며 TLS를 요구하자 실제로 암호화된 연결이 맺어졌다.

```bash
mysql -h 127.0.0.1 --ssl-mode=REQUIRED -e "SHOW SESSION STATUS LIKE 'Ssl_version'; SHOW SESSION STATUS LIKE 'Ssl_cipher';"
```

| Variable_name | Value |
|---|---|
| Ssl_version | TLSv1.3 |
| Ssl_cipher | TLS_AES_128_GCM_SHA256 |

`--ssl-mode=DISABLED`로 접속하면 `Ssl_cipher`가 빈 값이다. 평문 연결이라는 뜻이다. 같은 서버 안에서 소켓 파일로 접속할 때도 빈 값이다. 네트워크를 지나지 않기 때문이다.

클라이언트 설정에서 가장 중요한 것은 "얼마나 엄격하게 요구하느냐"다. MySQL Connector/J의 `sslMode` 값이다.

| sslMode | 동작 |
|---|---|
| `DISABLED` | 암호화하지 않는다 |
| `PREFERRED`(기본값) | 서버가 TLS를 지원하면 암호화하고, 아니면 조용히 평문으로 붙는다 |
| `REQUIRED` | 암호화하지 못하면 접속을 실패시킨다. 서버 인증서는 확인하지 않는다 |
| `VERIFY_CA` | REQUIRED에 더해 서버 인증서가 믿을 수 있는 기관(CA)이 발급한 것인지 확인한다 |
| `VERIFY_IDENTITY` | VERIFY_CA에 더해 인증서가 접속한 호스트 이름과 맞는지까지 확인한다 |

기본값 PREFERRED는 누군가 중간에서 TLS를 막으면 평문으로 내려앉는다. REQUIRED는 암호화는 하지만 상대가 진짜 DB 서버인지 확인하지 않아, 중간에서 서버인 척하는 공격(중간자 공격)에 속을 수 있다. 운영 환경에서는 `VERIFY_IDENTITY`를 쓴다. PostgreSQL 클라이언트는 `sslmode` 값(`disable`, `allow`, `prefer`, `require`, `verify-ca`, `verify-full`)으로 고르고, `verify-full`이 인증서와 호스트 이름까지 확인한다.

서버 쪽에서 평문 접속을 아예 거부할 수도 있다. MySQL은 `require_secure_transport = ON`(기본값 OFF)으로 서버 전체에, `ALTER USER 'app_user'@'%' REQUIRE SSL;`로 계정 하나에 TLS를 강제한다. 컨테이너에서 계정에 `REQUIRE SSL`을 건 뒤 `--ssl-mode=DISABLED`로 TCP 접속하자 `ERROR 1045 (28000): Access denied for user` 오류로 거부됐다. PostgreSQL은 `pg_hba.conf`에 `hostssl`로 시작하는 줄을 써서 TLS 연결만 받는다. 검증용 PostgreSQL 컨테이너는 `SHOW ssl;`이 `off`였다. 인증서를 넣고 켜야 TLS를 쓸 수 있다.

### 저장 데이터 암호화: TDE

TDE(Transparent Data Encryption, 투명한 데이터 암호화)는 DB가 데이터를 디스크에 쓸 때 암호화하고 읽을 때 복호화하는 방식이다. 애플리케이션과 SQL은 아무것도 바꾸지 않아도 되어서 "투명"하다고 부른다. 디스크를 통째로 도난당하거나 데이터 파일이 복사돼 나가도 키가 없으면 읽지 못한다.

MySQL은 InnoDB 테이블마다 `ENCRYPTION = 'Y'`로 켠다. 이 기능을 쓰려면 먼저 키링(keyring)을 설정해야 한다. 키링은 암호화 키를 보관하는 부품으로, 서버가 시작할 때 함께 올라와야 한다. 모든 MySQL 판에 `component_keyring_file` 컴포넌트(키를 서버의 파일에 보관)가 있고, 상용판에는 KMS나 Vault와 연동하는 키링이 더 있다. 키링 없이 실행하면 다음 오류가 난다(MySQL 8.4 컨테이너에서 확인).

```
ERROR 3185 (HY000): Can't find master key from keyring, please check in the server log if a keyring is loaded and initialized successfully.
```

InnoDB는 키를 두 층으로 쓴다. 테이블스페이스(테이블 데이터 파일)마다 테이블스페이스 키가 있고, 이 키를 마스터 키로 암호화해 파일 머리에 둔다. 마스터 키는 키링에만 있다. 그래서 데이터 파일만 훔쳐서는 풀 수 없다.

알아 둘 점이다(MySQL 8.4 공식 문서 기준).

- 이미 있는 테이블에 켜면 테이블을 통째로 다시 만든다(COPY 방식). 큰 테이블은 시간이 걸린다.
- 리두 로그와 언두 로그는 `innodb_redo_log_encrypt`, `innodb_undo_log_encrypt`를 따로 켜야 암호화된다.
- TDE는 디스크에 놓인 파일만 지킨다. 메모리로 읽어 들인 데이터는 평문이고, SELECT 권한이 있으면 평문이 그대로 보인다. `mysqldump`처럼 SQL로 뜬 논리 백업 파일도 평문이므로 백업은 따로 암호화한다.

PostgreSQL 본체에는 TDE가 없다(18 기준). 디스크나 볼륨 자체를 암호화하거나(운영체제의 디스크 암호화, 클라우드 저장소 암호화), TDE를 지원하는 별도 배포판(예: Percona의 pg_tde)을 쓴다. AWS RDS 같은 클라우드 DB는 저장소 암호화 옵션을 켜는 방식으로 같은 효과를 낸다.

### 컬럼 암호화

컬럼 암호화는 특정 컬럼 값만 암호화해 저장하는 방식이다. 주민등록번호, 카드 번호처럼 꼭 지켜야 하는 값에 쓴다. TDE와 달리 SELECT 권한이 있어도 키가 없으면 못 읽는다. 앞 예제의 `AES_ENCRYPT`를 MySQL 8.4에서 실행했다. 암호문은 글자가 아닌 바이트이므로 컬럼은 `VARBINARY`로 만들었다. 두 사람에게 같은 번호를 넣고 암호문을 16진수(`HEX()`)로 보면 다음과 같다.

| name | HEX(ssn) | 바이트 수 |
|---|---|---|
| 홍길동 | FE8D2E7D3BE6F3172E8F7319B0CE8A47 | 16 |
| 김철수 | FE8D2E7D3BE6F3172E8F7319B0CE8A47 | 16 |

`AES_DECRYPT(ssn, 'encryption_key')`로 읽으면 두 행 모두 `920101-1234567`이 나오고(바이트로 나오므로 `CAST(... AS CHAR)`로 글자로 바꿨다), 키가 틀리면 `NULL`이 나온다.

위 결과에서 문제가 하나 보인다. 두 사람의 암호문이 똑같다. MySQL `AES_ENCRYPT`의 기본 모드가 `aes-128-ecb`(컨테이너에서 `block_encryption_mode` 확인)이기 때문이다. ECB 모드는 같은 평문을 늘 같은 암호문으로 바꾼다. 키를 몰라도 "이 두 사람은 주민등록번호가 같다"는 것이 드러나고, 흔한 값은 빈도로 짐작당할 수 있다. 행마다 다른 무작위 값(IV, 초기화 벡터)을 섞는 모드를 써야 한다.

```sql
SET SESSION block_encryption_mode = 'aes-256-cbc';
SET @key = SHA2('encryption_key', 256);
SET @iv1 = RANDOM_BYTES(16), @iv2 = RANDOM_BYTES(16);
SELECT HEX(AES_ENCRYPT('920101-1234567', @key, @iv1)) AS row1,
       HEX(AES_ENCRYPT('920101-1234567', @key, @iv2)) AS row2;
```

| row1 | row2 |
|---|---|
| 6F793AC6DB7EB77F9040C5B27960541A | DBE72496994DB1BA3A3B1BAE00A4D9B9 |

같은 번호인데 암호문이 다르다(IV가 무작위라 실행할 때마다 값이 바뀐다). 복호화할 때도 같은 IV가 필요하므로, IV는 암호문과 함께 행에 저장한다. IV는 비밀이 아니다.

DB 함수로 암호화할 때 더 큰 문제는 키다. 키가 SQL 문에 그대로 들어가므로 쿼리 로그(`general_log`, 슬로 쿼리 로그)나 모니터링 화면에 키가 남을 수 있다. 그래서 실무에서는 애플리케이션에서 암호화하고 DB에는 암호문만 저장하는 방식을 많이 쓴다. Spring과 JPA라면 `AttributeConverter`로 엔티티 필드를 저장할 때 암호화하고 읽을 때 복호화한다. 키는 KMS에서 받아 온다.

컬럼 암호화의 대가도 알아 둔다. 암호화한 컬럼으로는 범위 검색, 정렬, LIKE 검색을 할 수 없고, 인덱스도 제 역할을 못 한다. 같은 값 찾기만 필요하면 비밀 키를 섞어 계산한 해시(HMAC) 값을 검색용 컬럼으로 따로 두는 방법을 쓴다. 키 없이 계산한 해시는 주민등록번호처럼 경우의 수가 적은 값이면 전부 대입해 볼 수 있어 안전하지 않다. 이런 비용이 있으니 컬럼 암호화는 정말 지켜야 하는 컬럼에만 쓴다.

## 6. 비밀번호 저장: 암호화가 아니라 해시

이 절에서는 비밀번호를 저장하는 올바른 방법을 본다. 비밀번호는 5절의 암호화로 지키지 않는다. 결론부터 말하면 솔트를 넣은 느린 단방향 해시로 저장한다.

### 암호화와 해시의 차이

암호화는 키로 잠그고 같은(또는 짝이 되는) 키로 다시 여는 양방향 변환이다. 해시(hash)는 입력을 정해진 길이의 값으로 바꾸는 단방향 계산이다. 해시 값에서 원래 입력을 거꾸로 계산해 낼 수 없다. 믹서기에 과일을 갈면 주스는 만들 수 있지만 주스를 다시 과일로 되돌릴 수 없는 것과 같다.

![암호화는 키로 되돌릴 수 있고, 해시는 되돌릴 수 없으며 솔트를 섞어 계산한다](/images/study-database/23-hash-vs-encryption-light.png)
![암호화는 키로 되돌릴 수 있고, 해시는 되돌릴 수 없으며 솔트를 섞어 계산한다](/images/study-database/23-hash-vs-encryption-dark.png)

| 구분 | 암호화 | 해시 |
|---|---|---|
| 방향 | 양방향(키로 복호화) | 단방향(되돌릴 수 없음) |
| 키 | 필요 | 필요 없음 |
| 결과 길이 | 입력 길이에 따라 달라짐 | 입력과 상관없이 고정 |
| 같은 입력 | 모드에 따라 다름(IV를 쓰면 매번 다름) | 늘 같은 결과(솔트를 넣으면 솔트마다 다름) |
| 쓰임 | 주민등록번호, 카드 번호처럼 다시 읽어야 하는 값 | 비밀번호, 파일이 바뀌지 않았는지 확인 |

비밀번호는 다시 읽을 일이 없다. 로그인할 때 입력한 비밀번호를 같은 방식으로 해시해 저장된 값과 같은지만 보면 된다. 그래서 비밀번호를 암호화로 저장하면 얻는 것 없이 위험만 생긴다. 키가 새는 순간 모든 회원의 비밀번호가 평문으로 풀린다. 해시로 저장하면 DB가 통째로 새어도 원래 비밀번호가 바로 드러나지 않는다. "비밀번호 찾기"에서 원래 비밀번호를 알려 주는 서비스가 있다면, 평문이나 암호화로 저장한다는 뜻이다. 해시로 저장하면 알려 줄 수 없으니 재설정 링크를 보낸다.

### 빠른 해시로는 부족하다: 솔트와 느린 해시

해시라고 다 같지 않다. SHA-256은 널리 쓰는 해시 함수이지만 비밀번호용으로는 맞지 않다. 두 가지 이유를 실험으로 보자. Apple M3 노트북에서 파이썬(CPU 한 코어)으로 계산했다.

첫째, 같은 비밀번호는 늘 같은 해시가 된다. `kim1234`를 SHA-256으로 두 번 해시하면 두 번 모두 아래 값이다.

```
2eea0e612d40dc38bad03de71dcfba856db5cff90a9e66f2d41afd5ccba15d22
```

두 회원의 해시가 같으면 비밀번호도 같다는 뜻이다. 공격자는 흔한 비밀번호 수백만 개의 해시를 미리 계산해 표로 만들어 두고(레인보 테이블), 새어 나온 해시를 표에서 찾기만 하면 된다.

둘째, 너무 빠르다. SHA-256은 이 노트북의 파이썬 한 코어에서도 초당 약 280만~300만 번 계산됐다. 그래픽 카드를 쓰는 공격자는 이보다 훨씬 빠르게 후보 비밀번호를 대입해 본다. 짧은 비밀번호는 금방 맞혀진다.

이 두 문제를 푸는 것이 솔트와 느린 해시다.

- 솔트(salt): 사용자마다 따로 만드는 무작위 값이다. 비밀번호에 솔트를 섞어 해시하면 같은 비밀번호라도 사람마다 해시가 달라진다. 미리 만든 표가 쓸모없어지고, 공격자는 사람마다 따로 계산해야 한다. 솔트는 비밀이 아니어서 해시와 함께 저장한다.
- 느린 해시: 계산을 일부러 수천~수만 번 되풀이하거나 메모리를 많이 쓰게 만든 해시다. 되풀이 횟수를 정하는 값을 작업 계수(work factor) 또는 비용(cost)이라고 한다. 로그인 한 번에 0.1초 걸리는 것은 사용자에게 문제가 안 되지만, 후보 수십억 개를 대입해야 하는 공격자에게는 치명적이다.

bcrypt로 같은 비밀번호를 두 번 해시하면 결과가 다르다. 솔트를 매번 새로 만들기 때문이다.

```
$2b$12$icHES20aw5riqdKsDD9LbOuGO.Jeu8Sm5krK4tP.Vjh6yNdTIYC3y
$2b$12$hV5s/ILL7MOd2Y2dSrjMWuvl7uCx6MDxYo8eLNCKKPk7nrN6Dnf.u
```

60글자 안에 필요한 것이 모두 들어 있다. 첫 줄을 나눠 읽으면 다음과 같다.

| 부분 | 값 | 뜻 |
|---|---|---|
| 알고리즘 | `$2b$` | bcrypt 형식 버전 |
| 비용 | `12$` | 2의 12제곱 번 되풀이 |
| 솔트 | `icHES20aw5riqdKsDD9LbO` | 22글자 |
| 해시 | `uGO.Jeu8Sm5krK4tP.Vjh6yNdTIYC3y` | 31글자 |

로그인할 때는 저장된 문자열에서 비용과 솔트를 꺼내, 입력한 비밀번호를 같은 조건으로 해시해 비교한다. 그래서 솔트를 따로 저장할 컬럼이 필요 없다. 같은 노트북에서 잰 속도는 다음과 같다.

| 방식 | 한 번 계산 시간 | 1초에 계산하는 횟수 |
|---|---|---|
| SHA-256 | 약 0.00035ms | 약 280만~300만 번 |
| bcrypt 비용 10 | 약 55ms | 약 18번 |
| bcrypt 비용 12 | 약 220ms | 약 4.5번 |

bcrypt 비용 10은 SHA-256보다 약 15만 배 느리다. 비용을 1 올리면 시간이 두 배가 된다(10에서 12로 올리면 약 4배). 서버가 빨라지면 비용을 올려 속도를 맞춘다.

### 어떤 알고리즘을 쓰나

OWASP 비밀번호 저장 치트시트의 권장은 다음과 같다. 설정 값은 이보다 낮추지 말라는 최소 기준이다.

| 알고리즘 | 최소 설정 | 언제 |
|---|---|---|
| Argon2id | 메모리 19MiB, 반복 2회, 병렬도 1 이상 | 첫째 선택 |
| scrypt | CPU·메모리 비용 2의 17제곱, 블록 크기 8, 병렬도 1 이상 | Argon2id를 쓸 수 없을 때 |
| bcrypt | 비용 10 이상, 비밀번호 72바이트 제한 | 기존 시스템 |
| PBKDF2 | HMAC-SHA-256, 반복 60만 회 이상 | FIPS-140(미국 정부 보안 기준) 준수가 필요할 때 |

bcrypt는 비밀번호의 앞 72바이트만 쓴다. 한글은 UTF-8에서 한 글자가 3바이트라 24글자까지만 반영된다. 이 장에서 쓴 파이썬 bcrypt 4.0.1로 확인하면, 72바이트 뒤에 글자를 더 붙여도 앞 72바이트가 같으면 같은 비밀번호로 통과했다. 같은 라이브러리도 5.0.0부터는 72바이트를 넘는 비밀번호에 오류를 낸다. 아주 긴 비밀번호를 허용한다면 Argon2id가 낫다.

Spring Security는 이 알고리즘들을 `PasswordEncoder`로 제공한다. `BCryptPasswordEncoder`의 기본 비용은 10이고, Spring 문서는 서버에서 비밀번호 확인 한 번이 약 1초 걸리도록 조정하라고 권한다.

```java
PasswordEncoder encoder = new BCryptPasswordEncoder(12);   // 비용 12

// 가입: 해시를 만들어 저장한다. 솔트는 알아서 만들어 결과 문자열에 넣는다
String hash = encoder.encode(rawPassword);

// 로그인: 입력한 비밀번호를 같은 방식으로 해시해 비교한다
boolean ok = encoder.matches(inputPassword, hash);
```

`Argon2PasswordEncoder`도 같은 방식으로 쓴다. 3절의 로그인 예제를 바로잡으면, 비밀번호는 SQL에서 비교하지 않는다. 아이디로 해시를 꺼내고(바인딩으로), 비교는 애플리케이션에서 한다.

```java
String sql = "SELECT id, password_hash, role FROM users WHERE username = ?";
PreparedStatement pstmt = conn.prepareStatement(sql);
pstmt.setString(1, username);
ResultSet rs = pstmt.executeQuery();
boolean loginOk = rs.next() && encoder.matches(password, rs.getString("password_hash"));
```

해시를 담는 컬럼은 알고리즘을 나중에 바꿀 수 있게 넉넉히 잡는다(bcrypt는 60글자지만 다른 형식은 더 길다). 솔트에 더해, DB 밖(설정 파일이나 KMS)에 둔 비밀 값을 하나 더 섞는 페퍼(pepper)를 쓰기도 한다. DB만 새어 나가면 페퍼가 없어 대입 공격도 시작할 수 없다.

DBMS도 자기 계정의 비밀번호를 같은 원리로 저장한다. PostgreSQL 18의 기본 `password_encryption`은 `scram-sha-256`(솔트를 넣고 4,096번 반복)이고, MySQL 8.4의 기본 인증 방식은 `caching_sha2_password`다.

::: tip 핵심 정리
- 사용자에게는 최소 권한만 부여한다. 애플리케이션 계정에는 서비스 DB의 SELECT, INSERT, UPDATE, DELETE만 주고 DDL과 GRANT는 주지 않는다.
- SQL 인젝션 방어의 핵심은 PreparedStatement의 파라미터 바인딩이다. SQL 구조와 값이 따로 전달되어 입력이 구조를 바꾸지 못한다. 바인딩할 수 없는 자리(ORDER BY, 테이블 이름)는 허용 목록으로 막는다.
- 감사 로그는 누가, 언제, 무엇을 했는지 남긴다. 실제 사용자는 애플리케이션이 남기고, 로그는 고칠 수 없는 곳에 둔다.
- 민감 데이터는 TDE 또는 컬럼 암호화로 보호하고, 오가는 길은 TLS(인증서 검증까지)로 지킨다. 키는 DB 밖의 키 관리 서비스에 둔다.
- 비밀번호는 암호화가 아니라 솔트를 넣은 느린 단방향 해시(Argon2id, bcrypt)로 저장한다.
:::

## 다음 챕터

- 다음: [24장 분산 데이터베이스: CAP, 2PC, 샤딩](/study/database/24-distributed-db)
