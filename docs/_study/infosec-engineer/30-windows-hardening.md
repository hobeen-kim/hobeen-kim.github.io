---
title: "윈도우 서버 점검"
description: "파일 서버 한 대를 훑으며 계정 잠금과 암호 정책, 감사 정책과 로그의 크기, 서비스와 패치와 방화벽, 원격 데스크톱, 자동 실행을 고친다. 문서마다 권하는 값이 다른 까닭까지 짚는다."
date: 2026-12-22
tags: [정보보안기사, 시스템 보안, 윈도우, 계정 잠금, 감사 정책, 원격 데스크톱, 점검 항목]
prev: /study/infosec-engineer/29-windows-files-sharing
next: /study/infosec-engineer/31-unix-basics
---

# 윈도우 서버 점검

::: info 학습 목표
- `net accounts`의 출력을 읽고 잠금과 암호 정책에서 고칠 값을 찾을 수 있다.
- 남기고 싶은 일마다 켜야 할 감사 정책을 고르고, 로그의 크기와 보관 방식을 정할 수 있다.
- 쓰지 않는 서비스를 끄고 패치의 종류를 구분할 수 있다.
- 원격 데스크톱에 들어올 사람과 암호화 수준과 끊는 시간을 점검 기준에 맞게 정할 수 있다.
- 자동 실행 키와 예약 작업의 출력에서 위험한 것을 골라 근거를 댈 수 있다.
:::

::: tip 시작하기 전에
레지스트리의 루트 키, SID, 그룹은 [28장](/study/infosec-engineer/28-windows-architecture)에, `icacls`로 권한을 읽는 법은 [29장](/study/infosec-engineer/29-windows-files-sharing)에 있다. 명령의 출력은 28장처럼 공식 문서의 모양을 따른 예시다.
:::

1장의 사건을 겪은 소라는 남은 서버를 하나씩 점검하기로 했다. 첫 차례는 파일 서버 `file`이다. 계정 정책을 한 번에 보여 주는 `net accounts`부터 쳤는데, 첫 명령에서 벌써 손이 멈췄다.

```text
C:\> net accounts
Force user logoff how long after time expires?:       Never
Minimum password age (days):                          1
Maximum password age (days):                          42
Minimum password length:                              7
Length of password history maintained:                24
Lockout threshold:                                    Never
Lockout duration (minutes):                           30
Lockout observation window (minutes):                 30
Computer role:                                        SERVER
The command completed successfully.
```

여섯째 줄의 `Lockout threshold: Never`는 비밀번호를 몇 번 틀려도 계정을 잠그지 않는다는 뜻이다. 남의 비밀번호를 맞혀 보려는 사람에게 밤새 넣어 볼 시간을 준 셈이다. 그 아래의 30분 두 줄은 잠글 때나 쓰는 값이라 지금은 아무 일도 하지 않는다.

점검은 이런 줄을 찾아 고치는 일이다. 잣대로는 18장에서 만난 상세가이드(2026년판)를 쓴다. 주요정보통신기반시설의 서버를 점검하는 방법을 적은 문서이고, 윈도우의 항목에는 W로 시작하는 번호가 붙어 있다. 새싹농장이 꼭 따라야 하는 문서는 아니지만 무엇부터 볼지 정할 때 좋은 출발점이다. 다만 값을 베껴 넣기만 하면 멀쩡한 사람이 일을 못 하게 되기도 한다. 그래서 왜 그 값인지를 따져 가며 하나씩 고친다.

필기에서는 살펴본 21개 회차 가운데 7개 회차에 아홉 문항이 나왔고, 계정 정책과 감사 정책이 그 절반을 넘는다. 실기는 패치의 종류를 2024년 4회에, 감사 정책의 이름을 2026년 2회에 물었다. 명령의 출력은 영어판 윈도우의 모양이고, 길면 볼 줄만 추렸다.

## 1. 계정 정책

### 몇 번 틀리면 얼마나 잠그나

계정 잠금은 세 값이 맞물려 움직인다. 몇 번 틀리면 잠글지, 얼마나 잠가 둘지, 틀린 횟수를 언제 지울지다. 점검 기준에 맞춰 차례로 5회, 60분, 60분으로 두면 이렇게 된다.

![다섯 번 틀리면 60분 잠겼다가 풀리고, 세 번에서 그만두면 60분 뒤 횟수가 0으로 돌아가는 두 시간선](/images/study-infosec-engineer/30-lockout-light.png)
![다섯 번 틀리면 60분 잠겼다가 풀리고, 세 번에서 그만두면 60분 뒤 횟수가 0으로 돌아가는 두 시간선](/images/study-infosec-engineer/30-lockout-dark.png)

첫째 값을 **계정 잠금 임계값**(account lockout threshold), 둘째 값을 **계정 잠금 기간**(account lockout duration)이라고 한다. 셋째는 그림의 아랫줄에서 일한다. 잠금 수를 원래대로 되돌리는 시간(reset account lockout counter after)이라고 하고, 마지막으로 틀린 뒤 이만큼 조용하면 그때까지 센 횟수를 0으로 돌린다. 어제 세 번, 오늘 두 번 틀린 사람이 잠기지 않는 것은 이 값 덕분이다. 윈도우는 잠금 기간을 되돌리는 시간보다 [짧게 두지 못하게 한다](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-lockout-duration). 그래야 잠금이 풀렸을 때 횟수도 0으로 돌아가 있다.

0이라는 값은 뜻을 거꾸로 읽기 쉽다. 임계값 0은 가장 엄한 것이 아니라 아예 잠그지 않는다는 뜻이다. 잠금 기간 0도 바로 풀린다는 뜻이 아니라 관리자가 풀어 줄 때까지 잠근다는 뜻이다.

그렇다면 임계값을 1이나 2로 낮출수록 안전할까? 잠금에는 뒷면이 있다. 계정의 이름만 알면 누구나 일부러 틀려서 [남의 계정을 잠글 수 있다](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-lockout-threshold). 모든 직원의 계정을 한꺼번에 잠가 아침 일을 멈추게 하면 그것이 곧 서비스 거부 공격이다. 막아야 할 것이 둘이라서 문서마다 권하는 값도 다르다.

| 정책 | 상세가이드(2026) | 마이크로소프트(2022) | 도메인의 기본값 |
|---|---:|---:|---:|
| 잠금 임계값 | 5회 이하 | 10회 | 0(잠그지 않음) |
| 잠금 기간 | 60분 이상 | 10분 | 정하지 않음 |
| 되돌리는 시간 | 60분 이상 | 10분 | 정하지 않음 |

