# OAuth 2.0과 OIDC 개편용 사실 자료 (표준, 브라우저, 역사)

조사일: 2026-12-22. 규격 원문과 메타데이터를 직접 내려받아 확인했다. 새 목차(toc.md)의 장 번호를 기준으로 "N장"이라고 적는다.

읽는 법
- MUST, SHOULD, MAY는 규격의 말을 그대로 둔다. MUST는 "반드시", SHOULD는 "특별한 까닭이 없으면", MAY는 "해도 된다"는 뜻이다.
- **초안(Internet-Draft)은 표준이 아니다.** 본문에 쓸 때는 "초안"이라고 밝히고 판 번호와 날짜를 함께 적는다.
- "(보조)"는 규격이나 당사자 공지가 아니라 언론 보도나 개인 글이라는 표시다. "추론"은 출처의 사실에서 이끌어 낸 판단이다.
- 확인하지 못한 것과 출처끼리 다른 것은 맨 끝 L절에 모았다.

## 0. 목차에 영향을 주는 변화

| 바뀐 사실 | 영향을 받는 장 |
|---|---|
| OAuth 2.1은 아직 RFC가 아니다. 초안 18판(2026-12-11)이 최신이고, 원문의 "2.0과 다른 점"이 11가지로 늘었다. PKCE의 plain이 없어지고, 인가 응답의 iss가 필수가 되었다 | 6, 7, 9, 10, 15장 |
| 브라우저 앱 지침이 **RFC 10017**(2026-08)로 나왔다. BFF를 "강하게 권고"하고, 브라우저가 직접 토큰을 쥐는 구조는 업무용 앱에 권하지 않는다 | 9, 17장 |
| 기기 사이 흐름의 보안 지침이 **RFC 10027**(2026-08)로 나왔다. Device Flow는 "다른 방법이 없을 때만" 쓰라고 한다 | 8장 |
| 클라이언트 인증용 JWT의 aud는 인가 서버의 issuer 하나만 써야 한다. **RFC 10070**(2026-11). 토큰 엔드포인트 주소를 넣던 옛 예제는 틀린 것이 되었다 | 5, 16, 19, 21장 |
| 도메인 사이로 신원과 인가를 잇는 **RFC 10092**(2026-12)가 나왔다 | 19, 26장 |
| MCP 최신 판(2026-07-28)이 클라이언트 자동 등록(DCR)을 **폐기 예정**으로 돌리고 Client ID Metadata Document를 권한다 | 21장 DCR 절, 26장 |
| WebAuthn Level 3이 **W3C 권고안**이 되었다(2026-08-25). Level 4 첫 초안도 나왔다(2026-09-15) | 25장 |
| NIST SP 800-63B-4가 확정되었다(2025-07). 동기화 passkey를 AAL2까지 인정한다 | 25장 |
| Chrome은 서드파티 쿠키를 없애지 않기로 했다. Safari와 Firefox는 기본으로 막거나 나눈다 | 17, 22장 |
| JWT의 alg none이 폐기 예정이 되고, EdDSA라는 이름 대신 Ed25519를 쓰게 되었다 | 12, 13장 |
| AI 에이전트 위임이 IETF OAuth 작업 그룹의 공식 과제가 되었다 | 26장 |

### 장마다 볼 곳

| 장 | 볼 절 |
|---|---|
| 1 | I-1, I-2, I-3 |
| 2, 17 | B-4, F |
| 3, 11 | I-4, D-2, K |
| 4 | C-4(스코프 줄이기), I-6(동의 화면 속이기) |
| 5, 6 | A-4, C-1, C-2, C-3 |
| 7 | B-1, B-3, C-5 |
| 8 | A-4(RFC 10027), C-7, I-6 |
| 9 | B 전체 |
| 10 | B-3, C-4, C-8, C-9 |
| 12, 13 | D-2, E |
| 14 | D-3, D-4, D-5 |
| 15, 16 | A-4, A-5, B-3, I-6 |
| 18, 20 | C-6, D-2, D-3, D-6 |
| 19 | A-5, D-2, A-4(RFC 10092) |
| 22 | D-6, F-2 |
| 23 | J |
| 24 | I-6 |
| 25 | G |
| 26 | A, H |
| 27 | B-3, B-4, F |

---

## A. 표준의 지금 상태

상태의 뜻: Proposed Standard는 표준화 과정을 거친 정식 규격이다(대부분의 OAuth 규격이 여기에 머문다). BCP(Best Current Practice)는 지금 지켜야 할 모범 사례다. Informational은 참고 문서, Experimental은 시험 단계다.

### A-1. 요청받은 RFC

출처: RFC Editor 메타데이터. 주소는 `https://www.rfc-editor.org/info/rfc번호` 꼴이다. 예: https://www.rfc-editor.org/info/rfc6749

| RFC | 제목 | 날짜 | 상태 | 관계 |
|---|---|---|---|---|
| 5849 | The OAuth 1.0 Protocol | 2010-04 | Informational | 6749가 대체 |
| 6749 | The OAuth 2.0 Authorization Framework | 2012-10 | Proposed Standard | 8252, 8996, 9700이 갱신 |
| 6750 | Bearer Token Usage | 2012-10 | Proposed Standard | 8996, 9700이 갱신 |
| 7009 | Token Revocation | 2013-08 | Proposed Standard | |
| 7515 | JSON Web Signature (JWS) | 2015-05 | Proposed Standard | |
| 7517 | JSON Web Key (JWK) | 2015-05 | Proposed Standard | |
| 7518 | JSON Web Algorithms (JWA) | 2015-05 | Proposed Standard | 9864가 갱신 |
| 7519 | JSON Web Token (JWT) | 2015-05 | Proposed Standard | 7797, 8725가 갱신 |
| 7521 | Assertion Framework | 2015-05 | Proposed Standard | 10070이 갱신 |
| 7523 | JWT Profile for Client Authentication and Authorization Grants | 2015-05 | Proposed Standard | 10070이 갱신 |
| 7591 | Dynamic Client Registration (DCR) | 2015-07 | Proposed Standard | |
| 7592 | DCR Management | 2015-07 | **Experimental** | |
| 7636 | PKCE | 2015-09 | Proposed Standard | |
| 7662 | Token Introspection | 2015-10 | Proposed Standard | |
| 8252 | OAuth 2.0 for Native Apps | 2017-10 | BCP 212 | 6749를 갱신 |
| 8414 | Authorization Server Metadata | 2018-06 | Proposed Standard | |
| 8628 | Device Authorization Grant | 2019-08 | Proposed Standard | |
| 8693 | Token Exchange | 2020-01 | Proposed Standard | |
| 8705 | Mutual-TLS | 2020-02 | Proposed Standard | |
| 8707 | Resource Indicators | 2020-02 | Proposed Standard | |
| 9068 | JWT Profile for Access Tokens | 2021-10 | Proposed Standard | |
| 9101 | JWT-Secured Authorization Request (JAR) | 2021-08 | Proposed Standard | |
| 9126 | Pushed Authorization Requests (PAR) | 2021-09 | Proposed Standard | 10070이 갱신 |
| 9207 | Authorization Server Issuer Identification (iss) | 2022-03 | Proposed Standard | |
| 9396 | Rich Authorization Requests (RAR) | 2023-05 | Proposed Standard | |
| 9449 | DPoP | 2023-09 | Proposed Standard | |
| 9470 | Step Up Authentication Challenge | 2023-09 | Proposed Standard | |
| 9635 | GNAP | 2024-10 | Proposed Standard | |
| 9767 | GNAP Resource Server Connections | 2025-04 | Proposed Standard | |
| 9700 | Best Current Practice for OAuth 2.0 Security | 2025-01 | BCP 240 | 6749, 6750, 6819를 갱신 |
| 9728 | Protected Resource Metadata | 2025-04 | Proposed Standard | |

