# 옛 9~16장 재검토

기준은 Keycloak 26.8.4, 날짜는 2026-12-22다. 옛 글은 26.0 무렵의 내용이다. 고치지 않고 찾은 것만 적었다.

## 읽기 전에

### 근거 표시

- 실습: 공용 실습 서버(26.8.4)의 `saessak-rv4`, `saessak-rv4-idp` Realm에서 직접 요청해 확인했다. 두 Realm은 지웠다.
- 내 서버: 공용 서버에 없는 조건(legacy 토큰 교환, `scripts` 기능, 글의 확장 JAR)이 필요한 것만, 같은 26.8.4 배포본을 임시 폴더에서 잠깐 돌려 확인했다. 지금은 내렸다.
- 소스: `https://github.com/keycloak/keycloak/blob/26.8.4/` 아래의 경로와 줄 번호다.
- 문서: 아래 주소의 공식 문서다. 26.8.4 태그의 원문(`docs/`)으로 읽었다.

| 약어 | 주소 |
|---|---|
| TX | https://www.keycloak.org/securing-apps/token-exchange |
| JAG | https://www.keycloak.org/securing-apps/jwt-authorization-grant |
| ADM | https://www.keycloak.org/docs/latest/server_admin/index.html (절 이름을 함께 적는다) |
| DEV | https://www.keycloak.org/docs/latest/server_development/index.html |
| UPG | https://www.keycloak.org/docs/latest/upgrading/index.html |
| REL | https://www.keycloak.org/docs/latest/release_notes/index.html |
| PROV | https://www.keycloak.org/server/configuration-provider |
| CONT | https://www.keycloak.org/server/containers |

급은 이렇게 나눴다. 상은 따라 하면 요청이나 로그인이 실패하거나, 막으려던 것이 막히지 않는 것이다. 중은 동작을 잘못 이해하게 되는 것, 하는 이름이나 값이 다른 것이다.

### 실험 환경 메모

- 09:43의 메모리 부족은 내가 띄운 `study-rv4-kc`(한도 1GB)가 다른 컨테이너와 함께 떠 있을 때 났다. 그 자리에서 지웠다. 그때 끊긴 OTP 실험과 09:51에 끊긴 "REQUIRED와 ALTERNATIVE 섞기" 실험은 서버가 돌아온 뒤 다시 돌린 결과만 적었다.
- LDAP은 `study-rv4-ldap`(OpenLDAP, 128MB)을 몇 분 띄워 확인하고 컨테이너와 이미지를 지웠다. 이때 공용 서버의 사용자 캐시를 두 번 비웠다. 캐시만 비워지고 자료는 바뀌지 않는다.
- 카카오와 네이버는 실제 계정이 아니라 응답 모양을 흉내 낸 로컬 모의 서버로 로그인 동작을 확인했다. discovery 문서는 진짜 주소에서 읽었다.

---

## 9장. SAML 2.0과 Token Exchange

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 184 | 상 | `--features=token-exchange-standard-v2`로 켜는 Realm 기능 플래그 | 그런 이름은 없다. 이름은 `token-exchange-standard:v2`이고 26.2부터 기본으로 켜져 있다. 기능을 켜는 단위도 Realm이 아니라 서버다. 실제로 할 일은 교환을 요청하는 클라이언트에서 Standard Token Exchange 스위치를 켜는 것이다 | `kc.sh build`가 `'token-exchange-standard-v2' is an unrecognized feature`로 거절. 실습: 스위치 없이 요청하면 400 `Standard token exchange is not enabled for the requested client` |
| 177, 218~230 | 상 | `audience`에 대상을 적으면 그 대상용 토큰이 나온다 | `audience`는 새 대상을 더하지 못한다. 요청한 클라이언트의 스코프가 이미 `aud`에 넣을 수 있는 것 가운데 골라 남기기만 한다. 대상을 넣는 일은 클라이언트 스코프(audience 매퍼나 client 역할)가 한다 | 실습: `audience=farm-web`은 400 `Requested audience not available: farm-web`. 문서 TX "Scopes and audiences" |
| 230 | 중 | 교환하면 한 토큰이 여러 API의 `aud`를 갖지 않게 강제된다 | 강제되지 않는다. `audience` 없이 교환하면 `aud`가 `["farm-api","account"]`로 나온다. 스코프는 원래 토큰보다 늘어날 수도 있다(6절) | 실습 |
| 204~214 | 상 | 구글 ID 토큰을 `subject_issuer=google`로 교환한다 | 기본 서버에서는 400 `Parameter 'subject_issuer' is not supported for standard token exchange`다. legacy를 켜고 권한까지 준 서버에서도 400 `invalid token type`이 난다. 구글 공급자는 access token만 받는다 | 실습, 내 서버. 소스 `services/.../social/google/GoogleIdentityProvider.java`의 `exchangeExternalImpl` |
| 212 | 상 | `mobile-app`의 인증 방식으로 client_secret이나 private_key_jwt를 함께 적으라고 한다 | 휴대폰 앱은 비밀을 숨길 수 없다. 표준 교환은 공개 클라이언트의 요청을 받지도 않으므로, 교환은 앱이 아니라 백엔드가 맡아야 한다 | 실습: `Public client is not allowed to exchange token` |
| 214 | 중 | 없는 사용자는 First Broker Login Flow로 만든다 | 그 흐름은 돌지 않는다. legacy 교환은 사용자를 바로 만들고, 같은 이메일이나 사용자명이 있으면 `User already exists`로 거절한다 | 소스 `services/.../oidc/tokenexchange/AbstractTokenExchangeProvider.java` 323~375줄 |
| 236~245 | 상 | `requested_subject`로 사용자로 전환한다 | 기본 서버에서는 400 `Parameter 'requested_subject' is not supported for standard token exchange`다. legacy(사용 중단)에서만 된다. 지원되는 길은 관리 콘솔과 Admin API의 Impersonate다 | 실습, 문서 ADM "Impersonating a user" |
| 278~282 | 중 | 서비스 계정 동작, 서비스 계정에 `impersonation` 역할, 세부 권한을 "모두 만족"해야 한다 | legacy에서 권한을 보는 대상은 클라이언트가 아니라 `subject_token`의 사용자다. 클라이언트 자신을 보는 것은 `subject_token` 없이 하는 교환뿐이고, 그때 필요한 것은 역할이 아니라 FGAP v1 권한이다 | 내 서버: 일반 사용자 토큰 403, `realm-management`의 `impersonation` 역할을 준 사용자 토큰 200, `subject_token` 없이 403. 문서 TX의 legacy "Impersonation", "Direct Naked Impersonation" |
| 185, 325 | 중 | 누가 교환할 수 있는지는 Fine-grained Permission으로 정한다 | 표준 교환은 이 권한을 쓰지 않는다. 클라이언트의 스위치, 요청자가 원래 토큰의 `aud`에 들어 있는지(자기 앞으로 나온 토큰을 바꿀 때는 예외), 클라이언트 정책으로 정한다 | 실습: `aud`에 없는 클라이언트는 403 `Client is not within the token audience`. 문서 TX |
| 174, 206 | 중 | `subject_token_type`은 Access, JWT, Refresh | 표준 교환은 access token만 받고, 이 파라미터를 빼면 안 된다 | 실습: ID 토큰은 400 `Parameter 'subject_token' supports access tokens only`, 생략하면 400 `Parameter 'subject_token_type' required for standard token exchange` |
| 175, 192 | 중 | `actor_token`이 "누가 교환을 요청했는가"의 증거이고 Actor 확인은 필수다 | 기본 서버에서는 `actor_token`을 보내도 오류 없이 무시되고 `act`도 생기지 않는다. 이 파라미터는 preview인 위임(delegation) 기능에서만 뜻이 있다 | 실습, 문서 TX "Token exchange delegation" |
| 288~299 | 중 | `act`에 `sub: admin-service-account`와 `iss`가 들어간다 | 실제 값은 `{"sub":"<대리한 사람의 사용자 ID(UUID)>","preferred_username":"admin"}`이고 `iss`는 없다. 최상위 `sub`도 `alice` 같은 이름이 아니라 UUID다 | 실습 |
| 70 | 중 | Sign Documents는 Assertion에 IdP 서명을 붙인다 | SAML 문서 전체(Response 요소)에 서명한다. Assertion 서명은 Sign Assertions가 맡고 기본은 꺼져 있다 | 실습: 기본 설정으로 받은 응답은 Response에만 서명이 있었다 |
| 73 | 하 | Name ID Format은 `email`, `persistent`, `transient` | `username`이 빠졌고, 그것이 기본값이다. NameID는 `unspecified` 형식에 `minji`로 나간다 | 실습 |
| 80 | 중 | Client 생성 화면의 Import에 메타데이터 URL이나 XML을 넣는다 | 클라이언트 목록의 Import client는 파일(JSON, XML)만 받는다. URL을 넣는 곳은 IdP(브로커) 등록 화면이다 | 문서 ADM "Using an entity descriptor to create a client", 소스 `js/apps/admin-ui/src/clients/import/ImportForm.tsx` |

### 2. 낡은 것

- legacy 토큰 교환(`token-exchange:v1`)은 preview인 채로 26.6에서 사용 중단 표시가 됐고 앞으로 없어진다. 함께 필요한 FGAP v1도 26.5에서 사용 중단됐다. 옛 5절의 세 시나리오 가운데 지금 지원되는 것은 B 하나다(UPG 26.6.0, 26.5.0).
- 바깥 토큰 들이기의 지원되는 방법은 JWT Authorization Grant(RFC 7523)다. 26.6부터 지원 기능이고 구글 ID 토큰을 그대로 assertion으로 쓰는 절이 문서에 있다(JAG). 사용자가 그 IdP에 미리 연결돼 있어야 한다.
- 관리자가 사용자로 들어간 세션의 토큰에 `act`가 들어가는 것은 26.8.0부터다. 옛 글이 쓰인 26.0에서는 토큰에 들어가지 않았다. 그 전에는 인트로스펙션 응답에만 `act`가 있었고 `act.sub`이 사용자명이었는데, 26.8.0에서 사용자 ID로 바뀌었다(UPG 26.8.0). `CODE_TO_TOKEN`, `REFRESH_TOKEN` 같은 이벤트에도 `impersonator`, `impersonator_id`가 붙는다(REL 26.8.0).
- 위임은 `token-exchange-delegation`과 `parameterized-scopes`를 켜야 하는 preview다. 사용자가 동의하면 `may_act`가 실린 토큰이 나오고, 교환하면 `act`가 실린다(TX). 실행해 보지 못했다. 확인 필요.
- 교환한 토큰은 원래 토큰보다 오래 살지 못한다(26.8.2). 소유 증명 토큰(DPoP, mTLS)은 자기 토큰을 교환할 때만 받는다(26.7).
- SAML 클라이언트가 SP 인증서를 주소에서 받아 오는 Metadata descriptor URL이 생겼고(26.4), Assertion 암호화의 기본 알고리즘이 바뀌었다(26.4). SAML에서도 단계 올리기가 된다(26.7).
- SAML 브로커의 응답 검사가 엄격해졌다. bearer SubjectConfirmation이 없거나 ProxyRestriction이 있으면 거절하고(26.8.2), OneTimeUse 응답은 두 번 받지 않는다(26.8.3).
- 99줄의 WildFly 로그 이야기는 지운다. WildFly 배포판은 없어졌다.

### 3. 근거가 없거나 지나치게 단정한 것

- 21줄 "가장 오래 자리잡은 표준", 55줄 "정부, 금융 인프라에서 사실상 표준"은 출처가 없다.
- 182, 184줄은 버전마다 달라졌다고만 하고, 독자가 할 일을 "운영 중인 버전의 릴리스 노트로 어느 플래그가 필요한지 먼저 확인한다"로 남긴다. 기준 버전에서 무엇을 켜는지 말해야 한다.
- 314줄 "교환 결과는 짧은 수명의 Access Token만"은 표준 교환의 기본값으로는 맞다. legacy는 `requested_token_type`을 적지 않으면 refresh token까지 준다(내 서버).
- 316줄은 교환 이벤트에 사유를 "추가 필드 또는 별도 Audit API"로 붙이라고 하지만 방법이 없다. 표준 교환 요청에는 사유를 적는 파라미터가 없다(TX의 요청 파라미터 표).

