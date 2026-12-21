---
title: "표준 정리: Part 14(Sequence control)"
description: "운전자의 조작을 기록했다가 재생하는 Sequence Control에서 SCM과 SCC가 지킬 규칙, 상태 전이, SCD와 메시지의 바이트 배치를 ISO 11783-14의 절 순서로 정리한다."
date: 2026-08-21
tags: [ISOBUS, ISO11783, 표준정리]
prev: /study/isobus/appendix-iso-part13
next: false
---

# ISO 11783-14: Sequence control 정리

::: info 이 문서에 대해
ISO 11783-14:2013(1판)을 학습 목적으로 다시 정리한 비공식 요약이다. 규범으로 판단해야 할 때는 표준 문서를 확인한다.
:::

트랙터로 밭을 갈다 밭 끝에 이르면 돌아서야 한다. 기계가 돌아 나가는 이 띠 모양의 자리를 헤드랜드(headland)라고 한다. 운전자는 헤드랜드에 닿을 때마다 작업기에 동력을 넘기는 PTO를 끄고, 작업기를 단 히치를 올리고, 유압 밸브를 여닫는다. 돌고 나면 같은 조작을 거꾸로 되풀이한다. ISO 11783-14는 이 조작을 한 번 기록해 두었다가 운전자의 명령 한 번으로 그대로 재생하는 기능, 곧 Sequence Control을 정한다.

이 일은 두 역할이 나눠 맡는다. 기록과 재생을 이끄는 쪽이 SCM(Sequence Control Master)이고, PTO나 히치처럼 실제로 움직이는 기능을 가진 쪽이 SCC(Sequence Control Client)다. 둘 다 네트워크에서 주소 하나로 메시지를 주고받는 기능 단위, 곧 CF(Control Function)다.

운전자가 기록을 시작하고 평소처럼 조작하면, SCC는 어떤 기능을 어떻게 움직였는지 SCM에 알린다. SCM은 그것을 언제 실행할지와 함께 저장하며, 이렇게 저장한 조작의 묶음을 시퀀스라고 한다. 재생할 때는 방향이 바뀐다. 저장해 둔 때가 될 때마다 SCM이 명령을 보내고, SCC는 운전자가 손으로 조작했을 때와 똑같이 움직인다.

이 페이지는 그 규칙과 값을 찾아보는 자료라서 표준의 절 순서를 그대로 따르고, 제목의 괄호 안에 절 번호를 적었다. 앞쪽의 4절은 SCM과 SCC가 어떻게 움직여야 하는지를 정하고, 뒤쪽의 부속서 A~F는 둘이 주고받는 데이터와 메시지의 바이트를 정한다. Sequence Control을 처음 배운다면 [53장](/study/isobus/53-sequence-control-basics)을 먼저 읽는다.

표준이 반드시 하라는 것과 해도 된다고 한 것은 문장 끝으로 가린다. 이 파트에는 권고(should)가 없어서 둘뿐이다.

- "해야 한다", "안 된다": 표준의 요구(shall)
- "해도 된다": 허용(may)

바이트와 비트는 모두 1부터 센다. 데이터의 첫 바이트가 Byte 1이고, 바이트에서 가장 낮은 자리가 Bit 1, 가장 높은 자리가 Bit 8이다. 비트를 0부터 세는 칸이 하나 있는데, 그 자리에서 따로 밝힌다(A.4의 Attributes). `0x`로 시작하는 수는 16진수다.

::: details 이 페이지의 차례
[[toc]]
:::

## 적용 범위와 인용 규격 (1, 2절)

ISO 11783은 농업과 임업에 쓰는 트랙터와 작업기의 장치들이 같은 방법과 형식으로 데이터를 주고받게 하는 표준이다. 작업기는 트랙터에 얹거나 반쯤 얹거나 뒤에 달고 가는 것부터 스스로 달리는 자주식까지 가리지 않는다. 그 가운데 Part 14가 맡은 것은 트랙터의 기능과 작업기의 기능을 한 시스템으로 묶어 기록하고 재생하는 일이다. 헤드랜드에서 하는 조작을 대신해 주는 헤드랜드 관리 시스템이 대표적인 예다. 시퀀스는 여러 개를 기록할 수 있고, 기록되는 기능은 트랙터의 것이어도 네트워크에 붙은 다른 CF의 것이어도 된다.

이 정리는 2013년 9월 15일에 나온 1판을 따른다. 농림업용 트랙터와 기계를 맡은 위원회의 농업 전자 분과(`ISO/TC 23/SC 19`)가 만든 표준이다. ISO 11783 전체는 CAN의 규격인 ISO 11898-1을 바탕으로 하고, 여러 파트가 트럭과 버스에도 쓰는 SAE J1939 문서에 기대고 있다.

Part 14만으로는 시스템을 만들 수 없다. 다음 내용은 다른 네 파트에 맡겨 두었고, 연도를 붙이지 않고 인용하므로 각 파트의 최신판이 기준이 된다.

- [Part 1](/study/isobus/appendix-iso-part01): 공통 용어
- [Part 3](/study/isobus/appendix-iso-part03): 긴 데이터를 나눠 보내는 TP, 요청을 거절하는 NACK
- [Part 5](/study/isobus/appendix-iso-part05): CF가 주소를 얻는 절차(주소 클레임)
- [Part 6](/study/isobus/appendix-iso-part06): 운전석의 화면 단말인 VT, 화면에 그릴 것을 담은 오브젝트 풀

참고 문헌에는 세 가지가 실려 있다. 앞에서 말한 SAE J1939, 안전을 고려해 ISO 11783을 구현하는 방법을 다룬 AEF(Ag Industry Electronics Foundation)의 지침, 그리고 SCD의 레이블에 쓰는 문자 집합 ISO/IEC 8859-1(Latin 1)이다.

## 용어 정의 (3절)

ISO 11783-1과 ISO 11783-3의 용어를 그대로 쓰고, 여기에 스물두 개를 더한다. 뜻이 이어지는 것끼리 묶었다.

### 시스템과 두 역할 (3.2, 3.6, 3.7, 3.9, 3.11, 3.14, 3.18)

SCM 하나와 SCC 하나 이상이 모여 조작을 기록하고 재생하는 시스템이 **sequence control system**이다. 줄여서 **SC**라고 쓴다.

**SCM**은 이 시스템의 컨트롤러다. 기록과 재생을 시작하고, 기록하는 동안 SCC에게서 받은 동작을 실행 시점과 함께 저장한다. 네트워크에 SCM이 여럿 붙어 있을 수는 있지만 시스템을 제어하는 것은 운전자가 고른 하나뿐이다. 그 하나가 **active SCM**이고, 붙어 있기만 하고 제어하지 않는 나머지는 **inactive SCM**이다.

**SCC**는 시퀀스에 넣을 수 있는 기능을 제공하는 CF다. 운전자는 VT의 소프트 키, 실제 버튼, 보조 입력(auxiliary control)으로 그 기능을 손수 움직일 수도 있다. active SCM이 기록과 재생에 참여시키려고 고른 SCC를 **enabled SCC**라고 한다. 반대로 **disabled SCC**는 active SCM의 상태가 바뀌어도 반응하지 않고, 그래서 기록에도 재생에도 참여하지 않는다.

트랙터는 자기 기능을 제공하는 SCC로 나설 수도, SCM으로 나설 수도 있고, 둘을 함께 맡을 수도 있다.

### 기록하는 것 (3.4, 3.5, 3.17, 3.19, 3.20)

SCC가 제공하는 기능을 **client function**이라고 한다. 트랙터나 작업기의 기계, 유압, 전기 기능 가운데 운전자가 켜고 끄거나, 시작하고 멈추거나, 바꿀 수 있고 재생할 때 SCM의 명령도 받을 수 있는 것이다. PTO, 히치, 보조 밸브, 베일러(마른 풀을 묶는 작업기)의 뒤쪽 게이트, 분무기의 마스터 밸브가 여기에 든다.

이런 기능에 시키는 동작 하나가 **client command**다. PTO를 시작하는 것과 멈추는 것, 게이트를 여는 것과 닫는 것, 마스터 밸브를 켜는 것과 끄는 것이 각각 하나의 client command다. 기록할 때는 SCC가 이것을 SCM에 알리고, 재생할 때는 SCM에게서 받아 실행한다.

기록 단계에서 하나 이상의 SCC가 해낸 기능과 동작을 모으고 저마다 언제 실행할지를 붙인 것이 **SCS**(sequence control sequence)다. 이 페이지에서 시퀀스라고 하면 이것을 가리키고, 시퀀스를 이루는 하나하나는 스텝이라고 부른다.

언제 실행할지를 정하는 방법은 **trigger**라고 한다. 시간 trigger는 앞 기능이 움직인 뒤 지난 시간으로 정하며, 그동안 얼마나 달렸는지는 따지지 않는다. 거리 trigger는 두 기능 사이에 달린 거리로 정한다. 이렇게 정한 실행 시점이 trigger point다.

시퀀스를 여럿 쓰면 메시지에서 어느 시퀀스인지 가려야 한다. 그래서 시퀀스마다 하나뿐인 번호, **sequence number**를 붙인다. 이를테면 헤드랜드에 들어갈 때 쓰는 시퀀스를 1번, 나올 때 쓰는 시퀀스를 2번으로 둔다.

### SCC가 자기를 소개하는 자료 (3.8, 3.12, 3.13, 3.15, 3.16, 3.21)

기록도 재생도 하려면 SCC가 어떤 기능을 갖고 있는지 SCM이 미리 알아야 한다. 그래서 SCC는 자기가 기록할 수 있는 기능을 오브젝트 묶음으로 적어 SCM에 건네는데, 이것이 **SCD**(sequence control data definition)다. 여기에는 기능의 번호(function ID)와 기능이 가질 수 있는 상태의 번호(state ID), 선호하는 trigger, 화면에 보일 아이콘과 이름이 들어 있다. 자세한 구조는 부속서 A가 정한다.

아이콘과 이름이 나타나는 곳은 VT의 화면이다. VT는 CF가 올려 둔 오브젝트 풀을 보고 화면을 그린다. SCM이 운전자에게 보여 주고 조작을 받을 화면을 담아 올린 오브젝트 풀이 **SCMOP**(sequence control master object pool)이고, SCC 쪽이 올린 것이 **SCCOP**(sequence control client object pool)다. SCCOP에는 적어도 SCM이 SCD의 내용을 VT에 제대로 보여 주는 데 필요한 오브젝트가 모두 들어 있다.

SCD가 가리킬 수 있는 SCCOP의 오브젝트는 두 가지다. SCC나 기능이나 상태를 그림으로 보여 줄 때는 **graphical representation object**를 가리키며, Picture Graphic, Output Rectangle, Output Polygon 오브젝트가 여기에 알맞다. 글자로 보여 줄 때는 **textual representation object**를 가리키며, Output String 오브젝트가 알맞다.

SCC가 늘 혼자 움직이는 것은 아니다. 여러 CF가 한 묶음으로 움직이는 Working Set에서는 마스터나 멤버가 SCC로 동작할 수 있고, 이런 Working Set을 **SCCWS**(sequence control client working set)라고 한다. SCCOP를 올리는 것도 SCCWS다.

### 멈춤, 안전, TAN (3.1, 3.3, 3.10, 3.22)

멈춘다는 말은 둘로 나뉜다. **abort**는 재생을 멈추고 그 시퀀스가 일으킨 움직임을 모두 바로 세우는 것이다. 올라가던 히치라면 지금 있는 높이에서 멈춘다. **cancel**은 기록을 끝까지 하지 않고 그만두는 것이다. 이 페이지는 abort를 중단, cancel을 취소라고 쓴다.

**safe state**(안전 상태)는 제어 시스템이 고장 나거나 일부만 고장 나도 운전자와 주변 사람의 위험이 받아들일 수 있는 수준에 머무는 동작 상태다. 재생을 중단할 때 SCC가 자기 기능을 보내는 곳이 이 상태다(4.4.7.3).

**TAN**(transaction number)은 명령과 응답의 짝을 맞추는 방법이다. 쓰는 방법은 4.6에 있다.

## 시스템이 갖출 것 (4.1)

같은 자리에 이를 때마다 되풀이하는 조작이라면 시퀀스로 만들어 둘 만하다. 헤드랜드에 들어서고 나설 때가 그렇고, 밭을 가로지르는 물길을 건널 때도 그렇다. 한 번 저장한 시퀀스는 몇 번이든 재생할 수 있다.

SCC들은 서로 독립적이다. 저마다 SCM하고만 이야기하면 되므로 SCC끼리 직접 통신할 필요가 없다. SC를 어느 장치에 넣을지도 정해져 있지 않아, 네트워크에 붙은 어떤 CF에 구현해도 된다.

SCM이 운전자에게 반드시 제공해야 하는 것은 두 가지다.

- 시퀀스를 만드는 수단: 조작을 받아 적는 RECORD나 화면에서 직접 만드는 EDIT
- 고른 시퀀스를 재생하는 수단: PLAY BACK

나머지는 SCM을 어떻게 만드느냐에 달렸다. 다음은 제공해도 되는 것들이다.

- SCM 자체의 설정(CONFIG)
- 찾아낸 SCC와 그 SCC가 기록하거나 자동화할 수 있는 기능, 선호하는 trigger의 표시
- SCC를 골라 enable하거나 disable하는 수단
- SCC가 준 아이콘이나 글자로 시퀀스의 내용을 보여 주는 화면
- 시퀀스를 손으로 만들거나, 기능 사이의 trigger point를 비롯한 값을 고치는 편집 기능
- 시퀀스 여러 개를 "파종" 같은 이름 하나로 묶어 저장하는 기능
- 같은 기계 구성(예: 특정 트랙터와 작업기의 조합)에서 다시 쓰도록 시퀀스를 저장하고 불러오는 기능

이 가운데 SCC를 disable하는 수단은 기록하고 편집하는 동안 시스템 구성을 단순하게 하고 버스 부하를 줄이려고 둔다. SCM은 이렇게 뺀 SCC를 시퀀스 관리에 넣으면 안 되고, enabled SCC만 넣어야 한다.

시퀀스를 알아보는 방법도 SCM의 구현에 맡겨져 있다. SC 안에서는 하나뿐인 번호로 가리지만, 운전자에게는 시퀀스마다 이름을 붙여 보여 주는 식으로 알아보게 할 수 있다.

## 운전자 화면 (4.2)

SCM은 운전자에게 경고를 띄우고 조작을 받을 화면을 제공해야 한다. 그러려면 VT에 접속해 자기 화면을 담은 SCMOP를 올려야 한다. 화면에 시퀀스의 내용까지 보여 줄지는 SCM이 고르지만, 그럴 수 있도록 SCC는 자기 기능을 나타내는 글자와 그림을 둘 다 내주어야 한다. 둘이 모두 갖춰져 있으니 SCM은 글자만 쓸지, 그림만 쓸지, 둘을 섞을지 마음대로 정할 수 있다.

### SCC의 그림을 SCM의 화면에 띄우는 방법 (4.2)

글자와 그림을 SCM에 직접 건네게 하면 SCM은 SCC마다 큰 그림을 받아 두어야 하고, SCC의 언어가 바뀔 때마다 글자도 새로 받아야 한다. 이 부담을 덜려고 VT 버전 5에서 들어온 External Object Pointer를 쓴다. 다른 CF가 VT에 올려 둔 오브젝트를 가리켜 자기 화면에 나타나게 하는 오브젝트다.

덕분에 글자와 그림은 SCM을 거치지 않는다. SCC나 그 Working Set Master가 SCCOP에 담아 SCM이 쓰는 것과 같은 VT에 올리고, SCM에 건네는 SCD에는 그 오브젝트의 ID만 적는다. SCM은 화면에서 글자나 그림이 나올 자리마다 External Object Pointer를 놓고 받은 ID를 채운다. 그러면 VT가 SCCOP에서 그 오브젝트를 찾아 SCM의 화면 안에 그린다. SCC와 VT가 직접 이어져 있으므로, SCC는 ISO 11783-6이 지원하는 언어와 문자 집합(예: Unicode 글자)도 SCM의 도움 없이 그대로 쓸 수 있다.

이 방법은 SCM과 SCC가 같은 VT를 쓸 때만 통한다. 어느 VT를 쓸지 서로 맞추는 수고를 덜기 위해, SCM과 SCCWS의 Working Set Master는 모두 function instance 0인 VT에 접속해 오브젝트 풀을 올려야 한다. function instance는 같은 종류의 CF가 여럿일 때 몇 번째인지 나타내는 번호다.

