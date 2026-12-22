---
title: "SAML 앱 연결하기"
description: "SAML로만 로그인을 받는 회계 프로그램을 Keycloak에 붙인다. 서로 알려 줄 값, 실제로 오가는 응답, 속성과 역할을 넘기는 법, 막혔을 때 보는 순서를 차례로 다룬다."
date: 2026-12-22
tags: [Keycloak, SAML, SSO]
prev: /study/keycloak/11-authorization-services
next: /study/keycloak/13-token-exchange
---

# SAML 앱 연결하기

::: info 학습 목표
- SAML 앱을 등록할 때 앱과 Keycloak이 서로에게 알려 줘야 할 값을 고를 수 있다.
- SAML 응답을 펼쳐 놓고 앱이 확인해야 할 칸을 짚을 수 있다.
- 역할 설정과 매퍼를 바꿔 앱이 원하는 모양으로 속성을 넘길 수 있다.
- 로그인이 막혔을 때 어느 쪽 화면에서 멈췄는지 보고 원인을 좁힐 수 있다.
:::

::: tip 시작하기 전에
앱마다 있는 전용 스코프와 `Full scope allowed`는 [8장](/study/keycloak/08-roles-groups)에, 매퍼는 [9장](/study/keycloak/09-client-scope-mapper)에 있다. SAML이 왜 생겼고 OIDC와 무엇이 다른지는 [OAuth 스터디 24장](/study/oauth/24-saml-federation)이 맡는다.
:::

새싹농장이 회계 프로그램을 샀다. 소라가 관리자 화면에서 로그인 설정을 열어 보니 고를 수 있는 방식은 SAML 하나뿐이었다. 그 아래에는 `IdP Entity ID`, `SSO URL`, `X.509 Certificate`라는 빈칸이 셋 있었다. 지금까지 앱을 붙일 때 쓰던 `client_id`와 시크릿은 어디에도 없다.

그렇다고 로그인 서버를 하나 더 띄워야 하는 것은 아니다. Keycloak은 OIDC와 SAML을 모두 할 줄 안다. 사용자도, 로그인 화면도, 한 번 로그인하면 이어지는 세션도 그대로 쓰고 앱과 주고받는 말만 달라진다. 그래서 새로 익힐 것은 두 가지다. 저 빈칸에 무엇을 적어야 하는지, 그리고 막혔을 때 오간 말을 어떻게 들여다보는지다.

## 1. SAML 로그인 한 번 따라가기

소라가 회계 프로그램에서 로그인을 누르면 무슨 일이 생기는지 끝까지 따라가 보자. 회계 프로그램은 이 사람이 누구인지 확인해 달라는 요청을 XML로 적어 브라우저에 들려 보낸다. Keycloak은 요청을 읽고, 늘 쓰던 로그인 화면으로 소라를 확인한다. 확인이 끝나면 소라가 맞다는 확인서를 XML로 쓰고 서명한 다음, HTML 폼에 담아 브라우저에 돌려준다. 이 폼에는 화면이 뜨자마자 스스로 제출하는 스크립트가 붙어 있다. 그래서 소라가 아무것도 누르지 않아도 확인서는 회계 프로그램으로 넘어간다. 회계 프로그램은 서명을 확인하고 소라를 들여보낸다.

![회계 프로그램이 브라우저를 거쳐 Keycloak에 확인을 요청하고, 서명한 응답이 브라우저를 거쳐 돌아오는 순서](/images/study-keycloak/12-saml-flow-light.png)
![회계 프로그램이 브라우저를 거쳐 Keycloak에 확인을 요청하고, 서명한 응답이 브라우저를 거쳐 돌아오는 순서](/images/study-keycloak/12-saml-flow-dark.png)

등장한 둘을 SAML에서는 다른 이름으로 부른다. 로그인을 맡기는 회계 프로그램이 **SP**(Service Provider)이고, 맡아서 확인해 주는 Keycloak이 **IdP**(Identity Provider)다. OIDC에서 클라이언트와 인가 서버라고 부르던 자리에 그대로 앉는다.

5번에서 돌아온 확인서는 **어서션**(Assertion)이라고 한다. 누구인지, 어느 앱에 주는 것인지, 언제까지 쓸 수 있는지가 적혀 있으니 ID 토큰과 하는 일이 같다. 6번에서 브라우저가 폼을 제출하는 주소는 **ACS**(Assertion Consumer Service)다. OIDC의 redirect URI에 해당한다.

그런데 OIDC에 있던 단계 하나가 보이지 않는다. 앱이 코드를 들고 가서 서버끼리 토큰으로 바꾸는 단계다. 그림의 SAML 로그인에서는 확인서가 통째로 브라우저를 거쳐 건너가고, 회계 프로그램과 Keycloak은 서로에게 한 번도 접속하지 않는다. 회사 안에서만 열리는 프로그램도 문제없이 붙일 수 있는 까닭이다. 대신 회계 프로그램이 이 확인서를 믿을 근거는 서명뿐이다. SAML 설정의 대부분이 누구의 서명을 믿을지와 어디로 보낼지를 맞추는 일인 것도 여기서 나온다.

