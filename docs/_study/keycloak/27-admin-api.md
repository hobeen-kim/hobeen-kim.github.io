---
title: "Admin API와 자동화"
description: "콘솔에서 손으로 하던 일을 Admin API 스크립트와 Terraform 코드로 옮기고, 누가 콘솔에서 몰래 바꾼 설정까지 찾아낸다."
date: 2026-12-22
tags: [Keycloak, Admin API, Terraform, 자동화]
prev: /study/keycloak/26-database-performance
next: /study/keycloak/28-backup-restore
---

# Admin API와 자동화

::: info 학습 목표
- 관리 콘솔에서 하던 일을 Admin API 요청으로 옮길 수 있다.
- 사용자를 한꺼번에 등록하고, 목록을 빠짐없이 읽어 오는 스크립트를 쓸 수 있다.
- 자동화가 실패했을 때 응답 코드를 보고 원인을 가려낼 수 있다.
- 이미 있는 클라이언트를 Terraform 코드로 들여오고, 콘솔에서 손으로 바꾼 것을 찾아낼 수 있다.
- 코드와 서버를 견줘도 드러나지 않는 변경이 무엇인지 설명할 수 있다.
:::

::: tip 시작하기 전에
프로그램에게 줄 계정은 [6장](/study/keycloak/06-service-account)의 서비스 계정을 다시 쓴다. 작업자를 넣을 그룹은 [8장](/study/keycloak/08-roles-groups)에서 만들었다. 그 뒤로 Realm을 다시 만들었다면 8장 4절 끝의 명령부터 돌린다.
:::

봄이 되면 농장마다 작업자가 한꺼번에 들어온다. 어느 월요일 아침, 소라에게 150명의 명단이 왔다. 콘솔에서 한 명을 등록하려면 화면을 서너 번 오가야 하니 하루가 다 간다. 오후에는 운영 서버의 `farm-web` 설정이 개발 서버와 다르다는 연락까지 왔다. 누가 언제 바꿨는지는 아무도 모른다.

두 일의 뿌리는 같다. 사람이 콘솔에서 손으로 했기 때문에 많이 할 수 없었고, 무엇을 했는지도 남지 않았다. 이 일을 프로그램과 코드에 넘기려면, 콘솔이 뒤에서 무엇을 하는지부터 봐야 한다.

## 1. 콘솔에서 누르는 것은 모두 API다

관리 콘솔은 브라우저에서 도는 앱이다. Keycloak의 DB를 직접 고칠 수 없으니, 단추를 누를 때마다 서버에 요청을 보낸다. 무엇을 보내는지는 눈으로 볼 수 있다. 브라우저의 개발자 도구(F12)에서 `Network` 탭을 열어 두고, `Users`의 `Add user`에서 사용자를 하나 만든다. `Create`를 누르는 순간 이런 요청이 나간다.

```http
POST /admin/realms/saessak/users HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{
  "username": "console01",
  "email": "console01@saessak.example",
  "firstName": "01",
  "lastName": "콘솔",
  "enabled": true,
  "emailVerified": false,
  "requiredActions": [],
  "groups": [],
  "attributes": { "locale": "" }
}
```

주소를 앞에서부터 읽으면 뜻이 보인다. `saessak` Realm을 관리하는 요청이고, 다룰 것은 사용자이며, `POST`이니 하나 만들어 달라는 말이다. 이어서 이 사람에게 `worker` 역할을 주면 `/users/{사용자 ID}/role-mappings/realm`으로 또 하나가 나간다. 이런 주소의 모음이 **Admin API**(Admin REST API)다.