SCCWS가 평소에 쓰는 화면이 다른 VT(function instance 1 이상)에 있다면 VT 연결 두 개를 함께 유지해야 할 수도 있다. 다만 function instance 0인 VT를 쓰는 것은 SC만의 규칙이 아니다. 보조 입력에 쓸 오브젝트도 이 VT에 올려야 하므로([Part 6 정리](/study/isobus/appendix-iso-part06-messages)), SCCWS는 보조 입력과 SC에 쓸 오브젝트를 SCCOP 하나에 모아 함께 쓸 수 있다.

### 참조를 세우는 순서 (4.2.1)

SCM은 초기화할 때 VT에 새 오브젝트 풀을 올리거나 예전에 올려 둔 풀을 다시 활성화한다. 이때는 어느 SCC가 연결될지 모르므로 참조를 모두 비워 두었다가, SCC가 연결되면 채운다. 여기에 쓰는 VT 오브젝트는 세 가지다.

- External Reference NAME: SCMOP에 두고, 참조할 SCCWS의 NAME을 적는다. SCCWS마다 하나씩 필요하다.
- External Object Pointer: SCMOP에 두고, 화면에서 SCCWS의 글자나 그림이 나올 자리를 맡는다.
- External Object Definition: SCCOP에 두고, 참조를 허락할 SCM의 NAME과 참조해도 되는 오브젝트의 목록을 적는다.

서로를 알아보는 기준은 CF마다 하나뿐인 64비트 이름, NAME이다([12장](/study/isobus/12-j1939-address-name)). 그래야 어느 SCCWS의 SCCOP를 가리키는지 확실하기 때문이다. 하지만 참조를 바꿀 때마다 8바이트짜리 NAME을 다시 보내면 통신이 늘어난다. 그래서 NAME은 External Reference NAME에 한 번만 적어 두고, 포인터에는 그 오브젝트의 2바이트 ID를 대신 적는다.

참조는 다음 순서로 세운다.

1. SCM이 SCMOP를 처음 올릴 때 External Reference NAME은 disabled로, External Object Pointer의 속성은 NULL(`0xFFFF`)로 두어야 한다.
2. SCCWS가 active SCM의 NAME을 확인한 뒤, 자기 External Object Definition에 그 NAME을 적고 enabled로 바꾼다. 이제 목록에 적힌 오브젝트를 SCM이 참조할 수 있다.
3. SCM도 참조할 SCC의 NAME을 확인한 뒤, External Reference NAME에 적고 enabled로 바꾼다. SCCOP와의 연결이 이때 세워진다.
4. SCM이 SCD에서 받은 ID로 External Object Pointer를 채운다. 포인터마다 External Reference NAME의 ID와 보여 줄 오브젝트의 ID를 하나씩 넣는다.

2와 3에서 상대의 NAME을 확인하는 것은 양쪽 모두 반드시 해야 하는 일이다. 값은 VT의 Change Attribute 명령으로 바꾼다. 이 명령은 한 번에 속성 하나만 바꾸므로 4에서는 포인터마다 보통 명령이 두 번 필요하다.

SCC 하나가 이름과 아이콘을 하나씩 내주는 간단한 예로 보면 값은 다음과 같이 바뀐다. 이름은 글자 오브젝트 `0x3B`이고 아이콘은 그림 오브젝트 `0x3C`다. SCD에는 이 두 ID가 적혀 있고, External Object Definition의 목록에도 둘이 들어 있다.

| 오브젝트 | 처음 | 참조를 세운 뒤 |
|---|---|---|
| External Reference NAME(`0x2A`) | disabled, NAME 없음 | enabled, SCC의 NAME |
| External Object Pointer(`0x2B`) | `0xFFFF`, `0xFFFF` | `0x2A`, `0x3C` |
| External Object Pointer(`0x2C`) | `0xFFFF`, `0xFFFF` | `0x2A`, `0x3B` |
| External Object Definition(`0x3A`) | disabled, NAME 없음 | enabled, SCM의 NAME |

포인터 칸의 두 값은 차례로 External Reference NAME의 ID와 보여 줄 오브젝트의 ID다. VT가 `0x2B` 자리를 그릴 때는 먼저 `0x2A`에서 어느 SCCWS인지 알아낸다. 그다음 그 SCCOP의 External Object Definition이 이 SCM을 허락하는지, `0x3C`가 목록에 있는지 확인하고 아이콘을 그린다. 목록에 없는 오브젝트는 참조할 수 없다.

SCM이 아는 것은 오브젝트의 ID뿐이고, 그것이 글자인지 그림인지 확인할 수단은 없다. 그래서 알맞은 오브젝트를 적을 책임은 SCC에 있다. SCM도 VT가 참조를 거부할 때를 대비해 두어야 한다. 세 오브젝트의 바이트 배치는 [Part 6 정리](/study/isobus/appendix-iso-part06-objects-2)의 B.22~B.24에 있다.

## Working Set으로 묶인 SCC (4.3)

작업기의 기능을 CF 여럿이 나눠 맡으면 이들은 Working Set이라는 묶음이 된다. 묶음을 대표하는 하나가 Working Set Master이고 나머지는 Working Set Member다([26장](/study/isobus/26-isobus-network-mgmt)). SCC가 이 가운데 어느 쪽이냐에 따라 VT와의 연결을 맡는 CF가 달라진다. SCM과의 연결은 어느 쪽이든 SCC가 직접 맡는다.

| 맡을 일 | SCC가 마스터일 때 (4.3.1) | SCC가 멤버일 때 (4.3.2) |
|---|---|---|
| VT 연결과 SCCOP | SCC 자신 | Working Set Master |
| SCM 연결과 SCD 업로드 | SCC 자신 | SCC 자신 |
| SCD의 SCCWS Master NAME | SCC 자신의 NAME | Working Set Master의 NAME |

멤버인 SCC는 마스터가 올린 오브젝트 풀의 글자와 그림을 빌려 쓰므로, SCD에 적을 오브젝트 ID를 마스터에게서 알아내야 한다. 그 방법은 이 표준이 정하지 않는다.

## 상태와 연결 (4.4~4.4.4)

### 시퀀스와 SCD의 보관 (4.4)

시퀀스 관리는 특정 장치가 아니라 소프트웨어가 맡는 논리적인 일이라, 네트워크에 붙은 어떤 CF에 들어 있어도 된다. 이 일을 맡은 SCM은 메모리가 모자라거나 다른 제약이 있으면 SCC의 접속과 SCD 업로드를 제한해도 된다. 전원이 꺼져도 남는 비휘발성 메모리에 SCD를 보관할 때는 SCC마다 하나만 두어야 한다.

기록한 시퀀스는 SCM마다 따로 저장하고 관리한다. 다른 SCM이나 PC로 옮기는 표준 방법은 없다.

### SCM의 상태 (4.4.1.1)

SCM과 SCC는 정해진 상태 가운데 하나에 머물다가, 정해진 일이 생길 때만 다른 상태로 넘어간다. SCM의 상태는 여섯 가지다.

켜진 SCM은 Inactive에서 시작한다. SC 통신에 참여하지 않는 기본 상태다. 운전자가 이 SCM을 쓰겠다고 하면 Ready가 되어 기록이나 재생을 시작할 수 있고, 시작하면 Recording이나 Play Back으로 넘어간다.

남은 둘은 하던 일을 마무리하는 상태다. 운전자가 기록을 멈췄는데 실행을 끝내지 못한 기능이 하나라도 있으면 Recording Completion으로 들어가 끝나기를 기다린다. 이 상태에서는 새 기능을 시작했다는 보고가 허용되지 않으므로, 그런 보고가 와도 SCM은 무시해야 한다. 재생을 멈춰야 할 때는 Abort로 들어가 모든 CF에 알린다.

Inactive를 뺀 다섯을 묶어 active 상태라고 한다. active 상태에서는 SCM이 SC 통신을 통제하고 자기 상태를 SCMasterStatus(F.2)로 계속 알린다. 켜진 직후와 Inactive가 된 직후에는 한 번씩만 알린다.

![SCM의 여섯 상태와 그 사이를 오가는 화살표, 화살표마다 붙은 전이 조건의 이름](/images/study-isobus/21-scm-state-machine-light.png)
![SCM의 여섯 상태와 그 사이를 오가는 화살표, 화살표마다 붙은 전이 조건의 이름](/images/study-isobus/21-scm-state-machine-dark.png)

화살표 옆의 이름은 표준이 전이 조건마다 붙인 이름이고, `*`가 붙은 것은 구현하지 않아도 되는 선택 조건이다. 켜고 끄는 조건과 기록에 관한 조건은 다음과 같다. 표에서 "두 기록 상태"는 Recording과 Recording Completion이다.

| 조건 | 어디에서 어디로 | 일어나는 일 |
|---|---|---|
| SCM_A | 켜진 직후나 Inactive에서 Ready로 | 운전자가 Master ON 입력 |
| SCM_B | Ready에서 Inactive로 | 운전자가 Master OFF 입력 |
| SCM_C | Ready에서 Recording으로 | 운전자가 기록 시작 |
| SCM_D | Recording에서 Ready로 | 기록을 멈췄고 남은 실행이 없음 |
| SCM_G | Recording에서 Recording Completion으로 | 기록을 멈췄지만 남은 실행이 있음 |
| SCM_H | Recording Completion에서 Ready로 | 남은 실행이 모두 끝남 |
| SCM_E* | 두 기록 상태에서 Ready로 | 운전자가 기록 취소 |
| SCM_F* | 두 기록 상태에서 Ready로 | 실행 중 오류 보고(E.4) |
| SCM_I | 두 기록 상태에서 Ready로 | SCM 내부의 취소 조건 |

남은 실행이 있는지는 SCC가 알려 오는 function execution state로 가린다(E.4). 기록한 기능이 모두 `10`(완료)이나 `11`(실행 중 오류)을 보냈으면 남은 실행이 없는 것이고, 하나라도 보내지 않았으면 남은 것이다. 조건에는 이 두 값만 적혀 있지만, 시작과 동시에 완료됐다는 `00`도 끝난 것으로 보아야 한다(추론).

재생에 관한 조건은 다음과 같다.

| 조건 | 어디에서 어디로 | 일어나는 일 |
|---|---|---|
| SCM_K | Ready에서 Play Back으로 | 운전자의 입력 등으로 재생 시작 |
| SCM_L | Play Back에서 Ready로 | 시퀀스가 정상으로 끝남 |
| SCM_M | Play Back에서 Abort로 | SCC가 SCClientAbort를 보냄(E.3) |
| SCM_N | Play Back에서 Abort로 | 운전자가 재생 중단 |
| SCM_R* | Play Back에서 Abort로 | SCM 내부의 중단 조건 |
| SCM_P* | Play Back에서 Abort로 | 명령한 기능의 실행 중 오류(E.7) |
| SCM_F* | Play Back에서 Abort로 | 운전자가 기능을 손으로 조작(E.4) |
| SCM_T | Abort에서 Ready로 | 모든 enabled SCC가 Abort를 알림 |

SCM_I와 SCM_R의 내부 조건으로는 SCC의 메시지가 타임아웃되는 것과 SCC가 예기치 않게 disabled로 돌아가는 것이 예로 나온다. SCM_R에는 선택이라는 표시가 붙어 있지만, 이 두 경우에 재생을 멈추는 것은 선택이 아니다. 4.4.7.2와 4.5.2가 멈추라고 요구하기 때문이다.

### SCC의 상태 (4.4.1.2)

SCC의 상태는 다섯 가지이고, 켜진 SCC는 Disabled에서 시작한다. Disabled는 내부 조건이나 설정 때문에 client command를 실행할 수 없거나, active SCM이 빠져 있으라고 명령한 상태다. SCM은 시스템 구성을 단순하게 하고 버스 부하를 줄이려고 이렇게 명령해도 된다. 고른 시퀀스에 들어 있지 않은 SCC나 운전자가 이번 기록에 필요 없다고 고른 SCC가 그 대상이다.

SCM이 enable을 명령하면 Ready가 된다. active SCM의 상태를 따라가거나 client command를 받아 실행할 준비가 된 상태다. 여기서 client command를 받으면 Play Back으로 넘어가야 한다. Recording은 기록 단계에서 client command를 보낼 준비가 된 상태, Play Back은 active SCM에게서 받은 client command를 실행할 준비가 된 상태다. Abort는 진행 중인 재생을 멈춰야 하는 상태다. 이 넷을 묶어 enabled 상태라고 하며, SCC는 이 상태에서만 기록과 재생에 참여한다.

Ready, Recording, Play Back에는 active SCM의 명령으로만 들어갈 수 있다. Abort는 다르다. active SCM이 명령했을 때뿐 아니라, 다른 SCC가 모두에게 SCClientAbort(E.3)를 보냈을 때와 SCC가 스스로 판단했을 때도 들어갈 수 있다.

SCM의 Recording Completion에 짝이 되는 상태는 SCC에 없다. SCM이 이 상태를 알리는 동안, 자기 기능을 모두 끝낸 SCC는 Ready로 돌아가야 하고 아직 끝내지 못한 SCC만 끝날 때까지 Recording에 남는다. 그동안 SCC는 새 기능을 시작했다고 알리면 안 된다.

![SCC의 다섯 상태와 그 사이를 오가는 화살표, 화살표마다 붙은 전이 조건의 이름](/images/study-isobus/21-scc-state-machine-light.png)
![SCC의 다섯 상태와 그 사이를 오가는 화살표, 화살표마다 붙은 전이 조건의 이름](/images/study-isobus/21-scc-state-machine-dark.png)

Disabled를 드나드는 조건은 다음과 같다. SCC_C~SCC_G는 네 enabled 상태 어디에서든 일어날 수 있다.

| 조건 | 어디에서 어디로 | 일어나는 일 |
|---|---|---|
| SCC_A | 켜진 직후에서 Disabled로 | SCM이 active라는 알림을 받음 |
| SCC_B | Disabled에서 Ready로 | SCM이 enable을 명령(E.2) |
| SCC_C | enabled에서 Disabled로 | SCM이 disable을 명령(E.2) |
| SCC_D | enabled에서 Disabled로 | SCMasterStatus 타임아웃(F.2) |
| SCC_E* | enabled에서 Disabled로 | 운전자가 이 SCC를 SC에서 뺌 |
| SCC_F* | enabled에서 Disabled로 | SCC 내부의 치명적인 조건 |
| SCC_G | enabled에서 Disabled로 | SCC의 메시지에 SCM이 NACK을 보냄 |

마지막 조건의 NACK은 받은 메시지를 처리하지 않겠다고 거절하는 응답이다([10장](/study/isobus/10-j1939-request-ack)).

enabled가 된 뒤로는 대부분 SCM의 상태를 따라 움직인다.

| 조건 | 어디에서 어디로 | 일어나는 일 |
|---|---|---|
| SCC_K | Ready에서 Recording으로 | SCM이 Recording |
| SCC_L | 다른 세 enabled 상태에서 Ready로 | SCM이 Ready |
| SCC_M | Recording에서 Ready로 | SCM이 Recording Completion이고 자기 실행이 끝남 |
| SCC_N | Ready에서 Play Back으로 | SCM이 Play Back |
| SCC_O | Ready에서 Play Back으로 | SCMasterExecutionCommand를 받음(E.6) |
| SCC_R | Play Back에서 Abort로 | SCM이 Abort |
| SCC_S | Play Back에서 Abort로 | 어떤 SCC가 SCClientAbort를 보냄(E.3) |
| SCC_T* | Play Back에서 Abort로 | 시퀀스를 멈춰야 하는 내부 조건 |

두 상태 그림을 나란히 놓으면 SCM과 SCC가 서로를 지켜본다는 것이 보인다. SCC는 SCMasterStatus가 끊기거나(SCC_D) NACK을 받으면(SCC_G) 스스로 Disabled가 된다. SCM은 SCC의 메시지가 끊기거나 SCC가 갑자기 disabled로 돌아가면 기록을 취소하거나(SCM_I) 재생을 중단한다(SCM_R). 그래서 어느 한쪽이 사라져도 남은 쪽이 알아채고 멈춘다.

### 켜고 연결하기 (4.4.2)

시스템이 켜지면 SCM과 SCC는 저마다 독립된 참여자로 네트워크에 나타나 주소 클레임으로 주소를 얻는다([13장](/study/isobus/13-j1939-address-claim)). 이때 SCM은 모두 inactive로, SCC는 모두 disabled로 시작해야 한다. 그리고 둘 다 상태 메시지(F.2, F.3)에 Initialization을 실어 방금 켜졌다는 것을 알려야 한다. 그래야 누군가 예기치 않게 재시작했을 때 다른 참여자들이 알아챌 수 있다.

그 뒤로 SCM과 SCC가 연결될 때까지 오가는 메시지를 순서대로 그리면 다음과 같다.

