---
title: "새도 읽히지 않게: 암호화, 해시, 감사"
description: "밖에 맡긴 백업 파일이 새어 나간 날에서 시작한다. 오가는 길과 디스크와 칸을 저마다 무엇으로 잠그는지, 비밀번호는 왜 해시로 두는지, 누가 무엇을 봤는지는 어떻게 남기는지 본다."
date: 2026-12-24
tags: [데이터베이스, 보안, 암호화, 해시, 감사]
prev: /study/database/60-sql-injection
next: /study/database/62-sharding
---

# 새도 읽히지 않게: 암호화, 해시, 감사

## 면접 질문

::: details Q1. (기본) 암호화와 해시는 어떻게 다르고, 비밀번호는 왜 해시로 저장하는가?
암호화는 열쇠가 있으면 되돌릴 수 있고, 해시는 되돌릴 수 없다. 계좌번호처럼 다시 읽어야 하는 값은 암호화하고, 비밀번호처럼 맞는지만 보면 되는 값은 해시로 둔다. 비밀번호를 암호화해 두면 열쇠가 함께 샜을 때 모두 읽힌다. 해시에는 함께 샐 열쇠가 없다. 로그인할 때는 적은 비밀번호를 같은 방법으로 계산해 저장된 값과 견준다.
:::

::: details Q2. (기본) 저장 암호화(TDE)를 켜면 무엇을 막고 무엇을 막지 못하는가?
디스크나 데이터 파일을 통째로 가져간 사람을 막는다. 서버가 디스크에 적을 때 잠그고 읽을 때 풀어 주므로, 접속해서 묻는 사람에게는 전과 똑같이 보인다. 그래서 빼앗긴 계정, SQL 인젝션, `mysqldump`로 뜬 백업 파일은 막지 못한다. 로그 파일은 따로 켜야 잠기고, 열쇠를 같은 서버에 두면 함께 새어 나간다.
:::

::: details Q3. (기본) 비밀번호를 SHA-256에 솔트를 섞어 저장하면 왜 모자란가?
SHA-256이 너무 빠르기 때문이다. 솔트는 미리 계산해 둔 표를 쓸모없게 만들 뿐, 한 사람의 비밀번호를 하나씩 맞혀 보는 일은 막지 못한다. 1초에 수백만 번 계산되는 함수라면 흔한 비밀번호는 금방 드러난다. 그래서 일부러 느리게 만든 해시를 쓴다. OWASP가 2026년 12월에 첫째로 권하는 것은 Argon2id이고, 메모리 19MiB에 반복 2번이 하한이다.
:::

::: details Q4. (심화) 계좌번호를 앱에서 암호화해 저장하면 무엇을 잃고, 열쇠는 어디에 두는가?
데이터베이스가 그 칸의 뜻을 모르게 되므로 값으로 찾기, 정렬, 일부로 찾기를 잃는다. 똑같은 값을 찾는 일만 필요하면 열쇠를 섞어 계산한 해시(HMAC)를 옆 컬럼에 두고 그것으로 찾는다. 열쇠는 데이터베이스와 백업에서 떨어진 곳, 이를테면 KMS에 두고 앱에만 부탁할 권한을 준다. 한곳에 두면 함께 새어 나가서 잠그지 않은 것과 같다.
:::

::: details Q5. (심화) 데이터베이스의 로그만으로 누가 어느 회원의 정보를 보았는지 알 수 있는가?
앱을 거친 조회는 알 수 없다. 앱은 계정 하나로 접속하므로 로그에 그 계정만 남는다. 화면 앞의 사람은 앱만 알고 있으니 누가, 언제, 어디서, 누구의 정보를, 무엇을 했는지를 앱이 적는다. 그 테이블에는 앱의 계정에 `INSERT`만 주어 고치거나 지우지 못하게 하고, 기록은 다른 서버로도 보낸다. 사람이 데이터베이스에 직접 접속해 한 일은 DBMS의 감사 기능으로 남긴다.
:::

::: details Q6. (심화) PostgreSQL의 행 단위 접근 제어(RLS)를 쓸 때 조심할 것은?
테이블의 주인과 슈퍼유저에게는 정책이 걸리지 않으므로, 앱은 주인이 아닌 계정으로 접속해야 한다. 켜 놓고 정책을 만들지 않으면 한 행도 보이지 않는다. 누구의 요청인지는 `SET LOCAL`로 트랜잭션 안에서만 적는다. 커넥션 풀에서 `SET`을 쓰면 앞사람의 번호가 남은 연결을 다음 사람이 받는다. 앱의 조건을 없애려고 쓰는 것이 아니라, 앱이 조건을 빠뜨린 날을 위한 겹이다.
:::

::: info 학습 목표
- 백업 파일과 데이터 파일에서 무엇이 읽히는지 직접 확인할 수 있다.
- TLS, 저장 암호화, 컬럼 암호화가 저마다 누구를 막는지 구분할 수 있다.
- 비밀번호를 저장할 방법을 지금의 권고에 맞춰 고르고, 까닭을 설명할 수 있다.
- 누가 누구의 정보를 보았는지 남기는 테이블과 권한을 만들 수 있다.
- 가린 뷰와 행 단위 접근 제어로 보이는 범위를 좁힐 수 있다.
:::

