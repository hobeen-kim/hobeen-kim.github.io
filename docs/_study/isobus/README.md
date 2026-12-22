---
title: "ISOBUS 스터디"
description: "CAN 통신 기초부터 ISOBUS(ISO 11783)까지, 트랙터와 작업기가 주고받는 통신을 처음부터 차근차근 익히는 57장짜리 스터디다."
date: 2026-04-13
tags: [CAN, J1939, ISOBUS, VT, TC]
---

# ISOBUS 스터디

트랙터에 파종기를 달고, 다음 날에는 방제기를 단다. 트랙터와 두 작업기는 만든 회사가 모두 다르다. 그런데도 운전자는 트랙터 화면 하나로 두 기계를 조작하고, 트랙터는 두 기계에 속도와 위치를 알려 준다. 서로 다른 회사의 기계가 이렇게 말이 통하도록 정한 국제 표준이 ISO 11783이고, 흔히 ISOBUS라고 부른다.

이 스터디는 통신을 처음 접하는 사람을 위해 썼다. 1장은 "기계끼리 왜 대화해야 하는가"에서 시작한다. 1장부터 순서대로 읽으면 앞 장에서 배운 것만으로 다음 장을 이해할 수 있게 짰다. 장비를 다루는 실무자와 직접 구현하는 개발자도 함께 쓸 수 있도록 메시지의 바이트 배치와 타이밍 같은 세부도 모두 담았다.

57장을 읽고 나면 다음을 할 수 있다.

- 전선 위의 신호가 메시지 한 개가 되는 과정을 설명하고, CAN 로그를 읽는다.
- J1939의 규칙으로 누가, 누구에게, 무엇을 보냈는지 가려낸다.
- 트랙터와 작업기를 이었을 때 버스에서 무슨 일이 일어나는지 순서대로 설명한다.
- 작업기의 조작 화면을 트랙터 화면에 띄우는 방법(VT)을 안다.
- 작업을 기록하고 위치에 맞춰 살포량을 바꾸는 방법(TC)을 안다.
- 농장 관리 컴퓨터와 주고받는 작업 파일을 읽고 쓴다.

## 이 스터디를 읽는 법

- 장마다 처음에 학습 목표와 먼저 읽을 장이 있고, 끝에 핵심 정리와 확인 문제가 있다. 확인 문제를 누르면 답까지 펼쳐진다.
- 메시지의 바이트 배치나 구현 규칙을 다루는 절은 직접 만드는 사람에게 필요한 세부다. 처음 읽을 때는 건너뛰어도 흐름을 놓치지 않는다.
- 본문에서 점선 밑줄이 그어진 낱말을 누르면 용어 풀이가 뜬다. 전체 목록은 [용어 사전](/study/isobus/appendix-glossary)에 있다.
- 절 끝의 작은 글씨 "근거"는 그 내용이 표준의 몇 부 몇 절에서 왔는지 적은 것이다. 표준 문서가 없어도 글을 읽는 데는 지장이 없다.
- "(추론)"은 표준에 적혀 있지 않지만 글쓴이가 앞뒤 내용으로 미루어 판단한 부분이다.

## 어디부터 읽을까

처음이라면 아래 순서로 큰 그림을 먼저 잡는다. 빠진 장은 나중에 필요할 때 펼쳐 본다.

1. 통신과 CAN(1~6장): 전선 위의 0과 1이 메시지 한 개가 되는 과정을 본다.
2. J1939(8, 9, 10, 12, 13, 15장): 메시지의 종류를 나타내는 번호, 장치의 주소, 긴 데이터를 나눠 보내는 법을 익힌다.
3. ISOBUS의 큰 그림(18, 20, 23, 26장): 버스의 구성, 트랙터가 알려 주는 기본 정보, 여러 장치를 하나로 묶는 단위를 본다.
4. 화면과 작업 기록(29, 32, 36장과 41, 45, 48장): VT와 TC의 기초를 본다.
5. 실습(55장): 로그를 읽으며 VT와 TC의 흐름을 따라간다.

장비를 연결하고 점검하는 사람은 J1939의 핵심 장(8, 9, 12, 13, 15장)을 훑고 18~28장으로 넘어간다. VT와 TC를 붙이는 일은 29~31장, 40장, 41~45장에 있다. 현장에서는 [흔한 실수와 문제 해결](/study/isobus/appendix-troubleshooting), [PGN과 SPN 목록](/study/isobus/appendix-pgn-spn), [DDI 목록](/study/isobus/appendix-ddi)을 펼쳐 본다.

장치나 소프트웨어를 직접 만드는 사람은 바이트 배치와 구현 규칙을 다루는 절까지 모두 읽는다. 표준의 구조대로 값을 찾아보고 싶으면 아래 "표준 정리"를 함께 본다.

## 학습 로드맵