![SCM이 VT에 화면을 올린 때부터 SCC가 enabled가 될 때까지 VT, SCM, SCC가 주고받는 메시지의 순서](/images/study-isobus/21-sc-init-sequence-light.png)
![SCM이 VT에 화면을 올린 때부터 SCC가 enabled가 될 때까지 VT, SCM, SCC가 주고받는 메시지의 순서](/images/study-isobus/21-sc-init-sequence-dark.png)

실선은 알림과 요청과 명령이고, 점선은 그에 대한 응답이다. 주황색 상자 안에서는 저장된 SCD가 쓸 만한지에 따라 위아래 둘 가운데 하나만 일어난다.

#### SCM이 할 일 (4.4.2.1)

1. function instance 0인 VT에 자신을 알리고 SCMOP를 올려야 한다. External Object Pointer는 모두 비활성(`0xFFFF`)으로 둔다.
2. 운전자가 화면에서 고를 때까지 모든 SCM은 inactive로 있어야 한다. 운전자는 active SCM을 언제든 바꿀 수 있어야 한다(4.4.4.1).
3. 운전자가 고른 SCM은 SCMasterStatus를 계속 보내, 자기가 active라는 것과 지금의 sequence state를 알려야 한다.
4. active SCM은 켜진 뒤 휘발성 메모리에 로드되어 있던 SCD를 모두 지워야 한다. 그리고 SCC가 Initialization을 알릴 때까지 그 밖의 SCClientStatus는 모두 NACK으로 거절해야 한다.
5. SCDActivationCommand(D.8)를 받으면 SCD의 내용을 읽으며 구조가 올바른지 검사하는 파싱을 시작해야 한다. 파싱하고 있다는 것은 SCMasterStatus로 알린다(F.2).

4가 필요한 것은 SCM이 아주 짧은 사이에 재시작했을 때다. SCC는 active SCM의 SCMasterStatus를 들은 뒤에야 SCClientStatus를 보낸다. 그러니 방금 켜진 SCM에 SCClientStatus가 온다면, SCM이 SCMasterStatus의 주기보다 짧은 사이에 껐다 켜져서 SCC가 눈치채지 못한 것이다. SCC는 예전 연결이 살아 있는 줄 알지만 SCM에는 그 SCC의 SCD가 이미 없다. NACK을 받은 SCC는 disabled로 돌아가 처음부터 다시 연결하게 된다.

#### SCC가 할 일 (4.4.2.2)

1. active SCM의 SCMasterStatus를 기다린다. SCM보다 먼저 켜졌더라도 이것을 받기 전에는 SCClientStatus를 보내지 말아야 한다. 받은 뒤에는 SCClientStatus를 계속 보내야 하며, 첫 메시지에는 Initialization을, 그다음부터는 Disabled를 싣는다. active SCM이 enable을 명령할 때만 enabled가 될 수 있다.
2. active SCM의 능력을 물어(C.2, C.3) 지원하는 표준 버전이 서로 맞는지 확인해야 한다. 자기 오브젝트 풀이 SCM이 요구하는 그림 크기(C.3의 Byte 3과 4), 글자 수와 글꼴(C.3의 Byte 5~10)에 맞는지도 보아야 한다. 정해진 것보다 큰 오브젝트는 VT가 잘라 내어 중요한 정보가 보이지 않을 수 있기 때문이다.
3. SCC의 Working Set Master가 function instance 0인 VT에 자신을 알리고, 컬러인지 흑백인지, 언어 설정이 무엇인지 같은 VT의 능력을 묻는다. 그 능력에 맞춰 오브젝트 풀을 고친 다음 올려야 한다. 자기 화면을 이 VT에 띄우지 않더라도, SCMOP가 참조할 글자와 그림을 담은 SCCOP만은 올려야 한다.
4. SCM에 자기 SCD가 저장되어 있는지 확인한다(D.2, D.3). SCM은 저장된 SCD가 이 SCC의 것인지 SCD에 적힌 NAME Mask(A.3)로 가려야 한다.
5. 맞는 SCD가 있으면 그것이 지금의 기능을 제대로 나타내는지 버전과 기계 구성을 확인해야 한다(D.3~D.5). SCC의 소프트웨어가 바뀌었다면 저장된 SCD는 쓸 수 없을지도 모른다. 버전과 구성을 적는 레이블의 내용은 SCC의 제조사가 정한다.
6. 올리거나 불러올 SCD의 크기를 SCMasterMemoryRequest(C.4)로 알려야 한다. SCM은 SCMasterMemoryResponse(C.5)로 답해야 하고, 응답의 status가 `0x00`이면 다음 단계로 간다. `0x01`이면 SCD를 올리면 안 되며, 그 뒤에 어떻게 할지는 SCC의 설계에 달렸다.
7. SCD를 SCM의 휘발성 메모리에 넣는다. SCM이 실제로 쓰는 것은 여기에 있는 SCD다. 저장된 SCD가 없거나 버전이나 구성이 맞지 않으면 SCDTransfer(D.6)로 새로 올려야 한다. 맞는 것이 있어서 그것을 쓰기로 했으면 SCDLoadCommand(D.14)로 비휘발성 메모리에서 불러오게 한다. SCM은 성공했는지를 각각 SCDTransferResponse(D.7)와 SCDLoadResponse(D.15)로 알려야 한다.
8. SCDActivationCommand(D.8)로 SCD를 활성화해야 한다. SCM의 파싱이 여기서 시작된다. SCC는 긍정 응답(D.9)을 받기 전까지 SCClientStatus 말고 다른 SC 통신을 이어 가면 안 된다.
9. 켤 때마다 다시 올리지 않으려면 SCDStoreCommand(D.12)로 파싱이 끝난 SCD를 비휘발성 메모리에 저장하게 해도 된다. 거절되었을 때(D.13) 어떻게 할지는 SCC의 설계에 달렸다.
10. 초기화를 마친 뒤에도 active SCM이 enable을 명령할 때까지(E.2) disabled로 남아 있어야 한다.

이 가운데 어느 단계에서든 자기 상태 메시지에 NACK이 오면 SCC는 disabled로 돌아가야 하고, SCM과의 연결을 처음부터 다시 맺어도 된다. SCC가 Working Set Member라면 3은 마스터가 하고 나머지는 SCC가 한다(4.3.2).

### 상태를 맞추는 규칙 (4.4.3)

기록과 재생은 SCM과 SCC가 같은 단계에 있어야 맞물린다. 그 단계를 정하는 것은 언제나 active SCM이다. SCM은 지금의 sequence state를 SCMasterStatus에 실어 네트워크에 알려야 하고, enabled SCC는 거기에 맞는 값을 SCClientStatus에 실어야 한다.

| SCM이 알리는 상태 | SCC가 실어야 하는 상태 |
|---|---|
| Ready, Recording, Abort | SCM과 같은 값 |
| Recording Completion | 실행이 남았으면 Recording, 끝났으면 Ready |
| Play Back | Play Back, 재생을 중단해야 하면 Abort |

자기 기능 가운데 일부가 고장 나도 SCC는 이 값을 그대로 따른다. 고장은 같은 메시지의 다른 칸(F.3의 ClientFunctionErrorState)으로 알린다.

SCM은 Recording, Recording Completion, Play Back, Abort인 동안 고른 시퀀스의 sequence number도 SCMasterStatus에 실어야 한다. SCC도 SCClientStatus에 sequence number를 싣는데, 두 번호는 대개 같다. 다르다면 둘의 단계가 어긋났다는 신호다. 번호는 이런 진단에 쓰는 것이고, 어긋났을 때 무엇을 할지는 SCM과 SCC의 설계에 달렸다.

메시지를 주고받아도 되는 때도 상태로 정해진다. active SCM은 다음 세 가지를 지켜야 한다.

- 기록할 때는 SCClientStatus에 Recording을 실은 enabled SCC의 client command만 저장해야 한다.
- client command는 SCClientStatus에 Play Back이나 Ready를 실은 SCC에만 보내야 한다.
- SCClientAbort(E.3)는 자기 상태가 Play Back일 때만 받아들여야 한다.

시퀀스를 고르면 SCM은 재생하기 전에 거기에 참여하는 SCC를 모두 enable하고 나머지를 모두 disable하도록 명령해도 된다. 시퀀스 묶음을 로드했을 때 묶음에 든 SCC를 한꺼번에 enable해 두어도 된다. 이때 쓰는 명령이 SCStateCommand(E.2)다. 운전자가 골라서 바꾸는 것인지, SCM이 시퀀스에 맞춰 바꾸는 것인지도 이 명령에 사유로 담긴다. SCC는 바뀐 상태를 SCClientStatus로 보여 준다.

### 끄기 (4.4.4)

SCM에는 운전자가 끌 수 있는 수단이 있어야 한다. SCC에는 운전자가 SC에서 빼는 수단을 두어도 된다. 어느 쪽이든 말없이 사라지면 상대가 고장으로 볼 수 있어서, 조용히 물러나는 절차가 정해져 있다.

#### SCM을 끌 때 (4.4.4.1)

SCM은 Ready일 때만 끌 수 있다. 운전자가 끄라고 하면 SCM은 Ready를 계속 알리면서 enabled SCC에 disable을 명령해야 한다(E.2). 모든 SCC가 disabled를 알리면 SCMasterStatus에 Inactive를 실어 한 번 보내고, 그 뒤로는 이 메시지를 보내면 안 된다. disable 명령을 받아들이지 않는 SCC는 4.5.3.5에 따라 처리한다.

다른 SCM으로 바꾸려면 운전자가 지금의 active SCM부터 꺼야 한다. 끄지 않고 다른 SCM을 켜려 하면, 켜려는 SCM이 먼저 켜져 있는 SCM을 끄라고 운전자에게 알려야 한다. 그런데 Inactive 알림은 한 번뿐이라 다른 SCM이 놓칠 수도 있다. 그럴 때는 SCMasterStatus의 타임아웃(F.2)이 지난 뒤에야 앞의 SCM이 꺼졌다고 보아야 한다.

disabled SCC는 SCMasterStatus가 끊겨도 운전자에게 경고하면 안 된다. 정상으로 꺼진 것으로 보고, 어떤 SCM이 SC 통신을 새로 시작할 때까지 자기 SCClientStatus도 멈춰야 한다.

#### SCC를 뺄 때 (4.4.4.2)

SCC를 빼는 수단은 VT의 화면, 자체 화면, 전용 버튼 가운데 무엇이어도 된다. 운전자가 이것으로 SCC를 끄면, SCC는 먼저 SCClientStatus의 상태를 Disabled로 바꿔 active SCM에 알려야 한다.

그러고도 이 메시지에 첫 NACK이 올 때까지는 계속 보내야 한다. 바로 멈추면 SCM이 타임아웃으로 보고 필요 없는 경고를 띄우기 때문이다. SCM은 SCC가 스스로 disabled가 된 것을 알아채면 그 뒤의 메시지를 NACK으로 거절하므로(4.5.3.6), 첫 NACK이 이제 멈춰도 된다는 신호가 된다.

## 시퀀스 만들기와 검증 (4.4.5, 4.4.6)

SCM은 연결된 SCC들의 SCD를 바탕으로 시퀀스를 만드는 방법을 적어도 하나 제공해야 한다. 운전자가 화면에서 직접 만드는 것(EDIT)도 되고, 운전자가 기능을 하나씩 움직이는 동안 SCM이 받아 적는 것(RECORDING)도 된다. 여기에 참여할 SCC를 운전자가 골라 enable하거나 disable하게 해도 된다. 특히 손으로 만들 때 다룰 것이 줄어든다.

한 작업 동안 켜질 수 있는 시퀀스에는 저마다 다른 sequence number를 붙여야 한다. 그래야 상태 메시지만 보고도 어느 시퀀스인지 알 수 있다. 입력 네 개로 시퀀스 네 개를 부르는 SCM이라면 번호 네 개가 모두 달라야 한다.

### 시퀀스에 저장하는 것 (4.4.5.1)

시퀀스 하나에는 다음이 들어 있어야 한다.

- 참여하는 모든 SCC의 NAME, SCD Version Label, SCD Configuration Label
- 스텝마다 어느 SCC인지, function ID, state ID, trigger point, function value(4.4.8)

앞의 것은 나중에 같은 기계인지 검증할 때(4.4.6), 뒤의 것은 재생할 때(4.4.7) 쓴다.

### 기록 (4.4.5.2)

#### 기록을 시작하는 조건

기록을 제공하는 SCM은 기록을 시작하고 멈추는 수단도 제공해야 한다. 운전자는 새 시퀀스를 기록할 수도, 예전 것을 다시 기록할 수도 있다.

SCM은 모든 enabled SCC가 네트워크에 있고 SCClientStatus로 Ready를 알릴 때만 Recording으로 들어갈 수 있다. SCM이 SCMasterStatus의 상태를 Recording으로 바꾸면 SCC들은 바로 따라가야 한다. 어떤 기능이 고장 났다고 알리고 있는 SCC도 마찬가지다. 타임아웃(F.3) 안에 따라오지 않는 SCC는 4.5.3.4에 따라 처리해야 한다. 한 번에 진행할 수 있는 시퀀스와 기록은 하나뿐이다.

#### SCC가 보고하는 것

기록되는 것은 대개 운전자의 조작이다. 운전자가 기능을 움직이면 그 기능을 가진 SCC가 SCExecutionIndication(E.4)을 SCM에 보낸다. 다만 기능이 움직일 때마다 빠짐없이 보고하는 것은 아니다.

- 고장 난 기능은 보고하면 안 된다.
- 잠깐이든 계속이든 기능이 운전자의 입력에 반응할 수 없는 조건이면 보고하지 않아도 된다.
- 조작 하나가 여러 동작을 일으키면 나눠 보고해도, 하나로 합쳐 보고해도 된다. 조작 한 번으로 분무기의 붐이 올라가고 분사까지 끊기는 경우가 그렇다.
- TC 같은 다른 시스템이 시켜서 움직인 것은 보통 보고하지 않는다.

SCM은 SCClientStatus에 Recording을 실은 enabled SCC의 보고만 기록해야 한다. 스텝에 넣을 값은 한꺼번에 오지 않는다. 실행을 시작했다는 보고가 오면 그때의 trigger를 적고, 끝났다는 보고가 오면 function value를 적어야 한다. 그래서 시작과 완료를 모두 받은 기능만 시퀀스에 저장해야 한다.

SCC는 기능을 움직일 때마다 function ID, state ID, function value를 담은 SCExecutionIndication을 보내야 한다. TAN은 자기가 직전에 쓴 번호에 1을 더한 값이다. 보낸 뒤에는 다음 가운데 하나가 일어날 때까지 같은 TAN으로 100 ms마다 되풀이해야 한다.

- SCM이 SCExecutionIndicationResponse(E.5)로 확인해 준다.
- SCM이 Ready로 돌아간다.
- SCMasterStatus의 타임아웃(F.2)이 된다.

#### 실행이 끝나는 다섯 가지 모양

SCC는 실행이 어디까지 왔는지를 function execution state라는 2비트 값으로 알린다. `00`은 시작과 동시에 완료, `01`은 시작, `10`은 완료, `11`은 실행 중 오류다. 기능이 어떻게 끝나느냐에 따라 보내는 값이 달라진다.

| 경우 | 보내는 값 | TAN |
|---|---|---|
| (a) 시작과 동시에 끝남 | `00` 한 번 | 새 번호 |
| (b) 시작한 뒤 나중에 끝남 | `01`, 끝나면 `10` | 둘 다 같은 번호 |
| (c) 시작한 뒤 오류가 남 | `01`, 오류가 나면 `11` | 둘 다 같은 번호 |
| (d) 끝나기 전에 같은 기능을 또 조작 | `01`, `10`, 곧바로 새 조작의 값 | 새 조작만 다음 번호 |
| (e) 끝나기 전에 다른 기능을 조작 | 기능마다 따로 | 기능마다 다른 번호 |

(a)는 짧은 신호로 켜 두면 그 뒤로 계속 도는 기능의 경우다. (b)는 유압 실린더처럼 움직이는 데 시간이 걸리는 경우로, 두 번째 메시지는 function execution state 말고는 첫 번째와 내용도 TAN도 같다. 이 두 번째 메시지의 function value에 도달한 위치 같은 값을 담아 스텝과 함께 저장하게 할 수 있다. (c)에서는 오류를 알린 뒤에 완료를 따로 보내면 안 된다.

(d)는 올라가던 히치를 도중에 다시 내리는 것 같은 경우다. SCC는 먼저 첫 조작의 TAN으로 완료를 알린 다음, 곧바로 1을 더한 TAN으로 새 조작을 (a)~(c) 가운데 맞는 값으로 알려야 한다. (e)는 히치가 내려가는 도중 어떤 높이에서 PTO를 켜는 것처럼 한 SCC의 두 기능이 겹치는 경우다. TAN이 서로 달라서 어느 응답이 어느 기능의 것인지 헷갈리지 않는다.

