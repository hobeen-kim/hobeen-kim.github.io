# 옛 1~8장과 README 재검토 (rv3)

2026-12-22, Keycloak 26.8.4(2026-12-21) 기준. 줄 번호는 커밋 fbc133f16의 `docs/_study/keycloak/` 옛 글이다. 새로 쓰인 `03-core-concepts.md`는 검토 대상이 아니다.

## 읽는 법

근거에 붙인 표시는 셋이다.

- [실습] 공용 실습 서버(26.8.4)에 만든 내 Realm에 요청을 보내 얻은 결과. 심각한 오류로 꼽은 항목은 서버를 컨테이너에서 맥으로 옮긴 뒤 한 번 더 돌려 같은 결과를 얻었다.
- [소스] 26.8.4 태그의 소스. 관리 콘솔의 메뉴와 단추 이름은 화면을 눈으로 본 것이 아니라 콘솔 소스와 문구 파일(`messages_en.properties`)에서 확인했다.
- [문서] 공식 문서나 표준 문서. 자주 나오는 것은 아래의 짧은 이름으로 적고, 뒤의 `#…`은 그 쪽 안의 자리다.

| 짧은 이름 | 주소 |
|---|---|
| server_admin | https://www.keycloak.org/docs/latest/server_admin/index.html |
| upgrading | https://www.keycloak.org/docs/latest/upgrading/index.html |
| release_notes | https://www.keycloak.org/docs/latest/release_notes/index.html |
| authorization_services | https://www.keycloak.org/docs/latest/authorization_services/index.html |
| importExport | https://www.keycloak.org/server/importExport |
| policy-enforcer | https://www.keycloak.org/securing-apps/policy-enforcer |
| javascript-adapter | https://www.keycloak.org/securing-apps/javascript-adapter |
| sizing | https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing |

소스와 문서 원본은 `{임시 폴더}/src/keycloak-26.8.4`에 있다. 임시 폴더라 언제든 지워질 수 있다. GitHub에서는 https://github.com/keycloak/keycloak/blob/26.8.4/ 뒤에 같은 경로를 붙이면 된다.

직접 확인하지 못한 것은 "틀린 것"에 넣지 않고 뒤의 "확인하지 못한 것"에 모았다.

## 여러 장에 걸친 문제

1. 같은 질문에 장마다 답이 다르다.
   - 서비스 계정 토큰의 `sub`: 4장 181줄은 UUID(맞다), 171, 396줄은 `service-account-…`(틀리다).
   - `realm-admin`이 사는 곳: 2장 124줄은 Realm 역할, 6장 29줄은 master의 내장 역할, 4장 484줄은 `realm-management`의 역할(이것만 맞다).
   - Realm 사이의 참조: 2장 54, 315줄은 없다고 하고, 3장 55~56줄과 4장 491줄은 master가 다른 Realm을 관리하는 모습을 그린다.
   - 고객사가 저마다 로그인 서버를 가진 경우: 3장 133줄은 Realm을 나누라 하고, 202줄은 Organizations로 해결된다고 한다.
   - 서드파티 쿠키: 3장 338, 345줄과 OAuth 옛 18장 87, 90줄이 정반대다(OAuth가 맞다).
   - Passkey가 있는 곳: 5장 209, 222줄은 기기 안에만, 223줄은 기기 사이에 동기화된다고 한다.
2. 기본값을 반대로 적은 자리가 많다. PKCE 요구, 액세스 토큰의 `aud`, `profile`과 `email` 스코프, 오프라인 토큰 수명, 세션이 저장되는 곳이 그렇다. 새 글의 기본값은 실습 서버에서 확인하고 쓴다.
3. 화면의 이름과 위치가 틀린 자리가 스무 곳이 넘는다. 옛 콘솔의 말(Access Type, `Effective` 토글, `Realm settings → Authentication`)이 섞여 있다. 콘솔에서 하는 일을 적을 때는 그 화면을 열어 놓고 쓴다.
4. 예시의 값이 한 예 안에서도 맞지 않는다(7장 135~143줄, 8장 133~168줄). 새 글은 실제로 돌린 요청과 응답 한 벌을 쓴다.
5. 26.8에 들어서 보안 때문에 바뀐 것이 수정판에도 들어왔다. 특히 26.8.2의 Admin API 검사는 옛 글의 서비스 계정 절차를 통째로 막는다.

---

## 1장 Keycloak 개요 (새 1장의 바탕)

큰 줄기는 맞다. 제품의 이름과 지원 상태가 낡았고, 성능과 시장 평가에 근거가 없다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 177 | 단일 Pod에서 수백 TPS 이상 가볍게 처리한다 | 공식 계산법은 vCPU 하나에 비밀번호 로그인 초당 15건, Client Credentials 초당 120건, 리프레시 초당 120건이다. 비밀번호 로그인만 초당 300건이면 vCPU 20개다. 비밀번호 해시를 셈하는 일과 토큰을 새로 내주는 일을 나눠 말해야 한다 | [문서] sizing |
| 85, 100 | Red Hat이 두 제품 라인을 유지한다. 규제 산업은 RHBK나 RH-SSO 서브스크립션을 쓴다 | RH-SSO 7.6은 2025-06-30에 유지보수 지원이 끝났다. 새로 고를 수 있는 제품은 RHBK 하나다. 표(87~91줄)는 세 줄이라 "두 제품"과도 맞지 않는다 | [문서] https://access.redhat.com/support/policy/updates/jboss_notes |
| 108 | 이름을 상업 제품에 쓰려면 CNCF의 상표 가이드라인을 따른다 | 상표는 Linux Foundation이 갖고 있고 지침도 그쪽 것이다 | [문서] https://www.linuxfoundation.org/legal/trademarks |
| 81 | 상용 이용, 수정, 재배포에 제한이 없다 | 조건이 있다. 라이선스 사본과 고지를 남기고, 고친 파일에는 고쳤다고 적는다(4조). 상표를 쓸 권리는 주지 않는다(6조) | [문서] https://www.apache.org/licenses/LICENSE-2.0 |
| 61 | Azure Entra ID | Microsoft Entra ID다. 2023년에 Azure AD에서 바뀐 이름이다 | [문서] https://learn.microsoft.com/en-us/entra/fundamentals/new-name |

### 2. 낡은 것

- 184줄: 이미지 `26.1`. 지금은 26.8.4이고 26.1은 더 고쳐 주지 않는다.
- 167줄: "JDK 17+". 26.8이 지원하는 것은 17, 21, 25이고 17은 25.0부터 폐기 예고다. 공식 이미지는 21로 돈다. 확장을 만들 때는 21로 적는다. [문서] release_notes
- 178줄: "메이저 버전마다 Breaking Change". 지금은 마이너와 수정판에도 있다. 26.8.1부터 26.8.4까지 업그레이드 안내마다 Breaking changes 절이 있고 대부분 보안 수정이다. 새 마이너가 나오면 앞 마이너의 지원은 끝난다. 마이너는 1년에 네 번쯤, 메이저는 2~3년에 한 번 나온다. [문서] upgrading, https://github.com/keycloak/keycloak/blob/main/RELEASES.md
- 185줄: "v26 레이아웃 기준". 26 안에서도 화면 이름이 바뀐다. 26.4까지 `Service accounts roles`이던 것이 지금은 `Service account roles`다.
- 123, 127~158, 168, 170, 177, 178줄: 24개 챕터와 장 번호. 새 목차로 바꾼다.

### 3. 근거가 없거나 지나친 것

- 31줄 "6개월 뒤에는 전담 팀이 필요한 수준이 된다".
- 59~64줄 제품 평가("개발 편의성 최고", "B2B SSO 표준", "기능 제한", "러닝커브 높음")와 66줄 "가장 균형 잡힌 선택지로 자주 꼽힌다". 새 글은 직접 운영하는가 맡기는가, 요금이 무엇에 붙는가처럼 확인할 수 있는 것만 견준다.
- 81줄 "많은 기업이", 101줄 "대부분의 테크 기업이 여기 속한다".
- 100줄 "보안 패치 SLA와 지원 계약이 필수다". 어느 규정이 그렇게 요구하는지 없다.
- 177줄 "대규모 트래픽도 문제없다".

### 4. 처음 배우는 사람이 막힐 자리

- 31, 50줄: "위임한다", "앱은 사용자 정보를 직접 저장하지 않는다". 그러면 앱에 무엇이 남는지가 없다. 실제로는 앱의 회원 표가 남고, 토큰의 `sub`를 열쇠로 잇는다. "민지가 이 밭의 주인인가"를 확인하는 일도 앱에 남는다. 이 문장이 없으면 회원 표를 없애도 되는 줄 안다.
- 50줄 "인증과 인가의 중앙 허브": Keycloak이 주는 것은 역할과 스코프까지다. 밭 하나하나의 판단까지 해 주는 것으로 읽힌다.
- 22~29줄: IdP, SIEM, TOTP, WebAuthn, Passkey, SAML, Token Exchange가 뜻 없이 한꺼번에 나온다. 한 줄마다 "사용자가 하려는 일"로 바꾸고 용어는 하나씩만 꺼낸다.
- 58줄 "Realm·SPI 중심", 64줄 Forward-Auth, 66줄 데이터 소버린티와 벤더 락인, 95줄 Technology Preview, 177줄 TPS와 Infinispan, 186줄 Quarkus와 WildFly도 풀지 않았다.
- 127~158줄: 배우기 전에 같은 목차를 그림과 표로 두 번 본다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 제품 소개와 비교가 OAuth 옛 17장 1절(새 OAuth 21장)과 겹친다. 비교는 여기에 두고 그쪽은 링크만 둔다.
- 72~77줄의 역할 대응은 OAuth 새 5장과 겹친다. 한 문장으로 줄이고 링크한다.
- 81줄("제한이 없다")과 108줄("상표는 별도 보호")이 장 안에서 어긋난다.
- 177줄은 Infinispan 캐시를 성능의 열쇠로 든다. 세션이 DB로 옮겨 간 26.0 뒤로는 맞지 않는다(2장 참고).

### 6. 빠진 것

- 쓰지 않는 편이 나은 때와 새로 떠안는 일. 서버와 DB를 운영하고, 1년에 여러 번 판을 올리고, 멈추면 모든 앱의 로그인이 함께 멈춘다.
- 커뮤니티판의 지원 정책. 최신 마이너만 고쳐 준다는 사실이 RHBK를 사는 까닭과 바로 이어진다.
- CNCF에서의 단계: 2023-04-10부터 incubating. [문서] https://www.cncf.io/projects/keycloak/

### 7. 살릴 것

- 22~29줄 "요구와 직접 만들 때의 부담" 표. 1절의 이야기 재료로 좋다. 표로 던지지 말고 하나씩 늘어나는 순서로 푼다.
- 33~48줄 도입 전과 후의 그림. After 쪽에 "앱의 회원 표"와 "밭의 주인 확인"을 남겨 그리면 4번의 첫 문제가 풀린다.
- 103~110줄 코드의 자유와 상표의 보호를 나눠 설명한 대목. Linux에 빗댄 것도 알맞다.
- 172~179줄 자주 받는 질문의 형식. 특히 "Keycloak이 없어도 OAuth를 쓸 수 있지 않은가".
- 186줄 WildFly 배포판은 20에서 없어졌다(맞다). 옛 글을 검색해 온 독자에게 필요한 한 줄이다.

---

## 2장 핵심 개념과 용어 (새 3장, 10장과 부록 용어 사전의 바탕)

용어를 사전처럼 늘어놓아 개념이 이어지지 않는다. 새 3장이 이야기로 다시 썼으므로, 아래는 다른 장과 용어 사전이 되풀이하면 안 되는 것을 중심으로 적는다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 181, 270 | 세션과 로그인 실패 횟수를 Infinispan 캐시로 Pod끼리 나눈다 | 세션은 26.0부터 DB에 저장하고 Infinispan은 캐시로만 쓴다. 로그인 실패 기록도 26.8.0부터 DB가 기본이다 | [실습] 보통 세션이 `offline_user_session` 표에 `offline_flag=0`으로 있었고, 서버를 여러 번 다시 띄운 뒤에도 남아 있었다. [문서] upgrading `#all-user-sessions-are-persisted-by-default`, `#login-failures-now-stored-in-the-database-by-default` |
| 54, 315 | Realm을 벗어나는 참조는 불가능하다 | master에는 Realm마다 `{realm}-realm`이라는 클라이언트가 생기고, master의 `admin` 역할이 그 안의 관리 역할을 모두 품는다. "서비스에 쓰는 사용자, 앱, 역할은 다른 Realm의 것을 가리킬 수 없다"로 좁혀 쓴다 | [실습] master의 `admin`을 펼치니 Realm 13개에서 온 역할 274개가 나왔다 |
| 124 | `realm-admin`을 Realm 역할의 예로 든다 | `realm-management` 클라이언트에 속한 클라이언트 역할이다 | [실습] 역할 목록 |
| 166 | 오프라인 토큰의 기본 수명은 60일 | 30일 동안 쓰지 않으면 끝난다(`Offline Session Idle`). 60일은 `Offline Session Max`의 값인데 이 제한은 꺼져 있다 | [실습] Realm 기본값 2592000초, 받은 토큰의 수명 30.0일 |
| 59, 316 | User는 토큰을 받는 주체다 | 토큰을 받는 것은 클라이언트다. 사용자와 서비스 계정은 토큰의 `sub`가 된다 | OAuth 스터디 5장의 역할 구분 |
| 179 | 클라이언트 세션은 "Client가 그 사용자에게 발급한 토큰 묶음" | 토큰은 Keycloak이 발급한다. 클라이언트 세션은 사용자 세션 안에 앱마다 하나씩 생기는 "이 앱에도 들어갔다"는 기록이다 | [실습] 두 앱의 토큰이 같은 `sid`를 갖는다 |
| 283~310 | 그림에서 역할 조회와 매퍼 적용이 code를 주기 전에 있다 | 역할과 매퍼는 `/token`에서 셈한다. 리프레시 때도 다시 셈한다 | [실습] 코드를 받은 뒤 사용자에게 역할을 붙였더니 그 코드로 받은 토큰에 들어 있었다 |
| 290, 294, 299 | `/authorize`로 가고, OTP를 비밀번호와 함께 보내고, 소셜 로그인마다 First Broker Login을 거친다 | 경로는 `/realms/{realm}/protocol/openid-connect/auth`다. OTP는 비밀번호 다음 화면이다. First Broker Login은 그 계정으로 처음 왔을 때만 돈다. 동의가 필요한 앱의 동의 단계도 빠졌다 | [실습] |
| 73 | 한 Realm의 토큰을 다른 Realm이 검증할 수 없다 | 공개 키는 누구나 받으므로 검증은 할 수 있다. 다른 Realm의 앱은 자기 Realm의 키 목록에 그 키가 없고 `iss`도 달라서 거절한다 | [실습] 다른 Realm의 UserInfo에 내면 401 `invalid_token` |
| 144 | `openid`가 표준 Client Scope다 | `openid`는 클라이언트 스코프 목록에 없다. OIDC로 요청한다는 표시로 요청에만 적는다 | [실습] `GET /client-scopes` |
| 215 | SCIM 2.0도 User Federation으로 연결한다 | 방향이 반대다. 26.8에서 정식이 된 SCIM API는 인사 시스템 같은 바깥이 Keycloak에 사용자를 넣는 입구다 | [실습] 기능 `SCIM_API` 켜짐. [문서] upgrading `#scim-api-is-now-enabled-by-default` |
| 241 | 세 콘솔이 모두 FreeMarker이고 클라이언트별로 다른 테마를 준다 | 계정 콘솔과 관리 콘솔은 React 앱이다. 클라이언트별로 바꿀 수 있는 것은 로그인 테마뿐이다 | [소스] `js/apps/account-ui`, `js/apps/admin-ui`. 자세한 것은 review-17-24의 18장 |
| 247 | 이벤트를 Kafka나 SIEM으로 보내는 리스너가 기본으로 있는 듯이 적었다 | 기본으로 켜진 것은 로그에 적는 `jboss-logging`이다. 고를 수 있는 것에 `email`과 워크플로용이 더 있을 뿐, 밖으로 보내는 것은 만들어야 한다 | [실습] `eventsListeners=[jboss-logging]` |
| 165 | 리프레시 토큰은 "HTTPS 전용" | 리프레시 토큰만의 성질이 아니다. Realm의 `Require SSL`(기본값 External requests)이 모든 요청에 걸린다 | [실습] `sslRequired=external` |
| 266 | Quarkus는 JVM 런타임 | JVM 위에서 도는 Java 프레임워크다 | [문서] https://quarkus.io/ |

