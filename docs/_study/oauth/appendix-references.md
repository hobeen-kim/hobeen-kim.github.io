---
title: "참고 자료"
description: "OAuth 2.0과 OIDC 스터디의 본문이 인용한 표준, 공식 문서, 사고 보고를 분야별로 모으고 저마다 무엇을 담았는지 한 문장으로 적은 목록이다."
date: 2026-12-22
tags: [OAuth, OIDC, 참고 자료]
glossary: false
prev: /study/oauth/appendix-glossary
next: false
---

# 참고 자료

본문이 근거로 든 바깥 문서를 한곳에 모았다. 줄마다 무엇을 담은 문서인지 적고, 끝의 괄호에 그 문서를 인용한 장의 번호를 붙였다. 링크는 2026년 12월 22일에 열어 보았다.

::: details 이 페이지의 차례
[[toc]]
:::

## 1. 표준과 규격

OAuth를 이루는 규격은 대부분 인터넷 기술의 표준을 정하는 IETF가 RFC라는 번호를 붙여 펴낸다. 괄호 안에는 나온 때와 상태를 적었다. 표준은 절차를 거쳐 정한 규격이고, 모범 사례는 지금 지켜야 할 방법을 모은 문서(BCP)이며, 참고는 지켜야 할 의무가 없는 읽을거리다.

### RFC

