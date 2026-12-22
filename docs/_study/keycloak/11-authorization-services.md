---
title: "자원 단위 권한: Authorization Services"
description: "준호는 3번 밭만 고칠 수 있다는 요구 하나를 Keycloak에 옮겨 적고, API가 그 판단을 물어보게 만든다. 규칙끼리 답이 갈릴 때, 사용자가 직접 나눠 줄 때, 쓰지 않는 편이 나은 때까지 다룬다."
date: 2026-12-22
tags: [Keycloak, 인가, AuthorizationServices, UMA]
prev: /study/keycloak/10-sessions-tokens
next: /study/keycloak/12-saml
---

# 자원 단위 권한: Authorization Services

::: info 학습 목표
- "누가 어느 자원에 무엇을 할 수 있다"는 요구를 자원, 스코프, 정책, 권한으로 나눠 등록할 수 있다.
- 한 자원에 걸린 규칙들의 답이 갈릴 때 결과를 예측하고 알맞은 `Decision strategy`를 고를 수 있다.
- API가 판단을 물어보는 요청을 만들고, 여럿을 묶어 물으면 왜 위험한지 설명할 수 있다.
- UMA의 티켓을 누가 내주고 누가 어디에 내는지 순서대로 설명할 수 있다.
- 자원의 수와 바뀌는 횟수를 보고 판단을 앱, Keycloak, 전용 시스템 가운데 어디에 둘지 고를 수 있다.
:::

::: tip 시작하기 전에
[8장](/study/keycloak/08-roles-groups)의 역할과 그룹, [6장](/study/keycloak/06-service-account)의 서비스 계정을 먼저 읽는다. API가 토큰을 확인하는 코드는 [OAuth 스터디 20장](/study/oauth/20-spring-resource-server)에 있다.
:::

민지가 소라에게 부탁했다. "준호 씨가 이제 3번 밭을 맡아요. 3번 밭은 준호 씨도 고칠 수 있게 해 주세요. 다른 밭은 지금처럼 저만 고치고요." 준호의 계정에는 작업자 역할이, 민지의 계정에는 농장주 역할이 붙어 있다. 소라는 8장에서 하던 대로 역할을 하나 더 만들려다가 손을 멈췄다. 다음 달에 누가 5번 밭을 맡으면 또 만들어야 하기 때문이다.

이 장은 이 부탁 하나를 끝까지 따라간다. 부탁을 Keycloak에 규칙으로 옮겨 적고, 새싹농장 API가 요청을 받을 때마다 그 규칙에 물어보게 만든다. 다 만들고 나면 이 방법을 쓰는 것이 맞는지도 따져 본다.

## 1. 역할만으로 안 되는 요구

준호가 3번 밭을 고치면 새싹농장 API에는 `PUT /fields/3`이라는 요청이 준호의 액세스 토큰과 함께 온다. 토큰에는 이 사람이 준호이고 역할이 `worker`라는 것이 적혀 있다. 3번 밭을 맡았다는 말은 어디에도 없다. 그러니 역할만 보는 API가 고를 수 있는 것은 둘뿐이다. 작업자를 통과시키면 준호가 1번 밭까지 고치고, 막으면 3번 밭도 고치지 못한다.

역할은 그 사람이 무슨 일을 하는지 적는 것인데, 민지의 부탁은 사람과 밭 사이의 이야기다. `field-3-editor`라는 역할을 만들면 당장은 풀리지만, 밭마다 역할이 하나씩 늘고 토큰도 그만큼 길어진다. 8장 끝에서 피하기로 한 길이다.

부탁을 표로 옮기면 다음과 같다. 소라는 새싹농장 회사의 운영자라서 농장의 밭을 고치지 않는다.

| 누가 | 1번 밭 고치기 | 3번 밭 고치기 |
|---|---|---|
| 민지(농장주) | 된다 | 된다 |
| 준호(작업자) | 안 된다 | 된다 |
| 소라(운영자) | 안 된다 | 안 된다 |

이 표대로 되게 하는 방법은 둘이다. 하나는 새싹농장 API가 자기 데이터베이스에 밭마다 담당자를 적어 두고 스스로 확인하는 것이다. 가장 흔한 방법이고, 대개는 이것으로 충분하다. 다른 하나는 규칙을 Keycloak에 적어 두고, 요청이 올 때마다 "준호가 3번 밭을 고쳐도 되나?"라고 묻는 것이다. Keycloak에서 이 판단을 맡는 기능이 **Authorization Services**다.

어느 쪽을 고를지는 7절에서 정한다. 그 전에 둘째 방법을 끝까지 해 보아야 무엇을 얻고 무엇을 치르는지 보인다. 이야기를 간단히 하려고 당분간 농장은 민지의 것 하나뿐이라고 하자.

## 2. 요구를 콘솔에 옮겨 적기

규칙은 새싹농장 API를 가리키는 클라이언트 `farm-api`에 적는다. 밭을 내주는 쪽이 밭의 규칙도 갖는 셈이다. 설정을 고치는 일이므로 소라는 8장에서 사용자를 보는 권한만 받은 계정이 아니라 `master`의 관리자 계정으로 콘솔에 들어온다. `Clients`에서 `farm-api`를 열고 `Settings` 탭의 `Capability config`에서 `Authorization`을 켠 다음 저장한다. 이때 `Service account roles`도 함께 켜지는데, 무엇에 쓰는지는 6절에서 나온다. 저장하면 위쪽에 `Authorization` 탭이 생긴다.

