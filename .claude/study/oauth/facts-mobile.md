# 휴대폰 앱의 로그인에 관한 사실 자료 (18장, 그 밖의 장)

조사일: 2026-12-22. 규격은 RFC Editor와 IETF의 원문을, 플랫폼은 Android와 Apple의 개발자 문서를, 공급자는 저마다의 공식 문서를 직접 내려받아 읽었다. H절은 실습 서버(Keycloak 26.8.4)에서 돌려 본 결과다.

읽는 법
- MUST, SHOULD, MAY는 규격의 말을 그대로 둔다. 초안은 "초안"이라고 적는다.
- "(보조)"는 규격이나 플랫폼의 문서가 아니라 다른 회사의 문서, 포럼 답변이라는 표시다.
- 확인하지 못한 것은 J절에 있다.

## A. 규격

### A-1. RFC 8252 (OAuth 2.0 for Native Apps, 2017-10, BCP 212)

원문: https://www.rfc-editor.org/rfc/rfc8252.html

| 주제 | 내용 | 절 |
|---|---|---|
| 웹뷰 | 네이티브 앱은 앱 속 브라우저(embedded user-agent)로 인가 요청을 하면 안 된다(MUST NOT). 인가 서버는 웹뷰에서 온 요청을 알아채 막아도 된다(MAY) | 8.12 |
| 브라우저 | 바깥 브라우저(external user-agent)를 쓴다(MUST). 앱 위에 뜨는 브라우저 탭(in-app browser tab)을 쓸 수 있으면 그것을 권한다(RECOMMENDED) | 5, 6 |
| 공급자의 앱 | 인가 서버를 만든 곳의 앱이 브라우저 노릇을 하는 것도 기준에 맞을 수 있다. 자세한 것은 다루지 않는다 | 6 |
| PKCE | 공개 네이티브 앱은 반드시 쓴다(MUST). 인가 서버는 PKCE가 없는 네이티브 앱의 요청을 거절하는 것이 좋다(SHOULD) | 6, 8.1 |
| 돌아오는 길 | 인가 서버는 커스텀 스킴, 앱이 차지한 https 주소, 루프백 셋을 모두 지원한다(MUST). 앱은 가능하면 https 주소를 다른 둘보다 먼저 쓴다(SHOULD) | 7, 7.2 |
| 커스텀 스킴의 이름 | 자기 도메인을 뒤집은 이름을 쓴다(MUST). `com.example.app:/oauth2redirect`처럼 빗금은 하나다. 마침표가 없는 스킴은 인가 서버가 거절하는 것이 좋다(SHOULD). `myapp`을 맞지 않는 예로 든다 | 7.1, 8.4 |
| 루프백 | `http://127.0.0.1:{포트}/{경로}`, `http://[::1]:{포트}/{경로}`. 인가 서버는 요청할 때 어떤 포트를 적어도 받아 준다(MUST). `localhost`라는 이름은 권하지 않는다(NOT RECOMMENDED) | 7.3, 8.3 |
| 등록 | redirect URI 전체를 경로까지 등록하고 글자까지 비교한다. 루프백의 포트만 예외다(MUST). 네이티브 앱은 공개 클라이언트로 등록한다(MUST) | 8.4 |
| 시크릿 | 여러 사람에게 나눠 준 앱 속 시크릿은 비밀이 아니다. 앱의 신원을 증명하는 값으로 받아들이면 안 된다(MUST NOT) | 8.5 |
| **화면 없이 허락하기** | 클라이언트의 신원을 확인할 수 있을 때가 아니면, 사용자의 동의나 조작 없이 인가 요청을 자동으로 처리하지 않는다(SHOULD NOT). 전에 허락한 적이 있는 `client_id`라도 신원을 증명할 수 없으면 **허락한 적이 없는 것처럼** 다룬다(SHOULD). 앱이 차지한 https 주소로 돌려보내는 것은 신원의 증거로 받아들여도 된다(MAY) | 8.6 |
| 가짜 브라우저 | 앱이 브라우저처럼 꾸민 웹뷰를 띄울 수 있다. 좋은 앱이 모두 바깥 브라우저를 쓰면, 웹뷰로 로그인을 받는 앱은 그것만으로 나쁜 앱이라고 볼 수 있다 | 8.7 |
| state | 앱 사이에 주소를 넘길 때의 CSRF를 막으려고 state를 쓰라고 권한다(RECOMMENDED) | 8.9 |