콘솔이라고 특별한 힘이 있는 것은 아니다. 프로그램이 보낸 요청과 똑같은 문으로 들어가 똑같은 권한 검사를 받는다. 그러니 콘솔에서 되는 일은 프로그램으로도 되고, 어떤 요청을 보내야 할지 모르겠으면 콘솔에서 한 번 해 본 다음 나간 요청을 베끼면 된다. 주소마다 보낼 수 있는 값은 [공식 목록](https://www.keycloak.org/docs-api/latest/rest-api/index.html)에 있다.

베끼지 말아야 할 것도 있다. 주소에 `ui-ext`가 든 요청은 콘솔이 화면을 그리려고 따로 쓰는 것이다. 공식 목록에 없으므로 판이 바뀔 때 함께 바뀌어도 알 길이 없다(추론).

### 요청을 대신 보내 주는 도구

요청을 손으로 짜기 번거로울 때는 서버에 함께 들어 있는 `kcadm.sh`를 쓴다. 한 번 로그인해 두면 토큰을 붙이고 갱신하는 일을 대신해 준다.

```bash
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }

kc config credentials --server http://localhost:8080 --realm master \
  --user admin --password admin
kc get users -r saessak -q username=minji -q exact=true --fields id,username,email
```

```json
[ {
  "id" : "71e92ae5-37cb-47e2-86f9-d79fddaea381",
  "username" : "minji",
  "email" : "minji@saessak.example"
} ]
```

자바와 코틀린에는 `org.keycloak:keycloak-admin-client`라는 공식 라이브러리가 있다. 판은 서버와 따로 매긴다. 서버가 26.8.4인 2026년 12월에 라이브러리의 가장 새 판은 26.0.13이라, 서버의 번호를 그대로 적으면 찾지 못한다.

무엇으로 부르든 오가는 요청은 같다. 여기서는 요청을 그대로 보면서 간다.

## 2. 프로그램에게 줄 계정

콘솔이 보낸 요청에는 소라의 토큰이 붙어 있었다. 스크립트에도 소라의 아이디와 비밀번호를 적어 주면 될까? 그러면 소라가 OTP를 켜는 날 스크립트가 멈춘다. 스크립트를 본 사람은 소라가 할 수 있는 일을 모두 할 수 있고, 기록에는 소라가 한 일과 프로그램이 한 일이 뒤섞인다. 그래서 밭 통계 배치 때처럼 서비스 계정을 따로 만든다.

`Clients`에서 `user-import`라는 클라이언트를 만들고, `Client authentication`을 켠 다음 흐름은 `Service account roles`만 고른다. 이어서 `Service account roles` 탭에서 `realm-management`의 `manage-users` 역할을 준다. 사용자를 만들고 그룹에 넣고 역할을 주는 데까지 이 역할 하나면 된다.

이 상태로 토큰을 받아 사용자를 한 명만 달라고 해 봤다.

```http
GET /admin/realms/saessak/users?max=1 HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…

HTTP/1.1 401 Unauthorized

{"error":"HTTP 401 Unauthorized"}
```

6장에서 겪은 그 401이고, 까닭은 이번에도 적혀 있지 않다. 역할은 있지만 이 토큰을 Admin API에 써도 된다는 표시가 없는 것이다. `Client scopes` 탭에서 `kc-admin-api`를 붙이고 토큰을 새로 받아 같은 요청을 보냈다.

```http
GET /admin/realms/saessak/users?max=1 HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…

HTTP/1.1 200 OK

[{"id":"7de6bde4-3ea2-4b21-8694-006413060ae0","username":"junho", … }]
```

두 토큰을 풀어 나란히 놓으면 달라진 것은 두 칸뿐이다.

| 토큰의 칸 | 401을 받은 토큰 | 200을 받은 토큰 |
|---|---|---|
| 관리 역할 | `manage-users` | `manage-users` |
| `scope` | `email profile` | `email kc-admin-api profile` |
| `aud` | `realm-management`, `account` | 왼쪽의 둘과 Admin API의 주소 |

더해진 주소는 `http://localhost:8180/admin/realms/saessak`이다. 스코프를 붙이기 전에 받아 둔 토큰은 만료될 때까지 계속 401이므로, 붙인 다음에는 꼭 새로 받는다.

6장의 배치에는 이 스코프를 `Optional`로 붙였다. 배치는 새싹농장 API도 부르니 필요할 때만 켜야 했다. `user-import`는 Admin API 말고 갈 곳이 없으므로 `Default`로 붙인다. 그러면 토큰을 받을 때마다 `scope`를 적지 않아도 된다.

![작업자 등록 스크립트가 토큰을 받고, Admin API가 토큰의 용도와 역할을 차례로 확인한 뒤 201을 주는 순서도](/images/study-keycloak/27-call-order-light.png)
![작업자 등록 스크립트가 토큰을 받고, Admin API가 토큰의 용도와 역할을 차례로 확인한 뒤 201을 주는 순서도](/images/study-keycloak/27-call-order-dark.png)

막히는 자리는 5번과 6번 둘이다. 토큰의 용도가 맞지 않으면 401, 역할이 모자라면 403이 온다.

역할을 분명히 줬는데도 6번에서 403이 나온다면 `Full scope allowed`를 본다. 8장에서처럼 이 스위치를 끈 클라이언트는 토큰에 실어도 되는 역할을 따로 적어 둬야 한다. `user-import-dedicated`의 `Scope` 탭에 `manage-users`를 더하기 전에는 스코프까지 다 갖추고도 403이었다. 이 스위치는 27에서 없어질 예정이니, 새로 만드는 자동화 계정은 처음부터 끄고 역할을 적어 두는 편이 낫다.

::: warning manage-users는 작은 권한이 아니다
이 역할만 가진 토큰으로 운영 담당인 소라의 비밀번호를 바꿔 보니 204가 왔다. 스스로에게 `realm-admin`을 주는 일은 403으로 막히지만, 남의 비밀번호를 정할 수 있으면 그 사람으로 로그인하면 그만이다. 시크릿은 관리자의 비밀번호처럼 다루고, 코드가 아니라 비밀 저장소에 둔다.

운영에서는 더 좁힐 수 있다. `manage-users`를 거두고 8장 6절의 세분화된 관리자 권한으로 작업자 그룹의 구성원만 다루게 했더니, 그 그룹에 넣어 만드는 요청은 201, 소라의 비밀번호를 바꾸는 요청은 403이었다.
:::

## 3. 사용자를 만들고 역할 주기

계정이 준비됐으니 작업자를 등록한다. 먼저 한 명이다.

```http
POST /admin/realms/saessak/users HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{
  "username": "worker01",
  "email": "worker01@saessak.example",
  "firstName": "01",
  "lastName": "작업자",
  "enabled": true,
  "credentials": [{ "type": "password", "value": "first-1234", "temporary": true }]
}

HTTP/1.1 201 Created
Location: http://localhost:8180/admin/realms/saessak/users/b75f157b-d73d-43b3-9b05-304a580d43a6
```

만들어졌다는 답은 왔는데 본문이 비어 있다. 방금 만든 사람을 다시 가리키려면 `Location`의 맨 뒤에 붙은 ID를 꺼내 둬야 한다. `temporary`를 `true`로 주었으므로 이 사람은 첫 로그인 때 새 비밀번호를 정하게 된다.

이제 `worker` 역할을 준다. 이름을 적어 보내면 될 것 같은데 뜻밖의 답이 온다.

```http
POST /admin/realms/saessak/users/b75f157b-…/role-mappings/realm HTTP/1.1

[{ "name": "worker" }]

HTTP/1.1 404 Not Found

{"error":"Role not found"}
```

`worker` 역할은 분명히 있다. Admin API가 대상을 이름이 아니라 내부 ID로 가리킬 뿐이다. 클라이언트도 마찬가지라 `GET /clients/farm-web`은 404이고, `GET /clients?clientId=farm-web`으로 찾은 다음 거기 적힌 `id`로 불러야 한다. 이름으로 찾아 ID를 얻고 ID로 부르는 두 걸음이 이 API의 기본 꼴이다.

역할의 ID는 이 사용자에게 줄 수 있는 역할의 목록에서 찾는다. 콘솔이 `Assign role` 창을 열 때 보내는 요청도 이것이다.

```http
GET /admin/realms/saessak/users/b75f157b-…/role-mappings/realm/available HTTP/1.1

HTTP/1.1 200 OK

[ …, {"id":"12bf611e-eae3-42c4-b295-f0b919a5b7b2","name":"worker", … }]
```

```http
POST /admin/realms/saessak/users/b75f157b-…/role-mappings/realm HTTP/1.1

[{ "id": "12bf611e-eae3-42c4-b295-f0b919a5b7b2", "name": "worker" }]

HTTP/1.1 204 No Content
```

`GET /roles/worker`가 더 곧은 길로 보이지만, `manage-users`만으로는 403이고 `view-realm`까지 있어야 한다. 권한을 늘리기 전에, 지금 가진 권한으로 할 수 있는 요청이 있는지 먼저 찾아본다.

한 명으로 길을 확인했으니 시험 삼아 만든 `console01`과 `worker01`은 지운다. `DELETE /admin/realms/saessak/users/{사용자 ID}`를 보내면 204가 온다.

### 150명은 그룹으로

한 명에 요청이 셋이면 150명에 450번이다. 줄이는 방법은 이미 갖고 있다. 8장에서 `worker` 역할을 `/farms/east-farm/workers` 그룹에 붙여 두었으니, 사람은 그룹에 넣기만 하면 된다. 그룹은 사용자를 만들 때 함께 적을 수 있어 요청 하나로 끝난다.

```python
for n in range(1, 151):
    name = f"worker{n:03d}"
    try:
        call("POST", "/users", {
            "username": name, "email": f"{name}@saessak.example",
            "firstName": f"{n:03d}", "lastName": "작업자", "enabled": True,
            "groups": ["/farms/east-farm/workers"]})
    except urllib.error.HTTPError as e:
        if e.code != 409:    # 이미 있는 사람은 지나간다
            raise
```

::: details call과 token까지 담은 앞부분
```python
import json, os, time, urllib.error, urllib.parse, urllib.request

KC, REALM = "http://localhost:8180", "saessak"
_token, _until = None, 0


def token():
    """남은 시간이 30초 아래면 새로 받는다."""
    global _token, _until
    if time.time() > _until - 30:
        form = {"grant_type": "client_credentials", "client_id": "user-import",
                "client_secret": os.environ["USER_IMPORT_SECRET"]}
        url = f"{KC}/realms/{REALM}/protocol/openid-connect/token"
        with urllib.request.urlopen(url, urllib.parse.urlencode(form).encode()) as r:
            body = json.load(r)
        _token, _until = body["access_token"], time.time() + body["expires_in"]
    return _token


def call(method, path, body=None):
    """실패하면 HTTPError가 난다."""
    req = urllib.request.Request(
        f"{KC}/admin/realms/{REALM}{path}", method=method,
        data=json.dumps(body).encode() if body is not None else None,
        headers={"Authorization": f"Bearer {token()}", "Content-Type": "application/json"})
    with urllib.request.urlopen(req) as r:
        text = r.read()
        return json.loads(text) if text else None
```
:::

돌려 보니 150명을 만드는 데 2.5초가 걸렸다. 비밀번호는 일부러 넣지 않았다. 30명씩 재 보니 비밀번호를 함께 보내면 세 배쯤 느렸는데, 사람마다 해시를 셈해야 하기 때문이다. 첫 비밀번호를 정해 문자로 돌리는 대신 [7장](/study/keycloak/07-users-credentials) 5절처럼 메일로 본인이 정하게 한다. 이 메일을 저절로 보내는 법은 7절에서 본다.

스크립트는 도중에 멈출 수 있다고 보고 쓴다. 80번째에서 네트워크가 끊겨 처음부터 다시 돌리면, 이미 만든 사람마다 409와 함께 `User exists with same email`이 온다. 위의 코드는 이 답만 지나가게 했다. 한 번 더 돌려 보니 150명 모두 이미 있는 사람으로 넘어갔고, 달라진 것은 없었다.

응답마다 할 일을 모으면 이렇다. 409와 401은 스크립트가 스스로 다루고, 나머지는 멈춰서 사람이 본다.

| 응답 | 흔한 까닭 | 할 일 |
|---|---|---|
| 400 | 보낸 값이 규칙에 맞지 않는다 | 본문에 적힌 칸을 고친다 |
| 401 | 토큰이 끝났거나 스코프가 없다 | 새로 받아 한 번 더 부른다 |
| 403 | 역할이 모자란다 | 2절의 역할을 본다 |
| 404 | ID 자리에 이름을 적었다 | 먼저 찾아 ID를 얻는다 |
| 409 | 이미 있다 | 지나간다 |

400의 본문은 친절한 편이다. 메일 주소를 `worker03`이라고만 적었더니 `{"field":"email","errorMessage":"error-invalid-email", … }`이 왔다. 거꾸로 그룹 경로를 틀리게 적었을 때는 500과 `unknown_error`만 오고, 까닭은 서버 로그에 `Unable to find group specified by path`로 남았다.

만드는 스크립트보다 고치는 스크립트가 위험하다. 작업자의 지역을 한꺼번에 바꾸려고 속성만 담아 `PUT`을 보내면, 204가 오면서 이메일과 이름이 지워진다. 까닭과 안전한 방법은 7장 1절에 있다. 고치기 전에 한 명에게 먼저 돌려 보고, 상태 코드가 아니라 다시 읽은 결과로 확인한다.

## 4. 빠짐없이 읽어 오기

등록이 끝났으니 확인할 차례다. `GET /users`로 목록을 달라고 하니 100명이 왔다. 등록한 작업자만 150명인데, 오류도 경고도 없다. `max`를 적지 않으면 100명까지만 주는 것이 규칙이고, 더 남았다는 표시는 어디에도 없다. 전체 수는 `GET /users/count`로 따로 물어야 한다. 이번에는 `153`이 왔다. 시험 삼아 만든 둘은 앞 절에서 지웠고, 민지, 준호, 소라까지 센 수다.

100명이 넘으면 쪽을 나눠 읽는다. `first=100&max=100`은 앞의 100명을 건너뛰고 그다음 100명을 달라는 뜻이다. 받은 수가 100보다 적으면 마지막 쪽이다.

```python
def all_users():
    first = 0
    while True:
        page = call("GET", f"/users?first={first}&max=100&briefRepresentation=true")
        yield from page
        if len(page) < 100:
            return
        first += 100

print(len({u["id"] for u in all_users()}), call("GET", "/users/count"))   # 153 153
```

`briefRepresentation=true`는 속성을 빼고 달라는 말이라 응답이 가벼워진다. 짧은 코드지만 사용자가 많아지면 드러나는 함정이 셋 있다.

### 토큰이 먼저 끝난다

`saessak`의 토큰은 5분, `master`에서 받은 토큰은 1분이면 끝난다. 몇만 명을 읽다 보면 도중에 401을 만난다. 앞의 `token()`이 남은 시간을 보고 새로 받는 것이 이 때문이다.

셸로 짤 때는 더 조심한다. `curl`은 401을 받아도 성공으로 끝나고, 그 본문 `{"error":"HTTP 401 Unauthorized"}`를 `jq length`로 세면 1이 나온다. 스크립트는 한 명이 왔다고 믿고 넘어간다. `curl`에 `-f`를 붙여 실패를 실패로 받는다.

### 읽는 사이에 목록이 움직인다

목록은 아이디 순서로 온다. 첫 쪽을 읽은 뒤에 앞쪽의 `worker010`이 지워졌다고 하자. 뒤의 사람들이 한 칸씩 당겨지고, 둘째 쪽의 맨 앞에 있던 `worker098`은 첫 쪽의 끝자리로 옮겨 간다. 첫 쪽은 이미 읽었으니 다시 보지 않는다.

![첫 쪽을 읽은 뒤 한 명이 지워지자 worker098이 이미 읽은 쪽으로 옮겨 가 빠지는 모습](/images/study-keycloak/27-page-shift-light.png)
![첫 쪽을 읽은 뒤 한 명이 지워지자 worker098이 이미 읽은 쪽으로 옮겨 가 빠지는 모습](/images/study-keycloak/27-page-shift-dark.png)

실습에서 그대로 해 보니 `worker098`만 빠졌고, 오류는 없었다. 거꾸로 앞쪽에 사람이 새로 생기면 한 명을 두 번 읽는다. 그래서 다 읽은 뒤에 서로 다른 ID의 수를 `/users/count`와 견주고, 다르면 다시 읽는다. 코드의 마지막 줄이 하는 일이다. 사람이 드나드는 낮보다 한가한 시간에 돌리는 것도 도움이 된다.

### 모두 가져와서 고르지 않는다

쪽 번호가 뒤로 갈수록 요청은 느려진다. `first=100000`이면 DB는 앞의 10만 명을 세며 지나간 다음에야 그다음 100명을 준다. 까닭은 [DB 성능 최적화 스터디 4장](/study/db-optimization/04-query-refactoring)에 있다. 한두 명을 찾으려고 모두 읽을 일이 아니라, 찾는 일을 서버에 맡긴다.

| 요청 | 찾는 사람 |
|---|---|
| `username=minji&exact=true` | 아이디가 정확히 `minji` |
| `username=inji` | 아이디 어딘가에 `inji` |
| `search=min` | 아이디, 메일, 이름, 성이 `min`으로 시작 |
| `search=*inji*` | 네 칸 어딘가에 `inji` |

같은 글자라도 어느 파라미터에 적느냐에 따라 답이 다르다. `username=inji`는 민지를 찾았지만 `search=inji`는 0명이었다. 사람을 하나 집어내는 코드에는 `exact=true`를 쓴다. 넓게 찾는 요청이 DB를 얼마나 읽는지는 [26장](/study/keycloak/26-database-performance) 5절에서 쟀다.

서비스 계정에 딸린 사용자는 이 목록에도, 센 수에도 나오지 않는다. 권한을 점검하려고 목록을 뽑았다면 서비스 계정을 켠 클라이언트를 따로 봐야 한다.

## 5. 설정을 코드로 적기

사용자 등록은 스크립트로 충분했다. 오후에 받은 연락, 운영 서버의 `farm-web`을 개발 서버와 같게 맞추는 일도 스크립트로 될까? 없으면 만들고, 있으면 무엇이 다른지 견줘 다른 칸만 고치고, 필요 없어진 것은 지워야 한다. 클라이언트마다, 스코프마다, 역할마다 이 세 갈래를 짜는 셈이다.

**Terraform**은 이 일을 뒤집는다. 무엇을 하라고 적는 대신 어떤 모습이어야 하는지를 파일에 적는다. 그러면 지금 서버와 견줘 모자란 만큼만 요청을 보낸다. 서버와 말하는 일은 서비스마다 따로 나온 플러그인이 맡는데, 이것도 Provider라고 부른다. Keycloak에 끼우는 확장([20장](/study/keycloak/20-spi))과는 이름만 같다.

Keycloak용 Provider는 Keycloak 프로젝트가 직접 내는 [`keycloak/keycloak`](https://registry.terraform.io/providers/keycloak/keycloak/latest)이다. 검색하면 `mrparkers/keycloak`을 쓰는 예제가 아직 많이 나오는데, 2024년 1월의 4.4.0에서 멈춘 옛 이름이다. 아래는 [Terraform](https://developer.hashicorp.com/terraform/install) 1.17.3과 Provider 5.11.0으로 돌린 결과다.

Terraform이 쓸 계정은 2절과 같은 방법으로 하나 더 만든다. 이름은 `terraform`이고 역할은 `manage-clients`다. `kc-admin-api`를 빠뜨리면 여기서도 401을 만나는데, 부른 적 없는 주소가 나와서 다른 문제로 보이기 쉽다.

```text
Error: error initializing keycloak provider

failed to perform initial login to Keycloak: error sending GET request to
/admin/serverinfo: 401 Unauthorized. Response body: {"error":"HTTP 401 Unauthorized"}
```

### 이미 있는 클라이언트를 들여오기

`farm-web`이 있어야 할 모습을 `main.tf`에 적는다.

```hcl
terraform {
  required_providers {
    keycloak = {
      source  = "keycloak/keycloak"
      version = "~> 5.11"
    }
  }
}

provider "keycloak" {
  url       = "http://localhost:8180"
  realm     = "saessak"
  client_id = "terraform"
}

import {
  to = keycloak_openid_client.farm_web
  id = "saessak/eb140472-def5-4cca-b0e8-176acba9f202"
}

resource "keycloak_openid_client" "farm_web" {
  realm_id  = "saessak"
  client_id = "farm-web"
  name      = "새싹농장 웹"

  access_type                  = "CONFIDENTIAL"
  standard_flow_enabled        = true
  implicit_flow_enabled        = false
  direct_access_grants_enabled = false
  pkce_code_challenge_method   = "S256"

  valid_redirect_uris = ["http://localhost:8090/*"]
  web_origins         = ["+"]
}
```

`resource` 뒤의 첫 이름은 무엇을 적는지(OIDC 클라이언트)를, 둘째 이름은 이 파일 안에서 부를 이름을 가리킨다. 안쪽은 콘솔의 칸과 하나씩 짝이 맞는다. `access_type`만 옛 콘솔의 이름을 쓰는데, `CONFIDENTIAL`은 `Client authentication`을 켠 것과 같다.

`import` 블록은 이 코드가 서버에 이미 있는 저 클라이언트라고 알려 준다. 빼고 돌리면 새로 만들려다가 409 `Client farm-web already exists`로 실패한다. `id`의 뒷부분은 3절에서 말한 내부 ID다. 콘솔에서 `farm-web`을 열면 주소창에 보인다. 한 번 들여온 뒤에는 이 블록을 지워도 된다.

시크릿은 파일에 적지 않고 환경 변수로 준다. 그다음 `plan`으로 서버와 견준다.

```bash
export KEYCLOAK_CLIENT_SECRET=…     # terraform 클라이언트의 시크릿
terraform init                      # Provider를 내려받는다
terraform plan -out=tfplan          # 견주기만 하고 바꾸지 않는다
```

나온 답에서 바뀌지 않는 줄은 뺐다.

```text
  # keycloak_openid_client.farm_web will be updated in-place
  # (imported from "saessak/eb140472-def5-4cca-b0e8-176acba9f202")
  ~ resource "keycloak_openid_client" "farm_web" {
      + pkce_code_challenge_method = "S256"
        …
    }

Plan: 1 to import, 0 to add, 1 to change, 0 to destroy.
```

하나를 들여오고 하나를 고치겠다고 한다. 고칠 것은 `+`가 붙은 줄이다. 코드에는 5장에서 정한 대로 PKCE를 요구한다고 적었는데, 실습 Realm의 `farm-web`은 일부러 꺼 둔 채여서 차이가 드러났다. 5장에서 `Require PKCE`를 켜 두었다면 고칠 것은 0으로 나온다. 읽어 보고 맞으면 `terraform apply tfplan`으로 적용한다. 여럿이 일한다면 고친 코드를 합치기 전에 이 plan을 동료에게 보인다. 운영 서버에 적용하기 전에 무엇이 바뀌는지 함께 읽을 수 있다.

들여올 것이 많으면 `resource`를 손으로 다 적지 않아도 된다. `import` 블록만 두고 `terraform plan -generate-config-out=generated.tf`를 부르면 지금 모습대로 초안을 써 준다. 아직 실험 기능이라 그대로는 통과하지 않았고, `realm_id`와 겹치는 `realm_internal_id` 줄을 지워야 했다.

### 상태 파일에는 시크릿이 있다

적용하고 나면 폴더에 `terraform.tfstate`가 생긴다. 코드의 `farm_web`이 서버의 어느 ID인지, 마지막으로 본 모습은 어땠는지를 적어 두는 장부다. 이것이 상태 파일(state)이고, Terraform은 다음에도 이 장부를 보고 같은 클라이언트를 찾아간다.

![코드와 상태 파일과 서버를 Terraform이 plan으로 견주고 apply로 맞추며, 관리 콘솔은 서버만 바꾸는 모습](/images/study-keycloak/27-plan-compare-light.png)
![코드와 상태 파일과 서버를 Terraform이 plan으로 견주고 apply로 맞추며, 관리 콘솔은 서버만 바꾸는 모습](/images/study-keycloak/27-plan-compare-dark.png)

그런데 이 파일을 열어 보면 뜻밖의 줄이 있다.

```json
"client_secret": "farm-web-secret",
```

코드에는 시크릿을 적은 적이 없다. 들여오면서 서버에 있던 값을 모두 읽어 적어 둔 것이다. 화면에는 `(sensitive value)`라고 가려 나오지만 파일에는 원래 글자 그대로 있고, `-out`으로 저장한 plan 파일도 마찬가지다.

그래서 두 파일은 Git에 올리지 않는다. 여럿이 함께 쓸 때는 암호화되고 볼 사람을 정할 수 있는 [원격 저장소](https://developer.hashicorp.com/terraform/language/manage-sensitive-data)에 상태를 둔다. Terraform으로 처음부터 만드는 클라이언트라면 시크릿을 `client_secret_wo`에 적는 길도 있다. Terraform 1.11부터 쓸 수 있고, 실습에서도 상태 파일에 값이 남지 않았다. 이미 있던 `farm-web`을 들여온 뒤에 이 칸으로 바꿨을 때는 옛 값이 그대로 남아 있었다. 6장 4절처럼 서명으로 증명하는 클라이언트라면 남을 시크릿이 아예 없다.

::: warning 코드에서 지우면 서버에서도 지워진다
파일에서 블록을 빼면 Terraform은 서버에서도 지우라는 뜻으로 읽는다. 서버에는 남기고 장부에서만 빼려면 `terraform state rm`부터 돌려야 한다. Realm까지 `keycloak_realm`으로 적어 두었다면 Realm이 사용자째 지워진다. 막아 준다고 알려진 `prevent_destroy`도 이때는 소용이 없다. 블록과 함께 그 줄도 사라지기 때문이다. 시험해 보니 plan은 오류 없이 `1 to destroy`라고만 했다.

그래서 앞의 코드는 Realm을 이름으로만 가리켰고, `terraform` 계정에는 `manage-clients`만 줬다. 이 계정으로 Realm을 지우려 하면 403이다. 역할, 로그인 흐름, 클라이언트 정책도 같은 Provider로 적을 수 있지만 `manage-realm`이 더 있어야 하고, 그룹에는 `manage-users`도 있어야 한다. 매퍼도 26.8.2부터 `manage-realm`을 요구한다. 그때는 Realm을 지울 수 있는 계정이 되므로, 적용하기 전에 `destroy`의 수가 0인지부터 본다.
:::

## 6. 손으로 바꾼 것 찾기

금요일 밤, 로그인이 안 된다는 연락을 받은 소라가 콘솔에서 `farm-web`의 `Direct access grants`를 켰다. 브라우저 없이 비밀번호로 토큰을 받아 보려던 것이다. 원인은 찾았지만 스위치는 켜 둔 채 잊었다. 5장에서 닫아 두기로 한 흐름이 열려 있는데도, 오류가 나지 않으니 알아챌 사람이 없다.

월요일에 `terraform plan`을 돌리면 이렇게 나온다.

```text
  # keycloak_openid_client.farm_web will be updated in-place
  ~ resource "keycloak_openid_client" "farm_web" {
      ~ direct_access_grants_enabled = true -> false
        name                         = "새싹농장 웹"
        # (47 unchanged attributes hidden)
    }

Plan: 0 to add, 1 to change, 0 to destroy.
```

`true`가 지금 서버의 값이고 `false`가 코드의 값이다. 이렇게 코드와 서버가 어긋난 것을 **드리프트**(drift)라고 한다. 할 일은 둘 가운데 하나다. 실수였으면 `terraform apply`로 되돌린다. 필요해서 바꾼 것이면 코드를 고쳐, plan이 `No changes`라고 할 때까지 맞춘다.

급할 때 콘솔에서 고치는 것까지 막을 필요는 없다. 대신 콘솔에서 바꾼 것은 코드에 되돌려 적는다. 적지 않으면 다음에 다른 일로 `apply`를 돌린 사람이 영문도 모르고 그 변경을 없앤다. 금요일 밤의 응급 처치가 월요일 낮에 사라지고, 같은 장애가 다시 난다.

찾는 일을 사람의 기억에 맡기지 않으려면 밤마다 돌린다. `-detailed-exitcode`를 붙이면 plan은 같을 때 0, 다를 때 2, 오류일 때 1로 끝난다.

```bash
terraform plan -detailed-exitcode -no-color > plan.txt
case $? in
  0) echo "코드와 서버가 같다" ;;
  2) echo "서버가 코드와 다르다"; grep '[~+-] ' plan.txt; exit 1 ;;
  *) echo "견주지 못했다"; exit 1 ;;
esac
```

누가 언제 바꿨는지는 plan에 나오지 않는다. 그것은 관리 이벤트가 알려 준다. 켜는 법은 [29장](/study/keycloak/29-events-monitoring) 2절에 있다.

### plan이 보지 못하는 것

`No changes`라고 해서 아무도 손대지 않은 것은 아니다. 두 가지를 더 바꿔 봤다.

먼저 `farm-web`의 `Service account roles`를 켰다. plan은 `No changes`였다. 코드에 그 칸을 적지 않았기 때문이다. 클라이언트의 스위치는 대개 이렇다. 적지 않으면 어떤 값이든 좋다는 뜻으로 읽고 서버의 값을 받아들인다. 그러니 지키고 싶은 값은 기본값과 같더라도 적어 둔다. 앞의 코드에 `implicit_flow_enabled = false`를 굳이 적은 까닭이다.

반대로 지우려 드는 칸도 있다. 시험 삼아 Realm을 들여와 보니, 코드에 적지 않은 메일 서버 설정을 없애겠다는 plan이 나왔다. 제 기본값을 채워 넣는 칸도 있다. 계정 중개를 코드로 만들면서 `sync_mode`를 빼면 콘솔이 넣어 주는 `Import`가 아니라 [`LEGACY`](https://github.com/keycloak/terraform-provider-keycloak/blob/v5.11.0/provider/generic_keycloak_identity_provider.go)가 들어간다. 그러면 바깥에서 거둔 역할은 사라지는데 새로 준 역할은 들어오지 않는다([18장](/study/keycloak/18-identity-brokering) 6절). 어느 칸이 어느 쪽인지 외울 수는 없으니, 적용하기 전에 plan을 읽는 수밖에 없다.

다음으로 `temp-test`라는 클라이언트를 새로 만들었다. 시크릿 없는 공개 클라이언트에 redirect URI는 `*`, 가장 위험한 꼴이다. 이번에도 `No changes`였다. Terraform은 코드에 적힌 것만 찾아가 볼 뿐, 코드에 없는 것이 생겼는지는 묻지 않는다. 이런 것은 서버의 목록을 받아 직접 견줘야 나온다. `TOKEN`에는 `terraform` 계정으로 받은 토큰을 넣는다.

```bash
terraform show -json |
  jq -r '.values.root_module.resources[]
         | select(.type == "keycloak_openid_client") | .values.client_id' |
  sort > in-code.txt
curl -sf -H "Authorization: Bearer $TOKEN" \
  http://localhost:8180/admin/realms/saessak/clients | jq -r '.[].clientId' | sort > on-server.txt
comm -13 in-code.txt on-server.txt
```

서버에만 있는 클라이언트가 나온다. 지금은 `farm-api`처럼 아직 코드로 옮기지 않은 것까지 섞여 있지만, 다 옮기고 나면 Keycloak이 미리 만들어 둔 여섯만 남는다. 그때부터는 일곱째 이름이 보이는 날이 곧 살펴볼 날이다.

## 7. 때가 되면 저절로 도는 일

들어오는 작업자는 명단이라도 오지만, 떠난 작업자는 아무도 알려 주지 않는다. 철이 끝나고 몇 달이 지나도 계정은 살아 있다. 예전에는 밤마다 마지막 로그인을 조사해 계정을 끄는 배치를 짰다. 26.6부터는 이런 규칙을 Realm 안에 적어 둘 수 있다. 이 기능이 **Workflows**이고, 처음부터 켜져 있다.

```yaml
name: 오래 안 쓴 계정 끄기
on: user-authenticated
concurrency:
  restart-in-progress: true
steps:
  - uses: notify-user
    after: 30d
    with:
      subject: 새싹농장 계정이 곧 잠깁니다
      message: 열흘 안에 한 번 로그인하면 계정을 그대로 쓸 수 있습니다.
  - uses: disable-user
    after: 10d
```

로그인한 때(`on`)부터 세어 30일이 지나면 메일을 보내고, 거기서 열흘이 더 지나면 계정을 끈다. `restart-in-progress`는 그사이에 다시 로그인하면 처음부터 다시 세라는 뜻이다. 콘솔의 `Workflows`에서 `Create workflow`를 눌러 붙여 넣으면 등록된다. 그런 다음 준호로 로그인하고, 준호의 상세 화면에서 `Workflows` 탭을 열어 봤다.

![준호의 Workflows 탭에 notify-user와 disable-user가 예약된 날짜와 함께 Pending으로 나온 표](/images/study-keycloak/27-user-workflow-light.png)
![준호의 Workflows 탭에 notify-user와 disable-user가 예약된 날짜와 함께 Pending으로 나온 표](/images/study-keycloak/27-user-workflow-dark.png)

12월 22일에 로그인했더니 메일은 이듬해 1월 21일, 계정을 끄는 일은 1월 31일로 잡혔다.

`after`를 적지 않은 단계는 기다리지 않고 곧바로 돈다. 3절에서 미뤄 둔 초대 메일이 여기에 맞는다. `on`에 `user-group-membership-added(/farms/east-farm/workers)`를, 단계에는 `invite-user` 하나만 적은 규칙을 더 만들고 작업자를 한 명 더 등록해 봤다. 곧바로 비밀번호를 정하는 링크가 담긴 메일이 왔고, 스크립트에는 한 줄도 더하지 않았다. 링크에는 서버의 주소가 들어가므로 `--hostname`을 정한 서버에서만 만들 수 있는 규칙이다. 실습 서버라면 `Realm settings`의 `Frontend URL`에 `http://localhost:8180`을 먼저 적는다.

### 계정을 끄는 규칙은 조심해서

곧바로 도는 규칙은 결과를 보고 고치면 된다. 몇 주 뒤에 도는 규칙은 틀린 것을 몇 주 뒤에 안다. 실습에서 두 가지가 걸렸다.

매일 앱을 쓰는 사람도 꺼질 수 있다. 준호가 리프레시 토큰으로 토큰을 갱신해도 예약된 날짜는 그대로였고, 다시 로그인했을 때만 뒤로 밀렸다. 휴대폰 앱에서 오프라인 토큰을 쓰는 사람은 몇 달 동안 로그인 화면을 보지 않기도 한다. 안내 메일을 놓치면 어제까지 잘 쓰던 계정이 꺼진다.

거꾸로 정작 떠난 사람은 놓친다. 규칙을 만든 뒤로 로그인하지 않은 소라에게는 아무 예약도 없었다. `on`은 그 일이 일어난 사람에게만 규칙을 걸기 때문이다. 이미 떠난 사람까지 잡으려면 정해진 간격마다 사용자를 훑는 [`schedule`](https://www.keycloak.org/docs/latest/server_admin/index.html#_scheduling_workflows_)을 함께 적는다.

때가 된 단계가 있는지는 기본으로 [12시간마다](https://www.keycloak.org/docs/latest/server_admin/index.html#_understanding_workflows_engine_) 확인하므로, 시각을 맞춰야 하는 일에도 맞지 않는다. 여기서 본 것은 등록하고 예약되는 데까지다. 30일 뒤에 정말 메일이 나가고 계정이 꺼지는지는 기다려 보지 못했다. 운영에 넣기 전에 `after`를 몇 분으로 줄여 시험 서버에서 끝까지 돌려 보고, 되돌릴 수 없는 `delete-user`는 그다음에 생각한다.

::: tip 핵심 정리
- 콘솔의 단추는 모두 Admin API 요청이다. 모르는 요청은 콘솔에서 한 번 해 보고 베낀다.
- 자동화 계정에는 꼭 필요한 역할과 `kc-admin-api` 스코프를 준다. 401이면 토큰과 스코프, 403이면 역할을 본다.
- 목록은 말없이 100명에서 끊긴다. 쪽을 나눠 읽고, 읽은 수를 `/users/count`와 견준다.
- 설정은 Terraform으로 코드에 적는다. 상태 파일에는 시크릿이 그대로 들어 있으므로 Git에 올리지 않는다.
- 콘솔에서 바꾼 것은 코드에 되돌려 적는다. plan은 코드에 적은 칸만 본다. 적지 않은 칸과 코드에 없는 클라이언트는 따로 찾는다.
:::

::: details 확인 문제
1. 사용자 2만 명을 밤마다 읽어 다른 시스템과 맞추는 배치가 있다. 오류는 없는데 며칠에 한 번씩 한두 명이 빠진다. 무엇을 의심하고 어떻게 고치겠는가?
2. 밤마다 돌리는 `terraform plan`은 몇 달째 `No changes`다. 그런데 보안 점검에서 redirect URI가 `*`인 클라이언트가 나왔고, `farm-web`에는 서비스 계정이 켜져 있었다. plan은 왜 둘 다 알려 주지 않았고, 저마다 어떻게 막겠는가?
3. 동료가 `keycloak_realm` 블록을 다른 폴더로 옮기려고 원래 파일에서 지운 다음 `plan`을 돌렸다. `0 to add, 0 to change, 1 to destroy`가 나왔다. 적용해도 되는가?

**답 가이드**
1. 쪽을 넘기는 사이에 앞쪽 사용자가 지워져 뒤의 사람이 이미 읽은 쪽으로 당겨졌을 수 있다. 다 읽은 뒤 서로 다른 ID의 수를 `/users/count`와 견줘 다르면 다시 읽는다. 사람이 덜 드나드는 시간으로 옮기는 것도 도움이 된다.
2. plan은 코드에 적힌 것만 본다. 손으로 만든 클라이언트는 코드에 없으니 서버의 목록을 받아 코드의 목록과 견줘야 나온다. `farm-web`의 서비스 계정은 그 칸을 코드에 적지 않아서 지나쳤다. `service_accounts_enabled = false`처럼 지키고 싶은 값을 기본값이라도 적어 둔다.
3. 안 된다. 원래 폴더의 Terraform에게는 Realm을 지우라는 말로 들리고, 적용하면 사용자까지 모두 사라진다. 서버는 그대로 두고 장부만 옮겨야 한다. 옛 상태에서는 `terraform state rm`으로 빼기만 하고, 새 폴더에서 `import`로 들여온 다음, 양쪽 plan에 `destroy`가 없는지 확인한다.
:::

## 다음 챕터

코드로 옮긴 것은 설정뿐이다. 사용자와 비밀번호, 서명 키는 여전히 DB에만 있다. [28장](/study/keycloak/28-backup-restore)에서는 이것을 잃었을 때 어떻게 되살리는지, 그리고 `import` 한 번으로 사용자를 모두 날리지 않으려면 무엇을 조심해야 하는지 다룬다.