## 2. Keycloak을 SAML IdP로

두 서버가 서로 접속하지 않으니 상대가 누구인지 그때그때 물어볼 수도 없다. 그래서 사람이 양쪽에 상대의 정보를 미리 적어 둔다. 적을 것은 세 가지이고 방향만 반대다.

| 적을 것 | 회계 프로그램이 알려 준다 | Keycloak이 알려 준다 |
|---|---|---|
| 이름(Entity ID) | 회계 프로그램의 이름 | Realm의 주소 |
| 주소 | 응답을 받을 곳(ACS) | 요청을 받을 곳 |
| 인증서 | 요청의 서명을 확인할 것 | 응답의 서명을 확인할 것 |

**Entity ID**는 상대를 가리키는 이름이다. 보통 주소처럼 생긴 글자를 쓰지만 실제로 열리는 주소가 아니어도 되고, 양쪽에 글자까지 똑같이 적혀 있기만 하면 된다. 회계 프로그램의 설명서에는 `https://accounting.saessak.example/saml/metadata`라고 적혀 있었다.

### 회계 프로그램을 등록한다

`Clients`에서 `Create client`를 누르고 `Client type`을 `SAML`로 바꾼다. Keycloak은 요청에 적힌 이름으로 클라이언트를 찾으므로, `Client ID`에는 회계 프로그램의 Entity ID를 그대로 적는다. 다음 화면에서는 세 칸을 채운다. 실습에서는 회계 프로그램 대신 내 컴퓨터의 8092번 포트를 ACS로 쓴다.

![SAML 클라이언트를 만드는 둘째 화면에서 응답을 받을 주소 두 칸과 IdP가 먼저 시작하는 주소의 이름을 채운 모습](/images/study-keycloak/12-create-client-light.png)
![SAML 클라이언트를 만드는 둘째 화면에서 응답을 받을 주소 두 칸과 IdP가 먼저 시작하는 주소의 이름을 채운 모습](/images/study-keycloak/12-create-client-dark.png)

ACS 주소를 두 번 적은 것은 두 칸의 쓰임이 달라서다. 앱은 응답을 받을 주소를 요청에 적어 보낼 수 있다. Keycloak은 그 주소가 `Valid redirect URIs`에 있는지 보고, 없으면 거절한다. 앱이 주소를 적지 않고 보냈다면 `Master SAML Processing URL`로 응답을 보낸다. 앞의 것은 허락한 주소의 목록이고 뒤의 것은 기본 주소다. `IDP-Initiated SSO URL name`은 응답을 쉽게 받아 보려고 실습에서만 채운다. 까닭은 3절에 있다.

저장하고 나면 `Keys` 탭에 들른다. `Client signature required`가 처음부터 켜져 있다. 회계 프로그램이 서명한 요청만 받겠다는 뜻인데, 확인에 쓸 인증서 자리에는 Keycloak이 임시로 만든 것이 들어 있다. `Import key`로 회계 프로그램이 준 인증서를 넣는다. 이 일을 빠뜨리면 첫 로그인이 Keycloak의 오류 화면에서 끝난다. 3절의 실습은 앱의 요청 없이 시작하므로 인증서가 없어도 된다.

