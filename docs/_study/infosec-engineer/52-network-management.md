---
title: "네트워크 관리와 원격 접속"
description: "장비의 상태를 묻고 듣는 SNMP의 구조와 세 버전, 텔넷과 SSH의 차이를 실제로 뜬 패킷으로 본다. 원격 접속을 노리는 공격을 막기 위해 snmpd.conf와 sshd_config를 한 줄씩 고친다."
date: 2026-12-22
tags: [정보보안기사, 네트워크 보안, SNMP, SSH, 텔넷, sshd_config]
prev: /study/infosec-engineer/51-mobile-wireless
next: /study/infosec-engineer/53-network-tools
---

# 네트워크 관리와 원격 접속

::: info 학습 목표
- 폴링과 이벤트 리포팅을 함께 쓰는 까닭을 설명하고, SNMP의 161번과 162번을 방향으로 구분할 수 있다.
- SNMP의 세 버전을 비교하고, 서버와 라우터의 설정에서 취약한 줄을 고칠 수 있다.
- 텔넷과 SSH의 차이를 패킷으로 설명하고, 호스트 키 경고가 떴을 때 할 일을 판단할 수 있다.
- `sshd_config`에서 위험한 줄을 찾아 고치고, 실제로 쓰이는 값을 확인할 수 있다.
:::

::: tip 시작하기 전에
SSH는 [8장](/study/infosec-engineer/08-key-exchange)의 디피-헬먼과 [9장](/study/infosec-engineer/09-public-key)의 공개키를 함께 쓴다. 접속 기록을 읽는 법은 [35장](/study/infosec-engineer/35-logs)에서 배웠다.
:::

지난달 어느 토요일 새벽, 농장 현장의 무선 공유기가 꺼졌다. 전원 어댑터가 빠진 것이다. 카메라와 센서가 모두 이 공유기에 붙어 있었으니 온실의 영상과 온도 기록도 함께 끊겼다. 소라가 안 것은 월요일 아침, 온실에 들어간 준호의 전화를 받고서다.

그런데 처음부터 알고 있던 장비가 하나 있었다. [49장](/study/infosec-engineer/49-devices-vlan)의 스위치 `SW1`이다. 공유기가 꽂힌 13번 포트의 신호가 끊기는 순간을 `SW1`은 보았다. 아무도 묻지 않았고, 누구에게 알리라는 설정도 없었을 뿐이다.

장비가 아는 것을 앉은자리에서 묻고 듣는 일이 네트워크 관리이고, 멀리 있는 장비에 들어가 고치는 일이 원격 접속이다. 이 장은 앞의 일을 맡는 SNMP와 뒤의 일을 맡는 SSH를 차례로 본다. 둘 다 운영자에게 편한 만큼 공격자에게도 편한 길이다. 장비의 이름과 통신량을 앉아서 물어볼 수 있고, 비밀번호 하나면 서버의 셸이 열린다. 그래서 공격자가 같은 길을 쓰면 어떻게 되는지를 함께 보고 설정을 한 줄씩 고친다.

살펴본 필기 스물한 회차에서 여덟 문항, 실기 서른두 회차에서 일곱 문항이 나왔다. 한 회차의 문항이 훨씬 적은 실기에서 이만큼이니 실기를 준비할 때 더 힘을 실을 장이고, 그 일곱 가운데 다섯이 SNMP를 물었다. 서버의 출력은 록키 리눅스 9.9에서 Net-SNMP 5.9.1과 OpenSSH 9.9로 돌린 것이다.

## 1. 네트워크 관리의 기능