기능이 고장 났으면 SCC는 SCClientStatus에도 그 사실을 알려야 한다. ClientFunctionErrorState가 `0x03`(운전자의 확인이 필요함)이면 SCM은 SCClientFunctionErrorRequest(E.9)로 자세한 내용을 묻고, 응답(E.10)에 확인이 필요하다고 표시된 기능을 운전자에게 알려야 한다. 확인이 필요 없으면 묻는 것은 선택이다. 그 기능만 무시하고 기록을 계속할지, 운전자가 고칠 수 있게 기록 전체를 취소할지는 SCM이 정한다.

SCExecutionIndication을 받은 SCM은 SCExecutionIndicationResponse(E.5)로 답해야 한다. 여기에는 받은 것과 같은 function ID, state ID, function execution state, TAN을 담고, 기록했는지 버렸는지와 버린 까닭을 Byte 4에 적는다. 버려졌다는 응답을 받은 SCC는 운전자에게 알려도 된다.

#### 기록을 멈추거나 취소하기

SCM은 운전자가 기록을 멈출 수단을 제공해야 한다. 기록을 멈춘 뒤의 길은 끝나지 않은 기능이 있느냐에 따라 갈린다.

- 완료를 기다리는 기능이 없으면 SCM은 바로 Ready로 가고, SCC들도 바로 따라가야 한다.
- 완료를 기다리는 기능이 있으면 SCM은 Recording Completion으로 들어갔다가, 완료를 모두 받은 뒤 Ready로 가야 한다.

Recording Completion을 본 SCC는 자기 형편에 따라 움직인다. 모든 기능을 끝내고 완료까지 알렸으면 Ready로 가야 한다. 아직이면 Recording에 남아 하던 실행을 마치고, 완료를 알린 다음 Ready로 가야 한다. 그동안 새 client command는 알리면 안 된다.

멈추는 것과 달리 취소는 기록을 버리는 일이다. 기록하는 동안 SCM은 모든 enabled SCC의 SCClientStatus가 제때 오는지 확인해야 하고, 어느 SCC가 disabled로 돌아가거나 SCC의 어떤 메시지든 타임아웃이 되면 기록 전체를 취소해야 한다. SCM이 다른 까닭으로 기록을 취소해도 된다. 취소했다는 것은 상태를 곧장 Ready로 바꿔 알리며, enabled SCC들은 이것을 따라가야 한다.

기록이 취소되어도 움직이고 있던 기능까지 멈출 필요는 없다. 그 기능을 움직인 것은 SC가 아니라 운전자이므로 SCC는 하던 일을 계속해도 된다. Ready로 따라오지 않는 SCC가 있으면 4.5.3.4에 따라 처리한다.

기록하거나 손으로 만든 시퀀스를 비휘발성 메모리에 저장할지, 어떻게 저장할지는 SCM의 설계에 달렸다.

### 손으로 편집하기 (4.4.5.3)

기능을 실제로 움직이지 않고 화면에서 시퀀스를 새로 만들거나 고치는 것을 Manual Edit라고 한다. 이것은 SCM 안에서만 쓰는 상태라 SCC에 알리면 안 된다. 그동안 SCM은 네트워크에 Ready를 알리고 sequence number는 `0xFF`로 두어야 한다.

편집 화면에는 enabled SCC의 기능과 그 기능의 상태, 기능마다 쓸 수 있는 trigger, 그리고 SCD에 적힌 표시 방법(A.4)대로 보여 줄 function value가 나와야 한다. 운전자가 스텝마다 4.4.5.1의 정보를 모두 넣을 수 있게도 해야 한다.

function value 가운데는 운전자가 바꾸지 못하게 SCC가 막아 둔 것도 있다(A.4). 그런 값은 스텝을 새로 만들 때 `0xFFFFFFFF`로 두고, 있던 스텝을 고칠 때는 원래 값을 그대로 남겨야 한다.

### 재생 전의 검증 (4.4.6)

저장해 둔 시퀀스를 불러왔는데 그사이 작업기가 바뀌었다면 그대로 재생해서는 안 된다. 그래서 active SCM은 다음 일이 있을 때마다 고른 시퀀스나 시퀀스 묶음을 검증한 다음에 재생을 허용해야 한다.

- 저장된 시퀀스를 로드했다.
- 어떤 SCClientStatus가 타임아웃됐다.
- 시퀀스를 손으로 만들거나 고쳤다.
- 어떤 SCC의 상태(F.3의 Byte 2)가 예기치 않게 바뀌었다.
- 어떤 SCD가 업로드됐다.

검증할 때는 참여하는 SCC와 그 SCD가 있는지 보고, 다음 세 가지가 맞는지 확인해야 한다. 하나라도 어긋나면 재생을 허용하면 안 되며, 운전자에게 알려도 된다.

- 연결된 SCC의 NAME과 SCD에 적힌 Working Set Master의 NAME이 시퀀스에 저장된 것과 같다. 비교할 때는 SCC NAME Mask(A.3)를 써야 한다.
- SCD Version Label과 SCD Configuration Label이 시퀀스에 저장된 것과 같다.
- 시퀀스에 든 기능이 모두 로드된 SCD에 있다.

SCM은 운전자가 시퀀스를 고쳐 이 요건을 맞출 수 있게 해야 한다. 검증에 통과한 뒤에는 SCM이 SCStateCommand(E.2)를 보내 참여하는 SCC를 모두 enable하고 나머지를 disable해도 된다.

## 시퀀스 재생 (4.4.7, 4.4.8)

### 재생을 시작하는 조건 (4.4.7.1)

SCM은 저장해 둔 시퀀스를 골라 로드하는 수단을 제공해도 된다(4.4.9). 어떤 시퀀스든 검증(4.4.6)을 통과해야 재생할 수 있고, 쓸 수 있는 시퀀스가 없으면 운전자가 새로 기록하거나 손으로 만들어야 한다. 시퀀스에 든 SCC가 네트워크에 없어서 검증에 실패했다면, 그 기능을 시퀀스에서 빼는 식으로 유효하게 만드는 방법을 SCM이 제공해도 된다.

재생을 무엇으로 시작하게 할지는 active SCM이 정한다. VT의 소프트 키, 보조 입력, 운전자 가까이에 있는 전용 버튼을 여럿 함께 둘 수도 있다.

Ready에서 Play Back으로 넘어가는 것은 고른 시퀀스에 든 모든 SCC가 SCClientStatus로 Ready를 알릴 때만 허용해야 한다. SCM이 SCMasterStatus의 상태를 Play Back으로 바꿔 시작을 알리면 enabled SCC들은 따라가야 한다. 타임아웃(F.3) 안에 따라오지 않는 SCC는 4.5.3.4에 따라 처리한다.

시작이 늦어지지 않도록, SCM은 아직 Ready를 알리고 있는 SCC에도 client command를 보내도 된다. 상태가 바뀐 것을 놓친 SCC는 첫 client command를 Play Back으로 넘어가라는 신호로 보고, 상태를 바꾼 다음 명령을 실행해야 한다. SCC는 언제나 SCM에게서 가장 나중에 받은 명령을 따라야 한다.

앞 재생이 끝나기 전에 다음 재생을 시작하고 싶을 때도 있다. 빨리 반응해야 할 때를 위해 SCM은 그런 수단을 제공해도 된다. 이때는 앞 시퀀스의 마지막 명령을 실행하느라 아직 Play Back에 있는 SCC가 있어도 된다. 다만 한 번에 활성일 수 있는 시퀀스는 하나뿐이다. 그래서 SCM은 앞 시퀀스의 명령을 그만 보내고, SCMasterStatus의 sequence number를 바꿔 SCC에 알린 다음에야 새 시퀀스의 명령을 보내야 한다. 앞 시퀀스의 명령을 마저 끝낸 SCC가 그 결과를 보내올 수 있는데, 이것을 고장으로 보면 안 된다.

### 명령 하나를 주고받는 순서 (4.4.7.1)

재생하는 동안 시퀀스의 trigger point에 이를 때마다 SCM과 SCC는 다음과 같이 명령 하나를 주고받는다. 실행의 어느 단계에서도 둘이 어긋나지 않게 하는 규칙이다.

1. SCM이 그 기능을 가진 SCC에 SCMasterExecutionCommand(E.6)를 보내야 한다. function ID, state ID, function value를 담고, TAN은 SCM이 직전에 쓴 번호에 1을 더한 값으로 한다. SCC의 응답이 오거나 타임아웃이 될 때까지 같은 TAN으로 100 ms마다 되풀이해야 한다.
2. SCC는 받은 명령마다 SCClientExecutionStatus(E.7)로 답해야 한다. function ID와 state ID는 명령에 있던 것을 그대로 담는다. 이것도 100 ms마다 되풀이해야 한다.
3. SCM은 받은 SCClientExecutionStatus마다 SCClientExecutionAcknowledgement(E.8)로 확인해 주어야 한다. function ID, state ID, function execution state는 확인할 메시지와 같게, TAN은 처음 명령과 같게 적는다.

SCC가 2의 되풀이를 멈추는 것은 다음 가운데 하나가 일어났을 때다.

- SCM이 3으로 확인해 준다.
- SCM의 상태가 Abort로 바뀐다.
- 타임아웃(E.1)이 된다.
- 실행이 끝나 완료를 알릴 때가 된다.
- 재생을 중단해야 하는 조건이 SCC에 생긴다(4.4.7.3).

### SCC가 실행 결과를 알리는 방법 (4.4.7.2)

기록할 때와 마찬가지로 재생할 때도 실행이 끝나는 모양에 따라 SCC가 보내는 function execution state가 달라진다. TAN은 언제나 그 명령에 적혀 있던 것을 쓴다.

| 경우 | 보내는 값 |
|---|---|
| (a) 시작과 동시에 끝남 | `00` 한 번 |
| (b) 시작한 뒤 나중에 끝남 | `01`, 끝나면 `10` |
| (c) 시작한 뒤 오류가 남 | `01`, 오류가 나면 `11` |
| (d) 실행할 수 없는 기능에 명령이 옴 | 바로 `11`과 error code |
| (e) 실행하는 중에 같은 기능의 명령이 또 옴 | 첫 명령에 `10`, 곧바로 둘째 명령의 값 |

(a)는 한 번 누르면 그 뒤로 기능이 계속 도는 버튼처럼 순간의 조작에 해당한다. (c)와 (d)에서는 `11`을 보낸 뒤 완료를 따로 보내면 안 된다. (d)는 기능에 오류가 있거나 운전자의 입력 때문에 명령을 실행할 수 없는 경우이고, 까닭을 error code(E.7)로 알려야 한다. (e)에서는 첫 명령의 TAN으로 완료를 먼저 알린 다음, 둘째 명령의 TAN으로 (a)~(d) 가운데 맞는 값을 보내야 한다.

고장 난 기능이 있으면 SCC는 SCClientStatus에도 그 사실을 알려야 한다. ClientFunctionErrorState가 `0x03`이면 SCM은 기록할 때와 똑같이 E.9로 자세한 내용을 묻고, 확인이 필요하다고 표시된 기능을 운전자에게 알려야 한다. 확인이 필요 없으면 묻지 않아도 된다. 그 기능을 무시하고 재생을 계속할지, 상태를 Abort로 바꿔 전체를 멈출지는 SCM이 정한다.

### 재생 중의 감시와 운전자의 개입 (4.4.7.2)

재생하는 동안 SCM은 모든 enabled SCC의 SCClientStatus가 제때 오는지 확인해야 한다. 그리고 다음 가운데 하나라도 일어나면 재생 전체를 멈춰야 한다.

- TAN, function ID, state ID가 모두 맞는 응답이 타임아웃(E.1) 안에 오지 않는다.
- 어떤 SCC가 disabled로 돌아간다.
- SCC의 어떤 메시지가 타임아웃(F.3)된다.

재생하는 동안 운전자가 기능을 손으로 움직일 수도 있다. 그러면 SCC는 SCExecutionIndication(E.4)에 `11`을 담아 SCM에 알려야 한다. 무엇을 할지는 SCM이 고른다. 움직인 기능이 지금 재생하는 시퀀스에 들어 있으면 재생 전체를 멈춰도 되고, 이번 재생이 끝날 때까지 그 기능에만 새 명령을 보내지 않아도 된다. 멈추지도 운전자에게 알리지도 않고 넘어가도 된다. 다만 어느 경우에도 메시지에 답하는 일은 빠뜨리면 안 된다.

SCC는 이 알림도 100 ms마다 되풀이해야 한다. function ID, state ID, TAN이 같은 SCExecutionIndicationResponse(E.5)가 오거나, SCM이 Ready로 돌아가거나, 타임아웃(E.1)이 되면 그친다.

재생은 보통 마지막 기능을 실행한 SCC가 완료를 알리면서 끝난다. SCM은 기다리던 완료를 모두 받았거나 내부 조건이 맞으면 Ready로 가야 하고, enabled SCC들도 따라가야 한다. 완료를 모두 받지 못했어도 Ready로 가도 된다. SCM이 재생 시간에 한도를 두고 있을 때가 그런 예다.

### 재생 중단 (4.4.7.3)

재생은 운전자도, SCM도, SCC도 중단할 수 있다. active SCM은 운전자가 재생을 중단할 수단을 제공해야 하고, 내부 조건 때문에 중단해야 하면 운전자의 입력 없이 중단해도 된다.

SCC가 재생을 멈춰야 하면 모두에게 SCClientAbort(E.3)를 보내야 한다. active SCM이 Abort를 알릴 때까지 되풀이하면서, 자기 SCClientStatus에도 Abort를 실어야 한다. active SCM은 enabled SCC의 SCClientAbort를 받거나 어떤 SCC가 Abort를 싣고 있는 것을 알아채면 바로 시스템 상태를 Abort로 바꿔야 한다. 다만 Play Back일 때만 그렇다. SCM이 스스로 중단할 때도 Abort로 들어가야 하고, SCC들은 바로 따라가야 한다.

Abort인 동안 SCC는 이번 시퀀스에서 SCM이 명령했던 기능을 자기가 정해 둔 safe state로 보낼 책임이 있다. SCM이 명령하지 않은 기능은 이 중단의 영향을 받지 않아야 한다. SCM은 중단했다는 것을 운전자에게 알려도 된다.

모든 enabled SCC가 Abort를 알리면 SCM은 Ready로 돌아가야 하고 SCC들도 따라가야 한다. 그렇다고 멈춘 재생을 바로 다시 시작할 수 있는 것은 아니다. 운전자의 확인이 따로 있어야 한다(E.3).

### function value (4.4.8)

히치를 올리는 조작은 "올렸다"는 것만 기억해서는 되풀이할 수 없다. 어디까지 올렸는지도 알아야 같은 높이에서 멈춘다. 이런 값을 스텝마다 담아 두는 4바이트짜리 칸이 function value다. 무엇을 어떤 단위로 적을지는 그 기능을 가진 SCC가 정한다.

기록할 때 SCC는 히치가 움직이기 시작하면 시작을 알리고, 운전자가 멈추면 도달한 위치를 function value에 담아 완료를 알린다. SCM은 이 값을 스텝의 trigger, ID와 함께 저장해야 하고, 재생할 때 SCMasterExecutionCommand(E.6)에 실어 그대로 돌려주어야 한다. 그러면 SCC는 기록할 때와 똑같은 높이에서 히치를 멈출 수 있다.

값은 이처럼 완료를 알리는 SCExecutionIndication에 실려 오거나, 운전자가 편집 화면에서 정한다. SCC가 시작만 알릴 때는 아직 값이 없으므로 `0xFFFFFFFF`로 두어야 한다. SCM의 화면에 보여 줄지, 어떻게 보여 줄지는 SCC가 SCD function object(A.4)에 적어 둔다.

SCM은 같은 기능이 시퀀스 하나에, 또는 여러 시퀀스에 몇 번이고 나올 수 있게 해야 하고, 그 하나하나를 서로 다른 스텝으로 다뤄야 한다. 히치를 여러 번에 나눠 끝까지 올렸다면 스텝도 여러 개가 되고 저마다 자기 function value를 갖는다.

## 시퀀스 저장과 편집 (4.4.9)

기록한 시퀀스를 살펴보고, 저장하고, 불러오고, 바꾸는 메뉴를 둘지와 시퀀스를 재생 입력에 어떻게 이을지는 SCM의 설계에 달렸다. 하지만 제공하기로 했다면 지킬 것이 있다.

저장(4.4.9.1)은 시퀀스 하나씩 해도 되고, 헤드랜드에 들어갈 때 쓰는 것과 밭으로 돌아올 때 쓰는 것을 묶어서 해도 된다. 저장할 때는 하나뿐인 이름을 함께 붙인다. 저장을 제공하는 SCM은 나중에 불러올 때 데이터가 손상되지 않았는지 검사할 수 있게 해 두어야 한다. 체크섬을 함께 저장하는 것이 한 방법이다.

