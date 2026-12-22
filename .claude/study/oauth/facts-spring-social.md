# OAuth 2.0과 OIDC 개편용 사실 자료 (Spring Security, 카카오와 네이버, 그 밖의 공급자)

조사일: 2026-12-22. 새 목차(guide.md의 확정 목차)의 장 번호를 기준으로 "N장"이라고 적는다.

읽는 법
- **[실행]** 은 예제 프로젝트(A-3)를 이 컴퓨터에서 돌려 얻은 결과다. 뒤에 적은 `logs/…`가 결과 원문이다. **[소스]** 는 Spring Security 7.2.1과 Spring Boot 4.2.1의 소스에서 읽은 것, **[문서]** 는 공식 문서에서 읽은 것이다.
- 코드 블록은 돌려 본 파일에서 그대로 잘라 왔다. 긴 토큰은 `eyJhbGciOi…`로 줄였다. 본문에 실을 때는 Realm 이름 `saessak-spring`을 `saessak`으로 바꾼다.
- 카카오와 네이버는 진짜 앱 키가 없어 실제 로그인은 하지 못했다. "가짜 공급자"라고 적은 실험은 공식 문서에 실린 응답을 그대로 돌려주는 서버(`tools/fake_social.py`)를 상대로 했다. 카카오와 네이버가 실제로 그렇게 답한다는 증거가 아니라 **그런 응답이 왔을 때 Spring이 어떻게 하는지**의 증거다.
- 확인하지 못한 것과 출처끼리 어긋나는 것은 L절에 모았다.

## 0. 목차에 영향을 주는 변화

| 바뀐 사실 | 영향을 받는 장 |
|---|---|
| 지금 판은 Spring Boot 4.2.1과 Spring Security 7.2.1이다. 옛 글이 기준으로 삼은 6.x와 Boot 3.5는 무료 지원이 2026-06-30에 끝났다 (A-1) | 18, 19 |
| starter 이름이 바뀌었다. `spring-boot-starter-security-oauth2-client`, `spring-boot-starter-security-oauth2-resource-server` (A-2) | 18, 19 |
| PKCE가 시크릿이 있는 서버 앱에도 기본으로 켜진다(7.0부터) (B-6) | 7, 18, 20 |
| 옛 글 5절의 토큰 클라이언트 클래스와 password grant가 삭제되어 옛 코드는 컴파일되지 않는다 (G-1) | 18, 20 |
| 자원 서버는 `aud`를 **적어 줘야만** 본다. 적지 않으면 ID 토큰도 통과한다 (E-3) | 13, 19 |
| 토큰이 없을 때의 401에 `resource_metadata`가 붙는다(7.0부터, RFC 9728) (E-7) | 19, 26 |
| DPoP은 7.1부터 직접 켜야 한다. 6.5와 7.0에서는 저절로 켜졌다 (E-10) | 16, 19 |
| 콜백에 실려 오는 `iss`(RFC 9207)를 Spring은 보지 않는다. 공급자가 둘 이상이면 인가 서버 혼동(mix-up) 방어를 직접 넣어야 한다 (B-5) | 15, 18, 20 |
| 웹 앱은 7.0부터 로그인할 때마다 공개 키를 새로 읽는다. API는 기억한다 (B-4, E-2) | 14, 18 |
| Spring의 Token Exchange 기본값은 Keycloak이 거절한다. 한 줄을 더해야 한다 (E-9) | 19 |
| 카카오 REST API 키는 client_secret이 켜진 채로 발급된다. 콘솔의 메뉴도 2025-12-03에 바뀌었다 (H-2) | 20 |
| 네이버가 OIDC와 PKCE를 지원한다. 주소가 예전 것과 따로 있다 (H-3) | 20 |
| GitHub은 Discovery 문서를 올려 두었지만 OIDC 로그인을 지원하지 않는다. 2027-01-05부터 새로 등록하는 앱은 만료되는 토큰만 받는다 (J-3) | 20 |
| Spring Authorization Server가 Spring Security 7.0에 합쳐졌다 (G-4) | 21 |

### 장마다 볼 곳

| 장 | 볼 절 |
|---|---|
| 5 (클라이언트 인증) | B-4의 토큰 요청, H-1 |
| 7 | B-6 |
| 9 | C-4, E-2, E-3, E-8 |
| 12, 14 | B-4의 공개 키, E-2 |
| 13 | B-5, E-3, E-4 |
| 15 | B-5, B-10 |
| 16 | C-5, E-10 |
| 18 | A, B, C, D, G-2 |
| 19 | A-2, E, G-1 |
| 20 | H, I, J, G-2 |
| 21 | A-3, F, G-3, G-4 |
| 22 | D |
| 26 | E-7(`resource_metadata`), F-2(자동 등록) |
| 27 | C-1, C-2, E-3, E-6, E-9 |

---

## A. 버전, 의존성, 예제 프로젝트

### A-1. 지금 쓰는 버전

| Spring Boot | Spring Security | 무료 지원이 끝나는 날 |
|---|---|---|
| **4.2** (최신 4.2.1, 2026-12-17) | **7.2** (최신 7.2.1, 2026-12-17) | 2027-12-31 |
| 4.1 | 7.1 | 2027-07-31 |
| 4.0 | 7.0 | 2026-12-31 |
| 3.5 | 6.5 | 2026-06-30 (이미 끝남) |

