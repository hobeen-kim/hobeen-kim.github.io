---
title: "기존 회원 DB 붙이기"
description: "직접 만든 회원 DB의 회원을, 로그인하는 사람부터 비밀번호째로 Keycloak에 옮긴다. 옛 비밀번호가 계속 통하는 구멍을 막고, 남은 사람을 세어 옛 DB를 떼어 내고, 그 DB가 멈췄을 때 누가 막히는지 재 본다."
date: 2026-12-22
tags: [Keycloak, User Storage, 사용자 연동, 회원 이전]
prev: /study/keycloak/21-custom-authenticator
next: /study/keycloak/23-production-config
---

# 기존 회원 DB 붙이기

::: info 학습 목표
- 옛 회원 DB를 붙일지, 하나씩 옮길지, 한 번에 옮길지 고르고 까닭을 설명할 수 있다.
- 로그인하는 순간 회원과 비밀번호를 Keycloak으로 옮기는 저장소를 만들 수 있다.
- 옮긴 사람의 정보가 어느 쪽 것인지 구분하고, 옛 비밀번호와 지운 계정이 되살아나는 구멍을 막을 수 있다.
- 남은 회원을 세고, 사용자를 잃지 않는 순서로 옛 DB를 떼어 낼 수 있다.
- 옛 DB가 느리거나 멈췄을 때 누가 막히는지 예측하고 그 영향을 줄일 수 있다.
:::

::: tip 시작하기 전에
비밀번호가 저장되는 모습과 해시째로 옮기는 법을 다룬 [7장](/study/keycloak/07-users-credentials), 바깥의 명부를 이어 본 [17장](/study/keycloak/17-ldap), 확장을 만들어 올리는 법을 다룬 [20장](/study/keycloak/20-spi)을 먼저 읽는다.
:::

새싹농장은 Keycloak을 쓰기 전부터 회원을 받고 있었다. 직접 만든 회원 DB에 3만 명이 있고, 비밀번호는 bcrypt로 저장돼 있다. 이 회원들을 Keycloak으로 데려와야 하는데 걸리는 것이 둘이다. 3만 명에게 비밀번호를 다시 정해 달라고 부탁하고 싶지 않다. 그리고 옛 휴대폰 앱이 아직 이 DB로 로그인을 받고 있어서, DB를 오늘 닫을 수가 없다.

## 1. 붙일까, 하나씩 옮길까, 한 번에 옮길까

길은 셋이다. 회원 DB를 그대로 두고 로그인할 때마다 물어볼 수도 있고, 로그인하는 사람부터 하나씩 옮길 수도 있고, 날을 잡아 한 번에 옮길 수도 있다.

### 한 번에 옮길 수 있다면

가장 짧은 길은 한 번에 옮기는 것이다. 7장 3절에서 본 대로 bcrypt 해시를 그대로 담아 사용자를 만들고, 그 해시를 계산할 줄 아는 작은 확장을 끼운다. 만들어 보니 메서드 셋짜리 클래스와 그 Factory면 됐고, 로그인한 회원의 해시는 Argon2로 바뀌었다. 회원 DB에 물어볼 일이 없으니 이 장에서 걱정할 것의 대부분이 생기지 않는다.

새싹농장이 이 길을 못 가는 까닭은 옛 앱이다. 오늘 3만 명을 옮겨도, 내일 옛 앱에서 가입한 사람은 Keycloak에 없다. 옛 앱을 먼저 닫을 수 있는 곳이라면 이 장을 덮고 7장의 방법을 쓰는 편이 낫다.

### 붙여 두기만 하면

붙이기는 17장의 LDAP에서 `Import users`를 끈 것과 같은 모양이다. 회원 정보의 주인은 계속 회원 DB이고, Keycloak은 로그인할 때마다 물어본다. Keycloak에 저장하는 것이 없으니 나중에 떼어 내기도 쉬울 것 같다. 이렇게 붙여 놓고 `member-1004`로 로그인해 토큰의 `sub`를 꺼내 보았다.

```text
f:63552f94-bd8a-4547-98cb-b2eb14f08e2c:1004
```

17장의 표에서 본, `f:`로 시작하는 긴 값이다. 가운데는 Keycloak이 이 연동에 붙인 ID이고 끝은 회원 번호다. 새싹농장 API는 밭과 작업 기록의 주인을 이 `sub`로 적어 둔다. 그러다 회원 DB를 없애는 날이 와서 이 사람을 Keycloak으로 옮기자 `sub`가 이렇게 바뀌었다.

```text
566829bf-c304-4365-8e2d-b5cf953ec8e3
```

API에게는 처음 보는 사람이다. 그동안 쌓은 밭과 기록이 모두 주인을 잃는다.

![붙이기는 회원 DB를 떼는 날 sub가 바뀌고, 하나씩 옮기기와 한 번에 옮기기는 처음의 sub가 끝까지 가는 시간표](/images/study-keycloak/22-three-ways-light.png)
![붙이기는 회원 DB를 떼는 날 sub가 바뀌고, 하나씩 옮기기와 한 번에 옮기기는 처음의 sub가 끝까지 가는 시간표](/images/study-keycloak/22-three-ways-dark.png)

하나씩 옮기기는 첫 로그인에서 Keycloak에 사용자를 만든다. `sub`가 처음부터 Keycloak의 값이라 회원 DB를 떼어 내도 그대로다. 그래서 세 길 가운데 무엇을 고를지는 회원 DB의 앞날에 달렸다.

| 회원 DB의 앞날 | 고를 길 |
|---|---|
| 곧 닫을 수 있다 | 한 번에 옮기기(7장 3절) |
| 옛 앱이 당분간 쓰다가 닫는다 | 하나씩 옮기기 |
| 앞으로도 회원 정보의 주인이다 | 붙이기 |

