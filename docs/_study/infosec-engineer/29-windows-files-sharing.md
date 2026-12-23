---
title: "윈도우의 파일과 공유"
description: "NTFS 권한과 공유 권한이 겹칠 때의 결과를 icacls 출력으로 읽고, NetBIOS와 SMB의 포트, 관리 공유와 널 세션을 점검한다. 파일을 잠그는 EFS와 디스크를 잠그는 BitLocker도 견준다."
date: 2026-12-22
tags: [정보보안기사, 시스템 보안, 윈도우, NTFS, SMB, NetBIOS, BitLocker]
prev: /study/infosec-engineer/28-windows-architecture
next: /study/infosec-engineer/30-windows-hardening
---

# 윈도우의 파일과 공유

::: info 학습 목표
- `icacls`의 출력을 읽고, 공유 권한과 겹쳤을 때 무엇까지 할 수 있는지 판단할 수 있다.
- NetBIOS와 SMB가 쓰는 포트 넷을 구분하고, NetBIOS를 꺼야 하는 까닭과 끄는 차례를 쓸 수 있다.
- `net share`와 `net session`의 출력에서 관리 공유와 남겨 두면 안 되는 것을 가려 정리할 수 있다.
- 널 세션이 노리는 것을 설명하고 막는 설정을 고를 수 있다.
- EFS와 BitLocker를 비교하고 상황에 맞는 것을 고를 수 있다.
:::

::: tip 시작하기 전에
SID와 토큰, 토큰을 ACL과 견주는 SRM은 [28장](/study/infosec-engineer/28-windows-architecture)에 있다. 4절은 대칭키와 공개키를 함께 쓰는 [9장](/study/infosec-engineer/09-public-key)의 방식을 이어서 쓴다.
:::

준호가 밭에서 찍은 수확 사진을 파일 서버에 올리려는데 자꾸 거절된다. 소라가 `file` 서버에서 폴더의 속성을 열어 보니, 준호가 든 Field 그룹은 분명히 파일을 고칠 수 있게 되어 있다. 권한이 있는데 왜 안 될까?

28장에서는 SRM이 토큰과 ACL을 견줘 문을 열어 준다고 했다. 그런데 네트워크로 온 준호는 그 앞에서 문을 하나 더 지난다. 그 문을 찾는 데서 시작해, 공유가 드나드는 포트와, 아무도 만들지 않았는데 열려 있는 공유를 차례로 살핀다. 마지막에는 문을 지켜 줄 윈도우가 아예 꺼져 있을 때, 곧 디스크를 통째로 도둑맞았을 때를 생각한다.

필기에서는 살펴본 21개 회차 가운데 11개 회차에 나왔고, 열일곱 문항 가운데 열 문항이 3절의 관리 공유와 널 세션을 물었다. 실기는 NetBIOS를 끄는 까닭과 방법을 2023년 2회와 2025년 1회에 물었다. 명령의 출력은 28장처럼 공식 문서의 모양을 따른 예시이고, 영어판 윈도우의 것이다.

## 1. NTFS 권한과 공유 권한

준호가 `\\file\harvest`로 연 폴더는 서버의 `D:\harvest`다. 같은 폴더인데도 어디로 들어오느냐에 따라 지나는 문의 수가 다르다.

![네트워크로 온 준호는 공유 권한과 NTFS 권한을 차례로 지나고 서버 앞의 시험 계정은 NTFS 권한만 지나는 그림](/images/study-infosec-engineer/29-share-ntfs-light.png)
![네트워크로 온 준호는 공유 권한과 NTFS 권한을 차례로 지나고 서버 앞의 시험 계정은 NTFS 권한만 지나는 그림](/images/study-infosec-engineer/29-share-ntfs-dark.png)

위쪽이 준호가 온 길이다. 네트워크로 온 사람은 폴더를 공유할 때 건 **공유 권한**(share permission)을 먼저 지나고, 그다음에 폴더 자체에 걸린 **NTFS 권한**을 지난다. 두 문은 따로 셈하고 [더 좁은 쪽](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-r2-and-2008/cc754178(v=ws.11))이 결과가 된다. 소라가 확인한 것은 둘째 문뿐이었다. 첫째 문은 읽기에 맞춰져 있었으니 사진이 올라갈 리 없다. 공유를 만들 때 권한을 고르지 않으면 [Everyone 읽기](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc784499(v=ws.10))가 저절로 들어가는데, 그것을 그대로 둔 것이다.

아래쪽은 소라가 해 본 실험이다. 준호처럼 Field 그룹에만 넣은 시험 계정으로 서버 앞에 앉아 같은 폴더를 열었더니 파일이 잘 만들어졌다. 서버에 앉아서 열면 공유 권한을 만나지 않기 때문이다. 원격 데스크톱으로 들어온 사람도 서버 앞에 앉은 것과 같다. 그러니 공유 권한만 조이고 NTFS 권한을 느슨하게 두면, 서버에 로그인할 수 있는 사람 앞에는 아무 문도 없는 셈이다. 자료를 지키는 일은 언제나 NTFS 권한이 맡아야 한다.

공유 권한은 읽기, 변경, 모든 권한의 세 가지뿐이고 폴더에만 건다. 안에 든 파일마다 다르게 줄 수는 없다. 소라는 공유 권한에서 Everyone을 지우고 Field 그룹에 변경을 주었다. 이제 두 문이 모두 열려 사진이 올라간다.

공유 권한을 Everyone 모든 권한으로 활짝 열어 두고 NTFS 권한 하나로만 관리하는 방법도 있다. 고칠 곳이 하나로 줄어 편하지만 점검에서는 걸린다. 18장에서 만난 상세가이드는 윈도우 서버의 점검 항목에 W로 시작하는 번호를 붙였는데, 그 가운데 W-16이 공유 권한에 Everyone이 남아 있는지를 본다.

### icacls로 읽기

NTFS 권한은 [`icacls`](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/icacls)로 본다. 옛 자료에는 `cacls`라는 앞선 이름으로 나온다.

```text
C:\> icacls D:\harvest
D:\harvest BUILTIN\Administrators:(OI)(CI)(F)
           NT AUTHORITY\SYSTEM:(OI)(CI)(F)
           SAESSAK\Field:(OI)(CI)(M)
           SAESSAK\Office:(OI)(CI)(RX)
           S-1-5-21-2847163059-1190462738-3305518274-1117:(OI)(CI)(M)

Successfully processed 1 files; Failed processing 0 files
```

한 줄이 ACL의 한 항목이다. 콜론 앞은 누구인지, 맨 끝의 괄호는 무엇을 할 수 있는지를 적은 것이다. 자주 보는 글자는 다섯이다.

