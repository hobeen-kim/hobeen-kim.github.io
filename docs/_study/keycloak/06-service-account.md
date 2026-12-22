---
title: "서비스 계정과 클라이언트 인증"
description: "새벽에 혼자 도는 배치에게 자기 계정을 주고, Admin API를 부를 권한을 필요한 만큼만 붙이고, 시크릿을 멈추지 않고 바꾸는 법을 익힌다."
date: 2026-12-22
tags: [Keycloak, 서비스계정, 클라이언트인증, AdminAPI]
prev: /study/keycloak/05-clients
next: /study/keycloak/07-users-credentials
---

# 서비스 계정과 클라이언트 인증

::: info 학습 목표
- 배치가 직원의 계정을 빌려 쓸 때 생기는 문제를 설명할 수 있다.
- 서비스 계정을 켜고, 꼭 필요한 역할만 붙여 Admin API를 부를 수 있다.
- Admin API가 401이나 403을 돌려줄 때 스코프와 역할 가운데 무엇이 빠졌는지 구분할 수 있다.
- 시크릿, 서명한 JWT, 연합 신원이 저마다 무엇을 어디에 두는지 비교할 수 있다.
- 쉬지 않고 도는 서버의 시크릿을 멈추지 않고 바꾸는 순서를 세울 수 있다.
:::

::: tip 시작하기 전에
클라이언트를 등록하는 화면은 [5장](/study/keycloak/05-clients)에 있다. 사용자 없이 토큰을 받는 흐름의 규격은 [OAuth 스터디 8장](/study/oauth/08-client-credentials-device-flow)에서 다뤘다.
:::

새싹농장에는 새벽 세 시에 혼자 깨어나는 프로그램이 있다. 밭 통계 배치는 하루 동안 쌓인 밭 정보를 모아 통계를 내고, 아침에 출근한 사람들은 그 숫자부터 본다. 밭 정보는 새싹농장 API가 갖고 있으니 배치도 토큰이 있어야 한다. 그런데 그 시간에는 로그인 화면 앞에 앉아 줄 사람이 없다.

사람 없이 토큰을 받으려면 프로그램에게도 계정이 있어야 한다. 계정이 생기면 거기에 무엇을 허락할지, 프로그램이 자기를 무엇으로 증명할지도 정해야 한다. 이 셋을 차례로 풀어 보자.

## 1. 배치가 소라의 계정을 빌려 쓰면

처음 배치를 만든 사람은 쉬운 길을 골랐다. 운영 담당인 소라의 아이디와 비밀번호를 배치의 설정 파일에 적어 둔 것이다. 클라이언트에 `Direct access grants`를 켜면 앱이 아이디와 비밀번호를 보내 곧바로 토큰을 받을 수 있다. [5장](/study/keycloak/05-clients)에서 끄기로 한 그 스위치다. 배치는 새벽마다 소라로 로그인했고, 통계는 잘 나왔다.

탈은 낮에 일어난 일 때문에 났다. 소라의 계정에 생길 법한 일 세 가지를 실습 서버에서 차례로 일으키고, 그때마다 배치가 토큰을 요청하게 해 보았다.

| 낮에 있었던 일 | 새벽에 배치가 받은 답 |
|---|---|
| 소라가 비밀번호를 바꿨다 | `Invalid user credentials` |
| 회사가 소라에게 OTP 등록을 요구했다 | `Account is not fully set up` |
| 소라가 퇴사해 계정을 껐다 | `Account disabled` |

세 번 모두 400이고, 배치는 빈손으로 끝난다. 첫째는 설정 파일을 고치면 넘어가지만 나머지는 그렇지 않다. 프로그램은 휴대폰을 꺼내 일회용 번호를 읽을 수 없다. 떠난 사람의 계정을 배치 때문에 다시 켜 두면, 주인은 없는데 아무도 끄지 못하는 계정이 하나 남는다.

배치가 잘 도는 동안에도 문제는 쌓인다. Keycloak의 로그인 기록에도 API의 기록에도 `sora`라고 남으므로, 새벽 세 시에 밭 정보를 통째로 읽어 간 것이 사람인지 프로그램인지 가릴 수 없다. 권한도 넘친다. 배치는 밭 정보를 읽기만 하면 되는데, 이렇게 받은 토큰에는 소라의 `operator` 역할이 그대로 실려 있었다.

배치에게 자기 계정을 주면 셋이 함께 풀린다. 사람의 사정에 흔들리지 않고, 기록에는 배치의 이름이 남고, 배치에 필요한 권한만 붙일 수 있다.

## 2. 서비스 계정 켜기

사람이 아니라 프로그램이 쓰는 계정을 **서비스 계정**(service account)이라고 한다. Keycloak에서는 배치가 쓸 사용자를 따로 만들 필요가 없다. 배치를 등록해 둔 클라이언트에서 스위치 하나를 켜면 그 클라이언트에 딸린 계정이 저절로 생긴다.

