---
title: "로그인 한 번으로 보는 핵심 개념"
description: "민지가 로그인해 토큰을 받기까지 Keycloak 안에서 일어나는 일을 따라가며 Realm, 클라이언트, 인증 흐름, 세션, 매퍼가 맡은 일을 익힌다."
date: 2026-12-22
tags: [Keycloak, Realm, 세션, 토큰]
prev: /study/keycloak/02-quickstart
next: /study/keycloak/04-realm-organizations
---

# 로그인 한 번으로 보는 핵심 개념

::: info 학습 목표
- 로그인 요청이 토큰이 되기까지 Keycloak 안에서 거치는 부품을 순서대로 설명할 수 있다.
- 토큰에 적힌 값을 보고 어느 설정이 그 값을 넣었는지 찾을 수 있다.
- 사용자 세션과 클라이언트 세션의 차이를 설명할 수 있다.
- 새 요구가 들어왔을 때 관리 콘솔의 어느 메뉴부터 열어야 할지 고를 수 있다.
:::

::: tip 시작하기 전에
[2장](/study/keycloak/02-quickstart)에서 띄운 Keycloak을 그대로 쓴다. 로그인할 때 브라우저와 앱 사이에 오가는 요청은 [OAuth 스터디 6장](/study/oauth/06-authorization-code-flow)에 있다.
:::

2장에서 민지로 로그인해 토큰을 받았다. 화면에 넣은 것은 아이디와 비밀번호뿐인데, 받은 토큰에는 이메일과 역할이 들어 있고 어느 API에 쓸 수 있는지까지 적혀 있었다. 이 값들은 어디서 왔을까? 로그인 요청이 토큰이 되기까지 Keycloak이 한 일을 따라가 보면 답이 나오고, 관리 콘솔의 메뉴가 왜 그렇게 나뉘어 있는지도 함께 보인다.

## 1. 로그인 한 번을 따라가기

민지가 새싹농장 웹에서 로그인을 누르면 브라우저는 다음 주소로 간다. 읽기 쉽게 줄을 나눴다.

```http
GET /realms/saessak/protocol/openid-connect/auth
  ?client_id=farm-web
  &redirect_uri=http%3A%2F%2Flocalhost%3A8090%2Flogin%2Foauth2%2Fcode%2Fkeycloak
  &response_type=code
  &scope=openid%20fields.read
  &state=YkQkUg07ISnpi72Yjkf67Q HTTP/1.1
Host: localhost:8180
```

Keycloak은 이 주소를 앞에서부터 읽는다. `/realms/saessak`을 보고 어느 구역의 일인지 정한다. 이 구역이 Realm이다. 그다음 `client_id`를 보고 그 Realm에 등록된 앱 가운데 누가 보낸 요청인지 찾아, 돌아갈 주소가 등록해 둔 것과 같은지 확인한다.

요청에 문제가 없으면 사람을 확인할 차례다. 무엇을 어떤 순서로 물을지는 인증 흐름에 적혀 있다. 민지는 아이디와 비밀번호를 넣었고, 일회용 번호(OTP)를 등록해 두었다면 그것도 물었을 것이다. 확인이 끝나면 Keycloak은 "민지가 로그인했다"는 사실을 세션으로 적어 두고, 브라우저에 그 세션을 가리키는 쿠키를 심는다.

이제 새싹농장 웹이 인가 코드를 들고 토큰을 받으러 온다. Keycloak은 맨 처음 로그인 요청에 적혀 있던 스코프를 보고 민지의 정보에서 담을 값을 고른다. 이메일을 담을지, 역할을 담을지, 어느 API가 받을 토큰이라고 적을지가 여기서 정해진다. 마지막으로 `saessak` Realm의 키로 서명해 내준다.

