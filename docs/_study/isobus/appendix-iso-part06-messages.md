---
title: "표준 정리: Part 6 상태, 활성화, 보조 입력, 문자 집합"
description: "VT와 작업기가 서로 살아 있음을 알리는 상태 메시지, 운전자의 조작을 알리는 활성화 메시지, 보조 입력의 오브젝트와 할당 절차, 문자 집합을 ISO 11783-6 부속서 G~K의 순서로 정리한다."
date: 2026-12-21
tags: [ISOBUS, ISO11783, 표준정리]
prev: /study/isobus/appendix-iso-part06-commands
next: /study/isobus/appendix-iso-part07
---

# ISO 11783-6 상태, 활성화, 보조 입력, 문자 집합

::: info 이 문서에 대해
ISO 11783-6:2018(4판)을 학습 목적으로 다시 정리한 비공식 요약이다. 규범으로 판단해야 할 때는 표준 문서를 확인한다.
:::

VT(Virtual Terminal)는 여러 작업기가 함께 쓰는 운전석의 화면이다. 작업기는 화면을 이루는 오브젝트들을 한 묶음으로 만들어 VT에 올려 두는데, 이 묶음을 오브젝트 풀이라고 한다. 이 페이지는 풀을 올린 뒤에 VT와 작업기가 계속 주고받는 것을 다룬다.

내용은 크게 네 덩어리다. 상태 메시지(부속서 G)는 서로가 살아 있음을 알리고, 활성화 메시지(부속서 H)는 운전자가 무엇을 눌렀고 어떤 값을 넣었는지 알린다. 보조 입력(부속서 J)은 조이스틱처럼 화면 밖에 있는 조작구를 작업기의 기능에 잇는 방법이다. 문자 집합(부속서 K)은 문자열의 바이트를 어떤 글자로 그릴지 정한다. 사이에 있는 부속서 I는 VT가 함께 쓰는 다른 파트의 메시지를 짧게 적은 것이다.

값을 찾아보는 자료라서 표준의 절 순서를 그대로 따르고, 제목의 괄호 안에 절 번호를 적었다. 번호에 링크가 걸려 있으면 다른 페이지에 있는 절이다. 처음 배운다면 [31장](/study/isobus/31-vt-connection)의 연결 관리, [39장](/study/isobus/39-vt-alarm-activation)의 활성화 메시지, [40장](/study/isobus/40-vt-aux)의 보조 입력을 먼저 읽는다.

::: details 이 페이지의 차례
[[toc]]
:::

## 이 페이지에서 쓰는 말과 표기

작업기 쪽에서 VT와 통신하는 단위를 Working Set이라고 한다. 네트워크에서 주소 하나로 메시지를 주고받는 기능 단위가 CF(Control Function)인데, Working Set은 CF 하나일 수도 있고 여럿을 묶은 것일 수도 있다. 여럿이면 그 가운데 하나가 Working Set Master가 되어 묶음을 대표하고, 나머지는 멤버가 된다.

VT 한 대에는 Working Set이 여럿 연결될 수 있다. 그 가운데 입력 포커스를 가진 하나, 곧 지금 운전자의 조작을 받는 것을 활성(active) Working Set이라고 한다.

화면은 마스크 단위로 바뀐다. Data Mask는 작업 화면이고 Alarm Mask는 경보 화면이며, Soft Key Mask는 그 옆에 늘어선 키(Soft Key)들의 묶음이다. 마스크든 버튼이든 풀 안의 오브젝트는 2바이트 번호인 Object ID로 가리킨다. `0xFFFF`는 가리키는 것이 없다는 뜻의 NULL이다.

메시지는 부속서 I의 것을 빼면 모두 다음 두 PGN(메시지의 종류를 나타내는 번호)에 실린다. 기본 우선순위는 둘 다 5이고, VT 버전 5까지는 7로 정해져 있었다.

| PGN | 이름 | 싣는 것 |
|---|---|---|
| 58880(`0xE600`) | VT to ECU | VT가 보내는 메시지와 응답 |
| 59136(`0xE700`) | ECU to VT | Working Set이 보내는 메시지와 응답 |

보조 입력에는 이 표와 어긋나 보이는 메시지도 있는데, 그것은 J.7.1에 따로 적었다.

무슨 메시지인지는 데이터의 첫 바이트가 정한다. 이 값을 VT function 코드라고 하며, 이 페이지에서는 줄여서 function이라고 적는다. 16진수로 적으면 첫 자리가 메시지의 묶음을 나타낸다. 이 페이지의 메시지는 첫 자리가 0이면 활성화 메시지, 2면 보조 입력, F면 상태 메시지다. 응답은 받은 메시지와 같은 function을 달고 반대 방향의 PGN으로 돌아온다.

표를 읽을 때 알아 둘 약속은 다음과 같다.

- 바이트는 1부터 세고 비트는 0부터 센다. Byte 1이 데이터의 첫 바이트이고, Bit 0이 바이트에서 가장 낮은 자리다.
- 2바이트 이상인 값은 낮은 자리 바이트부터 적는다.
- 예약 바이트는 `0xFF`로, 예약 비트는 0으로 채운다. 다르게 채우는 곳은 표에 적었다.
- 길이를 따로 적지 않은 메시지는 8바이트다. 내용이 그보다 짧은 메시지는 `0xFF`로 채워 8바이트에 맞춰야 한다([4.6.26](/study/isobus/appendix-iso-part06)).
- "버전 4"처럼 버전만 적은 것은 VT의 버전이다. VT와 Working Set이 주고받는 메시지에 "버전 6부터"라고 적은 것은 둘 다 버전 6 이상일 때만 해당한다. 버전이 낮은 상대에게 그보다 높은 버전의 메시지를 보내면 안 되기 때문이다([4.6.2](/study/isobus/appendix-iso-part06)).
- 매크로(VT가 스스로 실행하도록 풀에 넣어 두는 명령 묶음)에는 이 페이지의 메시지를 하나도 넣을 수 없다.

문장 끝을 보면 요구의 세기를 알 수 있다. "해야 한다"와 "안 된다"는 표준의 요구(shall), "좋다"와 "권장된다"는 권고(should), "해도 된다"는 허용(can, may)이다.

## 상태 메시지 (부속서 G)

### 네 메시지의 쓰임 (G.1)

VT와 Working Set은 상대가 언제 꺼질지 모른다. VT가 사라진 것을 작업기가 모르면 운전자가 조작할 길이 없는 채로 기계가 움직이고, 작업기가 사라진 것을 VT가 모르면 죽은 화면이 그대로 남는다. 상태 메시지는 서로가 살아 있는지 지켜보는 데 쓴다. Working Set은 VT가 맡은 일을 어디까지 처리했는지도 이 메시지로 살핀다.

| function | 메시지 | 보내는 쪽 | 보내는 때 |
|---:|---|---|---|
| 253(`0xFD`) | Unsupported VT Function | Working Set | 모르는 function을 받은 때 |
| 253(`0xFD`) | VT Unsupported VT Function | VT | 모르는 function을 받은 때 |
| 254(`0xFE`) | VT Status | VT | 바뀔 때와 1초마다 |
| 255(`0xFF`) | Working Set Maintenance | Working Set Master | 1초마다 |

넷 모두 오브젝트 풀에 담아 두는 것이 아니라, 풀과 상관없이 계속 오가는 메시지다.

### VT Status (G.2)

여러 작업기가 화면 하나를 나눠 쓰므로, 지금 화면이 누구 것인지 모두가 알아야 한다. 마스크가 화면에 보이면서 입력 포커스까지 가진 Working Set을 두고 VT를 소유한다고 말한다. VT는 소유자인 Working Set Master의 주소를 VT Status에 적어, 한 장치가 아니라 모두에게(전역 주소로) 보내야 한다.

| 바이트 | 내용 |
|---|---|
| 1 | function 254(`0xFE`) |
| 2 | VT를 소유한 Working Set Master의 주소 |
| 3, 4 | 활성 Working Set의 보이는 Data Mask나 Alarm Mask의 ID |
| 5, 6 | 활성 Working Set의 보이는 Soft Key Mask의 ID |
| 7 | busy 비트 |
| 8 | 실행 중인 명령의 function |

소유자가 없으면 Byte 2에는 `0xFF`, `0xFE`, VT 자신의 주소 가운데 하나를 적고, Byte 3~6은 모두 `0xFF`로 채운다. 소유자가 있어도 보이는 마스크에 Soft Key Mask가 정해져 있지 않으면 Byte 5, 6은 `0xFFFF`다. 이 값들은 버전 6에서 분명히 정해졌지만, 그 전 버전의 VT가 써도 된다.

Byte 7의 busy 비트는 VT가 지금 무슨 일로 바쁜지 알린다.

| 비트 | 1일 때의 뜻 |
|---:|---|
| 0 | 보이는 마스크를 갱신하는 중 |
| 1 | 비휘발성 메모리에 저장하는 중 |
| 2 | 명령을 실행하는 중 |
| 3 | 매크로를 실행하는 중 |
| 4 | 오브젝트 풀을 파싱하는 중(버전 3부터) |
| 5 | 예약, 0 |
| 6 | 보조 입력의 learn mode가 켜져 있음(버전 3부터, J.8) |
| 7 | 메모리가 모자람 |

Byte 8은 Bit 2나 Bit 3이 1일 때만 뜻이 있다. 실행 중인 명령이나 매크로가 없으면 `0xFF`를 적는다.

VT는 이 메시지를 1초에 한 번씩 보내고, Byte 2~6이나 Byte 7의 Bit 6이 바뀌면 바로 한 번 더 보낸다. 다만 1초에 5번을 넘기지 않는다. 나머지 busy 비트는 바뀌어도 바로 보내는 조건이 아니다.

VT Status는 통신을 시작해도 된다는 신호이기도 하다. 초기화한 뒤 VT가 이 메시지를 보내기 전에는 VT와 데이터를 주고받으면 안 된다([4.6.9](/study/isobus/appendix-iso-part06)).

버전 4부터는 활성이 아닌 Working Set도 화면에 보일 수 있어서, VT Status만으로는 자기가 보이는지 알 수 없다. 그래서 Working Set Master는 VT Status와 VT On User-Layout Hide/Show(H.20)를 함께 듣고 자기가 화면에 보이는지 판단해야 한다.

#### 마스크가 가려질 때의 소유자

VT나 VT에서 도는 다른 소프트웨어가 활성 마스크를 덮을 때가 있다. 이때 소유자를 그대로 둘지는 왜 덮었는지에 달렸다. Input String에 글자를 넣으려고 연 입력 창처럼 활성 Working Set의 일로 덮은 것이면, 소유자를 그대로 적어야 한다. 화면 대부분을 오래 덮는 비디오 앱처럼 활성 Working Set과 상관없는 일이면, 소유자가 없다고 바꿔 알리는 것이 좋다. 새 Working Set이 연결되고 있다고 잠깐 알리는 표시처럼 활성 Working Set을 다 덮지 않고 곧 사라지는 것은 VT Status를 바꾸지 않는다.

버전 6 이상인 VT는 여기에 더해 얼마나 가려졌는지까지 따져 Byte 2를 적어야 한다. 팝업 편집기나 화면 키보드처럼 그 마스크의 입력 수단이 덮은 것은 가려진 것으로 치지 않는다.

| 화면의 상태 | Byte 2 |
|---|---|
| Data Mask가 다 가려졌거나 보이지 않음 | 소유자 없음 |
| 일부만 가려졌고 Working Set이 버전 3 이하 | 활성 Working Set의 주소 |
| 일부만 가려졌고 Working Set이 버전 4 이상 | 아래의 두 방법 가운데 하나 |
| Alarm Mask가 보임 | 그 Alarm Mask를 가진 Working Set의 주소 |

VT의 고유 화면이 떠 있으면 Data Mask가 아예 보이지 않으므로 소유자가 없다고 적는다. 일부만 가려졌을 때는 남은 부분이 계속 갱신되어야 한다. 그래서 버전 3 이하인 Working Set이면 소유자를 그대로 두어 갱신을 이어 가게 한다. 버전 4 이상이면 VT가 둘 가운데 하나를 고른다. 똑같이 소유자를 그대로 두거나, 소유자가 없다고 적으면서 VT On User-Layout Hide/Show로 "보임"을 함께 보낸다. 뒤의 방법은 VT를 더는 소유하지 않지만 마지막 활성 마스크는 계속 갱신하라는 뜻이 된다.

### Working Set Maintenance (G.3)

VT Status와 짝을 이루는 Working Set 쪽의 생존 신호다. Working Set Master마다 1초에 한 번씩 VT에 보내야 한다. VT는 이 메시지가 3초 동안 오지 않으면 그 Working Set이 비정상 종료(unexpected shutdown)된 것으로 본다([4.6.9](/study/isobus/appendix-iso-part06)).

| 바이트 | 내용 |
|---|---|
| 1 | function 255(`0xFF`) |
| 2 | 버전 3 이상은 Bit 0이 Initiating, 나머지 비트는 0 |
| 3 | 따르는 버전. 3~6은 그 번호의 버전, `0xFF`는 버전 2 이하 |
| 4~8 | 예약 |

버전 2 이하인 Working Set은 Byte 2를 `0xFF`로 채운다. Byte 3의 0~2와 7~`0xFE`는 예약이다.

Initiating은 지금 막 초기화를 시작했다는 표시라서, 초기화하는 동안 한 번만 1로 보낸다. 이 비트가 1인 메시지가 두 번 이상 오면 Working Set이 제대로 종료하지 않고 초기화를 다시 시작했다는 뜻이다. VT는 이것도 비정상 종료로 다뤄야 한다. 버전 2 이하의 Byte 2는 `0xFF`라서 Bit 0도 1로 읽히므로, Byte 3으로 버전을 먼저 가린 뒤에 Bit 0을 보아야 한다(추론).

VT는 Byte 3의 버전을 보고 명령과 메시지에 어떻게 응답할지 정한다([4.6.2](/study/isobus/appendix-iso-part06)). 여기에는 Working Set이 설계된 버전을 적어야 하고, 상대 VT에 맞춰 동작을 바꾸더라도 실행 중에 고치면 안 된다. 이를테면 버전 4로 만든 Working Set은 버전 3 VT를 만나 버전 3 방식으로 풀을 올릴 때도 4를 적는다. VT는 이 값을 화면에 보이거나 진단에 써도 되지만, 이 값을 이유로 통신이나 풀을 거부하면 안 된다.

멤버에게는 자기 버전을 알릴 수단이 없다. 그래서 멤버는 모두 Master가 알린 버전을 따라야 한다. 이를테면 Master가 Working Set에서 버전이 가장 낮은 장치에 맞춰 적을 수 있고, 누가 어느 버전을 따르는지는 제조사 고유 메시지로 서로 확인할 수 있다.

### 지원하지 않는 function을 알리는 메시지 (G.4, G.5)

모르는 메시지를 받은 쪽이 조용히 버리면, 보낸 쪽은 왜 아무 일도 일어나지 않는지 알 수 없다. 그래서 버전 5에서는 그 function을 지원하지 않는다고 알리는 메시지가 생겼다. Working Set이 VT에 보내는 것이 Unsupported VT Function(G.4)이고, VT가 Working Set에 보내는 것이 VT Unsupported VT Function(G.5)이다. 방향만 다를 뿐 배치는 같다.

| 바이트 | 내용 |
|---|---|
| 1 | function 253(`0xFD`) |
| 2 | 지원하지 않는 function. 받은 메시지의 Byte 1 |
| 3~8 | 예약 |