실습 Realm의 `field-batch`에는 이미 켜져 있다. 직접 만든다면 `Clients`에서 `Create client`를 눌러 이름을 적고, 다음 단계인 `Capability config`에서 `Client authentication`을 켠다. `Authentication flow`에는 `Service account roles`만 남긴다. 배치에는 로그인 화면이 필요 없으므로 처음부터 체크돼 있는 `Standard flow`는 푼다.

![Client authentication을 켜고 Service account roles만 고른 field-batch의 Capability config 화면](/images/study-keycloak/06-capability-light.png)
![Client authentication을 켜고 Service account roles만 고른 field-batch의 Capability config 화면](/images/study-keycloak/06-capability-dark.png)

이름만 보면 역할을 고르는 칸 같지만, 이 스위치가 묻는 것은 따로 있다. "이 앱이 사용자 없이 자기 이름으로 토큰을 받아도 되는가?" 켜면 OAuth의 Client Credentials 흐름이 열린다. 앱이 자기를 증명하는 것만으로 토큰을 받는 흐름이라, 증명할 시크릿이 없는 공개 클라이언트에서는 이 칸이 눌리지 않는다.

켜는 순간 Keycloak은 세 가지를 해 둔다.

1. 이 클라이언트에 딸린 사용자 `service-account-field-batch`를 만든다. 비밀번호가 없어서 로그인 화면에는 쓸 수 없다.
2. `service_account`라는 클라이언트 스코프를 붙인다. 토큰에 `client_id` 같은 값을 넣어 주는 매퍼 묶음이다.
3. 클라이언트 상세 화면에 `Service account roles` 탭을 연다. 1번의 사용자에게 역할을 붙이는 자리다.

이제 배치는 요청 한 번으로 토큰을 받는다.

```bash
curl -s http://localhost:8180/realms/saessak/protocol/openid-connect/token \
  -u field-batch:field-batch-secret \
  -d grant_type=client_credentials \
  -d scope=fields.read
```

받은 액세스 토큰을 풀어 필요한 줄만 남기면 다음과 같다.

```json
{
  "iss": "http://localhost:8180/realms/saessak",
  "aud": ["farm-api", "account"],
  "sub": "7c2c770a-8362-46d6-a1a2-aed0f78df897",
  "azp": "field-batch",
  "client_id": "field-batch",
  "preferred_username": "service-account-field-batch",
  "scope": "email fields.read profile"
}
```

`client_id`에는 클라이언트의 이름이, `sub`에는 딸려 나온 사용자의 번호가 적혔다. 배치는 자기를 증명할 때는 클라이언트이고, 권한을 받을 때는 사용자다. Keycloak에서 역할을 받는 쪽은 클라이언트가 아니라 사용자다. 그래서 역할을 받아 둘 사용자를 배치 앞으로 하나 만들어 준 것이다.

![배치가 시크릿으로 클라이언트임을 증명하고, 딸린 사용자의 번호와 역할이 토큰에 담기는 구조](/images/study-keycloak/06-service-account-parts-light.png)
![배치가 시크릿으로 클라이언트임을 증명하고, 딸린 사용자의 번호와 역할이 토큰에 담기는 구조](/images/study-keycloak/06-service-account-parts-dark.png)

민지가 로그인해 받은 토큰과 견주면 `sid`와 `name`이 없다. 로그인한 사람이 없으니 적어 둘 세션도 이름도 없다. 응답에 리프레시 토큰도 없어서, 5분이 지나 만료되면 같은 요청을 다시 보낸다.

API가 프로그램의 요청만 골라내야 한다면 `client_id` 클레임이 있는지를 본다. `preferred_username`이 `service-account-`로 시작하는지를 보면 안 된다. 그런 아이디는 사람에게도 줄 수 있기 때문이다.

### 켜고 끌 때 조심할 것

서비스 계정의 사용자는 `Users` 목록에도, 사용자 수에도 나오지 않는다. 계정을 점검하는 날 빠뜨리기 쉬우므로, 이 스위치를 켠 클라이언트의 `Service account roles` 탭을 따로 본다.

스위치를 끄면 이 사용자는 지워진다. 껐다가 곧바로 다시 켜도 번호가 다른 새 사용자가 생기고, 붙여 두었던 역할은 사라진다. 배치를 잠시 세우고 싶을 때는 이 스위치를 건드리지 말고 클라이언트 오른쪽 위의 `Enabled`를 끈다. 그동안 토큰 요청은 401로 거절되고, 다시 켜면 역할까지 그대로 돌아온다.

사람이 로그인하는 클라이언트에 이 스위치를 함께 켜는 일도 피한다. 새싹농장 웹의 `farm-web`에 배치의 권한까지 얹으면, 웹의 시크릿 하나가 새었을 때 두 곳의 권한이 함께 넘어간다. 앱이 둘이면 클라이언트도 둘이다.

## 3. 권한 주기: 401과 403을 지나 200까지

