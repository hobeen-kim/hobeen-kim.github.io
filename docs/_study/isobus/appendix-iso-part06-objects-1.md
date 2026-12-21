---
title: "표준 정리: Part 6 코드표와 기본 오브젝트"
description: "VT 화면을 이루는 오브젝트의 타입, 이벤트, 색, 메시지 번호와, 마스크, 키, 버튼, 입력과 출력 필드, 도형, 그래프, 그림, 변수의 레코드 바이트를 정리한다."
date: 2026-12-21
tags: [ISOBUS, ISO11783, 표준정리]
prev: /study/isobus/appendix-iso-part06
next: /study/isobus/appendix-iso-part06-objects-2
---

# ISO 11783-6: 코드표와 기본 오브젝트 정리

::: info 이 문서에 대해
ISO 11783-6:2018(4판)을 학습 목적으로 다시 정리한 비공식 요약이다. 규범으로 판단해야 할 때는 표준 문서를 확인한다.
:::

트랙터 운전석에는 여러 작업기가 함께 쓰는 화면이 있다. 이것이 VT(Virtual Terminal)다. 작업기는 VT에 완성된 그림을 보내지 않고, 글자 한 줄, 숫자 칸, 버튼 같은 부품을 바이트로 적어 한 묶음으로 보낸다. 부품 하나를 오브젝트, 묶음 전체를 오브젝트 풀이라고 한다. VT는 풀을 읽어 화면을 조립하고, 화면이 뜬 뒤에 작업기는 바뀐 것만 명령으로 알린다.

이 페이지는 그 오브젝트를 바이트로 읽거나 쓸 때 펼쳐 보는 자료다. ISO 11783-6의 부속서 A와 부속서 B의 앞부분을 표준의 절 순서대로 담고, 제목의 괄호 안에 절 번호를 적었다. 부속서 A에는 오브젝트, 이벤트, 색, 메시지에 붙은 번호가 모여 있다. 부속서 B는 오브젝트를 하나씩 정의하는데, 그 가운데 화면을 만드는 데 기본이 되는 24가지(B.1~B.13)를 여기에 실었다. 오브젝트 풀을 처음 배운다면 [32장](/study/isobus/32-vt-object-pool-basics)과 [33장](/study/isobus/33-vt-object-records)을 먼저 읽는다.

Part 6의 나머지는 네 페이지에 나뉘어 있다.

- [VT의 동작](/study/isobus/appendix-iso-part06): 경보, 운전자 입력, 글자 그리기처럼 VT가 지키는 규칙(1~4절)
- [속성, 창, 확장 오브젝트](/study/isobus/appendix-iso-part06-objects-2): 나머지 오브젝트(B.14~B.29)
- [전송, 기술 데이터, 저장, 명령](/study/isobus/appendix-iso-part06-commands): 풀을 보내고 오브젝트를 바꾸는 메시지(C~F)
- [상태, 활성화, 보조 입력, 문자 집합](/study/isobus/appendix-iso-part06-messages): VT의 상태와 운전자의 조작을 알리는 메시지(G~K)

글 속의 괄호 안에 적은 번호는 그 규칙을 정한 절이다. 다른 페이지에 있는 절에는 링크를 걸었다.

문장 끝을 보면 표준이 얼마나 강하게 요구하는지 알 수 있다. "해야 한다"와 "안 된다"는 반드시 지킬 요구(shall)이고, "좋다"와 "권장된다"는 권고(should), "해도 된다"는 허용(may)이다.

오브젝트 하나를 바이트로 적은 것을 레코드라고 한다. 이 페이지는 바이트를 1부터, 비트를 0부터 센다. 그래서 레코드의 첫 바이트가 Byte 1이고, 바이트에서 가장 낮은 자리가 Bit 0이다. 비트마다 뜻이 다른 속성에는 표에 비트의 값도 함께 적었다. 켤 비트의 값을 모두 더하면 그 바이트에 적을 수가 된다.

버전은 VT가 이 표준의 어느 판을 따르는지 나타내는 번호이고, 4판은 버전 6이다. 표에 "버전 4부터"라고 적은 것은 버전 4에서 생겨 그 뒤로도 있다는 뜻이다. NULL은 65535(`0xFFFF`)이며 가리키는 오브젝트가 없다는 뜻이다.

::: details 이 페이지의 차례
[[toc]]
:::

## 오브젝트, 이벤트, 색, 메시지의 번호 (부속서 A)

오브젝트 풀과 메시지에는 이름 대신 번호가 적혀 있다. 그 번호가 무엇을 가리키는지 찾는 표를 여기에 모았다.

### 오브젝트 타입 (A.1.1)

오브젝트의 종류는 Type이라는 1바이트 번호로 나타낸다. 종류마다 속성과 동작이 정해져 있어서, VT는 이 번호를 보고 뒤따르는 바이트를 어떤 규칙으로 읽을지 안다. 아래에 나오는 오브젝트는 VT가 모두 다룰 수 있어야 한다. 기능을 지원하지 않는 오브젝트라도 바이트를 해석하는 일(파싱)까지는 해야 한다는 뜻이다. 레코드에는 전체 길이가 적혀 있지 않아서, 하나라도 해석하지 못하면 다음 오브젝트가 어디서 시작하는지 알 수 없기 때문이다(추론).

번호는 쓰임에 따라 다섯 표로 나눴다. 버전 칸에는 그 오브젝트가 처음 들어간 버전을 적었고, `-`는 버전을 가리지 않는다는 뜻이다. 먼저 화면의 뼈대와 키다.

| Type | 오브젝트 | 하는 일 | 버전 |
|---:|---|---|---|
| 0 | Working Set | 작업기를 대표 | - |
| 1 | Data Mask | 평소에 보는 화면 한 장 | - |
| 2 | Alarm Mask | 경보 화면 한 장 | - |
| 3 | Container | 오브젝트의 묶음 | - |
| 4 | Soft Key Mask | 화면에 딸린 키의 묶음 | - |
| 5 | Key | 소프트 키 하나 | - |
| 6 | Button | 화면 안에 놓는 버튼 | - |
| 34 | Window Mask | VT가 띄우는 작은 창 | 버전 4부터 |
| 35 | Key Group | Key의 묶음 | 버전 4부터 |

Working Set은 작업기 쪽에서 VT를 함께 쓰는 CF의 묶음이고, CF(Control Function)는 버스에서 주소 하나를 쓰는 기능 단위다. 풀은 Working Set마다 하나씩 만들며, 그 묶음을 대표하는 Working Set 오브젝트가 풀에 꼭 하나 들어 있어야 한다.

이름이 Mask로 끝나는 오브젝트를 마스크라고 부르며, 저마다 화면의 한 영역을 맡는다. 활성화하는 쪽은 종류에 따라 달라서, Data Mask는 작업기가, Window Mask는 VT가 활성화한다.

다음은 값을 넣거나 보여 주는 칸과, 그 값을 보관하는 변수다.

| Type | 오브젝트 | 하는 일 | 버전 |
|---:|---|---|---|
| 7 | Input Boolean | TRUE나 FALSE 입력 | - |
| 8 | Input String | 문자열 입력 | - |
| 9 | Input Number | 정수나 실수 입력 | - |
| 10 | Input List | 목록에서 하나 고르기 | - |
| 11 | Output String | 문자열 표시 | - |
| 12 | Output Number | 정수나 실수 표시 | - |
| 21 | Number Variable | 부호 없는 32비트 정수 보관 | - |
| 22 | String Variable | 고정 길이 문자열 보관 | - |
| 37 | Output List | 목록의 항목 하나 표시 | 버전 4부터 |

문자열과 숫자, 목록은 입력용과 출력용이 짝을 이룬다. Input Boolean에는 출력용 짝이 없다.

도형과 그래프, 그림은 운전자에게 보여 주기만 한다.

| Type | 오브젝트 | 하는 일 | 버전 |
|---:|---|---|---|
| 13 | Output Line | 선 | - |
| 14 | Output Rectangle | 사각형 | - |
| 15 | Output Ellipse | 타원, 원 | - |
| 16 | Output Polygon | 다각형 | - |
| 17 | Output Meter | 바늘이 도는 계기 | - |
| 18 | Output Linear Bar Graph | 곧은 막대그래프 | - |
| 19 | Output Arched Bar Graph | 휜 막대그래프 | - |
| 20 | Picture Graphic | 비트맵 그림 | - |
| 36 | Graphics Context | 명령으로 그리는 그림판 | 버전 4부터 |
| 44 | Animation | 간단한 애니메이션 | 버전 5부터 |
| 46 | Graphic Data | 그림 데이터 정의 | 버전 6부터 |
| 48 | Scaled Graphic | 그림의 크기를 바꿔 표시 | 버전 6부터 |

Graphic Data는 PNG 데이터만 담는 오브젝트라 화면에 바로 놓지 못하고, Scaled Graphic이 참조해 보여 준다([B.27](/study/isobus/appendix-iso-part06-objects-2), [B.28](/study/isobus/appendix-iso-part06-objects-2)).

글꼴이나 선 굵기처럼 여러 오브젝트가 함께 쓰는 설정은 속성 오브젝트에 따로 적어 두고 참조한다. 색과 이름표에 관한 설정도 이 묶음에 든다.

| Type | 오브젝트 | 하는 일 | 버전 |
|---:|---|---|---|
| 23 | Font Attributes | 글꼴 설정 | - |
| 24 | Line Attributes | 선 설정 | - |
| 25 | Fill Attributes | 채우기 설정 | - |
| 26 | Input Attributes | 넣을 수 있는 문자 목록 | - |
| 38 | Extended Input Attributes | 넣을 수 있는 WideChar 목록 | 버전 4부터 |
| 39 | Colour Map | 색 번호 대응표 | 버전 4부터 |
| 40 | Object Label Reference List | 오브젝트의 이름표 | 버전 4부터 |
| 45 | Colour Palette | 색 팔레트 | 버전 6부터 |
| 47 | Working Set Special Controls | 대응표와 팔레트 특수 설정 | 버전 6부터 |

23~25번은 다른 오브젝트가 참조해야만 쓰이고, 26번과 38번은 입력 필드만 참조할 수 있다. 38번에 나오는 WideChar는 2바이트로 적는 유니코드 문자다.

마지막은 다른 오브젝트를 가리키는 포인터, 명령을 모아 둔 Macro, 보조 입력이다.

| Type | 오브젝트 | 하는 일 | 버전 |
|---:|---|---|---|
| 27 | Object Pointer | 다른 오브젝트를 가리킴 | - |
| 28 | Macro | 이벤트에 실행할 명령 모음 | - |
| 29 | Auxiliary Function Type 1 | 보조 기능(옛 방식) | - |
| 30 | Auxiliary Input Type 1 | 보조 입력(옛 방식) | - |
| 31 | Auxiliary Function Type 2 | 보조 기능 | 버전 3부터 |
| 32 | Auxiliary Input Type 2 | 보조 입력 | 버전 3부터 |
| 33 | Auxiliary Control Designator | 31번이나 32번을 가리킴 | 버전 3부터 |
| 41 | External Object Definition | 남이 참조해도 되는 목록 | 버전 5부터 |
| 42 | External Reference NAME | 참조할 상대의 NAME | 버전 5부터 |
| 43 | External Object Pointer | 다른 풀의 오브젝트를 가리킴 | 버전 5부터 |

Macro의 명령은 이벤트가 일어날 때 실행되고, 작업기가 직접 실행시킬 수도 있다. 버전 4부터는 Execute Macro 명령을 쓰고, 버전 5부터는 번호가 255보다 큰 매크로까지 실행하는 Execute Extended Macro 명령도 쓴다.

보조 입력(Auxiliary Control)은 조이스틱 같은 장치의 입력을 작업기의 기능에 짝짓는 방법이다. Auxiliary Function 오브젝트는 작업기의 기능을, Auxiliary Input 오브젝트는 장치의 입력을 나타낸다. 둘 다 운전자에게 보일 그림(designator)과 종류를 담고, 입력 쪽은 키 번호도 담는다. Type 1은 VT가 가진 보조 입력 설정 화면에서만 쓰던 옛 방식이다. 33번의 전체 이름은 Auxiliary Control Designator Type 2 Object Pointer다.

버전이 맞는 VT라도 기능까지 지원하지 않는 오브젝트가 있다. Window Mask, Key Group, Graphics Context, Colour Map은 선택 기능이어서, 버전 4 이상인 VT라도 파싱은 해야 하지만 기능은 없을 수 있다. 이 가운데 Graphics Context와 Colour Map은 버전 6부터 필수가 되었다([B.17](/study/isobus/appendix-iso-part06-objects-2), [B.18](/study/isobus/appendix-iso-part06-objects-2)). 작업기는 Get Supported Objects 메시지로 VT가 무엇을 지원하는지 물어볼 수 있다([D.14](/study/isobus/appendix-iso-part06-commands)). Auxiliary Function Type 1과 Auxiliary Input Type 1은 버전 3부터 VT가 옛 풀과 호환되도록 파싱만 하고 기능은 지원하지 않는다.

표에 없는 번호 가운데 49~239와 255는 나중에 쓰려고 예약해 두었다. 255는 VT가 지원하는 오브젝트를 늘어놓는 응답에서 목록의 끝을 알리는 값으로도 쓰인다([D.15](/study/isobus/appendix-iso-part06-commands)). 240~254는 제조사가 따로 정의하는 오브젝트(Manufacturer Defined Objects)의 자리이고 버전 4 이상인 VT가 지원한다. 이런 오브젝트는 다른 제조사의 VT에 보내지 않는 것이 좋다. VT는 정의를 모르는 오브젝트를 파싱할 수 없어 풀을 거부할 수도 있다([4.6.24](/study/isobus/appendix-iso-part06)).

### 속성 번호와 데이터 타입 (A.1.2)

오브젝트의 속성에는 AID(Attribute ID)라는 번호가 붙어 있고, 명령으로 속성을 바꾸거나 읽을 때 이 번호로 가리킨다. 이 페이지의 표에서 AID가 `[4]`처럼 대괄호 안에 있으면 읽기 전용이라, Get Attribute Value 메시지로 읽을 수만 있다. 이 메시지는 버전 4부터 있다. 대괄호가 없는 속성은 Change Attribute 명령으로 바꿀 수도 있다. AID 칸이 `-`이면 번호가 없는 칸이므로 두 방법을 모두 쓸 수 없다.

읽기 전용이라고 해서 값이 늘 고정된 것은 아니다. 그 속성만 바꾸는 명령이 따로 있는 경우가 많다. 예를 들어 Container의 Width `[1]`은 Change Size 명령으로 바꾼다.

AID 뒤에 버전이 적혀 있으면 그 번호를 그 버전부터 쓸 수 있다는 뜻이다. 속성의 바이트는 그 전 버전의 레코드에도 있으므로, 버전이 달라도 뒤따르는 바이트의 자리는 밀리지 않는다.

속성에 담기는 값의 타입은 일곱 가지다.

| 타입 | 크기 | 담는 값 |
|---|---|---|
| Boolean | 1바이트 | TRUE(1)나 FALSE(0) |
| Byte | 1바이트 | 정수, 부호는 있거나 없음 |
| Bitmask | 1바이트 | 뜻이 다른 비트 8개 |
| Integer | 1, 2, 4바이트 | 정수, 부호는 있거나 없음 |
| Float | 4바이트 | IEEE 754-1985 32비트 부동소수점 |
| Array | 정해진 길이 | 1바이트 부호 없는 정수의 나열 |
| String | 가변 | Char나 WideChar 0개 이상 |