- 날짜는 UTC 기준이다. 한국 시각으로는 Security 7.2.1이 12월 17일 밤, Boot 4.2.1이 12월 18일 새벽에 나왔다. 출처: Maven Central(https://repo1.maven.org/maven2/org/springframework/boot/spring-boot/), 지원 기간은 https://api.spring.io/projects/spring-boot/generations 와 https://api.spring.io/projects/spring-security/generations
- Boot 4.2.1이 함께 가져오는 것: Spring Framework 7.1.1, Tomcat 11.0.30, nimbus-jose-jwt 10.9.1, oauth2-oidc-sdk 11.38.2. [실행] 의존성 목록
- https://start.spring.io 의 기본값은 Boot 4.2.1, Java 17이다(2026-12-22 확인).
- 예제는 JDK 17, Kotlin 2.4.21, Gradle 9.5.1로 돌렸다.

### A-2. starter 이름이 바뀌었다

Boot 4에서 모듈을 잘게 나누면서 이름을 정리했다.

| 옛 이름 | 새 이름 |
|---|---|
| `spring-boot-starter-web` | `spring-boot-starter-webmvc` |
| `spring-boot-starter-oauth2-client` | `spring-boot-starter-security-oauth2-client` |
| `spring-boot-starter-oauth2-resource-server` | `spring-boot-starter-security-oauth2-resource-server` |
| `spring-boot-starter-oauth2-authorization-server` | `spring-boot-starter-security-oauth2-authorization-server` |

- **옛 이름도 4.2.1까지 배포된다.** 들어오는 의존성이 같고, 설명에 "deprecated in favor of …"라고 적혀 있다. 그래서 옛 이름을 썼다고 당장 깨지지는 않지만 새 글에는 새 이름을 쓴다. 출처: Maven Central의 각 POM 파일, 이행 안내 https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide
- 새 starter가 `spring-boot-starter-security`를 이미 데려온다. 옛 글처럼 따로 적을 필요가 없다.
- 테스트용 starter가 기능마다 따로 있다. `@WebMvcTest`를 쓰려면 `spring-boot-starter-webmvc-test`, `oidcLogin()`이나 `jwt()`를 쓰려면 `…-security-oauth2-client-test`, `…-security-oauth2-resource-server-test`를 넣는다. [실행]
- `RestClient.Builder` 빈은 `spring-boot-starter-restclient`가 있어야 생긴다. [실행]
- 패키지 이름도 바뀌었다. `OAuth2ClientProperties`는 `org.springframework.boot.security.oauth2.client.autoconfigure`에, `@WebMvcTest`는 `org.springframework.boot.webmvc.test.autoconfigure`에 있다. [소스]

웹 앱의 의존성 (`web/build.gradle.kts`)

```kotlin
dependencies {
    implementation("org.springframework.boot:spring-boot-starter-webmvc")
    implementation("org.springframework.boot:spring-boot-starter-security-oauth2-client")
    implementation("org.springframework.boot:spring-boot-starter-restclient")
    implementation("org.springframework.boot:spring-boot-starter-jdbc")
    runtimeOnly("com.h2database:h2")
    implementation("org.jetbrains.kotlin:kotlin-reflect")
    implementation("tools.jackson.module:jackson-module-kotlin")

    testImplementation("org.springframework.boot:spring-boot-starter-webmvc-test")
    testImplementation("org.springframework.boot:spring-boot-starter-security-oauth2-client-test")
    testImplementation("org.jetbrains.kotlin:kotlin-test-junit5")
    testRuntimeOnly("org.junit.platform:junit-platform-launcher")
}
```

- H2와 JDBC는 회원 표(B-8) 때문에 넣었다. `jackson-module-kotlin`의 그룹 이름이 `tools.jackson.module`인 것은 Boot 4가 Jackson 3을 쓰기 때문이다.

### A-3. 예제 프로젝트

위치: `{임시 폴더}/kc/spring/` (임시 폴더라 언젠가 지워진다. 본문에 필요한 코드와 결과는 이 문서에 옮겨 두었다)

| 모듈 | 포트 | 노릇 | Keycloak 클라이언트 |
|---|---|---|---|
| `web` | 8090 | 새싹농장 웹. 로그인하고, 받은 토큰으로 API를 부른다 | `farm-web` |
| `api` | 8092 | 새싹농장 API. 토큰을 검증한다 | `farm-api` |
| `api`를 `worklog` 프로필로 한 번 더 | 8093 | 작업 기록 API. 농장 API가 부르는 또 다른 API | `worklog-api` |

띄우기

```bash
export MAIL_HOST=localhost
python3 /Users/hobeen/private/hobeen-kim.github.io/.claude/study/keycloak/env/realm.py saessak-spring
cd {임시 폴더}/kc/spring
python3 tools/setup_realm.py saessak-spring     # 이 예제에만 필요한 Keycloak 설정(F-4)을 더한다
export JAVA_HOME=$(/usr/libexec/java_home -v 17)
gradle bootJar                                  # 처음에는 1~2분 걸린다
./run.sh api && ./run.sh web                    # 한 앱에 메모리 256MB. 끄기: ./run.sh stop
python3 tools/browser.py /me --then /fields --then "POST /logout"
```

- 다른 Realm으로 돌리려면 앞에 `ISSUER=http://localhost:8180/realms/saessak-ch18`처럼 붙인다. `tools/` 안의 몇몇 스크립트에는 Realm 이름 `saessak-spring`이 박혀 있으니 함께 바꾼다.
- 포트가 고정이라 **한 번에 한 사람만** 띄울 수 있다. 8090은 `realm.py`가 등록한 콜백 주소라서 바꾸지 않는다.
- Gradle 데몬은 2분 동안 할 일이 없으면 스스로 꺼진다. `gradle --stop`은 이 컴퓨터에서 도는 **다른 프로젝트의 데몬까지** 끄므로 쓰지 않는다.
- 단위 테스트는 `gradle test`다. Keycloak이 없어도 돈다(web 3개, api 6개 통과). [실행]

`tools/`에는 브라우저 대신 로그인하고 오간 HTTP를 보여 주는 `browser.py`, 서버끼리 오간 HTTP를 엿보는 `tap.py`, 가짜 카카오와 네이버 `fake_social.py`가 있다. 나머지는 실험 하나에 하나씩이고 파일 머리말에 쓰는 법을 적었다. 결과는 `logs/번호-이름.txt`에 있다.

프로필 (`./run.sh web 이름`)

| 모듈 | 프로필 | 무엇을 보나 |
|---|---|---|
| web | (없음) | 우리 `SecurityConfig`(Kotlin DSL) |
| web | `minimal` | 설정 클래스 없이 `application.yml`만 있을 때 |
| web | `lambda` | 같은 설정을 람다 방식으로 쓴 것 |
| web | `jdbc-tokens`, `session-tokens` | 토큰을 DB나 세션에 둘 때 (C-1) |
| web | `keep-session` | 앱을 다시 띄워도 세션이 남게 한다 (C-3) |
| web | `social` | 카카오, 네이버, 구글, 깃허브 등록 (I-1) |
| web | `social,fake` | 가짜 공급자로 로그인까지 (I-3) |
| web | `social,tweaks` | PKCE 끄기, 구글에 매개변수 더하기 (B-6, J-2) |
| web | `social,fake,token-client` | 토큰 요청 손보기 (I-4) |
| web | `social,own-login-page` | 직접 만든 로그인 화면 (B-9) |
| web | `check-iss` | 콜백의 `iss`를 견주기 (B-5) |
| web | `cache-keys` | ID 토큰용 공개 키를 기억하기 (B-4) |
| api | (없음) | JWT 검증과 Token Exchange |
| api | `opaque` | 인트로스펙션 (E-8) |
| api | `dpop` | DPoP 토큰 받기 (E-10) |
| api | `spel` | 권한을 설정만으로 만들기 (E-5) |
| api | `at-jwt` | 액세스 토큰만 받기 (E-4) |
| api | `per-request` | 바꾼 토큰을 요청마다 버리기 (E-9) |

---

## B. 웹 앱의 로그인 (18장)

### B-1. application.yml

```yaml
spring:
  application:
    name: farm-web
  security:
    oauth2:
      client:
        registration:
          keycloak:                       # 이 이름이 주소에 들어간다: /login/oauth2/code/keycloak
            client-id: farm-web
            client-secret: ${FARM_WEB_SECRET:farm-web-secret}
            scope: openid, profile, email, fields.read
        provider:
          keycloak:
            issuer-uri: ${ISSUER:http://localhost:8180/realms/saessak-spring}
  datasource:
    url: jdbc:h2:mem:farm;DB_CLOSE_DELAY=-1
```

- `issuer-uri`를 적으면 **앱이 뜰 때** Discovery를 읽어 나머지를 채운다. 인가, 토큰, 공개 키, 사용자 정보의 주소와 클라이언트 인증 방법까지다. 인증 방법은 Discovery의 `token_endpoint_auth_methods_supported`에서 `client_secret_basic`, `client_secret_post`, `none` 순서로 고른다. 카카오와 네이버가 `issuer-uri` 한 줄로 되는 까닭이다. [소스] `ClientRegistrations`
- 그래서 **인가 서버가 꺼져 있으면 웹 앱이 뜨지 못한다**(`Unable to resolve Configuration with the provided Issuer of "…"`). API는 다르다(E-2). [실행] logs/38-no-issuer.txt
- `issuer-uri`는 Discovery 응답의 `issuer`와 글자까지 같아야 한다. 다르면 `The Issuer "…" provided in the configuration metadata did not match the requested issuer "…"`로 멈춘다. [소스]
- **`scope`에 `openid`를 꼭 적는다.** Keycloak 등록에는 기본 스코프가 없고, `openid`가 없으면 Spring은 OIDC가 아닌 평범한 OAuth 2.0 로그인으로 처리한다. ID 토큰을 검증하지 않고 사용자 정보만 읽는다. [소스]
- 콜백 주소의 기본값은 `{baseUrl}/login/oauth2/code/{registrationId}`이고, 필터는 이 모양의 주소만 처리한다. [문서] https://docs.spring.io/spring-boot/reference/security/oauth2.html
- `client-name`을 적지 않으면 발급자 주소가 이름이 된다. 자동으로 만들어지는 로그인 화면에 `http://localhost:8180/realms/…`가 그대로 보인다. [실행] logs/27-login-page.txt

### B-2. SecurityFilterChain

설정 클래스가 없으면 Boot가 "모든 주소는 로그인해야 한다 + `oauth2Login` + `oauth2Client`"인 체인을 만들어 준다. `application.yml`만으로 로그인이 된다. [실행] 프로필 `minimal` [소스] `OAuth2ClientWebSecurityAutoConfiguration`

Kotlin DSL (돌려 본 코드에서 실험에만 쓰는 줄을 뺐다)

```kotlin
fun filterChain(
    http: HttpSecurity,
    farmUserService: FarmOidcUserService,
): SecurityFilterChain {
    http {
        authorizeHttpRequests {
            authorize("/", permitAll)
            authorize("/login-failed", permitAll)
            authorize("/error", permitAll)
            authorize("/owner/**", hasRole("farm-owner"))
            authorize(anyRequest, authenticated)
        }
        oauth2Login {
            userInfoEndpoint { oidcUserService = farmUserService }
            authenticationFailureHandler = LoginFailureHandler()
        }
        oauth2Client { }        // 저장된 토큰이 없어졌을 때 다시 받아 오는 콜백(/authorize/oauth2/code/*)을 처리한다
        logout { logoutSuccessHandler = keycloakLogout() }
        oidcLogout { backChannel { } }
    }
    return http.build()
}
```

같은 설정을 람다 방식으로 쓴 것. 만들어지는 필터 목록이 위와 똑같다(`/debug/…` 둘은 실험용이니 본문에서는 뺀다). [실행]

```kotlin
fun lambdaFilterChain(http: HttpSecurity, farmUserService: FarmOidcUserService): SecurityFilterChain =
    http
        .authorizeHttpRequests {
            it.requestMatchers("/", "/login-failed", "/error", "/debug/session", "/debug/stored").permitAll()
                .requestMatchers("/owner/**").hasRole("farm-owner")
                .anyRequest().authenticated()
        }
        .oauth2Login {
            it.userInfoEndpoint { info -> info.oidcUserService(farmUserService) }
                .failureHandler(LoginFailureHandler())
        }
        .oauth2Client(withDefaults())
        .logout { it.logoutSuccessHandler(keycloakLogout()) }
        .oidcLogout { it.backChannel { } }
        .build()
```

둘이 함께 쓰는 빈

```kotlin
/** 우리 세션을 지운 다음 Keycloak의 로그아웃 주소로 보낸다 */
private fun keycloakLogout(): LogoutSuccessHandler =
    OidcClientInitiatedLogoutSuccessHandler(registrations).apply { setPostLogoutRedirectUri("{baseUrl}/") }

// 아래 셋은 back-channel logout에 필요하다
@Bean
fun oidcSessionRegistry(): OidcSessionRegistry = InMemoryOidcSessionRegistry()

@Bean
fun oidcLogoutHandler(sessions: OidcSessionRegistry, @Value("\${server.port}") port: Int) =
    OidcBackChannelLogoutHandler(sessions).apply {
        // 앱은 끊을 세션마다 자기 자신에게 요청을 한 번 더 보낸다. 기본값은 들어온 요청의 주소라서
        // 컨테이너나 로드밸런서를 거쳐 들어오면 자기를 못 찾을 수 있다. 그래서 자기 주소를 못박는다.
        setLogoutUri("http://localhost:$port/logout/connect/back-channel/{registrationId}")
    }

@Bean
fun sessionEventPublisher() = HttpSessionEventPublisher()
```

- Kotlin DSL은 `import org.springframework.security.config.annotation.web.invoke`가 있어야 `http { … }`로 쓸 수 있다. 빠지면 컴파일되지 않는다.
- `@EnableWebSecurity`는 Boot에서 적지 않아도 된다. [실행]
- `oauth2Login`은 빈만 등록해도 알아서 가져다 쓰는 것이 있다. `OAuth2UserService`(OIDC용과 OAuth2용), `OAuth2AccessTokenResponseClient`, `OAuth2AuthorizationRequestResolver`, `JwtDecoderFactory`, `GrantedAuthoritiesMapper`다. **같은 종류의 빈이 둘이면 오류 없이 무시하고 기본값을 쓴다**(`getIfUnique`). [소스] `OAuth2LoginConfigurer`
- Spring Security 7의 자바 코드에는 널 표시(JSpecify)가 붙어 있다. 6에서 컴파일되던 Kotlin 코드가 `String?` 때문에 막힐 수 있다. 예: `user.subject`가 `String?`이다. [실행]

### B-3. 필터의 목록과 순서

[실행] logs/29-chains.txt. 앱이 뜰 때 `Will secure any request with filters: …` 한 줄로 찍힌다(`logging.level.org.springframework.security: DEBUG`).

| 순서 | 필터 | 로그인에서 하는 일 |
|---|---|---|
| 1 | `DisableEncodeUrlFilter` | 주소에 세션 ID가 붙지 않게 한다 |
| 2 | `WebAsyncManagerIntegrationFilter` | |
| 3 | `SecurityContextHolderFilter` | 세션에서 로그인 정보를 꺼내 온다 |
| 4 | `HeaderWriterFilter` | |
| 5 | `OidcBackChannelLogoutFilter` | 우리 설정에만 있다. 인가 서버가 보낸 로그아웃 알림을 받는다 (D-2) |
| 6 | `CsrfFilter` | |
| 7 | `LogoutFilter` | `POST /logout` |
| 8, 9 | `OAuth2AuthorizationRequestRedirectFilter` | `/oauth2/authorization/{이름}`을 받아 인가 서버로 보낸다. `oauth2Login`과 `oauth2Client`가 하나씩 넣어 두 번 나온다 |
| 10 | `OAuth2LoginAuthenticationFilter` | `/login/oauth2/code/{이름}`을 받아 로그인을 끝낸다 |
| 11, 12, 13 | `DefaultResourcesFilter`, `DefaultLoginPageGeneratingFilter`, `DefaultLogoutPageGeneratingFilter` | 자동으로 만든 로그인과 로그아웃 화면 |
| 14 | `RequestCacheAwareFilter` | 로그인 전에 열려던 요청을 되살린다 |
| 15 | `SecurityContextHolderAwareRequestFilter` | |
| 16 | `AnonymousAuthenticationFilter` | 로그인하지 않은 사람을 익명 사용자로 둔다 |
| 17 | `OAuth2AuthorizationCodeGrantFilter` | `oauth2Client`가 넣는다. `/authorize/oauth2/code/{이름}`을 받아 토큰만 다시 받는다 (C-3) |
| 18 | `ExceptionTranslationFilter` | 거절을 로그인 이동으로 바꾼다 |
| 19 | `AuthorizationFilter` | 이 주소를 열어도 되는지 정한다 |

- `application.yml`만 있으면 5번이 빠진 18개다. `oauth2Client { }`를 적지 않으면 9번과 17번도 빠진다.
- 로그인 콜백을 처리하는 10번이 마지막 19번보다 앞에 있다. 그래서 콜백 주소를 `permitAll`에 적을 필요가 없다.

### B-4. 로그인 한 번을 끝까지

[실행] 브라우저가 본 것은 logs/01-login-minimal.txt, 서버끼리 오간 것은 logs/25-end-to-end-http.txt, 필터가 남긴 로그는 logs/29-trace-minimal.txt

| 단계 | 누가 어디로 | 하는 일 |
|---|---|---|
| 1 | 브라우저 → 웹 `GET /me` | `AuthorizationFilter`가 거절하고 `ExceptionTranslationFilter`가 요청을 세션에 적어 둔 뒤 `Location: /oauth2/authorization/keycloak`로 보낸다 |
| 2 | 브라우저 → 웹 `GET /oauth2/authorization/keycloak` | `state`, `nonce`, PKCE 값을 만들어 세션에 두고 인가 서버로 보낸다 |
| 3 | 브라우저 → 인가 서버 | 로그인 화면을 보고 비밀번호를 낸다 |
| 4 | 브라우저 → 웹 `GET /login/oauth2/code/keycloak?state=…&session_state=…&iss=…&code=…` | `OAuth2LoginAuthenticationFilter`가 받는다 |
| 5 | 웹 → 인가 서버 `POST …/token` | 코드를 토큰으로 바꾼다 |
| 6 | 웹 → 인가 서버 `GET …/certs` | 공개 키를 읽어 ID 토큰을 확인한다. **로그인할 때마다 새로 읽는다**(아래) |
| 7 | 웹 → 인가 서버 `GET …/userinfo` | 사용자 정보를 읽는다 |
| 8 | 웹 → 브라우저 | 세션 ID를 새것으로 바꾸고 처음 열려던 주소로 보낸다 |

2단계에서 웹 앱이 보내는 주소 (줄은 읽기 쉽게 나눴다)

```http
HTTP/1.1 302
Location: http://localhost:8180/realms/saessak-spring/protocol/openid-connect/auth
  ?response_type=code
  &client_id=farm-web
  &scope=openid%20profile%20email%20fields.read
  &state=f1_0R45nsL6rxlgz05v8MACD7qk3VqIWtWHp5TD2lNY%3D
  &redirect_uri=http://localhost:8090/login/oauth2/code/keycloak
  &nonce=dN0eOOsYkUlmbVcfJhk1kX2QU8Js1mAPfdPHe4-_9cw
  &code_challenge=EVjKR5Zqy7Rr9zN6IC3rs-XUR9XBMWHwPIQkqRd3rfE
  &code_challenge_method=S256
```

5단계의 토큰 요청과 응답 (웹 앱과 Keycloak 사이에 중계기를 두고 엿본 것)

```http
POST /realms/saessak-spring/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Accept: application/json
Authorization: Basic ZmFybS13ZWI6ZmFybS13ZWItc2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code
&code=1beddb2a-a3cd-77f4-06b0-10d95a9123f8.jbTu-Sq8qEdKX-Vb9RXO4lU_.14623d9e-e61e-4df4-b059-d6cd1e82a61c
&redirect_uri=http%3A%2F%2Flocalhost%3A8090%2Flogin%2Foauth2%2Fcode%2Fkeycloak
&code_verifier=TRhdbnWBR0CqW-lywy5bUC7f9W3NUjP9-7vCkZ-kmTRvJ7qbCB3cTuJFt0AOxqVL7zpS6dcNwZlHcGY9KK8YnPzKBRtimL2SdezmkVBjhBHBJ_DQ9XsD8H8vTvtbf8KF
```

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json

{"access_token":"eyJhbGciOi…","expires_in":300,"refresh_expires_in":1800,"refresh_token":"eyJhbGciOi…","token_type":"Bearer","id_token":"eyJhbGciOi…","not-before-policy":0,"session_state":"jbTu-Sq8qEdKX-Vb9RXO4lU_","scope":"openid profile fields.read email"}
```

- `Authorization`의 값은 `farm-web:farm-web-secret`을 Base64로 바꾼 것이다. `code_verifier`는 128자다.

세션에 저장되는 것 [실행] logs/01-login-minimal.txt, logs/30-fail.txt

| 언제 | 세션 속성 | 담긴 것 |
|---|---|---|
| 인가 서버로 보낸 뒤 | `…HttpSessionOAuth2AuthorizationRequestRepository.AUTHORIZATION_REQUEST` | `state`, `nonce`, `code_verifier`가 든 인가 요청. **세션에 하나만** 들어간다 |
| 인가 서버로 보낸 뒤 | `SPRING_SECURITY_SAVED_REQUEST` | 처음 열려던 요청(`/me`) |
| 로그인이 끝난 뒤 | `SPRING_SECURITY_CONTEXT` | 로그인한 사용자. ID 토큰은 들어 있지만 **액세스 토큰과 리프레시 토큰은 없다**(따로 저장한다. C-1) |

로그에서 뼈대가 되는 줄만 추리고, 줄여 찍힌 로거 이름을 풀어 쓴 것

```text
DEBUG FilterChainProxy                        : Securing GET /me
DEBUG HttpSessionRequestCache                 : Saved request http://localhost:8090/me?continue to session
DEBUG DefaultRedirectStrategy                 : Redirecting to /oauth2/authorization/keycloak
DEBUG FilterChainProxy                        : Securing GET /oauth2/authorization/keycloak
DEBUG DefaultRedirectStrategy                 : Redirecting to http://localhost:8180/realms/saessak-spring/protocol/openid-connect/auth?…
DEBUG FilterChainProxy                        : Securing GET /login/oauth2/code/keycloak?state=…&session_state=…&iss=…&code=…
TRACE ProviderManager                         : Authenticating request with OAuth2LoginAuthenticationProvider (1/4)
TRACE ProviderManager                         : Authenticating request with OidcAuthorizationCodeAuthenticationProvider (2/4)
DEBUG …RestTemplateWithDefaultTimeouts        : HTTP GET http://localhost:8180/realms/saessak-spring/protocol/openid-connect/certs
DEBUG ChangeSessionIdAuthenticationStrategy   : Changed session id from 5E27F57149B201005A7D4857888EE6FF
DEBUG OAuth2LoginAuthenticationFilter         : Set SecurityContextHolder to OAuth2AuthenticationToken […]
DEBUG DefaultRedirectStrategy                 : Redirecting to http://localhost:8090/me?continue
```

- `OAuth2LoginAuthenticationProvider`(1/4)는 스코프에 `openid`가 있으면 넘기고, `OidcAuthorizationCodeAuthenticationProvider`(2/4)가 맡는다. 옛 글은 앞의 것만 설명했다. [실행]
- **DEBUG 로그에 콜백 주소의 `code`와 `state`가 그대로 남는다.** 운영에서 이 로그 수준을 켜 두지 않는다. [실행]
- **웹 앱은 로그인할 때마다 공개 키를 새로 읽는다.** 세 번 로그인하자 `certs`를 세 번 불렀다. 6.5까지는 ID 토큰을 푸는 디코더를 등록마다 한 번 만들어 기억했는데, 7.0.0부터 그 부분이 없어졌다. API 쪽은 기억한다(E-2). 로그인이 아주 많은 서비스라면 디코더를 기억하는 빈을 등록해 한 번으로 줄일 수 있다. [실행] logs/37-web-keys.txt [소스] `OidcIdTokenDecoderFactory` 6.5.0, 6.5.11, 7.0.0, 7.2.1 비교

```kotlin
/** 로그인할 때마다 공개 키를 새로 읽지 않도록, 등록마다 한 번 만든 디코더를 기억해 둔다. */
@Configuration
@Profile("cache-keys")
class IdTokenKeys {
    @Bean
    fun idTokenDecoderFactory(): JwtDecoderFactory<ClientRegistration> {
        val factory = OidcIdTokenDecoderFactory()
        val decoders = ConcurrentHashMap<String, JwtDecoder>()
        return JwtDecoderFactory { registration ->
            decoders.computeIfAbsent(registration.registrationId) { factory.createDecoder(registration) }
        }
    }
}
```

- 첫 이동의 `Location`이 `/oauth2/authorization/keycloak`처럼 상대 주소다. 6.5까지는 전체 주소였다. [실행] [소스] `LoginUrlAuthenticationEntryPoint`의 `favorRelativeUris` 기본값

### B-5. Spring이 ID 토큰에서 확인하는 것

[소스] `OidcIdTokenValidator`, `OidcAuthorizationCodeAuthenticationProvider`, `OidcUserService`, `OidcIdTokenDecoderFactory`

| 확인하는 것 | 내용 |
|---|---|
| 서명 | 공개 키로 확인한다. 알고리즘은 **RS256만** 받는다. 다른 것을 쓰는 공급자라면 `OidcIdTokenDecoderFactory`의 `setJwsAlgorithmResolver`로 바꾼다 |
| 있어야 하는 클레임 | `iss`, `sub`, `aud`, `exp`, `iat` |
| `iss` | 등록 정보의 발급자와 같은가. **`issuer-uri` 없이 주소를 하나씩 적으면 견줄 값이 없어 이 확인을 건너뛴다** |
| `aud` | 우리 `client_id`가 들어 있는가 |
| `azp` | 있으면 우리 `client_id`와 같은가. `aud`가 여럿이면 꼭 있어야 한다 |
| `exp`, `iat` | 60초의 여유를 둔다 |
| `nonce` | 세션에 둔 값과 맞는가. 주소에 실어 보낸 것은 원래 값이 아니라 그 SHA-256 해시다 |
| UserInfo의 `sub` | ID 토큰의 `sub`와 같은가. 다르면 `invalid_user_info_response` |

확인하지 않는 것
- `at_hash`는 보지 않는다. [소스]
- **콜백에 실려 온 `iss`(RFC 9207)를 보지 않는다.** 콜백의 `iss`를 `https://evil.example`로 바꿔도 로그인이 끝났다. [실행] logs/11-iss.txt
- **콜백의 경로도 견주지 않는다.** `keycloak`으로 시작한 로그인의 콜백을 `/login/oauth2/code/another-provider`로 보내도 로그인이 끝났다. 어느 공급자에게 물어본 것인지는 세션에 둔 요청만 보고 정하기 때문이다. [실행] logs/40-callback-path.txt [소스] `OAuth2LoginAuthenticationFilter`
- 그래서 공급자를 둘 이상 붙인 앱은 **인가 서버 혼동(mix-up) 공격에 대한 방어가 기본으로 들어 있지 않다.** 규격은 이런 앱에 방어를 요구한다(facts-standards.md B-3). 인가 요청을 꺼내는 자리에서 `iss`를 견주면 된다. 돌려 본 코드

```kotlin
/**
 * 콜백이 우리가 물어본 인가 서버에서 온 것인지 본다(mix-up 공격 막기). Spring은 콜백의 iss도 경로도 견주지 않는다.
 * 맞지 않으면 null을 돌려주고, 로그인은 authorization_request_not_found로 끝난다.
 */
@Component
class CheckedAuthorizationRequests(
    private val registrations: ClientRegistrationRepository,
) : AuthorizationRequestRepository<OAuth2AuthorizationRequest> {

    private val session = HttpSessionOAuth2AuthorizationRequestRepository()

    override fun loadAuthorizationRequest(request: HttpServletRequest) = session.loadAuthorizationRequest(request)

    override fun saveAuthorizationRequest(saved: OAuth2AuthorizationRequest, request: HttpServletRequest, response: HttpServletResponse) =
        session.saveAuthorizationRequest(saved, request, response)

    override fun removeAuthorizationRequest(request: HttpServletRequest, response: HttpServletResponse): OAuth2AuthorizationRequest? {
        val saved = session.removeAuthorizationRequest(request, response) ?: return null
        val provider = registrations.findByRegistrationId(saved.getAttribute<String>(REGISTRATION_ID)!!)?.providerDetails ?: return null
        // 인가 서버가 "iss를 꼭 보낸다"고 알린 경우에는 빠져 있어도 거절한다
        val promised = provider.configurationMetadata["authorization_response_iss_parameter_supported"] == true
        val iss = request.getParameter("iss")
        return saved.takeIf { if (iss == null) !promised else iss == provider.issuerUri }
    }
}
```

`oauth2Login`에 이렇게 끼운다.

```kotlin
oauth2Login {
    authorizationEndpoint { authorizationRequestRepository = checkedAuthorizationRequests }
}
```

[실행] logs/41-check-iss.txt

```text
== 기본 설정
그대로: 302 http://localhost:8090/me?continue
iss를 https://evil.example로: 302 http://localhost:8090/me?continue
iss를 뺌: 302 http://localhost:8090/me?continue
== iss를 견주는 저장소를 끼웠을 때
그대로: 302 http://localhost:8090/me?continue
iss를 https://evil.example로: 302 http://localhost:8090/login-failed?reason=expired
iss를 뺌: 302 http://localhost:8090/login-failed?reason=expired
```

### B-6. PKCE

- 7.0부터 시크릿이 있는 클라이언트에도 **기본으로** `code_challenge`(S256)를 붙인다. 6.5까지는 시크릿이 없는 클라이언트에만 붙였다. `ClientRegistration.ClientSettings`의 `requireProofKey` 기본값이 `true`로 바뀌었다. [소스] 6.5.11, 7.0.0, 7.2.1 비교
- `application.yml`에는 끄는 항목이 없다. PKCE 매개변수를 거절하는 공급자를 만나면 코드로 끈다. [실행] logs/19-tweaks.txt에서 `naver-oauth2`의 주소에만 `code_challenge`가 없다

```kotlin
/** PKCE를 끄는 항목은 yml에 없다. 등록 정보를 만든 다음 하나만 고친다. */
@Bean
fun clientRegistrationRepository(properties: OAuth2ClientProperties): ClientRegistrationRepository {
    val registrations = OAuth2ClientPropertiesMapper(properties).asClientRegistrations().values.map { registration ->
        if (registration.registrationId != "naver-oauth2") registration
        else ClientRegistration.withClientRegistration(registration)
            .clientSettings(ClientSettings.builder().requireProofKey(false).build())
            .build()
    }
    return InMemoryClientRegistrationRepository(registrations)
}
```

### B-7. 로그인한 사용자를 코드에서 쓰기

`GET /me`의 결과 [실행] logs/01-login-minimal.txt, logs/06-web-full.txt (줄임)

```json
{
  "authentication.name": "57f9a3d0-e53f-44c9-a76f-09b2b61acde1",
  "authorities": ["OIDC_USER", "SCOPE_email", "SCOPE_fields.read", "SCOPE_openid", "SCOPE_profile"],
  "idToken claims": {
    "iss": "http://localhost:8180/realms/saessak-spring",
    "sub": "57f9a3d0-e53f-44c9-a76f-09b2b61acde1",
    "aud": "[farm-web]",
    "azp": "farm-web",
    "sid": "ySsD3eqzwuRidy0My05iORHA",
    "preferred_username": "minji",
    "name": "민지 김",
    "email": "minji@saessak.example",
    "email_verified": "true"
  }
}
```

- 컨트롤러에서는 `@AuthenticationPrincipal user: OidcUser`로 받는다. `user.subject`, `user.email`, `user.fullName`, `user.getClaimAsStringList("roles")`처럼 꺼낸다.
- `authentication.name`은 `sub`다. `user-name-attribute: preferred_username`으로 바꿀 수 있지만, 그러면 토큰 저장소의 열쇠(C-1)까지 바뀔 수 있는 값이 된다. 바꾸지 않는 편이 낫다.
- Keycloak의 `name` 클레임은 이름과 성을 이어 붙인 "민지 김"이다. 한국식 이름이 필요하면 `family_name`과 `given_name`을 따로 쓴다. [실행]
- 7.0부터 붙는 `FACTOR_AUTHORIZATION_CODE` 권한은 OIDC가 아닌 OAuth 2.0 로그인에만 있었고 OIDC 로그인에는 없었다. [실행] logs/18-social-unified.txt와 logs/01-login-minimal.txt

역할을 권한으로 바꾸기. **Keycloak은 Realm 역할을 액세스 토큰에만 넣고 ID 토큰에는 넣지 않는다.** 웹 앱은 액세스 토큰을 풀어 보지 말고, Keycloak에 매퍼를 더해 ID 토큰의 `roles` 클레임으로 받는다(F-4). 그다음 `OidcUserService`를 감싼 서비스에서 권한으로 바꾼다. 빈으로 등록하면 `oauth2Login`이 가져다 쓴다.

```kotlin
/** ID 토큰 검증이 끝난 뒤에 불린다. 회원을 찾거나 만들고, 역할을 권한으로 바꾼다. */
@Service
class FarmOidcUserService(private val members: Members) : OAuth2UserService<OidcUserRequest, OidcUser> {

    private val delegate = OidcUserService().apply {
        setOauth2UserService(DefaultOAuth2UserService().apply { setAttributesConverter(naverProfileToUserInfo) })
    }

    override fun loadUser(request: OidcUserRequest): OidcUser {
        val user = delegate.loadUser(request)
        val subject = checkNotNull(user.subject)   // Spring Security 7의 타입으로는 String?이다
        val member = members.findOrCreate(
            issuer = user.issuer.toString(),
            subject = subject,
            name = user.fullName ?: user.nickName ?: user.preferredUsername ?: subject,
            email = user.email,
        )
        // ID 토큰에 roles 클레임이 있을 때만 붙는다(Keycloak에서 매퍼를 더해야 들어온다)
        val roles = user.getClaimAsStringList("roles").orEmpty().map { SimpleGrantedAuthority("ROLE_$it") }
        return FarmUser(member.id, user.authorities + roles, user)
    }
}
```

```kotlin
/** 로그인한 사용자에 우리 회원 번호를 더한 것. 세션에 통째로 저장된다. */
class FarmUser(
    val memberId: Long,
    authorities: Collection<GrantedAuthority>,
    source: OidcUser,
) : DefaultOidcUser(authorities, source.idToken, source.userInfo) {
    companion object { private const val serialVersionUID = 1L }
}
```

- `delegate`에 끼운 `naverProfileToUserInfo`는 네이버 때문에 있다(I-3). Keycloak만 쓰면 `OidcUserService()` 하나면 된다.
- 결과: 권한에 `ROLE_farm-owner`가 생기고 `hasRole("farm-owner")`로 막은 `/owner/report`가 200이 된다. [실행] logs/06-web-full.txt
- 이 클래스는 세션에 통째로 저장된다. 회원 엔티티 전체가 아니라 회원 번호처럼 작고 바뀌지 않는 값만 담는다.
- 권한만 바꾸면 되는 앱이라면 `GrantedAuthoritiesMapper` 빈 하나로도 된다. [문서] https://docs.spring.io/spring-security/reference/servlet/oauth2/login/advanced.html

### B-8. 우리 서비스의 회원과 잇기

표는 둘로 나눈다. 회원 한 명에 로그인 방법이 여러 개 붙을 수 있기 때문이다.

```sql
-- 우리 서비스의 회원
create table member (
    id    bigint generated by default as identity primary key,
    name  varchar(100) not null,
    email varchar(200)
);

-- 회원 한 명에 로그인 방법이 여러 개 붙을 수 있다. 사람을 가리키는 값은 (issuer, subject) 한 쌍이다.
create table member_login (
    issuer    varchar(200) not null,
    subject   varchar(200) not null,
    member_id bigint       not null references member (id),
    primary key (issuer, subject)
);
```

```kotlin
data class Member(val id: Long, val name: String, val email: String?)

@Repository
class Members(private val jdbc: JdbcClient) {

    fun find(issuer: String, subject: String): Member? =
        jdbc.sql(
            """
            select m.id, m.name, m.email
              from member_login l join member m on m.id = l.member_id
             where l.issuer = :issuer and l.subject = :subject
            """
        )
            .param("issuer", issuer).param("subject", subject)
            .query { rs, _ -> Member(rs.getLong("id"), rs.getString("name"), rs.getString("email")) }
            .optional().orElse(null)

    /** 처음 온 사람이면 회원을 만들고, 아니면 이미 있는 회원을 돌려준다. */
    @Transactional
    fun findOrCreate(issuer: String, subject: String, name: String, email: String?): Member {
        find(issuer, subject)?.let { return it }
        val key = GeneratedKeyHolder()
        jdbc.sql("insert into member (name, email) values (:name, :email)")
            .param("name", name).param("email", email).update(key, "id")
        val id = checkNotNull(key.key).toLong()
        jdbc.sql("insert into member_login (issuer, subject, member_id) values (:issuer, :subject, :id)")
            .param("issuer", issuer).param("subject", subject).param("id", id).update()
        return Member(id, name, email)
    }
```

[실행] logs/36-members.txt

```text
minji 첫 로그인 → 회원 번호 1
junho 첫 로그인 → 회원 번호 2
minji가 다른 브라우저로 다시 로그인 → 회원 번호 1
{'ID': 1, 'NAME': '민지 김', 'EMAIL': 'minji@saessak.example', 'ISSUER': 'http://localhost:8180/realms/saessak-spring', 'SUBJECT': '57f9a3d0-e53f-44c9-a76f-09b2b61acde1'}
{'ID': 2, 'NAME': '준호 이', 'EMAIL': 'junho@saessak.example', 'ISSUER': 'http://localhost:8180/realms/saessak-spring', 'SUBJECT': '6c6bbcc6-b0f5-43ed-87ab-04f299796cb4'}
```

- 열쇠는 `(issuer, subject)` 한 쌍이다. `sub`만으로는 다른 발급자의 같은 값과 부딪칠 수 있다.
- 처음 온 사람이 같은 순간에 두 번 로그인하면 둘 다 `insert`를 하려다 하나가 기본 키에 걸린다. 예제는 그 로그인이 실패하고 다시 누르면 된다. 실제 서비스라면 걸렸을 때 한 번 더 찾게 한다. (추론. 실행하지 않음)
- 로그인할 때마다 불리므로 이름이나 이메일이 바뀌었으면 여기서 맞춘다. 카카오 문서도 로그인할 때마다 사용자 정보를 다시 읽어 최신으로 맞추라고 권한다. https://developers.kakao.com/docs/ko/kakaologin/common
- **이메일로 회원을 찾지 않는다.** 근거가 되는 공식 문서의 말:
  - 구글: "you shouldn't use the email field in the ID token as a unique identifier for a user. Always use the sub field" https://developers.google.com/identity/openid-connect/openid-connect
  - 카카오: "이메일은 사용자 요청에 따라 변경될 수 있으므로, 이를 ID 또는 동일 사용자 여부 판단 기준으로 사용하는 것은 권장하지 않습니다." https://developers.kakao.com/docs/ko/kakaologin/common
  - 네이버: "프로필조회 api 호출 결과에 포함되는 'id'라는 값을 이용해서 회원을 구분하시길 바랍니다." https://developers.naver.com/docs/login/profile/profile.md
- 발급자 칸에 Spring의 등록 이름(`kakao`, `kakao-oauth2`)을 그대로 쓰면 등록 이름을 바꾸거나 OAuth 2.0에서 OIDC로 옮길 때 같은 사람이 새 회원이 된다. 가짜 공급자 실험에서 같은 카카오 사용자가 두 등록으로 들어오자 회원이 둘이 됐다. [실행] 우리만의 공급자 코드(`KAKAO`, `NAVER`)를 정해 두고 쓰는 편이 낫다.

### B-9. 로그인 화면

[실행] logs/27-login-page.txt

| 설정 | 보호된 주소를 열면 | `/login`을 열면 |
|---|---|---|
| 등록이 하나 | 바로 인가 서버로 간다(`/oauth2/authorization/keycloak`) | 자동으로 만든 화면 |
| 등록이 여러 개 | `/login`으로 간다 | 공급자 목록이 있는 자동 화면. 순서는 적은 순서가 아니다 |
| `loginPage("/login")`만 적음 | `/login`으로 간다 | **404.** 자동 화면이 사라지므로 직접 만들어야 한다 |
| `loginPage`를 적고 화면도 만듦 | `/login`으로 간다 | 우리 화면 |

- 우리 화면의 단추는 `/oauth2/authorization/{등록 이름}`으로 가는 링크면 된다.

```kotlin
@RestController
@Profile("own-login-page")
class LoginPage {
    @GetMapping("/login", produces = ["text/html;charset=UTF-8"])
    fun login() = """
        <h1>새싹농장</h1>
        <a href="/oauth2/authorization/kakao">카카오로 시작하기</a>
        <a href="/oauth2/authorization/naver">네이버로 시작하기</a>
    """.trimIndent()
}
```

- 화면을 직접 만들 때는 그 주소를 `permitAll`에 넣어야 한다. 빠지면 로그인 화면을 보려고 로그인 화면으로 보내는 일이 되풀이된다. [소스]
- 옛 글의 `defaultSuccessUrl("/home", true)`에서 `true`는 "언제나 이 주소로"라는 뜻이다. 처음 열려던 주소로 돌아가지 않게 된다. 특별한 까닭이 없으면 적지 않는다. [소스]

### B-10. 실패 처리

처리기를 붙이지 않으면 무엇이 잘못되든 `/login?error`로 가고 화면에는 "Invalid credentials" 한 줄만 나온다. 사용자가 취소를 눌러도 그렇다. [실행] logs/30-fail.txt

| 상황 | `errorCode` | 화면에서 할 말 |
|---|---|---|
| 사용자가 취소했다 | `access_denied` | 취소했습니다 |
| `state`가 다르다 | `authorization_request_not_found` | 처음부터 다시 |
| 세션 없이 콜백만 왔다(오래된 탭, 되돌아가기) | `authorization_request_not_found` | 처음부터 다시 |
| 탭 두 개로 로그인을 시작해 먼저 연 탭에서 끝냈다 | `authorization_request_not_found` | 처음부터 다시 |
| 코드가 가짜다 | `invalid_grant` | 로그인하지 못했습니다 |
| 콜백에 `code`도 `error`도 없다 | `invalid_request` | 로그인하지 못했습니다 |
| 우리 client_secret이 틀렸다 | `invalid_token_response` | 로그인하지 못했습니다. 운영자가 볼 일이다 |

- `state`가 다르면 `invalid_state_parameter`가 난다고 적은 글이 많다. **실제로는 `authorization_request_not_found`다.** 세션에 둔 요청을 찾을 때 `state`까지 견줘서, 다르면 "그런 요청이 없다"가 되기 때문이다. [실행]
- 탭 두 개의 실험 [실행] logs/26-two-tabs.txt

```text
탭 1과 탭 2에 로그인 화면이 떠 있다

탭 1에서 로그인
  302 http://localhost:8180/realms/saessak-spring/login-actions/authenticate  → http://localhost:8090/login/oauth2/code/keycloak?state=pZiqop_VMsX5HZ…
  302 http://localhost:8090/login/oauth2/code/keycloak  → http://localhost:8090/login-failed?reason=expired…
  200 http://localhost:8090/login-failed  '로그인 시간이 지났습니다. 처음부터 다시 해 주세요.'

탭 2에서 로그인
  302 http://localhost:8180/realms/saessak-spring/login-actions/authenticate  → http://localhost:8090/login/oauth2/code/keycloak?state=NX_iMNR3G1eNz-…
  302 http://localhost:8090/login/oauth2/code/keycloak  → http://localhost:8090/fields?continue…
  200 http://localhost:8090/fields  '[{"id":1,"name":"앞밭","area":1200},{"id":2,"name":"비닐하우스","ar'
로그인 실패: code=authorization_request_not_found, 내용=[authorization_request_not_found] , 근본 원인=[authorization_request_not_found] 
```

- client_secret이 틀렸을 때의 로그. 토큰 주소가 400으로 답하면 `invalid_grant`처럼 표준 오류 코드로 풀어 주지만, **401로 답하면 `invalid_token_response`로 뭉뚱그리고 원래 응답은 메시지 안에** 들어 있다. [실행] logs/20-misconfig.txt

```text
[invalid_token_response] An error occurred while attempting to retrieve the OAuth 2.0 Access Token Response: 401 Unauthorized on POST request for "http://localhost:8180/realms/saessak-spring/protocol/openid-connect/token": "{"error":"unauthorized_client","error_description":"Invalid client or Invalid client credentials"}"
```

처리기. 자세한 까닭은 로그에만 남기고 화면에는 우리가 정한 짧은 코드만 보낸다. 공급자가 준 메시지를 화면에 그대로 뿌리면 남이 주소에 적은 글자(`error_description`)가 우리 화면에 나온다.

```kotlin
/** 자세한 까닭은 로그에만 남기고, 화면에는 우리가 정한 짧은 코드만 보낸다. */
class LoginFailureHandler : AuthenticationFailureHandler {
    private val log = LoggerFactory.getLogger(javaClass)

    override fun onAuthenticationFailure(
        request: HttpServletRequest,
        response: HttpServletResponse,
        exception: AuthenticationException,
    ) {
        val code = (exception as? OAuth2AuthenticationException)?.error?.errorCode
        log.warn("로그인 실패: code={}, 내용={}, 근본 원인={}", code, exception.message, NestedExceptionUtils.getMostSpecificCause(exception).message)
        val reason = when (code) {
            "access_denied" -> "cancelled"                      // 사용자가 동의 화면에서 취소했다
            "authorization_request_not_found" -> "expired"      // 세션이 끊겼거나 오래된 콜백이다
            else -> "error"
        }
        response.sendRedirect("/login-failed?reason=$reason")
    }
}
```

- **`/error`를 열어 두지 않으면 진짜 오류가 가려진다.** 서버 오류가 나면 서블릿이 `/error`로 한 번 더 들어오는데 이것까지 로그인하라고 막히기 때문이다. API에서는 500이 401로, 웹에서는 403이 로그인 이동(302)으로 둔갑했다. [실행] logs/32-post-callback.txt
- 콜백이 POST로 오면 CSRF 검사에 걸려 403이다(`/error`를 막아 두었으면 로그인 화면으로 되돌아간다). 애플이 이렇게 보낸다(J-4). [실행] logs/32-post-callback.txt

---

## C. 받은 토큰을 두는 곳과 API 호출 (18장 5절)

### C-1. 저장소 셋

로그인이 끝나면 액세스 토큰과 리프레시 토큰은 세션이 아니라 `OAuth2AuthorizedClientRepository`에 저장된다. 로그인한 사용자라면 기본 구현이 `OAuth2AuthorizedClientService`에 맡기고, 그 기본값이 메모리다.

| | 메모리 (기본값) | DB | 세션 |
|---|---|---|---|
| 클래스 | `InMemoryOAuth2AuthorizedClientService` | `JdbcOAuth2AuthorizedClientService` | `HttpSessionOAuth2AuthorizedClientRepository` |
| 켜는 법 | 아무것도 안 한다 | 표를 만들고 빈을 등록한다 | 빈을 등록한다 |
| 열쇠 | (등록 이름, `authentication.name`) | 같다 | 세션 |
| 앱을 다시 띄우면 | 사라진다 | 남는다 | 세션이 남으면 남는다 |
| 서버가 여러 대면 | 서버마다 따로라 다른 서버로 가면 없다 | 함께 쓴다 | 세션을 함께 쓰면 함께 쓴다 |
| 한 사람이 브라우저 두 개로 로그인하면 | **나중 것이 먼저 것을 덮는다** | 덮는다 | 따로 남는다 |
| 로그아웃하면 | **남는다** | **남는다** | 세션과 함께 사라진다 |

- Boot 문서가 메모리 저장소를 두고 "has limited capabilities and we recommend using it only for development environments"라고 적고, 운영에서는 JDBC나 직접 만든 구현을 권한다. [문서] https://docs.spring.io/spring-boot/reference/security/oauth2.html
- DB 표는 Spring Security가 `org/springframework/security/oauth2/client/oauth2-client-schema.sql`로 넣어 준다(PostgreSQL용은 `…-postgres.sql`). 기본 키가 `(client_registration_id, principal_name)`이라 한 사람에 한 줄이다. **토큰은 암호화하지 않고 그대로 저장한다.** [소스] 카카오는 토큰을 DB에 둘 때 암호화하라고 권한다. https://developers.kakao.com/docs/ko/getting-started/security-guideline
- 고르는 기준(추론): 웹 앱이 이미 세션을 함께 쓰고 있다면(Spring Session과 Redis 따위) 세션에 두는 편이 덮어쓰기와 뒷정리에서 자유롭다. 사용자가 없을 때도 토큰을 써야 하면(밤에 도는 동기화) DB가 맞다.

```kotlin
/** 받은 토큰을 어디에 둘지 고른다. 아무것도 정하지 않으면 이 서버의 메모리에 둔다. */
@Configuration
class TokenStoreConfig {

    /** DB에 둔다. 열쇠는 (registrationId, 사용자 이름)이라 한 사람에 한 벌만 남는다. */
    @Bean
    @Profile("jdbc-tokens")
    fun authorizedClientService(jdbc: JdbcOperations, registrations: ClientRegistrationRepository): OAuth2AuthorizedClientService =
        JdbcOAuth2AuthorizedClientService(jdbc, registrations)

    /** 세션에 둔다. 브라우저마다 따로 남고, 세션이 끝나면 함께 사라진다. */
    @Bean
    @Profile("session-tokens")
    fun authorizedClientRepository(): OAuth2AuthorizedClientRepository = HttpSessionOAuth2AuthorizedClientRepository()
}
```

### C-2. 브라우저 두 개로 로그인하면

토큰 수명을 65초로 줄인 Realm에서 민지가 브라우저 두 개로 로그인했다. [실행]

메모리에 둘 때 (logs/09-two-browsers-memory.txt. DB에 둘 때도 같다)

```text
1. 첫 브라우저 로그인     첫 브라우저가 쓰는 토큰 …EfFV91YHtGQg
2. 둘째 브라우저 로그인   첫 브라우저가 쓰는 토큰 …Z3jizxEF-nAg  둘째 …Z3jizxEF-nAg
3. 둘째 브라우저 로그아웃. 로그아웃한 뒤 저장소에 남은 토큰: Z3jizxEF-nAg
4. 첫 브라우저 /me 200  | /fields 200
5. 토큰이 끝날 무렵, 첫 브라우저 /me 200  | /fields 302 http://localhost:8090/oauth2/authorization/keycloak
6. 한 번 더, 첫 브라우저 /fields 302 http://localhost:8180/realms/saessak-spring/protocol/openid-connect/auth?response_type=code&client_id=farm-web&scope=ope
```

세션에 둘 때 (logs/09-two-browsers-session.txt)

```text
1. 첫 브라우저 로그인     첫 브라우저가 쓰는 토큰 …Jwqf2acbt5gQ
2. 둘째 브라우저 로그인   첫 브라우저가 쓰는 토큰 …Jwqf2acbt5gQ  둘째 …SE2uOLlf8U3g
3. 둘째 브라우저 로그아웃. 로그아웃한 뒤 저장소에 남은 토큰: None
4. 첫 브라우저 /me 200  | /fields 200
5. 토큰이 끝날 무렵, 첫 브라우저 /me 200  | /fields 200
6. 한 번 더, 첫 브라우저 /fields 200
```

- 둘째 브라우저가 로그인하자 첫 브라우저도 둘째의 토큰을 쓰기 시작했다. 둘째가 로그아웃하자 인가 서버가 그 세션의 리프레시 토큰을 끊었고, **로그아웃하지 않은 첫 브라우저가** 갱신에 실패했다(`[invalid_grant] Session not active`).
- 5번에서 302로 끝난 것은 우리가 갱신 실패를 받아 다시 로그인하러 보냈기 때문이다(C-4의 `ApiErrorAdvice`). 처리하지 않으면 사용자는 500을 본다. logs/09-two-browsers-memory-unhandled.txt

### C-3. 세션은 있는데 토큰이 없을 때

서버를 다시 띄우거나 다른 서버로 가면 "로그인은 되어 있는데 저장된 토큰이 없는" 상태가 된다. 세션만 남기고 앱을 다시 띄워 흉내 냈다. [실행]

- `/me`는 200이다. 로그인은 세션에 있기 때문이다.
- `/fields`를 부르면 Spring이 `ClientAuthorizationRequiredException`을 잡아 인가 서버로 보낸다. 이때 콜백 주소가 로그인 때와 다르다: `/authorize/oauth2/code/keycloak`.
- `oauth2Client { }`가 **없으면 그 주소를 받을 필터가 없어 404**다(logs/10-lost-token-without-oauth2Client.txt). 있으면 토큰을 다시 받아 저장하고 `/fields?continue`로 돌아와 200이다(logs/10-lost-token.txt). 인가 서버에 로그인이 남아 있으면 사용자는 화면이 잠깐 깜빡인 것만 본다.
- 그래서 인가 서버에 콜백 주소를 하나씩 등록하는 공급자라면 `/login/oauth2/code/…`와 `/authorize/oauth2/code/…`를 **둘 다** 등록해야 한다. (추론. 실습 Realm은 `http://localhost:8090/*`로 등록되어 있다)
- `oauth2Login`만 적은 설정에서 이 문제는 개발할 때 드러나지 않고 배포 뒤에 나타난다.

### C-4. API를 부를 때 토큰을 붙이고 갱신하기

```kotlin
@Configuration
class FarmApiClient {

    /** 요청을 보내기 직전에 토큰을 꺼내 붙인다. 곧 끝날 토큰이면 먼저 갱신한다. */
    @Bean
    fun farmApi(
        builder: RestClient.Builder,
        manager: OAuth2AuthorizedClientManager,
        repository: OAuth2AuthorizedClientRepository,
        @Value("\${farm.api.base-url}") baseUrl: String,
    ): RestClient {
        val oauth2 = OAuth2ClientHttpRequestInterceptor(manager)
        // API가 401을 돌려주면 저장해 둔 토큰을 버린다
        oauth2.setAuthorizationFailureHandler(OAuth2ClientHttpRequestInterceptor.authorizationFailureHandler(repository))
        return builder.baseUrl(baseUrl).requestInterceptor(oauth2).build()
    }
}
```

부르는 쪽

```kotlin
@GetMapping("/fields")
fun fields(): List<Map<String, Any>>? =
    farmApi.get().uri("/fields").attributes(clientRegistrationId("keycloak")).retrieve().body()
```

- `clientRegistrationId`는 `RequestAttributeClientRegistrationIdResolver`의 정적 함수다. 어느 등록의 토큰을 쓸지 알려 준다.
- `OAuth2AuthorizedClientManager` 빈은 만들지 않아도 생긴다. `OAuth2ClientHttpRequestInterceptor`는 6.4부터 있다. [실행] [소스]
- 저장된 토큰이 **끝나기 60초 전부터** 리프레시 토큰으로 갱신한 다음 요청을 보낸다. [소스] `RefreshTokenOAuth2AuthorizedClientProvider`의 `clockSkew`. 수명이 65초인 토큰으로 확인했다. [실행] logs/08-refresh.txt

```text
01:36:04 로그인       access …U-Lob9GCe9lA (끝나는 때 01:37:08), refresh …0MpupPgHDDGw
01:36:04 /fields 200 access …U-Lob9GCe9lA (끝나는 때 01:37:08), refresh …0MpupPgHDDGw
01:36:13 8초 뒤 /fields 200 access …T6k7MtXSmF6w (끝나는 때 01:37:18), refresh …0c0HB4jS2ZNA

로그인부터 갱신까지 웹 앱이 Keycloak에 보낸 요청
>>> POST /realms/saessak-spring/protocol/openid-connect/token
   grant_type=authorization_code
>>> GET /realms/saessak-spring/protocol/openid-connect/certs
>>> GET /realms/saessak-spring/protocol/openid-connect/userinfo
>>> POST /realms/saessak-spring/protocol/openid-connect/token
   grant_type=refresh_token
>>> GET /realms/saessak-spring/protocol/openid-connect/certs
>>> GET /realms/saessak-spring/protocol/openid-connect/userinfo
```

- 새 ID 토큰이 함께 오면 Spring은 그것을 검증하고 `userinfo`도 다시 부른다. 우리가 만든 `loadUser`(B-7)도 **갱신할 때마다 다시 불린다.** 회원을 찾거나 만드는 코드를 여기에 두면 그만큼 자주 돈다. [실행] [소스] `OidcAuthorizedClientRefreshedEventListener`(6.5부터)
- API가 401을 돌려주면 `authorizationFailureHandler`가 저장된 토큰을 지운다. 그 요청은 실패하고, **다음 요청에서** 새 토큰을 받으러 간다. [실행] logs/33-api-401.txt

```text
로그인 직후 저장된 토큰: _09EuG229oaQ
API가 401을 돌려주는 동안 /fields: 500 <html><body><h1>Whitelabel Error Page</h1><p>This application has no explicit mapping for /error, so you are seeing thi…
그 뒤 저장된 토큰: None
한 번 더 /fields: 302 http://localhost:8180/realms/saessak-spring/protocol/openid-connect/auth?response_type=cod
```

- 갱신에 실패하면 `ClientAuthorizationException`이 난다. 받아서 다시 로그인하러 보낸다.

```kotlin
@RestControllerAdvice
class ApiErrorAdvice {
    private val log = LoggerFactory.getLogger(javaClass)

    /** 토큰을 갱신하다 실패했다(인가 서버의 세션이 끝났거나 리프레시 토큰이 폐기됐다). 다시 로그인하러 보낸다. */
    @ExceptionHandler(ClientAuthorizationException::class)
    fun reLogin(e: ClientAuthorizationException): ResponseEntity<Void> {
        if (e is ClientAuthorizationRequiredException) throw e   // 저장된 토큰이 아예 없는 경우는 필터가 알아서 한다
        log.warn("토큰 갱신 실패: {}", e.message)
        return ResponseEntity.status(HttpStatus.FOUND).location(URI("/oauth2/authorization/${e.clientRegistrationId}")).build()
    }
}
```

- 7.0부터는 인터페이스에 `@ClientRegistrationId("keycloak")`를 붙이는 방식(Spring의 HTTP Service Client)도 있다. [문서] https://docs.spring.io/spring-security/reference/features/integrations/rest/http-service-client.html (실행하지 않음)

### C-5. 동시에 갱신하면

리프레시 토큰을 한 번만 쓰게 한 Realm(`revokeRefreshToken: true`)에서 토큰이 끝날 무렵 `/fields`를 동시에 다섯 번 불렀다. 세 번 되풀이해 모두 하나만 성공했다. [실행] logs/12-race.txt

```text
동시에 다섯 번 /fields:
   302 http://localhost:8090/oauth2/authorization/keycloak
   302 http://localhost:8090/oauth2/authorization/keycloak
   302 http://localhost:8090/oauth2/authorization/keycloak
   302 http://localhost:8090/oauth2/authorization/keycloak
   200
그다음 /fields: 302 http://localhost:8180/realms/saessak-spring/protocol/openid-connect/au
그 주소를 따라가면: 302 http://localhost:8090/fields?continue (묻지 않고 돌아온다. 인가 서버에 로그인이 남아 있다)
토큰 갱신 실패: [invalid_grant] Maximum allowed refresh token reuse exceeded
토큰 갱신 실패: [invalid_grant] Maximum allowed refresh token reuse exceeded
토큰 갱신 실패: [invalid_grant] Maximum allowed refresh token reuse exceeded
토큰 갱신 실패: [invalid_grant] Maximum allowed refresh token reuse exceeded
```

- **하나만 성공하고 나머지는 실패한다.** Keycloak이 같은 리프레시 토큰이 다시 온 것을 훔친 토큰으로 보기 때문이다. Spring은 동시에 들어온 요청의 갱신을 하나로 묶어 주지 않는다.
- 실패하면서 저장된 토큰도 지워져 그다음 요청은 인가 서버로 간다. **인가 서버의 로그인은 남아 있어서** 비밀번호를 묻지 않고 돌아왔다. 사용자가 겪는 것은 로그아웃이 아니라 실패한 요청 넷이다. 화면의 일부가 비거나 저장이 안 된 것처럼 보인다.
- 뒤늦게 온 요청이 `[invalid_grant] Session doesn't have required client`로 실패한 때도 있었다. Keycloak이 그 세션에서 이 앱의 몫을 떼어 낸 뒤다.
- 화면 하나가 API를 여러 번 부르는 앱에서 리프레시 토큰 교체를 켤 때는 이 점을 따져야 한다. 16장 "교체가 오해하는 때"의 실제 사례로 쓸 수 있다.

---

## D. 로그아웃 (18장 6절, 22장)

### D-1. 앱에서 시작하는 로그아웃

`OidcClientInitiatedLogoutSuccessHandler`를 붙이면(B-2) 우리 세션을 지운 다음 Discovery의 `end_session_endpoint`로 보낸다. [실행] logs/06-web-full.txt

```http
POST /logout HTTP/1.1
Host: localhost:8090
Cookie: JSESSIONID=…

_csrf=…
```

```http
HTTP/1.1 302
Location: http://localhost:8180/realms/saessak-spring/protocol/openid-connect/logout
  ?id_token_hint=eyJhbGciOi…
  &post_logout_redirect_uri=http://localhost:8090/
```

Keycloak은 자기 쿠키(`KEYCLOAK_IDENTITY`, `KEYCLOAK_SESSION`)를 지우고 `Location: http://localhost:8090/`로 돌려보낸다.

- `POST`여야 하고 CSRF 토큰이 있어야 한다. `GET /logout`은 확인 단추가 있는 화면을 보여 줄 뿐이다(자동 화면을 쓸 때).
- 돌아올 주소는 Keycloak 클라이언트의 `Valid post logout redirect URIs`에 등록되어 있어야 한다.
- **ID 토큰이 주소에 실린다.** 이메일과 이름이 서버의 접근 기록에 남을 수 있다. 처리기의 `setRedirectStrategy`에 `FormPostRedirectStrategy`(6.5부터)를 넣으면 POST 본문으로 보낸다. [소스] (실행하지 않음)
- 이 처리기는 OIDC로 로그인했고 Discovery에 `end_session_endpoint`가 있을 때만 일한다. **카카오, 네이버, 구글, 깃허브의 Discovery에는 이 주소가 없다.** 그런 공급자로 로그인한 사용자는 우리 세션만 끝난다. [실행] Discovery 문서 확인 [소스]

### D-2. 다른 곳에서 끝난 로그아웃을 전해 받기

`oidcLogout { backChannel { } }`를 켜면 앱에 `POST /logout/connect/back-channel/{등록 이름}`이 생긴다. Keycloak 클라이언트의 `Backchannel logout URL`에 이 주소를 적는다.

[실행] logs/07-backchannel.txt. 민지가 브라우저 A와 B로 로그인한 뒤, 관리자가 A의 Keycloak 세션만 끊었다.

```text
로그인 직후   A: 200    B: 200 
관리자가 A의 Keycloak 세션을 끊은 뒤   A: 302 http://localhost:8090/oauth2/authorization/keycloak   B: 200 
DEBUG #10 o.s.security.web.FilterChainProxy        : Securing POST /logout/connect/back-channel/keycloak
TRACE #10 .s.s.o.c.o.s.InMemoryOidcSessionRegistry : Looking up sessions by issuer [http://localhost:8180/realms/saessak-spring] and sid [bI0JopI36P7lxCNU1u6KZTb5]
TRACE #10 .s.s.o.c.o.s.InMemoryOidcSessionRegistry : Found and removed 1 session(s) from mapping of 2 session(s)
DEBUG #1 o.s.security.web.FilterChainProxy        : Securing POST /logout/connect/back-channel/keycloak
DEBUG #1 o.s.s.w.a.l.SecurityContextLogoutHandler : Invalidated session 9443D02FA6ADA85A0F71642E41B4B763
TRACE #10 c.a.w.c.o.c.OidcBackChannelLogoutHandler : Invalidated 1 out of 1 sessions
```

- **앱은 로그아웃 알림을 받으면 끊을 세션마다 자기 자신에게 요청을 한 번 더 보낸다.** 그 세션의 `JSESSIONID`를 달아서다(로그의 두 번째 `Securing POST`). 기본값은 들어온 요청의 주소로 되부르는데, 컨테이너나 로드밸런서를 거치면 그 이름으로 자기를 못 찾을 수 있다. 실제로 `host.docker.internal`로 받았을 때 `Invalidated 0 out of 1 sessions`로 실패했다. `setLogoutUri`로 자기 주소를 적어 주면 된다(B-2의 코드).
- 세션 쿠키 이름이 `JSESSIONID`가 아니면(Spring Session은 `SESSION`) `setSessionCookieName`으로 알려 준다. [소스]
- 어느 `sid`가 어느 세션인지 적어 두는 `OidcSessionRegistry`의 기본값도 메모리다. 서버가 여러 대면 직접 만든 구현이 필요하다. [문서] https://docs.spring.io/spring-security/reference/servlet/oauth2/login/logout.html
- 공식 문서의 첫 예제는 `OidcBackChannelLogoutHandler()`처럼 인자 없이 만들지만 **7.2.1에는 그런 생성자가 없다**(`No value passed for parameter 'sessionRegistry'`). `OidcSessionRegistry`를 넘겨야 컴파일된다. [실행] logs/39-old-snippets.txt

### D-3. 로그아웃이 끝내는 것과 남기는 것

| | 우리 세션 | 저장된 토큰(메모리, DB) | 인가 서버의 로그인 | 이미 나간 액세스 토큰 |
|---|---|---|---|---|
| `POST /logout`만 | 끝난다 | 남는다 | 남는다 | 만료까지 통한다 |
| D-1의 처리기를 붙이면 | 끝난다 | 남는다 | 끝난다 | JWT로 검증하는 API에서는 만료까지 통한다 |
| D-2를 켠 앱이 여럿이면 | 알림을 받은 앱들의 세션이 모두 끝난다 | 남는다 | 끝난다 | 위와 같다 |

- 근거: 저장된 토큰은 logs/09, 액세스 토큰은 logs/15-spel-and-logout.txt(로그아웃한 뒤 같은 토큰으로 200)와 logs/13-opaque.txt(인트로스펙션이면 바로 401). [실행]
- 저장된 토큰까지 지우려면 로그아웃할 때 `OAuth2AuthorizedClientService.removeAuthorizedClient(등록 이름, 사용자 이름)`를 부른다. 다만 브라우저가 둘이면 다른 브라우저의 토큰까지 지운다. [소스]

---

## E. API: 자원 서버 (19장)

### E-1. 설정

```yaml
spring:
  application:
    name: farm-api
  security:
    oauth2:
      resourceserver:
        jwt:
          issuer-uri: ${ISSUER:http://localhost:8180/realms/saessak-spring}   # 서명 키를 찾고 iss를 견준다
          audiences: farm-api                                                # aud에 우리 이름이 있어야 받는다
```

```kotlin
fun apiFilterChain(http: HttpSecurity): SecurityFilterChain {
    http {
        authorizeHttpRequests {
            authorize("/error", permitAll)   // 막아 두면 서버 오류(500)가 401로 둔갑한다
            authorize(HttpMethod.GET, "/fields/**", hasAuthority("SCOPE_fields.read"))
            authorize(HttpMethod.POST, "/fields/**", hasAuthority("SCOPE_fields.write"))
            authorize(HttpMethod.PUT, "/fields/**", hasAuthority("SCOPE_fields.write"))
            authorize("/owner/**", hasRole("farm-owner"))
            authorize(anyRequest, authenticated)
        }
        oauth2ResourceServer { jwt { } }
        sessionManagement { sessionCreationPolicy = SessionCreationPolicy.STATELESS }
        csrf { disable() }   // 쿠키로 로그인하지 않는 API라서 끈다
    }
    return http.build()
}
```

```kotlin
/** 빈으로 등록하면 oauth2ResourceServer가 알아서 가져다 쓴다 */
@Bean
fun jwtAuthenticationConverter() =
    JwtAuthenticationConverter().apply { setJwtGrantedAuthoritiesConverter(KeycloakAuthorities()) }
```

- 메서드에 붙이는 `@PreAuthorize`를 쓰려면 설정 클래스에 `@EnableMethodSecurity`가 있어야 한다.
- 설정 클래스가 없으면 Boot가 "모든 주소는 토큰이 있어야 한다"는 체인을 만들어 준다. [소스]
- `csrf { disable() }`은 없어도 토큰이 실린 요청은 CSRF 검사에서 빠진다. 쿠키로 로그인하지 않는 API라는 뜻을 드러내려고 적었다. [소스] `OAuth2ResourceServerConfigurer`
- **로그인 starter와 자원 서버 starter를 함께 넣고 설정 클래스를 쓰지 않으면 로그인 쪽 체인이 이긴다.** API가 401 대신 HTML 로그인 화면을 돌려준다. Token Exchange 때문에 API에 클라이언트 starter를 넣을 때 겪는다. 자원 서버용 `SecurityFilterChain`을 직접 적으면 된다. [실행]

필터는 13개다. [실행] logs/29-chains.txt

```text
DisableEncodeUrlFilter, WebAsyncManagerIntegrationFilter, SecurityContextHolderFilter, HeaderWriterFilter, LogoutFilter,
OAuth2ProtectedResourceMetadataFilter, BearerTokenAuthenticationFilter, RequestCacheAwareFilter,
SecurityContextHolderAwareRequestFilter, AnonymousAuthenticationFilter, SessionManagementFilter,
ExceptionTranslationFilter, AuthorizationFilter
```

### E-2. 언제 인가 서버에 물어보나

- API는 뜰 때 인가 서버를 부르지 않는다. **첫 토큰이 왔을 때** Discovery와 공개 키를 읽는다. 그래서 인가 서버가 꺼져 있어도 API는 뜬다. 다만 그동안 토큰을 실은 요청은 401이 아니라 500이다(토큰이 없는 요청은 401). [실행] logs/38-no-issuer.txt

공개 키를 언제 다시 읽는지 세어 본 결과. 연습용 Realm에 서명 키를 하나 더 만들어 키를 바꿨다. [실행] logs/31-keys.txt

```text
앱이 뜬 직후: -, 이때 읽어 온 것 []
첫 토큰(kid eonjG_jS…): 200, 이때 읽어 온 것 ['saessak-spring/.well-known/openid-configuration', 'saessak-spring/protocol/openid-connect/certs']
같은 토큰으로 한 번 더: 200, 이때 읽어 온 것 []
서명 키를 새로 만든 뒤 받은 토큰(kid 4S60ewar…): 200, 이때 읽어 온 것 ['saessak-spring/protocol/openid-connect/certs']
옛 키로 서명한 토큰: 200, 이때 읽어 온 것 []
모르는 kid를 적은 토큰 세 개: [401, 401, 401], 이때 읽어 온 것 ['saessak-spring/protocol/openid-connect/certs', 'saessak-spring/protocol/openid-connect/certs', 'saessak-spring/protocol/openid-connect/certs']
만들었던 서명 키를 지웠다
```

- 처음 보는 `kid`가 오면 공개 키 목록을 다시 읽는다. 그래서 인가 서버가 키를 바꿔도 API를 다시 띄울 필요가 없다. 옛 키로 서명한 토큰도 옛 키가 목록에 남아 있는 동안 통한다.
- **모르는 `kid`를 적은 토큰이 올 때마다 목록을 다시 읽는다.** 횟수를 막아 주는 장치가 꺼져 있다(`rateLimited(false)`). 아무 글자나 `kid`에 적어 보내면 API가 그때마다 인가 서버를 부르게 된다. [실행] [소스] `NimbusJwtDecoder`
- 공개 키 목록을 기억하는 시간은 5분이다(라이브러리의 기본값). [소스]
- 인가 서버를 기다리는 시간의 기본값이 0.5초에서 **30초**로 늘었다(7.0.7과 7.1.1부터. 7.2도 같다). 인가 서버가 느려지면 API 요청도 그만큼 매달린다. 자바 시스템 속성 `sun.net.client.defaultConnectTimeout`, `sun.net.client.defaultReadTimeout`이나 직접 만든 `RestOperations`로 줄인다. [문서] https://docs.spring.io/spring-security/reference/migration/servlet/oauth2.html [소스] 판마다 비교

### E-3. 기본으로 확인하는 것과 하지 않는 것

| 확인하는 것 | 기본으로 하나 | 설정 |
|---|---|---|
| 서명 | 한다. RS256만 받는다 | `jws-algorithms` |
| `iss` | `issuer-uri`를 적으면 한다 | `issuer-uri` |
| `exp`, `nbf` | 한다. 60초의 여유 | |
| `typ` | 한다. `JWT`이거나 없어야 한다 | E-4 |
| 인증서에 묶인 토큰(`x5t#S256`) | 토큰에 그 표시가 있으면 한다 | |
| **`aud`** | **하지 않는다** | `audiences`를 적어야 한다 |
| 이 토큰이 폐기됐는지 | 하지 않는다 | 인트로스펙션(E-8) |
| 이 사용자의 자료인지 | 하지 않는다 | 우리 코드(E-6) |

`audiences`를 비워 두고 띄운 API에 두 토큰을 넣어 봤다. [실행] logs/03-no-audience.txt

| 보낸 것 | `aud` | `audiences: farm-api`일 때 | `audiences`가 없을 때 |
|---|---|---|---|
| `scope=openid`로만 받은 액세스 토큰 | `account` | 401 `The aud claim is not valid` | **200** |
| **ID 토큰** | `farm-web` | 401 `The aud claim is not valid` | **200** |

- 200이 된 것은 "로그인만 하면 되는" 주소(`/me`)다. ID 토큰에는 `scope`가 없어 `SCOPE_`로 막은 주소는 403이다. 그래도 권한을 `authenticated()`로만 적은 API라면 그대로 뚫린다.
- Keycloak에서 `aud`에 API 이름을 넣으려면 대상 매퍼(audience mapper)가 있어야 한다. 실습 Realm은 `fields.read` 같은 스코프마다 `farm-api`를 넣어 준다.
- 검증을 더하고 싶으면 `OAuth2TokenValidator<Jwt>` 빈을 등록한다. 기본 검증을 갈아 치우지 않고 **더해진다.** [소스] `JwtDecoderConfiguration` [실행] E-4

### E-4. 액세스 토큰과 ID 토큰을 가려내기

- **Keycloak의 액세스 토큰과 ID 토큰은 헤더의 `typ`이 둘 다 `JWT`다.** 헤더만 보고는 가릴 수 없다. (페이로드의 `typ` 클레임은 `Bearer`와 `ID`로 다르지만 Spring은 보지 않는다) [실행] logs/34-at-jwt.txt
- RFC 9068은 액세스 토큰의 `typ`을 `at+jwt`로 정했다. Keycloak에서는 클라이언트의 `Advanced` 탭에서 `Use "at+jwt" as access token header type`을 켠다. **켜면 Spring의 기본 설정은 그 토큰을 거절한다.**

```http
HTTP/1.1 401
WWW-Authenticate: Bearer error="invalid_token", error_description="An error occurred while attempting to decode the Jwt: the given typ value needs to be one of [JWT]", …
```

- 빈 하나를 더하면 거꾸로 액세스 토큰만 받는다.

```kotlin
/**
 * 액세스 토큰만 받는다. ID 토큰의 typ은 JWT라서 여기서 걸린다.
 * 이 형식의 빈을 등록하면 Boot가 만든 검증(서명, 시각, iss, aud)에 더해진다.
 */
@Bean
fun accessTokensOnly(): OAuth2TokenValidator<Jwt> = JwtTypeValidator("at+jwt")
```

| API의 설정 | 토큰의 `typ` | 액세스 토큰 | ID 토큰 |
|---|---|---|---|
| 기본 (`audiences: farm-api`) | `JWT` | 200 | 401 (`aud`) |
| 기본 (`audiences: farm-api`) | `at+jwt` | **401** (`typ`) | 401 (`aud`) |
| 위 빈 + `audiences` 없음 | `at+jwt` | 200 | 401 (`typ`) |

- `JwtValidators.createAtJwtValidator()`라는 RFC 9068용 묶음도 있지만 `client_id` 클레임이 꼭 있어야 한다. **Keycloak은 `at+jwt`를 켜도 `client_id`를 넣지 않으므로**(`azp`만 있다) 그대로는 못 쓴다. [실행] 토큰 확인 [소스]
- 19장의 본문은 `audiences`를 적는 것으로 충분하다. `at+jwt`는 깊이 들어가는 절의 재료다.

### E-5. 스코프와 역할을 권한으로

- 기본으로는 `scope`(또는 `scp`) 클레임만 `SCOPE_` 권한이 된다. Keycloak의 역할은 `realm_access.roles` 안에 있어서 저절로 권한이 되지 않는다.

```kotlin
/** scope는 SCOPE_fields.read로, realm_access.roles는 ROLE_farm-owner로 바꾼다. */
class KeycloakAuthorities : Converter<Jwt, Collection<GrantedAuthority>> {

    private val scopes = JwtGrantedAuthoritiesConverter()

    override fun convert(jwt: Jwt): Collection<GrantedAuthority> {
        val roles = jwt.getClaimAsMap("realm_access")?.get("roles") as? List<*>
        return scopes.convert(jwt).orEmpty() + roles.orEmpty().map { SimpleGrantedAuthority("ROLE_$it") }
    }
}
```

결과 (`GET /me`, 민지) [실행] logs/02-api-responses.txt

```json
{
  "authentication": "JwtAuthenticationToken",
  "name": "57f9a3d0-e53f-44c9-a76f-09b2b61acde1",
  "authorities": ["FACTOR_BEARER", "ROLE_default-roles-saessak-spring", "ROLE_farm-owner", "ROLE_offline_access", "ROLE_uma_authorization",
                  "SCOPE_email", "SCOPE_fields.read", "SCOPE_openid", "SCOPE_profile"],
  "aud": ["farm-api", "account"],
  "azp": "farm-web"
}
```

- `FACTOR_BEARER`는 7.0부터 저절로 붙는다.
- `hasAuthority("SCOPE_fields.read")`는 앱이 받은 허락을, `hasRole("farm-owner")`는 사용자의 역할을 본다. `hasRole`은 앞에 `ROLE_`를 붙여 견준다.
- Boot 4.1부터는 클래스 없이 설정만으로도 된다. 결과가 위와 똑같다. [실행] 프로필 `spel`, logs/15-spel-and-logout.txt. 4.0.11에는 이 항목이 없다. [소스]

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        jwt:
          authority-prefix: ""
          authorities-claim-expressions:
            - "['scope'].split(' ').!['SCOPE_' + #this]"
            - "['realm_access']['roles'].!['ROLE_' + #this]"
```

- 컨트롤러에서는 `@AuthenticationPrincipal jwt: Jwt`로 토큰을 받는다. 7에서 실제 타입은 `Jwt`를 이은 안쪽 클래스(`JwtAuthenticatedPrincipal`)라 옛 코드가 그대로 돈다. 인트로스펙션으로도 바꿀 생각이면 `OAuth2AuthenticatedPrincipal`로 받는다. [소스] [실행]

### E-6. 이 사용자의 밭인가

스코프와 역할은 "이 앱이, 이런 역할의 사람이 밭을 고쳐도 되는가"까지만 답한다. "이 밭이 이 사람의 것인가"는 토큰에 없고 우리 DB에 있다.

```kotlin
/** 누가 어느 밭의 주인인가. 토큰에는 없고 우리 서비스만 아는 사실이다(실제로는 DB에 둔다). */
@Component("fieldOwners")
class FieldOwners {
    private val ownerOf = ConcurrentHashMap<Long, String>()      // 밭 번호 → 주인의 sub

    fun register(fieldId: Long, sub: String) { ownerOf[fieldId] = sub }
    fun isOwner(fieldId: Long, sub: String) = ownerOf[fieldId] == sub
}
```

```kotlin
@PostMapping("/fields")
@PreAuthorize("hasRole('farm-owner')")
fun add(@RequestBody field: Field, authentication: Authentication): Field {
    fields += field
    owners.register(field.id, authentication.name)           // name은 토큰의 sub다
    return field
}

/** 스코프는 "이 앱이 밭을 고쳐도 되는가"까지만 답한다. "이 밭이 이 사람의 것인가"는 우리가 따로 본다. */
@PutMapping("/fields/{id}")
@PreAuthorize("@fieldOwners.isOwner(#id, authentication.name)")
fun update(@PathVariable id: Long, @RequestBody field: Field): Field {
    fields.replaceAll { if (it.id == id) field.copy(id = id) else it }
    return field.copy(id = id)
}
```

[실행] logs/22-owner-check.txt. 셋 다 `fields.write` 스코프가 있는 토큰이다.

```text
### minji가 밭을 만든다(스코프 있음, 농장주)
HTTP/1.1 200 
{"id":3,"name":"뒷밭","area":500}

### junho가 그 밭을 고친다(스코프 있음, 주인 아님)
HTTP/1.1 403 
WWW-Authenticate: Bearer error="insufficient_scope", error_description="The request requires higher privileges than provided by the access token.", error_uri="https://tools.ietf.org/html/rfc6750#section-3.1"

### minji가 그 밭을 고친다(스코프 있음, 주인)
HTTP/1.1 200 
{"id":3,"name":"뒷밭","area":550}
```

- 준호의 403에 실린 설명은 "토큰의 권한이 모자란다"(`insufficient_scope`)다. **스코프를 더 받아 와도 달라지지 않는데 응답만 보면 그렇게 읽힌다.** 남의 밭이 있다는 사실도 숨기려면 404로 답하는 방법이 있다(찾을 때부터 주인 조건을 넣는다).
- 경로 규칙(`SCOPE_fields.write`)이 먼저, `@PreAuthorize`가 다음에 걸린다.

### E-7. 거절하는 응답

[실행] logs/02-api-responses.txt. 아래 값은 모두 `WWW-Authenticate` 헤더다. `resource_metadata="…"`와 `error_uri="https://tools.ietf.org/html/rfc6750#section-3.1"`은 뒤쪽 줄에서 줄였다.

| 보낸 것 | 상태 | `WWW-Authenticate` |
|---|---|---|
| 토큰 없음 | 401 | `Bearer resource_metadata="http://localhost:8092/.well-known/oauth-protected-resource"` |
| JWT가 아닌 글자 | 401 | `Bearer error="invalid_token", error_description="An error occurred while attempting to decode the Jwt: Malformed token", …` |
| `aud`가 다름, ID 토큰 | 401 | `Bearer error="invalid_token", error_description="… The aud claim is not valid", …` |
| `iss`가 다름 | 401 | `Bearer error="invalid_token", error_description="… The iss claim is not valid", …` |
| 스코프가 모자람 | 403 | `Bearer error="insufficient_scope", error_description="The request requires higher privileges than provided by the access token.", …` |
| 역할이 모자람(경로 규칙이든 `@PreAuthorize`든) | 403 | 위와 같다 |
| 토큰을 주소에 실음(`?access_token=…`) | 401 | 토큰 없음과 같다. 헤더만 본다 |

- 401과 403 모두 **본문이 비어 있다.** 이유는 헤더에만 있다.
- 토큰이 없을 때는 `error`가 없다. RFC 6750이 그렇게 하라고 권한다.
- 7.0부터 붙은 `resource_metadata`는 자원 서버 메타데이터(RFC 9728)의 주소다. 열면 이렇게 답한다. 어느 인가 서버를 쓰는지(`authorization_servers`)는 비어 있어서 직접 채워야 쓸모가 있다. [실행] [문서] https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/protected-resource-metadata.html

```json
{"resource":"http://localhost:8092","bearer_methods_supported":["header"],"tls_client_certificate_bound_access_tokens":true}
```

- 검증 실패의 자세한 까닭이 응답에 그대로 나간다. 감추려면 `authenticationEntryPoint`를 바꾼다. (추론)

### E-8. 인트로스펙션으로 바꾸기

```yaml
spring:
  security:
    oauth2:
      resourceserver:
        opaquetoken:
          introspection-uri: ${ISSUER:http://localhost:8180/realms/saessak-spring}/protocol/openid-connect/token/introspect
          client-id: farm-api
          client-secret: ${FARM_API_SECRET:farm-api-secret}
```

```kotlin
fun opaqueFilterChain(http: HttpSecurity): SecurityFilterChain {
    http {
        authorizeHttpRequests {
            authorize(HttpMethod.GET, "/fields/**", hasAuthority("SCOPE_fields.read"))
            authorize(anyRequest, authenticated)
        }
        oauth2ResourceServer { opaqueToken { } }
        sessionManagement { sessionCreationPolicy = SessionCreationPolicy.STATELESS }
    }
    return http.build()
}
```

[실행] logs/13-opaque.txt

| 보낸 것 | 응답 |
|---|---|
| 민지의 액세스 토큰 | 200. 인증 객체가 `BearerTokenAuthentication`으로 바뀐다 |
| `aud`에 `farm-api`가 없는 액세스 토큰, ID 토큰, 엉터리 글자 | 401 `Provided token isn't active` |
| 로그아웃한 뒤 같은 액세스 토큰 | **401** `Provided token isn't active` |

API가 Keycloak에 묻는 요청과 답 (필요한 항목만 남겼다) [실행] logs/42-introspection-count.txt

```http
POST /realms/saessak-spring/protocol/openid-connect/token/introspect HTTP/1.1
Host: localhost:8180
Authorization: Basic ZmFybS1hcGk6ZmFybS1hcGktc2VjcmV0
Content-Type: application/x-www-form-urlencoded

token=eyJhbGciOi…
```

```json
{
  "active": true,
  "sub": "57f9a3d0-e53f-44c9-a76f-09b2b61acde1",
  "iss": "http://localhost:8180/realms/saessak-spring",
  "aud": ["farm-api", "account"],
  "azp": "farm-web",
  "client_id": "farm-web",
  "username": "minji",
  "scope": "openid profile fields.read email",
  "realm_access": { "roles": ["farm-owner", "offline_access", "uma_authorization", "default-roles-saessak-spring"] },
  "exp": 1797904599,
  "iat": 1797904299
}
```

- JWT를 직접 검증하는 API는 로그아웃한 뒤에도 만료까지 200이다. logs/15-spel-and-logout.txt. 이 차이가 인트로스펙션을 쓰는 까닭이다.
- **요청 한 번에 인트로스펙션도 한 번이다.** Spring은 결과를 기억하지 않는다. API를 세 번 부르자 Keycloak에도 세 번 물었다. [실행] logs/42-introspection-count.txt
- `aud`를 걸러 준 것은 Spring이 아니라 **Keycloak**이다. 묻는 클라이언트가 토큰의 `aud`에 없으면 `active: false`로 답한다. Spring의 인트로스펙션은 `active`만 보고 `aud`는 보지 않으며, Boot에도 `audiences`에 해당하는 항목이 없다. 다른 인가 서버로 바꾸면 직접 확인해야 한다. [소스] `SpringOpaqueTokenIntrospector`, `OAuth2ResourceServerProperties`
- 우리가 만든 역할 변환기는 JWT용이라 여기서는 쓰이지 않는다. 권한이 `SCOPE_…`뿐이다. 역할이 필요하면 `setAuthenticationConverter`를 쓴다. [실행] [소스]
- 7.1에서 `RestClient`를 쓰는 `RestClientOpaqueTokenIntrospector`가 더해졌다. [소스]

### E-9. 다른 API를 부를 때

농장 API(`farm-api`)가 작업 기록 API(`worklog-api`)를 부르는 상황이다. 작업 기록 API는 `aud`에 자기 이름이 있는 토큰만 받는다.

```kotlin
/** 방법 1. 받은 토큰을 그대로 넘긴다 */
@Bean
fun relayClient(builder: RestClient.Builder, @Value("\${farm.worklog-api}") baseUrl: String): RestClient =
    builder.clone().baseUrl(baseUrl)
        .requestInterceptor { request, body, execution ->
            val token = (SecurityContextHolder.getContext().authentication as? AbstractOAuth2TokenAuthenticationToken<*>)?.token
            if (token != null) request.headers.setBearerAuth(token.tokenValue)
            execution.execute(request, body)
        }
        .build()

/** 방법 2. 받은 토큰을 상대 API 앞으로 발급된 토큰으로 바꿔서 보낸다 */
@Bean
fun exchangeClient(
    builder: RestClient.Builder,
    manager: OAuth2AuthorizedClientManager,
    @Value("\${farm.worklog-api}") baseUrl: String,
): RestClient =
    builder.clone().baseUrl(baseUrl).requestInterceptor(OAuth2ClientHttpRequestInterceptor(manager)).build()

/** 이 빈이 있어야 매니저가 token-exchange 방식의 등록을 다룬다 */
@Bean
fun tokenExchange(@Value("\${farm.subject-token-as-access-token:true}") asAccessToken: Boolean) =
    TokenExchangeOAuth2AuthorizedClientProvider().apply {
        // 기본값은 JWT를 token-type:jwt라고 알린다. Keycloak은 access_token만 받으므로 종류를 바꿔 준다.
        if (asAccessToken) setSubjectTokenResolver { context -> (context.principal.principal as? OAuth2Token)?.asAccessToken() }
    }

private fun OAuth2Token.asAccessToken() =
    OAuth2AccessToken(OAuth2AccessToken.TokenType.BEARER, tokenValue, issuedAt, expiresAt)
```

바꾸는 클라이언트의 등록

```yaml
# 다른 API(작업 기록 API)를 부를 때 토큰을 바꾸는 클라이언트
client:
  registration:
    worklog-api:
      provider: keycloak
      client-id: farm-api
      client-secret: ${FARM_API_SECRET:farm-api-secret}
      client-authentication-method: client_secret_basic
      authorization-grant-type: urn:ietf:params:oauth:grant-type:token-exchange
      scope: worklog-api
  provider:
    keycloak:
      token-uri: ${ISSUER:http://localhost:8180/realms/saessak-spring}/protocol/openid-connect/token
```

[실행] logs/04-downstream.txt

| 방법 | 작업 기록 API의 답 | 사용자가 받는 답 |
|---|---|---|
| 받은 토큰을 그대로 넘긴다 | 401 (`aud`가 `farm-api`) | **500.** 농장 API가 401을 처리하지 않아서다 |
| 토큰을 바꿔서 넘긴다 | 200 | 200 |

바꾼 토큰은 `sub`가 그대로고 `azp`와 `aud`가 달라진다: `"aud":["worklog-api","account"]`, `"azp":"farm-api"`.

교환 요청과 응답 [실행] logs/23-token-exchange-http.txt (줄은 읽기 쉽게 나눴다)

```http
POST /realms/saessak-spring/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Authorization: Basic ZmFybS1hcGk6ZmFybS1hcGktc2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:token-exchange
&scope=worklog-api
&requested_token_type=urn:ietf:params:oauth:token-type:access_token
&subject_token=eyJhbGciOi…
&subject_token_type=urn:ietf:params:oauth:token-type:access_token
```

```json
{"access_token":"eyJhbGciOi…","expires_in":299,"refresh_expires_in":0,"token_type":"Bearer","scope":"profile worklog-api email","issued_token_type":"urn:ietf:params:oauth:token-type:access_token", …}
```

- 쓰는 클래스: `TokenExchangeOAuth2AuthorizedClientProvider`(6.3부터), 요청을 보내는 `RestClientTokenExchangeTokenResponseClient`(6.4부터). **공급자 클래스를 빈으로 등록해야** 매니저가 이 방식을 다룬다. 클라이언트 쪽 모듈에 있으므로 API에도 클라이언트 starter를 넣는다. [실행] [소스]
- **Spring의 기본값은 Keycloak에서 실패한다.** 들고 있는 토큰이 `Jwt` 객체면 `subject_token_type`을 `…:token-type:jwt`로 보내는데, Keycloak은 `access_token`만 받는다. 위 코드의 `setSubjectTokenResolver`가 그 때문에 있다. 고치지 않으면 400이다. [실행] logs/24-exchange-jwt-type.txt

```json
{"error":"invalid_request","error_description":"Parameter 'subject_token' supports access tokens only"}
```

- **바꾼 토큰을 사용자별로 기억한다.** 열쇠가 (등록 이름, `sub`)라서 민지가 새로 로그인해도 옛 토큰에서 바꾼 것을 만료까지 다시 쓴다. 로그아웃하고 다시 들어온 사람의 요청이 옛 세션의 토큰으로 나갈 수 있다. 요청마다 새로 바꾸려면 저장소를 바꾼다(`RequestScopedClients.kt`). [실행] logs/05-exchange-cache.txt

```text
== 기본 저장소
minji 첫 토큰으로 두 번: 200 200, 토큰 교환 요청 1번
minji가 새로 로그인한 토큰으로: 200, 토큰 교환 요청 1번(누적)
junho의 토큰으로: 200, 토큰 교환 요청 2번(누적)
== 요청마다 버리는 저장소
minji 첫 토큰으로 두 번: 200 200, 토큰 교환 요청 2번
minji가 새로 로그인한 토큰으로: 200, 토큰 교환 요청 3번(누적)
junho의 토큰으로: 200, 토큰 교환 요청 4번(누적)
```

```kotlin
/** 바꾼 토큰을 그 요청 안에서만 쓰고 버린다. 기본 저장소는 사용자 이름(sub)으로 기억해서 다음 요청에도 다시 쓴다. */
@Component
class RequestScopedClients : OAuth2AuthorizedClientRepository {
    private fun key(id: String) = "authorizedClient.$id"

    @Suppress("UNCHECKED_CAST")
    override fun <T : OAuth2AuthorizedClient> loadAuthorizedClient(id: String, principal: Authentication, request: HttpServletRequest): T? =
        request.getAttribute(key(id)) as T?

    override fun saveAuthorizedClient(client: OAuth2AuthorizedClient, principal: Authentication, request: HttpServletRequest, response: HttpServletResponse) =
        request.setAttribute(key(client.clientRegistration.registrationId), client)

    override fun removeAuthorizedClient(id: String, principal: Authentication, request: HttpServletRequest, response: HttpServletResponse) =
        request.removeAttribute(key(id))
}
```

- 그대로 넘기는 방법을 위한 `ServletBearerExchangeFilterFunction`은 `WebClient`용뿐이고 `RestClient`용은 없다. 위 코드처럼 몇 줄을 직접 쓴다. [소스]
- 다른 회사로 넘어갈 때의 RFC 10092는 facts-standards.md A-4를 본다. Spring에 지원하는 클래스가 있는지는 확인하지 않았다.

### E-10. DPoP

[실행] logs/14-dpop.txt, logs/14-dpop-off.txt. `tools/dpop.py`가 Keycloak에서 DPoP 토큰을 받아(`token_type: DPoP`, `cnf.jkt`) API를 불렀다.

```kotlin
fun dpopFilterChain(http: HttpSecurity): SecurityFilterChain {
    http {
        authorizeHttpRequests { authorize(anyRequest, authenticated) }
        oauth2ResourceServer {
            jwt { }
            dPoP { }
        }
        sessionManagement { sessionCreationPolicy = SessionCreationPolicy.STATELESS }
    }
    return http.build()
}
```

| 보낸 것 | `dPoP { }`를 적은 API | 적지 않은 API |
|---|---|---|
| `Authorization: DPoP …` + 내 열쇠로 만든 증명 | 200 | 401 (`Bearer resource_metadata=…`. 토큰을 못 본 것처럼 답한다) |
| 같은 증명을 한 번 더 | 401 `DPoP error="invalid_dpop_proof", algs="RS256 … ES512"` | 401 |
| 훔친 토큰 + 도둑의 열쇠 | 401 `DPoP error="invalid_dpop_proof"` | 401 |
| 같은 토큰을 `Bearer`로 | 401 `Invalid bearer token` | **401 `Invalid bearer token`** |

- 6.5와 7.0은 `oauth2ResourceServer`를 켜면 DPoP도 저절로 켜졌다. **7.1부터는 `dPoP { }`를 적어야 한다.** 6.5에서 되던 API를 7.1 이상으로 올리면 DPoP 요청이 모두 401이 된다. [실행] 7.2.1 [소스] 6.5.11, 7.0.10, 7.1.0 비교
- 열쇠에 묶인 토큰을 `Bearer`로 보내는 우회는 DPoP을 켜지 않아도 막는다. [실행]
- 증명의 `iat`는 앞뒤 30초만 받는다. 이미 쓴 증명을 기억하는 곳은 서버의 메모리라, 여러 대면 서버마다 따로 기억한다. [소스] `DPoPProofReplayValidator`(직접 만든 `Cache`를 넘길 수 있다)
- **클라이언트 쪽 지원은 없다.** `RestClient`가 DPoP 증명을 붙여 주는 클래스가 없어서 직접 만들어야 한다. [소스] 7.2.1에서 찾지 못함
- 문서: https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/dpop-tokens.html

### E-11. 테스트

Keycloak을 띄우지 않고 권한 규칙만 시험한다. 여섯 개 모두 통과한다. [실행]

```kotlin
/** Keycloak을 띄우지 않고 권한 규칙만 시험한다. jwt()는 서명, 만료, iss, aud를 검사하지 않는다. */
@WebMvcTest(FieldController::class)
@Import(SecurityConfig::class, FieldOwners::class)
class FieldApiTest(@Autowired val mvc: MockMvc, @Autowired val owners: FieldOwners) {

    private val farmOwner = jwt().jwt {
        it.claim("scope", "fields.read fields.write").claim("realm_access", mapOf("roles" to listOf("farm-owner")))
    }

    @Test
    fun `토큰이 없으면 401`() {
        mvc.get("/fields").andExpect { status { isUnauthorized() } }
    }

    @Test
    fun `fields read 스코프가 있으면 200`() {
        mvc.get("/fields") { with(jwt().authorities(SimpleGrantedAuthority("SCOPE_fields.read"))) }
            .andExpect { status { isOk() } }
    }

    @Test
    fun `스코프가 모자라면 403`() {
        mvc.post("/fields") {
            with(jwt().authorities(SimpleGrantedAuthority("SCOPE_fields.read")))
            contentType = MediaType.APPLICATION_JSON
            content = """{"id":3,"name":"뒷밭","area":50}"""
        }.andExpect {
            status { isForbidden() }
            header { string("WWW-Authenticate", org.hamcrest.Matchers.containsString("insufficient_scope")) }
        }
    }

    @Test
    fun `jwt()는 우리 변환기를 쓰지 않으므로 realm_access만 넣으면 역할이 생기지 않는다`() {
        mvc.get("/owner/report") { with(farmOwner) }.andExpect { status { isForbidden() } }
    }

    @Test
    fun `변환기를 직접 넘기면 역할까지 시험할 수 있다`() {
        mvc.get("/owner/report") { with(farmOwner.authorities(KeycloakAuthorities())) }.andExpect { status { isOk() } }
    }

    @Test
    fun `스코프가 있어도 남의 밭은 고치지 못한다`() {
        owners.register(7, "minji-sub")
        fun update(sub: String) = mvc.put("/fields/7") {
            with(jwt().jwt { it.subject(sub) }.authorities(SimpleGrantedAuthority("SCOPE_fields.write")))
            contentType = MediaType.APPLICATION_JSON
            content = """{"id":7,"name":"아랫밭","area":90}"""
        }
        update("junho-sub").andExpect { status { isForbidden() } }
        update("minji-sub").andExpect { status { isOk() } }
    }
}
```

- **`jwt()`는 토큰을 검증하지 않는다.** 서명, `exp`, `iss`, `aud`가 모두 무시된다. `audiences`를 빠뜨린 API도 이 테스트는 통과한다. 대상 검증은 진짜 토큰으로 따로 확인한다.
- **우리가 만든 변환기도 쓰지 않는다.** `realm_access`만 넣으면 역할이 생기지 않아 403이고, `.authorities(KeycloakAuthorities())`로 넘겨야 200이다.
- 웹 앱은 `oidcLogin()`을 쓴다. `issuer-uri`를 쓰는 웹 앱은 뜰 때 Keycloak에 물어보므로 `ClientRegistrationRepository`를 가짜로 바꾼다. 세 개 통과.

```kotlin
/** Keycloak 없이 로그인한 화면을 시험한다. issuer-uri를 쓰면 앱이 뜰 때 Keycloak에 물어보므로 등록 저장소를 가짜로 바꾼다. */
@WebMvcTest(HomeController::class)
@Import(SecurityConfig::class)
@TestPropertySource(properties = ["ISSUER=http://localhost:1/nobody-here", "server.port=8090"])
class HomeControllerTest(@Autowired val mvc: MockMvc) {

    @MockitoBean lateinit var registrations: ClientRegistrationRepository
    @MockitoBean lateinit var members: Members
    @MockitoBean lateinit var farmUserService: FarmOidcUserService
    @MockitoBean lateinit var farmApi: RestClient

    @Test
    fun `로그인하지 않으면 로그인 화면으로 보낸다`() {
        mvc.get("/me").andExpect {
            status { isFound() }
            header { string(HttpHeaders.LOCATION, "/login") }
        }
    }

    @Test
    fun `로그인한 사용자의 클레임을 읽는다`() {
        mvc.get("/me") {
            with(oidcLogin().idToken { it.subject("minji-sub").claim("name", "김민지") })
        }.andExpect {
            status { isOk() }
            jsonPath("$['authentication.name']") { value("minji-sub") }
        }
    }

    @Test
    fun `농장주만 보고서를 본다`() {
        mvc.get("/owner/report") { with(oidcLogin()) }.andExpect { status { isForbidden() } }
        mvc.get("/owner/report") { with(oidcLogin().authorities(SimpleGrantedAuthority("ROLE_farm-owner"))) }
            .andExpect { status { isOk() } }
    }
}
```

- 문서: https://docs.spring.io/spring-security/reference/servlet/test/mockmvc/oauth2.html

---

## F. Keycloak과 함께 쓰기 (21장)

### F-1. 요청 하나를 끝까지

민지가 `http://localhost:8090/fields`를 열었을 때 [실행] logs/25-end-to-end-http.txt

| 순서 | 누가 어디로 | 실린 것 |
|---|---|---|
| 1 | 브라우저 → 웹 `GET /fields` | `Cookie: JSESSIONID=…`. **토큰은 브라우저에 없다** |
| 2 | 웹 안에서 | 세션의 사용자 이름으로 저장소에서 액세스 토큰을 꺼낸다. 곧 끝날 것이면 갱신한다 |
| 3 | 웹 → API `GET /fields` | `Authorization: Bearer eyJhbGciOi…` |
| 4 | API 안에서 | 서명, `iss`, `aud`, 시각을 보고 `SCOPE_fields.read`가 있는지 본다. 인가 서버에 묻지 않는다 |
| 5 | API → 웹 → 브라우저 | `[{"id":1,"name":"앞밭","area":1200},{"id":2,"name":"비닐하우스","area":300}]` |

3번의 실제 요청과 응답

```http
GET /fields HTTP/1.1
Host: localhost:8092
Authorization: Bearer eyJhbGciOi…
```

```http
HTTP/1.1 200
Cache-Control: no-cache, no-store, max-age=0, must-revalidate
Content-Type: application/json

[{"id":1,"name":"앞밭","area":1200},{"id":2,"name":"비닐하우스","area":300}]
```

- 브라우저와는 세션 쿠키로, API와는 토큰으로 이야기한다. 17장의 BFF와 같은 모양이다.

### F-2. 앱을 코드로 등록하기 (DCR)

연습용 Realm에서 해 본 것이다. [실행] logs/28-dcr.txt, 스크립트는 `tools/dcr.sh`. 등록 주소는 Discovery의 `registration_endpoint`다.

| 한 일 | 답 |
|---|---|
| 토큰 없이 등록(익명) | 403 `Policy 'Trusted Hosts' rejected request to client-registration service. Details: Host not trusted.` |
| 관리자가 만든 initial access token으로 등록 | **201** |
| 같은 initial access token으로 또 등록(쓸 수 있는 횟수를 1로 만들었다) | 401 `No remaining count on initial access token` |
| `"scope":"fields.read"`를 적어 등록 | 403 `Policy 'Allowed Client Scopes' rejected request …` |
| 응답으로 받은 registration access token으로 읽기, 지우기 | 200, 204 |

요청

```http
POST /realms/saessak-spring/clients-registrations/openid-connect HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{"client_name":"수확일지","redirect_uris":["https://diary.example/callback"],"grant_types":["authorization_code","refresh_token"],"token_endpoint_auth_method":"client_secret_basic"}
```

응답 (필요한 항목만 남겼다)

```http
HTTP/1.1 201 Created
Location: http://localhost:8180/realms/saessak-spring/clients-registrations/openid-connect/04931a4b-214a-4f2c-a053-3e4451dc6834

{
  "client_id": "04931a4b-214a-4f2c-a053-3e4451dc6834",
  "client_secret": "Z2Ed44zM…",
  "client_secret_expires_at": 0,
  "client_name": "수확일지",
  "redirect_uris": ["https://diary.example/callback"],
  "grant_types": ["authorization_code", "refresh_token"],
  "token_endpoint_auth_method": "client_secret_basic",
  "scope": "address phone organization offline_access microprofile-jwt",
  "registration_client_uri": "http://localhost:8180/realms/saessak-spring/clients-registrations/openid-connect/04931a4b-…",
  "registration_access_token": "eyJhbGciOi…"
}
```

- `client_id`는 우리가 고르지 못하고 서버가 UUID로 만든다.
- 우리 서비스의 스코프(`fields.read`)는 등록 정책이 막는다. 쓰게 하려면 관리 콘솔의 `Clients` > `Client registration`에 있는 정책 `Allowed Client Scopes`에 더해야 한다.
- 익명 등록은 `Trusted Hosts` 정책이 기본으로 막고 있다. 이 정책을 지우면 누구나 등록을 요청할 수 있게 된다(동의 화면을 강제하고 200개까지로 막는 정책은 따로 있다).
- 표준 쪽의 변화(MCP가 DCR 대신 CIMD를 권하는 것)는 facts-standards.md H-2에 있다.

### F-3. 브라우저와 서버가 다른 주소로 Keycloak을 볼 때

앱을 컨테이너에 넣으면 브라우저는 `localhost:8180`으로, 앱은 `keycloak:8080` 같은 이름으로 같은 Keycloak을 본다. 맥에서 `localhost`와 `127.0.0.1`로 나눠 흉내 냈다. [실행] logs/35-split-address.txt

| 앱 | 설정 | 결과 |
|---|---|---|
| API | `issuer-uri`는 토큰에 적힌 주소, `jwk-set-uri`는 API가 닿는 주소 | **200.** 둘을 함께 적으면 Discovery를 읽지 않고 `jwk-set-uri`만 부른다. `iss`는 여전히 견준다 |
| 웹 | `authorization-uri`만 브라우저가 가는 주소, `token-uri`, `jwk-set-uri`, `user-info-uri`는 서버가 닿는 주소 | 토큰까지 받고 **`userinfo`에서 401** |
| 웹 | 위에서 `user-info-uri`를 비움 | 로그인은 된다(Keycloak이 이름과 이메일을 ID 토큰에도 넣어 주어서다). 그러나 **토큰을 갱신할 때 실패한다**: 400 `Invalid token issuer. Expected 'http://127.0.0.1:8180/realms/…'` |

- API는 이 방법으로 풀린다. 웹은 앱의 설정만으로 풀리지 않는다. 로그인만 되고 5분 뒤에 끊기는 모양이 되기 쉽다. `hostname`을 정하지 않은 개발 모드의 Keycloak은 **부른 주소를 발급자로 삼기 때문에**, 다른 주소로 발급된 토큰을 남의 것으로 본다.
- Keycloak에 `hostname`(브라우저가 쓰는 전체 주소)과 `hostname-backchannel-dynamic=true`를 함께 정하는 것이 바른 길이다. 설명은 keycloak/facts.md의 hostname 절에 있다. (이 조합은 실행하지 않았다. 함께 쓰는 Keycloak이라 설정을 바꾸지 않았다)
- **웹에서 `issuer-uri` 없이 주소를 하나씩 적으면 ID 토큰의 `iss`를 확인하지 않게 된다**(B-5).

### F-4. 이 예제를 위해 Keycloak에 더한 설정

`realm.py`가 만드는 것 말고 `tools/setup_realm.py`가 더하는 것이다. 이름은 관리 콘솔의 표시다.

| 어디 | 설정 | 까닭 | 절 |
|---|---|---|---|
| `farm-web`의 `farm-web-dedicated` 스코프 | 매퍼 `User Realm Role`. `Token Claim Name`은 `roles`, `Multivalued` 켬, `Add to ID token` 켬, `Add to access token` 끔 | 웹 앱이 역할을 알게 한다 | B-7 |
| `farm-web` | `Backchannel logout URL` = `http://localhost:8090/logout/connect/back-channel/keycloak`, `Backchannel logout session required` 켬 | 로그아웃 알림 | D-2 |
| `farm-api` | `Standard Token Exchange` 켬 | 토큰 바꾸기 | E-9 |
| Realm의 클라이언트 | `worklog-api`(시크릿 있음, 로그인 흐름 끔) | 바꾼 토큰의 대상 | E-9 |
| 클라이언트 스코프 | `worklog-api`(`Audience` 매퍼로 `aud`에 `worklog-api`를 넣는다). `farm-api`에 `Optional`로 붙인다 | 토큰을 바꿀 때 `scope=worklog-api`로 고른다 | E-9 |

---

## G. 6에서 7로, 그리고 옛 글

### G-1. 없어진 것과 기본이 바뀐 것

공식 목록: https://docs.spring.io/spring-security/reference/7.0/whats-new.html , https://docs.spring.io/spring-security/reference/7.1/whats-new.html

| 6까지 | 7 | 확인 |
|---|---|---|
| `DefaultAuthorizationCodeTokenResponseClient`와 `Default…TokenResponseClient` 모두 | 삭제. `RestClientAuthorizationCodeTokenResponseClient`처럼 `RestClient…`로 시작하는 것을 쓴다(6.4부터 있었다) | [실행] 컴파일 오류 |
| `OAuth2AuthorizationCodeGrantRequestEntityConverter` 등 `…RequestEntityConverter` | 삭제. `setParametersCustomizer`, `addParametersConverter`, `setHeadersConverter` | [소스] |
| password grant (`AuthorizationGrantType.PASSWORD`, `.password()`, `PasswordOAuth2AuthorizedClientProvider`) | 삭제 | [실행] 컴파일 오류 |
| `authorizeRequests` | 삭제. `authorizeHttpRequests` | [실행] 컴파일 오류 |
| `.and()`로 잇기, 인자 없는 `.oauth2Login()` | 삭제. 람다 방식만 | [실행] 컴파일 오류 |
| `AntPathRequestMatcher`, `MvcRequestMatcher` | 삭제. `PathPatternRequestMatcher` | [소스] |
| PKCE는 시크릿이 없는 클라이언트만 | 모두 기본 | [소스] [실행] |
| 로그인하러 보내는 `Location`이 전체 주소 | 상대 주소 | [소스] [실행] |
| ID 토큰을 푸는 디코더를 등록마다 기억한다 | 기억하지 않는다. 로그인마다 공개 키를 읽는다 | [소스] [실행] |
| 401에 `Bearer`만 | `Bearer resource_metadata="…"` | [실행] |
| 권한 목록에 `SCOPE_…`뿐 | `FACTOR_BEARER` 등이 함께 있다. 권한의 개수를 세거나 첫 번째를 꺼내는 코드가 깨진다 | [실행] |
| 공급자 네 곳 | X가 더해져 다섯 곳 | [소스] |
| Jackson 2 | Jackson 3(`tools.jackson`) | [문서] |
| DPoP이 저절로 켜진다(6.5, 7.0) | 7.1부터 직접 켠다 | [소스] |

옛 글의 코드를 7.2.1로 컴파일했을 때의 오류 [실행] logs/21-old-code-compile.txt

```text
e: 6:60 Unresolved reference 'DefaultAuthorizationCodeTokenResponseClient'.
e: 18:22 Unresolved reference 'DefaultAuthorizationCodeTokenResponseClient'.
e: 23:10 Unresolved reference 'authorizeRequests' on receiver of type 'HttpSecurity'.
e: 23:30 Unresolved reference 'it'.
e: 25:101 Candidate 'fun BigInteger.and(other: BigInteger): BigInteger' is inapplicable because of a receiver type mismatch.
e: 25:107 Unresolved reference 'oauth2Login' on receiver of type 'BigInteger'.
e: 26:70 Unresolved reference 'password' on receiver of type 'OAuth2AuthorizedClientProviderBuilder'.
e: 27:40 Unresolved reference 'PASSWORD'.
```

### G-2. 옛 글 "Spring Security OAuth2 Client 실전"의 줄별 영향

줄 번호는 `docs/_study/oauth/16-spring-security.md`(457줄) 기준이다.

| 줄 | 옛 글 | 지금 |
|---|---|---|
| 21, 30, 35, 39, 447 | `spring-boot-starter-oauth2-client` | 새 이름이 있다(A-2). 옛 이름도 아직 돈다 |
| 29 | `spring-boot-starter-security`를 따로 적는다 | 필요 없다 |
| 31 | `spring-boot-starter-web` | `spring-boot-starter-webmvc` |
| 41~46 | 필터 둘을 "빈"으로 등록한다 | 필터는 빈이 아니라 `SecurityFilterChain`을 만들 때 들어간다. Boot가 등록하는 빈은 `ClientRegistrationRepository`, `OAuth2AuthorizedClientService`, `OAuth2AuthorizedClientRepository`, 그리고 체인이 없을 때의 기본 체인이다 |
| 73 | "Spring Security 6 기준" | 7.2 기준으로 다시 쓴다. 75~97줄의 코드는 7.2.1에서도 컴파일된다. [실행] logs/39-old-snippets.txt |
| 77 | `@EnableWebSecurity` | Boot에서는 없어도 된다 |
| 85 | `/login/**`를 `permitAll`에 넣는다 | 콜백은 앞쪽 필터가 처리하므로 필요 없다. `/login`은 `loginPage`를 쓸 때만 필요하다 |
| 90 | `loginPage("/login")` | 화면을 직접 만들지 않으면 **404**다(B-9) |
| 91 | `defaultSuccessUrl("/home", true)` | 처음 열려던 주소로 돌아가지 않게 된다(B-9) |
| 93 | `logoutSuccessUrl("/")` | 우리 세션만 끝난다(D-3) |
| 103, 107~112, 448 | 공급자 네 곳 | X가 더해져 다섯 곳(J-1) |
| 117 | 구글의 `token-uri`가 `www.googleapis.com/oauth2/v4/token` | Spring의 소스에는 지금도 이 값이 있다. 구글의 Discovery는 `https://oauth2.googleapis.com/token`이다. 옛 주소도 아직 답한다 |
| 126 | Keycloak 같은 서버는 "`provider` 블록을 직접 작성해 엔드포인트를 명시해야 한다" | `issuer-uri` 한 줄이면 된다. 카카오와 네이버도 그렇다(I-1) |
| 159~166 | 네이버의 `scope: name, email` | 네이버 문서에 `scope`로 항목을 고르는 설명이 없다. 받을 정보는 개발자센터에서 고른다. 보내지 않아도 된다 |
| 173, 176, 212 | `user-name-attribute: response`로 두면 "그 안을 뒤진다" | **틀렸다.** 안쪽을 뒤지지 않고 `response` 맵 전체를 글자로 바꾼 것이 사용자 이름이 된다(I-3) |
| 188 | 카카오 `client-secret`은 "선택 사항" | 기본으로 켜져 있고, 켜져 있으면 필수다(H-2) |
| 204, 237, 449 | Basic으로 보내면 실패한다 | 맞다. 실제 오류는 401 `KOE101`, `Not exist client_id [null]`이다(H-2) |
| 210 | 네이버 OIDC는 X, 카카오는 "일부" | 둘 다 지원한다. 카카오는 콘솔에서 켜고, 네이버는 주소가 따로 있다 |
| 213 | 네이버는 "Basic 가능" | 근거를 찾지 못했다. 문서와 Discovery에는 `client_secret_post`(와 `none`)만 있다 |
| 222, 225, 248 | 400, `[invalid_client] invalid client_id or redirect_uri` | 실제로는 **401**이고 문구도 다르다(H-2) |
| 257 | "Spring Security 6부터는 이 값을 … 매핑한다" | `issuer-uri`를 쓰면 적을 필요도 없다 |
| 261 | "2024년 이후 토글을 추가했다. 꺼져 있으면 보내서는 안 된다" | 지금은 키를 만들면 켜진 채로 나온다. 위치도 `[앱] > [플랫폼 키] > [REST API 키]`로 바뀌었다 |
| 267 | 등록하지 않은 scope는 "무음 실패" | `KOE205` 오류가 뜬다 |
| 276, 380 | `DefaultAuthorizationCodeTokenResponseClient`, `RestTemplate` | 삭제. `RestClientAuthorizationCodeTokenResponseClient`, `RestClient` |
| 282 | 폼 형식 응답에는 `FormHttpMessageConverter`를 더한다 | 이 변환기는 **요청 본문**을 만드는 데 쓰인다. 더해도 폼 응답이 `OAuth2AccessTokenResponse`로 바뀌지 않는다. Spring은 `Accept: application/json`을 보내므로 깃허브도 JSON으로 답한다 |
| 285 | `setRequestEntityConverter` | 삭제. `setParametersCustomizer`(I-4) |
| 289~311 | 토큰 클라이언트를 바꾸는 코드 | 컴파일되지 않는다. 새 코드는 I-4 |
| 315~321 | `tokenEndpoint { accessTokenResponseClient(…) }` | 지금도 되지만 빈으로만 등록해도 가져다 쓴다 |
| 325~345 | `expires_in`이 문자열일 때를 위한 변환기 | 필요 없다. 기본 변환기가 문자열도 숫자로 바꾼다. 네이버의 `"3600"`으로 확인했다 |
| 355~371, 388~394 | 필터 흐름 | 큰 흐름은 맞다. OIDC면 `OidcAuthorizationCodeAuthenticationProvider`가 맡고, 공개 키를 읽는 단계가 빠져 있다(B-4) |
| 378, 391 | `state`가 다르면 `invalid_state_parameter` | `authorization_request_not_found`다(B-10) |
| 379 | `OAuth2LoginAuthenticationProvider`가 조율한다 | `openid` 스코프가 있으면 이 클래스는 넘기고 다른 클래스가 맡는다 |
| 381 | `user-info-uri`가 없으면 NPE | `missing_user_info_uri` 오류다 |
| 402~432 | `DefaultOAuth2UserService`를 이어 이메일로 회원을 찾는다 | 문제가 셋이다. ① 구글은 OIDC라 **이 서비스가 불리지 않는다**(OIDC용은 `OidcUserService`) ② 이름 속성으로 적은 `"id"`가 구글과 네이버의 응답 맨 바깥에 없어 예외가 난다 ③ 이메일로 회원을 찾으면 계정을 빼앗길 수 있다(B-8) |
| 417 | 카카오의 `email`을 `as String`으로 꺼낸다 | 동의하지 않으면 없다. 예외가 난다 |

### G-3. 옛 글 "Keycloak으로 AS 구축"의 Spring 부분

줄 번호는 `docs/_study/oauth/17-keycloak.md` 기준이다.

| 줄 | 옛 글 | 지금 |
|---|---|---|
| 331~333 | 서버에서 도는 앱을 `spa-frontend`, `client-authentication-method: none`으로 붙인다 | 서버 앱은 시크릿을 지킬 수 있으니 기밀 클라이언트(`farm-web`)로 등록한다 |
| 335 | `redirect-uri`를 적는다 | 기본값과 같아 필요 없다 |
| 343 | `user-name-attribute: preferred_username` | `authentication.name`이 바뀔 수 있는 값이 되고 토큰 저장소의 열쇠도 그것이 된다. 기본값 `sub`를 둔다 |
| 353~367 | 로그아웃 처리기 | 7.2.1에서도 컴파일된다. [실행] logs/39-old-snippets.txt |
| 373~381 | ID 토큰 검증 항목 | 맞다. 빠진 것은 RS256만 받는다는 것과 콜백의 `iss`를 보지 않는다는 것(B-5) |
| 389~390 | `KC_HOSTNAME`과 `KC_HOSTNAME_ADMIN`으로 나눈다 | `KC_HOSTNAME_ADMIN`은 관리 콘솔의 주소다. 서버끼리 부르는 주소를 나누는 것은 `hostname-backchannel-dynamic`이다(F-3) |

### G-4. Authorization Server가 합쳐진 상태

- 따로 있던 Spring Authorization Server가 **Spring Security 7.0부터 한 프로젝트**가 됐다. 저장소의 README가 앞으로의 개발은 Spring Security에서 한다고 알린다. 1.5.x가 마지막 독립판이고 최신은 1.5.8이다. https://github.com/spring-projects/spring-authorization-server , https://docs.spring.io/spring-security/reference/7.0/whats-new.html
- 좌표는 그대로 `org.springframework.security:spring-security-oauth2-authorization-server`이고 판 번호만 Spring Security를 따라 7.x가 됐다. Boot starter는 `spring-boot-starter-security-oauth2-authorization-server`다. [실행] Maven Central 확인
- 7.0에서 클라이언트 자동 등록(RFC 7591)이 들어왔고, PKCE 요구가 기본으로 켜졌다. [문서] 7.0의 새 소식
- Boot의 자동 설정은 시작용이다. 등록한 클라이언트를 메모리에 두는 `InMemoryRegisteredClientRepository`를 두고 문서가 개발용으로만 쓰라고 권한다. https://docs.spring.io/spring-boot/reference/security/oauth2.html
- 21장 1절에서 쓸 구분: Keycloak은 **설치해서 쓰는 제품**(사용자 저장, 로그인 화면, 관리 콘솔까지), Spring Authorization Server는 **인가 서버를 직접 만들 때 쓰는 부품**이다(사용자 관리와 화면은 우리가 만든다). 문서: https://docs.spring.io/spring-security/reference/servlet/oauth2/authorization-server/index.html . 예제로 돌려 보지는 않았다.

---

## H. 카카오와 네이버 (20장)

2026-12-22에 공식 문서와 Discovery 문서를 직접 읽었다.
- 카카오: https://developers.kakao.com/docs/ko/kakaologin/common (개념), …/rest-api (주소와 매개변수), …/prerequisite (설정), …/utilize (활용), …/trouble-shooting (오류), Discovery https://kauth.kakao.com/.well-known/openid-configuration
- 네이버: https://developers.naver.com/docs/login/devguide/devguide.md (개발 가이드), …/api/api.md (API 명세), …/profile/profile.md (프로필), …/verify/verify.md (검수), Discovery https://nid.naver.com/.well-known/openid-configuration

### H-1. 한눈에 견주기

| | 카카오 | 네이버 (예전 OAuth 2.0) | 네이버 (OIDC) |
|---|---|---|---|
| 인가 주소 | `https://kauth.kakao.com/oauth/authorize` | `https://nid.naver.com/oauth2.0/authorize` | `https://nid.naver.com/oauth2/authorize` |
| 토큰 주소 | `https://kauth.kakao.com/oauth/token` | `https://nid.naver.com/oauth2.0/token` | `https://nid.naver.com/oauth2/token` |
| 사용자 정보 | `https://kapi.kakao.com/v2/user/me`, OIDC는 `https://kapi.kakao.com/v1/oidc/userinfo` | `https://openapi.naver.com/v1/nid/me` | 같다 |
| 발급자 | `https://kauth.kakao.com` | | `https://nid.naver.com` |
| OIDC | 된다. 콘솔에서 켠다 | 안 된다 | 된다. `scope=openid` 필수 |
| client_secret | 기본으로 켜져 있고, 켜져 있으면 필수 | 필수 | 문서에는 선택(`none`도 받는다) |
| 시크릿을 보내는 법 | **본문만**(`client_secret_post`) | 본문이나 주소의 매개변수 | `client_secret_post`, `none` |
| PKCE | Discovery에 `S256`이 있다. 인가 요청의 매개변수 표에는 없다 | 문서에 없다 | S256 지원(선택). 앱 SDK 6.0부터는 필수 |
| `state` | 선택(권장) | 필수 | 선택 |
| 액세스 토큰 수명 | REST API 6시간 | 기본 1시간 | 응답의 `expires_in` |
| 리프레시 토큰 | 2달. 한 달 남았을 때부터 새것을 준다 | 갱신해도 새것을 주지 않는다. 수명은 문서에 없다 | 수명은 문서에 없다 |
| 응답의 모양 | `id`, `kakao_account.profile.nickname`, `kakao_account.email` | 전부 `response` 안에 | 전부 `response` 안에. ID 토큰에는 이름과 이메일이 없다 |
| 사용자 번호 | 앱마다 다르다(`pairwise`) | 앱마다 다르다 | 앱마다 다르다 |
| 이메일을 확인했는지 | `is_email_valid`, `is_email_verified` | 알려 주지 않는다 | 알려 주지 않는다 |
| 로그아웃 | API가 있다 | **없다** | 없다 |
| 공개하기 전 | 이메일은 비즈 앱만, 그 밖의 개인정보는 심사 | 검수를 통과해야 아무나 로그인 | 같다 |

### H-2. 카카오

**client_secret**
- "REST API 키(앱과 함께 자동 생성된 키 포함)는 클라이언트 시크릿 기능이 활성화된 상태로 추가됩니다. 따라서 토큰 발급 요청 시 client_secret를 포함해야 합니다. 부득이한 경우 비활성화할 수 있습니다." (rest-api) 옛 글의 "선택 사항"은 이제 틀렸다.
- 위치가 2025-12-03 콘솔 개편으로 바뀌었다. 리다이렉트 URI와 클라이언트 시크릿 모두 `[앱] > [플랫폼 키] > [REST API 키]` 아래에 있다. https://developers.kakao.com/docs/ko/getting-started/app-key-migration
- 2년 이하 주기로 바꾸라고 권한다(utilize). 바꾸는 순간 옛 코드로는 토큰을 받지 못한다. 문서가 권하는 순서: 시크릿 기능을 끈다, 새로 발급한다, 서비스에 적용한다, 다시 켠다. https://developers.kakao.com/docs/ko/app-setting/app
- 갱신 요청에도 넣어야 한다.

**시크릿을 보내는 법.** 엉터리 값으로 토큰 주소를 불러 확인했다. [실행] 2026-12-22, 실제 카카오 서버

| 보낸 방법 | 답 |
|---|---|
| `Authorization: Basic`만 | HTTP **401** `{"error":"invalid_client","error_description":"Not exist client_id [null]","error_code":"KOE101"}` |
| 본문에 `client_id=fakeid` | 같은 오류인데 문구가 `Not exist client_id [fakeid]`로 바뀐다 |

- `[null]`이라는 말은 카카오가 헤더를 아예 읽지 않았다는 뜻이다. Discovery의 `token_endpoint_auth_methods_supported`도 `["client_secret_post"]` 하나다.

**OIDC**
- 켜는 곳: `[카카오 로그인] > [OpenID Connect]`의 상태를 `ON`.
- ID 토큰 클레임: `iss`(`https://kauth.kakao.com`), `aud`(앱 키), `sub`(회원번호), `iat`, `exp`, `auth_time`, `nonce`, `nickname`, `picture`, `email`. 서명은 RS256. 이메일은 유효한 값일 때만 들어 있다.
- **이름이 `name`이 아니라 `nickname`에 온다.** `name`은 따로 신청하는 "이름" 동의항목이다. 우리 코드가 `fullName` 다음에 `nickName`을 보는 까닭이다(B-7).
- 액세스 토큰과 ID 토큰의 수명이 같다.
- UserInfo(`/v1/oidc/userinfo`)의 `email_verified`는 "인증을 완료했고 유효한 이메일"일 때만 `true`다.

**scope와 동의항목**

| 이름 | 무엇 | 조건 |
|---|---|---|
| `profile_nickname` | 닉네임 | 누구나 |
| `profile_image` | 프로필 사진 | 누구나 |
| `account_email` | 이메일 | **비즈 앱**(또는 테스트 앱) |
| `name`, `gender`, `age_range`, `birthday`, `birthyear`, `phone_number` | 개인정보 | 권한 신청. 심사에 영업일 3~5일 |

- 비즈 앱은 사업자가 아니어도 된다. 본인인증을 하고 약관에 동의하면 "개인 개발자 비즈 앱"으로 바꿀 수 있다. https://developers.kakao.com/docs/ko/app-setting/app
- `scope`를 보내지 않으면 콘솔에 설정한 동의항목 전부를 묻고, OIDC를 켠 앱이면 ID 토큰도 준다. **`scope`를 보내면 적은 것만 묻고, `openid`를 함께 적어야 ID 토큰이 온다.** (utilize)
- 문서는 여러 값을 쉼표로 나누라고 하지만 Spring은 규격대로 공백으로 나눠 보낸다(L절).

**토큰의 수명**: 액세스 토큰 REST API 6시간(Android, iOS 12시간, JavaScript 2시간), 리프레시 토큰 2달. 갱신 응답에는 리프레시 토큰의 남은 기간이 **1달 미만일 때만** 새것이 들어 있다. 없으면 Spring은 옛것을 계속 쓴다. [문서] rest-api [소스] `RestClientRefreshTokenTokenResponseClient`

**사용자 정보의 모양** (`GET /v2/user/me`, 문서의 예를 줄임)

```json
{
  "id": 123456789,
  "connected_at": "2022-04-11T01:45:28Z",
  "kakao_account": {
    "profile_nickname_needs_agreement": false,
    "profile": { "nickname": "홍길동" },
    "email_needs_agreement": false,
    "is_email_valid": true,
    "is_email_verified": true,
    "email": "sample@sample.com"
  }
}
```

- 동의하지 않은 항목은 값이 없다. `…_needs_agreement`가 `true`면 다시 물을 수 있다는 뜻이다.
- 이메일을 쓰려면 `is_email_valid`와 `is_email_verified`가 **둘 다** `true`인지 본다. 유효하지 않으면 `ka***@kakao.com`처럼 가려진 값이 온다. (common)

**로그아웃과 연결 끊기**

| 하고 싶은 일 | 부르는 곳 | 일어나는 일 |
|---|---|---|
| 우리 앱의 토큰만 끝내기 | `POST https://kapi.kakao.com/v1/user/logout` (액세스 토큰) | 그 토큰과 짝인 리프레시 토큰을 폐기한다. **브라우저의 카카오계정 로그인은 남는다** |
| 카카오계정까지 로그아웃 | 브라우저를 `https://kauth.kakao.com/oauth/logout?client_id=…&logout_redirect_uri=…`로 | 카카오계정 세션을 끝내고 돌아온다. 돌아올 주소를 미리 등록해야 한다(최대 10개) |
| 탈퇴 | `POST https://kapi.kakao.com/v1/user/unlink` | 앱과 사용자의 연결을 끊고 토큰을 모두 폐기한다. 탈퇴할 때 반드시 부르라고 적혀 있다 |

- 처음 로그인한 뒤 24시간 안에 사용자 정보 API를 부르지 않으면 가입하지 않은 것으로 보고 연결을 끊는다. (common) Spring의 로그인은 그 자리에서 사용자 정보를 부르므로 보통은 걸리지 않는다.

**오류 코드** (trouble-shooting)

| 코드 | 언제 |
|---|---|
| KOE004 | 카카오 로그인이 꺼져 있다 |
| KOE005 | 테스트 앱인데 멤버가 아닌 사람이 로그인했다 |
| **KOE006** | 등록하지 않은 리다이렉트 URI |
| KOE007 | 등록하지 않은 로그아웃 리다이렉트 URI |
| KOE008 | 키의 종류가 다르다(REST API 키 자리에 JavaScript 키) |
| **KOE010** | 클라이언트 시크릿이 빠졌거나 틀렸다(`Bad client credentials`) |
| **KOE101** | 앱 키가 틀렸다(`Not exist client_id […]`). Basic으로 보냈을 때도 이것이다 |
| KOE114 | 코드를 받은 앱과 토큰을 요청한 앱이 다르다 |
| **KOE205** | 콘솔에서 설정하지 않은 동의항목을 `scope`에 넣었다 |
| KOE237 | 토큰 요청이 너무 잦다 |
| KOE303 | 인가 요청과 토큰 요청의 `redirect_uri`가 다르다 |
| **KOE320** | 코드를 이미 썼거나 만료됐다 |
| KOE322 | 리프레시 토큰이 끝났다 |
| `access_denied` | 사용자가 취소했다(`error_description=User denied access`) |

### H-3. 네이버

**주소가 두 벌이다.** 경로의 `oauth2.0`과 `oauth2`를 눈여겨본다. 개발 가이드가 OIDC를 "기존에 제공하고 있는 OAuth2.0 API와 별도로 분리하여" 제공한다고 적었다(3.5절).

**OIDC**
- ID 토큰 클레임: `iss`, `sub`, `aud`, `azp`, `exp`, `iat`, `jti`, `nonce`. **"이름, 이메일 같은 회원 프로필 정보는 id_token에 담기지 않습니다."** 필요하면 프로필 API를 부른다. (devguide 3.5.7)
- `scope`는 `openid`가 필수다. 이름이나 이메일을 고르는 `scope` 값은 없다. 받을 항목은 개발자센터의 앱 설정에서 정한다.
- 네이버의 공식 예제가 Spring Security 설정을 싣고 있다. `id`를 `sub`로 옮기는 `NaverOAuth2UserService`를 만들어 끼운다(I-3과 같은 까닭). Boot 3 기준이다. https://developers.naver.com/docs/login/web/web.md

**사용자 정보의 모양** (`GET https://openapi.naver.com/v1/nid/me`, 문서의 예)

```json
{
  "resultcode": "00",
  "message": "success",
  "response": {
    "id": "32742776",
    "nickname": "OpenAPI",
    "name": "오픈 API",
    "email": "openapi@naver.com",
    "age": "40-49",
    "gender": "F",
    "birthday": "10-01"
  }
}
```

- `id`는 앱마다 다르다. 같은 사람이라도 다른 앱에서는 값이 다르다. 2021-05-01 이후에 만든 앱은 64자 이내의 Base64 글자, 그 전의 앱은 숫자다. (devguide)
- 이메일은 사용자가 바깥 주소로 바꿀 수 있고, 확인된 주소인지 알려 주는 값이 없다. (profile)

**토큰**
- 예제의 `"expires_in":"3600"`은 숫자가 아니라 **글자**다. Spring의 기본 변환기는 둘 다 받아들인다. [실행] 가짜 공급자
- 갱신 응답에는 `refresh_token`이 없다. 폐기는 `POST /oauth2.0/revoke`(OIDC는 `/oauth2/revoke`)이고, 액세스 토큰을 폐기하면 짝인 리프레시 토큰도 함께 폐기된다. (api)
- **실패해도 200으로 답하는 때가 있다.** 엉터리 값으로 불러 확인했다. [실행] 2026-12-22, 실제 네이버 서버

| 주소 | 답 |
|---|---|
| `/oauth2.0/token` | HTTP **200** `{"error":"invalid_request","error_description":"no valid data in session"}` |
| `/oauth2/token` | HTTP 401 `{"error":"invalid_client", …}` |

**로그아웃**: "네이버 로그아웃에 대한 별도의 api가 없으며 사용자가 직접 네이버 서비스에서 로그아웃 하도록 처리하셔야 합니다." (api) 다시 묻게 하려면 인가 요청에 `auth_type=reauthenticate`(다시 로그인)나 `auth_type=reprompt`(다시 동의)를 붙인다. (devguide)

**검수** (verify)
- 통과하기 전에는 앱에 등록한 관리자와 테스터의 아이디로만 로그인된다. 개발은 이 상태로 할 수 있다.
- "이용자 식별자" 말고 다른 정보를 고르면 화면에서 실제로 쓰는 모습을 자료로 내야 한다. 통계용은 인정하지 않는다.
- **네이버로 가입하는 사람에게 우리 서비스의 비밀번호를 따로 받으면 반려된다.**
- 결과는 신청하고 2~3 영업일 안에 이메일로 온다.

---

## I. 카카오와 네이버를 Spring에 등록하기 (20장)

### I-1. application.yml

`issuer-uri`가 되는 쪽(OIDC)은 짧고, 예전 방식은 주소를 하나씩 적는다. 둘을 견주려고 함께 등록했다. 실제 서비스는 하나만 고른다. [실행] 프로필 `social`

```yaml
spring:
  security:
    oauth2:
      client:
        registration:
          # 카카오: OpenID Connect를 켠 앱. 주소와 인증 방식(client_secret_post)은 issuer-uri에서 읽어 온다
          kakao:
            client-id: ${KAKAO_REST_API_KEY:kakao-rest-api-key}
            client-secret: ${KAKAO_CLIENT_SECRET:kakao-client-secret}
            scope: openid, profile_nickname, account_email
            client-name: 카카오
          # 카카오: OpenID Connect를 켜지 않은 앱. 주소를 하나씩 적는다
          kakao-oauth2:
            provider: kakao-oauth2
            client-id: ${KAKAO_REST_API_KEY:kakao-rest-api-key}
            client-secret: ${KAKAO_CLIENT_SECRET:kakao-client-secret}
            client-authentication-method: client_secret_post      # Basic 헤더는 읽지 않는다
            authorization-grant-type: authorization_code
            redirect-uri: "{baseUrl}/login/oauth2/code/{registrationId}"
            scope: profile_nickname, account_email
            client-name: 카카오(OAuth 2.0)
          # 네이버: OpenID Connect 주소(/oauth2/)
          naver:
            client-id: ${NAVER_CLIENT_ID:naver-client-id}
            client-secret: ${NAVER_CLIENT_SECRET:naver-client-secret}
            scope: openid
            client-name: 네이버
          # 네이버: 예전부터 있던 OAuth 2.0 주소(/oauth2.0/)
          naver-oauth2:
            provider: naver-oauth2
            client-id: ${NAVER_CLIENT_ID:naver-client-id}
            client-secret: ${NAVER_CLIENT_SECRET:naver-client-secret}
            client-authentication-method: client_secret_post
            authorization-grant-type: authorization_code
            redirect-uri: "{baseUrl}/login/oauth2/code/{registrationId}"
            client-name: 네이버(OAuth 2.0)
          google:
            client-id: ${GOOGLE_CLIENT_ID:google-client-id}
            client-secret: ${GOOGLE_CLIENT_SECRET:google-client-secret}
          github:
            client-id: ${GITHUB_CLIENT_ID:github-client-id}
            client-secret: ${GITHUB_CLIENT_SECRET:github-client-secret}
        provider:
          kakao:
            issuer-uri: https://kauth.kakao.com
          kakao-oauth2:
            authorization-uri: https://kauth.kakao.com/oauth/authorize
            token-uri: https://kauth.kakao.com/oauth/token
            user-info-uri: https://kapi.kakao.com/v2/user/me
            user-name-attribute: id
          naver:
            issuer-uri: https://nid.naver.com
          naver-oauth2:
            authorization-uri: https://nid.naver.com/oauth2.0/authorize
            token-uri: https://nid.naver.com/oauth2.0/token
            user-info-uri: https://openapi.naver.com/v1/nid/me
            user-name-attribute: response
```

- `issuer-uri`를 쓰면 카카오와 네이버 모두 인증 방법이 저절로 `client_secret_post`로 정해진다. 옛 글이 강조한 한 줄이 필요 없다.
- `naver-oauth2`의 `user-name-attribute: response`는 옛 글의 값을 그대로 두고 무슨 일이 생기는지 보려고 적은 것이다. 이름이 맵 전체가 되므로 **반드시 I-3의 처리가 있어야 한다.**
- 등록 이름(`kakao`)이 콜백 주소에 들어간다. 카카오와 네이버 콘솔에 `https://farm.saessak.example/login/oauth2/code/kakao`처럼 끝까지 등록한다.
- 앞에 로드밸런서가 있으면 `{baseUrl}`이 `http://…`로 만들어져 `KOE006`이 나기 쉽다. `server.forward-headers-strategy: framework`(또는 `native`)로 원래 주소를 알려 준다. [문서] (실행하지 않음)

### I-2. 앱이 만드는 인가 요청 주소

[실행] logs/16-social-urls.txt (주소의 매개변수를 풀어 적은 것)

```text
### kakao
  → https://kauth.kakao.com/oauth/authorize
     response_type = code
     client_id = kakao-rest-api-key
     scope = openid profile_nickname account_email
     state = dVlAgON4m21H3XYtioW2WfD6lbMGfOIArY9qmKw9B5A=
     redirect_uri = http://localhost:8090/login/oauth2/code/kakao
     nonce = K5tLDsGJYXt2f5qORmchw9Pw5_2kTw8mLPXSwJv9WaQ
     code_challenge = kuvF4G7GkRghygcK3odMpwBIB-Lfdol1pNqzjVwN6h8
     code_challenge_method = S256

### kakao-oauth2
  → https://kauth.kakao.com/oauth/authorize
     response_type = code
     client_id = kakao-rest-api-key
     scope = profile_nickname account_email
     state = f_ruC7yTKygOwty2hn5SyR7rjMPO3CoXLcLXTqxQ9Wk=
     redirect_uri = http://localhost:8090/login/oauth2/code/kakao-oauth2
     code_challenge = _fPoZ_7cxTdjDAH9t5lcBkGuxyarO5kRMgvZ3z7jDqM
     code_challenge_method = S256

### naver
  → https://nid.naver.com/oauth2/authorize
     response_type = code
     client_id = naver-client-id
     scope = openid
     state = thi2zL7TCx5q3stcdp6lOM_yUeTKR1J-JFrtv5ON8og=
     redirect_uri = http://localhost:8090/login/oauth2/code/naver
     nonce = CRldZpU2AKAMpSJVoVAROBL5Ggums1zwQg1njhXkpNk
     code_challenge = 3U0mn5sYnKBlH0ud3VQfXn7cCJbfANwGN561-RTD-3A
     code_challenge_method = S256

### naver-oauth2
  → https://nid.naver.com/oauth2.0/authorize
     response_type = code
     client_id = naver-client-id
     state = hgeLh1OCEvAQnvgV4OOpSqCb9zqsuV_9YSjGvLfiflo=
     redirect_uri = http://localhost:8090/login/oauth2/code/naver-oauth2
     code_challenge = QWWfz9kaIXZGuWYMduxmgcAEWkbuQRVpe5dIic5maYA
     code_challenge_method = S256
```

- OIDC 쪽(`kakao`, `naver`)에는 `nonce`가 있고 예전 쪽에는 없다. PKCE는 넷 모두에 붙는다. 예전 네이버 주소가 `code_challenge`를 무시하는지 거절하는지는 확인하지 못했다(L절). 거절한다면 B-6의 방법으로 끈다.

### I-3. 사용자 정보를 하나로 맞추기

가짜 공급자로 끝까지 로그인해 본 결과 [실행] logs/17-social-login.txt(손보기 전), logs/18-social-unified.txt(손본 뒤)

| 등록 | 손보기 전의 `authentication.name` | 손본 뒤 |
|---|---|---|
| `kakao` (OIDC) | `123456789` | 같다 |
| `kakao-oauth2` | `123456789`. 이메일은 `kakao_account` 안에 묻혀 있다 | `123456789`, 이름과 이메일이 맨 바깥에 |
| `naver-oauth2` | **`{email=openapi@naver.com, nickname=OpenAPI, … id=32742776, name=오픈 API, birthday=10-01}`** | `32742776` |
| `naver` (OIDC) | **로그인 실패.** `Attribute value for 'sub' cannot be null` | `32742776` |

- `naver-oauth2`를 그대로 두면 **이메일과 생일이 든 글자 전체가 사용자 이름**이 된다. 로그와 토큰 저장소의 열쇠에 개인정보가 남고, 별명 하나만 바꿔도 다른 사람이 된다.
- `naver`(OIDC)는 프로필 응답이 `response`로 감싸여 있어 `sub`가 없다. Spring은 UserInfo의 `sub`가 ID 토큰의 `sub`와 같은지 견주므로 로그인을 끝내지 못한다. 이때 난 예외는 로그인 실패가 아니라 서버 오류(500)로 처리되어 **우리가 만든 실패 처리기가 불리지 않는다.** [실행]

OIDC 쪽의 처리. `OidcUserService`가 UserInfo를 읽을 때 쓰는 서비스에 변환기를 끼운다(B-7의 `delegate`)

```kotlin
/**
 * 네이버의 프로필 응답은 { "response": { "id": … } } 라서 OIDC의 UserInfo 모양이 아니다.
 * 안쪽을 밖으로 꺼내고 id를 sub로 옮겨 적어야 OidcUserService가 받아들인다.
 */
val naverProfileToUserInfo = Converter<OAuth2UserRequest, Converter<Map<String, Any>, Map<String, Any>>> { request ->
    Converter { body ->
        @Suppress("UNCHECKED_CAST")
        val response = body["response"] as? Map<String, Any>
        if (request.clientRegistration.registrationId != "naver" || response == null) body
        else response + ("sub" to response.getValue("id"))
    }
}
```

OAuth 2.0 쪽의 처리. 공급자마다 다른 모양에서 필요한 값만 꺼낸다

```kotlin
/** 공급자마다 모양이 다른 응답에서 우리에게 필요한 것만 꺼낸 것 */
data class SocialProfile(val id: String, val name: String?, val email: String?, val emailVerified: Boolean) {
    companion object {
        fun of(registrationId: String, body: Map<String, Any?>): SocialProfile = when {
            registrationId.startsWith("kakao") -> {
                val account = body.child("kakao_account")
                SocialProfile(
                    id = body["id"].toString(),
                    name = account.child("profile")["nickname"] as String?,
                    email = account["email"] as String?,
                    emailVerified = account["is_email_valid"] == true && account["is_email_verified"] == true,
                )
            }
            registrationId.startsWith("naver") -> {
                val r = body.child("response")
                // 네이버는 이메일을 확인했는지 알려 주지 않는다
                SocialProfile(r["id"].toString(), (r["name"] ?: r["nickname"]) as String?, r["email"] as String?, false)
            }
            registrationId == "github" ->
                SocialProfile(body["id"].toString(), (body["name"] ?: body["login"]) as String?, body["email"] as String?, false)
            else -> error("모르는 공급자: $registrationId")
        }

        @Suppress("UNCHECKED_CAST")
        private fun Map<String, Any?>.child(key: String) = this[key] as? Map<String, Any?> ?: emptyMap()
    }
```

```kotlin
override fun loadUser(request: OAuth2UserRequest): OAuth2User {
    val user = delegate.loadUser(request)
    val registrationId = request.clientRegistration.registrationId
    val profile = SocialProfile.of(registrationId, user.attributes)
    val member = members.findOrCreate(registrationId, profile.id, profile.name ?: "이름 없음", profile.email)
    val attributes = buildMap<String, Any> {
        put("id", profile.id); put("name", member.name); put("memberId", member.id)
        profile.email?.let { put("email", it) }
    }
    return DefaultOAuth2User(user.authorities, attributes, "id")
}
```

- `loadUser` 앞의 `delegate`는 `DefaultOAuth2UserService()`다.
- 이 코드가 회원 표의 `issuer` 자리에 등록 이름을 넣는 것은 예제를 짧게 하려는 것이다. 실제로는 우리만의 공급자 코드를 쓴다(B-8).
- 계정을 합치는 문제: 카카오와 네이버로 들어온 두 회원의 이메일이 같아도 **저절로 합치지 않는다.** 이미 로그인한 상태에서 "다른 계정 연결하기"를 눌러 그 공급자로 한 번 더 로그인하게 하고, 그때 `member_login`에 줄을 더한다. (추론. 23장 5절과 같은 원칙)

### I-4. 토큰 요청 손보기

공급자가 매개변수를 더 요구하거나 응답이 조금 다를 때 쓴다. 빈으로 등록하면 `oauth2Login`이 가져다 쓴다. 옛 글 289~311줄을 대신하는 코드다. [실행] 프로필 `social,fake,token-client`

```kotlin
/** 코드를 토큰으로 바꾸는 요청을 손본다. 빈으로 등록하면 oauth2Login이 가져다 쓴다. */
@Configuration
class TokenClientConfig {

    @Bean
    fun codeTokenClient(): OAuth2AccessTokenResponseClient<OAuth2AuthorizationCodeGrantRequest> =
        RestClientAuthorizationCodeTokenResponseClient().apply {
            setRestClient(restClient())
            // 요청 본문의 매개변수를 더하거나 바꾸거나 뺀다. 예를 들어 애플의 client_secret은 여기서 그때그때 만들어 넣는다.
            setParametersCustomizer { parameters -> parameters.set("made-by", "farm-web") }
        }

    private fun restClient(): RestClient {
        val http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build()
        val toToken = DefaultMapOAuth2AccessTokenResponseConverter()
        val tokenConverter = OAuth2AccessTokenResponseHttpMessageConverter().apply {
            // 네이버(/oauth2.0/token)는 실패해도 200으로 답하고 본문에만 error를 적는다
            setAccessTokenResponseConverter { body ->
                check("error" !in body) { "토큰 응답이 오류다: ${body["error"]}, ${body["error_description"]}" }
                toToken.convert(body)
            }
        }
        return RestClient.builder()
            .requestFactory(JdkClientHttpRequestFactory(http).apply { setReadTimeout(Duration.ofSeconds(5)) })
            .configureMessageConverters {
                it.addCustomConverter(FormHttpMessageConverter())
                it.addCustomConverter(tokenConverter)
            }
            .defaultStatusHandler(OAuth2ErrorResponseErrorHandler())
            .build()
    }
}
```

- `setRestClient`로 통째로 바꾸면 기본값이 넣어 주던 **변환기 둘과 오류 처리기를 우리가 다시 넣어야 한다.** 첫째 변환기는 요청 본문을 쓰고, 둘째는 응답을 읽는다. [소스]
- 네이버의 "200에 오류 본문"을 그대로 두면 로그에 `Error while extracting response for type […]`만 남고 진짜 까닭(`error_description`)이 사라진다. 위 변환기를 쓰면 근본 원인에 네이버의 말이 나온다.
- 매개변수만 더할 때는 `setParametersCustomizer` 한 줄이면 된다.

### I-5. 막히는 곳과 고치는 법

| 보이는 것 | 까닭 | 고치는 법 |
|---|---|---|
| 카카오 화면의 `KOE006` | 콘솔에 등록한 주소와 다르다. `http`와 `https`, 끝의 `/`, 등록 이름까지 같아야 한다 | 콘솔의 `[REST API 키]`에 그대로 등록 |
| `401 … KOE101 … Not exist client_id [null]` | Basic으로 보냈다 | `client-authentication-method: client_secret_post`나 `issuer-uri` |
| `401 … KOE010 … Bad client credentials` | 시크릿이 빠졌거나 틀렸다 | 콘솔의 값을 넣는다. 켜져 있는지 본다 |
| 카카오 화면의 `KOE205` | 콘솔에서 켜지 않은 동의항목 | `scope`에서 빼거나 콘솔에서 켠다 |
| `Attribute value for 'sub' cannot be null` | 네이버 OIDC의 프로필 | I-3 |
| 사용자 이름이 `{email=…}` | `user-name-attribute: response` | I-3 |
| `Error while extracting response …` | 네이버가 200에 오류를 담아 보냈다 | I-4 |
| 네이버에서 나만 로그인된다 | 검수를 통과하지 않았다 | 테스터로 등록하거나 검수를 받는다 |
| `authorization_request_not_found` | 세션이 바뀌었다. `localhost`로 열고 `127.0.0.1`로 돌아온 경우도 그렇다 | 여는 주소와 콜백 주소를 같은 이름으로 |

앞의 셋과 `sub`, `response`, 200 오류는 가짜 공급자로 만들어 본 것이다. [실행] logs/17-social-login.txt

---

## J. Google, GitHub, Apple, Facebook (20장 5절)

### J-1. Spring이 미리 알고 있는 공급자

`CommonOAuth2Provider`(7.2.1 소스). 등록 이름을 `google`처럼 적으면 `client-id`와 `client-secret`만 있으면 된다. [소스] [문서] https://docs.spring.io/spring-boot/reference/security/oauth2.html

| 이름 | 기본 `scope` | 인증 방법 | 사용자 이름 속성 | 비고 |
|---|---|---|---|---|
| `google` | `openid profile email` | Basic | `sub` | OIDC |
| `github` | `read:user` | Basic | `id` | OAuth 2.0 |
| `facebook` | `public_profile email` | 본문 | `id` | 주소에 `v2.8`이 박혀 있다 |
| `x` | `users.read tweet.read` | 본문 | `username` | 7.0에서 더해졌다. **`username`은 사용자가 바꿀 수 있는 값**이라 회원의 열쇠로 쓰지 않는다 |
| `okta` | `openid profile email` | Basic | `sub` | 주소는 직접 적는다 |

- 콜백 주소의 기본값은 다섯 모두 `{baseUrl}/{action}/oauth2/code/{registrationId}`이고, 로그인일 때 `{action}`은 `login`이다.
- 카카오, 네이버, 애플은 없다. Apple은 `issuer-uri: https://appleid.apple.com`으로 등록할 수 있지만 J-4의 처리가 더 필요하다.

### J-2. Google

https://developers.google.com/identity/openid-connect/openid-connect , Discovery https://accounts.google.com/.well-known/openid-configuration

- 사용자는 `sub`로 구별한다. "you shouldn't use the email field in the ID token as a unique identifier for a user. Always use the sub field as it is unique to a Google Account even if the user changes their email address."
- **리프레시 토큰은 그냥 오지 않는다.** 인가 요청에 `access_type=offline`이 있어야 한다. Spring에서는 인가 요청을 만드는 빈을 손본다. `prompt=consent`는 이미 동의한 사용자에게도 다시 받으려고 붙였다. [실행] logs/19-tweaks.txt에서 `google`의 주소에만 두 매개변수가 붙었다

```kotlin
/** 구글은 access_type=offline이 있어야 리프레시 토큰을 준다. 빈으로 등록하면 oauth2Login이 가져다 쓴다. */
@Bean
fun authorizationRequestResolver(registrations: ClientRegistrationRepository) =
    DefaultOAuth2AuthorizationRequestResolver(registrations).apply {
        setAuthorizationRequestCustomizer { builder ->
            builder.attributes { attributes ->
                if (attributes[REGISTRATION_ID] == "google") {
                    builder.additionalParameters { it["access_type"] = "offline"; it["prompt"] = "consent" }
                }
            }
        }
    }
```

- 토큰 주소는 Discovery에 `https://oauth2.googleapis.com/token`이다. Spring에 든 옛 주소(`www.googleapis.com/oauth2/v4/token`)도 아직 답한다. 엉터리 값을 보내 두 곳 모두 오류 응답이 오는 것까지 확인했다. [실행]
- 콜백에 `iss`를 실어 준다(`authorization_response_iss_parameter_supported: true`). Spring은 보지 않는다(B-5).

### J-3. GitHub

https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps

- **OIDC 로그인이 아니다.** Discovery 문서(https://github.com/login/oauth/.well-known/openid-configuration)가 생겨서 헷갈리기 쉽지만 문서가 못 박는다: "GitHub does not currently implement OpenID Connect in its OAuth flows and does not issue ID tokens for users or apps." https://docs.github.com/en/apps/github-authentication-discovery-endpoints
- 사용자는 `id`(숫자)로 구별한다. `login`은 바꿀 수 있는 이름이다.
- **이메일은 `null`일 수 있다.** `/user`의 `email`은 사용자가 공개한 주소뿐이다. 공개하지 않은 주소가 필요하면 `user:email` 스코프를 받아 `/user/emails`를 부른다. https://docs.github.com/en/rest/users/users
- **2027-01-05부터 새로 등록하는 앱은 만료되는 토큰만 쓴다.** 액세스 토큰 8시간, 리프레시 토큰은 쓰지 않으면 6개월. 그 전의 앱도 `offline_access` 스코프로 미리 받아 볼 수 있다. 지금까지 "깃허브 토큰은 만료되지 않는다"고 쓴 글은 고쳐야 한다.
- PKCE(S256)를 강하게 권한다. Spring은 저절로 붙인다(B-6).
- 토큰 응답의 기본 형식은 폼(`access_token=…&scope=…`)이고 `Accept: application/json`을 보내면 JSON이다. Spring은 그렇게 보낸다.

### J-4. Apple

Discovery https://appleid.apple.com/.well-known/openid-configuration

- **`client_secret`이 정해진 글자가 아니라 우리가 서명해서 만드는 JWT다.** 알고리즘 ES256, 헤더의 `kid`는 키 번호, `iss`는 Team ID, `sub`는 `client_id`, `aud`는 `https://appleid.apple.com`. **유효 기간은 최대 15777000초(6개월)** 이라 그 안에 다시 만들어야 한다. https://developer.apple.com/documentation/accountorganizationaldatasharing/creating-a-client-secret
  - Spring에는 `client_secret` 자리에 넣을 JWT를 만들어 주는 기능이 없다(`private_key_jwt`는 `client_assertion`이라는 다른 자리로 보낸다). 요청 때마다 만들어 넣으려면 I-4의 `setParametersCustomizer`가 그 자리다. (실제 키가 없어 실행하지 않음)
- **이름이나 이메일을 요청하면 콜백이 POST로 온다.** `scope`를 보내면 `response_mode=form_post`여야 하기 때문이다. Spring의 CSRF 검사에 걸려 403이 된다(B-10). 콜백 주소를 CSRF 검사에서 빼야 하고, 다른 사이트에서 오는 POST에는 `SameSite=Lax` 쿠키가 실리지 않으므로 세션에 둔 인가 요청도 찾지 못한다. 세션 쿠키를 `SameSite=None; Secure`로 하거나 인가 요청을 다른 곳에 두어야 한다. [실행] 403까지. 그 뒤의 처리는 추론. https://developer.apple.com/documentation/signinwithapple/incorporating-sign-in-with-apple-into-other-platforms
- 콜백 주소는 도메인이 있는 HTTPS여야 하고 **`localhost`와 IP 주소는 안 된다.** 개발할 때는 터널이나 시험용 도메인이 필요하다.
- **이름은 처음 한 번만 온다.** 그 뒤로는 이메일만 온다. 처음 받았을 때 바로 저장하라고 문서가 말한다. 놓치면 사용자가 애플 설정에서 연결을 끊고 다시 해야 한다. https://developer.apple.com/documentation/signinwithapple/authenticating-users-with-sign-in-with-apple
- **이메일 숨기기**: `@private.icloud.com`, `@privaterelay.appleid.com`, `@icloud.com`으로 끝나는 대신 주소가 온다. 보내는 도메인을 애플에 등록하고 SPF를 갖춰야 메일이 전달된다. 주소 하나에 하루 100통까지다. 사용자가 전달을 끌 수도 있다. https://developer.apple.com/documentation/signinwithapple/communicating-using-the-private-email-relay-service
- UserInfo 주소가 없다. 필요한 값은 ID 토큰에서 읽는다. Spring은 UserInfo 주소가 없으면 그 단계를 건너뛴다. [소스]

### J-5. Facebook

- 지금 문서의 Graph API는 v27.0인데 Spring의 기본 주소는 **v2.8**이다. 없어진 판으로 부르면 페이스북이 쓸 수 있는 판으로 넘겨준다. 실제 응답의 헤더가 `facebook-api-version: v21.0`이었다. [실행] 2026-12-22. https://developers.facebook.com/docs/graph-api/guides/versioning
  - 언제까지 넘겨줄지 우리가 정할 수 없으므로 `provider.facebook`에 `authorization-uri`, `token-uri`, `user-info-uri`를 지금 판으로 적는 편이 안전하다.
- Discovery에 토큰 주소가 없고 `response_types_supported`도 `id_token`, `token id_token`뿐이다. `issuer-uri`로는 코드 흐름을 등록할 수 없다. [실행] Discovery 문서 확인

---

## K. 흔히 잘못 알려진 것

1. **"PKCE는 휴대폰 앱에서만 쓴다."** Spring Security 7부터는 시크릿이 있는 서버 앱에도 저절로 붙는다. 카카오와 네이버(OIDC 주소)의 Discovery에도 `S256`이 있다. (B-6, H-1)
2. **"서명과 발급자만 확인하면 API는 안전하다."** `audiences`를 적지 않은 API는 다른 앱에 나간 토큰은 물론 **ID 토큰까지** 받아들였다. (E-3)
3. **"Spring이 알아서 다 검증한다."** 자원 서버는 `aud`를 적어 줘야 보고, 웹 앱은 콜백의 `iss`도 콜백 주소의 공급자 이름도 견주지 않는다. `issuer-uri` 없이 주소를 하나씩 적으면 ID 토큰의 `iss`도 보지 않는다. (B-5, E-3)
4. **"`state`가 다르면 `invalid_state_parameter`가 난다."** `authorization_request_not_found`다. 오래된 탭, 탭 두 개, 끊긴 세션도 같은 코드다. (B-10)
5. **"네이버는 `user-name-attribute: response`로 두면 안의 `id`를 찾아 준다."** 이메일과 생일이 든 맵 전체가 사용자 이름이 된다. (I-3)
6. **"네이버는 OIDC를 지원하지 않는다."** 지원한다. 주소가 `/oauth2/`로 따로 있고, ID 토큰에는 이름과 이메일이 없다. (H-3)
7. **"카카오 client_secret은 선택이다."** 키를 만들면 켜진 채로 나온다. 켜져 있으면 없이는 토큰을 받지 못한다. (H-2)
8. **"카카오는 규격과 달라서 특별한 코드가 필요하다."** OAuth 2.0 규격은 인가 서버에 Basic 지원을 요구했으니 다른 것은 맞다. 그래도 `client_secret_post` 한 줄이면 되고, `issuer-uri`를 적으면 그 한 줄도 필요 없다. OAuth 2.1 초안은 거꾸로 본문 방식을 필수로 삼았다(facts-standards.md C-6). (I-1)
9. **"깃허브도 이제 OIDC다."** Discovery 문서만 있고 ID 토큰을 주지 않는다. (J-3)
10. **"깃허브 토큰은 만료되지 않는다."** 2027-01-05부터 새로 등록하는 앱은 8시간짜리만 받는다. (J-3)
11. **"이메일로 회원을 찾으면 된다."** 구글, 카카오, 네이버 문서가 모두 말린다. `(발급자, sub)`로 찾는다. (B-8)
12. **"`DefaultOAuth2UserService`를 이으면 구글 로그인도 처리된다."** 구글은 OIDC라 `OidcUserService` 쪽으로 간다. 만들어 둔 서비스가 아예 불리지 않는다. (G-2)
13. **"액세스 토큰은 세션에 들어 있다."** 기본값은 서버의 메모리다. 서버를 다시 띄우면 로그인은 남고 토큰만 사라진다. (C-1, C-3)
14. **"로그아웃하면 저장된 토큰도 지워진다."** 메모리와 DB에는 남는다. (C-2, D-3)
15. **"토큰 저장소를 DB로 바꾸면 서버가 여러 대여도 문제없다."** 한 사람이 브라우저 둘로 로그인하면 나중 것이 먼저 것을 덮고, 한쪽의 로그아웃이 다른 쪽을 끊는다. (C-2)
16. **"리프레시 토큰 교체를 켜면 더 안전할 뿐 잃는 것이 없다."** 동시에 온 다섯 요청이 같은 토큰으로 갱신하자 하나만 성공하고 넷이 실패했다. (C-5)
17. **"API가 받은 토큰을 그대로 다음 API에 넘기면 된다."** 다음 API가 `aud`를 제대로 보면 401이다. 보지 않는 API라면 그것이 더 큰 문제다. (E-9)
18. **"Token Exchange는 설정만 하면 된다."** Spring은 `…:jwt`로 보내고 Keycloak은 `…:access_token`만 받는다. 한 줄이 더 필요하고, 바꾼 토큰은 사용자별로 만료까지 다시 쓰인다. (E-9)
19. **"`jwt()` 테스트가 통과했으니 토큰 검증도 된 것이다."** 서명, 만료, 발급자, 대상을 모두 건너뛴다. (E-11)
20. **"DPoP은 따로 켜지 않아도 된다."** 6.5와 7.0 이야기다. 7.1부터는 `dPoP { }`를 적어야 한다. (E-10)
21. **"API를 띄우려면 인가 서버가 먼저 떠 있어야 한다."** API는 첫 토큰이 올 때 읽는다. 먼저 떠 있어야 하는 것은 `issuer-uri`를 쓰는 **웹 앱**이다. (B-1, E-2)
22. **"403의 `insufficient_scope`는 스코프를 더 받으면 풀린다."** 역할이 모자라거나 남의 밭일 때도 같은 말이 나온다. (E-6, E-7)
23. **"인트로스펙션을 쓰면 Spring이 `aud`도 봐 준다."** `active`만 본다. 실습에서 걸러진 것은 Keycloak이 대신 봐 주었기 때문이다. (E-8)
24. **"공개 키는 한 번 읽으면 끝이다."** API는 5분 동안 기억하고 모르는 `kid`가 오면 다시 읽는다. Spring Security 7의 웹 앱은 로그인할 때마다 읽는다. (B-4, E-2)
25. **"옛 starter 이름을 쓰면 Boot 4에서 깨진다."** 4.2.1까지는 새 이름과 같은 것을 가져온다. 다만 없어질 이름이다. (A-2)
26. **"Spring Authorization Server는 별도 프로젝트다."** 7.0부터 Spring Security에 들어 있다. (G-4)

---

## L. 미확인과 불일치

**미확인**
- 진짜 앱 키로만 알 수 있는 것
  - 카카오가 공백으로 나눈 `scope`를 받는지. 문서는 쉼표로 나누라고 하고 Spring은 공백으로 보낸다. 글에 싣기 전에 진짜 키로 확인하는 것이 좋다. 안 되면 인가 요청을 만드는 빈(J-2의 방법)에서 `scope`를 쉼표로 다시 쓴다.
  - 카카오가 `code_verifier`를 정말 견주는지. Discovery에는 `S256`이 있지만 인가 요청과 토큰 요청의 매개변수 표에는 PKCE가 없다.
  - 네이버의 예전 주소(`/oauth2.0/`)가 모르는 매개변수인 `code_challenge`를 무시하는지, Basic 인증을 받는지.
  - 네이버가 토큰 요청의 `state`를 정말 요구하는지. 예전 API 문서에는 필수로 적혀 있지만 Spring은 보내지 않는다.
  - 네이버 ID 토큰의 `sub`와 프로필의 `id`가 같은 값인지. 네이버의 공식 Spring 예제가 `id`를 `sub`로 옮겨 쓰고, Spring은 둘이 다르면 로그인을 거절하므로 같은 값으로 보인다. (추론)
  - 애플 로그인 전체, 페이스북과 X 로그인.
- 카카오의 "시크릿 기본 활성화"가 시작된 날. 문서에 날짜가 없다. 2025-12-03 콘솔 개편과 같은 때인지도 알 수 없다.
- 네이버 리프레시 토큰의 수명. 문서에 없다.
- 서버를 실제로 여러 대 띄운 실험. 앱을 다시 띄우는 것으로 대신했다(C-3).
- 로드밸런서 뒤에서 `{baseUrl}`이 만들어지는 모양, `FormPostRedirectStrategy`, `@ClientRegistrationId`, Spring Authorization Server, Keycloak의 `hostname-backchannel-dynamic`은 문서나 소스로만 확인했다.
- RFC 10092(도메인 사이의 신원 연결)를 지원하는 Spring 클래스가 있는지.

**불일치**
- 카카오 리프레시 토큰: 개념 문서(common)의 표는 "토큰 갱신 요청 시 새로운 리프레시 토큰을 발급하고 기존 리프레시 토큰은 폐기됨"이라 하고, REST API 문서는 "만료 시간이 1개월 미만인 경우에만" 새것을 준다고 한다. 더 자세한 REST API 문서를 따른다.
- 카카오 `expires_in`: 표는 REST API 6시간(21600초)인데 응답 예제는 43199(12시간)와 7199다. 글에는 표의 값을 쓰고, 코드는 응답의 `expires_in`을 따른다.
- 네이버 `expires_in`: 표는 `integer`, 예제는 글자 `"3600"`이다.
- 네이버 `state`: OAuth 2.0은 필수, OIDC는 선택이라고 적혀 있다. Spring은 늘 보낸다.
- 깃허브 Discovery의 `scopes_supported`에 `openid`가 있지만 문서는 ID 토큰을 주지 않는다고 한다. 문서를 따른다.
- 구글 토큰 주소: Spring의 소스와 구글의 Discovery가 다르다. 둘 다 답한다.
- Spring Security 문서의 `OidcBackChannelLogoutHandler()` 예제는 7.2.1에서 컴파일되지 않는다. 같은 문서의 뒤쪽 예제는 인자를 넘긴다.
- Spring Security 7의 새 소식에는 클라이언트 쪽 PKCE 기본값, DPoP을 직접 켜야 하는 것(7.1), ID 토큰 디코더를 기억하지 않게 된 것이 적혀 있지 않다. 소스를 견주고 실행해서 확인했다.

**글을 올리기 전에 다시 볼 것**
- Spring Boot와 Spring Security의 최신 판(A-1), 2027-01-05의 깃허브 변경, 카카오 콘솔의 메뉴 이름.
