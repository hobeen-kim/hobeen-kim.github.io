# 보안 스터디용 사실 자료: 기준, 방지책, 점검 도구

조사일: 2026-12-22. 공식 문서와 저장소, 릴리스 페이지, 표준 원문을 직접 열어 확인했다. 장 번호는 2026-12-22에 확정한 34장 목차(`toc.md`)를 따르고 "N장"이라고 적는다. 사고의 자세한 경위는 다른 사실 파일이 맡고, 이 파일은 **막는 쪽의 기준, 기본값, 설정 이름, 도구**를 맡는다.

읽는 법

- 문장 뒤의 주소가 근거다. "(보조)"는 언론 보도나 업체 글이라는 표시, "(직접 셈)"은 공개 자료를 내가 세어 얻은 수, "(추론)"은 출처의 사실에서 이끌어 낸 판단이다.
- 출처끼리 다르면 "불일치"로 둘 다 적고, 확인하지 못한 것은 "미확인"으로 남겼다. 모아 둔 곳은 O절이다.
- 판 번호 뒤의 괄호는 나온 날이다. "4.1부터"는 그 판부터 그렇다는 뜻이다.
- 요금은 기준일과 리전을 붙였다.
- **M절의 설정 예시는 공식 문서의 필드 이름으로 조립한 것이고 돌려 보지 않았다.** 본문에 실을 때 돌려 볼 수 있는 것은 돌려 본다.
- 이 조사에서는 어떤 점검 도구도 설치하거나 실행하지 않았다. 문서와 저장소의 글만 읽었다.

## 0. 목차에 영향을 주는 변화

### 0-1. 절의 내용이 달라지는 것

| 바뀐 사실 | 영향을 받는 장 |
|---|---|
| ATT&CK의 Enterprise 전술은 이제 **15개**다. 2026년 4월(v19)에 Defense Evasion이 Stealth와 Defense Impairment로 갈라졌다. 14개를 그린 옛 그림은 쓰지 않는다 (A-1) | 2, 29 |
| OWASP Top 10은 **2025판이 정식**이다. 공급망(A03)과 예외 처리(A10)가 새로 들어오고 SSRF는 A01에 합쳐졌다 (A-4) | 9, 10, 12, 15, 33 |
| 패치 기한의 기준이 바뀌었다. CISA의 **BOD 26-04**(2026-06)가 "KEV는 3주" 하던 BOD 22-01을 폐지했고, 급한 것은 **3일**이다 (B-3, B-4) | 11, 33 |
| **NVD가 모든 CVE를 분석하지 않는다**(2026-04). CVE는 한 해에 2.5배로 늘었다. "CVSS가 높은 순서로 고친다"가 더는 통하지 않는다 (B-1, B-8) | 11, 34 |
| 패키지 관리자의 기본값이 뒤집혔다. npm 12는 의존성의 설치 스크립트를 **기본으로 막고**, pnpm과 Yarn과 Dependabot은 **새 버전을 하루에서 사흘 묵힌다**. npm의 유예만 아직 직접 켜야 한다 (C-2, C-3) | 12 |
| GitHub Actions에 **의존성 잠금 파일**이 생기고(2026-10), 공개 저장소의 `pull_request_target`이 **기본으로 막혔다**(2026-12). 새 저장소는 OIDC의 `sub` 형식도 다르다 (C-7, C-8) | 13 |
| **출처 증명이 붙은 악성 패키지**가 실제로 나왔고(2026-05), **점검 도구 자신이 침해됐다**(Trivy, KICS, 2026년 3~5월). 방지책을 권할 때 함께 말해야 한다 (B-10, G-2) | 12, 13, 부록 점검표 |
| AWS의 기본값: 루트 계정은 **14일 안에** 다중 인증을 등록해야 하고, 새 S3 버킷은 SSE-C(고객이 준 키로 잠그기)가 **기본으로 꺼졌다**(2026-04). 옛 Security Hub는 이름이 **Security Hub CSPM**이 되었다 (D-1, D-3, D-6) | 14, 19 |
| Spring Boot 4.1에 SSRF를 막는 `InetAddressFilter`가 생겼다. 메타데이터 주소까지 한 줄로 막는다 (D-2) | 15 |
| 쿠버네티스의 user namespaces가 **정식**이 되었다(1.36). 다만 파드마다 켜야 한다 (D-9) | 16 |
| Entra ID가 2026-09-01부터 차례로 passkey를 기본으로 바꾸고 있고, Microsoft가 보내 주던 문자와 음성 인증은 2027-02-01에 끝난다 (E-2) | 7 |
| TLS 1.3의 표준 번호가 **RFC 9846**으로 바뀌고(2026-07), 양자 내성 암호 일정을 정한 **NIST IR 8547이 확정**됐다(2026-10). Spring Security의 Argon2 기본값은 OWASP의 최소값보다 낮다 (I) | 4 |
| 코딩 에이전트의 기본값이 저마다 다르다. Claude Code는 auto 모드로 시작하고 샌드박스는 꺼져 있다. Codex는 샌드박스가 켜져 있고 네트워크는 꺼져 있다. VS Code는 샌드박스를 켜도 네트워크가 열려 있다. Cursor 문서는 이름이 "Grok Build"로 바뀌었다 (H) | 23, 24 |
| NIST의 사고 대응 지침(SP 800-61r3)이 "네 단계 순환" 그림을 버렸다 (A-3) | 30 |

### 0-2. 장마다 볼 곳

| 장 | 볼 절 |
|---|---|
| 1 보안은 무엇을 지키나 | A-2, L-1 |
| 2 공격은 사슬이다 | A-1 |
| 3 누가 왜 공격하나 | F-5(머문 기간), A-1 |
| 4 해시, 암호화, 서명 | I, M-5 |
| 5 속아서 여는 문 | E-1, E-2, K-6(면접 과제로 받은 코드) |
| 6 훔친 비밀번호 | E-1, E-4, M-5 |
| 7 다중 인증과 Passkey | E-1, E-2, E-4 |
| 8 비밀값과 남은 권한 | C-1, C-8, D-4, D-8, J-3, L-4 |
| 9, 10 접근 제어, 주입 | A-4, A-5, G(Semgrep, CodeQL) |
| 11 패치가 늦을 때 | B 전체 |
| 12 의존성 | C-2~C-6, B-9~B-11, M-3 |
| 13 빌드와 배포 | C-7, C-8, G-2, M-4 |
| 14 클라우드의 열린 문 | D-1, D-3~D-7, M-1 |
| 15 SSRF | D-2, M-1, M-5 |
| 16 컨테이너와 쿠버네티스 | D-9, D-10, M-2 |
| 17 옮겨 다니는 공격자 | J, M-2 |
| 18 연동된 서비스 | C-1, C-4(토큰), D-8 |
| 19 랜섬웨어 | D-1(SSE-C), D-11(백업 잠금), F-4 |
| 23 도구를 쥔 AI | H |
| 24 MCP, 스킬, 저장소 설정 | K, H-3 |
| 25 공격자 없는 사고 | H-1, H-2, D-11 |
| 29 알아채기 | F-1~F-3, F-5, D-5, D-7 |
| 30 사고가 났을 때 | A-3, B-5, F-4, G-2 |
| 32 만들 때부터 | L, A-6 |
| 33 법과 기준 | A 전체, B-4, F-4(KISA 신고) |
| 34 작은 팀의 보안 계획 | L-2, N |
| 부록 점검표 | N, G |

표에 없는 20~22장, 26~28장, 31장은 이 파일에 쓸 사실이 거의 없다. 21장은 A-1의 기법 번호와 H-1의 "공통으로 할 말"만 보면 된다.

---

## A. 틀과 기준

### A-1. MITRE ATT&CK

