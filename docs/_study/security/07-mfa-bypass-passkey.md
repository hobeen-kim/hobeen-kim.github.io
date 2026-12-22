---
title: "다중 인증을 넘는 법과 Passkey"
description: "같은 문자를 받은 두 회사의 결말이 갈린 까닭에서 시작해, 다중 인증이 넘어가는 네 자리를 살피고 Passkey로 막을 것과 따로 막을 것을 나눈다."
date: 2026-12-22
tags: [보안, 다중 인증, Passkey, 세션, 피싱]
prev: /study/security/06-stolen-credentials
next: /study/security/08-secrets-and-leftover-access
---

# 다중 인증을 넘는 법과 Passkey

::: info 학습 목표
- 같은 피싱을 받은 두 회사의 결말이 갈린 까닭을 설명할 수 있다.
- 다중 인증을 넘는 여섯 가지 방법을, 무엇이 어디서 넘어가는지로 구분할 수 있다.
- Passkey로 막히는 것과 남는 것을 나누고, 남는 것마다 막을 방법을 고를 수 있다.
- 훔친 세션으로 할 수 있는 일을 줄이는 규칙을 Spring Security로 만들 수 있다.
- 작은 팀의 회사 계정에 Passkey를 들여오는 순서를 정할 수 있다.
:::

[앞 장](/study/security/06-stolen-credentials)에서 새싹농장은 맞는 비밀번호에도 하나를 더 묻기로 했다. 비밀번호를 훔친 사람은 휴대폰에 온 번호를 모르니 거기서 멈춘다. 그런데 2022년 여름, 번호까지 묻던 회사들이 잇달아 뚫렸다. 누가 번호를 몰래 엿본 것이 아니었다. 직원들이 진짜인 줄 안 화면에 적어 넣은 것이었다.

번호를 하나 더 넣게 했는데 왜 뚫렸을까? 그해 여름 비슷한 문자를 받은 두 회사의 이야기로 시작하자. 한쪽은 고객의 자료를 잃었고, 다른 쪽은 속은 사람이 있었는데도 아무것도 잃지 않았다.

## 1. 같은 문자, 다른 결말

