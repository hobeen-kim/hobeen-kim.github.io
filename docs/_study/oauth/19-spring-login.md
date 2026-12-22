---
title: "Spring Security로 로그인 붙이기"
description: "설정 네 줄로 로그인이 되는 까닭을 필터를 따라가며 보고, 로그인한 사람을 우리 회원과 잇고, 토큰을 서버에 둔 채 API를 부르는 웹 앱을 Spring Boot로 만든다."
date: 2026-12-22
tags: [OAuth, OIDC, Spring Security, Kotlin, BFF]
prev: /study/oauth/18-mobile-app
next: /study/oauth/20-spring-resource-server
---

# Spring Security로 로그인 붙이기

## 면접 질문

::: details Q1. (기본) 설정에 `client-id`와 `issuer-uri` 같은 값 네 줄만 적었는데 로그인이 되는 까닭은?
모자란 값을 두 곳에서 채우기 때문이다. 인가 서버의 주소들은 `issuer-uri`로 찾아간 설정 문서에서 읽고, 돌아올 주소의 모양과 `state`, `nonce`, PKCE는 Spring Security가 정해 둔 대로 한다. 이렇게 모은 값으로 필터가 인가 요청을 만들고, 돌아온 코드를 토큰으로 바꾸고, ID 토큰을 확인해 세션에 로그인을 적는다.
:::

::: details Q2. (기본) 로그인 한 번에 Spring Security의 필터가 하는 일을 순서대로 설명해 보라.
로그인하지 않은 사람이 막힌 주소를 열면 `AuthorizationFilter`가 막고, 브라우저는 `/oauth2/authorization/{등록 이름}`으로 간다. 이 주소를 맡은 필터가 `state`, `nonce`, `code_verifier`를 만들어 세션에 적고 인가 서버로 보낸다. 콜백인 `/login/oauth2/code/{등록 이름}`은 또 다른 필터가 받아 `state`를 견주고, 코드를 토큰으로 바꾸고, ID 토큰을 확인한 다음 세션에 로그인을 적는다. 마지막으로 처음 열려던 주소로 돌려보낸다.
:::

::: details Q3. (기본) 로그인한 사람을 우리 회원과 무엇으로 잇는가?
발급자와 그 발급자가 준 번호, `(iss, sub)`의 짝으로 잇는다. 한 회원이 여러 방법으로 로그인할 수 있으므로 회원 표와 로그인 방법 표를 나누고, 로그인 방법 표의 기본 키를 이 짝으로 둔다. 이메일은 바뀌거나 다른 사람에게 넘어갈 수 있어서 연락처로만 쓴다.
:::

::: details Q4. (응용) 이메일이 같으면 기존 회원과 자동으로 합치자는 제안이 나왔다. 무엇이 위험한가?
계정을 빼앗긴다. 이메일을 확인하지 않는 곳에서 피해자의 주소를 적어 계정을 만들고 그것으로 로그인하면, 우리 서비스는 공격자를 피해자로 맞아들인다. 토큰은 모두 진짜라서 서명이나 `aud`를 확인해도 걸리지 않는다. 두 계정에 모두 로그인할 수 있다는 것을 본인이 보였을 때만 잇는다.
:::

::: details Q5. (응용) 로그인은 되어 있는데 API 호출만 가끔 401로 실패한다. 무엇을 의심하는가?
먼저 토큰을 둔 곳을 본다. 기본값은 그 서버의 메모리라서, 요청이 다른 서버로 가면 세션은 있는데 토큰이 없다. 다음으로 갱신이 겹치는지 본다. 리프레시 토큰을 교체하는 인가 서버라면 화면이 한꺼번에 보낸 요청들이 저마다 갱신하다가 하나만 성공하고 나머지는 실패한다. 갱신을 한 번에 하나만 하게 잠그고, 서버가 여러 대면 토큰과 잠금을 함께 보는 저장소로 옮긴다.
:::

::: details Q6. (응용) 세션 쿠키를 `SameSite=Strict`로 바꿨더니 로그인이 `authorization_request_not_found`로 실패한다. 까닭은?
Spring Security는 로그인 도중의 `state`와 `code_verifier`도 같은 세션에 담는다. 인가 서버가 다른 사이트에 있으면 거기서 돌아오는 콜백에 `Strict` 쿠키가 실리지 않아 그 세션을 찾지 못한다. 세션 쿠키는 `Lax`로 두고 CSRF 토큰을 겹쳐 쓴다.
:::

::: details Q7. (응용) 로그아웃한 다음 로그인을 누르면 비밀번호도 묻지 않고 들어간다. 무엇이 빠졌는가?
우리 앱의 세션만 끝내고 인가 서버의 로그인은 남겨 두었다. 로그아웃을 마친 브라우저를 인가 서버의 로그아웃 주소로 한 번 보내면 그쪽 로그인도 끝난다. 그래도 이미 나간 JWT 액세스 토큰은 만료될 때까지 API에서 통한다.
:::

::: info 학습 목표
- 로그인에 필요한 값이 우리 설정, 설정 문서, Spring의 기본값 가운데 어디서 오는지 구분할 수 있다.
- 로그인 한 번에 일어나는 일을 필터의 이름과 함께 순서대로 설명할 수 있다.
- 로그인한 사람을 `(iss, sub)`로 회원과 잇는 표를 설계하고, 이메일로 합치면 안 되는 까닭을 설명할 수 있다.
- 토큰을 둘 곳을 고르고, 갱신이 겹치거나 서버가 여러 대일 때 생기는 고장을 진단할 수 있다.
- 로그에 남은 오류 코드를 보고 로그인이 실패한 까닭을 짚을 수 있다.
:::

::: tip 시작하기 전에
[부록의 실습 환경](/study/oauth/appendix-lab)을 띄워 둔다. [13장](/study/oauth/13-id-token)의 ID 토큰과 [17장](/study/oauth/17-token-storage-bff)의 BFF를 먼저 읽는다.
:::

17장에서 새싹농장은 HTML을 그려 보내던 서버를 BFF로 고쳐 쓰기로 했다. 그 서버는 Kotlin과 Spring Boot로 짜여 있고, 이제 여기에 로그인을 붙일 차례다.

할 일을 꼽아 보면 까마득하다. `state`와 `nonce`와 `code_verifier`를 만들어 세션에 적고, 인가 서버로 보낼 주소를 짓고, 돌아온 코드를 토큰으로 바꾸고, ID 토큰에서 다섯 가지를 확인해야 한다. 그런데 Spring Security에서는 설정 네 줄로 이 일이 모두 끝난다. 편한 만큼 속이 보이지 않아서, 어느 날 로그인이 되지 않으면 어디를 봐야 할지 알기 어렵다. 그래서 네 줄을 적어 로그인부터 해 본 다음, 그 뒤에서 일어난 일을 하나씩 따라가 본다.

예제는 Spring Boot 4.2.1, Spring Security 7.2.1, Kotlin 2.4.21, JDK 17에서 돌렸다. 인가 서버는 `localhost:8180`에, 새싹농장 웹은 `localhost:8090`에 있다.

## 1. 의존성과 설정

필요한 의존성은 둘이다. 위의 것은 웹 서버이고, 아래 것은 OAuth의 클라이언트가 되어 줄 Spring Security다. Kotlin 프로젝트에 늘 들어가는 것은 뺐다.

```kotlin
implementation("org.springframework.boot:spring-boot-starter-webmvc")
implementation("org.springframework.boot:spring-boot-starter-security-oauth2-client")
```

검색한 글에는 `spring-boot-starter-web`이나 `spring-boot-starter-oauth2-client`라고 적혀 있을 때가 많다. Spring Boot 4에서 [바뀌기 전의 이름](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide)이다. 아직은 옛 이름으로도 같은 것이 들어오지만, 물러날 이름이므로 새 프로젝트에는 쓰지 않는다.

그다음 `application.yml`을 적는다.

```yaml
server:
  port: 8090

spring:
  security:
    oauth2:
      client:
        registration:
          keycloak:
            client-id: farm-web
            client-secret: ${FARM_WEB_SECRET}
            scope: openid, profile, email, fields.read, fields.write
        provider:
          keycloak:
            issuer-uri: http://localhost:8180/realms/saessak
```

