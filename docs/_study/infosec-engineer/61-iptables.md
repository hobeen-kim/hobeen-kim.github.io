---
title: "iptables로 규칙 쓰기"
description: "iptables의 테이블과 체인, 규칙 한 줄의 문법, 연결 상태 추적, 횟수 제한, SNAT과 DNAT을 배운다. 60장의 정책표를 규칙으로 옮기고 패킷을 보내 막힐 것이 막히는지 확인한다."
date: 2026-12-22
tags: [정보보안기사, 네트워크 보안, iptables, 넷필터, NAT, 연결 추적, 방화벽, 리눅스]
prev: /study/infosec-engineer/60-firewall
next: /study/infosec-engineer/62-vpn-ipsec
---

# iptables로 규칙 쓰기

::: info 학습 목표
- 패킷이 지나는 길을 보고 규칙을 `INPUT`, `OUTPUT`, `FORWARD` 가운데 어디에 적을지 고를 수 있다.
- iptables 규칙 한 줄을 명령, 조건, 타깃으로 나눠 읽고, 요구에 맞는 줄을 쓸 수 있다.
- 연결 상태를 써서 응답은 들이고 허락하지 않은 새 연결은 막을 수 있다.
- `limit`, `hashlimit`, `connlimit`, `recent` 가운데 상황에 맞는 것을 고를 수 있다.
- SNAT과 DNAT을 알맞은 체인에 적고, 거르는 규칙에 어느 주소를 써야 하는지 설명할 수 있다.
:::

::: tip 시작하기 전에
[60장](/study/infosec-engineer/60-firewall) 5절의 정책표를 옮긴다. NAT의 종류는 [44장](/study/infosec-engineer/44-ip-addressing)에, TCP의 플래그는 [46장](/study/infosec-engineer/46-tcp-udp)에 있다.
:::

60장에서 세운 열세 줄짜리 정책표는 아직 종이 위에 있다. 새싹농장의 방화벽을 리눅스 서버로 만든다면, 이 표를 커널이 알아듣는 말로 옮겨 적어야 한다. 그때 쓰는 명령이 `iptables`다. 모두에서 `web`으로 80과 443번을 연다는 첫 줄은 이렇게 된다.

```bash
iptables -A FORWARD -d 192.168.10.10 -p tcp -m multiport --dports 80,443 -j ACCEPT
```

짧은 줄인데도 걸리는 데가 셋이다. 들어오는 접속인데 왜 `INPUT`이 아니라 `FORWARD`인가. `web`의 응답이 나가는 줄은 왜 보이지 않나. 손님은 203.0.113.10으로 접속했는데 왜 192.168.10.10이라고 적었나. 이 세 물음에 1절과 3절과 5절이 차례로 답한다. 답을 알고 나면 나머지 열두 줄은 같은 꼴의 되풀이라, 마지막 절에서 표 전체를 옮기고 구역마다 접속을 보내 막힐 것이 막히는지 확인한다.

살펴본 필기 회차에서는 2020년부터 한 번도 나오지 않았지만, 실기에서는 2022년부터 2026년 사이에 세 번 물었다. 규칙을 손으로 쓰고 한 줄씩 풀이하는 연습이 필요한 장이다. 출력은 록키 리눅스 9의 iptables 1.8.10에서 돌린 것이고, 2절의 커널 로그 한 줄만 모양을 보이려고 적은 보기다.

## 1. 테이블과 체인

리눅스 커널에는 지나가는 패킷을 붙잡아 살펴보는 자리가 다섯 곳 있다. 이 장치가 넷필터(netfilter)이고, `iptables`는 그 자리에 규칙을 걸고 떼는 명령이다. 패킷을 실제로 막는 것은 명령이 아니라 커널이라서, 명령이 끝난 뒤에도 규칙은 계속 듣는다.

한 자리에 차례로 걸린 규칙의 묶음을 **체인**(chain)이라고 한다. 정책표처럼 위에서부터 견줘 처음 맞는 줄을 따른다. 다섯 체인이 놓인 자리는 패킷이 가는 길을 따라가 보면 알 수 있다.

![들어온 패킷이 PREROUTING을 지나 INPUT이나 FORWARD로 갈리고 POSTROUTING으로 나가는 다섯 체인의 그림](/images/study-infosec-engineer/61-packet-path-light.png)
![들어온 패킷이 PREROUTING을 지나 INPUT이나 FORWARD로 갈리고 POSTROUTING으로 나가는 다섯 체인의 그림](/images/study-infosec-engineer/61-packet-path-dark.png)

들어온 패킷은 `PREROUTING`을 지나 갈림길에 선다. 목적지가 이 서버 자신이면 `INPUT`을 거쳐 프로그램에 닿고, 다른 컴퓨터면 `FORWARD`를 거쳐 지나간다. 이 서버의 프로그램이 내보내는 것은 `OUTPUT`을 지난다. 나가는 것은 어느 쪽이든 마지막에 `POSTROUTING`을 거친다.

첫 물음의 답이 이 갈림길에 있다. 방화벽이 보기에 손님의 접속은 나에게 오는 것이 아니라 나를 지나가는 것이다. 그래서 `web`을 지키는 규칙을 방화벽에 걸 때는 `FORWARD`에 적는다. 같은 줄을 방화벽의 `INPUT`에 적으면 한 번도 맞지 않는다. `INPUT`은 방화벽 자신에게 온 것만 지나는 자리라, `web`으로 가는 접속은 거기에 들르지 않기 때문이다. 거꾸로 `web`이 스스로를 지키려고 자기 서버에 거는 규칙이라면 `INPUT`이 맞다.

체인에 거는 규칙은 하는 일에 따라 다시 **테이블**(table)로 나눈다.

| 테이블 | 하는 일 | 거는 체인 |
|---|---|---|
| `filter` | 통과시키거나 버림 | `INPUT`, `FORWARD`, `OUTPUT` |
| `nat` | 주소와 포트를 바꿈 | `FORWARD`를 뺀 넷 |
| `mangle` | 헤더의 값을 고침 | 다섯 모두 |
| `raw` | 연결 추적에서 뺌 | `PREROUTING`, `OUTPUT` |

테이블을 적지 않으면 `filter`이고, 나머지는 `-t nat`처럼 앞에 밝힌다. SELinux가 쓰는 `security`까지 모두 다섯이지만 시험과 실무에서 손대는 것은 거의 앞의 둘이다. 체인의 이름과 섞이기 쉬운 `ACCEPT`와 `DROP`은 체인이 아니다. 규칙에 맞은 패킷을 어떻게 할지 정하는 말이고, 다음 절에서 볼 타깃이다.

