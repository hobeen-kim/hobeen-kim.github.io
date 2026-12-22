---
title: "세션과 토큰의 수명"
description: "점심을 먹고 오면 로그인이 풀리는 까닭에서 시작해 수명 설정을 고르는 법, 로그인 유지와 오프라인 토큰, 로그아웃, 사고가 났을 때 모두 끊는 방법까지 실습 서버의 응답으로 본다."
date: 2026-12-22
tags: [Keycloak, 세션, 토큰수명, 로그아웃]
prev: /study/keycloak/09-client-scope-mapper
next: /study/keycloak/11-authorization-services
---

# 세션과 토큰의 수명

::: info 학습 목표
- 로그인이 풀린 시각을 보고 유휴 시간과 최대 시간 가운데 무엇이 끝난 것인지 가려낼 수 있다.
- 요구에 맞는 수명 설정을 고르고, Realm 전체와 앱 하나 가운데 어디에 걸지 정할 수 있다.
- 로그인 유지와 오프라인 토큰이 저마다 무엇의 수명을 늘리는지 설명할 수 있다.
- 로그아웃 단추 하나가 앱과 Keycloak과 API에서 각각 무엇을 끝내는지 설명할 수 있다.
- 사고가 났을 때 세션 지우기, `Not before`, 키 교체 가운데 필요한 것을 고를 수 있다.
:::

::: tip 시작하기 전에
[3장](/study/keycloak/03-core-concepts) 5절에서 사용자 세션과 클라이언트 세션을, [OAuth 스터디 9장](/study/oauth/09-token-lifecycle)에서 액세스 토큰과 리프레시 토큰이 하는 일을 먼저 읽는다. 수명을 여러 번 바꿔 보는 장이라, 처음으로 되돌리는 명령을 6절 끝에 모아 두었다.
:::

새싹농장에 문의 두 개가 들어왔다. 하나는 "점심을 먹고 왔더니 로그인이 풀렸다"이고, 다른 하나는 "휴대폰을 잃어버렸는데 거기에 앱이 로그인돼 있다"다. 앞의 사람에게는 로그인이 너무 빨리 끝났고, 뒤의 사람에게는 로그인이 끝나지 않아서 걱정이다. 겉으로는 반대지만 둘은 같은 것을 묻고 있다. 로그인은 언제, 무엇 때문에 끝나는가?

## 1. 점심을 먹고 왔더니 로그인이 풀렸다

민지는 아침 8시에 새싹농장 웹에 로그인했다. Keycloak에는 민지의 사용자 세션이 생기고, 새싹농장 웹은 토큰을 받았다. 이때부터 시계 세 개가 함께 돈다.

첫 번째는 액세스 토큰의 5분이다. 다 되어도 민지는 알아채지 못한다. 새싹농장 웹이 리프레시 토큰을 내고 새 토큰을 받아 오기 때문이다.

두 번째는 **유휴 시간**이다. Keycloak이 이 로그인을 마지막으로 본 때부터 30분을 재고, 그동안 아무 소식이 없으면 세션을 끝낸다. 앱이 토큰을 갱신하러 오면 30분을 처음부터 다시 잰다. 콘솔에는 `SSO Session Idle`이라고 적혀 있다.

세 번째는 **최대 시간**이다. 로그인한 지 10시간이 지나면 쉬지 않고 쓰던 사람의 세션도 끝난다. 한 번의 로그인이 끝없이 이어지지 않게 막는 값이고, 콘솔의 이름은 `SSO Session Max`다.

민지가 11시 50분에 자리를 떴다가 12시 40분에 돌아왔다면 세 시계는 이렇게 움직인다.

![하루와 점심 무렵의 시간표에서 액세스 토큰, 유휴 시간, 최대 시간이 겹치고 유휴 시간이 먼저 끝나는 모습](/images/study-keycloak/10-timeline-light.png)
![하루와 점심 무렵의 시간표에서 액세스 토큰, 유휴 시간, 최대 시간이 겹치고 유휴 시간이 먼저 끝나는 모습](/images/study-keycloak/10-timeline-dark.png)

아래쪽은 점심 무렵을 늘려 본 것이다. 11시 55분에 마지막 액세스 토큰이 끝났지만 이때는 아직 로그인이 풀리지 않았다. 민지가 이때 돌아왔다면 앱이 토큰을 갱신해 아무 일 없이 이어졌을 것이다. 로그인을 끝낸 것은 12시 20분에 다 된 유휴 시간이다. 색이 없는 막대는 앞선 갱신 때 재기 시작한 30분인데, 다음 갱신이 올 때마다 새로 재느라 버려졌다. 점심을 거르고 계속 일했다면 유휴 시간은 끝날 틈이 없다. 그날은 18시에 최대 시간이 먼저 온다.

