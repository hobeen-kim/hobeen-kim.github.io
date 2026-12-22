# Keycloak 개편용 사실 자료 (26.0부터 26.8.4까지)

조사일: 2026-12-22. 기준 판: Keycloak **26.8.4**(2026-12-21 출시). 새 목차(`toc.md`)의 장 번호를 기준으로 "N장"이라고 적는다.

읽는 법

- **"실행 확인"**은 떠 있는 실습 서버(26.8.4, PostgreSQL 18)나 26.8.4 배포판, 이미지에서 직접 본 것이다. 시험은 Realm `saessak-facts`에서 했다. 나머지는 옆에 적은 출처에서 확인했다.
- 약어
  - [RN 26.x]: 릴리스 노트. `https://www.keycloak.org/docs/latest/release_notes/index.html#keycloak-26-8-0` 꼴의 앵커
  - [UP 26.x]: 업그레이드 안내. `https://www.keycloak.org/docs/latest/upgrading/index.html#migrating-to-26-8-0` 꼴의 앵커
  - [SRC 경로]: 26.8.4 태그의 소스. `https://github.com/keycloak/keycloak/blob/26.8.4/<경로>`
- 괄호 안의 판 번호(26.6)는 "그 판부터"라는 뜻이다. 셋째 자리까지 적은 것(26.8.2)은 패치 판에서 바뀐 것이다.
- "정식"은 문서의 supported, "미리보기"는 preview, "실험"은 experimental, "폐기 예고"는 deprecated다.
- 실습 서버는 처음에 컨테이너로, 09:53부터는 맥에서 직접 돌았다. 옮긴 뒤 토큰 교환, Admin API, 대리 로그인, JWT 인가, SCIM 시험을 다시 돌려 같은 결과를 얻었다. 예시에 나오는 `172.21.0.1`은 컨테이너로 돌 때 찍힌 주소다. 컨테이너 이미지에서만 다른 값은 "컨테이너 이미지에서는"이라고 적었다.
- 확인하지 못한 것과 출처끼리 다른 것은 맨 끝 N절에 모았다.

## 0. 새 목차에 영향을 주는 변화

### 0-1. 절 구성까지 손봐야 하는 것

| 바뀐 사실 | 영향을 받는 장 |
|---|---|
| **Admin REST API를 부르는 토큰에 `kc-admin-api` 스코프가 꼭 있어야 한다**(26.8.2). 서비스 계정에 역할만 주면 까닭이 적히지 않은 401이 난다 | 6장 "권한 주기", 8장 "관리자 권한 나누기", 27장 "권한". 스코프를 붙이는 걸음을 넣는다 |
| **토큰 교환이 쓰임마다 다른 기능으로 갈라졌다.** 우리 토큰끼리는 표준 토큰 교환(정식), 바깥 토큰은 JWT Authorization Grant(정식), 대신 행동하기는 위임(미리보기). 교환으로 남의 토큰을 만드는 것은 27에서 없어지고 대체 기능이 없다 | 13장. "바깥 토큰 들이기"는 토큰 교환이 아니다. 대리 로그인은 관리자가 콘솔이나 API로 하는 것만 다룬다 |
| **`Full scope allowed`가 폐기 예고**(26.8)이고 27에서 없어진다. 새 클라이언트는 아직 켜진 채로 만들어진다 | 8장 "토큰에 담기는 역할 줄이기", 9장. 스위치를 끄는 이야기에서 역할 스코프 매핑을 정하는 이야기로 |
| **다중 클러스터의 답이 바뀌었다.** v2(`stateless`, 26.8 정식)는 외부 Infinispan 없이 모두 요청을 받는다. 조건은 동기 복제 DB와 10ms 미만의 커밋 지연 | 24장 "여러 지역". active/passive와 외부 Infinispan을 뼈대로 삼지 않는다 |
| **패치 판만 멈추지 않고 올릴 수 있고(26.6), 패치에도 깨지는 변경이 온다**(26.8.1~26.8.3). 26.8.2는 롤링도 안 된다. Keycloak 27이 2027년 3월로 예고됐다 | 30장 "멈추지 않고 올리기", 25장 "업데이트". 30장에 **"27을 준비하기"** 절이 필요하다(A-11) |
| **SCIM이 정식으로 들어왔다**(26.8). Keycloak이 서버이고, HR 시스템이나 Entra ID가 사용자를 넣어 준다. LDAP처럼 읽어 오는 것이 아니다 | 17장 SCIM 절. 방향을 분명히 하고 실습도 할 수 있다(G-2의 요청) |
| 정식이 된 기능인데 목차에 자리가 없다: **Workflows**(26.6), 클라이언트 정책과 Client Secret Rotation(26.8), MCP 서버의 인가 서버로 쓰기(안내 문서) | Workflows는 27장이나 15장에 한 절, 시크릿 교체는 6장에서 정식 기능으로 |

### 0-2. 절은 그대로이고 내용이 달라지는 것

| 바뀐 사실 | 영향을 받는 장 |
|---|---|
| 온라인 세션과 로그인 실패 기록이 DB에 있다. 노드는 DB의 테이블로 서로를 찾는다. 고정 세션은 필요 없다 | 10, 15, 24, 26장 |
| 새 Realm의 로그인 흐름이 `Browser - Conditional 2FA`로 바뀌었다. Passkey는 정식이지만 Realm에서 켜야 한다. 복구 코드도 정식이지만 흐름에서 꺼져 있다 | 14, 16장 |
| 메일 확인을 켠 가입 화면에는 비밀번호 칸이 없다(26.7). 필수 작업의 순서도 바뀌었다 | 7, 14, 15장 |
| 사용자 프로필에 정의하지 않은 속성은 조용히 버려진다. 그것을 허용하는 설정은 27에서 없어진다 | 7, 9장 |
| `sid`는 UUID가 아니고, 오프라인 토큰에도 `exp`가 있다. introspection은 부르는 쪽이 `aud`에 있어야 하고, lightweight 토큰으로 UserInfo를 부를 수 없다 | 9, 10장 |
| 카카오는 OIDC로 서명까지 검증해 붙일 수 있다. 네이버는 OAuth v2 공급자에 클레임 경로를 적는다 | 18장 |
| 기본 로그인 테마는 `keycloak.v2`. 27에서 PatternFly 6으로 바뀌며 직접 만든 테마가 깨진다고 예고했다 | 22장 |
| CRD는 `v2beta1`, Operator의 기본 업데이트는 "모두 내리고 새로"이다 | 25장 |
| `start --optimized`는 지금의 표준이지만 27에서 없어진다 | 23장 |
| Authenticator, 이벤트 리스너는 모두 내부 SPI다. 공개 SPI는 여덟뿐이다 | 19, 20장 |
| Node.js 어댑터가 2026년 12월에 지원 종료됐다. Spring Boot 어댑터는 이미 없다 | 5장, 부록 |

### 0-3. 장마다 볼 절

| 장 | 볼 절 | 장 | 볼 절 |
|---|---|---|---|
| 1 | L, J-6, A-11 | 17 | G-1, G-2, G-3 |
| 2 | C-3, C-6, C-7, E-11 | 18 | G-4, G-5, H-6 |
| 3 | E-4, E-6, E-7, D-4 | 19 | I-1~I-7, J-10 |
| 4 | B-1, B-4, E-11, J-12 | 20 | I-1~I-4, I-6, F-2, F-3 |
| 5 | E-11, K-6, K-7, A-7 | 21 | I-1, I-3, I-4, I-6 |
| 6 | K-1, E-4, F-1(clients), H-3, A-9 | 22 | I-8~I-12, A-11 |
| 7 | E-10, E-11, F-4~F-6 | 23 | C 전체, D-2, A-11 |
| 8 | K-2, K-3, E-11 | 24 | D-3~D-7, J-4 |
| 9 | E-4, E-5, E-6 | 25 | J-1~J-4, J-7 |
| 10 | E-1~E-3, E-7, E-8, E-12, D-4 | 26 | D-1~D-4, J-7, J-9 |
| 11 | A-6, A-8, I-7 | 27 | K 전체 |
| 12 | A-6, A-8, A-10의 SAML 항목 | 28 | J-12, J-5, E-12 |
| 13 | H 전체 | 29 | J-8~J-11 |
| 14 | F-1~F-3, F-8 | 30 | A 전체, J-4~J-6 |
| 15 | E-9, E-10, F-5, F-7 | 31 | C, D-7, J-7 |
| 16 | F-1, F-4, F-6, F-8 | 모두 | M(잘못 알려진 것), N(미확인과 불일치) |


## A. 26.0부터 26.8까지 판마다 바뀐 것

출처는 모두 릴리스 노트([RN])와 업그레이드 안내([UP])의 해당 판 절이다. 앵커는 `#keycloak-26-8-0`(RN), `#migrating-to-26-8-0`(UP) 꼴이다.

### A-0. 출시일 ([GitHub Releases](https://github.com/keycloak/keycloak/releases), 2026-12-22 확인)

| 판 | 첫 출시 | 그 줄의 마지막 GitHub 릴리스 |
|---|---|---|
| 26.0 | 2024-10-04 | 26.0.8 (2025-01-13) |
| 26.1 | 2025-01-15 | 26.1.5 (2025-04-11) |
| 26.2 | 2025-04-11 | 26.2.5 (2025-05-28) |
| 26.3 | 2025-07-02 | 26.3.5 (2025-09-25) |
| 26.4 | 2025-09-30 | 26.4.7 (2025-12-01) |
| 26.5 | 2026-01-06 | 26.5.7 (2026-04-02) |
| 26.6 | 2026-04-08 | 26.6.4 (2026-06-26) |
| 26.7 | 2026-07-09 | 26.7.5 (2026-09-30) |
| 26.8 | 2026-10-01 | 26.8.4 (2026-12-21) |

- 저장소에는 26.4.19, 26.6.10처럼 GitHub 릴리스 목록에 없는 태그도 있다(`git ls-remote --tags` 실행 확인). 커뮤니티판으로 공지된 릴리스가 아니므로 본문에서 "최신 패치"로 쓰지 않는다.
- 패치 판에도 깨지는 변경이 들어온다. 26.8.1, 26.8.2, 26.8.3의 [UP] 절은 저마다 길고 대부분 보안 수정(CVE)이다. "패치는 안심하고 올린다"는 말은 쓰지 않는다.

### A-1. 26.0 (2024-10-04)

- 정식 지원: Organizations.
- 기본값 변경
  - `persistent-user-sessions`가 기본으로 켜졌다. 온라인 세션까지 전부 DB에 저장한다. 세션 캐시는 기본 10,000개, owner 1.
  - 새 로그인 테마 `keycloak.v2`가 기본(어두운 화면 지원). 로그인 테마를 명시하지 않은 Realm은 자동으로 v2로 바뀐다. v1은 폐기 예고.
  - 유휴 시간에 붙던 2분 여유가 없어졌다(세션을 DB에 저장할 때).
  - 폐기(revoke)한 액세스 토큰을 DB에 적어 재시작 뒤에도 유지한다.
  - `security-admin-console`과 `admin-cli`가 lightweight access token을 쓴다.
  - 빌드 옵션이 최적화 이미지에 저장된 값과 다르면 경고가 아니라 시작 실패. `--optimized`는 먼저 build한 이미지가 있어야 한다.
  - `kc.sh import`에서도 `${...}` 자리표시자를 바꿔 넣는다. `--import-realm`으로 master Realm도 가져올 수 있다.
- 새 기능: 부트스트랩 관리자 옵션(`KC_BOOTSTRAP_ADMIN_USERNAME`, `KC_BOOTSTRAP_ADMIN_PASSWORD`)과 `kc.sh bootstrap-admin` 명령, `proxy-trusted-addresses`, `proxy-protocol-enabled`, `https-certificates-reload-period`(기본 1시간), `cache-embedded-<이름>-max-count`, OpenTelemetry 추적(미리보기), DPoP를 모든 grant에서 지원(미리보기).
- 폐기 예고: `KEYCLOAK_ADMIN`, `KEYCLOAK_ADMIN_PASSWORD`. 이벤트 `UPDATE_PASSWORD`, `UPDATE_TOTP`, `REMOVE_TOTP`(대신 `UPDATE_CREDENTIAL`, `REMOVE_CREDENTIAL`).
- 제거: hostname v1, `proxy` 옵션, GELF 로그, `_LEGACY` 쿠키, 로그아웃의 `redirect_uri` 파라미터, 서버가 내려주던 `/js/keycloak.js`, `keycloak-js`의 UMD 배포, JEE(javax) admin-client, `keycloak-test-helper`, 어댑터 BOM.
- 클라이언트 라이브러리(`keycloak-admin-client`, `keycloak-authz-client`, `keycloak-policy-enforcer`)가 서버와 따로 출시되기 시작했다. Realm JSON 응답에서 identityProviders 목록이 빠졌다(내보내기에는 있다).
- 26.0.6: Vault 키의 `_`는 `__`로 찾는다(KEY_ONLY 해석기). 26.0.8: Realm 설정에서 시스템 속성을 쓰려면 `spi-admin-allowed-system-variables`로 허용해야 한다.

### A-2. 26.1 (2025-01-15)

- 정식 지원: OpenTelemetry 추적(`opentelemetry` 기본 켜짐). `prompt=create`(가입 화면으로 바로 보내기).
- 기본값 변경: 클러스터 노드 찾기가 UDP 멀티캐스트에서 **`jdbc-ping`**(DB 테이블)으로 바뀌었다. `--cache-config-file`이 없어도 `conf/cache-ispn.xml`을 읽는다.
- 동작 변경
  - `offline_access`를 첫 요청부터 달면 온라인 세션을 남기지 않는다. 그래서 SSO 세션도 생기지 않는다.
  - 서비스 계정용 매퍼 셋(client_id, clientHost, clientAddress)이 `service_account` 클라이언트 스코프로 옮겨졌다.
  - `KEYCLOAK_SESSION` 쿠키에 세션 ID의 해시만 담는다(그 전에는 `realm/userId/sessionId`가 평문). `AUTH_SESSION_ID`에는 서명이 붙는다.
  - `robots.txt` 제거.
- 새 기능: 클라이언트별 "Minimum ACR value", 조건 실행 `Condition - sub-flow executed`와 `Condition - client scope`, Operator의 NetworkPolicy(미리보기), Send Reset Email의 `force-login`(26.1.1, 26.1.3에서 기본값 `only-federated`).
- 폐기 예고: 운영 모드에서 `db`의 기본값 `dev-file`, 전송 스택 `udp`, `jdbc-ping-udp`, `tcp`, `azure`, `ec2`, `google`, 가입용 `/protocol/openid-connect/registrations` 주소.
- 제거: OpenShift v3 브로커.

### A-3. 26.2 (2025-04-11)

- 정식 지원: **표준 토큰 교환**(`token-exchange-standard:v2`, 내부 토큰끼리), **세분화 관리자 권한 v2**(`admin-fine-grained-authz:v2`, Realm마다 "Admin Permissions"를 켠다), 사용자 이벤트 지표.
- 기본값 변경
  - TCP 전송 스택의 노드 사이 통신이 자동으로 만든 키로 **mTLS 암호화**된다(`cache-embedded-mtls-enabled` 기본 true).
  - `private_key_jwt`, `client_secret_jwt`의 `aud`는 하나만 허용. 서명 JWT의 유효 시간은 기본 60초("Max expiration").
  - Operator가 NetworkPolicy를 기본으로 만든다.
  - `X-Forwarded-Host`에 포트가 없으면 포트를 붙이지 않는다(그 전에는 실제 포트를 붙였다).
- 새 기능: Operator의 `Auto` 업데이트 전략(같은 판 안에서 이미지만 바뀔 때), `kc.sh update-compatibility`, ECS 형식 JSON 로그, CRL 캐시, SMTP XOAUTH2, 액세스 토큰 헤더 `at+jwt` 선택, Client Policy로 인증 흐름 고르기.
- 제거: `X-XSS-Protection` 헤더. Oracle 드라이버는 `ojdbc11`이 아니라 `ojdbc17`.
- FGAP v1에서 v2로 자동 이전은 없다. 토큰 교환 권한은 v2에 없으므로 옛 토큰 교환을 쓰려면 v1이 필요하다.

### A-4. 26.3 (2025-07-02)

- 정식 지원: **복구 코드**(recovery codes). 일반 OAuth 2.0 브로커. 비동기 로그.
- 미리보기: Passkey를 기본 로그인 폼에 통합, 패치 판 사이의 롤링 업데이트(`rolling-updates:v2`).
- 기본값 변경
  - 새 Realm의 browser 흐름에서 `Browser - Conditional OTP`가 **`Browser - Conditional 2FA`**로 바뀌고 OTP는 ALTERNATIVE, WebAuthn과 복구 코드는 DISABLED로 들어 있다. 기존 Realm은 그대로다.
  - "Sign out from other devices" 체크가 기본으로 꺼졌다. 켜면 오프라인 세션도 끊는다.
  - 2단계 자격 증명의 이름은 사용자 안에서 겹치지 않아야 한다.
  - Operator도 `jdbc-ping`을 쓴다. `kubernetes` 스택은 폐기 예고.
  - 임시 잠금된 사용자는 관리 API에서 `enabled=true`로 나온다. 잠금은 `attack-detection/brute-force/users/{id}`로 본다.
- 폐기 예고: SPI 옵션의 외줄표 표기(새 표기는 `--spi-<spi>--<provider>--<속성>`), 옛 client-initiated account linking(대신 `kc_action=idp_link`), Instagram 브로커(기본 꺼짐), Passkeys Conditional UI Authenticator, 비밀번호 정책 "Recovery Codes Warning Threshold".
- 제거: `cache-embedded-remote-store`(실험), 시스템 속성 `jboss.site.name`과 `jboss.node.name`(있으면 시작 실패).

### A-5. 26.4 (2025-09-30)

- 정식 지원: **Passkeys**, **DPoP**, FAPI 2.0 최종 규격, **Update Email**, 추가 데이터소스 옵션(`db-kind-<이름>` 등).
- 미리보기: 연합 클라이언트 인증(SPIFFE, Kubernetes 서비스 계정), 로그 MDC.
- 기본값과 동작 변경
  - `conf/cache-ispn.xml`에서 기본 캐시 정의가 빠졌다. 크기는 `--cache-embedded-…` 옵션으로 바꾼다. 파일에서 기본 캐시를 바꾸려면 `--cache-config-mutate=true`가 필요하다.
  - 인가 요청의 표준 파라미터는 4,000자, `login_hint`는 255자까지.
  - LDAP 연결 시간 제한 기본 5초. LDAP 검색이 실패해도 로컬 사용자는 돌려준다.
  - `serverinfo`의 시스템 정보는 master Realm 관리자에게만.
  - Welcome 화면에서 만든 관리자는 임시가 아닌 일반 관리자다.
  - `acr_values`를 외부 IdP로 자동 전달하지 않는다. SAML 암호화 알고리즘 기본값 갱신.
  - 확인 메일 다시 보내기는 30초에 한 번.
  - 루트의 `/.well-known/oauth-authorization-server/realms/{realm}`(RFC 8414)도 연다.
  - PostgreSQL 드라이버에 `targetServerType=primary`를 붙인다. MySQL과 MariaDB의 커넥션 수명 기본 7시간 50분.
- 새 기능: 새 조건 실행 `Conditional - credential`, HTTP 접근 로그, `http-management-scheme`, `http-management-health-enabled`, Operator의 ServiceMonitor와 `ingress.tlsSecret`, 조직 도메인이 선택 사항이 됨, FGAP의 `reset-password` 범위. 용어가 multi-site에서 multi-cluster로 바뀌었다.
- 패치: 26.4.1에서 Realm의 Remember Me를 끄면 그 옵션으로 만든 세션이 무효가 된다. 26.4.2에서 브로커가 client secret을 URL 인코딩해 보낸다. 26.4.3에서 `..`나 `//`가 든 경로는 400(`http-accept-non-normalized-paths`는 폐기 예고), `realm-admin`이 자기 Realm에서 관리 역할을 줄 수 있다. 26.4.6에서 LDAP referral은 LDAP 주소만 허용.

### A-6. 26.5 (2026-01-06)

- 정식 지원: 로그 MDC(`log-mdc`).
- 미리보기: **Workflows**, **JWT Authorization Grant**(RFC 7523), Kubernetes 서비스 계정 인증, OpenTelemetry Logs, `http-optimized-serializers`. 실험: OpenTelemetry Metrics.
- 깨지는 변경: 클라이언트 세션 시간이 SSO 세션 시간보다 길면 저장할 때 거절한다.
- 동작 변경
  - `session_state`와 `sid`가 UUID가 아니다. 24자 base64 계열 임의 문자열이다.
  - 권한 서비스를 켜도 Default Resource, Default Policy, Default Permission을 만들지 않는다.
  - 로그인 화면 문구(message key)에 HTML을 쓸 수 없다(`termsText`만 예외).
  - 만료 세션 삭제를 노드마다 Realm을 나눠 맡아 기본 3분마다 돈다. `USER_SESSION_DELETED` 이벤트가 생겼다(기본은 저장하지 않음).
  - 세션 캐시의 state transfer를 끈다(DB에 있으므로).
  - 외부 HTTP 요청의 커넥션 대기 시간 기본 5초. SQL Server는 `READ_COMMITTED_SNAPSHOT` 권장.
- 새 기능: 조직 초대 관리, 로그아웃 확인 화면 옵션, `feature-<이름>` 옵션, 스코프를 discovery에서 숨기기, Windows 서비스 설치, MCP 연동 안내 문서.
- 폐기 예고: FGAP v1, `tracing-service-name`, `tracing-resource-attributes`(대신 `telemetry-…`).
- 제거: PostgreSQL 13 지원.
- 패치: 26.5.2에서 `;`가 든 경로는 400, 가상 스레드는 CPU 4개 이상일 때만. 26.5.4에서 SAML bearer의 `SubjectConfirmationData` 검사.

### A-7. 26.6 (2026-04-08)

- 정식 지원: **JWT Authorization Grant**, **연합 클라이언트 인증**(OIDC IdP와 Kubernetes. SPIFFE는 미리보기로 남음), **Workflows**, **패치 판 무중단 업데이트**(`rolling-updates:v2` 기본 켜짐), Keycloak Test Framework, Java 25.
- 미리보기: Identity Brokering API v2, SAML 단계 올리기. 실험: CIMD(MCP용 클라이언트 등록).
- 깨지는 변경
  - JavaScript 정책도 `scripts` 기능을 켜야 배포된다.
  - 헬스를 켜면 초기화가 끝나기 전에 포트부터 연다. 로드밸런서는 `/health/ready`를 봐야 한다(`--server-async-bootstrap=false`로 되돌림).
  - JWT 인가와 연합 인증에 쓰는 IdP의 `issuer`는 하나뿐이어야 한다.
- 기본값과 동작 변경
  - 개발 모드(`start-dev`)는 컨테이너가 아니면 localhost에만 붙는다.
  - 브루트 포스에 "2차 인증 실패 잠금"(`maxSecondaryAuthFailures`)이 생겼고, 세는 대상이 비밀번호, OTP, 복구 코드로 좁아졌다.
  - 비밀번호 방식 grant의 `invalid_grant`가 401이 아니라 400.
  - `base` 테마는 고를 수 없다(상속 전용). Infinispan 16. 시계 오차 허용 10초.
  - 종료 지연 1초. `transaction-default-timeout`(5분), `transaction-setup-timeout`(30분), `db-connect-timeout`(10초), `db-tls-mode` 추가.
  - Kubernetes CA를 자동으로 신뢰한다(`truststore-kubernetes-enabled` 기본 true).
  - `OFFLINE_CLIENT_SESSION`에 `REALM_ID` 열이 생겨 이전에 시간이 걸린다(1천만 줄에 약 1,320초). 이 이전은 서비스를 멈춰야 한다.
- 새 기능: `KCRAW_` 환경 변수, 조직 그룹, FGAP의 `manage-membership-of-members`, 클라이언트 시크릿을 Vault에서 찾기, LDAP 비밀번호 정책 제어(강제 변경), 접근 로그 전용 파일, CloudNativePG 안내.
- 폐기 예고: 옛 토큰 교환 v1("정식이 될 일은 없다"고 적음), CRD `v2alpha1`(대신 `v2beta1`), UTF-8이 아닌 DB, Keycloak CR의 `tracing.serviceName`.
- 패치
  - 26.6.0에서 이전하며 사용자 정의 흐름에 `Organization` 하위 흐름이 끼어들 수 있었다. 26.6.1에서 고쳤다.
  - 26.6.1: 서버가 보내는 HTTP는 리다이렉트를 따라가지 않는다.
  - 26.6.2: **introspection은 부르는 클라이언트가 토큰의 `aud`에 있어야** `active: true`를 준다. **UserInfo는 lightweight access token을 거절**한다. 필수 작업 링크는 한 번만 쓸 수 있다.
  - 26.6.3: redirect URI의 와일드카드가 호스트 이름에는 먹지 않는다. `https://example.com*`은 `https://example.com/*`로 다룬다(그 전에는 `https://example.com.other.domain.com`까지 맞았다). CORS 출처가 틀리면 403.
  - 26.6.5(26.7.1에도 들어감): **매퍼로 토큰에 넣은 관리 역할로는 Admin API를 쓸 수 없다.** 실제로 역할을 받은 사용자만 된다.