요청에 서명하는 기능이 없는 제품이라면 이 스위치를 끈다. 누가 요청을 흉내 내더라도 응답은 등록해 둔 주소로만 가므로 확인서가 남에게 새지는 않는다. `Valid redirect URIs`에 별표를 쓰지 않았을 때의 이야기다. 나머지 칸의 뜻은 [공식 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#_client-saml-configuration)에서 찾아본다.

::: details 같은 일을 Admin API로
[2장](/study/keycloak/02-quickstart)에서 쓴 `realm.py`가 있는 폴더에서 돌린다. `adminUrl`이 콘솔의 `Master SAML Processing URL`이다. 적지 않은 값은 콘솔로 만들 때와 같은 기본값으로 채워진다.

```bash
TOKEN=$(python3 realm.py --token)
curl -X POST http://localhost:8180/admin/realms/saessak/clients \
  -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -d '{
    "clientId": "https://accounting.saessak.example/saml/metadata",
    "name": "회계 프로그램",
    "protocol": "saml",
    "redirectUris": ["http://localhost:8092/saml/acs"],
    "adminUrl": "http://localhost:8092/saml/acs",
    "attributes": { "saml_idp_initiated_sso_url_name": "accounting" }
  }'
```
:::

### 회계 프로그램에 Keycloak을 알린다

이제 회계 프로그램의 빈칸을 채울 차례다. 값을 하나씩 옮겨 적다 보면 글자 하나가 틀리기 쉬워서, SAML에는 이름과 주소와 인증서를 한 파일에 적어 건네는 약속이 있다. 이 XML을 **메타데이터**(metadata)라고 한다. Keycloak은 Realm마다 정해진 주소에서 내준다.

```bash
curl http://localhost:8180/realms/saessak/protocol/saml/descriptor
```

필요한 곳만 남기면 이렇게 생겼다.

```xml
<md:EntityDescriptor entityID="http://localhost:8180/realms/saessak">
  <md:IDPSSODescriptor WantAuthnRequestsSigned="true">
    <md:KeyDescriptor use="signing">
      … <ds:X509Certificate>MIICpzCCAY8CBgGi…</ds:X509Certificate> …
    </md:KeyDescriptor>
    <md:SingleSignOnService
        Binding="urn:oasis:names:tc:SAML:2.0:bindings:HTTP-POST"
        Location="http://localhost:8180/realms/saessak/protocol/saml"/>
  </md:IDPSSODescriptor>
</md:EntityDescriptor>
```

회계 프로그램의 세 빈칸이 모두 여기 있다. `IdP Entity ID`에는 `entityID`를, `SSO URL`에는 `Location`을, `X.509 Certificate`에는 인증서를 옮긴다. `Binding`은 요청을 실어 나르는 방법이다. 폼에 담으면 `HTTP-POST`, 주소에 실으면 `HTTP-Redirect`이고, 어느 쪽이든 받는 `Location`은 같다. 메타데이터의 주소를 통째로 받는 칸이 있는 제품이라면 그쪽이 낫다. 나중에 Keycloak의 인증서가 바뀌어도 다시 읽어 갈 수 있기 때문이다. 이 주소로 가는 링크는 콘솔의 `Realm settings`에서 `General` 탭 맨 아래 `Endpoints`에도 있다.

거꾸로 회계 프로그램이 메타데이터 파일을 준다면 등록도 파일로 끝낼 수 있다. `Clients` 화면의 `Import client`에 올리면 이름과 ACS 주소와 인증서가 한꺼번에 채워진다.

## 3. 오가는 메시지 들여다보기

회계 프로그램이 아직 설치되지 않았어도 Keycloak이 보내는 응답은 미리 볼 수 있다. ACS 자리에, 받은 것을 그대로 보여 주는 작은 서버를 세워 두면 된다.

::: details 응답을 받아 보여 주는 서버 (acs.py)
```python
"""회계 프로그램 대신 SAML 응답을 받아 그대로 보여 준다. 서명을 확인하지 않는 실습용이다."""
import base64
import html
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs
from xml.dom import minidom


class Acs(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"])).decode()
        xml = base64.b64decode(parse_qs(body)["SAMLResponse"][0])
        pretty = minidom.parseString(xml).toprettyxml(indent="  ")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()
        self.wfile.write(f"<pre>{html.escape(pretty)}</pre>".encode())


HTTPServer(("localhost", 8092), Acs).serve_forever()
```
:::

`python3 acs.py`로 띄운 다음 브라우저에서 아래 주소를 연다. 끝의 `accounting`이 2절에서 `IDP-Initiated SSO URL name`에 적은 이름이다.

```text
http://localhost:8180/realms/saessak/protocol/saml/clients/accounting
```

소라로 로그인하면 브라우저가 곧바로 8092번 포트로 넘어가면서 응답이 나타난다. 네임스페이스 선언, 서명의 세부, 속성은 줄였다.

```xml
<samlp:Response ID="ID_da1a51c9-…" IssueInstant="2026-12-22T01:40:02.760Z"
                Destination="http://localhost:8092/saml/acs">
  <saml:Issuer>http://localhost:8180/realms/saessak</saml:Issuer>
  <dsig:Signature>
    <dsig:SignedInfo>
      … <dsig:Reference URI="#ID_da1a51c9-…">…</dsig:Reference>
    </dsig:SignedInfo>
    <dsig:SignatureValue>Z35dDdX/7r/9u6bZ…</dsig:SignatureValue>
  </dsig:Signature>
  <samlp:Status>
    <samlp:StatusCode Value="urn:oasis:names:tc:SAML:2.0:status:Success"/>
  </samlp:Status>
  <saml:Assertion ID="ID_3ca17eed-…" IssueInstant="2026-12-22T01:40:02.760Z">
    <saml:Issuer>http://localhost:8180/realms/saessak</saml:Issuer>
    <saml:Subject>
      <saml:NameID Format="urn:oasis:names:tc:SAML:1.1:nameid-format:unspecified">sora</saml:NameID>
      <saml:SubjectConfirmation Method="urn:oasis:names:tc:SAML:2.0:cm:bearer">
        <saml:SubjectConfirmationData Recipient="http://localhost:8092/saml/acs"
                                      NotOnOrAfter="2026-12-22T01:45:00.760Z"/>
      </saml:SubjectConfirmation>
    </saml:Subject>
    <saml:Conditions NotBefore="2026-12-22T01:40:00.760Z"
                     NotOnOrAfter="2026-12-22T01:41:00.760Z">
      <saml:AudienceRestriction>
        <saml:Audience>https://accounting.saessak.example/saml/metadata</saml:Audience>
      </saml:AudienceRestriction>
    </saml:Conditions>
    <saml:AuthnStatement AuthnInstant="2026-12-22T01:40:02.760Z">…</saml:AuthnStatement>
    <saml:AttributeStatement>…</saml:AttributeStatement>
  </saml:Assertion>
</samlp:Response>
```

길어 보여도 봉투 하나에 확인서 한 장이 든 모양이다.

![SAML 응답의 봉투 안에 확인서가 들어 있고, 확인서가 네 부분으로 나뉘어 저마다 질문 하나에 답하는 모습](/images/study-keycloak/12-response-structure-light.png)
![SAML 응답의 봉투 안에 확인서가 들어 있고, 확인서가 네 부분으로 나뉘어 저마다 질문 하나에 답하는 모습](/images/study-keycloak/12-response-structure-dark.png)

봉투인 `Response`에는 어디로 보내는지와 로그인에 성공했는지가 적혀 있다. 안에 든 `Assertion`이 1절에서 말한 어서션이고, 네 부분이 저마다 질문 하나에 답한다. `Subject`는 이 사람이 `sora`라고 말하고, `Conditions`는 회계 프로그램만 1분 동안 쓸 수 있다고 못 박는다. 더 알려 줄 것이 담기는 `AttributeStatement`는 4절에서 펼쳐 본다.

### 앱이 확인해야 하는 것

이 XML은 사용자의 브라우저를 거쳐 왔다. 도중에 누가 고쳤을 수도 있고, 다른 앱 앞으로 나온 것이거나 이미 한 번 쓴 것을 다시 내민 것일 수도 있다. 그래서 앱은 `sora`라는 이름을 믿기 전에 일곱 가지를 확인해야 한다.

| 확인할 것 | 응답의 칸 | 빠뜨리면 통하는 것 |
|---|---|---|
| 서명이 맞나 | `Signature` | 누구든 지어낸 응답 |
| 내가 믿는 IdP인가 | `Issuer` | 다른 IdP가 서명한 응답 |
| 내 앞으로 온 것인가 | `Audience` | 다른 앱이 받은 응답 |
| 내 주소로 온 것인가 | `Destination`, `Recipient` | 다른 주소로 갈 응답 |
| 지금 쓸 수 있나 | `NotBefore`, `NotOnOrAfter` | 시간이 지난 응답 |
| 내가 보낸 요청의 답인가 | `InResponseTo` | 요청한 적 없는 응답 |
| 처음 보는 것인가 | `Assertion`의 `ID` | 이미 쓴 응답 |

첫 줄을 시험해 보자. 받은 응답에서 `sora`를 `minji`로 고친 다음 Keycloak의 인증서로 확인했더니 실패했다. 서명이 봉투 전체를 덮고 있어서 안쪽 한 글자만 바뀌어도 값이 틀어진다. 서명이 덮은 범위는 `Signature` 안의 `Reference`가 가리키는데, 위의 응답에서는 봉투의 `ID`와 같다. `Settings` 탭의 `Sign documents`가 이 서명이고 기본으로 켜져 있다. 어서션에도 따로 서명하라고 요구하는 제품이라면 `Sign assertions`까지 켠다.

사서 쓰는 제품이라면 이 확인은 제품이 알아서 한다. 그래도 표는 눈에 익혀 둘 만하다. 앱이 응답을 거절했다면 이 가운데 하나가 어긋난 것이기 때문이다. 직접 만드는 앱이라면 이 목록을 떠안을 까닭이 없다. OIDC로 붙인다.

### 어느 쪽이 먼저 시작하나

표에는 있는데 위의 응답에는 없는 칸이 하나 있다. `InResponseTo`다. 회계 프로그램이 요청한 적이 없는데 Keycloak이 먼저 보낸 응답이라 적을 것이 없었다. 이렇게 시작하는 로그인을 IdP-initiated라고 한다.

앱으로서는 난처한 응답이다. 소라가 정말 들어오려 한 것인지, 공격자가 자기 계정으로 받은 응답을 소라의 브라우저에 밀어 넣은 것인지 가릴 길이 없다. 뒤의 경우라면 소라는 남의 계정인 줄 모르고 장부를 적게 된다. OAuth에서 `state`로 막던 것과 같은 공격이다([OAuth 스터디 15장](/study/oauth/15-attacks)).

그래서 실습이 끝나면 `IDP-Initiated SSO URL name`을 비우고, 앱이 먼저 요청하는 1절의 순서를 쓴다. 이 칸을 비우면 방금 연 주소는 닫힌다. 앱이 먼저 시작할 때 보내는 요청은 응답보다 훨씬 짧다.

```xml
<samlp:AuthnRequest ID="ID_117a24e1-…" IssueInstant="2026-12-22T01:40:02Z"
                    Destination="http://localhost:8180/realms/saessak/protocol/saml"
                    AssertionConsumerServiceURL="http://localhost:8092/saml/acs">
  <saml:Issuer>https://accounting.saessak.example/saml/metadata</saml:Issuer>
</samlp:AuthnRequest>
```

회계 프로그램은 이 XML을 압축해서 주소에 싣고, 서명은 옆에 따로 붙인다. 읽기 쉽게 줄을 나눴다.

```http
GET /realms/saessak/protocol/saml
  ?SAMLRequest=fZFdT8IwFIb%2FytL70q7OOR…
  &RelayState=%2Fledger%2F2026-12
  &SigAlg=http%3A%2F%2Fwww.w3.org%2F2001%2F04%2Fxmldsig-more%23rsa-sha256
  &Signature=kAZxHMQ7TCfM… HTTP/1.1
Host: localhost:8180
```

이 요청으로 로그인하면 응답의 `InResponseTo`에 요청의 `ID`가 그대로 적혀 돌아온다. 회계 프로그램은 자기가 보낸 번호인지 보면 된다. `RelayState`도 보낸 값 그대로 폼에 실려 온다. 소라가 12월 장부를 열려다 로그인하러 온 것이라면, 앱은 이 값을 보고 장부로 데려다준다.

## 4. 속성과 역할 넘기기

회계 프로그램이 응답을 받아들이기 시작했다. 그런데 소라로 들어가 보니 이름 칸이 비어 있고 쓸 수 있는 메뉴도 없다. 3절에서 줄여 둔 `AttributeStatement`를 펼치면 까닭이 보인다. 속성마다 이름과 값만 옮겼다.

```text
Role = operator
Role = all-farms-viewer
Role = query-users
Role = default-roles-saessak
Role = offline_access
Role = uma_authorization
Role = manage-account
Role = manage-account-links
Role = view-profile
```

이름도 이메일도 없다. 그 대신 소라의 역할이 모두 실렸다. 계정 콘솔을 쓰는 데 필요한 `manage-account`까지 회계 프로그램에 알려 준 셈이다. 회계 프로그램의 설명서가 원하는 것은 정반대다. `email`, `firstName`, `lastName`이 있어야 하고, 역할은 `role`이라는 이름에 `viewer`나 `editor`만 와야 한다.

### 이 앱의 역할만 보낸다

`viewer`와 `editor`는 회계 프로그램에서만 뜻이 있으니 클라이언트 역할로 만든다. 회계 프로그램 클라이언트의 `Roles` 탭에서 둘을 만들고 소라에게 `editor`를 준다. 그다음 `Client scopes` 탭에서 이름이 `-dedicated`로 끝나는 전용 스코프를 열고, `Scope` 탭의 `Full scope allowed`를 끈다. 다시 로그인하면 `Role = editor` 하나만 온다.

남은 것은 속성의 이름이다. 회계 프로그램은 `role`을 기다리는데 Keycloak은 `Role`로 보낸다. 사람 눈에는 같아 보여도 프로그램이 글자를 그대로 견주면 없는 속성이나 마찬가지다. 이 속성을 넣는 것은 모든 SAML 앱에 기본으로 붙는 `role_list` 스코프의 매퍼다. 거기서 이름을 고치면 다른 앱까지 바뀌므로, 회계 프로그램에서는 이 스코프를 떼고 전용 스코프에 `Role list` 매퍼를 새로 만든다. `Role attribute name`에는 `role`을 적고 `Single Role Attribute`를 켠다.

마지막 스위치는 역할이 둘 이상일 때 모양을 가른다. 두 역할을 모두 받은 사람의 응답을 견주면 이렇다.

```xml
<!-- 껐을 때: 같은 이름의 속성이 되풀이된다 -->
<saml:Attribute Name="role"><saml:AttributeValue>viewer</saml:AttributeValue></saml:Attribute>
<saml:Attribute Name="role"><saml:AttributeValue>editor</saml:AttributeValue></saml:Attribute>

<!-- 켰을 때: 속성 하나에 값이 둘이다 -->
<saml:Attribute Name="role">
  <saml:AttributeValue>viewer</saml:AttributeValue>
  <saml:AttributeValue>editor</saml:AttributeValue>
</saml:Attribute>
```

이름마다 속성이 하나라고 여기는 앱은 껐을 때의 모양에서 첫 번째 역할만 읽고 나머지를 놓친다.

### 이름과 이메일을 더한다

사용자의 값을 담는 일은 OIDC에서와 똑같이 매퍼가 한다. 전용 스코프의 `Mappers` 탭에서 `User Property` 매퍼를 셋 만들고, `Property`와 `SAML Attribute Name`에 `email`, `firstName`, `lastName`을 하나씩 적는다. 다시 로그인하면 회계 프로그램이 원하던 모양이 된다.

```text
email     = sora@saessak.example
firstName = 소라
lastName  = 박
role      = editor
```

`email` 대신 `urn:oid:1.2.840.113549.1.9.1` 같은 긴 이름을 기다리는 제품도 있다. 디렉터리 서비스에서 속성마다 붙여 둔 번호를 이름으로 쓴 것이다. `Add predefined mapper`에 있는 `X500 email`, `X500 givenName`, `X500 surname`이 이 이름으로 보내 준다. 다만 이메일을 가리키는 번호는 하나가 아니다. 설명서에 적힌 것이 `urn:oid:0.9.2342.19200300.100.1.3`이라면([RFC 4524](https://www.rfc-editor.org/rfc/rfc4524.html)의 `mail`) 매퍼를 직접 만들어 그 이름을 적는다.

### 사람을 알아보는 값

`Subject` 안의 `NameID`는 앱이 이 사람을 알아보는 열쇠다. 회계 프로그램은 장부를 적은 사람을 이 값으로 기억하므로, 나중에 바뀌는 값을 쓰면 곤란하다. 무엇을 보낼지는 `Settings` 탭의 `Name ID format`에서 고른다.

| `Name ID format` | 소라의 값 | 값이 바뀌는 때 |
|---|---|---|
| `username` | `sora` | 사용자 이름을 바꿀 때 |
| `email` | `sora@saessak.example` | 이메일을 바꿀 때 |
| `persistent` | `G-c55934d2-…` | 바뀌지 않는다 |
| `transient` | `G-2d0eaa04-…` | 로그인할 때마다 |

기본값은 `username`이다. 소라의 이메일을 바꾸고 다시 로그인해 보니 `email` 형식의 값은 함께 바뀌었고 `persistent` 형식은 그대로였다. 열쇠가 바뀌면 회계 프로그램은 소라를 처음 보는 사람으로 여기고, 그동안 쓴 장부와 이어 주지 못한다. `persistent`는 Keycloak이 사용자와 앱의 짝마다 하나씩 지어 저장해 두는 값이라 이런 일이 없다.

앱이 받아 준다면 `persistent`를 고른다. 이메일만 받는 제품이라면 이메일이 바뀔 때 앱의 계정도 함께 고치는 절차를 정해 둔다. 이메일로 사람을 구별하면 곤란한 까닭은 [OAuth 스터디 13장](/study/oauth/13-id-token)에 더 있다.

여기서 고른 형식이 언제나 지켜지는 것은 아니다. 앱이 요청에 다른 형식을 적어 보내면 앱의 뜻이 앞선다. 고른 형식을 고집하려면 `Force name ID format`을 켠다.

### 로그인할 수 있는 사람과 써도 되는 사람

소라는 이제 잘 들어간다. 이번에는 민지로 같은 주소를 열어 보자. 민지는 새싹농장의 고객이라 회사의 장부를 볼 일이 없다. 그런데도 Keycloak은 서명한 응답을 그대로 내주었다. 속성에 `role`이 없을 뿐이다.

Keycloak이 대답한 것은 이 사람이 민지라는 사실까지다. 민지가 회계 프로그램을 써도 되는지는 따로 정해 두지 않으면 따지지 않는다. 그래서 회계 프로그램이 `role` 없는 사람을 돌려보내는지 꼭 확인한다. 그런 기능이 없는 제품이라면 역할이 없는 사람을 거절하는 로그인 흐름을 만들어 이 앱에만 묶는다. 실습 Realm에서 `editor`가 없으면 거절하도록 묶어 보니 민지는 "접근 거부" 화면에서 멈췄다. 새싹농장 웹에 먼저 로그인해 둔 브라우저에서도 마찬가지였다. 흐름을 고치고 앱마다 묶는 법은 [14장](/study/keycloak/14-auth-flow)에 있다.

## 5. 잘 안 될 때

한쪽의 기록만 봐서는 까닭을 찾기 어렵다. 두 서버가 직접 이야기하지 않으니, Keycloak은 응답을 보낸 것까지만 알고 앱은 받은 것부터만 안다. 그래서 어느 쪽 화면에서 멈췄는지를 먼저 본다. Keycloak의 화면이면 앱이 보낸 요청이 잘못된 것이고, 앱의 화면이면 Keycloak이 보낸 응답을 앱이 거절한 것이다.

### Keycloak의 화면에서 멈췄다면

요청을 일부러 틀리게 보내 얻은 결과다. Keycloak이 확인하는 순서대로 적었다.

| 화면의 글 | 이벤트에 남는 까닭 | 고칠 곳 |
|---|---|---|
| 잘못된 요청 | `client_not_found` | `Client ID`와 Entity ID |
| 잘못된 요청자 | `invalid_signature` | `Keys` 탭의 인증서 |
| 잘못된 요청 | `invalid_destination` | 앱에 적은 Keycloak의 주소 |
| 잘못된 리디렉션 URI | `invalid_redirect_uri` | `Valid redirect URIs` |
| 지원되지 않는 NameIDFormat | `unsupported_nameid_format` | 앱이 요청하는 `NameID` 형식 |

영어 화면이라면 위에서부터 Invalid Request, Invalid requester, Invalid Request, Invalid redirect uri, Unsupported NameIDFormat이다. 화면의 글은 짧고, 첫째와 셋째 줄처럼 까닭이 달라도 같은 글이 나온다. 정확한 까닭은 이벤트에서 본다. 이벤트를 저장하지 않고 있어도 실패는 서버 로그에 한 줄씩 남는다. 앞의 시각과 몇 칸은 뺐다.

```text
WARN  [org.keycloak.events] type="LOGIN_ERROR", realmName="saessak", clientId="null", error="invalid_authn_request", reason="invalid_destination"
```

순서를 알면 어디까지 통과했는지도 알 수 있다. "잘못된 요청자"가 나왔다면 Entity ID는 맞게 적은 것이고, "잘못된 리디렉션 URI"가 나왔다면 서명까지는 통과한 것이다.

### 앱의 화면에서 멈췄다면

앱이 무엇을 받았는지부터 본다. 브라우저 개발자 도구의 네트워크 탭에서 ACS로 가는 `POST`를 찾아 `SAMLResponse`의 값을 Base64로 풀면 3절에서 본 XML이 나온다. SAML-tracer 같은 브라우저 확장은 이 일을 대신해 준다. 그 응답을 3절의 표와 나란히 놓고 시계, 서명, 대상과 주소, `NameID`의 순서로 짚는다.

시계는 눈에 잘 띄지 않아서 먼저 본다. 3절의 응답은 `NotBefore`가 발급 2초 전, `NotOnOrAfter`가 58초 뒤였다. 회계 프로그램 서버의 시계가 1분 빠르면 방금 받은 응답이 이미 지난 것이 되고, 몇 초만 느려도 아직 쓸 수 없는 것이 된다. 서버의 시간 동기화가 도는지 확인하고, 그래도 어긋나면 앱에서 허용 오차를 늘린다. `Advanced` 탭의 `Assertion Lifespan`을 늘리는 방법도 있지만, 끝나는 시각만 뒤로 밀리므로 앱의 시계가 느린 경우에는 소용이 없다.

서명은 잘 되던 로그인이 어느 날 한꺼번에 막혔을 때 의심한다. Realm의 서명 키가 바뀌면 OIDC 앱은 새 공개 키를 스스로 받아 가지만([OAuth 스터디 14장](/study/oauth/14-discovery-jwks-userinfo)), 인증서를 손으로 붙여 넣은 SAML 앱은 옛 인증서를 쥐고 있다. 실습 Realm에서 키를 바꿔 보니 바로 다음 응답부터 새 키로 서명됐고, 옛 인증서로는 확인되지 않았다.

그래서 SAML 앱이 하나라도 있으면 [10장](/study/keycloak/10-sessions-tokens) 6절에서 본 두 번의 기다림 가운데 첫 번째를 길게 잡는다. 새 키를 옛 키의 100보다 낮은 `Priority` 50으로 더하면, 메타데이터에는 두 인증서가 함께 실리지만 서명은 여전히 옛 키가 한다. 이 동안 앱마다 옛 인증서를 둔 채 새 인증서를 더하고, 모두 끝나면 새 키를 200으로 올린다. 메타데이터를 주소로 읽는 앱도 다시 읽어 갈 때까지는 옛 인증서만 알고 있으니, 얼마나 자주 읽는지 보고 그만큼 기다렸다가 올린다.

회계 프로그램처럼 인증서를 하나만 적을 수 있는 앱은 미리 바꿀 수가 없다. 새 인증서로 바꿔 적는 순간부터 옛 키로 서명한 응답을 거절하기 때문이다. 이런 앱의 인증서는 새 키의 `Priority`를 올리는 시각에 맞춰 바꾼다.

대상과 주소는 글자 하나까지 같아야 한다. `Audience`가 앱에 적은 Entity ID와 같은지, `Recipient`가 앱이 아는 자기 주소와 같은지 본다. 앱이 프록시 뒤에 있으면 앱은 자기 주소를 `http://`로 알고 있는데 응답에는 `https://`가 적혀 있어 어긋나기도 한다.

`NameID`는 로그인은 되는데 엉뚱한 계정이 새로 생길 때 본다. 앱은 이메일을 기다리는데 `sora`가 갔을 수 있다.

### 로그아웃도 한 번 눌러 본다

로그인만 확인하고 끝내면 로그아웃에서 탈이 나기 쉽다. 소라가 새싹농장 웹에서 로그아웃하면 Keycloak은 같은 세션으로 열린 회계 프로그램에도 로그아웃 요청(`LogoutRequest`)을 보낸다. 보낼 곳은 `Advanced` 탭의 `Logout Service POST Binding URL`인데, 비어 있으면 `Master SAML Processing URL`로 보낸다. 2절처럼 등록했다면 로그인 응답을 받는 ACS에 로그아웃 요청이 날아가는 셈이다. 회계 프로그램이 알아듣지 못하면 소라는 로그아웃하다 말고 회계 프로그램의 오류 화면에서 멈춘다.

회계 프로그램에 로그아웃 주소가 따로 있으면 그 칸에 적는다. 로그아웃 요청을 받지 못하는 제품이라면 `Master SAML Processing URL`을 비우고, ACS 주소는 `Advanced` 탭의 `Assertion Consumer Service POST Binding URL`에 적는다. 그러면 로그인은 그대로 되고 로그아웃 요청은 나가지 않는다. 회계 프로그램에는 로그인이 남아 있게 되므로 쓰는 사람에게 알려 둔다. 세션과 로그아웃의 원리는 [10장](/study/keycloak/10-sessions-tokens)에 있다.

::: tip 핵심 정리
- SAML에서는 서명한 확인서(어서션)가 브라우저를 거쳐 앱의 ACS로 건너간다. 두 서버는 서로 접속하지 않으므로 앱이 믿을 것은 서명뿐이다.
- 등록은 이름(Entity ID), 주소, 인증서를 서로에게 알려 주는 일이다. 메타데이터를 쓰면 한 번에 끝난다.
- 앱은 서명 말고도 발급자, 대상, 주소, 시간, 요청 번호, 되풀이를 확인해야 한다.
- 새 SAML 클라이언트는 모든 역할을 보내고 이름과 이메일은 보내지 않는다. `Full scope allowed`를 끄고 필요한 매퍼만 더한다.
- Realm의 사용자라면 누구나 응답을 받는다. 써도 되는 사람인지는 앱이나 로그인 흐름에서 따로 막는다.
:::

::: details 확인 문제
1. 회계 프로그램을 등록하고 처음 로그인을 눌렀더니 Keycloak의 화면에 "잘못된 요청자"가 나왔다. Entity ID를 잘못 적은 것일까? 어디를 고치겠는가?
2. 보안 담당자가 밤사이 Realm의 서명 키를 바꿨다. 아침이 되자 새싹농장 웹은 멀쩡한데 회계 프로그램만 아무도 로그인하지 못한다. 까닭은 무엇이고, 다음에는 어떤 순서로 바꾸겠는가?
3. 직원이 아닌 준호가 회계 프로그램의 주소를 알게 됐다. 준호가 로그인을 누르면 Keycloak은 어떻게 하는가? 무엇을 확인해 두어야 하는가?

**답 가이드**
1. 아니다. Entity ID가 틀렸다면 그 앞 단계에서 "잘못된 요청"이 나온다. 요청의 서명이 문제다. `Keys` 탭에 회계 프로그램이 준 인증서를 넣었는지 보고, 요청에 서명하지 않는 제품이라면 `Client signature required`를 끈다.
2. 새싹농장 웹은 새 공개 키를 스스로 받아 오지만, 회계 프로그램에는 옛 인증서가 붙어 있다. 급한 대로 새 인증서를 넣으면 풀린다. 다음에는 새 키를 옛 키보다 낮은 `Priority`로 먼저 더하고, 인증서를 둘 이상 받는 앱에는 새것을 미리 더해 둔다. 하나만 받는 회계 프로그램은 새 키의 `Priority`를 올리는 시각에 맞춰 바꾼다.
3. 준호도 Realm의 사용자이므로 서명한 응답을 받는다. 역할이 비어 있을 뿐이다. 회계 프로그램이 `role` 없는 사람을 거절하는지 확인하고, 그런 기능이 없으면 이 앱에만 역할을 확인하는 로그인 흐름을 묶는다([14장](/study/keycloak/14-auth-flow) 5절).
:::

## 다음 챕터

[13장](/study/keycloak/13-token-exchange)에서는 서비스가 다른 서비스를 부를 때 토큰을 바꿔 받는 법과, 관리자가 사용자의 화면을 확인하는 대리 로그인을 다룬다.
