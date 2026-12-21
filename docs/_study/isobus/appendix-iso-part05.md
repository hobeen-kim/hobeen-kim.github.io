---
title: "표준 정리: Part 5(Network management)"
description: "장치마다 붙는 64비트 NAME과 주소의 규칙, 주소 관리 메시지와 NAME management 메시지의 바이트 배치, 전원을 켠 장치가 주소를 얻는 순서를 ISO 11783-5의 절 순서로 정리한다."
date: 2026-08-21
tags: [ISOBUS, ISO11783, 표준정리]
prev: /study/isobus/appendix-iso-part04
next: /study/isobus/appendix-iso-part06
---

# ISO 11783-5: Network management 정리

::: info 이 문서에 대해
ISO 11783-5:2019(3판)를 학습 목적으로 다시 정리한 비공식 요약이다. 규범으로 판단해야 할 때는 표준 문서를 확인한다.
:::

트랙터에 작업기를 달면 방금까지 서로 몰랐던 장치들이 한 버스에서 만난다. 버스에서는 모두가 같은 선으로 메시지를 보내므로, 장치는 메시지마다 자기 번호인 주소를 적어 누가 보냈는지 알린다. 그런데 주소는 숫자 하나일 뿐이라 무슨 장치인지까지 알려 주지는 못하고, 처음 만난 두 장치가 같은 번호를 쓰려고 할 수도 있다. ISO 11783-5는 이 문제를 푸는 네트워크 관리 규칙이다. 장치마다 서로 다른 64비트 이름인 NAME을 붙이고, 그 이름과 주소를 짝지어 버스에 알리게 한다. 주소가 겹치면 누가 가질지, 주소를 얻지 못한 장치가 무엇을 해도 되는지도 여기서 정한다.

이 페이지는 그 규칙과 값을 찾아보는 자료라서 표준의 절 순서를 그대로 따르고, 제목의 괄호 안에 절 번호를 적었다. 주소와 NAME을 처음 배운다면 [12장](/study/isobus/12-j1939-address-name)과 [13장](/study/isobus/13-j1939-address-claim)을 먼저 읽는다. NAME을 실행 중에 바꾸는 방법과 전원을 켠 뒤의 흐름은 [14장](/study/isobus/14-name-management-init)에서 그림과 함께 다룬다.

문장 끝을 보면 표준이 얼마나 강하게 정한 내용인지 알 수 있다. "해야 한다"와 "안 된다"는 요구(shall), "좋다"와 "권장된다"는 권고(should), "해도 된다"는 허용(may)이다. 바이트와 비트는 모두 1부터 세며, 바이트에서 가장 높은 자리가 Bit 8이고 가장 낮은 자리가 Bit 1이다.

::: details 이 페이지의 차례
[[toc]]
:::

## 적용 범위와 인용 규격 (1, 2절)

ISO 11783-5가 다루는 것은 메시지를 보낸 주소, 곧 SA(Source Address)의 관리다. 주소는 전자 제어 장치(ECU)가 아니라 그 안에서 일하는 CF(Control Function)에 붙는다. CF는 버스에서 주소 하나를 쓰는 기능 단위이고, ECU 한 대에 여럿 들어 있을 수 있다. 이 표준은 CF가 SA를 얻고 바꾸는 방법, SA를 그 장치가 하는 일과 이어 주는 방법, 네트워크에 생긴 오류를 찾아 알리는 방법을 정한다. 네트워크에 연결된 ECU가 전원을 켠 뒤 거치는 초기화 절차도 여기에 든다.

이 정리는 2011년의 2판을 기술적으로 개정해 대체한 3판(2019년 6월)을 따른다. 가장 큰 변화는 2판에 함께 실려 있던 물리 계층(전선과 신호)의 요구를 ISO 11783-2:2019로 옮긴 것이고, 그래서 3판에는 네트워크 관리만 남았다. 그 내용은 트럭과 버스용 표준에서 네트워크 관리를 맡은 SAE J1939/81과 맞춰져 있다.

두 표준이 가까운 데는 까닭이 있다. ISO 11783은 CAN(ISO 11898) 위에서 동작하면서 일부 파트의 바탕을 SAE J1939 문서에 두었는데, 그 문서들은 트럭과 버스뿐 아니라 건설 기계와 농업 기계에도 쓰도록 함께 개발되었다. J1939에 맞춘 전자 장치를 조금만 고쳐 농림업 장비에 쓸 수 있게 하려는 것이다.

Part 5만으로 네트워크 관리를 모두 구현할 수는 없다. 다음 내용은 다른 세 파트에 맡겨 두었고, 연도를 붙이지 않고 인용하므로 각 파트의 최신판이 기준이 된다.

- [Part 1](/study/isobus/appendix-iso-part01): 공통 용어, NAME에 넣는 코드와 미리 배정한 주소의 목록
- Part 2: 물리 계층
- [Part 3](/study/isobus/appendix-iso-part03): 데이터를 달라고 하는 Request, 확인 응답, 긴 데이터를 나눠 보내는 BAM

참고 문헌에는 ISO 11783의 파트가 셋 더 있다. 네트워크를 잇는 장치(NIU)를 정한 [Part 4](/study/isobus/appendix-iso-part04), 바이트 순서를 정한 [Part 7](/study/isobus/appendix-iso-part07), 고장 코드를 정한 [Part 12](/study/isobus/appendix-iso-part12)다. 여기에 CAN의 데이터 링크 계층을 정한 ISO 11898-1, 고속 물리 계층을 정한 ISO 11898-2, 앞에서 말한 SAE J1939/81이 함께 실려 있다.

## 용어 정의 (3절)

기본이 되는 말은 Part 1의 정의를 그대로 쓰고, Part 5는 넷만 더 정의한다. 셋은 NAME을 바꿀 때 쓰는 말이고 하나는 기다리는 시간의 이름이다.

### current NAME과 pending NAME (3.1~3.3)

NAME은 보통 한번 정하면 그대로 쓰지만, 이미 동작하는 CF의 NAME을 고쳐야 할 때가 있다. 같은 작업기를 두 대 달아서 첫째와 둘째를 구별해야 할 때가 그렇다. 이렇게 실행 중에 CF의 NAME을 바꾸는 방법을 **NAME management**(NM)라고 한다.

NM 메시지를 받은 CF는 새 NAME을 곧바로 쓰지 않고 잠시 보관한다. 자격 있는 쪽이 보낸 NM 메시지에 따라 임시로 저장해 둔 이 NAME을 **pending NAME**이라고 한다. 그동안 CF가 쓰는 것은 여전히 **current NAME**이다. CF가 주소를 알릴 때 보내는 Address Claimed 메시지에 실리는 NAME이 이것이다. pending NAME이 current NAME이 되는 순서는 4.4.3에 있다.

### RTxD (3.4)

전원을 함께 켠 CF들은 같은 순간에 메시지를 보내기 쉽다. 그래서 보내는 때를 흩어 놓으려고 넣는 무작위 지연이 **RTxD**(Random Transmit Delay)다. 0~255의 난수에 0.6 ms를 곱해 구하므로 0~153 ms가 된다.

난수를 만드는 씨앗(seed)으로는 NAME에 든 제품 번호인 identity number나, 그 CF에만 있는 다른 정보를 쓸 수 있다. 같은 프로그램을 실은 장치들이 똑같은 난수를 뽑는 일을 막으려는 것이다(추론).

## 네트워크 관리의 기본 요구 (4.1)

네트워크 관리가 하는 일은 셋이다. CF를 하나하나 구별하고, 주소를 나눠 주고, 네트워크 오류를 다룬다. 그러려면 CF마다 지켜야 할 것이 있다.

- 모든 CF는 자기만의 64비트 NAME을 내놓을 수 있어야 한다(4.3).
- CF는 다른 메시지를 보내기 전에 주소 클레임에 성공해야 한다(4.4). 주소 클레임은 CF가 쓸 주소를 정해 네트워크에 알리는 절차다.
- CF 여럿이 기능 하나를 함께 해낼 수도 있지만, 주소는 저마다 따로 클레임해야 한다(4.4.2.3).
- 주소 클레임에 성공하지 못한 CF는 그 사실을 네트워크에 알려야 한다(4.4.2.4).

주소를 얼마나 자유롭게 고를 수 있는지는 CF의 주소 구성 능력(4.2)에 달렸고, 주소 클레임을 포함한 초기화의 순서는 4.5에 있다.

## 주소 구성 능력 (4.2)

### 기본 능력과 확장 능력 (4.2.1)

주소를 클레임하려면 어떤 주소를 클레임할지부터 정해야 한다. CF가 이 주소를 정하는 방식을 **주소 구성 능력**(address configuration capability)이라고 한다. 기본 능력이 둘, 확장 능력이 둘 있다.

| 능력 | 종류 | 주소가 바뀌는 때 |
|---|---|---|
| non-configurable | 기본 | 주소 클레임 중에는 바뀌지 않음 |
| self-configurable | 기본 | 같은 주소를 두고 다투다 졌을 때 |
| service-configurable | 확장 | 서비스 기사가 바꿔 줄 때 |
| command-configurable | 확장 | 바꾸라는 메시지를 받았을 때 |

기본 능력은 모든 CF가 둘 중 하나를 가지며, NAME의 맨 앞 비트인 self-configurable address 필드로 구별된다. 이 비트가 0이면 non-configurable, 1이면 self-configurable이다. 확장 능력은 기본 능력에 더해 하나나 둘을 넣어도 되는 것이고, NAME에는 표시할 필드가 없다.

ISO 11783을 따르는 CF는 self-configurable이어야 한다. 그렇다고 버스에서 non-configurable CF를 만나지 않는 것은 아니다. 1판(ISO 11783-5:2001)이나 SAE J1939에 맞춰 만든 CF도 함께 쓸 수 있도록, 네트워크에서는 이런 CF를 받아들여야 한다.

### 스스로 주소를 옮기는 능력 (4.2.2, 4.2.3)

CF가 전원을 켰을 때 처음 클레임하는 주소를 initial address라고 한다(4.3.3.4). non-configurable CF는 주소 클레임을 하는 동안 이 주소를 바꿀 수 없다. 그래서 이런 CF 여럿이 같은 주소를 클레임하면 NAME의 우선순위가 가장 높은 하나만 주소를 얻고, 나머지는 주소를 클레임할 수 없다고 알려야 한다.

