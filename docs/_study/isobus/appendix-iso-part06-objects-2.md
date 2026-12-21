---
title: "표준 정리: Part 6 속성, 창, 확장 오브젝트"
description: "VT 오브젝트 가운데 글꼴과 선, 포인터와 매크로, 색 표, 창과 키 묶음, 외부 참조, 애니메이션과 그림(B.14~B.29)의 레코드 바이트와 규칙을 정리한다."
date: 2026-12-21
tags: [ISOBUS, ISO11783, 표준정리]
prev: /study/isobus/appendix-iso-part06-objects-1
next: /study/isobus/appendix-iso-part06-commands
---

# ISO 11783-6 속성, 창, 확장 오브젝트

::: info 이 문서에 대해
ISO 11783-6:2018(4판)을 학습 목적으로 다시 정리한 비공식 요약이다. 규범으로 판단해야 할 때는 표준 문서를 확인한다.
:::

작업기의 화면은 운전석에 있는 공용 화면 장치인 VT(Virtual Terminal)가 대신 그려 준다. 작업기는 글자, 숫자 칸, 버튼 같은 부품을 하나씩 바이트로 적어 VT에 올리고, VT는 이것을 읽어 화면을 만든다. 이 부품 하나를 오브젝트, 한데 모은 것을 오브젝트 풀이라고 한다.

ISO 11783-6의 부속서 B는 오브젝트를 종류마다 한 절씩 정의한다. 이 페이지는 그 뒤쪽인 B.14~B.29를 다룬다. 글자나 버튼처럼 화면에 바로 보이는 부품은 대부분 [앞쪽(B.1~B.13)](/study/isobus/appendix-iso-part06-objects-1)에 있고, 여기에는 그 부품을 돕거나 화면의 쓰임을 넓히는 오브젝트가 모여 있다. 여러 부품이 함께 쓸 글꼴을 담아 두고(B.14), VT가 스스로 실행할 명령을 묶어 두고(B.16), 색 번호의 뜻을 바꾸고(B.17, B.26), 여러 작업기의 창을 한 화면에 모으고(B.19, B.20), 다른 작업기의 오브젝트를 가져와 보여 준다(B.22~B.24).

풀을 올리고 명령을 보내는 쪽은 표준의 말을 따라 Working Set이라고 부른다. 작업기 하나의 기능을 함께 맡은 제어 장치들의 묶음이다.

이 페이지는 바이트와 규칙을 찾아보는 자료라서 표준의 절 순서를 그대로 따르고, 제목에 절 번호와 오브젝트의 Type 번호를 적었다. VT의 오브젝트를 처음 배운다면 [32장](/study/isobus/32-vt-object-pool-basics)과 [33장](/study/isobus/33-vt-object-records)을 먼저 읽는다. 창과 색은 [34장](/study/isobus/34-vt-layout-color), 매크로는 [38장](/study/isobus/38-vt-macro-input)에서 자세히 설명한다.

표준은 반드시 지킬 것과 권하는 것을 엄격히 가른다. 이 페이지에서도 문장 끝을 보면 어느 쪽인지 알 수 있다.

- "해야 한다", "안 된다": 표준의 요구(shall)
- "좋다", "권장된다": 권고(should)
- "해도 된다": 허용(may)

::: details 이 페이지의 차례
[[toc]]
:::

## 오브젝트의 종류와 VT 버전

여기 나오는 오브젝트 스무 가지는 쓰이는 방식에 따라 둘로 나뉜다. Object Pointer, Graphics Context, External Object Pointer, Animation, Scaled Graphic은 화면 한 장에 해당하는 마스크나 오브젝트를 묶는 Container 같은 부모 안에 자식으로 놓여 화면에 나타난다. 나머지는 부모 안에 놓지 않는다. 풀에 넣어 두기만 하면 다른 오브젝트가 가리켜 쓰거나 VT가 찾아서 쓴다.

VT는 버전마다 쓸 수 있는 오브젝트가 다르다. 이 페이지에서 버전만 적은 것은 VT의 버전이다.

- 버전 조건 없음: Font Attributes, Line Attributes, Fill Attributes, Input Attributes, Object Pointer, Macro
- 버전 4부터: Extended Input Attributes, Colour Map, Graphics Context, Window Mask, Key Group, Object Label Reference List
- 버전 5부터: External Object Definition, External Reference NAME, External Object Pointer, Animation
- 버전 6부터: Colour Palette, Graphic Data, Scaled Graphic, Working Set Special Controls

버전 4에서 더해진 것 가운데 Colour Map, Graphics Context, Window Mask, Key Group은 VT가 기능을 갖추지 않아도 되는 선택 사항이다. 앞의 둘은 버전 6부터 필수가 된다. 기능이 없는 VT도 레코드는 읽어 넘길 수 있어야 하므로, Working Set은 이런 오브젝트가 든 풀을 그대로 올릴 수 있다. VT가 무엇을 지원하는지는 Get Supported Objects로 묻는다([D.14](/study/isobus/appendix-iso-part06-commands)).

## 레코드의 공통 구조

오브젝트 하나를 바이트로 적은 것을 레코드라고 한다. 오브젝트의 종류가 달라도 레코드의 뼈대는 같다. 앞머리 3바이트 뒤에 그 종류의 속성이 정해진 순서로 놓이고, 자식이나 매크로처럼 개수가 그때그때 다른 것은 맨 뒤에 목록으로 붙는다.

![앞머리, 고정 속성, 개수 칸, 자식 목록, 매크로 목록이 차례로 이어진 오브젝트 레코드의 구조](/images/study-isobus/16-record-anatomy-light.png)
![앞머리, 고정 속성, 개수 칸, 자식 목록, 매크로 목록이 차례로 이어진 오브젝트 레코드의 구조](/images/study-isobus/16-record-anatomy-dark.png)

앞머리는 오브젝트의 번호인 Object ID 2바이트와 종류를 나타내는 Type 1바이트다. Object ID는 0~65534이고 같은 풀 안에서 겹치면 안 된다. 65535(`0xFFFF`)는 아무 오브젝트도 가리키지 않는다는 뜻으로 비워 둔 번호이며, 이 페이지에서는 NULL이라고 적는다. 2바이트 이상인 값은 모두 낮은 자리 바이트부터 적는다.

다음 절부터 나오는 표는 레코드를 앞에서부터 한 칸씩 적은 것이다. 바이트 열은 레코드의 첫 바이트를 1로 세었을 때의 자리이고, AID 열은 속성마다 붙은 번호다. AID가 대괄호에 싸여 있으면 읽기만 할 수 있고, 대괄호가 없으면 Change Attribute 명령으로 바꿀 수 있다. AID가 없는 속성에는 `-`를 적었다.

비트마다 뜻이 따로 있는 값도 많다. 이 페이지는 비트를 0부터 센다. VT 표준이 비트마스크의 가장 낮은 자리를 Bit 0으로 정했기 때문이다. 예약된 비트에는 0을 넣는다.

### 이벤트와 매크로 목록

화면에 나타나거나 명령으로 속성이 바뀌는 것처럼, 오브젝트에 생기는 일을 이벤트라고 한다. 이벤트가 일어날 때 VT가 스스로 실행하도록 명령을 묶어 둔 것이 매크로다(B.16). 레코드에는 어느 이벤트에 어느 매크로를 실행할지 짝지어 적어 둘 수 있고, 이 짝 하나를 매크로 참조라고 한다.

참조의 수는 Number of macros to follow에 적고, 참조들은 레코드 맨 뒤에 늘어놓는다. 걸어 둘 매크로가 없어도 개수 칸은 빼지 않고 0을 적어야 한다. 참조 하나는 이벤트의 번호(Event ID)와 매크로의 번호(Macro ID)가 1바이트씩, 모두 2바이트다.

이렇게는 255번 매크로까지만 걸 수 있어서, 버전 5부터는 더 큰 번호를 거는 4바이트 참조도 쓴다. `FF`, Macro ID의 낮은 바이트, Event ID, Macro ID의 높은 바이트를 차례로 적는다. 예를 들어 이벤트 16에 매크로 300(`0x012C`)을 걸면 `FF 2C 10 01`이다. 이런 참조는 하나를 2로 세어 개수 칸에 더해야 한다([4.6.22.3](/study/isobus/appendix-iso-part06)).

매크로 목록이 없는 오브젝트도 있다. 그런 오브젝트에도 이벤트는 일어나지만 매크로를 걸 자리가 없다. 이 페이지에서 매크로 목록이 있는 것은 Font, Line, Fill, Input Attributes와 Window Mask, Key Group, Animation, Scaled Graphic의 여덟 가지다.

아래에서 이벤트 이름 뒤의 괄호에 적은 수가 Event ID다. On Refresh만은 번호가 없어 매크로를 걸 수 없다. 이미 보이는 오브젝트를 다시 그려야 할 때, 이를테면 겹쳐 있던 다른 오브젝트가 움직여 그림이 지워졌을 때 일어나는 이벤트다.

### 허용되는 명령

오브젝트마다 받을 수 있는 명령이 정해져 있다. 버스로 명령을 받은 VT는 정해진 이벤트를 일으키고, 그 명령의 응답을 돌려준다. 명령과 응답의 바이트는 [부속서 F](/study/isobus/appendix-iso-part06-commands)에 있다.

속성의 지금 값을 묻는 Get Attribute Value는 Graphic Data(B.27)를 뺀 모든 오브젝트에 쓸 수 있으므로, 절마다 되풀이해 적지 않았다. 이 메시지는 버전 4부터 있다.

## 속성 오브젝트 (B.14)

### 여럿이 함께 쓰는 속성 (B.14.1)

화면의 글자 수십 개가 같은 글꼴을 쓴다면, 글자마다 글꼴을 적는 것보다 한 곳에 적어 두고 함께 가리키는 편이 낫다. 이렇게 여러 오브젝트가 함께 쓸 속성을 담은 것이 **속성 오브젝트**(attribute object)다. 하나를 고치면 그것을 가리키는 오브젝트가 모두 함께 바뀌므로 화면의 모양을 고르게 유지하기 쉽다.

글꼴, 선, 채우기를 담는 것이 하나씩 있고, 운전자가 입력할 수 있는 글자를 정하는 것이 둘 있다. 모두 다른 오브젝트가 가리켜 쓸 뿐이며, 부모 오브젝트의 자식으로 직접 넣지는 못한다.

글꼴, 선, 채우기 오브젝트는 바꾸는 방법도 같다. 속성을 한꺼번에 바꾸는 전용 명령이 있고, Change Attribute로 하나씩 바꾸거나 레코드를 새로 올려도 된다. 어느 명령을 쓰든 VT는 그 오브젝트를 가리키면서 화면에 보이는 오브젝트를 모두 다시 그리고, 그 부모도 새로 그린다. 일어나는 이벤트만 명령에 따라 다르다.

| 오브젝트 | 전용 명령 | 전용 명령의 이벤트 |
|---|---|---|
| Font Attributes | Change Font Attributes | On Change Font Attributes(11) |
| Line Attributes | Change Line Attributes | On Change Line Attributes(12) |
| Fill Attributes | Change Fill Attributes | On Change Fill Attributes(13) |

Change Attribute로 바꾸면 셋 모두 On Change Attribute(9)가 일어난다.

### Font Attributes (B.14.2, Type 23)