String의 길이를 적는 Length는 언제나 바이트 수다. 글자 하나를 2바이트로 적는 WideChar 문자열에서는 Length가 글자 수보다 크다.

### 부모와 자식 (A.1.3)

풀의 오브젝트는 담고 담기는 관계로 이어져 계층을 이룬다([4.6.1.3](/study/isobus/appendix-iso-part06)). 담는 쪽이 부모, 담긴 쪽이 자식이고, 자식도 다른 오브젝트를 담으면 그 오브젝트의 부모가 된다. 아무 오브젝트나 담을 수 있는 것은 아니다. 부모마다 담을 수 있는 자식과, 그 조합을 쓸 수 있는 가장 낮은 버전이 정해져 있다.

계층이 깊어지면 위쪽 부모의 규칙이 먼저다. 예를 들어 Container는 입력 필드를 담을 수 있지만 Alarm Mask는 담을 수 없으므로, Alarm Mask에 넣은 Container에는 입력 필드를 담을 수 없다. Object Pointer를 거쳐도 마찬가지다. 포인터가 가리키는 오브젝트는 그 포인터를 담은 부모가 담을 수 있는 것이어야 한다.

자식의 종류가 많아서, 뒤의 표에서는 규칙이 같은 것끼리 묶어 다음과 같이 부른다.

- 글자, 숫자, 그림: Output String, Output Number, Picture Graphic
- 도형: Output Line, Output Rectangle, Output Ellipse, Output Polygon
- 계기, 막대그래프: Output Meter, Output Linear Bar Graph, Output Arched Bar Graph
- 입력 필드: Input Boolean, Input String, Input Number, Input List
- 보조 입력 Type 2: Auxiliary Function Type 2, Auxiliary Input Type 2

표의 버전 2는 버전 2부터 담을 수 있다는 뜻이고, `-`는 담을 수 없다는 뜻이다. 먼저 화면을 이루는 부모다.

| 자식 | Data Mask, Container | Alarm Mask | Window Mask, Output List |
|---|---|---|---|
| 글자, 숫자, 그림 | 버전 2 | 버전 2 | 버전 4 |
| 도형 | 버전 2 | 버전 2 | 버전 4 |
| 계기, 막대그래프 | 버전 2 | 버전 2 | 버전 4 |
| Output List, Graphics Context | 버전 4 | 버전 4 | 버전 4 |
| Animation | 버전 5 | 버전 5 | 버전 5 |
| Scaled Graphic | 버전 6 | 버전 6 | 버전 6 |
| Container, Object Pointer | 버전 2 | 버전 2 | 버전 4 |
| External Object Pointer | 버전 5 | 버전 5 | 버전 5 |
| Button, 입력 필드 | 버전 2 | - | 버전 4 |
| Working Set | 버전 3 | 버전 3 | 버전 4 |
| 보조 입력 Type 2 | 버전 3 | 버전 3 | 버전 6 |
| 보조 입력 포인터(33번) | 버전 3 | 버전 3 | 버전 4 |

이 부모들 가운데 Alarm Mask만 Button과 입력 필드를 담지 못한다. 경보 화면에서는 운전자가 값을 넣거나 화면 안의 버튼을 누를 수 없다는 뜻이다.

Working Set, Key, Button, Input List는 담을 수 있는 것이 더 적다. 표에 없는 자식은 넷 다 담을 수 없다.

| 자식 | Working Set | Key, Button | Input List |
|---|---|---|---|
| 글자, 숫자, 그림 | 버전 2 | 버전 2 | 버전 2 |
| 도형 | 버전 2 | 버전 2 | 버전 4 |
| 계기, 막대그래프 | 버전 4 | 버전 4 | 버전 4 |
| Output List, Graphics Context | 버전 4 | 버전 4 | 버전 4 |
| Animation | - | 버전 5 | - |
| Scaled Graphic | 버전 6 | 버전 6 | 버전 6 |
| Container, Object Pointer | 버전 4 | 버전 2 | 버전 4 |
| External Object Pointer | - | 버전 5 | 버전 5 |
| Working Set | - | 버전 4 | 버전 4 |

보조 입력과 이름표, Animation도 그림이 될 오브젝트를 담는다. 가운데 열은 Object Label Reference List가 이름표에 붙이는 그림이다.

| 자식 | 보조 입력 Type 2 | 이름표의 그림 | Animation |
|---|---|---|---|
| 글자, 숫자, 그림 | 버전 3 | 버전 4 | 버전 5 |
| 도형 | 버전 3 | 버전 4 | 버전 5 |
| 계기, 막대그래프 | 버전 3 | 버전 4 | 버전 5 |
| Output List, Graphics Context | 버전 4 | 버전 4 | 버전 5 |
| Scaled Graphic | 버전 6 | 버전 6 | 버전 6 |
| Container, Object Pointer | 버전 3 | 버전 4 | 버전 5 |

남은 부모는 담을 수 있는 것이 몇 가지뿐이다.

- Soft Key Mask는 Key와 Object Pointer를 버전 2부터, External Object Pointer를 버전 5부터 담는다.
- Key Group은 Key와 Object Pointer를 버전 4부터, External Object Pointer를 버전 5부터 담는다.
- Auxiliary Function Type 1과 Auxiliary Input Type 1은 글자, 숫자, 그림, 도형을 버전 2부터 담는다.

Object Label Reference List는 어떤 오브젝트에 어떤 이름표를 붙일지 적은 목록이라, 이름표를 붙일 대상에는 모든 종류를 적을 수 있다. 45~48번은 버전 6부터 적을 수 있다. 21~30번, 33번, 38~44번은 버전 5부터이고, 나머지는 모두 버전 4부터다.

### 이벤트 (A.2)

이벤트는 오브젝트에 일어나는 일이다. 화면에 나타나고, 값이 바뀌고, 키가 눌리는 것이 모두 이벤트다. 이벤트마다 Event ID라는 번호가 있어서, 레코드에 이 번호와 매크로의 번호를 짝지어 적어 두면 그 일이 일어날 때 VT가 매크로를 실행한다. 어떤 오브젝트에 어떤 이벤트가 일어나고 그때 VT가 무엇을 하는지는 뒤의 각 오브젝트에 적었다.

먼저 활성 상태와 보임에 관한 이벤트다.

| Event ID | 이벤트 | 일어나는 때 |
|---:|---|---|
| 1 | On Activate | Working Set이 활성이 될 때 |
| 2 | On Deactivate | Working Set이 비활성이 될 때 |
| 3 | On Show | 화면에 보이게 될 때 |
| 4 | On Hide | 화면에서 사라질 때 |
| 5 | On Enable | 입력을 받을 수 있게 될 때 |
| 6 | On Disable | 입력을 받을 수 없게 될 때 |

On Show와 On Hide를 일으키는 것은 오브젝트에 따라 다르다. Container에서는 Hide/Show Object 명령이 일으키고, 마스크에서는 그 마스크가 화면에 나타나거나 화면에서 치워질 때 일어난다. On Enable과 On Disable은 입력 오브젝트의 이벤트로, 운전자는 enable된 입력 오브젝트로만 옮겨 갈 수 있다. Animation에서는 움직임을 켜고 끄는 때를 뜻한다.

이미 보이는 오브젝트가 다시 그려지는 On Refresh도 이벤트다. 다만 여기에는 매크로를 걸 수 없어서 번호가 없다.

작업기의 명령이 일으키는 이벤트는 다음과 같다. 이벤트의 이름에서 On을 떼면 명령의 이름이 된다. On Change Value만 예외라서, Change Numeric Value나 Change String Value 명령이 일으킨다.

| Event ID | 이벤트 |
|---:|---|
| 7 | On Change Active Mask |
| 8 | On Change Soft Key Mask |
| 9 | On Change Attribute |
| 10 | On Change Background Colour |
| 11 | On Change Font Attributes |
| 12 | On Change Line Attributes |
| 13 | On Change Fill Attributes |
| 14 | On Change Child Location |
| 15 | On Change Size |
| 16 | On Change Value |
| 17 | On Change Priority |
| 18 | On Change End Point |
| 26 | On Change Child Position |

나머지는 운전자의 조작에 따라 일어난다. 여기서 포커스는 운전자가 지금 고른 대상이라는 표시다.

| Event ID | 이벤트 | 일어나는 때 |
|---:|---|---|
| 19 | On Input Field Selection | 포커스를 받을 때 |
| 20 | On Input Field Deselection | 포커스를 잃을 때 |
| 21 | On ESC | 입력이 중단될 때 |
| 22 | On Entry of Value | ENTER로 입력을 마칠 때 |
| 23 | On Entry of New Value | ENTER로 바뀐 값을 넣을 때 |
| 24 | On Key Press | 소프트 키나 Button이 눌릴 때 |
| 25 | On Key Release | 소프트 키나 Button에서 뗄 때 |
| 27 | On Pointing Event press | 화면을 누를 때(버전 5부터) |
| 28 | On Pointing Event release | 화면에서 뗄 때(버전 5부터) |

포커스는 운전자가 입력 필드나 Key, Button으로 옮겨 갈 때 바뀌고, 작업기가 Select Input Object 명령을 보내도 바뀐다. 이미 포커스가 있는 오브젝트를 운전자가 열거나 닫을 때는 On Input Field Selection 매크로를 실행하면 안 된다. 명령은 다르다. 유효한 명령은 언제나 이벤트를 일으키므로([4.6.22.1](/study/isobus/appendix-iso-part06)), 이미 포커스가 있는 오브젝트에 Select Input Object 명령을 보내도 매크로가 실행된다.

On ESC는 입력을 중단한 것이 운전자든 작업기든 일어난다. ENTER로 입력을 마치면 값이 그대로여도 On Entry of Value가 일어나고, 값이 바뀌었으면 On Entry of New Value도 일어난다. 여러 입력 오브젝트가 같은 변수를 참조하면 하나를 고칠 때 나머지의 값도 함께 바뀐다. 이때도 두 이벤트의 매크로는 운전자가 고친 오브젝트에서만 실행된다. On Pointing Event는 Pointing Event 메시지를 보내게 되는 자리, 곧 Button도 입력 필드도 아닌 곳을 누르고 뗄 때 일어난다.

남은 번호는 예약되어 있거나 제조사의 몫이고, 버전 5에서 조금 바뀌었다.

| Event ID | 버전 4 이하 | 버전 5부터 |
|---|---|---|
| 0 | 예약 | 예약 |
| 27, 28 | 예약 | On Pointing Event |
| 29~239 | 예약 | 예약 |
| 240~254 | 제조사 고유 | 제조사 고유 |
| 255 | 예약 | 긴 매크로 번호의 표시 |

제조사 고유 이벤트(Proprietary Events)는 제조사 코드가 다른 ECU와 VT 사이에서 쓰지 않는 것이 좋다. 버전 5부터 255는 이벤트가 아니라 Use Extended Macro Reference라는 표시다. 레코드의 매크로 목록에 이 값이 있으면 16비트 번호의 매크로를 가리키는 참조가 온다는 뜻이다. 그 모양은 뒤의 "자식 목록과 매크로 목록"에 있다.

### 표준 색상 팔레트 (A.3)

오브젝트의 색 속성과 비트맵의 픽셀 값은 RGB가 아니라 0~255의 색 번호다. 번호마다 어떤 색인지 정해 둔 표가 표준 팔레트이며, 웹 브라우저가 쓰던 안전색 216가지를 바탕으로 만들었다.

0번은 Black(`000000`), 1번은 White(`FFFFFF`)이고, 단색 모드에서는 이 둘만 쓴다. 16색 모드에서는 여기에 2~15번이 더해진다. RGB 칸에는 빨강, 초록, 파랑의 세기를 두 자리씩 16진수로 적었다.

| 색 번호 | 이름 | RGB |
|---:|---|---|
| 2 | Green | `009900` |
| 3 | Teal | `009999` |
| 4 | Maroon | `990000` |
| 5 | Purple | `990099` |
| 6 | Olive | `999900` |
| 7 | Silver | `CCCCCC` |
| 8 | Grey | `999999` |
| 9 | Blue | `0000FF` |
| 10 | Lime | `00FF00` |
| 11 | Cyan | `00FFFF` |
| 12 | Red | `FF0000` |
| 13 | Magenta | `FF00FF` |
| 14 | Yellow | `FFFF00` |
| 15 | Navy | `000099` |

16~231번은 빨강, 초록, 파랑을 각각 `00`, `33`, `66`, `99`, `CC`, `FF`의 여섯 단계로 나눠 만든 6 × 6 × 6 = 216색이다. 개발 도구가 색을 빨리 찾도록 오름차순으로 늘어놓았으므로, 단계를 0~5의 수 r, g, b로 놓으면 번호를 바로 셈할 수 있다.

```text
색 번호 = 16 + 36 × r + 6 × g + b
```

예를 들어 `336600`은 단계가 1, 2, 0이므로 16 + 36 + 12 + 0 = 64번이다. 앞의 16색도 이 216색 안에 한 번씩 다시 나온다. 그래서 256색 모드라고 해도 서로 다른 색이 256가지인 것은 아니다. 232~255번은 VT 제조사가 팔레트를 넓히는 데 쓰는 고유 색이다.

VT가 낼 수 있는 색의 수에 따라 모드가 셋으로 나뉜다. 높은 모드를 지원하는 VT는 그보다 낮은 모드도 지원해야 한다.

- 단색(monochrome): 0~1번. 검정에 다른 색 하나를 더한 것이며, 그 색은 보통 흰색이다.
- 16색: 0~15번.
- 256색: 0~255번. VT는 팔레트의 색을 모두 지원해야 한다.

버전 5 이하에서는 회색조로 구현한 VT가 16색이나 256색 모드를 회색의 밝기로 바꿔 보여 줘도 된다.

작업기는 이 색을 바꿔 쓸 수도 있다. 버전 4부터는 Colour Map 오브젝트로 색 번호를 다른 번호에 대응시키고, 어느 대응표를 쓸지 명령으로 바꾼다([B.17](/study/isobus/appendix-iso-part06-objects-2), [F.60](/study/isobus/appendix-iso-part06-commands)). 버전 6부터는 색마다 불투명한 정도를 나타내는 알파 값이 더해져, 팔레트의 색 하나가 알파, R, G, B의 네 값이 되었다. 기본값은 완전히 불투명한 255라서 버전 5 이하와 그대로 호환된다. Working Set마다 Colour Palette 오브젝트로 팔레트를 다시 정의할 수 있고([4.6.13](/study/isobus/appendix-iso-part06), [B.26](/study/isobus/appendix-iso-part06-objects-2)), 풀을 불러올 때부터 바뀐 색이 쓰이도록 풀 안에 정해 둘 수도 있다([B.29](/study/isobus/appendix-iso-part06-objects-2)). 색이 정해지는 순서는 [34장](/study/isobus/34-vt-layout-color)에 있다.

### 메시지와 function code (A.4)

VT와 작업기가 주고받는 Part 6의 메시지는 모두 PGN 두 개로 오간다. 작업기가 VT로 보내는 것은 ECU to VT(PGN 59136, `0xE700`), VT가 작업기로 보내는 것은 VT to ECU(PGN 58880, `0xE600`)다. 어떤 메시지인지는 데이터의 Byte 1에 적힌 function code로 가린다. 명령이나 요청과 그 응답은 같은 번호를 쓰므로, 받은 쪽은 번호와 함께 방향을 봐야 한다.

메시지를 쓰임에 따라 나누고, 표 안에서는 번호순으로 늘어놓았다. function code는 모두 두 자리 16진수로 적었다. 버전 칸의 수는 메시지가 처음 들어간 VT 버전이며, 그 뒤에 내용이 고쳐진 메시지도 있다. 바이트 배치는 [전송, 기술 데이터, 저장, 명령](/study/isobus/appendix-iso-part06-commands)과 [상태, 활성화, 보조 입력, 문자 집합](/study/isobus/appendix-iso-part06-messages)에 있다.