self-configurable CF는 initial address를 제조사 고유의 알고리즘으로 고를 수 있다. 이렇게 고른 주소를 다른 CF도 클레임해 경합이 생기면, 주소를 다시 계산해 새로 클레임할 수도 있다. 옮겨 갈 수 있는 주소는 128~247의 120개뿐이라, 이 주소가 모두 쓰이고 있으면 더 옮길 곳이 없다. 다만 맡은 기능에 preferred address(4.3.3.2)가 배정되어 있다면 그 주소를 써도 된다. 주소를 아무 때나 옮겨도 되는 것은 아니어서, initial address는 경합에서 졌을 때만 바꿔야 한다.

두 종류가 같은 주소를 클레임하면 언제나 non-configurable CF가 이긴다. NAME은 값이 작을수록 우선순위가 높은데, 맨 앞 비트가 0인 NAME은 1인 NAME보다 반드시 작기 때문이다. 진 self-configurable CF는 다른 주소를 클레임할 수밖에 없다.

### 밖에서 주소를 바꿔 주는 능력 (4.2.4, 4.2.5)

확장 능력이 있으면 CF 바깥에서도 주소를 바꿀 수 있다. service-configurable CF의 주소는 현장에서 서비스 기사가 바꾼다. CF가 service 모드로 동작하는 동안 제조사 고유의 방법이나 Commanded Address 메시지(4.4.2.5)로 바꾸며, 서비스 툴을 써도 된다.

command-configurable CF는 Commanded Address 메시지를 받으면 언제든 주소를 바꿀 수 있다. 서비스 툴이 끼어들거나 service 모드로 들어갈 필요가 없는 대신, 이 메시지를 보낼 수 있는 CF가 네트워크에 있어야 한다.

## NAME과 주소 (4.3)

### NAME과 주소의 관계 (4.3.1)

ISO 11783 네트워크에서 메시지를 보내는 CF는 모두 저마다 다른 NAME을 가져야 한다. NAME은 CF가 하는 일을 나타내고, 64비트 전체를 하나의 숫자로 읽은 값은 같은 주소를 원하는 CF들 사이에서 승패를 가른다. 이런 NAME은 보통 기계의 네트워크를 처음 구성할 때나, 이미 있는 네트워크에 새 CF를 더할 때 정한다.

주소가 맡은 일은 이와 다르다. 주소는 메시지의 식별자를 저마다 다르게 만들고 그 메시지를 누가 보냈는지 알려 준다. 떨어져 있는 둘을 이어 주는 것이 NAME과 SA를 함께 담은 Address Claimed 메시지다. 이 메시지가 나가면 주소와 NAME이 짝지어지고, 그 주소에서 어떤 기능이 일하는지도 함께 알려진다. 나중에 다른 SA와 짝지어지더라도 NAME의 뜻은 달라지지 않는다.

ECU 한 대에 CF가 여럿 들어 있으면 주소 구성 능력은 CF마다 달라도 되지만, SA는 CF마다 하나씩 따로 클레임해야 한다.

### NAME의 필드 (4.3.2)

64비트는 열 개의 필드로 나뉜다. 높은 자리부터 적으면 다음과 같다.

| 필드 | SPN | 비트 수 | 자리 |
|---|---:|---:|---|
| Self-configurable address | 2844 | 1 | Byte 8, Bit 8 |
| Industry group | 2846 | 3 | Byte 8, Bit 7~5 |
| Device class instance | 2843 | 4 | Byte 8, Bit 4~1 |
| Device class | 2842 | 7 | Byte 7, Bit 8~2 |
| Reserved | 없음 | 1 | Byte 7, Bit 1 |
| Function | 2841 | 8 | Byte 6 |
| Function instance | 2839 | 5 | Byte 5, Bit 8~4 |
| ECU instance | 2840 | 3 | Byte 5, Bit 3~1 |
| Manufacturer code | 2838 | 11 | Byte 4, Byte 3 Bit 8~6 |
| Identity number | 2837 | 21 | Byte 3 Bit 5~1, Byte 2, Byte 1 |

NAME을 숫자로 견주면 높은 자리에 있는 필드부터 승패를 가르므로, 표의 순서는 우선순위의 순서이기도 하다. 맨 아래 두 필드는 여러 바이트에 걸쳐 있다. manufacturer code는 상위 8비트가 Byte 4에, 하위 3비트가 Byte 3의 Bit 8~6에 들어간다. identity number는 상위 5비트가 Byte 3의 Bit 5~1에, 그다음 8비트가 Byte 2에, 하위 8비트가 Byte 1에 들어간다. SAE J1939에서는 몇몇 필드를 다른 이름으로 부르는데, 두 이름의 대응은 [12장](/study/isobus/12-j1939-address-name)에 있다.

#### 버스에 실리는 순서

Address Claimed의 데이터에는 NAME이 Byte 1부터, 곧 낮은 자리 바이트부터 실린다. CAN 프레임에서 데이터는 길이를 적는 DLC 뒤에서 시작해 오류를 검사하는 CRC 앞에서 끝난다. DLC에 가장 가까운 비트가 Byte 1의 Bit 8이고, CRC에 가장 가까운 비트가 Byte 8의 Bit 1이다. 이 순서는 ISO 11783-7이 여러 바이트로 된 숫자를 싣는 순서와 같다. 그래서 받은 8바이트를 보통의 숫자처럼 모으면 그대로 견줄 수 있는 NAME 값이 된다.

#### 필드의 뜻

맨 앞의 self-configurable address는 CF가 주소를 스스로 옮길 수 있으면 1, 없으면 0이다. 모르는 채로 두면 안 되고 언제나 실제 능력에 맞게 적어야 한다. Reserved는 ISO가 나중에 쓰려고 비워 둔 비트라서 0으로 두어야 한다.

무슨 장치인지는 industry group, device class, function이 함께 나타낸다. industry group은 농업 장비 같은 산업 분야를 가리킨다. device class는 네트워크에서 한 무리를 이루는 기능들에 붙이는 공통 이름이고, industry group과 합쳐야 "농업 장비의 파종기"처럼 무엇인지 알 수 있다. 여기에 CF가 맡은 기능인 function을 더하면 CF 하나를 부르는 이름이 완성된다. 다만 이 이름이 그 CF가 어떤 능력을 갖추었는지까지 뜻하지는 않는다.

같은 것이 여럿일 때 몇 번째인지는 instance 필드 셋이 나타낸다. device class instance는 연결된 네트워크에 있는 같은 device class 가운데, function instance는 한 장치 시스템에 있는 같은 기능 가운데 몇 번째인지를 가리킨다. ECU instance는 한 기능에 딸린 ECU들 가운데 어느 것인지를 가리킨다.

누가 만든 어느 제품인지는 마지막 두 필드가 나타낸다. manufacturer code는 ECU를 만든 제조사에 위원회가 배정한 번호이고, identity number는 그 제조사가 붙이는 번호다.

industry group, device class, function에 쓰는 코드는 ISO가 정해 배정한다. manufacturer code까지 넷의 실제 값은 Part 5에 실려 있지 않고, ISO 11783-1이 안내하는 isobus.net의 데이터베이스에 있다([19장](/study/isobus/19-isobus-part1-requirements)).

#### 필드 사이의 의존 관계

앞에서 device class가 industry group과 합쳐져야 했던 것처럼, 다른 필드를 알아야 뜻이 정해지는 필드가 있다.

| 필드 | 먼저 알아야 하는 필드 |
|---|---|
| Self-configurable address, Reserved | 없음 |
| Industry group, Manufacturer code | 없음 |
| Function 0~127 | 없음 |
| Device class | Industry group |
| Device class instance | Device class |
| Function 128~253 | Device class |
| Function instance | Function |
| ECU instance | Function instance |
| Identity number | Manufacturer code |

function은 값에 따라 성질이 갈린다. 맨 앞 비트가 0인 0~127은 industry group이나 device class와 상관없이 뜻이 하나다. 맨 앞 비트가 1인 128~253은 같은 번호라도 device class마다 뜻이 다르므로, industry group과 device class까지 함께 보아야 무슨 기능인지 알 수 있다.

#### instance 필드를 정하는 규칙

instance 필드는 ECU를 설치할 때나 같은 것이 네트워크에 여럿 있을 때 NM 메시지(4.4.3)로 바꿔 다시 구성할 수 있다.

function instance의 번호에 어떤 뜻을 둘지는 제조사와 시스템 통합자가 합의할 수 있다. 엔진과 변속기가 둘씩 있는 기계라면 엔진 0은 변속기 0에, 엔진 1은 변속기 1에 연결하기로 약속하는 식이다. 제조사나 ISO 11783의 다른 파트가 이 번호로 CF의 위치나 특별한 기능을 나타내도 된다.

한 기능을 같은 네트워크에 붙은 ECU 두 대가 나눠 맡는다면, ECU instance를 첫째 ECU는 0으로, 둘째 ECU는 1로 두는 것이 좋다.

#### NAME이 겹치지 않게 하는 책임

한 네트워크에 NAME이 같은 CF가 둘 있으면 안 된다. 이것을 보장해야 하는 쪽은 네트워크 통합자와 ECU 제조사다. ECU 제조사는 전원을 꺼도 NAME이 바뀌지 않고 다른 것과 겹치지 않게 해야 한다. 나머지 필드가 다른 CF와 모두 같아질 수 있다면 identity number로 구별해야 하며, 여기에는 제품의 일련번호나 날짜와 시각으로 만든 코드를 넣으면 된다.

### 주소 (4.3.3)

#### 주소의 성질 (4.3.3.1)

주소는 네트워크에서 CF 하나를 가리키는 1바이트 값이다. CF가 보내는 모든 메시지의 CAN 식별자에 들어가서, 같은 종류의 메시지라도 보낸 CF가 다르면 식별자가 달라지게 한다. 그러려면 네트워크가 동작하는 동안 모든 CF의 SA가 서로 달라야 한다.

어느 주소가 누구의 것인지는 고정되어 있지 않다. 전원을 새로 켤 때마다 다른 CF가 그 주소를 쓸 수 있고, 어느 네트워크에 연결했는지에 따라서도 달라진다. CF가 하는 일은 주소가 아니라 NAME에 담겨 있으므로, 주소가 바뀌어도 그 뜻은 그대로다.

주소 256개는 쓰임에 따라 다음과 같이 나뉜다.