셋째 줄은 회원 DB를 없앨 생각이 아예 없을 때만 고른다. 새싹농장은 둘째 줄이고, 이 장의 코드도 그 길을 간다.

::: details 실습 준비: 옛 회원 DB 흉내 내기
2장에서 만든 `auth-lab` 폴더에서 이 장의 묶음을 받아 푼다. 확장의 소스는 `member-storage` 폴더에, `members.sql`은 `compose.yaml` 옆에 놓인다. 실습 환경의 Postgres 안에 `members`라는 데이터베이스를 하나 더 만들어 옛 회원 DB로 삼는다.

```bash
curl -O https://hobeen-kim.github.io/files/keycloak-ext/member-storage.zip
unzip member-storage.zip
docker compose exec -T db createdb -U keycloak members
docker compose exec -T db psql -U keycloak members < members.sql
```

```sql
create extension pgcrypto;   -- bcrypt 해시를 만드는 함수가 들어 있다

create table members (
  id         bigint primary key,
  login_id   text not null,
  email      text,
  last_name  text,
  first_name text,
  password   text not null,                  -- bcrypt 해시
  active     boolean not null default true   -- 탈퇴하면 false
);
create unique index on members (lower(login_id));
create index on members (lower(email));

insert into members (id, login_id, email, last_name, first_name, password)
select n, 'member-' || n, 'member-' || n || '@saessak.example', '옛', '회원',
       crypt('old-pass-' || n, gen_salt('bf', 10))
  from generate_series(1001, 1010) as n;
```

회원은 `member-1001`부터 `member-1010`까지 열 명이고, 비밀번호는 `old-pass-1001`처럼 자기 번호를 붙인 것이다. 7장을 따라 하며 `member-1001`을 만들어 두었다면 먼저 지운다. 같은 아이디가 이미 있으면 회원 DB에 묻지 않는다.

옛 회원 번호를 적어 둘 속성도 선언한다. 7장 1절처럼 `User profile` 탭에서 `memberId`를 만들고, `Display name`은 "옛 회원 번호"로, 보기와 고치기는 모두 `Admin`에게만 준다.
:::

## 2. 사용자 찾기

### Keycloak에 없을 때만 불린다

로그인 화면에 아이디를 넣으면 Keycloak은 자기 DB부터 찾는다. 거기에 없을 때만 `User federation`에 등록된 저장소에 묻는다. 17장에서 LDAP을 이은 그 메뉴다. LDAP 연동도 **User Storage SPI**라는 자리에 꽂힌 Provider이고, 우리가 만들 것은 그 옆에 나란히 꽂힌다.

저장소가 할 줄 아는 일은 인터페이스로 하나씩 붙인다. 우리는 셋만 붙인다.

- `UserLookupProvider`: 아이디나 이메일로 한 사람을 찾는다.
- `CredentialInputValidator`: 비밀번호가 맞는지 확인한다.
- `CredentialInputUpdater`: 비밀번호를 바꿀 때 불린다.

목록을 보이고 검색하게 해 주는 인터페이스도 있지만 뺐다. 콘솔의 `Users`에서 아직 안 온 회원을 찾을 수 없을 뿐이고, 곧 없앨 DB를 위해 거기까지 만들 까닭은 없다.

### 찾는 순간 가져온다

찾는 메서드는 셋이다. 로그인 화면에 적은 아이디나 이메일이 그대로 넘어온다.

```java
@Override
public UserModel getUserByUsername(RealmModel realm, String username) {
    return db.byLoginId(username).map(member -> bring(realm, member)).orElse(null);
}

@Override
public UserModel getUserByEmail(RealmModel realm, String email) {
    return db.byEmail(email).map(member -> bring(realm, member)).orElse(null);
}

@Override
public UserModel getUserById(RealmModel realm, String id) {
    return null;
}
```

`db`는 회원 DB에 SQL로 묻는 `MemberDb`다. 대소문자를 가리지 않고 찾고, 탈퇴한 사람은 거른다. ID로 찾는 메서드는 비워 두었다. 가져온 사람의 ID는 Keycloak의 것이라 우리에게 물을 일이 없다.

::: details 회원 DB에 묻는 `MemberDb`의 코드
`Member`는 한 줄을 담는 `record`이고, `pool`은 6절에서 만드는 연결의 모음이다.

```java
Optional<Member> byLoginId(String loginId) {
    return find("lower(login_id) = lower(?)", loginId);
}

Optional<Member> byEmail(String email) {
    return find("lower(email) = lower(?)", email);
}

private Optional<Member> find(String condition, String value) {
    String sql = "select id, login_id, email, last_name, first_name, password"
            + " from members where active and " + condition;
    try (Connection connection = pool.getConnection();
         PreparedStatement query = connection.prepareStatement(sql)) {
        query.setString(1, value);
        try (ResultSet row = query.executeQuery()) {
            return row.next()
                    ? Optional.of(new Member(row.getLong(1), row.getString(2), row.getString(3),
                            row.getString(4), row.getString(5), row.getString(6)))
                    : Optional.empty();
        }
    } catch (SQLException e) {
        throw new IllegalStateException("could not ask the member database", e);
    }
}
```
:::

찾은 회원은 돌려주기 전에 Keycloak의 사용자로 만든다. 이것이 붙이기와 갈리는 자리다.

```java
private UserModel bring(RealmModel realm, Member member) {
    UserModel user = keycloak().getUserByUsername(realm, member.loginId());
    if (user == null) {
        user = keycloak().addUser(realm, member.loginId());
        user.setEnabled(true);
        user.setFederationLink(model.getId());
    } else if (!model.getId().equals(user.getFederationLink())) {
        return null;
    }
    copy(realm, member, user);
    return user;
}
```

