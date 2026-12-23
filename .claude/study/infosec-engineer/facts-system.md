# 시스템 보안과 접근통제의 사실 (17~24장, 27~36장)

확인한 날은 2026-12-22다. 표준과 공식 문서의 원문, 고시와 정부 안내서, 제조사 문서, 매뉴얼 쪽(man page), 공개 소스에서 읽은 것만 적었다. 사실마다 주소를 붙였고, 표로 묶은 것은 표 아래에 모았다.

표시는 넷이다.

- **미확인**: 널리 알려진 말이지만 원문을 열지 못했다. 본문에 단정해서 쓰지 않는다
- **불일치**: 출처끼리 다르다. 둘 다 적었다
- **추론**: 원문에서 끌어낸 풀이다. 원문의 문장이 아니다
- **앞선 조사**: 이 저장소의 다른 사실 파일(.claude/study/security, .claude/study/oauth)에서 가져왔다

"기반시설 가이드"는 2026년판 주요정보통신기반시설 기술적 취약점 분석·평가 방법 상세가이드(한국인터넷진흥원), U-01이나 W-01 같은 번호는 거기에 나오는 점검 항목이다. 옛 번호와의 짝은 34-3과 34-4에 있다. **이 가이드의 문장은 본문에 옮기지 않는다**(34-1).

## 장마다 볼 곳

| 장 | 이 파일의 절 | 함께 볼 곳 |
|---|---|---|
| 17 접근통제의 네 걸음 | 17-1 ~ 17-4 | 24-1(참조 모니터) |
| 18 사용자 인증과 기기 인증 | 18-1 ~ 18-6 | 28-3, 31-3(서버의 비밀번호 정책) |
| 19 커버로스와 통합 인증 | 19-1 ~ 19-5 | 27-6(윈도우의 커버로스와 NTLM) |
| 20 접근통제 정책 | 20-1 ~ 20-4 | 24-3(SELinux), 28-1(NTFS 권한) |
| 21 보안 모델 | 21-1 ~ 21-6 | |
| 22 접근통제를 깨는 공격 | 22-1 ~ 22-4 | 18-2, 31-2(해시), 36-1 |
| 23 운영체제가 하는 일 | 23-1 ~ 23-4 | 35-1(메모리 구조) |
| 24 보안 운영체제와 TPM | 24-1 ~ 24-5 | 17-3 |
| 27 윈도우의 구조와 로그인 | 27-1 ~ 27-7 | K-1-3(인증 수준), K-1-5(SMB) |
| 28 윈도우 서버 점검 | 28-1 ~ 28-6 | K-1 전부, 34-3의 윈도우 표 |
| 29 유닉스와 리눅스의 뼈대 | 29-1 ~ 29-4 | K-2-1(시작 파일), K-2-3(버전) |
| 30 파일 권한과 특수 권한 | 30-1 ~ 30-6 | K-2-2, 32-7(마운트 옵션) |
| 31 계정과 인증 설정 | 31-1 ~ 31-7 | K-2-1, 34-3의 U-01 ~ U-13 |
| 32 유닉스 서버 운영 | 32-1 ~ 32-7 | K-2-4(패치), K-2-5(NFS), K-2-6(삼바) |
| 33 로그 읽기 | 33-1 ~ 33-8 | K-1-4(이벤트 로그의 크기) |
| 34 취약점 점검과 무결성 도구 | 34-1 ~ 34-7 | K-4(CVE, CVSS, SCAP) |
| 35 메모리를 노리는 공격 | 35-1 ~ 35-8 | 23-4 |
| 36 그 밖의 시스템 공격 | 36-1 ~ 36-5 | K-5(자원의 한도) |

다른 장이 가져다 쓸 것

| 장 | 이 파일의 절 |
|---|---|
| 02 공격의 갈래와 막는 방법 | 17-3(설계 원칙), 17-4(통제의 갈래) |
| 26 단말과 브라우저 보안 | 34-4의 PC 18개 |
| 37 클라우드와 컨테이너 | 34-4의 클라우드 19개와 가상화 장비 25개, 34-5(Trivy, ScoutSuite, Prowler, kube-bench) |
| 45, 46, 49 라우터, 장비, 네트워크 관리 | 34-4의 네트워크 장비 38개, K-1-5(NetBIOS, SMB) |
| 53 서비스 거부 | 32-6(커널 매개변수), 36-4 |
| 55, 57 침입탐지, 방화벽 | 34-4의 보안 장비 23개, 34-6(OSSEC, Wazuh) |
| 61, 63, 69, 70 FTP, 메일, DNS | 34-3의 유닉스 표에서 FTP, 메일, DNS 항목 |
| 65 웹 서버 | 34-4의 웹 서비스 26개 |
| 66 ~ 68 웹 공격과 개발 보안 | 34-4의 웹 애플리케이션 21개, 35-7(위험한 함수) |
| 71 데이터베이스 | 34-4의 DBMS 26개 |
| 73, 74 침해사고 대응, 포렌식 | 33 전부, 36-2, 36-3 |
| 75 이름난 취약점 | K-4 |
| 79 업무 연속성 | K-3(백업 명령) |
| 81 제도 | 34-1(기반시설 점검 기준) |
| 83 개인정보의 안전성 확보조치 | 18-2(비밀번호 기준의 비교) |
| 86, 88 실전 | 34-3, K 전부 |

## 17장. 접근통제의 네 걸음

### 17-1. 용어의 정의

| 말 | 뜻(풀어 씀) | 확인할 때 묻는 말 |
|---|---|---|
| 주체(subject) | 접근을 요청하는 쪽. 사용자를 대신해 도는 프로세스까지 포함한다 | 누가 |
| 객체(object) | 정보를 담거나 받는 쪽. 파일, 레코드, 장치, 프로세스 | 무엇에 |
| 접근 연산(operation) | 읽기, 쓰기, 실행, 삭제, 수정 | 어떻게 |
| 식별(identification) | 이름(식별자)을 내밀어 시스템이 구별하게 하는 것 | 누구라고 주장하나 |
| 인증(authentication) | 그 주장이 참인지 확인하는 것 | 정말 그 사람인가 |
| 인가(authorization) | 자원에 접근할 허락을 주는 것 | 해도 되는가 |
| 책임추적성(accountability) | 한 일을 한 주체까지 하나로 되짚을 수 있는 성질. 그래서 계정을 나눠 쓰지 않고 감사 기록을 남긴다 | 누가 했나 |

- 같은 프로세스가 주체이면서 다른 주체의 객체가 될 수도 있다(RFC 4949의 subject 항목).
- 출처: RFC 4949의 각 항목 https://www.rfc-editor.org/rfc/rfc4949.txt , 주체와 객체와 연산의 정의는 NIST SP 800-162의 2.1절 https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-162.pdf

### 17-2. 권한을 주는 원칙

| 원칙 | 요점 | 헷갈리는 짝 |
|---|---|---|
| 최소 권한(least privilege) | 일을 하는 데 필요한 가장 작은 권한만 준다. 사고가 나도 피해가 그 범위에 그친다 | "얼마나 큰 권한인가"를 다룬다 |
| 알 필요성(need-to-know) | 맡은 일에 필요한 정보만 보게 한다. 등급이 충분해도 업무와 상관없으면 볼 수 없다 | "어떤 정보인가"를 다룬다. 벨-라파둘라의 범주(category)가 이것이다 |
| 직무 분리(separation of duties) | 한 업무의 단계를 여러 사람에게 나눠, 혼자서는 부정을 끝낼 수 없게 한다 | 사람마다 **다른** 일을 맡는다 |
| 이중 통제(dual control) | 둘 이상이 **함께** 움직여야 자원을 쓸 수 있다 | 두 사람이 **같은** 일을 같이 한다 |

- 직무 분리의 두 가지: 정적(서로 부딪치는 역할을 애초에 한 사람에게 주지 않는다), 동적(역할은 둘 다 가질 수 있지만 같은 세션이나 같은 거래에서 함께 쓰지 못한다). 2인 규칙은 동적 직무 분리의 예로 든다.
- 출처: RFC 4949, NIST IR 7316 https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir7316.pdf

### 17-3. Saltzer와 Schroeder의 여덟 가지 설계 원칙 (1975)

| 원칙 | 요점 |
|---|---|
| economy of mechanism | 설계를 단순하고 작게 한다 |
| fail-safe defaults | 기본은 거부다. 막을 것을 적지 말고 허락할 것을 적는다 |
| complete mediation | 모든 접근을 빠짐없이 검사한다 |
| open design | 설계를 숨기는 데 기대지 않는다. 비밀은 키와 비밀번호에만 둔다(암호의 케르크호프스 원리와 같은 생각) |
| separation of privilege | 열쇠 하나보다 둘이 있어야 열리게 한다 |
| least privilege | 필요한 가장 작은 권한으로 돌린다 |
| least common mechanism | 여럿이 함께 쓰는 장치를 줄인다. 함께 쓰는 변수는 정보가 새는 길이 된다 |
| psychological acceptability | 쓰기 쉬워야 사람이 제대로 쓴다 |

- 같은 글에 물리 보안에서 가져온 두 가지가 더 나온다: work factor(깨는 데 드는 비용), compromise recording(뚫린 사실을 기록). 지은이는 컴퓨터 시스템에는 불완전하게 들어맞는다고 하며 따로 두었다. "여덟 가지"를 물으면 앞의 표만 답한다.
- 출처: https://web.mit.edu/Saltzer/www/publications/protection/Basic.html

### 17-4. 관리적, 물리적, 기술적 접근통제

기반시설 점검 기준(34-1)도 항목을 이 셋으로 나눈다. 예를 그 기준의 항목에서 고르면 지어내지 않아도 된다.

| 갈래 | 뜻 | 점검 기준에서 고른 예 |
|---|---|---|
| 관리적 | 정책, 절차, 교육, 사람에 대한 통제 | 계정과 권한 부여 절차(A-39), 직무자의 책임 정의(A-21), 비밀유지 확약서(A-23) |
| 물리적 | 장소와 장비에 대한 통제 | 출입 통제와 다단계 보호구역(P-1, P-2), 출입증(P-7), CCTV(P-17) |
| 기술적 | 시스템이 자동으로 강제하는 통제 | 원격 접속 제한(U-01), 계정 잠금(U-03, W-04), 접속 IP와 포트 제한(U-28) |

## 18장. 사용자 인증과 기기 인증

### 18-1. 인증 요소

| 유형 | 예 | 점 |
|---|---|---|
| 지식(아는 것) | 비밀번호, PIN | 싸고 쉽지만 추측, 유출, 피싱에 약하다 |
| 소유(가진 것) | OTP 기기, 스마트카드, 보안 키, 암호 키가 든 기기 | 잃어버리거나 빼앗길 수 있다 |
| 생체(자신인 것) | 지문, 얼굴, 홍채 | 바꿀 수 없고 인식 오류가 있다 |
| 행위(하는 것) | 서명, 음성, 키 입력 습관 | 국내 교재가 네 번째 유형으로 따로 두는 것(1차 출처는 찾지 못함). NIST는 위의 셋으로 나눈다 |