### A-8. 26.7 (2026-07-09)

- 정식 지원: SAML 단계 올리기, Identity Brokering API v2(기본 꺼짐. v1은 폐기 예고이지만 기본 켜짐).
- 미리보기: **SCIM API**, **stateless**(외부 Infinispan 없는 다중 클러스터 v2), Operator의 클러스터 전체 설치. 실험: Client Admin API v2, SSF(보안 신호), AuthZEN, 토큰 교환 위임, ID-JAG, `parameterized-scopes`(옛 이름 dynamic-scopes).
- 깨지는 변경
  - X.509 클라이언트 인증에 CA Subject DN이 필요하다. 정규식 비교는 폐기 예고.
  - IdP의 alias는 만든 뒤 바꿀 수 없다. 조직 구성원 조회는 기본이 간단 표현.
- 기본값과 동작 변경
  - **메일 확인을 켠 가입 화면에 비밀번호 칸이 없다.** 메일을 확인한 뒤 비밀번호를 만든다. 필수 작업 순서도 OTP와 비밀번호 변경이 메일 확인 뒤로 갔다.
  - 새 client secret은 86자. AES 키 기본 256비트. 세션 쿠키 해시는 SHA-384.
  - 종료 대기(`shutdown-timeout`) 10초. PostgreSQL에서 세션, 이벤트 등은 비동기 커밋.
  - 보내는 쪽이 묶인 토큰(DPoP, mTLS)은 자기 토큰을 바꿀 때만 교환할 수 있다. DPoP는 implicit과 hybrid에서 못 쓴다.
  - FreeMarker 기본값 2.3.32. 비동기 사용자 정의 REST는 쓰지 말라고 안내.
- 새 기능: 조직 관리 역할(`manage-organizations`, `view-organizations`, `query-organizations`)과 FGAP의 조직 자원, 조직 그룹에 역할 주기, WebAuthn의 "Discoverable credential"(required, preferred, discouraged), 표시 이름으로 Realm 찾기, 리버스 프록시 안내(HAProxy, Traefik), Operator kustomize 설치.
- 폐기 예고: Twitter 브로커, `bearer-only`, SHA-1(27에서 제거 예정), WebAuthn의 `Require Discoverable Credential`.
- 제거: `view-system` 역할, 실험 기능 `token-exchange-external-internal:v2`, 세션 배치 쓰기 옵션.
- 패치: 26.7.2에서 옛 계정 연결 주소(`/broker/{provider}/link`)가 기본으로 꺼졌다. 26.7.3에서 redirect URI에 `state`, `code` 같은 파라미터가 있으면 거절하고, 권한 서비스에서 `kc.`로 시작하는 클레임은 예약된다.

### A-9. 26.8 (2026-10-01)

- 정식 지원: **SCIM API**(기본 켜짐, Realm마다 스위치), **Client Secret Rotation**(기본 켜짐), **다중 클러스터 v2와 `stateless`**(기본 꺼짐).
- 미리보기: **Client Admin API v2**(`client-admin-api:v2`)와 Operator의 `KeycloakOIDCClient`, `KeycloakSAMLClient`, OID4VCI(`oid4vc-vci`), **토큰 교환 위임**(`token-exchange-delegation`), `parameterized-scopes`. 실험: OID4VP, Vert.x HTTP 클라이언트, Helm 차트.
- 깨지는 변경(26.8.0)
  - `view-clients`만 가진 관리자에게 client secret을 보여 주지 않는다(`**********`).
  - 외부 IdP 매퍼로 관리 역할을 줄 수 없다(IdP마다 "Allow granting admin roles via mappers"를 켜야 한다).
  - 꺼진 클라이언트는 `aud`와 `resource_access`에 들어가지 않는다.
  - 로그아웃의 `initiating_idp` 파라미터를 무시한다. X.509 사용자 인증에도 CA Subject DN.
  - 권한 서비스가 요청 주소를 정규화한 뒤 견준다.
- 기본값과 동작 변경
  - **로그인 실패 기록을 DB에 저장**한다(`login-failures:v2`). 재시작해도 잠금이 유지된다.
  - **리프레시 토큰에 언제나 `exp`가 있다.** 오프라인 토큰도 그렇고, `refresh_expires_in`은 세션 유휴 시간까지 반영한다.
  - 대리 로그인으로 나온 토큰에 `act` 클레임이 붙고 끌 수 없다.
  - 큰 테이블의 인덱스를 시작 뒤에 멈추지 않는 방식으로 자동 생성한다.
  - `show-config`가 SPI 옵션 값을 모두 가린다. Quarkus 3.40.
  - IdP 하나를 여러 조직에 연결할 수 있고, 도메인이 어느 IdP로 갈지는 도메인 쪽에 적는다.
- 새 기능: `--cache-embedded-cluster-name`, `--cache-embedded-node-name`, 암호화된 PEM 키, Workflow의 `invite-user`.
- 폐기 예고
  - **`Full Scope Allowed`** 스위치. 켜진 클라이언트가 토큰을 받을 때마다 서버 로그에 경고가 남는다.
  - 다중 클러스터 v1(`multi-site`), 세션을 DB에 저장하지 않는 방식(volatile), `login-failures:v1`, 고정 세션용 쿠키 경로 정보.
  - 클라이언트 등록 주소 `default`, `install`, `saml2-entity-descriptor`. 서비스 계정의 리프레시 토큰 스위치. Kerberos 위임 매퍼. introspection의 `Accept: application/jwt`.
  - 별도 프로젝트 Keycloak Realm Operator는 지원 종료.

### A-10. 26.8의 패치 판(깨지는 변경이 많다)

- **26.8.1 (2026-10-13)**: SMTP에서 StartTLS를 켜면 반드시 TLS로 올라가야 보낸다. IdP의 토큰 주소 등을 바꾸면 client secret을 다시 넣어야 한다. OIDC 브로커의 로그아웃 토큰은 서명을 반드시 확인한다. CRL 파일은 `conf` 안에서만 읽는다. 쿼리의 `;`는 구분자가 아니다. 조건부 OTP의 "헤더로 건너뛰기"는 신뢰하는 프록시를 거쳤을 때만 먹는다.
- **26.8.2 (2026-11-05)**
  - **Admin REST API가 토큰의 `aud`와 `kc-admin-api` 스코프를 확인한다.** 새 내장 클라이언트 스코프 `kc-admin-api`가 생기고 `admin-cli`와 `security-admin-console`에는 자동으로 붙는다. **직접 만든 서비스 계정에는 이 스코프를 붙여야 하고, 없으면 401**이다. 끄는 옵션은 `--spi-admin--audience-check-enabled=false`(권하지 않음).
  - **프로토콜 매퍼를 만들고 고치려면 `manage-realm`이 필요하다.** Realm 설정의 "Allowed protocol mapper types for client administrators"에 적은 종류만 클라이언트 관리자에게 열린다(기본은 빈 목록). 동적 등록(DCR)에도 같은 목록이 걸린다.
  - 표준 토큰 교환으로 나온 토큰은 `subject_token`보다 오래 살 수 없다.
  - DCR로 기본 역할과 full scope를 바꿀 수 없다. 이 이전 때문에 **26.8.x 안에서도 26.8.2로는 롤링 업데이트를 지원하지 않는다.**
  - 조직 도메인으로 자동 가입하려면 확인된 메일이 필요하다. IdP 자동 연결도 믿을 수 있는 메일이어야 한다.
  - SAML 브로커: bearer 확인 필수, ProxyRestriction 거절. SAML 1.1 해석 기본 꺼짐.
- **26.8.3 (2026-12-15)**: PAR 요청 크기 제한. 비밀번호 재설정 메일은 사용자마다 30초에 한 번. `Link only` IdP로는 토큰을 받을 수 없다. CIBA는 public 클라이언트에서 못 쓴다. SCIM 목록에 사용자별 보기 권한 적용. 요청한 인증 단계(essential `acr`)에 못 미치면 로그인을 거절. Realm 기본 스코프를 바꾸려면 `manage-realm`. 조직의 Redirect URL 폐기 예고. 매퍼가 외부 IdP 토큰(`FEDERATED_ACCESS_TOKEN`)을 클레임으로 꺼내지 못한다.
- **26.8.4 (2026-12-21)**: redirect URI 정책의 loopback 예외는 IP 주소에만. `auth-flow-enforcer` 정책이 SSO에도 인증 단계를 요구. 클라이언트별 위임 관리자의 스코프 관리 복구. Hibernate 2차 캐시 끔. SCIM PATCH의 remove가 실제로 지운다(Entra ID가 쓰는 꼴).

### A-11. 다음 메이저: Keycloak 27 예고 ([공식 블로그 2026-12-14](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes))

- **2027년 3월 출시 예정.** 26.8은 2027-09-30까지 지원한다고 못 박았다. 몇 해 만의 메이저이고 "정리하는 판"이라고 부른다.
- 없어지는 것
  - 기능: FGAP v1, 토큰 교환 v1, 다중 클러스터 v1(`multi-site`), `clusterless`, 로그인 실패를 메모리에 두는 방식(`login-failures:v1`), Identity Brokering API v1, Twitter와 Instagram 브로커, 옛 계정 연결 주소.
  - **`Full scope allowed` 스위치.** 클라이언트마다 어떤 역할을 토큰에 담을지 직접 정해야 한다.
  - OIDC 호환 스위치들, introspection의 JWT 응답, 자체 등록 주소. 동적 등록(DCR)은 표준 메타데이터만 받는다.
  - Admin REST API와 Realm JSON의 폐기 예고된 표현과 필드. 내보낸 파일을 그대로 쓰던 자동화가 영향을 받는다.
  - **`start --optimized` 플래그**와 `persistence.xml` 지원.
  - 사용자 프로필의 **"Unmanaged Attributes" 설정**. 속성은 모두 프로필에 정의해야 한다.
- 올라가는 것: 서버는 최소 OpenJDK 21(17 지원 종료), 클라이언트 라이브러리는 최소 Java 11(8 지원 종료). Quarkus 4, Jackson 3, Hibernate ORM 8, Vert.x 5. 확장은 대부분 조금씩 고쳐야 한다.
- **PatternFly 5에서 6으로 올라가면서 직접 만든 로그인 테마가 깨진다**고 적었다.
- 토큰 교환 v1의 "남을 대신한 토큰"(`requested_subject`)은 바로 대신할 기능이 없다. 사용자 동의를 받는 CIBA나 직접 만든 토큰 서비스를 권한다.
- 예고 글은 "대부분 26.8에서 이미 폐기 예고됐으니 지금부터 옮기라"고 말한다. 새로 쓰는 장에서는 위 목록을 새 기능처럼 소개하지 않는다.

### A-12. 최근의 큰 보안 사건: Java4Shell (CVE-2026-114938, [공식 블로그 2026-11-18](https://www.keycloak.org/2026/11/java4shell-vulnerability-cve-2026-114938))

- Keycloak이 아니라 **OpenJDK의 빠른 Base64 해독 코드**의 결함이다. 로그인하기 전의 요청만으로 닿는다.
- 조건 셋이 모두 맞을 때 위험하다: 고치지 않은 OpenJDK(17.0.6 이후의 17, 21, 25), `avx512vbmi`가 있는 x86-64 CPU, Base64 내장 최적화가 켜짐. 고친 판은 17.0.21.1, 21.0.13.1, 25.0.5.1.
- 이미지 태그 `26.8.2-1`과 `26.8.2-2`가 취약하고 `26.8.2-3`부터 고쳤다. **같은 Keycloak 판이라도 이미지가 다시 나온다**는 좋은 예다. 이미지 태그를 판 번호로만 고정해 두면 이런 갱신을 놓친다.
- 임시로 막기: `JAVA_OPTS_APPEND=-XX:-UseBASE64Intrinsics`. 확인하기: `docker exec <컨테이너> java -version`.


## B. 기능(feature)과 상태

