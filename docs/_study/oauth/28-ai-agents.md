---
title: "AI 에이전트에게 권한 빌려주기"
description: "AI 비서에게 키를 통째로 넘기면 1장의 네 문제가 되살아난다. MCP가 OAuth로 이것을 푸는 방법과, 누가 누구를 대신하는지 남기며 덜 맡기는 방법을 본다."
date: 2026-12-22
tags: [OAuth, MCP, AI에이전트, CIMD, 토큰교환]
prev: /study/oauth/27-par-rar-fapi
next: /study/oauth/29-capstone
---

# AI 에이전트에게 권한 빌려주기

## 면접 질문

::: details Q1. (기본) AI 에이전트에게 API 키나 내 토큰을 그대로 주면 무엇이 문제인가?
비밀번호를 앱에 넘기던 때의 네 문제가 그대로 돌아온다. 키는 대화 기록과 설정 파일에 남아 새고, 에이전트는 내가 할 수 있는 일을 모두 할 수 있다. 에이전트만 골라 끊기 어렵고, 기록에는 모두 내가 한 일로 남는다. 에이전트를 OAuth의 클라이언트로 받아들여, 할 일과 기한이 정해진 토큰을 따로 주어야 한다.
:::

::: details Q2. (기본) MCP는 무엇이고, OAuth의 네 역할과 어떻게 맞아떨어지는가?
MCP는 AI 프로그램에 도구와 자료를 붙이는 방법을 하나로 정한 규격이다. 도구를 내놓는 MCP 서버가 자원 서버이고, 그 도구를 쓰는 AI 프로그램이 클라이언트다. 로그인과 동의는 인가 서버가 맡고, 사용자는 자원 소유자다. 새 흐름을 만들지 않고 인가 코드 흐름과 PKCE를 그대로 쓴다.
:::

::: details Q3. (기본) 에이전트는 처음 보는 서버에서 로그인할 곳을 어떻게 알아내는가?
토큰 없이 요청하면 서버가 401과 함께 자원 서버 메타데이터의 주소를 알려 준다. 그 문서에 인가 서버의 주소가 있고, 인가 서버의 설정 문서를 읽으면 로그인 주소와 토큰 주소가 나온다. 그다음은 보통의 인가 코드 흐름이다. 문서의 `resource`와 `issuer`가 내가 찾아간 주소와 같은지 견주고, 다르면 쓰지 않는다.
:::

::: details Q4. (기본) CIMD는 동적 클라이언트 등록(DCR)과 무엇이 다른가?
DCR은 앱이 인가 서버를 찾아가 등록하고 `client_id`를 받아 온다. 깔린 곳마다 등록이 쌓이고, 앱의 이름은 스스로 적어 낸 것이다. CIMD는 앱의 소개를 자기 웹사이트에 올려 두고 그 주소를 `client_id`로 쓴다. 인가 서버가 주소를 열어 읽으므로 쌓이는 것이 없고, 그 소개를 어느 도메인이 올렸는지도 확인된다. 아직 IETF의 초안이지만 MCP는 DCR을 폐기 예정으로 돌리고 CIMD를 권한다.
:::

::: details Q5. (기본) 토큰의 act는 무엇을 말하는가?
이 토큰으로 실제로 움직이는 쪽이 누구인지 적는 클레임이다. `sub`에는 일을 맡긴 사람이, `act`에는 그 사람을 대신하는 앱이나 서버가 적힌다. 둘이 함께 있어야 사용자가 한 일과 에이전트가 대신 한 일을 기록에서 가릴 수 있다. 토큰 교환 규격인 RFC 8693이 정했고, 넣어 줄지는 인가 서버에 달렸다.
:::

::: details Q6. (응용) MCP 서버가 받은 토큰을 뒤의 API에 그대로 넘기면 왜 안 되는가?
그 토큰의 대상은 MCP 서버라서, 제대로 만든 API라면 거절한다. 통하게 하려고 대상을 넓히면 앱이 MCP 서버를 건너뛰고 API를 직접 부를 수 있고, 한 곳에서 샌 토큰이 두 곳에서 통한다. 가운데 MCP 서버가 있었다는 사실도 기록에서 사라진다. MCP 규격도 이것을 금지한다. MCP 서버는 토큰 교환으로 뒤의 API에 쓸 토큰을 따로 받는다.
:::

::: details Q7. (응용) 에이전트는 읽은 글에 속을 수 있다. OAuth로 무엇을 할 수 있는가?
속는 일 자체는 막지 못한다. 에이전트가 내미는 토큰은 진짜이고 사용자가 허락한 것이라 인가 서버도 API도 이상한 점을 찾지 못한다. 할 수 있는 것은 속았을 때 잃는 것을 줄이는 일이다. 스코프를 좁히고, 수명을 짧게 하고, 되돌릴 수 없는 일은 우리 서비스의 화면에서 사람이 승인하게 한다.
:::

::: details Q8. (응용) 우리 API를 AI 에이전트에게 열어 달라는 요청을 받았다. 무엇부터 정하겠는가?
무엇을 열지부터 정한다. 보기만 하는 도구를 먼저 열고, 고치는 도구에는 스코프를 따로 둔다. 다음으로 MCP 서버가 자기에게 나온 토큰만 받고, 뒤의 API는 바꿔 받은 토큰으로 부르게 한다. 미리 모르는 앱을 어디까지 받을지도 정한다. 사용자와 에이전트가 함께 남는 기록, 에이전트만 끊는 화면까지 갖춘 다음에 연다.
:::

::: info 학습 목표
- 에이전트에게 키나 토큰을 통째로 줄 때 되살아나는 네 문제를 설명할 수 있다.
- 처음 보는 MCP 서버에 붙을 때 새로 생긴 걸음과 이미 배운 걸음을 갈라 설명할 수 있다.
- 미리 등록, CIMD, DCR 가운데 상황에 맞는 등록 방법을 고를 수 있다.
- 토큰을 바꾸면 `sub`, `azp`, `aud`가 어떻게 달라지는지, 사라진 이름을 어디에 남길지 설명할 수 있다.
- 점검표로 우리 API를 에이전트에게 열 준비가 됐는지 진단할 수 있다.
:::

::: tip 시작하기 전에
[4장](/study/oauth/04-what-oauth-solves)에서 스코프와 동의를, [6장](/study/oauth/06-authorization-code-flow)에서 인가 코드 흐름을, [16장](/study/oauth/16-token-protection)에서 토큰을 쓸 곳(`aud`)을 먼저 읽는다.
:::

월요일 아침, 민지는 컴퓨터에 깔아 둔 AI 비서에게 말을 건다. "내 밭 기록으로 이번 주 일정을 짜 줘." 지난주에 어느 밭에 무엇을 했는지는 새싹농장에 다 적혀 있으니 어려운 부탁이 아니다. 그런데 AI 비서는 다른 회사의 앱이라 새싹농장에 들어갈 수 없다. 일정 대신 이런 말과 함께 빈칸이 하나 나왔다.

> 새싹농장의 API 키를 붙여 넣어 주세요.

어디서 본 장면이다. 이 스터디는 [1장](/study/oauth/01-password-sharing-era)에서 수확일지가 내민 빈칸 두 개로 시작했다. 그때는 아이디와 비밀번호를 물었고 이번에는 키를 묻는다. 칸을 채우면 일정은 금세 나올 것이다. 민지는 이번에도 일정보다 많은 것을 넘겨주게 될까?

