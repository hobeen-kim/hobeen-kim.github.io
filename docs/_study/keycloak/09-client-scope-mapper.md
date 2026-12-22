---
title: "토큰에 담을 값 정하기"
description: "클라이언트 스코프와 매퍼로 토큰에 담을 값을 고른다. 지역 코드를 토큰까지 싣고, 토큰을 받을 API를 aud에 적고, 쓰지 않는 이름과 이메일은 덜어 낸다."
date: 2026-12-22
tags: [Keycloak, 클라이언트스코프, 매퍼, audience, 토큰]
prev: /study/keycloak/08-roles-groups
next: /study/keycloak/10-sessions-tokens
---

# 토큰에 담을 값 정하기

::: info 학습 목표
- 토큰에 있어야 할 값이 없을 때 매퍼, 스코프, 붙인 방식, 요청 가운데 어디가 빠졌는지 진단할 수 있다.
- 사용자 속성을 원하는 이름과 모양으로 토큰에 실을 수 있다.
- 기본 상태의 `aud`가 무엇을 가려내지 못하는지 설명하고, 토큰을 받을 API를 `aud`에 적을 수 있다.
- 값을 쓰는 쪽을 보고 액세스 토큰, ID 토큰, UserInfo, 인트로스펙션 가운데 담을 곳을 고를 수 있다.
- 다른 회사의 앱에 동의 화면을 켜고, 언제 다시 묻고 언제 묻지 않는지 설명할 수 있다.
:::

::: tip 시작하기 전에
[7장](/study/keycloak/07-users-credentials) 1절에서 선언하고 넣은 지역 코드와 [8장](/study/keycloak/08-roles-groups)에서 정한 역할에서 이어진다. 그 뒤에 `realm.py`로 Realm을 다시 만들었다면 두 장의 명령부터 다시 돌린다. 스코프와 클레임이라는 말이 낯설면 [OAuth 스터디 4장](/study/oauth/04-what-oauth-solves)과 같은 스터디의 [9장](/study/oauth/09-token-lifecycle)을 먼저 읽는다.
:::

7장에서 민지에게 지역 코드 `KR-47`을 넣어 두었다. 그 지역의 지원 사업을 골라 보여 주려는 것이었다. 고르는 일은 새싹농장 API가 하므로, 이제 이 값이 API까지 가야 한다. 그런데 민지로 로그인해 받은 액세스 토큰을 풀어 보면 사정이 거꾸로다. 필요한 줄만 남겼다.

```json
{
  "aud": "farm-api",
  "azp": "farm-web",
  "sub": "f2343dfe-9d62-4353-9dbb-8a315dfc8e4d",
  "scope": "openid profile email",
  "name": "민지 김",
  "preferred_username": "minji",
  "email": "minji@saessak.example"
}
```

지역 코드는 어디에도 없다. 그 대신 요청한 적 없는 이름과 이메일이 들어 있다. API가 판단에 쓸 값은 빠지고, 쓰지 않을 값이 실려 나간 것이다. 무엇을 싣고 무엇을 뺄지는 모두 클라이언트 스코프와 매퍼로 정한다.

## 1. 클라이언트 스코프와 매퍼

[3장](/study/keycloak/03-core-concepts)에서 본 것부터 되짚어 보자. 매퍼는 값 하나를 어디서 가져와 어떤 이름으로 적을지 정한 규칙이다. 클라이언트 스코프는 그런 매퍼를 한데 묶어 이름을 붙인 것이다. 이 묶음은 만들어 두기만 해서는 아무 일도 하지 않는다. 토큰까지 가려면 만들고, 붙이고, 부르는 세 걸음을 모두 거쳐야 한다.

![스코프를 만들고 farm-web에 붙이고 요청에 적은 것만 토큰에 값으로 실리고, 하나라도 빠지면 거기서 멈추는 모습](/images/study-keycloak/09-scope-steps-light.png)
![스코프를 만들고 farm-web에 붙이고 요청에 적은 것만 토큰에 값으로 실리고, 하나라도 빠지면 거기서 멈추는 모습](/images/study-keycloak/09-scope-steps-dark.png)

만드는 곳은 콘솔의 `Client scopes`다. 여기 있는 스코프는 Realm의 모든 앱이 가져다 쓸 수 있는 재료다. 앱이 쓰게 하려면 그 앱의 클라이언트에 붙인다. `Clients`에서 `farm-web`을 열고 `Client scopes` 탭으로 가면 지금 붙어 있는 것들이 나온다.

![farm-web의 Client scopes 탭에 전용 스코프와 Default, Optional로 붙은 스코프들이 나열된 화면](/images/study-keycloak/09-client-scopes-light.png)
![farm-web의 Client scopes 탭에 전용 스코프와 Default, Optional로 붙은 스코프들이 나열된 화면](/images/study-keycloak/09-client-scopes-dark.png)

`Assigned type`이 붙인 방식이다. `Default`로 붙인 것은 요청에 적지 않아도 늘 켜진다. `Optional`로 붙인 것은 요청의 `scope`에 그 이름을 적었을 때만 켜진다. 마지막 걸음인 부르기는 앱이 한다. 로그인을 시작하는 [인가 요청](/study/oauth/06-authorization-code-flow)에 `scope=openid fields.read`라고 적으면 `fields.read`가 켜진다.