"정하지 않음"이라고 적은 두 값이 첫머리의 출력에 30으로 나온 것은, 잠금을 켜기 전에 윈도우가 채워 둔 값이 보이는 것이다. 권하는 값은 상세가이드가 더 엄하다. 마이크로소프트의 [권고](https://support.microsoft.com/en-us/servicing/os/windows/2022/10/kb5020282-account-lockout-available-for-built-in-local-administrators)는 실수로 잠긴 사람이 오래 기다리지 않게 하는 것까지 셈에 넣은 값이다. 시험에서 값을 물으면 어느 문서의 값인지부터 본다.

### 비밀번호의 규칙

암호 정책의 항목은 여섯이다. 앞의 다섯은 W-09가, 마지막 하나는 W-05가 본다.

| 암호 정책 | 상세가이드(2026) | 도메인의 기본값 |
|---|---|---|
| 최소 암호 길이 | 8자 이상 | 7자 |
| 암호는 복잡성을 만족해야 함 | 사용 | 사용 |
| 최대 암호 사용 기간 | 90일 이하 | 42일 |
| 최소 암호 사용 기간 | 1일 이상 | 1일 |
| 최근 암호 기억 | 4개 이상 | 24개 |
| 해독 가능한 암호화를 사용하여 암호 저장 | 사용 안 함 | 사용 안 함 |

첫머리의 출력과 견주면 최소 길이 하나만 모자란다. 복잡성과 마지막 항목은 `net accounts`에 나오지 않으므로 로컬 보안 정책(`secpol.msc`)을 열어 확인한다.

[18장](/study/infosec-engineer/18-user-authentication)의 표에는 윈도우의 길이가 3종류 8자, 2종류 10자로 적혀 있었다. 복잡성을 켜면 대문자, 소문자, 숫자, 특수문자, 그 밖의 유니코드 글자 가운데 [세 종류를 섞게 하고](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/password-must-meet-complexity-requirements) 계정 이름이 든 것은 거절한다. 3종류가 저절로 채워지므로 길이는 8자로 맞추면 된다.

최소 사용 기간은 최근 암호 기억과 짝이다. 최근 네 개를 다시 쓰지 못하게 해 두어도, 앉은자리에서 몇 번만 잇달아 바꾸면 처음 것으로 돌아올 수 있다. 하루에 한 번만 바꾸게 하면 이 꾀가 통하지 않는다.

90일이라는 최대 기간은 점검을 받는 서버의 값이다. 미국의 NIST는 정기적으로 바꾸게 하지 말라고 하고, 마이크로소프트도 자기 기준선에서 이 항목을 [뺐다](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/maximum-password-age).

마지막 항목은 이름만 보면 켜야 할 것 같지만 반대다. 켜면 비밀번호가 해시가 아니라 원래대로 되돌릴 수 있는 모양으로 저장된다. 원격 접속에 쓰던 CHAP처럼, 서버도 비밀번호의 원래 글자를 알아야 하는 [옛 인증 방식](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/store-passwords-using-reversible-encryption) 때문에 남은 설정이다. 그런 것을 쓰지 않으면 꺼 둔다.

값을 정했으면 어디서 고칠지도 따져야 한다. `file`은 도메인에 든 서버라서 이 값들을 스스로 정한 것이 아니라 `dc`에서 받았다. 도메인 계정에 듣는 계정 정책은 [도메인 전체에 하나](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/account-policies)뿐이다. `file`의 로컬 보안 정책을 아무리 고쳐도 `SAESSAK\sora`에는 듣지 않는다. 그래서 소라는 `dc`로 가서 도메인의 기본 정책을 고쳤다.

### 처음부터 있는 계정

윈도우를 깔 때부터 있는 계정은 이름이 온 세상에 알려져 있다. Administrator는 비밀번호만 맞히면 되는 셈이라 W-01은 이름을 바꾸는 식으로 더 단단히 하라고 한다. 다만 28장에서 보았듯 이름을 바꿔도 SID 끝의 500은 그대로다. 서버마다 다르고 긴 비밀번호가 함께 있어야 뜻이 있다. 손님 계정 Guest는 처음부터 꺼져 있으니 그대로 꺼 둔다(W-02). 비밀번호가 빈 로컬 계정은 그 서버 앞에 앉은 사람만 쓰게 막는 옵션이 있고, 이것은 켜 둔다(W-13).

::: warning 교재와 지금이 다른 것
예전의 윈도우는 처음부터 있는 Administrator 계정을 아무리 틀려도 잠그지 않았다. 2022년 10월 업데이트부터 이 계정도 [잠글 수 있는 설정](https://support.microsoft.com/en-us/servicing/os/windows/2022/10/kb5020282-account-lockout-available-for-built-in-local-administrators)이 생겼다. 그 뒤에 새로 설치한 컴퓨터에는 10회, 10분, 10분으로 켜져 있지만, 쓰던 서버는 업데이트만으로 켜지지 않으니 직접 켠다. 네트워크로 들어올 때만 잠기고 서버 앞에서는 들어갈 수 있다.
:::

## 2. 감사 정책

잠금을 켰으니 이제 누가 두드리는지도 알아야 한다. 그런데 윈도우는 일어난 일을 모두 적지 않는다. 남기라고 정해 둔 것만 적는다. 무엇을 남길지 정하는 것이 **감사 정책**(audit policy)이고, 항목마다 성공한 것을 남길지 실패한 것을 남길지 따로 고른다.

| 감사 정책 | 남기는 일 | W-40의 값 |
|---|---|---|
| 계정 로그온 이벤트 | 비밀번호를 확인해 준 일 | 성공, 실패 |
| 로그온 이벤트 | 이 컴퓨터에 들어오고 나간 일 | 성공, 실패 |
| 계정 관리 | 계정과 그룹을 만들고 바꾼 일 | 실패 |
| 정책 변경 | 감사 정책과 권한 배정을 바꾼 일 | 성공, 실패 |
| 권한 사용 | 따로 받은 권한을 쓴 일 | 성공, 실패 |
| 디렉터리 서비스 액세스 | 액티브 디렉터리에 접근한 일 | 실패 |
| 개체 액세스 | 파일, 폴더, 레지스트리에 접근한 일 | 정하지 않음 |
| 프로세스 추적 | 프로그램이 뜨고 끝난 일 | 정하지 않음 |
| 시스템 이벤트 | 켜고 끈 일, 보안 로그를 건드린 일 | 정하지 않음 |

이름과 뜻을 잇는 물음이 필기와 실기에 모두 나왔다. 권한 사용의 권한은 29장에서 본 파일의 권한이 아니다. 시스템의 시각을 바꾸거나 서버를 끄는 것처럼 계정에 따로 주는 [사용자 권한](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/basic-audit-privilege-use)(user right)을 말한다. 그 권한을 누구에게 줄지 바꾼 일은 정책 변경에 남는다.

표의 값은 적어도 이만큼은 남기라는 뜻으로 읽는다. 예를 들어 계정 관리는 실패만 적혀 있지만 성공도 켜는 편이 낫다. 공격자가 관리자 계정을 새로 만드는 데 성공한 일이야말로 알아야 할 일이기 때문이다. [마이크로소프트의 권고](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/audit-policy-recommendations)도 계정과 그룹을 바꾼 일은 성공을 남기게 한다.

### 이름이 비슷한 두 항목

표의 맨 위 두 줄은 이름이 한 낱말 차이라 헷갈리기 쉽다. 소라가 자기 PC에서 `file`의 폴더를 여는 동안 어디에 무엇이 남는지를 따라가면 갈린다.

![소라가 파일 서버를 열 때 도메인 서버에는 계정 로그온 이벤트가, 파일 서버에는 로그온 이벤트가 남는 순서](/images/study-infosec-engineer/30-logon-audit-light.png)
![소라가 파일 서버를 열 때 도메인 서버에는 계정 로그온 이벤트가, 파일 서버에는 로그온 이벤트가 남는 순서](/images/study-infosec-engineer/30-logon-audit-dark.png)

비밀번호를 확인해 준 쪽은 `dc`다. 그래서 [계정 로그온 이벤트](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/basic-audit-account-logon-events)는 `dc`에 남는다. 소라가 들어간 곳은 `file`이고, 들어왔다는 [로그온 이벤트](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/auditing/basic-audit-logon-events)는 거기에 남는다. 앞의 것은 확인해 준 컴퓨터에, 뒤의 것은 들어간 컴퓨터에 남는다고 기억하면 된다. 도메인 계정이라면 직원이 어느 PC에서 로그인하든 확인은 `dc`가 하므로, 누가 비밀번호를 두드리는지는 `dc`의 기록에서 가장 잘 보인다. 로컬 계정은 그 컴퓨터가 스스로 확인하니 둘 다 같은 곳에 남는다.

### 파일을 누가 지웠나

개체 액세스는 켜기만 해서는 아무것도 남지 않는다. 어느 파일을 지켜볼지 아직 말하지 않았기 때문이다. 폴더의 보안 속성에서 고급을 누르고 감사 탭에 누구의 어떤 일을 남길지 적어야 한다. 이 목록을 **SACL**(system access control list, 시스템 접근 제어 목록)이라고 한다. 29장에서 읽은 ACL이 누가 할 수 있는지를 적은 것이라면, 이쪽은 누가 하면 남길지를 적은 것이다.

모든 폴더에 걸면 기록이 넘쳐 정작 볼 것이 묻힌다. 소라는 거래처와 맺은 계약서 폴더 하나에, 지우거나 바꾼 일만 남기게 걸었다.

### 지금 켜져 있는 것 확인하기

실제로 무엇이 켜져 있는지는 `auditpol`로 본다. 아홉 항목을 더 잘게 나눈 하위 범주까지 보여 준다.

```text
C:\> auditpol /get /category:"Logon/Logoff"
System audit policy
Category/Subcategory                      Setting
Logon/Logoff
  Logon                                   Success
  Logoff                                  Success
  Account Lockout                         Success
```

`Logon`이 `Success`뿐이다. 성공만 남고 실패는 남지 않으니, 밤새 누가 비밀번호를 넣어 봐도 흔적이 없다. 실패까지 켠다.

```text
C:\> auditpol /set /subcategory:"Logon" /success:enable /failure:enable
The command was successfully executed.
```

화면으로 고치는 로컬 보안 정책과 `auditpol`의 값이 [다르게 보일 때](https://learn.microsoft.com/en-us/troubleshoot/windows-server/active-directory/auditpol-local-security-policy-results-differ)가 있는데, 지금 적용된 것은 `auditpol`이 보여 주는 쪽이다. 남은 기록을 이벤트 ID로 읽는 법은 [35장](/study/infosec-engineer/35-logs)에서, 기록을 보고 알림을 거는 이야기는 보안 스터디의 [27장](/study/security/27-detection)에서 이어진다.

### 로그의 크기와 보관

기록은 남기는 것만큼 지키는 것도 중요하다. 보안 로그의 설정을 꺼내 보자.

```text
C:\> wevtutil gl Security
logging:
  logFileName: %SystemRoot%\System32\Winevt\Logs\Security.evtx
  retention: false
  autoBackup: false
  maxSize: 20971520
```

`maxSize`의 단위는 바이트다. 1,024로 두 번 나누면 20MB이므로, 10,240KB(10MB) 이상이라는 기준(W-42)은 넘는다. 걸리는 것은 위의 두 줄이다. 둘을 묶어 읽으면 로그가 [꽉 찼을 때](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc721981(v=ws.11)) 무엇을 할지가 나온다.

| 꽉 찼을 때 | `retention` | `autoBackup` |
|---|---|---|
| 오래된 것부터 덮어쓴다 | false | false |
| 파일로 떼어 두고 새로 적는다 | true | true |
| 새 기록을 버린다 | true | false |

지금은 첫 줄이라, 기록이 몰리는 날에는 며칠 전 것이 벌써 지워지고 없다. 소라는 크기를 100MB로 늘리고 둘째 줄로 바꿨다.

```text
C:\> wevtutil sl Security /ms:104857600 /rt:true /ab:true
```

로그의 사본은 로그 서버 `log`로도 보낸다. 이 서버를 빼앗은 사람은 여기 있는 로그도 지울 수 있기 때문이다. 여러 서버의 기록을 시간 순서로 맞춰 보려면 시계도 서로 같아야 한다(W-41).

기록을 못 남길 바에야 서버를 끄겠다는 보안 옵션도 있다. 엄격해 보이지만, 켜 두면 로그를 가득 채우는 것만으로 서버를 멈출 수 있다. 기준은 사용 안 함이다(W-50).

::: warning 교재와 지금이 다른 것
상세가이드는 이벤트 로그를 10,240KB 이상으로 두고 90일이 지난 것부터 덮어쓰게 한다(W-42). 날짜를 정해 덮어쓰는 것은 서버 2003까지의 기능이고, 서버 2008부터는 위의 셋 가운데서만 고른다. 지금 서버에서 90일을 지키려면 크기를 넉넉히 잡고, 꽉 찬 파일을 떼어 두게 하거나 로그 서버로 보낸다. 시험에서 기준의 값을 물으면 10,240KB와 90일로 답한다.
:::

## 3. 서비스, 패치, 방화벽

### 쓰지 않는 서비스 끄기

서비스는 로그인한 사람이 없어도 뒤에서 도는 프로그램이다. 네트워크에서 말을 걸어 오기를 기다리는 것이 많아서, 하나가 돌 때마다 문이 하나씩 느는 셈이다. `net start`로 지금 도는 것의 이름을 훑고, 까닭을 모르는 것은 시작 유형까지 본다.

```text
PS C:\> Get-Service RemoteRegistry, Spooler | Format-Table Name, Status, StartType

Name            Status StartType
----            ------ ---------
RemoteRegistry Running Automatic
Spooler        Running Automatic
```

`RemoteRegistry`는 다른 컴퓨터에서 이 서버의 레지스트리를 읽고 고치게 해 주는 서비스다. 그것을 쓰는 관리 프로그램이 없으니 꺼야 한다(W-44). `Spooler`는 인쇄할 문서를 줄 세우는 서비스라 프린터를 잇지 않은 이 서버에는 필요가 없다. 둘 다 멈추면서 시작 유형도 바꾼다. 멈추기만 하면 29장의 관리 공유처럼 서버를 다시 켤 때 되살아난다.

```text
C:\> sc stop RemoteRegistry
C:\> sc config RemoteRegistry start= disabled
```

`start=` 뒤에는 [빈칸이 꼭 있어야](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/sc-config) 한다. 시작 유형은 셋을 구분해 둔다. 자동은 켜질 때 저절로 돌고, 수동은 부를 때 돌고, 사용 안 함은 불러도 돌지 않는다. 비밀번호까지 평문으로 보내는 텔넷(W-34)과, 켜 놓고 잊은 웹 서버나 FTP도 같은 눈으로 찾는다.

### 패치의 종류

설정을 아무리 잘해도 프로그램 자체에 구멍이 있으면 소용이 없다. 그 구멍은 만든 회사의 패치로 막는다. 이름이 여럿이라 [마이크로소프트의 정의](https://learn.microsoft.com/en-us/troubleshoot/windows-client/installing-updates-features-roles/standard-terminology-software-updates)로 나눠 둔다.

| 이름 | 무엇인가 | 누구에게 주나 |
|---|---|---|
| 핫픽스(hotfix) | 특정 문제 하나를 급히 고친 것 | 그 문제를 겪는 곳 |
| 업데이트(update) | 보안과 상관없는 문제를 고친 것 | 모두 |
| 보안 업데이트(security update) | 제품의 보안 취약점을 고친 것 | 모두 |
| 서비스 팩(service pack) | 그때까지의 수정을 모아 시험한 묶음 | 모두 |

국내 시험 준비 자료는 급한 취약점을 바로 막으려고 따로 내는 것도 핫픽스라고 부른다. 급히, 하나만 고친다는 점이 같다.

지금의 윈도우는 매달 [둘째 화요일](https://learn.microsoft.com/en-us/windows/deployment/update/release-cycle)에 보안 업데이트가 나온다. 전에 나온 수정이 모두 들어 있는 누적 업데이트라 가장 새것 하나만 깔면 된다. 급한 구멍이 알려지면 그날을 기다리지 않고 따로 낸다. 언제 무엇을 깔았는지는 파워셸의 `Get-HotFix`로 본다.

패치가 끊긴 판도 찾아낸다. 지원이 끝난 윈도우에는 구멍이 알려져도 고친 것이 나오지 않는다(W-27). 윈도우 서버 2016은 2027년 1월 12일에 [지원이 끝나므로](https://learn.microsoft.com/en-us/lifecycle/products/windows-server-2016), 아직 쓰고 있다면 새 판으로 옮길 날부터 잡는다.

### 방화벽은 끄지 말고 골라서 연다

윈도우에는 방화벽이 처음부터 들어 있다. 들어오는 것은 막고 나가는 것은 여는 것이 [기본값](https://learn.microsoft.com/en-us/windows/security/operating-system-security/network-security/windows-firewall/)이다. 프로그램이 안 된다고 방화벽을 통째로 끄면 문 하나 때문에 모든 문이 열린다. 2026년판에서 새로 생긴 W-64가 이것을 본다. 붙은 네트워크에 따라 도메인, 개인, 공용의 세 프로필이 따로 움직이므로 셋 다 켜져 있는지 확인하고, 필요한 것만 규칙으로 연다.

소라가 규칙을 훑어보니 원격 데스크톱이 어느 주소에서 온 것이든 받아 주고 있었다. 그 규칙을 끄고, 자기 PC에서 온 것만 받는 규칙을 새로 넣었다.

```text
C:\> netsh advfirewall firewall add rule name="RDP from admin PC" dir=in action=allow protocol=TCP localport=3389 remoteip=192.168.30.11
Ok.
```

들어오는 방향(`dir=in`)으로 3389번 포트(TCP)를 찾아온 것 가운데, 192.168.30.11에서 온 것만 허락한다는 뜻이다.

## 4. 원격 데스크톱

방금 연 3389번은 서버의 화면을 통째로 건네주는 문이다. 실행 창에 `mstsc`를 치고 서버의 주소를 넣으면, 자기 자리에서도 서버 앞에 앉은 것처럼 일할 수 있다. 서버 앞에 앉은 것과 같으니 29장에서 본 공유 권한도 지나지 않는다. 그만큼 값진 문이라 네 가지를 정해 둔다.

| 정할 것 | 설정 | 점검 기준 |
|---|---|---|
| 들어올 사람 | Remote Desktop Users 그룹 | 쓰는 사람만(W-14) |
| 인증하는 때 | 네트워크 수준 인증(NLA) | 켜 둔다 |
| 암호화 수준 | `MinEncryptionLevel` | 2 이상(W-28) |
| 놀 때 끊는 시간 | 유휴 세션의 시간 제한 | 30분 이하(W-36) |

들어올 수 있는 것은 관리자와 Remote Desktop Users 그룹에 든 사람이다. 28장에서 `net localgroup`으로 관리자 그룹을 훑었듯 이 그룹도 훑는다.

**네트워크 수준 인증**(Network Level Authentication, NLA)은 서버가 로그인 화면을 그려 주기 전에 이름과 비밀번호부터 확인하는 것이다. 끄면 아무나 로그인 화면까지 와서 서버의 자원을 쓰게 하고 그 화면의 버그를 건드려 볼 수 있다. 서버 2012부터는 기본으로 켜져 있다.

### 암호화 수준

암호화 수준은 레지스트리의 숫자 하나로 적힌다.

```text
C:\> reg query "HKLM\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp" /v MinEncryptionLevel

HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Terminal Server\WinStations\RDP-Tcp
    MinEncryptionLevel    REG_DWORD    0x3
```

| 값 | 이름 | 암호화하는 것 |
|---:|---|---|
| 1 | 낮음 | 서버로 보내는 것만 56비트 |
| 2 | 클라이언트 호환 가능 | 접속한 쪽이 할 수 있는 만큼 |
| 3 | 높음 | 양쪽 모두 128비트 |
| 4 | FIPS | 미국 정부 표준(FIPS)의 알고리즘으로 |

1이 위험한 것은 키가 짧아서만이 아니다. 서버가 보내는 화면은 [아예 암호화하지 않으므로](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-remotedesktopservices), 엿듣는 사람이 화면을 그대로 본다. 기본값은 3이라 `file`은 고칠 것이 없다. 이 수준은 원격 데스크톱이 스스로 하는 암호화에만 듣고, 연결을 TLS로 감싸면 [69장](/study/infosec-engineer/69-http-tls)의 TLS가 대신 맡는다.

### 창을 닫아도 남는 세션

원격 데스크톱의 창을 X로 닫으면 나온 것 같지만, 연결만 끊겼을 뿐 세션은 서버에 그대로 있다.

```text
C:\> query user
 USERNAME              SESSIONNAME        ID  STATE   IDLE TIME  LOGON TIME
>sora                  rdp-tcp#4           2  Active          .  12/22/2026 1:40 PM
 backup01                                  3  Disc      2+07:15  12/20/2026 6:20 AM
```

`>`가 붙은 줄이 지금 이 명령을 친 소라다. 백업을 돌릴 때 쓰는 `backup01`은 끊긴 채(`Disc`, disconnected) 이틀하고 7시간째 남아 있다. 그동안 띄워 둔 프로그램은 [계속 돌고](https://learn.microsoft.com/en-us/windows/client-management/mdm/policy-csp-admx-terminalserver), 28장에서 본 해시도 메모리에 그대로 있다. 해시를 훔치려는 공격자에게는 좋은 먹잇감이다.

`logoff 3`처럼 ID를 적어 끝낸다. 29장의 `net session`은 공유 폴더에 붙은 사람을, `query user`는 화면을 띄운 사람을 보여 준다. 둘 다 세션이라고 부르지만 다른 목록이다. 끊긴 세션과 놀고 있는 세션을 언제까지 둘지는 기본값이 무제한이므로, 30분을 넘기지 않게 정해 둔다.

끝으로 이 문은 인터넷에 바로 열지 않는다. 바깥에 열린 3389번에는 온 세상에서 비밀번호를 넣어 본다. 잠금이 넣어 보는 횟수를 줄여 주기는 하지만, 아예 두드릴 수 없게 하는 것이 먼저다. 바깥에서 써야 한다면, 인터넷 위에 암호화한 통로를 내는 VPN([62장](/study/infosec-engineer/62-vpn-ipsec))으로 먼저 들어오게 한다.

## 5. 자동 실행과 예약 작업

공격자는 어렵게 들어온 길을 다시 쓰고 싶어 한다. 그래서 서버를 껐다 켜도 자기 프로그램이 저절로 돌도록 자리를 잡는다. [26장](/study/infosec-engineer/26-malware-analysis)에서는 이미 감염된 PC에서 그 자리를 찾았다. 점검은 탈이 나기 전에 같은 자리를 훑는 일이다.

![서비스는 켜질 때, Run 키와 시작 폴더는 로그인할 때, 예약 작업은 정한 때에 저마다 다른 권한으로 도는 그림](/images/study-infosec-engineer/30-autorun-light.png)
![서비스는 켜질 때, Run 키와 시작 폴더는 로그인할 때, 예약 작업은 정한 때에 저마다 다른 권한으로 도는 그림](/images/study-infosec-engineer/30-autorun-dark.png)

세 자리 모두 멀쩡한 프로그램도 쓰는 곳이다. 그러니 무엇이 있느냐보다, 어떤 파일이 누구의 권한으로 도느냐를 본다. 한꺼번에 훑을 때는 26장의 Autoruns를 쓰면 되고, 여기서는 명령으로 하나씩 읽어 본다. 서비스는 3절에서 보았으니 남은 둘이다.

### 로그인할 때 도는 것

로그인할 때 도는 프로그램은 [레지스트리의 네 키](https://learn.microsoft.com/en-us/windows/win32/setupapi/run-and-runonce-registry-keys)에 적힌다. HKLM과 HKCU의 `Software\Microsoft\Windows\CurrentVersion` 아래에 저마다 `Run`과 `RunOnce`가 있다. 28장에서 본 대로 HKLM에 적힌 것은 누가 로그인하든 돌고, HKCU에 적힌 것은 그 사람이 로그인할 때만 돈다. `Run`은 로그인할 때마다, `RunOnce`는 한 번만 돌고 지워진다. 시작 폴더에 넣어 둔 바로 가기도 로그인할 때마다 돈다.

```text
C:\> reg query HKLM\Software\Microsoft\Windows\CurrentVersion\Run

HKEY_LOCAL_MACHINE\Software\Microsoft\Windows\CurrentVersion\Run
    SecurityHealth    REG_EXPAND_SZ    %windir%\system32\SecurityHealthSystray.exe
```

여기에는 윈도우의 보안 알림을 띄우는 것 하나뿐이다. 모르는 이름이 있으면 26장에서처럼 파일의 경로부터 본다. 이름이 그럴듯해도 임시 폴더나 누구나 쓰는 폴더에 있으면 의심한다.

### 정한 때에 도는 것

예약 작업은 `schtasks`로 본다. 목록에서 처음 보는 이름 하나를 자세히 열었다.

```text
C:\> schtasks /query /tn "\PhotoSync" /fo LIST /v
HostName:      FILE
TaskName:      \PhotoSync
Next Run Time: 12/23/2026 3:10:00 AM
Last Run Time: 12/22/2026 3:10:00 AM
Task To Run:   C:\scripts\sync.exe
Run As User:   SYSTEM

C:\> icacls C:\scripts
C:\scripts BUILTIN\Administrators:(OI)(CI)(F)
           SAESSAK\Domain Users:(OI)(CI)(M)
```

사진을 백업 폴더로 옮기는 작업으로, 2년 전에 소라가 급히 만들어 두고 잊은 것이었다. 악성코드는 아니지만, 두 출력을 겹쳐 읽으면 마음을 놓을 수 없다. 작업은 관리자보다 센 SYSTEM의 권한으로 `C:\scripts\sync.exe`를 돌린다. 그 폴더는 도메인의 모든 사용자(`Domain Users`)가 고칠 수 있다. 누구든 `sync.exe`를 다른 파일로 바꿔 놓으면, 내일 새벽 3시 10분에 그 파일이 SYSTEM의 권한으로 돈다.

그래서 작업 하나를 볼 때는 세 가지를 차례로 묻는다. 무엇을 띄우는가, 그 파일을 누가 바꿀 수 있는가, 누구의 권한으로 도는가. 소라는 폴더를 관리자만 고칠 수 있게 좁히고, 사진 폴더 두 곳에만 권한이 있는 계정으로 돌게 바꿨다. 쓰지 않는 작업이라면 `schtasks /delete /tn "\PhotoSync"`로 지운다. 낯선 작업이나 서비스를 찾았다면 35장의 이벤트 ID로 언제 누가 만들었는지까지 되짚는다.

### 저절로 로그인되는 컴퓨터

프로그램이 아니라 로그인 자체가 저절로 되는 설정도 있다. 창고의 안내 화면처럼 켜면 바로 떠야 하는 컴퓨터에 쓰는 자동 로그온이다.

```text
C:\> reg query "HKLM\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon" /v AutoAdminLogon

HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon
    AutoAdminLogon    REG_SZ    0
```

0이면 꺼진 것이다(W-52). 1이면 같은 키의 `DefaultPassword`에 비밀번호가 [글자 그대로 적힌다](https://learn.microsoft.com/en-us/troubleshoot/windows-server/user-profiles-and-logon/turn-on-automatic-logon). 켜기만 하면 누구나 들어올 수 있는 데다, 레지스트리를 읽을 수 있는 사람은 비밀번호까지 얻는다. 서버에서는 켜 둘 까닭이 없다.

## 6. 점검 항목으로 모아 보기

세 장에 걸쳐 고친 것을 상세가이드(2026년판)의 항목과 짝지었다. 윈도우 서버의 항목은 64개이고, 여기에는 앞에서 다룬 것만 모았다. 답안에는 번호보다 무엇을 어떤 값으로 고치는지를 쓴다. 먼저 계정이다.

| 점검할 것 | 기준 | 항목 |
|---|---|---|
| 처음부터 있는 관리자 계정 | 이름을 바꾸고 강한 비밀번호 | W-01 |
| Guest 계정 | 사용 안 함 | W-02 |
| 쓰지 않는 계정 | 지움 | W-03 |
| 계정 잠금 임계값 | 5회 이하 | W-04 |
| 관리자 그룹 | 꼭 필요한 사람만 | W-06 |
| 잠금 기간, 되돌리는 시간 | 60분 이상 | W-08 |
| 비밀번호 정책 | 8자, 1일, 90일, 4개 기억 | W-09 |
| 자동 로그온 | `AutoAdminLogon` 0 | W-52 |

28장과 29장에서 손본 인증과 파일, 공유는 이렇다.

| 점검할 것 | 기준 | 항목 |
|---|---|---|
| 공유 권한 | Everyone이 없어야 함 | W-16 |
| 기본 공유(`C$`, `ADMIN$`) | 없애고 `AutoShareServer` 0 | W-17 |
| NetBIOS 바인딩 | 제거 | W-20 |
| SAM 파일 | 관리자와 SYSTEM만 | W-46 |
| 계정과 공유의 익명 열거 | 막음 | W-51 |
| 놀고 있는 SMB 세션 | 15분 이하로 끊음 | W-56 |
| LAN Manager 인증 수준 | NTLMv2 응답만 보냄 | W-59 |
| 파일 시스템 | NTFS | W-61 |

나머지는 서비스와 기록, 저절로 도는 것이다.

| 점검할 것 | 기준 | 항목 |
|---|---|---|
| 필요 없는 서비스 | 끔 | W-18 |
| 원격 데스크톱의 암호화 수준 | 클라이언트 호환 가능 이상 | W-28 |
| 원격 데스크톱의 유휴 시간 | 30분 이하 | W-36 |
| 예약 작업, 시작 프로그램 | 의심스러운 것이 없어야 함 | W-37, W-62 |
| 보안 패치 | 주기적으로 적용 | W-38 |
| 감사 정책 | 2절의 표 | W-40 |
| 이벤트 로그 | 10,240KB 이상, 90일 | W-42 |
| 원격 레지스트리 | 서비스 중지 | W-44 |
| 윈도우 방화벽 | 사용 | W-64 |

### 켜야 할지 꺼야 할지 헷갈리는 옵션

보안 옵션은 "안 함"이나 "허용"으로 끝나는 것이 많아 이름만으로는 안전한 쪽이 보이지 않는다. 사용으로 두었을 때 벌어질 일을 문장으로 바꿔 보면 갈린다.

| 보안 옵션 | 둘 값 | 항목 |
|---|---|---|
| 마지막 사용자 이름 표시 안 함 | 사용 | W-10 |
| 콘솔 로그온 시 로컬 계정에서 빈 암호 사용 제한 | 사용 | W-13 |
| 해독 가능한 암호화를 사용하여 암호 저장 | 사용 안 함 | W-05 |
| 로그온하지 않고 시스템 종료 허용 | 사용 안 함 | W-48 |
| 보안 감사를 로그할 수 없는 경우 즉시 시스템 종료 | 사용 안 함 | W-50 |
| 원격 시스템에서 강제로 시스템 종료 | Administrators만 | W-49 |

첫 줄을 사용으로 두면 로그인 화면에 앞사람의 이름이 뜨지 않으니 안전한 쪽이다. 넷째 줄을 사용으로 두면 [로그인하지 않은 사람도](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/shutdown-allow-system-to-be-shut-down-without-having-to-log-on) 로그인 화면에서 서버를 끌 수 있으니 위험한 쪽이다. 넷째 줄은 레지스트리의 값으로 물은 적도 있다. 이름은 `ShutdownWithoutLogon`이고, 0이어야 끄지 못한다.

::: warning 교재와 지금이 다른 것
2021년판 상세가이드는 윈도우 서버를 82개 항목으로 점검했다. 2026년판은 64개로 줄면서 번호가 거의 다 바뀌었다. 원격 데스크톱의 유휴 시간은 W-67에서 W-36으로, 예약 작업은 W-68에서 W-37로 갔다. 번호가 적힌 자료를 볼 때는 몇 년 판인지부터 확인한다. 이 점검을 누가 왜 받는지는 [90장](/study/infosec-engineer/90-management-certification)에서 다룬다.
:::

::: tip 핵심 정리
- 계정 잠금은 임계값, 잠금 기간, 되돌리는 시간의 세 값이다. 상세가이드(2026)는 5회 이하, 60분, 60분이다. 임계값 0은 잠그지 않는다는 뜻이다.
- 계정 로그온 이벤트는 비밀번호를 확인해 준 컴퓨터(도메인 서버)에, 로그온 이벤트는 들어간 컴퓨터에 남는다. 개체 액세스는 SACL까지 달아야 남는다.
- 로그가 꽉 찼을 때는 덮어쓰기, 떼어 두고 새로 적기, 새 기록 버리기 가운데 고른다. 기준은 10,240KB 이상, 90일이다.
- 서비스는 멈추면서 시작 유형도 사용 안 함으로 바꾼다. 핫픽스는 문제 하나를 급히 고친 것, 서비스 팩은 그때까지의 수정을 모은 묶음이다.
- 원격 데스크톱은 `mstsc`, 3389번 포트다. 들어올 그룹, NLA, 암호화 수준(2 이상), 유휴 시간(30분 이하)을 정한다.
- 저절로 도는 것은 `Run`과 `RunOnce`, 서비스, 예약 작업에서 찾는다. 무엇을, 누가 바꿀 수 있고, 누구의 권한으로 도는지 본다.
- 보안 옵션은 사용으로 두면 벌어질 일을 문장으로 바꿔 읽는다. 로그온하지 않고 종료 허용과 감사 실패 시 종료는 사용 안 함이다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2020년 2회 필기
어느 연구소의 윈도우 파일 서버에서 도면 폴더의 파일이 자꾸 사라진다. 앞으로 누가 지우는지 알아내려고 한다. 켜야 할 감사 정책과 함께 해야 할 일을 바르게 짝지은 것은?

1. 로그온 이벤트 감사, 그 폴더의 공유 권한에서 Everyone 지우기
2. 개체 액세스 감사, 그 폴더의 보안 속성에 감사할 대상 적기
3. 권한 사용 감사, 그 폴더의 소유자를 관리자로 바꾸기
4. 프로세스 추적 감사, 그 폴더를 다른 볼륨으로 옮기기

답: 2

파일과 폴더, 레지스트리에 접근한 일은 개체 액세스가 맡는다. 정책을 켜는 것만으로는 남지 않고, 지켜볼 폴더에 누구의 어떤 일을 남길지(SACL) 적어야 한다.

1번의 로그온 이벤트는 누가 서버에 들어왔는지까지만 알려 준다. 들어와서 어느 파일을 지웠는지는 나오지 않는다. 공유 권한은 누가 할 수 있는지를 정하는 것이지 한 일을 기록하는 것이 아니다(2절).
:::

::: quiz 기출 2020년 2회 필기
출장 중인 관리자가 VPN으로 회사망에 들어온 다음, 노트북의 실행 창에 명령 하나를 쳐서 창고 서버의 윈도우 바탕화면을 띄웠다. 친 명령과 서버가 기다리고 있던 포트는?

1. `mstsc`, 3389번(TCP)
2. `mstsc`, 445번(TCP)
3. `secpol.msc`, 3389번(TCP)
4. `schtasks`, 139번(TCP)

답: 1

서버의 화면을 그대로 가져오는 것은 원격 데스크톱이고, 연결 프로그램의 이름이 `mstsc`, 포트가 3389번이다.

445번과 139번은 공유 폴더가 쓰는 포트다. `secpol.msc`는 로컬 보안 정책을, `schtasks`는 예약 작업을 다루는 명령이라 다른 컴퓨터의 화면을 띄우지 못한다. VPN으로 먼저 들어온 까닭은 3389번을 인터넷에 바로 열지 않기 위해서다(4절).
:::

::: quiz 기출 2015년 2회 필기
윈도우 서버의 로컬 보안 정책에서 암호 정책을 열었다. 여기에 들어 있는 항목이 **아닌** 것은?

1. 최근 암호 기억
2. 최소 암호 사용 기간
3. 계정 잠금 임계값
4. 해독 가능한 암호화를 사용하여 암호 저장

답: 3

계정 잠금 임계값은 잠금 기간, 되돌리는 시간과 함께 계정 잠금 정책에 있다. 비밀번호의 모양이 아니라 틀렸을 때 할 일을 정하는 값이다.

4번은 비밀번호를 되돌릴 수 있는 모양으로 저장할지 정하는 것이라 암호 정책에 든다. 안전한 값은 사용 안 함이다(1절).
:::

::: quiz 기출 2014년 2회 필기
어느 대학의 안내용 서버에서 레지스트리 값을 뽑았다. 이 설정의 문제로 맞는 것은?

```text
HKEY_LOCAL_MACHINE\SOFTWARE\Microsoft\Windows NT\CurrentVersion\Winlogon
    AutoAdminLogon    REG_SZ    1
    DefaultUserName    REG_SZ    labadmin
    DefaultPassword    REG_SZ    (점검자가 가림)
```

1. 로그인하지 않은 사람도 로그인 화면에서 서버를 끌 수 있다
2. 마지막에 로그인한 사람의 이름이 로그인 화면에 보인다
3. 비밀번호를 몇 번 틀려도 계정이 잠기지 않는다
4. 켜지면 저절로 로그인되고 비밀번호가 평문으로 남아 있다

답: 4

`AutoAdminLogon`이 1이면 윈도우가 켜질 때 `DefaultUserName`과 `DefaultPassword`로 저절로 로그인한다. 비밀번호를 넣는 사람이 없으니 어딘가에 적어 두어야 하는데, 그 자리가 레지스트리이고 암호화하지 않은 평문이다. 0으로 바꾸고, 적혀 있던 비밀번호는 지운 다음 새것으로 바꾼다.

1번은 `ShutdownWithoutLogon`이 1일 때, 2번은 마지막 사용자 이름을 숨기지 않았을 때, 3번은 잠금 임계값이 0일 때의 문제다(1절, 5절, 6절).
:::

::: quiz 기출 2026년 2회 실기 단답형 3점
도메인으로 묶인 어느 회사에서 감사 정책을 정하고 있다. 사용자를 만들거나 관리자 그룹에 넣은 일을 남기려면 (ㄱ) 감사를 켠다. 직원이 자기 PC에서 도메인 계정으로 로그인할 때 비밀번호를 확인해 준 도메인 서버에 기록을 남기려면 (ㄴ) 감사를 켠다. 시스템의 시각을 바꾸는 것처럼 따로 받은 권한을 쓴 일을 남기려면 (ㄷ) 감사를 켠다. 빈칸을 채워라.

답: ㄱ = 계정 관리 | 계정 관리 감사 | Account Management | Audit Account Management / ㄴ = 계정 로그온 이벤트 | 계정 로그온 이벤트 감사 | 계정 로그온 | Account Logon Events | Account Logon | Audit Account Logon Events / ㄷ = 권한 사용 | 권한 사용 감사 | Privilege Use | Audit Privilege Use

ㄴ은 로그온 이벤트가 아니다. 로그온 이벤트는 들어간 컴퓨터, 여기서는 직원의 PC에 남는다. 물음은 확인해 준 도메인 서버의 기록을 묻고 있으므로 계정 로그온 이벤트다.

ㄱ의 계정 관리는 계정과 그룹을 바꾼 일이고, ㄷ의 권한 사용은 이미 받은 권한을 쓴 일이다. 권한을 주고 빼는 일, 곧 권한 배정을 바꾼 것은 정책 변경에 남는다(2절).
:::

::: quiz 기출 2024년 4회 실기 단답형 3점
패치를 부르는 이름이다. 특정 문제 하나를 급히 고쳐 그 문제를 겪는 곳에 주는 것을 (ㄱ), 제품의 보안 취약점을 고쳐 모두에게 배포하는 것을 (ㄴ), 그때까지 나온 수정을 모두 모아 시험한 묶음으로 매달의 누적 업데이트가 자리 잡기 전에 쓰던 것을 (ㄷ)이라고 한다. 마이크로소프트의 정의에 따라 빈칸을 채워라.

답: ㄱ = 핫픽스 | Hotfix | Hot Fix / ㄴ = 보안 업데이트 | Security Update | 보안 패치 / ㄷ = 서비스 팩 | Service Pack | SP

셋은 급한 정도와 묶는 크기로 갈린다. 핫픽스는 하나만 급히, 보안 업데이트는 취약점마다 모두에게, 서비스 팩은 한데 모아서 낸다.

지금의 윈도우는 매달 둘째 화요일에 나오는 보안 업데이트에 전에 나온 수정이 모두 들어 있다. 가장 새것 하나만 깔면 된다는 점에서 서비스 팩이 하던 일까지 하는 셈이다(3절).
:::

### 예상 문제

::: quiz 예상 필기
어느 병원의 윈도우 서버에서 보안 로그의 설정을 뽑았다. 로그 파일이 `maxSize`까지 꽉 찬 뒤에 새로 생긴 로그인 기록은 어떻게 되는가?

```text
C:\> wevtutil gl Security
logging:
  logFileName: %SystemRoot%\System32\Winevt\Logs\Security.evtx
  retention: true
  autoBackup: false
  maxSize: 20971520
```

1. 가장 오래된 기록을 지우고 그 자리에 적힌다
2. 꽉 찬 파일을 따로 떼어 두고 새 파일에 적힌다
3. 적히지 않고 버려진다
4. 파일의 크기가 저절로 늘어나면서 적힌다

답: 3

`retention`이 true면 옛 기록을 지키고, `autoBackup`이 false면 꽉 찬 파일을 떼어 두지도 않는다. 적을 자리가 없으니 사람이 로그를 비울 때까지 새 기록이 버려진다. 공격이 가장 심한 때의 기록을 잃기 쉬운 설정이다.

2번처럼 되려면 둘 다 true여야 하고, 1번은 둘 다 false일 때의 모습이다(2절).
:::

::: quiz 예상 필기
어느 유통 회사가 윈도우 서버를 상세가이드(2026년)에 맞춰 점검했다. 고쳐야 할 줄은?

1. 마지막 사용자 이름 표시 안 함: 사용
2. 보안 감사를 로그할 수 없는 경우 즉시 시스템 종료: 사용
3. 로그온하지 않고 시스템 종료 허용: 사용 안 함
4. 해독 가능한 암호화를 사용하여 암호 저장: 사용 안 함

답: 2

기록을 못 남기면 서버를 끄겠다는 옵션이다. 엄격해 보이지만, 로그를 가득 채우기만 해도 서버가 멈추므로 서비스 거부 공격의 빌미가 된다. 사용 안 함으로 고친다.

1번은 표시 안 함을 사용하는 것이라 로그인 화면에 앞사람의 이름이 뜨지 않는다. 안전한 쪽이다. 3번은 허용을 끈 것, 4번은 비밀번호를 되돌릴 수 있게 저장하지 않는 것이라 모두 기준에 맞는다(6절).
:::

::: quiz 예상 필기
어느 콜센터에서는 상담원 세 사람이 PC 한 대를 번갈아 쓴다. 한 상담원이 로그인할 때만 낯선 창이 잠깐 떴다 사라지고, 다른 두 사람이 로그인할 때는 아무 일도 없다. 이 프로그램이 등록된 자리로 가장 먼저 살펴볼 곳은?

1. `HKLM\Software\Microsoft\Windows\CurrentVersion\Run`
2. `HKLM\SYSTEM\CurrentControlSet\Services`
3. 윈도우가 켜질 때 SYSTEM의 권한으로 돌게 한 예약 작업
4. `HKCU\Software\Microsoft\Windows\CurrentVersion\Run`

답: 4

HKCU는 지금 로그인한 사람의 설정이다. 여기에 적힌 `Run`은 그 사람이 로그인할 때만 돌므로 한 사람에게만 나타난다.

1번의 HKLM에 적혔다면 세 사람 모두에게 떴을 것이다. 2번의 서비스와 3번의 작업은 누가 로그인하는지와 상관없이 윈도우가 켜질 때 돈다. HKCU를 볼 때는 그 상담원으로 로그인해서 보아야 한다는 것도 놓치지 않는다(5절).
:::

::: quiz 예상 실기 서술형 12점
어느 병원은 계정 잠금을 임계값 3회, 잠금 기간 0분으로 두었다. 월요일 아침 간호사 스무 명의 계정이 한꺼번에 잠겨 진료가 늦어졌다. 도메인 서버에는 새벽에 스무 계정마다 세 번씩 로그인에 실패한 기록이 있었다. 물음에 답하라.

1. 잠금 기간 0분의 뜻과, 그 때문에 월요일 아침에 커진 불편을 쓰라.
2. 계정 잠금이 막아 주는 공격과, 거꾸로 계정 잠금을 이용하는 공격을 하나씩 들어 설명하라.
3. 상세가이드(2026년)의 기준에 맞게 세 값을 정하고, 잠금 기간과 되돌리는 시간 사이에 지켜야 할 조건을 쓰라.

답: 서술

1. 0분은 바로 풀린다는 뜻이 아니라 관리자가 풀어 줄 때까지 잠근다는 뜻이다. 그래서 시간이 지나도 저절로 풀리지 않아, 스무 명이 모두 관리자를 찾아야 일을 시작할 수 있었다.
2. 막아 주는 것은 비밀번호를 끝없이 넣어 보는 무차별 대입 공격이다. 정한 횟수를 틀리면 더 넣어 볼 수 없다. 이용하는 것은 서비스 거부 공격이다. 계정의 이름만 알면 일부러 틀려서 남의 계정을 잠글 수 있고, 정상 사용자가 일을 못 하게 된다.
3. 임계값은 5회 이하, 잠금 기간은 60분 이상, 되돌리는 시간은 60분 이상으로 둔다. 잠금 기간은 되돌리는 시간과 같거나 길어야 한다.

채점 기준(4점씩)

- 1번: 관리자가 풀 때까지 잠긴다는 뜻과, 저절로 풀리지 않아 생긴 불편을 썼다. 뜻만 쓰면 2점이다.
- 2번: 무차별 대입을 막는다는 것과, 일부러 잠그는 서비스 거부에 쓰인다는 것을 모두 썼다. 하나만 쓰면 2점이다.
- 3번: 세 값(2점)과, 잠금 기간이 되돌리는 시간보다 짧을 수 없다는 조건(2점)을 썼다.

임계값 3회도 5회 이하라는 기준에는 맞는다. 다만 낮을수록 실수로도, 남이 일부러도 잠기기 쉬우므로 5회로 올리는 편이 낫다고 덧붙이면 좋은 답안이다.
:::

::: quiz 예상 실기 실무형 16점
어느 택배 회사의 물류 서버(윈도우 서버 2022)에서 뽑은 출력이다. 지금은 2026년 12월 22일 오전이다. 물음에 답하라.

```text
C:\> net accounts
Minimum password length:                              8
Lockout threshold:                                    Never

C:\> auditpol /get /category:"Logon/Logoff"
Logon/Logoff
  Logon                                   Success

C:\> query user
 USERNAME              SESSIONNAME        ID  STATE   IDLE TIME  LOGON TIME
>opsadmin              rdp-tcp#7           2  Active          .  12/22/2026 9:02 AM
 vendor                                    5  Disc      6+03:20  12/16/2026 5:35 AM

C:\> schtasks /query /tn "\LabelClean" /fo LIST /v
TaskName:      \LabelClean
Task To Run:   D:\label\clean.bat
Run As User:   SYSTEM

C:\> icacls D:\label
D:\label BUILTIN\Administrators:(OI)(CI)(F)
         CARGO\Domain Users:(OI)(CI)(M)
```

1. `net accounts`에서 고쳐야 할 줄을 고르고, 까닭과 상세가이드(2026년)의 기준을 쓰라.
2. `auditpol`의 설정으로는 1번의 약점을 노린 공격을 알아채기 어렵다. 까닭과 고칠 설정을 쓰라.
3. `vendor`의 세션이 어떤 상태인지, 왜 위험한지, 어떻게 할지 쓰라.
4. `LabelClean` 작업이 위험한 까닭을 두 출력을 함께 근거로 들어 쓰고, 고치는 방법을 쓰라.

답: 서술

1. `Lockout threshold: Never`다. 몇 번을 틀려도 계정이 잠기지 않아 비밀번호를 끝없이 넣어 볼 수 있다. 5회 이하로 잠그게 한다. 최소 길이 8자는 기준에 맞는다.
2. `Logon`이 `Success`뿐이라 로그인에 실패한 기록이 남지 않는다. 비밀번호를 수없이 틀려도 흔적이 없다. `auditpol /set /subcategory:"Logon" /success:enable /failure:enable`로 실패까지 남긴다.
3. 연결만 끊겼고(`Disc`) 로그오프하지 않은 채 엿새 넘게 남아 있다. 띄워 둔 프로그램이 계속 돌고 인증 정보도 메모리에 남아 있어 훔쳐 갈 수 있다. `logoff 5`로 끝내고, 끊기거나 노는 세션을 30분 이내에 정리하도록 시간 제한을 건다.
4. 작업은 `D:\label\clean.bat`을 SYSTEM의 권한으로 돌리는데, 그 폴더는 도메인의 모든 사용자가 고칠 수 있다(`Domain Users`의 `M`). 누구든 파일을 바꿔 놓으면 SYSTEM의 권한으로 실행된다. 폴더를 관리자만 고칠 수 있게 좁히고, 필요한 권한만 가진 계정으로 작업을 돌린다.

채점 기준(4점씩)

- 1번: 잠그지 않는다는 뜻과 5회 이하라는 기준을 썼다. 하나만 쓰면 2점이다. 최소 길이를 고르면 점수가 없다.
- 2번: 실패가 남지 않는다는 까닭과, 실패를 켜는 조치를 썼다. 하나만 쓰면 2점이다.
- 3번: 로그오프하지 않고 끊긴 상태라는 것과, 끝내거나 시간 제한을 두는 조치를 썼다. 하나만 쓰면 2점이다.
- 4번: SYSTEM의 권한과 누구나 고칠 수 있는 폴더를 이어서 썼으면 2점, 권한을 좁히거나 돌리는 계정을 바꾸는 조치를 쓰면 2점이다.

4번은 한쪽 출력만 보면 놓친다. SYSTEM으로 도는 작업은 흔하고, 모두가 고칠 수 있는 폴더도 흔하다. 둘이 만나는 자리가 위험하다.
:::

## 다음 챕터

[유닉스와 리눅스의 뼈대](/study/infosec-engineer/31-unix-basics)에서는 새싹농장의 나머지 서버로 넘어간다. 윈도우가 설정을 레지스트리에 모아 두었다면 유닉스는 글로 된 파일에 적어 두고, 점검도 그 파일을 읽는 데서 시작한다.