바탕이 되는 통신(CAN과 J1939)을 먼저 쌓고, ISOBUS가 함께 쓰는 규칙(네트워크 구성, 트랙터와 작업기의 메시지, 네트워크 관리)을 익힌다. 그다음부터 VT와 TC 같은 기능으로 갈라진다. File Server와 Sequence Control도 같은 바탕 위에서 움직인다. 마지막 실습에서 모두 합쳐 본다.

![ISOBUS 스터디 학습 로드맵: 아홉 묶음의 흐름](/images/study-isobus/00-roadmap-light.png)
![ISOBUS 스터디 학습 로드맵: 아홉 묶음의 흐름](/images/study-isobus/00-roadmap-dark.png)

## 목차

### 통신과 CAN 기초 (1~7장)

- [1장 통신의 기초](/study/isobus/01-communication-basics): 기계끼리 대화하는 이유, 디지털 신호, 직렬 통신, 버스, 프로토콜
- [2장 CAN 통신 입문](/study/isobus/02-can-intro): CAN이 무엇이고 어디에 쓰이는지, 다른 통신 방식과 무엇이 다른지
- [3장 CAN 물리 계층](/study/isobus/03-can-physical): 두 전선의 전압 차로 0과 1을 보내는 방법, 종단 저항, 속도와 선 길이
- [4장 CAN 데이터 프레임](/study/isobus/04-can-data-frame): 메시지 한 개를 이루는 칸들의 역할과 로그에서 프레임을 읽는 법
- [5장 CAN 중재와 우선순위](/study/isobus/05-can-arbitration): 여러 장치가 동시에 보낼 때 충돌 없이 순서가 정해지는 원리
- [6장 CAN 에러 처리](/study/isobus/06-can-error): 오류를 찾아내는 다섯 가지 방법과 고장 난 장치가 버스에서 빠지는 과정
- [7장 CAN FD](/study/isobus/07-can-fd): 한 번에 더 많이, 더 빠르게 보내는 CAN FD와 ISOBUS의 관계

### SAE J1939 (8~17장)

- [8장 SAE J1939 입문](/study/isobus/08-j1939-intro): CAN 위에 규칙을 더한 J1939의 역할과 29비트 ID에 담긴 정보
- [9장 J1939 메시지 구조](/study/isobus/09-j1939-message): ID를 쪼개 메시지 종류(PGN)와 값 번호(SPN)를 읽는 법
- [10장 요청과 응답](/study/isobus/10-j1939-request-ack): 데이터를 달라고 요청하고 확인을 돌려주는 메시지
- [11장 Request2와 응답 시간](/study/isobus/11-j1939-request2-timing): 확장된 요청 메시지와, 얼마나 빨리 응답해야 하는지 정한 규칙
- [12장 주소와 NAME](/study/isobus/12-j1939-address-name): 1바이트 주소와 64비트 이름으로 장치를 구별하는 방법
- [13장 주소 클레임](/study/isobus/13-j1939-address-claim): 전원을 켠 장치들이 겹치지 않게 주소를 차지하는 절차
- [14장 NAME 관리와 네트워크 초기화](/study/isobus/14-name-management-init): 동작 중에 NAME을 바꾸는 명령과 전원을 켤 때의 순서
- [15장 Transport Protocol 기초](/study/isobus/15-tp-bam-cmdt): 8바이트보다 긴 데이터를 여러 프레임으로 나눠 보내는 두 방식
- [16장 TP 연결 규칙과 타이머](/study/isobus/16-tp-connection-rules): 연결을 열고, 잠시 멈추고, 닫는 규칙과 재전송
- [17장 Extended Transport Protocol](/study/isobus/17-etp): 1,785바이트보다 큰 데이터를 보내는 방법

### ISOBUS 개요와 네트워크 (18~21장)

- [18장 ISOBUS 개요](/study/isobus/18-isobus-overview): ISOBUS가 생긴 이유, 표준의 구성, 인증을 맡는 AEF
- [19장 네트워크 요구사항과 공통 서비스](/study/isobus/19-isobus-part1-requirements): ISO 11783 전체가 따르는 요구사항과 코드 데이터베이스
- [20장 ISOBUS 네트워크 구성](/study/isobus/20-isobus-network-topology): 트랙터와 작업기를 잇는 버스와 커넥터, 주요 장치의 역할
- [21장 네트워크 계층과 NIU](/study/isobus/21-niu-network-layer): 두 버스를 잇는 장치가 메시지를 넘기거나 걸러 내는 방법

### 트랙터와 작업기 메시지 (22~25장)