`setFederationLink`는 이 사람이 어느 저장소에서 왔는지 적는다. `model`은 콘솔에 등록해 둔 이 저장소의 설정이고, 그 ID가 적히는 값이다. 17장에서 `Federation link`로 본 값이고, 이 장에서는 **연결**이라고 부른다. 연결이 있는 사람의 비밀번호는 Keycloak이 그 저장소에도 물어본다. 만들어진 사용자는 스스로 가입한 사람과 똑같아서, 기본 역할과 [8장](/study/keycloak/08-roles-groups) 2절의 `Default groups`를 함께 받는다.

`else if`는 이미 Keycloak에 있는 사람을 지킨다. 회원이 옮겨 온 다음 Keycloak에서 이메일을 바꿨다고 하자. 누가 로그인 화면에 그 회원의 옛 이메일을 넣으면, Keycloak에는 없는 주소라 우리에게 묻는다. 회원 DB에는 옛 주소가 남아 있으니 찾아진다. 이때 연결이 없는 사람이면 이미 Keycloak의 사람이므로 `null`을 돌려주어 모르는 척한다. 그대로 돌려주면 바로 다음의 `copy`가 본인이 바꾼 이메일과 이름을 옛것으로 되돌려 놓는다.

Keycloak의 DB를 볼 때 흔히 쓰는 `session.users()`는 여기서 쓸 수 없다. 모든 저장소를 차례로 도는 것이라 우리 클래스를 다시 부른다. 그렇게 바꿔 보니 서로를 끝없이 부르다가 3초 뒤에 400으로 끝났다. 그래서 `keycloak()`은 Keycloak 자신의 DB만 보는 것을 돌려준다.

```java
/** Keycloak 자신의 DB. session.users()로 찾으면 이 클래스를 다시 부른다 */
private UserProvider keycloak() {
    return session.getProvider(UserProvider.class);
}
```

### 무엇을 옮겨 적나

`bring`의 끝에서 부르는 `copy`가 회원의 정보를 옮겨 적는다.

```java
private void copy(RealmModel realm, Member member, UserModel user) {
    if (member.email() != null && keycloak().getUserByEmail(realm, member.email()) == null) {
        user.setEmail(member.email());
        user.setEmailVerified(true);   // 옛 서비스가 가입할 때 확인한 주소다
    }
    user.setFirstName(member.firstName());
    user.setLastName(member.lastName());
    user.setSingleAttribute("memberId", String.valueOf(member.id()));
}
```

이메일에만 조건이 붙었다. Realm 안에서 이메일은 겹칠 수 없어서, 조건 없이 넣었을 때는 같은 이메일을 쓰는 사람이 이미 있으면 로그인이 400으로 끝났다. 지금은 비워 둔 채 넘어가고, 회원은 7장 1절에서 본 "계정 정보 업데이트" 화면에서 다른 주소를 적는다.

`setEmailVerified`는 옛 서비스가 메일 주소를 정말 확인했을 때만 켠다. 이 줄 없이 `Verify email`을 켠 Realm(7장 5절)에서 해 보니, 회원은 맞는 비밀번호를 넣고도 메일의 링크를 열기 전에는 앱에 들어가지 못했다. 확인한 적이 없는 주소라면 그렇게 한 번 묻는 편이 맞으니 이 줄을 뺀다.

`memberId`는 앱을 위한 것이다. 옛 앱이 쌓은 기록은 회원 번호로 묶여 있고, 새 토큰의 `sub`에는 그 번호가 없다. 번호를 속성으로 남겨 두고 [9장](/study/keycloak/09-client-scope-mapper) 2절처럼 매퍼를 더하니 토큰에 `"member_id": 1004`가 실렸다. 새싹농장 API는 이 회원이 처음 왔을 때 옛 번호의 기록을 찾아 새 `sub`에 이어 준다.

## 3. 비밀번호 확인하기

### 맞으면 그 자리에서 옮긴다

사람을 찾았으면 비밀번호를 볼 차례다. 연결이 있는 사람이므로 Keycloak은 우리 저장소의 `isValid`를 부른다.

```java
@Override
public boolean isValid(RealmModel realm, UserModel user, CredentialInput input) {
    String typed = input.getChallengeResponse();
    Optional<Member> member = db.byLoginId(user.getUsername())
            .filter(found -> OpenBSDBCrypt.checkPassword(found.password(), typed.toCharArray()));
    member.ifPresent(found -> move(realm, found, user, typed));
    return member.isPresent();
}

private void move(RealmModel realm, Member member, UserModel user, String password) {
    copy(realm, member, user);
    PasswordHashProvider hash = session.getProvider(PasswordHashProvider.class);
    user.credentialManager().createStoredCredential(hash.encodedCredential(password, -1));
    user.setFederationLink(null);
}
```

bcrypt를 계산하는 `OpenBSDBCrypt`는 BouncyCastle이라는 라이브러리에 있다. 20장 6절에서 한 것처럼 서버의 `lib/lib/main`을 먼저 열어 보니 `bcprov-jdk18on`이 이미 있었다. `pom.xml`에는 `provided`로 적고 JAR는 따로 넣지 않는다.

비밀번호가 맞으면 `move`가 불린다. 7장 3절에서 말했듯이, 비밀번호를 글자 그대로 손에 쥐는 것은 이 순간뿐이다. 이때 Argon2로 다시 계산해 Keycloak에 저장한다. `-1`은 계산 횟수를 Keycloak의 기본값에 맡긴다는 뜻이다. 그리고 마지막 줄에서 연결을 지운다. 순서로 보면 이렇다.