| 주소 | 쓰임 |
|---|---|
| 0~127 | 기능마다 미리 배정한 preferred address |
| 128~247 | self-configurable CF가 골라 쓰는 주소 |
| 248~253 | 기능마다 미리 배정한 preferred address |
| 254 | NULL 주소, 아직 주소가 없음 |
| 255 | Global 주소, 모두에게 |

CF가 클레임할 수 있는 주소는 0~253이고, 그 가운데 절반 가까운 120개가 self-configurable CF의 몫이다. 끝의 두 값은 주소로 배정하지 않고 특별한 뜻으로만 쓴다.

#### preferred address (4.3.3.2)

**preferred address**는 기능마다 미리 배정해 둔 주소다. 엔진에 배정된 주소 0이 그런 예이고, 목록은 NAME의 코드와 마찬가지로 isobus.net의 데이터베이스에 있다. CF는 배정된 주소로 네트워크에서 동작할 수 있다. 0~127과 248~253에 있는 preferred address를 클레임하는 CF는 그 주소에 정해진 기능을 실제로 맡아야 하고, NAME에도 그 기능을 적어야 한다.

배정된 주소라고 해서 언제나 쓸 수 있는 것은 아니다. 이미 다른 CF가 클레임했다면, 주소 구성 능력이 무엇이고 빈 주소가 남았는지에 따라 다른 SA를 클레임하거나 Cannot Claim Address 메시지(4.4.2.4)를 보내야 한다. 다른 주소를 클레임한 CF는 그 주소를 initial address로 저장해, 다음부터 전원을 켤 때마다 써야 한다.

받는 쪽에서는 주소만 보고 상대의 기능을 짐작하면 안 된다. CF가 하는 일은 반드시 NAME으로 확인해야 한다. 게다가 1판(ISO 11783-5:2001)은 주소와 기능의 관계를 강제하지도 않았다.

#### self-configurable 주소 (4.3.3.3)

preferred address를 배정받지 않았거나 그 주소를 클레임하지 못한 CF는 128~247에서 주소를 클레임해야 한다. 여러 CF가 이 범위에 몰리면 주소가 겹칠 수 있으므로, 여기서 주소를 고르는 CF는 self-configurable이어야 한다. 그래야 주소 클레임을 거쳐 모든 CF가 서로 다른 주소를 얻는다.

이 범위의 윗부분에는 농림업 분야(industry group 2)의 기능에 preferred address로 정해진 주소가 섞여 있다. 그 기능에 묶인 주소는 아니라서 self-configurable CF라면 누구나 써도 된다. 그래도 새 주소를 찾아야 하는 CF는 아래쪽 주소부터 시도하고, 아래쪽이 모두 쓰이고 있을 때만 윗부분의 주소를 클레임하는 것이 권장된다. 윗부분이 몇 번부터인지는 표준이 숫자로 정하지 않는다.

#### initial address (4.3.3.4)

**initial address**는 CF가 전원을 켰을 때 클레임을 시도하는 주소다. 생산할 때는 preferred address로 설정해야 하고, 배정받은 preferred address가 없다면 128~247에서 고른다(4.3.3.3). 시스템을 구성하려고 이 주소를 다시 프로그램해도 된다.

그 뒤로 initial address는 CF가 새로 클레임한 주소를 따라간다. service-configurable, command-configurable, self-configurable CF는 새 주소를 클레임해야 할 때마다 그 주소를 initial address로 저장해, 다음부터 전원을 켤 때 써야 한다. preferred address를 배정받은 CF도 마찬가지다.

#### NULL 주소와 Global 주소 (4.3.3.5, 4.3.3.6)

NULL 주소(254)는 주소가 아직 없다는 뜻이라 보낸 주소(SA)에만 써야 하며, 네트워크 관리 메시지에서만 쓴다. Global 주소(255)는 모두를 가리키므로 거꾸로 받는 주소(DA)에만 써야 한다.

## 네트워크 관리 절차 (4.4)

### 네트워크 관리 메시지의 공통 규칙 (4.4.1)

CF들은 메시지를 주고받으며 네트워크를 함께 관리하고, 그 중심에는 주소 관리(4.4.2)와 네트워크 오류 관리(4.4.4)가 있다. 여기에 쓰는 메시지도 다른 ISO 11783 메시지와 성질이 같고 같은 요구를 따른다. 예를 들어 누가 어느 주소를 쓰는지 묻는 Request for Address Claimed는 ISO 11783-3이 정한 Request 메시지 그대로다.

다른 점은 SA에 NULL 주소(254)를 적을 수 있다는 것 하나다. 그마저도 Request for Address Claimed와 Cannot Claim Address, 두 메시지에서만 허용된다.

### 주소 관리 메시지 (4.4.2)

#### 네 가지 메시지 (4.4.2.1)

주소를 두고 CF들이 주고받는 말은 네 가지이고, 말마다 메시지가 하나씩 있다. 누가 어느 주소를 쓰는지 묻고, 이 주소를 쓰겠다고 알리고, 쓸 주소가 없다고 답하고, 다른 CF에게 새 주소를 쓰라고 명령한다. 네 메시지를 차례로 적으면 다음과 같다.

| 메시지 | PGN | SA | 데이터 |
|---|---:|---|---|
| Request for Address Claimed | 59904 | 자기 주소나 254 | PGN 60928 |
| Address Claimed | 60928 | 클레임하는 주소 | NAME |
| Cannot Claim Address | 60928 | 254 | NAME |
| Commanded Address | 65240 | 자기 주소 | NAME, 새 SA |

Address Claimed와 Cannot Claim Address는 PGN이 같으므로 SA가 254인지를 보고 가린다. 표준에는 네 메시지가 차례로 request-for-address-claimed, address-claimed, cannot-claim-source-address, commanded-address라는 이름으로 나오는데, 이 페이지에서는 본문 장과 같은 이름을 쓴다.

#### Request for Address Claimed (4.4.2.2)

어느 CF든 이 메시지로 네트워크에 있는 다른 CF의 NAME과 주소를 물어도 된다. 알아낼 수 있는 것은 받는 주소에 따라 다르다. Global 주소로 보내면 모든 CF의 응답이 돌아오므로, 그 안에 찾는 NAME이 있는지 살펴 그 CF가 네트워크에 있는지 알 수 있다. 주소 하나를 정해 보내면 누가 그 주소를 이미 클레임했는지 알 수 있다. 메시지의 값은 다음과 같다.

| 속성 | 값 |
|---|---|
| PGN | 59904(`0x00EA00`) |
| Data page | 0 |
| PF | 234 |
| PS | 물어볼 주소, 모두에게 물을 때는 255 |
| 기본 우선순위 | 6 |
| SA | 자기 주소, 아직 클레임하지 않았으면 254 |
| 데이터 길이 | 3바이트 |
| 데이터 | 요청하는 PGN 60928, `00 EE 00` |

Request의 형식은 ISO 11783-3이 정한 것이라, 요청하는 PGN 60928(`0x00EE00`)도 낮은 자리 바이트부터 적어 `00 EE 00`이 된다.

이 메시지를 받은 CF는 자기 주소와 NAME을 담은 Address Claimed로 응답해야 하고, 주소를 클레임하지 못한 CF라면 Cannot Claim Address로 응답해야 한다.

아직 클레임을 시도하지 않은 CF는 사정이 다르다. 요청을 받아도 Cannot Claim Address를 보내면 안 되고, 클레임을 시도하기 전까지는 Request for Address Claimed를 보내는 것 말고 어떤 통신에도 참여하면 안 된다. 이때 보내는 요청의 SA에는 NULL 주소를 적어야 한다.

이미 클레임한 CF가 Global 주소로 물었다면 자기가 보낸 요청에도 응답해야 한다. 응답을 모아 목록을 만드는 다른 CF가 물어본 CF만 빠뜨리지 않게 하려는 것이다(추론).

#### Address Claimed (4.4.2.3)

CF가 주소를 클레임할 때 보내는 메시지이고, Request for Address Claimed에 응답할 때도 이 메시지를 써야 한다. PGN을 함께 쓰는 Cannot Claim Address(4.4.2.4)와 나란히 놓으면 다음과 같다.

| 속성 | Address Claimed | Cannot Claim Address |
|---|---|---|
| PGN | 60928(`0x00EE00`) | 60928(`0x00EE00`) |
| Data page | 0 | 0 |
| PF | 238 | 238 |
| PS | 255(Global) | 255(Global) |
| 기본 우선순위 | 6 | 6 |
| SA | 클레임하는 주소(0~253) | 254(NULL) |
| 데이터 | NAME 8바이트 | NAME 8바이트 |
| 보내는 때 | 필요할 때 | 응답할 때만 |

기본 우선순위로 보낸 Address Claimed의 CAN ID는 `18EEFF` 뒤에 SA 두 자리를 붙인 값이 되고, Cannot Claim Address의 CAN ID는 언제나 `18EEFFFE`다.

자기가 쓰는 SA를 클레임하는 Address Claimed를 받은 CF는 두 NAME을 견주어 누구의 우선순위가 높은지 가려야 한다. 숫자가 작은 쪽이 높다. 자기가 높으면 자기 NAME과 주소를 담은 Address Claimed를 보내 주소를 지켜야 하고, 낮으면 새 주소를 클레임하거나 Cannot Claim Address를 보내야 한다.

Address Claimed를 보냈다고 곧바로 주소를 얻는 것은 아니다. 보낸 뒤 적어도 250 ms 동안 같은 주소를 두고 경합하는 클레임이 오지 않아야 성공이다.

서로 다른 네트워크를 잇는 장치인 NIU(Network Interconnection Unit)도 주소 클레임에 성공하기 전에는 자기 주소로 통신하면 안 된다. 다만 다른 ECU들의 메시지를 넘겨 주는 일은 NIU에게만 있는 특별한 일이라서, 자기 주소를 클레임하기 전에 시작해도 된다([Part 4 정리](/study/isobus/appendix-iso-part04)).

#### Cannot Claim Address (4.4.2.4)

주소를 얻지 못한 CF가 그 사실을 알리는 메시지다. initial address를 클레임하지 못했는데 self-configurable 능력이 없는 CF와, 능력은 있지만 빈 주소가 하나도 없는 CF가 보낸다. 스스로 먼저 보내지는 않고, Request for Address Claimed나 Address Claimed를 받았을 때 응답으로 보낸다.