글자의 색과 크기, 문자 집합, 스타일을 정한다. Output String이나 Input Number처럼 글자를 보여 주는 오브젝트가 이것을 가리킨다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 23 |
| 4 | Font colour | 1 | 0~255, 글자 색 |
| 5 | Font size | 2 | 크기 번호 또는 높이 |
| 6 | Font type | 3 | 문자 집합 번호 |
| 7 | Font style | 4 | 비트마스크 |
| 8 | Number of macros to follow | - | 0~255 |
| 9~ | 매크로 참조 | - | 하나에 2바이트 |

Font size의 뜻은 Font style의 Bit 7에 따라 갈린다. Bit 7이 0이면 모든 글자의 폭이 같은 고정폭 글꼴이고, Font size에는 정해진 크기 열다섯 가지 가운데 하나의 번호를 적는다. 크기는 폭 × 높이로 읽고 단위는 픽셀이다.

| 번호 | 고정폭 크기 | 번호 | 고정폭 크기 |
|---:|---|---:|---|
| 0 | 6 × 8 | 8 | 32 × 48 |
| 1 | 8 × 8 | 9 | 48 × 64 |
| 2 | 8 × 12 | 10 | 64 × 64 |
| 3 | 12 × 16 | 11 | 64 × 96 |
| 4 | 16 × 16 | 12 | 96 × 128 |
| 5 | 16 × 24 | 13 | 128 × 128 |
| 6 | 24 × 32 | 14 | 128 × 192 |
| 7 | 32 × 32 | 15~ | 없는 번호 |

Bit 7이 1이면 글자마다 폭이 다른 비례 글꼴이다. 이때 Font size는 번호가 아니라 글꼴의 높이를 픽셀로 적은 값이며, 8부터 VT가 지원하는 가장 큰 글꼴의 높이까지 쓸 수 있다. 그 한계는 Get Text Font Data response로 알 수 있다([D.7](/study/isobus/appendix-iso-part06-commands)). 가장 큰 글꼴이 48 × 64라고 답한 VT라면 8~64를 쓰는 식이다. 비례 글꼴은 버전 4부터 있는 선택 기능이라서, 쓰기 전에 VT가 지원하는지 먼저 물어야 한다([4.6.19.4](/study/isobus/appendix-iso-part06)).

Font type은 8비트 문자열의 바이트를 어느 문자 표로 읽을지 정하는 번호다. 버전 3까지는 0(ISO 8859-1), 1(ISO 8859-15), 255(제조사 고유)만 쓴다. 버전 4부터는 2(ISO 8859-2), 4(ISO 8859-4), 5(ISO 8859-5, 키릴 문자), 7(ISO 8859-7, 그리스 문자)과 240~254(제조사 고유)도 쓸 수 있다. 문자 표는 [부속서 K](/study/isobus/appendix-iso-part06-messages)에 있다. 유니코드로 적은 WideString에는 문자 표를 고를 일이 없으므로 이 값을 무시한다.

Font style은 비트마다 스타일을 하나씩 켠다.

| 비트 | 1일 때의 모양 |
|---:|---|
| 0 | 굵게(Bold) |
| 1 | 취소선(Crossed Out) |
| 2 | 밑줄(Underlined) |
| 3 | 기울임(Italic) |
| 4 | 반전(Inverted) |
| 5 | 반전과 Bit 0~3의 스타일이 번갈아 깜빡임 |
| 6 | 숨김(Hidden)과 Bit 0~4의 스타일이 번갈아 깜빡임 |
| 7 | 비례 글꼴(버전 4부터) |

여러 비트를 함께 켤 수 있고, 모두 0이면 보통 글자다. 반전은 배경색과 글자색을 맞바꾸는 것이며, 배경을 투명하게 두는 규칙은 이때도 그대로 적용해야 한다. 두 깜빡임이 모두 켜져 있으면 Bit 6이 앞선다. Bit 6은 글자와 배경을 함께 숨기므로, 숨는 동안에는 글자 오브젝트 전체가 화면에서 사라진다. 버전 3까지는 Bit 7이 없어 Font style의 범위가 0~127이다.

실행 중에 글꼴을 바꿀 때는 Change Font Attributes를 쓰는 편이 안전하다. Change Attribute로 하나씩 바꾸다 보면 VT가 지원하지 않는 크기와 스타일이 짝지어질 수 있고, 그러면 오브젝트 풀이 무효가 된다. 예를 들어 고정폭 글꼴을 높이 40의 비례 글꼴로 바꾸면서 Font size부터 40으로 고치면, 아직 고정폭이라 40은 없는 번호가 된다. Change Font Attributes는 네 속성을 한 번에 바꾸므로 이런 중간 상태를 거치지 않는다.

### Line Attributes (B.14.3, Type 24)

선이나 사각형 같은 도형 오브젝트(B.10)의 선과 테두리를 어떤 색, 두께, 무늬로 그릴지 정한다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 24 |
| 4 | Line colour | 1 | 0~255, 선 색 |
| 5 | Line width | 2 | 0~255, 두께(픽셀) |
| 6~7 | Line art | 3 | 0~65535, 선 무늬 |
| 8 | Number of macros to follow | - | 0~255 |
| 9~ | 매크로 참조 | - | 하나에 2바이트 |

선은 한 변이 Line width인 정사각형 붓을 찍어 나가며 그린다. Line width가 0이면 선을 그리지 않는다.

Line art는 붓을 찍을 자리와 건너뛸 자리를 정하는 16비트 무늬다. 높은 비트부터 차례로 읽어, 1이면 선 색으로 찍고 0이면 건너뛰어 배경색이 보이게 둔다. `00110011`이 이어지는 무늬라면 두 칸을 비우고 두 칸을 찍는 일이 되풀이된다. 비트 하나가 붓 한 칸이라서, 같은 무늬도 선이 두꺼워지면 그만큼 길게 늘어난다. 아래는 토막과 점이 번갈아 나오는 무늬 `0xF2F2`를 두께 1과 2로 그린 모습이며, `#`이 찍힌 픽셀이다.

```text
0xF2F2   1111001011110010
두께 1   ####..#.####..#.                    16픽셀
두께 2   ########....##..########....##..    32픽셀
```

무늬가 0인 자리에서 선이 끝나면 끝점은 비어 보인다. 위의 무늬로 두께 1, 길이 8픽셀인 선을 그으면 `####..#.`처럼 마지막 픽셀이 빈다. 끝점의 자리를 계산할 수 있다고 해서 그 픽셀이 꼭 그려지는 것은 아니다. 무늬가 도형의 꼭짓점을 지날 때 이어 갈지 새로 시작할지는 VT가 정한다([4.6.21](/study/isobus/appendix-iso-part06)).

### Fill Attributes (B.14.4, Type 25)

도형의 안쪽을 채울지, 채운다면 무엇으로 채울지 정한다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 25 |
| 4 | Fill type | 1 | 0~3 |
| 5 | Fill colour | 2 | 0~255, 채울 색 |
| 6~7 | Fill pattern | 3 | 0~65534, NULL |
| 8 | Number of macros to follow | - | 0~255 |
| 9~ | 매크로 참조 | - | 하나에 2바이트 |

나머지 두 속성 가운데 무엇을 쓸지는 Fill type이 정한다.

| Fill type | 채우는 방법 |
|---:|---|
| 0 | 채우지 않음 |
| 1 | 선 색으로 채움 |
| 2 | Fill colour의 색으로 채움 |
| 3 | Fill pattern이 가리키는 그림을 무늬로 채움 |

Fill colour는 Fill type이 2일 때, Fill pattern은 3일 때만 쓰고 나머지 경우에는 무시한다. Fill pattern에는 무늬로 쓸 Picture Graphic의 Object ID를 적는다. Fill type이 3인데 이 값이 NULL이면 채우지 않아야 한다.

::: warning 무늬로 채울 때 지킬 두 가지
- 실행 중에 Fill type을 0, 1, 2에서 3으로 바꿀 때는 Fill pattern을 먼저, Fill type을 나중에 바꿔야 한다. 순서가 뒤바뀌면 VT가 어떻게 동작할지 예측할 수 없다.
- 무늬로 쓰는 Picture Graphic에는 줄 끝에 남는 비트가 없어야 한다. 흑백이나 16색 VT를 단순하게 만들 수 있게 하려는 규칙이다. 한 바이트에 8픽셀이 들어가는 흑백(Format 0)은 폭이 8의 배수, 2픽셀이 들어가는 16색(Format 1)은 2의 배수여야 한다. 어기면 VT는 End of Object Pool response나 VT Change Active Mask로 오류를 알려야 한다.
:::

무늬는 원본 크기 그대로 쓰며, 도형이 아니라 화면의 왼쪽 위를 기준으로 되풀이한다. 그래서 이웃한 도형끼리도 무늬가 어긋나지 않는다([4.6.21](/study/isobus/appendix-iso-part06)).

### Input Attributes (B.14.5, Type 26)

운전자가 Input String에 넣을 수 있는 글자를 제한한다. Input String이 이 오브젝트를 가리키면, VT는 운전자가 넣는 글자를 확인해 허용되지 않은 글자가 들어가지 못하게 막아야 한다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 26 |
| 4 | Validation type | [1] | 0, 1 |
| 5 | Length | - | 0~255, 문자열 길이 L |
| 6~(5+L) | Validation string | - | 8비트 문자열 |
| 6+L | Number of macros to follow | - | 0~255 |
| 7+L~ | 매크로 참조 | - | 하나에 2바이트 |

Validation type이 0이면 Validation string에 적은 글자만 받고, 1이면 적은 글자만 막는다. 숫자만 받는 칸이라면 Validation type에 0, Validation string에 `0123456789`를 적으면 된다. 표의 L은 Length에 적은 바이트 수다. 이 예에서는 L이 10이므로 매크로 개수 칸은 Byte 16에 온다.

이 확인은 8비트 문자열에만 쓴다. Validation string부터 8비트 문자열이어야 하고, Input String의 값이나 그것이 가리키는 String Variable이 8비트 문자열이 아니면 VT는 글자를 확인하지 않아야 한다. 유니코드를 쓰는 WideString에는 다음 절의 Extended Input Attributes를 쓴다.

Validation string은 Change String Value로 바꿀 수 있으며, 이때 On Change Value(16)가 일어난다. Validation type은 읽기 전용이다.

### Extended Input Attributes (B.14.6, Type 38)

WideString을 넣는 Input String에 같은 일을 하는 오브젝트로, 버전 4부터 있다. 유니코드에는 문자가 들어갈 자리가 100만 개를 넘어 하나하나 적을 수 없으므로, 글자 대신 문자의 범위를 적는다.

유니코드는 문자 번호를 65,536개씩 끊어 코드플레인 17개로 나눈다. 코드플레인 0이 U+0000~U+FFFF, 1이 U+10000~U+1FFFF이고 16까지 있다. 레코드에는 코드플레인마다 한 묶음씩, 그 안에서 쓸 문자 범위를 적는다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 38 |
| 4 | Validation type | [1] | 0, 1 |
| 5 | Number of code planes to follow | - | 1~17 |
| 6~ | 코드플레인 묶음 | - | 개수만큼 반복 |

Validation type은 Input Attributes와 같아서 0이면 적은 문자만 받고 1이면 적은 문자만 막는다. Byte 6부터 이어지는 묶음 하나는 다음과 같다.

| 크기(바이트) | 속성 | 값 |
|---:|---|---|
| 1 | Code plane number | 0~16 |
| 1 | Number of character ranges to follow | 1~255 |
| 2 | First character | 0~65535 |
| 2 | Last character | 0~65535 |

