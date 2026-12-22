---
title: "토큰 교환과 대리 로그인"
description: "새싹농장 API가 민지의 요청을 처리하다 알림 서비스를 부를 때 토큰을 바꿔 받는 법, 소라가 민지의 화면을 확인하는 대리 로그인, 둘이 남기는 흔적을 다룬다."
date: 2026-12-22
tags: [Keycloak, 토큰 교환, 대리 로그인, RFC 8693]
prev: /study/keycloak/12-saml
next: /study/keycloak/14-auth-flow
---

# 토큰 교환과 대리 로그인

::: info 학습 목표
- 받은 토큰을 다음 서비스에 그대로 넘기면 생기는 문제를 `aud`와 `azp`로 설명할 수 있다.
- 토큰 교환을 켜고, `scope`와 `audience`를 골라 다음 서비스만 쓸 수 있는 토큰을 받을 수 있다.
- 대리 로그인을 누구에게 어디까지 허락할지 정하고 설정할 수 있다.
- 이벤트와 토큰의 `act`를 보고 누가 누구를 대신했는지 찾을 수 있다.
:::

::: tip 시작하기 전에
토큰의 `aud`를 정하는 법은 [9장](/study/keycloak/09-client-scope-mapper)에, 소라에게 관리자 권한을 나눠 주는 법은 [8장](/study/keycloak/08-roles-groups)에 있다. 이 장은 8장 5절에서 `farm-web`의 `Full scope allowed`를 끄고, 6절에서 소라에게 사용자를 보는 권한을 준 Realm에서 이어 간다. 그 뒤에 `realm.py`로 Realm을 다시 만들었다면 8장의 명령부터 다시 돌린다.
:::

민지가 새싹농장 웹에서 3번 밭을 열고 "준호에게 알리기"를 눌렀다. 새싹농장 API는 밭 정보를 읽어 알림에 쓸 문장을 만든다. 문자와 푸시를 보내는 일은 따로 도는 알림 서비스가 맡고 있으니, 이제 그쪽을 불러야 한다. 알림 서비스도 아무 요청이나 받지는 않고 토큰을 요구한다. 마침 새싹농장 API에는 민지의 요청에 실려 온 토큰이 있다. 이것을 그대로 넘기면 될까?

같은 날 오후 소라는 민지의 전화를 받았다. 화면에 밭이 하나도 보이지 않는다는 것이다. 민지의 화면을 직접 봐야 알겠는데 비밀번호를 물어볼 수는 없다.

앞의 일은 서비스가 사용자를 대신해 다른 서비스를 부르는 것이고, 뒤의 일은 사람이 사용자를 대신해 로그인하는 것이다. 말로는 비슷하지만 Keycloak에서는 서로 다른 기능이 맡는다. 1절과 2절이 앞의 것을, 3절과 4절이 뒤의 것을 다룬다.

## 1. 서비스가 서비스를 부를 때

새싹농장 API가 받은 토큰에서 필요한 줄만 남기면 이렇다.

```json
{
  "iss": "http://localhost:8180/realms/saessak",
  "sub": "3b113333-e200-45bc-872e-a5807edf895a",
  "azp": "farm-web",
  "aud": "farm-api",
  "scope": "openid profile email fields.read",
  "exp": 1797904185
}
```

9장에서 본 대로 `aud`는 이 토큰을 누가 받을 것인지를 적은 칸이다. `farm-api`가 있어서 새싹농장 API는 이 토큰을 받아들였다. 알림 서비스의 이름은 없다. 그대로 넘기면 알림 서비스는 자기 앞으로 온 토큰이 아니라며 거절한다.

그렇다면 처음부터 `aud`에 알림 서비스까지 적어 두면 어떨까? 요청은 통한다. 그 대신 토큰 하나가 두 곳의 문을 열게 된다. 알림 서비스의 로그에 이 토큰이 남았고 누군가 그것을 주웠다고 하자. 주운 사람은 새싹농장 API에도 민지로 들어가 밭을 볼 수 있다. 알림 서비스에 필요했던 것은 알림을 보내는 권한 하나였는데, 민지가 새싹농장 웹에 맡긴 권한이 통째로 건너갔기 때문이다.

기록도 어긋난다. `azp`는 토큰을 받아 간 앱을 적는 칸이라 여전히 `farm-web`이다. 알림 서비스의 기록에는 새싹농장 웹이 부른 것으로 남고, 새싹농장 API가 가운데 있었다는 사실은 사라진다.

