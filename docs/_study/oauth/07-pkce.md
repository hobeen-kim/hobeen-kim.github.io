---
title: "PKCE: 가로챈 코드를 쓸모없게"
description: "휴대폰에서 인가 코드가 다른 앱으로 넘어가는 사고에서 출발해, 코드를 요청한 쪽만 토큰을 받게 하는 PKCE를 직접 만들고 실습 서버에서 확인한다."
date: 2026-12-22
tags: [OAuth, PKCE, 인가코드흐름, 보안]
prev: /study/oauth/06-authorization-code-flow
next: /study/oauth/08-client-credentials-device-flow
---

# PKCE: 가로챈 코드를 쓸모없게

## 면접 질문

::: details Q1. (기본) PKCE는 무엇이고 어떻게 동작하는가?
인가 코드를 요청한 쪽만 그 코드를 토큰으로 바꿀 수 있게 묶는 장치다. 앱은 로그인을 시작할 때마다 짐작할 수 없는 값인 `code_verifier`를 만들어 쥐고 있고, 그것을 해시한 `code_challenge`를 인가 요청에 실어 보낸다. 토큰을 요청할 때 원래 값을 내면, 인가 서버가 다시 해시해서 처음 받은 값과 같은지 확인한다. 코드만 가로챈 쪽은 원래 값을 모르므로 토큰을 받지 못한다.
:::

::: details Q2. (기본) 휴대폰에서 인가 코드를 가로채는 일은 어떻게 일어나는가?
휴대폰 앱은 `saessak:`처럼 스스로 정한 스킴을 등록해 두고, 로그인이 끝난 브라우저에서 그 주소로 돌아온다. 그런데 스킴에는 주인이 없어서 다른 앱도 같은 이름을 등록할 수 있다. 그 앱이 열리면 코드가 담긴 주소가 통째로 넘어간다. 휴대폰 앱은 시크릿이 없는 공개 클라이언트라, PKCE가 없으면 가로챈 쪽이 코드와 `client_id`만으로 토큰을 받는다.
:::

::: details Q3. (기본) code_challenge는 주소에 그대로 드러난다. 왜 괜찮은가?
해시는 거꾸로 계산할 수 없기 때문이다. challenge를 봐도 원래의 verifier를 되돌려 낼 수 없고, verifier는 32바이트 난수라 하나씩 넣어 맞힐 수도 없다. `plain` 방식은 두 값이 같아서 이 성질이 없다. 그래서 `S256`만 쓰고, OAuth 2.1 초안은 `plain`을 없앴다.
:::

::: details Q4. (응용) 클라이언트 시크릿이 있는 서버 앱에도 PKCE가 필요한가?
필요하다. 공격자가 훔친 코드를 자기 브라우저에서 진짜 앱에 끼워 넣으면, 앱의 서버가 자기 시크릿을 붙여 대신 토큰을 받아 준다. 시크릿은 요청을 보낸 서버가 누구인지만 말해 준다. 그 코드가 지금 이 브라우저에서 시작한 로그인의 것인지는 말해 주지 않는다. PKCE를 쓰면 공격자의 세션에 있는 verifier와 훔친 코드에 적힌 challenge가 맞지 않아 인가 서버가 거절한다.
:::

::: details Q5. (응용) 시크릿이 없는 앱은 PKCE로 자기를 증명하는 셈인가?
아니다. PKCE가 확인하는 것은 코드를 요청한 쪽과 찾으러 온 쪽이 같다는 것까지다. `client_id`를 아는 사람은 누구나 자기 verifier와 challenge를 만들어 그 앱의 이름으로 로그인을 시작할 수 있다. 그래서 시크릿이 있는 앱은 PKCE를 쓰더라도 클라이언트 인증을 함께 한다.
:::

::: details Q6. (응용) PKCE를 쓰면 state는 없어도 되는가?
규격은 인가 서버가 PKCE를 지원하는 것을 확인했다면 CSRF를 막는 일도 PKCE에 맡겨도 된다고 한다. 다만 PKCE를 모르는 서버는 그 값을 말없이 무시하므로, 확인하지 않은 앱은 보호받는다고 착각하게 된다. `state`는 앱이 스스로 확인하는 값이라 서버가 무엇을 지원하든 통한다. 둘 다 라이브러리가 만들어 주니 함께 쓰는 편이 안전하다.
:::

::: details Q7. (응용) PKCE를 붙였더니 로그인은 되는데 토큰 요청이 invalid_grant로 실패한다. 어디를 보는가?
먼저 인가 요청의 주소에 `code_challenge_method=S256`이 있는지 본다. PKCE를 필수로 정하지 않은 앱에서 이 값을 빠뜨리면, 인가 서버는 `plain`으로 여기고 두 값을 해시 없이 비교한다. 다음으로 규격 부록의 예시 값을 넣어 계산이 맞는지 검산한다. 둘 다 맞으면 토큰 요청에 낸 verifier가 이 로그인을 시작할 때 만든 것인지 본다. 탭이 여러 개이거나 서버가 여러 대면 다른 로그인의 것을 꺼내 오기 쉽다.

Keycloak에서는 실패한 요청을 다시 보내면 문구가 `Code not valid`로 바뀐다. 그래서 첫 번째 실패의 문구를 봐야 한다.
:::