풀을 보내는 메시지(C)와 기술 데이터 메시지(D)는 모두 작업기가 먼저 보낸다. Object pool transfer에만 응답이 없다.

| code | 메시지 | 버전 |
|---|---|---:|
| `11` | Object pool transfer | 2 |
| `12` | End of Object Pool | 2 |
| `BB` | Identify VT | 4 |
| `C0` | Get Memory | 2 |
| `C1` | Get Supported WideChars | 4 |
| `C2` | Get Number of Soft Keys | 2 |
| `C3` | Get Text Font Data | 2 |
| `C4` | Get Window Mask Data | 4 |
| `C5` | Get Supported Objects | 4 |
| `C6` | Screen Capture | 6 |
| `C7` | Get Hardware | 2 |

풀을 VT의 비휘발성 메모리에 저장하고 불러오는 메시지(E)도 작업기가 먼저 보낸다. Get Versions는 응답의 번호가 요청과 다른 유일한 메시지다.

| code | 메시지 | 버전 |
|---|---|---:|
| `D0` | Store Version | 2 |
| `D1` | Load Version | 2 |
| `D2` | Delete Version | 2 |
| `D3` | Extended Get Versions | 5 |
| `D4` | Extended Store Version | 5 |
| `D5` | Extended Load Version | 5 |
| `D6` | Extended Delete Version | 5 |
| `DF`, 응답 `E0` | Get Versions | 2 |

오브젝트를 바꾸는 명령(F)은 가짓수가 가장 많다. 버전 2부터 있던 명령은 번호가 `92`와 `A0`~`B4`다.

| code | 명령 | 하는 일 |
|---|---|---|
| `92` | ESC | 운전자의 입력을 중단한다 |
| `A0` | Hide/Show Object | Container를 숨기거나 보인다 |
| `A1` | Enable/Disable Object | 입력을 받게 하거나 막는다 |
| `A2` | Select Input Object | 포커스를 주거나 입력 칸을 연다 |
| `A3` | Control Audio Signal | 소리를 낸다 |
| `A4` | Set Audio Volume | 음량을 정한다 |
| `A5` | Change Child Location | 자식을 지금 자리에서 옮긴다 |
| `A6` | Change Size | 크기를 바꾼다 |
| `A7` | Change Background Colour | 배경색을 바꾼다 |
| `A8` | Change Numeric Value | 숫자 값을 바꾼다 |
| `A9` | Change End Point | 선의 끝점을 바꾼다 |

이어지는 `AA`~`B4`에는 속성 오브젝트, 마스크, 목록, 문자열을 바꾸는 명령이 모여 있다.

| code | 명령 | 하는 일 |
|---|---|---|
| `AA` | Change Font Attributes | 글꼴 설정을 바꾼다 |
| `AB` | Change Line Attributes | 선 설정을 바꾼다 |
| `AC` | Change Fill Attributes | 채우기 설정을 바꾼다 |
| `AD` | Change Active Mask | 보여 줄 마스크를 바꾼다 |
| `AE` | Change Soft Key Mask | 마스크에 딸린 키를 바꾼다 |
| `AF` | Change Attribute | AID로 가리킨 속성을 바꾼다 |
| `B0` | Change Priority | 경보의 우선순위를 바꾼다 |
| `B1` | Change List Item | 목록의 항목을 바꾼다 |
| `B2` | Delete Object Pool | 풀을 지운다 |
| `B3` | Change String Value | 문자열 값을 바꾼다 |
| `B4` | Change Child Position | 자식을 정한 위치로 옮긴다 |

`A5`와 `B4`는 둘 다 자식을 옮기지만 기준이 다르다. `A5`는 지금 자리에서 얼마나 움직일지를, `B4`는 부모의 어느 자리에 놓을지를 적는다. 그 뒤의 명령은 버전 4부터 하나씩 더해졌다.

| code | 명령 | 하는 일 | 버전 |
|---|---|---|---:|
| `90` | Select Active Working Set | 활성 작업기를 바꾼다 | 6 |
| `B5` | Change Object Label | 이름표를 바꾼다 | 4 |
| `B6` | Change Polygon Point | 다각형의 점을 옮긴다 | 4 |
| `B7` | Change Polygon Scale | 다각형의 크기를 바꾼다 | 4 |
| `B8` | Graphics Context | 그림판에 그린다 | 4 |
| `B9` | Get Attribute Value | 속성의 값을 묻는다 | 4 |
| `BA` | Select Colour Map or Palette | 쓸 색 설정을 고른다 | 4 |
| `BC` | Execute Extended Macro | 65534번까지 실행한다 | 5 |
| `BD` | Lock/Unlock Mask | 화면 갱신을 막거나 푼다 | 4 |
| `BE` | Execute Macro | 255번까지 실행한다 | 4 |

매크로에 넣을 수 있는 것은 F의 명령뿐이다. 그 가운데서도 ESC, Delete Object Pool, Get Attribute Value는 넣을 수 없고, 응답도 모두 넣을 수 없다.

운전자의 조작이나 화면의 변화를 알리는 활성화 메시지(H)는 VT가 먼저 보내고 작업기가 응답한다. 버전 6부터는 반드시 응답해야 하고, 버전 5 이하에서는 따로 적혀 있지 않으면 응답하지 않아도 된다([H.1](/study/isobus/appendix-iso-part06-messages)).

| code | 메시지 | 알리는 일 | 버전 |
|---|---|---|---:|
| `00` | Soft Key Activation | 소프트 키 조작 | 2 |
| `01` | Button Activation | Button 조작 | 2 |
| `02` | Pointing Event | 화면의 빈 곳을 누름 | 2 |
| `03` | VT Select Input Object | 포커스의 이동 | 2 |
| `04` | VT ESC | 입력 중단 | 2 |
| `05` | VT Change Numeric Value | 운전자가 넣은 숫자 | 2 |
| `06` | VT Change Active Mask | 마스크에서 찾은 오류 | 2 |
| `07` | VT Change Soft Key Mask | 소프트 키에서 찾은 오류 | 2 |
| `08` | VT Change String Value | 운전자가 넣은 문자열 | 2 |
| `09` | VT On User-Layout Hide/Show | 창과 키 묶음의 보임 | 4 |
| `0A` | VT Control Audio Signal Termination | 도중에 끊긴 소리 | 4 |

보조 입력 메시지(J)와 상태 메시지(G)는 먼저 보내는 쪽이 저마다 다르다. 표의 작업기는 ECU 쪽을 통틀어 가리키며, 보조 입력 장치도 여기에 든다.

| code | 메시지 | 먼저 보내는 쪽 | 버전 |
|---|---|---|---:|
| `20` | Auxiliary Assignment Type 1 | VT | 2 |
| `21` | Auxiliary Input Type 1 Status | VT | 2 |
| `22` | Preferred Assignment | 작업기 | 3 |
| `23` | Auxiliary Input Type 2 Maintenance | 작업기 | 3 |
| `24` | Auxiliary Assignment Type 2 | VT | 3 |
| `25` | Auxiliary Input Status Type 2 Enable | VT | 3 |
| `26` | Auxiliary Input Type 2 Status | 양쪽 | 3 |
| `27` | Auxiliary Capabilities | 작업기 | 5 |
| `FD` | Unsupported VT Function | 양쪽 | 5 |
| `FE` | VT Status | VT | 2 |
| `FF` | Working Set Maintenance | 작업기 | 2 |

이 가운데 `20`, `22`, `24`, `25`, `27`에는 상대의 응답이 있고, 나머지는 한쪽에서 알리기만 한다. `FD`는 VT가 보낼 때 VT Unsupported VT Function이라고 부른다.

쓰이지 않는 번호는 모두 예약되어 있다. `0B`~`10`, `13`~`1F`, `28`~`5F`, `80`~`8F`, `91`, `93`~`9F`, `BF`, `C8`~`CF`, `D7`~`DE`, `E1`~`FC`가 그렇다. `60`~`7F`는 제조사 고유 명령(Proprietary Command)의 자리이고, 제조사 코드가 다른 ECU와 VT 사이에서는 쓰지 않는 것이 좋다.

## 오브젝트 레코드의 공통 규칙 (부속서 B)

부속서 B는 오브젝트마다 레코드의 모양과 동작을 정한다. 어느 오브젝트에나 되풀이되는 규칙을 여기에 먼저 모으고, 뒤에서는 오브젝트마다 다른 것만 적었다.

### 레코드의 뼈대

풀은 오브젝트의 레코드를 차례로 이어 붙인 것이다. 오브젝트의 종류가 달라도 레코드의 뼈대는 같다.

![Object ID, Type, 고정 속성, 개수 바이트 둘, 자식 목록, 매크로 목록으로 이어지는 오브젝트 레코드](/images/study-isobus/16-record-anatomy-light.png)
![Object ID, Type, 고정 속성, 개수 바이트 둘, 자식 목록, 매크로 목록으로 이어지는 오브젝트 레코드](/images/study-isobus/16-record-anatomy-dark.png)

그림의 윗줄이 레코드 하나이고, 아래의 상자들은 목록에 들어가는 항목 하나하나를 펼친 것이다.

맨 앞 세 바이트에는 어느 레코드에나 같은 것을 적는다. Byte 1~2는 Object ID로, 0~65534 가운데 풀 안에서 겹치지 않는 번호를 써야 한다. Byte 3은 Type이고 AID는 언제나 `[0]`이다. 그래서 아래의 속성 표는 모두 Byte 4부터 시작하고, Type은 제목에 적었다. 1바이트보다 큰 값은 모두 낮은 자리 바이트부터 적는다(리틀 엔디언).

Byte 4부터는 종류마다 정해진 속성이 온다. 속성이 놓인 순서는 AID의 순서와 다를 수 있으니, 레코드를 읽을 때는 AID가 아니라 바이트 번호로 자리를 찾는다. 속성 다음에는 자식의 수와 매크로의 수를 적고, 이어서 자식 목록과 매크로 목록을 적는다. 자식을 담지 않는 오브젝트에는 매크로에 관한 것만 있고, 변수에는 둘 다 없다. 목록이 비어 있더라도 수를 적는 바이트는 빼지 않고 0을 넣는다.

속성 표의 바이트 칸에서 "11부터"는 목록이 Byte 11에서 시작한다는 뜻이고, "이어서"는 앞의 것이 끝난 바로 다음 자리라는 뜻이다. 레코드의 길이를 적은 식에서 n과 m은 자식의 수와 매크로의 수를 적은 바이트의 값이다.

### 자식 목록과 매크로 목록

자식을 담는 오브젝트는 자식마다 6바이트를 써서 무엇을 어디에 놓을지 적는다.

| 바이트 | 내용 | 범위 |
|---|---|---|
| 1~2 | Object ID | 0~65534 |
| 3~4 | X Location | -32768~+32767 |
| 5~6 | Y Location | -32768~+32767 |

위치는 부모의 왼쪽 위 모서리에서 자식의 왼쪽 위 모서리까지 잰 픽셀 수다. 오른쪽과 아래쪽이 양수이고, 부호가 있는 정수라서 부모의 바깥인 음수도 적을 수 있다. VT는 목록에 적힌 순서대로 그리므로, 서로 겹치면 나중에 적은 자식이 위에 보인다([4.6.13](/study/isobus/appendix-iso-part06)).

자식이 놓일 자리가 따로 정해져 있으면 위치를 적지 않고 Object ID 2바이트만 차례로 적는다. 소프트 키의 순서만 알면 되는 Soft Key Mask와, 항목 하나만 골라 보여 주는 Input List, Output List가 그렇다.

매크로 목록에는 어떤 이벤트가 일어날 때 어떤 매크로를 실행할지 적는다. 참조 하나는 2바이트이며, 첫 바이트가 Event ID이고 둘째 바이트가 매크로의 Object ID(Macro ID)다. 이 모양으로는 번호가 0~255인 매크로만 가리킬 수 있다. 버전 5부터는 번호가 65534까지인 매크로도 쓸 수 있는데, 번호가 길어진 만큼 참조도 2바이트짜리 칸 두 개를 차지한다.

```text
03 0C          On Show(3)에 매크로 12를 건다
FF F4 03 01    On Show(3)에 매크로 500(0x01F4)을 건다, 버전 5부터
```

둘째 줄의 `FF`(255)는 이벤트가 아니라 긴 번호를 쓴다는 표시다. 그 뒤로 매크로 번호의 낮은 바이트, Event ID, 매크로 번호의 높은 바이트가 차례로 온다. 매크로의 수를 적는 바이트에서는 이런 참조 하나를 2로 센다. 2바이트짜리 칸의 수를 적는다고 생각하면 두 모양이 섞여 있어도 헷갈리지 않는다.

한 이벤트에 매크로를 여럿 걸 때는 같은 Event ID를 되풀이해 적는다. VT는 목록에 적힌 순서대로 실행한다([4.6.22.1](/study/isobus/appendix-iso-part06)).

### 명령, 이벤트, 응답의 짝

이벤트는 대부분 명령에 짝지어 있다. 작업기가 Change Size 명령을 보내면 VT는 그 오브젝트의 크기를 바꾸고 Change Size response로 응답하며, 그 오브젝트에는 On Change Size가 일어난다. 이름이 이렇게 맞물리므로, 아래에서는 오브젝트마다 받는 명령을 적고 이 규칙으로 알 수 없는 이벤트만 따로 적었다. 이름이 다르게 이어지는 명령은 다음과 같다.

| 명령 | 일어나는 이벤트 |
|---|---|
| Hide/Show Object | On Show, On Hide |
| Enable/Disable Object | On Enable, On Disable |
| Select Input Object | On Input Field Selection, On Input Field Deselection |
| ESC | On ESC |
| Change Numeric Value, Change String Value | On Change Value |
| Change Polygon Point, Change Polygon Scale | On Refresh |
| Change List Item | 정해진 이벤트 없음 |

속성을 묻는 Get Attribute Value는 이 페이지의 오브젝트가 모두 받으므로 따로 적지 않았다. 명령이 유효하면 값이 그대로여도 이벤트가 일어나고, 거기에 걸린 매크로도 실행된다([4.6.22.1](/study/isobus/appendix-iso-part06)).

이벤트가 일어났을 때 화면을 고치는 방법도 정해져 있다. 오브젝트마다 다르게 적지 않았으면 VT는 다음과 같이 한다. 여기서 refresh는 바뀐 오브젝트와 겹쳐 있어 손상된 부분을 다시 그리는 일이다.

- On Refresh에서는 손상된 오브젝트를 다시 그린다. 보내는 메시지는 없다.
- On Change Background Colour에서는 오브젝트가 보이는 중이면 영역을 새 배경색으로 칠하고, 자식을 적힌 순서대로 다시 그린다. 자식이 없는 오브젝트는 자기 내용을 다시 그린다.
- On Change Child Location과 On Change Child Position에서는 자식을 지금 자리에서 배경색으로 덮어 지운 뒤, 부모를 refresh해 새 자리에 그린다.
- On Change Size에서는 오브젝트를 지금 자리에서 배경색으로 덮어 지운 뒤 부모 마스크를 refresh한다.
- On Change Value에서는 오브젝트가 보이는 중이면 새 값으로 다시 그리고 부모를 refresh한다.
- On Change Attribute에서는 바뀐 속성대로 오브젝트를 다시 그린다. 그 속성을 바꾸는 명령이 따로 있으면 그 명령을 받았을 때와 똑같이 움직인다.

## 화면과 묶음 (B.1~B.4)