값은 앞의 표에 함께 적었다. 데이터에는 똑같이 자기 NAME을 싣지만, SA에는 클레임할 주소 대신 NULL 주소를 적어야 한다.

SA가 늘 254이므로 이 메시지는 누가 보내든 CAN 식별자가 똑같다. 두 CF가 동시에 응답하면 버스 오류가 날 수 있어서(4.5.4.3), 응답을 부른 메시지를 받은 다음 RTxD만큼 기다렸다가 보내야 한다.

주소를 클레임하지 못한 CF는 이 메시지와 Request for Address Claimed 말고는 아무것도 보내면 안 된다. 듣는 것까지 막지는 않으므로, Commanded Address처럼 모두에게 온 메시지는 계속 받아 처리해도 된다.

#### Commanded Address (4.4.2.5)

다른 CF에게 어떤 SA를 쓰라고 명령하는 메시지다. 브리지 같은 NIU나 서비스 툴이 보낼 수 있다. 지원할지는 CF가 고를 수 있으며, 지원하지 않는 CF에는 이 절의 나머지가 적용되지 않는다. 메시지의 값은 다음과 같다.

| 속성 | 값 |
|---|---|
| PGN | 65240(`0x00FED8`) |
| Data page | 0 |
| PF | 254 |
| PS | 216 |
| 기본 우선순위 | 6 |
| 데이터 길이 | 9바이트 |
| Byte 1~8 | 명령을 받을 CF의 NAME |
| Byte 9 | 새로 쓸 SA |
| 보내는 때 | 필요할 때 |

PF가 240 이상인 메시지(PDU2)라서 PS는 받는 주소가 아니라 PGN의 일부다. 누구에게 하는 명령인지는 Byte 1~8의 NAME이 알려 준다.

데이터가 9바이트라 CAN 프레임 하나에 다 들어가지 않는다. 그래서 여러 프레임에 나눠 모두에게 보내는 방식인 BAM([15장](/study/isobus/15-tp-bam-cmdt))으로 Global 주소에 보내야 하고, Commanded Address를 지원하는 CF는 BAM도 지원해야 한다.

명령을 받아들인 CF는 Byte 9의 주소를 새 SA로 하는 Address Claimed를 보내야 하고, 이때도 주소 클레임의 요구사항(4.5.2)이 적용된다. 명령받은 주소로 바꿀 수 없는 CF는 지금 쓰는 SA로 Address Claimed를 보내 응답해야 한다. 그러면 운전자나 기사가 다른 방법으로 SA를 고칠 수 있다.

ECU 제조사는 브리지나 서비스 툴이 아닌 CF가 보낸 명령은 받아들이지 않게 하거나, 받아들이기 전에 보안 확인을 요구하게 만들 수 있다.

### NAME management (4.4.3)

#### NAME을 바꾸는 흐름과 쓰임 (4.4.3.1)

같은 파종기 두 대를 달면 둘 다 자기가 첫째 파종기라고 적은 NAME을 들고 나올 수 있다. 이럴 때 한 대의 NAME을 "둘째 파종기"로 고쳐 주는 것이 NM이다. 바꾸라고 명령하는 쪽을 **commanding CF**, NAME이 바뀌는 쪽을 **target CF**라고 한다.

NAME은 두 단계로 바뀐다. 먼저 commanding CF가 필드의 새 값을 보내면, target CF는 새 값을 넣은 NAME을 pending NAME으로 맡아 두고 맡았다고 응답한다. 이때까지 네트워크에서 달라지는 것은 없다. 그다음 commanding CF가 채택하라고 알리면, target CF는 pending NAME을 current NAME으로 삼고 그 NAME으로 주소 클레임을 다시 한다.

주된 쓰임은 앞의 예처럼 instance 필드를 정하는 것이다. 같은 기능이나 ECU, device class가 여럿 있는 네트워크를 구성할 때 필요하다. 쓰임새가 정해지지 않은 범용 ECU의 function을 바꾸거나, CF를 서로 구별할 다른 방법이 없을 때도 쓸 수 있다. 손으로 하는 설정이나 Commanded Address와 함께 써서 네트워크를 구성할 수도 있다.

바꿀 수 있는 것은 identity number를 뺀 모든 필드다. identity number는 처음 제조한 뒤로 바뀌지 않아야 한다.

NM 메시지를 지원할지는 CF가 고를 수 있고, 지원하더라도 ECU 제조사가 쓰임을 제한해도 된다.

- 서비스 툴이나 NIU 같은 CF가 보낸 것이 아니면 받아들이지 않는다.
- 받아들이기 전에 제조사 고유의 보안 확인을 거치게 한다.
- instance 필드처럼 일부 필드만 바꿀 수 있게 한다.

명령은 SA를 향해 보낸다. 그래서 commanding CF는 명령하기 전에 NAME을 바꿀 CF의 SA를 정확히 알아내야 한다.

#### NM 메시지와 모드 (4.4.3.2)

맡기는 말과 맡았다는 응답, 채택하라는 말이 모두 메시지 한 종류로 오간다. 이 메시지가 NM 메시지이고, 값은 다음과 같다.

| 속성 | 값 |
|---|---|
| PGN | 37632(`0x009300`) |
| Data page | 0 |
| PF | 147 |
| PS | 받는 주소, 모드마다 다름 |
| 기본 우선순위 | 6 |
| 데이터 길이 | 8바이트 |
| 보내는 때 | 필요할 때 |

PF가 240보다 작은 PDU1 메시지라서 PS에 받는 주소를 적는다. 무슨 말을 하는 메시지인지는 Byte 3의 아래 네 비트에 적은 모드(NM Control Mode Indicator)로 알 수 있고, PS에 적을 주소도 모드가 정한다.

| 모드 | 이름 | 보내는 쪽 | PS |
|---:|---|---|---|
| 0 | Set Pending NAME | commanding CF | target CF |
| 1 | Pending NAME | target CF | commanding CF |
| 2 | Current NAME | target CF | commanding CF |
| 3 | NAME ACK | target CF | commanding CF |
| 4 | NAME NACK | target CF | commanding CF |
| 5 | Request Pending NAME | commanding CF | target CF나 255 |
| 6 | Request Current NAME | commanding CF | target CF나 255 |
| 7 | Adopt Pending NAME | commanding CF | target CF나 255 |
| 8 | Request NAME Address Claim | commanding CF | 255 |

commanding CF가 보내는 것은 명령이나 질문이고, target CF가 보내는 것은 모두 그 응답이다. 모드 7과 8에는 짝이 되는 응답이 없다. 그 대신 target CF는 채택한 NAME을 네트워크에 클레임하고, 자기 NAME을 찾는 요청에는 Address Claimed로 답해야 한다. 9~15는 ISO가 나중에 쓰려고 예약해 두었다. 모드마다 하는 일은 4.4.3.3.3에서 하나씩 설명한다.

#### 8바이트의 배치 (4.4.3.2, 4.4.3.3.4)

NM 메시지의 데이터는 NAME과 거의 같은 자리를 쓴다. 아래 그림의 윗줄이 NAME이고 아랫줄이 NM 메시지다.

![NAME과 NM 메시지의 8바이트를 위아래로 맞댄 배치로, Byte 8~4는 같고 Byte 3~1은 다르다](/images/study-isobus/10-nm-byte-layout-light.png)
![NAME과 NM 메시지의 8바이트를 위아래로 맞댄 배치로, Byte 8~4는 같고 Byte 3~1은 다르다](/images/study-isobus/10-nm-byte-layout-dark.png)

숫자는 비트 수이고 글자는 필드 이름을 줄인 것이다. DCI는 device class instance, MC는 manufacturer code, ID는 identity number이고, AAC는 self-configurable address를 SAE J1939에서 부르는 이름이다. Byte 8부터 Byte 4까지는 Reserved 비트의 값만 빼면 두 줄이 같다. 달라지는 곳은 identity number가 있던 자리다. 여기에는 모드, 필드마다 하나씩 다는 표시인 qualifier flag, 대상이 맞는지 확인하는 checksum이 들어간다. identity number를 실을 자리가 없으니 NM으로는 바꿀 수도 없다.

NAME과 같은 자리에 놓인 값 여덟 개는 필드 이름 앞에 commanded를 붙여 부르며, 비트 수도 NAME의 같은 필드와 똑같다.

| Commanded 파라미터 | SPN | 값의 범위 | 자리 |
|---|---:|---|---|
| self-configurable address | 5674 | 0~1 | Byte 8, Bit 8 |
| industry group | 5673 | 0~7 | Byte 8, Bit 7~5 |
| device class instance | 5672 | 0~15 | Byte 8, Bit 4~1 |
| device class | 5671 | 0~126 | Byte 7, Bit 8~2 |
| function | 5670 | 0~254 | Byte 6 |
| function instance | 5669 | 0~31 | Byte 5, Bit 8~4 |
| ECU instance | 5668 | 0~7 | Byte 5, Bit 3~1 |
| manufacturer code | 5667 | 0~2047 | Byte 4, Byte 3 Bit 8~6 |

device class와 function만은 비트가 모두 1인 값(127과 255)이 범위에서 빠져 있다. isobus.net의 목록은 이 두 값을 값 없음(Not Available)으로 둔다.

NAME에서 identity number와 Reserved가 있던 자리에는 다음 값이 들어간다.

| 파라미터 | SPN | 쓰는 모드 | 자리 |
|---|---:|---|---|
| NM Control Mode Indicator | 5666 | 모두 | Byte 3, Bit 4~1 |
| qualifier flag 여덟 개 | 5658~5665 | 0, 4, 8 | Byte 2 |
| NAME checksum/Error code | 5657 | 0, 4 | Byte 1 |
| Reserved | 없음 | 없음 | Byte 7 Bit 1, Byte 3 Bit 5 |

qualifier flag는 NAME의 필드마다 한 비트씩이고, commanded 파라미터와 같은 순서로 놓인다.

| flag가 가리키는 필드 | SPN | 자리 |
|---|---:|---|
| self-configurable address | 5665 | Byte 2, Bit 8 |
| industry group | 5664 | Byte 2, Bit 7 |
| device class instance | 5663 | Byte 2, Bit 6 |
| device class | 5662 | Byte 2, Bit 5 |
| function | 5661 | Byte 2, Bit 4 |
| function instance | 5660 | Byte 2, Bit 3 |
| ECU instance | 5659 | Byte 2, Bit 2 |
| manufacturer code | 5658 | Byte 2, Bit 1 |

