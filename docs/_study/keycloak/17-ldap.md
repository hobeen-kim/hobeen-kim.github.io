---
title: "LDAP과 SCIM: 회사 계정 들여오기"
description: "회사의 직원 명부를 Keycloak에 잇고 비밀번호가 어디서 확인되는지 기록으로 본다. 그만둔 사람이 언제부터 들어오지 못하는지 재어 본 다음, 인사 시스템이 바로 알려 주는 SCIM까지 잇는다."
date: 2026-12-22
tags: [Keycloak, LDAP, SCIM, 사용자 연동]
prev: /study/keycloak/16-mfa-passkey
next: /study/keycloak/18-identity-brokering
---

# LDAP과 SCIM: 회사 계정 들여오기

::: info 학습 목표
- LDAP 연동과 SCIM과 계정 중개를 누가 먼저 움직이는지로 구분하고, 상황에 맞는 것을 고를 수 있다.
- LDAP을 연동하고, 들어오지 못하는 직원이 있을 때 까닭을 찾을 수 있다.
- LDAP에서 온 사람의 비밀번호가 어디서 확인되는지 기록을 보고 설명할 수 있다.
- 그만둔 사람이 새 로그인, 열린 세션, 이미 나간 토큰에서 저마다 언제 막히는지 계산할 수 있다.
- SCIM으로 사용자를 만들고 끄게 하고, 부르는 쪽의 권한을 좁힐 수 있다.
:::

::: tip 시작하기 전에
필수 작업과 자격 증명은 [7장](/study/keycloak/07-users-credentials)에서, 역할을 그룹에 붙이는 법은 [8장](/study/keycloak/08-roles-groups)에서 먼저 읽는다. 실습은 `python3 realm.py saessak`으로 새로 만든 Realm에 8장 4절 끝의 명령을 돌려 놓고 시작한다. 이 장의 4절이 거기서 만든 `/staff/support` 그룹을 이어 쓴다. 7절의 SCIM은 [6장](/study/keycloak/06-service-account)의 서비스 계정을 쓴다.
:::

새싹농장 회사에는 Keycloak이 생기기 전부터 쓰던 직원 명부가 있다. 새 직원이 오면 인사 담당이 여기에 이름을 올리고, 메일도 사내 무선망도 이 계정으로 쓴다. 그런데 소라는 새싹농장에 들어올 때만 다른 비밀번호를 쓴다. Keycloak에 계정을 따로 만들었기 때문이다.

번거로운 정도로 끝나면 좋았겠지만 그렇지 않았다. 지난달에 직원 한 명이 그만두던 날, 인사 담당은 명부에서 계정을 지웠다. 한 달 뒤 소라는 Keycloak의 사용자 목록에서 그 이름을 발견했다. 계정은 켜져 있었고, 모든 농장의 자료를 여전히 볼 수 있었다.

같은 사람을 두 곳에 적어 두면 언젠가 이렇게 어긋난다. 명부는 회사 것 하나만 두고 Keycloak이 그것을 쓰게 하면 된다. 그러면 그만둔 사람은 저절로 막힐까? 어떻게 이었느냐에 따라 곧바로 막히기도 하고, 하루 종일 막히지 않기도 한다.

## 1. 계정을 가져오는 세 방향

Keycloak이 바깥의 명부를 쓰는 길은 셋이고, 누가 먼저 움직이느냐로 갈린다.

![Keycloak이 LDAP에 물어보고, 인사 시스템이 Keycloak에 알려 주고, 고객사의 로그인 서버에는 로그인을 맡기는 세 방향](/images/study-keycloak/17-three-directions-light.png)
![Keycloak이 LDAP에 물어보고, 인사 시스템이 Keycloak에 알려 주고, 고객사의 로그인 서버에는 로그인을 맡기는 세 방향](/images/study-keycloak/17-three-directions-dark.png)

첫 번째는 Keycloak이 읽으러 가는 것이다. 소라가 로그인 화면에 아이디와 비밀번호를 넣으면, Keycloak이 회사의 명부 서버에 가서 그런 사람이 있는지 찾고 비밀번호가 맞는지 물어본다. Keycloak은 이 기능을 사용자 연동(User Federation)이라고 부른다. 명부 서버와 주고받는 규격이 대개 LDAP이라 흔히 LDAP 연동이라고도 한다.

두 번째는 방향이 반대다. 인사 시스템이 Keycloak을 찾아와 이 사람을 만들라, 저 사람을 끄라고 알려 준다. 이때 쓰는 규격이 SCIM이고 Keycloak은 받는 쪽이다. Keycloak의 사용자를 다른 앱으로 내보내 주는 기능이 아니라는 것만 헷갈리지 않으면 된다.

세 번째는 로그인을 통째로 맡기는 계정 중개다. 고객사인 초록영농조합의 직원은 조합의 로그인 화면에서 비밀번호를 넣고, Keycloak은 확인이 끝난 결과만 받는다. 비밀번호가 우리 화면을 지나가지 않으므로 남의 회사 계정을 쓸 때 알맞다. 이 길은 [18장](/study/keycloak/18-identity-brokering)에서 다룬다.

세 길을 두 가지로 견주면 이렇다.

| 방향 | 비밀번호를 확인하는 곳 | 그만둔 것을 아는 때 |
|---|---|---|
| 사용자 연동(LDAP) | 회사 LDAP | Keycloak이 물어볼 때 |
| SCIM | 따로 정한다 | 인사 시스템이 알려 줄 때 |
| 계정 중개 | 그 회사의 로그인 서버 | 다음에 로그인할 때 |

가운데 칸에서는 SCIM만 장소가 아니다. 이 길로는 누가 있는지만 들어오고 비밀번호는 들어오지 않으므로, 어디서 확인할지를 계정 중개와 Keycloak의 비밀번호 가운데서 따로 정한다. 오른쪽 칸의 차이는 이 장의 끝까지 따라다닌다. 물어봐야 아는 방식이라면 물어보기 전까지는 모른다.

세 길 가운데 하나만 고를 필요는 없다. 새싹농장은 직원에게는 LDAP을 쓰고(2절부터 6절), 고객사에는 계정 중개와 SCIM을 함께 쓴다(7절).