세션이 끝난 뒤에 앱이 갱신을 요청하면 이런 응답이 온다.

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{
  "error": "invalid_grant",
  "error_description": "Token is not active"
}
```

리프레시 토큰은 세션이 끝날 시각에 맞춰 나온다. 그래서 12시 20분에 세션과 함께 토큰의 수명도 끝났고, 응답은 토큰이 이미 끝났다고 말한다. 앱은 이 응답을 받으면 가지고 있던 토큰을 버리고 브라우저를 로그인 화면으로 보낸다. 민지가 점심을 먹고 와서 본 것이 이 화면이다.

토큰의 수명은 남았는데 세션이 먼저 없어졌다면 문구가 `Session not active`로 바뀐다. 5절의 로그아웃과 6절의 세션 끊기가 그런 경우다. `error`는 어느 쪽이든 `invalid_grant`이고, 앱이 할 일도 같다.

### Keycloak이 보는 것은 자기에게 온 요청뿐이다

유휴 시간이라고 하면 마우스를 움직이지 않은 시간을 떠올리기 쉽다. 하지만 Keycloak은 민지의 화면을 볼 수 없으므로 자기에게 온 요청으로만 판단한다. 요청의 종류마다 세션의 마지막 활동 시각이 바뀌는지 실습 서버에서 보았다.

| Keycloak에 온 요청 | 30분을 다시 재는가 |
|---|---|
| 앱이 토큰을 갱신한다 | 다시 잰다 |
| 같은 브라우저로 다른 앱을 연다 | 다시 잰다 |
| 앱이 UserInfo를 부른다 | 아니다 |
| API가 [인트로스펙션](/study/oauth/09-token-lifecycle)으로 토큰을 묻는다 | 아니다 |

앱이 자기 API만 부르는 동안에는 Keycloak에 아무 소식이 닿지 않는다. 그래도 평소에 문제가 없는 것은 액세스 토큰이 5분마다 끝나 앱을 Keycloak으로 보내기 때문이다.

이 균형은 액세스 토큰을 길게 잡으면 깨진다. 갱신을 줄이려고 액세스 토큰을 한 시간으로 늘렸다고 하자. 앱은 한 시간 동안 갱신하러 오지 않고, Keycloak은 30분 만에 세션을 끝낸다. 민지는 쉬지 않고 일했는데도 한 시간 뒤에 로그인이 풀린다. 시간을 짧게 줄여 같은 상황을 만들어 보니, API는 계속 토큰을 받아 주는데 갱신은 400으로 거절됐다. 액세스 토큰의 수명은 유휴 시간보다 넉넉히 짧아야 한다.

### 30분은 정확히 30분이다

Keycloak을 다룬 예전 글에는 유휴 시간에 2분의 여유가 붙는다고 적혀 있다. 여러 대의 Keycloak이 세션을 메모리로 나눠 갖던 때에, 한 대에서 갱신한 사실이 다른 대에 늦게 전해지는 것을 봐주던 여유다. 26.0부터 세션을 데이터베이스에 저장하면서 [이 여유가 없어졌다](https://www.keycloak.org/docs/latest/server_admin/index.html#_timeouts). 유휴 시간을 20초로 줄여 시험해 보니 19초에 낸 갱신은 통했고, 21초에 낸 갱신은 거절됐다.

### 끝이 가까우면 토큰도 짧아진다

로그인한 지 9시간 58분이 됐을 때 갱신하면 토큰의 수명은 5분이 아니라 2분이다. 세션이 2분 뒤에 끝나므로 토큰도 거기에 맞춰 나온다. 최대 시간을 45초로 줄여 놓고 갱신을 되풀이하자 응답의 `expires_in`이 45, 28, 11, 2로 줄어들었다. 토큰은 늘 5분이라고 코드에 적어 둔 앱은 이때 틀린다. 갱신할 때마다 응답의 `expires_in`을 읽어야 한다.

## 2. 요구에 맞춰 수명 고르기

민지의 문의를 풀려면 유휴 시간을 늘리면 된다. `Realm settings`의 `Sessions` 탭을 열면 맨 위에 `SSO Session Idle`과 `SSO Session Max`가 있다. 같은 일을 명령으로 하면 다음과 같다. 시간은 초로 적는다.

```bash
# 이 장에서 쓸 명령을 짧게 줄여 둔다
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }

# 처음 한 번만: 관리자로 로그인한다
kc config credentials --server http://localhost:8080 --realm master --user admin --password admin

# 유휴 시간을 두 시간으로
kc update realms/saessak -s ssoSessionIdleTimeout=7200

