---
title: "DHCP와 DNS"
description: "새 노트북이 주소를 빌리고 이름을 찾아 주문 사이트에 닿기까지를 따라간다. DHCP의 네 단계와 위협, DNS의 계층과 질의, 존 파일과 존 전송, dig 결과를 실제 값으로 읽는다."
date: 2026-12-22
tags: [정보보안기사, 어플리케이션 보안, DHCP, DNS, 존 전송, dig]
prev: /study/infosec-engineer/74-api-waf
next: /study/infosec-engineer/76-dns-security
---

# DHCP와 DNS

::: info 학습 목표
- DHCP의 네 메시지를 순서대로 놓고, 주소 고갈과 가짜 DHCP 서버를 스위치에서 막는 방법을 설명할 수 있다.
- 이름 하나가 주소로 바뀌는 길을 캐시와 hosts 파일부터 권한 DNS 서버까지 순서대로 설명할 수 있다.
- 존 파일의 레코드와 SOA의 칸을 읽고, 이름 끝의 점이 빠진 줄을 찾을 수 있다.
- 주 서버와 보조 서버의 존 설정을 쓰고, 존 전송이 누구에게 열렸는지 결과로 판단할 수 있다.
- dig 결과의 상태, 플래그, TTL을 읽고 캐시가 언제 새로 채워지는지 계산할 수 있다.
:::

::: tip 시작하기 전에
IP 주소와 기본 게이트웨이는 [44장](/study/infosec-engineer/44-ip-addressing), UDP와 TCP의 차이는 [46장](/study/infosec-engineer/46-tcp-udp)에 있다.
:::

사무실에 새 노트북이 한 대 왔다. 소라가 랜선을 꽂고 주소창에 `www.saessak.example`을 치자, 아무것도 설정하지 않았는데 주문 사이트가 바로 열렸다. 그 짧은 사이에 노트북은 두 번 물었다. 처음에는 자기가 쓸 IP 주소를, 이어서 `www.saessak.example`의 IP 주소를 물었다. 앞의 물음에는 DHCP가, 뒤의 물음에는 DNS가 답한다.

두 약속에는 같은 약점이 있다. 묻는 쪽이 답하는 쪽을 확인하지 않고 먼저 온 답을 믿는다. 이 장의 가짜 DHCP 서버도, [다음 장](/study/infosec-engineer/76-dns-security)의 DNS 공격도 여기서 시작한다. 어떻게 속이는지를 알려면 제대로 돌아가는 모습부터 알아야 하므로, 이 장에서는 노트북의 두 물음을 실제로 오간 값으로 따라간다.

실기에서는 설정과 명령의 결과를 읽는 문제로 나온다. 살펴본 실기 서른두 회차에서 이 장의 내용으로 열 문항이 나왔고, 두 DNS 서버의 존 설정을 쓰는 문제는 두 번 되풀이됐다. DHCP 패킷과 DNS의 출력은 록키 리눅스 9 실습 서버에서 얻은 것이고(DNS 서버 프로그램은 BIND 9.16), 윈도우의 화면과 스위치의 설정은 예시다.

## 1. DHCP의 네 단계와 위협

노트북이 네트워크를 쓰려면 네 가지를 알아야 한다. 자기 IP 주소와 서브넷 마스크, 바깥으로 나갈 때 거칠 기본 게이트웨이, 이름을 물어볼 DNS 서버다. 이것을 기계마다 사람이 적어 넣으면 탈이 난다. 두 대에 같은 주소를 적으면 둘 다 통신이 되다 말다 하고, DNS 서버를 바꾸는 날에는 모든 기계를 돌아다녀야 한다.

그래서 한 서버가 주소를 모아 두고, 새로 온 기계에 나머지 설정까지 얹어 빌려주게 했다. 이 약속이 **DHCP**(Dynamic Host Configuration Protocol, 동적 호스트 구성 프로토콜)다. 새싹농장의 사무실에서는 방화벽(192.168.30.1)이 DHCP 서버를 겸한다.

### 주소를 빌리는 네 걸음

어려운 것은 첫마디다. 노트북은 아직 주소가 없고, 서버가 어디 있는지도 모른다. 그래서 같은 네트워크의 모두에게 한꺼번에 묻는다. 목적지에 255.255.255.255를 적으면 모두가 받는데, [42장](/study/infosec-engineer/42-network-basics)에서 본 브로드캐스트가 이것이다. 출발지에는 적을 주소가 없으니 0.0.0.0을 쓴다.

![새 노트북과 DHCP 서버가 DISCOVER, OFFER, REQUEST, ACK를 주고받고 네 시간 뒤에 임대를 늘리는 순서](/images/study-infosec-engineer/75-dhcp-steps-light.png)
![새 노트북과 DHCP 서버가 DISCOVER, OFFER, REQUEST, ACK를 주고받고 네 시간 뒤에 임대를 늘리는 순서](/images/study-infosec-engineer/75-dhcp-steps-dark.png)

1번부터 4번까지가 주소를 빌리는 네 단계다. 영어 이름의 앞 글자를 따서 DORA라고 외운다. 이때 오간 패킷을 `tcpdump`로 떠서 볼 칸만 남기면 이렇다.

```text
0.0.0.0.68 > 255.255.255.255.67: BOOTP/DHCP, Request from 00:00:5e:00:53:2c
    DHCP-Message (53), length 1: Discover
192.168.30.1.67 > 255.255.255.255.68: BOOTP/DHCP, Reply
    Your-IP 192.168.30.42
    DHCP-Message (53), length 1: Offer
    Server-ID (54), length 4: 192.168.30.1
    Lease-Time (51), length 4: 28800
    Subnet-Mask (1), length 4: 255.255.255.0
    Default-Gateway (3), length 4: 192.168.30.1
    Domain-Name-Server (6), length 4: 192.168.10.30
0.0.0.0.68 > 255.255.255.255.67: BOOTP/DHCP, Request from 00:00:5e:00:53:2c
    DHCP-Message (53), length 1: Request
    Requested-IP (50), length 4: 192.168.30.42
    Server-ID (54), length 4: 192.168.30.1
192.168.30.1.67 > 255.255.255.255.68: BOOTP/DHCP, Reply
    Your-IP 192.168.30.42
    DHCP-Message (53), length 1: ACK
```

주소 뒤에 점으로 이어 붙은 숫자가 포트다. DHCP는 UDP를 쓰고, 서버는 67번, 단말은 68번 포트로 받는다. `BOOTP`는 DHCP가 물려받은 옛 약속의 이름이라 지나쳐도 된다. 첫 묶음의 DISCOVER(발견)는 서버가 있는지 묻는 말이다. 둘째 묶음의 OFFER(제안)에서 서버는 빌려줄 주소 192.168.30.42와 나머지 설정을 한꺼번에 내민다. 노트북에는 아직 쓸 주소가 없어서, 이 답도 여기서는 255.255.255.255로 모두에게 갔다. `Lease-Time`(임대 시간)의 28800은 초로 적은 것이라, 여덟 시간 동안만 빌려준다는 뜻이다.

셋째 묶음이 REQUEST(요청)다. 누가 제안했는지 이미 아는데도 노트북은 다시 브로드캐스트로 보낸다. 제안한 서버가 둘 이상일 수 있어서다. 고른 서버를 `Server-ID`에 적어 모두에게 알리면, 고르지 않은 서버는 내밀었던 주소를 거둬들인다. 마지막 ACK(확인)를 받고 나서야 노트북은 그 주소를 쓴다.

빌린 기한은 끝나기 전에 늘린다. 임대 시간의 절반(50%)이 지나면 그림의 5번처럼 빌려준 서버에 바로 묻고, 그 서버가 답하지 않으면 87.5%가 지났을 때 아무 서버나 답하라고 브로드캐스트로 묻는다. 여덟 시간을 빌렸다면 네 시간과 일곱 시간이 지난 때다.

이름을 알아 둘 메시지가 넷 더 있다.

- NAK: 서버가 거절한다. 다른 네트워크에서 쓰던 주소를 그대로 달라고 하면 이 답이 온다.
- DECLINE: 받은 주소를 이미 누가 쓰고 있다고 단말이 알린다.
- RELEASE: 단말이 주소를 돌려준다. 윈도우에서는 `ipconfig /release`로 돌려주고 `ipconfig /renew`로 다시 빌린다.
- INFORM: 주소는 있으니 나머지 설정만 달라고 한다.