2022년 7월 중순, 문자와 인증 번호를 대신 보내 주는 회사 Twilio의 전현직 직원들에게 문자 수백 통이 왔다. 회사 IT 부서라면서, 비밀번호가 만료됐거나 근무 일정이 바뀌었으니 로그인하라고 했다. 링크를 누르면 회사의 로그인 화면과 똑같이 생긴 화면이 떴다. 보낸 쪽은 직원의 이름과 전화번호를 [짝지어 알고 있었다](https://www.twilio.com/en-us/blog/archive/2022/august-2022-social-engineering-attack). 내 이름을 아는 사람이 회사 일로 보낸 문자를 바쁜 시간에 받으면 의심할 틈이 많지 않다. 몇 사람이 로그인 정보를 적었다.

공격자는 그 정보로 사내 관리 도구를 열고 고객의 자료를 보았다. 회사가 알아챈 것은 8월 4일이고, 공격자의 마지막 흔적은 8월 9일에 남아 있다. 고객 209곳이 영향을 받았다. 이 회사가 운영하는 인증 번호 앱 Authy에서도 사용자 93명의 계정에 공격자의 기기가 더해졌다. 등록된 기기에는 같은 번호가 뜨므로, 공격자도 그 사람들의 인증 번호를 볼 수 있게 된 것이다(추론).

7월 20일에는 Cloudflare의 직원들이 같은 모양의 문자를 받았다. [5장](/study/security/05-social-engineering)에서 1분 만에 신고가 들어왔다고 한 그 문자다. 신고는 빨랐지만 그래도 세 사람이 비밀번호를 적었다. 가짜 화면은 적은 것을 그 자리에서 공격자에게 넘기고, 이어서 [일회용 번호까지 묻게](https://blog.cloudflare.com/2022-07-sms-phishing-attacks/) 만들어져 있었다.

공격자는 받은 비밀번호를 진짜 로그인 화면에 넣었다. 맞는 비밀번호였지만 다음으로 넘어가지 못했다. 이 회사는 어느 앱에 들어가든 번호 대신 보안 키를 요구했기 때문이다. 보안 키는 컴퓨터에 꽂거나 대는 작은 장치로, 모든 직원이 하나씩 받아 두었다. 세 사람에게는 적어 주고 싶어도 적을 번호가 없었다.

![같은 문자를 받은 뒤 Twilio의 사슬은 끝까지 이어지고 Cloudflare의 사슬은 보안 키에서 멈춘 모습](/images/study-security/07-two-companies-light.png)
![같은 문자를 받은 뒤 Twilio의 사슬은 끝까지 이어지고 Cloudflare의 사슬은 보안 키에서 멈춘 모습](/images/study-security/07-two-companies-dark.png)

두 줄을 가른 것은 속은 사람의 수가 아니다. 양쪽 모두 누군가는 속았다. 갈라진 곳은 그다음이다. Twilio에서는 적어 준 것만으로 문이 열렸고, Cloudflare에서는 적어 줄 수 없는 것이 하나 남아 있었다. 사람이 속아도 거기서 멈추게 하자는 것이 5장의 결론이었는데, 로그인에서 그 일을 해낸 것이 보안 키다.

Twilio의 보고서는 직원들이 적은 것을 로그인 정보라고만 부르고, 번호도 있었는지는 말하지 않는다. 다만 같은 집단의 공격을 모아 분석한 보안 회사 Group-IB는 가짜 화면들이 거둬들인 로그인 정보 9,931개와 함께 [인증 번호 5,441개](https://www.group-ib.com/blog/0ktapus/)를 찾았다. 번호를 묻던 회사에서는 번호도 똑같이 넘어간 것이다. 사고 뒤에 Twilio도 모든 직원에게 보안 키를 나눠 주었다.

## 2. 어느 자리에서 넘어가나

적어 준 번호가 어디를 거쳐 누구에게 가는지 알려면 로그인이 어떻게 끝나는지부터 보아야 한다. 민지가 비밀번호와 번호를 적으면 새싹농장의 서버는 둘 다 맞는지 확인하고, 민지의 브라우저에 로그인을 마쳤다는 증표를 준다. 그다음부터 브라우저는 요청할 때마다 이 증표를 내보이고, 서버는 번호를 다시 묻지 않는다. 이렇게 이어지는 로그인 상태를 **세션**(session)이라고 한다. 증표는 보통 쿠키라는 작은 값에 담겨 브라우저에 저장된다([OAuth 스터디 2장](/study/oauth/02-session-vs-token)).

공격자가 바라는 것은 번호가 아니라 이 세션이다. 그러니 번호를 적는 순간만 노릴 까닭이 없다. 로그인이 지나가는 길을 펼쳐 놓으면 넘어갈 수 있는 자리가 넷 보인다.

![로그인이 지나가는 네 자리에서 번호, 승인, 코드, 세션, 새 열쇠가 저마다 공격자에게 넘어가는 모습](/images/study-security/07-login-places-light.png)
![로그인이 지나가는 네 자리에서 번호, 승인, 코드, 세션, 새 열쇠가 저마다 공격자에게 넘어가는 모습](/images/study-security/07-login-places-dark.png)

윗줄이 로그인이 지나가는 길이고, 주황 화살표에 적힌 것이 넘어가는 것이다. 여섯 갈래가 모두 같은 곳에서 끝난다. 왼쪽부터 하나씩 따라가 보자.

### 손에서

첫째는 1절에서 본 번호 중계다(1). 가짜 화면에 적은 번호를 공격자가 받는 즉시 진짜 화면에 옮겨 적는다. 번호가 30초마다 바뀌어도 옮겨 적는 데는 몇 초면 된다. 2022년 10월 Dropbox의 직원들은 업무에 쓰던 빌드 서비스를 사칭한 메일을 받고, 가짜 화면에 GitHub의 아이디와 비밀번호와 일회용 번호를 [차례로 적었다](https://dropbox.tech/security/a-recent-phishing-campaign-targeting-dropbox). 공격자는 저장소 130개를 복사해 갔다. 그 번호는 직원들이 가진 하드웨어 인증 키에서 나온 것이었다. 1절의 보안 키처럼 손에 쥐는 장치가 있었는데도 뚫린 것이다. 1절의 키는 로그인 화면에 직접 답했지만, 여기서는 키를 번호 만드는 기계로 쓰고 있었다. 거기서 나온 번호를 사람이 옮겨 적었으니 여느 번호와 다를 것이 없었다.

번호를 적는 대신 휴대폰에 뜬 승인 단추를 누르는 로그인도 있다(2). 비밀번호를 아는 공격자가 로그인을 되풀이하면 그때마다 승인 요청이 뜬다. 2022년 9월 Uber의 한 외부 계약자에게 이런 요청이 거듭 왔다. 공격자는 번번이 막히다가, 계약자가 [하나를 승인하자](https://www.uber.com/newsroom/security-update/) 들어와 다른 직원들의 계정으로 옮겨 갔다. 승인 단추는 그 로그인을 누가 시작했는지 가려 주지 않는다. 요청을 퍼부어 하나를 누르게 만드는 이 방법을 **승인 폭탄**(push bombing)이라고 부른다.

셋째는 코드를 넣게 하는 방법이다(3). TV처럼 글자를 치기 어려운 기기는 짧은 코드를 띄우고, 사람이 휴대폰에서 그 코드를 넣어 주면 로그인된다. 이 편리한 길로 남의 기기를 들이게 하는 것이 **기기 코드 피싱**(device code phishing)이다. Microsoft가 2025년 2월에 알린 공격에서는 화상 회의 초대를 받은 사람들이 [회의 번호인 줄 알고 코드를 넣었다](https://www.microsoft.com/en-us/security/blog/2025/02/13/storm-2372-conducts-device-code-phishing-campaign/). 진짜 Microsoft 화면에서 자기 계정으로 로그인했으니 이상한 데가 없었다. 그런데 그 코드는 공격자의 기기가 띄운 것이었고, 로그인된 것도 그 기기였다.

### 사이에서

공격자의 서버가 사용자와 진짜 로그인 화면 사이에 끼어 앉아 양쪽의 말을 그대로 전하기도 한다(4). 사용자가 보는 것은 진짜 화면이고, 번호를 적으면 로그인도 정상으로 끝난다. 그런데 진짜 서버가 내준 세션이 가운데를 지나면서 공격자의 손에도 남는다. 가운데 끼어든다고 해서 **중간자 피싱**(adversary-in-the-middle)이라고 부른다.

2021년 9월부터 이어진 한 공격은 1만 곳이 넘는 조직을 노렸고(뚫린 수가 아니라 노린 수다), 세션을 훔친 지 [5분 만에 송금 사기를 시작한](https://www.microsoft.com/en-us/security/blog/2022/07/12/from-cookie-theft-to-bec-attackers-use-aitm-phishing-sites-as-entry-point-to-further-financial-fraud/) 경우도 있었다. 지금은 이 방식이 가장 흔하다. Microsoft가 2026년 [보고서](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/Microsoft-Digital-Defense-Report-2026-v1.1.pdf)에서 갈래를 나눈 피싱 가운데 45%를 차지했다.

### 뒤에서

로그인이 끝난 뒤에 세션만 훔쳐 가는 방법도 있다(5). 6장에서 정보 탈취 악성코드가 비밀번호와 함께 세션도 꺼내 간다고 했다. 2022년 12월 CircleCI에서 그 일이 일어났다. 한 엔지니어의 노트북에 들어온 악성코드가 [2단계 인증까지 마친 세션](https://circleci.com/blog/jan-4-2023-incident-report/)을 복사해 갔고, 공격자는 다른 곳에서 그 직원이 되어 고객들이 맡긴 비밀값을 빼냈다. 아무도 비밀번호나 번호를 다시 묻지 않았다. 이미 마친 일이기 때문이다.

세션은 파일에 섞여 나가기도 한다. 2023년에는 로그인 서비스 Okta의 고객들이 문제를 풀어 달라고 올린 기록 파일이 새었고, 공격자는 그 안에 든 세션으로 고객 다섯 곳의 로그인을 [가로챘다](https://sec.okta.com/articles/2023/11/unauthorized-access-oktas-support-case-management-system-root-cause/).

### 옆에서

마지막은 창구를 속여 로그인 화면을 아예 지나지 않는 길이다(6). 5장의 런던교통공사에서는 직원인 척한 사람의 부탁에 지원 창구가 비밀번호와 두 번째 인증을 새로 정해 주었다. 로그인을 아무리 단단하게 해도, 잃어버렸다는 말에 새 열쇠를 내주는 곳이 있으면 공격자는 그리로 간다.

### 그래도 번호는 없는 것보다 낫다

여섯 가지를 늘어놓고 나면 번호가 쓸모없어 보이지만 그렇지 않다. 여섯 모두 사람을 속이거나 남의 컴퓨터에 들어가는 품이 든다. 6장에서처럼 샌 비밀번호를 한꺼번에 넣어 보는 공격은 번호 하나에 거의 다 막힌다. 2019년 Google의 연구에서 문자로 보낸 번호는 프로그램이 저절로 벌이는 공격을 모두 막았고, 한꺼번에 뿌리는 피싱은 [96%를 막았다](https://security.googleblog.com/2019/05/new-research-how-effective-is-basic.html). 한 사람을 골라 노린 공격에서는 76%로 떨어졌고, 그 뒤로 중간자 피싱이 퍼졌으니 지금은 이보다 낮을 것이다(추론). 그러니 번호를 끄는 것이 아니라, 번호보다 나은 것으로 바꿔 가야 한다.

## 3. Passkey가 버티는 까닭

Cloudflare의 보안 키가 한 일을 휴대폰과 노트북도 할 수 있게 한 것이 Passkey다. 번호와 무엇이 다르기에 버틸까?

비밀번호와 번호는 상대에게 건네는 값이다. 건넬 수 있으니 엉뚱한 상대에게도 건네진다. Passkey로 로그인할 때는 건네는 것이 없다. 서버가 문제를 하나 내면, 민지의 휴대폰이 안에 든 열쇠로 답을 만들어 보낸다. [4장](/study/security/04-hash-encryption-signature)에서 본 서명이 그 답이다. 민지가 하는 일은 지문을 대는 것뿐이라 적어 줄 것도 불러 줄 것도 없다.

가짜 화면이 가운데서 문제와 답까지 그대로 전하면 어떨까? 여기서는 주소가 일을 한다. 열쇠는 만들 때의 주소에 묶여 있다. `farm.saessak.example`에서 만든 열쇠는 `farm-saessak.example`에서 답하지 않는다. 점 하나가 `-`로 바뀐 것을 민지의 눈은 놓쳐도 브라우저는 놓치지 않는다. 미국 국립표준기술연구소(NIST)는 이렇게 사람이 조심하는 데 기대지 않는 로그인을 [피싱에 강한 인증](https://pages.nist.gov/800-63-4/sp800-63b.html)이라고 부른다. 손으로 옮겨 적는 번호도, 휴대폰에서 누르는 승인도 여기에 들지 못한다.

원리의 나머지는 OAuth 스터디의 [26장](/study/oauth/26-passkey)에, 켜는 곳은 Keycloak 스터디의 [16장](/study/keycloak/16-mfa-passkey)에 있다. 여기서는 앞의 그림에 Passkey를 놓아 보자.

![Passkey를 요구하면 번호 중계, 승인 폭탄, 중간자 피싱은 막히고 기기 코드, 세션 훔치기, 창구 속이기는 남는 모습](/images/study-security/07-passkey-covers-light.png)
![Passkey를 요구하면 번호 중계, 승인 폭탄, 중간자 피싱은 막히고 기기 코드, 세션 훔치기, 창구 속이기는 남는 모습](/images/study-security/07-passkey-covers-dark.png)

초록 막대가 놓인 셋이 막힌다. 적을 번호가 없으니 중계할 것이 없고(1), 남이 시작한 로그인에 눌러 줄 단추도 없다(2). 사이에 낀 서버에서는 주소가 달라 로그인이 시작되지 않는다(4).

Passkey가 뚫렸다는 기사를 만나면 어디가 뚫렸다는 것인지 본다. 2025년 7월에는 한 보안 회사가 Passkey를 우회한 공격을 찾았다고 발표했다가, 여드레 뒤에 [틀렸다고 바로잡았다](https://expel.com/blog/an-important-update-and-apology-on-our-poisonseed-blog/). 비밀번호는 넘어갔지만 그다음 확인은 모두 실패했고 공격자는 들어오지 못했다. Cloudflare에서 본 것과 같은 결말이다.

그림에는 아직 주황 화살표가 셋 남아 있다. 기기 코드는 진짜 화면에 넣는 것이고(3), 세션은 로그인이 끝난 뒤에 도둑맞고(5), 창구는 로그인 화면 옆에 난 문이다(6). 아무리 좋은 열쇠도 열쇠를 댄 다음의 일과 열쇠를 대지 않는 문은 지켜 주지 못한다.

## 4. Passkey로도 안 되는 것

남은 셋에 5장에서 본 앱 연결을 더하면 넷이다. 넷 다 Passkey로 로그인하는 사람에게도 통하므로 저마다 다른 것으로 막는다.

| 남은 길 | Passkey가 못 막는 까닭 | 무엇으로 막나 |
|---|---|---|
| 훔친 세션 | 로그인이 이미 끝났다 | 짧게 끊기, 다시 묻기, 묶어 두기 |
| 기기 코드 | 진짜 화면에서 로그인한다 | 쓰지 않는 곳에서 끄기 |
| 앱 연결 | 스스로 허락한다 | 관리자가 받아들인 앱만 잇기 |
| 허술한 창구 | 열쇠를 새로 내준다 | 로그인만큼 까다롭게 등록받기 |

가운데 칸에 Passkey의 결함은 하나도 없다. 로그인이 끝난 뒤이거나, 로그인을 제대로 마친 사람이 하는 일이거나, 로그인 옆의 다른 문이다. 닫기 쉬운 것부터 보자.

### 쓰지 않는 길은 닫는다

기기 코드와 앱 연결은 사용자가 진짜 화면에서 스스로 허락하는 일이다. 그 순간에 가려내기 어려우니 길 자체를 줄인다. 앱 연결을 관리자가 받아들인 것으로 좁히는 설정은 5장 5절에 있고, 연결된 앱에서 벌어지는 일은 [18장](/study/security/18-saas-oauth)에서 다룬다.

기기 코드는 꺼 두는 것을 기본으로 한다. Microsoft도 이 방식을 되도록 [모두 막으라고](https://learn.microsoft.com/en-us/entra/identity/conditional-access/policy-block-authentication-flows) 권한다. 새싹농장에서 이것이 꼭 필요한 곳은 키보드가 없는 트랙터 단말기뿐이다. 그래서 단말기에만 남기고 나머지 앱에서는 끈다. 단말기에 붙일 대책은 OAuth 스터디의 [8장](/study/oauth/08-client-credentials-device-flow)에 자세히 있다.

우리가 끌 수 없는 곳도 있다. 명령줄 도구가 GitHub에 로그인할 때도 [이 방식을 쓰기](https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/authorizing-oauth-apps) 때문에, 개발자에게는 코드를 넣는 일이 낯설지 않다. 그래서 약속을 하나 정해 둔다. 내가 방금 띄운 코드만 넣는다. 메일이나 메신저로 받은 코드는 누가 보냈든 넣지 않는다.

### 훔친 세션으로 할 수 있는 일을 줄인다

세션을 훔친 공격자는 세션이 살아 있는 동안 그 사람과 똑같이 움직인다. Google의 메일과 문서는 한 번 로그인하면 [기본으로 14일](https://knowledge.workspace.google.com/admin/security/set-session-length-for-google-services?hl=ko)을 이어 간다. 훔친 사람에게도 길게는 그만큼의 시간이 생긴다. 그래서 먼저 수명을 줄인다. NIST는 다중 인증을 쓰는 로그인이라면 [적어도 하루에 한 번](https://pages.nist.gov/800-63-4/sp800-63b.html)은 다시 확인하고, 한 시간 동안 손대지 않으면 끝내라고 권한다. Google Workspace에서는 관리 콘솔의 `Google 세션 제어`에서 바꾸는데, 이 메뉴가 없는 요금제도 있다.

수명만으로는 모자란다. 2절의 송금 사기는 세션을 훔친 지 5분 만에 시작됐다. 그래서 자료를 한꺼번에 내주는 일이나 되돌릴 수 없는 일 앞에서는, 방금 로그인한 사람인지 다시 묻는다. CircleCI도 사고 뒤에 운영 시스템 앞에 [확인을 한 겹 더 두었다](https://circleci.com/blog/jan-4-2023-incident-report/). 세션을 도둑맞더라도 거기서는 멈추게 하려는 것이다.

새싹농장에서 먼저 붙일 곳은 소라가 쓰는 운영 화면이다. 모든 농장의 기록이 열리는 곳이기 때문이다. 6장에 이어 Spring Security로 만들면 이렇다. `spring-security-webauthn` 의존성이 필요하고, Spring Boot 4.2.1이 쓰는 Spring Security 7.2.1에서 돌려 보았다.

```kotlin
@Bean
fun filterChain(http: HttpSecurity): SecurityFilterChain {
    val passkeyToday = passkeyWithin(Duration.ofHours(12))
    val passkeyNow = passkeyWithin(Duration.ofMinutes(5))

    http {
        authorizeHttpRequests {
            authorize("/admin/farms/export", passkeyNow.hasRole("admin"))   // 내려받기
            authorize("/webauthn/register/**", passkeyNow.authenticated())  // Passkey 등록과 삭제
            authorize("/admin/**", passkeyToday.hasRole("admin"))
            authorize(anyRequest, authenticated)
        }
        formLogin { }
        webAuthn {
            rpId = "admin.saessak.example"
            allowedOrigins = setOf("https://admin.saessak.example")
        }
    }
    return http.build()
}

/** 정한 시간 안에 Passkey로 확인한 사람만 들여보낸다 */
private fun passkeyWithin(time: Duration) = AuthorizationManagerFactories.multiFactor<Any>()
    .requireFactor { it.webauthnAuthority().validDuration(time) }
    .build()
```

운영 화면은 열두 시간 안에 낸 Passkey로, 내려받기는 5분 안에 낸 Passkey로만 열린다. 열두 시간은 NIST가 가장 높은 등급의 로그인에 정한 한도이고, 5분은 예시 값이다. 손대지 않은 세션은 Spring Boot가 기본으로 30분 뒤에 끝내므로(`server.servlet.session.timeout`) 따로 적지 않았다. 로그인한 때를 바꿔 가며 눌러 보았다.

```text
비밀번호만 냈다        운영 화면         302 /login?factor.type=webauthn&factor.reason=missing
Passkey 뒤 20분       운영 화면         200
Passkey 뒤 20분       내려받기          302 /login?factor.type=webauthn&factor.reason=expired
Passkey 뒤 13시간     운영 화면         302 /login?factor.type=webauthn&factor.reason=expired
```

소라가 로그인하고 20분 뒤에 세션을 도둑맞았다고 하자. 공격자에게 농장 목록은 보인다. 그런데 모든 농장의 기록을 내려받으려 하면 Passkey를 다시 내라며 로그인 화면으로 돌려보낸다. 공격자에게는 그것이 없다. 소라였다면 지문을 한 번 대고, 누르던 내려받기로 돌아갔을 것이다.

구멍은 남아 있다. 소라가 지문을 댄 뒤 5분 동안은 같은 세션을 쥔 공격자도 함께 통과한다. 노트북에 들어앉은 악성코드라면 그때를 기다릴 수도 있다(추론). 그래서 훔친 세션이 다른 곳에서는 통하지 않게 묶어 두는 방법을 더한다. 5장의 1Password는 사고 뒤에 보안 도구를 갖춘 기기만 들어오게 했다. 일곱 명인 새싹농장은 더 간단하게, 운영 화면을 회사 망에서만 열리게 두었다. 밖에서 세션만 들고 있는 공격자에게는 화면이 뜨지 않는다.

브라우저도 이 일을 거들기 시작했다. Chrome은 2026년에 로그인을 그 컴퓨터에만 있는 열쇠에 [묶는 기능](https://blog.google/security/protecting-cookies-with-device-bound-session-credentials/)을 내놓았다. 쿠키를 복사해 가도 열쇠는 따라오지 않으니 곧 쓸모가 없어진다. Windows에서 시작해 [macOS로 넓혀 가고 있다](https://support.google.com/chrome/a/answer/10314655?hl=en). 사이트 쪽에서도 맞춰 주어야 하는 기능인데, Google Workspace는 Windows의 Chrome에서 [기본으로 켜 두었다](https://workspaceupdates.googleblog.com/2026/05/prevent-account-takeovers-with-DBSC-now-generally-available-in-the-Chrome-browser-for-Windows.html). 세션 대신 토큰을 쓰는 앱에서 같은 일을 하는 방법은 OAuth 스터디의 [16장](/study/oauth/16-token-protection)에 있다.

### 새 열쇠를 내주는 문

위의 코드에서 둘째 규칙은 시험하다가 더한 것이다. 이 줄을 빼고 비밀번호만 아는 사람으로 로그인해 보았다. 운영 화면은 열리지 않았다. 그런데 자기 Passkey를 새로 등록하는 것은 막지 않았고, 그 Passkey로 다시 로그인하니 운영 화면이 열렸다. 주인이 등록해 둔 Passkey를 지울 수도 있었다. 앞문에 좋은 자물쇠를 달고, 열쇠 깎는 기계는 문밖에 둔 셈이다. 그래서 등록하고 지우는 일도 방금 Passkey로 확인한 사람에게만 열어 준다.

이 규칙이 있으면 첫 열쇠는 스스로 등록하지 못한다. 운영 화면을 쓰는 사람은 몇 되지 않으니, 계정을 만들어 줄 때 옆에 앉아 함께 등록하는 절차를 따로 둔다. 열쇠를 모두 잃은 사람도 마찬가지다. 걸려 온 전화로는 풀지 않고 5장 5절의 창구 순서를 따른다.

사람이 앉아 있든 화면으로 되어 있든, 새 열쇠를 내주는 곳은 모두 창구다. Microsoft는 앞의 [보고서](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/Microsoft-Digital-Defense-Report-2026-v1.1.pdf)에서, 로그인이 단단해지면 공격자는 새로 입사할 때와 계정을 되찾을 때를 노린다고 적었다. 그 두 자리는 아직 문자나 메일로 보낸 번호에 기대기 때문이다.

## 5. 들여오는 순서

바꿀 로그인은 두 가지다. 일곱 명이 쓰는 회사 계정과 농장주들이 새싹농장에 로그인하는 계정이다. 회사 계정부터 한다. 사람이 일곱이라 이번 주에 끝낼 수 있고, 하나만 뚫려도 모든 농장이 걸려 있기 때문이다. 어떤 문이 있는지는 6장 5절에서 이미 적어 두었다. 떠난 사람의 계정을 거두는 일은 [8장](/study/security/08-secrets-and-leftover-access)으로 미루고, 지금 있는 사람의 로그인을 바꿔 보자.

### 이번 주에는 회사 계정

첫날에는 잃었을 때를 정한다. 한 사람에게 열쇠를 둘씩 둔다. 하나는 날마다 쓰는 노트북에, 하나는 서랍에 넣어 둘 보안 키에 만든다. 서비스가 주는 복구 코드는 종이에 적어 따로 둔다. 이렇게 해 두면 하나를 잃어도 창구에 부탁할 일이 없다. 열쇠를 다 잃었다는 전화가 드물어지니, 그런 전화가 오면 그것부터 이상하게 들린다.

그다음에는 메일, AWS, GitHub의 차례로 등록한다. 메일이 먼저인 것은 다른 서비스의 비밀번호 재설정 링크가 모두 메일로 오기 때문이다. 메일이 열리면 나머지도 따라 열린다. 같은 서비스 안에서는 관리자 계정이 먼저다.

등록을 마치면 약한 방식을 닫는다. 번호로 로그인하는 길이 남아 있으면 가짜 화면은 Passkey 대신 번호를 물으면 그만이다. 로그인 서비스를 파는 Okta가 계정을 노린 공격 6,000여 건에 대 보았더니, Passkey를 등록하게만 했을 때는 88%, 앱에 들어갈 때마다 요구하면 [99.75%가 막혔을 것](https://www.okta.com/newsroom/articles/phishing-is-a-trap-passkeys-arent/)이라고 한다. 회사 스스로 한 계산이고 방법은 밝히지 않았지만, 등록과 요구가 다르다는 것은 보여 준다. 닫는 자리는 서비스마다 다르다.

| 계정 | 여는 곳 | 고를 것 |
|---|---|---|
| Google Workspace | `보안`, `인증`, `2단계 인증` | `보안 키만` |
| AWS IAM Identity Center | `Settings`, `Authentication` | `Security keys and built-in authenticators` |
| GitHub 조직 | `Authentication security` | `Only allow secure two-factor methods` |

Google의 `보안 키만`은 [Passkey도 함께 받는다](https://knowledge.workspace.google.com/admin/security/deploy-2-step-verification?hl=ko). 같은 화면의 `보안 코드`는 만들지 못하게 둔다. 보안 키를 눌러 번호를 만드는 기능이라, 켜 두면 Dropbox의 자리로 돌아간다. [AWS](https://docs.aws.amazon.com/singlesignon/latest/userguide/how-to-configure-mfa-types.html)에서는 인증 앱을 빼고 표에 적은 것만 남긴다.

GitHub은 사정이 다르다. 조직의 설정이 [막아 주는 것은 문자까지](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-two-factor-authentication-for-your-organization/requiring-two-factor-authentication-in-your-organization)다. 2단계 인증을 켜려면 인증 앱이나 문자를 [먼저 등록해야](https://docs.github.com/en/authentication/securing-your-account-with-two-factor-authentication-2fa/configuring-two-factor-authentication) 하므로, 번호를 적는 길이 하나는 남는다. 이 틈은 약속으로 메운다. Passkey를 등록한 뒤에는 아무도 GitHub에 번호를 적지 않기로 한다. 번호를 적을 일이 없는 사람에게 번호를 묻는 화면이 뜨면, 그 화면이 곧 경고다.

### 문자 번호를 끊는 날

회사 계정이 끝나면 농장주의 차례다. 농장주에게서 문자로 받는 번호를 하루아침에 거둘 수는 없다. 그렇다고 날을 정하지 않으면 "당분간"은 끝나지 않는다. Microsoft의 회사용 로그인 서비스 Entra ID가 본보기가 된다. 2026년 9월 1일부터 조직마다 차례로, 문자나 음성으로 로그인하던 사람에게 Passkey를 등록하라고 안내하기 시작했다. 직접 보내 주던 문자와 음성 인증은 [2027년 2월 1일에 끝난다](https://www.microsoft.com/en-us/security/blog/2026/07/13/microsoft-entra-id-security-updates-passkeys-are-the-default-authentication-method-in-entra-id/). 옮길 시간으로 다섯 달을 주면서 끝나는 날은 처음부터 못 박아 두었다.

새싹농장도 같은 모양으로 한다. 먼저 Passkey를 권하고, 되돌릴 수 없는 일 앞에서 요구하고, 문자 번호를 끊는 날을 미리 알린다. 옮기는 순서는 OAuth 스터디 26장의 6절에 있다. Passkey를 쓸 수 없는 사람에게는 승인 단추 대신 화면에 뜬 숫자를 맞춰 넣는 앱을, 그것도 어려우면 문자를 남긴다. 미국 사이버보안 기관 CISA가 권하는 [차례](https://www.cisa.gov/cybersecurity-performance-goals-2-0-cpg-2-0)도 그렇다.

### 들여오고 나면 보이는 것

Passkey만 받는 계정에서는 이상한 일이 또렷해진다. 비밀번호는 맞았는데 Passkey에서 멈춘 로그인이 보이면, 누군가 그 비밀번호를 알고 있다는 뜻이다. Cloudflare가 비밀번호를 적은 세 사람을 찾아낸 것도 [이 기록에서였다](https://blog.cloudflare.com/2022-07-sms-phishing-attacks/). 막혔으니 됐다고 지나치지 말고, 비밀번호를 바꾸고 열려 있던 세션을 끊는다.

새 Passkey가 등록됐다는 알림과, 로그인한 기록 없이 낯선 곳에서 쓰이는 세션도 함께 본다. CircleCI의 공격자는 노트북에 들어온 지 엿새 만에 자료를 빼냈고, 회사는 그로부터 이레 뒤에 고객의 연락을 받고서야 조사를 시작했다. 무엇을 알림으로 만들지는 [27장](/study/security/27-detection)에서 고른다.

::: tip 오늘 할 수 있는 것
- 회사 메일 계정에 Passkey를 두 개 등록한다. 하나는 지금 쓰는 노트북, 다른 하나는 휴대폰이나 보안 키다.
- GitHub 조직의 `Authentication security`에서 `Only allow secure two-factor methods`를 켠다. 문자를 등록해 둔 사람은 조직의 저장소에 들어오지 못하게 되므로 먼저 알린다.
- 운영 화면에 로그인해 두고 다음 날 내려받기를 눌러 본다. 아무것도 묻지 않고 받아지면 거기가 다시 물어야 할 자리다.
:::

::: tip 핵심 정리
- 결말을 가르는 것은 속은 사람이 있었느냐가 아니라, 속은 뒤에 무엇이 남아 있었느냐다.
- 공격자가 바라는 것은 번호가 아니라 세션이다. 번호, 승인, 코드처럼 사람이 건네는 것은 모두 넘어갈 수 있다. 그래도 번호는 없는 것보다 훨씬 낫다.
- Passkey는 건넬 것이 없고 주소가 다르면 답하지 않는다. 그래서 번호 중계, 승인 폭탄, 중간자 피싱을 막는다.
- 훔친 세션, 기기 코드, 앱 연결, 허술한 창구는 따로 막는다. 세션은 짧게 끊고 중요한 일 앞에서 다시 묻고, 쓰지 않는 길은 닫는다.
- 열쇠를 둘씩 두고 관리자부터 옮긴다. 약한 방식이 남아 있으면 공격자는 그리로 오므로, 없앨 날을 정한다.
:::

::: details 확인 문제
1. 어느 회사가 모든 직원에게 하드웨어 보안 키를 나눠 주었다. 로그인할 때 키의 단추를 누르면 여섯 자리 숫자가 나오고, 직원은 그것을 화면에 적는다. 이 회사는 1절의 두 회사 가운데 어느 쪽에 가까운가? 무엇을 바꾸겠는가?
2. 동료의 노트북에서 정보 탈취 악성코드가 나왔다. 동료는 "우리는 Passkey로만 로그인하니 샐 비밀번호도 없다. 노트북만 새로 설치하면 된다"고 말한다. 무엇부터 하겠는가?
3. 개발자가 메신저로 부탁을 받았다. 새 배포 도구를 잇는 중이니, GitHub의 기기 연결 화면을 열고 코드 하나를 넣어 달라는 것이다. 주소는 진짜 GitHub이고 이 개발자는 Passkey를 쓴다. 넣으면 무슨 일이 일어나는가? 어느 고리를 끊었어야 하는가?

**답 가이드**
1. Twilio 쪽이다. 키에서 나온 숫자라도 사람이 옮겨 적으면 가짜 화면에도 그대로 옮겨 적는다. Dropbox에서 일어난 일이다. 같은 키를 Passkey나 보안 키로 등록해 키가 직접 답하게 하고, 숫자를 받는 방식은 로그인 설정에서 닫는다.
2. 세션부터 끊는다. 비밀번호가 없어도 악성코드는 로그인을 마친 세션을 가져간다. 깨끗한 다른 기기에서 그 사람의 계정을 모두 로그아웃시키고, 노트북에 있던 토큰과 키를 폐기한다([8장](/study/security/08-secrets-and-leftover-access)). 그사이 무엇을 내려받았는지, 새로 등록된 Passkey가 있는지 기록에서 본다. 노트북에는 흔적이 남아 있으니 사본을 뜬 다음에 새로 설치한다.
3. 코드를 띄운 쪽의 프로그램이 그 개발자로 GitHub에 로그인된다. 화면이 진짜라서 Passkey도 주소 확인도 걸리지 않는다. 끊을 자리는 코드를 넣기 전이다. 내가 방금 띄운 코드가 아니면 넣지 않는다. 이미 넣었다면 GitHub 설정의 연결된 앱 목록에서 그 앱을 끊는다. 저장소를 내려받은 일은 GitHub의 감사 기록(audit log) 화면에 [나오지 않으므로](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/audit-log-events-for-your-organization), 그 계정이 볼 수 있던 저장소는 모두 읽혔다고 보고 거기 적힌 비밀값을 바꾼다.
:::

## 다음 챕터

[새어 나간 비밀값과 남아 있는 권한](/study/security/08-secrets-and-leftover-access)에서는 사람이 아니라 프로그램이 쓰는 열쇠를 본다. 프로그램은 지문을 댈 수 없어서, 열쇠를 어딘가에 적어 두어야 한다.