![로그인 요청이 Realm, 클라이언트, 인증 흐름, 세션, 매퍼, 서명 키를 거쳐 토큰이 되는 순서](/images/study-keycloak/03-login-journey-light.png)
![로그인 요청이 Realm, 클라이언트, 인증 흐름, 세션, 매퍼, 서명 키를 거쳐 토큰이 되는 순서](/images/study-keycloak/03-login-journey-dark.png)

부품은 저마다 질문 하나에 답한다. 관리 콘솔의 왼쪽 메뉴도 대체로 이 질문을 따라 나뉘어 있다.

| 질문 | 답하는 부품 | 관리 콘솔의 메뉴 |
|---|---|---|
| 어느 구역의 일인가 | Realm | `Realm settings` |
| 어느 앱의 요청인가 | 클라이언트 | `Clients` |
| 누구인가 | 사용자, 그룹, 역할 | `Users`, `Groups`, `Realm roles` |
| 무엇을 어떤 순서로 확인하나 | 인증 흐름 | `Authentication` |
| 로그인한 사실을 어디에 적나 | 세션 | `Sessions` |
| 토큰에 무엇을 담나 | 클라이언트 스코프와 매퍼 | `Client scopes` |

문제가 생겼을 때도 이 순서를 거꾸로 짚으면 된다. 로그인 화면조차 뜨지 않았으면 Realm이나 클라이언트를 보고, 로그인은 됐는데 토큰에 값이 빠졌으면 클라이언트 스코프를 본다.

## 2. Realm: 모든 것이 들어 있는 구역

건물 하나를 층마다 다른 회사가 쓴다고 하자. 건물은 하나지만 출입 명부도, 출입증도, 열쇠도 층마다 따로다. 3층의 출입증으로 5층 문은 열리지 않는다. Keycloak에서 건물이 서버라면 층에 해당하는 것이 **Realm**이다.

Realm 안에는 사용자와 그룹과 역할, 클라이언트, 인증 흐름, 세션, 서명 키가 모두 들어 있다. 두 Realm에 똑같이 `minji`라는 사용자가 있어도 둘은 아무 상관 없는 사람이다. 서명 키도 달라서, 한 Realm에서 받은 토큰을 다른 Realm의 앱에 내밀면 서명을 확인하는 단계에서 거절된다.

![Keycloak 서버 하나 안에서 master Realm이 saessak Realm을 관리하고, saessak 안에 사용자와 클라이언트와 키가 들어 있는 모습](/images/study-keycloak/03-realm-map-light.png)
![Keycloak 서버 하나 안에서 master Realm이 saessak Realm을 관리하고, saessak 안에 사용자와 클라이언트와 키가 들어 있는 모습](/images/study-keycloak/03-realm-map-dark.png)

Keycloak을 처음 띄우면 `master`라는 Realm이 이미 있다. 건물로 치면 관리 사무소다. 여기 있는 사람은 다른 Realm을 만들고 고칠 수 있으므로, 서비스를 쓰는 사용자는 절대 두지 않는다. 새싹농장의 사용자와 앱이 모두 `saessak` Realm에 있는 까닭이다.

토큰의 `iss`에는 토큰을 만든 Realm의 주소가 적힌다. 실습에서는 `http://localhost:8180/realms/saessak`이다. API는 이 주소를 보고 자기가 믿는 Realm에서 온 토큰인지 가려낸다.

Realm을 언제 나누고 언제 하나로 쓰는지는 [4장](/study/keycloak/04-realm-organizations)에서 다룬다.

## 3. 클라이언트와 사용자

로그인을 부탁하는 쪽이 클라이언트이고, 로그인하는 쪽이 사용자다. 둘 다 Realm에 등록돼 있어야 Keycloak이 알아본다.

### 클라이언트는 앱마다 하나

앱은 저마다 돌아갈 주소가 다르고, 비밀을 지킬 수 있는지도 다르다. 그래서 앱마다 클라이언트를 따로 만든다. 실습 Realm에는 여섯을 등록했다.