첫 문자와 끝 문자의 쌍은 범위의 수만큼 되풀이한다. 두 칸에는 문자 번호에서 코드플레인을 뺀 낮은 16비트만 적고, 끝 문자는 첫 문자와 같거나 커야 한다. 묶음의 길이가 범위의 수에 따라 달라지므로, 앞 묶음을 다 읽어야 다음 묶음이 어디서 시작하는지 알 수 있다.

예를 들어 숫자와 한글 음절, 그리고 트럭과 트랙터 그림 문자만 받는 오브젝트는 21바이트가 된다. 들여 쓴 줄이 코드플레인 묶음이다.

```text
28 00                Object ID 40
26                   Type 38
00                   Validation type 0: 적은 문자만 받는다
02                   코드플레인 2개
  00 02              코드플레인 0, 범위 2개
     30 00 39 00     U+0030~U+0039  숫자 0~9
     00 AC A3 D7     U+AC00~U+D7A3  한글 음절
  01 01              코드플레인 1, 범위 1개
     9A F6 9C F6     U+1F69A~U+1F69C  트럭과 트랙터 그림 문자
```

범위에는 VT가 지원하지 않는 문자가 섞여 있어도 된다. VT는 그런 문자를 무시하고 나머지로 확인해야 하므로, 위의 그림 문자를 모르는 VT에서는 숫자와 한글만 받는 칸이 된다. 거꾸로 Input String의 값이나 그것이 가리키는 String Variable이 WideString이 아니면 아무 글자도 확인하지 않아야 한다.

이 오브젝트를 바꾸는 명령은 없고 매크로 목록도 없다. 내용을 바꾸려면 레코드를 다시 올린다.

## Object Pointer (B.15, Type 27)

화면의 한 자리에 그때그때 다른 오브젝트를 보여 주고 싶을 때 쓰는 자리표다. 마스크에 포인터를 놓아두고 포인터가 가리키는 대상만 바꾸면, 마스크는 그대로인데 그 자리의 그림이 바뀐다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 27 |
| 4~5 | Value | [1] | 0~65534, NULL |

Value에는 보여 줄 오브젝트의 Object ID를 적고, NULL이면 그 자리에 아무것도 그리지 않는다. 대상은 Change Numeric Value로 바꾸며, 이때 On Change Value(16)가 일어난다. VT는 이전 오브젝트를 숨기고 새 오브젝트를 보여 준 뒤 부모를 새로 그린다.

포인터는 자식을 담는 오브젝트라면 거의 어디에나 놓을 수 있고, 보조 입력의 옛 방식인 Type 1 오브젝트에만 놓지 못한다. 그렇다고 아무 오브젝트나 가리켜도 되는 것은 아니다. 포인터가 놓인 부모가 직접 담지 못하는 오브젝트는 포인터를 거쳐도 보여 줄 수 없다. 부모마다 담을 수 있는 자식은 [A.1.3](/study/isobus/appendix-iso-part06-objects-1)에 있다. 다른 Object Pointer를 가리키는 것만은 언제나 된다.

잘못된 대상으로 바꾸었을 때 VT가 그 자리에서 오류를 알리는지, 마스크를 띄울 때 알리는지는 VT마다 다르다([4.6.11.5](/study/isobus/appendix-iso-part06)).

## Macro (B.16, Type 28)

VT가 Working Set의 지시를 기다리지 않고 스스로 실행할 명령을 적어 두는 오브젝트다. 이벤트에 걸어 두면 그 일이 생길 때 실행된다. 명령으로 직접 실행할 수도 있다. Execute Macro(버전 4부터)는 매크로 번호를 1바이트로 적으므로 255번까지만 실행하고, Execute Extended Macro(버전 5부터)는 2바이트로 적어 모든 번호를 실행한다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~255(버전 5부터 0~65534) |
| 3 | Type | [0] | 28 |
| 4~5 | Number of bytes to follow | - | 0~65535 |
| 6~ | Command | - | 명령 하나 이상 |

Command에는 명령 메시지를 부속서 F의 형식 그대로 이어 붙인다. 명령 하나가 8바이트보다 짧으면 남는 자리를 `FF`로 채워 8바이트에 맞춰야 한다. 예를 들어 2바이트 문자열을 넣는 Change String Value는 7바이트라서 `FF` 하나를 덧붙인다. 8바이트보다 긴 명령도 이렇게 맞춰야 하는지는 표준이 정하지 않는다.

매크로에는 부속서 F의 명령만 담을 수 있고, 그중에도 담지 못하는 것이 있다. 명령마다 담을 수 있는지는 [A.4](/study/isobus/appendix-iso-part06-objects-1)에 표시되어 있다. 풀에 없는 오브젝트를 건드리는 명령이 들어 있으면 매크로는 제대로 실행될 수 없다. 이런 어긋남이 없도록 실행 전에 맞춰 두는 것은 Working Set의 책임이다. 여러 매크로가 이어서 일어날 때의 실행 순서는 [4.6.11.4](/study/isobus/appendix-iso-part06)에 있다.

## Colour Map (B.17, Type 39)

오브젝트에는 실제 색이 아니라 색 번호가 적혀 있고, VT는 이 번호로 팔레트에서 색을 찾는다. Colour Map은 그 사이에 끼어 번호를 다른 번호로 바꿔 주는 표다. 배경이나 테두리에 쓴 색 번호가 몇 가지뿐이라면, 오브젝트를 하나하나 고치지 않고 표만 갈아 끼워 화면의 배색을 한꺼번에 바꿀 수 있다. 버전 4와 버전 5에서는 VT가 지원하지 않아도 되고, 버전 6부터는 필수다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 39 |
| 4~5 | Number of colour indexes to follow | - | 2, 16, 256 |
| 6~ | Colour Map | - | 칸마다 0~255 |

Colour Map의 첫 칸은 색 번호 0의 자리, 둘째 칸은 1의 자리다. 칸마다 그 번호를 몇 번 색으로 보여 줄지 1바이트로 적는다. 칸에 `1, 0, 2, 3, …`을 차례로 적은 표를 고르면 0번은 1번 색으로, 1번은 0번 색으로 나와 검정과 흰색이 뒤바뀐다. 번호가 뜻하는 실제 색은 [A.3](/study/isobus/appendix-iso-part06-objects-1)의 표준 팔레트에 있고, 버전 6부터는 이 팔레트도 바꿀 수 있다(B.26).

칸의 수는 VT가 낼 수 있는 색의 수(Graphic Type)에 맞춘다. 흑백(0)이면 2, 16색(1)이면 16, 256색(2)이면 256이다. 더 많은 것은 괜찮아서, 256칸짜리를 흑백 VT에 올리면 VT는 앞의 두 칸만 쓴다. 하지만 VT가 낼 수 있는 색보다 적으면 안 된다.

풀에는 Colour Map을 여러 개 넣어 둘 수 있다. 풀을 올린 직후에는 번호를 바꾸지 않는 기본 Colour Map이 쓰인다. 그 뒤 Select Colour Map or Palette 명령으로 하나를 고르면, 그 Working Set의 풀에 든 모든 오브젝트에 새 표가 적용된다. 다른 Working Set의 화면은 바뀌지 않는다. 고른 표에 그 VT가 낼 수 없는 값이 들어 있으면 VT는 이 명령의 응답으로 실패를 알린다. 버전 6에서는 처음부터 쓸 Colour Map을 Working Set Special Controls(B.29)로 정해 둘 수도 있다.

표에 적은 값을 바꾸는 명령은 없다. 다른 배색이 필요하면 미리 여러 개를 올려 두고 골라 쓰거나 레코드를 다시 올린다.

## Graphics Context (B.18, Type 36)

다른 출력 오브젝트는 종류마다 보여 줄 모양이 정해져 있다. Graphics Context는 Working Set이 실행 중에 선과 도형, 글자를 마음대로 그려 넣을 수 있는 빈 그림판이다. 밭을 지나온 자리를 작업기 그림 뒤로 칠해 나가는 정밀 농업 화면에 알맞다. 버전 4와 버전 5에서는 VT가 지원하지 않아도 되고, 버전 6부터는 필수다.

### 캔버스와 뷰포트

그림판 전체를 **캔버스**(canvas)라고 하고, 그 가운데 화면에 보이는 부분을 **뷰포트**(viewport)라고 한다. 캔버스의 픽셀은 오브젝트가 기억한다. 그래서 오브젝트가 화면에서 사라지거나 다른 마스크로 넘어가도 그려 둔 것이 남는다.

마스크나 Container에 자식으로 놓이는 것은 뷰포트이고, 뷰포트의 크기가 곧 화면에서 차지하는 크기다. 큰 지도를 캔버스에 그려 두고 뷰포트의 위치만 옮기면 지도를 밀어 가며 볼 수 있다. 뷰포트의 크기와 위치는 실행 중에도 바꿀 수 있지만, 캔버스의 크기를 바꾸려면 오브젝트를 새로 올려야 한다.

캔버스에 그린 내용은 Store Version 명령으로 저장되지 않는다. 남겨 두려면 풀을 저장하기 전에 캔버스를 Picture Graphic으로 복사한다.

이 오브젝트를 지원하지 않는 VT는 NULL을 가리키는 Object Pointer처럼 다룬다. 아무것도 그리지 않지만, 열린 Input List에서는 고를 수 있는 자리 하나를 차지한다.

::: warning 메모리를 많이 쓴다
캔버스의 픽셀을 모두 기억하려면 그만큼 메모리가 든다. 256색 VT라면 적어도 폭 × 높이 바이트다. 메모리가 모자라 풀이 거부되지 않도록, 꼭 필요한 곳에만 작게 쓰는 것이 좋다. 풀을 올리기 전에 Get Memory로 메모리가 충분한지 물을 때는 이 크기도 더하며, 계산식은 [D.2](/study/isobus/appendix-iso-part06-commands)에 있다. 이 오브젝트를 지원하지 않는 VT는 캔버스에 메모리를 쓰지 않으므로 그 크기를 빼도 된다.
:::

### 그리는 방법

그리는 일은 모두 Graphics Context 명령 하나로 한다. 선 긋기나 지우기, 글자 쓰기 같은 세부 명령을 번호로 고르며, 대부분 CAN 프레임 하나에 들어간다([F.56](/study/isobus/appendix-iso-part06-commands)). 매크로에 담아 두면 버스를 거치지 않고 더 빨리 그릴 수 있다.

색이나 선 굵기 같은 설정은 오브젝트가 기억하므로, 여러 번 쓸 설정도 한 번만 정하면 된다. 다음에 그릴 자리는 graphics cursor가 나타내고, 무언가를 그리고 나면 커서가 그 끝자리로 옮겨 간다. 그래서 그림 하나는 명령을 차례로 이어 붙인 절차가 된다.

선에 쓸 Line Attributes를 미리 정해 두었다고 하자. 60 × 40 캔버스에 그래프의 세로축과 가로축을 긋고 빨간 꺾은선을 시작하는 과정은 다음과 같다.