저장을 제공하면 로드(4.4.9.2)도 제공해야 한다. 로드할 때는 데이터의 무결성을 검사해야 하고, 손상된 시퀀스는 로드하면 안 된다. 로드한 뒤에는 4.4.6대로 검증해야 한다.

편집기(4.4.9.3)에서는 두 기능 사이의 시간이나 거리를 바꾸거나, 기능의 trigger를 거리에서 시간으로 바꾸게 해도 된다. 앞 기능이 끝나야 다음 기능이 시작되도록 운전자가 이어 붙이게 해도 된다. 히치가 정해진 위치에 이르기 전에는 PTO를 켤 수 없게 하는 것이 그런 예다. 편집 모드가 있으면 시퀀스를 손으로 만드는 데(4.4.5.3)에도 쓸 수 있다.

## 오류 처리 (4.5)

오류의 종류에 따라 SCM이나 하나 이상의 SCC가, 또는 둘이 함께 알맞은 조치를 해야 한다.

기능의 고장은 두 단계로 알린다. SCC는 먼저 SCClientStatus의 ClientFunctionErrorState(F.3)로 기능의 상태가 바뀌었다는 것만 알린다. 이 값이 `0x02`면 SCM은 SCClientFunctionErrorRequest(E.9)로 자세한 내용을 물어도 되고, 운전자의 확인이 필요하다는 `0x03`이면 반드시 물어야 한다. SCC는 응답(E.10)을 보낸 뒤 ClientFunctionErrorState를 `0x01`로 되돌려야 한다.

SCM은 이 응답에서 적어도 운전자의 확인이 필요한 고장을 찾아내 바로 운전자에게 알려야 한다. 고장 난 기능이 시퀀스에 들어 있는 것인지, 쓰지 않는 것인지도 여기서 가릴 수 있다. 그다음 어떻게 할지를 운전자와 함께 정해도 된다.

### 기능이 고장 났을 때 (4.5.1)

SCC가 알린 고장에는 SCC와 SCM이 모두 대응해야 한다. 알맞은 조치를 할 책임은 SCC에 있다. 무엇을 할지는 SCC마다 다르며, 하던 동작을 멈추거나 그 뒤의 명령을 무시하는 것이 그 예다. 고장을 풀어 내는 것도 SCC의 책임이고, 이때 SCC의 화면으로 운전자의 도움을 받아도 된다.

SCM은 SCC가 고장이 풀렸다고 알릴 때까지 지금 시퀀스에서 그 기능의 스텝을 건너뛰어도 된다. 다음 시퀀스를 시작할 때까지 고장이 남아 있으면 거기서도 건너뛰어도 된다. 고장 난 기능이 로드된 시퀀스에 들어 있는지에 따라 시스템의 반응이 달라질 수 있다.

### 통신이 끊겼을 때 (4.5.2)

통신 장애에 대한 조치는 누가 알아챘느냐에 따라 다르다. SCC가 통신 오류를 알아채면 일반적인 안전 요구를 고려해 알맞은 조치를 해야 한다.

고른 시퀀스에 든 기능과 통신이 되지 않는 것을 SCM이 알아채면, SCM은 기록도 재생도 허용하면 안 된다. 이미 하고 있었다면 기록은 바로 취소하고 재생은 바로 중단해야 한다. 통신 문제는 생겼다 사라졌다 할 수 있으므로, 다시 기록하거나 재생하기 전에 운전자의 개입을 요구해도 된다.

### 규칙을 따르지 않는 참여자 (4.5.3)

규칙을 어긴 SCC를 SCM이 다루는 방법은 대부분 하나로 모인다. 그 SCC의 SCD를 휘발성 메모리에서 지우고, 그 뒤로 오는 SC 메시지를 NACK으로 거절하는 것이다. 로드되고 검사까지 마친 SCD가 있어야 유효한 연결이므로, SCD가 지워진 SCC는 처음부터 다시 연결할 수밖에 없다.

NACK을 어떤 메시지로 보내는지는 이 파트에 따로 적혀 있지 않다. ISO 11783-3에서 NACK은 확인 응답(PGN 59392)의 control byte를 1로 적은 것이므로, 여기서도 그 메시지를 가리킨다고 보는 것이 자연스럽다(추론).

#### 예상하지 못한 메시지를 보내는 SCC (4.5.3.1)

SCM은 4.4.2의 초기화로 맺은 유효한 연결이 없는 SCC의 SC 메시지를 모두 NACK해야 한다. SCM이 SCD를 지운 SCC도 여기에 든다. 초기화를 마친 SCC라도 보내면 안 되는 메시지를 보내면 그 메시지를 NACK해야 한다. disabled SCC가 보낸 SCExecutionIndication이 그런 예다. 예상하지 못한 NACK을 받은 SCC는 SCM과의 연결을 다시 맺어도 된다.

#### 응답이 없는 SCC (4.5.3.2)

SCC가 명령이나 요청에 타임아웃(E.1, 부속서 F) 안에 답하지 않거나 상태 메시지를 제때 보내지 않으면, SCM은 그 SCC의 SCD를 휘발성 메모리에서 지워야 한다. 그 뒤로는 앞의 규칙대로 모든 메시지가 NACK되므로 SCC는 다시 연결해야 한다.

#### active SCM이 둘 이상일 때 (4.5.3.3)

SCC가 서로 다른 SCMasterStatus를 받아 active SCM이 둘 이상이라는 것을 알아채면 바로 disabled로 바꿔야 한다.

#### SCM의 상태를 따라오지 않는 SCC (4.5.3.4)

SCC가 타임아웃(F.3) 안에 SCM의 sequence state를 따라오지 않으면, SCM은 그 SCC의 SCD를 지우고 SC 메시지를 NACK해야 한다. 운전자에게 알려도 된다. SCM의 상태를 따르지 않아도 되는 때는 Recording Completion뿐이다. 이때는 오히려 SCC의 상태가 달라야 한다(4.4.5.2).

#### enable, disable 명령을 따르지 않는 SCC (4.5.3.5)

SCC가 타임아웃(E.1) 안에 명령받은 상태로 바꾸지 않으면, SCM은 그 SCC의 SCD를 지우고 SCClientStatus까지 포함해 SC 메시지를 모두 NACK해야 한다. 그리고 SCC가 명령받은 상태를 알려 올 때까지 그 SCC에 아무 메시지도 보내면 안 된다.

#### 갑자기 disabled가 된 SCC (4.5.3.6)

SCC가 명령받지 않았는데 disabled로 바뀌면, active SCM은 그 SCC의 SCD를 지우고 SC 메시지를 NACK해야 한다. 고른 시퀀스에 든 SCC라면 할 일이 더 있다. 시퀀스의 무결성은 active SCM의 책임이므로, 그 SCC의 기능이 시퀀스에서 빠지도록 조치해야 한다. 이때 운전자의 조작이 필요할 수도 있다.

## 명령과 응답의 짝 맞추기: TAN (4.6)

명령을 보냈는데 응답이 오지 않았다고 하자. 명령이 상대에게 닿지 못한 것인지, 닿았는데 응답이 돌아오다 사라진 것인지 보낸 쪽은 알 수 없다. 어느 쪽이든 할 수 있는 일은 같은 명령을 다시 보내는 것뿐이다. 그런데 받는 쪽이 다시 온 명령을 새 명령으로 알면 같은 동작을 두 번 하게 된다.

그래서 부속서 E의 메시지 쌍 가운데 일부에는 TAN을 써야 한다. 보내는 쪽은 명령을 되풀이할 때 앞과 같은 TAN을 쓰고, 받는 쪽은 받은 TAN을 응답에 그대로 적어야 한다. 그러면 받는 쪽은 되풀이된 명령을 알아볼 수 있고, 보낸 쪽은 어느 명령에 대한 응답인지 알 수 있다.

응답을 받은 SCM이나 SCC는 TAN이 자기가 보낸 명령의 것인지 먼저 확인해야 한다. 맞으면 function ID와 state ID도 같은지 보아야 하고, 셋이 모두 맞을 때만 그 메시지를 처리해야 한다. 하나라도 다르면 무시해야 한다.

TAN으로 가릴 수 있으니 client command 여러 개가 동시에 진행되어도 된다. 한 명령의 완료를 기다리는 동안 운전자가 다음 명령을 조작하면, SCC 하나가 보낸 SCExecutionIndication이 둘 이상 살아 있게 된다. 번호는 SC 통신의 참여자마다 따로 세고, 새 client command를 보내기 시작할 때마다 1씩 올린다. 기록할 때 실행을 알리는 것과 재생할 때 실행을 시키는 것이 모두 여기에 든다.

TAN을 싣는 칸은 1바이트다. 255 다음에 어떻게 되는지는 표준이 정하지 않는데, 0으로 돌아간다고 보는 것이 자연스럽다(추론).

## SCD의 구조 (부속서 A)

### SCD의 기본 규칙 (A.1)

SCD는 시스템을 초기화할 때 SCC마다 SCM에 올리는 데이터다. 그 SCC가 기록할 수 있는 기능을 모두 정의하고, 기능마다 화면에 보여 줄 그림과 글자를 가리킨다. 오브젝트를 정의하는 방법이 ISO 11783-6의 오브젝트 풀과 비슷하고, 긴 데이터를 나눠 보내는 TP나 더 긴 데이터에 쓰는 ETP로 보내는 것도 같다.

오브젝트마다 붙는 Object ID는 SCD 안에서 하나뿐이어야 하며 0~65534를 쓴다. 65535(`0xFFFF`)는 가리키는 것이 없다는 NULL로 남겨 두었다.

SCD는 SCC마다 자기 것을 active SCM에 올려야 한다. 여러 장치나 CF가 서로 얽혀 있으면 그 관계는 Working Set 안에서 풀어야 한다. 그중 하나만 SCC가 되어 Working Set을 대표해 SCM과 통신하는 방법도 있다.

값의 종류는 네 가지다. Integer는 부호가 있거나 없는 1, 2, 4바이트 정수이고, Float는 IEEE 754-1985의 32비트 실수다. Byte Array는 1바이트짜리 부호 없는 정수를 정해진 길이만큼 이어 놓은 것이다. Bitmask는 한 바이트에 담은 비트 묶음이다. 이 종류만은 비트를 0부터 세어 가장 낮은 자리가 Bit 0이며, 이것을 쓰는 칸은 SCD function object의 Attributes 하나다(A.4).

여러 바이트로 된 값을 어느 바이트부터 적는지는 이 파트에 없다. ISO 11783의 공통 규칙대로 낮은 자리 바이트부터 적는 것으로 보면 된다(추론).

### 세 오브젝트의 관계 (A.2)

SCD는 세 층으로 이뤄진다. 맨 위에는 SCC를 소개하는 SCD basic object가 하나 있고, 그 아래에 기록할 수 있는 기능을 하나씩 정의하는 SCD function object가 1~255개 달린다. 기능마다 다시 SCD state object가 0~64개 달려서, 그 기능이 가질 수 있는 상태를 하나씩 정의한다.

![basic object 하나 아래에 function object가, 그 아래에 state object가 달린 SCD의 세 층 구조](/images/study-isobus/54-scd-object-tree-light.png)
![basic object 하나 아래에 function object가, 그 아래에 state object가 달린 SCD의 세 층 구조](/images/study-isobus/54-scd-object-tree-dark.png)

위의 구조도에는 나오지 않지만, 세 오브젝트는 모두 화면에 보일 아이콘과 이름을 SCCOP의 오브젝트 ID로 가리킨다. 저마다 그림 하나와 글자 하나를 가리키고, function object만은 function value의 단위를 적은 글자까지 글자를 둘 가리킬 수 있다. 그림과 이름을 가리키는 칸의 범위는 모두 0~65534라서 NULL로 비워 둘 수 없다. SCM은 이 ID로 자기 External Object Pointer를 채우고(4.2.1), VT는 그 오브젝트를 SCM의 화면에 그린다.

### SCD basic object (A.3)

SCD의 뿌리가 되는 오브젝트이며 SCD마다 하나만 둘 수 있다. SCD의 주인을 찾는 데 쓰는 마스크, 버전과 기계 구성을 적은 레이블, 달려 있는 function object의 목록이 여기에 들어 있다.

| 바이트 | 속성 | 값 |
|---|---|---|
| 1~2 | Object ID | 0 |
| 3 | Type | 0 |
| 4 | SC Version | 0 DIS, 1 FDIS, 2 IS |
| 5~12 | SCCWS Master NAME | Working Set Master의 NAME |
| 13~20 | SCC NAME Mask | 견줄 NAME 비트만 1 |
| 21~22 | SCD Designator | SCC를 설명하는 글자의 ID |
| 23~24 | SCD Graphic | SCC를 나타내는 그림의 ID |
| 25 | SCD Version Label Length | N, 1~64 |
| 26 | SCD Configuration Label Length | M, 1~64 |
| 27 | Number of function objects | O, 1~255 |
| 28부터 N바이트 | SCD Version Label | 남는 자리는 공백 |
| 28+N부터 M바이트 | SCD Configuration Label | 남는 자리는 공백 |
| 28+N+M부터 2×O바이트 | function object 목록 | Object ID, 하나에 2바이트 |

레이블의 길이와 function object의 수에 따라 전체 길이가 27 + N + M + 2×O바이트로 달라진다.

SC Version은 SCC가 지원하는 SC 표준의 버전이다. DIS와 FDIS는 국제 표준이 나오기 전의 초안과 최종 초안이고, IS가 정식으로 나온 국제 표준이다.

#### 저장된 SCD의 주인을 찾는 마스크

SCM은 SCD를 저장할 때 그것을 올린 SCC의 NAME도 함께 저장해야 한다. 이 NAME은 SCD 안에 들어 있지 않다. 다음에 켜졌을 때 SCM은 연결된 SCC의 NAME을 저장해 둔 NAME과 견주어 SCD의 주인을 찾는데, 이때 SCC NAME Mask를 쓴다. 마스크의 비트가 1인 자리는 NAME도 같아야 하고, 0인 자리는 달라도 된다.

그래서 얼마나 엄격하게 가릴지를 SCC의 제조사가 정할 수 있다. 마스크를 모두 `0xFF`로 채우면 정확히 같은 작업기만 맞는다. NAME의 identity number 자리만 0으로 두면 같은 기종 여러 대 가운데 어느 것을 연결해도 맞는다. SCM이 마스크보다 더 엄격하게 걸러도 된다.

마스크와 나란히 있는 SCCWS Master NAME은 쓰임이 다르다. 이 SCD가 가리키는 글자와 그림을 VT에 올린 Working Set Master가 누구인지 알려 준다. 보통은 SCC 자신의 NAME이고, 자기 오브젝트 풀이 없는 멤버일 때만 마스터의 NAME이 된다(4.3).

#### 버전과 구성을 적는 레이블

두 레이블은 SCM에 저장된 SCD가 지금도 쓸 만한지 SCC가 알아보려고 적어 두는 글자다. SCD Version Label에는 SCC의 소프트웨어 버전 같은 SCD의 버전을, SCD Configuration Label에는 달려 있는 옵션 같은 기계 구성을 적는다. 무엇이라고 적을지는 SCC의 제조사가 정한다. 저장된 SCD를 활성화하기 전에 두 레이블을 물어 확인하는 것도 SCC가 할 일이다.

SCM도 시퀀스를 만들 때 쓴 두 레이블을 기억해 두어야 한다. 그래야 시퀀스의 무결성을 지킬 수 있다. 레이블이 길면 시퀀스가 차지하는 메모리도 그만큼 늘어나므로 길이를 각각 64자로 제한했다. 다만 레이블을 알려 주는 메시지에는 63자까지만 적을 수 있어서, 63자 이하로 만드는 편이 안전하다(맨 끝의 "표준 안에서 엇갈리는 곳").

SCD Version Label은 운전자에게 보이거나 파일 이름의 일부가 될 수 있어서 쓸 수 있는 글자가 정해져 있다. ISO/IEC 8859-1(Latin 1)의 보이는 문자만 써야 하고, 정한 길이보다 짧으면 뒤를 공백으로 채워야 한다. 다음 열한 글자는 쓰면 안 된다.