### 4. 처음 배우는 사람이 막힐 자리

- 23~42줄: SAML 로그인 한 번이 처음부터 끝까지 나오지 않고 용어 표만 있다. 사용자가 업무 앱을 열고, 앱이 AuthnRequest를 들려 Keycloak으로 보내고, 로그인한 뒤 브라우저가 Response를 앱의 ACS로 POST하는 이야기를 먼저 놓고 표를 요약으로 돌려야 한다. 조각으로만 있는 절차다.
- 30~31줄: Binding과 Profile의 관계, Artifact와 ECP가 풀이 없이 나온다. 쓰지 않을 것이면 뺀다.
- 68~71줄: Valid Redirect URIs, Master SAML Processing URL, ACS의 관계가 한 줄뿐이다. Master SAML Processing URL은 로그인 응답을 받는 주소(ACS)이면서 로그아웃 주소로도 쓰이고, 앱이 요청에 ACS를 적어 보내면 그 주소가 먼저이며, 그때 허용된 주소인지 보는 목록이 Valid Redirect URIs다(ADM "Creating a SAML client"). 관계를 밝히지 않은 비슷한 용어다.
- 73줄: persistent와 transient가 무엇이 다른지, 언제 고르는지 없다.
- 59, 101~103줄: 2절에서는 "SAML 클라이언트"가 Keycloak에 등록하는 앱인데 3절 제목에서는 Keycloak 자신이다. 3절은 여기에 "SP"와 "브로커"까지 섞어 한 역할을 세 이름으로 부른다.
- 155~175줄: 대리(impersonation)와 위임(delegation)을 구분하지 않고 `act`를 대리의 표시로 쓴다. 토큰에 사용자만 보이는 것과 "누가 누구를 대신한다"가 함께 보이는 것의 차이를 먼저 풀어야 한다. 문서 TX의 예가 좋다. 캘린더 앱이 앨리스 대신 회의를 잡을 때, 토큰에 "앨리스"라고만 적히면 대리이고 "앨리스를 대신하는 캘린더 앱"이라고 적히면 위임이다. RFC 8693의 대리는 클라이언트가 사용자로 보이는 것이고, 관리자가 다른 사용자로 바뀌는 것은 Keycloak만의 뜻이라는 점도 문서 TX가 따로 적고 있다.
- 218줄: 서비스 A가 받은 토큰을 왜 B에 그대로 넘기면 안 되는지 과정이 없다. B가 `aud`를 검사한다는 말, A에 넘어온 권한이 B로도 새어 나간다는 말이 두세 문장 필요하다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- 3절(101~127줄)과 14장 4절(139~168줄)이 같은 "SAML IdP를 뒤에 두기" 화면을 두 번 설명한다.
- 1절은 OAuth 18장 2절과, 새 목차로는 OAuth 23장과 겹친다. SAML과 OIDC의 비교는 OAuth 쪽에 두고 여기는 Keycloak 설정만 맡는 편이 낫다.
- OAuth 17장 123줄의 `KC_FEATURES=token-exchange,admin-fine-grained-authz` 예시가 옛 legacy 조합이다. OAuth 새 19장이 토큰 교환을 다루므로 같은 요청 예시를 써야 한다.
- 212줄의 모바일 앱 시크릿은 4장과 OAuth 5장(비밀을 지킬 수 없는 클라이언트)과 어긋난다.

### 6. 빠진 것

- SAML 클라이언트는 기본으로 Client signature required가 켜져 있다. 서명하지 않은 AuthnRequest는 400 `Invalid requester`로 끝난다(실습). SAML을 처음 붙일 때 가장 먼저 만나는 오류인데 글에 없다.
- 기본 상태의 Assertion에는 `Role` 속성만 있고 이메일과 이름이 없다(실습). 82~91줄의 매퍼가 필요한 까닭이 여기서 나온다.
- SAML 로그아웃(SLO), IdP에서 시작하는 로그인, 인증서 교체, 시계 차이.
- 교환으로 스코프가 늘어날 수 있다. `fields.read`만 있는 토큰을 `scope=fields.write`로 교환하자 `fields.write`가 실린 토큰이 나왔다(실습). 막으려면 클라이언트 정책의 `downscope-assertion-grant-enforcer`를 쓴다(TX).
- 원래 토큰을 폐기해도 교환해 받은 access token은 살아 있다(TX "Revocation").
- `act`나 `may_act`가 실린 토큰은 표준 교환의 원래 토큰으로 쓸 수 없다(REL 26.8.0, 소스 `StandardTokenExchangeProvider.java`의 `validateSubjectToken`). 대리 로그인한 관리자의 토큰에는 늘 `act`가 있으므로, 이 규칙대로면 서비스가 다른 서비스를 부르려고 교환하는 자리에서 막힌다. 직접 해 보지는 않았다. 확인 필요.
- 네 번째 경우인 internal to external(연결된 바깥 계정의 토큰 꺼내기). 지금은 Identity Brokering API가 맡는다. V1은 사용 중단됐고, 지원되는 V2는 기본으로 꺼져 있다(DEV "Identity Brokering APIs").
- 교환 이벤트에 무엇이 남는지. `TOKEN_EXCHANGE` 이벤트에 `subject_token_client_id: farm-web`, `audience`, `scope`, `username`이 남는다(실습).

### 7. 살릴 것

- 구성요소 표(27~32줄)와 OIDC 비교표(46~53줄)의 뼈대, descriptor 주소(79줄, 실습 확인), 메일 OID(91줄), SAML-tracer(97줄)
- Keycloak이 가운데에서 바깥 IdP와 사내 앱을 잇는 그림(133~149줄)
- 각 시나리오의 상황 설명(201, 218, 234줄)과 "예외 절차"라는 말(319줄)
- 감사 로그를 Keycloak, 자원 서버, 알림 채널 세 곳에 남긴다는 표(305~309줄)

새 글에 바로 쓸 수 있는 실측이다.

```text
# 표준 교환: farm-api가 farm-web의 토큰(scope: openid email fields.read profile)을 받아 교환
grant_type=urn:ietf:params:oauth:grant-type:token-exchange
subject_token=...  subject_token_type=urn:ietf:params:oauth:token-type:access_token
scope=fields.read  audience=farm-api
200  expires_in 300, issued_token_type ...:access_token, refresh_token 없음
     aud "farm-api", azp "farm-api", sub 민지의 ID, scope "email fields.read profile", act 없음

# 바깥 토큰 들이기: 다른 Realm이 서명한 토큰(aud는 우리 Realm의 issuer 하나)
grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer  assertion=...
연결 전 400 invalid_grant "User not found"
연결 후 200 (refresh token 없음, sid 없음)
같은 assertion 다시 400 invalid_grant "Token reuse detected"

# 대리 로그인: POST /admin/realms/{realm}/users/{id}/impersonation 뒤 farm-web으로 로그인
access_token과 id_token 모두 "act": {"sub": "631e9abe-...", "preferred_username": "admin"}
이벤트 IMPERSONATE, LOGIN, CODE_TO_TOKEN에 impersonator, impersonator_id
```

---

## 10장. 인증 플로우 커스터마이징

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 81 | 상 | Required와 Alternative를 섞으면 Required가 모두 성공한 뒤 Alternative를 평가한다 | 같은 단계에 REQUIRED나 CONDITIONAL이 하나라도 있으면 ALTERNATIVE는 아예 평가하지 않는다. 검사 단계를 ALTERNATIVE로 곁에 두면 화면에는 아무 표시 없이 빠지고 서버 로그에 경고만 남는다 | 실습: 비밀번호 폼 REQUIRED와 Deny access ALTERNATIVE를 나란히 두자 로그인이 됐다. 로그 `REQUIRED and ALTERNATIVE elements at same level! Those alternative executions will be ignored`. 문서 ADM "Requirement" |
| 49 | 중 | Forms는 Required라서 앞선 Alternative가 실패했을 때 반드시 수행된다 | forms는 ALTERNATIVE다. Required였다면 위 규칙 때문에 Cookie가 평가되지 않아 SSO가 사라진다 | 실습(흐름 목록) |
| 209~229 | 상 | JS 조각을 Execution으로 추가한다. `AuthenticationFlowContext`가 전역으로 들어온다 | 콘솔에서 코드를 넣을 수 없다. JAR에 `META-INF/keycloak-scripts.json`과 함께 담아 배포한다. `context`는 전역 변수가 아니라 `authenticate(context)` 함수의 인자다(전역은 `user`, `realm`, `session`, `httpRequest`, `authenticationSession`, `script`, `LOG`). 예제는 함수 없이 코드를 바깥에 적어 `TypeError: context.getUser is not a function`으로 실패하고, 그 흐름의 로그인이 전부 막힌다. `AuthenticationFlowError`도 `Java.type(...)`으로 가져와야 한다 | 내 서버, 소스 `services/.../browser/ScriptBasedAuthenticator.java`, 문서 DEV "JavaScript providers" |
| 213 | 하 | `scripts`는 Realm 기능 플래그 | 서버 기능이다. Realm마다 켜고 끌 수 없다(9장 184줄과 같은 오류) | https://www.keycloak.org/server/features |
| 169~180 | 상 | 사내 IP 분기를 Condition - Role이나 Condition - Attribute로 만든다 | 역할과 속성 조건으로는 CIDR을 맞출 수 없다. 2단계의 "OTP 스킵 플래그"와 3단계의 부정 조건은 서로 다른 설계라 합쳐지지 않는다. Negate output은 내장 조건(역할, 속성, 클라이언트 스코프)의 설정이라 직접 만든 조건에는 직접 구현해야 있다 | 소스 `services/.../authenticators/conditional/` |
| 176 | 중 | IP 기반 조건이 없으니 SPI로 만든다. 예제는 CH16 | 내장 단계 Conditional OTP Form에 Skip OTP for Header와 Force OTP for Header가 있다. 26.8.1부터 건너뛰기는 신뢰한 프록시를 거친 요청에만 먹힌다. 16장에는 IP 인증기가 없고 사번 인증기가 있다 | 소스 `ConditionalOtpFormAuthenticatorFactory.java` 139~162줄, UPG 26.8.1 |
| 92 | 중 | Condition - User Configured에 `provider=OTP`를 준다 | 그런 설정은 없다. 이 조건은 같은 하위 흐름에 있는 다른 단계가 그 사용자에게 준비돼 있는지 묻는다 | 소스 `ConditionalUserConfiguredAuthenticator.java`, 문서 ADM "Available conditions" |
| 126, 151 | 중 | 클라이언트가 어떤 방식으로 인증하는지를 Execution의 배치로 정한다 | 클라이언트의 Client Authenticator 설정이 정한다. Clients 흐름은 허용할 방식의 목록일 뿐이다 | 소스 `services/.../authentication/ClientAuthenticationFlow.java` 78줄 |
| 147 | 중 | 비밀번호 재설정에 Conditional OTP를 추가해 "기존 OTP도 요구"하게 한다 | 기본 흐름에 Reset - Conditional OTP가 이미 있는데 하는 일이 반대다. 그 안의 Reset OTP는 기존 OTP를 묻지 않고 OTP를 다시 등록하게 만든다. 이름만 보고 켜 두면 OTP가 지켜 준다고 잘못 믿는다. 기존 OTP를 묻게 하는 구성은 해 보지 않았다. 확인 필요 | 소스 `resetcred/ResetOTP.java`의 도움말 "Removes existing OTP configurations (if chosen) and sets the 'Configure OTP' required action" |
| 184, 245 | 중 | Authentication의 Bindings 탭에서 바꾼다 | 그 탭은 없다. 탭은 Flows, Required actions, Policies 셋이다. 흐름 화면의 Action 메뉴에서 Bind flow를 고른다 | 소스 `js/apps/admin-ui/src/authentication/AuthenticationSection.tsx`, `BindFlowDialog.tsx` |
| 159, 190 | 중 | 기본 흐름을 직접 수정하지 말고, 원본을 절대 지우지 않는다 | 서버가 막는다. 단계 추가와 삭제, 흐름 삭제는 400이다(`It is illegal to add execution to a built in flow`). 반면 Requirement와 단계 설정은 바꿀 수 있다 | 실습(Requirement 변경 204) |
| 132 | 중 | Cookie, Kerberos, IdP Redirector(소셜 로그인), Forms가 Alternative로 배치된다 | Kerberos는 기본이 DISABLED다. IdP Redirector는 소셜 버튼이 아니라, 기본 IdP나 `kc_idp_hint`가 있을 때 로그인 화면 없이 그 IdP로 보내는 단계다. 지금은 Organization 하위 흐름도 있다 | 실습(흐름 목록), 소스 `IdentityProviderAuthenticatorFactory.java` 71줄 |
| 122 | 하 | 호출 시점은 `/authorize` | Keycloak의 주소는 `/realms/{realm}/protocol/openid-connect/auth`다. SAML 로그인도 같은 흐름을 탄다 | 실습 |
| 254 | 중 | First Broker Login은 Realm 바인딩으로 정한다 | Realm 기본값 말고도 IdP마다 First login flow를 따로 고를 수 있다. 로그인 뒤에 붙이는 Post login flow도 있다 | 문서 ADM "General configuration" |

