---
title: "컨테이너 네트워크"
description: "컨테이너가 받는 주소와 그 주소가 통하는 범위, 포트를 여는 -p와 방화벽의 관계, 이름으로 부르는 네트워크, 컨테이너에서 내 노트북을 부르는 법을 실제 출력으로 따라간다."
date: 2026-12-24
tags: [도커, 컨테이너 네트워크, 브리지, 포트 열기, 방화벽]
prev: /study/kubernetes/06-small-safe-images
next: /study/kubernetes/08-volumes
---

# 컨테이너 네트워크

## 면접 질문

::: details Q1. (기본) `docker run -p 8080:80`은 무슨 뜻이고, Dockerfile의 `EXPOSE 80`과는 무엇이 다른가?
도커가 도는 컴퓨터의 8080번으로 온 요청을 컨테이너의 80번으로 넘기라는 뜻이다. 앞이 밖의 번호, 뒤가 컨테이너의 번호다. 앞은 마음대로 고르지만 뒤는 앱이 실제로 듣는 번호여야 한다. `EXPOSE`는 이 앱이 80번을 쓴다고 적어 둔 메모일 뿐 문을 열지 않는다. 그래서 `EXPOSE`만 있고 `-p`가 없으면 밖에서 들어올 수 없다.
:::

::: details Q2. (기본) 컨테이너끼리 부를 때 네트워크를 직접 만들어 쓰는 까닭은 무엇인가?
이름으로 부를 수 있기 때문이다. 컨테이너의 IP 주소는 자리가 난 순서대로 받는 것이라 껐다 켜면 바뀔 수 있다. 직접 만든 네트워크에서는 도커의 DNS가 컨테이너 이름을 지금의 주소로 바꿔 주지만, 처음부터 있는 기본 네트워크에서는 이름이 통하지 않는다. 다른 네트워크에 있는 컨테이너와는 서로 닿지 않으므로 울타리 노릇도 한다.
:::

::: details Q3. (기본) 컨테이너 안의 앱이 `localhost:5432`로 노트북에 띄운 데이터베이스에 접속하지 못한다. 왜 그런가?
컨테이너 안의 `localhost`는 노트북이 아니라 그 컨테이너 자신이기 때문이다. 컨테이너는 네트워크를 따로 나눠 받아서 `127.0.0.1`도 제 것을 가진다. 노트북은 `host.docker.internal`이라는 이름으로 부른다. 리눅스에 깐 도커 엔진에서는 `--add-host=host.docker.internal:host-gateway`를 붙여야 이 이름이 통한다.
:::

::: details Q4. (심화) 서버의 방화벽에서 8080번을 막았는데 `-p 8080:8080`으로 띄운 컨테이너에 밖에서 접속된다. 왜 그런가?
도커가 적어 둔 규칙이 먼저 지나가기 때문이다. 패킷이 들어오면 도커의 규칙이 목적지를 컨테이너의 주소로 바꾼다. 그러면 이 패킷은 서버가 받을 것이 아니라 넘겨줄 것이 되어 `FORWARD`를 지난다. ufw가 막는 규칙을 적는 `INPUT`은 거치지 않는다. `-p 127.0.0.1:8080:8080`으로 자기 자신에게만 열고 앞에 웹 서버를 두거나, 서버 밖의 방화벽에서 막는다.
:::

::: details Q5. (심화) 컨테이너는 떠 있고 `-p`도 붙였는데 접속이 안 된다. 어떻게 좁혀 가는가?
오류의 글자부터 본다. 연결이 거절되면 열린 문이 없는 것이고, 연결됐다가 빈 답으로 끊기면 문 뒤에서 듣는 앱이 없는 것이다. 뒤의 경우는 앱이 컨테이너 안에서 `127.0.0.1`에만 귀를 대고 있거나 `-p`의 뒤 번호가 틀린 때가 많다. 그래도 모르겠으면 컨테이너 안, 같은 네트워크의 다른 컨테이너, 서버, 다른 컴퓨터의 차례로 불러 본다. 처음 실패한 자리의 바로 앞에 까닭이 있다.
:::

::: info 학습 목표
- 컨테이너가 받은 주소가 어디까지 통하는지, 바깥으로는 어떻게 나가는지 설명할 수 있다.
- 누구에게 열지를 정해 `-p`를 적고, 방화벽에서 막아도 열려 있는 까닭을 설명할 수 있다.
- 네트워크를 만들어 컨테이너끼리 이름으로 부르게 할 수 있다.
- 컨테이너 안에서 노트북에 띄운 프로그램을 부를 수 있다.
- 접속 오류의 글자를 보고 어디서 막혔는지 진단할 수 있다.
:::

::: tip 시작하기 전에
[5장](/study/kubernetes/05-dockerfile)에서 구운 `farm-api:1.0`을 쓴다. [3장](/study/kubernetes/03-namespaces-cgroups)의 리눅스 네임스페이스 이야기에서 이어진다.
:::