포트를 빼면 값을 적은 줄은 넷이다. `registration`에는 우리 앱에 관한 것을, `provider`에는 인가 서버에 관한 것을 적는다. 양쪽에 적힌 `keycloak`은 우리가 붙인 이름이다. 이것을 **등록 이름**(registration id)이라고 하며, 인가 서버를 여럿 붙이면 이 이름으로 구별한다. 시크릿은 코드와 함께 저장소에 올라가지 않도록 환경 변수에서 읽는다.

로그인한 사람을 보여 줄 주소도 하나 만든다.

```kotlin
@RestController
class HomeController {
    @GetMapping("/me")
    fun me(@AuthenticationPrincipal user: OidcUser) = mapOf(
        "sub" to user.subject,
        "username" to user.preferredUsername,
        "email" to user.email,
    )
}
```

환경 변수 `FARM_WEB_SECRET`에 실습 환경의 시크릿인 `farm-web-secret`을 넣고 앱을 띄운다. 브라우저로 `http://localhost:8090/me`를 열면 새싹농장의 로그인 화면이 뜬다. `minji`와 `1234`를 넣자 이런 응답이 돌아왔다.

```json
{
  "sub": "cc1c6427-7bae-48f1-9ddb-d4537bbeee46",
  "username": "minji",
  "email": "minji@saessak.example"
}
```

로그인에 관한 코드는 한 줄도 없다. 인가 엔드포인트의 주소도, 돌아올 주소도 적은 적이 없다. 이 값들은 어디서 왔을까?

### 나머지 값이 오는 곳

로그인에 필요한 값을 온 곳끼리 묶어 보면 셋으로 갈린다.

![로그인에 필요한 값 여섯 가지가 우리가 적은 네 줄, 인가 서버의 설정 문서, Spring의 기본값에서 오는 모습](/images/study-oauth/19-config-sources-light.png)
![로그인에 필요한 값 여섯 가지가 우리가 적은 네 줄, 인가 서버의 설정 문서, Spring의 기본값에서 오는 모습](/images/study-oauth/19-config-sources-dark.png)

인가 서버의 주소들은 [14장](/study/oauth/14-discovery-jwks-userinfo)에서 본 설정 문서에 있다. 앱이 켜질 때 Spring은 `issuer-uri`로 찾아가 이 문서를 읽고, 로그인하러 보낼 주소와 토큰을 받을 주소, 공개 키 목록의 주소를 채운다. 그래서 인가 서버가 멈춰 있으면 이 앱은 켜지지 않는다.

