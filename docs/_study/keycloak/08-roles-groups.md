---
title: "역할과 그룹"
description: "민지, 준호, 소라와 농장 두 곳의 이야기로 역할과 그룹을 나눠 쓰는 법을 익힌다. 토큰에는 필요한 역할만 싣고, 운영 담당에게는 사용자 조회만 맡겨 본다."
date: 2026-12-22
tags: [Keycloak, 역할, 그룹, 권한]
prev: /study/keycloak/07-users-credentials
next: /study/keycloak/09-client-scope-mapper
---

# 역할과 그룹

::: info 학습 목표
- 새 요구를 역할로 풀지 그룹으로 풀지 고르고, 그 까닭을 설명할 수 있다.
- 한 사람이 실제로 가진 역할이 저마다 어디에서 왔는지 찾아낼 수 있다.
- 토큰에 실린 역할과 `aud`가 왜 그렇게 나왔는지 설명하고, 앱에 필요한 역할만 싣도록 설정할 수 있다.
- 사용자 조회만 할 수 있는 관리자를 만들고, 무엇이 막히는지 확인할 수 있다.
:::

::: tip 시작하기 전에
[2장](/study/keycloak/02-quickstart)에서 만든 `saessak` Realm을 그대로 쓴다. 토큰의 값을 무엇이 넣는지는 [3장](/study/keycloak/03-core-concepts)에, 사용자를 만들고 고치는 법은 [7장](/study/keycloak/07-users-credentials)에 있다. 여기서 만든 그룹과 역할은 뒤의 장에서도 이어 쓰므로 지우지 않는다.
:::

민지에게는 농장이 두 곳 있다. 준호는 그 가운데 동쪽 농장에서 일하는 작업자다. 소라는 농장 사람이 아니라, 새싹농장을 만드는 회사에서 고객의 문의를 받는 운영 담당이다.

새싹농장 API에 "이 밭의 이름을 바꿔 달라"는 요청이 왔다고 하자. 누가 보냈는지는 토큰을 보면 안다. 들어줘도 되는지를 정하려면 두 가지를 더 알아야 한다. 이 사람은 무엇을 하는 사람인가, 그리고 어디에 속하는가. 준호는 동쪽 농장의 밭이라도 이름을 바꿀 수 없다. 작업자이기 때문이다. 민지는 농장주지만 옆 마을 농장의 밭은 바꿀 수 없다. 그 농장 사람이 아니기 때문이다.

한 가지 도구로 두 질문에 모두 답하려 하면 금세 막힌다. 하는 일만 적는다면 `east-owner`, `east-worker`, `west-owner`, `west-worker`처럼 농장마다 이름을 새로 지어야 한다. 농장이 백 곳이면 이름이 이백 개가 되고, 작업반장이라는 일이 하나 생기는 날 백 개가 더 는다. 속한 곳만 적는다면 동쪽 농장이라는 묶음에 민지와 준호가 나란히 들어 있는데, 둘 가운데 누가 밭을 고쳐도 되는지 알 길이 없다.

Keycloak은 두 질문에 도구를 하나씩 준다. 무엇을 하는 사람인지는 **역할**(Role)로, 어디에 속하는지는 **그룹**(Group)으로 적는다. 이렇게 나눠 두면 농장이 백 곳으로 늘어도 역할은 그대로고, 하는 일이 하나 늘어도 그룹은 그대로다.

## 1. 역할: 무엇을 하는 사람인가

실습 Realm에는 역할이 셋 준비돼 있다. 농장주 `farm-owner`, 작업자 `worker`, 운영 담당 `operator`다. 콘솔의 `Realm roles`에서 볼 수 있고, 민지와 준호와 소라에게 하나씩 붙어 있다. 농장주라는 말은 새싹농장 웹에서도 앱에서도 API에서도 뜻이 같으므로 어느 한 앱이 아니라 Realm에 둔다. 이런 역할을 **Realm 역할**이라고 한다.

그런데 새싹농장 API가 알고 싶은 것은 이보다 잘다. 밭 정보를 고쳐도 되는가, 작업 기록을 써도 되는가. API의 코드에 "농장주면 고칠 수 있다"라고 적어 두면, 작업반장도 밭을 고칠 수 있게 되는 날 API부터 고쳐야 한다. 그보다는 API가 자기가 허락하는 일마다 이름을 붙여 두고 그 이름만 묻는 편이 낫다.

| 새싹농장 API의 역할 | 허락하는 일 |
|---|---|
| `field-viewer` | 밭 정보 보기 |
| `field-editor` | 밭 정보 고치기 |
| `worklog-writer` | 작업 기록 쓰기 |
| `worklog-reviewer` | 작업 기록 확인하기 |
| `all-farms-viewer` | 모든 농장의 자료 보기 |

이 이름들은 새싹농장 API 안에서만 뜻이 있다. 그래서 Realm이 아니라 `farm-api` 클라이언트에 딸린 **클라이언트 역할**로 만든다. `Clients`에서 `farm-api`를 열고 `Roles` 탭의 `Create role`로 하나씩 더하면 된다. 이름은 클라이언트마다 따로 쓰므로, 나중에 다른 API에 같은 이름의 역할을 만들어도 부딪히지 않는다.

두 역할이 토큰의 어디에 실리는지 보려고 준호에게 `worklog-writer`를 붙이고 새싹농장 웹으로 로그인했다. 이 장에 나오는 새싹농장 웹의 토큰은 모두 다음 명령에서 사람만 바꿔 받은 것이다. 2장과 달리 스코프를 적지 않아야 역할이 하는 일만 보인다.

```bash
python3 login.py saessak farm-web junho --decode
```

