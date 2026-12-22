# 옛 08~14장에서 빠진 말의 판정

옛 글 일곱 장에서 새 글에 없는 말 91건과, 원문을 견주며 더 찾은 것을 묶음마다 판정했다. 확인한 날은 2026-12-22다.

되살림 7, 나머지는 일부러 뺐거나 틀려서 뺐거나 말만 바뀐 것이다.

## 되살린 것

| 사실 | 옛 장 | 새 자리 | 근거 |
|---|---|---|---|
| 데스크톱 앱과 명령줄 도구는 운영 체제의 저장소에 토큰을 맡긴다 | 08 | 18장 5절 | https://learn.microsoft.com/en-us/windows/apps/develop/security/credential-locker |
| `sub`는 255자까지이고 대소문자를 가린다 | 10 | 19장 4절 | https://openid.net/specs/openid-connect-core-1_0.html#IDToken |
| `id_token_signing_alg_values_supported` | 11 | 14장 1절 | https://openid.net/specs/openid-connect-discovery-1_0.html |
| UserInfo를 서명한 JWT로 받을 수도 있다 | 11 | 14장 5절 | https://openid.net/specs/openid-connect-core-1_0.html#UserInfoResponse |
| 인증서를 바꾸면 거기에 묶인 토큰도 새로 받는다 | 13 | 16장 6절 | https://www.rfc-editor.org/rfc/rfc8705.html#section-6.3 |
| 서드파티 쿠키에는 `SameSite=None`과 `Secure`가 필요하다 | 14 | 17장 5절 | https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie |
| 브라우저 혼자 하는 앱은 인가 서버와 API가 CORS로 허락해야 한다 | 14 | 17장 5절 | https://www.rfc-editor.org/rfc/rfc10017.html#section-6.3.3.4 |

## 옛 08장 (토큰의 수명)

- 5~15분, 30분~1시간, 1~2시간, 5~60분: 일부러 뺌. 근거를 찾을 수 없는 권고값이다. 9장 1절은 규격과 스스로 물을 것으로 정하게 한다.
- `EncryptedSharedPreferences`: 일부러 뺌. 폐기 예정이다. 18장 5절은 Keystore의 열쇠로 암호화한다고 적는다.
- 1~4KB: 일부러 뺌. 12장 6절이 실습에서 잰 길이와 서버마다의 한도를 적는다.
- Proof-of-Possession, Self-contained, Stateless: 말만 바뀜(소유 증명은 16장 4절, 스스로 확인하기는 9장과 20장).
- CH9, CH11, CH13: 옛 장 번호다.

## 옛 09장 (OIDC가 필요한 까닭)

- Wang 등의 2012년 논문: 틀려서 고침. 그 논문의 공격은 토큰을 바꿔치기한 것이 아니다. 11장 2절이 두 사건을 나눠 적는다.
- 2014년 Facebook 이야기: 틀려서 뺌. 근거가 되는 글을 찾지 못했다.
- `nonce`는 재전송 공격을 막는 값: 틀려서 고침. 13장 4절은 다른 로그인의 코드나 토큰이 끼어드는 것을 막는 값으로 적는다.
- Confused Deputy라는 이름: 8장 2절에 되살아났다(1~10장 담당이 권한이 큰 서버의 이야기에 붙였다). 11장에는 일부러 넣지 않았다. 남의 토큰으로 로그인하는 공격을 이 이름으로 부르는 규격이나 공식 문서를 찾지 못했다(RFC 8693, 9700, 9728, OIDC Core, 구글 문서에 없다).
- People API, Unix, "2010년대", "2.0만", CH2: 일부러 뺐거나 말만 바뀜.

## 옛 10장 (ID 토큰과 JWT)

- jwt.io: 일부러 뺌. 12장 1절은 토큰을 웹사이트에 붙여 넣지 말라고 한다.
- ES256이 빠르다, 256 bit, IoT: 틀려서 고침. 12장 4절에서 재 보니 확인은 RS256이 빨랐다.
- 클레임의 세 분류(Registered, Public, Private): 일부러 뺌. 12장 2절은 규격이 정한 일곱과 그 밖으로 나눈다.
- `iat`가 오래된 토큰 거부: 일부러 뺌. 규격이 요구하지 않고, 오래된 로그인은 13장 6절의 `auth_time`이 맡는다.
- Header.Payload.Signature, Base64URL, HMAC-SHA256, `jwt.verify`, `custom_role`, `n452abc`, `accounts.example.com` 주소 둘: 말이나 예만 바뀜.