예약된 비트와 그 모드에서 쓰지 않는 필드는 모두 1로 채워야 한다. NAME에서 0이어야 하는 Byte 7의 Bit 1도 여기서는 1이다. 그래서 NM 메시지에 실려 온 값으로 NAME을 만들 때는 이 비트를 0으로 되돌려야 한다. 표준은 NM 메시지의 파라미터를 모두 명령(Command) 종류로 분류하고 분해능은 두지 않았다.

#### NAME checksum과 error code (4.4.3.3.1)

Byte 1은 모드에 따라 두 가지로 쓴다. 모드 0에서는 명령이 엉뚱한 CF에게 가지 않았는지 확인하는 NAME checksum이다. commanding CF가 NAME을 바꾸기 시작한 뒤에 경합이 일어나, target CF의 SA를 다른 CF가 차지할 수도 있기 때문이다. checksum에는 target CF의 원래 NAME 8바이트를 모두 더한 다음 아래 8비트만 남겨 넣어야 한다. 예를 들어 NAME이 `0xA00882002803D090`이면 합이 `0x2B5`이므로 checksum은 `0xB5`다. 명령을 받은 CF가 자기 NAME으로 같은 계산을 해서 값이 다르면, 자기에게 온 명령이 아닌 것이다.

모드 4에서는 target CF가 왜 명령을 해내지 못했는지 알리는 error code다. checksum과 SPN(5657)을 함께 쓰는 8비트 값이고, 코드의 뜻은 다음과 같다.

| error code | 뜻 |
|---:|---|
| 0 | 보안 조건에 맞지 않음 |
| 1 | 바꿀 수 없는 필드가 있음 |
| 2 | 필드 충돌, 그 값대로 동작할 수 없음 |
| 3 | checksum이 맞지 않음 |
| 4 | pending NAME이 없음 |
| 5 | 그 밖의 까닭 |
| 6~254 | 예약 |
| 255 | 값이 없음(not available) |

0은 채택하라고 한 SA가 맡긴 SA와 다를 때 쓴다. 2는 시킨 기능을 할 수 없거나 self-configurable로 동작할 수 없는 것과 같은 경우다. 1과 2에서는 문제가 된 필드의 qualifier flag를 1로 해서 어느 필드인지도 알려야 한다.

#### qualifier flag (4.4.3.3.2)

commanded 파라미터의 값만 보아서는 그 값으로 바꾸라는 것인지, 쓰지 않는 칸이라 1로 채운 것인지 구별하기 어렵다(추론). 필드마다 한 비트씩 있는 qualifier flag가 이것을 알려 준다. 0과 1의 뜻은 모드에 따라 다르다.

| 모드 | flag 0 | flag 1 |
|---|---|---|
| 0 Set Pending NAME | 이 값으로 바꾼다 | 바꾸지 않는다 |
| 4 NAME NACK | 오류와 상관없다 | 오류를 일으켰다 |
| 8 Request NAME Address Claim | NAME과 견준다 | 견주지 않는다 |

모드 4의 flag는 error code가 1이나 2일 때만 이렇게 쓰고, 다른 error code에서는 모두 1로 해야 한다. 표에 없는 모드에서는 flag를 쓰지 않으므로 역시 모두 1로 해야 한다.

#### 모드가 하는 일 (4.4.3.3.3)

모드는 4비트 값(0~15)이고, 하는 일에 따라 넷으로 묶을 수 있다.

첫째는 맡기는 일이다. 모드 0(Set Pending NAME)은 받는 주소에 있는 target CF에게 pending NAME을 바꾸라고 명령한다. 여덟 바이트의 모든 필드를 채워야 하는 모드는 이것뿐이다. target CF는 가장 최근에 받은 명령을 해냈으면 모드 3(NAME ACK)으로 pending NAME을 돌려주고, 하지 못했으면 모드 4(NAME NACK)로 까닭을 알린다.

둘째는 묻는 일이다. 모드 5(Request Pending NAME)로 물으면 target CF는 모드 1(Pending NAME)로 답하고, 모드 6(Request Current NAME)으로 물으면 모드 2(Current NAME)로 답한다. 정해진 pending NAME이 없거나 유효하지 않으면 모드 1 대신 모드 4로 답해야 한다.

셋째는 채택하게 하는 일이다. 모드 7(Adopt Pending NAME)은 pending NAME을 current NAME으로 채택하고 새 NAME으로 주소 클레임을 시작하라는 신호다. SA 하나를 정해 보내도 되고 Global 주소로 보내도 된다. Global 주소로 보내면 pending NAME이 있는 모든 CF가 함께 채택한다.

넷째는 찾는 일이다. 모드 8(Request NAME Address Claim)은 SA를 모르는 CF를 NAME으로 찾는다. NAME의 전부나 일부를 조건으로 걸 수 있고, 반드시 Global 주소로 보내야 한다. current NAME이 조건과 맞는 CF는 그 NAME으로 Address Claimed를 보내야 하므로, 묻는 쪽은 거기서 상대의 SA를 알게 된다. 맞지 않는 CF는 Address Claimed도 NACK도 보내면 안 된다.

#### 모드마다 채우는 값 (4.4.3.3.4)

commanded 파라미터에 무엇을 넣을지도 모드가 정한다. qualifier flag와 Byte 1까지 모드별로 모으면 다음과 같다.

| 모드 | commanded 파라미터 | qualifier flag | Byte 1 |
|---:|---|---|---|
| 0 | 새 값 | 바꿀 필드만 0 | NAME checksum |
| 1 | pending NAME | 모두 1 | 모두 1 |
| 2 | current NAME | 모두 1 | 모두 1 |
| 3 | pending NAME | 모두 1 | 모두 1 |
| 4 | 모두 1 | 원인 필드만 1 | error code |
| 5~7 | 모두 1 | 모두 1 | 모두 1 |
| 8 | 찾는 값 | 견줄 필드만 0 | 모두 1 |

모드 0에서 flag를 0으로 한 필드에는 commanding CF가 원하는 값을 넣어야 하고, target CF는 그 값을 pending NAME의 같은 필드에 써야 한다. flag를 1로 한 필드는 commanding CF가 모두 1로 채워야 하고, target CF는 건드리면 안 된다.

모드 8도 채우는 방법은 같다. 다만 target CF는 값을 바꾸는 대신 current NAME과 견주며, flag가 1인 필드는 견줄 때 무시해야 한다.

모드 1~3의 응답은 이와 다르다. 이 모드에서는 flag에 뜻이 없으므로, flag가 모두 1이어도 commanded 파라미터 여덟 개를 모두 NAME의 값으로 채워야 한다.

#### 절차의 전체 모습 (4.4.3.4)

아래 그림은 서비스 툴이 commanding CF가 되어 CF 하나의 NAME을 바꾸는 과정이다. 세로선 하나가 장치 하나이고, 위에서 아래로 시간이 흐른다.

![서비스 툴이 지원 확인, Set Pending, Adopt 순서로 CF의 NAME을 바꾸고 CF가 새 NAME으로 클레임하는 흐름](/images/study-isobus/10-nm-sequence-light.png)
![서비스 툴이 지원 확인, Set Pending, Adopt 순서로 CF의 NAME을 바꾸고 CF가 새 NAME으로 클레임하는 흐름](/images/study-isobus/10-nm-sequence-dark.png)

화살표에 붙은 번호로 읽으면, 1과 2에서 target CF가 NM 메시지를 지원하는지 확인하고(4.4.3.4.1), 3과 4에서 pending NAME을 맡기고(4.4.3.4.2), 5와 6에서 채택하게 한다(4.4.3.4.3). 그림의 주소와 checksum은 예시 값이며, 같은 과정을 프레임의 바이트까지 따라가 보는 예는 [14장](/study/isobus/14-name-management-init)에 있다.

#### 지원하는지 확인하기 (4.4.3.4.1)

NM 메시지는 지원하지 않는 CF도 있으므로 먼저 확인하는 것이 순서다. commanding CF는 NM 메시지의 PGN(37632)을 적은 Request(PGN 59904)를 보내 알아보아도 된다. 지원하지 않는 CF는 ISO 11783-3의 규칙대로, NACK을 뜻하는 control byte를 담은 확인 응답(PGN 59392)을 보내야 한다([10장](/study/isobus/10-j1939-request-ack)).

지원하는 CF는 NM 메시지로 응답해야 한다. 유효한 pending NAME이 있으면 모드 1로 pending NAME을, 없으면 모드 2로 current NAME을 Byte 3~8에 담는다. 요청 한 번으로 지원 여부와 지금의 NAME을 함께 알 수 있어서, 서비스 툴이나 다른 ECU가 장치 여러 대를 설정할 때 쓸모가 있다. 모드 5로 물었을 때와는 응답이 다르다. 그때는 pending NAME이 없으면 current NAME이 아니라 NACK이 온다.

#### pending NAME 맡기기 (4.4.3.4.2)

자기 SA로 온 Set Pending NAME(모드 0)을 받은 target CF는 둘 중 하나로 응답해야 한다.

받아들인다면, 바꾸라는 필드에 새 값을 넣고 나머지는 그대로 둔 NAME이 pending NAME이 된다. target CF는 이 pending NAME을 Byte 3~8에 담은 모드 3(NAME ACK)을 commanding CF의 SA로 보내야 한다. 보내는 메시지의 SA에는 지금 쓰는 주소, 곧 마지막으로 클레임에 성공한 주소를 적어야 한다.

거절한다면, 모드 4(NAME NACK)에 가장 알맞은 error code를 담아 보낸다. error code가 1(바꿀 수 없는 필드)이나 2(필드 충돌)이면 Byte 2의 qualifier flag를 바꿀 수 없는 필드는 1로, 바꿀 수 있는 필드는 0으로 해야 한다. 나머지 바이트는 모두 1로 채워야 한다.

pending NAME이 생겨도 겉으로는 달라지는 것이 없다. target CF는 계속 current NAME으로 통신할 수 있고, 네트워크를 구성하는 쪽이 채택하라고 알릴 때까지 pending NAME은 효력이 없다.

#### pending NAME 채택하기 (4.4.3.4.3)