## 2. 회사 LDAP 잇기

LDAP(Lightweight Directory Access Protocol)은 조직의 사람과 부서를 나무 모양으로 적어 두고 찾아보게 하는 규격이다. 회사 주소록을 떠올리면 가깝다. 이 규격으로 답하는 서버로는 마이크로소프트의 Active Directory(AD)가 가장 널리 쓰인다. 실습에서는 작고 가벼운 OpenLDAP을 쓴다.

![회사 아래에 people과 groups 가지가 있고 people 아래의 소라까지 길이 이어진 LDAP의 나무](/images/study-keycloak/17-ldap-tree-light.png)
![회사 아래에 people과 groups 가지가 있고 people 아래의 소라까지 길이 이어진 LDAP의 나무](/images/study-keycloak/17-ldap-tree-dark.png)

맨 위가 회사이고, 그 아래에 사람을 모은 가지 `ou=people`과 그룹을 모은 가지 `ou=groups`가 있다. 한 사람을 가리킬 때는 그 사람에서 맨 위까지 올라가는 길을 통째로 적는다. 이 이름을 **DN**(Distinguished Name)이라고 한다. 소라의 DN은 `uid=sora,ou=people,dc=saessak,dc=example`이다.

::: details 실습에 쓸 LDAP 서버 띄우기
[2장](/study/keycloak/02-quickstart)의 `auth-lab` 폴더에서 Keycloak을 띄워 둔 채로 한다. 다음을 `company.ldif`로 저장한다.

```text
dn: ou=people,dc=saessak,dc=example
objectClass: organizationalUnit
ou: people

dn: ou=groups,dc=saessak,dc=example
objectClass: organizationalUnit
ou: groups

dn: uid=sora,ou=people,dc=saessak,dc=example
objectClass: inetOrgPerson
uid: sora
cn: 소라 박
givenName: 소라
sn: 박
mail: sora@saessak.example
userPassword: ldap1234

dn: uid=staff01,ou=people,dc=saessak,dc=example
objectClass: inetOrgPerson
uid: staff01
cn: 직원 하나
givenName: 하나
sn: 직원
mail: staff01@saessak.example
userPassword: ldap1234

dn: uid=staff02,ou=people,dc=saessak,dc=example
objectClass: inetOrgPerson
uid: staff02
cn: 직원 둘
givenName: 둘
sn: 직원
mail: staff02@saessak.example
userPassword: ldap1234

dn: cn=support,ou=groups,dc=saessak,dc=example
objectClass: groupOfNames
cn: support
member: uid=sora,ou=people,dc=saessak,dc=example
```

서버를 띄우고 이 사람들을 넣는다. 메모리는 11MB쯤 쓴다.

```bash
docker run -d --name ldap --network auth-lab_default --memory 128m \
  -e OPENLDAP_BOOTSTRAP_SUFFIX="dc=saessak,dc=example" \
  -e OPENLDAP_BOOTSTRAP_DATA_ROOT_PASSWORD_HASHED=admin \
  -e OPENLDAP_BOOTSTRAP_DATA_READONLY=true \
  -e OPENLDAP_BOOTSTRAP_DATA_READONLY_PASSWORD_HASHED=readonly \
  osixia/openldap:2.6.15

docker exec -i ldap ldapadd -x -H ldap://localhost:3890 \
  -D "cn=admin,dc=saessak,dc=example" -w admin < company.ldif
```
:::

서버가 떴으면 소라의 비밀번호가 맞는지 물어보자. DN과 비밀번호를 내고 LDAP에 들어가는 것을 **바인드**(bind)라고 한다.

```bash
docker exec ldap ldapwhoami -x -H ldap://localhost:3890 \
  -D "uid=sora,ou=people,dc=saessak,dc=example" -w ldap1234
```

```text
dn:uid=sora,ou=people,dc=saessak,dc=example
```

비밀번호를 틀리게 넣으면 `Invalid credentials (49)`가 나온다. LDAP은 비밀번호를 알려 주지 않고, 맞는지 틀리는지만 답한다. Keycloak이 할 일도 이 명령과 같다.

### 연동 만들기

콘솔의 `User federation`에서 `Add Ldap providers`를 누른다. 먼저 어디에 누구의 이름으로 물어볼지 적는다.