새싹농장 API가 자기 이름으로 토큰을 받는 방법도 있다. [6장](/study/keycloak/06-service-account)에서 배운 서비스 계정이다. 이번에는 민지가 사라진다. 토큰에는 서비스 계정만 적혀 있어서, 알림 서비스는 누구의 일로 보내는 알림인지 토큰으로는 알 수 없다. 두 토큰을 나란히 놓으면 정말 필요한 토큰의 모양이 드러난다.

| 알림 서비스에 내는 토큰 | `sub` | `aud` | `azp` |
|---|---|---|---|
| 받은 것을 그대로 | 민지 | 새싹농장 API | 새싹농장 웹 |
| 서비스 계정의 토큰 | 서비스 계정 | 알림 서비스 | 새싹농장 API |
| 필요한 토큰 | 민지 | 알림 서비스 | 새싹농장 API |

마지막 줄의 토큰을 얻는 방법이 **토큰 교환**(Token Exchange)이다. 새싹농장 API가 민지의 요청에 실려 온 토큰을 Keycloak에 내면, 사람은 그대로 두고 받을 곳만 알림 서비스로 바뀐 새 토큰이 나온다.

![받은 토큰을 그대로 넘기면 같은 토큰이 두 구간에 쓰이고, 교환하면 둘째 구간에 알림 서비스용 토큰이 쓰이는 비교](/images/study-keycloak/13-pass-vs-exchange-light.png)
![받은 토큰을 그대로 넘기면 같은 토큰이 두 구간에 쓰이고, 교환하면 둘째 구간에 알림 서비스용 토큰이 쓰이는 비교](/images/study-keycloak/13-pass-vs-exchange-dark.png)

위쪽에서는 같은 토큰이 두 구간에 쓰이고, 아래쪽에서는 구간마다 다른 토큰이 쓰인다. 그래서 아래쪽의 토큰은 하나가 새어 나가도 열 수 있는 문이 하나뿐이다. Spring으로 만든 API가 이 교환을 하는 코드는 [OAuth 스터디 20장](/study/oauth/20-spring-resource-server)에 있다.

## 2. 표준 토큰 교환

### 알림 서비스를 등록하고 스위치를 켠다

Keycloak이 알림 서비스를 알아야 `aud`에 그 이름을 적을 수 있다. 준비는 9장에서 새싹농장 API에 한 것과 같다. 알림 서비스를 `farm-notify`라는 클라이언트로 등록하고, `notify.send`라는 클라이언트 스코프를 만들어 `aud`에 `farm-notify`를 넣는 `Audience` 매퍼를 단다. 이 스코프는 `farm-api`에 `Optional`로 붙인다. 알림 서비스를 부르는 것은 새싹농장 웹이 아니라 새싹농장 API이기 때문이다.

그다음 교환을 켠다. 켜는 곳은 교환을 요청하는 클라이언트, 곧 `farm-api`다. `Settings` 탭의 `Capability config`에서 `Standard Token Exchange`를 고르고 저장한다. 서버에는 이 기능이 이미 켜져 있어서 서버 옵션은 건드리지 않는다.

![farm-api 클라이언트의 Capability config에서 Standard Token Exchange를 고른 모습](/images/study-keycloak/13-exchange-switch-light.png)
![farm-api 클라이언트의 Capability config에서 Standard Token Exchange를 고른 모습](/images/study-keycloak/13-exchange-switch-dark.png)

::: details 같은 준비를 Admin API로
[2장](/study/keycloak/02-quickstart)에서 쓴 `realm.py`가 있는 폴더에서 돌린다. `jq`가 필요하다.

```bash
KC=http://localhost:8180/admin/realms/saessak
api() { curl -s -H "Authorization: Bearer $(python3 realm.py --token)" -H "Content-Type: application/json" "$@"; }

# 알림 서비스를 등록하고, 그 이름을 aud에 넣는 스코프를 만든다
api -X POST $KC/clients -d '{"clientId": "farm-notify", "name": "알림 서비스", "standardFlowEnabled": false}'
api -X POST $KC/client-scopes -d '{
  "name": "notify.send", "protocol": "openid-connect",
  "attributes": {"include.in.token.scope": "true"},
  "protocolMappers": [{
    "name": "farm-notify audience", "protocol": "openid-connect", "protocolMapper": "oidc-audience-mapper",
    "config": {"included.client.audience": "farm-notify", "access.token.claim": "true"}
  }]
}'

# farm-api에 Optional로 붙이고 교환을 켠다
API=$(api "$KC/clients?clientId=farm-api" | jq -r '.[0].id')
SCOPE=$(api $KC/client-scopes | jq -r '.[] | select(.name == "notify.send").id')
api -X PUT $KC/clients/$API/optional-client-scopes/$SCOPE
api $KC/clients/$API | jq '.attributes["standard.token.exchange.enabled"] = "true"' | api -X PUT $KC/clients/$API -d @-
```
:::