commanding CF가 필요한 명령을 모두 마치고 Adopt Pending NAME(모드 7)을 보낼 때까지, target CF는 바뀐 NAME을 임시로 저장해 두어야 한다. 이 메시지를 받으면 pending NAME을 채택하고 필요한 초기화(reset)를 해야 하는데, 새 NAME으로 Address Claimed를 보내는 일이 여기에 든다. 그 NAME으로 주소 클레임에 성공하기 전에는 송신을 시작하거나 다시 시작하면 안 된다.

Adopt Pending NAME은 Global 주소로 보내도 된다. 덕분에 commanding CF는 CF 여럿을 하나씩 설정해 두었다가 모든 NAME을 한 번에 바꿀 수 있다.

#### 엉뚱한 CF의 NAME을 바꾸지 않으려면 (4.4.3.4.4)

commanding CF는 NM 메시지를 보내기 전에, 바꾸려는 CF가 누구이고 SA가 무엇인지 확인해야 한다. 그래도 빈틈은 남는다. target CF는 주소 클레임으로 언제든 새 SA를 얻을 수 있는데, 그때가 commanding CF가 Set Pending NAME을 보내는 때와 맞춰져 있지 않기 때문이다. 그사이 그 SA를 새로 얻은 CF가 있다면 명령은 엉뚱한 CF에게 간다. 모드 0에 원래 NAME 8바이트의 checksum을 넣는 것은 이런 일을 막으려는 것이다(4.4.3.3.1).

#### target CF가 지킬 규칙 (4.4.3.4.5)

target CF는 시키는 대로 무엇이든 바꿔서는 안 된다. 어떤 변경을 누구에게서 받아들일지에는 다음 규칙이 있다.

- 바꾸라고 표시된 필드마다, 바뀐 값이 뜻하는 동작을 실제로 할 수 있는지 확인한 다음에 받아들여야 한다.
- NM 메시지를 지원한다면 적어도 ECU instance와 function instance는 바꿀 수 있게 해야 한다.
- Set Pending NAME은 어느 CF가 보낸 것이든 받아들여도 된다.
- Adopt Pending NAME을 보낸 CF가, 자기가 가장 최근에 받아들인 Set Pending NAME을 보낸 CF와 같은지 확인해야 한다.

### 네트워크 오류 관리 (4.4.4)

네트워크 오류 관리는 CF가 주소를 얻지 못하는 것처럼 주소에 얽힌 오류를 찾아내는 일이다. CF가 스스로 나서야 하는 것은 아래의 두 가지다. 그 밖의 오류는 진단 툴이 Request for Address Claimed를 보내 응답을 살펴보면 찾아낼 수 있다(4.4.4.1). 한 주소를 둘이 클레임했거나 두 CF의 NAME이 겹친 것이 그런 오류다.

#### 주소를 클레임하지 못했을 때 (4.4.4.2)

SA를 클레임하려다 실패한 CF는 Cannot Claim Address를 보내야 한다(4.4.2.4). 그 뒤로는 주소를 얻지 못한 CF의 규칙(4.5.5)에 따라 동작한다.

#### 주소 위반 (4.4.4.3)

두 CF가 같은 SA를 쓰는 것을 **주소 위반**(address violation)이라고 한다. CF는 자기 SA를 단 메시지를 다른 곳에서 받았을 때 이것을 알아챈다. 그 메시지가 Address Claimed라면 NAME을 견주어 풀면 되지만(4.4.2.3), 다른 메시지라면 다음 두 가지를 해야 한다.

- Address Claimed를 Global 주소로 보낸다.
- SPN이 2000 + SA이고 FMI가 31인 진단 고장 코드(DTC)를 켠다.

SPN은 어디가 문제인지, FMI는 어떤 식으로 문제인지를 나타내는 번호다. SPN에 SA가 더해져 있어서 고장 코드만 보아도 겹친 주소를 알 수 있다. SA 129가 겹쳤다면 SPN은 2129다. FMI 31은 SPN이 가리키는 상태가 지금 있다는 뜻이고, DTC의 형식은 [Part 12 정리](/study/isobus/appendix-iso-part12)에 있다. 이 요구는 2판(ISO 11783-5:2011)에서 생겼다.

## 네트워크 초기화 (4.5)

### 주소를 얻는 순서 (4.5.1)

전원을 켠 CF는 다른 통신을 시작하기 전에 네트워크에서 하나뿐인 주소를 얻어야 한다. 아무 주소나 클레임하면 이미 그 주소를 쓰는 CF와 부딪힐 수 있으므로, 누가 쓰고 있는지 먼저 묻고 응답을 기다린 뒤에 클레임한다. self-configurable CF는 다음 두 순서 가운데 하나를 써야 한다.

첫째는 모두에게 물어 쓰이는 주소의 목록을 만드는 방법이다.

1. Request for Address Claimed를 Global 주소로 보낸다.
2. 적어도 250 ms + RTxD를 기다린다.
3. 기다리는 동안 받은 모든 Address Claimed의 SA를 저장한다.
4. 쓰이지 않는 주소로 Address Claimed를 보낸다. initial address를 아무도 클레임하지 않았으면 그 주소를 클레임해야 하고, 이미 클레임되어 있으면 쓰이지 않는 다른 주소를 클레임해야 한다.

둘째는 원하는 주소 하나만 물어보는 방법이다.

1. initial address를 받는 주소로 적어 Request for Address Claimed를 보낸다.
2. 적어도 250 ms + RTxD를 기다린다. 다 기다리기 전에 initial address를 클레임하는 Address Claimed를 받으면, 새 initial address를 골라 1번부터 되풀이해야 한다.
3. initial address로 Address Claimed를 보낸다.

새 initial address를 고르는 알고리즘은 CF마다 달라도 되지만, 고른 주소는 그 CF의 preferred address이거나 128~247에 있어야 한다. 클레임에 성공한 주소는 initial address로 저장해 다음부터 전원을 켤 때마다 써야 하고, preferred address를 배정받은 CF도 예외가 아니다.

self-configurable이 아닌 CF는 위의 순서에서 Request for Address Claimed를 빼도 된다. 그래도 다른 통신을 시작하기 전에 Address Claimed는 보내야 한다. 어떤 CF든 클레임하기 전에 늘 먼저 물어보는 것이 권장된다.

이렇게 해도 두 CF가 같은 주소를 클레임할 위험은 줄어들 뿐 없어지지 않는다. 결국 유효한 주소만 쓰이도록 보장하는 것은 4.5.2와 4.5.3의 요구사항이다.

주소를 얻는 순서는 2판(2011)에서 생겼다. 1판(2001)은 250 ms 대신 1.25 s를 기다리게 했다. 부팅 시간이 중요하지 않다면 250 ms보다 오래 기다리는 것이 좋은 관행으로 여겨진다.

### 주소 클레임 요구사항 (4.5.2)

초기화하는 동안 경합을 피하고, 겹친 주소를 찾아 없애려면 네 가지를 지켜야 한다.

1. CF는 초기화할 때, 그리고 NAME이나 주소를 바꾸라는 명령에 응답할 때 자기 주소를 클레임해야 한다. Commanded Address를 받았을 때는 이 클레임이 명령을 받아들였다는 확인이 된다. 이렇게 해야 CF마다 유효한 주소를 얻을 책임을 스스로 지고, 자기 클레임을 아직 듣지 못한 CF가 있어도 경합을 바르게 풀 수 있다.
2. Address Claimed의 받는 주소는 Global 주소(255)여야 한다. 네트워크의 모든 CF에 클레임을 알려야 하기 때문이다. 자기에게만 온 요청에는 요청한 CF에게만 응답하라는 ISO 11783-3의 규칙에서 벗어나는 예외다.
3. CF는 다른 CF가 보낸 Address Claimed와 자기가 보낸 것을 구별해야 한다.
4. 주소 클레임에 성공한 뒤 250 ms가 지나기 전에는 송신을 시작하거나 다시 시작하면 안 된다. Request for Address Claimed에 응답하는 것만 예외다.

넷째의 250 ms는 클레임이 성공했는지 지켜보는 250 ms(4.4.2.3)와 같은 시간으로 읽는다. 까닭은 마지막 절 "표준 안에서 엇갈리는 곳"에 적었다.

### 초기화의 그 밖의 요구사항 (4.5.3)

CF는 초기화하는 동안 다른 CF의 메시지도 듣는다. 무엇을 들었느냐에 따라 할 일이 정해져 있다.

주소를 묻는 요청을 들었을 때는 이렇게 한다.

- Global 주소로 온 Request for Address Claimed에는 Address Claimed로, 클레임에 실패했다면 Cannot Claim Address로 응답해야 한다.
- 자기 주소로 온 Request for Address Claimed에도 응답해야 하며, 이때도 응답은 Global 주소로 보내야 한다.
- 주소 클레임을 시도한 적이 없다면 응답하면 안 된다.

자기와 같은 SA를 적은 Address Claimed를 들었을 때는 NAME이 할 일을 가른다. 자기 NAME의 우선순위가 높으면(값이 작으면) Address Claimed를 보내야 한다. 낮으면 그 주소를 더 쓰지 말아야 하고, 이어서 Cannot Claim Address를 보내거나 다른 주소를 클레임해야 한다.

둘 가운데 무엇을 할지는 주소 구성 능력에 달렸다. self-configurable CF는 다른 주소를 골라 클레임해야 한다. non-configurable, service-configurable, command-configurable CF는 Cannot Claim Address를 보내야 한다. 확장 능력을 갖춘 self-configurable CF라면 다른 주소부터 찾는 것으로 읽는데, 그 까닭도 마지막 절에 적었다.

다른 CF가 주소를 잃는 것도 놓치지 말아야 한다. 그전에 통신하던 상대가 주소를 클레임하지 못하면, CF는 그 상대가 더는 통신할 수 없는 상태(disabled)가 된 것을 알아챌 수 있어야 한다. 상대가 보낸 Cannot Claim Address와, 그 주소를 차지한 우선순위 높은 CF의 Address Claimed가 그 단서다.

실패한 주소 클레임을 찾아내 해결하는 일은 서비스 툴에, 시스템에 따라서는 브리지에도 기대한다. 이런 장비는 Cannot Claim Address를 지켜보다가 장비를 쓰는 사람에게 문제를 알릴 수 있다.

### 메시지가 오가는 순서 (4.5.4)

#### 경합이 없을 때 (4.5.4.1)

다른 CF가 클레임하지 않는 주소 X를 클레임할 때는 다음 순서로 흘러간다.