## 옛 11장 (Discovery, JWKS, UserInfo)

- `response_types_supported`, `grant_types_supported`: 일부러 뺌. 앱이 고를 것은 `code` 하나다.
- `middle_name`부터 `phone_number_verified`까지 클레임 이름 아홉: 일부러 줄임. 14장 4절의 표가 묶음으로 적는다.
- 주소 모양의 `groups` 스코프: 일부러 뺌. 인가 서버마다 다르다.
- "서명만 확인하면 된다": 틀려서 뺌. 13장 3절은 다섯 가지를 모두 본다.
- NullPointer, PII, CH10: 말만 바뀜. 14장 4절이 어느 항목이든 없을 수 있다고 보고 짜라고 한다.

## 옛 12장 (PKCE)

새 글에서는 7장이고 맡은 장이 아니다. 되살려 달라고 할 것은 없다.

- "PKCE는 CSRF를 막지 못한다": 틀려서 뺌. 13장 4절과 15장 2절에서 막는 것을 보였다.
- `myapp`, BASE64URL, SHA256, SessionStorage, LocalStorage: 말만 바뀜.

## 옛 13장 (토큰 보호)

- MITM, 회사 안의 SSL 검사 프록시: 일부러 뺌. 16장 1절은 토큰이 머무는 자리 넷으로 정리했다.
- `request_id`로 재요청 가리기: 일부러 뺌. 규격에 없는 방법이고, 16장 3절이 잠금과 유예를 적는다.
- Token Binding(RFC 8471): 일부러 뺌. 쓰는 브라우저가 없다.
- `x-ssl-client-sha256` 헤더: 말만 바뀜. 16장 6절은 이름을 정한 RFC 9440의 `Client-Cert`를 든다.
- "교체와 DPoP를 함께 쓰면 가장 강력하다": 틀려서 뺌. 16장 5절과 Q8이 까닭을 적는다.
- NTP: 일부러 뺌. 시계가 어긋날 때의 여유는 13장 5절과 20장 2절에 있다.
- `fam_001`, `rt_a1`, `rt_b2`, `rt_c3`, `cnf.x5t`, PKI, M2M, B2C: 예시 이름이거나 말만 바뀜.

## 옛 14장 (토큰 보관과 BFF)

- XSS의 세 종류, `innerHTML`, `document.write`, `dangerouslySetInnerHTML`, `v-html`, Vue, Angular: 일부러 뺌. 17장은 스크립트가 들어온 뒤의 일을 다룬다. 막는 법은 이 블로그의 어느 스터디에도 자세히 없어서 `verify-11-20.md`의 "정해 달라는 것"에 적었다.
- Intercom, `ua-parser-js`, `node-ipc`: 2025년 `debug` 사고로 대신함(17장 1절).
- Double Submit Cookie, `Origin` 확인, `Sec-Fetch-Site`: 일부러 뺌. 17장 3절은 정해 둔 헤더와 CSRF 토큰으로 좁혔다.
- SRI: 일부러 뺌. OAuth가 아니라 웹 일반의 방법이다. 17장 5절은 바깥 스크립트를 줄이고 CSP를 켜라고 한다.
- Sam Newman이 제안했다: 틀려서 고침. 이름은 SoundCloud의 글에서 나왔다(17장 4절).
- 백엔드 없는 SPA에서 HttpOnly 쿠키에 토큰 두기: 틀려서 뺌. 17장 2절이 할 수 없는 까닭을 적는다.
- `draft-ietf-oauth-browser-based-apps`: RFC 10017로 나와 그 번호로 바꿨다.
- 세션 ID 128비트, 연표: 일부러 뺌.
- Same-Origin, Same-Site, `evil.example.com`, `api.example.com`, S3+CloudFront: 이름과 예만 바뀜.