![Connection URL에 ldap://ldap:3890을, Bind DN에 읽기 전용 계정을 적은 연결 설정 화면](/images/study-keycloak/17-ldap-connection-light.png)
![Connection URL에 ldap://ldap:3890을, Bind DN에 읽기 전용 계정을 적은 연결 설정 화면](/images/study-keycloak/17-ldap-connection-dark.png)

`Bind DN`은 Keycloak이 사람을 찾을 때 쓸 계정이다. 관리자 계정을 적으면 Keycloak이 뚫리는 날 회사 명부를 고칠 열쇠까지 함께 넘어가므로, 읽기만 할 수 있는 계정을 따로 받아 쓴다. 실습의 LDAP 서버에는 띄울 때 함께 만든 `cn=readonly,dc=saessak,dc=example`이 있다. 비밀번호는 `readonly`이고, `Bind credentials`에 넣는다. `Test connection`과 `Test authentication`을 차례로 눌러 둘 다 되는지 본다.

실습에서는 `ldap://`로 이었지만, 로그인할 때마다 직원의 비밀번호가 이 길을 지나가므로 운영에서는 `ldaps://`를 쓴다. 회사가 스스로 만든 인증서를 쓰는 LDAP이라면, 그 인증서에 서명한 인증 기관의 인증서를 `/opt/keycloak/conf/truststores`에 [넣어 두어야](https://www.keycloak.org/server/keycloak-truststore) Keycloak이 믿고 잇는다.

다음은 사람을 어떻게 알아볼지다. 같은 아이디라도 제품마다 다른 칸에 적어 둔다. `Vendor`를 고르면 그 제품에서 널리 쓰이는 값이 채워지므로, 표와 다른 칸만 고친다.

| 콘솔의 칸 | 실습의 OpenLDAP | Active Directory |
|---|---|---|
| `Vendor` | `Other` | `Active Directory` |
| `Username LDAP attribute` | `uid` | `sAMAccountName` |
| `RDN LDAP attribute` | `uid` | `cn` |
| `UUID LDAP attribute` | `entryUUID` | `objectGUID` |
| `User object classes` | `inetOrgPerson` | 채워진 값 그대로 |

`RDN LDAP attribute`는 DN의 맨 앞에 쓰는 칸이다. 소라의 DN은 `uid=sora`로 시작하니 `uid`다. `UUID LDAP attribute`는 아이디가 바뀌어도 그대로인 고유 번호가 든 칸이고, Keycloak은 이 번호로 같은 사람인지 알아본다. `User object classes`에는 사람을 나타내는 종류의 이름을 적는다. `company.ldif`에서 사람마다 붙인 `objectClass: inetOrgPerson`이 그 종류다.

AD를 고르면 `Username LDAP attribute`에 `cn`이 채워지는데, 여기에는 대개 사람의 이름이 들어 있다. 직원이 회사 컴퓨터에 로그인할 때 쓰는 아이디는 `sAMAccountName`에 있으므로 이 칸은 꼭 고친다.

`Users DN`에는 사람들이 모인 가지인 `ou=people,dc=saessak,dc=example`을 적는다. 부서마다 가지를 더 나눈 회사라면 `Search scope`를 `Subtree`로 바꾼다. 처음 값인 `One Level`은 바로 아래만 찾는다. 실습에서 `ou=people` 아래에 가지를 하나 더 만들어 사람을 넣어 보니, 그 사람은 맞는 비밀번호를 넣고도 "잘못된 사용자 이름 또는 비밀번호입니다."를 만났다. 이런 신고가 오면 비밀번호보다 찾는 범위를 먼저 의심한다.

저장하기 전에 `Edit mode`는 `READ_ONLY`로 고르고, 처음부터 켜져 있는 `Sync Registrations`는 끈다. 까닭은 3절에서 드러난다.

::: details kcadm.sh로 같은 연동 만들기
`kc`는 14장 5절에서 만든 함수다. 5절에서 정할 동기화와 캐시 값까지 함께 넣었다.

```bash
LDAP=$(kc create components -r saessak -i -s name='회사 LDAP' -s providerId=ldap \
  -s providerType=org.keycloak.storage.UserStorageProvider \
  -s 'config.vendor=["other"]' \
  -s 'config.connectionUrl=["ldap://ldap:3890"]' \
  -s 'config.authType=["simple"]' \
  -s 'config.bindDn=["cn=readonly,dc=saessak,dc=example"]' \
  -s 'config.bindCredential=["readonly"]' \
  -s 'config.editMode=["READ_ONLY"]' \
  -s 'config.usersDn=["ou=people,dc=saessak,dc=example"]' \
  -s 'config.usernameLDAPAttribute=["uid"]' \
  -s 'config.rdnLDAPAttribute=["uid"]' \
  -s 'config.uuidLDAPAttribute=["entryUUID"]' \
  -s 'config.userObjectClasses=["inetOrgPerson"]' \
  -s 'config.searchScope=["2"]' \
  -s 'config.importEnabled=["true"]' \
  -s 'config.syncRegistrations=["false"]' \
  -s 'config.fullSyncPeriod=["-1"]' \
  -s 'config.changedSyncPeriod=["900"]' \
  -s 'config.cachePolicy=["MAX_LIFESPAN"]' -s 'config.maxLifespan=["900000"]')
kc create user-storage/$LDAP/sync -r saessak -q action=triggerFullSync -o
```

`searchScope`의 1은 `One Level`, 2는 `Subtree`다.
:::

### 첫 동기화에서 소라만 빠졌다

저장한 연동을 열고 `Action`에서 `Sync all users`를 누르자 이런 답이 나왔다.

```text
2 imported users, 0 updated users, 1 users failed sync! See server log for more details
```

명부에는 셋이 있는데 둘만 들어왔다. 빠진 사람은 소라다. 서버 로그에는 이미 있는 사용자인데 이 연동에서 온 사람이 아니라서 건드리지 않았다고 적혀 있다.

```text
User with ID 'd470805d-…' is not updated during sync as he already exists in Keycloak database
but is not linked to federation provider '회사 LDAP'
```

2장에서 만들어 둔 `sora`와 이름이 겹친 것이다. 소라로 로그인해 보니 회사 비밀번호는 통하지 않고, Keycloak에 만들어 둔 옛 비밀번호가 통했다. 이런 사람은 사용자 상세 화면에 `Federation link`가 없는 것으로 가려낼 수 있다.

옛 계정을 지우고 다시 맞추자 소라도 들어왔다. 간단해 보이지만 대가가 있다. 새로 들어온 소라는 ID가 다르므로 토큰의 `sub`도 달라지고, 직접 달아 둔 역할도 사라진다. 앱의 DB가 `sub`로 소라의 기록을 찾고 있었다면 그 기록과 끊어진다. 쓰던 Realm에 LDAP을 이을 때는 이름이 겹치는 사람부터 찾아 두고, 앱의 기록을 어떻게 옮길지 정한 다음에 지운다.

## 3. 비밀번호는 여전히 LDAP에 있다

동기화를 마치면 `Users`에 소라와 직원들이 나타난다. 그러면 회사 비밀번호도 Keycloak으로 복사된 것일까? 소라가 로그인할 때 LDAP에 무엇이 도착하는지 따라가 보았다.

![소라의 비밀번호를 받은 Keycloak이 읽기 전용 계정으로 소라를 찾고, 소라의 이름으로 다시 바인드해 확인하는 순서](/images/study-keycloak/17-ldap-login-light.png)
![소라의 비밀번호를 받은 Keycloak이 읽기 전용 계정으로 소라를 찾고, 소라의 이름으로 다시 바인드해 확인하는 순서](/images/study-keycloak/17-ldap-login-dark.png)

2번부터 4번까지는 사람을 찾는 일이고, 비밀번호를 확인하는 것은 5번이다. 2절에서 손으로 해 본 바인드를 Keycloak이 대신 해 본다. `docker logs --tail 20 ldap`으로 LDAP의 기록을 보면 이 셋이 그대로 남아 있다. 볼 것만 남기고 줄였다.

```text
BIND dn="cn=readonly,dc=saessak,dc=example"
SRCH base="ou=people,dc=saessak,dc=example" filter="(entryUUID=d470805d-…)"
BIND dn="uid=sora,ou=people,dc=saessak,dc=example"
```

Keycloak의 DB도 열어 보았다. 민지는 Keycloak에 만든 계정이고 소라는 LDAP에서 온 계정이다.

```bash
docker compose exec db psql -U keycloak keycloak -c "
select u.username, u.federation_link, count(c.id) as credentials
  from user_entity u
  join realm r on r.id = u.realm_id
  left join credential c on c.user_id = u.id
 where r.name = 'saessak' and u.username in ('minji', 'sora')
 group by 1, 2 order by 1;"
```

```text
 username |    federation_link     | credentials
----------+------------------------+-------------
 minji    |                        |           1
 sora     | 7mvhUNwOTPCM_by-hl9w2w |           0
```

소라의 줄에는 비밀번호가 없다. 로그인할 때마다 LDAP에 물어보므로, 소라가 회사에서 비밀번호를 바꾸면 그 순간부터 새 비밀번호로 들어온다. Keycloak의 DB가 새어 나가도 직원들의 회사 비밀번호는 거기에 없다.

### 그러면 무엇을 가져왔나

비밀번호가 아니라면 `Import users`는 무엇을 가져온 것일까? 이름과 이메일, 그리고 LDAP의 누구인지 가리키는 연결이다. Keycloak의 DB에 줄이 하나 있어야 거기에 역할과 그룹을 달고 세션을 이어 붙일 수 있다. OTP도 이 줄에 달린다. 소라가 LDAP에서 온 사람인데도 OTP를 등록할 수 있었고, 그 키는 Keycloak의 DB에 저장됐다. [16장](/study/keycloak/16-mfa-passkey)에서 정한 두 번째 확인이 회사 계정에도 그대로 통한다는 뜻이다.

이 스위치를 끄면 DB에 아무것도 남기지 않고 그때그때 읽기만 한다. 비밀번호를 LDAP에서 확인하는 것은 똑같고, 나머지는 많이 달라진다.

| 견줄 것 | 가져오기를 켰을 때 | 껐을 때 |
|---|---|---|
| 역할 주기 | 된다 | 400으로 막힌다 |
| Keycloak에서 계정 끄기 | 된다 | 400으로 막힌다 |
| 토큰의 `sub` | UUID | `f:`로 시작하는 긴 값 |

급할 때 계정을 끌 수 없다는 것이 특히 아쉽다. 새싹농장은 켠 채로 쓴다.

### 비밀번호를 Keycloak에서 바꾸면

소라가 계정 콘솔에서 비밀번호를 바꾸려고 하면 어떻게 될까? 답은 `Edit mode`에 달렸다.

| `Edit mode` | Keycloak에서 바꾼 비밀번호 |
|---|---|
| `READ_ONLY` | 바꾸지 못하게 막는다 |
| `UNSYNCED` | Keycloak에만 저장된다 |
| `WRITABLE` | 회사 LDAP에 쓴다 |

가운데의 `UNSYNCED`는 두 곳의 비밀번호를 갈라놓는다. 소라의 비밀번호를 Keycloak에서 바꾸자 그 뒤로는 회사 비밀번호가 통하지 않았다. 회사에서 비밀번호를 바꿔도 새싹농장에서는 옛것이 통한다는 뜻이기도 하다. 처음에 없애려던 두 벌의 비밀번호가 다시 생긴다.

`WRITABLE`은 Keycloak이 회사 명부를 고치게 한다. 편리해 보이지만 비밀번호만 고치는 것이 아니다. 실습에서 만난 세 가지는 이렇다.

- Keycloak에서 사용자를 지우자 LDAP의 계정까지 지워졌다.
- `Sync Registrations`를 켜 두었더니 Keycloak에 새로 만든 사용자가 LDAP에도 생겼다. 농장주가 회원으로 가입하면 회사 직원 명부에 이름이 올라가는 셈이다.
- OpenLDAP에는 바꾼 비밀번호가 해시 없이 글자 그대로 저장됐다. `Enable the LDAPv3 password modify extended operation`을 켜야 LDAP이 해시해서 넣었다.

직원의 비밀번호는 회사에서 바꾸면 되므로 새싹농장은 `READ_ONLY`로 둔다. `Sync Registrations`는 `WRITABLE`에서만 움직이지만, 나중에 누가 모드를 바꾸는 날을 생각해 함께 꺼 둔다.

## 4. 이름과 그룹 옮겨 오기

소라의 사용자 상세 화면을 열어 보니 `First name`이 "소라 박", `Last name`이 "박"이었다. 이름 칸에 성까지 들어와 있다. LDAP의 칸과 Keycloak의 칸을 짝짓는 것은 매퍼의 일이다. 9장의 매퍼가 사용자를 토큰에 옮겨 적었다면, 여기의 매퍼는 LDAP을 사용자에 옮겨 적는다.

연동을 만들 때 기본 매퍼가 함께 생긴다. 그 가운데 `first name`이 성까지 붙은 `cn`을 읽고 있었다. 연동의 `Mappers` 탭에서 `first name`을 열어 `LDAP Attribute`를 `givenName`으로 고치고 다시 동기화하자 "소라"만 들어왔다. 연동을 만든 다음에는 두세 사람을 열어 칸마다 맞는 값이 들어왔는지 눈으로 본다.

### 누가 운영 담당인지는 회사가 정한다

[8장](/study/keycloak/08-roles-groups)에서 역할은 그룹에 붙이고 사람은 그룹에 넣기로 했다. `/staff/support` 그룹에 `operator` 역할이 붙어 있으니, 운영 담당이 바뀔 때마다 누군가 Keycloak에서 사람을 넣고 빼야 한다. 그런데 회사 LDAP에도 `support`라는 그룹이 있고, 인사 담당이 이미 거기서 사람을 넣고 뺀다. 둘을 이으면 같은 일을 두 번 하지 않아도 된다.

`Mappers` 탭에서 `Add mapper`를 누르고 `group-ldap-mapper`를 고른 다음 다섯 칸을 채운다.

| 콘솔의 칸 | 값 |
|---|---|
| `LDAP Groups DN` | `ou=groups,dc=saessak,dc=example` |
| `Group Object Classes` | `groupOfNames` |
| `Membership LDAP Attribute` | `member` |
| `Groups Path` | `/staff` |
| `Mode` | `READ_ONLY` |

`Groups Path`를 `/staff`로 적었으므로 LDAP의 `support`는 `/staff/support`와 짝이 된다. 동기화한 다음 소라로 로그인하니 토큰에 `operator`가 들어 있었다. 소라에게 직접 준 역할은 하나도 없다. 누가 운영 담당인지는 회사가 정하고, 운영 담당이 무엇을 할 수 있는지는 Keycloak이 정하는 모양이 됐다. 새 운영 담당이 오면 인사 담당이 LDAP의 그룹에 넣는 것으로 끝난다.

::: details 두 매퍼를 kcadm.sh로 고치고 만들기
`$LDAP`은 2절에서 만든 연동의 ID다.

```bash
FN=$(kc get components -r saessak -q parent=$LDAP -q name='first name' \
  --fields id --format csv --noquotes)
kc update components/$FN -r saessak -s 'config."ldap.attribute"=["givenName"]'

kc create components -r saessak -s name='회사 그룹' -s providerId=group-ldap-mapper \
  -s providerType=org.keycloak.storage.ldap.mappers.LDAPStorageMapper -s parentId=$LDAP \
  -s 'config."groups.dn"=["ou=groups,dc=saessak,dc=example"]' \
  -s 'config."group.name.ldap.attribute"=["cn"]' \
  -s 'config."group.object.classes"=["groupOfNames"]' \
  -s 'config."membership.ldap.attribute"=["member"]' \
  -s 'config."membership.attribute.type"=["DN"]' \
  -s 'config."membership.user.ldap.attribute"=["uid"]' \
  -s 'config."user.roles.retrieve.strategy"=["LOAD_GROUPS_BY_MEMBER_ATTRIBUTE"]' \
  -s 'config."groups.path"=["/staff"]' -s 'config.mode=["READ_ONLY"]'
kc create user-storage/$LDAP/sync -r saessak -q action=triggerFullSync -o
```
:::

## 5. 동기화와 그만둔 사람

이제 처음의 물음으로 돌아간다. 직원 `staff01`이 그만둔 날, 인사 담당이 LDAP에서 계정을 지웠다. 이때 `staff01`은 아침에 새싹농장에 로그인해 둔 채였다.

새로 로그인하려는 것은 바로 막혔다. 물어볼 LDAP에 그 사람이 없으니 당연하다. 문제는 열려 있던 쪽이다. 토큰은 그대로 갱신됐고, 같은 브라우저로 다른 앱을 열어도 로그인 화면이 나오지 않았다. 그래서 `Sync all users`를 눌러 보았다.

```text
0 imported users, 2 updated users
```

지운 사람이 있다는 말은 어디에도 없고, `Users`에서 찾아보니 `staff01`은 여전히 켜져 있었다. 동기화는 LDAP에 있는 사람을 하나씩 읽어 Keycloak에 옮기는 일이다. 읽을 것이 없는 사람은 만나지 않으므로 사라진 줄도 모른다.

### 캐시가 끝나야 안다

그러면 언제 알게 될까? Keycloak은 한 번 읽은 사용자를 메모리에 사본으로 두고 쓰는데, 이것이 사용자 캐시다. 비밀번호를 확인할 때가 아니면 사본이 있는 동안은 LDAP에 다시 묻지 않는다. 사본이 없어진 뒤에 `staff01`의 토큰을 갱신하려 하자 그제야 LDAP에 물었고, 없는 사람인 것을 알고는 Keycloak의 사용자까지 지웠다. 갱신은 `Session not active`로 거절됐다. 연동 설정의 `Remove invalid users during searches`가 하는 일이다.

그런데 사본이 언제 없어지는지는 처음 설정으로는 정해져 있지 않다. 캐시가 가득 차서 밀려나거나, 누가 그 사용자를 고치거나, 서버를 다시 시작해야 없어진다. 그 전까지 `staff01`은 세션의 최대 시간인 10시간을 꽉 채워 쓸 수 있다. 그래서 두 곳을 고친다.

- `Cache policy`를 `MAX_LIFESPAN`으로, `Max lifespan`을 900000으로 둔다. 사본을 15분만 쓰고 다시 묻는다. 이 칸의 단위는 밀리초다.
- `Periodic changed users sync`를 켜고 `Changed users sync period`를 900으로 둔다. 새로 들어온 사람과 바뀐 정보를 15분마다 가져온다. 이 칸의 단위는 초다.

![처음 설정에서 가져오기와 Sync Registrations는 켜져 있고 주기적인 동기화 둘은 꺼져 있는 화면](/images/study-keycloak/17-ldap-sync-light.png)
![처음 설정에서 가져오기와 Sync Registrations는 켜져 있고 주기적인 동기화 둘은 꺼져 있는 화면](/images/study-keycloak/17-ldap-sync-dark.png)

화면은 처음 설정 그대로의 모습이라 주기적인 동기화가 모두 꺼져 있다. 이 가운데 `Periodic full sync`는 켜지 않아도 된다. 전부 다시 읽는 일이라 사람이 많으면 무겁고, 앞에서 보았듯이 사라진 사람을 찾아 주지도 않는다.

이렇게 고치면 `staff01`이 버틸 수 있는 시간을 셈할 수 있다.

![LDAP에서 지운 사람의 새 로그인은 바로, 세션과 갱신은 15분 뒤, 이미 나간 토큰은 20분 뒤 막히는 시간표](/images/study-keycloak/17-leaver-light.png)
![LDAP에서 지운 사람의 새 로그인은 바로, 세션과 갱신은 15분 뒤, 이미 나간 토큰은 20분 뒤 막히는 시간표](/images/study-keycloak/17-leaver-dark.png)

캐시가 끝나기 직전에 갱신했다면 그때 받은 액세스 토큰이 5분 더 통한다. [10장](/study/keycloak/10-sessions-tokens)에서 본 대로, API가 토큰을 스스로 확인하면 이미 나간 토큰은 거둬들일 수 없기 때문이다. 그래서 길어야 20분이다. 캐시의 수명을 8초로 줄이고 2초마다 갱신해 보니 정말 8초를 넘긴 순간에 끊겼다. 자주 쓴다고 사본의 수명이 늘지는 않는다.

### 무엇을 했느냐에 따라 다르다

인사 담당이 언제나 계정을 지우는 것은 아니다. 끄기도 하고, 급한 대로 비밀번호만 바꾸기도 한다. 캐시와 동기화를 몇 초로 줄여 하나씩 해 보고, 결과의 시간은 위에서 정한 15분으로 바꿔 적었다.

| 그만둔 날 한 일 | 새 로그인 | 열린 세션과 갱신 |
|---|---|---|
| LDAP에서 지움 | 바로 막힌다 | 15분 안에 막힌다 |
| AD에서 계정을 끔 | 바로 막힌다 | 15분 안에 막힌다 |
| LDAP에서 비밀번호만 바꿈 | 바로 막힌다 | 막히지 않는다 |
| Keycloak에서 끔 | 바로 막힌다 | 바로 막힌다 |

둘째 줄은 AD를 이을 때 함께 생기는 `MSAD account controls` 매퍼 덕분이다. AD에서 꺼진 계정을 주기적인 동기화가 가져와 Keycloak에서도 끈다. 실습에서는 OpenLDAP에 AD의 꺼짐 표시를 흉내 내어 확인했으므로, 실제 AD를 이었다면 시험 계정으로 한 번 해 본다(확인 필요).

셋째 줄이 함정이다. 비밀번호는 로그인할 때만 확인하므로, 이미 들어와 있는 사람에게는 아무 영향이 없다. LDAP에서 계정을 잠그는 것도 로그인만 막는 일이라 같을 것이다(추론). 비밀번호만 바꿔 놓고 막았다고 여기면 그 사람은 10시간을 더 머무를 수 있다.

그러니 그만두는 날의 순서에는 넷째 줄을 넣는다. LDAP에서 지우거나 끄고, 급하면 `Users`에서 그 사람을 열어 오른쪽 위의 스위치로 끈다. 그 자리에서 갱신이 끊기고, 다른 앱을 열려고 하면 로그인 화면이 나온다. 이어서 `Sessions` 탭의 `Logout all sessions`까지 누른다. 10장 6절에서 본 대로 끄기만 하면 세션 기록이 남아 있다가, 계정을 다시 켜는 날 옛 토큰이 되살아난다.

회사에는 남고 운영 담당에서만 빠진 사람도 캐시를 기다린다. LDAP의 `support`에서 소라를 빼고 `Sync changed users`를 눌러 보니 바뀐 사람이 없다고 나왔고, 새로 받은 토큰에도 `operator`가 그대로 있었다. 바뀐 것은 그룹이지 소라가 아니기 때문이다. 캐시가 끝난 다음에야 역할이 사라졌다.

### LDAP이 멈추면

물어봐야 아는 방식에는 대가가 하나 더 있다. 물어볼 곳이 멈추면 함께 멈춘다. 실습에서 LDAP을 끄고 로그인해 보니 민지는 평소처럼 들어왔고, 소라는 비밀번호를 넣은 다음 400 오류 화면에서 멈췄다. 새싹농장에 처음 들어오는 직원은 오류 화면조차 보지 못한다. 맞는 비밀번호를 넣어도 틀렸을 때와 똑같은 문구가 나온다. `Sync all users`도 오류 없이 0명으로 끝나므로, LDAP이 멈춘 것을 사용자의 말이나 콘솔만으로는 알아채기 어렵다. 이런 전화가 몰리면 서버 로그에서 `LDAPStorageProvider is unavailable`을 찾는다.

이미 로그인해 있던 소라는 처음에는 괜찮았다. 캐시에 사본이 있어서 갱신도 됐다. 그런데 캐시가 끝나자 갱신이 `User disabled`로 거절됐다. 15분으로 줄인 캐시가 여기서는 불리하게 돌아간다. 회사 LDAP이 15분 넘게 멈추면 들어와 있던 직원까지 하나둘 멈춰 선다. LDAP을 다시 켜자 같은 세션으로 갱신이 이어졌지만, 그사이 갱신에 실패한 앱은 이미 로그아웃시켰을 것이다.

그래서 회사 LDAP이 두 대라면 `Connection URL`에 둘을 빈칸으로 나눠 적는다. 앞의 것이 답하지 않으면 [다음 것에 묻는다](https://www.keycloak.org/docs/latest/server_admin/index.html#connecting-to-multiple-ldap-servers-for-failover). 쉼표를 함께 적으면 앞의 주소가 말없이 버려지기도 하므로 빈칸만 쓴다. 그리고 Keycloak을 고칠 관리자 계정만은 LDAP에 기대지 않고 `master` Realm에 따로 둔다([4장](/study/keycloak/04-realm-organizations)).

## 6. Kerberos: 회사 컴퓨터에서 바로 들어오기

소라는 아침마다 사무실 컴퓨터를 켜며 회사 비밀번호를 넣는다. 그런데 새싹농장을 열면 같은 비밀번호를 또 묻는다. 이미 회사가 확인한 사람이라는 것을 컴퓨터가 대신 보여 줄 수 없을까?

AD를 쓰는 회사라면 그런 장치가 이미 돌고 있다. 컴퓨터에 로그인할 때 AD가 표(ticket)를 하나 내주고, 다른 서버에 들어갈 때는 비밀번호 대신 이 표로 받은 증명을 보인다. 이 방식을 **Kerberos**라고 한다. Keycloak이 증명을 받아 주게 하면, 소라는 새싹농장을 여는 것만으로 로그인된다.

LDAP 연동에서 `Allow Kerberos authentication`을 켜고 세 칸을 채운다. `Kerberos realm`에는 `SAESSAK.EXAMPLE`처럼 AD의 도메인을 적는다. Keycloak의 Realm과 이름만 같을 뿐 다른 것이다. `Server principal`은 표에 적힐 Keycloak의 이름으로 `HTTP/auth.saessak.example@SAESSAK.EXAMPLE` 꼴이고, `Key tab`은 AD 관리자가 이 이름으로 만들어 준 키 파일의 자리다. Keycloak이 도는 서버의 `/etc/krb5.conf`에도 이 도메인을 [적어 둔다](https://www.keycloak.org/docs/latest/server_admin/index.html#_server_setup).

스위치를 켜자 인증 흐름도 함께 바뀌었다. `browser`와 14장에서 복사한 `farm-browser`의 `Kerberos` 단계가 `Disabled`에서 `Alternative`로 바뀌어 있었다. 16장의 `farm-stepup`처럼 직접 짠 흐름에는 이 단계가 없으므로 따로 넣는다. 그다음 로그인 화면을 열면 Keycloak은 먼저 증명을 보여 달라고 청한다.

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Negotiate
```

표가 있는 브라우저는 창을 띄우지 않고 바로 답한다. 표가 없는 브라우저에는 곧 평소의 로그인 화면이 나온다. 집에서 일하는 소라나 밭에 있는 민지는 달라진 것을 느끼지 못한다.

켰는데도 비밀번호를 묻는다면 세 곳을 본다. 브라우저는 아무 서버에나 증명을 내주지 않으므로 회사 컴퓨터의 Chrome 정책 [`AuthServerAllowlist`](https://chromeenterprise.google/policies/auth-server-allowlist/)에 `auth.saessak.example`이 있어야 한다. Firefox에서는 `network.negotiate-auth.trusted-uris`에 적는다. 시계가 [5분 넘게](https://web.mit.edu/kerberos/krb5-latest/doc/admin/conf_files/krb5_conf.html) 어긋나도 표가 통하지 않는다. 마지막으로 키 파일에 적힌 이름이 접속한 주소와 같은지 본다. 이 절에서 직접 확인한 것은 Keycloak이 증명을 청하고 로그인 화면으로 넘어가는 데까지다. 실제 AD의 표로 들어오는 것은 해 보지 못했으므로 도입할 때 시험해 본다(확인 필요).

## 7. SCIM: 인사 시스템이 알려 준다

LDAP에서는 물어볼 때까지 몰랐다. 그렇다면 그만두는 순간 누가 먼저 알려 주면 어떨까? 그 순간을 아는 것은 인사 시스템이다. 계정을 만들고 고치고 끄라는 요청을 어떤 모양으로 보낼지 정한 규격이 **SCIM**(System for Cross-domain Identity Management)이고, [RFC 7644](https://www.rfc-editor.org/rfc/rfc7644.html)에 적혀 있다. Keycloak은 26.8부터 이 요청을 받는 쪽을 [정식으로 지원](https://www.keycloak.org/docs/latest/server_admin/index.html#_managing_scim)한다.

받는 문은 처음에 닫혀 있다. 여는 순서는 이렇다.

1. `Realm settings`의 `General` 탭에서 `SCIM API`를 켠다. 문의 주소는 `http://localhost:8180/realms/saessak/scim/v2`다.
2. 인사 시스템이 쓸 클라이언트 `hr-system`을 만들고 6장처럼 서비스 계정을 켠다.
3. `Client scopes` 탭의 `hr-system-dedicated`에 `Audience` 매퍼를 더하고, `Included Custom Audience`에 1번의 주소를 적는다.
4. `Service account roles` 탭에서 `realm-management`의 `manage-users`를 준다. 8장처럼 `Full scope allowed`를 껐다면 전용 스코프의 `Scope` 탭에도 같은 역할을 더한다.

하나라도 빠지면 막히는데, 어디가 빠졌는지는 사용자 목록을 달라는 요청의 응답으로 알 수 있다.

| 어디까지 했나 | 돌아온 응답 |
|---|---|
| 하나도 하지 않음 | 404 |
| 2번까지 | 401 `Invalid token audience` |
| 3번까지 | 403 |
| 4번까지 | 200 |

이제 인사 시스템이 새 직원을 넣는다. 응답은 볼 것만 남겼다.

```http
POST /realms/saessak/scim/v2/Users HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/scim+json

{
  "schemas": ["urn:ietf:params:scim:schemas:core:2.0:User"],
  "userName": "staff03",
  "name": {"givenName": "셋", "familyName": "직원"},
  "emails": [{"value": "staff03@saessak.example"}],
  "active": true
}

HTTP/1.1 201 Created
Content-Type: application/scim+json;charset=UTF-8

{
  "id": "06471030-ae6f-4774-95fd-faa01ebdbdfe",
  "userName": "staff03",
  "active": true
}
```

인사 시스템은 돌아온 `id`를 적어 두었다가 이 사람을 가리킬 때 쓴다. 보낼 때 `active`를 빠뜨리지 않는다. 빼고 보내 보니 201이 왔는데 꺼진 사용자가 만들어졌다.

만들어진 사용자에게는 비밀번호가 없다. 요청에 `password`를 적어 보내 보니 201은 왔지만 그 비밀번호로는 들어갈 수 없었다. Keycloak은 SCIM으로 비밀번호를 [받지 않는다](https://www.keycloak.org/docs/latest/server_admin/index.html#_accessing_scim_service_provider_config_). 그래서 1절의 표에 적은 대로 어떻게 로그인할지를 따로 정한다. 회사의 로그인 서버가 있으면 계정 중개로 잇고, 없으면 7장의 메일로 비밀번호를 정하게 한다.

### 그만두는 순간 끊긴다

`staff03`이 로그인해서 토큰을 받아 둔 채로 그만뒀다. 인사 시스템은 `active`를 `false`로 바꾸라고 보낸다.

```http
PATCH /realms/saessak/scim/v2/Users/06471030-ae6f-4774-95fd-faa01ebdbdfe HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/scim+json

{
  "schemas": ["urn:ietf:params:scim:api:messages:2.0:PatchOp"],
  "Operations": [{"op": "replace", "path": "active", "value": false}]
}

HTTP/1.1 200 OK
```

이 요청이 끝나자마자 `staff03`의 갱신은 400 `User disabled`로 거절됐고, 열어 둔 브라우저는 로그인 화면으로 돌아갔다. 5절의 넷째 줄, 곧 Keycloak에서 계정을 끈 것과 같은 일이 일어난 것이다. 캐시를 기다릴 필요도 없다. 남는 것은 이미 나간 액세스 토큰의 5분뿐이다. 마이크로소프트의 Entra ID도 계정을 끌 때 [이런 요청](https://learn.microsoft.com/en-us/entra/identity/app-provisioning/use-scim-to-provision-users-and-groups)을 보낸다고 적고 있다. 실제로 이어 보지는 못했다(확인 필요).

### 고객사에 문을 열어 줄 때

`manage-users`는 Realm의 모든 사용자를 만들고 끌 수 있는 역할이다. 우리 회사의 인사 시스템이라면 괜찮다. 그런데 초록영농조합에도 이 문을 열어 달라고 하면 어떨까? 같은 역할을 주면 조합이 민지의 계정까지 끌 수 있다.

8장 6절에서 소라의 권한을 좁힌 방법을 여기에도 쓴다. 조합의 클라이언트에 `manage-users` 대신 조합 그룹의 구성원만 다루는 권한을 주고 요청을 보내 보았다.

| 조합의 클라이언트가 한 일 | 응답 |
|---|---:|
| 자기 그룹의 사람을 끔 | 200 |
| 민지를 끔 | 403 |
| 새 사람을 만듦 | 403 |

끄는 일은 자기 사람에게만 통하고, 만드는 일은 막혔다. 만들 때 그룹을 적어 보내도 마찬가지였다. 그래서 고객사와는 일을 나눈다. 계정은 조합의 직원이 처음 로그인할 때 저절로 생기게 하고, 그만두면 조합이 SCIM으로 끈다.

18장에서 조합의 로그인 서버를 이은 다음 `Hardcoded Group` 매퍼를 하나 더하면, 처음 로그인한 직원이 조합 그룹에 바로 들어간다. 매퍼의 `Sync mode override`는 `Force`로 바꾼다. 그러지 않으면 계정을 새로 만들 때만 돌아서, 전부터 새싹농장의 회원이던 직원은 조합 계정을 이어도 그룹에 들지 않는다. 이렇게 두고 처음부터 끝까지 해 보았다. 조합의 클라이언트에게는 자기 직원만 보였고, 그 사람을 끄자 쓰던 토큰의 갱신이 곧바로 거절됐다. 계정 중개만 쓰면 조합이 계정을 끈 뒤에도 이미 열린 세션이 남는데, 그 틈이 이렇게 메워진다.

조합에 준 권한은 같은 Realm에 모든 사용자(`All Users`)에게 건 세분화된 권한이 없어야 통한다. 8장 6절에서 소라에게 그렇게 걸어 두었다면 위 표의 첫 줄까지 403이 된다. 까닭과 고치는 법은 [31장](/study/keycloak/31-capstone) 1절에 있다.

::: warning 실험이 끝났으면 되돌린다
다음 장은 새로 만든 Realm에서 시작한다. `python3 realm.py saessak`으로 다시 만들고, LDAP 서버는 `docker rm -f ldap`으로 지운다.
:::

::: tip 핵심 정리
- LDAP은 Keycloak이 물어보러 가고, SCIM은 바깥이 Keycloak에 알려 주고, 계정 중개는 로그인을 통째로 맡긴다.
- LDAP에서 가져오는 것은 이름과 연결이지 비밀번호가 아니다. 비밀번호는 로그인할 때마다 LDAP이 확인한다.
- `Edit mode`는 `READ_ONLY`로 둔다. `WRITABLE`에서는 Keycloak에서 사용자를 지우면 회사 명부에서도 지워진다.
- 누가 어느 그룹인지는 LDAP에서, 그룹이 무엇을 할 수 있는지는 Keycloak에서 정한다.
- 동기화는 사라진 사람을 찾아 주지 않는다. 캐시를 15분으로 두면 지운 사람은 길어야 20분을 버틴다. 급하면 Keycloak에서 끈다.
- SCIM으로 끄면 바로 끊긴다. 고객사에는 자기 사람을 끄는 권한만 준다.
:::

::: details 확인 문제
1. LDAP을 이은 다음 날, 맞는 회사 비밀번호를 넣어도 못 들어온다는 직원이 둘 있다. 한 사람은 `Users`에 있고 다른 한 사람은 없다. 각각 무엇을 의심하겠는가?
2. 보안 담당이 묻는다. "퇴사자를 LDAP에서 지우면 한 시간 안에 모든 접근이 끊깁니까?" 처음 설정 그대로일 때와 권장 설정일 때의 답은 어떻게 다른가?
3. 직원들이 새싹농장에서도 비밀번호를 바꾸고 싶다고 해서 누군가 `Edit mode`를 `WRITABLE`로 바꿨다. 며칠 뒤 오래 쓰지 않은 Keycloak 사용자를 정리하는 스크립트를 돌리려고 한다. 무슨 일이 생기는가?

**답 가이드**
1. `Users`에 있는 사람은 상세 화면의 `Federation link`를 본다. 비어 있으면 이름이 같은 로컬 계정이 자리를 차지한 것이라 옛 비밀번호만 통한다. 앱의 기록을 옮길 방법을 정한 다음 로컬 계정을 지우고 다시 동기화한다. 없는 사람은 찾는 범위를 의심한다. 그 사람의 DN이 `Users DN` 바로 아래가 아니면 `Search scope`를 `Subtree`로 바꾼다.
2. 처음 설정으로는 그렇다고 답할 수 없다. 새 로그인은 바로 막히지만, 캐시가 언제 끝날지 정해져 있지 않아 열린 세션이 길게는 10시간을 간다. 캐시를 15분으로 두면 세션은 15분, 이미 나간 액세스 토큰까지 세어도 20분이면 끊긴다. 비밀번호만 바꾼 경우는 권장 설정으로도 끊기지 않는다는 것을 함께 알린다.
3. LDAP에서 온 사용자를 지우면 회사 명부의 계정까지 지워진다. 메일과 사내 무선망도 함께 끊긴다. 스크립트를 멈추고 `READ_ONLY`로 되돌린다. 비밀번호를 바꾸는 일은 회사의 절차로 보낸다.
:::

## 다음 챕터

[18장](/study/keycloak/18-identity-brokering)에서는 비밀번호를 우리 화면에서 받지 않는 세 번째 길을 간다. 구글과 카카오, 그리고 초록영농조합의 로그인 서버를 Keycloak 뒤에 잇는다.