소라가 노트북에 farm-api를 띄웠다. 로그를 보니 잘 떴다고 한다. 그런데 말을 걸어 보니 아무도 없다는 답이 돌아온다.

```bash
docker run -d --name farm-api farm-api:1.0
docker logs farm-api
curl localhost:8080
```

```text
192e5350b615…

{"time": "11:41:56", "pod": "192e5350b615", "event": "started", "version": "1.0"}

curl: (7) Failed to connect to localhost port 8080 after 0 ms: Couldn't connect to server
```

이제까지 늘 붙이던 `-p`가 빠졌다. 붙이면 되는 것은 알겠는데, 멀쩡히 떠 있는 앱에 왜 닿지 못했을까. 그 까닭을 알아 두면 나중에 접속이 안 될 때 어디를 볼지도 보인다.

## 1. 컨테이너는 저마다 주소가 있다

3장에서 도커는 컨테이너마다 리눅스 네임스페이스를 나눠 준다고 했다. 나누는 것 가운데 하나가 네트워크다. 그래서 컨테이너는 랜카드도, 주소도, 포트 번호도 제 것을 따로 가진다. 떠 있는 farm-api 안에서 물어보자.

```bash
docker exec farm-api ip addr
```

```text
1: lo: <LOOPBACK,UP,LOWER_UP> …
    inet 127.0.0.1/8 scope host lo
…
2: eth0@if916: <BROADCAST,MULTICAST,UP,LOWER_UP,M-DOWN> …
    inet 172.17.0.3/16 brd 172.17.255.255 scope global eth0
…
```

랜카드가 둘이다. `lo`는 자기 자신에게 말을 걸 때 쓰는 것으로, `127.0.0.1`이나 `localhost`라고 부르면 이리로 간다. 바깥과 이어진 것은 `eth0`이고, 주소는 `172.17.0.3`다. 뒤에 붙은 `/16`은 앞의 두 칸까지가 동네 이름이라는 표시여서, `172.17`로 시작하는 주소는 모두 한 동네다. 끝자리는 컴퓨터마다 다르게 나온다.

farm-api가 듣는 8080번은 이 컨테이너의 8080번이다. 방금 `curl`이 두드린 것은 노트북의 8080번이었고, 거기에는 아무도 없었다. 번호만 같은 다른 문이었던 셈이다. 그렇다면 컨테이너의 주소로 부르면 될까. 컨테이너를 하나 더 띄워 그 안에서 불러 본다.

```bash
docker run --rm alpine:3 wget -qO- http://172.17.0.3:8080
```

```text
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "192e5350b615"}
```

답이 왔다. 앱은 처음부터 멀쩡했고, 부른 자리가 틀렸을 뿐이다. 끝의 `pod` 칸에는 답한 컨테이너의 번호가 찍힌다.

### 가상 랜선과 브리지

두 컨테이너는 무엇으로 이어져 있었을까. 도커가 도는 리눅스 쪽에서 보면 그 선이 보인다. `--network host`는 네트워크를 따로 나누지 말고 그 리눅스의 것을 그대로 보여 달라는 옵션이다. 맥과 윈도우에서는 1장에서 본 리눅스 가상 머신의 속이 보인다.

```bash
docker run --rm --network host alpine:3 ip link
```

```text
…
3: docker0: <BROADCAST,MULTICAST,UP,LOWER_UP> …
…
916: vethd548c24@eth0: <BROADCAST,MULTICAST,UP,LOWER_UP> … master docker0 …
…
```

컨테이너 안에서 본 랜카드의 이름이 `eth0@if916`이었다. 그 916번이 여기에 있다. 리눅스는 양 끝이 이어진 가짜 랜선을 만들 수 있고, 이 랜선을 **veth**(virtual Ethernet)라고 부른다. 도커는 컨테이너를 띄울 때마다 한 가닥을 만들어 한쪽 끝을 컨테이너 안에 `eth0`로 넣고, 다른 쪽 끝은 밖에 남긴다.

밖에 남은 끝에는 `master docker0`라고 적혀 있다. `docker0`에 꽂혀 있다는 뜻이다. 사무실에서 랜선 여러 개를 스위치에 꽂으면 컴퓨터끼리 통하는데, 그 스위치를 프로그램으로 만든 것이 **브리지**(bridge)다. `docker0`는 도커가 처음부터 만들어 두는 브리지의 이름이다.

![컨테이너마다 주소가 있고 가상 랜선으로 브리지에 꽂혀 서로 통하며 서버의 랜카드로 나가는 모습](/images/study-kubernetes/07-bridge-light.png)
![컨테이너마다 주소가 있고 가상 랜선으로 브리지에 꽂혀 서로 통하며 서버의 랜카드로 나가는 모습](/images/study-kubernetes/07-bridge-dark.png)