| 쓸 수 없는 문자 | 코드 |
|---|---|
| 역슬래시 `\` | `0x5C` |
| 큰따옴표 `"` | `0x22` |
| 작은따옴표 `'` | `0x27` |
| 백틱 `` ` `` | `0x60` |
| 슬래시 `/` | `0x2F` |
| 콜론 `:` | `0x3A` |
| 별표 `*` | `0x2A` |
| 작다 `<` | `0x3C` |
| 크다 `>` | `0x3E` |
| 세로선 `\|` | `0x7C` |
| 물음표 `?` | `0x3F` |

SCD Configuration Label에는 이런 제한이 없다. 바이트마다 0~255를 모두 쓸 수 있다.

#### 이름과 글꼴

SCD Designator와 SCD Graphic은 SCC를 대표할 만한 것이어야 한다. SCM이 시퀀스의 내용을 운전자에게 보여 줄 때 이것을 쓸 수 있기 때문이다. 이름의 길이는 VT의 문자열 오브젝트가 허용하는 만큼까지 되지만, SCM은 화면의 크기나 배치에 맞춰 잘라 내도 된다. 그래도 운전자가 알아볼 수 있도록 적어도 32자는 보여야 한다.

글꼴의 종류, 크기, 색 같은 모양은 SCCOP에 들어 있다. 그래서 SCM은 자기 화면에 어울리는 글꼴 크기 등을 SCMasterCapabilityResponse(C.3)로 알려야 하고, SCC는 거기에 맞춰 SCCOP를 고친다. 이름의 길이와 글꼴에 관한 이 규칙은 뒤에 나오는 두 오브젝트에도 똑같이 적용된다.

### SCD function object (A.4)

SCC가 제공하는 기능 하나를 설명하는 오브젝트다. 기록할 때 SCM은 움직인 기능의 Function ID를 저장하고, 재생할 때 그 번호로 기능을 부른다.

| 바이트 | 속성 | 값 |
|---|---|---|
| 1~2 | Object ID | 1~65534 |
| 3 | Type | 1 |
| 4 | Function ID | 0~255, 기능마다 다름 |
| 5 | Preferred trigger | 1, 2, 255 |
| 6 | Attributes | 0~2, 표시 방법 |
| 7~10 | Numeric Function Value Min | 0~2^32-1 |
| 11~14 | Numeric Function Value Max | 0~2^32-1 |
| 15~18 | Numeric Function Value Offset | -2^31~2^31-1 |
| 19~22 | Numeric Function Value Scale | Float |
| 23 | Numeric Function Value number of decimals | 0~7 |
| 24~25 | Numeric Function Value Unit String | 단위를 적은 글자의 ID |
| 26~27 | Designator | 기능의 이름을 적은 글자의 ID |
| 28~29 | Graphic representation | 기능을 나타내는 그림의 ID |
| 30 | Number of state objects | S, 0~64 |
| 31부터 2×S바이트 | state object 목록 | Object ID, 하나에 2바이트 |

전체 길이는 30 + 2×S바이트다. Function ID를 1바이트로 줄인 것은 이 번호를 싣는 메시지를 8바이트 안에 담기 위해서다. 그래서 SCD 하나에 정의할 수 있는 기능은 255개까지다. 번호는 0부터 255까지 256가지지만, 개수를 적는 칸(A.3의 Byte 27)이 255까지만 허용한다.

#### 선호하는 trigger (Byte 5)

SCC의 제조사가 이 기능에 가장 알맞다고 보는 trigger를 하나만 적는다.

| 값 | 선호하는 trigger |
|---:|---|
| 0 | 예약 |
| 1 | 시간, 시간 카운터가 적어 둔 값에 이르면 실행 |
| 2 | 거리, 거리 카운터가 적어 둔 값에 이르면 실행 |
| 3~254 | 예약 |
| 255 | 따로 선호하지 않음 |

SCM은 기록할 때 이 값을 기본 trigger로 써도 된다. 하지만 어디까지나 선호일 뿐이다. SCM이 모든 trigger를 지원해야 하는 것도, 이 선호를 따라야 하는 것도 아니다.

#### function value의 표시 (Byte 6~25)

function value(4.4.8)를 SCM의 편집 화면에 어떻게 보여 줄지는 Attributes의 아래 두 비트가 정한다. 이 칸의 비트만은 1이 아니라 0부터 센다. 그래서 아래 두 비트가 Bit 1~0이고, 나머지 Bit 7~2는 예약이라 0으로 둔다.

| Bit 1~0 | SCM이 할 일 |
|---|---|
| `00` | 보여 주면 안 됨 |
| `01` | 편집 화면에 보여 줌 |
| `10` | 편집 화면에 보여 주고, 범위 안에서 고칠 수 있게 함 |
| `11` | 예약 |

`01`과 `10`은 편집 화면을 갖춘 SCM이라면 지켜야 하는 요구다. 값을 고칠 수 있을 때만 쓰는 Min과 Max는 `00`과 `01`에서 `0xFFFFFFFF`로 채운다. 나머지 넷은 값을 보여 줄 때만 쓰므로 `00`에서 비워 둔다. Offset과 Scale은 `0xFFFFFFFF`, number of decimals는 `0xFF`, Unit String은 `0xFFFF`가 비워 둔 값이다.

저장하고 보내는 function value는 언제나 32비트 부호 없는 정수이고, 화면에 보일 때만 다음 식으로 바꾼다.

```text
화면에 보이는 값 = (function value + Offset) × Scale
function value = 화면에 보이는 값 ÷ Scale - Offset
```

Min과 Max도 같은 식으로 바꿔 화면에 보이는 범위로 쓴다. function value는 Min 이상 Max 이하여야 한다. 예를 들어 Offset이 0, Scale이 0.01이고 소수점 아래 한 자리까지 보여 준다면, 저장된 7500은 화면에 75.0으로 나온다.

#### 기능과 상태의 관계

function object 하나가 state object를 여러 개 가리킬 수 있다. 분무기의 마스터 밸브라면 밸브의 이름과 그림은 function object가 갖고, 켜짐과 꺼짐이 state object 하나씩이 된다. SCM은 편집 화면에서 운전자가 상태를 바꾸게 해도 된다. state object의 이름이나 그림을 늘어놓고 고르게 하는 목록(Input List)이 한 방법이다.

### SCD state object (A.5)

function object가 가리키는 상태 하나를 정의하는 8바이트 오브젝트다. 시퀀스의 내용을 보여 주는 SCM은 이 이름과 그림으로 기능의 상태를 나타낸다.

| 바이트 | 속성 | 값 |
|---|---|---|
| 1~2 | Object ID | 1~65534 |
| 3 | Type | 2 |
| 4 | State ID | 0~63 |
| 5~6 | Designator | 상태의 이름을 적은 글자의 ID |
| 7~8 | Graphic representation | 상태를 나타내는 그림의 ID |

State ID도 메시지를 8바이트 안에 담으려고 6비트로 줄였고, 그래서 기능 하나의 상태는 64개까지다. 번호의 뜻은 언제나 그 상태가 달린 기능의 Function ID와 함께 정해진다. 그러니 state object 하나를 여러 function object가 함께 가리켜도 된다. SCM은 그 상태를 기능마다 따로 다룬다.

## 메시지의 공통 형식 (부속서 B)

SC 통신에는 PGN 두 개를 쓴다. 하나는 SCM이 SCC에, 다른 하나는 SCC가 SCM에 보낼 때 쓴다.

| 속성 | SCM to SCC (B.2) | SCC to SCM (B.3) |
|---|---|---|
| PGN | 36352(`0x8E00`) | 36096(`0x8D00`) |
| DP | 0 | 0 |
| PF | 142(`0x8E`) | 141(`0x8D`) |
| PS | 받는 주소(DA) | 받는 주소(DA) |
| 기본 우선순위 | 4 | 4 |
| 데이터 길이 | 가변, 8바이트 이상 | 가변, 8바이트 이상 |
| 보내는 때 | 필요할 때 | 필요할 때 |

기본 우선순위로 보낸 프레임의 CAN ID는 SCM이 보내면 `108E`, SCC가 보내면 `108D`로 시작한다. 그 뒤로 받는 주소와 보낸 주소가 두 자리씩 온다. 우선순위를 4로 둔 것은 더 급한 메시지를 방해하지 않기 위해서다(B.1). 이를테면 SC가 자동으로 움직이는 기능을 운전자가 VT의 보조 입력으로 덮어쓰려 할 때가 있다.

PGN이 둘뿐이라 어느 메시지인지는 데이터의 Byte 1, 곧 message code로 가린다. 요청과 응답은 같은 code를 쓰므로 둘은 PGN으로 구별한다.

| message code | 하는 일 | 바이트 배치 |
|---|---|---|
| `0x01`~`0x07` | SCD 올리기, 활성화, 저장, 지우기 | 부속서 D |
| `0x30`~`0x35` | 기록과 재생 | 부속서 E |
| `0x90`, `0x91` | SCM의 능력과 메모리 묻기 | 부속서 C |
| `0x95`, `0x96` | SCM과 SCC의 상태 알리기 | 부속서 F |

어느 메시지든 예약된 바이트는 `0xFF`로, 예약된 비트는 0으로 채워 보낸다. 뒤에 나오는 표에서 "예약"이라고만 적은 칸은 모두 이 규칙을 따른다.

## SCM의 능력을 묻는 메시지 (부속서 C)

SCC는 SCD를 올리기 전에 SCM이 어떤 그림과 글자를 보여 줄 수 있는지, SCD를 받을 메모리가 있는지 알아야 한다. 이것을 묻는 것이 technical data 메시지다. 요청은 SCC가 보내고, SCM은 요청마다 답해야 한다.

### SCMasterCapabilityRequest (C.2)

active SCM의 능력을 묻는 8바이트 메시지다. SCC가 지원하는 표준 버전도 함께 담아, SCM이 서로 맞는지 확인할 수 있게 한다.

| 바이트 | 내용 |
|---|---|
| 1 | `0x90` |
| 2 | SCC가 지원하는 SC 표준의 버전 |
| 3~8 | 예약 |

버전은 `0x00`이 DIS, `0x01`이 FDIS, `0x02`가 IS이고 `0x03`~`0xFF`는 예약이다. SCD basic object의 SC Version(A.3)과 같은 값이다.

### SCMasterCapabilityResponse (C.3)

앞의 요청에 답하는 10바이트 메시지이며, 8바이트를 넘으므로 TP로 보내야 한다. SCC는 이 값을 보고 올릴 SCD를 조정하고, SCCOP의 그림 크기와 글꼴을 SCM의 화면에 맞춘다.

| 바이트 | 내용 |
|---|---|
| 1 | `0x90` |
| 2 | SCM이 지원하는 SC 표준의 버전 |
| 3 | 그림의 가로 픽셀 수, 32 이상 |
| 4 | 그림의 세로 픽셀 수, 32 이상 |
| 5~6 | 이름(designator)에서 보여 줄 수 있는 글자 수, 32 이상 |
| 7 | 글꼴의 색(Font colour) |
| 8 | 글꼴의 크기(Font size) |
| 9 | 글꼴의 종류(Font type) |
| 10 | 글꼴의 모양(Font style) |

그림의 크기(Byte 3과 4)로는 쓰고 있는 VT의 소프트 키 크기를 알려야 한다. 그러면 SCC가 SCCOP의 그림을 다시 쓰기 쉬워진다. Byte 7~10의 값은 VT의 Font Attributes 오브젝트에 쓰는 것과 같다([Part 6 정리](/study/isobus/appendix-iso-part06-objects-2)의 B.14.2).

### SCMasterMemoryRequest, SCMasterMemoryResponse (C.4, C.5)

SCD를 넣을 휘발성 메모리가 있는지 묻고 답하는 8바이트 메시지다. 요청의 Byte 1은 `0x91`이고, Byte 2~5에는 SCD의 바이트 수를 적는다. Byte 6~8은 예약이다. 응답도 Byte 1이 `0x91`이며, Byte 2에 다음 값을 적고 Byte 3~8은 예약이다.

| Byte 2 | 휘발성 메모리 |
|---|---|
| `0x00` | 충분할 수 있음 |
| `0x01` | 모자람 |
| `0x02`~`0xFF` | 예약 |

`0x00`이 충분하다는 보장은 아니다. 오브젝트를 저장하는 데 따로 드는 메모리가 있어서 정말 충분한지 미리 알 수 없기 때문이다. `0x01`을 받은 SCC는 SCD를 올려서도, 로드 명령(D.14)을 보내서도 안 된다.

## SCD를 다루는 메시지 (부속서 D)

시스템을 구성할 때 SCD를 올리고, 활성화하고, 저장하고, 지우는 메시지다. 요청은 SCC가, 응답은 active SCM이 보낸다.

| message code | 하는 일 | 절 |
|---|---|---|
| `0x01` | 저장된 SCD의 버전 묻기 | D.2, D.3 |
| `0x02` | 저장된 SCD의 기계 구성 묻기 | D.4, D.5 |
| `0x03` | SCD 올리기 | D.6, D.7 |
| `0x04` | SCD 활성화 | D.8, D.9 |
| `0x05` | SCD 지우기 | D.10, D.11 |
| `0x06` | SCD 저장 | D.12, D.13 |
| `0x07` | 저장된 SCD 불러오기 | D.14, D.15 |

이 응답들에는 타임아웃이 정해져 있지 않다(D.1). SCM이 메모리를 다루는 데 걸리는 시간이 SCD의 크기 같은 조건에 크게 좌우되기 때문이다. 그래서 SCC는 응답이 너무 늦는지 따질 때 SCMasterStatus의 busy flag(F.2)를 함께 보아야 한다.

SCD를 저장했다가 되살리는 기능은 SCM이 제공해도 되는 선택이다. 저장 영역을 어떻게 꾸밀지도 SCM이 정한다. 다만 제공한다면 저장과 복원은 모든 오브젝트 정의를 포함하며, 저장한 SCD가 어느 SCC의 것인지 하나로 가리는 방법이 SCM 안에 있어야 한다. 비휘발성 메모리에는 SCC마다 SCD를 하나만 저장할 수 있다.

일곱 요청 가운데 다섯은 message code 말고 담을 것이 없어서 Byte 2~8이 모두 예약인 8바이트 메시지다. SCD를 싣는 SCDTransfer와 지울 곳을 적는 SCDDeleteCommand만 다르다. 응답은 모두 Byte 2에 error code를 담는다. `0x00`은 오류가 없다는 뜻이고 `0xFF`는 따로 정하지 않은 오류다. 아래에는 그 사이의 값만 적었고, 적지 않은 값은 예약이다.

### 저장된 SCD의 버전 묻기 (D.2, D.3)

SCC는 켜질 때 SCDVersionRequest(`0x01`)로 active SCM에 자기 SCD가 저장되어 있는지, 있다면 버전이 맞는지 확인한다. 저장된 것이 있으면 SCDVersionResponse에 SCD Version Label이 통째로 실려 온다.

| 바이트 | SCDVersionResponse의 내용 |
|---|---|
| 1 | `0x01` |
| 2 | error code, `0x01`이면 맞는 SCD가 없음 |
| 3, Bit 6~1 | 레이블의 글자 수, 오류면 0 |
| 3, Bit 8~7 | 예약 |
| 4~n | 레이블, 오류면 Byte 4~8이 모두 `0xFF` |

레이블의 길이에 따라 TP가 필요할 수 있다. 오류일 때는 레이블이 없으므로 8바이트로 보낸다. 글자 수를 적는 칸이 6비트라서 63자까지만 알릴 수 있다.

### 저장된 SCD의 기계 구성 묻기 (D.4, D.5)

버전이 맞아도 기계에 달린 옵션이 바뀌었을 수 있다. 그래서 SCC는 SCDConfigurationLabelRequest(`0x02`)로 저장된 SCD의 구성이 지금의 기계와 맞는지 확인한다. SCDConfigurationLabelResponse의 바이트 배치는 Byte 1이 `0x02`이고 레이블이 SCD Configuration Label인 것만 빼고 SCDVersionResponse와 같다.

### SCD 올리기 (D.6, D.7)

SCDTransfer는 Byte 1의 `0x03` 뒤에 SCD를 이어 붙인 메시지다. TP로 보내야 하고, 데이터가 1785바이트를 넘으면 ETP를 써야 한다. 이 길이에는 message code도 들어가므로 TP로 보낼 수 있는 SCD는 1784바이트까지다. SCD의 오브젝트를 어떤 순서로 이어 붙이는지는 표준이 정하지 않는다.

TP에도 자체 확인과 오류 처리가 있지만, SCM은 SCD를 제대로 받았는지 SCDTransferResponse(`0x03`)로 따로 알려야 한다. error code `0x01`은 전송하다가 오류가 났다는 뜻이고, Byte 3~8은 예약이다. 오류가 없어야 SCM이 그 SCD를 계속 쓸 수 있다.

### SCD 활성화 (D.8, D.9)

올리거나 불러온 SCD는 아직 쓸 수 없다. SCDTransferResponse(D.7)에 오류가 없거나 로드(D.14)에 성공했으면, SCC는 SCDActivationCommand(`0x04`)를 보내 SCD를 활성화해야 한다. SCM은 이때부터 SCD를 파싱하고, 파싱하는 동안 SCMasterStatus의 busy flag를 켜 두어야 한다. 다 읽고 나면 SCDActivationResponse(`0x04`)로 SCD가 온전한지 답해야 한다.

| error code | 발견한 문제 |
|---|---|
| `0x01` | 알 수 없는 object type |
| `0x02` | basic object가 없음 |
| `0x03` | 가리킨 function object가 없음 |
| `0x04` | 가리킨 state object가 없음 |
| `0x05` | Object ID가 겹침 |
| `0x06` | Function ID가 겹침 |
| `0x07` | State ID가 겹침 |
| `0x08` | designator 문자열의 길이가 0 |
| `0x09` | SCD Version Label의 길이가 0이거나 63바이트 초과 |
| `0x0A` | SCD Version Label에 쓸 수 없는 문자가 있음(A.3) |
| `0x0B` | SCD Configuration Label의 길이가 0이거나 63바이트 초과 |
| `0x0C` | SCC의 SC 표준 버전을 SCM이 지원하지 않음 |

error code가 0이 아니면 그 SCD는 시스템에서 쓸 수 없다. 응답의 Byte 3~4에는 가장 먼저 찾은 문제 오브젝트의 Object ID를 적고, 오류가 없으면 `0xFFFF`를 적는다. Byte 5~8은 예약이다.

### SCD 지우기 (D.10, D.11)

SCC가 SCM의 메모리에 있는 자기 SCD를 지울 때는 SCDDeleteCommand(`0x05`)를 보낸다. Byte 2가 `0x00`이면 휘발성 메모리의 것을, `0x01`이면 비휘발성 메모리의 것을 지운다. Byte 2의 다른 값과 Byte 3~8은 예약이다. SCM의 메모리가 모자라 연결이 취소되면서 일부만 올라간 SCD를 치울 때도 쓸 수 있다.

SCM은 다 지운 뒤 SCDDeleteResponse(`0x05`)로 답한다. error code `0x01`은 그런 SCD가 없다는 뜻이고, Byte 3~8은 예약이다.

### SCD 저장 (D.12, D.13)

SCD의 활성화와 파싱에 성공했으면 SCC는 SCDStoreCommand(`0x06`)로 그것을 비휘발성 메모리에 저장하게 할 수 있다. SCM은 NAME Mask(A.3)로 어느 SCC의 것인지 가려 SCC마다 하나만 저장되게 해야 한다. 예전 버전은 새것으로 덮어쓴다.

저장을 마치면 SCM이 SCDStoreCommandResponse(`0x06`)로 답한다. error code `0x01`은 SCD의 파싱이 아직 끝나지 않았다는 뜻이고, `0x02`는 비휘발성 메모리가 모자란다는 뜻이다. Byte 3~8은 예약이다. 저장하지 못했어도 휘발성 메모리에 있는 SCD는 계속 쓸 수 있다. 다만 다음에 켤 때 다시 올려야 한다.

### 저장된 SCD 불러오기 (D.14, D.15)

SCDLoadCommand(`0x07`)는 비휘발성 메모리에 저장된 SCD를 휘발성 메모리로 불러오라는 명령이다(4.4.2.2). SCM은 불러온 뒤 SCDLoadResponse(`0x07`)로 답하며, 불러오지 못했으면 error code로 까닭을 알린다. Byte 3~8은 예약이다.

| error code | 불러오지 못한 까닭 |
|---|---|
| `0x01` | SCD를 찾지 못함 |
| `0x02` | 파일 시스템 오류나 SCD 데이터의 손상 |
| `0x03` | 휘발성 메모리가 모자람 |

## 기록과 재생의 메시지 (부속서 E)

### 되풀이와 타임아웃 (E.1)

기록하고 재생할 때 쓰는 메시지다. 명령이나 요청에는 반드시 상대의 응답이 따른다. 전용 응답 메시지가 있기도 하고, 부속서 F의 상태 메시지가 응답을 대신하기도 한다.

명령이나 요청을 보낸 CF는 응답이 올 때까지 1초에 5번까지 되풀이해야 한다. 되풀이하는 사이에는 적어도 100 ms를 두어야 하고, 적어도 1.6 s를 기다린 뒤에야 응답이 없다고 볼 수 있다. 기록과 재생의 절차(4.4.5.2, 4.4.7)는 되풀이하는 간격을 이와 다르게 100 ms로 적었는데, 이 차이는 맨 끝의 "표준 안에서 엇갈리는 곳"에 정리했다.

여섯 가지 message code로 하는 일은 다음과 같다.

| message code | 하는 일 | 보내는 쪽 |
|---|---|---|
| `0x30` | enable, disable 명령 | SCM |
| `0x31` | 재생 중단 | SCC, 모두에게 |
| `0x32` | 기능을 움직였다는 알림 | SCC, 응답은 SCM |
| `0x33` | 실행 명령 | SCM |
| `0x34` | 실행 결과 알림 | SCC, 확인은 SCM |
| `0x35` | 고장 난 기능 묻기 | SCM, 응답은 SCC |

고장 난 기능을 알리는 응답(E.10)만 길이가 달라지고 나머지는 모두 8바이트다.

### SCStateCommand (E.2)

active SCM이 SCC를 enabled나 disabled로 바꾸는 명령이다. 시스템을 구성할 때, 기록하기 전에, 또는 새 시퀀스를 활성화한 뒤에 거기에 참여하는 SCC만 enabled로 남겨 두는 데 쓴다. 시스템 구성이 단순해지고 버스 부하도 줄어들기 때문이다. SCC의 상태는 active SCM이나 SCC 자신만 바꿀 수 있다. SCC가 스스로 바꾸는 것은 운전자가 그 장치의 화면에서 끄는 경우 등이다.

| 바이트 | 내용 |
|---|---|
| 1 | `0x30` |
| 2 | 바꿀 상태, `0x00` Disabled, `0x01` Enabled |
| 3 | 예약 |
| 4 | 사유 |
| 5~8 | 예약 |

Byte 2의 나머지 값은 예약이다. Byte 3을 비운 것은 error code가 오는 자리를 모든 메시지에서 맞추기 위해서다. 바꾸는 사유는 다음 가운데 하나로 적는다.

| Byte 4 | 사유 |
|---|---|
| `0x00` | 예약 |
| `0x01` | 운전자의 명령 |
| `0x02` | 고른 시퀀스에 들어 있지 않은 SCC |
| `0x03` | 고른 시퀀스에 들어 있는 SCC |
| `0x04`~`0xFE` | 예약 |
| `0xFF` | 특별한 사유 없음 |

바뀐 상태는 SCClientStatus(F.3)에 나타나므로 전용 응답 메시지는 없다.

### SCClientAbort (E.3)

재생을 당장 끝내야 하는 오류를 SCC가 모두에게 알리는 메시지다. enabled SCC만 보낼 수 있고, 그것도 재생하는 동안에만 된다. SCC가 쓰는 PGN 36096에 받는 주소를 255로 적는다.

이것을 받은 active SCM과 모든 enabled SCC는 SC 처리를 바로 멈춰야 하고, active SCM은 SCMasterStatus에 Abort를 실어 답해야 한다. SCC들은 safe state로 들어가 운전자의 지시를 기다려도 된다. 그동안에도 두 상태 메시지는 계속 보낸다.

이렇게 멈춘 재생은 운전자가 active SCM에 따로 확인해 주지 않으면 다시 시작할 수 없다. SCM은 그 확인을 받을 수단을 마련해 두어야 한다.

| 바이트 | 내용 |
|---|---|
| 1 | `0x31` |
| 2~3 | 예약 |
| 4 | error code |
| 5~8 | 예약 |

Byte 2~3도 다른 메시지와 sequence number, error code의 자리를 맞추려고 비워 두었다. error code의 값은 다음과 같다.

| error code | 재생을 멈춰야 하는 까닭 |
|---|---|
| `0x00` | 예약 |
| `0x01` | 상태 메시지의 타임아웃 |
| `0x02` | 운전자의 조작 |
| `0x03` | 기능을 실행하다 생긴 오류 |
| `0x04`~`0xFE` | 예약 |
| `0xFF` | 그 밖의 오류 |

### 기능을 움직이는 다섯 메시지의 배치 (E.4~E.8)

기록할 때 기능이 움직였다고 알리는 메시지, 재생할 때 기능을 움직이라고 시키는 메시지, 그리고 이들에 대한 응답은 Byte 1~3의 뜻이 같다. Byte 1이 message code, Byte 2가 Function ID이고, Byte 3에는 값 두 개가 함께 들어간다. 아래 여섯 비트(Bit 6~1)가 State ID이고, 위 두 비트(Bit 8~7)가 실행이 어디까지 왔는지 나타내는 function execution state다.

| Bit 8~7 | function execution state |
|---|---|
| `00` | 시작과 동시에 완료 |
| `01` | 시작 |
| `10` | 완료 |
| `11` | 실행 중 오류, 또는 재생 중 운전자의 조작 |

State ID가 2인 동작을 시작했다고 알린다면 이 바이트는 `0100 0010`, 곧 `0x42`가 된다. 같은 동작을 완료했을 때는 `0x82`다. state object가 하나도 없는 기능이라면 State ID 자리에 무엇을 넣을지 표준에 적혀 있지 않다.

Byte 4부터는 메시지마다 다르다. error code가 있는 메시지에서는 error code가 Byte 4를 차지하고 TAN이 Byte 5로 밀린다.

| 메시지 | Byte 4 | Byte 5~8 |
|---|---|---|
| SCExecutionIndication (E.4) | TAN | function value |
| SCExecutionIndicationResponse (E.5) | error code | TAN, 나머지 예약 |
| SCMasterExecutionCommand (E.6) | TAN | function value |
| SCClientExecutionStatus (E.7) | error code | TAN, 나머지 예약 |
| SCClientExecutionAcknowledgement (E.8) | TAN | 예약 |

### SCExecutionIndication (E.4)

기록하거나 재생하는 동안 기능이 움직였다는 것을 SCC가 SCM에 알리는 메시지(`0x32`)다. enabled SCC만 보낼 수 있다. 기록할 때는 운전자의 조작을 받아 적게 하려고(4.4.5.2), 재생할 때는 운전자가 끼어들었다는 것을 알리려고(4.4.7.2) 보낸다.

function value에는 시작만 알릴 때(`01`) `0xFFFFFFFF`를 넣고, 완료를 알릴 때(`10`) 실제 값을 넣는다. 시작과 동시에 완료된 `00`과 오류인 `11`에 무엇을 넣을지는 분명히 적혀 있지 않다. `00`은 완료도 함께 알리는 값이므로 실제 값을 넣는다고 보는 것이 자연스럽다(추론).

### SCExecutionIndicationResponse (E.5)

SCExecutionIndication을 받을 때마다 active SCM이 그 SCC에 돌려주는 응답(`0x32`)이다. Function ID, State ID, function execution state, TAN은 받은 그대로 적어야 한다. error code가 `0x00`이 아니면 그 client command를 시퀀스에 저장하지 못했다는 뜻이다.

| error code | 뜻 |
|---|---|
| `0x00` | 오류 없음, 시퀀스에 저장함 |
| `0x01` | 정의되지 않은 Function ID |
| `0x02` | 정의되지 않은 State ID |
| `0x03` | function execution state가 맞지 않음 |
| `0x04` | SCM의 메모리가 모자람 |
| `0x05` | 재생은 계속하지만 이 기능에는 더 명령하지 않음 |
| `0x06` | 운전자의 조작 때문에 재생을 멈춤 |
| `0x07`~`0xFE` | 예약 |
| `0xFF` | 그 밖의 오류 |

`0x05`와 `0x06`은 재생하는 동안 function execution state가 `11`인 알림, 곧 운전자가 끼어들었다는 알림에 답할 때만 쓴다. 끼어든 것을 무시하고 재생을 계속할 때 쓸 값은 따로 없다.

### SCMasterExecutionCommand (E.6)

재생하다가 시간이나 거리 같은 trigger 조건이 맞으면 SCM이 그 기능을 가진 SCC에 직접 보내는 실행 명령(`0x33`)이다. Function ID, State ID, function value에는 기록할 때 저장한 값을 넣는다. Byte 3의 위 두 비트(Bit 8~7)는 여기서는 예약이다. SCC는 그 기능을 실행하고, 시작과 완료를 SCClientExecutionStatus(E.7)로 확인해 주어야 한다.

### SCClientExecutionStatus (E.7)

SCMasterExecutionCommand를 받을 때마다 SCC가 SCM에 돌려주는 응답(`0x34`)이다. 명령을 받았다는 것과 실행이 어디까지 왔는지를 알린다. TAN은 명령에서 받은 것과 같아야 한다. 여기서 `11`은 실행 중 오류만 뜻한다.

| error code | 뜻 |
|---|---|
| `0x00` | 오류 없음 |
| `0x01` | 기능에 오류가 있음 |
| `0x02` | 운전자의 조작 |
| `0x03` | SCC의 조건 때문에 실행할 수 없음 |
| `0x04`~`0xFE` | 예약 |
| `0xFF` | 그 밖의 오류 |

### SCClientExecutionAcknowledgement (E.8)

SCM이 SCClientExecutionStatus를 받았다고 확인해 주는 메시지(`0x34`)다. TAN은 확인할 메시지에서 받은 것과 같아야 한다. Byte 3의 function execution state도 받은 값을 그대로 적으며, 여기서는 그 상태를 확인했다는 뜻이 된다.

명령, 응답, 확인이 실제로 어떻게 오가는지 그리면 다음과 같다. Function ID가 `0x05`인 3점 히치를 올리는(State ID 2) 스텝이고, function value는 7500이다.

![히치를 올리는 스텝 하나에서 SCM과 SCC가 주고받는 메시지 여섯 개와 그 바이트](/images/study-isobus/54-playback-step-light.png)
![히치를 올리는 스텝 하나에서 SCM과 SCC가 주고받는 메시지 여섯 개와 그 바이트](/images/study-isobus/54-playback-step-dark.png)

TAN `12`가 SCC의 응답에서는 Byte 5에, SCM이 보낸 명령과 확인에서는 Byte 4에 있다. Byte 3은 시작을 알릴 때 `42`, 완료를 알릴 때 `82`로 바뀐다. 한 바이트씩 읽는 과정은 [54장](/study/isobus/54-sequence-control-details)에 있다.

### SCClientFunctionErrorRequest (E.9)

SCClientStatus에는 쓸 수 없는 기능이 있다는 것까지만 나온다. 어느 기능이 왜 그런지 알려면 SCM이 이 메시지(`0x35`)로 그 SCC에 물어야 한다. Byte 2~8은 예약이고, SCC는 SCClientFunctionErrorResponse로 답해야 한다.

### SCClientFunctionErrorResponse (E.10)

앞의 요청에 SCC가 답하는 메시지다. 고장 난 기능마다 2바이트짜리 오류 구조를 하나씩 담아야 한다.

| 바이트 | 내용 |
|---|---|
| 1 | `0x35` |
| 2 | 오류 구조의 개수, 0~255 |
| 3~n | 오류 구조, 하나에 2바이트 |

오류 구조가 3개보다 적으면 남는 자리를 `0xFF`로 채워 8바이트를 맞춰야 한다. 하나도 없으면 Byte 3~8이 모두 `0xFF`가 된다. 3개면 8바이트가 꼭 차고, 4개부터는 TP로 보낸다.

오류 구조의 첫 바이트는 고장 난 기능의 Function ID다. 둘째 바이트에는 오류의 상태와, 운전자의 확인이 필요한지가 함께 들어간다.

| 둘째 바이트 | 내용 |
|---|---|
| Bit 4~1 | 오류 상태 |
| Bit 7~5 | 예약 |
| Bit 8 | 1이면 운전자의 확인이 필요 |

오류 상태는 다음 값으로 적는다.

| Bit 4~1 | 오류 상태 |
|---|---|
| `0x0` | 예약 |
| `0x1` | 한 번 생긴 오류 |
| `0x2` | 계속되는 오류 |
| `0x3` | 기능이 잠겨 있음 |
| `0x4` | 운전자가 SCC에서 꺼 둔 기능 |
| `0x5`~`0xE` | 예약 |
| `0xF` | 그 밖의 오류 |

오류가 없는 기능은 보고하지 않으므로 `0x0`은 쓸 일이 없다. 기능이 잠겨 있고(`0x3`) 운전자의 확인도 필요하다면(Bit 8이 1) 둘째 바이트는 `1000 0011`, 곧 `0x83`이 된다.

기능이 고장 나거나 쓸 수 없게 되면 보통은 SCC가 스스로 운전자에게 알린다. 하지만 자기 화면이 없는 SCC도 있고, 다른 까닭으로 직접 알리지 못할 수도 있다. 그럴 때 Bit 8을 1로 두면 SCM에게 대신 알려 달라는 부탁이 된다. SCM은 이 비트가 켜진 오류 구조를 받으면 바로 운전자에게 알려야 하고, 이때 SCD에 있는 기능의 이름이나 그림을 써도 된다.

SCC는 이 응답을 보내면서 SCClientStatus의 ClientFunctionErrorState를 `0x01`로 되돌려야 한다. 기능의 상태가 다시 바뀔 때까지 그 값을 유지한다.

## 상태 메시지 (부속서 F)

SCM과 SCC는 상태 메시지로 서로가 어떤 상태인지 안다(F.1). 두 메시지 모두 8바이트이고, 보낸 쪽의 상태가 Byte 2~5에 들어 있으며, Byte 6~8은 예약이다.

Byte 2~5 가운데 하나라도 바뀌면 바로 보내고, 바뀌지 않아도 정해진 주기로 되풀이한다. 다만 어느 때든 메시지 사이에 적어도 100 ms를 두어야 한다. 주기와 타임아웃은 sequence state에 따라 둘로 나뉘며, 받는 쪽은 타임아웃 동안 메시지가 오지 않으면 끊긴 것으로 보아야 한다.

| sequence state | 보내는 주기 | 타임아웃 |
|---|---|---|
| Ready | 1초에 1번 | 3 s |
| Recording, Recording Completion, Play Back, Abort | 1초에 5번 | 600 ms |

기계가 움직이고 있을 때 끊긴 것을 더 빨리 알아채도록 주기와 타임아웃을 함께 줄인 것으로 보인다(추론). SCC에는 Recording Completion이 없으므로 SCClientStatus에서는 그 칸을 빼고 읽는다. disabled SCC도 1초에 1번 보내는데, 이때 SCM이 적용할 타임아웃은 적혀 있지 않다.

### SCMasterStatus (F.2)

active SCM이 모든 CF에 자기 상태를 알리는 메시지다. PGN 36352에 받는 주소를 255로 적어 보낸다.

| 바이트 | 내용 |
|---|---|
| 1 | `0x95` |
| 2 | SCM의 상태 |
| 3 | sequence number |
| 4 | sequence state |
| 5, Bit 1 | 1이면 비휘발성 메모리를 쓰는 중 |
| 5, Bit 2 | 1이면 SCD를 파싱하는 중 |
| 5, Bit 8~3 | 예약 |
| 6~8 | 예약 |

Byte 2는 `0x00`이 Inactive, `0x01`이 Active, `0x02`가 Initialization이고 나머지는 예약이다. Byte 3에는 고른 시퀀스의 번호를 `0x00`~`0x31`로 적는다. 16진수라서 10진수로는 0~49, 모두 50가지다. SCM이 Inactive이거나 sequence state가 Ready이면 `0xFF`를 적고, `0x32`~`0xFE`는 예약이다. Byte 4의 값은 다음과 같다.

| Byte 4 | sequence state |
|---|---|
| `0x00` | 예약 |
| `0x01` | Ready |
| `0x02` | Recording |
| `0x03` | Recording completion |
| `0x04` | Play back |
| `0x05` | Abort |
| `0x06`~`0xFE` | 예약 |
| `0xFF` | SCM이 Inactive일 때 |

Byte 5의 Bit 1과 Bit 2가 busy flag다. SCM은 이것으로 요청에 대한 응답이 늦어질 수 있다고 알리고, SCC는 둘 가운데 하나라도 켜져 있는 동안 SCM의 응답을 기다리며 재던 타임아웃을 멈춰야 한다. 덕분에 SCM이 큰 SCD를 파싱하느라 응답이 늦어도 SCC가 무응답으로 여기지 않는다.

inactive SCM은 이 메시지를 두 번만 보내야 한다. 켜진 직후에 Initialization을 실어 한 번, 운전자의 입력으로 상태가 바뀐 직후에 Inactive를 실어 한 번이다. 다른 SCM이 active라고 알리고 있는 동안 inactive SCM은 자기 상태가 바뀌지 않게 해야 한다. active SCM도 기록이나 재생이 진행되는 동안에는 자기 상태가 바뀌지 않게 해야 한다.

### SCClientStatus (F.3)

SC를 지원하는 모든 SCC가 네트워크에 active SCM이 있는 동안 그 SCM에 보내는 메시지다. SCC는 켜진 직후에 Initialization을 한 번 알려야 한다. 그래야 SCC가 아주 짧은 사이에 재시작했어도 SCM이 바로 알아챈다.

| 바이트 | 내용 |
|---|---|
| 1 | `0x96` |
| 2 | SCC의 상태 |
| 3 | sequence number |
| 4 | sequence state |
| 5 | ClientFunctionErrorState |
| 6~8 | 예약 |

Byte 2는 `0x00`이 Disabled, `0x01`이 Enabled, `0x02`가 Initialization이고 나머지는 예약이다. Byte 3에는 SCC가 지금 SCExecutionIndication을 보내고 있거나 SCMasterExecutionCommand를 실행하고 있는 시퀀스의 번호를 적어야 한다. 범위는 SCMasterStatus와 같고, disabled이거나 sequence state가 Ready이면 `0xFF`를 적는다. 이 번호는 진단에만 쓴다.

Byte 4의 값도 SCMasterStatus와 같지만 두 가지가 다르다. SCC에는 Recording completion이 없어서 `0x03`이 예약이고, `0xFF`는 disabled이거나 Initialization일 때 적는다.

Byte 5의 ClientFunctionErrorState는 시퀀스에 쓸 수 없는 기능이 있는지, 마지막으로 자세히 보고한 뒤에 오류 상태가 바뀐 기능이 있는지를 언제나 나타내야 한다. SCM은 이 값을 보고 E.9로 자세히 물을지 정한다.

| Byte 5 | 뜻 |
|---|---|
| `0x00` | 오류 없음 |
| `0x01` | 마지막 보고 뒤로 오류 상태가 바뀌지 않음 |
| `0x02` | 바뀐 기능이 있지만 SCM이 나설 필요는 없음 |
| `0x03` | 운전자의 확인이 필요한 기능의 상태가 바뀜 |
| `0x04`~`0xFE` | 예약 |
| `0xFF` | disabled일 때 |

`0x02`는 수동으로 쓸 때처럼 SCC가 스스로 경고하거나, 그다지 중요하지 않은 기능이 고장 났을 때 쓴다. `0x03`은 `0x02`보다 우선한다. 그래서 `0x03`을 알린 뒤에 `0x02`에 해당하는 고장이 새로 생겨도 `0x03`을 그대로 둔다.

이 메시지에 active SCM의 NACK이 오면 SCM이 이 SCC와 맞물려 있지 않다는 표시다. SCC는 SCM과의 연결을 다시 맺어야 한다.

## 표준 안에서 엇갈리는 곳

표준을 그대로 따르려 해도 두 곳의 내용이 달라 하나를 골라야 하는 자리가 있다. 다른 제조사의 장치와 연결할 때 어긋나기 쉬운 것부터 적었다.

### 되풀이하는 간격 (E.1과 4.4.5.2, 4.4.7)

E.1은 명령과 요청을 1초에 5번까지, 사이를 적어도 100 ms 두고 되풀이하라고 한다. 그런데 기록과 재생의 절차는 SCExecutionIndication, SCMasterExecutionCommand, SCClientExecutionStatus를 100 ms마다 되풀이하라고 한다. 100 ms마다면 1초에 10번이 되어 앞의 한도를 넘는다. 둘의 관계는 표준에 적혀 있지 않다. 받는 쪽은 어느 간격으로 와도 받아들이게 만드는 편이 안전하다(추론).

### 되풀이를 멈추는 타임아웃 (4.4.5.2와 4.4.7.2)

SCC가 SCExecutionIndication을 되풀이하다 멈추는 타임아웃을, 기록 절차는 F.2의 것으로 적었고 재생 절차는 E.1의 것으로 적었다. 앞의 것은 SCMasterStatus가 끊긴 시간(기록 중에는 600 ms)이고, 뒤의 것은 응답이 없는 시간(적어도 1.6 s)이라 서로 다르다. 둘을 함께 적용하면 어긋나지 않는다(추론). SCMasterStatus가 끊기면 SCC는 어차피 Disabled가 되고(SCC_D), E.1은 부속서 E의 모든 명령에 걸리는 규칙이기 때문이다.

기록을 취소해야 하는 메시지 타임아웃은 부속서 B에서 찾으라고 되어 있는데, 부속서 B에는 타임아웃이 없다. 재생 절차가 같은 자리에서 가리키는 F.3과, 명령에 걸리는 E.1을 보면 된다(추론).

### 레이블의 길이 (A.3과 D.3, D.5, D.9)

SCD의 정의는 두 레이블을 64바이트까지 허용한다. 하지만 레이블의 글자 수를 알리는 칸(D.3, D.5)은 6비트라 63까지만 적을 수 있고, SCD를 활성화할 때의 검사(D.9)도 63바이트를 넘으면 오류로 본다. 레이블을 63자까지만 쓰면 어느 쪽으로 읽어도 맞는다.

### 검증에 쓸 NAME (4.4.5.1과 4.4.6)

시퀀스에 저장할 것을 적은 목록에는 SCC의 NAME만 있다. 그런데 검증할 때는 Working Set Master의 NAME도 시퀀스에 저장된 것과 견주라고 한다. SCD의 SCCWS Master NAME까지 시퀀스에 함께 저장해 두어야 이 검증을 할 수 있다(추론).

### 메시지에 없는 sequence number (4.4.7.1, 4.4.7.3과 E.3, E.7)

재생 절차는 SCC가 SCClientExecutionStatus에 sequence number도 담아 답한다고 하고, 중단 절차의 흐름도에는 SCClientAbort에도 sequence number가 있다. 하지만 두 메시지의 바이트 배치에는 그 칸이 없다. 명령인 SCMasterExecutionCommand에도 없다. 이 페이지는 부속서 E의 바이트 배치를 따랐다. SCC가 어느 시퀀스를 실행하는지는 SCClientStatus의 Byte 3에서 알 수 있다.

### 재생 전에 Ready여야 하는 SCC (4.4.7.1)

본문은 고른 시퀀스에 든 모든 SCC가 Ready여야 한다고 하고, 같은 절의 흐름도는 모든 enabled SCC가 Ready나 Play Back이어야 한다고 적었다. Play Back까지 허용한 것은 앞 재생이 끝나기 전에 다음 재생을 시작하는 경우로 볼 수 있다. 재생하기 전에 참여하지 않는 SCC를 모두 disable해 두면(4.4.3) 어느 쪽으로 읽어도 대상이 같아진다(추론).

### 선택 표시가 서로 다른 조건 (4.4.1.1, 4.4.1.2)

상태 그림과 조건 목록에서 선택 표시(`*`)가 다른 조건이 둘 있다. SCM_R은 목록에만, SCC_E는 그림에만 표시가 있다. 본문에 비추면 둘의 성격이 갈린다. SCC의 메시지가 끊기거나 SCC가 갑자기 disabled로 돌아갔을 때 재생을 멈추는 것(SCM_R)은 4.4.7.2와 4.5.2가 요구하므로 선택으로 보면 안 된다. 운전자가 SCC를 빼는 수단(SCC_E)은 4.4.4가 허용이라고 적었으니 선택이 맞다.

### SCCOP를 올리는 때 (4.4.2.2)

절차를 설명한 글에서는 SCC가 SCM의 능력을 확인한 뒤에 SCCOP를 올린다. 같은 절의 흐름도에서는 운전자가 SCM을 고르기도 전에 올린다. 미리 올려 두었더라도 SCM의 능력을 확인한 다음 맞지 않는 오브젝트를 고치면 두 순서에 모두 맞는다(추론).

### 포인터를 채우는 명령 (4.2.1과 4.4.2)

4.2.1은 External Object Pointer마다 Change Attribute 명령이 보통 두 번 필요하다고 하는데, 초기화 흐름도는 Change Numeric Value 명령 하나로 그렸다. ISO 11783-6은 이 오브젝트에 두 명령을 모두 허용하며, 어느 쪽을 써도 결과는 같다. Change Attribute로는 External Reference NAME의 ID(속성 2)와 보여 줄 오브젝트의 ID(속성 3)를 하나씩 바꾼다. Change Numeric Value는 두 ID를 Byte 5~6과 Byte 7~8에 함께 실어 한 번에 바꾼다([Part 6 정리](/study/isobus/appendix-iso-part06-commands)의 F.22).

### Recording Completion 때 SCC가 보내는 주기 (F.3)

F.3의 설명은 Recording Completion에서도 SCClientStatus를 1초에 5번 보낸다고 하는데, 같은 절에 정리된 주기는 Byte 4가 Recording, Play Back, Abort일 때만 5번이다. 둘은 자기 실행을 먼저 끝내고 Ready를 싣는 SCC에서 갈린다. 이 페이지는 Byte 4의 값으로 정하는 뒤의 것을 따랐다. Ready의 타임아웃이 3 s이므로 1초에 1번만 보내도 끊긴 것으로 보이지 않는다.

### 켜진 직후에 싣는 값 (F.2, F.3)

Initialization을 알리는 메시지에서 일부 칸의 값이 정해져 있지 않다. SCMasterStatus의 Byte 3과 4, SCClientStatus의 Byte 3과 5가 그렇다. SCClientStatus의 Byte 4가 이때 `0xFF`로 정해져 있으니 나머지도 `0xFF`로 두는 것이 자연스럽다(추론).

### 이름과 표기

- 비트를 세는 방법이 둘이다. SCD의 Bitmask(A.1.2)는 0부터, 부속서 D~F의 메시지는 1부터 센다. 이 페이지도 그대로 따랐다.
- NACK을 받은 SCC가 연결을 다시 맺는 것을 4.4.2.2와 4.5.3.1은 해도 되는 일로, F.3은 해야 하는 일로 적었다. 다시 맺지 않으면 계속 거절당하므로 SC에 참여하려면 결국 다시 맺어야 한다.
- error code `0x08`(D.9)은 designator 문자열의 길이가 0이라는 뜻이다. 하지만 SCD에는 글자가 아니라 SCCOP의 오브젝트 ID만 있어서, SCM이 SCD만 보고는 알아낼 수 없는 오류다.
- Integer는 1, 2, 4바이트라고 해 놓고(A.1.2) SCD basic object의 두 NAME 칸은 8바이트 Integer로 적었다.
- SCD function object의 Scale을 비워 둘 때의 값이 `F` 아홉 자리로 적혀 있다. 4바이트 칸이므로 `0xFFFFFFFF`로 읽었다.
- SCDDeleteResponse(D.11)의 예약 범위가 `0x02`~`0xFF`로 적혀 `0xFF`(그 밖의 오류)와 겹친다. 다른 응답처럼 `0x02`~`0xFE`로 읽었다.
- SCClientAbort(E.3)의 Byte 4에는 값이 `0xFF`라고 적혀 있으면서 error code의 목록도 함께 있다. 목록에 있는 값을 쓰는 것으로 읽었다.
- SCDLoadResponse(D.15)가 초기화 흐름도에는 SCDLoadCommandResponse라는 이름으로 나온다.

::: tip 핵심 정리
- SCM이 기록과 재생을 이끌고 SCC가 자기 기능을 움직인다. active SCM은 하나뿐이고, SCC끼리는 직접 통신하지 않는다.
- SCM과 SCC는 모두 function instance 0인 VT에 오브젝트 풀을 올린다. SCM은 External Object Pointer로 SCC의 글자와 그림을 자기 화면에 띄운다.
- SCC는 basic object, function object, state object로 된 SCD로 자기 기능을 소개한다. 저장된 SCD가 지금의 SCC와 맞는지는 NAME Mask와 두 레이블로 가린다.
- enabled SCC는 SCM의 상태를 따라간다. SCM의 상태를 따르지 않아도 되는 때는 Recording Completion뿐이다.
- PGN은 36352(SCM이 보냄)와 36096(SCC가 보냄) 둘이고 기본 우선순위는 4다. 어느 메시지인지는 Byte 1의 message code로 가린다.
- 응답은 TAN, function ID, state ID가 모두 맞을 때만 처리한다. 명령을 보낸 쪽은 응답을 적어도 1.6 s 기다린다. 상태 메시지는 Ready에서 3 s, 기록과 재생 중에는 600 ms 동안 오지 않으면 끊긴 것으로 본다.
- 규칙을 어긴 SCC는 SCD를 지우고 NACK으로 거절해 다시 연결하게 한다. 재생을 중단하면 SCC는 SCM이 명령한 기능을 safe state로 보내고, 멈춘 재생은 운전자의 확인 없이 다시 시작할 수 없다.
:::
