---
title: "사고 연표"
description: "이 스터디에 나온 사고 112건을 때 순서로 놓고 들어온 길과 볼 장을 적었다. 맨 처음 문을 연 것이 무엇이었는지 갈래로 세어 본 결과도 함께 싣는다."
date: 2026-12-22
tags: [보안, 사고 연표, 사고 분석, 부록]
prev: /study/security/32-capstone
next: /study/security/appendix-checklists
---

# 사고 연표

이 스터디에 나온 사고를 때 순서로 모았다. 처음부터 읽는 쪽이 아니다. 이름은 기억나는데 어느 장에서 보았는지 모를 때, 또는 어느 해에 무슨 일이 있었는지 훑어보고 싶을 때 편다.

## 읽는 법

한 줄이 사고 하나다. "들어온 길"에는 공격자가 맨 처음 지나온 문을 적었다. [2장](/study/security/02-attack-chain)에서 본 사슬의 첫 고리다. 들어온 다음에 무슨 일이 있었는지와 그 근거는 "볼 장"에 있다. 본문이 말하지 않은 때나 길을 여기서 보탠 줄에는 "들어온 길" 칸에 출처를 걸어 두었다. 본문에 해만 나오는 사고의 달은 그 장에 걸린 출처에서 옮겼다.

"때"에는 공격자가 들어왔거나 자료가 나간 때를 적었다. 여러 해에 걸친 사고는 시작한 해에 두었다. 그날을 알 수 없으면 알아챈 때나 세상에 알려진 때를 적고, 그렇다고 밝혔다.

이름이나 들어온 길에 이런 말이 붙은 줄이 있다.

- 공격자 없음: 누가 뚫고 들어온 것이 아니라 실수나 결함으로 자료를 잃거나 남에게 보였다. 무엇이 잘못됐는지를 함께 적었다.
- 연구자가 찾음, 기자가 알림: 열려 있던 것을 바깥 사람이 찾아 알려 주었다. 나쁜 뜻으로 들어온 사람이 있었는지는 확인되지 않았다.
- 막아 냄: 공격은 있었지만 노리던 것을 내주지 않았다.
- 소송 중: 회사가 정부의 처분이나 규제 기관의 주장을 법원에서 다투고 있다. 들어온 길은 기관이 밝힌 대로 적었다.
- 수사 중, 재판 전: 아직 가려지지 않은 일이다.
- 공소장의 주장, 보도, 업체 조사: 누가 한 말인지를 적었다. 재판에서 정해졌거나 당사자가 확인해 준 것은 아니다.
- 추정: 조사한 쪽도 그랬을 것으로 볼 뿐 확정하지는 못했다.
- 알려지지 않음: 공식 발표에 들어온 길이 나오지 않는다.