![Keycloak이 못 찾은 회원을 우리 확장이 회원 DB에서 찾아 만들고, 비밀번호가 맞으면 새 해시를 저장하고 연결을 지우는 순서](/images/study-keycloak/22-first-login-light.png)
![Keycloak이 못 찾은 회원을 우리 확장이 회원 DB에서 찾아 만들고, 비밀번호가 맞으면 새 해시를 저장하고 연결을 지우는 순서](/images/study-keycloak/22-first-login-dark.png)

두 번째 로그인부터는 11번뿐이다. 회원 DB와 우리 확장은 이 사람의 로그인에서 완전히 빠진다.

해시를 만들어 바로 저장한 데에는 까닭이 있다. 비밀번호를 바꿀 때 흔히 쓰는 `updateCredential`로 저장하면 [15장](/study/keycloak/15-password-policy)의 정책 검사를 지나간다. 15자 이상을 요구하는 정책을 걸고 그렇게 해 보니, 짧은 비밀번호를 쓰던 회원은 맞게 넣고도 400 오류 화면에서 멈췄다. 새 규칙은 다음에 비밀번호를 바꿀 때부터 지키게 하면 된다.

### 연결을 지우지 않으면

`move`의 마지막 줄을 빼도 로그인은 똑같이 되어서, 빠뜨려도 알아채기 어렵다. 연결을 남겨 둔 채로 회원의 비밀번호를 새로 정해 보았다. 새 비밀번호로도, 바꾸기 전의 옛 비밀번호로도 들어갈 수 있었다.

![연결이 남으면 새 비밀번호는 Keycloak에서, 옛 비밀번호는 회원 DB에서 통과하고 연결을 지우면 새것만 통과하는 모습](/images/study-keycloak/22-two-doors-light.png)
![연결이 남으면 새 비밀번호는 Keycloak에서, 옛 비밀번호는 회원 DB에서 통과하고 연결을 지우면 새것만 통과하는 모습](/images/study-keycloak/22-two-doors-dark.png)

연결이 있는 사람이면 Keycloak은 회원 DB와 자기 해시에 모두 묻고, 하나만 맞아도 들여보낸다. 비밀번호가 샌 것 같아서 바꾼 사람에게는 바꾼 보람이 없다. 샌 비밀번호가 회원 DB에서 계속 통하기 때문이다.

같은 구멍이 다른 길로도 생긴다. 옛 비밀번호가 기억나지 않아 "비밀번호를 잊으셨나요?"부터 누른 회원이다. 아이디를 찾을 때 가져왔으니 연결은 있는데, 비밀번호를 맞힌 적이 없으니 `move`는 불리지 않았다. 그래서 비밀번호를 바꿀 때 불리는 메서드에서도 연결을 지운다.

```java
@Override
public boolean updateCredential(RealmModel realm, UserModel user, CredentialInput input) {
    user.setFederationLink(null);
    return false;
}
```

`false`는 우리가 저장하지 않았다는 뜻이고, 그러면 Keycloak이 자기 DB에 저장한다. 이 메서드를 넣기 전에는 옛것과 새것이 둘 다 통했고, 넣은 다음에는 새것만 통했다. 메일로 되찾을 때도, 7장 5절의 `kc_action=UPDATE_PASSWORD`로 바꿀 때도 같았다.

### 올려서 로그인하기

20장 4절에서 `compose.yaml`에 이어 둔 `providers` 폴더를 그대로 쓴다. 회원 DB의 주소와 계정은 코드에 넣지 않고 환경 변수로 준다.

```yaml
  keycloak:
    environment:
      KC_SPI_STORAGE__MEMBER_DB__URL: jdbc:postgresql://db:5432/members?loginTimeout=2&socketTimeout=2
      KC_SPI_STORAGE__MEMBER_DB__USERNAME: keycloak
      KC_SPI_STORAGE__MEMBER_DB__PASSWORD: keycloak
```

주소 끝의 두 값은 6절에서 쓴다. 이 확장은 회원 DB를 읽기만 하므로, 운영에서는 `members` 테이블을 읽을 수만 있는 계정을 따로 만들어 쓴다.

`mvn package`로 만든 JAR를 `providers`에 복사하고 `docker compose up -d`로 다시 띄운다. 이번에는 로그에 `KC-SERVICES0047`이 없다. User Storage는 20장에서 말한, 바깥에 공개한 여덟 자리 가운데 하나라서 경고하지 않는다. 대신 `User federation`을 열어 확인한다. 아무 연동도 없으면 `Add Member-db providers`가, 이미 하나라도 있으면 `Add new provider`의 목록에 `Member-db`가 보인다. 그것을 누르고 `UI display name`에 "옛 회원 DB"라고 적어 저장한다.

![User federation에 옛 회원 DB와 회사 LDAP이 나란히 켜져 있는 화면](/images/study-keycloak/22-user-federation-light.png)
![User federation에 옛 회원 DB와 회사 LDAP이 나란히 켜져 있는 화면](/images/study-keycloak/22-user-federation-dark.png)

화면은 17장의 LDAP을 지우지 않은 Realm이다. Keycloak은 둘을 똑같은 저장소로 다룬다.

::: details kcadm.sh로 더하기, 그리고 Factory의 코드
`kc`는 14장 5절에서 만든 줄임 명령이다.

```bash
kc create components -r saessak -s name='옛 회원 DB' -s providerId=member-db \
  -s providerType=org.keycloak.storage.UserStorageProvider
```

`providerId`에 적은 `member-db`는 Factory의 `getId`가 돌려주는 이름이다. 등록 파일의 이름은 `META-INF/services/org.keycloak.storage.UserStorageProviderFactory`다.