::: tip 시작하기 전에
계정과 권한은 [59장](/study/database/59-accounts-privileges)에, 백업을 뜨는 법은 [57장](/study/database/57-backup)에 있다. 테이블을 만들어 보는 실습은 [26장](/study/database/26-stored-programs)의 `practice2`에서 한다.
:::

백업을 맡아 주는 바깥 저장소 회사에서 메일이 왔다. 공유 설정을 잘못해서, 지난 며칠 동안 주소만 알면 누구나 몇몇 파일을 받을 수 있었다고 했다. 목록에는 가게에 불이 나도 남도록 멀리 맡겨 둔 `shop.sql`도 있었다. 가게의 서버에는 아무 일도 없었다. 59장에서 나눈 계정도 60장에서 고친 쿼리도 제 몫을 하고 있다. 그런데 파일을 받은 사람은 MySQL에 접속하지 않는다. 그냥 파일을 연다.

## 1. 백업 파일이 새어 나갔다

소라는 받은 사람이 되어 보기로 했다. `mysqldump`가 떠 준 파일을 덤프(Dump)라고 하는데, SQL 문장이 그대로 적힌 글이라 아무 편집기로나 열린다. 찾는 것이 있으면 `grep` 한 줄로 끝난다.

```bash
grep -o "(1042,[^)]*)" shop.sql
```

```text
(1042,'민지네 농장','전북','minji@customer.example','2026-01-15')
```

이름과 지역과 이메일이 한 줄에 다 나왔다. 글로 뜬 파일이라서 그런가 싶어, 이번에는 MySQL이 디스크에 적어 둔 파일을 뒤져 보았다. `member` 테이블이 든 `member.ibd`는 사람이 읽으라고 만든 글이 아니다. `-a`는 그런 파일도 글처럼 훑으라는 옵션이다.

```bash
docker exec shop-mysql sh -c \
  "grep -a -o 'minji@customer.example' /var/lib/mysql/shop/member.ibd"
```

```text
minji@customer.example
minji@customer.example
```

이메일이 두 번 나왔다. 행에 한 번, 이메일이 겹치지 않게 지키는 인덱스에 한 번 적혀 있어서다. 33장에서 본 페이지로 나뉘어 있을 뿐 글자는 그대로다. 디스크를 뽑아 가거나 서버에서 파일을 복사해 간 사람도 똑같이 읽을 수 있다.

권한은 데이터베이스에 접속해서 묻는 사람에게만 듣는다. 파일은 아무에게도 묻지 않고 읽힌다. 그러니 손에 넣어도 읽지 못하게 잠가 두어야 하는데, 이메일 하나가 지나고 머무는 자리는 여럿이다. 자리마다 잠그는 방법이 다르고, 그것이 막아 주는 사람도 다르다.

## 2. 오가는 길과 저장된 것

### 앱과 데이터베이스 사이

민지의 이메일은 앱 서버를 떠나 네트워크를 건너 데이터베이스에 닿는다. 그 길목에 앉은 사람에게는 무엇이 보일까. 앱과 데이터베이스 사이에 작은 프로그램을 하나 끼워, 지나가는 바이트를 받아 적고 그대로 넘기게 했다. 암호화를 끄고 접속했더니 쿼리와 답이 모두 적혔다. 알아볼 수 있는 글자만 옮기면 이렇다.

```text
SELECT name, email FROM member WHERE id = 1042
민지네 농장   minji@customer.example
```

이 길은 브라우저의 https처럼 TLS(Transport Layer Security)로 잠근다. 둘이 먼저 열쇠를 맞춘 다음 모든 바이트를 암호화해서 주고받는 약속이다. MySQL 8.4 서버도 자바 드라이버도 처음부터 이것을 쓰게 되어 있어서, 아무 설정 없이 접속하면 같은 자리에 알아볼 수 없는 바이트만 남는다.

