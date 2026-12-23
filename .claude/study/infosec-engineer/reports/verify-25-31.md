# 25장부터 31장까지 검증 보고 (V4)

- 린트: ERROR 0, WARN 0.
- 고친 사실 17가지, 고친 문제 32문항(일곱 장의 79문항 가운데). 글자는 일곱 장을 합쳐 1% 남짓 늘었다.
- 그림 24장을 밝은 판과 어두운 판 모두 열어 보았다. 본문과 어긋난 `25-rootkit-layers`와 `27-cookie-samesite`는 스크립트를 고쳐 두 판을 다시 그리고 열어 보았다.
- 문제를 고친 뒤 독자의 답안으로 다시 채점했다. 객관식과 단답형 64문항이 모두 맞는다.
- 문제에 적힌 기출 회차와 "몇 회차에 나왔다"는 수는 past-written.md, past-practical.md와 같다. 점검 번호(W, U)와 기준값은 facts-system.md의 34-3과 같다.
- 셈을 파이썬으로 다시 했다: 69의 7제곱, 바이트와 용량, `find`의 날수, 요일, 유휴 시간. 모두 맞다.
- 일곱 장이 가리키는 다른 장과 다른 스터디의 내용, 다른 장이 25~31장을 두고 한 말을 맞춰 보았다. 어긋난 것은 아래 1, 2, 3, 5, 7번이다.

## 고친 사실과 근거

장끼리, 또는 한 장 안에서 어긋난 것
1. 31장 11번 문제의 자료 627줄(가장 급한 것): `rc.local`이 `-rwxr-xr-x`여서, 25장 195줄에서 배운 대로 문제로 꼽은 답이 점수를 받지 못했다. 록키 리눅스 9의 처음 값인 `-rw-r--r--`로 고쳤다(실습 서버에서 확인). 기준에는 실행 권한이 없어 부팅할 때 돌지 않는다는 까닭을 더했다.
2. 25장 3절 172줄과 12번 문제의 답안: 3-2-1을 "사본을 셋"이라고 적어 원본까지 네 벌로 읽혔다. "원본까지 세 벌"로 고쳐 88장 213줄과 맞췄다. https://www.cisa.gov/sites/default/files/publications/data_backup_options.pdf
3. 25장 4절 216줄과 그림: 부트킷을 확인하는 방법으로 그림은 보안 부팅까지 들었는데, 본문은 보안 부팅을 미리 막는 쪽이라고 했다. 확인은 측정 부팅(TPM에 적힌 해시를 깨끗할 때와 견준다), 막는 것은 보안 부팅으로 갈라 24장 5절과 맞췄다.
4. 25장 5절 표: 봇넷이 앞에서 세운 세 물음에 없는 줄에 따로 있었다. 3절 첫머리대로 "들어와서 무엇을 하나"로 옮겼다. 표에 없는 이름이 하나라고 했지만 드로퍼와 다운로더도 없어서 함께 적었다.
5. 25장 143줄: "명령 서버"를 57장과 같은 "명령 제어 서버"로.
6. 26장 396줄: 한 바이트를 붙인 파일이 "사본으로 떠 둔 `ps`"라서, `/usr/bin/ps`가 바뀌었다는 아래 결과와 맞지 않았다. `/usr/bin/ps`로 고쳤다.
7. 27장 77줄, 29장 234, 235, 242줄: PC의 주소. 지침에서 192.168.30.37은 준호의 PC, .24는 악성코드에 걸린 PC다. 27장의 감염된 PC를 .33으로, 29장의 준호를 .37로, 라벨 PC를 .38로 고쳤다.
8. 31장 235줄: `find /dev -xdev -type f`는 `/dev/shm`을 보지 않는데 그 말이 없었다. 이 장의 첫 장면이 바로 거기에 있는 파일이다. 따로 살피라고 적었다(실습 서버에서 확인).