이 메시지는 자기 앞으로 온 메시지의 function을 모를 때만 보낸다. 전역 주소로 온 메시지라면 보내지 말고 그냥 무시해야 한다. 이 메시지에 대한 응답은 없고, 두 메시지가 서로의 응답인 것도 아니다.

버전 5 이상인 VT와 Working Set은 저마다 자기 쪽 메시지를 지원해야 하고, 버전 4 이하로 만든 장치가 구현해도 된다. 버전 5 전에는 모르는 function을 받은 쪽이 어떻게 할지 정해져 있지 않았다. 그래서 옛 장치는 받아들이지 않겠다는 응답인 NACK을 보낼 수도 있고 그냥 무시할 수도 있다([4.6.2](/study/isobus/appendix-iso-part06)).

## 활성화 메시지 (부속서 H)

### 응답과 TAN (H.1)

화면 속 버튼은 작업기가 아니라 VT 안에 있다. 그래서 운전자가 버튼을 누르거나 값을 넣으면 VT가 먼저 Working Set Master에게 알려 주어야 한다. 이렇게 요청이 없어도 VT가 스스로 보내는 메시지를 활성화 메시지라고 한다.

받은 Working Set이 꼭 응답해야 하는지는 버전에 달렸다. 양쪽이 모두 버전 6 이상이면 200 ms 안에 응답해야 한다. 그보다 낮은 조합에서는 따로 적지 않은 한 응답이 선택이다.

버전 6부터는 응답이 300 ms 안에 오지 않으면 VT가 3번까지 다시 보내는 것이 좋다. 필수인 응답이 300 ms 안에 오지 않으면 그 Working Set이 비정상 종료된 것처럼 동작해야 하고([4.6.9](/study/isobus/appendix-iso-part06)), 그 뒤로 오는 Working Set Maintenance에는 NACK을 보내야 한다. 다시 보내는 것과 종료로 다루는 것 가운데 무엇이 먼저인지는 "표준 안에서 엇갈리는 곳"에 정리했다.

키를 빠르게 잇달아 누르면 앞의 응답이 오기 전에 다음 메시지가 나간다. 어느 응답이 어느 메시지의 것인지 가릴 수 있도록, 버전 6부터는 이런 메시지에 4비트 번호를 붙인다. 이 번호를 **TAN**(Transaction Number)이라고 한다. VT는 새 메시지마다 다른 번호를 붙여야 하고(이를테면 1씩 늘린다), Working Set은 받은 번호를 응답에 그대로 싣는다.

메시지를 다시 보낼 때 TAN을 어떻게 할지는 내용이 그대로인지에 따라 갈린다.

- 내용이 그대로인 재시도에는 TAN을 바꾸면 안 된다. 버튼을 뗐다는 메시지에 응답이 없으면 같은 TAN으로 다시 보낸다.
- 그사이 상태나 값이 달라졌으면 옛것을 되풀이하지 말고 지금의 상태나 값을 새 TAN으로 보내야 한다. 값을 움직이며 편집하는 중에 27을 보냈는데 응답이 없고, 그사이 운전자가 32로 바꿨다면 27이 아니라 32를 보낸다.
- 버튼을 누르고 있는 동안 200 ms마다 되풀이하는 메시지는 재시도가 아니라 저마다 새 메시지다. 그래서 매번 TAN이 달라진다.

이렇게 다시 보내다 보면 Working Set이 운전자가 조작한 순서와 다른 순서로 메시지를 받을 수도 있다.

활성화 메시지는 모두 열한 가지다. TAN이 실리는 바이트는 메시지마다 다르다.

| function | 메시지 | TAN(버전 6부터) | 처음 정의된 버전 |
|---:|---|---|---:|
| 0(`0x00`) | Soft Key Activation | Byte 8 | 버전 2 |
| 1(`0x01`) | Button Activation | Byte 8 | 버전 2 |
| 2(`0x02`) | Pointing Event | Byte 6 | 버전 2 |
| 3(`0x03`) | VT Select Input Object | Byte 8 | 버전 2 |
| 4(`0x04`) | VT ESC | Byte 8 | 버전 2 |
| 5(`0x05`) | VT Change Numeric Value | Byte 4 | 버전 2 |
| 6(`0x06`) | VT Change Active Mask | 없음 | 버전 2 |
| 7(`0x07`) | VT Change Soft Key Mask | 없음 | 버전 2 |
| 8(`0x08`) | VT Change String Value | 없음 | 버전 2 |
| 9(`0x09`) | VT On User-Layout Hide/Show | Byte 8 | 버전 4 |
| 10(`0x0A`) | VT Control Audio Signal Termination | Byte 3 | 버전 4 |

TAN은 그 바이트의 위쪽 네 비트(Bit 7~4)에 싣는다. 아래쪽 네 비트는 예약이고, 여기서는 0이 아니라 1로 모두 채운다. 그래서 TAN이 3이면 그 바이트는 `0x3F`가 된다. Pointing Event만은 아래쪽 네 비트에 터치 상태를 싣는다.

응답은 대부분 받은 값을 그대로 되돌려 싣는다. 배치가 다른 응답은 아래의 각 절에 따로 적었다.

### Soft Key Activation (H.2, H.3)

운전자가 Soft Key나 경보 확인 수단을 조작한 것을 알린다. 누를 때와 뗄 때 보내고, 누르고 있는 동안에는 200 ms마다 보낸다.

| 바이트 | 내용 |
|---|---|
| 1 | function 0(`0x00`) |
| 2 | 활성화 코드 |
| 3, 4 | Key 오브젝트의 ID |
| 5, 6 | 부모 오브젝트의 ID |
| 7 | key code. 0은 경보 확인(`alarm ACK`), 1~255는 키마다 정한 값 |
| 8 | TAN(버전 6부터). 버전 5 이하는 `0xFF` |

활성화 코드는 키가 지금 어떤 상태인지 나타낸다.

| 코드 | 상태 |
|---:|---|
| 0 | 뗌(released) |
| 1 | 누름(pressed) |
| 2 | 누르고 있음(still held) |
| 3 | 누르다 취소함(aborted, 버전 4부터) |

0과 1은 상태가 바뀐 순간에 보낸다. 누르고 있던 키가 화면이 바뀌어 사라질 때도 VT는 뗌을 보낸다([4.6.18](/study/isobus/appendix-iso-part06)). 누른 것을 취소할 수단이 있는 VT라면 뗌 대신 취소를 보내야 한다. 터치 화면에서 버튼을 누른 채 손가락을 옆으로 밀어 빼는 것이 그런 수단이다.

부모는 지금 보이는 Data Mask나 Alarm Mask다. 키가 화면에 보이는 Key Group 안에 있으면 그 Key Group을 적는다. key code의 1~255는 Working Set Master가 키마다 정해 둔 값이다.

누르고 있던 키의 메시지가 300 ms 넘게 끊기면 Working Set은 뗀 것으로 처리하는 것이 좋다. 뗌 메시지를 놓치더라도 기계가 계속 움직이지 않게 하려는 규칙으로 보인다(추론). 응답의 배치는 메시지와 같다.

### Button Activation (H.4, H.5)

화면 속 Button 오브젝트를 조작한 것을 알린다. 배치와 규칙은 Soft Key Activation과 거의 같지만, 버튼에는 한 번 누르면 눌린 채로 남는 래치 버튼이 있어서 코드의 뜻이 조금 넓다.

| 바이트 | 내용 |
|---|---|
| 1 | function 1(`0x01`) |
| 2 | 활성화 코드 |
| 3, 4 | Button 오브젝트의 ID |
| 5, 6 | 부모 오브젝트의 ID |
| 7 | 버튼의 key code |
| 8 | TAN(버전 6부터). 버전 5 이하는 `0xFF` |

활성화 코드의 0과 1은 래치 버튼이 풀리고 걸린 것도 나타낸다.

| 코드 | 상태 |
|---:|---|
| 0 | 뗌, 또는 래치가 풀림 |
| 1 | 누름, 또는 래치가 걸림 |
| 2 | 누르고 있음 |
| 3 | 누르다 취소함(버전 4부터) |

보내는 때도 같아서, 누를 때와 뗄 때 보내고 누르고 있는 동안에는 200 ms마다 보낸다. 다만 래치 버튼은 되풀이해 보내지 않으므로 2가 나오지 않는다. 300 ms 넘게 끊기면 뗀 것으로 처리하라는 권고도 래치 버튼이 아닐 때만 해당한다. 누른 것을 취소할 수단이 있는 VT가 뗌 대신 취소를 보내야 하는 것은 Soft Key와 같다.

부모는 버튼이 든 Data Mask다. 버튼이 화면에 보이는 Window Mask 안에 있으면 그 Window Mask를 적는다. 응답의 배치는 메시지와 같다.

### Pointing Event (H.6, H.7)

터치 화면이나 포인팅 장치가 있는 VT가, 운전자가 화면의 어디를 누르거나 끌었는지 좌표로 알린다. 누를 때와 뗄 때 보내고, 누르고 있는 동안에는 200 ms마다 보낸다. 버튼이나 입력 오브젝트를 건드렸을 때는 이 메시지 대신 Button Activation이나 VT Select Input Object가 나간다.

알리는 대상은 Data Mask이고, 버전 6부터는 Free Form Window Mask(type 0)도 들어간다. 버전 4와 버전 5는 Alarm Mask에서도 보냈지만 버전 6에서 폐기되었다([4.6.23](/study/isobus/appendix-iso-part06)).

| 바이트 | 내용 |
|---|---|
| 1 | function 2(`0x02`) |
| 2, 3 | X 위치. 0부터 Data Mask의 폭 - 1까지 |
| 4, 5 | Y 위치. 0부터 Data Mask의 높이 - 1까지 |
| 6 | Signal |
| 7, 8 | 부모 마스크의 ID(버전 6부터). 버전 5 이하는 `0xFFFF` |

좌표는 Data Mask 영역의 왼쪽 위 모서리에서 잰 픽셀이다. Byte 6의 Signal은 버전에 따라 모양이 다른데, VT의 버전([D.3](/study/isobus/appendix-iso-part06-commands))과 Working Set의 버전(G.3)을 함께 보고 정한다.

| 버전 | Byte 6 |
|---|---|
| 버전 3 이하 | `0xFF`. 누른 것으로 봄 |
| 버전 4, 버전 5 | 터치 상태(Bit 7~0) |
| 버전 6 이상 | TAN(Bit 7~4)과 터치 상태(Bit 3~0) |

터치 상태는 0이 뗌(Released), 1이 누름(Pressed), 2가 누르고 있음(Held)이다. 누르고 있는데 300 ms 넘게 끊기면 Working Set은 뗀 것으로 처리하는 것이 좋다(버전 4부터).

버전 4부터는 누른 채 끄는 동작에 대한 규칙도 있다. 끄는 동안의 좌표를 얼마나 알 수 있는지는 VT마다 다르며, Get Hardware response([D.9](/study/isobus/appendix-iso-part06-commands))로 확인한다.

- 처음 누른 곳이 버튼이나 입력 칸이 아니었다면, 끌다가 그 위를 지나가도 이 메시지를 계속 보내야 한다. 지나간 버튼이나 입력 칸을 동작시키면 안 된다.
- 끄는 동안 바뀌는 좌표를 알 수 있는 VT는 X와 Y를 지금 좌표로 고쳐 보내야 한다. 좌표가 Data Mask를 벗어나면 뗌을 알려야 하고, 이때의 좌표는 마지막으로 유효했던 좌표나 범위 안으로 맞춘 좌표다.
- 끄는 도중의 좌표를 지원하지 않는 VT는 누르고 있는 동안 처음 누른 좌표를 되풀이해야 한다.
- 누른 순간의 좌표만 알 수 있는 VT는 모든 상태에서 처음 누른 좌표를 쓴다.

버전 6부터는 누르고 있는 동안 Change Active Mask 명령이 왔을 때의 동작도 정해져 있다. Data Mask가 다른 것으로 바뀌면 뗌을 보내고, 같은 Data Mask를 다시 지정한 것이면 누르고 있음을 계속 보낸다. 응답의 배치는 메시지와 같다.

### VT Select Input Object (H.8, H.9)

운전자가 지금 어느 칸에 가 있고 그 칸을 편집하고 있는지를 알린다. 입력 칸, Button, Key가 선택되거나(포커스를 얻거나) 선택이 풀릴 때, 편집하려고 열리거나 편집을 마치고 닫힐 때 보낸다.

| 바이트 | 내용 |
|---|---|
| 1 | function 3(`0x03`) |
| 2, 3 | Object ID |
| 4 | 1이면 선택됨, 0이면 선택이 풀림 |
| 5 | Bit 0이 1이면 편집하려고 열림(버전 4부터). 버전 3 이하는 `0xFF` |
| 6, 7 | 예약 |
| 8 | TAN(버전 6부터). 버전 5 이하는 `0xFF` |

편집하려고 연 칸은 선택된 칸이기도 하므로, Byte 5의 Bit 0이 1이면 Byte 4도 1이어야 한다.

칸이 바뀔 때마다 언제나 이 메시지가 나가는 것은 아니다.

- Working Set이 Select Input Object 명령([F.6](/study/isobus/appendix-iso-part06-commands))으로 스스로 옮긴 포커스는 알리지 않는다. 운전자가 옮겼거나, ESC 명령으로 입력이 닫혔거나, Change Active Mask 명령으로 화면이 바뀌어 포커스가 달라진 것은 알린다([4.6.17](/study/isobus/appendix-iso-part06)).
- 조작 한 번에 값까지 바뀌고 끝나는 오브젝트는 이 메시지가 없을 수도 있다. 누르면 값이 바로 뒤집히는 Input Boolean이나, VT에 1씩 늘리고 줄이는 전용 수단이 있는 Input Number가 그렇다.
- 회전식 조작구를 돌릴 때처럼 포커스가 빠르게 옮겨 가면, 지나쳐 간 오브젝트까지 모두 알리지 않아도 된다.
- Button과 Key는 선택되어도 열렸다고 알리지 않는다. 버전 3 이하인 VT는 이 둘의 선택 자체를 알리지 않는다.

On Input Field Selection과 On Input Field Deselection 이벤트는 Byte 4가 바뀔 때만 일어난다. 선택된 칸을 열고 닫기만 되풀이해 Byte 5만 바뀌는 동안에는 일어나지 않는다.

응답의 배치도 같지만 한 가지가 다르다. 열림을 나타내는 Byte 5의 비트가 응답에는 버전 5부터 실리고, 버전 4 이하의 응답에서는 Byte 5가 `0xFF`다.

### VT ESC (H.10, H.11)

입력이 중간에 취소되었음을 알린다. 운전자가 ESC 수단을 누를 때마다 보내고, 운전자가 누르지 않았어도 다른 까닭으로 VT가 열려 있던 입력 칸을 닫으면 보낸다. 입력하는 중에 Change Active Mask나 Select Active Working Set 명령으로 화면이 바뀌거나, 풀 갱신으로 그 오브젝트가 바뀌거나, 그 칸이 든 Container가 숨겨지거나, 포인터가 다른 오브젝트를 가리키게 된 경우다([4.6.17](/study/isobus/appendix-iso-part06)). Working Set이 ESC 명령([F.8](/study/isobus/appendix-iso-part06-commands))으로 직접 닫은 입력에는 이 메시지 대신 그 명령의 응답이 온다.

| 바이트 | 내용 |
|---|---|
| 1 | function 4(`0x04`) |
| 2, 3 | 입력이 취소된 오브젝트의 ID. 오류가 없을 때만 유효 |
| 4 | 오류 코드. 0이면 오류 없음 |
| 5~7 | 예약 |
| 8 | TAN(버전 6부터). 버전 5 이하는 `0xFF` |