| 순서 | 세부 명령 | 끝난 뒤의 커서 |
|---:|---|---|
| 1 | Set Background Colour(흰색) | 그대로 |
| 2 | Set Foreground Colour(검정) | 그대로 |
| 3 | Set Graphics Cursor(0, 0) | (0, 0) |
| 4 | Erase Rectangle(60, 40) | (59, 39) |
| 5 | Set Graphics Cursor(5, 3) | (5, 3) |
| 6 | Draw Line(0, 32) | (5, 35) |
| 7 | Draw Line(50, 0) | (55, 35) |
| 8 | Move Graphics Cursor(-50, 0) | (5, 35) |
| 9 | Set Foreground Colour(빨강) | 그대로 |
| 10 | Draw Line(12, -9) | (17, 26) |

Draw Line에 적는 수는 끝점의 좌표가 아니라 지금 커서에서 떨어진 거리이며, 세로는 아래쪽이 양수다. 지우는 명령도 커서를 사각형의 오른쪽 아래 픽셀로 옮긴다. 그래서 5번에서 커서를 다시 잡지 않으면 축이 엉뚱한 곳에서 시작한다. 9번에서 색을 바꾼 뒤로는 새 색을 정할 때까지 모든 선이 빨강이다.

Picture Graphic처럼 투명 옵션도 있어서, Graphics Context 여러 장을 겹쳐 층처럼 쓸 수 있다. 지도를 그린 층과 지나온 자리를 그린 층을 나눠 두면, 지도는 그대로 둔 채 지나온 자리만 지울 수 있다.

### 레코드

레코드는 34바이트로 길이가 고정되어 있다. 앞의 23바이트에는 앞머리에 이어 뷰포트와 캔버스의 크기, 뷰포트와 커서의 위치가 들어간다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 36 |
| 4~5 | Viewport Width | 1 | 0~32767 |
| 6~7 | Viewport Height | 2 | 0~32767 |
| 8~9 | Viewport X | 3 | -32768~32767 |
| 10~11 | Viewport Y | 4 | -32768~32767 |
| 12~13 | Canvas Width | [5] | 0~32767 |
| 14~15 | Canvas Height | [6] | 0~32767 |
| 16~19 | Viewport Zoom | 7 | float, -32.0~32.0 |
| 20~21 | Graphics Cursor X | 8 | -32768~32767 |
| 22~23 | Graphics Cursor Y | 9 | -32768~32767 |

크기의 단위는 픽셀이다. 뷰포트와 커서의 위치는 캔버스의 왼쪽 위 픽셀을 (0, 0)으로 잡아 적으며, 뷰포트는 캔버스 밖으로 나가도 된다. Viewport Zoom은 뷰포트에 보이는 그림의 배율이다. 1.0이면 원래 크기, 2.0이면 두 배, 0.5면 절반으로 보이고 캔버스의 그림 자체는 바뀌지 않는다. 범위에는 0과 음수도 들어 있지만 그 뜻은 표준이 정하지 않는다.

뒤의 11바이트는 그리기 설정이다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 24 | Foreground Colour | 10 | 0~255 |
| 25 | Background Colour | 11 | 0~255 |
| 26~27 | Font Attributes Object | 12 | 0~65534, NULL |
| 28~29 | Line Attributes Object | 13 | 0~65534, NULL |
| 30~31 | Fill Attributes Object | 14 | 0~65534, NULL |
| 32 | Format | 15 | 0~2 |
| 33 | Options | 16 | 0~3, 비트마스크 |
| 34 | Transparency Colour | 17 | 0~255 |

가운데 세 칸에는 글자, 선과 테두리, 채우기에 쓸 속성 오브젝트를 적는다. 글자를 쓰지 않으면 첫 칸을, 선을 그리지 않으려면 둘째 칸을, 채우지 않으려면 셋째 칸을 NULL로 둔다.

무슨 색으로 그릴지는 Options의 Bit 1이 정한다. 0이면 이 오브젝트의 Foreground Colour와 Background Colour를 쓰고, 1이면 위의 세 속성 오브젝트에 적힌 색을 쓴다. Bit 0은 투명 여부다. 0이면 모든 픽셀이 제 색으로 나와 아래가 비치지 않고, 1이면 Transparency Colour와 색 번호가 같은 픽셀에서 배경이나 아래에 있는 오브젝트가 보인다. 불투명일 때 Transparency Colour는 무시한다. Bit 2~7은 예약이다.

Background Colour는 그리기 말고 캔버스를 채우는 데도 쓰인다. VT는 풀을 읽을 때 캔버스를 이 색으로 채우고, 실행 중에 이 속성을 바꾸면 캔버스를 새 색으로 다시 채운다. 배경색만 바꾸려다 그려 둔 것을 모두 지우는 일이 없도록 조심한다.

Format은 캔버스의 색 종류이고, 번호의 뜻은 Picture Graphic(B.12)과 같다. 색 종류에 따라 픽셀 하나가 차지하는 크기도 다르다.

| Format | 색 종류 | 1바이트의 픽셀 수 |
|---:|---|---:|
| 0 | 흑백, 색 번호 0~1 | 8 |
| 1 | 16색, 색 번호 0~15 | 2 |
| 2 | 256색, 색 번호 0~255 | 1 |

이 오브젝트에는 Graphics Context 명령 말고도 두 가지 명령을 쓸 수 있다. Change Attribute로 속성을 바꾸면 On Change Attribute(9)가 일어나고, 화면에 보이면 VT가 다시 그린다. Change Background Colour로 배경색을 바꾸면 On Change Background Colour(10)가 일어나고 캔버스가 그 색으로 채워진다.

Graphics Context는 Soft Key Mask와 Key Group, 보조 입력의 Type 1 오브젝트를 뺀 나머지 부모에 놓을 수 있다.

## 여러 작업기의 창을 모은 화면 (B.19, B.20)

버전 4부터 VT는 여러 작업기의 창을 한 화면에 모아 보여 주는 User-Layout 기능을 갖출 수 있다. 화면은 VT의 것이고, 무엇을 어디에 놓을지는 운전자가 정한다. Working Set은 창(Window Mask)과 키 묶음(Key Group)을 풀에 넣어 두기만 하면 참여할 수 있다. 이 기능이 없는 VT는 두 레코드를 읽고 넘어간다([4.7](/study/isobus/appendix-iso-part06)).

![2열 6행 칸에 크기가 다른 Window Mask를 놓은 User-Layout Data Mask와, Key Group 셋을 놓은 User-Layout Soft Key Mask](/images/study-isobus/16-user-layout-grid-light.png)
![2열 6행 칸에 크기가 다른 Window Mask를 놓은 User-Layout Data Mask와, Key Group 셋을 놓은 User-Layout Soft Key Mask](/images/study-isobus/16-user-layout-grid-dark.png)

그림의 왼쪽이 창을 놓는 User-Layout Data Mask다. 크기는 보통의 Data Mask와 같고, 언제나 2열 6행의 칸 12개로 나뉜다. 이 칸 하나를 Window Cell이라고 한다. 칸의 폭은 Data Mask 폭의 절반, 높이는 6분의 1이고 모두 내림한다. 그래서 Get Hardware response로 Data Mask의 크기를 알면 칸의 크기도 알 수 있다. 480 × 480 픽셀이면 칸은 240 × 80 픽셀이다. Data Mask가 항상 정사각형이라서 칸의 가로세로 비도 늘 3 대 1에 가깝다.

그림의 오른쪽은 키 묶음을 놓는 User-Layout Soft Key Mask다. 이쪽의 칸(Key Cell)은 소프트 키 하나의 그림이 들어가는 크기다.

### Window Mask (B.19.1, Type 34)

Window Mask는 Working Set이 이 화면에 내놓는 창 하나다. 창에는 두 부류가 있다. Window Type이 0인 free form은 Working Set이 내용과 모양을 모두 정한다. 1~18인 표준 창은 Working Set이 내용만 넘기고 모양은 VT가 정한다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 34 |
| 4 | Width | - | 1~2칸 |
| 5 | Height | - | 1~6칸 |
| 6 | Window Type | - | 0~18 |
| 7 | Background Colour | 1 | 0~255 |
| 8 | Options | 2 | 0~3, 비트마스크 |
| 9~10 | Name | 3 | 0~65534 |
| 11~12 | Window Title | - | 0~65534, NULL |
| 13~14 | Window Icon | - | 0~65534, NULL |
| 15 | Number of object references | - | 0~2 |
| 16 | Number of objects to follow | - | 0~255 |
| 17 | Number of macros to follow | - | 0~255 |
| 18~ | 참조, 자식, 매크로 참조 | - | 이 순서로 이어짐 |

목록은 셋이다. 참조는 표준 창에 보여 줄 오브젝트로, 하나에 Object ID 2바이트를 쓰며 NULL도 적을 수 있다. 자식은 free form에 담는 오브젝트로, 하나에 Object ID, X, Y를 2바이트씩 모두 6바이트를 쓴다. X와 Y는 창의 왼쪽 위에서 잰 위치이고 범위는 -32768~32767이다. 참조가 r개, 자식이 n개면 자식 목록은 Byte 18+2r, 매크로 참조는 Byte 18+2r+6n에서 시작한다.

Width와 Height는 픽셀이 아니라 칸의 수이고, free form일 때만 쓴다. 표준 창의 크기는 Window Type이 정한다. 표준 창은 모양도 VT가 정하므로, 이때 VT는 Background Colour를 무시해야 한다.

Options는 비트 두 개를 쓴다. Bit 0(Available)은 지금 이 창을 쓸 수 있는지를 나타낸다. 0이면 VT는 운전자가 이 창을 배치하지 못하게 하고, 이미 배치되어 있으면 그 칸을 비워야 한다. Bit 1(Transparent)이 1이면 배경색을 쓰지 않고 창을 투명하게 두어야 한다. Bit 2~7은 예약이다.

Name은 운전자가 창을 고르는 배치 화면에 나올 이름이다. Output String이나, Output String을 가리키는 Object Pointer를 적는다. VT는 배치 화면에 이 이름을 써야 하고 20자 이상 보여 줄 수 있어야 한다. 색과 글꼴은 무시하고 VT의 방식으로 꾸며도 된다.

Window Title과 Window Icon은 창에 보일 제목과 그림이다. 표준 창에는 둘 다 반드시 적어야 한다. free form에서는 Window Title이 NULL이어야 하고, Window Icon은 NULL이어도 된다. 제목에 쓸 수 있는 오브젝트와 꾸미는 규칙은 Name과 같고, 그림에 쓸 수 있는 오브젝트는 라벨의 그림과 같다(B.21). VT는 이 그림을 표준 창에 넣거나, 배치 화면에서 창을 나타내는 데 쓸 수 있다.

Number of object references to follow는 표준 창에 필요한 참조의 수다. Window Type만 보아도 알 수 있는 값이지만, 나중에 정의가 늘어나도 레코드를 읽을 수 있도록 따로 적는다. free form이면 0이어야 한다. 거꾸로 Number of objects to follow는 표준 창에서 0이어야 한다.

free form이 담을 수 있는 자식의 종류는 Data Mask와 같다. 다만 Auxiliary Function Type 2와 Auxiliary Input Type 2는 버전 6부터 담을 수 있다. Working Set은 창과 자식의 크기를 VT의 칸 크기에 맞춰 스스로 늘이거나 줄여야 한다.

창에서 일어나는 이벤트는 다음과 같다. 쓸 수 있는 명령은 표에 나온 Change로 시작하는 네 가지다.