## 1. 다시 비밀번호를 빌려주던 시절로

AI 비서는 묻는 말에 답만 하는 프로그램이 아니다. 일정을 짜 달라고 하면 무엇을 알아야 하는지부터 스스로 정한다. 작업 기록을 찾아보고, 비 소식을 확인하고, 모자라면 다른 기록을 더 찾는다. 이렇게 맡은 일을 이루려고 다음에 할 일을 스스로 정하면서, 다른 서비스의 기능까지 불러 쓰는 AI 프로그램을 **AI 에이전트**(AI agent)라고 한다.

남의 기능을 불러 쓰려면 그 서비스가 문을 열어 주어야 한다. 민지가 새싹농장에서 API 키를 만들어 붙여 넣으면 문은 열린다. 민지가 로그인해서 받은 토큰을 그대로 옮겨 적어도 마찬가지다. 그다음에 생길 일을 1장처럼 하나씩 따라가 보자.

먼저 키가 새어 나간다. 대화창에 붙여 넣은 키는 대화 기록에 남고, 설정 파일에 적은 키는 그 파일을 백업하거나 남에게 보낼 때 함께 나간다. 1장에서 수확일지에 넘긴 비밀번호는 그래도 수확일지의 서버에만 있었다. 이 키는 몇 벌이 어디에 있는지 민지도 모른다.

그 키로는 전부 할 수 있다. 일정을 짜는 데는 기록을 보는 일 하나면 되는데, 키는 밭을 고치고 기록을 지우는 문까지 연다. 이 문제는 1장에서보다 무겁다. 수확일지는 사람이 짜 둔 코드대로만 움직인다. 기록을 지우는 코드가 없으면, 지울 수 있는 키를 쥐고 있어도 지우지 않는다. AI 비서는 할 일을 그때그때 정한다. 할 수 있는 일이라면 언젠가 할 수도 있다.

하나만 끊기도 어렵다. 같은 키를 AI 비서에도 주고 스프레드시트에도 넣어 두었다면, AI 비서를 그만 쓰려고 키를 지우는 순간 스프레드시트도 멈춘다. 앱마다 키를 따로 만들면 나아진다는 것은 1장에서 보았다. 그러나 그 번거로운 일을 챙기는 것은 민지의 몫이다.

마지막으로 누가 했는지 모른다. 새벽 3시에 기록이 지워져도 새싹농장에는 민지가 지웠다고만 남는다. 민지가 시킨 일인지, AI 비서가 잘못 알아들었는지, 키를 주운 사람의 짓인지 가릴 수 없다.

네 문제가 하나도 빠짐없이 돌아왔다. 다행히 답도 이미 갖고 있다. 통째로 넘기는 대신, 할 일과 기한이 정해진 토큰을 앱마다 따로 주는 것이다. AI 비서를 수확일지처럼 OAuth의 클라이언트로 맞으면 된다.

다만 수확일지에는 없던 사정이 셋 있다. AI 비서는 어느 서비스에 붙게 될지 미리 알 수 없다. AI 비서와 새싹농장 API 사이에는 서버가 하나 더 낀다. 그리고 할 일을 스스로 정한다. 첫째 사정은 2절과 3절이, 둘째는 4절이, 셋째는 5절이 다룬다.

## 2. MCP는 OAuth를 어떻게 쓰나

### 도구를 붙이는 방법을 하나로

AI 비서가 작업 기록을 읽으려면 누군가 AI 비서와 새싹농장을 이어 주어야 한다. 이을 곳은 새싹농장만이 아니다. 민지는 날씨도, 달력도, 농자재 주문도 AI 비서에게 맡기고 싶다. 부르는 법이 서비스마다 다르니, AI 비서를 만든 회사는 잇는 코드를 서비스 수만큼 짜야 한다. 1장에서 회사마다 다른 규격에 하나씩 맞추던 앱들과 같은 처지다.