오류 코드의 Bit 0이 1이면 열려 있는 입력 칸이 없다는 뜻이고, ESC 수단이 언제나 달려 있는 VT만 이 비트를 쓴다. Bit 4가 1이면 그 밖의 오류다. Bit 1~3은 정의되어 있지 않으며 0으로 두는 것이 권장된다.

응답에는 Object ID와 TAN만 싣는다. Byte 4~7은 예약이다.

### VT Change Numeric Value (H.12, H.13)

운전자가 숫자 값을 넣어 확정하면 그 값을 알린다. 넣은 값이 앞의 값과 같아도 보낸다. 입력을 취소했을 때는 보내지 않고 VT ESC가 대신 나간다. 값을 조절하는 동안 바뀌는 대로 알리는 실시간 편집에도 이 메시지를 쓰며, 이때는 1초에 5번까지로 제한된다([4.2](/study/isobus/appendix-iso-part06)).

| 바이트 | 내용 |
|---|---|
| 1 | function 5(`0x05`) |
| 2, 3 | Object ID |
| 4 | TAN(버전 6부터). 버전 5 이하는 `0xFF` |
| 5~8 | 값 |

입력 오브젝트가 Number Variable을 참조하면 입력 오브젝트가 아니라 그 변수의 ID를 싣는다. 버전 4 이하에서는 Byte 4가 정의되어 있지 않았으므로, 그런 VT가 보낸 메시지에서는 이 바이트의 값을 따지지 않는 편이 안전하다(추론).

값의 크기는 오브젝트에 따라 다르다. 1바이트 값은 Byte 5에, 2바이트 값은 Byte 5, 6에 적는다. 남는 바이트는 `0xFF`가 아니라 0으로 채워야 한다.

| 오브젝트 | 크기 | 값 |
|---|---|---|
| Input Boolean | 1바이트 | TRUE 또는 FALSE |
| Input List | 1바이트 | 목록의 인덱스 |
| Input Number | 4바이트 | 정수 |
| Number Variable | 4바이트 | 정수 |

응답의 배치는 메시지와 같고, 값도 받은 그대로 싣는다.

### VT Change Active Mask (H.14, H.15)

이름만 보면 화면을 바꾸는 메시지 같지만, VT가 화면을 이루는 오브젝트에서 오류를 찾았음을 알리는 메시지다. 이름이 비슷한 Change Active Mask response([F.35](/study/isobus/appendix-iso-part06-commands))는 명령을 받아 처리했다는 확인일 뿐이라 쓰임이 다르다.

VT는 Data Mask, Alarm Mask, Window Mask, Key Group에서 없는 오브젝트를 가리키는 참조나 그 밖의 오류를 찾으면 이 메시지를 보낸다. 오류를 찾는 때는 정해져 있지 않지만, 늦어도 그 오브젝트를 그리기 전이다. 그대로 그리면 화면의 일부만 나올 오류라면 풀을 지운다고 알려야 한다. 정의되지 않은 옵션 비트가 1로 되어 있는 것처럼 치명적이지 않은 오류라면, 풀을 지우지 않도록 VT 설계자가 정해도 된다. 풀을 지우면 VT는 그 Working Set이 비정상 종료된 것처럼 동작한다([4.6.9](/study/isobus/appendix-iso-part06)).

| 바이트 | 내용 |
|---|---|
| 1 | function 6(`0x06`) |
| 2, 3 | 활성 마스크, Window Mask, Key Group 가운데 하나의 ID |
| 4 | 오류 코드 |
| 5, 6 | 오류가 있는 오브젝트의 ID |
| 7, 8 | 그 오브젝트의 부모 ID |

오류 코드는 비트마다 뜻이 있어서 여럿이 함께 1일 수 있다.

| 비트 | 1일 때의 뜻 |
|---|---|
| 0, 1 | 예약, 0 |
| 2 | 없는 오브젝트를 참조함 |
| 3 | 마스크나 자식 오브젝트에 오류가 있음 |
| 4 | 그 밖의 오류 |
| 5 | 풀을 지우는 중 |

응답에는 Byte 2, 3에 활성 마스크의 ID만 싣는다. Byte 4~8은 예약이다.

### VT Change Soft Key Mask (H.16, H.17)

Soft Key Mask에서 오류를 찾았을 때 보낸다. 오류를 찾는 때와 풀을 지우는 규칙은 VT Change Active Mask와 같다. Change Soft Key Mask response([F.37](/study/isobus/appendix-iso-part06-commands))가 명령을 처리했다는 확인일 뿐이라는 점도 같다.

| 바이트 | 내용 |
|---|---|
| 1 | function 7(`0x07`) |
| 2, 3 | Data Mask나 Alarm Mask의 ID |
| 4, 5 | Soft Key Mask의 ID |
| 6 | 오류 코드. H.14의 오류 코드와 같음 |
| 7, 8 | 예약 |

오류가 있는 오브젝트의 ID를 적는 칸은 없다. 응답에는 Byte 2~5만 되돌려 싣고, Byte 6~8은 예약이다.

### VT Change String Value (H.18, H.19)

운전자가 Input String에 넣은 문자열을 알린다. Input String이 String Variable을 참조하면 그 변수의 ID를 싣는다. 문자열의 길이에 따라 메시지의 길이도 달라진다.

| 바이트 | 내용 |
|---|---|
| 1 | function 8(`0x08`) |
| 2, 3 | Input String이나 String Variable의 ID |
| 4 | 문자열의 바이트 수 |
| 5부터 | 문자열 |

VT는 문자열 앞의 공백을 지우면 안 된다. 풀에 정해진 크기에 맞춰 공백으로 채우는 것은 해도 된다. 원래 값이 글자를 2바이트 단위로 적는 WideString이었으면 보내는 값도 WideString이어야 한다([4.6.19.7](/study/isobus/appendix-iso-part06)).

문자열이 4바이트 이하면 앞의 4바이트와 합쳐 한 프레임에 들어가므로, 긴 데이터를 나눠 보내는 TP를 쓰면 안 된다. 3바이트 이하라서 자리가 남으면 `0xFF`로 채워야 한다. 5바이트부터는 TP로 보내는데, 그동안 다른 메시지가 먼저 도착할 수 있다. 입력 칸이 닫혔다는 VT Select Input Object를 받았더라도 문자열은 아직 오는 중일 수 있다.

응답은 배치가 다르다. Object ID가 Byte 4, 5에 오고, Byte 2, 3과 Byte 6~8은 예약이다.

### VT On User-Layout Hide/Show (H.20, H.21)

버전 4부터 VT는 여러 Working Set의 창과 키를 한 화면에 모아 보여 줄 수 있다([34장](/study/isobus/34-vt-layout-color)). 그러면 활성이 아닌 Working Set의 화면도 보이게 되는데, VT Status에는 활성 Working Set만 나온다. 이 메시지는 그 빈틈을 메워, 무엇이 화면에 나타났고 사라졌는지를 그 오브젝트를 가진 Working Set에 알린다. 쓰임은 둘이다.

- Window Mask나 Key Group이 화면에 나타나거나 사라졌음을 알린다.
- 방금 활성에서 벗어났지만 여전히 보이는 Working Set에, 그 Data Mask나 Soft Key Mask가 아직 보인다고 알려야 한다.

메시지 하나에 오브젝트 두 개의 상태까지 담는다.

| 바이트 | 내용 |
|---|---|
| 1 | function 9(`0x09`) |
| 2, 3 | 첫째 오브젝트의 ID |
| 4 | 첫째 오브젝트의 상태 |
| 5, 6 | 둘째 오브젝트의 ID. 없으면 `0xFFFF` |
| 7 | 둘째 오브젝트의 상태. 없으면 0 |
| 8 | TAN(버전 6부터). 버전 5 이하는 `0xFF` |

오브젝트는 Window Mask, Key Group, Data Mask, Soft Key Mask 가운데 하나이고, 상태는 Bit 0으로 나타내며 0이면 숨김, 1이면 보임이다. Window Mask나 Key Group은 둘까지, Data Mask와 Soft Key Mask는 한 쌍을 함께 담을 수 있다. 알릴 것이 더 많으면 여러 번 보낸다. 메시지에 나오지 않은 오브젝트는 마지막으로 알려진 상태 그대로라고 보아야 한다. Byte 2~7 가운데 하나라도 바뀌면 보내되, 마스크 하나에 대해 1초에 5번까지다.

보이지만 활성이 아니던 Working Set을 활성으로 바꿀 때는 순서가 정해져 있다. VT는 먼저 이 메시지로 그 Data Mask와 Soft Key Mask를 숨김이라고 알리고, 그다음에 VT Status로 활성이 되었음을 알려야 한다. 화면에서 실제로 사라지는 것은 아니다. 마스크가 보이는 까닭이 "활성은 아니지만 보임"에서 "활성"으로 바뀌었음을 알리는 절차다.

응답의 배치는 메시지와 같지만, 응답의 상태에는 쓰임이 하나 더 있다. Working Set이 Data Mask나 Soft Key Mask를 숨김으로 답하면, VT는 그 Working Set이 활성이 아닐 때 화면을 갱신하는 기능을 지원하지 않는다고 판단한다. 이때 VT는 표시된 내용이 갱신되지 않을 수 있다고 운전자에게 알려야 한다([4.6.8](/study/isobus/appendix-iso-part06)).

### VT Control Audio Signal Termination (H.22, H.23)

Working Set은 Control Audio Signal 명령([F.10](/study/isobus/appendix-iso-part06-commands))으로 VT에서 소리를 낼 수 있다. 그런데 경보음이 끼어드는 것 같은 일로 VT가 그 소리를 끝나기 전에 멈추기도 한다([4.6.14](/study/isobus/appendix-iso-part06)). 버전 4 이상인 VT는 그때 이 메시지로 소리가 멈췄음을 알려야 한다. 더 급한 경보 때문에 낮은 우선순위 Alarm Mask의 소리를 멈춘 것은 여기에 들지 않으며, 그때는 보내면 안 된다.

| 바이트 | 내용 |
|---|---|
| 1 | function 10(`0x0A`) |
| 2 | 멈춘 까닭(Termination Cause). Bit 0은 언제나 1, 나머지는 0 |
| 3 | TAN(버전 6부터). 버전 5 이하는 `0xFF` |
| 4~8 | 예약 |

응답은 버전 6에서 생겼고 배치는 메시지와 같다. 버전 5 이하에는 응답이 정의되어 있지 않다.

## VT가 쓰는 Part 7 메시지 (부속서 I)

VT가 쓰는 메시지가 Part 6의 것만은 아니다. 언어나 전원처럼 네트워크 전체가 함께 쓰는 정보는 ISO 11783-7이 정의하며, VT는 그 가운데 관련된 메시지도 지원하고 보내야 한다. Part 6이 이름을 들어 적은 것은 셋이고, 이것만으로 한정하지는 않는다.

| 메시지 | PGN | VT와 관련된 내용 |
|---|---:|---|
| Language command | 65039 | 언어, 단위, 날짜와 시간의 형식 |
| Wheel-based speed and distance | 65096 | 키 스위치 상태, 남은 전원 시간 |
| Maintain power | 65095 | 전원을 유지해 달라는 요청 |

Language command는 VT가 반드시 지원해야 한다. 나머지 둘은 VT와 Working Set이 키 스위치의 상태와 트랙터가 전원을 유지하는 최대 시간을 살피고, 종료를 관리하는 데 쓸 수 있다([4.6.7](/study/isobus/appendix-iso-part06)). 바이트 배치는 [Part 7의 메시지](/study/isobus/appendix-iso-part07-messages) 페이지에 있다.

## 보조 입력 (부속서 J.1~J.6)

### 화면과 상관없이 쓰는 조작구 (J.1)

화면 속 버튼은 그 화면이 떠 있을 때만 누를 수 있다. 그런데 작업기를 올리고 내리는 일은 어떤 화면을 보고 있든 할 수 있어야 한다. 그래서 VT는 팔걸이의 스위치나 조이스틱처럼 화면 밖에 있는 조작구를 작업기의 기능에 이어 준다. 이 방식을 보조 입력(Auxiliary control)이라고 한다.

키, 스위치, 다이얼, 노브, 슬라이더 같은 조작구 하나하나를 **Auxiliary Input**이라고 한다. 올리기와 내리기, 시작과 정지, 위치 맞추기처럼 조작구로 움직일 일 하나하나는 **Auxiliary Function**이다. 아래에서는 줄여서 입력과 기능이라고 쓴다. 그리고 입력을 제공하는 Working Set을 입력 유닛, 기능을 제공하는 Working Set을 기능 Working Set이라고 부른다. VT가 직접 입력이나 기능을 제공할 수도 있다.

어느 입력으로 어느 기능을 움직일지 정한 연결이 할당이다. 운전자는 VT가 제공하는 할당 화면에서 할당을 만들고 바꾼다.

![입력 유닛의 입력 둘을 VT의 할당 표가 작업기의 기능 둘에 잇고, 입력 값은 버스 전체로 나가 기능이 읽는 그림](/images/study-isobus/40-aux-big-picture-light.png)
![입력 유닛의 입력 둘을 VT의 할당 표가 작업기의 기능 둘에 잇고, 입력 값은 버스 전체로 나가 기능이 읽는 그림](/images/study-isobus/40-aux-big-picture-dark.png)

그림의 ①에서 ③까지는 할당을 만드는 과정이고(J.5), ④는 할당된 뒤에 되풀이되는 일이다. 할당은 VT가 관리하지만 입력의 값은 VT를 거치지 않는다. 입력 유닛이 값을 버스 전체에 보내면 할당받은 기능이 직접 읽는다. 그래서 한번 할당되면 어느 Data Mask나 Soft Key Mask가 보이든, 어느 Working Set이 활성이든 그 기능을 움직일 수 있다. 다만 입력과 기능이 서로 연결되어 있고 VT와도 연결되어 있는 동안만이다.

트랙터 팔걸이에 누르는 동안만 켜지는 2단 스위치가 있고, 작업기가 "올리기/내리기" 기능을 제공한다고 하자. 운전자가 할당 화면에서 둘을 이어 주면 그때부터 팔걸이의 스위치로 작업기를 올리고 내릴 수 있다. 운전자가 바꾸지 않는 한 이 할당은 전원이 꺼질 때까지 그대로다.

#### 옛 방식과 새 방식

보조 입력의 방식은 버전 3에서 새로 바뀌었고, 버전 2의 방식과 서로 호환되지 않는다. 다만 옛 장치와 최대한 함께 쓸 수 있도록 오브젝트와 메시지는 두 방식 모두 정의되어 있다. 버전 2에만 쓰는 것에는 Type 1, 버전 3 이상에서 쓰는 것에는 Type 2라는 이름이 붙는다. AEF 인증에서 말하는 AUX-O와 AUX-N이 차례로 이 둘에 해당한다.

#### 할당을 기억하는 쪽

할당이 만들어지면 기능 Working Set이 그것을 저장해 둔다. 이렇게 저장한 할당이 **선호 할당**(Preferred Assignment)이다. 다음에 전원이 들어오거나 정해진 일이 생기면 기능 Working Set이 선호 할당을 VT에 보내고, VT는 지금 연결된 장치들에 맞는지 검증한다. 기능 쪽이 저장하는 방식이라, 이미 알려진 입력 유닛과 맞춰 쓰도록 공장에서 할당을 미리 넣어 둘 수도 있다. 입력 유닛의 조합을 여럿 알아보고 조합마다 다른 선호 할당을 저장하게 만들어도 된다.

