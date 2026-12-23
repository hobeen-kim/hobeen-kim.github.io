---
title: "윈도우의 구조와 로그인"
description: "PC를 켜서 파일 서버를 열기까지를 따라가며 부팅 순서, 레지스트리, LSA와 SAM과 SRM, SID, NTLM과 커버로스를 배운다. net 명령의 출력에서 위험한 계정을 골라내는 연습까지 한다."
date: 2026-12-22
tags: [정보보안기사, 시스템 보안, 윈도우, 레지스트리, SID, NTLM, 액티브 디렉터리]
prev: /study/infosec-engineer/27-client-security
next: /study/infosec-engineer/29-windows-files-sharing
---

# 윈도우의 구조와 로그인

::: info 학습 목표
- 윈도우가 켜지는 차례를 지금의 이름과 옛 이름으로 설명할 수 있다.
- 설정 하나를 레지스트리의 어느 루트 키에 적어야 하는지 고를 수 있다.
- 로그인해서 파일을 열기까지 LSA, SAM, SRM이 맡은 일을 구분하고, SID를 보고 어떤 계정인지 판단할 수 있다.
- NTLM과 커버로스를 비교하고 LAN Manager 인증 수준의 값을 읽을 수 있다.
- `net` 명령의 출력에서 위험한 계정을 찾아 근거와 조치를 쓸 수 있다.
:::

::: tip 시작하기 전에
커널과 보호 링은 [23장](/study/infosec-engineer/23-os-basics), 커버로스의 티켓은 [19장](/study/infosec-engineer/19-kerberos-sso)에서 다뤘다.
:::

소라가 출근해 사무실 PC를 켠다. 로그인 창에 비밀번호를 넣고, 바탕화면이 뜨자 파일 서버 `file`의 수확 사진 폴더를 연다. 날마다 하는 일이라 1분도 걸리지 않는다. 그런데 하나씩 따져 보면 모르는 것투성이다. 비밀번호가 맞는지는 누가 무엇과 견줬을까? 폴더를 열어도 된다는 허락은 누가 내렸을까? 파일 서버는 비밀번호를 다시 묻지도 않고 어떻게 소라인 줄 알았을까?

그 1분을 천천히 돌려 보자. PC가 켜지는 과정에서 시작해, 윈도우가 설정을 적어 두는 곳과 로그인 창 뒤에서 일하는 셋을 차례로 만난다. 그다음 파일 서버에 본인임을 증명하는 방법을 보고, 마지막으로 계정과 그룹을 명령으로 꺼내 위험한 것을 골라낸다.

필기에 거의 빠지지 않는 주제다. 살펴본 21개 회차 가운데 19개 회차에 나왔고, 서른두 문항 가운데 열 문항이 2절의 레지스트리 루트 키를 물었다. 명령의 출력은 직접 돌린 것이 아니라 마이크로소프트 문서의 모양을 따른 예시다. 영어판 윈도우의 모양이고, 한글판에서는 같은 자리에 한글이 나온다.

## 1. 윈도우의 구조와 부팅

전원 단추를 누른 순간 윈도우는 아직 디스크에 누워 있는 파일일 뿐이다. 메모리가 비어 있으니 윈도우를 불러올 윈도우도 없다. 그래서 작은 프로그램이 조금 더 큰 프로그램을 불러오는 일을 몇 번 되풀이한다.

![윈도우가 켜지는 여섯 단계를 지금의 이름과 XP까지의 이름으로 나란히 놓은 그림](/images/study-infosec-engineer/28-boot-steps-light.png)
![윈도우가 켜지는 여섯 단계를 지금의 이름과 XP까지의 이름으로 나란히 놓은 그림](/images/study-infosec-engineer/28-boot-steps-dark.png)