받은 액세스 토큰에서 역할이 든 칸만 남기면 다음과 같다.

```json
{
  "realm_access": {
    "roles": ["worker", "default-roles-saessak", "offline_access", "uma_authorization"]
  },
  "resource_access": {
    "farm-api": {
      "roles": ["worklog-writer"]
    },
    "account": {
      "roles": ["manage-account", "manage-account-links", "view-profile"]
    }
  }
}
```

Realm 역할은 `realm_access`에 한데 모이고, 클라이언트 역할은 `resource_access` 아래에 클라이언트의 이름별로 나뉜다. 새싹농장 API는 `resource_access`에서 자기 이름인 `farm-api`만 찾아 읽으면 된다. 준 적 없는 역할도 여럿 보이는데, 어디서 왔는지는 3절에서 드러난다.

역할을 어느 쪽에 둘지는 그 이름을 누가 읽는지로 정한다. 여러 앱이 같은 뜻으로 읽으면 Realm 역할이고, 한 앱만 읽으면 클라이언트 역할이다. 앱이 하나뿐인 작은 서비스라면 Realm 역할만으로도 충분하다. Spring으로 만든 API는 이 두 칸을 저절로 읽지 않아서 옮겨 적는 코드가 조금 필요한데, [OAuth 스터디 20장](/study/oauth/20-spring-resource-server)에서 만든다.

## 2. 그룹: 어디에 속하는가

방금 준호에게 한 것처럼 역할을 사람에게 직접 붙이는 방법은 오래 버티지 못한다. 봄에 작업자 열 명이 새로 오면 열 번을 붙여야 하고, 가을에 떠날 때 열 번을 떼야 한다. 하나를 빠뜨리면 그만둔 사람이 겨우내 작업 기록을 쓸 수 있다.

그래서 사람과 역할 사이에 그룹을 둔다. 역할은 그룹에 붙여 두고, 사람은 그룹에 넣고 빼기만 한다. 새싹농장의 그룹은 이렇게 짰다. 테두리만 있는 이름표가 그 그룹에 붙인 역할이다.

![farms 그룹 아래 두 농장의 owners와 workers, staff 아래 support에 역할이 붙어 있고 민지, 준호, 소라가 들어 있는 모습](/images/study-keycloak/08-group-tree-light.png)
![farms 그룹 아래 두 농장의 owners와 workers, staff 아래 support에 역할이 붙어 있고 민지, 준호, 소라가 들어 있는 모습](/images/study-keycloak/08-group-tree-dark.png)

그룹은 폴더처럼 겹쳐 담을 수 있고, 위치는 `/farms/east-farm/workers`처럼 경로로 적는다. 준호는 동쪽 농장의 `workers`에 들어 있어서 `worker`를 받는다. 한 사람이 여러 그룹에 들어갈 수 있으므로 민지는 농장 두 곳의 `owners`에 모두 들어 있다. 소라는 농장이 아니라 회사 쪽 그룹에 있다.

콘솔에서는 `Groups`의 `Create group`으로 맨 위 그룹을 만든 다음, 그 그룹을 열어 `Child groups` 탭에서 아래 그룹을 더한다. 역할은 그룹의 `Role mapping` 탭에서 붙이고, 사람은 `Members` 탭의 `Add member`로 넣는다. 다 넣었으면 사람에게 직접 붙어 있던 역할은 `Users`에서 한 사람씩 열어 뗀다. 남겨 두면 그룹에서 빠진 뒤에도 그 역할이 남는다.

### 아래 그룹은 위 그룹의 역할을 물려받는다

밭 정보를 보는 일은 농장 사람이면 누구나 해도 된다. 그래서 `field-viewer`는 맨 위의 `/farms`에 붙였다. 준호로 다시 로그인하면 두 층 위에 붙인 이 역할이 토큰에 실려 있다. 물려받지 않게 하는 설정은 없으므로, 위쪽 그룹에는 그 아래의 모두에게 줘도 되는 역할만 붙인다.

### 그룹은 토큰에 저절로 실리지 않는다

역할과 달리 그룹의 이름은 토큰에 나오지 않는다. 준호의 토큰만 보고는 작업자라는 것은 알아도 동쪽 농장 사람이라는 것은 알 수 없다. API가 그것까지 알아야 하면 자기 데이터베이스에서 찾거나, [9장](/study/keycloak/09-client-scope-mapper)에서 배울 매퍼로 그룹의 경로를 토큰에 싣는다.

### 새로 온 사람이 들어갈 그룹

가입하는 사람마다 그룹에 넣어 주기 번거로우면 `Realm settings`의 `User registration` 탭에 있는 `Default groups`에 그룹을 더해 둔다. 그 뒤로 만들어지는 사용자는 스스로 가입했든 관리자가 만들었든 그 그룹에 들어간다. 이미 있던 사람은 그대로다.

## 3. 역할을 묶은 역할

여기까지 따라오면 빈틈이 하나 보인다. 그룹에는 `worker`를 붙였는데, 새싹농장 API가 묻는 것은 `worklog-writer`다. 작업자가 작업 기록을 쓸 수 있는 사람이라는 사실은 아직 어디에도 적혀 있지 않다. 그룹마다 `worklog-writer`를 함께 붙여도 되지만, 작업자가 할 수 있는 일이 하나 늘 때마다 농장의 수만큼 그룹을 고쳐야 한다.

역할 안에 다른 역할을 넣을 수 있으면 한 번만 적으면 된다. 이렇게 다른 역할을 품은 역할을 **합성 역할**(Composite Role)이라고 한다. `Realm roles`에서 `worker`를 열고 `Associated roles` 탭의 `Assign role`로 `worklog-writer`를 넣는다. 그러면 이름 옆에 `Composite`라는 표시가 붙는다. 농장주와 운영 담당도 같은 방법으로 묶었다.