기능에는 선호 할당에 적힌 대로만 할당되도록 제한을 걸 수 있다. 이 속성의 이름은 Assignment Restriction이고, 이전 판에서는 Assignment Lock이라고 불렀다. 제한이 걸려 있어도 운전자가 할당을 막거나 푸는 것은 된다.

할당 화면의 모양은 VT가 정한다. 같은 입력 유닛에 할당되고 제한이 걸린 기능들을 한 묶음으로 보여 주고, 묶음째 할당하거나 할당하지 않게 해도 된다. 종류가 맞아 할당할 수 있는 입력과 기능만 보여 주는 필터를 두어도 된다.

#### 입력 잠금

실수로 건드린 조작구 때문에 작업기가 움직이는 일을 막으려고, 버전 6부터는 입력을 잠글 수 있다. 잠금 장치는 입력 하나만 잠글 수도 있고, 조이스틱의 모든 입력을 한꺼번에 잠그는 스위치처럼 여럿을 함께 잠글 수도 있다. 잠그고 푸는 방법은 제조사가 정하며, 지금 잠겨 있는지를 운전자가 볼 수 있게 하는 것이 권장된다. 잠긴 상태는 Auxiliary Input Type 2 Status에 실어 알린다(J.7.9).

### 입력의 종류와 상태 보고 (J.2)

입력은 별도 장치에 있어도 되고 VT에 달려 있어도 된다. 손으로 만지는 물건이 아니어도 되지만, 운전자가 언제든 쓸 수 있어야 한다. 값을 나타내는 방법에 따라 다음과 같이 나뉜다.

- Boolean 입력은 켜짐과 꺼짐 두 상태만 있는 버튼이나 스위치다. 한번 켜면 그대로 남는 **래치**(latched)와, 운전자가 누르고 있는 동안만 켜지는 **비래치**(non-latched)가 있다. 비래치는 모멘터리(momentary)라고도 한다.
- 아날로그 입력은 조이스틱이나 다이얼처럼 값이 이어지는 조작구다. 지금 값이 전체 범위의 몇 %인지를 언제나 비율로 알리며, `(값 - 최솟값) / (최댓값 - 최솟값) × 100`으로 셈한다.
- 엔코더 입력은 지금까지 센 카운트를 알린다.
- 앞의 것들을 합친 조합형 입력도 있다.

자세한 종류는 J.4.6에 있다.

입력 유닛은 VT가 켜 준 입력의 상태만 보낸다(learn mode에서는 모두 보낸다, J.8). 켜진 입력마다 1초에 한 번씩 보내고, 값이 바뀌면 바로 보낸다. 다만 같은 입력의 메시지 사이에는 적어도 50 ms를 두어야 하므로 입력 하나가 1초에 20번까지 보낼 수 있다. 비래치 Boolean 입력을 누르고 있는 동안에는 200 ms마다 보낸다. 이 메시지는 모든 Working Set에 보내며 확인 응답은 없다.

확인 응답이 없으니 중간의 변화를 놓칠 수도 있다. 값이 입력 유닛이 보낼 수 있는 것보다 빨리 바뀌거나, Working Set이 메시지 하나를 받지 못하는 경우다. 놓친 변화가 있는지 알아내는 것은 기능 Working Set의 책임이다. 그래서 일부 종류에는 상태가 바뀐 횟수를 센 값이 함께 실린다. 이 횟수가 한꺼번에 2 이상 늘어 있으면 그사이의 변화를 놓쳤다는 뜻이다.

### VT가 여럿일 때 (J.3)

#### 할당은 function instance가 0인 VT에서만 (J.3.1)

네트워크에 VT가 여러 대 있을 때 저마다 할당을 만들면 서로 어긋날 수 있다(추론). 그래서 할당을 만들고 검증하는 일은 function instance가 0인 VT 한 대에서만 해야 한다. function instance는 같은 종류의 장치끼리 구별하려고 NAME에 넣는 번호다. VT가 한 대뿐일 때도 이 규칙을 따른다. VT가 켜지는 데 걸리는 시간 때문에 생기는 문제를 피하려는 것이다.

나머지 VT와 Working Set은 다음과 같이 동작한다.

- 운전자가 function instance가 0이 아닌 VT에서 할당 화면을 열려고 하면, 그 VT는 할당할 수 없다고 알려야 한다.
- function instance가 0이 아닌 VT도 입력과 기능이 든 풀을 받을 수 있다. 이때는 오브젝트를 파싱만 하고, 할당을 만들거나 검증하는 데 쓰면 안 된다. 할당된 상대를 보여 주는 포인터(J.4.7)가 들어 있으면 보여 줄 수 있는 데까지 보여 줘야 한다.
- 그래서 풀을 둘로 나눠 올려야 할 때가 있다. 화면을 1번 VT에 띄우는 Working Set이라면, 전체 풀을 1번 VT에 올리고 입력과 기능이 든 풀을 0번 VT에도 올려야 할당을 쓸 수 있다.
- 다른 VT에 Type 2 오브젝트를 올렸다고 해서 0번 VT에도 꼭 올려야 하는 것은 아니다.
- VT 두 대를 쓰는 Working Set은 두 VT 모두에 Working Set Maintenance를 정해진 주기로 보내야 한다. 연결 관리 규칙은 평소와 같다.

#### function instance가 0인 VT 정하기 (J.3.2)

이 규칙이 통하려면 네트워크에 function instance가 0인 VT가 늘 있어야 한다. 어느 VT를 기본(primary) VT로 삼는지, 그 번호를 어떻게 0으로 정하는지는 [4.6.25](/study/isobus/appendix-iso-part06)에 있다.

### 입력과 기능을 정의하는 오브젝트 (J.4)

#### designator와 레코드의 공통 구조 (J.4.1)

입력과 기능은 그것을 제공하는 Working Set의 오브젝트 풀에 하나씩 정의한다. 오브젝트에는 운전자에게 보여 줄 이름표가 들어 있는데, 이것을 designator라고 한다. 운전자는 입력이나 기능의 designator와 그 Working Set의 designator를 함께 보고 무엇인지 알아본다.

스위치 박스처럼 입력만 제공하는 장치는 화면을 만들지 않아도 된다. Working Set 오브젝트 하나와 Auxiliary Input 오브젝트들만 든 작은 풀이면 된다. 풀을 올리는 방법은 다른 풀과 같아서 TP로 보낸다([부속서 C](/study/isobus/appendix-iso-part06-commands)).

기능 Working Set은 제공하는 기능의 수만큼 입력 유닛을 다룰 수 있는 것이 좋다. 기능이 12개를 넘으면 입력 유닛을 적어도 12개는 다룰 수 있어야 한다.

Type 1 오브젝트인 타입 29와 30은 버전 3에서 폐기되었다. 옛 Working Set과 호환하려고 버전 3 이상인 VT도 이 둘을 파싱하고 검증해야 하지만, 할당에는 쓰지 않는다. 버전 3 이상인 Working Set은 이 둘을 쓰면 안 된다.

네 오브젝트는 모두 레코드의 끝에 designator를 이루는 오브젝트들을 나열한다. 그림, 도형, 출력 필드 같은 것을 6바이트 묶음으로 하나씩 적는다.

| 묶음 안의 바이트 | 내용 | 값 |
|---|---|---|
| 1, 2 | 오브젝트의 ID | 0~65534 |
| 3, 4 | X 위치 | -32768~32767 |
| 5, 6 | Y 위치 | -32768~32767 |

위치는 designator의 왼쪽 위 모서리에서 오브젝트의 왼쪽 위 모서리까지를 픽셀로 잰 값이다. designator는 Soft Key designator의 크기([4.5.3](/study/isobus/appendix-iso-part06)) 안에 들어가야 하며, 벗어난 부분은 VT가 잘라 낸다.

아래의 표에서 AID는 속성마다 붙은 번호다. 대괄호로 감싼 번호의 속성은 읽기만 할 수 있고, 감싸지 않은 것은 Change Attribute로 바꿀 수도 있다. 번호가 없는 칸에는 `-`를 적었다. 네 오브젝트 모두 이벤트는 일으키지 않는다.

#### Auxiliary Function Type 1 (J.4.2)

버전 2에서 기능을 정의하던 오브젝트다. VT는 이 속성을 보고 할당 규칙을 지켜야 한다. 이를테면 Boolean 기능에는 그에 맞는 Boolean 입력만 할당해야 한다. 이 오브젝트에 쓸 수 있는 명령은 Get Attribute Value뿐이다.

| 바이트 | 속성 | AID | 값 |
|---|---|---|---|
| 1, 2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 29 |
| 4 | Background colour | - | 0~255 |
| 5 | Function type | - | 0~2 |
| 6 | designator 오브젝트의 수 | - | 1~255 |
| 7부터 | designator 오브젝트 묶음 | - | 6바이트씩 반복 |

Function type은 0이 래치 Boolean, 1이 아날로그, 2가 비래치 Boolean이다.

#### Auxiliary Function Type 2 (J.4.3)

버전 3부터 기능을 정의하는 오브젝트다. 기능의 종류와 할당 조건을 Function attributes 한 바이트에 모아 적는다.

| 바이트 | 속성 | AID | 값 |
|---|---|---|---|
| 1, 2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 31 |
| 4 | Background colour | 1 | 0~255 |
| 5 | Function attributes | [2] | 아래의 비트 |
| 6 | designator 오브젝트의 수 | - | 1~255 |
| 7부터 | designator 오브젝트 묶음 | - | 6바이트씩 반복 |

Function attributes의 비트는 다음과 같다.

| 비트 | 속성 | 뜻 |
|---|---|---|
| 0~4 | Auxiliary function type | 기능의 종류(J.4.6) |
| 5 | Critical Control | 1이면 안전에 중요한 기능 |
| 6 | Assignment Restriction | 1이면 선호 할당대로만 할당 |
| 7 | Single-assignment | 1이면 입력을 혼자 씀 |

Critical Control이 0이면 종류가 맞는 어느 입력에나 할당할 수 있고, 1이면 critical로 표시된 입력에만 할당할 수 있다. 무엇이 critical인지는 트랙터와 자주식 농업 기계의 조작구를 다루는 ISO 15077이 정한다.

Assignment Restriction이 0이면 운전자와 Preferred Assignment command(J.7.7)가 모두 할당할 수 있고, 둘이 다르면 운전자가 정한 것이 앞선다. 1이면 Preferred Assignment command에 적힌 대로만 할당할 수 있다. 할당을 푸는 것은 1일 때도 된다.

Single-assignment가 0이면 입력 하나를 다른 기능과 함께 써도 되고, 1이면 그러면 안 된다.

쓸 수 있는 명령은 Change Background Colour, Change Child Location, Change Child Position, Change Attribute, Get Attribute Value다.

#### Auxiliary Input Type 1 (J.4.4)

버전 2에서 입력을 정의하던 오브젝트다. Type 1 기능 오브젝트와 거의 같지만 입력 번호(Input ID)가 더 있다. 입력 유닛은 상태 메시지(J.7.4)에 이 번호를 적어 어느 입력인지 알린다.

| 바이트 | 속성 | AID | 값 |
|---|---|---|---|
| 1, 2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 30 |
| 4 | Background colour | - | 0~255 |
| 5 | Function type | - | 0~2, J.4.2와 같음 |
| 6 | Input ID | - | 0~250 |
| 7 | designator 오브젝트의 수 | - | 1~255 |
| 8부터 | designator 오브젝트 묶음 | - | 6바이트씩 반복 |

쓸 수 있는 명령은 Change Child Location과 Get Attribute Value다.

#### Auxiliary Input Type 2 (J.4.5)

버전 3부터 입력을 정의하는 오브젝트다. 레코드의 배치, AID, 쓸 수 있는 명령은 모두 Auxiliary Function Type 2와 같다. 다른 것은 Type이 32라는 점과 Function attributes의 뜻이다.

| 비트 | 속성 | 뜻 |
|---|---|---|
| 0~4 | Auxiliary function type | 입력의 종류(J.4.6) |
| 5 | Critical Control | 1이면 critical 기능에도 쓸 수 있음 |
| 6 | 예약 | 0 |
| 7 | Single-assignment | 1이면 기능 하나에만 할당 |

Critical Control이 0이면 ISO 15077에서 critical이 아닌 조작구라는 뜻이라, critical 기능을 움직이면 안 된다. Single-assignment가 0이면 기능 여러 개에 함께 할당해도 된다.

#### 입력과 기능의 종류 (J.4.6)

입력을 기능에 할당하려면 둘의 종류가 정확히 같아야 한다. 운전자가 할당했든 Working Set이 할당했든, 종류가 같은지는 VT가 확인해야 한다. 입력은 ISO 15077이 정한 조작구의 요건도 지켜야 한다.

종류에 따라 상태 메시지(J.7.9)에 실리는 두 값, Value 1과 Value 2의 뜻이 달라진다. 켜고 끄는 조작구는 여섯 가지다. 2단은 위치가 둘인 스위치(SPDT)이고, 3단은 가운데가 꺼짐이고 양쪽이 켜짐인 스위치다.

| 종류 | 이름 | 조작구 | Value 1 |
|---:|---|---|---|
| 0 | Boolean, 래치 | 2단, 위치를 지킴 | 0, 1 |
| 2 | Boolean, 비래치 | 2단, 놓으면 꺼짐 | 0, 1, 2 |
| 5 | Dual Boolean, 모두 래치 | 3단, 위치를 지킴 | 0, 1, 4 |
| 6 | Dual Boolean, 모두 비래치 | 3단, 놓으면 가운데 | 0, 1, 2, 4, 8 |
| 7 | Dual Boolean, 위만 래치 | 3단, 아래만 되돌아옴 | 0, 1, 4, 8 |
| 8 | Dual Boolean, 아래만 래치 | 3단, 위만 되돌아옴 | 0, 1, 2, 4 |

이름의 래치는 원어로 Latching, 비래치는 Non-Latching(Momentary)이다. Value 1의 숫자는 여섯 가지에서 모두 같은 뜻으로 쓰인다.

| Value 1 | 2단 스위치 | 3단 스위치 |
|---:|---|---|
| 0 | 꺼짐(뒤, 아래, 왼쪽, 누르지 않음) | 꺼짐(가운데) |
| 1 | 켜짐(앞, 위, 오른쪽, 누름) | 앞, 위, 오른쪽이 켜짐 |
| 2 | 누르고 있음 | 앞, 위, 오른쪽을 잡고 있음 |
| 4 | 쓰지 않음 | 뒤, 아래, 왼쪽이 켜짐 |
| 8 | 쓰지 않음 | 뒤, 아래, 왼쪽을 잡고 있음 |

2와 8은 비래치인 쪽에만 있다. 래치인 쪽은 켜진 채로 남으므로 1이나 4가 그대로 이어진다. 비래치인 종류 2는 값을 늘리는 단추에, 종류 6은 올리기와 내리기나 늘리기와 줄이기에 쓰기 좋다.

여섯 가지 모두 Value 2에는 전원이 들어온 뒤 꺼짐에서 켜짐으로 넘어간 횟수가 실린다. 켜짐에서 잡고 있음으로 넘어간 것은 세지 않으며, `0xFFFF` 다음은 0이다.

위치가 이어지는 아날로그 조작구는 다섯 가지다.

| 종류 | 이름 | 놓았을 때 | Value 2 |
|---:|---|---|---|
| 1 | Analogue, 위치 유지 | 그 자리에 머무름 | `0xFFFF` |
| 3 | Analogue, 50 % 복귀 | 가운데로 돌아옴 | `0xFFFF` |
| 4 | Analogue, 0 % 복귀 | 0 %로 돌아옴 | `0xFFFF` |
| 9 | Combined Analogue, 50 % 복귀 | 가운데로 돌아옴 | 끝에서 걸린 횟수 |
| 10 | Combined Analogue, 위치 유지 | 그 자리에 머무름 | 끝에서 걸린 횟수 |