### 2. 낡은 것

- 105줄: Access Type(Confidential, Public, Bearer-only)은 콘솔에서 없어진 이름이다. Bearer-only 스위치는 26.7에서 폐기 예고됐다. [문서] upgrading `#switch-bearer-only-on-openid-connect-clients-is-deprecated`
- 82~84줄: Organizations는 판마다 크게 바뀌었다. 도메인만 적어서는 사용자를 자동으로 보내지 않는다(3장 참고).
- 94줄: 복구 코드는 26.3부터 정식 지원이다. [문서] release_notes `#recovery-codes`
- 270줄: 토큰을 캐시로 나눈다는 말. 액세스 토큰은 서버가 저장하지 않는다.

### 3. 근거가 없거나 지나친 것

- 70줄 "완벽히 분리된다". 같은 DB를 쓰고 서버의 자원도 함께 쓴다. 한 Realm의 부하가 다른 Realm을 느리게 한다.
- 74줄 Realm이 "멀티테넌시 설계의 기본 선택지다". 3장 135줄과 새 공유 결정 2는 Organizations를 먼저 본다.
- 227줄 UMA를 "의료 기록이나 금융 데이터"에서 쓴다. 실제로 쓰는 곳의 근거가 없다.

### 4. 처음 배우는 사람이 막힐 자리

- 22~52줄: 정의하지 않은 용어 열 개가 첫 그림에 나온다. 점선도 아홉 개인데 뜻이 모두 다르다.
- 118~149줄: Role, Scope, Client Scope, Protocol Mapper의 관계가 없다. 요청의 `scope`가 같은 이름의 클라이언트 스코프를 켜고, 그 안의 매퍼가 값을 적는다. 역할은 사용자에게 붙어 있고 `roles` 스코프의 매퍼가 토큰으로 옮긴다. 이 두 문장이 있어야 뒤 장이 읽힌다(새 3장 6절에 있다).
- 203~217줄: IdP, 브로커링, 연동이 어떻게 다른지 기준이 없다. "비밀번호를 어느 화면에 넣나"로 가르면 한 번에 갈린다.
- 92줄 "같은 ID(`alice`)": 여기서 ID는 username이다. 사용자의 진짜 ID는 UUID이고 `sub`에 실린다. 이 구분이 없으면 앱이 바뀔 수 있는 username을 열쇠로 저장한다.
- 189줄: `REQUIRED`, `ALTERNATIVE`, `CONDITIONAL`, `DISABLED`의 뜻이 없다.
- 172~181줄: 세션, 쿠키, 토큰의 관계. 쿠키 이야기가 아예 없다.
- 235줄: jar를 넣으면 바뀐다고만 한다. 운영 모드에서는 `build`를 하고 다시 띄워야 한다.
- 80줄: 누가 master의 관리자인지(역할 `admin`을 가진 사람) 쓰지 않았다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 세션을 메모리에만 둔다는 오류가 옛 19장 75, 78줄에도 있다. 새 10장, 24장, 26장은 공유 결정 14를 따른다.
- 토큰 표(161~168줄)는 OAuth 새 9장과 겹친다. Keycloak의 기본 수명만 10장에 남긴다.

### 6. 빠진 것

- 동의가 로그인 어디에 끼는가, 서명 키와 JWKS, 쿠키, 사용자 프로필(속성을 먼저 선언해야 저장된다).

### 7. 살릴 것

- 56~64줄 층위 표. 부록 용어 사전을 묶는 기준으로 쓸 만하다.
- 209줄 "소셜 로그인이든 직접 로그인이든 앱은 항상 Keycloak 토큰만 받는다". 18장 1절의 핵심 문장이다.
- 215줄 "사용자가 외부 저장소에 있는 상태에서 읽고 쓴다". 17장 1절.
- 168줄 오프라인 토큰의 쓰임. 10장 4절. 배치에는 서비스 계정이 먼저라는 말을 더한다.
- 251~258줄 관리하는 네 가지 방법. 27장.
- 276줄 옛 경로 `/auth`. 30장 6절. `http-relative-path`는 빌드할 때 정하는 옵션이라고 더한다. [문서] https://www.keycloak.org/server/all-config

---

## README (새 README의 바탕)

- 10줄 "제공자(Provider)와 운영자(Operator)의 시선": Keycloak에서 Provider는 확장 구현을, Operator는 쿠버네티스 도구를 가리킨다. 처음 보는 사람에게 같은 낱말을 다른 뜻으로 먼저 알려 주는 셈이다.
- 16~46줄 로드맵: 화살표가 "먼저 읽어야 한다"는 뜻으로 보이는데 실제 의존과 다르다. 클라이언트(4장)에서 고가용성(19장)으로, Realm(3장)에서 Admin API(22장)로 이어진다. 새 README는 부 단위로 묶고 맡은 일에 따라 먼저 볼 장을 적는다.
- 71줄 "User Federation (LDAP/AD + SCIM)": 2장 215줄과 같은 오류다. SCIM은 방향이 반대다.
- 83줄 "오프라인 세션": 26.0부터는 보통 세션도 같은 표에 쌓인다.
- 93줄 실습 자료로 링크한 포스트(2025-10-01)는 이미지가 `latest`이고, 26.0에서 폐기 예고된 `KEYCLOAK_ADMIN`을 쓴다. 지금은 `KC_BOOTSTRAP_ADMIN_USERNAME`이다([문서] upgrading `#admin-bootstrapping-and-recovery`). 실습은 새 2장으로 보내고, 이 포스트는 관련 글로만 둔다.
- 13, 92줄의 링크 `/study/oauth/17-keycloak`은 새 OAuth 스터디에서 `/study/oauth/21-keycloak`이 된다. 옛 장들의 OAuth 링크도 번호가 거의 다 바뀐다.
- 살릴 것: 10줄의 "OAuth 스터디는 쓰는 쪽, 이 스터디는 운영하고 넓히는 쪽"이라는 구분.

---

## 3장 Realm과 Organizations (새 4장, 10장의 바탕)

7절(여러 도메인 SSO)은 독자의 실제 질문에서 나온 내용이고 뼈대가 좋다. 다만 "SSO가 깨지는 경우"와 `aud` 설명이 틀렸다. Organizations는 26.8에서 절차가 통째로 바뀌어 4절은 새로 써야 한다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 318, 321 | 두 앱의 액세스 토큰은 `aud=A_client`, `aud=B_client`로 다르고, 그래서 다른 앱의 API에서 거절된다 | 기본 상태에서는 둘 다 `aud`가 `account`다. 앱 이름은 `azp`에 있고, `aud`가 앱 이름인 것은 ID 토큰이다. audience 매퍼로 API 이름을 넣고 API가 그것을 확인해야 비로소 거절된다. `aud`를 보지 않는 API라면 A의 토큰이 B의 API에서 그대로 통한다. 기본 상태의 `aud`를 정하는 것은 앱이 아니라 사용자가 가진 클라이언트 역할이다(7장 74줄 Audience Resolve) | [실습] `farm-web`과 `farm-app`: 액세스 토큰의 `aud`는 둘 다 `account`, `azp`는 각자, `sid`는 같음. ID 토큰의 `aud`는 `farm-web`, `farm-app` |
| 211, 136 | 지역이나 규제 때문에 데이터를 따로 둬야 하면 Realm을 나눈다(`saas-kr`, `saas-eu`, `saas-us`) | 한 Keycloak의 Realm은 모두 같은 DB에 있다. 나눠도 데이터가 있는 나라는 그대로다. 나라마다 Keycloak과 DB를 따로 세워야 한다. 21줄이 스스로 "같은 DB 테이블"이라고 적었다 | [실습] `offline_user_session` 한 표에 여러 Realm의 세션이 함께 있다 |
| 338, 342, 345 | Keycloak의 도메인이 앱과 다르면 서드파티 쿠키 차단으로 SSO가 깨진다. 파트너 도메인은 CNAME으로 우리 도메인에 묶는다 | 로그인할 때는 주소창 자체가 Keycloak으로 옮겨 가므로 Keycloak의 쿠키는 남의 쿠키가 아니다. 도메인이 전혀 달라도 SSO는 된다. 막히는 것은 앱 화면 안의 iframe으로 Keycloak을 부르는 두 가지, 조용한 로그인 확인(silent check-sso)과 세션 상태 감시다 | [문서] javascript-adapter. OAuth 옛 18장 87, 90줄이 맞게 적어 두 스터디가 어긋난다 |
| 337 | Single Sign-Out 설정을 해야 A의 로그아웃이 B의 세션도 끝낸다 | Keycloak의 사용자 세션은 설정이 없어도 함께 끝나고, B의 리프레시가 곧바로 실패한다. 설정(`Backchannel logout URL`, `Front channel logout`)이 필요한 것은 B 앱이 자기 세션을 지우도록 알리는 일이다 | [실습] A에서 로그아웃하자 B의 리프레시가 400 `Session not active` |
| 331 | `prompt=none`을 iframe이나 fetch로 보내면, 로그인돼 있을 때 토큰이 온다 | 토큰이 아니라 코드가 온다. 로그인돼 있지 않으면 `error=login_required`가 온다. 인가 주소는 CORS 헤더를 주지 않아 fetch로는 할 수 없다 | [실습] |
| 271 | SSO를 잇는 쿠키는 `KEYCLOAK_IDENTITY`와 `AUTH_SESSION_ID` | 잇는 것은 `KEYCLOAK_IDENTITY`다. `AUTH_SESSION_ID`는 로그인이 진행되는 동안의 상태를 가리킨다. `KEYCLOAK_SESSION`은 세션 상태 감시용 iframe이 읽는다. 쿠키의 Path가 `/realms/{realm}/`이라 Realm이 다르면 SSO가 되지 않는다. "앱 도메인과 무관하다"는 맞다 | [실습] 아래 쿠키 표. [소스] `login-status-iframe.ftl` |
| 167, 171, 173~178 | 이메일 도메인만 맞으면 그 조직의 IdP로 자동으로 보낸다 | 네 단계가 모두 필요하다. `Realm settings`의 `General` 탭에서 `Organizations`를 켠다. 조직을 만들고 도메인을 적는다. 조직의 `Identity providers` 탭에서 IdP를 잇는다. `Domains` 탭에서 그 도메인의 IdP를 고르고 `Auto redirect`를 켠다. 비밀번호 같은 자격 증명이 이미 있는 사용자는 보내지 않고 그것을 묻는다 | [실습] 도메인만 적었을 때는 비밀번호 화면이 나왔고, `Auto redirect`까지 켜자 303으로 IdP에 갔다. [문서] server_admin `#common-organization-setup-recipes_server_administration_guide` |
| 169 | Managed와 Unmanaged는 "귀속된 사용자"와 "초대받은 게스트" | 계정의 수명이 조직에 묶였는지를 가른다. Managed면 조직을 지우거나 조직에서 뺄 때 계정도 지워진다. IdP로 들어온 구성원의 기본은 Unmanaged다 | [실습] Unmanaged 사용자는 조직을 지워도 남았다. [문서] server_admin `#_managed_unmanaged_members_` |
| 257 | import는 "OVERWRITE와 IGNORE_EXISTING" 가운데 고른다 | `kc.sh import`의 옵션은 `--override`이고 기본값 `true`는 있는 Realm을 지우고 다시 만든다. 콘솔의 `Partial import`는 `Fail import`, `Skip`, `Overwrite` 가운데 고른다 | [문서] importExport, [소스] `ImportOptions.java` |
| 240, 263 | "서버 모드 Export"이고, 실습에서는 내보내기, 지우기, 들여오기가 가장 빠른 되돌리기다 | 서버와 따로 한 번 돌고 끝나는 명령이다. 모든 노드를 멈추고 내보내라고 권하고, 덮어쓰는 import는 반드시 멈춰야 한다. 실습에서는 Realm을 지우고 `realm.py`로 다시 만드는 편이 빠르다(4초 남짓) | [문서] importExport, [실습] |
| 250, 254 | partial export로도 할 수 있다. 시크릿은 export에 들어간다 | 콘솔과 API의 부분 내보내기는 시크릿을 `**********`로 가리고 사용자와 개인 키를 뺀다. 문서가 백업이나 옮기기에 쓰지 말라고 한다. 모두 들어가는 것은 CLI의 export다 | [실습] partial-export. [문서] importExport. CLI의 결과는 review-17-24의 23장 |
| 187 | 그룹에는 IdP를 묶을 수 없다 | IdP 매퍼(`Hardcoded Group`, `Advanced Claim to Group`)로 그 IdP에서 온 사람을 그룹에 넣을 수 있다. 그룹이 못 하는 것은 이메일 도메인을 보고 IdP로 보내는 일이다 | [실습] IdP 매퍼 목록 |
| 186 | 조직은 평면이다 | 26.6부터 조직 안에 따로 노는 그룹 계층이 있고, 26.7부터 그 그룹에 역할을 준다 | [실습] 조직 그룹 생성. [문서] server_admin `#_managing_groups_` |
| 85 | 업무 Realm마다 "Realm Admin" 권한을 준다 | 이름은 `realm-management` 클라이언트의 `realm-admin` 역할이다. 26.3부터 이 사람은 관리 역할을 남에게 나눠 주지 못한다. 그 일은 master의 `admin`만 한다 | [실습] 역할 목록. [문서] upgrading `#restrict-admin-role-mappings-to-server-administrators` |
| 343 | 별표는 서브도메인 탈취 위험이 있다 | 호스트 자리의 별표는 위험한 것이 아니라 맞지 않는다(4장 221줄) | [실습] |
| 310 | 세 번의 HTTP 리다이렉트 | 그림(301, 304줄)대로면 B에서 Keycloak으로, Keycloak에서 B로 두 번이다 | 장 안의 그림 |
| 338, 342, 345 | "톱 레벨 도메인"이 같다, 다르다 | 톱 레벨은 `com`이나 `io`다. 브라우저가 같은 사이트로 묶는 단위는 등록한 도메인(`saessak.example`)이다 | [문서] https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies |

실습에서 받은 쿠키다. 모두 `Path=/realms/{realm}/; Secure; SameSite=None`이다.

