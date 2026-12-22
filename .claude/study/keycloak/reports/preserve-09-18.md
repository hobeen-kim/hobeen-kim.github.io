# 옛 9~15장과 18장에서 빠진 말 판정

- 견준 것: 옛 글 09~15장, 18장(커밋 `fbc133f16`)과 지금 글 1~30장. `preserve-keycloak.txt`의 목록(195건)에, 옛 글을 직접 읽고 찾은 한글로만 적힌 사실을 더했다
- 결과: 되살림 8묶음, 틀려서 뺌 17묶음, 나머지는 일부러 뺌이거나 이름만 바뀐 것
- 자리는 지금 글의 "장, 절"이다. 맡지 않은 장에 되살릴 것은 하나이고 맨 아래에 적었다

## 옛 9장 SAML과 토큰 교환

- `Binding`(HTTP-POST, HTTP-Redirect): **되살림**(12장 2절). 메타데이터 예에 `Binding`이 나오는데 풀이가 없었다. 네 Realm의 descriptor에서 두 방법의 `Location`이 같은 것을 확인했다. Artifact는 쓰는 제품이 드물어 일부러 뺌
- XML-DSIG, XML-Encryption, 어서션 암호화(`Encrypt assertions`): 일부러 뺌. 브라우저와의 구간은 TLS가 지키고, 새 글은 꼭 필요한 서명만 다룬다
- `Sign Assertions`: 일부러 뺌. 기본은 문서 서명이고 3절의 표가 "서명은 `Response`에 있다"는 것을 보인다
- `org.keycloak.protocol.saml` DEBUG 로그: 일부러 뺌. 26.8은 실패의 까닭이 이벤트와 서버 로그의 `reason`에 남는다(12장 5절)
- `workspace.example.com`의 주소들, EntityID, Documents: 이름만 바뀜(회계 프로그램, Entity ID)
- `act.sub`, `act.act`(겹친 위임): 13장 4절과 OAuth 28장으로 옮김
- 운영 채널에 바로 알리기: 13장 4절과 20장으로 옮김
- 옛 토큰 교환(v1)의 요청과 세분화 권한 모델: **틀려서 뺌**. 26.8에서 400이고 27에서 없어진다(13장 6절)

## 옛 10장 인증 흐름

- "기본에는 IP를 보는 조건이 없다": **되살림**(14장 4절). 다만 옛 글의 "그래서 SPI로 만들어야 한다"는 틀렸다. `Conditional OTP Form`의 `Skip OTP for Header`가 있고, 26.8.1부터 믿는 프록시를 거친 요청에만 통한다. 프록시 설정이 없는 실습 서버에서 무시되는 것을 확인했다
- reCAPTCHA: 맡지 않은 장이다. 맨 아래에 적었다
- "Forms는 `Required`", "`Required`가 성공해도 `Alternative`를 평가한다": **틀려서 뺌**. `forms`는 `Alternative`이고, 섞인 층의 `Alternative`는 실행되지 않는다(14장 2절)
- `Bindings` 탭: **틀려서 뺌**. 26.x의 콘솔은 흐름의 `Bind flow`로 묶는다(14장 5절)
- Script Authenticator, `AuthenticationFlowContext`, `attempted()`: 일부러 뺌. 꺼져 있는 미리 보기 기능이고, 코드는 21장이 맡는다
- `clients` 흐름의 `client_secret_basic`, `client_secret_jwt`, Signed JWT: 6장 4절로 옮김
- `authenticationFlows` JSON과 GitOps: 27장 5절(Terraform)과 25장으로 옮김. 흐름의 JSON을 통째로 보이는 것은 일부러 뺌
- Subflow, Condition - User Configured, First Broker Login의 단계 이름: 이름만 바뀜

## 옛 11장 비밀번호 정책