| 이벤트(Event ID) | 일어나는 때 | VT의 동작 |
|---|---|---|
| On Show(3) | 창이 놓인 화면이 나타날 때 | 화면의 배경색으로 채우고 자식을 그림 |
| On Hide(4) | 창이 놓인 화면이 사라질 때 | 정해진 것 없음 |
| On Refresh | 자식이 나타나거나 사라질 때 | 손상된 오브젝트를 다시 그림 |
| On Change Background Colour(10) | Change Background Colour | 새 배경색으로 채우고 자식을 그림 |
| On Change Child Location(14) | Change Child Location | 옛 자리를 지우고 창을 다시 그림 |
| On Change Child Position(26) | Change Child Position | 옛 자리를 지우고 창을 다시 그림 |
| On Change Attribute(9) | Change Attribute | 바꾼 속성에 맞는 위의 동작 |
| On Pointing Event press(27, 버전 5부터) | 운전자가 창을 누를 때 | free form이면 메시지로 알림 |
| On Pointing Event release(28, 버전 5부터) | 운전자가 손을 뗄 때 | free form이면 메시지로 알림 |

자식은 목록에 적힌 순서대로 그린다. 배경색을 바꾸어도 창이 보이지 않거나 투명하면 화면은 달라지지 않는다. 자식을 옮길 때 옛 자리를 지우는 색은 창이 아니라 User-Layout 화면의 배경색이다.

창이 보이는 동안 값을 갱신하는 것은 Working Set의 몫이다. 그래서 창이 나타나거나 사라지면 VT가 [VT On User-Layout Hide/Show](/study/isobus/appendix-iso-part06-messages) 메시지(H.20)로 알려 준다. 창을 누르거나 뗀 것은 Pointing Event 메시지로 알린다. 표의 두 이벤트에는 버전 5부터 매크로를 걸 수 있지만, 메시지는 free form에서도 버전 6부터 나간다([H.6](/study/isobus/appendix-iso-part06-messages)).

### 창의 종류 (B.19.2)

표준 창을 쓰면 VT가 모든 Working Set의 창을 같은 틀로 그리므로, 어느 작업기가 내놓은 창이든 모양이 고르다. 모양을 온전히 스스로 정하고 싶으면 free form을 쓴다. 다만 VT가 모든 종류를 그릴 수 있는 것은 아니다. User-Layout을 갖춘 VT는 free form을 반드시 지원해야 하지만, 표준 창은 종류마다 지원하지 않을 수도 있다. 지원하지 않는 종류의 창은 오류 없이 무시되고, 운전자가 창을 고르는 목록에도 나오지 않는다([4.7.1.2](/study/isobus/appendix-iso-part06)).

#### free form (B.19.2.1)

Window Type 0이다. Working Set이 창 안의 자식을 모두 마련하고 위치까지 정한다. 모양은 온전히 Working Set의 것이라서, VT는 자식의 위치와 크기, 창의 투명 여부를 비롯한 모든 서식을 적힌 그대로 그려야 한다. 다만 창의 안쪽 둘레 1픽셀에는 VT가 테두리를 그릴 수 있으므로, 자식은 그 자리에 닿지 않게 두는 것이 권장된다([4.7.5](/study/isobus/appendix-iso-part06)).

#### 표준 창 (B.19.2.2~B.19.2.19)

표준 창은 보여 줄 내용이 아홉 가지이고, 내용마다 크기가 둘이다. 한 칸짜리(1 × 1)와, 폭 두 칸에 높이 한 칸짜리(2 × 1)다. 내용이 같으면 2 × 1의 번호가 1 × 1보다 9 크다. 참조 목록에는 아래 오브젝트를 적힌 순서대로 적는다.

| Window Type | 창의 내용 | 참조할 오브젝트 |
|---|---|---|
| 1, 10 | 숫자 출력과 단위(Numeric Output Value with Units) | Output Number, Output String |
| 2, 11 | 숫자 출력(Numeric Output Value, no Units) | Output Number |
| 3, 12 | 문자열 출력(String Output Value) | Output String |
| 4, 13 | 숫자 입력과 단위(Numeric Input Value with Units) | Input Number, Output String |
| 5, 14 | 숫자 입력(Numeric Input Value, no Units) | Input Number |
| 6, 15 | 문자열 입력(String Input Value) | Input String |
| 7, 16 | 가로 막대 그래프(Horizontal Linear Bar Graph, no Units) | Output Linear Bar Graph |
| 8, 17 | 버튼 하나(Single Button) | Button |
| 9, 18 | 버튼 둘(Double Button) | Button(왼쪽), Button(오른쪽) |

숫자 창의 둘째 참조인 Output String에는 단위를 적는다. VT는 표의 내용을 모두 보여 주어야 하고, 글자가 들어갈 자리는 적어도 다음 길이만큼 마련해야 한다.

| 창(Window Type) | 제목 | 값 | 단위 |
|---|---:|---:|---:|
| 1 × 1, 단위 있음(1, 4) | 11자 | 5자 | 5자 |
| 1 × 1, 단위 없음(2, 3, 5, 6) | 11자 | 11자 | - |
| 1 × 1, 막대와 버튼(7~9) | 11자 | - | - |
| 2 × 1, 단위 있음(10, 13) | 20자 | 10자 | 9자 |
| 2 × 1, 단위 없음(11, 12, 14, 15) | 20자 | 20자 | - |
| 2 × 1, 막대와 버튼(16~18) | 20자 | - | - |

숫자 값의 길이에는 소수점도 들어간다. 그 밖의 모양과 배치는 VT가 정하며, Working Set은 여기에 손댈 수 없다. VT는 참조한 오브젝트의 색과 글꼴, 정렬을 무시해도 된다. 하지만 숫자의 배율과 소수 자릿수처럼 값 자체를 정하는 속성은 따라야 한다([4.7.15.4](/study/isobus/appendix-iso-part06)).

VT는 제목과 아이콘 가운데 하나만 보여 주어도 되지만, 둘 다 빼면 안 된다. 창이 무엇인지 알려 주는 것이 그 둘뿐이기 때문이다.

크기를 맞추는 일은 나눠 맡는다. Window Icon은 Working Set이 맞춰야 한다. 아이콘의 자리는 칸 높이의 90 %(내림)인 정사각형이라서, 칸 높이가 80픽셀이면 72 × 72 픽셀이다. 이보다 작아도 되지만 크면 VT가 가운데를 남기고 잘라 낸다([4.7.15.3](/study/isobus/appendix-iso-part06)). 나머지 오브젝트는 VT가 필요에 따라 늘이거나 줄여도 된다.

막대 그래프 창(7, 16)에는 가로로 놓인 Output Linear Bar Graph를 넘겨야 한다. 값이 커지는 방향은 어느 쪽이든 되지만 왼쪽에서 오른쪽이 권장된다. VT는 눈금에 값을 적지 않는 것이 좋다. 그래프의 최솟값과 최댓값이 운전자에게 보여 줄 만한 단위로 된 수라고 볼 수 없기 때문이다.

버튼 창(8, 9, 17, 18)에서는 Working Set이 Button과 그 자식의 크기까지 맞춰야 한다. Button의 높이는 넷 다 칸 높이의 57 %이고, 폭만 창마다 다르다. 계산한 값은 내림한다.

| 창(Window Type) | Button의 폭 |
|---|---|
| 1 × 1, 버튼 하나(8) | 칸 폭의 65 % |
| 1 × 1, 버튼 둘(9) | 칸 폭의 30 % |
| 2 × 1, 버튼 하나(17) | 칸 폭의 80 % |
| 2 × 1, 버튼 둘(18) | 칸 폭의 40 % |

Data Mask가 480 × 480 픽셀이면 칸이 240 × 80 픽셀이므로, 버튼이 하나인 1 × 1 창의 Button은 156 × 45 픽셀이 된다. 자식이 잘리지 않도록, VT는 Button의 크기를 그대로 두거나 키우기만 해야 한다. 이렇게 정한 배율은 Data Mask의 배율과 다르므로 Data Mask에 쓰던 Button을 창에 함께 쓸 수 없다. 창에 쓸 Button은 따로 만든다.

### Key Group (B.20, Type 35)

Key Group은 Working Set이 User-Layout Soft Key Mask에 내놓는 키 묶음이다. 키를 하나만 담는 것이 보통이지만, 함께 있어야 쓸모 있는 키라면 한데 묶어 둔다. 묶은 키는 운전자가 배치하면서 떼어 놓을 수 없다. VT는 소프트 키가 여러 쪽으로 나뉘어 있더라도 묶음이 쪽 사이에서 갈라지지 않게 하고, 묶음 전체를 한꺼번에 놓게 해야 한다. 그래서 Key Group 하나가 키 칸을 여러 개 차지하기도 한다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 35 |
| 4 | Options | 1 | 0~3, 비트마스크 |
| 5~6 | Name | 2 | 0~65534 |
| 7~8 | Key Group Icon | - | 0~65534, NULL |
| 9 | Number of objects to follow | - | 1~4 |
| 10 | Number of macros to follow | - | 0~255 |
| 11~ | 자식, 매크로 참조 | - | 이 순서로 이어짐 |

자식은 위치 없이 Object ID 2바이트씩 적는다. 자식이 n개면 매크로 참조는 Byte 11+2n에서 시작한다.

자식으로는 Key와 Object Pointer를 담는다. 여기에 담은 Object Pointer는 Key나 다른 Object Pointer, NULL만 가리켜야 한다. 포인터를 모두 따라가 세었을 때 Key가 4개를 넘으면 안 된다. NULL을 가리키는 Object Pointer는 키 자리 하나를 비워 둔 채 차지한다. 뒤의 키가 앞으로 당겨지지 않고, 운전자는 빈자리 뒤의 키로도 옮겨 갈 수 있다. 버전 5부터는 External Object Pointer도 담을 수 있다(A.1.3).

Options의 Bit 0(Available)은 Window Mask와 같아서, 0이면 VT가 배치를 막고 이미 배치된 키 칸을 비워야 한다. Bit 1(Transparent)은 뜻이 다르다. 1이면 VT가 자식 Key의 배경색을 무시하고 스스로 정해야 한다. 이렇게 투명으로 두는 것이 권장된다. 여러 작업기의 키가 한 줄에 놓여도 배경색이 모두 같아지기 때문이다. VT가 쓰는 배경색은 Get Window Mask Data로 물어볼 수 있다([D.12](/study/isobus/appendix-iso-part06-commands)). Bit 2~7은 예약이다.

Name은 배치 화면에 나올 이름이고, 규칙은 Window Mask의 Name과 같다. Key Group Icon은 배치 화면에서 이 묶음을 나타낼 그림이다. 없어도 되는 속성이라서 NULL로 두면 VT가 자기 방식으로 나타낸다. 쓸 수 있는 오브젝트는 라벨의 그림과 같다(B.21). 이 그림에는 투명한 배경을 쓰지 않는 것이 좋다. 배치 화면의 배경색이 무엇인지 설계할 때는 알 수 없기 때문이다.

쓸 수 있는 명령은 Change Attribute 하나이며, 이때 On Change Attribute(9)가 일어나고 VT가 속성을 고친다. 창과 마찬가지로, 키 묶음이 화면에 나타나거나 사라질 때도 VT가 메시지로 알려 준다(H.20).

## Object Label Reference List (B.21, Type 40)

VT에는 스스로 띄우는 화면과 창이 있다. 입력 칸을 고칠 때 뜨는 편집 창이나 경보가 그렇다. 여기서 VT가 "지금 무엇을 고치는 중인지" 알려 주려면 오브젝트에 이름표가 붙어 있어야 한다. 이 오브젝트가 그 이름표, 곧 라벨의 목록이며 버전 4부터 쓸 수 있다. 라벨은 글자로도 그림으로도 붙일 수 있고, 둘을 함께 붙여도 된다. 풀에 이 오브젝트가 둘 이상 있으면 안 된다.