- GNAP 작업 그룹은 일을 마치고 닫혔다(Concluded). 출처: https://datatracker.ietf.org/wg/gnap/about/
- GNAP은 OAuth의 확장도, 다음 판도 아니다. 원문: "GNAP is not an extension of OAuth 2.0 and is not intended to be directly compatible with OAuth 2.0." (https://www.rfc-editor.org/rfc/rfc9635.html#section-1)

### A-2. 2025~2026년에 새로 나온 관련 RFC

| RFC | 제목 | 날짜 | 상태 | 한 줄 뜻 |
|---|---|---|---|---|
| 9701 | JWT Response for OAuth Token Introspection | 2025-01 | Proposed Standard | 인트로스펙션 응답을 서명된 JWT로 받는다 |
| 9864 | Fully-Specified Algorithms for JOSE and COSE | 2025-10 | Proposed Standard | EdDSA 대신 Ed25519, Ed448이라는 이름을 쓴다 |
| 9901 | Selective Disclosure for JWTs (SD-JWT) | 2025-11 | Proposed Standard | JWT의 클레임을 골라서 보여 준다 |
| 9964 | ML-DSA for JOSE and COSE | 2026-05 | Proposed Standard | 양자 내성 서명을 JWT에 쓴다 |
| **10017** | OAuth 2.0 for Browser-Based Applications | 2026-08 | BCP 212 | 브라우저 앱의 세 구조와 요구 사항 |
| **10027** | Security of Cross-Device Flows | 2026-08 | BCP 247 | Device Flow, QR 로그인 같은 기기 사이 흐름의 위험과 대책 |
| **10070** | Updates to JWT Client Authentication and Assertion-Based Grants | 2026-11 | Proposed Standard | 클라이언트 인증 JWT의 aud를 issuer 하나로 고정 |
| **10092** | OAuth Identity and Authorization Chaining Across Domains | 2026-12 | Proposed Standard | 다른 신뢰 영역의 API를 부를 때 신원과 인가를 이어 준다 |

출처: 위와 같은 `https://www.rfc-editor.org/info/rfc번호`. 작업 그룹 문서 목록: https://datatracker.ietf.org/wg/oauth/documents/

### A-3. 아직 초안인 것 (2026-12-22 기준)

| 초안 | 최신 판과 문서 날짜 | 단계 |
|---|---|---|
| OAuth 2.1 (draft-ietf-oauth-v2-1) | 18판, 2026-12-11 (2027-06-14 만료) | 작업 그룹 문서. 작업 그룹 목표는 "2026년 12월 IESG 제출" |
| JWT BCP 개정 (draft-ietf-oauth-rfc8725bis) | 10판, 2026-08-21 | **승인됨**, RFC 편집 대기 |
| Token Status List (draft-ietf-oauth-status-list) | 22판, 2026-12-15 | **승인됨**, RFC 편집 마지막 검토 |
| SD-JWT VC (draft-ietf-oauth-sd-jwt-vc) | 28판, 2026-11-30 | **승인됨**, RFC 편집 대기 |
| none, RSA1_5 폐기 (draft-ietf-jose-deprecate-none-rsa15) | 08판, 2026-11-01 | **승인됨**, RFC 편집 대기 |
| 쿠키 새 규격 (draft-ietf-httpbis-rfc6265bis) | 22판, 2025-12-01 | **승인됨**, RFC 편집 대기 |
| Client ID Metadata Document (CIMD) | 03판, 2026-11-02 | 작업 그룹 문서 |
| Attestation-Based Client Authentication | 12판, 2026-10-13 | 작업 그룹 합의, 제출 준비 |
| Transaction Tokens | 11판, 2026-07-30 | 작업 그룹 합의, 제출 준비 |
| OAuth 2.0 for First-Party Applications | 04판, 2026-07-01 | 작업 그룹 합의, 제출 준비 |
| Identity Assertion JWT Authorization Grant (ID-JAG, 다른 이름 Cross-App Access) | 06판, 2026-10-31 | 작업 그룹 문서 |
| 보안 BCP 보충 (draft-ietf-oauth-security-topics-update) | 03판, 2026-07-06 | 작업 그룹 문서 |
| Refresh Token and Authorization Expiration | 03판, 2026-07-06 | 작업 그룹 문서 |
| OAuth Actor Profile for Delegation | 00판, 2026-12-18 | 작업 그룹 문서 |

출처: https://datatracker.ietf.org/wg/oauth/documents/ , https://datatracker.ietf.org/wg/oauth/about/ (목표 일정), https://datatracker.ietf.org/doc/draft-ietf-jose-deprecate-none-rsa15/ , https://datatracker.ietf.org/doc/draft-ietf-httpbis-rfc6265bis/

OAuth 2.1의 진행: 2026-12-13에 HTTP 분야 조기 검토가 "Ready with Issues"로 끝났다. 작업 그룹 최종 의견 수렴(Last Call) 기록은 이력에서 찾지 못했다. (https://datatracker.ietf.org/doc/draft-ietf-oauth-v2-1/history/)

### A-4. 새 규격이 말하는 것

**RFC 10070: 클라이언트 인증 JWT의 aud** (https://www.rfc-editor.org/rfc/rfc10070.html)
- 배경: 규격마다 aud에 넣을 값이 달랐다. 악의적인 인가 서버가 자기 메타데이터의 토큰 엔드포인트를 정직한 서버의 주소로 적으면, 클라이언트가 정직한 서버에서도 통하는 인증 JWT를 만들어 악의적인 서버에 보내게 된다. 슈투트가르트 대학 연구자들이 찾아 2025년 1월 작업 그룹에 알렸다.
- 새 규칙: 클라이언트 인증용 JWT(private_key_jwt, client_secret_jwt)의 aud는 인가 서버의 issuer 식별자 **하나만** 쓴다(MUST). 토큰 엔드포인트 주소를 쓰면 안 된다(MUST NOT). 서버는 어기는 JWT를 거절한다(MUST).
- `typ` 헤더에 `client-authentication+jwt`를 넣는다(SHOULD). 다만 typ이 없다고 서버가 거절하는 것은 권하지 않는다.
- 인가 그랜트로 쓰는 JWT(jwt-bearer 그랜트)는 issuer와 토큰 엔드포인트 가운데 어느 쪽이든 된다. 두 경우를 섞어 설명하지 않는다.
- PAR 요청의 클라이언트 인증에도 같은 규칙이 적용된다. SAML 단언을 클라이언트 인증에 쓰는 일은 새 앱에서 금지했다.

**RFC 10027: 기기 사이 흐름** (https://www.rfc-editor.org/rfc/rfc10027.html#section-2)
- 문제: QR 코드나 코드가 "인증되지 않은 통로"로 옮겨진다. 공격자가 자기 기기에서 시작한 흐름의 코드를 피해자에게 보내 승인받을 수 있다. 비밀번호를 훔치지 않고 승인만 받으므로 다중 인증을 켜도 뚫린다.
- 요구: 도입 전에 위험 평가를 한다(MUST). 위험을 줄일 수 없으면 쓰지 않는다(SHOULD). 문서가 든 대책을 고른다(MUST). 가능하면 두 기기가 가까이 있는지 확인하는 대책을 넣는다(SHOULD).
- Device Flow(RFC 8628)는 다른 기기 사이 규격을 쓸 수 없을 때만 쓰고, 민감하거나 값나가는 자원에는 피하며, 같은 기기 안에서는 쓰지 말라고 한다. 원문: "Only use this protocol if other cross-device protocols are not viable due to device or system constraints." (https://www.rfc-editor.org/rfc/rfc10027.html#section-6.2.1.5)
- 고르는 순서: FIDO 기기 사이 인증이 가장 안전하고, 안 되면 CIBA, 그다음이 대책을 붙인 Device Flow다. (https://www.rfc-editor.org/rfc/rfc10027.html#section-6.2.4)
- 대책의 예: 가까이 있는지 확인, 짧은 수명의 코드, 한 번만 쓰는 코드, 믿는 기기나 망으로 제한, 스코프 줄이기.

**RFC 10092: 도메인 사이 잇기** (https://www.rfc-editor.org/rfc/rfc10092.html#section-2.1)
- A 도메인의 클라이언트가 자기 인가 서버에 토큰을 내고 Token Exchange로 "B 도메인용 JWT 인가 그랜트"를 받는다. 그것을 B 도메인의 인가 서버에 내서 B의 액세스 토큰을 받는다. 도메인을 넘을 때마다 같은 방법을 되풀이한다.
- 두 인가 서버 사이에 신뢰 관계(보통 공개 키 교환)가 미리 있어야 한다.

**Client ID Metadata Document (초안)** (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-client-id-metadata-document-03#section-4)
- client_id 자리에 https 주소를 쓰고, 그 주소에 클라이언트 정보(JSON)를 올려 둔다. 인가 서버가 그 문서를 읽어 간다. 미리 등록할 필요가 없다.
- 문서 안의 client_id는 문서의 주소와 정확히 같아야 한다(MUST). 누구나 볼 수 있는 문서이므로 client_secret이나 대칭 키 방식 인증을 넣을 수 없다(MUST NOT).
- 인가 서버는 메타데이터 `client_id_metadata_document_supported`로 지원 여부를 알린다.

**보안 BCP 보충 (초안)** (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-security-topics-update-03#section-2)
- RFC 9700 뒤에 알려진 공격을 더한다. 하나는 위의 aud 문제(audience injection), 다른 하나는 여러 도구를 한 클라이언트에 연결하는 플랫폼(AI 에이전트 서비스 등)을 노리는 계정 탈취(COAT)다.

**그 밖의 초안 한 줄 뜻**
- Token Status List: 이미 내준 토큰의 상태(폐기 등)를 압축된 목록으로 알린다. (https://datatracker.ietf.org/doc/draft-ietf-oauth-status-list/)
- Attestation-Based Client Authentication: 앱 인스턴스가 진짜인지 증명서로 보인다. 모바일 앱처럼 비밀을 지킬 수 없는 클라이언트를 돕는다. (https://datatracker.ietf.org/doc/draft-ietf-oauth-attestation-based-client-auth/)
- Transaction Tokens: 한 요청이 내부 서비스 여럿을 거칠 때 사용자, 워크로드, 인가 맥락을 지닌 짧은 토큰을 넘긴다. (https://datatracker.ietf.org/doc/draft-ietf-oauth-transaction-tokens/)
- Refresh Token Expiration: 토큰 응답에 리프레시 토큰의 만료를 알리는 값을 더한다. 지금은 표준 값이 없다. (https://datatracker.ietf.org/doc/draft-ietf-oauth-refresh-token-expiration/)

### A-5. 확장 규격의 핵심 값

| 규격 | 핵심 |
|---|---|
| PAR (9126) | 파라미터를 백채널로 먼저 보내고 `request_uri`와 `expires_in`을 받는다. 수명은 서버가 정하며 예로 5~600초를 든다. 메타데이터 `require_pushed_authorization_requests` (https://www.rfc-editor.org/rfc/rfc9126.html#section-2.2) |
| JAR (9101) | 인가 요청을 서명된 JWT로 보낸다. 미디어 타입 `application/oauth-authz-req+jwt` (https://www.rfc-editor.org/rfc/rfc9101.html) |
| RAR (9396) | `authorization_details` 배열로 자세한 권한을 요청한다. 각 객체에 `type`이 필수. 오류 코드 `invalid_authorization_details` (https://www.rfc-editor.org/rfc/rfc9396.html#section-2) |
| iss (9207) | 인가 응답의 `iss`를 기억해 둔 issuer와 단순 문자열로 비교한다. 다르면 거절한다(MUST) (https://www.rfc-editor.org/rfc/rfc9207.html#section-2.4) |
| Resource Indicators (8707) | `resource` 파라미터로 토큰을 쓸 곳을 알린다. 오류 코드 `invalid_target` (https://www.rfc-editor.org/rfc/rfc8707.html#section-2) |
| DPoP (9449) | 증명 JWT: 헤더 `typ=dpop+jwt`, `alg`(비대칭만), `jwk`(공개 키). 본문 `jti`, `htm`, `htu`, `iat`, 자원 요청에는 `ath`(액세스 토큰 해시), 서버가 주면 `nonce` (https://www.rfc-editor.org/rfc/rfc9449.html#section-4.2) |
| mTLS (8705) | 토큰의 `cnf`에 인증서 지문 `x5t#S256`을 넣는다. 인증 방식 `tls_client_auth`, `self_signed_tls_client_auth` (https://www.rfc-editor.org/rfc/rfc8705.html#section-3.1) |
| Step-up (9470) | 자원 서버가 401과 `insufficient_user_authentication`으로 답하고 `acr_values`, `max_age`로 필요한 수준을 알린다 (https://www.rfc-editor.org/rfc/rfc9470.html#section-3) |
| 자원 서버 메타데이터 (9728) | `/.well-known/oauth-protected-resource`에 둔다. 401 응답의 `WWW-Authenticate`에 `resource_metadata`로 주소를 알릴 수 있다 (https://www.rfc-editor.org/rfc/rfc9728.html#section-5.1) |
| 인가 서버 메타데이터 (8414) | `/.well-known/oauth-authorization-server`. 받은 `issuer`가 요청에 쓴 값과 똑같지 않으면 버린다(MUST NOT 사용) (https://www.rfc-editor.org/rfc/rfc8414.html#section-3.3) |
| JWT 액세스 토큰 (9068) | `typ=at+jwt`. 필수 클레임 iss, exp, aud, sub, client_id, iat, jti. none 금지, RS256 지원 필수 (https://www.rfc-editor.org/rfc/rfc9068.html#section-2) |
| Token Exchange (8693) | grant_type `urn:ietf:params:oauth:grant-type:token-exchange`. 위임(누가 대신하는지 남김)과 대행(그 사람인 것처럼 보임)을 구분한다 (https://www.rfc-editor.org/rfc/rfc8693.html#section-1.1) |

DPoP에서 놓치기 쉬운 점: 공개 클라이언트의 리프레시 토큰은 DPoP 키에 묶이지만, 비밀을 가진 클라이언트의 리프레시 토큰은 이미 클라이언트 인증에 묶여 있어 DPoP 키에 묶지 않는다. (https://www.rfc-editor.org/rfc/rfc9449.html#section-5)

---

## B. OAuth 2.1 초안과 보안 모범 사례

### B-1. OAuth 2.1이 2.0에서 바꾼 것 (18판 10절, 11가지)

출처: https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-10 . 원문은 이 목록이 규범이 아니라 요약이라고 밝힌다.

| # | OAuth 2.0에서는 | OAuth 2.1 초안에서는 |
|---|---|---|
| 1 | PKCE가 별도 확장이었다 | Authorization Code의 기본이다. 클라이언트는 써야 하고(MUST) 서버는 강제해야 한다(MUST). 예외는 비밀을 가진 클라이언트가 OIDC nonce를 제대로 쓴다고 믿을 근거가 있을 때뿐이며, 그때도 PKCE를 권한다 |
| 2 | 주소 일부만 등록할 수도 있었다 | redirect_uri를 정확한 문자열로 비교한다. 루프백 주소의 포트만 예외 |
| 3 | Implicit(response_type=token)이 있었다 | 뺐다 |
| 4 | 액세스 토큰에 보이는 ASCII 문자를 아무거나 쓸 수 있었다 | token68 문자만 쓴다. HTTP 인증 헤더에 언제나 실을 수 있게 하려는 것. JWT는 그대로 맞는다 |
| 5 | ROPC(사용자 비밀번호를 앱이 받는 그랜트)가 있었다 | 뺐다 |
| 6 | 토큰을 주소의 쿼리에 실을 수 있었다 | 뺐다. 헤더나 본문만 남았다 |
| 7 | 공개 클라이언트의 리프레시 토큰에 특별한 조건이 없었다 | 발신자에 묶거나 한 번만 쓰게 한다 |
| 8 | (없음) | 브라우저 앱의 리프레시 토큰에 수명 제한을 둔다(RFC 10017) |
| 9 | 인가 요청에 redirect_uri를 넣었으면 토큰 요청에도 넣어야 했다 | 토큰 요청에서 뺐다. PKCE가 같은 공격을 막는다 |
| 10 | 클라이언트 비밀은 Basic 헤더가 필수, 본문은 비권장이었다 | 본문 전송 지원이 필수(MUST), Basic은 선택(MAY). 뒤집혔다 |
| 11 | PKCE에 plain과 S256이 있었다 | plain을 없앴다. S256만 남았다 |

판마다 달라졌으므로 "몇 가지"라고 쓸 때는 판을 밝힌다. 14~15판 8가지, 16판(2026-09-03) 9가지(11번 추가), 17판(2026-10-31) 10가지(8번 추가), 18판(2026-12-11) 11가지(4번 추가).

### B-2. 목록에는 없지만 본문에서 달라진 것

- **iss 응답 파라미터가 필수**다. 인가 서버는 성공 응답과 오류 응답 모두에 iss를 넣는다(REQUIRED). 클라이언트는 mix-up 방어 방법을 고를 수 있다. 16판에서 들어갔다. (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-4.1.2)
- **state는 OPTIONAL**이다(2.0에서는 RECOMMENDED). CSRF 방어 자체는 여전히 MUST다. 서버가 PKCE를 지원함을 확인했으면 PKCE에 기대도 되고, OIDC에서는 nonce가 막아 주며, 둘 다 아니면 한 번 쓰는 state를 반드시 쓴다. (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-2.3.3)
- **코드 재사용 때의 폐기 조건**이 자세해졌다. 두 번째 요청이 다른 값까지 모두 유효할 때만 이미 내준 토큰을 폐기한다(SHOULD). code_verifier나 클라이언트 인증이 틀린 재사용 요청에 토큰을 폐기하지는 않는다(SHOULD NOT). 공격자가 남의 토큰을 일부러 폐기시키는 일을 막으려는 것이다. (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-7.5.3)
- 비대칭 키 방식의 클라이언트 인증(mTLS, private_key_jwt)을 권한다(RECOMMENDED). aud는 RFC 10070을 따른다(MUST). (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-2.4)
- 리프레시 토큰을 줄지는 위험 평가와 정책으로 정한다(MUST). (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-3.2.3)
- 동의 화면을 노린 피싱(consent phishing) 절이 생겼다. 피싱에 강한 인증(passkey 등)을 써도 이 공격은 막지 못한다고 분명히 적는다. (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-7.9)
- 한 서버가 2.0과 2.1 클라이언트를 함께 지원할 수 있다. 어느 규칙을 쓸지는 클라이언트별 설정으로 정하며, 판을 알리는 신호는 없다. (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-1.8)

### B-3. RFC 9700의 요구 사항

출처: https://www.rfc-editor.org/rfc/rfc9700.html . 괄호 안은 절 번호다.

| 주제 | MUST / MUST NOT | SHOULD / RECOMMENDED |
|---|---|---|
| redirect_uri 비교 | 인가 서버는 정확한 문자열로 비교한다. 네이티브 앱의 localhost 주소는 포트만 다를 수 있다 (2.1, 4.1.3) | |
| http 주소 | 인가 서버는 http redirect_uri를 허용하지 않는다. 네이티브 앱의 루프백만 예외 (2.6) | |
| PKCE | 공개 클라이언트는 쓴다. 인가 서버는 지원하고, code_challenge가 왔으면 code_verifier를 강제한다. code_challenge 없이 시작한 흐름에 code_verifier가 오면 거절한다(다운그레이드 방지). 지원 여부를 알릴 방법을 둔다 (2.1.1, 4.8.2) | 비밀을 가진 클라이언트도 쓴다(RECOMMENDED). S256을 쓴다. 메타데이터 `code_challenge_methods_supported`로 알린다 |
| CSRF와 state | 클라이언트는 CSRF를 막는다. PKCE도 nonce도 못 쓰면 한 번 쓰는 state를 브라우저에 묶어 쓴다. state에 앱 상태를 담으면 변조를 막는다 (2.1, 4.7.1) | state는 처음 쓴 뒤 무효로 만든다 (4.2.4) |
| nonce | PKCE 대신 nonce를 쓰는 비밀 보유 OIDC 클라이언트는 토큰 엔드포인트에서 받은 ID 토큰의 nonce를 검증하고, 통과하기 전에는 어떤 토큰도 쓰지 않는다 (4.5.3.2). PKCE challenge와 nonce는 요청마다 새로 만들고 브라우저에 묶는다 (2.1.1) | |
| Implicit | (금지가 아님) | 쓰지 않는다(**SHOULD NOT**). 토큰 주입과 유출을 막은 경우만 예외. 대신 code를 쓴다(SHOULD) (2.1.2) |
| ROPC | 쓰면 안 된다(**MUST NOT**) (2.4) | |
| 리프레시 토큰 | 공개 클라이언트용은 발신자에 묶거나 회전시킨다. 동의받은 스코프와 자원 서버에 묶는다. 발급 여부를 위험 평가로 정한다 (2.2.2, 4.14.2) | 오래 안 쓰면 만료시킨다. 비밀번호 변경이나 로그아웃 때 폐기해도 된다(MAY) |
| 발신자 제한 토큰 | | mTLS나 DPoP으로 액세스 토큰을 발신자에 묶는다 (2.2.1) |
| audience 제한 | 자원 서버는 자기 것이 아닌 토큰을 거절한다 (2.3) | 토큰을 특정 자원 서버로 제한하고 권한을 최소로 한다 |
| mix-up 방어 | 인가 서버가 둘 이상이면 방어가 필수다. 요청마다 issuer를 저장해 브라우저에 묶고 응답과 비교한다 (2.1, 4.4.2) | iss 파라미터(RFC 9207)나 ID 토큰의 iss를 쓴다. 서버마다 다른 redirect_uri를 쓰는 방법은 다른 길이 없을 때만 |
| 307 리다이렉트 | 사용자 비밀번호가 담길 수 있는 요청을 307로 넘기지 않는다. 307은 POST 본문을 그대로 다음 주소로 보내기 때문이다 (4.12) | 303을 쓴다 |
| 클릭재킹 | 인가 서버는 막는다 (4.16) | CSP Level 2 이상(frame-ancestors)을 X-Frame-Options 등과 함께 쓴다 |
| open redirector | 클라이언트와 인가 서버 모두 만들지 않는다 (2.1, 4.11). 인가 서버는 먼저 사용자를 인증한 뒤 이동시킨다 | 믿는 redirect_uri일 때만 자동으로 이동시킨다 |
| 토큰을 주소에 싣기 | 클라이언트는 쿼리로 보내지 않는다 (4.3.2) | |
| 클라이언트 인증 | | 가능하면 강제하고, 비대칭 방식을 쓴다 (2.5) |
| 메타데이터 | | 인가 서버는 RFC 8414 메타데이터를 내고 클라이언트는 그것으로 설정한다 (2.6) |
| postMessage | 상대 origin을 정확히 확인하고 `*`를 쓰지 않는다 (4.17.2) | |
| CORS | 인가 엔드포인트에서는 지원하지 않는다 (2.6) | |

회전의 동작: 옛 리프레시 토큰이 다시 쓰이면 서버는 공격자와 정상 앱 가운데 누가 쓴 것인지 모르므로 지금 쓰는 토큰까지 폐기한다. 정상 앱은 다시 로그인해야 한다. (https://www.rfc-editor.org/rfc/rfc9700.html#section-4.14.2)

### B-4. RFC 10017: 브라우저 앱의 요구 사항

출처: https://www.rfc-editor.org/rfc/rfc10017.html

세 구조와 판단

| 구조 | 토큰을 쥐는 곳 | XSS가 나면 | 규격의 판단 |
|---|---|---|---|
| BFF(백엔드가 토큰을 쥐고 요청을 대신 보냄) | 백엔드만 | 토큰은 못 훔친다. 피해자 브라우저로 요청을 대신 보내는 일은 가능 | 업무용, 민감한 앱, 개인정보를 다루는 앱에 강하게 권고 (6.1.4.3) |
| 토큰을 넘겨주는 백엔드 | 리프레시 토큰은 백엔드, 액세스 토큰은 브라우저 | 액세스 토큰을 훔칠 수 있다 | BFF와 브라우저 클라이언트의 중간 (6.2) |
| 브라우저가 직접 OAuth 클라이언트 | 브라우저 | 토큰을 훔치고 새로 발급받을 수도 있다 | 업무용, 민감한 앱, 개인정보를 다루는 앱에 권하지 않음 (6.3.4.3) |

규칙

- 브라우저 앱은 Implicit을 쓰면 안 된다(**MUST NOT**). 인가 서버도 인가 응답에 액세스 토큰을 담으면 안 된다. RFC 9700의 SHOULD NOT보다 세다. (https://www.rfc-editor.org/rfc/rfc10017.html#section-7.2)
- 브라우저의 공개 클라이언트는 PKCE를 쓰고 서버는 강제한다(MUST). (6.3.2.1)
- 리프레시 토큰: 회전하거나 발신자에 묶고(MUST), 최대 수명이나 미사용 만료를 두며(MUST), 회전해도 처음 정한 만료를 넘기지 않는다(MUST NOT). 인가 서버의 로그인 세션 수명과 잇는다(SHOULD). 예: 처음에 8시간짜리였으면 10분 뒤 새 토큰은 7시간 50분짜리다. (https://www.rfc-editor.org/rfc/rfc10017.html#section-6.3.2.3)
- BFF 쿠키: Secure와 HttpOnly는 MUST. SameSite=Strict, Path=/, Domain 생략, `__Host-Http-` 같은 접두사는 SHOULD. (https://www.rfc-editor.org/rfc/rfc10017.html#section-6.1.3.2)
- BFF는 CSRF 방어를 둔다(MUST). 사용자 정의 헤더를 요구해 CORS 사전 요청을 일으키는 방법을 예로 든다. 대신 보내는 대상 주소는 허용 목록으로 제한한다(MUST). (6.1.3.3, 6.1.3.6)
- JavaScript가 쿠키에 토큰을 저장하는 것은 권하지 않는다(NOT RECOMMENDED). (8.1)
- 저장소 비교: localStorage는 새로 고침과 탭을 넘어 남는다. sessionStorage는 탭 하나에 묶인다. IndexedDB는 탭과 Service Worker가 함께 쓴다. 어느 것도 XSS로 인한 토큰 유출을 완전히 막지 못한다. (https://www.rfc-editor.org/rfc/rfc10017.html#section-8.5)
- 숨은 iframe으로 새 토큰을 받는 공격은 토큰 보관 방법, 짧은 수명, 회전, DPoP로도 막지 못한다. 공격자가 자기 키로 새 흐름을 시작하기 때문이다. (https://www.rfc-editor.org/rfc/rfc10017.html#section-5.1.3)
- 프런트와 API가 같은 도메인에 있는 단순한 앱이라면 OAuth 없이 서버 세션과 쿠키로 충분할 수 있다고 적는다. 로그인만 OIDC에 맡기면 된다. (https://www.rfc-editor.org/rfc/rfc10017.html#section-7.1)

---

## C. RFC의 정확한 값

### C-1. 인가 코드 (RFC 6749 4.1.2)
- 발급 뒤 짧게 만료해야 한다(MUST). 최대 10분을 권한다(RECOMMENDED).
- 클라이언트는 한 번만 쓴다(MUST NOT 재사용). 두 번 쓰이면 서버는 요청을 거절하고(MUST), 가능하면 그 코드로 내준 토큰을 모두 폐기한다(SHOULD).
- 코드는 클라이언트 식별자와 redirect_uri에 묶인다.
- 토큰과 코드의 추측 확률은 2^-128 이하여야 하고(MUST) 2^-160 이하가 좋다(SHOULD).
- 출처: https://www.rfc-editor.org/rfc/rfc6749.html#section-4.1.2 , https://www.rfc-editor.org/rfc/rfc6749.html#section-10.10
- 비교: FAPI 2.0은 코드의 최대 수명을 60초로 못 박는다. (https://openid.net/specs/fapi-security-profile-2_0-final.html)

### C-2. 인가 엔드포인트의 오류 (RFC 6749 4.1.2.1)

redirect_uri가 틀렸거나 client_id가 없거나 틀리면 **redirect_uri로 돌려보내지 않는다**(MUST NOT). 사용자에게 직접 알린다. 그 밖의 오류는 redirect_uri의 쿼리에 `error`를 붙여 돌려보낸다.

| 코드 | 뜻 |
|---|---|
| invalid_request | 필수 파라미터가 없거나 값이 틀렸거나 두 번 들어 있다 |
| unauthorized_client | 이 클라이언트는 이 방법으로 코드를 요청할 수 없다 |
| access_denied | 사용자나 인가 서버가 거부했다 |
| unsupported_response_type | 서버가 이 방법을 지원하지 않는다 |
| invalid_scope | 스코프가 틀렸거나 모르는 값이다 |
| server_error | 서버 안의 예기치 못한 오류. 리다이렉트로는 500을 줄 수 없어 만든 코드 |
| temporarily_unavailable | 과부하나 점검. 같은 까닭으로 503 대신 쓴다 |

- `state`를 보냈으면 오류 응답에도 같은 값이 돌아온다(REQUIRED).
- PKCE를 요구하는 서버에 code_challenge가 없거나 지원하지 않는 방식이면 invalid_request다. (https://www.rfc-editor.org/rfc/rfc7636.html#section-4.4.1)
- OIDC가 더한 코드: interaction_required, login_required, account_selection_required, consent_required, invalid_request_uri, invalid_request_object, request_not_supported, request_uri_not_supported, registration_not_supported. (https://openid.net/specs/openid-connect-core-1_0.html#AuthError)
- OAuth 2.1 초안 18판은 invalid_client를 더했다.
- 출처: https://www.rfc-editor.org/rfc/rfc6749.html#section-4.1.2.1

### C-3. 토큰 엔드포인트의 오류 (RFC 6749 5.2)

기본은 HTTP 400과 JSON 본문이다.

| 코드 | 뜻 |
|---|---|
| invalid_request | 파라미터가 없거나 반복되거나, 클라이언트 인증 방법을 둘 이상 썼다 |
| invalid_client | 클라이언트 인증 실패. Authorization 헤더로 인증했으면 401과 WWW-Authenticate로 답한다(MUST) |
| invalid_grant | 코드나 리프레시 토큰이 틀렸거나 만료, 폐기되었거나, redirect_uri가 다르거나, 다른 클라이언트에게 준 것이다. PKCE 검증 실패도 여기다 |
| unauthorized_client | 이 클라이언트는 이 그랜트를 쓸 수 없다 |
| unsupported_grant_type | 서버가 이 그랜트를 모른다 |
| invalid_scope | 스코프가 틀렸거나 사용자가 허락한 범위를 넘는다 |

- 토큰이 든 응답에는 `Cache-Control: no-store`를 넣는다(MUST).
- 출처: https://www.rfc-editor.org/rfc/rfc6749.html#section-5.2 , https://www.rfc-editor.org/rfc/rfc7636.html#section-4.6

자원 서버의 오류 (RFC 6750 3.1): invalid_request는 400, invalid_token(만료, 폐기, 훼손)은 401, insufficient_scope는 403. 인증 정보가 아예 없는 요청에는 오류 코드를 넣지 않고 `WWW-Authenticate: Bearer`만 준다(SHOULD NOT). (https://www.rfc-editor.org/rfc/rfc6750.html#section-3.1)

### C-4. expires_in과 scope 응답 규칙
- `expires_in`: 응답을 만든 때부터 액세스 토큰이 살아 있는 **초**다. 만료 시각이 아니다. RECOMMENDED이며, 빼면 서버가 다른 방법으로 알리거나 기본값을 문서에 적는다(SHOULD). (https://www.rfc-editor.org/rfc/rfc6749.html#section-5.1)
- OAuth 2.1 초안은 서버가 더 일찍 만료시킬 수 있으므로 클라이언트가 그 시간만큼 유효하리라 기대하면 안 된다고 덧붙인다(MUST NOT).
- 서버는 요청한 스코프를 일부 또는 전부 무시할 수 있다(MAY). 내준 스코프가 요청과 다르면 응답에 `scope`를 **반드시** 넣는다(MUST). 같으면 빼도 된다. (https://www.rfc-editor.org/rfc/rfc6749.html#section-3.3)
- 리프레시 때 `scope`로 범위를 줄일 수는 있어도 처음 허락받지 않은 스코프를 더할 수는 없다(MUST NOT). 빼면 처음 범위와 같다고 본다. (https://www.rfc-editor.org/rfc/rfc6749.html#section-6)
- 새 리프레시 토큰을 받으면 옛것을 버린다(MUST). Client Credentials에는 리프레시 토큰을 주지 않는다(SHOULD NOT). (https://www.rfc-editor.org/rfc/rfc6749.html#section-4.4.3)

### C-5. PKCE (RFC 7636)
- `code_verifier`: 43~128자. 문자는 `A-Z a-z 0-9 - . _ ~`. 32바이트 난수를 base64url로 바꾼 43자를 권한다(RECOMMENDED). 요청마다 새로 만든다. (https://www.rfc-editor.org/rfc/rfc7636.html#section-4.1)
- S256: `BASE64URL-ENCODE(SHA256(ASCII(code_verifier)))`. 채움 문자(=)는 넣지 않는다.
- S256을 쓸 수 있으면 S256을 써야 한다(MUST). 서버는 S256을 구현해야 한다. `code_challenge_method`를 빼면 **plain**으로 본다. 그래서 이 값을 빠뜨리면 검증이 실패한다. (https://www.rfc-editor.org/rfc/rfc7636.html#section-4.3)
- 값이 다르면 토큰 엔드포인트가 invalid_grant를 준다(MUST).
- 검산용 예(부록 B): verifier `dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk` → challenge `E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM`. (https://www.rfc-editor.org/rfc/rfc7636.html#appendix-B)

### C-6. Basic 인증의 인코딩
- client_id와 client_secret을 **각각** `application/x-www-form-urlencoded`로 인코딩한 다음 `아이디:비밀`로 잇고 Base64로 바꾼다. 비밀에 `+`, `%`, `:`, `/` 같은 문자가 있으면 이 단계를 빠뜨려 실패하기 쉽다. (https://www.rfc-editor.org/rfc/rfc6749.html#section-2.3.1)
- 2.0에서는 서버가 Basic을 지원해야 하고(MUST) 본문 전송은 권하지 않았다(NOT RECOMMENDED). 2.1 초안은 반대다. 인코딩 단계를 빠뜨리거나 다르게 구현한 곳이 많아 호환성 문제가 컸다고 까닭을 밝힌다. (https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-2.4.1)

### C-7. Device Flow (RFC 8628)
- 응답 값: `device_code`, `user_code`, `verification_uri`, `expires_in`은 필수. `verification_uri_complete`와 `interval`은 선택. (https://www.rfc-editor.org/rfc/rfc8628.html#section-3.2)
- `interval`이 없으면 5초로 본다(MUST).
- grant_type은 `urn:ietf:params:oauth:grant-type:device_code`.

| 오류 코드 | 클라이언트가 할 일 |
|---|---|
| authorization_pending | 사용자가 아직 끝내지 않았다. interval만큼 기다렸다가 다시 묻는다 |
| slow_down | 계속 묻되 간격을 **5초 늘린다**(MUST). 이후 요청에도 늘어난 간격을 쓴다 |
| access_denied | 거부되었다. 멈춘다 |
| expired_token | device_code가 만료되었다. 멈추고, 사용자가 다시 시작하게 한다 |

- 위 두 코드(authorization_pending, slow_down) 말고 다른 오류를 받으면 묻기를 멈춘다(MUST).
- 연결 시간 초과가 나면 스스로 간격을 늘린다(MUST). 두 배씩 늘리는 방법을 권한다.
- QR 코드(verification_uri_complete)를 쓰더라도 화면에 user_code를 보여 준다(MUST).
- 출처: https://www.rfc-editor.org/rfc/rfc8628.html#section-3.5

### C-8. 폐기 (RFC 7009)
- 리프레시 토큰 폐기는 지원해야 하고(MUST) 액세스 토큰 폐기는 지원하는 것이 좋다(SHOULD).
- 연쇄: **리프레시 토큰을 폐기하면** 같은 허락에서 나온 액세스 토큰도 함께 폐기하는 것이 좋다(SHOULD). **액세스 토큰을 폐기하면** 리프레시 토큰을 폐기해도 된다(MAY).
- 이미 무효인 토큰을 폐기해 달라고 해도 **200**이다. 클라이언트가 원한 결과가 이미 이루어졌기 때문이다.
- 추가 오류 코드 `unsupported_token_type`. 503이면 토큰이 아직 살아 있다고 보고 나중에 다시 한다.
- 자체 정보를 담은 토큰(JWT)은 자원 서버가 인가 서버에 묻지 않으므로 폐기가 바로 먹지 않는다. 별도 통신을 두거나 수명을 짧게 한다.
- 출처: https://www.rfc-editor.org/rfc/rfc7009.html#section-2.1 , https://www.rfc-editor.org/rfc/rfc7009.html#section-2.2 , https://www.rfc-editor.org/rfc/rfc7009.html#section-3

### C-9. 인트로스펙션 (RFC 7662)
- POST로 `token`을 보낸다. 호출하는 자원 서버도 인증해야 한다(MUST).
- 활성이 아니거나, 모르는 토큰이거나, 이 자원 서버가 볼 수 없는 토큰이면 **200과 `{"active": false}`**로 답한다(MUST). 까닭 같은 추가 정보는 넣지 않는다(SHOULD NOT). 오류가 아니다.
- `active`만 필수다. scope, client_id, username, exp, sub, aud, iss, jti 등은 선택이다.
- 응답을 캐시해도 되지만 `exp`를 넘겨 캐시하면 안 된다(MUST NOT). 캐시하는 동안에는 폐기된 토큰이 통할 수 있다.
- 출처: https://www.rfc-editor.org/rfc/rfc7662.html#section-2.2 , https://www.rfc-editor.org/rfc/rfc7662.html#section-4

---

## D. OpenID Connect

### D-1. 규격의 판과 국제 표준

| 규격 | 지금 판 | 날짜 |
|---|---|---|
| Core 1.0 | errata set 2 (정오표 2판 반영) | 2023-12-15 |
| Discovery 1.0 | errata set 2 | 2023-12-15 |
| Dynamic Client Registration 1.0 | errata set 2 | 2023-12-15 |
| Back-Channel Logout 1.0 | errata set 1 | 2023-12-15 |
| Front-Channel Logout 1.0 | Final | 2022-09-12 |
| RP-Initiated Logout 1.0 | Final | 2022-09-12 |
| Session Management 1.0 | Final | 2022-09-12 |

- **ISO/IEC 표준이 되었다.** 2024년에 아홉 개가 나왔다. Core는 ISO/IEC 26131:2024, Discovery 26132, 등록 26133, RP-Initiated 26134, Session Management 26135, Front-Channel 26136, Back-Channel 26137, 응답 타입 26138, Form Post 26139. (https://openid.net/developers/specs/)
- **ITU 표준이기도 하다.** Core 정오표 2판이 권고 X.1285로 나왔다. (https://openid.net/openid-connect-core-1-0-now-published-as-itu-standard/ , https://www.itu.int/rec/T-REC-X.1285/en)
- 규격 출처: https://openid.net/specs/openid-connect-core-1_0.html 등 각 규격의 첫머리

### D-2. ID 토큰

필수 클레임: `iss`, `sub`, `aud`, `exp`, `iat`. (https://openid.net/specs/openid-connect-core-1_0.html#IDToken)
- `sub`: 발급자 안에서 겹치지 않고 다시 쓰지 않는 값. ASCII 255자 이하. 대소문자를 구분한다.
- `aud`: 우리 client_id가 들어 있어야 한다. 문자열 하나 또는 배열이다.
- `auth_time`: max_age를 보냈으면 필수. `nonce`: 요청에 보냈으면 ID 토큰에 그대로 들어와야 한다(MUST).
- `acr`, `amr`, `azp`: 선택. azp는 규격 밖의 확장을 쓸 때만 나타나므로 확장을 안 쓰면 무시하라고 한다.
- ID 토큰의 만료는 우리 앱 로그인 세션의 수명과 **관계없다**고 규격이 직접 적는다.

검증 순서 (Core 3.1.3.7, Authorization Code Flow, 13단계): https://openid.net/specs/openid-connect-core-1_0.html#IDTokenValidation

| 순서 | 할 일 | 세기 |
|---|---|---|
| 1 | 암호화되어 있으면 푼다. 암호화를 약속했는데 안 되어 있으면 거절 | SHOULD(거절) |
| 2 | `iss`가 Discovery로 얻은 issuer와 정확히 같은지 본다 | MUST |
| 3 | `aud`에 우리 client_id가 있는지 본다. 없거나 믿지 않는 대상이 섞여 있으면 거절 | MUST |
| 4 | 확장 때문에 `azp`가 있으면 그 확장의 규칙대로 본다 | SHOULD |
| 5 | 4의 확인에는 `azp`가 우리 client_id인지 보는 일을 넣을 수 있다 | MAY(넣었으면 SHOULD) |
| 6 | 서명을 검증한다. 토큰 엔드포인트에서 직접 받은 경우에는 TLS 서버 검증으로 발급자 확인을 대신해도 된다(MAY). 다른 경로로 받은 토큰은 반드시 검증 | MUST |
| 7 | `alg`가 기본 RS256이거나 등록 때 정한 값인지 본다 | SHOULD |
| 8 | HS256 같은 MAC 방식이면 client_secret을 키로 쓴다 | |
| 9 | 지금이 `exp`보다 앞인지 본다(시계 차이 몇 분은 허용 가능) | MUST |
| 10 | `iat`가 너무 오래되었으면 거절할 수 있다 | 선택 |
| 11 | nonce를 보냈으면 `nonce`가 있고 같은지 본다 | MUST |
| 12 | acr을 요청했으면 `acr`이 알맞은지 본다 | SHOULD |
| 13 | auth_time을 요청했거나 max_age를 썼으면 `auth_time`을 보고 오래되었으면 다시 로그인시킨다 | SHOULD |

- 6단계의 예외가 있어도 실무에서는 늘 서명을 검증하는 편이 안전하다(추론. 라이브러리가 기본으로 해 준다).
- `alg: none`은 원칙적으로 금지다. 인가 엔드포인트에서 ID 토큰을 받지 않는 흐름이고, 클라이언트가 등록 때 none을 직접 요청한 경우만 예외다.
- 리프레시로 새 ID 토큰을 받으면 iss, sub, aud가 처음과 같아야 하고, auth_time은 처음 로그인 시각을 그대로 담으며, nonce는 없는 편이 맞다(SHOULD NOT). (https://openid.net/specs/openid-connect-core-1_0.html#RefreshTokenResponse)

사용자를 가리키는 값: **iss와 sub의 조합만** 안정된 식별자다. email, phone_number, preferred_username, name을 식별자로 쓰면 안 된다(MUST NOT). 발급자가 이메일을 다른 사람에게 다시 줄 수도 있다. (https://openid.net/specs/openid-connect-core-1_0.html#ClaimStability)

### D-3. 스코프와 클레임

| 스코프 | 받는 클레임 |
|---|---|
| openid | 필수. 이것이 없으면 OIDC 요청이 아니다. sub |
| profile | name, family_name, given_name, middle_name, nickname, preferred_username, profile, picture, website, gender, birthdate, zoneinfo, locale, updated_at |
| email | email, email_verified |
| address | address |
| phone | phone_number, phone_number_verified |
| offline_access | 리프레시 토큰 요청. 원칙적으로 prompt=consent와 함께 쓴다 |

- 액세스 토큰이 나오는 흐름(Authorization Code 포함)에서는 profile, email, address, phone의 클레임을 **UserInfo에서** 돌려준다. ID 토큰에 담길 것이라고 가정하면 안 된다. 응답 타입이 id_token뿐일 때만 ID 토큰에 담는다.
- 요청한 클레임을 안 줘도 오류가 아니다. 값이 없으면 null이 아니라 항목을 빼는 것이 맞다(SHOULD).
- 출처: https://openid.net/specs/openid-connect-core-1_0.html#ScopeClaims , https://openid.net/specs/openid-connect-core-1_0.html#OfflineAccess

### D-4. UserInfo
- `sub`는 언제나 돌려준다(MUST).
- UserInfo의 sub가 ID 토큰의 sub와 **정확히 같은지 확인해야 한다**(MUST). 다르면 UserInfo 값을 쓰면 안 된다(MUST NOT). 남의 액세스 토큰을 끼워 넣는 공격 때문이다.
- 출처: https://openid.net/specs/openid-connect-core-1_0.html#UserInfoResponse

### D-5. prompt, max_age, Discovery
- `prompt`는 none, login, consent, select_account. none은 화면을 띄우지 않고, 로그인이 안 되어 있으면 login_required 같은 오류를 준다. none을 다른 값과 함께 쓰면 오류다. (https://openid.net/specs/openid-connect-core-1_0.html#AuthRequest)
- `prompt=create`(가입 화면으로 보내기)는 따로 나온 Final 규격이다(2022-12-02). (https://openid.net/specs/openid-connect-prompt-create-1_0.html)
- `max_age`는 마지막 로그인 뒤 지난 초의 한도다. 넘으면 다시 로그인시켜야 한다(MUST). `max_age=0`은 `prompt=login`과 같다. 정오표 2판에서 분명해진 문장이다.
- Discovery 주소: issuer 뒤에 `/.well-known/openid-configuration`을 붙인다. 받은 issuer가 요청에 쓴 값, ID 토큰의 iss와 모두 같아야 한다(MUST). (https://openid.net/specs/openid-connect-discovery-1_0.html#ProviderConfigurationValidation)
- 필수 항목: issuer, authorization_endpoint, token_endpoint(Implicit만 쓰면 제외), jwks_uri, response_types_supported, subject_types_supported, id_token_signing_alg_values_supported. userinfo_endpoint는 필수가 아니라 권고다. (https://openid.net/specs/openid-connect-discovery-1_0.html#ProviderMetadata)
- 키 교체: 서명자는 새 키를 JWKS에 올리고 kid로 어느 키인지 알린다. 검증자는 모르는 kid를 보면 jwks_uri를 다시 읽는다. 물러난 키도 한동안 남겨 둔다(SHOULD). (https://openid.net/specs/openid-connect-core-1_0.html#RotateSigKeys)

### D-6. 로그아웃 규격

**RP-Initiated Logout** (https://openid.net/specs/openid-connect-rpinitiated-1_0.html#RPLogout)
- 앱이 사용자를 `end_session_endpoint`로 보낸다. `id_token_hint`는 권고, `post_logout_redirect_uri`는 미리 등록한 값과 정확히 같아야 한다.
- 만료된 ID 토큰도 hint로 받아 주는 것이 좋다(SHOULD).
- 서버는 사용자에게 서버에서도 로그아웃할지 묻는 것이 좋고(SHOULD), id_token_hint가 없거나 지금 사용자와 맞지 않으면 반드시 묻는다(MUST). 로그아웃 확인 화면이 뜨는 까닭이 대개 이것이다(추론).

**Front-Channel Logout** (https://openid.net/specs/openid-connect-frontchannel-1_0.html)
- 서버의 로그아웃 페이지가 각 앱의 주소를 iframe으로 띄운다. 앱은 그 안에서 자기 쿠키를 지운다.
- 규격이 스스로 한계를 적는다. 서드파티 콘텐츠를 막는 브라우저에서는 iframe 안의 앱이 자기 로그인 상태에 닿지 못할 수 있으니, 감지해서 사용자에게 알리라고 한다. (https://openid.net/specs/openid-connect-frontchannel-1_0.html#ThirdPartyContent)

**Back-Channel Logout** (https://openid.net/specs/openid-connect-backchannel-1_0.html#LogoutToken)
- 서버가 앱의 백엔드로 `logout_token`(JWT)을 POST한다. 브라우저를 거치지 않으므로 쿠키 차단의 영향을 받지 않는다.
- 필수 클레임: iss, aud, iat, exp, jti, events. events 안에 `http://schemas.openid.net/event/backchannel-logout`이 있어야 한다.
- sub와 sid 가운데 하나는 있어야 한다(MUST). sid가 없으면 그 사용자의 모든 세션을 끝내라는 뜻이다.
- `nonce`는 **넣으면 안 된다**(MUST NOT). ID 토큰으로 속여 쓰지 못하게 하려는 것이다. `typ: logout+jwt`를 권한다. none 알고리즘은 금지.
- exp는 길어도 2분 뒤까지로 권한다. exp는 2022년 최종판에는 없었고 정오표 1판(2023-12-15)에서 필수가 되었다. 옛 구현이 보내는 logout_token에는 exp가 없을 수 있다.
- 검증에 실패하면 400, 성공하면 200(204도 성공으로 본다).
- 앱은 offline_access 없이 받은 리프레시 토큰을 폐기하는 것이 좋고(SHOULD), offline_access로 받은 것은 보통 폐기하지 않는다(SHOULD NOT).

**Session Management** (https://openid.net/specs/openid-connect-session-1_0.html)
- 숨은 iframe(check_session_iframe)과 postMessage로 로그인 상태가 바뀌었는지 본다. 규격은 Final이지만, 브라우저가 쿠키를 막으면 늘 "바뀌었다"고 답해 재로그인이 끝없이 되풀이될 수 있다고 규격이 직접 경고한다.

---

## E. JWT

### E-1. RFC 8725(JWT BCP)의 핵심 권고
출처: https://www.rfc-editor.org/rfc/rfc8725.html#section-3
- 허용할 알고리즘을 호출하는 쪽이 정한다. 라이브러리는 그 밖의 알고리즘을 쓰지 않는다(MUST). 키 하나는 알고리즘 하나에만 쓴다(MUST).
- iss가 있으면 서명 키가 그 발급자의 것인지 확인한다(MUST). 여러 곳에서 쓸 수 있으면 aud를 넣고 확인한다(MUST).
- 사람이 외우는 비밀번호를 HS256의 키로 쓰지 않는다(MUST NOT).
- kid로 키를 찾을 때 SQL 삽입 같은 공격을 막고, jku와 x5u의 주소를 그대로 따라가지 않는다.
- 새로 만드는 JWT에는 typ으로 종류를 밝힌다(RECOMMENDED). 같은 발급자가 여러 종류를 내면 서로 섞이지 않게 검증한다(MUST).

### E-2. 개정판
- 개정판(draft-ietf-oauth-rfc8725bis 10판, 2026-08-21)이 승인되어 RFC 편집을 기다린다. 나오면 RFC 8725를 **대체**한다. 새 RFC 번호는 아직 없다.
- 더한 것: alg를 대소문자 무시로 읽는 실수, 암호문을 서명된 것으로 착각하는 공격, 해시 반복 횟수(p2c)와 압축 해제 크기로 서버를 멈추게 하는 공격, 형식 확인, kid와 jku를 통한 내부망 접근 방지. none은 부르는 쪽이 명시하지 않으면 받지도 만들지도 못하게 **MUST NOT**으로 세졌다(8725에서는 SHOULD NOT).
- 출처: https://datatracker.ietf.org/doc/html/draft-ietf-oauth-rfc8725bis-10#appendix-A

### E-3. alg none과 알고리즘 혼동
- **none 공격**: 공격자가 헤더의 alg를 none으로 바꾸고 서명을 비우면, 이를 믿는 라이브러리가 검증 없이 통과시켰다.
- **알고리즘 혼동**: RS256을 HS256으로 바꾸면, 일부 라이브러리가 공개된 RSA 공개 키를 HMAC 비밀 키로 써서 검증했다. 공개 키는 누구나 알므로 공격자가 서명을 만들 수 있다. RFC 8725가 CVE-2015-9235를 근거로 든다. (https://www.rfc-editor.org/rfc/rfc8725.html#section-2.1)
- 원래 RFC 7519는 none을 **필수 구현**으로 정했다(HS256과 none). RFC 7518은 기본으로 받지 말라고 했다(MUST NOT). (https://www.rfc-editor.org/rfc/rfc7519.html#section-8 , https://www.rfc-editor.org/rfc/rfc7518.html#section-3.6)
- 승인되어 RFC 편집을 기다리는 초안(08판, 2026-11-01)이 none과 RSA1_5를 폐기 예정으로 돌리고 필수 구현에서 뺀다. IANA 목록에는 이미 none이 Deprecated로 적혀 있다. (https://datatracker.ietf.org/doc/html/draft-ietf-jose-deprecate-none-rsa15-08 , https://www.iana.org/assignments/jose/jose.xhtml)

### E-4. EdDSA와 완전히 지정된 알고리즘
- EdDSA라는 이름만으로는 어느 곡선(Ed25519, Ed448)인지 알 수 없었다. RFC 9864(2025-10)가 `Ed25519`, `Ed448`이라는 이름을 새로 등록하고 `EdDSA`를 Deprecated로 돌렸다. 새 시스템은 새 이름을 쓰는 것이 좋다(SHOULD). (https://www.rfc-editor.org/rfc/rfc9864.html#section-2.2)
- ES256, RS256은 JOSE에서 이미 완전히 지정된 이름이라 그대로다.
- 양자 내성 서명 ML-DSA-44, 65, 87이 RFC 9964(2026-05)로 등록되었다.

---

## F. 브라우저

### F-1. 서드파티 쿠키

| 브라우저 | 지금 상태 |
|---|---|
| Chrome | **기본 허용.** 시크릿 모드에서는 기본 차단. 2025-04-22 구글이 별도 선택 창을 내지 않고 지금 방식을 지킨다고 발표했다 |
| Safari | 2020-03-24(Safari 13.1)부터 **모두 기본 차단.** 예외는 Storage Access API 등으로 허락받을 때뿐 |
| Firefox | Total Cookie Protection이 기본(2022-06-14 발표). 막는 대신 **사이트마다 쿠키 저장소를 나눈다** |
| Edge | 추적 차단 목록 방식. 방문한 적 없는 사이트의 추적기를 막는다 |

- 2025-10-17 구글은 Privacy Sandbox 기술 대부분(Topics, Protected Audience, Related Website Sets 등)을 거두기로 했다. CHIPS와 FedCM은 계속 지원한다. 상태 페이지(2026-12-17 갱신)는 거둔 Chrome 기능이 이미 제거되었다고 적는다.
- 출처: https://privacysandbox.google.com/blog/privacy-sandbox-next-steps , https://privacysandbox.google.com/blog/update-on-plans-for-privacy-sandbox-technologies , https://privacysandbox.google.com/overview/status , https://webkit.org/tracking-prevention/ , https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/ , https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/Third-party_cookies
- 주의: 마이크로소프트 문서는 "Chrome이 곧 기본 차단한다"고 적혀 있으나 2024년 글이라 지금과 다르다.

### F-2. OAuth와 OIDC에 미치는 영향
- **iframe을 쓰는 조용한 갱신**: SPA가 숨은 iframe에 prompt=none 요청을 띄워 새 토큰을 받던 방식은, 인가 서버의 로그인 쿠키가 서드파티 쿠키가 되어 Safari 등에서 실패한다. 마이크로소프트는 Authorization Code + PKCE와 리프레시 토큰으로 바꾸고, 실패하면 화면이 뜨는 로그인으로 넘어가라고 안내한다. SPA용 리프레시 토큰 수명은 24시간으로 정했다. (https://learn.microsoft.com/en-us/entra/identity-platform/reference-third-party-cookies-spas)
- Keycloak의 JavaScript 어댑터도 같은 까닭으로 세션 상태 iframe과 조용한 확인 기능이 제한된다고 적는다. (https://www.keycloak.org/securing-apps/javascript-adapter)
- **front-channel logout**: 서버 페이지의 iframe에서 앱이 자기 쿠키에 닿지 못해 로그아웃이 안 될 수 있다. back-channel은 영향이 없다. (D-6)
- 인가 서버와 앱이 같은 등록 도메인(예: login.example.com과 app.example.com)이면 서드파티가 아니므로 영향을 받지 않는다. 마이크로소프트 문서도 사용자 정의 도메인을 해결책으로 든다.

### F-3. FedCM
- 브라우저가 로그인 상대를 중개해, 서드파티 쿠키 없이 "OO로 로그인"을 할 수 있게 하는 API다.
- W3C에서는 아직 첫 공개 작업 초안(2024-08-20)이다. Chrome 108부터 지원하고 Edge도 같다. Firefox와 Safari는 지원하지 않는다.
- W3C 기술 자문 그룹(TAG)의 초안 문서(2026-05-27)는 Safari가 작업 그룹에 참여한 적이 없고 Firefox는 참여를 멈췄다고 적는다.
- 출처: https://www.w3.org/TR/fedcm-1/ , https://github.com/mdn/browser-compat-data/blob/main/api/IdentityCredential.json , https://w3ctag.github.io/broaden-fedcm-engagement/

### F-4. SameSite와 쿠키 접두사
- **RFC 6265(2011)에는 SameSite도 `__Host-`도 없다.** 새 규격 draft-ietf-httpbis-rfc6265bis가 승인되어 RFC 편집을 기다린다. (https://datatracker.ietf.org/doc/draft-ietf-httpbis-rfc6265bis/)
- 속성을 안 적었을 때의 기본값은 브라우저마다 다르다.

| | Chrome, Edge | Firefox | Safari |
|---|---|---|---|
| 속성이 없으면 Lax로 본다 | 예 (Chrome 80, Edge 86) | 아니다(설정으로만 켤 수 있음) | 아니다 |
| SameSite=None에 Secure 필수 | 예 | 예 (131부터) | 아니다 |
| `__Host-`, `__Secure-` | 49부터 | 50부터 | 13부터 |
| `__Http-`, `__Host-Http-` | 140부터 | 143부터 | 지원 안 함 |

- 출처: https://github.com/mdn/browser-compat-data/blob/main/http/headers/Set-Cookie.json
- **2분 예외는 아직 있다.** Chrome은 SameSite를 안 적어 Lax로 본 쿠키를, 만든 지 2분 안이면 다른 사이트에서 온 최상위 POST에도 보낸다. Chromium 소스에 `kLaxAllowUnsafeMaxAge = base::Minutes(2)`가 있고, 이 예외를 끄는 기능 `kSameSiteDefaultChecksMethodRigorously`는 기본으로 꺼져 있다(2026-12-22 조회). 직접 `SameSite=Lax`를 적은 쿠키에는 예외가 없다. (https://source.chromium.org/chromium/chromium/src/+/main:net/cookies/cookie_constants.cc , https://www.chromium.org/updates/same-site/)
- 새 쿠키 규격도 이 동작을 "Lax-allowing-unsafe"라는 이름으로 허용한다.
- OAuth에서 걸리는 곳: 인가 응답을 form_post(교차 사이트 POST)로 받으면 state를 담은 쿠키가 안 올 수 있다. 처음 2분은 되다가 그 뒤 실패하는 이상한 오류가 이 예외에서 나온다. Chrome은 이런 쿠키에 `SameSite=None; Secure`를 쓰라고 안내한다.
- `__Host-` 접두사의 조건: HTTPS에서 Secure로 설정, Domain 없음, Path=/. 하나라도 어기면 브라우저가 저장하지 않는다. (https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie)

---

## G. Passkey

### G-1. 규격
- **WebAuthn Level 3**: W3C 권고안(Recommendation), 2026-08-25. Level 2(2021-04-08)의 뒤를 잇는다. (https://www.w3.org/TR/webauthn-3/)
- **Level 4**: 첫 공개 작업 초안, 2026-09-15. (https://www.w3.org/TR/webauthn-4/)
- Level 3에 들어온 것: 백업 가능(BE)과 백업 상태(BS) 플래그, 자동 완성으로 로그인(conditional UI)과 비밀번호 로그인 뒤 passkey 자동 만들기, 다른 기기를 쓰는 전송 방식 hybrid, 여러 도메인에서 한 passkey 쓰기(related origins), 계정 변화를 인증기에 알리는 signal 메서드, JSON 변환 메서드.

### G-2. 동기화 passkey와 기기 고정 passkey

| | 동기화 passkey | 기기 고정 passkey |
|---|---|---|
| 어디에 있나 | 비밀번호 관리자를 통해 여러 기기에 복사된다 | 인증기 하나를 떠나지 않는다(보안 키 등) |
| WebAuthn 플래그 | BE=1. 백업되었으면 BS=1 | BE=0, BS=0 |
| 잃어버리면 | 다른 기기에서 계속 쓴다 | 미리 등록한 다른 인증 수단이 필요하다 |

- BE는 만들 때 정해져 바뀌지 않고, BS는 나중에 바뀔 수 있다. BE=0, BS=1은 있을 수 없는 조합이다. (https://www.w3.org/TR/webauthn-3/#sctn-credential-backup)
- 용어 출처: https://passkeys.dev/docs/reference/terms/ (W3C 커뮤니티 그룹과 FIDO Alliance 회원이 운영)

### G-3. NIST의 판단 (SP 800-63B-4)
- 2025년 7월 확정(이력에는 2025-07-31). 앞선 SP 800-63B(2020-03-02 갱신판)를 대체한다. 2024년 4월에 나온 passkey 보충 문서도 같은 날 거두어들였다. (https://csrc.nist.gov/pubs/sp/800/63/b/4/final , https://csrc.nist.gov/pubs/sp/800/63/b/sup/final)
- 동기화 passkey는 조건을 지키면 **AAL2까지** 쓸 수 있다. 키를 밖으로 옮길 수 있으므로 **AAL3에는 쓸 수 없다.** (https://pages.nist.gov/800-63-4/sp800-63b/syncable/)
- 조건의 예: 옮긴 키는 암호화해 보관하고, 동기화 저장소 접근에는 AAL2 수준의 다중 인증을 건다.
- AAL2에서는 피싱에 강한 인증 방법을 하나 이상 제공해야 한다. 비밀번호, OTP, 문자 인증은 피싱에 강하지 않다고 못 박는다. (https://pages.nist.gov/800-63-4/sp800-63b.html)
- 비밀번호 규칙: 비밀번호만 쓰면 최소 15자, 다중 인증의 일부면 최소 8자. 문자 종류를 섞으라고 강요하지 않고, 정기 변경도 요구하지 않는다(SHALL NOT). 유출된 비밀번호 목록과 비교한다(SHALL).

### G-4. 옮기기: CXF와 CXP
- **CXF**(옮길 자료의 형식): FIDO Alliance Proposed Standard, 2025-08-14. 정오표는 2026-03-09.
- **CXP**(기기 사이에 옮기는 절차): 아직 Working Draft.
- 출처: https://fidoalliance.org/specifications-credential-exchange-specifications/ , https://fidoalliance.org/specs/cx/cxf-v1.0-ps-20250814.html
- 애플은 iOS, macOS 26부터 비밀번호 관리자 앱 사이에 passkey를 바로 옮기는 기능을 넣었다. (https://developer.apple.com/videos/play/wwdc2025/279/)
- 구글은 2026-06-01 Play 서비스 26.21에서 같은 표준으로 passkey 가져오기와 내보내기를 넣었다. (https://support.google.com/product-documentation/answer/14343500)

### G-5. 플랫폼
- 기본으로 동기화 passkey를 쓸 수 있는 곳: Android 9+, iOS와 iPadOS 16+, macOS 13+, ChromeOS 129+. (https://passkeys.dev/device-support/ , 2026-09-21 갱신)
- Windows: 운영 체제 자체의 동기화는 같은 표에서 "Planned"다. 대신 마이크로소프트 비밀번호 관리자가 마이크로소프트 계정으로 passkey를 동기화한다(2026-04-22 발표). (https://blogs.windows.com/msedgedev/2026/04/22/engineering-secure-passkey-sync-in-microsoft-password-manager/)
- Chrome은 Android, macOS, Windows, Linux, ChromeOS에서 구글 비밀번호 관리자로 passkey를 동기화한다. (https://developers.google.com/identity/passkeys/supported-environments)

### G-6. OIDC와 함께
- 인증 방법은 `amr`(RFC 8176의 값), 인증 수준은 `acr`로 알린다. 더 센 인증이 필요하면 클라이언트가 `acr_values`나 `max_age`로 요청하고, API가 요구할 때는 RFC 9470의 401 응답을 쓴다. (A-5, D-2)

---

## H. FAPI 2.0, MCP, AI 에이전트

### H-1. FAPI 2.0
- **보안 프로필**: Final, 2025-02-22. **메시지 서명**: Final, 2025-09-25. (https://openid.net/specs/fapi-security-profile-2_0-final.html , https://openid.net/specs/fapi-message-signing-2_0-final.html)
- 작업 그룹은 새 생태계에 FAPI 2.0을 쓰라고 강하게 권한다. (https://openid.net/wg/fapi/specifications/)
- 보안 프로필의 요구: 비밀을 가진 클라이언트만, PAR 필수, PKCE S256 필수, 코드 수명 최대 60초, 발신자에 묶은 액세스 토큰(mTLS나 DPoP)만 발급, 클라이언트 인증은 mTLS나 private_key_jwt, aud는 issuer 문자열 하나, 인가 응답에 iss, ROPC 거절, 307 금지. 리프레시 토큰 회전은 특별한 때가 아니면 쓰지 않는다. 이미 발신자에 묶여 있어 이득이 없고 응답을 잃으면 사용자가 다시 로그인해야 하기 때문이다.
- 메시지 서명: 인가 요청은 JAR, 인가 응답은 JARM, 인트로스펙션 응답은 RFC 9701로 서명해 "보낸 적 없다"고 부인하지 못하게 한다.
- 채택(공식 출처)
  - 노르웨이 보건망의 로그인 서비스 HelseID. 새 API에는 처음부터 의무, 기존 것은 차례로 옮긴다(2025-06-24). 금융 밖의 큰 사례다. (https://openid.net/scaling-fapi-2-0-to-transform-healthcare-security-in-norway/)
  - 캐나다 중앙은행이 소비자 주도 금융의 보안 프로필로 골랐다(2026-12-17). (https://openid.net/bank-of-canada-chooses-fapi-2-0-for-consumer-driven-banking/)
  - 호주 소비자 데이터권(CDR)은 FAPI 1.0 Advanced에서 2.0으로 옮기는 안을 논의하고 있다(2026-12-03). (https://openid.net/oidf-responds-to-australias-cdr-fapi-2-0-consultation/)

### H-2. MCP 인가 규격
- 최신 판: **2026-07-28**. 앞선 판은 2024-11-05, 2025-03-26(인가 처음 도입), 2025-06-18(자원 서버로 규정, RFC 9728과 8707), 2025-11-25(CIMD 추가). (https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)
- 인가는 선택 기능이다. HTTP로 통신할 때 따르고, 표준 입출력(STDIO) 방식은 따르지 않는다.
- 기준은 OAuth 2.1 초안인데 **13판**을 인용한다. 최신 18판과 다르다. 예를 들어 인가 서버가 인가 응답에 iss를 넣는 일을 MCP는 SHOULD로 두고, 다음 판에서 MUST로 올릴 예정이라고 적는다. OAuth 2.1 초안 18판에서는 이미 필수(REQUIRED)다.
- 역할: MCP 서버는 자원 서버, MCP 클라이언트는 OAuth 클라이언트다.

| 요구 | 세기 |
|---|---|
| MCP 서버는 자원 서버 메타데이터(RFC 9728)를 낸다 | MUST |
| 인가 서버는 RFC 8414나 OIDC Discovery 가운데 하나를 낸다. 클라이언트는 둘 다 지원 | MUST |
| 클라이언트는 인가 요청과 토큰 요청에 `resource`(RFC 8707)를 넣는다 | MUST |
| MCP 서버는 자기에게 발급된 토큰만 받고, 받은 토큰을 다른 API로 넘기지 않는다 | MUST / MUST NOT |
| 클라이언트는 PKCE(S256)를 쓴다. 메타데이터에 `code_challenge_methods_supported`가 없으면 멈춘다 | MUST |
| 받은 iss를 기억한 issuer와 비교한다. 서버가 iss를 지원한다고 알렸는데 응답에 없으면 거절한다 | MUST |
| CIMD 지원 | SHOULD |
| DCR(RFC 7591) 지원 | MAY, **폐기 예정** |

- 등록 방법의 순서: 미리 등록한 정보, CIMD, DCR, 사용자가 직접 입력. DCR은 2026-07-28 판부터 폐기 예정이며 적어도 12개월은 남는다. (https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration , https://modelcontextprotocol.io/specification/2026-07-28/changelog)
- 확장: 기업 관리 인가와 Client Credentials는 안정 단계, DPoP은 시험 단계다. (https://github.com/modelcontextprotocol/ext-auth)

### H-3. 에이전트 위임과 표준화
- IETF OAuth 작업 그룹의 헌장이 "사용자를 대신하는 자동화 에이전트의 인가"를 과제로 넣었다. (https://datatracker.ietf.org/wg/oauth/about/)
- 관련 문서: RFC 10092, ID-JAG 초안(기업 SSO를 믿고 다른 앱의 토큰을 받음), Actor Profile 초안(누가 누구를 대신하는지 `act` 클레임으로 적음), Transaction Tokens 초안.
- WIMSE 작업 그룹은 "AI Identity Management System" 초안(01판, 2026-11-02)을 채택했다. 새 프로토콜을 만들기보다 OAuth와 워크로드 신원 규격을 어떻게 엮을지 정리한다. (https://datatracker.ietf.org/doc/draft-ietf-wimse-aims/)
- 에이전트 통신 규격을 다루는 agentproto 작업 그룹도 생겼다. (https://datatracker.ietf.org/wg/agentproto/about/)
- OpenID Foundation은 AAuth 작업 그룹을 만들어 2026-11-30에 첫 회의를 열 예정이라고 알렸다. (https://openid.net/wg/aauth/) 백서 "Identity Management for Agentic AI"는 2025-10-07에 나왔다. (https://openid.net/new-whitepaper-tackles-ai-agent-identity-challenges/)

---

## I. 역사와 사건

### I-1. 비밀번호를 받아 가던 시절
- 2007-10-11 제러미 키스가 Gmail이나 Yahoo 메일의 주소와 비밀번호를 입력받아 연락처를 가져오는 기능을 "password anti-pattern"이라고 불렀다. "사람들에게 피싱당하는 법을 가르친다"는 것이 핵심 비판이고, 바른 길로 OAuth와 Flickr, Google의 방식을 들었다. (https://adactio.com/journal/1357 , 보조)
- 2008년에는 Facebook과 Google도 다른 메일 서비스의 비밀번호를 받아 연락처를 가져왔다. (https://simonwillison.net/tags/passwordantipattern/ , 보조)
- 2019년에도 있었다. 뉴욕주 법무장관은 Facebook이 일부 신규 가입자에게 개인 이메일의 비밀번호를 요구했고 150만 명의 연락처가 수집되었다며 조사를 발표했다(2019-04-25). (https://ag.ny.gov/press-release/2019/attorney-general-james-announces-investigation-facebook)

### I-2. OAuth 이전의 회사별 규격

| 규격 | 확인된 사실 |
|---|---|
| Google AuthSub | 2006-07-14 개발자 블로그에 소개. ClientLogin, OAuth 1.0과 함께 2015-04-20 종료 예고 (https://developers.googleblog.com/2006/07/google-account-authentication.html , https://developers.google.com/gdata/docs/auth/overview) |
| Yahoo BBAuth | 2006-09-29 공개. 사진과 메일 자료에 접근 (https://techcrunch.com/2006/09/29/yahoos-bbauth-will-allow-better-mashups/ , 보조) |
| Flickr Auth | frob라는 임시 값을 받아 토큰으로 바꾸는 흐름. 2011-06-21 OAuth 1.0a 지원과 함께 폐기 예고 (https://code.flickr.net/2011/06/21/flickr-now-supports-oauth-1-0a/) |

oauth.net의 소개글은 이들과 AOL OpenAuth, Amazon Web Services API 등을 연구해 공통점을 뽑은 것이 OAuth라고 적는다. (https://oauth.net/about/introduction/)

### I-3. OAuth 1.0과 2.0
- 2006-11: 트위터에 OpenID를 붙이던 블레인 쿡이 API 위임 방법을 찾으며 논의가 시작되었다. 2007-04 모임을 만들고 2007-07 첫 초안을 썼다.
- 2007년 Core 1.0. 2009-04-23 요청 토큰 승인 흐름의 세션 고정 취약점을 공지하고, 2009-06-24 1.0a로 고쳤다. (https://oauth.net/advisories/2009-1/ , https://oauth.net/core/1.0a/)
- 2010-04 RFC 5849. 표준이 아니라 1.0a를 기록한 **Informational** 문서다.
- 2.0의 편집자 교체: 28판(2012-06-19)까지 에런 해머가 편집자였고, 29판(2012-07-12)부터 딕 하트로 바뀌며 해머의 이름이 빠졌다. 해머는 7월 26일 "OAuth 2.0 and the Road to Hell"이라는 글로 까닭을 밝혔다. 확장이 너무 많아 서로 통하지 않는 구현이 나올 것이라는 비판이 중심이다. (https://www.ietf.org/archive/id/draft-ietf-oauth-v2-28.txt , https://www.ietf.org/archive/id/draft-ietf-oauth-v2-29.txt , https://www.theregister.com/2012/07/28/oauth_editor_quits/ 보조)
- RFC 6749의 부록 C는 해머가 중간 초안 여럿을 편집했다고 적는다.

### I-4. 액세스 토큰을 로그인 증명으로 쓴 사고
두 가지를 섞지 않는다.

1. **IEEE S&P 2012 논문**(Rui Wang, Shuo Chen, XiaoFeng Wang): 상용 SSO에서 심각한 논리 결함 8개를 찾았다. 여기 나온 Facebook 결함은 **토큰 바꿔치기가 아니다.** 공격자 페이지가 뉴욕타임스의 app_id로 로그인을 시작한 뒤, Flash 객체끼리 통신하는 허점으로 Facebook이 뉴욕타임스에 줄 비밀 토큰을 가로챘다. Facebook 쪽 문제라 이 방식을 쓴 모든 사이트가 해당되었고, 보고 9일 뒤 확인하고 그날 고쳤다. (https://ieee-security.org/TC/SP2012/papers/4681a365.pdf)
2. **2012-06-14 메일링 리스트 보고**(Yuchen Zhou, Rui Wang, Shuo Chen, Microsoft Research): 이것이 토큰 바꿔치기다. 공격자가 평범한 Facebook 앱을 만들어 피해자의 액세스 토큰을 받고, 자기 기기에서 Soluto 같은 앱에 로그인할 때 그 토큰을 끼워 넣었다. 앱의 서버는 토큰으로 프로필이 조회되니 피해자라고 믿었다. Soluto, Givit, EuroCup2012의 윈도 8 앱에서 확인했다. (https://mailarchive.ietf.org/arch/msg/oauth/Kx-8birt6wZ7MZ4lz4UYlfjdYWA/)

- 한 달 뒤 나온 OAuth 2.0 초안 29판에 "액세스 토큰으로 사용자를 사칭하기" 절이 새로 들어갔고 RFC 6749 10.16절이 되었다. 추가 장치 없이 Implicit을 로그인에 쓰면 안 된다고 정한다(MUST NOT). 보고 때문에 들어갔다고 직접 적은 문서는 찾지 못했으므로 "이어서"라고만 쓴다. (https://www.rfc-editor.org/rfc/rfc6749.html#section-10.16)
- 같은 논의에서 나트 사키무라는 "OAuth는 인증 프로토콜이 아니라 접근 위임 프로토콜이며, 그래서 OpenID Connect를 만들고 있다"는 뜻으로 답했다. 장 11의 이야기로 쓰기 좋다.
- 정리된 설명: https://oauth.net/articles/authentication/

### I-5. 2018년 Facebook 토큰 유출
- OAuth 규격의 허점이 아니라 Facebook 코드의 버그 세 개가 겹친 것이다. (1) "다른 사람으로 보기" 화면에 동영상 올리기 창이 잘못 떴다. (2) 2017년 7월에 바뀐 동영상 업로더가 Facebook 모바일 앱 권한을 가진 액세스 토큰을 만들었다. (3) 그 토큰이 화면을 보는 본인이 아니라 "이 사람의 눈으로 보기"에서 고른 **상대방의 것**이었고, 페이지의 HTML에 그대로 들어 있었다. (https://about.fb.com/news/2018/09/security-update/)
- 처음에는 약 5천만 계정이라 했다가 실제 토큰을 빼앗긴 사람은 약 3천만 명으로 고쳤다. 9천만 명을 로그아웃시켰다. (https://about.fb.com/news/2018/10/update-on-security-issue/)

### I-6. 동의 화면 속이기와 토큰 유출

| 때 | 사건 | 무엇이 문제였나 | 출처 |
|---|---|---|---|
| 2017-05-03 | Google Docs 피싱 | 이름이 "Google Docs"인 제삼자 앱이 진짜 구글 동의 화면에서 메일과 연락처 권한을 받아 퍼졌다. 비밀번호를 묻지 않았다. 구글은 앱 이름 규칙과 심사를 강화했다(5-11) | https://techcrunch.com/2017/05/03/heres-googles-official-statement-on-todays-fast-spreading-phishing-attack/ (보조, 공식 발표문 수록), https://developers.googleblog.com/2017/05/updating-developer-identity-guidelines.html |
| 2022-04 | GitHub, Heroku, Travis CI | Heroku의 데이터베이스에서 고객의 GitHub OAuth 토큰을 내려받아(4-7) npm 등 수십 곳의 비공개 저장소를 복제했다 | https://github.blog/news-insights/company-news/security-alert-stolen-oauth-user-tokens/ , https://www.heroku.com/blog/april-2022-incident-review/ |
| 2024-01 | Midnight Blizzard | 권한이 큰 옛 시험용 OAuth 앱을 빼앗아 악성 앱을 더 만들고 마이크로소프트 임직원 메일에 접근했다 | https://www.microsoft.com/en-us/security/blog/2024/01/25/midnight-blizzard-guidance-for-responders-on-nation-state-attack/ |
| 2025-02 | Storm-2372 | Device Flow 피싱. 회의 초대로 속여 공격자가 만든 코드를 입력하게 했다. 마이크로소프트는 가능하면 Device Flow를 막으라고 권했다 | https://www.microsoft.com/en-us/security/blog/2025/02/13/storm-2372-conducts-device-code-phishing-campaign/ |
| 2025-08 | Salesloft Drift | GitHub 계정, 이어서 AWS 환경을 거쳐 고객 연동용 OAuth 토큰을 훔치고 고객사의 Salesforce 자료를 대량으로 빼냈다(8-8~8-18). 자료 속에서 다시 AWS 키 등을 찾았다 | https://cloud.google.com/blog/topics/threat-intelligence/data-theft-salesforce-instances-via-salesloft-drift , https://trust.salesloft.com/ |
| 2025-11 | Gainsight | 2017~2023년에 만든 오래된 OAuth 토큰이 아직 살아 있어 쓰였다. 토큰이 새어 나간 경로는 밝히지 못했다. "토큰을 너무 오래 살려 두었다"는 것이 스스로 든 원인 | https://www.gainsight.com/blog/how-we-accelerated-a-year-of-security-work-in-weeks/ |
| 2026-04 | Vercel (Context.ai) | 직원이 쓰던 AI 도구의 구글 OAuth 앱이 뚫려 직원 계정을 빼앗겼고, 고객이 "민감함"으로 표시하지 않은 환경 변수가 새었다 | https://vercel.com/kb/bulletin/vercel-april-2026-security-incident |
| 2026-06 | Klue | 새어 나간 GitHub 개인 토큰으로 연동 서비스에 코드를 심어 고객의 Salesforce OAuth 토큰을 모았다(6-11). LastPass 등이 피해를 알렸다 | https://klue.com/blog/crowdstrike-investigation-summary-and-security-improvements , https://blog.lastpass.com/posts/klue-supply-chain-incident-and-lastpass-response |

공통점(추론): 규격이 깨진 것이 아니라 **남의 토큰을 많이 맡은 곳**이 뚫렸다. 토큰은 비밀번호와 다중 인증을 건너뛴다. 16장(발신자 제한, 수명), 24장(이상 징후)의 근거로 쓸 수 있다.

---

## J. SAML과 SCIM

### J-1. SAML 2.0
- OASIS 표준, 규격 표지의 날짜는 2005-03-15. (https://docs.oasis-open.org/security/saml/v2.0/saml-core-2.0-os.pdf)
- 폐기되지 않았고 기업 로그인에서 널리 쓴다. Okta는 새 앱에는 OIDC를 권하면서 SAML을 함께 지원한다. (https://developer.okta.com/docs/concepts/sso-overview/) 마이크로소프트는 앱이 지원하면 OIDC를, OIDC나 OAuth를 쓰지 않는 기존 앱에는 SAML을 고르라고 한다. (https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/plan-sso-deployment)
- NIST SP 800-63C-4도 두 규격을 함께 연합 로그인의 예로 든다. (https://pages.nist.gov/800-63-4/sp800-63c.html)

| | SAML 2.0 | OpenID Connect |
|---|---|---|
| 형식 | XML 단언(assertion) | JSON(JWT) |
| 서명 | XML 서명 | JWS |
| 로그인 결과가 오는 길 | 주로 브라우저 POST(HTTP POST 바인딩). 참조만 넘기는 Artifact 바인딩도 있다 | Authorization Code로 백채널에서 받는다 |
| 이름 | 신원 제공자(IdP), 서비스 제공자(SP) | OP, RP |
| 받는 쪽 확인 | AudienceRestriction, InResponseTo, NotOnOrAfter | aud, nonce, exp |
| 신원 제공자가 먼저 시작 | 된다(요청 없는 응답, unsolicited response) | 규격의 기본 흐름은 앱이 시작한다 |
| 로그아웃 | Single Logout 프로필 | D-6의 규격들 |
| API 호출 | 다루지 않는다 | 액세스 토큰이 함께 나온다 |

출처: https://docs.oasis-open.org/security/saml/v2.0/saml-bindings-2.0-os.pdf , https://docs.oasis-open.org/security/saml/v2.0/saml-profiles-2.0-os.pdf (4.1.5 요청 없는 응답, 4.4 Single Logout)

### J-2. SCIM 2.0
- 사용자와 그룹을 다른 서비스로 자동으로 만들고 지우는 규격이다. 로그인 규격이 아니다.
- RFC 7642(개념, Informational), 7643(스키마), 7644(프로토콜). 모두 2015-09.
- 뒤이은 것: 9865(커서 방식 페이지 나누기, 2025-10), 9944(기기 스키마, 2026-05), 9967(보안 이벤트로 변경 알리기, 2026-05). (https://datatracker.ietf.org/wg/scim/documents/)

---

## K. 흔히 잘못 알려진 것

1. **"OAuth 2.1은 표준이다."** 아직 초안이다(18판, 2026-12-11). "OAuth 2.1 초안"이라고 쓴다. (A-3)
2. **"PKCE는 모바일 앱용이라 서버 앱은 필요 없다."** RFC 9700은 비밀을 가진 클라이언트에도 권하고 인가 서버에는 지원을 의무로 둔다. 2.1 초안은 모든 클라이언트의 기본으로 삼는다. (B-1, B-3)
3. **"RFC 9700이 Implicit을 금지했다."** 9700은 SHOULD NOT이다. MUST NOT은 브라우저 앱에 대한 RFC 10017이다. ROPC는 9700에서도 MUST NOT이다. (B-3, B-4)
4. **"state는 언제나 필수다."** RFC 6749는 RECOMMENDED, 2.1 초안은 OPTIONAL이다. 필수인 것은 CSRF 방어이고 PKCE나 nonce로 대신할 수 있다. 다만 PKCE에 기대려면 서버가 PKCE를 지원하는지 먼저 확인해야 한다. (B-2, B-3)
5. **"액세스 토큰으로 사용자 정보를 읽었으니 로그인된 것이다."** 토큰은 다른 앱에 발급된 것일 수 있다. aud가 우리 client_id인 ID 토큰을 검증한다. (I-4, D-2)
6. **"2012년 논문이 Facebook 토큰 바꿔치기를 밝혔다."** 논문의 Facebook 결함은 Flash 통신으로 토큰을 가로챈 것이고, 토큰 바꿔치기는 같은 연구자들이 따로 메일링 리스트에 보고했다. (I-4)
7. **"ID 토큰을 API에 보내 인증한다."** ID 토큰의 대상(aud)은 클라이언트다. API에는 액세스 토큰을 보낸다. JWT 액세스 토큰 규격은 typ을 at+jwt로 두어 ID 토큰이 API에서 통하지 않게 한다. (A-5)
8. **"email 스코프를 요청하면 ID 토큰에 이메일이 있다."** Authorization Code Flow에서는 UserInfo가 돌려준다. ID 토큰에 넣어 주는 공급자도 있지만 규격이 보장하지 않는다. (D-3)
9. **"이메일로 회원을 찾으면 된다."** 이메일은 바뀌고 다시 쓰일 수 있다. iss와 sub를 함께 저장한다. (D-2)
10. **"JWT는 암호화되어 있다."** 보통의 JWT는 서명만 되어 있어 누구나 읽는다. 암호화는 JWE라는 다른 규격이다. (E)
11. **"alg none은 규격이 처음부터 금지했다."** RFC 7519는 오히려 필수 구현으로 정했다. 2026년에야 폐기 예정이 되었다. (E-3)
12. **"로그아웃하면 액세스 토큰도 바로 죽는다."** 스스로 정보를 담은 JWT는 만료까지 통할 수 있다. 수명을 짧게 하거나 인트로스펙션을 쓴다. (C-8, C-9)
13. **"무효한 토큰을 폐기하면 오류가 난다."** 200이다. (C-8)
14. **"죽은 토큰의 인트로스펙션은 401이다."** 200과 active=false다. (C-9)
15. **"리프레시 토큰을 회전하면 XSS에도 안전하다."** 공격자는 앱이 마지막 토큰을 못 쓰게 만든 뒤 자기가 쓸 수 있다. 재사용이 일어나지 않으니 감지도 안 된다. (B-4, https://www.rfc-editor.org/rfc/rfc10017.html#section-5.1.2)
16. **"토큰을 메모리에 두거나 DPoP을 쓰면 XSS를 막는다."** 공격자는 숨은 iframe으로 새 흐름을 시작해 자기 키로 토큰을 받을 수 있다. BFF는 토큰 유출을 막지만, 피해자 브라우저로 요청을 대신 보내는 일은 BFF도 막지 못한다. (B-4)
17. **"모든 브라우저가 SameSite=Lax를 기본으로 한다."** Chrome과 Edge만 그렇다. Safari는 기본값을 바꾸지 않았다. 쿠키에는 늘 SameSite를 직접 적는다. (F-4)
18. **"Chrome이 서드파티 쿠키를 없앴다(없앨 것이다)."** 2025년에 계획을 접었고 지금도 기본 허용이다. Safari와 Firefox 때문에 대비는 여전히 필요하다. (F-1)
19. **"private_key_jwt의 aud에는 토큰 엔드포인트 주소를 넣는다."** RFC 10070부터는 issuer 하나만 된다. (A-4)
20. **"redirect_uri는 앞부분만 맞으면 된다."** 정확한 문자열 비교가 원칙이다. 네이티브 앱의 루프백 포트만 예외다. (B-3)
21. **"Device Flow는 비밀번호를 안 쓰니 피싱에 안전하다."** 실제로 피싱에 쓰였고(Storm-2372), RFC 10027은 다른 방법이 없을 때만 쓰라고 한다. (A-4, I-6)
22. **"passkey를 쓰면 동의 피싱도 막힌다."** 사용자는 진짜 서버에 제대로 로그인하고 가짜 앱에 동의할 뿐이다. 앱 심사와 스코프 제한으로 막는다. (B-2)
23. **"동기화 passkey는 NIST가 인정하지 않는다."** AAL2까지 인정하고 AAL3에서만 안 된다. (G-3)
24. **"MCP는 클라이언트 자동 등록(DCR)이 필수다."** 최신 판에서 폐기 예정이고 CIMD를 권한다. (H-2)
25. **"GNAP은 OAuth 3.0이다."** 호환되지 않는 별도 프로토콜이고 작업 그룹도 일을 마쳤다. (A-1)
26. **"OAuth 1.0은 IETF 표준이었다."** RFC 5849는 Informational 문서다. 표준화 과정을 밟은 것은 2.0부터다. (I-3)
27. **"expires_in은 만료 시각이다."** 응답 때부터 센 초다. 리프레시 토큰의 만료를 알리는 표준 값은 아직 없다. (C-4, A-4)
28. **"FAPI는 금융 전용이다."** 지금은 높은 보안이 필요한 API 전반의 프로필이고, 노르웨이 보건망이 쓰고 있다. (H-1)

---

## L. 미확인과 불일치

**미확인**
- OAuth 2.1의 작업 그룹 최종 의견 수렴(Last Call) 여부와 RFC 발행 시기. Datatracker 이력에서 기록을 찾지 못했다. 목표 일정(2026-12)은 계획일 뿐이다.
- RFC 8725 개정판, none 폐기, 쿠키 새 규격의 RFC 번호. 승인되었지만 아직 번호가 없다. 글을 올리기 전에 다시 확인한다.
- Google Docs 피싱의 피해 규모. 구글 보안 블로그 글(2017-05-05)의 본문이 열리지 않아 비율이나 지속 시간을 적지 않았다.
- AAuth 작업 그룹의 첫 회의(2026-11-30) 결과와 어떤 초안을 채택했는지.
- 독일 연방대법원의 Facebook "친구 찾기" 판결(I ZR 65/14, 2016-01-14). 원문을 열지 못했다. 쓰려면 원문을 확인한다.
- ISO 사이트는 자동 접근을 막아 OpenID Foundation의 목록으로 ISO 번호를 확인했다.
- Exalate의 2026년 12월 사고. 블로그 한 곳에만 나와 싣지 않았다.

**불일치**
- OAuth 1.0이 나온 날: oauth.net 소개글은 2007-10-03에 최종 초안, RFC 5849는 "2007년 10월 안정화", 규격 페이지의 날짜는 2007-12-04다. "2007년 말"이라고 쓰면 안전하다. (https://oauth.net/core/1.0/)
- SAML 2.0 승인일: 규격 표지는 2005-03-15, OASIS 사이트의 승인일은 2005-03-01이다. "2005년 3월"이라고 쓴다. (https://www.oasis-open.org/standard/saml/)
- OIDC Core의 ITU 권고: 권고의 날짜는 2025년 5월, OpenID Foundation의 발행 공지는 2025-10-23이다.
- Back-Channel Logout: 규격 문서와 ISO 목록은 errata set 1인데, OpenID Foundation 규격 목록의 정오표 절은 "Second Errata"라고 적었다. 규격 문서를 따른다.
- Windows의 passkey 동기화: passkeys.dev는 운영 체제 기준으로 "Planned", 마이크로소프트는 자사 비밀번호 관리자 기준으로 지원한다고 적는다. 기준이 다른 것이지 모순은 아니다.

**링크 주의**
- 존 브래들리의 2012년 글이 있던 thread-safe.com은 지금 관계없는 사이트로 넘어간다. 링크를 걸지 않는다.
- 에런 해머의 원래 블로그(hueniverse.com)도 살아 있는 원문을 확인하지 못했다. 보도 기사를 인용한다.
- adactio.com 글에는 AI에게 다른 말투로 답하라는 지시문이 섞여 있다. 자료로만 읽는다.