| 글자 | 이름 | 할 수 있는 일 |
|---|---|---|
| `F` | 모든 권한 | 권한과 소유자 바꾸기까지 |
| `M` | 수정 | 읽기, 쓰기, 지우기 |
| `RX` | 읽기 및 실행 | 읽기, 프로그램 실행 |
| `R` | 읽기 | 내용과 속성 보기 |
| `W` | 쓰기 | 파일 만들기, 내용 쓰기 |

F와 M은 한 칸 차이처럼 보이지만, F를 가진 사람은 폴더의 권한 자체를 바꿔 남을 들이거나 내쫓을 수 있다. 그래서 일하는 사람에게는 M까지만 준다.

앞쪽의 괄호는 물려주는 방법이다. `(OI)`는 안에 든 파일에, `(CI)`는 안에 든 폴더에 이 줄을 물려준다는 뜻이다. 둘 다 있으면 앞으로 만들 것까지 같은 권한을 받는다. 반대로 `(I)`가 붙은 줄은 위 폴더에서 물려받은 것이다.

맨 아랫줄에는 이름 대신 SID가 있다. 앞부분이 28장에서 본 소라의 SID와 같으니 새싹농장 도메인에 있던 계정인데, 지금은 지워져서 이름을 찾지 못하는 것이다. SID는 다시 쓰지 않으니 새로 온 사람이 이 줄로 들어올 일은 없다. 그래도 이런 줄이 쌓이면 정말 이상한 줄이 그 사이에 묻히므로 지워 둔다. 이때는 번호 앞에 별표를 붙인다. 권한을 줄 때는 `/remove` 자리에 `/grant`를 쓴다.

```text
C:\> icacls D:\harvest /remove *S-1-5-21-2847163059-1190462738-3305518274-1117
C:\> icacls D:\harvest /grant SAESSAK\Field:(OI)(CI)M
```

### 여러 줄이 겹칠 때

준호가 Field와 Office에 모두 들어 있다면 어느 줄을 따를까? 허용은 더해진다. Office로 읽고 Field로 고칠 수 있으니 결과는 수정이다. 공유 권한과 NTFS 권한 사이에서는 좁은 쪽을 따르지만, NTFS 권한 안에서 그룹끼리는 합치는 것이다.