- Digits, Lowercase, Uppercase, Special Characters: 일부러 뺌. 섞으라고 요구하지 않는다는 권고와 함께 15장 1절에 이름만 남겼다
- `Force Expired Password Change`: 이름만 바뀜(`Expire Password`, 15장 2절)
- HIBP 목록을 금지 목록으로 쓰기: **틀려서 뺌**. 내려받는 것은 해시라 넣을 수 없다(15장 1절)
- PBKDF2-SHA512의 반복 횟수, `PasswordPolicyProvider`: 7장 2절과 3절로 옮김. 새 Realm의 기본은 Argon2다
- HOTP: 일부러 뺌. 새 글은 기본값인 TOTP만 쓴다
- Nginx, Fail2ban으로 IP 막기: 15장 4절의 "프록시나 방화벽"으로 남김. 제품 이름은 일부러 뺌
- 영구 잠금을 `DELETE`나 `Unlock`으로 푼다: **틀려서 뺌**. 횟수만 지워지고 잠긴 채다(15장 6절)
- 금지 목록 파일을 컨테이너에 넣는 법: 옛 글에도 "서버가 읽을 수 있어야 한다"뿐이었다. 이번에 15장 1절에 넣는 줄을 더했다

## 옛 12장 MFA

- 복구 코드를 새로 만들면 옛것이 못 쓰게 된다: **되살림**(16장 4절). 네 Realm에서 두 번 만들어 앞의 열두 개가 통째로 바뀌는 것과 DB에 해시만 남는 것을 확인했다
- RFC 4226, 하드웨어 토큰, Authy, NTP, SHA-512: 일부러 뺌. 시계를 맞추라는 말은 16장 2절에 있다
- "TOTP는 앞뒤 가운데 과거 번호는 받지 않는다": **틀려서 뺌**. 바로 앞의 번호도 받는다(16장 2절에서 30초씩 옮겨 확인)
- FIDO Alliance, Roaming과 Platform, Device-bound와 Synced: OAuth 26장으로 옮김
- `Authenticator Attachment`, `Require Resident Key`, `Acceptable AAGUIDs`: 일부러 뺌. 새 글은 기본값을 쓴다. 회사가 준 보안 키만 받는 설정이 필요해지면 16장 3절이 자리다
- `CONFIGURE_WEBAUTHN`, `VERIFY_WEBAUTHN`: **틀려서 뺌**. 그런 필수 작업과 이벤트가 없다(16장 5절이 앞의 것을 함정으로 다룬다)
- "이 기기 기억하기": **틀려서 뺌**. 26.8.4에는 두 번째 확인을 기기마다 건너뛰는 기능이 없다
- `finance` 역할, ACR-to-LoA, Subflow Executed: 이름만 바뀜(14장, 16장)
- 배포 전략과 KPI: 16장 7절의 순서와 등록한 사람의 수로 바뀜

## 옛 13장 사용자 연동

- 사내 인증 기관의 인증서를 쓰는 `ldaps://`: **되살림**(17장 2절). 옛 글의 `useTruststoreSpi`는 폐기 예고된 설정이라 `conf/truststores`로 바꿔 넣었다. truststore 이야기는 새 스터디 어디에도 없었다
- Firefox의 `network.negotiate-auth.trusted-uris`: **되살림**(17장 6절)
- 서버의 `krb5.conf`: **되살림**(17장 6절). 공식 문서의 서버 설정에 들어 있는 걸음인데 빠져 있었다
- StartTLS, Connection Pooling, `whenChanged`: 일부러 뺌. `ldaps://` 하나만 권하고, 나머지는 기본값이면 된다
- `memberOf` 방식, `LDAP_ONLY`, `uniqueMember`: 일부러 뺌. AD가 커서 느려질 때의 이야기다. 실제 AD로 재 보지 못했다
- `userAccountControl`: 이름만 바뀜(`MSAD account controls`, 17장 5절)
- ApacheDS, x.509 매퍼, 여러 도메인의 Kerberos, `AuthNegotiateDelegateWhitelist`: 일부러 뺌
- `AuthServerWhitelist`: 이름이 바뀜(`AuthServerAllowlist`)
- Kerberos에서 비밀번호를 DB에 저장해 넘기는 `storeUserPasswordInDatabase`: **틀려서 뺌**. 그런 이름의 설정이 26.8.4의 소스와 문서에 없다
- SCIM으로 밖에 내보내기(Target URL, `USER_CREATE`마다 부르기): **틀려서 뺌**. Keycloak은 받는 쪽이다(17장 1절, 7절)
- `corp-ad`, `ad.corp.io`, `CORP.IO`: 이름만 바뀜(예시)

## 옛 14장 계정 중개

