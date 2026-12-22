# 옛 11~20장 재검토 보고

2026-12-22에 `docs/_study/oauth/`의 11~20장과 README를 끝까지 읽고, 규격 원문과 실습 서버로 확인한 결과다. 글은 고치지 않았다. 줄 번호는 커밋 fbc133f16의 파일을 따른다.

## 읽는 법

- 옛 장마다 일곱 항목(틀린 것, 낡은 것, 근거가 없는 것, 막힐 자리, 겹치거나 어긋나는 것, 빠진 것, 살릴 것)으로 적었다. 맡은 새 장의 바탕이 된 옛 장만 읽어도 된다.
- "실습 6"은 실습 Keycloak 26.8.4에서 직접 돌려 본 결과다. 무엇을 하고 무엇을 받았는지는 뒤의 "실습으로 확인한 것"에 같은 번호로 있다.
- 규격의 상태와 날짜는 `facts-standards.md`와 맞춰 보았고 어긋난 것은 없었다. 여기에는 옛 글을 고치는 데 필요한 것만 적는다.
- Spring의 근거는 [Spring Security 7.2.1의 소스](https://github.com/spring-projects/spring-security/tree/7.2.1)다. 코드를 돌려 보는 일은 다른 담당의 몫이라 하지 않았다.
- 확인하지 못한 것은 3번 항목 끝에 "확인 필요"로 나눠 적었다.
- mermaid 그림은 눈으로 따라가며 보았고 문법 검사는 하지 않았다.
- "새 19장"처럼 적은 번호는 지금의 지침(`guide.md`, 29장)을 따른다. `toc.md` 초안(27장)과는 9장부터 다르다. "15장 L207"처럼 줄 번호가 붙은 것은 모두 옛 장이다.

| 옛 장 | 새 장 | 가장 먼저 볼 것 |
|---|---|---|
| 11 Discovery, JWKS, UserInfo | 14 | ID 토큰을 "서명 검증만으로 OK"라고 한다 |
| 12 PKCE | 7 | PKCE가 CSRF를 막지 못한다는 설명이 규격과 반대다 |
| 13 토큰 전략 | 16 | DPoP 검증에서 `ath`가 빠졌고, 교체와 DPoP를 겹치라고 한다 |
| 14 저장과 BFF | 17 | 브라우저 앱 권고를 잘못 옮겼고, 백엔드 없는 SPA에 HttpOnly 쿠키를 권한다 |
| 15 공격 | 15 | 네 공격 가운데 셋의 이름이나 방향이 틀렸다 |
| 16 Spring | 19, 21 | 회원을 잇는 예제가 계정 탈취로 이어진다 |
| 17 Keycloak | 22 | DCR, Spring 연동, 컨테이너 주소 예제가 돌지 않는다 |
| 18 SSO | 23, 24 | 휴대폰 앱에 백채널 로그아웃이 "필수"라고 한다 |
| 19 관찰성 | 25 | `jti` 하나로 발급부터 갱신까지 묶는다 |
| 20 미래 | 26, 27, 28 | RAR이 있는데 "표준 장치가 없다"고 한다 |

바탕이 된 옛 장이 없는 새 장은 아래를 본다.

- 새 18장(휴대폰 앱): 12장 L30~51(같은 스킴을 등록한 앱)과 `myapp://` 항목, 13장 L145(키를 두는 곳), 18장 L88(Safari와 로그인을 나누는 브라우저)과 L316(백채널이 닿지 않음), 실습 9(루프백 주소)와 12(공개 클라이언트의 DPoP).
- 새 20장(API 지키기): 13장 L195~203(DPoP 검증)과 6번 항목(Bearer로 낮춰 쓰기), 14장 L228(토큰을 넘기는 방법), 17장 L123(토큰 교환 기능), 실습 2(`aud`).
- 새 28장(AI 에이전트): 20장 2번 항목의 MCP, 17장 3번 항목의 DCR, 실습 16과 21(CIMD는 실험 단계).
- 새 29장(종합): 15장 L247~284의 점검표, 20장 L357~374의 마지막 원칙.

## 여러 장에 걸친 문제

**낡은 규격이 여러 장에 되풀이된다.**

| 옛 글 | 지금 | 나오는 곳 |
|---|---|---|
| 브라우저 앱 권고는 "2024년 발표된 초안" | [RFC 10017](https://www.rfc-editor.org/info/rfc10017)(2026-08, BCP 212). 첫 개인 초안은 2018-11, 작업 그룹 초안은 2019-01이라 "2024년"도 틀렸다 | 14장 L3, L16, L264~266, L297 / 15장 L298 |
| RFC 9700은 "2024년 발간", "모든 흐름에 필수" | 2025-01에 나왔다. 공개 클라이언트는 MUST, 기밀 클라이언트는 RECOMMENDED | 12장 L253, L298 / 15장 L239 |
| OAuth 2.1은 "최종 단계" | 초안 18판(2026-12-11), 작업 그룹 문서 | 12장 L233 |
| 모던 브라우저의 `SameSite` 기본값은 Lax이고, CHIPS는 크롬의 차단 정책이다 | 기본값이 Lax인 것은 Chrome과 Edge뿐이다. 서드파티 쿠키는 Safari가 막고, Firefox가 사이트마다 저장소를 나누고, Chrome은 계속 허용한다. CHIPS는 쿠키의 속성이다 | 14장 L136, L143 / 18장 L90 |

**같은 값이 장마다 다르다.**

- 액세스 토큰의 수명: 8장 L27 5~60분, 13장 L31과 L295 5~15분, 14장 L249 5~10분, L276 5~15분, 19장 L101 40분.
- 인가 코드의 수명: 15장 L268 30~60초, 19장 L64 10분. 새 6장은 규격의 권고 10분과 Keycloak의 60초를 함께 적었으니 그쪽에 맞춘다.
- 토큰을 두는 곳: 2장 L106과 L217, 14장 L241, L250, L272, 15장 L259가 모두 HttpOnly 쿠키를 권하는데, 그 쿠키를 만들어 줄 서버가 있어야 한다는 조건이 어디에도 없다. 백엔드 없는 SPA에서는 불가능하다(14장 항목).
- 리프레시 토큰 교체(RTR): 8장, 13장, 19장에 세 번 나온다. 저장 표의 모양이 다르고, 폐기 범위도 13장은 그 family만, 19장은 같은 사용자와 앱의 전부다.

**출처가 없다.** 11~20장에 바깥 링크가 하나도 없다. 줄표는 13장만 0개이고 나머지 장에 1~7개, README에 24개 있다.

---

## 11장. Discovery, JWKS, UserInfo (새 14장)

### 1. 틀린 것

- **L274** 글: "지금 누가 로그인했는가"는 "ID Token (서명 검증만으로 OK)". 맞는 내용: 서명은 그 발급자가 만든 토큰이라는 것만 보증한다. 다른 앱에 발급된 토큰은 `aud`로, 지난 토큰은 `exp`로, 남의 로그인에서 나온 토큰은 `nonce`로 걸러야 한다. 같은 장 L285, 10장의 검증 순서와도 어긋난다. 근거: [OIDC Core 3.1.3.7](https://openid.net/specs/openid-connect-core-1_0.html#IDTokenValidation).
- **L71** 글: "OIDC OP는 대개 두 경로 모두 제공한다." 맞는 내용: 불러 보니 Google과 GitLab은 둘 다 답했지만 Microsoft, 카카오, 네이버, LINE은 `oauth-authorization-server`에 404, Apple은 302를 주었다(실습 3). 주소를 만드는 규칙도 다르다. OIDC는 issuer 뒤에 붙이고, RFC 8414는 issuer에 경로가 있으면 호스트와 경로 사이에 끼운다. 근거: [OIDC Discovery 4](https://openid.net/specs/openid-connect-discovery-1_0.html#ProviderConfig), [RFC 8414 3.1절](https://www.rfc-editor.org/rfc/rfc8414.html#section-3.1).
- **L26** 글: `GET https://{issuer}/.well-known/openid-configuration`. 맞는 내용: issuer가 이미 `https://`로 시작하는 주소라 `{issuer}/.well-known/openid-configuration`이다. 근거: 위와 같다.
- **L196, L200** 글: ID 토큰은 "로그인 완료 시점에 한 번" 오고, 다시 받으려면 "로그인 세션 필요". 맞는 내용: 갱신 응답에도 ID 토큰이 올 수 있다. Keycloak은 갱신할 때마다 새 ID 토큰을 준다. `auth_time`은 그대로이고 `nonce`는 없다(실습 2). 근거: [OIDC Core 12.2](https://openid.net/specs/openid-connect-core-1_0.html#RefreshTokenResponse).
- **L197** 글: ID 토큰은 "작게 유지 (HTTP 헤더에 실림)". 맞는 내용: ID 토큰은 토큰 응답의 JSON 본문으로 온다. API 요청의 헤더에 싣는 것은 액세스 토큰이다. 이 괄호는 "ID 토큰을 API에 보낸다"는 오해를 만든다. 근거: [OIDC Core 3.1.3.3](https://openid.net/specs/openid-connect-core-1_0.html#TokenResponse).
- **L278** 글: 액세스 토큰이 5분으로 짧으면 ID 토큰을 쓴다, "짧은 AT 수명에 독립". 맞는 내용: ID 토큰에도 `exp`가 있고 Keycloak의 기본값은 둘 다 300초다(실습 2). 독립인 것은 앱의 세션이다. 로그인할 때 ID 토큰을 한 번 검증하고 세션을 만들면, 그 뒤 ID 토큰이 만료되어도 세션과 관계가 없다.
- **L298** 글: "UserInfo 응답을 서명 없이 신뢰"하는 것이 안티패턴이다. 맞는 내용: 규격의 기본이 서명 없는 JSON이고 TLS가 지킨다. 같은 장 L189와 L198도 그렇게 말한다. 진짜 안티패턴은 응답의 `sub`를 ID 토큰의 `sub`와 견주지 않는 것이다. 근거: [OIDC Core 5.3.2](https://openid.net/specs/openid-connect-core-1_0.html#UserInfoResponse).
- **L147** 글: 모르는 `kid`를 거절하는 것은 "키 혼동 공격 방지". 맞는 내용: 검증할 키가 없으니 거절하는 것이다. 키(알고리즘) 혼동은 공개 키를 HMAC 비밀로 쓰게 만드는 다른 공격이고 새 12장이 다룬다. 근거: [RFC 8725 2.1절](https://www.rfc-editor.org/rfc/rfc8725.html#section-2.1).
- **L230~241 그림** 글: `openid`에서 `sub, iss, aud`가 나온다. 맞는 내용: 스코프 `openid`가 주는 클레임은 `sub`이고, `iss`, `aud`, `exp`, `iat`는 스코프와 상관없이 ID 토큰의 필수 클레임이다. 바로 위 L216의 표와도 다르다. 아래쪽 "매핑" 상자가 흐름과 선으로 이어지지 않아 그림이 둘로 갈라진다. 근거: [OIDC Core 2](https://openid.net/specs/openid-connect-core-1_0.html#IDToken), [5.4](https://openid.net/specs/openid-connect-core-1_0.html#ScopeClaims).
- **L29~52** 글: 제목이 "실제 응답 예시". 맞는 내용: `example.com`으로 지어낸 값이다. 필드의 출처도 섞여 있다. `revocation_endpoint`, `introspection_endpoint`, `code_challenge_methods_supported`는 RFC 8414가, `end_session_endpoint`는 RP-Initiated Logout이 정했다. 새 글은 실습 서버의 응답을 쓰면 된다. 필드가 56개이니 골라서 보인다(실습 3). 근거: [RFC 8414 2절](https://www.rfc-editor.org/rfc/rfc8414.html#section-2), [RP-Initiated Logout 2.1](https://openid.net/specs/openid-connect-rpinitiated-1_0.html#OPMetadata).
- **L257~262** 글: `claims` JSON을 주소에 그대로 적었다. 맞는 내용: URL 인코딩해야 한다. 또 Keycloak은 `claims_parameter_supported: true`라고 알리면서도 이 예시처럼 이메일을 달라는 요청은 따르지 않았다(실습 4). 싣는다면 이 결과도 함께 적는다.
- **L302~304** 글: 공급자별 Discovery와 JWKS 응답의 차이, Keycloak의 UserInfo 사용 예가 링크한 글에 있다. 맞는 내용: 그 글에는 없다(직접 읽음).

### 2. 낡은 것

- 규격은 그대로다. 새로 넣을 것은 지금 서버가 실제로 내주는 필드다. Keycloak 26.8.4의 응답에는 `authorization_response_iss_parameter_supported`(새 15장의 `iss`), `dpop_signing_alg_values_supported`(새 16장), `pushed_authorization_request_endpoint`(새 27장)가 있다.
- `code_challenge_methods_supported`는 L49의 `["S256"]`이 아니라 `["plain","S256"]`이었다. Google도 같다(실습 3).

### 3. 근거가 없거나 지나치게 단정한 것

- L134 키 교체 주기 "보통 수 주~수 개월": 출처가 없다. Keycloak은 스스로 바꾸지 않고, [문서](https://www.keycloak.org/docs/latest/server_admin/#rotating-keys)는 3~6개월마다 새 키를 만들고 1~2개월 뒤 옛 키를 지우라고 권한다(실습 5).
- L148 캐시 시간 "보통 5분~1시간": 출처가 없고 실제와 다르다. Google의 JWKS는 `Cache-Control: max-age=22146`(약 6시간), Keycloak은 `no-cache`였다. "서버가 준 캐시 헤더를 따른다"를 먼저 말한다. L155의 10분은 jwks-rsa의 기본값과 같다.
- L250 "NullPointer를 내는 경우가 흔하다", L264 "훨씬 흔하다": 출처가 없다.

### 4. 처음 배우는 사람이 막힐 자리

- **L21~23** OP가 5장의 인가 서버와 어떤 관계인지 없다. "OIDC를 지원하는 인가 서버를 OP라고 부른다" 한 문장이 필요하다.
- **L31~51** 필드 열일곱 개가 한꺼번에 나온다. 로그인에 실제로 쓰는 다섯(`issuer`, `authorization_endpoint`, `token_endpoint`, `jwks_uri`, `userinfo_endpoint`)을 먼저 보이고 나머지는 표로 미룬다.
- **L40, L44, L47** 인트로스펙션, `pairwise`, `private_key_jwt`의 뜻이 없다.
- **L110** modulus와 exponent. "공개 키를 이루는 두 숫자를 Base64URL로 적은 것"이면 충분하다.
- **L136~141 키 교체 순서** 왜 2단계에서 기다리는지가 없다. 기다리지 않고 새 키로 서명하면, 목록을 캐시해 둔 앱은 새 `kid`를 모르니 그 사이의 로그인이 실패한다. 시간표 그림(새 키 게시, 캐시가 다 바뀜, 서명 전환, 옛 토큰 만료, 옛 키 삭제)이 필요하다.
- **L188 "토큰 치환 공격"** 이름만 있다. 공격자가 자기 로그인에 남의 액세스 토큰을 끼우면 UserInfo에서 남의 정보가 나온다는 과정을 풀어야 `sub`를 견주는 까닭이 이해된다.
- **L206** Hybrid Flow가 설명 없이 나온다. 이 스터디가 쓰지 않는 흐름이니 뺀다.
- **L287** "iss+sub 바인딩"은 "둘을 세션에 함께 저장한다"로 푼다.
- **장 전체** issuer 주소 하나에서 시작해 설정을 읽고, 키를 읽고, 로그인을 시작하기까지의 한 과정이 이야기로 먼저 나와야 한다. 지금은 문서, 키, UserInfo가 조각으로 놓여 있다.

### 5. 다른 장과 겹치거나 어긋나는 것

- Discovery JSON과 UserInfo는 옛 9장, `kid`는 옛 10장에 이미 나온다. 새 11장은 이름만 부르고 자세한 것은 14장이 갖게 한다.
- L205와 L275는 UserInfo를 주기적으로 다시 부르라고 하고, L297과 L311은 "세션 시작 시 한 번만" 부르라고 한다. 다시 부르는 때를 하나로 정한다.
- Keycloak 스터디 14장 L109는 "Kakao는 표준 JWKS 미제공"이라고 적었다. 카카오는 키 두 개가 든 JWKS를 내준다(실습 3). 그쪽을 고쳐야 한다.

### 6. 빠진 것

- 받은 문서의 `issuer`가 요청에 쓴 주소와 글자 그대로 같은지 확인하는 단계. 다르면 쓰면 안 된다(MUST). 새 22장의 컨테이너 주소 문제도 여기서 생긴다(실습 19). 근거: [OIDC Discovery 4.3](https://openid.net/specs/openid-connect-discovery-1_0.html#ProviderConfigurationValidation), [RFC 8414 3.3절](https://www.rfc-editor.org/rfc/rfc8414.html#section-3.3).
- JWKS에 암호화용 키(`use: enc`)가 섞여 있는 것. Keycloak의 실제 응답이 그렇다(실습 3). `kid`와 `use`를 함께 본다.
- 모르는 `kid`를 볼 때마다 목록을 다시 읽으면, 공격자가 아무 `kid`나 넣은 토큰을 쏟아부어 인가 서버를 두드리게 할 수 있다. L156~157의 `rateLimit`이 이 때문이라는 설명이 없다.
- 앱마다 `sub`가 다른 공급자가 있다(`subject_types_supported: ["pairwise"]`). 카카오, 네이버, Apple, LINE이 그렇다(실습 3). 앱을 새로 등록하면 같은 사람의 `sub`가 바뀔 수 있어 회원 표 설계(새 19장, 21장)와 이어진다.
- 코드 흐름에서 `profile`, `email`, `address`, `phone`의 클레임은 UserInfo로 준다는 규격의 규칙. L250은 공급자의 차이로만 적었다. 근거: [OIDC Core 5.4](https://openid.net/specs/openid-connect-core-1_0.html#ScopeClaims).
- `openid` 없이 받은 토큰으로 UserInfo를 부르면 403과 `insufficient_scope`가 온다(실습 1). L300의 "제한된 응답"보다 실제 응답을 보인다.

### 7. 살릴 것

- L21 공급자마다 코드를 따로 두던 시절의 이야기.
- L138~141 키 교체 네 단계. 순서는 맞다.
- L146~147 `kid`를 못 찾으면 한 번 다시 읽고, 그래도 없으면 거절한다는 규칙.
- L150~159 jwks-rsa 예제. 값은 맞다.
- L188 `sub` 일치 규칙, L299 이메일을 식별자로 쓰지 말라는 규칙.
- L214~220 스코프와 클레임 표. 규격과 맞는다.
- L250 Google을 전제로 짠 코드가 다른 공급자에서 깨진다는 이야기(빈도 표현은 뺀다).
- L272~279 고르는 표의 틀(L274, L278만 고친다).

---

## 12장. PKCE (새 7장)

### 1. 틀린 것

- **L274~277, L289~291, L297** 글: `state`는 CSRF를, PKCE는 코드 가로채기를 막고 둘은 직교한다. "PKCE는 … CSRF(로그인 강제)는 막지 못한다." 맞는 내용: 막는다. 공격자가 받은 코드는 공격자의 challenge에 묶여 있고 피해자의 세션에는 피해자의 verifier가 있으니 교환이 실패한다. 실습에서도 400 `invalid_grant`였다(실습 6). RFC 9700은 인가 서버가 PKCE를 지원하는 것을 확인했다면 PKCE의 CSRF 방어에 기대도 된다고 적고, 응답을 엿보는 공격자 앞에서는 `state`보다 튼튼하다고까지 말한다. 같은 장 L248의 제목과 15장 L207~227이 이미 이 방어를 설명하고 있어 앞뒤가 어긋난다.
  - `state`를 계속 쓰는 까닭은 따로 있다. 서버가 PKCE를 지원하지 않거나 조용히 무시할 수 있고, 로그인 뒤 돌아갈 화면 같은 앱의 상태를 실어야 하고, 토큰 요청을 보내기 전에 거를 수 있다.
  - 근거: [RFC 9700 2.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.1), [4.7.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.7.1), [RFC 10017 6.3.2.2절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.3.2.2), [OAuth 2.1 초안 2.3.3절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-2.3.3).
- **L94** 글: verifier는 "요청 시작 시점에만 클라이언트 메모리에 존재"하고 "외부로 절대 나가지 않는다". 맞는 내용: 토큰 요청에서 인가 서버로 보낸다(같은 장 L72, L87, L192). 콜백이 올 때까지 보관도 해야 한다. 안전한 까닭은 브라우저의 주소에 실리지 않고, TLS로 보호되는 토큰 요청에서 한 번만 나가기 때문이다. 근거: [RFC 7636 4.5절](https://www.rfc-editor.org/rfc/rfc7636.html#section-4.5).
- **L253~258, L298** RFC 9700의 "주요 권고 조항"이 대부분 그 문서의 말이 아니다.

  | 글 | 맞는 내용 |
  |---|---|
  | 2024년 발간(L253) | 2025-01 |
  | 기밀 클라이언트를 포함한 모든 흐름에 필수(L298) | 공개 클라이언트는 MUST, 기밀 클라이언트는 RECOMMENDED(조건을 지키면 OIDC `nonce`로 대신할 수 있다), 인가 서버의 지원은 MUST. L258과도 어긋난다. [2.1.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.1.1) |
  | `plain` 금지(L255) | 9700은 verifier를 드러내지 않는 방법을 쓰라고 권한다(SHOULD). `plain`을 없앤 것은 [OAuth 2.1 초안 7.5.2절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-7.5.2)이다 |
  | verifier는 최소 32바이트(L256) | [RFC 7636 4.1절](https://www.rfc-editor.org/rfc/rfc7636.html#section-4.1)과 7.1절의 권고다 |
  | PKCE 없는 공개 클라이언트의 요청은 거절(L257) | [RFC 10017 6.3.2.1절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.3.2.1)(브라우저 앱)과 [OAuth 2.1 초안 4.1.2.1절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-4.1.2.1)의 규칙이다 |

- **L26** 글: 공개 클라이언트가 문제인 까닭은 코드가 브라우저나 앱을 지나는 길에서 탈취될 수 있기 때문이다. 맞는 내용: 코드가 브라우저를 지나는 것은 기밀 클라이언트도 같다. 차이는 훔친 코드를 토큰으로 바꿀 때 자신을 증명할 것이 없다는 데 있다. L61에 가서야 나오는 이 내용이 먼저 와야 한다.
- **L116** 글: "Web Crypto API 사용 (브라우저/Node 18+)". 맞는 내용: Node 18.20.8에서는 `ReferenceError: crypto is not defined`로 멈춘다. Node 20과 26에서는 규격 부록의 값과 같은 결과가 나온다(실습 11).
- **L281** 글: SPA는 "SessionStorage 또는 메모리(가장 안전)". 맞는 내용: 인가 서버로 화면이 통째로 넘어가면 메모리의 값은 사라진다. 팝업으로 로그인하는 경우가 아니면 메모리만으로는 흐름을 끝낼 수 없다. sessionStorage도 같은 출처의 스크립트가 읽으므로 XSS 앞에서는 localStorage와 다르지 않다. 근거: [RFC 10017 8.5절](https://www.rfc-editor.org/rfc/rfc10017.html#section-8.5).
- **L287, L296** 글: "`plain`은 보안 이득이 없다", 일부 구형 서버가 `plain`을 "기본으로 쓸 수 있다". 맞는 내용: 응답만 엿보는 공격자(같은 스킴을 등록한 앱)는 `plain`으로도 막힌다. 요청까지 보는 공격자를 못 막을 뿐이다. 기본값이 `plain`인 것은 구형이라서가 아니라 규격이 그렇게 정해서다. S256으로 만든 값을 보내면서 `code_challenge_method`를 빠뜨리면 서버가 `plain`으로 견주어 교환이 실패한다. 쓰지 말라는 결론은 맞다. 근거: [RFC 7636 1절](https://www.rfc-editor.org/rfc/rfc7636.html#section-1)의 전제 4a, [4.3절](https://www.rfc-editor.org/rfc/rfc7636.html#section-4.3), 실습 7.
- **L30, L46, L171, L190, L221** 글: `myapp://callback`. 맞는 내용: RFC 8252는 바로 이 `myapp`을 예로 들며 요건에 맞지 않는다고 적는다. 자기 도메인을 뒤집은 이름(`com.example.app:/oauth2redirect`)을 쓰고 슬래시는 하나다. OAuth 2.1 초안은 마침표가 없는 스킴을 거절하라고 권한다. 실습 환경의 `saessak://callback`도 같은 모양이라, 새 글에서 그대로 보인다면 한 문장으로 밝힌다. 근거: [RFC 8252 7.1절](https://www.rfc-editor.org/rfc/rfc8252.html#section-7.1), [OAuth 2.1 초안 2.3.1절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-2.3.1).
- **L171과 L190** 같은 `redirect_uri`를 한쪽은 그대로, 한쪽은 인코딩해 적었다.
- **L242** 글: OAuth 2.1은 `redirect_uri` "정확 일치 의무". 빠진 것: 휴대폰과 데스크톱 앱이 쓰는 루프백 주소(`http://127.0.0.1:{포트}`)는 포트만 달라도 된다(실습 9). 근거: [RFC 9700 2.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.1).
- **L239** 글: OAuth 2.0에서 PKCE는 "Public Client 권장". 맞는 내용: 휴대폰과 데스크톱의 공개 클라이언트에는 2017년 RFC 8252부터 의무였다. 근거: [RFC 8252 6절](https://www.rfc-editor.org/rfc/rfc8252.html#section-6).

### 2. 낡은 것

- L233 "2026년 현재 최종 단계": 18판(2026-12-11)이고 작업 그룹 문서다. 작업 그룹의 마지막 의견 수렴 기록도 아직 찾을 수 없다(`facts-standards.md` L절).
- L237~243 표: 18판에서 더해진 것을 넣는다. `plain`이 없어졌고, 토큰 요청에서 `redirect_uri`가 빠졌고, 시크릿을 본문으로 받는 것이 서버의 필수가 되었고, 인가 응답의 `iss`가 필수가 되었고, 브라우저 앱의 리프레시 토큰에 수명 제한이 생겼다. 근거: [OAuth 2.1 초안 10절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-10).

### 3. 근거가 없거나 지나치게 단정한 것

- L57 브라우저 확장과 프록시가 인가 응답을 엿본다는 것을 PKCE가 막을 위협으로 들었다. 페이지를 읽을 수 있는 확장이나 TLS를 풀어 보는 프록시는 verifier와 토큰도 본다(추론). PKCE의 까닭으로는 같은 스킴을 등록한 앱과 기록에 남은 주소면 충분하다.

### 4. 처음 배우는 사람이 막힐 자리

- **L30** Custom URL Scheme과 App Link, Universal Link가 무엇이 다른지 없다. 앞의 것은 아무 앱이나 같은 이름을 등록할 수 있고, 뒤의 둘은 도메인 주인이 사이트에 올린 파일로 "이 앱이 우리 앱"임을 확인한다. 이 차이가 곧 대책이다.
- **L35~51 그림** 합법 앱이 여는 "Browser"가 무엇인지 없다. 앱 속 웹뷰가 아니라 시스템 브라우저(iOS의 `ASWebAuthenticationSession`, Android의 Custom Tabs)여야 하는 까닭도 이 자리의 이야기다. 근거: [RFC 8252 8.12절](https://www.rfc-editor.org/rfc/rfc8252.html#section-8.12).
- **L94, L178** "클라이언트 메모리", "세션 메모리"가 누구의 메모리인지 모른다. 서버 웹 앱은 서버의 세션, SPA는 브라우저의 sessionStorage, 휴대폰 앱은 앱의 메모리로 나눠 말한다.
- **L109, L117~120** Base64URL이 보통 Base64와 다른 점(`+`와 `/` 대신 `-`와 `_`, 끝의 `=` 없음)과 까닭(주소에 실으려고)이 없다.
- **L248** Code Injection의 뜻은 15장에 가서야 나온다. 새 7장 5절에서 훔친 코드를 공격자가 자기 세션에 끼우는 이야기로 먼저 푼다.
- **L291** "직교한다"는 뜻을 짐작해야 하는 말이다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 옛 6, 7, 15장에 PKCE 설명이 되풀이된다. 새 글은 7장이 만드는 법과 흐름을, 15장이 코드 주입을 갖는다.
- L274~297과 15장 L207~227의 결론이 서로 반대다.
- Keycloak 스터디 4장 L76은 "Keycloak은 S256으로 강제하는 것이 기본"이라고 적었다. 실습에서 강제하지 않은 `farm-web`은 PKCE 없이도 토큰을 받았다(실습 6). 클라이언트마다 켜야 한다.

### 6. 빠진 것

- 다운그레이드: 인가 요청에 challenge가 없었는데 토큰 요청에 verifier가 오면 서버가 거절해야 하는 까닭. Keycloak은 400으로 거절했다(실습 6). 근거: [RFC 9700 4.8절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.8).
- 틀린 verifier로 한 번 시도하면 그 코드는 끝난다는 것(실습 6).
- 공격자가 인가 요청 자체를 만들면 PKCE가 소용없다는 한계(실습 8). `redirect_uri` 비교가 함께 필요한 까닭이다.
- `nonce`와의 관계. 지침의 공유 결정 6대로 새 7장은 `state`와 PKCE만 견주고, 셋을 견주는 표는 새 13장이 갖는다.
- 서버 웹 앱이 verifier를 어디에 두는지, 인가 서버에서 PKCE를 강제하는 설정(Keycloak은 클라이언트의 `Require PKCE`).

### 7. 살릴 것

- L32~33과 L35~51 같은 스킴을 등록한 앱이 코드를 가로채는 이야기와 그림, L211~227 PKCE를 넣은 뒤의 그림.
- L61 "디컴파일·개발자 도구로 노출되는 시크릿은 시크릿이 아니다".
- L157~158 규격 부록의 값. 맞다(실습 11).
- L115~152 JavaScript와 Python 코드. Node 버전만 고치면 된다.
- L197~207 서버의 검증 순서.
- L283 탭이 여럿일 때 `state`를 열쇠로 나눠 저장하는 방법.
- L67 "픽시"라는 발음.

---

## 13장. 토큰 전략 (새 16장)

### 1. 틀린 것

- **L195~203 자원 서버의 DPoP 검증** 글: 일곱 단계. 맞는 내용: 증명의 `ath`가 받은 액세스 토큰의 해시와 같은지 보는 단계가 없다. 규격은 반드시 보라고 한다. DPoP 헤더가 하나뿐인지, `typ`이 `dpop+jwt`인지, 알고리즘이 비대칭 서명인지, `jwk`에 개인 키가 들어 있지 않은지, 서버가 준 `nonce`가 맞는지도 빠졌다. 실습에서 `ath`를 뺀 증명은 401이었다(실습 12). 근거: [RFC 9449 4.3절](https://www.rfc-editor.org/rfc/rfc9449.html#section-4.3).
- **L161~186 증명과 요청 예시** 글: 증명은 `htm: POST`, `htu: https://rs/resource`인데 바로 아래 요청은 `GET`이고 호스트가 `rs.example.com`이다. 맞는 내용: 이대로 보내면 거절된다(실습 12에서 `htm`이 다른 경우와 `htu`가 다른 경우 모두 401). L174의 "AT 요청 시"도 반대다. `ath`는 액세스 토큰을 API에 낼 때 넣고, 토큰을 받으러 갈 때는 없다. 근거: [RFC 9449 4.2절](https://www.rfc-editor.org/rfc/rfc9449.html#section-4.2).
- **L158** 글: `cnf.jkt = SHA256(jwk)`. 맞는 내용: 키의 필수 항목만 정해진 순서로 놓은 JSON의 SHA-256이다(JWK 지문). 그냥 해시하면 공백이나 항목 순서만 달라도 값이 바뀐다. 응답의 `token_type`이 `DPoP`로 온다는 것도 빠졌다. 근거: [RFC 7638 3절](https://www.rfc-editor.org/rfc/rfc7638.html#section-3), [RFC 9449 5절](https://www.rfc-editor.org/rfc/rfc9449.html#section-5).
- **L274, L281~282, L296, L306** 글: 기밀 클라이언트도 교체, "RTR + DPoP … 가장 강력한 조합", "RT는 Rotation을 기본값으로". 맞는 내용: 공개 클라이언트의 리프레시 토큰은 발신자에 묶거나 교체하거나, 둘 가운데 하나를 한다. DPoP를 쓰면 공개 클라이언트의 리프레시 토큰이 그 키에 묶인다(실습 12). 기밀 클라이언트의 리프레시 토큰은 이미 클라이언트 인증에 묶여 있어 교체를 요구하지 않는다. FAPI 2.0은 특별한 때가 아니면 교체를 쓰지 말라고 한다. 이미 묶여 있어 얻는 것이 없고, 응답을 잃어버리면 사용자가 다시 로그인해야 하기 때문이다. 근거: [RFC 9700 4.14.2절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14.2), [RFC 9449 5절](https://www.rfc-editor.org/rfc/rfc9449.html#section-5), [FAPI 2.0 보안 프로필 5.3.2.1절](https://openid.net/specs/fapi-security-profile-2_0-final.html).
- **L145** 글: 앱이 켜질 때 키를 만들고 개인 키는 디스크에 쓰지 않는다. SPA는 브라우저 메모리에 둔다. 맞는 내용: 그러면 앱을 다시 켜거나 새로 고칠 때 키가 사라지고, 키에 묶인 리프레시 토큰도 못 쓴다. 휴대폰은 운영 체제의 키 저장소에, 브라우저는 밖으로 꺼낼 수 없게 만든 키를 IndexedDB에 둔다. 같은 장 L291의 "OS Keystore"와도 어긋난다. 근거: [RFC 10017 6.3.4.2.2절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.3.4.2.2).
- **L212** 글: `jti`를 저장해 재사용을 막아야 한다. 맞는 내용: 규격의 말은 저장할 수 있다(can)이다. 반드시 할 일은 만든 지 얼마 안 된 증명만 받는 것이다. 규격 스스로 서버가 여럿이면 어려울 수 있다고 적는다. 서버가 `DPoP-Nonce`를 내주는 방법이 따로 있다. 근거: [RFC 9449 11.1절](https://www.rfc-editor.org/rfc/rfc9449.html#section-11.1), [9절](https://www.rfc-editor.org/rfc/rfc9449.html#section-9).
- **L21** 글: "OAuth 2.0이 규정하는 기본 토큰 타입은 `Bearer`". 맞는 내용: RFC 6749는 기본을 정하지 않고 응답의 `token_type`으로 알리게 했다. Bearer는 RFC 6750이 정했다. 근거: [RFC 6749 7.1절](https://www.rfc-editor.org/rfc/rfc6749.html#section-7.1).
- **L39** 글: 프록시가 토큰을 보는 문제의 대책은 "토큰 페이로드에 민감정보 금지". 맞는 내용: 이 장의 주제는 토큰을 가져가 쓰는 것이고, 그 대책은 소유 증명 토큰과 짧은 수명이다. 내용을 들여다보는 문제와 섞였다.
- **L135** 글: Token Binding이 묶는 것은 "TLS Exporter 값". 맞는 내용: 클라이언트가 만든 공개 키의 식별자에 묶는다. Exporter 값은 그 키로 서명하는 대상이다. 폐기된 방식이니 행을 빼도 된다. 근거: [RFC 8471 1절](https://www.rfc-editor.org/rfc/rfc8471.html#section-1).
- **L277** 글: M2M은 "RT 불필요한 경우가 많음". 맞는 내용: 규격이 Client Credentials에는 리프레시 토큰을 주지 말라고 권한다. 실습 서버도 주지 않는다(실습 25). 근거: [RFC 6749 4.4.3절](https://www.rfc-editor.org/rfc/rfc6749.html#section-4.4.3).
- **L261** 글: 게이트웨이가 지문을 `x-ssl-client-sha256` 헤더로 넘긴다. 맞는 내용: 이 이름은 표준이 아니다. 표준은 인증서를 `Client-Cert` 헤더로 넘기는 [RFC 9440](https://www.rfc-editor.org/rfc/rfc9440.html)이다. 더 중요한 것은 바깥에서 들어온 같은 이름의 헤더를 프록시가 지워야 한다는 점이다(MUST). 그러지 않으면 누구나 남의 인증서를 가진 척할 수 있다. 근거: [RFC 9700 4.13절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.13).
- **L54** 글: 링크한 글이 "Spring Security 기반 예제로 정리"되어 있다. 맞는 내용: Redis 소개와 설정, 갱신 흐름의 설명이고 재사용을 감지했을 때 전체를 폐기하지 않는다(직접 읽음).
- **L58~72 그림** 공격자가 참여자로 없고, 재사용 요청이 서버가 자기에게 보내는 화살표로 그려져 있다. 공격자가 먼저 쓰고 정상 앱이 뒤에 걸리는 경우도 없다. 두 경우를 모두 그려야 "누가 훔쳤는지는 모르지만 하나는 걸린다"가 보인다.

### 2. 낡은 것

- RFC 9700(2025-01)과 RFC 10017(2026-08)의 요구가 하나도 반영되지 않았다. 위의 교체 권고가 바뀐 것이 가장 크다.
- DPoP의 지원 범위가 넓어졌다. Keycloak은 26.4.0부터 정식 기능이고 26.8.4에서 기본으로 켜져 있다(실습 21). Spring Security는 6.5부터 자원 서버에서 지원한다. 코드로 증명을 만들어 실제로 보일 수 있다.

### 3. 근거가 없거나 지나치게 단정한 것

- L119 `request_id`로 같은 요청인지 가리기: 표준에 없는 파라미터다. 서버와 앱을 둘 다 만들 때만 된다고 밝힌다.
- L211 ES256 서명이 "무시할 수준은 아니다": 잰 값이 없다. 이 노트북의 Node 26에서 증명 하나를 만드는 데 0.02~0.04ms, 확인하는 데 0.04~0.14ms가 걸렸다(실습 12). 부담은 계산보다 요청마다 붙는 600자쯤의 헤더와 `jti` 저장 쪽에 있다(추론).
- L137 "2018년에 사실상 폐기": 크롬이 2018년 8월 [기능을 빼겠다고 알린 것](https://groups.google.com/a/chromium.org/g/blink-dev/c/OkdLUyYmY1E)이 근거다. 규격(RFC 8471)은 같은 해 10월에 나왔다. 두 사실을 함께 적거나 행을 뺀다.
- L217, L283 "널리 쓰인다", "가장 널리 쓰이는": 출처가 없다.
- L290 "금융·헬스케어 등 규제 산업: DPoP 또는 mTLS 필수": 산업 전체의 규칙이 아니라 FAPI 2.0을 고른 생태계의 요구다.
- 확인 필요: L255 mTLS의 "성능 영향이 DPoP보다 작다"는 재 보지 않았다.

### 4. 처음 배우는 사람이 막힐 자리

- **L42, L127~141** Sender-Constrained, Proof-of-Possession, 바인딩이 서로 어떤 관계인지 없다. 토큰을 키에 묶는 것(바인딩)과, 쓸 때 그 키를 가졌음을 보이는 것(소유 증명)을 합친 토큰이 sender-constrained 토큰이라고 한 번 묶어 준다.
- **L161~177** `jkt`, `jti`, `htm`, `htu`, `iat`, `ath`가 한꺼번에 나온다. 항목마다 막는 일을 짝지어야 외우지 않고 이해한다. `htm`과 `htu`는 다른 주소에 다시 쓰기, `iat`와 `jti`는 같은 주소에 다시 보내기, `ath`는 다른 토큰에 붙이기를 막는다.
- **L76, L80~84** family가 언제 정해지는지 없다. 로그인 한 번이 family 하나다.
- **L120** "단일 inflight", "뮤텍스"는 탭 두 개가 함께 갱신하는 장면으로 푼다.
- **L145** "비내보낸(non-extractable)"은 뜻이 통하지 않는다. "밖으로 꺼낼 수 없게 만든 키".
- **L217~223** 서버 인증서만 아는 독자에게 클라이언트도 인증서를 낸다는 것부터 설명한다.
- **L40, L275** "디바이스 바인딩"이 무엇에 묶는 것인지 없다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 교체 설명이 8장 L113~133, 13장, 19장 L156~181에 있다. 새 글은 16장이 갖고 9장은 예고, 25장은 기록만 다룬다.
- 액세스 토큰 수명이 장마다 다르다(앞의 "여러 장에 걸친 문제"). 지침의 공유 결정 7을 따른다.

### 6. 빠진 것

- Bearer로 낮춰 쓰기. DPoP에 묶인 토큰을 `Authorization: Bearer`로 내면 거절해야 한다(MUST, 실습 12에서 401). 근거: [RFC 9449 7.2절](https://www.rfc-editor.org/rfc/rfc9449.html#section-7.2).
- 기밀 클라이언트의 리프레시 토큰은 DPoP 키에 묶이지 않는다는 것. Keycloak에서 기밀 클라이언트가 증명 없이 갱신하면 Bearer 토큰이 나온다(실습 12).
- DPoP도 막지 못하는 것. 화면 안에서 도는 악성 스크립트가 요청을 대신 보내는 것과, 새 흐름을 시작해 자기 키로 토큰을 받는 것이다. 근거: [RFC 10017 5.1.3절](https://www.rfc-editor.org/rfc/rfc10017.html#section-5.1.3), [5.1.4절](https://www.rfc-editor.org/rfc/rfc10017.html#section-5.1.4).
- 교체를 켜도 걸리지 않는 경우. 공격자가 앱의 마지막 토큰을 가로채 두고 앱이 꺼진 뒤에 쓰면 재사용이 일어나지 않는다. 근거: [RFC 10017 5.1.2절](https://www.rfc-editor.org/rfc/rfc10017.html#section-5.1.2).
- 토큰을 쓸 수 있는 곳을 좁히는 것(`aud`, RFC 8707의 `resource`). 훔친 토큰의 쓸모를 줄이는 또 하나의 방법이다. 근거: [RFC 9700 2.3절](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.3).
- Keycloak의 기본값. 교체는 꺼져 있고, 켰을 때 재사용하면 그 세션의 토큰이 모두 죽는다(실습 13).

### 7. 살릴 것

- L21 "소지자"라는 뜻풀이, L29~31 토큰이 유일한 증거라는 설명.
- L35~40 토큰이 새는 길 네 가지 표(대책 열은 고친다).
- L80~95 family 표와 처리 순서, L99~112 판단 그림.
- L116~120 정상 앱이 같은 토큰을 두 번 보내는 경우와 유예.
- L188~191 DPoP에서 달라지는 두 가지.
- L213 프록시가 주소를 바꾸면 `htu`가 맞지 않아 실패하는 함정.
- L227~239 `x5t#S256` 예. 값은 RFC 8705의 예와 같다.
- L270~277 유형별 권장 표의 틀, L299 서버끼리 시계를 맞추라는 조언.

---

## 14장. 저장과 BFF (새 17장)

### 1. 틀린 것

- **L264~279, L297 권고의 요약** 원문과 많이 다르다.

  | 글 | [RFC 10017](https://www.rfc-editor.org/rfc/rfc10017.html) |
  |---|---|
  | BFF가 되면 BFF, 안 되면 SPA | 세 구조를 안전한 순서로 놓는다. BFF(6.1절), 토큰만 받아 주는 백엔드(6.2절), 브라우저가 직접(6.3절) |
  | Service Worker나 메모리에만 보관(L271) | Service Worker가 흐름을 맡는 방식은 권하지 않는 구조로 분류한다(7.4절) |
  | localStorage는 금지(L271, L297) | 금지하지 않는다. 어느 저장소도 XSS로 새는 것을 완전히 막지 못한다고 설명한다(8.5절). 스터디가 쓰지 말라고 권하는 것은 괜찮지만 규격의 말로 옮기지 않는다 |
  | 리프레시 토큰은 교체가 필수, HttpOnly 쿠키로만(L272) | 교체하거나 발신자에 묶는다. 최대 수명이나 미사용 만료를 둔다(6.3.2.3절). HttpOnly 이야기는 없고, JavaScript가 쿠키에 토큰을 넣는 것은 권하지 않는다(8.1절) |
  | 액세스 토큰 5~15분(L276) | 숫자를 정하지 않는다. "분에서 시간"이라고만 적는다(5.2.2절) |

- **L241, L250, L272** 글: 백엔드 없는 SPA도 토큰을 HttpOnly 쿠키에 둔다. 맞는 내용: HttpOnly 쿠키는 서버의 `Set-Cookie`로만 만들 수 있다. SPA가 토큰 응답을 직접 받았다면 JavaScript가 그 값을 HttpOnly 쿠키로 옮길 방법이 없다. 그 일을 해 주는 서버가 있으면 그것이 BFF이거나 토큰만 받아 주는 백엔드다. 근거: [RFC 6265 5.3절](https://www.rfc-editor.org/rfc/rfc6265.html#section-5.3)의 10단계.
- **L136, L143** 글: Lax는 "GET/네비게이션은 허용, POST/JS fetch는 차단 (모던 브라우저 기본값)". 맞는 내용: 다른 사이트에서 온 요청 가운데 주소창이 바뀌는 이동이면서 GET처럼 안전한 메서드일 때만 보낸다. 이미지, iframe, fetch의 GET에는 보내지 않는다. 기본값이 Lax인 것은 Chrome(80부터)과 Edge(86부터)뿐이다. Firefox는 설정으로만 켤 수 있고 Safari는 아니다. 그래서 L143의 "구형 브라우저"라는 까닭도 틀렸다. 쿠키에는 늘 `SameSite`를 직접 적는다. 근거: [MDN Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie), [브라우저 지원 자료](https://github.com/mdn/browser-compat-data/blob/main/http/headers/Set-Cookie.json).
- **L27** 글: HttpOnly 쿠키는 "자동(Same-Origin)"으로 보낸다. 맞는 내용: 쿠키는 출처(origin)가 아니라 호스트와 경로, 사이트로 정해진다. 포트가 달라도 가고, `SameSite`가 없으면 다른 사이트에서 시작한 요청에도 간다. 그래서 L112~127의 CSRF가 생긴다. 근거: [RFC 6265 8.5절](https://www.rfc-editor.org/rfc/rfc6265.html#section-8.5).
- **L156** 글: XSS와 CSRF "두 공격을 동시에 잘 막는 전략"이 BFF다. 맞는 내용: BFF가 막는 것은 토큰을 훔치는 것과 새 토큰을 받아 가는 것이다. 쿠키를 쓰게 되므로 CSRF 방어는 따로 두어야 하고(MUST), 악성 스크립트가 피해자의 브라우저로 요청을 대신 보내는 것은 막지 못한다. 근거: [RFC 10017 6.1.3.3절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.3.3), [6.1.4절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.4).
- **L211** 표의 CSRF 줄이 거꾸로다. JavaScript가 `Authorization` 헤더에 토큰을 붙이는 구조에는 CSRF가 없다(같은 장 L41, L152). BFF로 옮기면 쿠키를 쓰므로 CSRF 방어가 새로 필요해진다. "피해 범위 축소"가 아니라 새로 생기는 할 일이다.
- **L182~203 그림** 글: BFF가 인가 서버를 직접 부른다(L190~191). 맞는 내용: BFF가 302로 브라우저를 인가 서버에 보내고, 브라우저가 로그인 화면을 거쳐 코드를 들고 BFF의 콜백으로 돌아온다. 로그인 화면이 그림에 없다. 근거: [RFC 10017 6.1.1절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.1).
- **L219** 글: 세션 쿠키는 `HttpOnly; Secure; SameSite=Lax`. 맞는 내용: `Secure`와 `HttpOnly`는 MUST이고, `SameSite=Strict`, `Path=/`, `Domain`을 적지 않는 것, `__Host-Http-` 같은 접두사를 권한다(SHOULD). `__Host-Http-`는 아직 Safari가 지원하지 않으므로 지침대로 `__Host-`를 쓰는 편이 현실적이다. 근거: [RFC 10017 6.1.3.2절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.3.2), `facts-standards.md` F-4.
- **L260~262** 글: 숨은 iframe 갱신이 안 되는 까닭 셋. 둘을 고친다. "SameSite 쿠키 정책 강화로 iframe 쿠키 전송 불가"는, 인가 서버의 쿠키가 `SameSite=None; Secure`면 해당하지 않는다. Keycloak의 쿠키가 그렇다(실습 14). 막는 것은 Safari의 서드파티 쿠키 차단과 Firefox의 저장소 나누기다. "Refresh Token 없이는 OAuth 2.1 권고와 어긋남"은 그런 권고가 없다. 리프레시 토큰을 줄지는 인가 서버가 위험을 따져 정한다. 근거: [RFC 9700 4.14.2절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14.2), [OAuth 2.1 초안 3.2.3절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-3.2.3).
- **L160** 글: BFF는 "원래 Sam Newman이 마이크로서비스 문맥에서 제안". 맞는 내용: SoundCloud에서 나온 방식이고 이름도 그곳에서 붙었다고 당시 팀에 있던 사람이 적었다(2015-09-18). 근거: [Phil Calçado의 글](https://philcalcado.com/2015/09/18/the_back_end_for_front_end_pattern_bff.html).
- **L290** 글: 15장의 공격 "대부분이 이 권고의 배경". 맞는 내용: 15장의 네 공격(`redirect_uri`, 로그인 CSRF, mix-up, 코드 주입)은 토큰을 어디에 두는지와 관계가 없다. BFF를 권하는 배경은 악성 스크립트가 할 수 있는 네 가지다(아래 6번).
- **L96** 반사형 XSS를 "URL 파라미터가 필터링 없이 DOM에 삽입"이라고 해서 L98의 DOM형과 구별되지 않는다. 반사형은 서버가 요청의 값을 응답 HTML에 그대로 넣는 것이다. 근거: [OWASP](https://owasp.org/www-community/attacks/xss/).
- **L106** 글: `ua-parser-js`와 `node-ipc`가 브라우저에서 토큰을 빼 가는 사례. 맞는 내용: 앞의 것은 [설치한 컴퓨터를 장악한 사건](https://github.com/advisories/GHSA-pjwm-rvh2-c87w)이고, 뒤의 것은 [유지보수자가 접속 지역에 따라 파일을 덮어쓰게 한 사건](https://github.com/advisories/GHSA-97m3-w2cp-4xx6)이다. 브라우저에서 도는 코드가 바뀐 사례로는 2025년 9월의 `chalk`, `debug`가 맞다. 화면 안에서 요청을 가로채 지갑 주소를 바꿔치기했다. 근거: [GitHub 보안 권고](https://github.com/advisories/GHSA-4x49-vf9v-38px).
- **L145** 글: "CSRF 토큰(Double Submit Cookie, Origin 헤더 검증 등)". 맞는 내용: Origin 검증은 토큰이 아니라 다른 방어다. RFC 10017은 `SameSite`, 정해 둔 헤더와 CORS 사전 요청, 토큰을 나눠 설명한다(6.1.3.3절).
- **L21~27, L293** "세 가지"라고 하면서 뒤(L271)에서는 표에 없는 메모리를 권한다. 2장 L103에는 메모리가 있다.
- **L242** "공유 BFF"는 이름의 뜻과 어긋난다. BFF는 프론트엔드마다 하나씩 두는 백엔드다. 휴대폰 앱은 RFC 8252를 따라 공개 클라이언트로 쓰면 된다.

### 2. 낡은 것

- L3, L16, L264~266, L297: 초안이 아니라 RFC 10017이다(앞의 "여러 장에 걸친 문제").
- L260 "Safari 등 브라우저": 어느 브라우저인지 나눠 적는다. Safari는 막고 Firefox는 저장소를 나눈다. Chrome은 2025년 4월 지금 방식을 지키기로 했고 지금도 기본으로 허용한다. Safari와 Firefox 때문에 대비는 여전히 필요하다. 근거: [구글의 발표](https://privacysandbox.google.com/blog/privacy-sandbox-next-steps).

### 3. 근거가 없거나 지나치게 단정한 것

- L240 금융과 헬스케어의 규제를 받으면 "BFF 필수에 가까움": 규제가 BFF를 요구한다는 근거가 없다. RFC 10017은 업무용 앱, 민감한 앱, 개인정보를 다루는 앱에 강하게 권한다([6.1.4.3절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.4.3)).
- L258 "흔했다", L283 "표준처럼 보였다": 출처가 없다. [RFC 10017 7.2.1절](https://www.rfc-editor.org/rfc/rfc10017.html#section-7.2.1)이 같은 역사를 설명하니 그것을 근거로 쓴다.
- 확인 필요: 권고대로 세션 쿠키를 `SameSite=Strict`로 두면, 인가 서버가 다른 사이트에 있을 때 콜백 요청에 그 쿠키가 실리지 않을 것이다(추론). 로그인 도중의 값(`state`, verifier)을 담는 쿠키는 따로 Lax로 두어야 할 수 있다. 새 17장이 Strict를 권하고 새 19장이 Spring 세션을 쓰면 여기서 부딪치니, 어느 한쪽에서 브라우저로 확인하고 적는다. 실습 주소(`localhost`)는 포트만 달라 같은 사이트로 보이므로 이 문제가 드러나지 않는다.

### 4. 처음 배우는 사람이 막힐 자리

- **사이트와 출처의 차이** 이 장에서 가장 중요한데 설명이 없다. L27과 L135~141이 모두 여기에 걸린다. `a.example.com`과 `b.example.com`은 출처가 다르지만 사이트는 같고, 그래서 `SameSite`가 하위 도메인의 공격을 막지 못한다. 예시는 [RFC 10017 6.1.3.3.1절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.3.3.1)에 있다.
- **L57** `SameSite`가 뜻 없이 먼저 나오고 L129에서야 설명된다.
- **L105, L145, L221, L242, L253~254** supply chain, Double Submit, `Sec-Fetch-Site`, PoP, CSP와 SRI가 뜻 없이 나오거나 한 구절로 끝난다.
- **L228** 사용자의 토큰을 넘기는 것, 서비스 자격으로 부르는 것, on-behalf-of가 한 줄에 섞였다. 새 20장의 토큰 교환으로 넘긴다.
- **L256~258** `prompt=none`과 숨은 iframe: 인가 서버의 로그인 쿠키에 기대어 화면 없이 새 토큰을 받는 방법이라는 설명이 먼저 필요하다.
- **L271** Service Worker가 무엇인지 없다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 토큰을 두는 곳이 2장 L98~106과 L217, 8장 L30, 14장, 15장 L259에 있고 결론이 조금씩 다르다. 새 글은 17장 한 곳이 갖고 나머지는 링크한다.
- 14장의 CSRF(쿠키)와 15장의 CSRF(로그인)는 다른 공격인데 이름이 같다. 15장의 4번 항목에 적었다.

### 6. 빠진 것

- 악성 스크립트가 할 수 있는 네 가지: 토큰을 한 번 훔치기, 계속 훔치기, **숨은 iframe으로 새 토큰을 받아 가기**, 피해자의 브라우저로 요청을 대신 보내기. 셋째가 BFF를 쓰는 진짜 까닭이다. 토큰을 아무리 잘 숨겨도, 수명이 짧아도, 교체하거나 DPoP를 써도 막지 못하고, 시크릿을 가진 BFF만 막는다. 근거: [RFC 10017 5.1절](https://www.rfc-editor.org/rfc/rfc10017.html#section-5.1), [6.1.4.2절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.4.2).
- BFF를 써도 남는 위험(넷째).
- 토큰만 받아 주는 백엔드(6.2절). BFF와 브라우저 단독의 사이다.
- 정해 둔 헤더를 요구해 CORS 사전 요청을 일으키는 CSRF 방어([6.1.3.3.2절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.3.3.2)).
- 대신 보낼 주소를 허용 목록으로 제한하는 것([6.1.3.6절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.3.6), MUST).
- 세션을 서버에 두는 방식과 암호화한 쿠키에 담는 방식의 비교([6.1.2.3절](https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.2.3)). L225는 서버 저장소만 말한다.
- 같은 도메인의 자기 앱만 있다면 OAuth 토큰 없이 세션으로 충분하다는 선택지([7.1절](https://www.rfc-editor.org/rfc/rfc10017.html#section-7.1)).
- Spring으로 만드는 법. Spring Security 7.0에 SPA용 CSRF 설정 `csrf.spa()`가 생겼다. 새 19장 5절과 이어 준다.

### 7. 살릴 것

- L23~27 저장소를 견주는 표(메모리를 더하고 "자동 전송" 열을 고친다).
- L85~92 한 줄로 훔치는 코드와 리프레시 토큰이 새면 오래간다는 설명. 지침의 "공격 도구를 싣지 않는다"에 걸리면 말로 푼다.
- L116~127 은행 송금 폼으로 보이는 CSRF.
- L109 "XSS가 발생한다는 전제"로 피해 범위를 줄이는 설계를 하라는 조언.
- L141~142 Lax가 완벽하지 않은 까닭 가운데 하위 도메인과 GET.
- L162~178 BFF 구조도와 원칙 세 가지, L223~228 구현할 때 정할 것.
- L234~243 고르는 표의 틀, L281~290 Implicit에서 BFF까지 온 길.

---

## 15장. OAuth를 노리는 공격들 (새 15장)

### 1. 틀린 것

**1절 Open Redirect(L19~72)**

- **L19~23** 글: 인가 서버가 `redirect_uri`를 느슨하게 검증하는 것을 Open Redirect라고 부른다. 맞는 내용: 그것은 "redirect URI 검증 부실"이다([RFC 9700 4.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.1)). 오픈 리다이렉트는 앱이나 인가 서버에 "파라미터로 받은 주소로 넘겨 주는 페이지"가 있는 것이다([4.11절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.11)). 새 글은 둘을 나누고, 앱의 오픈 리다이렉트가 콜백 뒤에 있으면 코드가 새어 나가는 연결을 보인다.
- **L29~33 첫 예시** 글: 앞부분 일치면 `https://app.example.com.attacker.com/callback`이 통한다. 맞는 내용: 등록된 `https://app.example.com/callback`으로 시작하지 않으므로 걸리지 않는다. 등록 값이 `https://app.example.com`까지일 때만 통한다(실습 10).
- **L35~39 둘째 예시, L68** 글: `https://app.example.com/callback@attacker.com/xyz`가 파서 차이로 `attacker.com`으로 간다. 맞는 내용: `@`가 경로 안에 있을 뿐이라 호스트는 `app.example.com` 그대로다. 브라우저 방식과 파이썬 모두 그렇게 읽는다. 속임수가 되는 모양은 `https://app.example.com@attacker.com/callback`(앞부분이 사용자 이름 자리로 읽힌다)이고, 파서마다 다르게 읽는 모양은 `https://attacker.com\@app.example.com/callback`이다(실습 10).
- **L63** 글: 비교하기 전에 정규화한다. 맞는 내용: 반대다. 정규화하지 않고 글자 그대로 비교한다. OAuth 2.1 초안은 정규화를 하지 않는다고 못 박는다. 정규화를 넣으면 느슨한 비교가 다시 생긴다. Keycloak도 끝 슬래시, 대소문자, `%63` 인코딩이 다르면 모두 400이다(실습 9). 근거: [RFC 9700 4.1.3절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.1.3), [OAuth 2.1 초안 4.1.1절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-4.1.1).
- **L55** 글: 공격자가 코드를 토큰으로 바꾸는 것은 "PKCE 없으면". 맞는 내용: 이 공격에서는 인가 요청을 공격자가 만든다. challenge도 공격자의 것이라 PKCE가 있어도 토큰을 받는다(실습 8). 앱이 기밀 클라이언트면 시크릿이 없어 직접 바꾸지 못하고, 대신 4절의 코드 주입으로 이어진다. 근거: [RFC 9700 4.1.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.1.1).
- **L61** 글: 와일드카드는 "DNS 하이재킹 등으로 우회된다". 맞는 내용: 규격이 드는 까닭은 와일드카드를 잘못 구현하는 것과, 버려진 하위 도메인을 남이 차지하는 것(subdomain takeover)이다. 앞의 것의 예가 옛 글의 두 예시보다 낫다. `https://*.somesite.example/*`의 `*`를 "아무 글자"로 읽는 서버는 `https://attacker.example/.somesite.example`을 통과시킨다. 근거: 위와 같은 절.
- **L60, L72** 정확 일치의 예외인 루프백 주소의 포트가 빠졌다(실습 9).

**3절 Mix-up(L124~187)**

- **L126~158** 글: 앱이 공격자 서버의 코드를 정직한 서버로 보내고, 결과는 `invalid_grant`다. 맞는 내용: 방향이 거꾸로다. 글의 순서는 공격이 되지 않는다. 실제 순서는 이렇다. 근거: [RFC 9700 4.4.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.4.1).
  1. 사용자가 공격자의 인가 서버로 로그인을 고르거나, 고른 값이 중간에 바뀐다. 앱은 "공격자 서버로 시작했다"고 세션에 적는다.
  2. 공격자 서버가 브라우저를 곧바로 정직한 서버의 로그인으로 넘긴다. 이때 `client_id`를 정직한 서버에 등록된 앱의 것으로 바꾼다.
  3. 사용자가 정직한 서버에 로그인하고, 그 서버가 코드를 앱의 콜백으로 준다.
  4. 앱은 공격자 서버가 준 코드라고 믿고 **공격자 서버의 토큰 엔드포인트로 보낸다.** 이렇게 정직한 서버의 코드가 공격자의 손에 들어간다.
- **L178, L256** 글: OIDC에서는 ID 토큰의 `iss`로 검증할 수 있다. 맞는 내용: 인가 응답에 ID 토큰이 함께 올 때만 그렇다. 코드 흐름에서 ID 토큰은 토큰 엔드포인트에서 오므로, 확인할 때는 코드를 이미 보낸 뒤다. 코드 흐름은 인가 응답의 `iss`(RFC 9207)를 본다. 근거: [RFC 9700 4.4.2.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.4.2.1).
- **L177** 글: 추가 방어로 인가 서버마다 다른 콜백. 맞는 내용: 다른 길이 없을 때만 쓰라고 한다(SHOULD). 공격자가 그 콜백을 정직한 서버에 새 클라이언트로 등록하면 뚫릴 수 있기 때문이다. 근거: [4.4.2.2절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.4.2.2).
- **L172** `iss=https://honest-as.example.com`은 URL 인코딩해야 한다.

**4절 코드 주입(L189~227)**

- **L193~205** 글: 공격자가 자기 코드를 피해자의 콜백에 넣는다. 맞는 내용: 그것은 2절의 로그인 CSRF다. 코드 주입은 반대로, 공격자가 어디선가 훔친 **피해자의 코드**를 **공격자 자신의 세션**에 끼워 앱에 피해자로 들어간다. 앱이 기밀 클라이언트라 훔친 코드를 직접 토큰으로 바꿀 수 없을 때 쓴다. `state`는 공격자 자신의 세션이라 값이 맞으므로 막지 못한다. 막는 것은 PKCE와 `nonce`다(실습 6). 근거: [RFC 9700 4.5절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.5).
- **L211~227 그림**은 로그인 CSRF를 PKCE가 막는 그림이다. 2절로 옮기면 그대로 쓸 수 있다.

**그 밖**

- **L116** 글: `nonce`는 ID 토큰의 재사용을 막고 `state`와 직교한다. 맞는 내용: `nonce`는 CSRF와 코드 주입도 막는다. 근거: [RFC 9700 2.1절](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.1), [4.5.3.2절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.5.3.2).
- **L239** 글: RFC 9700의 권고는 "PKCE를 모든 플로우에 필수 적용". 맞는 내용: 공개 클라이언트는 MUST, 기밀 클라이언트는 RECOMMENDED(12장 항목).
- **L259** 글: 액세스 토큰은 "HttpOnly Cookie 또는 BFF로". 맞는 내용: 14장과 같은 까닭으로, 백엔드 없는 SPA에는 앞의 방법이 없다.
- **L249, L264, L277** 표의 둘째 열 머리가 "체크"인데 막는 공격이 적혀 있다. "막는 것"으로 바꾼다.
- **L268** 글: 코드 수명 30~60초. 맞는 내용: 규격은 최대 10분을 권하고, FAPI 2.0은 60초까지, Keycloak의 기본은 60초다. 19장 L64의 "10분간 유효"와도 어긋난다.

### 2. 낡은 것

- L297~298: OAuth 2.1은 초안 18판, 브라우저 앱 권고는 RFC 10017.
- L160~173: OAuth 2.1 초안 18판은 인가 응답의 `iss`를 필수로 두었다([4.1.2절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-4.1.2)). Keycloak은 이미 붙여 보낸다(실습 14).
- RFC 9700 뒤에 알려진 공격을 더하는 [보강 초안 03판](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-security-topics-update-03)(2026-07)이 있다. 클라이언트 인증 JWT의 `aud` 속이기(RFC 10070이 고쳤다), 여러 도구를 연결하는 플랫폼의 계정 탈취, 남의 세션에 흐름 끼우기, 브로커의 동의 공유다.

### 3. 근거가 없거나 지나치게 단정한 것

- L67 Facebook, Google, Microsoft 사례: 출처가 없다. 확인되는 사례로는 2023년 3월 공개된 [Booking.com의 로그인 취약점](https://salt.security/blog/traveling-with-oauth-account-takeover-on-booking-com)이 있다.
- L68 "여러 CTF·버그바운티에서 반복 등장", L300 "대부분의 전형적 공격을 차단할 수 있다": 출처가 없다.
- 확인 필요: L128 "2016년 Fett 등이 IETF에 보고". [논문](https://arxiv.org/abs/1601.01229)(2016-01-06)은 확인했지만 IETF에 누가 언제 알렸는지는 확인하지 못했다. "2016년의 논문이 정리했다"로 쓰면 안전하다.

### 4. 처음 배우는 사람이 막힐 자리

- **L85~87** "redirect_uri에 도착하기 직전의 code=XXXX 링크를 획득"한다는데 방법이 없다. 공격자가 자기 브라우저에서 마지막 이동을 멈추고 주소를 복사한다는 한 문장이 있어야 시나리오를 따라간다.
- **L142** 공격자의 인가 서버가 왜 앱에 등록되어 있는지 없다. 앱이 아무 서버나 연결하게 해 주거나(동적 등록, 회사별 로그인 연동), 등록해 둔 서버 하나가 뚫린 경우다.
- **L156~158** "구현 디테일에 따라 여러 방식으로 나타난다"고만 하고 무엇을 잃는지 말하지 않는다.
- **L193, L205** "느슨하게 묶을 때", "피해자의 state를 엿볼 수 있는 환경"이 어떤 경우인지 없다.
- **두 가지 CSRF** 이 장의 CSRF는 콜백 주소로 남의 코드를 보내는 것이고, 14장의 CSRF는 로그인된 쿠키로 상태를 바꾸는 요청을 보내는 것이다. 이름이 같아 섞이므로 처음 나올 때 나눠 준다.

### 5. 다른 장과 겹치거나 어긋나는 것

- PKCE 그림이 12장과 겹치고, 12장 L289~297과 결론이 반대다.
- L260 교체, L271 감사 로그, L272 키 교체는 새 16장, 25장, 14장의 일이다. 점검표에는 링크만 둔다.

### 6. 빠진 것

- 앱의 오픈 리다이렉트. 로그인 뒤 돌아갈 주소(`returnTo` 같은 값)를 그대로 믿는 실수다.
- 코드가 새는 길: Referer 헤더와 방문 기록([RFC 9700 4.2절](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.2), 4.3절). 새 6장이 이미 다루므로 한 문장으로 되짚으면 된다.
- PKCE 다운그레이드(4.8절), 인가 화면의 클릭재킹(4.16절), 307로 비밀번호가 다음 주소로 넘어가는 것(4.12절), 다른 API에 토큰을 쓰는 것(2.3절).
- 동의 화면 속이기와 기기 코드 피싱. 지침의 15장 5절과 8장 6절에 이미 들어 있다.
- Spring은 세션에 인가 요청을 하나만 저장한다. 두 탭에서 함께 로그인하면 먼저 연 탭이 실패한다. L121의 "맵" 이야기와 이어 준다. 근거: `HttpSessionOAuth2AuthorizationRequestRepository` 7.2.1.

### 7. 살릴 것

- L78~93 로그인 CSRF의 피해(남의 계정에 내 정보를 적게 된다)와 일곱 단계. 이 장에서 가장 잘 쓴 부분이다.
- L112 왜 막히는지의 설명, L120~121 `state`를 저장할 곳과 탭이 여럿일 때.
- L183~187 여러 IdP를 쓸 때의 정책.
- L211~227 그림(로그인 CSRF 절로 옮긴다).
- L247~284 앱, 인가 서버, 운영으로 나눈 점검표, L286~298 규격 표.

---

## 16장. Spring Security (새 19장, 21장)

### 1. 틀린 것

- **L401~432 회원을 잇는 예제** 세 가지가 겹쳐 있다.
  - **L422** 글: 이메일로 회원을 찾고, 있으면 그 회원으로 로그인시킨다. 맞는 내용: 다른 공급자에서 같은 이메일로 계정을 만든 사람이 기존 회원으로 들어온다. 공급자의 식별자(`sub`, `id`)는 저장하지도 않는다. 이메일로 사용자를 찾지 말라는 10장 L196, 11장 L299와 정반대다. 규격도 `iss`와 `sub`의 짝 말고는 식별자로 쓰지 말라고 한다(MUST NOT). 카카오는 이메일이 유효한지, 확인됐는지를 `is_email_valid`, `is_email_verified`로 따로 알려 주고, 사용자가 동의하지 않으면 이메일이 없다(L417의 `as String`은 예외가 된다). 근거: [OIDC Core 5.7](https://openid.net/specs/openid-connect-core-1_0.html#ClaimStability), [카카오 문서](https://developers.kakao.com/docs/ko/kakaologin/rest-api).
  - **L413** 글: `"google"` 분기. 맞는 내용: 스코프에 `openid`가 있으면 `OAuth2LoginAuthenticationProvider`가 `null`을 돌려주고 OIDC용 길로 넘어가 `OidcUserService`가 불린다. `userService(...)`로 넣은 이 클래스는 Google 로그인에서 불리지 않는다. `oidcUserService`도 등록해야 한다. 근거: [소스](https://github.com/spring-projects/spring-security/blob/7.2.1/oauth2/oauth2-client/src/main/java/org/springframework/security/oauth2/client/authentication/OAuth2LoginAuthenticationProvider.java).
  - **L425~429** 글: 이름 키를 `"id"`로 고정. 맞는 내용: 네이버 응답의 맨 위에는 `id`가 없어(`response` 안에 있다) `Attribute value for 'id' cannot be null` 예외로 로그인이 실패한다. 근거: `DefaultOAuth2User` 생성자.
  - 새 글의 방향: 공급자와 그 공급자의 식별자로 찾고, 없으면 새 회원을 만들고, 기존 회원과 잇는 것은 로그인한 상태에서 본인이 요청할 때만 한다.
- **L176** 글: `user-name-attribute`를 `response`로 두면 Spring Security가 "사용자 ID 후보로 그 안을 뒤진다". 맞는 내용: 뒤지지 않는다. `getName()`이 `response` 전체를 글자로 바꾼 값이 되어, 이메일과 이름이 든 문자열이 사용자 이름 자리(로그, 토큰을 저장하는 열쇠)로 퍼진다. 응답을 펼치는 `OAuth2UserService`가 필요하다. 근거: `DefaultOAuth2User#getName`.
- **L220~228, L248** 글: 카카오가 400과 `[invalid_client] invalid client_id or redirect_uri`를 준다. 맞는 내용: 시크릿을 헤더로 보냈을 때 실제로 온 것은 **401**과 `{"error":"invalid_client","error_description":"Not exist client_id [null]","error_code":"KOE101"}`이었다(실습 23). 링크한 블로그 글도 401이라고 적었다.
- **L204, L237, L449** 글: Spring의 기본값은 `client_secret_basic`이고 카카오는 `client_secret_post`가 필수. 맞는 내용: 기본이 Basic인 것은 시크릿을 적었을 때다. 시크릿이 비어 있으면 Spring은 `none`을 골라 `client_id`를 본문에 싣는다. 그래서 카카오 시크릿을 쓰지 않는 앱은 설정을 바꾸지 않아도 이 오류를 만나지 않을 것이다(소스를 읽은 추론). 근거: `ClientRegistration.Builder#deduceClientAuthenticationMethod`.
- **L259~261** 글: "2024년 이후 'Client Secret 사용' 토글을 추가했다". 맞는 내용: 2020년 4월의 [카카오 개발자 포럼 글](https://devtalk.kakao.com/t/102173)에 이미 나온다. 지금은 [앱] > [플랫폼 키] > [REST API 키] 아래에 있고 기본으로 켜져 있다. 근거: [카카오 문서](https://developers.kakao.com/docs/ko/kakaologin/prerequisite).
- **L267** 글: 등록하지 않은 scope는 "무음 실패". 맞는 내용: 오류가 난다. 설정하지 않은 동의 항목을 요청하면 KOE205다. 근거: [카카오 문제 해결 문서](https://developers.kakao.com/docs/ko/kakaologin/trouble-shooting).
- **L39~46** 글: 필터 둘을 자동 설정이 등록하는 빈이라고 했다. 맞는 내용: 자동 설정이 만드는 빈은 `ClientRegistrationRepository`, `OAuth2AuthorizedClientService`(메모리에 저장), `OAuth2AuthorizedClientRepository`, 기본 `SecurityFilterChain`이다. 필터는 `oauth2Login()`이 체인을 만들 때 생기고 빈이 아니다.
- **L35** 글: "Spring Boot 3.x부터" 라이브러리가 자동으로 묶인다. 맞는 내용: starter가 처음 나온 Boot 2.1부터 그랬다(2.1.0의 starter 정의를 확인).
- **L114** 글: `CommonOAuth2Provider.GOOGLE.getBuilder("google").build()`가 빌더를 돌려준다. 맞는 내용: `.build()`가 돌려주는 것은 빌더가 아니라 `ClientRegistration`이고, `clientId`가 비어 있어 예외가 난다.
- **L126** 글: Keycloak 같은 서버는 "엔드포인트를 명시해야 한다". 맞는 내용: OIDC를 지원하면 `issuer-uri` 한 줄이면 된다. 17장 L346과도 어긋난다. 카카오와 네이버도 디스커버리를 내주므로 가능하고, 그러면 인증 방법도 서버가 알린 `client_secret_post`로 정해진다(실습 3). 근거: `ClientRegistrations#getClientAuthenticationMethod`.
- **L378** 글: `state`가 다르면 `invalid_state_parameter`. 맞는 내용: 저장해 둔 요청을 꺼낼 때 `state`를 함께 견주므로, 다르면 꺼낼 것이 없어 `authorization_request_not_found`가 난다. 근거: `HttpSessionOAuth2AuthorizationRequestRepository`, `OAuth2LoginAuthenticationFilter`.
- **L381** 글: `user-info-uri`가 없으면 NPE. 맞는 내용: `missing_user_info_uri` 오류가 난다. 근거: `DefaultOAuth2UserService`.
- **L386~395** `state` 비교가 따로 있는 단계로 적혀 있고(위와 같은 까닭으로 아니다), 받은 토큰을 저장하는 단계(`saveAuthorizedClient`)가 빠졌다. 6번은 이 필터가 아니라 부모 필터의 일이다.
- **L282** 글: 응답이 form으로 오면 `FormHttpMessageConverter`를 더한다. 맞는 내용: 그 변환기는 요청을 form으로 보낼 때 쓴다. 근거: Spring Security 6의 `DefaultAuthorizationCodeTokenResponseClient`.
- **L325** 글: 카카오가 과거 `expires_in`을 문자열로 준 적이 있다. 맞는 내용: 근거를 찾지 못했다. 게다가 Spring의 기본 변환기가 문자열도 숫자로 바꿔 주므로 이 예제를 만들 까닭이 없다. 근거: `DefaultMapOAuth2AccessTokenResponseConverter`.
- **L232** 글: RFC 6749가 두 방식을 나란히 제시한다. 맞는 내용: 서버는 Basic을 반드시 지원해야 하고, 본문으로 보내는 것은 권하지 않는다. OAuth 2.1 초안은 이것을 뒤집어 본문을 필수로, Basic을 선택으로 두었다. `client_secret_basic`이라는 이름은 OIDC와 RFC 7591이 붙였다. 근거: [RFC 6749 2.3.1절](https://www.rfc-editor.org/rfc/rfc6749.html#section-2.3.1), [OAuth 2.1 초안 2.4.1절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-2.4.1).
- **L368 그림** `[/home으로 리다이렉트/]`는 mermaid에서 평행사변형을 뜻하는 문법이라 앞뒤 슬래시가 사라진다.

### 2. 낡은 것

| 글 | Spring Boot 4.2.1, Spring Security 7.2.1 |
|---|---|
| `spring-boot-starter-oauth2-client`, `-oauth2-resource-server`, `-web`(L21, L30~31, L35, L447) | `spring-boot-starter-security-oauth2-client`, `spring-boot-starter-security-oauth2-resource-server`, `spring-boot-starter-webmvc`. 옛 이름은 폐기 예정으로 남아 있다 |
| `DefaultAuthorizationCodeTokenResponseClient`(L276, L306, L380) | 7.0에서 없어졌다. `RestClientAuthorizationCodeTokenResponseClient`를 쓴다. 5절의 예제는 컴파일되지 않는다 |
| 내장 공급자 4곳(L103~112, L448) | `X`가 더해져 5곳이다 |
| "Spring Security 6 기준"(L73, L257) | 7.2.1 |
| 언급 없음 | PKCE가 기본으로 켜진다. 시크릿이 있는 앱도 그렇다(`ClientSettings.requireProofKey`의 기본값이 `true`) |
| 네이버의 OIDC는 "X", 카카오는 "일부"(L210) | 둘 다 디스커버리, JWKS, S256을 알린다(실습 3) |

5절(L270~347)은 바탕이 된 클래스가 없어졌고 예로 든 까닭도 근거가 없어 통째로 빼는 편이 낫다. 근거: [Spring Security의 새 소식](https://docs.spring.io/spring-security/reference/whats-new.html).

### 3. 근거가 없거나 지나치게 단정한 것

- L126 "국내에서 가장 많이 요구하는", L218 "시간을 가장 많이 잡아먹는": 출처가 없다.
- 확인 필요: L261 토글이 꺼져 있을 때 시크릿을 보내면 실패하는지. 네이버의 OIDC를 새로 등록한 앱이 어디까지 쓸 수 있는지(디스커버리는 있지만 개발 가이드의 지원 범위는 확인하지 못했다).
- 확인 필요(코드 담당): L137 `run(vararg args: String?)`가 null 표시를 도입한 지금의 Spring에서 컴파일되는지.

### 4. 처음 배우는 사람이 막힐 자리

- **L21** RP, Client, OAuth2 Client가 한 문장에 섞였다. 11장에서 이름을 배웠다고 보고 "앱"으로 통일한다.
- **L45~46, L349~383** 필터가 무엇인지(요청이 컨트롤러에 닿기 전에 지나는 단계) 한 문장이 없다.
- **L76~97** 설정의 줄마다 무엇을 하는지 없다. `.loginPage("/login")`을 쓰면 그 화면을 직접 만들어야 하고, `defaultSuccessUrl("/home", true)`는 원래 가려던 화면을 무시한다.
- **L162** `{baseUrl}`과 `{registrationId}`가 무엇으로 바뀌는지 없다.
- **L355~371 그림** OAuth2 로그인의 길만 그렸다. `openid`가 있으면 ID 토큰을 검증하는 다른 길로 간다. 이 갈래를 모르면 만든 서비스가 왜 안 불리는지 알 수 없다.
- **L237** 두 방식의 실제 요청을 나란히 보여야 "본문에 `client_id`가 없다"가 보인다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 회원을 이메일로 합치는 예제가 10장, 11장의 규칙과 반대다.
- L126과 17장 L346(`issuer-uri` 한 줄)이 어긋난다.
- Keycloak 스터디 14장 L109도 카카오를 다룬다. 카카오의 JWKS에 관한 설명을 함께 고친다.

### 6. 빠진 것

- 로그인의 두 갈래(OAuth2와 OIDC)와 각각 불리는 서비스.
- 받은 토큰이 어디에 있나. 기본은 메모리라 서버를 다시 켜면 사라지고, 서버가 여러 대면 나뉜다.
- 실패했을 때. 기본 설정에서는 까닭이 화면에도 로그에도 나오지 않는다. `org.springframework.security`를 TRACE로 낮춰야 예외가 찍힌다. 근거: `AbstractAuthenticationProcessingFilter#unsuccessfulAuthentication`.
- 사용자가 동의를 거절했을 때의 흐름.
- 로그아웃은 앱의 세션만 끊는다는 것(새 23장으로 잇는다).
- 네이버의 옛 토큰 엔드포인트는 오류도 HTTP 200으로 준다(실습 23). 상태 코드만 보면 성공으로 읽힌다.

### 7. 살릴 것

- 카카오의 토큰 요청이 실패하고 DEBUG 로그로 원인을 찾은 이야기(L216~237과 [블로그 글](/posts/spring/2025-02-13-security)). 실제로 겪은 일이라 이 스터디의 강점이다.
- L241~253 전과 후의 요청 비교 그림(상태 코드만 고친다).
- L263~268 점검표, L206~214 공급자 비교 표.
- L355~383 필터 흐름과 "실패 시 증상" 표(오류 이름을 고친다).
- L132~145 지금 등록된 값을 찍어 보는 코드.

---

## 17장. Keycloak (새 22장)

### 1. 틀린 것

**돌려 보면 실패하는 예제**

- **L269~285 DCR 요청** 글의 요청을 그대로 보내면 403이다. `scope`에 `openid`가 있어 `Allowed Client Scopes` 정책에 걸린다. 초기 토큰이 있어도 같다. `openid`를 빼거나 `scope`를 통째로 빼면 201이다(실습 16).
- **L257** 글: `POST /clients-initial-access`. 맞는 내용: 관리 API인 `/admin/realms/{realm}/clients-initial-access`다. 글의 주소는 404다(실습 16).
- **L258, L312** 글: 초기 토큰은 "1회용"이고, 없으면 등록할 수 없다. 맞는 내용: 쓸 수 있는 횟수는 만들 때 `count`로 정한다. 익명 등록 경로도 따로 있고 정책(Trusted Hosts)이 막는다(실습 16).
- **L264~266, L289~296** `client_id`는 UUID 꼴로 온다. 고치기(PUT)를 하면 `registration_access_token`이 새 값으로 바뀌고 옛 값은 401이 된다(실습 16). 순서도에 "새 토큰을 저장한다"가 빠졌다.
- **L322~344 Spring 설정** 글: SPA용 공개 클라이언트 `spa-frontend`(콜백 `http://localhost:3000/callback`)를 서버 웹 앱에 쓴다. 맞는 내용: 콜백이 달라 400 `Invalid parameter: redirect_uri`로 막힌다(실습 17). 서버 앱용 클라이언트를 따로 만들고 `…/login/oauth2/code/keycloak`을 등록한다. Keycloak과 Spring이 모두 8080을 쓰는 것, 로그인할 사용자를 만드는 단계가 없는 것도 독자를 멈추게 한다.
- **L385~392 컨테이너 주소** 두 해법이 모두 실패한다(실습 19).
  - 첫 해법 `issuer-uri: http://keycloak:8080/...`: `KC_HOSTNAME: localhost`로 띄웠으니 디스커버리의 `issuer`는 `http://localhost:8080/...`다. Spring은 요청한 주소와 다르다며 시작하지 못한다. 넘어가더라도 브라우저는 `keycloak`이라는 이름을 찾지 못한다.
  - 둘째 해법 `KC_HOSTNAME_ADMIN`: 이것은 관리 콘솔의 주소다. 서버끼리 부르는 주소를 따로 두는 설정은 `KC_HOSTNAME`에 전체 주소를 적고 `KC_HOSTNAME_BACKCHANNEL_DYNAMIC=true`를 켜는 것이다. 그러면 `issuer`와 로그인 주소는 그대로이고 토큰, 키, UserInfo 주소만 요청한 호스트를 따라 바뀐다. L392의 설명도 거꾸로다. 토큰의 `iss`와 브라우저가 가는 주소는 같아야 한다.
  - 주의: 그렇게 해도 Spring의 `issuer-uri: http://keycloak:8080/...`은 `issuer`가 달라 여전히 실패한다(소스를 읽은 추론). 독자에게는 브라우저와 컨테이너가 같은 이름으로 부를 수 있는 호스트 이름 하나를 쓰거나, 앱을 컨테이너 밖에서 돌리는 쪽을 권하는 편이 쉽다.
  - 근거: [Keycloak hostname 문서](https://www.keycloak.org/server/hostname), `ClientRegistrations#withProviderConfiguration`.
- **L126** 글: `start-dev`로 만든 데이터는 HTTPS를 켜는 순간 "HTTPS required" 에러를 낸다. 맞는 내용: 거꾸로다. 이 오류는 HTTP로 들어온 요청에 난다. `Require SSL`의 기본값 `external`은 localhost와 사설 주소의 HTTP는 받아 주고 공인 주소에서 온 HTTP는 거절한다(실습 18).

**설정과 사실**

- **L116** 글: 헬스 엔드포인트가 꺼져 있는 것이 `start-dev`의 특징이다. 맞는 내용: `start`에서도 기본으로 꺼져 있다. `start-dev`의 차이는 HTTP를 허용하고, 호스트 이름을 엄격히 보지 않고, 캐시를 한 대 안에서만 쓰고, 테마 캐시를 끄는 것이다. 근거: [Keycloak 설정 문서](https://www.keycloak.org/server/configuration), [헬스 문서](https://www.keycloak.org/observability/health).
- **L121** 글: `KC_HTTPS_CERTIFICATE_FILE`은 "필수". 맞는 내용: 프록시가 TLS를 끝내면 없어도 된다. 쓸 때는 키 파일(`KC_HTTPS_CERTIFICATE_KEY_FILE`)도 함께 준다. 근거: [Keycloak TLS 문서](https://www.keycloak.org/server/enabletls).
- **L123** 글: 운영 권장값이 `token-exchange,admin-fine-grained-authz`. 맞는 내용: 앞의 것은 미리보기로 남은 옛 버전, 뒤의 것은 폐기 예정인 옛 버전이다. 표준 토큰 교환과 관리 권한의 새 버전(v2)은 이미 기본으로 켜져 있다(실습 21).
- **L159** 글: Client가 OAuth 용어의 Client와 "정확히 일치한다". 맞는 내용: Keycloak에서는 토큰을 검증만 하는 API도, SAML 앱도 Client로 등록한다. 바로 아래 L165와도 어긋난다.
- **L221** 글: redirect URI를 "문자 단위 일치"로 검증하고 포트까지 같아야 한다. 맞는 내용: 루프백 주소는 포트가 달라도 받는다(실습 9).
- **L29, L31** 글: Magic Link와 Kakao가 내장이다. 맞는 내용: 둘 다 없다(실습 21). 18장 L186은 Kakao의 프리셋이 없다고 맞게 적었다.
- **L54, L396** 글: Keycloak 17부터 "완전히 전환", 옛 자료의 경계는 14.x, 이미지 태그는 `26.x`. 맞는 내용: 17.0.0에서 Quarkus가 기본이 되고 WildFly 판은 20.0.0에서 없어졌다. 경계는 16 이하다. `26.x`라는 태그는 없다. 근거: [릴리스 노트](https://www.keycloak.org/docs/latest/release_notes/).
- **L112** 글: 로그에 `started in xxx ms`가 뜨고 첫 화면에 "Administration Console" 링크가 보인다. 맞는 내용: 초로 나오고(`started in 12.264s`), 첫 주소는 `/admin/`으로 바로 넘어간다(실습 20).
- **L232, L369** 링크가 엉뚱하다. Implicit은 12장이 아니라 7장에 있고, RP-Initiated Logout은 11장에 설명이 없다.
- **L313~314** 글: 정책의 이름이 "Registration Access Policy", Trusted Hosts는 "출발지 IP 제한". 맞는 내용: 이름은 Client registration policies이고, Trusted Hosts는 요청을 보낸 호스트와 등록하려는 주소의 호스트를 둘 다 본다(실습 16). 근거: [Keycloak 클라이언트 등록 문서](https://www.keycloak.org/securing-apps/client-registration).
- **L383** 글: 어떤 검증에서 떨어졌는지 "로그에 나오므로 디버깅하기 좋다". 맞는 내용: 기본 로그 수준에서는 나오지 않는다. TRACE로 낮춰야 보인다(16장의 6번 항목).

### 2. 낡은 것

- L79 `26.0`: 지금은 26.8.4다.
- L87~88 `KEYCLOAK_ADMIN`: 폐기 예정 경고가 나온다. 지금 이름은 `KC_BOOTSTRAP_ADMIN_USERNAME`과 `KC_BOOTSTRAP_ADMIN_PASSWORD`이고, 이렇게 만든 관리자는 임시 계정이다(실습 20).
- L63 `version: "3.9"`: Compose가 쓰지 않는 값이고 경고가 나온다. 근거: [Docker 문서](https://docs.docker.com/reference/compose-file/version-and-name/).
- L161~166 Access Type: 옛 콘솔의 이름이다. 지금은 `Client authentication` 스위치 하나이고 Bearer-only는 화면에서 없어졌다.
- L205 PKCE 설정의 자리: Advanced 탭이 아니라 Capability config의 `Require PKCE`와 `PKCE Method`다(실습 21).
- L25: 2023년 4월부터 [CNCF 인큐베이팅 프로젝트](https://www.cncf.io/projects/keycloak/)이기도 하다.

### 3. 근거가 없거나 지나치게 단정한 것

- L35 규모가 커지면 유료 서비스로 "옮겨가는 경우가 많지만", Keycloak이 "가장 투명하다": 출처가 없다.
- L301~306 DCR의 쓰임 표: 출처가 없다. 등록 없이 붙는 클라이언트에 DCR을 쓰게 한 규격으로 MCP가 있는데, 그마저 2026-07-28판에서 폐기 예정으로 돌리고 CIMD를 권한다.
- L316 초기 토큰을 HSM이나 Vault에 두는 것이 "관행": 출처가 없다.

### 4. 처음 배우는 사람이 막힐 자리

- **L89** `KC_HOSTNAME`이 왜 필요한지 없다. 토큰의 `iss`와 로그인 주소를 정하는 값이고, 뒤의 컨테이너 문제가 여기서 시작된다.
- **L161~166** Access Type과 Client Authentication이 같은 것을 가리키는 옛 이름과 새 이름이라는 설명이 없다.
- **L198, L213** `Authorization`을 `Off`로 두라는 줄이 OAuth의 인가를 끈다는 말로 읽힌다. Keycloak의 세부 권한 기능(Authorization Services)이다.
- **L202~203** Valid redirect URIs와 Web origins의 차이가 없다. 앞은 코드를 돌려받을 주소, 뒤는 브라우저의 스크립트가 토큰 주소를 부를 수 있는 출처(CORS)다.
- **L30, L58** UMA, Helm Chart, Operator의 뜻이 없다.
- **L132~151 관계도** 화살표가 많아 처음 보는 사람은 읽는 순서를 모른다. Realm 안에 앱, 사람, 역할이 있다는 이야기를 먼저 한다.

### 5. 다른 장과 겹치거나 어긋나는 것

- Realm, Client, User, Role 설명은 Keycloak 스터디와 통째로 겹친다. 지침대로 이 장은 손으로 띄워 앱을 붙이는 만큼만 다룬다.
- Keycloak 스터디와 어긋나는 곳: Bearer-only는 Keycloak 4장 L543이 맞다(이 장 L165가 틀림). WildFly는 Keycloak 1장 L186이 맞다. PKCE 강제가 기본이라는 Keycloak 4장 L76은 틀렸다(실습 6). 토큰 교환을 기능 플래그로 켠다는 Keycloak 9장 L184도 v2에는 맞지 않는다(실습 21).
- 이미지 버전이 이 장 `26.0`, Keycloak 1장 L184 `26.1`, 실습 26.8.4로 다르다.

### 6. 빠진 것

- 사용자를 만들고 처음 로그인하는 단계.
- 액세스 토큰의 `aud`. 매퍼를 두지 않으면 `account`만 들어 있고 우리 API는 없다(실습 2). 새 16장 1절, 20장의 `aud` 검증과 이어 준다.
- `Valid post logout redirect URIs`. L359의 로그아웃이 되려면 필요하고, 비워 두면 redirect URI 목록을 쓴다(실습 21).
- 등록 없이 주소로 대신하는 CIMD가 나오고 있다는 예고 한 문장.

### 7. 살릴 것

- L39~50 앱에게는 인가 서버, 사용자에게는 모든 로그인의 관문이라는 두 시선과 위치 그림.
- L188~230 SPA용과 서버용 설정 표, 쓰임마다 켤 흐름을 모은 표.
- L250~267 DCR 순서도(주소와 토큰이 바뀌는 것을 고친다).
- L346 `issuer-uri` 한 줄이면 나머지를 읽어 온다는 연결.
- L352~367 로그아웃 핸들러, L373~381 ID 토큰 검증 표.
- L385~387 "컨테이너 안의 localhost는 자기 자신"이라는 이야기. 해법만 고치면 독자에게 꼭 필요하다.

---

## 18장. SSO와 Federation (새 23장, 24장)

### 1. 틀린 것

- **L316** 글: 네이티브 앱은 "백채널 로그아웃 구현이 선택이 아닌 필수". 맞는 내용: 백채널은 인가 서버가 앱의 서버 주소로 POST하는 방식이라, 휴대폰에 설치된 앱에는 보낼 곳이 없다. 앱은 다음 갱신이 실패하는 것으로 알거나(실습 15에서 로그아웃 뒤 리프레시 토큰은 400), 앱의 백엔드가 대신 받아 알린다. 규격도 네이티브 앱까지 로그아웃할 수 있는지는 구현마다 다르다고 적는다. 근거: [Back-Channel Logout 4절](https://openid.net/specs/openid-connect-backchannel-1_0.html#ImplementationConsiderations).
- **L271** 글: "RP가 발급한 Access Token". 맞는 내용: 인가 서버가 발급하고 RP가 들고 있다.
- **L315** 글: "RP가 토큰 검증에 로컬 JWT 파싱만 쓰면 폐기가 반영되지 않는다". 맞는 내용: 액세스 토큰을 검증하는 쪽은 자원 서버다. "파싱"도 서명과 만료를 확인하는 검증으로 고친다.
- **L277, L279~297 프론트채널** 글: 앱의 로그아웃 주소를 "순차 호출"하고, 다 끝나면 Keycloak에 알린다(L295). 맞는 내용: 한 화면에 iframe을 한꺼번에 넣는다. 완료를 Keycloak에 알리는 요청은 없다. 화면 안의 스크립트가 페이지가 다 열리면 돌아갈 주소로 옮길 뿐이다(실습 15). 그래서 실패해도 Keycloak은 모른다.
- **L88** 글: 네이티브 앱은 `SFSafariViewController`로 같은 브라우저를 쓴다. 맞는 내용: 이것은 Safari와 로그인 상태를 나누지 않는다. Apple은 Safari와 데이터를 나누려면 `ASWebAuthenticationSession`을 쓰라고 한다. 근거: [Apple 문서](https://developer.apple.com/documentation/safariservices/sfsafariviewcontroller).
- **L90** 글: Safari의 ITP나 "Chrome의 CHIPS 같은 정책"이 바뀌어도 SSO가 되는 까닭은 쿠키가 AS 도메인에만 저장되기 때문이다. 맞는 내용: CHIPS는 막는 정책이 아니라 사이트마다 나뉜 쿠키를 만드는 속성(`Partitioned`)이다. SSO가 영향을 받지 않는 까닭은 저장된 곳이 아니라 이동 방식이다. 주소창이 인가 서버로 옮겨 가므로 그 쿠키가 퍼스트파티로 실린다.
- **L62~76 그림** 서비스 B와 C에서 코드를 토큰으로 바꾸는 단계가 빠졌다(A에만 있다). 로그인 화면만 생략될 뿐 나머지는 똑같다는 것이 이 그림의 요점이다.
- **L118~135 그림, L106** 서비스와 IdP가 직접 주고받는 것처럼 그렸다. SAML의 요청과 응답도, OIDC의 인가 요청과 코드도 브라우저를 거친다. L106의 OIDC 전송에는 토큰을 받는 서버끼리의 POST가 빠졌다. 근거: [SAML 바인딩 규격](https://docs.oasis-open.org/security/saml/v2.0/saml-bindings-2.0-os.pdf)의 HTTP Redirect와 HTTP POST.
- **L112** 글: SAML 메타데이터 주소는 `/.../saml/metadata`. 맞는 내용: SAML은 경로를 정하지 않는다. Keycloak은 `/realms/{realm}/protocol/saml/descriptor`다(실습 21).
- **L183** 내장 공급자 목록에 Instagram과 `openshift-v3`이 있다. 앞의 것은 폐기 예정으로 꺼져 있고 뒤의 것은 없어졌다(실습 21).
- **L190~197 처음 연동할 때의 흐름** 글: 네 단계가 한 줄로 이어지고, 본인 확인은 비밀번호나 OTP다. 맞는 내용: 이메일이 겹치면 연결할지 묻고, 이메일로 받은 링크나 다시 로그인하기 가운데 하나로 확인하고, 2단계 인증이 걸려 있으면 그것도 거친다(실습 21). 근거: [Keycloak 문서](https://www.keycloak.org/docs/latest/server_admin/#_identity_broker_first_login).
- **L255** 글: UNSYNCED는 "초기 1회만 읽고 이후 로컬 관리". 맞는 내용: 고친 내용을 LDAP이 아니라 Keycloak의 DB에만 저장한다는 뜻이다. Keycloak 스터디 13장 L144가 맞다. 근거: [Keycloak 문서](https://www.keycloak.org/docs/latest/server_admin/#_ldap).
- **L242** 연결 주소의 첫 예시가 암호화하지 않은 `ldap://…:389`다. Keycloak 스터디 13장 L118은 "평문 389는 절대 쓰지 않는다"고 적었다.
- **L321** 글: `backchannel_logout_session_required`를 "`true`로 받는다". 맞는 내용: 서버가 주는 값이 아니라 앱을 등록할 때 "로그아웃 토큰에 `sid`를 꼭 넣어 달라"고 요구하는 값이다. 근거: [Back-Channel Logout 2.2](https://openid.net/specs/openid-connect-backchannel-1_0.html#BCRegistration).

### 2. 낡은 것

- L299 "제3자 쿠키 차단": Safari와 Firefox의 이야기다. Chrome은 막지 않는다(14장 항목).
- L303 "2022": 최종판은 2022년 9월이지만 2023년 12월 정오표에서 `exp`가 필수가 되었다. 옛 구현이 보내는 로그아웃 토큰에는 없을 수 있다.

### 3. 근거가 없거나 지나치게 단정한 것

- L25 대기업이 "30~50개의 SaaS를 쓴다": 출처가 없다. [Okta의 2025년 보고](https://www.okta.com/newsroom/articles/businesses-at-work-2025/)는 회사마다 평균 101개라고 밝혔다.
- L311 프론트채널은 "대부분 RP", 백채널은 "비교적 최근 RP만": 출처가 없다. Spring Security는 6.2부터 백채널 로그아웃을 지원한다.
- L259 "사내 인트라넷용 SSO에서 자주 쓰는 구성": 출처가 없다.

### 4. 처음 배우는 사람이 막힐 자리

- **L92~137** SAML의 SP와 IdP가 OIDC의 RP와 OP에 해당한다는 대응표가 먼저 필요하다. Assertion, binding, XML-DSIG, SOAP도 뜻 없이 나온다.
- **L150~152, L211~224** Brokering, Federation, User Federation의 관계가 이 장에서 가장 헷갈린다. 브로커링은 로그인을 다른 IdP에 맡기는 것이고, User Federation은 LDAP의 사용자를 자기 사용자처럼 쓰는 Keycloak의 기능 이름이라고 먼저 나눈다.
- **L237~247** DN과 Bind는 LDAP을 처음 보는 사람에게 암호다. "사용자가 들어 있는 폴더의 주소", "서비스 계정으로 로그인하기"로 푼다.
- **L257~259** Kerberos와 SPNEGO가 한 문단에 나온다. 이름과 쓰임만 두고 Keycloak 스터디로 넘긴다.
- **L261~273** 끊을 것이 셋(앱의 세션, 인가 서버의 세션, 이미 나간 토큰)이라는 그림이 먼저 필요하다. 지침의 공유 결정 10.
- **L90, L327** ITP와 step-up의 뜻이 없다.

### 5. 다른 장과 겹치거나 어긋나는 것

- Keycloak 스터디 13장(LDAP), 14장(브로커링), 9장(SAML)과 크게 겹친다. 새 24장은 개념만 두고 설정은 그쪽에 맡긴다.
- 카카오가 내장이라는 17장 L31과 내장이 아니라는 이 장 L186이 어긋난다. 이 장이 맞다.

### 6. 빠진 것

- 앱에서 시작하는 로그아웃(RP-Initiated)의 실제 모습. `id_token_hint`가 없으면 확인 화면이 뜨고, 등록하지 않은 `post_logout_redirect_uri`는 400이다(실습 15).
- 로그아웃 토큰의 실제 모양과 받는 쪽이 볼 것(`events`, `sid`, `nonce`가 있으면 거절, 2분의 수명, 실습 15).
- `prompt=login`, `prompt=none`, `max_age`(실습 14).
- 앱에서만 로그아웃하면 다음 클릭에 비밀번호 없이 바로 다시 들어가는 까닭.
- 이메일이 같다고 계정을 자동으로 잇는 위험.
- 브로커 하나를 여러 앱이 함께 쓸 때 한 앱에서 한 동의가 다른 앱에도 통하는 문제. 근거: [보강 초안 2.4절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-security-topics-update-03#section-2.4).

### 7. 살릴 것

- L27~34 SSO가 필요한 까닭 표, L38 SSO의 비밀이 인가 서버의 세션에 있다는 설명.
- L42~79 세 서비스 순서도(B와 C의 교환을 더한다).
- L87~90 서드파티 쿠키를 막아도 SSO가 되는 이야기(까닭을 고친다).
- L101~114, L139~148 SAML과 OIDC를 견주는 표와 고르는 표.
- L169~174 브로커링의 두 이점. "공급자마다 다른 점을 한곳에서 흡수한다"는 새 21장과 이어진다.
- L217~224 브로커링과 User Federation을 견주는 표, L249~255 Edit Mode 표(UNSYNCED만 고친다).
- L305~310 프론트채널과 백채널을 견주는 표.
- L324 "무엇을 끊고 무엇을 끊지 못하는지" 밝히라는 조언, L326~328 경고 상자.

---

## 19장. 관찰성과 감사 (새 25장)

### 1. 틀린 것

- **L84~90, L334** 글: 발급, 여러 API 호출, 갱신, 폐기를 같은 `jti`로 묶는다. 맞는 내용: `jti`는 토큰 하나의 번호다. 액세스 토큰, 리프레시 토큰, ID 토큰의 `jti`가 서로 다르고 갱신할 때마다 새 값이 된다. 한 로그인을 끝까지 잇는 값은 세션 번호(`sid`)이고, 갱신의 앞뒤는 Keycloak 이벤트의 `refresh_token_id`와 `updated_refresh_token_id`로 잇는다(실습 2, 22).
- **L92~103 그림** 한 토큰의 `aud`가 API 둘로 바뀌고(L98~99), 아무도 기록하지 않는 만료가 이벤트로 있고(L101), 액세스 토큰의 `jti`로 갱신을 적었고(L102), 수명이 40분이다.
- **L69** 글: RFC 6819 5.1.6절이 이 목록을 공식 권고로 명시한다. 맞는 내용: 5.1.6절은 액세스 토큰을 다루는 절이고, 기록으로 새는 위협은 4.6.7절이다. 표의 여섯 항목을 그대로 적은 조항은 없다. 근거: [RFC 6819 4.6.7절](https://www.rfc-editor.org/rfc/rfc6819.html#section-4.6.7).
- **L225, L229, L336** 글: 전자금융감독규정이 5년을 정한다. 맞는 내용: 5년은 전자금융거래법 시행령 제12조(거래 기록과 그 접속 기록)에서 나온다. 감독규정 제13조의 가동 기록은 1년 이상이다. 둘을 나눠야 "모든 로그를 5년"이라는 오해가 없다. 근거: [전자금융거래법 시행령](https://www.law.go.kr/법령/전자금융거래법시행령). 감독규정은 위키문헌에 실린 제2025-4호를 읽었고, 지금의 조문은 아래 "확인 필요"를 본다.
- **L227, L231~237** 글: 매핑 표를 지우면 "원복 불가한 상태가 됨(가명처리)". 맞는 내용: 가명처리한 자료는 여전히 개인정보다. 되돌릴 수 없게 한 것은 익명처리라고 부른다. 매핑 표를 지워도 IP와 기기 정보가 남아 있으면 익명이라고 단정할 수 없다. 근거: [GDPR 전문 26항](https://gdpr-info.eu/recitals/no-26/).
- **L313~317 PromQL** `count(refresh_reuse_detected_total)`은 일어난 횟수가 아니라 시계열의 개수를 센다. 횟수는 `increase(…[5m])`이다. `histogram_quantile`에는 `rate(…_bucket[5m])`을 넣어야 한다. L314의 비율은 누적값끼리 나눠서 서버를 켠 뒤 전체의 비율이 된다. 근거: [Prometheus 함수 문서](https://prometheus.io/docs/prometheus/latest/querying/functions/).
- **L130** 글: 비밀번호 대입은 `invalid_grant`가 이어지는 것으로 본다. 맞는 내용: 로그인 화면에서 틀린 비밀번호는 `LOGIN_ERROR`와 `invalid_user_credentials`로 남는다. `invalid_grant`가 몰리는 것은 코드나 리프레시 토큰 쪽의 신호다(실습 22).
- **L160~181 SQL** 글: `user_id`와 `client_id`가 같은 줄을 모두 폐기한다. 맞는 내용: 같은 사람이 다른 기기에서 따로 로그인한 것까지 끊는다(실습 24). 13장은 같은 family만 끊는다고 했다. 표에 family(또는 세션) 열이 있어야 한다.
- **L299, L305** 글: 관리 콘솔에서 이벤트를 고르면 남는다. 맞는 내용: 저장은 기본으로 꺼져 있고, 켜도 `REFRESH_TOKEN`과 `REFRESH_TOKEN_ERROR`는 기본 목록에 없다. 이 장이 "가장 중요한 시그널"이라고 부른 것이 기본 설정에서는 남지 않는다(실습 22).
- **L291** 글: 기본 리스너는 `jboss-logging`. 맞는 내용: `email`도 있다(실습 22).
- **L301** 글: `REVOKE_GRANT`는 "동의 철회". 맞는 내용: 폐기 엔드포인트(`/revoke`)를 부를 때도 이 이벤트가 남는다(실습 22).
- **L126, L132** "다중 지역 동시 로그인"과 "Impossible Travel"은 같은 신호인데 대응이 다르다. 하나로 합친다.

### 2. 낡은 것

- L311~317의 지표 이름이 Keycloak에 없다. `KC_EVENT_METRICS_USER_ENABLED=true`로 켜면 `keycloak_user_events_total{event="login",error="…",realm="…"}` 꼴로 나온다(실습 22). Keycloak 스터디 24장 L184~192의 `keycloak_logins_total`도 지금의 이름이 아니다. 근거: [Keycloak 이벤트 지표 문서](https://www.keycloak.org/observability/event-metrics).
- L259~283 구성도: Keycloak은 26.1.0부터 OpenTelemetry로 트레이스를 직접 내보낸다. 리스너를 만들지 않아도 되는 부분이 생겼다.

### 3. 근거가 없거나 지나치게 단정한 것

- L21 로그가 "유일한 반박 자료", L187 위치의 오차 "±50km", L224 보존 기간 90일과 1년, L253 "개발자는 운영 로그에 접근하지 않는다", L337 이 구성이 "표준적": 출처가 없다.
- L320~326 임계값(1분에 10회, 평시의 5배): 출처가 없다. "우리 서비스의 평소 값을 먼저 재고 정한다"로 바꾼다.
- L226 PCI DSS의 12개월과 3개월은 맞다(10.5.1).
- 확인 필요: 개인정보의 안전성 확보조치 기준의 접속 기록 보관(1년, 5만 명 이상이면 2년 등)은 2026-07-01에 고친 원문을 확인하지 못했다. 전자금융감독규정도 2026-07-15부터 시행하는 원문을 확인해야 한다. 법 조문은 글을 올리기 전에 [국가법령정보센터](https://www.law.go.kr/)에서 다시 본다.

### 4. 처음 배우는 사람이 막힐 자리

- **장 전체** 표 여섯 개가 이어서 나온다. 로그 한 줄(진짜 이벤트)과 사고 하나를 따라가는 이야기가 먼저 와야 표가 읽힌다. 실습 22의 `REFRESH_TOKEN_ERROR` 한 줄이 좋은 시작이다.
- **L105, L120, L243~251, L272, L316** OpenTelemetry, UEBA, hot/warm/cold, SIEM, `histogram_quantile`이 풀이 없이 나온다.
- **L111~116** `jti`가 겹치면 왜 재사용인지 과정이 없다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 재사용 감지가 13장과 겹치고 저장 표와 폐기 범위가 다르다. 새 25장은 "그 일이 기록에 어떻게 남나"만 다룬다.
- L64의 코드 수명 10분이 15장 L268과 다르다.
- 이벤트 저장, 지표, 변조 방지는 Keycloak 스터디 24장과 겹친다. 도구 쪽은 관측성 스터디로 넘긴다.

### 6. 빠진 것

- 실제 이벤트 예(실습 22).
- 한국의 접속 기록 보관 의무(위의 "확인 필요"와 함께).
- 서로 부딪히는 요구. L203은 IP를 가리라고 하고 L126과 L132는 IP로 이상을 찾는다. 원본은 짧게, 가린 값은 길게 두는 식으로 풀어 준다(추론).
- 로그를 고치거나 지우지 못하게 하는 방법. Keycloak 스터디 24장 4절에 있으니 링크한다.
- 보안 이벤트를 다른 서비스에 알리는 규격(CAEP, Shared Signals)은 한 문장.

### 7. 살릴 것

- L25~36 남길 이벤트 표, L40~54 공통 필드 표.
- L58~67 남기지 말 것 표(코드의 수명만 고친다). 이 장의 핵심이다.
- L111~116 질문과 필드의 짝, L122~133 신호 표, L137~154 판단 그림.
- L183~189 Impossible Travel이 자주 틀리는 까닭과 "바로 막지 말고 다시 확인하기".
- L207~218 가리기 규칙, L235~237 매핑 표만 지우는 방법(이름은 고친다).
- L329 "로그 설계는 사고 이전에 끝나야 한다".

---

## 20장. OAuth의 미래 (새 26장, 27장, 28장)

### 1. 틀린 것

- **L31, L38~40, L136, L335** 글: 금액이나 받는 사람 같은 의도를 "표현할 표준 장치가 없다". 맞는 내용: 2023년 5월에 나온 RFC 9396(RAR)의 `authorization_details`가 이 일을 한다. 규격의 머리말에 나오는 첫 예가 금액과 받는 사람이 든 결제(`payment_initiation`)다. GNAP을 배워야 할 까닭으로 쓴 단락이라 1~2절의 논리가 함께 무너진다. 근거: [RFC 9396 1절](https://www.rfc-editor.org/rfc/rfc9396.html#section-1), [2절](https://www.rfc-editor.org/rfc/rfc9396.html#section-2).
- **L170, L371** 글: Passkey는 "WebAuthn 크리덴셜 + 디바이스 간 동기화". 맞는 내용: 사용자 이름을 묻지 않고 찾을 수 있게 저장된 FIDO 자격 증명이 Passkey이고, 동기화하는 것과 기기에 묶인 것이 둘 다 있다. 근거: [passkeys.dev 용어](https://passkeys.dev/docs/reference/terms/).
- **L179** 글: 개인 키는 "디바이스를 절대 떠나지 않는다". 맞는 내용: 같은 장 L231의 동기화와 모순이다. 동기화 Passkey는 암호화된 채 다른 기기로 옮겨진다. 지켜지는 것은 "로그인하는 사이트에는 보내지 않는다"이다.
- **L178, L210** 글: Challenge를 개인 키로 서명한다. 맞는 내용: 서명하는 것은 인증기 자료(`authenticatorData`)와 `clientDataJSON`의 해시를 이은 값이다. 뒤의 것에 challenge와 함께 지금 사이트의 주소가 들어 있어서, 가짜 사이트에서 받은 서명이 통하지 않는다. 피싱에 강한 까닭이 여기 있으므로 빠뜨리면 안 된다. 근거: [WebAuthn Level 3](https://www.w3.org/TR/webauthn-3/#sctn-op-get-assertion).
- **L260, L279, L285** 글: `amr = ["hwk","user_verified"]`, `hwk`는 Passkey를 포함한다. 맞는 내용: `user_verified`는 등록된 값이 아니다. `user`(사용자가 있음), `pin`, `fpt`, `face` 등이 있다. `hwk`는 하드웨어가 지키는 키라는 뜻이라 동기화 Passkey에는 맞지 않을 수 있다. 피싱에 강한 인증을 알리는 `acr` 값으로는 OpenID의 [EAP ACR Values 1.0](https://openid.net/specs/openid-connect-eap-acr-values-1_0.html)이 `phr`과 `phrh`를 정했다. 근거: [RFC 8176 2절](https://www.rfc-editor.org/rfc/rfc8176.html#section-2), [IANA 등록부](https://www.iana.org/assignments/authentication-method-reference-values/).
- **L260, L292** 글: `urn:mace:incommon:iap:silver`, `…:gold`. 맞는 내용: silver는 OIDC Core의 예시에 나오는 값이고, 그것을 정한 InCommon의 보증 프로그램은 2021년에 문을 닫았다(InCommon의 종료 안내). gold라는 등급은 찾지 못했다. `acr` 값은 인가 서버와 앱이 정한다.
- **L287~295** 글: `acr_values`를 보내면 인가 서버가 Passkey 재인증을 요구한다. 맞는 내용: `acr_values`는 희망 사항이라 맞추지 못해도 로그인은 성공한다. 실습에서 `acr_values=gold`를 보내자 화면 없이 코드가 왔고 `acr`은 `0`이었다(실습 14). 그래서 앱이 돌아온 `acr`을 확인해야 한다. 꼭 필요하면 `claims`로 필수라고 적고, 그때는 맞추지 못하면 로그인이 실패한다(실습 26). API가 요구할 때는 RFC 9470이다. 근거: [OIDC Core 5.5.1.1](https://openid.net/specs/openid-connect-core-1_0.html#acrSemantics), [RFC 9470 3절](https://www.rfc-editor.org/rfc/rfc9470.html#section-3).
- **L147, L151, L366** 글: GNAP은 "OAuth 2.0 토큰과 공존 가능"하고, IETF의 공식 기록이 "OAuth 2.0을 대체하는 것이 목적이 아니라 …"라고 밝힌다. "GNAP이 OAuth 3.0으로 명명되든". 맞는 내용: 따옴표 안의 문장은 RFC 9635에서 찾을 수 없다. 규격은 GNAP이 OAuth 2.0의 확장이 아니며 직접 호환되게 만들지 않았다고 적는다. 근거: [RFC 9635 1절](https://www.rfc-editor.org/rfc/rfc9635.html#section-1).
- **L105~134 요청 예시** JSON 블록 안에 `POST /tx` 줄이 있다. 키(`jwk`)에 반드시 있어야 하는 `alg`가 없고, 키를 가졌음을 보이는 서명 헤더도 없다. 근거: [RFC 9635 7.1절](https://www.rfc-editor.org/rfc/rfc9635.html#section-7.1), [7.3.1절](https://www.rfc-editor.org/rfc/rfc9635.html#section-7.3.1).
- **L36** 글: "redirect_uri의 길이 제한". 맞는 내용: 규격에 그런 제한은 없다. 규격이 드는 문제는 요청 주소 전체의 길이와, 파라미터가 브라우저를 지나며 바뀌거나 드러날 수 있다는 것이다. 근거: [RFC 9126 1절](https://www.rfc-editor.org/rfc/rfc9126.html#section-1).
- **L327** 글: Remix를 지금의 예로 들고, BFF가 2020년대 초까지 "권장 사항"이었다고 한다. 맞는 내용: Remix는 2024년 11월 [React Router 7](https://remix.run/blog/react-router-v7)로 합쳐졌다. BFF가 규격의 권고가 된 것은 오히려 2026년 RFC 10017이다.

### 2. 낡은 것

- L59 GNAP이 "차세대 후보": 작업 그룹은 RFC 9635(2024-10)와 9767(2025-04)을 내고 [닫혔다](https://datatracker.ietf.org/wg/gnap/about/). 확인한 실제 쓰임은 Interledger의 [Open Payments](https://openpayments.dev/concepts/auth/)다.
- L235 CTAP 2.2: 지금은 [2.3](https://developers.yubico.com/CTAP/CTAP2.3.html)(2026-02-26)이다. WebAuthn Level 3은 2026-08-25에 W3C 권고안이 되었다.
- L331 EU 지갑이 "추진 중": 회원국이 내놓아야 하는 기한이 2026-12-24다. 9월 보도는 27개국 가운데 24개국이 늦을 것이라고 전했다([Euronews](https://www.euronews.com/2026/09/16/eu-digital-wallet-24-of-27-members-will-miss-the-deadline)). OID4VP 1.0(2025-07)과 OID4VCI 1.0(2025-09)은 최종판이 나왔다.
- L335 "Anthropic의 MCP": 2025년 12월 Linux Foundation 아래의 Agentic AI Foundation으로 [넘어갔다](https://blog.modelcontextprotocol.io/posts/2025-12-09-mcp-joins-agentic-ai-foundation/). 인가 규격의 최신판(2026-07-28)은 OAuth 2.1, RFC 9728, RFC 8707, CIMD를 쓴다. GNAP은 쓰지 않는다. 그래서 L335와 그림 L348의 "GNAP이 AI 에이전트 위임에 대응한다"는 실제와 다르다. 근거: [MCP 인가 규격](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization).

### 3. 근거가 없거나 지나치게 단정한 것

- L297~309 연도별 로드맵, L317 DPoP와 mTLS가 "5년 내 기본값", L337~355 지도와 "3~7년 후": 출처 없는 전망이다. 새 글은 지금 확인되는 것만 적고 나머지는 "무엇을 지켜볼까"로 돌린다.
- L309 "브라우저·OS 레벨 지원이 완료되었다": [passkeys.dev의 표](https://passkeys.dev/device-support/)에서 Windows 자체의 동기화는 아직 계획 단계다.
- L25 그랜트가 "10개 이상": 세어 보면 넘지만(기본 넷과 리프레시, 기기, JWT, SAML, 토큰 교환, CIBA, UMA) 글에는 여덟 개만 나온다.

### 4. 처음 배우는 사람이 막힐 자리

- **L183~215와 L241~262의 RP** 이름이 같은데 가리키는 것이 다르다. WebAuthn의 RP는 로그인을 받는 사이트이고 OIDC의 RP는 앱이다. 둘을 함께 쓰면 WebAuthn의 RP는 인가 서버다. 이 말을 하지 않으면 두 그림을 이을 수 없다.
- **L183~215** `rpId`, `allowCredentials`, attestation, Secure Enclave가 한꺼번에 나온다. attestation은 인증기의 종류를 증명하는 자료이고 보통은 요구하지 않는다는 말이 없다.
- **L40** PSD2, FAPI, CIBA가 뜻 없이 이어진다.
- **L70, L121** `httpsig`가 HTTP 요청에 서명하는 방법(RFC 9421)이라는 설명이 없다.
- **L270** `loa2` 같은 `acr` 값을 누가 정하는지 없다.
- **L329~331** SSI, DID, VC, eIDAS, OID4VC가 세 문장에 몰려 있다.

### 5. 다른 장과 겹치거나 어긋나는 것

- Passkey의 정의: Keycloak 스터디 5장 L220~223도 동기화를 Passkey의 특징으로 적었다. 12장 L86은 동기화하는 것과 기기에 묶인 것을 모두 포함한다고 맞게 적었다.
- 소유 증명 토큰(L315~323)은 13장, BFF(L325~327)는 14장, 단계 올리기는 18장 L327과 이어진다. 새 글은 26장 5절이 단계 올리기를 갖는다.

### 6. 빠진 것

- PAR, RAR, FAPI 2.0이 이름만 나온다. 실습 서버가 PAR을 지원하므로 실제로 보일 수 있다.
- 자원 서버 메타데이터(RFC 9728)와 CIMD. MCP를 설명하려면 필요하다.
- NIST의 판단: 동기화 Passkey는 AAL2까지, AAL3에는 쓸 수 없다. 근거: [SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html).
- 자동 완성으로 로그인하는 화면, 기기를 잃었을 때의 복구.
- Passkey를 써도 동의 화면 속이기는 막지 못한다는 것. 근거: [OAuth 2.1 초안 7.9절](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-7.9).

### 7. 살릴 것

- L174~179 비밀번호와 정반대라는 설명, L181~215 등록과 로그인 순서도.
- L219~227 비밀번호와 견주는 표와, 서버와 나누는 비밀이 없다는 한 문장.
- L233~235 QR과 블루투스로 휴대폰의 Passkey를 쓰는 이야기.
- L239 OIDC와 Passkey는 경쟁이 아니라 보완 관계라는 설명.
- L264~285 `acr`과 `amr` 표(값을 고친다), L287~295 중요한 일 앞에서 다시 확인하기.
- L23~32 그랜트가 늘어난 사정.
- L357~374 결산과 마지막 원칙 "비밀은 적게, 권한은 작게, 위임은 취소 가능하게". 새 29장의 마무리로 쓴다.

---

## README

- L12 "비개발자"부터 "시니어 백엔드"까지라는 독자 설정이 지침(개발 경험은 있지만 이 분야는 처음)과 다르다.
- L77 링크한 OIDC 글의 138번째 줄이 ID 토큰을 "사용자를 대신하여 보호된 리소스에 접근하는 데 사용"한다고 설명한다. 지침의 공유 결정 4(ID 토큰은 API에 보내지 않는다)와 반대다. 링크할 때 한마디 덧붙이거나 그 글을 고친다.
- L80 "CH13의 RTR 실제 구현"은 글의 내용과 다르다(13장 L54 항목).
- L14~40 장 사이의 관계 그림은 새 목차로 다시 그려야 한다.

---

## 실습으로 확인한 것

서버는 Keycloak 26.8.4, Realm은 `saessak-rv2`(realm.py가 만드는 새싹농장과 같다)다. 응답의 문구는 그대로 옮겼다.

1. **UserInfo와 `openid`** `openid`를 요청한 토큰은 200과 `sub`, `name`, `preferred_username`, `given_name`, `family_name`, `email`, `email_verified`를 준다. 빼고 받은 토큰은 ID 토큰이 없고, UserInfo는 403 `error="insufficient_scope", error_description="Missing openid scope"`다.
2. **토큰 안의 값과 갱신** 액세스 토큰과 ID 토큰의 수명은 둘 다 300초다. 갱신하면 ID 토큰도 새로 온다(`auth_time`은 그대로, `nonce` 없음). 세 토큰의 `jti`는 서로 다르고 갱신마다 바뀌며, `sid`는 바뀌지 않는다. 비밀번호로 로그인하면 `acr=1`, 이미 로그인된 상태로 지나가면 `acr=0`, `amr`은 없다. 스코프를 `openid`만 요청한 액세스 토큰의 `aud`는 `account`이고, 매퍼가 있는 `fields.read`를 함께 요청하면 `["farm-api","account"]`가 된다. ID 토큰의 `aud`는 `farm-web`이다.
3. **메타데이터 주소와 값** `oauth-authorization-server`는 Google과 GitLab이 200, Microsoft, 카카오, 네이버, LINE이 404, Apple이 302였다. Keycloak은 issuer 뒤에 붙인 두 주소와 `/.well-known/oauth-authorization-server/realms/…`에 모두 답하고, OIDC 응답의 필드는 56개다. `subject_types_supported`는 카카오, 네이버, Apple, LINE이 `pairwise`, Google이 `public`이다. 카카오와 네이버의 클라이언트 인증 방법에는 Basic이 없다(`client_secret_post`, 네이버는 `none`도). Google과 Keycloak은 PKCE에 `plain`과 `S256`을 모두 알린다. 카카오의 JWKS에는 키가 둘 있고, Keycloak의 JWKS에는 `use: enc`인 키가 섞여 있다.
4. **`claims` 파라미터** Keycloak은 `claims_parameter_supported: true`라고 알리지만 `{"id_token":{"email":{"essential":true}}}`는 따르지 않았다(ID 토큰에 이메일 없음). `scope=email`이면 들어온다. `acr` 요청은 따른다(26번).
5. **키 교체** 우선순위가 낮은 키를 더하면 JWKS에만 나타나고 서명은 옛 키가 한다. 우선순위가 높은 키를 더하면 곧바로 새 키로 서명한다. 옛 키의 토큰은 그 키가 목록에 있는 동안 통하고, 키를 지우면 401이 된다.
6. **PKCE 교환** verifier가 없으면 400 `PKCE code verifier not specified`, 틀리면 `PKCE verification failed: Code mismatch`다. 틀린 뒤에는 맞는 값을 내도 `Code not valid`다. 공격자의 코드에 피해자의 verifier(로그인 CSRF), 훔친 피해자의 코드에 공격자의 verifier(코드 주입), challenge 없이 받은 코드에 verifier(다운그레이드)는 모두 400이다. PKCE를 강제하지 않은 `farm-web`은 PKCE 없이도 200이고, 강제한 `farm-app`은 `Missing parameter: code_challenge_method`로 거절된다.
7. **`code_challenge_method`를 빼면** `plain`으로 다룬다. challenge와 verifier가 같으면 200이다. S256을 강제한 클라이언트에 `plain`을 보내면 `invalid_request`다.
8. **공격자가 만든 인가 요청** 콜백을 느슨하게 등록한 공개 클라이언트(`http://127.0.0.1/*`)에 공격자가 자기 challenge와 자기 주소를 넣어 요청하면, 코드가 공격자에게 가고 자기 verifier로 토큰까지 받는다(200).
9. **`redirect_uri` 비교** 끝 슬래시, 대소문자, `%63` 인코딩이 다르면 모두 400 `Invalid parameter: redirect_uri`다. `127.0.0.1`과 `localhost`는 포트만 다르면 받아 주고 경로가 다르면 400이다.
10. **속임수 주소** 파이썬 `urllib`과 WHATWG URL(Node)로 호스트를 읽었다. `https://app.example.com/callback@attacker.com/xyz`는 둘 다 `app.example.com`, `https://app.example.com@attacker.com/callback`은 둘 다 `attacker.com`이다. `https://attacker.com\@app.example.com/callback`은 파이썬이 `app.example.com`, WHATWG가 `attacker.com`으로 갈렸다.
11. **12장의 코드** 규격 부록의 verifier로 부록의 challenge가 나온다. JavaScript 코드는 Node 20과 26에서 되고 18.20.8에서는 `crypto is not defined`다.
12. **DPoP** 응답은 `token_type: DPoP`, 토큰의 `cnf.jkt`는 RFC 7638 지문과 같다. Bearer로 내기, 증명 없음, 다른 키, `ath` 없음, `htm` 다름, `htu` 다름, 같은 증명 두 번, 10분 전 `iat`은 모두 401이다. 공개 클라이언트(`farm-app`)는 증명 없이 갱신하면 400 `DPoP proof is missing`, 다른 키면 `DPoP confirmation doesn't match DPoP proof`다. 기밀 클라이언트(`farm-web`)는 증명 없이도 갱신되고 그때 Bearer 토큰이 나온다. 증명의 길이는 587자, 만드는 시간은 0.02~0.04ms, 확인은 0.04~0.14ms였다(노트북, Node 26, 다른 작업과 함께).
13. **리프레시 토큰 교체** 기본은 꺼져 있어 같은 토큰을 여러 번 쓸 수 있다. 켜고(재사용 0회) 옛 토큰을 다시 내면 400 `Maximum allowed refresh token reuse exceeded`이고, 그 뒤 정상 토큰도 400 `Session doesn't have required client`, 액세스 토큰은 UserInfo에서 401이 된다. 기본 수명은 코드 60초, 액세스 토큰 300초, 세션은 30분 동안 쓰지 않거나 10시간이 지나면 끝난다.
14. **SSO와 다시 묻기** 같은 브라우저의 둘째 앱은 비밀번호 화면 없이 코드를 받고 `sid`가 같다. `prompt=none`은 세션이 있으면 성공, 없으면 `error=login_required`다. `prompt=login`과 `max_age=0`은 비밀번호를 다시 묻는다. `acr_values=gold`는 무시되고 `acr=0`이 온다. 인가 응답에는 늘 `iss`가 붙는다. 로그인 쿠키는 `Secure; SameSite=None`이다.
15. **로그아웃** `id_token_hint`가 없으면 `Do you want to log out?` 화면, 등록하지 않은 `post_logout_redirect_uri`는 400 `Invalid redirect uri`, 갖춰 보내면 302와 `state`다. 백채널은 앱마다 `logout_token`을 POST한다. 헤더의 `typ`은 `logout+jwt`, 본문은 `iss`, `aud`, `sub`, `sid`, `jti`, `iat`, `exp`(120초), `events`이고 `nonce`는 없다. 로그아웃 뒤 인트로스펙션은 `active: false`, UserInfo는 401, 리프레시 토큰은 400 `Session not active`지만, 액세스 토큰의 서명과 `exp`는 5분 가까이 더 유효하다. 프론트채널은 한 화면에 앱마다 iframe을 넣고(`sid`, `iss`), 화면의 스크립트가 다 열리면 돌아갈 주소로 옮긴다.
16. **클라이언트 자동 등록** 17장의 요청은 초기 토큰이 있어도 403 `Policy 'Allowed Client Scopes' rejected request to client-registration service. Details: Not permitted to use specified clientScope`다. `openid`나 `scope`를 빼면 201이다. 초기 토큰은 `/admin/realms/{realm}/clients-initial-access`에서 만들고(응답에 `count`, `remainingCount`), 다 쓰면 401 `No remaining count on initial access token`이다. `client_id`는 UUID이고, 시크릿은 기밀 클라이언트에만 온다. 고치면 `registration_access_token`이 바뀐다. 토큰 없는 등록은 403 `Policy 'Trusted Hosts' rejected …`다.
17. **17장의 Spring 설정** 표대로 만든 `spa-frontend`에 Spring의 콜백으로 요청하면 400 `Invalid parameter: redirect_uri`다.
18. **`Require SSL`** `all`로 바꾸고 HTTP로 부르면 403 `HTTPS required`다. 기본값은 `external`이다.
19. **컨테이너와 주소** `KC_HOSTNAME=localhost`로 띄우고 호스트를 `keycloak:8080`으로 불러도 `issuer`는 `http://localhost:8080/…`이다. `KC_HOSTNAME`에 전체 주소를 적고 `KC_HOSTNAME_BACKCHANNEL_DYNAMIC=true`를 켜면 `issuer`, 로그인, 로그아웃 주소는 공개 주소로, 토큰, 키, UserInfo 주소는 부른 주소로 나온다.
20. **띄울 때** `KEYCLOAK_ADMIN`을 쓰면 `deprecated, use 'KC_BOOTSTRAP_ADMIN_USERNAME'` 경고가 나온다. 로그는 `Keycloak 26.8.4 on JVM (powered by Quarkus 3.40.2) started in 12.264s.`이고 `/`는 `/admin/`으로 302다.
21. **26.8.4에 들어 있는 것** 외부 로그인: BitBucket, Facebook, GitHub, GitLab, Google, Keycloak OIDC, Kubernetes, LinkedIn, Microsoft, OAuth v2, OpenID Connect v1.0, Openshift v4, PayPal, SAML v2.0, StackOverflow, Twitter, JWT Authorization Grant. Kakao는 없고 Instagram은 폐기 예정으로 꺼져 있다. 인증 방법에 Magic Link는 없다. 기본으로 켜진 기능: DPoP, PAR, Passkeys, 표준 토큰 교환 v2, 관리 권한 v2, 사용자 이벤트 지표. 옛 토큰 교환 v1은 미리보기, 옛 관리 권한 v1은 폐기 예정, CIMD와 Resource Indicators는 실험 단계다. 처음 연동할 때의 흐름은 프로필 확인, 그다음 새로 만들기 또는 기존 계정 잇기(연결 확인, 이메일 확인이나 다시 로그인, 조건부 2단계 인증)다. PKCE 설정은 `Require PKCE`와 `PKCE Method`이고, post logout 주소를 비우면 redirect URI 목록을 쓴다. SAML 메타데이터는 `/realms/{realm}/protocol/saml/descriptor`다.
22. **이벤트와 지표** 저장은 기본으로 꺼져 있다. 리스너는 `jboss-logging`과 `email`이다. `REFRESH_TOKEN`과 `REFRESH_TOKEN_ERROR`는 기본 저장 목록에 없다. 재사용하면 `REFRESH_TOKEN_ERROR`, `error: invalid_token`, `reason: Maximum allowed refresh token reuse exceeded`, `refresh_token_id`가 남는다. 정상 갱신에는 `refresh_token_id`와 `updated_refresh_token_id`가 함께 있다. 틀린 비밀번호는 `LOGIN_ERROR`(`invalid_user_credentials`), 틀린 코드는 `CODE_TO_TOKEN_ERROR`(`invalid_code`), `/revoke`는 `REVOKE_GRANT`다. 지표는 `keycloak_user_events_total{error="…",event="login",realm="…"}` 꼴이다.
23. **카카오와 네이버의 토큰 주소** 카카오에 Basic 헤더만 보내면 401과 KOE101이 온다. 네이버의 옛 주소(`/oauth2.0/token`)는 Basic을 읽지만 오류도 HTTP 200으로 준다. 네이버의 디스커버리는 `/oauth2/authorize`와 `/oauth2/token`을 알린다.
24. **19장의 폐기 SQL** 임시 표에 같은 사용자와 앱으로 기기 둘의 사슬을 넣고 돌리자, 재사용과 관계없는 다른 기기의 사슬까지 폐기됐다.
25. **Client Credentials** 응답에 `refresh_token`이 없다.
26. **꼭 필요한 `acr`** `claims={"id_token":{"acr":{"essential":true,"values":["gold"]}}}`를 보냈다. 서버에 `gold`의 뜻(ACR to LoA)이 없으면 400 `Invalid parameter: claims`, 뜻은 있지만 올릴 방법이 없으면 비밀번호를 받은 뒤 400 `Authentication requirements not fulfilled`다. 같은 상황에서 `acr_values=gold`는 비밀번호를 다시 묻고 `acr=silver`로 로그인을 성공시킨다.

실습 환경에 관한 메모

- 09:43~09:52에 Keycloak이 메모리 부족으로 두 번 다시 시작됐다. 19번과 20번을 보려고 09:49와 09:51에 임시 Keycloak 컨테이너 둘을 띄웠는데, 09:51의 재시작에는 이것이 원인 가운데 하나였을 수 있다. 모두 지웠다.
- 그 뒤 Keycloak이 맥에서 직접 도는 환경에서 5~9번과 12~17번을 다시 돌려 같은 결과를 얻었다. 19번과 20번은 컨테이너에서 한 번만 보았고 공식 문서와 맞춰 보았다.
- 카카오와 네이버의 확인은 시크릿 없는 거짓 요청의 오류 응답과 공개된 디스커버리 문서만 본 것이다. 실제 앱으로 로그인해 보지는 않았다.

---

## 새 목차에 대한 의견

`toc.md` 초안(27장)의 15~27장을 본 의견이고, 이 절의 번호는 초안을 따른다. 보고를 다듬는 사이에 지침이 29장으로 바뀌면서 아홉 가지가 모두 반영됐다. 까닭을 남기려고 그대로 둔다.

1. **18장의 예제를 돌리려면 인가 서버가 먼저 떠 있어야 하는데, 띄우는 장은 21장이다.** 6장부터 본문이 부록의 실습 환경을 링크하지만, 그때까지 읽기만 해 온 독자는 18장에서 처음으로 서버가 필요해진다. 18장 첫머리의 `시작하기 전에`에서 부록을 띄우라고 하고, 21장은 "이미 써 온 서버를 이번에는 손으로 만들어 본다"로 시작하면 장을 앞뒤로 오가지 않는다.
2. **휴대폰 앱의 로그인을 맡은 장이 없다.** 7장에 콜백 가로채기 한 절, 9장에 표의 한 줄만 있다. 앱 속 웹뷰를 쓰면 안 되는 까닭, 세 가지 콜백 주소(커스텀 스킴, 앱 링크, 루프백), 토큰을 운영 체제의 키 저장소에 두는 것, SSO가 되는 브라우저와 안 되는 브라우저(18장 L88 항목)를 다룰 곳이 필요하다. 27장이 새싹농장 앱까지 설계하므로 그 전에 있어야 한다. 17장 뒤에 짧은 장으로 두거나, 17장의 마지막 절로 넣는다.
3. **BFF를 배우고 만들지 않는다.** 17장의 BFF가 5부에 이어지지 않는다. 18장 5절("토큰은 어디에 있나")에서 같은 서버가 화면의 요청을 받아 토큰을 붙여 API로 넘기는 예제를 보이면, 18장의 웹 앱이 그대로 BFF가 된다. CSRF 설정(`csrf.spa()`)도 이 자리다. 이때 `SameSite=Strict`와 콜백의 문제(14장 3번 항목)를 함께 확인한다.
4. **대상(`aud`)을 누가 정하는지가 비어 있다.** 19장은 확인하는 쪽만 다룬다. Keycloak의 기본 토큰에는 우리 API가 `aud`로 들어 있지 않아서(실습 2) 그대로 따라 하면 19장 2절에서 막힌다. 16장 1절이나 19장 2절에서 "토큰을 쓸 곳을 발급할 때 정한다"와 `resource`(RFC 8707)를 풀어 둔다. 26장의 MCP는 이 두 가지를 안다고 보고 시작한다.
5. **26장 4절이 너무 무겁다.** MCP의 인가 규격, 자원 서버 메타데이터, CIMD, 위임 기록이 한 절에 있다. 넷 다 처음 나오는 말이라 뜻을 풀면 한 장 분량이 된다. 26장을 "지금 쓰는 확장"(PAR, RAR, FAPI 2.0)과 "AI 에이전트에게 권한 빌려주기"(MCP, GNAP, 지켜볼 것)로 나누는 편이 낫다.
6. **CSRF가 세 장에 나온다.** 2장과 17장은 쿠키로 상태를 바꾸는 요청을 보내는 공격이고, 15장은 콜백에 남의 코드를 보내는 공격이다. 15장 2절을 "로그인 CSRF"라고 부르고, 처음 나올 때 2장의 CSRF와 무엇이 다른지 한 문장으로 가른다.
7. **계정을 잇는 위험이 18, 20, 23장에 나뉘어 있다.** 원리와 표 설계는 18장 4절 한 곳에 두고, 20장은 "카카오 이메일은 확인 여부를 따로 준다" 같은 공급자의 사정만, 23장은 브로커가 대신 이을 때만 적는다.
8. **21장의 DCR은 지금 무엇에 쓰는지부터 말한다.** MCP가 2026-07-28판에서 폐기 예정으로 돌리고 CIMD를 권하므로, 배울 까닭이 옛 글보다 약해졌다. 실습 요청의 `scope`에 `openid`가 들어 있으면 403이 난다(실습 16). `scope`를 통째로 빼거나 `openid`만 빼면 된다. 지침 22장 4절의 "요청에 `scope`를 넣으면 403"은 이렇게 좁혀 읽는다.
9. **26장 6절에 지갑 이야기를 한 문단 둔다.** EU 회원국의 지갑 기한이 이틀 뒤(2026-12-24)이고 OID4VP와 OID4VCI가 최종판이 되었다. 옛 20장이 전망으로만 적은 것 가운데 실제로 일어난 일이다.

---

## 가장 심각한 오류 10개

1. **16장 L401~432** 이메일만으로 소셜 계정을 기존 회원과 합쳐 계정 탈취가 된다. 게다가 Google 로그인에서는 이 코드가 불리지 않고, 네이버는 예외로 로그인이 안 된다.
2. **15장 L19~72** `redirect_uri` 검증 부실을 Open Redirect라 부르고, 속임수 주소 예시 둘 다 성립하지 않으며, 규격과 반대로 비교 전에 정규화하라고 권한다.
3. **15장 L124~158** mix-up 공격의 방향이 거꾸로다. 실제로는 정직한 서버의 코드가 공격자의 서버로 간다.
4. **15장 L189~205** 코드 주입을 로그인 CSRF와 같은 시나리오로 설명해, 훔친 피해자의 코드를 공격자 자신의 세션에 넣는 진짜 공격이 빠졌다.
5. **12장 L274~297** PKCE가 CSRF를 막지 못한다는 설명이 RFC 9700과 실습 결과에 반대이고 15장과도 모순이다.
6. **11장 L274** ID 토큰을 "서명 검증만으로 OK"라고 한다. `iss`, `aud`, `exp`, `nonce`도 확인해야 한다.
7. **14장 L241~279** 브라우저 앱 권고(지금은 RFC 10017)를 잘못 옮기고, 백엔드 없는 SPA에 불가능한 HttpOnly 쿠키 보관을 권한다.
8. **13장 L161~203, L281** DPoP 검증에서 `ath`가 빠졌고 예시 증명이 예시 요청과 맞지 않으며, 규격으로는 둘 가운데 하나면 되고 FAPI 2.0은 피하라고 하는 교체를 DPoP와 겹쳐 "가장 강력한 조합"이라고 한다.
9. **17장 L126, L257~285, L318~392** DCR 예제는 403, Spring 연동은 `redirect_uri` 오류, 컨테이너 주소의 해법 둘 다 실패하고, HTTPS 오류의 설명은 거꾸로다.
10. **20장 L38~40, L136, L170~179** RAR(RFC 9396)이 있는데 "표준 장치가 없다"고 하고, Passkey의 정의와, 개인 키가 "디바이스를 절대 떠나지 않는다"는 설명이 틀렸다.

열 개에는 들지 않지만 꼭 고칠 것: 16장 5절의 없어진 클래스, 19장의 `jti` 추적과 PromQL, 18장의 휴대폰 앱 백채널 로그아웃.