```java
package example.saessak.member;

import java.util.Objects;
import org.keycloak.Config;
import org.keycloak.component.ComponentModel;
import org.keycloak.models.KeycloakSession;
import org.keycloak.storage.UserStorageProviderFactory;

public class MemberStorageFactory implements UserStorageProviderFactory<MemberStorage> {

    private MemberDb db;

    @Override
    public String getId() {
        return "member-db";
    }

    @Override
    public String getHelpText() {
        return "로그인하는 회원을 옛 회원 DB에서 찾아 Keycloak으로 옮긴다.";
    }

    @Override
    public void init(Config.Scope config) {
        String url = Objects.requireNonNull(config.get("url"), "set --spi-storage--member-db--url");
        db = new MemberDb(url, config.get("username"), config.get("password"));
    }

    @Override
    public MemberStorage create(KeycloakSession session, ComponentModel model) {
        return new MemberStorage(session, model, db);
    }

    @Override
    public void close() {
        db.close();
    }
}
```

주소를 주지 않고 띄우면 서버가 `ERROR: set --spi-storage--member-db--url`이라고 말하고 멈춘다. 첫 로그인이 실패할 때까지 모르고 지나가는 것보다 낫다.
:::

이제 새싹농장 웹에 `member-1001`과 `old-pass-1001`로 로그인한다. 아무 일도 없었다는 듯이 앱으로 돌아간다. `member-1002`로는 비밀번호를 일부러 틀려 본다. 그런 다음 17장 3절에서 쓴 쿼리로 두 사람을 들여다본다.

```bash
docker compose exec db psql -U keycloak keycloak -c "
select u.username, u.federation_link, count(c.id) as credentials
  from user_entity u
  join realm r on r.id = u.realm_id
  left join credential c on c.user_id = u.id
 where r.name = 'saessak' and u.username like 'member-%'
 group by 1, 2 order by 1;"
```

```text
  username   |           federation_link            | credentials
-------------+--------------------------------------+-------------
 member-1001 |                                      |           1
 member-1002 | 5ab86afa-7889-4061-ba0f-41cee4942231 |           0
```

1001은 연결이 없고 비밀번호가 Keycloak에 있다. 다 옮긴 사람이다. 1002는 사용자만 만들어졌고 연결이 남아 있다. 맞는 비밀번호를 넣는 날 마저 옮겨진다.

그렇다면 남이 아이디를 이것저것 넣어 보기만 해도 사용자가 불어날까? 만들어지는 것은 회원 DB에 있는 사람뿐이고, 없는 아이디로는 아무도 생기지 않는다. 1002처럼 만들어진 사람도 비밀번호가 맞기 전에는 들어오지 못한다.

## 4. 캐시와 바뀐 정보

옛 앱이 돌고 있는 동안 회원 DB의 내용은 계속 바뀐다. 옛 앱에서 비밀번호를 바꾸거나 탈퇴한 사람은 Keycloak에서 어떻게 될까? 그 사람이 어디까지 옮겨졌느냐에 따라 다르다.

![회원이 아직 안 온 사람, 가져오기만 한 사람, 옮긴 사람으로 바뀌고 옮긴 사람만 Keycloak이 주인인 세 상태](/images/study-keycloak/22-member-states-light.png)
![회원이 아직 안 온 사람, 가져오기만 한 사람, 옮긴 사람으로 바뀌고 옮긴 사람만 Keycloak이 주인인 세 상태](/images/study-keycloak/22-member-states-dark.png)

3절의 1001이 오른쪽, 1002가 가운데다. 상태마다 한 사람씩 두고, 회원 DB의 값을 바꾼 다음 로그인해 보았다.

| 옛 앱에서 한 일 | 안 온 사람 | 가져오기만 한 사람 | 옮긴 사람 |
|---|---|---|---|
| 이메일을 바꿨다 | 새 이메일로 온다 | 새 이메일로 바뀐다 | 그대로다 |
| 비밀번호를 바꿨다 | 새것이 통한다 | 새것이 통한다 | 옛것이 통한다 |
| 탈퇴했다 | 막힌다 | 막힌다 | 계속 들어온다 |

앞의 두 칸은 걱정할 것이 없다. 비밀번호를 볼 때마다 회원 DB에 묻고, 그때 정보도 함께 옮겨 적기 때문이다. 문제는 맨 오른쪽 칸이다. 옮긴 사람의 정보는 이제 Keycloak이 주인이라, 옛 앱에서 무엇을 바꾸든 전해지지 않는다. 탈퇴한 줄 아는 사람이 새 앱에서는 여전히 회원이다.

코드로 두 곳을 맞추려고 들면 어느 쪽이 맞는지부터 정할 수가 없다. 그래서 바꾸는 곳을 한 곳으로 모은다. 옛 앱에서 정보 고치기, 비밀번호 바꾸기, 탈퇴 메뉴를 닫고 그 단추를 Keycloak의 계정 콘솔(7장 6절)로 보낸다. 아직 안 온 사람도 계정 콘솔에 로그인하면서 옮겨지므로 고친 것이 엇갈리지 않는다.

새 가입은 옛 앱이 계속 받아도 된다. 그 사람도 새 앱에 처음 로그인할 때 똑같이 옮겨진다. 다만 옛 앱의 로그인에는 회원 DB의 비밀번호가 계속 쓰인다. 새 앱에서 비밀번호를 바꾼 사람은 두 앱의 비밀번호가 달라지므로, 함께 쓰는 기간은 짧게 잡는다.

### 지운 사람이 되살아난다

탈퇴를 Keycloak에서 받을 때는 하나를 더 챙긴다. 옮긴 회원을 Keycloak에서 지우고, 그 사람의 옛 비밀번호로 로그인해 보았다. 새 `sub`를 달고 다시 들어왔다. Keycloak에서 사라졌으니 처음 보는 사람이 됐고, 회원 DB에는 그대로 남아 있었기 때문이다. 그 사이에 비밀번호를 새로 정했던 사람이라도 옛 비밀번호가 다시 통한다.