| 쿠키 | 언제 | 그 밖의 속성 |
|---|---|---|
| `AUTH_SESSION_ID` | 로그인 화면을 열 때 | HttpOnly |
| `KC_AUTH_SESSION_HASH` | 로그인 화면을 열 때 | Max-Age 60 |
| `KC_RESTART` | 로그인 화면을 열 때. 로그인하면 지워진다 | HttpOnly |
| `KEYCLOAK_IDENTITY` | 로그인했을 때 | HttpOnly, Max-Age 없음(브라우저를 닫으면 사라지는 쿠키). `Remember me`를 고르면 Max-Age가 붙는다 |
| `KEYCLOAK_SESSION` | 로그인했을 때 | Max-Age 36000 |

### 2. 낡은 것

- 138~190줄 Organizations: 26.4부터 도메인 없이도 조직을 만든다. 26.5부터 콘솔에서 초대를 관리한다. 26.6부터 조직 안 그룹, 26.7부터 그룹에 역할과 조직 관리 역할(`manage-organizations`, `view-organizations`, `query-organizations`)이 생겼다. 26.8부터 IdP 하나를 여러 조직이 함께 쓰고, 보내는 설정이 IdP에서 도메인으로 옮겨 갔다. 26.8.2부터 도메인으로 조직에 들어가려면 이메일이 확인돼 있어야 한다. [문서] release_notes, upgrading `#email-verification-before-domain-based-organization-membership`
- 338줄 "Chrome의 third-party cookie 제한 강화": 크롬은 2025-04에 지금 방식을 유지하기로 했고 2025-10에 Privacy Sandbox를 접었다. 막는 쪽은 Safari다. [문서] https://privacysandbox.google.com/blog/update-on-plans-for-privacy-sandbox-technologies
- 336줄 "브라우저를 완전히 닫으면 세션 쿠키가 사라진다": 이전 탭을 되살리는 설정을 켠 브라우저에서는 남을 수 있다. [문서] 위의 MDN Cookies. `Remember me`는 Realm에서 켜야 하고(기본 꺼짐) 사용자가 로그인할 때 골라야 한다.

### 3. 근거가 없거나 지나친 것

- 79줄: master의 "자동 시드"가 일반 사용자 데이터와 부딪힌다. 근거를 찾지 못했다. 77~78줄의 두 까닭으로 충분하다.
- 107줄: Realm이 수백, 수천이면 부담. 공식 문서에 Realm 수의 한계는 없다. 확인된 것은 master의 `admin` 역할이 Realm마다 커진다는 것이다. 실습에서 13개일 때 274개였고, 문서는 100개면 2,000개를 넘는다고 한다.
- 136줄 규제 산업은 "Realm per tenant", 209, 361줄 "흔하다", "자주 쓰인다", 189줄 "더 풍부".

### 4. 처음 배우는 사람이 막힐 자리

- 269~310줄: SSO의 인과가 그림에만 있다. 먼저 글로 잇는다. 쿠키는 Keycloak의 주소에 붙는다. B는 로그인을 확인하러 브라우저를 Keycloak으로 보낸다. 브라우저는 그 주소의 쿠키를 함께 보낸다. Keycloak은 쿠키로 세션을 찾아 화면을 띄우지 않고 코드를 준다.
- 62줄: 한 Realm의 토큰으로 왜 다른 Realm의 API를 부를 수 없는지. API가 믿는 `iss`가 다르고, 그 Realm의 공개 키로는 서명이 맞지 않는다. 이 두 문장이 빠졌다.
- 331줄 `prompt=none`과 silent check, 338줄 ITP, 345줄 CNAME, 180줄 IdP Hint와 홈리얼름, 256줄 JWKS 캐시 재동기화가 풀이 없이 나온다.
- 89줄 테넌트, 167줄 라우팅, 168줄 바인딩. "고객사", "묶기", "보내기"로 바꿀 수 있다.
- 81~85줄: master에 운영자만 둔다면 그 운영자는 어떻게 만드나. 처음의 임시 관리자를 언제 지우나.
- 111~127줄: 그룹으로 고객사를 나누면 무엇이 안 되는지 한 줄 표로만 있다. "초록영농조합의 관리자에게 자기 조합원만 맡기고 싶다" 같은 요구 하나로 보여 준다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 133줄(각자 SSO를 원하는 고객 수십 곳이면 Realm을 나눈다)과 135, 202줄(전용 IdP는 Organizations로 해결)이 같은 요구에 다른 답을 준다. 새 글은 공유 결정 2를 따른다.
- 338, 345줄은 OAuth 옛 18장과 정면으로 어긋난다(위 표). 새 OAuth 22장과 같은 말을 해야 한다.
- 231~263줄(내보내기와 들여오기)은 옛 23장과 겹친다. 새 4장에서 빼고 28장으로 보낸 것이 맞다.
- 335~337, 344줄의 세션 수명은 새 10장이 맡는다. 4장은 "언제 다시 묻게 되나"의 목록까지만 쓴다.

### 6. 빠진 것

- Realm을 나누면 앱 쪽에 생기는 일. 주소, 로그인 화면, 키, 세션이 모두 달라서 앱이 로그인 전에 이 사용자를 어느 Realm으로 보낼지 알아야 한다.
- 앱이 조직을 아는 법. 요청에 `organization` 스코프를 적어야 토큰에 `organization` 클레임(`["acme"]` 꼴)이 실린다. 새 클라이언트에는 이 스코프가 `Optional`로 붙어 있다. [실습]
- 조직을 켰을 때 로그인 화면이 바뀌는 때. 켜기만 하면 그대로고, 조직이 하나라도 생기면 아이디를 먼저 묻는 화면이 된다. 이 변화는 모든 앱에 나타난다. [실습]
- 조직 관리자를 따로 두는 법(26.7의 세 역할).

### 7. 살릴 것

7절은 새 4장 3절의 뼈대다. 빠뜨리지 말 것을 차례대로 적는다.

- 267줄의 결론: 한 회사의 앱 여럿은 Realm 하나에 클라이언트를 여럿 둔다. 도메인이 서로 달라도 그렇다.
- 271, 362줄: 쿠키는 앱이 아니라 Keycloak의 도메인에 붙는다. SSO가 되는 까닭이 이 한 문장이다.
- 273~279줄 표: Keycloak 서버, Realm, 클라이언트 셋을 "예시 값"과 "하는 일"로 나란히 놓은 모양. 새싹농장 웹, 새싹농장 앱, 도메인이 전혀 다른 수확일지로 바꾸면 그대로 쓸 수 있다.
- 283~308줄 순서도: A에서 로그인한 뒤 B에 들어갈 때까지. 경로를 `/realms/saessak/protocol/openid-connect/auth`로 고치고, "쿠키를 함께 보낸다"와 "화면 없이 코드"를 강조한다. 실습에서도 두 번째 앱은 로그인 화면 없이 302로 코드를 받았다.
- 310줄: 사용자가 겪는 모습("비밀번호 없이 잠깐 깜빡인 뒤 로그인"). 횟수만 두 번으로 고친다.
- 314~321줄 표: 사용자 세션은 함께 쓰고 클라이언트 세션과 토큰은 앱마다 따로. `aud` 줄만 "앱마다 `azp`가 다르다"로 고친다. "다른 앱의 API를 부르려면 토큰 교환"은 13장으로 잇는다.
- 325~331줄 표: B가 언제 로그인을 확인하느냐에 따라 달라지는 경험. 들어오자마자, 로그인 단추를 눌렀을 때, 조용히 확인할 때. 독자가 가장 궁금해하는 자리다. 셋째 줄만 고친다.
- 333~338줄 "SSO가 깨지는 경우": 목록의 틀을 살리고 내용은 다음으로 바꾼다. 30분 동안 쓰지 않았거나 10시간이 지났다. 쿠키가 없는 다른 브라우저나 시크릿 창이다. 어느 앱에서든 로그아웃했다. 앱이 `prompt=login`이나 `max_age`로 다시 확인하라고 했다. Realm이 다르다. 그리고 iframe으로 확인하는 방식만 Safari 같은 브라우저에서 막힌다.
- 342줄 권장: Keycloak을 앱과 같은 도메인의 하위 주소(`auth.saessak.example`)에 둔다. 결론은 살리되 까닭을 바꾼다. SSO 때문이 아니라 iframe 방식까지 쓸 수 있고, 사용자가 로그인 화면의 주소를 알아보기 쉽기 때문이다.
- 349~354줄 판단표: 자사 앱 여럿, 고객사마다 다른 로그인, `iss`를 나눠야 할 때, 계열사의 정책이 다를 때. 새 4장 6절 "고르기"로.

나머지 절에서는 다음을 옮긴다.

- 25~35줄 "Realm이 나누는 것" 표. 4장 1절. 나누지 않는 것(서버, DB, 캐시, 확장, 버전)을 한 줄 더한다.
- 61~63줄 운영에서의 뜻 셋과 81~85줄 master의 규칙 셋.
- 91~127줄 두 방식의 그림과 장단점 표, 198~205줄 기준 표. 고객사 이름은 초록영농조합과 햇살농협으로 바꾼다.

---

## 4장 Client와 Service Account (새 5장, 6장, 7장 6절의 바탕)

틀린 것이 가장 많은 장이다. 7~10절은 독자의 실제 질문에서 나왔고 물음도 답의 뼈대도 좋으니 살리되, 그 안의 사실은 아래 표로 바로잡는다.

### 1. 틀린 것

1~6절

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 76, 543 | PKCE를 S256으로 강제하는 것이 기본이다 | 기본은 요구하지 않는다. `Capability config`의 `Require PKCE`를 켜야 PKCE 없는 요청을 막는다. 공개 클라이언트를 만들 때도 꺼진 채다 | [실습] PKCE 없이 로그인하고 토큰까지 200. 켠 뒤에는 `Missing parameter: code_challenge_method`. [소스] `CapabilityConfig.tsx` |
| 134 | 손으로 regenerate한 뒤 옛 시크릿에 유예 기간을 둔다 | `Regenerate`를 누르면 옛 시크릿은 그 자리에서 401이다. 둘을 함께 받게 하려면 바꾸기 전에 클라이언트 정책에 `secret-rotation`을 걸어 두어야 한다 | [실습] 정책이 없으면 옛것 401, 정책을 걸면 옛것과 새것 모두 200. [문서] server_admin `#_secret_rotation` |
| 171 | 토큰의 `sub=service-account-batch-worker` | `sub`는 서비스 계정 사용자의 UUID다. `service-account-…`는 `preferred_username`이다. 바로 아래 181줄과도 어긋난다 | [실습] |
| 185 | 숨김 사용자는 User 목록에도 나타난다 | 목록, 검색, 개수에 나오지 않는다. 정확한 username으로 찾거나 `GET /admin/realms/{realm}/clients/{id}/service-account-user`로 본다 | [실습] |
| 127 | 프록시가 헤더로 넘긴 인증서 지문을 검증한다 | 지문이 아니라 인증서 전체를 받아 Subject DN을 견준다. 26.7부터는 그 인증서를 내준 CA의 Subject DN도 적어야 한다 | [문서] https://www.keycloak.org/server/reverseproxy, upgrading `#x509-client-authentication-requires-ca-subject-dn` |
| 221 | `https://*.example.com/callback`은 서브도메인 탈취 위험이 있다 | 위험한 것이 아니라 동작하지 않는다. 별표는 맨 끝에 있을 때만 뜻이 있다 | [실습] `https://a.example.com/callback`이 400. 별표를 글자 그대로 보낸 주소만 맞았다 |
| 222 | `*`는 임의 URL로 코드를 보낼 수 있다 | http와 https의 모든 주소가 맞는다. 앱의 커스텀 스킴은 맞지 않는다. 쓰지 말라는 결론은 그대로다 | [실습] `myapp://x`는 거절 |
| 213 | 포트가 바뀌는 로컬 개발에는 `http://localhost:*`이 유용하다 | 이 꼴은 포트가 있는 주소만 맞는다. `http://127.0.0.1/callback`처럼 포트 없이 등록하면 아무 포트나 맞는다. 데스크톱 앱의 표준이 권하는 방식이고, 이름(`localhost`)보다 IP를 쓰라고 한다 | [실습]. [문서] https://www.rfc-editor.org/rfc/rfc8252.html 7.3, 8.3절 |
| 278~282, 294 | `Advanced` 탭에 Consent, 로그아웃, 수명이 있다 | `Consent required`는 `Settings` 탭의 `Login settings`에, 로그아웃 설정은 `Settings` 탭의 `Logout settings`에 있다. `Advanced`에 있는 것은 수명이다 | [소스] 클라이언트 상세 화면 |
| 286~295 | 탭은 Settings, Keys, Credentials, Roles, Client scopes, Sessions, Advanced, Authorization 순서 | `Settings`, `Keys`, `Credentials`, `Roles`, `Client scopes`, `Authorization`, `Service account roles`, `Sessions`, `Permissions`, `Advanced`, `Events` 순서다. 설정에 따라 나오지 않는 탭이 있다 | [소스] `ClientDetails.tsx` 488~813줄 |
| 276 | Implicit은 OAuth 2.1에서 공식 퇴출 | OAuth 2.1은 아직 초안이다(draft-18, 2026-12-11). 지금 근거로 쓸 것은 RFC 9700이다 | [문서] https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/ |
| 227 | OAuth 15장이 Covert Redirect를 다룬다 | 옛 15장에 그 말은 없다. Open Redirect만 있다 | OAuth 옛 15장 |
| 544 | 금융권은 mTLS가 표준이다 | FAPI 2.0은 mTLS와 `private_key_jwt`(서명한 JWT)를 모두 허용한다 | [문서] https://openid.net/specs/fapi-security-profile-2_0-final.html |

