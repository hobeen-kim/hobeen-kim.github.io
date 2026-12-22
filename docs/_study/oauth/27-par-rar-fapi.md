---
title: "더 단단한 요청과 허락"
description: "주소에 드러나던 인가 요청을 인가 서버에 먼저 맡기는 PAR, 어느 밭의 무엇까지 맡길지 적는 RAR, 고를 여지를 없앤 규칙 묶음 FAPI 2.0을 차례로 본다."
date: 2026-12-22
tags: [OAuth, PAR, RAR, FAPI]
prev: /study/oauth/26-passkey
next: /study/oauth/28-ai-agents
---

# 더 단단한 요청과 허락

## 면접 질문

::: details Q1. (기본) 보통의 인가 요청에는 어떤 약점이 있는가?
앱이 인가 서버에 하고 싶은 말이 모두 브라우저의 주소에 실려 간다. 그래서 무엇을 청하는지가 방문 기록과 접속 기록에 남고, 화면 앞의 사람이 도중에 고칠 수도 있다. 앱이 시크릿으로 자기를 증명하는 것은 토큰을 받을 때라서, 인가 서버는 이 요청을 정말 그 앱이 썼는지 알지 못한다.
:::

::: details Q2. (기본) PAR은 무엇을 바꾸는가?
앱이 인가 요청의 값을 백채널로 인가 서버에 먼저 보내고, 접수 번호인 `request_uri`를 받는다. 브라우저의 주소에는 `client_id`와 `request_uri`만 싣는다. 주소에 드러나는 값이 없어지고, 주소를 고쳐도 맡긴 요청은 바뀌지 않는다. 인가 서버는 사용자에게 화면을 보이기 전에 앱을 확인하고 잘못된 요청을 걸러 낸다.
:::

::: details Q3. (기본) scope와 authorization_details는 무엇이 다른가?
스코프는 미리 정해 둔 이름이라 어떤 종류의 일인지까지만 말한다. `authorization_details`는 JSON이라서 어느 밭인지, 얼마까지인지, 언제까지인지처럼 요청할 때마다 달라지는 값을 담는다. 대신 인가 서버가 그 종류를 알아야 하고, 동의 화면도 종류에 맞춰 그려야 한다. 어느 쪽이든 지키게 하는 것은 API다.
:::

::: details Q4. (기본) FAPI 2.0은 무엇인가?
높은 보안이 필요한 곳을 위해, OAuth에서 고를 수 있던 것을 하나로 정해 둔 규칙 묶음이다. 기밀 클라이언트만 받고, 인가 요청은 PAR로만 받는다. PKCE, 열쇠를 쓰는 클라이언트 인증, DPoP나 mTLS로 묶은 액세스 토큰도 의무다. 금융에서 시작했지만 노르웨이의 보건망처럼 금융 밖에서도 쓴다.
:::

::: details Q5. (응용) PAR을 쓰면 state와 PKCE는 빼도 되는가?
안 된다. PAR이 지키는 것은 인가 서버로 가는 요청이다. 돌아오는 코드는 여전히 브라우저의 주소에 실려 오므로, 훔친 코드를 끼워 넣거나 남의 코드를 밀어 넣는 공격은 그대로 남는다. FAPI 2.0도 PAR과 PKCE를 함께 요구한다.
:::

::: details Q6. (응용) 앱에 PAR을 붙였다. 인가 서버에서 더 할 일이 있는가?
맡기지 않은 요청을 거절하게 해야 한다. 그러지 않으면 값을 모두 적은 옛 방식의 주소도 계속 통하므로 PAR을 붙인 보람이 없다. Keycloak이라면 앱 설정에서 PAR을 필수로 켠다. 켜기 전에 그 앱의 옛 판이 아직 보통의 요청을 보내고 있지 않은지 기록에서 확인한다.
:::

::: details Q7. (응용) "이 앱은 3번 밭의 이름만 고치게 해 달라"는 요구를 받았다. 어떻게 만들겠는가?
먼저 인가 서버가 RAR을 알아듣는지 본다. 알아들으면 밭 번호와 할 일과 기한을 `authorization_details`에 적어 PAR로 보내고, API가 토큰에 적힌 대로 지키게 한다. 알아듣지 못하면 이름만 고치는 좁은 스코프를 만들고, 어느 밭인지는 사용자가 우리 화면에서 고르게 해 API가 대조한다.

밭마다 스코프를 하나씩 만드는 방법은 동의 화면을 읽을 수 없게 만든다는 말을 덧붙인다.
:::

::: details Q8. (응용) 보통의 웹 서비스도 FAPI 2.0을 따라야 하는가?
꼭 그렇지는 않다. 여러 회사가 같은 방식으로 붙어야 하고, 사고가 나면 돈이나 의료 기록이 새는 자리를 위한 규칙이다. 휴대폰 앱 같은 공개 클라이언트는 아예 받지 않는다. 다만 점검표로는 쓸모가 있다. PKCE를 켜거나, 서명한 JWT로 앱을 증명할 때 `aud`에 발급자 주소 하나만 적는 것처럼 비용이 적은 것부터 가져올 만하다.
:::

