---
title: "SQL 인젝션"
description: "주문 조회 창에 잘못 들어간 작은따옴표 하나에서 시작해 입력이 쿼리가 되는 과정을 따라간다. 값은 따로 보내고 이름은 목록에서 고르게 고친 다음, 무엇이 나갔는지 로그로 확인한다."
date: 2026-12-24
tags: [데이터베이스, 보안, SQL 인젝션, PreparedStatement, JDBC]
prev: /study/database/59-accounts-privileges
next: /study/database/61-encryption-audit
---

# SQL 인젝션

## 면접 질문

::: details Q1. (기본) SQL 인젝션이란 무엇이고 어떻게 막는가?
입력한 글자가 값으로 남지 않고 SQL의 문법으로 읽혀, 데이터베이스가 개발자의 뜻과 다른 일을 하게 되는 공격이다. 입력을 문자열로 이어 붙여 쿼리를 만들 때 생긴다. 막는 길은 값과 문장을 섞지 않는 것이다. 값은 `PreparedStatement`의 물음표 자리에 따로 보내고, 정렬할 컬럼처럼 물음표를 둘 수 없는 이름은 코드에 적어 둔 허용 목록에서 고른다. 그 위에 권한을 줄인 계정과 감춘 오류 메시지를 겹쳐 둔다.
:::

::: details Q2. (기본) PreparedStatement는 왜 SQL 인젝션을 막아 주는가?
문장의 뼈대를 먼저 정하고, 나중에 온 값은 값으로만 넣기 때문이다. 서버에서 준비하는 방식이면 데이터베이스가 물음표가 뚫린 문장을 먼저 해석해 할 일을 정하고 값은 따로 받는다. 값에 무엇이 적혀 있든 정해진 일은 바뀌지 않는다. MySQL의 자바 드라이버는 기본값에서 서버에 준비를 맡기지 않고, 값 속의 따옴표를 겹쳐 감싼 문장을 완성해 보낸다. 길은 달라도 값이 따옴표 밖으로 나오지 못하는 것은 같다.
:::

::: details Q3. (심화) PreparedStatement를 쓰면 무조건 안전한가?
아니다. 입력을 이어 붙인 문장을 `prepareStatement`에 넘기면, 이미 뜻이 바뀐 문장을 준비하는 것이라 그대로 뚫린다. 물음표 자리에는 값만 들어간다는 한계도 있다. `ORDER BY ?`에 컬럼 이름을 묶으면 오류도 없이 정렬이 되지 않고, 테이블 이름 자리에 두면 문법 오류가 난다. 이런 자리에는 입력을 이어 붙이지 말고, 쓸 수 있는 이름을 코드에 적어 두고 그 가운데서 고르게 한다.
:::

::: details Q4. (심화) JPA나 MyBatis를 쓰면 SQL 인젝션을 걱정하지 않아도 되는가?
라이브러리가 지어 주는 쿼리는 값을 따로 보내므로 안전하다. 위험한 곳은 사람이 글자를 이어 붙이는 자리다. JPA에서는 `createQuery`나 `createNativeQuery`에 입력을 이어 붙여 넘기는 곳이고, MyBatis에서는 받은 글자를 그대로 박는 `${}`를 쓴 곳이다. 값은 `:email`과 `setParameter`로, MyBatis에서는 `#{}`로 보낸다. 정렬 때문에 `${}`가 꼭 필요하면 허용 목록에서 고른 글자만 넘긴다.
:::

::: details Q5. (심화) 작은따옴표를 지우거나 두 번 겹치는 함수를 직접 만들면 안 되는가?
권하지 않는다. 작은따옴표는 이름이나 이메일에 실제로 쓰이는 글자라 지우면 멀쩡한 손님이 막힌다. 겹치는 것도 서버의 설정과 문자 집합에 따라 무엇을 바꿔야 하는지가 달라서 손으로 맞추면 빈틈이 생기고, 한 군데에서 부르는 것을 잊으면 그 자리가 뚫린다. 값을 따로 보내면 이런 고민이 없어진다. 입력 검사는 번호나 날짜처럼 모양이 정해진 값을 그 타입으로 받는 데 쓴다.
:::

::: info 학습 목표
- 입력한 글자가 SQL의 문법이 되는 과정을 한 걸음씩 설명할 수 있다.
- 이어 붙인 쿼리를 값을 따로 보내는 쿼리로 고치고, 서버에 무엇이 갔는지 로그로 확인할 수 있다.
- 정렬할 컬럼처럼 값으로 보낼 수 없는 자리를 허용 목록으로 처리할 수 있다.
- ORM과 MyBatis를 쓰는 코드에서 입력을 이어 붙인 자리를 찾아낼 수 있다.
:::