# 이 장의 나머지는 기본값 30분에서 본다
kc update realms/saessak -s ssoSessionIdleTimeout=1800
```

그런데 두 시간으로 늘려서 편해지는 사람은 민지만이 아니다. 민지가 화면을 잠그지 않고 나갔다면, 그 자리에 앉은 사람도 두 시간 동안 민지로 일할 수 있다. 그래서 수명은 무엇이 걱정인지부터 정하고 고른다.

- 자리를 비운 화면이 걱정이면 `SSO Session Idle`을 줄인다. 여럿이 한 컴퓨터를 쓰는 사무실이 그렇다.
- 하루에 한 번은 본인인지 확인하고 싶으면 `SSO Session Max`를 일하는 시간에 맞춘다.
- 권한을 거둔 것이 빨리 먹혀야 하면 `Access Token Lifespan`을 줄인다. 그만큼 갱신이 잦아진다.

손댈 일이 있는 값과 26.8의 기본값은 다음과 같다. 위의 넷은 `Sessions` 탭에, 아래의 둘은 `Tokens` 탭에 있다.

| 콘솔의 이름 | 기본값 | 다 되면 |
|---|---|---|
| `SSO Session Idle` | 30분 | 로그인이 풀린다 |
| `SSO Session Max` | 10시간 | 로그인이 풀린다 |
| `Offline Session Idle` | 30일 | 오프라인 토큰이 끝난다 |
| `Login timeout` | 30분 | 로그인을 처음부터 다시 한다 |
| `Access Token Lifespan` | 5분 | 앱이 갱신한다 |
| `Client Login Timeout` | 1분 | 코드를 토큰으로 바꾸지 못한다 |

이름만 보고 헷갈리기 쉬운 것이 마지막 줄이다. 사람이 로그인하는 시간이 아니라 인가 코드의 수명이다. 사람에게 주어진 시간은 `Login timeout`이고, 로그인 화면을 띄워 놓고 30분이 지나면 처음부터 다시 해야 한다. 오프라인 토큰은 4절에서 다룬다.

관리자의 로그인에는 다른 값이 걸려 있다. `master` Realm은 액세스 토큰이 1분이다. 관리자 토큰을 받아 스크립트를 돌리다가 1분 만에 401을 만난다면 이 때문이다.

### 앱마다 다르게

수확일지는 다른 회사의 앱이라 토큰을 더 짧게 주고 싶다고 하자. `Clients`에서 `harvest-diary`를 열고 `Advanced` 탭의 `Advanced settings`로 내려가면 `Access Token Lifespan`, `Client Session Idle`, `Client Session Max`가 있다. 처음에는 모두 `Inherits from realm settings`로 되어 있어 Realm의 값을 따른다. 여기서 `Access Token Lifespan`을 1분으로 바꾸면 수확일지의 토큰만 1분짜리가 되고 새싹농장 웹의 토큰은 그대로 5분이다.

```bash
ID=$(kc get clients -r saessak -q clientId=harvest-diary --fields id --format csv --noquotes)
kc update clients/$ID -r saessak -s 'attributes."access.token.lifespan"=60'
```

`Client Session Idle`과 `Client Session Max`는 줄일 수만 있다. `Client Session Idle`에 두 시간을 적어 저장하면 400과 함께 "클라이언트 세션 유휴 제한 시간은 렐름의 SSO 세션 유휴 제한 시간을 초과할 수 없습니다"라고 나온다. `Access Token Lifespan`에는 이런 제한이 없어 Realm의 값보다 길게 적어도 저장된다. 1절에서 본 대로 유휴 시간보다 짧은지는 우리가 챙겨야 한다.

앱의 세션을 줄일 때 가장 흔한 오해는 비밀번호를 더 자주 물을 것이라는 기대다. 새싹농장 웹의 `Client Session Idle`을 3초로 줄이고 4초 뒤에 갱신하자 예상대로 400이 왔다. 그런데 앱이 브라우저를 Keycloak으로 보내자 로그인 화면은 나오지 않았고 곧바로 새 코드가 돌아왔다. 끝난 것은 앱 하나의 클라이언트 세션이고, 민지의 사용자 세션은 그대로 살아 있기 때문이다.

그러니 이 값으로는 "이 앱은 비밀번호를 자주 묻는다"를 만들 수 없다. 다시 묻게 하는 일은 수명이 아니라 요청이 맡는다. 앱이 로그인 요청에 `max_age`나 `prompt=login`을 적는 방법은 [OAuth 스터디 23장](/study/oauth/23-sso-logout)에, 중요한 화면에서만 한 번 더 확인하는 방법은 [16장](/study/keycloak/16-mfa-passkey) 6절에 있다.

클라이언트 세션은 앱마다 따로 있으므로 시계도 앱마다 따로 돈다. 준호가 새싹농장 웹만 40분째 쓰고 있으면 그사이 열어 보지 않은 수확일지의 리프레시 토큰은 이미 끝나 있다. 그래도 수확일지를 다시 열면 비밀번호 없이 들어간다. 새싹농장 웹이 갱신할 때마다 사용자 세션의 30분도 다시 시작됐기 때문이다.

## 3. 훔친 리프레시 토큰을 알아채기

갱신할 때마다 Keycloak은 새 리프레시 토큰을 함께 준다. 그러면 방금 쓴 옛 토큰은 어떻게 될까? 기본 설정에서는 그대로 통한다. 실습에서 같은 토큰을 두 번 냈더니 두 번 모두 200이 왔다. 누군가 이 토큰을 훔쳐 갔다면, 민지의 앱이 새것으로 갈아탄 뒤에도 도둑은 옛것으로 계속 새 액세스 토큰을 받아 간다.

옛 토큰을 한 번만 쓸 수 있게 하는 것이 리프레시 토큰 교체다. `Realm settings`의 `Tokens` 탭에서 `Revoke Refresh Token`을 켜고, 바로 아래에 나타나는 `Refresh Token Max Reuse`는 0으로 둔다.

```bash
kc update realms/saessak -s revokeRefreshToken=true -s refreshTokenMaxReuse=0
```

켠 다음 민지로 로그인해 한 번 갱신하고, 이미 쓴 토큰을 다시 내 보았다. 폼 본문은 파라미터마다 줄을 나눴다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Authorization: Basic ZmFybS13ZWI6ZmFybS13ZWItc2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=refresh_token
&refresh_token=eyJhbGciOiJIUzUxMiIs…
```

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{
  "error": "invalid_grant",
  "error_description": "Maximum allowed refresh token reuse exceeded"
}
```

일은 거절로 끝나지 않는다. 이 순간 Keycloak은 그 앱의 클라이언트 세션을 끊는다. 바로 앞에서 정상으로 받아 둔 새 토큰들이 어떻게 됐는지도 확인했다.

| 이어서 해 본 일 | 결과 |
|---|---|
| 새로 받은 리프레시 토큰으로 갱신 | 400, `Session doesn't have required client` |
| 새로 받은 액세스 토큰을 인트로스펙션으로 묻기 | `active: false` |
| 같은 로그인을 쓰던 수확일지의 갱신 | 200 |
| 브라우저로 새싹농장 웹을 다시 열기 | 로그인 화면 없이 들어간다 |

새 토큰까지 끊는 것은 Keycloak이 누가 도둑인지 모르기 때문이다. 같은 토큰이 두 번 왔다면 둘이 나눠 갖고 있다는 뜻인데, 먼저 온 쪽이 민지라는 보장이 없다. 그래서 둘 다 끊고 본인을 가려내는 일은 브라우저에 맡긴다. 끊긴 것은 클라이언트 세션뿐이고 사용자 세션은 남아 있으므로, 로그인 쿠키를 가진 민지의 브라우저는 앱을 다시 열기만 하면 이어진다. 쿠키가 없는 도둑은 거기서 막힌다.

도둑이 없는데도 이렇게 끊길 때가 있다. 같은 앱의 탭 두 개가 같은 리프레시 토큰으로 거의 동시에 갱신하거나, 앱이 응답을 받지 못해 같은 토큰을 다시 보내면 Keycloak에는 똑같이 두 번 쓴 것으로 보인다. 이런 경우를 봐주는 값이 `Refresh Token Max Reuse`다. 1로 올리면 같은 토큰을 두 번까지 받아 주지만, 도둑에게도 기회가 한 번 더 생긴다. 앱에서 갱신이 겹치지 않게 막는 방법은 [OAuth 스터디 16장](/study/oauth/16-token-protection)에 있다.

