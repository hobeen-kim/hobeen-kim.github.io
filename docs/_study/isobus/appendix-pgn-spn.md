---
title: "PGN과 SPN 목록"
description: "CAN 로그에서 만난 메시지 번호(PGN)와 값 번호(SPN)를 찾아보는 목록이다. 로그의 ID에서 PGN을 읽는 법과, 기능별 PGN의 이름, 전송 주기, 우선순위, 자주 쓰는 SPN의 자리와 분해능을 담았다."
date: 2026-04-13
tags: [ISOBUS, 부록]
prev: /study/isobus/appendix-glossary
next: /study/isobus/appendix-ddi
---

# PGN과 SPN 목록

CAN 로그를 열면 `0CFE48F0` 같은 숫자가 줄줄이 나온다. 이 페이지는 그 숫자가 무슨 메시지인지, 메시지 안의 값을 어떻게 읽는지 찾아보는 목록이다. 메시지의 종류에 붙은 번호가 PGN(Parameter Group Number)이고, 메시지에 담긴 값 하나하나에 붙은 번호가 SPN(Suspect Parameter Number)이다. 두 번호를 처음 배운다면 [9장](/study/isobus/09-j1939-message)을 먼저 읽는다.

ISO 11783이 정한 메시지의 번호, 우선순위, 전송 주기는 표준 문서에서 확인했다. 어느 판을 보았는지는 [Part 1 정리](/study/isobus/appendix-iso-part01)에 있다. 엔진이나 변속기처럼 SAE J1939가 정한 메시지는 ISO 11783에 내용이 없어서, 번호와 이름만 [isobus.net](https://www.isobus.net/isobus/)의 목록과 맞춰 보았다.

::: details 이 페이지의 차례
[[toc]]
:::

## 1. 로그의 ID에서 PGN 찾기

로그에 다음 한 줄이 찍혔다고 하자. 모양을 보여 주려고 만든 예시 값이다.

```text
0CFE48F0#C409FFFFFFFFFFF5
```

`#` 앞의 여덟 자리가 ID이고, 두 자리씩 끊으면 `0C`, `FE`, `48`, `F0`이다. 맨 앞에는 우선순위가, 맨 뒤에는 보낸 주소가 들어 있다. 메시지의 종류는 가운데 두 덩이가 정한다. 앞의 것을 PF, 뒤의 것을 PS라고 한다.

PF가 `F0` 이상이면 PF와 PS를 이어 붙인 것이 그대로 PGN이다. 여기서는 `FE48`, 10진수로 65096이다. 이 번호를 6절에서 찾으면 트랙터가 바퀴로 잰 속도와 거리를 알리는 메시지라고 나온다. 그 안에서 속도는 SPN 1862이고, 9절을 보면 데이터의 첫 두 바이트를 0.001 m/s 단위로 읽으면 된다. `C4 09`를 낮은 자리부터 읽으면 2,500이므로 이 트랙터는 2.5 m/s, 시속 9 km로 달리고 있다.

PF가 `F0`보다 작으면 읽는 법이 달라진다. 이때 PS는 PGN의 일부가 아니라 받는 주소다. ID가 `14E72680`이라면 PF는 `E7`이고, `26`은 이 메시지를 받을 VT의 주소다. PGN은 PS 자리를 `00`으로 바꾼 `E700`이 된다. 받는 주소 자리에 `FF`가 있으면 모두에게 보낸 것이다.

![두 CAN ID에서 PGN을 꺼내는 예로, PDU2는 PS를 그대로 쓰고 PDU1은 PS 자리에 00을 넣음](/images/study-isobus/09-pgn-from-id-light.png)
![두 CAN ID에서 PGN을 꺼내는 예로, PDU2는 PS를 그대로 쓰고 PDU1은 PS 자리에 00을 넣음](/images/study-isobus/09-pgn-from-id-dark.png)

두 방법을 다른 ID로 나란히 놓은 그림이다. 위의 `18FEEE00`은 PS까지 번호에 들어가고, 아래의 `18EAFF26`은 PS가 받는 주소라서 `00`으로 바뀐다.

맨 앞 두 자리로는 메시지가 얼마나 급한지 알 수 있다. `0C`는 우선순위 3, `10`은 4, `14`는 5, `18`은 6, `1C`는 7이고 숫자가 작을수록 급하다. 여기에 1을 더한 `0D`나 `19`로 시작하면 데이터 페이지(DP)가 1이라는 뜻이며, PGN 앞에도 1이 붙는다. 그래서 ID가 `19F80500`인 메시지의 PGN은 `0x1F805`다.

ID의 29비트를 자리별로 나누면 다음과 같다. 대괄호 안은 가장 낮은 자리를 0으로 센 자리 번호다.

```text
[28:26] 우선순위(3비트)   0이 가장 급하고 7이 가장 느긋하다
[25]    EDP(1비트)       확장 데이터 페이지
[24]    DP(1비트)        데이터 페이지. 1이면 PGN 앞에 1이 붙는다
[23:16] PF(8비트)        240(0xF0)보다 작으면 PDU1, 240 이상이면 PDU2
[15:8]  PS(8비트)        PDU1이면 받는 주소, PDU2이면 PGN의 일부(그룹 확장, GE)
[7:0]   SA(8비트)        보낸 주소
```

<small>근거: ISO 11783-3 5.2.2~5.2.7, 5.3.2, 5.3.3</small>

## 2. PF로 찾기

PF가 `F0` 이상이면 가운데 네 자리를 이 페이지에서 그대로 검색하면 된다. `FE48`을 검색하면 65096의 줄이 나온다. 하지만 PF가 `F0`보다 작은 메시지는 뒤의 두 자리가 받는 주소라서 네 자리로는 찾아지지 않는다. 이런 메시지는 앞의 두 자리만 보고 아래 표에서 찾는다.

| PF | 메시지 | 절 |
|---|---|---|
| `07`, `C4`~`C6` | 범용 밸브 | 6절 |
| `8D`, `8E` | Sequence Control | 5절 |
| `93` | NAME 관리 | 3절 |
| `AA`, `AB` | File Server | 5절 |
| `AC`, `AD` | 가이던스(자동 조향) | 6절 |
| `C7`, `C8` | ETP(아주 긴 데이터) | 4절 |
| `C9`, `CA` | Request2, Transfer | 4절 |
| `CB` | Process Data(TC와 작업기) | 5절 |
| `CC` | 전송 주기 변경 요청 | 6절 |
| `D0` | 배경 조명 | 6절 |
| `E6`, `E7` | VT와 작업기 | 5절 |
| `E8`, `EA` | Acknowledgement, Request | 4절 |
| `EB`, `EC` | TP(긴 데이터) | 4절 |
| `ED`, `EE` | NIU 관리, 주소 클레임 | 3절 |
| `EF` | 제조사 독점 | 4절 |

작업기를 다루면서 가장 자주 들여다보게 되는 것은 `E6`, `E7`, `CB`다. 화면과 작업 데이터가 모두 이 세 통로로 오간다.

## 3. 네트워크를 관리하는 메시지

누가 어떤 주소를 쓰는지 정하고, 버스와 버스를 잇는 장치를 다루는 메시지다. 우선순위는 모두 6이다.

| PGN | 이름 | 보내는 때 |
|---|---|---|
| 60928(`0xEE00`) | Address claimed, Cannot claim | 주소를 정할 때, 요청 시 |
| 65240(`0xFED8`) | Commanded address | 필요할 때 |
| 37632(`0x9300`) | NAME management | 필요할 때 |
| 60672(`0xED00`) | Network message | 필요할 때, 1초에 5번까지 |

60928은 받는 주소가 언제나 전역(255)이다. 보낸 주소가 254(`0xFE`)이면 주소를 얻지 못했다는 알림(Cannot Claim)이고, 이 알림은 다른 메시지에 대한 응답으로만 나온다. 65240은 특정 NAME의 CF에게 새 주소를 정해 주는 메시지로, 9바이트라서 한 프레임에 들어가지 않아 BAM으로 모두에게 보낸다. 주소를 다루는 두 메시지는 [13장](/study/isobus/13-j1939-address-claim)과 [26장](/study/isobus/26-isobus-network-mgmt)에서 다룬다.

37632는 동작 중에 NAME을 바꾸는 데 쓰며, 받는 주소는 하려는 일에 따라 대상 CF, 명령하는 CF, 전역 가운데 하나가 된다([14장](/study/isobus/14-name-management-init)). 60672는 버스를 잇는 장치인 NIU를 설정하고 상태를 묻는 메시지이고, Byte 1의 코드로 기능을 가른다([21장](/study/isobus/21-niu-network-layer)).

<small>근거: ISO 11783-5 4.4.2.3, 4.4.2.4, 4.4.2.5, 4.4.3.2, ISO 11783-4 6.5.1</small>

## 4. 요청하고 응답하고 나눠 보내는 메시지

데이터를 달라고 하고, 받았다고 알리고, 긴 데이터를 여러 프레임으로 나르는 메시지다. 주기적으로 나오지 않고 필요할 때 나오므로, 전송 주기 대신 길이를 적었다.

| PGN | 이름 | 길이(바이트) |
|---|---|---:|
| 59904(`0xEA00`) | Request | 3 |
| 51456(`0xC900`) | Request2 | 8 |
| 51712(`0xCA00`) | Transfer | 9~1,785 |
| 59392(`0xE800`) | Acknowledgement | 8 |
| 60416(`0xEC00`) | TP.CM | 8 |
| 60160(`0xEB00`) | TP.DT | 8 |
| 51200(`0xC800`) | ETP.CM | 8 |
| 50944(`0xC700`) | ETP.DT | 8 |
| 61184(`0xEF00`) | Proprietary A | 0~1,785 |
| 126720(`0x1EF00`) | Proprietary A2 | 0~1,785 |
| 65280~65535(`0xFF00`~`0xFFFF`) | Proprietary B | 0~1,785 |

TP와 ETP의 네 메시지는 우선순위가 7로 가장 낮고, 나머지는 6이다. 나르는 내용이 급한 것이어도 TP와 ETP는 언제나 7을 쓴다.

Request와 Request2는 다른 메시지를 보내 달라는 요청이고, 1초에 두세 번을 넘기지 않는 것이 권장된다. Transfer는 Request2로 요청하면서 이 형식으로 응답해 달라고 했을 때 나온다. 데이터마다 누구의 것인지 붙어 있어 여러 장치의 몫을 한 메시지에 담을 수 있다. Acknowledgement는 요청이나 명령을 받아들였는지, 거부하는지, 지금은 권한이 없거나 바쁜지를 알린다. 이 네 가지는 [10장](/study/isobus/10-j1939-request-ack)과 [11장](/study/isobus/11-j1939-request2-timing)에서 다룬다.

8바이트가 넘는 데이터는 1,785바이트까지 TP로, 그보다 크면 117,440,505바이트까지 ETP로 나른다. CM이 붙은 것은 연결을 관리하는 메시지이고 DT가 붙은 것은 데이터 조각이다. TP.CM에는 RTS, CTS, EndOfMsgACK, BAM, Abort가, ETP.CM에는 RTS, CTS, DPO, EOMA, Abort가 실리며 첫 바이트로 구별한다. VT의 화면과 TC의 장치 설명이 모두 이 통로로 올라간다. 자세한 것은 [15장](/study/isobus/15-tp-bam-cmdt), [16장](/study/isobus/16-tp-connection-rules), [17장](/study/isobus/17-etp)에 있다.

이름에 Proprietary가 붙은 번호는 제조사가 내용을 정한다. A와 A2는 받는 주소를 적어 한 장치에게 보낼 수 있고, B는 모두에게 보내는 대신 번호가 256개다. 뜻을 아는 장치끼리만 쓰는 메시지이므로 로그에 보여도 표준만으로는 풀 수 없다([8장](/study/isobus/08-j1939-intro)).

<small>근거: ISO 11783-3 5.4.3, 5.4.5, 5.4.6, 5.4.7, 5.4.8, 5.10.4, 5.10.5, 5.11.5, 5.11.6</small>

## 5. VT, TC, File Server, Sequence Control

운전석 화면과 작업 기록, 파일 저장소, 조작 순서의 재생은 저마다 전용 PGN을 쓴다. 메시지의 종류가 많아도 PGN은 방향마다 하나뿐이고, 데이터의 첫 바이트가 실제 내용을 가른다.

| PGN | 이름 | 보내는 쪽 |
|---|---|---|
| 58880(`0xE600`) | VT to ECU | VT |
| 59136(`0xE700`) | ECU to VT | 작업기 |
| 51968(`0xCB00`) | Process Data | TC, Data Logger, 작업기 |
| 43776(`0xAB00`) | File Server to Client | File Server |
| 43520(`0xAA00`) | Client to File Server | 파일을 쓰는 CF |
| 36352(`0x8E00`) | SCM to SCC | Sequence Control 마스터 |
| 36096(`0x8D00`) | SCC to SCM | Sequence Control 클라이언트 |

길이는 모두 정해져 있지 않고, 8바이트를 넘으면 TP나 ETP로 나른다. 대부분은 필요할 때 나오지만 살아 있음을 알리는 메시지는 일정한 간격으로 나온다. 로그에서 이 PGN들이 규칙적으로 되풀이된다면 거의 다음 메시지다.

| 메시지 | PGN과 첫 바이트 | 전송 주기 |
|---|---|---:|
| VT Status | `0xE600`, `FE` | 1 s |
| Working Set Maintenance | `0xE700`, `FF` | 1 s |
| TC Status | `0xCB00`, `FE` | 2 s |
| Client Task | `0xCB00`, `FF` | 2 s |
| File Server Status | `0xAB00`, `00` | 2 s |
| Client Connection Maintenance | `0xAA00`, `00` | 2 s |
| SCMasterStatus | `0x8E00`, `95` | 1 s |
| SCClientStatus | `0x8D00`, `96` | 1 s |

이름에 Maintenance가 붙은 둘은 언제나 이 간격으로 나오고, 나머지는 알리는 상태가 바뀌면 더 일찍 나온다. File Server는 읽고 쓰느라 바쁜 동안 200 ms마다 알린다. 마지막 두 줄은 Sequence Control의 마스터와 클라이언트가 보내는 것으로, 조작을 기록하거나 재생하는 동안에는 1초에 다섯 번 나온다.

우선순위는 기능마다 다르다. VT의 두 메시지는 5이고, 버전 5까지의 문서로 만든 장치는 7을 쓴다. File Server는 7, Sequence Control은 4다. Process Data만은 명령에 따라 갈려서, 값을 정하는 명령(`3`, `A`)과 상태 메시지(`E`, `F`)가 3, 확인 응답(`D`)이 4, 나머지가 5다. TC 버전 4부터 이렇게 나뉘었고 그 전에는 모두 3이었다.

VT는 [29장](/study/isobus/29-vt-basics)과 [36장](/study/isobus/36-vt-commands-basics)에서, Process Data는 [43장](/study/isobus/43-tc-connection), [45장](/study/isobus/45-tc-process-data-basics), [46장](/study/isobus/46-tc-commands-pdack), [48장](/study/isobus/48-ddop-basics)에서 다룬다. File Server는 [51장](/study/isobus/51-file-server-basics), Sequence Control은 [53장](/study/isobus/53-sequence-control-basics)과 [54장](/study/isobus/54-sequence-control-details)에 있다.

<small>근거: ISO 11783-6 C.1, G.2, G.3, ISO 11783-10 B.2, B.8, ISO 11783-13 C.1.1, C.1.2, C.1.3, ISO 11783-14 B.1, B.2, B.3, F.2, F.3</small>

## 6. 트랙터와 작업기가 주고받는 메시지

ISO 11783-7이 정한 메시지다. 여기에는 번호와 주기만 있고, 바이트마다 무엇이 들어 있는지는 [Part 7 메시지 정리](/study/isobus/appendix-iso-part07-messages)에 있다.

### 시간, 속도, 전원, 조명

트랙터가 지금 상태를 알리는 가장 기본적인 메시지다. 속도 네 가지와 조명 두 가지는 우선순위가 3이고, 65254, 65095, 65088은 6이다.

| PGN | 이름 | 전송 주기 |
|---|---|---|
| 65254(`0xFEE6`) | Time/Date | 요청 시 |
| 65097(`0xFE49`) | Ground-based speed and distance | 100 ms |
| 65096(`0xFE48`) | Wheel-based speed and distance | 100 ms |
| 61474(`0xF022`) | Machine selected speed | 100 ms |
| 64835(`0xFD43`) | Machine selected speed command | 100 ms |
| 65095(`0xFE47`) | Maintain power | 키를 끈 뒤 필요할 때 |
| 65089(`0xFE41`) | Lighting command | 바뀔 때, 최대 1 s 간격 |
| 65088(`0xFE40`) | Lighting data | 요청 시 |
| 53248(`0xD000`) | Background lighting level command | 바뀔 때, 최대 5 s 간격 |

트랙터 ECU가 작업기 버스에 알리는 속도는 재는 방법에 따라 세 가지다. 바퀴의 회전으로 잰 것, 레이더 같은 센서로 지면에서 잰 것, 그 가운데 트랙터가 골라 준 것이다([23장](/study/isobus/23-implement-messages-basics)). 작업기는 이 속도에 맞춰 살포량을 조절하고([18장](/study/isobus/18-isobus-overview)), TC도 이 속도를 쓴다([41장](/study/isobus/41-tc-basics)). 바퀴 속도 메시지에는 키 스위치의 상태도 들어 있어서, 키를 끈 것을 본 작업기는 65095로 전원을 2초 더 유지해 달라고 부탁한다([22장](/study/isobus/22-tractor-ecu)). 이 부탁을 VT와 TC의 종료 절차에서 어떻게 쓰는지는 [31장](/study/isobus/31-vt-connection)과 [43장](/study/isobus/43-tc-connection)에 있다.

65089는 트랙터가 모든 조명 컨트롤러에게 보내는데, 램프를 여러 개 바꾸더라도 1초에 10번을 넘기지 않는다. 65088은 조명 컨트롤러가 실제로 켜진 상태를 트랙터 ECU에 알리는 응답이다.

### 히치와 PTO

작업기를 들어 올리는 히치와 회전력을 전하는 PTO의 상태, 그리고 이것을 움직여 달라는 명령이다. 우선순위는 모두 3이다.

| PGN | 이름 | 전송 주기 |
|---|---|---|
| 65094(`0xFE46`) | Secondary or front hitch status | 100 ms |
| 65093(`0xFE45`) | Primary or rear hitch status | 100 ms |
| 65092(`0xFE44`) | Secondary or front PTO output shaft | 체결 중 100 ms, 그 외 요청 시 |
| 65091(`0xFE43`) | Primary or rear PTO output shaft | 체결 중 100 ms, 그 외 요청 시 |
| 65090(`0xFE42`) | Hitch and PTO commands | 명령하는 동안 100 ms |

2018년 개정에서는 히치를 기울이고 돌리는 메시지가 더해졌다. 앞 히치의 이름은 Secondary or front hitch, 뒤 히치의 이름은 Primary or rear hitch로 시작한다. 감도만 우선순위가 6이고 나머지는 3이다.

| 내용 | 앞 히치 | 뒤 히치 | 전송 주기 |
|---|---|---|---|
| roll and pitch | 61695(`0xF0FF`) | 61697(`0xF101`) | 100 ms |
| roll and pitch sensitivity | 64527(`0xFC0F`) | 64526(`0xFC0E`) | 바뀌면 100 ms, 아니면 1 s |
| roll and pitch command | 61696(`0xF100`) | 61698(`0xF102`) | 100 ms |
| yaw | 64387(`0xFB83`) | 64386(`0xFB82`) | 100 ms |
| yaw command | 61758(`0xF13E`) | 61759(`0xF13F`) | 100 ms |

히치와 PTO, 뒤에 나오는 유압 밸브와 트랙터 제어는 모두 [24장](/study/isobus/24-hitch-pto-valve-control)에서 다룬다.

### 유압 밸브

보조 밸브는 밸브마다 PGN이 하나씩 있다. 16진수의 마지막 자리가 밸브 번호라서, `0xFE3C`는 12번 밸브에 보내는 명령이다. 범용 밸브는 PGN 하나를 함께 쓰고 받는 주소로 상대를 정한다.

| PGN | 이름 | 전송 주기 |
|---|---|---|
| 65040~65055(`0xFE10`~`0xFE1F`) | Auxiliary valve 0~15 estimated flow | 100 ms |
| 65056~65071(`0xFE20`~`0xFE2F`) | Auxiliary valve 0~15 measured flow | 100 ms |
| 65072~65087(`0xFE30`~`0xFE3F`) | Auxiliary valve 0~15 command | 명령하는 동안 100 ms |
| 50688(`0xC600`) | General-purpose valve estimated flow | 100 ms |
| 50432(`0xC500`) | General-purpose valve measured flow | 100 ms |
| 50176(`0xC400`) | General-purpose valve command | 명령하는 동안 100 ms |
| 1792(`0x0700`) | General-purpose valve load sense pressure | 동작하는 동안 100 ms |

추정 유량(estimated)은 밸브를 연 정도로 계산한 값이고 측정 유량(measured)은 센서로 잰 값이다. 1792만 우선순위가 6이고 나머지는 3이다.

### 작업기의 트랙터 제어와 자동 조향

트랙터에 어떤 기능이 있는지 확인하고, 구동 방식이나 조향을 바꿔 달라고 하는 메시지다. 64717만 우선순위가 6이고 나머지는 3이다.

| PGN | 이름 | 전송 주기 |
|---|---|---|
| 65033(`0xFE09`) | Tractor facility response | 전원을 켤 때, 요청 시 |
| 65032(`0xFE08`) | Required tractor facilities | 요청 시 |
| 64717(`0xFCCD`) | Drive strategy status | 500 ms |
| 64718(`0xFCCE`) | Drive strategy command | 500 ms, 바뀔 때 |
| 44288(`0xAD00`) | Guidance system command | 100 ms |
| 44032(`0xAC00`) | Guidance machine status | 100 ms |
| 65035(`0xFE0B`) | Tractor control mode command | 기본 100 ms |
| 65034(`0xFE0A`) | Tractor control command tractor response | 명령마다 |

어떤 기능이 있는지는 트랙터가 65033으로 알리고, 작업기나 TC는 자기에게 필요한 기능을 65032로 알린다. 구동 전략도 트랙터가 지금 상태를 64717로 알리면 작업기가 64718로 바꿔 달라고 하는 식으로 짝을 이룬다. 64718은 바뀔 때마다 보내더라도 100 ms보다 자주 보내면 안 된다. 자동 조향에서는 가이던스 시스템이 44288로 얼마나 꺾을지 지시하고, 조향 장치가 44032로 자기 상태를 알린다.

65035와 65034는 폐기되었다. 옛 장치의 로그에서나 볼 수 있으니 새로 만드는 장치에는 쓰지 않는다.

### 언어, 전송 주기, Working Set

작업기가 연결될 때 자주 보이는 메시지다. 앞의 셋은 우선순위가 6이고 Working Set의 두 메시지는 7이다.

| PGN | 이름 | 보내는 때 |
|---|---|---|
| 65039(`0xFE0F`) | Language command | 초기화 뒤, 요청 시 |
| 52224(`0xCC00`) | Request for repetition rate | 주기를 바꾸고 싶을 때 |
| 65038(`0xFE0E`) | Response for repetition rate | 요청 시 |
| 65037(`0xFE0D`) | Working Set Master | 필요할 때 |
| 65036(`0xFE0C`) | Working Set Member | 필요할 때 |

65039에는 언어와 날짜, 시간, 단위의 표기 방식이 들어 있다. 보통 VT가 모두에게 보내고, TC에 붙는 작업기는 TC에게 물어 맞춘다. 이 값이 쓰이는 자리는 [25장](/study/isobus/25-settings-safety-messages), [30장](/study/isobus/30-vt-display-technical-data), [42장](/study/isobus/42-tc-task), [49장](/study/isobus/49-ddop-bytes)에 나온다. 52224는 메시지를 받는 쪽이 전송 주기를 바꿔 달라고 하는 요청이고, 보내는 쪽은 65038로 모두에게 응답한다.

65037과 65036은 묶음을 대표하는 마스터가 모두에게 보낸다. 65037은 자기를 포함해 몇 개의 CF가 한 묶음인지 알리고, 65036은 나머지 멤버의 NAME을 하나씩 알린다. 그래서 모두 셋이면 65036은 두 번 나온다. 간격은 100 ms이고, 350 ms가 지나도록 다음 것이 오지 않으면 끝난 것으로 본다. 묶음의 개념은 [26장](/study/isobus/26-isobus-network-mgmt)과 [20장](/study/isobus/20-isobus-network-topology)에 있다.

### 안전과 운전자 상태

멈춰야 할 때 빠짐없이 멈추고, 보내는 쪽이 살아 있는지 확인하는 메시지다. 우선순위는 모두 3이고 [25장](/study/isobus/25-settings-safety-messages)에서 다룬다.

| PGN | 이름 | 전송 주기 |
|---|---|---|
| 64771(`0xFD03`) | Implement operating state command | 1 s, 바뀔 때 |
| 64770(`0xFD02`) | All implements stop operations switch state | 1 s, 바뀔 때 |
| 61668(`0xF0E4`) | Heartbeat | 요청받으면 100 ms |
| 64388(`0xFB84`) | Operator status | 1 s, 바뀔 때 |

64771은 작업기를 작업, 이동, 주차 가운데 어느 상태로 둘지 트랙터 ECU가 작업기 버스에 알리는 명령이다. 64770은 모든 작업기를 한꺼번에 멈추는 버튼(ISB)의 상태이고, 작업기 버스의 어느 CF든 보낼 수 있다. 61668은 평소에는 나오지 않다가, 확인이 필요한 CF가 요청하면 그때부터 100 ms마다 나온다. 64388은 바뀔 때 보내더라도 200 ms보다 자주 보내면 안 된다.

<small>근거: ISO 11783-7 B.1~B.33, ISO 11783-7 Amd1 B.6.2~B.6.6, B.7.2~B.7.6, B.33.3.6</small>

## 7. 진단 메시지

어디가 고장 났는지, 이 장치가 어느 회사의 무엇인지 알리는 메시지다. 대부분 진단 도구가 물었을 때만 나오며, 스스로 나오는 것은 DM1뿐이다. 우선순위는 모두 6이다.

| PGN | 이름 | 보내는 때 |
|---|---|---|
| 65226(`0xFECA`) | DM1, 지금 활성인 고장 | 고장이 있는 동안 1 s마다 |
| 65227(`0xFECB`) | DM2, 전에 활성이던 고장 | 요청 시 |
| 65228(`0xFECC`) | DM3, 지난 고장 지우기 | 데이터 없음 |
| 64965(`0xFDC5`) | ECU identification information | 요청 시 |
| 65242(`0xFEDA`) | Software identification | 요청 시 |
| 64818(`0xFD32`) | Diagnostic protocol | 요청 시 |
| 64654(`0xFC8E`) | Control function functionalities | 요청 시 |
| 64653(`0xFC8D`) | Product identification | 요청 시 |
| 64834(`0xFD42`) | ISOBUS compliance certification | 요청 시 |

DM1은 고장이 새로 생기거나 사라져 상태가 바뀔 때와 요청을 받았을 때도 나온다. DM3은 조금 독특하다. 이 PGN에는 데이터가 없고, 누군가 Request로 65228을 요청하면 받은 장치가 DM2에 쌓아 둔 기록을 지운다. 이름과 제품 정보는 [27장](/study/isobus/27-diagnostics-identification), 고장 코드와 기능 보고는 [28장](/study/isobus/28-diagnostics-dm-fmi)에서 다룬다. 65242를 요청하고 받는 과정은 [11장](/study/isobus/11-j1939-request2-timing)의 예제에도 나온다.

<small>근거: ISO 11783-12 B.1~B.10, ISO 11783-7 B.27</small>

## 8. J1939와 NMEA 2000에서 빌려 온 메시지

ISOBUS는 엔진과 차량의 메시지를 새로 만들지 않고 SAE J1939의 것을 그대로 쓴다. 다음은 이 스터디의 예제와 실습에 나오거나 트랙터 버스에서 흔히 보이는 것이다.

| PGN | 이름 | 전송 주기 |
|---|---|---:|
| 61444(`0xF004`) | EEC1, 엔진 회전수와 토크 | 10 ms |
| 61443(`0xF003`) | EEC2, 가속 페달과 엔진 부하 | 50 ms |
| 61442(`0xF002`) | ETC1, 변속기 축 회전수 | 10 ms |
| 61445(`0xF005`) | ETC2, 기어 단수와 기어비 | 100 ms |
| 65262(`0xFEEE`) | ET1, 냉각수와 연료 온도 | 1,000 ms |
| 65263(`0xFEEF`) | EFL/P1, 오일 압력과 수위 | 500 ms |
| 65256(`0xFEE8`) | VDS, 방위와 항법 속도, 고도 | 100 ms |
| 65267(`0xFEF3`) | VP, 위도와 경도 | 5,000 ms |
| 65265(`0xFEF1`) | CCVS, 정속 주행과 차속 | - |
| 65251(`0xFEE3`) | EC1, 엔진 구성 | - |
| 65259(`0xFEEB`) | CI, 부품 식별 정보 | - |
| 65260(`0xFEEC`) | VI, 차량 식별 정보 | - |

약어를 풀면 이렇다. EEC는 Electronic engine controller, ETC는 Electronic transmission controller, ET는 Engine temperature, EFL/P는 Engine fluid level/pressure다. VDS는 Vehicle direction/speed, VP는 Vehicle position, CCVS는 Cruise control/vehicle speed이고, EC는 Engine configuration, CI는 Component identification, VI는 Vehicle identification이다.

이 주기는 ISO 11783에 없는 값이라 원문으로 확인하지 못했다. 제품에 쓰려면 SAE J1939-71에서 확인한다. 주기를 알 수 없는 것은 `-`로 두었다.

EEC1은 [4장](/study/isobus/04-can-data-frame), [5장](/study/isobus/05-can-arbitration), [9장](/study/isobus/09-j1939-message)의 예제와 [55장](/study/isobus/55-practice-log-vt-tc)의 실습에 나온다. 냉각수 온도를 담은 ET1은 [8장](/study/isobus/08-j1939-intro)과 9장에서 한 줄씩 풀어 읽는다. 65259와 65260은 8바이트를 넘어서 [10장](/study/isobus/10-j1939-request-ack), [15장](/study/isobus/15-tp-bam-cmdt), [16장](/study/isobus/16-tp-connection-rules)에서 긴 데이터를 나르는 예로 쓴다. 65251은 [21장](/study/isobus/21-niu-network-layer)에서 트랙터 ECU가 작업기 쪽으로 넘기지 않는 메시지의 예로 나온다.

위치는 J1939의 65267이 아니라 NMEA 2000의 메시지로 받는다. ISO 11783-7이 항법 위치에는 NMEA 2000(IEC 61162-3)을 쓰라고 정했기 때문이다. 위치를 알리는 장치는 적어도 다음 네 가지를 보내는 것이 권장된다.

| PGN | 이름 |
|---|---|
| 129029(`0x1F805`) | GNSS position data |
| 129027(`0x1F803`) | Position delta, high precision rapid update |
| 129026(`0x1F802`) | COG and SOG, rapid update |
| 129542(`0x1FA06`) | GNSS pseudorange noise statistics |

모두 데이터 페이지가 1이라, 우선순위가 2, 3, 6이면 ID가 차례로 `09`, `0D`, `19`로 시작한다. 8바이트를 넘는 것은 TP가 아니라 NMEA의 fast packet으로 나르므로, TP만 아는 프로그램은 이 메시지를 이어 붙이지 못한다. TC가 이 위치를 어떻게 쓰는지는 [41장](/study/isobus/41-tc-basics)과 [45장](/study/isobus/45-tc-process-data-basics)에 있다.

<small>근거: ISO 11783-7 B.5, ISO 11783-4 6.6.2.3, ISO 11783-3 Annex B, Annex C</small>

## 9. SPN 목록

SPN은 메시지 안의 값마다 붙은 번호다. 고장 코드에도 이 번호가 적히므로, 고장이 어느 값에서 났는지 찾을 때도 쓴다. 아래 표의 바이트와 비트는 모두 1부터 세고, 바이트에서 가장 낮은 비트가 Bit 1이다. 트랙터와 작업기 메시지의 값이 정확히 무엇을 뜻하고 어떤 코드를 쓰는지는 [Part 7 파라미터 정리](/study/isobus/appendix-iso-part07)에서 더 찾아볼 수 있다.

### 속도와 거리

속도 메시지 세 개는 값의 자리가 같아서 번호만 다르다.

| 값과 자리 | 바퀴(65096) | 지면(65097) | 선택(61474) |
|---|---:|---:|---:|
| 속도, Byte 1~2 | 1862 | 1859 | 4305 |
| 거리, Byte 3~6 | 1863 | 1860 | 4306 |
| 방향, Byte 8 Bit 2~1 | 1864 | 1861 | 4309 |

속도의 분해능은 0.001 m/s이고 64.255 m/s까지 적을 수 있다. 거리의 분해능은 0.001 m이며 4,211,081.215 m를 넘으면 0부터 다시 센다. 방향은 `00`이 후진, `01`이 전진, `10`이 오류, `11`이 값 없음이다. 서 있을 때는 마지막으로 움직인 방향을 그대로 알린다.

나머지 자리에는 메시지마다 다른 값이 들어 있다. 바퀴 속도 메시지의 Byte 7은 트랙터가 전원을 얼마나 더 줄 수 있는지(1866, 1분 단위)이고, Byte 8에는 키 스위치 상태(1865, Bit 4~3), 작업 시작과 정지(5203, Bit 6~5), 운전석을 뒤로 돌렸는지(5244, Bit 8~7)가 있다. 선택 속도 메시지의 Byte 8에는 어느 속도를 골랐는지(4308, Bit 5~3)와 제한에 걸렸는지(4307, Bit 8~6)가 있다.

### 히치와 PTO

앞과 뒤의 메시지가 짝을 이루고, 짝끼리는 자리가 같다. 히치는 65094(앞)와 65093(뒤), PTO는 65092(앞)와 65091(뒤)에 있다.

| 값 | 앞 | 뒤 | 자리 |
|---|---:|---:|---|
| 히치 위치 | 1872 | 1873 | Byte 1 |
| 히치 작업 중 표시 | 1876 | 1877 | Byte 2 Bit 8~7 |
| 하부 링크에 걸린 힘 | 1880 | 1881 | Byte 3 |
| 견인력 | 1878 | 1879 | Byte 4~5 |
| PTO 회전수 | 1882 | 1883 | Byte 1~2 |
| PTO 목표 회전수 | 1884 | 1885 | Byte 3~4 |
| PTO 체결 | 1888 | 2408 | Byte 5 Bit 8~7 |
| PTO 모드 | 1889 | 1890 | Byte 5 Bit 6~5 |
| PTO 경제 모드 | 1891 | 1892 | Byte 5 Bit 4~3 |

히치 위치는 0.4 % 단위이고 0 %가 끝까지 내린 자리, 100 %가 끝까지 올린 자리다. 하부 링크의 힘은 0.8 % 단위로 −100 %부터 100 %까지, 견인력은 10 N 단위로 −320,000 N부터 322,550 N까지 적는다. PTO의 회전수는 0.125 rpm 단위이고 8,031.875 rpm까지 적을 수 있다.

### 전원, 연결, 안전

값이 한두 개뿐인 메시지들이다. 로그에 자주 보이는 것만 모았다.

| PGN | SPN | 담긴 값과 자리 |
|---:|---:|---|
| 65095 | 1867 | ECU 전원 유지 요청, Byte 1 Bit 8~7 |
| 65095 | 1868 | 구동 전원 유지 요청, Byte 1 Bit 6~5 |
| 65039 | 2410 | 언어 코드, Byte 1~2 |
| 65039 | 9731 | 국가 코드, Byte 7~8 |
| 65037 | 2409 | 묶음에 든 CF의 수, Byte 1 |
| 64771 | 5139 | 작업기를 둘 상태, Byte 8 Bit 2~1 |
| 64770 | 5140 | 전체 정지, Byte 8 Bit 2~1 |
| 64770 | 7443 | 허용에서 정지로 바뀐 횟수, Byte 7 |
| 61668 | 7345 | 차례 번호, Byte 1 |

언어 코드는 `ko`나 `en`처럼 소문자 두 글자이고 국가 코드는 대문자 두 글자라서, 로그의 바이트를 ASCII로 읽으면 그대로 보인다. `6B 6F`가 `ko`다. 국가 코드는 2018년에 더해진 값이라 옛 장치는 `FF FF`를 보낸다.

### 엔진, 변속기, 위치

J1939가 정한 값이다. 자리와 분해능은 ISO 11783에 없어서 원문으로 확인하지 못했다.

| SPN | 이름 | 자리 | 분해능과 범위 |
|---:|---|---|---|
| 190 | Engine speed | EEC1 Byte 4~5 | 0.125 rpm, 0~8,031.875 |
| 91 | Accelerator pedal position 1 | EEC2 Byte 2 | 0.4 %, 0~100 |
| 92 | Percent load at current speed | EEC2 Byte 3 | 1 %, 0~250 |
| 94 | Fuel delivery pressure | EFL/P1 Byte 1 | 4 kPa, 0~1,000 |
| 100 | Engine oil pressure | EFL/P1 Byte 4 | 4 kPa, 0~1,000 |
| 110 | Engine coolant temperature | ET1 Byte 1 | 1 °C, −40~210 |
| 174 | Engine fuel temperature 1 | ET1 Byte 2 | 1 °C, −40~210 |
| 191 | Output shaft speed | ETC1 Byte 2~3 | 0.125 rpm, 0~8,031.875 |
| 526 | Actual gear ratio | ETC2 Byte 2~3 | 0.001, 0~64.255 |
| 584 | Latitude | VP Byte 1~4 | 10⁻⁷°, −210~211.1 |
| 585 | Longitude | VP Byte 5~8 | 10⁻⁷°, −210~211.1 |

온도, 위도, 경도에는 오프셋이 있다. 온도는 분해능을 곱한 다음 40을 빼고, 위도와 경도는 210을 뺀다. 표에서는 이름을 줄였다. 191은 Transmission output shaft speed, 526은 Transmission actual gear ratio, 92는 Engine percent load at current speed, 94는 Engine fuel delivery pressure다.

### 고장 코드와 Process Data

메시지의 틀을 이루는 칸에도 SPN이 있다. 고장 코드 하나는 네 부분으로 되어 있고, 고장 난 값의 번호가 1214, 고장 종류(FMI)가 1215, 발생 횟수가 1216, 번호를 적는 방식이 1706이다. DM1과 DM2에서는 Byte 3부터 6까지가 첫 고장 코드의 자리다.

DM1의 첫 두 바이트는 어느 표준을 따르는 장치인지에 따라 다르다. J1939의 장치는 여기에 경고등 상태를 싣는다. 고장등(1213)이 Byte 1의 Bit 8~7, 빨간 정지등(623)이 Bit 6~5, 노란 경고등(624)이 Bit 4~3, 보호등(987)이 Bit 2~1이고, 이 정의는 SAE J1939-73의 것이다. ISO 11783-12는 두 바이트를 예약으로 두고 `FF`로 채우므로, ISOBUS만 따르는 장치의 DM1에는 경고등 상태가 없다.

Process Data에서는 명령이 5199, element 번호가 5200, DDI가 5201, 값이 5202다. 값이 무엇을 뜻하는지는 SPN이 아니라 DDI가 정하므로 [DDI 목록](/study/isobus/appendix-ddi)에서 찾는다.

<small>근거: ISO 11783-7 A.8~A.13, A.19, A.20, A.30, B.2, B.3, B.6~B.9, B.28.1, ISO 11783-12 B.6, ISO 11783-10 B.3</small>