웹뷰를 금지한 까닭으로 드는 것(8.12): 앱이 글쇠 입력을 모두 기록해 비밀번호를 얻고, 동의 화면을 대신 제출하고, 세션 쿠키를 베껴 사용자 행세를 할 수 있다. **인가 서버와 같은 회사의 믿는 앱이라도** 필요한 것보다 센 자격 증명에 닿으므로 최소 권한 원칙에 어긋난다. 주소창과 인증서 표시가 없어 진짜 사이트인지 알 수 없고, 확인하지 않고 비밀번호를 넣는 버릇을 들인다. 다른 앱이나 브라우저와 로그인 상태를 나누지 못해 매번 로그인해야 한다.

### A-2. OAuth 2.1 초안 18판(2026-12-11)이 더한 것

원문: https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18

- 8.4.3: 커스텀 스킴은 다른 앱이 같은 스킴을 쓰는 것을 막을 장치가 없으므로, 더 안전한 앞의 두 방법(https 주소, 루프백)을 쓸 수 없을 때만 쓴다. RFC 8252보다 세졌다.
- 8.1: 네이티브 앱에 공유 시크릿으로 클라이언트 인증을 요구하면 안 된다(MUST NOT). RFC 8252에서는 NOT RECOMMENDED였다.
- 8.5.1: 웹뷰는 대개 운영 체제가 격리해 두어, 웹 주소에 기대는 WebAuthn 같은 장치가 꺼져 있다고 적는다. RFC 8252에는 없던 문장이다.
- 7.3.1: 앱이 차지한 https 주소는 응답이 바라던 앱에 도착한다는 더 센 보장을 준다. 다만 **클라이언트를 인증하는 것은 아니고** 기밀 클라이언트로 만들어 주지도 않는다.
- 8.1.2: 앱의 진위를 증명하는 방법으로 Attestation-Based Client Authentication 초안을 가리킨다.

### A-3. RFC 9700 (2025-01, BCP 240)

- 2.1, 4.1.3: redirect URI는 글자까지 비교한다. 네이티브 앱의 localhost 주소는 포트가 달라도 받아 준다(MUST).
- 2.6: http redirect URI는 루프백만 허용한다.
- 4.14.2: 공개 클라이언트의 리프레시 토큰은 발신자에 묶거나 교체한다(MUST). 한동안 쓰지 않으면 만료시킨다(SHOULD). 비밀번호 변경이나 로그아웃 때 폐기해도 된다(MAY).

### A-4. 브라우저 없이 앱이 직접 로그인을 받는 초안

OAuth 2.0 for First-Party Applications 04판(2026-07-01), 작업 그룹 초안: https://datatracker.ietf.org/doc/html/draft-ietf-oauth-first-party-apps-04

- 인가 서버와 앱을 같은 곳이 만들고 사용자도 그렇게 아는 경우만을 위한 것이다(1.1, 9.1).
- 리다이렉트로 맡기는 방식을 일반적으로 더 권하고, 브라우저로 넘어가는 것이 사용을 크게 해칠 때만 생각하라고 적는다(1).
- 피싱 위험이 커지는 까닭 둘: 앱을 흉내 낸 앱에 비밀번호를 넣게 되고, 비밀번호를 넣어도 되는 곳이 늘어나 가짜를 가려내도록 가르치기 어려워진다(9.2).
- 앱의 진위를 확인하는 장치(attestation)를 함께 쓰라고 한다(9.3 SHOULD).

### A-5. RFC 6749 10.16절의 마지막 경우

네이티브 앱과 통신하는 서버가 **건네받은 액세스 토큰으로 사용자를 알아보는** 구조도 똑같이 뚫릴 수 있다고 직접 적는다. 공격자가 앱을 고쳐 훔친 액세스 토큰을 끼워 넣을 수 있기 때문이다. https://www.rfc-editor.org/rfc/rfc6749.html#section-10.16

## B. 로그인 화면을 여는 방법

### B-1. Android