- [RFC 4511](https://www.rfc-editor.org/rfc/rfc4511.html) LDAP: The Protocol (2006년 6월, 표준): 회사의 명부 서버에 사용자를 묻고 답하는 LDAP의 본문이다. (24장)
- [RFC 5849](https://www.rfc-editor.org/rfc/rfc5849.html) The OAuth 1.0 Protocol (2010년 4월, 참고): 요청마다 서명을 계산해 붙이던 OAuth 1.0을 적어 두었다. (1장)
- [RFC 6265](https://www.rfc-editor.org/rfc/rfc6265.html) HTTP State Management Mechanism (2011년 4월, 표준): 쿠키를 심고 돌려보내는 방법을 정한다. (17장)
- [RFC 6749](https://www.rfc-editor.org/rfc/rfc6749.html) The OAuth 2.0 Authorization Framework (2012년 10월, 표준): OAuth 2.0의 본문으로, 네 역할과 흐름, 엔드포인트와 오류 코드를 정한다. (1, 3~8, 10, 11, 18, 21장)
- [RFC 6750](https://www.rfc-editor.org/rfc/rfc6750.html) Bearer Token Usage (2012년 10월, 표준): 토큰을 요청의 헤더에 실어 API에 내는 방법과 거절할 때의 응답을 정한다. (9장)
- [RFC 7009](https://www.rfc-editor.org/rfc/rfc7009.html) OAuth 2.0 Token Revocation (2013년 8월, 표준): 앱이 토큰을 폐기해 달라고 인가 서버에 청하는 방법을 정한다. (4, 9장)
- [RFC 7517](https://www.rfc-editor.org/rfc/rfc7517.html) JSON Web Key (JWK) (2015년 5월, 표준): 열쇠 하나를 JSON으로 적는 모양과, 여럿을 모은 목록(JWKS)의 모양을 정한다. (12장)
- [RFC 7518](https://www.rfc-editor.org/rfc/rfc7518.html) JSON Web Algorithms (JWA) (2015년 5월, 표준): JWT의 서명과 암호화에 쓰는 알고리즘의 이름과 요구 사항을 정한다. (12장)
- [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html) JSON Web Token (JWT) (2015년 5월, 표준): JWT의 모양과 `iss`, `exp` 같은 기본 클레임을 정한다. (9, 12, 13장)
- [RFC 7591](https://www.rfc-editor.org/rfc/rfc7591.html) OAuth 2.0 Dynamic Client Registration Protocol (2015년 7월, 표준): 앱이 인가 서버에 요청을 보내 스스로 등록하는 방법을 정한다. (22장)
- [RFC 7617](https://www.rfc-editor.org/rfc/rfc7617.html) The 'Basic' HTTP Authentication Scheme (2015년 9월, 표준): 아이디와 비밀번호를 Base64로 적어 헤더에 싣는 Basic 인증을 정한다. (1장)
- [RFC 7636](https://www.rfc-editor.org/rfc/rfc7636.html) Proof Key for Code Exchange (PKCE) (2015년 9월, 표준): 가로챈 인가 코드를 쓸 수 없게 만드는 PKCE를 정한다. (7장)
- [RFC 7642](https://www.rfc-editor.org/rfc/rfc7642.html) SCIM: Definitions, Overview, Concepts, and Requirements (2015년 9월, 참고): SCIM이 어떤 상황에 왜 필요한지 설명한다. (24장)
- [RFC 7644](https://www.rfc-editor.org/rfc/rfc7644.html) SCIM: Protocol (2015년 9월, 표준): 다른 서비스에 사용자와 그룹을 만들고, 고치고, 끄는 API를 정한다. (24장)
- [RFC 7662](https://www.rfc-editor.org/rfc/rfc7662.html) OAuth 2.0 Token Introspection (2015년 10월, 표준): 토큰이 살아 있는지 인가 서버에 물어보는 요청과 응답을 정한다. (9장)
- [RFC 8176](https://www.rfc-editor.org/rfc/rfc8176.html) Authentication Method Reference Values (2017년 6월, 표준): 로그인에 쓴 방법을 적는 `amr` 값의 이름을 모아 두었다. (13, 26장)
- [RFC 8252](https://www.rfc-editor.org/rfc/rfc8252.html) OAuth 2.0 for Native Apps (2017년 10월, 모범 사례): 휴대폰과 컴퓨터에 까는 앱이 시스템 브라우저로 로그인하는 방법을 정한다. (4, 5, 7, 10, 18장)
- [RFC 8414](https://www.rfc-editor.org/rfc/rfc8414.html) OAuth 2.0 Authorization Server Metadata (2018년 6월, 표준): 인가 서버가 자기 주소와 지원하는 기능을 알리는 문서를 정한다. (14장)
- [RFC 8628](https://www.rfc-editor.org/rfc/rfc8628.html) OAuth 2.0 Device Authorization Grant (2019년 8월, 표준): 글자를 치기 어려운 기기가 다른 기기의 도움으로 토큰을 받는 흐름을 정한다. (8장)
- [RFC 8693](https://www.rfc-editor.org/rfc/rfc8693.html) OAuth 2.0 Token Exchange (2020년 1월, 표준): 가진 토큰을 내고 다른 곳에 쓸 토큰을 받는 방법과, 대신 움직인 쪽을 적는 `act`를 정한다. (20, 28장)
- [RFC 8705](https://www.rfc-editor.org/rfc/rfc8705.html) OAuth 2.0 Mutual-TLS Client Authentication and Certificate-Bound Access Tokens (2020년 2월, 표준): 인증서로 앱을 확인하고 토큰을 그 인증서에 묶는 방법을 정한다. (16장)
- [RFC 8707](https://www.rfc-editor.org/rfc/rfc8707.html) Resource Indicators for OAuth 2.0 (2020년 2월, 표준): 토큰을 쓸 곳을 알리는 `resource` 파라미터를 정한다. (16장)
- [RFC 8725](https://www.rfc-editor.org/rfc/rfc8725.html) JSON Web Token Best Current Practices (2020년 2월, 모범 사례): 서명 알고리즘을 바꿔치는 공격처럼 JWT를 쓰다 생기는 문제와 막는 방법을 모았다. (12장)
- [RFC 9068](https://www.rfc-editor.org/rfc/rfc9068.html) JWT Profile for OAuth 2.0 Access Tokens (2021년 10월, 표준): 액세스 토큰을 JWT로 만들 때 넣을 값과 확인할 것을 정한다. (8, 12장)
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html) HTTP Semantics (2022년 6월, 표준): HTTP의 메서드와 상태 코드, 헤더의 뜻을 정한다. (2, 3, 5, 10장)
- [RFC 9126](https://www.rfc-editor.org/rfc/rfc9126.html) OAuth 2.0 Pushed Authorization Requests (2021년 9월, 표준): 인가 요청의 값을 인가 서버에 먼저 맡기는 PAR을 정한다. (27장)
- [RFC 9207](https://www.rfc-editor.org/rfc/rfc9207.html) OAuth 2.0 Authorization Server Issuer Identification (2022년 3월, 표준): 인가 응답에 그것을 보낸 인가 서버를 적는 `iss`를 정한다. (15장)
- [RFC 9396](https://www.rfc-editor.org/rfc/rfc9396.html) OAuth 2.0 Rich Authorization Requests (2023년 5월, 표준): 맡길 내용을 JSON으로 자세히 적는 `authorization_details`를 정한다. (27장)
- [RFC 9440](https://www.rfc-editor.org/rfc/rfc9440.html) Client-Cert HTTP Header Field (2023년 7월, 참고): 앞에 선 서버가 앱의 인증서를 뒤의 서버에 넘겨주는 헤더를 설명한다. (16장)
- [RFC 9449](https://www.rfc-editor.org/rfc/rfc9449.html) OAuth 2.0 Demonstrating Proof of Possession (DPoP) (2023년 9월, 표준): 요청마다 서명한 증명을 붙여 토큰을 앱의 열쇠에 묶는 DPoP를 정한다. (16장)
- [RFC 9470](https://www.rfc-editor.org/rfc/rfc9470.html) OAuth 2.0 Step Up Authentication Challenge Protocol (2023년 9월, 표준): API가 더 센 로그인이나 더 최근의 로그인을 요구하는 응답을 정한다. (26장)
- [RFC 9635](https://www.rfc-editor.org/rfc/rfc9635.html) Grant Negotiation and Authorization Protocol (GNAP) (2024년 10월, 표준): OAuth에 덧대지 않고 처음부터 따로 지은 인가 규격 GNAP의 본문이다. (27장)
- [RFC 9700](https://www.rfc-editor.org/rfc/rfc9700.html) Best Current Practice for OAuth 2.0 Security (2025년 1월, 모범 사례): 알려진 공격과, 앱과 인가 서버가 저마다 지켜야 할 대책을 모았다. (7~10, 13, 15, 16, 18, 25장)
- [RFC 9728](https://www.rfc-editor.org/rfc/rfc9728.html) OAuth 2.0 Protected Resource Metadata (2025년 4월, 표준): API가 어느 인가 서버의 토큰을 받는지 알리는 문서를 정한다. (28장)
- [RFC 9767](https://www.rfc-editor.org/rfc/rfc9767.html) GNAP Resource Server Connections (2025년 4월, 표준): GNAP에서 인가 서버와 자원 서버가 서로 묻고 답하는 방법을 정한다. (27장)
- [RFC 9864](https://www.rfc-editor.org/rfc/rfc9864.html) Fully-Specified Algorithms for JOSE and COSE (2025년 10월, 표준): `EdDSA` 대신 `Ed25519`처럼 방식이 분명한 알고리즘 이름을 등록한다. (12장)
- [RFC 10017](https://www.rfc-editor.org/rfc/rfc10017.html) OAuth 2.0 for Browser-Based Applications (2026년 8월, 모범 사례): 브라우저에서 도는 앱의 세 구조와 구조마다 지켜야 할 것을 정한다. (2, 10, 16, 17장)
- [RFC 10027](https://www.rfc-editor.org/rfc/rfc10027.html) Best Current Practice for Security of Cross-Device Flows (2026년 8월, 모범 사례): 기기 인증이나 QR 로그인처럼 두 기기를 오가는 로그인의 위험과 대책을 다룬다. (8, 26장)
- [RFC 10070](https://www.rfc-editor.org/rfc/rfc10070.html) Updates to JWT Client Authentication and Assertion-Based Authorization Grants (2026년 11월, 표준): 앱이 자기를 증명하는 JWT의 `aud`에 인가 서버의 발급자 하나만 적게 한다. (8장)
- [RFC 10092](https://www.rfc-editor.org/rfc/rfc10092.html) OAuth Identity and Authorization Chaining Across Domains (2026년 12월, 표준): 다른 회사의 API를 부를 때 두 인가 서버 사이로 신원과 허락을 잇는 방법을 정한다. (20장)

### 아직 초안인 것

초안은 RFC가 되기 전의 문서라 내용이 바뀔 수 있다. 판과 날짜는 2026년 12월 22일에 확인한 값이다.

- [The OAuth 2.1 Authorization Framework](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-v2-1-18) (18판, 2026-12-11): OAuth 2.0과 그 뒤의 보안 규칙을 한 권으로 묶고 위험한 흐름을 뺀다. (7, 8, 10, 11, 15, 16, 18장)
- [OAuth 2.0 for First-Party Applications](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-first-party-apps-04) (04판, 2026-07-01): 인가 서버와 같은 회사의 앱이 로그인 화면을 직접 그리는 방법을 정한다. (10, 18장)
- [OAuth Client ID Metadata Document](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-client-id-metadata-document-03) (03판, 2026-11-02): 앱을 소개하는 문서를 웹에 올리고 그 주소를 `client_id`로 쓰는 방법을 정한다. (28장)
- [OAuth Actor Profile for Delegation](https://datatracker.ietf.org/doc/draft-ietf-oauth-actor-profile/) (00판, 2026-12-18): 토큰의 `act`에 대신 움직이는 쪽을 어떻게 적을지 정한다. (28장)
- [OAuth 2.0 Attestation-Based Client Authentication](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-attestation-based-client-auth-12) (12판, 2026-10-13): 휴대폰 앱이 진짜라는 증명서를 받아 인가 서버에 내보이는 방법을 정한다. (18장)
- [Updates to OAuth 2.0 Security Best Current Practice](https://datatracker.ietf.org/doc/html/draft-ietf-oauth-security-topics-update-03) (03판, 2026-07-06): RFC 9700이 나온 뒤에 알려진 공격과 대책을 보탠다. (15장)
- [JOSE: Deprecate none and RSA1_5](https://datatracker.ietf.org/doc/html/draft-ietf-jose-deprecate-none-rsa15-08) (08판, 2026-11-01, 승인되어 RFC 번호를 기다린다): 서명 없는 토큰을 뜻하는 `none`을 폐기 예정으로 돌리고, 이 문제로 생긴 취약점의 목록을 싣는다. (12장)
- [Cookies: HTTP State Management Mechanism](https://datatracker.ietf.org/doc/html/draft-ietf-httpbis-rfc6265bis-22) (22판, 2025-12-01, 승인되어 RFC 번호를 기다린다): `SameSite`와 크기의 한계까지 담아 쿠키 규격을 새로 쓴다. (12장)

### 작업 그룹

IETF에서 규격을 만드는 모임을 소개하는 쪽이다.

- [OAuth 작업 그룹](https://datatracker.ietf.org/wg/oauth/about/): 맡은 일과 목표 일정이 있고, 자동화 에이전트의 인가가 할 일에 올라 있다. (28장)
- [GNAP 작업 그룹](https://datatracker.ietf.org/wg/gnap/about/): 규격 두 권을 내고 일을 마쳤다는 기록이 있다. (27장)

### OpenID 재단의 규격

- [OpenID Connect Core 1.0](https://openid.net/specs/openid-connect-core-1_0.html) (2023년 12월, 정오표 2판을 반영한 최종판): OIDC의 본문으로, ID 토큰과 UserInfo, 로그인 요청의 값을 정한다. (11~14, 18, 19, 21, 23, 24, 26장)
- [OpenID Connect Discovery 1.0](https://openid.net/specs/openid-connect-discovery-1_0.html) (2023년 12월, 정오표 2판을 반영한 최종판): 인가 서버의 설정 문서를 둘 자리와 항목의 이름을 정한다. (14장)
- [OpenID Connect RP-Initiated Logout 1.0](https://openid.net/specs/openid-connect-rpinitiated-1_0.html) (2022년 9월, 최종판): 앱이 브라우저를 보내 인가 서버의 세션까지 끝내는 방법을 정한다. (23장)
- [OpenID Connect Back-Channel Logout 1.0](https://openid.net/specs/openid-connect-backchannel-1_0.html) (2023년 12월, 정오표 1판을 반영한 최종판): 인가 서버가 앱의 서버를 직접 불러 로그아웃을 알리는 방법을 정한다. (23, 25장)
- [OpenID Connect Front-Channel Logout 1.0](https://openid.net/specs/openid-connect-frontchannel-1_0.html) (2022년 9월, 최종판): 로그아웃 화면의 iframe으로 앱마다 로그아웃을 알리는 방법을 정한다. (23장)
- [OpenID Connect EAP ACR Values 1.0](https://openid.net/specs/openid-connect-eap-acr-values-1_0.html) (2025년 6월, 최종판): 피싱에 강한 로그인을 뜻하는 `acr` 값 `phr`을 정한다. (26장)
- [FAPI 2.0 Security Profile](https://openid.net/specs/fapi-security-profile-2_0-final.html) (2025년 2월, 최종판): 높은 보안이 필요한 곳에서 OAuth의 무엇을 의무로 켤지 정한다. (16, 27장)
- [FAPI 2.0 Message Signing](https://openid.net/specs/fapi-message-signing-2_0-final.html) (2025년 9월, 최종판): 나중에 보낸 적 없다고 부인하지 못하게, 요청과 응답에 서명하는 방법을 정한다. (27장)
- [OpenID for Verifiable Credential Issuance 1.0](https://openid.net/specs/openid-4-verifiable-credential-issuance-1_0.html) (2025년 9월, 최종판): 디지털 지갑이 증명서를 받는 방법을 정한다. (27장)
- [OpenID for Verifiable Presentations 1.0](https://openid.net/specs/openid-4-verifiable-presentations-1_0.html) (2025년 7월, 최종판): 디지털 지갑이 받아 둔 증명서를 내보이는 방법을 정한다. (27장)
- [OpenID Shared Signals Framework 1.0](https://openid.net/specs/openid-sharedsignals-framework-1_0-final.html) (2025년 8월, 최종판): 계정이나 세션에 생긴 일을 서비스끼리 알리는 통로를 정한다. (25장)
- [OpenID CAEP 1.0](https://openid.net/specs/openid-caep-1_0-final.html) (2025년 8월, 최종판): Shared Signals로 주고받을 소식의 종류를 정한다. (25장)

### 그 밖의 규격과 지침

- [SAML 2.0](https://www.oasis-open.org/standard/saml/) (2005년 3월, OASIS 표준): SAML 2.0을 이루는 문서의 목록과 내려받는 곳이 있다. (24장)
- [Profiles for SAML V2.0](https://docs.oasis-open.org/security/saml/v2.0/saml-profiles-2.0-os.pdf) (2005년 3월, OASIS 표준, PDF): 브라우저로 어서션을 전하는 절차와 받는 쪽이 확인할 것을 정한다. (24장)
- [SAML 2.0 Technical Overview](https://docs.oasis-open.org/security/saml/Post2.0/sstc-saml-tech-overview-2.0.html) (2008년 3월, 해설): SAML이 풀려던 문제와 쓰임새를 그림과 함께 설명한다. (24장)
- [Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/) (2026년 8월, W3C 권고안): 웹 페이지가 브라우저를 거쳐 Passkey를 만들고 쓰는 방법을 정한다. (26장)
- [NIST SP 800-63-4](https://pages.nist.gov/800-63-4/sp800-63.html) (2025년 7월): 신원 확인과 로그인을 다루는 미국 표준기술연구소 지침의 총론이다. (3장)
- [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html) (2025년 7월): 인증 수단의 종류와 등급, 피싱에 강한 인증의 조건을 정한 지침이다. (26장)
- [NIST SP 800-63B-4: Syncable Authenticators](https://pages.nist.gov/800-63-4/sp800-63b/syncable/) (2025년 7월): 기기 사이로 옮겨 다니는 Passkey를 어디까지 인정하는지 적은 부록이다. (26장)
- [NIST SP 800-63C-4](https://pages.nist.gov/800-63-4/sp800-63c.html) (2025년 7월): 다른 곳에서 확인한 신원을 받아 쓰는 연합 로그인의 지침이다. (24장)
- [IANA JOSE 목록](https://www.iana.org/assignments/jose/jose.xhtml): 서명과 암호화 알고리즘의 이름과 지금 상태를 모아 두었다. (12장)
- [GDPR Recital 26](https://gdpr-info.eu/recitals/no-26/): 이름을 가린 기록이라도 다른 자료와 맞춰 누구인지 알 수 있으면 개인정보로 본다는 유럽 규정의 설명이다. (25장)

## 2. 역사와 배경

비밀번호를 넘겨주던 시절부터 OAuth와 OIDC가 나오기까지의 이야기다.

- [Introduction (oauth.net)](https://oauth.net/about/introduction/) (2007년): OAuth 1.0을 만든 사람들이 왜 이 규격이 필요했는지 적은 소개 글이다. (1장)
- [OAuth Security Advisory 2009.1](https://oauth.net/advisories/2009-1/) (2009년): 연결을 시작한 사람과 허락한 사람이 달라도 알아채지 못하던 1.0의 허점을 알린 글이다. (1장)
- [The password anti-pattern](https://adactio.com/journal/1357) (2007년): 남의 서비스 비밀번호를 받아 쓰는 방식을 비판한 제러미 키스의 글이다. (1장)
- [AuthSub](https://developers.google.com/gdata/docs/auth/authsub): OAuth 이전에 구글이 쓰던 허락 방식의 문서다. (1장)
- [Yahoo's BBAuth Will Allow Better Mashups](https://techcrunch.com/2006/09/29/yahoos-bbauth-will-allow-better-mashups/) (2006년): 야후가 비밀번호 없이 자료를 열어 주는 BBAuth를 내놓았다는 기사다. (1장)
- [Flickr now Supports OAuth 1.0a](https://code.flickr.net/2011/06/21/flickr-now-supports-oauth-1-0a/) (2011년): Flickr가 스스로 만든 방식에서 OAuth로 옮겨 간다고 알린 글이다. (1장)
- [뉴욕주 법무장관의 Facebook 조사 발표](https://ag.ny.gov/press-release/2019/attorney-general-james-announces-investigation-facebook) (2019년): 메일 비밀번호를 받아 주소록을 가져간 일을 조사한다는 보도 자료다. (1장)
- [금융위원회, 금융분야 마이데이터 산업 도입방안](https://www.fsc.go.kr/no010101/73252) (2018년): 고객의 로그인 정보로 화면을 긁어 오던 방식의 문제와 바꿀 방향을 적은 보도 자료다. (1장)
- [금융위원회, 금융 마이데이터 전면 시행](https://www.fsc.go.kr/no010101/77182) (2022년): 2022년 1월 5일부터 정해진 API로만 자료를 주고받는다고 알린 보도 자료다. (1장)
- [How OpenID Connect Works](https://openid.net/developers/how-connect-works/): OIDC가 무엇이고 앞 세대의 규격과 어떻게 다른지 OpenID 재단이 쉽게 소개한다. (11, 24장)

## 3. 브라우저와 쿠키

쿠키를 다루는 방식은 브라우저마다 다르고, 같은 브라우저도 판이 올라가면서 달라진다. 어느 브라우저에서만 로그인이 끊긴다면 여기서부터 확인한다.

- [MDN: Set-Cookie](https://developer.mozilla.org/en-US/docs/Web/HTTP/Reference/Headers/Set-Cookie): 쿠키를 심는 헤더와 `HttpOnly`, `SameSite`, `__Host-`의 뜻, 브라우저마다 다른 점을 설명한다. (2, 17장)
- [MDN: Site](https://developer.mozilla.org/en-US/docs/Glossary/Site): 브라우저가 같은 사이트로 치는 범위를 설명한다. (17장)
- [MDN: Third-party cookies](https://developer.mozilla.org/en-US/docs/Web/Privacy/Guides/Third-party_cookies): 서드파티 쿠키가 무엇이고 브라우저마다 어떻게 다루는지 설명한다. (17장)
- [MDN: Content Security Policy](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP): 페이지에서 돌려도 되는 스크립트를 서버가 정해 주는 방법을 설명한다. (17장)
- [MDN: Web Locks API](https://developer.mozilla.org/en-US/docs/Web/API/Web_Locks_API): 여러 탭이 한 가지 일을 차례대로 하게 만드는 브라우저 기능의 설명이다. (16장)
- [MDN: Uint8Array.toBase64()](https://developer.mozilla.org/en-US/docs/Web/JavaScript/Reference/Global_Objects/Uint8Array/toBase64): 바이트를 Base64로 적는 JavaScript 함수와 지원하는 브라우저를 알려 준다. (7장)
- [SameSite Updates](https://www.chromium.org/updates/same-site/): Chrome이 `SameSite`의 기본값을 바꾼 과정과 2분의 예외를 적어 두었다. (2장)
- [Full Third-Party Cookie Blocking and More](https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/) (2020년): Safari가 서드파티 쿠키를 모두 막는다고 알린 글이다. (17, 23장)
- [Next steps for Privacy Sandbox and tracking protections in Chrome](https://privacysandbox.google.com/blog/privacy-sandbox-next-steps) (2025년): Chrome은 서드파티 쿠키를 지금처럼 두기로 했다고 알린 글이다. (17장)
- [Protecting Cookies with Device Bound Session Credentials](https://blog.google/security/protecting-cookies-with-device-bound-session-credentials/) (2026년): 훔친 쿠키가 다른 컴퓨터에서 통하지 않게 세션을 기기의 열쇠에 묶는 Chrome의 기능을 알린 글이다. (26장)
- [The Back-end for Front-end Pattern (BFF)](https://philcalcado.com/2015/09/18/the_back_end_for_front_end_pattern_bff.html) (2015년): SoundCloud에서 화면마다 서버를 따로 두게 된 사연과 BFF라는 이름의 유래를 적은 글이다. (17장)

## 4. 휴대폰 앱

로그인 화면을 띄우고, 앱으로 돌아오고, 토큰을 지키는 방법을 운영 체제마다 따로 찾아야 한다. 18장의 근거가 대부분 여기에 있다.

### 안드로이드

- [Overview of Android Custom Tabs](https://developer.android.com/develop/ui/views/layout/webapps/overview-of-android-custom-tabs): 앱 위에 브라우저를 한 겹 띄우는 Custom Tabs의 소개다. (18장)
- [Simplify authentication using Auth Tab](https://developer.chrome.com/docs/android/custom-tabs/guide-auth-tab): 로그인만을 위한 Auth Tab을 띄우고 결과를 받는 방법을 알려 준다. (18장)
- [Ephemeral Custom Tabs](https://developer.chrome.com/docs/android/custom-tabs/guide-ephemeral-tab): 쿠키를 남기지 않는 임시 창을 띄우는 방법을 알려 준다. (18장)
- [In-app browsing using Embedded Web](https://developer.android.com/develop/ui/views/layout/webapps/in-app-browsing-embedded-web): 앱 안에서 웹 페이지를 보여 주는 두 방법인 Custom Tabs와 웹뷰를 견준다. (18장)
- [Verify App Links](https://developer.android.com/training/app-links/verify-applinks): 운영 체제가 앱 링크를 확인하는 때와, 확인되지 않을 때 살펴볼 것을 알려 준다. (18장)
- [Configure website associations and dynamic rules](https://developer.android.com/training/app-links/configure-assetlinks): 웹사이트에 올리는 `assetlinks.json`을 쓰는 법과 서명 지문을 찾는 법을 알려 준다. (18장)
- [Create deep links](https://developer.android.com/training/app-links/create-deeplinks): 앱이 정한 주소를 등록하는 방법과, 같은 주소를 받는 앱이 여럿일 때의 동작을 설명한다. (7장)
- [Intent](https://developer.android.com/reference/android/content/Intent): 앱끼리 부탁을 주고받는 인텐트와, 운영 체제가 보내는 알림의 종류를 적은 문서다. (18장)
- [Android Keystore system](https://developer.android.com/privacy-and-security/keystore): 열쇠를 맡아 주는 Keystore의 쓰는 법과 지켜 주는 범위를 설명한다. (18장)
- [Overview of the Play Integrity API](https://developer.android.com/google/play/integrity/overview): 요청을 보낸 앱이 진짜인지 구글이 확인해 주는 장치의 소개다. (18장)
- [Choose the right passkey implementation for your Android app](https://developer.android.com/identity/passkeys/architecture): 앱에 Passkey를 붙일 때 Credential Manager, Auth Tab, 웹뷰 가운데 무엇을 쓸지 견준다. (18장)
- [Authenticate users with WebView](https://developer.android.com/identity/sign-in/credential-manager-webview): 웹뷰 안에서 Passkey를 쓰게 켜는 방법과 한계를 알려 준다. (18장)

### iOS

- [ASWebAuthenticationSession](https://developer.apple.com/documentation/authenticationservices/aswebauthenticationsession): 로그인 화면을 브라우저로 띄우고 결과를 받는 전용 창의 문서다. (18장)
- [prefersEphemeralWebBrowserSession](https://developer.apple.com/documentation/authenticationservices/aswebauthenticationsession/prefersephemeralwebbrowsersession): `ASWebAuthenticationSession`의 창이 브라우저의 쿠키를 나눠 쓰지 않게 하는 설정의 문서다. (18장)
- [Authenticating a User Through a Web Service](https://developer.apple.com/documentation/authenticationservices/authenticating-a-user-through-a-web-service): 로그인 창을 띄우는 순서와, 그 창이 받는 쿠키의 종류를 설명한다. (18장)
- [SFSafariViewController](https://developer.apple.com/documentation/safariservices/sfsafariviewcontroller): 앱 안에서 웹 페이지를 보여 주는 화면의 문서로, Safari와 자료를 나누지 않는다고 적혀 있다. (18장)
- [WKHTTPCookieStore](https://developer.apple.com/documentation/webkit/wkhttpcookiestore): 앱이 웹뷰의 쿠키를 읽고 쓰는 기능의 문서다. (18장)
- [Defining a custom URL scheme for your app](https://developer.apple.com/documentation/xcode/defining-a-custom-url-scheme-for-your-app): 커스텀 URL 스킴을 등록하는 방법과, 여러 앱이 같은 이름을 쓸 때의 동작을 설명한다. (7장)
- [Supporting associated domains](https://developer.apple.com/documentation/xcode/supporting-associated-domains): 유니버설 링크에 필요한 `apple-app-site-association` 파일을 올리는 방법을 알려 준다. (18장)
- [Protecting keys with the Secure Enclave](https://developer.apple.com/documentation/security/protecting-keys-with-the-secure-enclave): 꺼낼 수 없는 개인 키를 보안 칩 안에 만드는 방법을 설명한다. (18장)

### 라이브러리와 데스크톱

- [AppAuth for iOS and macOS](https://github.com/openid/AppAuth-iOS): iOS 앱에 OAuth와 OIDC 로그인을 붙이는 라이브러리다. (18장)
- [AppAuth for Android](https://github.com/openid/AppAuth-Android): 안드로이드 앱에 OAuth와 OIDC 로그인을 붙이는 라이브러리다. (18장)
- [AWS Amplify: Uninstalling the app](https://docs.amplify.aws/gen1/swift/build-a-backend/auth/app-uninstall/): 앱을 지워도 iOS의 Keychain에 값이 남는 일과 대처하는 방법을 알려 준다. (18장)
- [Credential locker for Windows apps](https://learn.microsoft.com/en-us/windows/apps/develop/security/credential-locker): Windows 앱이 비밀번호 같은 값을 맡기는 곳과, 어떤 앱이 그 안을 볼 수 있는지 설명한다. (18장)

## 5. Spring과 라이브러리

본문의 예제는 Spring Boot 4.2.1과 Spring Security 7.2.1로 돌렸다. 다른 판을 쓴다면 문서에서도 그 판을 골라 읽는다.

### Spring Boot와 Spring Session

- [OAuth2 :: Spring Boot](https://docs.spring.io/spring-boot/reference/security/oauth2.html): 로그인하는 앱과 자원 서버를 설정하는 속성과 기본 동작을 설명한다. (19장)
- [Embedded Web Servers :: Spring Boot](https://docs.spring.io/spring-boot/how-to/webserver.html): 프록시 뒤에서 원래 주소를 알아내는 설정이 들어 있다. (19장)
- [Common Application Properties :: Spring Boot](https://docs.spring.io/spring-boot/appendix/application-properties/index.html): 설정할 수 있는 속성과 기본값을 모두 모은 목록이다. (12장)
- [Spring Boot 4.0 Migration Guide](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.0-Migration-Guide): 의존성 이름을 비롯해 4.0에서 바뀐 것을 정리한 안내서다. (19장)
- [Spring Session](https://docs.spring.io/spring-session/reference/): 세션을 여러 서버가 함께 보는 저장소로 옮기는 라이브러리의 문서다. (19장)
- [HttpSession Integration :: Spring Session](https://docs.spring.io/spring-session/reference/http-session.html): 세션 ID를 쿠키 대신 헤더로 주고받는 설정을 알려 준다. (2장)

### Spring Security

- [Architecture](https://docs.spring.io/spring-security/reference/servlet/architecture.html): 요청이 컨트롤러에 닿기 전에 지나는 필터의 짜임새를 설명한다. (19장)
- [Authentication Persistence and Session Management](https://docs.spring.io/spring-security/reference/servlet/authentication/session-management.html): 세션 고정을 막는 기본 동작을 비롯해 세션을 다루는 설정을 설명한다. (2장)
- [Cross Site Request Forgery (CSRF)](https://docs.spring.io/spring-security/reference/servlet/exploits/csrf.html): CSRF 토큰을 켜고 화면에 건네는 방법을 설명한다. (19장)
- [Core Configuration](https://docs.spring.io/spring-security/reference/servlet/oauth2/login/core.html): 로그인 설정과 구글, 깃허브처럼 미리 들어 있는 공급자의 목록이 있다. (21장)
- [OIDC Logout](https://docs.spring.io/spring-security/reference/servlet/oauth2/login/logout.html): 인가 서버까지 로그아웃하고 로그아웃 알림을 받는 설정을 알려 준다. (23장)
- [Authorization Grant Support](https://docs.spring.io/spring-security/reference/servlet/oauth2/client/authorization-grants.html): PKCE를 붙인 인가 코드 흐름을 비롯해 지원하는 흐름과 설정을 설명한다. (7, 17, 19장)
- [OAuth 2.0 Resource Server JWT](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/jwt.html): API가 JWT를 확인하는 방법과, 대상 확인을 더하는 설정을 설명한다. (9, 20장)
- [OAuth 2.0 DPoP-bound Access Tokens](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/dpop-tokens.html): API가 DPoP에 묶인 토큰을 받는 설정을 알려 준다. (20장)
- [OAuth 2.0 Protected Resource Metadata](https://docs.spring.io/spring-security/reference/servlet/oauth2/resource-server/protected-resource-metadata.html): API의 소개 문서를 내놓는 설정을 알려 준다. (28장)
- [Method Security](https://docs.spring.io/spring-security/reference/servlet/authorization/method-security.html): 메서드마다 권한을 확인하는 식을 쓰는 방법을 설명한다. (20장)
- [Testing OAuth 2.0](https://docs.spring.io/spring-security/reference/servlet/test/mockmvc/oauth2.html): 인가 서버 없이 토큰이 있는 것처럼 꾸며 시험하는 방법을 알려 준다. (20장)
- [What's New in Spring Security 6.5](https://docs.spring.io/spring-security/reference/6.5/whats-new.html): DPoP 지원을 비롯해 6.5판에 들어온 것을 정리했다. (16장)
- [OAuth2LoginAuthenticationFilter.java](https://github.com/spring-projects/spring-security/blob/7.2.1/oauth2/oauth2-client/src/main/java/org/springframework/security/oauth2/client/web/OAuth2LoginAuthenticationFilter.java) (7.2.1판의 소스): 콜백으로 돌아온 값을 읽어 로그인을 마치는 필터의 코드다. (15장)
- [HttpSessionOAuth2AuthorizationRequestRepository.java](https://github.com/spring-projects/spring-security/blob/7.2.1/oauth2/oauth2-client/src/main/java/org/springframework/security/oauth2/client/web/HttpSessionOAuth2AuthorizationRequestRepository.java) (7.2.1판의 소스): 로그인을 시작할 때의 값을 세션에 적어 두는 코드다. (15장)
- [Spring Authorization Server](https://github.com/spring-attic/spring-authorization-server): 인가 서버를 만드는 부품의 옛 저장소로, 지금은 Spring Security로 합쳐졌다. (22장)

### 그 밖의 라이브러리와 서버

- [Nimbus JOSE + JWT](https://connect2id.com/products/nimbus-jose-jwt): Java와 Kotlin에서 JWT를 만들고 확인하는 라이브러리다. (13장)
- [jose](https://github.com/panva/jose): JavaScript에서 JWT를 만들고 확인하는 라이브러리다. (13장)
- [PyJWT: API Reference](https://pyjwt.readthedocs.io/en/latest/api.html): 토큰을 확인하는 함수의 인자를 설명하고, 토큰의 `alg`를 보고 `algorithms`를 정하지 말라고 경고한다. (12장)
- [jose: JWTVerifyOptions](https://github.com/panva/jose/blob/v6.3.1/docs/jwt/verify/interfaces/JWTVerifyOptions.md) (6.3.1판): 토큰을 확인할 때 넘기는 값과, 비워 두었을 때의 동작을 적은 문서다. (12장)
- [openid-client](https://github.com/panva/openid-client): JavaScript 앱에 OIDC 로그인을 붙이는 라이브러리다. (13장)
- [nginx: ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html): 요청 헤더의 크기 한계를 비롯한 nginx의 기본 설정을 적은 문서다. (12장)
- [Node.js: Command-line API](https://nodejs.org/api/cli.html): 요청 헤더의 크기 한계를 바꾸는 옵션이 들어 있다. (12장)
- [FastAPI: Custom Response](https://fastapi.tiangolo.com/advanced/custom-response/): 다른 주소로 보내는 응답의 기본값이 307이라는 설명이 있다. (15장)

## 6. Keycloak과 로그인 제품

실습에는 Keycloak을 썼다. 다른 제품의 문서는 같은 기능의 기본값과 권고가 회사마다 어떻게 다른지 견주려고 인용했다.

- [Keycloak: Server Administration Guide](https://www.keycloak.org/docs/latest/server_admin/): 서명 키를 바꾸는 주기를 비롯해 Keycloak을 관리하는 방법을 모은 안내서다. (14장)
- [Keycloak: Upgrading Guide](https://www.keycloak.org/docs/latest/upgrading/): 판마다 바뀐 동작을 적은 안내서다. (9, 18장)
- [Keycloak: Configuring and using token exchange](https://www.keycloak.org/securing-apps/token-exchange): 토큰 교환을 켜고 쓰는 방법과 아직 시험 단계인 기능을 알려 준다. (28장)
- [Okta: Refresh access tokens and rotate refresh tokens](https://developer.okta.com/docs/guides/refresh-tokens/main/): 리프레시 토큰 교체와 유예 시간의 설정을 설명한다. (16장)
- [Okta: Single Sign-On overview](https://developer.okta.com/docs/concepts/sso-overview/): OIDC와 SAML을 견주고 새 앱에는 OIDC를 권한다. (24장)
- [Auth0: Configure Refresh Token Rotation](https://auth0.com/docs/secure/tokens/refresh-tokens/configure-refresh-token-rotation): 리프레시 토큰 교체를 켜고 겹치는 시간을 정하는 방법을 알려 준다. (16장)
- [Microsoft Entra: Plan a single sign-on deployment](https://learn.microsoft.com/en-us/entra/identity/enterprise-apps/plan-sso-deployment): SSO를 붙일 때 고를 규격과, SAML 인증서를 바꾸는 절차를 다룬다. (24장)
- [Microsoft Entra: Track identity activities with linkable identifiers](https://learn.microsoft.com/en-us/entra/identity/authentication/how-to-authentication-track-linkable-identifiers): 토큰과 로그에 적힌 번호로 로그인 하나를 따라가는 방법을 설명한다. (25장)
- [Microsoft Entra: Passkeys (FIDO2) authentication method](https://learn.microsoft.com/en-us/entra/identity/authentication/concept-authentication-passkeys-fido2): Passkey의 종류를 견주고, 권한이 큰 사람에게 보안 키를 권한다. (26장)
- [Microsoft identity platform: Signing key rollover](https://learn.microsoft.com/en-us/entra/identity-platform/signing-key-rollover): 서명 키가 예고 없이 바뀔 때 앱이 목록을 다시 읽는 방법을 설명한다. (14장)
- [Microsoft identity platform: Third-party cookie blocking](https://learn.microsoft.com/en-us/entra/identity-platform/reference-third-party-cookies-spas): 쿠키를 막는 브라우저에서 SPA가 로그인을 이어 가는 방법과 리프레시 토큰의 수명을 설명한다. (17장)
- [Microsoft identity platform: Resource Owner Password Credentials](https://learn.microsoft.com/en-us/entra/identity-platform/v2-oauth-ropc): ROPC를 쓰지 말라는 경고와 다중 인증에서 막히는 까닭이 있다. (10장)
- [AWS CLI: Configuring IAM Identity Center authentication](https://docs.aws.amazon.com/cli/latest/userguide/cli-configure-sso.html): 명령줄 도구가 기기 인증 대신 PKCE를 기본으로 쓰게 된 판을 알려 준다. (8장)

## 7. 로그인 공급자

카카오와 네이버, 구글과 애플은 문서를 자주 고친다. 본문에 옮긴 값은 2026년 12월 22일에 확인한 것이니, 쓰기 전에 원문을 다시 본다.

### 카카오

- [카카오디벨로퍼스](https://developers.kakao.com): 앱을 등록하고 키와 동의항목을 정하는 곳이다. (21장)
- [앱 설정: 앱](https://developers.kakao.com/docs/ko/app-setting/app): 비즈 앱으로 바꾸는 방법과 테스트 앱을 만드는 방법이 있다. (21장)
- [카카오 로그인: 설정하기](https://developers.kakao.com/docs/ko/kakaologin/prerequisite): 돌아올 주소, 클라이언트 시크릿, OpenID Connect를 켜는 방법을 알려 준다. (18, 21장)
- [카카오 로그인: 이해하기](https://developers.kakao.com/docs/ko/kakaologin/common): 로그인의 흐름과 토큰, 사용자 정보에서 조심할 점을 설명한다. (21장)
- [카카오 로그인: REST API](https://developers.kakao.com/docs/ko/kakaologin/rest-api): 로그인과 토큰, 사용자 정보의 요청과 응답을 적은 문서다. (5, 18, 21장)
- [카카오 로그인: 활용하기](https://developers.kakao.com/docs/ko/kakaologin/utilize): ID 토큰을 확인하는 방법과 공개 키를 기억해 두라는 권고가 있다. (14장)
- [카카오 로그인: 에러 코드](https://developers.kakao.com/docs/ko/kakaologin/trouble-shooting): `KOE`로 시작하는 오류 코드와 까닭을 모아 두었다. (21장)
- [카카오 로그인: FAQ](https://developers.kakao.com/docs/ko/kakaologin/faq): REST API로 붙이면 카카오톡이 열리지 않는 까닭처럼 자주 묻는 것에 답한다. (18장)
- [용어집](https://developers.kakao.com/docs/ko/documentation-guideline/glossary): 같은 사람에게도 앱마다 다른 회원번호를 준다는 설명을 비롯해 카카오 문서의 용어를 풀이한다. (18장)

### 네이버

- [네이버 개발자센터](https://developers.naver.com): 앱을 등록하고 받을 정보를 고르는 곳이다. (21장)
- [네이버 로그인 개발가이드](https://developers.naver.com/docs/login/devguide/devguide.md): OAuth와 OIDC 두 방식의 주소와 순서, ID 토큰에 담기는 값을 설명한다. (21장)
- [네이버 로그인 API 명세](https://developers.naver.com/docs/login/api/api.md): 로그인과 토큰 요청의 값, 연결을 끊는 방법을 적은 문서다. (21장)
- [네이버 회원 프로필 조회 API 명세](https://developers.naver.com/docs/login/profile/profile.md): `response`로 감싸 오는 사용자 정보의 항목을 적은 문서다. (18, 21장)
- [네이버 로그인: Web 애플리케이션](https://developers.naver.com/docs/login/web/web.md): Spring을 비롯해 웹 앱에 붙이는 예제가 있다. (21장)
- [네이버 로그인: Android](https://developers.naver.com/docs/login/android/android.md): 안드로이드용 SDK의 쓰는 법과 판마다 바뀐 점이 있다. (18장)
- [네이버 로그인: iOS](https://developers.naver.com/docs/login/ios/ios.md): iOS용 SDK의 쓰는 법과, 서버로 무엇을 보낼지 고르는 방법이 있다. (18장)
- [네이버 로그인 사전 검수 가이드](https://developers.naver.com/docs/login/verify/verify.md): 검수에서 보는 것과 반려되는 경우를 알려 준다. (21장)

### 구글

- [OpenID Connect](https://developers.google.com/identity/openid-connect/openid-connect): 구글 로그인의 ID 토큰에 담기는 값과 확인하는 방법을 설명한다. (14장)
- [Using OAuth 2.0 for Web Server Applications](https://developers.google.com/identity/protocols/oauth2/web-server): 서버가 있는 웹 앱의 흐름과, 리프레시 토큰을 받는 데 필요한 값을 설명한다. (21장)
- [OAuth 2.0 for Desktop Apps](https://developers.google.com/identity/protocols/oauth2/native-app): 컴퓨터에서 도는 앱의 로그인과, 웹뷰에서 나오는 오류를 설명한다. (18장)
- [Loopback IP Address flow Migration Guide](https://developers.google.com/identity/protocols/oauth2/resources/loopback-migration): 휴대폰 앱에서 루프백 주소를 막은 까닭과 옮기는 방법을 알려 준다. (18장)
- [How to handle granular permissions](https://developers.google.com/identity/protocols/oauth2/resources/granular-permissions): 사용자가 스코프를 골라 허락했을 때 앱이 할 일을 설명한다. (4장)
- [Choose Google Drive API scopes](https://developers.google.com/workspace/drive/api/guides/api-specific-auth): 구글 드라이브의 스코프마다 할 수 있는 일을 견주고, 좁은 것부터 고르게 한다. (4장)
- [Authenticate with a backend server](https://developers.google.com/identity/sign-in/android/backend-auth): 앱이 받은 ID 토큰을 서버가 확인하는 방법과, 사용자 번호만 보내면 안 되는 까닭을 알려 준다. (18장)
- [Implement Sign in with Google](https://developer.android.com/identity/sign-in/credential-manager-siwg-implementation): 안드로이드 앱에 구글 로그인을 붙이면서 서버의 `client_id`를 넣는 방법이 있다. (18장)
- [Upcoming security changes to Google's OAuth 2.0 authorization endpoint in embedded webviews](https://developers.googleblog.com/2021/06/upcoming-security-changes-to-googles-oauth-2.0-authorization-endpoint.html) (2021년): 웹뷰에서 온 로그인을 막는다고 알린 글이다. (18장)
- [Improving user safety in OAuth flows through new OAuth Custom URI scheme restrictions](https://developers.googleblog.com/en/improving-user-safety-in-oauth-flows-through-new-oauth-custom-uri-scheme-restrictions/) (2023년): 새 안드로이드 앱의 커스텀 스킴을 기본으로 끈다고 알린 글이다. (18장)
- [Updating developer identity guidelines and registration processes to protect users](https://developers.googleblog.com/2017/05/updating-developer-identity-guidelines.html) (2017년): Google Docs를 흉내 낸 앱의 공격이 있은 뒤 앱 심사를 어떻게 바꿨는지 알린 글이다. (15장)

### 애플

- [Authenticating users with Sign in with Apple](https://developer.apple.com/documentation/signinwithapple/authenticating-users-with-sign-in-with-apple): 애플 로그인의 순서와, 이름을 처음 한 번만 준다는 점을 설명한다. (21장)
- [Incorporating Sign in with Apple into other platforms](https://developer.apple.com/documentation/signinwithapple/incorporating-sign-in-with-apple-into-other-platforms): 웹에 애플 로그인을 붙이는 방법과, 콜백이 POST로 오는 경우를 설명한다. (21장)
- [Verifying a user](https://developer.apple.com/documentation/signinwithapple/verifying-a-user): 서버가 ID 토큰과 인가 코드를 확인하는 방법을 설명한다. (18장)
- [Creating a client secret](https://developer.apple.com/documentation/accountorganizationaldatasharing/creating-a-client-secret): 시크릿으로 쓸 JWT를 서명해 만드는 방법과 길이의 한계를 알려 준다. (21장)

### 깃허브와 페이스북

- [Authorizing OAuth apps](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps): 깃허브 로그인의 요청과 응답, 토큰의 만료를 설명한다. (21장)
- [Scopes for OAuth apps](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps): 스코프가 사용자의 권한을 늘려 주지 않는다는 설명과 스코프의 목록이 있다. (4장)
- [GitHub authentication discovery endpoints](https://docs.github.com/en/apps/github-authentication-discovery-endpoints): 깃허브가 내놓는 설정 문서와, 로그인에 ID 토큰을 주지 않는다는 점을 적었다. (21장)
- [REST API endpoints for users](https://docs.github.com/en/rest/users/users): 로그인한 사람의 정보를 불러오는 API의 문서다. (21장)
- [Installing a GitHub App from a third party](https://docs.github.com/en/apps/using-github-apps/installing-a-github-app-from-a-third-party): 앱에 열어 줄 저장소를 사용자가 고르는 화면을 설명한다. (27장)
- [Facebook Login: Manually Build a Login Flow](https://developers.facebook.com/docs/facebook-login/guides/advanced/manual-flow): 로그인 흐름을 직접 만들 때 토큰이 우리 앱의 것인지 확인하는 방법이 있다. (11장)

## 8. 공격과 실제 사고

뚫린 회사가 스스로 밝힌 보고와, 사건을 조사한 회사의 분석이 많다. 규격의 규칙이 왜 생겼는지는 이런 글에서 더 잘 보인다.

### 남의 토큰과 코드

- [Re: Report an authentication issue (OAuth 메일링 리스트)](https://mailarchive.ietf.org/arch/msg/oauth/Kx-8birt6wZ7MZ4lz4UYlfjdYWA/) (2012년): 남의 앱이 받은 액세스 토큰으로 로그인되는 문제를 연구자들이 알린 글이다. (11장)
- [Signing Me onto Your Accounts through Facebook and Google](https://ieee-security.org/TC/SP2012/papers/4681a365.pdf) (2012년, PDF): 실제 서비스의 소셜 로그인을 분석해 결함을 찾아낸 논문이다. (11장)
- [Traveling with OAuth: Account Takeover on Booking.com](https://salt.security/blog/traveling-with-oauth-account-takeover-on-booking-com) (2023년): 느슨한 redirect URI 비교로 계정을 빼앗을 수 있던 취약점을 단계마다 풀이한다. (15장)
- [Sign in as anyone: Bypassing SAML SSO authentication with parser differentials](https://blog.github.com/security/sign-in-as-anyone-bypassing-saml-sso-authentication-with-parser-differentials/) (2025년): ruby-saml의 서명 확인을 속여 누구로든 로그인할 수 있던 결함을 설명한다. (24장)
- [OWASP API1:2023 Broken Object Level Authorization](https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/) (2023년): 주소의 번호만 바꿔 남의 자료에 닿는 실수를 API 위험의 첫째로 꼽고 막는 법을 적었다. (4장)

### 동의와 기기 인증을 속인 공격

- [Google's official statement on today's fast-spreading phishing attack](https://techcrunch.com/2017/05/03/heres-googles-official-statement-on-todays-fast-spreading-phishing-attack/) (2017년): 이름을 Google Docs라고 지은 앱이 허락을 받아 번진 사건의 기사다. (15장)
- [Storm-2372 conducts device code phishing campaign](https://www.microsoft.com/en-us/security/blog/2025/02/13/storm-2372-conducts-device-code-phishing-campaign/) (2025년): 남의 기기 코드를 입력하게 만들어 토큰을 얻은 공격을 마이크로소프트가 분석했다. (8장)
- [Inside an AI-enabled device code phishing campaign](https://www.microsoft.com/en-us/security/blog/2026/04/06/ai-enabled-device-code-phishing-campaign-april-2026/) (2026년): 기기 코드를 노리는 수법이 AI와 자동화를 만나 어떻게 바뀌었는지 분석했다. (8장)

### 토큰과 비밀번호가 샌 사고

- [Widespread Data Theft Targets Salesforce Instances via Salesloft Drift](https://cloud.google.com/blog/topics/threat-intelligence/data-theft-salesforce-instances-via-salesloft-drift) (2025년): 여러 회사의 토큰을 맡은 서비스가 뚫려 고객사의 자료가 샌 사건의 분석이다. (15, 25장)
- [Salesloft Drift data breach: Investigation reveals how attackers got in](https://www.helpnetsecurity.com/2025/09/08/salesloft-drift-data-breach-investigation-results/) (2025년): Salesloft Drift 사건에서 공격자가 토큰까지 닿은 길을 정리한 기사다. (15장)
- [Tracking the Expansion of ShinyHunters-Branded SaaS Data Theft](https://cloud.google.com/blog/topics/threat-intelligence/expansion-shinyhunters-saas-data-theft) (2026년): 직원을 속여 로그인한 뒤 자기 인증 기기를 등록한 공격을 분석했다. (25장)
- [Twilio Incident Report](https://www.twilio.com/en-us/blog/archive/2022/august-2022-social-engineering-attack) (2022년): 문자로 온 가짜 로그인 화면에 직원이 속은 사건을 회사가 스스로 밝힌 보고다. (26장)
- [The mechanics of a sophisticated phishing scam and how we stopped it](https://blog.cloudflare.com/2022-07-sms-phishing-attacks/) (2022년): Twilio와 비슷한 때에 같은 수법을 만난 Cloudflare가 보안 키 덕분에 막은 과정을 적었다. (26장)
- [CircleCI January 4, 2023 security incident report](https://circleci.com/blog/jan-4-2023-incident-report/) (2023년): 직원 노트북의 악성 프로그램이 로그인된 세션을 훔친 사건의 보고다. (26장)
- [Unauthorized Access to Okta's Support Case Management System](https://sec.okta.com/articles/2023/11/unauthorized-access-oktas-support-case-management-system-root-cause/) (2023년): 고객 지원 시스템이 뚫린 원인과, 기록에서 흔적을 늦게 찾은 까닭을 밝힌 글이다. (25장)
- [Scattered Spider (CISA 권고문)](https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-320a): IT 지원 창구를 속여 비밀번호와 인증 수단을 초기화하게 만드는 집단의 수법과 대책을 정리했다. (26장)
- [M-Trends 2026 Executive Edition](https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf) (2026년, PDF): 맨디언트가 2025년에 조사한 침해의 통계로, 공격자가 머문 기간이 실려 있다. (25장)
- [debug@4.4.2 contains malware after npm account takeover](https://github.com/advisories/GHSA-4x49-vf9v-38px) (2025년): 널리 쓰는 JavaScript 패키지에 악성 코드가 섞여 나간 사건의 경보다. (17장)

## 9. Passkey

규격은 1절의 Web Authentication이고, 여기에는 얼마나 쓰이는지와 운영할 때 챙길 것을 다룬 글을 모았다.

- [7 Billion Passkeys and Counting](https://fidoalliance.org/7-billion-passkeys-and-counting-the-next-chapter-of-passwordless-authentication/) (2026년): 지금 쓰이는 Passkey의 수를 어림한 FIDO 얼라이언스의 글이다. (26장)
- [Passkey Index October 2026](https://fidoalliance.org/wp-content/uploads/2026/10/Passkey-Index-October-2026.pdf) (2026년, PDF): 소비자 서비스 여러 곳에서 Passkey와 비밀번호의 로그인 성공률을 견준 조사다. (26장)
- [FIDO Alliance Specifications](https://fidoalliance.org/specifications/): FIDO2를 이루는 WebAuthn과 CTAP이 저마다 무엇을 맡는지 소개한다. (26장)
- [About the security of passkeys](https://support.apple.com/en-us/102195): 애플이 Passkey를 기기 사이로 옮기면서 어떻게 지키는지 설명한다. (26장)
- [Related Origin Requests](https://passkeys.dev/docs/advanced/related-origins/): 주소가 여럿인 서비스가 Passkey 하나를 함께 쓰는 방법과 한계를 설명한다. (26장)
- [Passkeys are the default authentication method in Entra ID](https://www.microsoft.com/en-us/security/blog/2026/07/13/microsoft-entra-id-security-updates-passkeys-are-the-default-authentication-method-in-entra-id/) (2026년): 회사용 로그인의 기본을 Passkey로 바꾸고 문자 인증을 끝내는 일정을 알린 글이다. (26장)

## 10. FAPI와 디지털 지갑

규격은 1절에 있고, 여기에는 그것을 어디서 쓰는지 보여 주는 글을 모았다.

- [FAPI Working Group](https://openid.net/wg/fapi/): FAPI를 만드는 모임의 소개로, 이름의 뜻이 바뀐 사정이 적혀 있다. (27장)
- [Scaling FAPI 2.0 to Transform Healthcare Security in Norway](https://openid.net/scaling-fapi-2-0-to-transform-healthcare-security-in-norway/) (2025년): 노르웨이 보건망의 로그인 서비스가 FAPI 2.0을 의무로 둔 이야기다. (27장)
- [Bank of Canada chooses FAPI 2.0 for consumer-driven banking](https://openid.net/bank-of-canada-chooses-fapi-2-0-for-consumer-driven-banking/) (2026년): 캐나다 중앙은행이 FAPI 2.0을 보안 프로필로 골랐다는 소식이다. (27장)
- [Open Payments: Authorization](https://openpayments.dev/concepts/auth/): 송금과 결제의 API가 GNAP으로 허락을 받는 방법을 설명한다. (27장)
- [European Digital Identity (EUDI) Regulation](https://digital-strategy.ec.europa.eu/en/policies/eudi-regulation): 유럽 연합이 회원국마다 디지털 지갑을 내놓게 한 규정의 소개다. (27장)
- [eIDAS Dashboard: 인증받은 지갑](https://eidas.ec.europa.eu/efda/wallet): 인증을 마친 디지털 지갑의 공식 목록이다. (27장)
- [eIDAS Dashboard: 후보 지갑](https://eidas.ec.europa.eu/efda/wallet-candidate): 인증을 기다리는 지갑의 목록이다. (27장)
- [EU digital wallet: 24 of 27 members will miss the deadline](https://www.euronews.com/2026/09/16/eu-digital-wallet-24-of-27-members-will-miss-the-deadline) (2026년): 지갑을 내놓을 기한과 회원국의 준비 상황을 다룬 기사다. (27장)

## 11. MCP와 AI 에이전트

MCP는 새 판이 나올 때마다 인가에 관한 부분이 바뀌어 왔다. 여기 적은 것은 본문이 기준으로 삼은 2026-07-28판이다.

- [What is the Model Context Protocol (MCP)?](https://modelcontextprotocol.io/docs/getting-started/intro): MCP가 무엇을 잇는 규격인지 소개한다. (28장)
- [MCP: Authorization](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization) (2026-07-28판): MCP 서버와 앱이 OAuth를 쓰는 방법을 정한 부분이다. (28장)
- [MCP: Client Registration](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/client-registration) (2026-07-28판): 처음 만난 앱을 등록하는 방법과 고르는 순서를 정한다. (28장)
- [MCP: Authorization Security Considerations](https://modelcontextprotocol.io/specification/2026-07-28/basic/authorization/security-considerations) (2026-07-28판): PKCE 확인, 받은 토큰을 넘기지 않기처럼 지켜야 할 보안 요구를 모았다. (28장)
- [MCP: Security Best Practices](https://modelcontextprotocol.io/docs/2026-07-28/tutorials/security/security_best_practices) (2026-07-28판): MCP 서버를 노리는 공격과 막는 방법을 예와 함께 설명한다. (28장)
- [GitHub MCP Server: Host integration](https://github.com/github/github-mcp-server/blob/main/docs/host-integration.md): 깃허브의 MCP 서버에 앱을 붙일 때 미리 등록해야 하는 사정을 설명한다. (28장)
- [VS Code의 client-metadata.json](https://vscode.dev/oauth/client-metadata.json): VS Code가 자기를 소개하려고 올려 둔 CIMD 문서의 실물이다. (28장)
- [OWASP LLM01:2025 Prompt Injection](https://genai.owasp.org/llmrisk/llm01-prompt-injection/) (2025년): 읽을거리에 숨긴 지시로 AI를 움직이는 공격과 줄이는 방법을 설명한다. (28장)