### 바꿔 달라고 요청한다

이제 새싹농장 API가 토큰 엔드포인트에 요청을 보낸다. 민지의 요청에 실려 온 토큰은 `subject_token`에 담고, 자기가 누구인지는 `Authorization` 헤더로 증명한다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Authorization: Basic ZmFybS1hcGk6ZmFybS1hcGktc2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:token-exchange
&subject_token=eyJhbGciOiJS…
&subject_token_type=urn:ietf:params:oauth:token-type:access_token
&scope=notify.send
&audience=farm-notify
```

돌아온 응답에서 필요한 줄만 남기면 이렇다.

```json
{
  "access_token": "eyJhbGciOiJS…",
  "expires_in": 284,
  "token_type": "Bearer",
  "scope": "profile email notify.send",
  "issued_token_type": "urn:ietf:params:oauth:token-type:access_token"
}
```

새 토큰을 풀어 원래 토큰과 견주면 무엇이 바뀌었는지 보인다.

| 클레임 | 원래 토큰 | 바꾼 토큰 |
|---|---|---|
| `sub` | 민지의 ID | 민지의 ID |
| `sid` | 로그인한 세션 | 같은 세션 |
| `aud` | `farm-api` | `farm-notify` |
| `azp` | `farm-web` | `farm-api` |
| `scope` | `… fields.read` | `… notify.send` |
| `exp` | `1797904185` | `1797904185` |

사람과 세션은 그대로이고, 받을 곳과 요청한 쪽이 바뀌었다. 스코프는 원래 토큰에서 물려받지 않는다. `farm-api`에 붙은 스코프로 새로 정해지므로 `fields.read`는 사라지고 `notify.send`가 들어왔다.

끝나는 시각은 바뀌지 않았다. 로그인하고 16초 뒤에 교환했더니 `expires_in`이 300이 아니라 284로 왔다. 새 토큰이 원래 토큰보다 오래 살 수 있다면, 만료가 가까운 토큰을 바꾸고 또 바꿔 끝없이 늘려 쓸 수 있을 것이다. 그래서 26.8.2부터는 원래 토큰의 만료 시각을 넘기지 못한다.

여기까지를 "준호에게 알리기" 한 번에 끼워 넣으면 다음 순서가 된다.

![새싹농장 API가 받은 토큰을 Keycloak에서 알림 서비스용으로 바꾼 다음 알림 서비스를 부르는 순서](/images/study-keycloak/13-exchange-flow-light.png)
![새싹농장 API가 받은 토큰을 Keycloak에서 알림 서비스용으로 바꾼 다음 알림 서비스를 부르는 순서](/images/study-keycloak/13-exchange-flow-dark.png)

4번에서 Keycloak은 요청한 앱이 원래 토큰의 `aud`에 있는지 확인한다. 새싹농장 API 앞으로 온 토큰이라 새싹농장 API가 바꿀 수 있었다. 7번의 알림 서비스도 `aud`에서 자기 이름을 찾고, 누구의 일인지는 `sub`에서 읽는다.

3번과 5번은 직접 해 볼 수 있다. `login.py`가 있는 폴더에서 다음처럼 친다. 응답에서 토큰만 꺼내려고 `jq`를 쓴다.

```bash
TOKEN=$(python3 login.py saessak farm-web minji --scope "openid fields.read" --quiet | jq -r .access_token)
curl -s -u farm-api:farm-api-secret \
  http://localhost:8180/realms/saessak/protocol/openid-connect/token \
  -d grant_type=urn:ietf:params:oauth:grant-type:token-exchange \
  -d subject_token=$TOKEN \
  -d subject_token_type=urn:ietf:params:oauth:token-type:access_token \
  -d scope=notify.send -d audience=farm-notify
