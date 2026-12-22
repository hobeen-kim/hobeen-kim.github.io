---
title: "카카오와 네이버 로그인"
description: "구글 로그인은 설정 네 줄로 붙는데 카카오와 네이버는 왜 손이 더 가는지, 표준과 다른 곳을 하나씩 만나며 세 로그인을 한 회원 표에 잇는다."
date: 2026-12-22
tags: [OAuth, OIDC, 카카오, 네이버, Spring]
prev: /study/oauth/20-spring-resource-server
next: /study/oauth/22-keycloak
---

# 카카오와 네이버 로그인

## 면접 질문

::: details Q1. (기본) Spring에 구글 로그인은 아이디와 시크릿만 적으면 붙는데, 카카오와 네이버는 왜 더 적어야 하는가?
Spring Security가 주소와 인증 방법을 미리 아는 곳은 구글, 깃허브, 페이스북, X, Okta 다섯이고 카카오와 네이버는 거기에 없다. 둘 다 OIDC 설정 문서를 내므로 `issuer-uri` 한 줄을 더하면 나머지는 Spring이 읽어 온다. 그다음에 남는 차이는 콘솔에서 OIDC를 켜는 일과, 사용자 정보가 표준과 다른 모양으로 오는 것이다.
:::

::: details Q2. (기본) 카카오나 네이버를 OAuth만으로 붙일 때와 OIDC로 붙일 때 무엇이 달라지는가?
OIDC로 붙이면 서명된 ID 토큰이 함께 온다. 누가 내줬는지, 우리 앱에 내준 것인지, 방금 시작한 그 로그인의 것인지를 우리 서버가 스스로 확인할 수 있다. OAuth만으로 붙이면 공급자가 답한 사용자 정보를 그대로 믿는다. 서버가 코드를 직접 토큰으로 바꿨다면 남의 앱의 토큰이 섞이지는 않지만, 훔친 코드를 끼워 넣는 공격은 공급자가 PKCE를 확인해 주어야 막힌다.
:::

::: details Q3. (기본) 소셜 로그인으로 들어온 사람을 무엇으로 찾는가?
발급자와 그 발급자가 준 번호의 짝으로 찾는다. 이메일은 사용자가 주지 않을 수도 있고, 확인되지 않은 주소일 수도 있고, 나중에 바뀌기도 한다.

카카오와 네이버의 번호는 앱마다 다르게 나온다. 콘솔에서 앱을 새로 만들어 갈아타면 모든 회원이 처음 보는 사람이 된다는 것까지 말하면 좋다.
:::

::: details Q4. (기본) 카카오가 준 이메일을 바로 연락처로 써도 되는가?
이메일이 왔다는 것과 쓸 수 있다는 것은 다르다. 카카오는 지금 유효한 주소인지, 주인을 확인한 주소인지를 따로 알려 준다. OIDC로 붙이면 둘 다 맞을 때만 `email_verified`가 `true`로 온다. 네이버는 확인했는지를 알려 주지 않으므로, 꼭 필요한 주소라면 우리가 확인 메일을 보낸다.
:::

::: details Q5. (응용) 카카오 로그인이 콜백에서 실패하고 로그에 `Not exist client_id [null]`이 찍혔다. `client_id`는 분명히 맞게 적었다. 무엇을 고치는가?
시크릿을 보내는 방법을 고친다. Spring은 따로 적지 않으면 `client_id`와 시크릿을 `Authorization` 헤더에 담는데, 카카오는 본문만 읽는다. 그래서 `client_id`가 없는 요청으로 보고 `[null]`이라고 답한 것이다. `client-authentication-method`를 `client_secret_post`로 적거나, `issuer-uri`로 등록해 설정 문서에서 읽게 한다.
:::

::: details Q6. (응용) 네이버를 OIDC로 붙였더니 동의까지 마친 뒤에 500 오류가 난다. 원인은 무엇인가?
OIDC의 사용자 정보에는 맨 바깥에 `sub`가 있어야 하는데, 네이버는 모든 값을 `response` 안에 담고 번호의 이름도 `id`다. Spring은 `sub`를 찾지 못해 예외를 던진다. 사용자 정보를 받은 직후에 `response`를 벗기고 `id`를 `sub`로 옮겨 적는 변환기를 끼우면 된다.
:::

::: details Q7. (응용) 한 앱에 로그인 방법을 셋 붙였다. 콜백에서 더 확인할 것이 있는가?
돌아온 응답이 로그인을 시작할 때 보낸 곳의 것인지 확인한다. 셋 가운데 한 곳이 공격자의 손에 넘어가면, 다른 곳이 내준 코드를 우리 앱이 공격자의 서버에 갖다주게 만들 수 있다. 공급자마다 콜백 주소를 따로 두고 돌아온 주소를 견주며, `iss`를 보내 주는 곳이면 발급자까지 본다. Spring Security 7.2.1은 둘 다 해 주지 않으므로 필터를 직접 더한다.
:::

::: info 학습 목표
- 카카오와 네이버를 Spring에 등록하고, 구글과 설정이 다른 까닭을 설명할 수 있다.
- OAuth만으로 붙일 때와 OIDC로 붙일 때 우리 서버가 확인할 수 있는 것을 비교할 수 있다.
- 공급자마다 다른 응답을 한 모양으로 바꿔 회원과 잇는 코드를 쓸 수 있다.
- 오류 코드와 로그를 보고 콘솔, 설정, 코드 가운데 고칠 곳을 고를 수 있다.
:::

::: tip 시작하기 전에
[11장](/study/oauth/11-why-oidc)에서 토큰이 들어온 길에 따라 위험이 갈리는 까닭을, [19장](/study/oauth/19-spring-login)에서 로그인 설정과 회원 표를 먼저 읽는다.
:::

새싹농장에 가입하려던 사람이 비밀번호를 정하는 화면에서 자꾸 돌아선다. 외울 비밀번호를 하나 더 만들기가 번거로운 것이다. 그래서 로그인 화면에 "카카오로 시작하기"와 "네이버로 시작하기"를 달기로 했다.

연습 삼아 구글부터 붙여 보았다. [19장](/study/oauth/19-spring-login)에서 만든 새싹농장 웹의 설정에 네 줄을 더하자, 곧바로 구글의 로그인 화면으로 넘어간다.

```yaml
spring.security.oauth2.client.registration:
  google:
    client-id: ${GOOGLE_CLIENT_ID}
    client-secret: ${GOOGLE_CLIENT_SECRET}
```

카카오도 똑같이 하면 될 것 같아 `google`을 `kakao`로 바꾸고 카카오에서 받은 값을 넣었다. 이번에는 앱이 아예 뜨지 않는다.