새로 만드는 Working Set이라면 적어도 두 곳에 라벨을 붙이는 것이 권장된다.

- Working Set 오브젝트: 글자로 된 이름을 붙인다. VT가 경보 같은 화면에서 어느 작업기의 일인지 밝히는 데 쓴다. 파종기라면 "Planter"다.
- 모든 입력 오브젝트: 편집 창이 뜨면서 입력 칸을 가려도, 라벨이 있으면 운전자가 무엇을 고치는 중인지 안다. 그래서 VT도 편집 창에 라벨을 보여 주는 것이 권장된다. "Section 1 Width (meters)"가 그런 라벨이다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 40 |
| 4~5 | Number of Labelled objects | [1] | 0~65535 |
| 6~7 | Object ID(붙일 대상) | - | 0~65534 |
| 8~9 | String Variable reference | - | 0~65534, NULL |
| 10 | Font type | - | 0~255 |
| 11~12 | Object Label graphic representation | - | 0~65534, NULL |

Byte 6~12의 7바이트가 라벨 하나이고, Number of Labelled objects에 적은 수만큼 되풀이된다.

String Variable reference는 라벨 글자를 담은 String Variable이다. 32자를 넘는 글자는 VT가 32자에서 잘라도 된다. Font type은 그 글자의 문자 집합 번호이며(B.14.2), 글자가 없거나 WideString이면 무시한다.

Object Label graphic representation은 라벨로 쓸 그림이다. 소프트 키 하나의 그림 영역(Soft Key designator)에 들어가는 크기여야 하고, VT는 그릴 때 이 크기로 잘라야 한다. 그림에 쓸 수 있는 오브젝트는 다음과 같다.

- Container, Graphics Context, Picture Graphic, Object Pointer
- Output String, Output Number, Output List
- Output Line, Output Rectangle, Output Ellipse, Output Polygon
- Output Meter, Output Linear Bar Graph, Output Arched Bar Graph
- Scaled Graphic(버전 6부터)

라벨을 붙일 대상은 화면에 보이는 오브젝트가 아니어도 된다. 다만 변수나 속성 오브젝트, Object Pointer, Macro처럼 화면에 직접 보이지 않는 것에는 버전 5부터 붙일 수 있다.

한 오브젝트에 라벨은 하나만 붙인다. 같은 대상이 목록에 두 번 나오면 VT는 풀 전체를 거부해야 한다. 라벨의 그림으로 쓴 오브젝트에 또 라벨이 붙어 있어도 그 라벨은 보여 주지 않아야 한다. 라벨을 보이지 않게 하려면 글자와 그림을 모두 NULL로 둔다. VT는 이런 라벨을 표시하지 않도록 만드는 것이 좋다.

실행 중에는 Change Object Label로 라벨을 바꾼다. 이 명령은 목록에 이미 있는 대상의 라벨만 바꿀 수 있으므로([F.51](/study/isobus/appendix-iso-part06-commands)), 나중에 라벨을 붙일 오브젝트도 처음부터 NULL 라벨로 넣어 둔다. 이미 화면에 보이는 라벨은 곧바로 바뀌지 않을 수 있다. 그래도 편집 창을 닫았다가 다시 열 때처럼, 라벨이 다음에 나타날 때는 새 내용이 보이는 것이 좋다. 이벤트와 매크로 목록은 없다.

## 다른 Working Set의 오브젝트 빌려 쓰기 (B.22~B.24)

버전 5부터 Working Set은 다른 Working Set의 오브젝트를 가져와 자기 화면에 보여 줄 수 있다. 여러 장치의 동작을 한 화면에서 다루는 Sequence Control이 그런 화면을 쓴다([53장](/study/isobus/53-sequence-control-basics)). 이때 남의 풀을 마음대로 들여다보지 못하도록, 빌려주는 쪽과 빌려 쓰는 쪽이 모두 상대를 적어 두어야 한다. 그 일은 오브젝트 셋이 나눠 맡는다.

- External Object Definition(B.22): 오브젝트를 빌려주는 쪽의 풀에 둔다. 누구에게 어떤 오브젝트를 공개하는지 적는다.
- External Reference NAME(B.23): 빌려 쓰는 쪽의 풀에 둔다. 어느 Working Set의 오브젝트를 쓸지 적는다.
- External Object Pointer(B.24): 빌려 쓰는 쪽이 화면에 놓는다. 상대의 어느 오브젝트를 보여 줄지 가리킨다.

VT는 남의 오브젝트를 보여 주기 전에 셋이 서로 맞는지 확인해야 한다. 참조는 다음이 모두 맞을 때만 유효하다([4.6.11.6](/study/isobus/appendix-iso-part06)).

- External Object Pointer가 가리키는 External Reference NAME이 켜져 있다(Enabled 비트가 1).
- 거기에 적힌 상대의 오브젝트 풀이 VT에 올라와 있다.
- 상대의 풀에, 빌려 쓰는 쪽의 NAME을 적은 External Object Definition이 켜진 채로 있다. 여럿이면 하나만 맞아도 된다.
- 그 External Object Definition의 목록에 보여 줄 오브젝트가 들어 있다.

소프트웨어를 갱신하면 오브젝트의 번호가 달라질 수 있다. 그래서 두 Working Set은 어느 한쪽이라도 다시 켜질 때마다 공개할 오브젝트의 번호를 새로 주고받고, 그런 다음에 참조를 켜야 한다.

저장해 둔 풀에 남은 예전 설정도 맞는다는 보장이 없으므로, VT는 비휘발성 메모리에서 풀을 불러올 때 세 오브젝트를 모두 처음 상태로 되돌려야 한다. External Object Definition과 External Reference NAME은 끄고, External Object Pointer는 NULL을 가리키게 하는 것이다. 풀을 버스로 올릴 때는 VT가 이렇게 해 주지 않는다. 아직 번호를 주고받지 못했다면 Working Set이 스스로 처음 상태로 만들어 올려야 한다.

### External Object Definition (B.22, Type 41)

공개할 오브젝트의 목록이다. 하나에 상대를 하나만 적을 수 있으므로, 여러 Working Set에 공개하려면 상대마다 하나씩 둔다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 41 |
| 4 | Options | 1 | 0, 1 |
| 5~8 | NAME 0 | 2 | NAME의 Byte 1~4 |
| 9~12 | NAME 1 | 3 | NAME의 Byte 5~8 |
| 13 | Number of objects to follow | - | 0~255 |
| 14~ | Object ID 목록 | - | 하나에 2바이트 |

NAME 0과 NAME 1에는 공개할 상대, 곧 상대 Working Set을 대표하는 Working Set Master의 NAME 8바이트를 절반씩 나눠 적는다. NAME은 장치마다 다른 64비트 이름이다([12장](/study/isobus/12-j1939-address-name)).

Options는 Bit 0(Enabled)만 쓴다. 1이면 NAME에 적은 상대가 목록의 오브젝트를 참조할 수 있고, 0이면 VT는 이 오브젝트를 무시해야 한다. NAME을 고칠 때는 먼저 이 비트를 꺼 두는 것이 권장된다.

목록에는 공개할 오브젝트의 Object ID를 적으며, NULL은 빈자리다. 항목은 Change List Item으로 하나씩 바꾼다. Change Attribute로 Options나 NAME을 바꾸면 On Change Attribute(9)가 일어나고, VT는 이 Working Set의 오브젝트를 빌려 쓰면서 화면에 보이는 External Object Pointer를 모두 다시 판단한다. 매크로 목록은 없다.

### External Reference NAME (B.23, Type 42)

빌려 쓰는 쪽이 상대를 적어 두는 오브젝트다. 레코드는 External Object Definition의 앞부분 12바이트와 같고, 목록이 없다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 42 |
| 4 | Options | 1 | 0, 1 |
| 5~8 | NAME 0 | 2 | NAME의 Byte 1~4 |
| 9~12 | NAME 1 | 3 | NAME의 Byte 5~8 |

NAME에는 오브젝트를 빌려주는 Working Set의 Master를 적는다. Options의 Bit 0(Enabled)이 1이면 External Object Pointer가 이 상대의 오브젝트를 참조할 수 있고, 0이면 이 오브젝트를 가리키는 External Object Pointer를 모두 무효로 보아야 한다. NAME을 고치기 전에 이 비트를 꺼 두는 것은 여기서도 권장된다.

쓸 수 있는 명령은 Change Attribute 하나다. 이때 On Change Attribute(9)가 일어나고, VT는 이 오브젝트를 가리키면서 화면에 보이는 External Object Pointer를 모두 다시 판단한다. 매크로 목록은 없다.

### External Object Pointer (B.24, Type 43)

다른 Working Set의 오브젝트를 자기 화면에 보여 주는 포인터다. Object Pointer(B.15)처럼 가리키는 대상을 바꾸면 같은 자리에 다른 오브젝트가 나타난다. 다만 대상이 남의 풀에 있어서, 참조할 수 없을 때 대신 보여 줄 자기 오브젝트도 함께 적어 둔다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 43 |
| 4~5 | Default Object ID | 1 | 0~65534, NULL |
| 6~7 | External Reference NAME ID | 2 | 0~65534, NULL |
| 8~9 | External Object ID | 3 | 0~65534, NULL |

External Reference NAME ID에는 상대를 적어 둔 External Reference NAME의 Object ID를, External Object ID에는 상대의 풀에 있는 오브젝트의 Object ID를 적는다.

Default Object ID에는 자기 풀에 있는 오브젝트를 적고, 대신 보여 줄 것이 없으면 NULL로 둔다. VT는 참조가 유효하지 않으면 이 오브젝트를 대신 그린다. External Object ID가 NULL이거나, 가리킨 것이 Object Pointer인데 그 포인터가 NULL일 때도 마찬가지다. 가리킨 오브젝트가 포함 관계(A.1.3)로 보아 그 자리에 올 수 없을 때도 이 오브젝트가 나온다.

이 포인터는 Data Mask, Alarm Mask, Container, Window Mask, Soft Key Mask, Key, Button, Key Group, Input List, Output List에 놓을 수 있다.

대상을 바꾸는 명령은 둘이다. Change Numeric Value는 External Reference NAME ID와 External Object ID를 한 번에 바꾸고([F.22](/study/isobus/appendix-iso-part06-commands)), Change Attribute는 세 속성을 하나씩 바꾼다. Change Attribute로 바꾸면 On Change Attribute(9)가 일어나고, VT는 참조가 유효한지 다시 판단해 필요하면 다시 그린다. 매크로 목록은 없다.

#### 빌려 온 오브젝트의 주인

다른 화면에 나타나더라도 오브젝트의 주인은 여전히 그것을 빌려준 Working Set이다. 그래서 다음 규칙이 적용된다.

이벤트와 매크로는 주인의 풀을 기준으로 실행해야 한다. 운전자가 빌려 온 Button을 눌러 On Key Press에 걸린 매크로가 실행되면, 그 때문에 나가는 메시지는 주인에게 간다. 매크로가 다른 이벤트를 또 일으켜도 마찬가지다.