::: tip 시작하기 전에
자바로 쿼리를 보내는 코드는 [2장](/study/database/02-first-query)에, 앱의 계정 `shop_app`을 따로 만든 까닭은 [59장](/study/database/59-accounts-privileges)에 있다.
:::

계정을 나누고 며칠 뒤, 민지가 화면을 찍은 사진을 보내왔다. 주문이 어디까지 왔나 보려고 주문 조회 창에 주문 번호 20418과 이메일을 적었는데, 알아볼 수 없는 영어만 떴다고 했다.

```text
You have an error in your SQL syntax; check the manual that corresponds to your MySQL server version for the right syntax to use near ''minji@customer.example''' at line 1
```

이메일 칸에 무엇을 적었는지 물어보니 맨 끝에 작은따옴표 하나가 딸려 있었다. 엔터를 누르다가 바로 왼쪽의 키를 함께 누른 것이다. 소라는 오타라며 넘기려 했지만 개발자는 얼굴이 굳었다. 이메일을 틀리게 적었으면 그런 주문이 없다는 말이 나와야 한다. SQL 문법이 틀렸다는 말이 나왔다면, 손님이 친 글자를 데이터베이스가 SQL로 읽었다는 뜻이다.

## 1. 글자 하나가 문법이 되기까지

주문 조회 화면은 손님이 적은 번호와 이메일로 주문을 찾는다. 코드는 2장에서 처음 짠 자바와 크게 다르지 않았다. 적은 값 둘을 문장 사이에 끼워 넣고, 다 이어진 글을 데이터베이스에 보낸다.

```java
String sql = "SELECT o.id, m.name, o.status "
    + "FROM orders o "
    + "JOIN member m ON o.member_id = m.id "
    + "WHERE o.id = " + orderId + " AND m.email = '" + email + "'";

try (var stmt = con.createStatement();
     var rs = stmt.executeQuery(sql)) {
  …
}
```

민지가 이메일을 제대로 적으면 이런 문장이 완성된다.

```sql
SELECT o.id, m.name, o.status
FROM orders o
JOIN member m ON o.member_id = m.id
WHERE o.id = 20418 AND m.email = 'minji@customer.example';
```

| id | name | status |
|---:|---|---|
| 20418 | 민지네 농장 | paid |

작은따옴표는 글자로 된 값이 어디서 시작해 어디서 끝나는지 알리는 표시다. 이 표시를 붙인 사람은 개발자인데, 손님이 적은 글자 속에도 똑같은 표시가 들어올 수 있다. 민지가 함께 누른 따옴표까지 이으면 마지막 줄이 이렇게 된다.

```text
WHERE o.id = 20418 AND m.email = 'minji@customer.example''
```

SQL에는 값 속에 따옴표를 넣고 싶으면 두 번 겹쳐 적는다는 약속이 있다. 데이터베이스는 그 약속대로 끝의 `''`를 값 속의 따옴표 하나로 읽었다. 그러고 나니 값을 닫는 표시가 아직 나오지 않았는데 문장이 끝나 버렸다. 민지가 본 것이 그 오류다.

이번에는 문법이 어긋나서 오류로 끝났다. 뒤에 글자를 조금 더 적어 문법까지 맞춰 주면 어떻게 될까. 개발자는 연습용 서버에 같은 코드를 띄우고 이메일 칸에 이렇게 적어 보았다.

```text
' OR '1'='1
```

오류가 나지 않았다. 대신 가게의 주문 열세 건이 모두 나왔다.

```text
20408 언덕농원 done
20413 언덕농원 done
20406 민지네 농장 done
…
```

코드가 앞뒤로 붙인 따옴표까지 이어 놓고 누가 적은 글자인지, 데이터베이스는 어떻게 읽었는지를 맞춰 보면 까닭이 보인다.

![같은 조건문을 위에는 적은 사람으로, 아래에는 데이터베이스가 읽은 뜻으로 나눠 색칠한 두 줄](/images/study-database/60-two-readings-light.png)
![같은 조건문을 위에는 적은 사람으로, 아래에는 데이터베이스가 읽은 뜻으로 나눠 색칠한 두 줄](/images/study-database/60-two-readings-dark.png)

