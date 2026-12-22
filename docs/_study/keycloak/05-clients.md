---
title: "클라이언트: 앱 등록하기"
description: "새싹농장 웹을 Keycloak에 등록하면서 비밀을 지킬 수 있는 앱인지, 어떤 흐름을 켤지, 어디로 돌려보낼지 정한다. 미리 만들어진 클라이언트와 자동 등록, 클라이언트 정책까지 이어진다."
date: 2026-12-22
tags: [Keycloak, 클라이언트, PKCE, redirect URI]
prev: /study/keycloak/04-realm-organizations
next: /study/keycloak/06-service-account
---

# 클라이언트: 앱 등록하기

::: info 학습 목표
- 앱이 도는 곳과 하는 일을 보고 `Client authentication`과 켤 흐름을 고를 수 있다.
- PKCE를 요구하기 전과 뒤의 응답을 비교하고, 왜 따로 켜야 하는지 설명할 수 있다.
- `Invalid parameter: redirect_uri` 오류의 원인을 로그에서 찾아 고칠 수 있다.
- 내장 클라이언트를 껐을 때 무엇이 멈추는지 설명할 수 있다.
- 앱이 스스로 등록하는 길을 열고, 모든 앱이 지킬 규칙을 클라이언트 정책으로 걸 수 있다.
:::

::: tip 시작하기 전에
기밀 클라이언트와 공개 클라이언트의 차이는 [OAuth 스터디 5장](/study/oauth/05-roles-and-terms)에, PKCE는 [7장](/study/oauth/07-pkce)에 있다. 실습은 `python3 realm.py saessak`으로 만든 처음 모습의 Realm에서 시작한다.
:::

새싹농장 웹에 로그인 단추가 생겼다. 이제 이 단추가 `saessak`의 로그인 화면으로 이어져야 하는데, Keycloak은 모르는 앱의 요청을 받지 않는다. 그래서 앱을 클라이언트로 먼저 등록한다.

등록 화면을 열면 칸과 스위치가 스무 개쯤 나온다. 하나씩 뜻을 찾아보기 시작하면 끝이 없지만, 앱을 앞에 놓고 보면 정할 것은 셋이다. 이 앱은 비밀을 지킬 수 있는가. 토큰을 어떤 길로 받는가. 로그인이 끝난 사람을 어디로 돌려보내는가. 새싹농장 웹을 등록하면서 이 물음에 답이 되는 칸만 차례로 채워 보자.

실습 Realm에는 `farm-web`이 이미 있다. 손으로 따라 해 보려면 `Client ID`만 `farm-web-2`처럼 다르게 적으면 된다.

## 1. 무엇을 정해야 하나

`Clients` 화면에서 `Create client`를 누르면 세 단계가 차례로 나온다.

첫 단계 `General settings`는 이름을 짓는 자리다. `Client type`은 `OpenID Connect` 그대로 둔다. 다른 선택지인 `SAML`은 회사 시스템에서 오래 써 온 로그인 규격으로, [12장](/study/keycloak/12-saml)에서 다룬다. `Client ID`에는 `farm-web`을 적는다. 앱이 요청마다 `client_id`로 대는 이름이라 코드에 쓰기 좋은 영문으로 짓는다. 사용자에게 보일 이름은 `Name`에 따로 적는다. 동의 화면과 계정 콘솔에는 이쪽의 "새싹농장 웹"이 나온다.

둘째 단계 `Capability config`에서 앞의 두 물음에 답하고, 셋째 단계 `Login settings`에서 돌아올 주소를 적는다. 새싹농장 웹은 회사 서버에서 돌고 사람이 로그인해서 쓰는 앱이므로, 둘째 단계를 다음과 같이 채웠다.

![클라이언트를 만드는 둘째 단계에서 Client authentication, Standard flow, Require PKCE를 켠 화면](/images/study-keycloak/05-create-capability-light.png)
![클라이언트를 만드는 둘째 단계에서 Client authentication, Standard flow, Require PKCE를 켠 화면](/images/study-keycloak/05-create-capability-dark.png)

켠 것은 셋뿐이다. 왜 이 셋인지 위에서부터 살펴본다.

## 2. 비밀을 지킬 수 있는 앱인가

맨 위의 `Client authentication`이 첫 갈림길이다. 이 앱에는 자기가 누구인지 증명할 비밀을 숨겨 둘 곳이 있는가? 새싹농장 웹은 시크릿을 회사 서버에 둘 수 있으니 켠다. 이렇게 켠 앱이 기밀 클라이언트이고, 끈 앱이 공개 클라이언트다. 휴대폰 앱과 브라우저에서만 도는 앱은 시크릿을 넣어도 프로그램과 함께 사용자의 손에 넘어가므로 끈다.

켜고 저장하면 `Credentials` 탭이 생기고, 그 안에 Keycloak이 만든 시크릿이 들어 있다. 앱은 코드를 토큰으로 바꿀 때마다 이 값을 함께 내서 자기가 새싹농장 웹임을 보인다. 실습에서 시크릿을 빼고 이름만 대자 바로 거절됐다.

```http
HTTP/1.1 401 Unauthorized
Content-Type: application/json

{"error":"unauthorized_client","error_description":"Invalid client or Invalid client credentials"}
```