| 방법 | 확인한 사실 | 출처 |
|---|---|---|
| WebView | 사용자의 브라우저와 쿠키, 로그인을 나누지 않는다. 앱이 자바스크립트로 안팎을 잇는다 | https://developer.android.com/develop/ui/views/layout/webapps/in-app-browsing-embedded-web (2026-12-16 갱신) |
| Custom Tabs | 사용자의 기본 브라우저가 그린다. 쿠키, 저장한 비밀번호, 권한을 브라우저와 나눠 쓴다. "Google로 로그인" 같은 다른 회사 로그인에 알맞다고 적는다 | 위와 같음, https://developer.android.com/develop/ui/views/layout/webapps/overview-of-android-custom-tabs (2026-12-08 갱신) |
| Auth Tab | 로그인만을 위한 Custom Tab. 결과를 인텐트가 아니라 콜백으로 앱에 바로 준다. Chrome 137부터. 지원하지 않으면 Custom Tabs로 저절로 넘어간다. http 주소로는 못 돌아온다 | https://developer.chrome.com/docs/android/custom-tabs/guide-auth-tab |
| 임시 탭(ephemeral) | 쿠키와 기록을 브라우저와 나누지 않고 닫으면 지운다. Chrome 136부터라고 적지만 지원 확인 API는 137부터라고 적는다 | https://developer.chrome.com/docs/android/custom-tabs/guide-ephemeral-tab |