그 안의 `Resources`, `Scopes`, `Policies`, `Permissions`는 모두 비어 있다. 예전 글에는 `Default Resource`와 `Default Policy`가 미리 들어 있다고 나오지만 [26.5부터는 만들지 않는다](https://www.keycloak.org/docs/latest/upgrading/index.html#default-authorization-policies-and-resources-are-no-longer-auto-created). 부탁을 문장째 적을 칸도 없다. 문장을 낱말로 나눠 저마다 맞는 자리에 적어야 한다.

![준호는 정책으로, 3번 밭은 자원으로, 고칠 수 있다는 스코프로 나뉘고 권한이 셋을 잇는 모습](/images/study-keycloak/11-four-parts-light.png)
![준호는 정책으로, 3번 밭은 자원으로, 고칠 수 있다는 스코프로 나뉘고 권한이 셋을 잇는 모습](/images/study-keycloak/11-four-parts-dark.png)

먼저 "고친다"를 적는다. 밭에 할 수 있는 동작이고, 콘솔에서는 **스코프**(Authorization scope)라고 부른다. `Scopes` 탭에서 `view`와 `edit`를 만든다. 이름이 같은 말이 둘 더 있으니 여기서 갈라 둔다. OAuth 요청에 적는 `scope`와 [9장](/study/keycloak/09-client-scope-mapper)의 클라이언트 스코프는 앱에 무엇을 맡길지를 적고, 여기의 스코프는 밭에 무엇을 할 수 있는지를 적는다.

다음은 "3번 밭"이다. 지켜야 할 대상 하나하나를 **자원**(Resource)이라고 한다. `Resources` 탭에서 `Create resource`를 누르고 `Name`에 `field-3`, `Display name`에 `3번 밭`을 적은 다음, `Authorization scopes`에서 방금 만든 둘을 고른다. API가 물을 때는 `Name`을 쓴다. `Type`에는 `field`, `URIs`에는 `/fields/3`을 적는다. 앞의 것은 3절에서, 뒤의 것은 5절에서 쓴다. 1번 밭과 2번 밭도 같은 꼴로 만든다.

"준호는"은 조건이다. 묻는 사람이 누구인지, 지금이 언제인지 같은 조건 하나를 따져 맞는지 아닌지 답하는 것이 **정책**(Policy)이다. `Policies` 탭에서 `Create client policy`를 누르고 `User`를 고른 다음 준호를 넣는다. 정책의 이름도 `준호`라고 지었다. 단추에 적힌 말은 [5장](/study/keycloak/05-clients)의 클라이언트 정책과 같지만 서로 상관이 없다. 이 정책은 밭을 전혀 모른다. "묻는 사람이 준호인가?"에만 답하므로 다른 밭에도 다시 쓸 수 있다.

이제 셋을 이을 차례다. "이 자원의 이 동작은 이 정책을 통과해야 한다"고 적은 줄이 **권한**(Permission)이다. `Permissions` 탭에서 `Create permission`을 누르고 `Create scope-based permission`을 고르면, 앞에서 만든 것을 하나씩 고르는 화면이 나온다.

![3번 밭 고치기라는 권한에 자원 field-3, 스코프 edit와 view, 정책 준호를 고른 화면](/images/study-keycloak/11-permission-light.png)
![3번 밭 고치기라는 권한에 자원 field-3, 스코프 edit와 view, 정책 준호를 고른 화면](/images/study-keycloak/11-permission-dark.png)

여기까지 적으면 부탁 가운데 준호의 몫이 옮겨진다. 민지의 몫은 3절에서 적는다. 아래쪽의 `Decision strategy`는 정책을 여럿 넣었을 때 쓰는 칸이라 지금은 그대로 둔다. 동작을 가리지 않고 자원 전체에 걸고 싶을 때는 `Create resource-based permission`을 고른다.

앱을 고치기 전에 콘솔에서 먼저 시험해 볼 수 있다. `Evaluate` 탭에서 사용자로 준호를, 자원과 동작으로 `field-3`과 `edit`를 고르고 `Evaluate`를 누르면 `Permit`이 나온다. 자원을 `field-1`로 바꾸면 허락도 거절도 아닌 `No search results`가 나온다. 1번 밭에는 걸려 있는 권한이 없다는 뜻이다. 이런 자원을 API가 실제로 물으면 답은 거절이다. 적지 않은 일은 거절하는 것이 기본이기 때문이다.

::: details 같은 일을 명령으로 하기
`kc`는 [6장](/study/keycloak/06-service-account)에서 만든 것과 같은 줄임 명령이다. 두 스위치는 함께 켠다. 서비스 계정 없이 `Authorization`만 켜려고 하면 500이 난다.

```bash
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }
kc config credentials --server http://localhost:8080 --realm master \
  --user admin --password admin

API=$(kc get clients -r saessak -q clientId=farm-api --fields id --format csv --noquotes)
kc update clients/$API -r saessak \
  -s serviceAccountsEnabled=true -s authorizationServicesEnabled=true
AZ=clients/$API/authz/resource-server

# 스코프와 자원
kc create $AZ/scope -r saessak -s name=view
kc create $AZ/scope -r saessak -s name=edit
for n in 1 2 3; do
  kc create $AZ/resource -r saessak -b '{
    "name": "field-'$n'", "displayName": "'$n'번 밭", "type": "field",
    "uris": ["/fields/'$n'"], "scopes": [{"name": "view"}, {"name": "edit"}]
  }'
done

# 정책과 권한
JUNHO=$(kc get users -r saessak -q username=junho -q exact=true \
  --fields id --format csv --noquotes)
kc create $AZ/policy/user -r saessak -s name=준호 -s 'users=["'$JUNHO'"]'
kc create $AZ/permission/scope -r saessak -b '{
  "name": "3번 밭 고치기", "resources": ["field-3"],
  "scopes": ["view", "edit"], "policies": ["준호"]
}'
```
:::

::: warning 스위치를 끄면 규칙이 모두 지워진다
`Capability config`의 `Authorization`을 끄고 저장하면 자원, 스코프, 정책, 권한이 모두 지워진다. 콘솔은 정말 끄겠느냐고 묻지 않는다. 실습에서 다시 켜 보니 모든 탭이 비어 있었다. 잠시 멈춰 보려고 내리는 스위치가 아니다.

꺼야 한다면 먼저 `Authorization` 탭 안의 `Export`에서 `Download`를 눌러 파일로 받아 둔다. 다시 켠 뒤 `Settings`의 `Import`로 넣으면 판단 결과까지 그대로 돌아온다. 명령으로는 이렇게 한다.

```bash
kc get $AZ/settings -r saessak > farm-api-authz.json
kc create $AZ/import -r saessak -f - < farm-api-authz.json
```

자원의 내부 ID는 새로 매겨진다. 6절에서 사용자끼리 나눠 준 허락은 이 파일에 담기지 않는다.
:::

## 3. 규칙을 더하자 준호가 막혔다

준호의 일은 풀렸지만 이대로 내보내면 민지가 놀란다. 적지 않은 일은 모두 거절이라서, 지금은 농장주인 민지도 자기 밭을 고치지 못한다. "농장주는 모든 밭을 고칠 수 있다"도 적어야 한다.

밭마다 권한을 하나씩 만들 필요는 없다. 자원에 적어 둔 `Type`이 이런 때 쓰인다. 역할이 `farm-owner`인지 묻는 `Role` 정책을 `농장주`라는 이름으로 만든다. 그리고 `Create resource-based permission`에서 `Apply to resource type`을 켜고 `Resource type`에 `field`를 적는다. 이 권한의 이름은 `모든 밭은 농장주가`라고 지었다. 앞으로 4번 밭을 더하더라도 `Type`이 `field`이기만 하면 이 권한이 저절로 걸린다.

그런데 세 사람으로 다시 물어보니 결과가 이상하다.

| 누가 | 1번 밭 고치기 | 3번 밭 고치기 |
|---|---|---|
| 민지 | 된다 | 안 된다 |
| 준호 | 안 된다 | 안 된다 |
| 소라 | 안 된다 | 안 된다 |

허락하는 규칙을 하나 더했을 뿐인데 조금 전까지 되던 준호의 3번 밭이 막혔다. 민지도 하필 3번 밭만 안 된다. `Evaluate` 탭에서 준호와 3번 밭을 다시 고르고 결과를 펼치면 까닭이 보인다.

![field-3의 edit에 걸린 두 권한 가운데 3번 밭 고치기는 Permit, 모든 밭은 농장주가는 Deny라서 전체가 Deny인 화면](/images/study-keycloak/11-evaluate-deny-light.png)
![field-3의 edit에 걸린 두 권한 가운데 3번 밭 고치기는 Permit, 모든 밭은 농장주가는 Deny라서 전체가 Deny인 화면](/images/study-keycloak/11-evaluate-deny-dark.png)

3번 밭에는 이제 권한이 둘 걸려 있다. `3번 밭 고치기`는 허락했지만, `모든 밭은 농장주가`는 준호가 농장주가 아니라서 거절했다. 이렇게 답이 갈리면 Keycloak은 `farm-api`에 정해 둔 판단 규칙을 본다. 처음 값은 `Unanimous`, 곧 모두 허락해야 통과다. 그래서 거절 하나가 전체를 막았다. 민지의 3번 밭은 반대쪽에서 막혔다. 농장주이기는 하지만 준호는 아니기 때문이다.

우리가 적고 싶었던 것은 "둘 중 하나에 해당하면 된다"였다. `Authorization` 탭 안의 `Settings`에서 `Decision strategy`를 `Affirmative`로 바꾸면 하나만 허락해도 통과한다. 바꾸고 다시 물으니 1절의 표와 똑같아졌다.

::: details 같은 일을 명령으로 하기
```bash
OWNER=$(kc get roles/farm-owner -r saessak --fields id --format csv --noquotes)
kc create $AZ/policy/role -r saessak -s name=농장주 -s 'roles=[{"id":"'$OWNER'"}]'
kc create $AZ/permission/resource -r saessak -b '{
  "name": "모든 밭은 농장주가", "resourceType": "field", "policies": ["농장주"]
}'
kc update $AZ -r saessak -s decisionStrategy=AFFIRMATIVE
```
:::

### 판단 규칙은 두 군데에 있다

2절에서 그대로 둔 칸의 이름도 `Decision strategy`였다. 권한 안에 있는 그 칸은 그 권한에 넣은 정책들의 답을 모은다. 방금 바꾼 `Settings`의 것은 한 자원에 걸린 권한들의 답을 모은다.

준호가 수확철인 9월부터 11월까지만 3번 밭을 고칠 수 있다고 하자. 달을 9부터 11까지로 적은 `Time` 정책을 만들어 `3번 밭 고치기`에 `준호`와 함께 넣는다. 이번에는 둘 다 맞아야 하므로 권한 안의 규칙은 `Unanimous`여야 한다. 12월에 물어보니 403이 왔다. 이 칸을 `Affirmative`로 바꾸자 12월인데도 200이 왔다. 준호라는 것만으로 통과해 버려서, 달을 적은 보람이 없어진다.

그래서 권한 안에서는 `Unanimous`로 조건을 더해 좁히고, 권한끼리는 `Affirmative`로 허락하는 길을 늘린다고 정해 두면 헷갈릴 일이 적다. 권한 안에서는 `Consensus`도 고를 수 있다. 허락이 거절보다 많아야 통과하는 다수결이고, 1대 1이면 거절이다.

`Time` 정책에서는 달, 날짜, 시, 분을 고를 수 있고 요일을 고르는 칸은 없다. 시각은 서버의 시간대로 따진다. 컨테이너는 대개 UTC로 돌기 때문에, 아침 6시부터라고 적은 정책이 한국에서는 오후 3시에 열린다. 시간을 적었다면 `Evaluate`로 한 번 확인한다.

### 정책이 무엇을 보고 답하나

`User`, `Role`, `Time` 말고도 어느 그룹에 있는지(`Group`), 어느 앱이 받은 토큰인지(`Client`), 토큰의 클레임이 어떤 모양인지(`Regex`)를 볼 수 있다. `Aggregated`는 만들어 둔 정책 여럿을 하나로 묶고, 어느 정책이든 `Logic`을 `Negative`로 바꾸면 답이 뒤집힌다.

자주 쓰는 `Role` 정책에는 알아 둘 것이 있다. 이 정책은 그 사람이 지금 가진 역할이 아니라 토큰에 적힌 역할을 본다. 그래서 8장 5절에서 `Full scope allowed`를 끄면서 농장주 역할을 더하는 것을 빠뜨렸다면, 민지도 농장주가 아니라는 답을 받는다. 거꾸로 농장주 역할을 거둔 사람은 토큰이 만료될 때까지 통과한다. 정책을 열어 `Fetch Roles`를 켜면 토큰 대신 지금의 역할을 확인하므로 두 문제가 함께 사라진다. `Group` 정책은 `Groups claim`을 비워 두면 처음부터 지금의 소속을 본다.

### 농장이 여럿이면

이제 농장이 하나뿐이라는 가정을 풀어 보자. `농장주` 정책은 농장주인지만 묻고 어느 농장의 농장주인지는 묻지 않는다. 옆 농장의 주인이 가입하는 순간 그 사람도 민지의 밭을 모두 고칠 수 있게 된다.

막으려면 농장마다 규칙을 따로 둬야 한다. 8장에서 농장마다 만든 `owners` 그룹을 묻는 `Group` 정책을 하나씩 만들고, 자원의 `Type`도 `east-field`처럼 농장마다 나눠 권한을 건다. 실습에서도 동쪽 농장의 `owners`에 넣은 사람만 동쪽 밭을 고칠 수 있었다. 대신 농장 하나가 가입할 때마다 정책과 권한이 한 벌씩 는다. 이 셈은 7절에서 다시 꺼낸다.

## 4. 판단을 물어보기

규칙은 다 적었지만 지금까지 답을 들은 곳은 콘솔뿐이다. 규칙을 적어 두었다고 Keycloak이 밭을 고치는 요청을 막아 주지는 않는다. 그 요청은 Keycloak을 거치지 않고 새싹농장 API로 곧장 가기 때문이다. API가 요청을 받을 때마다 물어봐야 한다.

![준호가 3번 밭과 1번 밭을 고칠 때 API가 Keycloak에 판단을 물어 허락과 거절을 받는 순서](/images/study-keycloak/11-ask-decision-light.png)
![준호가 3번 밭과 1번 밭을 고칠 때 API가 Keycloak에 판단을 물어 허락과 거절을 받는 순서](/images/study-keycloak/11-ask-decision-dark.png)

2번에서 API는 하던 대로 토큰의 서명과 만료 시각과 `aud`를 확인한다. 이 일을 Keycloak이 대신해 주지는 않는다. 실습에서는 `aud`에 `farm-api`가 없는 토큰으로 물어도 판단이 그대로 나왔다.

확인이 끝나면 메서드와 주소를 보고 무엇을 물을지 정한다. `PUT /fields/3`이라면 `field-3`의 `edit`다. 물을 때는 준호가 보낸 액세스 토큰을 그대로 들고 간다. 3번의 요청은 토큰을 받을 때 쓰는 바로 그 주소로 간다. 읽기 쉽게 폼 본문의 줄을 나눴다. 실제로 보낼 때는 `#`을 `%23`으로 바꿔 적는다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOiJSUzI1NiIs…
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:uma-ticket
&audience=farm-api
&permission=field-3#edit
&response_mode=decision
```

`Authorization`에 든 것이 준호의 토큰이므로 Keycloak은 이것을 보고 누구에 대한 판단인지 안다. `audience`는 규칙을 적어 둔 클라이언트이고, `permission`은 자원의 이름과 동작을 이은 것이다. `response_mode=decision`은 답만 달라는 뜻이다. `grant_type`에 왜 `uma-ticket`이라는 이름이 붙었는지는 6절에서 이야기한다.

허락이면 이렇게 답한다.

```http
HTTP/1.1 200 OK
Content-Type: application/json

{ "result": true }
```

`field-1#edit`로 바꿔 물으면 거절한다. `result`가 `false`로 오는 것이 아니라 상태 코드부터 다르다.

```http
HTTP/1.1 403 Forbidden
Content-Type: application/json

{
  "error": "access_denied",
  "error_description": "not_authorized"
}
```

::: warning 하나씩, 동작까지 적어 묻는다
`permission`은 여러 번 적을 수 있다. 준호의 토큰으로 `field-1#edit`와 `field-3#edit`를 한 요청에 적어 보니 `{"result": true}`가 왔다. 1번 밭은 거절인데도 그렇다. `decision`은 적은 것 가운데 하나라도 허락되면 `true`라고 답하기 때문이다.

동작을 빼고 밭의 이름만 적어도 같은 일이 생긴다. `view`만 허락된 밭인데도 `true`가 나오므로, 그 답을 믿고 고치게 두면 뚫린다. 고치기 직전에는 자원 하나와 동작 하나만 적어 묻는다.
:::

### 가진 허락을 한꺼번에 받기

밭 목록 화면에서 고칠 수 있는 밭에만 단추를 보이고 싶다고 하자. 밭마다 한 번씩 물으면 요청이 너무 많다. 이럴 때는 `permission`을 빼고 `response_mode`를 `permissions`로 바꾼다. 준호가 가진 허락이 목록으로 온다.

```json
[
  {
    "rsid": "d4b52135-18a8-46e5-9f5a-4df9f7195ae6",
    "rsname": "field-3",
    "scopes": ["view", "edit"]
  }
]
```

`rsid`는 Keycloak이 자원에 매긴 내부 ID다. 목록에 없는 밭은 허락되지 않은 밭이다.

### 허락이 적힌 토큰

`response_mode`를 아예 빼면 답 대신 토큰이 온다. 준호의 액세스 토큰에 위의 목록을 더한 것으로, **RPT**(Requesting Party Token)라고 부른다. 풀어서 필요한 줄만 남기면 이렇다.

```json
{
  "aud": "farm-api",
  "azp": "farm-web",
  "authorization": {
    "permissions": [
      { "rsid": "d4b52135-…", "rsname": "field-3", "scopes": ["view", "edit"] }
    ]
  }
}
```

앱이 이 토큰을 들고 오면 API는 Keycloak에 묻지 않고 토큰만 읽어 판단할 수 있다. 묻는 시간이 없어지는 대신, 토큰이 나온 순간의 판단이 그대로 굳는다. 권한을 거둔 뒤에 이미 나간 RPT를 인트로스펙션으로 물어보니 여전히 유효했고, 허락도 그대로 적혀 있었다.

토큰이 길어지는 것도 문제다. 밭 97곳의 허락을 담자 13,414자가 됐다. Spring Boot는 요청 헤더를 기본으로 8KB까지만 받으므로([9장](/study/keycloak/09-client-scope-mapper) 5절) 이 토큰은 보낼 수도 없다. 그래서 자원마다 그때그때 묻는 방식을 기본으로 삼는다.

## 5. 앱에서 막기

새싹농장 API는 Spring Boot로 만든 리소스 서버다. 토큰을 확인하는 설정은 [OAuth 스터디 20장](/study/oauth/20-spring-resource-server)에서 끝냈으니, 4절의 요청을 보내는 부품 하나만 더한다.

```kotlin
@Component("fieldAccess")
class FieldAccess(
    @Value("\${spring.security.oauth2.resourceserver.jwt.issuer-uri}") issuer: String,
) {
    private val http = RestClient.create("$issuer/protocol/openid-connect/token")

    fun can(user: JwtAuthenticationToken, resource: String, scope: String): Boolean {
        val form = LinkedMultiValueMap<String, String>()
        form.add("grant_type", "urn:ietf:params:oauth:grant-type:uma-ticket")
        form.add("audience", "farm-api")
        form.add("permission", "$resource#$scope")
        form.add("response_mode", "decision")

        return http.post()
            .headers { it.setBearerAuth(user.token.tokenValue) } // 요청한 사람의 토큰 그대로
            .contentType(MediaType.APPLICATION_FORM_URLENCODED)
            .body(form)
            .exchange { _, response ->
                when (response.statusCode.value()) {
                    200 -> true
                    403 -> false
                    else -> error("판단을 받지 못했다: ${response.statusCode}") // 모르면 열어 주지 않는다
                }
            }
    }
}
```

컨트롤러에서는 메서드에 들어가기 전에 이 부품에 묻는다. `@PreAuthorize`가 동작하려면 앱에 `@EnableMethodSecurity`를 붙여 둔다.

```kotlin
@RestController
class FieldController {
    @PutMapping("/fields/{id}")
    @PreAuthorize("@fieldAccess.can(authentication, 'field-' + #id, 'edit')")
    fun edit(@PathVariable id: String) = mapOf("id" to id, "result" to "고쳤다")
}
```

Spring Boot 4.2.1로 띄우고 세 사람의 토큰으로 불러 보니 1절의 표대로 나왔다. 되는 칸은 200, 안 되는 칸은 403이다. 토큰 없이 부르면 묻기도 전에 401로 끝난다.

코드에서 눈여겨볼 곳은 `when`이다. 허락과 거절 말고는 모두 예외로 던진다. 여기서 `false`를 돌려주어도 막히기는 하지만, 권한이 없는 것인지 물어보는 일이 고장 난 것인지 구별할 수 없게 된다. Keycloak에 등록하지 않은 9번 밭을 고치려 하자 이 차이가 드러났다. API는 500으로 답했고 로그에는 `판단을 받지 못했다: 400 BAD_REQUEST`가 남았다. 밭을 새로 만들면서 자원으로 등록하는 일을 빠뜨린 것이다.

이 코드를 운영에 쓰려면 시간 제한을 더해야 한다. Keycloak이 느려지면 밭을 고치는 요청도 함께 기다리기 때문이다. 실습에서는 같은 컴퓨터 안에서 한 번 묻는 데 1ms에서 8ms쯤 걸렸다. 두 서버가 떨어져 있으면 오가는 시간이 더해진다.

### 직접 짜지 않으려면

같은 일을 해 주는 Java 라이브러리를 Keycloak이 낸다. [Policy enforcer](https://www.keycloak.org/securing-apps/policy-enforcer)(`org.keycloak:keycloak-policy-enforcer`)는 모든 요청을 가로채 주소로 자원을 찾고, 판단을 물은 다음 통과시키거나 막는다. 2절에서 자원에 적은 `URIs`가 여기서 쓰인다. 어느 메서드가 어느 스코프인지만 설정에 적으면 되고 컨트롤러는 고치지 않는다. 정책이 걸리지 않은 자원으로 온 요청은 막는다. 설정의 `enforcement-mode`를 `PERMISSIVE`로 바꾸면 거꾸로 통과시키므로, 처음 값인 `ENFORCING`을 그대로 둔다.

[공식 Spring 예제](https://github.com/keycloak/keycloak-quickstarts/tree/main/spring/rest-authz-resource-server)는 Spring Boot 3.3에 머물러 있지만, 2026년 11월에 나온 26.0.13을 Spring Boot 4.2.1에 끼워 보니 세 사람의 결과가 위의 코드와 똑같았다. 다른 점은 막을 때다. 토큰이 없어도, 등록하지 않은 9번 밭이어도 모두 403이라서 까닭을 가리기 어렵다.

Quarkus에는 같은 일을 하는 [확장](https://quarkus.io/guides/security-keycloak-authorization)이 있다. Node.js용 `keycloak-connect`는 [2026년 12월에 지원이 끝났으므로](https://www.keycloak.org/2026/12/node-js-connect-eol) 새로 쓰지 않는다. 맞는 라이브러리가 없으면 4절의 요청을 직접 보낸다. HTTP 요청 하나라 어느 언어에서든 어렵지 않다.

## 6. 사용자가 직접 나눠 주기

지금까지 규칙을 적은 사람은 소라다. 그런데 민지가 5번 밭의 기록을 준호에게 잠깐 보여 주고 싶을 때마다 소라에게 부탁해야 한다면 둘 다 번거롭다. 문서를 함께 쓰는 서비스에서는 문서의 주인이 직접 사람을 고른다. 남이 먼저 열어 보려다 "권한 요청"을 누르면 주인에게 알림이 가기도 한다. 이런 일을 서비스마다 따로 만들지 않도록 오가는 순서를 정해 둔 규격이 **UMA**(User-Managed Access)다. 4절의 `uma-ticket`이라는 이름도 [이 규격](https://docs.kantarainitiative.org/uma/wg/rec-oauth-uma-grant-2.0.html)에서 왔다.

### 주인이 있는 자원

먼저 `Realm settings`의 `General` 탭에서 `User-managed access`를 켠다. 처음에는 꺼져 있고, 켜야 계정 콘솔에서 자기 자원을 볼 수 있다.

그다음 5번 밭을 민지의 것으로 등록한다. 여기서 한 번 걸린다. 콘솔에서 만든 자원은 `Owner`가 늘 `farm-api`이고 바꿀 수 없다. API가 자기 서비스 계정으로 자원을 등록하는 길도 있지만, 26.6.2부터는 요청에 `owner`를 적어도 주인이 그 API가 된다. 공식 문서에는 아직 `owner`로 사용자를 정하는 예제가 있는데, 실습 서버에서는 201이 오면서 조용히 무시됐다. 사용자를 주인으로 적으려면 Admin API를 쓴다.

```bash
MINJI=$(kc get users -r saessak -q username=minji -q exact=true \
  --fields id --format csv --noquotes)
kc create $AZ/resource -r saessak -b '{
  "name": "5번 밭", "owner": {"id": "'$MINJI'"}, "ownerManagedAccess": true,
  "uris": ["/fields/5"], "scopes": [{"name": "view"}, {"name": "edit"}]
}'
```

`ownerManagedAccess`는 주인이 스스로 나눠 줄 수 있다는 표시다. 2절과 달리 `type`을 적지 않았는데, 까닭은 이 절 끝에 있다.

### 티켓은 누구의 손을 거치나

준호가 새싹농장 웹에서 5번 밭을 연다. 민지는 아직 아무에게도 나눠 주지 않았다.

![API가 Keycloak에서 티켓을 받아 앱에 넘기고, 앱이 티켓을 내고, 민지가 수락한 뒤 허락이 적힌 토큰을 받는 순서](/images/study-keycloak/11-uma-flow-light.png)
![API가 Keycloak에서 티켓을 받아 앱에 넘기고, 앱이 티켓을 내고, 민지가 수락한 뒤 허락이 적힌 토큰을 받는 순서](/images/study-keycloak/11-uma-flow-dark.png)

그림에서 손을 옮겨 다니는 티켓이 **permission ticket**이다. "5번 밭의 `view`가 필요하다"고 적고 Keycloak이 서명한 쪽지다. 어떤 자원의 어떤 동작이 필요한지는 밭을 가진 API가 안다. 그래서 티켓을 끊어 달라고 하는 쪽도, 받는 쪽도 API다(2번과 3번).

```http
POST /realms/saessak/authz/protection/permission HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOiJSUzI1NiIs…
Content-Type: application/json

[
  { "resource_id": "72e05101-7670-4ae1-94ea-953af163287c", "resource_scopes": ["view"] }
]
```

여기에 든 토큰은 준호의 것이 아니라 `farm-api`가 자기 이름으로 받은 서비스 계정의 토큰이다. 이 토큰을 UMA에서는 **PAT**(Protection API Token)라고 부른다. 2절에서 서비스 계정이 함께 켜진 까닭이 이것이다. 준호의 토큰으로 같은 요청을 보내 보니 403이 왔다.

API는 받은 티켓을 401에 실어 앱에 넘긴다(4번). 다음은 규격이 정한 모양대로 적은 예다.

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: UMA realm="saessak",
  as_uri="http://localhost:8180/realms/saessak",
  ticket="eyJhbGciOiJIUzUxMiIs…"
```

앱은 티켓과 준호의 토큰을 Keycloak에 낸다(5번). 4절의 요청에서 `audience`와 `permission` 대신 `ticket` 하나를 적은 것이다. 민지가 허락한 적이 없으므로 403이 오는데, 까닭이 `not_authorized`가 아니라 `request_submitted`다. 요청을 민지에게 남겨 두었다는 뜻이다. 민지가 계정 콘솔의 리소스 화면을 열면 5번 밭에 준호의 요청이 와 있다.

![계정 콘솔에서 준호가 5번 밭의 view를 요청했고 민지가 수락이나 거부를 고르는 창](/images/study-keycloak/11-share-request-light.png)
![계정 콘솔에서 준호가 5번 밭의 view를 요청했고 민지가 수락이나 거부를 고르는 창](/images/study-keycloak/11-share-request-dark.png)

민지가 수락한 다음 앱이 같은 티켓을 다시 내면, 이번에는 5번 밭의 허락이 적힌 RPT가 온다(8번과 9번). 앱은 이 토큰을 들고 5번 밭을 다시 연다. 티켓은 5분이면 끝나므로 민지가 늦게 수락했다면 1번부터 다시 한다. 수락한 허락은 민지가 거둘 때까지 남아서, 그동안은 티켓 없이 4절의 방법으로 물어도 허락이 나온다. `User-managed access`를 꺼도 이미 준 허락은 사라지지 않는다. 민지가 거둘 수 있는 화면만 닫힌다.

### 헷갈리기 쉬운 세 가지

사용자가 주인인 자원은 이름으로 찾지 못한다. 준호의 토큰으로 `5번 밭#view`를 묻자 그런 자원이 없다는 400이 왔다. `permission`에 이름 대신 자원의 내부 ID를 적는다.

주인이라고 저절로 통과하지도 않는다. 막 등록한 5번 밭을 민지의 토큰으로 물으면 403이다. 준호에게 `view`를 나눠 준 동안에는 민지의 `view`도 허락으로 나오니 더 헷갈린다. 민지가 주인인지는 API가 자기 데이터베이스에서 먼저 확인하고, 주인이 아닐 때만 Keycloak에 묻는 편이 낫다.

`Type`은 비워 둔다. 5번 밭의 `Type`을 `field`로 해 두었더니, 민지가 나눠 준 적이 없는데도 준호가 볼 수 있었다. Keycloak은 사용자가 주인인 자원에, `Type`이 같은 다른 자원의 권한을 물려준다. 3번 밭에 건 `3번 밭 고치기`가 5번 밭까지 따라온 것이다.

여기까지 해 보면 UMA가 가벼운 기능이 아니라는 것이 보인다. 서로 다른 앱과 API가 Keycloak을 가운데 두고 자원을 나눌 때는 정해진 순서가 있다는 것이 힘이 된다. 새싹농장 안에 "함께 보기" 단추를 만드는 것이 전부라면, 앱의 데이터베이스에 누구와 나눴는지 적는 편이 훨씬 간단하다.

## 7. 쓸 것인가

민지의 부탁은 풀렸다. 이제 미뤄 둔 물음에 답할 차례다. 규칙을 Keycloak에 두면서 새로 떠안은 것이 셋 있다.

첫째, 밭을 두 곳에 적는다. 밭은 새싹농장의 데이터베이스에 생기는데 Keycloak에도 자원으로 등록해야 한다. 한쪽을 빠뜨리면 9번 밭처럼 고장 난다.

둘째, Keycloak이 멈추면 밭을 고치는 일도 멈춘다. 토큰을 스스로 확인하기만 하는 API는 Keycloak이 잠깐 멈춰도 토큰이 만료될 때까지 버틴다. 요청마다 묻는 API는 그 자리에서 선다.

셋째, 밭이 늘면 규칙도 는다. 3절에서 보았듯이 농장마다 정책이 한 벌씩 늘고, 담당자가 저마다 다르면 밭 하나마다 권한이 하나씩 필요하다. `field-3-editor`라는 역할을 피하려고 왔는데 `3번 밭 고치기`라는 권한이 생긴 셈이다. 자원을 늘려 가며 재 본 결과는 이렇다. 밭마다 자원 하나와 담당자 권한 하나를 두었고, 밭은 거의 모두 준호가 맡게 했다. 시간은 여러 번 물은 것의 중앙값이다.

| 자원의 수 | 하나 묻기(ms) | 허락 모두 받기(ms) | RPT의 길이(자) |
|---:|---:|---:|---:|
| 4 | 1.5 | 2.9 | 1,510 |
| 100 | 1.1 | 3.1 | 13,414 |
| 500 | 8.0 | 41.9 | 63,014 |

다른 작업이 함께 도는 개발용 컴퓨터에서 잰 값이라, 크기보다 늘어나는 모양을 본다. 하나를 묻는 시간도 500에서는 늘었지만, 가진 허락을 모두 받는 시간과 토큰의 길이는 훨씬 빠르게 커진다. "내가 고칠 수 있는 밭"을 보여 주는 화면이 가장 먼저 느려진다는 뜻이다.

그래서 고르는 기준은 둘이다. 같은 판단을 앱 여럿이 나눠 써야 하는가, 그리고 자원이 얼마나 많고 얼마나 자주 바뀌는가.

![앱 하나만 판단하면 앱에서 직접 확인하고, 여러 앱이 같은 답을 내야 하면 규모에 따라 둘로 갈리는 표](/images/study-keycloak/11-choose-light.png)
![앱 하나만 판단하면 앱에서 직접 확인하고, 여러 앱이 같은 답을 내야 하면 규모에 따라 둘로 갈리는 표](/images/study-keycloak/11-choose-dark.png)

판단하는 곳이 하나라면 거기서 직접 확인한다. 밭 테이블 옆에 담당자 테이블을 두고, 요청이 오면 토큰의 `sub`로 한 줄을 찾는다. 어차피 밭을 읽으러 데이터베이스에 가는 길이라 따로 드는 시간도 거의 없다. 민지의 부탁도 새싹농장 API 하나만 지키면 되므로, 실은 이 방법이 맞는다.

여러 앱이 같은 답을 내야 하고, 자원은 수십 개쯤이며, 규칙이 어쩌다 바뀐다면 Authorization Services가 어울린다. "정산 보고서는 재무팀만, 아침 9시부터 저녁 6시까지만 연다"를 회사 안의 도구 여럿이 함께 지키는 경우가 그렇다. 규칙을 한자리에서 볼 수 있고, 앱을 다시 배포하지 않고도 바꿀 수 있다. 실습에서도 정책을 바꾸자 바로 다음 물음부터 답이 달라졌다.

여러 앱이 같은 답을 내야 하는데 자원이 수만이고 담당자가 날마다 바뀐다면, 사람과 자원의 관계를 저장하는 전용 시스템을 둔다. 거기서는 "준호가 3번 밭의 담당자다"가 규칙이 아니라 `field:3#assignee@user:junho` 같은 데이터 한 줄이다. 담당자가 바뀌어도 규칙은 그대로이고 줄만 바뀐다. 이 생각은 [Zanzibar 스터디](/study/zanzibar/01-authz-models)가, 제품은 [SpiceDB 스터디](/study/spicedb/01-overview)가 다룬다. 로그인은 Keycloak에, 판단은 SpiceDB에 맡기고 둘을 잇는 법은 [SpiceDB 스터디 11장](/study/spicedb/11-keycloak-integration)에 있다.

어느 쪽을 골라도 역할이 필요 없어지지는 않는다. "정산 메뉴는 농장주에게만 보인다"처럼 사람이 하는 일로 정해지는 것은 토큰의 역할로 막고, 밭 하나하나를 가리는 일만 위의 방법에 맡긴다.

::: tip 핵심 정리
- 역할은 사람이 하는 일을 적는다. "준호는 3번 밭만"처럼 사람과 자원 사이를 적는 요구는 역할로 풀지 않는다.
- Authorization Services는 요구를 스코프(동작), 자원(대상), 정책(조건), 권한(셋을 잇는 줄)으로 나눠 적는다. 적지 않은 일은 거절한다. 스위치를 끄면 모두 지워지므로 먼저 내보낸다.
- 서버의 판단 규칙은 처음에 `Unanimous`라, 허락하는 권한을 더해도 오히려 막힐 수 있다. 권한 안에서는 `Unanimous`로 좁히고 권한끼리는 `Affirmative`로 길을 늘린다.
- API는 요청한 사람의 토큰으로 자원 하나, 동작 하나씩 묻는다. 묶어서 물으면 하나만 허락돼도 `true`다. 답을 받지 못하면 열어 주지 않는다.
- UMA의 티켓은 Keycloak이 API에 내주고, API가 앱에 넘기고, 앱이 다시 Keycloak에 낸다.
- 판단하는 앱이 하나면 앱의 데이터베이스로 확인한다. 여럿이면 자원이 적고 규칙이 드물게 바뀔 때는 Authorization Services, 많고 자주 바뀔 때는 전용 시스템을 고른다.
:::

::: details 확인 문제
1. 민지가 "작업자는 고치지는 못해도 모든 밭을 볼 수는 있게 해 달라"고 한다. 1절의 표대로 돌아가는 지금 상태에서 무엇을 더 만들어야 하는가? 준호의 3번 밭이나 민지의 밭에는 영향이 없는가?
2. 밭 여러 곳을 한꺼번에 고치는 화면을 만들었다. API는 고른 밭을 `permission`에 모두 적어 `response_mode=decision`으로 한 번 묻고, `true`면 모두 고친다. 농장주로 시험할 때는 잘 됐다. 무엇이 위험하고 어떻게 고치는가?
3. 새싹농장이 커져 밭이 수만 곳이 됐고 담당자가 날마다 바뀐다. 새싹농장 API뿐 아니라 통계 서버와 알림 서버도 "누가 이 밭을 볼 수 있는가"를 똑같이 판단해야 한다. 판단을 어디에 두고, Keycloak에는 무엇을 남기겠는가?

**답 가이드**
1. 역할이 `worker`인지 묻는 `Role` 정책을 만든다. 그리고 `Create scope-based permission`에서 `Apply to resource type`을 켜 `field`를 적고 스코프는 `view`만 고른다. 서버의 판단 규칙이 `Affirmative`라 다른 권한의 허락을 막지 않는다. 실습에서도 준호는 1번 밭을 볼 수 있게 됐고, 1번 밭을 고치는 것은 여전히 403이었다. `Unanimous`로 두었다면 작업자가 아닌 민지가 아무 밭도 볼 수 없게 됐을 것이다.
2. `decision`은 하나라도 허락되면 `true`다. 농장주는 모든 밭이 허락이라 시험에서 드러나지 않았다. 준호가 1번 밭과 3번 밭을 함께 고르면 1번 밭까지 고쳐진다. 밭마다 `#edit`를 붙여 따로 묻거나, `response_mode=permissions`로 받아 고른 밭이 모두 목록에 있고 `scopes`에 `edit`가 들어 있는지 확인한다.
3. 여러 서버가 같은 답을 내야 하므로 앱마다 따로 확인하는 방법은 맞지 않는다. 자원이 많고 날마다 바뀌므로 Authorization Services에 두면 권한이 밭의 수만큼 늘고 목록을 받는 일이 느려진다. 관계를 데이터로 저장하는 전용 시스템에 판단을 둔다. Keycloak에는 로그인과 토큰, 그리고 농장주나 작업자 같은 역할을 남긴다.
:::

## 다음 챕터

[12장](/study/keycloak/12-saml)에서는 다시 로그인으로 돌아와, OIDC를 모르고 SAML로만 로그인을 받는 앱을 Keycloak에 붙인다.