등록 화면에서 이 스위치는 꺼진 채로 나온다. 서버에서 도는 앱인데 그냥 넘어가면 시크릿 없이 이름만 대고 토큰을 받는 앱이 되므로, 가장 먼저 확인한다. 시크릿 대신 서명이나 인증서로 증명하는 법은 [6장](/study/keycloak/06-service-account)에서 다룬다.

### 이름이 비슷한 Authorization

바로 아래에 `Authorization`이 있다. 앱에 인가를 붙이는 중이니 당연히 켜야 할 것 같지만, 로그인이나 토큰을 받는 일과는 상관없는 스위치다. "이 사람이 3번 밭을 고쳐도 되는가" 같은 판단까지 Keycloak에 맡기는 기능을 이 앱에 붙일지 묻는다. 두 스위치가 묻는 것을 나란히 놓으면 차이가 보인다.

| 스위치 | 묻는 것 | 새싹농장 웹 |
|---|---|---|
| `Client authentication` | 앱이 자기를 증명할 수 있는가 | 켠다 |
| `Authorization` | 자원마다의 판단을 맡길 것인가 | 끈다 |

이 기능은 [11장](/study/keycloak/11-authorization-services)에서 쓴다. 그때까지는 꺼 둔다. 켜서 규칙을 만들어 두었다가 끄면 그 규칙이 경고 없이 모두 지워진다는 것도 기억해 둔다.

### 옛 글의 Access Type

옛 글은 `Access Type`에서 `confidential`, `public`, `bearer-only` 가운데 하나를 고르라고 한다. 지금 콘솔에는 이 칸이 없다. 앞의 둘은 `Client authentication`을 켜고 끄는 것과 같다. `bearer-only`는 로그인은 하지 않고 받은 토큰을 확인만 하는 API를 가리키던 값인데, 26.7에서 [폐기가 예고됐다](https://www.keycloak.org/docs/latest/upgrading/index.html#migrating-to-26-7-0). 실습의 새싹농장 API(`farm-api`)처럼 `Client authentication`은 켜고 흐름은 하나도 켜지 않은 클라이언트가 그 자리를 대신한다.

## 3. 켤 흐름 고르기

`Authentication flow`의 여덟 칸은 이 앱이 토큰을 어떤 길로 받는지 묻는다. 칸의 이름부터 외우기보다 앱이 하려는 일에서 거꾸로 고르는 편이 쉽다.

새싹농장 웹은 민지의 브라우저를 로그인 화면으로 보냈다가 코드를 받아 온다. 인가 코드 흐름이고, 화면의 이름은 `Standard flow`다. 이것 하나면 된다. 키보드가 없는 트랙터 단말기라면 다른 기기에서 로그인하는 `OAuth 2.0 Device Authorization Grant`를, 사람 없이 새벽에 도는 배치라면 `Service account roles`를 켠다. 토큰을 받기만 하는 API에는 아무것도 켜지 않는다.

| 앱 | 비밀을 지키나 | 켤 흐름 | PKCE 요구 |
|---|---|---|---|
| 새싹농장 웹 | 지킨다 | 인가 코드 | 켠다 |
| 새싹농장 앱 | 못 지킨다 | 인가 코드 | 켠다 |
| 트랙터 단말기 | 못 지킨다 | 기기 인증 | 해당 없음 |
| 밭 통계 배치 | 지킨다 | 서비스 계정 | 해당 없음 |
| 새싹농장 API | 지킨다 | 없음 | 해당 없음 |

어느 앱에서도 켜지 않는 칸이 둘 있다. `Implicit flow`는 토큰을 주소에 실어 보내던 옛 방식이고, `Direct access grants`는 앱이 사용자의 비밀번호를 직접 받아 Keycloak에 넘기는 방식이다. 왜 쓰지 않게 됐는지는 [OAuth 스터디 10장](/study/oauth/10-oauth21)에 있다. 새 클라이언트에는 둘 다 꺼져 있으니 그대로 둔다. 나머지 칸은 쓸 일이 생기는 장에서 켠다.

표의 앱을 저마다 따로 등록하는 데도 까닭이 있다. 웹과 배치가 `farm-web` 하나를 나눠 쓰면 이 이름으로 두 흐름이 모두 열린다. 배치 서버에서 시크릿이 새는 날에는 로그인하는 웹까지 함께 멈추고 바꿔야 하고, 기록에는 둘 다 `farm-web`으로 남아 누가 한 일인지 가를 수 없다.

### PKCE는 켜야 요구한다

셋째로 켠 것이 `Require PKCE`다. PKCE는 코드를 요청한 쪽만 그 코드를 토큰으로 바꿀 수 있게 묶어 두는 장치다. Keycloak은 앱이 PKCE를 쓰면 확인해 주지만, 처음 설정으로는 쓰지 않는다고 막지도 않는다.

실습의 `farm-web`은 견줘 보려고 이 스위치를 꺼 두었다. PKCE 없이 로그인해 본다.

```bash
python3 login.py saessak farm-web minji --no-pkce
```

로그인 화면이 나오고, 코드를 토큰으로 바꾸는 요청도 그대로 통과한다. PKCE의 짝인 `code_verifier`가 없는데도 200이다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Authorization: Basic ZmFybS13ZWI6ZmFybS13ZWItc2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code
&code=da21b834-843d-005c-28b5-ca7f5d211821.aMVPRQcFicvB6wqWZFh8xRYJ.9b414299-…
&redirect_uri=http%3A%2F%2Flocalhost%3A8090%2Flogin%2Foauth2%2Fcode%2Fkeycloak

HTTP/1.1 200 OK
Content-Type: application/json

{"access_token":"eyJhbGciOiJSUzI1NiIs…","expires_in":300,"token_type":"Bearer", … }
```

이번에는 `farm-web`의 `Settings` 탭에서 `Require PKCE`를 켠다. 아래에 나타나는 `PKCE Method`는 `S256`으로 채워진다. 저장하고 같은 명령을 다시 돌리면 로그인 화면까지 가지도 못한다.

```http
GET /realms/saessak/protocol/openid-connect/auth
  ?response_type=code
  &client_id=farm-web
  &redirect_uri=http%3A%2F%2Flocalhost%3A8090%2Flogin%2Foauth2%2Fcode%2Fkeycloak
  &scope=openid
  &state=85LlbVcNZDQBO6Cv HTTP/1.1
Host: localhost:8180

HTTP/1.1 302 Found
Location: http://localhost:8090/login/oauth2/code/keycloak
  ?error=invalid_request
  &error_description=Missing+parameter%3A+code_challenge_method
  &state=85LlbVcNZDQBO6Cv
```

로그인 화면을 보여 주기 전에 앱으로 돌려보냈다. 앱이 PKCE를 빠뜨리는 버그가 생겨도 토큰이 나가기 전에 드러난다는 뜻이다. 이미 쓰고 있는 앱에 켤 때는 그 앱의 라이브러리가 PKCE를 보내는지부터 확인한다. 보내지 않는 앱이라면 켜는 순간 아무도 로그인하지 못한다.

::: details Admin API로 켜기
```bash
API=http://localhost:8180/admin/realms/saessak
AUTH="Authorization: Bearer $(python3 realm.py --token)"
ID=$(curl -s "$API/clients?clientId=farm-web" -H "$AUTH" \
  | python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])")