두 줄의 글자는 똑같은데 나뉘는 자리가 한 칸 어긋나 있다. 손님이 적은 첫 글자가 개발자가 연 따옴표를 닫아 버렸기 때문이다. 이메일은 거기서 빈 글자로 끝났고, 그 뒤에 적힌 것은 이제 값이 아니다. `OR`는 SQL의 `OR`가 되고, `'1'='1`은 개발자가 붙인 마지막 따옴표를 만나 `'1'='1'`이라는 비교가 된다. `AND`가 `OR`보다 먼저 묶이니([11장](/study/database/11-select-where)) 조건은 번호와 이메일이 맞거나, 아니면 1이 1과 같으면 된다는 말로 읽힌다. 1은 언제나 1과 같으므로 모든 주문이 나온다.

이렇게 값이어야 할 글자를 SQL의 문법으로 읽히게 해서 데이터베이스에 엉뚱한 일을 시키는 공격이 **SQL 인젝션**(SQL Injection)이다. SQL 삽입이라고 옮기기도 한다. 조회 창 하나만 있으면 로그인하지 않은 사람도 남의 주문을 모두 가져갈 수 있다. 2024년에는 어느 병원의 홈페이지가 이 수법에 당해 회원 188,481명의 정보를 잃었다([보안 10장](/study/security/10-injection-rce)).

할 수 있는 일은 이것만이 아니다. 끝에 `--`와 빈칸을 붙이면 그 줄의 나머지가 주석이 된다. 로그인하는 쿼리였다면 비밀번호를 견주는 조건이 통째로 사라진다. `UNION`([19장](/study/database/19-set-operations))을 이어 붙이면 이 화면과 상관없는 테이블의 행까지 딸려 나온다. 공격의 갈래는 [정보보안기사 71장](/study/infosec-engineer/71-injection)이 하나씩 풀어 두었으니, 여기서는 막는 쪽을 본다.

## 2. 값을 따로 보내기

이어 붙이고 나면 문장은 그저 한 줄의 글자다. 어디까지가 개발자의 것이고 어디부터가 손님의 것인지는 잇는 순간 사라져서, 받는 쪽이 되살릴 방법이 없다. 그러니 섞은 다음에 가려내려 하지 말고 처음부터 섞지 않는다. 문장에는 값이 들어갈 자리만 비워 두고, 값은 따로 건넨다.

```java
String sql = "SELECT o.id, m.name, o.status "
    + "FROM orders o "
    + "JOIN member m ON o.member_id = m.id "
    + "WHERE o.id = ? AND m.email = ?";

try (var stmt = con.prepareStatement(sql)) {
  stmt.setInt(1, orderId);
  stmt.setString(2, email);
  try (var rs = stmt.executeQuery()) {
    …
  }
}
```

물음표 하나가 값 하나의 자리이고, 이것을 자리표시자(Placeholder)라고 한다. `setInt`와 `setString`은 앞에서부터 센 번호로 그 자리에 값을 묶는다(바인딩, Binding).

이렇게 뼈대를 먼저 정해 두고 값은 나중에 채우는 문장을 **준비된 문장**(Prepared Statement)이라고 부른다. 자바의 `PreparedStatement`가 바로 그 이름이다. 세 가지 입력을 고치기 전과 뒤의 코드에 똑같이 넣어 보았다.

| 이메일 칸에 적은 것 | 이어 붙인 코드 | 자리를 비운 코드 |
|---|---|---|
| `minji@customer.example` | 1행 | 1행 |
| `minji@customer.example'` | 문법 오류 | 0행 |
| `' OR '1'='1` | 13행 | 0행 |