오브젝트를 바꿀 수 있는 것도 주인뿐이다. 빌려 쓰는 쪽은 그 오브젝트에 직접 명령을 보내거나, 그것을 겨냥한 매크로를 만들면 안 된다. 주인이 명령으로 오브젝트를 바꾸면, VT는 빌려 쓰는 쪽의 화면에 나와 있는 것도 새로 그려야 한다. 이때 색을 비롯해 그리는 데 쓰는 속성은 모두 주인의 풀에서 가져온다. 주인이 Colour Map이나 Colour Palette를 쓰고 있으면 그 색으로 나타난다는 뜻이다.

운전자가 그 오브젝트로 옮겨 가거나 값을 넣어서 생기는 메시지도 모두 주인에게 보내야 한다. 메시지에 부모 오브젝트(Parent ID)나 부모 마스크(Parent Mask)를 적는 칸이 있으면, VT는 주인의 풀에 있는 External Object Definition의 Object ID를 넣는다. 주인은 이것을 보고, 자기가 활성 Working Set이 아닌데도 다른 화면에서 일어난 일이 온 것임을 알 수 있다. 같은 상대에게 배정한 External Object Definition이 여럿이고 모두 그 오브젝트를 담고 있으면, 어느 것을 적을지는 VT가 정한다.

## Animation (B.25, Type 44)

그림 여러 장을 차례로 넘겨 움직이는 것처럼 보이게 하는 오브젝트로, 버전 5부터 있다. 자식을 목록으로 담아 두고 그 가운데 Value가 가리키는 하나만 그리는데, VT가 일정한 간격마다 Value를 하나씩 올려 그림을 넘긴다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 44 |
| 4~5 | Width | 1 | 0~65535 픽셀 |
| 6~7 | Height | 2 | 0~65535 픽셀 |
| 8~9 | Refresh Interval | 3 | 0~65535 ms |
| 10 | Value | 4 | 0~254, 255 |
| 11 | Enabled | 5 | 0, 1 |
| 12 | First Child Index | 6 | 0~254 |
| 13 | Last Child Index | 7 | 0~254 |
| 14 | Default Child Index | 8 | 0~254 |
| 15 | Options | 9 | 0~7, 비트마스크 |
| 16 | Number of objects to follow | - | 0~255 |
| 17 | Number of macros to follow | - | 0~255 |
| 18~ | 자식, 매크로 참조 | - | 이 순서로 이어짐 |

자식 하나는 Object ID, X, Y를 2바이트씩 모두 6바이트로 적는다. X와 Y는 Animation의 왼쪽 위에서 잰 위치이고 범위는 -32768~32767이다. 자식이 n개면 매크로 참조는 Byte 18+6n에서 시작한다. Width와 Height로 정한 영역을 벗어난 그림은 잘린다.

Value와 세 Index는 목록의 몇 번째 자식인지를 0부터 센 번호다. Value 255는 고른 것이 없다는 뜻이다.

자식으로는 Container와 출력 오브젝트, Graphics Context, Picture Graphic, Object Pointer를 담을 수 있고 버전 6부터는 Scaled Graphic도 된다. 입력 오브젝트나 Button, 다른 Animation은 담지 못한다. Animation 자신은 Data Mask, Alarm Mask, Container, Window Mask, Key, Button, Output List에 놓을 수 있다.

### 그림을 넘기는 규칙

그림이 넘어가려면 세 가지가 맞아야 한다. Enabled가 1이고, Refresh Interval이 0이 아니며, 활성 마스크에서 이 오브젝트가 보여야 한다. 그동안 VT는 Refresh Interval이 지날 때마다 Value를 올려야 한다. 보이지 않는 동안에는 타이머도 멈추므로 Value가 그대로 남는다. 같은 Animation이 화면 여러 곳에 놓여 있으면 모두 같은 그림을 보여 주어야 하고, 몇 곳에 보이든 넘어가는 속도는 같아야 한다.

Refresh Interval은 바라는 간격일 뿐이라서 VT가 제한하거나 바꿔도 된다. VT의 성능을 미리 알 수 없으므로 그림은 작게, 간격은 200 ms 이상으로 두는 것이 권장된다. 0을 적으면 타이머가 멈추지만, 그렇다고 Enabled를 0으로 둔 것과 같아지지는 않는다.

실제로 넘기는 것은 First Child Index부터 Last Child Index까지다. 목록에는 이 범위보다 많은 자식을 넣어 두어도 된다. 그러면 두 값만 바꾸어, 목록을 다시 올리지 않고 다른 애니메이션으로 갈아탈 수 있다. VT는 Value를 올리기 전에 이 범위 안에 있는지 확인해야 한다. First Child Index보다 작으면 First Child Index로 맞춘 다음 하나 올리므로, 이때 첫 그림은 보이지 않는다. Last Child Index보다 크면 Last Child Index로 맞춘 다음 아래의 재생 방식을 따른다.

Working Set이 실행 중에 Value를 바꾸면 VT는 그 자식을 그리고 간격을 처음부터 다시 잰다.

### Options: 재생 방식과 멈췄을 때의 모습

Options의 Bit 0(Animation Sequence)은 끝까지 넘긴 뒤 어떻게 할지 정한다.

0이면 한 번만 넘기는 Single Shot이다. First Child Index에서 시작해 Last Child Index에 닿으면 멈추고, Enabled가 1인 동안 마지막 그림을 계속 보여 준다. 다시 보려면 Value를 바꾸거나 Enabled를 껐다가 켠다. 껐다가 켜면 Value가 First Child Index로 돌아간다. 풀에 처음부터 Enabled 1로 적혀 있으면, 처음 화면에 나올 때 Value가 가리키는 그림부터 시작한다.

1이면 되풀이하는 Loop다. Last Child Index의 그림을 보여 준 다음 Value를 First Child Index로 되돌려 다시 넘기며, Enabled를 끌 때까지 계속한다.

Bit 1~2(Disabled Behaviour)는 Enabled가 0일 때 무엇을 보여 줄지 정한다.

| 값 | 방식 | 보이는 그림 | Value |
|---:|---|---|---|
| 0 | Pause | 지금 Value의 자식 | 그대로 |
| 1 | Reset to First | 첫 자식 | 첫 자식으로 되돌림 |
| 2 | Default Object | Default Child Index의 자식 | 그대로 |
| 3 | Blank | 없음 | 그대로 |

여기서 첫 자식은 First Child Index가 가리키는 자식이다. Pause는 멈춘 자리에서 이어 갈 수 있어서, 끄고 켜는 사이에 건너뛰는 그림이 없다. Bit 3~7은 예약이다.

### 아무것도 그리지 않는 경우

다음 가운데 하나라도 해당하면 VT는 아무것도 보여 주지 않아야 한다. 앞의 셋은 Output List(B.9.4)와 같은 규칙이다.

- Value가 255이거나, 목록에 없는 번호다.
- 고른 자리가 NULL이거나, NULL을 가리키는 Object Pointer다.
- 고른 자리가 숨겨진 Container다.
- Enabled가 1인데 Index의 관계가 어긋나 있다. First Child Index는 Last Child Index보다 크면 안 되고, Last Child Index와 Default Child Index는 목록의 항목 수보다 작아야 한다.

### 이벤트와 명령

Animation이 받는 명령과 그때 일어나는 이벤트는 다음과 같다.

| 이벤트(Event ID) | 일으키는 명령 | VT의 동작 |
|---|---|---|
| On Enable(5) | Enable/Disable Object | Enabled를 1로 바꾸고 넘기기 시작 |
| On Disable(6) | Enable/Disable Object | Enabled를 0으로 바꾸고 멈춤 |
| On Change Value(16) | Change Numeric Value | 보이면 새 그림으로 다시 그림 |
| On Change Attribute(9) | Change Attribute | 바뀐 속성에 맞춰 다시 그림 |
| On Change Size(15) | Change Size | 지금 그림을 지우고 다시 그림 |
| On Refresh | 없음 | 다시 그림 |

목록의 항목은 Change List Item으로 하나씩 바꾸며, 이 명령에 딸린 이벤트는 정해져 있지 않다.

## Colour Palette (B.26, Type 45)

Colour Map(B.17)은 번호를 다른 번호로 바꿀 뿐이라서 표준 팔레트에 없는 색은 낼 수 없다. 버전 6에서 더해진 Colour Palette는 번호마다 실제 색을 새로 정한다. 투명도까지 정할 수 있어 아래가 비치는 색도 만들 수 있다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 45 |
| 4 | Options | 1 | 0(예약) |
| 5~6 | Number of ARGB values to follow | - | 0~256 |
| 7~ | ARGB 목록 | - | 하나에 4바이트 |

색 하나는 ARGB, 곧 투명도(Alpha)와 빨강, 초록, 파랑을 1바이트씩 묶은 32비트 값이다. 낮은 자리 바이트부터 적으므로 레코드에는 B, G, R, A의 순서로 놓인다. A는 0이면 완전히 투명하고 255면 완전히 불투명하다. 예를 들어 절반쯤 비치는 초록(A `80`, R `00`, G `99`, B `00`)은 `00 99 00 80`으로 적는다.

목록은 색 번호 0부터 차례로 적고, 색 번호 k는 Byte 7+4k에서 시작한다. 앞쪽 몇 개만 적어도 되며, 적지 않은 번호는 표준 팔레트의 색을 그대로 쓴다. 가운데 번호 하나만 바꾸고 싶어도 0번부터 그 번호까지는 모두 적어야 한다.

풀에는 Colour Palette를 하나도 넣지 않거나 여러 개 넣을 수 있다. 풀을 올린 뒤에는 Working Set Special Controls(B.29)가 가리키는 것을 쓰고, 실행 중에는 Select Colour Map or Palette 명령으로 바꾼다. 고른 팔레트는 그 Working Set의 풀에 든 모든 오브젝트에 적용된다. Colour Map과 함께 쓸 수도 있다. 이때 VT는 Colour Map으로 번호를 먼저 바꾸고, 바뀐 번호의 색을 팔레트에서 찾는다([4.8](/study/isobus/appendix-iso-part06)).

풀을 갱신하면서 쓰고 있던 Colour Palette를 새것으로 바꾸면, VT는 팔레트를 표준 팔레트로 되돌린 다음 새 오브젝트의 색을 적용한다. 그래서 새 목록이 짧아도 옛 색이 섞여 남지 않는다.

투명한 색은 아래에 무엇이 깔릴지 아는 곳에만 쓰는 것이 좋다. Data Mask의 배경색이 투명하면 그 아래에 무슨 색이 있는지 설계하는 사람은 알 수 없다. External Object Pointer로 다른 Working Set의 화면에 나올 수 있는 Button도 마찬가지다. 비치는 색을 섞는 계산은 [4.6.13](/study/isobus/appendix-iso-part06)에 있다.

Change Attribute를 쓸 수 있지만 바꿀 수 있는 속성은 예약된 Options뿐이다. 색을 바꾸려면 다른 Colour Palette를 고르거나 레코드를 다시 올린다. 이벤트와 매크로 목록은 없다.

## Graphic Data (B.27, Type 46)

버전 6부터는 그림 파일을 통째로 풀에 넣을 수 있다. 그 파일의 바이트를 그대로 담는 오브젝트가 Graphic Data다. 스스로 화면에 나타나지는 않고, 다음 절의 Scaled Graphic이 가리켜 보여 준다. Picture Graphic은 픽셀마다 색 번호를 적지만, 여기 담는 그림은 실제 색까지 파일 안에 들어 있다. 그래서 Colour Map이나 Colour Palette를 바꾸어도 이 그림의 색은 달라지지 않는다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 46 |
| 4 | Format | [1] | 0(PNG) |
| 5~8 | Number of bytes in raw data | - | 0~4294967295 |
| 9~ | raw data | - | 그림 파일의 바이트 |