::: info 학습 목표
- 주소에 실린 인가 요청이 겪을 수 있는 일을 들고, PAR이 그 가운데 무엇을 막는지 설명할 수 있다.
- PAR 요청을 쓰고, 맡기지 않은 요청을 인가 서버가 거절하게 정할 수 있다.
- 스코프로 말할 수 없는 허락을 `authorization_details`로 적고, 앱과 인가 서버와 API가 할 일을 나눌 수 있다.
- FAPI 2.0이 의무로 둔 것을 앞 장에서 배운 것과 이어 설명할 수 있다.
- 우리 서비스에 이 가운데 무엇이 필요한지 고를 수 있다.
:::

::: tip 시작하기 전에
[4장](/study/oauth/04-what-oauth-solves)에서 스코프를, [6장](/study/oauth/06-authorization-code-flow)에서 인가 요청에 실리는 값을, [16장](/study/oauth/16-token-protection)에서 소유 증명 토큰을 먼저 읽는다.
:::

수확일지를 만든 회사가 새싹농장에 부탁을 해 왔다. 일지에 적힌 밭 이름과 새싹농장의 밭 이름이 달라 농장주들이 헷갈려 하니, 수확일지에서 바로 밭 이름을 고칠 수 있게 해 달라는 것이다. 민지도 반긴다. 올해 새로 빌린 3번 밭이 양쪽에서 다른 이름으로 불리던 참이다.

새싹농장의 운영 담당 소라는 선뜻 답하지 못한다. 밭 정보를 고치는 스코프는 `fields.write` 하나인데, 이것을 수확일지에 열어 주면 이름만 고치게 할 방법이 없다. 고치는 권한을 청하는 요청이 지금처럼 브라우저의 주소에 적혀 다녀도 괜찮은지도 마음에 걸린다.

지금까지 배운 흐름만으로도 대부분의 서비스는 충분히 안전하다. 이 장은 거기서 한 걸음 더 단단해야 하는 자리의 이야기다. 요청이 지나가는 길을 먼저 고치고, 그다음에 허락을 적는 말을 고친다.

## 1. 드러난 요청, 뭉툭한 허락

### 주소에 적혀 다니는 요청

6장에서 수확일지는 민지의 브라우저에 주소를 하나 주며 인가 서버로 가라고 했다. 그 주소를 다시 꺼내 보자. [실습 환경](/study/oauth/appendix-lab)에서 얻은 것이고, 인가 서버는 `localhost:8180`에 있다. 길어서 파라미터마다 줄을 나눴다.

```text
http://localhost:8180/realms/saessak/protocol/openid-connect/auth
  ?response_type=code
  &client_id=harvest-diary
  &redirect_uri=http%3A%2F%2Flocalhost%3A8091%2Fcallback
  &scope=worklog.read
  &state=ZGX5SY4IHa6TU96qvG37oQ
  &code_challenge=YJd8psT2Nxr3yO_AMVicNDPKpmELFUhZe2P7oH57kGM
  &code_challenge_method=S256
```

수확일지가 인가 서버에 하고 싶은 말이 모두 여기 적혀 있다. 그런데 이 말은 인가 서버로 곧장 가지 않고 민지의 브라우저를 거쳐 간다. 5장에서 사람 손에 들려 보내는 쪽지에 빗댄 프론트채널이다. 쪽지를 든 사람은 내용을 읽을 수 있고, 고쳐 쓸 수도 있다.

고쳐 쓰면 어떻게 될까? 주소의 `scope`에 `fields.read`를 더 적어 열어 보았다. 민지가 로그인하고 허락하자 코드가 나왔고, 수확일지는 그 코드를 평소처럼 토큰으로 바꿨다. 토큰에는 수확일지가 청한 적 없는 `fields.read`가 들어 있었다. 돌아온 `state`도 맞고 PKCE도 통과했으니, 수확일지도 인가 서버도 주소가 도중에 바뀐 것을 몰랐다. 민지가 제 손으로 고칠 까닭은 없지만, 브라우저에 깔린 확장 프로그램처럼 주소에 손댈 수 있는 것은 민지 말고도 있다.

더하는 것보다 지우는 것이 곤란할 때도 있다. [23장](/study/oauth/23-sso-logout)에서는 중요한 화면 앞에서 비밀번호를 다시 묻게 하려고 인가 요청에 `prompt=login`을 붙였다. 민지가 사무실 컴퓨터에 로그인해 둔 채 자리를 떴고, 다른 사람이 그 앞에 앉았다고 하자. 그 사람은 주소에서 이 값만 지우면 된다. 실습에서도 `prompt=login`이 있을 때는 비밀번호를 물었는데, 지우고 열자 아무것도 묻지 않고 코드를 내줬다.

인가 서버가 알아채지 못하는 것은 이 요청을 누가 썼는지 확인할 근거가 없어서다. 앱이 시크릿으로 자기를 증명하는 것은 나중에 토큰을 받을 때이고, 인가 요청에는 누구나 적을 수 있는 `client_id`만 있다. 고치지 않고 읽기만 해도 곤란할 때가 있다. 주소는 방문 기록과 접속 기록에 남으므로, 요청에 이메일이나 계좌 번호를 실으면 그 기록에도 함께 남는다.