자리를 비운 코드에서는 따옴표도 `OR`도 찾을 이메일의 글자일 뿐이다. 그런 이메일을 쓰는 회원이 없으니 0행이 나온다. 그렇다고 따옴표를 못 쓰게 막은 것도 아니다. 작은따옴표는 이메일 주소에 [쓸 수 있는 글자](https://www.rfc-editor.org/rfc/rfc5322.html#section-3.2.3)라서, `d'amico@farm.example`로 가입하는 손님도 있을 수 있다. 그런 회원을 하나 만들어 찾아보니 이어 붙인 코드는 문법 오류를 냈고, 자리를 비운 코드는 제대로 찾아냈다.

### 서버가 받은 것을 들여다보기

정말 따로 가는지는 서버 쪽에서 볼 수 있다. MySQL에는 받은 문장을 하나하나 적는 일반 로그(General Query Log)가 있다. 적는 양이 많아 평소에는 꺼져 있으므로, 연습용 서버에서만 켠다.

```text
mysql> SET GLOBAL log_output = 'TABLE';
mysql> SET GLOBAL general_log = ON;
```

이제부터 받은 문장이 `mysql.general_log`라는 테이블에 쌓인다. 글자가 아니라 바이트로 적혀 있으니 글자로 바꿔 꺼낸다.

```sql
SELECT command_type, CONVERT(argument USING utf8mb4) AS statement
FROM mysql.general_log
ORDER BY event_time;
```

앞의 표에서 맨 아래에 있는 입력을 세 가지 방법으로 보내고, 꺼낸 것에서 `WHERE` 줄만 옮겼다.

```text
이어 붙인 코드
  Query    WHERE o.id = 20418 AND m.email = '' OR '1'='1'

자리를 비운 코드
  Query    WHERE o.id = 20418 AND m.email = ''' OR ''1''=''1'

자리를 비운 코드, 접속 문자열에 useServerPrepStmts=true
  Prepare  WHERE o.id = ? AND m.email = ?
  Execute  WHERE o.id = 20418 AND m.email = '\' OR \'1\'=\'1'
```

가운데 것이 뜻밖이다. 물음표를 보낸 줄 알았는데 값이 박힌 문장 하나가 갔다. MySQL의 자바 드라이버는 [기본값에서](https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-prepared-statements.html) 문장을 제 손으로 완성해 보내기 때문이다. 대신 값을 따옴표로 감싸면서 그 속의 따옴표를 모두 둘로 겹쳐 놓는다. 1절의 약속대로 읽어 보자. 맨 앞의 `'`가 값을 열고, 뒤따르는 `''`는 값 속의 따옴표 하나다. 값은 맨 끝에 가서야 닫히므로 `OR`는 그 안에 갇힌 글자가 된다.

접속 문자열에 `useServerPrepStmts=true`를 붙이면 정말로 둘이 따로 간다. 서버는 물음표가 뚫린 문장을 먼저 읽어 할 일을 정해 두고, 값은 그다음에 받는다. 할 일이 이미 정해졌으니 값에 무엇이 적혀 있든 조건이 늘어나지 않는다. `Execute` 줄에 값이 끼어 보이는 것은 로그가 사람이 읽기 좋게 채워 적은 것이다. 거기 나온 `\'`는 `''`처럼 값 속의 따옴표 하나를 뜻한다. 다 보았으면 `SET GLOBAL general_log = OFF`로 로그를 끈다.

![드라이버가 값을 감싸 한 번에 보내는 길과, 문장을 먼저 보내고 값을 나중에 보내는 길을 위아래로 놓은 그림](/images/study-database/60-prepare-execute-light.png)
![드라이버가 값을 감싸 한 번에 보내는 길과, 문장을 먼저 보내고 값을 나중에 보내는 길을 위아래로 놓은 그림](/images/study-database/60-prepare-execute-dark.png)

위의 길은 한 번에 끝나고 아래의 길은 두 번 오간다. 대신 같은 문장을 값만 바꿔 여러 번 보낼 때, 아래쪽은 문장을 읽고 할 일을 정하는 5번을 되풀이하지 않는다. 안전하기로는 둘이 같다. 어느 길에서도 값은 따옴표 밖으로 나오지 못한다. PostgreSQL의 드라이버는 처음부터 둘을 따로 보내서, 로그에도 문장과 값이 다른 줄에 남는다.

```text
LOG:  execute <unnamed>: SELECT id FROM member WHERE email = $1
DETAIL:  Parameters: $1 = ''' OR ''1''=''1'
```

### 손으로 따옴표를 겹치면

드라이버가 하는 일이 따옴표를 겹치는 것뿐이라면 코드에서 직접 바꿔도 되지 않을까. 해 보면 걸리는 것이 많다. MySQL은 방금 본 것처럼 [역슬래시도](https://dev.mysql.com/doc/refman/8.4/en/string-literals.html) 특별하게 읽으므로 따옴표만 겹쳐서는 모자라다. 손님이 `\' OR 1=1 --`와 빈칸을 적으면, 겹친 뒤에는 `\'' OR 1=1 --`가 된다. MySQL은 `\'`를 값 속의 따옴표로 읽고 남은 `'`에서 값을 닫으니, 1절처럼 열세 건이 다 나온다. 역슬래시를 어떻게 읽는지는 서버의 설정과 문자 집합에 따라 또 달라진다. 맞게 만들었더라도 쿼리 백 개 가운데 한 곳에서 부르는 것을 잊으면 그 자리가 뚫린다. 웹 보안 지침을 만드는 단체 OWASP도 이 방법은 [강하게 말린다](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html).

`prepareStatement`라는 이름만 믿어서도 안 된다. 이메일을 이어 붙인 문장을 그대로 넘기면, 서버가 준비하는 것은 이미 뜻이 바뀐 문장이다. 1절의 문장을 `prepareStatement`에 넣어 보니 열세 건이 또 나왔다. 막아 주는 것은 메서드의 이름이 아니라 물음표다. 물음표로 보낼 값이 손님이 방금 적은 것만도 아니다. 데이터베이스에서 꺼낸 이름도 처음에는 손님이 적은 글자였으니, 다음 쿼리에 쓸 때는 똑같이 물음표로 보낸다.

## 3. 물음표를 둘 수 없는 자리

이어 붙인 곳을 하나씩 물음표로 바꾸던 개발자가 상품 목록에서 멈췄다. 목록 위의 '가격 낮은 순' 단추를 누르면 정렬할 컬럼의 이름이 `sort=price`처럼 주소에 붙어 온다. 이것도 바깥에서 온 글자이니 똑같이 바꿔 보았다.

```java
var stmt = con.prepareStatement(
    "SELECT name, price FROM product WHERE kind = ? ORDER BY ?");
stmt.setString(1, "모종");
stmt.setString(2, "price");
```

오류는 나지 않았다. 그런데 나온 순서가 이상하다.

| name | price |
|---|---:|
| 토마토 모종 | 1200 |
| 고추 모종 | 1500 |
| 상추 모종 | 800 |
| 딸기 모종 | 2500 |

가격이 낮은 순서가 아니라 상품 번호 순서다. 물음표에는 값만 들어가므로, 데이터베이스가 받은 것은 `price`라는 컬럼이 아니라 'price'라는 다섯 글자다. 모든 행에 똑같은 글자를 달아 놓고 그것으로 줄을 세우라는 말이 되니 순서가 바뀔 일이 없다. MySQL도 PostgreSQL도 이렇게 조용히 넘어간다. 테이블 이름이나 `DESC` 자리에 물음표를 두면 문법 오류가 나므로 차라리 알아채기 쉽다.

![SELECT 문장에서 값 자리 셋은 물음표로 비우고 테이블, 정렬할 컬럼, 방향은 목록에서 고른다고 색으로 나눈 그림](/images/study-database/60-slots-light.png)
![SELECT 문장에서 값 자리 셋은 물음표로 비우고 테이블, 정렬할 컬럼, 방향은 목록에서 고른다고 색으로 나눈 그림](/images/study-database/60-slots-dark.png)

굵은 테두리를 두른 칸이 물음표로 비울 수 있는 값이다. 어느 테이블을 읽고 무엇으로 줄을 세울지는 문장의 뼈대라서, 비어 있으면 데이터베이스가 할 일을 정할 수 없다. 그렇다고 받은 글자를 이어 붙이면 1절로 돌아간다. 이런 자리에서는 쓸 수 있는 이름을 코드에 미리 적어 두고, 받은 글자는 그 가운데 하나를 고르는 데만 쓴다. 이렇게 받아 줄 것만 적어 둔 목록을 **허용 목록**(Allowlist)이라고 한다.

```java
static final Map<String, String> SORT = Map.of(
    "price", "price",
    "price_desc", "price DESC",
    "name", "name");

static String productSql(String sort) {
  String orderBy = SORT.get(sort);
  if (orderBy == null) {
    throw new IllegalArgumentException("모르는 정렬 기준: " + sort);
  }
  return "SELECT name, price FROM product WHERE kind = ? ORDER BY " + orderBy;
}
```

끝에 글자를 이어 붙이기는 해도, 붙는 것은 모두 개발자가 적어 둔 글자다. `price_desc`를 보내면 비싼 것부터 나오고, 목록에 없는 것을 보내면 SQL까지 가지 못하고 거절된다. 덤도 있다. 정렬할 수 있는 기준이 몇 가지로 정해지니 어떤 인덱스를 만들지([37장](/study/database/37-index-design)) 정하기도 쉬워진다.

### 값이 여러 개일 때

`IN`의 괄호 안도 자주 틀리는 자리다. 장바구니에 담긴 상품처럼 값이 몇 개일지 미리 알 수 없으면, 물음표 하나에 `1, 3`을 통째로 묶고 싶어진다. MySQL에서 해 보면 토마토 모종 하나만 나온다. 물음표 하나는 언제나 값 하나라서 `'1, 3'`이라는 글자가 되고, 이것을 번호와 견주려고 수로 바꾸다가 앞의 1까지만 읽은 것이다. 물음표를 값의 수만큼 만들어야 한다.

```java
String marks = String.join(", ", Collections.nCopies(ids.size(), "?"));
String sql = "SELECT name, price FROM product WHERE id IN (" + marks + ")";
```

이어 붙인 것은 코드가 만든 물음표뿐이고, 번호는 `setInt`로 하나씩 넣는다. 담긴 것이 없으면 괄호가 비어 문법 오류가 나니, 그때는 쿼리를 보내지 않고 빈 목록을 돌려준다.

## 4. ORM을 쓰면 괜찮은가

개발자가 코드를 더 뒤지니, SQL을 직접 쓰지 않으려고 ORM을 들인 곳에서도 이어 붙인 쿼리가 나왔다. ORM(Object-Relational Mapping)은 프로그램의 객체와 테이블의 행을 이어 주고, 오가는 SQL을 대신 지어 주는 라이브러리다. 자바에는 JPA라는 표준이 있고, 그 표준대로 만든 Hibernate를 많이 쓴다. 이메일로 회원을 찾는 코드를 두 가지로 써 보자. `em`은 JPA에서 쿼리를 만들어 보내는 창구(EntityManager)로, 앞의 코드에서 `con`이 하던 일을 한다.

```java
// 값으로 보낸다
em.createQuery("SELECT m FROM Member m WHERE m.email = :email", Member.class)
    .setParameter("email", email);

// 이어 붙인다
em.createQuery("SELECT m FROM Member m WHERE m.email = '" + email + "'", Member.class);
```

따옴표 안에 적힌 것은 SQL이 아니라 JPQL이라는 JPA의 쿼리 언어다. Hibernate가 이것을 읽어 SQL로 바꿔 보낸다. 한 번 바뀌니 안전할 것 같지만, `' OR '1'='1`을 넣자 결과가 갈렸다. 앞의 것은 아무도 찾지 못했고 뒤의 것은 회원 여섯을 모두 돌려주었다. 서버에 닿은 문장은 이랬다.

```text
where m1_0.email=''' OR ''1''=''1'
where m1_0.email='' or '1'='1'
```

`:email`은 물음표와 같은 일을 하는 자리표시자다. 뒤의 것은 JPQL을 읽을 때 이미 따옴표가 닫혀 있어서, Hibernate가 `OR`를 개발자가 적은 조건으로 알고 그대로 옮겼다. JPQL 대신 SQL을 그대로 받는 `createNativeQuery`에 이어 붙여도 똑같이 뚫렸다. 라이브러리가 지어 주는 문장은 안전하고, 사람이 글자를 이어 붙인 자리가 위험하다.

그 자리의 생김새는 도구마다 다르다. 자바에서 많이 쓰는 것을 둘 더 넣어 견주어 보자. MyBatis는 사람이 매퍼(mapper)라는 파일에 적어 둔 SQL을 자바 메서드와 이어 주는 라이브러리다. Spring Data는 `findByEmail`처럼 메서드의 이름만 보고 JPA의 쿼리를 지어 준다.

| 쓰는 도구 | 안전한 모양 | 찾아볼 모양 |
|---|---|---|
| JDBC | `WHERE email = ?` | 쿼리에 붙은 `+` |
| JPA | `:email`과 `setParameter` | `createQuery`, `createNativeQuery` 안의 `+` |
| MyBatis | `#{email}` | `${email}` |
| Spring Data의 정렬 | `Sort.by("price")` | `JpaSort.unsafe` |

MyBatis에서는 글자 하나 차이다. `#{email}`은 물음표로 바뀌지만 `${email}`은 받은 글자를 그 자리에 [그대로 박는다](https://mybatis.org/mybatis-3/sqlmap-xml.html). 같은 입력을 넣으니 앞의 것은 0명, 뒤의 것은 여섯 명이 나왔다. 정렬할 컬럼 때문에 `${}`를 꼭 써야 한다면 3절처럼 목록에서 고른 글자만 넘긴다. Spring Data의 `Sort.by`는 그 목록을 스스로 갖고 있는 셈이다. 테이블과 이어 둔 객체(엔티티)에 없는 이름이 오면 쿼리를 보내기 전에 예외를 던진다. `JpaSort.unsafe`는 [그 검사를 건너뛰는](https://docs.spring.io/spring-data/jpa/reference/jpa/query-methods.html) 문이다.

코드가 많으면 검색으로 시작한다. 첫 줄은 SQL의 낱말 뒤에서 따옴표를 닫고 `+`로 잇는 줄을, 둘째 줄은 매퍼 파일에서 `${`를 찾는다.

```bash
grep -rniE '(select|where|order by|in \().*" *\+' src/main/java
grep -rnF '${' src/main/resources/mapper
```

나온 줄마다 이어지는 것이 무엇인지 본다. 코드가 만든 물음표나 목록에서 고른 이름이면 괜찮고, 바깥에서 온 글자면 고친다.

데이터베이스 안쪽도 빠뜨리기 쉽다. [26장](/study/database/26-stored-programs)의 프로시저처럼 값을 매개변수로 받아 그대로 쓰면 안전하다. 그러나 프로시저 안에서 글자를 이어 문장을 만들고 `PREPARE`로 돌리면 앱의 코드와 똑같이 뚫린다.

## 5. 한 겹 더

찾은 자리는 모두 고쳤다. 그래도 쿼리는 앞으로 계속 늘어날 테고, 언젠가 한 곳이 또 빠질 수 있다. 그날의 피해를 줄이고 빨리 알아채게 해 줄 것들을 겹쳐 둔다. 어느 것도 2절과 3절을 대신하지는 못한다.

가장 든든한 겹은 이미 있다. 59장에서 앱의 계정을 나눈 것이다. 고치기 전의 조회 창에 `UNION`으로 직원의 이름과 월급을 이어 붙이는 글을 넣고 두 계정으로 돌려 보았다. `shop.*`를 모두 읽을 수 있는 계정에서는 직원 여덟 명의 월급이 주문이 나올 자리에 그대로 나왔다. `shop_app`에서는 이렇게 끝났다.

```text
ERROR 1142 (42000): SELECT command denied to user 'shop_app'@'localhost' for table 'staff'
```

앱이 읽어야 하는 회원과 주문은 그래도 샌다. 권한은 옆으로 번지는 것을 막아 줄 뿐이고, 구멍 자체는 코드에서 메워야 한다.

민지가 본 영어 문장도 그냥 두면 안 된다. 쓰는 데이터베이스와 쿼리의 조각이 드러나서, 찔러 보는 사람에게 어디까지 맞췄는지를 알려 준다. 손님에게는 잠시 뒤에 다시 해 달라는 말과 문의할 때 쓸 번호만 보여 준다. 원래의 오류는 그 번호와 함께 앱의 로그에 남긴다.

입력을 검사하는 것도 한 겹이다. 1절의 코드에서 주문 번호는 이어 붙였는데도 탈이 없었다. 받을 때 이미 정수로 바꿔 두어서 글자가 끼어들 틈이 없었기 때문이다. 번호, 날짜, 주문 상태처럼 모양이 뻔한 값은 들어오는 자리에서 그 타입으로 받고, 바뀌지 않으면 돌려보낸다. 이름이나 배송 메모처럼 무엇이든 적을 수 있는 칸에서는 위험해 보이는 글자를 골라 지우지 않는다. 멀쩡한 손님이 걸리는 데다, 하나라도 덜 고르면 뚫린다.

한 번에 한 문장만 보내는 것도 지켜 둔다. 입력에 세미콜론을 넣어 둘째 문장을 이어 붙여도, MySQL의 자바 드라이버로는 기본값에서 문법 오류만 돌아온다. 여러 문장을 함께 보내게 해 주는 `allowMultiQueries`를 켜면 이 겹이 [사라진다](https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-security.html).

마지막은 알아채는 겹이다. 시험을 거쳐 나간 쿼리가 문법에 걸릴 일은 거의 없으니, 앱의 계정에서 난 문법 오류는 그것만으로 신호가 된다. MySQL은 계정마다 어떤 오류가 났는지 세어 둔다.

```sql
SELECT error_name, sum_error_raised, last_seen
FROM performance_schema.events_errors_summary_by_user_by_error
WHERE user = 'shop_app' AND error_number = 1064;
```

1064가 장 첫머리에서 본 문법 오류의 번호다. 늘 0이던 수가 움직였다면 누가 따옴표를 찔러 보고 있거나, 고치지 못한 코드가 남은 것이다. 문장 하나에 둘 이상 오르기도 하므로 몇 건인지보다 늘었는지를 본다. 일반 로그를 뒤져서는 찾지 못한다. 해석하지 못한 문장에는 비밀번호가 섞였는지 알 수 없어서 MySQL이 [적지 않는다](https://dev.mysql.com/doc/refman/8.4/en/password-logging.html). 구멍이 열려 있던 동안 누가 이미 꺼내 갔는지는 웹 서버에 남은 요청의 주소에서 찾아본다. 그 기록을 읽는 법은 정보보안기사 71장에 있다.

앱 앞에 웹 방화벽을 세워 수상한 요청을 거르는 곳도 많다. 고칠 시간을 벌어 주지만 모양을 바꿔 지나가는 길이 계속 나오므로, 세워 두었다고 고친 것으로 치지는 않는다([정보보안기사 74장](/study/infosec-engineer/74-api-waf)).

::: tip 핵심 정리
- 입력을 이어 붙여 쿼리를 만들면 손님이 친 따옴표가 값을 닫고, 그 뒤의 글자가 SQL의 문법으로 읽힌다. 이것이 SQL 인젝션이다.
- 값은 물음표 자리에 따로 보낸다. 드라이버가 값을 감싸 한 문장으로 보내든 문장과 값을 나눠 보내든, 값은 따옴표 밖으로 나오지 못한다.
- `prepareStatement`를 불러도 이어 붙인 문장을 넘기면 뚫린다.
- 테이블과 컬럼의 이름, 정렬 방향은 물음표로 비울 수 없다. 코드에 적어 둔 허용 목록에서 고른다.
- ORM에서도 사람이 글자를 이은 자리가 위험하다. JPA의 문자열 잇기와 MyBatis의 `${}`를 찾는다.
- 줄인 권한, 감춘 오류 메시지, 타입으로 받는 입력은 놓친 자리의 피해를 줄이는 겹이다.
:::

## 문제로 확인하기

::: quiz 확인
상품을 찾는 화면이 재고가 있는 것만 보여 주려고 이렇게 문장을 만든다.

```java
String sql = "SELECT name, stock FROM product WHERE kind = '" + kind
    + "' AND stock > 0";
```

종류가 `도구`인 상품은 재고가 80개인 모종삽과 재고가 0개인 물뿌리개 둘이다. 종류를 적는 칸에 `도구' --`를 적고 빈칸을 하나 더 넣었다. 몇 행이 나오는가?

답: 2 | 2행 | 2개 | 둘 | 두 행 | 두 개

완성된 문장은 `… WHERE kind = '도구' -- ' AND stock > 0`이다. 손님이 적은 따옴표가 값을 닫았고, `--` 뒤는 주석이 되어 재고를 보는 조건이 사라졌다. 그래서 물뿌리개까지 나온다.

물음표로 보냈다면 0행이다. 종류의 이름이 `도구' --`인 상품을 찾게 되는데, 그런 상품은 없다.
:::

::: quiz 확인
네 줄 가운데 손님이 보낸 글자가 SQL의 문법이 될 수 있는 것은? `region`, `email`, `sort`는 손님이 보낸 글자이고 `SORT`는 3절에서 만든 목록이다. 값을 묶는 줄은 생략했다.

1. `con.prepareStatement("SELECT id FROM member WHERE email = ?")`
2. `con.prepareStatement("SELECT id FROM product ORDER BY " + SORT.get(sort))`
3. `con.prepareStatement("SELECT id FROM member WHERE region = '" + region + "'")`
4. `con.prepareStatement("SELECT id FROM member WHERE region = ? AND email = ?")`

답: 3

지역을 이어 붙인 다음에야 문장을 준비한다. 지역에 따옴표가 들어 있으면 준비되는 문장부터 이미 뜻이 바뀌어 있어서, `prepareStatement`를 불렀다는 것은 도움이 되지 않는다.

2번에도 `+`가 있지만 이어지는 것은 개발자가 목록에 적어 둔 글자뿐이다. 손님이 보낸 `sort`는 목록을 찾는 데만 쓰이고 문장에는 들어가지 않는다.
:::

::: quiz 확인
손님 넷의 입력에 모두 `' OR 'a'='a`가 들어 있었다. MySQL의 일반 로그에는 이렇게 남았다. 입력한 글자가 문법이 되어 버린 것은?

1. `WHERE email = 'minji'' OR ''a''=''a'`
2. `WHERE region = '전북' OR 'a'='a'`
3. `WHERE name = '상추'' OR ''a''=''a'`
4. `WHERE status = 'paid\' OR \'a\'=\'a'`

답: 2

`'전북'`에서 값이 닫히고 `OR`가 따옴표 밖으로 나와 있다. 입력을 이어 붙인 코드이고, `'a'='a'`가 언제나 참이라 지역과 상관없이 모든 회원이 나온다.

나머지 셋은 값 속의 따옴표가 `''`나 `\'`로 적혀 있다. 값은 맨 끝에서야 닫히므로 `OR`까지 모두 찾을 글자다. 4번의 역슬래시는 서버가 문장을 준비한 다음 값을 받았을 때 로그에 적히는 모양이다.
:::

## 다음 챕터

앱을 거쳐 들어오는 길은 막았다. 그런데 데이터베이스의 파일이나 백업을 통째로 가져간 사람에게는 SQL이 필요 없다. [새도 읽히지 않게](/study/database/61-encryption-audit)에서는 가져가도 읽지 못하게 잠그는 법과, 누가 무엇을 보았는지 남기는 법을 다룬다.