| 클라이언트 | 무엇 | 로그인하는 사람 |
|---|---|---|
| `farm-web` | 서버에서 도는 웹 앱 | 있다 |
| `farm-app` | 휴대폰 앱 | 있다 |
| `harvest-diary` | 다른 회사가 만든 수확일지 | 있다. 동의도 묻는다 |
| `tractor-terminal` | 키보드가 없는 단말기 | 있다. 다른 기기에서 로그인한다 |
| `field-batch` | 새벽에 도는 배치 | 없다 |
| `farm-api` | 토큰을 받는 API | 없다 |

`farm-api`는 로그인 화면을 쓰지 않는데도 등록돼 있다. 토큰에는 "이 토큰은 누가 받을 것인가"를 적는 `aud` 칸이 있고, 거기에 적을 이름이 필요하기 때문이다. API가 Keycloak에 토큰이 아직 유효한지 물어볼 때 자기가 누구인지 밝히는 데도 쓴다.

콘솔의 `Clients`를 열면 직접 만들지 않은 `account`, `admin-cli`, `realm-management` 같은 이름도 보인다. Keycloak이 자기 기능을 위해 Realm마다 만들어 두는 것으로, 무엇에 쓰는지는 [5장](/study/keycloak/05-clients)에서 정리한다.

### 사용자는 사람, 때로는 앱

사용자에는 이름과 이메일 같은 속성, 비밀번호 같은 자격 증명, 그리고 역할과 그룹이 딸려 있다. **자격 증명**(credential)은 본인임을 보이는 데 쓰는 것을 통틀어 부르는 말이다. 비밀번호, OTP, Passkey가 모두 자격 증명이고, 한 사람이 여럿을 가질 수 있다.

비밀번호는 원래 글자로 저장되지 않는다. 관리 콘솔에서 하는 일은 HTTP 요청으로도 할 수 있고, 이 길을 Admin API라고 부른다([27장](/study/keycloak/27-admin-api)). 이것으로 민지의 자격 증명을 꺼내 보면 어떤 방식으로 해시했는지만 나온다.

```json
{
  "type": "password",
  "credentialData": "{\"hashIterations\":5,\"algorithm\":\"argon2\", … }"
}
```

배치처럼 사람이 없는 앱도 역할을 받아야 할 때가 있다. 그래서 Keycloak은 `field-batch`에 서비스 계정을 켜면 `service-account-field-batch`라는 사용자를 하나 만든다. 사람과 똑같이 역할을 붙일 수 있고, 로그인 화면에는 쓸 수 없는 사용자다. [6장](/study/keycloak/06-service-account)에서 쓴다.

## 4. 인증 흐름: 로그인 화면 뒤의 순서

로그인 화면은 늘 같아 보이지만 뒤에서는 여러 단계를 차례로 확인한다. 그 순서를 적어 둔 것이 **인증 흐름**(Authentication Flow)이다. 브라우저 로그인에 쓰는 기본 흐름을 콘솔의 `Authentication`에서 열면 다음과 같이 생겼다. 꺼져 있는 단계와 `Organization`의 안쪽은 뺐다.

```text
Cookie                             Alternative
Identity Provider Redirector       Alternative
Organization                       Alternative
forms                              Alternative
  Username Password Form           Required
  Browser - Conditional 2FA        Conditional
    Condition - user configured    Required
    Condition - credential         Required
    OTP Form                       Alternative
```

한 줄이 실행 단계 하나이고, 오른쪽은 그 단계를 꼭 통과해야 하는지를 정한다. 바깥쪽 네 줄은 모두 `Alternative`라서 하나만 통과해도 로그인이 끝난다.

