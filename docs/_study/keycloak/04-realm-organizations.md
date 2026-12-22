---
title: "Realm과 Organizations"
description: "Realm을 언제 하나로 두고 언제 나누는지, 도메인이 다른 앱에서 어떻게 한 번 로그인이 이어지는지, 고객사가 여럿일 때 Organizations를 어떻게 쓰는지 정한다."
date: 2026-12-22
tags: [Keycloak, Realm, SSO, Organizations]
prev: /study/keycloak/03-core-concepts
next: /study/keycloak/05-clients
---

# Realm과 Organizations

::: info 학습 목표
- 새 앱이나 고객사가 생겼을 때 Realm을 나눌지 하나로 둘지 까닭을 들어 고를 수 있다.
- 임시 관리자를 진짜 관리자로 바꾸는 순서를 설명할 수 있다.
- 도메인이 다른 두 앱에서 한 번 로그인이 이어지는 과정을 설명하고, 로그인 화면이 다시 나온 까닭을 찾을 수 있다.
- 조직을 만들고 구성원을 넣어 토큰의 `organization`까지 확인할 수 있다.
:::

::: tip 시작하기 전에
[3장](/study/keycloak/03-core-concepts)에서 Realm과 세션, 클라이언트 스코프를 먼저 읽는다.
:::

새싹농장이 커지면서 운영 담당인 소라에게 일이 셋 한꺼번에 들어왔다. 개발팀은 수확일지처럼 도메인이 다른 앱에도 한 번 로그인으로 들어가게 해 달라고 한다. 초록영농조합은 조합원을 통째로 새싹농장에 들이고 싶어 한다. 게다가 Keycloak을 소라가 맡기로 하면서 자기가 쓸 관리자 계정도 필요해졌다.

세 일은 모두 같은 물음에 닿는다. Realm을 하나 더 만들어야 할까? Realm은 한 번 나누면 사용자와 세션까지 갈라져서 도로 합치기가 어렵다. 그러니 나누기 전에, Realm이 무엇을 나눠 주고 무엇은 나눠 주지 않는지부터 확인한다.

## 1. Realm이 나누는 것과 나누지 않는 것

3장에서는 Realm을 건물의 층에 빗댔다. 층마다 출입 명부와 출입증과 열쇠가 따로라는 이야기였다. 얼마나 따로인지 보려고, 실습 환경에 `saessak`과 똑같이 생긴 Realm을 하나 더 만들었다.

```bash
python3 realm.py saessak-2
```

두 Realm에는 이름도 이메일도 같은 `minji`가 있고, `farm-web`이라는 앱도 양쪽에 있다. 민지가 `saessak`에 로그인해서 받은 토큰으로 사용자 정보를 물었더니 `saessak`은 200으로 답했다. 같은 토큰을 `saessak-2`에 내밀자 이렇게 답했다.

```http
GET /realms/saessak-2/protocol/openid-connect/userinfo HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOiJSUzI1NiIs…

HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer realm="saessak-2", error="invalid_token",
  error_description="Token verification failed"
```

토큰에 적힌 발급자(`iss`)는 `saessak`이고 서명도 `saessak`의 키로 했다. `saessak-2`가 보기에는 발급자도 키도 남의 것이라 거절한다.

로그인도 이어지지 않는다. `saessak`에 로그인한 브라우저로 `saessak-2`의 `farm-web`을 열면 로그인 화면이 다시 나온다. 로그인했다는 쿠키는 `Path=/realms/saessak/`로 심겨 있어서, 브라우저가 다른 Realm의 주소로 갈 때는 이 쿠키를 보내지 않는다.

여기까지는 층이 다른 두 회사 같다. 그런데 DB에 들어가(`docker compose exec db psql -U keycloak keycloak`) 민지를 찾아보면 둘이 한 테이블에 나란히 들어 있다.

```sql
select r.name as realm, u.username, u.email
from user_entity u join realm r on r.id = u.realm_id
where u.username = 'minji';
```

```text
   realm   | username |         email
-----------+----------+-----------------------
 saessak   | minji    | minji@saessak.example
 saessak-2 | minji    | minji@saessak.example
```

Realm은 서버 안에 구역을 나눌 뿐, 서버나 DB를 나누지는 않는다. 나누면 따로가 되는 것과 그대로 하나인 것을 견주면 다음과 같다.

| 무엇 | Realm을 나누면 | 그래서 생기는 일 |
|---|---|---|
| 사용자, 그룹, 역할 | 따로 | 같은 사람도 계정이 둘이 된다 |
| 세션과 로그인 쿠키 | 따로 | 양쪽에 따로 로그인한다 |
| 서명 키와 발급자(`iss`) | 따로 | 토큰이 서로 통하지 않는다 |
| 로그인 화면과 규칙 | 따로 | 저마다 다르게 정한다 |
| DB | 하나 | 모든 사용자가 같은 테이블에 있다 |
| CPU와 메모리 | 하나 | 한쪽이 붐비면 모두 느려진다 |
| Keycloak의 판과 확장 | 하나 | 업그레이드도 함께 한다 |