1. SA에 254를 적어 Request for Address Claimed를 보낸다. 받는 주소는 255이거나 X다.
2. 적어도 250 ms + RTxD를 기다린다.
3. SA에 X를 적어 Address Claimed를 보낸다.
4. 250 ms를 기다린다.
5. X를 SA로 써서 다른 메시지를 보내기 시작한다.

모두에게 물었는데 X가 이미 쓰이고 있으면, 기다리는 동안 X를 클레임하는 Address Claimed가 다른 응답에 섞여 온다. CF는 기다림이 끝났을 때 쓰이지 않는 Q를 새 initial address로 골라 클레임하고, 250 ms 뒤부터 Q로 통신한다. 두 흐름을 나란히 그린 그림은 [14장](/study/isobus/14-name-management-init)에 있다.

initial address가 같은 self-configurable CF 둘이 함께 초기화하면, 기다림을 언제 마치느냐에 따라 셋 중 하나가 일어난다.

| 경우 | 상황 | 풀리는 방법 |
|---|---|---|
| a | 한쪽이 먼저 기다림을 마침 | 늦은 쪽이 다른 주소를 고름 |
| b | 함께 마쳤지만 한쪽이 조금 먼저 클레임 | NAME 비교(4.5.4.2) |
| c | 함께 마치고 동시에 클레임 | 시간을 두고 다시 보냄(4.5.4.3) |

a에서는 늦은 쪽이 아직 기다리는 동안 먼저 나온 클레임을 들으므로 경합 없이 끝난다. b에서는 서로의 클레임을 들은 뒤에 승패가 갈린다. c에서는 메시지끼리 부딪혀 네트워크 오류가 날 수 있다.

#### 경합이 생겼을 때 (4.5.4.2)

두 CF가 한 주소를 두고 경합하면 NAME의 숫자가 작은 CF, 곧 우선순위가 높은 CF가 주소를 가져야 한다. NAME은 self-configurable address 비트를 맨 앞에 둔 8바이트 값 하나로 다루는 것이 좋다. Address Claimed에 실린 8바이트를 통째로 견주어야 하지만, 그 덕분에 승패가 모호해지지 않는다. 예를 들어 function까지 모두 같은 CF 둘이 같은 주소를 요구한다면, function instance가 0인 쪽의 NAME이 더 작아서 주소를 얻는다.

풀리는 순서는 두 CF의 주소 구성 능력에 따라 다르다. A의 NAME이 B의 NAME보다 작다고 하고 세 조합을 보자.

둘 다 self-configurable이면, 둘이 X를 클레임한 뒤 서로의 클레임을 듣는다. A는 X로 Address Claimed를 한 번 더 보내 주소를 지키고, B는 다른 주소 Y를 클레임한다. B는 Y를 클레임한 지 250 ms가 지나면 통신을 시작한다. A가 언제부터 250 ms를 세는지는 표준 안에서 엇갈리므로 마지막 절에 따로 적었다.

A가 non-configurable이고 B가 self-configurable이면 누가 먼저 클레임했는지는 상관없다. B가 X를 먼저 클레임했더라도, 초기화를 마친 A가 X를 클레임하면 B는 Y를 클레임해 옮겨 간다. A와 B는 저마다 자기 클레임에서 250 ms가 지나면 통신을 시작한다.

둘 다 non-configurable이면 진 쪽은 갈 곳이 없다. A가 X를 클레임한 뒤에 B도 X를 클레임했다면, A가 다시 클레임하고 B는 RTxD를 기다린 다음 Cannot Claim Address를 보낸다. 거꾸로 B가 먼저 X를 클레임하고 A가 나중에 클레임했다면, B는 곧바로 진 것을 알고 RTxD를 기다린 다음 Cannot Claim Address를 보낸다.

#### 식별자가 똑같은 메시지 (4.5.4.3)

CAN에서는 여러 CF가 동시에 보내기 시작하면 식별자를 견주어 하나만 남긴다([5장](/study/isobus/05-can-arbitration)). 그런데 네트워크 관리에는 서로 다른 CF가 똑같은 식별자를 달게 되는 메시지가 셋 있다. Request for Address Claimed, Address Claimed, Cannot Claim Address다. 식별자로 가려지지 않으면 데이터까지 함께 나가고, 그 데이터가 서로 다르면 오류가 난다.

Request for Address Claimed는 두 CF가 NULL 주소로 동시에 보내도 데이터까지 똑같아서 문제가 되지 않는다. 그러나 같은 주소를 원하는 CF들이 Address Claimed를 동시에 보내면, 식별자는 같은데 데이터에 담긴 NAME이 달라 네트워크 오류가 날 수 있다. 여러 CF가 NULL 주소로 동시에 보낸 Cannot Claim Address에서도 같은 일이 생긴다.

데이터 링크 계층이 이런 오류를 찾아 알려 줄 수 있다면 다음과 같이 풀어도 된다. 클레임을 보낸 CF는 오류 정보를 지켜보다가, 네트워크 오류가 났으면 RTxD만큼 기다린 뒤 클레임을 다시 보낸다. 이를테면 A와 B가 X를 동시에 클레임해 거듭 충돌하면, 둘 다 오류가 쌓여 버스에서 빠지는 Bus Off 상태가 된다([6장](/study/isobus/06-can-error)). 그다음 RTxD가 짧았던 A가 먼저 X를 클레임하고, 아직 기다리던 B는 그것을 듣고 Y를 클레임한다.

### 주소를 얻지 못한 CF (4.5.5)

주소를 클레임하지 못한 CF는 다음 두 가지 말고는 어떤 메시지도 보내면 안 된다.

- Request for Address Claimed에 응답하는 Cannot Claim Address
- Commanded Address에 대한 응답

앞의 응답은 이렇게 나간다. 원하던 주소 X를 다른 CF가 쓰고 있어 주소를 얻지 못한 non-configurable CF가 있다고 하자. 누군가 Global 주소로 Request for Address Claimed를 보내면, 주소가 있는 CF들은 저마다 X, Y, Z를 클레임하는 Address Claimed로 응답한다. 주소가 없는 이 CF는 요청을 받은 때부터 RTxD만큼 기다렸다가, SA 254와 자기 NAME을 담은 Cannot Claim Address로 응답한다. 이 메시지끼리 충돌하면 4.5.4.3의 절차를 써야 한다.

전원을 껐다 켜면 주소 클레임을 다시 시도해도 된다.

## NAME을 만드는 예 (부속서 A)

부속서 A는 요구사항이 아니라 참고 자료다. NAME을 만드는 예 셋과, NAME과 주소를 짝지은 표의 쓰임이 실려 있다. 세 예의 필드를 이진수로 적으면 다음과 같다. 제조사마다 다른 manufacturer code와 identity number는 뺐다.

| 필드 | 엔진(A.1) | ABS(A.2) | 파종기(A.3) |
|---|---:|---:|---:|
| Self-configurable address | `0` | `0` | `1` |
| Industry group | `000` | `000` | `010` |
| Device class instance | `0000` | `0000` | `0000`, `0001` |
| Device class | `0000001` | `0000010` | `0000100` |
| Reserved | `0` | `0` | `0` |
| Function | `00000000` | `10000001` | 코드 미정 |
| Function instance | `00000` | `00000` | `00000`~`00111` |
| ECU instance | `000` | `000` | `000`, `001` |

Byte 8부터 네 바이트를 16진수로 옮기면 A.1은 `00 02 00 00`, A.2는 `00 04 81 00`이다. device class가 1과 2인데 Byte 7이 `02`와 `04`인 까닭은, 이 바이트의 맨 끝 비트를 Reserved가 차지해 device class가 한 자리 위로 올라가 있기 때문이다.

### 트랙터의 엔진 ECU (A.1)

엔진이 하나인 트랙터에서 엔진을 맡은 ECU다. industry group은 모든 산업에 공통인 0(global)으로 두었는데, 엔진처럼 function이 0~127에 있으면 다른 industry group을 써도 된다. device class는 트랙터(1), function은 엔진(0)이다. 첫째 장치이고 엔진도 ECU도 하나뿐이라서 instance 필드는 모두 0이다.

### 트레일러의 ABS ECU (A.2)

도로를 달리는 대형 트랙터가 첫째 트레일러를 끌고 있고, 그 트레일러에서 바퀴가 잠기지 않게 하는 ABS를 맡은 ECU다. 주소를 스스로 옮기지 못하므로 맨 앞 비트가 0이다. device class는 트레일러(2)이고, 첫째 트레일러라서 device class instance는 0이다. function 129는 트레일러의 ABS를 뜻하는데, 128 이상이므로 device class가 다르면 뜻도 달라진다. ABS와 ECU가 하나씩이라 나머지 instance 필드도 0이다.

### 줄마다 유도하는 파종기 두 대 (A.3)

instance 필드 셋을 모두 쓰는 예다. 파종기 두 대를 연결했고, 파종기마다 여덟 줄을 따로 유도(row guidance)하며, 줄 하나를 ECU 두 대가 맡는다. 농업 작업기이므로 self-configurable이라고 보고 맨 앞 비트를 1로 둔다. industry group은 농업 장비(2), device class는 파종기(4)다. 몇 번째인지는 세 필드에 나눠 적는다.

- device class instance: 첫째 파종기는 0, 둘째 파종기는 1
- function instance: 첫째 줄부터 여덟째 줄까지 0~7
- ECU instance: 줄마다 0과 1

이 세 필드만으로 2 × 8 × 2 = 32개의 CF가 모두 구별된다. 둘째 파종기의 여덟째 줄을 맡은 둘째 ECU라면 차례로 `0001`, `00111`, `001`이다. 여기에 더해 identity number도 CF마다 다르다. 줄 유도를 뜻하는 function 코드는 표준을 낼 때 정해지지 않아서 예에도 비어 있다.

### 주소와 NAME의 대응표 (A.4)

Request for Address Claimed의 응답을 모으면, 어느 주소를 어떤 NAME이 쓰는지 적은 대응표(address-to-NAME association table)를 만들 수 있다. 중요한 기능의 주소를 확인하려는 CF가 이런 표를 쓴다. 이를테면 구동계의 엔진이 주소 0에 있는지 확인해 두면, 변속기가 보내는 토크와 속도 제어 메시지가 맞는 곳으로 간다.

확인할 주소가 몇 개뿐인 CF는 그 주소로 요청해도 되고, 네트워크의 모든 CF를 살피는 진단 툴이라면 Global 주소로 요청해도 된다.