토큰에 있어야 할 값이 없을 때도 이 세 걸음을 되짚으면 된다. 그 값을 넣는 매퍼가 스코프에 들어 있는가, 스코프가 클라이언트에 붙어 있는가, `Optional`이라면 요청에 적었는가.

### 부르지 않아도 켜지는 것들

새 클라이언트에는 스코프 여섯이 처음부터 `Default`로 붙어 있다.

| 스코프 | 토큰에 넣는 것 |
|---|---|
| `basic` | `sub`, `auth_time` |
| `profile` | `name`, `preferred_username` 등 |
| `email` | `email`, `email_verified` |
| `roles` | 역할, 그리고 역할에서 나온 `aud` |
| `web-origins` | `allowed-origins` |
| `acr` | `acr` |

첫머리의 이름과 이메일이 여기서 왔다. 아무것도 손대지 않으면, 앱이 받는 모든 액세스 토큰에 로그인한 사람의 이름과 이메일이 실린다. 표준 OIDC를 먼저 배운 사람일수록 놓치기 쉽다. `profile`과 `email`은 요청해야 받는 값이라고 알고 있기 때문이다. 빼는 법은 4절에서 다룬다.

첫머리의 `scope`에는 이 여섯 가운데 `profile`과 `email`만 보였다. 나머지 넷은 `Include in token scope`가 꺼져 있어서, 일은 하면서 이름은 드러내지 않는다. 눈에 띄지 않는다고 떼어 버리면 안 된다. 시험 삼아 `basic`을 떼어 보니 액세스 토큰에서 `sub`가 사라져, API가 누구의 요청인지 알 수 없게 됐다.

### 앱 하나만의 자리

목록 맨 위에 있는 `farm-web-dedicated`는 8장에서 역할을 더했던 곳이다. `Assigned type`에는 `None`이라고 나오지만 늘 켜져 있다. 매퍼도 여기에 넣을 수 있다. 이 앱에만 늘 필요한 값이면 스코프를 새로 만들지 않고 이 자리에 매퍼를 넣는 편이 간단하다. 여러 앱이 쓰거나 요청할 때만 싣고 싶은 값이면 스코프로 만든다.

이 이름은 콘솔에만 있다. Admin API에서는 스코프 목록에 나오지 않고 클라이언트 자신의 설정으로 보인다.

### 역할을 매단 스코프

8장에서 새싹농장 웹에 허락한 역할은 새싹농장 웹의 것이다. 새싹농장 앱에도 같은 역할이 필요하면 거기서 또 더해야 한다. 스코프에 역할을 매달면 이 일을 한 번으로 줄일 수 있다. 클라이언트 스코프에도 `Scope` 탭이 있고, 거기에 더한 역할은 그 스코프를 켠 모든 앱의 토큰에 실어도 되는 역할이 된다.

밭 정보를 고치는 `fields.write` 스코프에 `farm-api`의 `field-editor` 역할을 매달아 보았다. 새싹농장 앱은 `Full scope allowed`를 끄고, 전용 자리에는 아무 역할도 더하지 않았다. 민지가 새싹농장 앱에서 `scope=openid fields.write`로 로그인해 받은 토큰이다. 스코프와 역할이 든 줄만 남겼다.

```json
{
  "aud": "farm-api",
  "azp": "farm-app",
  "scope": "openid profile email fields.write",
  "resource_access": {
    "farm-api": { "roles": ["field-editor"] }
  }
}
```

밭을 고치겠다고 요청했더니 그 일에 필요한 역할 하나만 따라왔다. 이번에는 준호가 같은 앱에서 똑같이 요청했다.

```json
{
  "azp": "farm-app",
  "scope": "openid profile email"
}
```