```

### `scope`로 더하고 `audience`로 줄인다

두 파라미터는 방향이 반대다. 하나씩 빼고 보내 보면 드러난다.

| 요청에 적은 것 | 결과 |
|---|---|
| `scope`와 `audience` | `aud`에 `farm-notify`만 남는다 |
| `scope=notify.send`만 | `aud`에 `farm-notify`와 `account`가 있다 |
| `audience=farm-notify`만 | 400 `Requested audience not available: farm-notify` |
| 둘 다 없음 | `aud`에 `account`만 있다 |

`aud`에 이름을 넣는 것은 스코프에 달린 매퍼다. `account`는 민지에게 계정 콘솔의 역할이 있어서 따라 들어온 이름이다. 8장에서 새싹농장 웹의 `Full scope allowed`는 껐지만 `farm-api`의 것은 아직 켜져 있다. `audience`는 이렇게 들어간 이름 가운데 남길 것을 고르기만 한다. 그래서 셋째 줄처럼 들어간 적 없는 이름을 고르면 더해 주지 않고 거절한다. 실제로는 첫 줄처럼 둘을 함께 적어, 필요한 곳 하나만 남긴다.

### 어디까지 얻을 수 있나

교환은 새 토큰이 나오는 문이므로 얼마나 열려 있는지 알아 둬야 한다. 먼저, 남의 앞으로 온 토큰은 바꿀 수 없다. 알림 서비스가 새싹농장 웹의 토큰을 주웠다고 치고 교환을 요청해 보니 403 `Client is not within the token audience`가 났다. 휴대폰 앱처럼 비밀을 지킬 수 없는 공개 클라이언트의 요청도 받지 않는다. 사람을 바꾸는 방법도 없어서 새 토큰의 `sub`는 언제나 원래 토큰의 사람이다.

스코프는 사정이 다르다. 실습 Realm의 `farm-api`에는 `fields.write`도 `Optional`로 붙어 있다. 민지가 새싹농장 웹에 `fields.read`만 맡긴 토큰을 `scope=fields.write`로 바꿔 달라고 하자, 밭을 고치는 스코프가 든 토큰이 나왔다. 민지가 본래 할 수 있는 일을 넘어서지는 않지만, 민지가 새싹농장 웹에 맡긴 것보다는 커졌다. 교환으로 받을 수 있는 스코프를 정하는 것은 원래 토큰이 아니라 교환을 요청하는 클라이언트이기 때문이다.

그래서 `farm-api`의 `Optional` 스코프는 다음 서비스를 부르는 데 쓰는 `notify.send`만 남기고 뗀다. 떼고 나서 같은 요청을 보내면 400 `Invalid scopes: fields.write`로 끝난다. 새싹농장 API가 `fields.write`를 확인하는 쪽이라고 해서 이 스코프가 `farm-api`에 붙어 있어야 하는 것은 아니다. 그 스코프로 토큰을 받는 앱에만 붙어 있으면 된다.

원래 토큰에 있던 스코프만 허락하는 더 엄한 방법도 있다. [5장](/study/keycloak/05-clients)의 클라이언트 정책에 `downscope-assertion-grant-enforcer`를 걸면, 원래 토큰에 없던 스코프를 요청할 때 400이 난다. 이때는 `notify.send`도 원래 토큰에 들어 있어야 하므로 새싹농장 웹이 로그인할 때부터 요청해야 한다. 뒤에 어떤 서비스가 있는지 앞의 앱까지 알아야 한다는 뜻이라, 더 조심해야 할 서비스에만 거는 편이 낫다.

걸기 전에 `aud`를 무엇이 채우는지 본다. 이 규칙은 바꾼 토큰에 남길 스코프의 이름부터 모은다. 원래 토큰의 `scope`에 적힌 이름과, `Include in token scope`를 꺼 둔 `Default` 스코프의 이름이다. 여기에 없는 스코프는 [매퍼까지 함께 뺀다](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/services/clientpolicy/executor/DownscopeAssertionGrantEnforcerExecutor.java). 9장에서 본 전용 스코프(`…-dedicated`)는 어느 쪽에도 들지 않는다. 전용 스코프의 `Audience` 매퍼로 `aud`를 채우던 클라이언트에 걸어 보니, 제대로 바꾼 토큰에서도 `aud`가 사라졌다. 그런 매퍼는 `Include in token scope`를 끈 `Default` 스코프로 옮겨 두면 남는다.

### 바꾼 뒤에 알아 둘 것

바꾼 토큰은 원래 토큰과 따로 산다. 원래 토큰을 폐기한 뒤에도 바꾼 토큰은 살아 있었다. 공식 안내서가 액세스 토큰의 수명을 짧게 두라고 당부하는 까닭이다([토큰 교환 안내서](https://www.keycloak.org/securing-apps/token-exchange)). 리프레시 토큰은 기본으로 주지 않는다. 새싹농장 API는 민지의 다음 요청에 실려 온 토큰으로 다시 바꾸면 되므로 아쉬울 것이 없다. 한 요청에서 알림을 여러 번 보낸다면 바꾼 토큰을 만료까지 기억해 두고 다시 쓴다. 그러지 않으면 알림마다 Keycloak을 한 번씩 더 부르게 된다.

교환은 이벤트로도 남는다. 저장을 켜 두면(4절) `TOKEN_EXCHANGE` 이벤트에 교환을 요청한 `farm-api`, 원래 토큰을 받았던 `farm-web`, 받을 곳인 `farm-notify`, 사용자 `minji`가 함께 적힌다. 서비스가 셋, 넷으로 이어지면 토큰의 `azp`에는 마지막으로 바꾼 서비스만 남는다. 그럴 때 처음부터의 길을 되짚을 수 있는 곳이 이 이벤트다.

### 거절됐을 때

거절된 까닭은 응답의 `error_description`에 적혀 온다. 실습 서버에서 일부러 틀리게 보내 모은 것이다.

| `error_description` | 볼 곳 |
|---|---|
| `Standard token exchange is not enabled for the requested client` | 교환을 요청한 클라이언트의 스위치 |
| `Client is not within the token audience` | 원래 토큰의 `aud` |
| `Requested audience not available: …` | 요청의 `scope`, 그 스코프의 매퍼 |
| `Invalid scopes: …` | 클라이언트에 붙인 스코프 |
| `Parameter 'subject_token' supports access tokens only` | ID 토큰을 내지 않았는지 |
| `Invalid token` | 만료, 폐기, 로그아웃한 세션 |
| `Subject token with a delegation claim is not allowed …` | 대리 로그인한 토큰인지(4절) |

## 3. 관리자가 사용자 화면을 봐야 할 때

민지의 전화로 돌아가자. 여기서 쓰는 **대리 로그인**(Impersonation)은 토큰 교환의 한 갈래가 아니다. 교환은 서비스가 이미 받은 토큰을 다른 서비스용으로 바꾸는 일이고, 대리 로그인은 관리자의 브라우저를 다른 사용자로 로그인시키는 일이다. 관리 콘솔과 Admin API에만 있고, 토큰 엔드포인트로는 할 수 없다.

소라가 자기 계정으로 새싹농장 웹을 열어 보니 멀쩡하다. 민지에게만 생기는 문제라면 민지로 들어가 보는 수밖에 없다. 그렇다고 비밀번호를 물어보면 안 된다. 비밀번호를 말로 건네는 버릇이 생기고, 소라가 한 일까지 모두 민지가 한 것으로 남는다.

소라는 새싹농장 Realm의 관리 콘솔(`http://localhost:8180/admin/saessak/console/`)에 자기 계정으로 들어가 `Users`에서 민지를 연다. `Action`에서 `Impersonate`를 고르고 확인을 누르면 민지의 계정 콘솔이 열린다. 이 메뉴는 권한을 받은 사람에게만 열린다. 그 권한을 어떻게 줄지는 조금 뒤에 정하고, 먼저 무슨 일이 일어나는지 보자.