오해는 주로 아래 세 줄에서 생긴다. "유럽 고객의 개인정보는 유럽에 두어야 한다"는 요구를 받고 유럽용 Realm을 만들어도, 그 사용자는 지금 쓰는 DB에 그대로 저장된다. 데이터를 둘 나라를 나누려면 Keycloak과 DB를 그 나라에 따로 세워야 한다. 운영 서버에 시험용 Realm을 두는 것도 비슷하다. 새 판의 Keycloak을 먼저 시험해 볼 수도 없고, 시험하다 서버를 붐비게 하면 운영까지 함께 느려진다.

## 2. master Realm

셋 가운데 소라의 관리자 계정부터 풀어 보자. Keycloak을 처음 띄우면 `master`라는 Realm이 이미 있고, 실습에서 관리 콘솔에 들어갈 때 쓴 `admin`이 여기에 들어 있다. 그런데 이 계정으로 들어오면 화면 맨 위에 노란 띠가 뜬다.

![관리 콘솔 위쪽에 임시 관리자로 들어왔다는 노란 띠가 있고, 사용자 목록의 admin 옆에 경고 표시가 붙은 화면](/images/study-keycloak/04-temp-admin-light.png)
![관리 콘솔 위쪽에 임시 관리자로 들어왔다는 노란 띠가 있고, 사용자 목록의 admin 옆에 경고 표시가 붙은 화면](/images/study-keycloak/04-temp-admin-dark.png)

지금 쓰는 계정은 임시 관리자이니 진짜 관리자를 만들고 이것은 지우라는 말이다. `admin`은 서버를 처음 띄울 때 환경 변수에 적은 이름과 비밀번호로 만든 계정이다. 비밀번호가 배포 설정에 글자로 남아 있고, 여러 사람이 함께 쓰기 쉽다. 누가 설정을 지웠는지 나중에 찾아봐도 기록에는 모두 `admin`이라고만 나온다.

그래서 서버를 세운 날 사람마다 자기 계정을 만들고 `admin`을 지운다. 순서는 다음과 같다. 실습 환경에서는 4번까지만 따라 하고 `admin`을 남겨 둔다. `realm.py`와 뒤 장의 명령이 모두 `admin`으로 로그인하기 때문이다.

1. `Manage realms`에서 `master`를 고르고, `Users`의 `Add user`로 `sora`를 만든다.
2. `Credentials` 탭의 `Set password`로 비밀번호를 정한다.
3. `Role mapping` 탭에서 `Assign role`, `Realm roles`를 차례로 누르고 `admin` 역할을 준다.
4. 로그아웃한 다음 `sora`로 들어온다. 띠가 사라졌는지, `saessak`이 보이는지 확인한다.
5. 서비스에 쓸 서버라면 `master`의 `Users`에서 임시 계정 `admin`을 지운다.