| 합성 역할 | 품은 역할 |
|---|---|
| `farm-owner` | `field-editor`, `worklog-writer` |
| `worker` | `worklog-writer` |
| `operator` | `all-farms-viewer` |

이제 사람이 하는 일과 API가 허락하는 일은 이 표에서만 이어진다. 작업자에게 작업 기록 확인까지 맡기기로 하면 `worker`에 역할 하나를 더 넣고 끝이다. 그룹도 사람도 API의 코드도 고치지 않는다.

### 모두가 이미 가진 합성 역할

1절의 토큰에 준 적 없는 역할이 섞여 있던 까닭도 합성 역할에 있다. Keycloak은 Realm을 만들 때 `default-roles-saessak`이라는 합성 역할을 함께 만들고, 사용자가 생길 때마다 저절로 붙인다. 안에는 계정 콘솔에서 자기 정보를 보고 고치는 데 쓰는 `account` 클라이언트의 역할이 있다. 함께 든 `offline_access`는 로그아웃해도 남는 리프레시 토큰을 받을 자격이다([10장](/study/keycloak/10-sessions-tokens) 4절). `uma_authorization`은 26.8에서는 하는 일이 없다. 빼고 시험해도 [11장](/study/keycloak/11-authorization-services)의 권한 기능이 모두 그대로 돌았다.

::: warning 기본 역할을 고치면 지금 있는 사람도 바뀐다
이 묶음에 무엇을 넣을지는 `Realm settings`의 `User registration` 탭에 있는 `Default roles`에서 정한다. 같은 탭의 `Default groups`와 나란히 있지만 영향을 받는 사람이 다르다. 기본 그룹은 앞으로 만들어질 사람에게만 걸린다. 기본 역할에 하나를 더했더니 이미 있던 준호와 소라에게도 바로 나타났다. 사람마다 붙어 있는 것은 묶음 하나이고, 방금 그 묶음의 속을 고쳤기 때문이다. 운영 중에 손대면 모두의 권한이 한꺼번에 바뀐다.
:::

## 4. 이 사람이 실제로 가진 역할

농장주가 이번 달만 준호에게 작업 기록 확인을 맡겼다. 다른 작업자와는 상관없는 일이라 그룹을 건드리지 않고 준호에게 직접 `worklog-reviewer`를 붙였다. 이제 준호의 역할은 네 갈래에서 온다.

![직접 준 역할, 그룹의 역할, 위 그룹의 역할, 기본 역할이 합성 역할까지 펼쳐져 준호의 역할 목록으로 모이는 모습](/images/study-keycloak/08-effective-roles-light.png)
![직접 준 역할, 그룹의 역할, 위 그룹의 역할, 기본 역할이 합성 역할까지 펼쳐져 준호의 역할 목록으로 모이는 모습](/images/study-keycloak/08-effective-roles-dark.png)

준호에게 직접 붙인 것, 들어 있는 그룹에 붙은 것, 그 위의 그룹에 붙은 것, 그리고 모든 사용자가 받는 기본 역할이다. 이 가운데 합성 역할은 자기 자신과 속에 든 것이 함께 들어온다. 이렇게 남김없이 펼쳐 모은 것이 준호가 실제로 가진 역할이고, Keycloak이 토큰을 만들 때 보는 것도 이 목록이다.

콘솔에서는 `Users`에서 준호를 열고 `Role mapping` 탭을 본다. 처음에는 직접 붙은 것만 보인다. `Hide inherited roles`의 체크를 풀어야 나머지까지 펼쳐진다.

![Hide inherited roles의 체크를 풀어 준호의 역할 열 개가 Inherited 값과 함께 모두 보이는 Role mapping 탭](/images/study-keycloak/08-role-mapping-light.png)
![Hide inherited roles의 체크를 풀어 준호의 역할 열 개가 Inherited 값과 함께 모두 보이는 Role mapping 탭](/images/study-keycloak/08-role-mapping-dark.png)

`Inherited`가 `False`인 둘은 준호에게 직접 붙은 것이고, `True`는 어디선가 딸려 온 것이다. 딸려 온 역할은 여기서 뗄 수 없고, 어디서 왔는지도 이 화면에는 적혀 있지 않다. 떼고 싶다면 거슬러 올라가야 한다. 사용자의 `Groups` 탭에서 어느 그룹에 들어 있는지 보고, 그 그룹과 위 그룹의 `Role mapping`을 열고, 거기 붙은 역할의 `Associated roles`까지 확인한다. 합성 역할 안에 또 합성 역할을 넣을 수도 있지만, 겹칠수록 이 길이 길어지니 한 겹에서 멈춘다.

같은 목록은 Admin API로도 얻을 수 있다. 주소 끝에 `composite`를 붙이면 펼친 목록이, 붙이지 않으면 직접 붙은 것만 온다. 준호로 불러 본 결과다. 주소는 `/admin/realms/saessak/users/{준호의 ID}` 뒤만 적었다.

| 부른 주소 | 돌아온 역할 |
|---|---|
| `/role-mappings/realm` | `default-roles-saessak` |
| `/role-mappings/realm/composite` | 위의 하나에 `worker` 등을 더해 모두 넷 |
| `/role-mappings/clients/{ID}` | `worklog-reviewer` |
| `/role-mappings/clients/{ID}/composite` | 위의 하나에 `worklog-writer` 등을 더해 모두 셋 |

