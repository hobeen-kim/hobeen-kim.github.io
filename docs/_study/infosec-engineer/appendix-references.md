---
title: "참고 자료"
description: "정보보안기사 스터디의 본문이 근거로 든 바깥 문서 가운데 다시 찾아 읽을 만한 것을 골라, 무엇을 담은 문서이고 어느 장에서 썼는지 적은 목록이다."
date: 2026-12-24
tags: [정보보안기사, 참고 자료]
glossary: false
prev: /study/infosec-engineer/appendix-glossary
next: false
---

# 참고 자료

본문이 근거로 든 바깥 문서는 1,200개쯤 된다. 그 가운데 다시 찾아 읽을 만한 것을 골라 갈래로 나눴다. 줄마다 무엇을 담은 문서인지 적고, 끝의 괄호에 그 문서를 쓴 장의 번호를 붙였다. 링크는 2026년 12월 24일에 확인했다. 안내서와 제품 문서는 그 뒤로 바뀌었을 수 있다.

시험 전에 이 목록을 다 읽을 필요는 없다. 시험에 필요한 내용은 본문에 실어 두었으니, 근거를 직접 보고 싶을 때나 시험이 끝난 뒤에 펴면 된다. 공격하는 방법을 자세히 풀어 쓴 글은 본문에 걸었더라도 여기에는 넣지 않았다.

::: details 이 페이지의 차례
[[toc]]
:::

## 1. 더 공부할 때

시험을 마친 뒤 이어서 볼 만한 자료를 여덟 가지 골랐다. 이 절에서만 끝의 괄호가 어느 장 다음에 보면 좋은지를 뜻한다.

