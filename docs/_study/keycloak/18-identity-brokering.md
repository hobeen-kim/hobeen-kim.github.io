---
title: "소셜 로그인과 기업 계정"
description: "구글 단추와 고객사의 로그인 서버를 Keycloak 뒤에 잇고, 처음 온 사람의 계정을 안전하게 합치는 법과 바깥에서 뺀 역할을 거둬들이는 법을 실습으로 확인한다."
date: 2026-12-22
tags: [Keycloak, 계정 중개, 소셜 로그인, SSO]
prev: /study/keycloak/17-ldap
next: /study/keycloak/19-theme
---

# 소셜 로그인과 기업 계정

::: info 학습 목표
- 바깥 계정으로 로그인할 때 Keycloak이 맡는 두 역할을 오가는 요청으로 설명할 수 있다.
- 같은 이메일의 계정이 이미 있을 때 무엇을 확인하게 할지 정하고, `Trust Email`을 켜도 되는 IdP를 가려낼 수 있다.
- 구글, 카카오, 네이버를 등록할 값을 고르고, 로그인이 막히면 어느 칸이 틀렸는지 찾을 수 있다.
- 고객사의 로그인 서버를 이메일 도메인으로 잇고, 그 서버를 어디까지 믿을지 정할 수 있다.
- 바깥에서 뺀 역할이 우리 쪽에서도 사라지도록 매퍼를 설정할 수 있다.
:::

::: tip 시작하기 전에
[14장](/study/keycloak/14-auth-flow)에서 인증 흐름을, [17장](/study/keycloak/17-ldap)에서 회사 계정을 쓰는 세 방향을 먼저 읽는다. 실습은 `python3 realm.py saessak`으로 새로 만든 Realm에서 시작한다.
:::

민지가 구글 계정으로 들어오고 싶다고 한다. 비밀번호를 하나 더 외우기 싫어서다. 같은 주에 초록영농조합에서도 연락이 왔다. 새싹농장을 쓰기로 했는데, 직원들은 조합의 로그인 서버로만 들어오게 해 달라는 것이다. 그래야 직원이 그만둘 때 조합이 계정 하나만 끄면 된다.

달라 보이지만 Keycloak이 할 일은 같다. 비밀번호를 우리가 확인하지 않고, 확인은 남에게 맡긴 채 결과만 받는 것이다. 17장의 LDAP은 회사 비밀번호를 우리 로그인 화면에서 받았다. 이번에는 로그인 화면까지 남의 것이다.

## 1. 로그인을 남에게 맡기기

민지가 새싹농장 웹에서 로그인을 누르면 늘 보던 Keycloak의 화면이 나온다. 달라진 것은 비밀번호 칸 아래에 생긴 구글 단추 하나다. 단추를 누르면 브라우저는 구글에 가서 로그인하고, 돌아와 보면 민지는 새싹농장 웹에 들어와 있다. 그 사이에 [인가 코드 흐름](/study/oauth/06-authorization-code-flow)이 두 번 겹쳐 돈다.

![민지의 브라우저, 새싹농장 웹, Keycloak, 구글 사이에서 인가 코드 흐름 둘이 겹쳐 도는 순서](/images/study-keycloak/18-broker-flow-light.png)
![민지의 브라우저, 새싹농장 웹, Keycloak, 구글 사이에서 인가 코드 흐름 둘이 겹쳐 도는 순서](/images/study-keycloak/18-broker-flow-dark.png)

1번은 새싹농장 웹이 늘 보내던 요청이다. Keycloak은 이 요청에 바로 답하지 않고, 2번부터 7번까지 구글에 로그인을 부탁한다. 이때 Keycloak은 구글에 등록된 수많은 앱 가운데 하나다. 여느 앱처럼 코드를 받아 ID 토큰으로 바꾼다. 8번에서 이 사람이 누구인지 정하고 나면 처지가 바뀐다. 이제 Keycloak은 새싹농장 웹의 인가 서버로 돌아와, 미뤄 둔 1번 요청에 자기가 만든 코드로 답한다.

두 흐름이 섞이지 않으므로 새싹농장 웹은 고칠 것이 없다. 구글의 코드와 토큰은 Keycloak까지만 오고, 앱과 API는 언제나 `saessak` Realm이 서명한 토큰만 받는다. 나중에 카카오를 더하고 초록영농조합을 더해도 마찬가지다.

이렇게 가운데에 서서 바깥의 로그인을 우리 토큰으로 이어 주는 일을 **계정 중개**(Identity Brokering)라고 한다. 로그인을 맡아 누구인지 알려 주는 구글 같은 쪽은 **IdP**(Identity Provider)다. 콘솔에서는 `Identity providers` 메뉴가 이 일을 맡는다.

로그인을 맡겼다고 사용자까지 구글에 두는 것은 아니다. 누가 처음 들어오면 Keycloak은 `saessak` Realm에 사용자를 하나 만들고, 구글의 어느 계정인지를 연결로 붙여 둔다. 역할과 그룹과 세션은 모두 이 사용자에 달린다. [8장](/study/keycloak/08-roles-groups)과 [10장](/study/keycloak/10-sessions-tokens)에서 배운 것이 바깥 계정으로 들어온 사람에게도 그대로 통하는 까닭이다.

## 2. 구글 붙이기

[5장](/study/keycloak/05-clients)에서는 새싹농장 웹을 Keycloak에 등록하면서 돌아올 주소를 적고 시크릿을 받았다. 이번에는 Keycloak이 구글에 가서 같은 일을 한다. 구글은 GitHub, Microsoft와 함께 Keycloak에 미리 준비된 열한 곳 가운데 하나라서, 구글의 주소는 하나도 적지 않아도 된다.

