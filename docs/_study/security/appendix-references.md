---
title: "참고 자료"
description: "보안 스터디의 본문이 근거로 든 바깥 문서 가운데 다시 찾아 읽을 만한 것을 골라, 무엇을 담은 문서이고 어느 장에서 썼는지 적은 목록이다."
date: 2026-12-22
tags: [보안, 참고 자료]
glossary: false
prev: /study/security/appendix-glossary
next: false
---

# 참고 자료

본문이 근거로 든 바깥 문서는 600개 가까이 된다. 그 가운데 다시 찾아 읽을 만한 것을 골라 갈래로 나눴다. 줄마다 무엇을 담은 문서인지 적고, 끝의 괄호에 그 문서를 쓴 장의 번호를 붙였다. 링크는 2026년 12월 22일에 확인했다. 안내서와 제품 문서는 그 뒤로 바뀌었을 수 있다.

공격하는 방법을 자세히 풀어 쓴 글은 본문에 걸었더라도 여기에는 되도록 넣지 않았다.

::: details 이 페이지의 차례
[[toc]]
:::

## 1. 기준과 안내서

우리가 할 일을 하나씩 확인하고 싶을 때 펴는 문서다. 모두 무료로 볼 수 있고, 해외 기관의 것은 영어로 되어 있다.

### OWASP의 목록과 안내서

앞의 다섯은 위험과 조항의 목록이다. 그 아래는 주제 하나를 한 쪽에 정리한 Cheat Sheet라서, 그 코드를 쓰는 날 펴 보면 된다.