## 표준 안에서 엇갈리는 곳

표준의 두 곳이 서로 달라 하나를 골라야 하는 자리와, 표준이 끝까지 정해 두지 않은 자리를 모았다. 다른 제조사의 장치와 함께 쓸 때 어긋나기 쉬우므로, 상대가 어느 쪽을 따르는지 확인한다.

### 250 ms를 한 번 세는가, 두 번 세는가 (4.4.2.3과 4.5.2)

4.4.2.3은 Address Claimed를 보낸 뒤 250 ms 동안 경합이 없어야 성공이라고 하고, 4.5.2는 성공한 뒤 250 ms가 지나야 송신을 시작할 수 있다고 한다. 글자대로 더하면 500 ms를 기다려야 한다. 그런데 경합이 없을 때의 흐름(4.5.4.1)은 Address Claimed를 보낸 지 250 ms 만에 다른 메시지를 보내기 시작한다. 이 페이지와 본문 장은 이 흐름을 따라 둘을 같은 250 ms로 읽는다.

### 이긴 CF는 250 ms를 다시 세는가 (4.4.2.3과 4.5.4.2)

4.4.2.3대로라면 250 ms 안에 경합하는 클레임을 받은 CF는 아직 성공한 것이 아니다. 그런데 self-configurable CF 둘이 경합하는 흐름(4.5.4.2)에서 이긴 CF는 중간에 Address Claimed를 한 번 더 보내고도, 첫 클레임에서 250 ms가 지나자 바로 통신을 시작한다. 다시 보낸 클레임부터 250 ms를 세면 두 곳을 모두 지킬 수 있고, [13장](/study/isobus/13-j1939-address-claim)의 시간 계산도 그렇게 센다.

### 쓰이고 있는 initial address를 두고 다투는가 (4.2.3과 4.5.1)

4.2.3은 self-configurable CF가 경합에서 졌을 때만 initial address를 바꿔야 한다고 한다. 4.5.1은 그 주소가 이미 클레임되어 있으면 다른 주소를 고르게 하면서 NAME을 견주라는 말은 하지 않는다. 4.5.1을 따르면 NAME이 더 작은 CF라도 먼저 온 CF의 주소를 빼앗지 않고 비켜 간다. 전원을 켠 뒤에 할 일을 차례대로 정한 쪽이 4.5.1이므로 이쪽을 따르는 것이 자연스럽다(추론). 쓰던 주소를 빼앗기는 일은 그래도 생긴다. non-configurable CF는 묻지 않고 클레임해도 되고, 물었더라도 갈 곳이 그 주소뿐이기 때문이다.

### 주소를 얻지 못한 CF가 보내도 되는 메시지 (4.4.2.4와 4.5.5)

두 곳 모두 Cannot Claim Address 말고는 보내지 못하게 하면서 예외를 하나씩 두었는데, 그 예외가 서로 다르다. 4.4.2.4는 Request for Address Claimed를, 4.5.5는 Commanded Address에 대한 응답을 예외로 적었다. 둘을 합쳐 읽어야 표준의 나머지와 맞는다. 4.4.1은 NULL 주소로 Request for Address Claimed를 보낼 수 있다고 하고, 4.4.2.5는 Commanded Address를 받아들인 CF에게 새 주소로 Address Claimed를 보내라고 하기 때문이다.

### 확장 능력이 있는 CF가 주소를 잃었을 때 (4.4.2.4와 4.5.3)

주소를 쓸 수 없게 됐을 때 할 일을 4.5.3은 능력마다 정해 두었다. service-configurable CF와 command-configurable CF는 Cannot Claim Address를 보내고, self-configurable CF는 다른 주소를 찾아야 한다. 그런데 두 가지 능력을 함께 가진 CF는 무엇을 해야 하는지 이 절만으로는 알 수 없다. 4.4.2.4는 Cannot Claim Address를 self-configurable 능력이 없거나 빈 주소가 없는 CF가 보내는 메시지로 정했으므로, 다른 주소부터 찾는 쪽이 맞다.

### 응답에 싣는 NAME과 qualifier flag (4.4.3.2와 4.4.3.3.3)

4.4.3.2는 NM 메시지의 배치를 정하면서, commanded 파라미터에는 qualifier flag가 0일 때만 값을 넣고 1이면 모두 1로 채우라고 한다. 그런데 모드 1~3의 응답은 flag가 모두 1이면서 commanded 파라미터는 NAME의 값으로 채워야 한다(4.4.3.3.3). 앞의 규칙을 모든 모드에 적용하면 이런 응답은 나올 수 없으므로, flag로 필드를 고르는 모드 0과 8에만 해당하는 규칙으로 읽는다. 받는 쪽도 모드 1~3에서는 flag를 보지 말고 NAME을 그대로 읽어야 한다(추론).

### 채택을 거절할 때의 응답 (4.4.3.3.1과 4.4.3.3.3)

error code 0은 채택하라고 한 CF가 pending NAME을 맡긴 CF와 다를 때 쓰는 값이다. 그런데 error code를 싣는 모드 4는 Set Pending NAME이나 Request Pending NAME이 실패했을 때의 응답으로만 정의되어 있다. 채택을 거절한 target CF가 모드 4를 보내야 하는지, Global 주소로 온 Adopt Pending NAME에도 그래야 하는지는 정해져 있지 않다. commanding CF는 모드 4가 오지 않았다고 채택된 것으로 보지 말고, 새 NAME을 담은 Address Claimed가 왔는지 확인하는 편이 안전하다(추론).

### 거절할 때 qualifier flag의 뜻 (4.4.3.3.2와 4.4.3.4.2)

모드 4에서 flag를 1로 하는 필드를 4.4.3.3.2는 오류를 일으킨 필드라고 하고, 4.4.3.4.2는 바꿀 수 없는 필드라고 한다. 바꿀 수 없지만 이번에 바꾸라고 하지도 않은 필드라면 두 곳의 값이 달라진다. commanding CF가 자기가 바꾸려던 필드의 flag만 보면 어느 쪽으로 만든 target CF와도 맞는다(추론).

### non-configurable의 뜻 (4.2.2와 ISO 11783-1:2017 3.41)

Part 5에서 non-configurable은 주소 클레임을 하는 동안 initial address를 바꿀 수 없다는 뜻이다. 확장 능력을 함께 갖추면 서비스 기사나 Commanded Address가 주소를 바꿀 수 있다. 그런데 Part 1의 용어 정의는 어떤 방법으로도 바꿀 수 없는 주소라고 적었다. NAME의 맨 앞 비트가 0인 CF라도 주소가 언제나 그대로라고 믿으면 안 된다(추론).

### 필드의 의존 관계와 범위 (4.3.2와 4.4.3.3.4)

device class instance의 뜻이 어느 필드에 달렸는지가 다르게 적혀 있다. 필드의 정의는 industry group이라고 하고, 의존 관계를 그린 그림은 device class라고 한다. device class부터가 industry group에 달려 있으므로, 둘을 함께 보면 어느 쪽으로 읽어도 맞는다.

function의 범위도 두 곳이 다르다. NAME의 정의는 253까지만 뜻을 정했는데, NM 메시지로는 254까지 넣을 수 있다. 254가 무슨 뜻인지는 표준에 없으므로, 받는 쪽은 모르는 기능으로 다루는 편이 안전하다(추론).

### 부속서 A의 industry group (A.1과 A.2)

두 예는 industry group을 똑같이 0으로 적어 놓고, A.1에서는 공통(global), A.2에서는 도로용(on-highway)이라고 부른다. isobus.net의 목록에서 뽑은 [Wireshark의 코드표](https://github.com/wireshark/wireshark/blob/release-4.6/epan/dissectors/packet-isobus-parameters.h)를 보면 0이 공통이고 도로용은 1이다. 도로용 트랙터와 트레일러의 device class도 0이 아니라 1에 등록되어 있다. 두 예는 필드를 이어 붙이는 방법을 보이는 데만 쓰고, 실제 코드는 데이터베이스에서 찾는다.

### 요구의 세기와 참조 번호

- NM 메시지에서 쓰지 않는 필드를 모두 1로 채우는 일은 4.4.3.2 안에서 한 번은 권고로, 한 번은 요구로 적혀 있다. 센 쪽을 따르면 약한 쪽도 만족한다.
- 식별자가 똑같은 메시지가 충돌했을 때의 절차(4.5.4.3)는 따라도 되는 것으로 적혀 있는데, Cannot Claim Address가 충돌했을 때는 그 절차를 써야 한다(4.5.5).
- 4.3.2는 NAME의 우선순위 비교와 NM 메시지를 모두 4.5.3에서 찾으라고 한다. 앞의 것은 4.5.4.2에, 뒤의 것은 4.4.3에 있다.

::: tip 핵심 정리
- NAME은 CF마다 하나씩 붙는 64비트 이름이고 한 네트워크 안에서 겹치면 안 된다. 주소는 전원을 켤 때마다 바뀔 수 있으므로, 상대가 하는 일은 주소가 아니라 NAME으로 확인해야 한다.
- ISO 11783을 따르는 CF는 스스로 주소를 옮길 수 있어야 한다(self-configurable). 주소는 배정받은 preferred address나 128~247에서 고르고, 클레임에 성공한 주소는 저장해 다음부터 전원을 켤 때 써야 한다.
- 전원을 켜면 먼저 Request for Address Claimed로 묻고, 적어도 250 ms + RTxD를 기다린 뒤 Address Claimed를 보낸다. 그 뒤 250 ms 동안 경합하는 클레임이 없어야 다른 메시지를 보낼 수 있다.
- 두 CF가 같은 주소를 클레임하면 NAME의 숫자가 작은 쪽이 주소를 갖는다. 진 쪽은 다른 주소를 클레임하고, 그럴 수 없으면 SA 254로 Cannot Claim Address를 보낸다.
- 실행 중에 NAME을 바꿀 때는 NM 메시지의 모드 0으로 새 값을 맡기고 모드 7로 채택하게 한다. identity number는 바꿀 수 없고, NAME이 바뀐 CF는 주소 클레임에 다시 성공해야 송신할 수 있다.
- 자기 SA가 적힌 남의 메시지를 받았는데 Address Claimed가 아니라면 주소 위반이다. Address Claimed를 모두에게 보내고, SPN이 2000 + SA이고 FMI가 31인 고장 코드를 켜야 한다.
:::
