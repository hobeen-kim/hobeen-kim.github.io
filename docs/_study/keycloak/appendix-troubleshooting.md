---
title: "자주 만나는 오류"
description: "화면이나 로그에 뜬 문구로 찾아보는 Keycloak 문제 해결 목록. 문구마다 뜻과 먼저 볼 곳, 고치는 법을 적고, 오류 없이 어긋나는 설정은 따로 모았다."
date: 2026-12-22
tags: [Keycloak, 부록]
prev: /study/keycloak/31-capstone
next: /study/keycloak/appendix-glossary
---

# 자주 만나는 오류

화면이나 로그에 뜬 문구를 복사해 브라우저의 찾기(`Ctrl+F`, 맥은 `⌘F`)로 이 쪽에서 찾는다. Realm 이름이나 주소처럼 저마다 다른 부분은 빼고, `Invalid scopes`처럼 늘 같은 앞부분만 넣는다. JSON 응답이라면 따옴표 안의 문장만 넣는다. 화면에 나오는 문구는 제목에 영어를, 그 아래 첫머리에 한국어를 적었다. Keycloak의 문구는 26.8.4에서 나온 그대로다. 오류가 뜨지 않았는데 뜻대로 되지 않는다면 맨 끝의 15절로 간다.

찾은 뒤에도 까닭이 또렷하지 않으면 Keycloak의 로그를 본다. 화면의 문구는 짧고, 까닭이 달라도 같은 말이 나올 때가 많다.

```bash
docker compose logs --since 10m keycloak | grep -E 'ERROR|WARN'
```

실패한 일은 이런 줄로 남는다. 길어서 몇 칸은 뺐다.

```text
WARN  [org.keycloak.events] type="LOGIN_ERROR", realmName="saessak", clientId="farm-web", error="user_temporarily_disabled", username="junho"
```

`type`은 하던 일이고 `error`가 까닭이다. `reason`이 함께 있으면 그쪽이 더 자세하다. `realmName`과 `clientId`가 지금 고치고 있는 바로 그것인지도 여기서 확인한다. [29장](/study/keycloak/29-events-monitoring)의 이벤트 저장을 켜지 않았어도 실패는 로그에 남는다.

로그인 화면이 아닌 곳에서는 돌아온 답에도 까닭이 적혀 있다.

| 하던 일 | 까닭이 적히는 곳 |
|---|---|
| 앱으로 돌아온 뒤 | 주소창의 `error`와 `error_description` |
| 토큰을 받거나 갱신할 때 | 응답의 `error_description` |
| UserInfo를 부를 때 | 응답의 `WWW-Authenticate` 헤더 |
| Admin API를 부를 때 | 상태 코드. 500이면 서버 로그 |
| 서버를 띄울 때 | 터미널에 나온 마지막 몇 줄 |

주소창에서는 빈칸이 `+`로, 쌍점이 `%3A`로 바뀌어 있다. 문장으로 찾지 말고 `code_challenge_method`처럼 붙어 있는 낱말로 찾는다.

한 줄로 모자라면 로그를 더 자세히 켜고 서버를 다시 띄운다. 다음 환경 변수는 성공한 일까지 남기고, 로그인이 인증 흐름의 어느 단계까지 갔는지도 한 줄씩 적는다. LDAP과 주고받은 말은 `org.keycloak.storage.ldap:trace`를 더해서 본다. 로그가 빠르게 불어나므로 다 찾으면 되돌린다.

```yaml
KC_LOG_LEVEL: info,org.keycloak.events:debug,org.keycloak.authentication:debug
```