curl -X PUT $API/clients/$ID -H "$AUTH" -H "Content-Type: application/json" \
  -d '{"attributes": {"pkce.code.challenge.method": "S256"}}'
```

주소에 쓰는 ID는 `farm-web`이 아니라 Keycloak이 매긴 내부 번호다. 다시 끄려면 값을 빈 글자(`""`)로 보낸다.
:::

앱마다 이 스위치를 켜고 다니면 언젠가 하나를 빠뜨린다. 모든 앱에 한 번에 거는 방법은 7절에 있다.

## 4. 돌아올 주소와 Web origins

마지막 단계에는 주소를 적는 칸이 다섯 개 나온다. 꼭 적어야 하는 것은 가운데의 `Valid redirect URIs`다.

![클라이언트를 만드는 셋째 단계에 콜백 주소와 로그아웃 뒤에 돌아올 주소를 적은 화면](/images/study-keycloak/05-create-login-settings-light.png)
![클라이언트를 만드는 셋째 단계에 콜백 주소와 로그아웃 뒤에 돌아올 주소를 적은 화면](/images/study-keycloak/05-create-login-settings-dark.png)

로그인이 끝나면 Keycloak은 브라우저를 앱으로 돌려보내면서 주소 뒤에 코드를 붙인다. 아무 주소로나 보내 주면 코드도 아무에게나 간다. 그래서 돌려보내도 되는 주소를 미리 적어 두고, 요청의 `redirect_uri`가 이 목록에 있을 때만 보낸다. Spring Security를 쓰는 새싹농장 웹이라면 콜백 주소는 `https://farm.saessak.example/login/oauth2/code/keycloak`이다.

### 글자 하나까지 같아야 한다

얼마나 정확히 견주는지 실습에서 확인해 봤다. `https://farm.saessak.example/callback` 하나만 등록해 두고, 조금씩 다른 주소로 로그인을 요청한 결과다.

| 요청한 주소에서 달라진 것 | 결과 |
|---|---|
| 없다 | 통과 |
| 끝에 `/`가 붙었다 | 거절 |
| `/Callback`처럼 대문자가 섞였다 | 거절 |
| `https`가 아니라 `http`다 | 거절 |
| 뒤에 `?next=/fields`가 붙었다 | 거절 |
| 포트 `:443`을 적었다 | 거절 |

거절되면 브라우저는 앱으로 돌아가지 못하고 Keycloak의 오류 화면에서 멈춘다. 영어 화면이라면 `Invalid parameter: redirect_uri`라고 나온다. 앱을 붙이다가 가장 자주 만나는 화면이다.

![죄송합니다라는 제목 아래 잘못된 매개변수 redirect_uri라고 적힌 Keycloak의 오류 화면](/images/study-keycloak/05-invalid-redirect-uri-light.png)
![죄송합니다라는 제목 아래 잘못된 매개변수 redirect_uri라고 적힌 Keycloak의 오류 화면](/images/study-keycloak/05-invalid-redirect-uri-dark.png)

등록되지 않은 주소로 사람을 보내는 것이야말로 막으려던 일이라, 오류조차 그 주소로 보내지 않는다. 그래서 앱의 로그를 뒤져도 나오는 것이 없다. 단서는 Keycloak의 로그에 있다. 앱이 어떤 주소를 보냈는지 그대로 적혀 있다.