교체도 이 값도 Realm의 모든 앱에 함께 걸린다. 갱신이 자주 겹치는 앱 하나만 교체에서 빼고 싶어도 그럴 자리가 없다. [5장](/study/keycloak/05-clients)의 클라이언트 정책에 `suppress-refresh-token-rotation`이라는 실행기가 있어 그 일을 해 줄 것처럼 보이지만, 걸어 보니 새 리프레시 토큰만 나오지 않을 뿐 옛 토큰은 여전히 한 번만 통했다. 둘째 갱신은 같은 오류로 끝났다. 그러니 설정으로 빼려 하지 말고, 그 앱이 갱신을 한 번에 하나씩만 하게 고친다.

재사용이 걸릴 때마다 서버 로그에는 `REFRESH_TOKEN_ERROR`가 남고, `reason`에 위의 오류 문구가 적힌다. 이 기록으로 알림을 걸고, 울렸을 때 탭 둘의 실수인지 도둑인지 가리는 법은 [OAuth 스터디 25장](/study/oauth/25-observability)에 있다.

## 4. 브라우저를 닫아도, 사람이 없어도 이어지게

### 로그인 유지: 쿠키와 세션은 따로 끝난다

세션은 Keycloak 서버에 있는 기록이고, 브라우저에는 그 기록을 가리키는 쿠키가 있다. 지금까지는 서버 쪽만 보았으니 이번에는 민지가 로그인할 때 받은 쿠키를 보자. 긴 값은 줄였다.

```http
Set-Cookie: KEYCLOAK_IDENTITY=eyJhbGciOiJIUzUxMiIs…;Version=1;Path=/realms/saessak/;Secure;HttpOnly;SameSite=None
```

이 줄에는 언제까지 간직하라는 말이 없다. 그런 쿠키를 브라우저는 [창을 닫을 때 버린다](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies). 이전 탭을 되살리는 설정을 켠 브라우저라면 남을 수도 있다. 쿠키가 사라지면 서버에 세션이 멀쩡히 남아 있어도 찾아갈 단서가 없어서 로그인 화면이 나온다.

이것을 바꾸는 것이 로그인 화면의 "로그인 상태 유지"다. `Realm settings`의 `Login` 탭에서 `Remember me`를 켜면 로그인 화면에 이 칸이 생긴다. 고르고 로그인하면 같은 쿠키에 `Max-Age`가 붙는다.

```http
Set-Cookie: KEYCLOAK_IDENTITY=eyJhbGciOiJIUzUxMiIs…;Version=1;Path=/realms/saessak/;Max-Age=36000;Secure;HttpOnly;SameSite=None
```

36000초는 10시간이다. 그런데 여기까지만 하고 끝내면 "로그인 유지를 골랐는데도 풀린다"는 문의가 온다. 쿠키는 남지만 세션의 유휴 시간은 여전히 30분이기 때문이다.

![그냥 로그인, Remember me만 켬, 유휴 시간까지 늘림의 세 경우에 쿠키와 세션이 끝나는 때와 다시 열었을 때의 화면](/images/study-keycloak/10-cookie-session-light.png)
![그냥 로그인, Remember me만 켬, 유휴 시간까지 늘림의 세 경우에 쿠키와 세션이 끝나는 때와 다시 열었을 때의 화면](/images/study-keycloak/10-cookie-session-dark.png)

첫 줄은 세션이 있는데 쿠키가 없고, 가운데 줄의 한 시간 뒤에는 쿠키가 있는데 세션이 없다. 둘이 모두 살아 있어야 비밀번호 없이 들어간다. 며칠씩 이어 주려면 세션의 시간도 따로 늘려야 한다. `Remember me`를 켠 뒤 `Sessions` 탭으로 가면 칸이 두 개 늘어나 있다.

![Sessions 탭에 SSO Session Idle Remember Me와 SSO Session Max Remember Me 칸이 더해진 화면](/images/study-keycloak/10-remember-me-light.png)
![Sessions 탭에 SSO Session Idle Remember Me와 SSO Session Max Remember Me 칸이 더해진 화면](/images/study-keycloak/10-remember-me-dark.png)

아래 두 칸은 로그인 유지를 고른 세션에만 걸리고, 0으로 두면 위의 값을 따른다. 화면처럼 14일과 30일을 적자 쿠키의 `Max-Age`는 30일로, 리프레시 토큰의 수명은 14일로 늘어났다. 고르지 않고 로그인한 사람은 그대로 30분과 10시간이다.

```bash
kc update realms/saessak -s rememberMe=true \
  -s ssoSessionIdleTimeoutRememberMe=1209600 -s ssoSessionMaxLifespanRememberMe=2592000
```

나중에 `Remember me`를 끄면 로그인 유지를 고른 세션들은 남은 시간과 상관없이 그 자리에서 무효가 된다.

### 오프라인 토큰: 사람이 없는 동안에도

수확일지가 새벽마다 민지의 작업 기록을 가져와 일지를 만든다고 하자. 그 시각에 민지는 자고 있고 세션은 어제저녁에 끝났다. 리프레시 토큰도 세션에 딸린 것이라 함께 끝났다. 이럴 때 쓰는 것이 **오프라인 토큰**이다. 로그인 세션에서 떨어져 따로 사는 리프레시 토큰으로, 앱이 요청의 `scope`에 `offline_access`를 적으면 리프레시 토큰이 올 자리에 대신 온다.

응답을 받아 보면 두 군데가 다르다. `refresh_expires_in`이 1800이 아니라 2592000, 곧 30일이다. 토큰을 풀어 보면 `typ`에 `Refresh`가 아니라 `Offline`이라고 적혀 있다. 이 30일도 유휴 시간이라, 그 안에 한 번 갱신하면 다시 30일이 된다. 하루에 한 번 도는 일이라면 끝나지 않는 셈이다.