위에서부터 보자. 브라우저에 유효한 Keycloak 쿠키가 있으면 `Cookie`에서 바로 끝난다. 이미 로그인한 사람이 다른 앱을 열었을 때 비밀번호를 다시 묻지 않는 까닭이 이 한 줄이다. 쿠키가 없으면 다음 줄로 내려간다. 그다음 둘은 바깥의 로그인 서버나 Organizations를 쓸 때만 나서므로 그냥 지나가고, `forms`에서 아이디와 비밀번호를 묻는다. 두 번째 확인은 `Conditional`이라 조건이 맞을 때만 나온다. 여기서는 그 사용자가 OTP를 등록했는지가 조건이다. 그래서 준호가 계정 콘솔에서 OTP를 등록하면 관리자가 아무것도 고치지 않아도 준호의 로그인에만 번호 입력이 추가된다.

비밀번호가 맞아도 곧장 앱으로 돌아가지 못할 때가 있다. 임시 비밀번호를 받은 사람은 새 비밀번호를 정해야 하고, 이메일을 확인하지 않은 사람은 메일부터 열어야 한다. 이렇게 로그인을 마치기 전에 사용자가 해야 하는 일을 **필수 작업**(Required Action)이라고 한다.

흐름을 고치는 법은 [14장](/study/keycloak/14-auth-flow)에, 단계를 직접 만드는 법은 [21장](/study/keycloak/21-custom-authenticator)에 있다.

## 5. 세션: 로그인했다는 사실을 적어 두는 곳

준호가 새싹농장 웹에 로그인한 다음 같은 브라우저로 수확일지를 열었다. 비밀번호는 묻지 않았고, 처음 쓰는 앱이라 동의 화면만 나왔다. 이때 Keycloak에 남은 기록을 Admin API로 꺼내 보면 다음과 같다. 필요한 줄만 남겼다.

```json
{
  "id": "xYQdfvi4CmyexRkW0cFD4jca",
  "username": "junho",
  "start": 1797900645000,
  "lastAccess": 1797900645000,
  "clients": {
    "b500b569-…": "farm-web",
    "2d5c38c4-…": "harvest-diary"
  }
}
```

로그인은 한 번이므로 기록도 하나다. 이것이 사용자 세션이다. 그 안에 앱이 둘 들어 있는데, 앱 하나하나의 몫을 클라이언트 세션이라고 부른다. 토큰은 클라이언트 세션마다 따로 나간다. 새싹농장 웹이 받은 토큰과 수확일지가 받은 토큰은 담긴 스코프도, 그 스코프를 따라 실린 값도 다르다.

![브라우저의 쿠키가 사용자 세션 하나를 가리키고, 그 아래에 앱마다 클라이언트 세션과 토큰이 따로 있는 모습](/images/study-keycloak/03-sessions-light.png)
![브라우저의 쿠키가 사용자 세션 하나를 가리키고, 그 아래에 앱마다 클라이언트 세션과 토큰이 따로 있는 모습](/images/study-keycloak/03-sessions-dark.png)

브라우저가 사용자 세션을 찾아가는 단서는 쿠키다. 이 쿠키는 앱의 주소가 아니라 Keycloak의 주소에 붙는다. 새싹농장 웹과 수확일지의 도메인이 전혀 달라도 한 번의 로그인으로 둘 다 쓸 수 있는 것은, 두 앱이 모두 로그인을 확인하러 같은 Keycloak 주소로 브라우저를 보내기 때문이다.

세션과 토큰은 수명도 따로다. 기본값으로 액세스 토큰은 5분, 사용자 세션은 30분 동안 아무 일이 없거나 시작한 지 10시간이 지나면 끝난다. 그래서 토큰이 만료돼도 세션이 살아 있으면 비밀번호를 다시 묻지 않고 새 토큰을 준다. 수명을 정하는 법과 로그아웃은 [10장](/study/keycloak/10-sessions-tokens)에서 다룬다.

## 6. 토큰의 값은 누가 넣었나

이제 처음의 질문으로 돌아간다. 민지가 받은 액세스 토큰을 풀어 필요한 줄만 남기면 다음과 같다.