- [22장 트랙터 ECU](/study/isobus/22-tractor-ecu): 트랙터를 대표하는 장치의 등급, 조명, 키를 껐을 때의 전원, 안전 모드
- [23장 트랙터와 작업기 메시지 (1)](/study/isobus/23-implement-messages-basics): 메시지를 읽는 공통 규칙과 시간, 속도, 위치
- [24장 트랙터와 작업기 메시지 (2)](/study/isobus/24-hitch-pto-valve-control): 히치, PTO, 유압 밸브와 작업기가 트랙터를 제어하는 절차
- [25장 트랙터와 작업기 메시지 (3)](/study/isobus/25-settings-safety-messages): 언어와 단위 설정, 전체 정지와 Heartbeat 같은 안전 메시지

### 네트워크 관리와 진단 (26~28장)

- [26장 네트워크 관리와 Working Set](/study/isobus/26-isobus-network-mgmt): 여러 장치를 하나로 묶는 Working Set과 이를 알리는 메시지
- [27장 진단 (1)](/study/isobus/27-diagnostics-identification): 고장 코드의 구조, 장치의 제조사와 소프트웨어와 인증 정보
- [28장 진단 (2)](/study/isobus/28-diagnostics-dm-fmi): 지금 고장과 지난 고장을 알리는 메시지, 고장 종류 코드, 기능 목록

### Virtual Terminal (29~40장)

- [29장 Virtual Terminal 기초](/study/isobus/29-vt-basics): 트랙터 화면 하나로 여러 작업기를 조작하는 VT의 개념과 버전
- [30장 VT 화면 구성과 기술 데이터](/study/isobus/30-vt-display-technical-data): 화면의 영역과 소프트 키, VT가 자기 성능을 알려 주는 메시지
- [31장 VT 연결 관리](/study/isobus/31-vt-connection): 작업기가 VT에 연결해 화면을 올리고, 감시하고, 끝내는 흐름
- [32장 VT 오브젝트 풀 기초](/study/isobus/32-vt-object-pool-basics): 화면을 이루는 부품의 종류와 그 묶음을 VT로 보내는 과정
- [33장 오브젝트 레코드](/study/isobus/33-vt-object-records): 자주 쓰는 오브젝트가 바이트로 적히는 모양
- [34장 VT 화면 배치, User-Layout, 색](/study/isobus/34-vt-layout-color): 좌표와 겹침 같은 그리기 규칙, 사용자 배치 화면, 색
- [35장 오브젝트 풀 전송과 문자 집합](/study/isobus/35-vt-pool-transfer-charset): 풀을 나눠 보내고 일부만 고치는 방법, 화면 글자의 문자 집합
- [36장 VT 명령어 기초](/study/isobus/36-vt-commands-basics): 버튼 눌림 알림, 값 바꾸기, 화면 전환
- [37장 VT 명령 세부와 공통 규칙](/study/isobus/37-vt-command-details): 명령과 응답의 공통 규칙, 오류 코드, 기능별 명령
- [38장 매크로와 운전자 입력 처리](/study/isobus/38-vt-macro-input): 여러 명령을 묶어 실행하는 매크로와 운전자의 선택, 입력
- [39장 경보, 소리, 활성화 메시지](/study/isobus/39-vt-alarm-activation): 경보 화면과 경보음, VT가 작업기에 보내는 활성화 메시지
- [40장 보조 입력(AUX)](/study/isobus/40-vt-aux): 조이스틱과 버튼을 작업기 기능에 연결하는 방법

### Task Controller (41~50장)

- [41장 Task Controller 기초](/study/isobus/41-tc-basics): 작업을 기록하고 제어하는 TC의 역할, 섹션과 살포량 제어
- [42장 태스크와 시간 기록](/study/isobus/42-tc-task): TC가 다루는 작업 단위의 상태와 시간, 위치 기록
- [43장 TC 연결 관리](/study/isobus/43-tc-connection): 작업기가 TC에 연결하고 끊는 순서와 연결 메시지의 바이트
- [44장 여러 TC, Data Logger, TC 기능](/study/isobus/44-tc-multi-dl-functionality): 붙을 TC를 고르는 법, 기록 전용 장치, TC의 기능 단위
- [45장 TC 프로세스 데이터 기초](/study/isobus/45-tc-process-data-basics): 값의 뜻을 정하는 번호(DDI)와 값을 주고받는 메시지
- [46장 프로세스 데이터 명령](/study/isobus/46-tc-commands-pdack): 명령 번호의 뜻, 확인 응답, 값을 언제 보낼지 정하는 명령
- [47장 누적값, 로깅, Peer Control](/study/isobus/47-tc-totals-logging-peer): 누적값과 기본 로깅, 한 장치가 다른 장치의 목표값을 정하는 기능
- [48장 DDOP 기초](/study/isobus/48-ddop-basics): 작업기가 자기 구조와 데이터를 TC에 소개하는 방법
- [49장 DDOP 바이트 구성](/study/isobus/49-ddop-bytes): 붐 살포기 예로 보는 DDOP의 실제 바이트
- [50장 DDOP 전송 명령과 설계 점검](/study/isobus/50-ddop-commands-design): DDOP를 올리고 바꾸고 지우는 명령, 설계 점검표