그림의 두 컨테이너는 같은 브리지에 꽂혀 있어서 서로를 주소로 바로 부른다. 바깥으로 나갈 때도 브리지를 지나는데, 여기서 손질이 한 번 더해진다. `172.17.0.3`는 이 리눅스 안에서만 쓰는 주소라, 바깥의 서버는 이리로 답장을 보낼 수 없다. 그래서 나가는 길에 출발지를 서버의 주소로 바꿔 적고, 답장이 오면 누구의 것이었는지 찾아 돌려준다. 집의 공유기도 하는 이 일을 NAT라고 한다. 덕분에 컨테이너는 옵션 하나 없이도 인터넷의 서버를 부를 수 있다.

거꾸로 밖에서 먼저 부를 길은 없다. 다른 컴퓨터는 `172.17.0.3`가 어디에 있는지 모른다. 리눅스에 도커를 깔았다면 그 서버에서만은 이 주소로 불러도 답이 온다. `docker0`가 바로 그 서버 안에 있기 때문이다. 맥에서는 노트북에서 불러도 시간 초과가 난다. `docker0`가 가상 머신 안에 있어서다.

## 2. 밖에서 들어오게 하기

없는 길은 내면 된다. 밖에서 들어올 문을 내는 옵션이 `-p`다. 앞에 밖의 번호를, 뒤에 컨테이너의 번호를 적는다. 둘이 다른 문이라는 것이 보이도록 이 장에서는 일부러 앞을 8000으로 적는다.

```bash
docker rm -f farm-api
docker run -d --name farm-api -p 8000:8080 farm-api:1.0
docker ps --format 'table {{.Names}}\t{{.Ports}}'
curl localhost:8000
```

```text
…
NAMES      PORTS
farm-api   0.0.0.0:8000->8080/tcp, [::]:8000->8080/tcp

{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "065ef1cea851"}
```

화살표의 왼쪽이 밖의 문, 오른쪽이 컨테이너의 문이다. 왼쪽 번호는 비어 있는 것 가운데 마음대로 골라도 되지만 오른쪽은 앱이 실제로 듣는 번호여야 한다. `-p`를 빠뜨렸을 때 이 칸에는 `8080/tcp`라고만 나왔다. Dockerfile의 `EXPOSE 8080`이 남긴 메모다. 이 앱은 8080번을 쓴다고 적어 두었을 뿐 문을 열지는 않는다.

### 누구에게 열 것인가

왼쪽에 적힌 `0.0.0.0`은 이 컴퓨터가 가진 모든 주소라는 뜻이다. 옆의 `[::]`는 같은 말을 IPv6로 적은 것이다. 카페에서 노트북에 이렇게 띄우면 같은 와이파이에 붙은 남도 8000번으로 들어올 수 있다. 혼자 쓸 것이라면 번호 앞에 `127.0.0.1`을 적어 자기 자신에게만 연다.

```bash
docker run -d --name farm-local -p 127.0.0.1:8001:8080 farm-api:1.0
docker ps --format 'table {{.Names}}\t{{.Ports}}'
```

```text
…
NAMES        PORTS
farm-local   127.0.0.1:8001->8080/tcp
farm-api     0.0.0.0:8000->8080/tcp, [::]:8000->8080/tcp
```

그 컴퓨터에서 `localhost`로 부르면 둘 다 답한다. 갈리는 것은 밖에서 부를 때다. 실습에서는 다른 컴퓨터 대신 다른 네트워크에 둔 컨테이너에서, 도커가 도는 서버의 주소 `192.168.5.3`으로 불러 보았다. 직접 해 보려면 같은 와이파이에 붙은 다른 컴퓨터에서, 이 주소 자리에 노트북의 주소를 넣어 친다.

```bash
curl http://192.168.5.3:8000
curl http://192.168.5.3:8001
```

```text
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "065ef1cea851"}

curl: (7) Failed to connect to 192.168.5.3:8001 after 0 ms: Could not connect to server
```