작업기를 나타내는 Working Set과, 화면 한 장씩을 이루는 마스크는 계층의 맨 위에 놓인다. 마스크에 놓을 것이 많으면 Container로 묶어 한꺼번에 다룬다.

### Working Set 오브젝트 (B.1, Type 0)

작업기가 VT에 내미는 명함이다. 풀마다 꼭 하나 있어야 하고, 작업기를 알아볼 수 있는 글자나 그림을 자식으로 하나 이상 담아야 한다. 이 표시는 소프트 키 하나가 그려지는 칸(Soft Key designator) 안에 들어가야 하며, 칸을 벗어난 부분은 VT가 잘라 낸다. VT는 통신이 끊겼다는 경보나 보조 입력 설정 화면, 소프트 키처럼 작업기를 구별해 보여 줘야 하는 자리에 이 표시를 쓸 수 있다.

이 오브젝트는 VT만 활성화할 수 있다. 활성화되면 그 작업기가 VT를 차지하고, 활성 마스크로 정해 둔 화면이 뜬다.

레코드의 길이는 10 + 6n + 2m + 2k바이트이고, k는 지원하는 언어의 수다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4 | Background colour | [1] | 0~255 |
| 5 | Selectable | [2] | 0 또는 1 |
| 6~7 | Active mask | [3] | 0~65534 |
| 8 | Number of objects to follow | - | 1~255 |
| 9 | Number of macros to follow | - | 0~255 |
| 10 | Number of languages to follow | - | 0~255 |
| 11부터 | 자식 목록 | - | 6바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |
| 이어서 | 언어 코드 목록 | - | 2바이트씩 |

Selectable이 1이면 운전자가 이 작업기를 고를 수 있고, 0이면 고를 수 없다. 고를 수 없는 작업기가 경보를 띄울 수 있는지는 버전에 따라 다르다. 버전 6부터는 띄울 수 있지만([4.6.14](/study/isobus/appendix-iso-part06)), 버전 5 이하에서는 분명하게 정해져 있지 않았다.

Active mask에는 이 작업기가 활성일 때 보여 줄 Data Mask나 Alarm Mask의 Object ID를 적는다. 여러 작업기를 한 화면에 함께 보여 주는 VT에서는, 활성이 아니어도 화면에 보이는 동안 이 마스크가 나온다. 버전 6 이상에 맞춘 Working Set은 Selectable이 0이어도 여기에 유효한 마스크를 적어야 한다. 버전 5 이하에 맞춘 Working Set이라면, Selectable이 0일 때 이 값은 무시되고 범위가 맞는지도 검사하지 않는다.

언어 코드는 작업기가 지원하는 언어를 ISO 639의 두 글자로 적은 것이다. ISO 639가 바뀌더라도 문제가 없도록, VT는 a~z와 A~Z로 이룬 두 글자 조합을 모두 받아들여야 한다.

세 속성이 모두 읽기 전용이라 배경색은 Change Background Colour로, 활성 마스크는 Change Active Mask로 바꾼다. Selectable을 바꾸는 명령은 없다. 담을 수 있는 자식은 A.1.3의 둘째 표에 있으며, 버전 3 이하에서는 글자, 숫자, 그림, 도형뿐이다.

- 받는 명령: Change Active Mask, Change Background Colour, Change Child Location, Change Child Position
- 그 밖의 이벤트: On Activate, On Deactivate

On Activate는 운전자가 VT에서 이 작업기를 고를 때 일어난다. VT는 지금 활성인 작업기에 On Deactivate를 일으키고, 이 작업기의 활성 Data Mask에 On Show를 일으킨다. 경보가 걸려 있지 않을 때의 순서다. 운전자가 다른 작업기를 고르면 On Deactivate가 일어나고 활성 Data Mask가 사라진다. 어느 쪽이든 VT Status 메시지로 알린다.

Change Active Mask를 받으면 VT는 Active mask를 새 값으로 바꾼다. 이 작업기가 활성이면 보이던 마스크를 숨기고 새 마스크를 보여 준다. 응답과는 별도로, 활성 마스크가 바뀌었을 때는 VT Status도 보낸다. 배경색과 자식의 위치를 바꾸는 명령을 받았을 때는 이 표시가 화면에 보이는 동안에만 다시 그린다.

### Data Mask (B.2, Type 1)

운전자가 평소에 보는 화면 한 장이다. 화면의 Data Mask 영역에 놓을 오브젝트를 자식으로 적는다. 영역의 크기는 VT가 정하며, 작업기는 Get Hardware 메시지로 그 크기를 알아낸다.

레코드의 길이는 8 + 6n + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4 | Background colour | 1 | 0~255 |
| 5~6 | Soft Key Mask | 2 | 0~65534, NULL |
| 7 | Number of objects to follow | - | 0~255 |
| 8 | Number of macros to follow | - | 0~255 |
| 9부터 | 자식 목록 | - | 6바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Soft Key Mask는 이 화면에 딸린 소프트 키 묶음의 Object ID이고, 화면이 보일 때마다 함께 보인다. NULL이면 이 화면에는 소프트 키가 없으며, VT는 소프트 키 칸을 비우는 것이 좋다. 담을 수 있는 자식은 A.1.3의 첫 표에 있다.

- 받는 명령: Change Background Colour, Change Child Location, Change Child Position, Change Soft Key Mask, Change Attribute
- 그 밖의 이벤트: On Show, On Hide, On Refresh, On Pointing Event press, On Pointing Event release

On Show가 일어나면 VT는 영역을 배경색으로 칠하고 자식을 적힌 순서대로 그린다. 이어서 딸린 Soft Key Mask를 보여 주고 VT Status를 보낸다. On Hide에서는 딸린 Soft Key Mask도 함께 숨긴다. On Refresh는 이 마스크에 담긴 오브젝트 가운데 하나라도 눈에 보이게 바뀌었을 때 일어나고, VT는 그 때문에 손상된 것을 다시 그린다. 뒤에서 다른 오브젝트에 적은 On Refresh도 같은 때 일어난다.

화면이 보이는 동안 Change Soft Key Mask를 받으면, 지금의 소프트 키를 숨기고 새것을 보여 준 뒤 응답과 함께 VT Status도 보낸다. Change Attribute로 바꾼 것이 보이는 마스크에 영향을 줄 때도 VT Status를 보낸다.

운전자가 화면을 누르면 On Pointing Event press가, 떼면 On Pointing Event release가 일어난다. VT는 그때마다 Pointing Event 메시지로 작업기에 알린다. Button이나 입력 필드를 눌렀을 때는 이 메시지 대신 그 오브젝트의 메시지를 보낸다([H.6](/study/isobus/appendix-iso-part06-messages)).

### Alarm Mask (B.3, Type 2)

운전자에게 위험이나 고장을 알리는 경보 화면이다. Data Mask와 구조가 같고, 경보의 우선순위와 소리를 정하는 속성이 하나씩 더 있다. 여러 작업기가 함께 경보를 띄울 때 무엇을 먼저 보여 주는지는 [4.6.14](/study/isobus/appendix-iso-part06)의 규칙이 정한다([39장](/study/isobus/39-vt-alarm-activation)).

레코드의 길이는 10 + 6n + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4 | Background colour | 1 | 0~255 |
| 5~6 | Soft Key Mask | 2 | 0~65534, NULL |
| 7 | Priority | 3 | 0~2 |
| 8 | Acoustic signal | 4 | 0~3 |
| 9 | Number of objects to follow | - | 0~255 |
| 10 | Number of macros to follow | - | 0~255 |
| 11부터 | 자식 목록 | - | 6바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Soft Key Mask의 뜻은 Data Mask에서와 같다. Priority와 Acoustic signal은 둘 다 0이 가장 높다.

| 값 | Priority | Acoustic signal |
|---:|---|---|
| 0 | High, 운전자의 위험이나 긴급한 고장 | 우선순위가 가장 높은 소리 |
| 1 | Medium, 보통의 경보, 기계 고장 | 우선순위가 중간인 소리 |
| 2 | Low, 정보 | 우선순위가 가장 낮은 소리 |
| 3 | - | 소리 없음 |

자식으로는 Data Mask가 담는 것 가운데 Button과 입력 필드를 뺀 나머지를 담는다(A.1.3).

- 받는 명령: Change Background Colour, Change Child Location, Change Child Position, Change Priority, Change Soft Key Mask, Change Attribute
- 그 밖의 이벤트: On Show, On Hide, On Refresh

나타나고 사라질 때, 그리고 Change Soft Key Mask와 Change Attribute를 받았을 때의 동작은 Data Mask와 같다. On Pointing Event는 없다.

이 마스크가 자기 Working Set의 현재 마스크일 때 Change Priority를 받으면 VT는 경보의 순위를 다시 따진다. 보이던 경보가 더는 가장 높은 순위가 아니면 이 작업기를 비활성으로 바꾸고, 가장 높은 경보를 가진 작업기를 활성으로 바꾼다. 거꾸로 보이지 않던 경보가 가장 높은 순위가 되면 지금 활성인 작업기를 비활성으로 바꾸고 이 작업기를 활성으로 바꾼다.

### Container (B.4, Type 3)

오브젝트 여러 개를 한꺼번에 옮기거나 숨기거나, 같은 묶음을 여러 화면에서 함께 쓰려고 묶는 오브젝트다. 묶음일 뿐이라 그 자체는 화면에 보이지 않는다. 마스크와 달리 작업기가 실행 중에 명령으로 숨기거나 보일 수 있다. 보이지 않는데도 크기를 정하는 것은 다른 오브젝트가 이 묶음과 겹치는지 VT가 판단하기 쉽게 하려는 것이다.

레코드의 길이는 10 + 6n + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | [1] | 0~65535 |
| 6~7 | Height | [2] | 0~65535 |
| 8 | Hidden | [3] | 0 또는 1 |
| 9 | Number of objects to follow | - | 0~255 |
| 10 | Number of macros to follow | - | 0~255 |
| 11부터 | 자식 목록 | - | 6바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Width와 Height는 묶음이 차지하는 영역의 최대 크기(픽셀)이고, 이 영역을 벗어난 자식은 벗어난 만큼 잘린다. Hidden이 1이면 묶음과 자식이 모두 숨은 상태다. 세 속성이 모두 읽기 전용이라 크기는 Change Size로, 보임은 Hide/Show Object로 바꾼다. 담을 수 있는 자식은 Data Mask와 같다(A.1.3).

- 받는 명령: Hide/Show Object, Change Child Location, Change Child Position, Change Size
- 그 밖의 이벤트: On Refresh

이미 보이는 묶음을 보이라고 하거나 이미 숨은 묶음을 숨기라고 해도 On Show와 On Hide가 일어난다. On Show에서는 자식을 적힌 순서대로 그리고, On Hide에서는 묶음이 있던 자리를 마스크의 배경색으로 덮는다. 두 경우 모두 부모 마스크를 refresh한다. Hide/Show Object response는 Hide/Show Object 명령이 일으킨 경우에만 보낸다.

Change Size를 받으면 자식들을 지금 자리에서 지운다. 그 뒤에 refresh하는 것은 부모 마스크가 아니라 Container 자신이며, 그러면서 자식이 다시 그려진다.

## 키와 버튼 (B.5~B.7)

운전자가 누르는 것은 두 가지다. 소프트 키는 화면 옆의 정해진 칸에 그려지고, 버튼은 화면 안의 원하는 자리에 놓는다.

### Soft Key Mask (B.5, Type 4)

화면 옆에 늘어서는 소프트 키의 묶음이다. 자식으로는 Key, Object Pointer, External Object Pointer만 담을 수 있고, 포인터가 가리키는 것도 Key이거나 NULL이어야 한다. VT가 자식을 적힌 순서대로 물리 키에 배정하므로 자식마다 위치를 적을 필요가 없다. Key를 하나도 담지 않아도 된다. 그런 마스크를 활성화하면 모든 소프트 키를 막아 두는 셈이 된다.

키와 키 사이를 비워 두고 싶으면 NULL을 가리키는 포인터를 그 자리에 넣는다. 그러면 자리가 예약되어 뒤의 키가 앞으로 당겨지지 않고, 운전자는 그 뒤의 키로 옮겨 갈 수 있다. 전부터 흔히 쓰던 방법이지만 분명하게 정해진 것은 버전 4부터다.

목록의 끝에 있는 NULL 포인터는 다르게 다룬다. 화면에 표시하면 안 되고, 키를 여러 쪽으로 나눌 때 세지 않는 것이 좋다. [4.5.3.5](/study/isobus/appendix-iso-part06)는 세지 않는 것을 요구로 적었다. 포인터의 값을 NULL로 바꾸거나 NULL에서 다른 값으로 바꾸면 필요한 쪽의 수가 실행 중에 달라질 수 있다.

레코드의 길이는 6 + 2n + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4 | Background colour | 1 | 0~255 |
| 5 | Number of objects to follow | - | 0~255 |
| 6 | Number of macros to follow | - | 0~255 |
| 7부터 | Object ID 목록 | - | 2바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Key에도 배경색 속성이 있으며, 키가 그려진 자리에서는 Key의 배경색이 이 배경색보다 우선한다.

- 받는 명령: Change Background Colour, Change Attribute
- 그 밖의 이벤트: On Show, On Hide

On Show에서는 자식을 적힌 순서대로 그린다. On Hide에서 VT가 할 일은 따로 정해져 있지 않고, 두 이벤트 모두 메시지를 보내지 않는다.

### Key (B.6, Type 5)

소프트 키 하나다. 키의 칸에 그릴 글자나 그림을 자식으로 담고, 눌렸을 때 작업기에 알릴 번호를 정한다. 자식의 위치는 이 칸(designator)의 왼쪽 위 모서리에서 재고, 칸을 벗어난 부분은 잘린다.

레코드의 길이는 7 + 6n + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4 | Background colour | 1 | 0~255 |
| 5 | Key code | 2 | 1~255 |
| 6 | Number of objects to follow | - | 0~255 |
| 7 | Number of macros to follow | - | 0~255 |
| 8부터 | 자식 목록 | - | 6바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Key code는 VT가 Soft Key Activation 메시지에 담아 보내는 번호다. 0은 운전자가 경보를 확인했다고 알리는 ACK 수단이 쓰도록 예약되어 있어, Key에는 적을 수 없다. 자식으로는 글자, 숫자, 도형, 그림 같은 출력 오브젝트와 Container, Object Pointer를 담는다. Button과 입력 필드는 담을 수 없다(A.1.3의 둘째 표).

- 받는 명령: Select Input Object(버전 4부터), Change Background Colour, Change Child Location, Change Child Position, Change Attribute
- 그 밖의 이벤트: On Key Press, On Key Release

운전자가 키를 누르고 뗄 때마다 On Key Press와 On Key Release가 일어나고, VT는 Soft Key Activation 메시지를 보낸다.

버전 4부터는 키도 포커스를 받는다. 운전자가 키로 옮겨 오거나 작업기가 Select Input Object 명령을 보내면 포커스를 받고, VT는 이 키가 선택되었다는 것을 운전자가 알아볼 수 있게 해야 한다. 명령으로 바뀌었으면 Select Input Object response로, 운전자가 바꿨으면 VT Select Input Object 메시지로 알린다. 포커스를 잃을 때도 같다.

### Button (B.7, Type 6)

화면 안에 놓는 버튼이다. 터치스크린이나 마우스 같은 포인팅 장치가 있는 VT를 염두에 두고 만들었지만, 모든 VT가 지원해야 한다. 그런 장치가 없는 VT는 운전자가 버튼으로 옮겨 갈 다른 방법을 마련해야 한다([4.6.17](/study/isobus/appendix-iso-part06)). 작업기는 Get Hardware 메시지로 VT에 이런 장치가 있는지 알 수 있다.