### File Server와 Sequence Control (51~54장)

- [51장 File Server 기초](/study/isobus/51-file-server-basics): 버스 위의 공용 저장소인 File Server의 구조와 접근 흐름
- [52장 File Server 세부](/study/isobus/52-file-server-details): 저장 매체와 경로 문법, 오류 코드, 디렉터리를 읽는 바이트 예
- [53장 Sequence Control 기초](/study/isobus/53-sequence-control-basics): 밭 끝에서 돌 때마다 되풀이하는 조작을 기록했다가 재생하는 기능
- [54장 Sequence Control 세부](/study/isobus/54-sequence-control-details): 기록 데이터의 바이트 구조, 재생 메시지, 오류 처리

### 종합 실습 (55~57장)

- [55장 종합 실습 (1): 로그, VT, TC](/study/isobus/55-practice-log-vt-tc): CAN 로그를 해석하고 VT 화면과 TC 작업을 시나리오로 따라간다
- [56장 종합 실습 (2): ISOXML](/study/isobus/56-practice-isoxml): 농장 관리 컴퓨터와 TC가 주고받는 작업 파일을 읽고 쓴다
- [57장 종합 실습 (3): 바이너리 파일](/study/isobus/57-practice-binary-files): 처방 맵, 작업 기록, 위치 점 파일을 만들고 읽는다

### 부록

- [용어 사전](/study/isobus/appendix-glossary): 본문에 나오는 용어의 풀이 전체 목록
- [PGN과 SPN 목록](/study/isobus/appendix-pgn-spn): 자주 쓰는 메시지 번호와 값 번호
- [DDI 목록](/study/isobus/appendix-ddi): TC가 주고받는 값의 종류 번호
- [AEF 기능 단위](/study/isobus/appendix-aef-functionalities): 인증을 받는 기능 단위와 그 관계
- [흔한 실수와 문제 해결](/study/isobus/appendix-troubleshooting): 장비를 붙일 때 자주 겪는 문제의 증상, 원인, 해결 방법
- [참고 자료](/study/isobus/appendix-references): 표준 문서, 분석 도구, 오픈소스, 학습 자료

### 표준 정리

ISO 11783 표준을 학습 목적으로 다시 정리한 비공식 요약이다. 표준의 절 구조를 따라가므로, 본문 장을 읽은 뒤 값과 규칙을 찾아볼 때 펼쳐 본다. 물리 계층을 다루는 Part 2는 따로 정리하지 않았고, 전선과 커넥터는 3장과 20장에서 다룬다.

- Part 1: [시리즈 전체 구조와 공통 용어](/study/isobus/appendix-iso-part01)
- Part 3: [데이터 링크 계층](/study/isobus/appendix-iso-part03). CAN 식별자, PGN, 긴 데이터 전송
- Part 4: [네트워크 계층](/study/isobus/appendix-iso-part04). 버스를 잇는 장치와 메시지 전달, 거르기
- Part 5: [네트워크 관리](/study/isobus/appendix-iso-part05). NAME, 주소 클레임
- Part 6: Virtual Terminal
  - [VT의 동작](/study/isobus/appendix-iso-part06)
  - [코드표와 기본 오브젝트](/study/isobus/appendix-iso-part06-objects-1)
  - [속성, 창, 확장 오브젝트](/study/isobus/appendix-iso-part06-objects-2)
  - [전송, 기술 데이터, 저장, 명령](/study/isobus/appendix-iso-part06-commands)
  - [상태, 활성화, 보조 입력, 문자 집합](/study/isobus/appendix-iso-part06-messages)
- Part 7: 트랙터와 작업기 메시지
  - [파라미터](/study/isobus/appendix-iso-part07)
  - [메시지와 2018년 개정](/study/isobus/appendix-iso-part07-messages)
- Part 8: [파워트레인 메시지](/study/isobus/appendix-iso-part08)
- Part 9: [트랙터 ECU](/study/isobus/appendix-iso-part09)
- Part 10: Task Controller
  - [TC의 동작, 오브젝트, 메시지](/study/isobus/appendix-iso-part10)
  - [ISOXML 요소](/study/isobus/appendix-iso-part10-xml)
  - [링크 목록, TC 기능, DDOP 예](/study/isobus/appendix-iso-part10-ddop)
- Part 11: [데이터 사전](/study/isobus/appendix-iso-part11)
- Part 12: [진단](/study/isobus/appendix-iso-part12)
- Part 13: [File Server](/study/isobus/appendix-iso-part13)
- Part 14: [Sequence Control](/study/isobus/appendix-iso-part14)