넷째와 다섯째를 바꾸면 안 된다. 역할을 빠뜨린 채 `admin`부터 지우면 관리 콘솔에 들어올 수 있는 사람이 아무도 남지 않는다. 그렇게 되면 서버를 모두 멈추고 `kc.sh bootstrap-admin user`로 임시 관리자를 다시 만들어야 한다([문서](https://www.keycloak.org/server/bootstrap-admin-recovery)). 순서를 지켰다면 지운 계정이 되살아날 걱정은 없다. 환경 변수에 적은 관리자는 `master`가 아직 없는 맨 처음에만 만들어진다.

::: details 명령으로 하기
`kcadm.sh`는 Keycloak에 들어 있는 관리 명령이다. 컨테이너 안에서 돌리므로 주소가 8180이 아니라 8080이다. 역할을 받을 사용자는 `--uusername`으로 적는데, 앞의 `u`가 둘인 것이 맞다.

```bash
docker compose exec keycloak bash
cd /opt/keycloak/bin
./kcadm.sh config credentials --server http://localhost:8080 --realm master --user admin
./kcadm.sh create users -r master -s username=sora -s enabled=true
./kcadm.sh set-password -r master --username sora --new-password '긴 비밀번호'
./kcadm.sh add-roles -r master --uusername sora --rolename admin
```
:::

### 서비스의 사용자를 두지 않는 까닭

관리자가 `master`에 있으니 농장주와 작업자도 여기에 넣으면 편할 것 같다. 그러나 `master`의 역할은 다른 Realm까지 닿는다. Realm을 만들 때마다 `master`에는 `saessak-realm`처럼 그 Realm을 다루는 역할 묶음이 하나씩 생기고, `admin` 역할은 이것을 모두 품는다. 농장주를 여기에 두면 역할 하나를 잘못 준 실수가 그 사람의 화면에서 끝나지 않고 서버 전체에 닿는다.

밖으로 난 문을 닫지 못한다는 문제도 있다. 운영에서는 `/admin/`과 `/realms/master/`로 시작하는 주소를 회사 안에서만 열리게 해 두라고 [공식 문서](https://www.keycloak.org/server/reverseproxy)가 권한다. 로그인 화면이 바로 `/realms/master/` 아래에 있으므로, 서비스의 사용자가 `master`에 있으면 이 주소를 밖에 열어 둘 수밖에 없다.

### 한 Realm만 맡는 관리자

소라가 날마다 볼 것은 `saessak`뿐이다. 서버 전체를 다루는 계정으로 매일 들어올 까닭이 없다. 이럴 때는 `saessak` 안에 있는 사용자에게 `realm-admin` 역할을 준다. 방금 만든 `sora`는 `master`에 있고, `saessak`에는 `realm.py`가 만든 `sora`가 따로 있다. `saessak`의 `sora`를 `Users`에서 열어 `Role mapping` 탭의 `Assign role`, `Client roles`를 차례로 누르고 `realm-admin`을 고른다. Realm마다 미리 만들어져 있는 `realm-management`에 든 역할인데, 이 클라이언트는 로그인하는 앱이 아니라 관리 역할을 담아 두는 그릇이다.

이제 소라는 `http://localhost:8180/admin/saessak/console/`로 들어와 이 Realm만 관리한다. 이 계정으로 Admin API를 불러 보니 경계가 분명했다.

| `sora`의 요청 | 응답 |
|---|---:|
| `saessak`의 사용자 목록 | 200 |
| `saessak-2`의 사용자 목록 | 403 |
| 새 Realm 만들기 | 403 |

이제 소라에게는 계정이 둘이다. 평소에는 이 계정을 쓰고, `master`의 계정은 Realm을 만들거나 서버 전체를 손볼 때만 꺼낸다. 관리 권한을 이보다 잘게 나누는 법은 [8장](/study/keycloak/08-roles-groups)에서 다룬다.

## 3. 한 회사의 앱 여럿은 Realm 하나로

새싹농장 웹은 `farm.saessak.example`에 있고, 수확일지는 `diary.example`에 있다. 도메인이 하나도 겹치지 않으니 Realm도 따로 두어야 할 것 같지만, 1절에서 본 대로 Realm을 나누면 로그인이 이어지지 않는다. 답은 반대다. 앱이 몇 개든, 도메인이 어떻든 Realm 하나에 앱마다 클라이언트를 등록한다.

| 무엇 | 주소 | 맡은 일 |
|---|---|---|
| Keycloak | `auth.saessak.example` | 로그인을 받고 쿠키를 심는다 |
| `farm-web` | `farm.saessak.example` | 새싹농장 웹 |
| `harvest-diary` | `diary.example` | 도메인이 전혀 다른 앱 |

도메인이 달라도 되는 까닭은 어느 앱도 로그인을 직접 받지 않는 데 있다. 민지가 새싹농장 웹에서 로그인을 누르면 브라우저의 주소창이 `auth.saessak.example`로 옮겨 간다. 비밀번호를 받는 곳도, 로그인했다는 쿠키를 심는 곳도 여기다. 쿠키는 심은 주소에 붙으므로 새싹농장 웹은 이 쿠키를 보지도 못한다.

나중에 민지가 수확일지를 연다. 수확일지도 로그인을 확인하려고 브라우저를 `auth.saessak.example`로 보낸다. 브라우저는 그 주소에 붙어 있던 쿠키를 함께 보내고, Keycloak은 쿠키로 아까의 세션을 찾아 비밀번호를 묻지 않고 돌려보낸다. 이렇게 한 번 로그인해서 여러 앱을 쓰는 것을 **SSO**(Single Sign-On)라고 한다.

![민지의 브라우저가 새싹농장 웹에서 로그인한 뒤, 같은 쿠키로 도메인이 다른 수확일지에 비밀번호 없이 들어가는 순서](/images/study-keycloak/04-sso-two-apps-light.png)
![민지의 브라우저가 새싹농장 웹에서 로그인한 뒤, 같은 쿠키로 도메인이 다른 수확일지에 비밀번호 없이 들어가는 순서](/images/study-keycloak/04-sso-two-apps-dark.png)

7번에서 10번까지 브라우저는 Keycloak에 갔다가 돌아왔다. 민지의 눈에는 화면이 한 번 깜빡인 뒤 수확일지에 들어와 있는 모습으로 보인다.

### 실제로 오간 요청

실습 환경에서 두 앱을 차례로 열어 봤다. 새싹농장 웹에 로그인하자 5번 응답에 쿠키가 실렸다. 이야기에 필요한 줄만 남겼고, 주소는 파라미터마다 줄을 나눴다.

```http
HTTP/1.1 302 Found
Set-Cookie: KEYCLOAK_IDENTITY=eyJhbGciOiJIUzUxMiIs…;
  Path=/realms/saessak/; Secure; HttpOnly; SameSite=None
Location: http://localhost:8090/login/oauth2/code/keycloak
  ?state=X75m81N4Ttt-gfmW
  &code=1f7088d5-f0c5-fd2d-884b-9c93e4852247.32jCjE5bfYb-DWbU3mxnhRSI.1d4cccd3-…
```

이어서 같은 브라우저로 수확일지를 열었다. 8번 요청에는 방금 받은 쿠키가 실려 가고, 돌아온 것은 로그인 화면이 아니라 코드가 붙은 302다.

```http
GET /realms/saessak/protocol/openid-connect/auth
  ?response_type=code
  &client_id=harvest-diary
  &redirect_uri=http%3A%2F%2Flocalhost%3A8091%2Fcallback
  &scope=worklog.read
  &state=cZHKcZ6eExp-4Q7r HTTP/1.1
Host: localhost:8180
Cookie: KEYCLOAK_IDENTITY=eyJhbGciOiJIUzUxMiIs…

HTTP/1.1 302 Found
Location: http://localhost:8091/callback
  ?state=cZHKcZ6eExp-4Q7r
  &code=c51ffac5-7e4f-f52f-01d8-a73e807a7f99.32jCjE5bfYb-DWbU3mxnhRSI.9397842b-…
```

두 코드의 가운데 토막 `32jCjE5bfYb-DWbU3mxnhRSI`가 같다. 이것이 세션의 번호다. 앱은 둘이지만 로그인은 한 번이었다는 사실이 코드에 그대로 적혀 있는 셈이다. 수확일지는 다른 회사의 앱이라 맨 처음 한 번은 동의 화면이 나온다. 위의 응답은 민지가 동의한 뒤에 다시 열었을 때의 것이다.

브라우저로 직접 보고 싶으면 계정 콘솔(`http://localhost:8180/realms/saessak/account/`)에 민지로 로그인한 채로 아래 주소를 연다. 비밀번호를 묻지 않고 `localhost:8090`으로 옮겨 간다. 그 자리에 앱이 없어서 화면은 열리지 않지만, 주소창에 `code=`가 붙어 있다.

```text
http://localhost:8180/realms/saessak/protocol/openid-connect/auth?response_type=code&client_id=farm-web&scope=openid&redirect_uri=http%3A%2F%2Flocalhost%3A8090%2Fcallback
```

### 함께 쓰는 것은 세션뿐이다

두 앱이 토큰까지 나눠 갖는 것은 아니다. 함께 쓰는 것은 사용자 세션 하나이고, 토큰은 앱마다 제 몫을 따로 받는다. 같은 브라우저에서 새싹농장 웹과 새싹농장 앱이 받은 액세스 토큰을 풀어 견줘 봤다.

| 클레임 | 새싹농장 웹 | 새싹농장 앱 |
|---|---|---|
| `sid`(세션) | `35AckNcEo5OE…` | `35AckNcEo5OE…` |
| `azp`(받은 앱) | `farm-web` | `farm-app` |
| `aud`(쓸 곳) | `account` | `account` |

`azp`를 보면 어느 앱이 받은 토큰인지 알 수 있다. 그런데 `aud`는 둘 다 `account`다. 앱을 나눠 등록해도 토큰을 쓸 곳까지 저절로 갈리지는 않는다는 뜻이다. API가 `aud`를 따로 확인하지 않으면 다른 앱이 받은 토큰도 그대로 통한다. `aud`에 우리 API를 적게 하는 법은 [9장](/study/keycloak/09-client-scope-mapper)에서 다룬다.

### 언제 확인하러 가느냐

민지가 겪는 모습은 수확일지가 Keycloak에 언제 확인하러 가느냐에 따라 달라진다. 로그인해야만 쓸 수 있는 화면이라면 열자마자 확인한다. 민지는 화면이 한 번 깜빡인 뒤 로그인된 화면을 본다. 로그인하지 않아도 볼 것이 있는 화면이라면 로그인 단추를 누를 때 확인한다. 이때는 단추를 누르면 비밀번호 없이 들어간다.

사용자에게 묻지 않고 확인만 할 수도 있다. 인가 요청에 `prompt=none`을 붙이면, 로그인돼 있을 때는 코드가 오고 아닐 때는 로그인 화면을 띄우는 대신 `error=login_required`가 붙어 돌아온다. 앱은 이 답을 받으면 손님용 화면을 보여 준다.

### 로그인 화면이 다시 나올 때

SSO는 세션과 쿠키가 모두 살아 있어야 이어진다. "분명히 로그인했는데 또 묻는다"는 문의가 오면 다음을 차례로 본다.

1. 오래됐다. 기본값으로 30분 동안 쓰지 않았거나 로그인한 지 10시간이 지나면 세션이 끝난다.
2. 다른 브라우저나 시크릿 창이다. 그쪽에는 쿠키가 없다.
3. 어느 앱에선가 로그아웃했다. 실습에서 새싹농장 웹을 로그아웃하자 수확일지의 리프레시 토큰도 `Session not active`로 거절됐다.
4. 앱이 다시 물으라고 했다. 요청에 `prompt=login`이나 `max_age`가 있으면 세션이 있어도 비밀번호를 묻는다.
5. Realm이 다르다. 두 앱이 보내는 주소의 `/realms/` 뒤를 견준다.

세션의 수명과 로그아웃 설정은 [10장](/study/keycloak/10-sessions-tokens)에서, 로그아웃이 다른 앱에 전해지는 원리는 [OAuth 스터디 23장](/study/oauth/23-sso-logout)에서 다룬다.

브라우저가 서드파티 쿠키를 막아서 로그인이 끊긴다는 설명도 흔히 보인다. 서드파티 쿠키는 지금 보고 있는 사이트가 아닌, 남의 사이트가 심은 쿠키를 말한다. 위의 흐름에서는 주소창 자체가 `auth.saessak.example`로 옮겨 가므로 그 순간 Keycloak은 남이 아니다. 그래서 도메인이 전혀 달라도 이 차단에 걸리지 않는다.

걸리는 것은 앱의 화면 안에 보이지 않는 창(iframe)을 띄우고 거기서 Keycloak을 부르는 방식이다. 주소창은 앱에 있고 Keycloak은 남의 사이트로 끼어 있으니, Safari처럼 서드파티 쿠키를 막는 브라우저에서는 쿠키가 실리지 않는다. `prompt=none`을 이런 창으로 몰래 보내는 앱이 있다면, 주소창을 옮기는 방식으로 바꾼다.

Keycloak의 주소는 `auth.saessak.example`처럼 서비스와 같은 도메인 아래에 두는 편이 좋다. SSO 때문이 아니라, 비밀번호를 넣기 전에 주소창을 본 사용자가 새싹농장의 화면임을 알아볼 수 있기 때문이다.

## 4. 고객사가 여럿일 때

이제 초록영농조합 차례다. 조합은 조합원을 통째로 들이면서 세 가지를 바랐다. 우리 조합원끼리만 조합의 자료를 보게 해 달라. 새 조합원은 우리 담당자가 불러들이게 해 달라. 되도록 조합에서 쓰던 계정으로 로그인하게 해 달라. 햇살농협도 곧 같은 요구를 들고 올 것이다. 이렇게 고객이 회사 단위로 들어올 때 고를 수 있는 길은 셋이다.

![초록영농조합과 햇살농협을 Realm으로 나눌 때, 그룹으로 묶을 때, Organizations로 나눌 때의 짜임새](/images/study-keycloak/04-customers-light.png)
![초록영농조합과 햇살농협을 Realm으로 나눌 때, 그룹으로 묶을 때, Organizations로 나눌 때의 짜임새](/images/study-keycloak/04-customers-dark.png)

첫째는 고객사마다 Realm을 하나씩 만드는 길이다. 로그인 규칙도, 관리자도, 키도 따로여서 가장 확실하게 나뉜다. 그 대신 모든 일이 고객사 수만큼 늘어난다. `farm-web`을 Realm마다 등록해야 하고, 설정 하나를 바꾸면 모든 Realm에 되풀이해야 한다. 서버도 무거워진다. Realm이 100개면 `master`의 `admin` 역할이 품는 역할만 2,000개가 넘는다고 [공식 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#_master_realm_access_control)는 적는다.

앱에도 할 일이 생긴다. Realm마다 로그인 주소가 다르므로, 민지가 로그인하기도 전에 어느 고객사 사람인지 알아내 알맞은 주소로 보내야 한다. API가 믿어야 할 발급자도 고객사마다 하나씩 늘어난다.

둘째는 그룹이다. Realm 하나에 `초록영농조합`이라는 그룹을 만들고 조합원을 넣는다. 가볍고, 그룹 이름을 토큰에 실을 수도 있다. 다만 그룹은 사람을 담는 주머니일 뿐 고객사라는 뜻을 모른다. 이메일이 `green-coop.example`인 사람을 조합의 로그인 서버로 보내거나, 새 조합원에게 초대 메일을 보내는 일은 앱이 따로 만들어야 한다.

그 사이에 **Organizations**가 있다. Realm 하나를 그대로 쓰면서 그 안에 고객사를 뜻하는 조직을 만드는 기능이다. 조직에는 구성원뿐 아니라 이메일 도메인과 로그인 서버가 딸려 있고, 초대 메일도 보낸다. 앱은 한 번만 등록하면 되고, 어느 조직의 사람인지는 토큰에서 읽는다.

| 견줄 것 | Realm 나누기 | 그룹 | Organizations |
|---|---|---|---|
| 앱 등록 | 고객사마다 | 한 번 | 한 번 |
| 로그인 규칙 | 따로 | 함께 | 함께 |
| 두 곳에 속한 사람 | 계정이 둘 | 계정 하나 | 계정 하나 |
| 고객사 로그인 서버 | Realm마다 연결 | 앱이 고른다 | 이메일로 고른다 |
| 토큰의 고객사 표시 | `iss` | 그룹 매퍼 | `organization` |
| 초대 메일 | 따로 만든다 | 따로 만든다 | 있다 |
| 담당자가 다루는 것 | 그 Realm 전부 | 그 그룹 사람 | 초대만 |

마지막 줄은 직접 시험해 얻은 답이다. 초록영농조합 하나만 맡은 담당자를 [8장](/study/keycloak/08-roles-groups)의 세분화된 관리자 권한으로 만들었더니, 그 조합으로 초대 메일을 보내는 것까지는 됐다. 그러나 구성원 목록은 403으로 막혔다. 목록을 보려면 이 Realm의 모든 사용자를 볼 수 있는 권한이 더 필요했다. 같은 담당자에게 그룹 하나를 맡겼을 때는 그 그룹 사람만 목록에 나왔고 새 사람도 만들 수 있었다.

조합이 바란 것은 초대까지이므로 Organizations로 충분하다. 고객사가 여럿이면 여기서 시작하고, 로그인 규칙이나 관리자를 완전히 따로 두어야 한다는 고객사가 실제로 나왔을 때 그곳만 Realm으로 떼어 낸다.

## 5. Organizations 써 보기

초록영농조합을 만들고 민지를 조합원으로 넣어, 앱이 받은 토큰에 조합이 적히는 데까지 가 본다. 조합의 로그인 서버로 보내는 일은 바깥 계정을 잇는 법을 배운 뒤 [18장](/study/keycloak/18-identity-brokering)에서 한다.

### 조직을 만들고 구성원을 넣는다

이 기능은 켜야 보인다. `Realm settings`의 `General` 탭에서 `Organizations`를 켜고 저장하면 왼쪽 메뉴에 `Organizations`가 생긴다. 그 화면에서 `Create organization`을 누른다.

![조직을 만드는 화면에 이름 초록영농조합, 별칭 green-coop, 도메인 green-coop.example을 적은 모습](/images/study-keycloak/04-create-organization-light.png)
![조직을 만드는 화면에 이름 초록영농조합, 별칭 green-coop, 도메인 green-coop.example을 적은 모습](/images/study-keycloak/04-create-organization-dark.png)

`Name`은 사람이 읽는 이름이고, `Alias`는 토큰과 요청에 그대로 나오는 이름이다. `Name`을 적으면 `Alias`에도 같은 글자가 채워지므로 코드에서 쓰기 좋은 영문으로 바꾼다. 만든 뒤에는 바꿀 수 없다. `Domain`에는 조합원의 이메일 도메인을 적는다. 도메인 하나는 한 조직에만 적을 수 있다. 비워 두어도 되고, 지금은 적어도 달라지는 것이 없다. 나중에 조합의 로그인 서버를 이을 때 이 도메인을 보고 사람을 보낸다.

만들고 나면 `Members` 탭의 `Add member`에서 `Add realm user`를 골라 민지를 넣는다. 아직 계정이 없는 사람이라면 `Invite member`로 초대 메일을 보낸다. 받은 사람이 링크를 누르면 가입 화면이 나오고, 가입을 마치면 바로 조합원이 된다.

::: warning 조직에서 뺐을 뿐인데 계정이 사라진다
구성원 목록의 `Membership type`을 먼저 본다. 이미 있던 계정을 넣은 민지는 `Unmanaged`라서 조직에서 빼도 계정이 남는다. 초대를 받아 새로 가입한 사람은 `Managed`로 들어온다. 실습에서 이 사람을 조직에서 빼자 계정까지 함께 지워졌다. 조직을 지울 때도 [마찬가지다](https://www.keycloak.org/docs/latest/server_admin/index.html#_managed_unmanaged_members_).
:::

::: details Admin API로 하기
```bash
API=http://localhost:8180/admin/realms/saessak
AUTH="Authorization: Bearer $(python3 realm.py --token)"
JSON="Content-Type: application/json"

# 켜고, 만든다
curl -X PUT $API -H "$AUTH" -H "$JSON" -d '{"organizationsEnabled": true}'
curl -X POST $API/organizations -H "$AUTH" -H "$JSON" -d '{
  "name": "초록영농조합", "alias": "green-coop",
  "domains": [{"name": "green-coop.example"}]}'

# 조직과 민지의 ID를 찾아 구성원으로 넣는다. 본문은 사용자 ID 하나다
first_id() { python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])"; }
ORG=$(curl -s "$API/organizations?search=green-coop" -H "$AUTH" | first_id)
MINJI=$(curl -s "$API/users?username=minji&exact=true" -H "$AUTH" | first_id)
curl -X POST $API/organizations/$ORG/members -H "$AUTH" -H "$JSON" -d "\"$MINJI\""
```
:::

### 로그인 화면이 두 걸음으로 바뀐다

조직을 하나 만드는 순간 로그인 화면이 달라진다. 비밀번호 칸이 사라지고 아이디나 이메일부터 묻는다.

![비밀번호 칸 없이 사용자 이름 또는 이메일만 묻는 새싹농장 로그인 화면](/images/study-keycloak/04-identity-first-light.png)
![비밀번호 칸 없이 사용자 이름 또는 이메일만 묻는 새싹농장 로그인 화면](/images/study-keycloak/04-identity-first-dark.png)

누구인지 먼저 알아야 어느 조직 사람이고 어디서 로그인시킬지 정할 수 있어서다. `minji`를 넣으면 다음 화면에서 비밀번호를 묻는다. 없는 아이디를 넣어도 똑같이 비밀번호를 물으므로, 이 화면만 보고 가입한 사람인지 알아낼 수는 없다.

이 변화는 조직에 속하지 않은 준호에게도, 이 Realm의 모든 앱에도 나타난다. 쓰는 사람이 있는 Realm이라면 첫 조직을 만들기 전에 화면이 바뀐다고 알린다. 로그인 화면을 대신 넘겨 주는 자동 시험도 함께 고쳐야 한다.

### 토큰에서 조직 읽기

민지는 조합원이 됐지만, 새싹농장 웹이 받는 토큰에는 아직 아무 표시가 없다. 앱이 `organization`이라는 스코프를 요청해야 적힌다. 실습의 `farm-web`에는 이 스코프가 붙어 있지 않아서 그대로 요청하면 거절된다.

```http
HTTP/1.1 302 Found
Location: http://localhost:8090/login/oauth2/code/keycloak
  ?error=invalid_scope
  &error_description=Invalid+scopes%3A+openid+organization
```

`Clients`에서 `farm-web`을 열고 `Client scopes` 탭의 `Add client scope`를 누른다. 목록에서 `organization`을 골라 `Optional`로 붙인다. 콘솔에서 새로 만든 앱에는 처음부터 이렇게 붙어 있다. 붙였으면 [2장](/study/keycloak/02-quickstart)에서 쓴 `login.py`로 `organization`까지 요청해 본다.

```bash
python3 login.py saessak farm-web minji --scope "openid organization" --decode
```

출력을 따라가면 아이디와 비밀번호를 두 번에 나눠 보내는 것이 보인다. 그렇게 받은 액세스 토큰에 조합이 적혀 있다. 볼 값만 남기면 다음과 같다.

```json
{
  "iss": "http://localhost:8180/realms/saessak",
  "sub": "77673656-d5fe-4ffb-93df-31e62d64202c",
  "azp": "farm-web",
  "scope": "openid email profile organization",
  "organization": ["green-coop"],
  "preferred_username": "minji"
}
```

새싹농장 API는 이 값을 보고 초록영농조합의 자료만 내준다. Keycloak이 말해 주는 것은 민지가 조합원이라는 사실까지다. 어느 밭이 조합의 것인지는 여전히 새싹농장의 DB에 있다.

콘솔에서도 확인할 수 있다. `farm-web`의 `Client scopes` 탭 안에 있는 `Evaluate`에서 사용자로 `minji`를, 스코프로 `organization`을 고르면 어떤 토큰이 나올지 미리 보여 준다. 여기서 사용자를 `junho`로 바꾸면 `organization`이 사라진다. 토큰의 `scope`에는 여전히 `organization`이 적혀 있으므로, API는 `scope`가 아니라 `organization` 클레임을 보고 판단해야 한다.

### 두 곳에 속한 사람

민지가 햇살농협에도 가입했다고 하자. 같은 스코프로 로그인하면 아이디를 넣은 다음 어느 조직으로 들어갈지 묻는다. `login.py`는 이 화면을 넘기지 못하니 브라우저로 본다. 3절에서 연 주소의 `scope=openid`를 `scope=openid%20organization`으로 바꾸면 된다.

![민지가 아이디를 넣은 뒤 초록영농조합과 햇살농협 가운데 하나를 고르는 화면](/images/study-keycloak/04-choose-organization-light.png)
![민지가 아이디를 넣은 뒤 초록영농조합과 햇살농협 가운데 하나를 고르는 화면](/images/study-keycloak/04-choose-organization-dark.png)

햇살농협을 고르면 토큰에는 `["sunny-coop"]`만 담긴다. 앱이 고르는 화면을 원하지 않으면 스코프를 다르게 적는다. `organization:*`은 속한 조직을 모두 담고, `organization:green-coop`은 그 조직 하나만 담는다.

| 요청한 스코프 | 토큰의 `organization` |
|---|---|
| `openid` | 없음 |
| `openid organization` | 하나면 그 조직, 여럿이면 고른 조직 |
| `openid organization:*` | 속한 조직 전부 |
| `openid organization:green-coop` | 그 조직 하나 |

조직의 ID나 속성까지 담도록 스코프의 매퍼를 바꾸면, 값의 모양이 배열에서 `{"green-coop": {"id": "c928b252-…"}}` 같은 객체로 달라진다. 이 설정을 바꿀 때는 API의 코드도 같은 날 바꾼다.

::: warning 실험이 끝났으면 되돌린다
다음 장부터는 조직이 없는 처음 모습의 Realm을 쓴다. `python3 realm.py saessak`으로 다시 만들면 로그인 화면도 한 걸음으로 돌아온다.
:::

## 6. 고르기

처음의 물음으로 돌아간다. Realm을 하나 더 만들어야 할까? 위에서 아래로 짚어 가면 대부분은 끝까지 내려온다.

![데이터 위치, 로그인 규칙과 관리자, 고객사별 구성원을 차례로 물어 Realm을 나눌지 고르는 순서](/images/study-keycloak/04-choose-light.png)
![데이터 위치, 로그인 규칙과 관리자, 고객사별 구성원을 차례로 물어 Realm을 나눌지 고르는 순서](/images/study-keycloak/04-choose-dark.png)

소라에게 온 일을 이 순서에 대 보면 답이 나온다. 수확일지는 세 물음에 모두 아니오라 맨 아래에 닿는다. 지금 Realm에 클라이언트로 등록하면 된다. 초록영농조합은 세 번째 물음에서 멈추므로 조직으로 만든다. 소라의 계정은 Realm을 나누는 일이 아니라 `master`에 사람을 하나 더하는 일이었다.

두 번째 물음에서 멈추는 때도 있다. 직원과 고객이 그렇다. 직원은 회사 계정과 OTP로 들어오고 고객은 카카오로 들어온다면, 로그인 화면도 규칙도 관리하는 사람도 다르다. [공식 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#proc-creating-a-realm_server_administration_guide)도 Realm을 나누는 예로 이 경우를 든다. 나눈 뒤에 한쪽 사람을 다른 쪽에도 들여보내야 한다면, 한 Realm이 다른 Realm에 로그인을 맡기게 할 수 있다. 18장의 계정 중개가 그 방법이다.

::: tip 핵심 정리
- Realm은 사용자, 세션, 키, 로그인 규칙을 나누지만 DB와 서버는 나누지 않는다. 데이터를 둘 나라를 나누려면 Keycloak을 따로 세운다.
- `master`에는 Keycloak을 관리하는 사람만 둔다. 자기 계정으로 들어와 확인한 다음 임시 관리자를 지운다.
- 한 회사의 앱은 도메인이 달라도 Realm 하나에 둔다. 쿠키가 앱이 아니라 Keycloak의 주소에 붙어 있어서 한 번 로그인이 이어진다.
- 앱마다 토큰이 따로 나가도 기본 `aud`는 모두 `account`다. 다른 앱의 토큰이 저절로 막히지는 않는다.
- 고객사가 여럿이면 Organizations에서 시작한다. 로그인 규칙과 관리자를 완전히 나눠야 하는 곳만 Realm을 나눈다.
:::

::: details 확인 문제
1. 새싹농장이 농산물을 파는 웹을 전혀 다른 도메인에 새로 연다. 개발자가 "도메인이 다르니 Realm을 새로 만들고, 서드파티 쿠키 차단에 걸리지 않도록 도메인도 맞춰야 한다"고 한다. 무엇을 바로잡겠는가?
2. 민지가 새싹농장 웹에 로그인한 채로 수확일지를 열었는데 비밀번호를 다시 물었다고 한다. 무엇을 차례로 확인하겠는가?
3. 햇살농협이 "우리 조합원의 정보는 다른 고객사와 같은 DB에 있으면 안 된다"고 한다. Realm을 나누면 되는가?

**답 가이드**
1. Realm을 나누면 오히려 로그인이 끊긴다. `saessak`에 클라이언트를 하나 더 등록하면 된다. 로그인할 때는 주소창이 Keycloak으로 옮겨 가므로 도메인이 달라도 쿠키가 실리고, 서드파티 쿠키 차단과는 상관이 없다.
2. 같은 브라우저인지, 마지막으로 쓴 지 30분이나 로그인한 지 10시간이 지나지 않았는지, 그 사이에 어느 앱에서 로그아웃하지 않았는지 묻는다. 그래도 아니면 수확일지의 인가 요청을 본다. 주소의 Realm이 같은지, `prompt=login`이나 `max_age`가 붙어 있지 않은지 확인한다.
3. 되지 않는다. Realm을 나눠도 사용자는 같은 DB의 같은 테이블에 저장된다. 이 요구를 지키려면 햇살농협이 쓸 Keycloak과 DB를 따로 세워야 한다. 그만큼 운영할 서버가 늘어나므로 정말 DB까지 나눠야 하는지부터 되묻는다.
:::

## 다음 챕터

[5장](/study/keycloak/05-clients)에서는 새싹농장 웹을 클라이언트로 등록하면서, 등록 화면의 칸마다 무엇을 보고 정하는지 익힌다.