- **비밀번호와 PIN을 함께 써도 다중 인증이 아니다.** 둘 다 지식이라 단일 요소다. 서로 다른 유형을 둘 이상 써야 한다. (NIST SP 800-63-4, https://pages.nist.gov/800-63-4/sp800-63.html )
- NIST는 생체 정보를 혼자서는 인증 수단으로 인정하지 않는다. 물리적 인증기와 함께 쓸 때만 된다(18-5).

### 18-2. 비밀번호: 기준마다 값이 다르다

시험에서 가장 헷갈리는 곳이다. **어느 문서의 값인지**를 함께 외운다.

| 문서 | 길이와 조합 | 정기 변경 | 잠금 |
|---|---|---|---|
| **KISA 패스워드 선택 및 이용 안내서(2019)** | **두 종류 이상이면 8자 이상**, 또는 **10자 이상**(숫자로만 만들면 약할 수 있다). 종류는 대문자, 소문자, 숫자, 특수문자의 넷 | 정해 두지 않았다. 노출되면 바로 바꾼다 | 입력 횟수를 제한한다(횟수는 적지 않음) |
| **기반시설 상세가이드(2026) 유닉스 U-02** | 영문, 숫자, 특수문자를 넣어 8자 이상 | 최소 1일, **최대 90일**, 최근 4개 기억 | U-03: **10회 이하** |
| **기반시설 상세가이드(2026) 윈도우 W-09** | 2종류 조합 10자 이상 또는 3종류 조합 8자 이상 | 최소 1일, **최대 90일**, 최근 4개 기억 | W-04: **5회 이하**, W-08: 60분 이상 |
| **NIST SP 800-63B-4(2025-07-31 확정)** | 비밀번호만 쓰면 **15자 이상**, 다중 인증의 일부면 **8자 이상**. 최대 64자 이상을 허용 | **시키지 않는다**(SHALL NOT). 유출된 증거가 있으면 꼭 바꾸게 한다 | 연속 실패 **100회**를 넘기지 않게 |
| **개인정보의 안전성 확보조치 기준**(제2026-9호, 2026-07-01 시행) | 길이와 조합을 숫자로 정하지 않는다. "인증수단을 안전하게 적용하고 관리"하라고만 적는다(5조 5항) | 없음 | 일정 횟수를 틀리면 막는다(5조 6항. 앞선 조사, facts-korea.md C-1) |

- **옛 교재의 값**: "2종류 이상 10자 이상 또는 3종류 이상 8자 이상, 반기별 1회 이상 변경"은 없어진 고시인 개인정보의 기술적·관리적 보호조치 기준(제2021-3호)의 규칙이다. (https://www.law.go.kr/LSW/admRulInfoR.do?admRulSeq=2100000204678 , 지금 고시는 https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준 )
- NIST가 더 정한 것: 문자 종류를 섞으라고 강요하지 않는다, 흔하거나 유출된 비밀번호 목록과 견줘 거절한다, 힌트와 보안 질문을 두지 않는다, 비밀번호 관리자와 자동 채우기를 허용한다, 솔트는 32비트 이상으로 저장한다. (https://pages.nist.gov/800-63-4/sp800-63b.html , 날짜는 https://csrc.nist.gov/pubs/sp/800/63/b/4/final )
- KISA 안내서의 관리자 지침: 처음 주거나 재발급하는 비밀번호는 6자 이상의 난수, 8자 이상을 요구, 솔트와 함께 해시를 여러 번 돌려 저장. (https://www.kisa.or.kr/2060305/form?postSeq=14 , 파일 이름에 2019가 붙은 5쪽짜리가 2022-01-27에 다시 올라와 있다. 2026-12-22 현재 이 게시판의 최신)
- **피해야 할 비밀번호**(KISA): 같은 글자 되풀이, 자판에서 이어진 글자, 숫자를 맨 앞이나 뒤에만 붙인 것, 생일과 전화번호, 아이디를 넣은 것, 사전의 낱말, O를 0으로 바꾼 것.

### 18-3. OTP

| | HOTP | TOTP | S/Key(OTP) |
|---|---|---|---|
| 표준 | RFC 4226 (2005-12) | RFC 6238 (2011-05) | RFC 1760(1995), RFC 2289(1998, 인터넷 표준) |
| 움직이는 값 | **횟수(카운터)** | **시각** | 해시를 되풀이한 횟수(하나씩 줄어든다) |
| 계산 | HMAC-SHA-1(K, C)를 잘라 10의 n제곱으로 나눈 나머지 | HOTP의 C 자리에 T를 넣는다. T = (지금 유닉스 시각 - T0) / X | 비밀 문구와 시드를 이어 해시를 N번, N-1번, … 돌린 값 |
| 기본값 | 최소 **6자리**, 비밀은 128비트 이상(160비트 권장) | 시간 간격 X = **30초**, T0 = 0. SHA-256과 SHA-512도 쓸 수 있다 | 출력 64비트. MD5 필수, SHA 권장, MD4는 선택 |
| 어긋났을 때 | 서버가 앞쪽 몇 개를 더 맞혀 본다(look-ahead window) | 지연은 앞뒤로 시간 간격 하나까지만 허용하기를 권한다 | 다 쓰면 시드를 바꿔 새로 시작한다 |

- **동기식과 비동기식**: 시각 동기(TOTP)와 이벤트 동기(HOTP)는 서버와 기기가 같은 값을 미리 맞춰 둔다. 비동기식(질의 응답)은 서버가 보낸 난수를 기기에 넣어 응답을 만든다.
- **S/Key의 확인 방법**: 서버는 마지막에 성공한 값을 갖고 있다가, 받은 값을 **한 번 더 해시해서** 저장한 값과 같은지 본다. 서버에 저장된 값이 새도 다음 비밀번호를 만들 수 없다(해시를 거꾸로 돌려야 하므로).
- S/Key가 막는 것은 엿듣고 다시 쓰는 수동 공격이다. 사회공학과 능동 공격(중간에서 가로채 바꾸기)은 막지 못한다고 표준에 적혀 있다.
- **지금의 평가**: NIST는 OTP를 피싱에 강한 수단으로 보지 않는다. 사람이 손으로 옮겨 적는 값은 가짜 사이트가 그대로 중계할 수 있다. 문자와 음성(전화망)으로 받는 번호는 "제한된" 수단이고, 이메일로 받는 번호는 쓰지 못한다.
- 출처: https://www.rfc-editor.org/rfc/rfc4226.txt , https://www.rfc-editor.org/rfc/rfc6238.txt , https://www.rfc-editor.org/rfc/rfc2289.txt , https://www.rfc-editor.org/rfc/rfc1760.txt , https://pages.nist.gov/800-63-4/sp800-63b.html

### 18-4. 스마트카드, FIDO

- 스마트카드의 접촉식 규격은 ISO/IEC 7816, 비접촉식은 ISO/IEC 14443이다. (미국 신분증 표준 FIPS 201-3이 둘을 가리킨다, https://nvlpubs.nist.gov/nistpubs/FIPS/NIST.FIPS.201-3.pdf )
- **FIDO2 = WebAuthn + CTAP.** WebAuthn은 웹 서비스가 브라우저를 부르는 API(W3C), CTAP은 브라우저나 운영체제가 보안 키 같은 인증기와 USB, NFC, BLE로 말하는 규격(FIDO Alliance)이다. (https://fidoalliance.org/specifications/download/ )
- 지금 판(2026-12-22): **WebAuthn Level 3은 2026-08-25 권고안**(앞선 조사, oauth/facts-standards.md G-1), **CTAP 2.3은 2026-02-26 확정 규격**(2.3.1은 작업 초안).
- FIDO의 앞선 두 규격: UAF(비밀번호 없이 기기의 생체 등으로), U2F(비밀번호에 보안 키를 더하는 두 번째 요소).
- 피싱에 강한 까닭: 개인키가 사이트의 주소에 묶여 있어, 주소가 다른 가짜 사이트에는 서명이 만들어지지 않는다. 서버에는 공개키만 있어서 서버가 털려도 로그인에 쓸 비밀이 없다.
- passkey의 도입과 효과는 security/facts-defense.md E-2(앞선 조사).

### 18-5. 생체 인증

| 말 | 뜻 | 문제 |
|---|---|---|
| FRR(오거부율, 1종 오류) | 본인인데 거절되는 비율 | 불편 |
| FAR(오인식률, 2종 오류) | 남인데 통과되는 비율 | **보안 사고** |
| CER 또는 EER(교차 오류율, 동일 오류율) | FRR과 FAR이 같아지는 지점의 값 | **낮을수록 정확한 장비**. 장비끼리 견줄 때 쓴다 |

- **둘은 반대로 움직인다.** 판정 문턱을 엄하게 하면 FAR이 내려가고 FRR이 올라간다. 느슨하게 하면 반대다. 보안이 중요한 곳은 FAR을, 편의가 중요한 곳은 FRR을 낮추는 쪽으로 맞춘다.
- 비슷한 말: FMR, FNMR은 한 번 견줄 때의 오류율이고, FAR, FRR은 인증 시도 전체의 오류율이다. (FIDO의 정의는 ISO/IEC 2382-37을 따른다)
- 지금 쓰이는 기준값

| 문서 | 남을 통과시키는 비율 | 본인을 거절하는 비율 | 가짜(사진, 모형)를 통과시키는 비율 |
|---|---|---|---|
| NIST SP 800-63B-4 | FMR **1만분의 1 이하**(필수) | FNMR 5% 미만(권고) | 0.07 미만(권고). 얼굴은 위조 탐지가 필수, **음성은 쓰지 못함** |
| FIDO Biometric Requirements v4.1 (2025-01-06) | FAR 1만분의 1 | FRR 5% 이하 | 1단계 15% 이하, 2단계 7% 이하 |

- NIST는 생체 인증을 연속 5번(위조 탐지가 있으면 10번) 틀리면 30초 이상 기다리게 하고, 모두 50번(100번)에서 끊게 한다.
- **생체 정보가 갖출 조건**(Jain, Ross, Prabhakar, 2004)

| 조건 | 뜻 |
|---|---|
| 보편성(universality) | 누구나 갖고 있다 |
| 유일성(distinctiveness) | 사람마다 다르다 |
| 영속성(permanence) | 시간이 지나도 변하지 않는다 |
| 획득성(collectability) | 재서 숫자로 만들 수 있다 |
| 성능(performance) | 정확하고 빠르다 |
| 수용성(acceptability) | 사람들이 거부감 없이 쓴다 |
| 기만 저항성(circumvention) | 속이기 어렵다 |

  앞의 넷은 특징 자체가 갖출 조건, 뒤의 셋은 실제 시스템을 만들 때 더 보는 것이라고 논문이 나눠 적었다.
- 출처: http://biometrics.cse.msu.edu/Publications/GeneralBiometrics/JainRossPrabhakar_BiometricIntro_CSVT04.pdf , https://fidoalliance.org/specs/biometric/requirements/Biometrics-Requirements-v4.1-fd-20250106.html (v5.0은 2026-09의 검토용 초안이다), https://pages.nist.gov/800-63-4/sp800-63b.html

### 18-6. 기기 인증

- 필요한 까닭: 사람이 아니라 **기기**가 진짜인지 확인해야 하는 곳이 있다(사내망에 붙는 노트북, 센서, 서버끼리의 통신).
- 방법

| 방법 | 어떻게 | 약한 곳 |
|---|---|---|
| 아이디와 비밀번호 | 기기에 넣어 둔 값을 보낸다 | 기기를 뜯으면 샌다. 같은 값을 여러 기기에 넣는 일이 많다 |
| MAC 주소, SSID 확인 | 등록된 주소인지 본다 | 주소는 쉽게 바꿀 수 있다 |
| 질의 응답 | 서버가 보낸 난수를 기기의 비밀 키로 계산해 돌려준다 | 키를 지켜야 한다 |
| 인증서(802.1X와 EAP-TLS 등) | 기기마다 인증서와 개인키를 넣는다 | 발급과 폐지를 관리해야 한다 |

- **IEEE 802.1AR**(기기 신원 표준): 제조사가 공장에서 넣는 IDevID와, 운영하는 쪽이 나중에 만들어 주는 LDevID를 나눈다. 지금 판은 802.1AR-2018에 **양자내성 서명 ML-DSA를 더한 802.1AReg-2026**이 붙은 것이다. (https://1.ieee802.org/security/802-1ar/ )
- 802.1X와 EAP의 자세한 내용은 47장에서 다룬다.

## 19장. 커버로스와 통합 인증

### 19-1. 통합 인증(SSO)

- 뜻: 한 번 로그인하면 이어진 여러 시스템을 다시 로그인하지 않고 쓴다. (RFC 4949의 single sign-on, https://www.rfc-editor.org/rfc/rfc4949.txt )
- 이득: 비밀번호를 덜 외우고, 계정을 한곳에서 만들고 없앤다. 퇴사자의 권한을 한 번에 끊는다.
- 위험: 한곳이 뚫리거나 멈추면 이어진 모든 곳이 함께 당한다(단일 실패 지점). 그래서 다중 인증과 이중화를 함께 둔다.
- SAML, OAuth, OIDC와의 관계는 앞선 조사(oauth/facts-standards.md)를 쓴다. 한 줄로: 커버로스는 조직 안의 망에서 대칭키 티켓으로, SAML과 OIDC는 웹에서 서명된 문서(XML 어서션, JWT)로 로그인 결과를 전한다. OAuth는 로그인이 아니라 권한 위임의 틀이다.

### 19-2. 커버로스 5의 구성과 흐름 (RFC 4120)

| 구성 | 하는 일 |
|---|---|
| KDC(키 배포 센터) | AS와 TGS를 함께 부르는 말. 모든 사용자와 서비스의 비밀 키를 갖고 있다 |
| AS(인증 서버) | 처음 로그인을 받아 TGT를 준다 |
| TGS(티켓 발급 서버) | TGT를 보고 서비스마다 쓸 티켓을 준다 |
| 클라이언트, 응용 서버 | 티켓을 내는 쪽, 받는 쪽 |

| 순서 | 메시지 | 방향 | 번호 | 핵심 |
|---|---|---|---|---|
| 1 | KRB_AS_REQ | 클라이언트 → AS | 10 | 이름과 원하는 서비스(TGS). **비밀번호는 보내지 않는다** |
| 2 | KRB_AS_REP | AS → 클라이언트 | 11 | TGT(TGS의 키로 암호화)와 세션 키(**사용자의 비밀번호에서 만든 키**로 암호화) |
| 3 | KRB_TGS_REQ | 클라이언트 → TGS | 12 | TGT와 인증자(authenticator), 쓰려는 서비스 이름 |
| 4 | KRB_TGS_REP | TGS → 클라이언트 | 13 | 서비스 티켓(서비스의 키로 암호화)과 새 세션 키 |
| 5 | KRB_AP_REQ | 클라이언트 → 응용 서버 | 14 | 서비스 티켓과 인증자 |
| 6 | KRB_AP_REP | 응용 서버 → 클라이언트 | 15 | **상호 인증을 원할 때만** 보낸다 |

- 티켓에 든 것: 겉에 판 번호(5), 영역(realm), 서비스 이름. **서비스의 키로 잠근 안쪽**에 플래그, 세션 키, 클라이언트의 영역과 이름, 거쳐 온 영역, 인증 시각, 시작 시각(선택), 끝 시각, 갱신 한도(선택), 클라이언트 주소(선택), 인가 자료(선택).
- **티켓과 인증자의 차이**: 티켓은 KDC가 만들고 끝 시각까지 되풀이해 쓴다. 인증자는 클라이언트가 세션 키로 그때그때 만들고 한 번만 쓴다. 인증자에 든 시각으로 훔친 티켓을 다시 쓰는 일을 막는다.
- 시계: 서로의 시각이 대략 맞아야 한다. 허용 오차는 보통 **5분**이고 넘으면 KRB_AP_ERR_SKEW(37번)로 거절한다. 기반시설 점검의 W-63도 5분 이하를 본다.
- 포트: **UDP와 TCP 88번**.
- 암호: DES는 2012년(RFC 6649), 3DES와 RC4는 2018년(RFC 8429)에 쓰지 않기로 했다. 지금은 AES(RFC 3962, 8009). 윈도우의 RC4 정리는 27-6.
- 출처: https://www.rfc-editor.org/rfc/rfc4120.txt , https://www.rfc-editor.org/rfc/rfc6649.txt , https://www.rfc-editor.org/rfc/rfc8429.txt , https://www.rfc-editor.org/rfc/rfc8009.txt

### 19-3. 커버로스가 막지 못하는 것

RFC 4120의 1.6절이 스스로 적은 전제다. "커버로스의 약점"을 묻는 문제의 근거로 쓴다.

- **비밀번호 추측**: 약한 비밀번호를 쓰면, 비밀번호에서 만든 키로 잠긴 메시지를 받아 두고 오프라인에서 사전 공격을 할 수 있다.
- **서비스 거부**: 막지 못한다. KDC가 멈추면 새 로그인이 모두 멈춘다(단일 실패 지점).
- **키 유출**: 주체의 비밀 키를 훔치면 그 주체로 행세할 수 있다. KDC가 뚫리면 모두 뚫린다.
- **시계**: 시각을 맞추는 프로토콜 자체도 보호해야 한다.
- 이름난 티켓 공격(MITRE ATT&CK T1558): 골든 티켓(도메인의 krbtgt 키로 TGT를 위조), 실버 티켓(서비스 계정의 키로 서비스 티켓을 위조), Kerberoasting(서비스 티켓을 받아 서비스 계정의 비밀번호를 오프라인으로 추측), AS-REP Roasting(사전 인증을 끈 계정을 노림). 골든 티켓이 의심되면 **krbtgt 계정의 비밀번호를 두 번** 바꾼다. (https://attack.mitre.org/techniques/T1558/ )

### 19-4. 4판과 5판

| | 4판 | 5판 |
|---|---|---|
| 암호 | **DES만** | 고를 수 있다(지금은 AES) |
| 운영 모드 | 표준이 아닌 PCBC | 표준 방식과 무결성 검사 |
| 티켓 수명 | 1바이트에 5분 단위로 적어 **최대 약 21시간**(256 × 5분 = 1,280분) | 시작과 끝 시각을 직접 적는다. 갱신도 된다 |
| 티켓 전달(forwarding) | 안 된다(따로 만든 프로그램이 있었다) | 된다 |
| 네트워크 주소 | IPv4 주소 4바이트로 고정 | 주소의 종류를 함께 적는다. 비워 둘 수도 있다 |
| 메시지 형식 | 자체 형식. 바이트 순서를 플래그로 표시 | ASN.1 |
| 처음 요청할 때의 확인(사전 인증) | 없다 | 비밀번호를 안다는 것을 먼저 증명하게 할 수 있다 |
| 영역 사이의 인증 | 영역마다 서로 키를 나눠야 해서 n의 제곱으로 는다 | 계층을 따라 여러 단계를 거친다 |
| 상호 인증의 답 | 클라이언트의 시각에 1을 더해 돌려준다 | 받은 시각을 그대로. 메시지 형식이 달라 더할 필요가 없다 |
| 지금 | MIT가 2006년에 끝낸다고 알렸다. DES의 짧은 키와 프로토콜의 결함 때문이다 | 표준 |

- 출처: https://web.mit.edu/kerberos/krb4-end-of-life.html , https://www.rfc-editor.org/rfc/rfc4120.txt (1.6절, 3.2.4절, 5.2.7절), https://gost.isi.edu/publications/kerberos-neuman-tso.html , https://people.eecs.berkeley.edu/~daw/teaching/cs261-f98/papers/kerblimit.usenix.txt , 티켓 수명과 형식은 노스이스턴 대학 강의 자료 https://www.khoury.northeastern.edu/home/noubir/Courses/CS4740/F10/slides/kerberos-ho.pdf (원전인 Kohl, Neuman, Ts'o의 논문은 열지 못함)
- **티켓을 두 번 암호화하나**: 4판은 KDC의 답에서 이미 암호화된 티켓을 **한 번 더** 감쌌다. 5판은 꼭 필요한 것만 암호화하려고 이것을 없앴다. 이득은 KDC의 부담이 줄어든 것이고, 대신 확인받지 않는 평문 칸이 생겼다. (RFC 6113 4.1절 https://www.rfc-editor.org/rfc/rfc6113.txt )

### 19-5. RADIUS, TACACS+, Diameter

| | RADIUS | TACACS+ | Diameter |
|---|---|---|---|
| 표준 | RFC 2865(인증, 인가), RFC 2866(계정) | RFC 8907(2020, 정보 문서), **RFC 9887(2025-12, TLS 1.3 판. 표준 트랙)** | RFC 6733 |
| 전송 | **UDP** | **TCP** | **TCP 또는 SCTP** |
| 포트 | **1812(인증, 인가), 1813(계정)**. 옛 값은 1645, 1646. TLS로 감싸면 TCP 2083 | **49**. TLS 판은 **300** | **3868**. TLS나 DTLS는 5658 |
| 감추는 범위 | **비밀번호만**(MD5로 가린다). 나머지는 평문 | **본문 전체**(머리글은 평문). 방식이 약해 표준은 "암호화"가 아니라 "난독화"라고 부른다 | TLS나 DTLS로 전체. IPsec은 보조 수단 |
| AAA | 인증과 인가를 묶고 계정을 나눈다 | **셋을 모두 나눈다** | 셋을 기본 규격과 응용으로 나눈다 |
| 구조 | 클라이언트와 서버 | 클라이언트와 서버 | **피어 사이**. 서버가 먼저 말을 걸 수도 있다 |
| 주로 쓰는 곳 | 망 접속(무선랜 802.1X, VPN) | 네트워크 장비의 관리자 로그인과 명령마다의 인가 | 이동통신망 |

- AAA는 인증(Authentication), 인가(Authorization), 계정(Accounting)이다. 17장의 책임추적성(Accountability)과 헷갈리지 않게 한다.
- RADIUS 메시지: Access-Request, Access-Accept, Access-Reject, Access-Challenge.
- **곧 바뀌는 것**: RADIUS를 TLS와 DTLS로 감싸는 새 표준(RadSec, draft-ietf-radext-radiusdtls-bis)이 2026-12-02 현재 RFC 편집 대기 중이라 2027년에 RFC 번호가 붙을 것으로 보인다(추론). 감싸지 않은 RADIUS를 쓰지 말자는 문서(draft-ietf-radext-deprecating-radius)는 아직 초안이다.
- 출처: https://www.rfc-editor.org/rfc/rfc2865.txt , https://www.rfc-editor.org/rfc/rfc2866.txt , https://www.rfc-editor.org/rfc/rfc6614.txt , https://www.rfc-editor.org/rfc/rfc8907.txt , https://www.rfc-editor.org/rfc/rfc9887.txt , https://www.rfc-editor.org/rfc/rfc6733.txt , https://datatracker.ietf.org/doc/draft-ietf-radext-radiusdtls-bis/ , RADIUS와 TACACS+의 비교는 https://www.cisco.com/c/en/us/support/docs/security-vpn/remote-authentication-dial-user-service-radius/13838-10.html

## 20장. 접근통제 정책

### 20-1. 접근통제 행렬에서 갈라져 나온 둘

- **접근통제 행렬**: 행이 주체, 열이 객체, 칸이 권한이다. 대부분의 칸이 비어 있어서 그대로 쓰지 않고 잘라 쓴다.

| | ACL(접근 제어 목록) | 권한 목록(capability list) |
|---|---|---|
| 자르는 방향 | **열**(객체마다 하나) | **행**(주체마다 하나) |
| 붙어 있는 곳 | 객체 | 주체 |
| "이 파일을 누가 볼 수 있나" | 쉽다 | 어렵다 |
| "이 사람은 무엇을 볼 수 있나" | 어렵다 | 쉽다 |
| 한 객체의 권한 거두기 | 쉽다 | 모든 주체를 뒤져야 한다 |

- 출처: https://nvlpubs.nist.gov/nistpubs/Legacy/IR/nistir7316.pdf (2.2절, 3.3절 표 4)

### 20-2. 세 가지 정책

| | DAC(임의적) | MAC(강제적) | RBAC(역할 기반) |
|---|---|---|---|
| 무엇으로 정하나 | 주체의 **신원**과 속한 그룹 | 객체의 **등급표(label)**와 주체의 **인가 등급(clearance)** | 주체가 맡은 **역할** |
| 누가 정하나 | **객체의 소유자** | **시스템(관리자가 정한 정책)**. 소유자도 바꾸지 못한다 | 관리자가 역할에 권한을 붙인다 |
| 권한을 남에게 넘기기 | 된다 | 안 된다 | 안 된다 |
| 좋은 점 | 유연하다 | 엄격하고 한곳에서 관리한다 | 사람이 자주 바뀌는 조직에 맞다. 최소 권한과 직무 분리를 넣기 쉽다 |
| 약한 점 | 트로이 목마에 약하다. 권한이 어디까지 퍼지는지 알기 어렵다 | 만들고 쓰기 번거롭다 | 역할이 너무 많아질 수 있다 |
| 예 | 유닉스 권한, 윈도우 ACL | SELinux, 군의 비밀 등급 | 데이터베이스의 역할, 클라우드의 역할 |

- DAC와 MAC의 정의는 TCSEC(오렌지북)의 용어집에 있다. DAC는 "권한을 가진 주체가 그 권한을 다른 주체에게 (간접으로라도) 넘길 수 있다"는 점에서 임의적이다. (https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/dod85.pdf )
- 다른 이름: DAC는 신원 기반, MAC은 규칙 기반이라고도 부른다. 교재마다 "규칙 기반(rule-based)"을 따로 두기도 하니 문제에서 가리키는 쪽을 본다.
- **비임의적(non-discretionary) 접근통제**라는 말은 MAC만이 아니라 RBAC까지 묶어 쓰기도 한다(NIST IR 7316).

### 20-3. RBAC (INCITS 359)

- 표준: 2004-02-11 ANSI/INCITS 359-2004, 지금 판은 **INCITS 359-2012**(2012-05-29). (https://csrc.nist.gov/projects/role-based-access-control )
- 구성 요소: 사용자, 역할, 권한(연산과 객체의 짝), **세션**. 사용자는 세션에서 자기 역할 가운데 일부만 켤 수 있다.

| 표준의 구성 | 더하는 것 | 1996년 RBAC96의 이름 |
|---|---|---|
| Core RBAC | 사용자-역할, 역할-권한 배정과 세션. 꼭 있어야 한다 | RBAC0 |
| Hierarchical RBAC | 역할의 상속 | RBAC1 |
| Static Separation of Duty | 부딪치는 역할을 한 사용자에게 함께 주지 못한다 | RBAC2(제약) |
| Dynamic Separation of Duty | 부딪치는 역할을 한 세션에서 함께 켜지 못한다 | RBAC2(제약) |

- RBAC3은 RBAC1과 RBAC2를 합친 것이다.
- **역할과 그룹의 차이**: 그룹은 사용자의 모음이고, 권한이 사용자에게 바로 붙을 수도 있다. 역할은 권한의 모음이고, **모든 접근이 역할을 거친다.** (같은 사이트의 FAQ)

### 20-4. ABAC (NIST SP 800-162)

- 뜻: 주체의 속성, 객체의 속성, **환경 조건**(시각, 위치, 위협 수준)을 정책과 견줘 허락한다. 2014년 1월에 나왔고 2019-08-02에 고친 판이 지금 판이다.
- 구조(XACML의 이름을 따른다)

| 이름 | 하는 일 |
|---|---|
| PEP(정책 집행 지점) | 요청을 막아서서 물어보고, 답대로 통과시키거나 막는다 |
| PDP(정책 결정 지점) | 정책과 속성을 보고 허락 여부를 정한다 |
| PIP(정책 정보 지점) | 속성을 가져다준다 |
| PAP(정책 관리 지점) | 정책을 쓰고 관리한다 |

- RBAC와의 관계: 역할을 주체의 속성 하나로 보면 RBAC는 ABAC의 특별한 경우다. 역할만으로 "근무 시간에, 사내에서만"을 표현하려면 역할 수가 불어나는데 ABAC는 조건으로 적는다.
- 제로 트러스트(39장)의 PEP와 PDP도 같은 말이다.
- 출처: https://nvlpubs.nist.gov/nistpubs/specialpublications/NIST.SP.800-162.pdf

## 21장. 보안 모델

### 21-1. 한눈에

| 모델 | 때 | 지키는 것 | 핵심 규칙 | 한 줄 |
|---|---|---|---|---|
| 벨-라파둘라(BLP) | 1973~1976 | **기밀성** | 위로 읽지 못하고(no read up), 아래로 쓰지 못한다(no write down) | 비밀이 낮은 곳으로 새지 않게 |
| 비바(Biba) | 1977 | **무결성** | 아래로 읽지 못하고(no read down), 위로 쓰지 못한다(no write up) | 못 믿을 정보가 높은 곳을 더럽히지 않게 |
| 클락-윌슨(Clark-Wilson) | 1987 | **무결성**(상거래) | 정해진 프로그램을 거쳐야만 자료를 고친다. 직무 분리 | 은행과 회계의 방식 |
| 브루어-내시(만리장성) | 1989 | **이해 충돌 방지**(기밀성) | 한 회사의 자료를 보면 경쟁사의 자료를 못 본다 | 이미 본 것에 따라 권한이 바뀐다 |
| 격자(lattice, Denning) | 1976 | 정보 흐름 | 등급들이 부분 순서를 이루고, 두 등급마다 최소 상한과 최대 하한이 있다 | BLP와 비바의 수학적 바탕 |
| 비간섭(Goguen-Meseguer) | 1982 | 정보 흐름 | 한 무리가 한 일이 다른 무리가 보는 것에 아무 영향을 주지 않는다 | 은닉 채널까지 따지는 정의 |
| HRU(Harrison-Ruzzo-Ullman) | 1976 | 권한의 변화 | 접근 행렬을 고치는 여섯 기본 연산 | "이 권한이 새는가"는 일반적으로 **판정할 수 없다** |
| Take-Grant | 1976~1977 | 권한의 변화 | 그래프 위의 네 규칙: 가져오기, 주기, 만들기, 없애기 | 이 모델에서는 **선형 시간**에 판정된다 |

### 21-2. 벨-라파둘라의 세 성질

| 성질 | 뜻 | 갈래 |
|---|---|---|
| 단순 보안 속성(ss-property) | 주체의 등급이 객체의 등급을 **지배할 때만** 읽는다. 위로 읽기 금지 | 강제적 |
| 스타 속성(*-property) | 객체의 등급이 주체의 현재 등급을 지배할 때만 쓴다. 아래로 쓰기 금지 | 강제적 |
| 임의 보안 속성(ds-property) | 접근 행렬에 허락이 적혀 있어야 한다 | **임의적** |

- **지배(dominate)한다**: 등급이 같거나 높고, **범주를 모두 포함**할 때다. 1급 비밀 인가자라도 범주(핵, 해군 등)가 없으면 읽지 못한다. 등급만 견주는 것이 아니다.
- **스타 속성이 필요한 까닭**: 높은 등급의 사용자가 돌린 트로이 목마가, 읽은 비밀을 낮은 등급의 파일에 옮겨 적는 일을 막으려고 넣었다.
- 강한 스타 속성(strong 또는 strict *-property): 읽고 쓰기를 **같은 등급에서만** 한다.
- 예외: 신뢰할 수 있는 주체(trusted subject)에는 스타 속성을 적용하지 않는다.
- 약한 점: 무결성을 다루지 않는다. 낮은 등급이 높은 등급의 자료에 **덮어쓸 수 있다.** 은닉 채널도 막지 못한다.
- BLP는 상태 기계 모델이다. 안전한 상태에서 시작해 규칙대로만 움직이면 다음 상태도 안전하다(기본 보안 정리).

### 21-3. 비바의 규칙

| 규칙 | 뜻 |
|---|---|
| 단순 무결성 속성 | 자기 무결성 등급보다 **낮은 것을 읽지 못한다** |
| 무결성 스타 속성 | 자기보다 **높은 것에 쓰지 못한다** |
| 호출 속성(invocation) | 자기보다 높은 등급의 주체를 부르지 못한다 |

- 비바가 낸 정책은 하나가 아니다. 엄격한 무결성(strict integrity)이 흔히 말하는 비바 모델이고, 읽을 때 자기 등급이 내려가는 low-water-mark, 읽기는 모두 허락하는 ring 정책도 있다.
- **BLP와 비바는 거울처럼 뒤집힌 짝이다.** 등급도 다른 것이다(비밀 등급과 무결성 등급). 둘을 같은 등급표로 함께 쓰면 같은 등급에서만 읽고 쓸 수 있게 된다(추론).

| | 위로 읽기 | 아래로 읽기 | 위로 쓰기 | 아래로 쓰기 |
|---|---|---|---|---|
| BLP | 금지 | 허락 | 허락 | 금지 |
| 비바 | 허락 | 금지 | 금지 | 허락 |

### 21-4. 클락-윌슨

- 두 기둥: **잘 짜인 거래**(well-formed transaction. 정해진 절차로만 자료를 고친다)와 **직무 분리**.

| 말 | 뜻 |
|---|---|
| CDI(제약된 자료) | 무결성을 지켜야 하는 자료 |
| UDI(제약되지 않은 자료) | 바깥에서 막 들어온 입력. 검사를 거쳐야 CDI가 된다 |
| IVP(무결성 확인 절차) | 지금 CDI가 바른 상태인지 확인한다 |
| TP(변환 절차) | CDI를 바른 상태에서 다른 바른 상태로 바꾸는 **유일한 길** |

- 규칙은 아홉이다. 사람이 확인하는 인증 규칙 C1~C5와 시스템이 강제하는 집행 규칙 E1~E4.
  - C1: IVP가 CDI를 제대로 확인한다. C2: TP가 바른 상태를 지킨다. C3: 배정이 직무 분리를 지킨다. C4: TP가 되짚을 수 있는 기록을 남긴다. C5: UDI를 받는 TP는 바르게 바꾸거나 거절한다
  - E1: CDI는 승인된 TP만 고친다. E2: (사용자, TP, CDI)의 짝으로 허락한다. E3: 사용자를 인증한다. E4: 배정표는 승인하는 사람만 바꾸고, 그 사람은 실행 권한을 갖지 않는다
- **비바와 다른 점**: 비바는 주체와 객체의 등급을 본다. 클락-윌슨은 **(사용자, 프로그램, 자료) 셋의 짝**을 본다. 사용자가 자료를 직접 만지지 못한다.

### 21-5. 만리장성(브루어-내시)

- 구조: 객체 < 회사별 자료 묶음 < **이해 충돌 묶음**(경쟁하는 회사들).
- 읽기: 아직 아무것도 안 봤으면 무엇이든 고를 수 있다. 한 회사를 보면 **같은 묶음의 다른 회사**는 볼 수 없다. 다른 묶음은 볼 수 있다.
- 쓰기: 읽을 수 있는 것 가운데, 다른 회사의 가공하지 않은(unsanitized) 정보를 읽을 수 없을 때만 쓴다. 두 사람을 거쳐 새는 길을 막는다.
- 특징: 권한이 **이력에 따라** 바뀐다. 상업 분야의 기밀성 모델이다. 동적 직무 분리의 예로도 든다.

### 21-6. HRU와 Take-Grant

- HRU의 여섯 연산: 권한 넣기(enter), 권한 지우기(delete), 주체 만들기, 객체 만들기, 주체 없애기, 객체 없애기. 연산을 묶어 명령을 만들고, 조건(어떤 칸에 어떤 권한이 있는가)이 맞을 때 실행한다.
- HRU의 결론: 주어진 시작 상태에서 어떤 권한이 있으면 안 되는 칸에 들어갈 수 있는지는 일반적으로 판정할 수 없다. 그래서 실제 시스템은 제약을 둔 모델을 쓴다.
- Take-Grant는 권한을 화살표로 그린 그래프다. take는 남이 가진 권한을 가져오고, grant는 내가 가진 권한을 남에게 주고, create는 새 정점을 만들고, remove는 권한을 없앤다. (1976년 예일대 보고서는 규칙을 다섯으로 적었다. 교재는 보통 넷으로 센다. **불일치**)

출처(21장 전체): BLP https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/bell76.pdf , TCSEC 6.2절(위 dod85.pdf), 비바 https://www.cs.utexas.edu/~byoung/cs361/lecture21.pdf 와 https://www.cs.purdue.edu/homes/ninghui/courses/Spring22/handouts/W03_blp_mls.pdf (원본 보고서 MTR-3153은 열지 못함), 클락-윌슨 https://groups.csail.mit.edu/ana/Publications/PubPDFs/A%20Comparison%20of%20Commercial%20and%20Military%20Computer%20Security%20Policies.pdf , 만리장성 https://www.cs.purdue.edu/homes/ninghui/readings/AccessControl/brewer_nash_89.pdf , 격자 https://faculty.nps.edu/dedennin/publications/lattice76.pdf , 비간섭 https://www.cs.purdue.edu/homes/ninghui/readings/AccessControl/goguen_meseguer_82.pdf , HRU https://www.cs.unibo.it/babaoglu/courses/security/resources/documents/harrison-ruzzo-ullman.pdf , Take-Grant https://engineering.yale.edu/download_file/view/6622e134-811b-4ca5-aa78-e0fcb75e0338/431 (검색 결과의 발췌로 확인)

## 22장. 접근통제를 깨는 공격

### 22-1. 비밀번호를 알아내는 공격

| 공격 | 어떻게 | 로그에 보이는 모양 | 막는 법 |
|---|---|---|---|
| 무차별 대입(brute force) | 가능한 값을 모두 넣는다 | 한 계정에 실패가 쏟아진다 | 계정 잠금, 시도 간격 늘리기, 긴 비밀번호 |
| 사전 공격(dictionary) | 흔한 낱말과 유출된 비밀번호 목록을 넣는다 | 위와 같다 | 흔한 비밀번호 거절 |
| 비밀번호 스프레이 | **비밀번호 하나**를 **많은 계정**에 넣는다 | 계정마다 실패가 한두 번이라 **계정 잠금에 걸리지 않는다** | 여러 계정의 실패를 모아 보기, 다중 인증 |
| 크리덴셜 스터핑 | 다른 곳에서 샌 **아이디와 비밀번호 짝**을 그대로 넣는다 | 성공률이 낮지만 성공한 로그인이 섞인다 | 다중 인증, 유출 목록과 견주기, 비밀번호를 돌려쓰지 않기 |
| 해시 크래킹(오프라인) | 훔친 해시를 자기 컴퓨터에서 맞혀 본다 | **로그에 남지 않는다** | 솔트, 느린 해시, 해시 파일 보호 |
| 레인보우 테이블 | 미리 계산해 둔 해시 표에서 찾는다 | 남지 않는다 | **솔트**(같은 비밀번호도 해시가 달라져 표가 쓸모없어진다) |

- **온라인과 오프라인의 차이**: 계정 잠금은 온라인 공격만 막는다. 해시가 새면 잠금은 아무 소용이 없고 해시의 느림과 비밀번호의 길이만 남는다.
- 출처: MITRE ATT&CK T1110과 하위 기법(.001 추측, .002 크래킹, .003 스프레이, .004 스터핑) https://attack.mitre.org/techniques/T1110/ , 솔트와 사전 공격은 RFC 4949

### 22-2. 사회공학

| 말 | 뜻 | 핵심 차이 |
|---|---|---|
| 피싱 | 믿을 만한 곳인 척 메일이나 가짜 사이트로 정보를 빼낸다 | 사용자가 **속아서 들어간다** |
| 파밍 | DNS나 hosts 파일을 바꿔 **진짜 주소를 쳐도** 가짜 사이트로 보낸다 | 주소창이 맞아도 당한다 |
| 스미싱 | SMS와 피싱을 합친 말. 악성 앱 주소를 넣은 문자를 보낸다 | 문자, 앱 설치 |
| 큐싱 | QR 코드에 악성 앱이나 피싱 사이트의 주소를 넣는다 | QR 코드 |
| 비싱 | 전화로 속인다. 원격 제어 앱을 깔게 하기도 한다 | 목소리 |

- 스미싱과 큐싱의 뜻은 KISA 보호나라의 설명이다. (https://boho.or.kr/kr/bbs/view.do?bbsId=B0000030&menuNo=205027&nttId=70081 , https://www.boho.or.kr/kr/searchList.do?menuNo=205036&searchRange=keyword&searchTerm=%ED%81%90%EC%8B%B1 )
- 피싱과 파밍의 뜻은 NIST 용어집에서 확인했다. 피싱은 믿을 만한 곳인 척해 민감한 정보를 얻어 내려는 시도이고, 파밍은 **기술적인 방법으로** 사용자를 가짜 사이트로 돌리는 것이다. DNS 같은 기반 서비스나 사용자의 단말을 망가뜨려서 한다. 원리는 70장(DNS)과 맞춘다. (https://csrc.nist.gov/glossary/term/phishing , https://csrc.nist.gov/glossary/term/pharming )
- 신고와 상담: 국번 없이 118.

### 22-3. 은닉 채널과 방사 정보

| | 저장 은닉 채널 | 시간 은닉 채널 |
|---|---|---|
| 어떻게 | 한쪽이 함께 쓰는 저장 자리(디스크 공간, 파일의 잠금 여부)를 바꾸고 다른 쪽이 읽는다 | 한쪽이 CPU 같은 자원의 사용을 조절해 다른 쪽이 느끼는 **응답 시간**으로 신호를 준다 |

- 은닉 채널의 뜻: 보안 정책을 어기는 방식으로 프로세스가 정보를 옮기는 통로. 접근통제 규칙은 어기지 않았는데 정보가 샌다. (TCSEC 용어집. TCSEC는 B2부터 저장 채널을, B3부터 두 가지를 모두 찾게 했다. 80장과 맞춘다. https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/dod85.pdf )
- 방사(emanation): 기기에서 나오는 전자기파나 소리로 정보가 새는 것. 이를 막는 기술과 연구를 부르는 이름이 TEMPEST다. 막는 법은 차폐, 거리 두기, 잡음 섞기. (RFC 4949의 emanation, TEMPEST, https://www.rfc-editor.org/rfc/rfc4949.txt )

### 22-4. 권한 상승과 권한 누적

- **수직 상승**: 낮은 권한이 관리자 권한을 얻는다(취약한 SUID 프로그램, 잘못 준 sudo). **수평 상승**: 같은 등급의 남의 자료를 본다(웹의 인가 결함. 67장).
- **권한 누적(privilege creep, authorization creep)**: 자리를 옮길 때마다 새 권한은 받고 옛 권한은 그대로 남는 것. 공격이 아니라 관리의 구멍이다. 막는 법은 옮기거나 그만둘 때 곧바로 거두고, 정기적으로 권한을 다시 확인하는 것이다. 기반시설 점검 A-25(담당자 해제 때 권한 회수), A-42(권한의 적정성 검토), 안전성 확보조치 기준 5조 2항이 이것을 요구한다. NIST SP 800-53 5판에서는 **PS-5(인사 이동)**가 자리를 옮길 때 권한이 아직 필요한지 다시 확인하게 하고, **AC-6(7)**이 권한을 정기적으로 검토하게 한다. (https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-53r5.pdf )
- 대책을 한 줄로: 최소 권한, 직무 분리, 정기 검토, 실패 기록 보기, 다중 인증.

## 23장. 운영체제가 하는 일

### 23-1. 두 모드와 보호 링

- CPU는 권한이 다른 상태로 돈다. 보통 프로그램은 **사용자 모드**, 커널은 **커널 모드**다. 사용자 모드에서는 입출력처럼 위험한 명령을 직접 못 쓰고 **시스템 호출**로 커널에 부탁한다.
- x86의 보호 링은 0부터 3까지 넷이고 **0이 가장 세다.** 지금 운영체제는 커널에 링 0, 응용 프로그램에 링 3만 쓴다. 커널 문서도 사건 처리를 "ring 3에서 ring 0으로" 넘어가는 일로 적는다. (https://docs.kernel.org/arch/x86/x86_64/fred.html )
- 링 1과 2는 거의 쓰지 않는다. 하이퍼바이저를 "링 -1"이라고 부르는 것은 비유다(미확인, 공식 용어가 아님).
- 출처: 시스템 호출과 두 모드는 https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-mechanisms.pdf

### 23-2. 프로세스의 상태

| 상태 | 뜻 |
|---|---|
| 실행(running) | CPU를 쓰고 있다 |
| 준비(ready) | 언제든 돌 수 있는데 차례를 기다린다 |
| 대기(blocked, waiting) | 입출력 같은 사건이 끝나기를 기다린다. 끝나면 **준비**로 간다(바로 실행이 아니다) |

- 상태 변화의 이름: 준비 → 실행은 디스패치, 실행 → 준비는 시간 할당이 끝남(타이머 인터럽트), 실행 → 대기는 블록, 대기 → 준비는 깨움(wake up).
- 교재는 여기에 생성(new)과 종료(terminated)를 더해 다섯으로 그리기도 한다.
- 리눅스의 `ps`가 보이는 글자(실기에서 읽을 수 있어야 한다): R 실행 중이거나 준비, S 깨울 수 있는 잠, D 깨울 수 없는 잠(보통 입출력), T 멈춤, **Z 좀비**(끝났지만 부모가 거두지 않음). (ps(1), https://man7.org/linux/man-pages/man1/ps.1.html )
- 스레드: 한 프로세스 안에서 코드, 데이터, 힙, 연 파일을 함께 쓰고 **스택과 레지스터만 따로** 갖는다.
- 출처: https://pages.cs.wisc.edu/~remzi/OSTEP/cpu-intro.pdf

### 23-3. 교착상태의 네 조건

| 조건 | 뜻 | 이것을 깨는 예방법 |
|---|---|---|
| 상호 배제(mutual exclusion) | 자원을 한 번에 하나만 쓴다 | 함께 쓸 수 있게 만든다(어렵다) |
| 점유와 대기(hold and wait) | 가진 것을 놓지 않고 다른 것을 기다린다 | 필요한 것을 한꺼번에 받는다 |
| 비선점(no preemption) | 남의 것을 빼앗을 수 없다 | 못 얻으면 가진 것을 내놓는다 |
| 환형 대기(circular wait) | 서로가 서로를 기다리는 고리가 있다 | 자원에 번호를 매겨 순서대로만 얻는다(가장 많이 쓴다) |

- **넷이 모두 있어야** 교착상태가 생긴다. 하나만 깨면 막는다(예방).
- 대처 방법: 예방(조건을 깬다), 회피(안전한 상태인지 보고 나눠 준다. 은행원 알고리즘), 탐지와 복구, 무시.
- 출처: https://pages.cs.wisc.edu/~remzi/OSTEP/threads-bugs.pdf

### 23-4. 가상 메모리

- 프로세스마다 자기만의 주소 공간을 준다. 실제 메모리보다 큰 공간을 쓸 수 있고, **서로의 메모리를 못 본다**(보안에서 중요한 쪽).
- 페이징은 같은 크기의 조각(페이지)으로, 세그먼테이션은 뜻에 따라 다른 크기로 나눈다. 페이징은 내부 단편화, 세그먼테이션은 외부 단편화가 문제다.
- 페이지 폴트: 찾는 페이지가 메모리에 없을 때 커널이 디스크에서 가져온다. 잦으면 스래싱이 된다.
- 페이지마다 읽기, 쓰기, 실행 권한을 따로 둔다. 35장의 실행 금지(NX)가 이것을 쓴다.
- 출처: https://pages.cs.wisc.edu/~remzi/OSTEP/vm-beyondphys.pdf

## 24장. 보안 운영체제와 TPM

### 24-1. 참조 모니터, 보안 커널, TCB

| 말 | 뜻 | 관계 |
|---|---|---|
| 참조 모니터(reference monitor) | 주체가 객체에 하는 **모든 접근을 가운데서 검사**하는 추상 기계 | **개념** |
| 보안 커널(security kernel) | 참조 모니터를 실제로 만든 하드웨어, 펌웨어, 소프트웨어 | **구현** |
| TCB(신뢰 컴퓨팅 기반) | 보안 정책을 지키는 보호 장치 **전체**(하드웨어, 펌웨어, 소프트웨어) | 보안 커널을 **품는다** |

- **참조 모니터의 세 조건**(1972년 앤더슨 보고서, TCSEC 6.1절)
  1. 부정하게 고칠 수 없어야 한다(tamperproof)
  2. 항상 불려야 한다(always invoked, 우회 불가)
  3. 분석하고 시험해 완전함을 확인할 수 있을 만큼 **작아야** 한다
- 신뢰 경로(trusted path): 사용자가 TCB와 직접 통하는 길. 가짜 로그인 화면이 흉내 내지 못한다. 윈도우의 Ctrl+Alt+Del이 그 예다.
- 출처: https://csrc.nist.gov/files/pubs/conference/1998/10/08/proceedings-of-the-21st-nissc-1998/final/docs/early-cs-papers/dod85.pdf

### 24-2. 보안 운영체제의 기능

교재가 드는 목록이다. 뜻은 TCSEC의 용어집에 맞춰 적었다.

| 기능 | 뜻 |
|---|---|
| 강제적, 임의적 접근통제 | 20장 |
| 객체 재사용 보호 | 메모리와 디스크 조각을 다른 주체에게 다시 줄 때 앞 사람의 자료가 남지 않게 한다 |
| 완전한 조정(complete mediation) | 모든 접근을 검사한다 |
| 신뢰 경로 | 위와 같다 |
| 감사와 감사 기록 축소 | 보안과 관련된 일을 기록하고, 많은 기록에서 볼 것만 추린다 |

- **떼어 놓는 네 가지 방법**: 물리적(장비를 따로), 시간적(때를 나눠), 암호적(보여도 못 읽게), 논리적(서로 못 보게. 커널이 맡는다) 분리. 러시비와 랜들이 1983년 논문에서 이 넷을 이름 붙였고, 당시의 보안 시스템은 대개 논리적 분리 하나에만 기댄다고 적었다. (https://www.csl.sri.com/~rushby/papers/rushby-randell-sp83.pdf )

### 24-3. SELinux

- 리눅스 커널의 강제적 접근통제다. 타입 강제(Type Enforcement), RBAC, 다등급 보안(MLS)을 함께 지원한다. MLS 정책은 벨-라파둘라 모델을 따른다.

| 모드 | 막는가 | 기록하는가 |
|---|---|---|
| **enforcing** | 막는다 | 한다 |
| **permissive** | **막지 않는다** | **한다**(무엇이 막혔을지 미리 본다) |
| **disabled** | 막지 않는다 | 안 한다 |

- 확인과 전환: `getenforce`, `sestatus`, `setenforce 0`(permissive), `setenforce 1`(enforcing). `setenforce`는 다시 켜면 풀린다. 계속 두려면 **/etc/selinux/config**의 `SELINUX=`를 바꾼다. disabled는 `setenforce`로 바꿀 수 없다.
- 정책 종류: `SELINUXTYPE=targeted`(정해진 서비스만 가둔다. 기본), `mls`.
- **문맥(context)의 모양**: `사용자:역할:타입:등급`. 예: `system_u:object_r:httpd_sys_content_t:s0`. 실제 판정은 거의 **타입**으로 한다. `ls -Z`, `ps -Z`, `id -Z`로 본다.
- **교재와 다른 것**: 설정 파일에 `SELINUX=disabled`를 적는 방법은 **폐기 예정**이고 커널에 따라 완전히 꺼지지 않는다. 정말 끄려면 부팅할 때 커널 인자 `selinux=0`을 준다. RHEL 9부터는 설정 파일로만 끄면 SELinux가 켜진 채 정책 없이 뜬다. (https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/considerations_in_adopting_rhel_9/index )
- 출처: https://man7.org/linux/man-pages/man8/selinux.8.html , https://man7.org/linux/man-pages/man5/selinux_config.5.html

### 24-4. TPM 2.0

- 지금 판: TCG의 TPM 2.0 라이브러리 규격 **Version 185(2026-03)**. ISO/IEC 11889:2015는 옛 판(1.16)을 국제 표준으로 만든 것이다. (https://trustedcomputinggroup.org/resource/tpm-library-specification/ )

| 기능 | 뜻 |
|---|---|
| 키 만들기와 보관 | 개인키가 칩 밖으로 풀린 채 나오지 않는다. 바깥에는 칩의 키로 감싸서(wrapping, binding) 둔다 |
| 봉인(sealing) | **지금 PCR 값이 그때와 같을 때만** 풀리게 묶는다 |
| 무결성 측정과 저장 | 부팅할 때 실행되는 것들의 해시를 PCR에 쌓는다 |
| 원격 증명(attestation) | PCR 값에 서명해 바깥 서버에 기기의 상태를 증명한다 |
| 난수 발생 | 하드웨어 난수 |
| 추측 막기(anti-hammering) | PIN을 여러 번 틀리면 잠근다 |

- **바인딩과 실링의 차이**: 바인딩은 "이 칩이면" 풀리고, 실링은 "이 칩이면서 **상태가 같으면**" 풀린다.
- **PCR**: 보통 **24개**다. 값을 덮어쓸 수 없고 **확장(extend)**만 된다. 새 값 = 해시(옛 값 이어 붙이기 새 측정값). 그래서 순서까지 같아야 같은 값이 나온다.

| PCR | 무엇을 재나 |
|---|---|
| 0 | 펌웨어 코드 |
| 1 | 펌웨어 설정 |
| 2, 3 | 꽂아 쓰는 장치의 코드와 자료 |
| 4 | 부트로더 |
| 5 | 파티션 표 |
| **7** | **보안 부팅의 상태** |
| 8~15 | 운영체제가 쓴다(리눅스는 9에 커널과 initrd, 10에 IMA) |

- 출처: https://uapi-group.org/specifications/specs/linux_tpm_pcr_registry/ , https://learn.microsoft.com/en-us/windows/security/hardware-security/tpm/tpm-fundamentals , 확장 식과 24개는 https://learn.microsoft.com/en-us/windows/security/hardware-security/tpm/switch-pcr-banks-on-tpm-2-0-devices

### 24-5. 보안 부팅, 신뢰 부팅, 측정 부팅

| | 무엇을 하나 | 어긋나면 | 필요한 것 |
|---|---|---|---|
| 보안 부팅(Secure Boot) | UEFI 펌웨어가 부트로더의 **서명**을 확인한다 | **멈춘다** | UEFI |
| 신뢰 부팅(Trusted Boot) | 부트로더가 커널을, 커널이 드라이버와 시작 파일을 이어서 확인한다 | 그 부품을 싣지 않는다 | 윈도우의 이름 |
| 측정 부팅(Measured Boot) | 단계마다 해시를 재서 **TPM의 PCR에 적기만** 한다 | **멈추지 않는다.** 나중에 서버가 보고 판단한다 | TPM |

- 한 줄로: **보안 부팅은 막고, 측정 부팅은 적는다.** "신뢰 부팅"이라는 말은 자료마다 가리키는 것이 다르다. 마이크로소프트는 위의 표처럼 쓰고, TPM으로 재는 것(측정 부팅)까지 묶어 부르는 자료도 있다(뒤의 말은 추론). 문제에서는 **"서명을 확인하고 막는다"인지 "해시를 재서 TPM에 적는다"인지**를 보고 고른다.
- ELAM: 다른 드라이버보다 먼저 올라오는 백신 드라이버.
- **2026년에 일어난 일**: 2011년에 만든 보안 부팅 인증서들이 만료됐다(KEK CA 2011은 2026-06-24, UEFI CA 2011은 06-27, 윈도우 부트로더용 PCA 2011은 **10-19**). 2023년 인증서로 바꾸지 않은 기기도 켜지기는 하지만 앞으로 부팅 초기 단계의 보안 업데이트를 받지 못한다. (https://support.microsoft.com/en-us/topic/windows-secure-boot-certificate-expiration-and-ca-updates-7ff40d33-95dc-4c3c-8725-a9b95457578e )
- 출처: https://learn.microsoft.com/en-us/windows/security/operating-system-security/system-security/trusted-boot , https://learn.microsoft.com/en-us/windows/security/operating-system-security/system-security/secure-the-windows-10-boot-process

## 27장. 윈도우의 구조와 로그인

### 27-1. 지금 지원되는 서버 판 (2026-12-22)

| 판 | 나온 때 | 일반 지원 끝 | 연장 지원 끝 | 지금 |
|---|---|---|---|---|
| Windows Server 2025 | 2024-11-01 | 2029-11-13 | 2034-11-14 | 지금의 장기 지원판 |
| Windows Server 2022 | 2021-08-18 | 2026-10-13 | 2031-10-14 | 연장 지원 중 |
| Windows Server 2019 | 2018-11-13 | 2024-01-09 | 2029-01-09 | 연장 지원 중 |
| **Windows Server 2016** | 2016-10-15 | 2022-01-11 | **2027-01-12** | **곧 끝난다.** 돈을 내는 연장 보안 업데이트(ESU)는 2030-01-08까지 |
| Windows Server 2012, 2012 R2 | 2013-11-25(R2) | 2018-10-09 | 2023-10-10 | 끝남. **ESU도 2026-10-13에 끝났다** |
| Windows 10 | 2015-07-29 | | 2025-10-14 | 끝남 |

- **Windows Server 2028**이 시험판으로 나와 있다. 이 판에서 SMBv1, WINS, WMIC가 빠진다고 예고돼 있다(시험판이라 바뀔 수 있다).
- 기반시설 가이드(2026)의 윈도우 점검 대상은 NT부터 **2022까지**다. 2025는 아직 적혀 있지 않다.
- 출처: https://learn.microsoft.com/en-us/windows/release-health/windows-server-release-info , https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2016 (같은 꼴의 주소로 다른 판), https://learn.microsoft.com/en-us/windows-server/get-started/removed-deprecated-features-windows-server

### 27-2. 부팅 순서

1. 펌웨어가 자기 점검을 하고 부팅 장치를 찾는다(BIOS는 MBR을 읽고, UEFI는 EFI 프로그램을 바로 부른다)
2. **Windows Boot Manager**(bootmgr. UEFI는 bootmgfw.efi)
3. **Windows OS Loader**(winload.exe 또는 winload.efi)
4. **커널**(ntoskrnl.exe). SYSTEM 하이브와 BOOT_START 드라이버를 읽는다
5. 세션 관리자 **smss.exe**가 세션을 만들고 나머지를 시작한다. 이어 wininit, winlogon, services, lsass가 뜬다

- 옛 교재의 NTLDR, NTDETECT.COM, boot.ini는 XP와 2003까지다. 비스타와 2008부터 bootmgr와 BCD로 바뀌었다.
- 출처: https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/windows-boot-issues-troubleshooting

### 27-3. 레지스트리

| 루트 키 | 든 것 | 실체 |
|---|---|---|
| HKEY_CLASSES_ROOT(HKCR) | 확장자와 프로그램의 연결, COM | HKLM과 HKCU의 Software\Classes를 합친 것 |
| HKEY_CURRENT_USER(HKCU) | **지금 로그인한 사용자**의 설정 | HKU 아래 그 사용자 SID의 별명 |
| HKEY_LOCAL_MACHINE(HKLM) | **컴퓨터 전체**의 하드웨어와 소프트웨어 설정 | 하이브 파일 |
| HKEY_USERS(HKU) | 불러온 모든 사용자의 설정 | 하이브 파일 |
| HKEY_CURRENT_CONFIG(HKCC) | 지금의 하드웨어 프로필 | HKLM\System\CurrentControlSet\Hardware Profiles\Current의 별명 |

- **실제로 저장되는 것은 HKLM과 HKU**이고 나머지는 별명이다.
- 하이브 파일의 위치: **%SystemRoot%\System32\config**의 `SAM`, `SECURITY`, `SOFTWARE`, `SYSTEM`, `DEFAULT`(확장자 없음). 사용자 것은 사용자 폴더의 **NTUSER.DAT**. (HKLM\HARDWARE는 켤 때마다 만들어지고 파일이 없다)
- **자동 실행 키**(악성코드가 다시 켜져도 살아남으려고 노린다)

| 키 | 언제 |
|---|---|
| `HKLM\Software\Microsoft\Windows\CurrentVersion\Run` | 누구든 로그인할 때마다 |
| `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` | 그 사용자가 로그인할 때마다 |
| `…\RunOnce`(둘 다 있음) | 한 번 실행하고 지워진다. HKLM 쪽은 관리자 그룹이 로그인할 때 |

  안전 모드에서는 무시된다. 값 이름 앞에 `*`를 붙인 RunOnce는 안전 모드에서도 돈다. 서비스는 `HKLM\SYSTEM\CurrentControlSet\Services`, 자동 로그인은 `HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon`을 본다.
- 출처: https://learn.microsoft.com/en-us/windows/win32/sysinfo/registry-hives , https://learn.microsoft.com/en-us/windows/win32/sysinfo/predefined-keys , https://learn.microsoft.com/en-us/windows/win32/setupapi/run-and-runonce-registry-keys

### 27-4. LSA, SAM, SRM

| | 뜻 | 하는 일 |
|---|---|---|
| **LSA**(로컬 보안 기관. lsass.exe) | 사용자 모드의 보호된 프로세스 | 로그인을 확인하고, 로컬 보안 정책을 관리하고, **접근 토큰**을 만들고, 감사 메시지를 만든다 |
| **SAM**(보안 계정 관리자) | 로컬 계정과 비밀번호 해시의 데이터베이스 | 계정을 보관하고 견준다. 도메인 계정은 도메인 컨트롤러의 **NTDS.dit**에 있다 |
| **SRM**(보안 참조 모니터) | **커널 모드** | 토큰과 객체의 접근 목록을 견줘 **접근을 허락하거나 막고**, 감사를 요청한다 |

- 한 줄로: **SAM은 보관하고, LSA는 확인하고, SRM은 막는다.** 24장의 참조 모니터를 실제로 만든 것이 SRM이다.
- 로그인 흐름: Winlogon과 로그인 화면이 입력을 받는다 → LSA에 넘긴다 → 로컬 계정이면 SAM, 도메인 계정이면 커버로스로 도메인 컨트롤러에 묻는다 → 맞으면 LSA가 SID와 권한이 든 토큰을 만든다 → 그 뒤의 접근은 SRM이 토큰으로 판정한다.
- 출처: https://learn.microsoft.com/en-us/windows-server/security/windows-authentication/credentials-processes-in-windows-authentication , https://learn.microsoft.com/en-us/windows-hardware/drivers/kernel/windows-kernel-mode-security-reference-monitor

### 27-5. SID

`S-1-5-21-1004336348-1177238915-682003330-500`을 끊어 읽는다.

| 조각 | 뜻 |
|---|---|
| S | SID라는 표시 |
| 1 | 개정 번호 |
| 5 | 발급 기관(5 = NT Authority. 1 = World) |
| 21-…-682003330 | 컴퓨터나 도메인을 가리키는 값 |
| **500** | **RID**(그 안에서의 번호) |

| RID 또는 SID | 누구 |
|---|---|
| **500** | Administrator. **이름을 바꿔도 RID는 그대로다** |
| **501** | Guest |
| **502** | krbtgt(도메인 컨트롤러에만 있음) |
| 512, 513 | Domain Admins, Domain Users |
| **1000부터** | 사람이 만든 계정 |
| S-1-1-0 | Everyone |
| S-1-5-7 | 익명 로그온 |
| S-1-5-11 | 인증된 사용자 |
| **S-1-5-18**, 19, 20 | SYSTEM(LocalSystem), LocalService, NetworkService |
| S-1-5-32-**544**, 545, 546, 547, 551, 555 | Administrators, Users, Guests, Power Users, Backup Operators, Remote Desktop Users |

- 윈도우는 RID를 **1000부터** 나눠 주고, 1000보다 작은 값은 특별한 계정의 몫으로 남겨 둔다.
- 출처: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers , 1000부터라는 근거는 https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-azod/ecc7dfba-77e1-4e03-ab99-114b349c7164

### 27-6. LM, NTLM, NTLMv2, 커버로스

| | 저장하는 해시 | 응답을 만드는 법 | 지금 |
|---|---|---|---|
| LM | 비밀번호를 **대문자로 바꾸고 14자까지, 7자씩 둘로 쪼개** DES로 만든다. 그래서 금방 깨진다 | DES | 없어짐 |
| NTLMv1 | 비밀번호(유니코드)의 **MD4** | DES | **Windows 11 24H2와 Server 2025에서 없앰** |
| NTLMv2 | 위와 같은 MD4 | 사용자 이름과 도메인, 서버와 클라이언트의 난수를 넣은 **HMAC-MD5** | 동작하지만 폐기 예정 |
| 커버로스 5 | 비밀번호에서 만든 키 | 티켓(19장) | **도메인의 기본** |

- NTLM은 솔트가 없다. 그래서 같은 비밀번호는 해시도 같고, 훔친 해시를 풀지 않고 그대로 쓰는 공격(pass-the-hash)이 된다.
- 커버로스를 쓰지 못할 때(IP 주소로 접속, 로컬 계정, 도메인 컨트롤러에 닿지 않음) NTLM으로 떨어진다.
- **마이크로소프트의 NTLM 폐기가 어디까지 왔나**

| 때 | 무엇 |
|---|---|
| 2024 | NTLM 계열 전체가 폐기 예정 목록에 오름. NTLMv1은 Windows 11 24H2와 Server 2025에서 제거 |
| 2026-01-29 | 세 단계 계획 발표: ① 감사 강화(이미 됨) ② 커버로스를 못 쓰던 자리를 메움(IAKerb, 로컬 KDC) ③ **다음 주요 판에서 네트워크 NTLM을 기본으로 끔** |
| 2026-10-13 | NTLMv1에서 나온 자격 증명을 자동 로그인에 쓰는 것을 **기본으로 막음**(BlockNtlmv1SSO의 기본이 감사에서 차단으로) |
| 2026-11-10 | 클라이언트가 모든 연결에서 NTLM 서명을 제안하기 시작 |
| **2027-05(예정)** | **서버가 NTLM 서명을 기본으로 요구** |
| 다음 주요 판(때는 정해지지 않음) | NTLM이 기본으로 꺼짐. 관리자가 정책으로 다시 켤 수는 있음. 지금 쓰는 Server 2019, 2022, 2025와 Windows 10, 11은 계속 지원 |

- 커버로스의 RC4도 정리됐다. 2026-04-14부터 도메인 컨트롤러가 기본으로 AES만 쓰고, 2026-07부터 되돌리는 설정이 없어졌다.
- LAN Manager 인증 수준의 값과 뜻은 K-1-3.
- 출처: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/464551a8-9fc4-428e-b3d3-bc5bfb2e73a5 , https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-nlmp/5e550938-91d4-459f-b67d-75d70009e3f3 , https://techcommunity.microsoft.com/blog/windows-itpro-blog/advancing-windows-security-disabling-ntlm-by-default/4489526 , https://techcommunity.microsoft.com/blog/windows-itpro-blog/retiring-ntlm-frequently-asked-questions/4550522 , https://support.microsoft.com/en-us/servicing/os/windows/docs/2025/08/upcoming-changes-to-ntlmv1-in-windows-11-version-24h2-and-windows-server-2025 , https://support.microsoft.com/en-gb/servicing/os/windows/docs/2026/11/kb5135557-ntlm-signing-security-improvements , RC4는 https://support.microsoft.com/en-us/topic/how-to-manage-kerberos-kdc-usage-of-rc4-for-service-account-ticket-issuance-changes-related-to-cve-2026-20833-1ebcda33-720a-4da8-93c1-b0496e1910dc

### 27-7. 기본 그룹

| 그룹 | 권한 | 점검할 것 |
|---|---|---|
| Administrators | 모든 권한. 도메인에 들어가면 Domain Admins도 여기 들어온다 | 최소한만(W-06) |
| Users | 일반 사용자. 처음에는 인증된 사용자가 구성원 | |
| Guests | 손님. Guest 계정은 꺼 둔다(W-02) | |
| Power Users | 옛 판과의 호환용. 지금은 구성원이 없다 | |
| Backup Operators | **파일 권한과 상관없이 모든 파일을 백업하고 되돌릴 수 있다** | 구성원을 확인한다 |
| Remote Desktop Users | 원격 데스크톱 접속 | W-14 |
| Event Log Readers | 이벤트 로그 읽기 | |

- 출처: https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups , 점검할 것은 기반시설 가이드(34-1)

## 28장. 윈도우 서버 점검

### 28-1. NTFS 권한과 공유 권한

- 공유 권한은 **네트워크로 들어올 때만**, NTFS 권한은 **로컬과 네트워크 모두**에서 본다.
- 겹칠 때의 규칙
  1. 한 사용자가 여러 그룹에 있으면 같은 종류의 허용은 **더해진다**
  2. **거부가 허용보다 앞선다.** 다만 그 파일에 **직접 준 허용은 물려받은 거부보다 앞선다**(명시적 거부 → 명시적 허용 → 물려받은 거부 → 물려받은 허용 순서로 본다)
  3. 네트워크로 들어오면 공유 권한과 NTFS 권한을 따로 셈한 뒤 **더 좁은 쪽**을 쓴다
- 예: 공유 권한이 Everyone 읽기, NTFS 권한이 수정이면 네트워크에서는 읽기만, 그 서버에 앉아서는 수정까지 된다.
- 옮기기와 복사: 같은 볼륨 안에서 **옮기면 권한이 따라가고**, 복사하거나 다른 볼륨으로 옮기면 새 자리의 권한을 물려받는다(만들 때와 복사할 때는 부모에게서 물려받는 것이 기본이고, **같은 볼륨 안의 이동만 예외**다). 권한을 지키며 복사하려면 `xcopy /O /X`나 `robocopy`를 쓴다. (https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-security/permissions-on-copying-moving-files )
- 출처: https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754178(v=ws.11) , https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl

### 28-2. 관리 공유와 널 세션

| 공유 | 쓰임 | 지울 수 있나 |
|---|---|---|
| C$, D$ | 드라이브 전체 | 있다. 재부팅하면 되살아나므로 레지스트리까지 바꾼다 |
| ADMIN$ | 원격 관리(윈도우 폴더) | 있다 |
| **IPC$** | 프로그램끼리 통하는 명명된 파이프 | **지울 수 없다.** 널 세션이 쓰던 자리다 |
| PRINT$, FAX$ | 프린터, 팩스 | |
| NETLOGON, SYSVOL | 도메인 컨트롤러 | 지우면 안 된다 |

- 기본 공유 막기: `HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters`의 **AutoShareServer**(서버) 또는 **AutoShareWks**(워크스테이션)를 REG_DWORD **0**. IPC$와 내가 만든 공유에는 듣지 않는다.
- **널 세션**: 아이디와 비밀번호 없이 IPC$에 붙어 계정과 공유의 목록을 캐던 방법.
  - 옛 설정: `HKLM\SYSTEM\CurrentControlSet\Control\Lsa`의 **RestrictAnonymous**를 1(NT, 2000). 2는 익명 접근을 아예 막는 값으로 2000에서 썼다
  - 지금 설정(보안 옵션): "네트워크 액세스: SAM 계정의 익명 열거 허용 안 함"(RestrictAnonymousSAM. **기본이 사용**), "SAM 계정**과 공유**의 익명 열거 허용 안 함"(RestrictAnonymous. **기본이 사용 안 함**이라 켜야 한다), "Everyone 사용 권한을 익명 사용자에게 적용"(EveryoneIncludesAnonymous. 기본이 사용 안 함)
- 점검 항목: W-17(기본 공유), W-51(익명 열거), W-07(Everyone), W-12(익명 SID 변환), W-20(NetBIOS 바인딩).
- 출처: https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/remove-administrative-shares , https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-access-do-not-allow-anonymous-enumeration-of-sam-accounts-and-shares , RestrictAnonymousSAM의 레지스트리 이름과 값 https://www.stigviewer.com/stigs/microsoft_windows_server_2022/2026-02-13/finding/V-254466

### 28-3. 계정 정책

| 정책 | 기반시설 가이드(2026) | 마이크로소프트의 보안 기준선 | 도메인의 기본값 |
|---|---|---|---|
| 최소 암호 길이 | 8자(W-09) | 문서는 8 이상을 적음. 기준선의 값은 확인하지 않음 | 7자 |
| 암호 복잡성 | 사용 | 사용 | 사용 |
| 최대 사용 기간 | **90일** | **기준선에서 뺐다**(덜 효과적이라고 봄) | 42일 |
| 최소 사용 기간 | 1일 | 1일 | 1일 |
| 최근 암호 기억 | **4개** | 24개 | 24개 |
| 계정 잠금 임계값 | **5회 이하**(W-04) | **10회** | 0(잠그지 않음) |
| 계정 잠금 기간 | **60분 이상**(W-08) | 확인하지 않음 | 정하지 않음 |
| 잠금 수를 되돌리는 시간 | 60분 이상 | 15분 | 정하지 않음 |

- **새로 설치한 컴퓨터는 다르다**: Windows 11 22H2부터, 또는 2022-10-11 업데이트가 든 상태로 처음 설치한 컴퓨터는 임계값, 기간, 되돌리는 시간이 모두 10으로 켜져 있다. 이미 쓰던 컴퓨터는 나중에 업데이트해도 켜지지 않는다(KB5020282).
- **최소 사용 기간을 1일로 두는 까닭**: 0이면 비밀번호를 연달아 바꿔 기억 개수를 채운 뒤 옛 비밀번호로 돌아갈 수 있다.
- 출처: 각 정책의 문서 https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-lockout-threshold 와 같은 폴더의 다른 정책, https://support.microsoft.com/en-us/topic/kb5020282-account-lockout-available-for-built-in-local-administrators-bce45c4d-f28d-43ad-b6fe-70156cb2dc00

### 28-4. 감사 정책

기반시설 가이드(W-40)의 권고

| 감사 정책 | 성공 | 실패 |
|---|---|---|
| 계정 관리 | | O |
| 계정 로그온 이벤트 | O | O |
| 권한 사용 | O | O |
| 디렉터리 서비스 액세스 | | O |
| 로그온 이벤트 | O | O |
| 정책 변경 | O | O |

- 옛 판(2021)의 권고와 다른지는 확인하지 못했다. 위 표는 2026년판의 값이다.
- **로그온 이벤트와 계정 로그온 이벤트의 차이**: "로그온"은 **접속한 그 컴퓨터**에 남는다(4624, 4625). "계정 로그온"은 **비밀번호를 확인해 준 컴퓨터**에 남는다(도메인이면 도메인 컨트롤러. 4768, 4769, 4776).
- 지금은 9가지 기본 정책보다 잘게 나눈 고급 감사 정책(`auditpol`)을 쓴다. 마이크로소프트는 보안 그룹 관리, 사용자 계정 관리, 프로세스 만들기, 보안 시스템 확장(서비스 설치)의 성공을 기준선에 넣었다. (https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/audit-policy-recommendations )

### 28-5. EFS와 BitLocker

| | EFS | BitLocker |
|---|---|---|
| 잠그는 단위 | **파일과 폴더** | **볼륨(드라이브) 전체** |
| 파일 시스템 | NTFS에서만 | 운영체제 드라이브는 NTFS |
| 키 | **사용자마다** 다르다. 파일 키를 사용자의 공개키로 감싼다 | TPM, PIN, 시작 키(USB), 복구 키 |
| 막는 것 | **같은 컴퓨터를 쓰는 다른 사용자**가 파일을 여는 것 | **디스크나 노트북을 도둑맞는 것** |
| 켜진 뒤에는 | 다른 사용자는 여전히 못 연다 | 로그인한 사람에게는 다 풀려 있다 |
| 알고리즘 | 공개키와 대칭키를 함께 쓴다 | AES 128 또는 256비트. XTS 또는 CBC |

- BitLocker는 TPM 1.2 이상을 쓴다. TPM이 없으면 USB의 시작 키나 비밀번호로 쓸 수 있지만 부팅 무결성 확인은 못 한다.
- 이동식 드라이브용은 BitLocker To Go.
- **점검 항목에서 달라진 것**: 2021년판의 "디스크볼륨 암호화 설정"(W-45, 상)이 2026년판에서 빠졌다.
- 출처: https://learn.microsoft.com/en-us/windows/win32/fileio/file-encryption , https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/

### 28-6. 서비스, 패치, 방화벽

- 끌 서비스의 예(가이드 W-18의 목록에서): Alerter, Clipbook, Computer Browser, 고정 IP를 쓰는 서버의 DHCP Client, 도메인이 없는 서버의 Distributed Link Tracking. 원격 레지스트리는 W-44, 텔넷은 W-34에서 따로 본다. 서비스의 시작 유형은 자동, 수동, 사용 안 함이다.
- 방화벽은 새로 들어온 항목이다(W-64). 끄지 않고 규칙으로 연다.
- 도메인의 시각 차이도 새 항목이다(W-63, 5분 이하. 19-2).
- 점검 항목 전체는 34-3, 원격 데스크톱과 로그 크기 같은 설정값은 K-1.
- 출처: 기반시설 가이드 W-18, W-34, W-44, W-63, W-64(34-1)

## 29장. 유닉스와 리눅스의 뼈대

### 29-1. 구성과 아이노드

- 커널(하드웨어와 프로세스 관리), 셸(명령 해석기), 파일 시스템의 셋으로 나눈다.
- **아이노드에 든 것**: 장치 번호, 아이노드 번호, 파일 종류와 권한, 링크 수, 소유자 UID, 그룹 GID, 파일 크기, 블록 크기와 블록 수, 시각들, 자료 블록의 위치.
- **아이노드에 없는 것: 파일 이름.** 이름은 디렉터리에 "이름과 아이노드 번호"의 짝으로 적혀 있다.

| 시각 | 바뀌는 때 | 찾는 법 |
|---|---|---|
| atime | 읽을 때 | `find -atime` |
| mtime | **내용**을 고칠 때 | `find -mtime` |
| ctime | **아이노드**(권한, 소유자, 링크 수)나 내용이 바뀔 때. **만든 시각이 아니다** | `find -ctime` |
| btime | 만든 때 | 파일 시스템이 지원할 때만 |

- 공격자는 `touch`로 atime과 mtime을 꾸밀 수 있지만 ctime은 그 순간으로 바뀐다. 그래서 침입 조사에서 ctime을 함께 본다.
- 출처: https://man7.org/linux/man-pages/man7/inode.7.html

### 29-2. 링크

| | 하드 링크 | 심볼릭 링크 |
|---|---|---|
| 정체 | 같은 아이노드를 가리키는 또 하나의 이름 | 경로를 적어 둔 **다른 파일**(아이노드가 따로) |
| 다른 파일 시스템 | 안 된다 | 된다 |
| 디렉터리 | 보통 안 된다 | 된다 |
| 원본을 지우면 | 자료가 남는다(링크 수가 0이 될 때 지워진다) | 끊어진 링크가 된다 |
| 만들기 | `ln 원본 새이름` | `ln -s 원본 새이름` |

- 출처: https://man7.org/linux/man-pages/man2/link.2.html , https://man7.org/linux/man-pages/man7/symlink.7.html

### 29-3. 디렉터리와 파일 종류

| 디렉터리 | 쓰임 |
|---|---|
| /bin, /sbin | 기본 명령과 관리 명령(요즘 배포판은 /usr/bin, /usr/sbin의 링크) |
| /etc | 설정 파일 |
| /dev | 장치 파일 |
| /proc | 커널과 프로세스의 정보(메모리 위의 가상 파일) |
| /sys | 장치와 커널 객체 |
| /var | 자주 바뀌는 것. **로그는 /var/log**, 예약 작업은 /var/spool/cron |
| /tmp | 임시 파일. 스티키 비트가 붙는다 |
| /home, /root | 사용자와 root의 홈 |
| /boot | 커널과 부트로더 |
| /usr, /opt | 프로그램 |

| `ls -l`의 첫 글자 | 종류 | 모드의 값(8진수) |
|---|---|---|
| - | 일반 파일 | 0100000 |
| d | 디렉터리 | 0040000 |
| l | 심볼릭 링크 | 0120000 |
| b | 블록 장치(디스크) | 0060000 |
| c | 문자 장치(단말) | 0020000 |
| p | 파이프(FIFO) | 0010000 |
| s | 소켓 | 0140000 |

- 출처: https://man7.org/linux/man-pages/man7/hier.7.html , https://man7.org/linux/man-pages/man7/inode.7.html

### 29-4. 부팅, 런레벨, systemd

| 런레벨 | 옛 뜻 | systemd 타깃 |
|---|---|---|
| 0 | 멈춤 | poweroff.target |
| 1 (S) | 단일 사용자(복구) | rescue.target |
| 2 | 여러 사용자, NFS 없음(레드햇 계열의 옛 뜻) | multi-user.target |
| **3** | **여러 사용자, 텍스트** | **multi-user.target** |
| 4 | 쓰지 않음 | multi-user.target |
| **5** | **그래픽** | **graphical.target** |
| 6 | 다시 시작 | reboot.target |

- 옛 방식: `/etc/inittab`의 `id:3:initdefault:`, `/etc/rc.d/rc3.d/S##이름`(시작)과 `K##이름`(종료). 지금: `systemctl get-default`, `systemctl set-default multi-user.target`.
- 확인: `runlevel`(앞의 값과 지금 값), `who -r`.
- **런레벨은 배포판마다 뜻이 조금씩 달랐다.** 데비안은 2~5가 모두 같았다(미확인). 위 표의 오른쪽 짝은 systemd의 공식 표다.
- 출처: https://man7.org/linux/man-pages/man8/runlevel.8.html

## 30장. 파일 권한과 특수 권한

### 30-1. 기본 권한

| | 파일 | 디렉터리 |
|---|---|---|
| r (4) | 내용 읽기 | 안에 든 **이름** 보기(`ls`) |
| w (2) | 내용 고치기 | 안의 파일 **만들기와 지우기**(x도 있어야 한다) |
| x (1) | 실행 | 들어가기(`cd`)와 그 아래 경로 지나가기 |

- 파일을 지울 수 있는지는 파일의 권한이 아니라 **그 파일이 든 디렉터리의 w와 x**가 정한다.
- 순서는 소유자(u), 그룹(g), 그 밖(o)이다. 맞는 칸 **하나만** 본다. 소유자의 권한이 그룹보다 좁으면 소유자는 좁은 대로다.
- 출처: https://man7.org/linux/man-pages/man7/path_resolution.7.html , https://man7.org/linux/man-pages/man2/unlink.2.html , https://man7.org/linux/man-pages/man1/chmod.1.html

### 30-2. umask 계산

- 새 파일은 **666**, 새 디렉터리는 **777**에서 시작해 umask에 켜진 비트를 끈다. 식은 `모드 & ~umask`다.

| umask | 새 파일 | 새 디렉터리 |
|---|---|---|
| 022 | 644 | 755 |
| 027 | 640 | 750 |
| 077 | 600 | 700 |
| 002 | 664 | 775 |
| **033** | **644** | 744 |
| 026 | 640 | 751 |

- **빼기가 아니라 비트 끄기다.** umask 033이면 666 - 033 = 633이 아니라 **644**다(6에는 실행 비트가 없으므로 3 가운데 2만 꺼진다). 시험에서 홀수 umask가 나오면 이것을 묻는 것이다.
- 기본 ACL이 있는 디렉터리에서는 umask를 쓰지 않고 기본 ACL을 물려받는다.
- 점검 기준: U-30은 **022 이상**. 설정 자리는 /etc/profile, /etc/login.defs의 `UMASK`, 솔라리스 /etc/default/login, AIX /etc/security/user.
- 출처: https://man7.org/linux/man-pages/man2/umask.2.html

### 30-3. 특수 권한

| | 8진수 | 표시 | 실행 파일에 | 디렉터리에 |
|---|---|---|---|---|
| **SUID** | **4000** | 소유자의 x 자리에 s | 실행하는 동안 **파일 소유자**의 권한으로 돈다(예: /usr/bin/passwd) | 뜻 없음(리눅스) |
| **SGID** | **2000** | 그룹의 x 자리에 s | **파일 그룹**의 권한으로 돈다 | 새로 만든 파일이 **디렉터리의 그룹**을 물려받는다 |
| **스티키 비트** | **1000** | 그 밖의 x 자리에 t | 지금은 뜻 없음 | 파일의 소유자, 디렉터리의 소유자, root만 지우거나 이름을 바꾼다(예: /tmp) |

- **대문자 S와 T**: 그 자리에 x가 없는데 특수 비트만 켜진 것이다. 실행 권한이 없으니 대개 잘못된 설정이다.
- 읽는 연습: `-rwsr-xr-x` = 4755, `-rwxr-sr-x` = 2755, `drwxrwxrwt` = 1777, `-rwSr--r--` = 4644, `drwxrws---` = 2770.
- 설정: `chmod 4755 파일` 또는 `chmod u+s 파일`, `chmod 1777 디렉터리` 또는 `chmod +t 디렉터리`. 지우기: `chmod u-s`, `chmod g-s`, `chmod o-t`. **스크립트 파일에 붙인 SUID와 SGID는 리눅스가 무시한다.** 실행 파일(이진)에만 듣는다. (https://man7.org/linux/man-pages/man2/execve.2.html )

### 30-4. 찾는 명령

| 찾는 것 | 명령 |
|---|---|
| SUID나 SGID가 붙은 root 소유 파일 | `find / -user root -type f \( -perm -4000 -o -perm -2000 \) -xdev -exec ls -al {} \;` |
| 모두가 쓸 수 있는 파일 | `find / -type f -perm -2 -exec ls -l {} \;` |
| 주인이 없는 파일 | `find / \( -nouser -o -nogroup \) -xdev -ls` |
| /dev의 가짜 장치 파일 | `find /dev -type f -exec ls -l {} \;` |

| `-perm`의 모양 | 뜻 |
|---|---|
| `-perm 4755` | 권한이 **정확히** 4755 |
| `-perm -4000` | 적은 비트가 **모두** 켜짐(다른 비트는 상관없음) |
| `-perm /6000` | 적은 비트 가운데 **하나라도** 켜짐 |
| `-perm +6000` | **지금은 안 된다.** 2005년에 폐기돼 `/`로 바뀌었다. 옛 교재에 남아 있다 |

- 출처: https://man7.org/linux/man-pages/man1/find.1.html , https://man7.org/linux/man-pages/man1/chmod.1.html , 첫 명령은 기반시설 가이드 U-23

### 30-5. 권한 점검 기준 (기반시설 가이드 2026)

| 파일 | 소유자 | 권한 | 항목 |
|---|---|---|---|
| /etc/passwd | root | 644 이하 | U-16 |
| /etc/shadow | root | **400 이하** | U-18 |
| /etc/hosts | root | **644 이하** | U-19 |
| /etc/(x)inetd.conf | root | 600 이하 | U-20 |
| /etc/(r)syslog.conf | root(또는 bin, sys) | 640 이하 | U-21 |
| /etc/services | root(또는 bin, sys) | 644 이하 | U-22 |
| hosts.equiv, .rhosts | root 또는 그 계정 | 600 이하, `+` 없음 | U-27 |
| /etc/hosts.lpd | root | 600 이하(없으면 더 좋다) | U-29 |
| crontab, at 명령 | root | 750 이하, SUID 제거 | U-37 |
| cron, at 관련 파일 | root | 640 이하 | U-37 |
| NFS 설정(/etc/exports) | root | 644 이하 | U-40 |
| /etc/sudoers | root | 640 | U-63 |
| /var/log의 로그 | root | 644 이하 | U-67 |

- "644 이하"는 **숫자가 작다는 뜻이 아니라 644보다 더 열려 있지 않다**는 뜻이다. 예를 들어 622는 숫자가 작지만 그 밖의 사용자가 쓸 수 있으므로 어긋난다(해석).
- 옛 판(2021)의 상세가이드는 /etc/hosts를 600으로 적었다고 알려져 있으나, 그 원문은 열지 못했다(**미확인**). 새 판은 644다.

### 30-6. 파일 속성과 ACL

- `chattr +i 파일`: root도 고치거나 지우지 못한다. `chattr +a 파일`: **덧붙이기만** 된다(로그 보호에 쓴다). `lsattr`로 본다. 풀려면 `-i`, `-a`.
- ACL: `getfacl`, `setfacl -m u:user1:rw 파일`, 지우기 `setfacl -x u:user1 파일`. `ls -l`의 권한 끝에 `+`가 붙으면 ACL이 있다. mask가 그룹과 이름 붙인 사용자의 권한 상한이 된다.
- 출처: https://man7.org/linux/man-pages/man1/chattr.1.html , https://man7.org/linux/man-pages/man5/acl.5.html

## 31장. 계정과 인증 설정

### 31-1. /etc/passwd, /etc/shadow, /etc/group

`root:x:0:0:root:/root:/bin/bash` (콜론으로 나눈 **7칸**)

| 칸 | 뜻 | 점검 |
|---|---|---|
| 1 | 로그인 이름 | |
| 2 | 비밀번호 자리. `x`면 shadow에 있다. **비어 있으면 비밀번호 없이 들어온다** | U-04 |
| 3 | UID. 0이면 root와 같은 권한 | root 말고 0이 있으면 안 된다(U-05), 겹치면 안 된다(U-10) |
| 4 | 기본 그룹의 GID | U-09 |
| 5 | 설명(GECOS) | |
| 6 | 홈 디렉터리 | 실제로 있는지(U-32) |
| 7 | 로그인 셸 | 로그인하지 않는 계정은 /bin/false나 /sbin/nologin(U-11) |

`user1:$6$salt$hash:20444:1:90:7:30::` (**9칸**)

| 칸 | 뜻 |
|---|---|
| 1 | 로그인 이름 |
| 2 | 해시. `!`로 시작하면 잠긴 것, `*`나 `!`만 있으면 비밀번호로는 못 들어온다(다른 방법으로는 들어올 수 있다) |
| 3 | 마지막으로 바꾼 날(**1970-01-01부터의 날수**). 0이면 다음 로그인 때 꼭 바꾼다 |
| 4 | 최소 사용 기간 |
| 5 | 최대 사용 기간 |
| 6 | 만료 며칠 전부터 경고하나 |
| 7 | 만료된 뒤 며칠까지 봐주나(비활성) |
| 8 | **계정** 만료일(1970-01-01부터의 날수) |
| 9 | 예약 |

- `/etc/group`은 **4칸**: 그룹 이름, 비밀번호, GID, 구성원(쉼표로 나눔). 기본 그룹인 사용자는 구성원 칸에 나오지 않을 수 있다.
- 계정 만료와 비밀번호 만료는 다르다. 계정이 만료되면 어떤 방법으로도 못 들어오고, 비밀번호가 만료되면 비밀번호로만 못 들어온다.
- 명령: `pwconv`(shadow로 옮김), `pwunconv`(되돌림), `chage -l 사용자`(만료 정보), `passwd -l`과 `-u`(잠금과 풀기), `usermod -s /sbin/nologin`.
- 출처: https://man7.org/linux/man-pages/man5/passwd.5.html , https://man7.org/linux/man-pages/man5/shadow.5.html , https://man7.org/linux/man-pages/man5/group.5.html

### 31-2. 해시 머리글

모양은 `$번호$솔트$해시`다.

| 머리글 | 알고리즘 | 평가 |
|---|---|---|
| (없음, 13글자) | DES crypt | 쓰지 않는다. 8글자까지만 본다 |
| `$1$` | MD5 | 쓰지 않는다 |
| `$2a$`, `$2b$`, `$2y$` | bcrypt | 쓸 수 있다 |
| **`$5$`** | SHA-256 | 가이드가 인정(SHA-2 이상) |
| **`$6$`** | SHA-512 | 가이드가 인정. 오랫동안 리눅스의 기본 |
| **`$y$`** | **yescrypt** | **데비안 11(2021)과 페도라 35부터 기본**. 가이드는 데비안 계열의 선택지로 든다 |
| `$7$` | scrypt | |

- 가운데에 `rounds=`가 있으면 반복 횟수다(`$6$rounds=5000$…`). yescrypt는 셈값과 솔트 칸이 하나 더 있다: `$y$j9T$솔트$해시`.
- 알고리즘 설정만 바꿔서는 이미 저장된 해시가 바뀌지 않는다. **사용자가 비밀번호를 다시 정해야** 새 방식으로 저장된다.
- RHEL 10의 기본값은 원문을 찾지 못했다(**미확인**). 그 서버의 값은 /etc/login.defs의 `ENCRYPT_METHOD`와 `/etc/pam.d`의 pam_unix 줄에서 본다.
- 출처: https://manpages.debian.org/unstable/libcrypt-dev/crypt.5.en.html , https://fedoraproject.org/wiki/Changes/yescrypt_as_default_hashing_method_for_shadow , https://www.debian.org/releases/bullseye/amd64/release-notes.en.txt (5.1.4절), 기반시설 가이드 U-13

### 31-3. 비밀번호 정책

| 파일 | 설정 | 가이드의 값(U-02) | 기본값 |
|---|---|---|---|
| /etc/login.defs | PASS_MAX_DAYS | **90** | 정하지 않으면 제한 없음 |
| | PASS_MIN_DAYS | **1** | 정하지 않으면 0 |
| | PASS_WARN_AGE | (적지 않음) | 정하지 않으면 경고 없음 |
| | ENCRYPT_METHOD | SHA-256, SHA-512, yescrypt | |
| /etc/security/pwquality.conf | minlen | **8** | 8(6보다 작게 못 한다) |
| | dcredit, ucredit, lcredit, ocredit | **-1** | 0 |
| | enforce_for_root | 넣는다 | 꺼짐 |
| /etc/security/pwhistory.conf | remember | **4** | |

- **dcredit = -1의 뜻**: 음수는 "숫자가 적어도 그만큼 있어야 한다"이다. 양수는 "숫자를 쓰면 길이를 그만큼 덜어 준다"는 뜻이라 반대가 된다.
- **login.defs의 기간은 새로 만드는 계정에만 듣는다.** 이미 있는 계정은 `chage -M 90 -m 1 사용자`로 바꾼다. 작업형에서 빠뜨리기 쉽다.
- 솔라리스는 /etc/default/passwd(PASSLENGTH, MAXWEEKS, HISTORY 등), AIX는 /etc/security/user(minlen, maxage 등. 단위가 **주**다), HP-UX는 /etc/default/security.
- 출처: https://man7.org/linux/man-pages/man5/login.defs.5.html , https://manpages.debian.org/unstable/libpwquality-common/pwquality.conf.5.en.html , 기반시설 가이드 U-02

### 31-4. PAM

설정은 `/etc/pam.d/서비스이름`에 있고 한 줄이 **종류, 제어, 모듈, 인자**다.

| 종류 | 하는 일 |
|---|---|
| **auth** | 본인인지 확인한다. 그룹 같은 자격도 준다 |
| **account** | 지금 이 계정을 써도 되는지 본다(만료, 시간, 접속한 곳) |
| **password** | 비밀번호를 바꿀 때 쓴다 |
| **session** | 들어오기 전과 나간 뒤에 할 일(기록, 마운트, 자원 제한) |

| 제어 | 실패하면 | 성공하면 |
|---|---|---|
| **required** | 결국 실패. 다만 **나머지 모듈을 다 돌린 뒤** 알린다(어디서 틀렸는지 감춘다) | 계속 |
| **requisite** | **그 자리에서** 실패로 끝낸다 | 계속 |
| **sufficient** | 무시하고 계속 | 앞의 required가 실패하지 않았다면 **그 자리에서 성공**으로 끝낸다 |
| **optional** | 혼자 있을 때만 뜻이 있다 | 마찬가지 |
| include, substack | 다른 파일의 줄을 가져온다 | |

- **required와 requisite의 차이**는 자주 나온다. 둘 다 실패는 실패인데, 하나는 끝까지 돌고 하나는 바로 멈춘다.
- 출처: https://man7.org/linux/man-pages/man5/pam.conf.5.html

### 31-5. 계정 잠금

| | 옛 방식 | 지금 |
|---|---|---|
| 모듈 | pam_tally, pam_tally2 | **pam_faillock** |
| 언제 | Linux-PAM 1.4.0(2020-06-08)에서 폐기 예고, **1.5.0(2020-11-10)에서 없어짐** | 1.4.0부터 |
| 설정 | 모듈 줄의 인자 | **/etc/security/faillock.conf** |
| 확인과 풀기 | `pam_tally2 -u 사용자`, `--reset` | `faillock --user 사용자`, `--reset` |

| faillock.conf | 뜻 | 기본값 | 가이드(U-03) |
|---|---|---|---|
| deny | 이만큼 틀리면 잠근다 | **3** | **10 이하** |
| fail_interval | 이 시간 안에 틀린 것만 센다 | 900초 | |
| unlock_time | 잠그는 시간. **0이나 never는 관리자가 풀 때까지** | 600초 | 120초(예시) |
| even_deny_root | root도 잠근다 | 꺼짐 | |
| silent | 잠겼다는 것을 알리지 않는다. 없으면 있는 계정과 없는 계정이 구별된다 | 꺼짐 | 넣는다 |

- RHEL 8부터는 `/etc/pam.d/system-auth`를 직접 고치지 않고 `authselect enable-feature with-faillock`을 쓴다.
- 기반시설 가이드(2026)에도 pam_tally2가 옛 시스템용으로 남아 있다. 요즘 배포판에 그 줄을 넣으면 모듈이 없어 **모두 로그인하지 못한다**(가이드도 경고한다).
- 출처: https://man7.org/linux/man-pages/man5/faillock.conf.5.html , https://github.com/linux-pam/linux-pam/releases , 기반시설 가이드 U-03

### 31-6. su, sudo, root 원격 접속

- **su를 wheel 그룹으로 막기**(U-06): `/etc/pam.d/su`에 `auth required pam_wheel.so use_uid`를 넣고, `usermod -aG wheel 사용자`. PAM을 쓰지 않으면 `chgrp wheel /usr/bin/su`, `chmod 4750 /usr/bin/su`. (`-G`만 쓰면 다른 보조 그룹이 빠지므로 `-a`를 붙인다)
- `su`와 `su -`: `-`가 있으면 환경 변수까지 그 사용자로 새로 로그인한다. 기록이 남는 곳은 33-1이다.
- **su와 sudo의 차이**: su는 **바꾸려는 계정의 비밀번호**, sudo는 **내 비밀번호**를 묻는다. sudo는 명령마다 허락하고 누가 무엇을 했는지 남긴다.
- `/etc/sudoers`의 모양: `사용자 호스트=(실행할사용자) 명령`. 예: `user1 ALL=(root) /usr/bin/systemctl restart nginx`. `%wheel ALL=(ALL) ALL`의 `%`는 그룹이다. **visudo**로 고친다(문법을 확인해 준다).
- sudoers의 권한: sudo의 기본은 **0440**, 가이드 U-63은 **640**. 둘 다 그 밖의 사용자는 못 쓴다.
- root 원격 접속 막기(U-01): SSH는 `PermitRootLogin no`(31-7), 텔넷은 리눅스 /etc/securetty와 pam_securetty, 솔라리스 /etc/default/login의 `CONSOLE=/dev/console`, AIX /etc/security/user의 `rlogin = false`.
- **교재와 다른 것**: RHEL 8부터 /etc/securetty가 들어 있지 않고 securetty 모듈도 기본으로 꺼져 있다. 가이드도 CentOS 8과 우분투 20.04부터 파일이 없다고 적었다.
- 출처: https://man7.org/linux/man-pages/man8/pam_wheel.8.html , https://man7.org/linux/man-pages/man5/sudoers.5.html , https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/considerations_in_adopting_rhel_8/security_considerations-in-adopting-rhel-8

### 31-7. sshd_config에서 볼 것

| 설정 | 기본값 | 권장(가이드 또는 추론) |
|---|---|---|
| **PermitRootLogin** | prohibit-password(비밀번호로는 못 들어오고 키로는 들어온다) | **no**(U-01) |
| PasswordAuthentication | yes | 키를 쓰면 no(추론) |
| PermitEmptyPasswords | no | no |
| MaxAuthTries | 6 | 줄인다(추론) |
| LoginGraceTime | 120초 | 줄인다(추론) |
| ClientAliveInterval, ClientAliveCountMax | 0(안 보냄), 3 | 둘을 곱한 시간이 지나면 응답 없는 연결을 끊는다 |
| AllowUsers, AllowGroups | 모두 허용 | 쓸 사람만 적는다 |
| Banner | 없음 | 경고문 파일(U-62) |
| X11Forwarding | no | no |
| IgnoreRhosts | yes | yes |
| HostbasedAuthentication | no | no |
| StrictModes | yes | yes(홈과 키 파일의 권한을 확인한다) |
| LogLevel | INFO | |

- 고친 뒤 `sshd -t`로 문법을 보고 `systemctl restart sshd`(데비안은 ssh). 지금 쓰는 값 전체는 `sshd -T`로 본다.
- 옛 교재의 `PermitRootLogin yes`가 기본이라는 설명과 `Protocol 2` 설정은 지금의 매뉴얼에 없다. 프로토콜 1은 서버에서 없어졌다.
- 출처: https://man7.org/linux/man-pages/man5/sshd_config.5.html

## 32장. 유닉스 서버 운영

### 32-1. 프로세스와 데몬

- 데몬이 뜨는 두 방식: **단독(standalone)**은 늘 떠 있다(웹, SSH). **슈퍼 데몬(inetd, xinetd)**은 요청이 올 때만 그 서비스를 띄운다. 메모리를 아끼지만 느리다. 지금은 systemd의 소켓 유닛(`telnet.socket` 등)이 그 일을 한다.
- 신호: `kill -1`(HUP, 설정 다시 읽기), `-9`(KILL, 막을 수 없음), `-15`(TERM, 기본).
- 출처: https://man7.org/linux/man-pages/man7/signal.7.html , https://man7.org/linux/man-pages/man1/kill.1.html , https://man7.org/linux/man-pages/man5/systemd.socket.5.html

### 32-2. inetd.conf와 xinetd

inetd.conf 한 줄은 **서비스 이름, 소켓 종류, 프로토콜, wait 여부, 사용자, 서버 경로, 인자**다.
`telnet stream tcp nowait root /usr/sbin/in.telnetd in.telnetd`. 막으려면 줄 앞에 `#`을 붙이고 inetd에 HUP을 보낸다.

xinetd는 `/etc/xinetd.conf`의 `defaults`와 `/etc/xinetd.d/서비스이름`으로 나뉜다.

| 칸 | 뜻 |
|---|---|
| **disable** | **yes면 서비스를 끈다**(no가 켜는 것이라 헷갈린다) |
| socket_type | stream(TCP), dgram(UDP) |
| protocol | /etc/protocols에 있는 이름 |
| **wait** | yes면 한 번에 하나씩(단일 스레드, 보통 UDP), no면 동시에 여럿(보통 TCP) |
| user | 서버를 돌리는 사용자 |
| server, server_args | 실행 파일, 인자 |
| **only_from** | 허용할 주소 |
| **no_access** | 막을 주소. 둘 다 맞으면 **더 구체적인 쪽**을 따른다 |
| access_times | 허용하는 시간(예: 09:00-18:00) |
| **instances** | 동시에 띄울 수 있는 서버 수(기본은 제한 없음) |
| **per_source** | **한 주소**가 띄울 수 있는 수 |
| **cps** | 값이 둘이다. 초당 연결 수와, 넘었을 때 쉬는 초. 기본 `50 10` |
| log_type | SYSLOG 또는 FILE |
| log_on_success | PID, HOST, USERID, EXIT, DURATION, TRAFFIC |
| log_on_failure | HOST, USERID, ATTEMPT |

- 출처: https://manpages.debian.org/unstable/xinetd/xinetd.conf.5.en.html
- **요즘은 xinetd를 거의 쓰지 않는다.** 점검 항목(U-20, U-44, U-52)과 시험에는 남아 있다.

### 32-3. TCP Wrapper

- `/etc/hosts.allow`를 **먼저** 보고, 맞는 줄이 없으면 `/etc/hosts.deny`를 본다. 둘 다 맞는 줄이 없으면 **허용**한다. 파일이 없어도 허용이다.
- 모두 막고 필요한 것만 여는 본보기: hosts.deny에 `ALL:ALL`, hosts.allow에 `sshd : 192.168.18.129, 192.168.18.180`.
- **교재와 달라진 것**: 지금 배포판에서는 듣지 않는 곳이 많다.

| 때 | 무엇 |
|---|---|
| 2014-10-06 | **OpenSSH 6.7이 지원을 뺐다** |
| 2018 | 페도라 28이 폐기 대상으로 삼음 |
| 2019 | **RHEL 8에서 패키지가 빠졌다**(처음에는 파일만 남아 있었는데 아무 효과가 없다) |
| 지금 | 데비안은 OpenSSH에 다시 붙여 두어 아직 듣는다 |

- 그래서 RHEL 계열에서 접속 주소를 제한하려면 **방화벽(firewalld, nftables)이나 서비스 자체의 설정**(sshd의 AllowUsers user@주소)을 쓴다. 기반시설 가이드 U-28도 TCP Wrapper와 함께 iptables, firewalld, ufw를 든다.
- 출처: https://www.openssh.com/txt/release-6.7 , https://fedoraproject.org/wiki/Changes/Deprecate_TCP_wrappers , https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html-single/8.0_release_notes/index , 데비안 변경 기록 https://metadata.ftp-master.debian.org/changelogs/main/o/openssh/unstable_changelog

### 32-4. cron과 at

`분 시 일 월 요일 명령` (시스템 crontab인 /etc/crontab과 /etc/cron.d에는 요일 다음에 **사용자 칸**이 하나 더 있다)

| 칸 | 값 |
|---|---|
| 분 | 0~59 |
| 시 | 0~23 |
| 일 | 1~31 |
| 월 | 1~12 |
| 요일 | 0~7(**0과 7이 일요일**) |

| 보기 | 뜻 |
|---|---|
| `30 2 * * 0` | 일요일마다 새벽 2시 30분 |
| `*/10 * * * *` | 10분마다 |
| `0 0 1 * *` | 매달 1일 0시 |
| `0 9-18 * * 1-5` | 평일 9시부터 18시까지 정각마다 |
| `0 3 1,15 * *` | 1일과 15일 새벽 3시 |

- **일과 요일을 둘 다 적으면 "또는"이다.** `0 0 13 * 5`는 13일이면서 금요일이 아니라, 13일이거나 금요일이다.
- 명령: `crontab -l`(보기), `-e`(고치기), `-r`(**모두 지우기**), `-u 사용자`. 저장되는 곳은 /var/spool/cron(레드햇 계열) 또는 /var/spool/cron/crontabs(데비안, 솔라리스, AIX).
- **cron.allow와 cron.deny**

| 있는 파일 | 누가 쓸 수 있나 |
|---|---|
| cron.allow가 있다 | 거기 적힌 사람만. deny는 보지 않는다 |
| deny만 있다 | 거기 적힌 사람을 뺀 모두 |
| **둘 다 없다** | **배포판마다 다르다.** 레드햇 계열(cronie)은 root만, 데비안은 설정에 따라 다르다 |

- 기반시설 가이드와 많은 교재는 "둘 다 없으면 root만"이라고 적는다. 이 두 파일은 `crontab` 명령만 막는다. 이미 등록된 작업은 계속 돈다.
- 점검(U-37): crontab과 at 명령 750 이하에 SUID 제거, 관련 파일 640 이하.
- 출처: https://man7.org/linux/man-pages/man5/crontab.5.html , https://man7.org/linux/man-pages/man1/crontab.1.html , https://manpages.debian.org/unstable/cron/crontab.1.en.html

### 32-5. 위험한 옛 서비스

| 서비스 | 포트 | 왜 위험한가 | 점검 |
|---|---|---|---|
| rexec, rlogin, rsh | 512, 513, 514/TCP | 평문이고, **주소만 믿는다** | U-27, U-36 |
| finger | 79 | 사용자 목록이 샌다 | U-34 |
| tftp | 69/UDP | 인증이 없다 | U-44 |
| talk, ntalk | 517, 518/UDP | | U-44 |
| telnet | 23 | 평문 | U-52 |
| echo, discard, daytime, chargen | 7, 9, 13, 19 | 증폭과 서로 물리는 서비스 거부에 쓰인다 | U-38 |
| rpcbind(portmap) | 111 | RPC 서비스의 목록이 샌다 | U-42 |
| NFS | 2049 | 접근 통제를 잘못하면 누구나 붙인다 | U-39, U-40 |
| NIS | (RPC) | 비밀번호 해시를 망으로 나른다 | U-43 |

- **/etc/hosts.equiv와 ~/.rhosts**: 적힌 호스트의 **같은 이름 사용자**를 비밀번호 없이 받는다. `+` 하나만 있으면 **모든 호스트**라는 뜻이다. `호스트 사용자`로 적으면 그 사용자는 root를 뺀 모든 계정으로 들어올 수 있다. 가이드의 조건: 소유자가 root나 그 계정, 600 이하, `+` 없음.
- **NFS**: 막는 순서는 쓰지 않으면 끄고, 쓰면 주소를 제한하고, root_squash를 두고, 읽기만 준다. 옵션은 K-2-5.
- **"NFSv4는 암호화된다"는 틀린 말이다.** 가이드도 v4를 "암호화되는" 것으로 적었지만, 기본(`sec=sys`)은 v4도 평문이다. 암호화되는 것은 `sec=krb5p`나 RPC-with-TLS(`xprtsec=tls`)를 쓸 때다. (https://man7.org/linux/man-pages/man5/exports.5.html , https://man7.org/linux/man-pages/man5/nfs.5.html )
- hosts.equiv의 출처: https://man7.org/linux/man-pages/man5/hosts.equiv.5.html

### 32-6. 커널 매개변수

`sysctl -a`로 보고, `sysctl -w 이름=값`으로 지금만 바꾸고, 파일에 적어 두고 `sysctl -p` 또는 `sysctl --system`으로 읽는다.

| 이름 | 뜻 | 커널 기본값 | 권장 |
|---|---|---|---|
| net.ipv4.tcp_syncookies | SYN 큐가 넘칠 때 쿠키로 답한다 | **1** | 1 |
| net.ipv4.tcp_max_syn_backlog | 반쯤 열린 연결의 최대 수 | 메모리에 따라 | 늘린다 |
| net.ipv4.tcp_synack_retries | SYN+ACK를 다시 보내는 횟수 | 5 | 줄인다 |
| **net.ipv4.ip_forward** | 패킷을 넘겨 준다(라우터) | **0** | 서버는 0 |
| net.ipv4.conf.all.**rp_filter** | 돌아갈 길이 다른 출발지를 버린다. 0 끔, 1 엄격, 2 느슨 | 0 | 1 |
| net.ipv4.conf.all.**accept_source_route** | 소스 라우팅 받기 | 호스트는 0 | 0 |
| net.ipv4.conf.all.**accept_redirects** | ICMP 리다이렉트 받기 | **1** | 0 |
| net.ipv4.conf.all.**send_redirects** | 리다이렉트 보내기 | **1** | 서버는 0 |
| net.ipv4.icmp_echo_ignore_all | 핑에 답하지 않는다 | 0 | 필요하면 1 |
| net.ipv4.icmp_echo_ignore_broadcasts | 브로드캐스트 핑에 답하지 않는다(스머프 막기) | **1** | 1 |
| net.ipv4.conf.all.log_martians | 있을 수 없는 주소를 기록 | 문서에 없음 | 1 |
| kernel.randomize_va_space | 주소 무작위화(35장) | 2 | 2 |
| kernel.sysrq | 비상 키 | 1 | 줄인다 |
| fs.protected_symlinks, fs.protected_hardlinks | /tmp의 링크 경쟁 막기(36장) | 문서에 없음(서버에서 확인) | 1 |
| fs.suid_dumpable | SUID 프로그램의 코어 덤프 | 0 | 0 |

- **이름의 뜻이 뒤집힌 것을 조심한다**: `icmp_echo_ignore_all=1`은 핑을 **막는** 것이고, `accept_redirects=1`은 **받는** 것이다.
- **교재와 달라진 것**: 데비안 13부터 systemd가 **/etc/sysctl.conf를 읽지 않는다.** /etc/sysctl.d/아래에 `.conf`로 적는다. (https://www.debian.org/releases/trixie/release-notes/issues.en.html )
- 출처: https://docs.kernel.org/networking/ip-sysctl.html , https://docs.kernel.org/admin-guide/sysctl/kernel.html , https://docs.kernel.org/admin-guide/sysctl/fs.html

### 32-7. 마운트 옵션 (/etc/fstab의 네 번째 칸)

| 옵션 | 뜻 | 붙일 곳 |
|---|---|---|
| **nosuid** | SUID, SGID를 무시한다 | /tmp, /home, 이동식 매체 |
| **noexec** | 실행 파일을 바로 실행하지 못한다 | /tmp, /var |
| **nodev** | 장치 파일을 장치로 보지 않는다 | /tmp, /home |
| ro | 읽기만 | 바꿀 일 없는 곳 |
| noatime | 읽은 시각을 적지 않는다 | 성능용. **조사에 쓸 atime이 없어진다** |
| usrquota, grpquota | 할당량(K-5) | /home |

- `defaults`는 rw, **suid, dev, exec**, auto, nouser, async다. 보안 옵션이 하나도 없다.
- noexec이 있어도 `sh 스크립트`나 `python 파일`처럼 **해석기에 넘기는 실행은 막지 못한다**(추론. 매뉴얼은 "직접 실행"만 막는다고 적었다).
- 다시 마운트: `mount -o remount,nosuid,noexec,nodev /tmp`.
- 출처: https://man7.org/linux/man-pages/man8/mount.8.html

## 33장. 로그 읽기

### 33-1. 유닉스 로그 파일과 보는 명령

| 기록 | 리눅스 | 솔라리스 | AIX | 보는 명령 |
|---|---|---|---|---|
| **지금 로그인한 사람** | /var/run/utmp | /var/adm/**utmpx** | /etc/utmp | `who`, `w`, `users` |
| **로그인, 로그아웃, 재부팅의 역사** | /var/log/**wtmp** | /var/adm/**wtmpx** | /var/adm/wtmp | **`last`** |
| **로그인 실패** | /var/log/**btmp** | /var/adm/**loginlog**(글자 파일) | /etc/security/**failedlogin** | **`lastb`**(AIX는 `who /etc/security/failedlogin`) |
| **사용자마다 마지막 로그인** | /var/log/**lastlog** | /var/adm/lastlog | /etc/security/lastlog | `lastlog` |
| **su 사용** | secure 또는 auth.log에 섞인다 | /var/adm/**sulog** | /var/adm/**sulog** | `cat` |
| 인증과 접속 | /var/log/**secure**(레드햇 계열), /var/log/**auth.log**(데비안 계열) | syslog 설정에 따라 | syslog 설정에 따라 | `grep` |
| 전반 | /var/log/**messages**(레드햇), /var/log/syslog(데비안) | /var/adm/messages | syslog 설정에 따라 | `tail -f` |
| 부팅과 커널 | `dmesg`, /var/log/boot.log | | `errpt` | |
| 예약 작업 | /var/log/cron | /var/cron/log | | |
| 메일 | /var/log/maillog(레드햇), mail.log(데비안) | | | |
| **실행한 명령(프로세스 회계)** | /var/account/pacct 또는 /var/log/account/pacct | /var/adm/pacct | /var/adm/pacct | **`lastcomm`**, `sa`(솔라리스, AIX는 `acctcom`) |
| 셸 기록 | ~/.bash_history | | | `history` |

- **글자 파일이 아닌 것**(cat으로 못 읽는다): utmp, wtmp, btmp, lastlog, pacct. 전용 명령이 있어야 한다. 시험의 단골이다.
- 솔라리스의 loginlog는 **처음에는 없다.** 파일을 만들어 주어야 남고, 한 번에 **5번**(RETRIES) 잇달아 틀려야 기록된다.
- sulog의 한 줄: `SU 11/03 14:22 + pts/1 user1-root`. **+는 성공, -는 실패**, 끝은 `누가-누구로`다.
- lastlog는 돌리지(rotate) 않는다. 계정마다 자리가 정해진 파일이라 크기가 커 보여도 실제는 작다.
- 솔라리스의 lastlog, AIX의 lastlog와 pacct의 자리는 널리 알려진 것이고 이번에 원문을 열지 못했다(**미확인**). 솔라리스의 /var/cron/log는 매뉴얼로 확인했다. (https://docs.oracle.com/cd/E88353_01/html/E72487/cron-8.html )
- 출처: https://man7.org/linux/man-pages/man5/utmp.5.html , https://man7.org/linux/man-pages/man8/lastlog.8.html , https://docs.oracle.com/cd/E88353_01/html/E37852/utmpx-5.html , https://docs.oracle.com/cd/E88353_01/html/E37852/loginlog-5.html , https://docs.oracle.com/cd/E88353_01/html/E37852/sulog-5.html , https://www.ibm.com/docs/en/aix/7.3.0?topic=w-who-command , https://www.ibm.com/docs/en/aix/7.3.0?topic=s-su-command , https://manpages.debian.org/unstable/acct/lastcomm.1.en.html

**곧 바뀌는 것: 옛 로그인 기록 파일이 물러나고 있다.** utmp, wtmp, btmp, lastlog는 시각을 담는 자리가 작아 **2038년부터 쓰지 못한다.** 데비안 13(2025)은 `last`, `lastb`, `lastlog` 명령을 뺐다. 대신 `lslogins`(실패는 `lslogins --failed`), `wtmpdb`, `lastlog2`를 쓴다. 시험은 아직 옛 이름으로 나온다. (https://www.debian.org/releases/trixie/release-notes/issues.en.html )

### 33-2. SSH 로그 한 줄

`Dec 22 03:11:07 web1 sshd[2211]: Failed password for invalid user admin from 203.0.113.9 port 51022 ssh2`

| 조각 | 뜻 |
|---|---|
| `Failed` / `Accepted` | 실패 / 성공 |
| `password` / `publickey` | 인증 방법 |
| **`invalid user`** | **그 계정이 서버에 없다.** 없으면 있는 계정에 비밀번호를 틀린 것이다 |
| `from … port …` | 공격자의 주소와 포트 |

- **읽는 요령**: 같은 주소에서 `Failed`가 이어지다가 `Accepted`가 한 번 나오면 무차별 대입이 성공한 것이다. 여러 계정에 한두 번씩이면 스프레이, 없는 계정이 잇달아 나오면 계정 이름을 찾는 중이다.
- **이름이 바뀌었다**: OpenSSH 9.8(2024-07)부터 일부 줄의 프로그램 이름이 `sshd`가 아니라 **`sshd-session`**이다. `grep 'sshd\['`만 하면 놓친다.
- 줄의 모양은 OpenSSH의 소스에서 확인했다. (https://github.com/openssh/openssh-portable/blob/master/auth.c , https://www.openssh.com/releasenotes.html )

### 33-3. syslog의 분류와 등급 (RFC 5424)

| 번호 | 등급(severity) | 뜻 |
|---|---|---|
| **0** | emerg | 시스템을 쓸 수 없다 |
| 1 | alert | 바로 조치해야 한다 |
| 2 | crit | 심각하다 |
| 3 | err | 오류 |
| 4 | warning | 경고 |
| 5 | notice | 정상이지만 알릴 만하다 |
| 6 | info | 정보 |
| **7** | debug | 디버깅 |

- **숫자가 작을수록 심각하다.** 외우는 순서: 이머전시, 얼럿, 크리티컬, 에러, 워닝, 노티스, 인포, 디버그.

| 번호 | 분류(facility) | 이름 | 번호 | 분류 | 이름 |
|---|---|---|---|---|---|
| 0 | 커널 | kern | 8 | UUCP | uucp |
| 1 | 사용자 | user | 9 | 예약 작업 | **cron** |
| 2 | 메일 | mail | 10 | 인증(비공개) | **authpriv** |
| 3 | 데몬 | daemon | 11 | FTP | ftp |
| 4 | 인증 | **auth** | 12 | NTP | |
| 5 | syslog 자신 | syslog | 13, 14 | 감사, 경보 | |
| 6 | 프린터 | lpr | 15 | 시계 데몬 | |
| 7 | 뉴스 | news | **16~23** | **local0~local7** | 장비와 프로그램이 나눠 쓴다 |

- **PRI = 분류 번호 × 8 + 등급 번호.** `<165>`는 165 = 20 × 8 + 5라 **local4.notice**다. `<34>`는 4 × 8 + 2라 auth.crit.
- 전송: UDP **514**(평문, 잃어버릴 수 있다), TLS는 TCP **6514**.
- 출처: https://www.rfc-editor.org/rfc/rfc5424.txt , https://www.rfc-editor.org/rfc/rfc5425.txt , https://www.rfc-editor.org/rfc/rfc5426.txt , 이름은 https://github.com/bminor/glibc/blob/master/misc/sys/syslog.h

### 33-4. rsyslog.conf 읽기

`분류.등급  적을 곳`

| 적은 것 | 뜻 |
|---|---|
| `mail.err` | mail의 err **이상**(err, crit, alert, emerg) |
| **`mail.=err`** | err**만** |
| `mail.!err` | err 이상을 **뺀다** |
| `*.info;mail.none;authpriv.none` | 모든 분류의 info 이상. mail과 authpriv는 **뺀다** |
| `auth,authpriv.*` | 두 분류의 모든 등급 |

| 적을 곳 | 뜻 |
|---|---|
| `/var/log/secure` | 파일. 앞에 `-`를 붙이면 바로바로 디스크에 쓰지 않는다 |
| **`@192.168.0.10`** | 다른 서버로 **UDP** |
| **`@@192.168.0.10:514`** | 다른 서버로 **TCP** |
| `root,user1` | 로그인한 그 사용자의 화면 |
| `*` | 로그인한 모두의 화면 |
| `/dev/console` | 콘솔 |

- 가이드(U-66)가 예로 드는 리눅스 설정: `*.info;mail.none;authpriv.none;cron.none /var/log/messages`, `auth,authpriv.* /var/log/secure`, `mail.* /var/log/maillog`, `cron.* /var/log/cron`, `*.alert /dev/console`, `*.emerg *`.
- 고친 뒤 `systemctl restart rsyslog`, 시험은 `logger -p auth.err "test"`.
- **원격 로그 서버를 두는 까닭**: 침입자가 그 서버의 로그를 지워도 사본이 남는다(S-13, N-11).
- 출처: https://man7.org/linux/man-pages/man5/rsyslog.conf.5.html , 기반시설 가이드 U-66

### 33-5. logrotate

```
/var/log/myapp.log {
    weekly
    rotate 12
    compress
    missingok
    notifempty
    create 0640 root adm
    postrotate
        systemctl reload myapp
    endscript
}
```

| 말 | 뜻 |
|---|---|
| daily, weekly, monthly / size 100M | 돌리는 때 / 이 크기를 넘으면 |
| **rotate 12** | **옛 파일을 12개 남긴다.** weekly면 약 12주. 0이면 남기지 않고 지운다 |
| compress, delaycompress | 압축, 한 번 미뤄서 압축 |
| missingok, notifempty | 없어도 넘어간다, 비었으면 돌리지 않는다 |
| create 모드 소유자 그룹 | 새 파일을 이 권한으로 만든다 |
| postrotate … endscript | 돌린 뒤 할 일(데몬에게 새 파일을 열게 한다) |
| copytruncate | 옮기지 않고 복사한 뒤 비운다(데몬이 파일을 놓지 않을 때) |

- 전체 설정 /etc/logrotate.conf, 서비스마다 /etc/logrotate.d/. 문법 확인은 `logrotate -d 파일`(실제로 돌리지 않는다).
- **개인정보처리시스템의 접속기록은 1년 또는 2년 이상**이다(facts-korea.md C-1). rotate 수가 이 기간을 채우는지 본다.
- 출처: https://man7.org/linux/man-pages/man8/logrotate.8.html

### 33-6. journald

- 바이너리 로그다. `journalctl -u sshd`(서비스), `-p err`(err 이상), `-b`(이번 부팅), `-f`(따라가기), `-k`(커널), `--since "2026-12-22 03:00"`, `--verify`(봉인 확인).
- `/etc/systemd/journald.conf`: `Storage=`(persistent면 /var/log/journal에 남고 volatile이면 재부팅 때 사라진다. **auto는 그 디렉터리가 있을 때만 남긴다**), `SystemMaxUse=`(기본은 파일 시스템의 10%, 최대 4G), `Seal=`(몰래 고친 것을 알아채는 봉인), `ForwardToSyslog=`.
- 출처: https://man7.org/linux/man-pages/man5/journald.conf.5.html , https://man7.org/linux/man-pages/man1/journalctl.1.html

### 33-7. 시간 맞추기

- 로그를 견주려면 시계가 같아야 한다. 새 점검 항목이다(U-65, W-41, S-14, N-15).
- 리눅스는 chrony(`/etc/chrony.conf`의 `server`, 확인은 `chronyc sources`). **RHEL 8부터 ntp 패키지가 없어지고 chrony만 있다.** 윈도우는 `w32tm /query /status`. NTP는 UDP 123.
- `ntpq -p`나 `chronyc sources`에서 별표(`*`)가 붙은 줄이 지금 맞추고 있는 서버다.
- 출처: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html-single/considerations_in_adopting_rhel_8/index (8.1.1절), https://learn.microsoft.com/en-us/windows-server/networking/windows-time-service/windows-time-service-tools-and-settings

### 33-8. 윈도우 이벤트 로그

- 파일: **%SystemRoot%\System32\winevt\Logs**의 `Security.evtx`, `System.evtx`, `Application.evtx`. XP와 2003까지는 `%SystemRoot%\System32\config`의 `.evt`였다. **기반시설 가이드 W-43은 2026년판에도 옛 자리(config)를 적어 두었다.**

| ID | 뜻 | 함께 볼 것 |
|---|---|---|
| **4624** | 로그온 **성공** | 로그온 유형, 주소 |
| **4625** | 로그온 **실패** | 상태 코드 |
| 4634, 4647 | 로그오프(세션이 끝남), 사용자가 직접 로그오프 | 4624와 로그온 ID로 잇는다 |
| **4648** | 다른 계정의 자격 증명을 **직접 적어** 로그온을 시도(runas, 옮겨 다니기) | |
| **4672** | 로그온에 **특수 권한**이 붙음(관리자 로그온) | 4624 바로 뒤 |
| **4688** | 프로세스 시작 | 부모 프로세스와 명령줄(명령줄은 따로 켜야 남는다) |
| 4697 / **7045** | 서비스 설치. **4697은 Security 로그**이고 감사를 켜야 남는다. **7045는 System 로그** | 악성코드가 자주 쓴다 |
| 4698 | 예약 작업 만들기 | |
| **4720**, 4722, 4724, 4726 | 계정 만들기, 켜기, 비밀번호 재설정, 지우기 | |
| **4732**(4728) | 보안이 켜진 **로컬** 그룹(전역 그룹)에 구성원 추가 | Administrators에 넣었는지 |
| 4740 | 계정 잠김 | |
| 4719 | 감사 정책 바뀜 | |
| **1102** | **감사 로그를 지움** | 흔적 지우기의 신호 |
| 4768, 4769, 4771 | 커버로스 TGT 요청, 서비스 티켓 요청, 사전 인증 실패 | 도메인 컨트롤러에 남는다 |
| 4776 | NTLM으로 자격 증명 확인 | |

| 로그온 유형 | 뜻 | 예 |
|---|---|---|
| **2** | 대화형 | 그 컴퓨터 앞에 앉아서 |
| **3** | 네트워크 | 공유 폴더 |
| 4 | 일괄 | 예약 작업 |
| 5 | 서비스 | 서비스 시작 |
| 7 | 잠금 해제 | |
| 8 | 네트워크 평문 | 비밀번호를 해시하지 않고 넘김(IIS 기본 인증 따위) |
| 9 | 새 자격 증명 | runas /netonly |
| **10** | **원격 대화형** | **원격 데스크톱** |
| 11 | 캐시된 대화형 | 도메인 컨트롤러에 닿지 않을 때 |

| 4625의 상태 코드 | 뜻 |
|---|---|
| 0xC0000064 | **없는 계정** |
| 0xC000006A | 비밀번호 틀림 |
| 0xC0000234 | 잠긴 계정 |
| 0xC0000072 | 사용 중지된 계정 |
| 0xC000006F, 0xC0000070 | 허용 안 된 시간, 허용 안 된 컴퓨터 |
| 0xC0000193 | 만료된 계정 |

- **읽는 순서의 본보기**: 4625가 쏟아짐 → 4624(유형 3이나 10) → 4672 → 4720과 4732(계정을 만들어 관리자로) → 7045(서비스로 자리 잡기) → 1102(로그 지우기).
- **옛 번호(XP, 2003)와 지금 번호**: 528과 540(성공, 540은 네트워크) → 4624, 529~537과 539(실패. 까닭마다 번호가 달랐다) → 4625, 538 → 4634, 576 → 4672, 592 → 4688, 612 → 4719, 624 → 4720, 636 → 4732, 644 → 4740, **517 → 1102**. 비스타와 2008부터 대체로 **4096을 더한** 값이고(528 + 4096 = 4624), 로그 지움만 규칙에서 벗어난다. 옛 교재에 남아 있다. (https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor )
- 출처: https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/event-4624 (끝의 번호만 바꾸면 다른 이벤트), 7045와 4697의 차이는 https://attack.mitre.org/datacomponents/DC0060/ 와 https://learn.microsoft.com/en-us/troubleshoot/windows-server/performance/troubleshoot-unexpected-reboots-system-event-logs , 파일 위치는 https://learn.microsoft.com/en-us/troubleshoot/windows-server/application-management/move-event-viewer-log-files

## 34장. 취약점 점검과 무결성 도구

### 34-1. 점검 기준: 고시와 상세가이드

| | 고시 | 상세가이드 |
|---|---|---|
| 이름 | 주요정보통신기반시설 취약점 분석·평가 기준 | **2026** 주요정보통신기반시설 기술적 취약점 분석·평가 방법 상세가이드 |
| 지금 판 | **과학기술정보통신부고시 제2025-62호, 2025-12-24 시행** | 2025-12-24 공개, 873쪽 |
| 앞 판 | 제2021-103호(2021-12-28), 제2021-28호(2021-03-29) | 2021년판(2021-03-31 게시) |
| 성격 | 정보통신기반 보호법 제9조에 따른 **기준** | 점검 방법의 **참고서**(스스로 절대적인 기준이 아니라고 적음) |
| 담은 것 | 항목의 번호, 이름, 등급 | 판단 기준과 설정 방법 |

- **바뀐 까닭**(고시의 개정 이유): 클라우드와 웹 서비스 분야를 새로 넣고, 비슷하거나 겹치는 항목을 합치고, 일부 등급을 올렸다.
- **규칙**: 등급은 상, 중, 하. **"상"은 해마다 한 번 꼭 점검**하고 "중"과 "하"는 기관이 골라서 한다. 기반시설로 지정되면 **6개월 안에** 처음 점검하고(승인받으면 3개월 연장, 모두 9개월) 그 뒤로 **해마다** 한다.
- 순서: 계획 세우기 → 대상 고르기 → 분석 → 평가. 점수는 상 10점, 중 8점, 하 6점(발견), 일부만 고치면 그 절반, 다 고치면 0점으로 셈한다.
- 누가 하나: 스스로 전담반을 두거나 전문기관(KISA, 정보공유·분석센터, ETRI, 정보보호 전문서비스 기업)에 맡긴다.
- **항목 수(2026년 기준)**: 관리적 118, 물리적 18, 기술적 382. 기술적은 유닉스 67, 윈도우 64, 웹 서비스 26, 보안 장비 23, 네트워크 장비 38, 제어시스템 51, PC 18, DBMS 26, 이동통신 4, 웹 애플리케이션 21, 가상화 장비 25, 클라우드 19(세어 본 값).
- **교재와 달라진 것**: 유닉스 72개, 윈도우 82개는 2021년판의 수다. **번호가 거의 다 바뀌었다.** 예를 들어 SUID 점검은 U-13에서 **U-23**으로, crontab 권한은 U-22에서 **U-37**로 갔다. 시험이 번호를 묻는 일은 드물지만, 옛 번호가 적힌 자료를 볼 때는 어느 판인지 먼저 본다.
- 관리적·물리적 항목은 같은 날(2025-12-24) 따로 나온 "주요정보통신기반시설 관리·물리적 취약점 분석·평가 방법 안내서"가 다룬다(제목만 확인하고 내용은 열지 않았다).
- 가이드는 교육기관의 **교육 자료로 쓰는 것을 권장하지 않는다**고 머리말에 적었다. 본문에서는 "이 가이드가 정답"이라고 쓰지 말고 기준의 하나로 다루며, 문장을 옮기지 않는다.
- 클라우드 항목(CA)은 5개에서 19개로, 웹 서비스(WEB)와 가상화 장비(HV)는 분야가 새로 생겼다. 웹 애플리케이션의 코드 가운데 **SF의 뜻이 바뀌었다**: 옛 판은 세션 고정, 새 판은 **SSRF**다.
- 출처: 고시와 붙임 https://www.law.go.kr/행정규칙/주요정보통신기반시설취약점분석·평가기준 , 앞 판 https://www.law.go.kr/LSW/admRulInfoR.do?admRulSeq=2100000207620 , 상세가이드 https://www.kisa.or.kr/2060204/form?postSeq=22 , 2021년판 https://www.kisa.or.kr/2060204/form?postSeq=12

### 34-2. 짝지은 방법

아래 표의 "옛 번호"는 2021년 고시(제2021-103호)의 번호다. 고시에도 가이드에도 공식 짝표가 없어서 **이름과 내용을 견줘 짝지었다**(추론). 옛 고시는 유닉스 U-01부터 U-72까지, 윈도우 W-01부터 W-82까지다. "올라감"과 "내려감"은 등급의 변화다. 양호의 요점은 상세가이드의 판단 기준을 줄여 적은 것이다.

### 34-3. 유닉스와 윈도우

**유닉스 서버 67개** (계정 U-01~13, 파일과 디렉터리 U-14~33, 서비스 U-34~63, 패치 U-64, 로그 U-65~67)

| 번호 | 등급 | 항목 | 양호의 요점 | 옛 번호(등급) |
|---|---|---|---|---|
| U-01 | 상 | root 계정 원격 접속 제한 | 원격 터미널(텔넷, SSH)에서 root로 바로 못 들어오게 | U-01(상) |
| U-02 | 상 | 비밀번호 관리정책 설정 | 영문, 숫자, 특수문자 8자 이상, 최소 1일, 최대 90일, 4개 기억 | U-02(상), U-46(중), U-47(중), U-48(중) |
| U-03 | 상 | 계정 잠금 임계값 설정 | 10회 이하 | U-03(상) |
| U-04 | 상 | 비밀번호 파일 보호 | shadow를 쓰거나 암호화해 저장 | U-04(상) |
| U-05 | 상 | root 이외의 UID가 '0' 금지 |  | U-44(중) **올라감** |
| U-06 | 상 | 사용자 계정 su 기능 제한 | wheel 같은 정해진 그룹만 | U-45(하) **올라감** |
| U-07 | 하 | 불필요한 계정 제거 | 퇴직자, lp, uucp 등 | U-49(하) |
| U-08 | 중 | 관리자 그룹에 최소한의 계정 포함 |  | U-50(하) **올라감** |
| U-09 | 하 | 계정이 존재하지 않는 GID 금지 |  | U-51(하) |
| U-10 | 중 | 동일한 UID 금지 |  | U-52(중) |
| U-11 | 하 | 사용자 shell 점검 | /bin/false 또는 /sbin/nologin | U-53(하) |
| U-12 | 하 | 세션 종료 시간 설정 | 600초 이하(TMOUT) | U-54(하) |
| U-13 | 중 | 안전한 비밀번호 암호화 알고리즘 사용 | SHA-2 이상 | **신설** |
| U-14 | 상 | root 홈, 패스 디렉터리 권한 및 패스 설정 | PATH의 앞이나 중간에 . 이 없게 | U-05(상) |
| U-15 | 상 | 파일 및 디렉터리 소유자 설정 | 주인 없는 파일 | U-06(상) |
| U-16 | 상 | /etc/passwd 파일 소유자 및 권한 설정 | root, 644 이하 | U-07(상) |
| U-17 | 상 | 시스템 시작 스크립트 권한 설정 | root 소유, 일반 사용자 쓰기 금지 | **신설** |
| U-18 | 상 | /etc/shadow 파일 소유자 및 권한 설정 | root, 400 이하 | U-08(상) |
| U-19 | 상 | /etc/hosts 파일 소유자 및 권한 설정 | root, 644 이하 | U-09(상) |
| U-20 | 상 | /etc/(x)inetd.conf 파일 소유자 및 권한 설정 | root, 600 이하 | U-10(상) |
| U-21 | 상 | /etc/(r)syslog.conf 파일 소유자 및 권한 설정 | root(bin, sys), 640 이하 | U-11(상) |
| U-22 | 상 | /etc/services 파일 소유자 및 권한 설정 | root(bin, sys), 644 이하 | U-12(상) |
| U-23 | 상 | SUID, SGID, Sticky bit 설정 파일 점검 | 불필요한 SUID, SGID 제거 | U-13(상) |
| U-24 | 상 | 사용자, 시스템 환경변수 파일 소유자 및 권한 설정 | 소유자와 root만 쓰기 | U-14(상) |
| U-25 | 상 | world writable 파일 점검 | 모두가 쓸 수 있는 파일 | U-15(상) |
| U-26 | 상 | /dev에 존재하지 않는 device 파일 점검 | major, minor 번호가 없는 가짜 장치 파일 | U-16(상) |
| U-27 | 상 | $HOME/.rhosts, hosts.equiv 사용 금지 | root나 본인 소유, 600 이하, + 없음 | U-17(상) |
| U-28 | 상 | 접속 IP 및 포트 제한 | TCP Wrapper, 방화벽으로 주소 제한 | U-18(상) |
| U-29 | 하 | hosts.lpd 파일 소유자 및 권한 설정 | 없거나, root와 600 이하 | U-55(하) |
| U-30 | 중 | UMASK 설정 관리 | 022 이상 | U-56(중) |
| U-31 | 중 | 홈디렉토리 소유자 및 권한 설정 | 본인 소유, 남의 쓰기 금지 | U-57(중) |
| U-32 | 중 | 홈디렉토리로 지정한 디렉토리의 존재 관리 |  | U-58(중) |
| U-33 | 하 | 숨겨진 파일 및 디렉토리 검색 및 제거 |  | U-59(하) |
| U-34 | 상 | Finger 서비스 비활성화 |  | U-19(상) |
| U-35 | 상 | 공유 서비스에 대한 익명 접근 제한 설정 | 익명 FTP에서 NFS, 삼바까지 넓어짐 | U-20(상) |
| U-36 | 상 | r 계열 서비스 비활성화 | rsh 514, rlogin 513, rexec 512 | U-21(상) |
| U-37 | 상 | crontab 설정파일 권한 설정 미흡 | 명령 750 이하, 관련 파일 640 이하. at도 합침 | U-22(상), U-65(중) |
| U-38 | 상 | DoS 공격에 취약한 서비스 비활성화 | echo, discard, daytime, chargen 등 | U-23(상) |
| U-39 | 상 | 불필요한 NFS 서비스 비활성화 |  | U-24(상) |
| U-40 | 상 | NFS 접근 통제 | 주소 제한, 설정 파일 644 이하 | U-25(상), U-69(중) |
| U-41 | 상 | 불필요한 automountd 제거 |  | U-26(상) |
| U-42 | 상 | 불필요한 RPC 서비스 비활성화 |  | U-27(상) |
| U-43 | 상 | NIS, NIS+ 점검 | 쓰지 않거나 NIS+ | U-28(상) |
| U-44 | 상 | tftp, talk 서비스 비활성화 |  | U-29(상) |
| U-45 | 상 | 메일 서비스 버전 점검 | Sendmail에서 메일 서비스 전체로 | U-30(상) |
| U-46 | 상 | 일반 사용자의 메일 서비스 실행 방지 | sendmail의 q 옵션 제한(restrictqrun) | U-32(상) |
| U-47 | 상 | 스팸 메일 릴레이 제한 |  | U-31(상) |
| U-48 | 중 | expn, vrfy 명령어 제한 | noexpn, novrfy 또는 goaway | U-70(중) |
| U-49 | 상 | DNS 보안 버전 패치 |  | U-33(상) |
| U-50 | 상 | DNS ZoneTransfer 설정 | 허락한 서버에만 | U-34(상) |
| U-51 | 중 | DNS 서비스의 취약한 동적 업데이트 설정 금지 | 동적 업데이트 끄기 또는 접근 통제 | **신설** |
| U-52 | 중 | Telnet 서비스 비활성화 | SSH를 쓴다 | U-60(중) |
| U-53 | 하 | FTP 서비스 정보 노출 제한 | 배너에 이름과 버전을 넣지 않는다 | **신설** |
| U-54 | 중 | 암호화 되지 않는 FTP 서비스 비활성화 | 평문 FTP 끄기 | U-61(하) **올라감** |
| U-55 | 중 | ftp 계정 shell 제한 | /bin/false 또는 /sbin/nologin | U-62(중) |
| U-56 | 하 | FTP 서비스 접근 제어 설정 | 주소 제한 | U-63(하) |
| U-57 | 중 | Ftpusers 파일 설정 | root 접속 차단 | U-64(중) |
| U-58 | 중 | 불필요한 SNMP 서비스 구동 점검 |  | U-66(중) |
| U-59 | 상 | 안전한 SNMP 버전 사용 | v3 이상 | **신설** |
| U-60 | 중 | SNMP Community String 복잡성 설정 | public, private 금지. 두 종류 10자 또는 세 종류 8자 이상 | U-67(중) |
| U-61 | 상 | SNMP Access Control 설정 | 주소 제한 | **신설** |
| U-62 | 하 | 로그인 시 경고 메시지 설정 |  | U-68(하) |
| U-63 | 중 | sudo 명령어 접근 관리 | /etc/sudoers root, 640 | **신설** |
| U-64 | 상 | 주기적 보안 패치 및 벤더 권고사항 적용 |  | U-42(상) |
| U-65 | 중 | NTP 및 시각 동기화 설정 | NTP, chrony | **신설** |
| U-66 | 중 | 정책에 따른 시스템 로깅 설정 |  | U-72(하) **올라감** |
| U-67 | 중 | 로그 디렉터리 소유자 및 권한 설정 | root, 644 이하 | **신설** |

- 옛 U-35~U-41과 U-71(웹 서비스)은 WEB 분야로 옮겨 갔다. 옛 U-43(로그의 정기적 검토와 보고)은 빠졌고, 비슷한 내용이 관리적 항목 A-74와 A-75에 있다.

**윈도우 서버 64개** (계정 W-01~14, 서비스 W-15~37, 패치 W-38~39, 로그 W-40~43, 보안 W-44~64)

| 번호 | 등급 | 항목 | 양호의 요점 | 옛 번호(등급) |
|---|---|---|---|---|
| W-01 | 상 | Administrator 계정 이름 변경 등 보안성 강화 | 이름을 바꾸거나 강한 비밀번호 | W-01(상) |
| W-02 | 상 | Guest 계정 비활성화 | 사용 안 함 | W-02(상) |
| W-03 | 상 | 불필요한 계정 제거 |  | W-03(상) |
| W-04 | 상 | 계정 잠금 임계값 설정 | 5회 이하 | W-04(상) |
| W-05 | 상 | 해독 가능한 암호화를 사용하여 암호 저장 해제 | 사용 안 함 | W-05(상) |
| W-06 | 상 | 관리자 그룹에 최소한의 사용자 포함 | 1명 이하이거나 불필요한 관리자가 없게 | W-06(상) |
| W-07 | 중 | Everyone 사용 권한을 익명 사용자에게 적용 | 사용 안 함 | W-46(중) |
| W-08 | 중 | 계정 잠금 기간 설정 | 60분 이상 | W-47(중) |
| W-09 | 상 | 비밀번호 관리정책 설정 | 복잡성, 8자, 1일, 90일, 4개 기억 | W-48(중), W-49(중), W-50(중), W-51(중), W-55(중) **올라감** |
| W-10 | 중 | 마지막 사용자 이름 표시 안 함 | 사용 | W-52(중) |
| W-11 | 중 | 로컬 로그온 허용 | Administrators, IUSR_만 | W-53(중) |
| W-12 | 중 | 익명 SID/이름 변환 허용 해제 | 사용 안 함 | W-54(중) |
| W-13 | 중 | 콘솔 로그온 시 로컬 계정에서 빈 암호 사용 제한 | 사용 | W-56(중) |
| W-14 | 중 | 원격터미널 접속 가능한 사용자 그룹 제한 |  | W-57(중) |
| W-15 | 상 | 사용자 개인키 사용 시 암호 입력 | 키를 쓸 때마다 암호 입력 | **신설** |
| W-16 | 상 | 공유 권한 및 사용자 그룹 설정 | Everyone 제거 | W-07(상) |
| W-17 | 상 | 하드디스크 기본 공유 제거 | AutoShareServer 0 | W-08(상) |
| W-18 | 상 | 불필요한 서비스 제거 |  | W-09(상) |
| W-19 | 상 | 불필요한 IIS 서비스 구동 점검 |  | W-10(상) |
| W-20 | 상 | NetBIOS 바인딩 서비스 구동 점검 | TCP/IP와 NetBIOS의 바인딩 제거 | W-24(상) |
| W-21 | 상 | 암호화되지 않는 FTP 서비스 비활성화 |  | W-25(상) |
| W-22 | 상 | FTP 디렉토리 접근권한 설정 | Everyone 제거 | W-26(상) |
| W-23 | 상 | 공유 서비스에 대한 익명 접근 제한 설정 | 익명 인증 끔 | W-27(상) |
| W-24 | 상 | FTP 접근 제어 설정 | 주소 제한 | W-28(상) |
| W-25 | 상 | DNS Zone Transfer 설정 | 특정 서버로만 | W-29(상) |
| W-26 | 상 | RDS(Remote Data Services)제거 | 2008부터는 해당 없음 | W-30(상) |
| W-27 | 상 | 최신 Windows OS Build 버전 적용 |  | W-31(상) |
| W-28 | 중 | 터미널 서비스 암호화 수준 설정 | 클라이언트 호환 가능(중간) 이상 | W-58(중) |
| W-29 | 중 | 불필요한 SNMP 서비스 구동 점검 |  | W-60(중) |
| W-30 | 중 | SNMP Community String 복잡성 설정 | public, private 금지 | W-61(중) |
| W-31 | 중 | SNMP Access Control 설정 | 받을 호스트 지정 | W-62(중) |
| W-32 | 중 | DNS 서비스 구동 점검 | 동적 업데이트 없음 | W-63(중) |
| W-33 | 하 | HTTP/FTP/SMTP 배너 차단 |  | W-64(하) |
| W-34 | 중 | Telnet 서비스 비활성화 | 끄거나 NTLM 인증만 | W-65(중) |
| W-35 | 중 | 불필요한 ODBC/OLE-DB 데이터 소스와 드라이브 제거 |  | W-66(중) |
| W-36 | 중 | 원격터미널 접속 타임아웃 설정 | 30분 이하 | W-67(중) |
| W-37 | 중 | 예약된 작업에 의심스러운 명령이 등록되어 있는지 점검 |  | W-68(중) |
| W-38 | 상 | 주기적 보안 패치 및 벤더 권고사항 적용 |  | W-32(상) |
| W-39 | 상 | 백신 프로그램 업데이트 |  | W-33(상) |
| W-40 | 중 | 정책에 따른 시스템 로깅 설정 | 28-4의 표 | W-69(중) |
| W-41 | 중 | NTP 및 시각 동기화 설정 |  | **신설** |
| W-42 | 하 | 이벤트 로그 관리 설정 | 10,240KB 이상, 90일 이후 덮어씀 | W-70(하) |
| W-43 | 중 | 이벤트 로그 파일 접근 통제 설정 | 로그 폴더에서 Everyone 제거 | W-71(중) |
| W-44 | 상 | 원격으로 액세스할 수 있는 레지스트리 경로 | Remote Registry 서비스 중지 | W-35(상) |
| W-45 | 상 | 백신 프로그램 설치 |  | W-36(상) |
| W-46 | 상 | SAM 파일 접근 통제 설정 | Administrator와 System만 | W-37(상) |
| W-47 | 하 | 화면보호기 설정 | 10분 이하, 암호 사용 | W-38(상) **내려감** |
| W-48 | 상 | 로그온하지 않고 시스템 종료 허용 | 사용 안 함 | W-39(상) |
| W-49 | 상 | 원격 시스템에서 강제로 시스템 종료 | Administrators만 | W-40(상) |
| W-50 | 상 | 보안 감사를 로그할 수 없는 경우 즉시 시스템 종료 | **사용 안 함**이 양호 | W-41(상) |
| W-51 | 상 | SAM 계정과 공유의 익명 열거 허용 안 함 | 사용 | W-42(상) |
| W-52 | 상 | Autologon 기능 제어 | AutoAdminLogon 0 | W-43(상) |
| W-53 | 상 | 이동식 미디어 포맷 및 꺼내기 허용 | Administrators | W-44(상) |
| W-54 | 중 | Dos공격 방어 레지스트리 설정 | SynAttackProtect 1 이상 등 네 값 | W-72(중) |
| W-55 | 중 | 사용자가 프린터 드라이버를 설치할 수 없게 함 | 사용 | W-73(중) |
| W-56 | 중 | SMB 세션 중단 관리 설정 | 유휴 15분 이하, 로그온 시간 만료 때 끊기 | W-74(중) |
| W-57 | 하 | 로그온 시 경고 메시지 설정 |  | W-75(하) |
| W-58 | 중 | 사용자별 홈 디렉터리 권한 설정 | Everyone 제거 | W-76(중) |
| W-59 | 중 | LAN Manager 인증 수준 | NTLMv2 응답만 보냄 | W-77(중) |
| W-60 | 중 | 보안 채널 데이터 디지털 암호화 또는 서명 | 세 정책 모두 사용 | W-78(중) |
| W-61 | 중 | 파일 및 디렉토리 보호 | NTFS 사용 | W-79(중) |
| W-62 | 중 | 시작프로그램 목록 분석 |  | W-81(중) |
| W-63 | 중 | 도메인 컨트롤러-사용자의 시간 동기화 | 5분 이하(커버로스) | **신설** |
| W-64 | 중 | 윈도우 방화벽 설정 | 사용 | **신설** |

- **W-50을 조심한다.** "보안 감사를 로그할 수 없는 경우 즉시 시스템 종료"는 **사용 안 함이 양호**다. 켜 두면 로그를 가득 채우는 것만으로 서버를 멈출 수 있기 때문이다.
- **W-48과 W-10도 방향이 헷갈린다.** "로그온하지 않고 시스템 종료 허용"은 **사용 안 함**, "마지막 사용자 이름 **표시 안 함**"은 **사용**이 양호다.
- 옛 W-11~W-23과 W-59(IIS)는 WEB으로, W-82(Windows 인증 모드)는 D-16으로 옮겨 갔다. W-34(로그 검토), W-45(디스크 볼륨 암호화), W-80(컴퓨터 계정 암호 기간)은 빠졌다.

### 34-4. 웹 서비스, 보안 장비, 네트워크 장비, PC, DBMS

**웹 서비스 26개** (유닉스와 윈도우에 흩어져 있던 것을 모으고 새로 더했다)

| 번호 | 등급 | 항목 | 옛 번호(등급) |
|---|---|---|---|
| WEB-01 | 상 | Default 관리자 계정명 변경 | 신설 |
| WEB-02 | 상 | 취약한 비밀번호 사용 제한 | 신설 |
| WEB-03 | 상 | 비밀번호 파일 권한 관리 | 신설 |
| WEB-04 | 상 | 웹 서비스 디렉터리 리스팅 방지 설정 | U-35(상), W-11(상) |
| WEB-05 | 상 | 지정하지 않은 CGI/ISAPI 실행 제한 | W-12(상) |
| WEB-06 | 상 | 웹 서비스 상위 디렉터리 접근 제한 설정 | U-37(상), W-13(상) |
| WEB-07 | 중 | 웹 서비스 경로 내 불필요한 파일 제거 | U-38(상), W-14(상) 내려감 |
| WEB-08 | 하 | 웹 서비스 파일 업로드 및 다운로드 용량 제한 | U-40(상), W-17(상) 내려감 |
| WEB-09 | 상 | 웹 서비스 프로세스 권한 제한 | U-36(상), W-15(상) |
| WEB-10 | 상 | 불필요한 프록시 설정 제한 | 신설 |
| WEB-11 | 중 | 웹 서비스 경로 설정 | U-41(상) 내려감 |
| WEB-12 | 중 | 웹 서비스 링크 사용 금지 | U-39(상), W-16(상) 내려감 |
| WEB-13 | 상 | 웹 서비스 설정 파일 노출 제한 | W-18(상) |
| WEB-14 | 상 | 웹 서비스 경로 내 파일의 접근 통제 | W-20(상) |
| WEB-15 | 상 | 웹 서비스의 불필요한 스크립트 매핑 제거 | W-21(상) |
| WEB-16 | 중 | 웹 서비스 헤더 정보 노출 제한 | U-71(중), W-59(중) |
| WEB-17 | 중 | 웹 서비스 가상 디렉토리 삭제 | W-19(상) 내려감 |
| WEB-18 | 상 | 웹 서비스 WebDAV 비활성화 | W-23(상) |
| WEB-19 | 중 | 웹 서비스 SSI(Server Side Includes) 사용 제한 | W-22(상) 내려감 |
| WEB-20 | 상 | SSL/TLS 활성화 | 신설 |
| WEB-21 | 중 | HTTP 리디렉션 | 신설 |
| WEB-22 | 하 | 에러 페이지 관리 | 신설 |
| WEB-23 | 중 | LDAP 알고리즘 적절하게 구성 | 신설 |
| WEB-24 | 중 | 별도의 업로드 경로 사용 및 권한 설정 | 신설 |
| WEB-25 | 상 | 주기적 보안 패치 및 벤더 권고사항 적용 | 신설 |
| WEB-26 | 중 | 로그 디렉터리 및 파일 권한 설정 | 신설 |

**보안 장비 23개**. 옛 S-19(로그 정기 검토), S-23(로그 서버 설정 관리)은 빠졌다

| 번호 | 등급 | 항목 | 옛 번호(등급) |
|---|---|---|---|
| S-01 | 상 | 보안장비 Default 계정 변경 | S-01(상) |
| S-02 | 상 | 비밀번호 관리정책 설정 | S-02(상) |
| S-03 | 상 | 보안장비 계정별 권한 설정 | S-03(상) |
| S-04 | 상 | 보안장비 계정 관리 | S-04(상) |
| S-05 | 상 | 계정 잠금 임계값 설정 | S-17(중) 올라감 |
| S-06 | 상 | 보안장비 원격 관리 접근 통제 | S-05(상) |
| S-07 | 상 | 보안장비 보안 접속 | S-06(상) |
| S-08 | 상 | 세션 종료 시간 설정 | S-07(상) |
| S-09 | 상 | 주기적 보안 패치 및 벤더 권고사항 적용 | S-08(상) |
| S-10 | 중 | 보안장비 로그 설정 | S-18(중) |
| S-11 | 중 | 보안장비 로그 보관 | S-20(중) |
| S-12 | 중 | 보안장비 정책 백업 설정 | S-21(중) |
| S-13 | 중 | 원격 로그 서버 사용 | S-22(중) |
| S-14 | 중 | NTP 및 시각 동기화 설정 | S-24(중) |
| S-15 | 상 | 정책 관리 | S-09(상) |
| S-16 | 상 | NAT 설정 | S-10(상) |
| S-17 | 상 | DMZ 설정 | S-11(상) |
| S-18 | 상 | 최소한의 서비스만 제공 | S-12(상) |
| S-19 | 상 | 이상징후 탐지 모니터링 수행 | S-13(상) |
| S-20 | 상 | 장비 사용량 검토 | S-14(상) |
| S-21 | 상 | SNMP 서비스 확인 | S-15(상) |
| S-22 | 상 | SNMP Community String 복잡성 설정 | S-16(상) |
| S-23 | 중 | 유해 트래픽 탐지/차단 정책 설정 | S-25(중) |

**네트워크 장비 38개**. 옛 N-38(스위치 허브 보안 강화)은 빠졌다. N-03의 고시 원문은 "비밀번호 가용"인데 "사용"의 오타로 보인다

| 번호 | 등급 | 항목 | 옛 번호(등급) |
|---|---|---|---|
| N-01 | 상 | 비밀번호 설정 | N-01(상) |
| N-02 | 상 | 비밀번호 복잡성 설정 | N-02(상) |
| N-03 | 상 | 암호화된 비밀번호 가용 | N-03(상) |
| N-04 | 상 | 계정 잠금 임계값 설정 | 신설 |
| N-05 | 중 | 사용자, 명령어별 권한 수준 설정 | N-15(중) |
| N-06 | 상 | VTY 접근(ACL) 설정 | N-04(상) |
| N-07 | 상 | 세션 종료 시간 설정 | N-05(상) |
| N-08 | 중 | VTY 접속 시 안전한 프로토콜 사용 | N-16(중) |
| N-09 | 중 | 불필요한 보조 입출력 포트 사용 금지 | N-17(중) |
| N-10 | 중 | 로그인 시 경고 메시지 설정 | N-18(중) |
| N-11 | 중 | 원격 로그서버 사용 | N-19(하) 올라감 |
| N-12 | 상 | 주기적 보안 패치 및 벤더 권고사항 적용 | N-06(상) |
| N-13 | 중 | 로깅 버퍼 크기 설정 | N-20(중) |
| N-14 | 중 | 정책에 따른 로깅 설정 | N-21(중) |
| N-15 | 중 | NTP 및 시각 동기화 설정 | N-22(중) |
| N-16 | 하 | Timestamp 로그 설정 | N-23(하) |
| N-17 | 상 | SNMP 서비스 확인 | N-07(상) |
| N-18 | 상 | SNMP Community String 복잡성 설정 | N-08(상) |
| N-19 | 상 | SNMP ACL 설정 | N-09(상) |
| N-20 | 상 | SNMP Community 권한 설정 | N-10(상) |
| N-21 | 상 | TFTP 서비스 차단 | N-11(상) |
| N-22 | 상 | Spoofing 방지 필터링 적용 | N-12(상) |
| N-23 | 상 | DDoS 공격 방어 설정 또는 DDoS 장비 사용 | N-13(상) |
| N-24 | 상 | 사용하지 않는 인터페이스 비활성화 | N-14(상) |
| N-25 | 중 | TCP keepalive 서비스 설정 | N-24(중) |
| N-26 | 중 | Finger 서비스 차단 | N-25(중) |
| N-27 | 중 | 웹 서비스 차단 | N-26(중) |
| N-28 | 중 | TCP/UDP small 서비스 차단 | N-27(중) |
| N-29 | 중 | Bootp 서비스 차단 | N-28(중) |
| N-30 | 중 | CDP 서비스 차단 | N-29(중) |
| N-31 | 중 | Directed-broadcast 차단 | N-30(중) |
| N-32 | 중 | Source 라우팅 차단 | N-31(중) |
| N-33 | 중 | Proxy ARP 차단 | N-32(중) |
| N-34 | 중 | ICMP unreachable, Redirect 차단 | N-33(중) |
| N-35 | 중 | identd 서비스 차단 | N-34(중) |
| N-36 | 중 | Domain lookup 차단 | N-35(중) |
| N-37 | 중 | pad 차단 | N-36(중) |
| N-38 | 중 | mask-reply 차단 | N-37(중) |

**PC 18개**. 옛 PC-14(ActiveX 제거)는 빠졌다

| 번호 | 등급 | 항목 | 옛 번호(등급) |
|---|---|---|---|
| PC-01 | 상 | 비밀번호의 주기적 변경 | PC-01(상) |
| PC-02 | 상 | 비밀번호 관리정책 설정 | PC-02(상) |
| PC-03 | 중 | 복구 콘솔에서 자동 로그온을 금지하도록 설정 | PC-15(중) |
| PC-04 | 상 | 공유 폴더 제거 | PC-03(상) |
| PC-05 | 상 | 항목의 불필요한 서비스 제거 | PC-04(상) |
| PC-06 | 상 | 비인가 상용 메신저 사용 금지 | PC-05(상) |
| PC-07 | 중 | 파일 시스템이 NTFS 포맷으로 설정 | PC-16(중) |
| PC-08 | 중 | 대상 시스템이 Windows 서버를 제외한 다른 OS로 멀티 부팅이 가능하지 않도록 설정 | PC-17(중) |
| PC-09 | 하 | 브라우저 종료 시 임시 인터넷 파일 폴더의 내용을 삭제하도록 설정 | PC-18(하) |
| PC-10 | 상 | 주기적 보안 패치 및 벤더 권고사항 적용 | PC-06(상), PC-08(상) |
| PC-11 | 상 | 지원이 종료되지 않은 Windows OS Build 적용 | PC-07(상) |
| PC-12 | 중 | Windows 자동 로그인 점검 | 신설 |
| PC-13 | 상 | 바이러스 백신 프로그램 설치 및 주기적 업데이트 | PC-09(상) |
| PC-14 | 상 | 바이러스 백신 프로그램에서 제공하는 실시간 감시 기능 활성화 | PC-10(상) |
| PC-15 | 상 | OS에서 제공하는 침입차단 기능 활성화 | PC-11(상) |
| PC-16 | 상 | 화면보호기 대기 시간 설정 및 재시작 시 암호 보호 설정 | PC-12(상) |
| PC-17 | 상 | CD, DVD, USB 메모리 등과 같은 미디어의 자동실행 방지 등 이동식 미디어에 대한 보안대책 수립 | PC-13(상) |
| PC-18 | 중 | 원격 지원을 금지하도록 정책을 설정 | PC-19(중) |

**DBMS 26개**. 옛 D-16(DB 계정의 umask)은 빠졌다

| 번호 | 등급 | 항목 | 옛 번호(등급) |
|---|---|---|---|
| D-01 | 상 | 기본 계정의 비밀번호, 정책 등을 변경하여 사용 | D-01(상) |
| D-02 | 상 | 데이터베이스의 불필요 계정을 제거하거나, 잠금설정 후 사용 | D-02(상) |
| D-03 | 상 | 비밀번호의 사용기간 및 복잡도를 기관의 정책에 맞도록 설정 | D-03(상), D-19(중) |
| D-04 | 상 | 데이터베이스 관리자 권한을 꼭 필요한 계정 및 그룹에 대해서만 허용 | D-04(상) |
| D-05 | 중 | 비밀번호 재사용에 대한 제약 설정 | D-12(중) |
| D-06 | 중 | DB 사용자 계정을 개별적으로 부여하여 사용 | D-13(중) |
| D-07 | 중 | root 권한으로 서비스 구동 제한 | 신설 |
| D-08 | 상 | 안전한 암호화 알고리즘 사용 | 신설 |
| D-09 | 중 | 일정 횟수의 로그인 실패 시 이에 대한 잠금정책 설정 | D-15(중) |
| D-10 | 상 | 원격에서 DB 서버로의 접속 제한 | D-05(상) |
| D-11 | 상 | DBA이외의 인가되지 않은 사용자가 시스템 테이블에 접근할 수 없도록 설정 | D-06(상) |
| D-12 | 상 | 안전한 리스너 비밀번호 설정 및 사용 | D-07(상) |
| D-13 | 중 | 불필요한 ODBC/OLE-DB 데이터 소스와 드라이브를 제거하여 사용 | D-14(중) |
| D-14 | 중 | 데이터베이스의 주요 설정파일, 비밀번호 파일 등과 같은 주요 파일들의 접근 권한이 적절하게 설정 | D-17(중) |
| D-15 | 하 | 관리자 이외의 사용자가 오라클 리스너의 접속을 통해 리스너 로그 및 trace 파일에 대한 변경 제한 | D-18(하) |
| D-16 | 하 | Windows 인증 모드 사용 | W-82(중) 내려감 |
| D-17 | 하 | Audit Table은 데이터베이스 관리자 계정에 접근하도록 제한 | D-24(하) |
| D-18 | 상 | 응용프로그램 또는 DBA 계정의 Role이 Public으로 설정되지 않도록 조정 | D-08(상) |
| D-19 | 상 | OS_ROLES, REMOTE_OS_AUTHENTICATION, REMOTE_OS_ROLES를 FALSE로 설정 | D-09(상) |
| D-20 | 하 | 인가되지 않은 Object Owner의 제한 | D-20(하) |
| D-21 | 중 | 인가되지 않은 GRANT OPTION 사용 제한 | D-21(중) |
| D-22 | 하 | 데이터베이스의 자원 제한 기능을 TRUE로 설정 | D-22(하) |
| D-23 | 상 | xp_cmdshell 사용 제한 | 신설 |
| D-24 | 상 | Registry Procedure 권한 제한 | 신설 |
| D-25 | 상 | 주기적 보안 패치 및 벤더 권고사항 적용 | D-10(상), D-23(중) |
| D-26 | 상 | 데이터베이스의 접근, 변경, 삭제 등의 감사기록이 기관의 감사기록 정책에 적합하도록 설정 | D-11(상) |

**그 밖의 분야**

- 웹 애플리케이션 21개(모두 상): CI 코드 인젝션, SI SQL 인젝션, DI 디렉터리 인덱싱, EP 에러 페이지 적용 미흡, IL 정보 누출, XS 크로스사이트 스크립트, CF CSRF, **SF SSRF**, BF 약한 비밀번호 정책, IA 불충분한 인증 절차, IN 불충분한 권한 검증, PR 취약한 비밀번호 복구 절차, PV 프로세스 검증 누락, FU 악성 파일 업로드, FD 파일 다운로드, IS 불충분한 세션 관리, SN 데이터 평문 전송, CC 쿠키 변조, AE 관리자 페이지 노출, AU 자동화 공격, WM 불필요한 Method 사용. 옛 판은 28개였다. 버퍼 오버플로(BO)와 포맷 스트링(FS)은 빠졌고, LDAP·SSI·XPath 인젝션과 운영체제 명령 실행은 CI로 합쳤다.
- 클라우드 19개: 상은 CA-01 사용자 계정, CA-03 다중 인증, CA-05 인스턴스 서비스 정책, CA-06 네트워크 서비스 정책, CA-07 서브넷, CA-09 접근 제어 설정, CA-13 사용자 계정 로깅. 나머지(정책, 비밀번호, 리소스, 스토리지 공개, 암호화, 로깅, 보관 기간, 백업, 이상징후 알림)는 중이다.
- 가상화 장비 25개: 계정과 세션(HV-01~07), 시스템 서비스(HV-08~17. MOB 비활성화, ESXi Shell 비활성화, 원격 로그), 가상머신(HV-18~21. 클립보드와 끌어 놓기 끄기), 가상 네트워크(HV-22~24. MAC 주소 변경, 무차별 모드, 위조 전송 끄기), 패치(HV-25).

### 34-5. 취약점 점검 도구

도구의 상태는 2026-12-22에 공식 저장소와 제조사 문서에서 보았다.

| 도구 | 무엇을 보나 | 지금 |
|---|---|---|
| **Nessus** (Tenable) | 운영체제와 서비스의 알려진 취약점, 설정 점검. 플러그인으로 넓힌다 | 유료 제품. 10.12.7(2026-11-17), 11.0은 시험판. 무료판 Essentials는 주소 **5개**까지 |
| **OpenVAS** (Greenbone) | 위와 같은 네트워크 취약점 점검. 공개 소스 | 활발. 지금 이름은 Greenbone Community Edition이고 그 안의 스캐너가 OpenVAS Scanner(v23.54.1, 2026-12-21). GPL-2.0 |
| **Nikto** | **웹 서버**의 위험한 파일, 옛 판, 잘못된 설정 | 살아 있다. 2.6.1(2026-07-31) |
| **Lynis** | 유닉스 계열 서버의 **안에서** 설정을 점검 | 3.1.7(2026-06-25) |
| **Trivy** | 컨테이너 이미지, 파일 시스템, 저장소, 가상 머신 이미지, 쿠버네티스의 **취약점, 설정 오류, 비밀값, 라이선스** | v0.77.0(2026-12-01). **2026년 3월에 도구 자신이 공격받았다**(security/facts-defense.md G-2) |
| **ScoutSuite** (NCC Group) | 클라우드 계정의 설정을 API로 모아 **HTML 보고서**로 낸다. AWS, Azure, GCP(나머지는 시험 단계) | **사실상 멈춤.** 마지막 판 5.14.0(2024-05-10), 그 뒤로 본 가지에 커밋이 없다. 보관 처리는 되지 않았다 |
| **Prowler** | 클라우드 계정의 설정을 기준(CIS 등)에 견줘 점검 | 활발. 5.55.0(2026-12-11) |
| **kube-bench** | 쿠버네티스가 **CIS 쿠버네티스 벤치마크**에 맞는지 | v0.17.0(2026-11-30) |
| Nmap | 포트와 서비스, 스크립트로 취약점 | 51장 |

- **Trivy와 ScoutSuite의 차이**(2027년 출제기준에 이름이 나온다): Trivy는 **이미지와 코드** 쪽, ScoutSuite는 **클라우드 계정의 설정** 쪽을 본다.
- ScoutSuite는 출제기준에 새로 들어왔지만 도구는 멈춰 있다. 본문에는 "무엇을 하는 도구인가"로 가르치고, 실무라면 Prowler를 본다고 적는 편이 맞다(추론).
- 점검의 두 방식: 바깥에서 두드리는 **네트워크 기반**(Nessus, OpenVAS, Nikto)과 안에서 설정을 읽는 **호스트 기반**(Lynis, 옛 COPS). 로그인 정보를 주고 점검하면(인증 점검) 더 정확하다.

| 옛 시험에 나오는 이름 | 한 줄 |
|---|---|
| **SATAN** | 1995년에 나온 네트워크 취약점 점검 도구의 시조. 문제를 찾아 설명하되 실제로 뚫지는 않는다. 지금은 쓰지 않는다 |
| **SAINT** | SATAN을 이은 상용 제품. 회사(Carson & SAINT)가 지금도 팔고 있다 |
| SARA | SATAN을 이은 공개 도구. 공식 사이트가 접속을 거절해 상태를 확인하지 못했다(미확인) |
| **COPS** | 1990년에 댄 파머와 유진 스패퍼드가 낸, 유닉스 **안에서** 보안 구멍을 찾는 프로그램과 스크립트의 묶음. 찾기만 하고 고치지는 않는다 |
| Crack, John the Ripper | 약한 비밀번호를 찾는 도구 |

- 출처: https://docs.tenable.com/nessus/Content/GettingStarted.htm , https://docs.tenable.com/release-notes/Content/nessus/2026.htm , https://github.com/greenbone/openvas-scanner , https://github.com/sullo/nikto , https://github.com/CISOfy/lynis , https://github.com/aquasecurity/trivy , https://github.com/nccgroup/ScoutSuite , https://github.com/prowler-cloud/prowler , https://github.com/aquasecurity/kube-bench , http://www.porcupine.org/satan/summary.html , https://docs.lib.purdue.edu/cstech/845/ (COPS), https://www.carson-saint.com/products/saint-security-suite/

### 34-6. 무결성 점검과 루트킷 탐지

| 도구 | 어떻게 | 지금 |
|---|---|---|
| **Tripwire** (공개판) | 파일의 해시, 권한, 소유자를 **기준 데이터베이스**로 만들어 두고 지금과 견준다. 정책 파일과 데이터베이스에 **서명**해 고치지 못하게 한다(사이트 키와 로컬 키) | 공개판은 2.4.3.7(2018-03-31)이 마지막. 상용판은 따로 있다 |
| **AIDE** | 같은 방식. Tripwire의 공개 대안 | **활발.** 0.19.6(2026-12-13) |
| **chkrootkit** | 알려진 루트킷의 흔적, 바뀐 명령, 지워진 로그(lastlog, wtmp, utmp), 무차별 모드 | **0.60(2026-10-11)** |
| **rkhunter** | 루트킷 흔적, 명령의 해시와 권한, 숨은 파일과 프로세스와 포트 | 1.4.6(2018-02-20)에서 멈춤 |
| OSSEC, Wazuh | 무결성 점검, 로그 분석, 루트킷 탐지를 함께 하는 호스트 기반 탐지(55장) | 둘 다 활발 |

- **순서가 중요하다**: 깨끗할 때 기준을 만든다 → 기준을 **다른 곳(읽기 전용 매체)**에 둔다 → 정기적으로 견준다 → 정당한 변경이면 기준을 새로 만든다. 침입당한 뒤에 만든 기준은 쓸모가 없다.
- 명령의 뼈대: Tripwire `tripwire --init`, `--check`, `--update`. AIDE `aide --init`, `--check`, `--update`(새 기준은 aide.db.new라 이름을 바꿔 쓴다). rkhunter `--propupd`(기준 만들기), `--check`.
- 한계: 커널 루트킷은 운영체제가 주는 답 자체를 속인다. 믿을 수 있는 매체로 부팅해서 견주는 것이 확실하다(36-3).
- 출처: https://github.com/Tripwire/tripwire-open-source , https://github.com/aide/aide , https://www.chkrootkit.org/ , https://rkhunter.sourceforge.net/ , https://github.com/ossec/ossec-hids , https://github.com/wazuh/wazuh

### 34-7. 서버 관리자가 하는 일

새 점검 기준에서 서버와 관련된 관리적 항목을 뽑으면 "서버 관리자의 일"이 된다: 백업 절차와 복구 시험(A-70, A-71), 접근 기록의 생성과 보호(A-73), 로그 검토와 월 1회 이상 보고(A-74, A-75), 패치 관리와 지원이 끝난 제품의 교체(A-94, A-95), 악성코드 대비(A-96), 변경 관리(A-60, A-67), 개발과 운영의 분리(A-63, A-64).

## 35장. 메모리를 노리는 공격

### 35-1. 프로그램의 메모리 구조

낮은 주소에서 높은 주소로 적었다.

| 영역 | 담는 것 | 권한(리눅스의 `/proc/PID/maps`) | 자라는 방향 |
|---|---|---|---|
| **텍스트(코드)** | 기계어 명령 | **r-x** (쓰지 못한다) | 고정 |
| **데이터** | 처음 값이 있는 전역 변수와 정적 변수 | rw- | 고정 |
| **BSS** | 처음 값이 없는 전역 변수와 정적 변수 | rw- | 고정 |
| **힙** | 실행 중에 `malloc`으로 얻는 메모리 | rw- | **낮은 주소에서 높은 주소로**(brk가 끝을 올린다) |
| 공유 라이브러리, mmap | libc 같은 라이브러리 | r-x와 rw-가 섞인다 | |
| **스택** | 지역 변수, 돌아갈 주소, 저장한 프레임 포인터 | rw- | **높은 주소에서 낮은 주소로** |

- `/proc/PID/maps`의 한 줄: `7fffb2c0d000-7fffb2c2e000 rw-p 00000000 00:00 0 [stack]`. 앞은 주소 범위, 가운데는 권한(r, w, x와 p는 비공개, s는 공유), 끝은 이름이다.
- 출처: https://man7.org/linux/man-pages/man3/end.3.html , https://man7.org/linux/man-pages/man2/brk.2.html , https://man7.org/linux/man-pages/man5/proc_pid_maps.5.html , 스택이 아래로 자란다는 것은 System V AMD64 ABI 3.2.2절 https://refspecs.linuxbase.org/elf/x86_64-abi-0.99.pdf

**스택 프레임** (함수 하나가 쓰는 스택의 한 토막. 위가 높은 주소다)

| 자리(x86-64) | 담긴 것 |
|---|---|
| 16(%rbp)부터 위 | 스택으로 넘긴 인자 |
| **8(%rbp)** | **돌아갈 주소(반환 주소)** |
| **0(%rbp)** | **앞 함수의 프레임 포인터(저장한 rbp. 32비트에서는 ebp)** |
| 그 아래 | 지역 변수와 버퍼 |

- 지역 버퍼는 돌아갈 주소보다 **낮은 주소**에 있고, 쓰기는 낮은 곳에서 높은 곳으로 간다. 그래서 버퍼를 넘치게 쓰면 **저장한 프레임 포인터 → 돌아갈 주소** 순서로 덮인다. 버퍼 오버플로를 이해하는 열쇠가 이 한 줄이다.
- 레지스터의 이름(32비트): **EIP**(다음 명령), **ESP**(스택 꼭대기), **EBP**(프레임의 바닥). 64비트는 RIP, RSP, RBP다.
- 32비트 C의 관례(cdecl)에서는 인자를 모두 스택에 **오른쪽 것부터** 넣고, 64비트(System V)는 앞의 여섯 정수 인자를 레지스터에 넣는다. (https://learn.microsoft.com/en-us/cpp/cpp/argument-passing-and-naming-conventions , 같은 ABI 문서 3.2.3절)

### 35-2. 오버플로의 갈래

| 이름 | 무엇이 넘치나 | 약점 번호 |
|---|---|---|
| **스택 버퍼 오버플로** | 스택의 버퍼. 돌아갈 주소나 이웃 변수를 덮는다 | CWE-121 |
| **힙 버퍼 오버플로** | 힙의 버퍼. 이웃 객체나 함수 포인터, 관리 정보를 덮는다 | CWE-122 |
| 하나 차이 오류(off-by-one) | 경계를 한 칸 잘못 센다(`<`와 `<=`) | CWE-193 |
| 정수 오버플로 | 크기를 계산한 값이 넘쳐 작은 수가 되고, 그 크기로 만든 버퍼가 넘친다 | CWE-190 |
| 해제 뒤 사용(use after free) | 넘치는 것이 아니다. 돌려준 메모리를 다시 쓴다(매달린 포인터) | CWE-416 |
| 경계 밖 쓰기 | 위의 여러 가지를 묶는 이름 | CWE-787 |

- **일어나는 까닭**: C와 C++의 배열은 크기를 스스로 확인하지 않고, 길이를 받지 않는 함수가 많다.
- **"스택 오버플로"의 두 뜻**: 버퍼가 넘치는 것과, 끝없는 재귀로 **스택이 바닥나는 것**. CWE는 헷갈리니 앞의 것을 "스택 기반 버퍼 오버플로"라고 부르라고 적었다.
- 출처: https://cwe.mitre.org/data/definitions/121.html , https://cwe.mitre.org/data/definitions/122.html , https://cwe.mitre.org/data/definitions/193.html , https://cwe.mitre.org/data/definitions/190.html , https://cwe.mitre.org/data/definitions/416.html , https://cwe.mitre.org/data/definitions/787.html

### 35-3. 공격의 흐름과 방어의 짝

공격자가 하려는 일을 순서대로 놓고, 어디를 끊는지 보면 방어 이름이 저절로 외워진다.

| 공격자가 하려는 일 | 끊는 방어 | 어떻게 끊나 | 넘어서는 길(원리만) |
|---|---|---|---|
| 1. 버퍼를 넘친다 | **경계를 확인하는 함수, 메모리 안전 언어, _FORTIFY_SOURCE** | 애초에 넘치지 않는다 | |
| 2. 돌아갈 주소를 덮는다 | **스택 카나리** | 함수가 끝날 때 카나리가 바뀌었으면 멈춘다 | 카나리 값이 새어 나가거나, 카나리를 건너뛰어 다른 값을 덮는 경우 |
| 3. 심어 둔 코드로 뛴다 | **NX(DEP, W^X)** | 스택과 힙에서 실행을 막는다 | 이미 있는 코드를 쓴다: **RTL, ROP** |
| 4. 뛸 주소를 알아낸다 | **ASLR + PIE** | 주소를 실행할 때마다 바꾼다 | 주소가 새어 나가는 다른 약점과 함께 쓴다 |
| 5. 함수 표(GOT)를 덮는다 | **RELRO** | 표를 읽기 전용으로 만든다 | |
| 6. 있는 코드 조각을 잇는다 | **섀도 스택, IBT(인텔 CET), CFG(윈도우)** | 돌아갈 주소의 사본과 견주거나, 뛸 수 있는 자리를 제한한다 | |

- **RTL(Return to Libc)**: 코드를 심지 않고 돌아갈 주소를 **이미 있는 라이브러리 함수**로 돌린다. NX가 막지 못한다.
- **ROP(Return Oriented Programming)**: 이미 있는 코드에서 `ret`으로 끝나는 **짧은 조각(가젯)**을 이어 붙여 원하는 일을 하게 한다. 함수를 하나도 부르지 않는다. 2007년 샤참(Shacham)의 논문이 이름을 붙였다. (https://hovav.net/ucsd/dist/geometry.pdf )
- 그래서 방어는 하나로 되지 않는다. **NX는 RTL과 ROP를 부르고, 그것을 ASLR과 섀도 스택이 받는다.**
- 섀도 스택: 호출할 때 돌아갈 주소를 보통 스택과 **앱이 고칠 수 없는 두 번째 스택**에 함께 넣고, 돌아올 때 두 값이 다르면 예외를 낸다. (https://docs.kernel.org/arch/x86/shstk.html )

### 35-4. 보호 기법 하나씩

| 기법 | 누가 거나 | 무엇을 하나 | 켜고 확인하는 법 |
|---|---|---|---|
| **스택 카나리(stack canary, stack cookie)** | **컴파일러** | 버퍼와 돌아갈 주소 사이에 무작위 값을 넣고, 함수가 끝날 때 확인한다. 다르면 `__stack_chk_fail()`로 끝낸다 | gcc `-fstack-protector-strong`. 윈도우 `/GS`(기본 켜짐) |
| **NX, DEP** | **CPU + 운영체제** | 데이터 영역을 실행하지 못하게 표시한다. 어기면 프로그램이 멈춘다 | 링커 `-z noexecstack`. 커널 기록 `NX (Execute Disable) protection: active`. 윈도우 `/NXCOMPAT`(기본 켜짐) |
| **ASLR** | **운영체제** | 스택, 힙, 라이브러리의 시작 주소를 실행마다 바꾼다 | `cat /proc/sys/kernel/randomize_va_space` |
| **PIE** | **컴파일러 + 링커** | 프로그램 자신의 코드도 아무 주소에나 올라가게 만든다. **PIE가 아니면 ASLR이 켜져 있어도 코드 주소는 그대로다** | gcc `-fPIE -pie`. 윈도우 `/DYNAMICBASE`(기본 켜짐) |
| **RELRO** | **링커 + 로더** | 동적 링크에 쓰는 표를 읽기 전용으로 바꾼다 | `-z relro`(부분), `-z relro -z now`(전체) |
| **_FORTIFY_SOURCE** | **컴파일러 + glibc** | 크기를 아는 버퍼에 쓰는 `strcpy`, `memcpy` 등을 검사하는 판으로 바꾼다 | `-O2 -D_FORTIFY_SOURCE=3`(1, 2, 3. 최적화가 켜져 있어야 한다) |

- **RELRO의 두 단계**: 부분은 함수 주소 표(.got.plt)가 **여전히 쓰기 가능**하다. 전체는 시작할 때 주소를 모두 찾아 놓고(지연 바인딩을 끈다) 표 전체를 읽기 전용으로 바꾼다. 시작이 조금 느려진다.
- gcc의 카나리 세 단계: `-fstack-protector`(8바이트 이상의 버퍼나 alloca가 있는 함수), `-strong`(배열이 있거나 지역 변수의 주소를 쓰는 함수까지), `-all`(모든 함수).
- 요즘은 `-fhardened` 하나가 위의 대부분을 켠다(FORTIFY_SOURCE=3, PIE, 전체 RELRO, 카나리 strong, CET 등. gcc 14부터).
- 윈도우에만 있는 이름: **SafeSEH**(32비트 x86만. 예외 처리기의 목록을 만들어 목록 밖으로 뛰지 못하게 한다), **CFG**(간접 호출이 갈 수 있는 함수를 제한한다).
- DEP는 윈도우 XP와 Server 2003에서 들어왔다(샤참의 논문은 XP 서비스팩 2부터라고 적었다). 기본 힙과 스택에서 코드를 실행하면 `STATUS_ACCESS_VIOLATION`이 난다.
- 출처: https://gcc.gnu.org/onlinedocs/gcc/Instrumentation-Options.html , https://best.openssf.org/Compiler-Hardening-Guides/Compiler-Options-Hardening-Guide-for-C-and-C++.html , https://learn.microsoft.com/en-us/windows/win32/memory/data-execution-prevention , https://learn.microsoft.com/en-us/cpp/build/reference/gs-buffer-security-check , https://learn.microsoft.com/en-us/cpp/build/reference/dynamicbase , https://learn.microsoft.com/en-us/cpp/build/reference/safeseh-image-has-safe-exception-handlers , https://learn.microsoft.com/en-us/windows/win32/secbp/control-flow-guard , 커널 기록의 문구 https://github.com/torvalds/linux/blob/master/arch/x86/kernel/setup.c , https://man7.org/linux/man-pages/man7/feature_test_macros.7.html

**randomize_va_space의 값** (시험이 숫자를 묻는다)

| 값 | 무작위로 하는 것 |
|---|---|
| **0** | 하지 않는다 |
| **1** | 스택, mmap(공유 라이브러리), VDSO. PIE 프로그램의 코드 시작도 여기 든다 |
| **2** | 1에 **힙(brk)**까지 더한다. **보통의 기본값** |

- 지금만 켜기 `sysctl -w kernel.randomize_va_space=2`, 계속 켜기 `/etc/sysctl.d/`의 파일에 `kernel.randomize_va_space = 2`.
- 매뉴얼은 옛 프로그램과의 호환 설정(CONFIG_COMPAT_BRK)을 켜고 만든 커널은 기본이 1, 켜지 않은 커널은 2라고 적었다. 1은 2.6.12부터, 2는 2.6.25부터 있다.
- 출처: https://docs.kernel.org/admin-guide/sysctl/kernel.html , https://man7.org/linux/man-pages/man5/proc_sys_kernel.5.html

**실행 파일이 무엇으로 지켜지는지 보기**: `checksec file /bin/ls`는 `RELRO`, `Stack Canary`, `NX`, `PIE`, `FORTIFY` 칸을 차례로 보여 준다(예: `Partial RELRO  Canary Found  NX enabled  PIE Enabled`). `readelf -lW 파일`의 `GNU_STACK` 줄이 `RW`면 스택에서 실행하지 못하고 `RWE`면 실행된다. (https://github.com/slimm609/checksec , https://man7.org/linux/man-pages/man5/elf.5.html . RW와 RWE의 뜻은 elf(5)의 플래그 설명에서 풀이했다)

### 35-5. StackGuard와 StackShield

둘 다 gcc를 고친 것이라 프로그램을 **다시 컴파일**해야 한다. 이름이 비슷해 시험이 짝으로 묻는다.

| | **StackGuard** (1998) | **StackShield** (1999) |
|---|---|---|
| 방법 | 돌아갈 주소 옆에 **카나리**를 놓고 바뀌었는지 본다 | 돌아갈 주소를 넘치지 않는 다른 곳에 **복사해 두고**, 돌아갈 때 그 값을 쓴다 |
| 덮였을 때 | **알아채고** 기록을 남긴 뒤 프로그램을 **멈춘다** | **알아채지 않고** 원래 값으로 돌아가 그대로 이어 간다 |
| 이어진 것 | gcc의 `-fstack-protector`, 윈도우의 `/GS` | 생각은 지금의 섀도 스택과 닮았다(추론) |

- StackShield는 돌아갈 주소만 지킨다. 함수 포인터는 가리키는 영역이 맞는지만 따로 확인한다.
- 출처: StackGuard 논문(USENIX Security 1998) https://www.usenix.org/legacy/publications/library/proceedings/sec98/full_papers/cowan/cowan.pdf , StackShield를 설명한 논문 둘 http://usenix.org/publications/library/proceedings/sec02/full_papers/lhee/lhee_html/node5.html (USENIX Security 2002), https://www.usenix.org/legacy/events/sec01/full_papers/frantzen/frantzen_html/node29.html (USENIX Security 2001), 두 사람이 서로의 차이를 적은 글 https://seclists.org/bugtraq/1999/Sep/74 . StackShield의 원래 누리집은 열어 보지 못했다

### 35-6. 포맷 스트링

- 뜻: 바깥에서 온 글을 **형식 문자열 자리**에 그대로 넣은 것. `printf(name)`이 문제이고 `printf("%s", name)`이 고친 것이다.
- 왜 위험한가: 형식 문자열의 `%x`, `%s`는 스택의 값을 **읽게** 하고, `%n`은 지금까지 찍은 글자 수를 주소에 **쓰게** 한다. 읽기만 하는 줄 알았던 출력 함수가 메모리를 쓴다.
- 자주 나오는 곳: 기록을 남기는 코드(`syslog(LOG_INFO, msg)`, `fprintf(log, msg)`). `printf`만이 아니라 형식을 받는 함수가 모두 해당한다.
- 막기: 형식 문자열을 **상수로** 쓴다. 컴파일러 경고를 오류로 올린다(`-Wformat -Werror=format-security`).
- 약점 번호 CWE-134. 버퍼 오버플로와 다른 점: **버퍼가 넘치지 않는다.** 카나리와 경계 검사로는 막히지 않는다(뒤 문장은 원리에서 끌어낸 추론).
- 출처: https://cwe.mitre.org/data/definitions/134.html , https://man7.org/linux/man-pages/man3/printf.3.html (BUGS)

### 35-7. 위험한 함수와 바꿀 함수

| 위험 | 왜 | 바꿀 것 |
|---|---|---|
| **gets** | 길이를 줄 방법이 없다. **C11에서 언어에서 빠졌다.** 매뉴얼의 첫 줄이 "쓰지 마라"다 | **fgets**(크기를 받는다), gets_s |
| **strcpy, strcat** | 끝(널)을 만날 때까지 쓴다 | snprintf, strlcpy와 strlcat(BSD에서 왔고 glibc는 2.38부터), strcpy_s와 strcat_s(윈도우, C11 부록 K) |
| **sprintf, vsprintf** | 결과의 길이를 모른다 | **snprintf, vsnprintf** |
| **scanf("%s"), sscanf** | 길이 없는 `%s` | `%15s`처럼 **폭을 적는다**, fgets로 읽고 나눈다 |
| getwd | 결과 크기를 모른다. 매뉴얼이 보안 때문에 쓰지 말라고 적었다 | getcwd |
| mktemp, tmpnam | 이름만 만들어 주어 경쟁이 생긴다(36-1). 매뉴얼이 "쓰지 마라"고 적었다 | mkstemp |
| system | 셸을 거친다(66장의 명령 삽입). 권한이 높은 프로그램에서는 PATH를 바꿔치기해 다른 프로그램을 돌리게 할 수 있다 | exec 계열 |

- **strncpy는 안전한 짝이 아니다.** 길이는 지키지만, 원본이 더 길면 **끝에 널을 붙이지 않는다.** 매뉴얼은 이것을 "문자열이 아니라 널로 채운 글자 열"을 만드는 함수라고 부른다. 그래서 `dst[크기-1] = '\0'`을 따로 써야 한다. 교재가 흔히 안전한 함수로 적는 것이라 짚어 줄 만하다.
- 자르는 것이 늘 옳지는 않다. 매뉴얼은 사용자 입력이라면 **자르지 말고 거절하라**고 권한다.
- 출처: https://man7.org/linux/man-pages/man3/gets.3.html , https://man7.org/linux/man-pages/man3/getcwd.3.html , https://man7.org/linux/man-pages/man3/tmpnam.3.html , https://man7.org/linux/man-pages/man3/system.3.html , https://man7.org/linux/man-pages/man3/scanf.3.html , https://man7.org/linux/man-pages/man7/string_copying.7.html , https://wiki.sei.cmu.edu/confluence/display/c/MSC24-C.+Do+not+use+deprecated+or+obsolescent+functions , https://learn.microsoft.com/en-us/cpp/c-runtime-library/security-features-in-the-crt , glibc 2.38의 변경 기록 https://sourceware.org/git/?p=glibc.git;a=blob_plain;f=NEWS;hb=refs/tags/glibc-2.38

### 35-8. 사람이 하는 대책

1. 크기를 확인하고 길이를 받는 함수를 쓴다. 할 수 있으면 메모리 안전 언어(러스트, 자바, 고)로 쓴다
2. 컴파일러의 보호를 모두 켜고, 경고를 오류로 다룬다
3. 정적 분석과 퍼징으로 찾는다(68장)
4. 권한을 줄인다. SUID를 떼고, root로 도는 서비스를 줄인다. 뚫려도 얻는 것이 작아진다
5. 운영체제를 새로 유지하고 ASLR과 NX가 켜졌는지 점검한다

## 36장. 그 밖의 시스템 공격

### 36-1. 레이스 컨디션 (경쟁 상태)

- 뜻: 둘 이상이 같은 것을 동시에 다루는데, 결과가 **누가 먼저 하느냐**에 따라 달라지는 것.
- 보안에서 가장 흔한 꼴이 **TOCTOU(Time Of Check To Time Of Use)**다. **확인한 때와 쓰는 때 사이**에 대상이 바뀐다. 약점 번호 CWE-367. 링크로 바꿔치기하는 것은 CWE-363이고, 링크를 확인하지 않고 따라가는 것은 CWE-59다.
- 이야기로 풀면: SUID가 붙은 프로그램이 `/tmp`의 파일을 "이 사용자가 써도 되나" 확인한다 → 그 틈에 공격자가 그 이름을 `/etc/passwd`를 가리키는 **심볼릭 링크**로 바꾼다 → 프로그램은 root 권한으로 링크를 따라가 쓴다.
- 갖춰져야 하는 것: ① 권한이 높은 프로그램(SUID, root의 배치 작업) ② 공격자가 바꿀 수 있는 자리(`/tmp`처럼 모두가 쓰는 디렉터리) ③ 짐작할 수 있는 파일 이름 ④ 확인과 사용 사이의 틈.
- `access(2)` 매뉴얼은 스스로 "파일을 열어도 되는지 이 호출로 미리 확인하면 보안 구멍이 생기니 피하라"고 적었다.

**막는 법**

| 어디서 | 방법 | 값과 뜻 |
|---|---|---|
| 코드 | **`mkstemp()`**로 임시 파일을 만든다 | 이름의 끝 `XXXXXX`를 무작위로 채우고, **권한 0600**으로, **`O_EXCL`**을 써서 연다. 이름만 주는 `mktemp`, `tmpnam`과 다르다 |
| 코드 | **`O_CREAT \| O_EXCL`** | 이미 있으면 실패한다(EEXIST). **심볼릭 링크도 따라가지 않는다** |
| 코드 | **`O_NOFOLLOW`** | 마지막 이름이 링크면 실패한다(ELOOP). 경로 중간의 링크는 여전히 따라간다 |
| 코드 | 이름이 아니라 **연 파일(디스크립터)**로 확인한다 | `open()` 한 뒤 `fstat()`. 확인과 사용이 같은 대상을 본다(원리에서 끌어낸 추론) |
| 코드 | 확인하지 말고 **권한을 내린 뒤 연다** | 유효 사용자 ID를 실제 사용자로 바꾸고 `open()`. 커널이 확인해 준다. access(2) 매뉴얼이 권하는 방법 |
| 커널 | **`fs.protected_symlinks=1`** | 스티키 비트가 붙은 모두쓰기 디렉터리에서는, 링크의 주인과 따라가는 사람이 같거나 디렉터리 주인과 링크 주인이 같을 때만 따라간다 |
| 커널 | **`fs.protected_hardlinks=1`** | 자기 것이 아니고 읽고 쓸 수도 없는 파일에는 하드 링크를 만들지 못한다 |
| 커널 | `fs.protected_regular`, `fs.protected_fifos` | 1이면 모두쓰기 스티키 디렉터리, 2면 그룹쓰기 스티키 디렉터리까지, 남이 만들어 둔 파일과 FIFO에 쓰는 것을 막는다 |
| 운영 | SUID를 뗀다, `/tmp`를 따로 떼어 `nosuid`로 마운트한다 | 30-3, 32-7 |

- 출처: https://cwe.mitre.org/data/definitions/367.html , https://cwe.mitre.org/data/definitions/363.html , https://cwe.mitre.org/data/definitions/59.html , https://man7.org/linux/man-pages/man2/open.2.html , https://man7.org/linux/man-pages/man3/mkstemp.3.html , https://man7.org/linux/man-pages/man2/access.2.html , https://docs.kernel.org/admin-guide/sysctl/fs.html

### 36-2. 백도어

- 뜻: 정상 인증을 거치지 않고 다시 들어오려고 남긴 길. 개발자가 편하려고 만들어 둔 것(트랩도어, 관리용 뒷문)과 침입자가 심은 것이 있다. 제품에 문서 없는 기능이 든 것은 CWE-912(숨은 기능), 일부러 넣은 나쁜 코드는 CWE-506이다.

| 숨는 자리 | 찾는 법 |
|---|---|
| UID 0인 다른 계정, 새 계정 | `/etc/passwd`의 셋째 칸이 0인 줄(31장) |
| SUID가 붙은 셸 | `find / -perm -4000`(30-4) |
| cron, 시작 스크립트, systemd 서비스 | crontab, `/etc/cron.*`, `systemctl list-unit-files`(32-4) |
| `~/.ssh/authorized_keys`에 넣은 공개키 | 계정마다 파일을 본다 |
| 듣고 있는 포트 | `ss -lntp`, `netstat -lntp`, `lsof -i` |
| **웹셸**: 웹 서버에 올린 스크립트 | 웹 디렉터리의 새 파일, 접근 로그의 낯선 POST(67장). ATT&CK T1505.003 |
| /dev 아래의 보통 파일 | `find /dev -type f`(점검 항목 U-26) |
| 바꿔치기한 명령(ls, ps, login) | 무결성 도구(34-6), 패키지 검증 `rpm -V`, `dpkg --verify` |
| 윈도우의 Run 키, 예약 작업, 서비스 | K-1-2 |
| **가져다 쓴 라이브러리** | xz-utils 5.6.0과 5.6.1(CVE-2024-3094, 2024-03). 관리자 권한을 얻은 사람이 배포 파일에만 심었다. **앞선 조사** |

- 막기: 무결성 기준을 미리 만들고, 나가는 연결도 막고, 침해가 확인된 서버는 **지우고 다시 설치**한다. 흔적 하나를 지웠다고 끝나지 않는다.
- 출처: https://attack.mitre.org/techniques/T1505/003/ , https://cwe.mitre.org/data/definitions/912.html , https://cwe.mitre.org/data/definitions/506.html , https://tukaani.org/xz-backdoor/

### 36-3. 루트킷

- 뜻: **들어온 뒤에 숨는** 도구다. 권한을 얻는 도구가 아니다. 프로그램, 파일, 네트워크 연결, 서비스, 드라이버의 존재를 감춘다(ATT&CK T1014).

| 종류 | 어디에 있나 | 어떻게 숨나 | 알아내기 |
|---|---|---|---|
| **사용자 수준** | 명령 파일이나 라이브러리 | `ls`, `ps`, `netstat`을 고친 것으로 바꾸거나 호출을 가로챈다 | 해시 비교, 깨끗한 명령을 따로 가져와 실행 |
| **커널 수준** | 커널 모듈(LKM), 드라이버 | 시스템 호출의 답을 고친다. **모든 프로그램이 속는다** | 서로 다른 길로 본 것을 견준다(`/proc`과 `ps`의 차이). 믿을 매체로 부팅 |
| **부트킷** | MBR, VBR, 부트로더 | 운영체제보다 먼저 실행된다 | 보안 부팅, TPM의 측정값(24장) |
| 펌웨어, 하이퍼바이저 수준 | 메인보드 펌웨어, 가상화 계층 | 운영체제를 다시 깔아도 남는다 | 펌웨어 서명 확인, 다시 쓰기 |

- **탐지의 원리 두 가지**: ① 깨끗할 때의 **기준과 견준다**(무결성 도구) ② **두 길로 본 결과를 견준다**. chkrootkit의 chkproc은 `/proc`에 있는데 `ps`나 readdir에는 보이지 않는 프로세스를 찾아 커널 모듈 루트킷을 의심한다.
- 도구: chkrootkit, rkhunter(34-6). chkrootkit은 grep, ps, netstat 같은 명령에 기대므로 **그 명령이 바뀌었으면 결과도 믿을 수 없다.** 깨끗한 명령이 든 경로를 지정하는 선택지(-p)가 있다.
- **막기**: 서명된 모듈만 받게 한다(`module.sig_enforce=1`, CONFIG_MODULE_SIG_FORCE), 부팅이 끝나면 모듈을 잠근다(`kernel.modules_disabled=1`. **다시 부팅하기 전에는 되돌리지 못한다**), 커널 잠금(lockdown), 보안 부팅, 커널 주소를 감춘다(`kernel.kptr_restrict`, `kernel.dmesg_restrict=1`).
- **커널 루트킷이 의심되면 그 서버에서 낸 결과를 믿지 않는다.** 디스크를 떼거나 믿을 매체로 부팅해 견준다.
- 출처: https://attack.mitre.org/techniques/T1014/ , https://attack.mitre.org/techniques/T1542/003/ , https://www.chkrootkit.org/README , https://docs.kernel.org/admin-guide/module-signing.html , https://man7.org/linux/man-pages/man7/kernel_lockdown.7.html , https://man7.org/linux/man-pages/man5/proc_sys_kernel.5.html

### 36-4. 자원 고갈

네트워크의 서비스 거부(53장)와 달리, **이미 안에 있는 프로그램이나 사용자**가 서버의 자원을 바닥낸다. 약점 번호 CWE-400(통제하지 않은 자원 소비), CWE-770(한도 없는 할당).

| 바닥나는 것 | 어떻게 | 드러나는 모습 | 막기(값은 K-5) |
|---|---|---|---|
| **디스크 용량** | 큰 파일을 끝없이 쓴다 | `df -h`가 100%, 로그가 끊긴다 | 할당량(quota), /var와 /tmp를 따로 나누기, logrotate |
| **아이노드** | 작은 파일을 수없이 만든다 | 용량은 남았는데 "No space left on device". `df -i`가 100% | 할당량의 아이노드 한도 |
| **메모리** | 끝없이 할당한다 | 스와핑, OOM killer의 기록 | `ulimit -v`, cgroup의 `MemoryMax` |
| **프로세스** | 자신을 끝없이 복제한다(포크 폭탄) | "Resource temporarily unavailable" | **`nproc`**, `ulimit -u`, systemd의 `TasksMax` |
| **열린 파일** | 파일과 소켓을 닫지 않는다 | "Too many open files" | `nofile`, `ulimit -n` |
| CPU | 끝나지 않는 계산 | 부하 평균이 치솟는다 | `cpu`(분), `CPUQuota` |

- 출처: https://cwe.mitre.org/data/definitions/400.html , https://cwe.mitre.org/data/definitions/770.html , https://man7.org/linux/man-pages/man5/systemd.resource-control.5.html , https://man7.org/linux/man-pages/man2/getrlimit.2.html , 오류 문구 https://man7.org/linux/man-pages/man3/errno.3.html

### 36-5. 리버스 엔지니어링과 난독화

- **리버스 엔지니어링(역공학)**: 완성된 프로그램에서 설계와 동작을 거꾸로 알아내는 일. 악성코드 분석, 취약점 찾기, 호환되는 프로그램 만들기에 쓰고, 정품 확인을 없애거나 베끼는 데도 쓰인다.
- 두 갈래: **정적 분석**(실행하지 않고 디스어셈블러와 디컴파일러로 읽는다), **동적 분석**(실행하며 디버거로 본다). 25장과 같은 말이다.

| 막는 방법 | 무엇을 하나 | 예 |
|---|---|---|
| **난독화** | 뜻은 그대로 두고 읽기 어렵게 바꾼다 | 이름 바꾸기(안드로이드의 R8은 `com.example.MyActivity`를 `a.b.a`로 바꾼다), 흐름 꼬기, 문자열 암호화 |
| **패킹** | 실행 파일을 압축하거나 암호화하고, 실행될 때 메모리에서 푼다 | 파일의 모양이 달라져 시그니처 탐지를 피하는 데도 쓰인다(ATT&CK T1027.002) |
| 가상화 보호 | 코드를 전용 가상 머신만 아는 명령으로 바꾼다 | |
| 디버깅 막기, 변조 확인 | 디버거가 붙었거나 파일이 바뀌었으면 멈춘다 | |

- **한계**: 난독화는 **시간을 벌 뿐 막지 못한다.** OWASP의 모바일 기준(MASVS-RESILIENCE)은 난독화와 변조 방지를 **제대로 된 보안 설계의 대신으로 쓰지 말라**고 적었다. 비밀 키를 앱 안에 숨기는 것으로 이어지지 않게 한다.
- **우리 법**: 저작권법 **제101조의4**. 정당하게 이용하는 사람은 **호환에 필요한 정보를 쉽게 얻을 수 없고 꼭 필요할 때, 호환에 필요한 부분에 한해** 허락 없이 역분석을 할 수 있다. 얻은 정보를 호환 말고 다른 목적에 쓰거나 남에게 주거나, 표현이 비슷한 프로그램을 만드는 데 쓸 수는 없다. 따로 제101조의3 제1항 제6호는 정당하게 쓰는 사람이 프로그램의 바탕이 되는 아이디어와 원리를 알아보려고 **조사하고 연구하고 시험할 목적으로 복제**하는 것을 허용한다. (법률 제21595호, 2026-10-29 시행. https://www.law.go.kr/법령/저작권법 )
- 출처: https://attack.mitre.org/techniques/T1027/ , https://attack.mitre.org/techniques/T1027/002/ , https://mas.owasp.org/MASVS/11-MASVS-RESILIENCE/ , https://developer.android.com/topic/performance/app-optimization/enable-app-optimization

## 교재와 달라진 것

출처는 "절"에 적은 곳에 있고, 가장 중요한 것 하나만 여기에 다시 적었다.

### 점검 기준과 비밀번호

| 무엇 | 옛 값(교재) | 지금 값 | 바뀐 때 | 절과 출처 |
|---|---|---|---|---|
| 기반시설 점검 항목의 번호와 수 | 유닉스 72, 윈도우 82, PC 19, DB 24, 웹 28, 클라우드 5 | **유닉스 67, 윈도우 64**, PC 18, DB 26, 웹 애플리케이션 21, 클라우드 19, **웹 서비스 26과 가상화 장비 25는 새로 생김** | 2025-12-24 | 34-1. 고시 제2025-62호 https://www.law.go.kr/행정규칙/주요정보통신기반시설취약점분석·평가기준 |
| SUID 점검의 번호 | U-13 | **U-23** | 같음 | 34-3 |
| root 말고 UID가 0인 계정(U-05), su 제한(U-06), 관리자 그룹(U-08)의 등급 | 중, 하, 하 | **상, 상, 중**(올라감) | 같음 | 34-3 |
| 웹 점검 코드 SF | 세션 고정 | **SSRF** | 같음 | 34-4 |
| 버퍼 오버플로(BO)와 포맷 스트링(FS) | 웹 점검 항목 | 빠짐 | 같음 | 34-4 |
| 개인정보를 다루는 곳의 비밀번호 | 두 종류 10자 또는 세 종류 8자, 반년마다 변경 | 고시에 **숫자가 없다.** 옛 고시(제2021-3호)가 없어졌다 | 안전성 확보조치 기준으로 합쳐질 때 | 18-2. https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준 |
| KISA의 비밀번호 안내 | 세 종류 8자 또는 두 종류 10자 | **두 종류 8자 또는 10자 이상**, 정기 변경을 정하지 않음 | 2019 | 18-2. https://www.kisa.or.kr/2060305/form?postSeq=14 |
| NIST의 비밀번호 | 8자. 섞어 쓰기와 정기 변경을 시키지 말라고 **권함**(2017년 63B 3판의 SHOULD NOT) | 비밀번호만 쓰면 **15자**, 섞기와 정기 변경을 **시켜서는 안 된다**(SHALL NOT) | 2025-07-31(63B-4) | 18-2. https://pages.nist.gov/800-63-4/sp800-63b.html , 앞 판 https://pages.nist.gov/800-63-3/sp800-63b.html |

### 윈도우

| 무엇 | 옛 값 | 지금 값 | 바뀐 때 | 절과 출처 |
|---|---|---|---|---|
| 이벤트 번호 | 528, 529, 624, **517** | **4624, 4625, 4720, 1102** | 비스타, 2008 | 33-8. https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/appendix-l--events-to-monitor |
| 부팅 | NTLDR, NTDETECT.COM, boot.ini | bootmgr, BCD, winload | 비스타, 2008 | 27-2 |
| NTLMv1 | 쓸 수 있음 | **없어짐**(Windows 11 24H2, Server 2025) | 2024 | 27-6, K-1-3 |
| 도메인 컨트롤러의 커버로스 암호 | RC4도 씀 | 기본이 **AES만** | 2026-04-14, 되돌리는 설정은 2026-07에 없어짐 | 27-6 |
| SMB | SMBv1이 켜져 있음 | 기본으로 **설치되지 않음**. SMB 서명이 기본 필수(24H2, 2025) | 2017(1709), 2024 | K-1-5 |
| 계정 잠금의 기본값 | 잠그지 않음(0) | 새로 설치한 클라이언트는 10회로 잠긴다(범위는 28-3) | 2022-10 | 28-3 |
| 서버 지원 | 2012, 2016을 지금 판처럼 다룸 | **2016의 지원이 2027-01-12에 끝난다.** 2012는 유료 연장도 끝남(2026-10-13) | | 27-1 |
| 보안 부팅 인증서 | 2011년 것 | 2023년 것으로 바꿔야 한다 | 2026-06, 2026-10 | 24-5 |
| 이벤트 로그 "90일 지나면 덮어쓰기" | 정할 수 있음 | **정할 수 없다**(2008부터) | 2008 | K-1-4 |

### 유닉스와 리눅스

| 무엇 | 옛 값 | 지금 값 | 바뀐 때 | 절과 출처 |
|---|---|---|---|---|
| 계정 잠금 모듈 | **pam_tally2** | **pam_faillock** | 2020(Linux-PAM 1.5) | 31-5 |
| TCP Wrapper | hosts.allow, hosts.deny로 SSH까지 | OpenSSH 6.7부터 지원 안 함, RHEL 8부터 패키지 없음(데비안은 아직 듣는다). **방화벽이나 AllowUsers**로 | 2014, 2019 | 32-3 |
| /etc/securetty | root의 원격 로그인을 막는 파일 | RHEL 8부터 없음 | 2019 | 31-6 |
| `PermitRootLogin`의 기본값 | yes | **prohibit-password**(키로만) | OpenSSH 7.0 | 31-7. https://man7.org/linux/man-pages/man5/sshd_config.5.html |
| `find -perm +6000` | 된다 | 안 된다. **`-perm /6000`** | 2005 | 30-4 |
| 비밀번호 해시의 기본 | `$1$`, `$6$` | **`$y$`(yescrypt)**가 데비안 11, 페도라 35의 기본 | 2021 | 31-2 |
| SELinux 끄기 | `SELINUX=disabled` | RHEL 9의 커널은 이 설정을 받지 않는다. 커널 인자 `selinux=0` | 2022(RHEL 9) | 24-3 |
| 시간 맞추기 | ntpd, /etc/ntp.conf | **chrony**(RHEL 8부터) | 2019 | 33-7 |
| 로그인 기록 명령 | last, lastb, lastlog | 데비안 13에서 빠짐. wtmpdb, lslogins, lastlog2 | 2025 | 33-1 |
| SSH 로그의 프로그램 이름 | `sshd[번호]` | 일부가 **`sshd-session[번호]`** | OpenSSH 9.8(2024-07) | 33-2 |
| /etc/sysctl.conf | 여기에 적는다 | 데비안 13부터 읽지 않는다. **/etc/sysctl.d/** | 2025 | 32-6 |
| 삼바가 받는 판 | SMBv1부터 | 기본이 **SMB2_02부터** | | K-2-6 |
| dump로 백업 | 레드햇에서 된다 | **RHEL 9부터 dump가 없다.** tar, xfsdump | 2022 | K-3 |
| `gets()` | 위험한 함수 | **언어에서 빠졌다**(C11) | 2011 | 35-7 |

### 인증, 신뢰 하드웨어, 취약점 관리

| 무엇 | 옛 값 | 지금 값 | 바뀐 때 | 절과 출처 |
|---|---|---|---|---|
| RADIUS의 포트 | 1645, 1646 | **1812, 1813** | RFC 2865 | 19-5 |
| TACACS+의 보호 | 자체 난독화만 | **TLS 1.3 위로**, 포트 300 | 2025-12(RFC 9887) | 19-5 |
| 커버로스 4판 | 비교 대상 | 끝났다(MIT, 2006). DES, 3DES, RC4도 폐기 | 2012, 2018 | 19-2, 19-4 |
| TPM 규격 | 1.2, 또는 2.0의 옛 판 | 2.0 v185 | 2026-03 | 24-4 |
| WebAuthn, CTAP | Level 2, 2.1 | **Level 3(2026-08-25), CTAP 2.3(2026-02-26)** | 2026 | 18-4 |
| CVSS | 3.1(기본, 시간, 환경 셋) | **4.0(기본, 위협, 환경, 보충 넷)** | 2023-11 | K-4 |
| SCAP | 1.2, 1.3 | **1.4** | 2026-06-08 | K-4. https://csrc.nist.gov/pubs/sp/800/126/r4/final |
| Tripwire 공개판 | 대표 무결성 도구 | 2018년이 마지막. 활발한 것은 **AIDE** | | 34-6 |
| ScoutSuite | 2027년 출제기준에 새로 들어옴 | **2024-05부터 새 판이 없다** | | 34-5 |

### 곧 바뀌는 것 (2027년 시험 기간에 걸린다)

| 때 | 무엇 | 절 |
|---|---|---|
| **2027-01-12** | Windows Server 2016의 지원 종료(유료 연장은 2030-01-08까지) | 27-1 |
| **2027-05(예정)** | 윈도우 서버가 NTLM 서명을 기본으로 요구 | 27-6 |
| 2027(추론) | RADIUS를 TLS로 감싸는 새 표준(RadSec)이 RFC가 될 것으로 보인다 | 19-5 |
| 정해지지 않음 | 다음 윈도우에서 네트워크 NTLM이 기본으로 꺼짐, Windows Server 2028에서 SMBv1과 WINS와 WMIC가 빠짐 | 27-1, 27-6 |
| 2038년 | utmp, wtmp, btmp, lastlog가 시각을 못 담는다 | 33-1 |

## 흔히 잘못 알려진 것과 헷갈리는 짝

**접근통제와 인증**

- PIN과 비밀번호를 함께 쓰는 것은 **다중 인증이 아니다.** 둘 다 아는 것이다. (18-1)
- **FAR는 남을 받아들이는 비율, FRR은 나를 거절하는 비율**이다. 보안이 중요하면 FAR를 낮추고, 그러면 FRR이 오른다. 둘이 만나는 점이 CER(EER)이다. (18-5)
- **벨-라파둘라는 기밀성, 비바는 무결성.** 규칙이 서로 뒤집힌 모양이다. 벨-라파둘라는 위를 못 읽고 아래에 못 쓰고, 비바는 아래를 못 읽고 위에 못 쓴다. (21-2, 21-3)
- HRU는 "누가 무엇을 얻을 수 있나"를 행렬로, Take-Grant는 그래프로 따진다. HRU의 일반적인 안전성 문제는 풀 수 없다(결정 불가능). (21-6)
- RADIUS는 **비밀번호 칸만** 감추고 TACACS+는 **본문 전체**를 감춘다. RADIUS는 인증과 인가를 합치고, TACACS+는 셋을 나눈다. (19-5)
- 커버로스에서 KDC는 하나의 이름이고 그 안에 AS와 TGS가 있다. TGT는 AS가, 서비스 티켓은 TGS가 준다. (19-2)

**윈도우**

- **SAM은 저장소, LSA는 확인하는 쪽, SRM은 접근할 때마다 검사하는 쪽**이다. (27-4)
- 관리자의 이름을 바꿔도 **RID 500은 그대로**다. (27-5)
- **공유 권한은 네트워크로 올 때만, NTFS 권한은 늘** 본다. 둘이 겹치면 좁은 쪽이다. (28-1)
- **EFS는 파일마다, 사용자마다. BitLocker는 볼륨 전체.** EFS는 켜져 있는 서버에서 다른 계정으로부터, BitLocker는 디스크를 떼어 갔을 때를 막는다. (28-5)
- 4624(그 컴퓨터에 로그온)와 4768(도메인 컨트롤러가 티켓을 줌)은 남는 곳이 다르다. 4697은 보안 로그, 7045는 시스템 로그다. (33-8)
- W-10(마지막 사용자 이름 표시 안 함), W-48(로그온 없이 시스템 종료), W-50(감사할 수 없으면 즉시 종료)은 **켜야 양호인지 꺼야 양호인지**가 서로 다르다. 34-3의 "양호의 요점"을 보고 적는다.
- NetBIOS를 꺼도 445로 파일 공유는 된다. NetBIOS는 인터페이스, NetBEUI는 전송 프로토콜이다. (K-1-5)
- LmCompatibilityLevel은 0~3이 **보내는 쪽**, 4와 5가 **받는 쪽 거부**까지다. (K-1-3)
- 보안 부팅은 **막고**, 측정 부팅은 **적는다**. (24-5)

**유닉스와 리눅스**

- **umask는 빼기가 아니다.** 비트를 끄는 것이다. 파일은 666에서, 디렉터리는 777에서 시작한다. (30-2)
- **ctime은 만든 때가 아니라** 아이노드가 바뀐 때다. (29-1)
- **대문자 S와 T**는 실행 권한이 없는데 특수 비트만 켜진 것이다. (30-3)
- "644 이하"는 숫자의 크기가 아니라 **더 열려 있지 않다**는 뜻이다. (30-5)
- **su는 옮겨 갈 계정의 비밀번호**, **sudo는 내 비밀번호**를 묻는다. (31-6)
- PAM의 **required는 실패해도 끝까지** 가고, **requisite는 바로 끝낸다.** 둘 다 실패면 거절이다. (31-4)
- pwquality의 `dcredit=-1`은 "숫자를 **적어도 하나**"다. 음수가 최소 개수다. (31-3)
- /etc/login.defs의 기간 설정은 **새로 만드는 계정에만** 듣는다. 있는 계정은 `chage`로 바꾼다. (31-3)
- xinetd의 `disable = yes`는 **끈** 것이다. (32-2)
- cron은 일과 요일을 둘 다 적으면 **또는**이다. (32-4)
- syslog는 **숫자가 작을수록 심각**하다. `mail.err`는 err **이상 모두**, `mail.=err`는 err만이다. (33-3, 33-4)
- `icmp_echo_ignore_all=1`은 핑을 **막는** 것이다. (32-6)
- **NFSv4라고 암호화되지 않는다.** `sec=krb5p`나 TLS를 켜야 한다. (32-5)
- exports에서 호스트와 괄호 사이의 **공백 하나**가 모두에게 쓰기를 준다. (K-2-5)
- issue는 로그인 **전**, motd는 로그인 **뒤**. (K-2-3)
- TMOUT는 **초**, csh의 autologout은 **분**. `ulimit -t`는 초, limits.conf의 cpu는 분. (K-2-1, K-5)

**공격과 방어**

- 카나리는 **알아채고 멈추고**, StackShield는 **알아채지 않고 되돌린다**. (35-5)
- NX는 심은 코드를 막지만 **RTL과 ROP는 못 막는다.** ASLR은 PIE가 아닌 프로그램의 코드 주소를 바꾸지 못한다. (35-3, 35-4)
- **strncpy는 안전한 함수가 아니다.** 끝의 널을 보장하지 않는다. (35-7)
- 포맷 스트링은 버퍼가 넘치지 않는다. 카나리로 막히지 않는다. (35-6)
- 루트킷은 권한을 **얻는** 도구가 아니라 들어온 뒤 **숨는** 도구다. (36-3)
- CWE는 갈래, CVE는 하나하나, CVSS는 심각도, EPSS는 확률, KEV는 실제 악용. (K-4)

## 미확인과 불일치

**미확인** (본문에 단정하지 않는다)

| 무엇 | 절 |
|---|---|
| 인증 요소를 넷(지식, 소유, 생체, **행위**)으로 나누는 것의 1차 출처. NIST는 셋으로 나눈다 | 18-1 |
| 하이퍼바이저를 "링 -1"이라고 부르는 것은 비유다. 공식 용어로 확인하지 못했다 | 23-1 |
| 데비안에서 런레벨 2~5가 같았다는 것 | 29-4 |
| 2021년판 상세가이드가 /etc/hosts를 600으로 적었다는 것, 감사 정책의 옛 권고값 | 28-4, 30-5 |
| RHEL 10의 비밀번호 해시 기본값(문서가 열리지 않았다) | 31-2 |
| 솔라리스의 lastlog, AIX의 lastlog와 pacct의 자리 | 33-1 |
| 이벤트 로그 속성 창의 한글 선택지 이름 | K-1-4 |
| SARA의 지금 상태(공식 사이트가 접속을 거절했다) | 34-5 |
| StackShield의 원래 누리집(논문 둘과 만든 사람의 메일링 리스트 글로 확인했다) | 35-5 |

**자료를 받은 방법에 대하여**: 한국인터넷진흥원의 누리집은 자동 요청을 거절할 때가 있다. 조사 초반에 이 누리집의 다섯 페이지(지침 목록 두 쪽, 게시물 22·23·12번)를 브라우저인 것처럼 꾸민 요청으로 받은 일이 있어, 그 파일을 지우고 근거로 쓰지 않았다. 거기서 알게 된 사실(두 상세가이드의 제목과 게시일)은 WebFetch로 정상으로 열어 다시 확인했다. 이 파일에 남은 KISA 자료(2026년판 상세가이드, 2019년 비밀번호 안내서)는 모두 WebFetch로 받은 것이다. 꾸민 요청에만 기댄 사실은 없다.

**불일치** (둘 다 적었다)

| 무엇 | 한쪽 | 다른 쪽 | 절 |
|---|---|---|---|
| 비밀번호의 길이와 정기 변경 | 기반시설 가이드: 90일마다 | NIST: 시키지 않는다. KISA 안내서: 정하지 않음 | 18-2 |
| 비밀번호를 틀릴 수 있는 횟수 | 유닉스 10회, 윈도우 5회(같은 가이드) | NIST 100회 | 18-2 |
| /etc/sudoers의 권한 | 기반시설 가이드 640 | sudo의 기본 0440 | 31-6 |
| cron.allow와 cron.deny가 둘 다 없을 때 | 기반시설 가이드와 레드햇 계열: root만 쓴다 | 데비안: 설정에 따라 다르다 | 32-4 |
| NFSv4의 암호화 | 기반시설 가이드: "암호화되는 v4" | exports(5), 레드햇 문서: 기본은 평문 | 32-5 |
| Windows Server 2025의 SMB 서명 | 새 기능 소개: 양쪽 모두 필수 | 서명 문서: 보내는 쪽만 필수 | K-1-5 |
| map to guest의 기본값 | 삼바 매뉴얼: Never | 데비안의 배포 파일: bad user | K-2-6 |
| Take-Grant의 규칙 수 | 교재: 넷 | 1976년 보고서: 다섯 | 21-6 |
| 이벤트 로그 권장 크기 | 가이드 판단 기준 10,240KB | 같은 항목의 조치 방법 10,204KB(오타로 보임) | K-1-4 |

## 글을 올리기 직전에 다시 볼 것

1. **Windows Server 2016**: 2027-01-12가 지났으면 27장과 28장의 "곧 끝난다"를 "끝났다"로 고친다
2. **NTLM 서명**(2027-05 예정)과 다음 윈도우의 NTLM 차단: 날짜가 밀렸는지 https://techcommunity.microsoft.com/blog/windows-itpro-blog/retiring-ntlm-frequently-asked-questions/4550522
3. **Windows Server 2028**이 정식으로 나왔는지, SMBv1과 WINS와 WMIC가 정말 빠졌는지
4. **RadSec의 RFC 번호**: https://datatracker.ietf.org/doc/draft-ietf-radext-radiusdtls-bis/
5. 기반시설 **고시와 상세가이드의 새 판**(지금은 고시 제2025-62호, 가이드 2026년판)
6. 개인정보의 안전성 확보조치 기준의 비밀번호와 잠금 조항(facts-law.md와 맞춘다)
7. 도구의 판: Nessus(11.0이 시험판이었다), OpenVAS, Trivy, AIDE, chkrootkit. 본문에는 판 번호를 되도록 적지 않는다
8. **ScoutSuite**에 새 판이 나왔는지. 여전히 멈춰 있으면 그대로 적는다
9. WebAuthn Level 4, CTAP 2.3.1, FIDO 생체 요구사항의 새 판
10. OpenSSH의 새 판에서 기본값(PermitRootLogin 등)이 바뀌었는지
11. SCAP 1.4와 CVSS의 새 판. EPSS 모델의 판(앞선 조사에서 v5)

## K. 더 필요한 사실

실기에서 값을 읽고 쓰게 하는 설정이다. 표의 이름과 값은 그대로 옮겨 써도 되게 적었다. 앞 절에 이미 있는 것은 가리키기만 한다.

### K-1. 윈도우의 설정과 명령 (27, 28, 33, 46장)

#### K-1-1. 원격 데스크톱 (3389/TCP, UDP)

정책의 자리: 컴퓨터 구성 → 관리 템플릿 → Windows 구성 요소 → 원격 데스크톱 서비스 → **원격 데스크톱 세션 호스트**. 영어 이름은 문서의 것이고 한글은 풀이다(가이드에 나온 한글 이름은 따옴표로 묶었다).

| 갈래 | 정책(영어 이름) | 값과 기본값 | 권장(W 번호는 가이드, 나머지는 추론) |
|---|---|---|---|
| 연결 | Allow users to connect remotely by using Remote Desktop Services | **기본은 허용 안 함.** 허용하면 **Remote Desktop Users** 그룹(과 관리자)만 들어온다 | 쓰지 않으면 끈다. 관리자 PC의 주소만 방화벽에서 연다 |
| 보안 | "클라이언트 연결 암호화 수준 설정"(Set client connection encryption level) | High(128비트 양방향. **기본**), Client Compatible(클라이언트가 할 수 있는 만큼), Low(**클라이언트에서 서버로 가는 것만** 56비트), FIPS | W-28: **클라이언트 호환 가능(중간) 이상** |
| 보안 | Require user authentication … by using Network Level Authentication(**NLA**) | Server 2012부터 기본으로 강제 | 사용 |
| 보안 | Require use of specific security layer | Negotiate(되면 TLS), RDP(서버를 확인하지 않는다), SSL(TLS) | SSL. 마이크로소프트 문서가 권한다 |
| 보안 | Always prompt for password upon connection | 기본은 저장된 비밀번호 허용 | 사용 |
| 보안 | Require secure RPC communication | 기본은 요구 안 함 | 사용 |
| 세션 시간 제한 | "활성 상태지만 유휴 터미널 서비스 세션에 시간 제한 설정"(Set time limit for active but idle …) | **기본은 무제한** | W-36: **30분 이하** |
| 세션 시간 제한 | Set time limit for disconnected sessions | **기본은 무제한**(끊겨도 프로그램이 계속 돈다) | 짧게 |
| 세션 시간 제한 | Set time limit for active … sessions, End session when time limits are reached | 기본은 무제한, 끊기만 하고 로그오프하지 않음 | 필요에 따라 |

- **암호화 수준의 레지스트리**: `HKLM\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp`의 **MinEncryptionLevel**. **1** 낮음, **2** 클라이언트 호환, **3** 높음, **4** FIPS.
- 같은 키의 **UserAuthentication**이 1이면 NLA를 쓴다. 정책으로 정한 값은 `HKLM\SOFTWARE\Policies\Microsoft\Windows NT\Terminal Services`에 들어간다(fPromptForPassword, fEncryptRPCTraffic, SecurityLayer 등).
- **NLA가 왜 중요한가**: 화면을 띄우기 **전에** 인증한다. 인증하지 않은 사람이 서버의 자원을 쓰거나 로그인 화면의 약점을 건드리지 못한다.
- 암호화 수준 정책은 옛 RDP 자체 암호화에만 듣는다. TLS를 쓰면(security layer가 SSL) TLS가 맡는다.
- **흔적**: 보안 로그의 4624와 4625에서 **로그온 유형 10**(33-8).
- 출처: https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-remotedesktopservices , https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-terminalserver , https://learn.microsoft.com/en-us/windows/win32/termserv/win32-tsgeneralsetting , 기반시설 가이드 W-28, W-36(34-1)

#### K-1-2. 예약 작업과 시작 프로그램

| 보는 곳 | 명령 또는 자리 |
|---|---|
| 예약 작업 전체 | `schtasks /query /fo LIST /v` |
| 작업 하나의 정의 | `schtasks /query /tn "\폴더\이름" /xml` |
| 표나 파일로 | `/fo TABLE`(기본), `/fo CSV`, 제목 줄 없이 `/nh` |
| 로그인할 때 자동 실행 | 레지스트리의 `Run`, `RunOnce`(27-3) |
| 서비스로 자동 실행 | `HKLM\SYSTEM\CurrentControlSet\Services`, `sc query` |
| 화면 | 작업 스케줄러(taskschd.msc), 작업 관리자의 시작 프로그램 |

```text
HostName:        RESKIT01
TaskName:        SecureScript
Next Run Time:   4:00:00 AM , 3/30/2001
Last Result:     0
Task To Run:     C:\WINDOWS\system32\notepad.exe
Run As User:     RESKIT\user01
```

- 위는 옛 공식 문서의 견본에서 볼 줄만 추린 것이다. 판에 따라 줄이 더 있다.
- 살펴볼 것: **Task To Run**(실행하는 파일의 경로. 임시 폴더나 사용자 폴더인가, 인코딩된 긴 명령인가), **Run As User**(실행하는 계정. `NT AUTHORITY\SYSTEM`으로 도는 낯선 작업인가), 처음 보는 **TaskName**.
- **흔적**: 작업을 만들면 4698(고급 감사를 켰을 때), 서비스를 설치하면 4697과 시스템 로그의 7045(33-8).
- 점검 항목: W-37(예약된 작업), W-62(시작 프로그램).
- 출처: https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/schtasks-query , 견본은 https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-xp/bb490996(v=technet.10) , https://learn.microsoft.com/en-us/windows/win32/setupapi/run-and-runonce-registry-keys

#### K-1-3. LAN Manager 인증 수준

보안 옵션 "네트워크 보안: LAN Manager 인증 수준" = `HKLM\System\CurrentControlSet\Control\Lsa`의 **LmCompatibilityLevel**(REG_DWORD).

| 값 | 클라이언트가 보내는 것 | 도메인 컨트롤러가 받는 것 |
|---|---|---|
| 0 | LM과 NTLM | LM, NTLM, NTLMv2 모두 |
| 1 | LM과 NTLM. 협상되면 NTLMv2 세션 보안 | 모두 |
| 2 | NTLM만 | 모두 |
| **3** | **NTLMv2만**(**지금의 기본값**) | 모두 |
| 4 | NTLMv2만 | **LM을 거부** |
| **5** | NTLMv2만 | **LM과 NTLM을 거부**(NTLMv2만 받는다) |

- **읽는 요령**: 0에서 3까지는 **보내는 쪽**만 달라지고, 4와 5에서 비로소 **받는 쪽**이 거부한다. 3으로는 서버가 옛 방식을 계속 받아 준다.
- 권장: 가이드 W-59는 "NTLMv2 응답만 보냄"이면 양호로 본다. 마이크로소프트 문서도 클라이언트가 모두 NTLMv2를 쓸 수 있으면 "NTLMv2 응답만 보냄"을 강하게 권한다. 미국 국방부의 기준(STIG V-254475)은 더 엄격해 **5**를 요구한다.
- **지금은 달라진 것**: **NTLMv1 자체가 Windows 11 24H2와 Server 2025에서 없어졌다.** 그러니 이 판에서는 0이나 1로 두어도 NTLMv1을 쓰지 못한다(뒤 문장은 추론). 폐기 일정은 27-6.
- 함께 묻는 설정: "다음 암호 변경 시 LAN Manager 해시 값 저장 안 함"(NoLMHash). 기본이 사용이다.
- 출처: https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-security-lan-manager-authentication-level , https://support.microsoft.com/en-us/servicing/os/windows/docs/2025/08/upcoming-changes-to-ntlmv1-in-windows-11-version-24h2-and-windows-server-2025 , STIG https://system32.eventsentry.com/stig/viewer/V-254475

#### K-1-4. 이벤트 로그의 크기와 보관

| 무엇 | 값 |
|---|---|
| 정책 "Specify the maximum log file size (KB)" | **보안 로그**: 20,480KB(**20MB, 기본**)부터 2,147,483,647KB(2TB)까지. **응용 프로그램과 시스템 로그**: 1,024KB(1MB)부터 같은 끝까지, 문서에 적힌 기본은 1MB |
| 정책 "Control Event Log behavior when the log file reaches its maximum size" | **켜면 새 이벤트를 버리고 옛 것을 지킨다. 끄면(기본) 옛 것을 덮어쓴다** |
| 정책의 레지스트리 | `HKLM\Software\Policies\Microsoft\Windows\EventLog\Security`(Application, System도 같은 모양) |
| 로그의 실제 설정 | `HKLM\SYSTEM\CurrentControlSet\Services\EventLog\<로그 이름>`(File, MaxSize, Retention, AutoBackupLogFiles) |
| 가이드 W-42 | **10,240KB 이상, 90일 이후 덮어씀** |

- **가이드의 90일은 새 윈도우에서 정할 수 없다.** 가이드 스스로 "2008, 2012, 2016, 2019는 덮어쓰기 날짜 지정 불가능"이라고 적었다. 지금의 속성 창에는 "필요한 경우 이벤트 덮어쓰기", "꽉 차면 보관하고 덮어쓰지 않기", "덮어쓰지 않기" 셋이 있다(세 선택지의 한글 이름은 화면을 열어 보지 못해 **미확인**). 그래서 오래 보관하려면 **중앙 로그 서버로 보내는 것**이 답이다.
- 가이드 W-42의 조치 방법에는 "10,204KB"라고 적혀 있다. 바로 위의 판단 기준이 10,240KB이므로 **오타로 보인다.**

| `wevtutil` 명령 | 하는 일 |
|---|---|
| `wevtutil el` | 로그 이름을 모두 보인다 |
| `wevtutil gl Security` | 그 로그의 설정을 본다(`/f:xml`) |
| `wevtutil sl Security /ms:104857600` | 최대 크기를 정한다. **단위는 바이트**(정책은 KB) |
| `wevtutil sl Security /rt:true /ab:true` | 덮어쓰지 않고, 꽉 차면 자동으로 백업한다(ab가 참이면 rt도 참이어야 한다) |
| `wevtutil qe Security /c:5 /rd:true /f:text` | 최근 것부터 5건을 글자로 본다 |
| `wevtutil epl Security 파일.evtx` | 파일로 내보낸다 |
| `wevtutil cl Security /bu:파일.evtx` | **지운다.** /bu를 주면 지우기 전에 백업한다. 지우면 1102가 남는다 |

`wevtutil gl Application /f:xml`이 보여 주는 설정의 모양(가운데 부분)

```xml
<logging>
  <retention>true</retention>
  <autoBackup>true</autoBackup>
  <maxSize>9000000</maxSize>
</logging>
```

- 읽는 법: **retention**이 false면 옛 것을 덮어쓰고, true면 덮어쓰지 않는다. **autoBackup**이 true면 꽉 찼을 때 파일로 떼어 둔다. **maxSize**는 바이트다. 위의 값은 약 8.6MB라 가이드의 10,240KB(10,485,760바이트)에 못 미친다.
- 출처: https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-eventlogservice , https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/wevtutil

#### K-1-5. NetBIOS, NetBEUI, SMB

| 이름 | 무엇인가 | 라우터를 넘나 | 지금 |
|---|---|---|---|
| **NetBIOS** | 이름, 데이터그램, 세션을 다루는 **응용 프로그램 인터페이스**. 스스로는 전송 프로토콜이 아니다 | 아래에 무엇을 쓰느냐에 달렸다 | 남아 있지만 줄이는 중 |
| **NetBEUI**(NBF) | NetBIOS를 IEEE 802.2(이더넷) 위에서 바로 나르는 **전송 프로토콜**. IBM이 1985년에 냈다 | **못 넘는다**(라우팅 불가) | 윈도우 2000까지만 지원. XP부터 지원하지 않는다 |
| **NBT**(NetBIOS over TCP/IP) | NetBIOS를 TCP/IP 위에서 나른다(RFC 1001, 1002) | 넘는다 | 137~139 |
| **SMB** | 파일과 프린터를 나누는 프로토콜 | 넘는다 | 445로 바로 간다 |

| 포트 | 쓰임 |
|---|---|
| **137/UDP** | NetBIOS **이름** 서비스 |
| **138/UDP** | NetBIOS **데이터그램** |
| **139/TCP** | NetBIOS **세션**(옛 SMB가 이 위에서 돈다) |
| **445/TCP** | **SMB 직접**(NetBIOS 없이. 윈도우 2000부터) |
| 443/UDP | SMB over QUIC |

| SMB의 판 | 나온 때 | 지금 |
|---|---|---|
| **SMBv1**(CIFS) | 옛 윈도우 | Windows 10 1709와 Server 2019부터 기본으로 설치되지 않는다. **워너크라이(2017-05)가 노린 약점(MS17-010)**이 이 판에 있었다. 다음 서버인 Windows Server 2028(지금은 미리 보기)에는 들어 있지 않다 |
| SMBv2 | 비스타, Server 2008 | 쓴다 |
| **SMBv3**(3.1.1까지) | 윈도우 8, Server 2012 | 쓴다. **암호화**를 할 수 있다 |

- **SMBv1 끄기**: 보기 `Get-SmbServerConfiguration | Select EnableSMB1Protocol`, 끄기 `Set-SmbServerConfiguration -EnableSMB1Protocol $false`. 레지스트리는 `HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters`의 **SMB1 = 0**.
- **Windows 11 24H2와 Server 2025에서 바뀐 것**: **SMB 서명이 기본으로 필수**, 방화벽의 기본 규칙에서 NetBIOS 포트(137~139)가 빠짐, 쓸 수 있는 방언의 범위를 정할 수 있음(2.0.2부터 3.1.1).
  - 서명의 범위는 **문서끼리 다르다(불일치)**. 서명만 다룬 문서는 Windows 11 24H2(Enterprise, Pro, Education)는 보내는 쪽과 받는 쪽 모두, **Server 2025는 보내는 쪽만**, Home은 필수가 아니라고 적었다. 새 기능을 소개한 문서는 둘 다 양쪽 모두 필수라고 적었다. 앞의 것이 더 자세하다.
- NetBIOS 끄기(W-20): 네트워크 어댑터 → TCP/IP 속성 → 고급 → **WINS 탭 → "NetBIOS over TCP/IP 사용 안 함"**. 끄면 445로만 통한다.
- 헷갈리는 짝: "NetBIOS를 끄면 파일 공유가 막힌다"는 틀리다. **445로 그대로 된다.** 막으려면 파일 및 프린터 공유를 끄거나 445를 막아야 한다.
- 출처: https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-cifs/b102769b-baef-4fb4-9947-6e2bf218faa6 , https://learn.microsoft.com/en-us/windows/win32/winsock/network-protocol-support-in-windows , https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/direct-hosting-of-smb-over-tcpip , https://www.rfc-editor.org/rfc/rfc1001.txt , https://learn.microsoft.com/en-us/windows-server/storage/file-server/troubleshoot/detect-enable-and-disable-smbv1-v2-v3 , https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-security-hardening , https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-signing , 워너크라이는 https://www.microsoft.com/en-us/msrc/blog/2017/05/customer-guidance-for-wannacrypt-attacks 와 https://learn.microsoft.com/en-us/security-updates/securitybulletins/2017/ms17-010

#### K-1-6. 명령의 출력 읽기

**`net accounts`**: 계정 정책을 한 번에 보인다. 공식 문서에 실린 도메인 컨트롤러의 견본이다(이 견본은 최소 사용 기간이 0이다. 도메인의 기본값은 28-3).

```text
Force user logoff how long after time expires?:       Never
Minimum password age (days):                          0
Maximum password age (days):                          42
Minimum password length:                              7
Length of password history maintained:                24
Lockout threshold:                                    Never
Lockout duration (minutes):                           30
Lockout observation window (minutes):                 30
Computer role:                                        PRIMARY
```

| 줄 | 뜻 | 볼 것(가이드의 기준은 28-3) |
|---|---|---|
| Minimum / Maximum password age | 최소, 최대 사용 기간 | 최소 0이면 바로 되돌려 쓸 수 있다 |
| Minimum password length | 최소 길이 | |
| Length of password history maintained | 기억하는 옛 비밀번호의 수 | |
| **Lockout threshold: Never** | **잠그지 않는다**(임계값 0) | 가장 먼저 지적할 줄이다 |
| Lockout duration | 잠기는 시간 | |
| Lockout observation window | 실패 횟수를 다시 0으로 돌리는 시간 | |
| Computer role | WORKSTATION, SERVER, PRIMARY(도메인 컨트롤러) | |

- 바꾸기: `net accounts /minpwlen:8 /maxpwage:90 /minpwage:1 /uniquepw:12`. 잠금 값은 보안 정책(secpol.msc)에서 정한다.

**`net user 이름`**: 계정 하나를 본다. 그냥 `net user`는 계정 이름의 목록이다.

```text
User name                    User01
Account active               Yes
Account expires              Never
Password last set            11/5/2020 1:57:43 PM
Password expires             12/17/2020 1:57:43 PM
Password required            Yes
User may change password     Yes
Last logon                   Never
Local Group Memberships
Global Group memberships     *Domain Users
```

- 볼 줄: **Account active**(안 쓰는 계정이 Yes인가), **Password required**(No면 빈 비밀번호가 된다), **Password expires**(Never면 만료가 없다), **Last logon**(오래 안 쓴 계정), **Local Group Memberships**(`*Administrators`가 있는가).
- 계정 만들기 `net user 이름 비밀번호 /add`, 끄기 `net user guest /active:no`, 지우기 `/delete`.

**`net localgroup Administrators`**: 관리자 그룹에 든 계정의 목록. 모르는 이름이 있으면 그것이 답이다. 더하기 `net localgroup 그룹 이름 /add`, 빼기 `/delete`. 그냥 `net localgroup`은 그룹 이름의 목록이다.

**`net share`**: 공유 이름, 실제 경로, 설명의 세 칸이다.

```text
Share name   Resource                        Remark
-------------------------------------------------------------------------------
ADMIN$       C:\windows                      Remote Admin
C$           C:\                             Default share
IPC$                                         Remote IPC
public       C:\public
```

- 이름이 **`$`로 끝나면 숨은 공유**다. 목록에 안 보일 뿐 접근은 된다. `C$`, `ADMIN$`은 기본 공유(28-2)이고 `public`은 사람이 만든 것이다. 지우기 `net share public /delete`.

**`icacls 경로`**: `이름:(물려받기)(권한)`의 모양이다.

| 글자 | 뜻 | 글자 | 뜻 |
|---|---|---|---|
| **F** | 모든 권한 | **(I)** | 부모에게서 **물려받은** 것 |
| **M** | 수정 | **(OI)** | 안의 파일에 물려준다 |
| **RX** | 읽기와 실행 | **(CI)** | 안의 폴더에 물려준다 |
| **R** | 읽기 | (IO) | 물려주기만 하고 자신에게는 안 듣는다 |
| **W** | 쓰기 | (NP) | 한 단계만 물려준다 |
| D | 지우기 | N | 권한 없음 |

- 읽는 연습: `BUILTIN\Administrators:(I)(OI)(CI)(F)`는 "관리자 그룹이 모든 권한을 가졌고, 부모에게서 물려받았고, 안의 파일과 폴더에도 물려준다"다. `Everyone:(F)`가 보이면 취약하다.
- 주기 `icacls 폴더 /grant 사용자:(OI)(CI)R`, 빼기 `/remove 사용자`, 막기 `/deny`, 물려받기 끊기 `/inheritancelevel:d`(지금의 권한을 복사해 두고 끊는다. r은 지우고 끊는다), 저장 `/save 파일 /t`.
- 옛 이름은 `cacls`다.

**`auditpol /get /category:*`**: 지금 **실제로 적용된** 감사 정책을 하위 범주까지 보인다.

```text
System audit policy
Category/Subcategory                    Setting
Logon/Logoff
  Network Policy Server                 Success and Failure
```

- 오른쪽 칸은 `Success`, `Failure`, `Success and Failure`, `No Auditing` 넷이다.
- **secpol.msc와 다르게 보일 수 있다.** secpol.msc는 로컬 정책 파일에 적힌 것을, auditpol은 지금 적용된 것을 보인다. 확인은 auditpol로 한다.
- 켜기 `auditpol /set /subcategory:"Logon" /success:enable /failure:enable`.

- 출처: https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-not-compliant-on-premises-ad-pwd-policy (net accounts와 net user의 견본), https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/net-commands-on-operating-systems , https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/cc725622(v=ws.11) (net localgroup), https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/net-user , https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/icacls , https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/auditpol-get , https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ , https://learn.microsoft.com/en-us/troubleshoot/windows-client/networking/802-1x-authentication-issues-troubleshooting (auditpol의 견본)

### K-2. 유닉스와 리눅스의 설정과 명령 (29~32장)

#### K-2-1. 환경 변수와 시작 파일

**배시가 읽는 순서**

| 셸 | 읽는 파일(순서대로) |
|---|---|
| **로그인 셸**(콘솔, SSH로 들어왔을 때) | ① `/etc/profile` ② `~/.bash_profile`, `~/.bash_login`, `~/.profile` 가운데 **처음 만나는 하나만** |
| 로그인이 아닌 대화형 셸(터미널 창, `bash`) | `~/.bashrc` |
| 스크립트 | 환경 변수 `BASH_ENV`가 가리키는 파일(있을 때만) |
| 로그인 셸이 끝날 때 | `~/.bash_logout` |

| 셸 | 모두에게 | 사용자마다 |
|---|---|---|
| sh | /etc/profile | ~/.profile |
| **bash** | /etc/profile, /etc/bash.bashrc(데비안) | ~/.bash_profile, ~/.bashrc |
| ksh | /etc/profile | ~/.profile, ~/.kshrc |
| csh | /etc/csh.cshrc, /etc/csh.login | ~/.cshrc, ~/.login |

**점검할 값**

| 무엇 | 설정 | 기준 |
|---|---|---|
| **세션 시간 제한** | bash, sh, ksh: `/etc/profile`에 `TMOUT=600`과 `export TMOUT`. csh: `/etc/csh.cshrc`나 `/etc/csh.login`에 `set autologout=10` | **600초(10분) 이하**(U-12). **TMOUT는 초, autologout은 분**이다 |
| **PATH의 "."** | `echo $PATH` | **맨 앞이나 중간에 `.`이 없어야 한다**(U-14). 가이드는 맨 뒤로 옮기거나 지우라고 한다 |
| 환경 파일의 권한 | `ls -al ~/.bash_profile`, 고치기 `chmod o-w 파일` | 소유자는 root나 그 계정, **소유자만 쓰기**(U-24) |
| 볼 파일의 이름 | .profile .kshrc .cshrc .bashrc .bash_profile .login .exrc .netrc | U-24 |
| umask | `/etc/profile`의 `umask 022`, `/etc/login.defs`의 `UMASK 022` | **022 이상**(U-30, 30-2) |

- **PATH의 "."이 왜 위험한가**: 공격자가 `/tmp`에 `ls`라는 이름의 파일을 두고, root가 그 폴더에서 `ls`를 치기를 기다린다. "."이 앞에 있으면 진짜 `ls`보다 먼저 실행된다.
- **빈칸도 "."이다.** `PATH=:/usr/bin`이나 `/usr/bin::/bin`처럼 콜론 사이가 비었거나 처음과 끝이 콜론이면 배시는 **지금 폴더**로 읽는다. 눈에 안 띄어서 실기 문제로 좋다.
- TMOUT는 배시가 **프롬프트에서 입력을 기다리는 시간**이다. 편집기나 `top`이 도는 동안에는 재지 않는다(매뉴얼의 뜻에서 끌어낸 추론). SSH 연결을 끊는 `ClientAliveInterval`(31-7)과 다르다.
- 출처: https://man7.org/linux/man-pages/man1/bash.1.html , https://manpages.debian.org/trixie/tcsh/tcsh.1.en.html (autologout), 기반시설 가이드 U-12, U-14, U-24, U-30(34-1)

#### K-2-2. 주인 없는 파일과 모두가 쓸 수 있는 파일

명령은 30-4에 있다. 여기에는 왜 찾고 어떻게 고치는지만 적는다.

| 찾는 것 | 왜 위험한가 | 고치기 |
|---|---|---|
| **주인 없는 파일**(`-nouser`, `-nogroup`) (U-15) | 지운 계정의 UID를 **새 계정이 물려받으면** 그 사람이 파일의 주인이 된다. 침입자가 남긴 것일 수도 있다 | `chown 새주인 파일` 또는 지우기 |
| **모두가 쓸 수 있는 파일**(`-perm -2`) (U-25) | 누구나 고칠 수 있다. root가 실행하는 스크립트라면 곧 권한 상승이다 | `chmod o-w 파일` |

- `ls -l`에서 소유자 칸에 **이름 대신 숫자**(예: `1007`)가 보이면 주인이 없는 파일이다.
- 심볼릭 링크는 늘 `rwxrwxrwx`로 보이므로 `-type f`나 `! -type l`로 뺀다. `/tmp`처럼 스티키 비트가 붙은 디렉터리는 `-type d -perm -2 ! -perm -1000`으로 **스티키가 없는 것만** 찾는다.
- 출처: https://man7.org/linux/man-pages/man1/find.1.html , 기반시설 가이드 U-15, U-25

#### K-2-3. 버전 알아내기와 배너 줄이기

| 알아낼 것 | 명령 | 출력의 모양 |
|---|---|---|
| 커널 | `uname -r`, 전체 `uname -a` | `6.12.0-55.el10.x86_64` 같은 문자열 |
| 배포판 | `cat /etc/os-release` | `NAME=`, `ID=`, **`VERSION_ID=`**, `PRETTY_NAME=` 줄 |
| 패키지 | `rpm -q 이름`, `dpkg -l 이름` | |

| 파일 | 보이는 때 | 볼 것 |
|---|---|---|
| **/etc/issue** | **로그인 전**, 콘솔 | `\S`(배포판), `\r`(커널 판), `\v`, `\m`, `\n`(호스트 이름) 같은 표시가 있으면 **버전이 새어 나간다.** 지운다 |
| **/etc/issue.net** | 로그인 전, **네트워크**(텔넷, SSH의 Banner) | 버전 정보를 빼고 경고문을 적는다 |
| **/etc/motd** | **로그인 뒤** | 경고문, 공지 |
| sshd_config의 **Banner** | 인증 전 | `Banner /etc/issue.net`. **기본은 없음** |
| vsftpd.conf의 `ftpd_banner` | FTP에 붙을 때 | U-53, U-62(61장) |

- 외우는 법: **issue는 들어가기 전, motd는 들어간 뒤.**
- 경고문을 다는 까닭은 두 가지다. 버전을 알려 주지 않고, "허가된 사람만 쓴다"고 알려 **나중에 책임을 묻기 쉽게** 한다(뒤의 것은 널리 쓰는 설명이고, 가이드 U-62의 목적과 같은 방향이다).
- SSH는 배너를 없애도 접속할 때 프로토콜 문자열(`SSH-2.0-OpenSSH_…`)을 보낸다. sshd_config의 `VersionAddendum`은 거기에 **덧붙이는** 설정이라 판을 숨기지 못한다.
- 출처: https://man7.org/linux/man-pages/man5/issue.5.html , https://man7.org/linux/man-pages/man8/agetty.8.html (역슬래시 표시), https://man7.org/linux/man-pages/man5/motd.5.html , https://man7.org/linux/man-pages/man5/os-release.5.html , https://man7.org/linux/man-pages/man5/sshd_config.5.html , 기반시설 가이드 U-53, U-62

#### K-2-4. 패치 확인과 적용 (U-64)

| 하는 일 | 레드햇 계열(dnf) | 데비안 계열(apt) |
|---|---|---|
| 목록 새로 받기 | (자동) | **`apt update`** |
| 올릴 것 보기 | `dnf check-update` | `apt list --upgradable` |
| **보안 공지만 보기** | **`dnf updateinfo list updates security`** | 보안 저장소(`trixie-security` 같은 이름)에서 온 것을 본다 |
| 공지 하나를 자세히 | `dnf updateinfo info RHSA-2019:0997` | |
| **보안 패치만 적용** | **`dnf update --security`** | `unattended-upgrades`(보안 저장소만 자동으로) |
| 공지 하나만 적용 | `dnf update --advisory=RHSA-…` | |
| 모두 올리기 | `dnf upgrade` | `apt upgrade`(지우지 않는다), `apt full-upgrade`(필요하면 지운다) |
| 다시 켜야 할 것 | `dnf needs-restarting` | |

```text
# dnf updateinfo list updates security
RHSA-2019:0997 Important/Sec. platform-python-3.6.8-2.el8_0.x86_64
RHSA-2019:0990 Moderate/Sec.  systemd-239-13.el8_0.3.x86_64
```

- 읽는 법: **공지 번호**(RHSA는 보안, RHBA는 버그, RHEA는 기능), **심각도/갈래**(심각도는 Low, Moderate, Important, Critical), **패키지와 판**. 공지 번호로 `updateinfo info`를 하면 CVE 번호가 나온다.
- 데비안의 견본: `openssl/trixie-security 3.5.4-1 amd64 [upgradable from: 3.5.1-1]`. 이름/저장소, 새 판, 구조, 지금 판의 차례다(모양은 apt의 소스에서 확인했고 판 번호는 만든 예다).
- **헷갈리는 짝**: `apt update`는 **목록만** 받고, `apt upgrade`가 실제로 설치한다. 레드햇의 `dnf update`는 곧바로 설치한다.
- 새 dnf5(페도라)에서는 `dnf advisory`가 본이름이고 `updateinfo`는 호환용 별명이다.
- 출처: https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html-single/managing_and_monitoring_security_updates/index , https://access.redhat.com/articles/2130961 , https://dnf.readthedocs.io/en/latest/command_ref.html , https://dnf5.readthedocs.io/en/latest/commands/advisory.8.html , https://manpages.debian.org/trixie/apt/apt.8.en.html , https://salsa.debian.org/apt-team/apt/-/raw/main/apt-private/private-output.cc , https://wiki.debian.org/UnattendedUpgrades

#### K-2-5. NFS의 exports

`/etc/exports`의 한 줄: **`내보낼 디렉터리 허용할 곳(옵션,옵션) 허용할 곳(옵션)`**

```text
/home/example   host1(ro,root_squash)
/projects       192.0.2.0/24(rw,root_squash,sync) *.example.com(ro)
```

| 옵션 | 뜻 | 기본 |
|---|---|---|
| **ro** / rw | 읽기만 / 읽고 쓰기 | **ro** |
| **root_squash** | 클라이언트의 **root(UID 0)를 익명 사용자(nobody)로** 바꾼다 | **기본** |
| **no_root_squash** | 바꾸지 않는다. **클라이언트의 root가 서버의 root가 된다. 가장 위험한 설정** | |
| all_squash | 모든 사용자를 익명으로 바꾼다. 공개 자료실에 쓴다 | no_all_squash |
| anonuid=, anongid= | 익명 사용자의 번호를 정한다 | |
| **secure** / insecure | 1024보다 작은 포트에서 온 요청만 받는다 / 가리지 않는다 | **secure** |
| **sync** / async | 디스크에 쓴 뒤에 답한다 / 쓰기 전에 답한다(빠르지만 자료를 잃을 수 있다) | **sync** |
| **sec=** | sys(주소와 UID만 믿는다), krb5(인증), krb5i(무결성까지), **krb5p(암호화까지)** | **sys** |
| xprtsec= | none(TLS 없이도 받는다), tls(암호화), mtls(암호화하고 클라이언트의 인증서도 본다) | **none:tls:mtls**(셋 다 받는다). 그래서 `xprtsec=tls`나 `mtls`로 적어야 평문이 막힌다 |
| no_subtree_check | 하위 디렉터리 검사를 하지 않는다 | 기본 |

- **공백 하나가 뜻을 뒤집는다.** `/projects client(rw)`는 client만 읽고 쓴다. **`/projects client (rw)`**는 client에게는 **읽기만**, **나머지 모든 호스트에게 읽고 쓰기**를 준다. 실기에 내기 좋은 함정이다.
- 허용할 곳을 적는 법: 호스트 이름, IP 주소, `192.0.2.0/24`, `*.example.com`, `@그룹`. `*`만 쓰면 모두다.
- root_squash는 **UID 0만** 바꾼다. 다른 계정은 번호가 같으면 그대로 통한다. 클라이언트에서 UID 1000을 만들면 서버의 UID 1000으로 보인다(`sec=sys`일 때).

| 명령 | 하는 일 |
|---|---|
| `exportfs -ra` | exports를 다시 읽어 적용한다 |
| `exportfs -v` | 지금 내보낸 것과 옵션을 보인다 |
| `showmount -e 서버` | 그 서버가 내보낸 목록을 본다. 공격자도 이것으로 살핀다 |

- 가이드: 쓰지 않으면 끈다(U-39), 쓰면 허용할 곳을 적고 설정 파일은 root 소유에 644 이하(U-40), 익명 접근을 막는다(U-35). 솔라리스는 `/etc/dfs/dfstab`의 `share -F nfs -o …`다.
- 출처: https://man7.org/linux/man-pages/man5/exports.5.html , https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/configuring_and_using_network_file_services/deploying-an-nfs-server_configuring-and-using-network-file-services , https://man7.org/linux/man-pages/man8/exportfs.8.html , https://man7.org/linux/man-pages/man8/showmount.8.html , 기반시설 가이드 U-35, U-39, U-40

#### K-2-6. 삼바의 smb.conf

자리는 `/etc/samba/smb.conf`다. `[global]`이 전체 설정, `[이름]`이 공유 하나다. 문법 확인은 `testparm`.

```ini
[global]
   security = user
   map to guest = Never
   server min protocol = SMB2_02

[project]
   path = /srv/project
   valid users = alice, @dev
   read only = yes
   write list = alice
   guest ok = no
   hosts allow = 192.0.2.
```

| 설정 | 자리 | 뜻 | 기본 |
|---|---|---|---|
| **guest ok** (= public) | 공유 | **yes면 비밀번호 없이** 붙는다. 손님 계정의 권한으로 | **no** |
| **map to guest** | global | 인증에 실패한 사람을 손님으로 받을지. **Never**(거절), **Bad User**(없는 계정이면 손님으로), **Bad Password**(비밀번호가 틀려도 손님으로. 가장 위험) | **Never** |
| guest account | global | 손님에게 줄 유닉스 계정 | nobody |
| **valid users** | 공유 | 들어올 수 있는 사람. `@그룹`. **비어 있으면 누구나** | 비어 있음 |
| invalid users | 공유 | 막을 사람. 둘 다 적혀 있으면 **막는 쪽이 이긴다** | 비어 있음 |
| read only (반대말 writeable) | 공유 | 읽기만 | **yes** |
| write list | 공유 | read only여도 쓸 수 있는 사람 | 비어 있음 |
| hosts allow, hosts deny | 둘 다 | 주소로 가린다. 겹치면 **허용이 이긴다** | 없음 |
| browseable | 공유 | 목록에 보일지. **no여도 접근은 막지 않는다** | yes |
| server min protocol | global | 받을 가장 낮은 판 | **SMB2_02**(SMBv1은 안 받는다) |

- **guest ok와 map to guest를 함께 읽는다.** 손님이 들어오려면 공유에 `guest ok = yes`가 있어야 하고, `map to guest`가 그 사람을 손님으로 넘겨 주어야 한다. **데비안의 배포 파일은 `map to guest = bad user`로 적혀 있다**(매뉴얼의 기본값과 다르다). 그래서 데비안에서는 `guest ok = yes` 한 줄로 공유가 열린다.
- 가이드 U-35의 삼바 항목은 `guest ok`를 `no`로 고치라고 한다(가이드에 적힌 확인 명령은 `guset ok`로 오타가 있다).
- 출처: https://manpages.debian.org/trixie/samba-common-bin/smb.conf.5.en.html , https://salsa.debian.org/samba-team/samba/-/raw/master/debian/smb.conf , 기반시설 가이드 U-35

### K-3. 백업 명령 (79장, 실기)

**증분과 차등**(말뜻은 79장): 증분은 **바로 앞 백업** 뒤로 바뀐 것만, 차등은 **마지막 전체 백업** 뒤로 바뀐 것을 모두 담는다.

#### tar

| 명령 | 하는 일 |
|---|---|
| `tar -czf home.tar.gz /home` | 묶고(c) gzip으로 줄인다(z). f 뒤가 파일 이름 |
| `tar -tzf home.tar.gz` | 안을 들여다본다 |
| `tar -xzpf home.tar.gz -C /restore` | 푼다. **p는 권한을 그대로**(root는 기본으로 켜져 있다) |
| `tar -df home.tar` | 묶음과 지금 파일을 견준다 |
| **`tar -g 상태파일 -cf full.tar /home`** | 증분 백업. `-g`는 **`--listed-incremental`** |

- **증분이 되는 원리**: `-g`에 준 **상태 파일(스냅숏 파일)**에 무엇을 담았는지 적어 둔다. 파일이 **없으면 전체(레벨 0)**이고, **있으면 그 뒤로 바뀐 것만** 담고 상태 파일을 고친다.

```bash
tar -g /var/log/home.snar -cf home.0.tar /home     # 첫날: 상태 파일이 없으니 전체
tar -g /var/log/home.snar -cf home.1.tar /home     # 다음 날: 바뀐 것만(증분)
```

- **차등으로 하려면** 레벨 0의 상태 파일을 복사해 두고 날마다 **그 사본**을 쓴다. 상태 파일이 고쳐지지 않으니 늘 전체 백업이 기준이 된다.
- 되살리기: 전체부터 **순서대로** 푼다. `tar -g /dev/null -xf home.0.tar`, 이어서 `home.1.tar`. **증분을 풀면 그때 없던 파일을 지운다.** 지금 쓰는 디렉터리에 바로 풀면 안 되는 까닭이다.
- 출처: https://www.gnu.org/software/tar/manual/html_node/Incremental-Dumps.html , https://man7.org/linux/man-pages/man1/tar.1.html

#### rsync

`rsync -a --delete /data/ backup@192.0.2.10:/backup/data/`

| 옵션 | 뜻 |
|---|---|
| **-a** | 하위 폴더, 링크, 권한, 시각, 그룹, 소유자, 장치 파일까지 그대로(`-rlptgoD`). **ACL(-A), 확장 속성(-X), 하드 링크(-H)는 들어 있지 않다** |
| **--delete** | 원본에 없는 파일을 받는 쪽에서 지운다. **실수로 지운 것도, 랜섬웨어가 망가뜨린 것도 그대로 따라간다**(뒤의 말은 추론) |
| -n | 해 보기만 한다. `--delete`를 쓰기 전에 꼭 한다 |
| -c | 크기와 시각 대신 **내용의 체크섬**으로 견준다. 느리다 |
| --link-dest=앞백업 | 바뀌지 않은 파일은 앞 백업에 하드 링크로 건다. 날마다 전체처럼 보이면서 자리는 조금만 쓴다 |

- **끝의 `/`가 뜻을 바꾼다**: `/data/`는 "안의 것", `/data`는 "그 폴더째"다.
- 출처: https://man7.org/linux/man-pages/man1/rsync.1.html

#### dump와 restore

| 레벨 | 담는 것 |
|---|---|
| **0** | **전체** |
| **1 이상** | **자기보다 낮은 레벨의 마지막 백업** 뒤로 바뀐 것 |

- 예: 일요일 0, 월요일 3, 화요일 5, 수요일 2. 화요일(5)은 월요일(3) 뒤로 바뀐 것을 담고, **수요일(2)은 일요일(0) 뒤로 바뀐 것을 모두** 담는다. 되살릴 때는 0과 2만 있으면 된다.
- **증분처럼**: 0, 1, 2, 3으로 올린다. **차등처럼**: 0, 1, 1, 1로 되풀이한다(레벨의 뜻에서 끌어낸 것).
- 명령: `dump -0u -f /dev/st0 /home`(u는 기록을 남긴다. 기록 파일은 옛 책과 BSD에서 **/etc/dumpdates**, 데비안은 /var/lib/dumpdates), 되살리기 `restore -rf /dev/st0`(전체), `restore -if`(골라서).
- **/etc/fstab의 다섯째 칸**이 dump가 백업할지를 정하는 숫자다(0이면 하지 않는다). 여섯째 칸은 fsck의 순서다.
- **지금은**: dump는 ext2, ext3, ext4에서만 된다. **RHEL 9부터 dump 명령이 빠졌고** 레드햇은 tar, dd, bacula를 권한다(restore는 남아 있다). XFS에서는 `xfsdump -l 레벨 -f 파일 /data`와 `xfsrestore`를 쓰고 **레벨은 0부터 9까지**다. 데비안의 dump는 9보다 큰 레벨도 받는다.
- 출처: https://manpages.debian.org/trixie/dump/dump.8.en.html , https://man.freebsd.org/cgi/man.cgi?query=dump&sektion=8 , https://manpages.debian.org/trixie/dump/restore.8.en.html , https://man7.org/linux/man-pages/man8/xfsdump.8.html , https://man7.org/linux/man-pages/man5/fstab.5.html , https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/8.10_release_notes/deprecated-functionality

### K-4. 취약점의 이름표와 점수 (34, 68, 75장)

| 이름 | 무엇에 붙이나 | 누가 | 예 |
|---|---|---|---|
| **CVE** | **실제 제품에서 드러난 취약점 하나** | CVE 프로그램(미국 CISA가 돈을 대고 MITRE와 이사회가 함께 이끈다. 번호는 **CNA**라는 기관들이 준다) | CVE-2021-44228 |
| **CWE** | **약점의 갈래.** 취약점을 낳을 수 있는 잘못의 종류 | MITRE | CWE-121(스택 버퍼 오버플로), CWE-79(XSS) |
| **CVSS** | 취약점의 **심각한 정도**(0.0~10.0) | FIRST | 9.8 Critical |
| **EPSS** | **30일 안에 공격이 관측될 확률**(0~1) | FIRST | 0.94 |
| **KEV** | **실제로 악용된** 취약점의 목록. 있다, 없다 둘뿐이다 | 미국 CISA | |
| **CPE** | 제품의 이름표 | NIST | `cpe:/o:fedoraproject:fedora:32` |
| **CCE** | 설정 항목의 이름표 | NIST | |

- **한 줄로 가르기**: CWE는 **병의 종류**, CVE는 **환자 한 사람**, CVSS는 **얼마나 아픈가**, EPSS는 **곧 나빠질 확률**, KEV는 **이미 앓은 사람의 명단**이다.
- 헷갈리는 짝: **CVSS가 높다고 먼저 고치는 것이 아니다.** CVSS의 기본 점수는 심각도이지 위험이 아니다(FIRST의 사용자 안내서). KEV에 있으면 점수가 낮아도 먼저 고친다.
- EPSS v5, KEV의 수, CISA의 BOD 26-04(고치는 기한), SSVC, NVD가 2026-04-15에 모든 CVE를 분석하던 방식을 그만둔 것은 **앞선 조사**에 있다: `.claude/study/security/facts-defense.md`의 B-1부터 B-8.

**CVSS 3.1과 4.0**

| | 3.1 | **4.0**(2023-11, 지금 판) |
|---|---|---|
| 지표 묶음 | 기본(Base), **시간(Temporal)**, 환경(Environmental) **셋** | 기본, **위협(Threat)**, 환경, **보충(Supplemental)** **넷** |
| 공격이 얼마나 쉬운가 | AV, AC, PR, UI | AV, AC, **AT(공격 요건)**, PR, UI |
| UI의 값 | None, Required | None, **Passive, Active** |
| 다른 시스템까지 번지나 | **범위(Scope)** 지표: U, C | **Scope를 없애고** 취약한 시스템(VC, VI, VA)과 **뒤따르는 시스템**(SC, SI, SA)의 영향을 따로 매긴다 |
| 시간에 따라 바뀌는 것 | E, RL, RC | **E(악용 성숙도) 하나** |
| 점수에 안 들어가는 정보 | 없음 | 보충 여섯: 안전, 자동화 가능, 복구, 가치 밀도, 대응에 드는 힘, 제공자의 긴급도 |
| 점수의 이름 | | **CVSS-B, CVSS-BT, CVSS-BE, CVSS-BTE**(무엇까지 넣었나) |

| 점수 | 등급(3.1과 4.0이 같다) |
|---|---|
| 0.0 | None |
| 0.1 ~ 3.9 | Low |
| 4.0 ~ 6.9 | Medium |
| 7.0 ~ 8.9 | High |
| **9.0 ~ 10.0** | **Critical** |

- 벡터 읽기(3.1): `CVSS:3.1/AV:N/AC:L/PR:N/UI:N/S:U/C:H/I:H/A:H`는 "네트워크로, 쉽게, 권한 없이, 사용자가 아무것도 안 해도 되고, 범위는 그대로, 기밀성·무결성·가용성이 모두 크게 상한다"다. AV의 값은 N(네트워크), A(인접), L(로컬), P(물리)다.
- 등급표는 3.0 규격에서 들어왔다. **2.0 안내서에는 등급 이름이 없다.** 옛 자료의 점수와 섞어 읽지 않는다. 4.0은 2023년 11월에 나왔다.

**OVAL과 SCAP**

- **SCAP(Security Content Automation Protocol)**: 보안 설정과 취약점 정보를 기계가 읽고 주고받게 하는 **규격의 묶음**이다. NIST가 관리한다.
- **지금 판은 SCAP 1.4**다. NIST SP 800-126 4판이 **2026-06-08에 확정**됐다. 교재는 대개 1.2나 1.3이다.

| 갈래 | SCAP 1.4에 든 것(판) |
|---|---|
| 점검의 언어 | **XCCDF 1.2**(점검표), **OVAL 5.12.3**(시스템의 상태를 어떻게 확인할지), OCIL 2.0(사람에게 묻는 질문) |
| 보고의 형식 | ARF 1.1, Asset Identification 1.1 |
| 이름표 | **CVE**, **CCE 5**, **CPE 2.3** |
| 점수 | **CVSS 4.0**(권함)과 3.1(지원), CCSS 1.0(설정의 점수) |
| 무결성 | TMSAD 1.0 |

- **OVAL(Open Vulnerability and Assessment Language)**: "이 서버에 이 취약점이 있는가"를 **어떻게 확인하는지** 적는 언어다. MITRE에서 시작했고 지금은 미 해군의 NIWC Atlantic이 맡는다. 데비안과 우분투는 자기 보안 정보를 OVAL 파일로도 내놓아, 점검 도구가 그것을 읽고 패치가 빠졌는지 찾는다.
- 리눅스에서 SCAP으로 점검하는 도구가 OpenSCAP(`oscap`)이다.
- 출처: https://www.first.org/cvss/v3.1/specification-document , https://www.first.org/cvss/v4.0/specification-document , https://cwe.mitre.org/about/index.html , https://csrc.nist.gov/projects/security-content-automation-protocol/scap-releases/scap-1-4 , https://csrc.nist.gov/pubs/sp/800/126/r4/final , https://oval.mitre.org/ , https://github.com/OVAL-Community/OVAL , https://www.debian.org/security/oval/ , https://ubuntu.com/security/oval , https://www.open-scap.org/ , https://www.cisa.gov/news-events/news/statement-matt-hartman-cve-program , https://www.first.org/cvss/ , https://www.first.org/cvss/v2/guide , https://man7.org/linux/man-pages/man5/os-release.5.html (CPE의 예)

### K-5. 레이스 컨디션과 자원 고갈을 막는 값 (35, 36장)

레이스 컨디션을 막는 값(O_EXCL, O_NOFOLLOW, mkstemp, fs.protected_symlinks 등)은 36-1의 표에 있다. 여기는 자원의 한도다.

**ulimit** (지금 셸과 거기서 띄운 프로그램에만 듣는다)

| 옵션 | 무엇 | limits.conf의 이름 |
|---|---|---|
| `-a` | 전부 보기 | |
| **`-u`** | 프로세스 수 | **nproc** |
| **`-n`** | 열 수 있는 파일 수 | **nofile** |
| `-f` | 만들 수 있는 파일 크기 | fsize(KB) |
| `-v` | 가상 메모리 | as(KB) |
| `-t` | CPU 시간. **단위는 초** | cpu. **단위는 분** |
| **`-c`** | 코어 덤프의 크기 | core(KB) |
| `-s` | 스택 | stack(KB) |
| `-H`, `-S` | 하드 한도, 소프트 한도 | hard, soft |

- **소프트와 하드**: 실제로 듣는 것은 소프트다. 일반 사용자는 소프트를 **하드까지만** 올릴 수 있고, 하드는 **내릴 수만** 있다. 올리는 것은 root다.

**/etc/security/limits.conf** (로그인할 때 PAM의 pam_limits가 건다. 한 줄은 `누구 종류 항목 값`)

```text
*          soft   core       0
*          hard   nofile     4096
@student   hard   nproc      20
@student   -      maxlogins  4
```

| 칸 | 쓸 수 있는 것 |
|---|---|
| 누구 | 사용자 이름, **@그룹**, **`*`**(기본값) |
| 종류 | hard, soft, **`-`**(둘 다) |
| 항목 | core, fsize, **nofile**, **nproc**, as, cpu, **maxlogins**(그 사용자의 동시 로그인 수), maxsyslogins(전체 로그인 수), priority |
| 값 | 수, 또는 `-1`, `unlimited`, `infinity`(한도 없음) |

- **함정**: ① maxlogins와 maxsyslogins는 **root(UID 0)에게 듣지 않는다** ② 프로세스 수 한도(nproc)는 **root와** 특별한 권한(CAP_SYS_ADMIN, CAP_SYS_RESOURCE)을 가진 프로세스에게는 강제되지 않는다 ③ **systemd가 띄운 서비스에는 limits.conf가 듣지 않는다.** 로그인을 거치지 않기 때문이다. 서비스는 유닛 파일에 `LimitNOFILE=`, `LimitNPROC=`, `TasksMax=`, `MemoryMax=`로 적는다(③의 까닭은 pam_limits가 로그인 세션에 거는 모듈이라는 데서 끌어낸 추론).
- systemd는 유닛마다 태스크 수의 기본 한도를 둔다. `DefaultTasksMax=`의 기본은 **전체 한도의 15%**다.
- 코어 덤프를 끄는 까닭: 죽은 프로그램의 메모리가 파일로 남아 비밀번호나 키가 샐 수 있다. SUID 프로그램은 `fs.suid_dumpable=0`(32-6)이 막는다.

**디스크 할당량(quota)**

| 순서 | 명령 | 하는 일 |
|---|---|---|
| 1 | `/etc/fstab`의 넷째 칸에 `usrquota,grpquota`를 적고 `mount -o remount /home` | 쓸 수 있게 한다. ext4는 `tune2fs -O quota`로 파일 시스템 자체에 켤 수도 있다 |
| 2 | `quotacheck -cug /home` | 지금 쓴 양을 재어 기록 파일(aquota.user, aquota.group)을 만든다 |
| 3 | `quotaon -v /home` | 켠다. 끄기는 `quotaoff` |
| 4 | **`edquota 사용자`** 또는 `setquota -u 사용자 50000 55000 0 0 /home` | 한도를 정한다 |
| 5 | `edquota -t` | **유예 기간**을 정한다 |
| 6 | `quota -v 사용자`, **`repquota -a`** | 한 사람, 전체를 본다 |

```text
Disk quotas for user testuser (uid 501):
Filesystem   blocks    soft    hard   inodes   soft   hard
/dev/sda      44043   50000   55000    37418      0      0
```

| 말 | 뜻 |
|---|---|
| **소프트 한도** | 넘을 수 있지만 **유예 기간 안에** 줄여야 한다 |
| **하드 한도** | **절대 넘지 못한다** |
| 유예 기간(grace period) | 소프트를 넘은 채로 있을 수 있는 시간 |
| blocks | 1KB 단위의 크기 |
| **inodes** | **파일의 수**. 작은 파일을 수없이 만드는 공격을 막는다 |
| 0 | 한도 없음 |

- `setquota`의 숫자 넷은 **블록 소프트, 블록 하드, 아이노드 소프트, 아이노드 하드** 차례다.
- `repquota`의 둘째 칸 `--`, `+-`, `-+`: 앞은 용량, 뒤는 파일 수다. **`+`면 넘었다**는 뜻이다. `+-`는 용량만 넘은 것이다.
- XFS는 `mount -o uquota`로 켜고 `xfs_quota -x -c 'limit bsoft=… bhard=… 사용자' /home`으로 정한다.
- 출처: https://man7.org/linux/man-pages/man1/bash.1.html (ulimit), https://man7.org/linux/man-pages/man5/limits.conf.5.html , https://man7.org/linux/man-pages/man2/getrlimit.2.html , https://man7.org/linux/man-pages/man5/systemd-system.conf.5.html , https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/managing_file_systems/limiting-storage-space-usage-on-ext4-with-quotas_managing-file-systems , https://man7.org/linux/man-pages/man8/quotacheck.8.html , https://man7.org/linux/man-pages/man8/setquota.8.html , https://man7.org/linux/man-pages/man8/repquota.8.html , XFS는 https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/9/html/managing_file_systems/assembly_limiting-storage-space-usage-on-xfs-with-quotas_managing-file-systems