뒤의 두 줄에 든 `{ID}`는 `farm-api`의 내부 ID다. 명령으로는 `kc get-roles -r saessak --uusername junho --effective`가 같은 일을 하고, 여기에 `--cclientid farm-api`를 더하면 그 클라이언트의 역할을 보여 준다.

::: details 1절부터 4절까지를 명령으로 하기
`kc`는 [6장](/study/keycloak/06-service-account)에서 만든 것과 같은 줄임 명령이다. 클라이언트와 그룹은 이름이 아니라 내부 ID로 가리켜야 하는 자리가 있어서, 그때마다 ID를 먼저 찾는다.

```bash
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }
kc config credentials --server http://localhost:8080 --realm master \
  --user admin --password admin

# 1절: 새싹농장 API의 역할
API=$(kc get clients -r saessak -q clientId=farm-api --fields id --format csv --noquotes)
role() { kc create clients/$API/roles -r saessak -s name="$1" -s description="$2"; }
role field-viewer "밭 정보 보기"
role field-editor "밭 정보 고치기"
role worklog-writer "작업 기록 쓰기"
role worklog-reviewer "작업 기록 확인"
role all-farms-viewer "모든 농장의 자료 보기"

# 2절: 그룹을 만들고 역할을 붙인다. -i는 새로 만든 것의 ID만 돌려준다
# add-roles의 --gpath는 맨 위의 그룹만 찾는다. 아래 그룹은 ID를 얻어 --gid로 넘긴다
group_id() { kc get group-by-path$1 -r saessak --fields id --format csv --noquotes; }
FARMS=$(kc create groups -r saessak -s name=farms -i)
for farm in east-farm west-farm; do
  FARM=$(kc create groups/$FARMS/children -r saessak -s name=$farm -i)
  kc create groups/$FARM/children -r saessak -s name=owners
  kc create groups/$FARM/children -r saessak -s name=workers
  kc add-roles -r saessak --gid $(group_id /farms/$farm/owners) --rolename farm-owner
  kc add-roles -r saessak --gid $(group_id /farms/$farm/workers) --rolename worker
done
STAFF=$(kc create groups -r saessak -s name=staff -i)
kc create groups/$STAFF/children -r saessak -s name=support
kc add-roles -r saessak --gid $(group_id /staff/support) --rolename operator
kc add-roles -r saessak --gpath /farms --cclientid farm-api --rolename field-viewer

# 사람을 그룹에 넣고, 직접 붙어 있던 역할은 뗀다
join() {
  U=$(kc get users -r saessak -q username=$1 -q exact=true --fields id --format csv --noquotes)
  kc update users/$U/groups/$(group_id $2) -r saessak -n -b '{}'
}
join minji /farms/east-farm/owners
join minji /farms/west-farm/owners
join junho /farms/east-farm/workers
join sora /staff/support
kc remove-roles -r saessak --uusername minji --rolename farm-owner
kc remove-roles -r saessak --uusername junho --rolename worker
kc remove-roles -r saessak --uusername sora --rolename operator

# 3절: 합성 역할
kc add-roles -r saessak --rname farm-owner --cclientid farm-api \
  --rolename field-editor --rolename worklog-writer
kc add-roles -r saessak --rname worker --cclientid farm-api --rolename worklog-writer
kc add-roles -r saessak --rname operator --cclientid farm-api --rolename all-farms-viewer

# 4절: 준호에게만 직접 맡긴 일
kc add-roles -r saessak --uusername junho --cclientid farm-api --rolename worklog-reviewer
```
:::

## 5. 토큰에는 필요한 역할만

소라가 고객이 보는 화면을 확인하려고 새싹농장 웹에 로그인했다. 이때 새싹농장 웹이 받은 액세스 토큰에는 다음과 같은 칸이 들어 있었다.

```json
{
  "aud": ["farm-api", "account"],
  "azp": "farm-web",
  "realm_access": {
    "roles": ["operator", "default-roles-saessak", "offline_access", "uma_authorization"]
  },
  "resource_access": {
    "farm-api": { "roles": ["all-farms-viewer"] },
    "account": { "roles": ["manage-account", "manage-account-links", "view-profile"] }
  }
}
```

새싹농장 웹은 농장주와 작업자가 쓰는 앱이라 운영 담당의 기능이 하나도 없다. 그런데 토큰에는 모든 농장의 자료를 볼 수 있는 `all-farms-viewer`가 실려 있다. 이 앱의 로그 한 줄에서 토큰이 새면, 주운 사람은 새싹농장 API에서 모든 농장의 자료를 꺼낼 수 있다. 쓸 일도 없는 열쇠를 들고 다니다 함께 잃어버리는 셈이다.

### 실리는 것은 겹치는 만큼