장비를 관리한다고 하면 무엇을 해야 할까? 국제 표준은 할 일을 [다섯으로 나누고](https://www.rfc-editor.org/rfc/rfc6632.html) 첫 글자를 따서 **FCAPS**라고 부른다.

| 기능 | 하는 일 | 새싹농장의 보기 |
|---|---|---|
| 장애 관리(Fault) | 고장을 알아채고 되살린다 | 공유기가 꺼지면 알리기 |
| 구성 관리(Configuration) | 장비와 설정을 적어 두고 바꾼다 | 스위치 설정의 사본 두기 |
| 계정 관리(Accounting) | 누가 얼마나 썼는지 잰다 | 구역마다 통신량 재기 |
| 성능 관리(Performance) | 붐비고 느려지는 곳을 찾는다 | 회선의 사용률 보기 |
| 보안 관리(Security) | 접근을 막고 기록을 살핀다 | 관리 접속의 기록 보기 |

셋째가 헷갈리기 쉽다. 여기서 말하는 계정은 로그인하는 계정이 아니라 사용량의 장부다. 쓴 만큼 요금을 매기는 데 쓰는 기록이라 과금 관리라고도 한다. 토요일의 일은 첫째인 장애 관리가 비어 있어서 생겼다.

장비의 상태를 알아내는 방법은 둘이다. 관리하는 쪽이 때맞춰 묻는 것이 **폴링**(polling)이고, 장비가 일이 생겼을 때 스스로 알리는 것이 **이벤트 리포팅**(event reporting)이다. 35장에서 본 syslog도 장비가 스스로 보내는 쪽에 든다.

어느 한쪽만으로는 모자란다. 5분마다 묻는다면 방금 멈춘 장비를 길게는 5분 동안 모르고 지낸다. 그렇다고 1초마다 물으면 묻고 답하는 일만으로 회선이 바빠진다. 알림만 기다리는 것은 더 위험하다. 전원이 빠진 공유기는 자기가 꺼졌다고 알릴 수 없으니, 조용한 까닭이 멀쩡해서인지 죽어서인지 가릴 수 없다. 그래서 급한 일은 알림으로 바로 듣고, 알리지 못하는 장비는 물어도 답이 없는 것으로 알아챈다. 두 방식을 고르는 이야기는 관측성 스터디의 [Pull/Push와 카디널리티](/study/observability/04-pull-push-cardinality)에서 더 볼 수 있다.

## 2. SNMP의 구조와 버전

스위치, 라우터, 서버는 만든 회사가 저마다 다르다. 회사마다 묻는 방법까지 다르다면 한 화면에 모아 볼 수 없다. 그래서 묻고 답하고 알리는 말을 하나로 정한 것이 **SNMP**(Simple Network Management Protocol, 단순 네트워크 관리 프로토콜)다.

![관리자가 에이전트의 161번 포트로 묻고 답을 받으며, 에이전트는 관리자의 162번 포트로 먼저 알리는 SNMP의 구조](/images/study-infosec-engineer/52-snmp-structure-light.png)
![관리자가 에이전트의 161번 포트로 묻고 답을 받으며, 에이전트는 관리자의 162번 포트로 먼저 알리는 SNMP의 구조](/images/study-infosec-engineer/52-snmp-structure-dark.png)

묻는 쪽을 관리자(manager), 장비 안에서 답하는 프로그램을 에이전트(agent)라고 한다. 새싹농장에서는 로그 서버 `log`가 관리자를 맡았다. 포트 둘은 누가 듣고 있는지로 가른다. 161번(UDP)은 에이전트가 물음을 듣는 문이고, 162번(UDP)은 관리자가 알림을 듣는 문이다. 그러니 둘 사이의 방화벽에는 방향이 반대인 규칙 둘이 필요하다. 161번만 열면 물어볼 수는 있는데 알림이 오지 않는다.

에이전트가 답할 수 있는 값에는 모두 번호가 있다. 가지를 뻗는 나무처럼 점으로 이어 적어서, `1.3.6.1.2.1.1.5.0`은 장비의 이름을 가리킨다. 이 번호가 **OID**(Object Identifier, 객체 식별자)다. 어느 번호에 어떤 값이 있는지를 모은 목록은 **MIB**(Management Information Base, 관리 정보 베이스)라고 한다. MIB를 적는 규칙에도 SMI(Structure of Management Information)라는 이름이 따로 있다.

MIB 덕분에 사람은 번호 대신 이름으로 묻는다. `log`에서 `web`의 이름과 둘째 랜카드의 상태를 물어 보았다.

```text
$ snmpget -v2c -c public 192.168.10.10 sysName.0 ifOperStatus.2
SNMPv2-MIB::sysName.0 = STRING: web
IF-MIB::ifOperStatus.2 = INTEGER: up(1)
```

`up(1)`이면 이어져 있고 `down(2)`이면 끊어진 것이다. 이 물음을 5분마다 되풀이하면 폴링이 된다. 이런 물음까지 넣어 SNMP가 주고받는 메시지는 일곱 가지만 알면 된다.

| 메시지 | 보내는 쪽 | 하는 일 |
|---|---|---|
| GetRequest | 관리자 | 값 하나를 묻는다 |
| GetNextRequest | 관리자 | 다음 번호의 값을 묻는다 |
| GetBulkRequest | 관리자 | 여러 값을 한꺼번에 묻는다 |
| SetRequest | 관리자 | 값을 바꾼다 |
| Response | 에이전트 | 물음에 답한다 |
| Trap | 에이전트 | 일이 생겼다고 알린다 |
| InformRequest | 에이전트 | 알리고 확인을 받는다 |

눈여겨볼 것은 SetRequest와 Trap(트랩)이다. SetRequest가 있으니 SNMP로는 묻기만 하는 것이 아니라 포트를 끄는 일까지 할 수 있다. 트랩은 한 번 보내고 끝이라서, 가는 길에 사라져도 장비는 모른다. 그래서 2판에는 받았다는 답이 올 때까지 다시 보내는 InformRequest(인폼)가 더해졌다. 여러 값을 한꺼번에 묻는 GetBulkRequest도 2판에서 나왔다.

랜카드가 끊겼다는 알림을 트랩과 인폼으로 한 번씩 보내고 패킷을 떠 보면 차이가 보인다. 필요한 칸만 옮겼다.

```text
192.168.10.10.39480 > 192.168.20.30.162:  V2Trap(111)
192.168.10.10.36976 > 192.168.20.30.162:  Inform(74)
192.168.20.30.162 > 192.168.10.10.36976:  GetResponse(74)
```

첫 줄의 트랩에는 답이 없고, 둘째 줄의 인폼에는 셋째 줄의 답이 돌아왔다.

이렇게 모은 값을 그림으로 그려 주는 도구도 있다. MRTG(Multi Router Traffic Grapher)는 라우터의 통신량을 SNMP로 읽어 웹 화면의 [그래프로](https://oss.oetiker.ch/mrtg/doc/mrtg.en.html) 보여 준다. 평소의 모양을 알고 있으면 회선이 갑자기 차오르는 것을 눈으로 먼저 알아챈다.

### 커뮤니티 문자열은 평문으로 간다

1판과 2판(v2c)은 묻는 사람을 **커뮤니티 문자열**(community string, 커뮤니티 스트링)로 확인한다. 물음에 든 글자가 장비에 적힌 것과 같으면 답한다. 비밀번호 구실을 하는 셈인데 암호화하지 않는다. 문자열을 `Barn7-watch`로 정해 두고 물음과 답을 패킷으로 뜨면 그대로 보인다.

```text
192.168.20.30.34654 > 192.168.10.10.161:  { SNMPv2c C="Barn7-watch" { GetRequest(28) R=1385238475  .1.3.6.1.2.1.1.5.0 } }
192.168.10.10.161 > 192.168.20.30.34654:  { SNMPv2c C="Barn7-watch" { GetResponse(31) R=1385238475  .1.3.6.1.2.1.1.5.0="web" } }
```

`C=` 뒤가 커뮤니티 문자열이고, 맨 뒤가 묻는 번호와 그 답이다. 같은 길을 엿듣는 사람은 셋을 모두 읽고, 그다음부터는 관리자인 척 물을 수 있다.

엿들을 필요가 없을 때도 있다. 읽기에는 `public`, 쓰기에는 `private`를 쓰는 것이 오랜 관례라서, 누구나 이 둘부터 넣어 본다. 소라가 손대기 전의 `web`이 바로 그 상태였다.

```text
$ snmpset -v2c -c private 192.168.10.10 sysLocation.0 s "changed"
SNMPv2-MIB::sysLocation.0 = STRING: changed
```

바뀐 것은 장비를 둔 곳을 적는 칸 하나다. 라우터였다면 같은 방법으로 포트를 끌 수도 있다. 읽기만 된다고 안심할 일도 아니다. 장비의 이름과 운영체제, 붙어 있는 주소가 다 나오니 공격자에게 구성도를 건네주는 셈이다. 바깥에 열려 있으면 [57장](/study/infosec-engineer/57-ddos)의 반사 공격에도 쓰인다.

### 3판이 고친 것

3판(v3)은 모두가 함께 쓰는 문자열 대신 사용자를 둔다. 사용자마다 인증에 쓸 비밀번호와 암호화에 쓸 비밀번호를 정하고, 어디까지 요구할지를 세 단계로 고른다.

| 보안 수준 | 인증 | 암호화 |
|---|---|---|
| noAuthNoPriv | 이름만 본다 | 하지 않는다 |
| authNoPriv | 한다 | 하지 않는다 |
| authPriv | 한다 | 한다 |

쓸 것은 마지막의 authPriv다. 같은 물음을 authPriv로 보내고 다시 떠 보았다. 암호문은 앞부분만 남기고 줄을 나눠 적었다.

```text
192.168.20.30.60094 > 192.168.10.10.161:  { SNMPv3 { F=apr } { USM B=1 T=2 U="nms" }
    { ScopedPDU [!scoped PDU]5d_81_d9_b8_de_74_41_ef… } }
```

이번에는 무엇을 물었는지 알아볼 수 없다. `F=apr`의 `a`와 `p`가 인증과 암호화를 켰다는 표시다. 그대로 보이는 것은 사용자의 이름 `nms`와, 에이전트가 켜진 횟수 `B`, 켜진 뒤로 흐른 초 `T`다. 이 시각이 [150초](https://www.rfc-editor.org/rfc/rfc3414.html) 넘게 어긋난 물음은 버리므로, 엿들은 물음을 녹음했다가 나중에 다시 보내도 통하지 않는다. 이렇게 물음에 실은 값마다 막는 공격이 달라서, 실기가 둘을 짝지어 물은 적이 있다.

| 물음에 싣는 값 | 막는 공격 |
|---|---|
| 에이전트의 번호(엔진 ID), 켜진 횟수와 시간 | 재전송 |
| 사용자의 이름과 인증값 | 신분 위장, 위변조 |
| 암호화에 쓰는 값 | 엿듣기 |

시험에는 규격에 적힌 이름으로 나올 수 있다. 첫 줄은 `msgAuthoritativeEngineID`, `msgAuthoritativeEngineBoots`, `msgAuthoritativeEngineTime`, 둘째 줄은 `msgUserName`과 `msgAuthenticationParameters`, 셋째 줄은 `msgPrivacyParameters`다.

인증과 암호화를 맡는 이 부분을 USM(User-based Security Model)이라고 한다. 어느 사용자가 어느 번호까지 보고 바꿀 수 있는지는 VACM(View-based Access Control Model)이 맡는다. 이제 세 버전을 나란히 놓고 볼 수 있다.

| 견줄 것 | v1 | v2c | v3 |
|---|---|---|---|
| 확인하는 방법 | 커뮤니티 문자열 | 커뮤니티 문자열 | 사용자와 인증값 |
| 암호화 | 없다 | 없다 | authPriv이면 한다 |
| 더해진 것 | 처음 나온 판 | GetBulk, Inform | USM, VACM |

2판이라는 이름만 보고 보안이 나아졌다고 여기기 쉽다. v2c가 더한 것은 메시지 두 가지이고, 확인하는 방법은 1판 그대로다. 인증과 암호화는 3판부터다.

### 서버와 스위치에서 고칠 줄

`web`의 `/etc/snmp/snmpd.conf`에는 이 두 줄이 있었다.

```text
rocommunity public
rwcommunity private
```

`ro`는 읽기만(read-only), `rw`는 쓰기까지(read-write)라는 뜻이다. 두 줄에 문제가 셋 있다. 문자열이 누구나 아는 값이고, 물을 수 있는 주소를 정하지 않았고, 쓰기까지 열려 있다. 소라는 두 줄을 지우고 3판으로 바꿨다.

```text
agentAddress udp:192.168.10.10:161
createUser nms SHA-256 "wateringcan-19-moon" AES "sprout-lantern-73"
rouser nms priv .1.3.6.1.2.1
```

첫 줄은 물음을 들을 주소이고, 둘째 줄은 사용자와 두 비밀번호다. 셋째 줄은 `nms`에게 읽기만(`ro`), 암호화한 물음만(`priv`), 적어 둔 번호 아래만 [허락한다](http://www.net-snmp.org/docs/man/snmpd.conf.html). 인증만 하고 암호화하지 않은 채 물으면 이렇게 거절된다.

```text
Reason: authorizationError (access denied to that object)
```

2판밖에 모르는 옛 장비가 남아 있다면 빈틈을 줄여서 쓴다. 쓰기를 없애고, 문자열을 짐작하기 어렵게 바꾸고, 물을 수 있는 주소를 관리자 하나로 좁힌다.

```text
rocommunity Barn7-watch 192.168.20.30 .1.3.6.1.2.1
```

이렇게 해 두고 다른 주소에서 물어 보니, 문자열이 맞는데도 `Timeout: No Response`만 나왔다. 그래도 평문이라는 것은 달라지지 않으니, 엿들을 수 있는 구간으로는 내보내지 않는다.

스위치와 라우터에서 SNMP를 쓰지 않는다면 `no snmp-server` 한 줄로 [끈다](https://www.cisco.com/c/en/us/td/docs/ios-xml/ios/snmp/configuration/15-mt/snmp-15-mt-book/nm-snmp-cfg-snmp-support.html). 실기가 이 명령을 물었다. `SW1`에서는 3판을 켜고, 포트가 끊기면 `log`에 알리게 했다. 비밀번호는 줄여 적었다.

```text
access-list 20 permit host 192.168.20.30              ! 물을 수 있는 주소
snmp-server group FARM v3 priv access 20              ! 암호화한 물음만 받는다
snmp-server user nms FARM v3 auth sha ... priv aes 128 ...
snmp-server enable traps snmp linkdown linkup         ! 포트가 끊기고 이어질 때
snmp-server host 192.168.20.30 version 3 priv nms     ! 알림을 받을 곳
```

이제 공유기가 또 꺼지면 `SW1`이 13번 포트가 끊겼다는 트랩을 바로 보낸다.

주요정보통신기반시설을 점검하는 상세가이드(2026년판)도 같은 것을 본다. 쓰지 않으면 끄고, 쓴다면 3판으로 하고, 문자열에 `public`과 `private`를 쓰지 않고, 물을 수 있는 주소를 정한다. 커뮤니티 문자열의 길이는 글자를 두 종류 섞으면 10자, 세 종류 섞으면 8자 이상이다.

## 3. 텔넷과 SSH

장비가 멈춘 것을 알았다면 이제 들어가서 고칠 차례다. 멀리 있는 장비의 셸을 여는 가장 오래된 방법이 **텔넷**(Telnet)이다. 23번 포트(TCP)로 붙어서, 친 글자를 그대로 보내고 돌아온 글자를 그대로 보여 준다. 실습 서버에 텔넷으로 들어가 `id`를 치고 나와 보았다. 화면은 이렇게 시작한다.

```text
Kernel 5.14.0-741.37.1.el9_9.aarch64 on aarch64
web login: sora
Password:
```

비밀번호를 쳐도 화면에는 아무것도 나타나지 않는다. 이때 떠 둔 패킷에서 접속한 쪽이 보낸 글자만 이어 붙이면 이렇게 나온다. 엔터는 `⏎`로 적었다.

```text
sora⏎Seed-tray-41⏎id⏎exit⏎
```

이름과 비밀번호와 명령이 모두 있다. 화면에 비밀번호가 보이지 않은 것은 서버가 글자를 되돌려 주지 않아서일 뿐이고, 전선 위로는 그대로 지나갔다.

화면의 첫 줄도 그냥 넘기지 않는다. 로그인하기도 전에 커널의 판을 알려 주고 있다. 공격자는 이런 글로 알려진 취약점이 있는 판인지 먼저 찾아본다. FTP 서버도 붙자마자 `220 (vsFTPd 3.0.5)`처럼 이름과 판을 대는 일이 많고, 비밀번호를 평문으로 보내는 것도 텔넷과 같다. 이 인사말을 배너(banner)라고 한다. 텔넷의 배너는 [34장](/study/infosec-engineer/34-unix-services)의 `/etc/issue.net`에서, FTP의 배너는 [66장](/study/infosec-engineer/66-ftp)의 `ftpd_banner`로 고친다.

**SSH**(Secure Shell)는 텔넷이 하던 일을 암호화해서 한다. 22번 포트(TCP)로 붙고, 세 층이 차례로 [일을 나눠 맡는다](https://www.rfc-editor.org/rfc/rfc4251.html).

![전송 계층이 암호화한 통로를 만들고, 사용자 인증 계층이 사람을 확인하고, 연결 계층이 통로를 나눠 쓰는 SSH의 흐름](/images/study-infosec-engineer/52-ssh-steps-light.png)
![전송 계층이 암호화한 통로를 만들고, 사용자 인증 계층이 사람을 확인하고, 연결 계층이 통로를 나눠 쓰는 SSH의 흐름](/images/study-infosec-engineer/52-ssh-steps-dark.png)

전송 계층이 먼저 디피-헬먼으로 키를 나눠 암호화한 통로를 만든다. 이때 서버는 2번에서처럼 자기 호스트 키(host key)로 서명해 진짜 `web`임을 보인다. 그다음 사용자 인증 계층이 들어온 사람을 확인한다. 비밀번호로 확인하더라도 통로가 이미 만들어진 다음이라 엿듣는 사람에게는 보이지 않는다. 마지막으로 연결 계층이 통로 하나를 여러 갈래로 나눠 셸과 파일 전송과 포트 전달에 쓴다. 66장의 SFTP가 이 위에서 돈다.

| 견줄 것 | 텔넷 | SSH |
|---|---|---|
| 포트 | 23번(TCP) | 22번(TCP) |
| 암호화 | 없음 | 접속 전체 |
| 서버 확인 | 없음 | 호스트 키 |
| 사용자 확인 | 비밀번호 | 비밀번호, 공개키 |
| 함께 하는 일 | 없음 | 파일 전송, 포트 전달 |

SSH가 하지 않는 일도 알아 둔다. 서버로 오는 패킷을 주소와 포트로 걸러 내는 것은 방화벽의 일이고, SSH는 22번으로 맺은 접속 하나의 속을 지킬 뿐이다.

### 처음 보는 서버라고 묻는 까닭

소라가 `web`에 처음 붙었을 때 SSH는 이렇게 물었다.

```text
$ ssh sora@192.168.10.10
The authenticity of host '192.168.10.10 (192.168.10.10)' can't be established.
ED25519 key fingerprint is: SHA256:KMHAeWRLNhqoCvX6P5CqHknKzDA1trGp9ai/dyEcdMc
This key is not known by any other names.
Are you sure you want to continue connecting (yes/no/[fingerprint])?
```

웹 브라우저라면 [13장](/study/infosec-engineer/13-pki)의 인증기관이 서버의 공개키를 보증해 준다. SSH는 보통 그런 곳 없이 쓰므로 처음 한 번은 사람이 확인해야 한다. 서버 앞에 앉아 호스트 키의 지문(fingerprint, 키를 해시해 줄인 값)을 뽑고, 화면에 나온 것과 견준다.

```text
# ssh-keygen -lf /etc/ssh/ssh_host_ed25519_key.pub
256 SHA256:KMHAeWRLNhqoCvX6P5CqHknKzDA1trGp9ai/dyEcdMc root@web (ED25519)
```

지문이 같으면 `yes`를 친다. 소라의 PC는 이 키를 `~/.ssh/known_hosts`에 적어 두고 다음부터는 스스로 견준다. 그러다 키가 달라지면 이렇게 알리고 끊는다. 가운데 몇 줄은 뺐다.

```text
@    WARNING: REMOTE HOST IDENTIFICATION HAS CHANGED!     @
IT IS POSSIBLE THAT SOMEONE IS DOING SOMETHING NASTY!
Someone could be eavesdropping on you right now (man-in-the-middle attack)!
It is also possible that a host key has just been changed.
Host key verification failed.
```

까닭은 둘 가운데 하나다. 서버를 새로 깔아 키가 바뀌었거나, 누가 가운데에 끼어들었다. `known_hosts`에서 그 줄을 지우면 경고는 사라지지만, 그 전에 서버를 맡은 사람에게 키를 바꿨는지 묻고 새 지문을 견준다. 묻지도 않고 지우는 것은 울리는 경보기를 꺼 버리는 것과 같다.

### 비밀번호 대신 공개키로

SSH는 비밀번호 말고 공개키로도 사람을 확인한다. 소라는 자기 PC에서 키 한 벌을 만들고 공개키만 서버에 올렸다.

```text
$ ssh-keygen -t ed25519
$ ssh-copy-id sora@192.168.10.10
```

공개키는 서버의 `~/.ssh/authorized_keys`에 한 줄로 들어간다. 로그인할 때 PC가 개인키로 서명하면 서버가 이 공개키로 확인한다. 개인키는 PC를 떠나지 않으므로 서버가 뚫려도 새지 않는다. 비밀번호 로그인까지 꺼 두면, 바깥에서 아무리 넣어 보아도 맞힐 비밀번호가 없다.

대신 개인키 파일이 비밀번호의 자리를 차지한다. 키를 만들 때 묻는 비밀번호(passphrase)를 비워 두면, 파일을 베껴 간 사람이 곧 소라가 된다. 서버에서는 `authorized_keys`에 모르는 줄이 없는지 본다. 한번 들어온 공격자가 자기 공개키를 한 줄 적어 두면, 비밀번호를 바꿔도 계속 들어온다.

## 4. 원격 접속을 노리는 공격

SSH가 엿듣기를 막으면 공격자는 정문으로 온다. [시험 안내](/study/infosec-engineer/exam-guide)에서 본 12월 22일 새벽의 기록을 이어서 읽어 보자. 3시 11분에 `web`에서 root의 비밀번호를 넣어 보던 사람은 1분쯤 뒤부터 옆의 `ftp`로 옮겨 이름을 바꿔 가며 시도한다.

```text
Dec 22 03:12:40 ftp sshd[4163]: Invalid user admin from 198.51.100.23 port 50188
Dec 22 03:12:43 ftp sshd[4163]: Failed password for invalid user admin from 198.51.100.23 port 50188 ssh2
Dec 22 03:12:51 ftp sshd[4170]: Invalid user test from 198.51.100.23 port 50196
Dec 22 03:12:54 ftp sshd[4170]: Failed password for invalid user test from 198.51.100.23 port 50196 ssh2
```

`Invalid user`는 서버에 없는 이름이라는 뜻이다. 어느 리눅스에나 있는 root를 두드려 본 다음, 있을 만한 이름을 하나씩 넣어 보고 있다. [22장](/study/infosec-engineer/22-access-control-attacks)의 무차별 대입, 비밀번호 스프레이, 크리덴셜 스터핑이 SSH에서도 똑같이 벌어지는 것이다. 막는 방법은 세 겹이다.

1. 문을 아무에게나 보이지 않는다. 소라는 그날 바로 방화벽에서 22번을 바깥에 닫았다.
2. 맞힐 것을 없앤다. 비밀번호 로그인을 끄고 공개키만 받는다.
3. 많이 넣지 못하게 한다. 접속 한 번에 틀릴 수 있는 횟수를 줄이고, [33장](/study/infosec-engineer/33-unix-accounts)의 계정 잠금을 켠다.

OpenSSH 9.8부터는 실패를 되풀이한 주소를 서버가 스스로 얼마 동안 [받지 않기도 한다](https://www.openssh.org/txt/release-9.8). 22번을 다른 번호로 옮기는 것은 아무 데나 두드려 보는 시도를 줄여 줄 뿐이다. 옮긴 자리는 [54장](/study/infosec-engineer/54-scanning)의 스캔 한 번이면 드러난다.

### 방화벽을 지나는 포트 전달

연결 계층이 하는 일 가운데 **포트 전달**(port forwarding, SSH 터널링)은 편한 만큼 조심해서 쓴다. 소라의 PC에서 이렇게 쳤다고 하자.

```text
$ ssh -L 3306:192.168.20.10:3306 sora@192.168.10.10
```

내 PC의 3306번으로 온 접속을 `web`까지 SSH에 실어 보내고, `web`이 거기서 `db`(192.168.20.10)의 3306번으로 이어 주라는 뜻이다.

![소라의 PC에서 DB로 바로 가는 접속은 방화벽이 막고, SSH 속에 넣은 DB 접속은 22번으로 보여 지나가는 그림](/images/study-infosec-engineer/52-port-forward-light.png)
![소라의 PC에서 DB로 바로 가는 접속은 방화벽이 막고, SSH 속에 넣은 DB 접속은 22번으로 보여 지나가는 그림](/images/study-infosec-engineer/52-port-forward-dark.png)

방화벽은 사무실에서 `db`의 3306번으로 바로 가는 접속을 막는다. 그런데 그림의 접속은 `web`으로 가는 22번으로만 보이고 속은 암호화되어 있다. 운영자에게는 요긴하지만, 소라의 PC나 계정을 훔친 사람에게도 똑같이 열리는 길이다. 쓸 일이 없는 서버에서는 꺼 둔다. 끄고 나서 같은 명령을 치면 로그인은 되어도 DB로 가는 길은 거절된다.

```text
channel 2: open failed: administratively prohibited: open failed
```

### 재택근무와 원격 제어 프로그램

SSH만 잠근다고 끝나지 않는다. 윈도우의 원격 데스크톱(RDP)은 3389번 포트를 쓰는데, 바깥에 열어 두면 SSH와 똑같은 일을 겪는다. 이 문은 [30장](/study/infosec-engineer/30-windows-hardening)에서 잠근다.

집에서 일하는 사람에게는 순서를 정해 준다. 먼저 VPN으로 회사 망에 붙는다. 이때 비밀번호 말고 하나를 더 확인하는 다중 인증을 건다. 누가 언제 들어왔는지 기록해 살피고, 오래 쉬는 접속은 끊는다. PC에 원격 제어 프로그램만 깔아 두고 VPN 없이 바로 붙게 하면 이 모두를 건너뛴다. 회사가 모르는 문이 하나 생기는 셈이다. VPN의 종류와 재택근무의 접속은 [62장](/study/infosec-engineer/62-vpn-ipsec)에서 이어진다.

## 5. SSH 서버 점검

이제 `web`의 SSH 서버를 고친다. 설정 파일은 `/etc/ssh/sshd_config`다. 록키 리눅스 9는 이 파일의 앞쪽에서 `/etc/ssh/sshd_config.d/` 아래의 파일들을 불러 읽는다. 그래서 소라는 본 파일을 건드리지 않고 그 아래에 `10-saessak.conf`를 새로 만들었다.

```text
PermitRootLogin no
PasswordAuthentication no
AllowUsers sora@192.168.30.11 backup@192.168.20.30
MaxAuthTries 3
LoginGraceTime 30
ClientAliveInterval 300
ClientAliveCountMax 1
X11Forwarding no
AllowTcpForwarding no
Banner /etc/issue.net
```

앞의 세 줄은 누가 들어올 수 있는지를 정한다. `PermitRootLogin no`는 root로 바로 들어오는 길을 막는다. 자기 계정으로 들어와 33장의 sudo를 쓰게 해야 누가 했는지가 남는다. `PasswordAuthentication no`는 비밀번호로 들어오는 길을 끄고 공개키만 받는다. 키를 올리기 전에 켜면 아무도 들어오지 못하니 차례를 지킨다.

`AllowUsers`에는 받아 줄 계정과 그 계정이 올 주소를 함께 적는다. 여기에 없으면 맞는 키를 가져와도 거절된다. 둘 이상이면 `sora@192.168.30.11 backup@192.168.20.30`처럼 한 줄에 이어 적는다. 뒤의 것은 새벽 4시마다 `web`의 파일을 가져가는 `log`의 계정이다. 소라만 적었다면 이 일이 막혔을 것이다. 준호의 이름은 없다. 준호가 [33장](/study/infosec-engineer/33-unix-accounts)에서처럼 `web`에 들어와 하던 일은 사고 뒤에 주문 관리 화면으로 옮겼기 때문이다. 비밀번호 로그인을 껐으니 이 계정의 공개키도 미리 올려 둔다. 사무실 전체를 받으려면 주소 자리에 `192.168.30.*`나 `192.168.30.0/24`를 적는다.

가운데 네 줄은 얼마나 기다려 줄지를 정한다. `MaxAuthTries 3`이면 접속 한 번에 세 번째로 틀렸을 때 끊는다. 기본값은 6이다. `LoginGraceTime 30`은 로그인을 마칠 때까지 30초만 기다린다. `ClientAliveInterval`과 `ClientAliveCountMax`는 응답 없는 상대를 정리한다. 300초마다 살아 있느냐고 묻고, 답이 한 번 없으면 끊는다.

나머지 세 줄은 셸 말고 더 해 주는 일이다. `X11Forwarding`은 서버의 그래픽 창을 PC에 띄우는 기능이고, `AllowTcpForwarding`은 4절의 포트 전달이다. 쓸 일이 없으니 둘 다 껐다. `Banner`는 로그인하기 전에 보여 줄 경고문이 든 파일이다.

::: warning 교재와 지금이 다른 것
쉬는 접속을 10분 만에 끊으려면 `ClientAliveInterval 600`과 `ClientAliveCountMax 0`을 적으라는 자료가 있다. 2020년의 [OpenSSH 8.2](https://www.openssh.org/txt/release-8.2)부터 이 0은 끊지 말라는 뜻이다. 게다가 이 설정이 보는 것은 사람이 치고 있는지가 아니라 상대 프로그램이 답하는지다. 실습에서도 가만히 둔 접속은 끊기지 않고, 멈춰 세운 클라이언트만 끊겼다. 사람이 쉬는 접속은 [31장](/study/infosec-engineer/31-unix-basics)의 `TMOUT=600`으로 끊는다.

옛 설정인 `Protocol 2`도 쓸모가 없어졌다. SSH 1판을 서버에서 [아예 없앴기](https://www.openssh.org/txt/release-7.4) 때문이다. `PermitRootLogin`의 기본값도 예전의 `yes`가 아니라 `prohibit-password`다. [2015년에 바뀌었고](https://www.openssh.org/txt/release-7.0), 비밀번호로는 막고 공개키로는 root를 들여보낸다. 시험에서 root의 원격 접속을 막는 값을 물으면 예나 지금이나 `PermitRootLogin no`로 답한다.
:::

### 먼저 나온 값이 이긴다

고친 다음에는 정말 그렇게 도는지 서버에게 묻는다. `sshd -t`는 문법만 보고, `sshd -T`는 실제로 쓰일 값을 모두 보여 준다. 이 확인을 건너뛰면 어떤 일이 생기는지, `10-saessak.conf`를 만들기 전의 서버에서 본 파일의 맨 끝에 두 줄을 더하고 물어 보았다.

```text
# tail -2 /etc/ssh/sshd_config
PermitRootLogin no
X11Forwarding no
# sshd -T | grep -E "^(permitrootlogin|x11forwarding)"
permitrootlogin no
x11forwarding yes
```

`X11Forwarding`은 분명히 `no`라고 적었는데 `yes`가 나왔다. sshd는 같은 설정이 여러 번 나오면 [먼저 나온 값](https://man.openbsd.org/sshd_config.5)을 쓴다. 뒤에 적은 것이 앞의 것을 덮으리라고 짐작하기 쉬운데 거꾸로다. 록키 리눅스 9에는 처음부터 `sshd_config.d/50-redhat.conf`가 있고 거기에 `X11Forwarding yes`가 적혀 있다. 이 파일이 본 파일의 앞쪽에서 먼저 읽히니 끝에 더한 줄은 듣지 않는다. 소라가 파일 이름을 `10-`으로 시작한 까닭이 이것이다. 이름 순서로 읽으므로 50보다 먼저 온다.

설정의 이름을 잘못 적은 줄은 `sshd -t`가 잡아 준다.

```text
/etc/ssh/sshd_config.d/10-saessak.conf: line 4: Bad configuration option: MaxAuthTry
```

확인이 끝나면 `systemctl reload sshd`로 다시 읽게 한다. 이때 지금 들어와 있는 창은 닫지 않고, 새 창을 열어 들어가 본다. 잘못 고쳐서 아무도 들어갈 수 없게 되더라도 남겨 둔 창에서 되돌릴 수 있다.

### root의 원격 접속을 막는 자리

SSH에서는 어느 운영체제든 `PermitRootLogin` 하나로 막는다. 텔넷 같은 다른 길로 오는 root를 막는 자리는 운영체제마다 다르고, 시험은 이쪽도 묻는다.

| 운영체제 | 파일 | 막는 방법 |
|---|---|---|
| 리눅스 | `/etc/securetty` | `pts/`로 시작하는 줄을 지운다 |
| 솔라리스 | `/etc/default/login` | `CONSOLE=/dev/console` |
| AIX | `/etc/security/user` | `rlogin = false` |

`/etc/securetty`는 root가 로그인해도 되는 단말의 목록이다. 원격으로 들어온 사람은 `pts/0` 같은 가상 단말을 받으므로, 목록에 `pts`가 없으면 root로 들어올 수 없다. 레드햇 계열 8판부터는 이 파일이 [없다](https://docs.redhat.com/en/documentation/red_hat_enterprise_linux/8/html/considerations_in_adopting_rhel_8/security_considerations-in-adopting-rhel-8). 요즘 서버라면 텔넷을 끄고 SSH만 막으면 된다.

이 장에서 고친 것은 상세가이드(2026년판)의 점검 항목이기도 하다.

| 점검할 것 | 고친 상태 | 항목 |
|---|---|---|
| root의 원격 접속 | `PermitRootLogin no` | U-01 |
| 쉬는 세션 | `TMOUT` 600 이하 | U-12 |
| 접속할 수 있는 주소 | 방화벽, `AllowUsers` | U-28 |
| 텔넷 | 끄고 SSH를 쓴다 | U-52 |
| 서버의 SNMP | 끄거나 3판, 주소 제한 | U-58~U-61 |
| 장비의 SNMP | 끄거나 문자열과 주소 제한 | N-17~N-20 |
| 로그인 전의 경고문 | `Banner` | U-62 |

::: tip 핵심 정리
- SNMP에서 161번(UDP)은 장비가 물음을 듣는 문, 162번(UDP)은 관리자가 알림(트랩)을 듣는 문이다.
- 꺼진 장비는 알리지 못하고 묻는 일에는 틈이 있으므로, 폴링과 이벤트 리포팅을 함께 쓴다.
- v1과 v2c의 커뮤니티 문자열은 평문이다. `public`과 `private`를 바꾸고, 읽기 전용으로 두고, 물을 주소를 좁힌다. 인증과 암호화는 v3의 authPriv가 한다. 라우터에서 끄는 명령은 `no snmp-server`다.
- 텔넷(23번)은 비밀번호까지 평문으로 보낸다. SSH(22번)는 접속 전체를 암호화하고 호스트 키로 서버를 확인하며, 파일 전송과 포트 전달도 한다.
- 호스트 키가 바뀌었다는 경고가 뜨면 지우기 전에 지문부터 확인한다.
- `sshd_config`에서는 `PermitRootLogin no`, `PasswordAuthentication no`, `AllowUsers`, `MaxAuthTries`를 본다. 먼저 나온 값이 이기므로 `sshd -T`로 확인한다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2020년 1회 필기
도서관이 서버를 관리하는 방법을 텔넷에서 SSH로 바꾸려고 한다. SSH가 해 주는 일로 **틀린** 것은?

1. 비밀번호와 명령을 포함해 접속 전체를 암호화한다
2. 호스트 키로 접속한 곳이 진짜 서버인지 확인하게 한다
3. 서버로 오는 모든 패킷을 주소와 포트로 걸러 낸다
4. 파일을 주고받거나 다른 포트의 접속을 실어 나른다

답: 3

오가는 패킷을 주소와 포트로 거르는 것은 방화벽의 일이다. SSH는 22번으로 맺은 접속 하나의 속을 암호화하고 지킬 뿐, 서버로 오는 다른 패킷에는 손대지 않는다.

4번이 헷갈릴 수 있다. SSH는 셸만 여는 것이 아니라 연결 계층에서 통로를 나눠 파일 전송(SFTP)과 포트 전달까지 한다. 1번과 2번은 텔넷에 없는 것이라 SSH로 바꾸는 까닭이 된다(3절).
:::

::: quiz 기출 2022년 2회 필기
호텔의 네트워크 담당자가 SNMP의 커뮤니티 문자열을 두고 적은 메모다. **틀린** 것은?

1. 장비에 값을 묻는 사람을 확인하는 비밀번호 구실을 한다
2. 2판(v2c)부터 암호화해서 보내므로 엿들어도 괜찮다
3. 널리 알려진 `public`과 `private`는 쓰지 않는다
4. 값을 바꿀 일이 없는 장비에는 읽기 전용으로 둔다

답: 2

1판과 2판(v2c)은 커뮤니티 문자열을 평문으로 보낸다. 패킷을 뜨면 문자열과 묻는 값과 답이 모두 보인다. 인증값과 암호화는 3판에서 더해졌다.

2판은 여러 값을 한꺼번에 묻는 메시지와 확인을 받는 알림을 더했을 뿐이다. 판이 올랐으니 보안도 나아졌으리라 짐작하면 틀린다. 나머지 셋은 v2c를 계속 써야 할 때 지킬 것이고, 여기에 물을 수 있는 주소를 좁히는 것까지 더한다(2절).
:::

::: quiz 기출 2020년 2회 필기
여러 유닉스 서버에서 root로 바로 원격 접속하는 길을 막으려고 한다. 바르게 짝지은 것은?

1. 솔라리스의 텔넷: `/etc/default/login`의 `CONSOLE=/dev/console`
2. AIX의 원격 로그인: `/etc/security/user`의 `rlogin = true`
3. 리눅스의 텔넷: `/etc/securetty`에 `pts/0`을 더한다
4. 어느 운영체제든 SSH: `PermitRootLogin prohibit-password`

답: 1

솔라리스에서 `CONSOLE`에 콘솔만 적으면 root는 서버 앞에 앉아서만 로그인할 수 있다.

나머지는 값이 거꾸로다. AIX는 `rlogin = false`여야 한다. `/etc/securetty`는 root가 로그인해도 되는 단말의 목록이라 원격에서 쓰는 `pts`를 더하면 길이 열린다. 지워야 막힌다. 4번이 가장 헷갈린다. `prohibit-password`는 비밀번호로 오는 root만 막고 공개키로 오는 root는 들여보낸다. 모두 막으려면 `no`다(5절).
:::

::: quiz 기출 2023년 1회 필기
여행사가 재택근무를 시작하며 접속 규칙을 정했다. 보안에 구멍을 내는 것은?

1. 집에서는 VPN에 먼저 붙고, 비밀번호 말고 하나를 더 확인한다
2. 접속한 사람과 시각을 남기고 이상한 접속이 없는지 살핀다
3. 오래 쉬는 접속은 끊고, 다시 쓰려면 처음부터 인증하게 한다
4. VPN이 느리면 원격 제어 프로그램으로 업무 PC에 바로 붙는다

답: 4

원격 제어 프로그램으로 바로 붙으면 VPN에 걸어 둔 다중 인증과 기록과 시간 제한을 모두 건너뛴다. 프로그램의 비밀번호 하나만 새면 회사 안의 PC가 통째로 열린다.

나머지 셋은 함께 지켜야 힘이 난다. VPN을 쓰더라도 비밀번호 하나로만 열리면 훔친 계정으로 들어올 수 있고, 기록이 없으면 들어온 것을 알 수 없다(4절).
:::

::: quiz 기출 2024년 4회 실기 단답형 3점
병원의 장비 상태 화면에 값은 잘 나오는데, 장비가 스스로 보내는 알림은 하나도 오지 않는다. 방화벽을 보니 관리 서버에서 장비로 가는 SNMP의 UDP (ㄱ)번은 열려 있고, 장비에서 관리 서버로 가는 UDP (ㄴ)번이 막혀 있었다. 관리 서버가 때맞춰 묻는 방식을 폴링이라 하고, 장비가 일이 생겼을 때 먼저 알리는 방식을 (ㄷ)이라 한다. 빈칸에 들어갈 말을 적어라.

답: ㄱ = 161 / ㄴ = 162 / ㄷ = 이벤트 리포팅 | 이벤트 보고 | 이벤트 리포트 | Event Reporting | 트랩 | SNMP 트랩 | Trap

번호는 누가 듣는지로 가른다. 161번은 장비의 에이전트가 물음을 듣는 문, 162번은 관리자가 알림을 듣는 문이다. 묻는 길과 알리는 길은 방향이 반대라서 방화벽 규칙도 둘이 있어야 한다.

SNMP에서 이벤트 리포팅에 쓰는 메시지가 트랩이다. 트랩은 확인을 받지 않으므로 방화벽에 막혀도 장비는 모른다. 확인까지 받으려면 인폼을 쓴다(1절, 2절).
:::

::: quiz 기출 2023년 4회 실기 서술형 12점
세무 법인의 리눅스 서버에서 `/etc/snmp/snmpd.conf`를 열어 보니 아래와 같았다. 관리 서버는 172.16.5.20 하나이고, 값을 읽기만 한다. 물음에 답하라.

```text
rocommunity public
rwcommunity private
```

1. 이 설정의 문제를 세 가지 쓰라.
2. 2판(v2c)을 계속 써야 한다면 어떻게 고칠지 설정에 적을 줄로 쓰고, 고친 뒤에도 남는 문제를 쓰라.
3. 3판(v3)으로 바꿀 때 고를 보안 수준의 이름과 까닭을 쓰고, SNMP를 쓰지 않는 시스코 라우터에서 이 기능을 끄는 명령을 쓰라.

답: 서술

1. 커뮤니티 문자열이 널리 알려진 `public`과 `private`라서 누구나 먼저 넣어 본다. 물을 수 있는 주소를 정하지 않아 어디서든 물을 수 있다. 읽기만 하면 되는데 `rwcommunity`로 쓰기까지 열려 있어 설정을 바꿀 수 있다.
2. `rwcommunity` 줄을 지우고 `rocommunity Ledger-26kx 172.16.5.20`처럼 짐작하기 어려운 문자열과 관리 서버의 주소를 적는다. 그래도 문자열과 값이 평문으로 오가므로, 엿듣는 사람에게는 모두 보인다.
3. authPriv다. 사용자를 인증하고 내용까지 암호화하므로 엿듣기와 위변조를 함께 막는다. 라우터에서는 `no snmp-server`로 끈다.

채점 기준(4점씩)

- 1번: 알려진 문자열, 주소 제한 없음, 쓰기 허용의 셋을 모두 썼다. 하나를 빠뜨리면 2점이다.
- 2번: 쓰기를 없애고 문자열과 주소를 함께 고친 줄을 쓰고, 평문이라는 문제가 남는다고 썼다. 남는 문제를 쓰지 않으면 2점이다.
- 3번: authPriv와 암호화한다는 까닭, `no snmp-server`를 썼다. 셋 가운데 하나를 빠뜨리면 2점이다.

2번에서 문자열만 바꾸고 `rwcommunity`를 남기면 절반만 고친 것이다. 관리 서버가 읽기만 한다는 조건이 쓰기를 지우라는 실마리다.
:::

::: quiz 기출 2025년 1회 실기 실무형 16점
어느 서점의 서버에 텔넷과 FTP로 접속한 화면이다. 드러난 보안 문제 네 가지를 찾아, 저마다 근거가 되는 자리와 고치는 방법을 쓰라. 판이 드러난 자리는 프로그램마다 따로 세고, 두 프로토콜에 함께 있는 문제는 하나로 센다.

```text
$ telnet 192.0.2.30
Connected to 192.0.2.30.
CentOS Linux 7 (Core)
Kernel 3.10.0-1160.el7.x86_64 on an x86_64
books login: root
Password:
Last login: Mon Dec 21 18:02:11 from 198.51.100.140
[root@books ~]# exit

$ ftp 192.0.2.30
Connected to 192.0.2.30.
220 (vsFTPd 3.0.2)
Name (192.0.2.30:user): editor
331 Please specify the password.
Password:
230 Login successful.
```

답: 서술

1. 로그인하기 전에 운영체제와 커널의 판이 보인다. 근거는 `CentOS Linux 7 (Core)`와 `Kernel 3.10.0`으로 시작하는 줄이다. `/etc/issue.net`에서 판을 지우고 경고문만 남긴다.
2. FTP 서버의 이름과 판이 보인다. 근거는 `220 (vsFTPd 3.0.2)`다. `vsftpd.conf`의 `ftpd_banner`에 이름과 판이 없는 안내 문구를 적는다.
3. root로 바로 원격 로그인된다. 근거는 `books login: root` 다음에 `[root@books ~]#`가 나온 것이다. `/etc/securetty`에서 `pts`를 지우고, 자기 계정으로 들어온 다음 sudo를 쓰게 한다. SSH로 바꾼 뒤에는 `PermitRootLogin no`로 막는다.
4. 텔넷과 FTP는 비밀번호와 내용을 평문으로 보낸다. 근거는 두 프로토콜로 접속해 비밀번호를 넣은 것 자체다. 둘을 끄고 SSH와 SFTP로 바꾼다.

채점 기준(4점씩)

- 운영체제와 커널의 판이 드러난 줄을 근거로 들고, 배너를 고치는 방법을 썼다.
- FTP의 `220` 줄을 근거로 들고, `ftpd_banner`로 바꾸는 방법을 썼다.
- root로 로그인된 자리를 근거로 들고, root의 원격 접속을 막는 방법을 썼다.
- 평문으로 보낸다는 것을 쓰고, SSH와 SFTP로 바꾼다고 썼다.

기준마다 근거가 2점, 고치는 방법이 2점이다. 배너를 지우는 것은 실마리를 줄일 뿐이라, 오래된 판을 업데이트하는 일이 따로 있어야 한다. 이것까지 쓰면 더 좋은 답이다. `Last login`의 바깥 주소를 근거로, 접속할 수 있는 주소를 좁히지 않았으니 방화벽에서 막는다고 쓴 답도 맞다. 넷 가운데 하나를 대신한다.
:::

### 예상 문제

::: quiz 예상 필기
어느 출판사가 `/etc/ssh/sshd_config`의 맨 끝에 `MaxAuthTries 3`을 더하고 sshd에게 다시 읽게 했다. 그런데도 접속 한 번에 여섯 번까지 틀릴 수 있었다. 까닭은?

```text
# grep -n "^Include" /etc/ssh/sshd_config
13:Include /etc/ssh/sshd_config.d/*.conf
# cat /etc/ssh/sshd_config.d/20-base.conf
PermitRootLogin no
MaxAuthTries 6
# tail -1 /etc/ssh/sshd_config
MaxAuthTries 3
```

1. `MaxAuthTries`는 서버를 껐다 켜야만 바뀐다
2. 먼저 읽은 `20-base.conf`의 값이 그대로 쓰인다
3. 뒤에 적은 값이 앞의 값보다 작으면 무시된다
4. `PermitRootLogin`과 같은 파일에 있어야 듣는다

답: 2

sshd는 같은 설정이 여러 번 나오면 먼저 나온 값을 쓴다. 13번째 줄에서 `20-base.conf`를 먼저 읽었으므로 6으로 정해졌고, 맨 끝의 3은 듣지 않는다. `20-base.conf`의 값을 고치거나, 이름이 더 앞서는 파일을 만들어 적는다.

뒤에 적은 값이 이긴다고 짐작하면 까닭을 찾지 못한다. 고친 다음에는 `sshd -T`로 실제로 쓰일 값을 확인한다(5절).
:::

::: quiz 예상 필기
어느 전시장의 망에서 뜬 패킷이다. `.1.3.6.1.2.1.2.2.1.7.3`은 장비의 3번 포트를 켜고 끄는 값이고, 1이 켬, 2가 끔이다. 바르게 읽은 것은?

```text
10.1.1.5.41022 > 10.1.1.1.161:  { SNMPv2c C="hall-ops" { SetRequest(33) R=77120  .1.3.6.1.2.1.2.2.1.7.3=2 } }
10.1.1.1.161 > 10.1.1.5.41022:  { SNMPv2c C="hall-ops" { GetResponse(33) R=77120  .1.3.6.1.2.1.2.2.1.7.3=2 } }
```

1. 장비가 3번 포트가 꺼졌다고 관리자에게 먼저 알렸다
2. 관리자가 3번 포트의 상태를 물었고 장비가 답했다
3. 커뮤니티 문자열을 암호화했으므로 엿들어도 쓸 수 없다
4. `hall-ops`를 아는 쪽이 3번 포트를 끄게 했고 장비가 따랐다

답: 4

SetRequest는 값을 바꾸는 메시지다. 10.1.1.5가 3번 포트의 값을 2로 바꾸라고 보냈고, 장비는 바뀐 값을 담아 답했다. 쓰기가 열린 커뮤니티 문자열 하나로 장비를 다룰 수 있다는 것을 보여 준다.

먼저 알리는 트랩이라면 장비가 관리자의 162번으로 보냈을 것이다. 묻기만 했다면 메시지가 GetRequest였을 것이다. 문자열은 `C=` 뒤에 그대로 보이므로 3번도 틀리다. 쓰기를 없애거나 v3의 authPriv로 바꾼다(2절).
:::

::: quiz 예상 필기
어제까지 잘 들어가던 서버에 SSH로 붙자 `REMOTE HOST IDENTIFICATION HAS CHANGED!`가 뜨고 접속이 끊겼다. 맨 먼저 할 일은?

1. 서버를 맡은 사람에게 키를 바꿨는지 묻고 새 지문을 견준다
2. `known_hosts`에서 그 서버의 줄을 지우고 다시 접속한다
3. 급한 일부터 하려고 텔넷으로 접속해 서버를 살핀다
4. 내 PC의 개인키를 새로 만들어 서버에 다시 올린다

답: 1

경고는 서버의 호스트 키가 적어 둔 것과 다르다는 뜻이다. 서버를 새로 깔았을 수도 있고 누가 가운데에 끼어들었을 수도 있다. 화면만 보고는 가릴 수 없으므로, 서버 쪽에서 뽑은 지문과 견줘 확인한다.

2번은 확인이 끝난 다음에 할 일이다. 먼저 지우면 끼어든 사람의 키를 진짜로 적어 넣게 된다. 4번은 사람을 확인하는 키와 서버를 확인하는 키를 섞은 것이다. 바뀐 것은 서버의 키다(3절).
:::

::: quiz 예상 실기 실무형 16점
문화 재단의 리눅스 서버를 점검한다. 관리하는 사람은 `ops1`과 `ops2` 둘이고, 사무실(10.8.3.0/24)에서만 접속하며, 공개키를 이미 올려 두었다. 셸 말고 다른 기능은 쓰지 않는다. 아래의 자료를 보고 고칠 것 네 가지를 찾아, 저마다 `sshd_config`에 적을 줄과 까닭을 쓰라.

```text
[sshd -T에서 뽑은 것. allowusers와 allowgroups는 나오지 않았다]
permitrootlogin yes
passwordauthentication yes
permitemptypasswords no
x11forwarding no
allowtcpforwarding yes
banner /etc/issue.net

[/var/log/secure]
Dec 22 04:12:08 hall sshd[7710]: Failed password for root from 198.51.100.61 port 40112 ssh2
Dec 22 04:12:11 hall sshd[7710]: Failed password for root from 198.51.100.61 port 40112 ssh2
Dec 22 04:12:17 hall sshd[7713]: Failed password for invalid user test from 198.51.100.61 port 40120 ssh2
```

답: 서술

1. `PermitRootLogin no`. root는 어느 서버에나 있는 이름이라 로그에서처럼 맨 먼저 노린다. 둘이 root로 바로 들어오면 누가 한 일인지도 가릴 수 없다.
2. `PasswordAuthentication no`. 두 사람이 공개키를 쓰므로 비밀번호 로그인은 필요 없다. 끄면 비밀번호를 아무리 넣어 보아도 통하지 않는다.
3. `AllowUsers ops1@10.8.3.* ops2@10.8.3.*`. 지금은 쓸 사람과 주소를 정하지 않아 바깥의 198.51.100.61도 아무 이름으로나 시도한다. 두 사람이 사무실에서 올 때만 받는다.
4. `AllowTcpForwarding no`. 포트 전달이 켜져 있으면 계정 하나를 빼앗은 사람이 SSH에 다른 접속을 실어, 방화벽이 막아 둔 안쪽 서버까지 갈 수 있다.

채점 기준(4점씩)

- `PermitRootLogin no`와, root가 노려지거나 누가 했는지 가릴 수 없다는 까닭을 썼다. `prohibit-password`로 적으면 2점이다.
- `PasswordAuthentication no`와, 맞힐 비밀번호가 없어진다는 까닭을 썼다.
- `AllowUsers`로 두 사람을 적고 사무실 주소로 좁혔다. 주소는 `10.8.3.*`로 적어도 `10.8.3.0/24`로 적어도 맞다. 사람만 적으면 2점이다.
- `AllowTcpForwarding no`와, 방화벽을 지나는 통로가 된다는 까닭을 썼다.

기준마다 줄이 2점, 까닭이 2점이다. 나머지 세 줄은 잘 되어 있으므로 꼽아도 점수가 없다. 방화벽에서 22번을 사무실에만 열라는 답은 옳지만, `sshd_config`에 적을 줄을 물었으므로 3번의 줄을 대신하지는 못한다.
:::

## 다음 챕터

[네트워크를 들여다보는 도구](/study/infosec-engineer/53-network-tools)에서는 SNMP도 SSH도 없이 길 자체를 확인하는 명령을 배운다. `ping`과 `traceroute`로 어디까지 닿는지 보고, `tcpdump`와 Wireshark로 이 장에 나온 것 같은 패킷을 직접 떠서 읽는다.