![소라로 로그인한 관리 콘솔에서 민지의 상세 화면을 열고 Action 메뉴의 Impersonate를 가리킨 모습](/images/study-keycloak/13-impersonate-light.png)
![소라로 로그인한 관리 콘솔에서 민지의 상세 화면을 열고 Action 메뉴의 Impersonate를 가리킨 모습](/images/study-keycloak/13-impersonate-dark.png)

이제 소라의 브라우저는 민지로 로그인돼 있다. 같은 브라우저로 새싹농장 웹을 열면 비밀번호를 묻지 않고 민지의 화면이 나온다. 콘솔이 뒤에서 보낸 요청을 보면 까닭을 알 수 있다. 필요한 줄만 남겼다.

```http
POST /admin/realms/saessak/users/3b113333-e200-45bc-872e-a5807edf895a/impersonation HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOiJS…

HTTP/1.1 200 OK
Set-Cookie: KEYCLOAK_IDENTITY=eyJhbGciOiJI…;Path=/realms/saessak/;Secure;HttpOnly;SameSite=None
Set-Cookie: KEYCLOAK_SESSION=q_abpVfDwjfX…;Path=/realms/saessak/;Max-Age=36000;Secure;SameSite=None

{"redirect":"http://localhost:8180/realms/saessak/account","sameRealm":true}
```

돌아온 것은 토큰이 아니라 쿠키다. [3장](/study/keycloak/03-core-concepts)에서 본 `Cookie` 단계가 이 쿠키를 보고 통과시키므로 어느 앱을 열어도 민지로 들어간다. Admin API로 직접 불러도 받는 것은 쿠키라서, 그것을 담을 브라우저가 있어야 쓸모가 있다.

응답의 `sameRealm`이 `true`이면 소라 자신의 로그인은 그 자리에서 끝난다. 둘이 같은 Realm에 있어서 한 브라우저가 두 사람의 쿠키를 함께 가질 수 없기 때문이다. 하던 일을 남겨 두려면 대리 로그인은 다른 브라우저 프로필에서 한다. 볼일이 끝나면 민지에서 로그아웃하는 것까지가 한 번의 일이다.

### 누구에게 허락할까