배치가 내는 통계에 가입한 사용자 수를 넣기로 했다고 하자. 사용자 정보는 새싹농장 API가 아니라 Keycloak이 갖고 있다. Keycloak에는 관리 콘솔에서 하는 일을 프로그램으로 할 수 있는 Admin API가 있고, 사용자 수를 묻는 요청은 `GET /admin/realms/saessak/users/count`다. 배치가 이 요청을 부를 수 있게 만들어 보자.

먼저 역할이 필요하다. Realm을 관리하는 권한은 Realm마다 미리 만들어져 있는 `realm-management`라는 클라이언트에 역할로 잘게 나뉘어 들어 있다. 사용자를 보는 권한은 그 가운데 `view-users`다. 이렇게 클라이언트에 딸린 역할이 무엇인지는 [8장](/study/keycloak/08-roles-groups)에서 다루고, 지금은 붙이기만 한다. `field-batch`의 `Service account roles` 탭에서 `Assign role`을 누르고, `Client roles`를 골라 `view-users`를 찾아 붙인다.

![field-batch의 Service account roles 탭에서 Assign role 메뉴를 연 모습과 붙어 있는 view-users 역할](/images/study-keycloak/06-service-account-roles-light.png)
![field-batch의 Service account roles 탭에서 Assign role 메뉴를 연 모습과 붙어 있는 view-users 역할](/images/study-keycloak/06-service-account-roles-dark.png)

### 역할만으로는 401

역할을 붙인 뒤 토큰을 새로 받아 불러 본다. 필요한 줄만 남겼다.

```http
GET /admin/realms/saessak/users/count HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…

HTTP/1.1 401 Unauthorized
Content-Type: application/json

{"error":"HTTP 401 Unauthorized"}
```

역할이 제대로 붙지 않은 것일까? 토큰을 풀어 보면 그렇지는 않다.

```json
"resource_access": {
  "realm-management": {
    "roles": ["view-users", "query-groups", "query-users"]
  }
}
```

`view-users`는 그 안에 `query-groups`와 `query-users`를 품고 있어 셋이 함께 실렸다. 역할은 있는데도 거절됐고, 응답에도 서버의 기본 로그에도 까닭은 적혀 있지 않다.

