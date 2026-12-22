---
title: "Spring으로 API 지키기"
description: "토큰을 받은 API에서 Spring이 확인해 주는 것과 우리가 적어야 하는 것을 실제 응답으로 가려내고, 스코프와 역할과 밭의 주인을 확인한 다음, 다른 API를 부를 토큰으로 바꾼다."
date: 2026-12-22
tags: [OAuth, JWT, Spring Security, Kotlin, API 보안]
prev: /study/oauth/19-spring-login
next: /study/oauth/21-kakao-naver-login
---

# Spring으로 API 지키기

## 면접 질문

::: details Q1. (기본) Spring으로 만든 API는 받은 JWT에서 무엇을 확인하고 무엇을 확인하지 않는가?
`issuer-uri`만 적으면 서명, 발급자, 만료를 확인한다. 대상(`aud`)은 우리 API의 이름을 `audiences`로 알려 주어야 확인하고, 스코프는 주소마다 규칙을 적어야 확인한다. 이 자료가 이 사용자의 것인지는 Spring이 알 수 없으므로 우리 코드로 확인한다. 토큰이 폐기됐는지도 보지 않는다.
:::

::: details Q2. (기본) `audiences`를 적지 않은 API에는 어떤 토큰이 통과하는가?
같은 인가 서버가 내준 토큰이면 우리 API에 쓰라고 나온 것이 아니어도 통과한다. 로그인만 하고 받은 토큰, 다른 API의 토큰, 심지어 API에 보내면 안 되는 ID 토큰까지 통한다. 서명도 발급자도 만료도 모두 맞고 `aud`만 다른데, 그 `aud`를 보지 않기 때문이다.
:::

::: details Q3. (기본) `hasAuthority("SCOPE_fields.write")`와 `hasRole("farm-owner")`는 무엇이 다른가?
앞의 것은 앱이 받은 허락을, 뒤의 것은 사용자의 역할을 본다. Spring은 토큰의 `scope`를 `SCOPE_`로 시작하는 권한으로 저절로 바꿔 준다. 역할은 인가 서버마다 담는 자리가 달라서, 변환기를 붙여 `ROLE_`로 시작하는 권한으로 옮겨 적어야 한다.
:::

::: details Q4. (응용) `fields.write` 스코프를 확인하는 API인데 준호가 민지의 밭 이름을 바꿨다. 무엇이 빠졌는가?
이 밭이 이 사람의 것인지 묻지 않았다. 스코프는 앱이 밭을 고치는 일을 허락받았다는 뜻이고, 준호가 새싹농장 웹을 써도 그 스코프가 든 토큰이 나온다. 자료를 번호로 찾을 때마다 토큰의 `sub`가 주인인지 함께 확인해야 한다.
:::

::: details Q5. (응용) API가 403과 `insufficient_scope`를 돌려주었다. 스코프를 더 받으면 풀리는가?
꼭 그렇지는 않다. Spring은 스코프가 모자랄 때만이 아니라 역할이 없을 때도, 남의 자료일 때도 같은 말을 돌려준다. 토큰의 `scope`에 필요한 것이 이미 들어 있다면 스코프를 더 요청해도 같은 답을 받으므로 역할과 주인을 본다.
:::

::: details Q6. (응용) 받은 토큰을 다음 API에 그대로 넘기면 안 되는 까닭은? 그 대신 어떻게 하는가?
다음 API가 `aud`를 제대로 본다면 자기 이름이 없으니 거절한다. 통하게 하려고 `aud`에 이름을 여럿 적으면 한 곳에서 샌 토큰이 나머지까지 연다. 받은 토큰을 인가 서버에 내고 다음 API에 쓸 새 토큰으로 바꾼다. 누구의 일인지는 그대로 남고, 쓰는 쪽과 쓸 곳만 바뀐다.
:::

::: details Q7. (응용) `jwt()`를 쓴 테스트가 모두 통과했다. 토큰을 확인하는 일도 시험된 것인가?
아니다. `jwt()`는 확인을 마친 토큰이 있다고 치고 시작하므로 서명, 발급자, 대상, 만료를 모두 건너뛴다. `audiences`를 빠뜨린 API도 통과한다. 권한 규칙은 이것으로 시험하고, 토큰 확인은 진짜 토큰으로 따로 시험한다.
:::

::: info 학습 목표
- 토큰에서 Spring이 저절로 확인하는 것과 우리가 적어야 하는 것을 구분할 수 있다.
- 스코프, 역할, 자료의 주인을 확인하는 규칙을 알맞은 자리에 적을 수 있다.
- 401과 403에 붙은 헤더를 읽고 원인을 좁힐 수 있다.
- 다른 API를 부를 때 토큰을 그대로 넘기는 것과 바꾸는 것을 비교할 수 있다.
- 토큰을 스스로 확인하기와 인가 서버에 물어보기 가운데 하나를 고를 수 있다.
:::

::: tip 시작하기 전에
[9장](/study/oauth/09-token-lifecycle) 3절에서 API가 확인할 여섯 가지를, [19장](/study/oauth/19-spring-login)에서 이 API를 부르는 웹을 먼저 읽는다. [부록의 실습 환경](/study/oauth/appendix-lab)도 띄워 둔다.
:::

19장의 새싹농장 웹은 민지의 토큰을 붙여 `http://localhost:8092/fields`를 불렀다. 이번에는 그 요청을 받는 쪽, 새싹농장 API를 만든다.