::: warning 교재와 지금이 다른 것
시험은 리눅스의 방화벽을 iptables로 묻는다. 그런데 지금 배포판의 기본은 nftables다. 데비안은 [10판부터](https://www.debian.org/doc/manuals/debian-handbook/sect.firewall-packet-filtering.en.html) 그렇고, `iptables` 명령은 남아 있지만 뒤에서 nftables의 규칙으로 바꿔 건다. 록키 리눅스 9에서 판을 물으면 괄호 안에 그렇게 나온다.

```text
# iptables -V
iptables v1.8.10 (nf_tables)
# iptables-translate -A FORWARD -d 192.168.10.30 -p udp --dport 53 -j ACCEPT
nft 'add rule ip filter FORWARD ip daddr 192.168.10.30 udp dport 53 counter accept'
```

체인의 이름과 위에서부터 읽는 법은 그대로라, 시험에는 iptables의 문법으로 답하면 된다.
:::

## 2. 규칙의 문법

규칙 한 줄은 네 가지를 차례로 말한다. 어느 테이블인가, 어느 체인에 어떻게 넣는가, 어떤 패킷인가, 맞으면 어떻게 하는가.

![iptables 규칙 한 줄을 테이블, 명령과 체인, 출발지와 포트의 조건, 타깃으로 나눈 그림](/images/study-infosec-engineer/61-rule-parts-light.png)
![iptables 규칙 한 줄을 테이블, 명령과 체인, 출발지와 포트의 조건, 타깃으로 나눈 그림](/images/study-infosec-engineer/61-rule-parts-dark.png)

소라의 PC에서 이 서버의 22번 포트(TCP)로 오는 접속을 통과시킨다는 줄이다. 조건을 여럿 적으면 모두 맞아야 하고, 적지 않은 것은 무엇이든 상관없다는 뜻이 된다. 이 줄에서 `-s`를 빠뜨리면 세상 누구에게나 SSH가 열린다. 조건은 더할수록 좁아지고 뺄수록 넓어진다.

### 넣고, 보고, 지우기

체인 이름 앞의 명령은 규칙을 어떻게 다룰지 정한다. 표의 앞 넷은 규칙을 하나씩 넣고 고치고 빼는 데 쓰고, 나머지는 체인을 통째로 다룬다.

| 명령 | 하는 일 |
|---|---|
| `-A 체인` | 맨 끝에 붙인다 |
| `-I 체인 번호` | 그 번호 자리에 끼운다. 번호가 없으면 맨 앞이다 |
| `-R 체인 번호` | 그 번호의 규칙을 바꾼다 |
| `-D 체인 번호` | 지운다 |
| `-F 체인` | 규칙을 모두 지운다 |
| `-L 체인` | 걸린 규칙의 목록을 본다 |
| `-S 체인` | 걸 때 쓴 명령의 모양으로 본다 |
| `-P 체인` | 맞는 줄이 없을 때의 기본 정책을 정한다 |
| `-N 이름`, `-X 이름` | 내 체인을 만든다, 지운다 |

`-A`와 `-I`를 가르는 것은 60장의 섀도잉이다. 맨 끝에 모두 버리는 줄이 있는 체인에 `-A`로 허용을 붙이면, 새 줄은 그 아래로 들어가 한 번도 쓰이지 않는다. 이럴 때는 `-I`로 위에 끼운다. 몇 번째 자리에 넣을지는 `-L`에 `-n -v --line-numbers`를 붙여 확인한다. 줄마다 번호가 붙고, 주소와 포트가 숫자 그대로 나오고, 그 줄에 걸린 패킷의 수까지 보인다.

`-P`가 정하는 기본 정책은 정책표의 13번 자리다. `ACCEPT`와 `DROP`만 쓸 수 있다. 거는 때를 조심해야 하는데, 원격으로 접속한 서버에서 `iptables -P INPUT DROP`부터 치면 허용한 줄이 아직 없어 자기 접속이 끊긴다. 허용 규칙을 다 넣은 다음에 바꾼다. 서버 안의 프로그램끼리 하는 통신도 `lo`라는 가상의 랜카드로 들어와 `INPUT`을 지난다. 그래서 `iptables -A INPUT -i lo -j ACCEPT`도 함께 넣어 둔다.

### 어떤 패킷인가

조건은 60장의 정책표에 있던 칸과 거의 그대로 이어진다. 출발지, 목적지, 서비스가 저마다 옵션 하나가 된다. 앞에 `-m`이 붙은 것은 기본에 없는 조건을 알아듣는 모듈을 불러 쓰는 것이다.

| 조건 | 맞는 것 |
|---|---|
| `-s`, `-d` | 출발지, 목적지 주소 |
| `-i`, `-o` | 들어온, 나갈 랜카드 |
| `-p tcp` | 프로토콜. `udp`와 `icmp`도 쓴다 |
| `--sport`, `--dport` | 출발지, 목적지 포트 |
| `-m multiport --dports 80,443` | 여러 포트 |
| `--icmp-type echo-request` | ICMP의 유형. 번호 8로 적어도 된다 |
| `--syn` | 연결을 처음 청하는 SYN |
| `!` | 바로 뒤의 조건이 아닌 것 |

포트는 TCP와 UDP에 있는 값이라 `-p`를 먼저 적어야 한다. 빠뜨리면 `unknown option "--dport"`라며 걸리지 않는다.

조건을 고르는 연습으로 ping을 막아 보자. 밖에서 우리 서버를 더듬는 ping은 버리되, 우리가 밖으로 보낸 ping의 대답은 받고 싶다. 둘 다 ICMP라 프로토콜로는 갈리지 않고 유형으로 갈린다. 묻는 것이 8번(echo-request), 대답이 0번(echo-reply)이다.

```bash
iptables -A INPUT -p icmp --icmp-type echo-request -j DROP
iptables -A INPUT -p icmp --icmp-type echo-reply -j ACCEPT
```

걸고 나서 밖에서 보낸 ping은 모두 사라졌고, 서버가 밖으로 보낸 ping은 모두 대답을 받았다. ICMP를 통째로 막지 않은 데에는 까닭이 있다. 패킷이 너무 커서 지나갈 수 없다는 알림(3번 유형)도 ICMP로 온다. 그것까지 버리면 접속은 되는데 [큰 자료를 보낼 때만 멈추는](https://www.rfc-editor.org/rfc/rfc2923.html) 까다로운 탈이 난다.

### 맞으면 어떻게 하는가

`-j` 뒤에 적는 말이 **타깃**(target)이다. `ACCEPT`는 통과시키고, `DROP`과 `REJECT`는 둘 다 막는다. 그런데 막힌 쪽이 보는 것은 서로 다르다. 8022번은 `DROP`으로, 8025번은 `REJECT`로 막고 밖에서 접속해 보았다.

```text
$ curl -m 3 http://203.0.113.10:8022/
curl: (28) Connection timed out after 3000 milliseconds
$ curl -m 3 http://203.0.113.10:8025/
curl: (7) Failed to connect to 203.0.113.10:8025 after 0 ms: Could not connect to server
```

`DROP`은 대답 없이 버린다. 보낸 쪽은 아무 말도 듣지 못한 채 시간을 다 쓰고, 거기에 서버가 있는지도 확신하지 못한다. `REJECT`는 버리면서 거절했다고 알린다. 그래서 기다리지 않고 바로 끝났다. 바깥을 향해서는 정보를 덜 주는 `DROP`을, 직원이 쓰는 안쪽에는 막혔다는 것을 바로 알려 주는 `REJECT`를 흔히 쓴다. `REJECT`가 보내는 것은 보통 ICMP의 포트 도달 불가이고, `--reject-with tcp-reset`을 붙이면 RST를 보내 닫힌 포트와 똑같이 보인다.

`LOG`는 성격이 다르다. 커널 로그에 한 줄을 남기고 다음 규칙으로 넘어간다. 기록만 할 뿐 막지 않으므로, 버리려면 바로 아래에 따로 적는다.

```bash
iptables -A FORWARD -j LOG --log-prefix "FW-DROP: "
iptables -A FORWARD -j DROP
```

로그에는 이런 줄이 남는다. 읽는 데 필요 없는 칸은 줄였다.

```text
Dec 22 16:41:08 fw kernel: FW-DROP: IN=eth1 OUT=eth0 SRC=198.51.100.23 DST=192.168.10.10 LEN=60 TTL=51 DF PROTO=TCP SPT=51544 DPT=22 WINDOW=64240 SYN URGP=0
```

맨 앞의 `FW-DROP: `은 규칙에 적은 접두어다. 사람이 붙인 글자일 뿐이라 이것만으로는 버렸다고 말할 수 없다. `IN`과 `OUT`이 둘 다 차 있으면 지나가는 패킷이고, `OUT`이 비어 있으면 이 서버로 온 것이다. `DPT=22`에 켜진 플래그가 `SYN`뿐이니, 198.51.100.23이 `web`의 SSH에 연결을 청하다 걸린 줄이다. 여러 장비의 로그를 이어 읽는 법은 [79장](/study/infosec-engineer/79-log-correlation)에서 다룬다.

## 3. 연결 상태 추적

패킷 하나만 보고 판단하는 방화벽이라면 웹 접속 하나에 규칙이 두 줄 든다. 손님에게서 `web`의 80번으로 가는 줄과, `web`의 80번에서 손님에게 돌아가는 줄이다. 사무실이 바깥에 접속할 때는 더 곤란해서, 돌아오는 응답을 들이려고 출발지 포트가 443인 것을 통째로 열어야 했다. 60장에서 본 패킷 필터링의 구멍이다.

리눅스에서 이 구멍을 메우는 것이 **연결 추적**(connection tracking, conntrack)이다. 60장의 상태 기반 검사가 하던 일 그대로, 오가는 패킷을 연결마다 묶어 표에 적고 패킷마다 상태를 붙인다. 규칙은 `-m conntrack --ctstate`로 그 상태를 묻는다.

| 상태 | 뜻 | 보기 |
|---|---|---|
| `NEW` | 아직 한쪽만 말한 새 연결 | 손님의 첫 SYN |
| `ESTABLISHED` | 양쪽이 주고받은 연결 | 그 뒤로 오가는 모든 패킷 |
| `RELATED` | 맺은 연결에 딸려 새로 생긴 것 | FTP의 파일 연결, ICMP 오류 |
| `INVALID` | 어느 연결에도 맞지 않는 것 | 플래그가 하나도 없는 패킷 |

그래서 규칙의 첫머리는 거의 언제나 이 두 줄로 시작한다.

```bash
iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A FORWARD -m conntrack --ctstate INVALID -j DROP
```

첫 줄이 응답을 한꺼번에 들인다. 이미 허락한 연결의 패킷이면 어느 방향이든 여기서 통과하므로, 그 아래에는 새 연결을 시작해도 되는 곳만 적으면 된다. 응답이 나가는 줄이 보이지 않던 까닭이 이것이다. 이 두 줄 아래에 80번의 새 연결을 허락하는 줄을 두고, 웹 페이지를 한 번 열어 줄마다 몇 개가 걸렸는지 세어 보았다.

| 규칙 | 걸린 패킷 |
|---|---:|
| `ESTABLISHED,RELATED`면 통과 | 6 |
| `INVALID`면 버림 | 0 |
| `NEW`이고 80번이면 통과 | 1 |

허락을 따진 것은 손님의 첫 SYN 하나뿐이고 나머지 여섯은 첫 줄에서 지나갔다. 가장 자주 맞는 줄이 맨 위에 있으니 방화벽이 할 일도 준다. 시험에는 `-m state --state NEW`라는 모양도 나온다. 같은 일을 하는 옛 문법이고, 상태의 이름과 뜻은 같다.

`RELATED`가 60장의 숙제 하나를 풀어 준다. FTP에 21번만 열어도 파일이 오갈 수 있는 것은, 21번에서 주고받는 말을 엿듣는 도우미가 새로 맺을 연결을 미리 알아내 `RELATED`로 붙여 주기 때문이다. 요즘 커널은 이 도우미를 [저절로 붙이지 않으므로](https://www.kernel.org/doc/html/v5.10/networking/nf_conntrack-sysctl.html), 21번으로 가는 접속에 쓰라고 `raw` 테이블에서 지정해 준다.

```bash
iptables -t raw -A PREROUTING -p tcp --dport 21 -j CT --helper ftp
```

### SYN이 아닌데 새 연결

`NEW`를 SYN이라고 읽으면 틀린다. 표에 없던 연결의 패킷이면 SYN이 아니어도 `NEW`가 될 수 있다. 서버의 포트 하나에 플래그를 바꿔 가며 보내 보니 이렇게 갈렸다.

| 보낸 패킷 | 붙은 상태 |
|---|---|
| SYN | `NEW` |
| ACK만 | `NEW` |
| FIN만 | `INVALID` |
| 플래그 없음(NULL) | `INVALID` |
| FIN, PSH, URG(Xmas) | `INVALID` |

ACK만 켠 패킷이 `NEW`가 된 것은, 리눅스가 [이미 맺어진 뒤에 보기 시작한 연결도 이어받기](https://docs.kernel.org/networking/nf_conntrack-sysctl.html) 때문이다. 방화벽을 다시 켜서 표가 비어도 오가던 연결이 끊기지 않는 것은 이 덕분이다. 그 대신 짝이 없는 ACK이 열어 둔 포트로 지나갈 수 있다. 60장의 상태 기반 방화벽처럼 이것까지 버리려면, TCP의 새 연결은 SYN으로 시작해야 한다는 줄을 더 둔다.

```bash
iptables -A FORWARD -p tcp ! --syn -m conntrack --ctstate NEW -j LOG --log-prefix "NOT-SYN: "
iptables -A FORWARD -p tcp ! --syn -m conntrack --ctstate NEW -j DROP
```

`! --syn`이 SYN이 아니라는 조건이다. 새 연결이라고 하는데 SYN이 아닌 패킷을 첫 줄이 접두어를 붙여 기록하고, 둘째 줄이 버린다. 실기에서 뜻을 풀이하라고 한 적이 있는 규칙이다.

## 4. 횟수와 연결 수 제한

허락한 포트라도 한 주소가 쉬지 않고 두드리면 사정이 다르다. 새싹농장의 `ftp`는 21번을 바깥에 열어 두었는데, 어느 날 한 주소가 1분에 수십 번씩 붙었다 떨어지며 비밀번호를 넣어 보고 있었다. 그 주소를 막아도 내일은 다른 주소로 온다. 이럴 때는 누구냐가 아니라 얼마나 잦으냐를 조건으로 적는다.

### 최근의 횟수를 세는 recent

`recent`는 출발지마다 접속한 시각을 목록에 적어 두는 모듈이다. 한 주소가 60초 안에 다섯 번째 새 연결을 청하면 그때부터 버리는 규칙은 두 줄이 짝이다.

```bash
iptables -A FORWARD -d 192.168.10.40 -p tcp --dport 21 -m conntrack --ctstate NEW -m recent --name FTP --set
iptables -A FORWARD -d 192.168.10.40 -p tcp --dport 21 -m conntrack --ctstate NEW -m recent --name FTP --update --seconds 60 --hitcount 5 -j DROP
```

첫 줄의 `--set`은 `FTP`라는 목록에 출발지 주소와 지금 시각을 적는다. 타깃이 없어서 적기만 하고 다음 줄로 넘어간다. 둘째 줄은 그 목록에서 최근 60초(`--seconds`)의 기록을 세어 다섯(`--hitcount`) 이상이면 버린다. 이번 접속도 첫 줄에서 이미 적혔으므로 네 번까지 통과하고 다섯 번째부터 막힌다. 웹 서버에 같은 모양의 규칙을 걸고 잇달아 접속해 보니 정말 네 번째까지 열리고 다섯 번째부터 대답이 없었다. 막힌 접속도 목록에 적히므로, 계속 두드리는 한 계속 막힌다.

답안에서 빠뜨리기 쉬운 것은 첫 줄이다. `--update`는 이미 목록에 있는 주소에만 맞으므로, 적는 줄이 없으면 목록이 비어 아무도 막지 못한다.

### 붙들고 있는 연결을 세는 connlimit

새 연결은 뜸한데 서버의 자리가 차는 일도 있다. [57장](/study/infosec-engineer/57-ddos)의 Slowloris처럼 연결을 맺어 놓고 놓아주지 않는 경우다. `connlimit`은 한 주소가 지금 붙들고 있는 연결의 수를 센다.

```bash
iptables -A FORWARD -d 192.168.10.10 -p tcp --syn --dport 80 -m connlimit --connlimit-above 30 --connlimit-mask 32 -j REJECT --reject-with tcp-reset
```

`above`는 넘으면이라는 뜻이라, 서른 개까지는 되고 서른한 번째가 거절된다. 값을 3으로 줄여 시험하니 네 번째 연결부터 거절됐다. `--connlimit-mask 32`는 주소 하나씩 따로 센다는 말이고, 24로 바꾸면 앞의 세 수가 같은 주소를 한 덩어리로 센다.

### 속도를 재는 limit과 hashlimit

`limit`은 이 규칙에 맞는 패킷이 얼마나 빨리 오는지를 잰다. 통에 입장권이 다섯 장(`--limit-burst`) 들어 있고 1초에 한 장씩(`--limit`) 다시 채워진다고 생각하면 된다. 입장권이 남아 있을 때만 규칙에 맞는다.

```bash
iptables -A INPUT -p icmp --icmp-type echo-request -m limit --limit 1/second --limit-burst 5 -j ACCEPT
iptables -A INPUT -p icmp --icmp-type echo-request -j DROP
```

0.2초 간격으로 ping을 열 번 보내자 여섯 번만 대답이 왔다. 다섯은 통에 들어 있던 입장권으로, 하나는 1초가 지나 새로 찬 입장권으로 지나갔고, 나머지 넷은 둘째 줄이 버렸다.

여기서 첫 줄의 타깃을 `DROP`으로 적으면 뜻이 뒤집힌다. `limit`은 한도를 넘친 것이 아니라 한도 안의 것에 맞는다. 첫 줄을 `DROP`으로, 둘째 줄을 `ACCEPT`로 바꿔 다시 열 번을 보내니, 처음 다섯을 포함해 여섯 개가 버려지고 막으려던 나머지가 지나갔다.

`limit`의 통은 규칙마다 하나뿐이라 모두가 같은 통에서 입장권을 꺼낸다. 한 사람이 다 써 버리면 다른 사람의 ping까지 막힌다. 주소마다 통을 따로 두려면 `hashlimit`을 쓴다.

```bash
iptables -A FORWARD -d 192.168.10.10 -p tcp --syn --dport 80 -m hashlimit --hashlimit-name web --hashlimit-mode srcip --hashlimit-above 50/second --hashlimit-burst 100 -j DROP
```

`--hashlimit-mode srcip`가 출발지마다 따로 재라는 말이다. `--hashlimit-above`는 넘는 것에 맞으므로 이번에는 `DROP`이 옳다. 네 모듈은 무엇을 재는지로 가른다.

| 모듈 | 재는 것 | 무엇마다 | 알맞은 곳 |
|---|---|---|---|
| `limit` | 오는 속도 | 규칙 전체 | 로그 줄이기, ping |
| `hashlimit` | 오는 속도 | 주소, 포트 | 한 주소의 SYN 폭주 |
| `connlimit` | 붙들고 있는 연결 수 | 주소, 대역 | 연결을 놓지 않는 공격 |
| `recent` | 최근 몇 초의 횟수 | 주소 | 비밀번호 넣어 보기 |

표의 아래 셋처럼 출발지로 셀 때는 한 가지를 각오한다. NAT 뒤에서 주소 하나로 나오는 회사나 학교는 수백 명이 한 사람으로 보여, 값을 너무 낮게 잡으면 그 손님들이 함께 막힌다.

## 5. 주소 변환

마지막 물음이 남았다. 손님은 203.0.113.10으로 접속했는데 왜 `FORWARD`에는 192.168.10.10이라고 적었을까. 44장에서 보았듯 새싹농장의 방화벽은 주소를 두 방향으로 바꾼다. 밖에서 203.0.113.10으로 온 것은 목적지를 192.168.10.10으로 바꿔 `web`에 넘기고, 사무실의 PC들이 나갈 때는 출발지를 203.0.113.2 하나로 바꾼다. 앞의 것이 **DNAT**(Destination NAT), 뒤의 것이 **SNAT**(Source NAT)이다.

바꾸는 자리는 하는 일을 따라 정해진다. 목적지는 길을 찾기 전에 바꿔야 어디로 보낼지 정할 수 있으므로 `PREROUTING`에서 바꾼다. 출발지는 길을 찾는 데 쓰이지 않으니 나가기 직전인 `POSTROUTING`에서 바꾼다.

![손님의 접속은 PREROUTING에서 목적지가, 직원의 접속은 POSTROUTING에서 출발지가 바뀌는 것을 세 단계로 견준 그림](/images/study-infosec-engineer/61-nat-address-light.png)
![손님의 접속은 PREROUTING에서 목적지가, 직원의 접속은 POSTROUTING에서 출발지가 바뀌는 것을 세 단계로 견준 그림](/images/study-infosec-engineer/61-nat-address-dark.png)

가운데 칸이 물음의 답이다. `FORWARD`에 닿았을 때 목적지는 이미 바뀌었고 출발지는 아직 그대로다. 그래서 `FORWARD`에서는 언제나 두 끝의 진짜 주소가 보인다. 손님의 접속이면 손님과 `web`의 주소, 직원의 접속이면 직원 PC와 바깥 서버의 주소다. 여기에 203.0.113.10을 적은 규칙은 아무것에도 맞지 않는다.

새싹농장의 규칙은 이렇다. 방화벽에서 바깥으로 이어진 랜카드의 이름을 `eth1`이라고 하자.

```bash
# 밖에서 온 것: 공개 서버의 목적지를 바꾼다
iptables -t nat -A PREROUTING -d 203.0.113.10 -j DNAT --to-destination 192.168.10.10
iptables -t nat -A PREROUTING -d 203.0.113.20 -j DNAT --to-destination 192.168.10.20
iptables -t nat -A PREROUTING -d 203.0.113.30 -j DNAT --to-destination 192.168.10.30
iptables -t nat -A PREROUTING -d 203.0.113.40 -j DNAT --to-destination 192.168.10.40

# 밖으로 나가는 것: 출발지를 바꾼다
iptables -t nat -A POSTROUTING -s 192.168.10.20 -o eth1 -j SNAT --to-source 203.0.113.20
iptables -t nat -A POSTROUTING -s 192.168.10.30 -o eth1 -j SNAT --to-source 203.0.113.30
iptables -t nat -A POSTROUTING -s 192.168.30.0/24 -o eth1 -j SNAT --to-source 203.0.113.2
```

편지를 부치는 `mail`과 바깥에 물으러 가는 `ns`는 먼저 나갈 일이 있어, 저마다 바깥 주소로 바꿔 내보낸다.

바꾸면 안 되는 접속도 하나 있다. [48장](/study/infosec-engineer/48-router-security)의 라우터(203.0.113.1)는 소라의 PC 주소에서 온 SSH만 들이는데, 위의 맨 끝줄이 그 주소까지 203.0.113.2로 바꿔 버린다. `nat`에서도 위에서부터 견줘 처음 맞는 줄에서 끝나므로, 소라의 PC에서 라우터로 가는 것은 바꾸지 말고 내보내라는(`ACCEPT`) 줄을 `-I`로 맨 앞에 끼운다.

```bash
iptables -t nat -I POSTROUTING -s 192.168.30.11 -d 203.0.113.1 -j ACCEPT
```

DNAT에 포트까지 적으면 같은 주소로 온 것도 포트마다 다른 서버로 보낼 수 있다. `web`의 목적지를 바꾼 규칙에 `-p tcp --dport 8443`을 더하고 목적지를 `192.168.10.10:443`으로 적으면, 8443번으로 온 것만 `web`의 443번으로 간다. 이것을 포트 포워딩(port forwarding)이라고 한다. 쿠버네티스의 [kube-proxy](/study/kubernetes/26-kube-proxy)도 서비스의 주소로 온 것을 파드로 넘길 때 이런 DNAT 규칙을 스스로 만들어 건다.

응답을 되돌리는 규칙은 적지 않는다. 연결 표가 바꾸기 전과 후를 함께 적어 두었다가 알아서 되돌리기 때문이다. 밖에서 `web`에 접속해 둔 채로 그 표를 읽으면(`conntrack -L`) 한 연결에 두 방향이 나란히 있다. 한 줄로 나오는 것을 셋으로 나눠 적었다.

```text
tcp  6 431997 ESTABLISHED
     src=198.51.100.77 dst=203.0.113.10  sport=61073 dport=80
     src=192.168.10.10 dst=198.51.100.77 sport=80    dport=61073 [ASSURED]
```

둘째 줄이 손님이 보낸 모습, 셋째 줄이 돌아올 응답의 모습이다. 앞의 `dst`와 뒤의 `src`가 다른 것이 DNAT의 흔적이다. 431,997은 이 줄을 지우기까지 남은 초다. 맺어진 TCP 연결은 아무 말이 없어도 닷새(432,000초) 동안 기억하고, UDP는 [30초에서 120초](https://docs.kernel.org/networking/nf_conntrack-sysctl.html)면 지운다.

주소를 바꿔 준다고 통과까지 시켜 주는 것은 아니다. DNAT을 걸어도 `FORWARD`에서 허락하지 않으면 버려진다. 위에서 203.0.113.10으로 오는 것을 포트와 상관없이 모두 바꾼 것도 그래서 괜찮다. 어느 포트를 들일지는 `FORWARD`가 정한다. 그리고 서버가 남의 패킷을 넘겨 주는 기능인 `net.ipv4.ip_forward`가 1이어야 한다. 0이면 규칙이 다 맞아도 아무것도 지나가지 않는다.

SNAT과 DNAT에는 짝이 하나씩 더 있다.

| 타깃 | 바꾸는 것 | 체인 | 쓰는 때 |
|---|---|---|---|
| `SNAT` | 출발지 | `POSTROUTING` | 바깥 주소가 고정일 때 |
| `MASQUERADE` | 출발지 | `POSTROUTING` | 바깥 주소가 바뀔 때 |
| `DNAT` | 목적지 | `PREROUTING` | 다른 서버로 넘길 때 |
| `REDIRECT` | 목적지 | `PREROUTING` | 이 서버의 다른 포트로 돌릴 때 |

`MASQUERADE`는 바꿀 주소를 적지 않는다. 나가는 카드에 붙은 주소를 그때그때 알아서 쓰므로, 접속할 때마다 주소가 달라지는 회선에 맞는다. `REDIRECT`는 80번으로 온 것을 이 서버의 8080번으로 돌리는 식으로 쓴다.

## 6. 규칙을 읽고 쓰는 연습

이제 60장의 표를 옮긴다. 방화벽을 지나가는 접속이니 모두 `FORWARD`에 적는다. 정책표의 번호로 가기 전에, 모든 패킷에 듣는 네 줄을 먼저 둔다.

```bash
iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT
iptables -A FORWARD -m conntrack --ctstate INVALID -j DROP
iptables -A FORWARD -p tcp ! --syn -m conntrack --ctstate NEW -j DROP
iptables -A FORWARD -i eth1 -s 192.168.0.0/16 -j DROP
```

셋째 줄까지는 3절에서 보았고, 넷째 줄이 60장의 인그레스 필터링이다. 바깥 카드로 들어왔는데 출발지가 안쪽 주소라면 꾸며 낸 것이다. 여기까지 살아남은 것은 새로 시작하는 접속뿐이므로, 아래의 허용 줄에는 `--ctstate NEW`를 되풀이하지 않았다.

ICMP를 위한 줄도 따로 두지 않았다. [45장](/study/infosec-engineer/45-ip-icmp)에서 들이기로 한 유형 3과 11은 우리가 보낸 패킷 때문에 돌아오는 오류라서 `RELATED`로 첫 줄을 지나가고, 막기로 한 바깥의 ping은 어느 줄도 허락하지 않아 맨 끝에서 버려진다. 60장 5절에서 표 밖에 따로 적은 길, 곧 안에서 먼저 묻는 ping과 traceroute, `log`가 쓰는 시각과 SNMP 같은 것도 여기서는 뺐다. 실제로 걸 때는 같은 꼴로 한 줄씩 더한다.

```bash
# 1~4 공개 서버
iptables -A FORWARD -d 192.168.10.10 -p tcp -m multiport --dports 80,443 -j ACCEPT
iptables -A FORWARD -d 192.168.10.30 -p udp --dport 53 -j ACCEPT
iptables -A FORWARD -d 192.168.10.30 -p tcp --dport 53 -j ACCEPT
iptables -A FORWARD -i eth1 -d 192.168.10.20 -p tcp --dport 25 -j ACCEPT
iptables -A FORWARD -i eth1 -d 192.168.10.40 -p tcp --dport 21 -j ACCEPT

# 5~8 서버가 먼저 거는 접속
iptables -A FORWARD -s 192.168.10.10 -d 192.168.20.10 -p tcp --dport 3306 -j ACCEPT
iptables -A FORWARD -s 192.168.10.0/24 -d 192.168.20.30 -p tcp --dport 514 -j ACCEPT
iptables -A FORWARD -s 192.168.10.20 -o eth1 -p tcp --dport 25 -j ACCEPT
iptables -A FORWARD -s 192.168.10.30 -o eth1 -p udp --dport 53 -j ACCEPT
iptables -A FORWARD -s 192.168.10.30 -o eth1 -p tcp --dport 53 -j ACCEPT

# 9~12 사무실
iptables -A FORWARD -s 192.168.30.0/24 -o eth1 -p tcp -m multiport --dports 80,443 -j ACCEPT
iptables -A FORWARD -s 192.168.30.0/24 -d 192.168.10.20 -p tcp -m multiport --dports 465,993 -j ACCEPT
iptables -A FORWARD -s 192.168.30.0/24 -d 192.168.20.20 -p tcp --dport 445 -j ACCEPT
iptables -A FORWARD -s 192.168.30.11 -d 192.168.10.0/24 -p tcp --dport 22 -j ACCEPT
iptables -A FORWARD -s 192.168.30.11 -d 192.168.20.0/24 -p tcp --dport 22 -j ACCEPT

# 13 나머지는 기록하고 버린다
iptables -A FORWARD -m limit --limit 5/minute -j LOG --log-prefix "FW-DROP: "
iptables -P FORWARD DROP
```

표의 바깥은 주소로 적을 수 없다. 새싹농장이 아닌 모든 주소이기 때문이다. 그래서 3번과 4번은 들어온 카드로(`-i eth1`), 7번부터 9번까지는 나갈 카드로(`-o eth1`) 적었다. UDP와 TCP를 함께 연 줄은 프로토콜마다 하나씩, 대역이 둘인 12번은 대역마다 하나씩 나뉘었다. 4번의 FTP에는 3절에서 본 도우미도 함께 지정해 둔다. 4절의 횟수 제한까지 걸려면 그 줄은 4번보다 위에 넣는다. 아래에 두면 4번이 먼저 허락해 한 번도 쓰이지 않는다. 마지막의 `LOG`에 `limit`을 붙인 것은 스캔이 몰려올 때 로그가 디스크를 채우지 않게 하려는 것이다.

다 적었으면 시험할 차례다. `-N`으로 만든 연습용 체인에 이 규칙들을 걸고, 구역마다 출발지를 바꿔 가며 접속을 하나씩 보냈다.

| 보낸 접속 | 걸린 번호 | 결과 |
|---|---|---|
| 바깥에서 `web`의 80번 | 1 | 통과 |
| 바깥에서 `web`의 22번 | 13 | 기록하고 버림 |
| 바깥에서 안쪽 주소로 꾸민 접속 | 인그레스 줄 | 버림 |
| `web`에서 `db`의 3306번 | 5 | 통과 |
| `web`에서 `db`의 22번 | 13 | 기록하고 버림 |
| `web`에서 바깥의 443번 | 13 | 기록하고 버림 |
| 직원 PC에서 `db`의 3306번 | 13 | 기록하고 버림 |
| 소라의 PC에서 `log`의 22번 | 12 | 통과 |
| 현장의 카메라에서 `dc`의 445번 | 13 | 기록하고 버림 |

열릴 것이 열리고 막힐 것이 막혔다. 60장 4절에서 의심했던 두 접속, 곧 `web`이 먼저 바깥으로 나간 것과 카메라가 `dc`를 두드린 것도 기록과 함께 버려졌다. 방화벽 자신을 지키는 줄은 여기에 없다. 소라의 PC에서만 SSH로 들어오게 하는 일은 방화벽으로 오는 접속이라 `INPUT`에 따로 적는다.

### 다시 읽으면 모양이 다르다

걸어 둔 규칙을 `iptables -S`로 읽으면 적은 것과 조금 다르게 나온다. 시험에 주는 규칙이 이런 모양일 수 있으니 눈에 익혀 둔다.

| 적은 것 | 다시 읽은 것 |
|---|---|
| `ESTABLISHED,RELATED` | `RELATED,ESTABLISHED` |
| `-s 192.168.30.11` | `-s 192.168.30.11/32` |
| `-p tcp --dport 22` | `-p tcp -m tcp --dport 22` |
| `--icmp-type echo-request` | `--icmp-type 8` |
| `--limit 5/minute` | `--limit 5/min` |
| `--syn` | `--tcp-flags FIN,SYN,RST,ACK SYN` |

마지막 줄의 `--tcp-flags`는 뒤에 목록을 둘 받는다. 앞의 목록은 살펴볼 플래그이고, 뒤의 목록은 그 가운데 켜져 있어야 할 것이다. FIN, SYN, RST, ACK를 보아 SYN만 켜져 있으면 맞는다는 뜻이다. `--tcp-flags ALL NONE`은 하나도 켜지지 않은 NULL 스캔의 패킷에 맞는다.

### 껐다 켜도 남게

규칙은 커널의 메모리에 있어서 서버를 다시 켜면 사라진다. 지금 규칙을 `iptables-save`로 뽑아 파일에 두고, `iptables-restore`로 되살린다.

```bash
iptables-save > /root/fw-rules.v4
iptables-restore < /root/fw-rules.v4
```

부팅할 때 저절로 되살아나게 하려면 배포판이 정한 자리에 저장한다. 레드햇 계열의 iptables 서비스는 `service iptables save`로, 데비안 계열은 [`netfilter-persistent save`](https://manpages.debian.org/trixie/netfilter-persistent/netfilter-persistent.8.en.html)로 저장한다. 정책을 바꾸기 전에 뽑아 둔 파일은 되돌릴 때 쓸 백업이 되기도 한다.

IPv6도 잊지 않는다. `iptables`는 IPv4만 본다. IPv6 주소가 있는 서버라면 `ip6tables`에 같은 정책을 걸어야 뒷문이 열려 있지 않다.

### 틀리기 쉬운 여섯 자리

답안을 다 쓰고 나서 이 여섯 가지를 되짚어 본다.

| 잘못 쓴 것 | 벌어지는 일 |
|---|---|
| 모두 버리는 줄 아래에 `-A`로 허용을 붙임 | 한 번도 쓰이지 않는다 |
| `LOG`만 적고 `DROP`을 빠뜨림 | 기록만 남고 지나간다 |
| 안쪽 서버를 지키는데 `INPUT`에 적음 | 지나가는 접속에는 듣지 않는다 |
| `FORWARD`에 바뀌기 전의 목적지를 적음 | 아무것에도 맞지 않는다 |
| `limit`에 `DROP`을 붙임 | 한도 안의 것을 버린다 |
| `recent`에 `--set` 줄을 빠뜨림 | 아무도 막지 못한다 |

::: tip 핵심 정리
- `iptables`는 커널의 넷필터에 규칙을 거는 명령이다. `INPUT`은 이 서버로 오는 것, `OUTPUT`은 이 서버가 보내는 것, `FORWARD`는 이 서버를 지나가는 것을 다룬다.
- `-A`는 맨 끝에, `-I`는 앞에 넣는다. 기본 정책(`-P`)은 허용 줄을 다 넣은 다음에 `DROP`으로 바꾼다.
- `DROP`은 말없이 버리고 `REJECT`는 알리고 버린다. `LOG`는 기록만 하고 다음 줄로 간다.
- `ESTABLISHED,RELATED`를 맨 위에서 들이면 그 아래에는 새 연결만 적으면 된다. SYN이 아닌 `NEW`는 버린다.
- `limit`은 전체의 속도, `hashlimit`은 주소마다의 속도, `connlimit`은 붙들고 있는 연결 수, `recent`는 최근의 횟수를 잰다. `recent`는 `--set`과 `--update`가 짝이다.
- 목적지는 들어오자마자 `PREROUTING`에서(DNAT), 출발지는 나가기 직전 `POSTROUTING`에서(SNAT) 바꾼다. `FORWARD`에는 바뀐 목적지를 적는다.
- `iptables-save`로 저장해 두지 않은 규칙은 서버를 다시 켜면 사라진다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2017년 1회 필기
어느 서점이 서버의 두 포트를 규칙 한 줄씩으로 막았다. 밖에서 접속해 보니 결과가 이렇게 달랐다. 두 포트를 막은 타깃을 바르게 짝지은 것은?

```text
$ curl -m 5 http://203.0.113.90:8081/
curl: (28) Connection timed out after 5002 milliseconds
$ curl -m 5 http://203.0.113.90:8082/
curl: (7) Failed to connect to 203.0.113.90:8082 after 0 ms: Could not connect to server
```

1. 8081번은 `REJECT`, 8082번은 `DROP`
2. 8081번은 `LOG`, 8082번은 `REJECT`
3. 8081번은 `DROP`, 8082번은 `LOG`
4. 8081번은 `DROP`, 8082번은 `REJECT`

답: 4

8081번은 5초를 다 기다려도 아무 말이 없었다. 대답 없이 버리는 `DROP`이다. 8082번은 0밀리초 만에 끝났다. 버리면서 거절했다고 알리는 `REJECT`라서 기다릴 필요가 없었다.

`LOG`가 든 보기는 답이 될 수 없다. `LOG`는 기록만 하고 다음 줄로 넘기므로 그 한 줄로는 막히지 않는다. 바깥을 향해서는 서버가 있는지조차 알려 주지 않는 `DROP`을 흔히 쓴다(2절).
:::

::: quiz 기출 2015년 2회 필기
다음 규칙에서 테이블과 체인과 타깃을 바르게 짚은 것은?

```bash
iptables -t nat -A POSTROUTING -s 10.30.0.0/16 -o eth0 -j MASQUERADE
```

1. 테이블은 `POSTROUTING`, 체인은 `nat`, 타깃은 `MASQUERADE`
2. 테이블은 `nat`, 체인은 `POSTROUTING`, 타깃은 `MASQUERADE`
3. 테이블은 `nat`, 체인은 `MASQUERADE`, 타깃은 `eth0`
4. 테이블은 `filter`, 체인은 `POSTROUTING`, 타깃은 `MASQUERADE`

답: 2

`-t` 뒤가 테이블, `-A` 뒤가 체인, `-j` 뒤가 타깃이다. 10.30.0.0/16에서 `eth0`으로 나가는 것의 출발지를 그 카드의 주소로 바꾸라는 줄이다.

체인은 `PREROUTING`, `INPUT`, `FORWARD`, `OUTPUT`, `POSTROUTING`의 다섯이다. `MASQUERADE`나 `DROP`처럼 `-j` 뒤에 오는 말은 체인이 아니라 타깃이다. 4번은 테이블을 적지 않았을 때의 기본값을 떠올린 것인데, 여기에는 `-t nat`이 적혀 있다(1절, 5절).
:::

::: quiz 기출 2014년 2회 필기
어느 방송국 서버의 `INPUT` 체인에는 규칙이 여섯 줄 있고, 여섯째 줄이 조건 없이 모두 버리는 `-j DROP`이다. 다른 규칙은 그대로 두고 8443번 포트(TCP)만 새로 여는 명령은?

1. `iptables -A INPUT -p tcp --dport 8443 -j ACCEPT`
2. `iptables -P INPUT ACCEPT`
3. `iptables -I INPUT 6 -p tcp --dport 8443 -j ACCEPT`
4. `iptables -F INPUT`

답: 3

`-I INPUT 6`은 여섯째 자리에 끼운다. 모두 버리는 줄은 일곱째로 밀리고, 8443번으로 온 접속은 그 전에 통과한다.

1번은 오류 없이 걸리지만, `-A`는 맨 끝에 붙이므로 모두 버리는 줄 아래로 들어가 한 번도 쓰이지 않는다. 2번의 기본 정책은 맞는 줄이 없을 때만 쓰는데, 여섯째 줄이 모든 것에 맞으므로 소용이 없다. 4번은 여섯 줄을 모두 지워 버린다(2절).
:::

::: quiz 기출 2026년 1회 실기 단답형 3점
어느 병원의 예약 서버가 밖에서 오는 ping은 대답 없이 버리고, 자기가 밖으로 보낸 ping의 대답은 받으려고 한다. 빈칸을 채워라.

```text
iptables -A INPUT -p (ㄱ) --icmp-type (ㄴ) -j (ㄷ)
iptables -A INPUT -p (ㄱ) --icmp-type echo-reply -j ACCEPT
```

답: ㄱ = icmp / ㄴ = echo-request | 8 | ping / ㄷ = DROP

ping은 포트가 없는 ICMP를 쓴다. 묻는 것이 echo-request(8번), 대답이 echo-reply(0번)다. 대답 없이 버리라고 했으므로 `REJECT`가 아니라 `DROP`이다.

`-p icmp`에 `DROP`만 걸어 통째로 막으면 두 번째 요구를 지키지 못한다. 패킷이 너무 크다고 알려 주는 ICMP까지 버려져 다른 접속에도 탈이 난다(2절).
:::

::: quiz 기출 2023년 4회 실기 서술형 12점
어느 출판사의 웹 서버에 걸린 규칙이다. 물음에 답하라.

```text
1  -A INPUT -m state --state ESTABLISHED,RELATED -j ACCEPT
2  -A INPUT -p tcp ! --syn -m state --state NEW -j LOG --log-prefix "NOT-SYN: "
3  -A INPUT -p tcp ! --syn -m state --state NEW -j DROP
4  -A INPUT -s 10.20.0.0/16 -p tcp --dport 22 -j ACCEPT
5  -A INPUT -p tcp --dport 443 -j ACCEPT
6  -A INPUT -j DROP
```

1. `INPUT`, `OUTPUT`, `FORWARD` 체인이 저마다 어떤 패킷을 다루는지 쓰라.
2. 2번 줄이 어떤 패킷을 어떻게 하는지 쓰고, 3번 줄이 없으면 그 패킷이 어떻게 되는지 쓰라.
3. 198.51.100.60이 새로 접속하려고 보낸 SYN 두 개가 왔다. 하나는 22번 포트로, 하나는 443번 포트로 왔다. 저마다 몇 번 줄에 걸려 어떻게 되는지 쓰라.

답: 서술

1. `INPUT`은 이 서버로 들어오는 패킷, `OUTPUT`은 이 서버가 내보내는 패킷, `FORWARD`는 이 서버를 거쳐 다른 곳으로 지나가는 패킷을 다룬다.
2. 새 연결이라고 하는데 SYN이 아닌 TCP 패킷을, `NOT-SYN: `이라는 접두어를 붙여 로그에 남긴다. `LOG`는 기록만 하고 다음 줄로 넘긴다. 그래서 3번이 없으면 아래로 내려가, 443번 포트로 온 것은 5번에서 통과한다.
3. 22번으로 온 SYN은 출발지가 10.20.0.0/16이 아니라서 4번에 맞지 않고 6번에서 버려진다. 443번으로 온 SYN은 5번에서 통과한다.

채점 기준(4점씩)

- 1번: 세 체인을 모두 바르게 썼다. 하나가 틀리면 2점이다.
- 2번: SYN이 아닌 새 연결을 접두어를 붙여 기록한다는 것과, 3번 줄이 없으면 막히지 않고 아래 줄로 내려간다는 것을 썼다. 하나만 쓰면 2점이다.
- 3번: 두 SYN이 걸리는 줄과 결과를 모두 맞혔다. 하나만 맞으면 2점이다.

2번 줄을 막는 규칙이라고 풀이하면 점수를 잃는다. 막는 것은 3번 줄이다. `-m state --state`는 `-m conntrack --ctstate`의 옛 모양이고 뜻은 같다(1절, 3절).
:::

::: quiz 기출 2022년 4회 실기 실무형 16점
어느 예매 사이트의 웹 서버에 한 주소가 짧은 시간에 새 연결을 쏟아붓는 일이 되풀이된다. 다음 세 조건에 맞춰 아래 물음에 답하라.

- `INPUT` 체인에서 80번 포트(TCP)로 오는 SYN만 센다
- 출발지를 적을 목록의 이름은 `WEB`이다
- 한 출발지가 5초 안에 보낸 SYN이 스무 번째가 되면 그때부터 대답 없이 버린다

1. 출발지와 시각을 목록에 적는 규칙을 쓰라.
2. 조건에 맞는 출발지를 버리는 규칙을 쓰라.
3. 1의 규칙을 빠뜨리면 2의 규칙이 어떻게 되는지 까닭과 함께 쓰라.
4. 이 규칙 때문에 정상 이용자가 막힐 수 있는 경우를 하나 들고 까닭을 쓰라.

답: 서술

1. `iptables -A INPUT -p tcp --syn --dport 80 -m recent --name WEB --set`
2. `iptables -A INPUT -p tcp --syn --dport 80 -m recent --name WEB --update --seconds 5 --hitcount 20 -j DROP`
3. 아무도 막지 못한다. `--update`는 목록에 이미 적힌 주소에만 맞는데, 적는 규칙이 없으면 목록이 비어 있기 때문이다.
4. 회사나 학교처럼 여럿이 NAT로 주소 하나를 함께 쓰는 경우다. 서버에는 모두 같은 출발지로 보여 횟수가 합쳐진다.

채점 기준(4점씩)

- 1번: `--syn`, `--dport 80`, `-m recent --name WEB`, `--set`을 모두 썼다. 하나가 빠지면 2점이다.
- 2번: `--update`(또는 `--rcheck`), `--seconds 5`, `--hitcount 20`, `-j DROP`을 모두 썼다. 하나가 빠지면 2점이다. `REJECT`는 대답을 보내므로 조건에 맞지 않는다.
- 3번: 막지 못한다는 결과와, 이미 적힌 주소에만 맞는다는 까닭을 썼다. 결과만 쓰면 2점이다.
- 4번: 여럿이 같은 출발지로 보이는 경우와 횟수가 합쳐진다는 까닭을 썼다. 경우만 쓰면 2점이다.

두 줄은 순서도 지킨다. 적는 줄이 위에 있어야 이번 SYN까지 세어 스무 번째부터 막힌다. 거꾸로 적으면 스물한 번째부터 막힌다. 이 자리에 `limit`을 쓰면 모든 손님을 한 통으로 재게 되어, 한 주소만 막으라는 조건에 맞지 않는다(4절).
:::

### 예상 문제

::: quiz 예상 필기
어느 대학이 방화벽으로 쓰는 리눅스 서버의 커널 로그다. `eth1`이 인터넷 쪽이다. 이 줄에서 알 수 있는 것은?

```text
Dec 22 03:12:45 fw kernel: FW-DROP: IN=eth1 OUT=eth2 SRC=198.51.100.140 DST=172.16.20.8 LEN=60 TTL=47 DF PROTO=TCP SPT=40822 DPT=3389 WINDOW=64240 SYN URGP=0
```

1. 바깥에서 안쪽 서버의 3389번 포트에 연결을 청했다
2. 접두어가 `FW-DROP`이므로 이 줄을 남긴 규칙이 패킷을 버렸다
3. 이 서버 자신에게 온 패킷이라 `INPUT` 체인에서 남긴 줄이다
4. 이미 맺은 연결에서 자료를 보내는 패킷이다

답: 1

`IN=eth1`이 인터넷 쪽으로 들어왔다는 것이고, `DPT=3389`에 플래그가 `SYN`뿐이니 원격 데스크톱 포트에 연결을 청한 패킷이다.

2번의 접두어는 규칙을 쓴 사람이 붙인 글자이고, 이 줄을 남긴 `LOG`는 기록만 한다. 정말 버렸는지는 바로 다음 규칙이나 기본 정책을 봐야 안다. `OUT=eth2`가 차 있으니 지나가는 패킷이라 3번도 아니다. 이 서버로 온 것이라면 `OUT`이 비어 있다. 4번이라면 `SYN` 대신 `ACK`가 보여야 한다(2절).
:::

::: quiz 예상 필기
어느 박물관의 웹 서버에 규칙이 이것뿐이다. 손님이 80번 포트로 접속하면 어떻게 되는가?

```bash
iptables -P INPUT DROP
iptables -P OUTPUT DROP
iptables -P FORWARD DROP
iptables -A INPUT -p tcp --dport 80 -j ACCEPT
```

1. 손님의 SYN이 `INPUT`에서 버려져 접속하지 못한다
2. 손님의 SYN은 들어오지만 서버의 응답이 `OUTPUT`에서 버려진다
3. 연결 추적이 응답을 저절로 통과시켜 페이지가 열린다
4. 서버의 응답이 `FORWARD`에서 버려져 접속하지 못한다

답: 2

넷째 줄이 들어오는 SYN을 통과시키지만, 서버가 돌려보내는 SYN+ACK은 `OUTPUT`을 지나야 한다. 거기에는 허용하는 줄이 하나도 없어 기본 정책에 걸린다. 손님에게는 대답 없는 서버로 보인다.

3번처럼 되려면 규칙이 하나 더 있어야 한다. 연결 추적은 패킷에 상태를 붙일 뿐이고, 통과시키는 것은 규칙이기 때문이다. `iptables -A OUTPUT -m conntrack --ctstate ESTABLISHED -j ACCEPT`를 더하면 열린다. 4번의 `FORWARD`는 이 서버를 지나가는 패킷만 다룬다(1절, 3절).
:::

::: quiz 예상 필기
ping이 쏟아지는 것을 줄이려고 두 줄을 걸었다. 한 주소가 1초에 백 번씩 쉬지 않고 ping을 보내면 어떻게 되는가?

```bash
iptables -A INPUT -p icmp --icmp-type echo-request -m limit --limit 1/second --limit-burst 5 -j DROP
iptables -A INPUT -p icmp --icmp-type echo-request -j ACCEPT
```

1. 1초에 하나쯤만 통과하고 나머지는 버려진다
2. 처음 다섯 개만 통과하고 그 뒤는 모두 버려진다
3. 1초에 하나쯤만 버려지고 나머지는 통과한다
4. 백 개가 모두 버려진다

답: 3

`limit`은 한도 안의 패킷에 맞는다. 처음 다섯 개와 그 뒤로 1초에 하나쯤이 첫 줄에 맞아 버려지고, 한도를 넘친 나머지는 둘째 줄로 내려가 통과한다. 막으려던 것과 정반대가 된다.

1번은 타깃을 서로 바꿨을 때의 결과다. 한도 안의 것을 `ACCEPT`로 들이고 다음 줄에서 나머지를 `DROP`으로 버려야 뜻대로 된다. 한 줄로 넘치는 것을 버리고 싶다면 `hashlimit`의 `--hashlimit-above`를 쓴다(4절).
:::

::: quiz 예상 실기 단답형 3점
리눅스의 방화벽을 다룰 때 쓰는 말이다. 빈칸을 채워라.

- 한 출발지가 지금 붙들고 있는 연결의 수를 재는 모듈: (ㄱ)
- 인터넷에 붙을 때마다 바깥 주소가 바뀌는 곳에서, 출발지를 나가는 카드의 주소로 바꾸는 타깃: (ㄴ)
- 지금 걸려 있는 규칙을 모두 뽑아 파일로 저장할 때 쓰는 명령: (ㄷ)

답: ㄱ = connlimit / ㄴ = MASQUERADE | 마스커레이드 | 매스커레이드 / ㄷ = iptables-save

`recent`는 최근 몇 초 동안의 횟수를, `limit`과 `hashlimit`은 속도를 잰다. 연결을 맺어 놓고 놓지 않는 공격은 새 연결이 뜸해서 `recent`에 걸리지 않으므로 `connlimit`으로 센다.

바깥 주소가 고정이면 (ㄴ)의 자리에 `SNAT --to-source`를 쓴다. (ㄷ)으로 뽑은 파일은 `iptables-restore`로 되살린다(4절, 5절, 6절).
:::

::: quiz 예상 실기 실무형 16점
어느 화물 회사가 리눅스 서버를 방화벽으로 쓰려고 한다. 규칙은 아직 하나도 없다. 요구마다 알맞은 iptables 명령을 쓰라.

```text
eth0  바깥       203.0.113.2
eth1  서버 구역  172.16.10.0/24   배송 조회 웹 서버 172.16.10.10 (바깥 주소 203.0.113.10)
eth2  사무실     172.16.30.0/24
```

1. 바깥에서 203.0.113.10의 443번 포트(TCP)로 온 접속을 웹 서버로 가도록 목적지를 바꾼다.
2. 그렇게 바꾼 접속이 방화벽을 지나가게 한다.
3. 사무실의 PC들이 바깥으로 나갈 때 출발지를 203.0.113.2로 바꾼다.
4. 이미 맺은 연결과 거기에 딸린 패킷은 지나가게 하고, 허락하지 않은 것은 지나가지 못하게 기본 정책을 정한다(두 줄).

답: 서술

1. `iptables -t nat -A PREROUTING -d 203.0.113.10 -p tcp --dport 443 -j DNAT --to-destination 172.16.10.10`
2. `iptables -A FORWARD -i eth0 -d 172.16.10.10 -p tcp --dport 443 -m conntrack --ctstate NEW -j ACCEPT`
3. `iptables -t nat -A POSTROUTING -s 172.16.30.0/24 -o eth0 -j SNAT --to-source 203.0.113.2`
4. `iptables -A FORWARD -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT`와 `iptables -P FORWARD DROP`

채점 기준(4점씩)

- 1번: `-t nat`, `PREROUTING`, `DNAT --to-destination 172.16.10.10`을 모두 썼다. 하나가 빠지거나 틀리면 2점이다.
- 2번: `FORWARD`에 적고 목적지를 172.16.10.10으로 썼다. 목적지를 203.0.113.10으로 쓰면 2점, `INPUT`에 적으면 0점이다. `-i eth0`과 `--ctstate NEW`는 없어도 된다.
- 3번: `-t nat`, `POSTROUTING`, `-o eth0`, `SNAT --to-source 203.0.113.2`를 모두 썼다. 하나가 빠지면 2점이다. `eth0`의 주소가 203.0.113.2이므로 `MASQUERADE`로 써도 맞다.
- 4번: 두 줄을 모두 썼다. 한 줄에 2점이다.

2번에 203.0.113.10을 적지 않는 것은, `FORWARD`에 닿기 전에 목적지가 이미 바뀌었기 때문이다. 실제로 쓰려면 `net.ipv4.ip_forward`를 1로 켜고, 사무실에서 바깥으로 나가는 접속도 `FORWARD`에서 허락해야 한다(5절, 6절).
:::

## 다음 챕터

지금까지의 규칙은 새싹농장 안에서 끝났다. [62장 VPN과 IPsec](/study/infosec-engineer/62-vpn-ipsec)에서는 새로 연 출하장과 본사를 인터넷 위의 터널로 잇고, 그 안을 지나는 패킷을 어떻게 감추고 지키는지 본다.