민지로 들어간 소라는 민지가 할 수 있는 일을 거의 다 할 수 있다. 어디서 막히는지 실습 Realm에서 확인해 보았다. 비밀번호를 바꾸거나 OTP, Passkey를 등록하려고 하면 민지의 비밀번호를 다시 묻는다. 여기까지는 안심할 만하다. 그런데 이메일은 계정 콘솔에서 아무것도 묻지 않고 바뀌었다.

::: warning 대리 로그인 권한은 계정을 넘겨받을 수 있는 권한이다
비밀번호 찾기를 켜 둔 Realm에서 민지의 이메일을 바꾼 다음 비밀번호 찾기를 눌러 보았다. 비밀번호를 다시 정하는 메일은 바꾼 주소로 갔다. 비밀번호 찾기가 켜져 있으면 대리 로그인을 할 수 있는 사람이 그 계정을 자기 것으로 만들 수도 있다는 뜻이다. 화면을 보는 권한쯤으로 여기고 나눠 주면 안 된다.
:::

가장 쉽게 주는 방법은 `realm-management` 클라이언트의 `impersonation` 역할이다. 이 역할이 있으면 Realm의 거의 모든 사용자로 들어갈 수 있다. 자기에게 없는 관리 역할을 가진 사람만 예외다. 소라가 Realm 관리자로 들어가 보려 하자 403이 났다. 이 예외가 없다면 소라는 관리자로 들어가 자기 권한을 얼마든지 늘릴 수 있을 것이다.

소라에게는 더 좁게 준다. 도움을 요청한 사람에게만, 요청한 동안에만 들어갈 수 있으면 충분하다. 8장 6절에서 소라는 이미 모든 사용자를 볼 수 있게 됐으니, 거기에 권한 하나만 더한다.

1. `needs-help`라는 그룹을 만든다. 도움을 요청한 사용자를 잠깐 넣어 둘 곳이다.
2. `Permissions`에서 `Create permission`을 누르고 `Groups`를 고른다. `Authorization scopes`에는 `impersonate-members`를, `Enforce access to`에는 방금 만든 그룹을 고른다.
3. `Assign existing policies`에서 8장에 만든, `operator` 역할을 보는 정책을 고르고 저장한다.

이렇게 해 두고 소라로 시험해 보았다. 콘솔에서는 들어갈 수 없는 사람의 `Impersonate`가 흐리게 나와 눌리지 않는다. 정말 막히는지 보려고 소라의 토큰으로 Admin API를 직접 불렀다.

| 들어가려는 계정 | 결과 |
|---|---|
| 그룹에 넣기 전의 민지 | 403으로 막힌다 |
| 그룹에 넣은 뒤의 민지 | 들어간다 |
| 그룹에 없는 준호 | 403으로 막힌다 |
| 그룹에서 뺀 뒤의 민지 | 403으로 막힌다 |

민지를 그룹에 넣고 빼는 일은 관리자가 한다. 소라가 직접 준호를 그룹에 넣어 보려 하자 이것도 403이었다. 누구로 들어갈지를 소라 혼자 정하지 못하는 셈이다. 상담이 끝나면 관리자가 민지를 그룹에서 뺀다. 소라의 권한은 손대지 않아도 들어갈 길이 닫힌다.

이렇게 좁혀 둔 소라에게 `impersonation` 역할까지 주면 안 된다. 8장에서 본 대로, 관리 역할을 가진 사람에게는 이 검사를 하지 않는다. 역할을 함께 주고 해 보니 그룹에 없는 준호로도 들어갈 수 있었다.

## 4. 흔적 남기기

며칠 뒤 민지가 물었다. 밭 이름이 바뀌어 있는데 자기는 바꾼 적이 없다는 것이다. 그날 소라가 민지로 들어가 있었다면 누가 한 일인지 가려낼 수 있어야 한다. 흔적은 두 곳에 남는다. 들어간 사실은 Keycloak이 알고, 들어가서 한 일은 새싹농장 API가 안다.

### Keycloak의 이벤트

대리 로그인을 허락하기 전에 이벤트 저장부터 켠다. 새 Realm은 이벤트를 저장하지 않고, 성공한 일은 서버 로그에도 나오지 않는다. 켜 두지 않으면 누가 들어갔는지 알 길이 없다. `Realm settings`의 `Events` 탭에서 `User events settings`를 열어 `Save events`를 켜고 보관할 기간을 정한다. 기간을 얼마로 할지는 [29장](/study/keycloak/29-events-monitoring)에서 다룬다.

켠 다음 소라가 민지로 들어가 새싹농장 웹을 열자 `Events` 메뉴에 이렇게 남았다.