그러니 회원 DB를 떼어 내기 전까지는 사용자를 지우지 말고 끈다. 꺼 둔 사람은 Keycloak이 먼저 찾아내므로 회원 DB까지 가지 않는다. 정말 지워야 한다면 회원 DB에서도 함께 탈퇴로 바꾼다.

### 캐시는 건드리지 않는다

17장 5절에서는 캐시의 수명을 15분으로 줄였다. 여기서는 처음 값 그대로 둔다. 옮긴 사람은 Keycloak의 보통 사용자라서, 고칠 때 Keycloak이 캐시의 사본도 함께 치운다. 아직 옮기지 않은 사람은 로그인할 때마다 회원 DB에 묻는다. 비밀번호를 확인한 결과는 캐시에 남기지 않는다.

붙이기를 골랐다면 이야기가 다르다. 그렇게 붙여 놓고 회원 DB에서 탈퇴시켜 보니, 새 로그인은 막혔지만 이미 받은 토큰은 캐시를 비울 때까지 계속 갱신됐다. 17장의 `staff01`과 똑같은 일이다. 그때는 `Cache policy`를 17장처럼 정한다.

## 5. 다 옮겼는지 확인하고 연결을 끊는 날

### 얼마나 남았나

몇 달이 지나 옛 앱을 쓰는 사람이 거의 없어졌다. 회원 DB를 닫아도 되는지는 세어 보아야 안다. 옮겨 온 사람에게는 `memberId`가 있으므로 그것으로 찾고, 연결이 있는지로 나눈다.

```bash
docker compose exec db psql -U keycloak keycloak -c "
select count(*) filter (where u.federation_link is null) as moved,
       count(*) filter (where u.federation_link is not null) as waiting
  from user_entity u
  join realm r on r.id = u.realm_id
  join user_attribute a on a.user_id = u.id and a.name = 'memberId'
 where r.name = 'saessak';"
docker compose exec db psql -U keycloak members -c "
select count(*) from members where active;"
```

`member-1001`부터 `member-1006`까지는 맞게 로그인하고, `member-1007`만 비밀번호를 틀리게 넣은 다음의 결과다. 3절에서 틀려 둔 1002도 이번에는 맞게 넣었다.

```text
 moved | waiting
-------+---------
     6 |       1

 count
-------
    10
```

회원 열 명 가운데 여섯을 옮겼다. 한 명은 가져오기만 했고, 나머지 셋은 온 적이 없다. 누구인지는 두 DB의 회원 번호를 견주면 나온다.

```bash
docker compose exec -T db psql -U keycloak keycloak -Atc "
select a.value from user_attribute a
  join user_entity u on u.id = a.user_id join realm r on r.id = u.realm_id
 where r.name = 'saessak' and a.name = 'memberId' and u.federation_link is null;" | sort > moved.txt
docker compose exec -T db psql -U keycloak members -Atc "
select id from members where active;" | sort > all.txt
comm -13 moved.txt all.txt
```

```text
1007
1008
1009
1010
```

이 사람들에게 언제까지 한 번 로그인해 달라는 메일을 보낸다. 그래도 끝내 오지 않는 사람은 있다. 로그인해야 옮겨지는 방식에는 저절로 끝나는 날이 없으므로, 날을 정하고 끊는다.

### 끊는 순서

순서가 틀리면 사용자를 잃는다. 실습에서 끝까지 해 본 순서는 이렇다.

1. 옛 앱을 닫는다. 회원 DB로 들어오던 가입과 로그인이 멈춘다.
2. `User federation`에서 "옛 회원 DB"를 열고 `Action`에서 `Unlink users`를 누른다. 가져오기만 한 사람의 연결이 지워진다.
3. 같은 메뉴의 `Delete provider?`로 연동을 지운다.
4. 온 적이 없는 사람을 비밀번호 없이 만들고, 새 비밀번호를 정하라는 메일을 보낸다(7장 3절과 5절).
5. `compose.yaml`에 더한 세 줄과 JAR를 빼고 다시 띄운다. 운영이라면 이미지를 다시 빌드한다.

![옛 회원 DB의 Action 메뉴에서 Delete provider보다 먼저 누를 Unlink users를 가리킨 화면](/images/study-keycloak/22-unlink-first-light.png)
![옛 회원 DB의 Action 메뉴에서 Delete provider보다 먼저 누를 Unlink users를 가리킨 화면](/images/study-keycloak/22-unlink-first-dark.png)