형식은 PNG 하나뿐이고, 픽셀마다 32비트를 쓰는 RGBA까지만 쓸 수 있다. 이 오브젝트에 쓸 수 있는 명령은 없다. 그림을 바꾸려면 레코드를 다시 올린다.

## Scaled Graphic (B.28, Type 48)

Picture Graphic은 폭만 정할 수 있고 높이는 비율대로 따라간다(B.12). 버전 6에서 더해진 Scaled Graphic은 다른 오브젝트의 그림을 가져와 원하는 크기로 맞춰 보여 준다. 폭과 높이, 맞추는 방법, 영역 안에서 놓이는 자리까지 정할 수 있다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 48 |
| 4~5 | Width | 1 | 0~65535 픽셀 |
| 6~7 | Height | 2 | 0~65535 픽셀 |
| 8 | ScaleType | 3 | 0~127, 비트마스크 |
| 9 | Options | 4 | 0, 1 |
| 10~11 | Value | 5 | 0~65534, NULL |
| 12 | Number of macros to follow | - | 0~255 |
| 13~ | 매크로 참조 | - | 하나에 2바이트 |

Value에는 보여 줄 그림을 적는다. Graphic Data나 Picture Graphic, 또는 그 둘을 가리키는 Object Pointer를 쓸 수 있다. 이 Object Pointer는 두 그림 오브젝트나 다른 Object Pointer, NULL만 가리켜야 한다. 그림을 보여 주지 않으려면 Value를 NULL로 둔다. Picture Graphic을 가리킬 때는 그 오브젝트에 적힌 목표 폭(Width)을 무시하고, 원본 크기에서 바로 여기에 적은 크기로 맞춘다.

ScaleType은 세 가지를 한 바이트에 담는다. Bit 0~2는 크기를 맞추는 방법이다.

| Bit 0~2 | 맞추는 방법 |
|---:|---|
| 0 | 원본 크기 그대로 |
| 1 | Width에 맞추고 비율 유지 |
| 2 | Height에 맞추고 비율 유지 |
| 3 | Width와 Height에 모두 맞춤(일그러질 수 있음) |
| 4 | 비율을 유지하며 영역에 들어가는 가장 큰 크기 |
| 5~7 | 예약 |

나머지 비트는 Width와 Height로 정한 영역 안에서 그림이 놓일 자리다. Bit 3~4는 가로 자리로 0이 왼쪽, 1이 가운데, 2가 오른쪽이다. Bit 5~6은 세로 자리로 0이 위, 1이 가운데, 2가 아래다. 두 칸 모두 3은 예약이고, Bit 7도 예약이다. 예를 들어 비율을 지키며 가장 크게 키워 한가운데 놓으려면 4 + 8 + 32 = 44, 곧 `0x2C`를 적는다.

Options는 Bit 0만 쓴다. 1이면 그림이 깜빡이며, 깜빡이는 모양과 빠르기는 VT가 정한다. Bit 1~7은 예약이다.

보여 줄 그림은 Change Numeric Value로 바꾸고, Change Attribute로는 속성을 하나씩 바꾼다.

| 이벤트(Event ID) | 일으키는 명령 | VT의 동작 |
|---|---|---|
| On Change Attribute(9) | Change Attribute | 다시 그리고 부모 마스크를 새로 그림 |
| On Change Value(16) | Change Numeric Value | 보이면 새 그림으로 다시 그림 |
| On Refresh | 없음 | 다시 그림 |

Scaled Graphic은 Graphics Context를 놓을 수 있는 부모라면 어디에나 놓을 수 있다(B.18).

## Working Set Special Controls (B.29, Type 47)

화면을 처음 그리기 전에 VT가 알아야 할 설정을 모아 둔 오브젝트로, 역시 버전 6에서 더해졌다. 처음 쓸 Colour Map과 Colour Palette를 정하고, Working Set이 지원하는 언어를 나라까지 짝지어 알린다. 풀에는 하나만 넣을 수 있고, 넣지 않아도 된다.

| 바이트 | 속성 | AID | 값 |
|---|---|---:|---|
| 1~2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 47 |
| 4~5 | Number of Bytes to follow | [1] | 5~65535 |
| 6~7 | Object ID of Colour Map object | [2] | 0~65534, NULL |
| 8~9 | Object ID of Colour Palette object | [3] | 0~65534, NULL |
| 10 | Number of languages pairs to follow | - | 0~255 |
| 11~12 | Language Code | - | 두 글자 |
| 13~14 | Country Code | - | 두 글자 |

Number of Bytes to follow는 Byte 6부터 레코드 끝까지의 바이트 수다. 언어 쌍이 없으면 5이고, 한 쌍마다 4씩 늘어난다. 이 칸을 둔 까닭은 나중에 속성이 더해질 수 있기 때문이다. 길이가 적혀 있으면 모르는 속성이 뒤에 붙어 있어도 건너뛰고 다음 오브젝트를 찾을 수 있다. 거꾸로 길이가 짧아 뒤쪽 속성(AID 2 이상)이 빠져 있거나 이 오브젝트가 아예 없으면, VT는 그 값이 NULL인 것으로 보아야 한다.

Byte 6~9에는 처음부터 쓸 Colour Map과 Colour Palette를 적으며, NULL이 아니면 VT가 풀을 처음 그리기 전에 적용한다. Colour Map 자리가 NULL이면 Colour Map을 쓰지 않고, Colour Palette 자리가 NULL이면 표준 팔레트를 쓴다. 실행 중에 Select Colour Map or Palette 명령으로 색을 바꾸면 이 두 속성도 그에 맞게 바뀌어야 하며, VT는 화면 전체나 일부를 다시 그려야 할 수 있다.

Byte 11부터는 언어와 나라의 쌍이 4바이트씩 되풀이된다. 언어는 ISO 639-1, 나라는 ISO 3166-1의 두 글자 코드이고, 나라를 정할 필요가 없으면 공백 두 개(`20 20`)를 적는다. 대한민국의 한국어라면 "ko"와 "KR", 곧 `6B 6F 4B 52`다. 코드 표준이 나중에 바뀔 수 있으므로, VT는 a~z와 A~Z로 만든 두 글자라면 무엇이든 받아들여야 한다. 쌍이 하나라도 있으면 Working Set 오브젝트(B.1)에 적은 언어 목록은 무시한다.

이 오브젝트에는 값을 바꾸는 명령이 허용되어 있지 않다. 이벤트는 On Refresh 하나이며, VT는 색이 바뀌어 영향을 받은 오브젝트를 다시 그린다. 매크로 목록은 없다.

## 표준 안에서 엇갈리는 곳

같은 내용을 두 곳에서 다르게 적었거나 빈틈을 남긴 자리가 있다. VT와 작업기를 만든 사람이 서로 다르게 읽을 수 있으므로, 어느 쪽으로 읽어도 문제가 없게 만드는 편이 안전하다.

### 2 × 1 버튼 창에서 Button의 폭 (B.19.2.18, B.19.2.19와 4.7.5)

표준은 Button의 폭을 칸 폭의 80 %나 40 %로 정하고, 칸의 폭은 Data Mask 폭의 절반이라고 정했다. 글대로라면 두 칸짜리 창에서도 버튼은 한 칸의 80 %다. 그런데 함께 실린 예시 배치에서는 버튼이 두 칸을 합친 창 전체 폭의 80 % 남짓을 차지한다. 버튼이 둘인 창도 하나하나가 전체 폭의 40 % 남짓이다.

VT는 Button을 키울 수는 있어도 줄일 수는 없다. 그러니 Working Set이 글대로 한 칸을 기준으로 만들면, VT가 어느 쪽으로 읽었든 버튼이 창을 넘치지 않는다(추론).

### VT가 Window Icon의 크기를 바꿔도 되는가 (B.19.2와 4.7.6)

표준 창의 정의는 VT가 크기를 바꿔도 되는 것에서 Window Icon을 뺐다. 4.7.6에는 필요하면 VT가 Window Icon과 Button의 크기를 더 바꿀 수 있다고 되어 있다. Working Set은 아이콘을 정해진 크기로 맞추되, 조금 다른 크기로 나와도 알아볼 수 있게 그리는 편이 안전하다(추론).

### Working Set Special Controls와 Change Attribute (B.29)

이 오브젝트에 Change Attribute 명령이 오면 속성을 갱신해야 한다는 설명이 있다. 그런데 허용 명령에는 Get Attribute Value만 있고, AID도 모두 읽기 전용이다. 실행 중에 색을 바꿀 때는 두 곳이 어긋나지 않는 Select Colour Map or Palette를 쓴다.

### 배경색을 바꾸면 캔버스가 지워지는가 (B.18과 F.56)

Graphics Context의 Background Colour를 실행 중에 바꾸면 캔버스가 그 색으로 채워진다. Graphics Context 명령의 Set Background Colour도 같은 속성을 고치는데, 그 설명에는 채운다는 말이 없다. 표준의 그리기 예에서도 이 세부 명령을 쓴 다음 Erase Rectangle로 따로 지운다. 지우고 싶으면 Erase Rectangle을 쓰고, 남겨야 할 그림이 있으면 어느 방법으로든 배경색을 바꾸지 않는 편이 안전하다(추론).

### Key Group에 담을 수 있는 것 (B.20과 A.1.3)

Key Group의 정의는 Key와 Object Pointer만 담는다고 적었고, A.1.3의 포함 관계는 버전 5부터 External Object Pointer도 담을 수 있다고 적었다. 이 페이지는 포함 관계를 따랐다. 짝이 되는 Soft Key Mask(B.5)의 정의에는 External Object Pointer가 들어 있다.

### Animation이 바뀌었을 때의 동작 (B.25)

On Change Attribute의 동작은 Change Background Colour 명령의 동작을 보라고 되어 있다. 하지만 Animation에는 배경색이 없고, 그 명령도 허용되지 않는다. 이 페이지는 다른 오브젝트처럼 다시 그리는 것으로 적었다.

목록에 적는 Object ID의 범위도 엇갈린다. 레코드에는 0~65534로 적혀 있지만, 빈자리인 NULL을 골랐을 때의 동작이 따로 있고 Change List Item으로 NULL을 넣을 수도 있다. VT는 레코드의 목록에서도 NULL을 받아들이는 편이 안전하다(추론).

### 그 밖의 작은 차이

- B.14.1은 속성 오브젝트를 네 가지로, 4.6.11.2는 Extended Input Attributes까지 다섯 가지로 센다.
- Data Mask에 쓰던 Button을 창에 함께 쓰는 것을 1 × 1 창에서는 할 수 없다고, 2 × 1 창에서는 하기 어려울 것이라고 적었다.
- External Object Pointer에는 Change Numeric Value가 허용되지만 그때의 이벤트가 적혀 있지 않다.
- Graphic Data에는 허용 명령이 하나도 없다고 하면서, Type과 Format에는 Get Attribute Value로 읽는다는 뜻의 AID가 붙어 있다.
- Scaled Graphic의 매크로 참조에서 Event ID는 Byte 13, Macro ID는 Byte 15부터라고 적었다. 참조 하나가 2바이트이므로 Macro ID는 Byte 14다.