출처: 떠 있는 서버의 `GET /admin/serverinfo`의 `features`(80개, 실행 확인), [SRC `common/src/main/java/org/keycloak/common/Profile.java`](https://github.com/keycloak/keycloak/blob/26.8.4/common/src/main/java/org/keycloak/common/Profile.java), 상태의 뜻은 [docs/features.md](https://github.com/keycloak/keycloak/blob/26.8.4/docs/features.md).

- 상태는 다섯 가지다. 정식(기본 켜짐), 정식(기본 꺼짐), 미리보기(preview), 실험(experimental), 폐기 예고(deprecated).
- 저장소 문서는 미리보기를 "운영에 쓸 수는 있지만 매끄러운 업그레이드는 보장하지 않는다"로, 실험을 "평가용, 하위 호환 약속 없음"으로 정의한다. 반면 [기능 가이드](https://www.keycloak.org/server/features)는 미리보기를 "운영에는 권하지 않는다"고 쓴다. [RELEASES.md](https://github.com/keycloak/keycloak/blob/26.8.4/RELEASES.md)도 "아직 운영에 쓸 준비가 되지 않았다"고 쓴다. **불일치**이므로 본문에서는 "운영에 권하지 않는다"로 쓰는 편이 안전하다.
- 켜고 끄기(build 옵션): `--features=이름,이름`, `--features=preview`(미리보기 전부), `--features-disabled=…`, 하나씩은 `--feature-<이름>=enabled|disabled|v2`(26.5부터, 앞의 둘보다 우선). `preview`는 "정식(기본 꺼짐)"인 `stateless` 같은 기능을 켜지 않는다.

### B-1. 기본으로 켜져 있는 것 가운데 이 스터디에 필요한 것

| 기능(옵션 이름) | 비고 |
|---|---|
| `organization` | 26.0부터 정식. Realm마다 `organizationsEnabled`로 켠다(새 Realm 기본 false) |
| `token-exchange-standard:v2` | 26.2부터 정식. 클라이언트마다 스위치를 켠다 |
| `admin-fine-grained-authz:v2` | 26.2부터 정식. Realm마다 `adminPermissionsEnabled`(새 Realm 기본 false) |
| `passkeys` | 26.4부터 정식. **기능은 켜져 있지만 Realm의 "Enable Passkeys"는 꺼져 있다**(F절) |
| `recovery-codes` | 26.3부터 정식. browser 흐름 안에서는 DISABLED |
| `dpop` | 26.4부터 정식 |
| `persistent-user-sessions` | 26.0부터 기본 켜짐. 끄는 것(volatile)은 26.8에서 폐기 예고 |
| `login-failures:v2` | 26.8부터. 로그인 실패를 DB에 저장 |
| `client-secret-rotation` | 26.8부터 정식. 클라이언트 정책으로 쓴다 |
| `rolling-updates:v2` | 26.6부터 정식. 같은 `major.minor` 안에서 패치 판을 멈추지 않고 올린다 |
| `workflows` | 26.6부터 정식 |
| `scim-api` | 26.8부터 정식. Realm마다 `scimApiEnabled`(새 Realm 기본 false) |
| `client-auth-federated` | 26.6부터 정식. 다른 발급자의 JWT로 클라이언트 인증 |
| `kubernetes-service-accounts` | 26.6부터 정식 |
| `jwt-authorization-grant` | 26.6부터 정식(RFC 7523). 외부 토큰을 들이는 권장 방법 |
| `step-up-authentication`, `step-up-authentication-saml` | SAML 쪽은 26.7부터 정식 |
| `update-email` | 26.4부터 정식. 필수 작업 `UPDATE_EMAIL`을 켜야 동작(기본 꺼짐) |
| `opentelemetry` | 26.1부터 정식(추적). 옵션 `tracing-enabled`로 켠다 |
| `log-mdc`, `user-event-metrics` | 26.5, 26.2부터 정식. 각각 옵션을 켜야 나온다 |
| `identity-brokering-api:v1` | 켜져 있지만 폐기 예고. 대신 v2(기본 꺼짐) |
| `twitter-broker` | 켜져 있지만 폐기 예고 |
| 그 밖 | `authorization`, `client-policies`, `ciba`, `par`, `device-flow`, `impersonation`, `kerberos`, `web-authn`, `account:v3`, `admin:v2`, `login:v2`, `hostname:v2`, `http-client:v1` |

### B-2. 기본으로 꺼져 있는 것

| 상태 | 기능 |
|---|---|
| 정식, 기본 꺼짐 | `stateless`, `identity-brokering-api:v2`, `docker`, `fips` |
| 미리보기 | `client-admin-api:v2`, `token-exchange-delegation`, `parameterized-scopes`, `spiffe`, `oid4vc-vci`, `scripts`, `opentelemetry-logs`, `http-optimized-serializers`, `token-exchange:v1`(미리보기이면서 폐기 예고) |
| 실험 | `clusterless`(앞으로 제거), `cimd`, `resource-indicators`, `identity-assertion-jwt`, `client-auth-abca`, `ssf`, `authzen`, `client-types`, `transient-users`, `quick-theme`, `declarative-ui`, `openapi`, `opentelemetry-metrics`, `ldap-metrics`, `http-client:v2`, `db-tidb`, `ipa-tuura-federation`, `oid4vc-mdoc`, `oid4vc-vp`, `oid4vc-vci-preauth-code`, `oid4vc-vci-rest-credential-offer` |
| 폐기 예고 | `admin-fine-grained-authz:v1`, `multi-site`, `login:v1`, `login-failures:v1`, `rolling-updates:v1`, `logout-all-sessions:v1`, `passkeys-conditional-ui-authenticator`, `instagram-broker` |

- `token-exchange-external-internal:v2`라는 이름은 26.7에서 없어졌다. 목록에 없다(실행 확인).
- 26.0 무렵 이름이던 `dynamic-scopes`는 26.7에서 `parameterized-scopes`로 바뀌었다.

### B-3. MCP(AI 도구 연동)

- 따로 "MCP 기능"이 있는 것은 아니다. Keycloak을 MCP 서버의 인가 서버로 쓰는 [안내 문서](https://www.keycloak.org/securing-apps/mcp-authz-server)가 있다. 문서는 MCP 2025-03-26은 "Supported", 2025-06-18과 2025-11-25와 2026-07-28은 "Experimental"로 적는다.
- 이유는 두 규격이 실험 상태이기 때문이다. `resource-indicators`(RFC 8707의 `resource` 파라미터)와 `cimd`(Client ID Metadata Document). 꺼져 있으면 `resource` 파라미터를 알아보지 못하므로 audience 매퍼를 단 클라이언트 스코프로 대신한다.

### B-4. Organizations의 지금 모습 ([문서](https://www.keycloak.org/docs/latest/server_admin/index.html#_managing_organizations), 요청은 실행 확인)

- 한 Realm 안에서 고객사를 나누는 기능이다. 사용자와 클라이언트는 Realm의 것을 함께 쓰고, 조직은 구성원, 메일 도메인, 연결된 IdP, 조직 안의 그룹(26.6)과 역할(26.7)을 갖는다. Realm마다 `organizationsEnabled`를 켠다(기본 false).
- 조직이 하나라도 있으면 로그인이 **메일이나 이름부터 묻는 두 단계**(identity-first)로 바뀐다. 메일의 도메인으로 조직과 IdP를 찾는다.
- 도메인은 조직에 없어도 되고(26.4), 여러 개도 된다. `*.example.com` 꼴은 하위 도메인까지 맞는다. 도메인마다 어느 IdP로 보낼지, 바로 넘길지(`autoRedirect`, 기본 false)를 적는다(26.8). IdP 하나를 여러 조직에 이을 수 있다(26.8).
- 토큰에 담기: 앱이 선택 스코프 `organization`을 요청한다. 민지가 `haetsal`과 `gureum` 두 조직에 속할 때 받은 값이다.

| 요청한 scope | 액세스 토큰의 `organization` |
|---|---|
| `openid` | 없음 |
| `openid organization` | 조직이 하나면 그 조직. 둘 이상이면 브라우저 로그인에서 고르게 한다. 화면이 없는 비밀번호 grant에서는 **클레임이 빠졌다** |
| `openid organization:*` | `["gureum","haetsal"]` |
| `openid organization:haetsal` | `["haetsal"]` |
| `openid organization:none`(없는 조직) | `400 invalid_scope` |

- 기본은 별칭(alias)의 배열이다. 매퍼의 "Add organization id"나 "Add organization attributes"를 켜면 모양이 객체로 바뀐다: `{"haetsal":{"id":"ab2ccba0-…"}}`. API 서버의 코드가 두 모양 가운데 하나만 다룬다면 설정을 바꿀 때 깨진다.


## C. 설정

출처: [server/configuration](https://www.keycloak.org/server/configuration), [server/hostname](https://www.keycloak.org/server/hostname), [server/reverseproxy](https://www.keycloak.org/server/reverseproxy), [server/enabletls](https://www.keycloak.org/server/enabletls), [server/containers](https://www.keycloak.org/server/containers), [server/bootstrap-admin-recovery](https://www.keycloak.org/server/bootstrap-admin-recovery), [server/configuration-production](https://www.keycloak.org/server/configuration-production). 기본값은 26.8.4의 `kc.sh start --help-all`(실행 확인).

### C-1. 읽히는 순서

1. 명령줄 `--db-url=…`
2. 환경 변수 `KC_DB_URL=…` (값에 `$`가 있으면 `KCRAW_DB_PASSWORD`처럼 `KCRAW_`를 쓴다. 26.6부터. 같은 키에 둘 다 있으면 시작 실패)
3. `conf/keycloak.conf`의 `db-url=…` (다른 파일은 `-cf`나 `--config-file`. `${ENV_VAR:기본값}` 자리표시자 가능)
4. Java KeyStore 파일의 `kc.db-url` (`--config-keystore`, 비밀번호 같은 값에)

- 먼저 나온 것이 이긴다. 이름 규칙: `db-url-host` → `--db-url-host`, `KC_DB_URL_HOST`, `db-url-host=`.
- SPI 옵션은 이중 줄표 표기가 표준이다: `--spi-<spi>--<provider>--<속성>=값`, 환경 변수는 `KC_SPI_<SPI>__<PROVIDER>__<속성>`. 외줄표 표기는 26.3부터 폐기 예고.
- `conf/quarkus.properties`는 지원하지 않는 방법이라고 적혀 있다.
- 지금 값 보기: `kc.sh show-config`(전체는 `show-config all`). 어디서 온 값인지 `(ENV)`, `(classpath application.properties)`처럼 함께 나온다. 비밀번호와 SPI 옵션은 `*******`로 가린다(실행 확인).
- 배포판의 기본 `conf/keycloak.conf`에는 아직 없어진 옵션인 `#proxy=reencrypt`가 주석으로 남아 있다(실행 확인). 그대로 풀어 쓰면 안 된다.

### C-2. build 때 정해지는 옵션과 실행 때 정해지는 옵션

`kc.sh build --help-all`에 나오는 것이 build 옵션 전부다(실행 확인).

| 갈래 | build 옵션 |
|---|---|
| DB | `db`, `db-driver`, `transaction-xa-enabled`, 추가 데이터소스의 `db-kind-<이름>`, `db-driver-<이름>`, `db-health-exclude-<이름>`, `transaction-xa-enabled-<이름>` |
| 기능 | `features`, `features-disabled`, `feature-<이름>` |
| HTTP | `http-relative-path`, `https-client-auth`, `http-management-relative-path`, `http-management-health-enabled`, `https-management-client-auth`, `legacy-observability-interface` |
| 관측 | `health-enabled`, `metrics-enabled`, `log-mdc-enabled`, `telemetry-logs-enabled`, `telemetry-metrics-enabled`, `tracing-enabled`, `tracing-jdbc-enabled`, `tracing-sampler-type`, `event-metrics-user-enabled` |
| 그 밖 | `vault`, `fips-mode`, `openapi-enabled`, `openapi-ui-enabled` |

- 표에 더해 SPI 옵션 가운데 `--spi-<spi>--provider`, `--spi-<spi>--provider-default`, `--spi-<spi>--<provider>--enabled`도 build 때 정해진다([configuration-provider](https://www.keycloak.org/server/configuration-provider)).
- 나머지는 전부 실행 옵션이다. 예: `hostname`, `db-url`, `db-username`, `db-password`, `db-pool-*`, `proxy-headers`, `http-enabled`, `https-certificate-*`, `cache`, `cache-stack`, `log-*`.
- 옛 글에 build 옵션이라고 적힌 `cache`와 `cache-stack`은 26.8.4의 build 목록에 없다(실행 확인).
- `--optimized` 없이 `start`하면 매번 build가 필요한지 보고 필요하면 스스로 build한다. `--optimized`는 그 검사를 건너뛴다. 이때 build 때와 다른 build 옵션을 주면 오류다.
- build 옵션은 평문으로 이미지에 남으므로 비밀 값을 넣지 않는다.

### C-3. 옵션 없이 `start`를 실행하면 (26.8.4 컨테이너, 실행 확인)

`docker run quay.io/keycloak/keycloak:26.8.4 start` → 종료 코드 2

```
Changes detected in configuration. Updating the server image.
WARNING: Usage of the default value for the db option in the production profile is deprecated. Please explicitly set the db instead.
WARNING: With HTTPS not enabled, `proxy-headers` unset, and `hostname-strict=false`, the server is running in an insecure context. …
Key material not provided to setup HTTPS. Please configure your keys/certificates, or if HTTPS access is not needed see the `http-enabled` option. If you meant to start the server in development mode, see the `start-dev` command.
```

`start --http-enabled=true`만 주면 build를 마친 뒤 멈춘다. 종료 코드 1

```
ERROR: Failed to start server in (production) mode
ERROR: Failed to start quarkus
ERROR: hostname is not configured; either configure hostname, or set hostname-strict to false
```

받은 이미지에 바로 `start --optimized`를 주면 종료 코드 2

```
The '--optimized' flag was used for first ever server start. Please don't use this flag for the first startup or use 'kc.sh build' to build the server first.
```

- 순서가 중요하다. 옵션이 하나도 없으면 **hostname이 아니라 인증서 오류가 먼저** 나온다.
- 개발 모드의 기본값: HTTP 켜짐, `hostname-strict=false`, `cache=local`, 테마 캐시 꺼짐. 컨테이너가 아닌 곳에서 `start-dev`는 localhost에만 붙는다(26.6부터. 맥에서 직접 띄운 서버로 실행 확인: 본 포트는 `127.0.0.1`, 관리 포트는 `0.0.0.0`).

### C-4. hostname 옵션(v2)

| 옵션 | 기본값 | 뜻 |
|---|---|---|
| `hostname` | 없음(운영 모드에서 필수) | 호스트 이름만 또는 전체 URL. 호스트만 적으면 scheme, port, 경로는 요청에서 가져온다 |
| `hostname-admin` | 없음 | 관리 콘솔을 다른 주소로 열 때. 전체 URL. `hostname`도 전체 URL이어야 한다 |
| `hostname-backchannel-dynamic` | false | 서버끼리 부르는 주소(token, jwks 등)를 요청에 따라 정한다. `hostname`이 전체 URL이어야 한다 |
| `hostname-strict` | true(개발 모드는 false) | 요청 헤더로 호스트를 정하지 않는다. `hostname`을 적으면 무시된다 |
| `hostname-debug` | false | `/realms/<realm>/hostname-debug` 화면 |

- 예: `--hostname https://auth.saessak.example` / `--hostname https://auth.saessak.example --hostname-admin https://auth-admin.saessak.example` / `--hostname https://auth.saessak.example --hostname-backchannel-dynamic true`
- `hostname`을 `my.keycloak.org`처럼 이름만 적으면 포트까지 정해지지 않아 `https://my.keycloak.org:8443`처럼 나갈 수 있다. 프록시 뒤라면 전체 URL을 적으라고 문서가 권한다.
- `hostname-admin`은 관리 콘솔의 주소를 바꿀 뿐 **Admin REST API를 막아 주지 않는다.** 막는 일은 프록시가 한다.
- 없어진 v1 옵션: `hostname-url`, `hostname-path`, `hostname-port`, `hostname-admin-url`, `hostname-strict-backchannel`, `proxy`.

### C-5. 프록시

- `proxy-headers`: `forwarded`(RFC 7239) 또는 `xforwarded`(`X-Forwarded-For/Proto/Host/Port/Prefix`). 기본값 없음. TLS를 앞단이 풀어 주는데(edge, re-encrypt) 이 값을 안 적으면 출처 검사에서 403이 난다.
- `http-enabled`: 기본 false. 앞단이 TLS를 끝내고 HTTP로 넘길 때만 true.
- `proxy-trusted-addresses`: 믿을 프록시의 IP나 CIDR. 안 적으면 모두 믿는다. 호스트 이름을 적는 것은 폐기 예고.
- `proxy-protocol-enabled`: TLS를 그대로 통과시킬 때 원래 IP를 얻는 방법. `proxy-headers`와 함께 쓸 수 없다.
- 밖에 열 경로(문서의 표): `/realms/`, `/resources/`, `/.well-known/`은 연다. `/admin/`과 `/realms/master/`는 안에서만. `/`, `/metrics`, `/health`는 열지 않는다.
- `..`, `//`, `;`가 들어간 경로는 400이다(26.4.3, 26.5.2부터).

### C-6. 포트와 TLS

- 기본 포트: HTTP 8080, HTTPS 8443, 관리 9000(헬스와 지표). 관리 포트는 헬스나 지표를 켰을 때만 열린다.
- 관리 포트는 본 포트의 TLS 설정을 물려받는다. 본 포트가 HTTPS면 9000도 HTTPS다. HTTP로 두려면 `http-management-scheme=http`(26.4부터). 헬스만 본 포트로 옮기려면 `http-management-health-enabled=false`.
- 인증서: `https-certificate-file`, `https-certificate-key-file`(PEM), 암호 걸린 키는 `https-certificate-key-file-password`(26.8부터). 키스토어는 `https-key-store-file`(기본 `conf/server.keystore`, 기본 비밀번호 `password`). 한 시간마다 다시 읽는다. TLS 1.3과 1.2만 기본.
- 외부로 나갈 때 믿을 CA: `truststore-paths` 또는 `conf/truststores`. `tls-hostname-verifier`는 `DEFAULT`.
- 과부하 보호: `http-max-queued-requests`(기본 제한 없음, 넘치면 503).

### C-7. 첫 관리자와 복구

- `KC_BOOTSTRAP_ADMIN_USERNAME`, `KC_BOOTSTRAP_ADMIN_PASSWORD`(옛 이름 `KEYCLOAK_ADMIN`은 26.0에서 폐기 예고). master Realm이 아직 없을 때 한 번만 쓰인다. 이름을 생략하면 `temp-admin`.
- 이렇게 만든 관리자는 **임시 계정**이다. 콘솔 위에 경고 띠가 뜬다. 자기 계정을 만들고 지운다. (localhost의 Welcome 화면에서 만든 관리자는 26.4부터 임시가 아니다.)
- 관리자를 모두 잃었을 때: 모든 노드를 끄고 `kc.sh bootstrap-admin user`(대화형, 또는 `--username tmpadm --password:env PASS_VAR`)나 `kc.sh bootstrap-admin service --client-id tmpclient --client-secret:env=SECRET_VAR`. DB 옵션은 서버와 똑같이 준다.

### C-8. 이미지 만들기 (공식 예, 판 번호만 채움)

```dockerfile
FROM quay.io/keycloak/keycloak:26.8.4 AS builder
ENV KC_HEALTH_ENABLED=true
ENV KC_METRICS_ENABLED=true
ENV KC_DB=postgres
WORKDIR /opt/keycloak
# 시연용 인증서. 운영에서는 진짜 인증서를 쓴다
RUN keytool -genkeypair -storepass password -storetype PKCS12 -keyalg RSA -keysize 2048 -dname "CN=server" -alias server -ext "SAN:c=DNS:localhost,IP:127.0.0.1" -keystore conf/server.keystore
RUN /opt/keycloak/bin/kc.sh build

FROM quay.io/keycloak/keycloak:26.8.4
COPY --from=builder /opt/keycloak/ /opt/keycloak/
ENV KC_DB=postgres
ENV KC_DB_URL=<DBURL>
ENV KC_DB_USERNAME=<DBUSERNAME>
ENV KC_DB_PASSWORD=<DBPASSWORD>
ENV KC_HOSTNAME=localhost
ENTRYPOINT ["/opt/keycloak/bin/kc.sh"]
```

- 확장 JAR는 build 앞에서 `ADD --chown=keycloak:keycloak --chmod=644 <URL> /opt/keycloak/providers/이름.jar`.
- 이미지에는 `curl`, `dnf`, `microdnf`, `rpm`이 없다. 헬스 체크를 이미지 안 `curl`로 하는 예는 돌지 않는다.
- 힙: 컨테이너 이미지에서는 메모리 한도의 70%(`-XX:MaxRAMPercentage=70`, 시작 50%), 컨테이너가 아니면 `-Xms64m -Xmx512m`이다(`bin/kc.sh`, 실행 확인. 이미지가 `KC_RUN_IN_CONTAINER=true`를 갖고 있어서 갈린다). 바꾸려면 `JAVA_OPTS_KC_HEAP`. 컨테이너에는 메모리 한도를 반드시 준다.
- 이미지에서 헬스를 확인하려면 bash의 `/dev/tcp`를 쓴다. 문서가 준 명령: `{ printf 'HEAD /health/ready HTTP/1.0\r\n\r\n' >&0; grep 'HTTP/1.0 200'; } 0<>/dev/tcp/localhost/9000` ([health 가이드](https://www.keycloak.org/observability/health))


## D. 데이터베이스와 캐시

### D-1. 지원하는 데이터베이스 ([server/db](https://www.keycloak.org/server/db), 2026-12-22 화면 확인)

| DB | `--db` 값 | 시험한 판 | 지원하는 판 |
|---|---|---|---|
| PostgreSQL | `postgres` | 18 | 18, 17, 16, 15, 14 |
| EnterpriseDB Advanced | `postgres` | 18 | 18, 17 |
| Amazon Aurora PostgreSQL | `postgres` | 17.5 | 17, 16, 15 |
| MySQL | `mysql` | 8.4 | 8.4 LTS, 8.0 LTS |
| MariaDB | `mariadb` | 11.8 | 11.8, 11.4, 10.11, 10.6 (LTS) |
| SQL Server | `mssql` | 2022 | 2022, 2019 (Azure SQL Database, Managed Instance 포함) |
| Oracle | `oracle` | 23.5 | 23.x(23.5+), 19c(19.3+). 드라이버를 직접 넣는다(`ojdbc17`, `orai18n`) |

- PostgreSQL 13은 26.5에서 빠졌다. TiDB는 실험 기능이다.
- `--db`의 가능한 값: `dev-file`, `dev-mem`, `mariadb`, `mssql`, `mysql`, `oracle`, `postgres`, `tidb`. 기본값은 아직 `dev-file`(H2)이지만 운영 모드에서 기본값에 기대는 것은 폐기 예고다(`start --help-all`, 실행 확인).
- Galera Cluster는 지원하지 않는다고 못 박았다.

### D-2. 커넥션 풀과 시간 제한 (`start --help-all`, 실행 확인)

| 옵션 | 기본값 |
|---|---|
| `db-pool-max-size` | **100** (노드 하나당) |
| `db-pool-initial-size`, `db-pool-min-size` | 정해진 값 없음. 문서는 셋(initial, min, max)을 같게 두라고 권한다 |
| `db-pool-max-lifetime` | 없음. MySQL과 MariaDB만 7시간 50분 |
| `db-connect-timeout` | 10초 |
| `transaction-default-timeout` | 5분 |
| `transaction-setup-timeout`(스키마 이전, import, export) | 30분 |
| `db-log-slow-queries-threshold` | 10000 (밀리초). 로거 `org.hibernate.SQL_SLOW`, INFO |
| `db-tls-mode` | `disabled` (`verify-server`로 켠다) |

### D-3. 캐시 목록 ([server/caching](https://www.keycloak.org/server/caching), 기본값은 [SRC `CacheConfigurator.java`](https://github.com/keycloak/keycloak/blob/26.8.4/model/infinispan/src/main/java/org/keycloak/spi/infinispan/impl/embedded/CacheConfigurator.java))

| 캐시 | 종류 | 기본 owner | 기본 최대 개수 | 담는 것 |
|---|---|---|---|---|
| `realms` | 로컬 | - | 10,000 | Realm, 클라이언트, 역할, 그룹 |
| `users` | 로컬 | - | 10,000 | 사용자와 역할, 그룹 소속 |
| `authorization` | 로컬 | - | 10,000 | 권한 서비스의 자원, 정책 |
| `keys` | 로컬 | - | 1,000 (1시간 쓰지 않으면 버림) | 외부 공개키 |
| `crl` | 로컬 | - | 1,000 | X.509 폐기 목록 |
| `work` | 복제 | 모든 노드 | 제한 없음 | 다른 노드의 캐시를 비우라는 알림 |
| `sessions`, `clientSessions` | 분산 | **1** | 10,000 | DB에 있는 온라인 세션의 사본 |
| `offlineSessions`, `offlineClientSessions` | 분산 | **1** | 10,000 | DB에 있는 오프라인 세션의 사본 |
| `authenticationSessions` | 분산 | **2** | 제한 없음(바꿀 수 없음) | 로그인 도중의 상태. 메모리에만 있다 |
| `actionTokens` | 분산 | **2** | 제한 없음(바꿀 수 없음) | 한 번 쓰는 토큰의 사용 기록. 메모리에만 있다 |
| `loginFailures` | 분산 | 2 | 제한 없음 | 26.8부터는 `login-failures:v1`을 켰을 때만 쓴다 |

- 그 밖에 내부용 `realmRevisions`, `userRevisions`, `authorizationRevisions`가 있다.
- owner 2의 근거: 메모리에만 있는 캐시는 owner가 2보다 작으면 강제로 2로 올린다(`ensureMinimumOwners`). 지정하지 않으면 Infinispan 기본값 2다.
- 크기는 `--cache-embedded-<이름>-max-count`로 바꾼다. `conf/cache-ispn.xml`에는 이제 캐시 정의가 하나도 없다(컨테이너에서 파일을 열어 실행 확인. `<cache-container name="keycloak"><transport lock-timeout="60000"/></cache-container>`만 있다). XML로 기본 캐시를 바꾸는 것은 지원하지 않는 방법이다.
- 세션 캐시를 아예 끌 수도 있다. `--spi-user-sessions--infinispan--use-caches=false`(26.8).
- 개발 모드(`start-dev`)는 `cache=local`이라 클러스터를 만들지 않는다. 서버가 보고한 Infinispan 판은 16.0.15(실행 확인).
- `stateless`를 켜면 로그인 도중의 세션, 액션 토큰, 로그인 실패까지 DB에 저장하고 사용자 캐시를 쓰지 않는다. DB에는 이를 위한 `AUTH_SESSION`, `ROOT_AUTH_SESSION`, `SINGLE_USE_OBJECT`, `OUTBOX_ENTRY`, `CLUSTER_EVENT` 테이블이 이미 만들어져 있다(실행 확인).

### D-4. 세션이 저장되는 테이블 (DB 조회, 실행 확인)

- 사용자 세션은 `OFFLINE_USER_SESSION`, 클라이언트 세션은 `OFFLINE_CLIENT_SESSION`에 들어간다. **이름은 offline이지만 온라인 세션도 여기 있다.** `OFFLINE_FLAG`가 `0`이면 온라인, `1`이면 오프라인이다.

```
 user_session_id          | offline_flag | created             | remember_me | data
 1B03JK8lHTx-mY7cz0NPAFVB | 0            | 2026-12-22 00:35:50 | f           | {"ipAddress":"172.21.0.1","authMethod":"openid-connect",…,"state":"LOGGED_IN"}
 fNazVdxplIrXX-d4GF8YvsUN | 1            | 2026-12-22 00:35:52 | f           | {"ipAddress":"172.21.0.1",…}
```

- 위 값은 서버를 컨테이너로 띄웠을 때 얻었다. `ipAddress`의 `172.21.0.1`은 Docker 네트워크의 주소다. 서버를 맥에서 직접 띄우면 `127.0.0.1`이 찍힌다.
- 처음부터 `scope=openid offline_access`로 로그인하면 `offline_flag=1`인 줄만 남고 온라인 줄은 없다(26.1부터의 동작, 실행 확인).
- 로그인 실패는 `LOGIN_FAILURE`(realm_id, user_id, num_failures, num_temporary_lockouts, num_secondary_auth_failures, failed_login_not_before, last_ip_failure), 폐기한 토큰은 `REVOKED_TOKEN`(id, expire), 이벤트는 `EVENT_ENTITY`와 `ADMIN_EVENT_ENTITY`, 노드 찾기는 `JGROUPS_PING`.
- 26.8.4가 Postgres에 만든 테이블은 101개(스키마 이력 테이블 둘 포함).
- 만료된 세션은 서버가 기본 180초마다 스스로 지운다(`sessionExpirationPeriod: 180`, serverinfo). 로그인 실패는 600초마다. **SQL로 직접 지우지 않는다.** 지금 로그인한 사람들의 세션이 같은 테이블에 있다.
- `CREATED_ON`과 `LAST_SESSION_REFRESH`는 **초** 단위의 정수다(실행 확인). 밀리초로 셈하면 살아 있는 세션까지 모두 만료된 것으로 보인다.

### D-5. 노드끼리 찾기와 통신 ([server/caching](https://www.keycloak.org/server/caching))

- 기본 전송 스택은 **`jdbc-ping`**이다(26.1부터). TCP로 통신하고, 노드 목록은 Keycloak이 쓰는 DB의 `JGROUPS_PING` 테이블로 나눈다. 멀티캐스트가 필요 없다.
- `kubernetes`, `jdbc-ping-udp`, `tcp`, `udp`, `ec2`, `azure`, `google`은 모두 폐기 예고(`--cache-stack` 도움말, 실행 확인).
- **TLS가 기본으로 켜져 있다**(`cache-embedded-mtls-enabled` 기본 true, 26.2부터). RSA 3072비트 자체 서명 인증서를 만들어 DB에 두고 TLS 1.3을 쓴다. 인증서 유효 60일, 30일마다 교체.
- 열어야 하는 포트: **7800/TCP**(데이터), **57800/TCP**(장애 감지 `FD_SOCK2`, 7800+50000).
- 같은 DB를 보면서 클러스터 이름이 다른 노드가 있으면(그리고 `stateless`가 꺼져 있으면) 헬스가 DOWN이 된다(26.8). 기본 클러스터 이름은 `ISPN`.
- 고정 세션(sticky session)은 이제 필수가 아니다. 쿠키에 노드 이름을 붙이는 방식은 26.8에서 폐기 예고이고, [reverseproxy 문서](https://www.keycloak.org/server/reverseproxy)와 [UP 26.8.0]은 "고르게 나누라"고 권한다. 기본값은 아직 켜져 있어 시작할 때마다 `WARN … The option shouldAttachRoute is deprecated … Disable it by setting spi-sticky-session-encoder--infinispan--should-attach-route to false`가 찍힌다(실행 확인).
  - **불일치**: [caching 문서](https://www.keycloak.org/server/caching)의 "Authentication sessions" 문단과 [update-compatibility 문서](https://www.keycloak.org/server/update-compatibility)의 롤링 업데이트 권장 구성은 아직 고정 세션을 권한다. 뒤의 것은 이유가 다르다(업데이트 도중 두 판의 화면 사이를 오가지 않게).

### D-6. Java

- 서버가 지원하는 Java는 17, 21, 25다([지원 구성](https://www.keycloak.org/server/supported-configurations)). 27부터는 21 이상.
- 컨테이너 이미지에서는 OpenJDK **21**(`21.0.13.1`, Red Hat 빌드, 실행 확인). Java 25로 돌리는 것도 26.6부터 지원하지만 이미지는 FIPS 때문에 21을 유지한다([RN 26.6]).

### D-7. 여러 데이터센터 ([High availability overview](https://www.keycloak.org/high-availability/introduction), [Multi-cluster v2](https://www.keycloak.org/high-availability/multi-cluster-v2/introduction))

| | 단일 클러스터 | 다중 클러스터 v2(`--features=stateless`) |
|---|---|---|
| 구성 | Keycloak 클러스터 하나. 가용 영역에 걸쳐 둘 수 있다 | 서로 독립인 클러스터 둘 이상. 모두 요청을 받는다(active/active) |
| 로그인된 세션 | DB | DB |
| 로그인 도중의 세션, 한 번 쓰는 토큰 | 메모리 | DB |
| 노드 사이 통신 | 모든 노드가 서로 닿아야 한다 | 클러스터끼리는 닿지 않아도 된다. 캐시를 비우라는 알림이 DB의 표(outbox)를 거친다 |
| 외부 Infinispan | 쓰지 않는다 | 쓰지 않는다(v1에서는 필요했다) |

- 다중 클러스터 v2는 26.7 미리보기, **26.8 정식(기본 꺼짐)**. v1(`multi-site`, 외부 Infinispan)은 폐기 예고이고 27에서 없어진다. 실험이던 `clusterless`도 `stateless`로 바뀌었다.
- 조건: 동기 복제하는 고가용성 DB, 커밋 지연 5ms 미만 권장이고 10ms 미만 필수, 노드 시계 맞추기(10초 넘게 어긋나면 알림을 놓친다), 상태를 살피는 외부 로드밸런서(`/lb-check`).
- 대가: DB의 CPU와 쓰기가 두 배쯤이 될 수 있다. Realm 설정을 바꾸는 호출이 조금 느려진다. 가까운 지역 하나 안에서만 쓰라고 한다. 대륙을 건너는 구성을 위한 것이 아니다.
- `--cache-remote-host` 같은 외부 Infinispan 옵션은 `multi-site`나 `clusterless`를 켰을 때만 쓸 수 있다(`start --help-all`, 실행 확인). 단일 클러스터에서 "세션을 외부 Infinispan에 모으기"는 이제 없는 구성이다.
- 문서가 시험하는 크기: 사용자 100만, 초당 요청 300.


## E. 토큰과 세션의 기본값

새 Realm(`saessak-facts`)의 `GET /admin/realms/{realm}`과 실제 로그인으로 얻은 값이다(실행 확인). 뜻은 [Session and token timeouts](https://www.keycloak.org/docs/latest/server_admin/index.html#_timeouts).

### E-1. 수명 (단위: 초)

| Realm JSON 이름 | 기본값 | 관리 콘솔 이름 |
|---|---|---|
| `accessTokenLifespan` | 300 (5분). **master Realm은 60** | Access Token Lifespan |
| `accessTokenLifespanForImplicitFlow` | 900 | Access Token Lifespan For Implicit Flow |
| `ssoSessionIdleTimeout` | 1800 (30분) | SSO Session Idle |
| `ssoSessionMaxLifespan` | 36000 (10시간) | SSO Session Max |
| `ssoSessionIdleTimeoutRememberMe`, `ssoSessionMaxLifespanRememberMe` | 0 (위 값을 그대로 씀) | …Remember Me |
| `clientSessionIdleTimeout`, `clientSessionMaxLifespan` | 0 (SSO 값을 그대로 씀) | Client Session Idle, Max |
| `offlineSessionIdleTimeout` | 2592000 (30일) | Offline Session Idle |
| `offlineSessionMaxLifespanEnabled` / `offlineSessionMaxLifespan` | false / 5184000 (60일) | Offline Session Max Limited / Max |
| `accessCodeLifespan` | 60 | Client login timeout (code를 바꿀 때까지) |
| `accessCodeLifespanLogin` | 1800 | Login timeout |
| `accessCodeLifespanUserAction` | 300 | Login action timeout |
| `actionTokenGeneratedByUserLifespan` | 300 | User-Initiated Action Lifespan |
| `actionTokenGeneratedByAdminLifespan` | 43200 (12시간) | Default Admin-Initiated Action Lifespan |
| `oauth2DeviceCodeLifespan` / `oauth2DevicePollingInterval` | 600 / 5 | OAuth 2.0 Device Code |
| `attributes.parRequestUriLifespan` | 60 | PAR |

- 클라이언트의 세션 시간을 SSO 세션 시간보다 길게 적으면 저장이 거절된다(26.5부터).
- 다른 기본값: `rememberMe` false, `verifyEmail` false, `registrationAllowed` false, `resetPasswordAllowed` false, `loginWithEmailAllowed` true, `duplicateEmailsAllowed` false, `editUsernameAllowed` false, `sslRequired` `external`, `defaultSignatureAlgorithm` RS256, `eventsEnabled` false, `adminEventsEnabled` false, `internationalizationEnabled` false.

### E-2. 리프레시 토큰

- `revokeRefreshToken` 기본 false, `refreshTokenMaxReuse` 기본 0. 꺼져 있어도 갱신할 때마다 새 리프레시 토큰을 준다. 다만 옛 토큰도 계속 먹힌다(실행 확인: 같은 토큰으로 두 번 모두 200).
- 켜면(실행 확인)
  1. 옛 토큰을 다시 쓰면 `400 {"error":"invalid_grant","error_description":"Maximum allowed refresh token reuse exceeded"}`
  2. 그 순간 **새로 받은 토큰까지 죽는다**: `400 invalid_grant, "Session doesn't have required client"`. 클라이언트 세션을 끊기 때문이다. 사용자 세션은 남는다.
- 클라이언트마다 교체를 끄려면 클라이언트 정책의 `suppress-refresh-token-rotation` 실행기를 쓴다.
- 리프레시 토큰은 HS512로 서명한 JWT다. 클레임: `exp, iat, jti, iss, aud(=issuer), sub, typ("Refresh" 또는 "Offline"), azp, sid, scope, aud_x(액세스 토큰의 원래 aud), prov("default")`. 앱은 열어 보지 않는다(형식은 바뀔 수 있다).
- 오프라인 토큰에도 `exp`가 있다(26.8부터). 응답의 `refresh_expires_in`은 2592000이었다. 26.7까지는 0이었다([UP 26.8.0]).
- `client_credentials`에는 리프레시 토큰이 없다(응답의 `refresh_expires_in`은 0).

### E-3. 세션 ID와 jti의 형식 (26.8.4에서 받은 값)

- `sid`, `session_state`: `1B03JK8lHTx-mY7cz0NPAFVB`처럼 **24자 임의 문자열**이다. UUID가 아니다(26.5부터).
- 액세스 토큰의 `jti`: `onrtac:6e0d5514-da00-bd09-90e5-9cda029177d6`. 앞 여섯 글자는 두 글자씩 세 부분이다([SRC `AccessTokenContext.java`](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/protocol/oidc/encode/AccessTokenContext.java)).

| 자리 | 값 |
|---|---|
| 세션 종류 | `on` 온라인, `of` 오프라인, `tr` 세션 없음(서비스 계정), `nt` 온라인 세션인데 클라이언트 세션 없음, `ft` 오프라인 세션인데 클라이언트 세션 없음 |
| 토큰 종류 | `rt` 보통, `lt` lightweight |
| 받은 방법 | `ac` authorization_code, `rt` refresh, `cc` client_credentials, `ro` password, `te` token exchange, `dg` device, `ci` CIBA, `pg` UMA, `ag` JWT 인가 |

- 실제로 본 것: `onrtac`(로그인), `ofrtac`(오프라인 로그인), `onrtrt`(갱신), `trrtcc`(서비스 계정), `onltac`(lightweight). ID 토큰의 `jti`에는 앞머리가 없다.
- 인가 코드는 `<임의 UUID 모양>.<세션 ID>.<클라이언트의 내부 ID>` 꼴이다. 한 번만 쓴다.

### E-4. 액세스 토큰에 담기는 것 (farm-web, `scope=openid fields.read`)

`exp, iat, auth_time, jti, iss, aud["farm-api","account"], sub, typ("Bearer"), azp, sid, acr("1"), allowed-origins, realm_access.roles, resource_access.account.roles, scope, email_verified, name, preferred_username, given_name, family_name, email`

- 헤더의 `typ`은 `JWT`. 클라이언트 설정으로 `at+jwt`로 바꿀 수 있다(26.2부터, 기본 꺼짐).
- `realm_access`에 `default-roles-<realm>`, `offline_access`, `uma_authorization`이 함께 들어간다. 사용자가 기본 역할로 갖기 때문이다.
- 서비스 계정 토큰: `sid`와 `auth_time`이 없고 `client_id`, `clientHost`, `clientAddress`가 붙는다. `preferred_username`은 `service-account-field-batch`.
- `sub`는 `basic` 스코프의 매퍼가 넣는다. 이 스코프를 떼면 `sub`가 사라진다(25.0부터의 구조).

### E-5. Lightweight access token (실행 확인)

- 클라이언트의 Advanced 설정 "Always use lightweight access token"(속성 `client.use.lightweight.access.token.enabled`) 또는 클라이언트 정책 `use-lightweight-access-token`.
- 켠 뒤의 토큰: `exp, iat, jti, iss, typ, azp, sid, scope`만 남는다. **`sub`와 `aud`도 없다.** 길이는 1,450자에서 783자로 줄었다.
- 이 토큰으로 UserInfo를 부르면 `401`, `WWW-Authenticate: Bearer …, error_description="Lightweight access token not allowed for userinfo endpoint"`(26.6.2부터).
- API 서버(`farm-api`)가 introspection을 부르면 `aud`, `sub`, 역할, 이메일까지 온전히 돌려준다.
- introspection은 **부르는 클라이언트가 토큰의 `aud`에 있어야** 한다(26.6.2부터). `aud`에 없는 `harvest-diary`가 부르면 `{"active": false}`, 토큰을 받은 당사자 `farm-web`이 불러도 `aud`에 없으면 `{"active": false}`였다. HTTP 상태는 200이라 헷갈리기 쉽다.
- `admin-cli`와 `security-admin-console`은 기본으로 lightweight를 쓴다(26.0부터).

### E-6. 기본 클라이언트 스코프와 매퍼 (새 Realm, 실행 확인)

| 스코프 | 붙는 방식 | 매퍼 → 클레임 |
|---|---|---|
| `basic` | 기본 | auth_time, sub |
| `profile` | 기본 | name, given_name, family_name, middle_name, nickname, preferred_username, profile, picture, website, gender, birthdate, zoneinfo, locale, updated_at |
| `email` | 기본 | email, email_verified |
| `roles` | 기본 | realm_access.roles, resource_access.${client_id}.roles, audience resolve(aud에 역할의 클라이언트를 더함). 셋 다 **액세스 토큰에만** 넣는다 |
| `web-origins` | 기본 | allowed-origins |
| `acr` | 기본 | acr |
| `address`, `phone` | 선택 | address / phone_number, phone_number_verified |
| `offline_access` | 선택 | 매퍼 없음 |
| `microprofile-jwt` | 선택 | upn, groups(realm 역할) |
| `organization` | 선택 | organization |
| `service_account` | 서비스 계정을 켠 클라이언트에 자동으로 | client_id, clientHost, clientAddress |
| `kc-admin-api` | 목록에만 있음(기본도 선택도 아님). `admin-cli`와 `security-admin-console`에는 붙어 있다 | Admin REST API 주소를 aud에 더함(**26.8.2에서 생김**) |
| SAML: `role_list`, `saml_organization`, `AuthnContextClassRef` | 기본 | 역할, 조직, 인증 단계 |

- `roles`, `web-origins`, `acr`, `basic`, `service_account`는 `include.in.token.scope=false`라 토큰의 `scope` 문자열에 보이지 않는다.
- Realm JSON에 `clientScopes`를 직접 적어 가져오면 기본 스코프가 만들어지지 않는다(실습 환경의 `realm.py`가 이 때문에 두 번에 나눠 만든다).

### E-7. 쿠키 (실제 응답 + [SRC `CookieType.java`](https://github.com/keycloak/keycloak/blob/26.8.4/server-spi-private/src/main/java/org/keycloak/cookie/CookieType.java))

| 쿠키 | 담는 것 | 속성 |
|---|---|---|
| `AUTH_SESSION_ID` | 로그인 도중의 세션 ID와 서명 | HttpOnly, SameSite=None, 브라우저 닫을 때까지 |
| `KC_AUTH_SESSION_HASH` | 위 ID의 해시. 화면을 연 지 1초 뒤 로그인 화면의 스크립트가 화면에 박힌 해시와 견주어 다르면 새로 고친다(뒤로 가기로 옛 화면이 나왔을 때) | JS가 읽음, SameSite=None, 60초 |
| `KC_RESTART` | 로그인을 처음부터 다시 하는 데 필요한 값(암호화) | HttpOnly, SameSite=None |
| `KEYCLOAK_IDENTITY` | **SSO의 본체.** HS512로 서명한 JWT | HttpOnly, SameSite=None |
| `KEYCLOAK_SESSION` | 세션 ID의 SHA-384 해시. 앱이 로그아웃을 알아채는 데, 그리고 로그인 화면이 2초마다 살펴 다른 탭에서 로그인했으면 넘어가는 데 쓴다 | JS가 읽음, SameSite=None, Max-Age=36000(SSO Session Max) |
| `KEYCLOAK_REMEMBER_ME` | 로그인 유지를 고른 사용자 이름 | HttpOnly, SameSite=None, 1년 |
| `KEYCLOAK_LOCALE` | 고른 언어 | HttpOnly, SameSite=None |
| `KC_STATE_CHECKER` | 로그인 밖에서 열린 안내 화면(메일의 링크를 다른 브라우저로 연 결과 등)의 내용. 새로 고치거나 언어를 바꿔도 같은 안내를 다시 그리려고 둔다 | HttpOnly, SameSite=Strict, 5분 |

- 모두 `Path=/realms/<realm>/`이고 `Secure`다. 실습 서버는 `http://localhost:8180`인데도 `Secure; SameSite=None`이 붙었다(localhost는 안전한 곳으로 본다). HTTPS가 아니고 localhost도 아니면 `Secure`를 빼고 `SameSite=Lax`로 바꾼다([RN 26.0]). `_LEGACY` 쿠키는 26.0에서 없어졌다.
- 스크립트의 동작은 [SRC `authChecker.js`](https://github.com/keycloak/keycloak/blob/26.8.4/themes/src/main/resources/theme/base/login/resources/js/authChecker.js), 안내 화면 쿠키는 [SRC `DetachedInfoStateChecker.java`](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/forms/login/freemarker/DetachedInfoStateChecker.java)에서 확인했다.
- 이름의 `KEYCLOAK_SESSION`은 세션 그 자체가 아니다. SSO를 이어 주는 것은 `KEYCLOAK_IDENTITY`다.

### E-8. 로그아웃 (`/realms/{realm}/protocol/openid-connect/logout`, 실행 확인)

| 요청(브라우저, 로그인된 상태) | 결과 |
|---|---|
| 파라미터 없음 | 200, "Logging out" 확인 화면 |
| `id_token_hint` + `post_logout_redirect_uri` + `state` | **302** 바로 로그아웃하고 `http://localhost:8090/bye?state=xyz`로 |
| `client_id` + `post_logout_redirect_uri` | 200, 확인 화면을 거친 뒤 이동 |
| `post_logout_redirect_uri`만 | **400** 오류 화면 |
| 옛 `redirect_uri` | 무시하고 확인 화면(26.0에서 제거) |
| 서버끼리 `POST` + `refresh_token` + 클라이언트 인증 | 204. 그 뒤 갱신은 `400 invalid_grant, "Session not active"` |

- `post_logout_redirect_uri`는 클라이언트의 "Valid post logout redirect URIs"에 있어야 한다. `+`는 redirect URI와 같은 목록을 쓴다는 뜻.
- 토큰 하나만 끊기: `POST /protocol/openid-connect/revoke`. 액세스 토큰을 폐기한 뒤 UserInfo는 401이었다. 다만 토큰을 스스로 검증하는 API 서버는 이 사실을 모른다.
- 클라이언트에 "Logout confirmation"을 켜면 끝난 뒤 "You are logged out" 화면을 보여 준다(26.5부터).

### E-9. 무차별 대입 막기 (Realm JSON 기본값, 실행 확인)

| 이름 | 기본값 | 뜻 |
|---|---|---|
| `bruteForceProtected` | **false** | 꺼져 있다 |
| `failureFactor` | 30 | Max Login Failures |
| `bruteForceStrategy` | `MULTIPLE` | `LINEAR`도 있다 |
| `waitIncrementSeconds` | 60 | 늘어나는 대기 |
| `maxFailureWaitSeconds` | 900 | 최대 대기 15분 |
| `maxDeltaTimeSeconds` | 43200 | 12시간 지나면 횟수를 0으로 |
| `quickLoginCheckMilliSeconds` / `minimumQuickLoginWaitSeconds` | 1000 / 60 | 1초 안에 다시 틀리면 60초 |
| `permanentLockout` / `maxTemporaryLockouts` | false / 0 | 영구 잠금, 섞어 쓰기 |
| `maxSecondaryAuthFailures` | 0(꺼짐) | OTP만 계속 틀릴 때 영구 잠금(26.6부터). 문서의 예시 값은 100 |

- `MULTIPLE`: 대기 = `waitIncrement × (실패 수 ÷ failureFactor의 몫)`. `LINEAR`: `waitIncrement × (1 + 실패 수 − failureFactor)`.
- 세는 대상은 비밀번호, OTP, 복구 코드다(26.6부터).
- 실험: `failureFactor=3`으로 두고 네 번 틀리자, 세 번째에 잠기고(이벤트 `USER_DISABLED_BY_TEMPORARY_LOCKOUT`), 그 뒤에는 바른 비밀번호도 `400 invalid_grant, "Invalid user credentials"`로 막혔다. 화면과 응답만으로는 잠긴 줄 모른다. 이벤트에는 `LOGIN_ERROR / user_temporarily_disabled`로 남는다.
- 잠금 보기: `GET /admin/realms/{realm}/attack-detection/brute-force/users/{id}` → `{"numFailures":3,"numTemporaryLockouts":1,"disabled":true,"failedLoginNotBefore":…,"lastIPFailure":"172.21.0.1"}`. 풀기: 같은 주소에 `DELETE`. 사용자 조회의 `enabled`는 그대로 `true`다.

### E-10. 비밀번호 해시 (DB 조회, 실행 확인)

- 기본은 **Argon2id**(**25.0부터**, [RN 25.0]): 버전 1.3, 메모리 7168KiB(7MiB), 반복 5, 병렬 1, 길이 32바이트. FIPS 모드는 `pbkdf2-sha512`. 비밀번호 정책에 적는 이름은 `argon2id`가 아니라 **`argon2`**다.
- `CREDENTIAL` 테이블의 두 열로 나뉜다. `credential_data`에 알고리즘과 반복 횟수, `secret_data`에 해시 값과 소금(`value`, `salt`).

```
select type, credential_data from credential …
 password | {"hashIterations":5,"algorithm":"argon2","additionalParameters":{"hashLength":["32"],"memory":["7168"],"type":["id"],"version":["1.3"],"parallelism":["1"]}}
```

- 확인하는 다른 방법: `GET /admin/realms/{realm}/users/{id}/credentials`의 `credentialData`.
- PBKDF2의 기본 반복: sha512 210,000 / sha256 600,000 / sha1 1,300,000(폐기 예고).
- 바꾸기: 서버 전체는 `--spi-password-hashing--provider-default=<알고리즘>`, Realm은 비밀번호 정책 `hashAlgorithm(…)`, `hashIterations(…)`. Argon2의 메모리는 `--spi-password-hashing--argon2--memory=…`.
- 정책을 바꿔도 저장된 해시는 그대로이고, 그 사용자가 **다음에 비밀번호로 로그인할 때** 새 방식으로 다시 만든다.

### E-11. 새 Realm과 새 클라이언트의 기본값 (Admin API로 만들어 실행 확인)

- 새 Realm에 처음부터 있는 클라이언트 여섯: `account`, `account-console`, `admin-cli`, `broker`, `realm-management`, `security-admin-console`. 역할은 `default-roles-<realm>`, `offline_access`, `uma_authorization`.
- 새 클라이언트: 종류는 기밀(`publicClient=false`), 인증 방식 `client-secret`(비밀 86자), Standard flow 켜짐, Implicit과 Direct access grants와 Service accounts 꺼짐, 동의 꺼짐, **Full scope allowed 켜짐**.
- Full scope allowed가 켜진 클라이언트가 토큰을 받을 때마다 로그가 남는다(실행 확인).

```
WARN [org.keycloak.protocol.oidc.endpoints.TokenEndpoint.full-scope-allowed] … Client 'field-batch' in the realm 'saessak-facts'
has 'Full scope allowed' switch enabled. This client switch is deprecated and will be removed in the future. Please update your client settings to disable the switch and configure needed roles …
```

- 사용자 프로필에 처음부터 있는 속성은 넷이다: `username`(3~255자), `email`, `firstName`, `lastName`. 뒤의 셋은 사용자에게 필수다. 그래서 이름이나 메일 없이 만든 사용자는 로그인할 때 프로필을 채우라는 화면을 만난다. "Unmanaged Attributes"는 꺼져 있다. 정의하지 않은 속성을 넣어 사용자를 만들면 `201`이 나오지만 그 속성은 조용히 빠진다(실행 확인). "속성이 저장되지 않는다"면 먼저 이것을 본다.
- 이름과 메일 없이 만든 사용자로 비밀번호 grant를 부르면 `400 invalid_grant, "Account is not fully set up"`(실행 확인).

### E-12. 급할 때 끊는 방법과 닿는 범위 (실행 확인)

| 한 일 | 온라인 세션의 갱신 | 오프라인 토큰의 갱신 | UserInfo와 introspection |
|---|---|---|---|
| 사용자 한 명 로그아웃 `POST /admin/realms/{realm}/users/{id}/logout` | 끊김 | **끊김** `400 invalid_grant, "Offline user session not found"` | 401 / `active:false` |
| 모두 로그아웃 `POST /admin/realms/{realm}/logout-all`(콘솔: Sessions → Sign out all active sessions) | 끊김 `"Session not active"` | **끊김** | 401 / `active:false`. Realm의 `notBefore`도 지금으로 바뀐다 |
| `Not before`만 지금으로(콘솔: Sessions → Revocation → Set to now) | `400 invalid_grant, "Stale token"` | 시험하지 않음 | 401 / `active:false`. **0으로 되돌리면 다시 살아난다**(세션은 남아 있으므로) |
| 서명 키 바꾸기(새 RS256 키를 더 높은 우선순위로) | 그대로 됨. 새 토큰부터 새 키로 서명 | 그대로 됨 | 옛 키가 켜져 있으면 그대로 200 |
| 옛 키를 passive로(`active=false`) | 그대로 됨 | 그대로 됨 | 200. JWKS에 옛 키가 남아 있다 |
| 옛 키를 끔(`enabled=false`) | 그대로 됨 | 그대로 됨 | **401**. JWKS에서 옛 키가 빠진다 |

- 어느 방법이든 **액세스 토큰을 스스로 검증하는 API 서버는 `exp`까지 옛 토큰을 받아 준다.** 그 서버까지 바로 막는 것은 옛 키를 끄는 방법뿐이고, 그것도 API 서버가 JWKS를 다시 받은 뒤다.
- 리프레시 토큰과 로그인 쿠키는 RS256이 아니라 **HS512** 키로 서명한다. RS256 키를 바꿔도 로그인은 풀리지 않는다. 새 Realm의 키는 넷이다: RS256(서명), RSA-OAEP(암호화), HS512(서명), AES(암호화).
- 문서([Sessions](https://www.keycloak.org/docs/latest/server_admin/index.html#managing-user-sessions))는 "Sign out all active sessions는 이미 나간 액세스 토큰을 폐기하지 않는다"고 적는다. 위 실험에서는 `notBefore`가 함께 바뀌어 Keycloak에 물어보는 확인(UserInfo, introspection)은 바로 실패했다. 스스로 검증하는 쪽만 문서의 말대로다.
- 비밀번호나 2단계를 바꾸는 화면의 "Sign out from other devices"는 기본이 꺼져 있다. 켜면 오프라인 세션까지 끊는다(26.3부터).


## F. 인증 흐름

새 Realm(`saessak-facts`)에서 Admin API로 덤프했다(실행 확인). 뜻은 [Configuring authentication](https://www.keycloak.org/docs/latest/server_admin/index.html#configuring-authentication_server_administration_guide).

### F-1. 미리 만들어지는 흐름 일곱 개

`browser`, `direct grant`, `registration`, `reset credentials`, `clients`, `first broker login`, `docker auth`. 모두 `builtIn=true`라 지울 수 없고, 고치려면 복사(Duplicate)한다. (옛 `http challenge` 흐름은 목록에 없다.)

```
browser
  ALTERNATIVE  Cookie (auth-cookie)
  DISABLED     Kerberos (auth-spnego)
  ALTERNATIVE  Identity Provider Redirector (identity-provider-redirector)
  ALTERNATIVE  Organization
    CONDITIONAL  Browser - Conditional Organization
      REQUIRED     Condition - user configured
      ALTERNATIVE  Organization Identity-First Login (organization)
  ALTERNATIVE  forms
    REQUIRED     Username Password Form (auth-username-password-form)
    CONDITIONAL  Browser - Conditional 2FA
      REQUIRED     Condition - user configured (conditional-user-configured)
      REQUIRED     Condition - credential (conditional-credential, credentials=webauthn-passwordless)
      ALTERNATIVE  OTP Form (auth-otp-form)
      DISABLED     WebAuthn Authenticator (webauthn-authenticator)
      DISABLED     Recovery Authentication Code Form (auth-recovery-authn-code-form)

direct grant
  REQUIRED     Username Validation → REQUIRED Password
  CONDITIONAL  Direct Grant - Conditional OTP (Condition - user configured, OTP)

registration
  REQUIRED     registration form
    REQUIRED     Registration User Profile Creation
    REQUIRED     Password Validation
    DISABLED     reCAPTCHA
    DISABLED     Terms and conditions

reset credentials
  REQUIRED     Choose User → REQUIRED Send Reset Email → REQUIRED Reset Password
  CONDITIONAL  Reset - Conditional OTP (Condition - user configured, Reset OTP)

clients (클라이언트 인증. 전부 ALTERNATIVE)
  Client Id and Secret / Signed JWT / Signed JWT with Client Secret / X509 Certificate / Signed JWT - Federated

first broker login
  REQUIRED     Review Profile (update.profile.on.first.login=missing)
  REQUIRED     User creation or linking
    ALTERNATIVE  Create User If Unique
    ALTERNATIVE  Handle Existing Account
      REQUIRED     Confirm link existing account
      REQUIRED     Account verification options
        ALTERNATIVE  Verify existing account by Email
        ALTERNATIVE  Verify Existing Account by Re-authentication
          REQUIRED     Username Password Form for identity provider reauthentication
          CONDITIONAL  First broker login - Conditional 2FA (browser와 같은 구성)
  CONDITIONAL  First Broker Login - Conditional Organization
```

- `Browser - Conditional 2FA`라는 이름과 구성은 26.3부터의 새 Realm 기준이다. 그 전에 만든 Realm에는 `Browser - Conditional OTP`가 그대로 있다.
- `Condition - credential`(26.4부터)은 "Passkey로 이미 로그인했으면 2단계를 건너뛴다"는 뜻이다. Passkey로 들어와도 2단계를 강제하려면 이 조건을 DISABLED로 바꾼다.
- `clients` 흐름의 다섯 번째 "Signed JWT - Federated"가 연합 클라이언트 인증(26.6 정식)이다.
- 가입 폼은 "메일 확인"을 켠 Realm에서 비밀번호 칸을 보여 주지 않는다(26.7부터. `Password Validation`의 "Always set password on register form"으로 되돌림, 폐기 예고).
- Realm에 묶는 자리: browserFlow, registrationFlow, directGrantFlow, resetCredentialsFlow, clientAuthenticationFlow, dockerAuthenticationFlow, firstBrokerLoginFlow. 클라이언트마다 browser와 direct grant를 덮어쓸 수 있다(`authenticationFlowBindingOverrides`).

### F-2. 실행 요구 네 가지

REQUIRED, ALTERNATIVE, DISABLED, CONDITIONAL. 같은 층에 REQUIRED가 하나라도 있으면 ALTERNATIVE는 실행되지 않는다([문서 `_execution-requirements`](https://www.keycloak.org/docs/latest/server_admin/index.html#_execution-requirements)).

### F-3. 조건 실행의 종류 (serverinfo의 `conditional-*`, 실행 확인)

| 이름 | 묻는 것 |
|---|---|
| Condition - user configured | 이 하위 흐름의 다른 실행을 사용자가 설정해 두었나 |
| Condition - user role | 이 역할이 있나 |
| Condition - user attribute | 속성 값이 맞나(그룹 속성 포함 가능) |
| Condition - client scope | 클라이언트가 이 스코프를 갖고 있나(26.1) |
| Condition - sub-flow executed | 앞의 하위 흐름이 실행됐나(26.1) |
| Condition - credential | 이 종류의 자격 증명으로 로그인했나(26.4) |
| Condition - Level of Authentication | 요청한 인증 단계(LoA)에 못 미치나. 최대 유지 시간도 정한다 |

- 결과를 막거나 통과시키는 실행: `Deny Access`(문구 지정 가능), `Allow Access`. 문서에 없는 "IP 조건", "시간 조건"은 기본으로 없다. IP는 `Conditional OTP Form`의 헤더 규칙이나 직접 만든 조건으로 한다.

### F-4. 새 Realm에서 Passkey는 기본인가

- **아니다.** 기능(`passkeys`)은 26.4부터 켜져 있지만 Realm의 "Enable Passkeys"는 꺼져 있다. 실제 로그인 화면에도 `autocomplete="username"`만 있고 "Sign in with Passkey" 단추가 없다(실행 확인).
- 켜는 곳: 26.8의 콘솔은 **Realm settings → Login 탭 → Login Screen Customization → Enable Passkeys**. Authentication → Policies → WebAuthn Passwordless Policy에도 같은 스위치가 있다. JSON으로는 `webAuthnPolicyPasswordlessPasskeysEnabled`.
- 켜면 함께 정하는 "Passkey Mediation": `conditional`(기본, 자동 완성으로만), `none`, `optional`(화면이 열리면 창을 띄움), `required`, `silent`.
- 켜면 별도의 흐름을 만들지 않아도 `Username Password Form`, `Username Form`, `Password Form`, 조직 로그인 폼, 재인증 폼에 함께 나온다. 흐름에 "WebAuthn Passwordless"를 따로 넣던 옛 방법은 기본이 아니다.
- 비밀번호 없는 정책의 새 Realm 기본: `ResidentKey=required`, `UserVerificationRequirement=required`, 서명 ES256과 RS256, RP 이름 `keycloak`, RP ID 비움(요청 호스트).

### F-5. 필수 작업(required actions)과 기본 상태

| 순서 | 별칭 | 이름 | 켜짐 | 새 사용자에게 기본으로 |
|---|---|---|---|---|
| 20 | `TERMS_AND_CONDITIONS` | Terms and Conditions | 아니오 | 아니오 |
| 40 | `UPDATE_PROFILE` | Update Profile | 예 | 아니오 |
| 50 | `VERIFY_EMAIL` | Verify Email | 예 | 아니오 |
| 54 | `CONFIGURE_TOTP` | Configure OTP | 예 | 아니오 |
| 57 | `UPDATE_PASSWORD` | Update Password | 예 | 아니오 |
| 60 | `delete_account` | Delete Account | 아니오 | 아니오 |
| 70 | `UPDATE_EMAIL` | Update Email | 아니오 | 아니오 |
| 80 | `webauthn-register` | Webauthn Register | 예 | 아니오 |
| 90 | `webauthn-register-passwordless` | Webauthn Register Passwordless | 예 | 아니오 |
| 100 | `VERIFY_PROFILE` | Verify Profile | 예 | 아니오 |
| 110 | `delete_credential` | Delete Credential | 예 | 아니오 |
| 120 | `idp_link` | Linking Identity Provider | 예 | 아니오 |
| 130 | `CONFIGURE_RECOVERY_AUTHN_CODES` | Recovery Authentication Codes | 예 | 아니오 |
| 1000 | `update_user_locale` | Update User Locale | 예 | 아니오 |

- OTP(54)와 비밀번호 변경(57)이 메일 확인(50) 뒤로 간 것은 26.7부터다.
- 앱이 직접 시키기(AIA): 인가 요청에 `kc_action=<별칭>`. WebAuthn 계열은 `skip_if_exists` 파라미터를 받는다(26.3). 돌아올 때 `kc_action_status`가 붙는다.
- 메일로 시키기: `PUT /admin/realms/{realm}/users/{id}/execute-actions-email`. 링크는 한 번만 쓸 수 있다(26.6.2부터).

### F-6. 복구 코드

- 26.3부터 정식. 한 벌에 12개, 순서대로 하나씩 쓴다. 필수 작업은 켜져 있지만 **browser 흐름에서는 DISABLED**라 ALTERNATIVE로 바꿔야 로그인에 쓰인다.
- `Configure OTP` 작업의 "Add recovery codes"를 켜면 OTP를 등록할 때 함께 만들게 한다(26.4).
- 남은 개수 경고는 필수 작업의 "Warning Threshold"로 정한다. 비밀번호 정책 `recoveryCodesWarningThreshold`(기본 4)는 폐기 예고(26.3).

### F-7. 비밀번호 정책 목록 (serverinfo, 기본 제안값)

`length`(8), `maxLength`(64), `digits`(1), `lowerCase`(1), `upperCase`(1), `specialChars`(1), `notUsername`, `notEmail`, `notContainsUsername`, `regexPattern`, `passwordBlacklist`, `passwordHistory`(3), `passwordAge`(30일), `forceExpiredPasswordChange`(365일), `maxAuthAge`(300초), `hashAlgorithm`(argon2), `hashIterations`(-1), `recoveryCodesWarningThreshold`(4, 폐기 예고)

- **새 Realm에는 비밀번호 정책이 하나도 없다.** 실습에서 `1234`가 되는 이유다. 정책은 새로 정하는 비밀번호에만 걸린다.
- 금지 목록 파일은 `data/password-blacklists/`에 둔다. 바뀌면 다시 읽는다(26.6부터, 확인은 60초에 한 번). 큰 목록은 `kc.sh tools build-password-denylist`로 미리 변환한다.

### F-8. OTP와 인증 단계(acr, LoA)

- OTP 기본: `totp`, HmacSHA1, 6자리, 30초, 앞뒤 1칸, 다시 쓰기 금지(`otpPolicyCodeReusable=false`). 화면에 안내하는 앱은 FreeOTP, Google Authenticator, Microsoft Authenticator.
- 단계 올리기: 하위 흐름마다 `Condition - Level of Authentication`에 LoA 숫자와 최대 시간을 준다. 앱은 `acr_values=gold`(원하는 단계, 못 미쳐도 통과할 수 있음)나 `claims={"id_token":{"acr":{"essential":true,"values":["gold"]}}}`(반드시)로 요청한다.
- 이름과 숫자를 잇는 표는 Realm 설정의 "ACR to LoA Mapping"(속성 `acr.loa.map`), 클라이언트에서 덮어쓸 수 있다. 26.7부터 SAML의 AuthnContext 주소도 같은 표에서 잇는다.
- 클라이언트마다 "Default ACR Values", "Minimum ACR value"(26.1)를 정할 수 있다. 앱이 받은 ID 토큰의 `acr`을 꼭 확인하라고 문서가 못 박는다(주소의 파라미터는 사용자가 고칠 수 있다).
- 26.8.3부터 `essential`로 요청한 단계에 못 미치면 로그인이 실패한다. 조건이 없는 흐름은 로그인하면 1, SSO로만 들어오면 0이다.


## G. 바깥 계정 잇기

### G-1. LDAP 설정 항목 ([LDAP 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#_ldap), 기본값은 serverinfo의 `componentTypes`, 실행 확인)

| 갈래 | 항목(내부 이름) | 기본값과 뜻 |
|---|---|---|
| 연결 | `vendor` | 고를 수 있는 값: Active Directory(`ad`), Red Hat Directory Server(`rhds`), Tivoli(`tivoli`), Novell eDirectory(`edirectory`), Other(`other`) |
| | `connectionUrl` | 여러 개는 **공백**으로 구분. 앞에서부터 시도하는 순차 전환이지 부하 분산이 아니다. 쉼표를 쓰면 안 된다 |
| | `startTls`, `useTruststoreSpi` | 뒤의 것은 `always`가 기본, 폐기 예고 |
| | `connectionPooling` | true. 풀 크기는 JVM 시스템 속성 `com.sun.jndi.ldap.connect.pool.*`로만 바꾼다(26.0부터) |
| | `connectionTimeout` | 비우면 5초(26.4부터) |
| | `authType`, `bindDn`, `bindCredential` | `simple` |
| 찾기 | `editMode` | `READ_ONLY`, `WRITABLE`, `UNSYNCED` |
| | `usersDn`, `relativeCreateDn`, `usernameLDAPAttribute`, `rdnLDAPAttribute`, `uuidLDAPAttribute`, `userObjectClasses`, `customUserSearchFilter` | `relativeCreateDn`은 새 사용자를 만들 하위 DN(26.2) |
| | `searchScope` | 1(한 단계). 2는 하위 전체 |
| | `pagination` | true |
| | `referral` | LDAP 주소가 아닌 referral은 막는다(26.4.6) |
| 가져오기 | `importEnabled` | true. DB에 사용자를 복사한다. **비밀번호는 절대 가져오지 않고** 확인은 언제나 LDAP이 한다 |
| | `syncRegistrations` | false. 켜면 새 가입자를 LDAP에도 쓴다 |
| | `trustEmail` | false |
| | `enableLdapPasswordPolicy` | false. "비밀번호를 바꿔야 함"을 LDAP이 알리면 필수 작업으로(26.6). AD는 이것 대신 MSAD 매퍼 |
| Kerberos | `allowKerberosAuthentication`, `kerberosRealm`, `serverPrincipal`, `keyTab`, `allowedKerberosRealms`, `useKerberosForPasswordAuthentication` | false. 허용 realm 목록은 26.8.3에서 생겼다 |

- 동기화는 두 가지다. 전체(Periodic full sync)와 바뀐 것만(Periodic changed users sync). 26.8.2에서 "설정한 주기의 두 배마다 돌던" 회귀 버그를 고쳤다.
- LDAP이 꺼져 있으면: 검색은 로컬 사용자만 돌려주고 오류를 로그에 남긴다. 그 LDAP에 속한 사용자는 꺼진 상태, 읽기 전용이 된다(26.4부터).
- 매퍼 12종: user attribute, full name, hardcoded(user attribute, LDAP attribute, role, group), role, group, certificate, msad-user-account-control, msad-lds-user-account-control, kerberos-principal-attribute.
- AD의 `objectGUID`를 속성으로 가져올 때 형식을 고른다("Decode Binary Attribute As": auto, base64, uuid. 26.7부터).
- 지원 제품의 인증된 목록은 공식 문서에서 찾지 못했다(vendor 값은 기본 매퍼를 고르는 데 쓰인다). **미확인**.
- 실습 서버에 LDAP을 붙여 보지는 않았다(메모리가 모자랐다). 화면 문구는 집필 때 확인할 것.

### G-2. SCIM 현황 ([Managing users and groups through SCIM](https://www.keycloak.org/docs/latest/server_admin/index.html#_managing_scim), 실행 확인)

- 26.7 미리보기, **26.8 정식, 기본 켜짐**. Realm마다 켠다: Realm settings → General → SCIM API(`scimApiEnabled`). 꺼져 있으면 404.
- **방향이 중요하다.** Keycloak이 SCIM **서버**다. HR 시스템이나 Entra ID가 Keycloak으로 사용자를 밀어 넣는다. Keycloak이 다른 앱으로 사용자를 내보내는 기능은 문서에 없다.
- 주소: `/realms/{realm}/scim/v2` 아래 `/Users`, `/Groups`, `/Users/.search`, `/Groups/.search`, `/ServiceProviderConfig`, `/ResourceTypes`, `/Schemas`.
- 지원: 만들기, 읽기, PUT, PATCH, DELETE, 필터(RFC 7644 전체 문법), 페이지. 지원하지 않음: bulk, 비밀번호 바꾸기, 정렬, etag(`ServiceProviderConfig` 응답으로 확인).
- 부르는 쪽 준비 세 가지
  1. 기밀 클라이언트의 서비스 계정에 `realm-management`의 역할(`view-users`, `manage-users` 등)
  2. **토큰의 `aud`에 `https://<호스트>/realms/<realm>/scim/v2`가 있어야 한다.** Audience 매퍼의 "Included Custom Audience"에 적는다. 없으면 `401 {"detail":"Invalid token audience"}`(실행 확인)
  3. `kc-admin-api` 스코프는 필요 없다(실행 확인: 그 스코프 없이 SCIM은 200, Admin API는 401)

```
POST /realms/saessak-facts/scim/v2/Users
Content-Type: application/scim+json
{"schemas":["urn:ietf:params:scim:schemas:core:2.0:User"],"userName":"scim.test",
 "name":{"givenName":"수아","familyName":"최"},"emails":[{"value":"sua@saessak.example"}],"active":true}
→ 201
PATCH …/Users/{id} {"Operations":[{"op":"replace","path":"active","value":false}]} → 200, Keycloak의 enabled=false
PATCH …/Groups/{id} {"Operations":[{"op":"add","path":"members","value":[{"value":"<사용자 id>"}]}]} → 200
```

- 함정(실행 확인): `active`를 안 적고 만들면 **꺼진 사용자**(`"active":false`)가 생긴다. 같은 이름은 `409, scimType: uniqueness`.
- 이메일은 하나만 저장한다. 그룹을 만들면서 구성원을 넣을 수 없다(400). `query-users`만 가진 계정은 빈 목록을 받는다(26.8.3부터).
- 26.8.4 전에는 Entra ID가 쓰는 `remove`+`value` 꼴이 200을 돌려주면서 아무것도 지우지 않았다.

### G-3. Kerberos

- browser 흐름의 `Kerberos`(auth-spnego)는 DISABLED로 들어 있다. LDAP 연동의 Kerberos를 켜면 ALTERNATIVE로 바꾼다.
- 자격 위임(`gss delegation credential` 매퍼)은 26.8에서 폐기 예고. 비밀번호 방식 Kerberos는 26.8.1부터 서비스 티켓까지 확인한다.

### G-4. 브로커링: 미리 준비된 공급자 (serverinfo, 실행 확인)

- 소셜 11개: Google, GitHub, GitLab, Bitbucket, Facebook, Microsoft, LinkedIn(`linkedin-openid-connect`), PayPal, Stack Overflow, OpenShift v4, Twitter(폐기 예고). Instagram은 기본으로 꺼져 있다.
- **카카오와 네이버는 없다.** Apple도 없다.
- 직접 정하는 것 6개: OpenID Connect v1.0, Keycloak OpenID Connect, SAML v2.0, **OAuth v2**(26.3), Kubernetes(26.6), JWT Authorization Grant(26.6). SPIFFE는 미리보기 기능을 켜야 나온다.
- 카카오는 OIDC 발견 문서를 낸다: `https://kauth.kakao.com/.well-known/openid-configuration`(issuer `https://kauth.kakao.com`, 토큰 인증은 `client_secret_post`, UserInfo `https://kapi.kakao.com/v1/oidc/userinfo`, 클레임 nickname, picture, email). 서명 검증용 공개키도 `https://kauth.kakao.com/.well-known/jwks.json`으로 준다(RS256 키 둘). 그러므로 서명 검증을 끌 까닭이 없다. 2026-12-22 확인. "OpenID Connect v1.0"에 이 주소를 넣고 클라이언트 인증을 "Client secret sent as post"로 고른다.
- 네이버도 이제 OIDC 발견 문서를 낸다: `https://nid.naver.com/.well-known/openid-configuration`(스코프 openid, profile, ID 토큰 클레임은 iss, sub, aud, exp, iat, jti, azp, nonce뿐). 2026-12-22 확인. 다만 UserInfo로 적힌 `https://openapi.naver.com/v1/nid/me`는 값을 `response` 안에 담아 준다([네이버 문서](https://developers.naver.com/docs/login/profile/profile.md): `response/id`, `response/email`, `response/name`).
  - Keycloak의 OIDC 공급자는 UserInfo의 최상위 `sub`를 사용자 ID로 쓴다([SRC `OIDCIdentityProvider.java`](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/broker/oidc/OIDCIdentityProvider.java) `extractIdentity`). 네이버 응답에는 그 자리에 `sub`가 없으므로 맞지 않는다.
  - 26.3부터 있는 **OAuth v2 공급자**는 클레임 이름을 점으로 이어 적을 수 있다. ID Claim `response.id`, Email Claim `response.email`, Name Claim `response.name`. 소스로 확인했고 실제 네이버 계정으로 로그인해 보지는 않았다(**미확인**).
- 돌아올 주소: `https://<호스트>/realms/<realm>/broker/<alias>/endpoint`. alias는 만든 뒤 못 바꾼다(26.7부터).

### G-5. 첫 로그인 흐름과 매퍼

- 흐름은 F-1의 `first broker login`. Review Profile(기본 `missing`: 빠진 정보가 있을 때만 묻는다) → 같은 메일이나 이름이 없으면 만들기 → 있으면 연결할지 묻고 메일이나 재로그인으로 확인.
- 흐름을 자동 연결(`Automatically set existing user`)로 바꾸는 것은 문서가 위험하다고 경고한다. 26.8.2부터 막는 것은 이메일이 겹쳤고, `Trust Email`이 꺼져 있고, 바깥이 `email_verified: false`라고 할 때뿐이다. `Trust Email`을 켜거나 아이디가 겹친 경우는 그대로 이어진다(18장 실습, `IdpAutoLinkAuthenticator.java`).
- Sync mode: `IMPORT`(첫 로그인 때만), `FORCE`(로그인마다), `LEGACY`, 매퍼마다 `INHERIT` 또는 따로. Trust Email은 기본 꺼짐.
- OIDC 매퍼 종류: 속성 가져오기(`oidc-user-attribute-idp-mapper`), 사용자 이름 틀(`oidc-username-idp-mapper`), 클레임 → 역할(`oidc-role-idp-mapper`), 여러 클레임 → 역할(`oidc-advanced-role-idp-mapper`), 여러 클레임 → 그룹(`oidc-advanced-group-idp-mapper`), 고정 역할, 고정 그룹, 고정 속성, 세션 노트. SAML에도 같은 갈래가 있고 XPath 매퍼가 더 있다. 소셜마다 속성 매퍼가 따로 있다.
- JSON 클레임은 `contact.address[0].country`처럼 점과 대괄호로 적는다. 받은 JSON을 보려면 로거 `org.keycloak.social.user_profile_dump`를 DEBUG로.
- 매퍼로 관리 역할을 주는 것은 26.8부터 막혀 있다(IdP의 "Allow granting admin roles via mappers").


## H. 토큰 교환과 대리 로그인 (26.8.4에서 직접 요청)

출처: [Configuring and using token exchange](https://www.keycloak.org/securing-apps/token-exchange), [JWT Authorization Grant](https://www.keycloak.org/securing-apps/jwt-authorization-grant). 아래 결과는 모두 Realm `saessak-facts`에서 실행 확인했다.

### H-1. 네 가지를 구별한다

| 하고 싶은 일 | 지금의 방법 | 상태 |
|---|---|---|
| 우리 Realm 토큰 → 다른 서비스용 토큰 | 표준 토큰 교환(`token-exchange-standard:v2`) | 정식, 기본 켜짐 |
| 바깥 발급자의 JWT → 우리 Realm 토큰 | JWT Authorization Grant(`grant_type=…:jwt-bearer`) | 정식(26.6) |
| 우리 세션 → 외부 IdP의 토큰(구글 토큰 꺼내기) | Identity Brokering API | v1 기본 켜짐(폐기 예고), v2 정식이지만 기본 꺼짐 |
| 앱이나 관리자가 사용자를 "대신해" 행동 | 토큰 교환 위임(`act`, `may_act`) | 미리보기(26.8) |
| 옛 토큰 교환 v1(위의 것들을 한데 섞은 것) | `--features=token-exchange,admin-fine-grained-authz:v1` | 미리보기이면서 폐기 예고 |

### H-2. 표준 토큰 교환

켜는 법: 교환을 **요청하는** 클라이언트(기밀이어야 함)의 Settings → Capability config → "Standard Token Exchange". 속성은 `standard.token.exchange.enabled=true`.

```http
POST /realms/saessak-facts/protocol/openid-connect/token HTTP/1.1
Authorization: Basic ZmFybS1hcGk6ZmFybS1hcGktc2VjcmV0
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:token-exchange
&subject_token=eyJhbGciOi…            (farm-web이 받은 토큰, aud에 farm-api가 있음)
&subject_token_type=urn:ietf:params:oauth:token-type:access_token
&requested_token_type=urn:ietf:params:oauth:token-type:access_token
```

```json
{"access_token":"eyJhbGciOi…","expires_in":300,"refresh_expires_in":0,"token_type":"Bearer","not-before-policy":0,
 "session_state":"o-uNEUlwBGnvQXrWM39xR0lc","scope":"email profile",
 "issued_token_type":"urn:ietf:params:oauth:token-type:access_token"}
```

- 새 토큰: `azp`가 `farm-api`로 바뀌고, `sub`와 `sid`는 그대로, `jti`는 `ntrtte:…`. 스코프와 aud는 **요청한 클라이언트(farm-api)의 스코프 설정**으로 다시 정해진다. 원래 있던 `fields.read`는 사라졌다.

| 시험 | 응답 |
|---|---|
| 스위치를 켜기 전 | `400 invalid_request, "Standard token exchange is not enabled for the requested client"` |
| 요청한 클라이언트가 원래 토큰의 `aud`에 없음 | `403 access_denied, "Client is not within the token audience"` |
| `scope=fields.write` | 200, `scope: "email fields.write profile"`, `aud: ["farm-api","account"]` |
| `audience=field-batch`(그 토큰에 없는 대상) | `400 invalid_request, "Requested audience not available: field-batch"` |
| `requested_token_type=…:refresh_token` | `400 invalid_request, "requested_token_type unsupported"`(클라이언트의 "Allow refresh token in Standard Token Exchange"가 기본 No) |
| 옛 파라미터 `requested_subject=junho` | `400 invalid_request, "Parameter 'requested_subject' is not supported for standard token exchange"` |
| 원래 토큰을 받고 몇 초 뒤 교환 | 새 토큰의 `exp`가 원래 토큰의 `exp`와 **똑같다**(`expires_in: 294`). 26.8.2부터 |

- `audience`는 대상을 **줄이는** 파라미터다. 없는 대상을 더하지 못한다. 더하려면 `scope`로 선택 스코프를 요청한다.
- 기본으로는 원래 토큰에 없던 스코프도 더 받을 수 있다. 줄이기만 허용하려면 클라이언트 정책 실행기 `downscope-assertion-grant-enforcer`.
- 공개 클라이언트는 쓸 수 없다. DPoP나 mTLS로 묶인 토큰은 자기 토큰일 때만. `resource` 파라미터는 아직 지원하지 않는다. FGAP는 필요 없다.
- 접근 토큰을 폐기해도 그것으로 바꾼 토큰은 살아 있다. 수명을 짧게 두라고 문서가 권한다.

### H-3. 바깥 토큰 들이기: JWT Authorization Grant

준비: ① IdP(`jwt-authorization-grant` 또는 OIDC) 하나에 issuer와 JWKS를 적고 "JWT Authorization Grant"를 켠다 ② 클라이언트에 같은 이름의 스위치를 켜고 허용할 IdP를 고른다(속성 `oauth2.jwt.authorization.grant.enabled`, `oauth2.jwt.authorization.grant.idp`) ③ **사용자가 미리 그 IdP와 연결돼 있어야 한다.**

```http
POST /realms/saessak-facts/protocol/openid-connect/token
grant_type=urn:ietf:params:oauth:grant-type:jwt-bearer&assertion=eyJhbGciOi…&scope=fields.read
```

assertion은 `{"iss":"…/realms/saessak-facts-partner","sub":"<협력사의 사용자 ID>","aud":"http://localhost:8180/realms/saessak-facts","jti":…,"exp":…}` 꼴이다. `aud`는 하나뿐이어야 한다.

| 시험 | 응답 |
|---|---|
| 사용자가 연결돼 있지 않음 | `400 invalid_grant, "User not found"` |
| 연결한 뒤 | `200 {"expires_in":300,"refresh_expires_in":0,"scope":"fields.read email profile"}`. 토큰의 `jti`는 `trrtag:…`, `sid` 없음(세션을 만들지 않음) |
| 같은 assertion을 다시 | `400 invalid_grant, "Token reuse detected"` |
| 옛 방식(`token-exchange` + `subject_issuer`) | `400 invalid_request, "Parameter 'subject_issuer' is not supported for standard token exchange"` |

- 리프레시 토큰은 주지 않는다. assertion 수명은 기본 5분까지. `Link only`인 IdP로는 안 된다(26.8.3부터).
- 다른 발급자의 토큰으로 **클라이언트를** 인증하는 것(연합 클라이언트 인증, `client-auth-federated`)과는 다른 기능이다.

### H-4. 대리 로그인(impersonation)

- 기능 `impersonation`은 기본 켜짐. 필요한 권한은 `realm-management`의 `impersonation` 역할, 또는 FGAP v2의 Users `impersonate` / Groups `impersonate-members`.
- 콘솔: 사용자 상세 → Action → Impersonate. API: `POST /admin/realms/{realm}/users/{id}/impersonation`

```
200 {"redirect":"http://localhost:8180/realms/saessak-facts/account","sameRealm":false}
Set-Cookie: KEYCLOAK_IDENTITY=…, KEYCLOAK_SESSION=…      ← 브라우저가 그 사용자로 로그인된다
```

- 토큰을 바로 주지 않는다. 쿠키가 생기므로 이어서 앱의 로그인(인가 요청)을 하면 그 사용자의 토큰이 나온다.
- 그렇게 나온 액세스 토큰과 ID 토큰에는 **`act` 클레임이 붙는다**(26.8부터, 끌 수 없음).

```json
{"sub":"291cba19-…","preferred_username":"minji","act":{"sub":"631e9abe-…","preferred_username":"admin"}}
```

- 이벤트(저장을 켰을 때):
  - `IMPERSONATE` userId=minji, details `{"impersonator":"admin","impersonator_id":"631e9abe-…","impersonator_realm":"master"}`
  - 이어지는 `LOGIN`, `CODE_TO_TOKEN`에도 `impersonator`, `impersonator_id`가 붙는다(26.8부터).
- 이벤트 저장은 기본으로 꺼져 있다. 대리 로그인을 허용하려면 먼저 켜 둔다.
- 토큰 교환으로 남의 토큰을 만드는 것(`requested_subject`)은 옛 v1에만 있다. 새로 짜는 시스템에서는 쓰지 않는다.

### H-5. 위임(delegation, 미리보기)

- `--features=token-exchange-delegation,parameterized-scopes`. 사용자가 동의 화면에서 `delegation:client:<client_id>`(앱, AI 에이전트)나 `delegation:user:<관리자>`를 허락하면 토큰에 `may_act`가 붙고, 그 앱이 교환하면 `act`가 붙은 토큰을 받는다. 권한은 FGAP v2의 `delegate`(Users), `delegate-members`(Groups)로만 준다. 실습 서버에는 이 기능을 켜지 않았으므로 실행 확인은 하지 않았다.

### H-6. 외부 IdP의 토큰 꺼내기

- v1: `GET /realms/{realm}/broker/{alias}/token`(사용자에게 `broker` 클라이언트의 `read-token` 역할). v2는 POST이고 클라이언트 단위로 허용하며 기밀 클라이언트만 된다(`--features=identity-brokering-api:v2`).
- 매퍼로 외부 토큰을 우리 토큰에 담는 방법(`FEDERATED_ACCESS_TOKEN` 세션 노트)은 26.8.3에서 막혔다.


## I. 확장(SPI)과 화면

출처: [Server Developer Guide](https://www.keycloak.org/docs/latest/server_development/index.html), [Working with themes](https://www.keycloak.org/ui-customization/themes), 떠 있는 서버의 serverinfo, 26.8.4 태그의 소스. Maven 좌표는 2026-12-22에 repo1.maven.org에서 확인했다.

### I-1. Maven 좌표

| 좌표(`org.keycloak`) | 쓰임 |
|---|---|
| `keycloak-parent:26.8.4` (pom, import) | 판을 맞추는 BOM으로 쓴다. 문서의 예도 이것이다 |
| `keycloak-core` | 토큰, `org.keycloak.Config` 같은 공통 클래스 |
| `keycloak-server-spi` | 모델(`KeycloakSession`, `RealmModel`, `UserModel`)과 `UserLookupProvider`, `CredentialInputValidator`, `ConfiguredProvider`, `ThemeSelectorProvider` |
| `keycloak-server-spi-private` | 내부 SPI(`Authenticator`, `EventListenerProvider`, `RealmResourceProvider`, `SimpleHttp` 등) |
| `keycloak-services` | 기본 구현(`AbstractOIDCProtocolMapper` 등을 상속할 때) |
| `keycloak-model-storage` | User Storage의 뼈대(`UserStorageProvider`, `UserStorageProviderFactory`, `AbstractUserAdapter`) |
| `keycloak-model-jpa` | JPA 엔티티를 더할 때(`JpaEntityProvider`) |
| `org.keycloak.testframework:keycloak-test-framework-core:26.8.4` | 시험 도구. 26.6부터 정식, JUnit 6 |

- 옛 글과 예제에 자주 나오는 `keycloak-model-legacy`는 25.0.3이 마지막이다. 지금은 `keycloak-model-storage`를 쓴다.
- **전부 `provided`로 적는다.** 서버에 이미 있는 것을 JAR에 넣으면 충돌한다.
- `provided`는 이어서 딸려 오지 않는다. `keycloak-server-spi`와 `keycloak-server-spi-private` 둘만 적었더니 `org.keycloak.Config`와 `org.jboss.logging.Logger`를 찾지 못해 컴파일이 실패했다. `keycloak-core`와 `org.jboss.logging:jboss-logging`을 더하자 성공했다(실행 확인).

### I-2. Java 판

- 확장은 Java **17**로 컴파일하면 26.8의 어느 서버에서나 돈다(Keycloak 자신도 `maven.compiler.release=17`). 컨테이너 이미지의 실행 환경은 21이다. 27부터는 서버가 21 이상을 요구한다.

### I-3. 공개 SPI와 내부 SPI

- 서버가 "내부가 아니다"라고 답하는 SPI는 **여덟 개뿐이다**(serverinfo의 `internal=false`, 실행 확인): `storage`(User Storage), `themeResource`, `themeSelector`, `localeSelector`, `localeUpdater`, `hostname`, `componentFactory`, `x509cert-lookup`.
- **Authenticator, 필수 작업, 이벤트 리스너, 프로토콜 매퍼, 정책, IdP 공급자는 모두 내부 SPI다.** 문서에 예제가 있고 다들 쓰지만 판이 올라가면 예고 없이 바뀔 수 있다. 이벤트 장의 원문: "This is an internal SPI. While it was stable in the previous releases, any new release of Keycloak can change it without prior notice."
- 내부 SPI를 구현한 JAR를 넣으면 시작할 때 경고가 찍힌다: `KC-SERVICES0047: <id> (<클래스>) is implementing the internal SPI <spi>. This SPI is internal and may change without notice`. 고장이 아니다.
- 그래서 확장에는 판마다 돌릴 시험이 함께 있어야 한다.

### I-4. 가장 작은 확장

파일 셋이면 된다(`import` 줄은 뺐다). 아래 코드는 26.8.4 좌표로 **컴파일과 JAR 만들기까지 실행 확인**했다(3.7KB). 서버에 넣어 로그가 찍히는 것은 **미확인**이다(공용 서버를 다시 시작할 수 없었다).

```java
package example.saessak;

public class LoginLogger implements EventListenerProvider {
    private static final Logger LOG = Logger.getLogger(LoginLogger.class);
    @Override public void onEvent(Event e) {
        LOG.infof("event %s user=%s client=%s", e.getType(), e.getUserId(), e.getClientId());
    }
    @Override public void onEvent(AdminEvent e, boolean includeRepresentation) {
        LOG.infof("admin %s %s", e.getOperationType(), e.getResourcePath());
    }
    @Override public void close() { }
}
```

```java
public class LoginLoggerFactory implements EventListenerProviderFactory {
    @Override public String getId() { return "login-logger"; }
    @Override public EventListenerProvider create(KeycloakSession session) { return new LoginLogger(); }
    @Override public void init(Config.Scope config) { }
    @Override public void postInit(KeycloakSessionFactory factory) { }
    @Override public void close() { }
}
```

```
# src/main/resources/META-INF/services/org.keycloak.events.EventListenerProviderFactory
example.saessak.LoginLoggerFactory
```

- Factory는 서버에 하나만 있고 Provider는 요청마다 새로 만든다. 상태는 Factory에, 가벼운 일은 Provider에 둔다.
- 배포: JAR를 `providers/`에 복사하고 `kc.sh build`(또는 최적화하지 않은 `start`가 알아서 build). 이벤트 리스너는 이어서 Realm의 Events 설정에서 골라야 돈다. `getResourcePath()`는 Realm 자체를 고친 이벤트에서 비어 있을 수 있다(실행 확인).
- JAR를 지운 뒤 `NoSuchFileException`이 나면 `./kc.sh -Dquarkus.launch.rebuild=true --help`를 한 번 돌리라고 문서가 안내한다.
- **클래스로더가 하나뿐이고 샌드박스가 없다.** `providers/`의 JAR는 내장 라이브러리보다 먼저 읽힌다. 서버와 다른 확장이 쓰는 라이브러리를 겹쳐 넣지 않고, JAR 안에 `application.properties`를 넣지 않는다. 확장은 DB 비밀번호를 비롯한 서버의 모든 것에 닿을 수 있으므로 믿는 것만 넣는다([configuration-provider](https://www.keycloak.org/server/configuration-provider)).
- 설정값: `--spi-events-listener--login-logger--<속성>=값` → `init`의 `config.get("<속성>")`. **SPI, 공급자, 속성 사이는 이중 줄표다**(외줄표는 26.3부터 폐기 예고).
- 이름은 모두 소문자와 줄표로 적는다. SPI `connectionsHttpClient`의 `connectionPoolSize`는 `--spi-connections-http-client--default--connection-pool-size=10`이 된다.
- 끄기 `--spi-<spi>--<provider>--enabled=false`, 하나만 쓰는 SPI에서 고르기 `--spi-<spi>--provider=<id>`, 기본값 고르기 `--spi-<spi>--provider-default=<id>`. **이 셋은 build 옵션이다.** 나머지 속성은 실행할 때 준다.
- 같은 ID의 공급자가 둘이면 `order()`가 큰 쪽이 이긴다. 내장 공급자를 바꿔 끼울 때 쓴다. 다른 공급자가 먼저 준비돼야 하면 `dependsOn()`(26.1부터).
- 콘솔에 설정 칸을 보여 주려면 `ConfiguredProvider`의 `getConfigProperties()`, 저장할 때 검사는 `validateConfiguration`.

### I-5. `quarkus-extension`은 확장 방법이 아니다

- 직접 만든 Quarkus 확장을 Keycloak에 얹는 방법은 문서에 없다. 저장소에서 `quarkus-extension-maven-plugin`이 나오는 곳은 Keycloak 배포판 자신을 만드는 `quarkus/runtime/pom.xml`뿐이다(소스 검색으로 확인).
- `conf/quarkus.properties`로 Quarkus 속성을 바로 적는 것은 지원하지 않는 방법이고, 배포판에 들어 있는 확장의 속성만 듣는다([configuration](https://www.keycloak.org/server/configuration)).
- 새 REST 주소를 더하는 공식 방법은 `RealmResourceProvider`(주소는 `/realms/{realm}/<공급자 ID>`)이고 내부 SPI다. 비동기 REST(`CompletionStage`를 돌려주는 메서드)는 쓰지 말라고 안내한다(26.7).

### I-6. 26.x에서 확장 코드가 고쳐야 했던 것

| 판 | 바뀐 것 |
|---|---|
| 26.4 | `SimpleHttp`가 `org.keycloak.http.simple`로 옮겨졌다. 추가 데이터소스는 `db-kind-<이름>` 옵션으로 정의한다 |
| 26.5 | `UserCredentialManager`를 직접 만들지 않고 `session.users().getUserCredentialManager(user)`를 쓴다. IdP 쪽에 `UserAuthenticationIdentityProvider`가 생겼다 |
| 26.6 | Infinispan 16. 세션의 트랜잭션은 한 번만 시작할 수 있다(26.6.3) |
| 26.8 | JPA 기본 단위의 이름이 `<default>`로 바뀌었다. Hibernate 2차 캐시가 꺼졌다(26.8.4) |
| 26.8.3 | 이미 고른 사용자를 `setAuthenticatedUser`로 바꾸면 예외가 난다. 흐름을 다시 시작하려면 `AuthenticationFlowContext.resetFlow()` |
| 27(예고) | 폐기 예고된 클래스와 메서드 제거, Jackson 3, Hibernate ORM 8, `persistence.xml` 지원 종료 |

### I-7. JavaScript 확장

- `scripts` 기능(미리보기)을 켜야 한다. 스크립트 셋(인증 실행, 권한 정책, OIDC/SAML 매퍼)을 `META-INF/keycloak-scripts.json`과 함께 JAR로 묶어 `providers/`에 넣는다. 관리 콘솔에서 코드를 써 넣는 방식은 없다.
- 26.6부터는 **JavaScript 권한 정책도 이 기능을 켜야** 배포된다.

### I-8. 테마의 부모 이름

테마의 종류는 다섯이다: Login, Account, Admin, Email, Welcome.

| 종류 | 기본 테마 | 부모와 바탕 |
|---|---|---|
| login | **`keycloak.v2`** | parent=`base`, PatternFly 5, `darkMode=true` |
| login(옛 것) | `keycloak` | parent=`base`, PatternFly 3과 4. 폐기 예고(`login:v1`) |
| account | **`keycloak.v3`** | React 앱(`account:v3`) |
| admin | `keycloak.v2` | React 앱(`admin:v2`) |
| email | `keycloak` | parent=`base` |
| welcome | `keycloak` | Realm 설정이 아니라 `--spi-theme--welcome-theme=<이름>`으로 바꾼다 |

- `base`는 상속만 하는 테마라 콘솔의 목록에 나오지 않는다(26.6부터).
- 한국어(`ko`) 문구는 login, account, admin, email에 모두 들어 있다(serverinfo, 실행 확인). Realm settings → Localization에서 국제화를 켜고 언어를 고른다.

### I-9. 로그인 테마 만들기

```
themes/saessak/login/
  theme.properties
  resources/css/saessak.css
  resources/img/logo.svg
  messages/messages_ko.properties
  login.ftl                  ← 꼭 필요할 때만
```

```properties
parent=keycloak.v2
import=common/keycloak
styles=css/styles.css css/saessak.css
```

- **CSS 파일 이름을 `styles.css`로 짓지 않는다.** 부모 `keycloak.v2`의 CSS가 `css/styles.css`다. 같은 경로의 파일은 자식 것이 먼저 나가므로([SRC `DefaultThemeManager.java`](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/theme/DefaultThemeManager.java)의 `getResourceAsStream`) 부모의 모양이 통째로 사라진다. 문서의 예(`styles=css/login.css css/styles.css`)는 부모가 옛 `keycloak`일 때의 이름이다.
- `styles`를 적으면 부모의 값을 덮어쓴다. 부모의 CSS도 쓰려면 목록 앞에 함께 적는다.
- 덮어쓸 수 있는 화면: `keycloak.v2`에는 `login.ftl`, `login-username.ftl`, `login-password.ftl`, `login-otp.ftl`, `register.ftl`, `select-authenticator.ftl`, `social-providers.ftl`, `terms.ftl`, `webauthn-authenticate.ftl`, `template.ftl`, `footer.ftl` 등이 있고, 없는 것(`error.ftl`, `info.ftl`, `logout-confirm.ftl`, `select-organization.ftl` 등)은 `base`에서 온다.
- 바닥글만 바꾸려면 `footer.ftl` 하나, 직접 더한 IdP의 아이콘은 `theme.properties`에 `kcLogoIdP-<alias>=…`.
- `theme.properties`의 키: `parent`, `import`, `abstract`, `common`, `styles`, `stylesCommon`, `scripts`, `favicons`, `locales`, `contentHashPattern`, `darkMode`. CSS와 스크립트마다 `media`, `integrity`, `defer`를 붙이는 점 표기(`scripts.analytics.integrity=…`)도 된다. 값 안에서 `${env.이름:기본값}`을 쓸 수 있다.
- 개발할 때 캐시 끄기: `--spi-theme--static-max-age=-1 --spi-theme--cache-themes=false --spi-theme--cache-templates=false`. `start-dev`는 처음부터 꺼져 있다. 그래도 옛 파일이 나오면 `data/tmp/kc-gzip-cache`를 지운다.
- 운영 배포는 JAR로 한다. `META-INF/keycloak-themes.json`에 `{"themes":[{"name":"saessak","types":["login","email"]}]}`를 적고 파일은 `theme/saessak/login/…` 아래에 둔 뒤 `providers/`에 넣고 다시 시작한다.
- FreeMarker 템플릿은 서버에서 코드를 실행할 수 있다. 출처를 믿는 테마만 넣으라고 문서가 경고한다.
- 26.5부터 문구(message)에 HTML을 쓸 수 없다. 예외는 `termsText`뿐이다.
- 템플릿을 덮어쓴 테마는 판이 오를 때마다 원본과 견줘야 한다. 27에서는 PatternFly 6으로 바뀌어 깨진다고 예고됐다. **CSS와 문구만 바꾸는 쪽이 오래 간다.**
- 실제로 이 테마를 입혀 본 것은 아니다(**미확인**: 화면 모습. 파일 이름과 규칙은 문서와 소스로 확인).

### I-10. 더 쉬운 길 둘

- **Quick Theme**(실험, `--features=quick-theme`): 관리 콘솔에서 로고와 색을 골라 미리 보고 "Download theme JAR"로 받는다. 받은 JAR를 사람이 직접 `providers/`에 넣고 다시 시작한다. 콘솔에서 바로 적용되지는 않는다([안내](https://www.keycloak.org/ui-customization/quick-theme)).
- **문구만 바꾸기**: Realm settings → Localization → Realm overrides. 테마를 만들지 않고 언어별로 문구를 덮어쓴다. Realm의 값이 테마의 문구보다 우선한다([Localization](https://www.keycloak.org/ui-customization/localization)).
- 어두운 화면은 Realm settings → Themes의 "Dark mode"로 끈다.

### I-11. 메일 테마

- 자리: `email/html/*.ftl`, `email/text/*.ftl`, `email/messages/messages_ko.properties`. 메일마다 문구가 셋이다. 비밀번호 재설정이라면 `passwordResetSubject`, `passwordResetBody`, `passwordResetBodyHtml`.
- 템플릿 이름(소스 확인): `email-verification`, `email-verification-with-code`, `email-update-confirmation`, `password-reset`, `executeActions`, `identity-provider-link`, `org-invite`, `workflow-notification`, `verifiable-credential-offer`, `email-test`, `event-login_error`, `event-update_credential`, `event-remove_credential`, `event-user_disabled_by_temporary_lockout`, `event-user_disabled_by_permanent_lockout`, `event-update_password`, `event-update_totp`, `event-remove_totp`. HTML 메일의 껍데기는 `html/template.ftl`.
- 그림은 전체 주소가 필요하다. 템플릿에서 `${url.resourcesUrl}/img/logo.png`를 쓴다(`resourcesPath`는 상대 경로라 메일에서 깨진다).

### I-12. 콘솔을 직접 만들기

- React 패키지 `@keycloak/keycloak-account-ui`, `@keycloak/keycloak-admin-ui`(둘 다 26.8.4)로 계정 콘솔과 관리 콘솔을 다시 짤 수 있다([Creating your own console](https://www.keycloak.org/ui-customization/creating-your-own-console)).


## J. 운영

### J-1. Operator 설치 ([Installing the Operator](https://www.keycloak.org/operator/installation))

- kubectl(26.7부터 kustomize)

```bash
kubectl create namespace keycloak
kubectl apply -k 'github.com/keycloak/keycloak-k8s-resources/kubernetes?ref=26.8.4'
```

- OLM: `fast` 채널. **자동 업그레이드를 켜 두면 Operator와 함께 Keycloak까지 올라간다.** 문서가 `installPlanApproval: Manual`을 강하게 권한다.
- Helm 차트(`oci://quay.io/keycloak/keycloak-operator-helm`)는 실험(26.8). 클러스터 전체를 맡는 설치(`cluster-wide`)는 미리보기(26.7).
- Operator가 하지 않는 일: DB를 만들거나 관리하지 않는다. 기본 Ingress는 관리 주소(`/admin`)를 막지 않는다. `hostname.admin`용 Ingress를 따로 만들어 주지 않는다.
- 기본으로 해 주는 일: NetworkPolicy(26.2부터 기본), CRD가 있으면 ServiceMonitor(26.4), Pod를 노드와 가용 영역에 흩는 `topologySpreadConstraints`, 메모리 요청 1700MiB와 한도 2GiB.
- 실제로 배포해 보지는 않았다. 아래 필드는 `keycloak-k8s-resources` 26.8.4 태그의 CRD 파일에서 뽑았다(**미확인**: 실제 배포 동작).

### J-2. CRD (26.8.4)

| 종류 | apiVersion | 상태 |
|---|---|---|
| `Keycloak`, `KeycloakRealmImport` | **`k8s.keycloak.org/v2beta1`** | `v2alpha1`은 폐기 예고(26.6)이지만 아직 받는다 |
| `KeycloakOIDCClient`, `KeycloakSAMLClient` | `k8s.keycloak.org/v2alpha1` | 미리보기(26.8). `client-admin-api:v2` 기능이 필요 |

```yaml
apiVersion: k8s.keycloak.org/v2beta1
kind: Keycloak
metadata:
  name: saessak-kc
spec:
  instances: 2
  image: registry.example/keycloak:26.8.4
  startOptimized: true
  db:
    vendor: postgres
    host: postgres-db
    usernameSecret: { name: keycloak-db-secret, key: username }
    passwordSecret: { name: keycloak-db-secret, key: password }
  http:
    tlsSecret: example-tls-secret
  hostname:
    hostname: https://auth.saessak.example
  proxy:
    headers: xforwarded
  update:
    strategy: Auto
```

- `Keycloak`의 `spec` 필드 전체: `additionalOptions`, `admin.tlsSecret`, `automountServiceAccountToken`, `bootstrapAdmin`(user, service), `cache.configMapFile`, `db`(vendor, host, port, database, schema, url, usernameSecret, passwordSecret, poolInitialSize, poolMinSize, poolMaxSize), `env`, `features`(enabled, disabled), `hostname`(hostname, admin, strict, backchannelDynamic, 옛 이름 adminUrl과 strictBackchannel), `http`(httpEnabled, httpPort, httpsPort, tlsSecret, serviceName, serviceHttpPort, serviceHttpsPort, annotations, labels), `httpManagement.port`, `image`, `imagePullSecrets`, `import.scheduling`, `ingress`(enabled, className, tlsSecret, annotations, labels), `instances`, `livenessProbe`와 `readinessProbe`와 `startupProbe`(periodSeconds, failureThreshold), `networkPolicy`(enabled, http, https, management), `proxy.headers`, `resources`, `scheduling`(affinity, tolerations, priorityClassName, topologySpreadConstraints), `serviceMonitor`(enabled, interval, scrapeTimeout, annotations, labels), `startOptimized`, `telemetry`, `tracing`, `transaction.xaEnabled`, `truststores`, `unsupported.podTemplate`, `update`(strategy, revision, labels, scheduling).
- 필드가 없는 옵션은 `additionalOptions`에 이름과 값(또는 Secret)으로 적는다.
- `KeycloakRealmImport`: `keycloakCRName`, `realm`, `placeholders`(Secret 값을 `${이름}`에), `resources`, `labels`. **새 Realm을 만들 뿐이다.** 같은 이름이 있으면 덮지 않고, CR을 고치거나 지워도 Realm은 그대로다. 끝나면 CR을 지운다. 설정을 계속 맞추는 도구가 아니다.
- 옛 `keycloak-realm-operator` 프로젝트는 지원 종료(26.8).

### J-3. 업데이트 전략 ([Avoiding downtime with rolling updates](https://www.keycloak.org/operator/rolling-updates))

| `spec.update.strategy` | 이미지가 바뀌면 | 언제 쓰나 |
|---|---|---|
| `RecreateOnImageChange`(**기본**) | **모두 내리고 새로 올린다**(서비스 중단) | 아무것도 정하지 않았을 때 |
| `Auto` | Job으로 호환 여부를 재고, 되면 하나씩 바꾸고 안 되면 모두 내린다 | 패치 판을 멈추지 않고 올리고 싶을 때 |
| `Explicit` | `revision`이 그대로면 하나씩, 바뀌면 모두 내린다 | 사람이 직접 판단할 때 |

- 이미지가 그대로인 설정 변경은 기본 전략에서도 하나씩 바꾼다.
- 어떤 방식이 쓰였는지는 CR의 상태 조건 `RecreateUpdateUsed`에 남는다.

### J-4. 멈추지 않는 업데이트의 범위 ([update-compatibility](https://www.keycloak.org/server/update-compatibility))

- **같은 `major.minor` 안의 패치 판만** 된다(26.6부터 정식). 마이너와 메이저는 모두 내렸다가 올린다.
- 예외가 있다. **26.8.2로 올리는 것은 26.8.x 안이어도 롤링을 지원하지 않는다**(A-10). 패치라도 업그레이드 안내를 먼저 읽는다.
- 노드가 둘 이상이어야 한다.

```bash
kc.sh update-compatibility metadata --file=/path/meta.json   # 옛 판, 옛 설정으로
kc.sh update-compatibility check    --file=/path/meta.json   # 새 판, 새 설정으로
```

- 판단은 종료 코드로만 한다: 0 가능, 1 예기치 못한 오류, 2 옵션 오류, 3 불가능, 4 `rolling-updates` 기능이 꺼짐.
- 하나씩 바꿀 수 없는 설정 변경: 기능 `login-failures`, `multi-site`, `stateless`, `clusterless`, `persistent-user-sessions` 켜고 끄기, 옵션 `cache`, `cache-config-file`, `cache-stack`, `cache-embedded-mtls-enabled`, `cache-remote-host`, `cache-remote-port`, `db`, `db-schema`, `db-url-host`, `db-url-port`, `db-url-database`.
- **불일치**: 이 가이드의 첫 문단은 아직 "지금은 같은 판끼리만 가능하다"고 쓰고 26.2.0에서 26.2.1이 안 되는 예를 싣지만, 뒤쪽 절과 [RN 26.6]과 Operator 가이드는 패치 판을 지원한다고 쓴다. 뒤가 새 내용이다. `kc.sh --help`도 이 명령에 아직 `[Preview]`라고 적는다(실행 확인).

### J-5. 업그레이드와 DB 이전 ([Upgrading Guide](https://www.keycloak.org/docs/latest/upgrading/index.html))

- 시작할 때 스키마를 스스로 올린다. 직접 하려면 `--spi-connections-jpa--quarkus--migration-strategy=manual`로 `keycloak-database-update.sql`을 받아 돌린다.
- **되돌리는 기능은 없다.** 옛 판의 서버를 다시 설치하고 DB 백업을 복원하는 것이 유일한 방법이다. 그래서 올리기 전 백업이 필수다.
- 30만 줄이 넘는 테이블의 인덱스는 이전할 때 만들지 않고, 시작한 뒤에 서비스를 멈추지 않는 방식으로 만든다(26.8. 끄기 `--spi-connections-jpa--quarkus--auto-create-missing-indexes=false`).
- 스키마 이전에 주는 시간은 `transaction-setup-timeout`(30분).
- `dev-file`(H2)로 쌓은 데이터의 이전은 지원하지 않는다.

### J-6. 지원 정책 ([RELEASES.md](https://github.com/keycloak/keycloak/blob/26.8.4/RELEASES.md))

- 마이너는 1년에 네 번쯤, 메이저는 2~3년에 한 번. (옛 글의 "메이저가 1년에 한두 번"은 25까지의 이야기다.)
- **고쳐 주는 것은 최신 마이너뿐이다.** 새 마이너가 나오면 앞 마이너의 지원은 끝난다. 새 메이저가 나오면 앞 메이저의 마지막 마이너를 6개월 더 돌본다. 26.8은 2027-09-30까지([27 예고 글]).
- 같은 문서가 "중요한 고장과 보안 수정은 어느 판에서든 깨지는 변경을 가져올 수 있다"고 적는다. 패치도 업그레이드 안내를 읽고 시험한 뒤 올린다.
- 클라이언트 라이브러리는 서버와 따로 나온다(K절).
- **Red Hat build of Keycloak**([수명 정책](https://access.redhat.com/support/policy/updates/red_hat_build_of_keycloak_notes)): 짝수 마이너(26.0, 26.2, 26.4 …)만 제품으로 낸다. 약 6개월마다 나오고 다음다음 마이너가 나올 때까지(약 12개월) 지원한다. 메이저는 26.x가 최소 2년, 27.x부터 3년. [26.6 문서](https://docs.redhat.com/en/documentation/red_hat_build_of_keycloak/26.6/html/release_notes/index)가 있다. 26.6의 정확한 출시일은 **미확인**.

### J-7. 크기 정하기 ([Concepts for sizing CPU and memory](https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing))

| 항목 | 공식 수치 |
|---|---|
| Pod 하나의 기본 메모리 | 1250MB(Realm 캐시와 세션 1만 개 포함) |
| 메모리 한도 | (1250 − 300) ÷ 0.7 ≈ 1360MB. 힙이 한도의 70%, 힙 밖이 약 300MB |
| 비밀번호 로그인 | vCPU 1개에 초당 15회(초당 300회까지 시험) |
| client credentials | vCPU 1개에 초당 120회(초당 2,000회까지 시험) |
| 토큰 갱신 | vCPU 1개에 초당 120회(초당 435회까지 시험) |
| CPU 여유 | 계산한 값의 150%를 더 둔다 |
| DB | 로그인, 로그아웃, 갱신을 합쳐 초당 100회에 쓰기 1,400 IOPS와 0.35~0.7 vCPU |
| 캐시 | 동시에 쓰는 클라이언트가 2,500개를 넘으면 `users`는 그 수의 2배, `realms`는 4배로 |

- 공식 예: 로그인 45/s + client credentials 360/s + 갱신 360/s = 9 vCPU. Pod 3개면 하나에 요청 3 vCPU, 한도 7.5 vCPU, 메모리 1250/1360MB.
- CPU의 대부분은 **비밀번호 해시**가 쓴다. 소셜 로그인이나 Passkey가 많으면 계산이 달라진다.
- 시험 환경: 사용자 100만, 클라이언트 2만, Argon2 기본값, Aurora PostgreSQL, OpenJDK 21. 자기 부하로 다시 재라고 못 박는다.
- **불일치**: 이 문서의 1250/1360MB와 Operator의 기본값(요청 1700MiB, 한도 2GiB)이 다르다. 처음에는 Operator의 값으로 두고 재서 줄인다.

### J-8. 헬스 체크 ([health](https://www.keycloak.org/observability/health))

- build 옵션 `health-enabled`(기본 false). 관리 포트 9000의 `/health/started`, `/health/live`, `/health/ready`, `/health`. 정상 200, 아니면 503.
- 지금 응답에 나온 검사: `Graceful Shutdown`, `Keycloak Initialized`, `Keycloak database connections async health check`(실행 확인). DB 검사는 지표도 켜야 나온다. 클러스터로 띄우면 `Keycloak cluster health check`가 더해진다.
- 켜면 초기화가 끝나기 전에 포트가 먼저 열린다(26.6). 로드밸런서는 포트가 아니라 `/health/ready`를 본다.
- `ready`가 실패했다고 컨테이너를 다시 시작하지 않는다. DB가 잠깐 끊긴 것일 수 있다. 다시 시작할지는 `live`로 정한다.
- 종료: `shutdown-delay`(1초, 준비 단계)와 `shutdown-timeout`(10초). 준비 단계에 들어가면 `ready`가 내려간다.

### J-9. 지표 ([metrics](https://www.keycloak.org/observability/configuration-metrics))

- build 옵션 `metrics-enabled`(기본 false). 관리 포트의 `/metrics`, OpenMetrics 형식.

| 볼 것 | 26.8.4의 실제 이름(실행 확인) |
|---|---|
| HTTP | `http_server_requests_seconds_{count,sum,max}`, `http_server_active_requests`, `http_server_active_connections`. 구간별 개수(`_bucket`)는 `http-metrics-slos=5,10,25,50,250,500,…`나 `http-metrics-histograms-enabled=true`를 켜야 나온다 |
| DB 풀 | `agroal_active_count`, `agroal_available_count`, `agroal_awaiting_count`, `agroal_max_used_count`, `agroal_blocking_time_{average,max,total}_milliseconds` |
| 비밀번호 해시 | `keycloak_credentials_password_hashing_validations_total` |
| 만료 세션 정리 | `keycloak_session_expiration_task_seconds_{count,sum,max,bucket}` |
| 캐시 | `vendor_*`(Infinispan), `cache_*` |
| JVM | `jvm_memory_*`, `jvm_gc_*`, `jvm_threads_*` |
| 사용자 이벤트 | `keycloak_user_events_total` |

- 사용자 이벤트 지표는 **따로 켜야 한다**: build 옵션 `event-metrics-user-enabled=true`([event-metrics](https://www.keycloak.org/observability/event-metrics)). 꼬리표는 `event`, `error`(성공이면 빈 문자열), `realm`이고 `idp`, `clientId`를 더할 수 있다(`event-metrics-user-tags`, 고유 값 1만 개까지). 문서의 예: `keycloak_user_events_total{client_id="…",error="invalid_user_credentials",event="login",idp="",realm="master"} 1.0`
- 옛 글과 대시보드에 나오는 `keycloak_logins_total`, `keycloak_failed_login_attempts_total`은 서버에 없는 이름이다(26.8.4의 `/metrics`와 저장소에서 찾지 못했다. 예전의 외부 확장이 만들던 이름). 로그인 실패는 `sum(rate(keycloak_user_events_total{event="login",error!=""}[5m])) by (realm)`로 본다.
- 공식 예의 목표: 가용성 월 99.9%, 인증 요청의 95%가 250ms 미만, 서버 탓 오류 0.1% 미만([SLI 안내](https://www.keycloak.org/observability/keycloak-service-level-indicators)). 정해진 기준이 아니라 예시라고 적혀 있다.
- Grafana 대시보드를 공식으로 준다([안내](https://www.keycloak.org/observability/grafana-dashboards)).

### J-10. 이벤트 (새 Realm을 만들어 실행 확인)

- 사용자 이벤트와 관리 이벤트의 DB 저장은 **둘 다 꺼져 있다**. 리스너는 `jboss-logging` 하나. 보존 기간도 정해져 있지 않다. **켜기만 하고 기간을 안 정하면 계속 쌓인다.**
- 보존 기간: 사용자 이벤트는 Realm의 `eventsExpiration`(초), 관리 이벤트는 Realm 속성 `adminEventsExpiration`(초, [SRC `EventsTab.tsx`](https://github.com/keycloak/keycloak/blob/26.8.4/js/apps/admin-ui/src/realm-settings/event-config/EventsTab.tsx)).
- 이벤트 종류는 132개, 저장을 켰을 때 기본으로 저장하는 것은 102개다. **`REFRESH_TOKEN`, `INTROSPECT_TOKEN`, `USER_INFO_REQUEST`, `PUSHED_AUTHORIZATION_REQUEST`, `USER_SESSION_DELETED`는 기본 목록에 없다.** 필요하면 직접 고른다.
- 저장을 꺼도 오류 이벤트는 서버 로그에 남는다: `WARN [org.keycloak.events] type="LOGIN_ERROR", realmName="…", clientId="farm-web", ipAddress="…", error="invalid_user_credentials"`. 성공 이벤트는 DEBUG라 보이지 않는다. 보려면 `--spi-events-listener--jboss-logging--success-level=info`.
- 내장 리스너 셋: `jboss-logging`, `email`(확인된 메일에만 보낸다), `workflow-event-listener`.
- 관리 이벤트의 "Include representation"을 켜면 바뀐 내용 전체가 들어가 DB가 빨리 커진다.

### J-11. 로그와 추적 (기본값은 `start --help-all`, 실행 확인)

| 무엇 | 옵션과 기본값 |
|---|---|
| 어디로 | `log=console`. `file`, `syslog`를 쉼표로 더한다 |
| 수준 | `log-level=info`. `log-level=info,org.keycloak.events:debug`처럼, 또는 `log-level-org.keycloak.events=debug` |
| JSON | `log-console-output=json`, 형식 `log-console-json-format=ecs`(26.2) |
| 파일 | `data/log/keycloak.log`, 10M마다 돌리고 5개 보관, 시작할 때도 돌림 |
| 비동기 | `log-async=false` |
| 어느 Realm의 로그인가(MDC) | build 옵션 `log-mdc-enabled=false`. 켜면 `kc.realmName`, `kc.clientId`, `kc.org`, `kc.sessionId`, `kc.authenticationSessionId`, `kc.authenticationTabId`가 붙는다. `userId`와 `ipAddress`는 고를 수 있지만 기본이 아니다. **불일치**: 도움말은 아직 "preview feature"라 쓰지만 기능은 26.5부터 정식 |
| HTTP 접근 로그 | `http-access-log-enabled=false`. 켜면 콘솔에 `common` 꼴로. 모양은 `http-access-log-pattern`(`common`, `combined`, `long`, 또는 직접 쓴 것), 빼기 `http-access-log-exclude=<정규식>`, 전용 파일 `http-access-log-file-enabled`(26.6, 매일 돌림). Authorization 헤더와 Keycloak 쿠키는 언제나 가린다 |
| 추적 | build 옵션 `tracing-enabled=false`. 보낼 곳 `tracing-endpoint`(기본 `http://localhost:4317`, gRPC), `tracing-sampler-type=traceidratio`, `tracing-sampler-ratio=1.0`, JDBC와 Infinispan 추적은 켜져 있다 |
| 로그와 지표를 OpenTelemetry로 | `telemetry-logs-enabled`(미리보기), `telemetry-metrics-enabled`(실험) |

- `tracing-sampler-ratio`가 1.0이면 모든 요청을 추적한다. [tracing 가이드](https://www.keycloak.org/observability/tracing)는 운영에서는 더 작은 값을 쓰라고 경고한다(0.1이면 10%).

### J-12. 백업, 내보내기, 가져오기 ([importExport](https://www.keycloak.org/server/importExport))

- **백업은 DB로 한다.** 내보내기를 백업으로 쓰는 데는 한계가 있다고 문서가 첫머리에 적는다: 모든 노드를 끄지 않으면 앞뒤가 맞는다는 보장이 없고, 이벤트, 세션, Workflow 상태, 폐기한 토큰은 들어 있지 않다.

| | `export` | `import` | `start --import-realm` | 콘솔의 Partial export |
|---|---|---|---|---|
| 서버 | 모든 노드를 끄기를 권한다 | 덮어쓰기라면 **반드시 끈다** | 켜면서 | 켠 채로 |
| 사용자 | 들어감(기본은 50명씩 나눈 파일) | 들어감 | 들어감 | **들어가지 않음** |
| 비밀 값 | **들어감**(클라이언트 비밀, 비밀번호 해시, **Realm의 서명 개인 키**. [SRC `ExportUtils.java`](https://github.com/keycloak/keycloak/blob/26.8.4/model/storage-private/src/main/java/org/keycloak/exportimport/util/ExportUtils.java)). Git에 올리지 않는다 | | | `**********`로 가림 |
| 이미 있는 것 | | `--override` 기본값 true: Realm을 덮는다 | Realm이 있으면 건너뛴다 | 짝이 되는 Partial import에서 실패, 건너뛰기, 덮기 가운데 고른다 |

- `export` 옵션: `--dir`나 `--file`, `--realm`(없으면 전부), `--users different_files|skip|realm_file|same_file`(기본 `different_files`), `--users-per-file 50`. 사용자가 5만 명을 넘으면 `--dir`로.
- **`import`는 옵션을 빼면 덮는다.** `--override`의 기본값이 true라 같은 이름의 Realm을 파일의 내용으로 바꾼다. 있는 것을 지키려면 `--override false`를 꼭 적는다.
- 파일 이름은 정해져 있다: `<realm>-realm.json`, `<realm>-users-<번호>.json`. 이름이 다르면 사용자를 읽지 않는다.
- `--import-realm`은 `data/import`의 `.json`만 읽는다(하위 폴더는 보지 않음).
- Realm JSON 안에서 `${환경변수}`를 쓸 수 있다. 어떤 환경 변수든 읽히므로 남이 준 JSON을 조심한다.
- 돌고 있는 서버와 같은 자리에서 `export`를 부르면 포트가 부딪치거나 최적화 결과가 바뀔 수 있다. 다른 컨테이너에서 같은 DB로 부르고 다시 내린다.
- 실제로 내보내고 가져와 보지는 않았다(**미확인**: 실행 화면과 걸리는 시간). PostgreSQL을 쿠버네티스에서 돌린다면 CloudNativePG 백업과 복구 안내가 있다([single-cluster/deploy-cnpg-recovery](https://www.keycloak.org/high-availability/single-cluster/deploy-cnpg-recovery)).


## K. 자동화와 관리 API

### K-1. Admin REST API를 부르려면 세 가지가 모두 필요하다 (실행 확인)

1. **역할**: 서비스 계정에 `realm-management` 클라이언트의 역할(예: `view-users`)
2. **스코프**: 그 클라이언트에 내장 스코프 **`kc-admin-api`**. 토큰의 `aud`에 `https://<호스트>/admin/realms/<realm>`을, `scope`에 `kc-admin-api`를 넣는다. **26.8.2부터 필수다**
3. 토큰을 받은 사용자가 그 역할을 **실제로** 갖고 있어야 한다. 매퍼로 토큰에만 넣은 관리 역할은 통하지 않는다(26.6.5, 26.7.1부터)

| 서비스 계정의 상태 | 토큰의 `aud` | `GET /admin/realms/saessak-facts/users` |
|---|---|---|
| `view-users`만 줌 | `["realm-management","account"]` | **401** `{"error":"HTTP 401 Unauthorized"}` |
| `kc-admin-api`를 선택 스코프로 붙이고 요청에 안 적음 | 같음 | 401 |
| 선택 스코프로 붙이고 `scope=kc-admin-api` | `http://localhost:8180/admin/realms/saessak-facts`가 더해짐 | 200 |
| 기본 스코프로 붙임 | 더해짐 | 200 |
| 스코프는 있는데 역할이 없는 자원을 부름 | 더해짐 | **403** `{"error":"HTTP 403 Forbidden"}` |

- 401이면 스코프를, 403이면 역할을 본다. 401 응답에는 까닭이 적혀 있지 않다.
- 함정: 이미 선택 스코프인 것을 `PUT …/default-client-scopes/{id}`로 옮기면 204가 나오는데 **바뀌지 않는다**. 먼저 `DELETE …/optional-client-scopes/{id}`를 부른다(실행 확인).
- `aud`는 서버에 설정된 주소(hostname)로 만든다. 노드마다 주소가 다르게 잡히면 어긋난다.
- `admin-cli`와 `security-admin-console`에는 처음부터 붙어 있어 `kcadm.sh`와 콘솔은 그대로 된다. master의 `admin-cli` 토큰은 `aud`가 `…/admin/realms/master`이고 다른 Realm도 관리한다(실행 확인).
- 끄는 옵션 `--spi-admin--audience-check-enabled=false`는 권하지 않는다.
- 출처: [Accessing the Admin REST API with your own clients](https://www.keycloak.org/docs/latest/server_admin/index.html#_admin_api_audience), [UP 26.8.2]. **불일치**: Server Developer Guide의 "Authenticating with a service account" 예제에는 이 스코프 이야기가 아직 없다. 그대로 따라 하면 401이다.

### K-2. 관리자의 종류와 역할

| 종류 | 어떻게 만드나 | 할 수 있는 일 |
|---|---|---|
| 서버 관리자 | master Realm의 `admin` 역할 | 모든 Realm |
| Realm 관리자 | 그 Realm의 `realm-management` → `realm-admin` | 그 Realm 전부 |
| 맡은 것만 하는 관리자 | `realm-management`의 개별 역할, 또는 FGAP v2 | 정한 만큼 |

- `realm-management`의 역할 22개: `realm-admin`, `create-client`, `impersonation`, `manage-`와 `view-`가 각각 authorization, clients, events, identity-providers, organizations, realm, users, `query-`가 clients, groups, organizations, realms, users.
- **master Realm에는 `realm-management`가 없다.** 대신 Realm마다 `<realm>-realm`이라는 클라이언트가 있고 거기에 역할 21개(`realm-admin`이 빠짐)가 있다(실행 확인). master에 자동화용 클라이언트를 두려면 이쪽 역할을 준다. 한 Realm만 다룰 것이라면 그 Realm 안에 두는 편이 권한이 좁다.
- `view-clients`만으로는 client secret이 `**********`로 나온다(26.8, 실행 확인). 비밀을 읽는 주소는 403이다. 비밀을 읽는 자동화에는 `manage-clients`가 필요하다. 매퍼를 만들고 고치려면 `manage-realm`이 필요하다(26.8.2).

### K-3. 세분화 관리자 권한 v2(FGAP v2) ([Fine-grained admin permissions](https://www.keycloak.org/docs/latest/server_admin/index.html#fine_grained_permissions))

- 26.2부터 정식. Realm settings에서 "Admin Permissions"를 켜면 왼쪽 메뉴에 **Permissions**가 생긴다. 클라이언트와 그룹마다 있던 옛 Permissions 탭은 v1의 것이다.

| 자원 | 범위(scope) |
|---|---|
| Users | `view`, `manage`, `manage-group-membership`, `map-roles`, `impersonate`, `reset-password` |
| Groups | `view`, `manage`, `view-members`, `manage-members`, `impersonate-members`, `manage-membership`, `manage-membership-of-members` |
| Clients | `view`, `manage`, `map-roles`, `map-roles-composite`, `map-roles-client-scope` |
| Roles | `map-role`, `map-role-composite`, `map-role-client-scope` |
| Organizations(26.7) | `view`, `manage` |

- 규칙: 범위끼리 서로 포함하지 않는다. **`manage`만 주면 목록에 보이지도 않는다.** 하나라도 거절이면 거절. 특정 자원에 준 권한이 전체에 준 것보다 앞선다. `realm-management`의 관리 역할이 있는 사람에게는 이 검사를 하지 않는다.
- 그룹의 구성원 범위(`view-members`, `manage-members`, `impersonate-members`)는 하위 그룹까지 내려간다. 다만 검색 결과에는 하위 그룹 사람이 빠질 수 있어 하위 그룹마다 따로 준다.
- 콘솔에 들어오려면 `query-users` 같은 `query-*` 역할도 있어야 한다.
- `view`에 쓸 수 있는 정책은 User, Group, Role, Aggregated뿐이다(목록을 DB에서 걸러야 하므로).
- LDAP 사용자를 가져오지 않는(import off) 구성에서는 그 사용자가 목록에 나오지 않는다.
- v1의 설정은 저절로 옮겨지지 않는다. v1은 27에서 없어진다.

### K-4. 자주 쓰는 API의 성질 (실행 확인)

- 페이지는 `first`와 `max`로 나눈다. 사용자 목록은 `max`를 안 적으면 100까지다(104명일 때 100명만 왔다. `max=500`이면 104명). **전체 개수를 알려 주는 헤더가 없다.** 개수는 `/users/count`(같은 검색 조건을 받는다)로 따로 부른다.
- `/clients`는 `max`가 없으면 전부 준다.
- 사용자 찾기: `username=minji&exact=true`, `search=민지`, `q=farmCode:A1`(프로필에 정의한 속성). `briefRepresentation=true`면 속성을 빼고 준다.
- 서비스 계정의 사용자(`service-account-…`)는 사용자 목록에 나오지 않는다.
- 만들기는 201과 `Location` 헤더를 준다. 본문은 비어 있다.
- 정의하지 않은 사용자 속성은 오류 없이 버려진다(E-11).

### K-5. 새 Admin API(v2)

- **미리보기**(26.8): `--features=client-admin-api:v2`. 주소 `/admin/api/{realm}/clients/v2`. 지금은 클라이언트(OIDC, SAML)만 다룬다. 꺼져 있으면 404(실행 확인).
- 목록 거르기 `q=`는 SCIM과 닮은 문법(eq, ne, co, sw, ew, pr, and, or, not)이다.
- Java `keycloak-admin-client`, JS `@keycloak/keycloak-admin-client`(`enableExperimentalApis: true`), `kcadm.sh --v2`. OpenAPI 문서는 `openapi-enabled`(실험)로 관리 포트에서.
- Operator의 `KeycloakOIDCClient`, `KeycloakSAMLClient`가 이것을 쓴다. 옛 API(v1)를 없앤다는 발표는 없다. [안내](https://www.keycloak.org/admin-api/admin-api-v2)

### K-6. 라이브러리 (2026-12-22 repo1.maven.org, registry.npmjs.org 확인)

| 라이브러리 | 최신 판 | 비고 |
|---|---|---|
| `org.keycloak:keycloak-admin-client` | **26.0.13** (2026-11-12) | 서버와 판 번호가 다르다. 서버가 26.8.4라고 `26.8.4`를 적으면 찾지 못한다. Java 8부터(27에서 11부터) |
| `org.keycloak:keycloak-authz-client`, `keycloak-policy-enforcer` | 26.0.13 | 권한 서비스용 |
| `keycloak-js` | **26.2.5** (2026-10-27) | **npm으로만** 준다. 서버의 `/js/keycloak.js`는 26.0에서 없어졌다. ES 모듈, HTTPS나 localhost에서만, 설정 객체 필수 |
| `@keycloak/keycloak-admin-client` | 26.8.4 | 서버와 같은 판 |
| `keycloak-angular` | 22.0.0 | 외부 프로젝트 |
| `keycloak-connect`(Node.js) | 26.1.1 | **지원 종료**([2026-12-08 공지](https://www.keycloak.org/2026/12/node-js-connect-eol)), 저장소 보관 처리 |

### K-7. 없어진 어댑터와 대신 쓸 것

| 없어진 것 | 언제 | 대신 |
|---|---|---|
| WildFly, EAP의 OIDC 어댑터 | 23.0 | 서버에 든 Elytron OIDC |
| Jetty | 24.0 | 표준 OIDC 라이브러리 |
| Tomcat, Servlet Filter, Spring Security, **Spring Boot**, JAAS, KeycloakInstalled | 25.0 | **Spring Security의 OAuth2 Client와 Resource Server** |
| Node.js(`keycloak-connect`) | 2026-12 지원 종료 | 공식 대체품 없음. 표준 OIDC 라이브러리(공지도 특정 제품을 권하지 않는다) |

- `keycloak-spring-boot-starter`는 25.0.3이 마지막이다.
- 문서의 태도: "Keycloak 전용 어댑터는 마지막 수단"이다. 쓰는 언어와 프레임워크가 주는 OIDC 지원을 먼저 쓴다([Securing apps overview](https://www.keycloak.org/securing-apps/overview)). 다른 예: Apache는 `mod_auth_openidc`, 모바일은 AppAuth.
- SAML은 WildFly와 EAP용(Galleon)만 남았다.

### K-8. Terraform

- 공식 Provider: **`keycloak/keycloak`**, 최신 **5.11.0**(2026-11-20). [Registry](https://registry.terraform.io/providers/keycloak/keycloak/latest), [저장소](https://github.com/keycloak/terraform-provider-keycloak). 최신 마이너 셋을 지원하고 26.8.4까지 시험한다.
- 옛 이름 `mrparkers/keycloak`은 4.4.0(2024-01-08)에서 멈췄다. 저장소는 keycloak 조직으로 **옮겨졌다**(옛 GitHub 주소가 새 주소로 넘어간다, 실행 확인). 옮기기: `terraform state replace-provider mrparkers/keycloak keycloak/keycloak`.
- Provider가 쓸 서비스 계정을 직접 만들었다면 K-1의 `kc-admin-api`가 필요하다. Admin API의 규칙에서 나온 추론이고 Terraform으로 돌려 보지는 않았다(**미확인**).

### K-9. Workflows (26.6부터 정식, 새 목차에 없는 기능)

- "로그인하지 않은 지 30일이면 알리고, 10일 더 지나면 끈다" 같은 일을 Realm 안에서 YAML로 정한다. 외부 스크립트와 배치를 대신한다. [안내](https://www.keycloak.org/docs/latest/server_admin/index.html#_managing_workflows)

```yaml
name: offboard-inactive
on: user-authenticated
concurrency:
  restart-in-progress: true     # 다시 로그인하면 처음부터 센다
steps:
  - uses: notify-user
    after: 30d
  - uses: disable-user
    after: 10d
```

- 위 YAML을 `POST /admin/realms/{realm}/workflows`(`Content-Type: application/yaml`)로 보내 201을 받았고, 목록에서 JSON으로도 읽었다(실행 확인). 30일 뒤의 동작까지 본 것은 아니다.
- 단계: `notify-user`, `disable-user`, `delete-user`, `disable-client`, `delete-client`, `grant-role`, `revoke-role`, `join-group`, `leave-group`, `set-user-attribute`, `remove-user-attribute`, `add-required-action`, `remove-required-action`, `unlink-user`, `invite-user`, `restart`(serverinfo).
- 시작 신호: 이벤트(`user-created`, `user-authenticated`, `user-role-granted`, `user-group-membership-added`, `client-created` 등)나 `schedule`(`after`, `batch-size`). 조건: `has-role`, `is-member-of`, `has-user-attribute`, `has-identity-provider-link`.


## L. 제품 현황 (가격은 모두 2026-12-22에 공식 가격 페이지에서 본 값)

### L-1. Keycloak

- CNCF **Incubating** 단계다. 2023-04-10에 그 단계로 받아들여졌다([CNCF 프로젝트 페이지](https://www.cncf.io/projects/keycloak/)). 졸업(Graduated)이 아니다. 졸업을 신청했는지는 **미확인**.
- 라이선스 Apache-2.0. 사용자 수나 로그인 수에 따른 요금이 없다. 돈이 드는 곳은 서버, DB, 운영하는 사람이다.
- 돈을 내고 지원을 받으려면 Red Hat build of Keycloak(J-6)이 있다.

### L-2. 다른 제품 한 줄씩

| 제품 | 성격 | 과금 방식(공식 페이지) |
|---|---|---|
| [Auth0](https://auth0.com/pricing) | 관리형 SaaS. 고객 로그인(CIAM)이 중심 | MAU(한 달에 한 번이라도 로그인한 사용자). 무료 25,000 MAU. B2C Essentials 월 $35부터(500 MAU), Professional $240부터. B2B Essentials $150부터, Professional $800부터. Enterprise는 문의 |
| [Okta Workforce](https://www.okta.com/pricing/) | 관리형 SaaS. 직원의 SSO와 계정 관리 | 사용자 한 명당 월, 1년 단위 계약. Starter $6, Core Essentials $14, Essentials $17, 그 위는 문의. 1년 최소 $1,500 |
| [Amazon Cognito](https://aws.amazon.com/cognito/pricing/) | AWS의 관리형 서비스. AWS 앱에 붙이기 쉽다 | MAU. Lite, Essentials(기본), Plus 세 단계. Lite와 Essentials는 직접, 소셜 로그인 10,000 MAU까지 무료, 그 뒤 Essentials는 MAU당 $0.015, Plus는 $0.020. SAML, OIDC 연합은 50 MAU까지 무료, 그 뒤 $0.015. 서버끼리의 토큰은 따로 과금 |
| [Microsoft Entra ID](https://www.microsoft.com/en-us/security/business/microsoft-entra-pricing) | 관리형 SaaS. Microsoft 365를 쓰는 조직의 직원 계정 | 사용자 한 명당 월, 1년 단위. P1 $7.00, P2 $10.00, Suite $12.00. 고객용 External ID는 첫 50,000 MAU 무료 |
| [authentik](https://goauthentik.io/pricing/) | 직접 운영하는 오픈소스(MIT, `authentik/enterprise/`만 별도 라이선스). 프록시 방식 연동이 강점 | 오픈소스판 무료. Enterprise는 직원 한 명당 월 $5, 고객 한 명당 월 $0.02. Enterprise Plus는 1년 $20,000부터 |
| [ZITADEL](https://zitadel.com/pricing) | 직접 운영하거나 클라우드로. 여러 조직을 다루는 구조가 기본. AGPL-3.0 | 클라우드는 DAU(하루에 로그인한 사용자). 무료 100 DAU, Pro 월 $100(25,000 DAU 포함), Enterprise 문의 |
| [Ory](https://www.ory.com/pricing) | 화면 없이 API로 쓰는 부품들. Hydra(OAuth 서버), Kratos(계정)가 Apache-2.0 | Ory Network는 aDAU(하루 평균 사용자). Developer 무료(운영 환경 없음), Production 1년 $770에 aDAU당 월 $0.14, Growth 1년 $9,350에 $0.12 |

- 같은 "사용자당"이라도 세는 것이 다르다. 직원용(Okta, Entra)은 **계정 수**, 고객용(Auth0, Cognito)은 **한 달에 로그인한 사람**, ZITADEL과 Ory는 **하루에 로그인한 사람**을 센다. 숫자만 나란히 놓으면 잘못 비교한다.
- **미확인**: Cognito Lite의 구간별 단가(첫 구간이 $0.0055부터라는 것만 봤다), Entra External ID의 50,000명 뒤 단가.
- 가격은 자주 바뀐다. 본문에는 기준 날짜를 함께 적거나 과금 방식만 적는다.


## M. 흔히 잘못 알려진 것

26.0 무렵이나 그 전의 글이 지금은 틀리게 된 내용이다. "옛 글의 자리"는 이 블로그의 옛 장(`docs/_study/keycloak/`)에서 같은 서술을 찾은 파일과 줄이다. 줄 번호는 커밋 `fbc133f16` 기준이다(`git show fbc133f16:docs/_study/keycloak/<파일>`).

### M-1. 세션, 캐시, 여러 대로 운영하기

| 옛 글의 말 | 26.8.4에서는 | 바뀐 판 | 옛 글의 자리 | 볼 절 |
|---|---|---|---|---|
| 로그인된 세션은 메모리(Infinispan)에만 있어 모두 재시작하면 전원 로그아웃된다 | 모두 DB에 저장한다. 재시작해도 로그인이 유지된다 | 26.0 | `19-ha-clustering.md:78`, `21-database-performance.md:120` | D-3, D-4 |
| 세션을 DB에 저장하려면 `--features=persistent-user-sessions`를 켠다 | 기본으로 켜져 있다. 끄는 쪽이 폐기 예고다 | 26.0 | `21-database-performance.md:160`, `:167` | B-1 |
| `OFFLINE_USER_SESSION`은 오프라인 세션만 담는 테이블이다 | 온라인 세션도 여기 있다. `OFFLINE_FLAG`로 가른다 | 26.0 | `21-database-performance.md:51` | D-4 |
| 세션 캐시는 owner가 2라 한 대가 죽어도 남는다 | 세션 캐시의 owner는 1이다. 남는 까닭은 DB에 있어서다. owner 2는 메모리에만 있는 로그인 도중의 세션과 액션 토큰 | 26.0 | `19-ha-clustering.md:119` | D-3 |
| 노드끼리는 UDP 멀티캐스트나 `DNS_PING`으로 찾는다. 쿠버네티스는 `--cache-stack=kubernetes` | 기본은 `jdbc-ping`(같은 DB의 테이블). `kubernetes`를 비롯한 옛 스택은 폐기 예고 | 26.1, 26.3 | `19-ha-clustering.md:153`, `:155`, `20-k8s-operator.md:155` | D-5 |
| 캐시는 `cache-ispn.xml`을 고쳐 조절한다 | 파일에 캐시 정의가 없다. `--cache-embedded-<이름>-max-count`로 바꾼다 | 26.4 | `19-ha-clustering.md:155` | D-3 |
| 단일 클러스터도 세션이 많으면 외부 Infinispan(`cache-remote-host`)에 모은다 | 그 옵션은 폐기 예고된 `multi-site`나 `clusterless`를 켰을 때만 쓸 수 있다 | 26.x | `19-ha-clustering.md:235` | D-7 |
| 두 데이터센터는 active/passive로만 쓴다. active/active는 권하지 않는다 | 다중 클러스터 v2(`stateless`)가 정식이고 모든 쪽이 요청을 받는다. 외부 Infinispan도 필요 없다 | 26.8 | `19-ha-clustering.md:315` | D-7 |
| 로드밸런서에 고정 세션(sticky)이 꼭 필요하다 | 필요 없다. 고르게 나누기를 권한다. 쿠키에 노드를 적는 방식은 폐기 예고 | 26.6, 26.8 | `19-ha-clustering.md:321` | D-5 |
| 로그인 실패 횟수는 재시작하면 사라진다 | DB(`LOGIN_FAILURE`)에 있어 유지된다 | 26.8 | `19-ha-clustering.md:75` | D-4, E-9 |

### M-2. 띄우기와 운영

| 옛 글의 말 | 26.8.4에서는 | 바뀐 판 | 옛 글의 자리 | 볼 절 |
|---|---|---|---|---|
| 첫 관리자는 `KEYCLOAK_ADMIN`, `KEYCLOAK_ADMIN_PASSWORD` | `KC_BOOTSTRAP_ADMIN_USERNAME`, `KC_BOOTSTRAP_ADMIN_PASSWORD`. 이렇게 만든 계정은 임시다 | 26.0 | | C-7 |
| 프록시 뒤에서는 `proxy=edge` | 없어진 옵션이다. `proxy-headers=xforwarded`와 `http-enabled=true` | 26.0 | | C-5 |
| `hostname-url`, `hostname-admin-url`, `hostname-strict-backchannel` | 없어졌다. `hostname`, `hostname-admin`, `hostname-backchannel-dynamic` | 26.0 | | C-4 |
| 운영 모드 `start`가 처음 내는 오류는 hostname이다 | 인증서 오류가 먼저다(종료 코드 2). HTTP를 켠 뒤에야 hostname 오류가 나온다(종료 코드 1) | | | C-3 |
| `cache`, `cache-stack`은 build 옵션이다 | 실행 옵션이다 | 25.0 | `19-ha-clustering.md:155` | C-2 |
| 헬스와 지표는 8080에 있고 이미지 안의 `curl`로 본다 | 관리 포트 9000이다. 이미지에 `curl`이 없다 | 25.0 | | C-6, C-8 |
| 로그인 지표는 `keycloak_logins_total` | 그런 지표는 없다. `event-metrics-user-enabled`를 켜고 `keycloak_user_events_total`을 본다 | 26.2 | `24-monitoring-upgrade.md:184`, `:192` | J-9 |
| Operator는 이미지 태그를 바꾸면 하나씩 갈아 끼운다 | 기본 전략은 **모두 내리고 새로 올린다**. 멈추지 않으려면 `update.strategy: Auto` | 26.2 | `20-k8s-operator.md:379` | J-3 |
| 마이너 판도 대부분 롤링으로 올린다 | 같은 `major.minor`의 패치만 된다. 마이너와 메이저는 모두 내린다 | 26.6 | `20-k8s-operator.md:382`, `24-monitoring-upgrade.md:307` | J-4 |
| 패치 판은 아무 생각 없이 올려도 된다 | 26.8.1~26.8.3에 깨지는 변경이 많다. 26.8.2는 롤링도 안 된다 | 26.8 | `20-k8s-operator.md:381` | A-10 |
| CRD는 `k8s.keycloak.org/v2alpha1` | `v2beta1`. 옛 것은 폐기 예고 | 26.6 | `20-k8s-operator.md:95` | J-2 |
| OLM의 자동 업그레이드(`Automatic`)가 편하다 | Keycloak까지 저절로 올라가므로 문서가 `Manual`을 강하게 권한다 | | `20-k8s-operator.md:70` | J-1 |
| `kc.sh export`가 백업이다. 서버를 켠 채로 떠도 된다 | 백업은 DB로 한다. 켠 채로 뜨면 앞뒤가 맞는다는 보장이 없고, 이벤트와 세션은 빠진다. 콘솔의 Partial export는 비밀이 가려진다 | | `23-backup-restore.md:125`, `:127` | J-12 |
| `kc.sh import`는 이미 있는 Realm을 건너뛴다 | 기본값이 `--override true`다. 덮는다 | | `23-backup-restore.md`(`543670c1c`에서 고침) | J-12 |
| 만료된 세션은 SQL로 지워 정리한다 | 서버가 3분마다 스스로 지운다. 같은 테이블에 온라인 세션이 있고 시각은 밀리초가 아니라 초다 | 26.0 | `21-database-performance.md`(`543670c1c`에서 고침) | D-4 |
| 메이저가 1년에 한두 번 나온다 | 마이너가 1년에 네 번쯤, 메이저는 2~3년에 한 번. 최신 마이너만 고쳐 준다 | 26.0 | `24-monitoring-upgrade.md:270` | J-6 |

### M-3. 토큰, 세션, 로그아웃

| 옛 글의 말 | 26.8.4에서는 | 바뀐 판 | 옛 글의 자리 | 볼 절 |
|---|---|---|---|---|
| `sid`와 `session_state`는 UUID다 | 24자 임의 문자열이다. UUID로 저장하거나 검사하면 깨진다 | 26.5 | | E-3 |
| 오프라인 토큰에는 만료가 없다(`refresh_expires_in: 0`) | 언제나 `exp`가 있다. 기본 2592000초(30일) | 26.8 | | E-2 |
| 로그아웃 주소에 `redirect_uri`를 붙인다 | 무시된다. `post_logout_redirect_uri`와 `id_token_hint` | 26.0 | | E-8 |
| `offline_access`로 로그인해도 SSO 세션이 남는다 | 처음부터 `offline_access`면 온라인 세션이 생기지 않는다 | 26.1 | | D-4 |
| introspection은 인증된 클라이언트면 누구나 부를 수 있다 | 부르는 클라이언트가 토큰의 `aud`에 없으면 `active:false`다 | 26.6.2 | | E-5 |
| lightweight 토큰으로 UserInfo를 부르면 된다 | 401이다 | 26.6.2 | | E-5 |
| `Full scope allowed`는 켜 두거나 끄거나 고르면 되는 스위치다 | 폐기 예고다. 켜져 있으면 토큰을 줄 때마다 경고가 남고, 27에서는 스위치 자체가 없어진다. 새 클라이언트는 끄고 역할 스코프 매핑을 정한다 | 26.8 | `06-role-group.md:207` | E-11, A-11 |
| redirect URI에 `https://example.com*`처럼 적으면 하위 도메인까지 맞는다 | 호스트 이름에는 `*`가 먹지 않는다. `https://example.com/*`로 다룬다. 와일드카드 자체를 쓰지 말라고 권한다 | 26.6.3 | | A-7 |
| 비밀번호 방식 grant가 실패하면 401 | 400 `invalid_grant` | 26.6 | | A-7 |

### M-4. 로그인 흐름, 비밀번호, 2단계

| 옛 글의 말 | 26.8.4에서는 | 바뀐 판 | 옛 글의 자리 | 볼 절 |
|---|---|---|---|---|
| browser 흐름 안의 `Browser - Conditional OTP` | 새 Realm에서는 `Browser - Conditional 2FA`다. OTP, WebAuthn, 복구 코드가 함께 들어 있다 | 26.3 | `10-auth-flow.md:44`, `:91`, `:180` | F-1 |
| Passkey는 미리보기이고 전용 흐름을 만들어야 한다 | 정식이다. Realm의 "Enable Passkeys"만 켜면 기본 로그인 폼에 함께 나온다. 다만 **기본으로 켜져 있지는 않다** | 26.4 | `05-user-credentials.md:225` | F-4 |
| 복구 코드는 미리보기 기능이라 플래그를 켜야 한다 | 정식이다. 다만 browser 흐름에서 DISABLED라 바꿔 줘야 쓰인다 | 26.3 | | F-6 |
| Argon2는 26부터 기본이다 / 정책 값은 `argon2id` | 25.0부터 기본이고, 정책 값은 `argon2`다 | 25.0 | `05-user-credentials.md:77`, `11-password-policy.md:27` | E-10 |
| 임시 잠금은 지수로 늘어난다 | 실패 수를 `Max Login Failures`로 나눈 몫에 비례해 늘어난다(기본 최대 15분) | | `11-password-policy.md:153` | E-9 |
| 임시 잠금된 사용자는 `enabled=false`로 보인다 | `enabled`는 true 그대로다. `attack-detection` API로 본다 | 26.3 | | E-9 |
| 메일 확인을 켜도 가입 화면에서 비밀번호를 받는다 | 비밀번호 칸이 없다. 메일을 확인한 뒤 만든다 | 26.7 | | F-1 |
| 사용자 속성은 아무 이름이나 넣으면 저장된다 | 사용자 프로필에 정의하지 않은 속성은 오류 없이 버려진다 | 24.0 | | E-11 |

### M-5. 권한, 토큰 교환, 자동화

| 옛 글의 말 | 26.8.4에서는 | 바뀐 판 | 옛 글의 자리 | 볼 절 |
|---|---|---|---|---|
| 서비스 계정에 `realm-management` 역할만 주면 Admin API를 부를 수 있다 | `kc-admin-api` 스코프도 있어야 한다. 없으면 까닭 없이 401이다 | **26.8.2** | `22-admin-rest-api.md:86` | K-1 |
| master의 서비스 계정에 `realm-management` 역할을 준다 | master에는 그 클라이언트가 없다. `<realm>-realm`의 역할을 준다 | | `22-admin-rest-api.md:83` | K-2 |
| 매퍼로 관리 역할을 토큰에 넣어 줄 수 있다 | 실제로 역할을 받은 사용자만 된다 | 26.6.5 | | K-1 |
| 세분화 관리자 권한은 클라이언트와 그룹의 Permissions 탭에서 켠다 | v1의 방법이다. v2는 Realm의 "Admin Permissions"를 켜고 Permissions 메뉴에서 정한다 | 26.2 | | K-3 |
| 토큰 교환은 미리보기라 `--features=token-exchange`와 세분화 권한이 필요하다 | 표준 토큰 교환이 정식이고 켜져 있다. 클라이언트의 스위치 하나면 된다. 세분화 권한은 필요 없다 | 26.2 | `09-saml-token-exchange.md:184`, `:185` | H-2 |
| 구글 토큰을 토큰 교환(`subject_issuer`)으로 우리 토큰으로 바꾼다 | 400이다. JWT Authorization Grant를 쓴다 | 26.6 | `09-saml-token-exchange.md:208` | H-3 |
| 토큰 교환의 `requested_subject`로 남의 토큰을 만든다 | 400이다. 옛 v1에만 있고 27에서 없어진다 | 26.2, 27 | `09-saml-token-exchange.md:242` | H-2, H-4 |
| 대리 로그인한 토큰은 본인의 토큰과 구별되지 않는다 | `act` 클레임에 관리자가 적히고 끌 수 없다. 이어지는 로그인 이벤트에도 남는다 | 26.8 | | H-4 |
| 외부 IdP의 토큰은 매퍼로 우리 토큰에 담는다 | 막혔다. Identity Brokering API로 꺼낸다 | 26.8.3 | | H-6 |
| 권한 서비스를 켜면 Default Policy가 생긴다 | 만들지 않는다 | 26.5 | | A-6 |
| JavaScript 정책은 그냥 배포하면 된다 | `scripts` 기능을 켜야 한다 | 26.6 | | I-7 |
| SCIM은 외부 확장이 있어야 한다 | 내장이고 정식이다. 다만 Keycloak이 **서버**다. 밖으로 내보내는 기능은 없다 | 26.8 | `02-core-concepts.md:215` | G-2 |
| 카카오는 OIDC 공개키를 주지 않아 서명 검증을 끄거나 OAuth2로 붙인다 | 발견 문서와 JWKS를 모두 준다. "OpenID Connect v1.0"으로 붙이고 서명을 검증한다 | | `14-identity-brokering.md:109`, `:111` | G-4 |
| Terraform은 `mrparkers/keycloak`. 저장소가 닫혔다(archived) | 저장소가 keycloak 조직으로 옮겨졌다. `keycloak/keycloak` 5.11.0 | 2024-12 | `22-admin-rest-api.md:237` | K-8 |

### M-6. 확장과 화면

| 옛 글의 말 | 26.8.4에서는 | 바뀐 판 | 옛 글의 자리 | 볼 절 |
|---|---|---|---|---|
| 기본 로그인 테마는 `keycloak`이고 `parent=keycloak`으로 물려받는다 | 기본은 `keycloak.v2`. 옛 `keycloak`은 폐기 예고 | 26.0 | `18-theme.md:35`, `:88` | I-8 |
| Account Console 테마는 `keycloak.v2` | `keycloak.v3`. v2는 25.0에서 없어졌다 | 24.0 | `18-theme.md:36` | I-8 |
| 테마 캐시 끄기는 `spi-theme-default-cache-themes=false` | `--spi-theme--cache-themes=false`, `--spi-theme--cache-templates=false`, `--spi-theme--static-max-age=-1` | 26.3 | `18-theme.md:109` | I-9 |
| SPI 옵션은 `spi-authenticator-my-auth-api-url` | 이중 줄표 `spi-authenticator--my-auth--api-url`. 외줄표는 폐기 예고 | 26.3 | `15-spi-overview.md:99` | I-4 |
| User Storage에는 `keycloak-model-legacy`가 필요하다 | 25.0.3이 마지막이다. `keycloak-model-storage` | 26.0 | | I-1 |
| 브라우저 앱은 서버의 `/js/keycloak.js`를 불러 쓴다 | 없어졌다. npm의 `keycloak-js` | 26.0 | | K-6 |
| Spring Boot는 Keycloak 어댑터를 쓴다 | 없어졌다. Spring Security의 OAuth2 지원 | 25.0 | | K-7 |
| Node.js는 `keycloak-connect`를 쓴다 | 2026년 12월에 지원이 끝났다 | 2026-12 | | K-7 |


## N. 미확인과 불일치

### N-1. 미확인

| 무엇 | 왜 | 절 |
|---|---|---|
| 직접 만든 확장을 서버에 넣었을 때의 동작과 로그 | 공용 서버를 다시 시작할 수 없었다. 컴파일과 JAR 만들기까지는 확인했다 | I-4 |
| 직접 만든 로그인 테마를 입힌 화면 | 공용 서버의 폴더를 바꾸지 않았다. 규칙과 파일 이름은 문서와 소스로 확인했다 | I-9 |
| LDAP과 Kerberos 연결의 실제 화면과 동작, 지원 제품의 인증된 목록 | LDAP 서버를 띄우지 않았다. 목록은 공식 문서에서 찾지 못했다 | G-1, G-3 |
| 카카오와 네이버 계정으로 실제 로그인 | 개발자 등록이 필요하다. 발견 문서, 공개키, 소스로만 확인했다 | G-4 |
| 두 대 이상의 클러스터(노드 찾기, 장애 때 세션, 롤링 업데이트), `stateless` | Keycloak을 하나 더 띄우지 않았다 | D-5, D-7, J-4 |
| Operator 배포와 `Auto` 전략의 실제 동작 | 클러스터가 없다. 필드는 26.8.4의 CRD 파일에서 뽑았다 | J-1~J-3 |
| `export`와 `import`의 실행 화면, 걸리는 시간 | 실행하지 않았다 | J-12 |
| 미리보기 기능의 실제 응답: 토큰 교환 위임, Admin API v2 | 공용 서버에서 기능을 켜지 않았다 | H-5, K-5 |
| Terraform Provider로 실제 적용, `kc-admin-api`가 필요한지 | 추론이다 | K-8 |
| Workflows의 예약된 단계가 시간이 지난 뒤 도는 모습 | 등록과 조회까지만 했다 | K-9 |
| Red Hat build of Keycloak 26.6의 정확한 출시일 | 공식 페이지에서 날짜를 읽지 못했다 | J-6 |
| CNCF 졸업 신청 여부, Cognito Lite의 구간별 단가, Entra External ID의 50,000명 뒤 단가 | 공식 페이지에서 확인하지 못했다 | L |

### N-2. 불일치 (출처끼리 다른 것)

| 무엇 | 한쪽 | 다른 쪽 | 본문에서 |
|---|---|---|---|
| 미리보기의 뜻 | 저장소 `docs/features.md`: 운영에 쓸 수 있으나 매끄러운 업그레이드는 보장하지 않음 | 기능 가이드와 `RELEASES.md`: 운영에 권하지 않음 | 권하지 않는다고 쓴다 |
| 고정 세션(sticky session) | caching 가이드의 한 문단, update-compatibility 가이드: 쓰라고 권함 | reverseproxy 가이드, [UP 26.8.0]: 고르게 나누라, 쿠키의 노드 표시는 폐기 예고 | 뒤가 새 내용이다 |
| 패치 판 롤링 | update-compatibility 가이드의 첫 문단과 예: 같은 판끼리만. `kc.sh --help`: `[Preview]` | 같은 가이드의 뒤쪽 절, Operator 가이드, [RN 26.6]: 패치 판 지원, 정식 | 정식이라고 쓴다 |
| 로그 MDC의 상태 | `start --help-all`: preview feature | serverinfo와 [RN 26.5]: 정식 | 정식이라고 쓴다 |
| 권장 메모리 | 크기 정하기 안내: 1250MB, 한도 1360MB | Operator 기본값: 1700MiB, 한도 2GiB | 둘 다 적고 재 보라고 쓴다 |
| 서비스 계정으로 Admin API 부르기 | Server Admin Guide: `kc-admin-api` 스코프 필수 | Server Developer Guide의 예제: 스코프 이야기 없음 | 앞이 맞다(실행 확인) |
| 모두 로그아웃과 이미 나간 액세스 토큰 | 문서: 폐기되지 않는다 | 실험: `notBefore`가 함께 바뀌어 UserInfo와 introspection은 바로 거절 | 스스로 검증하는 API 서버에서만 문서의 말대로라고 쓴다 |
| Quick Theme의 상태 | 안내 페이지의 표지: preview | 같은 페이지의 본문과 `Profile.java`: experimental | 실험이라고 쓴다 |
| 로그인 테마의 부모 CSS 이름 | 테마 안내의 예: `css/login.css` | 기본 테마 `keycloak.v2`: `css/styles.css` | `keycloak.v2`를 기준으로 쓴다 |
| 내장 이벤트 리스너의 수 | 문서: 둘(jboss-logging, email) | 서버: 셋(`workflow-event-listener`가 더 있음) | 콘솔에 셋이 보인다고 쓴다 |
| 배포판의 `conf/keycloak.conf` | 주석에 `#proxy=reencrypt` | 26.0에서 없어진 옵션 | 주석을 풀어 쓰지 말라고 알린다 |