로그인 세션과 떨어져 있어도 Keycloak에는 기록이 남는다. 오프라인 토큰을 내줄 때 로그인 세션과 따로 적어 두는 이 기록을 **오프라인 세션**이라고 한다. 그래서 같은 일을 해도 어느 쪽 기록까지 지우느냐에 따라 결과가 갈린다. 민지가 두 앱에 로그인한 뒤 여러 일을 해 보았다.

| 한 일 | 보통 리프레시 토큰 | 오프라인 토큰 |
|---|---|---|
| 민지가 로그아웃한다 | 끝난다 | 통한다 |
| 관리자가 민지의 비밀번호를 바꾼다 | 통한다 | 통한다 |
| 관리자가 민지의 세션을 모두 끊는다 | 끝난다 | 끝난다 |

민지의 로그아웃은 로그인 세션만 끝내고, 관리자의 끊기는 오프라인 세션까지 지운다.

오래가는 것이 이 토큰의 쓸모이자 위험이다. 새어 나가도 민지가 로그아웃하는 것으로는 막히지 않는다. 그래서 사람이 없는 동안 바로 그 사람의 자료가 필요한 앱에만 준다. 웹의 로그인을 오래 이어 주려는 것이라면 앞에서 본 `Remember me`가 맞고, 특정한 사용자의 일이 아닌 배치라면 [6장](/study/keycloak/06-service-account)의 서비스 계정이 맞다. 휴대폰 앱의 로그인을 몇 주씩 이어 가는 데도 쓴다. 이때 `Remember me`와 오프라인 토큰 가운데 무엇이 맞는지는 [OAuth 스터디 18장](/study/oauth/18-mobile-app)에서 견준다.

처음에는 어느 앱이든 이 토큰을 받을 수 있다. 앱마다 `offline_access` 스코프가 `Optional`로 붙어 있고, 이 스코프에 매달린 같은 이름의 역할은 [8장](/study/keycloak/08-roles-groups)의 기본 역할에 들어 있어 모든 사용자가 갖고 있어서다. 스코프와 역할 가운데 하나라도 없으면 토큰은 나오지 않는다. 필요 없는 앱에서는 `Client scopes` 탭에서 이 스코프를 떼어 둔다.

이미 나간 것을 거두는 길은 셋이다. 사용자는 계정 콘솔의 애플리케이션 화면에서 그 앱의 액세스를 제거한다. 관리자는 `Users`에서 사용자를 열어 `Consents` 탭에서 거둔다. 앱도 스스로 폐기할 수 있다. 셋 가운데 무엇을 하든 다음 갱신은 400과 `Offline user session not found`로 거절된다.