- 지금 판은 **v20.1**(2026-10-13부터)이다. 앞은 v19.2(2026-04-28~10-12), v18.1(2025-10-28~2026-04-27)이다. (https://attack.mitre.org/resources/versions/)
- Enterprise의 전술은 **15개**다. 표의 오른쪽은 이 스터디의 다섯 단계와 맞춰 본 것이고 ATT&CK이 정한 대응은 아니다(추론). (https://attack.mitre.org/tactics/enterprise/)

| ATT&CK 전술 | 이 스터디의 단계 |
|---|---|
| TA0043 Reconnaissance(정찰), TA0042 Resource Development(자원 마련) | 들어오기 전의 준비. 그림에는 넣지 않는다 |
| TA0001 Initial Access(초기 침투) | 들어온다 |
| TA0002 Execution(실행), TA0003 Persistence(지속), TA0005 Stealth(숨기), TA0112 Defense Impairment(방어 무력화), TA0011 Command and Control(원격 조종) | 자리 잡는다 |
| TA0004 Privilege Escalation(권한 상승), TA0006 Credential Access(자격 증명 훔치기) | 권한을 키운다 |
| TA0007 Discovery(탐색), TA0008 Lateral Movement(내부 이동) | 옮겨 다닌다 |
| TA0009 Collection(모으기), TA0010 Exfiltration(빼내기), TA0040 Impact(피해 입히기) | 이득을 얻는다 |

- v19(2026-04)에서 Defense Evasion이 **Stealth**(들키지 않게 숨기)와 **Defense Impairment**(방어 수단을 망가뜨리기)로 나뉘었다. (https://attack.mitre.org/resources/updates/updates-april-2026/) 옛 자료에 자주 나오는 T1562(Impair Defenses)는 지금 Enterprise 기법 목록에 없고, 방어 도구를 끄는 일은 T1685(Disable or Modify Tools)로 나온다. (https://attack.mitre.org/techniques/enterprise/)
- v20 Enterprise의 크기: 기법 227, 하위 기법 479, 그룹 178, 소프트웨어 842, 캠페인 57, 완화책 44, 탐지 전략 703. (https://attack.mitre.org/resources/updates/updates-october-2026/)
- v20에서 새로 들어온 기법에 AI가 많다: Direct Prompt Injection, Indirect Prompt Injection, AI-Enabled Exfiltration, AI Result Poisoning(Stage Capabilities의 하위), Impair Autonomous Defenses(Disable or Modify Tools의 하위), Anti-Automation Evasion, Steal Application Specific Passwords. 공급망의 T1195.001도 이름이 "Compromise Software Dependencies and Development Tools"이고 크게 고쳐졌다. (같은 주소)

본문에 붙일 만한 기법 번호. 모두 v20.1 목록에서 확인했다. 주소는 `https://attack.mitre.org/techniques/T1190/` 꼴이고 하위 기법은 `/T1078/004/`처럼 쓴다.

| 장 | 기법 |
|---|---|
| 5 | T1566 Phishing (.002 Spearphishing Link, .003 Spearphishing via Service, .004 Spearphishing Voice) |
| 6, 8 | T1078 Valid Accounts (.004 Cloud Accounts), T1552.001 Credentials In Files |
| 7 | T1539 Steal Web Session Cookie, T1550.001 Application Access Token |
| 10, 11 | T1190 Exploit Public-Facing Application |
| 12, 13 | T1195 Supply Chain Compromise (.001 Compromise Software Dependencies and Development Tools, .002 Compromise Software Supply Chain) |
| 14 | T1530 Data from Cloud Storage |
| 15 | T1552.005 Cloud Instance Metadata API |
| 16 | T1610 Deploy Container, T1611 Escape to Host, T1552.007 Container API, T1496.001 Compute Hijacking |
| 17 | T1021 Remote Services, T1210 Exploitation of Remote Services |
| 18 | T1528 Steal Application Access Token |
| 19 | T1486 Data Encrypted for Impact, T1567 Exfiltration Over Web Service |
| 21, 23 | T1699 Direct Prompt Injection, T1698 Indirect Prompt Injection, T1700 AI-Enabled Exfiltration |
| 29 | T1685 Disable or Modify Tools, T1685.002 Disable or Modify Cloud Log |

### A-2. NIST CSF 2.0

2024-02-26에 나왔고 기능이 여섯이다. 1.1판의 다섯에 Govern이 더해졌다. (https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final)

| 기능 | 뜻 |
|---|---|
| Govern(다스리기) | 위험을 다루는 전략과 정책을 세우고 살핀다 |
| Identify(알아보기) | 지금 무엇을 가졌고 어떤 위험이 있는지 안다 |
| Protect(지키기) | 보호 수단을 쓴다 |
| Detect(찾아내기) | 공격과 침해를 찾아 분석한다 |
| Respond(대응하기) | 찾아낸 사고에 대응한다 |
| Recover(되살리기) | 영향을 받은 자산과 운영을 복구한다 |

### A-3. 사고 대응 지침 SP 800-61 Rev.3

- 2025-04에 나와 Rev.2(2012-08-06)를 대신한다. (https://csrc.nist.gov/pubs/sp/800/61/r3/final)
- Rev.2의 "준비, 탐지와 분석, 봉쇄와 제거와 복구, 사후 활동"이라는 **네 단계 순환 그림을 버리고 CSF의 여섯 기능에 맞췄다.** 까닭은 사고가 잦아졌고, 복구에 몇 주나 몇 달이 걸리며, 교훈은 끝난 뒤가 아니라 바로 나눠야 하기 때문이다.
- 옛 단계와의 대응(표 1): 준비는 Govern과 Identify와 Protect, 탐지와 분석은 Detect와 Identify(개선), 봉쇄와 제거와 복구는 Respond와 Recover와 Identify(개선), 사후 활동은 Identify(개선)다.
- "자기 조직에 맞는 모형을 쓰라"고 하므로 네 단계로 설명하는 것이 틀린 것은 아니다. 다만 "NIST의 지금 표준"이라고 쓰면 틀린다.

### A-4. OWASP Top 10:2025

여덟 번째 판이고 지금 정식판이다. 저장소에서 RC(후보판) 표시를 뗀 커밋이 2025-12-24다. 애플리케이션 280만 개 이상의 자료로 여덟 항목을, 설문으로 두 항목을 정했다. (https://top10.owasp.org/2025/ , https://top10.owasp.org/2025/0x00_2025-Introduction/)

| 2025 | 이름 | 2021과 견주면 | 장 |
|---|---|---|---|
| A01 | Broken Access Control(접근 제어 실패) | 그대로 1위. 2021의 A10이던 SSRF를 합쳤다 | 9, 15 |
| A02 | Security Misconfiguration(잘못된 설정) | 5위에서 올라왔다 | 14 |
| A03 | Software Supply Chain Failures(공급망 실패) | 2021의 A06(낡은 구성 요소)을 넓혔다 | 11, 12, 13 |
| A04 | Cryptographic Failures(암호 실패) | 2위에서 내려갔다 | 4 |
| A05 | Injection(주입) | 3위에서 내려갔다 | 10 |
| A06 | Insecure Design(안전하지 않은 설계) | 4위에서 내려갔다 | 32 |
| A07 | Authentication Failures(인증 실패) | 자리는 그대로, 이름이 짧아졌다 | 6, 7 |
| A08 | Software or Data Integrity Failures(무결성 실패) | 그대로 | 12, 13 |
| A09 | Security Logging & Alerting Failures(로그와 알림 실패) | 이름의 Monitoring이 Alerting으로 바뀌었다. 알림이 없는 로그는 사고를 찾는 데 거의 쓸모가 없다는 뜻이다 | 29 |
| A10 | Mishandling of Exceptional Conditions(예외 상황을 잘못 다루기) | 새로 들어왔다 | 10, 32 |

### A-5. OWASP API Security Top 10

2023판이 아직 최신이다. (https://api-security.owasp.org/editions/2023/en/0x11-t10/)

API1 Broken Object Level Authorization(BOLA, 남의 객체가 열린다), API2 Broken Authentication, API3 Broken Object Property Level Authorization(객체의 숨겨야 할 속성), API4 Unrestricted Resource Consumption, API5 Broken Function Level Authorization(관리자 기능이 열린다), API6 Unrestricted Access to Sensitive Business Flows, API7 Server Side Request Forgery, API8 Security Misconfiguration, API9 Improper Inventory Management(잊힌 API), API10 Unsafe Consumption of APIs. 9장의 중심은 API1, API3, API5다.

### A-6. 그 밖의 기준

- **ASVS 5.0.0**(2025-05-30): 애플리케이션이 갖출 보안 요구 사항의 목록이다. 항목은 `v5.0.0-1.2.5`처럼 판까지 붙여 인용한다. (https://asvs.owasp.org/)
- **CIS Controls v8.1**: 지금 판이다. CSF 2.0에 맞춰 Govern 기능을 더했다. (https://www.cisecurity.org/controls/v8-1) 발표일과 통제 개수는 이 페이지에서 확인하지 못했다(미확인).
- **CISA Secure by Design**: 안전을 사용자가 아니라 만드는 쪽의 책임으로 두자는 운동이다. 일곱 목표를 담은 서약에 업체 200곳 이상이 서명했다. (https://www.cisa.gov/securebydesign)
- **CISA CPG 2.0**(Cross-Sector Cybersecurity Performance Goals): 항목마다 비용과 효과와 쉬운 정도가 붙어 있어 작은 팀의 점검표로 알맞다. 34장의 뼈대로 쓸 만하다. 항목은 L-2에 옮겼다. (https://www.cisa.gov/cybersecurity-performance-goals-2-0-cpg-2-0)
- **NIST SSDF**(SP 800-218): 1.2판은 아직 초안이다(2025-12-17). (https://csrc.nist.gov/pubs/sp/800/218/r1/ipd)

---

## B. 취약점 관리 (11장의 근거)

### B-1. CVSS 4.0

- 지금 판은 4.0이다. 기본 점수(Base)는 **심각한 정도이지 위험의 크기가 아니며, 혼자 쓰면 안 된다**고 사용자 안내서가 밝힌다. 무엇까지 넣어 셈했는지를 CVSS-B, CVSS-BT(위협), CVSS-BE(환경), CVSS-BTE로 적는다. (https://www.first.org/cvss/v4.0/user-guide , https://www.first.org/cvss/v4.0/specification-document)
- 불일치: CISA의 BOD 26-04 안내문은 "CVSS v4.2 User Guide"라고 적는데, FIRST의 사이트에는 4.0만 있다. 4.0으로 쓴다.

### B-2. EPSS v5

- **앞으로 30일 안에 그 취약점을 노린 공격 활동이 관측될 확률**이다. 지금 모델은 v5(v2026.06.15)이고 2026-06-15부터 쓴다. 앞은 v4(2025-03-17), v3(2023-03-07), v2(2022-02-04), v1(2021-04-14)이다. 날마다 모든 CVE의 점수를 CSV로 공개한다. (https://www.first.org/epss/data , https://www.first.org/epss/how-it-works)
- 공식 사용법이 새로 정리되었다. (https://www.first.org/epss/using-epss)
  - 점수의 평균은 약 2.8%, 중앙값은 약 0.7%다. 어느 30일을 잡아도 공격 활동이 보이는 취약점은 1.5~3%뿐이다.
  - **50%를 문턱으로 삼지 않는다.** 그러면 98.8%를 뒤로 미루는 셈이다. CVSS Critical을 모두 고치는 것과 같은 품으로 고치려면 상위 10%, 점수로는 0.04 이상쯤이다. High 이상과 같은 품이면 0.008쯤이다.
  - KEV에 있으면 EPSS가 낮아도 이미 공격받는 것으로 보고 먼저 고친다.
  - EPSS와 CVSS를 곱하지 않는다. 우리에게 그것이 있는가, 공격자가 닿을 수 있는가, 뚫리면 무거운가를 함께 본다.

### B-3. KEV (실제로 악용된 취약점 목록)

- CISA가 운영한다. 2026-12-18판에 **1,861건**이 있다. 랜섬웨어에 쓰였다고 표시된 것은 366건이다(직접 셈). (https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json)
- 해마다 더해진 수(직접 셈): 2021년 311, 2022년 555, 2023년 187, 2024년 186, 2025년 245, 2026년 377(12-18까지).
- 고치라는 기한이 짧아졌다(직접 셈). 2026년 2월까지는 21일이 대부분, 3~5월은 14일이 중심, 6월부터는 3일이 가장 많다. 12월에 더해진 것은 3일이 41건, 14일이 10건이다.

### B-4. BOD 26-04: 위험에 따라 고치는 순서

- 이름은 "Prioritizing Security Updates Based on Risk", 2026-06-10에 나왔다. BOD 22-01(KEV의 고정 기한)과 BOD 19-02를 **폐지하고 대신한다.** 의무를 지는 곳은 미국 연방 민간 기관뿐이지만, 공개된 기준 가운데 가장 구체적이다. (https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk)
- 네 가지를 묻는다. **인터넷에 열려 있나, KEV에 있나, 공격을 자동화할 수 있나, 뚫리면 완전히 넘어가나(완전 장악과 부분 장악).** 기한은 달력의 날짜로 센다. 아래는 표 1을 옮긴 것이다.

| 인터넷에 열림 | KEV | 자동화 가능 | 완전 장악 | 부분 장악 |
|---|---|---|---|---|
| 예 | 예 | 예 | 3일, 포렌식 점검까지 | 3일 |
| 예 | 예 | 아니오 | 3일, 포렌식 점검까지 | 14일 |
| 예 | 아니오 | 예 | 3일 | 14일 |
| 예 | 아니오 | 아니오 | 14일 | 60일 |
| 아니오 | 예 | 예 | 3일, 포렌식 점검까지 | 14일 |
| 아니오 | 예 | 아니오 | 14일 | 14일 |
| 아니오 | 아니오 | 예 | 60일 | 60일 |
| 아니오 | 아니오 | 아니오 | 다음 시스템 업그레이드 때 | 다음 시스템 업그레이드 때 |

- **인터넷에서 떼어 내는 것도 인정하는 완화다.** 표의 윗줄에서 아랫줄로 내려가므로 기한이 늘어난다. 패치를 바로 못 할 때 할 일로 11장에 쓰기 좋다.
- 기한을 줄인 까닭으로, AI 때문에 패치가 나온 뒤 악용되기까지의 시간이 줄어드는 것을 든다.

### B-5. 이미 뚫렸는지 함께 보기 (포렌식 점검 6단계)

급한 취약점은 고치기만 해서는 모자란다. 고치기 전에 이미 들어왔을 수 있다. 시행 안내(2026-12-10 갱신)의 순서다. 시간은 권장값이다. (https://www.cisa.gov/news-events/directives/bod-26-04-implementation-guidance-prioritizing-security-updates-based-risk)

1. 범위 정하기(2시간 안). 침해됐을 수 있는 망과 떨어진 연락 통로를 쓴다.
2. 증거 보존과 수집(2~24시간). 사라지기 쉬운 것부터, 되도록 고치기 전에 모은다. 무엇을, 어느 시스템에서, 언제, 누가 모았는지 적는다.
3. 긴급 패치(2~24시간).
4. 가두기(6~24시간). 너무 이르면 증거가 사라지고 공격자가 눈치챈다.
5. 분석(24~48시간).
6. 더 넓은 사고 대응으로 올릴지 정하기(48~72시간).

### B-6. SSVC와, 셋을 함께 쓰는 순서

- **SSVC**는 점수 대신 결정을 내는 나무다. CISA판의 결론은 Track(지켜본다), Track*(가까이 지켜본다), Attend(윗선이 챙긴다), Act(당장 움직인다) 넷이다. 판단에 쓰는 값은 악용 상태, 기술적 영향, 자동화 가능 여부, 임무 비중, 공공의 안녕에 미치는 영향이다. (https://www.cisa.gov/stakeholder-specific-vulnerability-categorization-ssvc , https://certcc.github.io/SSVC/)
- KEV 등재, 자동화 가능 여부, 기술적 영향은 CISA가 **모든 CVE에** 답을 매겨 공개한다(Vulnrichment). (https://www.cisa.gov/news-events/directives/bod-26-04-prioritizing-security-updates-based-risk) NVD의 API와 화면에도 SSVC 값이 들어왔다(API 2026-06-17, 화면 08-26). (https://nvd.nist.gov/general/news) 그러니 B-4의 네 질문 가운데 셋은 남이 답해 주고, 우리는 "인터넷에 열려 있나"만 답하면 된다.
- 셋을 함께 쓰는 순서(BOD 26-04와 EPSS 안내를 합친 추론):
  1. 우리가 그것을 쓰는가. 의존성 목록이나 SBOM으로 본다. 안 쓰면 끝이다.
  2. KEV에 있는가, 인터넷에 열려 있는가. 둘 다 예면 3일을 기준으로 움직인다.
  3. KEV에 없으면 자동화 가능과 완전 장악을 본다. 열려 있고 둘 다 예면 역시 3일이다.
  4. 나머지는 EPSS가 높은 순서로 줄을 세운다.
  5. CVSS 기본 점수는 뚫렸을 때의 무게를 가늠하는 데만 쓴다.

### B-7. 새 버전 유예와 긴급 패치의 충돌

새 버전을 며칠 묵히는 설정(C-3)은 공급망 공격을 막지만, 급한 보안 패치까지 묵힐 수 있다. 문서들이 말하는 답은 같다. **평소에는 묵히고, 보안 수정은 그 판만 콕 집어 예외로 둔다.**

| 도구 | 보안 수정은 어떻게 되나 |
|---|---|
| Dependabot | 유예는 버전 업데이트에만 걸린다. 보안 업데이트는 바로 온다. (https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference) |
| Renovate | 보안 업데이트는 `minimumReleaseAge`를 건너뛰고 바로 올린다(`vulnerabilityAlerts`의 값이 따로 있고 기본은 없음). 그러나 **npm이나 pnpm에 직접 건 유예는 그대로 남아** 설치가 막힐 수 있다. 문서는 양쪽을 함께 맞추라고 한다. (https://docs.renovatebot.com/key-concepts/minimum-release-age/) |
| npm | 유예 때문에 `npm audit fix`가 고칠 판을 못 고르면 취약한 판을 그대로 두고, 경고와 함께 0이 아닌 값으로 끝난다. `min-release-age-exclude`에 그 패키지를 넣는다. (https://docs.npmjs.com/cli/v12/using-npm/config/) |
| pnpm | `pnpm audit --fix`가 고친 판을 `minimumReleaseAgeExclude`에 스스로 적어 준다. (https://pnpm.io/cli/audit) |
| Yarn | `npmPreapprovedPackages`에 적거나 명령에 `--no-time-gate`를 붙인다. (https://yarnpkg.com/configuration/yarnrc) |
| uv | `exclude-newer-package`에서 그 패키지만 `false`로 둔다. (https://docs.astral.sh/uv/concepts/resolution/) |

- NIST SP 800-40r4(2022-04)는 패치 상황을 넷으로 나눈다: 평상시 패치, 긴급 패치, 긴급 완화(패치가 없거나 문제가 있을 때 기능을 끄거나 떼어 놓기), 고칠 수 없는 자산. 긴급할 때도 몇 분에서 몇 시간은 일부 서버에 먼저 깔아 보라고 하고, "패치 자체가 침해되었을 수도 있다"고 적었다. 완화는 나중에 진짜 패치로 바꾸고 걷어 낸다. (https://csrc.nist.gov/pubs/sp/800/40/r4/final)
- CISA는 2026-05-28 공급망 경보에서 "새로 올라온 패키지는 적어도 3시간 기다렸다가 받으라"고 했다. 커뮤니티가 악성 패키지를 찾아낼 시간을 버는 것이다. (https://www.cisa.gov/news-events/alerts/2026/05/28/supply-chain-compromises-impact-nx-console-and-github-repositories)

### B-8. NVD와 CVE 프로그램

- **NVD가 모든 CVE를 분석하던 방식을 2026-04-15에 그만뒀다.** 먼저 다루는 것은 KEV에 오른 것(목표는 영업일 하루 안), 연방 정부가 쓰는 소프트웨어, 중요 소프트웨어(행정명령 14028)다. 나머지는 "Lowest Priority"로 남는다. CVE를 낸 기관이 점수를 매겼으면 NVD가 따로 매기지 않는다. 2026-03-01 전에 게시되어 밀려 있던 것은 "Not Scheduled"다. 접수가 2020년에서 2025년 사이 263% 늘었고, 2025년에 분석한 것은 약 42,000건이다. (https://nvd.nist.gov/general/news 의 2026-04-15 글)
- 그래서 **"NVD에 점수가 없다"는 "심각하지 않다"가 아니다.** (추론)
- 2026-04-28에는 NVD에 실린 CVSS v4 점수 약 4,500건(v4 점수가 있는 것의 19%)을 바로잡았다. 셈하는 방식의 오류로 **실제보다 높게** 매겨져 있었다. (같은 주소)
- CVE의 수(직접 셈. NVD API, 거절된 것 제외, 게시일 기준, 2026-12-22 조회): **2025년 48,149건, 2026년은 12-21까지 122,958건으로 약 2.55배다.** 2026년을 나누면 1분기 15,151, 2분기 20,687, 3분기 36,946, 10-01~12-21이 50,174다. 2025년 3분기는 11,725였다. (https://services.nvd.nist.gov/rest/json/cves/2.0) 늘어난 까닭으로 AI를 쓴 취약점 찾기를 꼽지만, 몫이 얼마인지는 확인하지 못했다(미확인).
- **CVE 프로그램의 돈 문제**: 2025년 4월 계약이 끊길 뻔한 뒤 11개월(2026-03-16까지) 연장됐다. 2026-03-09 보도에 따르면 계약을 다시 맺어 만료의 위기가 사라졌고, 1월 21일 이사회 회의록에도 "3월에 자금 절벽은 없다"고 적혔다. (보조, https://www.csoonline.com/article/4142600/) CVE Foundation이 지금 무슨 일을 하는지는 미확인이다.
- 2026-09-23에 CISA가 "성장기에서 품질의 시대로" 옮기겠다는 틀을 냈다. 네 갈래는 운영, 참여, 데이터 기반, 기록의 내용이다. (https://content.govdelivery.com/accounts/USDHSCISA/bulletins/42c23fb) CVE 번호를 줄 수 있는 기관(CNA)은 550곳이 넘고, 이들이 전체 기록의 약 95%를 낸다. (https://www.cve.org/Resources/General/CNA-Technical-Workshop-Meeting-Notes-2026.pdf)

### B-9. SBOM과 VEX

- **SBOM**은 소프트웨어에 든 구성 요소의 목록이다. "그 취약한 라이브러리를 우리가 쓰나"에 답하려고 만든다.
- 형식은 둘이다. **CycloneDX 1.7**(2025-10-21, ECMA-424)이 지금 판이고, 2.0은 2026년 가을 출시와 12월 Ecma 비준을 예고했지만 공식 사이트의 지금 판은 아직 1.7이다. (https://cyclonedx.org/specification/overview/ , https://cyclonedx.org/news/) **SPDX 3.0.1**(2024-12-17)이 지금 판이고 3.1은 후보판(2026-01-24)이다. 국제 표준 번호는 ISO/IEC 5962:2021이다. (https://spdx.dev/use/specifications/)
- SBOM에 최소한 담을 것을 정한 문서가 새로 나왔다. CISA와 NSA, FBI 등이 2026-07-29에 낸 "2026 Minimum Elements for an SBOM"이 2021년 NTIA판을 대신한다. (https://www.cisa.gov/resources-tools/resources/2026-minimum-elements-software-bill-materials-sbom)
- **VEX**는 "이 제품은 그 취약점의 영향을 받는다, 받지 않는다"를 알리는 확인서다. 목록에 있다고 다 뚫리는 것은 아니기 때문에 필요하다. (https://www.cisa.gov/sbom) 형식은 OpenVEX 0.2.0, CSAF, CycloneDX가 있다.

### B-10. SLSA v1.2와 출처 증명의 한계

- **SLSA**는 "이 결과물이 어느 소스에서 어떤 빌드로 나왔나"를 증명하는 수준을 정한다. 지금 판은 v1.2(2025-11-24)이고 소스 쪽 수준(Source Track)이 더해졌다. (https://slsa.dev/spec/v1.2/)
- 빌드 수준: L1은 출처 기록이 있다, L2는 호스팅된 빌드 서비스가 기록에 서명한다, L3은 빌드끼리 격리되고 서명에 쓰는 비밀에 빌드 단계가 닿지 못한다. (https://slsa.dev/spec/v1.2/build-track-basics) npm의 provenance는 L2다.
- **출처 증명은 "안전하다"가 아니라 "여기서 만들어졌다"는 뜻이다.** 2026년 5월 Mini Shai-Hulud(TanStack) 사고에서는 악성 패키지 84개가 유효한 출처 증명을 달고 나갔다. 공격자가 `pull_request_target`으로 들어와 캐시를 오염시키고, 정식 배포 작업의 메모리에서 OIDC 토큰을 꺼내 썼기 때문이다. (https://slsa.dev/blog/2026/05/mini-shai-hulud-what-slsa-can-and-cannot-do)
- 널리 쓰던 `slsa-github-generator`와 `slsa-verifier`는 2026-11-02에 사용 중단이 되었다. 새 글에서 권하지 않는다. (https://slsa.dev/blog/2026/11/slsa-tooling-next-chapter)

### B-11. Sigstore

- 오래 쓰는 서명 키 없이, 로그인한 신원(메일이나 워크플로)으로 서명하고 공개 기록에 남긴다. cosign의 지금 판은 v3.1.7(2026-12-17)이다. (https://github.com/sigstore/cosign/releases)
- 검증할 때는 **누가 서명했는지까지** 지정해야 한다. "서명이 있다"만 보면 공격자가 자기 신원으로 한 서명도 통과한다(추론).

```bash
cosign verify <이미지> \
  --certificate-identity=name@example.com \
  --certificate-oidc-issuer=https://accounts.example.com
```

(https://docs.sigstore.dev/cosign/verifying/verify/)

---

## C. 저장소와 패키지

### C-1. GitHub의 비밀값 검사와 푸시 차단

- **비밀값 검사(secret scanning)**: 공개 저장소에서는 저절로, 무료로 돈다. 조직의 비공개 저장소는 GitHub Secret Protection이라는 유료 상품이 있어야 한다(Team과 Enterprise Cloud에서 살 수 있다). 개인 계정의 비공개 저장소는 대상이 아니다(회사가 계정을 관리하는 경우만 예외). 요금은 확인하지 못했다(미확인). (https://docs.github.com/en/code-security/concepts/secret-security/secret-scanning , https://docs.github.com/en/get-started/learning-about-github/about-github-advanced-security)
- **푸시 차단(push protection)**은 두 가지가 있어 헷갈리기 쉽다. (https://docs.github.com/en/code-security/concepts/secret-security/push-protection)

| | 기본값 | 막는 범위 |
|---|---|---|
| 사용자용 | 켜짐 | 내가 **공개 저장소**로 밀 때 |
| 저장소용 | 꺼짐. Secret Protection이 필요하다 | 그 저장소로 들어오는 모든 푸시 |

- 저장소용도 쓰기 권한이 있는 사람이 까닭을 적으면 그냥 밀 수 있다. 막는 벽이 아니라 멈춰 세우는 턱이다.
- 사용자 정의 패턴과 AI 탐지는 유료다. 2026년에 더해진 것: 비밀값이 든 PR의 병합 막기(2026-09-09, 공개 미리보기, https://blog.github.com/changelog/2026-09-09-block-pull-requests-with-exposed-secrets-from-merging/), Actions 로그에 찍힌 비밀값 알림(2026-12-08, https://blog.github.com/changelog/2026-12-08-secret-scanning-alerts-for-github-actions-workflow-logs/).
- **찾아내면 먼저 폐기하고 새로 만든다.** 문서는 비밀값을 이미 폐기했다면 커밋 이력에서 지우는 일은 대개 필요 없다고 한다. 거꾸로 이력에서 지우기만 하고 폐기하지 않으면 아무것도 막지 못한다.
- 비공개 저장소를 무료로 지키려면 gitleaks나 trufflehog를 커밋 전 훅과 CI에 건다(G절).

### C-2. Dependabot

- 새 버전 유예의 이름은 `cooldown`이다. 필드는 `default-days`, `semver-major-days`, `semver-minor-days`, `semver-patch-days`, `include`, `exclude`다. (https://docs.github.com/en/code-security/reference/supply-chain-security/dependabot-options-reference)
- **2026-07-14부터는 아무것도 적지 않아도 3일을 묵힌다.** 버전 업데이트에만 걸리고 보안 업데이트는 바로 온다. (https://blog.github.com/changelog/2026-07-14-dependabot-version-updates-introduce-default-package-cooldown/)
- 악성 패키지 알림은 따로 켜야 한다. npm은 2026-03-17부터 되고 07-28에 다른 생태계로 넓혔다. (https://blog.github.com/changelog/2026-03-17-dependabot-now-detects-malware-in-npm-dependencies/ , https://blog.github.com/changelog/2026-07-28-dependabot-alerts-on-malicious-packages-across-more-ecosystems/)
- 설치하는 순간 악성 패키지를 막는 GitHub package firewall은 Enterprise Cloud의 공개 미리보기다(npm 2026-10-20, PyPI 12-14). (https://blog.github.com/changelog/2026-10-20-github-package-firewall-in-public-preview/ , https://blog.github.com/changelog/2026-12-14-package-firewall-now-supports-pypi-packages/)

### C-3. 패키지 관리자의 유예와 설치 스크립트 (12장의 중심 표)

"유예"는 올라온 지 얼마 안 된 새 버전을 설치하지 않는 것이다. 단위가 도구마다 다르니 조심한다.

| 도구(확인한 판) | 유예 설정과 단위 | 유예의 기본값 | 의존성의 설치 스크립트 | 급할 때의 예외 |
|---|---|---|---|---|
| npm 12.2.3 | `min-release-age`, **일** | **없음**. 직접 켠다 | **기본으로 안 돈다**(12.0.0, 2026-07-08부터). 허용은 `allowScripts` | `min-release-age-exclude` |
| pnpm 12.30.1 | `minimumReleaseAge`, **분** | **1440분(하루)**, 11.0.0(2026-04-28)부터 | 허용 목록(`allowBuilds`)에 없으면 설치가 오류로 끝난다(`strictDepBuilds` 기본 true) | `minimumReleaseAgeExclude` |
| Yarn 4.19.0 | `npmMinimalAgeGate`, `"3d"`처럼 적는다. 단위를 빼면 **분** | **1일**, 4.15(2026-05-19)부터 | 안 돈다(`enableScripts` 기본 false, 4.14부터) | `npmPreapprovedPackages` |
| Bun 1.5.0 | `[install] minimumReleaseAge`, **초** | 없음 | 안 돈다. 다만 **내장 허용 목록의 패키지는 돈다**. `trustedDependencies: []`로 모두 막는다 | `minimumReleaseAgeExcludes` |
| pip 26.3.1 | `--uploaded-prior-to P3D` | 없음 | `--only-binary :all:`로 빌드 코드 실행을 피한다 | |
| uv | `[tool.uv] exclude-newer = "1 week"` | 없음 | | `exclude-newer-package` |

출처: npm(https://docs.npmjs.com/cli/v12/using-npm/config/ , https://blog.github.com/changelog/2026-07-08-npm-install-time-security-and-gat-bypass2fa-deprecation/), pnpm(https://pnpm.io/settings/dependency-resolution , https://pnpm.io/settings/build , https://pnpm.io/supply-chain-security , https://pnpm.io/blog/releases/11.0), Yarn(https://yarnpkg.com/configuration/yarnrc , https://yarnpkg.com/blog), Bun(https://bun.com/docs/pm/lifecycle , https://bun.com/docs/runtime/bunfig), pip(https://pip.pypa.io/en/stable/cli/pip_install/), uv(https://docs.astral.sh/uv/concepts/resolution/)

**npm 12에서 함께 바뀐 것**

- 의존성의 `preinstall`, `install`, `postinstall`과 node-gyp 빌드가 조용히 건너뛰어지고, 설치 끝에 건너뛴 패키지의 목록이 나온다. `npm approve-scripts --allow-scripts-pending`으로 목록을 보고, `npm approve-scripts <패키지>`로 허락하면 `package.json`의 `allowScripts`에 **검토한 버전까지 박아** 적힌다. (https://docs.npmjs.com/cli/v12/commands/npm-approve-scripts)
- git 주소와 임의의 URL에서 받는 의존성도 기본으로 막는다(`allow-git`, `allow-remote` 기본 none).
- 비슷한 이름에 주의한다. OWASP의 npm 안내서에 나오는 `"lavamoat": { "allowScripts": … }`는 LavaMoat라는 별도 도구의 설정이고, npm 12의 `allowScripts`와 다르다. (https://cheatsheetseries.owasp.org/cheatsheets/NPM_Security_Cheat_Sheet.html)
- `ignore-scripts`의 기본값은 여전히 false다. 우리 프로젝트 자신의 스크립트까지 막는 설정이라 뜻이 다르다.

**pnpm에서 조심할 것**

- `minimumReleaseAgeStrict`를 직접 켜지 않으면, 조건에 맞는 묵은 판이 없을 때 새 판으로 물러선다. 꼭 지키려면 true로 둔다.
- 설정은 `pnpm-workspace.yaml`에 적는다. 11부터는 `.npmrc`에서 인증과 저장소 주소만 읽는다. `onlyBuiltDependencies` 같은 옛 이름은 없어지고 `allowBuilds`로 합쳐졌다.
- `blockExoticSubdeps`(기본 true)는 의존성의 의존성이 git이나 URL에서 오는 것을 막는다. `trustPolicy: no-downgrade`(기본 꺼짐)는 예전에 있던 출처 증명이 새 판에서 사라지면 막는다.
- npm 저장소의 `latest`는 이제 12.30.1이다(2026-12-22 확인).

**Yarn의 기본값**: Yarn의 발표는 "새 프로젝트부터"라고 하고, Renovate 문서는 "설정이 없으면 4.15부터 하루를 쓴다"고 한다(불일치). `.yarnrc.yml`에 직접 적으면 헷갈릴 일이 없다.

### C-4. npm 토큰과 신뢰 배포

- 옛 방식의 토큰은 2025-11에 없어졌고 범위를 좁힌 토큰(granular)만 만들 수 있다. 토큰으로 2단계 인증을 건너뛰는 기능은 기본으로 꺼져 있고 없어질 예정이다. 끝나는 날은 불일치다: 2026-12-14 발표는 2027-02-28이 목표(https://blog.github.com/changelog/2026-12-14-npm-ending-bypass-2fa-direct-publishing-feb-28-2027-whats-next-ga/), 문서 본문은 2027년 1월(https://docs.npmjs.com/about-access-tokens/).
- **신뢰 배포(trusted publishing)**: 토큰을 저장소에 두지 않고, 정해 둔 워크플로가 OIDC로 짧은 토큰을 받아 배포한다. npm 11.5.1 이상과 Node 22.14.0 이상이 필요하다. GitHub Actions(GitHub이 빌려주는 러너만), GitLab.com, CircleCI에서 된다. 문서가 **배포하는 빌드에서는 캐시를 쓰지 말라**고 한다. 캐시 오염으로 뚫린 사고(B-10) 때문이다. (https://docs.npmjs.com/trusted-publishers/)
- **단계 배포(staged publishing)**: 자동화는 올려 두기만 하고, 사람이 2단계 인증으로 승인해야 공개된다. 2026-05-22 정식, npm 11.15.0 이상, `npm stage publish`. 올리는 일만 되는 토큰(stage-only)도 있다(2026-09-18). (https://docs.npmjs.com/staged-publishing/ , https://blog.github.com/changelog/2026-09-18-stage-only-npm-tokens-for-safer-automation/)
- npm은 2026-07-28부터 올라오는 패키지를 검사한다. 그래서 공개가 5분쯤 늦다. (https://blog.github.com/changelog/2026-07-28-npm-publish-time-malware-scanning-and-dual-use-metadata/)
- **PyPI**도 같은 방식의 신뢰 배포가 있고, 받는 토큰의 수명은 15분이다. (https://docs.pypi.org/trusted-publishers/)

### C-5. Gradle (예제가 Kotlin과 Spring Boot라서 12장에 쓴다)

지금 판은 9.9.4와 8.14.9다(둘 다 2026-12-10).

- **의존성 검증**: `gradle/verification-metadata.xml`이 있으면 저절로 켜진다. 만들 때는 `./gradlew --write-verification-metadata sha256,pgp help`처럼 쓴다. 어긋나면 빌드가 멈춘다(`--dependency-verification strict`가 기본). (https://docs.gradle.org/current/userguide/securing_dependencies.html) 옛 주소(`dependency_verification`)는 이 페이지로 옮겨졌다.
- **의존성 잠금**: 빌드 파일에 `dependencyLocking { lockAllConfigurations() }`를 적고 `./gradlew dependencies --write-locks`를 돌리면 `gradle.lockfile`이 생긴다. 잠금에 없는 것이 나오면 멈추게 하려면 `lockMode = LockMode.STRICT`로 둔다. (https://docs.gradle.org/current/userguide/dependency_locking.html)
- **래퍼**: `gradle-wrapper.properties`의 `distributionSha256Sum`으로 받아 온 Gradle을 확인한다. `gradle/actions/setup-gradle`은 v4부터 래퍼 JAR을 저절로 검증한다. 문서는 **모르는 프로젝트에서 `./gradlew`를 돌리지 말라**고 한다. (https://docs.gradle.org/current/userguide/best_practices_security.html)
- 최근 고친 문제: SNAPSHOT의 간접 의존성이 검증을 건너뛰던 것(8.8부터 있었고 9.9.2에서 고침), Kotlin DSL 코드 삽입(9.3부터 있었고 9.9.4에서 고침). (https://docs.gradle.org/current/release-notes.html)
- npm의 유예와 같은 기능은 문서에서 찾지 못했다(미확인). Gradle 프로젝트는 Dependabot의 유예로 대신할 수 있다(추론).

### C-6. Maven Central

올리려면 PGP 서명과 `.md5`, `.sha1`이 있어야 하고 sha256과 sha512는 선택이다. 소스와 javadoc도 함께 올린다. (https://central.sonatype.org/publish/requirements/) 옛 배포 창구 OSSRH는 2025-06-30에 끝났고 Central Portal로 옮겼다. 서명은 "그 키를 가진 사람이 올렸다"를 뜻할 뿐이고, 받는 쪽이 어떤 키를 믿을지 정해 두지 않으면 확인이 되지 않는다. 그 일을 C-5의 검증 파일이 한다(추론).

### C-7. GitHub Actions의 권한과 고정

- **`GITHUB_TOKEN`의 기본 권한**: 개인 계정이 새로 만든 저장소는 contents와 packages 읽기뿐이다. 조직의 저장소는 조직 설정을 물려받으므로 오래된 조직은 쓰기일 수 있다. 워크플로마다 `permissions`를 적어 두는 편이 안전하다. (https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)
- **태그는 옮겨질 수 있으므로 커밋 해시로 고정한다.** 저장소나 조직에서 "Require actions to be pinned to a full-length commit SHA" 정책으로 강제할 수 있다. (2025-08-15부터, https://github.blog/changelog/2025-08-15-github-actions-policy-now-supports-blocking-and-sha-pinning-actions/)
- 해시 고정에도 빈틈이 있다. **내가 고정한 액션이 안에서 부르는 다른 액션은 고정되지 않는다.** Trivy 사고에서 실제로 그렇게 당한 곳이 있다(G-2).
- **잠금 파일(2026-10-28 정식)**이 그 빈틈을 막는다. `gh extension install github/gh-actions-lock`으로 확장을 깔고 저장소 맨 위에서 `gh actions-lock`을 돌리면, 액션이 부르는 액션까지 커밋으로 박은 `.github/workflows/actions.lock`이 생긴다. 손으로 고치지 않는다. Dependabot이 버전을 올릴 때 잠금도 함께 고친다. "Require lockfile" 정책으로 강제할 수 있고, 쓰면 `uses`를 해시로 적지 않아도 된다. 다른 저장소의 재사용 워크플로는 다루지 않으니 그쪽 저장소에도 잠금이 있어야 한다. (https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles , https://blog.github.com/changelog/2026-10-28-github-actions-workflow-lockfiles-are-generally-available/)
- **`pull_request_target`**: 바깥 사람이 보낸 PR에 우리 비밀값과 쓰기 권한을 주는 트리거라 여러 사고의 입구였다. **2026-12-02부터 공개 저장소에서 기본으로 막힌다.** 비공개와 내부 저장소는 그대로다. (https://blog.github.com/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/ , https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target)
- `actions/checkout` v7(2026-06-18)은 그런 상황에서 바깥 PR의 코드를 내려받기를 거부한다. 2026-07-20에 옛 주 버전에도 들어갔다(v1 제외). 그래도 받겠다는 입력의 이름이 `allow-unsafe-pr-checkout`이다. (https://blog.github.com/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/)
- 신뢰가 낮은 트리거에서는 캐시를 읽기만 할 수 있다(2026-06-26, https://blog.github.com/changelog/2026-06-26-read-only-actions-cache-for-untrusted-triggers/). `cache-mode`로 직접 정할 수도 있다(2026-09-10, https://blog.github.com/changelog/2026-09-10-control-github-actions-cache-access-with-cache-mode/).
- **스크립트 주입**: PR 제목이나 브랜치 이름처럼 남이 적는 값을 `run:` 안에 `${{ }}`로 바로 넣지 않는다. `env:`로 옮겨 셸 변수로 쓴다. 공개 저장소에 자체 러너를 붙이지 않는다. (https://docs.github.com/en/actions/reference/security/secure-use)
- `actions/checkout`은 기본으로 토큰을 러너에 남긴다. 뒤에서 git을 쓸 일이 없으면 `persist-credentials: false`로 둔다. (https://docs.zizmor.sh/audits/#artipacked)

2026-12-22의 지금 판과 커밋(예시에 쓸 때는 다시 확인한다)

| 액션 | 판 | 커밋 |
|---|---|---|
| `actions/checkout` | v7.0.1 | `3d3c42e5aac5ba805825da76410c181273ba90b1` |
| `actions/setup-java` | v6.3.0 | `d1374f8ac74474200d16ef8ecee22c7ae7a51880` |
| `gradle/actions` | v6.5.0 | `e8fca55a592a1b6a1217db26eec54c8faaf5aceb` |
| `aws-actions/configure-aws-credentials` | v6.3.3 | `789683517d297d8e6dae7a179e3ab5483a61a739` |
| `actions/dependency-review-action` | v5.0.1 | `bbc44d14a204704ccc493733616cd1e93a0321ec` |
| `zizmorcore/zizmor-action` | v0.9.2 | `1b4550e929643b8b26a62303c6bd64814271a4f1` |

### C-8. OIDC로 AWS에 배포하기

오래 사는 AWS 키를 GitHub에 두지 않고, 워크플로가 돌 때마다 짧은 자격 증명을 받는다. (https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws)

- 공급자 주소는 `https://token.actions.githubusercontent.com`, 대상(audience)은 `sts.amazonaws.com`이다. 워크플로에는 `permissions: id-token: write`가 있어야 한다. 이 권한은 토큰을 받을 수 있다는 뜻이고 무언가를 쓰는 권한이 아니다.
- **역할의 신뢰 정책에서 `sub`를 반드시 좁힌다.** 빼먹으면 남의 저장소도 우리 역할을 쓸 수 있다.
- **2026-07-15 뒤에 만들었거나 이름을 바꾼 저장소는 `sub`의 모양이 다르다.** 이름 뒤에 바뀌지 않는 번호가 붙는다. 저장소 이름을 지운 뒤 남이 같은 이름을 차지해 역할을 훔치는 일을 막기 위해서다. 옛 예제를 베끼면 접속이 거부된다. (https://blog.github.com/changelog/2026-04-23-immutable-subject-claims-for-github-actions-oidc-tokens/)

| 저장소 | `sub`의 값 |
|---|---|
| 예전 저장소, 브랜치 | `repo:octo-org/octo-repo:ref:refs/heads/main` |
| 예전 저장소, 환경(environment) | `repo:octo-org/octo-repo:environment:prod` |
| 새 저장소, 브랜치 | `repo:octo-org@123456/octo-repo@456789:ref:refs/heads/main` |

- 새 저장소에서 환경을 쓸 때의 값은 문서의 예시에서 보지 못했다. 같은 규칙이면 `repo:octo-org@123456/octo-repo@456789:environment:prod`다(추론). 실제 토큰을 찍어 보고 맞춘다.
- 환경을 쓰면 배포 전에 사람의 승인을 받게 할 수 있어 문서도 권한다.

---

## D. 클라우드 (14, 15, 16, 19, 29장)

### D-1. S3

- **새 버킷은 2023년 4월부터 공개 차단(Block Public Access)이 켜지고 ACL이 꺼진 채로 만들어진다.** 그 전에 만든 버킷은 그대로이고, 새 버킷도 차단을 끄고 정책을 붙이면 열린다. (https://aws.amazon.com/about-aws/whats-new/2023/04/amazon-s3-two-security-best-practices-buckets-default/)
- 계정 단위로도 켤 수 있고 네 설정을 모두 켜라고 권한다. 조직 단위 정책도 있다. (https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)
- **SSE-C가 새 버킷에서 기본으로 막혔다**(2026-04). SSE-C는 요청하는 쪽이 준 키로 잠그는 방식이라, 훔친 자격 증명으로 파일을 공격자의 키로 다시 잠그는 랜섬웨어 수법에 쓰였다. SSE-C로 잠근 객체가 하나도 없는 계정은 옛 버킷까지 모두 꺼졌다. 설정 이름은 `PutBucketEncryption`의 `BlockedEncryptionTypes`다. 바레인과 아랍에미리트 리전은 빠졌다. (https://docs.aws.amazon.com/AmazonS3/latest/userguide/default-s3-c-encryption-setting-faq.html) 수법에 쓰였다는 부분의 근거는 이 문서가 아니라 사고 쪽 사실 파일에서 확인한다.

### D-2. 메타데이터 서비스(IMDSv2)와 SSRF

- **IMDSv2**는 먼저 PUT으로 토큰을 받고 그 토큰을 헤더에 붙여야 자격 증명을 내준다. 주소 하나를 대신 부르게 만드는 단순한 SSRF로는 이 두 단계를 밟기 어렵다.
- 기본값은 **어떻게 띄웠느냐에 따라 다르다.** 콘솔의 빠른 시작(2023-11부터), Amazon Linux 2023 이미지, 2024년 중반 뒤에 나온 인스턴스 유형은 v2만 받는다. 그 밖에는 적지 않으면 v1도 열릴 수 있다. (https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-instance-metadata-options.html)
- 계정의 기본값을 **리전마다** 정할 수 있다: `aws ec2 modify-instance-metadata-defaults --http-tokens required`. 이미 떠 있는 인스턴스는 바뀌지 않는다. 강제하려면 `HttpTokensEnforced`를 켜는데, 그러면 v1을 허용한 채 띄우려는 요청이 실패한다. (https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/configuring-IMDS-new-instances.html) Terraform 자원 `aws_ec2_instance_metadata_defaults`의 문서에는 이 강제 옵션이 없다(6.75.0에서 확인).
- **EKS 노드**: 파드가 노드의 역할을 훔쳐 쓰지 못하게 `http-put-response-hop-limit`을 1로 둔다. 토큰 응답이 컨테이너까지 한 번 더 건너가지 못한다. eksctl과 공식 템플릿으로 만든 노드는 **2로 되어 있으니** 확인한다. `hostNetwork: true`인 파드는 이걸로 막지 못한다. (https://docs.aws.amazon.com/eks/latest/best-practices/identity-and-access-management.html)
- **Spring Boot 4.1부터** HTTP 클라이언트가 부를 수 있는 주소를 거를 수 있다. `InetAddressFilter.externalAddresses()`는 사설 대역, 루프백, 그리고 메타데이터 주소가 든 169.254.0.0/16을 막는다. 빈으로 등록하면 자동 설정된 모든 클라이언트에 걸린다. 이름을 풀어 나온 IP를 보기 때문에, 바깥 이름이 안쪽 주소를 가리키게 해 둔 경우도 걸린다. **프록시를 거치면 소용이 없다.** 그때는 프록시에서 막는다. 클라이언트마다 거르는 자리가 다르다: Apache HttpComponents, Jetty, Reactor Netty는 접속할 주소 자체를 거르고, **JDK 클라이언트는 이름을 따로 한 번 풀어 검사한 뒤 접속할 때 다시 푼다.** 그 사이에 답이 바뀌면 빠져나갈 틈이 있으므로(추론) 방지책 예시에는 앞의 셋 가운데 하나를 쓴다. (https://docs.spring.io/spring-boot/reference/io/rest-client.html , 소스: https://github.com/spring-projects/spring-boot/blob/v4.2.1/module/spring-boot-http-client/src/main/java/org/springframework/boot/http/client/InetAddressFilter.java)

### D-3. 루트 계정

- **모든 종류의 계정에서 루트의 다중 인증이 의무다.** 처음 콘솔에 로그인하려 한 뒤 **14일 안에** 등록해야 한다. (https://docs.aws.amazon.com/IAM/latest/UserGuide/enable-mfa-for-root.html) 예전 글에 나오는 35일은 지금 문서에 없다.
- AWS Organizations를 쓰면 멤버 계정의 루트 비밀번호와 키를 아예 지우고 중앙에서 관리할 수 있다. 조직 안에서 새로 만든 계정에는 루트 자격 증명이 처음부터 없다. (https://docs.aws.amazon.com/IAM/latest/UserGuide/id_root-user.html)

### D-4. IAM Access Analyzer

바깥에 열린 자원(외부 접근), 조직 안에서의 접근(내부 접근), 쓰지 않는 권한을 찾아 주고, 정책을 검증하고, CloudTrail 기록으로 꼭 필요한 권한만 담은 정책을 만들어 준다. **외부 접근 분석은 리전마다 켜야 한다.** 정책이 바뀌면 30분쯤 안에 다시 본다. (https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html)

### D-5. GuardDuty

- 기본으로 보는 자료는 CloudTrail 관리 이벤트, VPC 흐름 로그, DNS 기록이다. 이 로그들을 내가 따로 켜 두지 않아도 된다. 처음 켜면 런타임 감시를 뺀 보호 계획이 모두 켜지고 30일은 무료다. (https://docs.aws.amazon.com/guardduty/latest/ug/what-is-guardduty.html)
- 여러 신호를 엮어 하나의 공격으로 보여 주는 Extended Threat Detection은 추가 요금 없이 저절로 켜진다(`AttackSequence:IAM/CompromisedCredentials` 등).
- 본문에 쓸 만한 탐지 이름. 지금 쓰이는 유형은 모두 209개다(직접 셈). (https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-active.html)

| 탐지 이름 | 뜻 | 장 |
|---|---|---|
| `UnauthorizedAccess:IAMUser/InstanceCredentialExfiltration.OutsideAWS` | EC2에 준 자격 증명이 AWS 밖에서 쓰였다 | 15, 29 |
| `Stealth:IAMUser/CloudTrailLoggingDisabled` | 누가 기록을 껐다 | 29 |
| `CryptoCurrency:Runtime/BitcoinTool.B` | 채굴 서버와 통신한다 | 16 |
| `PrivilegeEscalation:Runtime/RuncContainerEscape` | 컨테이너 밖으로 나가려 했다 | 16 |
| `PrivilegeEscalation:Runtime/DockerSocketAccessed` | 도커 소켓을 건드렸다 | 16 |
| `Discovery:S3/AnomalousBehavior` | 평소와 다르게 S3를 뒤진다 | 14, 29 |

- **요금(서울 ap-northeast-2, AWS 가격표 2026-12-16 게시, 달러)**: CloudTrail 관리 이벤트 100만 건에 4.60. 흐름 로그와 DNS 로그는 GB당 1.15(첫 500GB), 그다음 0.58, 0.29, 0.17. S3 데이터 이벤트 100만 건에 0.90, 0.45, 0.23. EKS 감사 로그 100만 건에 2.05, 1.03, 0.26. 런타임 감시는 vCPU 한 개에 한 달 1.66, 0.83, 0.28. EBS 악성코드 검사는 GB당 0.04. 뒤로 갈수록 많이 쓸 때의 단가다. (https://aws.amazon.com/guardduty/pricing/)
- 찾아낸 것을 알림으로 받으려면 EventBridge 규칙을 만든다. 규칙이 없으면 콘솔에 들어가 봐야만 안다(M-6). 새로 찾은 것은 거의 실시간으로 나오고, 같은 일이 되풀이될 때의 알림 간격은 기본 6시간이다. (https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html)

### D-6. Security Hub (이름이 바뀌었다)

- 예전의 Security Hub는 이제 **Security Hub CSPM**이다. 계정의 설정이 기준(AWS Foundational Security Best Practices, CIS, PCI DSS, NIST)에 맞는지 점검한다.
- 지금 그냥 **Security Hub**라고 하면 여러 서비스가 찾아낸 것을 모아 보여 주는 새 통합 화면이다. 화면 자체에는 추가 요금이 없고, 묶음 상품인 Essentials 플랜은 자원 수로 요금을 센다(EC2 한 대, Lambda 12개, ECR 이미지 18개, IAM 신원 125개가 각각 1단위). (https://docs.aws.amazon.com/securityhub/latest/userguide/what-is-securityhub-v2.html , https://aws.amazon.com/security-hub/pricing/)
- Terraform 자원도 둘이다: `aws_securityhub_account`(CSPM), `aws_securityhub_account_v2`(새 Security Hub).

### D-7. CloudTrail

- 아무것도 하지 않아도 **관리 이벤트가 90일** 동안 콘솔에 남는다(event history). 파일을 읽은 일 같은 데이터 이벤트는 여기에 없다. 더 오래, 더 자세히 남기려면 추적(trail)을 만들어 S3에 쌓는다. (https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html)
- 90일이 짧다는 것을 보여 주는 숫자가 F-5에 있다(어떤 침입은 평균 393일 머물렀다).

### D-8. 조직의 울타리와 짧은 수명 자격 증명

- **SCP**는 멤버 계정 안의 사람과 역할이 가질 수 있는 권한의 상한이고, 그 계정의 루트에도 걸린다. **RCP**는 우리 자원에 바깥 사람까지 포함해 누구든 할 수 있는 일의 상한이다. 둘 다 권한을 주지는 않고 줄이기만 하며, **관리 계정에는 걸리지 않는다.** 그래서 관리 계정에서는 서비스를 돌리지 않는다. RCP는 S3, STS, KMS, SQS, Secrets Manager에서 시작해 ECR, DynamoDB, CloudWatch Logs 등으로 넓어졌다. (https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html , https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_rcps.html)
- **사람**: IAM 사용자의 오래 사는 키 대신 IAM Identity Center로 로그인한다. AWS CLI 2.32.0부터는 `aws login`으로 콘솔 로그인을 그대로 써서 최대 12시간짜리 자격 증명을 받는다. (https://docs.aws.amazon.com/signin/latest/userguide/command-line-sign-in.html)
- **AWS 밖의 서버**: IAM Roles Anywhere가 X.509 인증서를 보고 임시 자격 증명을 준다. (https://docs.aws.amazon.com/rolesanywhere/latest/userguide/introduction.html)
- **배포**: GitHub Actions는 OIDC로 받는다(C-8).
- **파드**: EKS Pod Identity로 서비스 계정마다 역할을 하나씩 묶는다. 다만 IMDS를 막지 않으면 파드가 노드의 역할에도 닿으므로 D-2와 함께 쓴다. 문서는 "컨테이너는 보안 경계가 아니다"라고 분명히 적었다. (https://docs.aws.amazon.com/eks/latest/userguide/pod-id-how-it-works.html)

### D-9. 쿠버네티스

지금 판은 v1.38.0(2026-12-16)이고 1.38, 1.37, 1.36이 유지된다. (https://kubernetes.io/releases/)

- **Pod Security Standards**는 세 수준이다. privileged(제한 없음), baseline(알려진 권한 상승을 막음), restricted(단단히 조임). 이름공간에 라벨 `pod-security.kubernetes.io/<enforce|audit|warn>: <수준>`을 붙이면 **Pod Security Admission**이 강제하거나 기록하거나 경고한다. 1.25부터 정식이고 따로 깔 것이 없다. (https://kubernetes.io/docs/concepts/security/pod-security-standards/ , https://kubernetes.io/docs/concepts/security/pod-security-admission/)
- restricted를 통과하려면 파드에 다음을 적는다: `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `capabilities.drop: ["ALL"]`(더해도 되는 것은 `NET_BIND_SERVICE`뿐), `seccompProfile.type: RuntimeDefault`(또는 `Localhost`). hostPath 볼륨은 쓸 수 없다. **적지 않으면 통과하지 못한다.**
- **NetworkPolicy**: 정책이 하나도 없으면 모든 파드가 서로 통한다. 그리고 **지원하는 네트워크 플러그인이 없으면 정책을 만들어도 아무 일도 일어나지 않는다.** (https://kubernetes.io/docs/concepts/services-networking/network-policies/) EKS에서는 VPC CNI에서 켜야 하고 EC2 리눅스 노드에서만 된다(Fargate와 Windows는 안 된다). 관리자용 ClusterNetworkPolicy는 VPC CNI 1.21.0부터다. (https://docs.aws.amazon.com/eks/latest/userguide/cni-network-policy.html)
- **user namespaces**: 컨테이너 안의 root를 노드에서는 아무 권한 없는 사용자로 바꿔 준다. **1.36에서 정식**이 되었다(1.33부터 기본으로 쓸 수 있었다). 저절로 걸리지 않고 파드마다 `hostUsers: false`를 적어야 한다. 리눅스 6.3 이상, containerd 2.0 이상, runc 1.2나 crun 1.9 이상이 필요하다. (https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/)
- **Secret은 기본으로 etcd에 암호화되지 않은 채 저장된다.** base64는 글자를 바꿔 적은 것일 뿐이다. 암호화는 따로 켠다. (https://kubernetes.io/docs/concepts/configuration/secret/ , https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/)
- API를 부를 일이 없는 파드는 `automountServiceAccountToken: false`로 둔다. (https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/)

### D-10. 컨테이너 런타임 탐지

- **Falco** 0.45.2(2026-10-29): 커널에서 일어나는 일을 규칙과 견줘 알린다. **Tetragon** v1.8.0(2026-10-30): 알리는 데서 그치지 않고 프로세스를 막을 수도 있다. 둘 다 Apache-2.0이다. (https://github.com/falcosecurity/falco/releases , https://github.com/cilium/tetragon/releases)
- 이런 도구는 높은 권한으로 돌기 때문에 스스로도 표적이 된다. Tetragon은 2026-07-27에 인증 없는 관리 API 문제(CVE-2026-65960)를 알렸다. (https://github.com/cilium/tetragon/security/advisories)
- 관리형으로는 GuardDuty Runtime Monitoring이 같은 자리에 있다(D-5).

### D-11. 백업을 지키는 잠금 (19, 25장)

랜섬웨어는 백업부터 지우고, 권한이 넓은 자동화는 실수로 백업까지 지운다. 그래서 **지울 수 없는 백업**이 필요하다.

- **AWS Backup Vault Lock**: 거버넌스 모드는 충분한 권한이 있으면 풀 수 있고, **컴플라이언스 모드는 유예 기간이 지나면 루트도 풀 수 없다.** 유예 기간 안에는 되돌릴 수 있다. (https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html)
- **S3 Object Lock**도 같은 두 모드가 있다. 컴플라이언스 모드의 객체는 기간이 끝나기 전에 지울 방법이 계정을 닫는 것뿐이다. (https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)
- 컴플라이언스 모드는 잘못 걸면 되돌릴 수 없고 요금도 계속 나간다. 짧은 기간으로 시험한 뒤 건다(추론).

---

## E. 신원 (5, 6, 7장)

### E-1. 비밀번호 규칙이 바뀌었다 (NIST SP 800-63B-4, 2025-07)

| 예전 상식 | 지금 지침 |
|---|---|
| 여덟 자면 된다 | 비밀번호 **하나만** 쓰면 15자 이상, 다중 인증의 일부면 8자 이상. 최대 길이는 64자 이상을 허용한다 |
| 대문자, 숫자, 특수문자를 섞는다 | 섞으라고 **강요하지 않는다** |
| 90일마다 바꾼다 | 정기 변경을 **강요하지 않는다**. 유출된 증거가 있으면 반드시 바꾸게 한다 |
| 힌트와 보안 질문을 둔다 | 두지 않는다 |
| 붙여넣기를 막는다 | 비밀번호 관리자와 자동 채우기를 허용한다 |
| (없음) | 흔한 비밀번호와 유출된 비밀번호의 목록과 견줘 거절한다 |

- **피싱에 강한 인증**의 정의: 사용자가 조심하는 데 기대지 않고, 가짜 사이트에 비밀이나 쓸 수 있는 인증값이 넘어가지 않게 프로토콜이 막는 것. **사람이 손으로 옮겨 적는 일회용 번호는 해당하지 않는다.** 푸시 승인처럼 다른 통로로 확인하는 방식도 마찬가지다. 신뢰 수준 AAL2에서는 피싱에 강한 수단을 적어도 하나 제공해야 하고, AAL3에서는 반드시 써야 한다. (https://pages.nist.gov/800-63-4/sp800-63b.html)

### E-2. Passkey의 도입과 효과

- 전 세계에서 쓰이는 passkey는 **약 70억 개**로 추정한다(FIDO Alliance, 2026-10-15). (https://fidoalliance.org/7-billion-passkeys-and-counting-the-next-chapter-of-passwordless-authentication/)
- 효과를 잰 자료: FIDO의 Passkey Index 2026년 10월판(소비자 서비스 15곳의 단순 평균, 2026-09-21 집계). 성공한 로그인의 36%가 passkey였다(2025년은 26%). passkey를 쓸 수 있는 계정의 42%가 등록했다(모든 계정으로 치면 약 38%). **로그인 성공률은 93%로, 비밀번호와 기존 다중 인증의 78%보다 높다.** 걸리는 시간은 2.8배 빨라 27초를 아낀다. 피싱 피해를 재는 8곳은 모두 줄었다고 답했다. (https://fidoalliance.org/wp-content/uploads/2026/10/Passkey-Index-October-2026.pdf) passkey를 미는 단체의 자료이고 회원사가 낸 값이라는 점을 함께 적는다.
- 회사 발표로는 Microsoft 사내 사용자와 기기의 99.6%가 피싱에 강한 인증을 쓴다. (https://www.microsoft.com/en-us/security/blog/2026/05/07/world-passkey-day-advancing-passwordless-authentication/)
- **Entra ID는 2026-09-01부터 조직마다 차례로 passkey를 기본으로 바꾸고 있다.** 문자나 음성 인증을 쓰던 사람은 다음에 다중 인증을 할 때 passkey를 등록하라는 안내를 받는다. Microsoft가 보내 주던 문자와 음성 인증은 **2027-02-01에 끝난다.** 꼭 필요한 조직은 다른 통신 사업자를 붙여야 한다. 같은 글에서 AI를 쓴 피싱의 클릭률이 최대 54%로 예전 방식의 약 12%보다 높았다고 밝혔다. (https://www.microsoft.com/en-us/security/blog/2026/07/13/microsoft-entra-id-security-updates-passkeys-are-the-default-authentication-method-in-entra-id/)

### E-3. 관리자 권한은 필요할 때만

늘 관리자인 계정이 없으면, 계정 하나를 훔쳐도 바로 관리자가 되지 못한다.

- AWS: IAM Identity Center에 협력사의 승인 도구를 붙여 임시로 권한을 올린다. (https://docs.aws.amazon.com/singlesignon/latest/userguide/temporary-elevated-access.html) 서버 접속은 Systems Manager의 적시 노드 접근이 자동 승인, 수동 승인, 거부 정책을 갖췄다. 다만 시간이 끝나도 **이미 열린 세션을 끊어 주지는 않는다.** (https://docs.aws.amazon.com/systems-manager/latest/userguide/systems-manager-just-in-time-node-access.html)
- Microsoft Entra: Privileged Identity Management가 같은 일을 한다. (https://learn.microsoft.com/en-us/entra/id-governance/privileged-identity-management/pim-configure)

### E-4. Spring Security 7에서 쓸 수 있는 것

지금 판은 Spring Boot 4.2.1과 Spring Security 7.2.1이다(둘 다 2026-12-18).

- **유출된 비밀번호 거절**: `CompromisedPasswordChecker` 빈으로 `HaveIBeenPwnedRestApiPasswordChecker`를 등록한다. 로그인할 때 걸리면 `CompromisedPasswordException`이 난다. (https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html)
- **Passkey**: 의존성 `org.springframework.security:spring-security-webauthn`을 더하고 `webAuthn { rpId = …; allowedOrigins = … }`를 설정한다. 등록한 passkey는 기본으로 **메모리에만** 저장되니 운영에서는 `JdbcPublicKeyCredentialUserEntityRepository`와 `JdbcUserCredentialRepository`를 쓴다. (https://docs.spring.io/spring-security/reference/servlet/authentication/passkeys.html)
- **다중 인증 강제**: `@EnableMultiFactorAuthentication(authorities = […])`에 `FactorGrantedAuthority.PASSWORD_AUTHORITY`와 `FactorGrantedAuthority.WEBAUTHN_AUTHORITY` 등을 적는다. (https://docs.spring.io/spring-security/reference/servlet/authentication/mfa.html)
- **Actuator**: HTTP로는 `health`만 열려 있고, 메모리를 통째로 내주는 `heapdump`는 접근이 막혀 있다. `management.endpoints.web.exposure.include=*`로 다 여는 설정이 사고의 씨앗이다. (https://docs.spring.io/spring-boot/reference/actuator/endpoints.html)

---

## F. 탐지와 대응 (29, 30장)

### F-1. 로그에 남길 것과 남기지 않을 것

OWASP Logging Cheat Sheet의 목록이다. (https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html)

- **늘 남긴다**: 입력 검증 실패, 로그인의 성공과 실패, 권한 거부, 세션의 이상(서명이 틀린 토큰 등), 오류와 설정 변경, 시작과 종료, TLS 실패.
- **고위험 기능도 남긴다**: 사용자와 권한의 변경, 관리자가 한 일, 기본 계정과 비상 계정의 사용, 민감한 자료 접근, 암호 키의 사용과 교체, 자료 내보내기, 파일 업로드, 역직렬화 실패.
- **한 줄에 들어갈 것**: 언제, 어디서(어느 서비스의 어느 기능), 누가(사용자와 접속 주소), 무엇을 했고 결과가 어땠나.
- **남기지 않는다**: 세션 값, 액세스 토큰, 비밀번호, 접속 문자열, 암호 키, 카드 정보, 민감한 개인정보. 세션을 추적해야 하면 해시로 바꿔 적는다.
- OWASP Top 10의 A09가 이름을 바꾼 까닭(A-4)을 함께 쓴다. **로그가 있는 것과 알림이 오는 것은 다르다.**

### F-2. Sigma: 탐지 규칙을 나누는 공통 형식

- 로그에서 무엇을 찾을지 적는 YAML 형식이다. 핵심 필드는 `logsource`(어떤 로그), `detection`(무엇을 찾나, 끝에 `condition`), `level`(심각도)이다. 이것을 Splunk나 Elastic의 질의로 바꿔 쓴다. 명세는 v2.1.0(2025-09-12)이다. (https://sigmahq.io/docs/basics/rules.html)
- 공개 규칙 묶음의 최신은 r2026-07-01이고, TanStack 공급망 공격을 찾는 규칙도 들어 있다. (https://github.com/SigmaHQ/sigma/releases) 규칙의 라이선스 이름은 확인하지 못했다(미확인).

### F-3. 미끼(canary token, honeytoken)

- 진짜처럼 보이지만 아무도 쓸 일이 없는 키나 파일을 놓아 두고, 누가 건드리면 알림을 받는다. 정상 사용이 없으니 **울리면 거의 언제나 진짜 침입이다**(추론). 작은 팀이 가장 싸게 얻는 탐지다.
- Canarytokens는 무료로 만들 수 있다. AWS API 키, Kubeconfig, MySQL 덤프, DNS 이름, MCP 설정 파일 모양 등이 있다. (https://docs.canarytokens.org/guide/)
- 실제 효과: 2026년 5월 GitHub가 자사 침해를 조사한 글에서 미끼 토큰이 공격자의 추가 행동을 알렸다고 적었다(자세한 것은 facts-code-cloud.md 12장).

### F-4. 사고 대응 안내서

- **CISA의 사고와 취약점 대응 플레이북**은 2021년 11월판이 아직 최신이다. (https://www.cisa.gov/resources-tools/resources/federal-government-cybersecurity-incident-and-vulnerability-response-playbooks) 급한 취약점의 시간표는 B-5가 더 새롭다.
- **KISA "정보통신분야 침해사고 대응 안내서"(개정본)**: 게시일은 2025-08-29인데 첨부 파일 이름이 `261001_…개정.pdf`라 2026-10-01에 고친 판으로 보인다(추론). 개요, 신고, 조치 가이드(유형별, 개인과 기업의 점검 항목, 시스템별)로 이루어져 있다. **본문은 내려받기 오류로 확인하지 못했다**(미확인). (https://www.boho.or.kr/kr/bbs/view.do?menuNo=205021&bbsId=B0000127&nttId=72205)
- **KISA 신고**: 침해 사고를 **알게 된 때부터 24시간 안에** 신고한다(정보통신망법 제48조의3). 늦거나 하지 않으면 5천만 원 이하, 자료를 내지 않으면 1천만 원 이하의 과태료다. (https://www.krcert.or.kr/kr/subPage.do?menuNo=205033) 법의 자세한 내용과 개정은 facts-korea.md를 따른다.
- **증거를 모으는 순서**(RFC 3227). 빨리 사라지는 것부터다: 레지스터와 캐시 → 라우팅 표, ARP, 프로세스 목록, 커널 통계, 메모리 → 임시 파일 → 디스크 → 원격 로그와 감시 자료 → 물리 구성과 망 구성 → 보관 매체. **증거를 다 모으기 전에 끄지 않는다.** (https://www.rfc-editor.org/rfc/rfc3227.txt)
- 비밀값이 샜을 때는 **한꺼번에** 바꾼다. Trivy는 며칠에 걸쳐 나눠 바꾸는 바람에 공격자가 새 값까지 빼냈을 수 있다고 밝혔고, 실제로 두 번째 침해를 겪었다(G-2).

### F-5. 얼마나 늦게 알아채나

| 자료 | 재는 것 | 값 |
|---|---|---|
| Mandiant M-Trends 2026(2025년에 조사한 사고) | 침입부터 **알아챌 때까지**의 중앙값 | **14일**(전년 11일). 첩보와 북한 IT 인력이 관련된 사고는 122일 |
| 같은 자료 | 누가 알아챘나 | 스스로 52%(전년 43%), 바깥의 통보 34%, 공격자의 통보 14% |
| 같은 자료 | BRICKSTORM 백도어 사고 | 머문 기간이 평균 393일. 로그를 90일만 두면 어디로 들어왔는지 찾지 못한다 |
| IBM 2026(2025-03~2026-02에 침해된 조직 600여 곳) | 찾아내고 **가두기까지**의 평균 | 247일(보조. IBM 원문에서는 확인하지 못했다) |

- **14일과 247일을 견주면 안 된다.** 앞은 알아채기까지의 중앙값이고, 뒤는 가두기까지 더한 평균이다. 조사한 회사도 다르다.
- IBM의 평균 비용은 불일치다. IBM 원문은 499만 달러, ASIS와 CSO의 보도는 약 600만 달러다. 원문을 따른다.
- 들어온 길을 M-Trends 2026으로 보면 취약점 악용이 32%로 여섯 해 연속 1위이고, **전화 피싱이 11%로 2위**에 올랐다. 이메일 피싱은 2024년 14%에서 6%로 줄었다. 랜섬웨어 사고는 44%가 공격자의 협박으로 알게 된 것이다. 5장과 19장에 쓸 만하다.
- Verizon DBIR 2026: 들어온 길의 1위가 **취약점 악용 31%**이고 자격 증명 악용은 13%다. KEV에 오른 취약점을 다 고친 비율은 26%(전년 38%), 다 고치는 데 걸린 중앙값은 43일(전년 32일)이다.

출처: https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf , https://www.ibm.com/think/x-force/2026-cost-of-a-data-breach-ai-adversaries-enterprise-risk , https://www.helpnetsecurity.com/2026/07/30/ibm-cost-of-a-data-breach-2026/ (보조), https://www.verizon.com/business/resources/T7a1/reports/2026-dbir-data-breach-investigations-report.pdf

---

## G. 공개 점검 도구 (2026-12-22의 GitHub 릴리스 기준)

### G-1. 무엇을 보고, 어떻게 부르나

명령은 각 저장소의 README와 문서에 있는 꼴이다. 돌려 보지 않았다.

| 보는 것 | 도구 | 최신 | 라이선스 | 기본 명령 |
|---|---|---|---|---|
| 비밀값 | gitleaks | v8.30.1 (2026-03-21) | MIT | `gitleaks git .` |
| 비밀값 | trufflehog | v3.100.2 (12-17) | AGPL-3.0 | `trufflehog git file://. --results=verified` |
| 의존성, 이미지, 설정 | Trivy | v0.77.0 (12-01) | Apache-2.0 | `trivy fs --scanners vuln,secret,misconfig .` |
| SBOM 만들기 | Syft | v1.58.0 (12-16) | Apache-2.0 | `syft <이미지> -o cyclonedx-json` |
| SBOM과 이미지의 취약점 | Grype | v0.124.0 (12-17) | Apache-2.0 | `grype sbom:./sbom.json` |
| 의존성 취약점 | OSV-Scanner | v2.8.0 (12-17) | Apache-2.0 | `osv-scanner scan source -r .` |
| 코드 | Semgrep | v1.190.0 (12-17) | 엔진 LGPL-2.1, 규칙은 따로 | `semgrep ci` |
| 코드 | CodeQL | CLI v2.27.7, 액션 v4.39.7 (12-14) | 조건부 무료 | GitHub의 코드 스캔 설정에서 켠다 |
| Terraform, 쿠버네티스 YAML | Checkov | 3.4.15 (12-13) | Apache-2.0 | `checkov --directory .` |
| AWS 계정 | Prowler | 5.55.0 (12-11) | Apache-2.0 | `prowler aws` |
| GitHub Actions 워크플로 | zizmor | v1.33.1 (11-22) | MIT | `zizmor .` |
| 이미지 서명 | cosign | v3.1.7 (12-17) | Apache-2.0 | B-11 |
| 쿠버네티스 노드 | kube-bench | v0.17.0 (11-30) | Apache-2.0 | `kubectl apply -f job.yaml` |

판과 날짜는 각 저장소의 릴리스 페이지에서 보았다: https://github.com/gitleaks/gitleaks/releases , https://github.com/trufflesecurity/trufflehog/releases , https://github.com/aquasecurity/trivy/releases , https://github.com/anchore/syft/releases , https://github.com/anchore/grype/releases , https://github.com/google/osv-scanner/releases , https://github.com/semgrep/semgrep/releases , https://github.com/github/codeql-action/releases , https://github.com/bridgecrewio/checkov/releases , https://github.com/prowler-cloud/prowler/releases , https://github.com/zizmorcore/zizmor/releases , https://github.com/sigstore/cosign/releases , https://github.com/aquasecurity/kube-bench/releases

도구마다 알아 둘 것

- **gitleaks**는 README에 "기능은 완성되었고 앞으로는 보안 패치만 한다"고 적었다. 만든 사람은 힘을 Betterleaks(v2.0.3, 2026-12-16, MIT)로 옮긴다고 밝혔다. 지금 써도 되지만 새로 고른다면 이 사실을 알려 준다. (https://github.com/gitleaks/gitleaks)
- **trufflehog**는 찾은 키로 실제 로그인을 해 보고 살아 있는 것만 골라 줄 수 있다(`--results=verified`). (https://github.com/trufflesecurity/trufflehog) CI에서는 README의 예시처럼 `trufflehog git file://. --since-commit main --branch feature-1 --results=verified,unknown --fail`로 바뀐 커밋만 본다.
- **Semgrep**의 공개 규칙은 Semgrep Rules License v1.0이라 사내에서 쓰는 것만 된다. 이 규칙으로 서비스를 팔 수 없다. 무료판은 함수 하나나 파일 하나 안에서만 자료의 흐름을 따라간다. (https://docs.semgrep.dev/licensing)
- **CodeQL**의 명령줄 도구는 공개 코드와 학술 연구에만 무료다. 비공개 저장소에는 GitHub의 유료 라이선스가 필요하다. (https://github.com/github/codeql-cli-binaries)
- **Prowler**는 명령줄이 아니라 웹 앱을 띄울 때의 치명적 취약점 권고가 여럿 나왔다(CVE-2026-73263, CVE-2026-59151 등). 바깥에 열어 두지 않는다. (https://github.com/prowler-cloud/prowler/security/advisories)
- **Grype**는 JSON 출력에 저장소 접속 정보가 섞여 나오던 문제(CVE-2025-65965)를 고쳤다. **CodeQL 액션**은 2026-12-14에 토큰이 드러나던 문제(GHSA-r4rr-x8p7-qv2x)를 고쳤다. **cosign**은 2026년에 검증을 건너뛰게 하는 문제를 여러 번 고쳤다. 셋 다 최신으로 둔다.

작은 팀이 하나씩만 고른다면(추론): 비밀값은 gitleaks, 의존성은 OSV-Scanner, 워크플로는 zizmor, 인프라 코드는 Checkov, AWS 계정은 Prowler. 비공개 저장소에서도 모두 무료다.

### G-2. 점검 도구 자신이 뚫린 일

보안 도구는 CI에서 비밀값 곁에 앉아 돌기 때문에 좋은 표적이다. **점검 도구도 남의 코드이고, 다른 의존성과 똑같이 고정하고 묵혀야 한다.** 12장과 13장, 부록 점검표에 이 말을 꼭 넣는다.

- **Trivy(2026-03, 공식 권고 GHSA-69fq-xp46-6x23, CVE-2026-33634)**. 3월 19일 악성 v0.69.4가 약 3시간 떠 있었다. `trivy-action`은 태그 77개 중 76개가 약 12시간, `setup-trivy`는 태그 7개 전부가 약 4시간 바꿔치기됐다. 22일에는 Docker Hub에 악성 v0.69.5와 v0.69.6이 약 10시간 올라 있었다. 뿌리는 2월 말의 앞선 사고다. 그때 비밀값을 바꾸기는 했지만 **한꺼번에 바꾸지 않아 며칠 동안 옛 값과 새 값이 함께 살아 있었고**, 공격자가 그 사이 새 값을 빼내 다시 들어왔을 수 있다고 권고문은 적었다("could have"라고 썼으니 단정하지 않는다). 바뀌지 않는 릴리스(immutable release)와 커밋 해시로 고정한 곳은 안전했다. 다만 2025-04-09보다 앞선 `trivy-action` 커밋으로 고정한 곳은, 그 안에서 부르는 `setup-trivy`가 태그로 되어 있어 당했다. (https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)
- **KICS와 Checkmarx(2026-03~05, 공식 글)**. Trivy 사고에서 샌 자격 증명이 이어졌다. 3월 23일 GitHub Action과 Open VSX의 확장, 4월 22일 Docker Hub의 KICS 이미지(12시 31분~59분, UTC)와 VS Code 확장, 5월 9~10일 Jenkins 플러그인이 차례로 당했다. (https://checkmarx.com/blog/ongoing-security-updates/) 그래서 위 표에 KICS를 넣지 않았다. 지금 다시 안전한지는 판단하지 않았다.
- 표에 있는 나머지 도구(Checkov, Semgrep, Grype, cosign, Prowler, Falco, CodeQL) 자신이 침해된 기록은 찾지 못했다. 검색을 한 번 한 결과라 "없다"고 단정하지는 않는다(미확인).

---

## H. AI 코딩 도구의 방어 (23, 24, 25장)

확인한 판: Claude Code v2.1.354(2026-12-21), Codex 0.179.0(12-17), GitHub Copilot CLI 1.0.129(12-18). 이 분야는 몇 주마다 기본값이 바뀐다. **글을 올리기 직전에 표를 다시 확인한다.**

### H-1. 기본값 견주기 (23장의 중심 표)

| | Claude Code | Codex | Cursor (문서 속 이름은 Grok Build) | Copilot (VS Code) |
|---|---|---|---|---|
| 시작할 때의 승인 방식 | **auto**. 대화형 터미널과 VS Code, v2.1.283부터 | 버전 관리되는 폴더면 작업 폴더 쓰기와 필요할 때 묻기(on-request), 아니면 읽기 전용을 권한다 | Auto-review가 권장 기본(2026-05-29부터) | Manual permissions |
| 명령 샌드박스 | **꺼짐** | **켜짐** | 켜짐(Auto-review에서) | **꺼짐** |
| 샌드박스를 켰을 때의 네트워크 | 권한 방식이 정한다. 목록이 비어 있어도 나갈 수 있다 | 막힘 | 막고, 패키지 저장소 같은 기본 목록만 연다 | **열림** |
| 샌드박스 안에서 작업 폴더 밖 읽기 | 읽힌다. 다만 자격 증명이 있는 흔한 자리는 가린다(v2.1.341부터) | 읽힌다. 막으려면 프로필에 `":root" = "deny"`와 `":minimal" = "read"`를 적는다 | 읽힌다(`readBoundary` 기본 `"system"`) | 정책과 승인이 정한다 |
| 관리자 정책 파일 | `managed-settings.json` | `requirements.toml` | 팀 설정(대시보드) | `copilot/managed-settings.json` |

공통으로 할 말

- **업체들 스스로 "우리 샌드박스나 자동 심사는 보안 경계가 아니다"라고 적었다.** Claude Code 문서는 "Claude가 돌릴 명령을 고를 수 있는 사람, 이를테면 악성 저장소는 우회할 수 있다"고 하고, 모르는 저장소는 컨테이너나 가상 머신에서 열라고 한다. (https://code.claude.com/docs/en/sandboxing) Cursor 문서도 Auto-review를 보안 경계로 보지 말라고 한다. (https://docs.grok.com/build/agents-window/agent/security/run-modes)
- **네트워크를 허용한 곳으로는 읽은 것이 무엇이든 나갈 수 있다.** 그래서 `github.com`처럼 누구나 글을 올릴 수 있는 넓은 주소를 허용 목록에 넣지 않는다. Claude Code와 VS Code 문서가 같은 경고를 한다.
- 허락을 자꾸 물으면 사람은 읽지 않고 누른다. OWASP의 에이전트 안내서는 Claude Code 사용자가 권한 물음의 93%를 승인한다는 Anthropic의 수치를 든다. (https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html) 그러니 "매번 묻기"보다 "할 수 있는 일 자체를 좁히기"가 먼저다.

### H-2. 도구마다 설정 이름

**Claude Code** (https://code.claude.com/docs/en/permission-modes , /sandboxing , /sandbox-setup , /sandbox-admin-config , /managed-settings , /settings-reference)

- 권한 방식은 default(화면 이름 Manual), acceptEdits, plan, auto, dontAsk, bypassPermissions다. `permissions.deny` 규칙은 어느 방식에서도 막는다. 다만 Bash 규칙은 글자를 맞춰 보는 것이라, 같은 일을 다른 모양으로 부르면 빠져나간다.
- 샌드박스는 `/sandbox`나 `"sandbox": { "enabled": true }`로 켠다. 명령만 가두고, **내장 파일 도구와 MCP 서버와 훅은 밖에서 돈다.** 전부 가두려면 sandbox runtime이나 컨테이너를 쓴다.
- 허용하지 않은 주소를 묻지 않고 거절하려면 `sandbox.network.strictAllowlist`, 미리 열어 둘 곳은 `sandbox.network.allowedDomains`, 자격 증명을 가리려면 `sandbox.credentials`다.
- 관리자용: `sandbox.failIfUnavailable`, `sandbox.allowUnsandboxedCommands: false`, `sandbox.network.allowManagedDomainsOnly`, `permissions.disableBypassPermissionsMode: "disable"`, `permissions.disableAutoMode`, `allowManagedPermissionRulesOnly`, `allowManagedHooksOnly`, `allowManagedMcpServersOnly`, `strictKnownMarketplaces`.

**Codex** (문서가 learn.chatgpt.com으로 옮겨졌다. https://learn.chatgpt.com/docs/agent-approvals-security , https://learn.chatgpt.com/docs/permissions , https://learn.chatgpt.com/docs/enterprise/managed-configuration)

- 설정 방식이 둘이고 **섞어 쓸 수 없다.** 옛 방식은 `sandbox_mode`(`read-only`, `workspace-write`, `danger-full-access`)와 `[sandbox_workspace_write] network_access`다. 새 방식은 이름 붙인 권한 프로필이고 아직 베타다: `default_permissions`, `[permissions.<이름>]`, 내장 프로필 `:read-only`, `:workspace`, `:danger-full-access`. 관리자 문서는 새 방식을 권하고 옛 방식을 "legacy"라고 부른다.
- `approval_policy`는 `on-request`, `never`, 세밀하게 나눈 granular가 있다. **`untrusted`는 없어졌다.**
- **함정**: 프로필에서 `network.enabled = true`만 켜면 도메인 규칙이 걸리지 않고 어디로든 나간다. `[features] network_proxy = true`가 함께 있어야 목록이 지켜진다.
- `:workspace`를 이어받으면 `.git`, `.agents`, `.codex`, `.aws`는 읽기만 된다.
- 관리자용 `requirements.toml`: `allowed_approval_policies`, `[allowed_permission_profiles]`(적지 않은 것은 모두 금지), 옛 클라이언트용 `allowed_sandbox_modes`, 읽기 금지 `[permissions.filesystem] deny_read`.

**Cursor** (https://docs.grok.com/build/agents-window/agent/security , /security/run-modes , https://docs.grok.com/build/agents-window/reference/sandbox)

- 이름 불일치: SpaceX가 2026-06-16에 Cursor를 만든 Anysphere를 인수한다고 발표한 뒤(인수가 끝난 날은 미확인) 공식 문서가 docs.grok.com으로 옮겨졌고, 문서 속 이름은 "Grok Build"다. 제품 사이트 cursor.com은 여전히 "Cursor"다. 본문에서는 "Cursor(문서에서는 Grok Build)"라고 한 번 밝히고 Cursor로 쓴다.
- 실행 방식은 Auto-review, Allowlist, Run Everything이다. 설정 파일은 `.cursor/permissions.json`(`terminalAllowlist`, `mcpAllowlist`, `autoRun`)과 `.cursor/sandbox.json`(`networkPolicy.default`, `allow`, `deny`, `readBoundary`)이다. 팀 설정이 이긴다.
- 작업 폴더 밖을 읽지 못하게 하려면 `"readBoundary": "workspace"`를 적는다(3.23부터). 기본은 `~/.ssh`까지 읽힌다.

**Copilot과 VS Code** (https://code.visualstudio.com/docs/agents/run/agent-sandboxing , https://code.visualstudio.com/docs/enterprise/manage-ai-settings , https://blog.github.com/changelog/2026-10-07-local-sandboxing-for-github-copilot-now-generally-available/)

- 로컬 샌드박스가 2026-10-07에 정식이 되었다. `chat.agent.sandbox.enabled`(`"on"`, `"off"`, 기본 off), `chat.agent.sandbox.network.allowNetwork`(기본 true), `allowLocalNetwork`(기본 true), `allowedDomains`, `deniedDomains`다. 허용 목록이 비어 있으면 **아무것도 막지 않는다.** 지금 걸린 정책은 `/sandbox policy`로 본다.
- 회사에서 강제할 때 쓰던 같은 이름의 기기 정책은 사용 중단이다. 대신 Copilot 관리 설정의 `sandbox.enabled`, `sandbox.allowBypass`, `sandbox.userPolicy.network.allowOutbound`를 쓴다. MCP 서버는 `allowedMcpServers`, `deniedMcpServers`다.
- 클라우드 에이전트의 방화벽은 기본으로 켜져 있다. 그러나 에이전트가 Bash 도구로 띄운 프로세스에만 걸리고, 일반 MCP 서버에는 걸리지 않는다. (https://docs.github.com/en/copilot/how-tos/copilot-on-github/customize-copilot/customize-the-firewall)

### H-3. 훅은 실패하면 통과시킨다

"위험한 명령을 막는 훅"을 달아도, **훅이 오류로 죽거나 시간이 넘으면 네 도구 모두 명령을 그대로 통과시키는 경우가 있다.** 23장의 방지책에 훅을 넣는다면 이 줄이 꼭 있어야 한다.

| | 실패했을 때의 기본 | 막히게 하는 설정 | 저장소가 가져온 훅 |
|---|---|---|---|
| Claude Code | 통과 | `"onFailure": "block"`(v2.1.295부터) | 신뢰 대화상자를 받아들인 뒤에 돈다. **`claude -p`와 SDK는 묻지 않고 돌린다**(K-3) |
| Codex | 오류, 시간 초과, 잘못된 응답이면 통과할 수 있다 | 문서에서 찾지 못했다 | 믿은 프로젝트에서만 읽고, 훅마다 내용의 해시를 기억해 바뀌면 다시 검토받는다 |
| Cursor | 죽거나 시간이 넘으면 통과. 응답 모양이 틀리면 Agents Window에서는 막는다 | `failClosed: true` | **Agents Window는 따로 묻지 않고 돌린다.** 터미널 화면(Terminal UI)은 `/hooks-trust`를 거친다 |
| Copilot | 명령 훅의 오류는 거부, **시간 초과는 통과** | 시간 초과를 막는 설정은 찾지 못했다 | 믿은 작업 폴더에서만 돈다 |

출처: https://code.claude.com/docs/en/hooks , https://learn.chatgpt.com/docs/hooks , https://docs.grok.com/build/agents-window/hooks , https://code.visualstudio.com/docs/agent-customization/hooks

---

## I. 해시, 암호화, 서명 (4장)

### I-1. 비밀번호 저장

OWASP Password Storage Cheat Sheet의 지금 값이다. (https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)

| 순서 | 알고리즘 | 최소값 |
|---|---|---|
| 1 | **Argon2id** | 메모리 19 MiB, 반복 2, 병렬 1. 같은 세기의 다른 조합: 46 MiB에 1번, 12 MiB에 3번, 9 MiB에 4번, 7 MiB에 5번 |
| 2 | scrypt | N=2^17, r=8, p=1 |
| 3 | bcrypt | Argon2와 scrypt를 쓸 수 없는 **옛 시스템에만**. 작업 계수 10 이상. 입력은 72바이트까지만 본다 |
| FIPS가 필요할 때 | PBKDF2 | HMAC-SHA256이면 600,000번, HMAC-SHA512면 220,000번 |

- **SHA-256처럼 빠른 해시는 솔트를 넣어도 맞지 않는다.** 빠르다는 것은 훔친 쪽이 맞혀 보기도 빠르다는 뜻이다. 비밀번호 하나를 셈하는 시간은 1초를 넘기지 않게 맞춘다.
- **Spring Security의 기본값을 그대로 쓰면 OWASP의 최소값에 못 미친다.** `Argon2PasswordEncoder.defaultsForSpringSecurity_v5_8()`은 메모리가 16 MiB(`1 << 14` KiB), 반복 2, 병렬 1이다. 19 MiB로 올리려면 생성자에 직접 적는다: `Argon2PasswordEncoder(16, 32, 1, 19456, 2)`(솔트 길이, 해시 길이, 병렬, 메모리 KiB, 반복). BouncyCastle 의존성이 있어야 한다. 새 비밀번호에 쓰이는 `PasswordEncoderFactories`의 기본은 bcrypt이고 세기는 10이라 OWASP의 하한과 같다. (소스 7.2.1: https://github.com/spring-projects/spring-security/blob/7.2.1/crypto/src/main/java/org/springframework/security/crypto/argon2/Argon2PasswordEncoder.java , 문서: https://docs.spring.io/spring-security/reference/features/authentication/password-storage.html)
- 저장한 값 앞에 `{bcrypt}`나 `{argon2}`가 붙어 있어 알고리즘을 섞어 두고 로그인할 때 하나씩 옮겨 갈 수 있다(`DelegatingPasswordEncoder`).

**불일치: KISA의 안내서**. KISA의 "암호 알고리즘 및 키 길이 이용 안내서"는 2018년판이 아직 최신이고, 13쪽에서 비밀번호 저장에 SHA-224/256/384/512, SHA-3, LSH 가운데 고르라고 한다. OWASP의 권고와 어긋난다. (https://www.kisa.or.kr/2060305/form?postSeq=5) 본문에는 둘을 모두 밝히고, 국내 기준은 "일방향 암호화를 하라"는 하한이며 실제로는 Argon2id처럼 느린 해시를 쓰는 편이 안전하다고 적는다(추론). 개인정보보호위원회의 안전성 확보조치 안내서가 비밀번호 해시를 어떻게 적었는지는 확인하지 못했다(미확인).

### I-2. 대칭 암호화

- 자료를 잠글 때는 AES를 **GCM이나 CCM처럼 바뀐 것까지 알아채는 방식**으로 쓴다. 키는 128비트 이상, 되도록 256비트다. ECB는 쓰지 않는다. (https://cheatsheetseries.owasp.org/cheatsheets/Cryptographic_Storage_Cheat_Sheet.html)
- **같은 키로 같은 IV(논스)를 두 번 쓰면 GCM의 보호가 거의 무너진다.** IV는 96비트를 권하고, 무작위로 만든다면 키 하나로 2^32번까지만 쓴다. (NIST SP 800-38D, https://csrc.nist.gov/pubs/sp/800/38/d/final)
- KISA 안내서의 대칭키 알고리즘은 SEED, HIGHT, ARIA, LEA, AES다. (위 KISA 주소)

### I-3. 서명

- 서명은 "내가 만들었고 바뀌지 않았다"를 누구나 확인하게 한다. 비밀을 감추지는 않는다.
- Ed25519(EdDSA)는 2023-02-03의 FIPS 186-5부터 미국 표준으로 승인됐다. (https://csrc.nist.gov/pubs/fips/186-5/final)

### I-4. 전송 암호화

- **TLS 1.3의 표준 문서는 이제 RFC 9846(2026-07)이다.** RFC 8446을 대신한다. 규격 자체가 새 판이 된 것은 아니다. (https://www.rfc-editor.org/rfc/rfc9846.txt)
- OWASP는 TLS 1.3을 기본으로, 1.2는 옛 클라이언트용으로만 두고, 1.0과 1.1은 끄라고 한다. 키 교환은 양자 내성을 섞은 X25519MLKEM768을 맨 앞에 두라고 한다(OpenSSL 3.5부터 된다). (https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Security_Cheat_Sheet.html)

### I-5. 키 관리와 봉투 암호화

- **봉투 암호화**: 자료는 자료 키로 잠그고, 자료 키는 KMS 키로 잠가 자료 옆에 둔다. KMS 키는 검증받은 장비(FIPS 140-3 Level 3) 밖으로 풀린 채 나오지 않는다. 그래서 디스크를 통째로 훔쳐도 KMS를 부를 권한이 없으면 열지 못한다. AWS KMS의 대칭키는 AES-256-GCM이고, Ed25519와 양자 내성 알고리즘(ML-DSA, ML-KEM)도 다룬다. (https://docs.aws.amazon.com/kms/latest/developerguide/kms-cryptography.html)
- 한계: **훔친 자격 증명에 KMS를 부를 권한이 있으면 암호화는 아무것도 막지 못한다**(추론). 4장에서 "암호화했으니 괜찮다"를 조심시키는 자리다.

### I-6. 양자 내성 암호로 옮기는 일정

- **NIST IR 8547이 2026-10-27에 확정됐다.** RSA, ECDSA, EdDSA, DH, ECDH를 **키 길이와 상관없이** 2030년 뒤에는 쓰지 않기를 권하고, 2035년 뒤에는 금지한다. 초안에서는 112비트 세기만 2030년이었는데 넓어졌다. AES-128은 계속 써도 된다. 옛 방식과 새 방식을 섞는 것도 허용한다. (https://csrc.nist.gov/pubs/ir/8547/final)
- 미국 연방의 민감한 시스템은 더 이르다. 키 교환은 2030-12-31, 서명은 2031-12-31까지다(행정명령 14412, OMB M-26-15. 같은 문서에서 인용).
- 표준은 2024-08에 셋이 나왔다: ML-KEM(FIPS 203, 키 교환), ML-DSA(FIPS 204, 서명), SLH-DSA(FIPS 205, 서명). FN-DSA(FIPS 206)와 HQC는 아직 표준이 아니다. (https://csrc.nist.gov/projects/post-quantum-cryptography)
- **국내**: KpqC 공모에서 2025-01에 넷을 뽑았다. 키 교환은 NTRU+와 SMAUG-T, 서명은 HAETAE와 AIMer다. (https://seed.kisa.or.kr/kisa/ngc/pqc.do) KISA가 2026-12-09에 낸 "민간 양자내성암호 전환 가이드(초안)"은 2035년 전체 전환을 목표로, 국가 핵심 영역은 2031년까지 먼저, 민간의 중요한 시스템도 2031년까지 바꿀 필요가 있다고 적었다. (https://www.kisa.or.kr/2060305/form?postSeq=15) 공공에 팔 제품이 거치는 국정원의 암호모듈 검증은 키 교환 알고리즘을 2027-01에 정하고 2029-01부터 탑재를 의무로 한다는 보도가 있다(보조, 국정원 원문 미확인, https://zdnet.co.kr/view/?no=20260920204430).
- 4장에 쓸 만한 한 줄(추론): 우리가 당장 할 일은 알고리즘을 직접 바꾸는 것이 아니라, **TLS 라이브러리와 로드 밸런서를 최신으로 두고 어디에 어떤 암호를 쓰는지 목록을 만드는 것**이다. 지금 훔쳐 두었다가 나중에 푸는 공격 때문에 키 교환이 서명보다 급하다.

---

## J. 옮겨 다니는 공격자를 막기 (17장)

### J-1. 제로 트러스트

- **NIST SP 800-207**(2020-08)의 원칙 일곱: 모든 자료와 서비스를 자원으로 본다, 어디서 온 통신이든 보호한다, 접근은 세션마다 허락한다, 허락은 상황을 보고 정한다, 자산의 상태를 계속 살핀다, 접근 전에 인증과 인가를 엄격히 한다, 모을 수 있는 정보를 모아 나아지게 한다. 한 줄로 줄이면 "사내망에 있다는 것은 믿을 까닭이 되지 않는다"다. (https://csrc.nist.gov/pubs/sp/800/207/final)
- **국내**: 제로트러스트 가이드라인 2.0(2024-12-03)이 번호가 붙은 최신판이다. 뒤이어 성숙도 모델 해설서(2025-12-18), OT 환경 적용 안내서(2025-12-22), 에이전틱 AI 제로트러스트 안내서(2026-11-06)가 나왔다. 3.0은 찾지 못했다. (https://www.kisa.or.kr/2060204)

### J-2. 망 나누기와 서비스 사이의 인증

- **보안 그룹**: 상태를 기억하므로 들어온 연결의 응답은 저절로 나간다. **나가는 규칙은 기본이 "모두 허용"이다.** 서버가 뚫렸을 때 자료가 나가는 길이니 필요한 곳만 연다. (https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html)
- **쿠버네티스 안**: NetworkPolicy를 "모두 막기"로 시작해 필요한 것만 연다(D-9, M-2). 나가는 것까지 막으면 **DNS도 함께 막히니** 허용을 더해야 한다.
- **서비스 사이의 신원**: Istio는 파드마다 인증서를 주고 상호 TLS로 서로를 확인한다. 기본인 PERMISSIVE는 평문도 받으므로 옮긴 뒤 `PeerAuthentication`의 `mode`를 `STRICT`로 바꾼다. (https://istio.io/latest/docs/concepts/security/) 그 신원의 표준이 SPIFFE다. (https://spiffe.io/docs/latest/spiffe-about/overview/) AWS만 쓴다면 VPC Lattice의 인증 정책을 IAM 정책 문법으로 적을 수 있다. (https://docs.aws.amazon.com/vpc-lattice/latest/ug/auth-policies.html)

### J-3. 서버에 들어가는 길

| 방법 | 열린 포트 | 키 관리 | 기록 | 알아 둘 것 |
|---|---|---|---|---|
| SSM Session Manager | 없음 | SSH 키가 없다. IAM으로 정한다 | 누가 언제 들어갔는지는 CloudTrail, 친 명령은 S3나 CloudWatch Logs | **포트 포워딩이나 SSH로 연결한 세션은 내용이 기록되지 않는다** |
| EC2 Instance Connect Endpoint | 공인 IP와 배스천이 필요 없다 | IAM으로 정한다 | CloudTrail | 추가 요금이 없다 |
| 배스천 | 배스천의 22번 | 키를 직접 관리한다 | 직접 마련한다 | 배스천이 뚫리면 안쪽이 모두 열린다 |
| 짧은 수명 SSH 인증서 | 22번 | 서버에 사용자 키를 두지 않는다. 서명하는 CA 하나만 믿는다 | 직접 마련한다 | 인증서가 몇 분에서 몇 시간이면 죽는다 |

- Session Manager (https://docs.aws.amazon.com/systems-manager/latest/userguide/session-manager.html). 옛 콘솔 화면은 2026-12-31에 끝나니 화면 갈무리를 쓸 때 조심한다. EC2 Instance Connect Endpoint (https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/connect-with-ec2-instance-connect-endpoint.html).
- SSH 인증서: `ssh-keygen -s ca_key -I 신원 -n 사용자 -V +30m id_ed25519.pub`로 서명하고, 서버의 `sshd_config`에 `TrustedUserCAKeys`를 적는다. (https://man.openbsd.org/ssh-keygen.1) Vault가 서명을 맡게 할 수도 있고 문서 예시의 수명은 30분이다. (https://developer.hashicorp.com/vault/docs/secrets/ssh/signed-ssh-certificates)

### J-4. 관리자 계정을 나누기

- CISA CPG 2.0의 3.G: 관리자는 **일반 계정과 관리자 계정을 따로** 가지고, 메일과 웹은 일반 계정으로 쓴다. 피싱에 걸려도 관리자 권한이 함께 넘어가지 않는다. (https://www.cisa.gov/cybersecurity-performance-goals-2-0-cpg-2-0)
- 관리자 권한을 필요할 때만 켜는 방법은 E-3이다.

---

## K. 저장소를 여는 순간 실행되는 것 (24장, 5장)

"코드를 읽기만 했는데 뚫렸다"가 되는 길이 넷이다: 편집기의 자동 작업, 패키지 설치 스크립트(C-3), AI 도구의 훅과 MCP 설정, git 자신의 설정. 공통된 답은 **"이 폴더를 믿습니까"라는 물음을 생각하고 누르는 것**인데, 그 물음을 건너뛰는 경우가 있다.

### K-1. git: 내려받기는 안전하고, 압축을 푸는 것은 다르다

git 2.98.0(2026-12-21)에 보안 경계를 설명하는 문서가 새로 생겼다. (https://git-scm.com/docs/gitsecurityboundary)

- **`git clone`은 상대의 설정(config)과 훅을 가져오지 않는다.** 그래서 모르는 저장소를 내려받아 `git log`로 살펴보는 것은 안전하다고 본다.
- **압축 파일로 받은 저장소는 다르다.** 안에 든 `.git`의 설정과 훅이 그대로 살아 있어 git 명령을 치는 것만으로 코드가 돌 수 있다. 먼저 `git clone --no-local <받은 폴더> <깨끗한 폴더>`로 옮긴 뒤 쓴다. `--no-local`이 빠지면 깨끗해지지 않는다. 면접 과제로 압축 파일을 받는 상황(K-6)이 바로 이것이다.
- 저장소 안에 숨겨 둔 또 다른 저장소(bare repository)도 같은 길이 된다. `git config --global safe.bareRepository explicit`으로 막는다. 지금 기본값은 `all`이고 Git 3.0에서 `explicit`으로 바뀐다. (https://git-scm.com/docs/git-config#Documentation/git-config.txt-safebareRepository)
- 편집기와 AI 도구가 뒤에서 `git status`를 저절로 돌리기 때문에 실제 취약점이 되었다. OWASP가 든 예: GitHub Copilot CLI(CVE-2026-45033), 제한 모드의 Zed(CVE-2026-44465), Docker Sandboxes(CVE-2026-121614). (https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)

### K-2. VS Code

- 처음 보는 폴더는 **제한 모드(Restricted Mode)**로 열린다. 에이전트, 터미널, 작업, 디버그, 작업 폴더의 설정, 확장이 제한된다. 믿는다고 누르면 모두 풀린다. 이미 깔린 악성 확장은 막지 못한다. (https://code.visualstudio.com/docs/editing/workspaces/workspace-trust)
- 폴더를 열 때 저절로 도는 작업은 `task.allowAutomaticTasks`가 정한다. 기본은 off이고 처음 한 번 묻는다. 믿지 않는 폴더에서는 절대 돌지 않는다. (https://code.visualstudio.com/docs/debugtest/tasks)
- **폴더를 믿으면 그 안의 `.vscode/mcp.json`과 `.mcp.json`도 함께 믿는다.** 믿기 전에 두 파일을 읽는다. (https://code.visualstudio.com/docs/agent-customization/mcp-servers)
- 확장의 자동 업데이트는 나온 지 12시간이 지난 것만 받는다(`extensions.autoUpdateDelay`의 기본값). 깔 수 있는 확장을 `extensions.allowed`로 좁힐 수 있다. (https://code.visualstudio.com/docs/configure/extensions/extension-marketplace) 2026년 5월 Nx Console 확장의 악성판이 자동 업데이트로 퍼졌다.

### K-3. Claude Code

- 대화형으로 열면 신뢰 대화상자가 먼저 나오고, 받아들이기 전에는 저장소의 훅도, 허용 규칙(`permissions.allow`)도 쓰지 않는다. 저장소가 자기 MCP 서버를 스스로 승인해 둔 것도 인정하지 않는다. 금지 규칙은 처음부터 걸린다.
- **`claude -p`(CI나 스크립트에서 쓰는 꼴)와 SDK에는 그 대화상자가 없다.** 믿은 적 없는 폴더에서도 저장소의 훅과 `env`를 그대로 쓰고, **`.mcp.json`의 서버에 묻지 않고 접속한다.** 허용 규칙과 하위 에이전트에 딸린 훅처럼 몇 가지만 무시한다. 남의 PR을 자동으로 검토하는 CI가 이 길에 걸린다(추론).
- 내가 쓰지 않은 저장소에서 `-p`를 돌릴 때: `--setting-sources user`로 프로젝트 설정과 `.mcp.json`을 아예 읽지 않게 하거나, `--bare`로 훅과 스킬과 MCP를 건너뛴다. 훅만 끄려면 `--settings '{"disableAllHooks": true}'`다. 내 사용자 설정에 적어 두는 것으로는 모자란다. 저장소의 설정이 이겨서 다시 켤 수 있다.

(https://code.claude.com/docs/en/permissions 의 "What runs before you trust a folder")

### K-4. Codex

믿은 프로젝트에서만 `.codex/`의 설정과 훅과 규칙을 읽는다. 내 설정 파일에서 `[projects."/경로"] trust_level = "untrusted"`로 못 믿을 폴더를 정할 수 있다. 훅은 하나씩 검토해 승인하고, 내용이 바뀌면 승인이 풀린다. (https://learn.chatgpt.com/docs/hooks , https://learn.chatgpt.com/docs/config-file/config-basic)

### K-5. 그 밖의 도구

| 도구 | 처음 여는 폴더에서 |
|---|---|
| **Cursor** | **폴더 신뢰 물음이 기본으로 꺼져 있다.** 사용자 설정에 `"security.workspace.trust.enabled": true`를 적어 켠다. 켜면 제한 모드에서는 AI 기능이 돌지 않는다. 문서는 못 믿을 저장소는 다른 편집기로 보라고 한다. (https://docs.grok.com/build/agents-window/agent/security) 프로젝트의 훅도 따로 묻지 않는다(H-3) |
| Copilot CLI | 대화형으로 시작할 때 폴더를 믿는지 묻고, 그 뒤에 프로젝트의 MCP 설정을 읽는다. (https://docs.github.com/en/copilot/concepts/agents/copilot-cli/about-copilot-cli) |
| JetBrains | 처음 열 때 묻고, 안전 모드로 미리 볼 수 있다. **화면 없이(headless) 명령줄로 열면 믿은 것으로 본다.** (https://www.jetbrains.com/help/idea/project-security.html) |
| direnv | `direnv allow`를 치기 전에는 `.envrc`를 읽지 않는다. (https://direnv.net/) |
| mise | **터미널에서 직접 친 mise 명령은 묻지 않고 그 설정을 믿고, 믿었다고 알려 준다.** 매번 확인하려면 paranoid 모드를 켠다. (https://mise.jdx.dev/cli/trust.html) |

### K-6. 모르는 사람이 준 프로젝트를 열 때

"면접 과제"라며 저장소나 압축 파일을 주고 설치하게 하는 수법이 있다. OWASP의 npm 안내서가 정리한 순서다. (https://cheatsheetseries.owasp.org/cheatsheets/NPM_Security_Cheat_Sheet.html)

1. **버려도 되는 가상 머신에서 연다.** 자격 증명도 SSH 키도 없는 것이어야 한다. 이것이 진짜 방지책이고 나머지는 거드는 것이다.
2. 편집기의 제한 모드로 연다.
3. `.npmrc`의 저장소 주소, `.yarnrc.yml`의 `npmRegistryServer`와 `yarnPath`를 본다. Yarn은 `yarnPath`에 적힌 파일을 자기 대신 실행한다.
4. 의존성에 git 주소나 URL, `file:` 경로가 있는지 본다.
5. `npm install --ignore-scripts`로 설치한다. 미루는 것일 뿐이라 `npm start`를 치면 결국 돈다.

이 스터디의 다른 도구라면 `.claude/`, `.codex/`, `.cursor/`, `.vscode/`, `.mcp.json`, `gradlew`도 같은 눈으로 본다(추론).

---

## L. 만들 때부터, 그리고 작은 팀 (32, 34장)

### L-1. 위협 모델링

보안 담당자가 없어도 할 수 있는 형태가 있다. **네 가지를 묻는다: 우리는 무엇을 만드나, 무엇이 잘못될 수 있나, 그래서 무엇을 할까, 충분히 했나.** 자료가 어디서 어디로 흐르는지 그림을 그리고, 믿는 범위가 바뀌는 선(신뢰 경계)을 표시한 뒤, 선을 넘는 화살표마다 묻는다. 한 번 하고 끝내지 않고 설계가 바뀔 때마다 고친다. (https://cheatsheetseries.owasp.org/cheatsheets/Threat_Modeling_Cheat_Sheet.html)

### L-2. 작은 팀의 뼈대로 쓸 CISA CPG 2.0

보안 담당자 없는 다섯 명이 따라갈 만한 항목을 골랐다. 고른 것은 내 판단이다(추론). (https://www.cisa.gov/cybersecurity-performance-goals-2-0-cpg-2-0)

| 항목 | 할 일 | 볼 장 |
|---|---|---|
| 2.B | 알려진 취약점을 고친다 | 11 |
| 2.D | 취약점을 제보받을 창구를 둔다 | 32 |
| 3.B | 비밀번호의 최소 세기를 정한다 | 6 |
| 3.D | 나간 사람의 자격 증명을 거둔다 | 8 |
| 3.F | 다중 인증을 켠다. 첫째는 피싱에 강한 방식, 둘째는 번호를 맞추는 앱 | 7 |
| 3.G | 관리자는 계정을 둘로 나눈다 | 17 |
| 3.H | 최소 권한 | 8, 14 |
| 3.I | 망을 나눈다 | 17 |
| 3.O | 백업하고, 되살려 본다 | 19 |
| 3.Q | 로그를 모은다 | 29 |
| 4.B | 이상한 일을 알아챈다 | 29 |
| 5.B | 신고하는 절차를 정한다 | 30 |
| 6.A | 사고 계획을 적어 둔다 | 30 |

### L-3. 제보 창구

- **security.txt**(RFC 9116): 웹 사이트의 `/.well-known/security.txt`에 연락처를 적는다. 꼭 있어야 하는 필드는 `Contact`와 `Expires` 둘이다. `Expires`는 1년 안의 날짜를 권하니 해마다 고쳐야 한다. (https://www.rfc-editor.org/info/rfc9116)
- **GitHub의 비공개 취약점 제보**: 공개 저장소에서 켤 수 있다. Settings → Security and quality의 Advanced Security → Private vulnerability reporting. 켜면 저장소의 Advisories에 "Report a vulnerability" 단추가 생긴다. (https://docs.github.com/en/code-security/security-advisories/working-with-repository-security-advisories/configuring-private-vulnerability-reporting-for-a-repository)

### L-4. 비밀값 관리

- 한곳에 모으고, 읽을 수 있는 사람과 서비스를 좁히고, 사람이 손으로 옮기지 않게 한다. 데이터베이스처럼 되는 곳은 쓸 때마다 만드는 짧은 자격 증명을 쓴다. 교체 주기는 달력이 아니라 위험을 보고 정하고, **새어 나간 의심이 들면 바로 바꾼다.** (https://cheatsheetseries.owasp.org/cheatsheets/Secrets_Management_Cheat_Sheet.html)
- 프로세스를 다시 띄운다고 이미 나간 짧은 자격 증명이 죽지는 않는다. 발급한 쪽에서 거둬야 한다. (같은 주소)

---

## M. 설정 예시 (공식 문서의 필드로 조립, 돌려 보지 않음)

이름과 계정 번호는 지어낸 것이다. 계정 번호 `111122223333`과 저장소 번호는 문서에 나오는 예시 값이다.

### M-1. Terraform (AWS 공급자 6.75.0의 문서 기준)

```hcl
# 계정 전체의 S3 공개 차단. 네 값의 기본이 모두 false라서 전부 적어야 한다.
# 문서의 첫 예시는 두 개만 적혀 있으니 그대로 베끼지 않는다.
resource "aws_s3_account_public_access_block" "this" {
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# 앞으로 띄우는 인스턴스는 IMDSv2만 받는다. 리전마다 하나씩 필요하고, 이미 뜬 것은 바뀌지 않는다.
resource "aws_ec2_instance_metadata_defaults" "this" {
  http_tokens                 = "required"
  http_put_response_hop_limit = 1
}

resource "aws_guardduty_detector" "this" {
  enable = true
}

# 보호 계획은 자원을 따로 둔다. detector 안의 datasources 블록은 폐기 예정이다.
resource "aws_guardduty_detector_feature" "s3" {
  detector_id = aws_guardduty_detector.this.id
  name        = "S3_DATA_EVENTS"
  status      = "ENABLED"
}

resource "aws_accessanalyzer_analyzer" "external" {
  analyzer_name = "farm-external"
  type          = "ACCOUNT"
}
```

```hcl
# GitHub Actions가 키 없이 배포하는 역할
resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

data "aws_iam_policy_document" "deploy_trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      # 2026-07-15 뒤에 만든 저장소의 모양. 예전 저장소는 번호가 없다 (C-8)
      values = ["repo:saessak-farm@123456/farm-api@456789:ref:refs/heads/main"]
    }
  }
}
```

```hcl
# 지울 수 없는 백업. changeable_for_days를 적으면 컴플라이언스 모드가 되어,
# 그 날수가 지난 뒤에는 루트도 풀 수 없다. 빼면 거버넌스 모드다.
resource "aws_backup_vault_lock_configuration" "farm" {
  backup_vault_name   = aws_backup_vault.farm.name
  min_retention_days  = 7
  max_retention_days  = 35
  changeable_for_days = 3
}
```

출처: https://registry.terraform.io/providers/hashicorp/aws/latest/docs (저장소의 `website/docs/r/`에서 확인). 문서에서 함께 확인한 이름: `aws_organizations_policy`의 `type`은 `SERVICE_CONTROL_POLICY`가 기본이고 RCP는 `RESOURCE_CONTROL_POLICY`다. `aws_iam_organizations_features`의 `enabled_features`는 `RootCredentialsManagement`와 `RootSessions`다. `aws_s3_bucket_object_lock_configuration`의 `mode`는 `COMPLIANCE`와 `GOVERNANCE`다. `aws_eks_pod_identity_association`은 `cluster_name`, `namespace`, `service_account`, `role_arn`을 받는다. OIDC 공급자의 `thumbprint_list`는 이제 선택이고 GitHub이면 적지 않아도 된다.

EKS 노드의 메타데이터는 시작 템플릿에 적는다(D-2).

```hcl
metadata_options {
  http_endpoint               = "enabled"
  http_tokens                 = "required"
  http_put_response_hop_limit = 1
}
```

파드가 메타데이터를 꼭 써야 하면 2로 두라고 하므로, 1로 줄이기 전에 노드의 역할에 기대는 파드가 없는지 본다.

### M-2. 쿠버네티스

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: farm
  labels:
    # 처음에는 warn과 audit만 붙여 어떤 파드가 걸리는지 보고, 고친 뒤 enforce를 붙인다
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/warn: restricted
    pod-security.kubernetes.io/audit: restricted
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: farm
spec:
  podSelector: {}
  policyTypes:
    - Ingress
    - Egress
```

```yaml
# 파드 틀의 spec. restricted를 통과하는 가장 작은 모양에 몇 가지를 더했다
spec:
  hostUsers: false                      # user namespaces. 1.36부터 정식, 직접 켜야 한다
  automountServiceAccountToken: false   # 쿠버네티스 API를 부르지 않는 파드
  securityContext:
    runAsNonRoot: true
    seccompProfile:
      type: RuntimeDefault
  containers:
    - name: api
      image: registry.example/farm-api:1.4.2
      securityContext:
        allowPrivilegeEscalation: false
        readOnlyRootFilesystem: true    # restricted의 조건은 아니다
        capabilities:
          drop: ["ALL"]
```

출처: D-9의 주소와 https://kubernetes.io/docs/tasks/configure-pod-container/security-context/

### M-3. 패키지 관리자

```ini
# .npmrc (npm 12). 단위는 일
min-release-age=3
min-release-age-exclude[]=@saessak/*
```

```yaml
# pnpm-workspace.yaml. 단위는 분
minimumReleaseAge: 4320
minimumReleaseAgeStrict: true
minimumReleaseAgeExclude:
  - "@saessak/*"
allowBuilds:
  esbuild: true
```

```yaml
# .yarnrc.yml
npmMinimalAgeGate: "3d"
npmPreapprovedPackages:
  - "@saessak/*@*"
```

```toml
# bunfig.toml. 단위는 초
[install]
minimumReleaseAge = 259200
```

- 모두 "사흘"이라는 뜻인데 숫자는 3, 4320, 259200으로 다르다. 옮겨 적다가 단위를 틀리기 쉬우니 12장에서 짚어 준다.
- **판이 낮으면 설정을 모르고 지나친다.** 적어 두기만 하고 동작하는지 보지 않아 뚫린 사고가 있다(facts-code-cloud.md 12장, Nx). CI에서 패키지 관리자의 판을 확인한다.
- 우리 회사 이름의 범위(`@saessak`)는 공개 저장소에서도 우리가 가지고 있어야 한다. 남이 같은 이름을 올리면 예외 목록을 타고 바로 들어온다. npm 문서가 같은 말을 한다. (https://docs.npmjs.com/cli/v12/using-npm/config/)

```yaml
# .github/dependabot.yml
version: 2
updates:
  - package-ecosystem: "gradle"
    directory: "/"
    schedule:
      interval: "weekly"
    cooldown:
      default-days: 7
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
```

### M-4. GitHub Actions

```yaml
name: deploy
on:
  push:
    branches: [main]

permissions: {}          # 기본을 비우고 작업마다 필요한 것만 준다

jobs:
  deploy:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write    # OIDC 토큰을 받는 권한. 무언가를 쓰는 권한이 아니다
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: aws-actions/configure-aws-credentials@789683517d297d8e6dae7a179e3ab5483a61a739 # v6.3.3
        with:
          role-to-assume: arn:aws:iam::111122223333:role/farm-deploy
          aws-region: ap-northeast-2
```

남이 적는 값은 환경 변수로 옮겨 쓴다. 고치기 전과 후를 나란히 보이기 좋다.

```yaml
# 고치기 전: PR 제목이 명령의 일부가 된다
- run: |
    echo "제목: ${{ github.event.pull_request.title }}"

# 고친 뒤: 제목은 그냥 글자다
- run: |
    echo "제목: $TITLE"
  env:
    TITLE: ${{ github.event.pull_request.title }}
```

### M-5. Kotlin과 Spring Boot 4.2 (Spring Security 7.2)

```kotlin
@Configuration
class SecurityConfig {

    // OWASP의 최소값에 맞춘 Argon2id. 인자는 솔트 길이, 해시 길이, 병렬, 메모리(KiB), 반복이다
    @Bean
    fun passwordEncoder(): PasswordEncoder {
        val argon2 = Argon2PasswordEncoder(16, 32, 1, 19456, 2)
        return DelegatingPasswordEncoder(
            "argon2id",
            mapOf("argon2id" to argon2, "bcrypt" to BCryptPasswordEncoder()),
        )
    }

    // 유출된 적 있는 비밀번호를 거절한다
    @Bean
    fun compromisedPasswordChecker(): CompromisedPasswordChecker =
        HaveIBeenPwnedRestApiPasswordChecker()
}
```

```kotlin
// 사용자가 준 주소를 부르는 클라이언트에만 건다. Spring Boot 4.1부터
@Service
class PreviewClient {
    private val restClient: RestClient

    init {
        val settings = HttpClientSettings.defaults()
            .withInetAddressFilter(InetAddressFilter.externalAddresses())
        // 접속할 주소 자체를 거르는 클라이언트를 고른다. httpclient5 의존성이 필요하다 (D-2)
        val factory = ClientHttpRequestFactoryBuilder.httpComponents().build(settings)
        restClient = RestClient.builder().requestFactory(factory).build()
    }
}
```

- 필터를 빈으로 등록하면 모든 클라이언트에 걸려, 클러스터 안의 Keycloak 같은 **우리 내부 서비스를 부르는 일까지 막힌다**(추론). 그래서 바깥 주소를 대신 불러 주는 클라이언트에만 거는 예시로 썼다.
- `HaveIBeenPwnedRestApiPasswordChecker`는 바깥 서비스를 부른다. 그 서비스가 멈췄을 때 로그인이 어떻게 되는지는 확인하지 못했다(미확인).

### M-6. 알림

```json
{
  "source": ["aws.guardduty"],
  "detail-type": ["GuardDuty Finding"]
}
```

위는 GuardDuty가 찾은 것을 알림으로 보내는 EventBridge 규칙의 무늬다. 대상으로 SNS 주제를 붙인다. (https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings_eventbridge.html)

루트 계정이 쓰이면 울리는 CloudWatch 지표 필터. Security Hub CSPM의 점검 항목 CloudWatch.1이 정한 모양이라 글자까지 맞춰야 통과한다. (https://docs.aws.amazon.com/securityhub/latest/userguide/cloudwatch-controls.html)

```text
{$.userIdentity.type="Root" && $.userIdentity.invokedBy NOT EXISTS && $.eventType !="AwsServiceEvent"}
```

### M-7. AI 코딩 도구

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Read(./secrets/**)"]
  },
  "sandbox": {
    "enabled": true,
    "network": {
      "strictAllowlist": true,
      "allowedDomains": ["registry.npmjs.org"]
    },
    "credentials": {
      "files": [{ "path": "~/.aws/credentials", "mode": "deny" }],
      "envVars": [{ "name": "GITHUB_TOKEN", "mode": "deny" }]
    }
  }
}
```

위는 Claude Code의 `~/.claude/settings.json`이다. 샌드박스는 셸 명령만 가두므로, 내장 읽기 도구를 막으려면 `permissions.deny`를 함께 적는다.

```toml
# Codex의 ~/.codex/config.toml. 권한 프로필은 아직 베타다
default_permissions = "farm"

[features]
network_proxy = true          # 이것이 없으면 아래 도메인 목록이 지켜지지 않는다

[permissions.farm]
extends = ":workspace"

[permissions.farm.filesystem.":workspace_roots"]
"**/*.env" = "deny"

[permissions.farm.network]
enabled = true

[permissions.farm.network.domains]
"registry.npmjs.org" = "allow"
```

```json
{
  "chat.agent.sandbox.enabled": "on",
  "chat.agent.sandbox.network.allowNetwork": true,
  "chat.agent.sandbox.network.allowedDomains": ["registry.npmjs.org"]
}
```

위는 VS Code의 사용자 설정이다. 목록을 비워 두면 어디로든 나간다. 네트워크가 필요 없으면 `allowNetwork`를 false로 둔다.

```json
{
  "readBoundary": "workspace",
  "networkPolicy": {
    "default": "deny",
    "allow": ["registry.npmjs.org"]
  }
}
```

위는 Cursor의 `.cursor/sandbox.json`이다. 기본으로 여는 주소까지 빼려면 설정 화면의 네트워크 방식을 "sandbox.json Only"로 바꾼다. 사용자 설정에는 `"security.workspace.trust.enabled": true`를 적는다.

---

## N. 부록 점검표에 쓸 후보

새싹농장(개발자 다섯, AWS와 쿠버네티스, GitHub, 보안 담당자 없음)을 기준으로 골랐다. 순서는 효과와 품을 견준 내 판단이다(추론).

**오늘, 30분 안에**

- [ ] AWS 루트 계정에 passkey나 보안 키로 다중 인증을 걸고, 루트의 액세스 키를 지운다 (D-3)
- [ ] 계정 단위 S3 공개 차단의 네 설정을 모두 켠다 (D-1)
- [ ] 쓰는 리전마다 GuardDuty를 켜고, 알림이 사람에게 닿게 한다 (D-5, M-6)
- [ ] GitHub 조직에서 2단계 인증을 의무로 하고, 공개 저장소의 비밀값 검사 결과를 본다 (C-1)
- [ ] npm을 쓰면 `min-release-age`를 적고 판이 12 이상인지 확인한다 (C-3)
- [ ] 각자의 AI 코딩 도구에서 샌드박스와 네트워크의 지금 상태를 본다 (H-1)

**이번 주에**

- [ ] 저장소와 CI에 놓인 오래 사는 AWS 키를 OIDC로 바꾸고 옛 키를 지운다 (C-8)
- [ ] 신뢰 정책의 `sub`가 우리 저장소와 브랜치로 좁혀져 있는지 본다 (C-8)
- [ ] 워크플로마다 `permissions`를 적고, 잠금 파일을 만들거나 커밋 해시로 고정한다 (C-7)
- [ ] 커밋 전 훅과 CI에 비밀값 검사를 건다 (G-1)
- [ ] IMDSv2만 받게 계정 기본값을 바꾸고, 이미 뜬 인스턴스를 확인한다 (D-2)
- [ ] 이름공간에 Pod Security의 `warn`과 `audit` 라벨을 붙여 무엇이 걸리는지 본다 (D-9)
- [ ] 나간 사람의 계정과 토큰, 쓰지 않는 접근 권한을 거둔다 (D-4, L-2)

**이번 달에**

- [ ] 되살려 본 백업을 만든다. 하나는 잠가 둔다 (D-11)
- [ ] 관리자는 계정을 둘로 나눈다 (J-4)
- [ ] 서버 접속을 SSM으로 옮기고 22번 포트를 닫는다 (J-3)
- [ ] NetworkPolicy를 "모두 막기"에서 시작해 연다. 플러그인이 지원하는지 먼저 본다 (D-9)
- [ ] 미끼 토큰을 저장소와 서버에 하나씩 놓는다 (F-3)
- [ ] 패치 기준을 한 장으로 적는다: KEV에 있고 인터넷에 열려 있으면 사흘 (B-4, B-6)
- [ ] 사고가 나면 누가 무엇을 하는지, KISA에 24시간 안에 누가 신고하는지 적는다 (F-4)
- [ ] 비밀값을 한꺼번에 바꾸는 연습을 한 번 한다 (F-4, G-2)

---

## O. 미확인과 불일치

**미확인**

- GitHub Secret Protection의 지금 요금.
- KISA "정보통신분야 침해사고 대응 안내서" 개정본의 본문. 내려받기가 오류 화면으로 끝났다. 파일 이름으로만 2026-10-01 개정이라고 짐작했다.
- 개인정보보호위원회의 안전성 확보조치 안내서가 비밀번호 해시를 어떻게 적었는지.
- 국정원 암호모듈 검증의 양자 내성 일정. 보도로만 보았다.
- IBM의 "평균 247일"이 적힌 IBM 원문.
- CVE Foundation의 지금 역할. 2026년에 CVE가 2.5배로 늘어난 까닭 가운데 AI의 몫.
- Cursor를 만든 Anysphere의 인수가 끝난 날.
- Gradle에 새 버전 유예 기능이 있는지. 문서에서 찾지 못했다.
- CIS Controls v8.1의 발표일과 통제 개수. Sigma 규칙의 라이선스 이름.
- Checkov, Semgrep, Grype, cosign, Prowler, Falco, CodeQL이 2026년 하반기에 침해된 적이 있는지. 한 번 검색해 찾지 못했을 뿐이다.
- Codex와 Copilot에서 훅의 시간 초과를 "막힘"으로 바꾸는 설정이 있는지.
- 새 저장소(불변 `sub`)에서 환경을 쓸 때의 정확한 값. 규칙에서 이끌어 냈다(C-8).

**불일치**

- IBM의 2026년 평균 비용: IBM 원문 499만 달러, ASIS와 CSO의 보도 약 600만 달러. 원문을 따른다.
- npm이 2단계 인증을 건너뛰는 토큰의 직접 배포를 끝내는 때: 2026-12-14 발표는 2027-02-28, 문서 본문은 2027년 1월.
- CVSS의 판: CISA 안내문은 4.2, FIRST는 4.0. 4.0이 맞다.
- 비밀번호 저장: KISA의 2018년 안내서는 SHA-2 계열, OWASP는 Argon2id(I-1).
- Yarn의 유예 기본값: Yarn의 발표는 "새 프로젝트부터", Renovate 문서는 "설정이 없으면 4.15부터"(C-3).
- Cursor의 이름: 문서는 Grok Build, 제품 사이트는 Cursor(H-2).

**링크와 판을 다시 볼 것**

- 액션의 커밋 해시(C-7), 점검 도구의 판(G-1), AI 도구의 기본값(H-1)은 몇 주면 낡는다. 글을 올리기 직전에 다시 확인한다.
- Codex 문서는 developers.openai.com에서 learn.chatgpt.com으로, Cursor 문서는 cursor.com/docs에서 docs.grok.com으로 옮겨졌다. 옛 주소로 걸지 않는다.
- Session Manager의 옛 콘솔 화면은 2026-12-31에 끝난다.
- OWASP Cheat Sheet는 판 번호 없이 바뀐다. 값을 옮길 때 확인한 날짜를 함께 적는다.

---

## P. 흔히 잘못 알려진 것

**기준과 취약점**

1. **"ATT&CK의 전술은 14개다."** 2026년 4월부터 15개다. Defense Evasion은 없어지고 Stealth와 Defense Impairment로 나뉘었다. (A-1)
2. **"NIST의 사고 대응은 네 단계 순환이다."** 2025년의 Rev.3이 그 그림을 버리고 CSF의 여섯 기능에 맞췄다. 네 단계로 설명해도 되지만 "지금 표준"은 아니다. (A-3)
3. **"KEV에 오르면 3주 안에 고치면 된다."** 그 규칙(BOD 22-01)은 2026년 6월에 폐지됐다. 지금은 조건에 따라 3일, 14일, 60일이고, 2026년 12월에 오른 것은 대부분 3일이다. (B-3, B-4)
4. **"CVSS가 높은 순서로 고친다."** CVSS 기본 점수는 심각한 정도이지 위험이 아니다. 실제로 공격받는지, 우리 것이 열려 있는지를 먼저 본다. (B-1, B-6)
5. **"EPSS가 50%를 넘으면 위험하다", "EPSS에 CVSS를 곱한다."** 50%를 문턱으로 삼으면 98.8%를 놓친다. 중앙값이 0.7%라 4%만 넘어도 상위 10%다. 곱하지 말라고 공식 문서가 적었다. (B-2)
6. **"NVD에 점수가 없으면 별것 아니다."** NVD는 2026년 4월부터 일부만 분석한다. 점수가 없다는 것은 아직 보지 않았다는 뜻이다. (B-8)
7. **"패치하면 끝이다."** 고치기 전에 이미 들어왔을 수 있다. 급한 것은 침해 흔적까지 함께 본다. (B-5)

**공급망**

8. **"npm install을 하면 의존성의 스크립트가 돈다."** npm 12부터는 기본으로 돌지 않는다. 다만 새 버전 유예는 여전히 직접 켜야 하고, npm 11 이하는 예전 그대로다. (C-3)
9. **"유예를 켜면 보안 패치도 늦어진다."** Dependabot은 보안 업데이트를 묵히지 않는다. 패키지 관리자에 직접 건 유예는 묵힌다. 그 판만 예외로 넣는다. (B-7)
10. **"출처 증명이 붙어 있으면 안전하다."** 어디서 만들어졌는지를 말할 뿐이다. 2026년 5월에 악성 패키지 84개가 유효한 증명을 달고 나갔다. (B-10)
11. **"액션을 커밋 해시로 고정하면 끝이다."** 그 액션이 안에서 부르는 액션은 고정되지 않는다. 잠금 파일이 그것까지 잡는다. (C-7, G-2)
12. **"보안 도구는 믿어도 된다."** Trivy와 KICS가 2026년에 뚫려 비밀값을 훔치는 통로가 되었다. 점검 도구도 고정하고 묵힌다. (G-2)
13. **"커밋 이력에서 지우면 새어 나간 키가 해결된다."** 먼저 폐기한다. 폐기했다면 이력은 대개 지우지 않아도 된다. (C-1)
14. **"GitHub이 비공개 저장소의 비밀값도 무료로 막아 준다."** 무료로 막는 것은 공개 저장소로 미는 푸시다. (C-1)
15. **"gitleaks는 계속 발전하는 도구다."** 기능 추가는 끝났고 보안 패치만 나온다. (G-1)

**클라우드와 쿠버네티스**

16. **"S3 버킷은 기본이 공개다."** 2023년 4월부터 새 버킷은 막힌 채로 만들어진다. 사고는 옛 버킷과, 누가 일부러 연 버킷에서 난다. (D-1)
17. **"암호화한 S3는 공개되어도 안전하다."** 권한이 있는 요청에는 풀어서 준다. 암호화는 접근 제어를 대신하지 못한다(추론). (I-5)
18. **"IMDSv2가 기본이니 신경 쓸 것이 없다."** 어떻게 띄웠느냐에 따라 v1이 열릴 수 있고, 이미 뜬 인스턴스는 그대로다. (D-2)
19. **"루트 계정의 다중 인증은 선택이다", "35일 안에 하면 된다."** 의무이고 14일이다. (D-3)
20. **"SCP를 걸면 관리 계정도 막힌다."** 관리 계정에는 SCP도 RCP도 걸리지 않는다. (D-8)
21. **"Security Hub를 켰다."** 예전의 것은 Security Hub CSPM이다. 지금의 Security Hub는 다른 화면이다. (D-6)
22. **"쿠버네티스 Secret은 암호화되어 있다."** base64로 적었을 뿐이고 기본은 암호화되지 않은 채 저장된다. (D-9)
23. **"NetworkPolicy를 만들었으니 막힌다."** 지원하는 네트워크 플러그인이 없으면 아무 일도 일어나지 않는다. EKS에서는 켜야 한다. (D-9)
24. **"user namespaces가 정식이 되었으니 컨테이너의 root는 이제 안전하다."** 파드마다 `hostUsers: false`를 적어야 한다. (D-9)

**계정과 암호**

25. **"비밀번호는 90일마다, 특수문자를 섞어서."** 지금 NIST 지침은 둘 다 강요하지 말라고 한다. 길이와 유출 목록 대조가 먼저다. (E-1)
26. **"일회용 번호를 쓰니 피싱에 안전하다."** 사람이 옮겨 적는 번호는 피싱에 강한 인증이 아니다. 가짜 사이트에 그대로 적어 준다. (E-1)
27. **"SHA-256에 솔트를 넣으면 비밀번호 저장으로 충분하다."** 빠른 해시라 맞지 않는다. Argon2id를 쓴다. (I-1)
28. **"프레임워크의 Argon2 기본값이면 권고를 지킨 것이다."** Spring Security의 기본은 16 MiB로 OWASP의 최소 19 MiB보다 낮다. (I-1)
29. **"TLS 1.3은 RFC 8446이다."** 2026년 7월부터 RFC 9846이다. (I-4)
30. **"양자 내성은 2035년까지 여유가 있다."** NIST는 2030년 뒤부터 옛 방식을 쓰지 말라고 권한다. 지금 훔쳐 두고 나중에 푸는 공격 때문에 키 교환이 더 급하다. (I-6)

**탐지와 대응**

31. **"로그를 남기고 있으니 알 수 있다."** 알림이 없으면 아무도 보지 않는다. OWASP가 항목 이름을 Alerting으로 바꾼 까닭이다. (A-4, F-1)
32. **"CloudTrail이 다 기록한다."** 기본은 관리 이벤트 90일뿐이다. 누가 파일을 읽어 갔는지는 따로 켜야 남는다. (D-7)
33. **"SSM으로 들어가면 모든 명령이 기록된다."** 포트 포워딩과 SSH로 연결한 세션은 내용이 남지 않는다. (J-3)
34. **"침해를 알아채는 데 평균 247일", "14일."** 재는 것이 다르다. 앞은 가두기까지의 평균, 뒤는 알아채기까지의 중앙값이다. (F-5)
35. **"사고가 나면 전원부터 끈다."** 메모리의 증거가 사라진다. 망에서 떼어 내고, 증거를 모으고, 그다음에 끈다. (F-4)

**AI 코딩 도구와 저장소**

36. **"샌드박스를 켰으니 네트워크도 막혔다."** VS Code는 켜도 열려 있고, Claude Code는 권한 방식이 정하며, Codex의 프로필은 프록시를 함께 켜야 목록이 지켜진다. (H-1, H-2)
37. **"훅으로 위험한 명령을 막았다."** 훅이 죽거나 시간이 넘으면 통과할 수 있다. (H-3)
38. **"신뢰하지 않은 폴더의 설정은 쓰이지 않는다."** `claude -p`, 화면 없이 여는 JetBrains, 기본 설정의 Cursor는 묻지 않는다. (K)
39. **"저장소를 받아 보기만 했으니 괜찮다."** `git clone`은 그렇다. 압축 파일을 풀어 git 명령을 치면 그렇지 않다. (K-1)

## 집필하면서 새로 확인한 것 (2026-12-22)

앞의 절과 다르면 여기를 따른다. 근거는 reports/05-06.md에 있다.

- Spring Boot 4.2에서 전달 머리글 설정의 이름이 `server.request.header.forwarded.strategy`(값 `web-server`, `framework`)로 바뀌었다. 옛 `server.forward-headers-strategy`는 4.2.0부터 폐기 예정이다.
- Spring Security의 유출 비밀번호 확인은 확인 서비스에 닿지 못하면 오류를 기록하고 통과시킨다(7.2.1에서 실행해 확인).
- AWS 자격 증명 보고서의 루트 줄은 `password_enabled`가 문서의 판마다 `not_supported`이거나 `TRUE`, `FALSE`다. 다중 인증이 없는 계정을 거를 때는 `== "true"`가 아니라 `!= "false"`로 쓴다.