```json
{
  "iss": "http://localhost:8180/realms/saessak",
  "aud": ["farm-api", "account"],
  "sub": "ad4a17e0-e614-4d34-a8dc-9ecfc3a786d3",
  "azp": "farm-web",
  "exp": 1797900901,
  "scope": "openid profile fields.read email",
  "realm_access": {
    "roles": ["farm-owner", "default-roles-saessak", "offline_access", "uma_authorization"]
  },
  "name": "민지 김",
  "email": "minji@saessak.example"
}
```

이 값의 대부분은 매퍼가 넣었다. **매퍼**(Protocol Mapper)는 "사용자의 이메일을 `email`이라는 이름으로 토큰에 적어라"처럼, 값 하나를 어디서 가져와 어떤 이름으로 담을지 정한 규칙이다. 매퍼를 하나씩 앱에 붙이면 번거로우므로 관련 있는 것끼리 묶어 이름을 붙이는데, 이 묶음이 **클라이언트 스코프**(Client Scope)다. 요청의 `scope`에 `fields.read`라고 적으면 같은 이름의 클라이언트 스코프가 켜지고, 그 안의 매퍼가 일한다.

값마다 온 곳을 찾아 적으면 이렇게 된다.

| 토큰의 값 | 넣은 것 |
|---|---|
| `iss` | Realm의 주소 |
| `aud`의 `farm-api` | `fields.read` 스코프의 audience 매퍼 |
| `sub` | `basic` 스코프의 매퍼 |
| `azp` | 토큰을 요청한 클라이언트 |
| `exp` | 액세스 토큰의 수명 설정 |
| `realm_access.roles` | `roles` 스코프의 매퍼가 옮겨 적은 민지의 역할 |
| `name` | `profile` 스코프의 매퍼 |
| `email` | `email` 스코프의 매퍼 |

`profile`과 `email`은 요청에 적지 않았는데도 들어 있다. 클라이언트에 스코프를 붙일 때는 `Default`와 `Optional` 가운데 하나를 고르는데, `Default`로 붙인 것은 요청에 적지 않아도 늘 켜진다. `fields.read`는 `Optional`이라 요청에 적었을 때만 켜진다.

역할에는 민지에게 직접 준 `farm-owner` 말고도 셋이 더 있다. `default-roles-saessak`은 이 Realm의 모든 사용자가 자동으로 받는 역할 묶음이고, 나머지 둘은 그 묶음에 들어 있다. 토큰을 받는 API에 이런 역할까지 보낼 필요는 없으므로, 토큰을 가볍게 하는 법을 [8장](/study/keycloak/08-roles-groups)과 [9장](/study/keycloak/09-client-scope-mapper)에서 다룬다.

이 표는 고장을 찾는 순서로도 쓸 수 있다. 토큰에 있어야 할 값이 없다면 그 값을 넣는 매퍼가 어느 스코프에 있는지 찾고, 그 스코프가 클라이언트에 붙어 있는지, `Optional`이라면 요청에 적었는지를 차례로 확인한다.

## 7. 여기에 더 붙는 것들

지금까지 본 것만으로도 앱 하나에 로그인을 붙이기에는 충분하다. 나머지 기능은 이 뼈대의 어느 한 자리를 넓힌 것이다.

사용자를 찾는 자리를 넓히면 바깥의 계정을 쓸 수 있다. 회사의 LDAP에 있는 사람을 Keycloak의 사용자처럼 다루는 것이 사용자 연동이고, 카카오나 구글, 고객사의 로그인 서버에 확인을 맡기고 결과만 받는 것이 계정 중개다. 앞의 것은 Keycloak의 로그인 화면에 비밀번호를 넣고, 뒤의 것은 남의 로그인 화면으로 갔다가 돌아온다는 점이 다르다.