그래서 AI 프로그램에 도구를 붙이는 방법을 하나로 정한 규격이 나왔다. **MCP**(Model Context Protocol)다. 서비스는 "작업 기록 찾기", "밭 목록 보기"처럼 내줄 기능에 이름과 쓰는 법을 달아 서버 하나에 모아 둔다. 이 기능 하나하나를 도구라 하고, 도구를 내놓는 서버를 MCP 서버라고 부른다. AI 프로그램은 MCP만 할 줄 알면 어느 MCP 서버에나 같은 방법으로 붙는다. 무슨 도구가 있는지 묻고, 필요한 것을 골라 부른다. 공식 문서는 기기마다 다르던 단자를 하나로 모은 [USB-C에 빗댄다](https://modelcontextprotocol.io/docs/getting-started/intro).

MCP의 첫 판은 2024년 11월에 나왔고, 인가를 다루는 부분은 2025년 3월 판에 처음 들어갔다. 이 장은 2026년 7월 28일 판을 따른다. 이 글을 쓰는 2026년 12월 22일에 가장 새것이다.

소라도 새싹농장 API 앞에 MCP 서버를 하나 세웠다. 주소는 `https://mcp.saessak.example`이다. 기록은 그대로 API에 두고, AI 프로그램이 도구를 부르면 API에 옮겨 묻는 통역을 맡겼다.

OAuth의 눈으로 보면 새로 배울 역할은 없다. MCP 서버는 토큰을 확인하고 자료를 내주니 자원 서버이고, AI 비서는 토큰을 받아 쓰니 클라이언트다. 로그인과 동의는 새싹농장 인가 서버가 하던 대로 맡는다. [규격](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization)도 역할을 이렇게 나눴고, 흐름은 새로 만들지 않고 인가 코드 흐름과 PKCE를 가져다 쓴다.

MCP 서버 가운데는 AI 비서가 민지의 컴퓨터 안에서 직접 띄워 쓰는 것도 있다. 그런 서버는 네트워크를 거치지 않으므로 이 규격의 대상이 아니다. 여기서는 HTTP로 붙는 서버만 이야기한다.

### 로그인할 곳부터 알아낸다

수확일지는 새싹농장과 미리 약속한 사이였다. 인가 서버의 주소를 설정에 적어 두었고, 앱을 등록해 `client_id`도 받아 두었다. AI 비서가 아는 것은 민지가 새싹농장의 안내를 보고 넣어 준 `https://mcp.saessak.example`이라는 주소 하나뿐이다. 어디서 로그인해야 하는지부터 알아내야 한다. 괄호 안의 번호는 아래 그림의 번호와 같다.

AI 비서는 일단 토큰 없이 도구 목록을 달라고 한다(1). MCP 서버는 401로 돌려보내면서, 안내 문서가 있는 주소를 함께 알려 준다(2). 그 문서를 열면(3) 이 서버가 어느 인가 서버를 쓰는지, 어떤 스코프가 있는지가 적혀 있다(4). 이제 그 인가 서버를 찾아가 [14장](/study/oauth/14-discovery-jwks-userinfo)에서 본 설정 문서를 받는다(5). 로그인 주소와 토큰 주소, PKCE를 받아 주는지가 여기 있다(6). PKCE를 지원한다는 항목이 없으면 AI 비서는 [여기서 멈춰야 한다](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#authorization-code-protection).

나머지는 아는 길이다. AI 비서가 민지의 브라우저로 인가 요청을 열면(7) 민지는 새싹농장의 화면에서 로그인하고 허락한다(8). 돌아온 코드를(9) verifier와 함께 내면(10) 토큰이 나온다(11). 이 토큰을 붙여 처음의 요청을 다시 보내면(12) 이번에는 도구 목록이 온다.

![AI 비서가 MCP 서버의 401에서 인가 서버를 알아낸 다음 인가 코드 흐름으로 토큰을 받는 순서](/images/study-oauth/28-mcp-connect-light.png)
![AI 비서가 MCP 서버의 401에서 인가 서버를 알아낸 다음 인가 코드 흐름으로 토큰을 받는 순서](/images/study-oauth/28-mcp-connect-dark.png)

보라색 화살표 여섯이 새로 생긴 걸음이고, 그 아래는 6장과 [7장](/study/oauth/07-pkce)에서 걸은 길 그대로다. 새로 생긴 걸음이 하는 일은 하나다. 처음 보는 서버에서 출발해 로그인할 곳에 닿는 것이다.

### 401이 가리키는 안내 문서

2번의 응답은 이렇게 생겼다. 이어지는 안내 문서와 함께, 모양을 보이려고 적은 예시 값이다.

```http
HTTP/1.1 401 Unauthorized
WWW-Authenticate: Bearer scope="worklog.read",
  resource_metadata="https://mcp.saessak.example/.well-known/oauth-protected-resource"
```

[3장](/study/oauth/03-authn-vs-authz)에서 401에 붙는 `WWW-Authenticate`를 "신분증을 가져오세요"라는 말에 빗댔다. 여기에는 두 가지가 더 적혔다. `scope`는 지금 하려는 일에 필요한 스코프이고, `resource_metadata`는 어디로 가면 되는지 적어 둔 안내 문서의 주소다. 열면 이런 JSON이 나온다.

```json
{
  "resource": "https://mcp.saessak.example",
  "authorization_servers": ["https://auth.saessak.example"],
  "scopes_supported": ["worklog.read", "fields.read"]
}
```

API가 자기를 소개하는 이 문서를 **자원 서버 메타데이터**(Protected Resource Metadata)라고 한다. 2025년에 나온 [RFC 9728](https://www.rfc-editor.org/rfc/rfc9728.html)이 정했다. 14장의 설정 문서가 인가 서버의 소개라면 이것은 API의 소개다. MCP만을 위한 것은 아니라서 보통의 API도 쓸 수 있다. Spring Security 7은 토큰 없이 온 요청에 답할 때 이 문서의 주소를 [저절로 붙여 준다](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/protected-resource-metadata.html). 다만 어느 인가 서버를 쓰는지는 비어 있으므로 직접 채워야 한다.

받은 문서를 그대로 믿지는 않는다. 14장에서 설정 문서의 `issuer`를 견준 것과 같은 까닭이다. 누구든 자기 서버에 남의 이름을 적은 문서를 올릴 수 있다. 그래서 두 번 견준다. 안내 문서의 `resource`는 AI 비서가 부른 MCP 서버의 주소와 같아야 하고, 설정 문서의 `issuer`는 안내 문서에 적힌 인가 서버의 주소와 같아야 한다. 하나라도 다르면 [그 문서를 쓰지 않는다](https://www.rfc-editor.org/rfc/rfc9728.html#section-3.3).

실제로 도는 서버에서도 같은 것을 볼 수 있다. 깃허브의 MCP 서버를 토큰 없이 불러 보았다(2026-12-22).

```bash
$ curl -si https://api.githubcopilot.com/mcp/ | grep -i www-authenticate
www-authenticate: Bearer error="invalid_request", error_description="No access token was provided in this request", resource_metadata="https://api.githubcopilot.com/.well-known/oauth-protected-resource/mcp/"
```

끝에 붙은 주소를 열면 `authorization_servers`에 깃허브의 인가 서버인 `https://github.com/login/oauth`가 적혀 있다.

### 어디에 쓸 토큰인지 밝힌다

7번과 10번에 붙은 `resource`는 16장에서 만난 파라미터다. 토큰을 쓸 곳이 `https://mcp.saessak.example`이라고 AI 비서가 직접 밝힌다. MCP는 이 값을 인가 요청과 토큰 요청에 모두 넣게 했고, 인가 서버가 알아듣지 못하더라도 [보내라고 정했다](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization#resource-parameter-implementation). 알아듣는 인가 서버라면 토큰의 `aud`를 MCP 서버로 좁혀 준다.

[실습 환경](/study/oauth/appendix-lab)의 Keycloak은 아직 알아듣지 못하는 쪽이다. `resource`를 붙이면 오류 없이 토큰이 나오지만 `aud`는 이 값을 따르지 않는다. 그래서 AI 비서가 받는 토큰의 `aud`에 MCP 서버를 넣으라고 앱의 설정에 미리 적어 두었다. 그렇게 받은 토큰에서 필요한 줄만 남겼다. 실습에서는 인가 서버가 `localhost:8180`에 있다.

```json
{
  "iss": "http://localhost:8180/realms/saessak",
  "sub": "c9b636b8-a628-4564-bc73-6e2af6a5f034",
  "azp": "https://assistant.example/oauth/client.json",
  "aud": "https://mcp.saessak.example",
  "scope": "worklog.read",
  "exp": 1797906885
}
```

`sub`는 민지이고, `azp`에는 AI 비서, `aud`에는 MCP 서버가 적혔다. 앱의 이름이 왜 주소 모양인지는 3절에서 드러난다. MCP 서버는 이 토큰을 [9장](/study/oauth/09-token-lifecycle)의 여섯 가지로 확인하고, `aud`에 자기 이름이 없으면 받지 않는다.

### 인가 서버가 여럿일 때

AI 비서는 새싹농장에만 붙지 않는다. MCP 서버를 하나 붙일 때마다 상대할 인가 서버도 하나씩 늘어난다. MCP 서버는 누구나 만들어 올릴 수 있으니, 그 가운데 하나가 공격자의 것이라면 [15장](/study/oauth/15-attacks)의 mix-up이 일어날 자리가 된다.

규격은 15장에서 배운 대로 막게 한다. AI 비서는 로그인을 시작할 때 어느 발급자로 보냈는지 적어 두고, 돌아온 주소에 `iss`가 있으면 코드를 쓰기 전에 둘을 [견줘야 한다](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization#authorization-response-validation). 받은 토큰도 섞어 쓰지 않는다. 새싹농장 인가 서버가 내준 토큰은 그 인가 서버를 쓰는 MCP 서버에만 보낸다.

## 3. 미리 등록할 수 없는 앱

그림의 7번을 지나며 건너뛴 것이 하나 있다. 인가 요청에는 `client_id`가 있어야 하는데, AI 비서는 그것을 어디서 얻었을까?

[5장](/study/oauth/05-roles-and-terms)에서 인가 서버는 모르는 앱에 토큰을 내주지 않는다고 했다. 그래서 수확일지를 만든 회사는 새싹농장에 찾아와 앱을 등록했다. 붙을 곳이 정해져 있었으니 할 수 있는 일이다. AI 비서를 만든 회사는 민지가 오늘 어떤 MCP 서버의 주소를 넣을지 알지 못한다. 새싹농장도 어떤 AI 프로그램이 찾아올지 알지 못한다. 서로 이름도 모르는 둘이 처음 만난 자리에서 바로 이어져야 한다.

### 그 자리에서 등록하는 방법

먼저 나온 답은 앱이 그 자리에서 스스로 등록하는 것이었다. [22장](/study/oauth/22-keycloak)에서 해 본 동적 클라이언트 등록(DCR)이다. 앱이 자기 이름과 돌아갈 주소를 인가 서버의 등록 주소로 보내면 `client_id`가 나온다. MCP도 처음 인가를 다룬 2025년 3월 판에서는 이것을 권했다.

써 보면 걸리는 것이 셋 있다. 첫째, 등록이 쌓인다. 민지와 준호와 소라가 저마다 컴퓨터에 AI 비서를 깔면, 깔린 곳마다 따로 등록한다. 실습에서 같은 앱을 세 번 등록하니 `client_id`도 셋이 나왔다. 인가 서버는 셋이 같은 앱인지, 그 가운데 이제 쓰지 않는 것이 있는지 알 수 없다.

둘째, 이름을 스스로 적어 낸다. 15장의 "새싹문서"처럼 남의 서비스로 보이는 이름을 적어도 그대로 등록된다. 셋째, 등록 주소를 아무에게나 열어 두어야 한다. 실습의 Keycloak은 이것을 막아 둔 채로 시작한다. 허락 없이 등록을 청하자 403과 함께 `Host not trusted.`가 돌아왔다.

### 앱의 주소를 이름으로 쓴다

다음에 나온 답은 방향을 뒤집는다. 앱이 인가 서버를 찾아가 등록하는 대신, 자기를 소개하는 문서를 자기 웹사이트에 올려 둔다. 그리고 그 문서의 주소를 `client_id`로 쓴다. 주소 모양의 이름을 받은 인가 서버는 그 주소를 열어 앱의 이름과 돌아갈 곳을 읽는다. 이 문서를 **CIMD**(Client ID Metadata Document)라고 한다.

![같은 앱의 등록이 셋으로 쌓이는 DCR과, 셋이 같은 주소를 대고 인가 서버가 그 문서를 읽는 CIMD의 비교](/images/study-oauth/28-dcr-cimd-light.png)
![같은 앱의 등록이 셋으로 쌓이는 DCR과, 셋이 같은 주소를 대고 인가 서버가 그 문서를 읽는 CIMD의 비교](/images/study-oauth/28-dcr-cimd-dark.png)

왼쪽에서는 같은 앱에 이름이 셋 생겼다. 오른쪽에서는 세 사람의 AI 비서가 모두 같은 주소를 이름으로 대고, 인가 서버에는 쌓이는 것이 없다. CIMD를 정하는 초안도 DCR의 어려움으로 [쌓인 등록을 관리하고 치우는 일](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-client-id-metadata-document-03#section-1)을 꼽는다.

실제로 쓰이는 문서를 하나 열어 보자. 코드 편집기인 VS Code가 MCP 서버에 붙을 때 [쓰는 문서](https://vscode.dev/oauth/client-metadata.json)에서 필요한 줄만 옮겼다(2026-12-22 확인).

```json
{
  "client_id": "https://vscode.dev/oauth/client-metadata.json",
  "client_name": "Visual Studio Code",
  "client_uri": "https://vscode.dev/product",
  "redirect_uris": [
    "http://127.0.0.1:33418/",
    "https://vscode.dev/redirect"
  ],
  "token_endpoint_auth_method": "none"
}
```

5장에서 본 수확일지의 등록 정보와 닮았다. 다른 것은 놓인 자리다. 등록 정보는 인가 서버의 데이터베이스에 있었고, 이 문서는 앱을 만든 쪽의 웹사이트에 있다. 그래서 인가 서버는 두 가지를 확인한다. 문서에 적힌 `client_id`가 문서를 연 주소와 글자까지 같은가, 그리고 요청에 실려 온 `redirect_uri`가 문서에 적힌 것 가운데 있는가.

누구나 열어 볼 수 있는 문서이므로 시크릿은 적지 못한다. `none`은 이 앱이 시크릿 없는 공개 클라이언트라는 뜻이다. 자기를 증명해야 하는 앱이라면 시크릿 대신 공개 키를 적어 두고, [8장](/study/oauth/08-client-credentials-device-flow)에서 본 서명한 JWT를 쓴다.

이름을 지어내기도 어려워졌다. `vscode.dev`에 문서를 올릴 수 있는 것은 그 도메인을 가진 쪽뿐이다. 그래서 초안은 동의 화면에 앱의 이름과 함께 [주소의 도메인을 보여 주라고](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-client-id-metadata-document-03#section-10.6) 권한다. 이름은 적어 낸 것이지만 도메인은 확인된 것이다.

### 남는 문제

도메인을 확인해도 막지 못하는 사칭이 있다. 위의 문서에는 돌아갈 곳으로 `127.0.0.1`이 적혀 있다. 이 주소는 저마다 자기 컴퓨터를 가리킨다. 그래서 민지의 컴퓨터에서 도는 다른 프로그램도 VS Code의 이름을 대고 코드를 받아 갈 수 있다. [18장](/study/oauth/18-mobile-app)에서 본, 처음부터 우리 앱인 척하는 앱과 같은 문제다. MCP 규격도 CIMD만으로는 [막지 못한다고](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#localhost-redirect-uri-risks) 적고, 어디로 돌아가는지를 동의 화면에 분명히 보이게 한다.

인가 서버에는 전에 없던 걱정도 생긴다. 남이 적어 준 주소를 서버가 직접 열게 된 것이다. 공격자가 `client_id`에 회사 안에서만 열리는 주소를 적으면, 인가 서버가 공격자 대신 그 주소에 요청을 보낸다. 서버를 시켜 서버만 닿을 수 있는 곳을 부르게 하는 이런 공격을 **SSRF**(Server-Side Request Forgery)라고 한다. 그래서 [초안](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-client-id-metadata-document-03#section-10.7)은 사설망처럼 특별한 용도로 떼어 둔 IP 주소를 열지 못하게 하고, 다른 주소로 넘기는 응답도 따라가지 못하게 했다. 우리 서버가 남이 준 주소를 열 때 무엇을 살펴야 하는지는 [보안 스터디 15장](/study/security/15-ssrf)에서 코드로 본다.

### 무엇을 고르나

CIMD는 아직 IETF의 초안이다. 2026년 11월 2일에 나온 [03판](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-client-id-metadata-document-03)이 가장 새것이고, 앞으로 바뀔 수 있다. MCP의 2026년 7월 판은 이 초안의 첫 판을 가리키며 지원하기를 권하고, DCR은 [폐기 예정으로 돌렸다](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration). 바로 없어지는 것은 아니고 적어도 열두 달은 규격에 남는다. 그사이 AI 프로그램은 이 순서로 고른다.

1. 그 인가 서버에 미리 등록해 둔 `client_id`가 있으면 그것을 쓴다.
2. 설정 문서에 `client_id_metadata_document_supported`가 `true`로 적혀 있으면 CIMD를 쓴다.
3. 그것이 없고 등록 주소인 `registration_endpoint`가 있으면 DCR을 쓴다.
4. 모두 안 되면 사용자에게 `client_id`를 넣어 달라고 한다.

지금 도는 서비스들은 이 목록의 곳곳에 흩어져 있다. 2026년 12월 22일에 설정 문서를 열어 보니 Sentry, Linear, Notion의 인가 서버는 CIMD와 DCR을 모두 받는다고 적었다. 깃허브의 설정 문서에는 둘 다 없고, DCR은 [지원하지 않는다고](https://github.com/github/github-mcp-server/blob/main/docs/host-integration.md) 따로 안내한다.

실습의 Keycloak 26.8.4에서는 CIMD가 시험 단계라 꺼져 있다. 등록하지 않은 주소를 `client_id`로 내니 "클라이언트를 찾을 수 없습니다."라는 화면이 나왔다. 2절의 토큰은 AI 비서의 주소를 `client_id`로 삼아 손으로 등록해 두고 받은 것이다.

소라라면 확인을 마친 AI 프로그램 몇 개만 먼저 등록해 받는 것으로 시작할 만하다. 찾아오는 앱이 늘어 CIMD를 켜게 되면, 누구의 문서든 읽어 주는 대신 받아들일 [도메인의 목록을 정해 둔다](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices#cimd-trust-policies).

## 4. 누가 누구를 대신하나

토큰을 받은 AI 비서가 "작업 기록 찾기" 도구를 부른다. MCP 서버는 토큰을 확인하고 일을 시작하는데, 정작 기록은 여기에 없다. 새싹농장 API에 있다. 이제 MCP 서버가 새싹농장 API를 부를 차례다. 무엇을 내밀어야 할까?

### 받은 토큰을 그대로 넘기면

손에 든 것은 AI 비서가 낸 토큰이다. 이것을 그대로 넘기면 어떻게 될까? 새싹농장 API 자리에 9장의 확인 코드를 놓고 넣어 보니 `Audience doesn't match`가 나왔다. `aud`에 MCP 서버만 적혀 있으니 제대로 거절한 것이다.

처음부터 `aud`에 둘을 다 적으면 통하기는 한다. 그 대신 16장에서 본, 하나가 새면 두 곳이 열리는 토큰이 된다. AI 비서가 MCP 서버를 건너뛰고 새싹농장 API를 직접 부를 수도 있다. 하루에 몇 번까지 부르게 할지, 어떤 도구만 내놓을지를 MCP 서버에 정해 두어도 소용이 없어진다. 새싹농장 API의 기록에는 AI 비서가 곧장 부른 것으로 남아, MCP 서버가 가운데 있었다는 사실도 사라진다.

그래서 MCP는 받은 토큰을 뒤의 API에 넘기는 일을 [금지한다](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#access-token-privilege-restriction). MCP 서버는 자기에게 나온 토큰만 받고, 뒤의 API에는 그 API에 쓰라고 따로 받은 토큰을 낸다.

### 토큰을 바꿔 부른다

필요한 것은 민지의 일로, MCP 서버가, 새싹농장 API에 쓰는 토큰이다. [20장](/study/oauth/20-spring-resource-server)에서 본 토큰 교환(Token Exchange)이 이런 토큰을 만들어 준다. MCP 서버가 받은 토큰을 인가 서버에 내면 뒤의 API에 쓸 새 토큰이 나오는 방법이고, [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693.html)이 정했다. 실습에서 보낸 요청이다. 읽기 쉽게 파라미터마다 줄을 나누고 인코딩을 풀었다.

```http
POST /realms/saessak/protocol/openid-connect/token HTTP/1.1
Host: localhost:8180
Content-Type: application/x-www-form-urlencoded

grant_type=urn:ietf:params:oauth:grant-type:token-exchange
&client_id=https://mcp.saessak.example
&client_secret=farm-mcp-secret
&subject_token=eyJhbGciOiJSUzI1NiIs…
&subject_token_type=urn:ietf:params:oauth:token-type:access_token
&scope=worklog.read
```

`subject_token`이 바꿀 토큰이다. MCP 서버는 자원 서버지만, 토큰을 달라고 하는 이 자리에서는 클라이언트다. 그래서 등록해 둔 이름과 시크릿으로 자기를 증명한다. 아무 앱이나 남의 토큰을 바꿀 수는 없다. 실습의 Keycloak은 토큰의 `aud`에 적힌 앱에만 교환을 받아 준다. 교환을 켜 둔 다른 앱으로 같은 요청을 보내 보아도 403과 함께 `Client is not within the token audience`가 왔다.

20장의 요청에는 새 토큰을 쓸 곳을 적는 `audience`가 있었는데 여기에는 없다. MCP 서버를 등록할 때, 이 앱이 받는 토큰의 `aud`에는 늘 새싹농장 API를 넣으라고 적어 두었기 때문이다. 부를 곳이 하나뿐이라 요청마다 밝히지 않아도 된다.

응답으로 온 새 토큰을 처음 것과 나란히 놓으면 이렇다.

| 클레임 | AI 비서가 낸 토큰 | MCP 서버가 바꾼 토큰 |
|---|---|---|
| `sub` | 민지 | 민지 |
| `azp` | AI 비서 | MCP 서버 |
| `aud` | MCP 서버 | 새싹농장 API |
| `scope` | `worklog.read` | `worklog.read` |
| `exp` | 1797906885 | 1797906885 |

민지의 일이라는 것은 그대로이고, 쓰는 쪽과 쓸 곳이 한 칸씩 옮겨 갔다. 만료 시각까지 같으니 바꿔 받는다고 수명이 늘지도 않는다. 두 토큰을 9장의 코드에 다시 넣어 보니 처음 것은 MCP 서버에서만, 새것은 새싹농장 API에서만 통했다.

### 사라진 이름

그런데 표를 다시 보면 빠진 이름이 있다. 새 토큰 어디에도 AI 비서가 없다. 새싹농장 API가 아는 것은 MCP 서버가 민지의 일로 왔다는 것까지다. 민지가 AI 프로그램을 둘 쓰고 있다면, 어느 쪽이 시킨 일인지 이 토큰으로는 가릴 수 없다. 1장의 네 번째 문제가 모양만 바꿔 돌아온 셈이다.

토큰 교환 규격은 이 이름을 적을 칸을 마련해 두었다. 실제로 움직인 쪽을 적는 `act` 클레임이다. 행위자를 뜻하는 actor에서 온 이름이다. 새 토큰에 이 칸까지 채운다면 이런 모양이 된다. 예시 값이다.

```json
{
  "sub": "c9b636b8-a628-4564-bc73-6e2af6a5f034",
  "aud": "farm-api",
  "scope": "worklog.read",
  "act": {
    "sub": "https://mcp.saessak.example",
    "act": {
      "sub": "https://assistant.example/oauth/client.json"
    }
  }
}
```

바깥의 `act`가 지금 토큰을 내미는 MCP 서버이고, 그 안의 `act`가 앞서 일을 시킨 AI 비서다. 거쳐 온 곳이 늘면 안쪽으로 한 겹씩 는다.

![민지가 시킨 일이 AI 비서와 MCP 서버를 지나 API에 닿을 때 토큰마다 적힌 이름과 act의 자리](/images/study-oauth/28-token-chain-light.png)
![민지가 시킨 일이 AI 비서와 MCP 서버를 지나 API에 닿을 때 토큰마다 적힌 이름과 act의 자리](/images/study-oauth/28-token-chain-dark.png)

주황색이 AI 비서의 이름이 있던 자리다. 바꾸면서 MCP 서버의 이름으로 덮였고, 보라색 칸이 있어야 AI 비서가 다시 보인다. 규격은 허락할지 말지를 정할 때는 가장 바깥의 `act`까지만 보고, 안쪽은 [기록으로만 쓰라고](https://www.rfc-editor.org/rfc/rfc8693.html#section-4.1) 정했다. 4장에서 배운 위임이 토큰에 드러난 모습이 이것이다. 맡긴 사람만 보이고 움직인 쪽이 가려진 토큰은 대행(impersonation)이라고 따로 부른다.

실습의 Keycloak은 아직 `act`를 채워 주지 않는다. 사용자의 허락을 받아 앱을 `act`에 적어 주는 기능이 26.8에 [미리 보기(preview)](https://www.keycloak.org/securing-apps/token-exchange)로 들어왔지만, 서버를 띄울 때 따로 켜야 한다. 눈여겨볼 것은 꺼져 있을 때의 답이다. MCP 서버가 자기 토큰을 `actor_token`이라는 파라미터로 함께 내며 교환을 청했더니, 오류 없이 `act`가 빠진 토큰이 나왔다. `resource` 때와 똑같다. 청했으니 들어 있으리라 여기지 말고 받은 토큰을 열어 본다. 이 기능은 [Keycloak 스터디 13장](/study/keycloak/13-token-exchange)에서 더 다룬다.

적는 방법은 지금도 다듬어지고 있다. IETF의 OAuth 작업 그룹은 사용자를 대신하는 자동화 에이전트의 인가를 [할 일에 넣었다](https://datatracker.ietf.org/wg/oauth/about/). `act`에 에이전트를 어떻게 적을지 정하는 [초안](https://datatracker.ietf.org/doc/draft-ietf-oauth-actor-profile/)은 2026년 12월 18일에 첫 판이 나왔다.

### 지금 남길 수 있는 기록

`act`가 없어도 이름을 잃지 않는 방법이 있다. 토큰을 바꿔 줄 때 인가 서버는 두 토큰을 모두 보므로, 거기에는 셋이 다 남는다. 실습에서 이벤트 저장을 켜 두고 꺼낸 교환 기록이다. 필요한 항목만 옮겼다.

```text
type="TOKEN_EXCHANGE", clientId="https://mcp.saessak.example", username="minji",
subject_token_client_id="https://assistant.example/oauth/client.json",
audience="farm-api", token_id="ntrtte:001b7d4c-ff16-7265-ad32-b5cf2f5a2ff5"
```

민지, AI 비서, MCP 서버가 한 기록에 모였다. `token_id`는 새로 내준 토큰의 `jti`다. 새싹농장 API가 [25장](/study/oauth/25-observability)에서처럼 요청마다 `jti`를 적어 두면, 수상한 요청에서 이 기록을 찾아 AI 비서까지 거슬러 올라갈 수 있다. MCP 서버도 도구를 부를 때마다 받은 토큰의 `sub`와 `azp`를 남긴다. 거기에는 AI 비서의 이름이 그대로 있다.

바꾼 토큰을 기억해 두고 다시 쓸 생각이라면 받은 토큰마다 따로 기억한다. 20장의 Spring처럼 사용자마다 하나만 두면, 민지의 AI 비서가 둘일 때 한쪽의 허락으로 바꾼 토큰이 다른 쪽의 일에 쓰인다.

::: details 직접 해 보려면
이 실습은 스코프에 붙은 설정까지 바꾼다. 다른 장의 실습과 섞이지 않게 Realm을 하나 더 만들어 쓴다. `realm.py`, `login.py`와 같은 폴더에 `agent.py`를 만든다.

```python
import sys
from realm import admin_token, call

REALM = f"/admin/realms/{sys.argv[1]}"
AGENT = "https://assistant.example/oauth/client.json"
MCP = "https://mcp.saessak.example"
FARM = ["fields.read", "fields.write", "worklog.read"]
token = admin_token()


def audience(target):  # 토큰의 aud에 target을 넣는다
    return [{"name": "audience", "protocol": "openid-connect", "protocolMapper": "oidc-audience-mapper",
             "config": {"included.client.audience": target, "access.token.claim": "true"}}]


# 스코프마다 붙어 있던 farm-api를 떼고, 쓸 곳을 앱마다 정한다
for scope in call("GET", f"{REALM}/client-scopes", token=token):
    if scope["name"] in FARM:
        for mapper in scope["protocolMappers"]:
            call("DELETE", f"{REALM}/client-scopes/{scope['id']}/protocol-mappers/models/{mapper['id']}", token=token)

# MCP 서버가 바꿔 받을 토큰의 쓸 곳은 늘 붙는 스코프(기본 스코프)에 담는다. 까닭은 5절에 있다
call("POST", f"{REALM}/client-scopes", {
    "name": "to-farm-api", "protocol": "openid-connect", "protocolMappers": audience("farm-api"),
    "attributes": {"include.in.token.scope": "false", "display.on.consent.screen": "false"}}, token)

common = {"fullScopeAllowed": False, "optionalClientScopes": FARM}
call("POST", f"{REALM}/clients", common | {
    "clientId": MCP, "name": "새싹농장 MCP 서버", "secret": "farm-mcp-secret",
    "standardFlowEnabled": False, "defaultClientScopes": ["basic", "to-farm-api"],
    "attributes": {"standard.token.exchange.enabled": "true"}}, token)
call("POST", f"{REALM}/clients", common | {
    "clientId": AGENT, "name": "AI 비서", "publicClient": True, "consentRequired": True,
    "redirectUris": ["https://assistant.example/callback"], "defaultClientScopes": ["basic"],
    "protocolMappers": audience(MCP), "attributes": {"pkce.code.challenge.method": "S256"}}, token)
call("PUT", REALM, {"eventsEnabled": True}, token)
```

AI 비서로 로그인해 토큰을 받고, MCP 서버의 이름으로 바꾼다.

```bash
python3 realm.py saessak-agent
python3 agent.py saessak-agent

TOKEN=$(python3 login.py saessak-agent https://assistant.example/oauth/client.json minji \
  --redirect https://assistant.example/callback --scope worklog.read --quiet \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['access_token'])")

curl -s http://localhost:8180/realms/saessak-agent/protocol/openid-connect/token \
  -d grant_type=urn:ietf:params:oauth:grant-type:token-exchange \
  -d client_id=https://mcp.saessak.example -d client_secret=farm-mcp-secret \
  -d subject_token_type=urn:ietf:params:oauth:token-type:access_token \
  -d subject_token=$TOKEN -d scope=worklog.read
```

응답의 `access_token`을 [12장](/study/oauth/12-jwt)에서처럼 풀면 위의 표와 같은 모양이 나온다. 교환 기록은 관리자 토큰으로 꺼낸다.

```bash
curl -s "http://localhost:8180/admin/realms/saessak-agent/events?type=TOKEN_EXCHANGE" \
  -H "Authorization: Bearer $(python3 realm.py --token)"
```

다 해 보았으면 `python3 realm.py saessak-agent --delete`로 지운다.
:::

## 5. 덜 맡기기

이제 누가 누구를 대신하는지는 보인다. 남은 물음은 얼마나 맡기느냐다.

AI 비서는 일정을 짜면서 작업 기록과 날씨, 때로는 메일까지 읽는다. 그 글 속에 AI 비서에게 하는 말처럼 꾸민 지시가 섞여 있으면, AI 비서는 그것을 민지의 부탁으로 여기고 따를 수 있다. 읽을거리에 지시를 숨겨 에이전트를 움직이는 이런 공격을 **프롬프트 인젝션**(prompt injection)이라고 한다. OWASP는 이것을 빈틈없이 막는 방법이 [있는지 분명하지 않다고](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) 적는다. 이때 AI 비서가 내미는 토큰은 진짜이고 민지가 허락한 것이라서, 인가 서버도 API도 이상한 점을 찾지 못한다. 그래서 답은 권한 쪽에 있다. 에이전트는 속을 수 있으므로, 속아도 큰일이 나지 않을 만큼만 맡긴다. 지시가 어디로 숨어들고 무엇을 떼어 놓아야 하는지는 [보안 스터디 21장](/study/security/21-prompt-injection)이 다룬다.

### 작게 열고, 모자라면 그때 묻는다

새싹농장 MCP 서버는 2절의 401에 `worklog.read` 하나만 적었다. AI 비서는 거기 적힌 만큼만 청하게 되어 있어서, 처음의 동의 화면에는 "작업 기록 보기" 한 줄만 나온다. 일정을 짜는 데는 이것으로 충분하다. 밭을 고치는 `fields.write`는 안내 문서에도 적지 않았다.

며칠 뒤 민지가 "3번 밭 작물을 배추로 바꿔 줘"라고 한다. 이번에는 토큰의 스코프가 모자란다. MCP 서버는 403으로 돌려보내며 무엇이 더 있어야 하는지 알려 준다. 예시 값이다.

```http
HTTP/1.1 403 Forbidden
WWW-Authenticate: Bearer error="insufficient_scope", scope="fields.write",
  resource_metadata="https://mcp.saessak.example/.well-known/oauth-protected-resource"
```

[26장](/study/oauth/26-passkey)에서 본 401은 더 센 로그인을 받아 오라는 말이었고, 이 403은 더 넓은 허락을 받아 오라는 말이다. AI 비서는 갖고 있던 스코프에 `fields.write`를 더해 인가 요청을 다시 보낸다. 실습에서 그렇게 해 보니 동의 화면에는 새로 더한 "밭 정보 고치기"만 적혀 있었다. 4장의 원칙대로, 민지는 무엇 때문에 묻는지 아는 순간에 허락하게 된다. 허락을 받고도 같은 403이 되풀이되면 AI 비서는 몇 번만 해 보고 [그만둔다](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization#step-up-authorization-flow).

### 뒤에서 넓어지지 않게 한다

좁게 받은 허락이 뒤에서 넓어지는 자리가 있다. 4절의 토큰 교환이다. 민지는 AI 비서에게 `worklog.read`만 허락했다. 그런데 실습에서 MCP 서버가 `scope`를 `fields.write`로 바꿔 교환을 청하자, 200과 함께 밭을 고칠 수 있는 토큰이 나왔다. MCP 서버라는 앱에 그 스코프를 열어 두었으니 Keycloak은 내줘도 된다고 본 것이다. 민지가 동의 화면에서 읽은 말은 여기까지 따라오지 않았다.

그래서 두 가지를 함께 해 둔다. 하나는 지금 내놓은 도구가 쓰는 스코프만 MCP 서버에 열어 두는 것이다. 다른 하나는 교환이 처음 토큰의 스코프를 넘지 못하게 인가 서버에 규칙을 거는 것이다. Keycloak에는 앱이 지킬 규칙을 모아 거는 클라이언트 정책이 있고, 거기에 `downscope-assertion-grant-enforcer`를 넣으면 된다([Keycloak 스터디 13장](/study/keycloak/13-token-exchange)). 뒤의 API에 쓸 스코프가 처음 토큰에도 들어 있어야 하는 규칙인데, 여기서는 둘 다 `worklog.read`라서 걸릴 것이 없다. 걸고 나서 `fields.write`를 다시 청하니 이렇게 거절했다.

```json
{
  "error": "invalid_scope",
  "error_description": "Scopes [fields.write] not present in the initial access token [worklog.read]"
}
```

이 규칙을 걸 때 하나만 조심한다. `aud`에 새싹농장 API를 넣으라는 4절의 설정을 어디에 적어 두었느냐다. MCP 서버라는 앱에 직접 적었다면, Keycloak은 넘친 스코프를 걷어 내면서 이 설정까지 함께 걷어 낸다. 그렇게 등록하고 시험해 보니 `worklog.read`로 제대로 바꾼 토큰에도 `aud`가 없어서 새싹농장 API가 거절했다.

이 설정은 스코프에 적어 앱에 붙이면 남는다. 앱이 청하지 않아도 늘 붙는 스코프를 하나 만들어 거기에 적고, 토큰의 `scope`에는 그 이름이 나오지 않게 해 둔다. 이름이 나오면 Keycloak은 이것도 넘친 스코프로 보고 걷어 낸다. 이렇게 늘 붙는 스코프를 Keycloak에서는 기본 스코프라고 부르고, 4절의 접은 글에 있는 `to-farm-api`가 그것이다.

### 짧게 맡기고 따로 끊는다

기한을 줄이는 것도 덜 맡기는 방법이다. 이번 주 일정을 짜는 일은 몇 분이면 끝난다. 이런 일에는 리프레시 토큰을 주지 않아도 된다. 5분이 지나면 맡긴 것이 저절로 사라지고, 다음 주에 또 시키면 그때 토큰을 새로 받는다.

민지가 자는 동안에도 할 일이 있는 에이전트라면 리프레시 토큰이 필요하다. 그런데 컴퓨터에 깔린 AI 비서는 시크릿을 지킬 수 없는 공개 클라이언트다. 16장에서 본 대로 이런 앱의 리프레시 토큰은 쓸 때마다 교체하거나 열쇠에 묶어야 하고, MCP는 그 가운데 [교체를 요구한다](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations#token-theft).

끊을 때는 4장의 계정 화면에서 AI 비서 하나만 지우면 된다. 실습에서 해 보니 AI 비서는 토큰을 갱신하지 못했고, MCP 서버도 그 토큰을 더는 바꾸지 못했다. 이미 바꿔 받은 토큰은 달랐다. MCP 서버의 이름으로 나온 토큰이라, 인가 서버에 물어봐도 아직 살아 있다고 답했다. 이 틈을 닫는 것도 짧은 수명이다. 길어야 5분이면 닫힌다.

### 되돌릴 수 없는 일은 사람이 끝낸다

아무리 좁히고 줄여도 끝까지 맡기면 안 되는 일이 있다. 3년 치 기록을 지우는 것처럼 되돌릴 수 없는 일이다. 앞의 OWASP 문서도 위험이 큰 일은 [사람이 승인하게 하라고](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) 권한다. 그러니 기록을 지우는 도구는 실제로 지우지 않고, 지우겠다는 요청을 만드는 데서 멈추게 한다. 요청이 들어오면 새싹농장이 민지에게 알린다. 민지가 새싹농장의 화면에서 무엇이 지워지는지 보고 승인해야 그때 지운다.

승인 화면은 반드시 새싹농장의 것이어야 한다. AI 비서가 "지울까요?"라고 묻는 것은 안전장치가 되지 못한다. 속은 AI 비서는 묻지 않을 수도 있고, 실제로 지우는 것과 다른 말로 물을 수도 있다. 4장에서 동의 화면을 앱이 아니라 인가 서버가 그린 것과 같은 까닭이다.

승인하는 사람이 정말 민지인지도 확실히 하고 싶다면 26장의 단계 올리기를 승인 앞에 둔다. 8장에 나온 CIBA로 승인 요청을 민지의 휴대폰에 보내거나, [27장](/study/oauth/27-par-rar-fapi)의 `authorization_details`로 무엇을 승인하는지 적을 수도 있다.

## 6. 새싹농장 API를 에이전트에게 열 때의 점검표

소라가 MCP 서버를 열기 전에 확인할 것을 모았다. 오른쪽 칸에는 까닭을 설명한 곳을 적었다. [29장](/study/oauth/29-capstone)에서 새싹농장 전체를 설계할 때 이 표를 다시 꺼낸다.

### 앱을 받아들일 때

누가 붙을 수 있고 처음에 무엇을 맡는지부터 정한다.

| 확인할 것 | 빠지면 생기는 일 | 근거 |
|---|---|---|
| 키나 비밀번호를 붙여 넣게 하지 않는가 | 네 문제가 되살아난다 | 1절, [1장](/study/oauth/01-password-sharing-era) |
| 인가 코드 흐름과 PKCE만 받는가 | 샌 코드로 토큰을 받아 간다 | [7장](/study/oauth/07-pkce), [10장](/study/oauth/10-oauth21) |
| 미리 모르는 앱을 어디까지 받을지 정했는가 | 이름만 댄 앱이 붙는다 | 3절, [5장](/study/oauth/05-roles-and-terms) |
| 동의 화면에 도메인과 돌아갈 곳이 보이는가 | 흉내 낸 앱에 허락한다 | 3절, [15장](/study/oauth/15-attacks) |
| 처음에는 보는 스코프만 청하게 하는가 | 속았을 때 잃는 것이 크다 | 5절, [4장](/study/oauth/04-what-oauth-solves) |
| 리프레시 토큰을 교체하거나 열쇠에 묶는가 | 훔친 토큰이 오래 쓰인다 | 5절, [16장](/study/oauth/16-token-protection) |

### MCP 서버와 API

요청이 지나가는 두 서버에서 볼 것이다. 셋째 줄은 두 서버에 모두 해당한다.

| 확인할 것 | 빠지면 생기는 일 | 근거 |
|---|---|---|
| 401에 자원 서버 메타데이터의 주소가 있는가 | 로그인할 곳을 찾지 못한다 | 2절, [20장](/study/oauth/20-spring-resource-server) |
| `aud`에 MCP 서버 하나만 적히는가 | 샌 토큰이 다른 곳에도 통한다 | 2절, [16장](/study/oauth/16-token-protection) |
| 토큰에서 여섯 가지를 모두 확인하는가 | 남의 토큰과 자료가 통한다 | [9장](/study/oauth/09-token-lifecycle), [20장](/study/oauth/20-spring-resource-server) |
| 받은 토큰을 넘기지 않고 바꿔 부르는가 | 제한과 기록을 건너뛴다 | 4절, [20장](/study/oauth/20-spring-resource-server) |
| 토큰을 바꿀 때 스코프가 넓어지지 않는가 | 허락하지 않은 일을 한다 | 5절, [4장](/study/oauth/04-what-oauth-solves) |

### 사람과 기록

나머지 셋은 일이 잘못됐을 때 막고, 찾고, 끊을 수 있는지를 묻는다.

| 확인할 것 | 빠지면 생기는 일 | 근거 |
|---|---|---|
| 되돌릴 수 없는 일을 우리 화면에서 승인받는가 | 속은 에이전트가 끝까지 해 버린다 | 5절, [26장](/study/oauth/26-passkey) |
| 기록에 사용자와 에이전트가 함께 남는가 | 누가 시킨 일인지 모른다 | 4절, [25장](/study/oauth/25-observability) |
| 에이전트 하나만 골라 끊을 수 있는가 | 하나를 끊으려다 모두 끊는다 | 5절, [4장](/study/oauth/04-what-oauth-solves) |

### 다시 월요일 아침

표를 다 채운 새싹농장에 민지의 AI 비서가 다시 찾아온다. 이번에는 키를 달라는 빈칸 대신 새싹농장의 로그인 화면이 열린다. 민지가 로그인하고 "작업 기록 보기"를 허락하자 AI 비서가 지난주의 기록을 읽고 일정을 짠다. 1장의 네 문제를 여기에 대 보자.

| 키를 통째로 주면 | 이 장의 방법으로 맡기면 |
|---|---|
| 새어 나간다 | 토큰이 새도 길어야 5분, MCP 서버에서만 통한다 |
| 전부 할 수 있다 | 작업 기록을 보는 일만 할 수 있다 |
| 하나만 끊을 수 없다 | AI 비서의 연결만 끊는다 |
| 누가 했는지 모른다 | 민지와 AI 비서가 함께 기록에 남는다 |

상대가 정해진 대로 움직이는 앱에서 스스로 판단하는 에이전트로 바뀌었는데도 답은 4장의 것과 다르지 않다. 통째로 넘기지 않고, 필요한 만큼만, 기한을 정해 맡긴다. 달라진 것은 하나다. 맡은 쪽이 틀리거나 속을 수 있다고 처음부터 셈에 넣는다.

::: tip 핵심 정리
- 에이전트에게 키나 토큰을 통째로 주면 1장의 네 문제가 되살아난다. 할 일을 스스로 정하는 상대라서, 할 수 있는 일을 좁혀 두는 것이 더 중요해진다.
- MCP 서버는 자원 서버, AI 프로그램은 클라이언트다. 401이 알려 준 자원 서버 메타데이터에서 인가 서버를 찾고, 그다음은 인가 코드 흐름과 PKCE다.
- 서로 모르는 앱과 서버는 CIMD로 이어진다. 앱의 소개 문서가 놓인 주소가 `client_id`가 된다. 아직 초안이고, DCR은 MCP에서 폐기 예정이다.
- MCP 서버는 받은 토큰을 넘기지 않고 토큰 교환으로 바꾼다. 누가 대신했는지는 `act`에 적는데, 인가 서버가 지원하지 않으면 교환 기록에 남긴다.
- 에이전트는 속을 수 있으므로 속아도 큰일이 나지 않을 만큼만 맡긴다. 작은 스코프, 짧은 수명, 우리 화면에서 받는 승인이 그 방법이다.
:::

## 다음 챕터

[29장](/study/oauth/29-capstone)에서는 웹과 휴대폰 앱, 트랙터 단말기, 수확일지에 AI 비서까지 더해, 새싹농장의 로그인을 처음부터 끝까지 설계한다.