- 미리 준비된 공급자의 목록: **되살림**(18장 2절). 하나씩 늘어놓지 않고 "GitHub, Microsoft를 포함해 열한 곳"으로 줄였다. Instagram은 26.8에 없다
- 구글 콘솔의 메뉴 이름, Redirect URI의 꼴: 이름만 바뀜(18장 2절)
- 카카오의 "JWKS를 주지 않는다", OAuth2로만 잇는 표: **틀려서 뺌**. OIDC와 공개 키를 모두 준다(18장 4절)
- `kakao_account.email`을 매퍼로 꺼내기, 네이버의 JsonPath: 네이버의 `OAuth v2` 칸으로 바뀜(18장 4절)
- `Username Template Importer`로 계정 충돌 막기: **틀려서 뺌**. 아이디를 다르게 지어도 이메일이 겹치면 `first broker login`이 묻는다(18장 3절)
- "매퍼는 로그인할 때마다 다시 계산된다", `LEGACY`: **틀려서 뺌**. `Import`면 처음 한 번뿐이다(18장 6절)
- 매퍼로 관리 역할 주기: **틀려서 뺌**. 26.8부터 403이다(18장 6절)
- Azure의 SAML 등록 순서, 그룹의 ObjectID와 `…/claims/groups`: 일부러 뺌. 고객사마다 다르고, 이름을 맞춰 옮긴다는 원칙은 18장 5절에 있다
- OneLogin, ADFS, Okta: 일부러 뺌(제품 이름)

## 옛 15장 SPI

- SPI와 클래스 이름의 목록(`FormAuthenticator`부터 `RealmResourceProvider`까지): 일부러 뺌. 서버의 `Provider info` 탭이 판마다 맞는 목록을 보여 준다(20장 1절)
- `spi-authenticator-my-auth-api-url` 꼴의 설정: **틀려서 뺌**. 줄표 둘로 잇는 꼴로 바뀌었다(20장 4절)
- "확장마다 클래스로더가 나뉜다": **틀려서 뺌**. 칸막이가 없다(20장 6절의 실험)
- `UserFederationProvider`: 일부러 뺌(26.x에 없는 옛 이름)
- shade와 relocate: 일부러 뺌. 공식 안내서는 JAR를 함께 넣는 방법만 적는다. 20장 6절은 "더하지 않는다"를 먼저 권한다
- `/q/dev-ui`, Gradle의 `compileOnly`: 일부러 뺌. 확인은 `KC-SERVICES0047`과 `Provider info`로 하고, 빌드는 Maven 하나로 통일했다
- `META-INF/services`, `init`과 `postInit`, augmentation: 이름만 바뀜(20장 3~5절)

## 옛 18장 테마

- 목록에 없는 언어 더하기(`locales`): **되살림**(19장 4절). 26.8.4에 든 언어가 마흔인 것을 서버 정보로 확인하고, 외국인 작업자 이야기에 이었다
- 약관 문구 `termsText`: 일부러 뺌. 새 스터디에는 약관 동의가 필수 작업의 이름으로만 나온다(7장 5절의 표, 처음에는 꺼져 있음)
- 템플릿에서 쓰는 객체의 표(`realm`, `url.loginAction`, `resourcesPath`): 일부러 뺌. 템플릿은 되도록 덮지 않는다는 결론과 맞지 않는다(19장 5절)
- `parent=keycloak`: **틀려서 뺌**. 26.x의 로그인 기본 테마는 `keycloak.v2`다(19장 2절)
- `spi-theme-default-cache-themes=false`: 일부러 뺌. 실습 서버는 파일을 요청마다 다시 읽고(19장 3절), 운영 모드에 남는 것은 19장 7절이 다룬다
- `MessageFormat`의 작은따옴표: 19장 4절에 있음

## 맡지 않은 장에 되살릴 것

- 7장 5절 "스스로 가입하고 스스로 되찾기": 가입을 열면 사람이 아닌 프로그램도 가입한다는 말과 막는 법이 새 스터디 어디에도 없다. `Verify email` 문단 뒤에 한 문장이면 된다. "가입을 열면 계정을 마구 만드는 프로그램도 들어온다. `registration` 흐름을 복사해 [reCAPTCHA](https://www.keycloak.org/docs/latest/server_admin/index.html#proc-enabling-recaptcha_server_administration_guide)를 `Required`로 바꾸면 걸러 낼 수 있다." 구글에서 받은 키가 있어야 해서 실습 서버에서는 해 보지 않았다(공식 문서 26.8에서 확인)
