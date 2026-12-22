# 옛 1~7장에서 빠진 말 판정

- 견준 것: 옛 글 01~07장(커밋 `fbc133f16`)과 지금 글 1~29장. `check_preserve.py --full`로 뽑은 목록에, 옛 글을 직접 읽고 찾은 한글로만 적힌 사실을 더했다
- 결과: 되살림 12묶음, 틀려서 뺌 11묶음, 나머지는 일부러 뺌이거나 이름만 바뀐 것
- 자리는 "장, 절"로 적었다. 맡지 않은 장에만 되살려야 하는 것은 하나이고 맨 아래에 적었다

## 옛 1장 비밀번호를 빌려주던 시절

- OAuth 1.0의 해(2010)와 RFC 5849: **되살림**(1장 5절). 옛 글은 "표준화에 성공했다"고 했지만 상태가 Informational이라 "참고용 문서"로 고쳐 넣었다
- Same-Origin Policy(동일 출처 정책): **되살림**(10장 1절). 새 글에는 규칙의 설명만 있고 이름이 어디에도 없었다
- mail.google.com과 docs.google.com의 쿠키 공유: 일부러 뺌. 같은 이야기가 23장 1절의 `Domain=` 문단에 있다
- AOL의 OpenAuth: 일부러 뺌. 구글, 야후, Flickr 셋으로 뜻이 통한다
- Blaine Cook, Twitter: 이름만 바뀜(블레인 쿡, 트위터). Chris Messina는 일부러 뺌
- HMAC-SHA1, nonce, timestamp(1.0의 서명): 일부러 뺌. 쓰지 않는 규격의 세부다. 서명을 계산해야 했다는 것만 남겼다
- SNS, Gmail, Leakage, All or Nothing, `id:pw`, IoT: 이름만 바뀜(소셜 서비스, 메일, 네 문제의 우리말 제목, 쌍점으로 잇는 설명, 단말기)

## 옛 2장 세션과 토큰

- Stateful, Stateless: **되살림**(2장 1절)
- Sticky Session, Session Clustering, 외부 Redis: **되살림**(2장 4절). 방법 셋은 그대로 있었고 이름만 없었다. "붙박이 연결"은 Keycloak 24장의 표기에 맞췄다
- 블랙리스트: **되살림**(2장 4절)
- "액세스 토큰은 메모리, 리프레시 토큰은 HttpOnly 쿠키": **틀려서 뺌**. 서버가 없는 앱은 HttpOnly 쿠키를 심을 수 없다(17장 2절)
- "HttpOnly면 스크립트에서 안전": **틀려서 뺌**. 값만 못 읽을 뿐 요청은 보낸다(2장 5절)
- "최신 브라우저의 SameSite 기본값은 Lax": **틀려서 뺌**. Firefox와 Safari는 그렇지 않다(2장 5절)
- 액세스 토큰 5~15분, 5~60분: **틀려서 뺌**(근거가 없는 수). 규격의 "한 시간 이하"와 실습의 5분으로 바꿨다(9장 1절)
- SESSIONID, `user_id`, `expires_at`, A.com, B.com: 이름만 바뀜(예시)
- Header+Payload, HMAC-SHA256: 12장으로 옮김
- DPoP, mTLS: 16장으로 옮김

## 옛 3장 인증과 인가

- OTP: **되살림**(3장 1절)
- Who are you, Something you know 같은 영어 문구: 일부러 뺌
- ACL: 일부러 뺌. 견주는 일은 Zanzibar 스터디 1장이 맡는다
- `mail.send`, KE123편, 23A 좌석: 이름만 바뀜(예시)
- "액세스 토큰으로 사용자를 알아보면 늘 위험하다": **틀려서 뺌**. 자기 서버가 직접 코드로 바꿔 받은 토큰은 걸리지 않는다(11장 2절)
- "2012년 Facebook iOS SDK의 취약점": **틀려서 뺌**. 11장 2절이 실제 경위로 다시 적었다

## 옛 4장 권한을 빌려준다는 것

- 최소 권한 원칙: **되살림**(4장 2절)
- 동의 피로(consent fatigue): **되살림**(4장 3절)
- 스코프 이름 짓기(`read:profile`, `write:posts`, 읽기와 쓰기 나누기): **되살림**(4장 2절). 까닭을 붙여 두 문장으로 줄였다
- `org:admin`, `team:write`(조직의 층을 이름에 넣기): 일부러 뺌. 어느 조직인지는 스코프가 아니라 API가 판단한다는 4장 5절과 어긋난다
- `drive.metadata.readonly`, `drive.appdata`: 일부러 뺌. 셋으로 단계가 드러난다
- 동의 기록이 GDPR의 법적 증빙이 된다: 일부러 뺌. OAuth의 동의 화면이 법의 동의를 대신한다고 읽힐 수 있다

## 옛 5장 네 역할과 두 엔드포인트

- M2M(Machine-to-Machine): **되살림**(8장 1절)
- "서버 데몬과 CLI는 Confidential": **틀려서 뺌**. 내려받아 쓰는 명령줄 도구는 공개 클라이언트다(5장 5절)
- Kakao: 이름만 바뀜(카카오)
- `/device_authorization`: 이름만 바뀜. 8장 5절이 실습 서버의 주소(`/auth/device`)로 보인다
- 1회용 코드, Django, Vue: 이름만 바뀜(예시)
- RFC 7517: 맡지 않은 장이다. 맨 아래에 적었다

## 옛 6장 인가 코드 흐름

- Grant Type이라는 이름: **되살림**(6장 3절, 10장 첫머리와 Q4). "흐름"으로만 적혀 있어 면접에서 듣는 말과 이어지지 않았다
- `state`로 보던 화면 되돌리기: 일부러 뺌. 19장 2절이 열려던 주소를 세션에 적어 두는 방법으로 설명한다
- `invalid_redirect_uri` 오류: **틀려서 뺌**. 이런 오류는 앱으로 돌려보내지 않고 인가 서버 화면에서 멈춘다(6장 6절)
- Front-channel, Back-channel: 이름만 바뀜(프론트채널, 백채널)
- CDN, `window.location`, WDJB-MJHT, Netflix, YouTube: 이름만 바뀜(프록시, 지금 주소, 실습의 코드, 텔레비전)

## 옛 7장 다른 그랜트 유형

- Confused Deputy(혼동된 대리인): **되살림**(8장 2절). 보안 23장의 표기에 맞췄다
- Implicit의 토큰이 Referer나 CSS로 샌다: **틀려서 뺌**. `#` 뒤는 Referer에 실리지 않는다(10장 1절)
- ROPC가 MFA와 위험 기반 인증을 우회한다: **틀려서 뺌**. 우회하는 것이 아니라 로그인이 막힌다(10장 2절)
- "Azure AD는 2024년부터 새 앱의 ROPC를 차단": **틀려서 뺌**. 근거를 찾지 못했고, 마이크로소프트의 문서는 다중 인증이 필요한 사용자가 차단된다고만 적는다(10장 2절)
- `window.location.href`: 일부러 뺌
- ERP와 CRM의 연동, `reports.read`, `metrics.write`, `files.write`: 이름만 바뀜(예시)
- Sender-constrained: 이름만 바뀜(소유 증명 토큰, 16장 4절)

## 되살릴 자리가 맡지 않은 장인 것

- RFC 7517(JWKS의 모양을 정한 규격): 12장 3절의 "이 목록을 **JWKS**(JSON Web Key Set)라고 하며" 문장에 링크를 달면 된다. 뜻은 이미 다 있어 급하지 않다