```bash
docker compose logs keycloak | grep invalid_redirect_uri
```

```text
WARN  [org.keycloak.events] type="LOGIN_ERROR", realmName="saessak", clientId="farm-app",
  error="invalid_redirect_uri", redirect_uri="http://localhost:3000/callback"
```

이 값과 등록한 값을 나란히 놓고 글자를 견준다. 개발할 때는 끝의 `/`나 포트가 다르거나 `localhost`와 `127.0.0.1`을 섞어 쓴 경우가 많다. 운영에 올린 뒤에만 난다면 앞이 `https`가 아니라 `http`로 찍혀 있는지 본다. 밖에서는 HTTPS로 들어오지만 앞단의 프록시가 앱에는 HTTP로 넘기면, 앱은 자기 주소가 `http`인 줄 안다. 이때는 등록한 목록에 `http` 주소를 더하지 말고, 프록시가 알려 주는 원래 주소를 앱이 쓰도록 고친다.

글자가 똑같은데도 거절된다면 다른 곳에 등록한 것이다. 로그의 `realmName`과 `clientId`가 내가 고치던 그 Realm, 그 클라이언트인지 확인한다.

### 별표를 쓰지 않는다

글자 맞추기가 번거로우면 `https://farm.saessak.example/*`로 열어 두고 싶어진다. 실습 Realm도 편하려고 `http://localhost:8090/*`로 등록해 두었다. 운영에서는 이렇게 하지 않는다. 별표를 두면 콜백이 아닌 화면으로도 코드를 배달할 수 있기 때문이다. 공격자는 `redirect_uri`에 새싹농장 웹의 공지 화면을 적은 로그인 링크를 민지에게 보낸다. 공지 화면은 주소에 코드가 붙어 올 줄 모르니 처리하지 않고, 화면에 붙어 있던 방문 분석 스크립트는 지금 주소를 통째로 밖에 보낸다. 코드도 함께 나간다.

호스트 자리의 별표는 아예 통하지 않는다. `https://*.saessak.example/callback`을 등록해도 `https://farm.saessak.example/callback`은 거절됐다. 별표는 주소의 맨 끝에 있을 때만 뜻이 있다.

휴대폰 앱에는 `saessak://callback`처럼 앱이 정한 주소를 적는다. 사용자의 컴퓨터에서 도는 프로그램은 띄울 때마다 포트가 달라지기도 하는데, 이때는 `http://127.0.0.1/callback`처럼 포트를 빼고 등록한다. 실습에서 `http://127.0.0.1:53211/callback`으로 요청해도 통과했다.

### 로그아웃한 뒤에 돌아올 주소

`Valid post logout redirect URIs`는 로그아웃이 끝난 브라우저를 보낼 주소다. 비워 두면 위의 목록을 그대로 쓴다. 그런데 그 목록에 콜백 주소만 정확히 적어 두었다면, 로그아웃한 뒤 첫 화면으로 보내 달라는 요청은 거절된다. 실습에서도 `https://farm.saessak.example/`로 보내 달라고 하자 "잘못된 리디렉션 URI"라는 화면이 나왔다. 그래서 첫 화면의 주소를 여기에 따로 적었다.

### Web origins는 스크립트를 위한 칸이다

`Web origins`도 주소를 적는 칸이라 같은 이야기로 보이지만 지키는 길이 다르다. 위의 두 칸은 브라우저의 주소창이 옮겨 갈 곳을 정한다. 이 칸은 앱의 화면에서 도는 스크립트가 Keycloak을 직접 불러도 되는지를 정한다.

![주소창이 옮겨 갈 곳은 Valid redirect URIs가, 화면의 스크립트가 부르는 요청은 Web origins가 확인하는 모습](/images/study-keycloak/05-uri-and-origin-light.png)
![주소창이 옮겨 갈 곳은 Valid redirect URIs가, 화면의 스크립트가 부르는 요청은 Web origins가 확인하는 모습](/images/study-keycloak/05-uri-and-origin-dark.png)

브라우저는 스크립트가 다른 사이트를 부를 때 어느 사이트의 화면에서 나온 요청인지를 `Origin` 헤더에 적어 보낸다. 브라우저에서만 도는 앱은 코드를 토큰으로 바꾸는 요청도 이렇게 보낸다. Keycloak은 `Origin`이 `Web origins`에 없으면 거절한다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Origin: https://farm.saessak.example

HTTP/1.1 403 Forbidden

{"error":"Invalid origin"}
```

칸에는 `https://farm.saessak.example`처럼 경로 없이 적는다. 끝에 `/`를 붙여 적었더니 등록하지 않은 것과 똑같이 403이 나왔다. `+`를 적으면 redirect URI에 적은 사이트를 그대로 따라 쓴다.

새싹농장 웹에는 이 칸이 필요 없다. 토큰을 받는 것이 화면의 스크립트가 아니라 회사의 서버이고, 서버가 보내는 요청에는 `Origin`이 붙지 않는다. 실습에서도 헤더를 빼고 보내자 `Web origins`가 비어 있어도 200이 나왔다.

남은 두 칸은 비워 두어도 로그인에 지장이 없다. `Home URL`에 앱의 첫 화면을 적어 두면 방금 본 오류 화면에 "애플리케이션으로 돌아가기" 링크가 생긴다. `Root URL`은 다른 칸에 `/login/callback`처럼 앞을 떼고 적었을 때 앞에 붙일 주소다.