빠진 것은 토큰의 용도 표시다. 26.8.2부터 Admin API는 역할을 보기에 앞서 이 토큰이 [Admin API에 쓰라고 발급된 것인지](https://www.keycloak.org/docs/latest/server_admin/index.html#_admin_api_audience)를 확인한다. 배치가 밭 정보를 읽으려고 받은 토큰이 어딘가에서 새더라도 그것으로 Keycloak을 관리할 수는 없게 하려는 것이다. 용도를 표시해 주는 것은 `kc-admin-api`라는 클라이언트 스코프이고, 직접 만든 클라이언트에는 손으로 붙여야 한다. 공식 개발자 안내서의 [서비스 계정 예제](https://www.keycloak.org/docs/latest/server_development/index.html#authenticating-with-a-service-account)에도 2026년 12월 현재 이 단계가 빠져 있어서, 그대로 따라 하면 똑같은 401을 만난다.

### 스코프를 붙이면 200

`field-batch`의 `Client scopes` 탭에서 `Add client scope`를 누르고, `kc-admin-api`에 체크한 다음 `Add`에서 `Optional`을 고른다.

![kc-admin-api에 체크하고 Add 메뉴에서 Default와 Optional 가운데 고르는 창](/images/study-keycloak/06-add-scope-light.png)
![kc-admin-api에 체크하고 Add 메뉴에서 Default와 Optional 가운데 고르는 창](/images/study-keycloak/06-add-scope-dark.png)

`Default`로 붙이면 이 클라이언트가 받는 모든 토큰에 표시가 붙는다. 밭 정보를 읽으려고 받은 토큰까지 Admin API의 문을 열 까닭은 없다. 그래서 `Optional`로 붙이고, Admin API를 부를 때만 요청에 스코프를 적는다.

```bash
BATCH=$(curl -s http://localhost:8180/realms/saessak/protocol/openid-connect/token \
  -u field-batch:field-batch-secret \
  -d grant_type=client_credentials \
  -d scope=kc-admin-api \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['access_token'])")

curl -s http://localhost:8180/admin/realms/saessak/users/count \
  -H "Authorization: Bearer $BATCH"
```

이번에는 200과 함께 `3`이 온다. 민지, 준호, 소라다. 서비스 계정은 세지 않는다.

같은 토큰으로 클라이언트 목록을 달라고 하면 어떻게 될까?

```http
GET /admin/realms/saessak/clients HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…

HTTP/1.1 403 Forbidden
Content-Type: application/json

{"error":"HTTP 403 Forbidden"}
```

401이 아니라 403이다. 문은 통과했지만 클라이언트를 보는 역할(`view-clients`)이 없다는 뜻이다. Admin API는 이렇게 두 가지를 차례로 확인하고, 어디서 막혔는지를 상태 코드로 알려 준다.

![Admin API가 토큰의 용도를 먼저 보고 역할을 나중에 보며, 막힌 곳에 따라 401과 403을 주는 모습](/images/study-keycloak/06-admin-api-gates-light.png)
![Admin API가 토큰의 용도를 먼저 보고 역할을 나중에 보며, 막힌 곳에 따라 401과 403을 주는 모습](/images/study-keycloak/06-admin-api-gates-dark.png)

그러니 401이면 스코프부터 본다. 클라이언트에 `kc-admin-api`를 붙였는지, `Optional`이라면 요청에 적었는지, 토큰이 만료되지는 않았는지를 확인한다. 403이면 역할을 본다. 그 일에 맞는 역할을 붙였는지, 붙였다면 토큰의 `resource_access`에도 실렸는지를 확인한다. 8장에서 토큰에 싣는 역할을 줄이고 나면 붙여 둔 역할이 토큰에서 빠질 수 있기 때문이다.

이 스코프가 토큰에 무엇을 적어 넣었고 그것이 왜 다른 API에도 필요한지는 [9장](/study/keycloak/09-client-scope-mapper)에서 이 토큰을 다시 꺼내 살펴본다.

::: details 같은 일을 명령으로 하기
`kcadm.sh`는 Keycloak에 들어 있는 관리 명령이다. 클라이언트를 만들고, 역할을 주고, 스코프를 붙이는 데까지를 한 번에 한다. 실습 Realm에는 `field-batch`가 이미 있으므로 새로 해 보려면 이름을 바꾼다.

```bash
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }

kc config credentials --server http://localhost:8080 --realm master \
  --user admin --password admin

kc create clients -r saessak -s clientId=field-batch \
  -s serviceAccountsEnabled=true -s standardFlowEnabled=false

kc add-roles -r saessak --uusername service-account-field-batch \
  --cclientid realm-management --rolename view-users

# 스코프는 이름이 아니라 내부 ID로 붙인다
CID=$(kc get clients -r saessak -q clientId=field-batch \
  --fields id --format csv --noquotes)
SID=$(kc get client-scopes -r saessak --fields id,name --format csv --noquotes \
  | grep ',kc-admin-api$' | cut -d, -f1)
kc update clients/$CID/optional-client-scopes/$SID -r saessak
```
:::

### 이미 만들어 둔 클라이언트라면

관리 콘솔과 `kcadm.sh`가 쓰는 두 클라이언트(`security-admin-console`, `admin-cli`)에는 이 스코프가 처음부터 `Default`로 붙어 있어 아무것도 하지 않아도 된다. 옛 판에서 올린 Realm에도 이 둘에는 저절로 붙는다. 직접 만든 클라이언트에는 붙여 주지 않으므로, 잘 돌던 자동화가 [26.8.2로 올린 날](https://www.keycloak.org/docs/latest/upgrading/index.html#admin-rest-api-now-enforces-an-audience-check)부터 401을 받는다면 이것부터 확인한다.

`Optional`로 붙인 것을 나중에 `Default`로 바꿀 때도 걸리는 자리가 있다. 콘솔에서는 `Assigned type`만 바꾸면 된다. API로 할 때는 `optional-client-scopes`에서 먼저 떼고 `default-client-scopes`에 붙여야 한다. 떼지 않고 붙이면 204가 오지만 아무것도 바뀌지 않는다.

### 필요한 만큼만, 가까운 곳에

`realm-admin` 역할을 주면 무엇을 불러도 403이 나지 않는다. 대신 배치의 시크릿 하나가 새면 Realm 전체가 넘어간다. 통계를 내는 데는 `view-users` 하나면 충분하다. 더 줄여 볼 수 있을까 싶어 `query-users`만 주었더니 200이 왔지만 답은 `0`이었다. 오류가 아니라 틀린 숫자가 나오는 셈이라, 역할을 줄일 때는 상태 코드만 보지 말고 결과까지 확인한다.

관리 역할을 담은 클라이언트는 두 곳에 있다. 여러 Realm을 다루는 도구를 만들다 보면 헷갈리는 자리다.

| 견줄 것 | `realm-management` | `saessak-realm` |
|---|---|---|
| 있는 곳 | `saessak` Realm | `master` Realm |
| 역할을 받는 계정 | `saessak`의 계정 | `master`의 계정 |
| 알맞은 때 | Realm 하나만 다룬다 | 여러 Realm을 다룬다 |

`master`에는 `realm-management`가 없다. 그 대신 Realm이 하나 생길 때마다 `{Realm 이름}-realm`이라는 클라이언트가 `master`에 함께 생기고, 이름이 거의 같은 역할들이 들어 있다. 밭 통계 배치처럼 한 Realm만 보는 프로그램은 그 Realm 안에 두고 `realm-management`의 역할을 준다. `master`에 있는 계정은 실수로 역할을 하나 더 주는 순간 다른 Realm까지 건드릴 수 있기 때문이다.

## 4. 시크릿을 보내지 않고 증명하기

지금까지 배치는 토큰을 받을 때마다 시크릿을 통째로 보냈다. 같은 값이 배치의 설정에도, Keycloak에도 있고, 그 사이의 어딘가에 로그로 남을 수도 있다. 한 곳에서만 새어도 누구든 배치 행세를 할 수 있다.

열쇠를 한 쌍 만들어 하나만 건네면 사정이 달라진다. 배치는 개인 키를 혼자 갖고, Keycloak에는 공개 키만 등록한다. 토큰을 받을 때는 "나는 `field-batch`다"라고 적은 짧은 글에 개인 키로 서명해서 보낸다. 이 글이 **서명한 JWT**(signed JWT)이고, 규격에서는 `private_key_jwt`라고 부른다. Keycloak 쪽에서 새어 나갈 수 있는 것은 공개 키뿐이고, 공개 키로는 서명을 만들어 낼 수 없다.

### 키를 만들고 등록하기

키는 배치가 도는 쪽에서 만든다.

```bash
openssl genrsa -out batch.key 2048
openssl rsa -in batch.key -pubout -out batch.pub
```

콘솔에서는 두 곳을 고친다. 먼저 `Keys` 탭에서 `Import`를 눌러 `Archive format`을 `Public Key PEM`으로 고르고 `batch.pub`을 올린다. 그다음 `Credentials` 탭에서 `Client Authenticator`를 `Signed JWT`로 바꿔 저장한다. 저장하는 순간부터 시크릿은 통하지 않는다. 옛 방식대로 요청하면 400과 함께 `Parameter client_assertion_type is missing`이 돌아온다. `Client Id and Secret`으로 되돌리면 쓰던 시크릿이 그대로 살아난다.

늘 떠 있는 서버라면 파일을 올리는 대신 공개 키를 주소 하나에 내걸고 `Use JWKS URL`을 켜는 편이 낫다. 키를 바꿨을 때 Keycloak이 새 키를 알아서 읽어 간다. 거꾸로 목록에서 뺀 키는 Keycloak이 전에 받아 둔 목록이 남아 있는 동안 더 통한다. 잃어버린 기기처럼 바로 끊어야 하는 것이 있으면 키를 클라이언트에 직접 적는다([31장](/study/keycloak/31-capstone) 2절). 같은 탭의 `Generate RSA keys`는 쓰지 않는다. Keycloak이 개인 키를 만들어 내려 주는 방식이라 [폐기 예고](https://www.keycloak.org/docs/latest/server_admin/index.html#client-credentials)됐다.

### 서명한 JWT로 토큰 받기

글에는 누가 누구에게 보내는지, 언제까지 쓸 수 있는지를 적는다. `iss`와 `sub`에는 클라이언트의 이름을, `aud`에는 받는 쪽인 Realm의 발급자 주소를 적는다. `jti`는 글마다 새로 붙이는 번호다. `iat`와 `exp`는 만든 시각과 만료되는 시각이고, 만료는 1분 뒤로 짧게 잡는다. 다음 스크립트는 이 글을 만들고 서명해서 보낸다.

```bash
#!/bin/bash
ISSUER=http://localhost:8180/realms/saessak
CLIENT=field-batch
NOW=$(date +%s)

b64url() { openssl base64 -A | tr '+/' '-_' | tr -d '='; }

HEADER=$(printf '{"alg":"RS256","typ":"JWT"}' | b64url)
PAYLOAD=$(printf '{"iss":"%s","sub":"%s","aud":"%s","jti":"%s","iat":%d,"exp":%d}' \
  "$CLIENT" "$CLIENT" "$ISSUER" "$(uuidgen)" "$NOW" "$((NOW + 60))" | b64url)
SIGN=$(printf '%s.%s' "$HEADER" "$PAYLOAD" \
  | openssl dgst -sha256 -sign batch.key -binary | b64url)

curl -s "$ISSUER/protocol/openid-connect/token" \
  -d grant_type=client_credentials \
  -d client_assertion_type=urn:ietf:params:oauth:client-assertion-type:jwt-bearer \
  -d client_assertion="$HEADER.$PAYLOAD.$SIGN" \
  -d scope=fields.read
```

응답은 시크릿을 보냈을 때와 똑같다. 요청 어디에도 `client_id`를 따로 적지 않았는데, Keycloak은 글의 `sub`를 보고 누구인지 안다. 실제 배치에서는 쓰는 언어의 OAuth 라이브러리가 이 일을 대신한다.

글을 조금씩 틀리게 만들어 보내면 Keycloak이 무엇을 확인하는지 드러난다. 모두 400 `invalid_client`였고, 설명만 달랐다.

| 바꾼 것 | 응답의 `error_description` |
|---|---|
| 한 번 쓴 글을 다시 보냄 | `Token reuse detected` |
| `jti`를 뺌 | `Token jti claim is required` |
| `aud`에 주소를 둘 적음 | `Multiple audiences not allowed` |
| 만든 지 60초가 지남 | `Token was issued too far in the past…` |

첫 줄 덕분에 로그에 남은 글을 누가 주워도 쓸모가 없다. 마지막 줄은 `exp`를 한 시간 뒤로 넉넉히 적었을 때의 결과다. 그렇게 적어도 Keycloak은 만든 지 60초가 지난 글을 받지 않는다. 이 시간은 `Credentials` 탭의 `Max expiration`에서 바꾼다.

`aud`에는 발급자 주소 하나만 적는다. 토큰을 받는 주소(`…/protocol/openid-connect/token`)를 적은 옛 예제도 아직 통과하지만, 그렇게 쓰면 안 되는 까닭이 [OAuth 스터디 8장](/study/oauth/08-client-credentials-device-flow)에 있다.

### 인증서로 증명하기

`Client Authenticator`에서 `X509 Certificate`를 고르면 글을 보내는 대신 연결을 맺을 때 인증서를 내민다. 이 방식이 mTLS다. Keycloak은 인증서에 적힌 주인의 이름(`Subject DN`)이 등록한 것과 같은지 보고, 26.7부터는 [그 인증서를 내준 기관의 이름](https://www.keycloak.org/docs/latest/upgrading/index.html#x509-client-authentication-requires-ca-subject-dn)까지 적게 한다. Keycloak 앞에 프록시가 있으면 프록시가 받은 인증서를 Keycloak에 넘겨 주는 설정도 필요하다. 서버마다 인증서를 나눠 주고 갈아 주는 체계를 이미 갖춘 회사가 아니라면 서명한 JWT가 훨씬 가볍다.

## 5. 시크릿이 아예 없는 방법

서명한 JWT도 개인 키 파일 하나는 배치가 들고 있어야 한다. 배치가 [쿠버네티스](/study/kubernetes/)에서 돈다면 그것마저 없앨 수 있다. 쿠버네티스를 쓰지 않는다면 6절로 건너뛰어도 된다.

쿠버네티스는 Pod가 뜰 때 "이 Pod는 `farm` 네임스페이스의 `field-batch`다"라고 적고 서명한 토큰을 파일로 넣어 준다. [만료가 다가오면 새것으로 갈아 주기도 한다](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/#serviceaccount-token-volume-projection). 배치는 이 토큰을 그대로 Keycloak에 내민다. Keycloak은 쿠버네티스의 공개 키로 서명을 확인하고, 거기 적힌 이름이 `field-batch` 클라이언트와 이어져 있으면 토큰을 내준다. 이렇게 다른 곳이 보증한 신원을 믿고 클라이언트를 인증하는 것을 **연합 클라이언트 인증**(federated client authentication)이라고 한다.

![시크릿, 서명한 JWT, 연합 신원에서 배치가 갖는 것과 오가는 것과 Keycloak이 갖는 것의 비교](/images/study-keycloak/06-client-proof-light.png)
![시크릿, 서명한 JWT, 연합 신원에서 배치가 갖는 것과 오가는 것과 Keycloak이 갖는 것의 비교](/images/study-keycloak/06-client-proof-dark.png)

아래로 내려갈수록 사람이 만들고 지키고 바꿔야 할 값이 줄어든다. 맨 아랫줄에는 하나도 없다.

등록은 두 단계다. [쿠버네티스를 `Identity providers`에 더해](https://www.keycloak.org/docs/latest/server_admin/index.html#_identity_broker_kubernetes) 누구의 서명을 믿을지 정하고, 클라이언트의 `Client Authenticator`를 `Signed JWT - Federated`로 바꿔 그쪽에서 부르는 이름을 적는다. 쿠버네티스에서 이 이름은 `system:serviceaccount:farm:field-batch` 꼴이다. Pod에 넣어 줄 토큰은 `audience`를 Realm의 발급자 주소로 정한다.

조심할 것은 둘이다. 한 번 쓰면 끝나는 서명한 JWT와 달리 이 토큰은 만료될 때까지 여러 번 통하므로 수명을 짧게 잡는다. 그리고 네임스페이스마다 처음부터 있는 `default` 서비스 계정을 쓰지 않는다. 같은 네임스페이스의 모든 Pod가 나눠 쓰는 이름이라, 옆 Pod도 배치 행세를 할 수 있다.

26.6부터 쿠버네티스와 OIDC 공급자를 믿는 방식이 정식 지원이다. 쿠버네티스가 없어도 동작은 볼 수 있다. 실습 서버에서 다른 Realm을 바깥 공급자로 등록하고 그 Realm이 발급한 토큰을 내밀자 `field-batch`의 토큰이 나왔다. 서버끼리 신원을 증명하는 표준인 SPIFFE를 쓰는 방식은 규격이 아직 초안이라 [미리 보기](https://www.keycloak.org/docs/latest/server_admin/index.html#_identity_broker_spiffe)에 머물러 있다.

## 6. 멈추지 않고 시크릿 바꾸기

더 나은 방법이 있어도 앱은 보통 시크릿으로 시작한다. 시크릿을 쓰는 동안에는 언젠가 바꿔야 할 날이 온다. 담당자가 떠나기도 하고, 누군가 로그에 찍기도 한다.

`Credentials` 탭에는 `Regenerate`라는 단추가 있다. 누르면 새 시크릿이 나오고, 옛 시크릿은 그 자리에서 401이 된다. 새벽에 한 번 도는 배치라면 낮에 바꾸면 그만이다. 쉬지 않고 도는 새싹농장 웹이라면 이야기가 다르다. 새 시크릿을 서버에 배포하는 동안 누구도 로그인을 마치지 못한다. 인가 코드를 토큰으로 바꾸는 요청에 시크릿이 들어가기 때문이다.

### 두 시크릿이 함께 통하는 기간

26.8부터 정식 기능이 된 [시크릿 교체](https://www.keycloak.org/docs/latest/server_admin/index.html#_secret_rotation)를 켜면 시크릿을 다시 만든 뒤에도 옛것이 한동안 통한다. 켜는 곳은 [5장](/study/keycloak/05-clients)에서 본 클라이언트 정책이다. `Realm settings`의 `Client policies` 탭에서 프로파일을 하나 만들고, `Add executor`에서 `secret-rotation`을 고른다. 정할 값은 셋이고 모두 초 단위다.

- `Secret expiration`: 새로 만든 시크릿의 수명. 90일이면 `7776000`
- `Rotated Secret expiration`: 옛 시크릿을 살려 둘 시간. 2일이면 `172800`
- `Remain Expiration Time`: 앱이 스스로 등록하고 고칠 때만 쓰는 값이라 그대로 둔다

이 프로파일을 정책에 이으면서 어떤 클라이언트에 걸지 고른다. 조건 `client-access-type`에 `confidential`을 고르면 시크릿을 쓰는 클라이언트 모두에 걸린다.

::: details 같은 설정을 Admin API로 하기
`$TOKEN`은 `python3 realm.py --token`으로 받은 관리자 토큰이다. 두 요청 모두 목록을 통째로 바꾸므로, 이미 만든 정책이 있으면 `GET`으로 읽어 함께 보낸다.

```bash
KC=http://localhost:8180/admin/realms/saessak/client-policies
curl -X PUT $KC/profiles -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{
  "profiles": [{
    "name": "rotate-secret",
    "executors": [{
      "executor": "secret-rotation",
      "configuration": {
        "expiration-period": 7776000,
        "rotated-expiration-period": 172800,
        "remaining-rotation-period": 864000
      }
    }]
  }]
}'
curl -X PUT $KC/policies -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{
  "policies": [{
    "name": "rotate-secret",
    "enabled": true,
    "conditions": [{
      "condition": "client-access-type",
      "configuration": { "type": ["confidential"] }
    }],
    "profiles": ["rotate-secret"]
  }]
}'
```
:::

정책을 건 뒤 `Regenerate`를 누르면 화면에 시크릿이 둘 나온다. 위가 새것, `Secret rotated`가 옛것이고 저마다 만료되는 시각이 적혀 있다.

![Credentials 탭에 새 시크릿과 옛 시크릿이 만료 시각과 함께 나란히 있는 모습](/images/study-keycloak/06-two-secrets-light.png)
![Credentials 탭에 새 시크릿과 옛 시크릿이 만료 시각과 함께 나란히 있는 모습](/images/study-keycloak/06-two-secrets-dark.png)

실습에서 두 시크릿으로 번갈아 요청하자 모두 200이었다. 살려 둘 시간을 30초로 줄여 다시 해 보니, 30초가 지난 뒤에는 옛것만 401이 됐다.

![옛 시크릿과 새 시크릿이 겹치는 이틀 동안 배포하고, 새 시크릿도 90일 뒤에는 만료되는 시간표](/images/study-keycloak/06-secret-rotation-light.png)
![옛 시크릿과 새 시크릿이 겹치는 이틀 동안 배포하고, 새 시크릿도 90일 뒤에는 만료되는 시간표](/images/study-keycloak/06-secret-rotation-dark.png)

### 바꾸는 순서

겹치는 기간이 생겼으니 순서는 단순하다.

1. `Regenerate`를 누른다. 옛 시크릿은 이틀 동안 더 통한다.
2. 새 시크릿을 모든 서버에 배포한다.
3. 옛 시크릿을 쓰는 서버가 남았는지 확인한다. 이벤트를 저장하고 있다면([29장](/study/keycloak/29-events-monitoring)) 옛 시크릿으로 인증한 요청에는 `client_auth_detail`이 `rotated_secret`으로 남는다.
4. 더 나오지 않으면 `Invalidate`를 눌러 옛 시크릿을 없앤다. 그대로 두어도 이틀 뒤에는 사라진다.

순서를 마치기 전에 `Regenerate`를 또 누르면 안 된다. Keycloak이 기억하는 시크릿은 둘뿐이라, 두 번 누르는 순간 서버들이 아직 쓰고 있는 처음 것이 401이 된다.

::: warning 정책을 거는 날부터 시계가 돈다
이 정책은 새 시크릿에도 수명을 붙인다. 90일 안에 다시 만들지 않으면 그날부터 새 시크릿도 401이고, 저절로 바뀌지는 않는다. 이미 멈췄다면 `Regenerate`를 누른다. 그러면 만료됐던 시크릿도 겹치는 기간 동안 다시 통해서, 앱부터 살려 놓고 새것으로 옮길 수 있다.

이미 쓰던 클라이언트도 예외가 아니다. 실습에서 정책을 건 뒤 민지가 `farm-web`으로 한 번 로그인하자, 아무도 `Regenerate`를 누르지 않았는데 쓰던 시크릿에 90일 뒤의 만료 시각이 적혔다. 모든 클라이언트에 한꺼번에 걸어 두고 잊으면 석 달 뒤 여러 앱이 비슷한 시각에 멈춘다.

그러니 바꿀 날을 달력에 적거나 자동화할 준비가 된 클라이언트부터 건다. 조건을 `client-roles`로 바꾸면 정해 둔 이름의 역할을 가진 클라이언트에만 걸 수 있다.
:::

::: tip 핵심 정리
- 프로그램에게 사람의 계정을 빌려주지 않는다. 비밀번호 변경이나 퇴사에 배치가 멈추고, 기록에서 사람과 프로그램을 가릴 수 없다.
- `Service account roles`를 켜면 클라이언트에 딸린 사용자가 생기고, 역할은 그 사용자에게 붙는다. 끄면 사용자와 역할이 함께 사라진다.
- Admin API를 부르려면 `realm-management`의 역할과 `kc-admin-api` 스코프가 모두 있어야 한다. 401이면 스코프를, 403이면 역할을 본다.
- 서명한 JWT를 쓰면 시크릿이 오가지 않고, 쿠버네티스의 토큰을 믿게 하면 지킬 시크릿이 아예 없다.
- 시크릿을 그냥 다시 만들면 옛것은 바로 401이다. 멈추지 않고 바꾸려면 `secret-rotation` 정책을 먼저 걸고, 새 시크릿에도 만료일이 생긴다는 것을 잊지 않는다.
:::

::: details 확인 문제
1. 밭 통계 배치가 사용자 목록을 읽다가 어느 날부터 401을 받는다. 역할은 그대로이고 시크릿도 바꾸지 않았다. 전날 한 일은 Keycloak을 26.8.1에서 26.8.4로 올린 것뿐이다. 무엇부터 확인하겠는가?
2. 새싹농장 웹의 시크릿이 채팅방에 올라간 것을 발견했다. 정책은 걸려 있지 않다. 지금 `Regenerate`를 누르면 무슨 일이 생기는가? 정책을 먼저 걸고 누르면 무엇이 나아지고, 무엇이 나빠지는가?
3. 동료가 "Keycloak이 시크릿을 90일마다 알아서 바꿔 준다"며 정책을 모든 클라이언트에 걸자고 한다. 무엇을 바로잡아 주겠는가?

**답 가이드**
1. 배치의 클라이언트에 `kc-admin-api` 스코프가 붙어 있는지 본다. 26.8.2부터 필요해졌고, 직접 만든 클라이언트에는 저절로 붙지 않는다. `Optional`로 붙였다면 토큰을 요청할 때 `scope`에도 적는다. 역할이 모자란 것이라면 401이 아니라 403이 왔을 것이다.
2. 그냥 누르면 채팅방의 시크릿은 바로 쓸모없어지지만, 새 시크릿을 모두 배포할 때까지 로그인이 끊긴다. 정책을 걸고 누르면 로그인은 끊기지 않는다. 대신 새어 나간 옛 시크릿도 정해 둔 기간 동안 통하므로, 배포를 서두르고 끝나는 대로 `Invalidate`를 누른다. 살려 둘 시간을 짧게 잡는 것도 방법이다.
3. 저절로 바뀌지 않는다. 정책이 하는 일은 만료 시각을 붙이고, 누군가 `Regenerate`를 눌렀을 때 옛것을 잠시 살려 두는 것이다. 90일 안에 아무도 바꾸지 않으면 걸어 둔 모든 앱의 토큰 요청이 401이 된다. 바꾸고 배포하는 일을 자동으로 만들 수 있는 클라이언트부터 건다.
:::

## 다음 챕터

[7장](/study/keycloak/07-users-credentials)에서는 사람의 계정으로 돌아가, 사용자의 정보와 비밀번호가 어떻게 저장되고 바뀌는지 살펴본다.