Value 1에는 위치가 실린다. 0 %는 뒤, 아래, 왼쪽, 반시계 방향의 끝이고 100 %(`0xFAFF`)는 앞, 위, 오른쪽, 시계 방향의 끝이다. 종류 3은 가운데에서 양쪽으로 움직여 왼쪽과 오른쪽을 조작하는 데 맞고, 종류 4는 한쪽으로만 움직여 값을 늘리는 데 맞는다.

종류 9와 10은 3과 1에 양 끝에서 걸리는 래치를 더한 것이다. 앞 끝에서 걸리면 Value 1이 `0xFB00`, 뒤 끝에서 걸리면 `0xFB01`이 된다. Value 2는 전원이 들어온 뒤 걸리지 않은 상태에서 걸린 상태로 넘어간 횟수이고, 역시 `0xFFFF` 다음이 0이다.

나머지는 축이 둘인 조작구와 엔코더다.

| 종류 | 이름 | Value 1 | Value 2 |
|---:|---|---|---|
| 11 | Quadrature Boolean, 비래치 | 방향 비트 | 켜진 횟수 |
| 12 | Quadrature Analogue, 위치 유지 | 앞뒤(위아래) 위치 | 좌우 위치 |
| 13 | Quadrature Analogue, 50 % 복귀 | 앞뒤(위아래) 위치 | 좌우 위치 |
| 14 | Bidirectional Encoder | 지금의 카운트 | 한 바퀴의 카운트 |
| 15~30 | 예약 | - | - |
| 31 | 할당을 제거하는 명령에만 씀 | - | - |

종류 12와 13은 아날로그 축 두 개를 직각으로 놓은 것이다. 축마다 가운데가 50 %이고, Value 1은 뒤나 아래가 0 %, 앞이나 위가 100 %다. Value 2는 왼쪽이 0 %, 오른쪽이 100 %다. 종류 14는 늘어나는 방향으로 돌리면 카운트가 커지고 반대로 돌리면 작아진다. 카운트는 0부터 `0xFFFF`까지 가면 0으로 넘어간다. 한 바퀴의 카운트(Calibration)는 1~`0xFFFF`의 고정된 값이다.

종류 11은 놓으면 가운데로 돌아오는 3단 스위치 두 개를 직각으로 놓은 것이다. Value 1의 비트를 둘씩 묶어 네 방향의 상태를 나타낸다.

| 비트 | 방향 |
|---|---|
| 1, 0 | 앞이나 위 |
| 3, 2 | 뒤나 아래 |
| 5, 4 | 오른쪽 |
| 7, 6 | 왼쪽 |

두 비트의 값은 00이 꺼짐, 01이 막 켜짐, 10이 잡고 있음이고 11은 예약이다. Value 2는 어느 방향이든 꺼짐에서 켜짐으로 넘어간 횟수이며, 세는 방법은 앞의 스위치들과 같다. 비트를 합치면 대각선도 나타낼 수 있다. 가운데에서 곧장 움직였을 때와 그 자리에 잡고 있을 때의 Value 1을 십진수로 적으면 다음과 같다.

| 방향 | 막 움직였을 때 | 잡고 있을 때 |
|---|---:|---:|
| 위 | 1 | 2 |
| 오른쪽 위 | 17 | 34 |
| 오른쪽 | 16 | 32 |
| 오른쪽 아래 | 20 | 40 |
| 아래 | 4 | 8 |
| 왼쪽 아래 | 68 | 136 |
| 왼쪽 | 64 | 128 |
| 왼쪽 위 | 65 | 130 |

한 방향을 잡고 있다가 대각선으로 옮기면, 잡고 있던 방향은 10으로 남고 새 방향만 01이 된다. 이를테면 오른쪽을 잡고 있던 32에서 오른쪽 아래로 옮기면 아래의 4가 더해져 36이 되고, 그대로 잡고 있으면 40이 된다.

| 옮겨 간 대각선 | 위나 아래를 잡고 있다가 | 왼쪽이나 오른쪽을 잡고 있다가 |
|---|---:|---:|
| 오른쪽 위 | 18 | 33 |
| 오른쪽 아래 | 24 | 36 |
| 왼쪽 아래 | 72 | 132 |
| 왼쪽 위 | 66 | 129 |

#### Auxiliary Control Designator Type 2 Object Pointer (J.4.7)

입력 유닛의 화면에 이 버튼이 지금 무엇을 움직이는지 보여 주고 싶어도, 그 기능의 designator는 다른 Working Set의 풀에 있다. 타입 33인 이 포인터를 Data Mask에 놓아 두면 VT가 그 자리에 할당된 상대의 designator를 그려 준다. 서로 다른 Working Set의 오브젝트를 한 화면에 모아 그리는 특별한 포인터다. 기능 쪽 화면에서 자기를 움직이는 입력을 보여 줄 때도 쓴다.

| 바이트 | 속성 | AID | 값 |
|---|---|---|---|
| 1, 2 | Object ID | - | 0~65534 |
| 3 | Type | [0] | 33 |
| 4 | Pointer Type | [1] | 0~3 |
| 5, 6 | Auxiliary Object ID | 2 | 0~65534, NULL |

크기는 레코드에 적지 않으며 Soft Key designator의 크기와 같다. 쓸 수 있는 명령은 Change Attribute와 Get Attribute Value이고, 이벤트는 없다.

무엇을 그릴지는 Pointer Type이 정한다. 입력 AI1이 기능 AF1에 할당되어 있다면 풀마다 다음의 designator가 보인다.

| Pointer Type | 그리는 것 | AF1의 풀에서 | AI1의 풀에서 |
|---:|---|---|---|
| 0 | Byte 5, 6이 가리키는 것 | AF1 | AI1 |
| 1 | 그것에 할당된 상대 | AI1 | AF1 |
| 2 | 이 풀의 Working Set | AF1의 Working Set | AI1의 Working Set |
| 3 | 할당된 상대의 Working Set | AI1의 Working Set | AF1의 Working Set |

Pointer Type이 2면 Byte 5, 6은 NULL이어야 한다. 나머지에서 Byte 5, 6이 NULL이면 아무것도 그리지 않아야 한다.

Pointer Type 0과 2는 자기 풀의 오브젝트를 가리키므로 언제나 그릴 수 있다. 1과 3은 할당된 상대가 있어야 그릴 수 있어서, 상황마다 VT가 할 일이 정해져 있다.

- 상대가 하나면 그 designator를 그려야 한다.
- 상대가 없으면 할당이 없다는 것을 나타내야 한다.
- 입력 하나에 기능이 여럿 할당되어 있으면, 먼저 여럿이라는 것만 나타내고 운전자가 고르면 펼쳐서 모두 보여 줘야 한다. 펼친 화면에는 Pointer Type이 1이면 Working Set과 기능의 designator를 함께, 3이면 Working Set의 designator만 보인다. 같은 Working Set이 여러 번 할당되었으면 그 수만큼 되풀이한다.
- function instance가 0이 아닌 VT는 할당을 만들 수도, 할당 정보를 볼 수도 없다. 그래서 할당이 있을 수 있지만 여기서는 보여 줄 수 없다는 것을 나타내야 한다. 이 표시가 화면에 나타나는 것이 싫으면 Working Set이 포인터를 숨겨도 된다.

이런 표시의 모양은 VT가 정한다. 이를테면 할당이 없으면 X, 여럿이면 ++++, 알 수 없으면 ?를 그릴 수 있다.

운전자가 골라서 펼쳐 볼 수 있다는 점은 Input List와 비슷하다([4.6.17](/study/isobus/appendix-iso-part06)). VT는 운전자가 이 포인터를 펼쳐 볼 수단을 제공해야 하고, 펼친 화면에는 관련된 Working Set의 designator와 입력이나 기능의 designator를 짝지어 보여 줘야 한다. 다만 보여 주기만 하는 오브젝트라서 다음은 Input List와 다르다.

- 운전자도 Working Set도 값을 고를 수 없다.
- Change Numeric Value 명령을 보내지 않는다.
- 켜거나 끌(enable, disable) 수 없다.

### 자동 할당 (J.5)

전원을 켤 때마다 운전자가 조작구를 하나씩 다시 이어야 한다면 번거롭다. 그래서 기능 Working Set이 저장해 둔 선호 할당을 보내면 VT가 검사해서 이어 준다. 할당 절차는 첫 Preferred Assignment command(J.7.7)를 받으면 시작하고, 그 뒤로는 다음 때마다 되풀이한다.

- 풀이 고쳐져 할당에 쓰인 입력이나 기능 오브젝트가 바뀌었고, 그 때문에 할당이 맞지 않게 된 때
- 할당을 바꾸는 유효한 Preferred Assignment command를 받은 때
- 할당에 쓰인 오브젝트가 든 풀이 지워지거나 통신이 끊겨 사라진 때

VT는 Preferred Assignment command를 받으면 검증하고 바로 응답해야 한다. 오류가 하나라도 있으면 명령 전체를 무시하고 응답에 오류 코드를 적으며, 할당 절차도 하지 않아야 한다. 입력 유닛의 NAME이 맞지 않거나, 모델과 버전을 나타내는 번호(Model Identification Code)가 다르거나, Object ID가 잘못된 것이 그런 오류다.

VT는 받은 선호 할당을 운전자에게 알리고, 운전자가 할당을 바꾸거나 전부 또는 일부를 미루게 해도 된다. 절차를 시작하기 전에 운전자의 확인을 받아도 된다(ISO 15077).

function instance가 0인 VT는 다음 단계를 모두 거쳐야 한다.

1. 입력을 제공하는 Working Set을 찾는다. 풀에 Auxiliary Input 오브젝트가 하나라도 있으면 입력 유닛이다.
2. 입력마다 종류와 designator를 알아내고, 입력 유닛의 designator도 알아낸다. VT가 스스로 입력을 제공하면 자기와 자기 입력의 designator를 정한다.
3. 기능을 제공하는 Working Set을 찾는다. 풀에 Auxiliary Function 오브젝트가 하나라도 있으면 기능 Working Set이다.
4. 기능마다 종류와 designator를 알아내고, 기능 Working Set의 designator도 알아낸다. VT가 스스로 기능을 제공하면 자기와 자기 기능의 designator를 정한다.
5. Preferred Assignment command를 받아 시작한 절차라면, 명령에 적힌 기능은 할당하라는 뜻으로 읽고 적히지 않은 기능은 할당을 제거하라는 뜻으로 읽는다.
6. 새로 하려는 할당과 이미 있는 할당을 함께 살펴 충돌을 찾는다.
7. 충돌한 할당마다 기능 Working Set Master에 NULL을 담은 Auxiliary Assignment Type 2 command(J.7.5)를 보내 제거한다. 운전자에게는 할당이 제거되었으니 할당 화면에서 다시 해야 한다고 알린다.
8. 충돌하지 않은 할당마다 입력 유닛의 Master에 Auxiliary Input Status Type 2 Enable command(J.7.11)를 보내 그 입력의 상태 메시지를 켠다. 이어서 기능 Working Set Master에 Auxiliary Assignment Type 2 command를 보낸다.
9. 할당이 없는 기능마다 NULL을 담은 Auxiliary Assignment Type 2 command를 보낸다.
10. 할당이 없는 입력마다 Auxiliary Input Status Type 2 Enable command를 보내 상태 메시지를 끈다.

6단계에서 충돌로 보는 것은 일곱 가지다.

- 입력과 기능의 종류가 다르다.
- 기능의 Single-assignment가 1인데, 그 입력이 다른 기능에도 할당되어 있거나 할당될 참이다.
- 입력의 Single-assignment가 1인데, 기능 여러 개에 할당되어 있거나 할당될 참이다.
- 기능의 Assignment Restriction이 1인데, 선호 할당에 적힌 입력이 아니다.
- 기능의 Critical Control은 1인데 입력의 Critical Control은 0이다.
- 기능 하나를 입력 여러 개에 할당하려 한다.
- 할당된 입력이나 기능이 든 풀이 지워지거나 통신이 끊겨 사라졌다.

8단계의 할당 명령은 그 할당이 어디서 나왔는지에 따라 보내는 방법이 다르다. 명령에는 받은 할당을 선호 할당으로 저장할지 알리는 Preferred Assignment 비트가 있다.

| 할당이 나온 곳 | 이미 보낸 명령이면 | Preferred Assignment 비트 |
|---|---|---|
| Preferred Assignment command | 다시 보내지 않는 것이 좋음 | 1, 저장하지 않음 |
| 운전자의 조작 | 다시 보내야 함 | 0, 저장함 |

운전자가 할당을 풀어서 9단계의 명령을 보낼 때도 이 비트는 0이다. 상태 메시지를 켜고 끄는 명령(8단계와 10단계)은 이미 보냈으면 다시 보내지 않는 것이 좋다.

할당하고 충돌을 찾는 순서는 VT가 정한다. Object ID의 크기나 Preferred Assignment command에 적힌 순서로 짐작할 수 없다.

기능 Working Set Master는 자기 기능이 할당되어 있는지 계속 살펴야 한다. 작업하는 상태(Working State)에 들어갔는데 제대로 동작하는 데 필요한 기능이 다 할당되어 있지 않으면 알맞은 조치를 해야 한다. 이를테면 VT의 할당 화면에서 할당해야 한다고 운전자에게 알릴 수 있다.

### 수동 할당 (J.6)

초기화가 끝난 뒤에는 운전자가 언제든 할당 화면에서 할당을 만들고 바꿀 수 있다. 화면과 조작 방법은 VT가 정하고, function instance가 0인 VT에만 해당한다. 운전자가 끼어든다는 점만 다를 뿐 하는 일은 자동 할당과 같다. 할당할 수 있는 조건은 다음과 같다.

- 기능 Working Set이 보낸 유효한 Preferred Assignment command를 받기 전에는, 그 Working Set의 기능을 수동으로 할당하게 두면 안 된다.
- 입력 하나를 기능 여러 개에 할당할 수 있다. 다만 기능이나 입력의 Single-assignment가 1이면 하나에 하나만 이어야 한다.
- 기능 하나를 입력 여러 개에 할당할 수는 없다.
- 기능은 Assignment Restriction에 어긋나지 않는 한 종류가 맞는 어느 입력에나 할당할 수 있다. 기능의 Critical Control이 1일 때는 critical 입력이어야 한다.
- 입력은 종류가 같은 기능에만 할당해야 한다.

운전자가 할당을 고르면 VT는 입력 유닛에 Auxiliary Input Status Type 2 Enable command를 보내 상태 메시지를 켠다. 그리고 그 입력에 할당된 기능마다 기능 Working Set Master에 Auxiliary Assignment Type 2 command를 보내야 한다. 이미 할당되어 있던 기능은 뺀다. 두 명령 모두 받은 쪽이 확인 응답을 보내야 한다.

기능 Working Set Master는 이 할당을 새 선호 할당으로 저장해야 한다. 입력 유닛의 구성이 달라져도 맞출 수 있도록 선호 할당을 여러 벌 저장할 자리를 더 두어도 된다. 저장을 언제 확정할지는 Working Set이 정한다. 할당 명령을 받은 때, 키를 끈 때, 전원이 끊기는 때, 전용 화면의 버튼을 누른 때 등을 고를 수 있다.