버튼이 활성화되면 VT는 Working Set을 대표하는 CF(Working Set Master)에 Button Activation 메시지를 보낸다. 버튼이 포커스를 받았는지, 눌렸는지, 눌린 채로 잠겼는지도 Options에 따라 화면에 나타내야 한다.

#### 테두리와 안쪽 면

버튼은 세 부분으로 나뉜다. Button Area는 Width와 Height로 정한 전체 영역이다. Button Face는 배경색을 칠하고 자식을 놓는 안쪽 면이며, 폭과 높이가 Button Area보다 8픽셀씩 작다. 둘 사이에 남는 8픽셀이 테두리인 Button Border다. 예를 들어 100 × 40 버튼의 Face는 92 × 32이고, 자식은 이 크기에 맞춰 잘린다.

테두리를 어떻게 그릴지는 VT가 정한다. 어느 변에 몇 픽셀을 쓸지도, Border colour의 투명한 정도나 색감, 밝기를 어떻게 나타낼지도 VT마다 다르다. 표준 팔레트에 없는 색을 써도 된다. 그래서 Face가 Area 안에서 시작하는 자리도 VT에 따라 (0, 0)에서 (8, 8) 사이로 달라진다. 자식의 자리를 정확히 맞춰야 하면 Options의 No border를 켠다. 그러면 테두리가 없어지고 Face가 Area 전체로 넓어져, 시작하는 자리가 (0, 0)이 된다.

#### 레코드와 Options

레코드의 길이는 13 + 6n + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8 | Background colour | 3 | 0~255 |
| 9 | Border colour | 4 | 0~255 |
| 10 | Key Code | 5 | 0~255 |
| 11 | Options | 6, 버전 4부터 | 0~63, 버전 3 이하 0, 1, 3 |
| 12 | Number of objects to follow | - | 0~255 |
| 13 | Number of macros to follow | - | 0~255 |
| 14부터 | 자식 목록 | - | 6바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Key Code는 VT가 Button Activation 메시지에 담아 보내는 번호다. 자식의 위치는 Button Area가 아니라 Button Face의 왼쪽 위 모서리에서 잰다. 담을 수 있는 자식은 Key와 같다(A.1.3).

Options의 비트는 다음과 같다. Bit 6과 Bit 7은 예약이라 0으로 둔다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Latchable | 다시 누를 때까지 눌린 채로 있다 |
| Bit 1(2) | 지금의 상태 | 눌린 채로 잠겨 있다 |
| Bit 2(4) | Suppress border(버전 4부터) | 테두리를 그리지 않는다 |
| Bit 3(8) | Transparent Background(버전 4부터) | 배경을 칠하지 않는다 |
| Bit 4(16) | Disabled(버전 4부터) | 고르거나 누를 수 없다 |
| Bit 5(32) | No border(버전 4부터) | Face가 Area 전체로 넓어진다 |

버전 3 이하에서는 Bit 0과 Bit 1만 쓴다. Bit 1은 Bit 0이 켜져 있을 때만 뜻이 있으므로, 적을 수 있는 값은 0, 1, 3뿐이다.

Bit 0이 0이면 누르는 동안에만 눌린 상태인 버튼(momentary)이다. 이 비트는 실행 중에 Change Attribute로 바꿀 수 없으며, 바꾸라는 명령이 와도 VT가 그 비트를 무시해야 한다. Bit 1은 잠기는 버튼이 지금 눌려 있는지를 나타내고, momentary 버튼에서는 무시된다.

Suppress border와 No border는 테두리를 그리지 않는다는 점은 같지만 자리를 다루는 방법이 다르다. Suppress border는 테두리의 자리를 투명하게 비워 둘 뿐이라 Face의 크기가 그대로다. No border는 그 자리까지 Face로 쓴다. 둘 중 하나라도 켜면 버튼이 눌리거나 잠겼을 때도 테두리가 나타나지 않으며, No border가 켜져 있으면 Suppress border는 무시된다.

Transparent Background가 0이면 안쪽을 Background colour로 칠하고, 1이면 배경이 언제나 투명해서 Background colour를 쓰지 않는다. Disabled인 버튼을 어떤 모양으로 그릴지는 VT가 정한다.

이 비트들을 조합하면 여러 버튼 가운데 하나만 골라지는 라디오 버튼도 흉내 낼 수 있다. momentary 버튼에 Bit 2, 3, 5를 함께 쓰고, 작업기가 고른 버튼의 모양을 그때그때 바꿔 준다.

- 받는 명령: Enable/Disable Object(버전 4부터), Select Input Object(버전 4부터), Change Background Colour, Change Size, Change Child Location, Change Child Position, Change Attribute
- 그 밖의 이벤트: On Key Press, On Key Release

운전자가 버튼을 누르고 뗄 때 On Key Press와 On Key Release가 일어나고 Button Activation 메시지가 나간다. 잠기는 버튼에서는 작업기가 Change Attribute로 Bit 1을 바꿔도 같은 이벤트가 일어나지만, 이때는 메시지를 보내지 않는다.

disabled로 바뀐 버튼은 화면에 보여도 운전자가 고를 수 없고, 포커스가 있었다면 잃는다. VT는 버튼이 disabled라는 것을 운전자가 분명히 알 수 있게 해야 한다. 포커스를 받고 잃을 때의 표시와 알림은 Key와 같다. Change Size를 받으면 자식들을 지금 자리에서 지우고 부모 마스크를 refresh한다.

## 입력 필드 (B.8)

### 입력 필드의 상태와 이벤트 (B.8.1)

운전자가 값을 넣는 칸은 Input Boolean, Input String, Input Number, Input List의 네 가지다. 속성은 서로 다르지만 상태와 명령, 이벤트는 거의 같다.

입력 필드는 셋 가운데 한 상태에 있다. 화면에 보이지 않는 상태, 보이면서 입력을 받는 상태(enabled), 보이지만 입력을 받지 않는 상태(disabled)다. 숨기고 보이는 속성은 따로 없어서, 숨기려면 Container나 Object Pointer에 담아 그쪽을 바꾼다.

VT는 입력 필드의 둘레에 테두리를 그리면 안 된다. 칸이 눈에 띄게 하고 싶으면 작업기가 둘레에 사각형을 그리거나 배경색을 다르게 정한다([4.6.17](/study/isobus/appendix-iso-part06)).

- 받는 명령: Enable/Disable Object, Select Input Object, ESC, Change Background Colour(Input List 제외), Change Numeric Value(Input String 제외), Change String Value(Input String만), Change Attribute, Change Size
- 그 밖의 이벤트: On Refresh, On Entry of Value, On Entry of New Value

운전자가 칸으로 옮겨 오거나 작업기가 Select Input Object 명령을 보내면 On Input Field Selection이 일어난다. VT는 이 칸이 선택되었다는 것을 운전자가 알아볼 수 있게 해야 한다. 다른 곳으로 옮겨 가거나 칸이 disabled로 바뀌면 On Input Field Deselection이 일어난다. disabled인 칸은 화면에 보여도 운전자가 고를 수 없고, VT는 그 사실을 분명히 보여 줘야 한다.

운전자가 ENTER로 입력을 마치면 값이 바뀌었는지와 상관없이 On Entry of Value가 일어난다. VT는 새 값을 VT Change Numeric Value나 VT Change String Value 메시지로 작업기에 알린다. 값이 바뀌었으면 On Entry of New Value도 일어나지만, 값은 이미 알렸으므로 메시지를 더 보낼 필요가 없다.

입력을 끝내지 않고 그만두면 On ESC가 일어난다. 운전자가 ESC 키를 누른 것이면 VT ESC 메시지로, 작업기가 ESC 명령을 보낸 것이면 ESC response로 알린다. VT는 입력을 시작하기 전의 값으로 되돌린 뒤 칸을 다시 그리고 부모를 refresh한다.

실시간 편집(real time editing)이 켜진 칸에서는 값을 되돌리지 않는다. 실시간 편집은 운전자가 값을 바꾸는 동안 중간 값을 계속 작업기에 보내는 방식이고, 보낸 값은 하나하나 ENTER로 확정한 것과 같이 다루기 때문이다([4.2](/study/isobus/appendix-iso-part06)).

### 글자와 숫자 칸의 공통 속성

Input String과 Input Number, 그리고 뒤에 나오는 Output String과 Output Number는 모두 글자를 그리는 칸이다. 그래서 다음 속성을 같은 뜻으로 쓴다.

- Width와 Height는 칸의 최대 크기(픽셀)다. 벗어난 부분은 잘린다.
- Background colour는 Width × Height 사각형 전체에 칠하는 색이다. Options의 Transparent가 켜져 있으면 쓰지 않는다.
- Font attributes는 글꼴을 정한 Font Attributes 오브젝트의 Object ID다.
- Variable reference는 값을 담은 변수의 Object ID다. NULL이면 변수를 쓰지 않고 이 오브젝트의 Value를 쓴다.
- Justification은 칸 안에서 글자를 어느 쪽에 맞출지 정한다.

Justification은 가로 정렬과 세로 정렬을 한 바이트에 함께 담는다.

| 값 | 가로(Bit 0~1) | 세로(Bit 2~3, 버전 4부터) |
|---:|---|---|
| 0 | 왼쪽 | 위 |
| 1 | 가운데 | 가운데 |
| 2 | 오른쪽 | 아래 |
| 3 | 예약 | 예약 |

세로 값은 Bit 2부터 들어가므로 4를 곱해 가로 값에 더한다. 오른쪽(2)과 세로 가운데(1)를 함께 쓰려면 2 + 1 × 4 = 6을 적는다. 버전 3 이하에는 세로 정렬이 없어서 0~2만 적을 수 있다. 정렬은 글자 수가 아니라 픽셀을 기준으로 하며, 입력 칸에서는 운전자가 값을 넣는 동안 정렬을 미뤘다가 칸이 닫힌 뒤에 맞춰도 된다.

### Input Boolean (B.8.2, Type 7)

TRUE와 FALSE 가운데 하나를 받는 칸으로, 체크박스를 떠올리면 된다. 값이 0이면 칸을 배경색으로만 칠하고, 0보다 크면 배경색 위에 전경색으로 표시를 그린다. 표시의 모양은 VT가 정하지만, Width로 정한 정사각형 안에 들어가야 한다.

레코드의 길이는 13 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4 | Background colour | 1 | 0~255 |
| 5~6 | Width | 2 | 0~65535 |
| 7~8 | Foreground colour | 3 | 0~65534 |
| 9~10 | Variable reference | 4 | 0~65534, NULL |
| 11 | Value | [5] | 0, 1~255 |
| 12 | Enabled | [6], 버전 4부터 | 0 또는 1 |
| 13 | Number of macros to follow | - | 0~255 |
| 14부터 | 매크로 목록 | - | 2바이트씩 |

Width 하나가 칸의 폭이자 높이다. Foreground colour는 이름과 달리 색 번호가 아니라 Font Attributes 오브젝트의 Object ID이며, 그 속성 가운데 글자 색만 쓰인다. Variable reference에는 Number Variable의 Object ID를 적는다. NULL이면 값을 Value에 직접 저장하고, 그렇지 않으면 그 변수에서 값을 읽고 그 변수에 저장한다.

값이 1보다 클 때의 뜻은 버전 4에서 분명해졌다. 버전 3 이하는 값을 0과 1로만 정해 두었는데, 변수를 참조하면 다른 값이 들어올 수도 있었다. 버전 4부터는 0보다 큰 값을 모두 TRUE로 표시한다. 운전자가 칸을 바꾸면 VT는 언제나 0이나 1로 알린다.

### Input String (B.8.3, Type 8)

문자열을 받는 칸이다. 문자열에는 글자 하나를 1바이트로 적는 8비트 문자열과, WideChar로 적는 WideString(버전 4부터)이 있다. 첫 두 바이트가 `FF FE`이면 WideString이다([4.6.19.7](/study/isobus/appendix-iso-part06)). 보여 줄 수 있는 문자는 [부속서 K](/study/isobus/appendix-iso-part06-messages)의 문자표에 있으며, 8비트 문자열은 글꼴 종류마다 정해진 ISO 8859 계열의 표를 따른다. 값에는 줄바꿈 같은 서식 문자도 몇 가지 넣을 수 있고, VT는 이것을 [4.6.19.6](/study/isobus/appendix-iso-part06)의 규칙대로 해석해야 한다.

레코드의 길이는 L이 Length일 때 19 + L + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8 | Background colour | 3 | 0~255 |
| 9~10 | Font attributes | 4 | 0~65534 |
| 11~12 | Input attributes | 5 | 0~65534, NULL |
| 13 | Options | 6 | 0~7, 버전 3 이하 0~3 |
| 14~15 | Variable reference | 7 | 0~65534, NULL |
| 16 | Justification | 8 | 0~15, 버전 3 이하 0~2 |
| 17 | Length | - | 0~255 |
| 18부터 | Value | - | Length바이트 |
| 이어서 | Enabled | [9], 버전 4부터 | 0 또는 1 |
| 이어서 | Number of macros to follow | - | 0~255 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Input attributes에는 허용할 문자를 적어 둔 오브젝트의 Object ID를 적는다. VT는 운전자가 넣은 문자열을 여기에 비춰 검사하고, NULL이면 검사하지 않는다. 문자열의 종류에 따라 짝이 정해져 있어서, 8비트 문자열은 Input Attributes를, WideString은 Extended Input Attributes를 참조해야 한다. 값이나 참조하는 String Variable의 종류가 짝과 맞지 않으면 VT는 검사를 하면 안 된다.

Options의 비트는 셋이다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Transparent | 배경을 칠하지 않아 뒤가 비친다 |
| Bit 1(2) | Auto-Wrap | 칸의 폭에 맞춰 줄을 바꾼다 |
| Bit 2(4) | Wrap on Hyphen(버전 4부터) | 붙임표 뒤에서도 줄을 바꾼다 |

Wrap on Hyphen은 Auto-Wrap에 규칙을 하나 더하는 비트다. 켜면 붙임표(`0x2D`)와 그다음 글자 사이에서도 줄을 바꿀 수 있고, Auto-Wrap이 꺼져 있으면 무시된다. 줄을 바꾸는 자세한 규칙은 [4.6.19.5](/study/isobus/appendix-iso-part06)에 있다.

Length는 문자열의 최대 길이를 바이트로 적은 것이다. 짧은 문자열은 뒤를 공백으로 채워 이 길이에 맞춘다. 8비트 문자열인지 WideString인지는 VT가 바꾸면 안 되지만, 작업기는 바꿀 수 있다.

Variable reference에는 String Variable의 Object ID를 적는다. NULL이 아니면 Length와 Value는 쓰이지 않는다. 그렇다고 바이트까지 빠지는 것은 아니다. Value는 변수를 참조할 때도 Length에 적힌 만큼 자리를 차지하므로, 레코드를 읽을 때는 그만큼 건너뛰어야 Enabled의 자리가 맞는다. 보통은 Length를 0으로 적어 Value를 없앤다. 버전 3 이하에서는 반드시 0으로 적어야 한다.

참조하는 String Variable은 255바이트를 넘으면 안 된다. 운전자가 넣은 문자열을 알리는 VT Change String Value 메시지가 길이를 1바이트로 적기 때문이다([H.18](/study/isobus/appendix-iso-part06-messages)).

### Input Number (B.8.4, Type 9)

숫자를 보여 주고 운전자가 바꿀 수 있게 하는 칸이다. 오브젝트에는 정수를 담아 두고, 화면에는 그 정수에 Offset과 Scale을 적용한 값을 보여 준다. 담아 둔 정수를 원시값이라고 한다.