문서에도 없는 값은 Spring이 정해 둔 대로 한다. 돌아올 주소는 `/login/oauth2/code/` 뒤에 등록 이름을 붙인 것이다. 인가 서버에 앱을 등록할 때 [이 주소를](https://docs.spring.io/spring-boot/reference/security/oauth2.html#security.oauth2.client) redirect URI로 적어야 하며, 실습 환경에는 미리 적어 두었다. `state`, `nonce`, `code_verifier`는 로그인할 때마다 새로 만들고, 이것도 따로 켤 필요가 없다. 7.0부터는 시크릿이 있는 앱에도 PKCE를 [기본으로 쓴다](https://docs.spring.io/spring-security/reference/servlet/oauth2/client/authorization-grants.html#oauth2-client-authorization-code-authorization-request). 시크릿이 있어도 쓰는 까닭은 [7장](/study/oauth/07-pkce)에서 보았다.

우리가 적은 것 가운데 빼먹기 쉬운 것은 `scope`의 `openid`다. Spring은 이 값이 있는지를 보고 OIDC 로그인인지 가른다. 없으면 ID 토큰을 받지도 확인하지도 않는 평범한 OAuth로 여긴다. 실습에서 빼 보니, 사용자 정보를 부르는 자리에서 403을 받아 로그인이 끝나지 않았다.

## 2. 로그인 한 번에 일어나는 일

### 컨트롤러 앞에 선 필터

`/me`를 열었는데 컨트롤러의 답 대신 로그인 화면이 나왔다. 요청이 컨트롤러에 닿기 전에 누군가 가로챈 것이다. Spring Security는 컨트롤러 앞에 **필터**(filter)를 [여럿 세워 둔다](https://docs.spring.io/spring-security/reference/servlet/architecture.html). [3장](/study/oauth/03-authn-vs-authz)의 공항에서 비행기에 타려면 출발장 입구와 탑승구를 차례로 지나야 했듯이, 요청은 필터를 하나씩 지나서 컨트롤러로 간다. 필터는 자기가 맡은 요청이면 그 자리에서 답해 돌려보내고, 아니면 다음 필터로 넘긴다.

방금 만든 앱에는 필터가 열여덟 개 있다. 로그인에서 눈여겨볼 것은 셋이고, 괄호 안은 서 있는 차례다.

- `OAuth2AuthorizationRequestRedirectFilter`(7번째): `/oauth2/authorization/keycloak`으로 온 요청을 인가 서버로 보낸다.
- `OAuth2LoginAuthenticationFilter`(9번째): `/login/oauth2/code/keycloak`으로 돌아온 요청을 받아 로그인을 끝낸다.
- `AuthorizationFilter`(18번째): 여기까지 온 요청이 이 주소를 열어도 되는지 본다.

앞의 두 주소에는 컨트롤러가 없다. 필터가 받아서 답하고 끝내므로 있을 필요가 없다. 주소 끝에 붙은 `keycloak`이 1절에서 지은 등록 이름이다.

### 네 번의 요청

민지가 `/me`를 여는 순간부터 따라가 보자. 괄호 안의 번호는 아래 그림의 번호와 같다.

첫 요청(1)은 앞의 필터들을 그냥 지나 맨 끝의 `AuthorizationFilter`에서 막힌다. 로그인해야 열리는 주소인데 세션에 아무도 적혀 있지 않기 때문이다. Spring은 민지가 열려던 주소를 세션에 적어 두고, 브라우저를 `/oauth2/authorization/keycloak`으로 보낸다(2).

다시 온 요청(3)은 일곱째 필터가 받는다. 6장에서 수확일지의 서버가 하던 일이 여기서 일어난다. `state`, `nonce`, `code_verifier`를 만들어 세션에 적고, 인가 서버로 가는 주소를 지어 브라우저에 건넨다(4). 민지는 인가 서버에서 로그인하고(5) 코드를 들고 돌아온다(6).

돌아온 요청(7)을 받는 아홉째 필터는 하는 일이 가장 많다. `state`가 세션에 적힌 것과 같은지 본 다음, 코드를 시크릿, `code_verifier`와 함께 인가 서버에 내고 토큰을 받는다(8, 9). ID 토큰을 확인하고 사용자 정보까지 받아 오면, 민지가 로그인했다는 것을 세션에 적는다(10). 그리고 아까 적어 둔 `/me`로 브라우저를 돌려보낸다(11). 같은 주소를 다시 열면(12) 이번에는 세션에 민지가 있으므로 `AuthorizationFilter`도 통과시킨다.

![민지의 브라우저가 새싹농장 웹과 인가 서버를 오가며 로그인하고, 요청마다 다른 필터가 받는 순서](/images/study-oauth/19-login-flow-light.png)
![민지의 브라우저가 새싹농장 웹과 인가 서버를 오가며 로그인하고, 요청마다 다른 필터가 받는 순서](/images/study-oauth/19-login-flow-dark.png)

브라우저가 새싹농장 웹에 보낸 요청은 1번, 3번, 7번, 12번으로 모두 넷이다. 앞의 셋은 저마다 다른 필터에서 멈췄고, 컨트롤러에 닿은 것은 마지막 하나다.

### 로그에서 찾아보기

설정에 한 줄을 더하면 필터가 하는 일이 로그에 찍힌다.

```yaml
logging.level.org.springframework.security: TRACE
```

로그인 한 번의 로그에서 필요한 줄만 골랐다. 시각과 클래스 이름을 지우고, 요청이 바뀌는 자리에 빈 줄을 넣었다.

```text
Securing GET /me
Invoking AuthorizationFilter (18/18)
Saved request http://localhost:8090/me?continue to session
Redirecting to /oauth2/authorization/keycloak

Securing GET /oauth2/authorization/keycloak
Invoking OAuth2AuthorizationRequestRedirectFilter (7/18)
Redirecting to http://localhost:8180/realms/saessak/protocol/openid-connect/auth?response_type=code&…

Securing GET /login/oauth2/code/keycloak?state=0JymtI-Yl_iD…&iss=http%3A%2F%2Flocalhost%3A8180…&code=a3608fc8…
Invoking OAuth2LoginAuthenticationFilter (9/18)
Authenticating request with OidcAuthorizationCodeAuthenticationProvider (2/4)
HTTP GET http://localhost:8180/realms/saessak/protocol/openid-connect/certs
Changed session id from BB4CD33E4CC5EBC8CA87E24685E688E7
Redirecting to http://localhost:8090/me?continue
```

세 묶음이 그림의 1번, 3번, 7번 요청이다. `(9/18)`은 열여덟 가운데 아홉째라는 뜻이니, 콜백은 맨 끝의 `AuthorizationFilter`까지 가지도 않았다. 콜백 주소를 누구에게나 열어 주는 규칙을 따로 적지 않아도 되는 까닭이 이것이다.

셋째 묶음에서 두 줄을 더 보자. `…/certs`로 보낸 요청은 ID 토큰의 서명을 확인할 공개 키를 받으러 간 것이다. `Changed session id`는 로그인하는 순간 세션 ID를 새로 뽑았다는 뜻이다. 공격자가 자기가 아는 세션 ID를 민지의 브라우저에 미리 심어 두었더라도, 민지가 로그인한 세션은 다른 ID가 되므로 따라 들어올 수 없다.

로그인이 되지 않는 날에는 이 로그부터 켠다. 세 묶음 가운데 어디까지 찍혔는지 보면 어느 걸음에서 멈췄는지 드러난다. 다만 코드와 `state`까지 그대로 찍히므로 운영 서버에서는 켜 두지 않는다.

### 확인해 주는 것과 해 주지 않는 것

콜백을 받은 필터는 13장에서 배운 다섯 가지, 곧 서명과 `iss`, `aud`, `exp`, `nonce`를 모두 확인한다. 우리가 켤 것은 없다.

해 주지 않는 것이 하나 있다. [6장](/study/oauth/06-authorization-code-flow)의 콜백에는 이 응답을 보낸 인가 서버가 `iss`로 적혀 있었고, 위의 로그에도 보인다. Spring은 이 값을 보지 않는다. 실습에서 콜백의 `iss`를 `https://evil.example`로 바꿔 넣었는데도 로그인이 그대로 끝났다. 인가 서버가 하나뿐이면 섞일 상대가 없으니 괜찮다. 둘 이상 붙이는 날에는 [15장](/study/oauth/15-attacks)의 mix-up을 막을 확인을 직접 더해야 한다. 그 코드는 인가 서버가 셋으로 느는 [21장](/study/oauth/21-kakao-naver-login)에 있다.

## 3. 로그인한 사람을 코드에서 쓰기

컨트롤러가 받은 `OidcUser`에는 확인을 마친 ID 토큰과 사용자 정보가 들어 있다. `@AuthenticationPrincipal`을 붙이면 Spring이 세션에서 꺼내 넣어 준다. 이메일처럼 자주 쓰는 값은 `user.email`로, 그 밖의 클레임은 `user.getClaimAsString("이름")`으로 꺼낸다. 14장에서 보았듯 어느 값이든 오지 않을 수 있어서 타입은 `String?`이다.

### 역할을 권한으로 옮겨 적기

이번에는 `/owner/report`라는 주소에 농장주만 볼 수 있는 보고서를 두려고 한다. 민지에게는 열리고 작업자인 준호에게는 닫혀야 한다.

로그인한 사람에게 Spring이 붙여 준 권한을 찍어 보면 `OIDC_USER`, `SCOPE_openid`, `SCOPE_fields.read` 같은 것이 나온다. `SCOPE_`로 시작하는 것은 [4장](/study/oauth/04-what-oauth-solves)에서 본 앱이 받은 허락이라서 민지에게도 준호에게도 똑같이 붙는다. 누가 농장주인지는 여기에 없다.

농장주라는 역할은 인가 서버가 알고 있다. 다만 Keycloak은 역할을 액세스 토큰에만 적어 둔다. 6장에서 보았듯 액세스 토큰은 API가 읽을 것이고 앱이 풀어 볼 것이 아니므로, 앱에 필요한 값은 ID 토큰에 담아 달라고 해야 한다. 관리 콘솔의 `Client scopes`에서 `roles`를 열고, `Mappers` 탭의 `realm roles`에서 `Add to ID token`을 켠다. 어떤 값을 어느 토큰에 담을지는 [Keycloak 스터디 9장](/study/keycloak/09-client-scope-mapper)에서 다룬다.

이제 ID 토큰의 `realm_access`라는 클레임에 역할이 들어온다. 이것을 Spring의 권한으로 옮겨 적는다.

```kotlin
/** ID 토큰의 확인이 끝난 뒤에 불린다. 토큰에 적힌 역할을 Spring의 권한으로 바꾼다 */
@Service
class FarmOidcUserService : OAuth2UserService<OidcUserRequest, OidcUser> {
    private val delegate = OidcUserService()   // 사용자 정보를 부르는 일은 Spring에 맡긴다

    override fun loadUser(request: OidcUserRequest): OidcUser {
        val user = delegate.loadUser(request)
        val roles = user.getClaimAsMap("realm_access")?.get("roles") as? List<*>
        val authorities = user.authorities + roles.orEmpty().map { SimpleGrantedAuthority("ROLE_$it") }
        return DefaultOidcUser(authorities, user.idToken, user.userInfo)
    }
}
```

앞에 `ROLE_`을 붙이는 것은 Spring의 약속이다. 아래에 나올 `hasRole("farm-owner")`가 `ROLE_farm-owner`라는 권한을 찾는다.

### 주소마다 다른 규칙

지금까지는 보안 설정 클래스가 없어서, Spring Boot가 "모든 주소는 로그인해야 열린다"는 규칙을 대신 세워 주었다. 주소마다 다르게 하려면 규칙을 직접 적는다.

```kotlin
import org.springframework.security.config.annotation.web.invoke   // http { } 문법에 필요하다

@Configuration
class SecurityConfig {
    @Bean
    fun filterChain(http: HttpSecurity, farmUsers: FarmOidcUserService): SecurityFilterChain {
        http {
            authorizeHttpRequests {
                authorize("/", permitAll)
                authorize("/error", permitAll)
                authorize("/owner/**", hasRole("farm-owner"))
                authorize(anyRequest, authenticated)
            }
            oauth2Login {
                userInfoEndpoint { oidcUserService = farmUsers }
            }
        }
        return http.build()
    }
}
```

규칙은 위에서부터 견줘 처음 맞는 것을 쓰므로, 나머지 모두를 뜻하는 `anyRequest`를 맨 아래에 둔다. `/error`를 열어 두는 것도 잊기 쉽다. 오류가 나면 서버 안에서 이 주소로 요청이 한 번 더 들어온다. 여기까지 막아 두면 403이나 500이 로그인 화면으로 둔갑해 진짜 오류가 가려진다.

민지로 들어가 `/owner/report`를 여니 200, 준호로 들어가니 403이었다. 이 규칙이 막아 주는 것은 웹이 스스로 내주는 화면까지다. API에 있는 자료는 API가 액세스 토큰을 보고 다시 확인해야 하고, 그 일은 [20장](/study/oauth/20-spring-resource-server)에서 한다.

## 4. 우리 서비스의 회원과 잇기

새싹농장의 밭과 작업 기록은 회원 번호에 딸려 있다. 로그인한 사람이 누구인지 알아도, 몇 번 회원인지 모르면 보여 줄 것이 없다. 무엇으로 찾을지는 13장에서 정했다. 이메일이 아니라 `iss`와 `sub`의 짝이다. 이제 그 짝을 표에 옮긴다.

```sql
create table member (
    id    bigint generated by default as identity primary key,
    name  varchar(100) not null,
    email varchar(200)
);

-- 로그인하는 방법. 한 회원에 여러 줄이 붙을 수 있다
create table member_login (
    issuer    varchar(255) not null,
    subject   varchar(255) not null,
    member_id bigint       not null references member (id),
    primary key (issuer, subject)
);
```

표를 둘로 나눈 까닭은 한 사람이 여러 방법으로 로그인하기 때문이다. 민지가 새싹농장 계정으로도, 카카오로도 들어온다면 `member`에는 한 줄, `member_login`에는 두 줄이 생긴다. 회원 표에 `sub` 열을 하나 붙여 두었다면 둘째 방법을 적을 자리가 없다.

`subject`를 255자로 잡은 것은 규격이 `sub`를 [거기까지로 정했기](https://openid.net/specs/openid-connect-core-1_0.html#IDToken) 때문이다. `sub`는 대소문자도 가리는 값이다. 글자를 견줄 때 대소문자를 같게 보는 데이터베이스라면 이 열만은 가리도록 정해 둔다.

로그인한 사람의 회원을 찾고, 처음 온 사람이면 만든다. 의존성에는 `spring-boot-starter-jdbc`와 쓰는 데이터베이스의 드라이버를 더한다.

```kotlin
data class Member(val id: Long, val name: String, val email: String?)

@Repository
class Members(private val jdbc: JdbcClient) {

    fun find(issuer: String, subject: String): Member? =
        jdbc.sql(
            """
            select m.id, m.name, m.email
              from member_login l join member m on m.id = l.member_id
             where l.issuer = ? and l.subject = ?
            """
        ).params(issuer, subject).query(Member::class.java).optional().orElse(null)

    /** 처음 온 사람이면 회원을 만들고, 아니면 이미 있는 회원을 돌려준다 */
    @Transactional
    fun findOrCreate(issuer: String, subject: String, name: String, email: String?): Member {
        find(issuer, subject)?.let { return it }
        val key = GeneratedKeyHolder()
        jdbc.sql("insert into member (name, email) values (?, ?)")
            .param(name).param(email).update(key, "id")
        val id = key.key!!.toLong()
        jdbc.sql("insert into member_login (issuer, subject, member_id) values (?, ?, ?)")
            .params(issuer, subject, id).update()
        return Member(id, name, email)
    }
}
```

이 코드를 부를 자리는 3절에서 만든 `loadUser`다. 확인을 마친 사용자가 세션에 담기기 직전에 지나가는 곳이라, 여기서 회원 번호를 붙여 주면 뒤의 컨트롤러가 모두 쓸 수 있다.

```kotlin
/** 로그인한 사용자에 우리 회원 번호를 더한 것 */
class FarmUser(val memberId: Long, authorities: Collection<GrantedAuthority>, user: OidcUser) :
    DefaultOidcUser(authorities, user.idToken, user.userInfo)

@Service
class FarmOidcUserService(private val members: Members) : OAuth2UserService<OidcUserRequest, OidcUser> {
    private val delegate = OidcUserService()

    override fun loadUser(request: OidcUserRequest): OidcUser {
        val user = delegate.loadUser(request)
        val member = members.findOrCreate(
            issuer = user.issuer.toString(),
            subject = user.subject!!,
            name = user.preferredUsername ?: "새 회원",
            email = user.email,
        )
        val roles = user.getClaimAsMap("realm_access")?.get("roles") as? List<*>
        val authorities = user.authorities + roles.orEmpty().map { SimpleGrantedAuthority("ROLE_$it") }
        return FarmUser(member.id, authorities, user)
    }
}
```

컨트롤러는 이제 `@AuthenticationPrincipal user: FarmUser`로 받아 `user.memberId`를 쓴다. 이 객체는 세션에 통째로 담기므로 회원의 정보를 다 넣지 않고 바뀌지 않는 번호만 넣는다. 민지가 두 브라우저로 한 번씩, 준호가 한 번 로그인하게 해 보니 회원 번호는 차례로 1, 1, 2였다.

`loadUser`는 로그인할 때만 불리는 것이 아니다. 5절에서 볼 토큰 갱신 때 새 ID 토큰이 함께 오면, Spring은 그것을 확인하고 이 함수를 다시 부른다. 바뀐 이메일을 회원 표에 옮겨 적기에는 좋은 자리지만, 로그인 횟수를 세는 코드를 두면 엉뚱한 값이 쌓인다.

### 이메일이 같은 사람

새 로그인을 붙이고 며칠 뒤, 오래된 회원들에게서 문의가 온다. 예전에는 이메일과 비밀번호로 들어왔는데 새 단추로 들어가니 밭이 하나도 없다는 것이다. 표로서는 당연하다. `member_login`에 없는 짝이니 처음 온 사람이다. 회의에서 누군가 말한다. "이메일이 같으면 같은 회원으로 합쳐 주죠."

공격자가 기다리던 말이다. 공격자가 아는 것은 민지의 이메일 주소뿐이라고 하자. 먼저 새싹농장이 로그인을 받아 주는 곳 가운데 이메일을 확인하지 않고 계정을 만들어 주는 곳을 고른다. 거기에 `minji@saessak.example`이라고 적고 가입한 다음, 그 계정으로 새싹농장에 로그인한다. 새싹농장은 이메일이 같은 회원을 찾아 1번을 돌려준다. 민지다. 공격자는 민지의 비밀번호를 알아낸 적도, 토큰을 훔친 적도 없다. ID 토큰의 서명도 `iss`도 `aud`도 `nonce`도 모두 맞다. 그 발급자의 장부에 정말로 그렇게 적혀 있기 때문이다.

실습 환경에 Realm을 하나 더 만들어 다른 발급자로 삼고, 회원 표를 비워 민지가 다시 1번이 되게 한 다음 해 보았다. 새 Realm에 민지의 이메일을 적은 계정을 만들어 새싹농장 웹에 로그인했다. 이메일로 회원을 찾게 하자 공격자는 1번 민지로 들어갔다. `(iss, sub)`로 찾게 하자 2번, 빈 농장을 가진 새 회원이 되었다.

![공격자의 ID 토큰을 이메일로 찾으면 민지의 회원이 열리고 iss와 sub로 찾으면 새 회원이 되는 모습](/images/study-oauth/19-email-takeover-light.png)
![공격자의 ID 토큰을 이메일로 찾으면 민지의 회원이 열리고 iss와 sub로 찾으면 새 회원이 되는 모습](/images/study-oauth/19-email-takeover-dark.png)

토큰은 하나인데 무엇을 보고 찾느냐에 따라 민지가 되기도 하고 남이 되기도 한다. 이메일은 토큰을 가진 사람이 스스로 적어 낸 값일 수 있지만, `(iss, sub)`는 발급자가 붙인 값이라 고를 수 없다.

그렇다면 발급자가 확인했다는 표시(`email_verified`)가 있을 때만 합치면 어떨까? 13장에서 보았듯 이 표시는 지금 이 메일을 받는 사람이 맞다는 말이지, 예전에 그 주소를 쓰던 우리 회원과 같은 사람이라는 말이 아니다. 게다가 이 표시를 믿고 합치는 순간, 우리 회원의 계정은 로그인을 받아 주는 모든 발급자의 확인 절차만큼만 안전해진다.

### 안전하게 잇는 순서

두 계정이 한 사람의 것인지는 본인이 보여 줄 수 있다. 두 계정에 모두 로그인해 보이면 된다.

1. 민지가 예전 방법으로 로그인한다.
2. 설정 화면에서 "로그인 방법 더하기"를 누르고 새 방법으로 한 번 더 로그인한다.
3. 새로 온 `(iss, sub)`가 표에 없으면, 지금 로그인해 있는 회원의 번호로 `member_login`에 한 줄을 더한다. 이미 다른 회원의 것이면 잇지 않는다.
4. 로그인 방법이 늘었다고 민지의 연락처로 알린다.

앞의 코드만으로는 3번이 되지 않는다. `loadUser`는 처음 보는 짝이 오면 묻지 않고 새 회원을 만들고, 로그인이 끝나면 세션의 사람까지 그 회원으로 바뀐다. 그래서 민지가 2번의 단추를 누를 때, 지금은 방법을 더하는 중이라고 세션에 적어 둔다. `loadUser`는 이 표시를 보면 새 회원을 만드는 대신 지금 로그인해 있는 회원에게 줄을 더하고, 새 로그인은 거기서 멈춘다. 끝까지 가지 않았으니 세션에는 민지의 원래 로그인이 그대로 남는다.

이렇게 고치고 해 보았다. 방법을 더한 뒤에도 민지는 1번 회원이었고 밭 목록도 그대로 나왔다. 다른 브라우저에서 새 방법으로 들어와도 1번이었다. 준호가 민지의 새 계정을 자기에게 이으려 하자 거절됐다.

::: details 로그인 방법을 더하는 코드
설정 화면의 "로그인 방법 더하기"가 부르는 주소다. 남의 페이지가 민지 대신 누르지 못하게 `POST`로 받고, 5절의 CSRF 토큰으로 확인한다.

```kotlin
const val ADDING = "farm.adding-login"

/** 무엇을 더하는지 세션에 적어 두고 그 로그인을 시작한다 */
@PostMapping("/account/logins/{registration}")
fun add(@PathVariable registration: String, session: HttpSession): ResponseEntity<Void> {
    session.setAttribute(ADDING, registration)
    return ResponseEntity.status(303).location(URI("/oauth2/authorization/$registration")).build()
}
```

`FarmOidcUserService`의 생성자에 `private val session: HttpSession`을 더하면, Spring이 요청마다 그 사람의 세션으로 이어 준다. 그런 다음 `loadUser`의 첫 줄 뒤에 이 부분을 넣는다.

```kotlin
val now = SecurityContextHolder.getContext().authentication?.principal as? FarmUser
if (now != null && session.getAttribute(ADDING) == request.clientRegistration.registrationId) {
    session.removeAttribute(ADDING)
    val added = members.addLogin(user.issuer.toString(), user.subject!!, now.memberId)
    // 새 로그인은 여기서 멈춘다. 세션에는 지금까지의 로그인이 그대로 남는다
    throw OAuth2AuthenticationException(if (added) "login_added" else "login_in_use")
}
```

`Members`에는 줄만 더하는 함수를 둔다.

```kotlin
/** 로그인 방법을 하나 더한다. 이미 다른 회원의 것이면 잇지 않고 false를 돌려준다 */
@Transactional
fun addLogin(issuer: String, subject: String, memberId: Long): Boolean {
    find(issuer, subject)?.let { return it.id == memberId }
    jdbc.sql("insert into member_login (issuer, subject, member_id) values (?, ?, ?)")
        .params(issuer, subject, memberId).update()
    return true
}
```

예외로 멈췄으니 결과는 6절에서 만들 `LoginFailureHandler`로 온다. 거기서 `code`를 꺼낸 다음 줄에 이 둘만 설정 화면으로 돌려보낸다.

```kotlin
if (code == "login_added" || code == "login_in_use") return response.sendRedirect("/settings?result=$code")
```
:::

이 단추는 공격자도 탐낸다. 훔친 세션으로 자기 로그인을 하나 더해 두면, 민지가 비밀번호를 바꾼 뒤에도 계속 들어올 수 있다. 그래서 더하기를 시작하기 전에 원래 방법으로 한 번 더 로그인하게 하면 좋다. 중요한 일 앞에서 다시 확인하는 방법은 [26장](/study/oauth/26-passkey)에서 본다.

거꾸로 새 방법으로 먼저 들어온 사람도 있다. `findOrCreate`는 이런 사람에게 곧바로 빈 회원을 만들어 준다. 로그인 방법이 하나일 때는 그래도 되지만, 둘이 되면 회원을 만들기 전에 전에 쓰던 계정이 있는지 묻는 화면을 사이에 둔다. 있다고 하면 그 계정으로 로그인하게 한 다음 2번으로 이어 준다. 이때 "같은 이메일의 회원이 있다"고 먼저 말해 주지는 않는다. 남의 주소를 넣어 보며 누가 새싹농장의 회원인지 알아낼 수 있게 된다.

앱이 아니라 가운데 선 인가 서버가 계정을 이어 주는 구조도 있다. 그때 달라지는 것은 [24장](/study/oauth/24-saml-federation)에서 본다.

## 5. 토큰은 어디에 있나

로그인하면서 받아 놓고 아직 쓰지 않은 것이 있다. 액세스 토큰과 리프레시 토큰이다. 민지의 밭 목록은 새싹농장 API에 있으니 이제 그 토큰을 꺼내 쓸 차례다.

### 화면 대신 API를 부른다

17장에서 정한 대로 화면은 세션 쿠키로 `/bff/fields`를 부르고, 서버가 토큰을 붙여 API의 `/fields`를 부른다. 토큰을 꺼내 붙이는 일은 Spring의 HTTP 클라이언트인 `RestClient`에 끼우는 부품이 맡는다. 의존성에 `spring-boot-starter-restclient`를 더하고 이렇게 적는다.

```kotlin
@Configuration
class FarmApiConfig {
    /** 요청을 보내기 직전에 이 사용자의 토큰을 꺼내 붙인다. 곧 끝날 토큰이면 먼저 갱신한다 */
    @Bean
    fun farmApi(builder: RestClient.Builder, manager: OAuth2AuthorizedClientManager): RestClient {
        val tokens = OAuth2ClientHttpRequestInterceptor(manager)
        tokens.setClientRegistrationIdResolver { "keycloak" }
        return builder.baseUrl("http://localhost:8092").requestInterceptor(tokens).build()
    }
}
```

`OAuth2AuthorizedClientManager`는 받아 둔 토큰을 꺼내고, 끝나 가면 갱신하는 부품이다. 직접 만들지 않아도 Spring이 넣어 준다. 이 `RestClient`를 쓰는 컨트롤러에는 토큰이라는 말이 나오지 않는다.

```kotlin
data class Field(val id: Long, val name: String)
data class FieldName(val name: String)

/** 세션 쿠키로 들어온 요청을, 토큰을 붙인 요청으로 바꿔 새싹농장 API에 보낸다 */
@RestController
@RequestMapping("/bff/fields")
class FieldBff(private val farmApi: RestClient) {
    @GetMapping
    fun list(): List<Field>? = farmApi.get().uri("/fields").retrieve().body()

    @PutMapping("/{id}")
    fun rename(@PathVariable id: Long, @RequestBody change: FieldName): Field? =
        farmApi.put().uri("/fields/{id}", id).body(change).retrieve().body()
}
```

화면에서 온 요청에는 세션 쿠키만 있고, `8092`로 나가는 요청에는 `Authorization` 헤더가 붙는다. 이 웹 앱이 곧 17장의 BFF다. BFF는 보내도 되는 곳의 목록을 스스로 가져야 한다고 했는데, 여기서는 API의 주소와 경로가 모두 코드에 적혀 있으니 화면이 다른 곳으로 보내게 할 길이 없다. 갈 주소를 화면에서 받아 그대로 넘기는 컨트롤러를 만들면 이 보장이 사라진다.

`farmApi`가 꺼내는 것은 `keycloak`이라는 등록으로 받은 토큰이다. 새싹농장 API는 새싹농장 인가 서버의 토큰만 믿기 때문이다. 그래서 다른 곳의 로그인을 앱에 직접 하나 더 붙이면, 그쪽으로 들어온 사람은 로그인은 되어도 이 API에 낼 토큰이 없다. 시험해 보니 밭 목록에서 401을 받았다. 그런 사람도 API를 쓰게 하려면 새 로그인을 앱이 아니라 새싹농장 인가 서버에 붙인다. 24장에서 보는 구조가 그것이다.

`8092`에서 도는 새싹농장 API는 20장에서 만든다. 아래의 결과는 그 API를 함께 띄워 얻었다.

### 토큰을 세션에 둔다

방금 꺼내 쓴 토큰은 어디에 있었을까? 아무것도 정하지 않으면 Spring은 토큰을 세션이 아니라 서버의 메모리에 따로 모아 두고, 칸을 사람마다 하나씩만 둔다. 민지가 사무실 컴퓨터와 거실 노트북에서 함께 로그인하면, 나중에 로그인한 노트북의 토큰이 앞의 것을 덮는다. 노트북에서 인가 서버까지 로그아웃하면(6절) 그 로그인에 딸린 토큰이 끊기고, 로그아웃한 적 없는 사무실 컴퓨터가 다음 갱신에서 실패한다. 공식 문서도 이 저장소는 [개발할 때만 쓰라고](https://docs.spring.io/spring-boot/reference/security/oauth2.html#security.oauth2.client) 권한다.

![토큰을 사람마다 하나 두면 두 컴퓨터가 한 칸을 나눠 쓰고, 세션마다 하나 두면 따로 쓰는 모습](/images/study-oauth/19-token-store-light.png)
![토큰을 사람마다 하나 두면 두 컴퓨터가 한 칸을 나눠 쓰고, 세션마다 하나 두면 따로 쓰는 모습](/images/study-oauth/19-token-store-dark.png)

토큰을 세션에 담으면 브라우저마다 따로 남고, 로그아웃해 세션을 지울 때 함께 사라진다. `FarmApiConfig`에 빈 하나를 더하면 된다.

```kotlin
/** 토큰을 세션에 둔다. 적지 않으면 이 서버의 메모리에 둔다 */
@Bean
fun tokensInSession(): OAuth2AuthorizedClientRepository = HttpSessionOAuth2AuthorizedClientRepository()
```

### 세션 쿠키와 CSRF

이제 세션 쿠키 하나에 로그인과 토큰이 모두 걸려 있다. 17장에서 본 대로 이름과 속성을 적어 단단히 한다. `HttpOnly`는 적지 않아도 붙는다. `Secure`는 HTTPS에서만 쿠키를 보내라는 뜻이지만, Chrome은 실습의 `http://localhost`에서도 받아 주었다.

```yaml
server.servlet.session.cookie:
  name: __Host-session
  secure: true
  same-site: lax
```

가장 엄한 `Strict`가 아니라 `Lax`를 적은 까닭은 2절의 그림에 있다. Spring은 로그인 도중의 `state`와 `code_verifier`도 이 세션에 담는다. 그런데 7번의 콜백은 인가 서버에서 시작된 이동이라, 인가 서버가 다른 사이트에 있으면 `Strict` 쿠키가 실리지 않는다. 적어 둔 값을 찾지 못한 Spring은 로그인을 거절한다. 인가 서버를 다른 사이트에 있는 것처럼 꾸미고 Chrome 159로 해 보니, `Lax`에서는 로그인됐고 `Strict`에서는 `authorization_request_not_found`라는 오류로 끝났다. 실습의 주소는 모두 `localhost`라 서로 같은 사이트이므로, 따라 하는 동안에는 이 고장이 드러나지 않는다.

`Lax`가 남기는 빈틈은 CSRF 토큰으로 메운다. 보안 설정의 `http { }` 앞에 [한 줄을](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html#csrf-integration-javascript-spa) 적는다.

```kotlin
http.csrf { it.spa() }   // Kotlin DSL에는 아직 spa()가 없어서 따로 적는다
```

이제 Spring은 CSRF 토큰을 `XSRF-TOKEN`이라는 쿠키로 화면에 건넨다. 화면의 스크립트가 그 값을 읽어 `X-XSRF-TOKEN` 헤더에 옮겨 적으면, Spring은 무언가를 바꾸는 요청마다 둘이 같은지 본다. 스크립트가 읽어야 하므로 이 쿠키에는 `HttpOnly`가 없다. 남의 페이지는 이 쿠키를 읽을 수도, 우리에게 보내는 요청에 이 헤더를 붙일 수도 없으니 우리 스크립트에 보여 주는 것은 괜찮다.

화면에서 부르는 함수는 이렇게 된다.

```js
async function call(path, options = {}) {
  const csrf = document.cookie.match(/XSRF-TOKEN=([^;]+)/)?.[1] ?? ''
  const response = await fetch(path, {
    ...options,
    headers: { 'Accept': 'application/json', 'Content-Type': 'application/json', 'X-XSRF-TOKEN': csrf },
  })
  if (response.status === 401) location.href = '/oauth2/authorization/keycloak'
  if (!response.ok) throw new Error(`${path}: ${response.status}`)
  return response.json()
}
```

`X-XSRF-TOKEN` 없이 밭 이름을 고치려 하면 403, 붙이면 200이었다.

이 함수가 401을 기다리는 것도 눈여겨보자. 지금까지 Spring은 로그인하지 않은 요청에 다른 주소로 가라고 답했다. 페이지를 여는 브라우저에는 맞는 답이지만, 스크립트의 `fetch`는 그 길을 저 혼자 따라가다가 인가 서버의 로그인 화면 앞에서 CORS에 막힌다. 그래서 `/bff/` 아래에서는 401로 답하게 하고, 스크립트가 페이지를 통째로 로그인하러 보낸다. 보안 설정의 `http { }` 안에 적는다.

```kotlin
exceptionHandling {
    defaultAuthenticationEntryPointFor(HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED), pathPattern("/bff/**"))
}
```

`Accept` 헤더에도 까닭이 있다. 2절에서 Spring은 민지가 열려던 주소를 적어 두었다가 로그인한 뒤에 그리로 보냈다. JSON을 달라고 한 요청은 적어 두지 않는다. 이 헤더를 빼먹으면 `/bff/fields`가 열려던 주소로 적혀서, 로그인을 마친 민지에게 화면 대신 JSON이 뜬다.

### 갱신이 겹칠 때

액세스 토큰은 5분이면 끝나지만 화면은 그것을 몰라도 된다. `farmApi`가 토큰을 꺼내며 남은 시간을 보고, 끝나기 1분 전부터는 리프레시 토큰으로 새것을 받아 세션에 바꿔 넣은 다음 요청을 보낸다.

요청이 하나씩 온다면 이것으로 충분하다. 토큰이 끝날 무렵 화면이 요청 다섯을 한꺼번에 보내면 어떻게 될까? 리프레시 토큰을 교체하지 않는 인가 서버에서는 다섯이 저마다 갱신하고 모두 200을 받았다. 낭비일 뿐 고장은 아니다. 교체를 켜자 결과가 달라졌다.

```text
한꺼번에 다섯: [200, 401, 401, 401, 401]
그다음 하나: 401
```

[16장](/study/oauth/16-token-protection) 3절에서 본 오해가 여기서 일어났다. 다섯 요청이 같은 리프레시 토큰을 냈으니, 인가 서버는 둘째부터를 훔친 토큰으로 보고 이 로그인의 토큰을 모두 끊었다. 그래서 갱신을 한 번에 하나만 하도록 매니저를 감싼다.

```kotlin
/** 같은 사용자의 토큰은 한 번에 한 요청만 꺼내고 갱신한다 */
class OneAtATime(private val manager: OAuth2AuthorizedClientManager) : OAuth2AuthorizedClientManager {
    private val locks = Array(256) { ReentrantLock() }

    override fun authorize(request: OAuth2AuthorizeRequest): OAuth2AuthorizedClient? =
        locks[Math.floorMod(request.principal.name.hashCode(), locks.size)].withLock { manager.authorize(request) }
}
```

사용자마다 잠금을 하나씩 만들면 끝없이 늘어나므로, 256개만 만들어 두고 이름의 해시로 하나를 고른다. 다른 사람과 같은 잠금에 걸리면 잠깐 기다릴 뿐 결과는 달라지지 않는다. 16장에서는 세션마다 잠근다고 했는데, 이렇게 이름으로 걸면 같은 사람의 두 기기도 서로 기다린다.

안에 있는 매니저는 불릴 때마다 세션에서 토큰을 다시 꺼낸다. 그래서 기다리던 요청은 자기 차례가 왔을 때 앞 요청이 넣어 둔 새 토큰을 보고 그대로 쓴다. `farmApi`에 `OAuth2ClientHttpRequestInterceptor(OneAtATime(manager))`라고 적고 같은 시험을 하니, 다섯 모두 200이었고 갱신은 한 번만 일어났다. 이 클래스는 빈으로 등록하지 말고 그 자리에서 감싼다. 빈으로 두면 Spring이 진짜 매니저를 만들지 않아서 자기 자신을 끝없이 부르게 된다.

잠금을 걸어도 갱신이 실패할 때는 있다. 리프레시 토큰까지 끝났거나, 관리자가 인가 서버에서 민지의 로그인을 끊었을 때다. 인가 서버는 `invalid_grant`로 거절하고, Spring에서는 `ClientAuthorizationException`이 난다. 17장에서 정한 대로 세션도 함께 끝내고 401로 답하면, 화면이 로그인을 다시 시작한다.

같은 예외가 전혀 다른 까닭으로도 난다. 인가 서버가 잠깐 멈췄거나 그리로 가는 길이 끊겼을 때다. 이때는 거절당한 것이 아니라 답을 듣지 못한 것이다. 여기서 세션까지 끝내면, 인가 서버가 돌아온 뒤 모두가 다시 로그인해야 한다. 그래서 오류 코드를 보고 둘을 가른다. 답을 듣지 못했으면 세션은 두고, 잠시 뒤에 다시 하라고 503으로 답한다.

```kotlin
@RestControllerAdvice
class BffErrors {
    private val log = LoggerFactory.getLogger(javaClass)

    /** 꺼낼 토큰이 없거나 갱신을 거절당했으면 세션도 끝낸다. 답을 받지 못했으면 세션은 둔다 */
    @ExceptionHandler(ClientAuthorizationException::class)
    fun noToken(e: ClientAuthorizationException, request: HttpServletRequest): ResponseEntity<Void> {
        log.warn("토큰을 쓸 수 없다: {}", e.message)
        if (e.error.errorCode !in setOf("invalid_grant", "client_authorization_required")) {
            return ResponseEntity.status(503).build()
        }
        request.getSession(false)?.invalidate()
        return ResponseEntity.status(401).build()
    }
}
```

`client_authorization_required`는 꺼낼 토큰이 처음부터 없을 때 나는 코드다. 앞에서 본, 다른 곳으로 로그인한 사람이 여기에 든다.

인가 서버로 가는 길을 끊고 시험하니 밭 목록은 503이었지만 `/me`는 그대로 200이었다. 길을 다시 잇자 로그인하지 않아도 밭 목록이 나왔다. 관리자가 민지의 로그인을 끊은 뒤에는 밭 목록이 401이었고, 세션도 끝나서 `/me`를 열려면 다시 로그인해야 했다.

### 서버가 여러 대일 때

사용자가 늘어 웹 서버를 둘로 늘렸다고 하자. [2장](/study/oauth/02-session-vs-token)에서 본 것처럼 두 서버가 세션을 함께 보아야 한다. [Spring Session](https://docs.spring.io/spring-session/reference/)을 더하면 세션이 데이터베이스나 Redis로 옮겨 가고, 세션에 담은 토큰도 따라간다. 토큰은 메모리에 둔 채 세션만 옮기면 이상한 일이 생긴다. 두 대를 띄워 해 보니, 첫째 서버에서 로그인한 민지가 둘째 서버에서는 `/me`는 열리는데 밭 목록에서 401을 받았다. 로그인은 있고 토큰은 없는 상태다.

잠금은 따라오지 않는다. `OneAtATime`은 한 서버 안의 요청끼리만 줄을 세운다. 게다가 세션을 바깥에 두면 요청마다 세션의 사본을 하나씩 들고 시작하므로, 기다렸다가 차례가 와도 손에 든 것은 옛 토큰이다. 세션을 데이터베이스로 옮기고 앞의 시험을 되풀이하자, 서버가 한 대일 때도 401 넷이 돌아왔다.

그래서 교체를 켠 인가 서버를 쓰면서 서버를 여러 대 두려면, 토큰을 두 서버가 함께 보는 표로 옮기고 갱신하는 동안 그 줄을 잠근다. 이렇게 바꾸고 두 서버에 다섯 요청을 나눠 보내니 모두 200이었고 갱신은 한 번이었다.

::: details 토큰을 표에 두고 줄을 잠그는 코드
`spring-boot-starter-session-jdbc`를 더해 세션도 같은 데이터베이스에 두었다. 토큰을 담을 표는 Spring Security가 SQL 파일로 넣어 준다.

```yaml
spring.sql.init.schema-locations:
  - classpath:schema.sql
  - classpath:org/springframework/security/oauth2/client/oauth2-client-schema.sql
```

`tokensInSession` 대신 이 빈을 등록한다.

```kotlin
/** 토큰을 데이터베이스에 둔다. 사용자마다 한 줄이다 */
@Bean
fun tokensInDatabase(jdbc: JdbcOperations, registrations: ClientRegistrationRepository): OAuth2AuthorizedClientService =
    JdbcOAuth2AuthorizedClientService(jdbc, registrations)
```

`OneAtATime(manager)`이 있던 자리에는 `RowLock(manager, jdbc, transaction)`을 쓴다.

```kotlin
/** 그 사용자의 줄을 잠근 다음에 토큰을 꺼내고 갱신한다. 잠금은 트랜잭션이 끝나면 풀린다 */
class RowLock(
    private val manager: OAuth2AuthorizedClientManager, private val jdbc: JdbcClient, private val transaction: TransactionTemplate,
) : OAuth2AuthorizedClientManager {
    override fun authorize(request: OAuth2AuthorizeRequest): OAuth2AuthorizedClient? = transaction.execute {
        jdbc.sql("""
            select principal_name from oauth2_authorized_client
             where client_registration_id = ? and principal_name = ? for update
            """).params(request.clientRegistrationId, request.principal.name).query(String::class.java).list()
        manager.authorize(request)
    }
}
```

이 표에는 토큰이 그대로 적힌다. 데이터베이스의 사본이 새면 토큰도 새므로, 표를 읽을 수 있는 사람을 줄이고 백업도 같은 무게로 다룬다.
:::

얻는 것만 있지는 않다. 표의 칸은 사람마다 하나라서 앞에서 본 두 컴퓨터의 문제가 돌아온다. 함께 볼 저장소와 잠금도 우리가 돌봐야 한다. 17장에서 규격이 서버에 세션을 두는 방식을 작은 규모에만 권한다고 한 것이 이 부담 때문이다.

교체가 꼭 필요한지부터 따져 볼 수도 있다. 16장에서 보았듯 교체로 지켜야 하는 쪽은 휴대폰 앱처럼 시크릿을 둘 수 없는 앱이다. 새싹농장 웹은 갱신할 때 시크릿을 함께 내므로 리프레시 토큰만 훔쳐서는 쓰지 못한다. 그런데 Keycloak에서 교체는 [Realm의 모든 앱에 걸리는](/study/keycloak/10-sessions-tokens) 설정이다. 휴대폰 앱과 Realm을 함께 쓰지 않는 웹이라면, 교체를 끄고 토큰을 세션에 두는 편이 간단하다. 새싹농장처럼 함께 쓴다면 위의 잠금이 필요하다.

## 6. 로그아웃과 실패 처리

### 어디까지 로그아웃하나

Spring은 `POST /logout`을 받으면 세션을 지운다. 세션에 담아 둔 토큰도 함께 사라진다. 그런데 바로 로그인을 누르면 비밀번호도 묻지 않고 들어가진다. [9장](/study/oauth/09-token-lifecycle) 6절에서 본 대로 인가 서버의 로그인이 남아 있어서다.

그것까지 끝내려면 브라우저를 인가 서버의 로그아웃 주소로 한 번 보내야 한다. 그 주소도 설정 문서에 있으므로 Spring이 이미 안다.

```kotlin
logout {
    logoutSuccessHandler = OidcClientInitiatedLogoutSuccessHandler(registrations)
        .apply { setPostLogoutRedirectUri("{baseUrl}/") }
}
```

`registrations`는 `filterChain`의 인자로 더한 `ClientRegistrationRepository`다. 1절의 설정과 설정 문서에서 모은 값이 여기에 담겨 있다. 이제 로그아웃하면 새싹농장의 세션이 먼저 끝나고, 브라우저는 인가 서버에 들러 그쪽 로그인까지 끝낸 뒤 `{baseUrl}/`, 곧 새싹농장의 첫 화면으로 돌아온다. 그다음을 시험해 보았다.

| 로그아웃한 뒤에 한 일 | 결과 |
|---|---|
| `/bff/fields`를 부른다 | 401 |
| 로그인을 다시 누른다 | 비밀번호를 묻는다 |
| 미리 꺼내 둔 액세스 토큰으로 API를 부른다 | 200 |

마지막 줄은 9장에서 본 틈이다. 이미 나간 JWT는 만료될 때까지 통한다. 다른 앱의 로그인까지 함께 끝내는 이야기는 [23장](/study/oauth/23-sso-logout)에서 이어진다.

화면의 로그아웃 단추는 `fetch`로 만들지 않는다. 브라우저가 인가 서버까지 다녀와야 하기 때문이다. `/logout`으로 가는 링크를 두면 Spring이 정말 나갈지 묻는 화면을 띄우고, 거기 있는 단추가 CSRF 토큰을 실어 `POST /logout`을 보낸다.

### 로그인이 실패할 때

사용자가 동의 화면에서 거절해도, 우리 서버의 시크릿이 틀려도 처음에는 같은 화면이 나온다. `/login?error`로 가서 `Invalid credentials` 한 줄을 보여 줄 뿐이다. 까닭에 따라 다르게 안내하려면 처리기를 붙이고, `/login-failed`라는 화면을 하나 만들어 그리로 보낸다.

```kotlin
/** 자세한 까닭은 로그에 남기고, 화면에는 우리가 정한 말만 보낸다 */
class LoginFailureHandler : AuthenticationFailureHandler {
    private val log = LoggerFactory.getLogger(javaClass)

    override fun onAuthenticationFailure(
        request: HttpServletRequest, response: HttpServletResponse, exception: AuthenticationException,
    ) {
        val code = (exception as? OAuth2AuthenticationException)?.error?.errorCode
        log.warn("로그인 실패: {}", exception.message)
        val reason = when (code) {
            "access_denied" -> "cancelled"                    // 사용자가 거절했다
            "authorization_request_not_found" -> "expired"    // 세션에서 짝을 찾지 못했다
            else -> "error"
        }
        response.sendRedirect("/login-failed?reason=$reason")
    }
}
```

인가 서버가 준 설명을 화면에 그대로 옮기지 않은 데는 까닭이 있다. 콜백의 `error_description`은 주소에 적힌 글자라서 누구나 고쳐 적을 수 있다.

일부러 하나씩 틀려 보며 로그에 남는 오류 코드를 모았다.

| 오류 코드 | 까닭 |
|---|---|
| `access_denied` | 사용자가 거절했다 |
| `authorization_request_not_found` | 시작한 로그인을 세션에서 찾지 못했다 |
| `invalid_grant` | 코드가 틀렸거나 이미 썼다 |
| `invalid_token_response` | 우리 시크릿이 틀렸다 |

가장 자주 만나는 것은 둘째다. `state`가 다를 때도 이 코드가 나온다. Spring은 돌아온 `state`로 세션에 적어 둔 로그인을 찾기 때문에, 값이 다르면 그런 로그인이 없다고 답한다. 로그인 화면을 오래 띄워 두어 세션이 끝났을 때와 세션 쿠키가 콜백에 실리지 않았을 때도 마찬가지다. 탭 둘에서 로그인을 시작해도 겪는다. 세션에는 마지막에 시작한 로그인만 남아서, 먼저 연 탭에서 로그인하면 짝을 찾지 못한다. 사용자의 잘못이 아니니 처음부터 다시 해 달라고 안내하면 된다.

### 운영에 올렸더니 주소가 다를 때

내 컴퓨터에서는 되던 로그인이 운영 서버에서는 인가 서버의 "잘못된 redirect_uri" 화면에서 멈출 때가 있다. HTTPS는 앞에 선 프록시가 맡고, 새싹농장 웹은 그 뒤에서 평범한 HTTP로 요청을 받는 구조에서 생긴다. Spring은 자기가 받은 요청의 주소로 돌아올 주소를 짓는다. 그래서 `https://farm.saessak.example`이 아니라 `http://localhost:8090`으로 시작하는 주소를 인가 서버에 보낸다.

프록시가 원래의 주소를 `X-Forwarded-Proto`와 `X-Forwarded-Host` 헤더에 적어 주고, 앱은 [이 헤더를 보게](https://docs.spring.io/spring-boot/how-to/webserver.html#howto.webserver.use-behind-a-proxy-server) 하면 풀린다.

```yaml
server.request.header.forwarded.strategy: web-server   # 4.1까지는 server.forward-headers-strategy: native
```

같은 헤더를 붙여 보냈을 때, 이 줄을 적기 전에는 돌아올 주소가 `http://localhost:8090/…`이었고 적은 뒤에는 `https://farm.saessak.example/…`이었다. 이 헤더는 밖에서 온 요청이 지어내 적을 수도 있다. 프록시가 들어온 값을 지우고 새로 적게 해 둔다.

::: details 다 모은 보안 설정
```kotlin
@Configuration
class SecurityConfig {
    @Bean
    fun filterChain(
        http: HttpSecurity,
        farmUsers: FarmOidcUserService,
        registrations: ClientRegistrationRepository,
    ): SecurityFilterChain {
        http.csrf { it.spa() }   // Kotlin DSL에는 아직 spa()가 없어서 따로 적는다
        http {
            authorizeHttpRequests {
                authorize("/", permitAll)
                authorize("/index.html", permitAll)   // "/"를 열면 서버 안에서 이 파일로 넘어간다
                authorize("/login-failed", permitAll)
                authorize("/error", permitAll)
                authorize("/owner/**", hasRole("farm-owner"))
                authorize(anyRequest, authenticated)
            }
            oauth2Login {
                userInfoEndpoint { oidcUserService = farmUsers }
                authenticationFailureHandler = LoginFailureHandler()
            }
            exceptionHandling {
                defaultAuthenticationEntryPointFor(HttpStatusEntryPoint(HttpStatus.UNAUTHORIZED), pathPattern("/bff/**"))
            }
            logout {
                logoutSuccessHandler = OidcClientInitiatedLogoutSuccessHandler(registrations)
                    .apply { setPostLogoutRedirectUri("{baseUrl}/") }
            }
        }
        return http.build()
    }
}
```

`pathPattern`은 `PathPatternRequestMatcher`에 있는 함수다. `BffErrors`에는 API가 거절했을 때의 처리도 하나 더해 둔다. 없으면 API의 403이 화면에는 500으로 보인다.

```kotlin
/** API가 거절했다. 화면에 그대로 전하되, 다시 로그인해도 풀리지 않는 401은 502로 바꾼다 */
@ExceptionHandler(RestClientResponseException::class)
fun rejectedByApi(e: RestClientResponseException): ResponseEntity<Void> {
    val status = e.statusCode.value()
    if (status == 401) log.error("API가 토큰을 받아 주지 않는다: {}", e.responseHeaders?.getFirst("WWW-Authenticate"))
    return ResponseEntity.status(if (status == 401) 502 else status).build()
}
```
:::

::: tip 핵심 정리
- 설정에는 앱의 이름과 시크릿, 스코프, 발급자를 적는다. 인가 서버의 주소는 설정 문서에서 읽고, 돌아올 주소와 `state`, `nonce`, PKCE는 Spring이 정해 둔 대로 한다.
- 로그인은 필터 셋이 나눠 맡는다. 하나는 막고, 하나는 인가 서버로 보내고, 하나는 돌아온 코드를 받아 끝낸다. 로그에서 어디까지 갔는지 보면 멈춘 걸음을 안다.
- 회원은 `(iss, sub)`의 짝으로 찾고, 로그인 방법은 회원 표와 나눠 적는다. 이메일이 같다고 합치면 계정을 빼앗기므로, 두 계정에 모두 로그인해 보인 사람만 잇는다.
- 토큰은 세션에 두고 화면에는 세션 쿠키만 준다. 쿠키는 `Lax`로 두고 남은 빈틈은 CSRF 토큰으로 메운다.
- 리프레시 토큰을 교체하는 인가 서버라면 갱신을 한 번에 하나만 하게 잠근다. 서버가 여러 대면 토큰과 잠금을 함께 보는 저장소로 옮긴다.
- 로그아웃할 때 인가 서버의 로그인까지 끝내야 다음에 비밀번호를 묻는다. 이미 나간 액세스 토큰은 만료될 때까지 통한다.
:::

## 다음 챕터

[20장](/study/oauth/20-spring-resource-server)에서는 반대편으로 건너가, 이 웹이 부른 새싹농장 API가 토큰을 확인하고 남의 밭을 지키게 만든다.