## 5. 미리 만들어지는 클라이언트

`farm-web`을 저장하고 `Clients` 목록으로 돌아오면 만든 적 없는 이름이 여섯 개 보인다. Realm을 만들 때 Keycloak이 자기 기능에 쓰려고 함께 등록한 것이다.

| 이름 | 맡은 일 |
|---|---|
| `account-console` | 사용자가 자기 정보를 고치는 계정 콘솔 화면 |
| `account` | 계정 콘솔이 부르는 API |
| `security-admin-console` | 관리 콘솔 화면 |
| `realm-management` | 이 Realm을 관리하는 역할 묶음 |
| `admin-cli` | `kcadm.sh` 같은 명령줄 도구 |
| `broker` | 바깥 IdP에서 받은 토큰을 꺼내 볼 권한 |

콘솔 화면도 명령줄 도구도 Keycloak에게는 토큰을 받아 가는 앱이다. 그래서 새싹농장 웹과 똑같이 목록에 있다. `realm-management`와 `broker`는 조금 다르다. 로그인하는 앱이 아니라 역할을 담아 두는 그릇이다. 4장에서 소라에게 준 `realm-admin`이 `realm-management`에 들어 있었다.

### 계정 콘솔은 둘이 나눠 맡는다

이름이 닮은 `account-console`과 `account`가 왜 둘인지는 계정 콘솔을 열어 보면 알 수 있다. 민지가 `http://localhost:8180/realms/saessak/account/`를 열면 먼저 화면이 내려온다. 이 화면은 브라우저에서 도는 앱이라, 새싹농장 앱처럼 PKCE를 쓰는 공개 클라이언트로 로그인한다. 이때 대는 이름이 `account-console`이다.

로그인하고 받은 토큰의 `aud`에는 `account`가 적혀 있다. 화면은 이 토큰을 들고 자기가 온 바로 그 주소를 다시 부른다. 이번에 돌아오는 것은 화면이 아니라 민지의 정보다.

```http
GET /realms/saessak/account/ HTTP/1.1
Host: localhost:8180
Content-Type: application/json
Authorization: Bearer eyJhbGciOiJSUzI1NiIs…

HTTP/1.1 200 OK
Content-Type: application/json;charset=UTF-8

{"id":"d1fe2b42-…","username":"minji","firstName":"민지","lastName":"김", … }
```

주소 하나가 사람에게는 화면을, 토큰을 든 앱에는 데이터를 준다. `account-console`은 부르는 앱의 이름이고 `account`는 불리는 API의 이름이다. 3장에서 본 `farm-web`과 `farm-api`의 사이와 같다.

여기서 하나 짚어 둘 것이 있다. 4장에서 보았듯 새싹농장 웹이 받은 토큰의 `aud`도 기본으로 `account`다. 그래서 위의 요청에 새싹농장 웹의 토큰을 넣어도 200과 함께 민지의 정보가 나왔다. 앱의 토큰이 새면 작업 기록만이 아니라 계정 정보까지 열린다. 토큰을 쓸 곳을 좁히는 법은 [9장](/study/keycloak/09-client-scope-mapper)에서 배운다.

### 지울 수는 없고, 끄면

쓰지 않을 것 같아 지우려고 해도 서버가 받아 주지 않는다. 메뉴의 `Delete`를 누르면 `Could not delete client`라는 답이 온다. `realm-management`는 끄거나 고치는 것까지 막혀 있다. 나머지 다섯은 끌 수 있어서, 하나씩 꺼 보며 무엇이 멈추는지 확인했다.

| 끈 클라이언트 | 멈춘 것 |
|---|---|
| `account` | 계정 콘솔 화면(404), 모든 토큰의 `aud`에 있던 `account` |
| `account-console` | 계정 콘솔 로그인 |
| `security-admin-console` | 이 Realm의 관리 콘솔 로그인 |
| `admin-cli` | 이 Realm의 계정으로 하는 명령줄 로그인 |
| `broker` | 겉으로는 없음 |

두 콘솔은 화면이 열리다가 로그인하는 자리에서 "클라이언트가 비활성화되었습니다"라는 오류로 멈춘다. 그래도 `master`의 관리자는 들어온다. 그 사람이 쓰는 것은 `master`에 따로 있는 `security-admin-console`이기 때문이다. 다시 켜면 모두 돌아온다.

가장 넓게 번진 것은 `account`다. 계정 콘솔만 닫으려고 껐는데, 관계없어 보이는 새싹농장 웹의 토큰에서도 `aud`가 통째로 사라졌다. 끄기 전에 이 값을 확인하는 API가 없는지 찾아본다.

## 6. 앱이 스스로 등록하기

새싹농장이 개발자 사이트를 열어 바깥 회사의 앱을 받기로 했다고 하자. 앱이 하루에도 몇 개씩 들어오면 소라가 콘솔에서 하나하나 등록할 수 없다. 그렇다고 관리자 계정을 남에게 줄 수도 없다. 이럴 때 앱이 정해진 주소로 요청을 보내 스스로 등록하게 하는 규격이 **동적 클라이언트 등록**(Dynamic Client Registration)이다. 왜 생겼고 요즘 어디에 쓰는지는 [OAuth 스터디 22장](/study/oauth/22-keycloak)이 맡고, 여기서는 Keycloak에서 여는 법을 본다.