```text
표시값 = (원시값 + Offset) × Scale
```

원시값이 최솟값과 최댓값의 범위를 벗어났을 때도 이 식을 그대로 쓴다. 셈한 값은 Options에 따라 Number of decimals의 자릿수에 맞춰 자르거나 반올림한다. 반올림 오차를 줄이려면 VT가 배정밀도(double precision)로 셈하는 것이 좋다.

운전자가 ENTER로 입력을 마치면 VT는 새 값이 범위 안에 있는지 확인한다. 최솟값과 최댓값도 원시값으로 적혀 있으므로 같은 식을 적용한 뒤에 견준다.

```text
(Min value + Offset) × Scale ≤ 새 값 ≤ (Max value + Offset) × Scale
```

범위를 벗어난 값이면 VT는 ENTER를 무시하고 칸을 연 채로 둬야 한다. 범위 안의 값이면 원시값으로 되돌려 Value나 참조하는 Number Variable에 저장한다.

```text
원시값 = 새 값 ÷ Scale - Offset
```

이 범위는 운전자에게만 걸린다. 작업기는 풀을 보낼 때나 Change Numeric Value 명령으로 범위 밖의 값도 넣을 수 있다. 실제 값으로 셈해 본 예는 [33장](/study/isobus/33-vt-object-records)에 있다.

레코드의 길이는 38 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8 | Background colour | 3 | 0~255 |
| 9~10 | Font attributes | 4 | 0~65534 |
| 11 | Options | 5 | 0~15, 버전 3 이하 0~7 |
| 12~13 | Variable reference | 6 | 0~65534, NULL |
| 14~17 | Value | [14] | 0~4,294,967,295 |
| 18~21 | Min value | 7 | 0~4,294,967,295 |
| 22~25 | Max value | 8 | 0~4,294,967,295 |
| 26~29 | Offset | 9 | -2,147,483,648~2,147,483,647 |
| 30~33 | Scale | 10 | Float |
| 34 | Number of decimals | 11 | 0~7 |
| 35 | Format | 12 | 0 또는 1 |
| 36 | Justification | 13 | 0~15, 버전 3 이하 0~2 |
| 37 | Options 2 | [15], 버전 4부터 | 0~3, 버전 3 이하 0, 1 |
| 38 | Number of macros to follow | - | 0~255 |
| 39부터 | 매크로 목록 | - | 2바이트씩 |

Value, Min value, Max value는 부호 없는 32비트 정수로 적은 원시값이다. VT가 작업기에 값을 알릴 때도 원시값을 보낸다. 원시값에는 음수를 담을 수 없으므로, 음수를 보여 주려면 부호가 있는 Offset을 음수로 적는다. Variable reference에는 Number Variable의 Object ID를 적는다.

Format이 0이면 고정 소수점(`####.nn`)으로, 1이면 지수 표기(`[-]###.nnE[±]##`)로 보여 준다. n의 수는 Number of decimals가 정하는 소수 자릿수다.

Options의 비트는 다음과 같다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Transparent | 배경을 칠하지 않아 뒤가 비친다 |
| Bit 1(2) | Display leading zeros | 왼쪽의 빈자리를 0으로 채운다 |
| Bit 2(4) | Display zero as blank | 표시값이 정확히 0이면 칸을 비운다 |
| Bit 3(8) | Truncate(버전 4부터) | 남는 소수 자리를 잘라 버린다 |

Display leading zeros를 켜면 칸의 폭까지 0을 채운 다음에 정렬한다. 음수 앞에는 빼기 부호가 붙으므로, 칸의 폭을 정할 때 그 자리도 셈에 넣는 것이 좋다. Display zero as blank로 칸을 비우는 경우가 아니라면, VT는 소수점 앞에 숫자를 적어도 하나는 보여 줘야 한다. 2.2나 0.2처럼 쓰고, `.2`처럼 쓰지 않는다는 뜻이다. Truncate가 0이면 반올림한다. 버전 3 이하에서는 자를지 반올림할지가 정해져 있지 않았다.

입력에 관한 설정은 Options 2에 따로 있다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Enabled | 입력을 받는다 |
| Bit 1(2) | real time editing(버전 4부터) | 바꾸는 동안에도 값을 보낸다 |

### Input List (B.8.5, Type 10)

미리 정한 오브젝트 여러 개 가운데 하나를 보여 주고, 운전자가 다른 것을 고를 수 있게 하는 칸이다. 지금 무엇을 보여 줄지는 항목의 번호가 정한다. 번호는 0부터 세며, Value나 참조하는 Number Variable에 들어 있다.

고르는 화면의 모양은 VT가 정한다. +와 - 키로 항목을 하나씩 넘기게 해도 되고, 스크롤 막대가 달린 목록 상자를 띄워도 된다. 어느 쪽이든 칸을 열지 않았을 때는 지금 고른 항목만 보여 줘야 한다. Width와 Height도 목록 상자가 아니라 이 항목이 보이는 칸의 크기다.

VT가 작업기에 알리는 값은 고른 항목의 번호(0~254)다. 255는 아무것도 고르지 않았다는 뜻이고, 작업기가 이 뜻으로 255를 넣을 수 있다. 버전 3 이하에서는 255의 뜻이 정해져 있지 않았다. 운전자는 255도, 목록에 없는 번호도 고를 수 없어야 한다. 그래도 목록에 없는 번호가 들어오는 일은 있다. 목록이 Number Variable을 참조하면, 작업기가 그 변수를 바꾸거나 운전자가 같은 변수를 쓰는 다른 칸을 고칠 수 있기 때문이다.

내용이 없는 항목은 두 가지이고 서로 다르게 다뤄진다. 항목의 Object ID가 NULL이면 보이지 않는 항목이다. 펼친 목록에 자리를 차지하지 않고 운전자가 고를 수도 없지만, 번호는 그대로 하나를 차지해 뒤 항목의 번호가 밀리지 않는다. NULL을 가리키는 Object Pointer이거나 숨은 Container이면 빈 항목이다. 내용은 보이지 않아도 펼친 목록에 자리가 있고, 운전자가 고를 수 있다.

다음 가운데 하나라도 해당하면 VT는 칸에 아무것도 보여 주면 안 된다.

- 번호가 255다.
- 번호가 목록에 없다(항목의 수에서 1을 뺀 값보다 크다).
- 고른 항목의 Object ID가 NULL이다.
- 고른 항목이 NULL을 가리키는 Object Pointer다.
- 고른 항목이 숨은 Container다.

레코드의 길이는 13 + 2n + 2m바이트이고, n은 항목의 수다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8~9 | Variable reference | 3 | 0~65534, NULL |
| 10 | Value | [4] | 0~254, 255 |
| 11 | Number of list items | - | 0~255 |
| 12 | Options | [5], 버전 4부터 | 0~3, 버전 3 이하 0, 1 |
| 13 | Number of macros to follow | - | 0~255 |
| 14부터 | 항목의 Object ID 목록 | - | 2바이트씩, NULL 가능 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Number of list items는 바꿀 수 없고, 목록은 이 수보다 커질 수 없다. 항목을 다른 것으로 바꾸거나 빼는 일은 Change List Item 명령으로 한다. 나중에 늘어날 자리가 필요하면 처음부터 NULL 항목을 넣어 둔다(추론). Options의 비트는 Input Number의 Options 2와 같아서, Bit 0이 Enabled이고 Bit 1이 real time editing(버전 4부터)이다.

버전 3 이하에서 항목으로 넣을 수 있는 것은 Output String, Output Number, Picture Graphic뿐이다. 버전 4부터 넣을 수 있는 오브젝트는 A.1.3의 둘째 표에 있다.

- 받는 명령: Enable/Disable Object, Select Input Object, ESC, Change Numeric Value, Change Attribute, Change List Item, Change Size
- 그 밖의 이벤트: On Refresh, On Entry of Value, On Entry of New Value

배경색 속성이 없으므로 다른 입력 필드와 달리 Change Background Colour는 받지 않는다. 이벤트의 뜻은 B.8.1과 같고, 여기서 값이란 항목의 번호다.

## 출력 필드 (B.9)

### 출력 필드의 공통점 (B.9.1)

값을 보여 주기만 하고 운전자의 입력은 받지 않는 칸이다. Output String, Output Number, Output List의 세 가지가 있고, 저마다 짝이 되는 입력 필드와 구조가 비슷하다. Width, Height, Background colour, Font attributes, Justification의 뜻은 입력 필드의 "글자와 숫자 칸의 공통 속성"에 적은 것과 같다. 다만 Variable reference에 적은 변수에서는 값을 읽기만 하고 저장하지 않는다.

- 받는 명령: Change Background Colour, Change Numeric Value(Output String 제외), Change String Value(Output String만), Change Attribute, Change Size
- 그 밖의 이벤트: On Refresh

Output List는 받는 명령이 조금 달라 B.9.4에 따로 적었다.

### Output String (B.9.2, Type 11)

문자열을 보여 주는 칸이다. 쓸 수 있는 문자와 서식 문자의 규칙은 Input String과 같다.

레코드의 길이는 L이 Length일 때 17 + L + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8 | Background colour | 3 | 0~255 |
| 9~10 | Font attributes | 4 | 0~65534 |
| 11 | Options | 5 | 0~7, 버전 3 이하 0~3 |
| 12~13 | Variable reference | 6 | 0~65534, NULL |
| 14 | Justification | 7 | 0~15, 버전 3 이하 0~2 |
| 15~16 | Length | - | 0~65535 |
| 17부터 | Value | - | Length바이트 |
| 이어서 | Number of macros to follow | - | 0~255 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

Options의 비트는 Input String과 같아서 Transparent, Auto-Wrap, Wrap on Hyphen(버전 4부터)의 순서다. 다른 점은 Length가 2바이트라 문자열이 65535바이트까지 길어질 수 있다는 것이다. 문자열은 8비트 문자열이든 WideString이든 되고, 작업기가 종류를 바꿀 수 있다.

Length가 0이면 Value는 레코드에서 빠진다. 0이 아니면 변수를 참조하더라도 그 길이만큼 자리를 차지하고, 짧은 문자열은 뒤를 공백으로 채운다. 변수를 참조할 때는 Length를 0으로 적어도 되며, 버전 3 이하에서는 반드시 0으로 적어야 한다. 매크로의 수를 적는 바이트가 문자열 뒤에 오므로, 그 자리는 문자열의 길이에 따라 움직인다.

### Output Number (B.9.3, Type 12)

정수를 받아 서식에 맞춰 보여 주는 칸이다. 표시값을 셈하는 식은 Input Number와 같다.

```text
표시값 = (원시값 + Offset) × Scale
```

레코드의 길이는 29 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8 | Background colour | 3 | 0~255 |
| 9~10 | Font attributes | 4 | 0~65534 |
| 11 | Options | 5 | 0~15, 버전 3 이하 0~7 |
| 12~13 | Variable reference | 6 | 0~65534, NULL |
| 14~17 | Value | [12] | 0~4,294,967,295 |
| 18~21 | Offset | 7 | -2,147,483,648~2,147,483,647 |
| 22~25 | Scale | 8 | Float |
| 26 | Number of decimals | 9 | 0~7 |
| 27 | Format | 10 | 0 또는 1 |
| 28 | Justification | 11 | 0~15, 버전 3 이하 0~2 |
| 29 | Number of macros to follow | - | 0~255 |
| 30부터 | 매크로 목록 | - | 2바이트씩 |

Options의 네 비트와 Format, Number of decimals의 뜻도 Input Number와 같다. 자릿수에 맞춰 자르거나 반올림하는 것, 칸을 비우지 않는 한 소수점 앞에 숫자를 적어도 하나 보여 줘야 하는 것, 배정밀도로 셈하는 것이 좋다는 것까지 그대로다. 운전자가 고치지 않는 칸이라 최솟값과 최댓값, Options 2는 없다.

### Output List (B.9.4, Type 37)

여러 오브젝트 가운데 하나를 골라 보여 주는 칸으로, 버전 4에서 추가되었다. Input List에서 운전자가 고르는 기능을 뺀 것으로 보면 된다. 작업기가 항목의 번호를 바꾸면 보이는 오브젝트가 바뀐다.

레코드의 길이는 12 + 2n + 2m바이트이고, n은 항목의 수다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8~9 | Variable reference | 3 | 0~65534, NULL |
| 10 | Value | [4] | 0~254, 255 |
| 11 | Number of list items | - | 0~255 |
| 12 | Number of macros to follow | - | 0~255 |
| 13부터 | 항목의 Object ID 목록 | - | 2바이트씩, NULL 가능 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

번호를 0부터 세는 것, 255가 고르지 않았다는 뜻인 것, 목록의 크기를 바꿀 수 없는 것은 Input List와 같다. 칸에 아무것도 보여 주지 않는 다섯 경우도 같다. 항목으로 넣을 수 있는 오브젝트는 Input List보다 많아서, Button과 입력 필드도 넣을 수 있다(A.1.3의 첫 표).

- 받는 명령: Change Numeric Value, Change Attribute, Change List Item, Change Size
- 그 밖의 이벤트: On Refresh

배경색 속성이 없으므로 다른 출력 필드와 달리 Change Background Colour는 받지 않는다.

## 도형 (B.10)

### 선을 그리는 규칙 (B.10.1)

도형에는 Output Line, Output Rectangle, Output Ellipse, Output Polygon이 있다. 선의 색과 굵기는 Line Attributes 오브젝트를, 안을 채우는 방법은 Fill Attributes 오브젝트를 참조해 정한다([B.14](/study/isobus/appendix-iso-part06-objects-2)).

VT는 선을 이루는 점마다 정사각형 붓을 찍는다고 보면 된다. 붓의 한 변은 Line Attributes의 Line width이고, 이 값이 0이면 선을 그리지 않는다. 붓은 두 가지 방법 가운데 하나로 찍어야 한다. 점이 붓의 왼쪽 위 모서리에 오게 찍거나, 선의 방향에 맞춰 붓을 돌려 선을 더 매끈하게 한다. 가장자리를 부드럽게 하는 안티앨리어싱을 써도 된다.

1픽셀보다 굵은 선은 도형의 안쪽으로 굵어져도, 바깥쪽으로 굵어져도, 양쪽으로 똑같이 굵어져도 된다. 다만 오브젝트의 영역 안에 다 들어가서 잘리는 선이 없어야 한다. 선의 끝점은 도형을 둘러싼 사각형이 정한 길이를 넘어서 그리면 안 된다. 다각형, 그리고 타원 가운데 양 끝을 이어 닫는 모양에서는 이웃한 선이 한 점에서 만나야 한다.

### Output Line (B.10.2, Type 13)

선 하나를 그린다. 선이 시작하는 자리는 부모가 자식 목록에 적은 위치에서 나온다.

레코드의 길이는 11 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Line attributes | 1 | 0~65534 |
| 6~7 | Width | 2 | 0~65535 |
| 8~9 | Height | 3 | 0~65535 |
| 10 | Line Direction | 4 | 0 또는 1 |
| 11 | Number of macros to follow | - | 0~255 |
| 12부터 | 매크로 목록 | - | 2바이트씩 |

Width와 Height는 선의 길이가 아니라 선을 둘러싼 가상의 사각형 크기(픽셀)다. 부모가 적은 위치를 (X, Y)라고 하면 사각형은 (X + Width - 1, Y + Height - 1)까지이고, 이 밖은 잘린다. 선은 이 사각형의 대각선이며, Line Direction이 두 대각선 가운데 하나를 고른다. 선의 굵기를 W라고 하면 시작점과 끝점은 다음과 같다.