::: details 이 페이지의 차례
- [1. 로그인 화면 대신 오류 화면이 나온다](#login-page)
- [2. 앱으로 돌아왔는데 주소창에 error가 있다](#callback-error)
- [3. 로그인 화면에서 나아가지 못한다](#login-stuck)
- [4. 토큰을 받지 못한다](#token-request)
- [5. 토큰을 갱신하지 못한다](#token-refresh)
- [6. 받은 토큰을 API가 거절한다](#token-rejected)
- [7. Admin API와 관리 콘솔이 거절한다](#admin-api)
- [8. 로그아웃이 뜻대로 되지 않는다](#logout)
- [9. 메일이 오지 않는다](#email)
- [10. 바깥 계정과 LDAP으로 들어오지 못한다](#idp-ldap)
- [11. 테마와 확장이 말썽이다](#theme-spi)
- [12. 서버가 뜨지 않는다](#startup)
- [13. 프록시와 클러스터 뒤에서만 이상하다](#proxy-cluster)
- [14. DB, 백업, 업그레이드에서 막힌다](#db-upgrade)
- [15. 오류가 없는데 뜻대로 되지 않는다](#silent)
:::

<a id="login-page"></a>

## 1. 로그인 화면 대신 오류 화면이 나온다

앱에서 로그인을 눌렀는데 제목이 `We are sorry...`나 `죄송합니다...`인 Keycloak의 화면에서 멈춘 경우다. 브라우저가 앱으로 돌아가지 못했으므로 앱의 로그에는 아무것도 없다. Keycloak의 로그에서 `LOGIN_ERROR`를 찾는다.

### `Invalid parameter: redirect_uri`

`잘못된 매개변수: redirect_uri` 앱이 보낸 돌아올 주소가 클라이언트에 등록한 주소와 다르다. 로그의 `redirect_uri="…"`가 앱이 실제로 보낸 값이니, 이것을 `Valid redirect URIs`와 글자까지 견준다. 끝의 `/`, 포트, 대문자, `localhost`와 `127.0.0.1`을 먼저 본다. 글자가 똑같다면 `realmName`과 `clientId`를 본다. 다른 곳에 등록한 것이다.

운영에 올린 뒤에만 나고 로그의 주소가 `http://`로 시작한다면 그 주소를 등록에 더하지 않는다. 앱이 프록시 바깥의 `https` 주소를 쓰도록 앱 쪽을 고친다([5장](/study/keycloak/05-clients) 4절).

### `Client not found.`

`클라이언트를 찾을 수 없습니다.` 로그의 `realmName`에 적힌 Realm에는 그 `clientId`가 없다. 콘솔은 열 때마다 `master`에서 시작하므로, 클라이언트를 `master`에 만들어 놓고 모르기 쉽다. 맞는 Realm에 다시 만들거나, 앱이 부르는 주소의 Realm 이름을 고친다([2장](/study/keycloak/02-quickstart) 3절).

### `Client disabled.`

`클라이언트가 비활성화되었습니다.` 클라이언트는 있지만 꺼져 있다. `Clients`에서 열어 오른쪽 위의 `Enabled`를 켠다. 계정 콘솔이나 관리 콘솔에 들어가다 나왔다면 그 콘솔이 쓰는 `account-console`이나 `security-admin-console`을 끈 것이다. `master`의 관리자로 들어가면 다시 켤 수 있다([5장](/study/keycloak/05-clients) 5절).

### `HTTPS required`

`HTTPS 필요` 암호화하지 않은 `http` 주소로 바깥에서 들어왔다. 서버를 클라우드에 띄우고 내 컴퓨터의 브라우저로 열 때 만나기 쉽다. Keycloak은 같은 컴퓨터와 사설망에서 온 HTTP는 받고, 그 밖에서 온 HTTP는 막는다. `Realm settings`의 `General` 탭에 있는 `Require SSL`의 기본값이 `External requests`이기 때문이다. 토큰 요청에는 403과 `{"error":"invalid_request","error_description":"HTTPS required"}`가 온다.

서버 앞에 HTTPS를 붙이고 `--hostname`에 `https://`로 시작하는 주소를 적는다. 프록시가 이미 HTTPS를 받고 있는데도 나온다면, 원래 HTTPS였다는 사실이 Keycloak까지 전해지지 않은 것이다. 13절의 `proxy-headers`를 본다. 잠깐 들여다볼 뿐이라면 SSH 터널로 이어 `localhost`로 연다. `Require SSL`을 `None`으로 바꿔도 열리지만 비밀번호가 그대로 드러난 채 오간다([23장](/study/keycloak/23-production-config) 3, 4절).

### `Page not found`, `Realm does not exist`

주소의 `/realms/` 뒤에 적은 Realm이 없다. 브라우저에는 `Page not found`라는 화면이, 프로그램에는 404와 `{"error":"Realm does not exist"}`가 간다. 대문자와 소문자도 가리므로 `Saessak`과 `saessak`은 다른 이름이다. 앱의 설정에 적은 주소를 `Manage realms`의 이름과 견준다.

404와 함께 `{"error":"Unable to find matching target resource method"}`가 왔다면 주소가 `/auth`로 시작하지 않는지 본다. 17판부터 없어진 옛 앞부분이다. 앱의 설정에서 `/auth`를 지운다([30장](/study/keycloak/30-upgrade) 7절).

### `Realm not enabled`

`영역이 활성화되지 않았습니다` Realm이 통째로 꺼져 있다. `master`의 관리자로 들어가 그 Realm의 `Realm settings`를 열고 오른쪽 위의 `Enabled`를 켠다. 토큰 요청에는 403과 같은 문구가 간다.

### 로그인 화면도 없이 나오는 `Invalid username or password.`

`잘못된 사용자 이름 또는 비밀번호입니다.` 아무것도 넣지 않았는데 이 문구가 나왔거나, 맞는 비밀번호를 넣은 뒤 화면의 제목이 `We are sorry...`로 바뀌었다면 비밀번호 탓이 아니다. 인증 흐름을 고치다 어긋난 것이다. 정말로 비밀번호가 틀렸을 때는 로그인 화면이 그대로 남고, 입력란 아래에 이 문구가 붙는다.

로그에서 `REQUIRED and ALTERNATIVE elements at same level! Those alternative executions will be ignored:`를 찾는다. 이 줄이 있으면 한 층에 `Required`와 `Alternative`를 섞은 것이니, `Alternative`끼리 하위 흐름 하나로 묶어 층을 나눈다. 이 줄이 없으면 `Required`인 하위 흐름 안에 `Alternative`만 있고, 그 사람이 등록해 둔 수단이 하나도 없는 것이다. 안쪽도 `Required`로 바꾸면 막는 대신 등록 화면을 보여 준다.

모두가 막혔으면 되돌리기부터 한다. `master`의 관리자로 들어가 기본 흐름인 `browser`를 열고 `Bind flow`를 누르면 바로 들어올 수 있다([14장](/study/keycloak/14-auth-flow) 2, 5, 6절).

### SAML로 붙인 앱에서 나오는 네 문구

앱이 보낸 요청을 Keycloak이 거절한 것이다. 화면의 문구만으로는 까닭이 갈리지 않으니 로그의 `error`를 함께 본다([12장](/study/keycloak/12-saml) 5절).

- `Invalid Request`, `잘못된 요청`: 로그가 `client_not_found`면 앱의 Entity ID와 클라이언트의 `Client ID`가 다르다. `reason="invalid_destination"`이면 앱에 적은 Keycloak의 주소가 틀렸다.
- `Invalid requester`, `잘못된 요청자`: 요청의 서명을 확인하지 못했다. `Keys` 탭에 앱의 인증서를 넣는다. 서명하지 않는 앱이라면 `Client signature required`를 끈다.
- `Invalid redirect uri`, `잘못된 리디렉션 URI`: 응답을 받을 주소가 `Valid redirect URIs`에 없다. 로그아웃하다 나왔다면 8절을 본다.
- `Unsupported NameIDFormat`, `지원되지 않는 NameIDFormat`: 앱이 청한 `NameID` 형식을 Keycloak이 모른다. 앱의 설정에서 이메일이나 `persistent`처럼 Keycloak에 있는 형식을 고른다.

<a id="callback-error"></a>

## 2. 앱으로 돌아왔는데 주소창에 error가 있다

Keycloak이 앱의 콜백 주소에 `error`를 붙여 돌려보낸 경우다. 돌아올 주소까지는 맞았다는 뜻이고, 앱도 이 값을 받아 로그에 남길 수 있다. 제목은 `error_description`이다. 설명이 따로 붙지 않는 `login_required`와 `access_denied`는 `error`의 값을 적었다.

### `Missing parameter: code_challenge_method`

클라이언트나 클라이언트 정책이 PKCE를 요구하는데 앱이 쓰지 않았다. 앱에서 PKCE를 켜고 방식은 `S256`으로 한다. 요구하는 쪽을 끄지 않는다([5장](/study/keycloak/05-clients) 3, 7절).

단말기의 기기 인증이 이 문구로 400을 받는다면 거꾸로다. `Auto-configure`를 켠 정책이 단말기의 등록을 저장할 때 `Require PKCE`까지 켜 놓은 것이다. 그 스위치를 끄고, 정책의 조건에서 단말기를 뺀다([31장](/study/keycloak/31-capstone) 2절).

### `Pushed Authorization Request is only allowed.`

클라이언트가 PAR를 요구하는데 앱이 인가 요청을 주소창으로 바로 보냈다. 앱이 요청을 서버끼리 먼저 맡기게 고친다([OAuth 스터디 27장](/study/oauth/27-par-rar-fapi)). 남의 앱에 요구를 새로 걸었다면 그 회사가 준비할 때까지 풀어 둔다.

### `Invalid scopes: …`

앱이 청한 스코프 가운데 이 클라이언트에 붙어 있지 않은 것이 섞여 있다. 문구는 청한 스코프를 모두 늘어놓을 뿐 어느 것이 문제인지는 가려 주지 않는다. 클라이언트의 `Client scopes` 탭을 열어 놓고 하나씩 짚어 본다. 없는 것은 `Add client scope`로 붙이고, 이름이 틀렸으면 앱의 요청을 고친다([9장](/study/keycloak/09-client-scope-mapper) 1절). 토큰 요청에서는 같은 문구가 400으로 온다.

### `Standard flow is disabled for the client.`, `Implicit flow is disabled for the client.`

```text
Client is not allowed to initiate browser login with given response_type. Standard flow is disabled for the client.
Client is not allowed to initiate browser login with given response_type. Implicit flow is disabled for the client.
```

앞의 것은 브라우저로 로그인하는 흐름이 꺼져 있다는 뜻이다. 사람이 로그인하는 앱이라면 `Settings` 탭에서 `Standard flow`를 켠다. 뒤의 것은 켜지 않는다. 토큰을 주소에 실어 받는 옛 방식을 앱이 쓰고 있다는 뜻이므로, 앱의 `response_type`을 `code`로 바꾼다([5장](/study/keycloak/05-clients) 3절).

### `authentication_expired`

이미 끝난 로그인 화면을 다시 보냈다. 뒤로 가기로 돌아갔거나 단추를 두 번 눌렀을 때 나오고, `error`는 `temporarily_unavailable`이다. 사용자는 이미 로그인돼 있다. 앱이 이 답을 받으면 로그인을 처음부터 다시 시작하게 만든다.

### `login_required`

앱이 `prompt=none`으로 물었는데 로그인한 사람이 없다. 고장이 아니라 물음에 대한 답이다. 손님용 화면을 보여 주거나, 로그인이 필요한 자리라면 `prompt`를 빼고 다시 보낸다([4장](/study/keycloak/04-realm-organizations) 3절).

### `access_denied`

동의 화면에서 사용자가 거절했다. 고장이 아니므로 앱은 동의가 왜 필요한지 알리고 다시 시작할 길을 보여 준다. 우리 회사의 앱인데 동의를 묻고 있다면 클라이언트의 `Consent required`를 끈다([9장](/study/keycloak/09-client-scope-mapper) 6절).

<a id="login-stuck"></a>

## 3. 로그인 화면에서 나아가지 못한다

로그인 화면까지는 왔는데 들어가지 못하는 경우다. 여기서도 화면보다 로그의 `LOGIN_ERROR` 줄이 자세하다.

### `Invalid username or password.`

`잘못된 사용자 이름 또는 비밀번호입니다.` 비밀번호가 맞는데도 이 문구가 나온다면 로그의 `error`로 가른다.

| 로그의 `error` | 무슨 일인가 |
|---|---|
| `invalid_user_credentials` | 비밀번호가 정말로 다르다 |
| `user_not_found` | 이 Realm에 그런 사람이 없다 |
| `user_temporarily_disabled` | 여러 번 틀려 잠깐 잠겼다 |
| `user_disabled` | 여러 번 틀려 완전히 잠겼다 |

`access_denied` 다음에 `user_temporarily_disabled`가 이어지면 비밀번호는 맞았다. 흐름의 `Deny access`에 막힌 것이 틀린 횟수로 쌓여 잠긴 것이다. 그 사람이 막힌 까닭부터 푼다. 잠깐 잠긴 사람은 `Users`에서 열어 `Temporarily locked`를 끄고, 완전히 잠긴 사람은 `Enabled`를 다시 켠다([15장](/study/keycloak/15-password-policy) 5, 6절). 분명히 있는 사람인데 `user_not_found`라면 사용자를 `master`에 만들지 않았는지 본다. LDAP에서 오는 사람이면 LDAP이 멈췄을 때도 이렇게 나온다(10절).

다른 시스템에서 비밀번호의 해시를 옮겨 온 회원이 모두 이렇다면, 그 해시를 계산한 방식을 Keycloak이 모르는 것이다([7장](/study/keycloak/07-users-credentials) 3절).

회원 DB를 직접 이어 둔 서버에서 아직 옮기지 않은 회원만 이렇다면 확장의 JAR가 빠진 것이다(11절의 `Configured StorageProvider`).

### `Account is disabled, contact your administrator.`

`계정이 비활성화되었습니다. 관리자에게 문의하세요.` 관리자가 꺼 둔 계정이다. 비밀번호까지 맞아야 이 문구가 나오므로 본인일 가능성이 크다. 끈 까닭을 확인한 다음 `Users`에서 열어 `Enabled`를 켠다.

### `Restart login cookie not found.`

`Restart login cookie not found. It may have expired; it may have been deleted or cookies are disabled in your browser. If cookies are disabled then enable them. Click Back to Application to login again.`

`쿠키를 찾을 수 없습니다. 브라우저에서 쿠키가 활성화되어 있는지 확인하세요.` 로그인을 시작할 때 심은 쿠키가 함께 오지 않았다. 로그에는 `cookie_not_found`로 남는다. 로그인 화면을 즐겨찾기로 열었거나 오래된 탭을 썼다면, 앱의 첫 화면에서 다시 시작하면 된다.

모두에게 나온다면 주소를 본다. 로그인 화면을 연 주소와 단추를 눌렀을 때 가는 주소가 다르면 브라우저는 쿠키를 보내지 않는다. `localhost`로 열었는데 서버는 자기를 `127.0.0.1`로 알고 있을 때가 그렇다. `--hostname`에 적은 이름과 사람들이 여는 이름을 하나로 맞춘다.

### `Your login attempt timed out. Login will start from the beginning.`

`로그인 시도가 시간 초과되었습니다. 로그인 절차가 처음부터 시작됩니다.` 로그인 화면을 30분 넘게 열어 두었다가 냈다. 그대로 다시 넣으면 된다.

비슷한 문구가 둘 더 있다. `Action expired. Please continue with login now.`(`작업이 만료되었습니다. 지금 로그인 절차를 계속하세요.`)는 뒤로 가기로 옛 화면에 돌아가 냈을 때 나온다. `Page has expired`(`페이지가 만료되었습니다`)는 다음 단계로 넘어간 뒤에 지나간 화면을 다시 열었을 때 나온다. 화면의 두 링크 가운데 아래쪽을 누르면 하던 로그인이 이어진다. 둘 다 고칠 것은 없다.

### `Update Account Information`

`계정 정보 업데이트` 비밀번호는 통과했는데 이메일이나 이름을 채우라는 화면이 먼저 나온다. 이 사람의 필수 속성이 비어 있다. 어제까지 없던 화면이 여러 사람에게 한꺼번에 나온다면, Admin API로 속성 하나만 고치려다 이름과 이메일을 지웠을 수 있다. 15절의 "한 값만 고쳤는데 다른 값이 사라졌다"를 본다([7장](/study/keycloak/07-users-credentials) 1절).

### `Invalid authenticator code.`

`잘못된 인증기 코드입니다.` OTP의 번호가 맞지 않는다. 번호를 바르게 넣었다면 휴대폰의 시계가 30초 넘게 어긋났거나, 이미 쓴 번호를 다시 넣은 것이다. 등록할 때 넣은 번호도 쓴 것으로 친다. 휴대폰의 시각을 자동으로 맞추고 다음 번호를 기다려 넣는다. 모두가 그러면 서버의 시계를 본다([16장](/study/keycloak/16-mfa-passkey) 2절).

### `Invalid recovery authentication code`

`잘못된 복구 인증 코드` 복구 코드는 앞에서부터 차례로만 쓴다. 화면이 `복구 코드 #3`처럼 부른 번호의 코드를 넣었는지 본다([16장](/study/keycloak/16-mfa-passkey) 4절).

### `Cannot login, credential setup required.`

`로그인할 수 없습니다. 자격 증명 설정이 필요합니다.` 흐름에 `Required`로 둔 단계를 이 사람이 치를 준비가 안 됐는데, 그 단계는 그 자리에서 준비시켜 주지 않는다. 어느 단계인지에 따라 할 일이 다르다.

- `WebAuthn Passwordless Authenticator`: Passkey를 아직 등록하지 않았다. 등록을 먼저 시키거나, 등록한 사람에게만 묻도록 흐름을 고친다([14장](/study/keycloak/14-auth-flow) 6절).
- 직접 만든 단계: 견줄 값이 이 사람에게 없다. 사번을 묻는 단계라면 사용자의 `employeeNumber`를 채운다([21장](/study/keycloak/21-custom-authenticator) 5절).

### `The Passkey operation was not allowed or timed out.`

`The Passkey operation was not allowed or timed out. You may have cancelled the request, taken too long to respond, or the operation may not be permitted in this context. Please try again.`

한국어 화면에서도 영어로 나온다. 지문을 묻는 창을 닫았거나 오래 두었을 때이므로 다시 해 본다. 예전에 등록한 사람들이 모두 이렇다면 로그인 서버의 주소가 바뀌지 않았는지 본다. Passkey는 등록할 때의 주소에 묶인다([16장](/study/keycloak/16-mfa-passkey) 3절).

### `Authentication requirements not fulfilled`

`인증 요구 사항이 충족되지 않았습니다` 앱이 요구한 인증 등급(`acr`)을 채우지 못했다. 로그에는 청한 등급과 채운 등급이 이렇게 남는다.

`Forced level of authentication did not meet the requirements. Requested level: 2, Fulfilled level: 1`

그 등급을 묻는 단계가 흐름에 있는지, 그 흐름이 Realm에 묶여 있는지 본다([16장](/study/keycloak/16-mfa-passkey) 6절).

### `Invalid password: …`

`잘못된 비밀번호: …` 새로 정한 비밀번호가 Realm의 정책에 맞지 않는다. 뒤에 붙은 말이 어긴 규칙이다. 예를 들어 `Invalid password: minimum length 15.`는 `잘못된 비밀번호: 최소 길이는 15입니다.`로 나온다. 규칙은 `Authentication`의 `Policies` 탭에 있다([15장](/study/keycloak/15-password-policy) 1절).

`Invalid password: password is not allowed.`는 금지 목록에 있는 비밀번호라는 뜻이다. 한국어 문구는 자리마다 다르다. 로그인 화면에는 `잘못된 비밀번호: 비밀번호가 블랙리스트에 포함되어 있습니다.`, 관리 콘솔과 Admin API에는 `잘못된 비밀번호: 허용되지 않은 비밀번호입니다.`로 나온다.

<a id="token-request"></a>

## 4. 토큰을 받지 못한다

토큰 엔드포인트가 거절한 경우다. 여기부터 7절까지는 문구 옆의 괄호에 HTTP 상태 코드를 적었다. 문구는 대부분 응답의 `error_description`이다. 앱의 로그에 응답이 남지 않으면 `curl`로 같은 요청을 보내 직접 읽는다.

### `Invalid client or Invalid client credentials` (401)

함께 온 `error`가 `unauthorized_client`면 클라이언트는 있는데 시크릿이 틀린 것이고, `invalid_client`면 클라이언트가 없거나 꺼진 것이다. 시크릿은 `Credentials` 탭에서 다시 복사한다. 시크릿에 기한을 붙이는 정책을 쓴다면 기한이 지났는지도 본다([6장](/study/keycloak/06-service-account) 6절).

복사한 값이 맞는데도 거절되면 시크릿에 `+`나 `%`가 들었는지 본다. `Authorization` 헤더에 넣을 때는 이런 글자를 `%2B`, `%25`로 바꿔야 한다. `%`를 그대로 넣으면 400과 `Unexpected error when authenticating client`가 오기도 한다.

### 인가 코드를 토큰으로 바꾸다가 거절될 때 (400)

로그인은 끝났는데 앱이 받은 코드를 토큰으로 바꾸지 못했다. `error`는 모두 `invalid_grant`다. 거절된 요청도 코드를 써 버리므로, 고친 다음에는 로그인부터 다시 해서 새 코드를 받는다.

- `Code not valid`: 코드가 만료됐거나 이미 쓰였다. 코드는 받은 지 1분 안에 한 번만 쓸 수 있다. 자꾸 되풀이되면 앱이 같은 코드를 두 번 보내는지 본다([2장](/study/keycloak/02-quickstart) 4절).
- `Incorrect redirect_uri`: 토큰을 청할 때 적은 주소가 로그인을 시작할 때 적은 것과 다르거나 빠졌다. 두 요청에 같은 값을 넣는다.
- `PKCE verification failed: Code mismatch`: `code_verifier`가 로그인을 시작할 때 보낸 `code_challenge`의 짝이 아니다. 로그인마다 새로 만든 값을 토큰을 받을 때까지 간직하는지 본다([OAuth 스터디 7장](/study/oauth/07-pkce)).
- `PKCE code verifier not specified`: 토큰을 청할 때 `code_verifier`를 빠뜨렸다.
- `PKCE code verifier specified but challenge not present in authorization`: 로그인을 시작할 때 `code_challenge`를 빠뜨렸다.
- `Auth error: Found different client_id in clientSession`: 다른 클라이언트가 받은 코드를 냈다. 두 요청의 `client_id`를 맞춘다. 화면과 서버를 서로 다른 클라이언트로 등록했을 때 생긴다.

### 서비스 계정이나 비밀번호로 청하다가 거절될 때

앞의 둘은 프로그램이 자기 이름으로(`client_credentials`), 뒤의 넷은 사용자의 아이디와 비밀번호를 바로 보내서(`password`) 토큰을 청했을 때다.

- `Client not enabled to retrieve service account` (401): `Settings` 탭에서 `Service account roles`를 켠다([6장](/study/keycloak/06-service-account) 2절).
- `Public client not allowed to retrieve service account` (401): 비밀을 갖지 않는 클라이언트다. `Client authentication`부터 켠다([6장](/study/keycloak/06-service-account) 2절).
- `Client not allowed for direct access grants` (400): 비밀번호를 바로 보내는 방식이 꺼져 있다. 꺼 두는 것이 맞으므로 켜지 않는다. 프로그램이 하는 일이면 서비스 계정으로, 사람이 하는 일이면 브라우저 로그인으로 바꾼다([6장](/study/keycloak/06-service-account) 1절).
- `Account is not fully set up` (400): 비밀번호는 맞지만 임시 비밀번호 바꾸기 같은 필수 작업이 남았다. 그 사람이 브라우저로 한 번 로그인해 끝낸다([7장](/study/keycloak/07-users-credentials) 5절). 모두가 갑자기 이렇다면 `Expire Password` 정책을 켠 것이다([15장](/study/keycloak/15-password-policy) 2절).
- `Invalid user credentials` (400): 비밀번호가 틀렸거나 계정이 잠겼다. OTP를 등록한 사람이 번호 없이 보냈을 때도 같은 말이 온다.
- `Account disabled` (400): 관리자가 꺼 둔 계정이다.

### `Missing form parameter: grant_type` (400)

토큰 요청의 본문을 JSON으로 보냈거나 비웠다. `Content-Type: application/x-www-form-urlencoded`로 폼을 보낸다. `Unsupported grant_type`은 이름을 잘못 적은 것이다. 405와 `{"error":"HTTP 405 Method Not Allowed"}`가 왔다면 `POST`가 아니라 `GET`으로 불렀다.

### `{"error":"Invalid origin"}` (403)

브라우저의 스크립트가 보낸 요청인데, 그 사이트가 클라이언트의 `Web origins`에 없다. 브라우저의 콘솔에는 CORS 오류로만 보인다. 칸에는 `https://farm.saessak.example`처럼 경로도 끝의 `/`도 없이 적는다([5장](/study/keycloak/05-clients) 4절). 먼저 나가는 `OPTIONS` 요청에는 등록하지 않은 사이트에도 200이 오므로, 그 뒤의 `POST`가 받은 답을 본다.

계정 콘솔에서 나왔다면 등록이 아니라 프록시 설정의 문제다. 13절을 본다. 로그인 주소(`…/protocol/openid-connect/auth`)를 `fetch`로 불러서 난 CORS 오류는 `Web origins`로 풀리지 않는다. 그 주소는 스크립트로 부르지 않고 브라우저를 통째로 보내는 곳이다.

### 서명한 JWT로 증명하다가 거절될 때 (400)

시크릿 대신 서명한 JWT를 쓰는 클라이언트는 `invalid_client`와 함께 이런 설명을 받는다([6장](/study/keycloak/06-service-account) 4절).

- `Parameter client_assertion_type is missing`: 서명한 JWT를 쓰기로 바꾼 클라이언트에 옛 방식대로 시크릿을 보냈다.
- `Token reuse detected`: 한 번 쓴 JWT를 또 보냈다. 요청마다 새로 만든다.
- `Token jti claim is required`: `jti`를 빠뜨렸다. 요청마다 다른 값을 넣는다.
- `Multiple audiences not allowed`: `aud`에 주소를 둘 적었다. Realm의 발급자 주소 하나만 남긴다.
- `Unable to load public key`: JWT의 `kid`가 등록한 공개 키 목록에 없다. 목록에서 뺀 단말기이거나 새 키를 올리지 않았다([31장](/study/keycloak/31-capstone) 2절).
- `Token was issued too far in the past to be used now`: 만든 지 60초가 지났다. 보내기 직전에 만들고, 그래도 나오면 두 서버의 시계를 맞춘다.

### 기기 인증에서 나오는 문구 (400)

키보드가 없는 기기가 토큰을 받을 때 나온다. 앞의 둘은 고장이 아니다.

- `The authorization request is still pending`: 사용자가 다른 기기에서 아직 확인하지 않았다. 응답에 적힌 간격(`interval`)으로 계속 묻는다.
- `Slow down`: 너무 자주 물었다. 간격을 늘린다.
- `Device code is expired`: 사용자가 제때 확인하지 않았다. 코드를 새로 받아 화면에 다시 띄운다.
- `Client is not allowed to initiate OAuth 2.0 Device Authorization Grant. The flow is disabled for the client.`: `Settings` 탭에서 `OAuth 2.0 Device Authorization Grant`를 켠다([5장](/study/keycloak/05-clients) 3절).

### 토큰 교환이 거절될 때

서비스가 받은 토큰을 다른 서비스에 쓸 토큰으로 바꾸다가 만나는 문구다. 둘째만 403이고 나머지는 400이다([13장](/study/keycloak/13-token-exchange) 2, 4, 6절).

- `Standard token exchange is not enabled for the requested client`: 교환을 청한 클라이언트에서 `Standard Token Exchange`를 켠다.
- `Client is not within the token audience` (403): 받은 토큰의 `aud`에 교환을 청한 클라이언트가 없다. 남에게 온 토큰은 바꿀 수 없다.
- `Requested audience not available: …`: `aud`에 그 이름을 넣어 주는 스코프가 없다. 요청의 `scope`와 그 스코프의 `Audience` 매퍼를 본다.
- `Parameter 'subject_token' supports access tokens only`: 액세스 토큰이 아니라 ID 토큰을 냈거나, `subject_token_type`을 다르게 적었다.
- `Invalid token`: 낸 토큰이 만료됐거나, 이미 로그아웃한 세션의 것이거나, 액세스 토큰이 아니다.
- `Subject token with a delegation claim is not allowed for standard token exchange`: 대리 로그인으로 받은 토큰이라 바꿀 수 없다. 앱이 이 경우를 따로 다룬다.
- `Parameter 'requested_subject' is not supported for standard token exchange`: 옛 글의 요청이다. 관리자가 확인하려는 일이면 대리 로그인을 쓴다.
- `Parameter 'subject_issuer' is not supported for standard token exchange`: 이것도 옛 요청이다. 바깥 토큰을 바꾸는 일은 JWT Authorization Grant가 맡는다.
- `Scopes [fields.write] not present in the initial access token [worklog.read]`: 원래 토큰에 없던 스코프를 청했다. 클라이언트 정책의 `downscope-assertion-grant-enforcer`가 막은 것이다.

### 바깥 토큰을 우리 토큰으로 바꾸다가 거절될 때 (400)

JWT Authorization Grant가 `invalid_grant`로 답한 것이다([18장](/study/keycloak/18-identity-brokering) 7절).

- `User not found`: 토큰의 주인이 우리 사용자와 이어져 있지 않다. 브라우저로 한 번 로그인하게 하거나 관리자가 미리 이어 둔다.
- `Token reuse detected`: 한 번 낸 토큰이다. 바깥 서버에서 새로 받아 낸다.
- `Invalid token audience`: 토큰의 `aud`가 우리 Realm의 발급자 주소가 아니다. 바깥 서버의 설정을 고친다.

<a id="token-refresh"></a>

## 5. 토큰을 갱신하지 못한다

갱신이 거절되면 모두 400 `invalid_grant`다. 앱이 할 일은 어느 문구에서나 같다. 가지고 있던 토큰을 버리고 로그인부터 다시 시작한다. 까닭은 `error_description`으로 오고, 로그의 `REFRESH_TOKEN_ERROR` 줄에도 `reason`으로 남는다.

| `error_description` | 무슨 일이 있었나 |
|---|---|
| `Token is not active` | 유휴 시간(30분) 동안 갱신하지 않았다 |
| `Session not active` | 로그아웃했거나 관리자가 세션을 끊었다 |
| `User disabled` | 계정이 꺼졌다 |
| `Stale token` | `Not before`에 걸렸거나 한참 전에 교체된 토큰이다 |
| `Offline user session not found` | 오프라인 세션을 거뒀다 |
| `Invalid refresh token` | 값이 깨졌거나 액세스 토큰을 냈다 |

`Token is not active`가 앱을 쓰는 중에도 난다면 액세스 토큰의 수명이 유휴 시간보다 긴 것이다. 앱이 갱신하러 오지 않는 동안 Keycloak은 쉬는 줄 안다. 액세스 토큰을 짧게 되돌린다([10장](/study/keycloak/10-sessions-tokens) 1절).

여러 사람에게 한꺼번에 났다면 방금 한 일을 떠올린다. `Stale token`은 `Not before`를 정한 뒤에, `Invalid refresh token`은 리프레시 토큰을 서명하는 HS512 키를 끈 뒤에 모두에게 난다([10장](/study/keycloak/10-sessions-tokens) 6절). LDAP에서 온 사람들만 `User disabled`를 받는다면 LDAP이 멈춘 것이고, 한 사람만 `Session not active`라면 LDAP에서 그 사람이 지워졌을 수 있다([17장](/study/keycloak/17-ldap) 5절). Realm을 파일로 되살린 뒤에 모두가 `Session not active`를 받는 것은 정상이다. 파일에는 세션이 들어 있지 않다([28장](/study/keycloak/28-backup-restore) 5절).

`Invalid refresh token. Token client and authorized client don't match`는 다른 클라이언트가 받은 토큰을 냈다는 뜻이다. 갱신은 그 토큰을 받은 클라이언트만 할 수 있다.

### `Maximum allowed refresh token reuse exceeded`

리프레시 토큰을 한 번만 쓰게 한 Realm에서(`Revoke Refresh Token`) 같은 토큰을 두 번 냈다. 이때 그 앱의 세션이 끊기므로, 방금 새로 받은 토큰도 다음 갱신에서 `Session doesn't have required client`로 거절된다. 두 번 앞선 토큰을 냈을 때는 문구가 `Stale token`으로 바뀔 뿐 결과는 같다. 탭이나 요청 둘이 한꺼번에 갱신하는지 먼저 보고, 앱이 갱신을 한 번만 하게 고친다. 그럴 리 없는 앱이라면 토큰이 새어 나갔을 수 있다([10장](/study/keycloak/10-sessions-tokens) 3절, [OAuth 스터디 16장](/study/oauth/16-token-protection)).

### `Invalid token issuer. Expected '…'`

작은따옴표 안에는 지금 부른 주소로 만든 발급자가 들어간다. 토큰을 받을 때와 다른 주소로 갱신을 청했거나 서버의 주소가 바뀐 것이다. 브라우저는 도메인으로, 앱은 안쪽 주소로 Keycloak을 부르는 구성에서 잘 생긴다. `--hostname`에 바깥에서 부르는 주소를 적어 발급자를 하나로 고정한다([23장](/study/keycloak/23-production-config) 3절). 백업을 주소가 다른 서버에 되살려도 이 문구가 나온다([28장](/study/keycloak/28-backup-restore) 5절).

<a id="token-rejected"></a>

## 6. 받은 토큰을 API가 거절한다

토큰은 나왔는데 그것을 받은 쪽이 거절한 경우다. 토큰의 가운데 토막을 풀어 `iss`, `aud`, `exp`부터 읽어 두면 아래의 문구를 바로 맞춰 볼 수 있다.

### UserInfo가 401이나 403으로 답한다

본문이 비어 있으므로 응답의 `WWW-Authenticate` 헤더를 읽는다.

- `Token verification failed` (401): 만료된 토큰, ID 토큰, 다른 Realm이나 다른 주소의 토큰에 모두 이렇게 답한다. 로그의 `USER_INFO_REQUEST_ERROR` 줄에 있는 `reason`으로 가른다.
- `user_session_not_found` (401): 이 로그인은 이미 끝났다. 앱도 로그인부터 다시 시작한다.
- `User disabled` (401): 계정이 꺼졌다.
- `Missing openid scope` (403): 로그인을 청할 때 `scope`에 `openid`를 빠뜨렸다.
- `Lightweight access token not allowed for userinfo endpoint` (401): 가벼운 액세스 토큰을 쓰게 한 클라이언트다. 26.6.2부터 이 토큰으로는 UserInfo를 부를 수 없다([9장](/study/keycloak/09-client-scope-mapper) 5절).

### 인트로스펙션이 `{"active":false}`로 답한다 (200)

토큰을 믿지 말라는 답이다. 만료되지도 로그아웃하지도 않은 토큰인데 이렇다면, 묻는 클라이언트의 이름이 토큰의 `aud`에 있는지 본다. 26.6.2부터는 자기 앞으로 온 토큰만 물을 수 있다. `Audience` 매퍼로 그 이름을 넣는다([9장](/study/keycloak/09-client-scope-mapper) 3절).

### `The iss claim is not valid` (401)

Spring으로 만든 API가 `WWW-Authenticate` 헤더에 붙이는 말이다. 토큰의 `iss`와 API에 적어 둔 발급자 주소가 다르다. `/realms/saessak/.well-known/openid-configuration`을 열어 `issuer`에 적힌 값을 API의 설정에 글자 그대로 옮긴다. 여는 주소마다 `issuer`가 달라진다면 서버에 `--hostname`을 적지 않은 것이다([23장](/study/keycloak/23-production-config) 3절).

`The aud claim is not valid`는 토큰의 `aud`에 이 API의 이름이 없다는 뜻이다. `Audience` 매퍼로 넣는다([9장](/study/keycloak/09-client-scope-mapper) 3절). `Full scope allowed`를 끈 뒤로 나기 시작했다면 역할이 빠지면서 이름도 함께 빠진 것이다([8장](/study/keycloak/08-roles-groups) 5절). 앱 쪽에서 볼 것은 [OAuth 스터디 20장](/study/oauth/20-spring-resource-server)에 있다.

### 자원마다 허락을 물었을 때

Authorization Services에 물은 앱과 API가 받는 답이다([11장](/study/keycloak/11-authorization-services) 3, 4, 6절).

- `not_authorized` (403): 정책이 거절했거나 그 자원에 걸린 권한이 없다. `Authorization` 탭 안의 `Evaluate`에서 같은 사람과 자원을 골라 까닭을 본다. 역할을 보는 정책이라면 토큰에 그 역할이 실렸는지도 확인한다.
- `request_submitted` (403): 고장이 아니다. 자원의 주인에게 허락을 청해 두었다는 뜻이다.
- `Resource with id [field-9] does not exist.` (400): 밭을 만들면서 Keycloak에 자원을 등록하지 않았다. 등록했는데도 나오면 사용자가 주인인 자원이다. 이런 자원은 이름이 아니라 내부 ID로 묻는다.
- `Client application [farm-web] is not registered as a resource server.` (403 `invalid_clientId`): 티켓을 사용자의 토큰으로 청했다. API가 자기 이름으로 받은 토큰으로 청한다.
- `User-managed access not enabled` (403): `Realm settings`의 `General` 탭에서 `User-managed access`를 켠다.

<a id="admin-api"></a>

## 7. Admin API와 관리 콘솔이 거절한다

프로그램으로 Admin API를 부르면 상태 코드와 짧은 본문이 온다. 관리 콘솔도 뒤에서 같은 API를 부르므로, 콘솔의 알림에 나온 문구도 여기서 찾는다. 콘솔이 아예 열리지 않으면 1절과 13절을 먼저 본다.

### `{"error":"HTTP 401 Unauthorized"}` (401)

토큰을 받아들이지 않은 것이지 역할이 모자란 것이 아니다. 로그에도 까닭이 남지 않으니 두 가지를 차례로 본다.

1. 토큰이 만료되지 않았는지 본다. `master` Realm에서 받은 토큰은 1분이면 끝난다. 새로 받아 바로 불러 본다.
2. 클라이언트에 `kc-admin-api` 스코프가 붙어 있는지 본다. `Optional`로 붙였다면 토큰을 청할 때 `scope`에도 적어야 한다. 붙이지 않고 적기만 하면 `Invalid scopes: kc-admin-api`가 온다. 붙인 다음에는 토큰을 새로 받는다.

역할도 코드도 그대로인데 26.8.2로 올린 날부터 이렇다면 둘째가 까닭이다([6장](/study/keycloak/06-service-account) 3절). Terraform도 `error initializing keycloak provider`와 함께 부른 적 없는 `/admin/serverinfo`의 401을 보여 주는데, 고치는 법은 같다([27장](/study/keycloak/27-admin-api) 5절).

### `{"error":"HTTP 403 Forbidden"}` (403)

토큰은 맞는데 그 일을 할 역할이 없다. `realm-management`의 역할 가운데 그 일에 맞는 것을 준다. 분명히 줬는데도 403이면 클라이언트의 `Full scope allowed`가 꺼져 있는지 본다. 꺼져 있으면 `{클라이언트 이름}-dedicated`의 `Scope` 탭에도 그 역할을 더해야 토큰에 실린다([27장](/study/keycloak/27-admin-api) 2절).

콘솔에 `Could not create user: HTTP 403 Forbidden`이라고 떠도 뜻은 같다. 사용자를 고치다 막혔을 때도 문구는 이렇게 나온다([8장](/study/keycloak/08-roles-groups) 6절).

### `Could not find client`, `Role not found`, `User not found` (404)

대상이 없거나, ID를 적을 자리에 이름을 적었다. Admin API는 `farm-web` 같은 이름이 아니라 내부 ID로 대상을 가리킨다. `GET /clients?clientId=farm-web`처럼 먼저 찾아 거기 적힌 `id`를 쓴다. 사용자에게 역할을 붙일 때도 이름만 보내지 말고, 찾아 온 역할을 `id`까지 그대로 보낸다([27장](/study/keycloak/27-admin-api) 3절). `Realm not found.`는 주소의 `/admin/realms/` 뒤에 적은 이름이 틀린 것이다.

### `User exists with same username`, `Client farm-web already exists` (409)

같은 이름이 이미 있다. 메일이 겹치면 `User exists with same email`이라고 온다. 회원 DB를 이어 두었다면 거기에만 있는 사람도 겹치는 것으로 친다([22장](/study/keycloak/22-custom-user-storage) 5절). 멈춘 스크립트를 다시 돌리는 중이라면 이 답만 골라 지나가게 한다. Terraform이 이 답으로 멈췄다면 서버에 있는 것을 `import` 블록으로 먼저 들여온다([27장](/study/keycloak/27-admin-api) 3, 5절).

### `error-invalid-email`, `error-user-attribute-read-only` (400)

사용자 프로필의 규칙에 어긋났고, 함께 온 `field`가 문제의 속성이다. `error-user-attribute-read-only`는 고칠 수 없는 속성을 고치려 했다는 뜻이다. 관리자만 고치게 정한 속성을 본인이 바꾸려 했거나([7장](/study/keycloak/07-users-credentials) 6절), `READ_ONLY`로 이은 LDAP의 사용자를 Keycloak에서 바꾸려 한 것이다([17장](/study/keycloak/17-ldap) 3절).

### 400으로 오는 그 밖의 문구

- `Invalid json representation for UserRepresentation. Unrecognized field "phone" at line 1 column 31.`: 사용자에게 없는 칸을 적었다. 직접 만든 속성은 `attributes` 안에 넣는다.
- `Provided invalid required actions`: 메일로 시킬 작업의 이름이 틀렸거나, 꺼져 있는 작업이다. `Authentication`의 `Required actions` 탭에서 확인한다([7장](/study/keycloak/07-users-credentials) 5절).
- `It is illegal to add execution to a built in flow`: 처음부터 있는 흐름에는 단계를 더할 수 없다. 복사한 흐름에서 고친다([14장](/study/keycloak/14-auth-flow) 4절).
- `Could not delete client`: 처음부터 있는 클라이언트는 지울 수 없다. 쓰지 않는다면 끈다([5장](/study/keycloak/05-clients) 5절).
- `Invalid config for hashAlgorithm: Password hashing provider not found`: 해시의 이름이 틀렸다. `argon2id`나 `bcrypt`가 아니라 `argon2`라고 적는다([7장](/study/keycloak/07-users-credentials) 3절).
- `Client session idle timeout cannot exceed realm SSO session idle timeout.`: `클라이언트 세션 유휴 제한 시간은 렐름의 SSO 세션 유휴 제한 시간을 초과할 수 없습니다.` 앱의 시간을 Realm의 것보다 길게 적었다([10장](/study/keycloak/10-sessions-tokens) 2절).
- `Can't reset password as account is read only`: LDAP에서 온 사용자이고 연동이 `READ_ONLY`다. 비밀번호는 회사 쪽에서 바꾼다([17장](/study/keycloak/17-ldap) 3절).
- `Could not add user role mappings!`: LDAP의 사용자를 가져오지 않게 이어서, 역할을 적어 둘 곳이 Keycloak에 없다([17장](/study/keycloak/17-ldap) 3절).

### `{"error":"unknown_error","error_description":"For more on this error consult the server log."}` (500)

까닭은 로그의 `Uncaught server error` 줄에 있다. 서버가 고장 났을 때만이 아니라 요청이 틀렸을 때도 이렇게 온다. 다음 둘은 요청을 고치면 된다.

- `Unable to find group specified by path: …`: 사용자를 만들며 적은 그룹의 경로가 없다.
- `Client does not have a service account.`: `Authorization`을 켜면서 `Service account roles`를 켜지 않았다. 둘을 함께 켠다([11장](/study/keycloak/11-authorization-services) 2절).

로그인하거나 토큰을 갱신하다가 이 답을 받았다면 DB가 멈췄을 수 있다. 14절을 본다.

### `Failed to update realm` (500)

비밀번호 정책의 `Password Blacklist`에 적은 파일이 서버에 없을 때 이렇게 끝난다. 로그에 `Password denylist no-such.txt not found!`처럼 파일 이름이 남는다. 그 파일을 컨테이너의 `/opt/keycloak/data/password-blacklists/`에 넣고 다시 저장한다. 서버가 여러 대면 모두에 넣는다([15장](/study/keycloak/15-password-policy) 1절). 컨테이너를 새로 만들면 이 파일도 사라진다. 그때는 저장이 아니라 그 Realm의 로그인이 모두 500으로 끝난다(추론).

### `kcadm.sh`가 답하는 문구

- `Invalid user credentials [invalid_grant]`: 비밀번호가 틀렸거나 그 관리자가 OTP를 등록했다. `kcadm.sh`에는 번호를 넣을 자리가 없으므로 미리 만들어 둔 서비스 계정으로 들어간다([14장](/study/keycloak/14-auth-flow) 5절). 방금 만든 서버라면 12절의 첫 관리자 이야기를 본다.
- `No server specified. Use --server, or 'kcadm.sh config credentials'.`: 로그인한 적이 없거나, 컨테이너를 새로 만들면서 로그인 정보가 사라졌다. `config credentials`부터 다시 한다.
- `Session has expired. Login again with 'kcadm.sh config credentials'`: 로그인해 둔 시간이 끝났다. 같은 명령으로 다시 로그인한다.
- `null [Realm does not exist]`: `--realm`에 적은 이름이 없다.
- `Resource not found for url: …`: 대상이 없거나 ID를 적을 자리에 이름을 적었다.
- `null [Unable to find matching target resource method]`: `--server`의 주소 끝에 `/auth`를 붙였다. 지운다.
- `Group not found for path: …`: `--gpath`는 맨 위의 그룹만 찾는다. 아래 그룹은 ID를 얻어 `--gid`로 넘긴다([8장](/study/keycloak/08-roles-groups) 4절).

### 앱이 스스로 등록하다가 거절될 때

- `Policy 'Trusted Hosts' rejected request to client-registration service. Details: Host not trusted.` (403): 토큰 없이는 아무나 등록하지 못하게 막아 둔 것이라 정상이다. `Initial access token`을 만들어 건넨다([5장](/study/keycloak/05-clients) 6절).
- `Invalid client metadata: code_challenge_method` (400): 클라이언트 정책은 PKCE를 요구하는데 등록하는 내용에 그 설정이 없다. 콘솔에는 `Could not create client: 'invalid_client_metadata'`로 나온다. `Require PKCE`를 켜서 등록하거나, 정책의 `Auto-configure`를 켠다. 기기 인증만 쓰는 단말기라면 정책의 조건에서 뺀다([5장](/study/keycloak/05-clients) 7절).

### `invite-user requires a configured Keycloak hostname` (400)

`invite-user requires a configured Keycloak hostname: set the realm 'frontendUrl' attribute or --hostname=<full URL>`

Workflows가 보낼 초대 메일에는 서버의 주소가 들어가는데, 그 주소를 정해 두지 않았다. 운영에서는 `--hostname`을 적고, 실습에서는 `Realm settings`의 `Frontend URL`에 `http://localhost:8180`을 적는다([27장](/study/keycloak/27-admin-api) 7절).

<a id="logout"></a>

## 8. 로그아웃이 뜻대로 되지 않는다

로그아웃은 앱의 세션을 지우는 일과 Keycloak의 세션을 끝내는 일로 나뉜다. 어느 쪽에서 멈췄는지부터 가른다.

### 로그아웃하다가 나온 `Invalid redirect uri`

`잘못된 리디렉션 URI` 로그아웃한 뒤 돌아갈 주소가 등록돼 있지 않다. 로그에는 `LOGOUT_ERROR`와 `invalid_redirect_uri`로 남고, 로그아웃도 되지 않은 채 멈춘다. `Valid post logout redirect URIs`에 앱의 첫 화면 주소를 적는다. 콜백 주소만 정확히 등록한 클라이언트가 여기서 걸린다([5장](/study/keycloak/05-clients) 4절).

고객사의 화면에서 났다면 까닭이 다르다. IdP의 `Logout URL` 때문에 그쪽까지 로그아웃하러 갔다가 막힌 것이다. `Redirect URI` 뒤에 `/logout_response`를 붙인 주소를 고객사에 등록하거나 `Logout URL`을 비운다([18장](/study/keycloak/18-identity-brokering) 5절).

### `Do you want to log out?`

`로그아웃하시겠습니까?` 앱이 `id_token_hint`를 보내지 않아서, 정말 본인이 누른 것인지 Keycloak이 되묻는다. 앱의 로그아웃 요청에 ID 토큰을 함께 싣는다. 옛 예제에 나오는 `redirect_uri` 파라미터는 무시되므로 `post_logout_redirect_uri`를 쓴다([10장](/study/keycloak/10-sessions-tokens) 5절).

### 로그아웃했는데 다시 누르면 그냥 들어간다

앱이 자기 세션만 지웠거나 리프레시 토큰만 폐기했다. 브라우저에는 Keycloak의 로그인 쿠키가 남아 있으므로 비밀번호를 묻지 않는다. 앱의 세션을 지운 다음 브라우저를 Keycloak의 로그아웃 주소로 보낸다([10장](/study/keycloak/10-sessions-tokens) 5절).

### `KC-SERVICES0057: Logout for client '…' failed`

서버 로그에 남는 경고다. 로그아웃 소식을 백채널로 알렸는데 그 앱이 받지 못했다. 사용자의 로그아웃은 끝났지만 그 앱에는 로그인된 채로 남는다. 클라이언트에 적은 백채널 주소에 Keycloak이 닿을 수 있는지, 앱이 200으로 답하는지 본다. 알림은 사용자가 로그아웃하거나 관리자가 한 사람의 세션을 끊을 때만 간다. 세션이 만료되거나, 계정을 끄거나, 모두의 세션을 한꺼번에 끊을 때는 가지 않는다([10장](/study/keycloak/10-sessions-tokens) 5절).

<a id="email"></a>

## 9. 메일이 오지 않는다

비밀번호 찾기의 화면은 무슨 일이 있어도 `You should receive an email shortly with further instructions.`, 한국어로 `이메일을 통해 추가 지침을 곧 받게 됩니다.`라고만 답한다. 누가 회원인지 알려 주지 않으려는 것이라 화면은 단서가 되지 않는다. 로그에서 `RESET_PASSWORD_ERROR`가 든 줄을 찾는다.

| 로그의 `error` | 무슨 일인가 |
|---|---|
| `user_not_found` | 이 Realm에 없는 아이디다 |
| `user_disabled` | 꺼져 있거나 완전히 잠긴 계정이다 |
| `invalid_email` | 사용자에게 메일 주소가 없다 |
| `email_send_failed` | 메일 서버로 보내지 못했다 |
| `slow_down` | 30초가 지나기 전에 또 눌렀다 |

그런 줄이 하나도 없다면 Keycloak은 메일을 보낸 것이다. 받는 쪽의 스팸함과 메일 서버의 기록을 본다([7장](/study/keycloak/07-users-credentials) 5절).

### `Failed to send email, please try again later.`

`이메일 전송에 실패했습니다. 나중에 다시 시도하세요.` 로그인 도중에 확인 메일을 보내지 못했다. 로그에서 `KC-SERVICES0029: Failed to send email:` 뒤에 붙은 말을 읽고, `Realm settings`의 `Email` 탭에 적은 메일 서버의 주소, 포트, 인증을 확인한다. 26.8.1로 올린 뒤부터라면 암호화를 본다. `Enable StartTLS`를 켜 두었는데 메일 서버가 암호화를 받아 주지 않으면, 예전처럼 암호화 없이 보내지 않고 아예 보내지 않는다([30장](/study/keycloak/30-upgrade) 2절).

### 관리자가 보내는 메일이 실패할 때

- `Failed to send execute actions email: Error when attempting to send the email to the server. More information is available in the server log.`: 메일 서버에 닿지 못했다. 위와 같이 `Email` 탭을 본다.
- `Failed to send execute actions email: Invalid sender address 'null'`: 메일 서버를 아직 적지 않았다. 보내는 사람의 주소(`From`)부터 채운다.
- `User email missing`, `User is disabled`: 받을 사람에게 메일 주소가 없거나 계정이 꺼져 있다.
- `Invalid redirect uri.`: 작업을 마치고 돌아갈 주소가 그 클라이언트에 등록돼 있지 않다.

### 메일의 링크를 눌렀더니 `Action expired.`

`작업이 만료되었습니다.` 링크의 시간이 지났다. 사용자가 스스로 받은 링크는 5분, 관리자가 보낸 링크는 12시간이 기본이다. 다시 보낸다. `Action expired. Please continue with login now.`, 한국어로 `작업이 만료되었습니다. 지금 로그인 절차를 계속하세요.`가 나왔다면 이미 한 번 쓴 링크다. 그대로 로그인하면 된다.

링크의 주소가 `localhost`이거나 바깥에서 열리지 않는 이름이라면 메일이 아니라 `--hostname`을 고친다([23장](/study/keycloak/23-production-config) 3절).

<a id="idp-ldap"></a>

## 10. 바깥 계정과 LDAP으로 들어오지 못한다

구글이나 카카오, 고객사의 로그인 서버를 거쳐 들어올 때의 문구를 앞에, LDAP과 SCIM의 문구를 뒤에 두었다.

### `Unexpected error when authenticating with identity provider`

`ID 공급자로 인증하는 중에 예기치 않은 오류가 발생했습니다` 바깥에는 다녀왔는데 마무리하다 멈췄다. 까닭이 여럿이라 화면으로는 알 수 없고, 로그의 `AbstractOAuth2IdentityProvider` 줄로 가른다.

- `Unexpected response from token endpoint … status=401`: 바깥에서 받아 온 시크릿이 틀렸다. IdP 설정의 `Client Secret`을 다시 넣는다.
- `Failed to make identity provider oauth callback: … Connection refused`: Keycloak이 바깥의 토큰 주소에 닿지 못했다. 서버에서 그 주소로 나가는 길을 연다.
- `Wrong issuer from token. Got: … expected: …`: 바깥이 자기라고 적은 주소와 우리가 적은 `Issuer`가 다르다. `Got:` 뒤의 값으로 고친다.
- `token signature validation failed`: 우리가 가진 공개 키로 바깥 토큰의 서명을 확인하지 못했다. `JWKS URL`을 본다.
- `Could not fetch attributes from userinfo endpoint.`: UserInfo의 답에 사람을 가리키는 `sub`가 없다. 카카오에 `https://kapi.kakao.com/v2/user/me`를 적으면 이렇게 된다. Discovery가 채워 준 주소로 되돌린다([18장](/study/keycloak/18-identity-brokering) 4절).
- `Redirection URL contains an error.`: 바깥이 거절해서 돌려보냈다. 같은 줄의 `redirectionUrl` 안에 있는 `error`를 읽는다.

### `An internal server error has occurred`

`내부 서버 오류가 발생했습니다` 네이버처럼 `OAuth v2`로 붙인 곳에서 돌아오다 500이 났다면 로그에서 `id must not be null`을 찾는다. 바깥의 답에서 사람의 ID를 꺼낼 자리를 틀리게 적은 것이다. 네이버라면 `ID Claim`에 `response.id`를 적는다([18장](/study/keycloak/18-identity-brokering) 4절).

### `Access denied when authenticating with …`

`…로 인증할 때 접근 거부됨` 사용자가 바깥의 화면에서 취소하거나 거절했다. 고장이 아니다. 로그인 화면으로 돌아와 있으니 다시 고르면 된다.

### `Missing state parameter in response from identity provider.`

`ID 공급자의 응답에 상태 매개변수가 없습니다.` 우리 로그인 화면에서 시작하지 않고 `…/broker/{alias}/endpoint` 주소를 바로 열었다. 앱의 첫 화면에서 다시 시작한다. `Missing code or error parameter in response from identity provider.`(`ID 공급자의 응답에 코드 또는 오류 매개변수가 없습니다.`)도 돌아온 주소에 있어야 할 값이 빠졌다는 뜻이다.

### `Account already exists`

`계정이 이미 존재합니다` 바깥에서 받은 것과 같은 이메일의 사용자가 이미 있다. 그 계정에 처음 이을 때 한 번 나오는 정상 화면이고, 안내대로 본인임을 확인하면 이어진다([18장](/study/keycloak/18-identity-brokering) 3절). 잘 들어오던 사람들에게 갑자기 나온다면 IdP를 지웠다가 다시 만든 것이다. 그때 연결이 모두 사라졌으므로 한 사람씩 다시 이어야 한다([18장](/study/keycloak/18-identity-brokering) 2절).

### `Federated identity returned by … is already linked to another user.`

`…에서 반환된 연합 ID가 다른 사용자와 이미 연결되어 있습니다.` 그 바깥 계정이 우리 쪽의 다른 사용자에게 이미 이어져 있다. 이메일이 달라서 새 사용자가 따로 만들어졌을 때 생긴다. 새 사용자에게 남긴 자료가 없는지 보고 지운 다음, 원래 계정으로 로그인해 계정 콘솔에서 다시 잇는다([18장](/study/keycloak/18-identity-brokering) 3절).

### `Email domain does not match any domain from the organization`

고객사의 로그인 서버로 온 사람의 이메일이 그 조직에 등록한 도메인이 아니다. 남의 주소를 자기 것이라고 적어 보내는 일을 막으려는 장치다. 조직의 도메인이 빠졌으면 `Domains` 탭에 더하고, 아니라면 고객사에 그 계정의 이메일을 고쳐 달라고 한다([18장](/study/keycloak/18-identity-brokering) 5절).

### `Invalid signature in response from identity provider.`

`ID 공급자의 응답에서 잘못된 서명.` SAML로 이은 고객사가 서명에 쓰는 키를 바꿨다. 등록할 때 옮겨 적은 인증서로는 새 서명을 확인할 수 없다. IdP의 설정에서 `Use metadata descriptor URL`을 켜면 새 인증서를 받아 온다([31장](/study/keycloak/31-capstone) 5절).

### `This identity provider is not configured to allow granting admin roles via mappers.`

`This identity provider is not configured to allow granting admin roles via mappers. A realm administrator must enable the 'allowAdminRoleMapping' setting on this identity provider.`

바깥에서 온 역할을 `manage-users` 같은 관리 역할로 옮기려 했다. 문구는 설정을 켜라고 하지만 켜지 않는다. 켜는 순간 우리 Keycloak의 관리자를 남의 서버가 정하게 된다. 관리 역할은 우리 쪽에서 직접 준다([18장](/study/keycloak/18-identity-brokering) 6절).

### 카카오 화면의 `KOE006`, `KOE205`

카카오가 띄우는 번호다. `KOE006`은 등록하지 않은 주소로 돌려보내 달라고 했다는 뜻이다. 카카오에는 앱의 주소가 아니라 Keycloak의 `Redirect URI`(`…/realms/saessak/broker/kakao/endpoint`)를 등록한다. `KOE205`는 카카오에서 켜지 않은 동의항목을 청한 것이다. `Scopes`에서 빼거나 카카오의 `[동의항목]`에서 켠다([18장](/study/keycloak/18-identity-brokering) 4절). 다른 번호는 [OAuth 스터디 21장](/study/oauth/21-kakao-naver-login)에 있다.

### `Error when trying to connect to LDAP: 'SocketReset'`

콘솔에서 `Test connection`을 눌렀을 때의 알림이다. LDAP 서버에 닿지 못했으니 주소의 포트와 그 사이의 방화벽을 본다. 끝이 `'UnknownHost'`면 서버의 이름을 찾지 못한 것이다. Admin API에는 400과 `SocketReset`, `UnknownHost`로만 온다([17장](/study/keycloak/17-ldap) 2절).

### `Unexpected error when handling authentication request to identity provider.`

`ID 공급자로 인증 요청을 처리하는 중에 예기치 않은 오류가 발생했습니다.` 문구는 바깥 계정 이야기지만, 로그인을 처리하던 코드가 멈추면 어디서든 이 화면이 나온다. 아이디와 비밀번호를 낸 뒤에 보았다면 로그에서 다음 문구를 찾는다.

- `User storage provider LDAPStorageProvider is unavailable. Continuing with other providers for graceful degradation.`: LDAP이 멈췄다. 전에 들어온 적이 있는 LDAP 사용자가 이 화면을 보고, 처음 오는 사람은 `Invalid username or password.`를 본다. LDAP을 되살린다. Keycloak에 직접 만든 사용자는 그동안에도 들어온다([17장](/study/keycloak/17-ldap) 5절).
- `could not ask the member database`: 직접 이은 회원 DB가 답하지 않는다. 이미 옮긴 회원은 그동안에도 들어온다([22장](/study/keycloak/22-custom-user-storage) 6절).
- `duplicate key value violates unique constraint "uk_dykn684sl8up1crfei6eckhd7"`: 확장이 사용자를 만들면서 이미 쓰이는 이메일을 넣었다([22장](/study/keycloak/22-custom-user-storage) 2절).
- `because the return value of "…getAuthenticatorConfig()" is null`: 직접 만든 단계의 설정을 저장한 적이 없다(11절).

### `1 users failed sync! See server log for more details`

LDAP에서 빠뜨린 사람이 있다. 로그에 다음 문구가 있으면 같은 아이디의 사용자가 Keycloak에 이미 있는 것이다.

`User with ID '…' is not updated during sync as he already exists in Keycloak database but is not linked to federation provider '…'`

옛 사용자를 지우고 다시 동기화하면 들어온다. 다만 토큰의 `sub`가 바뀌고 손으로 준 역할도 사라지므로, 앱이 `sub`로 자료를 찾고 있으면 옮길 방법부터 정한다([17장](/study/keycloak/17-ldap) 2절).

### SCIM 요청이 거절될 때

인사 시스템이 받은 상태 코드로 어디까지 준비됐는지 알 수 있다([17장](/study/keycloak/17-ldap) 7절).

- 404: `Realm settings`의 `General` 탭에서 `SCIM API`를 켜지 않았다.
- 401 `Invalid token audience`: 토큰의 `aud`에 `…/realms/saessak/scim/v2`가 없다. `Audience` 매퍼의 `Included Custom Audience`에 적는다.
- 403: `realm-management`의 역할이 없다. 목록은 보이는데 고치기만 403이면 `All Users`에 건 세분화된 권한이 있는지, 그 사람이 고객사의 그룹에 들어 있는지 본다([31장](/study/keycloak/31-capstone) 1, 3절).
- 409 `uniqueness`, `A resource with the same unique attribute already exists`: 같은 아이디나 이메일의 사용자가 이미 있다.

<a id="theme-spi"></a>

## 11. 테마와 확장이 말썽이다

화면의 모양이 이상하거나 넣은 확장이 일하지 않을 때 서버 로그에 남는 문구다. 로그에도 아무것도 없다면 15절의 "파일을 넣었는데 없는 것 같다"를 본다.

### `Failed to find LOGIN theme saessak, using built-in themes`

Realm이 고른 테마가 서버에 없어서 기본 화면을 대신 보여 주고 있다. 로그인은 된다. 이미지로 올린 서버라면 테마의 JAR를 빠뜨린 것이니 넣고 다시 빌드한다([19장](/study/keycloak/19-theme) 7절). 실습처럼 폴더를 이어 쓴다면 컨테이너 안에서 그 폴더가 보이는지부터 본다.

```bash
docker compose exec keycloak ls /opt/keycloak/themes
```

### 로그인 화면이 500이고 로그에 `[in template "login.ftl" …]`이 있다

고친 템플릿에 틀린 줄이 있다. 로그의 `==> realm.farmName  [in template "login.ftl" at line 10, column 11]`에서 화살표 뒤가 틀린 이름이고, 그 뒤가 파일과 줄 번호다. 아무도 로그인하지 못하므로, 먼저 `Realm settings`의 `Themes` 탭에서 기본 테마로 되돌려 놓고 고친다([19장](/study/keycloak/19-theme) 5절).

### `Template not found for name "field.ftl"`

확장에 든 화면이 `keycloak.v2`의 조각을 빌려 쓰는데, Realm의 로그인 테마가 `keycloak.v2`를 물려받지 않았다. 그 화면이 나올 차례에 500이 난다. 테마의 `theme.properties`에 `parent=keycloak.v2`를 적거나, 조각을 빌리지 않고 입력란을 직접 그린다([21장](/study/keycloak/21-custom-authenticator) 3절).

### `A provider JAR was updated since the last build, please rebuild for this to be fully utilized.`

`--optimized`로 띄운 서버가 이렇게 말하고 멈춘다. 이미지를 빌드한 다음에 JAR를 넣은 것이다. Dockerfile에서 JAR를 넣는 `COPY`를 `kc.sh build`보다 앞으로 옮긴다. 순서가 맞는데도 나오면 Docker가 파일의 시각을 바꿔 놓은 것이니, 빌드 앞에 다음 한 줄을 더한다([20장](/study/keycloak/20-spi) 4절, [공식 안내서](https://www.keycloak.org/server/containers)).

```dockerfile
RUN touch -m --date=@1743465600 /opt/keycloak/providers/*
```

숫자는 2025년 4월 1일을 초로 적은 것이다. 빌드할 때마다 같은 시각이 찍히기만 하면 되므로 바꾸지 않아도 된다.

### `Event listeners [event-forwarder] registered, but provider not found`

Realm에는 이 확장을 쓰겠다고 적혀 있는데 서버에 JAR가 없다. 로그인은 그대로 되지만 확장이 하던 일은 멈춰 있다. 이미지에 JAR를 넣고 다시 빌드한다([20장](/study/keycloak/20-spi) 4절). 서버에 없는 리스너를 API로 새로 고르려 하면 400 `Unknown event listener`로 거절된다.

### `Configured StorageProvider … of provider id member-db does not exist`

Realm에는 회원 DB의 연동이 남아 있는데 서버에 JAR가 없다. 이미 옮긴 회원은 평소처럼 들어오고, 옮기지 않은 회원은 맞는 비밀번호를 넣고도 `Invalid username or password.`를 본다. JAR를 넣고 다시 빌드한다. 더 쓰지 않을 연동이라면 `Unlink users`를 누른 다음 연동부터 지우고 JAR를 뺀다([22장](/study/keycloak/22-custom-user-storage) 5절).

### `Failed to send type to …`

이벤트 리스너가 이벤트를 처리하다가 오류를 냈다. Keycloak은 이 오류를 로그에만 적고 넘어가므로 로그인은 된다. 바로 뒤에 이어지는 예외를 읽어 확장을 고친다. 이벤트를 밖으로 보내는 확장이라면 받는 서버가 꺼져 있지 않은지도 본다([20장](/study/keycloak/20-spi) 5절).

### `ClassNotFoundException`, `NoSuchMethodError`, `IncompatibleClassChangeError`

확장이 쓰는 클래스와 서버에 있는 클래스가 맞지 않는다.

- `java.lang.ClassNotFoundException`: 확장이 쓰는 라이브러리가 서버에 없다. 그 라이브러리의 JAR도 `providers`에 함께 넣는다([20장](/study/keycloak/20-spi) 6절).
- `java.lang.IncompatibleClassChangeError`: Keycloak에 이미 있는 라이브러리를 다른 판으로 또 넣었다. `providers`에서 뺀다([20장](/study/keycloak/20-spi) 6절).
- `java.lang.NoSuchMethodError`: 옛 Keycloak에 맞춰 묶은 확장이다. 지금 판으로 다시 컴파일한다([20장](/study/keycloak/20-spi) 7절).

### `Cannot invoke "…AuthenticatorConfigModel.getConfig()" because …`

뒤에 `the return value of "…getAuthenticatorConfig()" is null`이나 `"config" is null`이 온다. 직접 만든 단계를 흐름에 넣고 설정을 한 번도 저장하지 않았다. 입력란에 미리 적혀 있는 값은 저장해야 비로소 생긴다. 흐름에서 그 단계의 톱니를 눌러 `Alias`를 적고 저장하면 바로 풀린다. 코드는 설정이 없을 때도 돌아가게 고친다([21장](/study/keycloak/21-custom-authenticator) 4절).

### `This connection has been closed.`

확장이 모아 둔 DB 연결이 이미 끊겼는데 그대로 내주고 있다. 그 DB가 돌아온 뒤에도 실패가 이어진다. 빌려주기 전에 연결이 살아 있는지 확인하도록 고친다([22장](/study/keycloak/22-custom-user-storage) 6절).

### `prepared transactions are disabled. Hint: Set "max_prepared_transactions" to a nonzero value.`

확장이 쓸 DB를 `--db-kind-…` 옵션으로 하나 더 이었다. Keycloak은 두 DB를 한 트랜잭션으로 묶으려 하는데, PostgreSQL은 거기에 필요한 기능을 처음에 꺼 둔다. PostgreSQL의 설정을 고치거나, 읽기만 하는 확장이라면 연결을 따로 맺는다([22장](/study/keycloak/22-custom-user-storage) 6절).

### `Detected a split package usage which is considered a bad practice`

확장 둘이 같은 패키지 이름을 쓴다. 지금은 그대로 돌아간다. 확장마다 패키지를 `example.saessak.number`, `example.saessak.member`처럼 나누면 사라진다.

### `This SPI is internal and may change without notice`

`KC-SERVICES0047: event-forwarder (example.saessak.EventForwarderFactory) is implementing the internal SPI eventsListener. This SPI is internal and may change without notice`

고장이 아니라 확장이 제대로 읽혔다는 표시다. 판을 올릴 때 이 확장을 다시 확인하라는 뜻이기도 하다([20장](/study/keycloak/20-spi) 4절).

<a id="startup"></a>

## 12. 서버가 뜨지 않는다

띄우자마자 멈췄다면 마지막 몇 줄에 까닭이 있다. 뜨기는 했는데 경고가 남는 경우는 이 절의 끝에 모았다.

### `port is already allocated`, `address already in use`

`Bind for 127.0.0.1:8180 failed: port is already allocated`처럼 나온다. 8180번을 다른 프로그램이 쓰고 있다. 그 프로그램을 끄거나 `compose.yaml`에서 앞쪽 포트 번호를 바꾼다. `Conflict. The container name "/keycloak" is already in use by container`는 앞서 만든 컨테이너가 남아 있다는 뜻이다. `docker start -a keycloak`으로 이어서 쓴다([2장](/study/keycloak/02-quickstart) 1절).

### 아무 말 없이 로그가 끊기고 컨테이너가 꺼진다

메모리를 의심한다. Docker에 준 메모리가 2GB라면 3GB 이상으로 늘린다([2장](/study/keycloak/02-quickstart) 1절).

### `Key material not provided to setup HTTPS.`

``Key material not provided to setup HTTPS. Please configure your keys/certificates, or if HTTPS access is not needed see the `http-enabled` option. If you meant to start the server in development mode, see the `start-dev` command.``

운영 모드(`start`)인데 HTTPS에 쓸 인증서가 없다. 앞의 프록시가 HTTPS를 맡는다면 `--http-enabled=true`와 `--proxy-headers=xforwarded`를 적는다. Keycloak이 직접 맡는다면 `--https-certificate-file`과 `--https-certificate-key-file`에 인증서를 준다. 연습하는 중이면 `start-dev`로 띄운다([23장](/study/keycloak/23-production-config) 1, 4절).

### `hostname is not configured; either configure hostname, or set hostname-strict to false`

바깥에서 부르는 주소를 정하지 않았다. `--hostname=https://auth.saessak.example`처럼 전체 주소를 적는다. 문구가 알려 주는 `hostname-strict=false`로는 풀지 않는다. 그러면 요청에 적힌 이름을 자기 주소로 믿어서, 비밀번호 찾기 메일의 링크까지 남이 바꿀 수 있다([23장](/study/keycloak/23-production-config) 1, 3절).

### `Unknown option: '--proxy'`, `Unknown option: '--hostname-url'`

없어진 옛 옵션이다. 바로 아래의 `Possible solutions:`에 지금의 이름이 나온다. `--proxy=edge`는 `--proxy-headers=xforwarded`와 `--http-enabled=true`로, `--hostname-url`은 `--hostname`으로 바꾼다. 환경 변수 `KC_HOSTNAME_URL`로 적어 두었다면 이 오류 대신 `Hostname v1 options [hostname-url] are still in use, please review your configuration`이라는 경고가 나오고, 값은 쓰이지 않는다. `KC_HOSTNAME`으로 바꾼다([23장](/study/keycloak/23-production-config) 3, 4절).

### `The following build time options have values that differ from what is persisted`

`The following build time options have values that differ from what is persisted - the new values will NOT be used until another build is run: kc.metrics-enabled`

이미지를 만들 때 정해야 하는 옵션을 `start --optimized`에 주었다. 끝에 적힌 옵션을 Dockerfile의 `kc.sh build` 쪽으로 옮기고 이미지를 다시 만든다. 쿠버네티스에서 끝이 `kc.health-enabled`라면 상태 확인을 켜지 않고 만든 이미지를 Operator에 준 것이다([23장](/study/keycloak/23-production-config) 5절).

### `The '--optimized' flag was used for first ever server start.`

`The '--optimized' flag was used for first ever server start. Please don't use this flag for the first startup or use 'kc.sh build' to build the server first.`

한 번도 빌드하지 않은 서버를 `--optimized`로 띄웠다. 공식 이미지를 그대로 쓴다면 이 옵션을 뺀다. 운영이라면 `kc.sh build`를 거친 이미지를 만들어 쓴다([23장](/study/keycloak/23-production-config) 5절).

### 옵션끼리 어긋난다는 문구

뜨기 전에 옵션을 서로 견주다가 멈춘 것이다. 문구에 나온 옵션 가운데 하나를 빼거나 짝을 채운다.

- ``proxy protocol cannot be enabled when using the `proxy-headers` option``: 둘은 서로 다른 구성에서 쓴다. 프록시가 HTTPS를 풀면 `--proxy-headers`만, 풀지 않고 넘기면 `--proxy-protocol-enabled`만 남긴다([23장](/study/keycloak/23-production-config) 4절).
- `Disabled option: '--event-metrics-user-enabled'. Available only when metrics are enabled and feature user-event-metrics is enabled`: 지표부터 켠다. 이미지를 만들 때 `metrics-enabled`를 준다([29장](/study/keycloak/29-events-monitoring) 3절).
- `cache-remote-host available only when feature 'multi-site' or 'clusterless' is set`: 데이터센터 여럿을 잇는 구성의 옵션이다. 클러스터가 하나라면 지운다([24장](/study/keycloak/24-clustering) 5절).
- `cache-embedded-cluster-name: Required when feature 'stateless' is set and embedded Infinispan is enabled.`: `stateless`를 켰으면 `--cache-embedded-cluster-name`에 클러스터마다 다른 이름을 준다([24장](/study/keycloak/24-clustering) 5절).
- `'token-exchange-standard-v2' is an unrecognized feature.`: 기능의 이름이 틀렸다. 표준 토큰 교환은 처음부터 켜져 있으므로 `--features`에서 지운다([13장](/study/keycloak/13-token-exchange) 2절).

### `ERROR: set --spi-storage--member-db--url`

회원 DB를 잇는 확장에 그 DB의 주소를 주지 않았다. `compose.yaml`의 `environment`에 세 줄을 더한다. 더 쓰지 않는 확장이면 `providers`에서 JAR를 뺀다([22장](/study/keycloak/22-custom-user-storage) 3절).

### `password authentication failed for user "…"`

PostgreSQL이 비밀번호를 받아 주지 않았다. 맞게 적었는데도 이렇다면 비밀번호에 `$`가 있는지 본다. Keycloak은 값에 든 `$`를 다른 설정을 끼워 넣는 표시로 읽는다. `KC_DB_PASSWORD` 대신 `KCRAW_DB_PASSWORD`로 주면 적은 그대로 쓴다([23장](/study/keycloak/23-production-config) 2절).

### 떴는데 첫 관리자로 들어가지 못한다

`Invalid username or password.`나 `Invalid user credentials`가 나온다면 관리자가 만들어지지 않았을 수 있다. `KC_BOOTSTRAP_ADMIN_USERNAME`과 `KC_BOOTSTRAP_ADMIN_PASSWORD`는 빈 DB에 처음 닿을 때 한 번만 쓰인다. 나중에 값을 바꿔도 그대로이고, 빈 DB에 `kc.sh import`부터 돌렸어도 그 기회가 지나간다. 서버를 멈추고 `kc.sh bootstrap-admin user`로 만든다([28장](/study/keycloak/28-backup-restore) 4절).

주소를 열었더니 `Local access required`, `You will need local access to create the administrative user.`라고 나온다면 두 값을 주지 않고 띄운 서버다. 같은 명령으로 만든다.

### 떴지만 경고가 남는다

여러 경고 가운데 하나는 꼭 고친다.

`Usage of the default value for the db option in the production profile is deprecated. Please explicitly set the db instead.`

DB를 정하지 않아 컨테이너 안의 파일에 저장하고 있다. 컨테이너를 지우면 사용자까지 사라진다. `--db=postgres`와 주소를 적는다. 이미지를 만들 때 이미 적었다면 띄우는 명령에서 `--optimized`를 빼먹은 것이다([23장](/study/keycloak/23-production-config) 1, 5절).

다음 넷은 고장이 아니다.

- `Changes detected in configuration. Updating the server image.`: 옵션이 바뀌어 다시 빌드하고 있다. 띄울 때마다 나오면 `--optimized`로 띄울 이미지를 만든다([23장](/study/keycloak/23-production-config) 5절).
- `Deprecated features identity-brokering-api:v1, twitter-broker:v1 enabled by default.`: 처음부터 켜져 있는 기능 가운데 없어질 것을 알려 준다. 쓰지 않으면 할 일이 없다.
- ``The option `shouldAttachRoute` is deprecated and will be removed in a future release.``: 그대로 두어도 된다. 없애는 옵션은 [24장](/study/keycloak/24-clustering) 4절에 있다.
- `Client 'farm-web' in the realm 'saessak' has 'Full scope allowed' switch enabled. This client switch is deprecated and will be removed in the future.`: 지금은 그대로 된다. 27로 올리기 전에 필요한 역할을 먼저 더하고 스위치를 끈다([8장](/study/keycloak/08-roles-groups) 5절, [30장](/study/keycloak/30-upgrade) 6절).

<a id="proxy-cluster"></a>

## 13. 프록시와 클러스터 뒤에서만 이상하다

Keycloak에 바로 붙으면 되는데 바깥에서 들어오면 안 되거나, 될 때와 안 될 때가 섞이는 경우다.

### `Likely misconfiguration detected.`

서버를 띄울 때 나오는 경고다. 뒤에 붙은 말이 까닭이다([23장](/study/keycloak/23-production-config) 3, 4절).

- ``Likely misconfiguration detected. When using an edge proxy, you must use `proxy-headers`.``: 프록시가 HTTPS를 풀고 HTTP로 넘기는데 Keycloak은 원래 HTTPS였다는 것을 모른다. `--proxy-headers=xforwarded`를 적고, 프록시가 `X-Forwarded-Proto`, `X-Forwarded-For`, `X-Forwarded-Host`를 새로 적어 보내게 한다.
- ``Likely misconfiguration detected. With HTTPS not enabled, `proxy-headers` unset, and a non-URL `hostname`, the server is running in an insecure context.``: 위와 같이 고치고, `--hostname`에도 이름만이 아니라 `https://`부터 적는다.
- ``Likely misconfiguration detected. `hostname` is configured to use HTTP instead of HTTPS``: `--hostname`이 `http://`로 시작한다. `https://`로 고친다.

이 경고를 두고 넘어가면 로그인은 되는데 계정 콘솔만 `{"error":"Invalid origin"}`으로 열리지 않는다. 이벤트에 남는 IP도 모두 프록시의 것이 된다.

### `Non-secure context detected`

`Non-secure context detected; cookies are not secured, and will not be available in cross-origin POST requests.`

요청이 HTTP로 왔다고 보고 쿠키의 보호를 낮췄다. 여기서도 뒤에 붙은 말을 본다.

- `This is likely due to the proxy not being trusted.`: 프록시는 헤더를 보냈는데 Keycloak이 믿지 않는다. `--proxy-headers`를 적었는지, `--proxy-trusted-addresses`에 그 프록시가 있는지 본다.
- `Please review your proxy settings as the request appears to have originated from a proxy.`: Keycloak이 믿는 프록시인데, 적어 보낸 `X-Forwarded-Proto`가 `https`가 아니다. 프록시의 설정을 고친다.
- `Please review whether this direct HTTP usage is expected.`: 프록시 없이 HTTP로 바로 열었다. 시험하는 중이 아니라면 HTTPS로 연다.

### 로그인 화면 대신 `502 Bad Gateway`가 나온다

모든 앱에서 그렇다면 프록시가 Keycloak에 닿지 못한 것이다. 프록시에 적은 주소와 포트부터 본다([23장](/study/keycloak/23-production-config) 4절).

한 앱에서만 그렇다면 응답의 헤더가 프록시가 받아 주는 크기를 넘었을 수 있다. nginx의 로그에는 `upstream sent too big header while reading response header from upstream`이라고 남는다. Keycloak은 로그인 화면을 줄 때 앱이 보낸 요청의 내용을 `KC_RESTART`라는 쿠키에 담아 함께 보낸다. 그래서 앱이 `state`를 길게 쓰면 이 쿠키도 길어진다. 실습에서 잰 헤더는 2.1KB였는데, `state`를 1,500자로 늘리자 4.7KB가 됐다. nginx가 헤더를 받는 칸은 [기본이 4KB나 8KB](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_buffer_size)이므로 `proxy_buffer_size`를 늘린다.

### `Bootstrap in progress. Retry in 12 seconds.`

503이다. 막 뜬 서버가 DB를 준비하고 있다. 고장이 아니므로 다시 끄지 말고 기다린다. 사용자가 이 말을 봤다면 로드밸런서가 포트만 보고 요청을 보낸 것이다. 관리 포트 9000의 `/health/ready`를 보게 고친다([23장](/study/keycloak/23-production-config) 5절). 로그에는 다음 줄이 남는다.

`Request received during bootstrapping, returning a 503 error. Use the readiness health endpoint to ensure the service is ready before forwarding requests to the service.`

### `/health/ready`가 503이다

모든 노드가 503이면 DB와 그 연결을 본다. 14절에 있다. 한 노드만 503이면 그 노드의 로그에서 `Split-brain detected for cluster 'ISPN'.`을 찾는다. 노드끼리 연락이 끊겨 갈라졌고, 그 노드가 스스로 물러난 것이다. 노드 사이의 7800과 57800 포트를 열면 다시 합쳐진다([24장](/study/keycloak/24-clustering) 6절).

주소가 아예 열리지 않으면 상태 확인을 켜지 않고 만든 이미지이거나, 9000이 아니라 사용자가 쓰는 포트로 물은 것이다([23장](/study/keycloak/23-production-config) 5절). `/lb-check`가 404인 것은 정상이다. 데이터센터를 둘 쓰는 구성에서만 생기는 주소다([24장](/study/keycloak/24-clustering) 5절).

### 바꾼 설정이 나왔다 안 나왔다 한다

노드들이 묶이지 않아서 저마다 옛 설정의 사본을 들고 있다. 로그에서 `ISPN000094: Received new cluster view for channel ISPN:`으로 시작하는 줄을 찾아, 괄호 안의 수가 띄운 대수와 같은지 본다. 다르면 모두 같은 DB를 보는지, 7800과 57800 포트가 열렸는지 확인한다([24장](/study/keycloak/24-clustering) 3, 6절).

<a id="db-upgrade"></a>

## 14. DB, 백업, 업그레이드에서 막힌다

DB에 닿지 못하거나, 들여오기와 판 올리기가 뜻대로 끝나지 않았을 때다.

### 로그인 화면은 뜨는데 비밀번호를 내면 500이 나온다

화면에 `{"error":"unknown_error","error_description":"For more on this error consult the server log."}`가 나오고 토큰 갱신도 같은 답이라면 DB가 멈췄는지 본다. 로그인 화면은 메모리에 있는 설정으로 열리므로, 화면이 뜬다고 괜찮은 것이 아니다. 이때 관리 포트의 `/health/ready`는 503이고 `/health/live`는 200이다. Keycloak을 다시 시작하지 말고 DB를 되살린다. DB가 돌아오면 Keycloak은 손대지 않아도 이어진다([24장](/study/keycloak/24-clustering) 6절).

### `Sorry, acquisition timeout!`, `sorry, too many clients already`

DB 연결이 모자란다. 앞의 것은 Keycloak이 가진 연결이 모두 나가 있어 기다리다 포기했다는 뜻이다. 뒤의 것과 `remaining connection slots are reserved for roles with the SUPERUSER attribute`는 PostgreSQL이 새 연결을 받지 않은 것이다. Keycloak은 한 대가 100개까지 열고 PostgreSQL은 모두 합쳐 100개까지 받는 것이 기본이라, 두 대만 돼도 바쁠 때 넘친다. `--db-pool-max-size`에 대수를 곱한 값이 `max_connections`보다 작게 맞춘다([26장](/study/keycloak/26-database-performance) 2절).

사람이 몰리지 않았는데 앞의 문구가 이어진다면 직접 만든 확장을 의심한다. 바깥의 답을 기다리는 확장은 그동안 연결을 하나씩 쥐고 놓지 않는다([22장](/study/keycloak/22-custom-user-storage) 6절).

### `Slow query took …`

정해 둔 시간보다 오래 걸린 SQL이다. 기본은 10초이고 `--db-log-slow-queries-threshold`로 바꾼다. 인덱스부터 더하지 말고, 그 SQL이 DB에서 왜 느린지 실행 계획으로 확인한다([26장](/study/keycloak/26-database-performance) 4절).

### `Realm 'saessak' already exists. Import skipped`

아무것도 들여오지 않고 끝났다. 같은 이름의 Realm이 있으면 건너뛰는 것이 `--import-realm`, `--override false`, 쿠버네티스의 `KeycloakRealmImport`가 함께 지키는 규칙이다. 고친 파일을 다시 적용해도 반영되지 않는다. 두고두고 바꿀 설정은 Terraform으로 옮긴다([25장](/study/keycloak/25-kubernetes-operator) 4절, [28장](/study/keycloak/28-backup-restore) 3절).

### `Realm 'saessak' already exists. Removing it before import`

::: warning 있던 Realm을 지우고 다시 만드는 중이다
`kc.sh import`에 `--override false`를 붙이지 않으면 이렇게 된다. 파일에 사용자가 들어 있지 않았다면 회원이 모두 사라진다. 운영 DB에서 이 줄을 보았으면 서버를 모두 멈추고 DB 백업으로 되살린다([28장](/study/keycloak/28-backup-restore) 3, 5절).
:::

### `Property '--users' can be used only when exporting to a directory`

`Property '--users' can be used only when exporting to a directory, or value set to 'same_file' when exporting to a file.`

파일 하나(`--file`)로 내보내면서 `--users`를 다르게 적었다. `--users same_file`로 바꾸거나 `--dir`로 폴더에 내보낸다. `Only one of the --dir or --file options can be specified.`와 `Must specify either --dir or --file options.`는 둘 가운데 하나만 적으라는 말이다([28장](/study/keycloak/28-backup-restore) 3절).

### `Rolling Update is not available.`

`Rolling Update is not available. 'keycloak.version' is incompatible: 26.7.5 -> 26.8.4.`

한 대씩 바꿔서는 올릴 수 없는 길이다. 모두 멈추고 올린다. 작은따옴표 안이 까닭이고, `feature-compatibility`로 시작하면 두 이미지에 켜 둔 기능이 다르다는 뜻이다. `'database.db' is incompatible: dev-file -> postgres`라면 판이 아니라 명령이 틀린 것이니, `--optimized`를 붙여 다시 묻는다([30장](/study/keycloak/30-upgrade) 4절).

### `Possibly incorrect state of migration.`

`Possibly incorrect state of migration. You are trying to run server version '26.7.5' against database, which was already migrated to newer version '26.8.4'.`

새 판이 이미 고친 DB에 옛 판의 서버를 붙였다. 뜨기는 하지만 `column "organization_id" does not exist` 같은 오류가 이어지고, 그동안 적은 자료도 어긋난다. 바로 멈춘다. 옛 판으로 돌아가려면 올리기 직전의 백업으로 DB까지 되돌려야 한다([30장](/study/keycloak/30-upgrade) 5절).

<a id="silent"></a>

## 15. 오류가 없는데 뜻대로 되지 않는다

요청은 성공했고 로그도 조용한데 결과만 다르다. Keycloak이 모르는 값을 말없이 버렸거나, 만들기만 하고 쓰겠다고 정하지 않은 경우가 많다. 상태 코드로는 드러나지 않으므로 바꾼 것을 다시 읽어 보고, 로그인도 한 번 직접 해 본다.

### 저장했는데 그대로다

모두 201이나 204를 받은 뒤에 벌어지는 일이다.

- 사용자 속성이 남지 않는다: 선언하지 않은 이름은 버려진다. `Realm settings`의 `User profile` 탭에서 먼저 만든다([7장](/study/keycloak/07-users-credentials) 1절).
- `Default`로 붙인 스코프가 `Optional`에 그대로 있다: API로 옮길 때는 `optional-client-scopes`에서 먼저 떼야 한다([6장](/study/keycloak/06-service-account) 3절).
- 스코프를 붙였는데 목록에 없다: SAML용 스코프를 OIDC 클라이언트에 붙였거나 그 반대다. Admin API는 성공이라고 답한다([31장](/study/keycloak/31-capstone) 확인 문제 1).
- 필수 작업을 묻지 않는다: `requiredActions`에 적은 이름이 틀리면 목록에 들어가지 않는다. 꺼져 있는 작업이면 목록에는 남지만 묻지 않는다([7장](/study/keycloak/07-users-credentials) 5절).
- 앱에 따로 묶은 흐름이 풀리지 않는다: `authenticationFlowBindingOverrides`에 빈 객체(`{}`)를 보내면 아무 일도 없다. `{"browser": ""}`를 보낸다([14장](/study/keycloak/14-auth-flow) 5절).
- Passkey가 켜지지 않는다: `webAuthnPolicyPasswordlessPasskeysEnabled` 하나만 담아 Realm을 `PUT`하면 버려진다. `kcadm.sh update`에 `-s`로 주거나, Realm 전체를 읽어 고쳐 보낸다([16장](/study/keycloak/16-mfa-passkey) 3절).
- 완전히 잠긴 계정이 풀리지 않는다: 잠금을 푸는 `DELETE`는 틀린 횟수만 지운다. 사용자의 `enabled`를 `true`로 바꾼다([15장](/study/keycloak/15-password-policy) 6절).
- SCIM으로 만든 사용자가 꺼져 있다: 요청에 `active`를 빠뜨렸다([17장](/study/keycloak/17-ldap) 7절).
- `resource`나 `actor_token`을 보냈는데 토큰이 그대로다: 26.8에서는 꺼져 있는 기능이라 말없이 무시한다. 받은 토큰을 열어 확인한다([OAuth 스터디 28장](/study/oauth/28-ai-agents)).

### 한 값만 고쳤는데 다른 값이 사라졌다

되돌리기 어려운 것이 많다. 손대기 전에 무엇이 함께 지워지는지부터 본다.

- 이메일과 이름이 지워졌다: 사용자를 `PUT`하면서 `attributes`만 담았다. 먼저 `GET`으로 읽고, 고칠 값만 바꿔 전체를 보낸다([7장](/study/keycloak/07-users-credentials) 1절).
- 서비스 계정에 준 역할이 없어졌다: `Service account roles`를 껐다 켰다. 잠시 막을 때는 클라이언트의 `Enabled`를 끈다([6장](/study/keycloak/06-service-account) 2절).
- 자원과 정책이 모두 없어졌다: `Authorization`을 껐다. 다시 켜도 돌아오지 않으므로 끄기 전에 내보내 둔다([11장](/study/keycloak/11-authorization-services) 2절).
- 바깥 계정의 연결이 모두 끊겼다: IdP를 지웠다가 다시 만들었다. 지우지 말고 있는 것을 고친다([18장](/study/keycloak/18-identity-brokering) 2절).
- 서버의 설정이 지워졌다: Terraform 코드에서 블록을 뺐다. 적용하기 전에 plan의 `destroy`가 0인지 본다([27장](/study/keycloak/27-admin-api) 5절).
- 회사 명부의 계정까지 지워졌다: LDAP을 `WRITABLE`로 잇고 Keycloak에서 사용자를 지웠다. `READ_ONLY`로 둔다([17장](/study/keycloak/17-ldap) 3절).
- 연동을 지웠더니 사용자도 없어졌다: 그 저장소에 연결된 사용자는 함께 지워진다. `Unlink users`를 먼저 누른다([22장](/study/keycloak/22-custom-user-storage) 5절).

### 인증 흐름을 고쳤는데 달라지지 않는다

위에서부터 차례로 본다([14장](/study/keycloak/14-auth-flow) 2~5절).

1. 만들기만 하고 묶지 않았다. `Action`의 `Bind flow`로 묶는다.
2. 새로 넣은 단계의 실행 조건이 `Disabled`다. 넣은 다음에는 꼭 바꾼다.
3. `Required`와 같은 층에 `Alternative`로 넣었다. 이런 단계는 실행되지 않는다. 이때만은 로그에 `REQUIRED and ALTERNATIVE elements at same level!`이 남는다.
4. 이미 로그인한 브라우저로 시험했다. 쿠키가 있으면 고친 자리까지 내려가지 않는다. 시크릿 창으로 시험하고, 들어와 있는 사람은 세션을 끊는다.
5. 다른 문으로 들어왔다. 비밀번호 찾기, 바깥 계정, 비밀번호를 바로 보내 받는 토큰은 `browser` 흐름을 지나지 않는다.
6. 직접 만든 단계가 준비되지 않은 사람을 그냥 보낸다. Factory의 `isUserSetupAllowed`가 `true`인데 시킬 필수 작업을 달지 않으면 그렇다([21장](/study/keycloak/21-custom-authenticator) 5절).

### 규칙을 새로 정했는데 전부터 있던 사람은 그대로다

규칙은 대개 그 뒤에 새로 만드는 것에만 걸린다.

- 비밀번호 정책: 비밀번호를 새로 정할 때만 본다. 있던 사람에게는 `Update Password`를 달아 준다([15장](/study/keycloak/15-password-policy) 2절).
- 필수 작업의 `Set as default action`: 그 뒤에 만든 사용자에게만 달린다([7장](/study/keycloak/07-users-credentials) 5절).
- `Default groups`: 그 뒤에 만든 사용자만 그룹에 들어간다([8장](/study/keycloak/08-roles-groups) 2절).
- OTP 정책: 이미 등록한 사람은 등록할 때의 값으로 계속 계산한다([16장](/study/keycloak/16-mfa-passkey) 2절).

### 토큰에 있어야 할 값이 없다

앱을 건드리기 전에 `Clients`에서 그 앱을 열고 `Client scopes` 탭의 `Evaluate`에서 사람을 골라 본다. 어디서 빠졌는지가 여기서 드러난다([9장](/study/keycloak/09-client-scope-mapper) 7절).

- 스코프를 붙이지 않았거나, `Optional`로 붙이고 요청의 `scope`에 적지 않았다.
- 매퍼의 `Add to access token`이 꺼져 있다. ID 토큰, UserInfo, 인트로스펙션은 스위치가 저마다 따로다([9장](/study/keycloak/09-client-scope-mapper) 4절).
- `Full scope allowed`를 끄고 그 역할을 앱의 전용 스코프에 더하지 않았다. 역할이 빠지면 `aud`의 이름도 함께 빠진다([8장](/study/keycloak/08-roles-groups) 5절).
- 스코프에 역할을 매달았는데 그 사람에게 그 역할이 없다. 스코프만 말없이 빠지므로 앱은 응답의 `scope`를 확인한다([9장](/study/keycloak/09-client-scope-mapper) 1절).

### 막았다고 여겼는데 들어온다

가장 위험한데 알아채기도 어렵다. 바꾼 다음에는 막혀야 할 사람으로 직접 들어가 본다.

- 높은 인증 등급을 청했는데 그냥 들어온다: `acr_values`는 부탁일 뿐이다. 앱이 돌아온 `acr`을 확인한다([16장](/study/keycloak/16-mfa-passkey) 6절).
- 비밀번호를 바꿨는데 다른 기기가 그대로다: 열려 있는 세션까지 끊어야 한다([10장](/study/keycloak/10-sessions-tokens) 6절).
- 껐던 계정을 다시 켜니 옛 토큰이 통한다: 끌 때 `Sessions` 탭의 `Logout all sessions`까지 누른다. `Not Before`를 `Clear`로 지웠을 때도 옛 토큰이 되살아난다([10장](/study/keycloak/10-sessions-tokens) 6절).
- 바깥에서 거둔 역할이 우리 쪽에 남아 있다: 매퍼의 `Sync mode override`를 `Force`로 바꾼다. 새로 준 역할이 들어오지 않는 것도 같은 까닭이다([18장](/study/keycloak/18-identity-brokering) 6절).
- 고객사의 로그인 서버로 보내기로 했는데 비밀번호를 묻는다: 그 사람이 우리 쪽 비밀번호를 만들어 두었다. 바깥 로그인만 쓰기로 했다면 지운다([18장](/study/keycloak/18-identity-brokering) 5절).
- 비밀번호를 바꿨는데 옛것도 통한다: 사용자에게 회원 DB의 연결이 남아 있으면 Keycloak은 거기에도 묻는다. 옮길 때와 비밀번호를 바꿀 때 연결을 지우게 한다([22장](/study/keycloak/22-custom-user-storage) 3절).
- 지운 회원이 다시 들어온다: 회원 DB에 남아 있어서 처음 온 사람으로 또 옮겨졌다. 회원 DB를 떼어 내기 전에는 지우지 말고 끈다([22장](/study/keycloak/22-custom-user-storage) 4절).
- LDAP에서 지운 사람이 계속 쓴다: 동기화로는 사라지지 않고 캐시가 끝나야 막힌다. `Cache policy`에 수명을 정하고, 급하면 Keycloak에서도 끈다([17장](/study/keycloak/17-ldap) 5절).
- 되살린 서버에서 끊어 둔 계정이 다시 들어온다: 백업을 뜬 뒤에 끊은 것은 모두 되살아난다. 하나씩 다시 끊는다([28장](/study/keycloak/28-backup-restore) 5절).

### 목록이 비었거나 모자란다

- 사용자가 100명에서 끊긴다: `GET /users`는 `max`를 적지 않으면 100명까지만 준다([27장](/study/keycloak/27-admin-api) 4절).
- 200인데 0명이다: `query-users` 역할만으로는 사람이 보이지 않는다. `view-users`를 준다([6장](/study/keycloak/06-service-account) 3절).
- 스크립트가 한 명이라고 센다: `curl`은 401을 받고도 성공으로 끝나고, 오류 본문을 `jq length`로 세면 1이다. `curl`에 `-f`를 붙인다([27장](/study/keycloak/27-admin-api) 4절).
- LDAP 동기화가 `0 imported users, 0 updated users`로 끝난다: LDAP에 닿지 못했을 때도 이렇게 끝난다. 로그에서 `Could not query server using DN`을 찾는다.
- LDAP의 몇 사람만 보이지 않는다: `Search scope`가 `One Level`이면 `Users DN` 바로 아래만 찾는다. 가지가 더 있으면 `Subtree`로 바꾼다([17장](/study/keycloak/17-ldap) 2절).
- `Events`가 비어 있다: 이벤트 저장은 처음에 꺼져 있다. 켜기 전에 있었던 일은 서버 로그의 실패 기록에서만 찾을 수 있다([29장](/study/keycloak/29-events-monitoring) 1절).
- 로그인 알림이 한 번도 울리지 않는다: 옛 글에 나오는 지표 `keycloak_logins_total`은 이제 없다. `keycloak_user_events_total`을 쓴다([29장](/study/keycloak/29-events-monitoring) 3절).

### 로그인이 기대와 다르게 움직인다

- 로그인 유지를 골랐는데 30분 뒤에 풀린다: `Remember me`만 켜면 쿠키만 오래 남고 세션은 그대로 끝난다. `Sessions` 탭에 새로 생긴 두 칸도 적는다([10장](/study/keycloak/10-sessions-tokens) 4절).
- `kc_idp_hint`를 붙였는데 로그인 화면이 그대로 나온다: 그 `Alias`의 IdP가 없으면 말없이 무시한다. 글자를 맞춘다([18장](/study/keycloak/18-identity-brokering) 2절).
- 새 판의 단추가 보이지 않는다: 테마에 복사해 둔 `login.ftl`은 복사한 날에 멈춰 있다. 새 원본과 견줘 다시 만든다([19장](/study/keycloak/19-theme) 5절).
- 고친 색이 나오지 않는다: 운영 모드는 압축해 둔 CSS를 다시 시작해도 버리지 않는다. 서버의 `data/tmp/kc-gzip-cache`를 지운다. 그래도 옛 색이면 브라우저에 남은 것이니 CSS 파일의 이름을 바꾼다([19장](/study/keycloak/19-theme) 7절).

### 파일을 넣었는데 없는 것 같다

- 이어 둔 폴더가 컨테이너 안에서 비어 있다: `compose.yaml`에 `./themes`나 `./providers`를 적었고 Docker도 아무 말이 없는데, `docker compose exec keycloak ls /opt/keycloak/themes`로 보면 빈 폴더다. Docker가 볼 수 없는 자리의 폴더를 이은 것이다. 맥에서 가상 머신으로 도는 Docker는 정해 둔 폴더만 보여 주고, 보통 홈 폴더 아래가 거기에 든다. 실습 폴더를 홈 폴더 아래로 옮기고 다시 띄운다.
- 넣은 확장이 목록에 나오지 않는다: JAR 안에 있는 `META-INF/services` 폴더의 파일 이름을 본다. 한 글자만 틀려도 말없이 지나친다([20장](/study/keycloak/20-spi) 4절).
- 화면에 문구 대신 `employeeNumberWrong` 같은 이름이 나온다: 확장이 그 이름으로 문구를 찾았는데 없다. JAR 안의 `theme-resources/messages` 폴더에 언어마다 문구 파일을 넣는다([21장](/study/keycloak/21-custom-authenticator) 3절).
- 고친 `KeycloakRealmImport`가 반영되지 않는다: Realm이 이미 있으면 아무것도 하지 않는다. 처음 한 번만 쓰는 것이다([25장](/study/keycloak/25-kubernetes-operator) 4절).

### 서버가 다른 설정으로 돌고 있다

- 설정 파일을 고쳤는데 그대로다: 같은 옵션이 환경 변수에도 있으면 그쪽이 이긴다. `kc.sh show-config`가 값마다 어디서 왔는지 알려 준다([23장](/study/keycloak/23-production-config) 2절).
- DB가 `dev-file`로 바뀌고 상태 확인이 꺼졌다: 띄우는 명령에서 `--optimized`를 빼먹었다([23장](/study/keycloak/23-production-config) 5절).
- DB가 멈췄는데 `/health/ready`가 200이다: 지표를 함께 켜지 않은 이미지는 DB를 확인하지 않는다. `metrics-enabled`도 켜서 다시 만든다([23장](/study/keycloak/23-production-config) 5절).
- 들여온 Realm 대신 옛 설정이 나온다: `kc.sh import`는 떠 있는 서버에 알리지 않는다. 서버를 모두 멈추고 돌린 다음 띄운다([28장](/study/keycloak/28-backup-restore) 3절).
- 옮겨 온 뒤로 서비스 계정만 403을 받는다: `--users skip`으로 내보내면 서비스 계정에 준 역할까지 빠진다([28장](/study/keycloak/28-backup-restore) 4절).
- 시간을 적은 정책이 엉뚱한 때 열린다: `Time` 정책은 서버의 시간대로 따지고, 컨테이너는 대개 UTC로 돈다([11장](/study/keycloak/11-authorization-services) 3절).
- LDAP 주소를 둘 적었는데 하나만 쓴다: 빈칸으로 나눠 적는다. 쉼표를 쓰면 앞의 주소가 버려지기도 한다([17장](/study/keycloak/17-ldap) 5절).