7~10절

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 318 | Authorization은 켰다가 꺼도 정책이 남아 있다 | 끄는 순간 리소스, 정책, 스코프가 모두 지워지고 다시 켜도 돌아오지 않는다. 콘솔은 경고하지 않는다 | [실습] 두 번. 리소스 6, 정책 2, 스코프 3이던 것이 다시 켜자 0, 0, 0. [소스] 콘솔에 확인을 묻는 창이 없다 |
| 352 | `realm-management`의 `manage-users`, `view-clients`를 주면 Admin API를 부를 수 있다 | 26.8.2부터는 역할만으로는 401이다. 클라이언트에 `kc-admin-api` 스코프를 붙이고 그 스코프가 담긴 토큰을 받아야 한다. `Optional`로 붙였으면 요청의 `scope`에도 적는다 | [실습] 역할만 주면 401, 붙이지 않고 요청하면 400 `invalid_scope`, 붙이고 요청하면 200. [문서] upgrading `#admin-rest-api-now-enforces-an-audience-check` |
| 375, 398 | 그 역할이 `realm_access.roles`에 실린다 | 클라이언트 역할이므로 `resource_access["realm-management"].roles`에 실리고, `aud`에도 `realm-management`가 들어간다 | [실습] |
| 396 | 토큰의 `sub`가 `service-account-…`다 | `sub`는 UUID다. 343~344줄도 그 이름이 `sub`로 쓰이는 것처럼 읽힌다 | [실습] |
| 343 | Users 목록에 숨김 사용자가 생긴다 | 목록에는 보이지 않는다. 콘솔에서는 클라이언트의 `Service account roles` 탭에서 만난다 | [실습] |
| 339~354 | 켜는 순간 세 가지가 일어난다 | 하나 더 있다. `service_account` 스코프가 붙어 `client_id`, `clientHost`, `clientAddress` 클레임이 담긴다. 그리고 끄면 서비스 계정 사용자가 지워진다. 다시 켜면 새 사용자라 주었던 역할이 없다 | [실습]. [문서] upgrading `#new-client-scope-service_account-for-client_credentials-grant-mappers` |
| 379 | `preferred_username`의 `service-account-` 접두어로 기계 호출을 가린다 | 사람에게도 그런 이름을 줄 수 있다. `client_id` 클레임이 있는지를 보거나 역할로 가린다 | [실습] `service-account-evil`이라는 사람을 만들어 로그인했고, 그 토큰에는 `client_id`가 없었다 |
| 308 | 시크릿이 없으면 누구나 같은 client_id로 토큰을 받아 인가가 무너진다 | 공개 클라이언트에서도 코드는 등록한 주소로만 가고 PKCE가 그 코드를 묶는다. 시크릿이 하는 일은 "이 요청을 보낸 것이 정말 그 앱인가"를 확인하는 것이다. 그래서 사용자 없이 토큰을 받는 흐름이 기밀 클라이언트에만 열린다 | OAuth 새 5장, 7장 |
| 476, 496 | 내장 클라이언트를 삭제하면 콘솔이 먹통이 된다 | 서버가 삭제를 거절한다. 조심할 것은 끄는 일이다. `account`를 끄면 계정 콘솔이 404가 되고, `account-console`을 끄면 로그인이 400이다 | [실습] 다섯은 400 `Could not delete client`, `realm-management`는 403. [소스] `services/managers/ClientManager.java` |
| 499 | `account`의 redirect URI를 지우면 비밀번호 변경이 막힌다 | 비워도 계정 콘솔 로그인과 비밀번호 변경이 모두 됐다 | [실습] |
| 509 | 비밀번호 변경은 `account` API가 한다 | 계정 콘솔은 비밀번호를 API로 바꾸지 않는다. `kc_action=UPDATE_PASSWORD`를 붙여 로그인 화면으로 다시 보내고, 거기서 바꾼다 | [실습] 옛 REST 경로는 405. [문서] server_admin `#con-aia_server_administration_guide` |
| 483 | `broker`는 내부 토큰 교환용 | `read-token` 역할을 담은 클라이언트다. 이 역할이 있는 사용자는 바깥 IdP가 준 토큰을 꺼내 볼 수 있다 | [실습] `broker`의 역할은 이것 하나다 |
| 527~530 | `Accept` 헤더로 HTML과 JSON을 가른다 | `Accept`와 `Content-Type` 가운데 하나라도 `application/json`이면 JSON이다. 실제 계정 콘솔은 `Content-Type`만 보낸다 | [실습], [소스] |
| 410 | 목록의 열은 Client ID, Client type, Enabled, Access Type | `Client ID`, `Name`, `Type`, `Description`, `Home URL`이다 | [소스] `ClientsSection.tsx` |
| 418 | IAT는 일회성 티켓이다. OIDC DCR은 RFC 7591이다 | `Count`에 적은 횟수만큼 쓴다(420줄과도 어긋난다). RFC 7591은 OAuth 2.0의 규격이고, OIDC의 것은 OpenID Foundation이 따로 정했다 | [실습] 횟수를 넘기자 401. [문서] https://openid.net/specs/openid-connect-registration-1_0.html |
| 442 | `Client registration` 탭에서 엔드포인트도 설정한다 | 정책만 있다. IAT 없이 오는 요청용과 토큰을 들고 오는 요청용, 두 묶음이다 | [소스] |
| 456, 458, 459 | 정책에 Client Scope, Allowed Client Templates, Allowed Signature Algorithm이 있다 | 앞의 둘은 같은 것이다(지금 이름 `Allowed Client Scopes`). 서명 알고리즘 정책은 없다. 새 Realm에 걸려 있는 것은 여덟 가지다. `Trusted Hosts`, `Max Clients Limit`(200), `Consent Required`, `Full Scope Disabled`, `Allowed Client Scopes`, `Allowed Protocol Mapper Types`, `Allowed Registration Web Origins`, `Default Roles Disabled`. 토큰을 들고 오는 쪽에는 앞의 셋이 없다. `Client Disabled`는 있지만 직접 더해야 한다 | [실습] 새 Realm의 등록 정책 |

### 2. 낡은 것

- 14, 47~95, 410, 542, 543줄: Access Type이라는 이름. 콘솔에 없다. "비밀을 지킬 수 있는 앱인가"로 묻고 `Client authentication` 켜기와 끄기로 답한다. Bearer-only 스위치는 26.7에서 폐기 예고됐고, 문서는 흐름을 하나도 켜지 않은 클라이언트로 대신하라고 한다.
- 144, 145, 170, 185, 247, 259, 265, 269, 329, 335, 346, 395, 549줄: `Service accounts roles`는 26.4까지의 이름이다. 지금은 `Service account roles`다. 공식 문서에도 옛 이름이 한 군데 남아 있으니 화면을 따른다.
- 15, 99~108줄: 인증 방법은 넷이 아니라 다섯이다. `Signed JWT - Federated`(쿠버네티스 서비스 계정이나 바깥 IdP가 서명한 JWT를 믿는 방식)가 26.6부터 정식이다. [문서] release_notes `#federated-client-authentication-supported`
- 134줄: 시크릿 교체 정책은 26.8.0부터 기본으로 켜진 정식 기능이다. [문서] upgrading `#client-secret-rotation-is-now-enabled-by-default`
- 242~250, 322~331줄 토글 표: `Standard Token Exchange`, `JWT Authorization Grant`, `Require PKCE`(켜면 `PKCE Method`), `Require DPoP bound tokens`가 더 있다.
- 432, 464~466줄: `default`, `install`, `saml2-entity-descriptor` 등록 경로는 26.8.0에서 폐기 예고됐다. 새 글은 `openid-connect`만 쓴다. 그때 요청 본문의 이름은 `client_name`, `redirect_uris`다. [문서] upgrading `#client-registration-providers-default-install-and-saml2-entity-descriptor`
- 449~460줄: 26.8.2부터 `Default Roles Disabled`가 더해졌고, 토큰을 들고 오는 등록에도 `Full Scope Disabled`가 붙는다. 매퍼를 함께 등록하려면 Realm 설정의 `Allowed protocol mapper types for client administrators`에도 그 종류가 있어야 한다. [문서] upgrading `#allowed-protocol-mapper-types-restricted-in-client-registration-policies`
- 211줄: 26.6.3부터 호스트에 별표를 붙인 꼴(`https://app.example.com*`)이 다른 도메인과 맞던 문제가 막혔다. 26.7.3부터 `code`나 `state` 같은 파라미터가 든 주소는 거절한다. [문서] upgrading
- 133줄: 새로 만든 시크릿은 86자다. 26.8.0부터 `view-clients`만으로는 시크릿이 `**********`로 보인다. [실습]
- 159, 365줄: 서비스 계정에 리프레시 토큰이 없다는 말은 기본값으로 맞다. 켜는 스위치가 있었는데 26.8에서 폐기 예고됐다.

### 3. 근거가 없거나 지나친 것

- 82줄 "클라이언트를 만들지 않고 JWKS로 검증하는 패턴이 권장된다". 서명만 확인하면 그래도 된다. 그러나 `aud`에 적을 이름, 인트로스펙션, Authorization Services에는 등록한 클라이언트가 필요하다. 새 3장도 `farm-api`를 등록해 두었다.
- 83줄 "대부분 동작한다", 108줄 "최고 수준 보증", 544줄 "Secret, Signed JWT, mTLS 순으로 보안이 올라간다". 순위보다 무엇이 새어 나갈 수 있는지로 견준다. 시크릿은 요청마다 그대로 보내고, 뒤의 둘은 개인 키를 보내지 않는다.
- 314줄 "대부분의 앱은", 427, 468줄의 IoT 대량 등록.

### 4. 처음 배우는 사람이 막힐 자리

- 112~123줄 `client_assertion`: 안에 무엇이 들었는지가 없다. `iss`와 `sub`는 클라이언트 ID, `aud`는 Realm의 발급자 주소 하나, `jti`는 매번 새 값, `exp`는 짧게. 실습에서 `aud`를 둘 넣거나 `jti`를 빼거나 같은 `jti`를 다시 쓰면 400이었다.
- 229~234줄 Web Origins: "독립된 개념"이라고만 한다. redirect URI는 브라우저가 옮겨 갈 주소이고, Web Origins는 그 화면의 스크립트가 토큰 주소를 직접 부를 때의 허락이다. 서버가 토큰을 받는 `farm-web`에는 필요 없다. 실습에서 등록하지 않은 origin의 POST는 403이었다.
- 220줄: 하위 경로를 모두 열면 왜 위험한지 과정이 없다. 그 사이트 안에 열린 리다이렉트나 사용자가 글을 올리는 화면이 하나만 있어도 그리로 코드가 간다.
- 414~438줄: DCR, IAT, RAT가 한꺼번에 나온다. "등록할 자격을 담은 토큰"과 "등록한 앱 하나를 고칠 자격을 담은 토큰"으로 먼저 부르고 약어를 붙인다.
- 412줄: 목록에 관리자가 만든 것만 있는 듯 읽힌다. 내장 클라이언트와 스스로 등록한 클라이언트도 같은 목록에 나온다. [실습]
- 446줄: 익명 등록이 왜 막히는지. `Trusted Hosts`의 목록이 비어 있어 모든 요청을 거절한다. [실습] 403 `Policy 'Trusted Hosts' rejected request`
- 137~203줄과 335~400줄: 서비스 계정을 두 번 설명한다. 새 6장에서 한 번만 한다.
- 317줄 PDP와 permission ticket은 8장 전이다. 107줄 HMAC, 108, 127줄 FAPI, 249줄 CIBA도 풀지 않았다.

### 5. 다른 장과 겹치거나 어긋나는 것

- OAuth 옛 17장 205줄은 PKCE를 따로 켜야 한다고 맞게 적었다. 이 장 76줄과 어긋난다.
- OAuth 옛 17장 258줄 `initial_access_token(1회용)`은 이 장 418줄과 같은 오류다. 새 OAuth 21장에 옮기지 않는다.
- OAuth 옛 7장 200줄은 Client Credentials 토큰의 `sub`가 클라이언트라고 한다. Keycloak에서는 그 클라이언트에 딸린 서비스 계정 사용자의 UUID다. 새 6장 2절에서 이 둘을 한 문장으로 잇는다.
- 옛 22장의 자동화 계정 절차에도 `kc-admin-api`가 없다. 새 27장 2절은 6장을 가리킨다.

### 6. 빠진 것

- `Valid post logout redirect URIs`(로그아웃 뒤 돌아올 주소).
- 클라이언트 정책(Client Policies). 모든 앱에 PKCE를 요구하거나 시크릿 교체를 거는 자리다. 미리 있는 프로파일(`oauth-2-1-for-public-client` 등)도 있다. [문서] server_admin `#client_policies`
- 기본 토큰의 `aud`가 `account`라는 사실의 결과. 실습에서 `farm-web`이 받은 토큰으로 계정 API가 200이었다. 앱의 토큰이 새면 계정 정보까지 열린다.
- 서비스 계정 토큰에는 `sid`가 없다. 로그인 세션이 아니라는 표시로 보여 줄 만하다. [실습]

### 7. 살릴 것

7절(새 5장 2, 3절과 6장 2, 3절). 독자가 실제로 헷갈린 자리다.

- 299, 301~318줄: `Client authentication`과 `Authorization`은 이름이 비슷해도 전혀 다른 것이다. 앞은 "이 앱이 자기를 증명하는가", 뒤는 "밭마다 판단하는 정책 엔진을 붙이는가". 이름만 보고 "인가니까 켜야지"라고 오해한다는 314줄의 설명이 특히 좋다.
- 305~306줄: 켜면 서버 앱(시크릿을 붙여 토큰을 받는다), 끄면 SPA와 모바일(PKCE로 대신한다).
- 314줄: 대개는 토큰의 역할과 스코프로 판단하고, 더 세밀하면 [SpiceDB](/study/spicedb/) 같은 전용 시스템을 본다. 새 11장 7절과 잇는다.
- 320~331줄 토글 표(서버 앱에 사용자 로그인을 붙일 때): 토글마다 값과 까닭을 한 줄로 쓴 형식이 좋다. 새 토글 넷을 더한다.
- 333줄: 처음에는 시크릿으로 시작하고, 안정되면 서명한 JWT로 올린다.
- 335~337줄: `Service account roles`의 정확한 뜻. "이 클라이언트에게, 사용자 없이 자기 이름으로 토큰을 받을 권한을 줄 것인가." 이 장에서 가장 쓸모 있는 문장이다.
- 339~354줄: 켜는 순간 일어나는 일을 번호로 푼 구성. 위 표대로 고친다.
- 381~386줄: 언제 켜고 언제 끄나. 로그인용과 배치용 클라이언트를 나눈다. 공개 클라이언트에서는 토글이 눌리지 않는다. 보탤 사실: Admin API로 억지로 켜면 저장은 되지만 토큰 요청이 401 `Public client not allowed to retrieve service account`다. [실습]
- 388~400줄 배치의 순서도. 밭 통계 배치가 `field-batch`로 토큰을 받아 새싹농장 API를 부르는 그림으로 바꾼다.

8절(새 5장 6절)

- 404~414줄: `Clients` 화면의 세 탭(`Clients list`, `Initial access token`, `Client registration`)은 쓰임이 완전히 다르다. 첫 탭은 관리자가, 뒤의 둘은 바깥에서 스스로 등록할 때 쓴다.
- 420~421줄: IAT가 필요한 까닭(관리자 계정을 바깥에 줄 수 없다)과 만드는 법, 다시 볼 수 없으니 바로 복사하라는 주의. 실습에서도 목록에 토큰이 다시 나오지 않았다.
- 423~438줄 순서도와 RAT의 뜻: 등록한 앱 하나만 고치는 토큰. 보탤 사실: RAT로 고치면 새 RAT가 오고 옛것은 401이 된다. 저장해 둔 값을 바꾸지 않으면 다음 수정부터 막힌다. [실습]
- 444~447줄 두 가지 등록, 451~460줄 정책 표(고쳐서), 468줄 쓰는 곳(개발자 포털), 470~472줄 익명 등록을 열 때의 경고.

9절(새 5장 5절)

- 478~485줄 내장 클라이언트 여섯의 표. 이름과 개수는 26.8.4에서도 맞다. `broker`와 비밀번호 변경만 고친다.
- 487~493줄: Realm을 만들면 master에 `{realm}-realm`이 함께 생긴다. master의 운영자가 다른 Realm을 관리할 수 있는 까닭이다. 6장 3절에서 `realm-management`와 나란히 놓고 설명한다.
- 497줄: `admin-cli`의 `Direct access grants`를 끄면 비밀번호로 로그인하는 CLI 자동화가 멈춘다. 498줄: `realm-management`의 역할은 고치지 말고 나눠 주기만 한다.

10절(새 7장 6절. 구조 설명은 5장 5절)

- 504~509, 534~537줄: 화면 하나를 두 클라이언트가 나눠 맡는다. `account-console`은 브라우저에서 도는 앱이고, `account`는 그 앱이 부르는 API의 이름(`aud`)이다. audience를 처음 만나는 예로도 좋다.
- 513~525줄 순서도: 화면을 내려받고, 로그인하고, 같은 주소를 토큰과 함께 다시 부른다.
- 527~530줄: 한 경로가 화면도 주고 데이터도 준다. 개발자 도구로 직접 확인하게 하면 좋다. 가르는 기준만 고친다.
- 비밀번호를 바꿀 때 로그인 화면으로 다녀온다는 사실을 더한다. 비밀번호를 받는 곳이 로그인 화면 하나로 모인다.