![사용자 이벤트 목록에서 IMPERSONATE 줄을 펼쳐 impersonator에 sora가 적힌 것을 보이는 모습](/images/study-keycloak/13-impersonate-event-light.png)
![사용자 이벤트 목록에서 IMPERSONATE 줄을 펼쳐 impersonator에 sora가 적힌 것을 보이는 모습](/images/study-keycloak/13-impersonate-event-dark.png)

`IMPERSONATE` 줄의 `User ID`는 민지다. 들어간 사람이 아니라 들어간 계정이 적힌다. 소라의 이름은 줄을 펼쳐야 보이는 `impersonator`에 있다. 그 위의 `LOGIN`과 `CODE_TO_TOKEN`은 새싹농장 웹이 열리며 생긴 줄이고, 26.8부터는 여기에도 `impersonator`가 함께 적힌다. 민지가 스스로 로그인한 줄에는 이 값이 없으니 둘을 가려낼 수 있다. 관리자가 한 일이라고 `Admin events`에서 찾으면 나오지 않는다.

대리 로그인 요청에는 왜 들어갔는지를 적는 칸이 없다. 까닭은 상담 기록에 따로 남기고, 시각으로 이벤트와 맞춘다. 누가 들어가는 순간 운영 채널에 알리고 싶다면 이벤트를 밖으로 보내야 하는데, 그 확장은 [20장](/study/keycloak/20-spi)에서 만든다.

### 토큰의 `act`

들어가서 무엇을 했는지는 새싹농장 API가 기록한다. 이때 받은 토큰의 `sub`만 적으면 모두 민지가 한 일이 된다. 26.8부터는 대리 로그인으로 나온 토큰에 한 칸이 더 붙어서 둘을 구별할 수 있다.

```json
{
  "sub": "3b113333-e200-45bc-872e-a5807edf895a",
  "preferred_username": "minji",
  "azp": "farm-web",
  "act": {
    "sub": "39fbb24f-b368-4f38-aad7-992b64e6d090",
    "preferred_username": "sora"
  }
}
```

`act`는 actor, 곧 실제로 움직인 사람이다. 새싹농장 API는 기록할 때 `sub`와 `act`의 `sub`를 함께 적는다. 이 값으로 막을 수도 있다. 밭을 보는 요청은 받되, 고치거나 지우는 요청에 `act`가 있으면 돌려보내는 식이다. 그랬다면 밭 이름은 바뀌지 않았을 것이다.

Keycloak도 하나를 막는다. `act`가 붙은 토큰은 교환해 주지 않는다. 소라가 민지로 들어간 채 "준호에게 알리기"를 누르면 2절의 교환 요청은 이렇게 끝난다.

```json
{
  "error": "invalid_request",
  "error_description": "Subject token with a delegation claim is not allowed for standard token exchange"
}
```

이 응답을 서버 오류로 다루면 소라의 화면에는 까닭 모를 500이 뜬다. 새싹농장 API는 `act`가 있으면 교환을 시도하지 않고, 대리 로그인 중에는 알림을 보내지 않는다고 답하게 만든다. 확인하러 들어간 사이에 준호에게 알림이 가지 않는 것은 오히려 바라던 일이다.

## 5. 사용자가 앱에 맡길 때

대리 로그인에서 민지는 아무것도 허락하지 않았다. 거꾸로 민지가 스스로 맡기고 싶을 때도 있다. 작업 기록을 보고 다음 주 일정을 짜 달라고 앱이나 AI 에이전트에 시키는 경우다. 이때는 토큰에 민지와 앱이 함께 적혀야 하고, 민지가 허락했다는 근거도 있어야 한다. 이렇게 누가 누구를 대신하는지 드러나게 맡기는 방식을 **위임**(delegation)이라고 한다.