`Clients` 화면의 위쪽에 탭이 셋 있다. 지금까지 쓴 것은 첫 탭 `Clients list`이고, 뒤의 둘이 이 일을 맡는다. `Initial access token`은 등록할 자격을 담은 토큰을 만드는 곳이고, `Client registration`은 들어온 요청이 지켜야 할 정책을 정하는 곳이다.

![관리자가 만든 등록용 토큰으로 앱이 스스로 등록하고, 받은 수정용 토큰으로 자기 주소를 고치는 순서](/images/study-keycloak/05-self-register-light.png)
![관리자가 만든 등록용 토큰으로 앱이 스스로 등록하고, 받은 수정용 토큰으로 자기 주소를 고치는 순서](/images/study-keycloak/05-self-register-dark.png)

소라는 `Initial access token` 탭에서 `Create`를 누르고, 하루 동안 두 번 쓸 수 있는 토큰을 만든다. `Expiration`이 기간이고 `Count`가 횟수다. 토큰은 만든 직후에 한 번만 보이므로 그 자리에서 복사한다. 이 토큰을 받은 앱은 자기 이름과 돌아올 주소를 적어 보낸다.

```http
POST /realms/saessak/clients-registrations/openid-connect HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOiJIUzUxMiIs…
Content-Type: application/json

{
  "client_name": "수확일지 시험판",
  "redirect_uris": ["http://localhost:8091/callback"]
}
```

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "client_id": "53a9af63-b818-4b03-8598-901b7e4dd7bb",
  "client_secret": "aNQ8YccZntkS7jQC…",
  "client_name": "수확일지 시험판",
  "redirect_uris": ["http://localhost:8091/callback"],
  "registration_client_uri": "http://localhost:8180/realms/saessak/clients-registrations/openid-connect/53a9af63-…",
  "registration_access_token": "eyJhbGciOiJIUzUxMiIs…"
}
```

`client_id`는 Keycloak이 지어 준다. 응답의 필요한 줄만 남겼는데, 맨 끝의 `registration_access_token`이 그림의 수정용 토큰이다. 이 토큰으로는 방금 등록한 앱 하나만 읽고 고치고 지울 수 있다. `registration_client_uri`로 바뀐 내용을 `PUT`하면 새 수정용 토큰이 함께 오고, 옛것은 그때부터 401이다. 새 토큰을 저장해 두지 않으면 다음에는 고치지 못한다.

::: details 등록용 토큰을 Admin API로 만들기
```bash
API=http://localhost:8180/admin/realms/saessak
AUTH="Authorization: Bearer $(python3 realm.py --token)"
curl -X POST $API/clients-initial-access -H "$AUTH" \
  -H "Content-Type: application/json" -d '{"count": 2, "expiration": 86400}'