### 낱말 하나로는 못 하는 말

이번에는 수확일지의 부탁을 스코프로 적어 보자. 하고 싶은 말은 "3번 밭의 이름만, 오늘까지만 고치게 해 달라"다. 쓸 수 있는 낱말은 `fields.write` 하나다. 이 낱말은 모든 밭의 이름과 넓이와 작물을 고치고, 밭을 지우는 일까지 연다.

스코프를 잘게 나누면 될까? 이름만 고치는 스코프는 새로 만들 수 있다. 그러나 "3번 밭"과 "오늘까지"는 담지 못한다. 스코프는 인가 서버에 미리 등록해 둔 이름 가운데서 고르는 것이라, 요청할 때마다 달라지는 값을 적을 자리가 없다. 밭마다 스코프를 하나씩 만들면 동의 화면을 아무도 읽을 수 없게 된다는 것은 4장에서 보았다. 돈이 오가는 곳이라면 이 모자람이 더 크다. "송금"이라는 스코프로는 누구에게 얼마를 보내는지 말할 수 없다.

두 불편은 서로 다른 규격이 맡는다. 요청이 지나가는 길부터 고쳐 보자.

## 2. 요청을 먼저 맡기기

쪽지를 민지의 손에 들려 보내는 것이 문제라면, 할 말은 전화로 먼저 해 두면 된다. 수확일지가 인가 서버에 요청의 내용을 직접 전하고 접수 번호를 받는다. 민지의 손에는 그 번호만 들려 보낸다. 번호를 읽어도 알 수 있는 것이 없고, 번호를 고쳐 쓰면 맞는 접수가 없을 뿐이다.

