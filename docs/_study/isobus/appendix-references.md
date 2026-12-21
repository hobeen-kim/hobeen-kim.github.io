---
title: "참고 자료"
description: "ISOBUS와 CAN을 더 파고들 때 펼쳐 볼 표준 문서, 번호를 찾는 사이트, 버스를 들여다보는 도구, 오픈소스 프로젝트, 책과 온라인 자료를 모았다."
date: 2026-04-13
tags: [ISOBUS, 부록]
prev: /study/isobus/appendix-troubleshooting
next: /study/isobus/appendix-iso-part01
---

# 참고 자료

이 스터디를 읽다가 원문을 확인하고 싶거나, 직접 버스를 들여다볼 도구가 필요할 때 펼쳐 보는 목록이다. 무료로 볼 수 있는 것과 돈을 내야 하는 것이 섞여 있어서 하나씩 밝혀 두었다. 링크는 2026년 12월에 열어 보았다.

## 1. ISO 11783 표준 문서

ISOBUS의 표준은 열네 개 파트로 나뉜 유료 문서이고, [ISO 사이트](https://www.iso.org)에서 파트마다 따로 판다. 링크가 걸린 파트는 이 스터디가 내용을 정리해 둔 페이지로 이어진다. Part 6, 7, 10은 정리가 여러 페이지로 나뉘어 있어 첫 페이지로 이어 두었다.

| 파트와 제목 | 다루는 것 |
|---|---|
| [Part 1](/study/isobus/appendix-iso-part01) General standard for mobile data communication | 시리즈 전체의 구성과 공통 용어 |
| Part 2 Physical layer | 전선, 커넥터, 전원, 종단 회로 |
| [Part 3](/study/isobus/appendix-iso-part03) Data link layer | 29비트 ID, 요청과 응답, 긴 데이터의 전송 |
| [Part 4](/study/isobus/appendix-iso-part04) Network layer | 버스와 버스를 잇는 장치(NIU) |
| [Part 5](/study/isobus/appendix-iso-part05) Network management | NAME, 주소 클레임, 네트워크 초기화 |
| [Part 6](/study/isobus/appendix-iso-part06) Virtual terminal | 작업기 화면, 오브젝트 풀, 명령, 보조 입력 |
| [Part 7](/study/isobus/appendix-iso-part07) Implement messages application layer | 속도, 히치, PTO, 밸브 같은 기본 메시지 |
| [Part 8](/study/isobus/appendix-iso-part08) Power train messages | 엔진과 변속기 메시지(J1939를 따름) |
| [Part 9](/study/isobus/appendix-iso-part09) Tractor ECU | 트랙터 ECU의 클래스와 요구사항 |
| [Part 10](/study/isobus/appendix-iso-part10) Task controller and management information system data interchange | TC의 동작, 장치 설명(DDOP), 태스크 파일 |
| [Part 11](/study/isobus/appendix-iso-part11) Mobile data element dictionary | 값의 번호(DDI)를 정하는 틀 |
| [Part 12](/study/isobus/appendix-iso-part12) Diagnostics services | 고장 코드, 장치 정보, 기능 보고 |
| [Part 13](/study/isobus/appendix-iso-part13) File server | 버스에 있는 파일 저장소 |
| [Part 14](/study/isobus/appendix-iso-part14) Sequence control | 조작 순서의 기록과 재생 |

통신을 일곱 층으로 나눠 보면 파트마다 맡은 자리가 보인다. Part 2부터 4까지가 아래 세 층을 하나씩 맡고, Part 6부터는 모두 맨 위의 응용 계층에 있다.

![OSI 7계층과 ISO 11783 파트의 대응](/images/study-isobus/19-osi-part-map-light.png)
![OSI 7계층과 ISO 11783 파트의 대응](/images/study-isobus/19-osi-part-map-dark.png)

표준은 몇 년마다 새 판이 나온다. 파트마다 어느 판이 최신인지, 이 스터디가 어느 판을 보았는지는 Part 1 정리의 첫머리에 적었다. Part 2는 [공개된 앞부분](https://standards.iteh.ai/catalog/standards/iso/232984b5-af03-4f11-8211-8b23175191a4/iso-11783-2-2019)만 보아서 따로 정리하지 않았고, 전선과 커넥터는 [3장](/study/isobus/03-can-physical)과 [20장](/study/isobus/20-isobus-network-topology)에서 다룬다. 파트들이 어떻게 묶이는지는 [18장](/study/isobus/18-isobus-overview) 4절을 먼저 보면 쉽다.

## 2. SAE J1939 문서

ISOBUS는 트럭과 버스용 표준인 SAE J1939 위에 서 있다. 엔진과 변속기의 메시지처럼 ISO 11783에 내용이 없는 것은 J1939에서 확인해야 한다. 이 문서들도 유료이고 [SAE International](https://www.sae.org)에서 판다.

| 문서와 제목 | 다루는 것 |
|---|---|
| J1939 Serial Control and Communications Heavy Duty Vehicle Network | 전체 개요와 문서의 구성 |
| J1939-11 Physical Layer, Shielded Twisted Pair | 250 kbit/s 물리 계층, 차폐 꼬임선 |
| J1939-15 Physical Layer, Un-Shielded Twisted Pair | 250 kbit/s 물리 계층, 비차폐 꼬임선 |
| J1939-21 Data Link Layer | 29비트 ID, 요청과 응답, TP |
| J1939-31 Network Layer | 라우터와 브리지 |
| J1939-71 Vehicle Application Layer | 엔진, 변속기, 차량 메시지의 내용 |
| J1939-73 Application Layer, Diagnostics | 진단 메시지(DM)와 고장 코드 |
| J1939-81 Network Management | NAME과 주소 클레임 |

1,785바이트가 넘는 데이터를 나르는 ETP는 J1939-21이 아니라 ISO 11783-3에서 찾는다. TP는 두 표준이 똑같이 맞춰 두었지만 ETP는 ISO 11783 쪽에서 정한 것이다. PGN과 SPN의 전체 목록은 Digital Annex(J1939DA)라는 표 파일로 따로 나온다.

## 3. 번호를 찾는 사이트

PGN, DDI, 주소, NAME에 쓰는 번호는 문서에 없거나 문서보다 온라인 목록이 새롭다. 목록은 독일기계공업협회(VDMA)가 관리하는 [isobus.net](https://www.isobus.net/isobus/)에 있고 무료로 볼 수 있다.

| 찾는 것 | 여는 곳 |
|---|---|
| DDI의 뜻과 단위 | [Data Dictionary](https://www.isobus.net/isobus/dDEntity) |
| PGN과 SPN | [PGN 목록](https://www.isobus.net/isobus/pGNAndSPN/?type=PGN), [SPN 목록](https://www.isobus.net/isobus/pGNAndSPN/?type=SPN) |
| NAME의 Function 코드 | [Name Function](https://www.isobus.net/isobus/nameFunction) |
| 기능마다 배정된 주소 | [Source Address](https://www.isobus.net/isobus/sourceAddress) |
| 제조사 코드 | [Manufacturer Code](https://www.isobus.net/isobus/manufacturerCode) |
| AEF 기능의 코드와 옵션 | [Functionality, Option](https://www.isobus.net/isobus/option) |

프로그램에서 쓰려면 한꺼번에 내려받는 편이 낫다. DDI는 [텍스트 파일](https://www.isobus.net/isobus/exports/completeTXT) 하나로, 나머지는 [CSV 묶음](https://www.isobus.net/isobus/attachments/isoExport_csv.zip)으로 받는다. J1939의 메시지는 여기에 번호와 이름만 있고 내용은 없다. 사전을 읽는 법과 새 번호를 신청하는 절차는 [Part 11 정리](/study/isobus/appendix-iso-part11)에 있다.

인증을 맡는 AEF의 사이트는 따로 있다. 주소에 ISOBUS가 들어 있어 isobus.net도 AEF의 사이트로 알기 쉽지만, 번호는 VDMA가, 인증은 AEF가 맡는다.

- [AEF](https://www.aef-online.org): 적합성 시험, 플러그페스트, TIM 같은 활동의 안내. [온라인 강의](https://www.aef-online.org/products/web-based-training.html)도 있다.
- [AEF ISOBUS 데이터베이스](https://www.aef-isobus-database.org): 인증받은 제품과, 트랙터와 작업기 조합이 함께 지원하는 기능을 찾아본다.
- [AEF ISOBUS CheckTool](https://www.aef-online.org/products/check-tool.html): 버스에 붙은 장치의 정보를 읽어 데이터베이스와 견주는 진단 도구. AEF 회원은 무료로 쓴다.

기능 이름의 뜻과 인증 절차는 [AEF 기능 단위](/study/isobus/appendix-aef-functionalities)에 정리했다.

## 4. 버스를 들여다보는 도구

로그를 모으고 메시지를 보내 보려면 컴퓨터와 CAN 버스를 잇는 어댑터가 있어야 하고, 거기에 맞는 프로그램을 쓴다.

| 도구 | 종류 | 특징 |
|---|---|---|
| [PCAN-USB](https://www.peak-system.com/products/hardware/external-pc-interfaces/pcan-usb/) | USB 어댑터 | 비교적 싸고 널리 쓰임 |
| [PCAN-View](https://www.peak-system.com/products/software/analysis-software/pcan-view/) | 분석 프로그램 | 무료, Windows, PEAK 어댑터용 |
| [SavvyCAN](https://www.savvycan.com) | 분석 프로그램 | 오픈소스, 여러 운영체제, DBC 해석 |
| [BUSMASTER](https://github.com/rbei-etas/busmaster) | 분석 프로그램 | Bosch가 공개한 오픈소스, 모의실험 |
| CANalyzer | 분석 프로그램 | Vector의 유료 제품 |
| CANoe | 분석과 모의실험 프로그램 | Vector의 유료 제품, ISOBUS 지원 |
| [can-utils](https://github.com/linux-can/can-utils) | 리눅스 명령 모음 | candump, cansend, cansniffer |
| [python-can](https://python-can.readthedocs.io) | 파이썬 라이브러리 | 여러 어댑터 지원, 자동화에 알맞음 |

처음이라면 PCAN-USB에 PCAN-View를 쓰거나, 리눅스에서 can-utils를 쓰는 것이 시작하기 쉽다. DBC는 메시지 안의 값이 어디에 있고 단위가 무엇인지 적어 두는 파일이라, 이것을 읽는 프로그램은 숫자 대신 "엔진 회전수 1,500 rpm"처럼 보여 준다. BUSMASTER는 2023년 7월 뒤로 새 변경이 없다.

리눅스의 커널에는 CAN 어댑터를 네트워크 장치처럼 다루는 [SocketCAN](https://docs.kernel.org/networking/can.html)이 들어 있다. [J1939 소켓](https://docs.kernel.org/networking/j1939.html)을 쓰면 긴 데이터를 나눠 보내는 일도 커널이 대신해 준다. 다만 주소를 클레임하는 메시지는 프로그램이 직접 보내야 하며, can-utils의 j1939acd가 이 일을 해 준다. 어댑터를 고르는 기준은 CAN 스터디의 [하드웨어 도구 장](/study/can/15-hardware-tools)에, SocketCAN의 사용법은 [SocketCAN 기초](/study/can/13-socketcan-basics)에 자세히 적었다.

## 5. 오픈소스 ISOBUS

표준을 처음부터 구현하는 것은 큰일이므로, 이미 만들어진 스택을 읽거나 가져다 쓰면 많은 시간을 아낀다. 지금 가장 활발한 것은 [Open-Agriculture](https://github.com/Open-Agriculture)의 프로젝트들이다.

| 프로젝트 | 언어 | 하는 일 |
|---|---|---|
| [AgIsoStack++](https://github.com/Open-Agriculture/AgIsoStack-plus-plus) | C++ | VT와 TC 클라이언트, DDOP, 전송 계층 |
| [AgIsoStack-rs](https://github.com/Open-Agriculture/AgIsoStack-rs) | Rust | ISO 11783과 J1939 구현 |
| [AgIsoStack-Arduino](https://github.com/Open-Agriculture/AgIsoStack-Arduino) | C++ | 아두이노용으로 고친 AgIsoStack++ |
| [AgIsoVirtualTerminal](https://github.com/Open-Agriculture/AgIsoVirtualTerminal) | C++ | 컴퓨터에서 띄우는 시험용 VT |
| [AgIsoDDOPGenerator](https://github.com/Open-Agriculture/AgIsoDDOPGenerator) | C++ | DDOP를 만들고 열어 보는 편집기 |
| [AgIsoTerminalDesigner](https://github.com/Open-Agriculture/AgIsoTerminalDesigner) | Rust | 오브젝트 풀 편집기 |
| [python-isobus](https://github.com/jboomer/python-isobus) | Python | 가벼운 구현, 공부와 시험용 |

AgIsoStack++를 쓰면 트랙터가 없어도 책상에서 연습할 수 있다. AgIsoVirtualTerminal을 띄워 놓고 내 프로그램의 화면을 올려 보면 된다. 사용법은 [AgIsoStack++ 문서](https://agisostack-plus-plus.readthedocs.io)와 이 블로그의 [AgIsoStack 스터디](/study/agisostack/)에 있다. python-isobus는 2017년에 멈춘 프로젝트이니 코드를 읽어 보는 용도로 본다.

라이선스도 확인한다. AgIsoStack++는 MIT라 제품에 넣기 쉽지만, AgIsoVirtualTerminal과 AgIsoTerminalDesigner는 GPL-3.0이라 가져다 고쳐 배포하면 소스를 공개해야 한다.

## 6. 책과 온라인 자료

글로 천천히 배우고 싶다면 다음 책이 있다.

- *A Comprehensible Guide to J1939*, Wilfried Voss: PGN, SPN, TP, 주소 클레임을 차례로 설명하는 입문서
- *A Comprehensible Guide to Controller Area Network*, Wilfried Voss: CAN의 기초부터 프레임과 오류 처리까지 다루는 입문서
- *CAN System Engineering*, Wolfhard Lawrenz: 물리 계층, 구현, 시험까지 다루는 심화서. 2013년에 2판이 나왔다.

무료로 읽을 수 있는 온라인 자료도 많다. 그림이 많고 짧은 CSS Electronics의 글부터 읽으면 부담이 적다.

- CSS Electronics: [CAN](https://www.csselectronics.com/pages/can-bus-simple-intro-tutorial), [J1939](https://www.csselectronics.com/pages/j1939-explained-simple-intro-tutorial), [ISOBUS](https://www.csselectronics.com/pages/isobus-introduction-tutorial-iso-11783)를 하나씩 쉽게 풀어 쓴 입문 글
- Kvaser: [CAN 프로토콜 강좌](https://www.kvaser.com/can-protocol-tutorial/)
- Vector: [기술 자료 모음](https://www.vector.com/int/en/know-how/). CAN과 ISOBUS의 기술 글과 백서

막힌 것을 물어볼 곳도 있다. 코드에 관한 질문은 [Stack Overflow의 can-bus 태그](https://stackoverflow.com/questions/tagged/can-bus)에, AgIsoStack을 쓰다 막힌 것은 [Open-Agriculture](https://github.com/Open-Agriculture)의 저장소에 남긴다. 임베디드 전반의 이야기는 [Reddit r/embedded](https://www.reddit.com/r/embedded/)에서 오간다.