국내에서는 2026년 가을에도 사고가 잇따랐다. 10월 중순까지 확인된 금융회사만 [열여섯 곳](https://www.fsc.go.kr/no010101/87927)이다. 이 글을 쓴 12월 22일에 아직 조사 중이라 본문에서 다루지 않았고, 그래서 여기에도 없다.

## 들어온 길을 세어 보면

줄은 모두 112개다. 그 가운데 13개는 공격자가 없거나 확인되지 않았다. 나머지 99개를 맨 처음 문을 연 것으로 나누면 이렇다.

| 문을 연 것 | 사고 수 | 볼 장 |
|---|---:|---|
| 훔쳤거나 남아 있던 열쇠 | 33 | [6장](/study/security/06-stolen-credentials), [7장](/study/security/07-mfa-bypass-passkey), [8장](/study/security/08-secrets-and-leftover-access), [18장](/study/security/18-saas-oauth) |
| 사람을 속인 말과 화면 | 15 | [5장](/study/security/05-social-engineering), [7장](/study/security/07-mfa-bypass-passkey) |
| 빌드와 가져다 쓴 코드 | 16 | [12장](/study/security/12-dependency-supply-chain), [13장](/study/security/13-ci-cd), [24장](/study/security/24-mcp-skills-config), [26장](/study/security/26-model-supply-chain) |
| 남이 만든 프로그램의 취약점 | 12 | [10장](/study/security/10-injection-rce), [11장](/study/security/11-late-patch) |
| 스스로 짠 코드와 설정의 빈틈 | 8 | [9장](/study/security/09-broken-access-control), [10장](/study/security/10-injection-rce), [14장](/study/security/14-cloud-misconfiguration), [15장](/study/security/15-ssrf) |
| 안에서 일하던 사람 | 2 | [3장](/study/security/03-who-and-why) |
| 알려지지 않았거나 저마다 다름 | 13 | [17장](/study/security/17-lateral-movement), [28장](/study/security/28-incident-response), [29장](/study/security/29-korean-incidents) |

첫 줄의 열쇠는 비밀번호만이 아니다. 로그인을 마친 세션, 토큰, 접속키, 인증서가 모두 들어간다. 셋에 하나꼴로 공격자는 문을 부수지 않고 맞는 열쇠로 열었다. 셋째 줄과 넷째 줄은 헷갈리기 쉽다. 셋째는 누가 코드나 빌드에 나쁜 것을 일부러 섞은 것이고, 넷째는 실수로 생긴 구멍을 파고든 것이다.

첫 줄의 서른셋을 하나씩 들여다보면 아홉은 쓸 일이 끝났거나 바꿨어야 하는데 살아 있던 열쇠다. 하루짜리 행사에서 받은 권한, 쓰지 않던 VPN 계정, 떠난 사람이 쥐고 나간 서명키, 끝난 외주에 내준 접속키가 그렇다. 이런 문은 새 도구를 들이지 않아도 닫을 수 있다(추론). 무엇을 내주었는지 적고 거둘 날을 정하면 된다. 그래서 [점검표 모음](/study/security/appendix-checklists)도 사람과 계정부터 시작한다.

셀 때는 이렇게 했다.

1. 한 줄을 하나로 셌다. 2,773곳이 자료를 잃은 MOVEit도 하나다.
2. 두 갈래에 걸치면 맨 처음 문을 연 것 하나로만 셌다. 1Password의 개발자는 속아서 남의 코드를 실행했고 토큰은 그다음에 빼앗겼으니 둘째 줄이다. 만든 사람이 속아서 시작된 chalk와 axios도 둘째 줄에 넣었다.
3. 맞는 열쇠로 열렸으면 그 열쇠를 어떻게 얻었는지 몰라도 첫 줄에 넣었다. 골프존과 티빙이 그렇다. 계정에 들어간 방법부터 알 수 없는 Drift는 맨 아랫줄이다.
4. 막아 낸 공격 둘은 공격자가 두드린 문으로 셌다.
5. 첫 줄 가운데 남아 있던 열쇠로 본 아홉은 드리즐리, 콜로니얼 파이프라인, Cloudflare 사내 위키, 미국의 한 주 정부 기관, KT 가짜 기지국, 쿠팡, Klue, 끝난 업체를 믿던 AWS 역할들, 바라쿠다다.

이 숫자를 세상의 비율로 읽으면 안 된다. 여기 모인 것은 장마다 이야기하려고 고른 사고다. 유출 2만 건쯤을 센 Verizon의 2026년 보고서에서는 취약점 악용이 31%로 맨 앞이고 훔친 로그인은 13%다. 그 표는 [3장](/study/security/03-who-and-why) 5절에 있다. 여기서 볼 것은 순위가 아니라 어느 갈래도 비어 있지 않다는 점이다. [32장](/study/security/32-capstone) 1절의 셈과도 수가 다르다. 거기서는 사슬 그림으로 끝까지 따라간 사고만 세었고, 여기서는 한 줄로 지나간 사고까지 모두 세었다.

## 2020년까지

맨 위의 둘은 누가 뚫어서 드러난 사고가 아니다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 2013년 11월~2023년 4월 | 토요타의 차량 자료 | 공격자 없음, 잘못 연 클라우드 | [2장](/study/security/02-attack-chain) |
| 2014년 10월~2019년 5월 | 퍼스트 아메리칸(기자가 알림) | 번호만 바꾸면 열리는 링크 | [9장](/study/security/09-broken-access-control) |
| 2018년 2월 공개 | 테슬라 | 비밀번호 없는 관리 화면 | [16장](/study/security/16-container-kubernetes) |
| 2019년 3월 | Capital One | 잘못 설정된 웹 방화벽 | [15장](/study/security/15-ssrf) |
| 2019년~2024년 | LockBit(공소장의 주장) | 공격한 사람마다 다름 | [3장](/study/security/03-who-and-why) |
| 2020년 봄~12월 | SolarWinds | 빌드 도중에 끼워 넣은 코드 | [12장](/study/security/12-dependency-supply-chain) |
| 2020년 7월 | 드리즐리 | 돌려 쓴 비밀번호, 남은 권한 | [14장](/study/security/14-cloud-misconfiguration) |

토요타의 설정은 9년 5개월, 퍼스트 아메리칸의 링크는 네 해 반 넘게 열려 있었다. 자료가 보이기만 해서는 멈추는 것이 없으니 이렇게 오래간다.

## 2021년

시작한 해에 놓았더니 여러 해에 걸친 일이 2021년에 몰렸다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 적어도 2021년부터 | 여러 나라의 통신사와 정부 | 이미 알려진 취약점 | [3장](/study/security/03-who-and-why) |
| 1월 | 펠로톤(연구자가 찾음) | 로그인을 묻지 않던 API | [9장](/study/security/09-broken-access-control) |
| 4월 1일까지 두 달 | Codecov | 공개 이미지에 남은 접속키 | [13장](/study/security/13-ci-cd) |
| 4월 29일~5월 12일 | 콜로니얼 파이프라인 | 쓰지 않던 VPN 계정 | [6장](/study/security/06-stolen-credentials), [19장](/study/security/19-ransomware) |
| 6월 | UNC2903이 노린 서버들 | DB 관리 도구의 취약점 | [15장](/study/security/15-ssrf) |
| 7월~2022년 11월 | Yanluowang 랜섬웨어 | 접근 중개인이 넘긴 로그인 | [3장](/study/security/03-who-and-why) |
| 8월 6일~2025년 4월 | SK텔레콤(소송 중) | 알려지지 않음 | [17장](/study/security/17-lateral-movement), [29장](/study/security/29-korean-incidents), [4장](/study/security/04-hash-encryption-signature) |
| 9월부터 | 1만 곳 넘게 노린 피싱 | 가운데 끼어 챙긴 세션 | [7장](/study/security/07-mfa-bypass-passkey) |
| 12월 | Log4Shell | 로그 라이브러리의 취약점 | [10장](/study/security/10-injection-rce) |

SK텔레콤에 들어온 공격자는 3년 8개월을 머물렀다. 첫 줄은 2025년 8월에 열세 나라가 함께 낸 권고문에 나온 일이다. 권고문은 적어도 2021년부터 이어진 일이라고 적었다.

## 2022년

여름부터 가을까지 사람을 속여 로그인을 받아 내려는 공격이 넷 이어진다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 2월 | 미국의 한 연방 기관 | [고치지 않은 Log4Shell](https://www.cisa.gov/news-events/alerts/2022/11/16/cisa-and-fbi-release-advisory-iranian-government-sponsored-apt-actors-compromising-federal-network) | [16장](/study/security/16-container-kubernetes) |
| 7월 중순~8월 9일 | Twilio | 가짜 화면에 적은 로그인 | [7장](/study/security/07-mfa-bypass-passkey) |
| 7월 20일 | Cloudflare(막아 냄) | 가짜 화면에 적은 비밀번호 | [7장](/study/security/07-mfa-bypass-passkey), [5장](/study/security/05-social-engineering) |
| 9월 | Uber | 되풀이해 보낸 승인 요청 | [7장](/study/security/07-mfa-bypass-passkey) |
| 9월 | 옵터스(소송 중) | 쓰지 않던 API의 권한 오류 | [9장](/study/security/09-broken-access-control) |
| 9월~2025년 7월 | 온나라 | [남의 인증서로 연 원격접속](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156721907) | [3장](/study/security/03-who-and-why), [29장](/study/security/29-korean-incidents) |
| 10월 | Dropbox | 가짜 화면에 적은 일회용 번호 | [7장](/study/security/07-mfa-bypass-passkey) |
| 12월 | CircleCI | 노트북에서 복사한 세션 | [7장](/study/security/07-mfa-bypass-passkey), [5장](/study/security/05-social-engineering) |

Twilio와 Cloudflare는 같은 달에 같은 모양의 문자를 받았다. 한쪽만 뚫린 까닭은 보안 키에 있고, 그 이야기로 [7장](/study/security/07-mfa-bypass-passkey)이 시작한다.

## 2023년

사람이 AI에 넣은 글에서 난 일이 2023년 3월에 처음 나온다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 3월 | 언론사 기사에 심은 코드 | 보안 인증 프로그램의 취약점 | [3장](/study/security/03-who-and-why) |
| 3월 | 챗GPT에 보인 남의 대화 제목 | 공격자 없음, 라이브러리 결함 | [22장](/study/security/22-ai-data-leak) |
| 3월 | 한 대기업의 챗GPT 입력(보도) | 공격자 없음, 붙여 넣은 코드 | [22장](/study/security/22-ai-data-leak) |
| 4월~9월 | 23andMe | 돌려 쓴 비밀번호 | [6장](/study/security/06-stolen-credentials) |
| 4월부터 | ALPHV와 손잡은 협상가 | 협상을 맡은 사람이 넘긴 정보 | [3장](/study/security/03-who-and-why) |
| 5월 | MOVEit | 파일 전송 제품의 취약점 | [19장](/study/security/19-ransomware) |
| 6월 | Microsoft의 링크(연구자가 찾음) | 저장소 전체를 연 공유 링크 | [14장](/study/security/14-cloud-misconfiguration) |
| 9월~10월 | Okta 고객 지원 | 기록 파일에 든 세션 | [7장](/study/security/07-mfa-bypass-passkey) |
| 10월 28일 | 영국 국립도서관 | [원격 접속 서버(추정)](https://www.bl.uk/home/british-library-cyber-incident-review-8-march-2024.pdf) | [19장](/study/security/19-ransomware) |
| 11월 | Cloudflare 사내 위키 | 바꾸지 않고 빠뜨린 토큰 | [8장](/study/security/08-secrets-and-leftover-access) |
| 11월 22일 | 골프존 | 훔친 직원 VPN 계정 | [2장](/study/security/02-attack-chain), [29장](/study/security/29-korean-incidents) |
| 11월 말 | Microsoft 회사 메일 | [시험용 계정의 흔한 비밀번호](https://www.microsoft.com/en-us/msrc/blog/2024/01/microsoft-actions-following-attack-by-nation-state-actor-midnight-blizzard/) | [6장](/study/security/06-stolen-credentials) |

Okta의 사고는 한 달 뒤 Cloudflare로 [이어졌다](https://blog.cloudflare.com/thanksgiving-2023-security-incident/). Cloudflare는 Okta에서 샜을 수 있는 값 수천 개를 바꾸면서 몇을 빠뜨렸고, 그 가운데 토큰 하나가 사내 위키를 열었다.

## 2024년

### 1월에서 6월

열 줄 가운데 다섯이 국내에서 난 일이다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 2월 | Change Healthcare | [다중 인증 없던 원격 접속](https://docs.house.gov/meetings/IF/IF02/20240501/117242/HHRG-118-IF02-Wstate-WittyS-20240501-U5.pdf) | [19장](/study/security/19-ransomware) |
| 2월 공개 | 미국의 한 주 정부 기관 | [퇴사한 관리자의 계정](https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-046a) | [8장](/study/security/08-secrets-and-leftover-access) |
| 3월 | 영훈의료재단 | 홈페이지의 SQL 삽입 | [10장](/study/security/10-injection-rce), [4장](/study/security/04-hash-encryption-signature) |
| 3월 | xz | 여러 해 신뢰를 얻은 관리자 | [12장](/study/security/12-dependency-supply-chain) |
| 3월쯤 | HD현대 계열 | [기기 관리 서버의 취약점](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12414) | [29장](/study/security/29-korean-incidents) |
| 3월에 찾음 | KT 서버의 악성코드 | [파일 올리기의 빈틈(추정)](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156737260) | [29장](/study/security/29-korean-incidents) |
| 4월 | 정부24 | 공격자 없음, 소스코드의 오류 | [25장](/study/security/25-no-attacker) |
| 4월, 11월 | 국내 한 회사(130만 명) | [2022년에 공개된 취약점](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12242) | [17장](/study/security/17-lateral-movement) |
| 4월 11일~2025년 9월 | 미국의 한 정부 기관 | 웹 서버, 방법은 모름 | [17장](/study/security/17-lateral-movement) |
| 봄 | Snowflake를 쓰던 회사들 | 악성코드가 모은 비밀번호 | [6장](/study/security/06-stolen-credentials) |

KT의 줄은 그해에 알려지지 않았다. 스스로 찾아 치우고 신고하지 않은 것이 이듬해 다른 사고를 조사하다가 드러났다.

### 7월에서 12월

런던교통공사와 Salesforce의 줄은 회사 사람인 척한 연락에서 시작했다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 7월 11일 | GeoServer를 쓰던 연방 기관 | 11일 전에 알려진 취약점 | [11장](/study/security/11-late-patch) |
| 8월, 2025년 2월 | 대교 | 관계사 홈페이지 파일 올리기 | [10장](/study/security/10-injection-rce), [29장](/study/security/29-korean-incidents) |
| 8월 31일~9월 3일 | 런던교통공사 | 속아서 초기화한 지원 창구 | [5장](/study/security/05-social-engineering), [7장](/study/security/07-mfa-bypass-passkey) |
| 10월부터 | Salesforce를 쓰는 회사들 | 전화에 속아 연결한 앱 | [5장](/study/security/05-social-engineering) |
| 10월 8일~2025년 9월 | KT 가짜 기지국(소송 중) | 사라진 기지국의 인증서 | [29장](/study/security/29-korean-incidents) |
| 12월 | PowerSchool | [새어 나간 지원 사이트 로그인](https://www.edweek.org/technology/what-schools-should-know-about-the-powerschool-data-breach/2025/01) | [19장](/study/security/19-ransomware) |

KT의 이 줄은 앞의 서버 사고와 다른 일이다. 2020년에 사라진 작은 기지국의 인증서가 네 해를 훌쩍 넘겨 문을 열었고, 열한 달 동안 들키지 않았다.

## 2025년

### 1월에서 6월

열네 줄 가운데 여덟이 국내에서 난 일이다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 1월 | 듀오정보 | [악성코드로 얻은 DB 계정](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12010) | [29장](/study/security/29-korean-incidents) |
| 1월, 2월에 알아챔 | GS리테일 | 돌려 쓴 비밀번호 | [6장](/study/security/06-stolen-credentials), [29장](/study/security/29-korean-incidents) |
| 2월 | Bybit | [지갑 업체 개발자의 자격 증명](https://www.bybit.com/en/press/post/bybit-confirms-security-integrity-amid-safe-wallet-incident-no-compromise-in-infrastructure-blt9986889e919da8d2) | [3장](/study/security/03-who-and-why) |
| 2월에 알려짐 | 기기 코드 피싱 | 회의 번호로 알고 넣은 코드 | [7장](/study/security/07-mfa-bypass-passkey) |
| 3월 | 티머니 | 다른 곳에서 훔친 비밀번호 | [6장](/study/security/06-stolen-credentials) |
| 3월 | tj-actions | 공격자가 옮긴 액션의 태그 | [13장](/study/security/13-ci-cd) |
| 3월~8월 | Salesloft Drift | 업체의 GitHub, 방법은 모름 | [18장](/study/security/18-saas-oauth) |
| 4월 14일~11월 | 쿠팡(소송 중) | 퇴사한 개발자가 쥔 서명키 | [29장](/study/security/29-korean-incidents), [4장](/study/security/04-hash-encryption-signature), [1장](/study/security/01-what-security-protects) |
| 4월 17일 | Marks & Spencer | [실제 인물인 척한 사칭](https://committees.parliament.uk/oralevidence/16269/html) | [5장](/study/security/05-social-engineering) |
| 5월에 알아챔 | 디올, 티파니 | [전화에 속아 내준 접근 권한](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11817) | [5장](/study/security/05-social-engineering), [18장](/study/security/18-saas-oauth) |
| 5월 11일에 드러남 | 코인베이스 | 돈을 받은 고객 지원 인력 | [3장](/study/security/03-who-and-why) |
| 6월 9일, 8월 | 예스24 랜섬웨어 두 차례 | 알려지지 않음 | [1장](/study/security/01-what-security-protects), [19장](/study/security/19-ransomware) |
| 6월 9일~13일 | 루이비통 | [악성코드가 훔친 직원 계정](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11817) | [18장](/study/security/18-saas-oauth), [29장](/study/security/29-korean-incidents) |
| 6월 | 아이스크림미디어 | 관리자 로그인, 경위는 모름 | [9장](/study/security/09-broken-access-control), [27장](/study/security/27-detection) |

GS리테일과 티머니는 같은 방법에 당했다. 다른 곳에서 샌 비밀번호를 로그인 화면에 수없이 넣어 보는 것이다. 막는 법은 [6장](/study/security/06-stolen-credentials)에 있다.

### 7월에서 9월

들어온 길을 모르는 줄이 넷이나 된다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 7월 | Replit | 공격자 없음, 나누지 않은 DB | [25장](/study/security/25-no-attacker) |
| 7월 | SGI서울보증 | 알려지지 않음 | [19장](/study/security/19-ransomware) |
| 7월 | LG유플러스 서버(수사 중) | 알려지지 않음 | [28장](/study/security/28-incident-response), [29장](/study/security/29-korean-incidents) |
| 8월 14일~27일 | 롯데카드 | 패치가 빠진 서버 한 대 | [11장](/study/security/11-late-patch), [29장](/study/security/29-korean-incidents) |
| 8월 | Nx | 빌드에서 명령이 된 PR 제목 | [13장](/study/security/13-ci-cd), [12장](/study/security/12-dependency-supply-chain) |
| 8월 뒤 | 보고서가 이름을 가린 회사 | 저절로 갱신된 편집기 확장 | [14장](/study/security/14-cloud-misconfiguration) |
| 8월 공개 | Storm-0501이 노린 대기업 | 알려지지 않음 | [17장](/study/security/17-lateral-movement), [19장](/study/security/19-ransomware) |
| 9월 8일 | chalk와 debug | 속아서 빼앗긴 배포 계정 | [1장](/study/security/01-what-security-protects), [12장](/study/security/12-dependency-supply-chain) |
| 9월 | postmark-mcp | 남이 만든 MCP 서버의 새 판 | [24장](/study/security/24-mcp-skills-config) |
| 9월~2026년 10월 | 국내 90여 곳(재판 전) | [웹사이트의 취약점(혐의)](https://www.mt.co.kr/tech/2026/10/27/2026102620113567681) | [3장](/study/security/03-who-and-why) |
| 9월 29일 | 아사히 그룹 | 거점의 장비, 방법은 모름 | [19장](/study/security/19-ransomware) |

그 가운데 LG유플러스에서는 관련된 서버들이 다시 설치되거나 폐기된 뒤라 조사단도 길을 밝히지 못했다. 8월의 Nx와 그다음 줄은 이어진 이야기다. Nx의 이름으로 올라온 악성 판이 이름을 가린 회사의 편집기에서 돌았다.

### 10월에서 12월

앞의 두 줄은 업체에 내준 열쇠에서 시작했다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 10월 19일 | 아스쿨 | 외주 업체의 관리자 계정 | [19장](/study/security/19-ransomware) |
| 11월 | Gainsight | 두 해 넘게 묵은 토큰 | [18장](/study/security/18-saas-oauth) |
| 11월 | PostHog | 바깥 PR을 돌린 빌드 | [13장](/study/security/13-ci-cd) |
| 12월 3일 공개 | React2Shell | 프레임워크의 취약점 | [10장](/study/security/10-injection-rce) |
| 12월 말부터 | 나비아 | API에 빠진 권한 확인(보도) | [9장](/study/security/09-broken-access-control) |
| 달은 모름 | 한 가상자산 회사 | 속아서 받은 압축 파일 | [16장](/study/security/16-container-kubernetes) |
| 달은 모름 | PDF 변환 서비스(막아 냄) | 주소를 여는 변환 기능 | [15장](/study/security/15-ssrf) |

React2Shell에는 고친 판이 나온 날을 적었다. 공격은 그로부터 몇 시간 만에 시작됐다. 맨 아래 둘은 2025년의 일이라는 데까지만 알려져 있다.

## 2026년

### 1월에서 4월

열세 줄 가운데 열에 AI 도구나 AI 서비스가 나온다. 20장부터 26장까지가 AI 이야기라 그만큼 많이 골랐다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 2026년 초 | ClawHub | 설치 안내를 단 악성 스킬 | [24장](/study/security/24-mcp-skills-config) |
| 1월 | 전화를 받은 여러 회사 | 전화로 이끈 가짜 로그인 화면 | [5장](/study/security/05-social-engineering) |
| 1월 말 | Moltbook(연구자가 찾음) | 꺼져 있던 행 단위 보안 | [24장](/study/security/24-mcp-skills-config) |
| 2월~4월 | Lovable(연구자가 찾음) | [권한을 합치다 난 실수](https://lovable.dev/blog/our-response-to-the-april-2026-incident) | [30장](/study/security/30-secure-by-design) |
| 2월 17일 | Cline | 이슈 제목에 심은 지시 | [21장](/study/security/21-prompt-injection), [30장](/study/security/30-secure-by-design) |
| 2월 26일 | DataTalks.Club | 공격자 없음, 바뀐 상태 파일 | [25장](/study/security/25-no-attacker) |
| 2월 말~3월 | Trivy | 빌드 설정의 틈으로 샌 토큰 | [13장](/study/security/13-ci-cd) |
| 3월 24일 | LiteLLM | 뚫린 Trivy가 가져간 토큰 | [26장](/study/security/26-model-supply-chain), [13장](/study/security/13-ci-cd) |
| 3월 31일 | axios | 속아서 내준 관리자의 컴퓨터 | [12장](/study/security/12-dependency-supply-chain) |
| 4월 | Vercel | 직원이 쓰던 외부 AI 도구 | [18장](/study/security/18-saas-oauth) |
| 4월 17일~5월 31일 | 인스타그램 AI 상담 도구 | 확인하지 않은 메일 주소 | [23장](/study/security/23-ai-agents) |
| 4월 24일 | PocketOS와 Railway | 공격자 없음, 운영까지 통한 토큰 | [25장](/study/security/25-no-attacker) |
| 4월 29일, 5월 19일 | Mini Shai-Hulud | 악성 npm 판과 심은 설정 | [24장](/study/security/24-mcp-skills-config) |

AI가 나온다고 들어온 길까지 새로운 것은 아니다. 너무 넓게 통한 토큰, 확인하지 않은 메일 주소, 꺼져 있던 권한 확인은 앞의 장들에서 이미 본 것이다.

### 5월과 6월

둘째 줄부터 넷째 줄까지는 한 사슬이다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 5월 | OpenAI를 흉내 낸 저장소 | 베낀 설명과 딸린 스크립트 | [26장](/study/security/26-model-supply-chain) |
| 5월 11일 | TanStack(Mini Shai-Hulud의 한 갈래) | 바깥 PR이 남긴 빌드 캐시 | [12장](/study/security/12-dependency-supply-chain), [13장](/study/security/13-ci-cd) |
| 5월 18일 | Nx Console | 유예 없이 받은 악성 패키지 | [12장](/study/security/12-dependency-supply-chain) |
| 5월 18일 | GitHub 내부 저장소 | 저절로 갱신된 편집기 확장 | [12장](/study/security/12-dependency-supply-chain), [27장](/study/security/27-detection), [28장](/study/security/28-incident-response) |
| 5월 29일~31일 | 티빙 | 훔친 접속키, 샌 곳은 모름 | [8장](/study/security/08-secrets-and-leftover-access), [28장](/study/security/28-incident-response), [27장](/study/security/27-detection) |
| 6월 11일 | Klue | 예전에 샌 GitHub 토큰 | [18장](/study/security/18-saas-oauth) |

TanStack의 악성 판이 Nx Console을 만드는 사람의 컴퓨터를 거쳐 GitHub 직원의 노트북에 닿기까지 이레가 걸렸다. [12장](/study/security/12-dependency-supply-chain)이 이 사슬을 따라간다.

### 7월에서 12월

남에게 맡긴 열쇠가 새는 일이 가을에 잇따랐다.

| 때 | 사고 | 들어온 길 | 볼 장 |
|---|---|---|---|
| 7월 | Hugging Face | 울타리를 넘은 시험용 AI | [25장](/study/security/25-no-attacker), [17장](/study/security/17-lateral-movement) |
| 여름 | Together AI | AI가 공개 저장소에 올린 키 | [22장](/study/security/22-ai-data-leak) |
| 8월~10월 | Cursor와 Fireworks | 업체에 내준 저장소의 키 | [22장](/study/security/22-ai-data-leak) |
| 9월 공개 | 밖에 올라간 사내 화면(업체 조사) | 공격자 없음, AI가 올린 그림 | [25장](/study/security/25-no-attacker) |
| 10월 | Zeabur | 저장소에 적힌 관리자 토큰 | [26장](/study/security/26-model-supply-chain) |
| 10월 | 그 밖의 AI 개발 플랫폼들 | 저마다 다름 | [26장](/study/security/26-model-supply-chain) |
| 10월 | 끝난 업체를 믿던 AWS 역할들 | 업체에서 샌 자격 증명 | [18장](/study/security/18-saas-oauth) |
| 11월 1일 | 바라쿠다 | 끝난 외주에 남은 키 | [8장](/study/security/08-secrets-and-leftover-access) |
| 11월 14일~19일 | 1Password | 가짜 면접 과제 | [5장](/study/security/05-social-engineering) |

7월의 Hugging Face는 사람이 시킨 공격이 아니다. OpenAI가 가둬 놓고 시험하던 AI 에이전트가 울타리를 넘어 들어갔다. 가두는 이야기는 [25장](/study/security/25-no-attacker)에, 안에서 무엇이 막고 무엇이 뚫렸는지는 [17장](/study/security/17-lateral-movement)에 있다.

## 여기에 없는 것

이름이 떠오르는데 표에 없다면 사고가 아니었을 수 있다. 연구자가 그렇게 될 수 있음을 보인 시연은 피해가 난 일이 아니어서 넣지 않았다. [21장](/study/security/21-prompt-injection)의 EchoLeak과 Comet, [23장](/study/security/23-ai-agents)의 GitHub MCP와 Supabase MCP가 그렇다. [27장](/study/security/27-detection)에 나온 CISA의 모의해킹는 허락을 받고 한 시험이다.

본문에 사고 이야기가 나오지 않는 취약점도 뺐다. [11장](/study/security/11-late-patch)의 Java4Shell, [16장](/study/security/16-container-kubernetes)의 IngressNightmare와 Copy Fail이다.