처음 로그인할 때부터 `offline_access`를 적으면 알아 둘 일이 하나 있다. 26.1부터 이때는 오프라인 세션만 생기고 [보통 세션은 만들어지지 않는다](https://www.keycloak.org/docs/latest/upgrading/index.html#offline-access-removes-the-associated-online-session-if-the-offline_scope-is-requested-in-the-initial-exchange). 쿠키도 없으므로 같은 브라우저로 다른 앱을 열면 로그인 화면이 또 나온다. 한 번 로그인으로 여러 앱을 쓰게 하려면 보통 로그인을 먼저 하고, 오프라인 토큰은 필요한 때에 따로 요청한다.

## 5. 로그아웃

민지가 새싹농장 웹에서 로그아웃을 눌렀다. 이 단추 뒤에서 앱이 무엇을 하느냐에 따라 끝나는 범위가 다르다. 앱이 할 수 있는 일을 하나씩 해 보고, 앱을 다시 열었을 때 어떻게 되는지 보았다.

| 앱이 한 일 | 사용자 세션 | 다시 열면 |
|---|---|---|
| 앱의 세션만 지운다 | 남는다 | 바로 들어간다 |
| 액세스 토큰을 폐기한다 | 남는다 | 바로 들어간다 |
| 리프레시 토큰을 폐기한다(다른 앱이 남음) | 남는다 | 바로 들어간다 |
| 리프레시 토큰을 폐기한다(마지막 앱) | 끝난다 | 로그인 화면 |
| 브라우저를 로그아웃 주소로 보낸다 | 끝난다 | 로그인 화면 |

셋째와 넷째 줄이 함정이다. 리프레시 토큰을 폐기하면 그 앱의 클라이언트 세션이 끝난다. 같은 로그인을 쓰는 다른 앱이 있으면 사용자 세션은 남고, 그 앱이 마지막이었다면 사용자 세션까지 함께 끝난다. 그래서 앱을 하나만 붙여 놓고 시험하면 폐기만으로 로그아웃이 되는 것처럼 보인다. 둘째 앱을 붙인 날부터 "로그아웃했는데 단추를 누르니 그냥 들어가진다"는 문의가 시작된다.

표에 없는 것이 하나 있다. 다섯 줄 어느 것을 해도 이미 나간 액세스 토큰은, 서명과 만료만 보는 API에서 만료될 때까지 통한다. 기본값이면 길어야 5분이고, 이 틈은 6절에서 다시 본다.

앱이 몇이든 로그인을 끝내려면 마지막 줄처럼 브라우저를 Keycloak의 로그아웃 주소로 보낸다. 응답은 필요한 줄만 남겼다.

```http
GET /realms/saessak/protocol/openid-connect/logout
  ?id_token_hint=eyJhbGciOiJSUzI1NiIs…
  &post_logout_redirect_uri=http%3A%2F%2Flocalhost%3A8090%2Fbye
  &state=xyz HTTP/1.1
Host: localhost:8180
```

```http
HTTP/1.1 302 Found
Location: http://localhost:8090/bye?state=xyz
Set-Cookie: KEYCLOAK_IDENTITY=;Version=1;Path=/realms/saessak/;Max-Age=0
```

`id_token_hint`에는 로그인할 때 받은 ID 토큰을 넣는다. 이 값이 없으면 누가 시킨 로그아웃인지 알 수 없어서 "로그아웃하시겠습니까?"라는 화면이 먼저 나온다. 돌아갈 주소는 클라이언트의 `Valid post logout redirect URIs`에 있어야 하고, 없는 주소를 적으면 400과 "잘못된 리디렉션 URI" 화면이 나온다. 실습의 `farm-web`에는 여기에 `+`가 적혀 있다. redirect URI에 등록한 목록을 그대로 쓴다는 뜻이다.

### 다른 앱에 알리기

사용자 세션이 끝나면 같은 로그인을 쓰던 수확일지의 갱신도 그 순간부터 거절된다. 따로 설정한 것이 없어도 그렇다. 하지만 수확일지의 화면은 여전히 로그인돼 있다. 수확일지는 자기 서버의 세션으로 민지를 기억하고 있어서, Keycloak에서 무슨 일이 있었는지는 다음 갱신 때에야 안다.

바로 알리려면 `Clients`에서 `harvest-diary`를 열고 `Settings` 탭 아래쪽 `Logout settings`의 `Backchannel logout URL`에 수확일지 서버의 주소를 적는다. 콘솔에서 직접 만든 클라이언트라면 이 칸이 보이지 않을 수 있다. 브라우저를 거쳐 알리는 `Front channel logout`이 켜진 채로 만들어지기 때문이고, 그것을 끄면 칸이 나온다.

주소를 적어 두면 누군가 로그아웃할 때 Keycloak이 그 주소로 `logout_token`을 보낸다. 실습에서 받은 것을 풀면 이렇다.

```json
{
  "iss": "http://localhost:8180/realms/saessak",
  "aud": "harvest-diary",
  "sub": "14d5e3f2-5f4e-4b95-9d8d-135778e13225",
  "sid": "NZhbjPq0mzeXHCja3VsWOFoW",
  "iat": 1797903670,
  "exp": 1797903790,
  "typ": "Logout",
  "events": { "http://schemas.openid.net/event/backchannel-logout": {} }
}
```

수확일지는 서명과 `aud`를 확인한 다음, `sid`가 같은 자기 세션을 찾아 지운다. `sid`는 로그인할 때 받은 ID 토큰에도 들어 있던 값이라 미리 적어 두면 찾을 수 있다. 수확일지 서버가 꺼져 있어 받지 못하면 Keycloak은 로그에 `Logout for client 'harvest-diary' failed`를 남기고 로그아웃을 그대로 마친다.

이 알림에만 기대면 놓치는 때가 있다. 유휴 시간이 다 되어 저절로 끝난 세션에는 알림이 가지 않았다. Keycloak은 끝난 세션을 조용히 지울 뿐이다. 그래서 앱은 갱신이 거절됐을 때도 자기 세션을 지우도록 만들어 둔다.

두 방식이 어떻게 다르고 규격이 어떤 순서를 정해 두었는지는 [OAuth 스터디 23장](/study/oauth/23-sso-logout)에 있다.

## 6. 급할 때 모두 끊기

이제 휴대폰을 잃어버린 준호의 차례다. 준호가 다른 기기로 계정 콘솔을 열 수 있으면 기기 활동 화면에서 "모든 기기에서 로그아웃"을 누르면 된다. 열 수 없으면 전화를 받은 소라가 대신 한다. [8장](/study/keycloak/08-roles-groups)에서 `saessak`의 `sora`에게는 보는 권한만 남겼으므로, 이때는 `master`의 관리자 계정으로 들어온다. `Users`에서 준호를 열고 `Sessions` 탭의 `Logout all sessions`를 누르면 된다. 어느 쪽이든 오프라인 토큰까지 함께 끊긴다.

비밀번호를 바꾸는 것으로 대신하면 안 된다. 4절에서 보았듯이 관리자가 비밀번호를 바꿔도 이미 나간 리프레시 토큰은 그대로 통한다. 새 비밀번호는 다음 로그인을 막을 뿐이고, 휴대폰의 앱은 이미 로그인돼 있다. 준호가 스스로 바꿀 때도 비밀번호를 정하는 화면의 "다른 기기에서 로그아웃" 칸을 골라야 끊긴다. 이 칸은 [26.3부터](https://www.keycloak.org/docs/latest/upgrading/index.html#signing-out-from-other-devices-now-disabled-by-default) 꺼진 채로 나와서 그냥 지나치기 쉽다.

한 사람의 일이 아니라면 도구도 커져야 한다. 관리자가 쓸 수 있는 방법을 범위가 좁은 것부터 늘어놓으면 다음과 같다. 네 가지를 모두 실습 서버에서 해 보고 세 곳을 확인했다.

| 한 일 | 로그인과 갱신 | Keycloak에 묻는 API | 스스로 확인하는 API |
|---|---|---|---|
| 한 사람의 세션 지우기 | 그 사람만 끊긴다 | 바로 거절 | 만료까지 통한다 |
| 모든 세션 지우기 | 모두 끊긴다 | 바로 거절 | 만료까지 통한다 |
| `Not before` 밀기 | 그 시각 전의 것만 끊긴다 | 바로 거절 | 만료까지 통한다 |
| 옛 서명 키 끄기 | 그대로다 | 바로 거절 | 키를 다시 받으면 거절 |

맨 오른쪽 열은 도구를 무엇으로 고르든 남는 틈이다. 세션을 지워도 이미 나간 액세스 토큰에는 아무것도 새로 적히지 않으므로, 서명과 만료 시각을 보고 스스로 판단하는 API는 그 토큰을 만료될 때까지 받아 준다. 기본값이라면 길어야 5분이다. 액세스 토큰을 한 시간으로 늘려 둔 곳에서는 사고가 났을 때 이 틈도 한 시간이 된다.

### 세션 지우기와 Not before

`Sessions` 메뉴를 열고 오른쪽 위 `Action`에서 `Sign out all active sessions`를 고르면 모든 사람의 세션과 오프라인 세션이 지워진다. 한 사람을 끊을 때는 `Backchannel logout URL`을 등록한 앱에 알림이 갔지만, 모두 끊을 때는 가지 않았다.

같은 `Action` 안에 `Revocation`이 있다. 누르면 `Not Before`라는 시각을 정하는 창이 뜬다. Keycloak은 이 시각보다 먼저 나간 토큰과 쿠키를 받지 않는다.

![Not Before의 값과 Set to now, Clear, Push 단추가 있는 Revocation 창](/images/study-keycloak/10-revocation-light.png)
![Not Before의 값과 Set to now, Clear, Push 단추가 있는 Revocation 창](/images/study-keycloak/10-revocation-dark.png)

`Set to now`를 누르면 지금까지 나간 것이 모두 무효가 된다. 모든 세션 지우기가 이 일까지 함께 해 주므로, 모두 끊을 때는 앞의 단추 하나로 충분하다. `Not Before`를 따로 쓰는 때는 시각을 고르고 싶을 때다. 어제 15시까지의 로그 파일이 새어 나갔다면 그 뒤에 로그인한 사람까지 끊을 필요는 없다. 콘솔에서는 지금으로만 밀 수 있어서, 시각을 고르려면 명령으로 적는다.

```bash
kc update realms/saessak -s notBefore=1797832800      # 2026-12-21 15:00(한국 시각)
```

이 방법은 세션을 지우지 않고 선만 긋는다. 그래서 사고가 정리됐다고 `Clear`를 누르면 그 전의 토큰과 쿠키가 모두 되살아난다. 실습에서도 0으로 되돌리자 거절되던 갱신이 다시 200이 됐다. 그은 선은 그대로 둔다. 새로 로그인한 사람에게는 아무 영향이 없다. 옆의 `Push`는 옛 Keycloak 어댑터를 쓰는 앱에 이 시각을 보내는 단추라, 표준 라이브러리로 붙인 앱에는 쓸 일이 없다.

### 키 바꾸기

서명 키가 새어 나갔다면 앞의 방법으로는 막지 못한다. 키를 가진 사람은 방금 나온 것처럼 보이는 토큰을 얼마든지 새로 만들 수 있어서, 세션을 지우는 일도 시각을 긋는 일도 소용이 없다. 이때는 키를 바꾸고 옛 키를 바로 끈다.

`Realm settings`의 `Keys` 탭에서 `Providers`로 들어가 `Add provider`를 누르고 `rsa-generated`를 고른다. 새 키의 `Priority`를 옛 키의 100보다 크게, 이를테면 200으로 적으면 그때부터 나가는 토큰은 새 키로 서명된다. 이어서 옛 키의 `Enabled`를 끄면 Keycloak이 공개하는 키 목록에서 옛 키가 빠진다. API가 이 목록을 다시 받는 순간부터 옛 키로 만든 토큰은 어디서도 통하지 않는다. API가 언제 목록을 다시 받는지, 그때까지 기다릴 수 없으면 어떻게 하는지는 [OAuth 스터디 14장](/study/oauth/14-discovery-jwks-userinfo)에서 다룬다.

그런데 실습에서 이렇게 해도 로그인은 풀리지 않았고 갱신도 그대로 됐다. 키가 한 벌이 아니기 때문이다. 액세스 토큰과 ID 토큰은 RS256 키로 서명하고, Keycloak만 읽는 리프레시 토큰과 로그인 쿠키는 HS512 키로 서명한다. 데이터베이스나 백업 파일이 통째로 새어 나갔다면 둘 다 샌 것이므로 `hmac-generated` 키도 함께 바꾼다. 옛 HS512 키를 끄자 모든 갱신이 `Invalid refresh token`으로 거절되고 모두에게 로그인 화면이 나왔다.

키는 사고가 없어도 가끔 바꾼다. 평소에는 아무도 끊기지 않게 하는 것이 목표라서 순서가 다르다.

![평소에는 새 키를 더하고 기다렸다가 서명을 맡긴 뒤 옛 키를 지우고, 급할 때는 새 키를 더하면서 옛 키를 바로 끄는 두 시간표](/images/study-keycloak/10-key-rotation-light.png)
![평소에는 새 키를 더하고 기다렸다가 서명을 맡긴 뒤 옛 키를 지우고, 급할 때는 새 키를 더하면서 옛 키를 바로 끄는 두 시간표](/images/study-keycloak/10-key-rotation-dark.png)

평소에는 두 번 기다린다. 먼저 새 키의 `Priority`를 100보다 낮게, 이를테면 50으로 적어 더한다. 공개하는 키 목록에는 새 키가 실리지만 서명은 아직 옛 키가 한다. API들이 목록을 다시 받을 만큼 기다렸다가 200으로 올리면 그때부터 새 키가 서명하고, 옛 키는 확인용으로 남는다. 옛 키로 서명한 토큰은 수명이 끝날 때까지 통하고, 모두 사라진 뒤에 옛 키를 지우면 끊긴 사람이 없다. 이 두 번째 기다림은 그 키로 서명한 것 가운데 가장 오래 사는 것이 정한다. RS256 키로 서명한 액세스 토큰은 5분이면 끝나지만, HS512 키로 서명한 오프라인 토큰은 30일을 산다. [공식 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#rotating-keys)는 3개월에서 6개월마다 새 키를 만들고, 옛 키는 한두 달 뒤에 지우라고 권한다.

### 사용자를 끄거나 지우면

준호가 농장을 그만두어 소라가 준호의 계정을 끈다고 하자. 이것도 `master`의 관리자 계정으로 하는 일이고, `Users`에서 준호를 열어 오른쪽 위의 `Enabled`를 끄면 된다. 그러면 준호가 이미 받아 둔 토큰과 열어 둔 브라우저는 어떻게 될까? 껐을 때와 지웠을 때를 모두 확인했다.

| 확인한 것 | 껐을 때 | 지웠을 때 |
|---|---|---|
| 토큰 갱신 | 400, `User disabled` | 400, `Session not active` |
| 브라우저로 앱 열기 | 로그인 화면 | 로그인 화면 |
| 액세스 토큰을 Keycloak에 묻기 | 거절 | 거절 |
| 액세스 토큰을 스스로 확인하기 | 만료까지 통한다 | 만료까지 통한다 |
| 세션 기록 | 남는다 | 함께 지워진다 |

위의 네 줄은 같고 마지막 줄만 다르다. 이 차이는 계정을 다시 켤 때 드러난다. 준호의 휴대폰이 도난당해 계정을 잠시 껐다가 며칠 뒤에 다시 켰다고 하자. 휴대폰의 앱이 4절의 오프라인 토큰을 받아 두었다면 그 토큰은 아직 수명이 남아 있다. 세션 기록도 그대로 있으므로 계정을 켜는 순간 되살아난다. 도둑의 손에 있는 토큰도 마찬가지다. 실습에서 계정을 껐다 켜자 끄기 전에 받은 토큰으로 한 갱신이 200이었다.

그래서 계정을 끄는 일과 세션을 끊는 일은 한 벌로 한다.

```bash
ID=$(kc get users -r saessak -q username=junho -q exact=true --fields id --format csv --noquotes)
kc update users/$ID -r saessak -s enabled=false
kc create users/$ID/logout -r saessak -s realm=saessak -s user=$ID
```

이렇게 하고 나서 다시 켰을 때는 옛 리프레시 토큰이 `Session not active`로, 오프라인 토큰은 `Offline user session not found`로 거절됐다.

::: warning 실험이 끝났으면 되돌린다
뒤의 장은 8장에서 만든 그룹과 역할을 이어 쓴다. 그러니 Realm을 통째로 다시 만들지 않고 이 장에서 바꾼 것만 되돌린다. `Not before`로 그은 선과 새로 만든 키는 그대로 두어도 된다.

```bash
JUNHO=$(kc get users -r saessak -q username=junho -q exact=true --fields id --format csv --noquotes)
DIARY=$(kc get clients -r saessak -q clientId=harvest-diary --fields id --format csv --noquotes)
kc update users/$JUNHO -r saessak -s enabled=true
kc update clients/$DIARY -r saessak -s 'attributes."access.token.lifespan"='
kc update realms/saessak -s revokeRefreshToken=false -s rememberMe=false \
  -s ssoSessionIdleTimeoutRememberMe=0 -s ssoSessionMaxLifespanRememberMe=0
```
:::

::: tip 핵심 정리
- 로그인은 유휴 시간 30분과 최대 시간 10시간 가운데 먼저 오는 쪽에서 끝난다. 유휴 시간은 앱이 갱신하거나 다른 앱을 열 때만 다시 시작되므로, 액세스 토큰의 수명은 유휴 시간보다 넉넉히 짧아야 한다.
- 앱의 세션만 줄여서는 비밀번호를 다시 묻게 할 수 없다. 사용자 세션이 살아 있으면 화면 없이 새 토큰이 나온다.
- 쿠키와 세션은 따로 끝난다. `Remember me`를 켰으면 세션의 유휴 시간과 최대 시간도 함께 늘린다. 오프라인 토큰은 로그아웃해도 남으므로 사람이 없는 동안 그 사람의 자료가 필요한 앱에만 준다.
- 리프레시 토큰을 폐기하는 것은 로그아웃이 아니다. 브라우저를 로그아웃 주소로 보내야 다른 앱이 남아 있어도 로그인이 끝난다.
- 세션 지우기, `Not before`, 키 교체는 범위가 다르다. 어느 것을 골라도 스스로 확인하는 API에는 이미 나간 액세스 토큰이 한동안 통한다. 계정을 끌 때는 세션도 함께 끊는다.
:::

::: details 확인 문제
1. 새싹농장이 갱신을 줄이려고 액세스 토큰을 한 시간으로 늘렸다. 그날부터 "자리를 비운 적이 없는데 로그인이 풀린다"는 문의가 온다. 까닭은 무엇이고 어떻게 고치는가?
2. 새싹농장 웹의 로그아웃 단추는 앱의 세션을 지우고 리프레시 토큰을 폐기한다. 개발할 때는 로그아웃 뒤에 로그인 화면이 잘 나왔다. 그런데 수확일지를 함께 쓰는 민지는 로그아웃해도 바로 다시 들어가진다고 한다. 왜 그런가?
3. 어제 15시까지의 접근 로그가 밖으로 새어 나갔고, 거기에 리프레시 토큰이 섞여 있었다. 서명 키는 안전하다. 무엇을 하고, 무엇은 하지 않아도 되는가?

**답 가이드**
1. 앱이 한 시간 동안 갱신하러 오지 않으니 Keycloak은 30분 동안 소식이 없는 것으로 보고 세션을 끝냈다. 액세스 토큰의 수명을 유휴 시간보다 넉넉히 짧게 되돌린다. 갱신 횟수가 정말 문제라면 유휴 시간도 함께 늘리되, 자리를 비운 화면이 열려 있는 시간도 길어진다는 것을 따져 본다.
2. 개발할 때는 그 로그인을 쓰는 앱이 새싹농장 웹 하나뿐이어서, 리프레시 토큰을 폐기하자 사용자 세션까지 끝났다. 민지에게는 수확일지가 남아 있어 사용자 세션이 살아 있다. 로그아웃할 때 브라우저를 Keycloak의 로그아웃 주소로 보내도록 고친다.
3. `Not before`를 어제 15시로 민다. 그 전에 나간 리프레시 토큰과 오프라인 토큰이 모두 거절되고, 그 뒤에 로그인한 사람은 끊기지 않는다. 키가 새지 않았으므로 키를 바꿀 필요는 없다. 정리된 뒤에도 `Clear`를 누르지 않는다. 누르면 새어 나간 토큰이 다시 통한다.
:::

## 다음 챕터

[11장](/study/keycloak/11-authorization-services)에서는 "준호는 3번 밭만 고칠 수 있다"처럼 역할로는 적을 수 없는 요구를 Keycloak에 옮겨 적고, API가 그 판단을 물어보게 만든다.