윗줄이 [지금의 차례](https://learn.microsoft.com/en-us/troubleshoot/windows-client/performance/windows-boot-issues-troubleshooting)다. 먼저 메인보드의 칩에 든 프로그램인 펌웨어가 메모리와 장치에 이상이 없는지 살핀다. 이 점검을 POST(power-on self test)라고 한다. 이상이 없으면 부팅할 디스크를 찾는다. 옛 펌웨어인 BIOS는 디스크 맨 앞의 MBR(master boot record)을 읽어 거기 적힌 짧은 코드를 돌리고, 요즘의 UEFI는 디스크에서 부팅 관리자 파일을 바로 찾아 실행한다. 이때 UEFI가 파일의 서명까지 확인하는 것이 [24장](/study/infosec-engineer/24-secure-os-tpm)의 보안 부팅이다.

부팅 관리자(`bootmgr`)는 어느 윈도우를 띄울지 정한다. 한 PC에 윈도우가 둘 깔려 있으면 여기서 고르는 화면이 뜬다. 목록은 BCD(Boot Configuration Data, 부팅 구성 데이터)에 들어 있다. 고른 윈도우의 로더(`winload`)가 커널과 당장 필요한 드라이버를 메모리에 올리면, 커널(`ntoskrnl.exe`)이 깨어나 나머지 드라이버를 시작한다. 마지막으로 커널은 세션 관리자(`smss.exe`)를 띄운다. 로그인 창을 포함해 그 뒤에 뜨는 것들은 모두 여기서 갈라져 나온다.

::: warning 교재와 지금이 다른 것
부팅 순서를 물은 기출의 답은 POST, CMOS, MBR, NTLDR, NTDETECT.COM, ntoskrnl.exe의 차례였다(2020년 1회, 2021년 1회). 그림의 아랫줄이고, XP와 서버 2003까지의 순서다. CMOS는 부팅할 장치의 순서 같은 펌웨어 설정을 담아 둔 곳이다. NTLDR은 `boot.ini`를 읽어 띄울 윈도우를 골랐고, NTDETECT.COM은 하드웨어를 살폈다. 비스타와 서버 2008부터는 `bootmgr`와 BCD가 NTLDR과 `boot.ini`를 대신한다. 시험의 보기에 NTLDR이 있으면 옛 순서로, `bootmgr`가 있으면 지금 순서로 답한다.
:::

### 두 층으로 나뉜 윈도우

커널이 뜨고 나면 윈도우는 두 층으로 나뉘어 돈다. 23장에서 본 보호 링의 3번과 0번이 그 두 층이다.

위층이 사용자 모드(user mode)다. 문서 편집기도, 로그인 창도, 뒤에서 도는 서비스도 여기에 있다. 프로그램마다 쓰는 메모리가 따로 나뉘어 있어서 하나가 죽어도 나머지는 멀쩡하다.

아래층은 커널 모드(kernel mode)다. 커널과 장치 드라이버가 있고, 파일을 열어도 되는지 판단하는 보안 참조 모니터(3절)도 여기에 있다. 이쪽의 코드는 모두 [메모리를 함께 쓴다](https://learn.microsoft.com/en-us/windows-hardware/drivers/gettingstarted/user-mode-and-kernel-mode). 드라이버 하나가 엉뚱한 곳에 값을 쓰면 윈도우 전체가 파란 화면으로 멈추는 까닭이다. 맨 밑에는 [HAL](https://learn.microsoft.com/en-us/windows-hardware/drivers/kernel/windows-kernel-mode-hal-library)(hardware abstraction layer, 하드웨어 추상화 계층)이 깔려 있다. PC마다 다른 하드웨어의 차이를 가려, 위의 코드가 신경 쓰지 않게 해 주는 층이다.

사용자 모드에서 도는 시스템 프로세스 가운데 이름을 알아 둘 것은 다섯이다.

- `smss.exe`: 세션 관리자. 사용자 모드에서 가장 먼저 떠 나머지를 시작한다.
- `csrss.exe`: 윈도우 프로그램이 돌아가는 바탕인 윈도우 하위 시스템을 맡는다.
- `services.exe`: 뒤에서 도는 서비스를 시작하고 멈춘다.
- `winlogon.exe`: 로그인 창을 띄우고, 넣은 비밀번호를 받아 넘긴다.
- `lsass.exe`: 넘겨받은 비밀번호가 맞는지 확인한다.

늘 떠 있는 것이 당연한 이름들이라, [26장](/study/infosec-engineer/26-malware-analysis)의 `svchost.exe`처럼 악성코드가 [흉내 내기도 한다](https://attack.mitre.org/techniques/T1036/005/). `lsass.exe`의 맨 앞 글자를 대문자 I로 바꾸거나, 이름은 그대로 두고 다른 폴더에서 돌리는 식이다. 진짜는 모두 `C:\Windows\System32`에 있으므로 이름보다 실행 파일의 경로를 본다.

## 2. 레지스트리

커널이 깨어나자마자 읽는 것이 있다. 어떤 드라이버를 시작해야 하는지 적어 둔 설정이다. 리눅스라면 `/etc` 아래의 글 파일에 흩어져 있을 것들을 윈도우는 데이터베이스 하나에 모아 둔다. 컴퓨터의 이름도, 서비스를 시작하는 방법도, 사람마다 다른 바탕화면도 여기에 있다. 앞의 두 장에서 값을 몇 번 꺼내 본 **레지스트리**(registry)가 이것이다.

안은 폴더처럼 겹겹이 나뉜다. 폴더에 해당하는 것을 키(key)라고 하고, 키 안에 값(value)이 들어 있다. `file` 서버에서 값 하나를 꺼내 보자.

```text
C:\> reg query HKLM\SYSTEM\CurrentControlSet\Control\Lsa /v LmCompatibilityLevel

HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Lsa
    LmCompatibilityLevel    REG_DWORD    0x3
```

첫 줄은 키의 전체 경로이고, 그 아래가 값이다. 값은 이름과 종류와 데이터로 이루어진다. 여기서는 이름이 `LmCompatibilityLevel`, 종류가 `REG_DWORD`, 데이터가 3이다. `REG_DWORD`는 32비트 숫자라는 뜻이고 화면에는 16진수로 나온다. 글자가 들었으면 `REG_SZ`, 글자가 여러 줄이면 `REG_MULTI_SZ`, 이진 자료면 `REG_BINARY`라고 적힌다. 이 3이 무엇을 정하는지는 4절에서 알게 된다.

### 다섯 루트 키

경로는 언제나 루트 키에서 시작한다. 명령에 쓴 `HKLM`은 `HKEY_LOCAL_MACHINE`을 줄인 말이다. 소라가 바탕화면의 그림을 바꾸면 소라에게만 바뀌어야 하고, 방화벽을 켜면 그 PC를 쓰는 모두에게 켜져야 한다. 그래서 설정은 누구에게 듣느냐에 따라 적는 곳이 다르고, 루트 키가 그 경계가 된다.

| 루트 키 | 줄임말 | 담긴 것 |
|---|---|---|
| `HKEY_LOCAL_MACHINE` | HKLM | 컴퓨터 전체의 설정 |
| `HKEY_USERS` | HKU | 사용자마다의 설정 전부 |
| `HKEY_CURRENT_USER` | HKCU | 지금 로그인한 사용자의 설정 |
| `HKEY_CLASSES_ROOT` | HKCR | 확장자와 프로그램의 연결 |
| `HKEY_CURRENT_CONFIG` | HKCC | 지금의 하드웨어 구성 |

이름은 다섯이지만 실제로 저장되는 것은 HKLM과 HKU 둘뿐이다. 나머지 셋은 자주 찾는 자리로 곧장 데려다주는 [바로 가기](https://learn.microsoft.com/en-us/windows/win32/sysinfo/predefined-keys)다.

![HKCU, HKCR, HKCC가 HKLM과 HKU를 가리키고 두 루트 키가 디스크의 하이브 파일에 저장되는 그림](/images/study-infosec-engineer/28-registry-roots-light.png)
![HKCU, HKCR, HKCC가 HKLM과 HKU를 가리키고 두 루트 키가 디스크의 하이브 파일에 저장되는 그림](/images/study-infosec-engineer/28-registry-roots-dark.png)

HKCU는 HKU 아래에서 지금 로그인한 사람의 자리를 가리킨다. 그 자리의 이름은 사람 이름이 아니라 SID라는 번호인데, 읽는 법은 3절에 있다. HKCC는 HKLM 안의 하드웨어 프로필을 가리키고, HKCR은 HKLM과 HKCU에 나뉘어 있는 `Software\Classes`를 [합쳐서 보여 준다](https://learn.microsoft.com/en-us/windows/win32/sysinfo/hkey-classes-root-key). HKCU가 HKU의 한 자리이므로 그림에서는 이 화살표도 HKU로 간다.

그래서 소라가 HKCU를 고쳐도 같은 PC를 쓰는 준호에게는 아무 일도 없다. 모두에게 걸 설정이라면 HKLM에 적는다. 루트 키가 아닌 것을 고르는 문제에는 `HKEY_SAM`처럼 그럴듯한 이름이 섞여 나온다. SAM은 루트 키가 아니라 HKLM 바로 아래에 있는 키다.

### 하이브 파일과 백업

레지스트리도 결국은 디스크의 파일이다. 파일 하나로 저장되는 덩어리를 하이브(hive)라고 한다. HKLM 아래의 SAM, SECURITY, SOFTWARE, SYSTEM은 `C:\Windows\System32\config`에 같은 이름의 파일로 있고, 사용자마다의 설정은 그 사람 폴더의 `NTUSER.DAT`에 있다. 이 가운데 SAM에는 이 컴퓨터에 만든 계정의 비밀번호 해시가 들어 있다. 그래서 18장에서 만난 상세가이드도 SAM 파일을 Administrators와 SYSTEM만 열 수 있게 두라고 한다([30장](/study/infosec-engineer/30-windows-hardening)).

레지스트리는 `regedit`이라는 편집기나 방금 쓴 `reg` 명령으로 고친다. 잘못 고치면 윈도우가 켜지지 않을 수도 있으므로, 건드리기 전에 그 키를 파일로 떼어 둔다.

```text
C:\> reg export HKLM\SYSTEM\CurrentControlSet\Control\Lsa lsa-before.reg
The operation completed successfully.
```

`reg export`는 글로 읽을 수 있는 `.reg` 파일을 만들고, `reg save`는 하이브의 모양 그대로 저장한다. 26장에서 악성코드가 다시 돌아오려고 이름을 적어 두던 Run 키도 레지스트리에 있다. 30장에서는 서버를 점검하는 눈으로 이 자리를 다시 뒤진다.

## 3. LSA, SAM, SRM과 SID

이제 로그인 창이 떴다. 소라가 이름과 비밀번호를 넣고 파일 하나를 열기까지, 화면 뒤에서는 셋이 일을 나눠 맡는다. 우선 그 PC에만 있는 계정, 곧 로컬 계정으로 들어간다고 하자.

![소라의 비밀번호를 LSA가 SAM의 해시와 견줘 토큰을 만들고, 파일을 열 때는 SRM이 토큰과 ACL을 견주는 순서](/images/study-infosec-engineer/28-logon-flow-light.png)
![소라의 비밀번호를 LSA가 SAM의 해시와 견줘 토큰을 만들고, 파일을 열 때는 SRM이 토큰과 ACL을 견주는 순서](/images/study-infosec-engineer/28-logon-flow-dark.png)

`winlogon`은 비밀번호를 받아 넘기기만 한다(1번, 2번). 맞는지 확인하는 것은 **LSA**(Local Security Authority, 로컬 보안 기관)이고, 1절에서 본 `lsass.exe`가 그 프로세스다. LSA는 **SAM**(Security Account Manager, 보안 계정 관리자)에 저장된 소라의 해시를 꺼내, 방금 넣은 비밀번호의 해시와 견준다(3번, 4번). 둘이 같으면 **액세스 토큰**(access token)을 만든다(5번). 소라가 누구이고, 어느 그룹에 들었고, 어떤 특별한 권한이 있는지를 적은 출입증이다. 이때부터 소라가 띄우는 프로그램은 모두 이 토큰의 [사본을 달고 돈다](https://learn.microsoft.com/en-us/windows/win32/secauthz/access-tokens).

셋째는 한참 뒤에 소라가 파일을 열 때 나선다. **SRM**(Security Reference Monitor, 보안 참조 모니터)은 커널 안에서, 프로그램이 달고 온 토큰과 파일에 붙은 접근 제어 목록(ACL)을 견줘 열어 줄지 막을지 정한다(8번). 남기도록 정해 둔 일이면 감사 기록도 낸다. 접근이 있을 때마다 빠짐없이 검사한다는 24장의 참조 모니터를 윈도우에 [만들어 넣은 것](https://learn.microsoft.com/en-us/windows-hardware/drivers/kernel/windows-kernel-mode-security-reference-monitor)이 SRM이다.

줄임말 셋은 하는 일로 묶어 두면 섞이지 않는다. SAM은 담고, LSA는 확인하고, SRM은 지킨다.

토큰을 로그인할 때 한 번만 만든다는 것도 기억해 둘 만하다. 준호를 방금 Field 그룹에 넣었는데 그 그룹의 폴더가 열리지 않는다면, 준호가 아침에 만든 토큰을 달고 있기 때문이다. 로그아웃했다가 다시 들어오면 열린다. 거꾸로 그룹에서 뺀 사람도 로그아웃할 때까지는 옛 토큰으로 일한다. 권한을 급하게 거둘 때는 그룹에서 빼는 데 그치지 않고 이어져 있는 세션까지 끊어야 한다.

### SID 읽기

토큰에는 이름이 아니라 번호가 적힌다. 사람과 그룹마다 하나씩 붙는 이 번호가 **SID**(Security Identifier, 보안 식별자)다. 자기 것은 `whoami /user`로 본다.

```text
C:\> whoami /user

USER INFORMATION
----------------

User Name    SID
============ ==============================================
saessak\sora S-1-5-21-2847163059-1190462738-3305518274-1104
```

붙임표마다 끊어 읽는다. 맨 앞의 `S`는 SID라는 표시, `1`은 판 번호, `5`는 윈도우(NT Authority)가 발급했다는 뜻이다. `21`과 그 뒤의 긴 숫자 셋은 어느 컴퓨터나 도메인에서 만들었는지를 가리킨다. 그래서 새싹농장 도메인의 계정은 여기까지 모두 같다. 맨 끝의 1104가 그 안에서 한 사람을 가려내는 **RID**(relative identifier, 상대 식별자)다.

끝 번호 몇 개는 어느 윈도우에서나 뜻이 같아서, 외워 두면 이름을 몰라도 누구인지 알 수 있다.

| SID | 누구 |
|---|---|
| `S-1-5-21-…-500` | 처음부터 있는 관리자 Administrator |
| `S-1-5-21-…-501` | 손님 계정 Guest |
| `S-1-5-21-…-1000` 이상 | 사람이 새로 만든 계정 |
| `S-1-5-32-544` | Administrators 그룹 |
| `S-1-5-18` | SYSTEM(운영체제 자신) |
| `S-1-1-0` | Everyone(모든 사람) |

이름은 바꿀 수 있어도 SID는 바뀌지 않는다. 소라가 Administrator의 이름을 `farmkeeper`로 고쳐도 끝 번호는 여전히 500이다. 계정의 이름만 훑는 사람은 속지만 [SID를 보는 사람은 속지 않는다](https://learn.microsoft.com/en-us/windows/security/identity-protection/access-control/local-accounts). 그러니 이름을 바꾸는 것은 시간을 버는 조치이고, 강한 비밀번호와 계정 잠금이 함께 있어야 한다.

한 번 쓴 SID는 [다시 쓰지도 않는다](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-identifiers). 준호의 계정을 실수로 지우고 같은 이름으로 다시 만들었다고 하자. 사람 눈에는 똑같은 준호지만 윈도우에는 처음 보는 사람이다. 폴더의 ACL에는 옛 SID가 적혀 있어서 새 준호에게는 열리지 않는다. 그만둔 사람의 계정을 바로 지우지 않고 먼저 꺼 두는 데에는 이런 까닭도 있다.

::: warning 교재와 지금이 다른 것
기출의 설명에는 SRM이 SID를 부여한다는 말이 섞여 있었다(2018년 2회, 2020년 2회, 2022년 2회). 마이크로소프트의 문서로는 로컬 계정의 SID는 LSA가, 도메인 계정의 SID는 도메인 서버가 만들고, SRM이 하는 일은 접근 판단과 감사다. 시험에서는 설명에 SID 이야기가 섞여 있어도, 접근을 허락할지 정하고 감사 기록을 낸다는 말이 함께 있으면 SRM으로 답한다.
:::

### 관리자에게도 다시 묻는 UAC

소라가 띄운 프로그램은 모두 소라의 토큰을 달고 돈다고 했다. 그렇다면 소라가 관리자일 때는 걱정이 생긴다. 메일에 붙은 악성코드를 잘못 눌러도 관리자의 토큰을 달고 돌 테니 말이다.

**사용자 계정 컨트롤**(User Account Control, UAC)은 토큰을 둘로 나눠 이 걱정을 던다. 관리자가 로그인하면 윈도우는 토큰을 [두 개 만든다](https://learn.microsoft.com/en-us/windows/security/application-security/application-control/user-account-control/how-it-works). 하나에는 관리자의 권한이 모두 들어 있고, 다른 하나는 그것을 덜어 낸 표준 사용자의 토큰이다. 바탕화면과 평소에 여는 프로그램은 뒤의 것을 단다. 프로그램을 설치하거나 시스템 설정을 바꾸려 할 때만 허용할지 묻는 창이 뜨고, 예를 눌러야 그 프로그램 하나가 앞의 토큰을 받는다.

묻는 창은 사람에 따라 다르다. 관리자에게는 예와 아니요만 묻고, 표준 사용자에게는 관리자의 이름과 비밀번호를 넣으라고 한다. 창이 뜰 때 화면이 어두워지는 것은 보안 데스크톱(secure desktop)으로 넘어가기 때문이다. 이 화면에는 윈도우의 프로세스만 손을 댈 수 있어서, 악성코드가 예를 대신 누르지 못한다.

## 4. NTLM과 커버로스 인증

바탕화면이 떴고 소라는 `\\file\harvest`를 연다. 이제 상대는 다른 컴퓨터다. 토큰은 소라의 PC 안에서만 통하는 출입증이라, 파일 서버는 소라가 누구인지 처음부터 다시 확인해야 한다. 그렇다고 비밀번호를 그대로 보내면 가는 길에 누가 엿들을 수 있다.

### 비밀번호를 보내지 않고 증명하기

윈도우의 옛 방식인 **NTLM**(NT LAN Manager)은 비밀번호를 안다는 것만 증명하게 한다. 서버가 문제를 내고, 비밀번호를 아는 사람만 풀 수 있는 답을 받는 것이다.

![소라의 PC가 파일 서버의 난수를 비밀번호 해시로 계산해 답하고 도메인 서버가 똑같이 계산해 견주는 여덟 단계](/images/study-infosec-engineer/28-ntlm-steps-light.png)
![소라의 PC가 파일 서버의 난수를 비밀번호 해시로 계산해 답하고 도메인 서버가 똑같이 계산해 견주는 여덟 단계](/images/study-infosec-engineer/28-ntlm-steps-dark.png)

파일 서버가 난수를 보내면(2번) 소라의 PC는 그것을 비밀번호의 해시로 계산해 돌려준다(4번). 18장의 OTP에서 본 질의응답(challenge-response)과 같은 방식이다. 난수를 시도, 돌려준 값을 응답이라고 불러 시도-응답이라고도 한다. 파일 서버는 소라의 해시를 모르므로 이름과 난수와 응답을 도메인 서버 `dc`에 넘긴다(5번). `dc`는 보관해 둔 해시로 [똑같이 계산해](https://learn.microsoft.com/en-us/windows/win32/secauthn/microsoft-ntlm) 두 값이 같은지 본다(6번).

네트워크를 지나간 것은 이름과 난수와 응답뿐이다. 난수는 매번 새로 뽑으므로 응답을 엿들어 두어도 다음에는 쓸 수 없다. 이렇게 답할 때마다 소라에게 비밀번호를 다시 묻지 않는 것은, `lsass.exe`가 로그인할 때 얻은 해시를 메모리에 들고 있다가 대신 답하기 때문이다.

그런데 약한 곳이 바로 거기에 있다. 응답을 계산할 때 쓰는 것은 비밀번호가 아니라 그 해시다. 해시만 훔치면 비밀번호를 몰라도 소라 행세를 할 수 있다. [22장](/study/infosec-engineer/22-access-control-attacks)의 패스 더 해시(Pass-the-Hash)가 이렇게 통한다. 게다가 NTLM의 해시에는 솔트가 없어서 비밀번호가 같으면 해시도 같다. PC 열 대의 로컬 관리자 비밀번호를 똑같이 맞춰 두었다면, 한 대에서 훔친 해시로 나머지 아홉 대가 모두 열린다.

그러니 막을 곳도 둘이다. 훔친 해시가 다른 PC에서 통하지 않게 하려면 관리자 비밀번호를 컴퓨터마다 다르게 둔다. 저절로 정하고 바꿔 주는 [Windows LAPS](https://learn.microsoft.com/en-us/windows-server/identity/laps/laps-overview)가 이 일을 맡는다. 애초에 훔치지 못하게 하려면 [LSA 보호](https://learn.microsoft.com/en-us/windows-server/security/credentials-protection-and-management/configuring-additional-lsa-protection)를 켜서, 해시가 든 `lsass`의 메모리를 다른 프로그램이 읽지 못하게 한다.

### 도메인에서는 커버로스가 먼저

회사의 계정을 `dc`에 모아 둔 도메인에서는 NTLM보다 커버로스를 먼저 쓴다. 티켓이 오가는 과정은 19장에서 보았다. 소라의 PC가 `dc`에서 받은 서비스 티켓을 파일 서버에 내면, 파일 서버는 `dc`에 묻지 않고 자기 키로 티켓을 열어 본다.

| 견줄 것 | NTLM | 커버로스 |
|---|---|---|
| 증명하는 방법 | 난수에 답한다 | 티켓을 낸다 |
| 서버가 `dc`에 묻나 | 접속마다 묻는다 | 묻지 않는다 |
| 서버가 진짜인지 확인하나 | 못 한다 | 한다 |
| 주로 쓰는 때 | 로컬 계정, 도메인 밖 | 도메인의 기본 |

도메인에 들어 있어도 NTLM으로 떨어질 때가 있다. 커버로스의 티켓은 서버의 이름으로 청하는 것이라, 소라가 `\\192.168.20.20\harvest`처럼 [주소로 열면](https://learn.microsoft.com/en-us/windows-server/security/kerberos/configuring-kerberos-over-ip) 청할 이름이 없다. `file`에만 있는 로컬 계정으로 들어갈 때와 `dc`에 닿지 않을 때도 마찬가지다. 서버를 주소가 아니라 이름으로 여는 습관만으로도 NTLM이 쓰이는 일이 준다.

### LM에서 NTLMv2까지

NTLM 앞에는 LM(LAN Manager)이 있었고, NTLM 자신도 두 판이 있다.

| 방식 | 보관하는 해시 | 응답 계산 | 지금 |
|---|---|---|---|
| LM | 일곱 글자씩 DES | DES | 해시를 저장하지 않음 |
| NTLMv1 | MD4 | DES | 2024년에 없어짐 |
| NTLMv2 | MD4 | HMAC-MD5 | 폐기 예정 |

LM이 얼마나 약했는지는 셈해 보면 드러난다. LM은 비밀번호를 모두 대문자로 바꾸고 열네 글자로 맞춘 다음, 일곱 글자씩 둘로 쪼개 따로 계산했다. 소문자가 사라지니 자판으로 치는 글자는 예순아홉 가지만 남는다. 열네 글자를 한꺼번에 맞혀야 한다면 69<sup>14</sup>가지를 뒤져야 하지만, 일곱 글자씩 따로 맞히면 되므로 69<sup>7</sup>가지, 약 7조 4천억을 두 번만 뒤지면 된다. 곱해져야 할 것이 더해지는 데 그친 것이다. 그래서 지금의 윈도우는 LM 해시를 [아예 저장하지 않는 것이 기본](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-security-do-not-store-lan-manager-hash-value-on-next-password-change)이다.

NTLM은 비밀번호를 쪼개지 않고 [통째로 해시했고](https://learn.microsoft.com/en-us/windows-server/security/kerberos/passwords-technical-overview), 대문자와 소문자도 구분했다. NTLMv2는 응답을 계산하는 방법까지 바꿨다. 서버의 난수에 PC가 뽑은 난수와 사용자, 도메인의 이름을 함께 넣어 계산한다.

옛 PC가 한 대라도 남아 있으면 서버는 옛 방식까지 받아 주어야 했다. 어디까지 쓰고 어디까지 받을지 정하는 보안 옵션이 [LAN Manager 인증 수준](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-security-lan-manager-authentication-level)이다. 2절에서 꺼내 본 `LmCompatibilityLevel`이 바로 그 값이다.

| 값 | 내가 보내는 응답 | 받는 쪽이 거부하는 것 |
|---|---|---|
| 0, 1 | LM과 NTLM | 없음 |
| 2 | NTLM | 없음 |
| 3 | NTLMv2 | 없음 |
| 4 | NTLMv2 | LM |
| 5 | NTLMv2 | LM과 NTLM |

3까지는 내가 보내는 것만 좋아지고 남이 보낸 옛 응답은 그대로 받아 준다. 거부는 4부터 시작한다. 0과 1은 보내는 응답이 같다. 1은 로그인한 다음 오가는 내용을 보호할 때, 상대도 할 수 있으면 NTLMv2의 방식을 쓴다. 지금의 기본값은 3이라서 `file`의 값도 3으로 나왔다. 도메인의 컴퓨터가 모두 NTLMv2를 쓸 수 있으면 `dc`의 값은 5까지 올린다.

::: warning 교재와 지금이 다른 것
난수에 답하는 방식의 이름을 물은 기출의 답은 NTLM이었다(2018년 1회). 이 방식은 지금 없어지는 중이다. NTLMv1은 2024년에 나온 윈도우 11 24H2와 서버 2025에서 [없어졌고](https://learn.microsoft.com/en-us/windows-server/get-started/removed-deprecated-features-windows-server), NTLM 계열 전체가 폐기 예정이다. 마이크로소프트는 다음 주요 판에서 네트워크의 NTLM을 기본으로 [끄겠다고 밝혔다](https://techcommunity.microsoft.com/blog/windows-itpro-blog/advancing-windows-security-disabling-ntlm-by-default/4489526). 시험에서 난수에 답해 본인을 증명하는 윈도우의 방식을 물으면 NTLM, 도메인의 기본 인증을 물으면 커버로스로 답한다.
:::

## 5. 계정과 그룹, 도메인

로그인도 인증도 계정이 있어야 시작된다. 문을 아무리 튼튼하게 만들어도 열쇠를 가진 사람이 너무 많으면 소용이 없다. 소라는 `file`에 어떤 계정이 있고 누가 관리자인지 훑어보기로 했다.

### 처음부터 있는 그룹

윈도우는 사람마다 권한을 따로 주지 않고, 할 수 있는 일을 묶어 둔 그룹에 사람을 넣는다. 처음부터 있는 [로컬 그룹](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/manage/understand-security-groups) 가운데 시험에 나오는 것은 이렇다.

| 그룹 | 할 수 있는 일 | 살필 것 |
|---|---|---|
| Administrators | 그 컴퓨터의 모든 일 | 꼭 필요한 사람만 |
| Backup Operators | 모든 파일의 백업과 복원 | 관리자처럼 다룬다 |
| Remote Desktop Users | 원격 데스크톱 접속 | 쓰는 사람만 |
| Users | 프로그램 실행, 자기 설정 바꾸기 | 보통 계정은 여기에 |
| Guests | Users보다 더 좁다 | Guest는 꺼 둔다 |
| Power Users | 옛 판과 맞추려고 남긴 것 | 비어 있어야 한다 |

놓치기 쉬운 것이 Backup Operators다. 파일을 백업하려면 읽을 수 있어야 하므로, 이 그룹은 파일에 걸린 권한을 건너뛴다. 누군가에게 회원 명단의 읽기를 막아 두었어도, 그 사람이 이 그룹에 들어 있으면 백업으로 떠서 다른 곳에 풀어 볼 수 있다. 관리자라는 이름만 없을 뿐이다.

Users에 든 사람은 프로그램을 쓰고 자기 설정을 바꿀 수 있지만, 다른 사용자의 계정이나 컴퓨터 전체의 설정에는 손대지 못한다. 로컬 그룹의 권한은 어디까지나 그 컴퓨터 안에서만 통한다. 소라의 PC에서 관리자라고 해서 파일 서버에서도 관리자인 것은 아니다.

::: warning 교재와 지금이 다른 것
기출은 Users 그룹이 시스템을 끄지 못하는 것으로 보았다(2019년 2회, 2021년 1회, 2022년 1회). 서버에서는 지금도 [기본값이 그렇다](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/shut-down-the-system). Administrators와 Backup Operators만 끌 수 있다. 윈도우 10이나 11 같은 PC에서는 Users도 끌 수 있다. 시험에서 Users가 할 수 없는 일을 고르라면 다른 계정을 만들거나 모두에게 듣는 설정을 바꾸는 것부터 찾고, 종료가 보기에 있으면 서버 이야기인지 본다.
:::

### net 명령으로 읽기

계정 하나는 `net user 이름`으로 본다. 지난여름 수확 때 임시로 만든 `fieldtemp`를 들여다보았다. 볼 줄만 추렸다.

```text
C:\> net user fieldtemp
User name                    fieldtemp
Account active               Yes
Account expires              Never
Password last set            6/30/2026 9:12:08 AM
Password expires             Never
Password required            No
Last logon                   8/29/2026 6:03:11 PM
Local Group Memberships      *Administrators       *Users
Global Group memberships     *None
The command completed successfully.
```

수확은 끝났고 마지막 로그인은 석 달도 더 전인데 계정은 아직 살아 있다(`Account active`). 끝나는 날도 없고(`Account expires`), 비밀번호는 만료되지 않는다(`Password expires`). `Password required`가 `No`라는 것은 비밀번호를 비워 두어도 된다는 뜻이다. 게다가 임시 계정이 Administrators에 들어 있다. 한 줄 한 줄은 바쁠 때 눈감아 준 것들이겠지만, 다 모이면 비밀번호 없이도 열릴 수 있는 관리자 계정이다.

그룹 쪽에서도 확인해 본다.

```text
C:\> net localgroup Administrators
Alias name     Administrators
Comment        Administrators have complete and unrestricted access to the computer/domain

Members

-------------------------------------------------------------------------------
farmkeeper
fieldtemp
SAESSAK\Domain Admins
SAESSAK\sora
The command completed successfully.
```

이름만 있는 줄은 이 서버에만 있는 로컬 계정이고, `SAESSAK\`이 앞에 붙은 줄은 도메인의 계정이나 그룹이다. `farmkeeper`는 이름을 바꾼 Administrator이고, 소라는 이 서버를 맡고 있으니 있을 만하다. 남는 것은 `fieldtemp`다. 관리자 그룹에서 빼고 계정을 끈 다음, 두 주쯤 지켜보다가 아무도 찾지 않으면 지운다.

```text
C:\> net localgroup Administrators fieldtemp /delete
C:\> net user fieldtemp /active:no
```

`net`으로 시작하는 명령은 필기와 실기에서 쓰임을 물었다. 무엇을 보여 주는지 한데 모아 둔다.

| 명령 | 보여 주는 것 | 자세히 다루는 곳 |
|---|---|---|
| `net user` | 계정의 목록과 속성 | 여기 |
| `net localgroup` | 로컬 그룹에 든 사람 | 여기 |
| `net accounts` | 비밀번호와 잠금 정책 | 30장 1절 |
| `net share` | 이 컴퓨터가 공유한 폴더 | 29장 3절 |
| `net use` | 내가 붙어 있는 남의 공유 | 29장 3절 |
| `net session` | 내 공유에 붙어 있는 사람 | 29장 3절 |
| `net start` | 돌고 있는 서비스 | 30장 3절 |

`net statistics workstation`도 물은 적이 있다. 네트워크 통계를 보여 주는 명령인데, [통계를 세기 시작한 시각](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-xp/bb490714(v=technet.10))이 함께 나와서 컴퓨터가 언제 켜졌는지 짐작할 때 쓴다.

### 도메인: 계정을 한곳에

관리자 그룹에 있던 `SAESSAK\sora`는 정작 `file`의 SAM에는 없다. 계정을 컴퓨터마다 따로 두지 않고 다른 곳에 모아 두었기 때문이다. 컴퓨터마다 따로 두는 구성을 작업 그룹(workgroup)이라고 하는데, PC가 서른 대면 소라의 계정도 서른 번 만들고 비밀번호도 서른 번 바꿔야 한다. **도메인**(domain)은 계정을 한 서버에 모으고, 나머지 컴퓨터가 그 서버의 답을 믿게 한 것이다.

모아 둔 자료의 이름이 [액티브 디렉터리](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/get-started/virtual-dc/active-directory-domain-services-overview)(Active Directory)이고, 그것을 맡은 서버를 도메인 컨트롤러(domain controller)라고 한다. 새싹농장에서는 `dc`가 도메인 컨트롤러다. 도메인 계정의 해시는 SAM이 아니라 `dc`의 `NTDS.dit`라는 파일에 들어 있다. 소라가 도메인 계정으로 로그인하면, 3절의 그림에서 SAM이 있던 자리에 `dc`가 들어서고 LSA는 커버로스로 `dc`에 묻는다.

도메인에서는 비밀번호 규칙 같은 설정도 **그룹 정책**(Group Policy)으로 한 번에 내려보낸다. 편한 만큼 한곳에 걸린 것도 많다. 앞의 출력에 있던 `SAESSAK\Domain Admins`가 그렇다. 소라가 넣은 것이 아니라 컴퓨터가 도메인에 들어올 때 저절로 들어온 그룹이고, 이 그룹에 든 사람은 도메인의 모든 컴퓨터에서 관리자가 된다. 그래서 여기에는 날마다 쓰는 계정을 [넣지 않는다](https://learn.microsoft.com/en-us/windows-server/identity/ad-ds/plan/security-best-practices/appendix-f--securing-domain-admins-groups-in-active-directory). 관리자라고 비밀번호 정책에서 빼 주지도 않는다. 지킬 것이 많은 계정일수록 규칙도 더 엄해야 하기 때문이다.

이렇게 모아 둔 계정을 웹 서비스의 로그인에까지 이어 쓰는 방법은 Keycloak 스터디의 [17장](/study/keycloak/17-ldap)에 있다.

::: tip 핵심 정리
- SAM은 계정과 해시를 담고, LSA(`lsass.exe`)는 로그인을 확인해 토큰을 만들고, SRM은 커널에서 접근할 때마다 토큰과 ACL을 견준다.
- 루트 키는 HKLM(컴퓨터 전체), HKU(모든 사용자), HKCU(지금 사용자), HKCR(확장자), HKCC(하드웨어 구성)다. 실제로 저장되는 것은 HKLM과 HKU다.
- 지금의 부팅은 POST, MBR이나 UEFI, `bootmgr`, `winload`, `ntoskrnl.exe`, `smss.exe`의 차례다. NTLDR과 `boot.ini`는 XP까지다.
- SID의 끝 번호 500은 관리자, 501은 손님, 1000부터는 새로 만든 계정이다. 이름을 바꿔도 SID는 그대로다.
- NTLM은 난수에 답하는 방식이라 해시만 훔쳐도 통한다. 도메인의 기본은 커버로스이고, 주소로 접속하면 NTLM으로 떨어진다.
- LAN Manager 인증 수준은 3까지가 보내는 쪽, 4와 5가 받는 쪽의 거부다. 5는 NTLMv2만 받는다.
- UAC는 관리자도 평소에는 표준 사용자의 토큰으로 일하게 하고, 동의한 프로그램에만 관리자의 토큰을 준다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2021년 2회 필기
어느 도서관의 검색용 PC에는 사서 네 사람이 저마다 계정을 두고 번갈아 로그인한다. 누가 로그인하든 똑같이 적용되도록 설정 하나를 레지스트리에 적으려고 한다. 어느 루트 키 아래에 적어야 하는가?

1. `HKEY_CURRENT_USER`
2. `HKEY_CLASSES_ROOT`
3. `HKEY_CURRENT_CONFIG`
4. `HKEY_LOCAL_MACHINE`

답: 4

컴퓨터 전체에 듣는 설정은 HKLM에 적는다. 누가 로그인하든 같은 값을 읽는다.

1번의 HKCU는 지금 로그인한 사람의 자리로 가는 바로 가기라서, 여기에 적으면 적은 사서 한 사람에게만 듣는다. 네 사람 모두에게 적용하려면 저마다 로그인해서 네 번 적어야 한다. HKCR은 확장자와 프로그램의 연결, HKCC는 지금의 하드웨어 구성이다(2절).
:::

::: quiz 기출 2023년 1회 필기
로컬 계정으로 로그인해 파일 하나를 열기까지의 일을 적은 메모다. (가), (나), (다)를 차례로 바르게 이은 것은?

```text
로그인할 때  (가)가 비밀번호를 넘겨받아 확인하고 액세스 토큰을 만든다.
            확인할 때는 (나)에 들어 있는 해시와 견준다.
파일을 열 때  (다)가 토큰과 파일의 ACL을 견줘 허락하거나 막고 감사 기록을 낸다.
```

1. LSA, SAM, SRM
2. SAM, LSA, SRM
3. SRM, SAM, LSA
4. LSA, SRM, SAM

답: 1

확인하고 토큰을 만드는 쪽이 LSA(`lsass.exe`), 계정과 해시를 담아 둔 곳이 SAM, 커널 안에서 접근할 때마다 지키는 쪽이 SRM이다.

2번은 LSA와 SAM을 바꿔 놓았다. SAM은 자료를 담아 둔 곳이지 토큰을 만드는 곳이 아니다. 언제 일하는지로 가르면 쉽다. LSA와 SAM은 로그인할 때 한 번, SRM은 파일을 열 때마다 일한다(3절).
:::

::: quiz 기출 2018년 1회 필기
어느 서버에서 계정 넷의 이름과 SID를 뽑았다. 관리자가 이름을 바꿔 두었지만, 윈도우를 설치할 때부터 있던 관리자 계정은 어느 것인가?

```text
admin     S-1-5-21-3604417952-2218840317-1097265508-1003
support   S-1-5-21-3604417952-2218840317-1097265508-1001
orchard   S-1-5-21-3604417952-2218840317-1097265508-500
visitor   S-1-5-21-3604417952-2218840317-1097265508-501
```

1. `admin`
2. `support`
3. `orchard`
4. `visitor`

답: 3

SID의 맨 끝인 RID가 500이면 처음부터 있던 Administrator다. 이름을 `orchard`로 바꿔도 번호는 바뀌지 않는다.

`admin`은 이름만 그럴듯할 뿐 RID가 1003이라 나중에 사람이 만든 계정이다. 관리자처럼 보이는 이름을 미끼로 둔 것일 수도 있다. `visitor`의 501은 손님 계정 Guest다. 가운데의 긴 숫자 셋이 넷 모두 같은 것은 같은 컴퓨터에서 만든 계정이라는 뜻이다(3절).
:::

::: quiz 기출 2020년 2회 필기
Administrators 그룹에 든 직원이 자기 PC에 프로그램을 설치하려 하자, 화면이 어두워지며 이 프로그램이 PC를 바꾸도록 허용할지 묻는 창이 떴다. 이 기능이 하는 일로 맞는 것은?

1. 설치 파일에 서명이 없으면 실행을 막는다
2. 평소에는 표준 사용자의 토큰을 쓰다가 동의한 프로그램에만 관리자의 토큰을 준다
3. 프로그램을 격리된 가상 공간에서 돌려 실제 시스템을 바꾸지 못하게 한다
4. 관리자 그룹에 든 사람의 비밀번호가 유출됐는지 확인한다

답: 2

사용자 계정 컨트롤(UAC)이다. 관리자가 로그인하면 토큰을 둘 만들어, 평소의 프로그램에는 권한을 덜어 낸 것을 달아 준다. 그래서 잘못 누른 악성코드가 관리자의 권한을 바로 얻지 못한다.

1번처럼 서명으로 막지는 않는다. UAC의 창에도 만든 곳의 서명을 확인한 결과가 나오지만, 서명이 없으면 없다고 알려 줄 뿐이다. 3번은 샌드박스의 설명이다. 화면이 어두워지는 것은 다른 프로그램이 예를 대신 누르지 못하도록 보안 데스크톱으로 넘어갔기 때문이다(3절).
:::

::: quiz 기출 2024년 1회 실기 단답형 3점
윈도우가 처음부터 만들어 두는 로컬 그룹이다. 그 컴퓨터의 모든 일을 할 수 있는 그룹은 (ㄱ)이다. 파일에 걸린 권한과 상관없이 모든 파일을 백업하고 되돌릴 수 있어 관리자만큼 조심해야 하는 그룹은 (ㄴ)이다. 프로그램은 쓰지만 컴퓨터 전체의 설정은 바꾸지 못하는, 보통 사용자가 드는 그룹은 (ㄷ)이다. 빈칸에 들어갈 그룹의 이름을 적어라.

답: ㄱ = Administrators | Administrator | 관리자 / ㄴ = Backup Operators | Backup Operator | 백업 운영자 / ㄷ = Users | User | 사용자

셋은 권한의 크기로 줄을 세워 두면 기억하기 쉽다. Administrators가 모두 할 수 있고, Users가 자기 것만 바꾼다. Backup Operators는 그 사이처럼 보이지만, 읽지 못할 파일이 없으므로 새어 나갈 수 있는 정보로 따지면 관리자와 다르지 않다.

그 밖에 원격 데스크톱으로 들어올 수 있는 Remote Desktop Users, 옛 판과 맞추려고 남겨 둔 Power Users, 가장 좁은 Guests가 있다(5절).
:::

### 예상 문제

::: quiz 예상 필기
윈도우 서버 2022가 켜지다가 `ntoskrnl.exe`를 읽지 못했다는 오류를 내고 멈췄다. 이때 이미 제 일을 마친 것끼리 묶은 것은?

1. 펌웨어의 자기 점검과 부팅 관리자(`bootmgr`)
2. 부팅 관리자(`bootmgr`)와 세션 관리자(`smss.exe`)
3. NTLDR과 NTDETECT.COM
4. 세션 관리자(`smss.exe`)와 `lsass.exe`

답: 1

지금의 윈도우는 자기 점검(POST), 부팅할 곳 찾기, `bootmgr`, `winload`, `ntoskrnl.exe`, `smss.exe`의 차례로 켜진다. 커널 파일을 읽는 것은 로더인 `winload`의 일이므로, 그 앞의 자기 점검과 부팅 관리자는 이미 끝났다.

`smss.exe`는 커널이 띄우고 `lsass.exe`는 그보다 뒤에 뜨므로 2번과 4번은 아직 시작도 하지 않았다. 3번의 NTLDR과 NTDETECT.COM은 XP와 서버 2003까지 쓰던 것이라 서버 2022에는 없다(1절).
:::

::: quiz 예상 필기
어느 출판사에서 편집자 한 사람의 도메인 계정을 실수로 지웠다. 관리자가 같은 이름과 같은 비밀번호로 계정을 다시 만들었고 로그인도 잘 된다. 그런데 이 편집자의 이름으로 권한을 준 원고 폴더가 열리지 않는다. 까닭은?

1. 비밀번호의 해시가 전과 달라졌다
2. 새 계정으로 처음 로그인하면 하루 동안 파일을 열 수 없다
3. 폴더의 권한이 계정의 이름으로 적혀 있어 다시 읽어야 한다
4. 새 계정의 SID가 폴더의 ACL에 적힌 SID와 다르다

답: 4

ACL에는 이름이 아니라 SID가 적힌다. SID는 한 번 쓰면 다시 쓰지 않으므로 이름이 같아도 새 계정은 새 번호를 받는다. 폴더의 ACL에는 지워진 계정의 SID가 남아 있어서, 새 계정에 권한을 다시 주어야 열린다.

3번이 거꾸로 적은 보기다. 이름으로 적혀 있었다면 오히려 문제없이 열렸을 것이다. 비밀번호의 해시는 로그인할 때 쓰는 것이라 파일의 권한과 상관이 없다(3절).
:::

::: quiz 예상 필기
어느 병원의 도메인 서버(윈도우 서버 2019)에서 다음 값을 확인했다. 이 서버에서 벌어지는 일로 맞는 것은?

```text
HKEY_LOCAL_MACHINE\SYSTEM\CurrentControlSet\Control\Lsa
    LmCompatibilityLevel    REG_DWORD    0x3
```

1. NTLMv2로만 응답하고, LM과 NTLM으로 온 응답은 거부한다
2. NTLMv2로만 응답하지만, NTLM으로 온 응답도 받아 준다
3. LM과 NTLM으로 응답하고, NTLMv2로 온 응답은 거부한다
4. 커버로스만 쓰고, NTLM 계열은 보내지도 받지도 않는다

답: 2

LAN Manager 인증 수준의 3은 내가 보내는 응답을 NTLMv2로 고정할 뿐, 받는 쪽의 문은 그대로 열어 둔다. 옛 장비가 NTLM으로 답해도 거부하지 않는다.

1번은 값이 5일 때의 모습이다. 4면 LM만 거부한다. 받는 쪽까지 막으려면 도메인 서버의 값을 5로 올리되, 옛 방식밖에 못 쓰는 장비가 남아 있는지 먼저 확인해야 한다(4절).
:::

::: quiz 예상 필기
`saessak.example` 도메인에 든 PC에서 도메인 계정으로 로그인한 직원들이 파일 서버(`file`, 192.168.20.20)를 저마다 다르게 열었다. 모두 기본 설정이다. 커버로스가 아니라 NTLM으로 인증하게 되는 것은?

1. `\\file\harvest`를 처음 열었다
2. `\\file.saessak.example\harvest`를 열었다
3. `\\192.168.20.20\harvest`를 열었다
4. `\\file\harvest`를 닫았다가 10분 뒤에 다시 열었다

답: 3

커버로스의 티켓은 서버의 이름으로 청한다. 주소로 열면 청할 이름이 없으므로 윈도우는 커버로스를 시도하지 않고 NTLM으로 넘어간다.

1번과 2번은 짧은 이름과 긴 이름의 차이일 뿐 둘 다 이름이라 티켓을 받을 수 있다. 4번은 받아 둔 티켓의 끝 시각이 지나지 않았으니 그대로 다시 낸다. 로컬 계정으로 들어가거나 도메인 서버에 닿지 않을 때도 NTLM으로 떨어진다(4절).
:::

::: quiz 예상 실기 서술형 12점
어느 회사는 직원 PC 마흔 대의 로컬 관리자 비밀번호를 모두 같게 맞춰 두었다. 한 대가 악성코드에 감염된 뒤, 비밀번호를 알아낸 흔적이 없는데도 나머지 PC에 관리자로 접속한 기록이 남았다. 물음에 답하라.

1. NTLM이 비밀번호를 네트워크로 보내지 않고 본인임을 확인하는 과정을 쓰라.
2. 비밀번호를 모르는 공격자가 어떻게 다른 PC에 들어갈 수 있었는지 쓰라.
3. 같은 일이 되풀이되지 않게 하는 대책 두 가지를 까닭과 함께 쓰라.

답: 서술

1. 서버가 난수(시도)를 보내면, 사용자의 PC가 비밀번호의 해시로 그 난수를 계산한 값(응답)을 돌려준다. 확인하는 쪽은 보관해 둔 해시로 똑같이 계산해 두 값이 같은지 본다.
2. 응답을 만드는 데 쓰는 것은 비밀번호가 아니라 해시다. 공격자는 감염된 PC에서 로컬 관리자의 해시를 훔쳐 그대로 응답을 계산했다(패스 더 해시). NTLM의 해시에는 솔트가 없어 비밀번호가 같으면 해시도 같으므로, 한 대의 해시가 마흔 대에 모두 통했다.
3. 첫째, Windows LAPS로 PC마다 로컬 관리자 비밀번호를 다르게 두고 주기적으로 바꾼다. 한 대의 해시를 훔쳐도 다른 PC에서는 통하지 않는다. 둘째, LSA 보호를 켜 `lsass.exe`의 메모리를 다른 프로그램이 읽지 못하게 한다. 훔칠 해시를 꺼내기 어려워진다.

채점 기준(4점씩)

- 1번: 난수를 보내고, 해시로 계산해 답하고, 확인하는 쪽이 같은 계산으로 견준다는 세 단계를 썼다. 비밀번호를 해시해서 보낸다고 쓰면 2점이다.
- 2번: 해시만으로 응답을 만들 수 있다는 것과, 비밀번호가 같아 해시도 같다는 것을 모두 썼다. 하나만 쓰면 2점이다.
- 3번: 대책 둘을 저마다 까닭과 함께 썼다. 이름만 쓰면 하나에 1점이다. 로컬 관리자 계정을 끄거나, 로컬 계정의 네트워크 접속을 막거나, 도메인에서 NTLM을 줄이고 커버로스를 쓰는 것도 까닭이 맞으면 인정한다.

1번에서 난수를 빠뜨리기 쉽다. 난수가 없으면 응답이 늘 같아서, 엿들은 응답을 그대로 다시 보내는 재전송 공격이 통한다.
:::

::: quiz 예상 실기 실무형 16점
어느 화물 회사의 창고 관리 서버에서 뽑은 출력이다. 오늘은 2026년 12월 22일이고, `Administrator`와 `CARGO\Domain Admins`는 있어야 할 구성원이라고 확인했다. 물음에 답하라.

```text
C:\> net localgroup Administrators
Members
-------------------------------------------------------------------------------
Administrator
CARGO\Domain Admins
scanner01

C:\> net localgroup "Backup Operators"
Members
-------------------------------------------------------------------------------
parttime3

C:\> net user scanner01
Account active               Yes
Account expires              Never
Password last set            3/2/2023 10:21:44 AM
Password expires             Never
Password required            No
Last logon                   12/22/2026 2:14:09 AM

C:\> net user parttime3
Account active               Yes
Password expires             1/14/2027 9:00:12 AM
Password required            Yes
Last logon                   7/3/2026 5:52:30 PM
```

1. `scanner01`은 바코드 기계가 파일 하나를 올릴 때 쓰는 계정이다. 그룹에서 드러난 문제와 조치를 쓰라.
2. `scanner01`의 비밀번호 설정에서 드러난 문제를 근거가 되는 줄과 함께 두 가지 쓰고 조치를 쓰라.
3. `parttime3`은 지난여름에 일한 아르바이트생의 계정이다. 이 계정이 든 그룹이 왜 위험한지 쓰라.
4. `parttime3`의 계정을 어떻게 처리할지 명령과 함께 쓰라.

답: 서술

1. 파일 하나를 올리는 계정이 Administrators에 들어 있어 최소 권한에 어긋난다. 기계가 뚫리면 서버 전체를 빼앗긴다. `net localgroup Administrators scanner01 /delete`로 빼고, 파일을 올릴 폴더에만 쓰기 권한을 준다.
2. `Password required No`는 비밀번호를 비워 둘 수 있다는 뜻이다. `Password expires Never`와 2023년 3월의 `Password last set`은 3년 넘게 같은 비밀번호를 쓰고 있다는 뜻이다. 길고 추측하기 어려운 비밀번호로 바꾸고, 비밀번호를 반드시 두게 한다(`net user scanner01 /passwordreq:yes`).
3. Backup Operators는 파일에 걸린 권한과 상관없이 모든 파일을 백업할 수 있다. 읽기를 막아 둔 자료도 백업으로 떠서 다른 곳에 풀어 볼 수 있으니 관리자와 다름없다.
4. 일이 끝났고 7월 뒤로 로그인하지 않았으므로, `net localgroup "Backup Operators" parttime3 /delete`로 그룹에서 빼고 `net user parttime3 /active:no`로 끈다. 필요 없다고 확인되면 `net user parttime3 /delete`로 지운다.

채점 기준(4점씩)

- 1번: Administrators에 든 것이 지나친 권한이라는 근거와, 그룹에서 빼는 조치를 썼다. 하나만 쓰면 2점이다.
- 2번: `Password required`와 `Password expires`(또는 `Password last set`)의 두 줄을 근거로 들고 조치를 썼다. 근거가 하나면 2점이다.
- 3번: 파일 권한을 건너뛰어 모든 파일을 읽을 수 있다고 썼다. 백업을 할 수 있다고만 쓰면 2점이다.
- 4번: 계정을 끄거나 지우는 조치를 맞는 명령으로 썼다. 명령 없이 조치만 쓰면 2점이다.

`scanner01`의 마지막 로그인이 새벽 2시 14분이라는 것도 눈여겨볼 만하다. 창고가 쉬는 시간이라면 기계가 아니라 다른 사람이 쓴 것일 수 있으니, 어디서 들어왔는지를 [35장](/study/infosec-engineer/35-logs)의 로그온 기록으로 확인한다.
:::

## 다음 챕터

[윈도우의 파일과 공유](/study/infosec-engineer/29-windows-files-sharing)에서는 SRM이 견주던 파일의 ACL을 직접 읽어 본다. 폴더를 네트워크에 공유하면 문이 하나 더 생기는 까닭과, 디스크를 통째로 도둑맞았을 때 무엇이 자료를 지켜 주는지까지 이어진다.
