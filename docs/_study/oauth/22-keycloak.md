---
title: "Keycloak으로 인가 서버 세우기"
description: "명령 한 줄로 만들어 쓰던 인가 서버를 빈 자리에서 손으로 만들고, 새싹농장 웹과 API를 붙여 요청 하나가 끝까지 가는 길을 따라간다."
date: 2026-12-22
tags: [OAuth, Keycloak, 인가서버, Spring]
prev: /study/oauth/21-kakao-naver-login
next: /study/oauth/23-sso-logout
---

# Keycloak으로 인가 서버 세우기

## 면접 질문

::: details Q1. (기본) 인가 서버를 직접 만들지 않고 제품을 쓰는 까닭은 무엇인가?
규격대로 코드와 토큰을 내주는 것은 인가 서버가 하는 일의 일부다. 비밀번호 보관, 다중 인증, 계정 잠금, 키 교체, 기록이 함께 있어야 하고, 새 공격이 알려질 때마다 고쳐야 한다. 이 서버가 뚫리면 로그인을 맡긴 앱이 모두 함께 뚫린다. 그래서 검증된 것을 쓰고, 우리는 설정을 고르고 운영하는 일을 맡는다.
:::

::: details Q2. (기본) 앱을 인가 서버에 등록한다는 것은 무엇을 맞추는 일인가?
양쪽에 같은 값을 적어 두는 일이다. 발급자의 주소, `client_id`, 시크릿, 돌아올 주소, 스코프, 그리고 토큰의 대상(`aud`)에 들어갈 API의 이름이다.

어긋난 값마다 멈추는 자리가 다르다. `client_id`와 돌아올 주소는 인가 서버의 화면에서, 시크릿과 스코프는 웹의 로그에서, 발급자와 대상은 API의 401에서 드러난다.
:::

::: details Q3. (기본) 로그인한 사용자의 요청이 웹과 API를 거치는 동안 인가 서버는 언제 불리는가?
로그인할 때, API가 공개 키 목록을 읽을 때, 액세스 토큰을 갱신할 때 불린다. 그 사이의 요청에는 불리지 않는다. 웹은 세션으로 사용자를 알아보고, API는 받아 둔 공개 키로 토큰을 확인하기 때문이다.
:::

::: details Q4. (응용) 로그인은 되는데 API가 모두 401을 돌려준다. 어디부터 보는가?
응답의 `WWW-Authenticate`에 적힌 까닭부터 읽는다. `iss`가 걸렸다면 토큰의 발급자와 API에 설정한 주소를 글자 그대로 견준다. `aud`가 걸렸다면 인가 서버가 우리 API의 이름을 넣어 주고 있는지 본다. Keycloak은 시키지 않으면 넣지 않는다.
:::

::: details Q5. (응용) 앱을 컨테이너로 옮겼더니 뜨지 않거나, 떠도 로그인 화면이 열리지 않는다. 왜 그런가?
브라우저와 컨테이너가 인가 서버를 다른 이름으로 부르기 때문이다. 컨테이너 안의 `localhost`는 그 컨테이너 자신이고, 컨테이너끼리 쓰는 이름은 브라우저가 열지 못한다. 그런데 토큰의 `iss`에는 이름이 하나만 적힌다.

인가 서버의 이름을 브라우저가 쓰는 것으로 고정하고, 앱에는 브라우저가 갈 주소와 서버가 부를 주소를 나눠 적는다. 개발할 때 앱을 컨테이너 밖에서 돌리면 처음부터 생기지 않는 문제다.
:::

::: details Q6. (응용) 인가 서버가 10분 동안 멈췄다. 이미 로그인한 사용자에게 무슨 일이 생기는가?
처음 몇 분은 아무 일도 없다. 웹의 세션도, 받아 둔 액세스 토큰도 그대로 쓸 수 있기 때문이다. 토큰이 5분짜리라면 갱신할 때가 된 순간부터 API를 부르는 화면이 막힌다. 새로 로그인하는 사람은 첫 순간부터 들어오지 못한다.

이때 앱이 답을 듣지 못한 것을 거절당한 것으로 여기면 안 된다. 세션까지 지워 버리면 인가 서버가 돌아온 뒤에 모두가 다시 로그인해야 한다.
:::

::: details Q7. (응용) 앱이 스스로 등록하는 주소를 열어 두면 무엇이 위험한가?
등록된 앱은 그 순간부터 우리 인가 서버가 아는 앱이다. 실습에서는 돌아올 주소를 별표로 적은 앱도 등록됐고, 이미 로그인한 사용자의 브라우저로 그 앱의 로그인 주소를 열자 동의 화면도 없이 코드가 나갔다. 기간과 횟수를 정한 등록용 토큰을 가진 쪽만 받고, 들어온 앱은 사람이 확인한 뒤에 쓰게 한다.
:::