토큰에 실을 역할을 고를 때 Keycloak은 목록 두 개를 본다. 하나는 4절에서 펼쳐 본, 그 사람이 실제로 가진 역할이다. 다른 하나는 이 앱의 토큰에 실어도 되는 역할이다. 토큰에는 [두 목록에 모두 있는 것만](https://www.keycloak.org/docs/latest/server_admin/index.html#_oidc_token_role_mappings) 실린다.

![준호가 가진 역할과 새싹농장 웹에 허락한 역할이 겹치는 worker, worklog-writer, field-viewer만 토큰에 실리는 모습](/images/study-keycloak/08-role-overlap-light.png)
![준호가 가진 역할과 새싹농장 웹에 허락한 역할이 겹치는 worker, worklog-writer, field-viewer만 토큰에 실리는 모습](/images/study-keycloak/08-role-overlap-dark.png)

왼쪽의 `worklog-reviewer`는 준호에게 있지만 새싹농장 웹에 허락하지 않아서 빠진다. 오른쪽의 `farm-owner`는 새싹농장 웹에 허락했지만 준호에게 없어서 빠진다. 준호가 로그인하든 민지가 로그인하든 앱에 허락한 목록은 그대로이고, 사람에 따라 겹치는 부분만 달라진다.

그런데 앞에서 본 소라의 토큰은 걸러진 흔적이 없다. 둘째 목록을 통째로 열어 두는 스위치가 켜져 있기 때문이다. 이 스위치가 `Full scope allowed`다. 켜져 있으면 둘째 목록이 "모든 역할"이 되어, 가진 역할이 모두 실린다. 26.8의 콘솔에서 새로 만든 클라이언트도 이 스위치가 켜져 있다.

콘솔에는 비슷한 말이 셋 나와서 헷갈리기 쉬우니 여기서 줄을 세워 둔다. 누가 어떤 역할을 갖는지 정하는 일이 역할 매핑(role mapping)이고, 4절까지 한 일이 모두 이것이다. 그 가운데 어느 역할까지 이 앱의 토큰에 실어도 되는지 정하는 일이 역할 스코프 매핑(role scope mapping)이다. 그렇게 추린 역할을 토큰의 `realm_access`와 `resource_access`에 적어 넣는 것은 3장에서 본 매퍼다.

### 스위치를 끄고 역할을 고른다

`Clients`에서 `farm-web`을 열고 `Client scopes` 탭으로 간다. 목록 맨 위에 있는 `farm-web-dedicated`가 이 앱만의 설정을 담는 자리다. 이것을 눌러 `Scope` 탭을 열고 `Full scope allowed`를 끄면, 그 아래에 역할을 고르는 표가 나타난다. 농장주와 작업자가 쓰는 앱이므로 `farm-owner`와 `worker`를 더하고, 농장 사람 모두가 가진 `farm-api`의 `field-viewer`도 더한다.

![farm-web-dedicated의 Scope 탭에서 Full scope allowed를 끄고 역할 셋을 더한 모습](/images/study-keycloak/08-dedicated-scope-light.png)
![farm-web-dedicated의 Scope 탭에서 Full scope allowed를 끄고 역할 셋을 더한 모습](/images/study-keycloak/08-dedicated-scope-dark.png)

합성 역할을 더하면 속에 든 역할까지 함께 허락된다. `field-editor`와 `worklog-writer`를 따로 더하지 않은 까닭이다.

이제 준호로 다시 로그인해 앞뒤의 토큰을 견줘 보자. 끄기 전에는 이랬다.

```json
{
  "aud": ["farm-api", "account"],
  "azp": "farm-web",
  "realm_access": {
    "roles": ["worker", "default-roles-saessak", "offline_access", "uma_authorization"]
  },
  "resource_access": {
    "farm-api": { "roles": ["worklog-writer", "worklog-reviewer", "field-viewer"] },
    "account": { "roles": ["manage-account", "manage-account-links", "view-profile"] }
  }
}
```

끄고 역할 셋을 더한 뒤에는 이렇게 바뀌었다.

```json
{
  "aud": "farm-api",
  "azp": "farm-web",
  "realm_access": {
    "roles": ["worker"]
  },
  "resource_access": {
    "farm-api": { "roles": ["worklog-writer", "field-viewer"] }
  }
}
```

이 앱과 상관없는 역할이 모두 빠졌고, 1,500자쯤이던 토큰이 1,300자쯤으로 줄었다. 같은 앱에 소라가 로그인하면 `realm_access`도 `resource_access`도 아예 나오지 않는다. 소라가 가진 역할 가운데 이 앱에 허락한 것이 하나도 없어서다. 운영 담당이 쓰는 화면을 따로 만들게 되면 그 앱의 클라이언트에만 `operator`를 더하면 된다.

### `aud`도 함께 바뀐다

달라진 칸이 하나 더 있다. 토큰을 받을 API를 적는 `aud`에서 `account`가 사라졌다. 스위치를 끄기만 하고 역할을 아직 더하지 않았을 때는 `aud` 칸이 통째로 없었다.

3장에서 `aud`에 `farm-api`를 넣은 것은 `fields.read` 스코프의 audience 매퍼였다. 이 장의 로그인에는 그 스코프를 적지 않았으니, 여기서 이 칸을 채운 것은 다른 매퍼다. `roles` 스코프에 든 `audience resolve`인데, 토큰에 어느 클라이언트의 역할이 실리면 그 클라이언트의 이름을 `aud`에 적는다. 그래서 역할이 빠지면 이름도 따라 빠진다. [5장](/study/keycloak/05-clients)에서는 새싹농장 웹의 토큰으로 민지의 계정 정보까지 꺼낼 수 있었다. `account`가 빠진 새 토큰으로 같은 요청을 보내자 401이 왔다. 이 토큰이 새더라도 열리는 문이 하나 줄어든 것이다.

잘 쓰던 문까지 닫힐 수도 있다. 스위치를 끈 뒤에 잘 되던 API가 401을 돌려주기 시작했다면, `aud`에서 그 API의 이름이 사라지지 않았는지부터 본다. 역할에 기대지 않고 `aud`를 직접 정하는 법은 9장에서 다룬다.

값이 하나만 남자 배열이던 `aud`가 문자열로 바뀐 것도 눈여겨볼 만하다. [JWT 규격](https://www.rfc-editor.org/rfc/rfc7519.html#section-4.1.3)이 두 모양을 모두 허락하므로, `aud`를 직접 읽는 코드가 있다면 둘 다 받을 수 있어야 한다.

### 없어질 스위치

`Full scope allowed`는 26.8에서 [폐기가 예고됐다](https://www.keycloak.org/docs/latest/upgrading/index.html#full-scope-allowed-switch-on-clients-is-deprecated). 켜 둔 클라이언트가 토큰을 받을 때마다 서버 로그에 경고가 남는다.

```text
WARN … Client 'farm-web' in the realm 'saessak' has 'Full scope allowed' switch enabled.
This client switch is deprecated and will be removed in the future. …
```

2027년 3월로 예정된 [27에서는 스위치가 없어지고](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes) 역할을 직접 고르는 길만 남는다. 그러니 새 클라이언트는 만들자마자 끄고 시작한다. 새 클라이언트마다 저절로 꺼지게 하고 싶으면 [5장](/study/keycloak/05-clients)의 클라이언트 정책에 [`full-scope-disabled`](https://www.keycloak.org/docs/latest/server_admin/index.html#_full_scope_disabled_policy)를 건다. 다만 이 정책은 있던 앱에도 걸린다. 스위치가 켜진 앱의 설명 한 줄만 고쳐 저장해도 스위치가 꺼졌으니, 있던 앱을 모두 옮긴 다음에 건다.

이미 사람들이 쓰고 있는 앱이라면 순서를 뒤집어, 역할을 먼저 더하고 스위치를 맨 나중에 끈다. 스위치부터 끄면 역할을 다 더할 때까지 나가는 토큰에는 역할도, 역할에서 나온 `aud`도 없어서 API가 멀쩡한 요청을 거절한다. 콘솔은 스위치를 꺼야 역할을 고르는 표를 보여 주므로 이때는 아래의 명령을 쓴다. 켜 둔 채로 역할을 더해도 서버는 받아 준다. 옮길 앱을 찾는 법은 [30장](/study/keycloak/30-upgrade)에 있다.

::: warning 내장 클라이언트의 스위치는 그대로 둔다
`security-admin-console`과 `admin-cli`에도 이 스위치가 켜져 있다. 공식 문서는 이 둘을 끄면 관리 콘솔에 로그인하지 못하게 될 수 있다고 경고한다. 이 둘은 로그에 경고도 남지 않으니, Keycloak이 새 판에서 옮겨 줄 때까지 건드리지 않는다. 클라이언트 정책을 모든 클라이언트에 걸 때도 이 둘은 빠지게 조건을 짠다.
:::

::: details 같은 일을 명령으로 하기
4절 끝에서 만든 `kc`와 `API`를 이어서 쓴다. 허락할 역할은 이름이 아니라 조회한 결과를 통째로 넘긴다. 이미 쓰고 있는 앱이라면 `fullScopeAllowed=false`가 든 줄을 맨 나중에 돌린다.

```bash
WEB=$(kc get clients -r saessak -q clientId=farm-web --fields id --format csv --noquotes)
kc update clients/$WEB -r saessak -s fullScopeAllowed=false

kc create clients/$WEB/scope-mappings/realm -r saessak \
  -b "[$(kc get roles/farm-owner -r saessak), $(kc get roles/worker -r saessak)]"
kc create clients/$WEB/scope-mappings/clients/$API -r saessak \
  -b "[$(kc get clients/$API/roles/field-viewer -r saessak)]"
```
:::

## 6. 관리자 권한 나누기

"로그인이 안 돼요"라는 전화가 왔다. 소라는 그 사람의 계정이 켜져 있는지, 이메일을 확인했는지 봐야 한다. [4장](/study/keycloak/04-realm-organizations)에서 `saessak`의 `sora`에게 `realm-admin`을 붙여 두었으니 볼 수는 있다. 하지만 전화를 받으며 날마다 쓰는 계정으로 앱의 등록과 로그인 규칙까지 바꿀 수 있다면 지나치다. 설정을 바꿀 때는 `master`의 관리자 계정을 쓰면 된다. 그래서 `sora`에게서 `realm-admin`을 떼고 사용자를 보는 일만 다시 맡기려고 한다.

간단한 길은 6장에서 배치에게 준 `realm-management`의 `view-users` 역할을 소라의 그룹에도 붙이는 것이다. Realm의 모든 사용자를 볼 수 있게 되므로, 이것으로 충분하면 여기서 멈춰도 된다. 다만 이름이 비슷한 `manage-users`는 주지 않는다. 이 역할로는 모든 사용자의 비밀번호를 바꿀 수 있고, 실습에서는 Realm 관리자의 비밀번호까지 바뀌었다. 전화를 받는 사람에게 관리자가 되는 길을 열어 주는 셈이다.

어떤 사용자를 상대로 무엇까지 할 수 있는지를 더 잘게 정하고 싶으면 **세분화된 관리자 권한**([Fine-grained admin permissions](https://www.keycloak.org/docs/latest/server_admin/index.html#fine_grained_permissions))을 쓴다. 26.2부터 정식으로 지원한다. 이 길로 소라에게 "모든 사용자를 보기만"을 허락해 보자.

1. `Users`에서 `sora`를 열고, `Role mapping` 탭에 `realm-admin`이 있으면 골라서 `Unassign`으로 뗀다. 4장 끝에서 Realm을 다시 만들었다면 이미 없다.
2. `Realm settings`의 `General` 탭에서 `Admin Permissions`를 켜고 저장한다. 왼쪽 메뉴에 `Permissions`가 생긴다.
3. `/staff/support` 그룹의 `Role mapping`에 `realm-management`의 `query-users` 역할을 붙인다. 콘솔에 들어와 `Users` 메뉴를 여는 데 필요한 입장권이다. 이것만으로는 목록이 비어 있다.
4. `Permissions`에서 `Create permission`을 누르고 `Users`를 고른다. `Authorization scopes`는 `view`, `Enforce access to`는 `All Users`로 둔다.
5. 같은 화면에서 `Create new policy`를 누르고, 종류를 `Role`로 골라 `operator`를 넣은 다음 저장한다.

4번이 "무엇을 해도 되는가"라면 5번은 "누구에게 허락하는가"다. 앞의 것을 권한(permission), 뒤의 것을 정책(policy)이라고 부른다. 둘을 이어 읽으면 "운영 담당이면 모든 사용자를 볼 수 있다"가 된다. 같은 짜임새를 11장에서 밭의 권한을 정할 때 다시 만난다.

### 되는 일과 막히는 일

소라는 `http://localhost:8180/admin/saessak/console/`로 들어간다. `master`가 아니라 자기 Realm의 콘솔이다.

![소라로 들어간 관리 콘솔의 왼쪽 메뉴에 Users만 있고 사용자 세 명의 목록이 보이는 화면](/images/study-keycloak/08-sora-users-light.png)
![소라로 들어간 관리 콘솔의 왼쪽 메뉴에 Users만 있고 사용자 세 명의 목록이 보이는 화면](/images/study-keycloak/08-sora-users-dark.png)

메뉴에는 `Users` 하나만 있고 사용자 목록이 보인다. 준호를 누르면 계정이 켜져 있고 이메일도 확인됐다는 것을 알 수 있다. 전화에 답하기에는 이만하면 된다. 그런데 `Add user` 단추도, 준호의 화면에 있는 `Save` 단추도 눌리게 생겼다. 정말 고칠 수 있는 것일까? `Save`를 눌러 보았다.

![소라가 준호의 화면에서 Save를 누르자 HTTP 403 Forbidden이라는 오류가 뜬 모습](/images/study-keycloak/08-sora-denied-light.png)
![소라가 준호의 화면에서 Save를 누르자 HTTP 403 Forbidden이라는 오류가 뜬 모습](/images/study-keycloak/08-sora-denied-dark.png)

403으로 거절됐다. 문구는 `Could not create user`라고 나오지만 거절된 것은 고치는 요청이다. 콘솔이 못 쓰는 단추를 늘 숨겨 주는 것은 아니다. 막는 일은 콘솔이 아니라 그 뒤의 Admin API가 하므로, 콘솔을 거치지 않고 요청을 직접 보내도 결과는 같다. 소라의 토큰으로 불러 본 결과다.

| 소라가 하려는 일 | 응답 |
|---|---:|
| 사용자 목록과 상세 보기 | 200 |
| 사용자 만들기, 고치기, 지우기 | 403 |
| 비밀번호 바꾸기, 로그아웃시키기 | 403 |
| 클라이언트, 그룹, 역할의 목록 보기 | 403 |

### 넓히거나 좁힐 때

허락하는 일은 저마다 따로다. `manage`를 준다고 `view`가 따라오지 않아서, `manage`만 받은 사람에게는 목록이 비어 보인다. 문의를 받는 사람에게 비밀번호 재설정까지 맡기려면 `view`에 `reset-password`를 더한다. 로그아웃시키거나 계정을 끄는 일까지 맡기려면 `manage`가 있어야 한다.

반대로 회사 직원의 계정은 보이지 않게 하고 싶을 수 있다. 이때는 거절하는 권한을 하나 더 만든다. `Create permission`에서 이번에는 `Groups`를 고르고, `Authorization scopes`는 `view-members`, `Enforce access to`는 `Specific Groups`로 두어 `/staff`를 고른다. 정책은 앞에서처럼 `operator`를 넣은 `Role`로 새로 만들되 `Logic`을 `Negative`로 둔다. 판정을 뒤집는 값이라, 운영 담당이면 거절이 된다. 하나라도 거절이면 거절이므로, 실습에서는 소라 자신이 목록에서 사라지고 민지와 준호만 남았다.

이렇게 공들여 좁힌 것이 한 번에 풀리는 경우가 있다. `realm-management`의 역할 가운데 `view-users`나 `manage-users`처럼 일을 통째로 허락하는 것을 가진 사람에게는 이 검사를 하지 않는다. 소라에게 `view-users`를 함께 주자 거절해 둔 직원까지 모두 다시 보였다. 그러니 두 방법을 한 사람에게 섞어 쓰지 않는다. 3번에서 붙인 `query-users`는 화면을 열어 줄 뿐이라 괜찮다.

::: details 같은 일을 명령으로 하기
권한과 정책은 2번에서 저절로 생기는 `admin-permissions` 클라이언트에 담긴다.

```bash
# 4장에서 붙인 역할을 뗀다. 이미 없으면 아무 일도 일어나지 않는다
kc remove-roles -r saessak --uusername sora --cclientid realm-management --rolename realm-admin

kc update realms/saessak -s adminPermissionsEnabled=true
kc add-roles -r saessak --gid $(group_id /staff/support) \
  --cclientid realm-management --rolename query-users

PERM=$(kc get clients -r saessak -q clientId=admin-permissions --fields id --format csv --noquotes)
OP=$(kc get roles/operator -r saessak --fields id --format csv --noquotes)
kc create clients/$PERM/authz/resource-server/policy/role -r saessak \
  -b "{\"name\": \"운영 담당인가\", \"roles\": [{\"id\": \"$OP\"}]}"
kc create clients/$PERM/authz/resource-server/permission/scope -r saessak \
  -b '{"name": "모든 사용자 보기", "resourceType": "Users", "scopes": ["view"], "policies": ["운영 담당인가"]}'
```
:::

## 7. 새싹농장의 설계

지금까지 만든 것을 한자리에 모으면 다음과 같다.

| 그룹 | 붙인 역할 | 딸려 오는 API의 역할 |
|---|---|---|
| `/farms` | `field-viewer` | 없음 |
| 농장마다 `owners` | `farm-owner` | `field-editor`, `worklog-writer` |
| 농장마다 `workers` | `worker` | `worklog-writer` |
| `/staff/support` | `operator` | `all-farms-viewer` |

농장이 새로 가입하면 그룹 셋을 만들고 역할 둘을 붙인다. 역할은 하나도 늘지 않는다. 이 설계를 지탱하는 규칙은 셋이다. 역할은 그룹에 붙인다. 사람은 그룹에 넣는다. 밭 하나하나에 대한 권한은 역할로 만들지 않는다.

마지막 규칙은 조용히 깨진다. "준호는 3번 밭만 고칠 수 있게 해 주세요"라는 부탁을 받고 `field-3-editor`라는 역할을 만드는 식이다. 하나뿐일 때는 편하다. 밭이 천 개가 되면 역할도 천 개가 되고, 토큰은 그 사람이 맡은 밭의 수만큼 길어진다. 다음 가운데 하나라도 보이면 역할로 풀 일이 아니라는 신호다.

- 역할 이름에 장소나 번호가 들어간다. `east-worker`, `field-3-editor`가 그렇다.
- 농장이나 밭이 늘 때 역할도 따라 는다.
- 한 사람이 농장마다 다른 일을 한다. 민지가 서쪽 농장에서는 작업자로만 일한다면, 토큰에는 `farm-owner`와 `worker`가 함께 실리고 어느 농장의 농장주인지는 드러나지 않는다.

이런 요구는 "무엇을 하는 사람인가"가 아니라 "이 밭과 어떤 사이인가"를 묻고 있다. 흔한 답은 새싹농장 API가 자기 데이터베이스에서 밭의 주인과 담당자를 확인하는 것이다. 이 판단을 Keycloak에 맡기는 기능은 [11장](/study/keycloak/11-authorization-services)에서 다룬다. 사람과 자원의 관계를 기록해 두고 묻는 전용 시스템도 있는데, [Zanzibar](/study/zanzibar/)와 [SpiceDB](/study/spicedb/) 스터디가 이 이야기를 맡는다.

::: tip 핵심 정리
- 역할은 무엇을 하는 사람인지, 그룹은 어디에 속하는지를 적는다. 역할은 그룹에 붙이고 사람은 그룹에 넣는다.
- 여러 앱이 함께 읽는 이름은 Realm 역할, 한 앱만 읽는 이름은 클라이언트 역할로 둔다. 둘은 합성 역할로 잇는다.
- 실제로 가진 역할은 직접 준 것, 그룹과 위 그룹에서 온 것, 기본 역할을 모두 펼친 것이다. 콘솔에서는 `Hide inherited roles`의 체크를 풀고 본다.
- 토큰에는 사용자가 가진 역할과 앱에 허락한 역할이 겹치는 만큼만 실린다. `Full scope allowed`를 끄고 앱의 전용 스코프에 필요한 역할만 더한다.
- 클라이언트 역할이 토큰에서 빠지면 `aud`에서도 그 클라이언트의 이름이 빠진다.
- 관리 권한은 `realm-management`의 역할이나 세분화된 관리자 권한 가운데 하나로, 필요한 만큼만 나눈다.
:::

::: details 확인 문제
1. 준호가 그만두었다. `Role mapping` 탭에서 `worker`를 떼려 했더니 고를 수 없게 되어 있다. 까닭은 무엇이고, 어디를 고쳐야 하는가?
2. 휴대폰에서 쓰는 새싹농장 앱(`farm-app`)의 `Full scope allowed`를 껐더니 새싹농장 API가 401을 돌려주기 시작했다. 토큰에서 무엇이 사라졌고, 어떻게 되살리는가?
3. 민지가 "서쪽 농장의 5번 밭은 옆 농장 주인도 볼 수 있게 해 달라"고 부탁한다. 역할이나 그룹으로 풀겠는가?

**답 가이드**
1. `Inherited`가 `True`인 역할, 곧 그룹에서 딸려 온 역할이라서다. 준호를 `/farms/east-farm/workers`에서 뺀다. 그러면 위 그룹에서 온 `field-viewer`도 함께 사라진다. 직접 붙인 `worklog-reviewer`는 그대로 남으므로 따로 뗀다.
2. 역할과 함께 `aud`의 `farm-api`가 사라졌다. `farm-app-dedicated`의 `Scope` 탭에 앱이 쓸 역할(`farm-owner`, `worker`, `field-viewer`)을 더하면, 그 역할이 있는 사람의 토큰에 `farm-api`가 돌아온다. 역할과 상관없이 늘 넣는 법은 9장에 있다.
3. 풀지 않는다. 밭 하나와 사람 하나의 관계라서 역할로 만들면 `field-5-viewer` 같은 이름이 밭의 수만큼 늘고, 옆 농장 주인을 서쪽 농장의 그룹에 넣으면 다른 밭까지 보인다. 새싹농장 API의 데이터베이스에 "누가 어느 밭을 볼 수 있는지"를 적거나, 11장의 기능 또는 전용 시스템에 맡긴다.
:::

## 다음 챕터

[9장](/study/keycloak/09-client-scope-mapper)에서는 토큰에 담을 값을 정한다. 이 장에서 앱 하나에 더한 역할을 여러 앱이 나눠 쓰는 법도 거기서 이어진다.