판과 기본값
9. 27장 44줄: `__Host-`가 막는 일. 하위 도메인의 서버가 `Domain`을 적어 같은 이름의 쿠키를 심는 것이다. https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies 그림의 쿠키 이름도 본문과 같은 `__Host-sid`로 고쳤다.
10. 28장 209, 213줄: LM의 지금이 "없어짐"이었다. 없어진 것은 NTLMv1이고 LANMAN은 폐기 예정이다. 해시를 저장하지 않는 것이 기본이라고 고쳤다. https://learn.microsoft.com/en-us/windows-server/get-started/removed-deprecated-features-windows-server , https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-security-do-not-store-lan-manager-hash-value-on-next-password-change
11. 28장 227줄: 인증 수준 1의 "세션을 지키는 데만"을, 로그인한 다음 오가는 내용을 보호할 때라고 풀었다. 위와 같은 폴더의 network-security-lan-manager-authentication-level
12. 29장 123줄: 포트가 넷인 까닭이 "세 시대가 겹쳐서"였다. 첫 시대의 NetBEUI는 윈도우 2000이 마지막이라 지금 서버에는 없다. 옛 방식과 지금 방식이 함께 켜져 있어서라고 고쳤다.
13. 29장 270줄: `RestrictAnonymous`를 2로 두는 것은 윈도우 2000의 안내라고 밝혔다. https://learn.microsoft.com/en-us/previous-versions/tn-archive/bb418944(v=technet.10)
14. 30장 67줄: 표에는 도메인의 기본값이 "정하지 않음"인데 첫머리의 `net accounts`에는 30이 나왔다. 까닭을 적었다. 마이크로소프트의 출력 예도 잠금이 `Never`이고 두 값이 30이다. https://learn.microsoft.com/en-us/troubleshoot/entra/entra-id/user-prov-sync/password-writeback-not-compliant-on-premises-ad-pwd-policy
15. 31장 105줄: 파일 시스템의 네 구역은 옛 유닉스의 것이라고 밝히고 유닉스 7판의 설명서를 달았다. https://www.tuhs.org/cgi-bin/utree.pl?file=V7/usr/man/man5/filsys.5
16. 31장 391, 397줄: 런레벨 2의 "NFS 없음"을 풀고 레드햇 계열의 원문을 달았다. https://github.com/fedora-sysv/initscripts/blob/r8-45-1/inittab
17. "교재에는 …" 열두 곳(26장 1, 27장 2, 28장 4, 29장 2, 30장 1, 31장 2. 위의 13, 15번 포함)을 기출 회차, 옛 판의 가이드, 공식 문서처럼 근거를 댈 수 있는 말로 바꿨다. 상자의 제목은 지침대로 두었다. 새로 확인한 근거:
    - 오피스의 노란 띠와 빨간 띠 https://learn.microsoft.com/en-us/microsoft-365-apps/security/internet-macros-blocked
    - SID를 만드는 쪽 https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers
    - Users의 종료 권한은 서버와 PC가 다르다. 10번과 같은 폴더의 shut-down-the-system

## 막힌 자리와 이음

- 25장: 모리스 웜의 이름, 무차별 모드의 뜻, 그림에서 볼 테두리, 변형이 다형성과 다른 점
- 26장: 휴리스틱과 샌드박스와 행위 기반 탐지의 차이, SetUID의 뜻
- 28장: 그림에서 HKCR의 화살표가 HKU로 가는 까닭
- 29장: `Used Space Only`의 뜻 https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/planning-guide
- 30장: 그림에만 있던 시작 폴더를 본문에 넣었다. "볼 줄만 추렸다" 세 번을 머리말의 한 번으로 줄였다.

## 고친 문제

독자 보고의 여섯 건은 모두 고쳤다.