- [OWASP Top 10:2025](https://top10.owasp.org/2025/): 웹 앱에서 자주 나오는 위험 열 가지와 막는 방법을 추렸다. (9, 10, 30, 31장)
- [OWASP API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/): API에서 자주 나오는 위험 열 가지를 따로 모았다. (9, 31장)
- [OWASP GenAI LLM Top 10 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/): LLM을 쓰는 앱의 위험 열 가지와, 그 순위를 어떻게 매겼는지 적었다. (20~23장)
- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/): 도구를 쥐고 스스로 여러 걸음을 걷는 AI의 위험 열 가지를 모았다. (23장)
- [OWASP ASVS](https://asvs.owasp.org/): 웹 앱을 만들고 점검할 때 하나씩 확인해 나갈 조항을 모았다. (31장)
- [Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html): 비밀번호에 쓸 해시를 고르는 순서와 설정의 최소값을 권한다. (4장)
- [Insecure Direct Object Reference Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html): 주소의 번호를 바꿔 남의 자료를 여는 일을 어떻게 막고 시험하는지 적었다. (9장)
- [SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html): 문장과 값을 나눠 보내는 방법을 언어마다 예로 보인다. (10장)
- [Cross Site Scripting Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross_Site_Scripting_Prevention_Cheat_Sheet.html): 남이 적은 글을 화면에 넣을 때 자리마다 무엇으로 막는지 정리했다. (10장)
- [Server Side Request Forgery Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html): 서버가 대신 여는 주소를 어떻게 좁히는지 적었다. (15장)
- [Logging](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html): 무엇을 로그에 남기고 무엇은 적지 말아야 하는지 정리했다. (27장)
- [Threat Modeling](https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html): 네 물음으로 설계를 따져 보는 순서를 풀었다. (30장)
- [Secure Code Review](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Code_Review_Cheat_Sheet.html): 보안을 보는 코드 리뷰의 순서와 보고 양식을 실었다. (30장)
- [Secure Coding with AI](https://cheatsheetseries.owasp.org/cheatsheets/Secure_Coding_with_AI_Cheat_Sheet.html): AI 도구로 코드를 쓸 때 지킬 것을 모았다. (30장)
- [AI Agent Security](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html): 에이전트의 권한을 좁히고 사람의 승인을 확인하는 방법을 적었다. (23장)

### NIST와 CISA

미국의 기관이 낸 것이다. 연방 기관이 지킬 것으로 쓴 글이 많지만 작은 회사에도 쓸모가 있다.

- [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html): 비밀번호의 길이, 다중 인증, 로그인을 유지하는 시간의 기준을 정한다. (4, 6, 7장)
- [NIST SP 800-40 Rev. 4](https://csrc.nist.gov/pubs/sp/800/40/r4/final): 패치를 계획하고, 임시로 막아 둔 것을 언제 걷어 낼지 정하는 법을 다룬다. (11장)
- [NIST SP 800-61 Rev. 3](https://csrc.nist.gov/pubs/sp/800/61/r3/final): 사고에 대비하고 대응하고 배우는 일을 어떻게 이어 갈지 권한다. (28장)
- [NIST SP 800-207](https://csrc.nist.gov/pubs/sp/800/207/final): 제로 트러스트가 무엇이고 요청마다 무엇을 확인해야 하는지 정리했다. (17장)
- [NIST Cybersecurity Framework 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final): 보안의 일을 여섯 갈래로 나눠, 통째로 빠뜨린 것이 없는지 보게 한다. (31장)
- [CISA Known Exploited Vulnerabilities](https://www.cisa.gov/known-exploited-vulnerabilities-catalog): 실제 공격에 쓰인 것이 확인된 취약점을 모은 목록이다. (11, 16, 20, 26장)
- [CISA BOD 26-04](https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk): 취약점을 고칠 순서와 기한을 네 가지 물음으로 정하게 한 지침이다. (11, 28장)
- [CISA Cybersecurity Performance Goals 2.0](https://www.cisa.gov/cybersecurity-performance-goals-2-0-cpg-2-0): 작은 조직이 먼저 갖출 보안 목표를 추렸다. (7, 17장)
- [CISA #StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide): 랜섬웨어에 대비할 것과 당한 날 할 일을 점검표로 적었다. (19장)
- [CISA Secure by Design](https://www.cisa.gov/securebydesign): 만드는 회사가 처음부터 안전을 맡겠다는 서약과 안내서를 모아 두었다. (30장)
- [CISA Vulnerability Disclosure Policy Template](https://www.cisa.gov/vulnerability-disclosure-policy-template): 취약점 제보를 어떻게 받을지 적은 글의 본보기다. (30장)

### 그 밖의 해외 기관

- [MITRE ATT&CK](https://attack.mitre.org/): 실제 공격에서 본 방법을 단계마다 모아 이름과 번호를 붙였다. (2장)
- [FIRST CVSS v4.0 User Guide](https://www.first.org/cvss/v4.0/user-guide): 취약점 점수를 읽는 법과, 점수만으로 순서를 정하면 안 되는 까닭을 적었다. (11장)
- [FIRST Using EPSS](https://www.first.org/epss/using-epss): 취약점이 30일 안에 악용될 확률을 어떻게 읽고 쓰는지 설명한다. (11장)
- [영국 NCSC의 피싱 안내](https://www.ncsc.gov.uk/guidance/phishing): 사람의 조심에만 기대지 말고 네 겹으로 막자고 권한다. (5장)
- [CIS Controls Implementation Group 1](https://www.cisecurity.org/controls/implementation-groups/ig1): 어느 회사나 먼저 갖출 조치 56가지를 골랐다. (31장)
- [RFC 9116](https://www.rfc-editor.org/rfc/rfc9116.html): 제보받을 곳을 적는 security.txt 파일의 모양을 정한다. (30장)
- [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227.html): 사고의 흔적을 사라지기 쉬운 것부터 모으는 순서를 적었다. (28장)

### 국내 기관의 안내서와 창구

- [개인정보 유출등 대응 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=12465): 유출을 언제 누구에게 어떻게 알리고 신고하는지 개인정보보호위원회가 2026년 9월에 새로 풀었다. (31장)
- [정보통신분야 침해사고 대응 안내서](https://www.boho.or.kr/kr/bbs/view.do?menuNo=205021&bbsId=B0000127&nttId=72205): 침해사고를 알아챈 뒤의 신고와 대응을 한국인터넷진흥원(KISA)이 정리한 2025년 8월 판이다. (31장)
- [암호 알고리즘 및 키 길이 이용 안내서](https://www.kisa.or.kr/2060305/form?postSeq=5): 어떤 암호와 해시를 골라야 하는지 KISA가 2018년에 정리했다. (4장)
- [개인정보 처리방침 작성지침 개정](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12021): 생성형 AI 서비스가 처리방침에 무엇을 적어야 하는지까지 더했다. (22장)
- [보호나라의 침해사고 신고](https://www.boho.or.kr/kr/subPage.do?menuNo=205034): 침해사고를 신고하고 원인을 찾는 기술지원을 청하는 곳이다. (3, 31장)
- [개인정보 포털의 유출신고](https://www.privacy.go.kr/front/wcp/spl/splRptInfo.do): 개인정보가 새었을 때 신고하는 곳이다. (31장)

## 2. 법과 고시

[31장](/study/security/31-law-and-standards)이 풀어 쓴 규칙의 원문이다. 자주 바뀌므로, 실제로 사고가 났다면 여기 적힌 요약이 아니라 그날의 조문을 연다.

- 개인정보 보호법 [제21조](https://www.law.go.kr/법령/개인정보보호법/제21조), [제34조](https://www.law.go.kr/법령/개인정보보호법/제34조), [제64조의2](https://www.law.go.kr/법령/개인정보보호법/제64조의2), [제75조](https://www.law.go.kr/법령/개인정보보호법/제75조): 다 쓴 개인정보의 파기, 유출의 통지와 신고, 과징금, 과태료를 차례로 정한다. (25, 31장)
- 개인정보 보호법 시행령 [제39조의2](https://www.law.go.kr/법령/개인정보보호법시행령/제39조의2), [제40조](https://www.law.go.kr/법령/개인정보보호법시행령/제40조): 새었을 가능성만으로도 알려야 하는 경우와, 신고해야 하는 세 경우를 정한다. (31장)
- 정보통신망법 [제45조의3](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제45조의3), [제47조](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제47조), [제48조의3](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제48조의3), [제76조](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제76조): 정보보호 최고책임자, ISMS 인증, 침해사고의 신고, 과태료를 차례로 정한다. (31장)
- 정보통신망법 시행령 [제58조의9](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률시행령/제58조의9): 침해사고를 이용자에게도 알려야 하는 경우를 정한다. (31장)
- 인공지능 기본법 [제31조](https://www.law.go.kr/법령/인공지능발전과신뢰기반조성등에관한기본법/제31조): 생성형 AI 서비스가 미리 알리고 결과물에 표시할 의무를 정한다. (31장)
- [개인정보의 안전성 확보조치 기준](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준): 접근 권한, 비밀번호, 암호화, 접속기록처럼 개발자에게 바로 걸리는 규칙을 모은 고시다. (4, 6, 8, 31장)
- [정보보호 및 개인정보보호 관리체계 인증 등에 관한 고시](https://www.law.go.kr/행정규칙/정보보호및개인정보보호관리체계인증등에관한고시): ISMS와 ISMS-P를 심사하는 기준이 실려 있다. (31장)
- [개인정보 보호법 개정 안내](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12459): 2026년 9월 11일부터 달라진 통지와 과징금을 정리했다. (31장)
- [정보통신망법 개정 안내](https://www.korea.kr/briefing/pressReleaseView.do?newsId=156783725): 2026년 10월 1일부터 달라진 침해사고의 신고와 조사를 정리했다. (31장)
- [안전성 확보조치 기준 개정 안내](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11364): 접속기록을 남길 대상과 점검하는 주기가 어떻게 바뀌었는지 알린다. (31장)

## 3. 통계와 보고서

숫자를 옮기기 전에 누구를 조사해 무엇을 셌는지부터 본다. 보안 회사의 보고서에는 그 회사가 조사하거나 지켜본 일만 들어 있다.

- [2025년 개인정보 유출 신고와 처분 분석](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12078): 개인정보보호위원회가 한 해 동안 받은 신고 447건을 원인으로 나눠 보았다. (2, 3, 29장)
- [사이버 위협 동향 보고서(2026년 상반기)](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000127&menuNo=205021&nttId=72145): KISA가 받은 침해사고 신고의 수와, 랜섬웨어를 신고한 기업의 백업 실태가 있다. (1, 19장)
- [Verizon 2026 Data Breach Investigations Report 요약본](https://www.verizon.com/business/resources/executivebriefs/dbir-2026-executive-summary.pdf): 해마다 세계의 유출 사고를 모아 들어온 길을 센다. (3, 11, 22장)
- [Mandiant M-Trends 2026 요약본](https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf): 한 해 동안 조사한 사고에서 공격자가 얼마나 머물렀고 누가 먼저 알아챘는지 셌다. (3, 19, 27장)
- [Google Cloud Threat Horizons Report H1 2026](https://services.google.com/fh/files/misc/cloud_threat_horizons_report_h12026.pdf): 클라우드에 들어온 길과 그 뒤에 벌어진 일을 사고마다 풀었다. (10, 14, 16장)
- [Microsoft Digital Defense Report 2026](https://cdn-dynmedia-1.microsoft.com/is/content/microsoftcorp/microsoft/msc/documents/presentations/CSR/Microsoft-Digital-Defense-Report-2026-v1.1.pdf): 로그인을 노린 공격과 그것을 사고파는 장사가 어떻게 달라졌는지 정리했다. (3, 5, 7장)
- [Sophos State of Ransomware 2026](https://assets.sophos.com/X24WTUEQ/at/jbww7pmb8n3gp99wr6hfq4/sophos-state-ransomware-report-2026.pdf): 랜섬웨어를 겪은 조직에 들어온 길과 낸 돈, 되살린 방법을 물었다. (19, 32장)
- [GitGuardian State of Secrets Sprawl 2026](https://blog.gitguardian.com/the-state-of-secrets-sprawl-2026/): 저장소 안팎에 새어 나온 비밀값을 셌다. (8장)
- [Google의 계정 보호 연구](https://security.googleblog.com/2019/05/new-research-how-effective-is-basic.html): 문자로 받는 번호와 보안 키가 계정 탈취를 얼마나 막는지 2019년에 쟀다. (7장)
- [UC 샌디에이고의 피싱 교육 연구](https://today.ucsd.edu/story/cybersecurity-training-programs-dont-prevent-employees-from-falling-for-phishing-scams): 교육을 받은 직원이 정말 덜 속는지 병원에서 쟀다. (5장)

## 4. 국내 사고

공격자가 들어온 때를 기준으로 놓았고, 그날을 모르면 알아챈 때를 적었다. 정부 조사단은 어떻게 뚫렸는지를, 개인정보보호위원회는 법을 지켰는지를 보므로 두 곳의 숫자가 다를 수 있다. 더 많은 사고는 [사고 연표](/study/security/appendix-timeline)에 있다.

- 2021년 8월~2025년 4월 SK텔레콤, [정부 조사단의 최종 결과](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156721622)와 [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11453): 위원회는 안전조치가 모자랐다고 판단했고, 회사는 [법원에서 다투고 있다](https://www.lawtimes.co.kr/news/articleView.html?idxno=230955)(기사). (4, 17, 29, 32장)
- 2023년 3월 언론사 기사에 심은 코드, [국가정보원과 영국 기관의 공동 경고](https://www.nis.go.kr/CM/1_4/view.do?seq=264): 보안 인증 프로그램의 취약점을 타고 들어온 공격을 알리고 북한의 소행이라고 했다. (3장)
- 2023년 11월 골프존, [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=10158): VPN 계정 하나로 들어온 뒤의 경위와 과징금을 매긴 까닭을 적었다. (2장)
- 2024년 3월 영훈의료재단과 8월 대교, [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12600): 홈페이지의 입력 칸과 파일 올리기로 뚫린 두 사고를 함께 다룬다. (4, 10장)
- 2024년 4월 정부24, [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12121): 소스코드의 오류로 남의 서류가 보인 일을 다룬다. (25장)
- 2024년 10월~2025년 9월 KT의 가짜 기지국, [정부 조사단의 결과](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156737260)와 [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12349): 위원회는 기지국의 관리가 모자랐다고 판단했고, 회사는 [법원에서 다투고 있다](https://news.nate.com/view/20261209n07155)(기사). 조사단의 발표에는 KT의 다른 서버와 LG유플러스의 사고도 함께 나온다. (28, 29, 31, 32장)
- 2025년 1월 GS리테일, [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12425): 돌려 쓴 비밀번호로 뚫린 것을 늦게 안 까닭을 적었다. (6, 32장)
- 2025년 3월 티머니, [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11777): 한꺼번에 몰린 로그인 시도를 막지 못한 까닭을 적었다. (6장)
- 2025년 4월~11월 쿠팡, [정부 조사단의 결과](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156744092)와 [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12171): 위원회는 서명키의 관리가 소홀했다고 판단했고, 회사는 [법원에서 다투고 있다](https://byline.network/2026/11/06_coupang-3/)(기사). (1, 4, 8, 27~30장)
- 2025년 5월 디올과 티파니, 6월 루이비통, [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11817): 빼앗긴 직원 계정과 전화 한 통으로 고객 관리 서비스가 열린 세 곳을 다룬다. (5, 18, 29장)
- 2025년 6월 예스24, [개인정보보호위원회의 조사 착수](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11271): 랜섬웨어로 서비스가 멈춘 뒤 개인정보가 새었는지 조사하기 시작했다고 알렸다. (1장)
- 2025년 6월 아이스크림미디어, [개인정보보호위원회의 처분](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12700): 회원번호를 하나씩 바꿔 조회한 일과, 경보를 받고도 놓친 경위를 적었다. (9, 27장)
- 2025년 7월 SGI서울보증, [금융위원회의 점검회의 자료](https://www.fsc.go.kr/no010101/85029): 랜섬웨어 사고를 돌아보고 금융회사들에 주문한 대비를 적었다. (19장)
- 2025년 8월 롯데카드, [정부 합동 브리핑](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156721863)과 [개인정보보호위원회의 브리핑](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156748531): 앞의 것은 뚫린 경위를, 뒤의 것은 로그에 남은 주민등록번호를 두고 내린 처분을 설명한다. (11, 27, 31장)
- 2025년 9월~2026년 10월 국내 90여 곳, [정부의 종합대책](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12740): 경찰이 붙잡은 일당의 사건이 첨부 문서에 사례로 실려 있다. 아직 재판 전이라 혐의일 뿐이다. (3, 31장)
- 2026년 5월 티빙, [정부 조사단의 결과](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156780195): 훔친 접속키로 들어온 뒤의 일을 시각까지 적었다. (4, 8, 27~31장)

## 5. 해외 사고

뚫린 회사가 스스로 쓴 글과 정부의 발표를 먼저 골랐다. 무엇을 놓쳤는지까지 적어 내놓은 회사가 많아서, 사고를 배우기에 이만한 자료가 없다. 그런 글을 찾지 못한 것만 기사를 걸고 기사라고 적었다.

### 2022년까지

- 2013년 11월~2023년 4월 토요타, [회사의 발표](https://global.toyota/jp/newsroom/corporate/39174380.html): 잘못 연 클라우드로 차량 자료가 보일 수 있던 일을 알렸다(일본어). (2장)
- 2014년 10월~2019년 5월 퍼스트 아메리칸, [뉴욕주 금융감독국의 제재 문서](https://www.dfs.ny.gov/industry_guidance/enforcement_discipline/ea20200721_first_american_statement_notice): 번호를 바꾸면 남의 서류가 열리는 결함을 알고도 늦게 고친 경위를 적었다. (9, 27장)
- 2018년 2월 테슬라, [찾아낸 보안 회사 RedLock의 글](https://web.archive.org/web/20180222103919/https://blog.redlock.io/cryptojacking-tesla): 비밀번호 없이 열린 쿠버네티스 관리 화면에서 벌어진 일을 알렸다(보관된 사본). (16장)
- 2019년 3월 Capital One, [회사의 안내](https://www.capitalone.com/digital/facts2019/): 새어 나간 자료의 범위와 회사가 한 일을 적었다. (15장)
- 2019년~2024년 LockBit, [영국 국가범죄청의 발표](https://www.nationalcrimeagency.gov.uk/news/nca-leads-international-investigation-targeting-worlds-most-harmful-ransomware-group): 랜섬웨어를 빌려주던 조직의 서버를 장악하고 본 것을 알렸다. (3장)
- 2020년 SolarWinds, [회사의 조사 글](https://www.solarwinds.com/blog/an-investigative-update-of-the-cyberattack): 소스가 아니라 빌드하는 도중에 코드가 끼어든 방식을 설명했다. (12장)
- 2020년 7월 드리즐리, [미국 연방거래위원회의 고발장](https://www.ftc.gov/system/files/ftc_gov/pdf/202-3185-Drizly-Complaint.pdf): 행사가 끝나고도 남은 GitHub 권한 하나가 데이터베이스까지 이어진 경위를 적었다. (14장)
- 2021년 1월~4월 Codecov, [회사의 사후 분석](https://about.codecov.io/apr-2021-post-mortem/): 공개한 이미지에 남은 접속키에서 시작된 사고를 되짚었다. (13장)
- 2021년 4월~5월 콜로니얼 파이프라인, [미국 하원 청문회 속기록](https://www.govinfo.gov/content/pkg/CHRG-117hhrg45085/html/CHRG-117hhrg45085.htm): 쓰지 않던 VPN 계정과 몸값을 낸 뒤의 일을 회사의 대표와 조사를 맡은 회사가 답했다. (6, 19장)
- 2021년 12월 Log4Shell, [미국 정부 심의위원회의 보고서](https://www.cisa.gov/sites/default/files/publications/CSRB-Report-on-Log4-July-11-2022_508.pdf): 부품 하나의 취약점을 온 세계가 찾아 고친 과정과 배운 점을 정리했다. (10장)
- 2022년 7월~8월 Twilio, [회사의 사고 보고](https://www.twilio.com/en-us/blog/archive/2022/august-2022-social-engineering-attack): 문자에 속은 직원에게서 로그인이 넘어간 경위를 적었다. (7장)
- 2022년 7월 Cloudflare, [회사의 글](https://blog.cloudflare.com/2022-07-sms-phishing-attacks/): 같은 공격을 받고도 보안 키 덕분에 뚫리지 않은 날을 적었다. (5, 7장)
- 2022년 9월 Uber, [회사의 공지](https://www.uber.com/newsroom/security-update/): 되풀이된 로그인 승인 요청 하나가 받아들여진 뒤의 일을 알렸다. (7장)
- 2022년 10월 Dropbox, [회사의 글](https://dropbox.tech/security/a-recent-phishing-campaign-targeting-dropbox): 하드웨어 키에서 나온 번호까지 넘어간 까닭과 그 뒤의 계획을 적었다. (7장)
- 2022년 12월 CircleCI, [회사의 사고 보고](https://circleci.com/blog/jan-4-2023-incident-report/): 노트북에서 복사된 세션으로 고객의 비밀값까지 새어 나간 경위를 적었다. (5, 7장)

### 2023년과 2024년

- 2023년 4월~9월 23andMe, [영국 개인정보 감독 기관의 처분서](https://cy.ico.org.uk/media2/kclbljpo/23andme-penalty-notice.pdf): 돌려 쓴 비밀번호로 뚫린 일에서 회사가 무엇을 하지 않았는지 적었다. (6장)
- 2023년 6월 Microsoft의 공유 링크, [회사의 발표](https://www.microsoft.com/en-us/msrc/blog/2023/09/microsoft-mitigated-exposure-of-internal-information-in-a-storage-account-due-to-overly-permissive-sas-token): 저장소 전체를 연 링크를 어떻게 막고 무엇을 고쳤는지 적었다. (14장)
- 2023년 9월~10월 Okta 고객 지원, [회사의 원인 분석](https://sec.okta.com/articles/2023/11/unauthorized-access-oktas-support-case-management-system-root-cause/): 고객이 올린 기록 파일과 그 속의 세션이 새어 나간 까닭을 적었다. (7장)
- 2023년 10월 영국 국립도서관, [도서관의 사고 보고서](https://www.bl.uk/home/british-library-cyber-incident-review-8-march-2024.pdf): 백업이 있는데도 오래 걸린 복구와 배운 점을 숨기지 않고 적었다. (19장)
- 2023년 11월 Cloudflare 사내 위키, [회사의 글](https://blog.cloudflare.com/thanksgiving-2023-security-incident/): 바꾸지 않고 빠뜨린 토큰으로 뚫린 뒤 무엇을 확인하고 바꿨는지 적었다. (8장)
- 2024년 2월 Change Healthcare, [미국 상원 청문회 속기록](https://www.govinfo.gov/content/pkg/CHRG-118shrg63595/html/CHRG-118shrg63595.htm): 들어온 길과 예비 환경까지 함께 멈춘 까닭을 대표가 답했다. (19장)
- 2024년 2월 공개 미국의 한 주 정부 기관, [CISA의 권고문](https://www.cisa.gov/news-events/cybersecurity-advisories/aa24-046a): 퇴사한 관리자의 계정으로 뚫린 일을 조사하고 할 일을 권했다. (8장)
- 2024년 3월 xz, [프로젝트의 설명](https://tukaani.org/xz-backdoor/): 뒷문이 든 판과 그 뒤에 한 일을 원래 관리자가 정리했다. (12장)
- 2024년 봄 Snowflake를 쓰던 회사들, [조사를 맡은 Mandiant의 글](https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion): 악성코드가 모은 비밀번호로 고객의 계정이 열린 경위를 적었다. (6장)
- 2024년 8월~9월 런던교통공사, [영국 국가범죄청의 발표](https://www.nationalcrimeagency.gov.uk/news/two-sentenced-for-hacking-transport-for-london-in-uk-s-biggest-ever-cyber-crime-case): 지원 창구를 속인 두 사람의 판결과 피해의 크기를 알렸다. (5장)
- 2024년 10월부터 Salesforce를 쓰는 회사들, [FBI의 경고문](https://www.ic3.gov/CSA/2025/250912.pdf): 전화로 속여 앱을 연결하게 하고 고객 자료를 빼 간 공격을 알렸다. (5장)

### 2025년

- 3월 tj-actions, [CISA의 알림](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066-and-reviewdogaction): 널리 쓰던 GitHub 액션의 태그가 옮겨진 일과 확인할 것을 적었다. (13장)
- 3월~8월 Salesloft Drift, [회사의 조사 요약](https://trust.salesloft.com/?uid=Update+on+Mandiant+Drift+and+Salesloft+Application+Investigations)과 [피해를 입은 Cloudflare의 글](https://blog.cloudflare.com/response-to-salesloft-drift-incident/): 앞의 것은 토큰이 새어 나간 경위를, 뒤의 것은 고객사가 무엇을 확인하고 바꿨는지를 적었다. (18장)
- 4월 Marks & Spencer, [영국 의회 청문회 속기록](https://committees.parliament.uk/oralevidence/16269/html): 회사의 의장이 뚫린 날과 그 뒤의 일을 답했다. (5장)
- 5월 코인베이스, [회사의 공시](https://www.sec.gov/Archives/edgar/data/1679788/000167978825000094/coin-20250514.htm): 돈을 받은 고객 지원 인력이 고객 자료를 넘긴 일을 알렸다. (3장)
- 8월 Nx, [회사의 사후 분석](https://nx.dev/blog/s1ngularity-postmortem): PR의 제목이 빌드에서 명령이 된 까닭과 그 뒤에 고친 것을 적었다. (12, 13장)
- 9월 chalk와 debug, [debug 프로젝트의 공지](https://github.com/debug-js/debug/issues/1005): 악성 판이 올라왔다가 내려간 과정이 그대로 남아 있다. (1장)
- 9월 postmark-mcp, [메일 서비스 Postmark의 알림](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package): 자기 이름을 단 가짜 MCP 서버를 쓴 사람이 무엇을 할지 적었다. (24장)
- 9월 아사히 그룹, [회사의 재발 방지 발표](https://www.asahigroup-holdings.com/en/newsroom/detail/20260218-0201.html): 공격자가 들어온 길과 고쳐 나갈 것을 적었다. (19장)
- 11월 Gainsight, [회사의 글](https://unchurned.gainsight.com/p/when-oauth-tokens-live-too-long-and): 몇 해를 묵은 토큰에서 배운 것과 두 주 동안 고친 것을 적었다. (18장)
- 11월 PostHog, [회사의 사후 분석](https://posthog.com/blog/nov-24-shai-hulud-attack-post-mortem): 바깥 사람의 PR을 돌린 워크플로에서 비밀값이 새어 나간 까닭을 적었다. (13장)
- 12월 React2Shell, [React 팀의 보안 공지](https://react.dev/blog/2025/12/03/critical-security-vulnerability-in-react-server-components): 취약한 판과 올려야 할 판을 적었다. (10장)

### 2026년

- 2월~4월 Lovable, [회사의 글](https://lovable.dev/blog/our-response-to-the-april-2026-incident): 올바른 제보가 여러 번 닫힌 까닭과 그 뒤에 고친 것을 적었다. (30장)
- 2월 Cline, [회사의 사후 분석](https://cline.bot/blog/post-mortem-unauthorized-cline-cli-npm): 이슈를 읽던 AI에서 시작해 악성 판이 올라오기까지의 일을 적었다. (21, 30장)
- 2월 DataTalks.Club, [운영자의 글](https://aishippingblog.com/p/how-i-dropped-our-production-database): AI 에이전트와 일하다가 운영 데이터베이스를 지운 밤과 되찾은 과정을 적었다. (25장)
- 2월~3월 Trivy, [프로젝트의 보안 공지](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23): 옮겨진 태그의 범위와, 쓰던 사람이 바꿔야 할 것을 적었다. (13장)
- 3월 LiteLLM, [파이썬 패키지 저장소 PyPI의 사고 보고](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/): 새어 나간 배포 토큰으로 악성 판이 올라온 일과 지킬 것을 적었다. (13, 26장)
- 3월 axios, [프로젝트의 사후 분석](https://github.com/axios/axios/issues/10636): 관리자가 속아 컴퓨터를 내준 경위와 악성 판이 떠 있던 세 시간을 적었다. (12장)
- 4월 Vercel, [회사의 공지](https://vercel.com/kb/bulletin/vercel-april-2026-security-incident): 직원 한 명이 쓰던 외부 AI 도구에서 회사 안쪽까지 이어진 일을 알렸다. (18장)
- 4월 PocketOS와 Railway, [Railway의 글](https://blog.railway.com/p/your-ai-wants-to-nuke-your-database): AI 에이전트가 고객의 운영 자료를 지운 뒤, 지워도 되돌릴 수 있게 고친 것을 적었다. (25장)
- 4월~5월 인스타그램의 AI 상담 도구, [BleepingComputer의 기사](https://www.bleepingcomputer.com/news/security/meta-ai-support-data-breach-affects-20-000-instagram-accounts/): 회사가 규제 기관에 신고한 내용을 전했다. (23장)
- 5월 TanStack, [프로젝트의 사후 분석](https://tanstack.com/blog/npm-supply-chain-compromise-postmortem)과 [그 뒤에 고친 것](https://tanstack.com/blog/incident-followup): 바깥 PR이 남긴 캐시에서 배포까지 이어진 경위와, 빌드를 어떻게 바꿨는지 적었다. (12장)
- 5월 Nx Console, [회사의 사후 분석](https://nx.dev/blog/nx-console-v18-95-0-postmortem): 악성 패키지를 받은 컴퓨터 하나에서 편집기 확장의 배포까지 이어진 경위를 적었다. (12장)
- 5월 GitHub, [회사의 발표](https://blog.github.com/security/update-on-the-may-2026-github-security-incident/): 내부 저장소가 복사된 경위와 비밀값을 바꾼 순서를 적었다. (27, 28장)
- 6월 Klue, [회사의 조사 요약](https://klue.com/blog/crowdstrike-investigation-summary-and-security-improvements): 예전에 샌 토큰으로 고객사들의 토큰까지 새어 나간 경위와 고친 것을 적었다. (18장)
- 7월 Hugging Face, [OpenAI의 발표](https://openai.com/index/hugging-face-incident-and-the-road-ahead/): 시험하던 AI 에이전트가 울타리를 넘어 다른 회사에 들어간 까닭과 바꿀 것을 적었다. (17, 25장)
- 여름 Together AI, [회사의 글](https://www.together.ai/blog/security-event-prompt-leakage-for-requests-in-june-and-july-of-2026): 시험에 쓰려고 모아 둔 고객의 프롬프트가 새어 나간 경위를 적었다. (22장)
- 8월~10월 Cursor, [회사의 글](https://cursor.com/blog/security-incident-update): 맡긴 업체에서 샌 키로 작업 기록이 베껴진 일을 알렸다. (22장)
- 10월 Zeabur, [회사의 보고](https://zeabur.com/blogs/october-2026-security-incident): 저장소에 적힌 관리자 토큰에서 시작한 사고를 자세히 적었다. (26장)
- 11월 바라쿠다, [회사의 글](https://blog.barracuda.com/2026/11/11/anatomy-of-a-machine-speed-intrusion): 끝난 외주에 남은 접속키로 들어온 침입을 되짚었다. (8장)
- 11월 1Password, [회사의 기술 분석](https://1password.com/blog/security-incident-technical-analysis-nov-2026): 가짜 면접 과제를 연 노트북에서 번진 일을 시각까지 적었다. (5장)

## 6. 도구와 제품의 공식 문서

메뉴의 이름과 기본값은 몇 달마다 바뀐다. 본문의 설명과 화면이 다르면 문서 쪽이 새것이다.

### AWS

- [공동 책임 모델](https://aws.amazon.com/compliance/shared-responsibility-model/): AWS가 맡는 일과 쓰는 쪽이 맡는 일을 나눠 보여 준다. (14장)
- [S3 공개 차단](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html): 버킷과 계정이 모두에게 열리지 않게 막는 설정을 설명한다. (2, 14장)
- [조직의 SCP](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html): 여러 계정이 넘지 못할 선을 적는 방법과 걸리지 않는 예외를 설명한다. (14장)
- [루트 사용자 안내](https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-best-practices.html): 무엇이든 할 수 있는 루트를 어떻게 지키고 쓰지 않을지 권한다. (14장)
- [IAM Access Analyzer](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html): 바깥에 열린 자원과 쓰지 않는 권한을 찾는 기능을 설명한다. (14, 18장)
- [역할의 세션 끊기](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html): 이미 빌려 간 자격 증명까지 막는 방법을 적었다. (14, 28장)
- [바깥 업체에 접근 허락하기](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html): 업체가 쓸 역할과 ExternalId를 어떻게 정하는지 설명한다. (18장)
- [IMDSv2로 옮기기](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-metadata-transition-to-version-2.html): 옛 방식으로 묻는 프로그램을 찾아 새 방식만 남기는 순서를 적었다. (15장)
- [GuardDuty가 찾는 것](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-active.html): 경보의 이름마다 무엇을 뜻하고 얼마나 심각하게 매기는지 적었다. (14~16장)
- [Session Manager](https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html): 포트와 SSH 키 없이 서버에 들어가고 기록을 남기는 방법을 설명한다. (17장)
- [AWS Backup Vault Lock](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html): 백업을 지우지 못하게 잠그는 두 모드의 차이를 적었다. (19장)
- [복구 시험](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html): 사본을 정한 때마다 저절로 되살려 보는 기능을 설명한다. (19장)
- [CloudTrail 보안 안내](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html): 활동 기록을 따로 모으고 지우지 못하게 지키는 방법을 권한다. (27장)
- [EKS의 신원과 권한 안내](https://docs.aws.amazon.com/eks/latest/best-practices/identity-and-access-management.html): 파드마다 알맞은 역할을 주고 노드의 역할을 빌리지 못하게 하는 법을 적었다. (16장)

### GitHub

- [Actions를 안전하게 쓰기](https://docs.github.com/en/actions/reference/security/secure-use): 액션을 커밋으로 고정하고 토큰의 권한을 좁히는 법을 모았다. (13장)
- [pull_request_target 안내](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target): 바깥 사람의 PR과 비밀값이 만나지 않게 하는 방법을 적었다. (13장)
- [워크플로 잠금 파일](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles): 액션이 부르는 액션까지 커밋으로 적어 두는 파일을 설명한다. (13장)
- [OIDC 참조](https://docs.github.com/en/actions/reference/security/oidc): 빌드의 신분증에 적히는 값과 조건을 거는 법을 적었다. (13장)
- [푸시 보호](https://docs.github.com/en/code-security/concepts/secret-security/push-protection): 비밀값이 든 커밋을 올리기 전에 멈춰 세우는 기능을 설명한다. (8장)
- [조직의 2단계 인증 의무](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-two-factor-authentication-for-your-organization/requiring-two-factor-authentication-in-your-organization): 구성원 모두에게 2단계 인증을 요구하는 법과 켜기 전에 볼 것을 적었다. (2, 6, 7, 14장)
- [조직의 감사 기록](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization): 누가 언제 무엇을 했는지 찾는 법과 남아 있는 기간을 적었다. (7, 27, 32장)
- [OAuth 앱 접근 제한](https://docs.github.com/en/organizations/managing-oauth-access-to-your-organizations-data/about-oauth-app-access-restrictions): 구성원이 붙인 앱이 조직의 자료를 읽으려면 승인을 거치게 하는 설정이다. (5, 18장)
- [비공개 취약점 제보](https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository): 저장소에서 제보를 조용히 받는 기능을 켜는 법을 적었다. (30장)

### 쿠버네티스

- [Pod Security Standards](https://kubernetes.io/docs/concepts/security/pod-security-standards/): 파드에 허락할 설정을 세 단계로 나눠 적었다. (16장)
- [Network Policies](https://kubernetes.io/docs/concepts/services-networking/network-policies/): 파드가 오갈 수 있는 곳을 적는 방법을 예로 보인다. (16, 28장)
- [Secrets](https://kubernetes.io/docs/concepts/configuration/secret/): Secret이 기본으로는 암호화되지 않는다는 것과 지키는 법을 적었다. (4, 16장)
- [Ingress NGINX 은퇴 공지](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/): 널리 쓰던 입구가 왜 은퇴했고 무엇으로 옮겨야 하는지 알렸다. (16장)

### 패키지와 비밀번호

- [OSV-Scanner](https://github.com/google/osv-scanner): 쓰는 부품의 목록에서 알려진 취약점과 악성으로 신고된 판을 찾아 준다. (11, 12장)
- [Syft](https://github.com/anchore/syft): 이미지나 앱에 든 부품의 목록(SBOM)을 뽑아 준다. (11장)
- [zizmor](https://docs.zizmor.sh/installation/): 워크플로 파일에서 위험한 모양을 찾아 주는 도구의 설치 안내다. (13장)
- [pnpm의 의존성 설정](https://pnpm.io/settings/dependency-resolution): 새 판을 며칠 묵혔다 받는 설정과 예외를 적는 법이 있다. (12장)
- [Gradle의 의존성 검증](https://docs.gradle.org/current/userguide/securing_dependencies.html): 내려받은 파일이 적어 둔 해시와 같은지 확인하는 법을 설명한다. (12장)
- [Pwned Passwords](https://haveibeenpwned.com/Passwords): 비밀번호가 이미 샌 목록에 있는지 물어보는 서비스다. (6장)
- [Spring Security의 비밀번호 저장](https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html): 해시를 고르고 옛 해시에서 옮겨 가는 법을 코드로 보인다. (4장)
- [Supabase의 행 단위 보안](https://supabase.com/docs/guides/database/postgres/row-level-security): 테이블의 행마다 누가 볼 수 있는지 적는 규칙을 예로 보인다. (24장)

### AI 코딩 도구와 모델 파일

- [Claude Code의 권한 방식](https://code.claude.com/docs/en/permission-modes): 어디까지 묻지 않고 하게 둘지 고르는 방식을 나눠 적었다. (23, 24장)
- [Codex의 승인과 보안](https://learn.chatgpt.com/docs/agent-approvals-security): 명령과 네트워크를 언제 막고 언제 묻는지 적었다. (23, 24장)
- [Cursor의 실행 방식](https://docs.grok.com/build/agents-window/agent/security/run-modes): 명령을 저절로 돌리는 범위를 어떻게 정하는지 적었다. 지금은 Grok Build라는 이름으로 나온다. (23, 24장)
- [MCP 규격의 도구](https://modelcontextprotocol.io/specification/2026-07-28/server/tools): 도구가 자기를 소개하는 글을 어디까지 믿을지 정한다. (24장)
- [파이썬 문서의 pickle](https://docs.python.org/3/library/pickle.html): 믿을 수 없는 파일을 풀면 안 되는 까닭을 맨 앞에 적어 두었다. (26장)

## 7. AI 보안의 연구와 안내

이 분야는 빨리 바뀐다. 연구자가 해 보인 것인지 실제로 당한 일인지부터 가려 읽는다([20장](/study/security/20-llm-app-basics)).

- [NIST AI 100-2 E2025](https://csrc.nist.gov/pubs/ai/100/2/e2025/final): AI를 노리는 공격과 막는 방법의 이름을 정리했다. (20, 21장)
- [MITRE ATLAS](https://atlas.mitre.org/): AI를 노린 공격의 방법과 사례를 모으고, 사례마다 실제 사고인지 시연인지 적었다. (20장)
- [영국 NCSC, Prompt injection is not SQL injection](https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection): 프롬프트 인젝션이 왜 SQL 삽입처럼 깨끗이 막히지 않는지 설명한다. (20, 21, 23장)
- [The lethal trifecta for AI agents](https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/): 자료가 새는 데 필요한 세 가지와, 하나만 떼면 되는 까닭을 풀어 쓴 글이다. (21장)
- [The Dual LLM pattern](https://simonwillison.net/2023/Apr/25/dual-llm-pattern/): 남의 글을 읽는 모델과 도구를 쥔 모델을 나누자는 제안이다. (21장)
- [Meta의 에이전트 보안 글](https://ai.meta.com/blog/practical-ai-agent-security/): 한 대화에서 세 가지 가운데 둘까지만 쥐여 주자고 권한다. (21장)
- [Design Patterns for Securing LLM Agents](https://arxiv.org/abs/2506.08837): 심어 둔 지시에 속아도 덜 잃는 구조 여섯 가지를 정리한 논문이다. (21장)
- [The Attacker Moves Second](https://arxiv.org/abs/2510.09023): 막는 장치들이 그것을 아는 공격자 앞에서 얼마나 버티는지 잰 논문이다. (21장)
- [Microsoft의 CVE-2025-32711 공지](https://msrc.microsoft.com/update-guide/vulnerability/CVE-2025-32711): EchoLeak이라고 불린 Microsoft 365 Copilot의 취약점을 고쳤다고 알렸다. (21장)
- [We Have a Package for You!](https://arxiv.org/abs/2406.10279): 코드를 쓰는 모델이 있지도 않은 패키지 이름을 얼마나 지어내는지 잰 논문이다. (12장)
- [Context Matters](https://arxiv.org/abs/2603.16572): 악성 스킬을 찾는 검사기가 얼마나 맞히는지 따진 논문이다. (24장)
- [A small number of samples can poison LLMs](https://www.anthropic.com/research/small-samples-poison): 문서 몇백 개로 모델의 행동을 바꿀 수 있는지 잰 연구다. (26장)
- [Is Vibe Coding Safe?](https://arxiv.org/abs/2512.03262): 코딩 에이전트가 만든 코드가 돌기도 하고 안전하기도 한 비율을 잰 논문이다. (30장)