8001번은 밖에서 보면 없는 문이다. 번호만 적으면 모두에게 열리고 좁히려면 따로 적어야 하니, 버릇을 거꾸로 들이는 편이 낫다. `127.0.0.1`을 먼저 적고, 남이 들어와야 할 때만 뗀다. 다만 28보다 오래된 도커에서는 이렇게 묶어도 같은 스위치에 붙은 컴퓨터가 [들어올 수 있었다](https://docs.docker.com/engine/network/port-publishing/). 그런 서버라면 도커부터 올린다.

### 방화벽에서 막았는데 열려 있다

소라가 서버에도 farm-api를 `-p 8000:8080`으로 띄웠다. 아직 손님에게 보일 것이 아니라서 방화벽에서 8000번을 막아 두었다. 우분투라면 `sudo ufw deny 8000`이다. 그런데 집에 와서 불러 보니 답이 온다.

막는 규칙이 틀린 것이 아니다. 도커도 서버에 규칙을 적어 두는데, 그것을 읽어 보면 까닭이 나온다. 이 명령은 리눅스 서버에서 친다.

```bash
sudo iptables -t nat -S DOCKER
```

```text
…
-A DOCKER ! -i docker0 -p tcp -m tcp --dport 8000 -j DNAT --to-destination 172.17.0.3:8080
-A DOCKER -d 127.0.0.1/32 ! -i docker0 -p tcp -m tcp --dport 8001 -j DNAT --to-destination 172.17.0.4:8080
```

`iptables`는 서버를 드나드는 패킷(네트워크로 오가는 데이터의 조각)을 하나하나 대어 보는 규칙의 목록이다. 첫 규칙은 8000번으로 온 것이 있으면 목적지를 `172.17.0.3:8080`으로 바꿔 적으라고(`DNAT`) 한다. 밖에서 온 요청에 `-p 8000:8080`이 하는 일은 이 한 줄에 다 있다. 둘째 규칙에는 `-d 127.0.0.1/32`가 더 있어서, 자기 자신에게 온 것만 바꾼다.

방화벽을 지나치는 까닭은 이 규칙을 대어 보는 때에 있다. 리눅스는 패킷을 받으면 도커의 이 규칙부터 대어 보고, 그다음에 목적지를 보고 둘로 나눈다. 자기가 받을 것은 `INPUT`이라는 규칙 묶음을 지나고, 남에게 넘겨줄 것은 `FORWARD`를 지난다. ufw가 막는 규칙을 적는 곳은 `INPUT`이다.

![8000번으로 온 패킷은 목적지가 바뀌어 FORWARD로 가고 나머지는 막는 규칙이 있는 INPUT으로 가는 갈림길](/images/study-kubernetes/07-two-doors-light.png)
![8000번으로 온 패킷은 목적지가 바뀌어 FORWARD로 가고 나머지는 막는 규칙이 있는 INPUT으로 가는 갈림길](/images/study-kubernetes/07-two-doors-dark.png)

8000번으로 온 패킷은 목적지가 이미 컨테이너로 바뀌었으니 넘겨줄 것이 되어 위쪽 길로 간다. 아래쪽 길에 적어 둔 `ufw deny 8000`은 읽히지도 않는다. 아래쪽에 적힌 22번과 9000번은 컨테이너가 아니라 서버에서 바로 도는 프로그램의 포트를 예로 든 것이다. 도커의 공식 문서도 ufw와 도커는 [서로 맞지 않는 방식으로 규칙을 쓴다](https://docs.docker.com/engine/network/packet-filtering-firewalls/#docker-and-ufw)고 밝혀 둔다.

그러면 어떻게 막을까. 가장 쉬운 것은 처음부터 열지 않는 것이다. `-p 127.0.0.1:8000:8080`으로 띄우고, 손님의 요청은 앞에 세운 웹 서버 하나만 받게 한다. 9장에서 farm-web이 그 자리에 선다. 클라우드의 보안 그룹처럼 서버 밖에 있는 방화벽도 듣는다. 패킷이 도커의 규칙에 닿기 전에 버려지기 때문이다. 문은 열어 두되 들어올 사람을 가려야 한다면, 도커가 사람 몫으로 비워 둔 [`DOCKER-USER`](https://docs.docker.com/engine/network/firewall-iptables/)라는 묶음에 규칙을 적는다. `FORWARD`에서 가장 먼저 읽히는 자리다.

## 3. 이름으로 부르기

밖에서 들어오는 길은 났다. 이번에는 컨테이너끼리 부르는 길이다. 9장에서 화면을 맡을 farm-web이 생기면 farm-api를 불러야 한다. 1절처럼 주소로 부를 수도 있지만, 주소를 외워 두는 것보다는 이름이 낫다.

```bash
docker run --rm alpine:3 wget -qO- http://farm-api:8080
```

```text
wget: bad address 'farm-api:8080'
```

`bad address`는 이 이름이 어느 주소인지 알아내지 못했다는 말이다. 네트워크를 따로 말하지 않고 띄운 컨테이너는 모두 `docker0`에 꽂히는데, 도커가 처음부터 만들어 둔 이 기본 네트워크에서는 이름이 통하지 않는다. 네트워크를 하나 만들어 그리로 옮기면 달라진다.

```bash
docker network create farm
docker rm -f farm-api
docker run -d --name farm-api --network farm -p 8000:8080 farm-api:1.0
docker run --rm --network farm alpine:3 wget -qO- http://farm-api:8080
```

```text
…
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "bd1c7ba7d9a5"}
```

이름으로 불렀더니 답이 왔다. 누가 이름을 풀어 주었는지는 컨테이너 안의 파일 한 줄에 적혀 있다.

```bash
docker run --rm --network farm alpine:3 grep nameserver /etc/resolv.conf
```

```text
nameserver 127.0.0.11
```

이름의 주소를 물을 곳이 `127.0.0.11`이다. 직접 만든 네트워크에 든 컨테이너에는 도커가 작은 DNS를 하나씩 넣어 준다. 이웃 컨테이너의 이름을 물으면 지금의 주소를 답하고, 모르는 이름은 바깥의 DNS에 대신 물어다 준다. 기본 네트워크에는 이것이 없다. 도커의 공식 문서가 네트워크를 [직접 만들어 쓰라고](https://docs.docker.com/engine/network/drivers/bridge/#differences-between-user-defined-bridges-and-the-default-bridge) 권하는 첫째 까닭이다.

### 주소는 바뀐다

이름이 외우기 쉬워서만은 아니다. 컨테이너의 주소는 자리가 난 순서대로 나눠 주는 것이라, 껐다 켜는 사이에 다른 컨테이너가 끼어들면 바뀐다. farm-api를 끄고, 그 틈에 `box`라는 컨테이너를 하나 띄운 다음 다시 켜 본다.

```bash
docker inspect -f '{{.NetworkSettings.Networks.farm.IPAddress}}' farm-api
docker stop farm-api
docker run -d --name box --network farm alpine:3 sleep 600
docker start farm-api
docker inspect -f '{{.NetworkSettings.Networks.farm.IPAddress}}' farm-api
docker run --rm --network farm alpine:3 wget -qO- http://farm-api:8080
```

```text
172.21.0.2
…
172.21.0.3

{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "bd1c7ba7d9a5"}
```

비어 있던 `172.21.0.2`를 `box`가 가져갔고 farm-api는 `172.21.0.3`이 되었다. 앞의 주소를 설정 파일에 적어 두었다면 엉뚱한 컨테이너를 불렀을 것이다. 이름으로 부른 쪽은 고칠 것이 없다.

### 이웃끼리는 안쪽 번호로

이름으로 부를 때 자주 틀리는 것이 번호다. 노트북에서는 8000번으로 불렀으니 이웃 컨테이너에서도 그럴 것 같지만, 해 보면 거절당한다.

```bash
docker run --rm --network farm alpine:3 wget -qO- http://farm-api:8000
```

```text
wget: can't connect to remote host (172.21.0.3): Connection refused
```

`-p`가 낸 8000번 문은 도커가 도는 컴퓨터에 있지 farm-api에 있지 않다. 이웃은 컨테이너의 주소로 바로 가므로 앱이 듣는 번호 그대로 `farm-api:8080`을 부른다. 뒤집어 보면, 이웃만 부르는 컨테이너에는 `-p`가 필요 없다는 말이다. 다음 장에서 띄울 데이터베이스가 그렇다. 문을 내지 않으면 2절의 방화벽 걱정도 함께 없어진다.

네트워크는 울타리이기도 하다. 다른 네트워크에 든 컨테이너는 주소를 알아도 닿지 못한다. 기본 네트워크에 띄운 컨테이너에서 `172.21.0.3`을 불러 보니 시간 초과가 났다. 그래서 부를 일이 있는 것끼리만 같은 네트워크에 두면, 하나가 뚫려도 옆으로 번지기 어렵다. 두 네트워크에 모두 닿아야 하는 컨테이너는 `docker network connect`로 양쪽에 함께 넣는다.

이름이 통하는 것은 한 도커 안에서만이다. 서버가 여러 대가 되면 옆 서버의 컨테이너는 이 이름으로 부를 수 없다. 그 일은 11장에서 문제가 되고, 쿠버네티스가 푸는 방법은 [32장](/study/kubernetes/32-service)과 [35장](/study/kubernetes/35-cluster-dns)에 있다.

## 4. 컨테이너에서 내 노트북 부르기

개발자가 날씨를 보고 할 일을 권하는 기능을 만들고 있다. 날씨를 알려 주는 시험용 서버는 컨테이너가 아니라 노트북에 그냥 띄워 두었다. 빈 폴더를 하나 만들고 따라 해 보자.

```bash
echo '{"weather": "맑음", "temp": 21}' > weather.json
python3 -m http.server 9000 --bind 127.0.0.1
```

이 창은 그대로 두고 새 창에서 부른다. 한 번은 노트북에서, 한 번은 farm-api 안에서 같은 주소로 부른다.

```bash
curl localhost:9000/weather.json
docker exec farm-api wget -qO- http://localhost:9000/weather.json
```

```text
{"weather": "맑음", "temp": 21}

wget: can't connect to remote host: Connection refused
```

주소는 글자 하나 다르지 않은데 컨테이너에서만 거절당했다. 1절에서 본 `lo`를 떠올리면 까닭이 보인다. 랜카드를 저마다 가졌으니 `localhost`도 저마다 있다. 컨테이너 안에서 부른 `localhost`는 노트북이 아니라 그 컨테이너 자신이고, farm-api 안의 9000번에는 아무도 없다.

![컨테이너 안에서 localhost를 부르면 자신에게 돌아오고 host.docker.internal을 부르면 노트북의 서버에 닿는 모습](/images/study-kubernetes/07-localhost-light.png)
![컨테이너 안에서 localhost를 부르면 자신에게 돌아오고 host.docker.internal을 부르면 노트북의 서버에 닿는 모습](/images/study-kubernetes/07-localhost-dark.png)

노트북을 가리키는 이름은 따로 있다. `host.docker.internal`이다.

```bash
docker exec farm-api wget -qO- http://host.docker.internal:9000/weather.json
```

```text
{"weather": "맑음", "temp": 21}
```

Docker Desktop과 Colima에서는 이 이름이 처음부터 통한다. 리눅스에 깐 도커 엔진에서는 컨테이너를 띄울 때 `--add-host=host.docker.internal:host-gateway`를 붙여 알려 줘야 한다.

리눅스에서는 하나가 더 걸린다. `host-gateway`는 컨테이너가 어느 네트워크에 있든 [기본 브리지의 주소](https://docs.docker.com/reference/cli/dockerd/#configure-host-gateway-ip), 곧 `docker0`의 `172.17.0.1`로 풀린다. 컨테이너의 요청은 이리로 들어오는데, 위의 시험용 서버는 `127.0.0.1`에만 열려 있다. 그래서 이름은 풀리는데도 `Connection refused`가 난다. 이때는 서버 쪽을 `--bind 172.17.0.1`로 띄워 컨테이너가 두드리는 문을 열어 준다.

상대가 스스로 주소를 알려 주는 프로그램이면 이름만 바꿔서는 모자랄 때도 있다. 카프카가 그런 예인데, [도커에서 카프카 접근하기](/posts/kafka/2025-01-18-kafkadocker)에 따로 적어 두었다.

### 네트워크를 나누지 않거나, 주지 않거나

1절에서 잠깐 쓴 `--network host`로 앱을 띄울 수도 있다. 서버의 네트워크를 그대로 쓰니 `localhost`가 서버를 가리키고, 앱이 여는 포트가 곧 서버의 포트가 된다. `-p`를 함께 적으면 이런 경고가 나오고 무시된다.

```text
WARNING: Published ports are discarded when using host network mode
```

편해 보여도 앱마다 따로 있던 문이 하나로 합쳐진다. 같은 번호를 쓰는 앱을 둘 띄울 수 없고, 서버의 다른 프로그램이 자기 자신에게만 열어 둔 문까지 컨테이너에서 두드릴 수 있다. Docker Desktop에서 앱을 이렇게 쓰려면 [설정에서 먼저 켜야](https://docs.docker.com/engine/network/drivers/host/#docker-desktop) 한다. 거꾸로 `--network none`은 `lo`만 남긴다. 받은 파일을 다른 꼴로 바꾸는 일처럼 바깥과 이야기할 까닭이 없는 컨테이너에 쓴다.

앱을 돌릴 때 고를 것은 거의 언제나 직접 만든 네트워크이고, 나머지는 쓰임이 좁다.

| 네트워크 | 이웃을 이름으로 | 쓰는 때 |
|---|---|---|
| 기본(`docker0`) | 부를 수 없다 | 하나만 잠깐 띄워 볼 때 |
| 직접 만든 것 | 부를 수 있다 | 앱 여럿을 함께 돌릴 때 |
| `host` | 나누지 않는다 | 서버의 네트워크를 볼 때 |
| `none` | 이웃이 없다 | 바깥과 끊고 일만 시킬 때 |

## 5. 접속이 안 될 때

개발자가 파일을 보여 주는 작은 서버를 컨테이너로 띄웠다. 이번에는 `-p`도 잊지 않았다.

```bash
docker run -d --name farm-dev -p 8002:8080 farm-api:1.0 python -m http.server 8080 --bind 127.0.0.1
curl localhost:8002
```

```text
…
curl: (52) Empty reply from server
```

이 장의 처음에 본 `Couldn't connect`와 글자가 다르다. 연결은 됐는데 아무 답 없이 끊겼다는 말이다. 도커가 리눅스에서 바로 도는 서버라면 `(56) Recv failure: Connection reset by peer`라고 나온다. 어느 쪽이든 문은 열려 있고 그 뒤가 비어 있다는 뜻이다. 뒤가 비었는데도 연결이 된 것은 받아 준 쪽이 따로 있어서다. 도커가 도는 컴퓨터에서 `localhost`로 부르면 2절의 규칙이 아니라, 도커가 문마다 띄워 둔 [작은 중계 프로그램](https://docs.docker.com/reference/cli/dockerd/)(`docker-proxy`)이 받는다. 이 프로그램은 받은 것을 컨테이너에 이어 주려다가, 듣는 앱이 없으면 그대로 끊는다.

farm-dev는 떠 있는데 왜 듣는 앱이 없다고 할까. 컨테이너 안에서 앱이 어디에 귀를 대고 있는지, 잘 되는 farm-api와 견주어 본다.

```bash
docker exec farm-dev netstat -tln
docker exec farm-api netstat -tln
```

```text
Proto Recv-Q Send-Q Local Address           Foreign Address         State
tcp        0      0 127.0.0.1:8080          0.0.0.0:*               LISTEN

Proto Recv-Q Send-Q Local Address           Foreign Address         State
tcp        0      0 0.0.0.0:8080            0.0.0.0:*               LISTEN
…
```

볼 곳은 `Local Address`다. farm-dev는 `127.0.0.1`에만 귀를 대고 있다. `-p`로 들어온 요청은 컨테이너의 `eth0`로 오는데, 이 서버는 `lo`로 온 것만 받는다. 노트북에 바로 띄울 때는 남이 못 들어오게 하는 좋은 버릇이지만, 컨테이너 안에서는 아무도 못 들어오는 설정이 된다. 개발용 서버에는 [Flask](https://flask.palletsprojects.com/en/stable/quickstart/)처럼 따로 말하지 않으면 `127.0.0.1`에만 여는 것이 많다.

고치는 법은 앱이 `0.0.0.0`에 귀를 대게 하는 것이다. 그러면 위험해지지 않을까 싶지만, 여기서 `0.0.0.0`은 그 컨테이너가 가진 주소 모두를 가리킬 뿐이다. 바깥에 얼마나 열지는 2절에서 본 대로 `-p`의 앞쪽에서 정한다.

### 글자를 보면 막힌 곳이 보인다

방금처럼 오류의 글자는 요청이 어디까지 갔는지를 알려 준다.

| 보이는 글자 | 막힌 곳 | 먼저 볼 것 |
|---|---|---|
| `Couldn't connect`, `refused` | 열린 문이 없다 | `docker ps -a` |
| `Empty reply`, `reset by peer` | 문 뒤에 앱이 없다 | 컨테이너의 `netstat -tln` |
| `bad address` | 이름을 풀지 못했다 | 두 컨테이너의 네트워크 |
| `timed out` | 가는 길에서 사라졌다 | 부른 주소, 서버 밖 방화벽 |

첫 줄은 `-p`를 빠뜨렸거나 컨테이너가 벌써 꺼진 경우다. 둘째 줄에는 farm-dev 말고도 `-p`의 뒤 번호를 잘못 적은 경우가 있다. 8080번을 듣는 앱을 `-p 8003:80`으로 띄워도 똑같은 글자가 나온다. 이름을 풀지 못한 셋째 줄은 한쪽이 기본 네트워크에 있거나 둘이 다른 네트워크에 있는 것이다. 넷째 줄은 맥에서 컨테이너의 주소를 바로 부른 때처럼 닿을 수 없는 주소를 불렀거나, 보안 그룹 같은 서버 밖의 방화벽이 버린 것이다.

이 표는 서버 안에서 `localhost`로 부른 것을 기준으로 한다. 다른 컴퓨터에서 부르면 중계 프로그램 없이 규칙을 따라 컨테이너까지 바로 가므로, 둘째 줄의 고장도 `refused`로 보여 첫 줄과 구별되지 않는다. 그래서 까닭을 모를 때는 안에서 시작해 밖으로 한 걸음씩 나오며 불러 본다.

1. `docker logs`로 앱이 떴는지 본다.
2. 컨테이너 안에서 `127.0.0.1`로 부른다.
3. 같은 네트워크에 띄운 다른 컨테이너에서 이름으로 부른다.
4. 도커가 도는 서버에서 `localhost`로 부른다.
5. 다른 컴퓨터에서 서버의 주소로 부른다.

처음 실패한 걸음이 까닭을 가리킨다. 둘째는 되고 셋째가 안 되면 앱이 `127.0.0.1`에만 열려 있거나 네트워크가 다른 것이다. 셋째는 되고 넷째가 안 되면 `-p`를 보고, 다섯째만 안 되면 묶은 주소와 방화벽을 본다.

이미지를 작게 만들다 보면 앱 이미지에 `wget`도 `netstat`도 없을 때가 있다. 그럴 때는 도구가 든 컨테이너를 같은 네트워크 속에 함께 앉힌다.

```bash
docker run --rm --network container:farm-api alpine:3 wget -qO- http://127.0.0.1:8080
```

```text
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "bd1c7ba7d9a5"}
```

3장에서 `side`를 띄울 때 쓴 옵션이다. 네트워크를 새로 나누지 않고 farm-api의 것을 함께 쓰므로, 다른 컨테이너인데도 `127.0.0.1`로 farm-api가 답한다. 컨테이너 여럿이 주소 하나를 나눠 쓰는 이 방법은 [17장](/study/kubernetes/17-pod)에서 파드의 원리로 다시 만난다.

::: warning 띄울 때부터 막히는 경우
앞 번호를 이미 누가 쓰고 있으면 `docker run`이 `Bind for :::8000 failed: port is already allocated` 같은 오류를 낸다. `docker ps`의 `PORTS`에서 그 번호를 쓰는 컨테이너를 찾아 끄거나 앞 번호를 바꾼다. 이때 실패한 컨테이너도 `Created` 상태로 남는다. 같은 이름으로 다시 띄우려면 `docker rm`으로 먼저 지운다.
:::

다 보았으면 날씨 서버를 `Ctrl+C`로 끄고 컨테이너를 치운다. `farm` 네트워크는 다음 장에서 이어 쓰니 남겨 둔다.

```bash
docker rm -f farm-api farm-local farm-dev box
```

::: tip 핵심 정리
- 컨테이너는 저마다 랜카드와 주소와 포트를 가진다. 그 주소는 도커가 도는 리눅스 안에서만 통하고, 바깥으로 나갈 때는 서버의 주소로 바뀐다.
- `-p 앞:뒤`에서 앞은 밖의 번호, 뒤는 앱이 듣는 번호다. 주소를 적지 않으면 모두에게 열리므로 `127.0.0.1`을 먼저 적는 버릇을 들인다.
- 도커가 연 포트는 ufw의 막는 규칙보다 먼저 지나간다. 처음부터 좁게 열거나 서버 밖의 방화벽에서 막는다.
- 컨테이너끼리는 직접 만든 네트워크에서 이름으로 부르고, 번호는 앱이 듣는 안쪽 번호를 쓴다.
- 컨테이너 안의 `localhost`는 그 컨테이너 자신이다. 노트북은 `host.docker.internal`로 부르고, 컨테이너에 넣을 앱은 `0.0.0.0`에 귀를 대게 한다.
:::

## 문제로 확인하기

::: quiz 확인
두 컨테이너가 모두 `farm` 네트워크에 떠 있다. farm-web의 설정에 farm-api의 주소를 적으려고 한다. 무엇을 적어야 하는가?

```text
NAMES      PORTS
farm-web   0.0.0.0:80->80/tcp
farm-api   127.0.0.1:9090->8080/tcp
```

1. `http://localhost:9090`
2. `http://localhost:8080`
3. `http://farm-api:8080`
4. `http://farm-api:9090`

답: 3

같은 네트워크에 있으니 이름으로 부르고, 번호는 앱이 듣는 안쪽 번호를 쓴다. 화살표 왼쪽의 9090은 서버에서 들어올 때만 쓰는 문이라 이웃에게는 없는 번호다. `farm-api:9090`을 부르면 연결이 거절된다.

`localhost`는 farm-web 컨테이너 자신을 가리킨다. 서버에서 `curl localhost:9090`이 잘 된다고 그 주소를 그대로 옮겨 적으면 farm-web은 자기 안의 9090번을 두드린다.
:::

::: quiz 확인
통계 앱을 `docker run -d --name report -p 8090:80 report:1.0`으로 띄웠다. `docker logs report`와 `curl localhost:8090`의 출력이 이렇다. `-p`에 적은 `8090:80`을 무엇으로 고쳐야 하는가?

```text
listening on 0.0.0.0:3000

curl: (52) Empty reply from server
```

답: 8090:3000 | -p 8090:3000

로그를 보면 앱은 3000번에서 듣고 있다. 도커는 `-p`의 뒤 번호로 요청을 넘기는데 그 번호가 80이라, 문은 열렸지만 뒤에 아무도 없다. 뒤 번호를 앱이 듣는 번호에 맞춘다.

앱은 `0.0.0.0`에 귀를 대고 있으니 그쪽은 고칠 것이 없다. `127.0.0.1:3000`이었다면 번호를 맞춰도 같은 오류가 났을 것이다.
:::

::: quiz 확인
우분투 서버에서 관리자용 화면을 `docker run -d -p 9000:9000 admin:1.0`으로 띄우고 `sudo ufw deny 9000`을 쳤다. 서버 안의 웹 서버만 이 화면을 부르면 되는데, 다른 컴퓨터에서도 9000번이 열린다. 무엇을 하면 되는가?

1. `-p 127.0.0.1:9000:9000`으로 다시 띄운다
2. Dockerfile에서 `EXPOSE 9000`을 지우고 다시 굽는다
3. 관리자용 화면이 컨테이너 안에서 `127.0.0.1`에만 귀를 대게 한다
4. ufw의 규칙을 한 번 더 적고 서버를 다시 켠다

답: 1

도커의 규칙이 패킷의 목적지를 먼저 컨테이너로 바꾸므로, ufw가 `INPUT`에 적은 규칙은 읽히지 않는다. 몇 번을 다시 적어도 같다. 문을 서버 자신에게만 내면 서버 안의 웹 서버는 그대로 부를 수 있고 밖에서는 없는 문이 된다.

`EXPOSE`는 메모일 뿐이라 지워도 `-p`가 낸 문은 그대로다. 앱을 컨테이너 안의 `127.0.0.1`에 묶으면 밖에서만이 아니라 서버 안의 웹 서버도 부를 수 없게 된다.
:::

## 다음 챕터

[데이터 남기기: 볼륨](/study/kubernetes/08-volumes)에서는 `farm` 네트워크에 데이터베이스를 띄운다. 컨테이너를 지웠더니 함께 사라진 작업 기록을 찾아, 컨테이너보다 오래 남는 자리로 옮긴다.