::: info 학습 목표
- 인가 서버를 고르는 세 갈래를 비교하고, 갈래마다 우리에게 남는 일을 설명할 수 있다.
- 빈 자리에 사용자, 앱, API, 스코프를 만들고 Spring 앱 둘을 붙일 수 있다.
- 양쪽에 같게 적어야 하는 값 가운데 어긋난 것을 오류를 보고 찾아낼 수 있다.
- 요청 하나가 웹, API, 인가 서버를 거치는 순서와 인가 서버가 불리는 때를 설명할 수 있다.
- 컨테이너 안과 밖에서 인가 서버의 이름이 다를 때 `iss`가 어긋나는 까닭을 설명하고 고칠 수 있다.
:::

::: tip 시작하기 전에
[19장](/study/oauth/19-spring-login)의 새싹농장 웹과 [20장](/study/oauth/20-spring-resource-server)의 새싹농장 API를 먼저 읽는다. 실습은 [부록](/study/oauth/appendix-lab)의 환경에서 이어진다.
:::

지금까지 본 요청과 응답에는 늘 `localhost:8180`이 있었다. 부록의 실습 환경이 만들어 준 새싹농장의 인가 서버다. `python3 realm.py saessak` 한 줄이면 사용자와 앱과 스코프가 한꺼번에 생겼다. 편했지만, 그 한 줄이 무엇을 정해 주었는지는 보지 못했다.

이번에는 그 묶음을 지우고 빈 자리에서 손으로 만든다. 거기에 19장의 웹과 20장의 API를 붙여, 민지의 요청 하나가 끝까지 가는지 본다. 값을 하나씩 일부러 틀려 보기도 한다. 무엇이 틀리면 어디서 멈추는지 한 번 겪어 두면, 회사에서 남이 세워 둔 인가 서버를 만났을 때도 어디를 볼지 안다.

## 1. 인가 서버를 직접 만들지 않는 까닭

여기까지 읽었다면 인가 서버를 만들 수 있겠다는 생각이 들 만하다. 코드를 내주고, 시크릿을 확인하고, 토큰에 서명하는 일을 모두 따라가 보았다. 하지만 그것은 로그인 한 번이 잘 끝났을 때의 이야기다. 민지가 비밀번호를 잊으면 메일을 보내야 하고, 누군가 비밀번호를 천 번 찍어 보면 막아야 한다. 두 번째 인증을 붙이고, 서명 키를 바꾸고, 누가 언제 들어왔는지 기록도 남겨야 한다.

만들고 나서도 끝나지 않는다. 전담하는 개발자들이 있는 Keycloak도 26.8이 나온 뒤 석 달이 안 되는 사이에 수정판을 넷 냈다. 거기서 달라진 동작은 대부분 보안 결함을 막느라 바뀐 것이다([Keycloak 스터디 1장](/study/keycloak/01-overview)). 직접 만들었다면 그 일은 우리 몫이 된다. 게다가 이 서버가 뚫리면 로그인을 맡긴 앱이 모두 함께 뚫린다. 그래서 규격을 배운 사람일수록 검증된 것을 가져다 쓴다. 지금까지 배운 것은 서버를 만드는 데가 아니라, 설정을 고르고 막힌 곳을 찾는 데 쓴다.

가져다 쓸 수 있는 것은 세 갈래다. 갈래마다 우리에게 남는 일이 다르다.

| 갈래 | 예 | 우리에게 남는 일 |
|---|---|---|
| 맡기는 서비스 | Auth0, Amazon Cognito | 설정과 요금 |
| 직접 띄우는 제품 | Keycloak, authentik | 서버 운영과 버전 올리기 |
| 프레임워크의 부품 | Spring Authorization Server | 사용자 관리, 화면, 운영 |