브로드캐스트는 라우터를 넘지 못한다. 서버가 다른 망에 있으면 라우터가 물음을 대신 전해 주는 DHCP 릴레이(relay)를 켜야 한다. 서버를 끝내 찾지 못한 윈도우 PC는 169.254로 시작하는 주소를 스스로 붙인다. 그러니 이 주소가 보이면 DHCP 서버에 닿지 못한 것이다. IPv6에서는 DHCPv6가 같은 일을 하고, 서버가 547번, 단말이 546번 포트를 쓴다.

### 주소 고갈과 가짜 DHCP 서버

네 메시지 어디에도 상대가 진짜인지 확인할 칸이 없다. DHCP의 표준 문서도 [스스로 그렇게 밝혀 두었다](https://www.rfc-editor.org/rfc/rfc2131.html#section-7). 그래서 빌리는 쪽을 꾸며도, 빌려주는 쪽을 꾸며도 통한다.

빌리는 쪽을 꾸미는 것이 **DHCP 고갈**(DHCP starvation) 공격이다. MAC 주소를 바꿔 가며 새 단말인 척 계속 빌린다. 사무실처럼 /24 대역 하나를 쓰는 곳에서 빌려줄 수 있는 주소는 많아야 254개라 금세 바닥난다. 그 뒤에 온 진짜 단말은 주소를 받지 못한다.

빌려주는 쪽을 꾸미는 것이 **가짜 DHCP 서버**(rogue DHCP server)다. DHCP 스푸핑이라고도 한다. 사무실에 들어온 공격자의 PC가 진짜 서버보다 먼저 OFFER를 보내면, 노트북은 대개 먼저 온 제안을 고른다. 거기에 거짓 게이트웨이가 들어 있으면 노트북이 밖으로 보내는 통신이 모두 공격자를 거친다. [8장](/study/infosec-engineer/08-key-exchange)의 중간자 공격이 되는 것이다. 거짓 DNS 서버가 들어 있으면 이름을 물을 때마다 공격자가 답한다. 그래도 인터넷은 잘 되니 쓰는 사람은 알아채지 못한다. 고갈 공격으로 진짜 서버의 주소를 먼저 바닥내면 가짜만 답하게 되므로, 둘을 이어 쓰기도 한다.

속은 노트북에는 흔적이 남는다. 윈도우에서 `ipconfig /all`을 쳤을 때 뒤의 두 줄을 보자.

```text
   IPv4 Address. . . . . . . . . . . : 192.168.30.42(Preferred)
   Subnet Mask . . . . . . . . . . . : 255.255.255.0
   Default Gateway . . . . . . . . . : 192.168.30.1
   DHCP Server . . . . . . . . . . . : 192.168.30.66
   DNS Servers . . . . . . . . . . . : 192.168.30.66
```

게이트웨이까지는 맞다. 그런데 주소를 빌려준 곳이 방화벽이 아니라 같은 사무실의 어느 PC이고, DNS 서버도 그 PC다. 제대로 받았다면 DHCP 서버는 192.168.30.1, DNS 서버는 192.168.10.30이어야 한다.

단말은 누가 진짜인지 가릴 수 없지만 스위치는 가릴 수 있다. 메시지가 몇 번 포트로 들어왔는지 알기 때문이다. OFFER와 ACK는 서버만 하는 말이니, 서버가 있는 쪽 포트만 믿고 나머지 포트에서 들어온 것은 버리면 된다. 이 기능이 **DHCP 스누핑**(DHCP snooping)이다.

![믿는 24번 포트로 온 방화벽의 OFFER는 노트북에 넘기고, 믿지 않는 15번 포트로 온 공격자의 OFFER는 버리는 스위치](/images/study-infosec-engineer/75-dhcp-snooping-light.png)
![믿는 24번 포트로 온 방화벽의 OFFER는 노트북에 넘기고, 믿지 않는 15번 포트로 온 공격자의 OFFER는 버리는 스위치](/images/study-infosec-engineer/75-dhcp-snooping-dark.png)

[49장](/study/infosec-engineer/49-devices-vlan)에서 켜 본 설정 가운데 스누핑에 관한 줄만 옮겼다. 이번에는 고갈 공격까지 막도록 마지막 두 줄을 더했다.

```text
ip dhcp snooping
ip dhcp snooping vlan 30,40
!
interface GigabitEthernet1/0/24
 ip dhcp snooping trust
!
interface GigabitEthernet1/0/12
 ip dhcp snooping limit rate 10
```

첫 줄이 기능을 켜고, 둘째 줄이 사무실의 VLAN인 30번과 농장의 40번에 적용한다. 방화벽이 꽂힌 24번 포트에만 `trust`를 적어 신뢰 포트(trusted port)로 둔다. 적지 않은 포트는 모두 비신뢰 포트(untrusted port)다. 12번 포트의 `limit rate 10`은 DHCP 메시지를 1초에 열 개까지만 받으라는 뜻이다. 주소를 쏟아지듯 빌려 가는 고갈 공격이 여기서 걸린다. 49장에서 본 포트 보안도 한 포트에서 배울 MAC 주소의 수를 묶으므로 고갈 공격을 막는다.

스누핑을 켠 스위치는 어느 포트의 어느 MAC 주소가 어떤 IP를 빌렸는지 표로 적어 둔다. ARP 스푸핑을 막는 동적 ARP 검사([55장](/study/infosec-engineer/55-sniffing-spoofing))가 이 표를 보고 거짓 ARP를 가려낸다.

| 공격 | 꾸미는 쪽 | 단말이 겪는 일 | 막는 설정 |
|---|---|---|---|
| DHCP 고갈 | 빌리는 단말 | 주소를 받지 못함 | 포트 보안, 횟수 제한 |
| 가짜 DHCP 서버 | 빌려주는 서버 | 거짓 게이트웨이나 DNS | DHCP 스누핑 |

## 2. DNS의 계층과 질의

주소를 받은 노트북은 이제 `www.saessak.example`이 어디인지 알아야 한다. 사람은 이름으로 찾지만 패킷은 주소로만 간다. 인터넷이 작던 때에는 모든 컴퓨터의 이름과 주소를 [파일 하나](https://www.rfc-editor.org/rfc/rfc1034.html#section-2.1)에 적어 두고 모두가 내려받아 썼다. 컴퓨터가 늘자 파일이 커졌고, 이름 하나를 바꿔도 모두가 다시 받을 때까지 기다려야 했다. 그래서 이름을 층으로 나누고 층마다 맡은 곳이 따로 답하게 했다. 이것이 **DNS**(Domain Name System)다.

![루트 아래에 최상위 도메인 example, 그 아래에 saessak과 www가 이어지고 층마다 답을 가진 서버가 다른 나무 그림](/images/study-infosec-engineer/75-dns-tree-light.png)
![루트 아래에 최상위 도메인 example, 그 아래에 saessak과 www가 이어지고 층마다 답을 가진 서버가 다른 나무 그림](/images/study-infosec-engineer/75-dns-tree-dark.png)

이름은 오른쪽으로 갈수록 큰 묶음이다. `www.saessak.example`의 맨 끝에는 보통 적지 않는 점이 하나 더 있는데, 이 점이 나무의 꼭대기인 루트(root)다. 루트 서버는 `example` 같은 최상위 도메인(TLD)을 누가 맡았는지만 안다. `example`을 맡은 서버는 `saessak.example`을 누가 맡았는지만 안다. 그 아래의 `www`와 `mail`은 새싹농장의 `ns`가 안다. 이렇게 아래층을 남에게 맡기고 어디로 가면 되는지만 알려 주는 것을 위임(delegation)이라고 한다.

한 곳이 맡아 관리하는 범위를 **존**(zone, 영역)이라 하고, 그 존의 답을 가진 서버를 **권한 DNS 서버**(authoritative DNS server)라고 한다. `ns`는 saessak.example 존의 권한 DNS 서버다. 호스트부터 루트의 점까지 빠짐없이 적은 `www.saessak.example.`은 FQDN(Fully Qualified Domain Name, 전체 도메인 이름)이라고 부른다. 끝의 점은 3절에서 다시 나온다.

### 재귀 질의와 반복 질의

민지가 집에서 주문 사이트를 열 때를 따라가 보자. 민지의 PC에서 이름을 묻는 일은 리졸버(resolver)라는 프로그램이 맡는다. 리졸버는 루트부터 차례로 묻지 않는다. 통신사의 서버에 한 번 묻고 답을 기다린다. 이렇게 남의 물음을 받아 끝까지 찾아 주는 서버가 **재귀 DNS 서버**(recursive DNS server)다. 찾은 답을 기억해 두었다가 다시 쓰므로 캐시 DNS 서버라고도 부른다.

![민지의 PC가 통신사의 재귀 서버에 묻고, 재귀 서버가 루트, example, ns에 차례로 물어 답을 돌려주는 여덟 단계](/images/study-infosec-engineer/75-dns-lookup-light.png)
![민지의 PC가 통신사의 재귀 서버에 묻고, 재귀 서버가 루트, example, ns에 차례로 물어 답을 돌려주는 여덟 단계](/images/study-infosec-engineer/75-dns-lookup-dark.png)

1번이 **재귀 질의**(recursive query)다. 끝까지 찾아서 답을 달라는 물음이라 8번에서 답이나 실패 가운데 하나가 돌아온다. 순환 질의라고 옮긴 책도 있다. 2번, 4번, 6번은 **반복 질의**(iterative query)다. 받은 서버는 아는 만큼만 답하고, 모르면 다음에 물어볼 곳을 알려 준다. 그래서 단말과 재귀 서버 사이가 재귀이고, 재귀 서버와 나머지 서버 사이가 반복이다.

새싹농장의 `ns`는 두 일을 겸한다. 바깥에서 saessak.example을 물으면 권한 DNS 서버로서 답하고, 사무실 PC가 바깥의 이름을 물으면 재귀 DNS 서버로서 대신 찾아 준다. 1절의 OFFER에 192.168.10.30이 들어 있던 까닭이다.

온 세상의 재귀 서버가 루트에 묻는데 루트 서버의 이름은 a부터 m까지 열셋뿐이다. 그래도 버티는 것은 이름 하나를 여러 대가 나눠 맡기 때문이다. 2026년 12월 현재 [2천 대가 넘는](https://root-servers.org/) 서버가 세계 곳곳에서 답한다. 같은 IP 주소를 여러 곳의 서버에 달고 저마다 BGP([47장](/study/infosec-engineer/47-routing))로 그 주소를 알리면, 패킷은 경로가 가까운 곳으로 간다. [42장](/study/infosec-engineer/42-network-basics)의 애니캐스트(anycast)를 이렇게 쓴다. 한쪽에 공격이 몰려도 [나머지 서버는 계속 답한다](https://www.rfc-editor.org/rfc/rfc4786.html#section-3.2).

### 답을 기억하는 시간, TTL

7번의 답에는 3,600이라는 숫자가 붙어 있다. 이 답을 3,600초 동안 기억해도 된다는 뜻이고, 이 값을 **TTL**(Time To Live, 유지 시간)이라고 한다. 그동안 같은 물음이 오면 통신사 서버는 2번부터 7번까지를 건너뛰고 바로 답한다. 대신 `ns`에서 주소를 바꿔도 길게는 한 시간 동안 옛 답이 돌아다닌다. 서버를 옮기기 전에 TTL부터 줄여 두는 것이 이 때문이다.

IP 헤더에도 TTL이 있어 헷갈리기 쉽다([45장](/study/infosec-engineer/45-ip-icmp)). 그쪽은 앞으로 거칠 수 있는 라우터의 수이고, DNS의 TTL은 초다.

### 단말이 먼저 보는 곳

민지의 PC는 통신사에 묻기 전에 자기 안부터 뒤진다. 차례는 이렇다.

1. 브라우저가 기억해 둔 답
2. 운영체제의 DNS 캐시
3. hosts 파일
4. 설정된 DNS 서버

hosts 파일은 인터넷이 함께 쓰던 그 파일의 후손이다. 이름과 주소의 짝을 손으로 적는 파일로, 윈도우에서는 `C:\Windows\System32\drivers\etc\hosts`, 유닉스에서는 `/etc/hosts`에 있다. 윈도우는 이 내용을 [캐시에 미리 올려 두므로](https://learn.microsoft.com/en-us/windows-server/networking/dns/queries-lookups) 2번과 3번을 한꺼번에 보는 셈이다. 어느 쪽이든 DNS 서버보다 앞선다. 누가 이 파일에 은행의 이름과 엉뚱한 주소를 적어 두면 DNS 서버의 바른 답은 쓰이지 않는다. 다음 장의 파밍이 노리는 자리가 여기다.

리눅스에서는 이 차례를 `/etc/nsswitch.conf`에서 `hosts: files dns`로 시작하는 줄이 정한다. `files`가 hosts 파일이다. 물어볼 DNS 서버의 주소는 `/etc/resolv.conf`에 적는다.

```text
nameserver 192.168.10.30
```

서버의 주소를 바꿨는데 한 PC에서만 옛 서버로 접속된다면 그 PC의 캐시를 의심한다. 윈도우는 `ipconfig /displaydns`로 캐시를 보여 준다.

```text
    Record Name . . . . . : www.saessak.example
    Record Type . . . . . : 1
    Time To Live  . . . . : 2891
    Data Length . . . . . : 4
    Section . . . . . . . : Answer
    A (Host) Record . . . : 203.0.113.10
```

이 답은 2,891초 뒤에야 사라진다. 기다리지 않고 지금 비우려면 `ipconfig /flushdns`를 친다.

### UDP와 TCP의 53번 포트

DNS 서버는 53번 포트로 물음을 받는다. 물음과 답이 짧아서 보통은 연결을 맺지 않는 UDP로 한 번에 오간다. 답이 길면 서버는 잘렸다는 표시(TC)를 붙여 보내고, 묻는 쪽은 TCP로 다시 묻는다. 존을 통째로 옮기는 4절의 존 전송은 처음부터 TCP다. 그래서 DNS가 UDP만 쓴다고 여겨 방화벽에서 TCP 53번을 막으면 긴 답을 받지 못한다. TCP는 골라 넣는 기능이 아니라 [반드시 갖춰야 하는](https://www.rfc-editor.org/rfc/rfc7766.html) 기능이다.

## 3. 레코드와 존 파일

이제 `ns`의 안을 들여다본다. 여기서 도는 DNS 서버 프로그램은 유닉스에서 널리 쓰는 BIND다. 실행되는 프로그램의 이름은 `named`이고, 설정 파일은 `/etc/named.conf`다. 어떤 존을 어느 파일에서 읽을지 여기에 적는다.

```text
options {
    directory "/var/named";
};

zone "saessak.example" IN {
    type primary;
    file "saessak.example.zone";
};
```

`type primary`는 이 서버가 원본을 가졌다는 뜻인데, 원본과 사본의 관계는 4절에서 본다. 존의 내용은 `/var/named/saessak.example.zone`이라는 존 파일에 있다.

```text
$TTL 3600
@       IN  SOA    ns.saessak.example. admin.saessak.example. (
                   2026122201  ; 일련번호(serial)
                   7200        ; 새로 고침(refresh)
                   1800        ; 다시 시도(retry)
                   1209600     ; 만료(expire)
                   600 )       ; 없다는 답을 기억할 시간(minimum)
        IN  NS     ns.saessak.example.
        IN  NS     ns2.saessak.example.
        IN  MX     10 mail.saessak.example.
        IN  TXT    "v=spf1 ip4:203.0.113.20 mx -all"
        IN  A      203.0.113.10
ns      IN  A      203.0.113.30
ns2     IN  A      198.51.100.30
www     IN  A      203.0.113.10
mail    IN  A      203.0.113.20
ftp     IN  A      203.0.113.40
api     IN  CNAME  www.saessak.example.
db      IN  A      192.168.20.10
file    IN  A      192.168.20.20
```

레코드 하나는 왼쪽부터 이름, 클래스, 종류, 값이다. 클래스 `IN`은 인터넷이라는 뜻이고 늘 이것을 쓴다. 이름 자리의 `@`는 존의 이름인 saessak.example을 가리킨다. 이름이 비어 있으면 바로 위의 이름을 이어 쓴다. 그러니 NS부터 첫째 A까지 다섯 줄은 모두 saessak.example의 레코드다. 맨 위의 `$TTL`은 따로 적지 않은 레코드에 붙일 TTL이고, `;` 뒤는 주석이다.

종류마다 알려 주는 것이 다르다. 시험에 나오는 종류를 표에 모았다. 번호는 `ipconfig /displaydns`의 `Record Type`에 보이는 값이다.

| 레코드 | 번호 | 알려 주는 것 |
|---|---:|---|
| A | 1 | 이름의 IPv4 주소 |
| NS | 2 | 존을 맡은 서버 |
| CNAME | 5 | 별명의 진짜 이름 |
| SOA | 6 | 존의 대표 정보 |
| PTR | 12 | 주소의 이름 |
| MX | 15 | 메일을 받을 서버 |
| TXT | 16 | 글(SPF 같은 메일 인증) |
| AAAA | 28 | 이름의 IPv6 주소 |
| SRV | 33 | 서비스를 맡은 호스트와 포트 |
| ANY | 255 | 물을 때만 쓴다. 있는 것 모두 |

MX의 값에는 숫자가 하나 더 붙는다. 메일 서버가 여럿일 때 어디로 먼저 보낼지를 정하는 우선순위이고, 작을수록 먼저다. 10번 서버가 답하지 않으면 20번 서버로 보낸다. CNAME은 별명이다. 74장의 `api.saessak.example`도 `web`에 붙인 별명이라, 이 이름을 물으면 `www.saessak.example`을 다시 찾아 그 주소까지 돌려준다. 별명을 붙인 이름에는 다른 레코드를 함께 둘 수 없다.

### SOA의 일곱 칸

SOA(Start of Authority)는 존마다 하나씩 맨 앞에 오는 레코드다. 첫 두 칸은 주 서버의 이름과 관리자의 메일 주소다. 존 파일에서 `@`는 다른 뜻으로 쓰이므로 메일 주소의 `@`를 점으로 적는다. `admin.saessak.example.`은 admin@saessak.example이라는 뜻이다. 괄호 안의 다섯 숫자는 존의 판 번호와 네 가지 시간이고, 시간은 모두 초로 적는다.

| 칸 | 값 | 뜻 |
|---|---:|---|
| 일련번호(serial) | 2026122201 | 존의 판 번호 |
| 새로 고침(refresh) | 7200 | 보조 서버가 확인하러 오는 간격 |
| 다시 시도(retry) | 1800 | 확인에 실패했을 때의 간격 |
| 만료(expire) | 1209600 | 보조 서버가 사본을 버리는 때 |
| 최소(minimum) | 600 | 없다는 답을 기억할 시간 |

일련번호는 고칠 때마다 올린다. 날짜 뒤에 그날 몇 번째로 고친 것인지를 두 자리로 붙이면 헷갈리지 않는다. 이 존의 보조 서버는 두 시간마다 확인하러 오고, 실패하면 30분마다 다시 오고, 14일 동안 한 번도 닿지 못하면 사본을 버린다.

::: warning 교재와 지금이 다른 것
SOA의 마지막 칸(minimum)은 오래도록 존의 기본 TTL로 쓰였다. 1998년의 [RFC 2308](https://www.rfc-editor.org/rfc/rfc2308.html)이 뜻을 바꿔, 지금은 없는 이름을 물었을 때 없다는 답을 기억해 둘 시간이고 기본 TTL은 `$TTL`이 따로 정한다. 시험에서 SOA의 칸을 물으면 차례(일련번호, 새로 고침, 다시 시도, 만료, 최소)와 앞의 네 뜻부터 답하고, 마지막 칸은 부정 응답의 캐시 시간으로 답한다.
:::

### 이름 끝의 점

존 파일에서 끝에 점이 없는 이름에는 존의 이름이 저절로 붙는다. `www`라고만 적어도 `www.saessak.example.`이 되는 까닭이다. 거꾸로 전체 이름을 적으면서 점을 빠뜨리면 존의 이름이 두 번 붙는다. MX 줄의 마지막 점 하나를 지우고 검사해 보았다.

```text
# named-checkzone saessak.example saessak.example.zone
zone saessak.example/IN: saessak.example/MX 'mail.saessak.example.saessak.example' has no address records (A or AAAA)
zone saessak.example/IN: loaded serial 2026122201
OK
```

끝에 OK가 나왔지만 첫 줄을 보면 메일을 받을 서버가 `mail.saessak.example.saessak.example`이 돼 있다. 이대로 올리면 바깥에서 온 메일이 갈 곳을 잃는다. CNAME 줄에서 점을 뺐을 때는 이런 경고조차 나오지 않았다. 여기서 OK는 문법이 맞다는 말이지 뜻대로 적혔다는 말이 아니다. 고친 뒤에는 5절의 `dig`로 물어서 확인한다.

### 주소로 이름 찾기

주소에서 이름을 찾는 것은 역방향 조회라고 한다. 이때는 `in-addr.arpa`라는 특별한 도메인 아래에서 PTR 레코드를 묻는다. 203.0.113.20의 이름이라면 `20.113.0.203.in-addr.arpa`에 적혀 있다. 주소를 뒤집는 것은 읽는 방향이 달라서다. 도메인 이름은 오른쪽이 큰 묶음인데 IP 주소는 왼쪽이 큰 묶음이라, 뒤집어 놓아야 큰 묶음부터 차례로 위임할 수 있다. 메일 서버는 말을 걸어 온 상대의 주소를 이렇게 거꾸로 찾아보고, 이름이 없으면 스팸을 의심한다([68장](/study/infosec-engineer/68-spam-mail-server)).

## 4. 존 전송

`ns`가 멈추면 어떻게 될까. 웹 서버와 메일 서버가 멀쩡해도 아무도 주소를 알아내지 못하니, 손님에게는 새싹농장이 통째로 사라진 것과 같다. 그래서 같은 존을 가진 서버를 다른 곳에 하나 더 둔다. 새싹농장은 바깥의 호스팅 회사에 `ns2`(198.51.100.30)를 맡겼다. 고치는 곳은 `ns` 하나로 두고 `ns2`는 베껴 간다. 원본을 가진 쪽이 **주 서버**(primary, 1차 서버), 베끼는 쪽이 **보조 서버**(secondary, 2차 서버)이고, 존을 베끼는 일이 **존 전송**(zone transfer)이다.

설정은 두 서버에 하나씩 적는다.

```text
# ns의 /etc/named.conf
zone "saessak.example" IN {
    type primary;
    file "saessak.example.zone";
    allow-transfer { 198.51.100.30; };
};

# ns2의 /etc/named.conf
zone "saessak.example" IN {
    type secondary;
    file "slaves/saessak.example.zone";
    primaries { 203.0.113.30; };
    allow-transfer { none; };
};
```

`zone` 뒤에는 서버의 이름이 아니라 존의 이름, 곧 도메인을 적는다. 두 서버가 같은 이름을 적는 까닭이다. 주 서버의 `file`은 사람이 고치는 원본이고, 보조 서버의 `file`은 베껴 온 것을 저장할 자리다. 보조 서버는 어디서 베낄지를 `primaries`에 적고, 주 서버는 누구에게 줄지를 `allow-transfer`에 적는다.

::: warning 교재와 지금이 다른 것
예전 실기의 답은 `type master`, `type slave`, `masters`였다. 요즘 문서는 `primary`, `secondary`, `primaries`로 바꿔 적는다. BIND 9.16은 둘 다 받아들이므로 답안에는 어느 쪽을 써도 되지만 한 답안에서 섞지 않는다.

기본값도 바뀌었다. BIND 9.18까지는 `allow-transfer`를 적지 않으면 누구나 존을 가져갔는데, 2024년에 나온 [9.20](https://bind9.readthedocs.io/en/stable/reference.html)부터는 적지 않으면 아무에게도 주지 않는다. 록키 리눅스 9에 든 9.16은 옛 기본값 그대로다. 시험에서는 `allow-transfer`에 보조 서버의 주소를 적어 막는다고 답한다.
:::

### 일련번호가 하는 일

보조 서버는 새로 고침 간격마다 주 서버의 SOA를 물어 일련번호를 견준다. 번호가 커졌으면 존을 받아 간다. 주 서버도 존을 고치면 바로 알림(NOTIFY)을 보내므로 보통은 두 시간을 기다리지 않는다. 통째로 받는 것을 AXFR, 바뀐 만큼만 받는 것을 IXFR이라고 한다.

그러면 존 파일을 고치고 일련번호를 그대로 두면 어떻게 될까. `blog` 한 줄을 더하고 번호는 놔둔 채 `ns`에 다시 읽혔다. 첫 줄은 `ns`의 로그, 둘째 줄은 알림을 받은 `ns2`의 로그다.

```text
zoneload: error: zone saessak.example/IN: zone serial (2026122201) unchanged. zone may fail to transfer to slaves.
general: info: zone saessak.example/IN: notify from 203.0.113.30#41907: zone is up to date
```

`ns2`는 번호가 같으니 이미 최신이라고 보고 받아 가지 않았다. 이제 `ns`에 물으면 `blog`가 있고 `ns2`에 물으면 없다. 손님은 어느 서버가 답했느냐에 따라 되다 말다 한다. 번호를 2026122202로 올리자 몇 초 만에 두 서버의 답이 같아졌다.

### 아무에게나 열린 존 전송

존 전송은 존에 적힌 것을 빠짐없이 내준다. `allow-transfer`를 적기 전의 `ns`에 바깥(198.51.100.23)에서 요청해 보았다. 열다섯 줄 가운데 여섯 줄만 옮긴다.

```text
$ dig @203.0.113.30 saessak.example axfr
saessak.example.       3600  IN  MX     10 mail.saessak.example.
api.saessak.example.   3600  IN  CNAME  www.saessak.example.
db.saessak.example.    3600  IN  A      192.168.20.10
file.saessak.example.  3600  IN  A      192.168.20.20
mail.saessak.example.  3600  IN  A      203.0.113.20
www.saessak.example.   3600  IN  A      203.0.113.10
```

어차피 알려진 웹과 메일 사이에 `db`와 `file`이 끼어 있다. 사무실에서 편하게 쓰려고 적어 둔 내부 서버다. 바깥 사람이 한 번 물어서 내부 서버망의 대역과 서버의 쓰임을 알아낸 것이다. 뚫린 것은 없어도 다음에 노릴 곳을 알려 준 셈이다. 공격자가 정보를 모을 때 존 전송부터 시도해 보는 까닭이기도 하다([54장](/study/infosec-engineer/54-scanning)).

`allow-transfer { 198.51.100.30; };`을 적고 다시 읽힌 뒤에는 같은 요청이 실패했다. 시도한 사실은 `ns`의 로그에 남았다.

```text
$ dig @203.0.113.30 saessak.example axfr
; Transfer failed.
```

```text
22-Dec-2026 16:43:51.378 security: error: client @0xf449b05e6590 198.51.100.23#53114 (saessak.example): zone transfer 'saessak.example/AXFR/IN' denied
```

여기서 멈추면 절반만 막은 것이다. 보조 서버에도 같은 존이 통째로 있다. `ns`만 막고 `ns2`에 같은 요청을 보내자 목록이 그대로 나왔다. 앞의 `ns2` 설정에 `allow-transfer { none; };`이 있는 것이 이 때문이다. `ns2`에서 다시 베껴 갈 서버는 없으니 아무에게도 주지 않는다.

`db`와 `file`은 처음부터 바깥에 답하는 존에 있을 까닭이 없었다. 안에서만 쓰는 이름은 안쪽 물음에만 답하는 존에 따로 둔다. 이렇게 나누는 것을 스플릿 DNS(split DNS)라고 한다. 존 전송을 막는 일은 주요정보통신기반시설 상세가이드(2026년판)의 U-50 항목이기도 하다.

## 5. dig로 확인하기

DNS에 문제가 생기면 어느 서버가 무엇이라고 답하는지부터 본다. 그 일을 하는 명령이 `dig`다. 민지와 같은 통신사를 쓰는 소라가 집에서 주문 사이트의 이름을 물어보았다. 읽는 데 필요 없는 몇 줄은 뺐다.

```text
$ dig www.saessak.example
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 24938
;; flags: qr rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1

;; QUESTION SECTION:
;www.saessak.example.		IN	A

;; ANSWER SECTION:
www.saessak.example.	3600	IN	A	203.0.113.10

;; Query time: 139 msec
;; SERVER: 198.51.100.53#53(198.51.100.53)
;; WHEN: Tue Dec 22 16:44:36 KST 2026
```

아래에서부터 보면 읽기 쉽다. `SERVER`는 답한 서버로, 통신사의 재귀 서버인 198.51.100.53이다. `ANSWER SECTION`이 답이고, 존 파일의 레코드와 같은 모양에 남은 TTL이 끼어 있다. 맨 위의 `status`는 물음이 어떻게 끝났는지를, `flags`는 어떤 답인지를 말한다. 답이 없거나 이상할 때는 이 둘부터 본다.

| status | 뜻 | 의심할 것 |
|---|---|---|
| NOERROR | 정상 | 답이 0개면 그 종류가 없음 |
| NXDOMAIN | 그런 이름이 없음 | 오타, 지운 레코드 |
| SERVFAIL | 답을 찾는 데 실패 | 권한 서버 고장, 서명 확인 실패 |
| REFUSED | 답하기를 거절 | 허락받지 않은 상대 |

플래그는 두 글자의 줄임말이다.

| 플래그 | 뜻 |
|---|---|
| `qr` | 응답(물음에는 없음) |
| `aa` | 권한 DNS 서버가 직접 한 답 |
| `tc` | 잘렸으니 TCP로 다시 물을 것 |
| `rd` | 재귀를 부탁함 |
| `ra` | 재귀를 해 줄 수 있음 |
| `ad` | DNSSEC으로 확인된 답(76장) |

소라가 받은 답에는 `rd`와 `ra`가 있고 `aa`가 없다. 통신사 서버가 대신 찾아 준 답이라는 뜻이다. 같은 물음을 사무실에서 `ns`에 바로 하면 `aa`가 보인다.

```text
$ dig @192.168.10.30 www.saessak.example
;; flags: qr aa rd ra; QUERY: 1, ANSWER: 1, AUTHORITY: 0, ADDITIONAL: 1
www.saessak.example.	3600	IN	A	203.0.113.10
```

윈도우의 `nslookup`은 이 구별을 말로 적어 준다. `aa`가 없는 답 앞에 권한 없는 응답(Non-authoritative answer)이라고 나온다. 틀린 답이라는 말이 아니라, 원본을 가진 서버에서 바로 온 것이 아니라는 말이다.

### TTL로 캐시 읽기

15분 뒤에 집에서 한 번 더 물었다.

```text
www.saessak.example.	2700	IN	A	203.0.113.10
;; Query time: 27 msec
;; WHEN: Tue Dec 22 16:59:36 KST 2026
```

TTL이 3600에서 2700으로 줄었다. 줄어든 900초가 바로 흘러간 15분이다. 통신사 서버가 `ns`에 다시 묻지 않고 캐시에서 꺼내 준 답이다. 반대로 `ns`에 바로 물으면 몇 번을 물어도 3600이다. 원본에는 줄어들 시간이 없기 때문이다.

원래의 TTL을 알면 답이 캐시에 언제 들어왔고 언제 사라질지도 셈할 수 있다.

```text
캐시에 들어온 뒤 지난 시간 = 원래 TTL - 지금 TTL = 3600 - 2700 = 900초
캐시에서 사라질 때까지    = 지금 TTL                = 2700초(45분)
```

지금 `ns`에서 `www`의 주소를 바꾸면, 이 통신사를 쓰는 손님은 45분 뒤인 17시 44분 36초부터 새 주소를 본다. 없다는 답도 이렇게 캐시된다. `wwww`처럼 잘못 친 이름을 물으면 `status`가 NXDOMAIN이고, SOA의 마지막 칸에 적힌 600초 동안 없는 것으로 기억된다. 새 이름을 존에 넣기 전에 먼저 물어보면, 넣은 뒤에도 10분 동안 없다고 나오는 것이 이 때문이다.

### 상황마다 쓰는 옵션

`dig`에 붙이는 말 몇 가지면 이 장의 내용을 모두 확인할 수 있다.

| 알고 싶은 것 | 명령 |
|---|---|
| 한 서버가 가진 답 | `dig @203.0.113.30 www.saessak.example` |
| 메일이 가는 곳 | `dig saessak.example MX` |
| 주소의 이름 | `dig -x 203.0.113.20` |
| 답만 짧게 | `dig www.saessak.example +short` |
| 존 전송이 열렸는지 | `dig @203.0.113.30 saessak.example axfr` |
| 루트부터 답까지의 길 | `dig www.saessak.example +trace` |

마지막의 `+trace`는 재귀 서버가 하는 일을 `dig`가 직접 해 보인다. 실제 인터넷에서는 루트의 줄이 열셋 나오지만 여기서는 하나만 두었다.

```text
$ dig www.saessak.example +trace
.                       517845  IN  NS  a.root-servers.net.
;; Received 103 bytes from 198.51.100.53#53(198.51.100.53) in 0 ms

example.                172800  IN  NS  a.nic.example.
;; Received 126 bytes from 198.41.0.4#53(a.root-servers.net) in 0 ms

saessak.example.        172800  IN  NS  ns.saessak.example.
saessak.example.        172800  IN  NS  ns2.saessak.example.
;; Received 143 bytes from 198.51.100.2#53(a.nic.example) in 0 ms

www.saessak.example.    3600    IN  A   203.0.113.10
;; Received 159 bytes from 203.0.113.30#53(ns.saessak.example) in 1 ms
```

`Received` 줄의 끝이 바로 위의 답을 준 서버다. 루트는 `example`을 맡은 서버를, 그 서버는 `saessak.example`을 맡은 두 서버를 알려 주었고, 마지막에 `ns`가 주소를 답했다. 2절의 그림에서 2번부터 7번까지가 그대로 보인다. 손님만 접속이 안 된다고 할 때 이 길을 따라가 보면 어느 층에서 끊겼는지 드러난다.

::: tip 핵심 정리
- DHCP도 DNS도 답한 쪽을 확인하지 않고 먼저 온 답을 믿는다. 이 장과 다음 장의 공격이 모두 여기서 나온다.
- DHCP는 DISCOVER, OFFER, REQUEST, ACK의 네 단계다. UDP를 쓰고 서버는 67번, 단말은 68번 포트다. 고갈 공격은 포트 보안으로, 가짜 DHCP 서버는 DHCP 스누핑으로 막는다.
- 단말과 재귀 서버 사이는 재귀 질의, 재귀 서버와 루트, 최상위, 권한 서버 사이는 반복 질의다. 단말은 DNS 서버보다 캐시와 hosts 파일을 먼저 본다.
- DNS는 53번 포트를 UDP와 TCP로 모두 쓴다. 긴 답과 존 전송이 TCP다.
- A는 IPv4, AAAA는 IPv6, MX는 메일 서버(작은 수가 먼저), CNAME은 별명, NS는 맡은 서버, PTR은 주소의 이름, SOA는 존의 대표 정보다.
- 존 전송은 `allow-transfer`에 보조 서버의 주소만 적고, 보조 서버에는 `none`을 적는다. 존을 고치면 일련번호를 올린다.
- dig에서 `aa`는 권한 DNS 서버의 답이고, 줄어든 TTL은 캐시에서 나온 답이라는 표시다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2020년 1회 필기
어느 병원의 도메인을 `dig`로 물어 모은 여섯 줄이다. 바깥의 메일 서버가 `info@haneul-clinic.example`로 가는 메일을 가장 먼저 보내 보는 주소는?

```text
haneul-clinic.example.       3600  IN  A      198.51.100.70
haneul-clinic.example.       3600  IN  MX     20 mx2.haneul-clinic.example.
haneul-clinic.example.       3600  IN  MX     10 mx1.haneul-clinic.example.
mail.haneul-clinic.example.  3600  IN  CNAME  www.haneul-clinic.example.
mx1.haneul-clinic.example.   3600  IN  A      198.51.100.71
mx2.haneul-clinic.example.   3600  IN  A      198.51.100.72
```

1. 198.51.100.70
2. 198.51.100.71
3. 198.51.100.72
4. `www.haneul-clinic.example`의 주소

답: 2

메일을 받을 서버는 MX 레코드가 정한다. 우선순위의 숫자가 작은 10번 `mx1`이 먼저이고, 그 이름의 A 레코드가 198.51.100.71이다.

3번은 큰 숫자가 먼저라고 거꾸로 읽은 답이다. `mx2`는 `mx1`이 답하지 않을 때 쓴다. 4번의 `mail`은 이름만 그럴듯한 별명이고, MX가 가리키지 않으므로 메일의 길과 상관없다. 1번은 도메인 이름에 바로 붙은 A 레코드라 웹 사이트를 열 때나 쓴다(3절).
:::

::: quiz 기출 2018년 2회 필기
어느 출판사가 오늘 아침 홈페이지 서버를 198.51.100.81에서 198.51.100.82로 옮기고 DNS의 A 레코드도 고쳤다. 다른 직원은 모두 새 서버로 접속하는데 한 사람의 윈도우 PC만 옛 서버로 간다. 그 PC에서 본 화면이 다음과 같다. 기다리지 않고 새 서버로 접속하게 하는 명령은?

```text
    Record Name . . . . . : www.booknest.example
    Record Type . . . . . : 1
    Time To Live  . . . . : 41873
    Section . . . . . . . : Answer
    A (Host) Record . . . : 198.51.100.81
```

1. `ipconfig /release`
2. `ipconfig /displaydns`
3. `ipconfig /flushdns`
4. `ipconfig /all`

답: 3

화면은 PC의 DNS 캐시다. 옛 주소가 41,873초, 곧 열한 시간 반 넘게 더 남아 있다. `/flushdns`로 캐시를 비우면 다음 접속 때 DNS 서버에 새로 묻는다.

2번은 이 화면을 띄운 명령이라, 보여 주기만 하고 지우지는 않는다. 1번은 DHCP로 빌린 주소를 돌려주는 명령이라 PC가 아예 통신하지 못하게 되고, 4번은 네트워크 설정을 보여 줄 뿐이다(1절, 2절).
:::

::: quiz 기출 2019년 1회 필기
새 PC가 주소를 받는 동안 오간 패킷을 차례대로 적었다. 주소 뒤의 빈칸은 포트다. (ㄱ), (ㄴ), (ㄷ)에 들어갈 것을 맞게 짝지은 것은?

```text
0.0.0.0.(ㄱ)       > 255.255.255.255.(ㄴ)   DISCOVER
192.168.70.1.(ㄴ)  > 255.255.255.255.(ㄱ)   (ㄷ)
0.0.0.0.(ㄱ)       > 255.255.255.255.(ㄴ)   REQUEST
192.168.70.1.(ㄴ)  > 255.255.255.255.(ㄱ)   ACK
```

1. 67, 68, OFFER
2. 68, 67, INFORM
3. 67, 68, NAK
4. 68, 67, OFFER

답: 4

0.0.0.0은 아직 주소가 없는 단말이 쓰는 출발지다. 그러니 (ㄱ)은 단말의 포트인 68, (ㄴ)은 서버의 포트인 67이다. DISCOVER를 받은 서버는 OFFER로 빌려줄 주소를 내민다.

1번은 두 포트를 뒤바꿨다. 헷갈리면 0.0.0.0이 붙은 쪽이 단말이라는 것부터 짚는다. 3번의 NAK는 서버가 요청을 거절하는 메시지이고, 2번의 INFORM은 이미 주소가 있는 단말이 나머지 설정만 달라고 할 때 보낸다(1절).
:::

::: quiz 기출 2020년 1회 필기
어느 윈도우 PC의 상태가 다음과 같다. 방금 처음 켠 브라우저로 `shop.flowermarket.example`에 접속하면 어느 주소로 가는가?

- hosts 파일에 `198.51.100.91  shop.flowermarket.example`이 적혀 있다.
- PC에 설정된 재귀 DNS 서버의 캐시에는 198.51.100.92가 들어 있다.
- 권한 DNS 서버는 관리자가 오늘 고친 198.51.100.93을 답한다.

1. 198.51.100.91
2. 198.51.100.92
3. 198.51.100.93
4. 세 주소가 서로 달라 접속하지 못한다

답: 1

단말은 브라우저가 기억한 답, 운영체제의 DNS 캐시, hosts 파일을 차례로 보고, 거기에 없을 때만 DNS 서버에 묻는다. hosts 파일에 이름이 있으니 DNS 서버에는 묻지도 않는다.

2번은 hosts 파일이 없을 때의 답이다. 3번은 거기에 더해 재귀 서버의 캐시에서도 옛 답이 지워진 뒤의 답이다. 가장 옳은 주소를 가진 곳이 권한 DNS 서버라도 묻는 차례는 맨 끝이다. hosts 파일이 바뀐 PC는 바깥에서 아무리 고쳐도 엉뚱한 곳으로 간다(2절).
:::

::: quiz 기출 2025년 2회 실기 단답형 3점
같은 재귀 DNS 서버에 한 이름을 10분 사이에 두 번 물었다. 숫자가 1800에서 1200으로 줄어든 것은 서버가 권한 DNS 서버에 다시 묻지 않고 (ㄱ)에 넣어 둔 답을 돌려주었기 때문이다. 이 숫자의 이름은 (ㄴ)이다. 이렇게 짧은 물음과 답은 보통 전송 계층의 (ㄷ) 프로토콜로 오간다. 빈칸에 들어갈 말을 적어라.

```text
www.riverbook.example.   1800   IN   A   198.51.100.84
;; WHEN: Tue Dec 22 14:00:00 KST 2026

www.riverbook.example.   1200   IN   A   198.51.100.84
;; WHEN: Tue Dec 22 14:10:00 KST 2026
```

답: ㄱ = 캐시 | DNS 캐시 | cache | 캐쉬 / ㄴ = TTL | Time To Live | 유지 시간 | 생존 시간 / ㄷ = UDP | User Datagram Protocol

10분은 600초이고, TTL도 꼭 600이 줄었다. 원본을 가진 서버에 바로 물었다면 두 번 다 1800이 나온다.

(ㄷ)에 TCP를 떠올렸다면 언제 TCP를 쓰는지까지 외워 둔다. 답이 길어 잘렸을 때와 존 전송이다. 어느 쪽이든 포트는 53번이다(2절, 5절).
:::

::: quiz 기출 2026년 2회 실기 단답형 3점
리눅스 서버에서 이름 풀이와 얽힌 파일 셋이다. BIND가 어떤 존을 어느 파일에서 읽을지 적는 설정 파일은 `/etc/` 아래의 (ㄱ), 이 서버가 이름을 물어볼 DNS 서버의 주소를 적는 파일은 `/etc/` 아래의 (ㄴ), 이름과 주소의 짝을 직접 적어 DNS 서버보다 먼저 보게 하는 파일은 `/etc/` 아래의 (ㄷ)이다. 파일의 이름을 적어라.

답: ㄱ = named.conf | /etc/named.conf / ㄴ = resolv.conf | /etc/resolv.conf / ㄷ = hosts | /etc/hosts | hosts 파일 | 호스트 파일

`named.conf`는 답하는 쪽(서버)의 설정이고 `resolv.conf`는 묻는 쪽(단말)의 설정이다. 한 컴퓨터가 두 일을 다 하면 두 파일이 모두 있다.

`resolv.conf`는 가운데의 e가 없어 `resolve.conf`로 잘못 적기 쉽다. hosts 파일과 DNS 서버 가운데 무엇을 먼저 볼지는 `/etc/nsswitch.conf`가 정한다(2절, 3절).
:::

::: quiz 기출 2023년 2회 실기 실무형 16점
어느 화물 회사가 도메인 `hanbit-cargo.example`의 DNS 서버를 BIND로 두 대 운영한다. 1차 서버는 198.51.100.61, 2차 서버는 198.51.100.62다. 물음에 답하라.

1. 1차 서버의 `/etc/named.conf`에 적을 존 설정을 쓰라. 존 파일은 `hanbit.zone`이고 존 전송은 2차 서버에만 허용한다.
2. 2차 서버의 `/etc/named.conf`에 적을 존 설정을 쓰라. 사본은 `slaves/hanbit.zone`에 저장하고, 2차 서버에서는 아무도 존을 가져가지 못하게 한다.
3. 1차 서버의 존 전송을 누구에게나 열어 두면 생기는 문제를 쓰라.
4. 1차 서버의 존 파일에 레코드를 더하고 다시 읽혔는데 2차 서버에는 나타나지 않는다. 존 파일에서 확인할 칸과 까닭을 쓰라.

답: 서술

1. 존의 이름에는 도메인을 적는다.

   ```text
   zone "hanbit-cargo.example" IN {
       type primary;
       file "hanbit.zone";
       allow-transfer { 198.51.100.62; };
   };
   ```

2. 어디서 베껴 올지를 `primaries`에 적는다.

   ```text
   zone "hanbit-cargo.example" IN {
       type secondary;
       file "slaves/hanbit.zone";
       primaries { 198.51.100.61; };
       allow-transfer { none; };
   };
   ```

3. 바깥 사람이 한 번의 요청으로 존에 든 서버의 이름과 주소를 모두 얻는다. 내부 서버의 이름과 대역까지 드러나 다음에 노릴 곳을 알려 주게 된다.
4. SOA의 일련번호(serial)를 확인한다. 2차 서버는 일련번호가 커졌을 때만 존을 받아 간다. 번호를 올리지 않으면 이미 최신이라고 보고 받아 가지 않는다.

채점 기준(4점씩)

- 1번: 도메인으로 된 존 이름, `type primary`, `file`, `allow-transfer`에 2차 서버의 주소를 모두 맞게 썼다. 하나가 틀리면 2점이다.
- 2번: `type secondary`, `file`, `primaries`에 1차 서버의 주소, `allow-transfer { none; };`을 모두 맞게 썼다. 하나가 틀리면 2점이다.
- 3번: 서버의 이름과 주소가 통째로 드러난다는 것과, 내부 구성이 알려져 공격에 쓰인다는 것을 썼다. 정보가 샌다고만 쓰면 2점이다.
- 4번: 일련번호라는 칸의 이름과, 번호가 커져야 받아 간다는 까닭을 썼다. 이름만 쓰면 2점이다.

`type master`, `type slave`, `masters`로 적어도 맞다. 존 전송을 여는 줄로 `allow-update`를 적으면 틀린다. 그것은 존의 레코드를 원격에서 고칠 수 있게 하는 설정이고 [76장](/study/infosec-engineer/76-dns-security)에서 다룬다(3절, 4절).
:::

### 예상 문제

::: quiz 예상 필기
한 도서관이 `www.mosslibrary.example`의 주소를 198.51.100.95에서 198.51.100.96으로 조금 전에 바꿨다. 이 이름의 TTL은 줄곧 600초였다. 두 서버에 같은 이름을 물은 결과를 바르게 읽은 것은?

```text
[가] ;; flags: qr rd ra; QUERY: 1, ANSWER: 1
     www.mosslibrary.example.  412  IN  A  198.51.100.95
[나] ;; flags: qr aa rd; QUERY: 1, ANSWER: 1
     www.mosslibrary.example.  600  IN  A  198.51.100.96
```

1. [가]는 존의 원본을 가진 권한 DNS 서버의 답이다
2. [가]의 답은 412초 전에 캐시에 들어왔다
3. [나]에 1분 뒤에 다시 물으면 TTL이 540으로 나온다
4. [가]에 412초가 지난 뒤에 물으면 198.51.100.96이 나온다

답: 4

[가]에는 `aa`가 없고 TTL이 600보다 작다. 재귀 DNS 서버가 캐시에서 꺼내 준 옛 답이다. 412초 뒤에 이 답이 지워지면 권한 DNS 서버에 새로 묻게 되고, 그때부터 새 주소가 나온다.

2번은 남은 시간과 지난 시간을 바꿔 읽었다. 캐시에 들어온 때는 600에서 412를 뺀 188초 전이다. 3번의 [나]는 `aa`가 있는 권한 DNS 서버라 몇 번을 물어도 600이다(5절).
:::

::: quiz 예상 필기
어느 꽃 시장이 새로 쓴 존 파일이다. 이 파일을 올린 뒤에 벌어지는 일로 맞는 것은?

```text
$TTL 3600
@       IN  SOA  ns1.flowermarket.example. admin.flowermarket.example. (
                 2026122204 7200 1800 1209600 600 )
        IN  NS   ns1.flowermarket.example.
        IN  MX   10 mail.flowermarket.example
ns1     IN  A    198.51.100.121
www     IN  A    198.51.100.122
mail    IN  A    198.51.100.123
```

1. MX 줄의 문법이 틀려 존 전체가 올라가지 않는다
2. 바깥에서 온 메일이 없는 이름을 찾다가 전달되지 않는다
3. `www`의 끝에도 점이 없어 홈페이지의 주소를 찾을 수 없다
4. 보조 서버가 10초마다 존이 바뀌었는지 확인하러 온다

답: 2

MX의 값 `mail.flowermarket.example` 끝에 점이 없다. 존의 이름이 한 번 더 붙어 `mail.flowermarket.example.flowermarket.example.`을 가리키게 되는데, 그런 이름은 없다.

점이 없는 것은 문법에 어긋나지 않는다. 그래서 1번의 말과 달리 `named-checkzone`도 OK를 내고 존은 그대로 올라간다. 3번의 `www`는 일부러 점을 뺀 꼴이다. 존의 이름이 붙어 `www.flowermarket.example.`이 되어야 하기 때문이다. 4번의 10은 메일 서버의 우선순위이고, 보조 서버가 오는 간격은 SOA의 둘째 숫자인 7,200초다(3절).
:::

::: quiz 예상 실기 서술형 12점
어느 병원 접수처의 PC 몇 대에서만 사이트를 열 때마다 인증서 경고가 뜬다. 경고가 뜨는 PC와 멀쩡한 PC에서 `ipconfig /all`을 쳐서 견준 표다. 이 구역의 DHCP 서버와 게이트웨이는 192.168.70.1이다. 물음에 답하라.

| 칸 | 경고가 뜨는 PC | 멀쩡한 PC |
|---|---|---|
| IPv4 Address | 192.168.70.35 | 192.168.70.22 |
| Default Gateway | 192.168.70.199 | 192.168.70.1 |
| DHCP Server | 192.168.70.199 | 192.168.70.1 |
| DNS Servers | 192.168.10.30 | 192.168.10.30 |

1. 의심되는 공격의 이름과, 그렇게 본 근거가 되는 칸을 쓰라.
2. 이 공격이 통하는 까닭을 DHCP의 동작으로 설명하고, 공격자가 무엇을 할 수 있게 되는지 쓰라.
3. 스위치에서 이 공격을 막는 기능의 이름과, 그 기능이 가짜 서버를 가려내는 방법을 쓰라.

답: 서술

1. 가짜 DHCP 서버(DHCP 스푸핑)다. DHCP Server가 정상 서버인 192.168.70.1이 아니라 192.168.70.199이고, Default Gateway도 같은 주소로 바뀌어 있다.
2. DHCP에는 서버가 진짜인지 확인하는 절차가 없다. 단말은 브로드캐스트로 서버를 찾고 대개 먼저 온 OFFER를 고르므로, 공격자가 진짜 서버보다 먼저 답하면 거짓 설정을 그대로 쓴다. 게이트웨이가 공격자의 PC라서 바깥으로 나가는 통신이 모두 그 PC를 거치고, 공격자는 가운데에서 엿보거나 바꿀 수 있다.
3. DHCP 스누핑이다. DHCP 서버가 있는 쪽 포트만 신뢰 포트로 두고, 나머지 포트에서 들어온 서버의 메시지(OFFER, ACK)를 버린다.

채점 기준(4점씩)

- 1번: 가짜 DHCP 서버나 DHCP 스푸핑이라는 이름과, DHCP Server 칸이 정상 서버와 다르다는 근거를 썼다. 근거가 없으면 2점이다.
- 2번: 서버를 확인하지 않고 먼저 온 제안을 받아들인다는 까닭과, 통신이 공격자를 거쳐 엿보이거나 바뀐다는 결과를 썼다. 하나만 쓰면 2점이다.
- 3번: DHCP 스누핑이라는 이름과, 신뢰 포트가 아닌 곳에서 온 서버의 메시지를 버린다는 방법을 썼다. 이름만 쓰면 2점이다.

DNS 서버는 바뀌지 않았으므로 DNS 스푸핑이라고 쓰면 근거와 맞지 않는다. 공격자는 게이트웨이만 바꿔도 목적을 이룬다(1절).
:::

::: quiz 예상 실기 실무형 16점
어느 박물관이 자기 도메인의 DNS 서버 두 대를 바깥 인터넷에서 점검했다. `ns1`이 1차, `ns2`가 2차 서버다. 둘째 결과는 열여덟 줄 가운데 다섯 줄만 옮겼다. 물음에 답하라.

```text
$ dig @ns1.stonemuseum.example stonemuseum.example axfr
; Transfer failed.

$ dig @ns2.stonemuseum.example stonemuseum.example axfr
stonemuseum.example.            3600  IN  SOA  ns1.stonemuseum.example. admin.stonemuseum.example. 2026121503 7200 1800 1209600 600
www.stonemuseum.example.        3600  IN  A    198.51.100.111
vpn-admin.stonemuseum.example.  3600  IN  A    198.51.100.119
ticket-db.stonemuseum.example.  3600  IN  A    10.30.5.12
backup01.stonemuseum.example.   3600  IN  A    10.30.5.40
```

1. 두 서버의 존 전송이 열려 있는지 저마다 판정하고 근거를 쓰라.
2. 이 결과로 바깥 사람이 알게 된 것 가운데 위험한 것 두 가지를 까닭과 함께 쓰라.
3. 문제가 있는 서버의 `named.conf`에서 존 설정에 넣을 줄을 쓰라. 이 서버에서 존을 베껴 가는 서버는 없다.
4. 존 전송을 막는 것과 별개로, `ticket-db`처럼 안에서만 쓰는 이름을 어떻게 관리해야 하는지 쓰라.

답: 서술

1. `ns1`은 막혀 있다. `Transfer failed.`가 나왔다. `ns2`는 바깥에 열려 있다. 요청 한 번에 SOA부터 레코드의 목록이 그대로 나왔다.
2. `vpn-admin`은 바깥에서 닿는 주소에 관리자가 원격으로 접속하는 서버가 있다는 것을 알려 준다. `ticket-db`와 `backup01`은 내부망의 주소(10.30.5로 시작)와 데이터베이스, 백업 서버의 자리를 알려 주어 안으로 들어온 뒤에 노릴 곳이 드러난다.
3. `allow-transfer { none; };`
4. 바깥에 답하는 존에서 빼고, 안쪽 물음에만 답하는 존에 따로 둔다(스플릿 DNS).

채점 기준(4점씩)

- 1번: 두 서버를 맞게 판정하고 저마다 결과의 근거를 썼다. 한 서버만 맞으면 2점이다.
- 2번: 드러난 이름이나 주소 두 가지와, 그것이 공격에 어떻게 쓰이는지를 썼다. 하나에 2점이다.
- 3번: `ns2`에 `allow-transfer { none; };`을 썼다. `ns1`의 주소를 적었다면 막히기는 하지만 필요 없는 허용이라 2점이다.
- 4번: 내부용 이름을 바깥에 답하는 존과 나눈다고 썼다. 이름을 알아보기 어렵게 바꾼다고만 쓰면 0점이다.

1차 서버만 막고 2차 서버를 잊은 모습이다. 두 서버가 같은 존을 가지고 있으므로 점검도 두 서버에 모두 해야 한다(4절).
:::

## 다음 챕터

[DNS 공격과 방어](/study/infosec-engineer/76-dns-security)에서는 먼저 온 답을 믿는 약점을 공격자가 어떻게 쓰는지 보고, 답에 서명을 붙이는 DNSSEC과 BIND의 보안 설정으로 막는다.