`fields.write`가 통째로 빠졌다. 스코프에 역할이 매달려 있으면 Keycloak은 [그 역할을 하나라도 가진 사람에게만](https://www.keycloak.org/docs/latest/server_admin/index.html#client-scopes-permissions) 스코프를 준다. OAuth 스터디 4장에서는 작업자인 준호도 `fields.write`를 받았고, 막는 일은 온전히 API의 몫이었다. 역할을 매달아 두면 그 사람이 할 수 없는 일은 토큰에 적히지도 않는다. 그래도 이 밭의 주인인지는 여전히 API가 확인해야 한다.

준호의 로그인은 아무 오류 없이 끝났다는 점을 기억해 둔다. 스코프만 조용히 사라지므로, 앱은 요청한 것이 아니라 응답의 `scope`를 보고 무엇을 받았는지 확인해야 한다. 클라이언트에 붙이지도 않은 스코프를 요청했을 때는 다르다. 그때는 `invalid_scope`라는 오류로 요청 자체가 거절된다.

## 2. 사용자 속성을 토큰에 담기

지역 코드를 실을 차례다. 세 걸음을 그대로 밟는다.

1. `Client scopes`에서 `Create client scope`를 누르고 이름에 `region`을 적는다. `Type`은 `None`으로 둔다. `Default`로 두면 앞으로 만드는 클라이언트마다 저절로 붙는다.
2. 만든 스코프의 `Mappers` 탭에서 `Configure a new mapper`를 누르고 `User Attribute`를 골라 아래처럼 채운다.
3. `farm-web`의 `Client scopes` 탭에서 `Add client scope`를 눌러 `region`을 `Optional`로 붙인다.

![User Attribute 매퍼에서 region 속성을 region 클레임으로 옮기고 액세스 토큰과 인트로스펙션에만 담도록 고른 화면](/images/study-keycloak/09-region-mapper-light.png)
![User Attribute 매퍼에서 region 속성을 region 클레임으로 옮기고 액세스 토큰과 인트로스펙션에만 담도록 고른 화면](/images/study-keycloak/09-region-mapper-dark.png)

`User Attribute`는 값을 어디서 가져올지, `Token Claim Name`은 토큰에 어떤 이름으로 적을지다. `email`처럼 표준에 이름이 있는 값은 그 이름을 그대로 쓴다. `user_email`로 바꿔 실으면 표준 이름을 찾는 라이브러리가 읽지 못한다. 그 아래의 스위치는 어디에 담을지를 정하는데 4절에서 하나씩 본다. 지금은 API만 볼 값이라 `Add to access token`과 `Add to token introspection`만 켰다.

이제 새싹농장 웹이 `scope=openid region`으로 요청하면 토큰에 한 줄이 더해진다.

```json
{
  "scope": "openid region profile email",
  "region": "KR-47"
}
```

지역을 넣지 않은 소라로 로그인하면 `scope`에는 `region`이 있는데 `region` 클레임은 없다. 빈 값이 오는 것이 아니라 칸 자체가 없다. 그래서 API는 이 값이 없는 사람도 있다고 보고 코드를 짜야 한다. 거꾸로 한 사람에게 값이 여럿인 속성이라면 매퍼의 `Multivalued`를 켜야 배열로 모두 실린다. 끈 채로 시험해 보니 첫 값만 실리고 나머지는 말없이 빠졌다.

지역이 사람보다 농장에 딸린 값이라면 그룹에 적어도 된다. `/farms/east-farm` 그룹의 `Attributes` 탭에 `region`을 넣고 준호 본인의 값을 지우자, 같은 매퍼가 그룹의 값을 찾아 실었다. 본인에게 값이 있으면 그것이 먼저고, 없으면 들어 있는 그룹과 그 위의 그룹을 살핀다.

매퍼 종류는 이 밖에도 많다. 그룹의 이름 자체가 필요하면 `Group Membership`을 고른다. 준호의 토큰에 `"groups": ["/farms/east-farm/workers"]`가 실린다. 누구에게나 같은 값을 넣으려면 `Hardcoded claim`을 고른다. 콘솔에 자바스크립트를 적어 값을 계산하던 매퍼는 [없어졌다](https://www.keycloak.org/docs/latest/upgrading/index.html#removal-of-the-upload-scripts-feature). 지금은 스크립트를 파일로 묶어 서버에 넣어야 하므로, 계산은 되도록 API에 맡긴다.

### 이름에 점을 넣으면

새싹농장이 따로 만든 클레임이라는 것을 드러내려고 `farm.region`처럼 이름을 짓고 싶을 때가 있다. 그대로 적으면 뜻밖의 모양이 나온다. 이름만 바꿔 가며 네 번 받아 보았다.

| 적은 이름 | 토큰에 나온 모양 |
|---|---|
| `farm.region` | `"farm": {"region": "KR-47"}` |
| `farm\.region` | `"farm.region": "KR-47"` |
| `https://saessak.example/region` | `"https://saessak": {"example/region": "KR-47"}` |
| `https://saessak\.example/region` | `"https://saessak.example/region": "KR-47"` |

`Token Claim Name`에서 점은 "안쪽으로 들어가라"는 뜻이다. 그래서 첫 줄처럼 객체 안에 객체가 들어간다. `farm.region`이라는 이름을 찾는 API에게는 값이 없는 것으로 보인다. 점을 글자 그대로 쓰려면 앞에 역슬래시를 붙인다. 주소 꼴의 이름에는 점이 꼭 들어가므로 특히 걸리기 쉽다.

::: details 1절과 2절을 명령으로 하기
`kc`는 8장에서 쓴 줄임 명령이다. 스코프도 이름이 아니라 내부 ID로 가리킨다.

```bash
scope_id() {
  kc get client-scopes -r saessak --fields id,name --format csv --noquotes | grep ",$1\$" | cut -d, -f1
}
client_id() { kc get clients -r saessak -q clientId=$1 --fields id --format csv --noquotes; }

# 1절: fields.write에 field-editor 역할을 매달고, 새싹농장 앱의 스위치를 끈다
API=$(client_id farm-api)
kc create client-scopes/$(scope_id fields.write)/scope-mappings/clients/$API -r saessak \
  -b "[$(kc get clients/$API/roles/field-editor -r saessak)]"
kc update clients/$(client_id farm-app) -r saessak -s fullScopeAllowed=false

# 2절: region 스코프를 만들고, 매퍼를 넣고, 새싹농장 웹에 Optional로 붙인다
REGION=$(kc create client-scopes -r saessak -i -s name=region -s protocol=openid-connect \
  -s 'attributes."include.in.token.scope"=true' \
  -s 'attributes."display.on.consent.screen"=true' \
  -s 'attributes."consent.screen.text"=지역 보기')
kc create client-scopes/$REGION/protocol-mappers/models -r saessak \
  -s name=region -s protocol=openid-connect \
  -s protocolMapper=oidc-usermodel-attribute-mapper \
  -s 'config."user.attribute"=region' \
  -s 'config."claim.name"=region' \
  -s 'config."jsonType.label"=String' \
  -s 'config."access.token.claim"=true' \
  -s 'config."introspection.token.claim"=true' \
  -s 'config."id.token.claim"=false' \
  -s 'config."userinfo.token.claim"=false'
kc update clients/$(client_id farm-web)/optional-client-scopes/$REGION -r saessak
```
:::

## 3. 이 토큰을 받을 API: audience

새싹농장에는 문자와 푸시를 보내는 알림 서비스가 따로 돈다. 어느 날 알림 서비스에 토큰 하나가 들어왔다. 풀어 보니 서명도 맞고 발급자도 새싹농장의 Keycloak이다. 받아들여도 될까?

서명과 발급자가 맞다는 것은 우리 Keycloak이 만든 토큰이라는 뜻이다. 알림 서비스에 쓰라고 만든 토큰이라는 뜻은 아니다. 그 뜻은 대상(audience)을 적는 칸인 `aud`에 담긴다. API가 이 칸을 왜 봐야 하는지는 [OAuth 스터디 9장](/study/oauth/09-token-lifecycle)에서 다뤘으니, 여기서는 Keycloak이 이 칸에 무엇을 적는지를 본다.

### 그냥 두면 모두 `account`다

[4장](/study/keycloak/04-realm-organizations)에서 새싹농장 웹과 새싹농장 앱의 토큰을 나란히 놓았을 때 `aud`는 둘 다 `account`였다. 계정 콘솔이 부르는 API의 이름이다. 모든 사용자가 기본 역할로 `account`의 역할을 갖고 있어서, 8장에서 본 `audience resolve` 매퍼가 어느 앱의 토큰에나 똑같이 적어 넣는다. 어디에 쓰려고 받은 토큰인지는 이 이름으로 알 수 없다.

8장에서 역할을 추린 뒤로는 사정이 나아진 듯 보인다. 민지의 토큰에는 `farm-api`만 남았다. 그런데 이것도 민지가 `farm-api`의 역할을 가졌기 때문이다. 아직 역할을 하나도 받지 않은 새 회원으로 로그인하자, 이번에는 `aud`라는 칸이 아예 없는 토큰이 나왔다. 이 매퍼가 적는 것은 이 사람에게 어느 클라이언트의 역할이 있는가이지, 이 토큰을 어디에 쓰려고 받았는가가 아니다.

이대로 API에서 `aud` 확인을 켜면 새 회원의 멀쩡한 요청까지 거절된다. 그래서 확인을 끄고 싶어진다. 끄면 어떻게 되는지 새 회원의 토큰 셋으로 시험해 보았다. 가운데 칸은 서명과 발급자와 만료만 보는 코드이고, 오른쪽 칸은 `aud`에 `farm-api`가 있는지까지 보는 코드다.

| 토큰을 받은 앱과 `scope` | `aud`를 안 볼 때 | `aud`를 볼 때 |
|---|---|---|
| 새싹농장 앱, `openid` | 통과 | 거절 |
| 수확일지, `openid` | 통과 | 거절 |
| 새싹농장 앱, `openid fields.read` | 통과 | 통과 |

`aud`를 보지 않는 API에는 어느 앱이 무슨 일로 받은 토큰이든 그대로 통한다. 다른 회사의 앱인 수확일지가 로그인만 하려고 받은 토큰까지 그렇다. 셋을 가려낸 것은 `aud`뿐이다.

알림 서비스에 들어온 토큰으로 돌아가 보자. 그것이 새싹농장 API에 쓰라고 받은 토큰이었다면 결과는 이렇게 갈린다.

![aud를 보지 않으면 새싹농장 앱의 토큰이 두 API에 모두 통하고, 보면 aud에 적힌 새싹농장 API에만 통하는 비교](/images/study-keycloak/09-audience-light.png)
![aud를 보지 않으면 새싹농장 앱의 토큰이 두 API에 모두 통하고, 보면 aud에 적힌 새싹농장 API에만 통하는 비교](/images/study-keycloak/09-audience-dark.png)

위쪽의 알림 서비스는 자기에게 온 것이 아닌 토큰을 받아들였다. 아래쪽에서는 적힌 이름이 자기가 아니라서 돌려보냈다. 같은 토큰인데 결과를 가른 것은 `aud`를 보느냐다. 그러니 할 일은 둘이다. Keycloak은 받을 곳을 적고, API는 그 이름을 확인한다.

### 받을 곳을 적어 넣는다

앞의 표에서 마지막 줄만 두 칸을 모두 통과한 까닭은 `fields.read` 스코프에 있다. `Client scopes`에서 이 스코프를 열어 `Mappers` 탭을 보면 `farm-api audience`라는 매퍼가 들어 있다. 종류는 `Audience`이고, `Included Client Audience`에 `farm-api`가 적혀 있다. 이 스코프를 요청한 토큰의 `aud`에 `farm-api`를 적으라는 뜻이다. 역할과 상관없이 적으므로 새 회원의 토큰에도 들어간다.

```json
{
  "aud": "farm-api",
  "azp": "farm-app",
  "scope": "openid profile email fields.read"
}
```

새싹농장 API의 몫은 실습 Realm을 만들 때 이미 해 두었다. 알림 서비스처럼 API가 하나 늘 때마다 다음을 되풀이한다.

1. API를 클라이언트로 등록한다. 로그인하는 앱이 아니므로 `Standard flow`는 끈다. 이 클라이언트의 이름이 `aud`에 적힌다.
2. 그 API가 해 주는 일마다 클라이언트 스코프를 만들고, `Audience` 매퍼에 1번의 이름을 넣는다.
3. API를 부를 앱에 스코프를 `Optional`로 붙인다. 앱은 그 API를 쓸 때 `scope`에 적는다.
4. API에서 `aud` 확인을 켠다. Spring Security는 [따로 정해 줘야](/study/oauth/20-spring-resource-server) 이 칸을 본다.

4번은 토큰을 스스로 확인하는 API의 이야기다. 인트로스펙션으로 묻는 API라면 Keycloak이 이 확인을 대신한다. 26.6.2부터는 묻는 클라이언트의 이름이 `aud`에 없으면 멀쩡한 토큰에도 `active: false`라고 답한다. 그러니 이때도 3번까지는 똑같이 해 둔다.

### 401을 200으로 바꾼 한 줄

6장에서 밭 통계 배치가 Admin API를 부르던 때로 돌아가 보자. `view-users` 역할을 붙였는데도 401이었고, `kc-admin-api` 스코프를 붙이자 200이 됐다. 그 스코프가 토큰에 무엇을 적었는지는 이 장으로 미뤄 두었다. 401을 받은 토큰부터 다시 펼쳐, 볼 줄만 남겼다. 배치의 `Full scope allowed`는 아직 켜져 있어서 `account`도 보인다.

```json
{
  "aud": ["realm-management", "account"],
  "azp": "field-batch",
  "scope": "profile email",
  "resource_access": {
    "realm-management": { "roles": ["view-users", "query-groups", "query-users"] }
  }
}
```

다음은 `scope=kc-admin-api`로 받아 200을 얻은 토큰이다.

```json
{
  "aud": [
    "http://localhost:8180/admin/realms/saessak",
    "realm-management",
    "account"
  ],
  "azp": "field-batch",
  "scope": "kc-admin-api profile email",
  "resource_access": {
    "realm-management": { "roles": ["view-users", "query-groups", "query-users"] }
  }
}
```

역할은 똑같다. 달라진 것은 `aud`에 Admin API의 주소가 적히고 `scope`에 이름이 하나 늘었다는 것이다. Admin API도 토큰을 받는 API이고, 26.8.2부터는 [이 둘이 모두 있는 토큰만](https://www.keycloak.org/docs/latest/server_admin/index.html#_admin_api_audience) 받는다. `kc-admin-api` 스코프에는 이 주소를 적는 매퍼 하나가 들어 있다. 새싹농장 API에 걸라고 한 확인을 Keycloak도 자기 API에 걸어 둔 것이다. 역할을 바르게 준 토큰이라도 다른 데 쓰려고 받은 것이면 받지 않는다.

### 토큰 하나를 어디까지 쓸까

`aud`에 이름을 여럿 적으면 토큰 하나로 여러 API를 부를 수 있다. 편한 대신, 그 가운데 가장 허술한 곳에서 새면 나머지도 함께 열린다. 그래서 스코프를 API마다 나누고 부를 때 필요한 것만 요청한다.

새싹농장 API가 일을 하다가 알림 서비스를 불러야 할 때가 있다. 앱에서 받은 토큰을 그대로 넘기면 알림 서비스는 `aud`를 보고 거절한다. 처음부터 둘을 모두 적어 두면 통하기는 하지만 방금 말한 위험을 떠안는다. 받은 토큰을 다음 서비스에 그대로 넘기면 안 되는 까닭과, 그 대신 쓰는 토큰 교환은 [13장](/study/keycloak/13-token-exchange)에서 다룬다.

## 4. 어느 토큰에 담나

매퍼 화면에는 `Add to …`로 시작하는 스위치가 여럿 있었다. 같은 값이라도 읽는 쪽에 따라 담을 곳이 다르기 때문이다. 읽는 쪽은 앱과 API 둘이고, 손에 든 토큰에서 바로 읽거나 Keycloak에 물어서 읽는다. 그래서 담을 곳은 넷이 된다.

| 스위치 | 값이 나오는 곳 | 읽는 쪽 |
|---|---|---|
| `Add to ID token` | ID 토큰 | 로그인한 앱 |
| `Add to userinfo` | UserInfo의 응답 | 앱이 물어서 |
| `Add to access token` | 액세스 토큰 | API |
| `Add to token introspection` | 인트로스펙션의 응답 | API가 물어서 |

매퍼 화면에 하나 더 있던 `Add to lightweight access token`은 5절에서 다룬다.

스위치 하나는 한 곳에만 듣는다. 지역 코드 매퍼에서 하나씩만 켜 보니 나머지 세 곳에는 값이 나오지 않았다. 액세스 토큰에는 있는데 같은 토큰을 인트로스펙션으로 물으면 없는 값도 만들 수 있다는 뜻이다. API가 두 방법을 섞어 쓴다면 마지막 두 스위치는 함께 켜고 끈다.

고르는 기준은 그 값으로 무엇을 하느냐다. 화면에 이름을 띄우는 것은 앱이 하는 일이므로 이름은 ID 토큰이나 UserInfo에 담는다. 요청을 들어줄지 정하는 것은 API가 하는 일이므로 역할과 지역 코드는 액세스 토큰에 담는다. 액세스 토큰에는 API가 판단에 쓰는 값만 담는다고 정해 두면 헷갈릴 일이 줄어든다.

역할을 ID 토큰에도 담아 달라는 부탁은 한 번 더 따져 본다. 앱이 농장주에게만 보일 메뉴를 가리려는 것이라면 `roles` 스코프의 `realm roles` 매퍼에서 `Add to ID token`을 켜도 된다. 다만 그 값으로는 화면만 꾸민다. 메뉴를 감춰도 주소를 직접 부르는 사람까지 막지는 못한다. 막는 일은 언제나 API가 액세스 토큰을 보고 한다.

### 이름과 이메일을 액세스 토큰에서 빼기

첫머리의 토큰에는 이름과 이메일이 있었다. 새싹농장 API는 누구의 요청인지를 `sub`로 알아보므로 둘 다 쓰지 않는다. 액세스 토큰은 여러 API와 그 앞의 프록시를 지나고 때로는 로그에도 남는다. 쓰지 않는 개인정보라면 싣지 않는 편이 낫다.

빼는 방법은 앱이 그 값을 쓰는지에 따라 갈린다. 밭 통계 배치나 트랙터 단말기처럼 이름을 보여 줄 일이 없는 앱에서는 `profile`과 `email`을 클라이언트에서 떼어 낸다. 새싹농장 웹처럼 이름을 화면에 띄우는 앱에서 떼면 ID 토큰에서도 이름이 사라진다. 이때는 두 스코프에 든 매퍼에서 `Add to access token`만 끈다. 그렇게 하고 다시 로그인하자 액세스 토큰에서만 이름과 이메일이 빠졌고, ID 토큰과 UserInfo에는 그대로 있었다.

스코프는 Realm의 모든 앱이 함께 쓰므로, 매퍼를 고치면 모든 앱의 토큰이 바뀐다. `email`이나 `preferred_username`을 읽는 API가 남아 있지 않은지 먼저 확인한다.

::: details 매퍼 열여섯 개의 스위치를 한꺼번에 끄기
`profile`에 열넷, `email`에 둘이 들어 있다. 2절의 상자에서 만든 `scope_id`를 이어서 쓴다. 확인했으면 `false`를 `true`로 바꿔 다시 돌려 되돌려 둔다. 뒤의 장에는 이 값이 실린 토큰이 나온다. 인트로스펙션의 응답에서도 빼려면 `introspection.token.claim`을 같은 방법으로 끈다.

```bash
for name in profile email; do
  SCOPE=$(scope_id $name)
  for mapper in $(kc get client-scopes/$SCOPE/protocol-mappers/models -r saessak \
      --fields id --format csv --noquotes); do
    kc update client-scopes/$SCOPE/protocol-mappers/models/$mapper -r saessak \
      -s 'config."access.token.claim"=false'
  done
done
```
:::

## 5. 토큰이 커질 때

액세스 토큰은 API를 부를 때마다 요청의 헤더에 실려 간다. 헤더에는 한도가 있다. [nginx](https://nginx.org/en/docs/http/ngx_http_core_module.html#large_client_header_buffers)는 헤더 하나가 8KB를 넘으면 400으로 거절하고, [Spring Boot](https://docs.spring.io/spring-boot/appendix/application-properties/index.html)에 든 Tomcat은 요청 줄과 헤더를 모두 더해 8KB까지 받는다. 둘 다 기본값이다.

토큰은 얼마나 커질 수 있을까? 새싹농장 앱의 `Full scope allowed`를 잠시 켜 둔 채, 새 회원에게 `farm-api`의 역할을 `field-001-editor`부터 차례로 붙이며 토큰의 길이를 재 보았다.

| `farm-api`의 역할 | 토큰의 길이(글자) |
|---|---:|
| 없음 | 1,395 |
| 10개 | 1,697 |
| 50개 | 2,710 |
| 100개 | 3,977 |

역할 하나에 26글자쯤 는다. 이대로 늘리면 역할이 이백육십 개를 넘을 때 토큰만으로 8KB가 찬다. 8장에서 밭마다 역할을 만들지 말라고 한 까닭이 숫자로 보이는 셈이다. 그룹의 경로를 모두 싣는 것도 사정이 같다.

토큰이 크다면 먼저 담는 것을 줄인다. 지금까지 한 일이 그 순서다. 새싹농장 웹에서 `scope=openid fields.read`로 받은 민지의 토큰은 처음에 1,541글자였다. 8장처럼 역할을 추리자 1,334글자로, 이름과 이메일까지 빼자 1,141글자로 줄었다.

### 가벼운 액세스 토큰

앱이 액세스 토큰을 풀어 안에 든 정보를 읽는 것 자체가 꺼려질 때도 있다. 이럴 때는 [가벼운 액세스 토큰](https://www.keycloak.org/docs/latest/server_admin/index.html#using_lightweight_access_token)(lightweight access token)을 쓴다. 클라이언트의 `Advanced` 탭에 있는 `Advanced settings`에서 `Always use lightweight access token`을 켠다. 새싹농장 웹에 켜고 받은 토큰에는 다음이 전부였다.

```json
{
  "exp": 1797908580,
  "iat": 1797908280,
  "jti": "onltac:6f37e145-ef2c-63b8-894a-0c3d29c5fbdd",
  "iss": "http://localhost:8180/realms/saessak",
  "typ": "Bearer",
  "azp": "farm-web",
  "sid": "J4JGkXDY8nvm8ZoI7yKBQDlr",
  "scope": "openid region profile email fields.read"
}
```

791글자다. 역할뿐 아니라 `sub`와 `aud`까지 없어서, API는 이 토큰만 보고는 누구의 요청인지도 알 수 없다. 대신 인트로스펙션으로 Keycloak에 물으면 빠진 값이 모두 담긴 답이 온다. 스스로 확인하던 API가 요청마다 Keycloak에 묻게 된다는 뜻이므로, 켜기 전에 OAuth 스터디 9장에서 견준 두 방식의 득실을 다시 본다. 꼭 필요한 값 몇 개만 토큰에 남기고 싶으면 그 매퍼의 `Add to lightweight access token`을 켠다.

::: warning 가벼운 토큰으로는 UserInfo를 부를 수 없다
26.6.2부터 UserInfo는 가벼운 토큰을 401로 거절한다. Spring Security의 로그인처럼 로그인 도중에 UserInfo를 부르는 앱이라면, 켜기 전에 그 단계가 어떻게 되는지부터 확인한다.
:::

## 6. 동의 화면

수확일지처럼 다른 회사가 만든 앱에는 무엇을 넘길지 사용자에게 물어야 한다. 사용자가 보는 화면과 물어야 하는 까닭은 [OAuth 스터디 4장](/study/oauth/04-what-oauth-solves)에 있다. Keycloak에서는 클라이언트의 `Settings` 탭에 있는 `Consent required`가 이 화면을 켠다. 새싹농장이 직접 만든 앱에서는 꺼 둔다.

화면에 적히는 글은 클라이언트가 아니라 스코프에서 온다. 스코프의 `Display on consent screen`을 켜면 한 줄이 나오고, 그 글은 `Consent screen text`에 적는다. 비워 두면 `worklog.read` 같은 이름이 그대로 보인다. "작업 기록 보기"처럼 사용자가 읽고 판단할 수 있는 말로 적어 둔다. `Default`로 붙인 스코프도 화면에 나온다. 요청하지 않아도 넘어가는 값이니 알려 주는 것이 맞다.

한 번 동의한 것은 다시 묻지 않는다. 수확일지가 나중에 `fields.read`를 더해 요청하자 그 한 줄만 새로 물었다. 사용자는 계정 콘솔에서 동의를 거둘 수 있고, 관리자는 `Users`에서 그 사람의 `Consents` 탭을 열어 `Revoke`로 거둔다. 거둔 뒤에 다시 로그인하면 처음처럼 모두 묻는다.

::: warning 동의받은 스코프에 매퍼를 더하면 다시 묻지 않는다
Keycloak은 동의를 스코프의 이름으로 기억한다. 민지가 이미 동의한 `worklog.read`에 지역 코드 매퍼를 더해 보았다. 민지에게는 아무것도 묻지 않은 채 수확일지의 토큰에 `region`이 실려 나갔다. 다른 회사에 넘기는 값이 늘어날 때는 있던 스코프에 매퍼를 더하지 말고 새 스코프를 만든다.
:::

## 7. 미리 확인하는 화면

토큰에 값이 없다는 연락을 받으면 앱을 띄우고, 로그인하고, 토큰을 꺼내 풀어 보게 된다. 이 일을 대신하는 화면이 Keycloak에 있다. `Clients`에서 앱을 열고 `Client scopes` 탭의 `Evaluate`를 누른다.

![Evaluate 화면에서 스코프와 민지를 고르자 Generated access token에 region이 든 토큰이 나온 모습](/images/study-keycloak/09-evaluate-light.png)
![Evaluate 화면에서 스코프와 민지를 고르자 Generated access token에 region이 든 토큰이 나온 모습](/images/study-keycloak/09-evaluate-dark.png)

`Scope parameter`에서 앱이 요청할 스코프를 고르고 `Users`에서 사람을 고른다. 그러면 그 사람이 지금 로그인했을 때 받을 토큰이 `Generated access token`에 나온다. ID 토큰과 UserInfo도 옆의 탭에서 볼 수 있다. 실제로 로그인하는 것이 아니므로 비밀번호를 몰라도 되고 세션도 남지 않는다. 한 사람에게서만 나타나는 문제를 볼 때 특히 쓸모가 있다.

나온 토큰이 기대와 다르면 같은 화면의 다른 두 탭이 까닭을 알려 준다. `Effective protocol mappers`에는 지금 켜진 매퍼와 그것이 든 스코프가 나온다. `Effective role scope mappings`에는 이 앱의 토큰에 실어도 되는 역할이 나온다. 8장의 그림에서 오른쪽에 있던 목록이다. 증상에 따라 볼 곳은 이렇게 갈린다.

- 매퍼 목록에 찾는 매퍼가 없다: 스코프를 붙였는지, `Optional`인데 고르지 않았는지 본다.
- 매퍼는 있는데 값이 없다: 그 사람에게 속성이 있는지, `Add to access token`이 켜져 있는지 본다.
- 고른 스코프가 토큰의 `scope`에 없다: 스코프에 매단 역할을 그 사람이 가졌는지 본다.
- 역할이 없다: 그 사람의 역할과 앱에 허락한 역할을 차례로 본다.
- `aud`에 API의 이름이 없다: `Audience` 매퍼가 든 스코프를 골랐는지 본다.

설정을 고친 다음에도 앱을 건드리기 전에 여기서 먼저 확인한다. 여기서는 맞게 나오는데 앱에서는 그대로라면 앱이 아직 옛 토큰을 쓰고 있는 것이다. 이미 나간 토큰은 바뀌지 않고, 다음에 갱신하거나 다시 로그인해 받는 토큰부터 새 설정을 따른다.

::: tip 핵심 정리
- 스코프는 만들고, 클라이언트에 붙이고, 요청에 적어야 토큰에 힘을 쓴다. `Default`로 붙인 것만 적지 않아도 켜진다.
- `profile`과 `email`이 `Default`라서, 그냥 두면 모든 액세스 토큰에 이름과 이메일이 실린다.
- 매퍼의 `Token Claim Name`에서 점은 중첩된 객체를 만든다. 글자 그대로 쓰려면 `\.`으로 적는다.
- 기본 `aud`는 사람의 역할에서 나온 값이라 토큰의 쓸 곳을 알려 주지 못한다. API마다 스코프를 만들어 `Audience` 매퍼를 넣고, API는 `aud`에 자기 이름이 있는지 확인한다.
- 액세스 토큰에는 API가 판단에 쓰는 값만 담는다. 화면에 쓸 값은 ID 토큰이나 UserInfo에 담는다.
- 동의는 스코프의 이름으로 기억된다. 다른 회사에 넘기는 값이 늘면 새 스코프를 만든다.
- 토큰이 기대와 다르면 `Evaluate`부터 연다.
:::

::: details 확인 문제
1. 같은 민지인데 새싹농장 웹의 토큰에는 `region`이 있고 새싹농장 앱의 토큰에는 없다. 두 앱 모두 로그인은 잘 된다. 어디가 빠졌겠는가?
2. 알림 서비스를 만드는 동료가 `aud` 확인을 켰더니 모든 요청이 401이라며, 확인을 끄겠다고 한다. 무엇이라고 답하겠는가?
3. 수확일지를 만드는 회사가 사용자의 지역도 보여 주고 싶다며 `profile` 스코프에 지역 코드 매퍼를 더해 달라고 한다. 그대로 해 주면 무슨 일이 생기는가?

**답 가이드**
1. 새싹농장 앱이 요청의 `scope`에 `region`을 적지 않았다. 스코프가 앱에 붙어 있지 않은 채로 적었다면 `invalid_scope`로 로그인부터 실패했을 것이다. `farm-app`에 `region`을 `Optional`로 붙인 다음 앱의 요청에도 적는다. 앱을 고치기 전에 `Evaluate`에서 `region`을 골라 값이 나오는지 먼저 본다.
2. 끄면 다른 앱이 다른 일로 받은 토큰까지 모두 통한다. 알림 서비스의 이름이 `aud`에 없는 것이 원인이다. 알림 서비스를 클라이언트로 등록하고, 그 이름을 넣는 `Audience` 매퍼가 든 스코프를 만들어, 알림 서비스를 부르는 쪽에 붙이고 요청하게 한다.
3. `profile`은 모든 앱이 `Default`로 쓰는 스코프라 새싹농장의 앱까지 모든 토큰에 지역이 실린다. 수확일지에 이미 동의한 사람들에게는 다시 묻지 않고 지역이 넘어간다. `region` 스코프를 수확일지에 `Optional`로 붙이고 앱이 요청하게 하면, 사용자가 그 한 줄을 보고 정할 수 있다.
:::

## 다음 챕터

[10장](/study/keycloak/10-sessions-tokens)에서는 이렇게 만든 토큰이 언제까지 살아 있는지 정한다. 세션과 토큰의 수명을 맞추고, 급할 때 모두 끊는 법까지 다룬다.