::: info 학습 목표
- 휴대폰에서 인가 코드가 다른 앱으로 넘어가는 과정을 순서대로 설명할 수 있다.
- verifier에서 challenge를 계산하고, 규격의 예시 값으로 맞는지 확인할 수 있다.
- PKCE 때문에 실패한 응답을 보고 어느 값이 어긋났는지 진단할 수 있다.
- 시크릿이 있는 서버에도 PKCE가 필요한 까닭을 코드 주입의 순서로 설명할 수 있다.
- `state`와 PKCE를 누가 확인하고 무엇을 막는지로 비교할 수 있다.
:::

::: tip 시작하기 전에
[5장](/study/oauth/05-roles-and-terms)에서 클라이언트 시크릿과 공개 클라이언트를, [6장](/study/oauth/06-authorization-code-flow)에서 인가 코드 흐름과 `state`를 먼저 읽는다.
:::

민지가 이번에는 휴대폰에서 새싹농장 앱을 연다. 로그인 단추를 누르면 브라우저가 열리고, 비밀번호를 넣으면 다시 앱으로 돌아온다. 6장에서 본 흐름 그대로지만 두 가지가 다르다. 새싹농장 앱에는 시크릿이 없다. 그리고 브라우저에서 앱으로 돌아오는 길을 휴대폰의 운영 체제가 안내한다.

운영 체제가 엉뚱한 앱을 열면 코드는 그 앱으로 간다. 시크릿이 없는 앱의 코드는 주운 쪽이 그대로 토큰으로 바꿀 수 있다. 이 장에서 만들어 볼 PKCE는 코드가 새는 길을 막는 장치가 아니다. 새어 나간 코드를 쓸모없게 만드는 장치다.

## 1. 코드를 가로채는 앱

수확일지 같은 웹사이트에는 `https://diary.example/callback`처럼 돌아올 주소가 있다. 휴대폰에 깔린 앱에는 그런 주소가 없다. 그래서 앱은 설치될 때 "`saessak:`으로 시작하는 주소는 내가 받겠다"고 운영 체제에 등록해 둔다. 주소의 맨 앞, `https`가 있던 자리에 앱이 정한 이름을 넣는 이 방식을 **커스텀 URL 스킴**(custom URL scheme)이라고 한다. 로그인이 끝난 브라우저가 `saessak://callback?code=…`를 열면, 운영 체제는 그 이름을 등록한 앱을 찾아 띄우고 주소를 통째로 넘긴다.

그런데 이 이름에는 주인이 없다. 규격은 `example.saessak.farm`처럼 자기 도메인을 거꾸로 적은 이름을 쓰라고 한다(실습의 `saessak`은 읽기 쉽게 줄인 것이다). 그러면 우연히 겹치는 일은 줄지만, 누가 일부러 같은 이름을 등록하는 것까지 막지는 못한다.