그 밖에: 27~30줄 클라이언트가 필요한 까닭 넷, 217~223줄 redirect URI 표의 형식, 252~271줄 앱 종류별 권장 값, 275줄 `Direct access grants`를 끄는 까닭.

---

## 5장 사용자와 자격 증명 (새 7장, 15장, 16장의 바탕)

해시를 바꿀 때의 설명과 등록 흐름은 좋다. 화면의 위치와 저장되는 모양이 틀렸고, 사용자 속성(프로필) 이야기가 통째로 빠졌다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 14, 77, 81~83, 311 | 기본 해시가 26부터 argon2id로 바뀌었다 | 25.0부터다. FIPS 모드에서는 PBKDF2-SHA512가 기본이다 | [문서] upgrading `#argon2-password-hashing` |
| 90~102 | `secret_data` 하나에 알고리즘, 반복 횟수, 메모리, 해시가 모두 들어 있다 | 두 칸으로 나뉜다. `secret_data`에는 `value`(해시)와 `salt`만 있다. `credential_data`에 `hashIterations`(5), `algorithm`(`argon2`)이 있고, 메모리(7168)와 병렬 수(1), 종류(`id`)는 `additionalParameters` 안에 있다. 관리자가 API로 볼 수 있는 것은 `credential_data`뿐이다 | [실습] DB의 `credential` 표 |
| 96, 109 | 알고리즘 값으로 `argon2id`를 적는다 | 값은 `argon2`다. `argon2id`를 넣으면 400이다. id는 그 안의 종류를 가리킨다 | [실습] `Password hashing provider not found` |
| 107, 185, 252 | `Realm settings → Authentication → Policies` | 왼쪽 메뉴의 `Authentication`에서 `Policies` 탭이다. 그 안에 `Password policy`, `OTP Policy`, `WebAuthn Policy`, `WebAuthn Passwordless Policy`가 있다 | [소스] |
| 302 | MFA가 필수라면 `Configure OTP`나 `Webauthn Register`를 Default Action으로 건다 | `Set as default action`은 그 뒤에 새로 만든 사용자에게만 걸린다. 모두에게 강제하는 자리는 인증 흐름이다(새 14장, 16장). 142줄의 "모든 사용자에게 비밀번호 재설정을 Required Actions로 강제"도 이미 있는 사용자에게는 따로 달아야 한다 | [실습] 켠 뒤에도 원래 있던 민지에게는 묻지 않았다 |
| 303 | `enabled=false`로 두었다가 되살릴 때 자격 증명을 다시 정한다 | 자격 증명은 그대로 있다. 다시 켜면 옛 비밀번호로 바로 로그인된다. 탈퇴 대비로 쓰려면 이 점을 알고 써야 한다 | [실습] |
| 307 | 계정 콘솔에서 Password를 추가하고 삭제한다 | 비밀번호는 지울 수 없고 바꾸기만 된다. OTP와 Passkey는 지울 수 있다 | [실습] 비밀번호는 `removeable:false` |
| 67 | Priority는 Password Form에서 어느 자격 증명을 먼저 물을지 정한다 | 비밀번호는 하나라서 고를 것이 없다. 두 번째 확인 수단이 여럿일 때 먼저 보여 줄 것을 정한다. 사용자는 화면의 `Try Another Way`로 바꿀 수 있다 | [문서] server_admin. [소스] 로그인 문구 |
| 32 | 복구 코드는 v22+ | 18에서 미리 보기로 나왔고 26.3부터 정식 지원이다. 12개를 주고, 순서대로 하나씩 쓴다 | [문서] release_notes `#recovery-codes`. [실습] |
| 147 | bcrypt 해시를 옮기려면 Credential Provider SPI가 필요하다 | 옛 해시를 읽는 일만 하면 되므로 `PasswordHashProvider`(password-hashing SPI)가 맞는 자리다 | [소스] `server-spi`의 `org.keycloak.credential.hash` |
| 192, 197 | `Look ahead window` | 이름은 `Look around window`다. 앞뒤 시간대를 모두 받아 준다는 뜻이다 | [소스] |
| 263 | 서명 알고리즘은 ES256(권장), RS256 | 화면에 권장 표시는 없다. 기본으로 둘 다 골라져 있다 | [실습] |
| 180 | QR의 label은 `realm:username` | `Realm의 표시 이름:username`이다. URI에는 `digits`, `algorithm`, `period`도 들어간다 | [소스] |
| 41 | 그림에서 BCrypt가 내장 해시 옆에 있다 | 기본에는 없다. 79줄이 맞다 | [실습] `bcrypt`를 넣으면 400 |
| 209, 222, 223 | 개인 키는 기기 안에 있고(209), 기기에 상주하며(222), 애플과 구글 사이에 공유된다(223) | 셋이 서로 어긋난다. 동기화되는 Passkey는 한 암호 관리자(iCloud 키체인, 구글 비밀번호 관리자) 안의 기기들이 나눠 갖고, 둘 사이에 저절로 공유되지는 않는다. 보안 키는 기기에만 있다 | 장 안의 모순. 관리자 사이에 옮기는 기능의 지금 상태는 확인 필요 |

### 2. 낡은 것

- 사용자에게 아무 속성이나 적는 방식(2장 95줄, 7장 91줄): 24부터 사용자 프로필이 기본이라, 먼저 선언하지 않은 속성은 버려진다. [실습] `unmanagedAttributePolicy`는 기본이 비어 있다. [문서] server_admin `#user-profile`
- 220~225줄 Passkey: 26.4부터 정식 지원이다. `WebAuthn Passwordless Policy`에서 `Enable Passkeys`를 켜면 로그인 화면의 아이디 칸에서 바로 고를 수 있다. [문서] server_admin `#passkeys_server_administration_guide`
- 222줄 Resident Key: 26.7에서 옵션이 `Discoverable credential`로 바뀌었다(`Required`, `Preferred`, `Discouraged`). [문서] upgrading
- 289~297줄 필수 작업 표: 지금은 열네 가지다. 빠진 것은 `Verify Profile`, `Delete Credential`, `Linking Identity Provider`, `Recovery Authentication Codes`, `Update User Locale`과, 처음에는 꺼져 있는 `Update Email`, `Delete Account`다. `Terms and Conditions`도 처음에는 꺼져 있다. [실습]
- 291~295줄의 순서: 26.7부터 `Verify Email`이 `Configure OTP`, `Update Password`보다 앞선다. 스스로 가입하고 이메일 확인을 켰다면 비밀번호는 이메일을 확인한 뒤에 정한다. [문서] upgrading `#verify-email-required-before-credentials-setup-during-user-self-registration`
- 26.8.3부터 비밀번호 찾기 메일은 같은 사람에게 30초에 한 통만 나간다. [문서] upgrading `#reset-password-emails-have-a-cooldown`

### 3. 근거가 없거나 지나친 것

- 112줄 "10배로 올리면 CPU가 튄다". 말은 맞지만 숫자가 없다. 공식 계산법(비밀번호 로그인 초당 15건에 vCPU 1개)을 쓰면 된다.
- 195줄 "HmacSHA256/512는 앱 호환성이 제한된다". 어느 앱이 어떤지 없다. 기본값을 두라는 결론은 그대로 쓴다.
- 86줄 PBKDF2가 "하드웨어 발전에 덜 유리하다". 왜 그런지 과정이 없다(아래).

### 4. 처음 배우는 사람이 막힐 자리

- 71~87줄: 솔트, 반복 횟수, 메모리 하드가 풀이 없이 나온다. "훔친 해시로 비밀번호를 짐작하는 공격을 느리게 만든다"에서 시작해, 그래픽 카드는 계산을 한꺼번에 많이 하지만 메모리는 넉넉하지 않다는 데까지 두세 문장으로 잇는다.
- 153~175, 227~248줄: 등록 과정이 그림에만 있다. 글로 먼저 쓴다. 특히 시크릿을 QR로 건네는 순간 서버와 앱이 같은 값을 나눠 갖는다는 것, Passkey는 공개 키만 건넨다는 것의 대비.
- 43~48줄 TOTP와 HOTP, Platform과 Roaming, 222줄 Resident Credential, 238, 245줄 challenge와 attestation, 262줄 Relying Party ID.
- 270줄: RP ID의 결과를 값으로 보여 준다. `auth.saessak.example`로 등록한 Passkey는 주소를 `login.saessak.example`로 옮기면 쓸 수 없다. RP ID를 `saessak.example`로 정해 두면 그 아래 주소 안에서는 옮길 수 있다. [문서] https://www.w3.org/TR/webauthn-3/
- 281~283줄: 임시 비밀번호로 로그인한 사람이 무엇을 보게 되나. 화면 한 장이면 된다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 옛 11장 27줄도 값을 `argon2id`로 적었다. 새 15장 2절에 옮기지 않는다.
- 해시 설정과 필수 작업은 옛 11장과, OTP와 WebAuthn 정책은 옛 12장과 겹친다. 새 글에서는 7장이 "어떻게 저장되고 옮겨 오나", 15장이 "정책을 어떻게 고르나", 16장이 "등록부터 로그인까지와 강제"를 맡으면 겹치지 않는다. 5장의 등록 그림 두 개는 16장으로 간다.
- WebAuthn의 원리는 OAuth 새 25장이 맡는다. 여기서는 켜는 곳과 Keycloak에 저장되는 것만 쓴다.

### 6. 빠진 것

- 사용자 프로필: 속성을 선언하고, 누가 보고 고치는지 정하고, 토큰에 싣기 전까지의 과정.
- 스스로 가입하기와 비밀번호 찾기. 켜는 곳(`Realm settings`의 `Login` 탭)과 메일 설정.
- 앱이 사용자에게 작업을 시키는 방법(AIA, `kc_action`). 계정 콘솔의 비밀번호 변경이 이것으로 돈다. [문서] server_admin `#con-aia_server_administration_guide`
- 사용자를 끄거나 지웠을 때 이미 있는 로그인이 어떻게 되나(새 10장 6절과 잇는다). 실습 결과는 이렇다. 끄면 리프레시가 400 `User disabled`, UserInfo가 401이 되고, 다른 앱을 열면 로그인 화면이 나온다. 그러나 세션은 지워지지 않는다. 다시 켜자 끄기 전에 받은 리프레시 토큰이 그대로 200이었다. 도난 때문에 껐다면 세션도 따로 끊어야 한다. 지우면 세션까지 없어진다(400 `Session not active`). 어느 쪽이든 이미 나간 액세스 토큰은 서명만 보는 API에서 만료될 때까지 통한다.

### 7. 살릴 것

- 118~143줄: 로그인에 성공한 순간 다시 해시한다는 그림과 함의 셋. 실습에서도 정책만 바꿨을 때는 그대로였고, 로그인하자 바뀌었다. 반복 횟수만 달라져도 다시 해시한다. 새 7장 3절.
- 145~147줄: "옛 해시는 확인만 하고, 로그인에 성공하면 Keycloak의 해시로 바꾼다"는 옮겨 오기 방식.
- 155~175, 229~248줄 등록 순서도 둘(16장). OTP는 등록을 마치면 바로 앱으로 돌아간다. [실습]
- 199~205줄 OTP 기기를 잃었을 때의 길 셋, 271줄 두 번째 수단을 함께 등록하게 하기.
- 279~283줄 Temporary와 Update Password의 관계. 보탤 사실: 임시 비밀번호인 사용자는 password grant가 400 `Account is not fully set up`이다. [실습] 부록의 오류 모음에도 넣을 문구다.
- 25~33줄 타입 표. 줄을 넷(비밀번호, OTP, Passkey, 복구 코드)으로 줄여 "Keycloak에 무엇이 저장되나"로 견준다.
- 269줄 HTTPS와 `localhost` 예외.

---

## 6장 Role, Group, Composite Role (새 8장의 바탕)

개념 설명은 대체로 맞고 예시가 좋다. 콘솔에서 하는 일을 적은 자리는 거의 다 틀렸다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 29 | `realm-admin`은 master Realm의 내장 역할이다 | 거꾸로다. master에 있는 것은 `admin`이다. `realm-admin`은 업무 Realm마다 있는 `realm-management` 클라이언트의 역할이고, master에는 `realm-management`가 없다 | [실습] |
| 95, 200 | 자식 그룹이 부모의 역할을 물려받는 것은 옵션이고, 상속 토글이 있다 | 언제나 물려받는다. 끄는 설정이 없다 | [실습] |
| 160 | 새 사용자가 `default-roles-…`의 하위 역할을 물려받는다. 고치는 자리는 `Realm roles` 목록이다 | 새 사용자만의 일이 아니다. 여기에 역할을 더하면 이미 있는 사용자의 다음 토큰에도 바로 들어간다. 고치는 자리는 `Realm settings`의 `User registration` 탭에 있는 `Default roles`다. 운영 중에 손대면 전원의 권한이 바뀐다 | [실습] |
| 201 | 일부 사용자만 `default-roles`가 없는 까닭은 Realm 생성 이전 사용자를 옮겼기 때문이다 | Realm보다 먼저 있는 사용자는 없으므로 까닭이 될 수 없다. 사용자에게서 이 역할을 떼었거나 역할 없이 들여온 경우를 본다(확인 필요) | 위와 같음 |
| 156 | 순환 참조는 금지된다(UI가 막는다) | 막지 않는다. a가 b를, b가 a를 품게 해도 저장되고 토큰도 나온다. 콘솔의 고르는 목록에서도 자기 자신만 빠진다 | [실습] 204. [소스] `AvailableRoleMappingResource.java` |
| 136, 151 | 역할의 `Composite` 토글을 켜고 고른다 | 토글은 없다. 역할 상세의 `Associated roles` 탭에서 `Assign role`로 더하면 합성 역할이 된다 | [소스] `RealmRoleTabs.tsx` |
| 193~194, 310 | `Role mapping` 탭의 `Effective` 토글을 켠다 | 그런 토글은 없다. `Hide inherited roles`를 끄면 그룹과 합성 역할로 받은 것까지 보인다 | [소스] `RoleMapping.tsx` |
| 209, 229 | `Full scope allowed`는 `Client scopes` 탭의 목록 위에 있다 | `Client scopes` 탭에서 `{클라이언트 ID}-dedicated`를 누르고, 그 안의 `Scope` 탭에 있다 | [소스]. [문서] upgrading `#full-scope-allowed-switch-on-clients-is-deprecated` |
| 101 | Members 탭에서 사용자를 추가하거나 이동한다 | 옮기기는 없다. `Add member`와 `Leave`뿐이다. 한 사람이 여러 그룹에 들어갈 수 있으므로 더한 뒤 옛 그룹에서 뺀다 | [소스] |
| 115 | 역할에는 속성이 없다 | `Attributes` 탭이 있다 | [실습], [소스] |
| 199, 203, 205, 233 | `Role Scope Mapper` | 없는 이름이다. role scope mapping이다. 매퍼는 따로 있는 부품이라 더 헷갈린다. 7장 21줄은 맞게 적었다 | [문서] server_admin `#_role_scope_mappings` |
| 264 | 합성 역할에 `*:admin`을 품는다 | 별표로 고르는 기능은 없다. 클라이언트마다 하나씩 더해야 하고, 새 클라이언트가 생기면 또 더해야 한다 | [소스] |