그런데 드라이버의 기본값은 되면 암호화하고 안 되면 그냥 보낸다는 뜻이다. TLS는 서버가 인증서를 내밀어야 시작된다. 인증서는 이 서버가 누구인지를 다른 곳이 보증해 준 증명서다. 이것을 일부러 망가뜨려 TLS를 쓸 수 없게 하고 접속해 보니, 드라이버는 한마디도 없이 평문으로, 곧 잠그지 않은 그대로의 글로 이어졌다. 앱은 멀쩡히 돌아가니 아무도 눈치채지 못한다. 무엇까지 고집할지는 접속 문자열의 [`sslMode`](https://dev.mysql.com/doc/connector-j/en/connector-j-connp-props-security.html)로 정한다.

| `sslMode` | 서버가 TLS를 못 쓰면 | 가짜 서버가 답하면 |
|---|---|---|
| `PREFERRED`(기본값) | 평문으로 잇는다 | 알아채지 못한다 |
| `REQUIRED` | 접속하지 않는다 | 알아채지 못한다 |
| `VERIFY_IDENTITY` | 접속하지 않는다 | 접속하지 않는다 |

가운데 것도 모자란다. 길목의 사람이 데이터베이스인 척하면, 바로 그 사람과 열쇠를 맞추고 모두 털어놓게 되기 때문이다. 그래서 실제 가게에서는 맨 아래 것을 쓴다. 서버가 내민 인증서가 믿을 만한 곳에서 나왔는지, 거기 적힌 이름이 접속하려던 주소와 같은지까지 본다. PostgreSQL에서는 [`sslmode=verify-full`](https://www.postgresql.org/docs/18/libpq-ssl.html)이 같은 일을 한다. 서버 쪽에서도 `ALTER USER shop_app REQUIRE SSL`이라고 적어 두면, 누가 앱의 설정을 잘못 고쳐도 평문 접속은 거절당한다.

### 디스크에 적힌 것

길을 잠가도 서버에 닿으면 풀리고, 디스크에는 1절에서 본 모습으로 적힌다. 이 파일을 잠그는 기능이 저장 암호화다. 서버가 디스크에 적을 때 잠그고 읽어 올릴 때 푼다. 앱도 쿼리도 고칠 것이 없이 속에서 일어나는 일이라 **투명한 데이터 암호화**(Transparent Data Encryption, TDE)라고 부른다. MySQL에서는 테이블마다 켠다.

```text
mysql> ALTER TABLE member ENCRYPTION = 'Y';
ERROR 3185 (HY000): Can't find master key from keyring, please check in the server log if a keyring is loaded and initialized successfully.
```

연습용 서버에서는 이렇게 막힌다. 열쇠를 맡아 둘 [키링](https://dev.mysql.com/doc/refman/8.4/en/innodb-data-encryption.html)(Keyring)을 붙이지 않았기 때문이다. 키링을 붙인 서버를 따로 띄워 켜고 1절의 `grep`을 다시 했더니, 이번에는 한 줄도 나오지 않았다. 디스크를 가져간 사람은 읽을 것이 없어졌다.

그 서버에 접속해서 물으면 이야기가 달라진다. `SELECT`에는 민지의 이메일이 전과 똑같이 나온다. 묻는 사람에게 풀어서 답하는 것이 서버의 일이기 때문이다. 60장의 조회 창으로 들어온 사람에게도 마찬가지다. `mysqldump`도 접속해서 읽어 가는 프로그램이라, 이 서버에서 뜬 `shop.sql`에도 이메일이 평문으로 적혀 있었다. 소라가 겪은 사고는 이 기능으로 막지 못한다.

로그도 놓치기 쉽다. 테이블을 잠근 뒤에 이메일 하나를 고쳐 보니, 바이너리 로그와 리두 로그의 파일에 새 이메일이 그대로 적혀 있었다. 둘은 [`binlog_encryption`](https://dev.mysql.com/doc/refman/8.4/en/replication-binlog-encryption.html)과 `innodb_redo_log_encrypt`를 따로 켜야 잠긴다.

PostgreSQL에는 19까지도 이 기능이 없어서 [디스크나 파일 시스템을](https://www.postgresql.org/docs/18/encryption-options.html) 통째로 암호화한다. 클라우드에서 데이터베이스를 만들 때 고르는 저장 시 암호화도 이 층이다. 저절로 뜨는 백업까지 함께 잠가 주지만, 접속한 사람에게 [풀어서 보여 주는](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html) 것은 똑같다.

### 칸마다 잠그기

햇살농협이 20409번 주문을 취소했을 때는 20만 원을 돌려줄 계좌번호를 받아야 했다. 계좌번호는 [법에 따라](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준) 암호화해서 저장해야 하는 값이고, 데이터베이스에 접속할 수 있다고 누구나 읽어도 되는 값도 아니다. 이런 칸은 앱이 잠근 다음에 보낸다. 고른 컬럼만 잠근다고 해서 컬럼 암호화라고 부른다. 데이터베이스에는 처음부터 알아볼 수 없는 바이트가 들어오므로 타입도 글자가 아니라 `VARBINARY`로 잡는다(PostgreSQL이면 `BYTEA`).

```sql
CREATE TABLE refund_account (
  member_id  INT PRIMARY KEY,
  bank       VARCHAR(20) NOT NULL,
  account_no VARBINARY(100) NOT NULL,
  FOREIGN KEY (member_id) REFERENCES member (id)
);
```

앱은 적힌 계좌번호를 이 함수에 넣고, 나온 바이트를 `account_no`에 저장한다.

```java
static byte[] lock(SecretKey key, String plain) throws Exception {
  byte[] iv = new byte[12];
  RANDOM.nextBytes(iv);                       // SecureRandom으로 뽑는다
  var cipher = Cipher.getInstance("AES/GCM/NoPadding");
  cipher.init(Cipher.ENCRYPT_MODE, key, new GCMParameterSpec(128, iv));
  byte[] body = cipher.doFinal(plain.getBytes(StandardCharsets.UTF_8));
  return ByteBuffer.allocate(iv.length + body.length).put(iv).put(body).array();
}
```

AES는 열쇠 하나로 잠그고 푸는 암호이고, GCM은 누가 암호문을 건드리면 풀 때 알아채게 해 주는 방식이다. `iv`는 잠글 때마다 새로 뽑는 무작위 값이다. 이것이 섞이므로 같은 계좌번호를 두 번 잠가도 전혀 다른 바이트가 나온다. 풀 때도 필요해서 암호문 앞에 붙여 함께 저장한다.

이제 디스크를 가져가도, 덤프를 받아도, 계정을 빼앗아 `SELECT`를 해도 바이트뿐이다. 대신 데이터베이스도 이 칸의 뜻을 모른다. 계좌번호로 회원을 찾을 수도, 순서대로 세울 수도, 끝 네 자리로 거를 수도 없다. 그래서 모든 칸을 이렇게 하지 않고 꼭 감춰야 할 몇 칸만 고른다. 똑같은 계좌가 이미 있는지만 알면 된다면, 열쇠를 섞어 계산한 해시(HMAC)를 옆 컬럼에 적어 두고 그것끼리 견준다. 계좌번호는 숫자 열몇 자리뿐이라, 열쇠를 섞지 않으면 나올 수 있는 번호를 모두 계산해 맞춰 볼 수 있기 때문이다. 해시는 3절에서 푼다.

SQL에도 `AES_ENCRYPT`라는 함수가 있지만 이 일에는 쓰지 않았다. 열쇠를 쿼리에 적어 보내야 하는데, 일반 로그를 켜고 써 보니 그 열쇠가 로그에 그대로 남았다. [기본 방식](https://dev.mysql.com/doc/refman/8.4/en/encryption-functions.html)이 같은 값을 늘 같은 바이트로 바꾼다는 것도 걸린다. 누구와 누구의 계좌가 같은지가 잠근 채로도 드러난다.

### 열쇠는 어디에 두나

잠그고 나면 지킬 것이 열쇠 하나로 줄어든다. 그런데 열쇠가 같은 서버나 같은 백업 안에 있으면 함께 새어 나가서 잠그지 않은 것과 같아진다. MySQL에 그냥 딸려 오는 키링도 열쇠를 [같은 서버의 파일에](https://dev.mysql.com/doc/refman/8.4/en/keyring-file-component.html) 적어 둔다. 디스크를 통째로 가져간 사람은 열쇠까지 가져간 셈이 된다.

그래서 열쇠는 떨어진 곳에 둔다. 클라우드에는 열쇠만 맡아 주는 KMS(Key Management Service)가 있다. 열쇠를 꺼내 주지 않고 잠그고 푸는 일만 대신한다. 부탁할 수 있는 쪽을 앱으로 정해 두면 누가 언제 부탁했는지도 [기록에 남는다](https://docs.aws.amazon.com/kms/latest/developerguide/logging-using-cloudtrail.html). 실제로는 데이터를 잠근 열쇠를 KMS의 열쇠로 한 번 더 잠가 두는데, 이 봉투 암호화는 [보안 4장](/study/security/04-hash-encryption-signature)과 [KMS 글](/posts/infra/2025-11-17-kms)에 그림과 함께 있다. KMS의 열쇠를 새것으로 바꿔도 이미 잠근 행을 다시 잠그지 않아도 되는 까닭도 KMS 글에 나온다.

소라가 고칠 것도 여기서 정해졌다. 백업은 밖으로 보내기 전에 파일째 잠근다. 파일을 잠그고 푸는 프로그램 `gpg`로 공개 키 방식을 쓰면, 잠그는 공개 키와 푸는 개인 키가 따로 생긴다. 그러면 백업을 뜨는 서버에는 공개 키만 두어도 된다. 열쇠 한 쌍은 백업을 되살릴 사람의 컴퓨터에서 만들고, 공개 키만 파일로 뽑는다.

```bash
gpg --quick-generate-key backup@saessak.example
gpg --export --armor backup@saessak.example > backup-public.asc
```

이 파일을 백업을 뜨는 서버로 옮겨 넣고, 받는 이(`--recipient`)로 그 이름을 적어 잠근다. `--trust-model always`는 넣어 둔 공개 키를 묻지 말고 믿으라는 말이다. 빠뜨리면 정말 그 사람의 열쇠가 맞느냐고 되묻는데, 답할 사람이 없는 밤의 백업은 빈 파일만 남기고 끝난다.

```bash
gpg --import backup-public.asc

docker exec shop-mysql mysqldump -uroot -pstudy --single-transaction shop \
  | gpg --trust-model always --encrypt --recipient backup@saessak.example \
  > shop.sql.gpg
```

이 파일을 `grep`으로 뒤지면 한 줄도 나오지 않는다. 백업을 뜬 서버에서 열려고 해도 `decryption failed: No secret key`라는 답만 돌아온다. 개인 키는 되살릴 사람이 저장소와 다른 곳에 보관한다. 되살리기를 연습하는 날에는([58장](/study/database/58-restore-pitr)) 이 열쇠로 풀리는지도 함께 확인한다. 열쇠를 잃으면 백업도 잃는 것이기 때문이다.

![이메일이 앱 서버에서 덤프 파일까지 지나는 자리 가운데 네 가지 잠금이 저마다 덮는 구간을 칠한 그림](/images/study-database/61-where-locked-light.png)
![이메일이 앱 서버에서 덤프 파일까지 지나는 자리 가운데 네 가지 잠금이 저마다 덮는 구간을 칠한 그림](/images/study-database/61-where-locked-dark.png)

위쪽이 값이 지나고 머무는 자리이고, 칠한 칸이 잠긴 구간이다. 점선으로 남은 자리에서는 그대로 읽힌다. 하나로 다 덮는 방법은 없어서 겹쳐 쓴다. 맨 아래의 컬럼 암호화가 가장 길게 덮지만 고른 칸에만 듣고, 나머지 칸은 위의 셋이 맡는다. 앱 서버는 어느 줄에서도 점선이다. 앱은 값을 읽는 것이 일이라서, 앱을 빼앗은 사람까지 암호화로 막지는 못한다.

## 3. 비밀번호는 해시로

소라는 60장의 주문 조회 창을 없애고, 로그인한 회원만 제 주문을 보게 했다. 주문 번호와 이메일만 알면 누구든 열어 볼 수 있는 창이었기 때문이다. 그러고 나니 로그인할 때 맞춰 보는 비밀번호가 걸렸다. 이것도 계좌번호처럼 잠가 두면 될까.

둘은 쓰임이 다르다. 계좌번호는 돈을 보낼 때 다시 읽어야 하지만, 비밀번호는 다시 읽을 일이 없다. 로그인할 때 맞는지만 알면 된다. 그렇다면 되돌릴 길을 남겨 둘 까닭도 없다. 38장의 해시 인덱스는 값을 계산식에 넣어 짧은 수로 바꾸었고, 같은 값에서는 늘 같은 수가 나왔다. 비밀번호에는 이런 계산식 가운데 결과에서 거꾸로 돌아갈 수 없게 만든 것을 쓴다. 이렇게 나온 값을 **해시**(Hash)라고 한다. 비밀번호 대신 해시를 저장해 두고, 로그인할 때 적은 것을 똑같이 계산해 둘이 같은지 본다. 열쇠가 없으니 함께 샐 열쇠도 없다.

그렇다고 아무 해시나 쓰면 두 군데에서 뚫린다. 먼저, 같은 비밀번호는 같은 해시가 된다. 흔한 비밀번호 수억 개를 미리 계산해 표로 만들어 두면, 훔친 값을 표에서 찾기만 해도 원래 글자를 알 수 있다. 그래서 회원마다 무작위 값을 하나씩 뽑아 비밀번호에 섞은 다음 계산한다. 이 값이 **솔트**(Salt)다. 이제 같은 비밀번호도 사람마다 다른 해시가 되니 미리 만든 표는 쓸모가 없다. 솔트는 비밀이 아니라서 해시 곁에 그대로 적어 둔다.

그래도 민지 한 사람만 붙들고 비밀번호를 하나씩 맞혀 보는 일은 남는다. 그때 걸림돌은 한 번 맞혀 보는 데 드는 시간뿐이다. 세 가지 해시를 같은 컴퓨터에서 재 보았다(자바 17, Spring Security 7.2.1).

| 계산하는 방법 | 한 번(밀리초) | 1초에 맞혀 보는 수 |
|---|---:|---:|
| SHA-256 | 0.0003 | 3,000,000 |
| bcrypt, 비용 10 | 80 | 12 |
| Argon2id, 19MiB에 2번 | 25 | 40 |

SHA-256은 파일이 바뀌었는지 확인하는 데 쓰던 해시라 빠를수록 좋게 만들어졌다. 비밀번호에서는 그 빠르기가 맞히는 쪽을 돕는다. 아래의 둘은 비밀번호에 쓰려고 일부러 느리게 만든 것이다. 비용 10은 같은 계산을 2의 10제곱, 곧 1,024번 되풀이한다는 뜻이라 1을 올릴 때마다 시간이 두 배가 된다. 로그인하는 손님은 0.025초를 느끼지 못한다. 흔한 비밀번호 1억 개를 모두 맞혀 보려는 쪽에게는 33초면 끝날 일이 29일로 늘어난다.

가장 느린 bcrypt 대신 Argon2id를 먼저 권하는 까닭은 메모리에 있다. 맞혀 볼 때마다 메모리를 19MiB씩 쓰게 하므로, 계산만 빠른 장비를 잔뜩 늘어놓아 시간을 줄이려는 시도가 잘 통하지 않는다. 60장에서 본 OWASP의 [2026년 12월 안내](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)는 이 차례로 고르라고 한다. 붙어 있는 수는 한 번 계산할 때 메모리와 시간을 얼마나 쓰게 할지 정하는 값이라, 뜻을 외우지 말고 라이브러리의 설정에 그대로 옮긴다.

1. Argon2id: 메모리 19MiB, 반복 2번, 병렬 1이 하한이다.
2. scrypt: Argon2id를 쓸 수 없을 때 쓴다. 비용은 2<sup>17</sup>, 블록 크기는 8, 병렬은 1이다.
3. bcrypt: 옛 시스템에서만 쓴다. 비용은 10 이상이고, 비밀번호를 72바이트까지만 받는다.
4. PBKDF2: 미국 정부의 표준(FIPS)을 지켜야 할 때 쓴다. SHA-256이면 600,000번 되풀이한다.

Argon2id로 저장하면 회원 테이블에는 이런 글자가 들어간다.

```text
$argon2id$v=19$m=19456,t=2,p=1$wDJXqO2j7VJ1y0rdADQWbg$TRj9kAr29byFlUCNe6487whDxwBk1VYYfZlGZsOz+Ag
```

`$`로 나뉜 칸에 방법과 규격의 판, 메모리와 반복과 병렬, 솔트, 해시가 차례로 적혀 있다. 어떻게 계산했는지가 값마다 따라다니므로, 권고가 오르면 옛 회원은 옛 방법으로 확인한 뒤 로그인한 김에 새 방법으로 바꿔 적는다. 지금은 97글자지만 설정이 바뀌면 길어질 수 있어서 컬럼은 `VARCHAR(255)`로 잡는다.

비교는 SQL로 하지 않는다. 솔트가 값 속에 있어서 `WHERE password_hash = …`로는 찾을 수 없다. 이메일로 회원을 찾아 이 값을 꺼낸 다음, 맞는지 보는 일은 앱의 라이브러리에 맡긴다. 계산도 직접 짜지 않고 프레임워크에 든 것을 쓰되 기본값이 권고에 미치는지는 확인한다. 널리 쓰는 Spring Security의 Argon2 기본값이 하한에 조금 모자란다는 이야기와 고치는 코드는 보안 4장에 있다.

## 4. 누가 무엇을 봤나

저장소 회사는 파일을 받아 간 주소가 셋이라고 알려 주었다. 받을 때마다 적어 두었기 때문에 답할 수 있었다. 소라는 가게에 같은 물음을 던져 보았다. 지난 한 달 동안 민지네 농장의 이메일을 열어 본 직원은 누구인가? 답할 방법이 없었다.

데이터베이스의 로그에는 있지 않을까. 60장에서 켜 본 일반 로그에는 문장마다 접속한 계정이 함께 적힌다.

```text
user_host: shop_app[shop_app] @  [127.0.0.1]
 argument: SELECT name, email FROM member WHERE id = 1042
```

기껏 계정을 나눴는데 `shop_app`이 전부다. 직원들이 쓰는 관리 화면은 앱이고, 앱은 화면 앞에 누가 앉아 있든 제 계정 하나로 접속한다.

![하은과 준호가 관리 화면에 저마다 로그인해도 데이터베이스에는 모두 shop_app으로만 보이는 그림](/images/study-database/61-who-saw-light.png)
![하은과 준호가 관리 화면에 저마다 로그인해도 데이터베이스에는 모두 shop_app으로만 보이는 그림](/images/study-database/61-who-saw-dark.png)

사람을 아는 쪽은 앱뿐이니 기록도 앱이 남겨야 한다. 26장의 트리거에 맡길 수도 없다. 트리거는 행이 바뀔 때 돌고, 읽기만 하는 `SELECT`에는 반응하지 않는다. 그래서 적을 테이블을 하나 만들고, 관리 화면이 회원의 정보를 열 때마다 한 행씩 넣게 했다.

```sql
CREATE TABLE access_log (
  id        BIGINT PRIMARY KEY AUTO_INCREMENT,
  staff_id  INT NOT NULL,
  seen_at   DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
  from_ip   VARCHAR(45) NOT NULL,
  member_id INT NOT NULL,
  action    VARCHAR(50) NOT NULL
);

GRANT INSERT ON practice2.access_log TO shop_app;
```

번호 다음의 다섯 칸은 차례로 누가, 언제, 어디서, 누구의 것을, 무엇을 했는지에 답한다. 개인정보를 다루는 시스템이 법에 따라 남겨야 하는 접속기록의 다섯 항목이기도 하다. 기록은 1년 이상 보관하고, 5만 명 이상의 정보를 다루면 2년 이상 보관한다([정보보안기사 93장](/study/infosec-engineer/93-privacy-law-safeguards)).

앱에는 `INSERT` 하나만 주었다. 앱을 빼앗은 사람이라도 제가 한 일을 고치거나 지우지 못하고, 읽어 볼 수도 없다.

```text
mysql> INSERT INTO access_log (staff_id, from_ip, member_id, action)
    -> VALUES (4, '10.0.9.21', 1042, '연락처 조회');
Query OK, 1 row affected (0.00 sec)

mysql> DELETE FROM access_log;
ERROR 1142 (42000): DELETE command denied to user 'shop_app'@'localhost' for table 'access_log'
```

그래도 `root`는 지울 수 있다. 그래서 같은 기록을 다른 서버로도 보내, 데이터베이스를 맡은 사람조차 손대지 못하게 둔다.

반대로 사람이 앱을 거치지 않고 데이터베이스에 직접 들어가 한 일은 앱이 알 수 없다. 이쪽은 DBMS의 **감사**(Audit) 기능이 맡는다. 누가 접속해 어떤 문장을 보냈는지를 고른 만큼만 적어 두는 기능이다. MySQL의 것은 [상용판에만](https://dev.mysql.com/doc/refman/8.4/en/audit-log.html) 들어 있다. AWS의 RDS에서는 [MariaDB의 감사 플러그인](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Appendix.MySQL.Options.AuditPlugin.html)을 붙일 수 있고, PostgreSQL에는 [pgAudit](https://github.com/pgaudit/pgaudit)이라는 확장이 있다. 일반 로그를 늘 켜 두는 것으로 때우지는 않는다. 모든 문장을 적느라 느려지는 데다, 값에 든 개인정보가 로그 파일에 또 쌓인다. 감사 로그 한 줄을 읽는 법은 [정보보안기사 77장](/study/infosec-engineer/77-database-security)에 있다.

## 5. 보여 줄 만큼만

기록을 한 주 모아 보니 다른 것이 눈에 띄었다. 관리 화면에서 이메일을 여는 까닭은 거의 같았다. 전화를 건 사람이 그 회원이 맞는지 확인하는 것이다. 그런 일이라면 이메일을 다 보여 줄 필요가 없다. 소라는 14장에서 앞의 두 글자만 남기고 가리던 식을 꺼내 뷰로 만들었다.

```sql
CREATE VIEW member_contact AS
SELECT id, name, region,
       CONCAT(LEFT(email, 2), '***', SUBSTRING(email, POSITION('@' IN email))) AS email
FROM member;

SELECT id, name, email
FROM member_contact
WHERE id <= 1043
ORDER BY id;
```

| id | name | email |
|---:|---|---|
| 1041 | 언덕농원 | hi***@customer.example |
| 1042 | 민지네 농장 | mi***@customer.example |
| 1043 | 초록영농조합 | or***@green-coop.example |

이렇게 값의 일부를 가려 보여 주는 것을 **마스킹**(Masking)이라고 한다. 손님이 부르는 이메일과 맞춰 보기에는 이만큼이면 된다. 저장된 값은 그대로이니 암호화는 아니다. 파일을 가져가면 다 읽힌다. 59장의 `delivery_team`에게도 이메일로 본인을 확인할 일이 생기면, `member`가 아니라 이 뷰를 읽는 권한만 더하면 된다.

컬럼은 이렇게 가리는데 행은 어떨까. `shop_app`은 모든 회원의 주문을 읽을 수 있다. 민지에게 민지네 농장의 주문만 보이는 것은 앱의 쿼리마다 `WHERE member_id = 1042`가 붙어 있어서다. 쿼리가 늘다 보면 언젠가 한 곳에서 이 조건이 빠지고, 그날 남의 주문이 보인다. PostgreSQL에는 이런 조건을 데이터베이스가 대신 붙여 주는 기능이 있다. 이름은 **행 단위 접근 제어**(Row-Level Security, RLS)다. PostgreSQL에도 `practice2`를 만들어 2장의 `shop-postgres.sql`을 넣은 다음, 앱의 계정을 만들고 켜 보자.

```sql
CREATE ROLE shop_app;
GRANT SELECT ON orders TO shop_app;

ALTER TABLE orders ENABLE ROW LEVEL SECURITY;

CREATE POLICY own_orders ON orders
  USING (member_id = current_setting('app.member_id')::int);
```

`USING` 뒤에 적은 것이 행마다 따져 볼 조건이다. `app.member_id`는 우리가 지어낸 설정의 이름이다. `current_setting`이 그 값을 글자로 돌려주므로 `::int`로 수로 바꿔 견준다. 앱은 요청을 받을 때마다 누구의 요청인지부터 적고 쿼리를 보낸다.

```sql
BEGIN;
SET LOCAL ROLE shop_app;
SET LOCAL app.member_id = '1042';

SELECT id, status
FROM orders
ORDER BY id;

COMMIT;
```

| id | status |
|---:|---|
| 20406 | done |
| 20410 | done |
| 20414 | done |
| 20418 | paid |

둘째 줄은 연습이라 관리자로 접속해 있어서 잠깐 앱의 계정이 되어 본 것이다. 이 계정으로 접속할 일이 없어서 만들 때 `LOGIN`도 붙이지 않았다. 진짜 앱의 계정에는 59장처럼 붙인다. 앱은 처음부터 제 계정으로 접속하므로 셋째 줄만 적으면 된다. 쿼리에는 조건이 없는데 열세 건 가운데 네 건만 나왔다. 60장의 `OR '1'='1'`을 조건으로 붙여 보내도 넷 그대로다. 정책은 쿼리의 조건이 무엇이든 그 바깥에서 한 번 더 거르기 때문이다.

![민지네 농장과 햇살농협이 같은 쿼리를 보냈는데 orders에서 저마다 자기 행만 돌아오는 그림](/images/study-database/61-own-rows-light.png)
![민지네 농장과 햇살농협이 같은 쿼리를 보냈는데 orders에서 저마다 자기 행만 돌아오는 그림](/images/study-database/61-own-rows-dark.png)

두 요청이 보낸 쿼리는 글자 하나 다르지 않다. 다른 것은 앞에 적은 번호뿐이다. 이 번호는 앱이 로그인한 사람을 보고 적어야지, 손님이 보낸 것을 그대로 옮기면 안 된다.

켜기 전에 알아 둘 것이 셋 있다. 테이블의 주인과 슈퍼유저에게는 정책이 [걸리지 않는다](https://www.postgresql.org/docs/18/ddl-rowsecurity.html). 슈퍼유저는 `postgres`처럼 어떤 권한도 따지지 않는 관리자 계정이다. 앱이 테이블을 만든 계정으로 접속하면 열세 건이 모두 나온다. 59장에서 구조를 바꾸는 계정과 앱의 계정을 나눈 것이 여기서도 쓰인다.

켜기만 하고 정책을 만들지 않으면 한 행도 나오지 않는다. 안전한 쪽으로 막히는 것이지만 오류가 없어서, 데이터가 사라진 줄 알고 놀라기 쉽다.

번호를 `SET`이 아니라 `SET LOCAL`로 적은 데도 까닭이 있다. `SET LOCAL`은 트랜잭션이 끝나면 지워진다. `SET`으로 적으면 번호가 연결에 남는다. 커넥션 풀([54장](/study/database/54-connection-pool))에서 그 연결을 받은 다음 손님이 번호를 새로 적지 않으면 앞 손님의 주문을 보게 된다.

MySQL에는 이 기능이 없다. 회원으로 거르는 조건을 코드 한 곳에 모아 두고 모든 쿼리가 그곳을 지나게 하는 수밖에 없다. PostgreSQL을 쓰더라도 앱의 `WHERE`를 지우지는 않는다. 정책은 앱이 조건을 빠뜨린 날에 받쳐 주는 겹이다.

::: tip 핵심 정리
- 권한은 접속해서 묻는 사람에게만 듣는다. 백업 파일과 데이터 파일은 아무에게도 묻지 않고 읽힌다.
- 저장 암호화는 디스크를 가져간 사람을 막는다. 접속한 사람과 덤프 파일은 막지 못하므로, 덤프는 파일째 잠그고 꼭 감출 칸은 앱이 잠가서 보낸다.
- 열쇠는 데이터베이스와 떨어진 곳에 둔다. 함께 새면 잠그지 않은 것과 같다.
- 비밀번호는 솔트를 섞은 느린 해시로 저장한다. 2026년 12월의 권고는 Argon2id이고 메모리 19MiB, 반복 2번이 하한이다.
- 데이터베이스의 로그에는 앱의 계정까지만 남는다. 누가 누구의 정보를 봤는지는 앱이 적고, 그 테이블에는 넣는 권한만 준다.
- PostgreSQL의 행 단위 접근 제어는 앱이 빠뜨린 조건을 대신 붙인다. 테이블의 주인에게는 걸리지 않는다.
:::

## 문제로 확인하기

::: quiz 확인
가게가 `member` 테이블에 저장 암호화(TDE)를 켰다. 열쇠는 떨어진 곳에 두었다. 다음 가운데 이 기능이 회원의 정보를 지켜 준 일은?

1. 서버를 바꾸며 버린 옛 디스크를 누가 주워 갔다
2. 직원이 `mysqldump`로 뜬 파일을 다른 사람에게 잘못 보냈다
3. 앱의 검색 화면이 SQL 인젝션에 뚫려 회원 목록이 나갔다
4. `shop_app`의 비밀번호가 새어 누가 접속해 `SELECT`를 했다

답: 1

디스크에는 잠긴 바이트만 적혀 있고 열쇠는 다른 곳에 있으니, 주운 사람은 읽을 것이 없다.

나머지 셋은 모두 접속해서 읽은 것이다. 서버는 접속한 쪽에 풀어서 답한다. `mysqldump`도 접속해서 읽어 가는 프로그램이라 뜬 파일에는 평문이 적힌다.
:::

::: quiz 확인
햇살농협(회원 1044)은 지금까지 주문을 세 번 했고, 그 가운데 하나는 취소했다. 가게의 주문은 모두 열세 건이다. 5절의 정책을 켠 PostgreSQL에서 앱의 계정으로 다음을 돌렸다.

```sql
BEGIN;
SET LOCAL app.member_id = '1044';

SELECT COUNT(*)
FROM orders
WHERE status <> 'canceled' OR '1' = '1';

COMMIT;
```

나온 수는 얼마인가?

답: 3 | 3건 | 셋 | 세 건

쿼리의 조건은 `OR` 뒤가 언제나 참이라 아무것도 거르지 못한다. 그러면 취소한 주문까지 모두 세게 된다. 그래도 햇살농협의 주문 세 건 밖으로는 나가지 못한다. 정책이 쿼리의 조건 바깥에서 회원 번호를 한 번 더 따지기 때문이다.

13이 나오려면 정책이 없거나, 테이블의 주인이나 슈퍼유저로 돌렸어야 한다.
:::

::: quiz 확인
회원의 비밀번호를 저장하는 방법 넷이 나왔다. 2026년 12월의 OWASP 권고에 맞는 것은?

1. 회원마다 다른 솔트를 섞어 SHA-256으로 계산한다
2. AES로 암호화하고 열쇠는 KMS에 둔다
3. 모든 회원에게 같은 솔트를 섞어 Argon2id로 계산한다
4. 회원마다 다른 솔트를 섞어 Argon2id로 계산하고, 메모리 19MiB에 2번 되풀이한다

답: 4

솔트가 저마다 달라 미리 만든 표가 듣지 않고, 한 번 계산하는 데 메모리와 시간이 들어 하나씩 맞혀 보기도 어렵다.

1번은 1초에 수백만 번 맞혀 볼 수 있다. 2번은 되돌릴 수 있다. 다시 읽을 일이 없는 값에 되돌릴 길을 남겨 두면 언젠가 그 길로 샌다. 3번은 비밀번호가 같은 회원끼리 해시도 같아져서, 한 사람의 것을 맞히면 나머지도 함께 열린다.
:::

## 다음 챕터

여기까지는 서버 한 대와 그 사본을 지키고 돌보는 이야기였다. [샤딩](/study/database/62-sharding)에서는 한 대에 담기 어려울 만큼 주문이 늘었을 때, 행을 여러 서버에 나누어 담는 법과 그때 잃는 것을 본다.