저장한 선호 할당은 다른 장치에서도 살려 쓸 수 있다. File Server에 저장해 두면 기능이 같다고 볼 수 있는 다른 Working Set(Functionally Identical Working Set)으로 옮길 수 있어, 장비가 바뀌어도 조작이 같아진다. 입력 유닛이 바뀐 경우도 비슷하다. 전에 할당했던 유닛과 기능이 같고 Model Identification Code까지 같은 유닛이면, 그 유닛에 맞춰 Preferred Assignment command를 바꿔 보내도 된다(J.7.7).

할당을 취소하는 방법은 셋이다. 그 기능에 다른 입력을 할당해 덮어쓰거나, NULL을 할당해 비워 두거나, Working Set의 전원을 끈다. 앞의 두 방법에서는 VT가 기능 Working Set에 Auxiliary Assignment Type 2 command를 보내야 한다. 그 입력에 할당된 다른 기능이 없으면 Auxiliary Input Status Type 2 Enable command로 입력의 상태 메시지도 꺼야 한다. 이때도 두 명령 모두 확인 응답이 있어야 한다.

자동 할당부터 운전자가 할당을 풀 때까지 오가는 메시지를 차례로 이으면 다음과 같다.

![입력 유닛의 Maintenance와 풀 업로드, 선호 할당, 할당 처리, Status 송신, 운전자의 해제가 차례로 이어지는 시퀀스](/images/study-isobus/17-aux-assignment-sequence-light.png)
![입력 유닛의 Maintenance와 풀 업로드, 선호 할당, 할당 처리, Status 송신, 운전자의 해제가 차례로 이어지는 시퀀스](/images/study-isobus/17-aux-assignment-sequence-dark.png)

입력 유닛은 풀을 올리는 동안 Maintenance의 상태를 0으로 보내다가 준비가 끝나면 1로 바꾼다. 이것을 본 기능 Working Set이 선호 할당을 보내고, VT는 충돌을 검사한 뒤 입력의 상태 메시지를 켜고 기능에 할당을 알린다. 운전자가 할당을 풀면 기능에 NULL을 할당하고 입력의 상태 메시지를 끈다.

## 보조 입력의 메시지와 learn mode (부속서 J.7, J.8)

### 메시지 목록과 공통 규칙 (J.7.1)

보조 입력의 메시지는 function 32~39다. 응답은 같은 function을 쓰고 PGN만 반대 방향이다.

| function | 메시지 | 보내는 쪽 | PGN |
|---:|---|---|---|
| 32(`0x20`) | Auxiliary Assignment Type 1 | VT | VT to ECU |
| 33(`0x21`) | Auxiliary Input Type 1 status | 입력 유닛 | VT to ECU |
| 34(`0x22`) | Preferred Assignment | 기능 Working Set | ECU to VT |
| 35(`0x23`) | Auxiliary Input Type 2 Maintenance | 입력 유닛 | ECU to VT |
| 36(`0x24`) | Auxiliary Assignment Type 2 | VT | VT to ECU |
| 37(`0x25`) | Auxiliary Input Status Type 2 Enable | VT | VT to ECU |
| 38(`0x26`) | Auxiliary Input Type 2 Status | 입력 유닛 | VT to ECU |
| 39(`0x27`) | Auxiliary Capabilities | 어느 CF든 | ECU to VT |

33, 35, 38은 입력 유닛이 모두에게 보내는 메시지이고 응답이 없다. 이 가운데 33과 38은 입력 유닛이 보내는데도 VT to ECU에 실린다. 값을 읽는 쪽이 기능 Working Set이기 때문으로 보인다(추론). 그러니 로그에서 PGN의 이름만 보고 VT가 보냈다고 여기지 말고 보낸 주소를 확인해야 한다. 38은 learn mode에서만 ECU to VT로 바뀌어 VT에게 간다(J.7.9).

34, 36, 37은 할당을 바꾸는 명령이라, 보낸 쪽이 확인 응답을 기다린 뒤에 다음 일을 해야 한다. 응답이 2 s 안에 오지 않으면 명령을 다시 보내고, 세 번 실패하면 운전자에게 알려야 한다.

| 명령 | 응답 전에 하면 안 되는 일 | 세 번 실패하면 알릴 것 |
|---|---|---|
| Preferred Assignment | 다른 명령 보내기 | 기능을 쓸 수 없음 |
| Auxiliary Assignment Type 2 | 같은 Working Set에 다른 입력 할당 | 기능을 쓸 수 없음 |
| Status Type 2 Enable | 그 입력에 기능 할당 | 입력을 쓸 수 없음 |

### Type 1 메시지 (J.7.2~J.7.4)

버전 2 장치의 메시지를 알아볼 수 있도록 남겨 둔 것이다. 버전 3 이상인 VT는 이 메시지를 보내지도 쓰지도 않는다. 버전 3 이상인 Working Set은 Type 1의 응답과 상태를 보내면 안 된다.

버전 2의 VT는 입력을 할당할 때 Auxiliary Assignment Type 1 command를 보낸다. 응답의 배치도 같다.

| 바이트 | 내용 |
|---|---|
| 1 | function 32(`0x20`) |
| 2 | 입력 유닛의 주소 |
| 3 | 입력 번호(0~250). `0xFF`면 할당 없음(NULL) |
| 4, 5 | 기능의 Object ID |
| 6~8 | 예약 |

버전 2의 입력 유닛은 Auxiliary Input Type 1 status로 입력의 상태를 모두에게 알린다. 1초에 한 번, 그리고 값이 바뀔 때 보내며 1초에 5번까지다.

| 바이트 | 내용 |
|---|---|
| 1 | function 33(`0x21`) |
| 2 | 입력 번호(0~250) |
| 3, 4 | 아날로그 값. Boolean 입력이면 `0xFFFF` |
| 5, 6 | 전원이 들어온 뒤 켜진 횟수. 아날로그 입력이면 0 |
| 7 | 0 꺼짐, 1 켜짐, 2 누르고 있음(비래치). 아날로그 입력이면 `0xFF` |
| 8 | 예약 |

Type 1은 입력을 주소와 번호로 가리키고, 뒤에 나오는 Type 2는 NAME과 Object ID로 가리킨다. 주소는 전원을 켤 때마다 바뀔 수 있지만 NAME은 그 장치에 붙어 있으므로, 저장해 둔 할당을 다시 찾아 쓰려면 NAME이 있어야 한다(추론).

### Auxiliary Assignment Type 2 command (J.7.5)

VT가 기능 Working Set Master에 보내 할당을 만들거나 바꾸거나 제거하는 명령이다. 길이가 14바이트라 TP로 나눠 보낸다.

| 바이트 | 내용 |
|---|---|
| 1 | function 36(`0x24`) |
| 2~9 | 입력 유닛의 NAME. 제거할 때는 여덟 바이트 모두 `0xFF` |
| 10 | 플래그 |
| 11, 12 | 입력의 Object ID. 제거할 때는 `0xFFFF` |
| 13, 14 | 기능의 Object ID. `0xFFFF`면 할당된 모든 기능 |

Byte 10의 플래그에는 두 가지가 들어 있다.

| 비트 | 이름 | 값 |
|---|---|---|
| 7 | Preferred Assignment | 0 저장함, 1 저장하지 않음 |
| 6, 5 | 예약 | 0 |
| 4~0 | Auxiliary function type | 입력의 종류. 제거할 때는 `0x1F` |

Preferred Assignment 비트는 기능 Working Set이 이 할당을 새 선호 할당으로 저장할지 알린다. 운전자가 할당을 고르거나 풀어서 보내는 명령이면 0이고(J.5), 그 밖에는 1이다. 특히 입력 유닛이 비정상 종료되었거나 통신에 오류가 난 것처럼 오류 때문에 보내는 명령에서는 반드시 1이어야 한다. 잠깐의 오류로 저장해 둔 선호 할당까지 지워지는 일을 막으려는 것으로 보인다(추론).

할당을 제거하는 명령은 두 가지 모양만 쓸 수 있다. 둘 다 NAME, 종류, 입력의 Object ID를 표에 적은 제거용 값으로 채우고, 기능의 Object ID만 다르다. 기능의 ID를 적으면 그 기능 하나의 할당을 제거하고, `0xFFFF`를 적으면 그 Working Set에 할당된 입력을 모두 제거한다. 제거하면서 저장하지 말라고 알리면 Byte 10은 `0x9F`가 된다. 그러니 받는 쪽은 Byte 10을 통째로 `0x1F`와 비교하지 말고 Bit 4~0만 떼어 봐야 한다.

기능의 입력을 다른 것으로 바꿀 때는 앞의 할당을 먼저 제거해도 되고, 새 입력을 곧바로 할당해도 된다. 어느 쪽이든 할당 화면은 종류가 같은 입력과 기능만 이을 수 있게 해야 한다.

할당을 받는 기능은 그 순간 조작구가 어떤 상태인지 따져 보는 것이 좋다. 조작구의 위치와 기능의 상태가 서로 맞지 않을 수 있고, 이것을 푸는 책임은 기능에 있다. 주차 브레이크를 예로 들면, 브레이크가 채워져 있는데 새로 할당된 조작구는 이미 풀림 위치에 있을 수 있다. 조작구가 채우라는 신호를 보낸 적이 없는데 풀라는 신호만 보고 브레이크를 풀면 위험하다. 그래서 Alarm Mask로 운전자의 확인을 받거나, 조작구를 한 번 채움 위치로 옮기게 한 뒤에야 풀라는 신호를 따르도록 만들 수 있다.

### Auxiliary Assignment Type 2 response (J.7.6)

기능 Working Set은 할당 명령을 받은 뒤 1 s 안에 응답해야 한다.

| 바이트 | 내용 |
|---|---|
| 1 | function 36(`0x24`) |
| 2, 3 | 기능의 Object ID |
| 4 | 오류 코드. 0이면 오류 없음 |
| 5~8 | 예약 |

Byte 4의 Bit 0이 1이면 할당을 받아들이지 않았다는 뜻이다. Bit 1은 버전 5까지 이미 같은 입력에 할당되어 있다는 뜻이었고, 버전 6부터는 예약이라 0이다. 버전 5 이하에서도 이것은 오류가 아니므로 이 비트를 보고 동작을 바꾸면 안 된다.

기능 Working Set이 할당을 거부하면 VT는 운전자에게 알려야 한다. 그 입력에 할당된 다른 기능이 없으면 입력의 상태 메시지를 꺼도 된다.

### Preferred Assignment command (J.7.7)

기능 Working Set이 저장해 둔 선호 할당을 VT에 알리는 명령이다. 버전 3부터 있고 Type 2 기능에만 쓰며, 기능을 제공하는 Working Set만 보내야 한다. 입력 유닛의 목록 안에 다시 할당의 목록이 들어 있어서 길이가 그때그때 다르다.

| 바이트 | 내용 |
|---|---|
| 1 | function 34(`0x22`) |
| 2 | 입력 유닛의 수 |
| 3~10 | 입력 유닛의 NAME |
| 11, 12 | 입력 유닛의 Model Identification Code |
| 13 | 이 유닛에 할당할 기능의 수 |
| 14, 15 | 기능의 Object ID |
| 16, 17 | 입력의 Object ID |

Byte 14~17의 네 바이트는 Byte 13에 적은 수만큼 되풀이한다. Byte 3부터 시작하는 묶음 전체는 Byte 2에 적은 수만큼 되풀이하며, 표의 바이트 번호는 첫 묶음을 기준으로 적었다.

기능 1과 2를 첫째 유닛에, 기능 3을 둘째 유닛에 할당하는 명령을 바이트로 적으면 다음과 같다. NAME은 자리만 표시했고, 두 유닛의 Model Identification Code는 23과 87이라고 하자.

```text
22                         function 34
02                         입력 유닛 2개
.. .. .. .. .. .. .. ..    첫째 유닛의 NAME
17 00                      Model Identification Code 23
02                         할당 2개
01 00  01 00               기능 1에 입력 1
02 00  07 00               기능 2에 입력 7
.. .. .. .. .. .. .. ..    둘째 유닛의 NAME
57 00                      Model Identification Code 87
01                         할당 1개
03 00  01 00               기능 3에 입력 1
```

모두 36바이트다. 두 유닛에 같은 번호의 입력 1이 있지만, 유닛의 NAME이 앞에 있어서 섞이지 않는다.

이 명령에는 그 Working Set의 할당이 빠짐없이 담긴다. 적지 않은 기능은 할당되지 않은 것이고, 할당되어 있었다면 풀어야 한다. Assignment Restriction이 1인 기능이라면 여기에 적은 것이 유일하게 허용되는 할당이다. 네트워크에 없는 입력 유닛을 적으면 안 된다. 같은 기능의 Object ID가 두 번 나오지 않게 하는 것은 Working Set의 책임이다.

#### 선호하는 입력 유닛을 고르는 기준

어느 입력 유닛을 선호할지는 기능 Working Set이 정해야 한다. 이때 Model Identification Code와 NAME을 따져 볼 수 있다. NAME에서는 Function Instance와 제조사 코드를 포함하고, 장치마다 다른 일련번호(Identity Number)는 뺀다. 이렇게 하면 기능이 같은 다른 입력 유닛도 받아들일 수 있다. 파종기를 다른 트랙터에 연결했을 때, 그 트랙터의 조이스틱이 Function Instance와 제조사 코드와 Model Identification Code까지 같으면 원래 조이스틱 대신 쓰는 식이다.

#### 보내는 때

풀을 올린 뒤에는 이 명령을 한 번 보내야 한다. VT가 이 명령을 받기 전에는 운전자가 수동으로 할당할 수도 없기 때문이다. 그래서 선호 할당이 하나도 없어도 보내야 한다. 처음 보내는 때는 상황에 따라 다르다.

- 선호 할당이 없으면 기다릴 유닛도 없으므로 그대로 보낸다. 입력 유닛의 수를 0으로 적은 명령이 된다(추론).
- 선호하는 입력 유닛이 네트워크에 있으면, 그 유닛의 Auxiliary Input Type 2 Maintenance가 Ready를 알릴 때까지 기다려야 한다(J.7.10). 기다리지 않으면 입력의 Object ID가 유효하지 않다는 오류가 돌아올 수 있다. 다른 선호 유닛까지 찾으려고 더 기다려도 된다.
- 선호하는 입력 유닛이 보이지 않으면, 유닛이 나타나는지 보려고 보내는 것을 미뤄도 된다.

처음 보낸 뒤에는 다음 일이 있을 때만 다시 보낼 수 있고, 일 하나에 한 번만 보내야 한다.

- 없던 선호 입력 유닛이 새로 나타났거나 다시 초기화되었다. 이때도 Ready를 알릴 때까지 기다려야 한다.
- 할당되어 있던 입력 유닛이 네트워크에서 빠졌거나, 지금 있는 유닛이나 다른 유닛으로 다시 구성하려 한다.
- 운전자가 기능 Working Set의 화면에서 다른 선호 할당 세트를 골랐다. 이런 화면을 두는 것은 선택이다.
- 기능 Working Set이 할당에 영향을 줄 만큼 자기 풀을 고쳤다.

명령을 받은 VT는 J.5의 자동 할당을 해야 한다.

### Preferred Assignment response (J.7.8)

VT는 Preferred Assignment command를 받으면 이 응답을 보내야 한다.

| 바이트 | 내용 |
|---|---|
| 1 | function 34(`0x22`) |
| 2 | 오류 코드. 0이면 오류 없음 |
| 3, 4 | 잘못된 할당의 기능 Object ID. 오류가 없으면 NULL |
| 5~8 | 예약 |

오류 코드는 무엇이 잘못되었는지를 비트로 알린다.