### 2. 낡은 것

- 207~225, 295, 311줄 `Full scope allowed`: 26.8.0에서 폐기 예고됐고 27에서는 스위치 자체가 없어진다(`facts.md` A-11). 켜진 클라이언트가 토큰을 받을 때마다 서버 로그에 경고가 남는다. 새 클라이언트에 자동으로 끄려면 클라이언트 정책을 건다. 내장 클라이언트 `security-admin-console`과 `admin-cli`에서 끄면 관리 콘솔 로그인이 깨질 수 있으니 실습에서도 건드리지 않게 한다. [문서] upgrading 위 자리, server_admin `#_full_scope_disabled_policy`
- 관리자 권한을 나누는 방법이 26.2에서 새로 정식이 됐다(Fine-grained admin permissions v2, 콘솔의 `Permissions`). 옛 글에는 없다. [문서] server_admin `#fine_grained_permissions`
- 26.3부터 관리 역할을 남에게 주는 일은 master의 `admin`만 한다. [문서] upgrading `#restrict-admin-role-mappings-to-server-administrators`
- 197~201줄: 26.8.0부터 꺼진 클라이언트의 역할은 토큰에 실리지 않는다. "토큰에 안 실린다"의 까닭 하나가 늘었다. [문서] upgrading `#disabled-clients-are-no-longer-added-to-the-token-audience`

### 3. 근거가 없거나 지나친 것

- 288, 292, 312줄: 자원마다 다른 권한은 Authorization Services로 넘어간다고만 한다. 앱이 자기 DB에서 확인하는 길과 SpiceDB 같은 전용 시스템이 더 흔한 답이다. 4장 314줄은 그렇게 적었다.
- 156, 294줄 "2단계가 현실적", 253~257줄의 인원과 역할 수 기준, 216줄 "대부분의 프로덕션 Client".

### 4. 처음 배우는 사람이 막힐 자리

- 비슷한 이름 셋의 관계가 이 장에서 가장 큰 구멍이다. 역할 주기(role mapping)는 누가 어떤 역할을 갖는가를 정한다. 역할 스코프 매핑(role scope mapping)은 그 가운데 어떤 역할까지 이 앱의 토큰에 실어도 되는가를 정한다. 역할 매퍼(role mapper)는 실을 역할을 토큰의 어느 칸에 어떤 모양으로 적는가를 정한다. 세 단계를 한 문장으로 이은 다음 각각을 설명한다.
- 168~181줄: 상태가 바뀌는 이야기가 아닌데 상태도로 그려, 차례대로 옮겨 가는 것처럼 보인다. 네 갈래가 한곳으로 모이는 그림으로 바꾼다.
- 94줄: 그룹의 속성이 "전파될 수 있다". 어떻게? User Attribute 매퍼가 그 사람이 속한 그룹의 속성까지 읽는다. 부모 그룹의 속성도 실렸다. [실습]
- 114줄: 그룹은 왜 기본으로 실리지 않고 역할은 실리나. `roles` 스코프에 역할 매퍼가 있고 그룹 매퍼는 어느 기본 스코프에도 없기 때문이다.
- 57줄: Spring의 컨버터 이야기가 개념 설명 가운데 끼어든다. OAuth 새 19장으로 보내고 링크만 둔다.

### 5. 다른 장과 겹치거나 어긋나는 것

- `realm-admin`을 두고 2장 124줄, 4장 484줄과 답이 셋으로 갈린다. 4장이 맞다.
- 160줄은 `default-roles-…`를 편집하라 하고 304줄은 "건드리지 말 것"이라 한다.
- 203줄 `Role Scope Mapper`와 7장 21줄 `Role Scope Mapping`이 같은 것을 다르게 부른다.
- 225줄("`photos` 토큰이 새면 `admin-console` 호출에도 통과한다")은 맞는 말이다. 3장 321줄은 다른 앱의 API가 거절한다고 했으니 서로 어긋난다. 이 장이 맞다.

### 6. 빠진 것

- 관리자 권한 나누기. "소라에게 사용자 조회만" 맡기는 두 길(`realm-management`의 `view-users`를 주기, Permissions로 특정 그룹만).
- `Full scope allowed`가 `aud`까지 바꾼다는 사실. 켜져 있으면 사용자의 역할이 있는 클라이언트가 모두 `aud`에 들어가고, 끄면 함께 사라진다. 끈 뒤에 API가 401을 내면 이것부터 본다. [실습]
- 역할을 매단 클라이언트 스코프. 그 역할이 하나도 없는 사용자에게는 스코프가 주어지지 않고, 오류 없이 토큰의 `scope`에서 빠진다. [실습], [소스] `DefaultClientSessionContext.java`
- 조직의 그룹(26.6)은 Realm의 그룹과 다른 것이다. 목록에도 따로 나온다. [실습]
- 새 사용자의 기본 그룹은 관리자가 만든 사용자에게도 걸리고, 이미 있는 사용자에게는 걸리지 않는다. 기본 역할과 반대라 나란히 놓고 설명할 만하다. [실습]

### 7. 살릴 것

- 37~55줄: 토큰에서 Realm 역할은 `realm_access.roles`, 클라이언트 역할은 `resource_access.{클라이언트}.roles`에 실린다. 실제 토큰 한 벌로 바꿔 보여 준다.
- 80~84줄: 여러 앱이 함께 쓰면 Realm 역할, 한 앱의 세부 권한이면 클라이언트 역할, 앱이 하나면 Realm 역할로 충분.
- 125~130줄: 역할 다섯을 매번 붙이는 대신 하나로 묶는다는 동기.
- 183~189줄: 실제로 가진 역할은 다섯 경로의 합집합이다. 새 8장 4절의 뼈대.
- 195줄: 펼친 역할을 보는 API 둘(`…/role-mappings/realm/composite`, `…/role-mappings/clients/{uuid}/composite`).
- 218~225, 235~245줄: 사진 앱과 관리자 콘솔의 예. 새 토큰이 어디까지 통하는지로 "왜 줄이나"를 보여 준다. 새싹농장 웹과 운영자 화면으로 바꾼다.
- 267~284줄 그룹에 역할을 붙이고 직무는 합성 역할로 묶는 본보기, 290~295줄 하지 말아야 할 넷 가운데 앞의 둘("권한 이름을 역할에 전부 박음", "그룹을 역할처럼 씀").
- 299~304줄 이름 짓는 규칙.

---

## 7장 Client Scope와 Protocol Mapper (새 9장의 바탕)

"스코프가 매퍼를 고르고, 매퍼가 값을 적는다"는 뼈대와 세 채널(ID 토큰, 액세스 토큰, UserInfo)의 구분은 좋다. 그러나 Default와 Optional의 설명이 거꾸로이고, 따라 하면 사용자의 이메일이 지워지는 요청 예가 들어 있다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 91~104 | `PUT /admin/realms/{realm}/users/{id}`에 `attributes`만 담아 보내 속성을 넣는다 | 204가 오지만 보내지 않은 `email`, `firstName`, `lastName`이 지워진다. 그 사람은 다음 로그인에서 계정 정보를 다시 적으라는 화면을 만난다. 게다가 선언하지 않은 속성은 저장되지도 않는다. 속성을 미리 선언해 두어도 이메일과 이름이 지워지는 것은 같다. 먼저 `Realm settings`의 `User profile` 탭에서 속성을 선언하고, 사용자를 GET으로 읽어 고친 전체를 PUT한다 | [실습] 선언하지 않은 속성으로 세 번, 선언한 속성으로 한 번. 모두 `email`, `firstName`, `lastName`이 비었다. 전체를 보내면 정상이었다 |
| 29~32, 48~49 | Default는 `roles`, `web-origins`이고 동의를 묻지 않는다. `profile`과 `email`은 Optional이다 | 새 클라이언트의 Default는 `profile`, `email`, `roles`, `web-origins`, `acr`, `basic`이다. Optional은 `address`, `phone`, `offline_access`, `microprofile-jwt`, `organization`이다. Default도 동의 화면에 나온다. 나오는지는 스코프마다의 `Display on consent screen`이 정한다 | [실습] `scope=openid`만 보내도 이메일과 이름이 토큰에 있고, 동의를 켠 앱은 이메일, 프로필, 역할을 물었다 |
| 226~228 | 커스텀 클레임은 `corp.department`, `https://corp.io/employee_number`처럼 짓는 것이 안전하다 | 매퍼의 `Token Claim Name`에서 점은 "안쪽으로 들어가라"는 뜻이다. 그대로 적으면 중첩 객체가 된다. 글자로 쓰려면 `\.`로 적는다 | [실습] 아래 출력 |
| 135~143 | 다섯 단계를 마치면 `aud`는 `corp-api`, `scope`는 `openid corp-profile`이다 | 이 절차에는 `aud`를 바꾸는 단계가 없다. 실제로는 `aud`가 `account`이고, `scope`에는 `profile email`도 들어 있다 | [실습] |
| 75, 77~79 | Script Mapper는 `--features=scripts`를 켜면 쓸 수 있다 | 그것만으로는 쓸 수 없다. 스크립트를 jar로 묶어 `providers` 폴더에 넣어야 콘솔의 매퍼 목록에 나온다. 콘솔에서 스크립트를 바로 적는 기능은 18에서 없어졌다 | [문서] upgrading `#removal-of-the-upload-scripts-feature`, https://www.keycloak.org/docs/latest/server_development/index.html |
| 133 | `Client Scopes → Evaluate` | `Clients`에서 앱을 고르고, `Client scopes` 탭의 `Evaluate`다. 스코프 목록 화면에는 없다 | [소스]. [문서] server_admin `#client_scopes_evaluate` |
| 47 | `/token` 요청에 scope를 싣는다 | 인가 코드 흐름에서 스코프는 인가 요청(`/auth`)에 적는다 | [실습] |
| 38, 211 | `openid`가 Realm 수준의 클라이언트 스코프로 제공된다 | 스코프 목록에 없다(2장 144줄과 같은 오류) | [실습] |
| 72 | Hardcoded Role은 외부 IdP 브로커링 뒤 기본 역할을 주는 데 쓴다 | 이름이 같은 두 가지를 섞었다. 여기서 말하는 매퍼는 토큰에만 역할을 적는다. 브로커링 뒤 사용자에게 역할을 붙이는 것은 IdP 쪽의 매퍼다(18장) | [실습] 두 매퍼 목록 |
| 71 | Hardcoded Claim으로 `aud`를 넣는다 | 되기는 한다(더해진다). 그러나 audience에는 전용 매퍼 `Audience`가 있고, 콘솔에서 무엇을 하는 설정인지 보인다. `iss`처럼 정해진 값은 이 매퍼로 바뀌지 않는다 | [실습] |
| 160 | 계정 콘솔의 Linked applications에서 철회한다. 관리자는 API로 일괄 철회한다 | 메뉴는 `Applications`다. API는 사용자 하나, 클라이언트 하나씩 지운다(`DELETE /admin/realms/{realm}/users/{id}/consents/{client}`). 한꺼번에 하는 요청은 없다 | [소스] `resources/admin/UserResource.java` |
| 164 | `offline_access`는 동의를 강제한다 | 동의를 켜지 않은 앱에서는 묻지 않고 준다. Keycloak이 막는 기준은 사용자의 `offline_access` 역할이다. 이 역할은 기본 역할에 들어 있어 처음에는 모두가 받을 수 있고, 빼면 이미 있는 사용자도 바로 막힌다 | [실습] `Offline tokens not allowed for the user or client` |
| 205 | OIDC 표준 스코프를 RFC로 고정했다 | RFC가 아니라 OpenID Foundation의 OpenID Connect Core다 | [문서] https://openid.net/specs/openid-connect-core-1_0.html |
| 223, 256 | Discovery의 `scopes_supported`, `claims_supported`가 실제 구성과 맞아야 라이브러리가 제대로 돈다 | 둘 다 권고 항목이고, 서버가 일부를 빼도 된다고 규격에 있다. Keycloak은 새 스코프를 자동으로 더하지만 `claims_supported`는 고정된 목록이라 커스텀 클레임이 나오지 않는다 | [실습]. [문서] https://openid.net/specs/openid-connect-discovery-1_0.html |
| 240~250 | `username`, `given name`, `family name`, `full name`은 User Property 매퍼다 | `full name`만 전용 타입(`User's full name`)이고 나머지는 모두 User Attribute다. `middle name`, `nickname`, `gender`, `birthdate`, `updated at`이 빠져 있다. 모두 14개다 | [실습] |
| 252 | "Include in 토글"을 끈다 | 이름은 `Add to ID token`, `Add to access token`, `Add to userinfo`, `Add to token introspection`, `Add to lightweight access token`이다 | [소스] |
| 261 | 민감한 값을 빼려면 Backchannel Logout으로 토큰을 폐기한다 | 백채널 로그아웃은 앱에 알리는 일이다. 이미 나간 액세스 토큰은 만료될 때까지 서명 검증을 통과한다 | [실습] 로그아웃 뒤 인트로스펙션은 `active:false`지만 JWT 자체는 유효. OAuth 옛 18장 315줄이 맞게 적었다 |
| 83 | 액세스 토큰의 `aud`는 OAuth 10장을 본다 | 옛 10장이 설명하는 것은 ID 토큰의 `aud`(클라이언트 ID)다. 둘을 같은 것으로 보면 3장 318줄 같은 오류가 생긴다 | OAuth 옛 10장 185, 244줄 |

점이 든 이름을 그대로 적었을 때와 `\.`로 적었을 때의 실제 토큰이다.

```json
{
  "corp": { "department": "platform" },
  "https://corp": { "io/employee_number": "A12345" },
  "corp.dept": "platform",
  "https://corp.io/emp": "A12345"
}
```

앞의 둘은 `corp.department`와 `https://corp.io/employee_number`, 뒤의 둘은 `corp\.dept`와 `https://corp\.io/emp`로 적은 결과다.

### 2. 낡은 것

- 114~123줄 매퍼의 입력란: `Add to token introspection`과 `Add to lightweight access token`이 더 있다.
- 가벼운 액세스 토큰(lightweight access token): `sub`, `aud`, 역할이 토큰에서 빠지고 인트로스펙션으로 채워진다. 181줄의 헤더 크기 문제에 대한 지금의 답이다. [실습]. [문서] server_admin `#using_lightweight_access_token`
- `basic` 스코프(25.0부터)가 `sub`와 `auth_time`을 넣는다. 정리한다며 이 스코프를 떼면 액세스 토큰에서 `sub`가 빠진다. [문서] upgrading `#new-default-client-scope-basic`
- 256줄: 스코프마다 `Include in OpenID Provider Metadata`로 Discovery에 낼지 정한다(26.5부터). [소스]
- 인트로스펙션은 26.6.2부터 토큰의 `aud`에 든 클라이언트가 물었을 때만 `active:true`다. [실습]. [문서] upgrading `#token-introspection-now-validates-audience-claim`
- 26.8.2부터 매퍼를 만들고 고치려면 Realm을 관리하는 권한이 있어야 한다. 클라이언트만 맡은 관리자에게 열어 주려면 `Allowed protocol mapper types for client administrators`에 종류를 적는다. [문서] upgrading `#protocol-mapper-management-restricted-to-realm-administrators`

### 3. 근거가 없거나 지나친 것