이 API를 부르는 것은 웹만이 아니다. 휴대폰 앱도 부르고, 다른 회사가 만든 수확일지도 부른다. 누가 들고 왔든 토큰만 보고 들여보낼지 정해야 한다. 그때 확인할 것을 9장에서 여섯 가지로 적었다. 서명, 발급자, 대상, 만료, 스코프, 그리고 자료의 주인이다. 이 목록을 Spring으로 옮기면서 어디까지 Spring이 맡아 주고 어디부터 우리가 적어야 하는지 가려 본다.

예제는 19장과 같은 버전으로 돌렸고, API는 `localhost:8092`에서 돈다.

## 1. 자원 서버 설정

의존성은 둘이다.

```kotlin
implementation("org.springframework.boot:spring-boot-starter-webmvc")
implementation("org.springframework.boot:spring-boot-starter-security-oauth2-resource-server")
```

19장의 `…-oauth2-client`가 토큰을 받아 오는 쪽이었다면, 이것은 들어온 토큰을 확인하는 쪽이다. 설정에는 우선 믿을 발급자 하나만 적는다.

```yaml
server:
  port: 8092

spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          issuer-uri: http://localhost:8180/realms/saessak
```

밭을 담아 둘 곳과 컨트롤러를 만든다.

```kotlin
/** 밭 하나. owner는 주인의 sub다 */
data class Field(val id: Long, val name: String, @JsonIgnore val owner: String)
data class FieldName(val name: String)

/** 이야기를 짧게 하려고 메모리에 둔다. 실제로는 데이터베이스에 둔다 */
@Component
class Fields {
    private val rows = ConcurrentHashMap<Long, Field>()
    private val lastId = AtomicLong()

    fun ownedBy(sub: String) = rows.values.filter { it.owner == sub }
    fun add(name: String, owner: String) = Field(lastId.incrementAndGet(), name, owner).also { rows[it.id] = it }
    fun rename(id: Long, name: String) = rows.computeIfPresent(id) { _, field -> field.copy(name = name) }
}

@RestController
@RequestMapping("/fields")
class FieldController(private val fields: Fields) {
    @GetMapping
    fun list(@AuthenticationPrincipal jwt: Jwt) = fields.ownedBy(jwt.subject!!)

    @PostMapping
    fun add(@RequestBody field: FieldName, @AuthenticationPrincipal jwt: Jwt) = fields.add(field.name, owner = jwt.subject!!)

    @PutMapping("/{id}")
    fun rename(@PathVariable id: Long, @RequestBody field: FieldName) = fields.rename(id, field.name)
}
```

19장에서 `OidcUser`를 받던 자리에 여기서는 `Jwt`가 온다. 확인을 마친 액세스 토큰이다. `jwt.subject`는 토큰의 `sub`, 곧 이 요청이 누구의 일인지를 가리킨다. 이 API는 발급자 하나만 믿으므로 주인을 `sub`만으로 적었다. 발급자가 여럿이라면 19장처럼 `(iss, sub)`로 찾은 회원 번호를 적는다.

앱을 띄우고 토큰 없이 한 번 불러 본다. 그다음 민지의 토큰을 받아 밭을 하나 만들고 목록을 연다. `login.py`는 부록의 실습 환경에 있는 것이다.

```bash
curl -i localhost:8092/fields                   # HTTP/1.1 401

TOKEN=$(python3 login.py saessak farm-web minji --scope "openid fields.read fields.write" --quiet \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['access_token'])")
curl localhost:8092/fields -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" -d '{"name":"앞밭"}'      # {"id":1,"name":"앞밭"}
curl localhost:8092/fields -H "Authorization: Bearer $TOKEN"    # [{"id":1,"name":"앞밭"}]
```

보안에 관한 코드는 한 줄도 없는데 토큰 없는 요청은 막혔고, 만든 밭은 민지의 것이 되었다.

### 인가 서버를 부르는 때

19장의 웹은 켜질 때 설정 문서를 읽었다. API는 그러지 않는다. 첫 토큰이 왔을 때 비로소 `issuer-uri`로 찾아가 설정 문서와 공개 키 목록을 읽고 기억해 둔다. 그 뒤로는 기억한 키로 서명을 확인하므로, 요청마다 인가 서버를 부르지 않는다. 목록은 5분이 지났거나 모르는 `kid`를 만났을 때 다시 읽는다. 그때 인가 서버가 멈춰 있으면, 기억하던 목록도 더는 쓰지 않고 500으로 답한다.

그래서 인가 서버가 멈춰 있어도 API는 켜진다. 다만 그때 온 토큰은 확인할 키가 없어서 500으로 끝난다. 토큰이 틀린 것이 아니라 틀렸는지 알아보지 못한 것이니 401이 아니다.

### 요청이 지나는 문 셋

여기서도 컨트롤러 앞에 필터가 서 있다. 이번에 일하는 것은 `BearerTokenAuthenticationFilter`다. `Authorization` 헤더에서 토큰을 꺼내 확인하고, 이 요청이 끝날 때까지만 누구의 일인지 기억한다. 세션에 적어 두지 않으므로 다음 요청은 처음부터 다시 확인한다.

![토큰을 붙인 요청이 토큰 확인, 주소마다의 규칙, 메서드의 규칙을 차례로 지나 컨트롤러에 닿는 모습](/images/study-oauth/20-gates-light.png)
![토큰을 붙인 요청이 토큰 확인, 주소마다의 규칙, 메서드의 규칙을 차례로 지나 컨트롤러에 닿는 모습](/images/study-oauth/20-gates-dark.png)