```text
Provider ID must be specified for client registration 'kakao'
```

카카오도 네이버도 OAuth 2.0을 따른다. 같은 표준인데 왜 하나는 네 줄로 끝나고 하나는 뜨지도 않을까? 표준과 다른 곳을 하나씩 만나며 세 로그인을 모두 붙여 보자.

카카오처럼 로그인을 대신 맡아 주는 회사를 이 장에서는 공급자(provider)라고 부른다. Spring의 설정에 나오는 이름이다. 새싹농장에는 인가 서버가 있으니 공급자를 거기에 붙이는 길도 있는데, 그 구조는 [24장](/study/oauth/24-saml-federation)에서, 설정은 Keycloak 스터디의 [18장](/study/keycloak/18-identity-brokering)에서 다룬다. 여기서는 앱에 직접 붙인다. 앱 하나로 시작하는 서비스에는 이쪽이 간단하고, 표준과 다른 곳은 어디에 붙이든 똑같이 만나기 때문이다. 대신 이렇게 들어온 사람에게는 새싹농장 API에 낼 토큰이 없다([19장](/study/oauth/19-spring-login) 5절). 그 API까지 써야 하는 서비스라면 인가 서버에 붙이는 쪽을 고른다.

::: info 어디까지 확인했나
주소와 메뉴 이름과 오류 코드는 2026년 12월 22일에 두 회사의 공식 문서와 설정 문서에서 확인했다. 앱을 진짜로 등록해 로그인해 보지는 못했다. 그 대신 공식 문서에 실린 모양대로 답하는 가짜 공급자를 만들어, 이 장의 코드로 로그인과 실패를 모두 돌려 보았다(Spring Boot 4.2.1, Spring Security 7.2.1). 진짜 서버가 준 응답을 실을 때는 그렇다고 적는다.
:::

## 1. 네 줄로 끝나지 않는 까닭