둘째를 건너뛰고 연동부터 지워 보았더니 `member-1007`이 Keycloak에서 사라졌다. 연동을 지우면 거기에 연결된 사용자까지 [함께 지워진다](https://www.keycloak.org/docs/latest/server_development/index.html#import-implementation-strategy). 확인 창에는 `all associated data will be removed`라고만 나와서 사람이 지워진다는 뜻인 줄 알기 어렵다. 옮긴 여섯은 연결이 없어서 무사했다. `Unlink users`를 먼저 누르자 1007도 남았다. 비밀번호가 없어서 바로 로그인하지는 못하지만, "비밀번호를 잊으셨나요?"로 새로 정하고 들어올 수 있었다.

넷째를 앞으로 당길 수도 없다. 연동이 붙어 있는 동안 `member-1009`를 만들려고 하니 409 `User exists with same email`이 돌아왔다. Keycloak이 겹치는 사람이 있는지 우리 저장소에도 물었고, 회원 DB에는 그 사람이 있기 때문이다.

다섯째를 셋째보다 먼저 하면 조용한 고장이 난다. 연동은 남아 있는데 JAR만 없는 서버를 띄워 보았다. 옮긴 사람은 평소처럼 들어왔고, 옮기지 않은 사람은 맞는 비밀번호를 넣고도 "잘못된 사용자 이름 또는 비밀번호입니다."를 만났다. 까닭은 로그에만 있다. 새 이미지에 JAR를 빠뜨렸을 때도 똑같은 모습이 된다.

```text
WARN  [org.keycloak.storage.AbstractStorageManager] Configured StorageProvider 옛 회원 DB of provider id member-db does not exist
```

::: details kcadm.sh로 연결을 끊고 연동 지우기
```bash
ID=$(kc get components -r saessak -q name='옛 회원 DB' \
  --fields id --format csv --noquotes)
kc create user-storage/$ID/unlink-users -r saessak
kc delete components/$ID -r saessak
```
:::

회원 DB는 연동을 떼자마자 지우지 않는다. 백업해 두고, 회원에게 알린 보관 기간이 지나면 지운다.

## 6. 회원 DB가 느리거나 죽었을 때

옮기는 동안에는 로그인이 회원 DB에 기댄다. 그 DB가 멈추면 누가 막힐까? 회원 DB로 가는 길을 끊어 보고, 이어지기는 하는데 답이 오지 않게도 해 보았다. 로그인 화면을 열고 비밀번호를 내서 결과를 받기까지 다섯 번씩 재어 가운데값을 적었다. 400이 붙은 칸은 그만큼 기다린 끝에 오류 화면이 나온 것이다.

| 로그인한 사람 | 평소 | 꺼졌을 때 | 답이 없을 때 |
|---|---:|---:|---:|
| 민지 | 0.06초 | 0.04초 | 0.05초 |
| 옮긴 회원 | 0.05초 | 0.04초 | 0.04초 |
| 안 옮긴 회원 | 0.12초 | 1.04초, 400 | 2.05초, 400 |
| 없는 아이디 | 0.04초 | 1.04초, 400 | 2.05초, 400 |

옮긴 회원은 회원 DB가 멈춘 줄도 모른다. 3절에서 연결을 지운 덕분이고, 옮긴 사람이 늘수록 회원 DB에 기대는 사람이 준다. 붙이기를 골랐다면 회원 모두가 셋째 줄이다. 넷째 줄도 눈여겨본다. Keycloak에 없는 아이디는 모두 회원 DB에 물어보므로, 아이디를 잘못 적은 민지까지 오류 화면을 만난다.

### 기다리는 시간에 끝을 둔다

답이 없는데도 2초 만에 끝난 것은 제한을 걸어 두었기 때문이다. 제한이 없는 코드로 바꾸고 Keycloak의 DB 연결을 열 개로 줄인 다음, 안 옮긴 회원 열두 명이 한꺼번에 로그인하게 했다. 회원 DB와 아무 상관이 없는 민지까지 15초가 넘도록 답을 받지 못했다. 20장 5절에서 본 그 일이다. 회원 DB를 기다리는 요청마다 Keycloak의 DB 연결을 하나씩 쥐고 놓지 않는다. 제한을 다시 걸자 같은 상황에서 민지는 1.62초 만에 들어갔다.

이것은 이벤트 저장을 끄고 잰 값이다. 켜 두면 실패한 로그인마다 기록할 연결이 하나 더 필요해서, 제한을 걸고도 15초 안에 풀리지 않았다. 제한은 연결이 넉넉할 때 제 몫을 한다.

제한은 연결을 여는 코드에 모여 있다. `MemberDb`의 생성자다.

```java
pool = AgroalDataSource.from(new AgroalDataSourceConfigurationSupplier()
        .connectionPoolConfiguration(p -> p
                .maxSize(10)
                .acquisitionTimeout(Duration.ofSeconds(2))
                .validateOnBorrow(true)
                .connectionValidator(ConnectionValidator.defaultValidatorWithTimeout(1))
                .connectionFactoryConfiguration(c -> c
                        .jdbcUrl(url)
                        .readOnly(true)
                        .principal(new NamePrincipal(username))
                        .credential(new SimplePassword(password)))));
```

맺어 둔 연결을 모아 두고 돌려쓰는 커넥션 풀이다. 원리는 [26장](/study/keycloak/26-database-performance) 2절에 있다. Keycloak이 자기 DB에 쓰는 Agroal이 서버에 이미 있어서 그것을 빌렸다. 풀은 Factory가 `init`에서 하나만 만든다. 로그인마다 새로 만들면 돌려쓸 것이 없다.

- `maxSize`는 회원 DB에 맺을 연결의 위쪽 끝이다. 옛 앱이 쓸 몫을 남겨 둔다. Keycloak이 두 대면([24장](/study/keycloak/24-clustering)) 두 배가 된다.
- `acquisitionTimeout`은 연결이 모두 나가 있을 때 자리가 나기를 기다리는 시간이다. 새로 이으려다 거절당하면 풀은 이 시간 안에서 [1초 뒤에 한 번 더](https://github.com/agroal/agroal/blob/3.2.1/agroal-api/src/main/java/io/agroal/api/configuration/supplier/AgroalConnectionPoolConfigurationSupplier.java) 해 본다. 표에서 회원 DB가 꺼졌을 때의 1초가 이것이다.
- `validateOnBorrow`는 빌려주기 전에 연결이 살아 있는지 본다. 바로 아래 줄이 그 확인에 1초까지만 쓰게 한다.
- 주소 끝에 붙인 [`loginTimeout`과 `socketTimeout`](https://jdbc.postgresql.org/documentation/use/)은 새로 이을 때와 답을 기다릴 때의 제한이다.

셋째를 처음에는 빠뜨렸다. 그랬더니 회원 DB를 껐다가 다시 켠 뒤에도 로그인이 계속 실패했다. 풀이 이미 끊어진 연결을 그대로 내주고 있었고, 로그에는 `This connection has been closed.`가 되풀이됐다. 확인을 켜자 DB가 돌아온 다음 첫 로그인부터 됐다. 회원 DB가 꺼진 채로 Keycloak을 다시 띄워도 서버는 떴다. 연결은 처음 물어볼 때 맺기 때문이다.

### 모르는 것을 없다고 답하지 않는다

회원 DB에 묻지 못했을 때 우리 코드는 예외를 그대로 던지고, 로그인한 사람은 오류 화면을 본다. 불친절해 보여서 "그런 사람이 없다"고 넘기고 싶어진다. Keycloak에는 이럴 때 쓰라는 것처럼 보이는 `StorageUnavailableException`도 있다. 이것을 던지게 바꾸고, 회원 DB를 끈 채로 가입 화면에 `member-1009`를 넣어 보았다. 가입이 됐다. 물어보지 못한 것을 없다고 여겼으니, 회원 DB가 멈춘 사이에 남이 그 아이디를 가져간 것이다. 진짜 1009는 돌아와도 자기 아이디로 들어올 수 없다.

지금 코드로는 같은 때 가입이 400으로 막혔다. 물어보지 못했으면 멈추는 편이 낫다.

::: details 공식 문서의 방법을 쓰지 않은 까닭
Keycloak에는 확장이 쓸 DB를 하나 더 잇는 [공식 방법](https://www.keycloak.org/server/db#multiple-datasources)이 있다. `--db-kind-members=postgres` 같은 옵션을 주고 JAR에 `persistence.xml`을 넣는다. 이 길로도 만들어 보았는데 첫 로그인이 500으로 끝났다.

```text
prepared transactions are disabled. Hint: Set "max_prepared_transactions" to a nonzero value.
```

Keycloak의 DB와 회원 DB를 한 트랜잭션으로 묶으려 하기 때문이다. Postgres의 설정을 고치면 되지만, 한 사람을 읽기만 하는 일에 옛 앱의 DB 설정까지 바꾸고 싶지는 않았다. 여기에 쓰는 `persistence.xml`이 27에서 [없어진다는 예고](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes)도 있다. 새로 만드는 확장에서 회원 DB에 쓰기까지 해야 한다면 그때는 이 방법부터 본다.
:::

::: tip 핵심 정리
- 회원 DB를 곧 닫을 수 있으면 한 번에 옮기고, 옛 앱과 함께 써야 하면 하나씩 옮긴다. 붙이기만 하면 떼어 내는 날 `sub`가 바뀐다.
- 찾는 순간 사용자를 만들고, 비밀번호가 맞는 순간 해시를 새로 저장하고 연결을 지운다.
- 연결이 남아 있으면 회원 DB의 옛 비밀번호가 계속 통한다. 비밀번호를 바꿀 때도 연결을 지운다.
- 옮긴 사람의 정보는 Keycloak이 주인이다. 회원 DB를 떼어 내기 전에는 사용자를 지우지 말고 끈다.
- 연동을 지우기 전에 `Unlink users`를 누른다. 건너뛰면 연결된 사용자가 함께 지워진다.
- 회원 DB에는 기다릴 시간의 끝을 정하고, 물어보지 못했으면 없다고 답하지 않는다.
:::

::: details 확인 문제
1. 물려받은 서비스에서 회원 5천 명이 Keycloak으로 로그인하고 있다. 토큰을 보니 `sub`가 모두 `f:`로 시작한다. 내년에는 회원 DB를 닫을 계획이다. 언제 무엇을 바꾸겠는가?
2. 비밀번호가 샌 것 같다는 회원에게 새 비밀번호를 정하게 했다. 다음 날 그 회원의 계정에 또 모르는 로그인이 있었다. DB에서 무엇을 보고, 코드의 어디를 의심하겠는가?
3. 회원 DB를 점검하느라 새벽에 10분 동안 멈춘다. 옮긴 회원은 전체의 80퍼센트다. 누가 무엇을 겪고, 미리 확인할 것은 무엇인가?

**답 가이드**
1. 지금 바꾼다. `f:`로 시작하면 붙이기만 한 것이고, 앱이 그 값으로 묶는 기록은 날마다 는다. 하나씩 옮기는 저장소로 바꾸고, 앱에는 옛 `sub`의 끝에 붙은 회원 번호와 새 토큰의 `member_id`를 짝지어 기록의 주인을 새 `sub`로 고쳐 적는 일을 넣는다. 회원 DB를 닫은 다음에는 짝지을 단서를 찾기가 훨씬 어렵다.
2. `user_entity`에서 그 회원의 `federation_link`를 본다. 값이 남아 있으면 회원 DB의 옛 비밀번호가 여전히 통한다. 비밀번호를 옮기는 코드의 마지막에서 연결을 지우는지, `updateCredential`이 있는지 확인한다. 연결이 비어 있다면 샌 것이 비밀번호가 아닐 수 있으니 열린 세션부터 끊는다.
3. 옮긴 회원과 Keycloak의 계정은 평소와 같다. 옮기지 않은 20퍼센트와 아이디를 잘못 적은 사람은 오류 화면을 만나고, 새로 가입하려는 사람도 막힌다. 시간 제한이 걸려 있어 다른 사람까지 느려지지 않는지, 끊긴 연결을 가려내는 확인이 켜져 있어 점검이 끝나면 저절로 돌아오는지를 시험 서버에서 미리 본다.
:::

## 다음 챕터

이것으로 Keycloak에 없는 기능을 더하는 이야기가 끝났다. [23장](/study/keycloak/23-production-config)부터는 지금까지 `start-dev`로 띄운 서버를 운영에 내놓을 준비를 한다. 주소와 인증서를 정하고, 20장부터 만든 확장을 넣은 이미지를 만든다.