| Line Direction | 시작점 | 끝점 |
|---|---|---|
| 0, 왼쪽 위에서 오른쪽 아래로 | (X, Y) | (X + Width - W, Y + Height - W) |
| 1, 왼쪽 아래에서 오른쪽 위로 | (X, Y + Height - W) | (X + Width - W, Y) |

굵기만큼 빼는 것은 끝점에 찍은 붓이 사각형을 벗어나지 않게 하려는 것이다. 위치가 (10, 20)이고 Width와 Height가 9, 굵기가 2인 선을 방향 0으로 그리면 끝점은 (17, 27)이다. 거기에 찍은 2 × 2 붓이 (18, 28)까지 덮어 사각형의 끝과 꼭 맞는다. 사각형이 붓보다 작으면 뺀 결과가 X나 Y보다 작아질 수 있는데, 그때는 X나 Y를 그대로 쓴다.

- 받는 명령: Change End Point, Change Attribute, Change Size
- 그 밖의 이벤트: On Refresh

Change End Point는 Width, Height, Line Direction을 한꺼번에 바꾸는 명령이다. VT는 선을 다시 그리고 부모 마스크를 refresh한다.

### Output Rectangle (B.10.3, Type 14)

사각형을 그린다. 네 변 가운데 일부만 그릴 수도 있다.

레코드의 길이는 13 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Line attributes | 1 | 0~65534 |
| 6~7 | Width | 2 | 0~65535 |
| 8~9 | Height | 3 | 0~65535 |
| 10 | Line suppression | 4 | 0~15 |
| 11~12 | Fill attributes | 5 | 0~65534, NULL |
| 13 | Number of macros to follow | - | 0~255 |
| 14부터 | 매크로 목록 | - | 2바이트씩 |

Width와 Height는 픽셀로 적은 크기다. 위치를 (X, Y), 선의 굵기를 W라고 하면 (X + Width - 1, Y + Height - 1)까지가 그릴 수 있는 영역이고, 시작점과 마주 보는 끝점은 (X + Width - W, Y + Height - W)다. Fill attributes가 NULL이면 안을 채우지 않는다.

Line suppression은 그리지 않을 변을 고른다. 0이면 네 변을 모두 그리고, 여러 비트를 함께 켜도 된다.

| 비트(값) | 그리지 않는 변 |
|---|---|
| Bit 0(1) | 윗변(Y가 가장 작은 쪽) |
| Bit 1(2) | 오른쪽 변(X가 가장 큰 쪽) |
| Bit 2(4) | 아랫변(Y가 가장 큰 쪽) |
| Bit 3(8) | 왼쪽 변(X가 가장 작은 쪽) |

안을 채운 사각형에서 변을 빼면 테두리였을 픽셀만 그리지 않고, 안쪽은 그대로 채운다. 이때 테두리가 몇 픽셀인지는 선의 굵기로 따져야 한다.

- 받는 명령: Change Size, Change Attribute
- 그 밖의 이벤트: On Refresh

### Output Ellipse (B.10.4, Type 15)

타원이나 원을 그린다. 두 각으로 구간을 정해 호나 부채꼴만 그릴 수도 있다.

레코드의 길이는 15 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Line attributes | 1 | 0~65534 |
| 6~7 | Width | 2 | 0~65535 |
| 8~9 | Height | 3 | 0~65535 |
| 10 | Ellipse type | 4 | 0~3 |
| 11 | Start angle | 5 | 0~180 |
| 12 | End angle | 6 | 0~180 |
| 13~14 | Fill attributes | 7 | 0~65534, NULL |
| 15 | Number of macros to follow | - | 0~255 |
| 16부터 | 매크로 목록 | - | 2바이트씩 |

Width와 Height는 타원을 둘러싼 가상의 사각형 크기이고, 그릴 수 있는 영역은 사각형과 같은 방법으로 정해진다. Fill attributes가 NULL이면 안을 채우지 않는다.

각도는 1바이트에 들어가도록 반으로 나눠 적는다. 시계의 3시 방향이 0°이고 반시계 방향으로 잰다. 그래서 12시 방향(90°)은 45, 9시 방향(180°)은 90, 한 바퀴(360°)는 180이 된다. 뒤에 나오는 계기와 휜 막대그래프도 각도를 이렇게 적는다.

Ellipse type은 Start angle에서 End angle까지의 호를 어떻게 마무리할지 정한다.

| 값 | 이름 | 모양 |
|---:|---|---|
| 0 | Closed Ellipse | 각도와 상관없이 닫힌 타원 |
| 1 | Open Ellipse | 두 각 사이의 호만 |
| 2 | Closed Ellipse Segment | 호의 두 끝을 중심과 이은 부채꼴 |
| 3 | Closed Ellipse Section | 호의 두 끝을 직선으로 이은 모양 |

값이 1이나 3일 때 두 각이 같으면 닫힌 타원을 그린다. 2일 때는 다르다. 중심에서 그 각이 가리키는 테두리의 점까지 선 하나만 그리고, 선의 폭은 테두리의 폭과 같게 해야 한다. segment와 section은 이름만 보고 바꿔 읽기 쉬운데, 자세한 것은 "표준 안에서 엇갈리는 곳"에 적었다.

원이 아닌 타원을 그릴 때는 각도에 더 주의하는 것이 좋다. 두 각 사이의 각도는 그려진 모양에서 재었을 때 정확해야 한다. 예를 들어 45°에서 315°까지 그리면 오른쪽에 90°가 비어야 하고, 높이를 폭의 절반으로 줄인 타원에서도 그래야 한다. 원을 그린 다음 세로로 눌러 타원을 만드는 흔한 방법을 쓰면 비는 각도가 90°보다 작아진다. 화면의 픽셀이 정사각형이 아니어서 생기는 차이까지 맞출 필요는 없다.

- 받는 명령: Change Size, Change Attribute
- 그 밖의 이벤트: On Refresh

### Output Polygon (B.10.5, Type 16)

점을 이어 다각형을 그린다. 목록의 첫 점에서 시작해 적힌 순서대로 잇는다. 점은 적어도 셋이어야 하고, 그보다 적으면 이 오브젝트는 있을 수 없다.

레코드의 길이는 p가 점의 수일 때 14 + 4p + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8~9 | Line attributes | 3 | 0~65534 |
| 10~11 | Fill attributes | 4 | 0~65534, NULL |
| 12 | Polygon type | 5 | 0~3 |
| 13 | Number of points | - | 3~255 |
| 14 | Number of macros to follow | - | 0~255 |
| 15부터 | 점 목록 | - | 4바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

점 하나는 X 2바이트와 Y 2바이트이고, 다각형의 왼쪽 위 모서리에서 잰다. 자식의 위치와 달리 부호가 없어서 0~65535만 적는다. Width와 Height는 다각형을 둘러싼 가상의 사각형 크기이고, 그릴 수 있는 영역은 사각형과 같은 방법으로 정해진다. Fill attributes가 NULL이면 안을 채우지 않는다.

Polygon type은 안을 채울 때 VT가 알맞은 방법을 고르도록 다각형의 생김새를 알려 준다.

| 값 | 이름 | 생김새 |
|---:|---|---|
| 0 | Convex | 어떤 수평선과도 두 점에서만 만난다 |
| 1 | Non-Convex | 두 점보다 더 만날 수 있지만 변은 교차하지 않는다 |
| 2 | Complex | 변이 서로 교차한다 |
| 3 | Open | 열려 있어 채울 수 없다 |

열린 다각형이 아니라면 작업기는 생김새를 알려 줘야 하고, 모르면 Complex로 적는 것이 좋다. Complex를 채우는 방법은 앞의 두 가지에도 통하기 때문이다. 그래서 VT도 Complex를 채우는 방법만 구현하고 이 속성을 무시해도 된다.

채울 때는 even-odd 규칙을 써야 한다. 어떤 점에서 바깥으로 직선을 그어 변과 홀수 번 만나면 그 점을 안쪽으로 보는 규칙이라, 변이 교차해 겹친 부분은 비어 보인다. 또 다른 흔한 규칙인 non-zero winding은 지원하지 않는다.

Open이 아닌데 점이 닫혀 있지 않으면 VT가 첫 점과 마지막 점을 이어 닫아야 한다. Polygon type은 열린 것에서 닫힌 것으로, 또는 닫힌 것에서 열린 것으로만 바꿀 수 있다. 닫힌 종류끼리는 바꿀 수 없다.

- 받는 명령: Change Attribute, Change Size, Change Polygon Point(버전 4부터), Change Polygon Scale(버전 4부터)
- 그 밖의 이벤트: On Refresh

Change Polygon Point는 점 하나를 옮기고, Change Polygon Scale은 사각형의 크기를 바꾸면서 모든 점을 같은 비율로 옮긴다. Change Size는 사각형의 크기만 바꾸고 점은 그대로 둔다. 점을 바꾸는 두 명령에는 전용 이벤트가 없고 On Refresh가 일어난다. On Refresh에는 매크로를 걸 수 없으므로(A.2), 점이 바뀔 때 매크로를 실행할 방법은 없다.

## 계기와 막대그래프 (B.11)

### 값과 범위 (B.11.1)

Output Meter, Output Linear Bar Graph, Output Arched Bar Graph는 값 하나가 최솟값과 최댓값 사이의 어디쯤인지를 그림으로 보여 준다. 값은 모두 0~65535의 정수다.

값이 그 범위를 벗어날 때의 규칙은 버전 4부터 정해져 있다. 최솟값보다 작으면 최솟값인 것처럼, 최댓값보다 크면 최댓값인 것처럼 그려야 한다. 최솟값이 최댓값과 같거나 더 크게 적혀 있으면 값이 얼마든 최솟값인 것처럼 그린다. 막대그래프의 목표값에도 같은 규칙을 쓴다. 버전 3 이하에서는 이런 경우가 정해져 있지 않았다.

값은 오브젝트의 Value에 직접 적거나 Number Variable에서 가져온다. Variable reference가 NULL이면 Value를 쓰고, 그렇지 않으면 거기에 적힌 변수의 값을 쓴다. Number Variable은 32비트 정수까지 담지만, 이 오브젝트들이 참조하는 변수의 값은 0~65535 안에 있어야 한다.

세 오브젝트에는 같은 점이 더 있다. 모두 투명하게 그려지므로, 아래에 다른 오브젝트를 깔아 계기판의 바탕을 꾸밀 수 있다. 부모가 적는 위치는 바늘이나 막대의 방향과 상관없이 언제나 둘러싼 사각형의 왼쪽 위 모서리다. 받는 명령과 이벤트도 셋이 똑같다.

- 받는 명령: Change Numeric Value, Change Attribute, Change Size
- 그 밖의 이벤트: On Refresh

### Output Meter (B.11.2, Type 17)

바늘이 도는 계기다. 정사각형 안에 꼭 맞는 원을 따라 호를 그리고, 값에 따라 바늘을 돌린다. 자세한 모양은 VT가 정한다. 바늘이 움직일 때 아래에 깐 오브젝트가 지워지지 않게 하는 것도 VT가 할 일이다.

레코드의 길이는 21 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6 | Needle colour | 2 | 0~255 |
| 7 | Border colour | 3 | 0~255 |
| 8 | Arc and tick colour | 4 | 0~255 |
| 9 | Options | 5 | 0~15 |
| 10 | Number of ticks | 6 | 0~255 |
| 11 | Start angle | 7 | 0~180 |
| 12 | End angle | 8 | 0~180 |
| 13~14 | Min value | 9 | 0~65535 |
| 15~16 | Max value | 10 | 0~65535 |
| 17~18 | Variable reference | 11 | 0~65534, NULL |
| 19~20 | Value | [12] | 0~65535 |
| 21 | Number of macros to follow | - | 0~255 |
| 22부터 | 매크로 목록 | - | 2바이트씩 |

Width 하나가 정사각형의 폭이자 높이이고, 계기는 이 정사각형을 벗어날 수 없다. Border colour와 Arc and tick colour는 테두리와 호, 눈금을 그릴 때만 쓰인다. 무엇을 그릴지는 Options가 정한다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Draw Arc | 호를 그린다 |
| Bit 1(2) | Draw Border | 테두리를 그린다 |
| Bit 2(4) | Draw Ticks | 눈금을 그린다 |
| Bit 3(8) | Deflection Direction | 값이 커지면 시계 방향으로 돈다 |

각도는 Output Ellipse처럼 반으로 나눠 적으며, 호는 Start angle에서 End angle까지 반시계 방향으로 펼쳐진다. 두 각이 같으면 호가 한 바퀴(360°)로 닫힌다. Min value는 바늘이 호의 시작에 있을 때, Max value는 끝에 있을 때의 값이다. 어느 쪽이 시작인지는 바늘이 도는 방향에 달렸다. Deflection Direction이 0(반시계 방향)이면 Start angle 쪽이, 1(시계 방향)이면 End angle 쪽이 시작이다(추론).

눈금이 하나면 호의 가운데에 놓는다. 둘 이상이면 호의 양 끝에 하나씩 놓고, 나머지는 그 사이에 고르게 놓는다. 눈금의 길이는 Width의 10 %가 권장되고, 계기가 아주 작아도 1픽셀은 되는 것이 좋다.

### Output Linear Bar Graph (B.11.3, Type 18)

곧은 막대그래프나 온도계다. 둘러싼 사각형 안에서 위, 아래, 왼쪽, 오른쪽 가운데 한 방향으로 자란다. 목표값이나 경고 수준을 선으로 함께 표시할 수도 있다.

레코드의 길이는 24 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8 | Colour | 3 | 0~255 |
| 9 | Target line colour | 4 | 0~255 |
| 10 | Options | 5 | 0~63 |
| 11 | Number of ticks | 6 | 0~255 |
| 12~13 | Min value | 7 | 0~65535 |
| 14~15 | Max value | 8 | 0~65535 |
| 16~17 | Variable reference | 9 | 0~65534, NULL |
| 18~19 | Value | [12] | 0~65535 |
| 20~21 | Target value variable reference | 10 | 0~65534, NULL |
| 22~23 | Target value | 11 | 0~65535 |
| 24 | Number of macros to follow | - | 0~255 |
| 25부터 | 매크로 목록 | - | 2바이트씩 |

Width와 Height는 둘러싼 사각형의 크기이고 막대는 이 사각형을 벗어날 수 없다. Colour는 막대를 채우는 색이자 테두리의 색이다. 목표값도 값처럼 변수에서 가져올 수 있어서, Target value variable reference가 NULL일 때만 Target value를 쓴다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Draw border | 테두리를 그린다 |
| Bit 1(2) | Draw target line | 목표선을 그린다 |
| Bit 2(4) | Draw ticks | 눈금을 그린다 |
| Bit 3(8) | Bar graph type | 채우지 않고 값의 자리에 선만 긋는다 |
| Bit 4(16) | Axis orientation | 막대가 가로로 놓인다 |
| Bit 5(32) | Direction | 오른쪽이나 위로 자란다 |

막대가 자라는 방향은 Bit 4와 Bit 5를 함께 봐야 정해진다. Bit 4가 0이면 막대가 세로로 놓여, Bit 5가 1일 때 위로, 0일 때 아래로 자란다. Bit 4가 1이면 가로로 놓여, Bit 5가 1일 때 오른쪽으로, 0일 때 왼쪽으로 자란다.

값이 범위를 벗어나면 막대가 가득 차거나 비어 보인다. 목표값이 벗어나면 목표선이 막대의 한쪽 끝에 놓인다. 어느 쪽이든 VT가 오류를 알리지는 않는다. 눈금은 막대를 따라 놓이고, 놓는 규칙은 계기와 같다.