- 154, 268줄 "내부 클라이언트는 꺼 두는 것이 표준이다", 182줄 "빼는 전략이 많다", 228줄 "기업 시스템에서 자주 쓴다".
- 224줄 SIEM과 감사 로그가 "표준 클레임 이름을 전제로 필드를 매핑한다". 근거가 없고 이 장에 필요하지도 않다.
- 222줄 `email`을 `user_email`로 바꾸면 "호환이 깨진다". 라이브러리에서 이메일 칸이 비는 것이다. 무엇이 어떻게 깨지는지 쓴다.

### 4. 처음 배우는 사람이 막힐 자리

- 이름이 같은 세 곳의 관계. Realm에 만들어 둔 스코프, 클라이언트에 붙인 방식(`Default`, `Optional`), 요청에 적는 `scope`. "만들고, 붙이고, 부른다"의 세 단계로 먼저 잇는다. 토큰에 값이 없을 때 확인하는 순서도 이 셋이다.
- 39줄 Dedicated scope: 언제 이것을 쓰고 언제 스코프를 새로 만드나. "이 앱에만 필요하면 dedicated"라는 41줄의 답을 예와 함께 앞으로 당긴다.
- 74줄 Audience Resolve: 사용자의 클라이언트 역할이 토큰에 실리면, 그 클라이언트 이름을 `aud`에 자동으로 넣는 매퍼다. 기본 `roles` 스코프에 들어 있어 "넣은 적 없는 `aud`"의 까닭이 된다.
- 108줄 `Include in token scope`: 끄면 스코프는 일하는데 `scope` 클레임에 이름만 보이지 않는다. 결과를 견줘 보여 준다.
- 181줄 BFF, 152줄 `Consent screen text`가 스코프 쪽 설정이라는 것(클라이언트 쪽에도 비슷한 이름이 있다).
- 170~201줄: ID 토큰에 역할을 담으면 무엇이 곤란한지 과정이 없다. 화면을 그리려고 역할이 필요할 때 어떻게 하는지도 빠졌다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 200줄은 액세스 토큰에 이메일을 담는 것을 "흔한 실수"라고 하는데, Keycloak은 아무것도 하지 않으면 이메일과 이름을 액세스 토큰에 담는다. 29~30줄의 오류 때문에 이 사실이 가려졌다.
- 표준 스코프와 클레임 표(207~216줄)는 OAuth 새 14장과 겹친다. 여기서는 Keycloak에서 무엇이 기본으로 켜져 있는지만 쓴다.
- 21줄 `Role Scope Mapping`과 6장 203줄 `Role Scope Mapper`.
- 동의(146~164줄)는 4장 280줄, OAuth 새 4장과 겹친다. 켜는 곳은 9장 6절 한 곳에만 둔다.

### 6. 빠진 것

- audience를 설정하는 절차 전체. 스코프에 `Audience` 매퍼를 넣고, 앱에 붙이고, 요청하고, API가 확인한다. 81~83줄은 중요하다고만 한다. [문서] server_admin `#audience-support`
- 기본 스코프 때문에 액세스 토큰에 이름과 이메일이 담긴다는 사실과 끄는 법.
- 역할이 달린 스코프의 동작(6장 6번 참고).
- 토큰의 크기를 실제로 재 보는 것.

### 7. 살릴 것

- 85~143줄 다섯 단계 절차. 앞에 "사용자 프로필에 속성을 선언한다"를 더하고, 새싹농장의 지역 코드로 바꾼다. 새 9장 2절.
- 57줄: 스코프가 매퍼 묶음을 고르고, 매퍼마다 어느 토큰에 담을지 정하는 두 단계.
- 170~182줄 세 채널 표와 원칙, 186~195줄 판단 그림. 인트로스펙션을 넷째 채널로 더한다.
- 197~201줄 흔한 실수 셋.
- 158~160줄: 새 스코프가 생기면 다음 로그인에서 더해진 것만 묻는다. 실습에서도 이미 동의한 것은 다시 묻지 않았다.
- 232~234줄: 표준 클레임의 이름을 바꾸지 않기, 회사 값은 따로 묶기, 스코프를 역할별로 쪼개기.
- 258~262줄 바꾸기 전 점검표. 261줄만 고친다.

---

## 8장 Authorization Services와 UMA 2.0 (새 11장의 바탕)

왜 필요한가(1절)와 네 부품(2절)은 잘 썼다. 티켓을 누가 내주는가라는 가장 중요한 사실이 틀려 4절의 그림과 6절의 시나리오가 함께 무너진다. 예제의 값도 요청과 응답이 서로 다르다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 255, 180~183 | permission ticket은 Resource Server가 발급한다. 그림에서도 API 서버가 티켓을 스스로 만들어 내준다 | Keycloak이 발급한다. API 서버가 자기 서비스 계정으로 받은 토큰(PAT)을 들고 `/realms/{realm}/authz/protection/permission`에 "이 자원의 이 동작에 대한 티켓"을 달라고 하고, 받은 티켓을 클라이언트에게 넘긴다. 그림과 191, 262줄에는 이 왕복이 통째로 없다 | [실습] 201과 `ticket`. 티켓의 `azp`는 `farm-api`, `aud`는 Realm. [문서] authorization_services `#_service_protection_permission_api_papi` |
| 181, 195, 219 | API 서버가 로컬에서 정책을 판단하기도 한다 | 정책은 언제나 Keycloak이 판단한다. 앱 안의 Policy Enforcer가 스스로 하는 일은 요청 경로가 어느 자원인지 찾는 것과, 받은 토큰에 이미 적힌 허락을 읽는 것이다 | [문서] policy-enforcer |
| 237 | 판단 결과를 로컬에 캐시하고, Event Listener로 비운다 | 캐시하는 것은 경로와 자원의 연결이다(기본 30초, 1000개). 판단은 캐시하지 않아 정책을 지우면 다음 물음부터 달라진다. 이벤트 리스너로 비우는 구성은 근거를 찾지 못했다 | [문서] policy-enforcer의 `path-cache`. [실습] |
| 260, 279 | 사용자가 올린 문서를 API 서버가 Protection API로 등록하면 그 사용자의 것이 된다. 별도 서비스 계정이 필요하다 | 26.7부터 이렇게 만든 자원의 소유자는 언제나 API 서버다. `owner`를 보내도 덮어쓴다. 그래서 시나리오 2단계(소유자가 계정 콘솔에서 나눠 주기)가 되지 않는다. 사용자의 것으로 만들려면 Admin API로 만든다. 서비스 계정은 따로 만드는 것이 아니라 그 클라이언트의 것이고, `uma_protection` 역할이 저절로 붙는다 | [실습] `owner`에 민지의 ID를 보냈는데 응답의 소유자가 `farm-api`였고, 민지의 목록은 비어 있었다. [소스] `authorization/protection/resource/ResourceService.java`의 `create`(26.6까지는 보낸 값을 썼다). 공식 문서의 예는 아직 `"owner": "alice"`라 그대로 따라 하면 안 된다 |
| 133~168 | 요청과 응답이 한 벌인 것처럼 적었다 | 요청은 Realm `corp`, audience `doc-service`, 동작 `write`와 `read`이고, 응답은 Realm `docs`, `aud`는 `document-api`, 동작 `read`와 `edit`이다. `rsid`와 `sub`는 실제로는 UUID다 | 장 안의 모순. [실습] 아래 실제 값 |
| 201~217 | Quarkus 설정 예 | 이름과 모양이 다르다. `enable`이 아니라 `enabled`(기본 꺼짐), `paths`는 목록이 아니라 이름을 열쇠로 한 맵, 그 안의 `path`는 `paths`, `methods`도 맵이다 | [문서] https://quarkus.io/guides/security-keycloak-authorization (실행해 보지는 않았다) |
| 199 | 구 자바 어댑터는 22부터 제거됐다 | 19 무렵 폐기 예고, 24.0에서 Jetty용, 25.0에서 나머지 대부분이 없어졌다. Authorization Client 라이브러리와 Policy Enforcer는 지금도 있다 | [문서] release_notes `#most-of-java-adapters-removed` |
| 56, 57, 67, 123 | "소유자" 정책을 내장 타입처럼 쓴다 | 그런 타입은 없다. JavaScript 정책이나 SPI로 만들거나, UMA의 나눠 주기로 푼다. 소유자라도 허락하는 정책이 없으면 거절된다 | [실습] 정책이 없을 때 소유자도 403. 정책 provider 목록 |
| 102 | 정규식 정책: `email`이 `@corp.io`로 끝남 | 값 전체가 맞아야 한다. `@corp\.io$`는 실패한다. `.*@corp\.io`로 적는다 | [실습] |
| 123 | Permission 단계에서 Aggregated로 조합한다 | Aggregated는 정책의 한 종류다. permission에는 정책을 여럿 붙이고 판단 전략을 고른다 | [문서] authorization_services `#_policy_aggregated` |
| 103, 119 | JS 정책은 `--features=scripts`를 켜면 쓸 수 있다 | 매퍼와 마찬가지로 jar로 묶어 배포해야 한다. 26.6부터는 `scripts` 기능이 꺼져 있으면 배포도 되지 않는다 | [문서] upgrading `#javascript-based-policies-can-now-only-be-deployed-if-the-scripts-feature-is-enabled` |
| 256, 271 | 인가 서버가 요청자에게 추가 정보를 묻는 단계(Claims Gathering)가 있다 | 되묻는 기능은 없다. 클라이언트가 `claim_token`으로 값을 함께 보내는 방식만 된다 | [소스] 규격의 `need_info` 응답이 어디에도 없다 |
| 232 | 경로의 `{id}`가 자원의 ID로 해석된다 | 자원의 ID가 아니라 URI로 찾는다. `/documents/42`를 URI로 적은 자원을 미리 등록해 두어야 한다 | [문서] policy-enforcer |
| 233 | `X-Department` 헤더 값을 클레임으로 넣어 정책이 확인한다 | 헤더는 부르는 쪽이 지어낼 수 있다. 이대로 하면 헤더 한 줄로 권한을 얻는다. 부서는 토큰의 클레임에서 읽는다 | 위협 분석 |
| 44 | `Authorization Enabled`를 켠다 | 이름은 `Capability config`의 `Authorization`이고, `Client authentication`이 켜져 있어야 고를 수 있다. 콘솔은 서비스 계정도 함께 켠다 | [소스]. [실습] Admin API로 이것만 켜면 500이 난다 |
| 261, 278, 286 | 계정 콘솔의 My Resources는 기본으로 있다 | 메뉴는 `Resources`이고 그 안의 탭이 `My Resources`와 `Shared with Me`다. Realm의 `User-managed access`를 켜야 나온다(기본 꺼짐) | [실습] 꺼져 있으면 계정 API가 403 `User-managed access not enabled`. [소스] |

실제로 받은 RPT와 티켓이다. 필요한 줄만 남기고 Realm 이름은 `saessak`으로 바꿨다.

```json
{
  "azp": "farm-web",
  "aud": "farm-api",
  "sub": "35d8252e-8496-4511-930d-751ea6f7b708",
  "authorization": {
    "permissions": [
      { "scopes": ["write"], "rsid": "53dd2490-22fe-49b1-882d-c602fea6a4bc", "rsname": "Field 42" }
    ]
  }
}
```

```json
{
  "permissions": [ { "scopes": ["view"], "rsid": "4fdb14f9-3654-432f-af5a-d4f8c2d8052b" } ],
  "aud": "http://localhost:8180/realms/saessak",
  "sub": "2659409f-dbe5-4a39-90ef-cf4415373e3c",
  "azp": "farm-api"
}
```

공식 문서에 나온 Quarkus 설정의 모양이다.

```properties
quarkus.keycloak.policy-enforcer.enabled=true
quarkus.keycloak.policy-enforcer.paths.1.name=Scope Permission Resource
quarkus.keycloak.policy-enforcer.paths.1.paths=/api/protected/standard-way
quarkus.keycloak.policy-enforcer.paths.1.methods.get.method=GET
quarkus.keycloak.policy-enforcer.paths.1.methods.get.scopes=read
```

### 2. 낡은 것

- 44줄: 26.5부터 Authorization을 켜도 기본 자원과 정책이 생기지 않는다. 빈 상태에서 시작하고, 기본 설정(`Enforcing`)이 정책 없는 자원을 모두 거절한다. [실습]. [문서] upgrading `#default-authorization-policies-and-resources-are-no-longer-auto-created`
- 229~232줄 경로: 26.7.0부터 가운데에 별표가 든 URI(`/api/*/info`) 같은 잘못된 틀은 저장되지 않는다. 26.7.4와 26.8.0부터 맨 끝 빗금, 쿼리, `..`, 퍼센트 인코딩을 정리한 뒤 견준다. [문서] upgrading
- 233줄: 26.7.3부터 `kc.`로 시작하는 클레임은 서버만 쓴다. 티켓에 담은 값이 `claim_token`의 값을 이긴다. [문서] upgrading `#authorization-services-claim-handling-changes`
- 99줄 그룹 정책: 토큰의 `groups`에 경로 없이 이름만 있으면 26.8.0부터 맨 위 그룹으로만 본다. 하위 그룹을 가리키려면 그룹 매퍼의 `Full group path`를 켠다. [문서] upgrading `#group-policy-matching-for-bare-group-names-cve-2026-19608`
- AuthZEN(정책 엔진에 묻는 방식의 새 표준) 지원은 26.8에서 아직 실험이다. [실습] 기능 목록

### 3. 근거가 없거나 지나친 것

- 37줄: 앱의 코드에서 판단하면 "팀마다 구현 편차, 정책 변경 시 배포 필요"라며 단점만 적었다. 반대쪽의 값도 적는다. 요청마다 Keycloak에 물어보므로 느려지고, Keycloak이 멈추면 API의 권한 확인도 멈춘다. 자원이 생길 때마다 Keycloak에도 등록해야 한다.
- 237줄 "자주 쓰인다".
- 282줄 "Authorization Services는 이를 해결하는 엔진". 7절 쓸 것인가에서 앱의 DB 확인, SpiceDB와 견준 뒤에 말한다.

### 4. 처음 배우는 사람이 막힐 자리

- 127줄 RPT(Requesting Party Token): Requesting Party가 누구인지 먼저 나와야 한다. "자원을 쓰려는 사람"이고, 대개는 그냥 로그인한 사용자다.
- 129~144줄: 제목은 "UMA Ticket 기반 요청"인데 예에는 티켓이 없고 `permission`을 직접 적는다. 두 길을 나눈다. 클라이언트나 API가 자원의 이름을 알면 `permission`으로 바로 묻는다. 클라이언트가 모르면 API가 준 티켓을 낸다. grant type 이름에 uma가 있어도 앞의 길은 UMA와 상관없이 쓴다.
- 76~78줄 타입 수준 자원과 인스턴스: 밭 1만 개를 모두 등록해야 하나? 이 질문에 답하지 않는다.
- 84~87줄 두 permission: 언제 어느 것인지. "이 밭의 모든 동작에 같은 규칙"이면 자원 단위, "쓰기만 다른 규칙"이면 동작 단위.
- 197줄 Policy Enforcer, 233줄 Claim Information Point, 4장 317줄의 PDP: 약어보다 먼저 묻는 쪽, 판단하는 쪽, 막는 쪽으로 풀어 부른다.
- 172~189줄: 순서도에 화살표만 있고 글이 두 문장이다. 새 11장 4절은 티켓 없는 길을 먼저, 6절에서 티켓을 쓴다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 4장 318줄("꺼도 정책은 남는다")이 이 장의 설정을 통째로 잃게 만든다. 이 장에도 "끄면 모두 지워진다. 먼저 `Export` 탭에서 내려받아 둔다"를 적는다.
- 6장 288, 292줄이 이 장을 유일한 다음 단계로 소개한다.
- 27~29, 78줄의 예(문서, 급여, 환자)가 세 가지로 흩어져 있다. 밭 하나로 모은다.