이 방법이 **PAR**(Pushed Authorization Requests)이다. 앱이 인가 요청을 인가 서버에 미리 밀어 넣어 둔다는 뜻이고, 2021년에 나온 [RFC 9126](https://www.rfc-editor.org/rfc/rfc9126.html)이 정했다. 처음부터 끝까지 따라가 보자. 괄호 안의 번호는 아래 그림의 번호와 같다.

민지가 수확일지에서 "새싹농장 연결"을 누른다(1). 수확일지의 서버는 브라우저를 바로 보내지 않는다. 주소에 적으려던 값을 모두 모아 인가 서버에 직접 보내고, 이때 자기 시크릿도 함께 낸다(2). 인가 서버는 정말 수확일지인지 확인하고, 등록된 주소로 돌아오는 요청인지, 청해도 되는 스코프인지를 그 자리에서 검사한다(3). 문제가 없으면 요청을 맡아 두고 접수 번호인 `request_uri`를 준다(4).

수확일지는 이제야 민지의 브라우저를 인가 서버로 보낸다. 주소에는 앱의 이름과 접수 번호만 적는다(5, 6). 인가 서버는 번호로 맡아 둔 요청을 꺼내 로그인과 동의를 받는다(7). 그 뒤는 6장과 똑같다(8~11).

![수확일지가 인가 요청을 인가 서버에 먼저 맡기고, 브라우저는 접수 번호만 들고 가는 순서](/images/study-oauth/27-par-flow-light.png)
![수확일지가 인가 요청을 인가 서버에 먼저 맡기고, 브라우저는 접수 번호만 들고 가는 순서](/images/study-oauth/27-par-flow-dark.png)

보라색 화살표 둘이 6장의 그림에 없던 걸음이다. 민지에게는 달라진 것이 없다. 화면도, 누르는 단추도 그대로다.

### 짧아진 주소

실습에서 2번의 요청은 이랬다. 본문에 담긴 값은 1절의 주소에 있던 것과 하나도 다르지 않다.

```http
POST /realms/saessak/protocol/openid-connect/ext/par/request HTTP/1.1
Host: localhost:8180
Authorization: Basic aGFydmVzdC1kaWFyeTpoYXJ2ZXN0LWRpYXJ5LXNlY3JldA==
Content-Type: application/x-www-form-urlencoded

response_type=code
&client_id=harvest-diary
&redirect_uri=http%3A%2F%2Flocalhost%3A8091%2Fcallback
&scope=worklog.read
&state=ZGX5SY4IHa6TU96qvG37oQ
&code_challenge=YJd8psT2Nxr3yO_AMVicNDPKpmELFUhZe2P7oH57kGM
&code_challenge_method=S256
```

달라진 것은 `Authorization` 헤더다. 6장에서는 토큰을 받을 때에야 나오던 클라이언트 인증이 맨 앞으로 왔다. 인가 서버의 답은 이렇다.

```http
HTTP/1.1 201 Created
Content-Type: application/json

{
  "request_uri": "urn:ietf:params:oauth:request_uri:35b9de8f-0373-20dc-c48a-f178497a4591",
  "expires_in": 60
}
```

이름은 `request_uri`지만 브라우저로 열어 볼 수 있는 주소는 아니다. 인가 서버만 뜻을 아는 번호이고, 이 서버에서는 60초 동안 살아 있다. 이 번호를 실어 브라우저에게 준 5번의 주소를 1절의 것과 견줘 보자.

```text
http://localhost:8180/realms/saessak/protocol/openid-connect/auth
  ?client_id=harvest-diary
  &request_uri=urn%3Aietf%3Aparams%3Aoauth%3Arequest_uri%3A35b9de8f-0373-20dc-c48a-f178497a4591
```

296자이던 주소가 182자가 되었다. 길이보다 눈여겨볼 것은 사라진 값들이다. 무엇을 청하는지, 어디로 돌아가는지, 코드를 무엇에 묶었는지가 주소에서 모두 없어졌다. 맡기는 요청이 아무리 길어져도 이 주소는 늘 이만큼이다.

### 고치고, 다시 쓰고, 틀려 보기

맡긴 요청이 정말 단단한지 실습에서 하나씩 찔러 보았다.

| 해 본 것 | 결과 |
|---|---|
| 짧은 주소 뒤에 `scope`를 더 적는다 | 무시되고, 맡긴 스코프만 나온다 |
| `prompt=login`을 맡기고 주소에는 `prompt=none`을 적는다 | 비밀번호를 다시 묻는다 |
| `client_id`를 다른 앱의 것으로 바꾼다 | 인가 서버의 화면에서 멈춘다 |
| 같은 번호를 두 번 연다 | 인가 서버의 화면에서 멈춘다 |
| 수명이 지난 번호를 연다 | 인가 서버의 화면에서 멈춘다 |
| 틀린 시크릿으로 맡긴다 | 앱이 401을 받는다 |
| 등록하지 않은 `redirect_uri`를 맡긴다 | 앱이 400을 받는다 |

위의 두 줄이 1절에서 뚫렸던 자리다. 이제 주소에 무엇을 적든 인가 서버는 맡아 둔 것만 본다. 가운데 세 줄은 접수 번호가 새어도 쓸모가 적다는 뜻이다. 번호는 맡긴 앱에 묶여 있고, 잠깐 동안 한 번만 쓸 수 있다.

아래 두 줄에서는 틀렸다는 사실을 아는 쪽이 바뀌었다. 6장에서 `redirect_uri`가 틀리면 민지가 인가 서버의 오류 화면을 보았고, 수확일지는 무슨 일이 있었는지도 몰랐다. 이제는 민지를 보내기도 전에 수확일지의 서버가 까닭을 받는다.

```json
{
  "error": "invalid_request",
  "error_description": "Invalid parameter: redirect_uri"
}
```

### 맡기지 않은 요청을 거절하기

여기서 그치면 빈틈이 남는다. 수확일지가 PAR을 쓰기 시작해도 인가 서버는 옛 방식의 주소를 여전히 받아 주기 때문이다. 공격자는 값을 모두 적은 주소를 스스로 만들어 쓰면 그만이다. 새 문을 달았으면 옛 문은 잠가야 한다.

Keycloak에서는 앱 설정의 `Advanced` 탭에 있는 `Pushed authorization request required`를 켠다. 켠 다음 1절의 주소를 그대로 열자, 로그인 화면이 나오지 않고 곧바로 수확일지로 돌아왔다.

```http
HTTP/1.1 302 Found
Location: http://localhost:8091/callback
  ?error=invalid_request
  &error_description=Pushed+Authorization+Request+is+only+allowed.
  &state=d9fO8uqe5HGHWezow5z0Zw
  &iss=http%3A%2F%2Flocalhost%3A8180%2Frealms%2Fsaessak
```

PAR로 맡긴 요청만 받는다는 뜻이다. 켜는 때는 [10장](/study/oauth/10-oauth21)에서 옛 흐름을 끌 때와 같다. 앱의 모든 판이 PAR을 쓰는지 인가 서버의 기록으로 확인한 다음에 켠다.

이 스위치는 앱마다 따로 있어서, 앱이 늘면 하나쯤 빠뜨리기 쉽다. 규격은 서버 전체가 PAR만 받는다고 알리는 `require_pushed_authorization_requests`라는 항목도 설정 문서에 마련해 두었다. 실습의 Keycloak에는 그런 전체 스위치가 없어서 이 값이 늘 `false`다. 모든 앱에 한꺼번에 걸려면 4절에서 볼 정책을 쓴다.

### PAR이 지키는 것은 가는 길이다

돌아오는 길은 달라지지 않았다. 코드는 여전히 브라우저의 주소에 실려 오고, 그 주소를 엿보거나 바꿔치기하는 공격도 그대로다. 그러니 `state`와 PKCE는 계속 쓴다. PAR은 인가 서버로 가는 요청을, 두 값은 앱으로 돌아오는 응답을 지킨다.

시크릿을 지킬 수 없는 휴대폰 앱도 PAR을 쓸 수 있다. 다만 2번에서 내밀 증거가 없으므로, 요청이 도중에 바뀌지 않는다는 것까지만 얻는다. 그 요청을 맡긴 쪽이 진짜 새싹농장 앱인지는 여전히 알 수 없다.

## 3. 얼마까지, 어느 밭만

길을 고쳤으니 이제 허락을 적는 말을 고칠 차례다. 낱말 하나로 모자라면 여러 칸을 채워 적으면 된다. 2023년에 나온 [RFC 9396](https://www.rfc-editor.org/rfc/rfc9396.html)은 인가 요청에 `authorization_details`라는 파라미터를 더했다. 무엇을 맡기고 싶은지를 JSON으로 적는 자리다. 이 방법을 **RAR**(Rich Authorization Requests)이라고 한다.

수확일지의 부탁을 적으면 이렇게 된다. 모양을 보이려고 적은 예시 값이다.

```json
[
  {
    "type": "field_edit",
    "locations": ["https://api.saessak.example"],
    "actions": ["rename"],
    "identifier": "field-3",
    "until": "2026-12-22"
  }
]
```

`type`은 어떤 종류의 허락인지를 나타내는 이름이고, 반드시 있어야 한다. 어떤 종류를 둘지, 종류마다 어떤 칸을 쓸지는 API를 가진 쪽이 정한다. 여기서는 새싹농장이 `field_edit`라는 종류를 만들었다고 하자. 쓸 곳을 적는 `locations`, 할 일을 적는 `actions`, 대상을 적는 `identifier`는 여러 API가 함께 쓰라고 규격이 마련해 둔 이름이다. `until`은 새싹농장이 스스로 더한 칸이다.

규격에 실린 첫 예는 결제다. 받는 사람과 계좌 번호, 123.50유로라는 금액이 적혀 있다. "얼마까지"를 말하지 못하던 스코프의 빈자리를 메우려고 나온 규격이라는 것이 여기서 드러난다.

![fields.write가 여는 열두 칸과 authorization_details가 여는 한 칸을 밭과 할 일의 표로 견준 모습](/images/study-oauth/27-scope-details-light.png)
![fields.write가 여는 열두 칸과 authorization_details가 여는 한 칸을 밭과 할 일의 표로 견준 모습](/images/study-oauth/27-scope-details-dark.png)

수확일지에 필요한 것은 초록 칸 하나다. 왼쪽의 스코프는 나머지 열한 칸까지 함께 열고, 오른쪽의 JSON은 그 칸만, 그것도 오늘까지만 연다.

### 셋이 나눠 맡는 일

적을 수 있는 것이 늘어난 만큼 저마다 할 일도 늘어난다.

수확일지는 이 JSON을 PAR로 보낸다. 1절의 주소에 그대로 더하면 540자가 되고, 민지가 어느 밭을 고치려는지까지 주소에 드러난다. 규격도 [PAR과 함께 쓰기를 권한다](https://www.rfc-editor.org/rfc/rfc9396.html#section-11.4).

인가 서버는 모르는 종류이거나 칸이 맞지 않으면 거절해야 한다. 맞으면 동의 화면을 그리는데, 스코프처럼 정해 둔 문구 한 줄로는 모자란다. "수확일지가 오늘까지 3번 밭의 이름을 고치려고 합니다"처럼, 적힌 값을 민지가 읽을 수 있는 말로 풀어 보여야 한다. 종류가 하나 늘 때마다 그려야 할 화면도 하나 는다.

민지가 허락하면 허락한 내용이 토큰 응답의 `authorization_details`로 돌아온다. 청한 것보다 줄어 있을 수도 있고, 거꾸로 채워져 있을 수도 있다. 수확일지가 밭 번호를 비워 보내면 민지가 화면에서 밭을 고르고, 인가 서버가 그 번호를 채워 돌려주는 식이다. 그래서 앱은 6장에서 `scope`를 볼 때처럼, 청한 것이 아니라 돌아온 것을 보고 움직인다.

마지막은 새싹농장 API다. 허락한 내용은 액세스 토큰의 클레임에도 들어가고, 불투명 토큰이라면 인트로스펙션의 답에 실려 온다. API는 고치려는 것이 3번 밭인지, 이름만 고치는지, 기한이 남았는지를 요청마다 확인한다. 이 확인을 빠뜨리면 JSON을 아무리 자세히 적어도 막히는 것이 없다. 스코프를 지키게 하는 것이 API였던 것과 같다.

4장의 두 물음도 그대로 남는다. `authorization_details`는 이 앱에 무엇을 맡겼는지를 말할 뿐, 그 일을 맡긴 사람이 밭의 주인인지는 말하지 않는다. 준호가 같은 요청을 허락했다고 해서 준호에게 없던 권한이 생기지는 않는다. API는 밭의 주인을 자기 데이터에서 한 번 더 확인한다.

### 스코프와 나란히 놓고 보기

두 방법을 견주면 언제 무엇을 쓸지 보인다.

| 견줄 것 | `scope` | `authorization_details` |
|---|---|---|
| 적는 모양 | 정해 둔 이름 | JSON |
| 담는 것 | 일의 종류 | 대상, 금액, 기한까지 |
| 값이 정해지는 때 | 서버를 설정할 때 | 요청할 때 |
| 동의 화면 | 이름마다 한 줄 | 종류마다 따로 그린다 |
| 알아듣는 곳 | 어느 인가 서버나 | 그 종류를 아는 서버만 |

작업 기록 보기처럼 늘 같은 모양으로 맡기는 일은 스코프로 충분하다. 맡길 때마다 대상이나 금액이 달라지는 일이라면 RAR이 맞는다. 둘을 한 요청에 함께 적을 수도 있지만, 규격은 한 API에는 [둘 가운데 하나만 쓰기를 권한다](https://www.rfc-editor.org/rfc/rfc9396.html#section-3.1).

### 우리 인가 서버가 알아듣는가

실제로 가장 먼저 걸리는 것은 표의 마지막 줄이다. 실습의 Keycloak 26.8.4에 위의 JSON을 실어 보냈더니 이런 답이 돌아왔다.

```http
HTTP/1.1 302 Found
Location: http://localhost:8091/callback
  ?error=invalid_request
  &error_description=Unsupported+type+%27field_edit%27+of+authorization_details+parameter+supplied+in+the+request.+Supported+values%3A+%5B%5D
  &state=HakKiYHavSpEz-n-X7PnkQ
  &iss=http%3A%2F%2Flocalhost%3A8180%2Frealms%2Fsaessak
```

끝에 붙은 `%5B%5D`는 `[]`를 바꿔 적은 것이다. 알아듣는 종류가 하나도 없다는 말이다. 파라미터를 읽을 줄은 알지만 `field_edit`가 무엇인지는 배운 적이 없으니, 거절하는 것이 맞다. RAR을 지원하는 인가 서버는 알아듣는 종류를 설정 문서의 `authorization_details_types_supported`에 적어 둔다. RAR을 쓸 생각이라면 이 항목부터 찾아본다.

알아듣지 못하는 서버에서도 할 수 있는 일은 있다. 이름만 고치는 `fields.rename` 스코프를 새로 만들고, 어느 밭을 언제까지 맡길지는 새싹농장의 화면에서 민지가 고르게 한다. 새싹농장 API는 고른 내용을 적어 두었다가, 수확일지의 요청이 오면 토큰의 사용자와 앱을 보고 찾아 대조한다. 깃허브에 붙는 앱이 이런 방식이다. 앱이 할 수 있는 일의 종류는 권한으로 정해져 있고, 어느 저장소를 열어 줄지는 설치할 때 [사용자가 고른다](https://docs.github.com/en/apps/using-github-apps/installing-a-github-app-from-a-third-party).

## 4. 은행 수준의 규칙 묶음

앞의 장들에는 "권한다"로 끝난 말이 많았다. 시크릿보다 열쇠를 권하고, 기밀 클라이언트에도 PKCE를 권하고, 액세스 토큰은 되도록 열쇠에 묶으라고 권했다. 앱 하나를 만들 때는 사정에 맞게 고를 수 있어서 좋다. 그런데 은행 서른 곳과 앱 백 개가 서로 붙는 자리라면 어떨까? 저마다 다르게 고르면 연동할 때마다 새로 맞춰야 하고, 전체의 안전은 가장 느슨하게 고른 곳만큼만 지켜진다.

그래서 고를 여지를 없앤 규칙 묶음이 나왔다. OpenID 재단이 만든 **FAPI**다. 금융 등급 API(Financial-grade API)를 줄인 말이었는데, 금융 밖에서도 쓰라는 뜻으로 지금은 [FAPI를 그대로 이름으로 삼는다](https://openid.net/wg/fapi/). FAPI 2.0의 보안 프로필은 2025년 2월에 [최종판](https://openid.net/specs/fapi-security-profile-2_0-final.html)이 나왔다. 앞 장에서 배운 것 가운데 무엇을 의무로 정했는지 모아 보면 이렇다.

| 정한 것 | FAPI 2.0의 규칙 | 배운 곳 |
|---|---|---|
| 앱의 종류 | 기밀 클라이언트만 받는다 | [5장](/study/oauth/05-roles-and-terms) |
| 인가 요청 | PAR로 맡긴 것만 받는다 | 2절 |
| PKCE | `S256`을 반드시 쓴다 | [7장](/study/oauth/07-pkce) |
| 클라이언트 인증 | 서명한 JWT나 mTLS만 쓴다 | [8장](/study/oauth/08-client-credentials-device-flow) |
| 인증 JWT의 `aud` | 발급자 주소 하나만 적는다 | [8장](/study/oauth/08-client-credentials-device-flow) |
| 인가 코드의 수명 | 60초를 넘기지 않는다 | [6장](/study/oauth/06-authorization-code-flow) |
| 돌아오는 주소의 `iss` | 넣고, 앱이 확인한다 | [15장](/study/oauth/15-attacks) |
| 액세스 토큰 | DPoP나 mTLS로 묶는다 | [16장](/study/oauth/16-token-protection) |
| 리프레시 토큰 교체 | 특별한 때가 아니면 쓰지 않는다 | [16장](/study/oauth/16-token-protection) |
| ROPC | 거절한다 | [10장](/study/oauth/10-oauth21) |

이 장에서 처음 나온 것은 둘째 줄뿐이다. 나머지는 이미 아는 것이고, "권한다"가 "반드시"로 바뀌었을 뿐이다. 끝에서 둘째 줄만 방향이 반대로 보인다. 토큰이 이미 열쇠에 묶여 있으면 교체로 얻는 것은 없고 응답을 잃었을 때의 문제만 남는다던 16장의 까닭 그대로다. 스코프로 다 적지 못하는 허락에는 3절의 RAR을 쓰라고 권한다.

### 새싹농장 웹에 걸어 보기

Keycloak에는 이 규칙을 앱에 한꺼번에 거는 프로파일이 들어 있다. 시험 삼아 DPoP를 쓰는 쪽을 새싹농장 웹에 걸고, 걸리는 곳을 하나씩 고쳐 가며 토큰이 나올 때까지 가 보았다.

1. 값을 모두 적은 주소로 로그인을 시작하자, 인가 서버의 화면이 `PAR request_uri not included.`라며 멈췄다. 요청을 PAR로 맡겼다.
2. 이번에는 돌아올 주소가 `http`로 시작해서 `Invalid redirect_uri`로 거절됐다. 등록한 주소를 `https`로 바꿨다.
3. 시크릿을 내던 클라이언트 인증을 8장의 서명한 JWT로 바꿨다. `aud`에 토큰 엔드포인트의 주소를 적었더니 `invalid audience in client assertion`이 왔다. 발급자 주소로 고쳤다.
4. PKCE를 빼 보니 `Missing parameter: code_challenge_method`로 거절됐다. 다시 넣었다.
5. 코드를 토큰으로 바꾸려 하자 `DPoP proof is missing`이 왔다. 16장의 증명을 붙이자 그제야 `token_type`이 `DPoP`인 토큰이 나왔다.

하나하나는 앞 장에서 배운 것이라 놀랄 것이 없다. 다른 것은 하나라도 빠지면 토큰이 나오지 않는다는 점이다. 이런 프로파일을 앱에 거는 방법은 [Keycloak 스터디 5장](/study/keycloak/05-clients)의 7절에 있다.

### 누가 쓰나

금융 밖에서 크게 쓰는 곳으로는 노르웨이의 보건망이 있다. 전국의 병원과 약국이 함께 쓰는 로그인 서비스 HelseID가 새로 붙는 모든 API에 FAPI 2.0을 [의무로 두었다](https://openid.net/scaling-fapi-2-0-to-transform-healthcare-security-in-norway/). 그 전에는 사업마다 보안 규칙을 따로 만들어 쓰느라 연동하는 회사가 같은 일을 되풀이해야 했다. 금융 쪽에서는 캐나다 중앙은행이 2026년 12월에 고객의 금융 정보를 다른 앱에 열어 주는 제도의 보안 프로필로 [골랐다](https://openid.net/bank-of-canada-chooses-fapi-2-0-for-consumer-driven-banking/).

여기에 더해, 오간 요청과 응답에 서명까지 남겨야 하는 곳도 있다. 나중에 "그런 요청을 보낸 적이 없다"는 다툼이 생길 수 있는 자리다. 그런 곳을 위한 규칙은 [메시지 서명](https://openid.net/specs/fapi-message-signing-2_0-final.html)이라는 다른 규격으로 따로 나와 있다.

## 5. 새로 지은 규격과 지갑

PAR과 RAR은 이미 있는 OAuth에 덧댄 것이다. 덧댄 자리가 자꾸 늘자 처음부터 다시 지어 보자는 사람들도 나왔다. 그 결과가 2024년 10월의 [RFC 9635](https://www.rfc-editor.org/rfc/rfc9635.html), **GNAP**(Grant Negotiation and Authorization Protocol)이다. 이 장을 읽은 눈으로 보면 낯설지 않다. 앱은 브라우저를 보내기 전에 인가 서버에 JSON으로 요청부터 보낸다. 무엇을 맡기는지는 처음부터 여러 칸을 채워 적는다. 앱은 등록한 이름이 아니라 자기가 가진 열쇠로 구별되고, 토큰도 보통 그 열쇠에 묶인다. 순서대로 PAR, RAR, DPoP와 같은 생각이다.

그렇다고 OAuth의 다음 판은 아니다. 규격은 스스로 OAuth 2.0의 확장이 아니며 [그대로 호환되게 만들지도 않았다](https://www.rfc-editor.org/rfc/rfc9635.html#section-1)고 적는다. 만든 작업 그룹은 2025년 4월에 둘째 문서인 [RFC 9767](https://www.rfc-editor.org/rfc/rfc9767.html)까지 내고 [일을 마쳤다](https://datatracker.ietf.org/wg/gnap/about/). 쓰는 곳으로는 송금과 결제를 위한 API 규격인 [Open Payments](https://openpayments.dev/concepts/auth/)를 확인했다. 새로 짓지 않고도 이 장의 세 가지를 OAuth 안에서 쓸 수 있으므로, 이미 OAuth를 쓰는 서비스가 서둘러 옮길 까닭은 크지 않다(추론).

OAuth를 그대로 쓰면서 새로운 자리로 넓혀 간 쪽도 있다. 디지털 지갑이다. 운전면허증이나 졸업 증명서를 휴대폰의 지갑 앱에 받아 두었다가, 필요한 곳에 필요한 항목만 골라 보여 준다. 지갑이 증명서를 받는 방법은 [OID4VCI](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0.html)가, 받아 둔 증명서를 내보이는 방법은 [OID4VP](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html)가 정한다. 둘 다 2025년에 최종판이 나왔다. 증명서를 받을 때 지갑은 OAuth의 클라이언트가 된다. 어떤 증명서를 받고 싶은지는 3절의 `authorization_details`로 적을 수 있고, 요청은 2절의 PAR로 보내기를 권한다.

유럽 연합은 회원국마다 이런 지갑을 [2026년 말까지](https://digital-strategy.ec.europa.eu/en/policies/eudi-regulation) 하나 이상 내놓게 했고, 정확한 기한은 [12월 24일](https://www.euronews.com/2026/09/16/eu-digital-wallet-24-of-27-members-will-miss-the-deadline)이다. 이틀을 앞둔 12월 22일에 유럽 집행위원회의 [인증 목록](https://eidas.ec.europa.eu/efda/wallet)을 열어 보니, 인증을 마친 지갑은 아직 하나도 없었다. [후보 목록](https://eidas.ec.europa.eu/efda/wallet-candidate)에는 핀란드, 룩셈부르크, 스페인의 지갑이 올라 있었다.

## 6. 우리 서비스에는 무엇이 필요한가

이 장의 것을 모두 갖춰야 하는 서비스는 드물다. 무엇이 걱정인지를 먼저 묻고 거기에 맞는 것을 고른다.

| 우리 서비스의 사정 | 먼저 볼 것 |
|---|---|
| 로그인해서 자기 자료를 보는 일이 대부분이다 | 6장의 흐름, `state`, PKCE |
| 요청에 드러나거나 바뀌면 안 되는 값이 있다 | PAR |
| 맡길 때마다 대상, 금액, 기한이 다르다 | RAR과 PAR |
| 여러 회사가 돈이나 의료 기록을 주고받는다 | FAPI 2.0 |

아래로 갈수록 고칠 곳이 는다. PAR은 앱과 인가 서버가 지원하면 되고, RAR은 여기에 동의 화면과 API까지 손대야 한다. FAPI 2.0은 붙는 회사 모두가 함께 움직여야 한다.

PAR을 붙일 때는 쓰는 라이브러리부터 확인한다. 지원하는 라이브러리라면 설정을 바꾸는 정도로 끝나지만, 그렇지 않으면 인가 요청을 만드는 코드를 직접 짜야 한다. 새싹농장 웹이 쓰는 Spring Security 7.2.1에는 로그인할 때 PAR을 보내 주는 기능이 아직 없다. 자기 자료를 보여 주는 새싹농장 웹에 그 수고를 들일 만한지는 따져 볼 일이다. 다른 회사의 앱이면서 고치는 권한까지 받으려는 수확일지에는 들일 만하다.

소라는 수확일지에 이렇게 답했다. 이름만 고치는 `fields.rename` 스코프를 새로 만들어 열어 주되, 요청은 PAR로만 받는다. 지금의 인가 서버가 RAR을 알아듣지 못하므로, 어느 밭을 언제까지 맡길지는 새싹농장의 화면에서 농장주가 고르게 한다. 민지는 3번 밭을 오늘까지 맡겼고, 두 앱의 밭 이름은 그날로 같아졌다. 나머지 열한 칸은 닫힌 채로 남았다.

하나 덧붙이면, 이 장의 방법은 앞 장의 것을 대신하지 않는다. redirect URI를 느슨하게 비교하면서 PAR을 붙이거나, API가 `aud`도 보지 않으면서 RAR을 적는 것은 창문을 열어 둔 채 현관에 자물쇠를 하나 더 다는 일이다.

::: tip 핵심 정리
- 보통의 인가 요청은 브라우저의 주소에 실려 가므로 남이 읽고 고칠 수 있고, 인가 서버는 누가 쓴 요청인지 확인하지 못한다.
- PAR은 요청을 백채널로 먼저 맡기고 접수 번호인 `request_uri`만 주소에 싣는다. 맡기지 않은 요청을 거절하게 해야 보람이 있고, `state`와 PKCE는 그대로 쓴다.
- RAR은 어느 밭의 무엇을 언제까지 맡길지를 `authorization_details`에 JSON으로 적는다. 인가 서버가 그 종류를 알아야 하고, 지키게 하는 것은 API다.
- FAPI 2.0은 앞 장에서 권하던 것을 의무로 바꾼 규칙 묶음이다. 여러 회사가 돈이나 의료 기록을 주고받는 자리에 쓴다.
- GNAP은 OAuth의 다음 판이 아니라 따로 지은 규격이다. 디지털 지갑은 OAuth 위에서 PAR과 `authorization_details`를 쓴다.
:::

## 다음 챕터

[28장](/study/oauth/28-ai-agents)에서는 민지의 기록을 읽겠다고 찾아오는 쪽이 정해진 대로 움직이는 앱이 아니라, 할 일을 스스로 정하는 AI 비서일 때를 본다.