토큰을 확인하는 것은 문 셋 가운데 첫째일 뿐이다. 그다음에는 이 주소에 필요한 스코프가 있는지, 마지막에는 이 사람이 이 밭에 그 일을 해도 되는지 묻는다. 방금 만든 API에는 첫째 문밖에 없고, 그 문도 아직 반쯤 열려 있다.

## 2. 무엇을 확인하고 무엇을 확인하지 않나

같은 API에 민지의 다른 토큰 둘을 넣어 보자. 하나는 새싹농장 웹에 로그인만 하고 받은 액세스 토큰이다. 스코프에 `openid`만 적어 요청했으니 밭을 보겠다고 한 적이 없다. 다른 하나는 ID 토큰이다. [11장](/study/oauth/11-why-oidc)에서 보았듯 로그인한 앱만 읽는 것이고 API에 보낼 것이 아니다. 둘 다 거절해야 맞는데, 둘 다 이렇게 돌아왔다.

```http
HTTP/1.1 200
[{"id":1,"name":"앞밭"}]
```

민지의 밭이 그대로 나왔다. 두 토큰은 같은 인가 서버가 서명했고, 발급자도 맞고, 기한도 남았다. 어긋나는 것은 `aud`뿐이다. 로그인만 한 토큰에는 `account`, ID 토큰에는 `farm-web`이라고 적혀 있다. 9장의 말로 하면 남에게 온 편지다. 그런데도 Spring이 뜯어 본 까닭은 우리 API의 이름을 모르기 때문이다. 알려 준 적이 없으니 견줄 수 없고, 견줄 수 없는 확인은 말없이 건너뛴다.