| 비트 | 1일 때의 뜻 |
|---:|---|
| 0 | 입력 유닛의 NAME이나 Model Identification Code가 유효하지 않음 |
| 1 | 기능의 Object ID가 유효하지 않음 |
| 2 | 입력의 Object ID가 유효하지 않음 |
| 3 | 같은 기능의 Object ID가 두 번 나옴 |
| 4 | 그 밖의 오류 |

### Auxiliary Input Type 2 Status (J.7.9)

입력 유닛이 입력 하나의 지금 값을 알리는 메시지다. 할당받은 기능은 이 값을 읽고 움직인다.

| 바이트 | 내용 |
|---|---|
| 1 | function 38(`0x26`) |
| 2, 3 | 입력의 Object ID(0~65534) |
| 4, 5 | Value 1 |
| 6, 7 | Value 2 |
| 8 | Operating State |

#### 보내는 때와 끊겼을 때

초기화한 뒤 VT가 켜 주기 전에는 입력 유닛이 이 메시지를 스스로 보내면 안 된다. VT가 켰거나 learn mode(J.8)가 되면 입력마다 1초에 한 번씩 보내고, 값이 바뀌면 바로 보낸다. 같은 입력의 메시지 사이에는 적어도 50 ms를 두어야 하므로 1초에 20번이 한계다.

비래치 Boolean 입력을 누르고 있는 동안에는 200 ms마다 보낸다. 누르고 있는데 메시지가 300 ms 넘게 끊기면 기능 Working Set은 뗀 것으로 처리해야 한다. Soft Key와 버튼에서는 권고였던 규칙(H.2, H.4)이 여기서는 요구다.

입력 여러 개가 한꺼번에 20 Hz로 보내면 이미 혼잡한 버스에 부담이 된다. 그래서 되도록 덜 보내게 만드는 것이 좋다. 이를테면 아날로그 입력은 평균이 그대로인데도 잡음 때문에 값이 오래 떨릴 수 있는데, 이런 떨림까지 매번 보낼 까닭은 없다.

#### 값의 범위

Value 1과 Value 2에 무엇이 실리는지는 입력의 종류에 달렸다(J.4.6). 아날로그 값은 0.00155629 %를 한 눈금으로 하고, 다음과 같이 범위를 나눠 쓴다.

| 값 | 쓰임 |
|---|---|
| `0x0000`~`0xFAFF` | 유효한 값. 0 %부터 100 %까지 |
| `0xFB00`~`0xFDFF` | 예약 |
| `0xFE00`~`0xFEFF` | 오류 |
| `0xFF00`~`0xFFFF` | 값 없음 |

50 %라면 `0x7D80`(32128)이 실린다. 횟수나 카운트처럼 세는 값은 `0x0000`~`0xFFFF`를 모두 쓴다. 다만 종류 2의 0~2처럼 나올 수 있는 값이 정해져 있으면 그 값만 유효하고, 예약과 오류와 값 없음의 범위는 아날로그와 같다. 종류 9와 10은 예약 범위에 있는 `0xFB00`과 `0xFB01`로 걸린 상태를 나타낸다.

스위치가 눌린 채 고착되거나 선이 끊어진 것처럼 입력이 잘못되었다고 판단되면, 오류 범위의 값으로 그 상태를 알려야 한다. 시작할 때 알아냈든 동작하는 중에 알아냈든 같다. 연결된 VT에 Alarm Mask를 함께 띄워도 된다.

#### Operating State

Byte 8은 learn mode와 잠금 상태를 알린다.

| 비트 | 1일 때의 뜻 |
|---|---|
| 0 | learn mode가 켜져 있음 |
| 1 | learn mode에서 이 입력이 움직임. Bit 0도 1이어야 함 |
| 2 | 조작구가 잠겨 있음(버전 6부터) |
| 3 | 잠긴 동안 조작구를 건드림(Interaction Detected, 버전 6부터) |
| 4~7 | 예약, 0 |

잠긴 동안에는 잠근 순간의 값이 그대로 실린다. 그동안 조작구를 움직이면 값은 바꾸지 않고 Bit 3만 1로 바꿔야 하며, 잠금을 풀면 Bit 3은 0으로 돌아간다. 기능은 이 비트를 보고, 잠글 때 돌아가던 동작을 멈출 수 있다. 값이 멈춰 있어 운전자가 조작구를 놓아도 값으로는 알 수 없기 때문이다(추론).

아날로그 입력 5를 50 %에서 잠근 뒤 운전자가 건드렸다면 다음과 같은 메시지가 나간다. 값은 예로 든 것이다.

```text
26  05 00  80 7D  FF FF  0C
```

`26`이 function이고 `05 00`이 입력 5, `80 7D`가 50 %다. `FF FF`는 이 종류가 쓰지 않는 Value 2다. 마지막 `0C`에서는 Bit 2와 Bit 3이 1이므로, 잠겨 있고 그동안 조작구를 건드렸다는 뜻이다.

#### 받는 쪽과 우선순위

평소에는 모든 Working Set이 볼 수 있도록 VT to ECU PGN으로 모두에게 보내야 한다. learn mode에서는 ECU to VT PGN으로, NAME의 Function Instance가 0인 VT에게만 보내야 한다. 작업기가 이 메시지를 명령으로 잘못 알고 움직이는 일을 줄이려는 것이고, VT도 필요한 메시지를 직접 받게 되어 구현하기 쉬워진다. 어느 쪽이든 확인 응답은 없다.

우선순위는 3이 권장된다. 제어하는 데 쓰는 메시지에 권장되는 값이고, TP나 ETP로 나눠 보내는 긴 메시지에 밀리지 않게 하려는 것이다.

### Auxiliary Input Type 2 Maintenance (J.7.10)

입력 유닛이 살아 있고 입력을 쓸 수 있는지 알리는 메시지다. 입력 하나하나가 아니라 입력 유닛 단위로, 1초에 10번(100 ms마다) 모두에게 보내야 하며 확인 응답은 없다. 우선순위는 Auxiliary Input Type 2 Status와 같은 까닭으로 3이 권장된다. VT와, 이 유닛의 입력에 할당된 기능 Working Set은 모두 이 메시지를 지켜봐야 한다.

| 바이트 | 내용 |
|---|---|
| 1 | function 35(`0x23`) |
| 2, 3 | Model Identification Code(0~`0xFFFE`). 제조사가 정함 |
| 4 | 상태. 0이면 Initializing, 1이면 Ready |
| 5~8 | 예약 |

Initializing은 풀을 아직 할당에 쓸 수 없다는 뜻이고, Ready는 풀이 VT에 올라가 할당할 수 있다는 뜻이다. 입력 유닛은 Initializing으로 시작해서, 오류 없는 End of Object Pool response나 Load Version response, Extended Load Version response를 받으면 Ready로 바꿔야 한다. 기능 Working Set은 이 Ready를 신호로 삼아 Preferred Assignment command를 보내야 한다. 동작하는 중에 풀에 입력을 더하거나, 있던 입력 오브젝트를 다시 올리거나, 입력을 뺄 때도 그동안은 Initializing으로 적어야 한다.

Model Identification Code는 구성이 그대로인 동안 바뀌면 안 되고, 입력 유닛을 다시 구성하면 바뀔 수 있다.

#### 300 ms 동안 오지 않을 때

이 메시지가 300 ms 동안 오지 않으면 기능 Working Set은 입력 유닛이 비정상 종료되었을 수 있다고 보아야 한다. 그리고 그 유닛에서 온 할당을 모두 제거하는 것을 포함해 알맞은 조치를 해야 한다. VT도 유닛이 종료되었거나 다시 구성되는 중일 수 있다고 보고 할당을 모두 제거해야 한다. 이때 VT가 보내는 제거 명령에서는 Preferred Assignment 비트를 1로 두어, 할당이 풀린 상태를 새 선호 할당으로 저장하지 말라고 알려야 한다(J.7.5).

입력 유닛도 Working Set이므로 연결 관리 규칙([4.6.9](/study/isobus/appendix-iso-part06))을 지켜야 한다. 그래서 이 메시지와 별도로 Working Set Maintenance도 1초에 한 번씩 보내야 한다.

#### 할당된 입력을 바꾸거나 지울 때

할당되어 쓰이고 있는 입력을 갑자기 바꾸면 기능이 엉뚱한 입력에 이어진 채로 남을 수 있다. 그래서 입력 유닛은 일부러 이 메시지를 끊었다가 다시 시작한다. 끊긴 동안 위의 300 ms 규칙에 따라 할당이 풀리고, 다시 Ready가 되면 새로 이어진다. 순서는 다음과 같다([4.6.10](/study/isobus/appendix-iso-part06)).

1. 상태 메시지가 켜져 있던 입력이 하나라도 있으면, 보조 입력을 쓰지 못하게 될 수 있다고 운전자에게 알려야 한다.
2. Auxiliary Input Type 2 Maintenance를 500 ms 넘게 멈춰야 한다.
3. 상태를 Initializing으로 적어 다시 보내기 시작해야 한다. Model Identification Code도 새 구성에 맞게 바뀌어야 한다.
4. 풀을 고쳐야 한다. 지금 풀을 지우고 새로 올려도 되고, 바뀐 부분만 보내도 된다([부속서 C](/study/isobus/appendix-iso-part06-commands)).
5. VT에서 오류 없는 End of Object Pool response를 받으면 상태를 Ready로 바꿔야 한다.

1번은 버전 6에서 생긴 요구다. 그 전에는 Working Set과 VT가 둘 다 운전자에게 알리는 일이 생길 수 있었다. 왜 다시 구성하는지는 Working Set만 알기 때문에, 알리는 일을 Working Set에 맡겨 필요 없는 경고를 줄였다.

### Auxiliary Input Status Type 2 Enable command와 response (J.7.11, J.7.12)

VT가 입력의 상태 메시지를 켜고 끄는 명령이다. 쓰지 않는 입력의 상태까지 보내면 버스만 차지하고, 할당되지 않은 입력에 기능이 잘못 반응할 수도 있다. 그래서 VT가 필요한 입력만 켜 둔다.

| 바이트 | 내용 |
|---|---|
| 1 | function 37(`0x25`) |
| 2, 3 | 입력의 Object ID. `0xFFFF`면 모든 입력 |
| 4 | 0이면 끔, 1이면 켬 |
| 5~8 | 예약 |

`0xFFFF`로 모든 입력을 한꺼번에 가리키는 것은 끌 때만 할 수 있다.

입력 유닛은 다음과 같이 응답해야 한다.

| 바이트 | 내용 |
|---|---|
| 1 | function 37(`0x25`) |
| 2, 3 | 명령에 적힌 입력의 Object ID. `0xFFFF`면 모든 입력 |
| 4 | 0이면 꺼져 있음, 1이면 켜져 있음 |
| 5 | 오류 코드. 0이면 명령을 받아들임 |
| 6~8 | 예약 |

오류 코드의 Bit 0은 입력의 Object ID가 유효하지 않을 때, Bit 1은 그 밖의 오류일 때 1이 된다.

### Auxiliary Capabilities request와 response (J.7.13, J.7.14)

네트워크에 어떤 입력과 기능이 있는지 VT에 묻는 메시지다. 기능 Working Set이 입력 유닛들의 능력을 미리 알면, 그 구성에 가장 잘 맞는 기능을 골라 제공할 수 있다. 버전 5부터 있고 Type 2만 다룬다. 어느 CF든 물을 수 있지만, 요청은 function instance가 0인 VT에만 보낸다.

| 바이트 | 내용 |
|---|---|
| 1 | function 39(`0x27`) |
| 2 | Request Type. 0이면 입력 유닛, 1이면 기능 Working Set을 물음 |
| 3~8 | 예약 |

VT는 풀에 오브젝트가 있는지만 보고 답한다. 입력이 지금 어떤 상태인지, 선호 할당이 무엇인지는 따지지 않는다. 그래서 요청하기 전에 입력 유닛마다 Maintenance가 Ready를 알리는지 살펴봐도 된다. 기능 쪽에는 이런 Ready가 없다.

응답에는 VT에 풀을 올리는 데 성공한 장치가 모두 들어가며, 길이가 그때그때 다르다.

| 바이트 | 내용 |
|---|---|
| 1 | function 39(`0x27`) |
| 2 | 장치의 수. 요청의 Request Type이 잘못되었으면 0 |
| 3~10 | 장치의 NAME |
| 11 | 이 장치에 있는 세트의 수 |
| 12 | 이 세트에 드는 입력이나 기능의 수 |
| 13 | Function attributes(J.4.3, J.4.5) |
| 14 | 할당 상태(Assigned attribute) |

Function attributes와 할당 상태가 똑같은 입력이나 기능을 세트 하나로 묶어 센다. Byte 12~14의 세 바이트는 세트의 수만큼 되풀이하고, Byte 3부터 시작하는 묶음 전체는 장치의 수만큼 되풀이한다. 할당 상태의 Bit 0은 입력이면 0, 기능이면 1이다. Bit 1은 J.5나 J.6의 절차로 만든 유효한 할당이 있으면 1이다. 이 정보는 진단에도 쓸 수 있다.

### learn mode (J.8)

할당 화면의 목록에서 조작구를 이름으로 찾는 것보다, 쓰고 싶은 조작구를 직접 움직여 보이는 편이 쉽다. learn mode는 이렇게 조작구를 움직여 기능에 할당하는 VT의 선택 기능이다. 켜고 끄는 방법은 VT가 정하지만, VT의 할당 화면이 떠 있는 동안에만 켜져 있어야 한다.

learn mode가 켜져 있는 동안에는 저마다 다음과 같이 해야 한다.

- VT는 VT Status의 Byte 7에서 Bit 6을 1로 적는다(G.2).
- 입력 유닛은 VT가 켜 주지 않은 입력까지 모두 평소 주기로 상태를 보낸다. 보내는 곳은 function instance가 0인 VT다(J.7.9).
- VT는 상태 메시지를 지켜보다가, 운전자가 고른 기능을 실제로 움직인 입력에 할당한다. 기능을 보여 주고 고르게 하는 방법은 VT가 정한다.
- 기능 Working Set은 입력의 상태 메시지를 받아도 기능을 움직이지 않는다.

learn mode에 들어가거나 나올 때도 조작구의 위치와 기능의 상태가 어긋날 수 있고, 이것을 푸는 책임은 기능에 있다. J.7.5의 주차 브레이크라면, learn mode 전에 브레이크가 채워져 있었는데 learn mode가 끝난 뒤 조작구가 풀림 위치를 알리는 경우다. 이때도 운전자의 확인을 받거나 조작구를 한 번 채움 위치로 옮기게 한 뒤에 풀라는 신호를 따르게 할 수 있다.

## 문자 집합 (부속서 K)

문자열은 바이트의 나열이다. 어느 바이트가 어느 글자인지 정해 두어야 VT가 달라도 같은 글자가 보인다. 글자 하나를 1바이트로 적는 8비트 문자열은 Font Attributes 오브젝트의 Font type이 문자표를 고르고, WideString은 유니코드로 적는다.

### 8비트 문자열의 문자표

Font type의 값마다 쓰는 문자표가 정해져 있다.

| Font type | 문자표 | 담긴 글자 |
|---|---|---|
| 0 | ISO 8859-1(Latin 1) | 서유럽 언어 |
| 1 | ISO 8859-15(Latin 9) | 서유럽 언어와 유로 기호 |
| 2 | ISO 8859-2(Latin 2) | 중유럽과 동유럽 언어 |
| 4 | ISO 8859-4(Latin 4) | 북유럽과 발트 언어 |
| 5 | ISO 8859-5 | 키릴 문자 |
| 7 | ISO 8859-7 | 그리스 문자 |
| 3, 6, 8~239 | 예약 | - |
| 240~255 | 제조사 고유 | [4.6.24](/study/isobus/appendix-iso-part06) |