### 6. 빠진 것

- 판단만 받는 방법. 토큰을 새로 받을 필요가 없으면 `response_mode=decision`으로 `{"result": true}`만 받고, `response_mode=permissions`로 허락 목록만 받는다. API 서버가 쓰기에는 이쪽이 단순하다. [실습]
- 거절의 모습. 허락이 없으면 403 `access_denied`(`not_authorized`), 없는 자원이면 400 `invalid_resource`다. 여러 개를 물으면 허락된 것만 담아 200을 준다. 일부가 빠졌는지는 앱이 세어 봐야 한다. [실습]
- `Evaluate` 탭: 사용자와 자원을 골라 미리 판단해 보는 화면.
- 자원은 이름으로도 ID로도 물을 수 있다(144줄은 ID만). [실습]

### 7. 살릴 것

- 23~31줄 역할만으로 안 되는 요구 셋과 "Role은 행위자 속성이지 리소스 속성이 아니다". "준호는 3번 밭만 고칠 수 있다"로 바꾼다. 새 11장 1절.
- 50~59줄 네 부품 표와 "정책은 조건, permission은 그 조건을 자원과 동작에 잇는 것"이라는 구분.
- 95~105줄 정책 타입 표(소유자 예를 빼고), 107~115줄 판단 전략 셋을 AND, OR, 다수결로 푼 대목.
- 121~123줄: 정책을 작게 쪼개 이름을 붙이고 다시 쓴다.
- 221~227줄 Enforcement mode 셋과 `ENFORCING`이 원칙인 까닭.
- 245줄 구글 드라이브의 공유 단추에 빗댄 설명. UMA가 무엇을 표준으로 만들었는지 한 번에 보인다.
- 258~264줄 나눠 주는 시나리오(1단계와 3단계를 고쳐서). 실습에서 소유자가 나눠 주기 전에는 403 `request_submitted`, 나눠 준 뒤에는 200이었다. 앞의 답은 "거절됐고, 요청이 소유자에게 전달됐다"는 뜻이고, 실제로 민지의 요청 목록에 준호가 나타났다. 보탤 사실: `User-managed access`를 나중에 꺼도 이미 나눠 준 허락은 그대로 통한다. [실습]
- 266~273줄 OAuth와 견준 표, 277줄 "단순한 역할로 충분하면 도입하지 않는다".

---

## 새 목차에 대한 의견

`toc.md`의 1~13장과 `guide.md`의 확정 절 구성을 함께 봤다. 순서는 그대로 두면 된다. 여러 앱 SSO를 4장 3절에, `kc-admin-api`를 6장 3절에 둔 것, 해시와 등록과 정책을 7, 15, 16장으로 나눈 것은 옛 글의 문제를 이미 풀었다.

### 아직 guide.md에 없는 것

- 11장 6절(사용자가 직접 나눠 주기)의 실습은 자원을 Admin API로 만들어야 한다. 공식 문서처럼 Protection API에 `"owner"`를 적어 보내면 26.7부터는 소유자가 `farm-api`가 된다. 그러면 민지의 `My Resources`가 비어 있고 나눠 주기는 400 `invalid_resource`로 끝난다. Admin API로 소유자를 민지로 정해 만들고 Realm의 `User-managed access`를 켜자 나눠 주기부터 준호의 조회까지 됐다. [실습]
- 10장 6절에서 확인하라고 한 "사용자를 끄거나 지웠을 때"의 결과는 이 보고의 5장 6번에 있다. 끄기만 하면 세션이 남아, 다시 켰을 때 옛 리프레시 토큰이 되살아난다. "계정을 끄고 세션도 끊는다"를 한 벌로 가르친다. [실습]

### 배우는 데 차이가 나는 것

10:11에 본 `guide.md`를 두고 적었다. 10:30에 고친 판에 아래 열 가지가 모두 들어간 것을 확인했으므로 까닭을 남기는 기록으로 둔다. 절 번호는 10:11 판의 것이다.

1. 6장 3절과 9장 3절을 한 예로 잇는다. 서비스 계정으로 Admin API를 부르려면 역할(8장)과 스코프, `aud`(9장)를 배우기 전에 써야 한다. 6장에서는 역할만 주고 401을 먼저 겪은 다음 `kc-admin-api`를 붙여 200을 보는 데까지 하고, 까닭은 9장 3절에서 그 토큰의 `aud`를 다시 꺼내 설명한다. 그래야 audience가 추상적인 말로 남지 않는다.
2. 4장 5절과 18장 4절의 경계를 옮긴다. guide는 4장에서 "이메일 도메인으로 로그인 화면이 갈리는 모습"을 보이라고 한다. 그런데 조직에 도메인만 적으면 달라지는 것은 아이디를 먼저 묻는 화면뿐이고, 다른 로그인 서버로 보내는 모습은 IdP가 있어야 나온다. 독자는 IdP를 18장에서 배운다. 4장은 "아이디 먼저" 화면과 `organization` 클레임까지, 보내기는 18장 4절로 나눈다.
3. 8장 5절의 대안을 둘로 나눈다. `Full scope allowed`를 끄고 앱의 전용 스코프(`…-dedicated`)에 역할을 더하는 것은 8장에서 할 수 있다. 역할을 매단 클라이언트 스코프는 스코프를 배운 9장으로 보낸다.
4. 7장 1절과 9장 2절은 같은 속성(지역 코드)으로 잇는다. 7장에서 선언하고 값을 넣고, 9장에서 토큰에 싣는다. Admin API로 값을 넣는 예는 7장에 한 번만 두고 "읽어서 전체를 되돌려 보낸다"를 함께 가르친다. 속성을 선언해 두어도 일부만 보내면 이메일과 이름이 지워지므로, 새 글에서도 같은 사고가 나기 쉬운 자리다.
5. 5장 5절의 "지우면 안 되는 까닭"은 실제와 다르다. 서버가 삭제를 거절하므로 "지울 수는 없다. 끄면 이런 일이 생긴다"로 바꾼다(4장 표의 476줄).
6. 빠진 주제가 셋 있다.
   - 클라이언트 정책(Client Policies). 공유 결정 4(PKCE)와 6(토큰 줄이기)을 모든 앱에 지키게 하는 방법이고, 6장 6절의 시크릿 교체도 이것으로 건다. 6장에서 갑자기 나오지 않게 5장 3절 끝에서 이름과 쓰임을 먼저 알린다.
   - 스스로 가입하기. 1장 1절이 회원 가입을 Keycloak이 대신하는 일로 꼽는데, 켜는 법이 어느 장에도 없다. 7장 5절의 메일 실습 앞에 한 대목이면 된다.
   - 평소의 서명 키 교체. 10장 6절에는 급할 때 바꾸는 이야기만 있고, 31장의 운영 달력은 "키"를 배운 것으로 친다. 새 키를 더하고 옛 키를 확인용으로 남겨 두는 평소의 순서를 10장 6절에서 급할 때와 견준다. [문서] server_admin `#rotating-keys`
7. 13장은 9장의 `aud`를 바로 이어받는데 그 사이에 11장(자원 단위 권한)과 12장(SAML)이 있다. 자리를 옮기지 않는다면 9장 3절 끝에 "받은 토큰을 다음 서비스에 그대로 넘기면 안 되는 까닭은 13장"이라고 잇고, 13장은 9장의 토큰을 다시 보여 주며 시작한다.
8. 10장 4절에 쿠키를 넣는다. 세션의 수명과 브라우저 쿠키의 수명은 다른 것이고, `Remember me`는 둘을 함께 바꾼다. 실습에서 `Remember me`를 고르면 `KEYCLOAK_IDENTITY`에 Max-Age가 붙었다. 4장 3절이 쿠키 이름을 소개하므로 바로 이어진다.
9. OAuth 스터디와 겹치는 넷의 몫을 정한다. 자동 등록(5장 6절과 OAuth 21장), 토큰 교환(13장과 OAuth 19장), SSO(4장 3절과 OAuth 22장), Passkey(16장과 OAuth 25장). OAuth 쪽은 규격과 오가는 순서, 이쪽은 켜는 곳과 Keycloak의 실제 응답을 맡으면 같은 그림을 두 번 그리지 않는다.
10. 실습 Realm(`realm.py`)이 본문과 어긋나는 자리가 있다. 모르고 쓰면 독자가 글과 다른 결과를 본다.
    - 공유 결정 4는 로그인하는 클라이언트에 PKCE를 요구한다는데 `farm-web`에는 꺼져 있다. 5장 3절에서 켜기 전과 뒤를 견주는 실습으로 쓰면 좋다.
    - 공유 결정 5는 "실습에서만 포트 뒤 별표"라는데 실제 등록은 `http://localhost:8090/*`, `http://127.0.0.1/*`로 경로에 별표가 있다. 결정의 문장이나 등록 값 가운데 하나를 맞춘다.
    - `farm-web`에는 `organization` 스코프가 붙어 있지 않다. 4장 5절에서 클레임을 보려면 붙이는 단계가 있어야 한다.
    - 사용자 프로필에 선언된 속성은 `username`, `email`, `firstName`, `lastName`뿐이다. 지역 코드는 선언부터 한다.

---

## 공개하면 안 되는 이름

이 저장소는 공개돼 있으므로 여기에도 실제 이름은 옮겨 적지 않는다. 줄 번호와 종류만 적는다.

| 장 | 줄 | 종류 | 새 글에서 |
|---|---|---|---|
| 4장 | 308, 320, 384, 392 | 사내 서버 앱의 이름 | 새싹농장 웹(`farm-web`), 새싹농장 API(`farm-api`) |
| 4장 | 343, 361, 372, 373, 385 | 그 앱의 클라이언트 ID와 서비스 계정 이름 | `farm-web`, `service-account-field-batch` |
| 4장 | 385, 390, 394, 395, 396 | 사내 배치의 이름 | 밭 통계 배치(`field-batch`) |
| 4장 | 357, 493, 518, 523, 527 | 실제 제품 이름으로 보이는 Realm 이름 | `saessak` |
| 4장 | 504 | 실제 개발용 로그인 서버의 주소로 보이는 URL | `http://localhost:8180/realms/saessak/account/` |
| 7장 | 138 | 글쓴이의 아이디로 보이는 username | `minji` |

4장에서 이름이 나오는 줄을 모두 모으면 308, 320, 343, 357, 361, 372, 373, 384, 385, 390, 392, 394, 395, 396, 493, 504, 518, 523, 527이다. 같은 검색으로 옛 9~24장, README, OAuth 1~20장에서는 더 나오지 않았다. 지운 뒤에도 git 이력에는 남는다. 이력까지 지울지는 저장소 주인이 정할 일이다.

실제로 남이 가진 도메인일 수 있는 예시 주소도 있다. 예약된 `.example`로 바꾼다. 2장 84줄, 3장 154, 155, 167, 175, 176, 267, 275, 277~279, 288, 342, 345줄, 7장 75, 228줄, 8장 102줄.

---

## 확인하지 못한 것

- 8장의 Quarkus 설정을 실제 앱에서 돌려 보지 않았다. 공식 문서의 이름과 견줬을 뿐이다.
- 서드파티 쿠키를 막은 실제 브라우저에서 iframe 방식이 실패하는 모습. 문서로만 확인했다.
- Passkey 등록과 mTLS 인증은 문서와 소스로만 봤다. 암호 관리자 사이에 Passkey를 옮기는 기능의 지금 상태도 확인하지 않았다.
- 7장 91~104줄의 PUT이 이메일과 이름을 지우는 동작이 어느 판부터인지. 26.8.4에서 그렇다는 것만 확인했다.
- Realm을 몇 개까지 두어도 되는지. 공식 수치를 찾지 못했다.
- RH-SSO의 연장 지원이 끝나는 날. Red Hat 문서에서 확인한 것은 유지보수 지원이 2025-06-30에 끝났다는 것까지다.
- `default-roles-…`가 없는 사용자가 생기는 경로(6장 201줄).

## 실험 뒷정리

내 Realm `saessak-rv3`과 `saessak-rv3b`는 지웠고, 남의 Realm과 `master`의 설정은 바꾸지 않았다. 처음에 `kc.sh export`를 확인하려고 컨테이너를 하나 띄웠는데, 그때 메모리가 모자라 공용 서버가 한 번 다시 시작됐다(09:51). 바로 지웠고 그 뒤로는 띄우지 않았다. 같은 확인은 review-17-24가 했다.

---

## 가장 심각한 오류 10개

1. 7장 91~104줄: 속성만 담은 `PUT /users/{id}` 예제. 204가 오지만 그 사용자의 이메일과 이름이 지워진다. 선언하지 않은 속성은 저장되지도 않는다.
2. 4장 318줄: Authorization을 껐다 켜도 정책이 남는다고 했다. 끄는 순간 자원, 정책, 스코프가 모두 지워지고 콘솔은 경고하지 않는다.
3. 4장 134줄: 시크릿을 손으로 다시 만들고 옛것에 유예를 둔다고 했다. 옛 시크릿은 바로 401이 되어 돌던 서비스가 멈춘다.
4. 3장 318, 321줄: 다른 앱의 토큰은 `aud`가 달라 API가 거절한다고 했다. 기본 `aud`는 두 앱 모두 `account`라 가려낼 수 없고, 따로 확인하지 않는 API에서는 그대로 통한다.
5. 4장 76, 543줄: PKCE를 강제하는 것이 기본이라고 했다. 기본은 꺼져 있어 PKCE 없이도 토큰이 나온다.
6. 4장 352~377줄: `realm-management` 역할만 주면 Admin API를 부를 수 있다고 했다. 26.8.2부터는 `kc-admin-api` 스코프가 없으면 401이고, 역할이 실리는 자리도 틀렸다.
7. 3장 211, 136줄: 데이터를 둘 나라나 규제 때문에 Realm을 나누라고 했다. Realm은 모두 같은 DB에 있어 데이터가 있는 곳은 그대로다.
8. 3장 338, 342, 345줄: 서드파티 쿠키 차단이 SSO를 깨므로 파트너 도메인을 CNAME으로 묶으라고 했다. 로그인은 주소창이 옮겨 가는 방식이라 상관없다. OAuth 스터디와도 정반대다.
9. 7장 29~32, 48~49줄: `profile`과 `email`은 요청할 때만 담기고 Default는 동의를 묻지 않는다고 했다. 둘 다 거꾸로다. 아무것도 하지 않으면 이메일과 이름이 모든 액세스 토큰에 실린다.
10. 2장 181, 270줄: 세션을 Infinispan 메모리로만 나눠 갖는다고 했다. 26.0부터 DB에 저장된다. 옛 19장도 같은 오류다.

그다음으로 무거운 것: 8장 255줄(permission ticket을 내주는 쪽이 틀려 그림과 시나리오가 함께 틀림), 7장 228줄(점이 든 클레임 이름이 중첩 객체로 쪼개짐), 8장 260줄(26.7부터 자원의 소유자가 API 서버가 됨), 4장 171, 396줄(서비스 계정의 `sub`), 6장 95, 200줄(없는 상속 토글).