그러니 이름을 [적어 준다](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html#_supplying_audiences).

```yaml
jwt:
  issuer-uri: http://localhost:8180/realms/saessak
  audiences: farm-api
```

같은 토큰을 다시 보내니 결과가 갈렸다.

| 보낸 토큰 | `aud` | 적기 전 | 적은 뒤 |
|---|---|---:|---:|
| 밭 스코프를 받은 토큰 | `farm-api`, `account` | 200 | 200 |
| 로그인만 한 토큰 | `account` | 200 | 401 |
| ID 토큰 | `farm-web` | 200 | 401 |

거절한 까닭은 헤더에 적혀 온다. 응답은 필요한 줄만 남기고 긴 헤더는 줄을 나눴다.

```http
HTTP/1.1 401
WWW-Authenticate: Bearer error="invalid_token",
  error_description="An error occurred while attempting to decode the Jwt: The aud claim is not valid"
```

### 인가 서버도 함께 맞춘다

`audiences`를 적자마자 멀쩡하던 요청까지 모두 401이 되기도 한다. 인가 서버가 `aud`에 우리 API의 이름을 넣어 주지 않았을 때다. [16장](/study/oauth/16-token-protection) 1절에서 본 대로 `aud`를 적는 것은 인가 서버의 일이고, Keycloak은 따로 정해 주지 않으면 우리 API를 모른다. 실습 환경은 `fields.read`나 `fields.write`를 허락받은 토큰에 `farm-api`가 들어가게 해 두었다. 넣는 방법은 [Keycloak 스터디 9장](/study/keycloak/09-client-scope-mapper)에 있다. 급하다고 `audiences`를 지우면 요청은 다시 통하지만 방금 본 구멍도 함께 열린다.

### 여섯 가지에 대보면

9장의 목록에 대보면 우리에게 남은 일이 보인다.

| 확인할 것 | 누가 확인하나 | 우리가 적을 것 |
|---|---|---|
| 서명 | Spring | `issuer-uri` |
| 발급자 | Spring | `issuer-uri` |
| 대상 | 이름을 알려 주면 Spring | `audiences` |
| 만료 | Spring | 없다 |
| 스코프 | 규칙을 적으면 Spring | 주소마다의 규칙 |
| 주인 | 우리 코드 | 자료를 찾는 코드 |

위의 넷은 설정으로 끝났고, 아래 둘은 3절에서 적는다. 서명은 따로 정하지 않으면 `RS256`만 받고, 만료에는 서버끼리 시계가 어긋날 때를 위해 1분의 여유를 둔다. 표에 없는 것도 하나 있다. 이 토큰이 폐기됐는지다. 9장에서 보았듯 스스로 확인하는 API는 알 수 없으므로, 꼭 알아야 한다면 6절의 방법을 쓴다.

16장의 소유 증명 토큰이 왔을 때도 걱정하지 않아도 된다. 열쇠의 지문(`cnf`)이 적힌 토큰을 증명 없이 `Bearer`로 내면 거절해야 하는데, Spring은 따로 켜지 않아도 401로 돌려보냈다. DPoP 증명까지 확인하며 받아 주려면, 3절에 나올 보안 설정의 `oauth2ResourceServer` 안에 [`dPoP { }`](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/dpop-tokens.html)를 더한다. 6.5와 7.0에서는 저절로 켜졌지만 7.1부터는 적어야 켜진다.

## 3. 스코프와 역할로 막기

첫째 문을 지난 토큰은 새싹농장 API에 쓰라고 나온 진짜 토큰이다. 그렇다고 무엇이든 하게 둘 수는 없다. [4장](/study/oauth/04-what-oauth-solves)에서 API가 물을 것을 둘로 나눴다. 이 앱이 이 일을 허락받았는가, 그리고 이 사람이 이 일을 해도 되는 사람인가.

### 앱이 받은 허락: 스코프

첫 물음의 답은 토큰의 `scope`에 있다. Spring은 토큰을 확인하면서 `scope`에 적힌 이름마다 앞에 `SCOPE_`를 붙여 권한으로 바꿔 둔다. 보안 설정에는 주소마다 어떤 권한이 있어야 하는지 적는다.

```kotlin
import org.springframework.security.config.annotation.web.invoke   // http { } 문법에 필요하다

@Configuration
@EnableMethodSecurity   // 뒤에서 쓸 @PreAuthorize를 켠다
class SecurityConfig {
    @Bean
    fun filterChain(http: HttpSecurity): SecurityFilterChain {
        http {
            authorizeHttpRequests {
                authorize("/error", permitAll)
                authorize(GET, "/fields/**", hasAuthority("SCOPE_fields.read"))
                authorize(POST, "/fields/**", hasAuthority("SCOPE_fields.write"))
                authorize(PUT, "/fields/**", hasAuthority("SCOPE_fields.write"))
                authorize(anyRequest, authenticated)
            }
            oauth2ResourceServer { jwt { } }
            sessionManagement { sessionCreationPolicy = STATELESS }
        }
        return http.build()
    }
}
```

`STATELESS`는 세션을 만들지 않는다는 뜻이다. 토큰이 요청마다 오니 기억해 둘 것이 없다. CSRF 설정이 보이지 않는 것도 같은 까닭이다. CSRF는 브라우저가 저절로 붙이는 쿠키를 노리는데 이 API는 쿠키로 로그인하지 않는다. Spring도 토큰이 실린 요청은 그 검사에서 뺀다.

이제 `fields.read`만 받은 토큰으로 밭 이름을 고치려 하면 403이 나온다.

### 사람의 역할

밭을 새로 만드는 일은 농장주만 할 수 있게 하자. 누가 농장주인지는 스코프에 없다. 19장에서 본 것처럼 Keycloak은 역할을 `realm_access`라는 클레임에 따로 적는다. 이 자리는 인가 서버마다 달라서 Spring이 저절로 읽어 주지 않는다. 권한으로 옮겨 적는 변환기를 만든다.

```kotlin
/** scope는 SCOPE_로, Keycloak의 역할은 ROLE_로 시작하는 권한으로 바꾼다 */
class ScopesAndRoles : Converter<Jwt, Collection<GrantedAuthority>> {
    private val scopes = JwtGrantedAuthoritiesConverter()   // Spring이 기본으로 쓰는 변환기

    override fun convert(jwt: Jwt): Collection<GrantedAuthority> {
        val roles = jwt.getClaimAsMap("realm_access")?.get("roles") as? List<*>
        return scopes.convert(jwt).orEmpty() + roles.orEmpty().map { SimpleGrantedAuthority("ROLE_$it") }
    }
}
```

`SecurityConfig` 안에 빈으로 등록하면 자원 서버가 알아서 가져다 쓴다.

```kotlin
@Bean
fun jwtAuthenticationConverter() =
    JwtAuthenticationConverter().apply { setJwtGrantedAuthoritiesConverter(ScopesAndRoles()) }
```

그다음 밭을 만드는 메서드에 규칙을 붙인다. 이것이 그림의 셋째 문이다.

```kotlin
@PostMapping
@PreAuthorize("hasRole('farm-owner')")
fun add(@RequestBody field: FieldName, @AuthenticationPrincipal jwt: Jwt) = fields.add(field.name, owner = jwt.subject!!)
```

민지는 밭을 만들었고, 작업자인 준호는 똑같은 스코프가 든 토큰으로도 403을 받았다.

### 이 밭의 주인인가

스코프도 보고 역할도 본다. 이것으로 충분할까? 4장 2절의 준호를 다시 불러 보자. 준호가 새싹농장 웹에서 받은 토큰에도 `fields.write`가 들어 있다. 웹이 밭을 고치는 일을 허락받았다는 뜻이지, 준호가 어느 밭의 주인이라는 뜻은 아니다. 준호의 토큰으로 민지의 1번 밭 이름을 바꿔 보았다.

```http
PUT /fields/1 HTTP/1.1
Host: localhost:8092
Authorization: Bearer eyJhbGciOiJSUzI1NiIs…
Content-Type: application/json

{"name":"준호네 밭"}
```

```http
HTTP/1.1 200
{"id":1,"name":"준호네 밭"}
```

바뀌었다. 민지가 목록을 여니 자기 밭의 이름이 "준호네 밭"으로 나왔다. 토큰에는 흠이 없었고 규칙도 모두 지켰다. 1번 밭이 누구의 것인지 아무도 묻지 않았을 뿐이다.

그 답은 토큰에 없고 새싹농장의 자료에만 있다. 그래서 `Fields`에 주인인지 답하는 함수를 더하고, 고치는 메서드에 규칙을 붙인다.

```kotlin
fun isOwner(id: Long, sub: String) = rows[id]?.owner == sub
```

```kotlin
@PutMapping("/{id}")
@PreAuthorize("@fields.isOwner(#id, authentication.name)")
fun rename(@PathVariable id: Long, @RequestBody field: FieldName) = fields.rename(id, field.name)
```

따옴표 안은 메서드를 부르기 전에 Spring이 [풀어 보는 식](https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html)이다. `@fields`는 `Fields` 빈을, `#id`는 이 메서드의 인자를 가리키고, `authentication.name`은 토큰의 `sub`다. 같은 요청을 다시 보내니 준호는 403, 민지는 200이었다.

목록에서도 같은 것을 묻는다. 주소에 번호가 없으니 막을 것이 없어 보이지만, 모든 밭을 찾아서 내주면 남의 밭이 섞인다. 1절의 `list`는 처음부터 `sub`로 찾게 했으므로 준호에게는 빈 목록이 나왔다. 하나를 찾을 때도 번호와 주인을 함께 조건으로 걸어 두면 확인을 따로 떠올리지 않아도 된다.

실제 농장에는 주인만 있지 않다. 민지가 준호에게 3번 밭만 맡기고 싶을 수도 있다. 누가 어느 밭에 무엇을 할 수 있는지가 이렇게 얽히면 그 관계만 따로 저장하고 묻는 방법이 있다. [Zanzibar 스터디](/study/zanzibar/)가 그 이야기를 다룬다.

## 4. 거절하는 응답

지금까지 나온 거절을 한자리에 모아 보자. 본문은 모두 비어 있고, 까닭은 `WWW-Authenticate` 헤더에 있다.

| 보낸 것 | 상태 | `error` |
|---|---:|---|
| 토큰 없음 | 401 | 없음 |
| 글자를 고친 토큰 | 401 | `invalid_token` |
| 다른 발급자의 토큰 | 401 | `invalid_token` |
| 기한이 지난 토큰 | 401 | `invalid_token` |
| `aud`가 다른 토큰 | 401 | `invalid_token` |
| 스코프가 모자란 토큰 | 403 | `insufficient_scope` |
| 역할이 없거나 남의 밭 | 403 | `insufficient_scope` |

401은 토큰을 받아 줄 수 없다는 말이고, 403은 토큰은 맞지만 이 일은 안 된다는 말이다. 앱은 401을 받으면 토큰을 갱신해 보고, 403이면 갱신하지 않는다. 9장에서 정한 약속 그대로다.

맨 아랫줄은 조심해서 읽는다. 준호가 남의 밭을 고치려 했을 때 온 응답이다.

```http
HTTP/1.1 403
WWW-Authenticate: Bearer error="insufficient_scope",
  error_description="The request requires higher privileges than provided by the access token."
```

스코프가 모자란다고 읽히지만 준호의 토큰에 모자란 스코프는 없다. Spring은 역할이 없을 때도, 주인이 아닐 때도 같은 말을 쓴다. 이 말만 믿고 스코프를 더 요청하면 같은 벽에 다시 부딪힌다. 403을 만나면 토큰의 `scope`부터 펼쳐 보고, 필요한 것이 이미 있으면 역할과 주인을 의심한다.

모든 거절이 같은 말이라 좋은 점도 있다. 준호가 있지도 않은 99번 밭을 고치려 했을 때도 똑같은 403이 왔다. 응답만 보아서는 그 번호의 밭이 있는지 없는지 알 수 없다.

### 토큰이 없을 때 알려 주는 것

토큰 없이 부른 요청에는 오류 이름 대신 주소가 하나 온다.

```http
HTTP/1.1 401
WWW-Authenticate: Bearer resource_metadata="http://localhost:8092/.well-known/oauth-protected-resource"
```

`resource_metadata`는 이 API에 쓸 토큰을 어디서 받는지 알려 주는 안내 문서의 주소다. Spring Security 7이 저절로 붙이고 문서까지 내준다. 미리 약속한 앱에는 필요 없는 값이지만, 처음 보는 API에 스스로 붙어야 하는 AI 에이전트는 여기서 출발한다. 그 이야기는 [28장](/study/oauth/28-ai-agents)에서 이어진다.

### 상태 코드가 둔갑할 때

상태 코드가 사실과 다르게 나가는 일도 있다. 3절의 설정에서 `/error`를 열어 두지 않으면 서버의 오류가 401로 둔갑한다. 19장의 웹에서 본 것과 같은 까닭이다. 거꾸로 틀린 토큰이 500이 되기도 한다. 바깥에 열린 API를 지키려고 손을 대다가 만나는 고장이다.

::: details 모르는 kid가 몰려오거나 인가 서버가 멈출 때를 대비한 디코더
[14장](/study/oauth/14-discovery-jwks-userinfo) 3절의 함정이 Spring에도 있다. 모르는 `kid`를 단 토큰이 올 때마다 공개 키 목록을 다시 읽는 것이다. 지어낸 `kid`를 단 토큰 100개를 보냈더니 API가 인가 서버에 100번 다녀왔다. 그래서 다시 읽는 횟수에 제한을 건다.

제한만 걸면 새 문제가 생긴다. 100개 가운데 99개가 500이 되었다. 제한에 걸려 읽지 못한 것을 Spring이 서버의 고장으로 보기 때문이다. 이 경우만 잘못된 토큰으로 바꿔 던지자 100개 모두 401이 되었고 인가 서버에는 한 번만 다녀왔다.

디코더를 직접 만드는 김에 1절에서 본 것도 고친다. `outageTolerant`를 더하면 목록을 다시 읽지 못하는 동안 옛 목록으로 버틴다. 인가 서버로 가는 길을 끊고 목록의 기한이 지나기를 기다려 보니, 더하지 않은 API는 500이었고 더한 API는 200이었다. `SecurityConfig` 안에 빈으로 등록한다.

```kotlin
@Bean
fun jwtDecoder(): JwtDecoder {
    // 공개 키 목록은 30초에 두 번까지만 읽고, 읽지 못하는 동안에는 한 시간까지 옛 목록으로 버틴다
    val source = JWKSourceBuilder.create<SecurityContext>(URI(keys).toURL())
        .rateLimited(30_000).outageTolerant(3_600_000).build()
    val decoder = NimbusJwtDecoder.withJwkSource(source).build()
    // 디코더를 직접 만들면 발급자와 대상 확인도 직접 넣는다
    decoder.setJwtValidator(
        DelegatingOAuth2TokenValidator(JwtValidators.createDefaultWithIssuer(issuer), JwtAudienceValidator("farm-api")),
    )
    return JwtDecoder { token ->
        try {
            decoder.decode(token)
        } catch (e: JwtException) {
            // 읽기를 미룬 것은 서버의 고장이 아니다. 모르는 키로 서명한 토큰으로 보고 401로 답하게 한다
            val limited = generateSequence<Throwable>(e) { it.cause }.any { it is RateLimitReachedException }
            throw if (limited) BadJwtException("unknown key", e) else e
        }
    }
}
```

`issuer`는 발급자의 주소, `keys`는 공개 키 목록의 주소다. `SecurityContext`는 Spring의 것이 아니라 `com.nimbusds.jose.proc`에 있는 것을 가져온다. 이 빈을 두면 `application.yml`의 `audiences`는 쓰이지 않으므로 대상 확인을 빠뜨리지 않게 조심한다. 제한에는 값도 있다. 방금 목록을 두 번 읽은 API는 새 키로 서명한 진짜 토큰도 길게는 30초 동안 거절한다.
:::

## 5. 다른 API를 부를 때

민지가 3번 밭을 열고 "준호에게 알리기"를 누른다. 알림을 보내는 일은 [5장](/study/oauth/05-roles-and-terms)에서 만난 알림 API가 맡고 있다. 인가 서버에는 `farm-notify`라는 이름으로 등록했고 `localhost:8093`에서 돈다. 여기서는 알림 서비스라고 부르자. 새싹농장 API가 이 서비스를 부르려면 무엇을 내밀어야 할까?

### 받은 토큰을 그대로 넘기면

손에 든 것은 민지의 요청에 실려 온 토큰이다. 그대로 넘겨 보니 알림 서비스는 401로 거절했고, 민지에게는 500이 돌아갔다. 알림 서비스도 2절처럼 `audiences`에 자기 이름을 적어 두었는데 토큰의 `aud`에는 그 이름이 없다. 제대로 거절한 것이다.

처음부터 `aud`에 두 이름을 다 적으면 통하기는 한다. 그 대신 16장에서 본, 한 곳에서 새면 두 곳이 열리는 토큰이 된다. 새싹농장 API가 자기 이름으로 토큰을 받아 내는 길도 있지만, 그러면 [8장](/study/oauth/08-client-credentials-device-flow)에서 본 것처럼 민지가 사라진다. 알림 서비스는 누가 보내 달라는 알림인지 알 수 없다.

필요한 것은 민지의 일이라고 적혀 있으면서 알림 서비스에서만 통하는 토큰이다. 받은 토큰을 인가 서버에 내고 이런 새 토큰을 받는 방법을 **토큰 교환**(Token Exchange)이라 하고, [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693.html)이 정했다. 괄호 안의 번호는 아래 그림의 번호와 같다.

새싹농장 웹이 토큰 A를 붙여 알림을 부탁하면(1), 새싹농장 API는 여느 때처럼 토큰을 확인하고 민지의 밭인지 본다(2). 그다음 토큰 A를 인가 서버에 내면서 알림 서비스에 쓸 토큰을 청한다(3). 받은 토큰 B를(4) 붙여 알림 서비스를 부르면(5), 알림 서비스는 자기에게 온 토큰인지 확인하고 민지의 일이라는 것도 안다(6).

![새싹농장 API가 민지의 토큰을 인가 서버에서 알림 서비스용 토큰으로 바꿔 알림 서비스를 부르는 순서](/images/study-oauth/20-token-exchange-light.png)
![새싹농장 API가 민지의 토큰을 인가 서버에서 알림 서비스용 토큰으로 바꿔 알림 서비스를 부르는 순서](/images/study-oauth/20-token-exchange-dark.png)

3번의 요청은 이렇게 생겼다. 읽기 쉽게 파라미터마다 줄을 나누고 인코딩을 풀었다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Authorization: Basic ZmFybS1hcGk6ZmFybS1hcGktc2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:token-exchange
&scope=notify.send
&requested_token_type=urn:ietf:params:oauth:token-type:access_token
&subject_token=eyJhbGciOiJSUzI1NiIs…
&subject_token_type=urn:ietf:params:oauth:token-type:access_token
&audience=farm-notify
```

`subject_token`이 바꿀 토큰이고 `audience`가 새 토큰을 쓸 곳이다. 토큰을 달라고 하는 이 자리에서는 새싹농장 API도 클라이언트라서, 등록해 둔 이름과 시크릿을 `Authorization` 헤더에 담아 함께 낸다. 두 토큰을 나란히 놓으면 무엇이 바뀌었는지 보인다.

| 클레임 | 토큰 A | 토큰 B |
|---|---|---|
| `sub` | 민지 | 민지 |
| `azp` | `farm-web` | `farm-api` |
| `aud` | `farm-api`, `account` | `farm-notify` |
| `scope` | `fields.read`, `fields.write` | `notify.send` |
| `exp` | 1797908914 | 1797908914 |

사람은 그대로이고, 쓰는 쪽과 쓸 곳이 한 칸씩 옮겨 갔다. 만료 시각도 같으니 바꾼다고 수명이 늘지는 않는다. `scope`에 딸려 온 `profile`과 `email`은 표에서 뺐다.

### Spring으로 바꾸기

토큰을 바꾸는 것은 클라이언트의 일이므로, API에도 19장에서 쓴 `spring-boot-starter-security-oauth2-client`와 `spring-boot-starter-restclient`를 더한다. 3절의 보안 설정이 이미 있으므로 API에 로그인 화면이 생기지는 않는다. 그다음 알림 서비스용 토큰을 받을 등록을 적는다.

```yaml
spring:
  security:
    oauth2:
      client:
        registration:
          farm-notify:
            provider: keycloak
            client-id: farm-api
            client-secret: ${FARM_API_SECRET}
            authorization-grant-type: urn:ietf:params:oauth:grant-type:token-exchange
            scope: notify.send
        provider:
          keycloak:
            token-uri: http://localhost:8180/realms/saessak/protocol/openid-connect/token
```

`issuer-uri` 대신 `token-uri`를 적은 것은 일부러다. 등록에 `issuer-uri`를 적으면 API도 19장의 웹처럼 켜질 때 인가 서버를 찾는다. 쓸 주소가 하나뿐이니 그것만 적는다.

코드는 19장의 `farmApi`와 거의 같다. 토큰을 꺼내 붙이는 부품에 이번에는 `farm-notify`라는 등록을 알려 준다.

```kotlin
@Configuration
class NotifyConfig {
    /** 알림 서비스를 부를 때마다, 받은 토큰을 알림 서비스 앞으로 나온 토큰으로 바꿔 붙인다 */
    @Bean
    fun notifyService(builder: RestClient.Builder, manager: OAuth2AuthorizedClientManager): RestClient {
        val tokens = OAuth2ClientHttpRequestInterceptor(manager)
        tokens.setClientRegistrationIdResolver { "farm-notify" }
        return builder.baseUrl("http://localhost:8093").requestInterceptor(tokens).build()
    }

    /** 이 빈이 있어야 토큰 교환을 할 줄 안다 */
    @Bean
    fun tokenExchange() = TokenExchangeOAuth2AuthorizedClientProvider().apply {
        // 받은 토큰의 종류를 Spring은 jwt라고 적어 보내는데, Keycloak은 access_token만 받는다
        setSubjectTokenResolver { (it.principal.principal as Jwt).asAccessToken() }
        // aud에 알림 서비스만 남긴다
        setAccessTokenResponseClient(RestClientTokenExchangeTokenResponseClient().apply {
            setParametersCustomizer { it.add("audience", "farm-notify") }
        })
    }

    private fun Jwt.asAccessToken() = OAuth2AccessToken(BEARER, tokenValue, issuedAt, expiresAt)
}
```

주석을 단 두 줄은 빠뜨리기 쉽다. 첫째 줄이 없으면 Spring은 받은 토큰의 종류를 `…:token-type:jwt`라고 적어 보내고, Keycloak은 400과 함께 `Parameter 'subject_token' supports access tokens only`라고 답한다. 둘째 줄이 없으면 교환은 되지만 `aud`에 `account`가 함께 남아, 16장에서 피하자고 한 쓸 곳이 둘인 토큰이 된다.

컨트롤러는 토큰을 모르는 채로 알림 서비스를 부른다.

```kotlin
data class Notice(val text: String)

/** 민지가 "준호에게 알리기"를 눌렀다 */
@PostMapping("/fields/{id}/notices")
@PreAuthorize("@fields.isOwner(#id, authentication.name)")
fun send(@PathVariable id: Long) {
    notifyService.post().uri("/notices").body(Notice("${id}번 밭을 봐 주세요")).retrieve().toBodilessEntity()
}
```

바꾼 토큰은 Spring이 사용자마다 하나씩 기억했다가, 끝나 갈 때까지 다시 쓴다. 인가 서버를 덜 부르는 대신 알아 둘 것이 있다. 민지가 로그아웃하고 새로 로그인한 뒤에도 앞의 로그인에서 바꾼 토큰이 그대로 나갔다. 어느 로그인에서 나온 토큰인지 적어 두는 `sid`도 옛것이라, [25장](/study/oauth/25-observability)처럼 기록을 따라갈 때 엉뚱한 로그인을 가리킬 수 있다.

인가 서버에는 알림 서비스와 스코프를 등록하고, `farm-api`가 토큰을 바꿔도 된다고 허락해 두어야 한다. 콘솔에서 하는 방법은 [Keycloak 스터디 13장](/study/keycloak/13-token-exchange)에 있다. AI 에이전트가 끼어 서비스를 여럿 거칠 때의 이야기는 28장에서 이어진다.

### 다른 회사의 API라면

알림 서비스가 다른 회사의 것이고 그 회사에 인가 서버가 따로 있다면, 여기서 바꾼 토큰도 통하지 않는다. 그쪽 API는 우리 인가 서버가 서명한 토큰을 믿지 않기 때문이다. 2026년 12월에 나온 [RFC 10092](https://www.rfc-editor.org/rfc/rfc10092.html)는 걸음을 하나 더 둔다. 우리 인가 서버에서는 토큰을 그쪽 인가 서버에 보일 증서로 바꾸고, 그 증서를 그쪽 인가 서버에 내서 그쪽 API에 쓸 토큰을 받는다. 그러려면 두 인가 서버가 서로를 믿기로 미리 약속해 두어야 한다.

## 6. 인트로스펙션으로 바꾸기, 테스트하기

### 요청마다 물어보기

토큰을 스스로 확인하는 API는 토큰이 만료될 때까지 폐기를 모른다. 로그아웃한 사람을 바로 막아야 하거나 불투명 토큰을 받아야 한다면, 9장 4절의 인트로스펙션으로 바꾼다. 설정의 `jwt` 자리에 `opaquetoken`을 적는다.

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        opaquetoken:
          introspection-uri: http://localhost:8180/realms/saessak/protocol/openid-connect/token/introspect
          client-id: farm-api
          client-secret: ${FARM_API_SECRET}
```

보안 설정에서도 `oauth2ResourceServer { jwt { } }`를 `oauth2ResourceServer { opaqueToken { } }`로 바꾼다. 두 방식으로 띄운 API에 민지의 토큰을 보내고, 인가 서버에서 민지를 로그아웃시킨 다음 같은 토큰을 한 번 더 보냈다.

| 확인하는 방법 | 로그아웃 전 | 로그아웃 뒤 |
|---|---:|---:|
| 스스로 확인 | 200 | 200 |
| 인가 서버에 물어보기 | 200 | 401 |

바로 끊기는 대신 값을 치른다. Spring은 받은 답을 기억하지 않으므로 요청 한 번에 인가 서버도 한 번 불린다. 무엇을 고를지는 9장 4절의 표에 대보면 된다.

바꿀 때 손볼 곳도 있다. 컨트롤러가 받는 것이 `Jwt`에서 `OAuth2AuthenticatedPrincipal`로 바뀌고, 3절의 역할 변환기는 JWT용이라 더는 쓰이지 않는다. 대상 확인도 다시 따져 본다. 로그인만 한 토큰은 여기서도 401이었지만 Spring이 `aud`를 본 것은 아니다. 묻는 쪽의 이름이 `aud`에 없으면 Keycloak이 죽은 토큰이라고 답해 주었을 뿐이다. 그렇게 답하지 않는 인가 서버를 쓴다면 응답의 `aud`를 직접 확인한다.

### 인가 서버 없이 시험하기

권한 규칙은 고칠 때마다 시험해야 하는데, 그때마다 Keycloak을 띄우고 로그인할 수는 없다. 테스트에서는 Spring Security의 [`jwt()`](https://docs.spring.io/spring-security/reference/servlet/test/mockmvc/oauth2.html)로 토큰이 있는 것처럼 꾸민다. 의존성에는 `spring-boot-starter-webmvc-test`와 `spring-boot-starter-security-oauth2-resource-server-test`를 더한다.

```kotlin
@SpringBootTest
@AutoConfigureMockMvc
class FieldApiTest(@Autowired val mvc: MockMvc, @Autowired val fields: Fields) {

    /** 진짜 토큰 대신, 적어 준 클레임이 든 토큰을 확인까지 마친 것으로 친다 */
    private fun token(sub: String, scope: String, vararg roles: String) = jwt()
        .jwt { it.subject(sub).claim("scope", scope).claim("realm_access", mapOf("roles" to roles.toList())) }
        .authorities(ScopesAndRoles())

    private fun rename(id: Long, sub: String, scope: String) = mvc.put("/fields/$id") {
        with(token(sub, scope))
        contentType = APPLICATION_JSON
        content = """{"name":"뒷밭"}"""
    }

    @Test
    fun `토큰이 없으면 401`() {
        mvc.get("/fields").andExpect { status { isUnauthorized() } }
    }

    @Test
    fun `고치기 스코프가 있어도 남의 밭은 고치지 못한다`() {
        val id = fields.add("앞밭", owner = "minji").id
        rename(id, "junho", "fields.write").andExpect { status { isForbidden() } }
        rename(id, "minji", "fields.write").andExpect { status { isOk() } }
    }
}
```

변환기를 `authorities(ScopesAndRoles())`로 넘긴 데는 까닭이 있다. `jwt()`는 우리가 빈으로 등록한 변환기를 쓰지 않아서, 넘기지 않으면 역할이 권한으로 바뀌지 않는다.

이 시험이 통과했다고 토큰을 확인하는 일까지 시험된 것은 아니다. `jwt()`는 확인을 마친 토큰이 있다고 치고 시작하므로 서명도 `iss`도 `aud`도 `exp`도 보지 않는다. 2절에서 `audiences`를 빠뜨렸던 API도 이 시험은 모두 통과한다. 그래서 진짜 토큰을 쓰는 시험을 하나는 따로 둔다. 로그인만 한 토큰을 보내 401이 오는지 보면 첫째 문이 닫혀 있는지 알 수 있다.

::: tip 핵심 정리
- `issuer-uri`만 적으면 Spring은 서명, 발급자, 만료를 확인한다. `audiences`까지 적어야 로그인만 한 토큰과 ID 토큰을 거절한다. 인가 서버도 `aud`에 우리 API를 넣어 주어야 한다.
- 스코프는 앱이 받은 허락이므로 주소마다의 규칙으로 본다. 사람의 역할은 변환기로 권한에 옮겨 적어 메서드에서 본다.
- 자료의 주인은 토큰에 적혀 있지 않다. 번호로 자료를 찾는 곳마다 `sub`가 주인인지 함께 확인한다.
- 401은 토큰을 받아 줄 수 없다는 말, 403은 토큰은 맞지만 이 일은 안 된다는 말이다. `insufficient_scope`는 역할이나 주인 때문에도 나온다.
- 다른 API를 부를 때는 받은 토큰을 넘기지 않고 토큰 교환으로 바꾼다. 누구의 일인지는 남고, 쓰는 쪽과 쓸 곳만 바뀐다.
- `jwt()`를 쓰는 시험은 권한 규칙만 본다. 토큰을 확인하는 일은 진짜 토큰으로 따로 시험한다.
:::

## 다음 챕터

[21장](/study/oauth/21-kakao-naver-login)에서는 다시 로그인으로 돌아가, 카카오와 네이버를 붙이며 표준과 다른 곳을 하나씩 만난다.