Keycloak에는 26.8에 미리 보기(preview)로 들어왔다. 민지가 동의 화면에서 허락하면, 이 앱이 나를 대신해도 된다는 뜻의 `may_act`가 토큰에 붙는다. 앱이 그 토큰과 자기 토큰을 함께 내고 교환하면 `sub`는 민지, `act`는 앱인 토큰이 나온다. 서버를 띄울 때 기능을 따로 켜야 하고, 운영에 쓰기에는 아직 이르다([위임 안내](https://www.keycloak.org/securing-apps/token-exchange)). 에이전트에 권한을 맡기는 이야기는 [OAuth 스터디 28장](/study/oauth/28-ai-agents)에서 이어진다.

## 6. 옛 방식과 헷갈리지 않기

토큰 교환을 찾아보면 서버에 `--features=token-exchange`를 켜라는 글을 만나게 된다. 이름은 같지만 옛 토큰 교환(v1)이고, 2절의 표준 교환과는 요청도 권한도 다르다. 정식으로 지원된 적이 없고, 2027년 3월에 나올 예정인 Keycloak 27에서 없어진다([공식 예고](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes)). 그런 글의 요청을 지금 서버에 그대로 보내면 400이 돌아온다. 하려던 일에 따라 지금 쓰는 것이 다르다.

| 옛 글에서 하던 일 | 지금 쓰는 것 |
|---|---|
| `requested_subject`로 다른 사람의 토큰 받기 | 관리자가 확인하려는 것이면 대리 로그인(3절) |
| `subject_issuer`로 바깥 토큰을 우리 토큰으로 바꾸기 | JWT Authorization Grant |
| 세분화된 권한으로 교환을 허락하기 | 클라이언트의 스위치(2절) |

첫 줄에는 빈 곳이 있다. 관리자가 아니라 프로그램이, 사용자 없이 그 사용자의 토큰을 만드는 일이다. 이 일을 바로 대신할 기능은 없고, 예고 글은 사용자의 동의를 받는 방식으로 옮기라고 권한다. 이런 요구가 나오면 정말 그 사람의 토큰이 필요한지부터 따진다. 밭 통계 배치처럼 서비스 계정으로 부르고, 누구의 일인지는 요청의 내용에 적으면 되는 일일 수도 있다.

둘째 줄은 토큰 교환이 아닌 다른 기능이 맡는다. 고객사의 로그인 서버가 준 토큰을 우리 토큰으로 바꾸는 일이 여기에 든다. 그 서버를 먼저 IdP로 등록하고 사용자를 이어 두어야 하므로, IdP를 배우는 [18장](/study/keycloak/18-identity-brokering)에서 다룬다.

::: tip 핵심 정리
- 받은 토큰을 그대로 넘기면 `aud`가 맞지 않거나, 맞더라도 토큰 하나가 여러 문을 연다. 구간마다 토큰을 바꾼다.
- 교환하면 `sub`와 세션은 그대로이고 `aud`, `azp`, 스코프가 바뀐다. 새 토큰은 원래 토큰보다 오래 살지 못한다.
- `aud`에 이름을 넣는 것은 스코프이고 `audience`는 줄이기만 한다. 교환으로 얻을 수 있는 스코프는 요청하는 클라이언트에 붙은 스코프가 정한다.
- 대리 로그인은 교환이 아니라 브라우저를 그 사용자로 로그인시키는 기능이다. 계정을 넘겨받을 수 있는 권한으로 보고, 그룹으로 좁혀서 준다.
- 들어간 사실은 `IMPERSONATE` 이벤트에, 들어가서 한 일은 `act`를 함께 적은 API의 기록에 남는다. 이벤트 저장은 미리 켜 둔다.
:::

::: details 확인 문제
1. `farm-api`의 스위치를 켜고 교환을 요청했더니 400 `Requested audience not available: farm-notify`가 났다. 무엇을 차례로 확인하겠는가?
2. 개발자가 교환이 번거로우니 새싹농장 웹이 받는 토큰의 `aud`에 `farm-notify`도 넣자고 한다. 되기는 하는가? 무엇을 잃는가?
3. 상담원 열 명에게 대리 로그인을 허락해 달라는 요청이 왔다. `impersonation` 역할을 주면 무엇이 문제인가? 대신 어떻게 주고, 주기 전에 무엇을 켜 두겠는가?

**답 가이드**
1. `audience`는 이미 들어간 이름 가운데 고를 뿐이므로, `farm-notify`를 넣는 쪽을 본다. 요청에 `scope=notify.send`를 적었는지, 그 스코프가 `farm-api`에 붙어 있는지, 스코프에 `farm-notify`를 넣는 `Audience` 매퍼가 있는지를 차례로 확인한다.
2. 된다. 알림 서비스가 받아들인다. 그 대신 토큰 하나로 새싹농장 API와 알림 서비스를 모두 열 수 있어, 한쪽에서 새어 나가면 둘 다 뚫린다. `azp`가 새싹농장 웹 그대로라 새싹농장 API가 불렀다는 기록도 남지 않는다.
3. Realm의 거의 모든 사용자로 들어갈 수 있고, 이메일을 바꿔 계정을 넘겨받을 수도 있다. 도움을 요청한 사용자를 담는 그룹을 만들고 그 구성원에게만 대리 로그인을 허락한다. 주기 전에 사용자 이벤트 저장을 켜고, API가 `act`를 함께 기록하게 해 둔다.
:::

## 다음 챕터

[14장](/study/keycloak/14-auth-flow)에서는 로그인 화면 뒤에서 무엇을 어떤 순서로 확인할지 정하는 인증 흐름을 고친다.