거부(deny)가 끼면 읽는 차례가 중요해진다. 윈도우는 ACL을 위에서부터 읽다가 답이 나오면 멈추는데, 항목은 다음 [순서로](https://learn.microsoft.com/en-us/windows/win32/secauthz/order-of-aces-in-a-dacl) 놓인다.

1. 그 파일에 직접 건 거부
2. 그 파일에 직접 건 허용
3. 위 폴더에서 물려받은 거부
4. 위 폴더에서 물려받은 허용

그래서 거부가 허용보다 앞선다는 말은 절반만 맞다. 직접 건 것끼리, 물려받은 것끼리는 거부가 이긴다. 그러나 파일에 직접 준 허용은 위에서 물려받은 거부보다 먼저 읽힌다. 상위 폴더에서 막아 두었다고 안심하면 안 되는 까닭이 여기에 있다. 거부는 그룹 전체에 권한을 주면서 그 안의 한 사람만 빼야 할 때 쓴다. 보통은 허용을 주지 않는 것으로 충분하다. 명단에 없는 사람은 어차피 열지 못한다.

### 옮기면 따라가고, 복사하면 바뀐다

소라가 자기만 보려고 권한을 조여 둔 급여표를 수확 폴더로 복사하면 누가 볼 수 있을까? 복사한 파일은 새로 만든 파일과 같아서 [새 폴더의 권한을 물려받는다](https://learn.microsoft.com/en-us/troubleshoot/windows-client/windows-security/permissions-on-copying-moving-files). 그 폴더에 권한이 있는 Field와 Office가 모두 읽게 된다. 원래 권한이 따라가는 것은 같은 볼륨 안에서 옮겼을 때뿐이다. 볼륨은 `C:`나 `D:`처럼 글자 하나가 붙은 디스크의 구역이다.

| 한 일 | 같은 볼륨 | 다른 볼륨 |
|---|---|---|
| 복사 | 새 폴더의 권한 | 새 폴더의 권한 |
| 이동 | 원래 권한 그대로 | 새 폴더의 권한 |

다른 볼륨으로 옮기는 것은 복사한 뒤 원본을 지우는 일이라 복사와 결과가 같다. 같은 볼륨에서 옮긴 파일에 원래 권한이 남아 다른 사람이 열지 못하면, `icacls 파일 /reset`으로 새 폴더의 권한을 물려받게 한다. 반대로 서버를 바꾸느라 폴더를 통째로 복사할 때처럼 권한까지 지켜야 하면 `robocopy`에 [`/sec`](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/robocopy)를 붙인다. 붙이지 않으면 권한은 따라가지 않는다.

지금까지의 이야기는 NTFS 볼륨에서만 통한다. [23장](/study/infosec-engineer/23-os-basics)에서 보았듯 FAT32와 exFAT에는 권한을 적을 칸이 없다. 그런 볼륨을 공유하면 문이 공유 권한 하나로 줄어든다. 점검할 때 파일 시스템이 NTFS인지부터 보는 것(W-61)은 그래서다.

## 2. NetBIOS와 SMB

폴더의 권한은 맞췄다. 그런데 그 폴더까지 오는 길이 네트워크에 몇 갈래나 열려 있는지는 세어 본 적이 없다. 포트는 서버가 접속을 받는 창구의 번호다. 소라가 `netstat`으로 `file`이 기다리는 포트를 보니 공유와 관련된 것이 넷이나 됐다. 볼 줄만 추렸다.

```text
C:\> netstat -an

Active Connections

  Proto  Local Address          Foreign Address        State
  TCP    0.0.0.0:445            0.0.0.0:0              LISTENING
  TCP    192.168.20.20:139      0.0.0.0:0              LISTENING
  UDP    192.168.20.20:137      *:*
  UDP    192.168.20.20:138      *:*
```

폴더 하나를 나누는 데 포트가 넷이나 되는 것은 옛 방식과 지금 방식이 한 서버에 함께 켜져 있기 때문이다. 공유를 실어 나르는 방식은 그동안 두 번 바뀌었다.

![SMB를 NetBEUI가 나르던 때, 137에서 139번 포트가 나르던 때, TCP 445번이 나르는 지금을 나란히 놓은 그림](/images/study-infosec-engineer/29-smb-stack-light.png)
![SMB를 NetBEUI가 나르던 때, 137에서 139번 포트가 나르던 때, TCP 445번이 나르는 지금을 나란히 놓은 그림](/images/study-infosec-engineer/29-smb-stack-dark.png)

맨 위의 **SMB**(Server Message Block)는 파일과 프린터를 나눠 쓰는 대화의 규칙이다. 이것은 세 시대 내내 그대로이고, 아래에서 실어 나르는 것이 바뀌었다.

처음에는 사무실 하나에 있는 컴퓨터끼리 이름을 불러 대화를 열면 됐다. 그 일을 해 주던 프로그램 인터페이스가 **NetBIOS**(Network Basic Input/Output System)이고, 그 말을 랜, 곧 사무실 안의 네트워크에 실어 나른 것이 **NetBEUI**(NetBIOS Extended User Interface)다. 이름이 비슷해 헷갈리기 쉬운데, 앞의 것은 프로그램이 부르는 창구이고 뒤의 것은 짐을 나르는 전송 방식이다. NetBEUI에는 IP 주소 같은 것이 없어서 라우터를 넘지 못한다.

사무실끼리 이어지자 NetBIOS를 TCP/IP에 얹어 라우터를 넘게 했다. 이름을 찾는 일, 여럿에게 알리는 일, 대화를 여는 일이 이때 [포트를 하나씩 받아](https://www.rfc-editor.org/rfc/rfc1002.html) 137, 138, 139가 됐다. 그리고 윈도우 2000부터는 SMB가 NetBIOS를 거치지 않고 [445번 포트로 바로](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/direct-hosting-of-smb-over-tcpip) 다닌다.

| 포트 | 이름 | 하는 일 |
|---|---|---|
| 137번(UDP) | NetBIOS 이름 서비스 | 컴퓨터 이름을 주소로 바꾼다 |
| 138번(UDP) | NetBIOS 데이터그램 서비스 | 랜의 여럿에게 한꺼번에 알린다 |
| 139번(TCP) | NetBIOS 세션 서비스 | NetBIOS를 거쳐 SMB를 나른다 |
| 445번(TCP) | SMB 직접 연결 | NetBIOS 없이 SMB를 나른다 |

이름, 알림, 대화의 차례로 137, 138, 139다. 짧게 묻고 알리는 앞의 둘은 보내고 마는 UDP를, 오래 이어 가는 대화는 도착을 확인하는 TCP를 쓴다([46장](/study/infosec-engineer/46-tcp-udp)).

### NetBIOS를 끄는 까닭과 방법

지금의 공유는 445번 하나면 된다. 나머지 셋은 옛 컴퓨터를 위해 남아 있는 길인데, 열어 두면 두 가지가 나빠진다. 먼저 정보가 샌다. 이름 서비스는 상대가 누구인지 묻지 않고 이 컴퓨터의 이름과 도메인을 알려 주므로 공격자에게 첫 단서가 된다. 또 바깥에서 닿을 수 있게 된다. 인터넷에 이어진 랜카드에도 NetBIOS가 묶여 있으면, 바깥의 누구나 139번으로 공유 폴더에 접속해 볼 수 있다.

이렇게 프로토콜을 랜카드에 묶어 두는 것을 바인딩(binding)이라고 한다. 점검 기준 W-20은 이 묶음을 풀었는지 본다. 푸는 차례는 이렇다.

1. 네트워크 연결에서 그 카드의 속성을 연다.
2. 인터넷 프로토콜 버전 4(TCP/IPv4)의 속성을 열고 고급을 누른다.
3. WINS 탭에서 "NetBIOS over TCP/IP 사용 안 함"을 고른다.

카드마다 따로 하는 설정이라 카드가 둘이면 두 번 한다. 다 풀고 `netstat -an`을 다시 치면 137, 138, 139가 사라지고 445만 남는다. 공유 폴더는 그대로 열린다. NetBIOS를 껐다고 공유가 막히지는 않는다는 말이고, 뒤집으면 공유까지 막으려면 445번도 닫아야 한다는 말이다. 그래서 회사의 바깥 방화벽에서는 445번을 [들어오는 쪽과 나가는 쪽 모두](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-secure-traffic) 막고 137번부터 139번까지도 함께 막는다. 공유를 아예 하지 않는 서버라면 랜카드에서 파일 및 프린터 공유를 끈다.

### SMB의 판

바깥으로 열린 445번이 얼마나 위험한지는 2017년의 랜섬웨어 워너크라이([25장](/study/infosec-engineer/25-malware))가 보여 주었다. SMB의 첫 판인 SMBv1의 [버그](https://learn.microsoft.com/en-us/security-updates/securitybulletins/2017/ms17-010)를 타고, 아무도 파일을 열지 않았는데 컴퓨터에서 컴퓨터로 퍼졌다. 윈도우 10의 1709판과 서버 2019부터는 SMBv1을 [기본으로 깔지 않는다](https://learn.microsoft.com/en-us/windows-server/storage/file-server/troubleshoot/smbv1-not-installed-by-default-in-windows). 오래된 서버에 켜져 있는지는 파워셸에서 본다.

```text
PS C:\> Get-SmbServerConfiguration | Format-List EnableSMB1Protocol

EnableSMB1Protocol : False
```

`True`가 나오면 `Set-SmbServerConfiguration -EnableSMB1Protocol $false`로 끈다. 비스타와 서버 2008부터 쓴 SMBv2와, 윈도우 8과 서버 2012부터 쓴 SMBv3은 그대로 둔다. SMBv3은 오가는 내용을 암호화할 수 있다.

내용을 가리는 것이 암호화라면, 도중에 고쳐지는 것을 막는 쪽은 SMB 서명(SMB signing)이다. 이름은 서명이지만 개인키로 하는 전자서명이 아니다. 로그인할 때 나눈 세션 키로 메시지마다 [검사값을 붙이는 것](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-signing-overview)이라, [11장](/study/infosec-engineer/11-mac)의 메시지 인증 코드에 든다. 윈도우 11은 24H2판부터 이것을 기본으로 요구한다.

::: warning 교재와 지금이 다른 것
시험은 NetBIOS의 137번부터 139번까지를 여전히 묻지만(2021년 1회, 2023년 1회), 지금의 공유는 445번으로 바로 간다. NetBEUI는 윈도우 2000이 마지막이다. 윈도우 11 24H2와 서버 2025는 공유를 켜도 방화벽에서 137번부터 139번까지를 [열지 않는다](https://learn.microsoft.com/en-us/windows-server/storage/file-server/smb-security-hardening). 시험에서 포트의 짝을 물으면 넷 모두 표대로 답한다.
:::

## 3. 관리 공유와 널 세션

들어오는 길을 정리했으니, 그 길로 무엇을 내놓았는지 볼 차례다. [`net share`](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/hh750728(v=ws.11))는 이 컴퓨터가 공유하는 것을 모두 보여 준다.

```text
C:\> net share

Share name   Resource                        Remark

-------------------------------------------------------------------------------
ADMIN$       C:\Windows                      Remote Admin
C$           C:\                             Default share
D$           D:\                             Default share
IPC$                                         Remote IPC
harvest      D:\harvest                      Harvest photos
scan2019     D:\scan2019
The command completed successfully.
```

이번 가을에 소라가 만든 것은 `harvest` 하나인데 여섯 줄이 나왔다. 이름이 `$`로 끝나는 넷은 윈도우가 스스로 만든 **관리 공유**(administrative share)다. 멀리서 서버를 관리하거나 백업하는 프로그램이 쓰라고 드라이브를 통째로 열어 둔 것이다.

`$`는 네트워크 목록에 보이지 않게 할 뿐 잠그는 표시가 아니다. 이름을 아는 사람은 `\\file\C$`로 바로 찾아간다. 관리자만 들어올 수 있다지만, 뒤집으면 관리자의 비밀번호나 해시 하나로 디스크 전체가 열린다는 뜻이다. 22장의 패스 더 해시로 들어온 공격자가 옆 컴퓨터로 옮겨 갈 때 [이 공유](https://attack.mitre.org/techniques/T1021/002/)를 길로 쓴다. 이렇게 옮겨 다니는 공격이 실제 사고에서 어떻게 나타나는지는 보안 스터디의 [17장](/study/security/17-lateral-movement)에 있다.

| 관리 공유 | 가리키는 곳 | 지울 수 있나 |
|---|---|---|
| `C$`, `D$` | 드라이브 전체 | 지울 수 있다 |
| `ADMIN$` | 윈도우가 깔린 폴더 | 지울 수 있다 |
| `IPC$` | 프로그램끼리 통하는 파이프 | 지울 수 없다 |
| `NETLOGON`, `SYSVOL` | 도메인 서버의 정책과 스크립트 | 지우면 안 된다 |

`IPC$`만 가리키는 폴더가 없다. 파일을 나누는 곳이 아니라, 서로 다른 컴퓨터의 프로그램이 이야기를 주고받는 통로인 명명된 파이프(named pipe)로 들어가는 문이기 때문이다.

### 지우고, 다시 생기지 않게

공유는 이름 뒤에 `/delete`를 붙여 없앤다. 나눠 쓰기를 그만두는 것이라 폴더와 파일은 그대로 남는다.

```text
C:\> net share D$ /delete
D$ was deleted successfully.
```

그런데 관리 공유는 이것으로 끝나지 않는다. 서버를 다시 켜면 `D$`가 되살아나 있다. 켜질 때마다 윈도우가 새로 만들기 때문이다. 그래서 만들지 말라고 레지스트리에 [적어 둔다](https://learn.microsoft.com/en-us/troubleshoot/windows-server/networking/remove-administrative-shares).

```text
C:\> reg add HKLM\SYSTEM\CurrentControlSet\Services\LanmanServer\Parameters /v AutoShareServer /t REG_DWORD /d 0
```

서버에서는 `AutoShareServer`를, 윈도우 11 같은 PC에서는 `AutoShareWks`를 0으로 둔다. 이 값은 `IPC$`와 사람이 만든 공유에는 듣지 않는다. 문서마다 권하는 것이 다르다는 점도 알아 두자. 마이크로소프트는 관리 프로그램이 쓰는 것이라 되도록 그대로 두라고 하고, 점검 기준 W-17은 없애라고 한다. 점검을 받는 서버라면 백업 프로그램이 이 공유를 쓰는지 확인한 다음 없앤다.

사람이 만든 `scan2019`도 남겨 둘 까닭이 없다. 2019년에 스캐너로 읽은 문서를 받으려고 연 폴더인데 지금은 쓰는 사람이 없다. 쓰지 않는 공유는 들여다보는 사람도 없어서, 권한이 잘못 열려 있어도 아무도 모른다. `net share scan2019 /delete`로 없앤다.

### 누가 붙어 있나

28장에서 권한을 급하게 거둘 때는 이어져 있는 세션까지 끊어야 한다고 했다. 지금 이 서버의 공유에 누가 붙어 있는지는 [`net session`](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-r2-and-2012/hh750729(v=ws.11))으로 본다.

```text
C:\> net session

Computer               User name            Client Type       Opens Idle time

-------------------------------------------------------------------------------
\\192.168.30.37        junho                                     2 00:00:41
\\192.168.30.38        label01                                   0 03:12:05
The command completed successfully.
```

`Opens`는 열어 둔 파일의 수이고 `Idle time`은 아무 일도 하지 않은 시간이다. 둘째 줄은 택배 상자에 붙일 라벨을 뽑는 PC인데, 연 파일도 없이 세 시간 넘게 붙어만 있다. 사람이 자리를 비운 PC일 수 있으니 끊는다.

```text
C:\> net session \\192.168.30.38 /delete
```

컴퓨터 이름을 빼고 `net session /delete`만 치면 모든 사람이 한꺼번에 끊기고, 저장하지 않은 것을 잃을 수 있다. 하나씩 끊는 수고를 덜려면, 15분 동안 쓰지 않은 세션은 저절로 끊기게 정해 둔다. 15분은 점검 기준 W-56의 값이고, `net config server /autodisconnect:15`로 바꾼다. 끊겼다가도 파일을 다시 열면 저절로 이어지므로 쓰는 사람은 알아채지 못한다.

`net use`는 방향이 반대다. 내가 남의 공유에 붙어 있는 것을 보여 주고, `net use Z: \\file\harvest`처럼 드라이브 글자를 달아 준다. 셋은 누구 쪽에서 보느냐로 갈린다.

| 명령 | 보여 주는 것 | `/delete`를 붙이면 |
|---|---|---|
| `net share` | 내가 내놓은 공유 | 그 공유를 없앤다 |
| `net session` | 내 공유에 붙은 사람 | 그 사람을 끊는다 |
| `net use` | 내가 붙은 남의 공유 | 내 연결을 뗀다 |

### 이름 없이 들어오는 널 세션

관리 공유 가운데 지울 수 없는 `IPC$`가 남았다. NT와 2000 시절에는 이름과 비밀번호를 빈칸으로 둔 채로도 여기에 붙을 수 있었다. 이것을 **널 세션**(null session)이라고 한다. 컴퓨터끼리 목록을 주고받으라고 열어 둔 길이었는데, 공격자도 같은 길로 들어와 계정과 공유의 이름을 받아 갔다. 로그인에 필요한 이름과 비밀번호 가운데 하나를 거저 얻은 셈이다.

문을 없앨 수 없으니, 이름 없는 사람이 물으면 답하지 않게 한다. 정하는 곳은 로컬 보안 정책의 보안 옵션이고, 값은 레지스트리의 `HKLM\SYSTEM\CurrentControlSet\Control\Lsa`에 적힌다.

| 값의 이름 | 정하는 것 | 기본값 | 점검 값 |
|---|---|---:|---:|
| `RestrictAnonymousSAM` | 계정 목록을 막는다 | 1 | 1 |
| `RestrictAnonymous` | 공유 목록까지 막는다 | 0 | 1 |
| `EveryoneIncludesAnonymous` | 익명을 Everyone에 넣는다 | 0 | 0 |

지금의 윈도우는 계정의 목록을 처음부터 막아 두었다. 공유의 목록까지 막으려면 둘째 값을 [1로 바꾼다](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-10/security/threat-protection/security-policy-settings/network-access-do-not-allow-anonymous-enumeration-of-sam-accounts-and-shares). 점검 기준 W-51이 보는 것이 이 값이다. 셋째는 방향이 반대라서 0이어야 한다. 1이면 이름 없는 사람까지 Everyone에게 준 권한을 누린다.

::: warning 교재와 지금이 다른 것
윈도우 2000에는 `RestrictAnonymous`를 [2로 두라는 안내](https://learn.microsoft.com/en-us/previous-versions/tn-archive/bb418944(v=technet.10))도 있었다. 익명 접근을 아예 막던 값이고, 지금은 표처럼 값이 나뉘어 1을 쓴다. 시험에서 널 세션이 붙는 공유를 물으면 `IPC$`, 막는 레지스트리 값을 물으면 `RestrictAnonymous`로 답한다.
:::

## 4. BitLocker와 EFS

여기까지의 문은 모두 윈도우가 지킨다. 그러면 윈도우가 꺼져 있을 때는 누가 지킬까? 소라가 출장길에 노트북을 잃어버렸다고 하자. 주운 사람은 로그인 창과 씨름할 까닭이 없다. 디스크를 꺼내 자기 컴퓨터에 꽂으면, ACL에 무엇이 적혀 있든 파일이 열린다. ACL은 그것을 지켜 주는 윈도우가 있을 때만 힘이 있는데, 이제 그 디스크를 읽는 윈도우의 관리자는 주운 사람이기 때문이다.

그래서 자료 자체를 암호문으로 바꿔 둔다. 윈도우에는 방법이 둘 있다. 볼륨을 통째로 잠그는 BitLocker와, 파일마다 주인의 키로 잠그는 EFS다.

### 볼륨을 통째로 잠그는 BitLocker

[BitLocker](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/)는 볼륨 하나를 AES(128비트 또는 256비트)로 암호화한다. 잠글 파일을 고를 필요가 없고, 프로그램이 흘린 임시 파일까지 모두 암호문이 된다.

키는 어디에 둘까? 같은 디스크에 두면 함께 도둑맞는다. 그래서 [24장](/study/infosec-engineer/24-secure-os-tpm)에서 본 대로 메인보드의 보안 칩인 TPM에 봉인해 둔다. TPM은 부팅 과정이 봉인할 때와 같아야 키를 내준다. 디스크만 떼어 가면 키가 없고, 부팅 파일을 바꿔치기해도 키가 나오지 않는다. 노트북을 통째로 가져간 사람이 그대로 켜면 로그인 창까지는 뜬다. 거기까지도 막으려면 켤 때마다 PIN을 넣게 하거나 USB에 담은 시작 키를 꽂게 한다. TPM이 없는 컴퓨터도 시작 키나 비밀번호로 쓸 수는 있지만, 부팅 파일이 바뀌었는지는 확인하지 못한다.

소라의 노트북이 제대로 잠겨 있는지 보자.

```text
C:\> manage-bde -status C:
Volume C: [Local Disk]
[OS Volume]

    Size:                 475 GB
    BitLocker Version:    2.0
    Conversion Status:    Used Space Only Encrypted
    Percentage Encrypted: 100.0%
    Encryption Method:    XTS-AES 128
    Protection Status:    Protection On
    Lock Status:          Unlocked
    Identification Field: Unknown
    Key Protectors:
        TPM
        Numerical Password
```

암호화가 끝났고(`100.0%`) 보호도 켜져 있다(`Protection On`). `Used Space Only`는 파일이 든 자리만 암호화했다는 뜻이고, 빈자리는 [새로 쓸 때 암호화된다](https://learn.microsoft.com/en-us/windows/security/operating-system-security/data-protection/bitlocker/planning-guide). `Lock Status`가 풀려 있는 것은 소라가 노트북을 켜서 쓰고 있기 때문이다. `Encryption Method`의 XTS는 [저장 장치를 암호화하려고](https://csrc.nist.gov/pubs/sp/800/38/e/final) 만든 운영 모드다. 맨 아래 `Key Protectors`에는 볼륨을 여는 방법이 둘 있다. 평소에는 `TPM`이 열고, 메인보드를 갈아서 TPM이 키를 내주지 않으면 `Numerical Password`, 곧 48자리 숫자인 복구 키로 연다. 이 숫자를 적은 쪽지를 노트북 가방에 넣어 다니면 잠근 보람이 없다. 도메인이 있는 회사는 액티브 디렉터리에 보관한다.

볼륨을 통째로 잠근다고 해도 잠그지 않는 곳이 하나 있다. 부팅 관리자가 든 작은 시스템 파티션이다. 잠긴 볼륨을 풀어 줄 프로그램이 여기에 있으니, 여기까지 잠그면 아무것도 시작하지 못한다. 이동식 디스크를 잠그는 것은 따로 BitLocker To Go라고 부른다.

### 파일마다 잠그는 EFS

BitLocker는 켜지고 나면 그 컴퓨터를 쓰는 모두에게 풀려 있다. PC 한 대를 두 사람이 번갈아 쓰면서 서로의 파일을 못 보게 하는 데에는 쓸모가 없다. **EFS**(Encrypting File System, 암호화 파일 시스템)는 파일을 사람의 키로 잠근다.

![계약서를 파일 키로 암호화하고 그 키를 소라와 복구 담당의 공개키로 따로 감싸 파일에 붙여 두는 그림](/images/study-infosec-engineer/29-efs-keys-light.png)
![계약서를 파일 키로 암호화하고 그 키를 소라와 복구 담당의 공개키로 따로 감싸 파일에 붙여 두는 그림](/images/study-infosec-engineer/29-efs-keys-dark.png)

파일마다 새로 만든 대칭키로 내용을 암호화하고, 그 파일 키를 주인의 공개키로 감싸 파일에 붙여 둔다. 큰 내용은 대칭키가, 작은 키는 공개키가 맡는 9장의 하이브리드 방식이다. 감싼 것을 풀려면 주인의 개인키가 있어야 하고, 개인키는 [그 사람으로 로그인해야](https://learn.microsoft.com/en-us/previous-versions/tn-archive/cc700811(v=technet.10)) 쓸 수 있다. 그래서 같은 PC에 로그인한 다른 사람에게는 암호문만 보인다.

키가 사람에게 묶인 만큼, 그 사람이 개인키를 잃으면 파일도 함께 잃는다. 그림에서 복구 담당(recovery agent, 복구 에이전트)의 공개키로 감싼 것을 하나 더 붙여 둔 까닭이다. 개인키를 `cipher /x`로 떼어 따로 보관하는 방법도 있다.

잠갔다고 믿었는데 풀려 있는 자리도 알아 두어야 한다. EFS는 NTFS의 기능이라 FAT32로 포맷한 USB에 복사하면 암호가 풀린 채 저장된다. 공유 폴더로 보낼 때도 풀린 채로 네트워크를 지난다. 가는 길을 지키는 것은 SMB 암호화 같은 다른 방법의 몫이다. 시스템 파일과 압축한 파일에는 [쓸 수 없다](https://learn.microsoft.com/en-us/windows/win32/fileio/file-encryption).

둘의 차이는 누구를 막느냐에서 갈린다.

| 견줄 것 | EFS | BitLocker |
|---|---|---|
| 잠그는 단위 | 파일과 폴더 | 볼륨 전체 |
| 키의 주인 | 사용자마다 | 컴퓨터(TPM)와 PIN |
| 막는 사람 | 같은 PC의 다른 사용자 | 디스크를 가져간 사람 |
| 로그인한 뒤 | 다른 사용자는 못 연다 | 모두에게 풀려 있다 |
| 파일 시스템 | NTFS만 | NTFS, USB는 FAT32도 |
| 키를 잃으면 | 복구 담당의 키 | 48자리 복구 키 |

어느 쪽도 1절의 권한을 대신하지는 않는다. 켜져 있는 서버에서 누가 무엇을 여느냐는 여전히 권한이 정하고, 암호화는 권한이 지켜 주지 못하는 때를 맡는다. 2021년판 점검표에 있던 디스크 볼륨 암호화 항목은 2026년판에서 빠졌지만, 들고 다니는 노트북에는 여전히 잠가 두어야 할 까닭이 있다.

::: tip 핵심 정리
- 네트워크로 오면 공유 권한과 NTFS 권한을 모두 지나고 더 좁은 쪽이 결과다. 서버 앞이나 원격 데스크톱에서는 NTFS 권한만 지난다.
- NTFS 권한 안에서 허용은 더해진다. 읽는 차례는 직접 건 거부, 직접 건 허용, 물려받은 거부, 물려받은 허용이다.
- 복사하면 새 폴더의 권한을 받는다. 같은 볼륨 안에서 옮길 때만 원래 권한이 따라간다.
- 137번(UDP)은 이름, 138번(UDP)은 데이터그램, 139번(TCP)은 세션, 445번(TCP)은 NetBIOS 없는 SMB다. NetBIOS는 TCP/IP의 고급 설정, WINS 탭에서 끈다.
- 관리 공유는 `net share 이름 /delete`로 없애고, 되살아나지 않게 `AutoShareServer`(서버)나 `AutoShareWks`(PC)를 0으로 둔다.
- 널 세션은 이름 없이 `IPC$`에 붙어 계정과 공유의 목록을 받아 가는 것이다. `RestrictAnonymous`를 1로 두어 막는다.
- BitLocker는 볼륨을 통째로 잠가 디스크 도난을, EFS는 파일을 사람의 키로 잠가 다른 사용자를 막는다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2019년 1회 필기
어느 호텔의 예약 서버(윈도우 서버 2022)에서 `net share D$ /delete`를 실행했다. 목록에서 사라진 것을 확인했는데, 서버를 다시 켜자 `D$`가 되살아났다. 다시 생기지 않게 하려면 레지스트리에서 무엇을 바꿔야 하는가?

1. `AutoShareServer`를 0으로 둔다
2. `AutoShareWks`를 0으로 둔다
3. `RestrictAnonymous`를 1로 둔다
4. `EveryoneIncludesAnonymous`를 0으로 둔다

답: 1

`D$`는 윈도우가 켜질 때마다 스스로 만드는 관리 공유다. `net share`로 없애는 것은 그때뿐이므로, 만들지 말라는 뜻으로 `AutoShareServer`를 0으로 둔다.

2번의 `AutoShareWks`는 이름의 뒷부분이 워크스테이션을 줄인 말이라 윈도우 11 같은 PC에서 쓴다. 3번과 4번은 이름 없이 들어온 사람에게 무엇을 보여 줄지 정하는 값이라 공유가 생기고 없어지는 것과 상관이 없다(3절).
:::

::: quiz 기출 2022년 2회 필기
어느 여행사의 오래된 파일 서버에서, 이름과 비밀번호를 모두 비운 채 붙은 접속이 직원 계정의 목록을 받아 간 흔적이 나왔다. 이 접속이 붙은 공유는?

1. `ADMIN$`
2. `C$`
3. `IPC$`
4. `SYSVOL`

답: 3

널 세션이다. `IPC$`는 파일을 나누는 공유가 아니라 프로그램끼리 통하는 명명된 파이프로 들어가는 문이라서, 계정과 공유의 목록을 묻고 답하는 일이 여기로 오간다.

`ADMIN$`과 `C$`는 관리자로 로그인해야 열린다. `IPC$`는 지울 수 없으므로 `RestrictAnonymous`를 1로 두어 이름 없는 사람에게 답하지 않게 한다(3절).
:::

::: quiz 기출 2023년 1회 필기
어느 화물 회사의 방화벽 담당자가 윈도우 공유와 관련된 규칙에 설명을 달았다. 설명이 **틀린** 것은?

1. 137번(UDP): 컴퓨터 이름을 주소로 바꾼다
2. 138번(UDP): 랜의 여러 컴퓨터에 한꺼번에 알린다
3. 139번(TCP): NetBIOS를 거쳐 공유 폴더를 연다
4. 445번(TCP): NetBIOS 세션을 먼저 연 다음 공유 폴더를 연다

답: 4

445번은 NetBIOS를 거치지 않고 SMB가 TCP로 바로 다니는 길이다. 그래서 NetBIOS를 꺼도 공유 폴더는 그대로 열린다. NetBIOS 세션을 거치는 것은 3번의 139번이다.

나머지 셋은 이름, 데이터그램, 세션의 차례로 137, 138, 139다. 앞의 둘은 UDP, 세션은 TCP라는 것까지 함께 외운다(2절).
:::

::: quiz 기출 2023년 1회 필기
윈도우의 두 암호화 기능에 대한 설명으로 **틀린** 것은?

1. BitLocker는 볼륨을 통째로 암호화하므로 잠글 파일을 하나씩 고르지 않는다
2. BitLocker를 켜면 부팅 관리자가 든 시스템 파티션까지 암호화된다
3. EFS로 잠근 파일은 같은 PC에 로그인한 다른 사용자가 열지 못한다
4. EFS로 잠근 파일을 FAT32로 포맷한 USB에 복사하면 암호가 풀린 채 저장된다

답: 2

부팅에 필요한 시스템 파티션은 암호화하지 않는다. 잠긴 볼륨을 풀어 줄 프로그램이 여기에 있어서, 여기까지 잠그면 시작할 수가 없다. 이 부분이 바뀌었는지는 TPM이 확인한다.

4번은 맞는 말이다. EFS는 NTFS의 기능이라 다른 파일 시스템에는 암호문인 채로 옮겨 적을 수 없고, 열 수 있는 사람이 복사하면 풀린 내용이 저장된다(4절).
:::

::: quiz 기출 2025년 1회 실기 서술형 12점
어느 인쇄소의 서버에는 랜카드가 둘 있다. 10.20.0.5는 사무실에, 198.51.100.72는 인터넷에 이어져 있고 방화벽은 없다. 서버에서 뽑은 다음 결과를 보고 답하라.

```text
C:\> netstat -an
  Proto  Local Address          Foreign Address        State
  TCP    0.0.0.0:445            0.0.0.0:0              LISTENING
  TCP    10.20.0.5:139          0.0.0.0:0              LISTENING
  TCP    198.51.100.72:139      0.0.0.0:0              LISTENING
  UDP    198.51.100.72:137      *:*
  UDP    198.51.100.72:138      *:*
```

1. 인터넷 쪽 카드에 NetBIOS가 묶여 있다는 것을 어느 줄에서 알 수 있는지, 왜 위험한지 쓰라.
2. 그 카드에서 NetBIOS를 끄는 차례를 쓰라.
3. NetBIOS를 끈 뒤에도 인터넷에서 공유 폴더에 접속해 볼 수 있다. 그 까닭과 더 할 일을 쓰라.

답: 서술

1. 198.51.100.72에서 137번, 138번(UDP)과 139번(TCP)이 기다리고 있는 아래의 세 줄이다. 인터넷의 누구나 이 서버의 이름과 도메인을 물어볼 수 있고, 139번으로 공유 폴더에 접속해 볼 수 있다.
2. 네트워크 연결에서 인터넷 쪽 카드의 속성을 연다. 인터넷 프로토콜 버전 4(TCP/IPv4)의 속성에서 고급을 누르고, WINS 탭에서 "NetBIOS over TCP/IP 사용 안 함"을 고른다.
3. SMB는 NetBIOS 없이 445번(TCP)으로도 통하고, 이 서버의 445번은 모든 주소(0.0.0.0)에서 기다리고 있기 때문이다. 방화벽을 켜서 인터넷에서 들어오는 445번을 막거나, 인터넷 쪽 카드에서 파일 및 프린터 공유를 끈다.

채점 기준(4점씩)

- 1번: 198.51.100.72의 137, 138, 139번 줄을 근거로 들고, 바깥에서 이름을 묻거나 공유에 접속할 수 있다는 위험을 썼다. 하나만 쓰면 2점이다.
- 2번: TCP/IP의 속성, 고급, WINS 탭, 사용 안 함의 차례를 썼다. WINS 탭을 빠뜨리면 2점이다.
- 3번: 445번으로 직접 통한다는 까닭과, 445번을 막거나 공유를 끄는 조치를 썼다. 하나만 쓰면 2점이다.

NetBIOS만 끄고 끝났다고 생각하기 쉽다. 출력의 첫 줄에서 445번의 주소가 0.0.0.0이라는 것을 읽어 내야 3번까지 쓸 수 있다.
:::

::: quiz 기출 2025년 4회 실기 단답형 3점
윈도우 파일 서버에서 공유를 다루는 명령이다. 이 서버의 공유에 어느 컴퓨터의 누가 붙어 있는지 보여 주는 명령은 (ㄱ)이다. (ㄱ) 뒤에 컴퓨터의 이름과 옵션 (ㄴ)을 차례로 붙이면 그 컴퓨터의 연결이 끊긴다. 공유 폴더의 목록을 보고, 새로 만들고, 없애는 명령은 (ㄷ)이다. 빈칸을 채워라.

답: ㄱ = net session | net sessions / ㄴ = /delete | delete / ㄷ = net share

`net session`은 내 공유에 붙어 있는 사람을, `net share`는 내가 내놓은 공유를 보여 준다. 둘 다 `/delete`를 붙이지만 앞의 것은 사람을 끊고 뒤의 것은 공유를 없앤다.

`net session /delete`처럼 컴퓨터의 이름을 빠뜨리면 모든 연결이 끊긴다. 내가 남의 공유에 붙어 있는 것을 보는 명령은 `net use`다(3절).
:::

### 예상 문제

::: quiz 예상 필기
어느 건축 사무소의 서버에 있는 도면 폴더의 권한이다. 이 폴더는 공유 권한을 `Everyone 읽기`로 두고 공유했다. 계정 `trainee2`는 Design 그룹과 Intern 그룹에 모두 들어 있다. 이 계정이 할 수 있는 일로 맞는 것은?

```text
C:\> icacls E:\drawings
E:\drawings BUILTIN\Administrators:(OI)(CI)(F)
            ARCH\Design:(OI)(CI)(M)
            ARCH\Intern:(OI)(CI)(RX)
```

1. 네트워크로 열든 서버 앞에서 열든 수정할 수 있다
2. 네트워크로 열든 서버 앞에서 열든 읽을 수만 있다
3. 네트워크로 열면 수정할 수 있고, 서버 앞에서 열면 읽을 수만 있다
4. 네트워크로 열면 읽을 수만 있고, 서버 앞에서 열면 수정할 수 있다

답: 4

NTFS 권한부터 셈한다. 두 그룹의 허용은 더해지므로 `M`과 `RX`를 합쳐 수정이다. 서버 앞에서 열면 이 결과가 그대로 통한다. 네트워크로 열면 공유 권한인 읽기와 견줘 더 좁은 쪽을 따르므로 읽기만 남는다.

2번은 그룹끼리도 좁은 쪽을 고른다고 본 답이다. 좁은 쪽을 고르는 것은 공유 권한과 NTFS 권한 사이에서만이다(1절).
:::

::: quiz 예상 필기
어느 세무 사무소에서 급여 담당만 읽게 해 둔 `E:\payroll\notice.docx`를, 모든 직원이 읽는 `E:\public` 폴더로 옮겼다. 그런데 다른 직원들은 파일이 보이기만 할 뿐 열리지 않는다고 한다. 까닭과 조치를 바르게 짝지은 것은?

1. 같은 볼륨에서 옮긴 파일은 원래 권한을 지닌다. `icacls`의 `/reset`으로 새 폴더의 권한을 물려받게 한다
2. 옮긴 파일은 언제나 새 폴더의 권한을 받는다. 공유 권한을 모든 권한으로 넓힌다
3. 파일을 옮기면 SID가 새로 붙는다. 직원들의 계정을 다시 만든다
4. 다른 볼륨으로 옮긴 파일은 권한이 모두 지워진다. 파일 시스템을 FAT32로 바꾼다

답: 1

`E:\payroll`과 `E:\public`은 같은 볼륨이다. 같은 볼륨 안에서 옮긴 파일에는 원래 권한이 따라가므로, 급여 담당만 읽는 상태 그대로 남았다. 새 폴더의 권한을 물려받게 하면 모두가 읽는다.

2번은 복사했을 때의 이야기다. 복사했다면 처음부터 새 폴더의 권한을 받았을 것이다. 거꾸로 급여표를 이 폴더로 복사하면 그 순간 모두에게 열린다는 뜻이기도 하다(1절).
:::

::: quiz 예상 필기
어느 보험 대리점의 요구 세 가지다. 알맞은 기능을 차례로 이은 것은?

```text
(가) 노트북을 잃어버려도 디스크에 든 것을 임시 파일까지 모두 읽지 못하게 한다.
(나) PC 한 대를 두 사람이 번갈아 쓰면서, 로그인한 뒤에도 서로의 고객 파일은 열지 못하게 한다.
(다) 고객 자료를 담은 USB를 통째로 잠근다.
```

1. EFS, BitLocker, BitLocker To Go
2. BitLocker, BitLocker To Go, EFS
3. BitLocker, EFS, BitLocker To Go
4. EFS, EFS, BitLocker

답: 3

임시 파일까지 남김없이 잠그려면 볼륨을 통째로 암호화하는 BitLocker여야 한다. 로그인한 뒤에도 사람마다 갈라야 하는 (나)는 파일 키를 그 사람의 공개키로 감싸는 EFS의 일이다. 이동식 디스크는 BitLocker To Go가 맡는다.

(나)에는 BitLocker가 맞지 않는다. 켜지고 나면 그 PC를 쓰는 모두에게 풀려 있어서 두 사람을 서로에게서 지켜 주지 못한다(4절).
:::

::: quiz 예상 실기 단답형 3점
어느 회사의 보안 지침에서 낱말 셋을 가렸다. 들고 다니는 노트북에는 윈도우의 (ㄱ)를 켜서 볼륨을 통째로 암호화한다. 여럿이 함께 쓰는 PC에서는 (ㄴ)로 파일마다 사용자의 키를 써서 암호화한다. (ㄴ)가 파일마다 만든 대칭키를 감쌀 때 쓰는 것은 그 사용자의 (ㄷ)다. 빈칸을 채워라.

답: ㄱ = BitLocker | 비트로커 | BitLocker 드라이브 암호화 / ㄴ = EFS | Encrypting File System | 암호화 파일 시스템 / ㄷ = 공개키 | Public Key

노트북은 통째로 잃어버리는 일을 막아야 하니 볼륨을 잠그는 BitLocker, 함께 쓰는 PC는 로그인한 다른 사람을 막아야 하니 사람마다 키가 다른 EFS다.

ㄷ을 개인키로 적으면 거꾸로다. 감쌀 때 공개키, 풀 때 개인키를 쓴다. 그래야 주인만 풀 수 있다(4절).
:::

::: quiz 예상 실기 실무형 16점
어느 학원의 파일 서버(윈도우 서버 2022)를 점검하면서 뽑은 출력이다. 물음에 답하라.

```text
C:\> net share
Share name   Resource                        Remark
-------------------------------------------------------------------------------
ADMIN$       C:\Windows                      Remote Admin
C$           C:\                             Default share
IPC$                                         Remote IPC
exam_old     E:\exam_old
lessons      E:\lessons

C:\> icacls E:\lessons
E:\lessons Everyone:(OI)(CI)(F)
           BUILTIN\Administrators:(OI)(CI)(F)
           S-1-5-21-1730284615-882093147-2510946638-1042:(OI)(CI)(M)

C:\> net session
Computer               User name            Client Type       Opens Idle time
-------------------------------------------------------------------------------
\\10.30.1.15           teacher02                                 3 00:02:10
\\10.30.1.88           front                                     0 07:45:31
```

1. `E:\lessons`의 권한에서 가장 위험한 줄을 고르고, 까닭과 고치는 방법을 쓰라.
2. 이름 대신 SID가 보이는 줄이 왜 생겼는지와 조치를 쓰라.
3. `exam_old`는 쓰는 사람이 없다. 없애는 명령을 쓰고, 같은 명령으로 `C$`를 없앴을 때와 무엇이 다른지 쓰라.
4. 둘째 세션을 끊는 명령과, 이런 세션이 저절로 끊기게 하는 방법을 쓰라.

답: 서술

1. `Everyone:(OI)(CI)(F)`다. 로그인한 사람이면 누구나 파일을 고치고 지울 뿐 아니라 폴더의 권한까지 바꿀 수 있다. `icacls E:\lessons /remove Everyone`으로 지우고, 일하는 그룹에만 수정(`M`)이나 읽기(`R`)를 준다.
2. 권한을 받았던 계정이 지워진 것이다. ACL에는 이름이 아니라 SID가 적히므로, 계정이 없어지면 이름을 찾지 못하고 번호만 나온다. `icacls E:\lessons /remove *S-1-5-21-1730284615-882093147-2510946638-1042`로 지운다.
3. `net share exam_old /delete`다. 사람이 만든 공유는 이것으로 끝난다. `C$`는 관리 공유라서 서버를 다시 켜면 되살아나므로, 레지스트리의 `AutoShareServer`를 0으로 두어야 한다.
4. `net session \\10.30.1.88 /delete`로 끊는다. `net config server /autodisconnect:15`처럼 놀고 있는 세션을 끊는 시간을 정해 두면 저절로 끊긴다.

채점 기준(4점씩)

- 1번: `Everyone`의 `F`를 고르고 권한까지 바꿀 수 있다는 까닭과, 지우거나 좁히는 조치를 썼다. 까닭이나 조치가 빠지면 2점이다.
- 2번: 지워진 계정의 SID라는 것과 그 줄을 지우는 조치를 썼다. 하나만 쓰면 2점이다.
- 3번: `/delete`를 붙인 명령과, 관리 공유는 다시 생긴다는 차이를 썼다. 하나만 쓰면 2점이다.
- 4번: 컴퓨터를 적은 끊는 명령과 유휴 시간을 정하는 방법을 썼다. 컴퓨터를 빼고 모두 끊는 명령을 쓰면 명령의 점수가 없다.

1번에서 `Administrators`의 `F`를 고르면 안 된다. 관리자에게 모든 권한이 있는 것은 정상이다.
:::

## 다음 챕터

[윈도우 서버 점검](/study/infosec-engineer/30-windows-hardening)에서는 눈을 넓혀 서버 전체를 훑는다. 비밀번호를 몇 번까지 틀리게 둘지, 무엇을 기록으로 남길지, 원격 데스크톱을 누구에게 열지를 정하고, 이 장에서 고친 것들이 점검표의 몇 번 항목인지도 한데 모은다.