1. 콘솔의 `Identity providers`에서 `Google`을 고르고, 맨 위의 `Redirect URI`를 복사한다.
2. 구글의 [클라이언트 화면](https://console.developers.google.com/auth/clients)에서 `Create Client`를 누르고 종류를 `Web application`으로 고른다. 복사한 주소를 `Authorized redirect URIs`에 붙이고 만든다.
3. 구글이 준 값을 Keycloak의 `Client ID`와 `Client Secret`에 넣고 저장한다.

![구글 공급자를 더하는 콘솔 화면에서 Redirect URI, Client ID, Client Secret 칸을 가리킨 모습](/images/study-keycloak/18-google-form-light.png)
![구글 공급자를 더하는 콘솔 화면에서 Redirect URI, Client ID, Client Secret 칸을 가리킨 모습](/images/study-keycloak/18-google-form-dark.png)

테두리를 친 세 칸이 두 서버가 주고받는 값의 전부다. 구글 쪽 메뉴의 이름은 [구글 문서](https://developers.google.com/identity/protocols/oauth2/web-server)에서 2026-12-22에 확인했다. 시크릿은 클라이언트를 만든 직후에만 보여 주므로 그 자리에서 옮긴다. 회사에서 쓰는 구글 계정만 받으려면 아래쪽의 `Hosted Domain`에 회사 도메인을 적는다.

`Redirect URI`는 언제나 `{주소}/realms/{Realm}/broker/{Alias}/endpoint` 꼴이다. `Alias`가 주소의 일부라 만든 뒤에는 바꿀 수 없다. 그렇다고 지우고 새로 만들면 더 곤란해진다. IdP를 지우는 순간 사용자들에게 붙여 둔 연결도 함께 사라지기 때문이다. 실습에서 같은 이름으로 다시 만들어 보니, 조금 전까지 잘 들어오던 사람이 "계정이 이미 존재합니다"라는 3절의 화면에서 멈췄다.

### 실습에 쓸 바깥 로그인 서버

이 장에서는 구글에 실제로 앱을 등록하지 않는다. 대신 실습 서버 안에 Realm을 하나 더 만들어 바깥 IdP 노릇을 맡긴다. 이름은 `green`이고, 초록영농조합의 로그인 서버로 쓴다. Keycloak이 보기에는 구글도 `green`도 똑같은 IdP라서, 앞으로 보는 화면과 순서는 구글을 붙였을 때도 같다.

::: details green을 만들고 IdP로 등록하는 명령
조합의 서버에는 새싹농장이 `saessak`이라는 앱으로 등록돼 있고, 계정이 셋 있다. 다음을 `green.json`으로 저장한다.

```json
{
  "realm": "green", "enabled": true, "displayName": "초록영농조합",
  "internationalizationEnabled": true, "supportedLocales": ["ko"], "defaultLocale": "ko",
  "roles": {"realm": [{"name": "field-staff"}]},
  "clients": [{
    "clientId": "saessak", "secret": "green-coop-secret",
    "redirectUris": ["http://localhost:8180/realms/saessak/broker/green-coop/endpoint"],
    "protocolMappers": [{
      "name": "roles", "protocol": "openid-connect",
      "protocolMapper": "oidc-usermodel-realm-role-mapper",
      "config": {"claim.name": "roles", "multivalued": "true",
                 "jsonType.label": "String", "id.token.claim": "true"}
    }]
  }],
  "users": [
    {"username": "minji", "email": "minji@saessak.example", "emailVerified": true, "enabled": true,
     "firstName": "민지", "lastName": "김", "credentials": [{"type": "password", "value": "1234"}]},
    {"username": "staff01", "email": "staff01@green-coop.example", "emailVerified": true, "enabled": true,
     "firstName": "직원", "lastName": "조합", "credentials": [{"type": "password", "value": "1234"}],
     "realmRoles": ["field-staff"]},
    {"username": "staff02", "email": "staff02@green-coop.example", "emailVerified": true, "enabled": true,
     "firstName": "직원", "lastName": "조합", "credentials": [{"type": "password", "value": "1234"}]}
  ]
}
```

```bash
API=http://localhost:8180/admin/realms/saessak
AUTH="Authorization: Bearer $(python3 realm.py --token)"
JSON="Content-Type: application/json"
GREEN=http://localhost:8180/realms/green

curl -X POST http://localhost:8180/admin/realms -H "$AUTH" -H "$JSON" -d @green.json
curl -X POST $API/identity-provider/instances -H "$AUTH" -H "$JSON" -d @- <<END
{"alias": "green-coop", "displayName": "초록영농조합", "providerId": "oidc", "config": {
  "issuer": "$GREEN", "authorizationUrl": "$GREEN/protocol/openid-connect/auth",
  "tokenUrl": "$GREEN/protocol/openid-connect/token",
  "userInfoUrl": "$GREEN/protocol/openid-connect/userinfo",
  "jwksUrl": "$GREEN/protocol/openid-connect/certs", "useJwksUrl": "true", "validateSignature": "true",
  "clientId": "saessak", "clientSecret": "green-coop-secret",
  "defaultScope": "openid profile email", "syncMode": "IMPORT"}}
END
```
:::

콘솔에서 등록한다면 `OpenID Connect v1.0`을 고르고 `Alias`에 `green-coop`, `Display name`에 초록영농조합을 적는다. `Discovery endpoint`에 `http://localhost:8180/realms/green/.well-known/openid-configuration`을 넣으면 [Discovery 문서](/study/oauth/14-discovery-jwks-userinfo)를 읽어 나머지 주소를 채우고 서명 확인까지 켜 준다. 클라이언트 ID와 시크릿에는 조합이 발급해 준 `saessak`과 `green-coop-secret`을 넣는다. 등록을 마치면 로그인 화면에 단추가 생긴다. 아래 그림의 구글 단추는 지어낸 값을 넣고 모양만 본 것이라, 여기까지 따라 한 화면에는 조합 단추 하나만 보인다.

![비밀번호 칸 아래에 구글과 초록영농조합으로 로그인하는 단추가 생긴 로그인 화면](/images/study-keycloak/18-login-buttons-light.png)
![비밀번호 칸 아래에 구글과 초록영농조합으로 로그인하는 단추가 생긴 로그인 화면](/images/study-keycloak/18-login-buttons-dark.png)

조합 직원의 계정 `staff01`로 들어와 보자. 조합 단추를 누르면 브라우저는 이런 주소로 간다. 읽기 쉽게 줄을 나눴다.

```http
GET /realms/green/protocol/openid-connect/auth
  ?client_id=saessak
  &redirect_uri=http%3A%2F%2Flocalhost%3A8180%2Frealms%2Fsaessak%2Fbroker%2Fgreen-coop%2Fendpoint
  &response_type=code
  &scope=openid+profile+email
  &state=OlX1MeNCpprKyniy…
  &nonce=5C7zR4JL7g-lN1zeyMadgA HTTP/1.1
Host: localhost:8180
```

1절 그림의 3번 요청이다. `client_id`가 `farm-web`이 아닌 까닭은, 조합의 서버에 앱으로 등록된 것이 새싹농장 웹이 아니라 새싹농장의 Keycloak이기 때문이다. 로그인을 마치고 새싹농장 웹이 받은 토큰에도 조합 서버의 흔적은 없다. `iss`는 `saessak` Realm의 주소이고, `sub`는 방금 `saessak`에 생긴 사용자의 ID다.

조합의 계정과 이 사용자를 잇는 것은 연결 하나뿐이다. Admin API의 `/users/{사용자 ID}/federated-identity`로 꺼내 보면 이렇다.

```json
[
  {
    "identityProvider": "green-coop",
    "userId": "7773378e-3421-4e8e-88ff-aee97836e179",
    "userName": "staff01"
  }
]
```

`userId`는 조합의 서버가 ID 토큰의 `sub`로 알려 준 값이다. 다음에 같은 `sub`가 오면 Keycloak은 이메일도 이름도 보지 않고 이 사용자로 로그인시킨다. 조합에서 이메일이 바뀌어도 같은 사람으로 알아볼 수 있다.

Keycloak의 로그인 화면을 건너뛰고 조합으로 바로 보내고 싶으면 인가 요청에 `kc_idp_hint=green-coop`을 붙인다. 조합 전용 시작 화면처럼 어디로 보낼지 앱이 이미 아는 자리에 쓴다.

## 3. 처음 온 사람 처리하기

`staff01`은 `saessak`에 없던 사람이라 아무것도 묻지 않고 새 사용자가 됐다. 민지는 사정이 다르다. 오래전에 이메일과 비밀번호로 가입해 밭을 등록해 두었고, 오늘은 구글 단추를 눌렀다. 구글이 알려 준 이메일은 가입할 때 쓴 것과 같다. 새 사용자로 만들면 민지는 밭이 하나도 없는 화면을 본다. 그렇다고 이메일이 같으니 같은 사람이라고 여겨도 될까?

`green`에 만들어 둔 민지의 계정으로 들어가 보았다. Keycloak은 합치지도 않고 새로 만들지도 않고 먼저 묻는다.

![민지의 이메일을 쓰는 계정이 이미 있다며 프로필 검토와 기존 계정에 추가 가운데 고르게 하는 화면](/images/study-keycloak/18-account-exists-light.png)
![민지의 이메일을 쓰는 계정이 이미 있다며 프로필 검토와 기존 계정에 추가 가운데 고르게 하는 화면](/images/study-keycloak/18-account-exists-dark.png)

"기존 계정에 추가"를 고르면 민지의 이메일로 확인 메일이 간다. 실습에서는 `http://localhost:8025`에서 열어 볼 수 있다. 5분 안에 메일 속 링크를 눌러야 두 계정이 이어진다. 메일을 기다리는 화면에서 "다른 방법을 시도하세요"를 누르면 새싹농장의 비밀번호로도 확인할 수 있다. 어느 쪽이든 바깥 서버의 말만 듣지 않고, 새싹농장에 있는 그 계정의 주인이 맞는지 우리가 따로 확인하는 것이다. 확인을 마치면 민지는 원래 쓰던 사용자로 로그인된다. `sub`가 그대로이니 밭도 그대로 보이고, 다음부터는 묻지 않는다.

무엇을 어떤 순서로 묻는지는 `first broker login`이라는 인증 흐름에 적혀 있다. 콘솔의 `Authentication`에서 열어 볼 수 있고, 하는 일을 그리면 이렇다.

![바깥에서 온 사람에게 이어 둔 계정, 빠진 값, 같은 이메일을 차례로 확인해 로그인시키는 순서](/images/study-keycloak/18-first-login-light.png)
![바깥에서 온 사람에게 이어 둔 계정, 빠진 값, 같은 이메일을 차례로 확인해 로그인시키는 순서](/images/study-keycloak/18-first-login-dark.png)

`staff01`은 맨 아래로 내려가 새 계정을 받았고, 민지는 마지막 물음에서 오른쪽으로 빠졌다. 가운데의 "빠진 값을 묻는 화면"은 4절에서 만난다.

### 이메일만 보고 합치면

번거로워 보여도 이 확인을 빼면 안 된다. 바깥 서버가 이메일을 확인하지 않고 받는 곳이라면, 누구든 거기에 `minji@saessak.example`이라고 적고 계정을 만들 수 있다. 이메일만 보고 합치면 그 사람은 비밀번호 없이 민지의 밭을 연다. 이메일이 사람을 가리키는 값이 되지 못하는 까닭은 [OAuth 스터디 19장](/study/oauth/19-spring-login)에서 다룬다.

그런데 Keycloak에는 묻지 않고 합치는 단계도 있다. 이름은 `Automatically set existing user`다. 이 단계를 넣은 흐름을 만들어 IdP의 `First login flow override`에 걸고, 민지의 이메일을 가진 바깥 계정으로 들어와 보았다.

| `Trust Email` | 바깥 서버가 말한 이메일 상태 | 결과 |
|---|---|---|
| 끔 | 확인되지 않음 | 막힘 |
| 끔 | 확인됨 | 민지로 로그인 |
| 켬 | 확인되지 않음 | 민지로 로그인 |
| 켬 | 확인됨 | 민지로 로그인 |

네 번 가운데 한 번만 막혔다. 바깥 서버가 확인했다고 말하기만 하면 통하고, `Trust Email`을 켜 두면 그 말조차 필요 없다. 심지어 이메일이 달라도 아이디가 `minji`로 같으면 이어졌다. [공식 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#_identity_broker_first_login)도 사용자가 아이디와 이메일을 마음대로 적어 가입할 수 있는 곳에서는 이 단계가 위험하다고 경고한다. 합칠지 말지는 계정의 주인이 정하게 두고, 기본 흐름을 그대로 쓴다.

### Trust Email이 정하는 것

방금 표에 나온 `Trust Email`은 이름 때문에 오해하기 쉽다. 계정을 합칠지 정하는 스위치가 아니라, 바깥에서 온 이메일을 확인된 것으로 적을지 정하는 스위치다. 처음에는 꺼져 있어서, 바깥 서버가 확인했다고 해도 `saessak`의 사용자에는 `emailVerified: false`로 적힌다. `Verify email`을 켠 Realm이라면 들어오자마자 메일을 한 번 더 확인하게 된다. 켜 두면 바깥 서버가 `email_verified`로 말한 대로 적고, 그 값이 아예 없으면 확인된 것으로 친다.

그러니 켜도 되는지는 그 서버가 이메일의 주인을 정말 확인하느냐에 달렸다. 고객사가 자기 도메인의 주소를 직원에게 직접 나눠 준다면 켠다. 구글도 켜도 된다. 다만 구글이 지금도 주인이라고 [보장하는 것](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token)은 `@gmail.com` 주소와 회사용 구글 계정뿐이고, 그 밖의 주소는 가입할 때 한 번 확인한 것이다. 합칠 때의 확인까지 없앨 근거는 되지 못한다. 이메일을 확인하지 않고 가입을 받는 서버, 확인했는지 알려 주지 않는 서버에서는 꺼 둔다.

### 먼저 로그인하고 잇기

확인 메일마저 필요 없는 길이 있다. 순서를 바꾸는 것이다. 민지가 비밀번호로 먼저 로그인한 다음 계정 콘솔의 "연결된 계정"에서 구글을 고른다. 두 계정에 모두 들어갈 수 있는 사람만 이을 수 있으니 따로 확인할 것이 없다. 새싹농장 웹의 설정 화면에 "구글 연결하기" 단추를 두고 싶으면 인가 요청에 `kc_action=idp_link:google`을 붙인다.

### 바깥으로 들어온 사람에게 더 묻기

바깥에서 로그인이 끝나면 14장의 브라우저 흐름은 나머지 단계를 밟지 않는다. OTP를 등록해 둔 사용자로 시험해 보니, 비밀번호로 들어올 때는 번호를 물었지만 조합 단추로 들어올 때는 묻지 않았다. 운영 담당처럼 꼭 한 번 더 확인해야 하는 사람이 있으면, 로그인을 마친 다음에 돌 흐름을 따로 만들어 IdP의 [`Post login flow`](https://www.keycloak.org/docs/latest/server_admin/index.html#_identity_broker_post_login_flow)에 건다. 16장의 단계 올리기까지 쓰는 새싹농장이라면 이런 모양이다.

```text
broker level 1                             Conditional
  Condition - Level of Authentication      Required     1, Max Age 36000
  Allow access                             Required
broker operator                            Conditional
  Condition - user role                    Required     operator
  OTP Form                                 Required
```

아래쪽이 운영 담당에게 번호를 묻는 부분이다. 위쪽은 아무것도 묻지 않고, 1단계를 지났다는 기록만 세션에 남긴다. 이 기록이 없으면 조합 단추로 들어온 사람이 16장의 "밭 넘기기"를 누를 때 새싹농장의 비밀번호부터 묻는다. 바깥 계정으로만 가입한 사람이라면 넣을 비밀번호가 없어 거기서 막힌다. 위쪽을 넣고 나서는 Passkey나 번호만 물었다.

## 4. 카카오와 네이버 붙이기

`Identity providers`의 목록에 카카오와 네이버는 없다. 주소와 값을 직접 적어야 하는데, 두 서비스의 응답이 저마다 달라 고르는 공급자도 다르다. 표준과 어디가 다른지는 [OAuth 스터디 21장](/study/oauth/21-kakao-naver-login)이 맡고, 여기서는 Keycloak에 넣을 값을 정한다.

두 서비스에 실제로 앱을 등록해 로그인해 보지는 못했다. 대신 문서에 적힌 것과 같은 모양의 응답을 `green`이 내주게 해서, Keycloak이 그 응답을 어떻게 다루는지 확인했다. 표의 값은 모두 2026-12-22에 확인한 것이다.

### 카카오는 OpenID Connect v1.0으로

카카오는 OIDC의 [Discovery 문서](https://kauth.kakao.com/.well-known/openid-configuration)를 낸다. `OpenID Connect v1.0`을 골라 이 주소를 넣으면 나머지 주소가 채워지고 `Validate Signatures`도 켜진다. ID 토큰의 서명을 확인할 공개 키까지 카카오가 함께 내주므로 이 스위치를 끌 까닭이 없다.

| Keycloak의 칸 | 넣을 값 |
|---|---|
| `Discovery endpoint` | 카카오의 Discovery 문서 주소 |
| `Client authentication` | `Client secret sent in the request body` |
| `Client ID` | 카카오 앱의 REST API 키 |
| `Client Secret` | 카카오 앱의 클라이언트 시크릿 |
| `Scopes` | `openid profile_nickname account_email` |

카카오의 [앱 관리 화면](https://developers.kakao.com/docs/ko/kakaologin/prerequisite)에서도 맞출 것이 있다. 카카오 로그인의 사용 설정과 OpenID Connect를 모두 켠다. REST API 키의 리다이렉트 URI에는 Keycloak의 `Redirect URI`를 글자까지 똑같이 적는다. 마지막으로 동의항목에서 닉네임과 이메일을 켠다. 이메일은 비즈 앱으로 전환한 앱에서만 켤 수 있다. 켜지 않은 항목을 `Scopes`에 적으면 카카오가 `KOE205`로 거절한다. Keycloak의 `Scopes`는 등록할 때는 보이지 않고, 저장한 뒤의 설정 화면에 나온다.

`User Info URL`에 `https://kapi.kakao.com/v2/user/me`를 적으라는 글도 있는데 따르지 않는다. 이 주소의 응답에는 OIDC가 사람을 구별하는 `sub`가 없어서 로그인이 502로 끝난다. Discovery가 채워 준 주소를 그대로 둔다.

`Trust Email`은 끈 채로 시작한다. 카카오의 문서를 보면 사용자 정보에 [`email_verified`가 함께 온다](https://developers.kakao.com/docs/ko/kakaologin/rest-api#oidc-user-info-response-body). 주인을 확인했고 지금도 쓰는 주소일 때만 `true`다. 다만 진짜 계정으로 로그인해 이 값을 받아 보지는 못했다. 값이 오지 않는데 켜 두면 3절에서 본 대로 모든 이메일이 확인된 것으로 적히므로, 우리 앱의 실제 로그인에서 값이 오는 것을 본 다음 켠다.

### 성을 묻는 화면

카카오로 처음 들어온 사람은 이 화면을 만난다.

![사용자 이름과 이메일과 이름은 채워져 있고 성이 빈 채로 묻는 계정 정보 업데이트 화면](/images/study-keycloak/18-last-name-light.png)
![사용자 이름과 이메일과 이름은 채워져 있고 성이 빈 채로 묻는 계정 정보 업데이트 화면](/images/study-keycloak/18-last-name-dark.png)

3절 그림의 "빠진 값을 묻는 화면"이다. Keycloak은 이름과 성을 따로 받는데, 권한을 따로 신청하지 않은 앱에 카카오가 주는 이름은 `nickname`뿐이다. 위 화면은 6절에서 배울 매퍼로 닉네임을 이름 칸에 옮겨 둔 모습이고, 그래도 성은 채울 값이 없어 비어 있다. 네이버는 `name`을 주지만 결과는 같다. Keycloak은 빈칸이 있는 자리에서 이름과 성을 나누므로, "김민지"는 통째로 이름이 되고 성이 빈다.

성을 따로 쓸 데가 없다면 [7장](/study/keycloak/07-users-credentials)의 사용자 프로필에서 `lastName`의 `Required field`를 끈다. 실습에서는 이것으로 화면이 사라지고 곧바로 로그인됐다. 흐름에서 `Review Profile` 단계를 끄는 것은 답이 되지 않는다. 계정이 만들어진 뒤에 필수 작업이 같은 화면을 다시 내민다.

### 네이버는 OAuth v2로

네이버의 사용자 정보 응답은 값이 모두 `response` 안에 들어 있다. 네이버도 Discovery 문서를 내지만 이 모양은 그대로여서, `OpenID Connect v1.0`으로 이으면 맨 바깥에서 `sub`를 찾다가 실패한다. 대신 값을 꺼낼 자리를 적을 수 있는 `OAuth v2`를 쓰고, 안쪽의 값은 점으로 이어 가리킨다.

| Keycloak의 칸 | 넣을 값 |
|---|---|
| `Authorization URL` | `https://nid.naver.com/oauth2.0/authorize` |
| `Token URL` | `https://nid.naver.com/oauth2.0/token` |
| `User Info URL` | `https://openapi.naver.com/v1/nid/me` |
| `ID Claim` | `response.id` |
| `Email Claim` | `response.email` |
| `Name Claim` | `response.name` |

네이버의 Discovery 문서에는 `oauth2.0`이 아니라 `oauth2`가 들어간 주소가 적혀 있다. ID 토큰까지 주는 쪽의 주소인데, 여기서는 ID 토큰을 쓰지 않으므로 표의 주소를 적는다(OAuth 스터디 21장 3절).

이 가운데 로그인을 통째로 멈추는 칸은 `ID Claim`이다. 기본값 `sub`를 그대로 두면 응답에 그런 이름이 없어서, "내부 서버 오류가 발생했습니다"라는 500 화면만 나온다. 서버 로그에는 `id must not be null`이 남는다.

[네이버의 이메일](https://developers.naver.com/docs/login/profile/profile.md)은 사용자가 네이버 밖의 주소로 바꿔 둘 수 있고, 확인된 주소인지 알려 주는 값은 응답에 없다. 여기서도 `Trust Email`은 꺼 둔다.

## 5. 고객사의 로그인 서버

구글은 누구나 쓰지만 초록영농조합의 서버는 조합 직원만 쓴다. 잇는 법은 2절에서 끝났다. 남은 일은 조합 사람만 조합의 서버로 보내고, 그 서버의 말을 어디까지 믿을지 정하는 것이다.

OIDC를 쓰는 고객사에는 `Redirect URI` 하나를 주고, Discovery 문서의 주소와 클라이언트 ID와 시크릿을 받는다. 받은 값으로 등록한 다음 설정 화면에서 셋을 더 켠다. `Use PKCE`는 우리가 앱 노릇을 할 때도 코드를 지켜 준다. `Pass login_hint`는 사용자가 적은 이메일을 조합의 로그인 화면에 미리 채워 준다. `Trust Email`은 3절의 기준에 맞아서 켠다. `green-coop.example` 메일을 직원에게 나눠 주는 곳이 바로 조합이기 때문이다.

### 이메일 도메인으로 보내기

조합 직원에게 구글 단추까지 보여 주며 고르게 할 필요는 없다. 이메일을 적으면 곧장 조합의 로그인 화면으로 넘어가게 하자. [4장](/study/keycloak/04-realm-organizations)의 Organizations가 이 일을 한다.

![적은 이메일의 도메인이 초록영농조합과 맞으면 조합의 로그인 서버로, 아니면 비밀번호 화면으로 보내는 구조](/images/study-keycloak/18-domain-routing-light.png)
![적은 이메일의 도메인이 초록영농조합과 맞으면 조합의 로그인 서버로, 아니면 비밀번호 화면으로 보내는 구조](/images/study-keycloak/18-domain-routing-dark.png)

4장처럼 초록영농조합을 조직으로 만들고 도메인에 `green-coop.example`을 적는다. 거기에 두 가지를 더한다. 조직의 `Identity providers` 탭에서 `Link identity provider`를 눌러 초록영농조합을 고른다. 그다음 `Domains` 탭에서 도메인을 열어, `Identity provider`에 같은 것을 고르고 `Auto redirect`를 켠다.

::: details Admin API로 하기
```bash
# 조직을 만든다(4장 5절)
curl -X PUT $API -H "$AUTH" -H "$JSON" -d '{"organizationsEnabled": true}'
curl -X POST $API/organizations -H "$AUTH" -H "$JSON" -d '{
  "name": "초록영농조합", "alias": "green-coop", "domains": [{"name": "green-coop.example"}]}'
ORG=$(curl -s "$API/organizations?search=green-coop" -H "$AUTH" |
  python3 -c "import json, sys; print(json.load(sys.stdin)[0]['id'])")

# IdP를 잇고, 도메인을 그 IdP로 보낸다
curl -X POST $API/organizations/$ORG/identity-providers -H "$AUTH" -H "$JSON" -d '"green-coop"'
curl -X PUT $API/organizations/$ORG -H "$AUTH" -H "$JSON" -d '{
  "name": "초록영농조합", "alias": "green-coop", "domains": [{
    "name": "green-coop.example", "identityProviderAlias": "green-coop", "autoRedirect": true}]}'
```
:::

이제 로그인 화면은 이메일부터 묻는다. `staff01@green-coop.example`을 넣으면 비밀번호 칸을 거치지 않고 조합의 로그인 화면으로 넘어가고, 아이디 칸에는 방금 적은 이메일이 들어 있다. 첫 화면에 있던 조합 단추는 보이지 않는다. 다른 고객사 사람에게는 쓸모가 없는 단추라, 도메인이 맞는 사람이 올 때까지 숨겨 두는 것이다.

로그인을 마친 직원은 저절로 조직의 구성원이 된다. 앱이 `organization` 스코프를 요청하면 토큰에 `"organization": ["green-coop"]`이 담긴다. 4장에서는 한 사람씩 손으로 넣어야 했던 일이다.

### 고객사를 믿는 범위

`Trust Email`을 켜면 조합의 서버가 하는 말을 그대로 믿게 된다. 조합의 주소에 대한 말이라면 괜찮다. 그 서버가 남의 주소까지 확인했다고 말하면 어떻게 될까? 조합의 계정에 `someone@other.example`을 적고 들어와 보았다.

IdP만 등록한 상태에서는 그대로 통과해 `emailVerified: true`인 사용자가 생겼다. 조직과 도메인까지 이은 상태에서는 달랐다. 프로필을 고치라는 화면에서 멈추고 "Email domain does not match any domain from the organization"이라며 받지 않았다. 고객사의 IdP에 `Trust Email`을 켤 때는 조직과 도메인도 반드시 함께 묶는다. 거꾸로 도메인만 묶고 `Trust Email`을 끄면, 처음 온 직원은 모두 확인 메일을 눌러야 구성원이 된다.

조합의 처음 요구로 돌아가 보자. 그만둔 직원의 계정을 조합이 끄면 새싹농장에도 들어오지 못해야 한다. 실습에서 조합 쪽 계정을 끄자 조합의 로그인 화면에서 막혔다. 그런데 새싹농장으로 들어오는 문이 둘 더 있었다.

하나는 새싹농장의 비밀번호다. 이것을 만들어 둔 직원에게는 도메인이 맞아도 조합으로 보내지 않고 비밀번호부터 묻는데, 조합이 계정을 꺼도 이 비밀번호는 통한다. 조합 로그인만 쓰기로 했다면 이런 비밀번호를 지운다. 다른 하나는 이미 열려 있는 세션이다. 조합이 계정을 끈 뒤에도 토큰은 그대로 갱신됐다. 바로 끊어야 하면 10장의 방법으로 세션을 지운다. 그만둔 사람이 생길 때마다 조합이 스스로 알려 와 계정을 끄게 하는 방법도 있다. [17장](/study/keycloak/17-ldap) 7절의 SCIM이다.

### 로그아웃은 어디까지 가나

직원이 새싹농장에서 로그아웃할 때 조합의 로그인까지 끝낼지는 IdP의 `Logout URL`이 정한다. 비어 있으면 새싹농장의 세션만 끝난다. 그래서 로그아웃한 다음 조합 단추를 다시 누르자 비밀번호를 묻지 않고 들어가졌다. 구글, 카카오, 네이버는 Discovery 문서에 로그아웃 주소를 적지 않아 늘 이렇다(2026-12-22 확인).

로그아웃 주소까지 적어 둔 서버를 Discovery로 등록하면 이 칸이 저절로 채워지고, 로그아웃할 때 브라우저가 [조합의 로그아웃 주소까지](https://www.keycloak.org/docs/latest/server_admin/index.html#identity-broker-logout) 다녀온다. 이때 조합이 돌아올 주소를 등록해 두지 않았으면 직원은 조합의 "잘못된 리디렉션 URI" 화면에서 멈추고, 새싹농장 웹을 다시 열면 로그인이 그대로 이어진다. `Redirect URI` 뒤에 `/logout_response`를 붙인 주소를 조합에 등록하자 두 세션이 함께 끝났다. 다만 남의 계정으로 로그인받는 쪽은 자기 세션만 끝내는 것이 기본이다([OAuth 스터디 23장](/study/oauth/23-sso-logout) 6절). 조합이 따로 부탁하지 않으면 `Logout URL`을 비운다.

거꾸로 조합에서 로그아웃한 사람을 새싹농장에서도 내보낼 수 있다. 조합이 `saessak` 클라이언트의 `Backchannel logout URL`에 `http://localhost:8180/realms/saessak/protocol/openid-connect/logout/backchannel-logout`을 적어 두면 된다. 직원이 조합에서 로그아웃하거나 조합이 그 사람의 세션을 끊자 새싹농장의 세션도 끝났다. 조합이 계정을 끄기만 했을 때는 끝나지 않았으니, 그만둔 직원이 열어 둔 세션까지 이것으로 닫히지는 않는다.

### SAML을 쓰는 고객사

OIDC 대신 SAML만 쓰는 회사도 있다. SAML이 무엇인지는 [12장](/study/keycloak/12-saml)과 [OAuth 스터디 24장](/study/oauth/24-saml-federation)에 있으니, 이을 때 다른 점만 적는다.

| 견줄 것 | OIDC | SAML |
|---|---|---|
| 고객사에 줄 것 | `Redirect URI` | 우리 메타데이터 주소 |
| 고객사에서 받을 것 | Discovery 주소, ID, 시크릿 | 고객사 메타데이터 주소 |
| 사람을 구별하는 값 | `sub` | NameID |
| 이메일과 이름 | 정해진 클레임으로 온다 | 이름을 맞춰 옮겨야 한다 |

`SAML v2.0`을 고르고 고객사의 메타데이터 주소를 `SAML entity descriptor`에 넣는다. 우리 메타데이터는 `Redirect URI` 뒤에 `/descriptor`를 붙인 주소에서 나온다. 서로 읽어 가면 서명에 쓸 인증서까지 한 번에 맞춰진다. 다만 읽어 오는 것은 등록할 때 한 번뿐이라, 고객사가 인증서를 바꾸는 날 그 회사의 로그인이 모두 막힌다. `Use metadata descriptor URL`을 켜 두면 Keycloak이 그 주소에서 새 인증서를 받아 온다([31장](/study/keycloak/31-capstone) 5절). 실습에서 `green`을 SAML로도 이어 보니 로그인은 바로 됐다.

손이 가는 것은 그다음이다. 4절의 계정 정보 화면이 이번에는 이메일과 이름과 성이 모두 빈 채로 나왔고, 사용자 이름에는 `g-fb12f89d-…`가 들어 있었다. SAML에는 OIDC의 `email`처럼 모두가 함께 쓰는 이름이 없어서, 어떤 이름으로 무엇을 실어 줄지 고객사와 정하고 매퍼로 하나씩 옮겨야 한다. NameID도 함께 정한다. 여기에 이메일을 실으면 이메일이 바뀐 날부터 다른 사람이 되므로, 바뀌지 않는 값을 달라고 한다.

## 6. 속성과 역할 옮기기

초록영농조합은 현장에 나가는 직원에게 `field-staff`라는 역할을 준다. 새싹농장은 이 사람들에게 `worker`를 주고 싶다. 콘솔에서 한 사람씩 줄 수도 있지만, 조합이 이미 적어 둔 것을 손으로 옮겨 적는 셈이라 사람이 바뀔 때마다 어긋난다. 이 일은 IdP의 매퍼에 맡긴다. [9장](/study/keycloak/09-client-scope-mapper)의 매퍼가 사용자의 값을 토큰에 적었다면, 이 매퍼는 거꾸로 바깥 토큰의 값을 우리 사용자에게 적는다.

IdP의 `Mappers` 탭에서 `Add mapper`를 누르고, 이름을 지은 다음 이렇게 채운다.

| 칸 | 넣을 값 |
|---|---|
| `Mapper type` | `Claim to Role` |
| `Claim` | `roles` |
| `Claim Value` | `field-staff` |
| `Role` | `worker` |

이메일이나 이름 같은 속성은 `Attribute Importer`가 옮긴다. 4절에서 닉네임을 이름 칸에 넣은 것이 이 매퍼다. 안쪽에 든 값은 네이버에서처럼 점으로 이어 가리킨다.

### 바깥에서 뺀 역할이 남는다

앞에서 이미 들어온 `staff01`을 `saessak`의 `Users`에서 지우고, 처음 온 사람처럼 다시 로그인했다. 조합의 토큰에 든 `field-staff`가 새싹농장의 토큰에 `worker`로 들어왔다. 얼마 뒤 이 직원이 사무실로 자리를 옮겨서 조합이 `field-staff`를 거두었다. 그 뒤 다시 로그인했을 때 조합의 ID 토큰은 이랬다. 두 토큰 모두 필요한 줄만 남겼다.

```json
{
  "iss": "http://localhost:8180/realms/green",
  "preferred_username": "staff01"
}
```

`roles`가 통째로 사라졌다. 그런데 같은 로그인으로 받은 새싹농장의 토큰은 전과 같다.

```json
{
  "iss": "http://localhost:8180/realms/saessak",
  "preferred_username": "staff01",
  "realm_access": {
    "roles": ["offline_access", "default-roles-saessak", "uma_authorization", "worker"]
  }
}
```

매퍼가 고장 난 것이 아니다. 언제 옮길지를 정하는 `Sync mode`가 `Import`로 되어 있어서다. `Import`는 처음 들어올 때 한 번만 옮기고, 그 뒤에 바깥에서 바뀐 것은 보지 않는다. 콘솔에서 IdP를 만들면 이 값으로 시작하고, 매퍼는 따로 정하지 않으면 IdP의 값을 따른다.

매퍼의 `Sync mode override`를 `Force`로 바꾸고 다시 로그인하자 `worker`가 사라졌다. 거두는 쪽만 그런 것이 아니다. 나중에 새로 준 역할도 `Import`에서는 들어오지 않았다. 매퍼를 만들기 전에 들어온 적이 있는 사람도 마찬가지라서, `staff01`을 지우지 않았다면 처음부터 `worker`를 받지 못했을 것이다.

| 첫 로그인 뒤에 바깥에서 한 일 | `Import` | `Force` |
|---|---|---|
| 역할을 뺐다 | 그대로 남는다 | 다음 로그인에 사라진다 |
| 역할을 새로 줬다 | 들어오지 않는다 | 다음 로그인에 들어온다 |

역할을 옮기는 매퍼는 언제나 `Force`로 둔다. 그룹에 넣는 매퍼도 마찬가지다. `Import`로 두면 조합은 권한을 거뒀다고 믿고 새싹농장에서는 계속 열려 있는데, 아무 오류도 나지 않아 알아채기 어렵다. Admin API로 IdP를 만들 때도 `syncMode`를 꼭 적는다. 빠뜨린 채로 시험해 보니, 뺀 역할은 사라지는데 다시 준 역할은 들어오지 않는 어중간한 동작을 했다.

::: warning Force로 바꿀 때
- 매퍼만 바꾼다. IdP의 `Sync mode`까지 `Force`로 바꾸면, 사용자가 새싹농장에서 고친 이름과 이메일이 로그인할 때마다 바깥 값으로 되돌아간다.
- 바깥이 정하는 역할을 손으로 주지 않는다. `field-staff`가 없는 직원에게 콘솔에서 `worker`를 주었더니 다음 로그인에 매퍼가 거둬 갔다.
- `Force`도 로그인할 때만 옮긴다. 이미 들어와 있는 사람은 토큰을 갱신해도 역할이 그대로였다. 바로 거둬야 하면 세션을 끊는다.
:::

관리 권한은 이 길로 주지 않는다. 26.8부터는 `manage-users` 같은 관리 역할을 매퍼에 걸면 403으로 거절한다. IdP의 `Allow granting admin roles via mappers`를 켜면 풀리지만, 그때부터는 우리 Keycloak의 관리자를 남의 서버가 정하게 된다.

## 7. 바깥 토큰을 우리 토큰으로 바꾸기

초록영농조합의 사무 시스템이 직원의 작업 기록을 새싹농장 API에서 가져와 함께 보여 주려 한다. 직원은 아침에 조합의 서버로 로그인했고, 사무 시스템은 그때 받은 토큰을 쥐고 있다. 하지만 새싹농장 API는 `saessak` Realm이 만든 토큰만 믿으므로 이 토큰을 그대로 내면 거절된다.

이럴 때는 사무 시스템의 서버가 그 토큰을 `saessak`의 토큰 엔드포인트에 들고 와서 우리 토큰으로 바꿔 간다. [RFC 7523](https://www.rfc-editor.org/rfc/rfc7523.html)이 정한 방법이고, Keycloak에서는 [JWT Authorization Grant](https://www.keycloak.org/securing-apps/jwt-authorization-grant)라는 이름으로 26.6부터 정식 지원한다. [13장](/study/keycloak/13-token-exchange)의 토큰 교환은 우리 Realm이 만든 토큰만 받으므로 여기에는 쓸 수 없다.

준비는 셋이다.

1. IdP `green-coop`의 설정에서 `JWT Authorization Grant`를 켠다.
2. 사무 시스템을 `saessak`에 기밀 클라이언트 `green-coop-office`로 등록한다. `Capability config`에서 같은 이름의 스위치를 켜고, 허용할 IdP로 `green-coop`을 고른다.
3. 조합의 서버가 `aud`에 `saessak`의 발급자 주소 하나만 담은 토큰을 내주게 한다.

::: details 두 클라이언트를 만들고 토큰을 바꾸는 명령
조합 쪽 클라이언트는 `login.py`로 토큰을 받기 쉽게 공개 클라이언트로 만들었다.

```bash
curl -X POST http://localhost:8180/admin/realms/green/clients -H "$AUTH" -H "$JSON" -d '{
  "clientId": "coop-office", "publicClient": true, "fullScopeAllowed": false,
  "redirectUris": ["http://localhost:8092/callback"], "defaultClientScopes": ["basic"],
  "protocolMappers": [{"name": "saessak audience", "protocol": "openid-connect",
    "protocolMapper": "oidc-audience-mapper", "config": {"access.token.claim": "true",
      "included.custom.audience": "http://localhost:8180/realms/saessak"}}]}'
curl -X POST $API/clients -H "$AUTH" -H "$JSON" -d '{
  "clientId": "green-coop-office", "secret": "green-coop-office-secret",
  "standardFlowEnabled": false, "fullScopeAllowed": false,
  "defaultClientScopes": ["basic"], "optionalClientScopes": ["worklog.read"],
  "attributes": {"oauth2.jwt.authorization.grant.enabled": "true",
                 "oauth2.jwt.authorization.grant.idp": "green-coop"}}'

TOKEN=$(python3 login.py green coop-office staff02 --redirect http://localhost:8092/callback --quiet |
  python3 -c 'import json, sys; print(json.load(sys.stdin)["access_token"])')
curl -u green-coop-office:green-coop-office-secret \
  http://localhost:8180/realms/saessak/protocol/openid-connect/token \
  -d grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer \
  -d scope=worklog.read -d "assertion=$TOKEN"
```
:::

새싹농장에 한 번도 들어온 적이 없는 직원 `staff02`의 토큰으로 요청해 보았다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Authorization: Basic Z3JlZW4tY29vcC1vZmZpY2U6…
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer
&scope=worklog.read
&assertion=eyJhbGciOi…

HTTP/1.1 400 Bad Request

{"error": "invalid_grant", "error_description": "User not found"}
```

토큰에는 아무 문제가 없다. 토큰의 `sub`를 2절에서 본 연결에서 찾았는데 아무도 없어서 거절한 것이다. 이 방법은 사용자를 새로 만들어 주지 않는다. 그 직원이 브라우저로 한 번 로그인하면 연결이 생기고, 미리 이어 두려면 관리자가 `/users/{사용자 ID}/federated-identity/green-coop`에 조합 쪽 ID를 `POST`로 적어 준다. 이은 다음에 새 토큰으로 다시 요청하자 우리 토큰이 나왔다. 꼭 필요한 줄만 남겼다.

```json
{
  "access_token": "eyJhbGciOiJS…",
  "expires_in": 300,
  "refresh_expires_in": 0,
  "scope": "worklog.read"
}
```

이 토큰을 풀어 보면 `iss`는 `saessak` Realm의 주소이고, `sub`는 새싹농장 쪽 `staff02`의 ID, `aud`는 `farm-api`다. 리프레시 토큰은 없으므로 만료되면 조합의 서버에서 새 토큰을 받아 다시 바꾼다. 한 번 낸 토큰을 또 내면 `Token reuse detected`로, `aud`가 우리 발급자가 아니면 `Invalid token audience`로 거절된다.

::: warning 실험이 끝났으면 되돌린다
다음 장부터는 처음 모습의 Realm을 쓴다. `python3 realm.py saessak`으로 다시 만들고, 바깥 서버는 `python3 realm.py green --delete`로 지운다.
:::

::: tip 핵심 정리
- 계정 중개에서 Keycloak은 바깥 IdP에는 앱이고 우리 앱에는 인가 서버다. 인가 코드 흐름 둘이 따로 돌아서 앱과 API는 고칠 것이 없다.
- 바깥 계정은 `sub`로 우리 사용자에 이어진다. 같은 이메일의 계정이 있으면 메일이나 비밀번호로 주인을 확인한 다음 잇고, 묻지 않고 합치는 흐름은 쓰지 않는다.
- 카카오는 `OpenID Connect v1.0`에 Discovery 주소를 넣고 서명까지 확인한다. 네이버는 `OAuth v2`에 `response.id` 같은 자리를 적는다.
- `Trust Email`은 이메일의 주인을 확인하고 그 결과를 알려 주는 IdP에서만 켠다.
- 바깥에서 로그인을 마친 사람은 우리 브라우저 흐름의 나머지를 거치지 않는다. 번호를 더 물으려면 `Post login flow`에 건다.
- 고객사의 IdP는 조직과 도메인에 묶는다. 그래야 조합 사람만 그리로 가고, 남의 도메인 이메일을 믿지 않는다.
- 역할을 옮기는 매퍼는 `Force`로 둔다. `Import`에서는 바깥에서 뺀 역할이 그대로 남는다.
- JWT Authorization Grant는 바깥 토큰을 우리 토큰으로 바꾼다. IdP와 사용자가 미리 이어져 있어야 한다.
:::

::: details 확인 문제
1. 민지가 구글로 로그인했더니 밭이 하나도 보이지 않는다고 한다. 비밀번호로 들어가면 그대로 있다. 무슨 일이 있었고, 어떻게 고치는가?
2. 초록영농조합에서 그만둔 직원이 있다. 조합은 어제 계정을 껐다는데, 그 사람이 오늘도 새싹농장에 들어왔다. 무엇을 차례로 확인하는가?
3. 누구나 가입할 수 있는 농업 커뮤니티가 OIDC 서버를 열었다. 이메일을 확인하고 받는지는 알려 주지 않는다. 이 서버를 붙이면서 "이메일이 같으면 바로 이어 달라"는 요청이 왔다. 어떻게 답하는가?

**답 가이드**
1. 구글의 이메일이 가입할 때 쓴 이메일과 달라서 Keycloak이 새 사용자를 만든 것이다. 물어볼 계정을 찾지 못했으니 "계정이 이미 존재합니다" 화면도 나오지 않았다. 새 사용자로 남긴 자료가 없는지 보고 지운 다음, 민지가 비밀번호로 로그인해 계정 콘솔에서 구글을 잇게 한다. 지우지 않고 이으면 이미 다른 사용자와 연결된 계정이라며 거절된다.
2. 어제 열어 둔 세션이 아직 살아 있는지 본다. 세션이 없었다면 새싹농장의 비밀번호를 따로 갖고 있는지, 구글 같은 다른 IdP에도 이어져 있는지 본다. 급하면 새싹농장의 사용자를 끄고 세션을 지운 다음 원인을 찾는다.
3. 받아들이지 않는다. 그 서버에 민지의 이메일을 적고 가입한 사람이 민지의 계정을 열게 된다. IdP로 붙이되 `Trust Email`은 끄고, 기본 흐름이 메일이나 비밀번호로 주인을 확인하게 둔다. 번거롭다면 먼저 로그인하고 계정 콘솔에서 잇는 길을 안내한다.
:::

## 다음 챕터

[19장](/study/keycloak/19-theme)에서는 단추가 늘어난 로그인 화면에 새싹농장의 로고와 색을 입히고, 문구를 우리말로 다듬는다.