- 31-11: 위 1번.
- 26-9: 문서가 이 법인을 노려 새로 만든 것이라고 물음에 밝혔다. 2번 보기는 이미 잡힌 문서의 모양을 적은 YARA 규칙으로 좁히고, 해설을 보기마다 맞는 까닭으로 고쳤다.
- 27-10: 직원 교육은 점수가 없다고 정했다. 답안의 "그룹 정책"은 28장에서 배우는 말이라 풀어 썼다.
- 25-12: 물음을 "맨 먼저 할 일 두 가지와 하지 말아야 할 일 하나"로 바꿔 기준과 맞췄다.
- 28-2 해설: "때로 가르면"을 "언제 일하는지로 가르면"으로.

그 밖에 고친 것:

- 채점 기준을 "1번:"으로 시작하게 한 것 12문항: 25-12, 26-6, 26-7, 27-10, 27-11, 28-10, 28-11, 29-5, 29-11, 30-10, 30-11, 31-5. 25-12, 26-7, 27-11에는 일부만 맞았을 때의 점수도 적었다.
- 단답형의 다른 표기 5문항: 25-6, 25-11, 27-6, 30-5, 30-6.
- "N번이 가장 헷갈린다", "…하기 쉽다"로 여는 해설을 까닭으로 바로 들어가게 한 것 13문항: 26-1, 26-8, 27-1, 27-9, 28-1, 28-4, 29-4, 29-9, 30-3, 30-4, 30-5, 30-8, 31-1.

## 다른 묶음에서 고칠 것

- 준호의 PC 주소가 장마다 다르다. 지침 148줄과 reports/79-80-81.md 78줄은 192.168.30.37이다. 네 장의 여덟 줄이고 그림에는 없다.
  - 17-access-control-basics.md 24, 25, 26, 76줄과 20-access-control-models.md 178, 179줄: .15
  - 35-logs.md 302줄: .24. 26장과 76장에서 악성코드에 걸린 PC의 주소라, "흔한 일"이라는 35장의 풀이와도 어긋난다.
  - 52-network-management.md 338줄: .12. 지침에서는 옆자리 PC다.
- 27장의 감염된 PC는 이제 192.168.30.33이다. reports/25-26-27.md 82줄에는 옛 값(.37)이 남아 있다. 97장이 이 값을 쓰면 .33으로 적는다.

## 끝내 확인하지 못한 사실

- 30장 67줄: 30이 윈도우가 미리 채워 둔 값이라는 것. 출력 예와 기본값 표를 견줘 쓴 것이고, 그렇게 적은 공식 문서는 찾지 못했다.
- 30장: 잠금 횟수를 되돌리는 정책과 로그 속성 창의 한글 이름은 한국어 공식 문서도 영어로만 적는다. `ShutdownWithoutLogon`이라는 이름은 미국 국방부의 점검 기준(STIG)에서만 보았다.
- 25장: KISA 랜섬웨어 가이드라인의 원문. 누리집이 첨부 파일 대신 오류를 돌려주었다. 본문은 그대로 두었다.
- 26장: PEiD, PEview, Regshot을 만든 쪽의 공식 설명.
- 29장: 서버 2025가 SMB 서명을 어디까지 요구하는지는 마이크로소프트의 문서끼리 다르다. 본문은 윈도우 11 24H2만 말한다.
- 윈도우 명령의 출력은 돌려 보지 못했다. 공식 문서의 모양과 맞춰 보았다.
- 바깥 링크 159개 가운데 154개가 열린다. 나머지 다섯: 31장 66, 420줄의 www.gnu.org는 첫 화면부터 응답이 없었다(18시쯤 세 번). 25장의 TTA와 27장의 koreascience는 답이 없고 28장의 techcommunity는 403이다. 꾸민 요청은 보내지 않았다. 뒤의 둘은 집필 때 다른 도구로 열어 내용을 본 곳이다(reports/25-26-27.md, 28-29-30.md).

## 독자 보고에서 넘긴 것

없다. 하나만 다르게 고쳤다. 29장의 준호 주소는 독자가 권한 .12가 아니라 지침의 192.168.30.37로 적었다.