### 2. 낡은 것

- browser 흐름의 하위 흐름 이름이 26.3에서 `Browser - Conditional 2FA`로 바뀌었다. 안에는 Condition - user configured, Condition - credential(26.4), OTP Form(ALTERNATIVE), WebAuthn Authenticator(DISABLED), Recovery Authentication Code Form(DISABLED)이 있다. 이미 있던 Realm은 바뀌지 않는다. 37~47줄의 그림을 다시 그린다.
- 새 조건: Condition - sub-flow executed, Condition - client scope(26.1), Condition - credential(26.4)
- `/registrations` 주소는 26.1에서 사용 중단됐다. 표준인 `prompt=create`를 쓴다.
- 자가 가입과 Verify Email을 함께 켜면 가입 화면에 비밀번호 칸이 없다. 이메일을 확인한 다음에 비밀번호를 정한다(26.7).
- 비밀번호 재설정 메일은 한 사용자에게 30초에 한 통만 나간다(26.8.3).
- 클라이언트 정책으로 흐름을 고를 수 있다(26.2, `auth-flow-enforcer`). 259~263줄의 클라이언트별 덮어쓰기 말고 스코프나 acr에 따라 고르는 길이다. 26.8.4부터는 정책이 정한 인증 수준을 이미 있던 SSO 세션도 만족해야 한다.
- Clients 흐름에 X509 Certificate와 Signed JWT - Federated가 있다(26.6에서 지원 기능).
- Docker Auth 흐름은 목록에 있지만 `docker` 기능은 기본으로 꺼져 있다(실습 serverinfo).
- 비밀번호 방식(password grant)의 실패는 401이 아니라 400으로 돌아온다(26.6).

### 3. 근거가 없거나 지나치게 단정한 것

- 159줄 "수정하면 업그레이드 시 충돌, 손실 위험이 크다"는 근거가 없다. 26.3에서 기본 흐름이 바뀔 때도 기존 Realm은 그대로 두었다(UPG 26.3.0).
- 53줄 "가장 활발한 영역", 159줄의 "철칙".
- 270줄 "Master Realm은 다른 관리자 경로를 남겨둘 것"은 맞는 말이지만 방법이 없다. browser 흐름을 망가뜨려도 `kcadm`은 direct grant 흐름을 쓰므로 되돌릴 수 있고, `kc.sh bootstrap-admin`도 있다. 되돌리는 절차를 실제로 돌려 넣기를 권한다. 확인 필요.

### 4. 처음 배우는 사람이 막힐 자리

- 25~31줄: Execution과 Authenticator의 관계가 없다. Execution은 흐름에 놓인 자리이고 Authenticator는 그 자리에서 도는 코드라는 한 문장이 필요하다. 60줄에서 두 말이 섞인다.
- 35~49줄: 첫 로그인, SSO로 다시 들어온 로그인, OTP를 등록한 사용자의 로그인이 이 나무를 각각 어떻게 지나가는지 이야기가 없다. 쿠키가 없을 때 Cookie 단계가 "실패"가 아니라 "해당 없음(attempted)"으로 넘어간다는 것이 전체를 이해하는 열쇠인데 빠졌다.
- 66~81줄: 단계의 결과가 성공, 해당 없음, 입력 대기, 실패로 나뉜다는 말 없이 AND, OR만 나온다. 97~112줄 그림의 "성공? No"가 이 넷을 뭉갠다.
- 83~93줄: 조건이 여럿이면 모두 참이어야 하고, 조건이 하나도 없으면 하위 흐름이 꺼진 것으로 친다는 규칙이 빠졌다(소스 `DefaultAuthenticationFlow.java` `isConditionalSubflowDisabled`).
- 163~180줄: 예제가 독자가 갖고 있지 않은 부품(직접 만든 조건)에 기대어 끝까지 따라 할 수 없다. 내장 부품만으로 끝나는 예(운영자 역할이면 OTP 필수)로 바꾼다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- 바인딩 메뉴가 10장(Bindings 탭)과 16장 191줄(Action의 Bind flow)에서 다르다. 16장이 맞다.
- 기본 흐름을 "수정하지 말 것"(10장)과 "수정 불가"(16장 188줄)로 다르게 말한다.
- CONDITIONAL의 뜻이 72줄("Subflow에서만 유효")과 16장 41줄("조건 분기 서브플로우 내에서만 사용")에서 다르다. 10장이 맞다.
- 12장 4절의 조건 표와 겹치고, 14장 5절의 First Broker Login과 겹친다.

### 6. 빠진 것

- 사용자가 준비하지 않은 단계를 만났을 때의 동작. 새 글에 꼭 넣어야 한다. 실습 결과는 12장 6절에 적었다.
- 새 흐름을 안전하게 시험하는 순서. 시험용 클라이언트에만 덮어쓰기로 붙여 보고 나서 Realm에 묶는다.
- Deny access, Allow access, User session count limiter.
- 단계 올리기. 옛 글은 12장에 한 문단뿐이다.

### 7. 살릴 것

- "Required는 AND, Alternative는 OR"(79~80줄), OTP 등록자에게만 묻는 구성 표(89~93줄)
- 기본 흐름 일곱 가지와 쓰이는 때(120~128줄, 개수와 이름은 실습 목록과 일치)
- 복제 이름 규칙과 Export로 버전 관리하기(188, 189줄), 고위험 클라이언트에만 다른 흐름(263줄), 바꾼 직후 `LOGIN_ERROR` 지켜보기(271줄)

새 글의 그림에 쓸 실제 목록이다.

```text
browser
  Cookie [ALTERNATIVE]
  Kerberos [DISABLED]
  Identity Provider Redirector [ALTERNATIVE]
  Organization [ALTERNATIVE]
    Browser - Conditional Organization [CONDITIONAL]
      Condition - user configured [REQUIRED], Organization Identity-First Login [ALTERNATIVE]
  forms [ALTERNATIVE]
    Username Password Form [REQUIRED]
    Browser - Conditional 2FA [CONDITIONAL]
      Condition - user configured [REQUIRED], Condition - credential [REQUIRED]
      OTP Form [ALTERNATIVE], WebAuthn Authenticator [DISABLED], Recovery Authentication Code Form [DISABLED]
first broker login
  Review Profile [REQUIRED]
  User creation or linking [REQUIRED]
    Create User If Unique [ALTERNATIVE]
    Handle Existing Account [ALTERNATIVE]
      Confirm link existing account [REQUIRED]
      Account verification options [REQUIRED]
        Verify existing account by Email [ALTERNATIVE]
        Verify Existing Account by Re-authentication [ALTERNATIVE]
  First Broker Login - Conditional Organization [CONDITIONAL]
```

---

## 11장. Password Policy와 Brute Force

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 210~247, 260 | 상 | `DELETE .../attack-detection/brute-force/users/{userId}`로 잠금을 푼다. 영구 잠금 절차도 같다 | 임시 잠금만 풀린다. 영구 잠금은 사용자의 `enabled`가 `false`로 바뀐 것이라 이 API로 풀리지 않는다. 게다가 부른 뒤 상태를 조회하면 `disabled: false, numFailures: 0`으로 나와 풀린 것처럼 보인다. 사용자를 다시 Enabled로 바꿔야 한다 | 실습: DELETE 204 뒤에도 맞는 비밀번호가 거절되고 `enabled: false`. `PUT /users/{id}`로 `enabled: true`를 넣자 로그인됨 |
| 27 | 상 | 해시 알고리즘 값은 `argon2id` | 값은 `argon2`다. `argon2id`를 넣으면 정책이 저장되지 않는다. id는 종류(type) 파라미터의 기본값이다 | 실습: 400 `Invalid config for hashAlgorithm: Password hashing provider not found` |
| 153, 173, 259 | 중 | 실패할수록 지수 백오프로 늘어난다 | 지수가 아니다. Multiple은 증가분에 "실패 횟수를 최대 실패 횟수로 나눈 몫"을 곱하고, Linear는 증가분에 "1 + 실패 횟수 - 최대 실패 횟수"를 곱한다. 어느 쪽이든 Max wait에서 멈춘다 | 소스 `DefaultBruteForceProtector.java` 112~114줄, 문서 ADM "Brute force attacks" |
| 163 | 중 | Max Login Failures는 영구 잠금까지의 횟수(Permanent 모드) | 모든 모드의 문턱이다. 기본값은 30이다 | 실습, 문서 ADM |
| 164 | 중 | Wait Increment는 각 실패 후 늘어나는 시간 | 문턱에 닿았을 때 잠그는 시간의 단위다. 문턱 전에는 0이다 | 문서 ADM의 계산표(문턱 5, 증가분 30초면 5번째에 30초, 10번째에 60초) |
| 179~190 | 중 | 그림: 로그인 전에 너무 빠른 시도인지 먼저 보고 대기시킨다. `count > Max`면 잠근다 | 빠른 시도 검사는 실패를 기록할 때 앞선 실패와의 간격을 보고 건다. 이때는 문턱 전이라도 잠기고 맞는 비밀번호도 거절된다. 또 문턱을 넘을 때가 아니라 닿을 때 잠긴다 | 실습: 문턱 3에서 연달아 두 번 틀리자 잠김, 간격을 두면 3번째에 잠김 |
| 131~141 | 중 | 필수 작업에 기한이 있어 Expired를 거쳐 Locked가 된다 | 그런 상태는 없다. 필수 작업에는 기한이 없고 그것 때문에 계정이 잠기지도 않는다. 기한이 있는 것은 관리자가 보낸 메일의 링크다(기본 12시간) | 실습(Realm 기본값 `actionTokenGeneratedByAdminLifespan: 43200`). 필수 작업 설정에 기한 항목 없음 |
| 28, 77~81 | 중 | Hashing Iterations로 Argon2 파라미터를 정한다. 파라미터는 memory, time, parallelism | Keycloak의 이름은 `iterations`(5), `memory`(7168 KiB), `parallelism`(1)이고 `hashLength`(32), `type`(id), `version`(1.3)이 더 있다. Realm 정책으로는 반복 횟수만 바꿀 수 있고 나머지는 서버 옵션이다 | 실습(저장된 credentialData), 소스 `Argon2PasswordHashProviderFactory.java` |
| 61 | 중 | 신규 Realm의 기본은 Argon2id, 기존 Realm은 PBKDF2-SHA512 | 정책에 알고리즘을 적지 않은 Realm은 언제 만들었든 서버 기본값을 쓴다. 기본값은 25.0부터 argon2이고 FIPS 모드에서는 pbkdf2-sha512다 | REL 25.0.0, 문서 ADM "HashAlgorithm" |
| 69 | 하 | PBKDF2-SHA256은 가급적 사용하지 않음 | 문서가 사용 중단으로 적은 것은 `pbkdf2`(SHA1)다 | 문서 ADM |
| 52 | 중 | Blacklist로 HIBP 같은 유출 목록을 차단한다. 비밀번호 저장소를 서버가 읽을 수 있어야 한다 | 파일은 평문 비밀번호를 한 줄에 하나씩 적은 UTF-8 파일이다. HIBP가 내려받게 하는 것은 해시라서 그대로 못 쓴다. 위치는 `data/password-blacklists/`다 | 문서 ADM "Password blacklist", https://haveibeenpwned.com/Passwords |
| 208 | 중 | 사용자 상세에 `Temporarily Locked`, `Permanently Locked` 표시와 Unlock 버튼 | 상세 화면에는 Temporarily locked 스위치가 있고, 목록에는 Unlock all users가 있다. 영구 잠금은 별도 표시 없이 Enabled가 꺼진 것으로 보인다 | 소스 `js/apps/admin-ui/src/user/UserForm.tsx` 377~388줄 |
| 34~37 | 하 | Password History, Force Expired Password Change, Regex Pattern, Blacklist | 화면의 이름은 Not Recently Used, Expire Password, Regular Expression, Password Blacklist다 | 실습(serverinfo), 문서 ADM "Password policies" |
| 230~237 | 하 | 응답은 네 필드 | 실제 응답은 7절에 적었다 | 실습 |