- androidx.browser: 1.9.0(2025-07-30)에 Auth Tab이 정식으로 들어갔다. 지금 안정판은 1.10.0(2026-03-25). https://developer.android.com/jetpack/androidx/releases/browser
- 구글은 웹으로 하는 로그인을 Custom Tabs에서 Auth Tab으로 옮기라고 권하고, 그때도 RFC 8252에 따라 PKCE, state, nonce를 갖추라고 적는다. https://developer.android.com/identity/passkeys/architecture (2026-11-18 갱신)
- **Auth Tab의 https 주소**: 브라우저가 그 도메인과 앱의 주인이 같은지 Digital Asset Links로 확인한다. 커스텀 스킴에는 이 확인이 없다(위 문서의 표: "recommended over custom schemes, which don't require it").
- **웹뷰의 Passkey**: androidx.webkit 1.12.0부터 앱이 직접 켤 수 있다. 앱과 도메인을 `assetlinks.json`으로 이어 둔 자기 회사의 로그인에서만 되고, 다른 회사의 로그인 화면에서는 안 된다. 입력 칸에서 자동으로 제안하는 기능(Conditional UI)은 지원하지 않는다. "웹뷰에서는 Passkey가 안 된다"고 단정하지 않는다. (같은 문서, https://developer.android.com/identity/sign-in/credential-manager-webview)
- **Credential Manager**: Passkey, 비밀번호, Google 로그인을 한 창에서 고르게 하는 Jetpack 라이브러리. 앱이 자기 로그인 화면을 직접 그릴 때의 첫 권장이다. https://developer.android.com/identity/credential-manager

### B-2. iOS

| 방법 | 확인한 사실 | 출처 |
|---|---|---|
| WKWebView | 앱이 쿠키를 꺼내고(`WKHTTPCookieStore`) 스크립트를 넣는다 | https://developer.apple.com/documentation/webkit/wkhttpcookiestore |
| ASWebAuthenticationSession | 로그인 전용 창(iOS 12부터). 어느 도메인으로 로그인하는지 알려 주고 계속할지 먼저 묻는다. 같은 커스텀 스킴을 등록한 앱이 여럿이어도 **창을 띄운 앱에만** 결과를 준다 | https://developer.apple.com/documentation/authenticationservices/aswebauthenticationsession |
| https로 돌아오기 | iOS 17.4부터 `.https(host:path:)`. 그 호스트가 앱과 이어진 도메인이어야 한다 | https://developer.apple.com/documentation/authenticationservices/aswebauthenticationsession/callback/https(host:path:) |
| 임시 창 | `prefersEphemeralWebBrowserSession = true`면 쿠키를 나누지 않는다. 기본값은 false | https://developer.apple.com/documentation/authenticationservices/aswebauthenticationsession/prefersephemeralwebbrowsersession |
| SFSafariViewController | Safari와 데이터를 나누지 않는다. 나누려면 ASWebAuthenticationSession을 쓰라고 적는다 | https://developer.apple.com/documentation/safariservices/sfsafariviewcontroller |

- **세션 쿠키는 빠진다.** 임시 창이 아닐 때 "all cookies except session cookies are available to the browser"라고 적는다. 만료(Expires, Max-Age)가 없는 쿠키가 여기 해당한다. 로그인 쿠키에 만료가 없는 인가 서버라면 아이폰에서 한 번 로그인이 이어지지 않는다(H-4). https://developer.apple.com/documentation/authenticationservices/authenticating-a-user-through-a-web-service

## C. 돌아오는 길

### C-1. 커스텀 스킴
- Android: 여러 앱이 같은 주소를 받겠다고 등록할 수 있다. https://developer.android.com/privacy-and-security/risks/unsafe-use-of-deeplinks
- iOS: 여러 앱이 같은 스킴을 등록하면 어느 앱이 열릴지 정해져 있지 않다("undefined"). 뒤집은 도메인을 써도 다른 앱이 같은 이름을 등록하는 것을 막지 못한다. 유니버설 링크를 강하게 권한다. https://developer.apple.com/documentation/xcode/defining-a-custom-url-scheme-for-your-app
- **구글은 앱 흉내 내기 위험을 까닭으로 막았다.** 2023-10-02부터 새 Android 클라이언트에서 기본으로 꺼 두었고(고급 설정에서 켤 수 있음), 지금 문서는 "더 이상 지원하지 않는다"고 적는다. https://developers.googleblog.com/en/improving-user-safety-in-oauth-flows-through-new-oauth-custom-uri-scheme-restrictions/ , https://developers.google.com/identity/protocols/oauth2/native-app
- 카카오와 네이버의 SDK는 지금도 커스텀 스킴을 쓴다(F절).

### C-2. 앱 링크(Android App Links)와 유니버설 링크(iOS Universal Links)

| | Android | iOS |
|---|---|---|
| 도메인에 올릴 파일 | `/.well-known/assetlinks.json` | `/.well-known/apple-app-site-association`(확장자 없음) |
| 앱을 적는 값 | 패키지 이름, 서명 인증서의 SHA-256 지문 | `{앱 ID 접두사}.{번들 ID}` |
| 확인하는 때 | 앱을 설치할 때. Android 15부터 주기적으로 다시 확인(최대 7일). 14까지는 설치하거나 업데이트할 때만 | 설치할 때. iOS 14부터 Apple의 CDN이 받아 간다. CDN은 24시간 안에, 기기는 약 1주일마다 다시 본다 |
| 지원 | Android 6부터, 구글 서비스가 있는 기기 | iOS 9부터 |

- Apple은 유효한 인증서의 https로, 리다이렉트 없이 내주라고 한다. https://developer.apple.com/documentation/xcode/supporting-associated-domains
- **서명 지문 함정**: Play 앱 서명을 쓰면 개발자 컴퓨터에서 뽑은 지문과 사용자 기기의 지문이 다르다. Play Console에 맞는 값이 있다. https://developer.android.com/training/app-links/configure-assetlinks
- **iOS 로그인 창에는 `applinks`만으로 모자란다.** https 주소로 돌아오려면 AASA 파일의 `webcredentials`에도 앱을 적어야 한다(AppAuth-iOS 3.1.0 안내문). https://github.com/openid/AppAuth-iOS
- 앱이 없거나 확인에 실패하면 그 주소는 브라우저에서 그냥 열린다. 코드가 붙은 요청이 우리 웹 서버로 온다는 뜻이다. https://developer.android.com/training/app-links/about , RFC 8252 8.1
- Android 12부터 확인되지 않은 앱은 https 링크를 받지 못하고 브라우저가 연다. https://developer.android.com/about/versions/12/behavior-changes-all

### C-3. 루프백
- 구글은 Android, iOS, Chrome 앱 클라이언트에서 루프백을 막았다(새 클라이언트 2022-03-14, 전체 2022-10-21). 같은 기기의 다른 앱이 가로챌 수 있어서다. 데스크톱 앱에는 계속 권한다. https://developers.google.com/identity/protocols/oauth2/resources/loopback-migration

## D. 토큰을 두는 곳

- **Android Keystore는 토큰이 아니라 열쇠를 두는 곳이다.** 토큰은 Keystore의 열쇠로 암호화해 앱의 파일에 둔다. 열쇠는 꺼낼 수 없다. 앱의 프로세스가 뚫리면 공격자가 그 기기에서 열쇠를 **쓸 수는 있어도** 밖으로 꺼내지는 못한다. 운영 체제가 뚫려도 하드웨어에 묶인 열쇠라면 마찬가지다. https://developer.android.com/privacy-and-security/keystore (2026-12-11 갱신)
- 옛 예제의 `EncryptedSharedPreferences`(androidx.security:security-crypto)는 1.1.0-alpha07(2025-04-09)부터 모든 API가 폐기 예정이다. Keystore를 직접 쓰라고 한다. https://developer.android.com/jetpack/androidx/releases/security
- **iOS Keychain에는 토큰 자체를 넣는다.** 암호화된 작은 데이터베이스다. 기본값은 잠금이 풀렸을 때만 읽을 수 있고, `…ThisDeviceOnly`가 붙은 값은 새 기기로 옮겨 가지 않는다. 뒤에서 도는 앱이 읽으려면 `AfterFirstUnlock` 계열을 쓴다. https://developer.apple.com/documentation/security/restricting-keychain-item-accessibility
- Keychain의 값은 쓸 때 메모리에 평문으로 올라오므로 앱이 뚫리면 함께 드러날 수 있다. Apple이 개인 키에 대해 직접 적은 말이다. https://developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave
- 앱을 지우면: Android는 앱의 저장 공간이 지워지고(https://developer.android.com/training/data-storage/app-specific), Keystore의 열쇠도 정리된다(https://source.android.com/docs/security/features/keystore 의 `clear_ns`). iOS Keychain은 남는지 지워지는지 정해진 약속이 없다(보조: https://docs.amplify.aws/gen1/swift/build-a-backend/auth/app-uninstall/ ). 그래서 설치한 뒤 처음 켤 때 옛 값을 지우는 방법을 쓴다.

## E. 웹뷰 로그인을 막은 곳

- 구글: 2016-08-22에 예고해 2017-04-20부터 막기 시작했고, 2021-09-30부터 모든 웹뷰를 막았다. 오류는 `disallowed_useragent`다. 지금 정책(2026-08-05 고침)도 개발자가 다룰 수 있는 앱 속 브라우저로 인가 요청을 보내지 말라고 한다. https://developers.googleblog.com/2016/08/modernizing-oauth-interactions-in-native-apps.html , https://developers.googleblog.com/2021/06/upcoming-security-changes-to-googles-oauth-2.0-authorization-endpoint.html , https://developers.google.com/identity/protocols/oauth2/policies
- 웹 개발자도 만난다. 다른 앱의 앱 속 브라우저에서 우리 웹을 연 사용자가 구글 로그인을 누르면 같은 오류가 난다고 구글 문서가 적는다(위의 native-app 문서). 카카오톡 인앱브라우저의 Android UserAgent에는 웹뷰를 뜻하는 `wv`가 들어 있다. https://developers.kakao.com/docs/ko/kakaologin/utilize
- 카카오 iOS SDK는 웹뷰를 쓰지 않고 기본 브라우저를 연다. 같은 브라우저에 카카오계정 로그인이 남아 있으면 아이디와 비밀번호를 건너뛴다. https://developers.kakao.com/docs/ko/kakaologin/ios
- 네이버 Android SDK는 5.2.0에서 웹뷰를 없앴다. https://developers.naver.com/docs/login/android/android.md

## F. SDK가 받은 것을 우리 서버로 보낼 때

### F-1. 공급자마다의 말

| 공급자 | 앱이 서버로 보낼 것 | 서버가 할 일 | 출처 |
|---|---|---|---|
| 구글 | ID 토큰. 사용자 번호를 그대로 보내면 안 된다 | 서명, `aud`, `iss`, `exp`. `aud`를 보는 까닭을 "악성 앱에 발급된 ID 토큰이 우리 서버에서 쓰이는 것을 막으려고"라고 적는다 | https://developers.google.com/identity/gsi/web/guides/verify-google-id-token , https://developers.google.com/identity/sign-in/android/backend-auth |
| 애플 | ID 토큰과 인가 코드 | 서명, `nonce`, `iss`, `aud`, `exp` | https://developer.apple.com/documentation/signinwithapple/verifying-a-user |
| 네이버(SDK 6.0.0부터) | ID 토큰. API를 계속 부를 거면 인가 코드와 `code_verifier` | ID 토큰이면 서명, 발급자, 대상, 만료, nonce를 "반드시". 코드면 서버가 직접 바꾼다 | https://developers.naver.com/docs/login/ios/ios.md , https://developers.naver.com/docs/login/android/android.md |
| 카카오 | 따로 다룬 절이 없다. ID 토큰 검증 방법(`iss`, `aud`, `exp`, `nonce`, 서명)만 있다 | (보조) 데브톡의 카카오 담당자는 ID 토큰을 함께 보내 확인하라고 답했다(2024-08-20) | https://developers.kakao.com/docs/ko/kakaologin/utilize , https://devtalk.kakao.com/t/sdk/139111 |

- 구글의 `setServerClientId`에는 **서버(웹)의 client_id**를 넣는다. ID 토큰의 `aud`가 그 값이 된다. nonce를 넣을 수 있고 서버가 같은 값인지 보라고 한다. https://developer.android.com/identity/sign-in/credential-manager-siwg-implementation
- 구글은 `serverAuthCode`로 코드를 서버에 넘기는 방법도 준다. https://developers.google.com/identity/sign-in/ios/offline-access
- 카카오 SDK로 받은 ID 토큰의 `aud`는 REST API 키가 아니라 **SDK를 초기화할 때 쓴 앱 키**(네이티브 앱 키)다. https://developers.kakao.com/docs/ko/kakaologin/rest-api
- 카카오 SDK는 코드를 받아 토큰으로 바꾸는 일까지 스스로 한다. 앱이 코드를 꺼내 서버로 넘길 수 없다(보조, 데브톡 담당자 답변 2023-07-18: https://devtalk.kakao.com/t/ios/130676 ).
- 카카오 담당자의 데브톡 답변은 시기에 따라 다르다. 액세스 토큰 전달을 "지양"(2023-07), "보내도 문제없다, 토큰을 보내 검증하는 것이 좋다"(2023-11), "ID 토큰을 함께 보내 검증"(2024-08).

### F-2. 네이버 로그인 SDK 6.0.0
- PKCE와 OpenID Connect를 쓰고 클라이언트 시크릿과 리프레시 토큰을 쓰지 않는다. 개발자센터에서 "SDK v6.0.0 이상" 환경을 고르면 공개 클라이언트가 된다.
- 로그인은 네이버 앱이 있으면 네이버 앱으로, 없으면 Custom Tabs나 ASWebAuthenticationSession으로 한다. 돌아오는 길은 iOS가 `nidlogin.{Bundle ID}` 스킴(네이버 앱에서 돌아올 때 유니버설 링크를 고를 수 있음), Android는 Custom Tabs에서 앱 링크를 고를 수 있다.
- `requestAuthorizationCode()`는 코드, `codeVerifier`, redirect URI, nonce를 돌려주고 토큰은 서버가 받는다. 접근 토큰은 1시간이다.
- SDK는 ID 토큰의 서명을 확인하지 않는다.

### F-3. 카카오 로그인 SDK
- `loginWithKakaoTalk()`(권장)은 카카오톡 앱으로 넘어가 로그인하고 돌아온다. `loginWithKakaoAccount()`는 기본 브라우저를 연다. 돌아오는 주소는 `kakao{네이티브 앱 키}://oauth` 커스텀 스킴이다.
- REST API로 붙이면 카카오톡이 아니라 카카오계정과 비밀번호로만 인증한다(FAQ). 앱이 SDK를 고르는 까닭이 대개 이것이다(추론). https://developers.kakao.com/docs/ko/kakaologin/faq
- 액세스 토큰 정보 조회(`/v1/user/access_token_info`)가 토큰을 발급받은 앱의 `app_id`를 돌려준다.
- 앱에서 받은 액세스 토큰은 12시간, 리프레시 토큰은 2달이다.

### F-4. 액세스 토큰만으로 어느 앱의 것인지 알 수 있나
- 카카오는 위의 `app_id`로 알 수 있다. 네이버의 유효성 확인 응답에는 결과 코드와 메시지뿐이라 알 수 없다. https://developers.naver.com/docs/login/devguide/devguide.md
- **카카오와 네이버는 사용자 번호를 앱마다 다르게 준다**(둘 다 디스커버리의 `subject_types_supported`가 `pairwise`). 다른 앱이 받은 토큰으로 조회하면 다른 번호가 나오므로, 번호로만 회원을 찾는 서버는 곧바로 뚫리지 않는다. 이메일로 찾으면 뚫린다. 구글은 `public`이라 번호로 찾아도 뚫린다. https://developers.kakao.com/docs/ko/documentation-guideline/glossary , https://developers.naver.com/docs/login/profile/profile.md

## G. AppAuth (OpenID 재단)

| | 최근 판 | 상태 |
|---|---|---|
| AppAuth-iOS | 3.1.0, 2026-12-03 | 활발하다. iOS 15부터. ASWebAuthenticationSession을 쓰고, 3.1.0에서 https로 돌아오기(iOS 17.4부터)를 더했다. CocoaPods 배포는 3.0.0이 마지막 |
| AppAuth-Android | 0.11.1, **2021-12-22** | 저장소는 열려 있지만 5년째 새 판이 없다. Custom Tabs를 쓰고 Auth Tab은 지원하지 않는다(열린 이슈 1146) |

- 둘 다 웹뷰를 일부러 지원하지 않는다고 적는다. https://github.com/openid/AppAuth-iOS , https://github.com/openid/AppAuth-Android

## H. 실습 서버에서 확인한 것 (Keycloak 26.8.4, `farm-app`)

1. **redirect URI 비교** `saessak://callback`과 `http://127.0.0.1/*`를 등록한 상태. `saessak://callback/`(끝 빗금), `saessak:/callback`, 대소문자가 다른 것, `saessak://callback?x=1`, 등록하지 않은 https 주소, `http://localhost:…`, `http://[::1]:…`, `https://127.0.0.1:…`는 모두 400 "잘못된 매개변수: redirect_uri". 마침표가 없는 스킴 `saessak`도 받아 준다(규격은 거절을 권한다).
2. **루프백의 포트** 포트 없이 `http://127.0.0.1/callback`으로 등록하면 어떤 포트든 받고 경로는 정확히 같아야 한다. **포트까지 적어 등록하면 그 포트만 받는다**(규격은 어떤 포트든 받으라고 한다). `localhost`와 `[::1]`은 따로 등록해야 하고, 등록하면 똑같이 포트가 자유롭다.
3. **화면 없이 허락** 민지가 로그인한 브라우저에서 `client_id=farm-app`과 자기 PKCE 값으로 새 요청을 보내면 화면 없이 코드가 나오고 토큰까지 받는다(200). 처음보다 넓은 `fields.write`도 받는다. 동의를 켜면 처음 한 번만 동의 화면이 나오고 두 번째부터는 다시 화면이 없다. 로그인 쿠키를 보지 않는 흐름을 이 클라이언트에만 걸면(`authenticationFlowBindingOverrides`) 매번 로그인 화면이 나오고 `farm-web`은 그대로 이어진다. 앱 링크만 등록하면 `saessak://callback`은 400이다.
4. **로그인 쿠키** `KEYCLOAK_IDENTITY`에는 만료가 없다(`KEYCLOAK_SESSION`에는 `Max-Age=36000`). 만료가 있는 쿠키만 남기고 다시 찾아가면 로그인 화면이 나온다. 로그인 유지를 켜고 표시하면 `KEYCLOAK_IDENTITY`에도 `Max-Age=36000`이 붙고, 같은 시험에서 화면 없이 지나간다.
5. **오래가는 로그인** 보통의 리프레시 토큰은 30분, `offline_access`를 더하면 30일(`refresh_expires_in: 2592000`)이고 갱신할 때마다 새로 30일이 된다.
   - **`offline_access`로 로그인하면 브라우저에 로그인이 남지 않는다.** 앱이 이 스코프로 먼저 로그인한 다음 같은 브라우저로 `farm-web`에 가면 로그인 화면이 나온다. 웹에 먼저 로그인해 두었으면 앱은 화면 없이 지나가고 웹의 로그인도 남는다. 26.1.0부터의 동작이다: https://www.keycloak.org/docs/latest/upgrading/index.html#offline-access-removes-the-associated-online-session-if-the-offline_scope-is-requested-in-the-initial-exchange
   - 웹에서 로그아웃하면 보통의 리프레시 토큰은 400(`Session not active`), `offline_access`로 받은 것은 200이다.
   - 로그인 유지를 켜고 유지 시간을 30일로 늘리면(`ssoSessionIdleTimeoutRememberMe`), 표시한 사람의 보통 리프레시 토큰도 30일이 되고 웹으로 화면 없이 이어진다. 웹에서 로그아웃하면 앱도 끊긴다. 표시하지 않은 사람은 30분 그대로다.
6. **잃은 휴대폰** 아래 표. 보통의 리프레시 토큰과 `offline_access` 둘 다 같은 결과다.

   | 서버에서 한 일 | 잃은 휴대폰의 갱신 | 새 휴대폰의 갱신 |
   |---|---|---|
   | 그 기기의 로그인만 끝냄 | 400 | 200 |
   | 사용자의 로그인을 모두 끝냄 | 400 | 400 |
   | 계정을 잠금 | 400 `User disabled` | 400 |
   | 잠갔다가 풂 | **200** | 200 |
   | 운영자가 비밀번호를 바꿈 | **200** | 200 |
   | 사용자가 비밀번호를 바꿈, "다른 기기에서 로그아웃"을 고름 | 400 | 400 |
   | 사용자가 비밀번호를 바꿈, 고르지 않음(기본) | **200** | 200 |

   "다른 기기에서 로그아웃" 칸은 26.3.0부터 꺼진 채로 나오고, 고르면 오프라인 세션까지 끊는다: https://www.keycloak.org/docs/latest/upgrading/index.html#signing-out-from-other-devices-now-disabled-by-default

   로그인이 시스템 브라우저에서 일어나므로 계정 화면의 기기 목록에 휴대폰의 운영 체제와 브라우저가 나온다.
7. **폐기** 공개 클라이언트는 시크릿 없이 `client_id`와 토큰만으로 폐기할 수 있다(200, 그 뒤 갱신 400).
8. **ID 토큰으로 로그인받기** 서버가 내준 nonce와 `aud=farm-app`을 보는 코드(PyJWT 2.11.0)에 토큰 일곱을 넣었다. 맞는 토큰만 통과하고, 같은 토큰을 다시 내기, 수확일지가 받은 ID 토큰, 다른 로그인에서 나온 우리 앱의 ID 토큰, 액세스 토큰, nonce 없는 토큰은 거절됐다. 반대로 수확일지가 받은 액세스 토큰으로 UserInfo를 부르면 200과 민지가 온다.

## I. 흔히 잘못 알려진 것

1. "우리 회사 앱이면 웹뷰로 로그인을 받아도 된다." 규격은 같은 회사의 앱도 예외로 두지 않는다. (A-1)
2. "PKCE를 쓰니 다른 앱이 우리 앱 행세를 해도 괜찮다." PKCE는 시작한 쪽과 끝낸 쪽이 같은지만 본다. 흉내 낸 앱이 처음부터 시작하면 막지 못한다. (H-3)
3. "SFSafariViewController를 쓰면 Safari의 로그인이 이어진다." 나누지 않는다. (B-2)
4. "토큰은 Android Keystore에 저장한다." 저장하는 것은 열쇠다. (D)
5. "비밀번호를 바꾸면 잃어버린 휴대폰도 로그아웃된다." 인가 서버마다 다르다. Keycloak은 바꾸는 화면에서 "다른 기기에서 로그아웃"을 골랐을 때만 끊는다. (H-6)
6. "앱에서 로그인해 두면 웹에도 늘 화면 없이 들어간다." Keycloak에서 `offline_access`로 로그인하면 이어지지 않는다. (H-5)
7. "휴대폰 앱은 back-channel logout을 받는다." 바깥에서 부를 주소가 없다. 다음 갱신이 실패할 때 안다.
8. "유니버설 링크 파일에 `applinks`만 있으면 iOS 로그인 창에서도 https로 돌아온다." `webcredentials`가 필요하다. (C-2)

## J. 확인하지 못한 것

- iOS에서 앱을 지운 뒤 Keychain의 값이 남는지에 대한 Apple의 문서. 개발자 포럼에 답변이 있지만 사람인지 확인하는 화면이 떠서 원문을 읽지 못했다.
- 실제 Android와 iOS 기기에서의 동작. 휴대폰의 브라우저가 하는 일은 HTTP로 흉내 냈다(H-3, H-4).
- 카카오와 네이버의 SDK로 실제 로그인해 받은 토큰. 문서와 공개된 디스커버리 문서만 보았다.
- WKWebView에서 Passkey를 쓸 수 있는 조건. 브라우저 앱에 대한 설명만 찾았다.