### Output Arched Bar Graph (B.11.4, Type 19)

휘어진 막대그래프다. 둘러싼 사각형 안에 꼭 맞는 타원을 따라 막대를 그린다. 막대가 휘었을 뿐 값과 목표값을 보여 주는 방법은 곧은 막대그래프와 같다. 범위를 벗어난 값을 다루는 방법도 같다.

레코드의 길이는 27 + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Height | 2 | 0~65535 |
| 8 | Colour | 3 | 0~255 |
| 9 | Target line colour | 4 | 0~255 |
| 10 | Options | 5 | 0~31 |
| 11 | Start angle | 6 | 0~180 |
| 12 | End angle | 7 | 0~180 |
| 13~14 | Bar graph width | 8 | 0~65535 |
| 15~16 | Min value | 9 | 0~65535 |
| 17~18 | Max value | 10 | 0~65535 |
| 19~20 | Variable reference | 11 | 0~65534, NULL |
| 21~22 | Value | [14] | 0~65535 |
| 23~24 | Target value variable reference | 12 | 0~65534, NULL |
| 25~26 | Target value | 13 | 0~65535 |
| 27 | Number of macros to follow | - | 0~255 |
| 28부터 | 매크로 목록 | - | 2바이트씩 |

Options에는 눈금이 없고, 그 자리인 Bit 2는 정의되어 있지 않아 0으로 두는 것이 좋다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Draw border | 시작선과 끝선까지 테두리를 그린다 |
| Bit 1(2) | Draw a target line | 목표선을 그린다 |
| Bit 2(4) | 정의 없음 | 0을 권장 |
| Bit 3(8) | Bar graph type | 채우지 않고 값의 자리에 선만 긋는다 |
| Bit 4(16) | Deflection | 시계 방향으로 자란다 |

각도를 적는 법과, 두 각이 같으면 호가 한 바퀴로 닫힌다는 규칙은 계기와 같다. 막대는 Deflection이 0이면 Start angle에서 반시계 방향으로, 1이면 End angle에서 시계 방향으로 자란다.

Bar graph width는 막대의 굵기(픽셀)다. 전체 폭의 절반보다도, 전체 높이의 절반보다도 작게 정하는 것이 좋다. Change Size로 오브젝트를 줄이다 보면 굵기가 절반을 넘을 수 있지만, VT가 이것을 이유로 풀을 거부하면 안 된다. VT는 그릴 때만 굵기를 줄여 써도 되고, 줄인 값을 오브젝트에 저장하면 안 된다.

## 그림 (B.12)

### Picture Graphic (B.12.1, Type 20)

비트맵 그림이다. 그림 데이터와 함께 원래 크기와 화면에 보일 폭을 적으면, VT가 그 폭에 맞춰 그림을 늘리거나 줄인다. 높이는 가로세로 비율이 그대로이도록 VT가 셈한다. 원래 크기가 40 × 20인 그림의 Width를 80으로 적으면 화면에는 80 × 40으로 보인다. 픽셀 하나까지 원래 그림과 같아야 하면 Width를 원래 폭과 같게 적는다([4.6.20](/study/isobus/appendix-iso-part06)).

레코드의 길이는 D가 그림 데이터의 바이트 수일 때 17 + D + 2m바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Width | 1 | 0~65535 |
| 6~7 | Actual width | [4] | 0~65535 |
| 8~9 | Actual height | [5] | 0~65535 |
| 10 | Format | [6] | 0~2 |
| 11 | Options | 2 | 0~7 |
| 12 | Transparency colour | 3 | 0~255 |
| 13~16 | Number of bytes in raw data | - | 0~4,294,967,295 |
| 17 | Number of macros to follow | - | 0~255 |
| 18부터 | 그림 데이터 | - | 1바이트씩 |
| 이어서 | 매크로 목록 | - | 2바이트씩 |

매크로의 수는 그림 데이터 앞에 있지만 매크로 목록은 데이터 뒤에 온다. 그래서 목록의 자리는 데이터의 길이에 따라 움직인다.

Format은 픽셀 하나를 몇 비트로 적었는지를 나타낸다. 픽셀에 적힌 값은 표준 팔레트의 색 번호다(A.3).

| Format | 이름 | 바이트당 픽셀 | 색 번호 |
|---:|---|---:|---|
| 0 | Monochrome | 8 | 0, 1 |
| 1 | 4-bit colour | 2 | 0~15 |
| 2 | 8-bit colour | 1 | 0~255 |

Monochrome의 흰색은 화면 장치에 따라 다른 색으로 보일 수 있다. Options는 그림을 보여 주는 방법과 데이터의 압축을 정한다.

| 비트(값) | 이름 | 1이면 |
|---|---|---|
| Bit 0(1) | Transparent | 투명색 픽셀에서 뒤가 비친다 |
| Bit 1(2) | Flashing | 그림이 깜빡인다 |
| Bit 2(4) | Run-Length Encoded | 데이터가 압축되어 있다 |

Bit 0이 0이면 모든 픽셀을 적힌 색으로 그려 뒤가 비치지 않는다. 1이면 색 번호가 Transparency colour와 같은 픽셀 자리에 그 아래의 배경이나 오브젝트가 보인다. 깜빡이는 모양과 빠르기는 VT가 정한다. Bit 2는 실행 중에 Change Attribute로 바꿀 수 없으며, 바꾸라는 명령이 와도 VT가 그 비트를 무시해야 한다.

Number of bytes in raw data에 압축 전의 크기를 적는지 압축 뒤의 크기를 적는지는 표준에 나와 있지 않다. 이 수만큼 건너뛰어야 매크로 목록의 자리를 찾을 수 있으므로 레코드에 실제로 실린 바이트 수, 곧 압축한 뒤의 크기로 봐야 한다(추론). 공개된 구현인 AgIsoStack++도 이렇게 읽는다.

- 받는 명령: Change Attribute
- 그 밖의 이벤트: On Refresh

Change Size는 받지 않으므로, 보이는 크기를 바꿀 때는 Change Attribute로 Width를 바꾼다. 투명이나 깜빡임 비트가 바뀔 때도 On Refresh가 일어난다.

### 그림 데이터의 배치와 압축 (B.12.2)

그림 데이터는 픽셀을 한 줄씩 적은 것이다. 줄 안에서는 왼쪽에서 오른쪽으로, 줄은 위에서 아래로 간다. 한 바이트에 픽셀이 여럿 들어가면 왼쪽 픽셀이 높은 자리에 온다. 그래서 Monochrome은 바이트의 가장 높은 비트부터, 4-bit colour는 높은 쪽 4비트(니블)부터 읽는다.

줄은 언제나 새 바이트에서 시작한다. 한 줄이 바이트의 중간에서 끝나면 남는 자리를 0으로 채우고, VT는 그 자리를 무시한다. 폭이 10픽셀이고 높이가 2줄인 Monochrome 그림을 흰색(1)으로 가득 채운다고 하자. 한 줄이 2바이트이고 둘째 바이트에서 6비트가 남으므로, 데이터는 `FF C0 FF C0`이다. 4-bit colour에서 폭이 홀수일 때도 줄마다 마지막 바이트의 낮은 니블이 0이 된다.

모든 픽셀을 채우고도 데이터가 남으면 VT는 남은 바이트를 무시해야 한다. 데이터가 모자라 색이 정해지지 않은 픽셀이 생기면 오류다. VT는 이 오류를 End of Object Pool response([C.2.5](/study/isobus/appendix-iso-part06-commands))나 VT Change Active Mask 메시지([H.14](/study/isobus/appendix-iso-part06-messages))로 작업기에 알려야 한다.

그림은 보낼 양도, VT가 보관할 양도 많다. 그래서 그림을 되도록 작은 크기로 만들어 보내는 것이 권장된다. 데이터를 더 줄이고 싶으면 run-length encoding으로 압축한다. 같은 바이트가 몇 번 되풀이되는지와 그 바이트의 값을 2바이트로 짝지어 적는 방법이다.

```text
압축 전    00 00 00 00 00 00 03 03 03 01 01 02    12바이트
압축 뒤    06 00 03 03 02 01 01 02                 8바이트
```

`00`이 여섯 번, `03`이 세 번, `01`이 두 번, `02`가 한 번이라는 뜻이고, 크기는 33 % 줄었다. 짝의 첫 바이트가 0이면 둘째 바이트는 무시한다. 이 방법을 고른 것은 VT가 따로 버퍼를 두지 않고도 받는 대로 풀 수 있기 때문이다. 같은 값이 잘 이어지지 않는 복잡한 그림은 오히려 커질 수 있다. 그럴 때는 압축하지 않은 데이터를 보내고 Options의 Bit 2를 끄는 것이 좋다.

## 변수 (B.13)

### 변수의 쓰임 (B.13.1)

변수는 다른 오브젝트가 가져다 쓸 값을 담아 두는 오브젝트다. 숫자를 담는 Number Variable과 문자열을 담는 String Variable이 있다. 참조로만 쓰이므로 부모의 자식 목록에 직접 넣을 수 없다. 여러 오브젝트가 변수 하나를 참조하면 값을 한 번만 바꿔도 모두 함께 바뀐다. 예를 들어 계기와 숫자가 같은 값을 보여 줄 때 둘이 변수 하나를 참조하게 하면, 명령 하나로 둘 다 고칠 수 있다([4.6.11.3](/study/isobus/appendix-iso-part06)).

값을 바꾸는 명령을 받으면 On Change Value가 일어난다. VT는 이 변수를 참조하는 오브젝트 가운데 지금 보이는 것을 모두 다시 그리고, 그 부모를 refresh한다. 레코드에 매크로 목록이 없으므로 이 이벤트에 매크로를 걸 수는 없다.

### Number Variable (B.13.2, Type 21)

부호 없는 32비트 정수 하나를 담는다. 레코드는 7바이트이고, Byte 4~7이 값인 Value다. AID는 `[1]`이고 범위는 0~4,294,967,295다. 값은 Change Numeric Value 명령으로 바꾼다.

### String Variable (B.13.3, Type 22)

길이가 정해진 문자열을 담는다. 레코드의 길이는 L이 Length일 때 5 + L바이트다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 4~5 | Length | - | 0~65535 |
| 6부터 | Value | - | Length바이트 |

Length보다 짧은 문자열은 뒤를 공백으로 채우는 것이 좋다. 문자열은 8비트 문자열이든 WideString이든 되고, 작업기가 종류를 바꿀 수 있다. 내용은 Change String Value 명령으로 바꾼다. Length는 변수를 정의한 뒤에는 바꿀 수 없다. 더 긴 문자열을 담아야 하면 Length를 늘린 오브젝트를 새로 보내 갈아 끼운다([C.2.6](/study/isobus/appendix-iso-part06-commands)).

## 표준 안에서 엇갈리는 곳

표준의 두 자리가 서로 다르게 적혀 있거나, 적힌 대로 읽으면 헷갈리는 곳을 모았다. 다른 제조사의 장치와 연결할 때 어긋나기 쉬우므로 어느 쪽을 따랐는지도 적었다.

### 선택 기능인 오브젝트 (A.1.1과 B.17, B.18)

오브젝트 타입의 목록에는 Graphics Context와 Colour Map이 버전 4 이후로 줄곧 선택 기능인 것처럼 적혀 있다. 두 오브젝트를 정의한 [B.18](/study/isobus/appendix-iso-part06-objects-2)과 [B.17](/study/isobus/appendix-iso-part06-objects-2)은 버전 4와 버전 5에서만 선택이고 버전 6부터는 필수라고 하며, 버전 6 VT의 요구를 모은 [4.1.1](/study/isobus/appendix-iso-part06)도 Graphics Context를 온전히 지원하라고 한다. 이 페이지는 버전을 나눠 적은 쪽을 따랐다.

### 제조사 고유 이벤트의 버전 (A.2)

이벤트 목록에서 240~254번은 버전 4 이하에만 해당한다고 표시되어 있고, 버전 5부터 이 번호가 무엇인지는 적혀 있지 않다. 제조사 고유 기능을 다룬 [4.6.24](/study/isobus/appendix-iso-part06)는 버전을 가리지 않고 제조사 고유 이벤트가 있다고 하므로, 버전 5 이후에도 뜻이 이어지는 것으로 보았다(추론).

### 예약된 function code (A.4)

번호를 모아 둔 목록은 `D3`~`DE`를 예약으로 적었다. 그런데 `D3`~`D6`은 버전 5에서 Extended Get Versions를 비롯한 네 메시지에 배정되었다. 실제로 비어 있는 것은 `D7`~`DE`다.

### 소리 중단 메시지의 응답 (A.4와 H.23)

번호 목록에는 VT Control Audio Signal Termination(`0A`)이 메시지로만 있고 응답이 없다. 메시지를 하나씩 정의한 [H.23](/study/isobus/appendix-iso-part06-messages)에는 작업기가 보내는 응답이 있으며, 버전 5 이하에는 응답이 없었다고 적혀 있다. 버전 6부터는 활성화 메시지에 반드시 응답해야 하므로([H.1](/study/isobus/appendix-iso-part06-messages)), 이 메시지에도 응답한다.

### 목록 끝의 NULL 포인터 (B.5와 4.5.3.5)

Soft Key Mask의 목록 끝에 있는 NULL 포인터를 쪽 수에 넣지 않는 것을 B.5는 권고로, [4.5.3.5](/study/isobus/appendix-iso-part06)는 요구로 적었다. 요구를 따르면 두 곳을 모두 만족한다.

### 0일 때 칸을 비우는 조건 (B.8.4와 B.9.3)

Display zero as blank가 칸을 비우는 때를 Input Number는 표시값이 정확히 0일 때로, Output Number는 오브젝트의 값이 정확히 0일 때로 적었다. Offset이 0이 아니거나 작은 값을 반올림해 0으로 보여 주는 경우에는 둘의 결과가 달라진다. 이런 값을 보여 주는 칸에서는 이 비트에 기대지 않는 편이 안전하다(추론).

### Input List가 포커스를 받을 때의 메시지 (B.8.5)

Input List의 이벤트 표에는 포커스가 바뀔 때 보내는 메시지로 VT Select Input Object만 있다. 다른 입력 필드의 표에는 Select Input Object response도 함께 있다. 명령으로 포커스를 바꾸면 응답을 보내고 이 메시지는 보내지 않는다는 규칙([H.8](/study/isobus/appendix-iso-part06-messages))은 오브젝트를 가리지 않으므로, Input List도 다르지 않다고 보았다.

### 타원의 segment와 section (B.10.4)

Ellipse type 2의 이름은 Closed Ellipse Segment, 3의 이름은 Closed Ellipse Section이다. 기하에서는 직선으로 잘라 낸 활꼴을 segment라고 부르므로, 이름만 보면 2가 활꼴이고 3이 부채꼴이라고 읽기 쉽다.

표준의 내용은 그 반대를 가리킨다. 네 종류를 차례로 보여 주는 예에서 셋째가 중심과 이은 부채꼴이고, 넷째가 두 끝을 직선으로 이은 모양이다. type 2에서 두 각이 같으면 중심에서 테두리까지 선 하나를 그으라는 규칙도, 부채꼴을 한없이 좁힌 모양과 맞는다. 공개된 VT 구현인 AgIsoVirtualTerminal도 2를 부채꼴로 그린다. 이 페이지도 이쪽을 따랐다.

두 각이 같을 때의 규칙도 둘이 겹친다. 하나는 type이 0보다 크면 닫힌 타원으로 그리라 하고, 다른 하나는 type 2면 선 하나를 그으라 한다. 뒤의 것이 더 좁은 경우를 말하므로 예외로 보았다.