### 2. 낡은 것

- 모드가 넷이다: Disabled, Lockout permanently, Lockout temporarily, Lockout permanently after temporary lockout. 임시 잠금 허용 횟수(Maximum temporary lockouts)와 늘리는 방식(Multiple, Linear)이 있다.
- 2차 인증 실패만 따로 세어 영구 잠금하는 항목이 생겼고, 보호 대상이 비밀번호, OTP, 복구 코드로 한정됐다(26.6).
- 잠금 기록이 DB에 남아 다시 시작해도 유지된다(26.8). 임시로 잠긴 사용자는 사용자 조회에서 `enabled: true`로 나온다(26.3).
- 표에 없는 정책 항목: Not Contains Username, Not Recently Used (In Days), Maximum Authentication Age(실습 serverinfo).
- 블랙리스트 파일은 바뀌면 저절로 다시 읽힌다(26.6). 큰 목록은 `kc.sh tools build-password-denylist`로 미리 만들어 둔다.
- 필수 작업: Update Email(기본 꺼짐), Delete Credential, Linking Identity Provider, Update User Locale이 늘었다. Configure OTP와 Update Password는 Verify Email 뒤로 옮겨졌다(26.7). 관리자가 보낸 메일 링크는 한 번만 쓸 수 있다(26.6.2).
- 118줄 "모두에게 거는 방법은 순회나 리스너"는 이제 Workflows의 `add-required-action` 단계로도 된다(26.6에서 지원 기능, 문서 ADM "Defining Steps").
- NIST SP 800-63B는 4판이 나왔다. 조합 규칙과 주기적 변경을 "요구하면 안 된다(SHALL NOT)"로, 단독으로 쓰는 비밀번호는 15자 이상으로 적는다(https://pages.nist.gov/800-63-4/sp800-63b.html).

### 3. 근거가 없거나 지나치게 단정한 것

- 53줄 "MFA가 잘 구성되어 있다면 만료 주기는 완화(NIST 권고)"는 원문과 다르다. MFA와 상관없이 주기적 변경을 요구하지 말라고 하고, 유출 증거가 있을 때만 바꾸게 한다.
- 73줄은 반복 횟수를 "릴리스 노트를 확인한다"로 미룬다. 값은 argon2 5, pbkdf2-sha512 210,000, pbkdf2-sha256 600,000, pbkdf2 1,300,000이다(실습과 문서 일치).
- 172줄 "관리자 같은 고위험 계정에는 영구 잠금이 적합"은 위험한 권고다. 공격자가 틀린 비밀번호만 넣어도 관리자를 잠글 수 있다. 공식 문서도 서비스 거부 위험을 따로 경고한다(ADM "Brute force attacks").
- 175줄 "그룹별 차등은 Admin REST API로 관리자 Realm 별도"는 문장이 성립하지 않는다.

### 4. 처음 배우는 사람이 막힐 자리

- 155~168줄: 설정 이름만 있고 숫자로 따라가는 예가 없다. "문턱 5, 증가분 30초"로 1번째부터 10번째까지 무슨 일이 나는지 보여 주면 한 번에 풀린다.
- 68줄 "메모리 하드", 200줄 "WAF", "Fail2ban", "Credential Stuffing"이 풀이 없이 나온다. Credential Stuffing을 "수많은 계정에 하나씩 시도"라고만 적으면 흔한 비밀번호 하나를 여러 계정에 넣어 보는 공격(password spraying)과 구분되지 않는다. 유출된 아이디와 비밀번호 쌍을 그대로 넣어 보는 것이라고 써야 한다.
- 85~87줄: 왜 저장된 해시를 바로 바꾸지 못하고 다음 로그인을 기다리는지 까닭이 없다. 서버가 원래 비밀번호를 모르기 때문이라는 한 문장이 필요하다.
- 97줄: 필수 작업이 로그인 화면과 앱 사이에 끼어드는 모습을 실제 화면 순서로 보여 준다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- 1~2절이 5장의 해시 절과 거의 같다. 5장 77~134줄에도 `argon2id`가 값으로 적혀 있어 같은 오류가 두 번 나온다.
- 200줄은 Credential Stuffing을 OAuth 15장에서 다룬다고 하지만 그 장에는 이 말이 한 번도 나오지 않는다.

### 6. 빠진 것

- 잠긴 사용자는 자기가 잠겼다는 말을 듣지 못한다. 틀린 비밀번호와 같은 문구가 나온다(실습). 이유와, 이벤트의 `user_temporarily_disabled`, `user_disabled`로 구분하는 법이 필요하다.
- 필수 작업이 남은 사용자가 비밀번호 방식으로 토큰을 요청하면 400 `Account is not fully set up`이 난다(실습).
- 앱이 필수 작업을 부르는 방법(`kc_action`).
- 정책을 여러 개 걸어도 사용자에게는 먼저 걸린 규칙 하나만 돌아온다(실습). 47줄의 "개별 메시지"를 이렇게 다듬는다.
- 브루트 포스 감지는 기본으로 꺼져 있다(문서 ADM).

### 7. 살릴 것

- 길이를 먼저 보고 규칙을 나눠 거는 편이 낫다는 설명(47, 51줄), 정규식 예(44줄, 실습에서 뜻대로 동작)
- 다음 로그인 때 다시 해시된다는 설명(87줄), Default Action으로 신규 가입자에게 거는 예(125~127줄)
- IP 단위 차단은 앞단이 맡아야 한다는 설명(200줄), 해제 뒤 할 일 표(243~249줄)

```json
{"failedLoginNotBefore": 1797900392, "numFailures": 3, "numTemporaryLockouts": 1, "disabled": true,
 "numSecondaryAuthFailures": 0, "lastIPFailure": "172.21.0.1", "lastFailure": 1797900332430}
```

영구 잠금이 되면 `failedLoginNotBefore`가 `9223372036854775807`이고, 사용자는 `enabled: false`에 속성 `disabledReason: permanentLockout`이 붙는다. 이벤트는 `USER_DISABLED_BY_TEMPORARY_LOCKOUT`과 `USER_DISABLED_BY_PERMANENT_LOCKOUT` 둘이다.

---

## 12장. MFA (TOTP, WebAuthn)

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 162 | 상 | `CONFIGURE_WEBAUTHN` 필수 작업을 부여해 강제한다 | 그런 이름은 없다. 2단계용은 `webauthn-register`, 비밀번호 없는 로그인용은 `webauthn-register-passwordless`다. 없는 이름을 보내면 API가 204로 답하고 버리므로 강제된 줄 알게 된다 | 실습: 204 뒤 저장된 값은 빈 목록, 사용자는 등록 없이 로그인됨 |
| 139 | 상 | 발급받은 코드 중 하나를 입력한다 | 화면이 묻는 번호의 코드만 통과한다. 정해진 순서대로 한 개씩 쓴다 | 실습: `Recovery code #1` 화면에 2번 코드를 넣자 `Invalid recovery authentication code`. 문서 ADM "Recovery Codes" |
| 131 | 중 | Account Console의 Signing in에서 복구 코드를 만든다 | 기본 Realm에는 그 항목이 없다. browser 흐름의 Recovery Authentication Code Form이 DISABLED라서다. ALTERNATIVE로 바꿔야 항목이 생기고 로그인에서도 쓸 수 있다 | 실습: 바꾸기 전 목록은 password, otp뿐 |
| 44, 59 | 중 | Look Ahead Window는 미래 방향이고 과거 코드는 받지 않는다 | 앞뒤 모두 받는다. 화면의 이름도 Look around window다. 기본값 1이면 90초 동안 통과한다. 같은 장 30줄의 "앞뒤 N 윈도"와도 어긋난다 | 실습: -1, 0, +1칸은 통과, -2와 +2칸은 거절. 문서 ADM "Look around window" |
| 184 | 상 | `acr_values`나 `claims`로 요청하면 요청한 LoA에 도달한다 | `acr_values`는 희망일 뿐이다. 도달하지 못해도 로그인이 되므로 앱이 `acr`을 확인해야 한다. 막으려면 `claims`로 `essential: true`를 보낸다 | 실습: 기본 흐름에서 `acr_values=2`는 로그인되고 `acr`은 1, essential은 400 `Authentication requirements not fulfilled` |
| 184 | 하 | ACR to LoA 매핑은 Realm Settings의 Authentication에 있다 | Realm settings의 General 탭에 있다. 클라이언트별 매핑은 Advanced 탭에 있다 | 소스 `js/apps/admin-ui/src/realm-settings/GeneralTab.tsx` 325줄 |
| 37, 90 | 하 | Realm Settings, Authentication 순서로 들어간다 | 왼쪽 메뉴 Authentication의 Policies 탭에 OTP policy, WebAuthn policy, WebAuthn passwordless policy가 있다 | 소스 `Policies.tsx` |
| 177 | 중 | Condition - Group이 있다 | 없다. 있는 조건은 역할, 사용자 속성(그룹 속성 포함 가능), 사용자 설정 여부, 클라이언트 스코프, 자격 증명, 하위 흐름 실행 여부, LoA다 | 실습(인증기 목록) |
| 84, 276 | 중 | Passkey는 Resident Credential과 Platform Authenticator의 조합 | 본문 86줄은 보안 키에 묶인 것도 Passkey라고 해서 제목, 핵심 정리와 모순된다. 82줄 "Platform은 이 기기에서만 로그인"도 동기화되는 Passkey와 어긋난다 | 문서 ADM "Passkeys" |
| 107 | 중 | Not specified, Yes, No가 `discouraged`, `required`, `preferred`에 대응한다 | Yes는 `required`, No는 `discouraged`이고 비워 두면 No와 같다. `preferred`는 이 항목으로 표현할 수 없다. 그래서 세 값을 그대로 고르는 Discoverable Credential이 생겼고 옛 항목은 사용 중단됐다 | UPG 26.7.0, 문서 ADM "Managing policy" |
| 230 | 중 | `/webauthn/register` 요청 | 그런 주소는 없다(404). 등록 화면은 `/realms/{realm}/login-actions/required-action?execution=webauthn-register...`로 돈다 | 실습 |
| 265 | 중 | `USER_UPDATE`, `VERIFY_WEBAUTHN` 이벤트로 지표를 낸다 | 둘 다 없는 이벤트다. 자격 증명 등록은 `UPDATE_CREDENTIAL`(어떤 종류인지는 `credential_type`)로 센다 | 소스 `server-spi-private/.../events/EventType.java`, UPG 26.0.0 |
| 51 | 중 | Google Authenticator는 SHA-1만 지원한다 | Keycloak의 지원 앱 판정은 반대다. SHA256으로 바꾸면 목록에서 빠지는 것은 Microsoft Authenticator이고 Google은 남는다. 실제 앱의 동작은 확인 필요 | 실습(`otpSupportedApplications`) |
| 244 | 하 | "틀림"과 "만료"를 구분해 보여 준다 | 문구는 `Invalid authenticator code.` 하나다. 서버가 만료된 코드인지 알려 주지 않는다 | 소스 `themes/src/main/resources/theme/base/login/messages/messages_en.properties` 285줄 |

### 2. 낡은 것

- Passkey가 기본 로그인 화면에 들어왔다(26.4에서 지원 기능). Enable Passkeys를 켜면 사용자명 칸에 `autocomplete="username webauthn"`이 붙고 Sign in with Passkey 버튼이 생긴다(실습). 스위치는 Realm settings의 Login 탭과 WebAuthn passwordless policy에 있다. 옛 글은 별도 인증기로 흐름을 짜는 방법만 안다.
- Passkey로 들어온 사용자에게는 2단계를 묻지 않는다. Condition - credential이 그 일을 한다.
- passwordless 정책의 기본값이 `residentKey: required`, `userVerification: required`다(실습). 글의 Require Resident Key는 지금 Require Discoverable Credential이고, 이것도 26.7에서 사용 중단돼 Discoverable Credential이 대신한다.
- 복구 코드는 26.3부터 지원 기능이다. Configure OTP를 할 때 함께 만들게 하는 Add recovery codes가 있고(26.4), 남은 개수 경고는 필수 작업의 Warning Threshold로 정한다.
- Acceptable AAGUIDs를 쓰려면 attestation도 받아야 한다(26.6.2).
- 지원 앱 목록에 Microsoft Authenticator가 있고, OTP는 기본으로 재사용할 수 없다(실습).
- essential acr을 지키지 못한 로그인은 어떤 흐름에서든 거절한다(26.8.3).

### 3. 근거가 없거나 지나치게 단정한 것

- 257~263줄의 90%, 5% 경보 기준과 245줄 "7일 이하"는 출처가 없다. 예시 값이라고 밝히거나 뺀다.
- 245줄은 "이 기기 기억하기"가 있는 옵션처럼 말한다. 26.8.4의 문서와 로그인 화면 문구에서 그런 기능을 찾지 못했다. 직접 만들어야 하는 것이라고 써야 한다.
- 167줄 "이미 OTP가 있는 사용자도 다시 걸린다"는 확인하지 못했다. 확인 필요.
- 215줄의 국내 앱 이름은 확인 필요.

### 4. 처음 배우는 사람이 막힐 자리

- 71~123줄: 챌린지, RP, attestation, AAGUID, resident credential, user verification이 한꺼번에 나온다. 등록과 로그인을 한 번씩 이야기로 따라간 다음 정책 표를 놓는다.
- 88~97줄: 두 정책이 "파라미터는 같고 연결된 Execution이 다르다"고만 한다. 자격 증명의 종류(`webauthn`, `webauthn-passwordless`)가 달라서 한쪽에 등록한 키를 다른 쪽에서 쓰지 못한다는 것이 독자에게 필요한 사실이다.
- 158~197줄: 강제하는 방법 셋을 나란히 놓았지만 가장 기본인 "흐름에서 REQUIRED로 둔다"가 없다(6절).
- 184줄: ACR, LoA, step-up, Execution이 한 문단에 몰려 있다. "돈을 보내는 화면에서만 OTP를 더 묻는다"는 상황부터 시작해 절 하나로 푼다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- OTP 정책 표와 등록 흐름이 5장 4~5절과 겹친다.
- 123줄은 피싱 대응을 OAuth 15장에 미루지만 그 장에는 피싱에 강한 인증 이야기가 없다. OAuth 20장(새 25장)이 맞는 자리다.
- 새 OAuth 25장이 WebAuthn의 원리를 맡으므로 여기는 Keycloak에서 켜고 강제하는 일에 집중한다.

### 6. 빠진 것

흐름에서 2단계를 강제할 때 등록하지 않은 사용자에게 생기는 일이다. 기본 흐름을 복사해 확인했다(실습).

| `Conditional 2FA` 하위 흐름 | OTP Form | OTP가 없는 사용자의 로그인 |
|---|---|---|
| CONDITIONAL(기본) | ALTERNATIVE나 REQUIRED | 2단계 없이 들어간다 |
| REQUIRED | ALTERNATIVE | `Invalid username or password.`로 막힌다 |
| REQUIRED | REQUIRED | OTP 등록 화면이 뜨고, 등록하면 들어간다 |

- 도메인을 바꾸면 등록한 Passkey를 못 쓰게 된다는 점(RP ID). 운영 주소를 먼저 정해야 하는 까닭이다.
- Try Another Way로 수단을 바꾸는 화면, 관리자가 사용자의 자격 증명을 지우는 방법, 앱에서 등록을 부르는 방법(`kc_action=webauthn-register:skip_if_exists`).

### 7. 살릴 것

- TOTP와 HOTP 비교표(25~31줄), `otpauth://` 예시와 정책이 맞아야 한다는 설명(65~69줄)
- 복구 코드 없이 2단계를 강제하면 지원 창구가 몰린다는 설명(153줄), 신규 가입자부터 넓혀 가는 순서(203~206줄)
- QR 대신 키를 손으로 넣는 길이 필요하다는 접근성 설명(214, 249줄). 실제 화면에 있다(실습).
- origin을 서명에 넣어 피싱에 강하다는 설명(121줄)

---

## 13장. User Federation (LDAP/AD, SCIM)

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 252~293 | 상 | Keycloak이 SaaS로 계정을 밀어내는 기능이 커뮤니티 확장과 "공식 통합"으로 채워진다 | 공식 기능은 방향이 반대다. 26.8에서 지원 기능이 된 SCIM API는 바깥 시스템(인사 시스템, 기업 IdP)이 Keycloak의 사용자와 그룹을 만들고 지우는 입구다. 글이 설명한 밀어내기는 내장돼 있지 않아 제3자 확장이 필요하다 | 실습: `POST /realms/{realm}/scim/v2/Users`가 201, `active: false`로 PATCH하자 Keycloak 사용자가 비활성. 문서 ADM "Managing users and groups through SCIM" |
| 154 | 상 | 가져온 뒤의 조회는 로컬 DB로 처리하고 LDAP은 변경 때만 본다 | 로그인할 때마다 LDAP에 묻는다. 비밀번호는 가져오지 않으므로 매번 LDAP에 바인드해 확인한다. 관리 콘솔에서 검색할 때도 LDAP을 조회한다 | 실습의 LDAP 로그(7절), 문서 ADM "Storage mode" |
| 197, 316 | 상 | LDAP 그룹에 추가하면 즉시 권한이 붙는다 | 사용자 캐시가 남아 있으면 반영되지 않는다 | 실습: 그룹에 넣은 직후에도, 새로 로그인한 뒤에도 비어 있었고 사용자 캐시를 비운 뒤에야 보였다 |
| 215 | 상 | 동기화 결과에 removed가 있다(퇴사자도 지워진다고 읽힌다) | 동기화는 지우지 않는다. LDAP에서 지운 사용자는 전체 동기화 뒤에도 남고, 나중에 조회될 때 정리된다 | 실습: 전체 동기화 결과 `removed: 0`, 사용자는 그대로. 소스 `LDAPStorageProviderFactory.java`의 TODO 주석 |
| 248 | 중 | `storeUserPasswordInDatabase`를 켜면 비밀번호를 임시로 LDAP 인증에 쓴다 | 26.8.4 소스 전체에 이 이름이 없다. Kerberos의 자격 위임은 `gss delegation credential` 매퍼이고 26.8에서 사용 중단됐다 | 소스 검색 0건, UPG 26.8.0 |
| 89~114 | 상 | 인프라 설정용 YAML 예시 | Keycloak에 그런 형식은 없다. 값도 틀렸다. `searchScope`는 `1`이나 `2`인데 `Subtree`를 넣으면 201로 저장된 뒤 조회할 때마다 서버 안에서 실패하고, 화면에는 LDAP 사용자가 그냥 없는 것처럼 보인다 | 실습: 로그에 `NumberFormatException`, 검색 결과는 빈 목록 |
| 113, 118 | 하 | `useTruststoreSpi: ldapsOnly` | 화면의 값은 Always와 Never 둘뿐이고 항목 자체가 사용 중단됐다 | 문서 ADM "Connecting to LDAP over SSL" |
| 80 | 중 | RDN LDAP attribute는 일반적으로 `cn` | AD만 `cn`이다. 나머지 공급자의 기본값은 `uid`다 | 소스 `LdapSettingsGeneral.tsx` 36~85줄 |
| 150 | 중 | UNSYNCED는 "LDAP 비밀번호로 로그인하고 프로필은 Keycloak에만" | Keycloak에서 비밀번호를 바꾸면 로컬에 저장되고, 그때부터 LDAP 비밀번호로는 들어올 수 없다 | 실습 |
| 244 | 중 | 흐름에서 Kerberos를 Alternative로 두는 구성을 직접 한다 | 기본은 DISABLED다. Kerberos를 켠 LDAP 공급자를 만들면 Keycloak이 ALTERNATIVE로 바꾸고, 지우면 되돌린다 | 실습 |
| 240 | 중 | `AuthServerWhitelist`, `AuthNegotiateDelegateWhitelist` | 지금 이름은 `AuthServerAllowlist`, `AuthNegotiateDelegateAllowlist`다. 옛 이름이 없어진 버전은 확인 필요 | https://chromeenterprise.google/policies/auth-server-allowlist/ |
| 289, 293 | 하 | SCIM 생성의 응답은 200, 이벤트는 `USER_CREATE` | 생성은 201이다. Keycloak에 `USER_CREATE`라는 이벤트는 없고, 관리 이벤트의 자원 종류가 USER이고 동작이 CREATE다 | 실습, 소스 `EventType.java` |

161, 209줄의 "AD는 `whenChanged` 기반"은 맞다. 기본 매퍼 modify date가 조건의 이름을 바꿔 준다(소스 `UserAttributeLDAPStorageMapper.java` 514줄). AD가 아닌 서버에서는 `createTimestamp`와 `modifyTimestamp`로 찾는다(실습). 고치다가 틀리게 만들지 않도록 적어 둔다.

### 2. 낡은 것

- 연결 풀의 세부 설정은 26.0부터 JVM 시스템 속성으로만 바꾼다. 연결 시간 제한은 기본 5초다(26.4).
- LDAP이 죽어도 로컬 사용자는 조회된다. LDAP 사용자는 비활성, 읽기 전용으로 보인다(26.4).
- 새 사용자를 하위 위치에 만드는 Relative User Creation DN(26.2), LDAP이 비밀번호를 바꾸라고 하면 따르는 Enable LDAP password policy(26.6), LDAP에서 사라진 사용자를 조회 때 지울지 정하는 Remove invalid users during searches가 있다.
- READ_ONLY라도 가져온 사용자의 속성 가운데 LDAP 매퍼가 맡지 않는 것은 고칠 수 있다(26.8.3).
- Kerberos 비밀번호 로그인은 허용한 realm만 받는다(26.8.3).

### 3. 근거가 없거나 지나치게 단정한 것

- 193줄 "AD는 `memberOf`를 indexing하는 경우가 많아 빠르다"는 출처가 없다. 확인 필요. 중첩 그룹까지 읽는 세 번째 방식 `LOAD_GROUPS_BY_MEMBER_ATTRIBUTE_RECURSIVELY`(AD 전용)도 빠졌다.
- 122줄 "실패 사유 상위 세 가지"는 출처가 없다.
- 270줄의 SCIM for Keycloak은 제3자 확장인데 254줄의 "공식 통합 진행 중"과 이어져 공식 기능처럼 읽힌다. 화면 이름(SCIM Integration)과 26.8에서 도는지는 확인 필요. 공식 블로그(https://www.keycloak.org/2026/04/scim-as-experimental-feature)는 "어떤 SCIM 클라이언트로든 Realm의 사용자와 그룹을 관리한다"고 받는 쪽만 설명한다.

### 4. 처음 배우는 사람이 막힐 자리

- 68~83줄: LDAP을 모르는 독자에게 DN, Base DN, Bind, RDN, objectClass, 검색 범위가 표의 칸으로만 나온다. 회사 조직도를 닮은 나무, 한 사람이 가진 주소(DN), "로그인해 보는 것"인 바인드를 그림 하나와 실제 항목 하나로 먼저 보여 줘야 한다.
- 152~162줄: LDAP, Keycloak DB, 메모리 캐시라는 세 자리를 구분하지 않아 가져오기, 동기화, 캐시가 뒤섞인다. "무엇이 어디에 있고 언제 새로워지는가"를 표 하나로 정리한다.
- 224~250줄: 티켓, keytab, principal이 풀이 없이 나온다. Kerberos의 realm과 Keycloak의 Realm이 이름만 같은 다른 것이라는 말이 꼭 필요하다. 230줄의 "티켓 증명서"는 쓰지 않는 말이다(서비스 티켓).
- 256~304줄: SCIM에서 누가 부르고 누가 받는지(Client와 Service Provider)를 먼저 그린다. 262~266줄의 표는 Keycloak을 부르는 쪽에만 두어서, 공식 SCIM API 이야기를 붙이면 역할이 뒤집힌다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- 58~62줄의 비교표가 14장 1절에 한 번 더 나온다.
- OAuth 18장 255줄은 UNSYNCED를 "초기 1회만 읽고 이후 로컬 관리"라고 한다. 둘 다 정확하지 않다.
- 새 OAuth 23장도 LDAP을 다룬다. 거기는 개념, 여기는 설정으로 나눈다.

### 6. 빠진 것

- 가져오기가 옮기지 않는 것(비밀번호)과, LDAP이 멈추면 그 사용자들이 로그인하지 못한다는 결론.
- 퇴사 처리. 동기화가 지우지 않으므로 언제 막히는지, 살아 있는 세션은 어떻게 되는지.
- 문제 찾기: `org.keycloak.storage.ldap`을 TRACE로 올리면 실제 검색 조건이 보인다(문서 ADM "Troubleshooting").
- SCIM을 쓰는 데 필요한 네 가지: Realm의 SCIM API 스위치(끄면 404), 서비스 계정, `manage-users`와 `view-users` 역할, 토큰의 `aud`에 `{주소}/realms/{realm}/scim/v2`(없으면 401 `Invalid token audience`). 모두 실습으로 확인했다.
- OpenLDAP에 비밀번호를 쓸 때 평문으로 저장될 수 있다는 경고(문서 ADM "Password hashing").

### 7. 살릴 것

- 두 곳에서 계정을 관리하면 생기는 세 가지 문제(27~29줄), "어디서 인증할까"와 "계정을 어떻게 만들까"의 대비(304줄)
- Edit Mode를 고르는 기준(148~149줄), 연결 시험 버튼을 먼저 누르라는 안내(122줄)
- 삭제보다 비활성이 낫다는 설명(309줄)

```text
# 가져온 사용자(hana)가 두 번째로 로그인할 때 LDAP 서버에 남은 기록
BIND dn="cn=admin,dc=saessak,dc=example"
SRCH base="ou=people,dc=saessak,dc=example" filter="(entryUUID=871de220-...)"
BIND dn="uid=hana,ou=people,dc=saessak,dc=example"
# Keycloak DB의 credential 표에서 이 사용자의 행: 0개
# READ_ONLY에서 비밀번호를 바꾸면 400 "Can't reset password as account is read only"
```

---

## 14장. Identity Brokering

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 98~109 | 상 | 카카오를 OpenID Connect v1.0 유형으로 등록하고 User Info URL에 `/v2/user/me`를 적는다 | 로그인이 502로 끝난다. OIDC 유형은 User Info 응답의 최상위 `sub`을 읽는데 이 주소에는 `sub`이 없다. OIDC용 주소는 `https://kapi.kakao.com/v1/oidc/userinfo`다 | 실습(모의 서버), 소스 `OIDCIdentityProvider.java` 632줄, 카카오 discovery |
| 109, 111 | 상 | 카카오는 JWKS를 제공하지 않으니 서명 검증을 끈다 | 제공한다. discovery 문서에 `jwks_uri`와 RS256이 있고, 주소를 넣으면 Keycloak이 서명 검증을 켠 채로 설정을 채운다. 끄면 서명이 엉터리인 ID 토큰도 받아들인다. 코드 흐름에서는 토큰을 TLS로 직접 받아 오므로 곧바로 뚫리는 구멍이라고 쓰면 과장이다. 끌 까닭이 없다고 쓴다 | https://kauth.kakao.com/.well-known/openid-configuration , 실습(`import-config` 결과 `validateSignature: true`) |
| 111~126 | 상 | OAuth v2 유형이 더 안정적이고, 이메일은 매퍼로 꺼낸다 | 이 유형은 ID Claim을 반드시 적어야 한다. 기본값 `sub`이 응답에 없으면 500이 난다. ID Claim `id`, Email Claim `kakao_account.email`, Name Claim `kakao_account.profile.nickname`을 적으면 된다 | 실습(모의 서버): 로그 `NullPointerException: id must not be null`. 문서 ADM "OAuth v2 identity providers" |
| 137 | 중 | 네이버는 OIDC가 아니다 | discovery 문서를 내놓는다(인가 주소는 `/oauth2/authorize`로 옛 주소와 다르다). 다만 User Info가 `response` 안에 값을 넣어 주므로 불러온 설정 그대로는 502가 난다. OAuth v2 유형에 `response.id`, `response.email`, `response.name`을 적는 방법은 동작했다 | https://nid.naver.com/.well-known/openid-configuration , 실습(모의 서버). 실제 네이버에서는 확인 필요 |
| 264 | 상 | 매퍼는 로그인마다 다시 평가되므로 그룹에서 빠지면 다음 로그인에 Role도 회수된다 | Sync Mode가 FORCE일 때만 그렇다. 관리 콘솔의 기본값은 Import라서 처음 만들 때 준 역할이 그대로 남는다 | 실습: 바깥에서 역할을 뺀 뒤 IMPORT는 역할 유지, FORCE는 회수 |
| 251 | 상 | Username Template으로 이름을 나누면 같은 이메일의 충돌을 막는다 | 막지 못한다. 이메일은 사용자명과 따로 비교한다 | 실습: 템플릿을 걸어도 `User with email ... already exists` |
| 233~237 | 중 | Sync Mode는 셋이고 LEGACY가 IdP 설정을 따른다 | 매퍼에서 고르는 값은 넷이고, IdP 설정을 따르는 것은 INHERIT(기본값)다. LEGACY는 옛 버전의 동작이다 | 문서 ADM "Mapping claims and assertions" |
| 174~186 | 중 | 이메일이 겹칠 때만 Review Profile을 거친다. 확인 방법에 이메일이 없다 | Review Profile이 맨 앞이다. 다음이 Create User If Unique이고, 겹치면 Handle Existing Account로 간다. 이메일, 이름, 성이 다 있으면 Review Profile 화면은 뜨지 않는다(기본값 `missing`) | 실습(흐름 목록과 화면) |
| 192~195 | 중 | 하위 단계 "두 가지"로 셋을 나란히 적음 | Confirm link는 먼저 거치는 단계(REQUIRED)이고, 그다음 본인 확인 방법이 이메일과 재인증 둘(ALTERNATIVE)이다 | 실습(흐름 목록) |
| 27 | 중 | 사용자는 외부 IdP에 있고 Keycloak은 링크만 유지한다 | 첫 로그인 때 Keycloak DB에 사용자를 만들고 거기에 링크를 붙인다 | 실습 |
| 73 | 중 | Microsoft는 Entra 앱 등록과 다르다(공용 계정) | Entra의 App registrations에서 등록한다. Tenant ID를 적으면 회사 하나로 좁힐 수 있다 | 문서 ADM "Microsoft", 소스 `MicrosoftIdentityProvider.java` 62~66줄 |
| 74, 75, 80, 81 | 하 | Instagram, LinkedIn(OAuth2), PayPal(OIDC), OpenShift(OIDC) | LinkedIn은 OIDC다. PayPal과 Openshift v4는 OAuth2 기반이고 v3는 26.1에서 없어졌다. Instagram은 26.3부터 기본으로 꺼져 목록에 나오지 않는다 | 실습(공급자 목록), 소스의 상속 관계 |
| 126, 224 | 하 | JsonPath로 꺼낸다 | JSONPath 문법이 아니다. 점으로 잇고 배열은 `[0]`으로 가리킨다 | 문서 ADM "Mapping claims and assertions" |
| 220 | 하 | External Keycloak Role to Role | 이름은 External Role to Role이고 Keycloak OpenID Connect 유형에만 있다 | 소스 `ExternalKeycloakRoleToRoleMapper.java` 97줄 |
| 243~249 | 하 | `kakao_12345`를 만들려고 `kakao_${ALIAS}_${CLAIM.id}`를 쓴다. Target은 둘 | 결과가 `kakao_kakao_12345`가 된다. Target은 LOCAL, BROKER_ID, BROKER_USERNAME 셋이다 | 실습(매퍼 설정 목록) |

### 2. 낡은 것

- 매퍼로 관리 권한이 있는 역할을 주는 것이 기본으로 막힌다(26.8.0, 실습 403). 262줄의 Role `admin` 예시를 바꾼다.
- 계정을 이메일로 연결해도 이메일이 확인된 것으로 표시되지 않는다(26.8.0). 자동 연결은 확인된 이메일이거나 Trust Email을 켰을 때만 된다(26.8.2). 사용자가 Review Profile에서 이메일을 고치면 이메일로 확인하는 길은 쓸 수 없다(26.3).
- Trust Email을 켜도 바깥 IdP가 `email_verified=false`라고 하면 따른다(26.3, 26.8.3).
- Twitter 공급자는 26.7부터 없어질 예정이고 일반 OAuth v2 유형으로 옮기라고 한다. 일반 OAuth v2 유형 자체는 26.3에 들어왔다.
- alias는 만든 뒤에 바꿀 수 없다(26.7). `acr_values`는 바깥 IdP로 저절로 넘어가지 않는다(26.4).
- 한 IdP를 여러 조직에 연결할 수 있다(26.8).

### 3. 근거가 없거나 지나치게 단정한 것

- 111줄 "실무에서는 더 안정적이다"는 근거가 없다.
- 160줄 Want AuthnRequests Signed "On(권장)"은 이유가 없다. 상대가 그 서명을 확인하려면 우리 Realm의 인증서를 등록해야 한다는 말이 함께 필요하다.
- 85~88줄의 Google 콘솔 메뉴 경로는 확인하지 못했다. 확인 필요.

### 4. 처음 배우는 사람이 막힐 자리

- 33~53줄: 브라우저가 옮기는 요청과 서버끼리 하는 요청이 한 그림에 섞여 있다. 앱이 Keycloak에 보내는 인가 요청과 Keycloak이 바깥에 보내는 인가 요청이 따로 있다는 것(code도 둘)을 말로 먼저 푼다.
- 170~195줄: "첫 로그인"이 왜 특별한지 상황이 없다. 이미 이메일로 가입한 사람이 구글로 들어오는 장면을 놓고, 남의 이메일로 구글 계정을 만든 사람이 들어오면 무슨 일이 나는지까지 보여 줘야 확인 단계의 이유가 보인다.
- 233~239줄: Sync Mode를 IdP에서 정하고 매퍼에서 덮어쓴다는 관계가 없다.
- 90줄: alias가 redirect URI에 들어가므로 나중에 바꾸면 바깥 등록도 어긋난다는 이유를 붙인다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- 9장 3절과 겹친다(9장 5절 참고). 13장의 비교표와도 겹친다.
- OAuth 16장 210줄 표는 네이버의 OIDC를 X로, 카카오를 "일부"로 적는다. discovery 문서와 어긋난다. OAuth 새 20장과 이 장의 값을 맞춘다.
- OAuth 18장 186줄은 카카오를 "OpenID Connect v1.0에 Discovery URL"로 안내한다. 14장보다 이쪽이 맞다. 같은 장의 공급자 목록에는 없어진 openshift-v3가 남아 있다.

### 6. 빠진 것

- 계정 연결의 위험과 Trust Email의 뜻. 이 장에서 보안에 가장 큰 결정인데 설명이 없다.
- 카카오처럼 성을 주지 않는 IdP로 들어오면 Last name을 묻는 화면이 뜬다(실습). 이름을 어떻게 받을지 정해야 한다.
- 로그인 화면을 거치지 않고 특정 IdP로 보내는 `kc_idp_hint`, 이미 연결된 계정 보기와 끊기, Post login flow, 로그아웃을 바깥까지 전할지.
- 바깥 IdP가 준 토큰을 앱이 꺼내 쓰는 방법(Identity Brokering API).

### 7. 살릴 것

- 브로커링과 연동을 고르는 네 줄(59~62줄), "어떤 소셜이든 앱은 Keycloak 토큰만 본다"(55줄)
- redirect URI 형식(90줄, 실습에서 그대로 쓰임), 메타데이터로 한 번에 채우기(164줄), Entra ID 등록 순서(145~149줄)
- 상황별 정책 표의 틀(199~204줄. 칸의 설정값은 돌려 보지 않았으므로 실습으로 확인하고 싣는다), IMPORT와 FORCE를 고르는 기준(239줄)

```text
# 같은 이메일(junho)이 이미 있을 때의 실제 화면
"Account already exists"  User with email junho@saessak.example already exists. How do you want to continue?
  [Review profile] [Add to existing account]
Add to existing account를 누르면 "Link Partner" 화면이 뜨고 확인 메일이 간다(메일 설정이 있을 때)
```

---

## 15장. SPI로 Keycloak 확장

컴파일 결과: 214~243줄의 `NoopEventListenerFactory`는 26.8.4 의존성(keycloak-core, server-spi, server-spi-private, services, jakarta.ws.rs-api 3.1.0, release 17)으로 오류 없이 컴파일됐고, 내 서버에서 등록됐다.

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 16, 173~175 | 상 | Quarkus의 모듈 격리 때문에 클래스로더 충돌이 난다 | 거꾸로다. 격리가 없어서 충돌한다. 서버 전체가 클래스로더 하나를 쓰고, `providers/`의 JAR이 내장 라이브러리보다 먼저 읽힌다. "Quarkus로 바뀌면서 더 엄격해졌다"는 설명도 함께 지운다 | 문서 DEV "Registering provider implementations"("not loaded in isolated classloaders"), PROV("There is a single class loader for the entire application") |
| 195~200 | 상 | Gradle의 `implementation`에 두면 JAR에 포함된다 | 포함되지 않는다. 글의 설정으로 만든 JAR에는 내 클래스만 있었다. 26.8.4 배포본에도 okhttp가 없으므로 실행하면 클래스를 찾지 못한다. 필요한 라이브러리 JAR을 `providers/`에 함께 복사하거나 하나로 합쳐야 한다 | 실제 빌드(`java-library`, okhttp 4.12.0), 배포본 파일 검색, PROV "Using third-party dependencies" |
| 125~133 | 상 | Dockerfile 예제 | 빌드 단계에 `KC_DB`가 없다. 이 이미지를 Postgres로 띄우면 시작하지 못한다 | `start --optimized --db=postgres`의 검사 결과: `build time options have values that differ from what is persisted ... kc.db`. CONT의 예제에는 `ENV KC_DB=postgres`가 있다 |
| 121 | 중 | `--optimized`를 빼면 기동할 때마다 Augmentation이 일어난다 | 빌드 옵션이나 JAR이 바뀌었을 때만 다시 만든다. 컨테이너는 새로 만들 때마다 처음 상태라서 매번 걸리는 것이다 | 소스 `AbstractAutoBuildCommand.java`의 `requiresReAugmentation()`. 두 번 띄워 재 보지는 못했다. 확인 필요 |
| 208 | 중 | `kc.sh start-dev` 뒤 `/q/dev-ui`를 연다 | 404다. 배포본에는 Quarkus Dev UI가 없다 | 내 서버 |
| 44 | 중 | 9.x 이하의 `UserFederationProvider`가 26.x에서 제거됐다 | 2.4.0까지 있었고 2.5.0에서 제거됐다 | 문서 DEV "Migrating from an earlier user federation SPI" |
| 255, 40 | 중 | `OIDCProtocolMapper`, `SAMLProtocolMapper`, `StickySessionEncoder` | 없는 이름이다. `AbstractOIDCProtocolMapper`에 `OIDCAccessTokenMapper` 같은 인터페이스를 더하고, SAML은 `AbstractSAMLProtocolMapper`와 `SAMLAttributeStatementMapper`다. 마지막 것은 `StickySessionEncoderProvider`다 | 소스 |
| 99 | 중 | `spi-authenticator-my-auth-api-url` | 26.3부터 구분자는 줄표 두 개다: `spi-authenticator--my-auth--api-url`. 옛 형식도 아직 읽히지만 사용 중단이다. 값은 시작할 때 읽으며 `kc.sh build`가 필요한 것은 `enabled`, `provider`, `provider-default`뿐이다 | UPG 26.3.0, PROV, 소스 `MicroProfileConfigProvider.java`, `PropertyMappers.java` 96~105줄 |
| 42 | 하 | Server Developer Guide에 전체 목록이 있다 | 문서에는 목록이 없고 관리 콘솔의 Provider info를 보라고 한다 | 문서 DEV "Available SPIs" |
| 165 | 하 | Server Info의 Providers 탭 | master Realm 첫 화면의 Provider info 탭이다 | 소스 `js/apps/admin-ui/src/dashboard/Dashboard.tsx` |
| 245 | 하 | Events의 Config에서 고른다 | Realm settings, Events, Event listeners 순서다 | 소스 `EventsTab.tsx` |
| 284 | 하 | 로그 `Provider <id> initialized`를 확인한다 | 그런 로그는 찍히지 않는다. 찍히는 것은 아래 3절의 경고다 | 내 서버 로그 |

### 2. 낡은 것

- 의존성 버전 26.0.0과 이미지 26.0. 컨테이너의 Java는 21이다.
- Factory 사이의 순서는 `dependsOn()`으로 밝힌다(26.1). 95줄의 `postInit()` 안내는 순서가 정해져 있지 않다는 말이 빠져 위험하다(DEV "Provider factory lifecycle").
- 공식 시험 도구인 Keycloak Test Framework가 지원 기능이 됐다(26.6). 확장에서 트랜잭션을 다시 시작하면 안 된다(26.7).

### 3. 근거가 없거나 지나치게 단정한 것

- 25줄 "업그레이드와 커스텀 로직을 분리한다"는 이 장의 대표 예에 맞지 않는다. Authenticator, EventListener, ProtocolMapper, Theme, RealmResource는 모두 내부 SPI다(소스에서 각 Spi 클래스의 `isInternal()`이 true). 등록하면 `KC-SERVICES0047: ... is implementing the internal SPI ... This SPI is internal and may change without notice` 경고가 찍힌다(내 서버에서 인증기와 이벤트 리스너로 확인). 공개된 것은 User Storage, Theme Selector, Theme Resource 쪽이다. 버전을 올릴 때마다 다시 컴파일하고 시험해야 한다는 말이 필요하다.
- 120줄 "수십 초": 맥에서 14초와 19초, 메모리 1GB 컨테이너에서 109초가 걸렸다. 조건을 함께 적는다.
- 264줄 "거의 예외 없이".

### 4. 처음 배우는 사람이 막힐 자리

- 21줄: ServiceLoader를 모르는 독자에게 SPI가 무엇인지 잡히지 않는다. "콘센트 모양을 정해 두면 맞는 플러그를 꽂을 수 있다" 같은 그림 하나와, 인터페이스를 적은 파일을 서버가 읽어 구현을 찾는 과정을 두세 문장으로 잇는다.
- 120줄: Augmentation이 무엇을 미리 해 두는 일인지 없다.
- 97~99줄: `Config.Scope`(서버 설정)와 16장의 `AuthenticatorConfigModel`(흐름마다 다른 설정), `ProviderConfigProperty`(입력 칸의 정의)가 서로 다른 것임을 밝힌다. 관계를 밝히지 않은 비슷한 용어다.
- 202줄: Shade와 relocation이 풀이 없이 나온다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- 2장 235줄은 "JAR 하나를 `providers/`에 떨구면 추가된다"고 해서 build 이야기가 빠져 있다.
- 24장의 이벤트 설명과 이어져야 하는데 리스너의 몸통이 비어 있다.

### 6. 빠진 것

- 실제로 동작하는 리스너. 빈 골격만 있다. 바깥으로 보내는 일이 로그인을 늦추거나 막지 않게 하는 방법, 저장이 취소된 일의 이벤트가 나가지 않게 하는 방법을 함께 다뤄야 한다. 확인 필요.
- 믿을 수 없는 JAR을 넣지 말라는 경고. 확장은 DB와 모든 설정을 읽을 수 있다(PROV).
- 업그레이드 때 확장을 어떻게 시험하는지.

### 7. 살릴 것

- Factory와 Provider의 차이 표와 그림(50~81줄), `META-INF/services` 구조(143~159줄), 안 보일 때 살피는 표(167~171줄)
- 가장 작은 리스너 골격(214~243줄, 컴파일과 등록 확인)
- 배포 흐름 그림(107~114줄), 멀티 스테이지 이미지라는 틀, 관심사별로 모듈을 나누라는 조언(277줄)

---

## 16장. 커스텀 Authenticator

컴파일 결과: 세 파일(210~281, 283~362, 366~381줄)이 26.8.4 의존성으로 모두 컴파일됐다. 실행하면 아래 문제가 나온다. 내 서버의 흐름에 넣어 로그인해 보았다.

### 1. 틀린 것

| 줄 | 급 | 글에 적힌 내용 | 맞는 내용 | 근거 |
|---|---|---|---|---|
| 326~328 | 상 | 설정이 null일 걱정은 Factory의 기본값이 없애 준다 | 기본값은 입력 칸에 미리 채우는 값일 뿐이다. 관리자가 설정을 저장하지 않으면 `getAuthenticatorConfig()`가 null이라 사번을 내는 순간 모든 로그인이 오류로 끝난다. 173~175줄의 조각은 null을 처리하는데 전체 코드는 하지 않는다 | 내 서버: `NullPointerException: Cannot invoke "AuthenticatorConfigModel.getConfig()" because "config" is null` |
| 330~343 | 상 | 사번을 검증한 뒤 부서를 사용자 속성에 저장한다 | 입력한 사번이 지금 로그인하는 사람의 것인지 비교하는 자리가 없다. 남의 사번을 넣어도 통과하고 그 사람의 부서가 토큰에 실린다. 부서로 권한을 나누면 권한을 훔칠 수 있다 | 코드, 내 서버(다른 사람의 사번으로 통과하고 `department` 클레임이 나옴) |
| 74, 77 | 중 | `attempted()`는 조건에 해당하지 않거나 사용자가 고르지 않았을 때 넘기는 것 | ALTERNATIVE일 때만 넘어간다. REQUIRED에서는 로그인이 실패하는데 그 말이 없다. 예제의 Factory는 REQUIRED와 DISABLED만 허용하므로, 넘기려면 `success()`를 불러야 한다 | 실습: `attempted()`를 부르는 내장 단계를 REQUIRED로 두자 `Invalid username or password.` |
| 199 | 중 | Passkey 또는 사번을 Alternative로 묶는 배치 | 예제의 `getRequirementChoices()`(244줄)가 ALTERNATIVE를 내주지 않아 고를 수 없다 | 내 서버(선택지가 REQUIRED, DISABLED) |
| 128, 321, 335 | 중 | `setError("missingEmployeeNumber")`로 오류를 보여 준다 | 메시지 파일을 만들지 않아 화면에 `missingEmployeeNumber`가 그대로 나온다. `theme-resources/messages/`에 문구를 넣어야 한다 | 내 서버 |
| 75 | 중 | `forceChallenge()`는 재시도할 수 없는 단일 Challenge | Requirement와 상관없이 응답을 돌려보낸다는 뜻이다. 재시도와는 상관이 없다 | 소스 `AbstractAuthenticationFlowContext.java` |
| 73 | 중 | `failure()`는 로그인을 끝낸다 | ALTERNATIVE 단계가 `authenticate()`에서 부르면 다음 후보로 넘어간다 | 소스 `DefaultAuthenticationFlow.java` 324~332줄 |
| 41 | 중 | CONDITIONAL은 조건 분기 하위 흐름 안에서 쓴다 | 하위 흐름 자체에 거는 값이다. 단계에는 걸 수 없다 | 실습(선택지 목록), 문서 ADM "Requirement" |
| 188 | 중 | 기본 browser 흐름은 수정할 수 없다 | 단계를 더하고 뺄 수 없을 뿐 Requirement와 설정은 바꿀 수 있다 | 실습 |
| 189 | 하 | Employee Number Authenticator를 고른다 | 코드(234줄)가 내놓는 이름은 Employee Number Validator다 | 내 서버 |
| 148 | 하 | `ProviderConfigProperty`가 setter 체인을 지원한다 | setter가 값을 돌려주지 않아 이어 부를 수 없다. 이어 쓰려면 `ProviderConfigurationBuilder`를 쓴다 | 소스 `ProviderConfigProperty.java` 143~170줄 |

### 2. 낡은 것

- 브루트 포스 보호 대상이 비밀번호, OTP, 복구 코드로 한정됐다(26.6). 직접 만든 단계의 실패는 세지 않는다.
- 로그인 도중 이미 정해진 사용자를 바꾸면 예외가 난다. `clearUser()`는 사용 중단됐고 `resetFlow()`를 부른 뒤 바로 돌아가야 한다(26.8.3).
- 바깥 HTTP를 부르는 `SimpleHttp`가 `org.keycloak.http.simple`로 옮겨졌다(26.4). 로그인 화면 메시지에 HTML을 쓸 수 없다(26.5).

### 3. 근거가 없거나 지나치게 단정한 것

- 30줄 "Authenticator는 요청마다 새로 만들어진다": 문서는 "보통 싱글턴"이라고 한다(DEV "Terms"). `create()`에서 무엇을 돌려줄지는 만드는 사람이 정한다. 상태를 필드에 두면 안 된다는 결론이 더 중요하다.
- 77줄 "초심자가 가장 자주 틀리는 부분".

### 4. 처음 배우는 사람이 막힐 자리

- 45~77줄: 상태 그림과 메서드 표가 먼저 나온다. 화면을 띄우고(`challenge`), 사용자가 내고(`action`), 틀리면 같은 화면을 다시 띄우고(`failureChallenge`), 맞으면 넘어가는(`success`) 한 번의 왕복을 먼저 이야기로 푼다.
- 348~357줄: `requiresUser`, `configuredFor`, `setRequiredActions`와 Factory의 `isUserSetupAllowed`가 설명 없이 지나간다. 준비되지 않은 사용자에게 등록 화면을 띄우는 장치가 이 넷이다.
- 393~403줄: 그림이 "토큰에 department 클레임"으로 끝나지만 매퍼를 만들어야 나온다는 말은 그림 뒤에 있다.
- 95줄: 템플릿 파일을 프로젝트의 어디에 두는지(`src/main/resources/theme-resources/templates/`)와 최종 JAR의 모습을 보여 준다.

### 5. 다른 장이나 OAuth 스터디와 겹치거나 어긋나는 것

- 34~41줄의 Requirement 표가 10장과 겹치고 뜻이 어긋난다(10장 5절).
- 114~115줄이 뒤에 나오는 18장(테마)의 `template.ftl`에 기댄다. 새 목차 의견 5를 본다.
- 10장 176줄이 약속한 IP 인증기가 여기 없다.

### 6. 빠진 것

- 실패 횟수 제한. 글의 인증기는 여섯 번 틀려도 `numFailures`가 0이었다(내 서버). 직접 세거나 막아야 한다.
- 속성을 User Profile에 선언하는 일. 선언하지 않으면 토큰에는 나오는데 관리 콘솔과 Admin API에는 보이지 않는다(내 서버). 공식 문서는 신원 확인에 쓰는 속성을 사용자가 고치지 못하게 하라고 경고한다(DEV "Authentication SPI").
- 바깥 API가 느리거나 죽었을 때의 동작. 160~176줄은 `timeoutMs`를 설명하지만 전체 코드(254~260, 330줄)에는 시간 제한이 없다. 사용자 입력을 주소에 그대로 붙이는 것(374줄)도 고친다.
- 빌드 파일, 배포 명령, 시험 코드. 새 목차의 "테스트"는 Keycloak Test Framework로 쓴다.
- 조건을 직접 만드는 방법(`ConditionalAuthenticator`의 `matchCondition`).

### 7. 살릴 것

- 인터페이스 둘의 책임 표(25~28줄), 상태 그림(49~64줄, 이야기 뒤로 옮긴다)
- 폼과 `url.loginAction`이 `action()`으로 돌아오는 설명(114줄, 내 서버에서 그대로 동작)
- 배치 형태 표(195~200줄), 흐름마다 다른 설정이 왜 필요한지(144줄)
- 디버그 로그 켜기(204줄). `check execution: '...', requirement: 'REQUIRED'`, `authenticator SUCCESS: ...`처럼 단계마다 찍힌다(내 서버).

---

## 새 목차에 대한 의견

12~22장만 보았다. 학습에 차이가 나는 것만 적는다.

1. 13장의 "바깥 토큰 들이기"를 18장 뒤쪽으로 옮긴다. JWT Authorization Grant는 IdP를 등록하고 사용자를 그 IdP에 미리 연결해 두어야 돈다(실습에서 연결 전에는 `User not found`). IdP 등록과 계정 연결을 배우는 곳이 18장이라, 13장에서 읽으면 앞에 없는 개념에 기대게 된다. 13장에는 한 문단과 링크만 둔다.
2. 13장의 "대리 로그인"은 토큰 교환의 한 갈래가 아니라고 첫머리에서 밝힌다. 지원되는 방법은 관리 콘솔과 Admin API의 Impersonate이고, 토큰 교환의 `requested_subject`는 사용 중단된 legacy에만 있다. 절을 "서비스가 서비스를 부를 때(표준 교환)", "관리자가 사용자 화면을 볼 때(대리 로그인)", "사용자가 앱에 맡길 때(위임, preview)"로 나누면 옛 글의 혼동이 풀린다.
3. 12장의 "SAML IdP를 뒤에 두기"를 18장의 "기업 IdP"로 합친다. 첫 로그인 처리, 매퍼, Trust Email을 모르면 끝까지 따라 할 수 없고, 옛 글처럼 같은 화면을 두 번 설명하게 된다. 12장은 Keycloak이 IdP인 쪽만 맡는다.
4. 14장의 "단계 올리기"를 16장 끝으로 옮긴다. 단계를 올릴 두 번째 수단을 16장에서 배우기 때문이다. 그 대신 14장에 "사용자가 준비하지 않은 단계를 만나면"을 넣는다. 16장의 "강제하는 방법"이 이 규칙에 통째로 기댄다(12장 6절의 표).
5. 22장(테마)을 19장 앞이나 20장 앞으로 옮긴다. 20장의 예제가 템플릿, 메시지 파일, 테마 자원을 쓴다. 옛 16장도 뒤에 나오는 테마 장에 설명을 미뤘고, 메시지 파일이 빠진 채 끝났다. 테마는 Java 없이도 할 수 있어 6부의 첫 장으로도 알맞다.
6. 해시와 필수 작업을 한 곳에 모은다. 새 목차는 7장(비밀번호 해시, 임시 비밀번호와 필수 작업)과 15장(해시, 필수 작업)에 둘 다 있다. 옛 5장과 11장이 같은 오류를 두 번 낸 자리다. 7장에 모으고 15장은 정책과 잠금만 맡는다. 거꾸로 7장의 "OTP, Passkey 등록"은 16장에 맡긴다. 등록한 수단이 로그인에서 언제 쓰이는지는 14장의 흐름을 알아야 설명된다. 15장의 "잠금 풀기"는 임시와 영구를 절로 나눈다.
7. 17장은 첫 절에서 세 방향을 그림 하나로 보여 준다. 읽어 오기(LDAP), 넘겨받기(SCIM), 로그인 맡기기(브로커링)다. SCIM이 LDAP 장의 마지막 절에 이름만 있으면 LDAP의 기능으로 읽힌다. 장 제목에도 SCIM을 드러낸다.
8. 18장에서 "첫 로그인 처리"를 구글 바로 뒤로 당긴다. 카카오에서 성을 묻는 화면이 뜨는 까닭과 이메일이 겹칠 때의 화면을 설명하려면 먼저 알아야 한다. 계정 연결의 위험을 이 절에서 다룬다.
9. 빠진 주제가 둘 있다. 클라이언트 정책은 13장(범위를 늘리지 못하게 막기), 14장(흐름 고르기), 6장(시크릿 교체)이 모두 쓰는데 설명하는 장이 없다. 5장이나 6장에 절 하나가 필요하다. Workflows(26.6에서 지원 기능)는 "모두에게 필수 작업 걸기", "오래 안 쓴 계정 끄기"의 지금 답인데 목차에 없다. 27장이 알맞다.
10. 19장의 예제가 이벤트 리스너인데 이벤트는 29장에서 배운다. 19장 앞머리에 이벤트가 무엇이고 어디서 보는지 한 절을 두거나, 관리 콘솔의 이벤트 화면을 먼저 보여 준다.

---

## 가장 심각한 오류 10개

막으려던 것이 조용히 뚫리는 것을 앞에, 따라 하면 바로 실패가 보이는 것을 뒤에 두었다.

1. 12장 162줄: `CONFIGURE_WEBAUTHN`은 없는 이름이다. API가 204로 받고 버려서, 강제한 줄 알지만 모두 2단계 없이 로그인한다.
2. 14장 264줄: 바깥 그룹에서 빠지면 Role도 회수된다고 했지만, 기본값(Import)에서는 그대로 남는다. FORCE일 때만 회수된다.
3. 16장 312~346줄: 예제 인증기가 사번의 주인을 확인하지 않아 남의 부서가 토큰에 실린다. 설정을 저장하지 않으면 NullPointerException으로 모든 로그인이 막힌다.
4. 10장 81줄: REQUIRED와 섞인 ALTERNATIVE는 나중에 평가되는 것이 아니라 아예 평가되지 않는다. 곁에 둔 검사가 서버 로그에 경고만 남기고 빠진다.
5. 9장 184~245줄: 토큰 교환의 기능 이름이 틀리고 클라이언트 스위치 이야기가 없어, 글대로 하면 세 시나리오가 모두 400이다. 모바일 앱에 시크릿을 두라고도 안내한다.
6. 14장 98~126줄: 카카오를 표대로 등록하면 로그인이 502로 끝나고, 권한 OAuth v2 방식도 ID Claim 설명이 없어 500이 난다. "JWKS 미제공"이라 서명 검증을 끄라는 말도 사실이 아니다.
7. 11장 210~247줄: `DELETE /attack-detection/...`은 영구 잠금을 풀지 못하는데 상태 조회는 풀린 것처럼 나온다. 사용자를 다시 Enabled로 바꿔야 한다.
8. 13장 154, 197, 215, 252~293줄: 가져온 뒤에도 로그인마다 LDAP을 보고, 그룹은 바로 반영되지 않고, 동기화는 삭제를 따라가지 않는다. 공식 SCIM 기능은 방향이 반대다(바깥이 Keycloak을 부른다).
9. 10장 209~229줄: 스크립트 예제는 코드를 `authenticate(context)` 함수에 넣지 않아, 흐름에 넣으면 모든 로그인을 막는다. 콘솔에서 코드를 넣는 기능도 없다.
10. 15장 173~200줄: 클래스로더 충돌은 모듈 격리 때문이 아니라 격리가 없어서 생긴다. `implementation` 의존성도 JAR에 들어가지 않아 예제 확장이 라이브러리를 찾지 못한다.