- [소프트웨어 개발 보안 가이드](https://www.kisa.or.kr/2060204/form?postSeq=5): 설계할 때 정할 20항목과 코드에서 없앨 보안약점 49개를 하나씩 풀어 쓴 한국인터넷진흥원의 안내서다. (73장)
- [OWASP Cheat Sheet Series](https://cheatsheetseries.owasp.org/): 웹을 안전하게 만드는 법을 주제마다 한 쪽으로 정리했다. 로그인이나 파일 올리기를 만드는 날 그 주제만 펴 보면 된다. (72장)
- [Wireshark 사용 설명서](https://www.wireshark.org/docs/wsug_html_chunked/)와 [예제 캡처 모음](https://wiki.wireshark.org/SampleCaptures): 남이 잡아 둔 패킷을 열어, 본문에서 그림으로 본 연결과 질의를 한 줄씩 따라가 볼 수 있다. (53장)
- [Snort 3 Rule Writing Guide](https://docs.snort.org/): 시험은 2.9의 문법으로 준비하지만 지금 새로 설치하는 것은 3이다. 새 판의 규칙을 처음부터 설명한다. (59장)
- [MITRE ATT&CK](https://attack.mitre.org/): 실제 공격에서 본 수법을 단계마다 모으고, 수법마다 알아채는 법과 막는 법을 붙여 두었다. (41장)
- [NIST Cybersecurity Framework 2.0](https://csrc.nist.gov/pubs/cswp/29/the-nist-cybersecurity-framework-csf-20/final): 회사가 보안에서 할 일을 여섯 갈래로 나눠, 통째로 빠뜨린 것이 없는지 보게 한다. (90장)
- [보호나라의 보안공지](https://www.boho.or.kr/kr/bbs/list.do?menuNo=205020&bbsId=B0000133): 새로 알려진 취약점과 올려야 할 판을 우리말로 알린다. (82장)
- [KISA 아카데미](https://academy.kisa.or.kr/): 한국인터넷진흥원이 여는 보안 교육을 모은 누리집이다. 실전형 사이버훈련장처럼 손으로 해 보는 과정도 있다. (80장)

## 2. 시험과 출제기준

시행기관은 한국방송통신전파진흥원이다. 날짜와 기준은 바뀔 수 있으니 접수하기 전에 다시 연다. 이 문서들을 풀어 쓴 곳은 [시험 안내와 답안 쓰는 법](/study/infosec-engineer/exam-guide)이다.

- [자격검정 누리집](https://www.cq.or.kr): 원서를 내고 합격을 확인하는 곳이다. (시험 안내)
- [출제기준](https://www.cq.or.kr/qh_cusgm10_001.do): 종목마다 출제기준을 올려 두는 게시판이다. "정보보안 종목 출제기준(2027.1.1. ~ 2029.12.31.)"을 고른다. (시험 안내)
- [2027년 시행 계획](https://www.cq.or.kr/qh_quagm03_001.do): 회차마다 접수하고 시험을 보고 발표하는 날짜가 있다. (시험 안내)
- [실기의 문제유형과 배점 변경 안내](https://www.cq.or.kr/qh_cusgm01_003.do?inqireCn=&menuFg=&pageIndex=1&menuPg=&menuTp=m_100000001235&menuId=m_100000001236&inqireSe=1&menuTm=m_100000001235&bbscttNo=617): 2023년부터 쓰는 단답형, 서술형, 실무형의 문항 수와 점수를 알린 공지다. (시험 안내)
- [응시 자격](https://www.cq.or.kr/qh_quagm14_001.do): 내 학력과 경력으로 시험을 볼 수 있는지 스스로 따져 보는 곳이다. (시험 안내)
- 자주 묻는 질문의 [시험 시행](https://www.cq.or.kr/qh_faqgm01_005.do?menuId=m_100000002051&menuTp=m_100000002010&menuTm=m_100000002000)과 [실기와 점수](https://www.cq.or.kr/qh_faqgm01_007.do?menuId=m_100000002071&menuTp=m_100000002010&menuTm=m_100000002000): 계산기를 써도 되는지, 채점 기준을 왜 공개하지 않는지 답해 두었다. (시험 안내)
- [국가기술자격법 시행령](https://www.law.go.kr/법령/국가기술자격법시행령): 필기에 붙은 뒤 2년 동안 필기를 면제해 준다는 조문(제21조)이 들어 있다. (시험 안내)

## 3. 표준

영어로 된 문서가 대부분이다. 처음부터 끝까지 읽기보다, 본문의 문장이 어디서 왔는지 궁금할 때 그 부분만 찾아본다.

### RFC: 주소와 연결

RFC는 인터넷에서 쓰는 약속을 번호를 매겨 펴낸 문서다. 내용이 바뀌면 있던 글을 고치지 않고 새 번호로 다시 낸다. 교재에 적힌 번호가 옛것일 수 있는 까닭이다. 아래에는 2026년 12월에 쓰는 번호를 적었다.

- [RFC 4949](https://www.rfc-editor.org/rfc/rfc4949.html): 보안 용어의 뜻을 모은 사전으로, 같은 말을 문서마다 다르게 쓸 때 찾아본다. (2~4, 19~22, 42장)
- [RFC 1918](https://www.rfc-editor.org/rfc/rfc1918.html)과 [RFC 5737](https://www.rfc-editor.org/rfc/rfc5737.html): 앞의 것은 안에서만 쓰는 사설 주소를, 뒤의 것은 책과 문서의 예에만 쓰는 주소를 정한다. (2, 44장)
- [RFC 826](https://www.rfc-editor.org/rfc/rfc826.html): IP 주소를 대고 MAC 주소를 묻는 ARP의 규격으로, 1982년에 나온 글이 아직 표준이다. (43장)
- [RFC 9293](https://www.rfc-editor.org/rfc/rfc9293.html)과 [RFC 768](https://www.rfc-editor.org/rfc/rfc768.html): TCP와 UDP의 규격이다. TCP의 것은 여러 문서에 흩어져 있던 내용을 2022년에 하나로 모았다. (46, 54, 55장)
- [RFC 6335](https://www.rfc-editor.org/rfc/rfc6335.html)와 [IANA의 포트 목록](https://www.iana.org/assignments/service-names-port-numbers/): 포트 번호를 세 구간으로 나눠 관리하는 규칙과, 그렇게 등록된 번호의 목록이다. (46장)
- [RFC 2131](https://www.rfc-editor.org/rfc/rfc2131.html): DHCP 서버가 주소를 빌려주는 차례를 정하고, 이대로는 안전하지 않다는 것도 스스로 밝혔다. (75장)
- [RFC 1034](https://www.rfc-editor.org/rfc/rfc1034.html): DNS의 이름이 어떤 나무를 이루고, 이름 하나를 어떻게 찾아가는지 설명한다. (75장)

### RFC: 공격을 막는 법과 기록

- [RFC 2827](https://www.rfc-editor.org/rfc/rfc2827.html): 출발지 주소를 속인 패킷이 인터넷으로 퍼지지 못하게 통신사의 입구에서 거르자고 권한다. (48, 57장)
- [RFC 2644](https://www.rfc-editor.org/rfc/rfc2644.html): 스머프 공격에 쓰이던 지정 브로드캐스트를 라우터가 기본으로 넘기지 않게 바꿨다. (44, 56장)
- [RFC 4987](https://www.rfc-editor.org/rfc/rfc4987.html): SYN 플러딩이 서버의 무엇을 바닥내는지 설명하고, 대책마다 얻는 것과 잃는 것을 견주었다. (56장)
- [RFC 5452](https://www.rfc-editor.org/rfc/rfc5452.html): 가짜 DNS 응답이 받아들여질 확률을 셈하고, 그것을 낮추는 방법을 정한다. (76장)
- [RFC 5424](https://www.rfc-editor.org/rfc/rfc5424.html): syslog 메시지의 칸과 심각도 번호를 정한다. (35장)
- [RFC 3414](https://www.rfc-editor.org/rfc/rfc3414.html): SNMP 3판이 보낸 사람을 확인하고 내용을 암호화하는 방법이다. (52장)
- [RFC 3227](https://www.rfc-editor.org/rfc/rfc3227.html): 사고가 났을 때 증거를 사라지기 쉬운 것부터 모으는 순서를 적었다. (79~81장)

### RFC: 암호와 인증

- [RFC 2104](https://www.rfc-editor.org/rfc/rfc2104.html): 해시 함수와 키로 메시지 인증 코드를 만드는 HMAC의 계산이다. (11장)
- [RFC 8017](https://www.rfc-editor.org/rfc/rfc8017.html)과 [RFC 8018](https://www.rfc-editor.org/rfc/rfc8018.html): PKCS #1과 PKCS #5라는 이름으로도 부른다. 앞의 것은 RSA에 붙이는 패딩을, 뒤의 것은 비밀번호로 키를 만드는 방법을 정한다. (9, 12, 14장)
- [RFC 5280](https://www.rfc-editor.org/rfc/rfc5280.html)과 [RFC 6960](https://www.rfc-editor.org/rfc/rfc6960.html): X.509 인증서와 폐지 목록의 칸을 정한 문서와, 인증서가 폐지됐는지 바로 묻는 OCSP의 규격이다. (13장)
- [RFC 4120](https://www.rfc-editor.org/rfc/rfc4120.html): 커버로스 5판의 티켓과 메시지를 정한다. (19장)
- [RFC 2865](https://www.rfc-editor.org/rfc/rfc2865.html), [RFC 8907](https://www.rfc-editor.org/rfc/rfc8907.html), [RFC 6733](https://www.rfc-editor.org/rfc/rfc6733.html): 접속하는 사람의 인증을 한곳에서 맡는 RADIUS, TACACS+, Diameter의 규격이다. (19장)
- [RFC 4226](https://www.rfc-editor.org/rfc/rfc4226.html)과 [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238.html): 일회용 비밀번호를 횟수로 계산하는 HOTP와 시각으로 계산하는 TOTP다. (18장)

### RFC: TLS, IPsec과 응용 서비스

- [RFC 9846](https://www.rfc-editor.org/rfc/rfc9846.html)과 [RFC 5246](https://www.rfc-editor.org/rfc/rfc5246.html): TLS 1.3과 1.2의 규격이다. 1.3의 것은 2026년 7월에 RFC 8446을 대신해 새로 나왔다. (9, 69장)
- [RFC 8996](https://www.rfc-editor.org/rfc/rfc8996.html): TLS 1.0과 1.1을 더는 쓰지 말라고 못 박은 문서다. (69장)
- [RFC 9110](https://www.rfc-editor.org/rfc/rfc9110.html)과 [RFC 6797](https://www.rfc-editor.org/rfc/rfc6797.html): HTTP의 메서드와 상태 코드의 뜻을 정한 문서와, 브라우저를 늘 HTTPS로 오게 하는 HSTS의 규격이다. (17, 69장)
- [RFC 4301](https://www.rfc-editor.org/rfc/rfc4301.html), [RFC 4302](https://www.rfc-editor.org/rfc/rfc4302.html), [RFC 4303](https://www.rfc-editor.org/rfc/rfc4303.html), [RFC 7296](https://www.rfc-editor.org/rfc/rfc7296.html): IPsec의 얼개와 AH, ESP, 그리고 키를 맞추는 IKEv2를 차례로 정한다. (62장)
- [RFC 4253](https://www.rfc-editor.org/rfc/rfc4253.html): SSH가 서버를 확인하고 통신을 암호화하는 층의 규격이다. (11, 13, 34, 54, 59, 62장)
- [RFC 959](https://www.rfc-editor.org/rfc/rfc959.html), [RFC 2577](https://www.rfc-editor.org/rfc/rfc2577.html), [RFC 4217](https://www.rfc-editor.org/rfc/rfc4217.html): FTP의 규격과, FTP 서버가 악용되지 않게 하라는 권고와, TLS로 감싸는 방법이다. (66장)
- [RFC 5321](https://www.rfc-editor.org/rfc/rfc5321.html): 메일을 나르는 SMTP의 대화와 응답 번호를 정한다. (67장)
- [RFC 9580](https://www.rfc-editor.org/rfc/rfc9580.html)과 [RFC 8551](https://www.rfc-editor.org/rfc/rfc8551.html): 메일을 암호화하고 서명하는 OpenPGP와 S/MIME의 규격이다. (67장)
- [RFC 7208](https://www.rfc-editor.org/rfc/rfc7208.html)과 [RFC 9989](https://www.rfc-editor.org/rfc/rfc9989.html): 메일이 정말 그 도메인에서 왔는지 확인하는 SPF와, 확인에 실패한 메일을 어떻게 할지 알리는 DMARC다. (68장)

### NIST: 암호와 인증

NIST는 미국의 표준기술연구소다. 번호 앞에 FIPS가 붙은 것은 미국 연방 기관이 지켜야 하는 표준이고, SP 800이 붙은 것은 안내서다.

- [FIPS 197](https://csrc.nist.gov/pubs/fips/197/final)과 [FIPS 46-3](https://csrc.nist.gov/pubs/fips/46-3/final): 블록 암호 AES의 표준과, 2005년에 거둬들인 DES의 표준이다. (3, 5, 6장)
- [FIPS 180-4](https://csrc.nist.gov/pubs/fips/180-4/upd1/final)와 [FIPS 202](https://csrc.nist.gov/pubs/fips/202/final): 앞의 것은 SHA-1과 SHA-2를, 뒤의 것은 SHA-3을 정한다. (10장)
- [FIPS 186-5](https://csrc.nist.gov/pubs/fips/186-5/final): 전자서명에 쓸 알고리즘을 정한 표준으로, 이 판부터 DSA로는 새 서명을 만들지 못한다. (12장)
- [FIPS 140-3](https://csrc.nist.gov/pubs/fips/140-3/final): 암호 모듈이 갖출 요구사항을 네 단계의 보안 수준으로 나눠 정한다. (4장)
- [SP 800-38A](https://csrc.nist.gov/pubs/sp/800/38/a/final), [SP 800-38C](https://csrc.nist.gov/pubs/sp/800/38/c/final), [SP 800-38D](https://csrc.nist.gov/pubs/sp/800/38/d/final): 블록 암호의 운영 모드를 정한다. 첫째 문서가 ECB, CBC, CFB, OFB, CTR을 다루고 나머지 둘이 CCM과 GCM을 다룬다. (7, 11장)
- [SP 800-57 1부](https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final): 키의 종류와 쓰는 기간, 알고리즘마다의 보안 강도를 표로 정리한 키 관리 안내서다. (4, 5, 14장)
- [SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html): 비밀번호의 길이와 인증의 세 등급을 정한 지침이다. (18장)
- [양자내성암호 표준화](https://csrc.nist.gov/projects/post-quantum-cryptography)와 [IR 8547](https://csrc.nist.gov/pubs/ir/8547/final): 새로 정한 표준 셋을 알리는 곳과, RSA와 타원곡선 암호를 언제까지 쓸 수 있는지 적은 전환 계획이다. (4, 16장)

### NIST: 시스템과 네트워크

- [IR 7316](https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir7316.pdf)과 [SP 800-162](https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-162.pdf): 접근통제 정책의 갈래를 견준 보고서와, 속성으로 권한을 정하는 ABAC의 안내서다. (17, 20, 21장)
- [SP 800-83 개정 1판](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-83r1.pdf): 악성코드의 갈래를 나누고, PC가 걸리지 않게 막는 일과 걸렸을 때 치우는 일을 적었다. (25~27장)
- [SP 800-145](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf): 클라우드를 다섯 특징과 세 서비스 모델, 네 배치 모델로 정의한 짧은 글이다. (38장)
- [SP 800-190](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf)과 [SP 800-125A](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-125Ar1.pdf): 컨테이너와 하이퍼바이저가 어떤 위협을 받고 어떻게 지키는지 적었다. (39장)
- [SP 800-82 개정 3판](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-82r3.pdf): 공장과 발전소의 설비를 움직이는 운영 기술(OT)의 보안 안내서다. (40장)
- [SP 800-207](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf)과 [SP 800-215](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-215.pdf): 제로 트러스트의 구조와, 업무가 클라우드로 흩어진 회사의 네트워크를 지키는 방법을 설명한다. (41, 65장)
- [SP 800-41 개정 1판](https://csrc.nist.gov/pubs/sp/800/41/r1/final): 방화벽의 종류와 놓을 자리, 규칙을 세우고 돌보는 법을 적었다. (45, 60, 64장)
- [SP 800-94](https://csrc.nist.gov/pubs/sp/800/94/final): 침입탐지와 침입방지 시스템의 갈래와 탐지 방법을 견주었다. (58장)
- [SP 800-77 개정 1판](https://csrc.nist.gov/pubs/sp/800/77/r1/final)과 [SP 800-113](https://csrc.nist.gov/pubs/sp/800/113/final): IPsec VPN의 안내서와 SSL VPN의 안내서다. (62장)
- [SP 800-153](https://csrc.nist.gov/pubs/sp/800/153/final)과 [SP 800-121 개정 2판](https://csrc.nist.gov/pubs/sp/800/121/r2/upd1/final): 무선랜과 블루투스를 안전하게 쓰는 안내서다. (50, 51장)
- [SP 800-81 개정 3판](https://csrc.nist.gov/pubs/sp/800/81/r3/final): DNS를 안전하게 운영하는 안내서로, 2026년 3월에 새로 나왔다. (76장)
- [SP 800-115](https://csrc.nist.gov/pubs/sp/800/115/final): 스캐닝과 모의해킹으로 내 시스템을 점검하는 절차를 적었다. (41, 54장)

### NIST: 관리와 사고 대응

- [SP 800-12 개정 1판](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-12r1.pdf): 정보보호의 개념과 정책부터 사람과 시설을 지키는 일까지 두루 소개한다. (83, 84장)
- [SP 800-53 개정 5판](https://csrc.nist.gov/pubs/sp/800/53/r5/upd1/final): 정보시스템에 걸 수 있는 통제를 갈래마다 모은 긴 목록이다. (22, 35, 63장)
- [SP 800-34 개정 1판](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-34r1.pdf): 업무 영향 분석에서 복구 훈련까지, 정보시스템의 비상 계획을 세우는 차례를 적었다. (88장)
- [SP 800-61 개정 2판](https://csrc.nist.gov/pubs/sp/800/61/r2/final)과 [개정 3판](https://csrc.nist.gov/pubs/sp/800/61/r3/final): 사고 대응을 네 단계로 나눈 옛 판과, 그것을 대신해 2025년에 나온 새 판이다. (80장)
- [SP 800-86](https://csrc.nist.gov/pubs/sp/800/86/final): 증거를 모으고, 살피고, 분석하고, 보고하는 포렌식의 네 단계를 풀었다. (81장)
- [SP 800-88 개정 2판](https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-88r2.pdf): 버릴 매체에서 자료를 지우는 방법을 세 가지로 나눴다. (84장)
- [SP 800-92](https://csrc.nist.gov/pubs/sp/800/92/final): 여러 서버의 로그를 모으고 보관하고 살피는 체계를 세우는 법이다. (63장)

### ISO, ITU와 그 밖의 표준

ISO와 IEC의 표준은 대부분 돈을 내고 산다. 아래에 적은 27001, 27002, 27005, 31010의 링크는 차례와 앞부분만 보여 주는 미리보기다.

- [ITU-T X.800](https://www.itu.int/rec/T-REC-X.800): 공격과 보안 서비스와 메커니즘을 나눈 OSI 보안 구조다. (2장)
- [ITU-T X.1054](https://www.itu.int/rec/T-REC-X.1054/en): 경영진이 정보보호를 이끄는 일, 곧 정보보호 거버넌스의 원칙과 과정을 적었다. (83장)
- [ISO/IEC 27001](https://cdn.standards.iteh.ai/samples/82875/726bcf58250e43d9a666b4d929c8fbdb/ISO-IEC-27001-2022.pdf), [ISO/IEC 27002](https://cdn.standards.iteh.ai/samples/75652/f9b90f856c0d4c3dbef74cf67374d1c5/ISO-IEC-27002-2022.pdf), [ISO/IEC 27005](https://cdn.standards.iteh.ai/samples/80585/7bca93ac16fd426a9bc717cadc9284d9/ISO-IEC-27005-2022.pdf): 관리체계가 갖출 요구사항, 고를 통제와 그 해설, 위험을 관리하는 방법이다. (85, 90장)
- [IEC 31010](https://cdn.standards.iteh.ai/samples/20731/fed109559624438c9350d9b18880016b/IEC-31010-2019.pdf): 델파이 기법과 시나리오 분석처럼 위험을 찾고 재는 기법을 모았다. (86장)
- 공통평가기준 CC:2022의 [1부](https://www.commoncriteriaportal.org/files/ccfiles/CC2022PART1R1.pdf), [2부](https://www.commoncriteriaportal.org/files/ccfiles/CC2022PART2R1.pdf), [5부](https://www.commoncriteriaportal.org/files/ccfiles/CC2022PART5R1.pdf)와 [상호인정협정](https://www.commoncriteriaportal.org/files/CCRA%20-%20July%202,%202014%20-%20Ratified%20September%208%202014.pdf): 제품을 평가하는 틀, 보안 기능 요구사항, 평가 보증 등급(EAL)의 묶음, 그리고 회원국끼리 인증서를 서로 인정하는 약속이다. (89장)
- [TCSEC](https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/dod85.pdf)과 [ITSEC](https://www.sogis.eu/documents/itsec/itsec-en.pdf): 공통평가기준이 나오기 전에 미국과 유럽이 쓰던 평가 기준이다. (21, 24, 89장)
- [WebAuthn](https://www.w3.org/TR/webauthn-3/)과 [SAML 2.0](https://www.oasis-open.org/standard/saml/): 비밀번호 대신 키로 로그인하는 웹 표준과, 로그인한 사실을 다른 사이트에 알리는 규격이다. (18, 19, 78장)
- [XML 서명](https://www.w3.org/TR/xmldsig-core1/)과 [XML 암호화](https://www.w3.org/TR/xmlenc-core1/): 문서의 전체나 일부에만 서명하고 암호화하는 방법을 정한다. (78장)
- [ISA/IEC 62443](https://www.isa.org/standards/isa-62443-series-of-standards): 산업 제어 시스템의 보안을 다루는 표준 묶음을 소개한다. (40장)

## 4. 한국인터넷진흥원과 우리나라 기관의 안내서

안내서는 모두 무료로 내려받을 수 있다. 고쳐서 다시 내는 것이 많으니, 여기 적은 해를 보고 새 판이 나왔는지 확인한다.

### 암호와 비밀번호

- [암호 알고리즘 및 키 길이 이용 안내서](https://www.kisa.or.kr/2060305/form?postSeq=5): 알고리즘과 키 길이마다 언제까지 써도 되는지, 키는 얼마 동안 쓰는지 표로 정리한 2018년 판이다. (4, 14장)
- [암호 키 관리 안내서](https://www.kisa.or.kr/2060305/form?postSeq=10): 키를 만들 때부터 없앨 때까지 거치는 상태를 나누고, 단계마다 할 일을 적은 2014년의 안내서다. (14장)
- [패스워드 선택 및 이용 안내서](https://www.kisa.or.kr/2060305/form?postSeq=14): 안전한 비밀번호를 고르는 법과, 이용자와 관리자가 저마다 지킬 것을 적은 2019년 판이다. (18장)
- 국산 암호 [SEED](https://seed.kisa.or.kr/kisa/algorithm/EgovSeedInfo.do), [ARIA](https://seed.kisa.or.kr/kisa/algorithm/EgovAriaInfo.do), [HIGHT](https://seed.kisa.or.kr/kisa/algorithm/EgovHightInfo.do), [LEA](https://seed.kisa.or.kr/kisa/algorithm/EgovLeaInfo.do), [LSH](https://seed.kisa.or.kr/kisa/algorithm/EgovLSHInfo.do), [HAS-160](https://seed.kisa.or.kr/kisa/algorithm/EgovHASInfo.do), [KCDSA](https://seed.kisa.or.kr/kisa/algorithm/EgovKcdsaInfo.do): 어디에 쓰려고 만들었고 어떤 특징이 있는지 소개한다. (6, 10, 12, 16장)
- [암호모듈검증 개요](https://seed.kisa.or.kr/kisa/kcmvp/EgovSummary.do)와 [국가사이버안보센터의 암호모듈 검증](https://www.ncsc.go.kr/ko/main/cryptoModule.html): 국가와 공공기관에 들일 암호 모듈을 검증하는 제도와, 검증하는 알고리즘을 안내한다. (4, 6, 16장)
- [양자내성암호](https://seed.kisa.or.kr/kisa/ngc/pqc.do): 우리나라의 공모전에서 뽑힌 알고리즘 넷과, 표준으로 만드는 일이 어디까지 왔는지 알린다. (16장)

### 관리체계와 기반시설

- [정보보호 및 개인정보보호 관리체계 인증기준 안내서](https://www.kisa.or.kr/2060301/form?postSeq=54): ISMS-P의 인증기준을 하나씩 풀고 결함의 보기를 붙인 2023년 11월 판이다. (83~87, 90장)
- [ISMS-P 인증 절차](https://isms-p.or.kr/cert/aply/selectCertPrcdDetail.do): 신청, 계약, 심사, 인증의 네 단계에서 무엇을 내고 받는지 안내한다. (90장)
- [정보보호관리체계 위험관리 가이드](https://www.kisa.or.kr/204/form?postSeq=010304&lang_type=KO): 자산의 값을 매기고 위험을 재고 대책을 고르는 과정을 예와 함께 적었다. 2004년의 글이지만 시험이 묻는 위험 분석 접근법 넷이 여기에 있다. (1, 83, 85, 86장)
- [정보보호 최고책임자 길라잡이](https://www.kisa.or.kr/2060304/form?page=1&postSeq=0207): 최고책임자가 할 일과, 정책과 지침을 어떻게 나눠 쓰는지 적었다. (83장)
- [주요정보통신기반시설 기술적 취약점 분석·평가 방법 상세가이드](https://www.kisa.or.kr/2060204/form?postSeq=22): U-01 같은 점검 항목마다 확인하는 방법과 판단 기준을 적은 2026년 판이다. 교육 자료로 쓰는 것은 권하지 않는다고 머리말에 적혀 있으니, 공부는 본문으로 하고 항목을 확인할 때만 편다. (32, 87, 90장)
- [정보시스템 재해복구 지침](https://www.nia.or.kr/files/ko/nia2009/download/%EC%A0%95%EB%B3%B4%EC%8B%9C%EC%8A%A4%ED%85%9C%20%EC%9E%AC%ED%95%B4%EB%B3%B5%EA%B5%AC%EC%A7%80%EC%B9%A8.PDF): 재해 복구의 용어와 복구 센터의 갈래, 훈련의 갈래를 정리한 2005년의 정부 지침이다. (88장)
- [제로트러스트 가이드라인 2.0](https://www.kisa.or.kr/2060204/form?postSeq=18)과 [SW 공급망 보안 가이드라인](https://www.kisa.or.kr/2060204/form?postSeq=15): 2024년에 나온 두 안내서다. 앞의 것은 제로 트러스트가 어디까지 왔는지 네 단계로 매기고, 뒤의 것은 개발사와 공급사와 운영사가 할 일을 나눠 적었다. (41장)
- [IoT 공통보안 가이드](https://www.kisa.or.kr/2060205/form?postSeq=2)와 [IoT 공통보안원칙](https://www.kisa.or.kr/2060205/form?postSeq=1): 사물인터넷 기기를 만들 때부터 버릴 때까지 지킬 것을 2016년에 정리했다. (40장)
- [정보보호제품 평가·인증제도](https://itscc.kr/svc/svc/openPageB.do): 공통평가기준으로 인증받은 제품과 인증서의 상태를 찾아보는 곳이다. (89장)
- [2026 국가정보보호백서](https://www.nis.go.kr/AF/1_7_7_1.do): 해마다 나오는 백서로, 나라의 정보보호 체계와 활동을 정리한다. (63장)

### 침해사고와 신고

- [정보통신분야 침해사고 대응 안내서](https://www.boho.or.kr/kr/bbs/view.do?menuNo=205021&bbsId=B0000127&nttId=72205): 침해사고를 안 뒤에 신고하고 점검하고 조치하는 일을 정리했다. 첨부 파일의 이름에 적힌 날짜는 2026년 10월 1일이다. (95장)
- 보호나라의 [신고 안내](https://www.boho.or.kr/kr/subPage.do?menuNo=205033)와 [경보단계](https://www.boho.or.kr/kr/bbs/list.do?menuNo=205024&bbsId=B0000342): 침해사고를 신고하는 곳과, 지금 사이버위기 경보가 어느 단계인지 보는 곳이다. (80장)
- [DDoS 공격 대응 가이드](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000127&menuNo=205021&nttId=36186)와 [사이버대피소](https://www.kisa.or.kr/1020202): 공격의 유형마다 막는 방법을 적은 2021년의 안내서와, 중소기업이 공격받을 때 쓰는 무료 서비스다. (57장)
- [랜섬웨어 대응 가이드](https://www.boho.or.kr/kr/bbs/view.do?menuNo=205021&bbsId=B0000127&nttId=71162): 미리 막는 일과 걸렸을 때의 절차, 자주 묻는 것을 묶은 2023년 개정본이다. (25장)
- [DNS 싱크홀](https://www.boho.or.kr/kr/subPage.do?menuNo=205016): 악성코드가 찾는 도메인을 진흥원의 서버로 돌려 접속을 막는 서비스다. (76장)

### 개인정보

개인정보보호위원회의 안내서다. 법이 바뀔 때마다 새로 내므로 공부할 때는 가장 새 판을 본다.

- [개인정보 처리 통합 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=G010030000&nttId=11352): 개인정보를 모으고 쓰고 넘기고 파기할 때 지킬 것을 풀어 쓴 2025년 7월 판이다. (91, 92장)
- [개인정보의 안전성 확보조치 기준 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=12611): 고시의 조문마다 무엇을 어떻게 하라는 뜻인지 풀었다. 2026년 7월에 바뀐 내용까지 담은 11월 판이다. (93장)
- [개인정보 유출등 대응 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=12465): 유출을 언제 누구에게 어떻게 알리고 신고하는지 적은 2026년 9월 판이다. (94, 95장)
- [개인정보 영향평가 수행안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=11680): 영향평가를 하는 차례와 평가할 것을 적은 2025년 10월 판이다. (93장)
- [가명정보 처리 가이드라인](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=11931): 가명처리를 어떤 단계로 하는지 적고 단계마다 쓸 서식을 붙인 2026년 3월 판이다. (92장)
- [고정형 영상정보처리기기 설치·운영 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=10901)와 [생체정보 보호 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=10900): 카메라를 달 때와 지문이나 얼굴로 사람을 알아볼 때 지킬 것을 적었다. 둘 다 2024년 12월 판이다. (92장)
- [2025년 개인정보 유출 신고와 처분 분석](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12078): 한 해 동안 들어온 유출 신고 447건을 원인으로 나눠 보았다. (94장)

## 5. 법과 고시

링크는 국가법령정보센터로 간다. 본문은 2026년 12월에 시행 중인 조문으로 썼다. 법은 자주 바뀌므로 시험이 가까워지면 그사이 달라진 것이 없는지 조문을 다시 연다.

### 개인정보 보호법

- [제15조](https://www.law.go.kr/법령/개인정보보호법/제15조), [제17조](https://www.law.go.kr/법령/개인정보보호법/제17조), [제18조](https://www.law.go.kr/법령/개인정보보호법/제18조), [제22조](https://www.law.go.kr/법령/개인정보보호법/제22조), [제26조](https://www.law.go.kr/법령/개인정보보호법/제26조): 모으고 쓸 수 있는 근거, 제3자에게 줄 때, 처음의 목적을 벗어나 쓸 때, 동의를 받는 방법, 남에게 일을 맡길 때 지킬 것을 차례로 정한다. (91장)
- [제23조](https://www.law.go.kr/법령/개인정보보호법/제23조), [제24조](https://www.law.go.kr/법령/개인정보보호법/제24조), [제24조의2](https://www.law.go.kr/법령/개인정보보호법/제24조의2), [제25조](https://www.law.go.kr/법령/개인정보보호법/제25조), [제28조의2](https://www.law.go.kr/법령/개인정보보호법/제28조의2): 민감정보, 고유식별정보, 주민등록번호, 고정형 카메라, 가명정보처럼 더 조심할 것을 다룬다. (92장)
- [제29조](https://www.law.go.kr/법령/개인정보보호법/제29조), [제30조](https://www.law.go.kr/법령/개인정보보호법/제30조), [제31조](https://www.law.go.kr/법령/개인정보보호법/제31조), [제33조](https://www.law.go.kr/법령/개인정보보호법/제33조): 안전조치, 처리방침, 보호책임자, 영향평가를 정한다. (83, 93, 94장)
- [제34조](https://www.law.go.kr/법령/개인정보보호법/제34조), [제39조](https://www.law.go.kr/법령/개인정보보호법/제39조), [제64조의2](https://www.law.go.kr/법령/개인정보보호법/제64조의2)와 시행령 [제39조](https://www.law.go.kr/법령/개인정보보호법시행령/제39조), [제40조](https://www.law.go.kr/법령/개인정보보호법시행령/제40조): 유출의 통지와 신고, 손해배상, 과징금을 정한다. 72시간이라는 기한은 시행령에 있다. (94장)

### 정보통신망법과 그 밖의 법

- 정보통신망법 [제45조의3](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제45조의3), [제46조](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제46조), [제47조](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제47조): 정보보호 최고책임자, 데이터센터의 의무, ISMS 인증을 정한다. (83, 90, 95장)
- 정보통신망법 [제48조](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제48조), [제49조](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제49조), [제49조의2](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제49조의2), [제50조](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제50조): 하지 말라는 것을 모은 조문이다. 침입, 남의 정보를 다치게 하는 일, 속여서 정보를 모으는 일, 동의 없는 광고를 차례로 다룬다. (25, 95장)
- 정보통신망법 [제48조의3](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제48조의3), [제48조의4](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률/제48조의4)와 시행령 [제58조의8](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률시행령/제58조의8), [제58조의9](https://www.law.go.kr/법령/정보통신망이용촉진및정보보호등에관한법률시행령/제58조의9): 침해사고를 24시간 안에 신고하는 의무와 원인 분석, 신고에 적을 것, 이용자에게도 알려야 하는 경우를 정한다. (95장)
- 정보통신기반 보호법 [제7조](https://www.law.go.kr/법령/정보통신기반보호법/제7조), [제8조](https://www.law.go.kr/법령/정보통신기반보호법/제8조), [제9조](https://www.law.go.kr/법령/정보통신기반보호법/제9조): 주요정보통신기반시설을 기술로 돕는 일, 지정하는 기준, 취약점을 분석하고 평가하는 일을 차례로 정한다. (90장)
- 전자서명법 [제2조](https://www.law.go.kr/법령/전자서명법/제2조), [제3조](https://www.law.go.kr/법령/전자서명법/제3조): 전자서명이 무엇이고 어떤 효력이 있는지 정한다. (96장)
- 클라우드컴퓨팅법 [제23조의2](https://www.law.go.kr/법령/클라우드컴퓨팅발전및이용자보호에관한법률/제23조의2), [제25조](https://www.law.go.kr/법령/클라우드컴퓨팅발전및이용자보호에관한법률/제25조): 클라우드 서비스 보안인증의 근거와, 사업자가 이용자에게 사고를 알려야 하는 때를 정한다. (90, 96장)
- 정보보호산업법 [제2조](https://www.law.go.kr/법령/정보보호산업의진흥에관한법률/제2조), [제13조](https://www.law.go.kr/법령/정보보호산업의진흥에관한법률/제13조): 정보보호의 뜻과, 정보보호에 쓰는 돈과 사람을 스스로 밝히는 공시를 정한다. (1, 90, 96장)
- 저작권법 [제104조의2](https://www.law.go.kr/법령/저작권법/제104조의2)와 형법 [제347조의2](https://www.law.go.kr/법령/형법/제347조의2): 보호조치를 풀면 안 되는 원칙과 그 예외, 그리고 컴퓨터등 사용사기를 다룬다. (96장)
- [전자금융거래법](https://www.law.go.kr/법령/전자금융거래법)과 [전자상거래법](https://www.law.go.kr/법령/전자상거래등에서의소비자보호에관한법률): 결제 대행과 에스크로를 법에서 무엇이라고 부르고 어떻게 다루는지 볼 수 있다. (78, 91장)

### 고시와 지침

법이 맡긴 세부를 행정기관이 정해 알리는 글이다. 점검 항목이나 기한처럼 외울 숫자는 여기에 많다.

- [개인정보의 안전성 확보조치 기준](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준): 접근 권한, 암호화, 접속기록, 파기처럼 개인정보를 지키는 조치를 조문으로 정한다. (18, 63, 84, 85, 87, 93장)
- [표준 개인정보 보호지침](https://www.law.go.kr/행정규칙/표준개인정보보호지침): "지체 없이"가 며칠인지처럼, 보호법의 말을 실무에서 어떻게 읽는지 적었다. (91, 92장)
- [정보보호조치에 관한 지침](https://www.law.go.kr/행정규칙/정보보호조치에관한지침): 정보통신서비스 제공자가 할 일을 관리적, 기술적, 물리적 조치로 나눠 적었다. (95장)
- [정보보호 및 개인정보보호 관리체계 인증 등에 관한 고시](https://www.law.go.kr/행정규칙/정보보호및개인정보보호관리체계인증등에관한고시): ISMS와 ISMS-P를 심사하는 기준과 절차를 함께 정한다. (90장)
- [주요정보통신기반시설 취약점 분석·평가 기준](https://www.law.go.kr/행정규칙/주요정보통신기반시설취약점분석·평가기준): 점검 항목의 번호와 이름, 상과 중과 하의 등급을 정한다. (36, 38, 64, 72, 85, 90장)
- [클라우드컴퓨팅서비스 보안인증에 관한 고시](https://www.law.go.kr/행정규칙/클라우드컴퓨팅서비스보안인증에관한고시)와 [정보보호시스템 평가·인증 등에 관한 고시](https://www.law.go.kr/행정규칙/정보보호시스템평가·인증등에관한고시): 클라우드 보안인증의 세 등급과, 보안 제품을 평가하고 인증하는 절차를 정한다. (89, 90장)
- [전자금융감독규정](https://www.law.go.kr/행정규칙/전자금융감독규정): 금융회사의 망분리와, 재해가 났을 때 핵심 업무를 되살릴 시간을 정한다. (63, 64, 88장)
- [행정기관 및 공공기관 정보시스템 구축·운영 지침](https://www.law.go.kr/행정규칙/행정기관및공공기관정보시스템구축ㆍ운영지침)과 [정보시스템 안정성 고시](https://www.law.go.kr/행정규칙/행정기관및공공기관정보시스템안정성고시): 공공기관이 시스템을 만들 때 설계에서 정할 20항목과, 등급마다의 복구 목표가 있다. (73, 88장)

## 6. 제품의 공식 문서

설정의 기본값은 판마다 다르다. 실제로 고칠 때는 본문의 값보다 내가 쓰는 판의 문서를 따른다.

### 리눅스와 유닉스

괄호 안의 숫자는 매뉴얼의 묶음 번호다. 서버에 매뉴얼이 깔려 있으면 `man 5 shadow`처럼 쳐서 바로 볼 수 있다.

- [inode(7)](https://man7.org/linux/man-pages/man7/inode.7.html)과 [find(1)](https://man7.org/linux/man-pages/man1/find.1.html): 아이노드에 담긴 값의 뜻과, 권한이나 시각으로 파일을 찾는 명령이다. (31, 32장)
- [shadow(5)](https://man7.org/linux/man-pages/man5/shadow.5.html)와 [sudoers(5)](https://man7.org/linux/man-pages/man5/sudoers.5.html): 비밀번호 파일의 아홉 칸과, 누구에게 어떤 명령을 맡길지 적는 설정이다. (33장)
- [pam.conf(5)](https://man7.org/linux/man-pages/man5/pam.conf.5.html)와 [pam_faillock(8)](https://man7.org/linux/man-pages/man8/pam_faillock.8.html): 인증을 맡는 PAM의 설정을 읽는 법과, 여러 번 틀린 계정을 잠그는 모듈이다. (33장)
- [crontab(5)](https://man7.org/linux/man-pages/man5/crontab.5.html)와 [exports(5)](https://man7.org/linux/man-pages/man5/exports.5.html): 예약 작업의 시각을 적는 법과, NFS로 내줄 폴더를 적는 법이다. (34장)
- [hosts_access(5)](https://manpages.debian.org/bullseye/libwrap0/hosts_access.5.en.html)와 [xinetd.conf(5)](https://manpages.debian.org/bullseye/xinetd/xinetd.conf.5.en.html): 옛 서버에서 접속을 거르던 TCP Wrapper와 xinetd의 설정 문법이다. (34장)
- [sshd_config(5)](https://man.openbsd.org/sshd_config.5): SSH 서버의 설정을 하나하나 풀었다. root의 원격 접속을 막는 값도 여기에 있다. (11, 52장)
- [rsyslog.conf(5)](https://man7.org/linux/man-pages/man5/rsyslog.conf.5.html)와 [logrotate(8)](https://man7.org/linux/man-pages/man8/logrotate.8.html): 어떤 로그를 어디로 보낼지 적는 법과, 오래된 로그를 잘라 보관하는 도구다. (35장)
- [iptables-extensions(8)](https://man7.org/linux/man-pages/man8/iptables-extensions.8.html)와 [데비안 핸드북의 방화벽 설명](https://www.debian.org/doc/manuals/debian-handbook/sect.firewall-packet-filtering.en.html): `limit` 같은 확장 조건의 목록과, 패킷 필터가 무엇이고 규칙을 어떻게 짜는지 풀어 쓴 글이다. (56, 61장)
- [커널의 네트워크 설정](https://docs.kernel.org/networking/ip-sysctl.html): `tcp_syncookies`처럼 `sysctl`로 고치는 값의 뜻과 기본값이다. (34, 46, 53, 56장)

### 윈도우

- [계정 정책](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-policies)과 [감사 정책 권고](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/audit-policy-recommendations): 비밀번호와 잠금의 설정이 도메인에 어떻게 걸리는지와, 무엇의 성공과 실패를 남길지 권하는 표다. (30장)
- [감시할 이벤트 목록](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor): 이벤트 번호마다 무슨 일이고 얼마나 심각한지, 옛 번호는 무엇이었는지 표로 정리했다. (35장)
- [LAN Manager 인증 수준](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-security-lan-manager-authentication-level): 어느 판의 NTLM까지 쓰고 받을지 고르는 값을 설명한다. (28장)
- [보안 식별자](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers)와 [사용자 계정 컨트롤](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works): SID의 모양과 미리 정해진 번호, 그리고 관리자가 로그인하면 토큰이 둘 생기는 까닭이다. (28장)
- [Windows LAPS](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview): 관리자 비밀번호를 컴퓨터마다 다르게 정하고 저절로 바꿔 주는 기능이다. (28장)
- [관리 공유 없애기](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/remove-administrative-shares)와 [SMB 서명](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-signing-overview): `C$` 같은 공유가 되살아나지 않게 하는 레지스트리 값과, 파일 공유의 메시지가 도중에 바뀌지 않게 지키는 기능이다. (29장)
- [ACE의 순서](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl)와 [icacls](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/icacls): 거부와 허용을 어떤 순서로 읽는지, 그리고 그 권한을 보고 고치는 명령이다. (29장)
- [TPM의 기본](https://learn.microsoft.com/en-us/windows/security/hardware-security/tpm/tpm-fundamentals)과 [부팅 과정 지키기](https://learn.microsoft.com/en-us/windows/security/operating-system-security/system-security/secure-the-windows-10-boot-process): 보안 칩이 하는 일과, 보안 부팅과 측정 부팅이 이어지는 차례다. (24장)
- [Sysinternals](https://learn.microsoft.com/en-us/sysinternals/): 프로세스와 시작 프로그램, 열려 있는 파일을 들여다보는 도구를 모아 두었다. (26장)

### 시스코 장비

- [IOS 장비를 단단하게 하기](https://www.cisco.com/c/en/us/support/docs/ip/access-lists/13608-21.html): 안 쓰는 서비스를 끄고, 관리 접속을 좁히고, 기록을 남기는 설정을 한데 모았다. (56장)
- [장비의 비밀번호 지키기](https://www.cisco.com/site/us/en/about/trust-center/protecting-secrets-on-cisco-network-devices.html): 비밀번호를 저장하는 타입마다 얼마나 안전한지 견주고 무엇으로 바꿀지 권한다. (48장)
- [관리 거리](https://www.cisco.com/c/en/us/support/docs/ip/border-gateway-protocol-bgp/15986-admin-distance.html)와 [OSPF 자주 묻는 질문](https://www.cisco.com/c/en/us/support/docs/ip/open-shortest-path-first-ospf/9237-9.html): 라우팅 규약마다의 믿음 순위와, OSPF가 비용을 셈하는 법이다. (47장)
- [VLAN 트렁크](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-15/configuration_guide/vlan/b_1715_vlan_9300_cg/configuring_vlan_trunks.html)와 [스패닝 트리](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-15/configuration_guide/lyr2/b_1715_lyr2_9300_cg/configuring_spanning_tree_protocol.html): 스위치 한 기종의 설정 안내서로, 원리부터 명령까지 차례로 나온다. (49장)
- [동적 ARP 검사](https://www.cisco.com/c/en/us/td/docs/switches/lan/c9000/sec-crypto/fhs-sisf/fhs-and-sisf-configuration-guide/dynamic-arp-inspection.html)와 [SPAN](https://www.cisco.com/c/en/us/td/docs/switches/lan/catalyst9300/software/release/17-15/configuration_guide/nmgmt/b_1715_nmgmt_9300_cg/configuring_span_and_rspan.html): 거짓 ARP 대답을 스위치에서 버리는 설정과, 포트를 지나는 통신을 베껴 탐지 장비로 보내는 설정이다. (55, 58장)
- [TCP Intercept](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/sec_data_dos_atprvn/configuration/xe-17/sec-data-dos-atprvn-xe-17/sec-cfg-tcp-intercpt.html)와 [SNMP 설정](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/snmp/configuration/15-mt/snmp-15-mt-book/nm-snmp-cfg-snmp-support.html): 라우터가 SYN을 대신 받아 서버를 지키는 기능과, SNMP를 켜고 끄는 명령이다. (52, 56장)
- [ASA의 syslog 메시지](https://www.cisco.com/c/en/us/td/docs/security/asa/syslog/asa-syslog/syslog-messages-302003-to-342008.html): 방화벽이 남기는 기록의 번호마다 칸의 뜻을 풀었다. (79장)

### 스노트

- 스노트 2.9 설명서의 [규칙의 기본](http://manual-snort-org.s3-website-us-east-1.amazonaws.com/node28.html), [규칙 헤더](http://manual-snort-org.s3-website-us-east-1.amazonaws.com/node29.html), [일반 옵션](http://manual-snort-org.s3-website-us-east-1.amazonaws.com/node31.html), [내용을 보는 옵션](http://manual-snort-org.s3-website-us-east-1.amazonaws.com/node32.html), [헤더를 보는 옵션](http://manual-snort-org.s3-website-us-east-1.amazonaws.com/node33.html), [임계값](http://manual-snort-org.s3-website-us-east-1.amazonaws.com/node35.html): 규칙 한 줄의 앞부분과 옵션을 하나씩 풀었다. 시험에 나오는 규칙은 이 문법으로 읽고 쓴다. (59장)
- 같은 설명서의 [세 가지 모드](http://manual-snort-org.s3-website-us-east-1.amazonaws.com/node3.html): 패킷을 보기만 할 때, 파일로 남길 때, 침입을 탐지할 때 스노트를 어떻게 띄우는지 나눠 적었다. (59장)
- [스노트 2의 지원 종료 공지](https://blog.snort.org/2026/10/end-of-life-announcement-for-open.html): 2026년 10월 21일에 지원이 끝난 것과 그 뒤의 일을 알렸다. (59장)

### 아파치와 그 밖의 웹 서버

- 아파치 2.4의 [core](https://httpd.apache.org/docs/2.4/mod/core.html)와 [.htaccess 안내](https://httpd.apache.org/docs/2.4/howto/htaccess.html): `Options`, `AllowOverride`, `ServerTokens`, `TraceEnable`처럼 점검할 때 보는 지시어의 뜻과 기본값이 있다. (70장)
- 아파치의 [mod_log_config](https://httpd.apache.org/docs/2.4/mod/mod_log_config.html)와 [mod_remoteip](https://httpd.apache.org/docs/2.4/mod/mod_remoteip.html): 접속 로그의 칸을 정하는 기호와, 프록시 뒤에서 손님의 진짜 주소를 남기는 법이다. (70장)
- 아파치의 [mod_ssl](https://httpd.apache.org/docs/2.4/mod/mod_ssl.html)과 [mod_reqtimeout](https://httpd.apache.org/docs/2.4/mod/mod_reqtimeout.html): TLS의 판과 암호 조합을 고르는 설정과, 일부러 느리게 보내는 요청을 끊는 설정이다. (57, 69장)
- [nginx의 core 모듈](https://nginx.org/en/docs/http/ngx_http_core_module.html)과 [limit_req 모듈](https://nginx.org/en/docs/http/ngx_http_limit_req_module.html): 서버의 판을 숨기는 `server_tokens`와, 한 주소에서 오는 요청의 수를 묶는 법이 있다. (70, 74장)
- [톰캣의 보안 고려 사항](https://tomcat.apache.org/tomcat-11.0-doc/security-howto.html)과 [PHP의 설정 지시어](https://www.php.net/manual/en/ini.core.php): 운영 서버에 올리기 전에 확인할 설정과 기본값이다. (70장)
- IIS의 [요청 필터링](https://learn.microsoft.com/en-us/iis/configuration/system.webserver/security/requestfiltering/)과 [로그 파일 설정](https://learn.microsoft.com/en-us/iis/configuration/system.applicationhost/sites/sitedefaults/logfile/): 받지 않을 요청을 정하는 법과, 로그를 어디에 어떤 모양으로 남기는지 적었다. (35, 70장)

### BIND와 그 밖의 서버

- [BIND 9 설정 참조](https://bind9.readthedocs.io/en/stable/reference.html): `named.conf`에 쓰는 말을 모두 풀었다. 재귀 질의와 존 전송을 누구에게 허락할지 정하는 법도 여기에 있다. (75, 76장)
- [vsftpd.conf](https://security.appspot.com/vsftpd/vsftpd_conf.html)와 [sendmail의 설정 안내](https://raw.githubusercontent.com/freebsd/freebsd-src/main/contrib/sendmail/cf/README): FTP 서버에서 익명 접속과 chroot를 정하는 설정과, 메일 서버가 남의 메일을 나르지 않게 막는 설정이다. (66, 68장)
- [NTP의 접근 제한](https://www.ntp.org/documentation/4.2.8-series/access/): 시각 서버가 증폭 공격에 쓰이지 않게 `restrict`로 물음을 거르는 법이다. (57장)
- [smb.conf(5)](https://manpages.debian.org/trixie/samba-common-bin/smb.conf.5.en.html)와 [snmpd.conf(5)](http://www.net-snmp.org/docs/man/snmpd.conf.html): 리눅스에서 윈도우 파일 공유를 열 때와 SNMP 에이전트를 띄울 때 쓰는 설정이다. (34, 52장)

### 데이터베이스

- MariaDB의 [처음 설치한 뒤의 정리](https://mariadb.com/docs/server/clients-and-utilities/deployment-tools/mariadb-secure-installation)와 [감사 로그의 칸](https://mariadb.com/docs/server/reference/plugins/mariadb-audit-plugin/mariadb-audit-plugin-log-format): 이름 없는 계정과 시험용 데이터베이스를 지우는 도구와, 감사 로그 한 줄에 무엇이 적히는지 알려 준다. (77장)
- SQL Server의 [인증 모드](https://learn.microsoft.com/en-us/sql/relational-databases/security/choose-an-authentication-mode)와 [xp_cmdshell](https://learn.microsoft.com/en-us/sql/database-engine/configure-windows/xp-cmdshell-server-configuration-option): 윈도우 인증을 권하는 까닭과, 데이터베이스에서 운영체제의 명령을 돌리는 기능을 꺼 두는 까닭이다. (71, 77장)
- Oracle의 [REVOKE](https://docs.oracle.com/en/database/oracle/oracle-database/19/sqlrf/REVOKE.html)와 [AUDIT_TRAIL](https://docs.oracle.com/en/database/oracle/oracle-database/19/refrn/AUDIT_TRAIL.html): 준 권한을 거둘 때 어디까지 함께 사라지는지와, 감사 기록을 어디에 남길지 정하는 값이다. (77장)

### 클라우드, 컨테이너, 휴대폰

- AWS의 [공동 책임 모델](https://aws.amazon.com/compliance/shared-responsibility-model/): AWS가 맡는 일과 쓰는 쪽이 맡는 일을 나눠 보여 준다. (38장)
- AWS의 [S3 공개 차단](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)과 [권한을 판정하는 차례](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html): 저장소가 모두에게 열리지 않게 막는 설정과, 허용과 거부가 부딪칠 때의 순서다. (38장)
- AWS의 [보안 그룹](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html), [네트워크 ACL](https://docs.aws.amazon.com/vpc/latest/userguide/custom-network-acl.html), [흐름 로그의 칸](https://docs.aws.amazon.com/vpc/latest/userguide/flow-log-records.html): 클라우드 안의 두 겹 방화벽과, 거기서 받아들이고 버린 통신의 기록을 읽는 법이다. (38, 65장)
- 도커의 [엔진 보안](https://docs.docker.com/engine/security/)과 [빌드할 때 쓰는 비밀값](https://docs.docker.com/build/building/secrets/): 컨테이너를 무엇으로 떼어 놓는지와, 비밀번호가 이미지에 남지 않게 넘기는 법이다. (39장)
- 안드로이드의 [앱 샌드박스](https://source.android.com/docs/security/app-sandbox)와 [네트워크 보안 설정](https://developer.android.com/privacy-and-security/security-config), 애플의 [실행 중인 앱의 보안](https://support.apple.com/guide/security/security-of-runtime-process-sec15bfe098e/web): 휴대폰의 앱을 서로 떼어 놓는 방법과, 앱이 어떤 인증서를 믿을지 정하는 법이다. (23, 51장)

### 점검하고 들여다보는 도구

내가 맡은 서버와 망에서만 쓴다.

- [tcpdump](https://www.tcpdump.org/manpages/tcpdump.1.html)와 [pcap-filter](https://www.tcpdump.org/manpages/pcap-filter.7.html): 패킷을 뜨는 명령의 옵션과, 어떤 패킷만 잡을지 적는 필터의 문법이다. (53장)
- Wireshark의 [화면 필터](https://www.wireshark.org/docs/wsug_html_chunked/ChWorkBuildDisplayFilterSection.html)와 [TCP 분석](https://www.wireshark.org/docs/wsug_html_chunked/ChAdvTCPAnalysis.html): 잡아 둔 패킷에서 보고 싶은 것만 남기는 법과, 재전송 같은 이상을 알려 주는 표시의 뜻이다. (53장)
- [Nmap의 스캔 방법](https://nmap.org/book/man-port-scanning-techniques.html): 스캔마다 어떤 답이 오면 열렸다고 보는지 적은 공식 설명서다. (54장)
- [YARA 규칙 쓰기](https://yara.readthedocs.io/en/stable/writingrules.html)와 [aide.conf(5)](https://manpages.debian.org/unstable/aide/aide.conf.5.en.html): 파일에서 악성코드의 무늬를 찾는 규칙의 문법과, 파일의 무엇이 바뀌면 알릴지 정하는 설정이다. (26, 36장)
- [Lynis](https://github.com/CISOfy/lynis), [Trivy](https://github.com/aquasecurity/trivy), [ScoutSuite](https://github.com/nccgroup/ScoutSuite): 차례로 유닉스 서버의 설정, 컨테이너 이미지의 취약점, 클라우드 계정의 설정을 점검하는 공개 도구다. (36, 38, 39장)

## 7. 웹 보안(OWASP)

OWASP는 웹과 앱의 보안 자료를 만들어 무료로 나눠 주는 단체다. Top 10은 무엇이 위험한지 순위로 추린 목록이고, 그 아래의 Cheat Sheet는 주제마다 어떻게 막는지를 한 쪽에 정리한 글이다.

- [OWASP Top 10:2025](https://top10.owasp.org/2025): 웹 애플리케이션의 위험 열 가지다. 판마다 번호와 이름이 다르므로 몇 년 판인지를 함께 본다. (73장)
- [API Security Top 10 2023](https://api-security.owasp.org/editions/2023/en/0x11-t10/): API에서 자주 생기는 위험 열 가지를 따로 모았다. (74장)
- [GenAI LLM Top 10 2026](https://genai.owasp.org/resource/owasp-genai-llm-top-10-2026/)과 [Smart Contract Top 10 2026](https://scs.owasp.org/sctop10/): 생성형 인공지능을 쓰는 서비스와 스마트 컨트랙트의 위험을 열 가지씩 꼽았다. (15, 40장)
- [SQL Injection Prevention](https://cheatsheetseries.owasp.org/cheatsheets/SQL_Injection_Prevention_Cheat_Sheet.html)과 [XML External Entity Prevention](https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html): 문장과 값을 나눠 보내는 코드와, XML이 바깥 파일을 불러오지 못하게 하는 설정을 언어마다 보인다. (71장)
- [Cross-Site Request Forgery Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Cross-Site_Request_Forgery_Prevention_Cheat_Sheet.html)과 [Server Side Request Forgery Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html): 이름이 비슷한 두 공격을 저마다 어떻게 막는지 적었다. (72장)
- [File Upload](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html)와 [Session Management](https://cheatsheetseries.owasp.org/cheatsheets/Session_Management_Cheat_Sheet.html): 올라온 파일에서 확인할 것과, 세션 쿠키를 만들고 끝내는 법이다. (72장)
- [Password Storage](https://cheatsheetseries.owasp.org/cheatsheets/Password_Storage_Cheat_Sheet.html)와 [Credential Stuffing Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Credential_Stuffing_Prevention_Cheat_Sheet.html): 비밀번호에 쓸 해시와 설정값, 그리고 다른 곳에서 샌 비밀번호로 들어오는 공격을 막는 법이다. (14, 22장)
- [Deserialization](https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html): 믿을 수 없는 자료를 객체로 되살릴 때 생기는 문제와 막는 법을 언어마다 적었다. (82장)
- [ModSecurity의 지시어](https://modsecurity.org/docs/3-reference-manual/3-2-configuration-directives/index.html)와 [CRS의 점수 방식](https://coreruleset.org/docs/2-how-crs-works/2-1-anomaly_scoring/): 웹 방화벽의 규칙을 적는 법과, OWASP가 나눠 주는 규칙 묶음이 점수를 더해 막는 방식이다. (74장)

## 8. 그 밖

### 취약점과 공격의 목록

- [CVSS 3.1 규격](https://www.first.org/cvss/v3.1/specification-document)과 [4.0 사용 안내](https://www.first.org/cvss/v4.0/user-guide): 취약점의 점수를 셈하는 식과, 그 점수를 어떻게 읽어야 하는지 적었다. (36장)
- [CISA의 KEV 목록](https://www.cisa.gov/known-exploited-vulnerabilities-catalog)과 [EPSS](https://www.first.org/epss/): 실제 공격에 쓰인 것이 확인된 취약점의 목록과, 곧 악용될 확률을 셈한 점수다. 무엇부터 고칠지 정할 때 점수와 함께 본다. (36, 82장)
- [2026년 CWE Top 25](https://cwe.mitre.org/top25/archive/2026/2026_cwe_top25.html): 소프트웨어의 약점 가운데 가장 위험한 스물다섯을 해마다 추린다. (73장)
- [ATT&CK의 전술 목록](https://attack.mitre.org/tactics/enterprise/): 공격자의 목적을 단계로 나눈 표다. 단계를 누르면 그 안의 기법과 막는 법이 나온다. (22, 25~29, 40, 41, 51, 64, 76, 81장)

### 국제 기구와 해외 기관의 안내

- [#StopRansomware Guide](https://www.cisa.gov/stopransomware/ransomware-guide): 랜섬웨어에 대비할 것과 걸린 날 할 일을 점검표로 적은 미국 CISA의 안내서다. (25, 88장)
- [UDP 증폭 공격](https://www.cisa.gov/news-events/alerts/2014/01/17/udp-based-amplification-attacks): 답이 질의의 몇 배로 커지는지 프로토콜마다 표로 적고 막는 법을 권한다. (57장)
- [네트워크 접속 보안의 새 방법](https://www.cisa.gov/sites/default/files/2024-06/joint-guide-modern-approaches-to-secure-network-access-security-508c.pdf): VPN의 약한 곳을 짚고 SSE와 SASE로 옮겨 가는 길을 설명한 여러 나라의 공동 안내서다. (65장)
- [소프트웨어 자재 명세서(SBOM)](https://www.cisa.gov/topics/information-communications-technology-supply-chain-security/sbom)와 [Log4j 조사 보고서](https://www.cisa.gov/sites/default/files/publications/CSRB-Report-on-Log4-July-11-2022_508.pdf): 쓰는 부품을 목록으로 적어 두는 일과, 부품 하나의 취약점이 온 세계에 번진 과정을 다룬다. (41장)
- [FIRST의 CSIRT 서비스 틀](https://www.first.org/standards/frameworks/csirts/csirt_services_framework_v2.1): 침해사고 대응팀이 어떤 일을 할 수 있는지 갈래로 정리했다. (80장)
- [ENISA의 보안 투자 수익률 안내](https://www.enisa.europa.eu/sites/default/files/publications/Return%20On%20Security%20Investment.pdf): 대책에 쓴 돈이 값을 하는지 셈하는 법을 예와 함께 적었다. (86장)
- [OECD 프라이버시 원칙](https://legalinstruments.oecd.org/en/instruments/OECD-LEGAL-0188): 개인정보 보호의 여덟 원칙이 실린 권고다. (91장)
- [카드 토큰화](https://www.emvco.com/emv-technologies/payment-tokenisation/)와 [3-D Secure](https://www.emvco.com/news-publications/optimising-online-payment-authentication-with-emv-3-d-secure/): 카드 번호를 뜻 없는 값으로 바꿔 쓰는 방법과, 온라인 결제에서 카드 주인을 확인하는 규약을 만든 곳이 직접 설명한다. (78장)

### 논문과 책

모두 영어이고 무료로 볼 수 있다. 시험에 나오는 보안 모델도 원래의 글을 보면 왜 그런 규칙이 생겼는지 드러난다.

- [Handbook of Applied Cryptography](https://cacr.uwaterloo.ca/hac/): 암호학의 기본을 다룬 교과서다. 장마다 PDF로 나눠 올려 두었다. (3~14, 16장)
- [Operating Systems: Three Easy Pieces](https://pages.cs.wisc.edu/~remzi/OSTEP/): 프로세스와 메모리, 교착상태를 예제로 설명하는 운영체제 교과서다. (23장)
- [솔처와 슈로더의 1975년 논문](https://web.mit.edu/Saltzer/www/publications/protection/Basic.html): 최소 권한과 완전한 중재 같은 보안 설계 원칙 여덟 가지가 여기서 나왔다. (2장)
- [벨-라파둘라 모델](https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/bell76.pdf), [비바 모델](https://seclab.cs.ucdavis.edu/projects/history/papers/biba75.pdf), [클락-윌슨 모델](https://groups.csail.mit.edu/ana/Publications/PubPDFs/A%20Comparison%20of%20Commercial%20and%20Military%20Computer%20Security%20Policies.pdf), [만리장성 모델](https://www.cs.purdue.edu/homes/ninghui/readings/AccessControl/brewer_nash_89.pdf): 보안 모델을 만든 사람들이 직접 쓴 글이다. (21장)
- [Bitcoin: A Peer-to-Peer Electronic Cash System](https://bitcoin.org/bitcoin.pdf): 블록을 이어 붙이고 작업증명으로 장부를 지키는 방법을 내놓은 아홉 쪽짜리 글이다. (15장)
- [데닝 부부의 Data Security](https://faculty.nps.edu/dedennin/publications/DataSecurity.pdf): 접근통제, 흐름통제, 추론통제, 암호화의 넷으로 자료를 지키는 방법을 나눴다. (77장)
- [사이버 킬체인 논문](https://www.lockheedmartin.com/content/dam/lockheed-martin/rms/documents/cyber/LM-White-Paper-Intel-Driven-Defense.pdf): 공격을 일곱 단계로 나누고, 단계마다 어디서 끊을지 따지는 방법을 내놓았다. (41장)
- [커버로스 소개](https://gost.isi.edu/publications/kerberos-neuman-tso.html): 티켓이 오가는 차례와, 5판이 4판의 무엇을 고쳤는지 만든 사람들이 풀어 썼다. (19장)

### 윤리와 저작권

- [RFC 1087](https://www.rfc-editor.org/rfc/rfc1087.html)과 [ISC2의 윤리 강령](https://www.isc2.org/ethics): 인터넷에서 하지 말아야 할 다섯 가지와, 보안 자격을 가진 사람이 지킬 네 가지다. (96장)
- [공공누리](https://www.kogl.or.kr/info/license.do)와 [Creative Commons License](https://creativecommons.org/cc-licenses/): 저작자가 미리 허락해 둔 조건을 표시로 어떻게 읽는지 설명한다. (96장)