2, 4, 5, 7과 240~254는 버전 4에서 생겼고 버전 3 이하에는 정의되어 있지 않다. 버전 4 이상인 VT는 2, 4, 5, 7의 문자표를 반드시 지원해야 한다.

문자표가 달라도 아래쪽 절반은 모두 같다. 언어마다 다른 글자는 `0xA1`부터 나온다.

| 바이트 | 뜻 |
|---|---|
| `0x00` | 문자열의 끝. 뒤는 보여 주지 않음 |
| `0x0A`, `0x0D` | LF와 CR. 줄바꿈 |
| `0x01`~`0x1F`의 나머지, `0x7F`~`0x9F` | 제어 코드. 표시하면 안 됨 |
| `0x20`~`0x7E` | ASCII와 같음 |
| `0xA0` | 줄바꿈 규칙이 적용되지 않는 공백(NBSP) |
| `0xA1`~`0xFF` | 문자표마다 다름 |

버전 4부터는 LF나 CR 하나도, CR 다음에 LF가 이어진 것도 저마다 줄바꿈 한 번으로 친다. 버전 3 이하에서는 어떻게 보이는지 분명히 정해져 있지 않았다([4.6.19.6](/study/isobus/appendix-iso-part06)).

#### Latin 1과 Latin 9의 차이

두 문자표는 여덟 자리만 다르다. 서유럽 언어에 유로 기호까지 쓰려면 Latin 9를 골라야 한다. 버전 2 이하인 VT의 Latin 9에는 네 글자가 잘못 들어 있었고 버전 3에서 바로잡혔으므로, 옛 VT에서는 이 네 자리가 다르게 보일 수 있다.

| 바이트 | Latin 1 | Latin 9 | 버전 2 이하의 Latin 9 |
|---|---|---|---|
| `0xA4` | ¤ | € | 같음 |
| `0xA6` | ¦ | Š | Ŝ |
| `0xA8` | ¨ | š | ŝ |
| `0xB4` | ´ | Ž | ẑ |
| `0xB8` | ¸ | ž | ẑ |
| `0xBC` | ¼ | Œ | 같음 |
| `0xBD` | ½ | œ | 같음 |
| `0xBE` | ¾ | Ÿ | 같음 |

#### 위쪽 절반의 글자

글자를 바이트로 바꿔야 할 때는 아래의 표를 펼쳐 본다. 왼쪽이 위 네 비트, 위쪽이 아래 네 비트다. Latin 1의 `À`는 `0xC_`행 `0`열에 있으므로 `0xC0`이다. Latin 9는 위의 여덟 자리만 빼고 Latin 1과 같다.

::: details 문자표 다섯 가지의 0xA0~0xFF
```text
ISO 8859-1(Latin 1), Font type 0
      0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F
0xA_  NB ¡  ¢  £  ¤  ¥  ¦  §  ¨  ©  ª  «  ¬  SH ®  ¯
0xB_  °  ±  ²  ³  ´  µ  ¶  ·  ¸  ¹  º  »  ¼  ½  ¾  ¿
0xC_  À  Á  Â  Ã  Ä  Å  Æ  Ç  È  É  Ê  Ë  Ì  Í  Î  Ï
0xD_  Ð  Ñ  Ò  Ó  Ô  Õ  Ö  ×  Ø  Ù  Ú  Û  Ü  Ý  Þ  ß
0xE_  à  á  â  ã  ä  å  æ  ç  è  é  ê  ë  ì  í  î  ï
0xF_  ð  ñ  ò  ó  ô  õ  ö  ÷  ø  ù  ú  û  ü  ý  þ  ÿ

ISO 8859-2(Latin 2), Font type 2
      0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F
0xA_  NB Ą  ˘  Ł  ¤  Ľ  Ś  §  ¨  Š  Ş  Ť  Ź  SH Ž  Ż
0xB_  °  ą  ˛  ł  ´  ľ  ś  ˇ  ¸  š  ş  ť  ź  ˝  ž  ż
0xC_  Ŕ  Á  Â  Ă  Ä  Ĺ  Ć  Ç  Č  É  Ę  Ë  Ě  Í  Î  Ď
0xD_  Đ  Ń  Ň  Ó  Ô  Ő  Ö  ×  Ř  Ů  Ú  Ű  Ü  Ý  Ţ  ß
0xE_  ŕ  á  â  ă  ä  ĺ  ć  ç  č  é  ę  ë  ě  í  î  ď
0xF_  đ  ń  ň  ó  ô  ő  ö  ÷  ř  ů  ú  ű  ü  ý  ţ  ˙

ISO 8859-4(Latin 4), Font type 4
      0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F
0xA_  NB Ą  ĸ  Ŗ  ¤  Ĩ  Ļ  §  ¨  Š  Ē  Ģ  Ŧ  SH Ž  ¯
0xB_  °  ą  ˛  ŗ  ´  ĩ  ļ  ˇ  ¸  š  ē  ģ  ŧ  Ŋ  ž  ŋ
0xC_  Ā  Á  Â  Ã  Ä  Å  Æ  Į  Č  É  Ę  Ë  Ė  Í  Î  Ī
0xD_  Đ  Ņ  Ō  Ķ  Ô  Õ  Ö  ×  Ø  Ų  Ú  Û  Ü  Ũ  Ū  ß
0xE_  ā  á  â  ã  ä  å  æ  į  č  é  ę  ë  ė  í  î  ī
0xF_  đ  ņ  ō  ķ  ô  õ  ö  ÷  ø  ų  ú  û  ü  ũ  ū  ˙

ISO 8859-5(키릴 문자), Font type 5
      0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F
0xA_  NB Ё  Ђ  Ѓ  Є  Ѕ  І  Ї  Ј  Љ  Њ  Ћ  Ќ  SH Ў  Џ
0xB_  А  Б  В  Г  Д  Е  Ж  З  И  Й  К  Л  М  Н  О  П
0xC_  Р  С  Т  У  Ф  Х  Ц  Ч  Ш  Щ  Ъ  Ы  Ь  Э  Ю  Я
0xD_  а  б  в  г  д  е  ж  з  и  й  к  л  м  н  о  п
0xE_  р  с  т  у  ф  х  ц  ч  ш  щ  ъ  ы  ь  э  ю  я
0xF_  №  ё  ђ  ѓ  є  ѕ  і  ї  ј  љ  њ  ћ  ќ  §  ў  џ

ISO 8859-7(그리스 문자), Font type 7
      0  1  2  3  4  5  6  7  8  9  A  B  C  D  E  F
0xA_  NB ‘  ’  £  €  ₯  ¦  §  ¨  ©  ͺ  «  ¬  SH    HB
0xB_  °  ±  ²  ³  ΄  ΅  Ά  ·  Έ  Ή  Ί  »  Ό  ½  Ύ  Ώ
0xC_  ΐ  Α  Β  Γ  Δ  Ε  Ζ  Η  Θ  Ι  Κ  Λ  Μ  Ν  Ξ  Ο
0xD_  Π  Ρ     Σ  Τ  Υ  Φ  Χ  Ψ  Ω  Ϊ  Ϋ  ά  έ  ή  ί
0xE_  ΰ  α  β  γ  δ  ε  ζ  η  θ  ι  κ  λ  μ  ν  ξ  ο
0xF_  π  ρ  ς  σ  τ  υ  φ  χ  ψ  ω  ϊ  ϋ  ό  ύ  ώ
```

NB는 줄바꿈 규칙이 적용되지 않는 공백(NBSP), SH는 소프트 하이픈, HB는 긴 가로줄(U+2015)이다. 그리스 문자표에서 비어 있는 `0xAE`, `0xD2`, `0xFF`는 정의되지 않은 자리다.
:::

정확한 글자는 ISO/IEC 8859의 각 문서가 정한다.

### WideString의 최소 문자 집합

글자 하나를 2바이트 단위의 유니코드로 적은 문자열이 WideString이고, 버전 4부터 쓸 수 있다([4.6.19.7](/study/isobus/appendix-iso-part06)). 유니코드에는 글자가 너무 많아 VT마다 그릴 수 있는 글자가 다르다. 그래서 버전 4 이상인 VT라면 적어도 이만큼은 그릴 수 있어야 한다고 정해 둔 것이 최소 문자 집합이다. 다음 범위의 493자가 여기에 든다.

| 묶음 | 유니코드 범위 |
|---|---|
| ASCII | U+0020~U+007E |
| 라틴 문자 | U+00A0~U+017E |
| 발음 구별 기호 | U+02C6, U+02C7, U+02C9, U+02D8~U+02DD |
| 그리스 문자 | U+037E, U+0384~U+038A, U+038C, U+038E~U+03A1, U+03A3~U+03CE |
| 키릴 문자 | U+0401~U+040C, U+040E~U+044F, U+0451~U+045C, U+045E, U+045F |
| 유로 기호 | U+20AC |

나머지 규칙은 8비트 문자열과 같다. `0x0000`은 문자열을 끝내고, LF와 CR은 줄을 바꾸며, 제어 코드(U+0001~U+001F의 나머지, U+007F~U+009F)는 표시하면 안 된다. 범위에 없는 글자는 꼭 지원하지 않아도 되지만 그릴 수 있으면 그려도 된다. 지원하지 않는 글자가 섞여 있어도 VT는 문자열을 보여 줘야 하고, 그 자리에는 다른 글자를 대신 그린다. VT가 어떤 글자를 지원하는지는 Get Supported WideChars로 물어볼 수 있다([D.10](/study/isobus/appendix-iso-part06-commands)).

## 참고 문헌

ISO 11783-6이 참고 문헌으로 든 것은 모두 열아홉 가지다. 주제별로 모으면 다음과 같다.

- 통신과 VT: SAE J1939-72(Virtual Terminal), DIN 9684-4(농업용 사용자 단말), ISO 7498(OSI 참조 모델), ISO 11519-1(저속 직렬 통신), ISO 11898(고속 CAN)
- 언어와 나라 코드: ISO 639, ISO 3166-1
- 문자 집합: ISO/IEC 8859-1:1998, 8859-2:1999, 8859-4:1998, 8859-5:1998, 8859-7:2003, 8859-15:1999, ISO/IEC 10646:2012(유니코드와 같은 문자 집합)
- 그림 파일: PNG 규격(ISO/IEC 15948:2003)
- 그래픽 프로그래밍: Abrash의 Zen of Graphics Programming(1996), Foley의 Computer Graphics 2판(1996), Murphy의 임베디드 그래픽 기사 두 편(1999년 7월, 8월)

## 표준 안에서 엇갈리는 곳

절끼리 맞춰 보면 표준 안에서도 값이나 조건이 서로 다르게 적힌 곳이 있다. 이 페이지가 어느 쪽을 골랐는지와 그 까닭을 적어 둔다.

### 메시지를 받는 쪽

VT Status(G.2)와 Auxiliary Input Type 2 Maintenance(J.7.10)는 설명에서는 모두에게 보내라고 하면서, 메시지의 정의에는 한 장치에게 보낸다고 적혀 있다. 여러 장치가 함께 지켜봐야 하는 메시지이므로 이 페이지는 설명을 따라 모두에게 보내는 것으로 적었다.

### 응답이 없을 때 다시 보내는가, 종료로 보는가

활성화 메시지에 300 ms 안에 응답이 없으면, H.1은 3번까지 다시 보내라고 권하면서 그 Working Set이 비정상 종료된 것처럼 동작하라고도 요구한다. 어느 쪽이 먼저인지는 적혀 있지 않고, 같은 절의 예에서는 200 ms 만에 다시 보낸다. 다시 보내 본 뒤에도 응답이 없을 때 종료로 다루는 것이 자연스럽다(추론). Working Set은 200 ms 안에 응답하기만 하면 어느 쪽이든 문제가 없다.

### 버전이 다를 때 Pointing Event의 Byte 6

Pointing Event의 Byte 6은 VT와 Working Set의 버전을 함께 보고 정하지만, 둘이 다르면 어느 쪽을 따르는지는 H.6에 없다. 높은 버전의 메시지를 낮은 버전의 상대에게 보내지 말라는 규칙이 따로 있으므로([4.6.2](/study/isobus/appendix-iso-part06)), 둘 가운데 낮은 버전의 모양을 쓰는 것으로 읽는다(추론).

### 운전자가 할당을 풀었을 때의 Preferred Assignment 비트

J.5의 9단계는 운전자가 할당을 풀었으면 0(저장함)으로 두라고 한다. 그런데 J.7.5는 운전자가 할당을 골랐을 때만 0이고 나머지는 모두 1이라고 적었다. 푸는 경우를 콕 집어 말한 J.5를 따랐다. 1로 두면 운전자가 일부러 푼 할당이 다음에 전원을 켤 때 되살아난다.

### 이미 할당된 기능에 다시 보내는가

운전자가 고른 할당은 이미 보냈더라도 다시 보내라는 것이 J.5의 8단계이고, 이미 할당된 기능에는 보내지 말라는 것이 J.6의 규칙이다. 기능 Working Set은 어느 쪽이 와도 괜찮도록, 같은 할당을 다시 받아도 오류로 다루지 않는 것이 안전하다(추론). J.7.6이 이미 같은 입력에 할당되어 있다는 비트를 오류로 보지 말라고 한 것과도 맞는다.

### 기능이 같은 Working Set을 가르는 기준

용어 정의에서는 [Functionally Identical Working Set](/study/isobus/appendix-iso-part06)을 가릴 때 NAME의 Instance 필드를 빼지만, J.7.7은 선호하는 입력 유닛을 고를 때 Function Instance까지 같아야 한다고 본다. 입력 유닛을 고를 때는 J.7.7을 따른다. 같은 조이스틱이 좌우에 하나씩 있으면 Function Instance로만 구별되기 때문이다(추론).

### 요구의 세기가 다른 곳

Model Identification Code는 입력을 바꾸는 절차에서는 새 구성에 맞게 바뀌어야 한다고 하고, 뒤의 설명에서는 바뀔 수 있다고 한다(J.7.10). 바꾸는 쪽이 두 문장을 모두 지킨다.

할당이 없는 입력의 상태 메시지는 자동 할당에서는 꺼야 하고(J.5의 10단계), 할당이 거부된 때에는 꺼도 된다(J.7.6). 끄는 쪽이 두 문장을 모두 지킨다.

### 표기가 잘못된 곳

- H.18은 길이를 8바이트라고 적었지만 문자열이 길면 그보다 길어진다.
- J.7.8은 Byte 3, 4에 Object ID를 적으면서 Byte 4~8을 예약이라고 했다. 예약은 Byte 5~8이다.
- VT Control Audio Signal Termination의 응답(H.23)은 메시지를 모아 둔 부속서 A의 목록에 빠져 있다. Auxiliary Capabilities(J.7.13, J.7.14)는 J.7.1의 목록에 빠져 있다.
- 문자표에는 대문자와 소문자를 바꿔 적은 칸이 몇 군데 있다. Latin 2의 `0x6E`, `0xBE`, `0xEE`, `0xFE`, 키릴 문자의 `0x6E`, `0xDE`, `0xEE`, `0xFE`, `0xFF`, 최소 문자 집합의 U+0066, U+006E, U+0076, U+00D6, U+00FE, U+013E, U+017E, U+045F다. 이 페이지의 표는 ISO/IEC 8859와 유니코드의 정의를 따랐다.