앞의 오류는 `kakao`라는 이름만 듣고는 누구인지 모르겠다는 말이다. Spring Security에는 구글, 깃허브, 페이스북, X, Okta의 주소와 인증 방법이 [미리 들어 있다](https://docs.spring.io/spring-security/reference/servlet/oauth2/login/core.html#oauth2login-common-oauth2-provider). 등록 이름이 `google`이면 로그인 주소도, 토큰 주소도, 요청할 스코프도 거기서 채운다. 카카오와 네이버는 이 다섯에 들지 못했으니 우리가 알려 줘야 한다.

알려 주는 방법은 [14장](/study/oauth/14-discovery-jwks-userinfo)에서 배웠다. 두 회사 모두 OIDC의 설정 문서를 내므로, 발급자 주소만 적으면 나머지는 Spring이 읽어 온다.

```yaml
spring:
  security:
    oauth2:
      client:
        registration:
          kakao:
            client-id: ${KAKAO_REST_API_KEY}
            client-secret: ${KAKAO_CLIENT_SECRET}
            scope: openid, profile_nickname, account_email
          naver:
            client-id: ${NAVER_CLIENT_ID}
            client-secret: ${NAVER_CLIENT_SECRET}
            scope: openid
        provider:
          kakao:
            issuer-uri: https://kauth.kakao.com
          naver:
            issuer-uri: https://nid.naver.com
```

이제 앱이 뜨고, `/oauth2/authorization/kakao`로 가는 단추를 누르면 카카오의 로그인 화면으로 넘어간다. 네이버도 끝의 이름만 다르다. 설정만 보면 구글보다 서너 줄 많을 뿐이다. 그런데 로그인을 끝까지 가져가려면 몇 번 더 걸린다. 걸리는 자리를 세 회사의 문서에서 찾아 나란히 놓으면 이렇다.

| 무엇이 다른가 | 구글 | 카카오 | 네이버 |
|---|---|---|---|
| OIDC를 쓰려면 | 할 일이 없다 | 앱 설정에서 켠다 | 새 주소를 쓴다 |
| 시크릿을 담는 곳 | 헤더나 본문 | 본문 | 본문 |
| 이름이 오는 자리 | `name` | `nickname` | `response` 안 |
| 이메일 확인 여부 | 알려 준다 | 알려 준다 | 알려 주지 않는다 |
| 같은 사람의 `sub` | 어느 앱에나 같다 | 앱마다 다르다 | 앱마다 다르다 |

대부분은 표준이 여러 방법을 열어 둔 자리에서 회사마다 다른 것을 고른 결과다. 표준에서 벗어난 곳은 둘이다. OAuth 2.0의 인가 서버는 시크릿을 헤더로도 [받을 수 있어야 하는데](https://www.rfc-editor.org/rfc/rfc6749.html#section-2.3.1) 카카오와 네이버의 문서에는 본문에 담는 방법만 있고, 카카오는 정말로 헤더를 읽지 않는다. OIDC의 사용자 정보에는 [맨 바깥에 `sub`가 있어야 하는데](https://openid.net/specs/openid-connect-core-1_0.html#UserInfoResponse) 네이버의 응답에는 없다. 뒤에서 만날 오류 둘이 여기서 나온다.

### OIDC로 붙이는 편이 나은 까닭

검색해서 나오는 예제에는 카카오와 네이버를 OIDC 없이 붙인 것이 많다. `scope`에서 `openid`를 빼고, 액세스 토큰으로 사용자 정보를 불러 거기 적힌 번호로 로그인시키는 방식이다. 이 방식은 위험할까?

[11장](/study/oauth/11-why-oidc)의 두 문장을 다시 꺼내 보자. 바깥에서 받은 액세스 토큰을 로그인의 증거로 쓰면 안 된다. 우리 서버가 코드를 직접 바꿔 받은 토큰에는 남의 것이 섞이지 않는다. Spring의 로그인은 뒤쪽이라서 다른 앱이 받은 토큰에 뚫리지 않는다. 이미 이렇게 붙여 쓰고 있다면 급히 뜯어고칠 일은 아니다.

그래도 새로 붙인다면 OIDC를 고른다. 토큰은 제대로 받았어도 바꾼 코드가 남의 것일 수 있기 때문이다. [15장](/study/oauth/15-attacks) 3절의 공격자처럼 민지의 코드를 훔쳐 자기 브라우저에 끼워 넣는다고 하자. PKCE가 이것을 막으려면 공급자가 `code_verifier`를 견줘 주어야 한다. 카카오의 설정 문서에는 PKCE를 받는다고 적혀 있지만 로그인 문서의 파라미터 표에는 그 이름이 없어서, 정말 견주는지 확인하지 못했다(확인 필요). OIDC를 쓰지 않는 네이버 로그인의 문서에는 PKCE 이야기가 아예 없다.

그래서 가짜 공급자가 PKCE를 확인하지 않게 해 두고, 두 방식으로 붙인 앱에 같은 공격을 해 보았다. OAuth만으로 붙인 쪽에서는 공격자의 브라우저가 민지로 로그인됐다. OIDC로 붙인 쪽은 `invalid_nonce`로 멈췄다. 민지의 코드로 받은 ID 토큰에는 민지의 로그인에 묶인 `nonce`가 들어 있고, Spring이 그것을 공격자의 세션에 적힌 값과 견줬기 때문이다. [13장](/study/oauth/13-id-token)에서 배운 이 확인은 우리 서버가 한다. 공급자가 무엇을 빠뜨렸든 마지막 문은 우리 손에 있다.

![OAuth만으로 붙인 앱은 공급자의 답을 믿고, OIDC로 붙인 앱은 네 가지를 스스로 확인하는 모습](/images/study-oauth/21-who-checks-light.png)
![OAuth만으로 붙인 앱은 공급자의 답을 믿고, OIDC로 붙인 앱은 네 가지를 스스로 확인하는 모습](/images/study-oauth/21-who-checks-dark.png)

왼쪽에서 우리가 할 수 있는 일은 카카오의 답을 믿는 것뿐이다. 오른쪽에서는 서명이 있는 ID 토큰이 오므로 네 가지를 우리가 직접 본다. 사람을 찾는 값도 정해져 있다. 어느 회사로 들어왔든 누구인지는 ID 토큰의 `iss`와 `sub`에 적혀 있다.

## 2. 카카오 붙이기

### 콘솔에서 정할 것

설정 파일을 채우려면 먼저 [카카오디벨로퍼스](https://developers.kakao.com)에 앱을 등록해야 한다. 등록한 앱을 관리하는 화면을 흔히 콘솔이라고 부른다. 거기서 정할 것은 다섯이고, 하나를 빠뜨릴 때마다 다른 오류가 난다.

1. `[카카오 로그인] > [사용 설정]`의 상태를 `ON`으로 바꾼다.
2. 그 아래 `[OpenID Connect]`도 `ON`으로 바꾼다. 꺼져 있으면 ID 토큰이 오지 않는다.
3. `[앱] > [플랫폼 키] > [REST API 키]`에 돌아올 주소(redirect URI)를 적는다. 개발할 때는 `http://localhost:8090/login/oauth2/code/kakao`다.
4. 같은 화면의 `[클라이언트 시크릿]`을 복사한다.
5. `[카카오 로그인] > [동의항목]`에서 닉네임과 이메일을 켠다.

REST API 키가 `client-id`이고 클라이언트 시크릿이 `client-secret`이다. 시크릿을 골라서 쓰던 때의 글이 아직 많은데, 지금은 [켜진 채로 나오고](https://developers.kakao.com/docs/ko/kakaologin/prerequisite#client-secret) 켜져 있으면 빼놓고는 토큰을 받지 못한다.

이메일은 비즈 앱으로 바꿔야 켤 수 있다. 사업자가 아니어도 본인인증을 하면 [개인 개발자 비즈 앱](https://developers.kakao.com/docs/ko/app-setting/app#biz-app-for-individual)으로 바꿀 수 있다. 바꾸기 전이라면 `scope`에서 `account_email`을 빼고 시작한다. 콘솔에서 켜지 않은 항목을 적으면 카카오는 로그인을 받는 대신 오류를 낸다.

### 카카오가 돌려주는 것

로그인이 끝나면 Spring은 ID 토큰과 사용자 정보를 합쳐 `OidcUser` 하나로 만들어 준다. 그 안에서 우리가 쓸 값만 추리면 이렇다. 공식 문서의 예를 본떠 이름과 번호만 이야기에 맞춘 것이다.

```json
{
  "iss": "https://kauth.kakao.com",
  "sub": "123456789",
  "nickname": "민지",
  "email": "minji@kakao.example",
  "email_verified": true
}
```

`sub`는 카카오가 회원번호라고 부르는 값이다. 이름은 `name`이 아니라 `nickname`에 온다. 실명인 `name`은 따로 신청해 심사를 받아야 주는 값이라, 이름을 `name`에서만 찾는 코드는 카카오로 온 사람을 모두 이름 없는 회원으로 만든다.

이메일은 더 조심해서 다룬다. 가짜 공급자의 답을 바꿔 가며 세 경우를 돌려 보았다.

| 민지의 상태 | `email` | `email_verified` |
|---|---|---|
| 동의했고 확인도 마친 주소 | `minji@kakao.example` | `true` |
| 이메일에 동의하지 않음 | 없다 | 없다 |
| 다른 카카오계정이 쓰게 된 주소 | `mi***@kakao.example` | `false` |

세 경우 모두 로그인은 된다. 둘째 줄처럼 이메일 없이 들어오는 사람이 있으므로 회원 표의 이메일 칸은 비어 있어도 되게 만든다. 셋째 줄은 민지가 쓰던 주소를 다른 카카오계정이 가져간 경우다. 카카오는 이런 주소를 [가려서 보낸다](https://developers.kakao.com/docs/ko/kakaologin/common#policy-user-info-email). 모르고 연락처로 저장하면 별표가 든 주소로 메일을 보내게 된다. 그래서 이메일이 왔는지와 `email_verified`가 `true`인지를 따로 보고, 둘 다 맞을 때만 연락처로 적어 둔다.

### 401과 `[null]`

OIDC 없이 카카오를 붙이면 토큰을 받는 자리에서 막히기 쉽다. 2025년 2월에 진짜 카카오와 네이버에 붙이며 쓴 이 블로그의 [예전 글](/posts/spring/2025-02-13-security)도 그 이야기다. 네이버는 설정을 더하지 않아도 토큰이 나왔는데 카카오만 401이었고, 요청을 로그로 찍어 보니 본문에 `client_id`가 없었다.

지금도 그런지 진짜 카카오 서버에 물어보았다. `client_id`와 시크릿을 아무 값으로나 정해 `Authorization` 헤더에만 담아 보냈다. 응답은 필요한 줄만 남겼다.

```http
HTTP/1.1 401
Content-Type: application/json

{
  "error": "invalid_client",
  "error_description": "Not exist client_id [null]",
  "error_code": "KOE101"
}
```

`[null]`이 실마리다. 키가 틀렸다면 그 키가 적혀 있어야 하는데, 카카오는 키를 받은 적이 없다고 말한다. 같은 값을 본문에 담아 보내자 이번에는 대괄호 안에 우리가 보낸 키가 나왔다. 카카오는 헤더를 읽지 않고 본문만 본다. 설정 문서에도 앱을 증명하는 방법으로 `client_secret_post` 하나만 적혀 있다.

그런데 Spring은 따로 적지 않으면 [6장](/study/oauth/06-authorization-code-flow)의 토큰 요청처럼 헤더로 앱을 증명한다. 네이버의 문서도 본문에 담으라고만 하지만, 예전 글이 쓰던 옛 주소(3절)에 같은 요청을 보내 보니 헤더에 담은 `client_id`를 알아보았다. 그래서 그때 카카오만 걸렸다. 주소를 하나씩 적는 방식에서는 `client-authentication-method: client_secret_post` 한 줄을 꼭 더한다. `issuer-uri`로 등록하면 Spring이 설정 문서에서 이 방법까지 읽으므로 걸릴 일이 없다. 예전 글에서는 토큰을 받는 클래스를 따로 만들어 `client_id`를 넣었지만, 이제는 그럴 필요가 없다.

표준은 오히려 카카오 쪽으로 움직이고 있다. OAuth 2.1 초안은 본문에 담는 방식을 [기본으로 삼고](/study/oauth/10-oauth21) 헤더를 선택으로 돌렸다.

## 3. 네이버 붙이기

### 주소가 두 벌이다

네이버의 로그인 주소는 두 벌이다. 오래된 쪽은 `https://nid.naver.com/oauth2.0/`으로 시작하고, OIDC를 지원하는 쪽은 `https://nid.naver.com/oauth2/`로 시작한다. 글자 둘이 다를 뿐이라 눈에 잘 띄지 않지만, 네이버는 둘을 [서로 다른 API](https://developers.naver.com/docs/login/devguide/devguide.md)로 나눠 제공한다. 검색한 글의 주소를 그대로 옮기면 옛 쪽으로 가게 된다. `issuer-uri`로 등록하면 설정 문서가 새 주소를 알려 주므로 헷갈릴 일이 없다.

등록은 [네이버 개발자센터](https://developers.naver.com)에서 한다. 사용 API로 `네이버 로그인`을 고르고, 서비스 주소와 `Callback URL`을 적는다. 이름이나 이메일처럼 받고 싶은 정보도 여기서 고른다. 카카오에서는 요청에 적은 스코프로 이메일을 청했지만, 네이버에서는 콘솔에서 고른 것이 동의 화면에 나온다. 그래서 `scope`에는 `openid`만 적는다.

### `sub`가 없다는 오류

설정을 마치고 "네이버로 시작하기"를 누르면 동의 화면까지는 잘 간다. 그런데 새싹농장으로 돌아오는 순간 500 오류가 난다.

```text
java.lang.IllegalArgumentException: Attribute value for 'sub' cannot be null
```

`sub`는 ID 토큰에 들어 있을 텐데 왜 없다고 할까? Spring이 다른 곳을 보고 있기 때문이다. 네이버는 이름과 이메일을 [ID 토큰에 담지 않는다](https://developers.naver.com/docs/login/devguide/devguide.md). 이름을 알려면 액세스 토큰으로 사용자 정보를 한 번 더 불러야 하고, 14장에서 보았듯 그 응답의 `sub`가 ID 토큰의 것과 같은지 견줘야 한다. 그런데 네이버의 응답은 이렇게 생겼다.

```json
{
  "resultcode": "00",
  "message": "success",
  "response": {
    "id": "32742776",
    "name": "김민지",
    "email": "minji@naver.example"
  }
}
```

![네이버의 응답에서는 값이 response 안에 있고, OIDC는 맨 바깥에서 sub와 name과 email을 찾는 모습](/images/study-oauth/21-naver-shape-light.png)
![네이버의 응답에서는 값이 response 안에 있고, OIDC는 맨 바깥에서 sub와 name과 email을 찾는 모습](/images/study-oauth/21-naver-shape-dark.png)

OIDC는 맨 바깥에서 값을 찾는데 네이버의 값은 `response`라는 상자 안에 있다. 번호는 이름까지 달라서 상자를 벗겨도 `sub`는 여전히 없다. 그러니 할 일은 둘이다. 상자를 벗기고, `id`를 `sub` 자리에 옮겨 적는다. Spring에는 사용자 정보를 받은 직후에 끼어들 자리가 마련돼 있다.

```kotlin
/** 네이버의 응답에서 안쪽 상자를 꺼내고, OIDC가 찾는 sub 자리에 id를 옮겨 적는다 */
val unwrapNaver = Converter<OAuth2UserRequest, Converter<Map<String, Any>, Map<String, Any>>> { request ->
    Converter { body ->
        if (request.clientRegistration.registrationId != "naver") body
        else {
            @Suppress("UNCHECKED_CAST")
            val response = body.getValue("response") as Map<String, Any>
            response + ("sub" to response.getValue("id"))
        }
    }
}
```

이 변환기를 19장에서 만든 `FarmOidcUserService`에 끼운다. ID 토큰의 검증이 끝나면 사용자 정보를 부르고 회원을 찾던 클래스다. 사용자 정보를 부르는 일은 `delegate`가 맡고 있으므로 이 줄만 바꾼다.

```kotlin
private val delegate = OidcUserService().apply {
    setOauth2UserService(DefaultOAuth2UserService().apply { setAttributesConverter(unwrapNaver) })
}
```

이것으로 네이버 로그인이 끝까지 간다. 남의 응답을 이렇게 고쳐 써도 괜찮을까? 네이버의 문서는 ID 토큰의 `sub`와 사용자 정보의 `id`를 모두 "동일인 식별 정보"라고 설명하고, [공식 Spring 예제](https://developers.naver.com/docs/login/web/web.md)도 `id`를 `sub`로 옮긴다. 두 값이 정말 같은지는 진짜 계정으로 확인하지 못했다(추론). 설령 다르더라도 조용히 잘못되지는 않는다. Spring이 두 `sub`를 견줘 보고 로그인을 거절한다.

### 사용자 이름이 통째로 나올 때

OIDC 없이 네이버를 붙인 코드에는 `user-name-attribute: response`라는 줄이 흔히 들어 있다. 사용자 이름을 `response`에서 찾으라는 설정이라, 그 안의 `id`를 알아서 찾아 줄 것처럼 보인다. 가짜 공급자로 돌려 보니 Spring이 돌려준 사용자 이름은 이랬다. 문서의 예에 있는 값이고, 가운데는 줄였다.

```text
{email=openapi@naver.com, nickname=OpenAPI, …, id=32742776, name=오픈 API, birthday=10-01}
```

상자 전체가 사용자 이름이 되었다. 이것을 로그에 남기면 이메일과 생일이 함께 퍼지고, DB의 열쇠로 쓰면 민지가 별명을 바꾼 날부터 다른 사람이 된다. 이런 코드를 물려받았다면 `id`만 꺼내 쓰도록 고친다. 고친 모양은 4절의 접은 글에 있다.

## 4. 셋을 하나의 회원 표로

### 응답을 한 모양으로

카카오의 이름은 `nickname`에 있고 네이버의 이름은 `name`에 있다. 이메일은 있기도 하고 없기도 하다. 회원을 찾는 코드가 이 차이를 다 알아야 한다면, 로그인 방법이 늘 때마다 그 코드에 `if`가 하나씩 는다. 그래서 차이는 들어오는 문간에서 없애고, 안쪽 코드는 한 가지 모양만 보게 한다.

```kotlin
/** 어디로 들어왔든, 회원을 찾고 만드는 데 필요한 것만 담는다 */
data class LoginProfile(
    val issuer: String,          // 누가 알려 준 사람인가
    val subject: String,         // 그 안에서 몇 번인가
    val name: String,
    val email: String?,          // 없을 수 있다
    val emailVerified: Boolean,  // 공급자가 확인했다고 말했을 때만 true
) {
    /** 확인된 주소만 연락처로 쓴다 */
    val contactEmail: String? get() = email.takeIf { emailVerified }
}

fun OidcUser.toProfile() = LoginProfile(
    issuer = issuer.toString(),
    subject = checkNotNull(subject),
    name = fullName ?: nickName ?: preferredUsername ?: "이름 없음",
    email = email,
    emailVerified = emailVerified == true,   // 네이버는 알려 주지 않아서 null이다
)
```

19장의 `FarmOidcUserService`는 이제 공급자가 준 값을 직접 읽지 않는다. 사용자 정보를 받으면 먼저 이 모양으로 바꾸고, 회원을 찾는 일에는 바꾼 것만 쓴다.

```kotlin
val profile = user.toProfile()
val member = members.findOrCreate(profile.issuer, profile.subject, profile.name, profile.contactEmail)
```

이렇게 하면 네이버로 온 사람의 이메일 칸은 늘 빈다. 확인한 주소라는 말을 네이버가 해 주지 않기 때문이다. 꼭 있어야 하는 주소라면 로그인한 뒤에 우리가 묻고 확인 메일을 보낸다.

이제 민지가 세 가지 방법으로 한 번씩 로그인하게 해 보았다.

![새싹농장, 카카오, 네이버의 응답이 LoginProfile 하나로 바뀌어 회원 표에 세 줄로 들어가는 모습](/images/study-oauth/21-one-profile-light.png)
![새싹농장, 카카오, 네이버의 응답이 LoginProfile 하나로 바뀌어 회원 표에 세 줄로 들어가는 모습](/images/study-oauth/21-one-profile-dark.png)

모양은 하나가 되었는데 민지는 셋이 되었다. 발급자와 번호의 짝이 서로 다르니 표로서는 당연한 일이다. 민지에게는 그렇지 않다. 어제 카카오로 들어와 적은 작업 기록이, 오늘 네이버로 들어오니 보이지 않는다.

### 합쳐 주고 싶어질 때

이름도 이메일도 비슷하니 알아서 합쳐 주고 싶어진다. 이메일만 보고 합치면 계정을 빼앗길 수 있다는 것과 안전하게 잇는 순서는 [19장](/study/oauth/19-spring-login) 4절에 있다. 두 회사의 사정을 더하면 까닭이 또렷해진다.

카카오의 이메일은 2절의 표에서 보았듯 다른 사람의 계정으로 옮겨 갈 수 있다. 카카오 문서도 이메일로 같은 사람인지 판단하지 [말라고 권한다](https://developers.kakao.com/docs/ko/kakaologin/common#policy-user-info-email). 네이버의 이메일은 사용자가 네이버 밖의 주소로 [바꿔 적을 수 있고](https://developers.naver.com/docs/login/profile/profile.md), 정말 그 사람의 주소인지 확인했다는 말이 응답에 없다. 누군가 민지의 주소를 적어 두고 네이버로 들어오면, 이메일로 합치는 코드는 그 사람을 민지로 맞아들인다.

그래서 민지가 이미 로그인한 상태에서 설정 화면의 "카카오 연결하기"를 눌렀을 때만 잇는다. 두 계정에 모두 들어갈 수 있다는 것을 그 자리에서 보였으니 더 물을 것이 없다.

### 번호가 한꺼번에 바뀌는 날

카카오와 네이버의 번호는 앱마다 다르다. [13장](/study/oauth/13-id-token)에서 본, 앱마다 다른 `sub`를 주는 방식이다. 카카오의 `123456789`는 새싹농장이 등록한 앱 안에서만 민지를 가리킨다. 콘솔에 앱을 새로 만들고 키를 갈아 끼우면 모든 사용자의 번호가 함께 바뀐다. 회원 표의 번호는 하나도 맞지 않고, 카카오로 들어오던 사람이 모두 처음 온 사람이 된다. 개발용과 운영용으로 앱을 나눠 등록하는 것은 괜찮지만, 운영에 쓰기 시작한 앱은 지우거나 갈아타지 않는다.

::: details 이미 OIDC 없이 붙여 쓰고 있다면
설정 문서를 읽지 않으므로 주소와 인증 방법을 모두 적는다. `scope`에는 `openid`가 없다.

```yaml
spring:
  security:
    oauth2:
      client:
        registration:
          kakao:
            client-id: ${KAKAO_REST_API_KEY}
            client-secret: ${KAKAO_CLIENT_SECRET}
            client-authentication-method: client_secret_post
            authorization-grant-type: authorization_code
            redirect-uri: "{baseUrl}/login/oauth2/code/{registrationId}"
            scope: profile_nickname, account_email
          naver:
            client-id: ${NAVER_CLIENT_ID}
            client-secret: ${NAVER_CLIENT_SECRET}
            client-authentication-method: client_secret_post
            authorization-grant-type: authorization_code
            redirect-uri: "{baseUrl}/login/oauth2/code/{registrationId}"
        provider:
          kakao:
            authorization-uri: https://kauth.kakao.com/oauth/authorize
            token-uri: https://kauth.kakao.com/oauth/token
            user-info-uri: https://kapi.kakao.com/v2/user/me
            user-name-attribute: id
          naver:
            authorization-uri: https://nid.naver.com/oauth2.0/authorize
            token-uri: https://nid.naver.com/oauth2.0/token
            user-info-uri: https://openapi.naver.com/v1/nid/me
            user-name-attribute: response
```

이 길로 온 사람은 `OidcUser`가 아니라 `OAuth2User`다. 번호가 있는 자리와 이메일을 확인했다는 표시가 회사마다 달라서, 바꾸는 코드도 따로 둔다.

```kotlin
/** 발급자는 OIDC의 값으로 적어 둔다. 그래야 나중에 옮겨도 같은 회원이 된다 */
fun OAuth2User.toProfile(registrationId: String): LoginProfile = when (registrationId) {
    "kakao" -> {
        val account = attributes.child("kakao_account")
        LoginProfile(
            issuer = "https://kauth.kakao.com",
            subject = attributes.getValue("id").toString(),
            name = account.child("profile")["nickname"] as String? ?: "이름 없음",
            email = account["email"] as String?,
            emailVerified = account["is_email_valid"] == true && account["is_email_verified"] == true,
        )
    }
    "naver" -> {
        val response = attributes.child("response")
        LoginProfile(
            issuer = "https://nid.naver.com",
            subject = response.getValue("id").toString(),
            name = response["name"] as String? ?: "이름 없음",
            email = response["email"] as String?,
            emailVerified = false,
        )
    }
    else -> error("모르는 공급자: $registrationId")
}

@Suppress("UNCHECKED_CAST")
private fun Map<String, Any>.child(key: String) = this[key] as? Map<String, Any> ?: emptyMap()

/** scope에 openid가 없는 등록으로 로그인했을 때 불린다 */
@Service
class SocialUserService(private val members: Members) : OAuth2UserService<OAuth2UserRequest, OAuth2User> {
    private val delegate = DefaultOAuth2UserService()

    override fun loadUser(request: OAuth2UserRequest): OAuth2User {
        val user = delegate.loadUser(request)
        val profile = user.toProfile(request.clientRegistration.registrationId)
        val member = members.findOrCreate(profile.issuer, profile.subject, profile.name, profile.contactEmail)
        return DefaultOAuth2User(user.authorities, mapOf("id" to profile.subject, "memberId" to member.id), "id")
    }
}
```

번호를 꺼낼 때 `getValue`를 쓴 것은 일부러다. `attributes["id"].toString()`은 번호가 없을 때 `"null"`이라는 글자를 돌려주고, 그러면 번호 없는 사람이 모두 한 회원이 된다.

이렇게 쌓은 회원 표를 그대로 두고 설정만 OIDC로 바꿔 보았다. 발급자를 미리 OIDC의 값으로 적어 둔 덕에, 카카오로 온 민지도 네이버로 온 민지도 예전과 같은 회원 번호로 들어왔다.
:::

### 보낸 곳에서 돌아왔는가

새싹농장 웹이 로그인을 맡기는 곳은 이제 셋이다. 그러면 [15장](/study/oauth/15-attacks) 4절의 mix-up이 남의 일이 아니다. 셋 가운데 한 곳이 공격자의 손에 넘어가면, 다른 곳이 내준 코드를 우리 앱이 그 서버에 갖다주게 만들 수 있다.

정말 그런지 가짜 카카오로 해 보았다. 민지가 "카카오로 시작하기"를 누르면 가짜 카카오는 로그인 화면을 띄우는 대신 민지를 새싹농장의 인가 서버로 넘긴다. 돌아온 콜백에는 인가 서버가 내준 코드가 실려 있었다. 새싹농장 웹은 그 코드를 아무 의심 없이 가짜 카카오의 토큰 주소로 보냈다. 막으려면 콜백을 받는 자리에 확인을 더해야 한다.

```kotlin
/** 돌아온 응답이, 로그인을 시작할 때 보낸 그 공급자의 것인지 본다 */
class CallbackCheckFilter(private val registrations: ClientRegistrationRepository) : OncePerRequestFilter() {
    private val requests = HttpSessionOAuth2AuthorizationRequestRepository()

    override fun shouldNotFilter(request: HttpServletRequest) = "/oauth2/code/" !in request.requestURI

    override fun doFilterInternal(request: HttpServletRequest, response: HttpServletResponse, chain: FilterChain) {
        val saved = requests.loadAuthorizationRequest(request)
        if (saved == null || isFromSameProvider(saved, request)) return chain.doFilter(request, response)

        logger.warn("${saved.registrationId} 로그인에 다른 곳의 응답이 왔다: ${request.requestURI}")
        requests.removeAuthorizationRequest(request, response)     // 이 로그인은 여기서 끝낸다
        response.sendRedirect("/login-failed?reason=error")
    }

    private fun isFromSameProvider(saved: OAuth2AuthorizationRequest, request: HttpServletRequest): Boolean {
        // 콜백 주소는 공급자마다 다르게 알려 주었다. 돌아온 주소가 그 주소인가
        if (request.requestURI != URI(saved.redirectUri!!).path) return false

        // iss가 있으면 견주고, 보내 준다고 알린 공급자인데 빠져 있으면 거절한다
        val provider = registrations.findByRegistrationId(saved.registrationId)!!.providerDetails
        val iss = request.getParameter("iss")
        val promised = provider.configurationMetadata["authorization_response_iss_parameter_supported"] == true
        return if (iss == null) !promised else iss == provider.issuerUri
    }

    private val OAuth2AuthorizationRequest.registrationId: String get() = getAttribute(REGISTRATION_ID)!!
}
```

먼저 콜백 주소를 본다. Spring은 공급자마다 `/login/oauth2/code/kakao`, `/login/oauth2/code/naver`처럼 다른 주소를 알려 주므로, 세션에 적어 둔 주소와 돌아온 주소가 같아야 한다. 카카오와 네이버의 설정 문서에는 `iss`를 보내 준다는 말이 없어서 두 곳에는 이 확인이 전부다. `iss`를 보내 준다고 알린 곳이라면 발급자까지 견주고, 빠져 있으면 그것도 거절한다.

거절한 로그인은 19장에서 만든 실패 화면으로 보낸다. 이 필터는 보안 설정에서 로그인 필터 바로 앞에 세운다.

```kotlin
http {
    // 19장의 설정은 그대로 둔다
    addFilterBefore<OAuth2LoginAuthenticationFilter>(CallbackCheckFilter(registrations))
}
```

같은 시험을 다시 해 보니 콜백에서 멈췄고, 가짜 카카오는 아무 코드도 받지 못했다. 카카오와 인가 서버로 하는 평소의 로그인은 그대로 됐다. 콜백 주소만으로는 모자란 때도 있었다. 인가 서버에 돌아올 주소를 `http://localhost:8090/*`로 열어 두면, 공격자가 돌아올 곳까지 카카오의 콜백 주소로 맞출 수 있다. 이때는 `iss`가 잡아냈다. 돌아올 주소를 별표 없이 끝까지 적어야 하는 까닭이 하나 더 늘었다.

### 나갈 때와 떠날 때

민지가 새싹농장 웹에서 로그아웃을 누르면 새싹농장의 세션만 끝낸다. 농장 일을 마쳤다고 카카오계정까지 로그아웃되면, 같은 브라우저에서 카카오의 다른 서비스를 쓰던 민지는 어리둥절할 것이다. 공급자도 대개 그 너머를 허락하지 않는다. 네이버는 다른 서비스가 네이버를 로그아웃시키는 일을 [정책으로 막는다](https://developers.naver.com/docs/login/api/api.md). 구글의 설정 문서에도 로그아웃 주소가 없다. 카카오에는 [카카오계정까지 끝내는 주소](https://developers.kakao.com/docs/ko/kakaologin/rest-api#logout-of-service-and-kakaoaccount)가 따로 있지만, 쓸지 말지는 서비스가 정할 일이다. 로그아웃이 미치는 범위는 [23장](/study/oauth/23-sso-logout)에서 이어진다.

민지가 새싹농장을 탈퇴할 때는 공급자에게도 알린다. 우리 회원 표에서 지우는 것만으로는 민지의 카카오계정에 새싹농장이 연결된 채로 남기 때문이다. 카카오는 탈퇴할 때 [연결 해제](https://developers.kakao.com/docs/ko/kakaologin/common#unlink)를 반드시 부르라고 하고, 네이버는 토큰을 [폐기하면](https://developers.naver.com/docs/login/devguide/devguide.md) 연결이 끊긴다.

## 5. 구글, 깃허브, 애플

다른 공급자는 또 다른 자리에서 걸린다. 어디인지 미리 알아 두면 문서를 읽을 때 볼 곳이 보인다.

구글은 로그인만 한다면 처음의 네 줄로 정말 끝난다. 걸리는 것은 그다음이다. 민지의 구글 캘린더에 작업 일정을 넣어 주는 기능을 만든다고 하자. 민지가 자리를 비운 새벽에도 구글을 불러야 하니 리프레시 토큰이 필요하다. 구글은 인가 요청에 `access_type=offline`이 [있어야 내주고](https://developers.google.com/identity/protocols/oauth2/web-server#offline), Spring은 이 값을 알아서 붙이지 않는다.

::: details 구글의 인가 요청에만 값을 더하는 설정
`prompt=consent`는 이미 동의한 사람에게도 다시 물어 토큰을 새로 받으려고 붙였다. 필요할 때만 쓴다.

```kotlin
/** 빈으로 등록하면 oauth2Login이 가져다 쓴다 */
@Bean
fun authorizationRequestResolver(registrations: ClientRegistrationRepository) =
    DefaultOAuth2AuthorizationRequestResolver(registrations).apply {
        setAuthorizationRequestCustomizer { builder ->
            builder.attributes { attributes ->
                if (attributes[REGISTRATION_ID] == "google") {
                    builder.additionalParameters { it["access_type"] = "offline"; it["prompt"] = "consent" }
                }
            }
        }
    }
```
:::

깃허브도 네 줄로 붙지만 OIDC가 아니다. 발급자 주소에 설정 문서가 있어서 헷갈리기 쉬운데, 깃허브는 로그인에 ID 토큰을 [주지 않는다고](https://docs.github.com/en/apps/github-authentication-discovery-endpoints) 못 박는다. 그래서 4절의 접은 글처럼 사용자 정보를 불러 쓴다. 사람은 숫자로 된 `id`로 찾는다. `login`은 사용자가 바꿀 수 있는 이름이고, `email`은 [공개한 주소만](https://docs.github.com/en/rest/users/users) 와서 비어 있을 때가 많다. 깃허브 토큰은 만료되지 않는다는 글도 곧 옛말이 된다. 2027년 1월 5일부터 새로 등록하는 앱은 8시간 뒤에 [만료되는 토큰만](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps) 받는다.

애플은 손이 가장 많이 간다. 아래는 문서로만 확인했고 로그인은 해 보지 못했다. 시크릿이 정해진 글자가 아니라 우리가 서명해 만드는 JWT이고, 길어야 [여섯 달](https://developer.apple.com/documentation/accountorganizationaldatasharing/creating-a-client-secret)이면 새로 만들어야 한다. 이름이나 이메일을 청하면 콜백이 [POST로 온다](https://developer.apple.com/documentation/signinwithapple/incorporating-sign-in-with-apple-into-other-platforms). 19장의 보안 설정에 POST로 콜백을 보내 보니 CSRF 검사에 걸려 403이 나왔다. 검사에서 빼 주더라도 다른 사이트에서 온 POST에는 세션 쿠키가 실리지 않을 때가 많아, 시작한 로그인을 찾는 방법도 따로 마련해야 한다(추론). 돌아올 주소로 `localhost`를 받아 주지 않아 개발할 때도 도메인이 필요하다. 사용자 정보를 부를 주소는 아예 없어서 이메일은 ID 토큰에서 읽는다. 이름은 [처음 로그인할 때 한 번만](https://developer.apple.com/documentation/signinwithapple/authenticating-users-with-sign-in-with-apple) 주므로, 그때 저장하지 못하면 민지가 애플 설정에서 연결을 끊고 다시 들어와야 한다.

## 6. 막혔을 때 찾아보는 곳

로그인이 안 되면 어느 화면에서 멈췄는지부터 본다. 공급자의 화면에서 멈췄으면 콘솔에 등록한 값을, 새싹농장으로 돌아온 뒤에 멈췄으면 우리 설정과 코드를 고친다.

### 공급자의 화면에서 멈출 때

카카오는 `KOE`로 시작하는 [오류 코드](https://developers.kakao.com/docs/ko/kakaologin/trouble-shooting)를 화면에 보여 준다. 자주 만나는 것을 골랐다.

| 코드 | 까닭 | 고칠 곳 |
|---|---|---|
| `KOE004` | 카카오 로그인이 꺼져 있다 | `[사용 설정]` |
| `KOE006` | 등록하지 않은 돌아올 주소 | `[REST API 키]`의 주소 |
| `KOE008` | 종류가 다른 키를 넣었다 | `client-id` |
| `KOE205` | 콘솔에서 켜지 않은 동의항목 | `[동의항목]`이나 `scope` |

`KOE006`은 글자 하나 차이로도 난다. `http`와 `https`, 포트, 끝의 빗금까지 같아야 한다. 등록 이름을 `kakao`가 아닌 것으로 바꿨다면 콜백 주소의 끝도 함께 바뀐다는 것을 잊기 쉽다.

`KOE205`가 나는데 콘솔에는 분명히 켜 두었다면 스코프를 나누는 글자를 의심해 본다. 카카오 문서는 쉼표로 나누라고 적는데, Spring은 규격대로 빈칸으로 나눠 보낸다. 진짜 서버가 빈칸도 받아 주는지는 확인하지 못했다(확인 필요).

네이버는 등록한 서비스 주소나 `Callback URL`이 다르면 네이버의 오류 화면에서 멈춘다. 개발자센터의 두 값을 브라우저 주소창의 `redirect_uri`와 나란히 놓고 견준다.

### 돌아온 뒤에 멈출 때

이때는 우리 앱의 로그에 까닭이 남는다.

| 로그에 남는 말 | 까닭 | 고칠 곳 |
|---|---|---|
| `client_id [null]` | 시크릿을 헤더로 보냈다 | 인증 방법(2절) |
| `Bad client credentials` | 시크릿이 없거나 틀렸다 | `client-secret` |
| `'sub' cannot be null` | 네이버의 상자를 벗기지 않았다 | 변환기(3절) |
| `Missing required parameter: access_token` | 네이버가 실패를 200으로 보냈다 | 네이버의 주소(3절) |
| `authorization_request_not_found` | 시작한 세션을 찾지 못했다 | 쿠키와 주소 |

앞의 두 말은 `invalid_token_response`라는 같은 이름 뒤에 붙어 나온다. 이름만 보지 말고 카카오가 한 말까지 읽어야 갈린다. 넷째 줄에서는 그 말마저 보이지 않는다. 네이버의 옛 주소가 실패를 알리는 방식이 남달라서다. 진짜 네이버 서버에 아무 값이나 넣어 물었더니 이렇게 답했다.

```http
HTTP/1.1 200 OK
Content-Type: application/json

{
  "error": "invalid_request",
  "error_description": "no valid data in session"
}
```

실패인데 200이다. 성공한 줄 알고 읽던 Spring은 토큰이 없다고만 적고, 네이버가 알려 준 까닭은 로그에 남기지 않는다. 새 주소인 `/oauth2/token`은 같은 요청에 401로 답했으니 OIDC로 붙이면 이 일은 겪지 않는다.

`authorization_request_not_found`는 쿠키가 따라오지 않았다는 뜻일 때가 많다. 돌아올 주소를 `http://localhost:8090/…`으로 못 박아 두고 브라우저에서는 `127.0.0.1`로 열었다면, 두 이름의 쿠키는 따로라서 시작한 세션을 찾지 못한다. 세션 쿠키를 `SameSite=Strict`로 바꾼 날부터 생겼다면 [17장](/study/oauth/17-token-storage-bff)에서 본 이야기다. 카카오에서 돌아오는 요청은 다른 사이트에서 온 것이라 쿠키가 실리지 않는다.

무엇을 보내고 있는지 눈으로 보고 싶으면 로그를 연다.

```yaml
logging.level.org.springframework.web.client: DEBUG
```

토큰 요청의 본문이 그대로 찍힌다. 2절에서 이야기한 예전 글이 `client_id`가 빠진 것을 찾아낸 방법이다. 시크릿과 코드도 함께 찍히므로 개발할 때만 켠다.

앱이 뜨지 않을 때도 있다. `issuer-uri`로 등록한 웹 앱은 뜰 때 세 곳의 설정 문서를 모두 읽는다. 한 곳이라도 답하지 않으면 앱 전체가 뜨지 않으므로, 로그인 방법을 늘릴 때는 [14장](/study/oauth/14-discovery-jwks-userinfo) 2절의 고민도 함께 늘어난다.

### 나만 로그인될 때

내 계정으로는 잘 되는데 남은 안 된다면 고장이 아니다. 아직 문을 열지 않은 것이다.

네이버는 [검수](https://developers.naver.com/docs/login/verify/verify.md)를 통과하기 전까지 앱을 등록한 사람과, 관리자나 테스터로 더한 사람만 로그인하게 한다. 신청하면 2~3 영업일 안에 답이 온다. 반려되기 쉬운 자리가 둘 있으니 미리 맞춰 둔다. 하나는 비밀번호다. 네이버로 가입하는 사람에게 새싹농장의 비밀번호를 따로 정하게 하면 돌려보낸다. 다른 하나는 받는 정보다. 이름이나 이메일을 받겠다고 골랐다면 그 정보를 실제로 쓰는 화면을 보여 줘야 한다. 통계를 내려고 받는 것은 인정하지 않는다. 쓰지 않을 정보는 처음부터 고르지 않는 편이 빠르다.

카카오에서 닉네임은 기본으로 주는 항목이라 심사가 없다. 이메일을 받으려면 비즈 앱으로 바꾸고, 실명이나 전화번호는 따로 심사를 받는다. 비즈 앱에서는 운영 중인 앱을 건드리지 않고 새 설정을 시험해 볼 [테스트 앱](https://developers.kakao.com/docs/ko/app-setting/app#test-app)도 만들 수 있다. 여기에는 등록한 멤버만 들어올 수 있어서, 다른 사람이 누르면 `KOE005`가 나온다.

::: tip 핵심 정리
- Spring이 미리 아는 공급자는 다섯이고 카카오와 네이버는 거기에 없다. 둘 다 설정 문서를 내므로 `issuer-uri`로 등록하면 주소와 인증 방법을 읽어 온다.
- 새로 붙인다면 OIDC로 붙인다. ID 토큰의 서명과 `nonce`를 우리 서버가 직접 확인하므로, 공급자가 무엇을 확인해 주는지에 기대지 않는다.
- 카카오는 시크릿을 본문에서만 읽고 이름을 `nickname`으로 준다. 네이버는 사용자 정보를 `response`로 감싸므로, 벗겨서 `id`를 `sub`로 옮겨 적는다.
- 회원은 발급자와 번호의 짝으로 찾는다. 이메일은 없을 수도, 확인되지 않았을 수도 있는 연락처다. 번호는 앱마다 다르니 운영에 쓰는 앱은 갈아타지 않는다.
- 로그인을 맡기는 곳이 둘 이상이면, 콜백이 보낸 곳에서 돌아왔는지 확인하는 필터를 더한다.
- 공급자의 화면에서 멈추면 콘솔을, 돌아온 뒤에 멈추면 설정과 코드를 본다.
:::

## 다음 챕터

[22장](/study/oauth/22-keycloak)에서는 지금까지 써 온 새싹농장의 인가 서버를 빈 서버에서부터 손으로 만들고, 웹과 API를 붙여 요청 하나를 끝까지 따라간다.