```

응답의 `token`이 등록용 토큰이다. `expiration`은 초 단위다.
:::

### 등록 정책이 막는 것

등록할 길을 열었다고 아무 앱이나 들어오는 것은 아니다. 실습에서 요청을 조금씩 바꿔 보니 다음과 같이 막혔다.

| 바꾼 것 | 응답 | 막은 것 |
|---|---:|---|
| 토큰 없이 요청 | 403 | `Trusted Hosts` 정책 |
| 두 번을 다 쓴 토큰 | 401 | 남은 횟수 |
| `scope`에 `fields.read`를 적음 | 403 | `Allowed Client Scopes` 정책 |

정책은 `Client registration` 탭에 두 벌로 나뉘어 있다. 토큰 없이 온 요청에 거는 것과 토큰을 들고 온 요청에 거는 것이다. 토큰 없이 온 요청이 막힌 까닭은 `Trusted Hosts`에 적힌 믿는 곳의 목록이 비어 있어서다. 여기에 주소를 더하면 그곳에서는 토큰 없이도 등록할 수 있다. 꼭 열어야 한다면 `Client Disabled` 정책도 함께 더해, 등록한 앱이 꺼진 채로 들어오고 소라가 확인한 뒤에 켜게 한다.

들어온 앱도 처음부터 많은 것을 받지는 못한다. 우리 스코프를 마음대로 붙일 수 없고, 사용자의 역할도 토큰에 실리지 않는다. `fields.read`를 주기로 했다면 소라가 콘솔에서 붙여 준다.

옛 글에는 주소가 `/clients-registrations/default`로 끝나는 요청이 많다. 26.8에서 [폐기가 예고된](https://www.keycloak.org/docs/latest/upgrading/index.html#migrating-to-26-8-0) 주소이므로, 새로 만드는 것은 위처럼 `openid-connect`로 끝나는 표준 주소를 쓴다.

## 7. 규칙을 한꺼번에 걸기

3절에서는 `Require PKCE`를 손으로 켰다. 앱이 서른 개로 늘고 스스로 등록하는 앱까지 생기면 누군가는 이 스위치를 빠뜨린다. 규칙을 앱마다 켜고 다니는 대신 Realm에 한 번 적어 두는 기능이 **클라이언트 정책**(Client Policies)이다. "공개 클라이언트는 모두 PKCE를 쓴다"는 규칙 하나를 끝까지 걸어 보자.

6절의 등록 정책과 이름이 비슷하지만 다른 기능이다. 등록 정책은 앱이 스스로 등록하는 요청에만 걸린다. 클라이언트 정책은 콘솔에서 등록할 때도, 그 앱이 로그인을 요청할 때도 걸린다. `Client registration` 탭에도 `Create client policy`라는 단추가 있는데, 거기서 만드는 것은 등록 정책이다.

클라이언트 정책은 두 부분으로 되어 있다. 조건은 어떤 클라이언트에 걸지를 정하고, 프로파일은 걸린 클라이언트에 무엇을 요구할지를 모아 둔다. 요구 하나하나를 콘솔에서는 실행기(executor)라고 부른다. Keycloak은 앱을 등록하거나 고칠 때, 그리고 그 앱이 로그인과 토큰을 요청할 때마다 조건을 맞춰 보고 프로파일에 적힌 일을 한다.

![앱을 등록할 때와 로그인할 때 정책이 조건을 맞춰 보고, 맞으면 프로파일의 PKCE 요구를 적용하는 모습](/images/study-keycloak/05-client-policy-light.png)
![앱을 등록할 때와 로그인할 때 정책이 조건을 맞춰 보고, 맞으면 프로파일의 PKCE 요구를 적용하는 모습](/images/study-keycloak/05-client-policy-dark.png)

`Realm settings`의 `Client policies` 탭에서 만든다. 요구할 일부터 만들고 조건을 나중에 잇는다.

1. `Profiles`에서 `Create client profile`을 누르고 이름을 `pkce-required`로 짓는다.
2. `Add executor`에서 `pkce-enforcer`를 고른다. `Auto-configure`는 지금은 끈 채로 둔다.
3. `Policies`에서 `Create client policy`를 누르고 이름을 `public-clients-use-pkce`로 짓는다.
4. `Add condition`에서 `client-access-type`을 고르고 값을 `public`으로 한다.
5. `Add client profile`에서 1번에 만든 `pkce-required`를 고른다.

![조건 client-access-type과 프로파일 pkce-required가 이어진 클라이언트 정책의 상세 화면](/images/study-keycloak/05-client-policy-detail-light.png)
![조건 client-access-type과 프로파일 pkce-required가 이어진 클라이언트 정책의 상세 화면](/images/study-keycloak/05-client-policy-detail-dark.png)

::: details Admin API로 만들기
```bash
API=http://localhost:8180/admin/realms/saessak
AUTH="Authorization: Bearer $(python3 realm.py --token)"
JSON="Content-Type: application/json"

curl -X PUT $API/client-policies/profiles -H "$AUTH" -H "$JSON" -d '{
  "profiles": [{
    "name": "pkce-required",
    "executors": [{"executor": "pkce-enforcer", "configuration": {"auto-configure": false}}]
  }]}'

curl -X PUT $API/client-policies/policies -H "$AUTH" -H "$JSON" -d '{
  "policies": [{
    "name": "public-clients-use-pkce",
    "enabled": true,
    "conditions": [{"condition": "client-access-type", "configuration": {"type": ["public"]}}],
    "profiles": ["pkce-required"]
  }]}'
```

두 요청 모두 목록 전체를 바꿔 쓴다. 이미 있는 정책이 있으면 `GET`으로 읽어 함께 적는다.
:::

### 규칙을 어긴 앱

브라우저에서만 도는 시험용 앱을 PKCE 설정 없이 공개 클라이언트로 등록해 봤다. 콘솔에서 `Save`를 누르자 저장되지 않고 `Could not create client`로 시작하는 알림이 떴다. 이때 콘솔이 서버에서 받은 답은 다음과 같다.

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{"error":"invalid_client_metadata","error_description":"Invalid client metadata: code_challenge_method"}
```

규칙을 걸기 전에 등록해 둔 앱은 어떻게 될까? 같은 앱을 미리 등록해 두고 규칙을 걸었더니 앱의 설정에는 아무 변화가 없었다. 그런데 이 앱으로 PKCE 없이 로그인을 요청하자 3절에서 본 것과 똑같이 돌려보냈다.

```http
HTTP/1.1 302 Found
Location: http://localhost:3000/callback
  ?error=invalid_request
  &error_description=Missing+parameter%3A+code_challenge_method
  &state=bffrwtOrrF8gkp1L
```

정책은 앱의 설정을 고치는 것이 아니라 요청이 올 때마다 확인한다. 그래서 거는 순간 예전 앱에도 바로 걸린다. 운영 중인 Realm이라면 PKCE를 쓰지 않는 공개 클라이언트가 남아 있지 않은지 먼저 찾아본다.

뜻밖의 앱에도 걸렸다. 트랙터 단말기는 로그인 화면을 쓰지 않으니 PKCE와 상관이 없고, 기기 인증도 그대로 됐다. 그런데 이 앱도 공개 클라이언트라서, 설명 한 줄을 고쳐 저장하려 하자 위와 똑같은 400이 나왔다.

PKCE를 쓸 일이 없는 앱은 정책에서 뺀다. 단말기의 클라이언트에 이름표로 쓸 역할을 하나 만들고, 정책에 조건 `client-roles`를 더해 `Negative Logic`을 켜면 그 역할이 있는 앱만 빠진다. 앱을 모두 모아 놓고 이렇게 나누는 일은 [31장](/study/keycloak/31-capstone) 2절에서 한다.