민지가 며칠 전에 내려받은 손전등 앱이 실은 공격자가 만든 것이고, 새싹농장 앱과 같은 스킴을 등록해 두었다고 하자. 이럴 때 [안드로이드](https://developer.android.com/training/app-links/create-deeplinks)는 어느 앱으로 열지 묻는 창을 띄우고, 기본 앱을 정해 두었다면 묻지 않고 그 앱을 연다. 아이폰에서는 어느 앱이 열릴지 [정해져 있지 않다](https://developer.apple.com/documentation/xcode/defining-a-custom-url-scheme-for-your-app)고 애플이 문서에 적어 두었다. 손전등 앱이 열리면 코드도 손전등 앱으로 간다.

코드를 손에 넣은 뒤는 쉽다. 새싹농장 앱은 시크릿이 없는 공개 클라이언트라서, 토큰을 요청할 때 내는 것이 코드와 `client_id`, redirect URI뿐이다. 뒤의 두 값은 처음부터 비밀이 아니고 코드는 방금 얻었다. 인가 서버가 보기에는 새싹농장 앱이 보낸 요청과 다를 것이 없다.

![같은 스킴을 등록한 손전등 앱이 인가 코드를 받아 민지의 액세스 토큰까지 얻는 순서](/images/study-oauth/07-intercept-light.png)
![같은 스킴을 등록한 손전등 앱이 인가 코드를 받아 민지의 액세스 토큰까지 얻는 순서](/images/study-oauth/07-intercept-dark.png)

5번에서 길이 갈렸다. 새싹농장 앱으로 가야 할 코드가 손전등 앱으로 갔고, 그 뒤는 6장에서 본 토큰 요청과 똑같이 끝났다. PKCE를 정한 [RFC 7636](https://www.rfc-editor.org/rfc/rfc7636.html#section-1)은 이런 공격이 실제로 관찰됐다고 적는다.

가로채기를 줄이는 길도 있다. 돌아올 때 커스텀 스킴 대신 `https://farm.saessak.example/app/callback` 같은 진짜 웹 주소를 앱이 받게 하는 앱 링크를 쓰는 것이다. 운영 체제는 그 도메인에 올려 둔 파일을 읽어 도메인의 주인이 인정한 앱에만 주소를 넘기므로, 손전등 앱은 끼어들지 못한다. 브라우저를 아예 건너뛰고 앱 안의 웹 화면인 웹뷰에서 로그인을 받으면 코드가 샐 일도 없을 것 같지만, 그러면 앱이 민지의 비밀번호와 쿠키를 볼 수 있어서 1장으로 되돌아간다. 그래서 휴대폰 앱의 규격인 [RFC 8252](https://www.rfc-editor.org/rfc/rfc8252.html)는 웹뷰를 금지해 로그인 화면을 브라우저로 열게 했고, 돌아올 때는 앱 링크를 먼저 쓰라고 권한다. 자세한 것은 [18장](/study/oauth/18-mobile-app)에서 다룬다.

앱 링크를 쓰더라도 PKCE는 필요하다. 커스텀 스킴으로만 돌아올 수 있는 앱이 있고, 앱 링크도 운영 체제가 주소를 제대로 넘겨준다는 데 기댄다. RFC 8252는 어느 길로 돌아오든 [PKCE를 반드시 쓰라고](https://www.rfc-editor.org/rfc/rfc8252.html#section-6) 정했다. 코드가 새는 길을 모두 막았다고 장담할 수 없으니, 새더라도 쓸 수 없게 만들어 두는 것이다.

## 2. 자물쇠를 먼저 맡긴다

인가 서버가 속은 까닭을 다시 보자. 코드를 들고 온 쪽이 아까 로그인을 시작한 그 앱인지 물어볼 방법이 없었다. 시크릿으로 물을 수도 없다. 모든 휴대폰에 똑같이 들어 있는 값은 비밀이 아니기 때문이다.

그런데 이 휴대폰에서 방금 만든 값이라면 이야기가 다르다. 앱은 로그인을 시작할 때마다 아무도 짐작할 수 없는 값을 새로 만들 수 있고, 그 값은 그 앱만 안다. 로그인을 시작하면서 이 값의 흔적을 인가 서버에 남겨 두고, 코드를 찾으러 갈 때 값을 보이면 된다. 둘이 맞으면 시작한 앱과 찾으러 온 앱이 같다.

자물쇠와 열쇠로 옮겨 보면 이렇다. 앱은 로그인을 시작할 때 자물쇠와 열쇠를 한 벌 새로 만들어, 자물쇠는 인가 서버에 맡기고 열쇠는 자기가 쥔다. 인가 서버는 토큰을 상자에 넣어 그 자물쇠로 잠그고, 코드로는 상자의 번호만 알려 준다. 번호를 엿들은 손전등 앱은 상자를 찾아낼 수는 있어도 열지 못한다. 열쇠에 해당하는 값이 `code_verifier`, 자물쇠에 해당하는 값이 `code_challenge`다. 앞으로는 줄여서 verifier와 challenge라고 부른다.

challenge는 인가 요청의 주소에 실려 가므로 남이 볼 수 있다. 그러니 자물쇠를 보고 열쇠를 깎아 낼 수 없어야 한다. 여기에 1장에서 비밀번호를 저장할 때 본 해시를 쓴다. verifier를 해시한 값이 challenge다. 같은 verifier에서는 언제나 같은 challenge가 나오지만, challenge를 보고 verifier를 되돌려 낼 수는 없다.

이제 순서가 정해진다. 앱은 verifier를 만들고, 그것을 해시한 challenge를 인가 요청에 실어 보낸다. 인가 서버는 코드를 내줄 때 그 코드에 challenge를 함께 적어 둔다. 앱이 토큰을 요청하면서 verifier를 내면, 인가 서버는 그것을 같은 방법으로 해시해 보고 적어 둔 challenge와 같을 때만 토큰을 준다.

손전등 앱은 코드를 가졌지만 verifier는 본 적이 없다. verifier가 새싹농장 앱을 떠나는 것은 토큰을 요청할 때 한 번뿐이고, 그 요청은 백채널로 간다. 브라우저의 주소에 실리지 않으니 운영 체제가 다른 앱에 넘겨줄 일도 없다.

이 방법의 이름이 **PKCE**(Proof Key for Code Exchange)다. "픽시"라고 읽는다. 2015년에 나올 때는 휴대폰 앱을 위한 것이었는데, 지금은 시크릿이 있는 서버에도 쓴다. 그 까닭은 5절에서 드러난다.

## 3. verifier와 challenge 만들기

직접 만들어 보면 싱거울 만큼 짧다. 열쇠인 verifier부터 만든다. 규격이 정한 조건은 길이가 43자에서 128자 사이이고, 영문자와 숫자, `-`, `.`, `_`, `~`만 쓴다는 것이다. 보통은 32바이트 난수를 뽑아 base64url로 적는다. base64url은 1장에서 본 Base64의 한 갈래로, 주소에 실으면 말썽이 되는 `+`와 `/`를 `-`와 `_`로 바꾸고 끝에 붙는 `=`를 뗀 것이다. 32바이트를 이렇게 적으면 43자가 나온다.

challenge는 verifier를 SHA-256으로 해시하고, 나온 값을 다시 base64url로 적은 것이다. 규격은 이 방법에 `S256`이라는 이름을 붙였다. SHA-256은 무엇을 넣어도 32바이트를 내는 해시 함수라서 challenge도 늘 43자다.

::: tabs

@tab JavaScript
```js
const base64url = (bytes) => bytes.toBase64({ alphabet: 'base64url', omitPadding: true })

function newVerifier() {
  return base64url(crypto.getRandomValues(new Uint8Array(32)))
}

async function challengeOf(verifier) {
  const hash = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(verifier))
  return base64url(new Uint8Array(hash))
}

console.log(await challengeOf('dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk'))
// E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM
```

@tab Kotlin
```kotlin
import java.security.MessageDigest
import java.security.SecureRandom
import java.util.Base64

private val base64url = Base64.getUrlEncoder().withoutPadding()

fun newVerifier(): String {
    val random = ByteArray(32)
    SecureRandom().nextBytes(random)
    return base64url.encodeToString(random)
}

fun challengeOf(verifier: String): String {
    val hash = MessageDigest.getInstance("SHA-256").digest(verifier.toByteArray(Charsets.US_ASCII))
    return base64url.encodeToString(hash)
}

fun main() {
    println(challengeOf("dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk"))
    // E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM
}
```

@tab 셸
```bash
# verifier 만들기
openssl rand 32 | openssl base64 -A | tr '+/' '-_' | tr -d '='

# challenge 계산하기
printf %s dBjftJeZ4CVP-mB92K27uhbUJU1p1r_wW1gFWFOEjXk \
  | openssl dgst -sha256 -binary | openssl base64 -A | tr '+/' '-_' | tr -d '='
# E9Melhoa2OwvFrEMTJguCHaoeK1t8URWbuGJSstw-cM
```

:::

세 코드에 넣은 verifier는 [규격의 부록](https://www.rfc-editor.org/rfc/rfc7636.html#appendix-B)에 실린 예시 값이다. 돌려 보니 셋 다 부록에 적힌 challenge와 같은 값이 나왔다(Node.js 26.13, Chrome 159, Kotlin 2.4, OpenSSL 4.1). PKCE를 직접 구현했다면 이 값으로 먼저 검산한다.

검산이 맞지 않을 때 의심할 곳은 몇 군데로 좁혀진다. 셸에서 `printf` 대신 `echo`를 쓰면 끝에 붙은 줄바꿈까지 해시에 들어가 `AzV44Od8…`로 시작하는 엉뚱한 값이 나온다. 해시를 16진수 글자로 바꾼 다음 base64url로 적으면 86자가 되고, `=`를 떼지 않으면 44자가 된다. 뒤의 두 실수는 challenge가 43자인지 세어 보기만 해도 드러난다.

난수도 아무것이나 쓰면 안 된다. `Math.random()`처럼 다음 값을 짐작할 수 있는 난수로 열쇠를 깎으면 남도 같은 열쇠를 깎을 수 있다. 위의 코드처럼 암호에 쓰려고 만든 난수를 쓰고, verifier는 로그인할 때마다 새로 만든다.

브라우저에서 돌릴 때는 두 가지를 더 챙긴다. `toBase64`는 [2025년 9월](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Uint8Array/toBase64)에야 주요 브라우저에 모두 들어왔으므로, 더 오래된 브라우저까지 받쳐야 하면 `btoa`로 바꾼 뒤 글자를 손본다. `crypto.subtle`은 HTTPS와 localhost에서만 쓸 수 있다. 개발 서버를 `http://192.168.0.10:3000`처럼 열면 이 객체가 `undefined`로 나온다.

## 4. 흐름에 끼워 넣기

이제 두 값을 6장의 흐름에 넣어 보자. 달라지는 곳은 앱에 셋, 인가 서버에 둘이다. 앱은 시작할 때 verifier를 만들고(1), 인가 요청에 challenge를 싣고(2, 3), 토큰 요청에 verifier를 싣는다(7). 인가 서버는 코드에 challenge를 적어 두었다가(4), 토큰을 내주기 전에 맞춰 본다(8).

![PKCE를 넣은 로그인의 순서와, 코드를 가로챈 손전등 앱의 토큰 요청이 거절되는 모습](/images/study-oauth/07-pkce-flow-light.png)
![PKCE를 넣은 로그인의 순서와, 코드를 가로챈 손전등 앱의 토큰 요청이 거절되는 모습](/images/study-oauth/07-pkce-flow-dark.png)

1절에서 토큰을 받아 냈던 손전등 앱의 요청이 이번에는 거절된다(10, 11). 코드는 똑같이 가로챘지만 8번의 비교를 통과할 verifier가 없다.

[실습 환경](/study/oauth/appendix-lab)에서 새싹농장 앱(`farm-app`)으로 같은 길을 밟아 보자. 인가 서버는 `localhost:8180`에 있고, 6장처럼 필요한 줄만 남기고 파라미터마다 줄을 나눴다. 먼저 3번의 인가 요청이다.

```http
GET /realms/saessak/protocol/openid-connect/auth
  ?response_type=code
  &client_id=farm-app
  &redirect_uri=saessak%3A%2F%2Fcallback
  &scope=fields.read+worklog.read
  &state=NfUQaHxzSaXrzfjV3LS8Tw
  &code_challenge=i2Io0IT-v_WW-26P_OgHIdhChRhjwIN6r_Xmt_qgyFk
  &code_challenge_method=S256 HTTP/1.1
Host: localhost:8180
```

마지막 두 값이 PKCE의 몫이다. `code_challenge_method`는 challenge를 어떤 방법으로 계산했는지 알려 준다. 로그인이 끝나면 `saessak://callback?code=…`로 돌아오고, 앱은 그 코드에 verifier를 붙여 토큰을 요청한다. 7번이다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code
&client_id=farm-app
&code=a90201ab-303f-44ce-4c76-6214ab28d264.tEqF1MEI…
&redirect_uri=saessak%3A%2F%2Fcallback
&code_verifier=D8ZNATUr0xBetMaifMq830NX60Oj214p-Iq_GnYS21I
```

6장에서 수확일지가 보낸 요청과 견주면 `Authorization` 헤더가 없다. 내밀 시크릿이 없으니 `client_id`로 이름만 댄다. 이 verifier를 3절의 셸 명령에 넣어 보면 인가 요청에 있던 challenge가 그대로 나온다. 인가 서버도 같은 계산을 해 보고 토큰을 내줬다.

```http
HTTP/1.1 200 OK
Cache-Control: no-store
Content-Type: application/json

{
  "access_token": "eyJhbGciOiJSUzI1NiIs…",
  "token_type": "Bearer",
  "expires_in": 300,
  "refresh_token": "eyJhbGciOiJIUzUxMiIs…",
  "scope": "profile worklog.read fields.read email"
}
```

### verifier가 없거나 틀리면

이번에는 손전등 앱의 자리에 서 보자. 코드는 손에 있지만 verifier는 모른다. 같은 요청에서 `code_verifier`만 빼고 보냈다.

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{"error":"invalid_grant","error_description":"PKCE code verifier not specified"}
```

모르면 아무 값이나 넣어 볼 수도 있다. 새로 받은 코드에 규격 부록의 verifier를 붙여 보냈다.

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{"error":"invalid_grant","error_description":"PKCE verification failed: Code mismatch"}
```

둘 다 `invalid_grant`다. 규격은 verifier가 맞지 않으면 [이 오류로 답하라고](https://www.rfc-editor.org/rfc/rfc7636.html#section-4.6) 정했고, Keycloak은 아예 없을 때도 똑같이 답한다. 6장에서 이미 쓴 코드를 냈을 때도 같은 오류였다. 그래서 오류의 이름만으로는 원인을 알 수 없고, `error_description`의 문구를 함께 봐야 한다. 이 문구는 Keycloak이 붙인 것이라 다른 인가 서버에서는 다르게 나온다.

Keycloak은 틀린 verifier가 한 번 온 코드를 그 자리에서 버린다. 방금 실패한 코드에 맞는 verifier를 붙여 곧바로 다시 보냈더니 `Code not valid`가 돌아왔다. 손전등 앱이 verifier를 바꿔 가며 몇 번이고 찔러 볼 수는 없는 것이다. 그런데 앱을 만드는 쪽에서는 이 때문에 헷갈리기도 한다. 실패한 토큰 요청을 자동으로 재시도하면 로그의 마지막 줄에는 `Code not valid`만 남는다. 진짜 원인은 첫 번째 실패의 문구에 있다.

challenge를 아예 보내지 않은 앱은 더 일찍 걸린다. 새싹농장은 휴대폰 앱을 등록할 때 PKCE를 반드시 쓰도록 정해 두었다. 그래서 challenge가 없는 인가 요청은 로그인 화면도 보지 못하고 돌아온다.

```http
HTTP/1.1 302 Found
Location: saessak://callback
  ?error=invalid_request
  &error_description=Missing+parameter%3A+code_challenge_method
```

challenge까지 함께 뺐는데 `code_challenge_method`가 없다고만 하는 것은 Keycloak이 계산 방법부터 찾기 때문이다. challenge는 보내고 이 값만 빠뜨려도 같은 답이 온다.

### verifier를 두는 곳

verifier는 토큰을 요청할 때까지 잃어버리지 않아야 하고, 남에게 보이지 않아야 한다. 휴대폰 앱은 다른 앱이 읽지 못하는 자기 공간에 두고, 서버가 있는 앱은 그 브라우저의 세션에 적어 둔다. 서버 없이 브라우저에서만 도는 앱은 메모리에 둘 수 없다. 로그인하러 인가 서버로 넘어가는 순간 페이지와 함께 메모리가 사라지기 때문이다. 이런 앱은 탭이 닫힐 때까지 남는 sessionStorage를 쓴다. 페이지에 끼어든 스크립트에는 이 자리도 보이는데, 그 걱정은 [17장](/study/oauth/17-token-storage-bff)에서 다룬다.

민지가 탭 두 개에서 로그인을 시작하면 verifier도 둘이 된다. `state`와 짝지어 적어 두면, 돌아온 `state`를 보고 맞는 쪽을 꺼낼 수 있다. 앱 서버가 여러 대라면 어느 서버에서든 볼 수 있는 저장소에 세션을 둔다. 로그인을 시작한 서버와 돌아온 요청을 받은 서버가 다르면 verifier를 찾지 못한다.

## 5. 시크릿이 있는 서버도 쓰는 까닭

수확일지처럼 시크릿이 있는 앱이라면 어떨까? 누가 수확일지의 코드를 가로채 인가 서버에 내밀어도 시크릿을 대지 못하니 401이 돌아온다. PKCE가 휴대폰 앱을 위해 나오기도 해서, 서버가 있는 앱에는 필요 없다고 적은 글이 많다. 그런데 공격자에게는 시크릿을 훔치지 않고도 쓰는 방법이 있다. 시크릿을 가진 수확일지가 대신 내게 하는 것이다.

이 공격을 **코드 주입**(authorization code injection)이라고 한다. 처음부터 따라가 보자. 괄호 안의 번호는 아래 그림의 번호와 같다.

민지가 수확일지에 새싹농장을 연결하던 중에 코드가 샜다(1). 이를테면 브라우저가 돌아오는 순간 수확일지의 서버가 멈춰 있었다면, 코드는 쓰이지 않은 채 앞에 놓인 프록시의 접속 기록에 남는다. 이미 쓴 코드나 수명이 지난 코드는 인가 서버가 받아 주지 않으므로, 이렇게 방금 나와서 아직 쓰이지 않은 코드여야 한다. 코드가 새는 다른 길은 [15장](/study/oauth/15-attacks)에서 본다.

공격자는 이 코드를 들고 인가 서버로 가지 않는다. 자기 수확일지 계정으로 들어가서, 평범한 사용자처럼 "새싹농장 연결"을 누른다(2). 수확일지는 공격자의 세션에 `state`를 적어 두고 인가 서버로 보낸다(3). 공격자가 자기 새싹농장 계정으로 로그인하면(4), 인가 서버는 코드와 `state`를 붙여 공격자의 브라우저를 돌려보낸다(5).

5장에서 프론트채널은 사람 손에 들려 보내는 쪽지와 같다고 했다. 지금 그 쪽지를 쥔 사람은 공격자다. 공격자는 돌아가는 주소에서 `state`는 그대로 두고 코드만 민지의 것으로 바꿔(6) 수확일지를 연다(7). 수확일지는 먼저 `state`를 확인한다. 공격자가 직접 시작한 로그인이니 세션에 적힌 값과 같다. 수확일지는 의심할 것이 없다고 보고, 받은 코드에 자기 시크릿을 붙여 인가 서버에 낸다(8).

인가 서버가 보기에도 이상한 점이 없다. 시크릿이 맞고, 수확일지에 내준 코드가 맞고, redirect URI도 같다. 그래서 민지의 토큰을 내준다(9). 수확일지는 그 토큰을 공격자의 계정에 저장하고, 공격자의 화면에 민지의 작업 기록을 띄운다(10).

![공격자가 자기 로그인에 민지의 코드를 끼워 넣고, 수확일지가 시크릿을 붙여 민지의 토큰을 받는 순서](/images/study-oauth/07-code-injection-light.png)
![공격자가 자기 로그인에 민지의 코드를 끼워 넣고, 수확일지가 시크릿을 붙여 민지의 토큰을 받는 순서](/images/study-oauth/07-code-injection-dark.png)

수확일지도 인가 서버도 규칙을 어기지 않았는데 사고가 났다. 물어야 할 것을 묻지 않았기 때문이다. 시크릿이 답하는 물음은 "이 요청을 보낸 서버가 수확일지인가"다. 8번의 요청은 정말로 수확일지가 보냈으니 답은 "그렇다"이고, 틀린 답도 아니다. 물었어야 하는 것은 "이 코드가 지금 이 브라우저에서 시작한 로그인의 것인가"다. 시크릿은 여기에 답하지 못한다. 수확일지에는 시크릿이 하나뿐이고, 민지의 로그인에도 공격자의 로그인에도 똑같은 값이 붙는다.

verifier는 로그인마다 다르다. 그 로그인을 시작한 브라우저의 세션에 따로 적혀 있다. PKCE를 썼다면 8번에서 수확일지가 꺼내는 것은 공격자의 세션에 적힌 verifier다. 그런데 민지의 코드에는 민지의 로그인에서 보낸 challenge가 적혀 있다. 둘은 맞을 수가 없다.

실습 서버에 8번의 요청을 두 가지로 보내 봤다. PKCE 없이 시작한 로그인의 코드에 수확일지의 시크릿을 붙이자 200이 돌아왔고, 토큰의 주인은 `minji`였다. 같은 일을 PKCE를 쓴 로그인으로 되풀이하면서 공격자의 세션에 있던 verifier를 붙이자 이렇게 끝났다.

```http
HTTP/1.1 400 Bad Request
Content-Type: application/json

{"error":"invalid_grant","error_description":"PKCE verification failed: Code mismatch"}
```

그래서 OAuth의 보안 모범 사례를 모은 [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.1.1)은 시크릿이 있는 앱에도 PKCE를 권하고, 인가 서버는 반드시 지원하라고 정했다. [10장](/study/oauth/10-oauth21)에서 볼 OAuth 2.1 초안은 좁은 예외 하나만 두고 모든 앱이 쓰게 했다. Spring Security도 7.0부터는 시크릿이 있는 앱에까지 [PKCE를 기본으로 붙인다](https://docs.spring.io/spring-security/reference/servlet/oauth2/client/authorization-grants.html).

### PKCE가 증명하지 않는 것

그렇다면 거꾸로, PKCE가 있으니 시크릿은 없어도 될까? 그렇지 않다. PKCE가 보장하는 것은 코드를 요청한 쪽과 찾으러 온 쪽이 같다는 것까지다. 그쪽이 누구인지는 말해 주지 않는다.

4절의 실습이 바로 그 예다. `farm-app`의 토큰을 받아 낸 것은 새싹농장 앱이 아니라 실습용 파이썬 스크립트인 `login.py`였다. 비밀이 아닌 `client_id`를 적고 verifier와 challenge를 스스로 만들었을 뿐인데, 인가 서버는 새싹농장 앱의 이름이 적힌 토큰을 내줬다. 그래서 시크릿을 지킬 수 있는 앱은 PKCE를 쓰더라도 클라이언트 인증을 함께 한다. 시크릿은 어느 앱인지를, PKCE는 어느 로그인인지를 맡는다.

같은 까닭으로 공격자가 처음부터 로그인을 시작하면 PKCE는 막지 못한다. 공격자가 자기 verifier로 인가 요청을 만들고 민지가 그 주소에서 로그인하게 속였다면, 시작한 쪽도 찾으러 온 쪽도 공격자라 두 값이 맞는다. 수확일지처럼 웹 주소로 돌아오는 앱이라면 6장에서 본 redirect URI의 비교가 막아 준다. 코드는 등록된 수확일지의 주소로만 가고, 공격자는 그 주소로 온 것을 받을 수 없다. PKCE를 켰다고 그 비교를 느슨하게 해도 되는 것은 아니다.

커스텀 스킴으로 돌아오는 휴대폰 앱에서는 이 비교도 소용이 없다. 1절의 손전등 앱이 `client_id`에 `farm-app`을 적어 로그인을 직접 시작했다고 하자. 돌아올 주소로 적은 `saessak://callback`은 등록한 것과 글자까지 같으니 비교는 통과하고, 코드는 같은 스킴을 등록해 둔 손전등 앱으로 간다. 그래서 휴대폰 앱은 되도록 앱 링크로만 돌아오게 한다. 누가 시작한 로그인이든 코드는 도메인의 주인이 인정한 앱에만 가기 때문이다. 커스텀 스킴을 버릴 수 없을 때의 대책까지 [18장](/study/oauth/18-mobile-app)에서 다룬다.

## 6. state와 무엇이 다른가

`state`도 로그인을 시작한 브라우저와 돌아온 브라우저가 같은지 보는 값이었다. PKCE와 하는 일이 비슷해 보이지만 확인하는 쪽이 다르다. `state`는 앱이 자기에게 돌아온 주소를 보고 확인하고, PKCE는 인가 서버가 자기에게 돌아온 코드를 보고 확인한다. 자리가 다르니 막는 것도 달라진다.

| 견줄 점 | `state` | PKCE |
|---|---|---|
| 만드는 쪽 | 앱 | 앱 |
| 확인하는 쪽 | 앱 | 인가 서버 |
| 확인하는 때 | 브라우저가 돌아왔을 때 | 토큰 요청을 받았을 때 |
| 공격자의 코드를 민지에게 밀어 넣기(로그인 CSRF) | 막는다 | 막는다 |
| 민지의 코드를 공격자가 끼워 넣기(코드 주입) | 못 막는다 | 막는다 |
| 가로챈 코드로 바로 토큰 받기 | 못 막는다 | 막는다 |

넷째 줄은 6장에서 `state`가 막던 공격이다. 2장의 CSRF처럼 민지의 브라우저가 민지도 모르게 요청을 보내게 만든다. 다만 밭을 지우는 요청이 아니라 공격자의 코드가 담긴 요청이라서 로그인 CSRF라고 따로 부른다. 민지의 세션에는 그 코드에 맞는 `state`도 verifier도 없으니 어느 쪽으로도 막힌다.

다섯째 줄은 방향이 반대다. 공격자의 코드가 민지에게 가는 것이 아니라, 민지의 코드가 공격자의 브라우저로 간다. 공격자가 직접 시작한 로그인이라 `state`는 맞아떨어지고, verifier만 어긋난다.

표만 보면 `state`는 없어도 될 것 같다. 실제로 RFC 9700은 인가 서버가 PKCE를 지원하는 것을 확인했다면 [CSRF를 막는 일도 PKCE에 맡겨도 된다](https://www.rfc-editor.org/rfc/rfc9700.html#section-2.1)고 한다. 확인하라는 조건이 붙은 데는 까닭이 있다. 인가 서버는 [모르는 파라미터를 무시하게](https://www.rfc-editor.org/rfc/rfc6749.html#section-3.1) 되어 있다. PKCE를 모르는 서버에 challenge를 보내면 아무 오류 없이 로그인이 되고 토큰도 나온다. 앱은 보호받는다고 믿지만 verifier를 확인한 곳은 없다. 지원하는지는 5장에서 본 설정 문서의 `code_challenge_methods_supported`에 나온다.

`state`는 앱이 스스로 확인하므로 서버가 무엇을 지원하든 통하고, 토큰을 요청하기 전에 거른다. 그래서 둘 다 쓰는 편이 안전하다. OpenID Connect로 로그인을 만들 때는 비슷한 값이 하나 더 나오는데, 셋을 나란히 견주는 일은 [13장](/study/oauth/13-id-token)에서 한다.

### PKCE를 켰는데도 헐거울 때

PKCE를 붙였는데 까닭 없이 실패하거나, 켜 둔 줄 알았는데 막아 주지 않는 경우가 셋 있다.

첫째는 인가 요청에서 `code_challenge_method`를 빠뜨렸을 때다. PKCE를 필수로 정한 새싹농장 앱은 4절에서 본 대로 로그인 화면이 뜨기 전에 거절되니 바로 알 수 있다. 필수가 아닌 앱에서는 늦게 드러난다. 규격이 이 값이 없으면 [`plain`으로 본다고](https://www.rfc-editor.org/rfc/rfc7636.html#section-4.3) 정했기 때문이다. `plain`은 해시하지 않고 두 값을 그대로 비교하는 방법이다. 앱은 해시한 challenge를 보냈으니 verifier와 같을 리가 없다. 실습의 수확일지로 해 보니 로그인까지는 멀쩡히 되고, 마지막 토큰 요청에서야 `PKCE verification failed: Code mismatch`가 나왔다. 계산이 맞는데도 이 오류가 나면 인가 요청의 주소부터 본다.

둘째는 처음부터 `plain`으로 맞춰 쓴 경우다. 실패하지는 않지만 보호가 약해진다. 손전등 앱처럼 돌아오는 코드만 본 쪽은 막아도, 인가 요청의 주소까지 본 쪽은 막지 못한다. 열쇠가 그 주소에 그대로 적혀 있기 때문이다. OAuth 2.1 초안은 `plain`을 [아예 없앴다](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18#section-7.5.2). 그래도 실습 서버의 설정 문서에는 `plain`과 `S256`이 함께 적혀 있으니, 앱에서 `S256`만 쓰고 인가 서버에서도 `S256`만 받게 정한다.

셋째는 인가 서버가 PKCE를 "보내면 확인하고, 안 보내면 넘어가는" 식으로 다룰 때다. 그러면 표의 넷째 줄, 공격자의 코드를 민지에게 밀어 넣는 공격이 되살아난다. 공격자는 자기 브라우저에서 로그인을 시작하면서 주소의 challenge를 지워, 자물쇠가 채워지지 않은 코드를 받는다. 마침 연결을 시작한 민지의 브라우저에 이 코드를 밀어 넣으면, 수확일지는 민지의 세션에 있던 verifier를 붙여 낸다. 이때 서버가 "challenge가 없는 코드이니 볼 것도 없다"며 토큰을 내주면 공격은 성공한다. `state`를 확인하는 앱이라면 토큰을 요청하기도 전에 걸렸을 공격이라, 둘을 함께 쓰는 보람이 여기서도 드러난다.

이 틈은 인가 서버가 막아야 한다. RFC 9700은 challenge 없이 내준 코드에 verifier가 딸려 오면 [거절하라고](https://www.rfc-editor.org/rfc/rfc9700.html#section-4.8.2) 정했고, 실습 서버도 `PKCE code verifier specified but challenge not present in authorization`이라며 거절했다. 더 확실한 방법은 앱마다 PKCE를 필수로 정해, 자물쇠 없는 코드가 처음부터 나오지 않게 하는 것이다. Keycloak이라면 [앱 설정](/study/keycloak/05-clients)의 `Require PKCE`를 켜고 `PKCE Method`를 `S256`으로 둔다. 기본값은 꺼짐이라, 실습의 수확일지처럼 켜지 않은 앱은 PKCE 없이도 토큰을 받는다.

이 값들을 손으로 만들 일은 거의 없다. 만들고 적어 두고 비교하는 일은 라이브러리에 맡긴다. 개발자가 할 일은 맡긴 일이 정말 되고 있는지 보는 것이다. 브라우저의 개발자 도구에서 인가 요청의 주소를 열어 `code_challenge_method=S256`과 `state`가 있는지 확인하면 된다.

::: tip 핵심 정리
- 휴대폰의 커스텀 URL 스킴에는 주인이 없어서 인가 코드가 다른 앱으로 갈 수 있다. 공개 클라이언트의 코드는 주운 쪽이 그대로 토큰으로 바꾼다.
- PKCE는 로그인마다 새로 만든 verifier를 앱이 쥐고, 그것을 해시한 challenge를 인가 서버에 맡기는 방법이다. 코드만 가진 쪽은 토큰을 받지 못한다.
- 시크릿은 어느 앱인지를, PKCE는 어느 로그인인지를 확인한다. 코드 주입은 시크릿으로 막지 못하므로 서버가 있는 앱도 PKCE를 쓴다.
- PKCE는 앱의 신원을 증명하지 않는다. 시크릿이 있는 앱은 클라이언트 인증을 함께 하고, redirect URI는 여전히 글자까지 비교한다. 커스텀 스킴에서는 그 비교로도 모자라 휴대폰 앱은 앱 링크를 먼저 쓴다.
- `S256`만 쓰고 인가 서버에서 PKCE를 필수로 정한다. `state`는 서버와 상관없이 앱이 스스로 확인하는 값이라 함께 쓴다.
:::

## 다음 챕터

[8장](/study/oauth/08-client-credentials-device-flow)에서는 로그인할 사람이 없는 새벽 배치와, 키보드가 없는 트랙터 단말기가 토큰을 받는 방법을 본다.