Realm이라는 구역 안을 고객사별로 다시 나누고 싶을 때는 Organizations를 쓴다. "농장주인가"를 넘어 "이 밭의 주인인가"까지 Keycloak이 판단하게 하고 싶으면 Authorization Services가 있다. 그래도 모자라면 코드로 끼워 넣는다. Keycloak은 로그인 단계, 사용자 저장소, 이벤트 처리 같은 자리를 열어 두었고, 이 자리를 SPI라고 부른다.

| 하고 싶은 일 | 기능 | 콘솔의 메뉴 | 자세히 |
|---|---|---|---|
| 회사 LDAP의 사람을 그대로 쓴다 | 사용자 연동 | `User federation` | [17장](/study/keycloak/17-ldap) |
| 카카오나 고객사 계정으로 들어온다 | 계정 중개 | `Identity providers` | [18장](/study/keycloak/18-identity-brokering) |
| 고객사별로 구성원을 묶는다 | Organizations | 켜면 `Organizations` | [4장](/study/keycloak/04-realm-organizations) |
| 밭 하나하나의 권한을 판단한다 | Authorization Services | 앱의 `Authorization` 탭 | [11장](/study/keycloak/11-authorization-services) |
| 없는 기능을 만들어 넣는다 | SPI | 없음 | [20장](/study/keycloak/20-spi) |
| 콘솔 대신 코드로 설정한다 | Admin API | 없음 | [27장](/study/keycloak/27-admin-api) |

::: tip 핵심 정리
- 로그인 요청은 Realm, 클라이언트, 인증 흐름, 세션, 클라이언트 스코프와 매퍼, 서명 키를 차례로 거쳐 토큰이 된다.
- Realm은 사용자, 앱, 키를 모두 나누는 구역이다. `master`는 Keycloak을 관리하는 사람만 쓴다.
- 인증 흐름은 무엇을 어떤 순서로 확인할지 적은 것이다. `Cookie` 단계가 통과하면 비밀번호를 다시 묻지 않는다.
- 사용자 세션은 로그인 한 번에 하나, 클라이언트 세션은 그 안에 앱마다 하나다. 토큰은 클라이언트 세션마다 따로 나간다.
- 토큰의 값은 대부분 매퍼가 넣는다. 값이 빠졌으면 매퍼, 스코프, 클라이언트에 붙인 방식, 요청을 차례로 본다.
:::

::: details 확인 문제
1. 새싹농장 API가 "이 토큰의 대상이 내가 아니다"라며 요청을 거절한다. 로그인은 잘 됐다. Keycloak의 어디부터 확인하겠는가?
2. 민지가 새싹농장 웹에 로그인한 뒤 같은 브라우저로 새싹농장의 다른 웹을 열었더니 곧바로 로그인됐다. 인증 흐름의 어느 단계가 통과한 것이고, 사용자 세션과 클라이언트 세션은 각각 몇 개가 되는가?
3. 보안 담당자가 "작업자도 원하면 OTP를 쓸 수 있게 해 달라"고 한다. 기본 인증 흐름을 고쳐야 하는가?

**답 가이드**
1. 토큰의 `aud`에 `farm-api`가 있는지 본다. 없다면 `fields.read` 같은 스코프에 audience 매퍼가 있는지, 그 스코프가 클라이언트에 붙어 있는지, `Optional`이라면 앱이 요청의 `scope`에 적었는지를 차례로 확인한다.
2. `Cookie` 단계다. 사용자 세션은 여전히 하나이고, 클라이언트 세션이 둘로 늘어난다.
3. 고치지 않아도 된다. 기본 흐름에는 OTP를 등록한 사람에게만 번호를 묻는 조건 단계가 이미 들어 있다. 작업자가 계정 콘솔에서 OTP를 등록하면 그 사람의 로그인에만 나타난다. 모두에게 강제하는 방법은 16장에서 다룬다.
:::

## 다음 챕터

[4장](/study/keycloak/04-realm-organizations)에서는 Realm을 언제 나누고, 고객사가 여럿일 때 Organizations를 어떻게 쓰는지 정한다.