셋째 갈래는 이름 때문에 오해하기 쉽다. Spring Authorization Server는 따로 있다가 Spring Security 7.0부터 [한 프로젝트가 된](https://github.com/spring-attic/spring-authorization-server) 부품이다. 인가 엔드포인트와 토큰 엔드포인트는 갖춰 주지만 회원 가입, 비밀번호 찾기, 관리 화면은 우리가 만든다. 이미 있는 Spring 서비스에서 토큰을 조금 발급하고 싶을 때 어울린다. 회사의 로그인을 통째로 맡길 서버를 찾는다면 앞의 두 갈래에서 고른다.

새싹농장은 웹과 휴대폰 앱에 트랙터 단말기까지 있고, 다른 회사의 앱에도 기록을 내줘야 해서 Keycloak을 골랐다. 제품마다의 요금과 고르는 기준은 위의 Keycloak 스터디 1장에 있다. 앱이 하나뿐이고 카카오 로그인이면 충분한 서비스라면 인가 서버를 세우지 않아도 된다. [21장](/study/oauth/21-kakao-naver-login)처럼 앱에 바로 붙이면 된다.

## 2. 빈 자리에 새싹농장 만들기

실습 환경이 떠 있다면 서버는 그대로 두고 `saessak`만 지운다. 이 장을 마친 뒤 `python3 realm.py saessak`을 다시 치면 원래 모습으로 돌아온다.

```bash
python3 realm.py saessak --delete
```

Keycloak을 띄우는 일부터 해 보고 싶다면 Keycloak 스터디의 [2장](/study/keycloak/02-quickstart)이 화면을 하나씩 보여 준다. 이 블로그의 [예전 글](/posts/tech/2025-10-01-keycloak)에도 짧게 적어 두었는데, 옛 버전의 환경 변수 이름이 남아 있으니 명령은 2장의 것을 쓴다.

이제 만들 것은 다섯이다. 앞에 만든 것을 뒤에서 쓰므로 차례대로 한다.

1. Realm `saessak`을 만든다. 사용자와 앱을 담는 구역이고, 발급자의 주소가 이 이름을 따라 `http://localhost:8180/realms/saessak`으로 정해진다.
2. 사용자 `minji`를 만든다. 이름과 이메일을 채우고 비밀번호를 정한다.
3. `farm-api`를 등록한다. 토큰을 받기만 하고 로그인을 시작할 일은 없으므로 로그인 흐름을 모두 끈다.
4. 스코프 `fields.read`를 만든다. 이 스코프로 받은 토큰의 대상(`aud`)에 `farm-api`가 적히게 한다.
5. `farm-web`을 등록한다. 시크릿을 만들고, 돌아올 주소(redirect URI)를 적고, PKCE를 요구하게 하고, `fields.read`를 청할 수 있게 붙인다.

3번의 API도 5번의 웹도 콘솔에서는 똑같이 `Clients` 메뉴에 만든다. 화면은 Keycloak 스터디의 [5장](/study/keycloak/05-clients)이 하나씩 다룬다. 손으로 만들 때 빠뜨리기 쉬운 것은 3번과 4번이다. [16장](/study/oauth/16-token-protection)에서 보았듯 Keycloak은 토큰의 `aud`에 우리 API의 이름을 알아서 넣어 주지 않는다. 넣으라고 시키는 장치가 매퍼(mapper)이고, 그 가운데 `aud`를 채우는 것이 Audience 매퍼다. 매퍼를 스코프에 달아 두면 그 스코프를 청한 토큰에만 이름이 들어간다. 나중에 같은 스코프를 쓰는 서버가 둘이 되면 한쪽에만 낼 토큰에도 두 이름이 함께 적히므로, 그때는 매퍼를 앱 쪽으로 옮긴다([29장](/study/oauth/29-capstone)). 매퍼를 고르는 법은 Keycloak 스터디의 [9장](/study/keycloak/09-client-scope-mapper)이 맡는다.

::: details 명령으로 만들기
`kcadm.sh`는 Keycloak에 들어 있는 관리 명령이다. 실습 환경을 띄운 폴더에서 차례로 친다. 컨테이너 안에서 도는 명령이라, 주소에는 바깥에서 쓰는 8180이 아니라 안쪽 포트인 8080을 적는다. Keycloak 26.8.4에서 돌려 보았다.

```bash
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }
kc config credentials --server http://localhost:8080 --realm master --user admin --password admin
```

Realm과 사용자를 만든다.

```bash
kc create realms -s realm=saessak -s enabled=true
kc create users -r saessak -s username=minji -s enabled=true -s emailVerified=true \
  -s email=minji@saessak.example -s firstName=민지 -s lastName=김
kc set-password -r saessak --username minji --new-password 1234
```

토큰을 받을 API와, 그 이름을 `aud`에 넣어 줄 스코프를 만든다.

```bash
kc create clients -r saessak -s clientId=farm-api -s standardFlowEnabled=false
kc create client-scopes -r saessak -f - <<'JSON'
{
  "name": "fields.read", "protocol": "openid-connect",
  "attributes": { "include.in.token.scope": "true" },
  "protocolMappers": [{
    "name": "farm-api audience", "protocol": "openid-connect",
    "protocolMapper": "oidc-audience-mapper",
    "config": { "included.client.audience": "farm-api", "access.token.claim": "true" }
  }]
}
JSON
```

마지막으로 민지가 로그인할 웹을 등록한다.

```bash
kc create clients -r saessak -f - <<'JSON'
{
  "clientId": "farm-web", "secret": "farm-web-secret",
  "redirectUris": ["http://localhost:8090/login/oauth2/code/keycloak"],
  "attributes": {
    "pkce.code.challenge.method": "S256",
    "post.logout.redirect.uris": "http://localhost:8090/"
  },
  "defaultClientScopes": ["basic", "profile", "email", "roles", "web-origins", "acr"],
  "optionalClientScopes": ["fields.read"]
}
JSON
```
:::

### 양쪽에 똑같이 적는 값

이제 앱의 차례다. 19장의 웹과 20장의 API가 쓰는 설정을 나란히 놓아 보자. 밭을 고칠 때 쓰는 `fields.write`는 만들지 않았으니 웹의 `scope`에서 뺐다.

```yaml
# 새싹농장 웹
spring:
  security:
    oauth2:
      client:
        registration:
          keycloak:
            client-id: farm-web
            client-secret: ${FARM_WEB_SECRET}
            scope: openid, profile, email, fields.read
        provider:
          keycloak:
            issuer-uri: http://localhost:8180/realms/saessak
```

```yaml
# 새싹농장 API
spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          issuer-uri: http://localhost:8180/realms/saessak
          audiences: farm-api
```

줄마다 방금 Keycloak에 만든 것과 짝이 있다. 등록이란 결국 양쪽에 같은 값을 적어 두는 일이다.

![Keycloak에 적은 여섯 값과 새싹농장 웹, 새싹농장 API의 설정이 짝을 이루는 모습](/images/study-oauth/22-same-values-light.png)
![Keycloak에 적은 여섯 값과 새싹농장 웹, 새싹농장 API의 설정이 짝을 이루는 모습](/images/study-oauth/22-same-values-dark.png)

시크릿은 웹만 알고, `aud`에 넣을 이름은 API만 본다. 짝이 이렇게 갈리니 틀렸을 때 멈추는 자리도 갈린다. 그림의 번호대로 값을 하나씩 일부러 틀려 보았다.

| 틀린 값 | 멈추는 곳 | 보이는 말 |
|---|---|---|
| 1. 발급자의 주소 | API의 401 | `The iss claim is not valid` |
| 2. `client-id` | Keycloak의 화면 | `Client not found.` |
| 3. 시크릿 | 웹의 로그 | `Invalid client or Invalid client credentials` |
| 4. 돌아올 주소 | Keycloak의 화면 | `Invalid parameter: redirect_uri` |
| 5. 스코프 | 웹의 로그 | `Invalid scopes: … fields.read` |
| 6. 대상 | API의 401 | `The aud claim is not valid` |

거꾸로 읽으면 진단표가 된다. 브라우저가 Keycloak의 화면에서 멈췄으면 2번과 4번을 본다. 웹으로 돌아온 다음 실패하면 3번과 5번이다. 로그인은 됐는데 밭이 나오지 않으면 1번과 6번이고, 어느 쪽인지는 API가 보낸 401의 `WWW-Authenticate` 헤더에 적혀 있다. 1번을 웹에서 틀리면 더 일찍 드러난다. 뜰 때 설정 문서를 읽지 못해 웹이 아예 켜지지 않는다.

## 3. 요청 하나를 끝까지

API에 민지의 밭 둘을 미리 넣어 두고 두 앱을 띄운다. 아직 로그인하지 않은 민지가 `http://localhost:8090/`을 연다. 첫 화면은 누구에게나 열리지만 밭 목록은 그렇지 않다. 화면의 스크립트가 목록을 달라고 하는 순간부터 따라가 보자. 괄호 안의 번호는 아래 그림의 번호와 같다.

스크립트가 `/bff/fields`를 부르면(1) 웹은 세션에 아무도 없는 것을 보고 401로 답한다(2). 19장에서 만든 대로 스크립트는 민지를 로그인하러 보낸다. 민지가 Keycloak의 로그인 화면에서 비밀번호를 넣으면(3) Keycloak은 코드를 들려 웹으로 돌려보낸다(4, 5). [6장](/study/oauth/06-authorization-code-flow)에서 본 그대로다.

코드를 받은 웹은 Keycloak에 직접 말을 건다(6). 코드를 토큰으로 바꾸고, 공개 키를 받아 ID 토큰을 확인하고, 사용자 정보를 받아 온다. 확인이 끝나면 세션을 새로 만들어 쿠키를 심고, 민지를 첫 화면으로 돌려보낸다(7).

화면이 다시 뜨자 스크립트가 `/bff/fields`를 한 번 더 부른다(8). 이번에는 세션에 민지가 있다. 웹은 맡아 두었던 민지의 액세스 토큰을 꺼내 붙이고 API의 `/fields`를 부른다(9). 필요한 줄만 남기면 이런 요청이다.

```http
GET /fields HTTP/1.1
Host: localhost:8092
Authorization: Bearer eyJhbGciOiJSUzI1NiIs…
```

API는 이 토큰에 서명한 키를 아직 본 적이 없어서 Keycloak에서 공개 키를 받아 온다(10). 그 키로 서명을 확인하고, 발급자와 대상과 만료와 스코프까지 본 다음에야 민지의 밭을 찾는다(11). 토큰의 `sub`가 민지를 가리키므로 준호의 밭은 섞이지 않는다.

```http
HTTP/1.1 200
Content-Type: application/json

[
  { "id": 1, "name": "앞밭" },
  { "id": 2, "name": "비닐하우스" }
]
```

웹이 이 목록을 받아(12) 화면에 넘기면 스크립트가 민지에게 그려 준다.

![민지의 화면이 보낸 요청 하나가 새싹농장 웹, Keycloak, 새싹농장 API를 거쳐 밭 목록으로 돌아오는 순서](/images/study-oauth/22-one-request-light.png)
![민지의 화면이 보낸 요청 하나가 새싹농장 웹, Keycloak, 새싹농장 API를 거쳐 밭 목록으로 돌아오는 순서](/images/study-oauth/22-one-request-dark.png)

토큰이 지나간 자리를 짚어 보자. 액세스 토큰은 6번에서 웹에 들어와 9번에서 API로 갔다. 브라우저와 웹 사이에는 세션 쿠키만 오갔다. [17장](/study/oauth/17-token-storage-bff)에서 본 BFF가 하던 일을 이 웹이 그대로 하고 있다.

### 인가 서버가 불리는 때

모든 앱의 로그인을 맡았으니 Keycloak은 쉴 틈이 없을 것 같다. 받은 요청을 세어 보면 생각보다 적다.

| 일어난 일 | 웹과 API가 Keycloak에 보낸 요청 |
|---|---|
| 민지가 로그인함 | 셋. 토큰, 공개 키, 사용자 정보 |
| API가 첫 토큰을 받음 | 둘. 설정 문서, 공개 키 |
| 그 뒤 밭 목록을 열 번 엶 | 없음 |

웹은 세션으로 민지를 알아보고 API는 받아 둔 공개 키로 토큰을 확인하므로, 그 사이에는 물을 일이 없다. 다음 차례는 액세스 토큰이 끝나 갈 때 온다. Spring은 만료를 1분 앞두고부터 새 토큰을 받는다. 5분짜리 토큰이라면 4분이 지난 뒤의 첫 요청에서 갱신이 한 번 일어난다.

### 인가 서버가 멈추면

그래서 인가 서버가 멈춰도 모든 것이 한꺼번에 무너지지는 않는다. 민지가 쓰고 있는 도중에 Keycloak으로 가는 길을 끊어 보았다. 오래 기다리지 않으려고 액세스 토큰의 수명을 90초로 줄여 두었다. 25초 뒤에도 밭 목록은 잘 나왔다. 31초가 되어 갱신할 때가 오자 웹은 새 토큰을 받지 못했다. 이때부터는 밭 목록 대신 503이 온다. 그래도 민지의 세션은 지우지 않는다. 19장에서 정한 대로, 답을 듣지 못했을 뿐 거절당한 것은 아니기 때문이다. 길을 다시 이으면 민지는 로그인하지 않고도 목록을 본다.

실습의 5분짜리 토큰이라면 길어야 4분을 버티는 셈이다. 그 전에 API가 공개 키 목록을 다시 읽을 때가 되면 더 일찍 멈춘다. 20장에서 보았듯 받아 둔 목록은 5분만 믿기 때문이다. 새로 로그인하는 사람은 첫 순간부터 막힌다. 모든 앱의 로그인을 한 곳에 모았다면 그 한 곳은 여러 대로 돌려야 한다. 방법은 Keycloak 스터디의 [24장](/study/keycloak/24-clustering)에 있다.

### 앱이 컨테이너 안에 있을 때

지금까지는 두 앱을 내 컴퓨터에서 바로 돌렸다. 앱까지 컨테이너로 묶으면 잘 되던 로그인이 깨진다. 같은 Keycloak을 부르는 이름이 둘이 되기 때문이다.

![브라우저는 localhost:8180으로, 컨테이너 안의 웹과 API는 keycloak:8080으로 같은 Keycloak을 부르는 모습](/images/study-oauth/22-two-names-light.png)
![브라우저는 localhost:8180으로, 컨테이너 안의 웹과 API는 keycloak:8080으로 같은 Keycloak을 부르는 모습](/images/study-oauth/22-two-names-dark.png)

컨테이너 안에서 `localhost`는 그 컨테이너 자신이다. 설정을 그대로 두고 띄우면 웹은 자기 안의 8180번을 두드리다 켜지지 못한다. 로그에서 필요한 두 줄만 옮기면 이렇다.

```text
Unable to resolve Configuration with the provided Issuer of "http://localhost:8180/realms/saessak"
Caused by: java.net.ConnectException: Connection refused
```

컨테이너끼리 부르는 이름인 `http://keycloak:8080`으로 바꾸면 웹은 켜진다. 이번에는 브라우저가 길을 잃는다. 이름을 정해 주지 않은 Keycloak은 자기를 부른 이름으로 대답한다. 그래서 웹이 읽어 간 설정 문서에는 로그인 화면의 주소까지 `http://keycloak:8080/…`으로 적혀 있다. 웹은 민지를 그리로 보내고, 민지의 브라우저는 그런 이름을 모른다.

그림의 아래 칸이 실마리다. 앱은 토큰의 `iss`를 설정에 적힌 발급자와 글자 그대로 견주는데, `iss`에는 이름이 하나만 들어간다. 그러니 둘 가운데 하나를 진짜 이름으로 정하고, 다른 하나는 길을 찾는 데만 써야 한다. 브라우저가 쓰는 쪽이 진짜 이름이 된다.

대개는 두 이름을 쓸 일부터 만들지 않는 편이 낫다. 개발할 때는 Keycloak만 컨테이너로 띄우고 앱은 밖에서 돌린다. 운영에서는 브라우저도 서버도 `https://auth.saessak.example`이라는 한 이름을 부른다. 두 경우 모두 2절의 설정이 그대로 통한다. 통합 시험처럼 앱까지 컨테이너에 넣어야 할 때만 다음 셋을 함께 바꾼다.

1. Keycloak의 이름을 브라우저가 쓰는 주소로 고정한다. 환경 변수 `KC_HOSTNAME`에 `http://localhost:8180`을 준다.
2. API에는 발급자로 고정한 주소를, 공개 키를 받을 곳으로 안쪽 주소를 적는다.
3. 웹에는 브라우저가 갈 주소와 서버가 부를 주소를 나눠 적는다.

API는 한 줄만 늘어난다. 발급자는 견줄 때만 쓰고, 키는 `jwk-set-uri`로 받아 온다.

```yaml
spring.security.oauth2.resourceserver.jwt:
  issuer-uri: http://localhost:8180/realms/saessak
  jwk-set-uri: http://keycloak:8080/realms/saessak/protocol/openid-connect/certs
  audiences: farm-api
```

웹은 `issuer-uri`를 쓰지 못하고 주소를 하나씩 적어야 해서 손이 더 간다. 전체 설정은 아래에 접어 두었다.

컨테이너를 새로 띄우는 대신, 같은 서버를 `localhost`와 `127.0.0.1`이라는 두 이름으로 불러 시험해 보았다. 앞의 것이 바깥 이름, 뒤의 것이 안쪽 이름 노릇을 한다. 셋을 모두 바꾸자 로그인도, API 호출도, 토큰 갱신도 됐다. 1번을 빼면 웹이 사용자 정보를 부르는 자리에서 401이 났다. 토큰에는 바깥 이름이 적혀 있는데, 안쪽 이름으로 불린 Keycloak은 그것을 남이 만든 토큰으로 보기 때문이다.

::: details 웹의 설정과, 하나씩 적으면 빠지는 두 가지
시험할 때 쓴 `127.0.0.1` 자리에 `keycloak:8080`을 적어 옮겼다. 이름을 고정하는 일은 서버 전체의 `KC_HOSTNAME` 대신 Realm의 `Frontend URL`로 했다. 하는 일은 같고 미치는 범위만 Realm 하나로 좁다.

```yaml
# application-docker.yml. client-id와 시크릿, 스코프는 원래 설정을 그대로 쓴다
keycloak:
  outside: http://localhost:8180/realms/saessak    # 브라우저가 가는 주소이자 토큰의 iss
  inside: http://keycloak:8080/realms/saessak      # 컨테이너끼리 부르는 주소
spring:
  security:
    oauth2:
      client:
        registration:
          keycloak:
            provider: keycloak-inside
            authorization-grant-type: authorization_code
            redirect-uri: "{baseUrl}/login/oauth2/code/{registrationId}"
        provider:
          keycloak-inside:
            authorization-uri: ${keycloak.outside}/protocol/openid-connect/auth
            token-uri: ${keycloak.inside}/protocol/openid-connect/token
            jwk-set-uri: ${keycloak.inside}/protocol/openid-connect/certs
            user-info-uri: ${keycloak.inside}/protocol/openid-connect/userinfo
            user-name-attribute: sub
```

이것만으로도 로그인은 되지만 조용히 빠지는 것이 둘 있다. 설정 문서를 읽지 않았으니 웹은 ID 토큰의 `iss`를 무엇과 견줘야 할지 모르고, 로그아웃할 때 Keycloak까지 보낼 주소도 모른다. 등록 정보를 만든 다음 두 값을 채워 준다.

```kotlin
/** 주소를 하나씩 적으면 빠지는 두 가지, 견줄 발급자와 로그아웃 주소를 채운다 */
@Configuration
@Profile("docker")
class KeycloakInDocker {
    @Bean
    fun clientRegistrationRepository(
        properties: OAuth2ClientProperties,
        @Value("\${keycloak.outside}") outside: String,
    ): ClientRegistrationRepository = InMemoryClientRegistrationRepository(
        OAuth2ClientPropertiesMapper(properties).asClientRegistrations().values.map {
            ClientRegistration.withClientRegistration(it)
                .issuerUri(outside)
                .providerConfigurationMetadata(mapOf("end_session_endpoint" to "$outside/protocol/openid-connect/logout"))
                .build()
        },
    )
}
```

채우기 전에는 로그아웃을 눌러도 웹의 첫 화면으로만 돌아갔고, 채운 뒤에는 Keycloak의 로그아웃 주소로 갔다. 발급자를 일부러 다르게 적으면 `The ID Token contains invalid claims`라는 오류로 로그인이 멈춘다.
:::

## 4. 앱이 스스로 등록하기

2절에서는 소라가 콘솔에 앉아 앱을 등록한 셈이다. 그런데 서로 미리 만날 수 없는 앱도 있다. 누군가 만든 프로그램이 오늘 처음 새싹농장의 인가 서버를 찾아와 민지의 로그인을 받으려는 경우다. 이런 앱이 요청을 보내 스스로 등록하게 하는 규격이 **동적 클라이언트 등록**(Dynamic Client Registration, DCR)이고, [RFC 7591](https://www.rfc-editor.org/rfc/rfc7591.html)이 정했다.

AI 프로그램이 처음 보는 서버에 붙을 때 이 방법을 많이 썼는데, 지금은 다른 방법으로 옮겨 가는 중이다. 그 까닭은 [28장](/study/oauth/28-ai-agents)에서 본다. 여기서는 한 번 해 보며 무엇이 돌아오는지 확인한다. 우리 회사의 앱을 자동으로 등록하려는 것이라면 이 규격을 쓸 일이 아니다. 그 방법은 Keycloak 스터디의 [27장](/study/keycloak/27-admin-api)에 있다.

수확일지가 스스로 등록하러 왔다고 하자. 등록할 주소는 [14장](/study/oauth/14-discovery-jwks-userinfo)의 설정 문서에 `registration_endpoint`로 적혀 있다. 아무나 부를 수 있는 주소는 아니어서, 소라가 한 번만 쓸 수 있는 등록용 토큰을 만들어 건넸다. 수확일지는 자기 이름과 돌아올 주소를 적고, OIDC로 로그인할 생각이니 `scope`에 `openid`도 적었다.

```http
POST /realms/saessak/clients-registrations/openid-connect HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOiJIUzUxMiIs…
Content-Type: application/json

{
  "client_name": "수확일지",
  "redirect_uris": ["https://diary.example/callback"],
  "scope": "openid"
}
```

```http
HTTP/1.1 403 Forbidden
Content-Type: application/json

{
  "error": "insufficient_scope",
  "error_description": "Policy 'Allowed Client Scopes' rejected request to client-registration service. Details: Not permitted to use specified clientScope"
}
```

거절당했다. Keycloak에는 들어오는 앱이 청할 수 있는 스코프의 목록이 있고, `openid`는 거기에 없다. 이 줄을 지우고 다시 보내자 통과했다. 등록할 때 적지 않았어도 로그인할 때는 `openid`를 청할 수 있으니 잃는 것도 없다. 필요한 줄만 남긴 응답이다.

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "client_id": "261e26a4-adbd-425b-a564-801908212abe",
  "client_secret": "bbtIMI2Tj4GPWVQa…",
  "client_name": "수확일지",
  "redirect_uris": ["https://diary.example/callback"],
  "registration_client_uri": "http://localhost:8180/realms/saessak/clients-registrations/openid-connect/261e26a4-…",
  "registration_access_token": "eyJhbGciOiJIUzUxMiIs…"
}
```

소라가 콘솔에서 하던 일을 요청 하나가 대신했다. `client_id`는 앱이 고르는 것이 아니라 인가 서버가 지어 준다. 맨 아래의 두 값은 이 등록을 나중에 고치거나 지울 때 쓰는 주소와 토큰이다. 등록용 토큰은 한 번을 다 썼으므로, 같은 요청을 다시 보내자 401이 왔다.

### 등록 주소를 함부로 열지 않는다

등록이 끝난 앱은 그 순간부터 우리 인가 서버가 아는 앱이다. 무슨 뜻인지 보려고 돌아올 주소를 `http://localhost:8099/*`처럼 별표로 적어 보냈는데, 그대로 등록됐다. 그다음 새싹농장 웹에 로그인해 둔 민지의 브라우저로 이 앱의 로그인 주소를 열었다. 로그인 화면도 동의 화면도 나오지 않고 코드가 곧바로 그 주소로 나갔다. 코드를 바꿔 받은 토큰으로는 민지의 이름과 이메일을 읽을 수 있었다.

[4장](/study/oauth/04-what-oauth-solves)에서 민지가 동의 화면을 만난 것은 소라가 수확일지를 등록하면서 켜 두었기 때문이다. 스스로 등록한 앱에는 그것을 챙겨 준 사람이 없다. 그러니 등록용 토큰은 기간과 횟수를 정해 아는 상대에게만 주고, 들어온 앱은 사람이 확인한 뒤에 쓰게 한다. 토큰을 만들고 들어올 앱의 조건을 정하는 법은 Keycloak 스터디의 [5장](/study/keycloak/05-clients) 6절에 있다.

## 5. 운영으로 가기 전에

실습의 인가 서버는 연습하기 좋게 빗장을 풀어 둔 서버다. 그대로 올리면 안 되는 것을 점검표로 모았다.

1. 모든 주소를 `https`로 연다. 실습의 `http`에서는 비밀번호도 토큰도 그대로 읽힌다.
2. 인가 서버의 주소를 하나로 정해 고정한다. 그 주소가 `iss`가 되므로 문을 연 뒤에는 바꾸지 않는다.
3. 돌아올 주소에 별표를 쓰지 않는다. 실습 환경의 `http://localhost:8090/*`을 옮겨 오지 않는다.
4. 사람이 로그인하는 앱마다 PKCE를 요구하게 켠다.
5. API마다 `aud`를 확인하고, 어느 토큰에 어느 API의 이름을 넣을지 정한다.
6. 다른 회사의 앱에는 동의 화면을 켠다.
7. 연습용 계정과 시크릿을 모두 버리고, 관리자에게는 두 번째 인증을 건다.
8. 관리 콘솔과 등록 주소를 회사 밖에 열지 않는다.
9. 서버를 두 대 이상 두고, DB를 백업해 한 번은 되살려 본다.
10. 로그인 실패와 토큰 재사용을 기록하고 알림을 건다([25장](/study/oauth/25-observability)).

앞의 여섯은 이 스터디에서 까닭을 배운 것이고, 뒤의 넷은 서버를 돌보는 일이다. 앱마다 무엇을 켜는지는 Keycloak 스터디의 [5장](/study/keycloak/05-clients)에, 운영 모드로 띄우며 정할 것은 [23장](/study/keycloak/23-production-config)에 있다.

::: tip 핵심 정리
- 인가 서버는 직접 만들지 않는다. 맡기는 서비스, 직접 띄우는 제품, 프레임워크의 부품 가운데 우리에게 남는 일을 보고 고른다.
- 등록은 양쪽에 같은 값을 적는 일이다. 발급자의 주소, `client_id`, 시크릿, 돌아올 주소, 스코프, 대상이 짝을 이룬다.
- 인가 서버의 화면에서 멈추면 `client_id`와 돌아올 주소를, 웹에서 멈추면 시크릿과 스코프를, API가 401이면 `iss`와 `aud`를 본다.
- 로그인한 뒤의 요청에는 인가 서버가 거의 불리지 않는다. 멈추면 길어야 토큰을 갱신할 때까지 버틴다.
- 인가 서버를 부르는 이름이 둘이면 `iss`가 어긋난다. 한 이름만 쓰게 하고, 꼭 둘이어야 하면 브라우저가 쓰는 쪽으로 고정한다.
- 앱이 스스로 등록하면 `client_id`가 돌아온다. 등록된 앱은 곧바로 코드를 받을 수 있으므로 등록 주소는 함부로 열지 않는다.
:::

## 다음 챕터

[23장](/study/oauth/23-sso-logout)에서는 이 인가 서버에 앱이 하나 더 붙는다. 한 번 로그인으로 두 앱에 들어가고, 나올 때는 무엇을 함께 끊어야 하는지 따라간다.
