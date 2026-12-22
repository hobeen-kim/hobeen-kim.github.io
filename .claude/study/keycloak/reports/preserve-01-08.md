# 옛 01~08장에서 빠진 사실 판정

목록에서 옛 01~08장에 해당하는 198건을 옛 글 원문, 새 글(Keycloak과 OAuth 두 스터디)과 견줬다. 되살린 것 5묶음, 맡지 않은 장에 적어만 둔 것 1묶음이고 나머지는 이름만 바뀌었거나 뺀 까닭이 있었다. 실험은 `saessak-ev4`(26.8.4)에서 했다.

## 되살린 것

| 빠진 사실 | 옛 글 | 되살린 자리 | 확인 |
|---|---|---|---|
| 표준에 이름이 있는 클레임은 이름을 바꾸지 않는다 | 7장 | 9장 2절 | 규격에 정해진 이름이라 새로 확인할 것 없음 |
| 값이 여럿인 속성은 `Multivalued`를 켜야 한다 | 7장 | 9장 2절 | 끄면 첫 값만 실리고 나머지는 말없이 빠졌다 |
| 매퍼 종류 `Hardcoded claim`, 스크립트 매퍼 | 7장 | 9장 2절 | 콘솔에 코드를 적는 자리는 [없어졌다](https://www.keycloak.org/docs/latest/upgrading/index.html#removal-of-the-upload-scripts-feature) |
| 매퍼를 고치면 다음에 나가는 토큰부터 바뀐다 | 7장 | 9장 7절 | 갱신한 토큰부터 바뀌고, 이미 나간 토큰은 그대로였다 |
| 합성 역할 안에 합성 역할을 넣을 수 있고, 겹칠수록 찾기 어렵다 | 6장 | 8장 4절 | 기본 역할이 이미 그렇게 겹쳐 있다(`manage-account` 안의 `manage-account-links`) |

## 적어만 둔 것 (맡지 않은 장)

| 빠진 사실 | 넣을 자리 | 바꿀 문장 |
|---|---|---|
| Policy enforcer의 `enforcement-mode`(옛 8장) | 11장 5절 "직접 짜지 않으려면", "컨트롤러는 고치지 않는다" 뒤 | "정책을 걸지 않은 자원으로 온 요청은 막는다. 설정의 `enforcement-mode`를 `PERMISSIVE`로 두면 거꾸로 통과시키므로 처음 값인 `ENFORCING`을 그대로 둔다." 근거: [Policy enforcer 안내](https://www.keycloak.org/securing-apps/policy-enforcer) |

## 묶음별 판정

옛 1장 (24건)

- SIEM, Microsoft 365, Kratos와 Hydra, RHBK, Trademark, WSL2, Wildfly, Upgrade: 살아 있다. 말만 바뀌어 1장 3, 4절, 2장, 20, 29, 30장에 있다
- Authelia, Forward-Auth, OpenShift, SLA, Technology Preview, SRE: 일부러 뺌. 1장 3절의 표는 "누가 서버를 돌보는가"와 "무엇으로 요금을 매기는가"만 견준다
- RH-SSO(상용판의 옛 이름): 일부러 뺌. 고르는 데 쓰이지 않는다
- OrbStack, 메모리 8GB, 26.1 태그, v24, Releases, Notes, Tour, Mermaid: 일부러 뺌. 옛 구성이나 옛 판의 말이다. 메모리는 2장 1절이 "2GB라면 3GB 이상으로"라고 적었다

옛 2장 (19건)

- 예시 이름과 주소(Realm 주소, 회사 도메인, 사용자, 역할, 스코프, 속성): 말만 바뀜. 새싹농장의 이름으로 옮겼다
- Bearer-only, Terms, JMS, JVM, Relative Path, v16과 v17: 살아 있다. 5장 2절, 7장 5절, 20장, 23장, 30장 7절
- 오프라인 토큰 60일: 틀려서 뺌. 26.8의 기본값은 30일이다(10장 2절)

옛 3장 (27건)

- 예시 도메인과 클라이언트 이름, 콜백 주소: 말만 바뀜. 4장 3절이 `farm.saessak.example`과 `diary.example`로 같은 이야기를 한다
- OVERWRITE와 IGNORE_EXISTING, Stage: 살아 있다. 28장의 `--override false`, 27장의 코드로 옮기기
- Sign-Out, ITP, Origins, B2C: 살아 있다. 10장 5절과 OAuth 23장, 4장 3절, 5장 4절, 4장 6절
- AUTH_SESSION_ID: 일부러 뺌. 로그인이 이어지는 까닭은 `KEYCLOAK_IDENTITY` 하나로 설명된다
- 지역마다 Realm 나누기: 틀려서 뺌. Realm을 나눠도 DB는 하나다(4장 1절)
- 파트너 도메인을 CNAME으로 묶기: 틀려서 뺌. 주소창이 Keycloak으로 옮겨 가는 방식은 서드파티 쿠키 차단에 걸리지 않는다(4장 3절)

옛 4장 (28건)

- 사내 이름과 거기서 나온 클라이언트, Realm, 주소: 일부러 뺌. 실제 회사의 이름이라 어디에도 옮기지 않았다
- Bearer-only와 v19+, redirect URI의 안전한 꼴과 위험한 꼴, custom-scheme, Web Origins, M2M과 Cron, 내장 클라이언트: 살아 있다. 5장 2, 4, 5절과 6장
- IAT(등록용 토큰), RFC 7591, Anonymous: 살아 있다. 5장 6절과 OAuth 22장 4절
- Reverse Proxy에서 mTLS를 끝내기: 살아 있다. 6장의 X509 절
- OPA와 PDP, Covert Redirect, IoT: 일부러 뺌. 이름만 나열한 말이다. 판단을 바깥에 맡기는 이야기는 11장 7절에 있다
- `http://localhost:*`: 틀려서 뺌. 포트 자리의 별표는 뜻이 없다. 5장 4절은 포트를 뺀 `http://127.0.0.1/callback`을 쓴다
- Allowed Client Templates, `saml2-entity-descriptor` 주소: 틀려서 뺌. 앞의 것은 없어졌고 뒤의 것은 폐기가 예고됐다

옛 5장 (31건)

- BCrypt, Argon2와 그래픽 카드, 복구 코드, TOTP와 HmacSHA1, 시계 한 칸, RP ID, Platform과 Roaming, iCloud, TPM, NFC, Self-service: 살아 있다. 7장 2, 3, 4, 6절, 16장 2, 3절, OAuth 26장
- secret-questions, QR의 `otpauth`와 Base32, Attestation Conveyance: 일부러 뺌. 설정을 고르거나 고장을 찾는 데 쓰이지 않는다
- 반복 횟수 10배: 일부러 뺌. 기본이 Argon2로 바뀌었고 7장 2절과 26장이 CPU로 셈한다

옛 6장 (17건)

- 예시 역할과 그룹 이름, `client-uuid`: 말만 바뀜. 8장 1, 2, 4절
- Group+Composite, 권한 이름을 역할에 박는 버릇, Fine-Grained: 살아 있다. 8장 3, 6, 7절
- 역할 이름을 짓는 규칙(동사와 명사): 일부러 뺌. 의견이고 근거가 없다

옛 7장 (25건)

- Realm-level과 Client-level, Dedicated: 살아 있다. 9장 1절
- 네임스페이스를 붙인 클레임 이름: 살아 있다. 9장 2절의 점 이야기. 옛 글의 예시처럼 점을 그대로 적으면 객체 안의 객체가 되므로, 새 글은 `\.`으로 적는 법까지 싣는다
- Nashorn과 ECMAScript, phone, zoneinfo, `claims_supported`: 일부러 뺌
- 나머지 예시 이름(부서, 사번, 회사 도메인): 말만 바뀜

옛 8장 (27건, 새 11장)

- 자원과 스코프와 권한, Ticket, `authorization.permissions`, Enforcer, Quarkus 확장, Kantara: 살아 있다. 11장 2~6절
- Claim Information Point, Claims Gathering, `X-Department`: 일부러 뺌. 11장 7절의 결론이 "대개는 쓰지 않는다"여서 깊은 설정까지 갈 까닭이 없다
- 예시 이름(문서, 의사, 사용자 둘)과 "42만": 말만 바뀜