프로파일의 `Auto-configure`를 켜면 거절하는 대신 그 앱의 `Require PKCE`를 `S256`으로 채워서 저장해 준다. 6절처럼 앱이 스스로 등록하게 열어 두었을 때는 켜 두는 편이 낫다. 끈 채로는 앱이 받는 답에 `invalid_client_metadata`라는 말만 있어서 무엇을 고쳐야 할지 알 수 없었다. 다만 단말기를 빼지 않은 채로 켜면 일이 커진다. 등록을 저장하는 순간 단말기에도 `S256`이 채워지고, 그때부터 모든 단말기의 기기 인증이 `Missing parameter: code_challenge_method`로 거절된다.

조건을 넓게 잡을 때는 조심한다. `any-client`로 모든 클라이언트에 걸면 5절의 내장 클라이언트에도 걸린다. 계정 콘솔과 관리 콘솔은 이미 PKCE를 쓰고 있어서 이번 규칙에는 멀쩡했지만, 요구하는 일에 따라서는 관리 콘솔에 들어오지 못할 수도 있다고 [공식 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#client_policies)가 경고한다. 시험용 Realm에서 먼저 걸고 콘솔에 들어와 본다.

프로파일 목록에는 `oauth-2-1-for-public-client`처럼 미리 만들어 둔 것도 있다. 보안 규격 하나를 통째로 옮겨 담은 것이라 PKCE 말고도 요구하는 것이 많다. 훔친 토큰을 쓰지 못하게 묶는 DPoP까지 들어 있어서, 그대로 걸면 지금 도는 앱이 멈출 수 있다. 무엇이 들었는지 열어 보고 필요한 것만 골라 내 프로파일을 만드는 편이 낫다.

클라이언트 정책은 뒤에서도 계속 나온다. [6장](/study/keycloak/06-service-account)은 시크릿을 멈추지 않고 바꾸는 데, [13장](/study/keycloak/13-token-exchange)은 토큰을 바꿀 때 권한이 늘지 않게 막는 데, [14장](/study/keycloak/14-auth-flow)은 앱에 따라 다른 로그인 흐름을 고르는 데 이 기능을 쓴다.

::: tip 핵심 정리
- 앱을 등록할 때 정하는 것은 셋이다. 비밀을 지킬 수 있는가, 토큰을 어떤 길로 받는가, 어디로 돌려보내는가.
- 사람이 로그인하는 앱은 `Standard flow`만 켜고 `Require PKCE`를 켠다. PKCE 요구는 기본으로 꺼져 있다.
- 돌아올 주소는 글자까지 똑같이 적고 별표를 쓰지 않는다. `redirect_uri` 오류는 Keycloak의 로그에 적힌 주소와 견준다.
- 내장 클라이언트는 지울 수 없다. `account`를 끄면 모든 토큰의 `aud`가 달라진다.
- 바깥에서 앱을 등록하게 하려면 기간과 횟수를 정한 등록용 토큰을 주고, 모든 앱이 지킬 규칙은 클라이언트 정책으로 건다.
:::

::: details 확인 문제
1. 개발자가 브라우저에서만 도는 앱을 등록하면서 `Client authentication`을 켜고, 시크릿을 자바스크립트 설정 파일에 넣었다. 무엇이 잘못됐고 어떻게 고치겠는가?
2. 개발 환경에서는 잘 되던 로그인이 운영에 올리자 `redirect_uri` 오류로 멈춘다. Keycloak의 로그에는 `redirect_uri="http://farm.saessak.example/login/oauth2/code/keycloak"`이 찍혔고, 등록한 주소는 같은 주소의 `https`다. 등록한 목록에 이 주소를 더하면 되는가?
3. 공개 클라이언트에 PKCE를 요구하는 정책을 건 날부터, 지난해에 만든 앱 하나가 로그인되지 않는다. 그 앱의 설정은 아무도 고치지 않았다. 왜 그런가?

**답 가이드**
1. 자바스크립트 파일은 누구나 열어 볼 수 있으므로 시크릿이 비밀이 아니다. `Client authentication`을 끄고 공개 클라이언트로 등록한 다음 `Require PKCE`를 켠다. 토큰 요청을 화면의 스크립트가 보내므로 `Web origins`에 그 사이트의 주소도 적는다. 이미 나눠 준 시크릿은 새어 나간 것으로 보고 버린다.
2. 더하면 오류는 사라지지만 코드가 암호화되지 않은 주소로 배달된다. 앱이 자기 주소를 `http`로 알고 있는 것이 원인이다. 앞단의 프록시가 원래 주소를 헤더로 넘기게 하고, 앱이 그 헤더를 쓰도록 고친다.
3. 정책은 앱의 설정을 바꾸는 것이 아니라 로그인 요청이 올 때마다 확인한다. 그래서 예전 앱에도 바로 걸린다. 그 앱의 라이브러리가 PKCE를 보내게 고친다. 당장 고칠 수 없다면 정책을 잠시 끄고 날짜를 정해 다시 건다.
:::

## 다음 챕터

[6장](/study/keycloak/06-service-account)에서는 사람이 없는 밭 통계 배치에 토큰을 주고, 시크릿을 보내지 않고 앱을 증명하는 방법을 익힌다.
