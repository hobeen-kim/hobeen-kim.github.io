---
title: "kube-proxy: 가짜 주소의 비밀"
description: "서비스의 주소를 가진 장비는 어디에도 없다. 노드의 iptables 규칙을 한 줄씩 따라가며 목적지가 바뀌는 자리를 찾고, 늘린 파드가 노는 까닭과 nftables, IPVS, eBPF의 지금을 본다."
date: 2026-12-24
tags: [쿠버네티스, kube-proxy, iptables, nftables, conntrack, 서비스]
prev: /study/kubernetes/33-nodeport-loadbalancer
next: /study/kubernetes/35-cluster-dns
---

# kube-proxy: 가짜 주소의 비밀

## 면접 질문

::: details Q1. (기본) 서비스의 ClusterIP는 어디에 있는 주소이고, kube-proxy는 무슨 일을 하는가?
어느 장비에도 붙어 있지 않은 주소다. 노드마다 "이 주소의 이 포트로 가는 패킷은 목적지를 파드의 주소로 바꾸라"는 규칙이 있을 뿐이다. kube-proxy는 API 서버에서 서비스와 그 뒤의 파드 목록을 지켜보다가 이 규칙을 적고 고친다. 패킷을 실제로 바꾸고 나르는 것은 리눅스 커널이라서, 요청이 kube-proxy를 지나가지는 않는다.
:::

::: details Q2. (기본) 서비스는 뒤의 파드 가운데 하나를 언제, 어떻게 고르는가?
연결을 맺는 첫 패킷에서 한 번 고른다. 기본인 iptables 방식은 확률이 적힌 규칙을 차례로 대어 보며 무작위로 고르고, 파드가 얼마나 바쁜지는 보지 않는다. 고른 결과는 커널이 연결마다 적어 두므로 같은 연결의 나머지 패킷은 모두 그 파드로 간다. 요청마다 고르는 것도, 돌아가며 고르는 것도 아니다.
:::

::: details Q3. (심화) gRPC 서버의 파드를 늘렸는데 새 파드에 요청이 가지 않는다. 왜 그런가?
gRPC는 연결 하나를 오래 이어 쓰며 그 위로 여러 요청을 보내는데, 서비스는 연결을 맺을 때만 파드를 고르기 때문이다. 이미 맺은 연결은 새 파드가 생겨도 옮겨 가지 않는다. 서버가 연결을 일정한 시간마다 끊게 하면 다시 맺을 때 새로 고른다. 헤드리스 서비스로 파드의 주소를 모두 받아 부르는 쪽이 나눠 보내거나, 요청을 읽을 줄 아는 프록시를 앞에 두는 방법도 있다.
:::

::: details Q4. (심화) kube-proxy의 iptables, nftables, IPVS 방식은 지금 어떤 자리에 있는가?
iptables가 아직 기본이다. 규칙의 줄을 차례로 대어 보므로 서비스가 아주 많아지면 느려진다. nftables는 서비스를 표에서 한 번에 찾아 이 문제가 없고, 1.33에서 정식이 되어 1.40부터 기본이 된다. IPVS는 한때 큰 클러스터에 권하던 방식이지만 서비스의 기능을 다 갖추지 못해 1.35에서 폐기가 예고됐다. 1.40에서 기본으로 꺼지고 1.43에서 사라지니, 쓰고 있다면 nftables로 옮긴다.
:::

::: details Q5. (심화) 서비스를 불렀을 때 바로 거절되는 것과 시간 초과가 나는 것은 무엇이 다른가?
거절은 누군가 답을 한 것이고, 시간 초과는 패킷이 사라진 것이다. 뒤에 준비된 파드가 없으면 노드의 규칙이 거절하고, 파드가 그 포트를 듣지 않으면 파드가 거절한다. iptables 방식에서 서비스에 없는 포트를 부르면 걸리는 규칙이 없어 패킷이 밖으로 나가 사라진다. 방금 사라진 파드의 주소로 간 연결과 네트워크 폴리시에 막힌 연결도 시간 초과가 난다.
:::

::: info 학습 목표
- 서비스의 주소로 보낸 패킷의 목적지가 어디에서 어떻게 바뀌는지 설명할 수 있다.
- 노드의 규칙에서 서비스 하나를 찾아, 어느 파드로 얼마의 확률로 가는지 읽을 수 있다.
- 늘린 파드에 요청이 가지 않는 까닭을 진단하고 고칠 방법을 고를 수 있다.
- iptables, nftables, IPVS, eBPF 방식의 차이와 지금의 상태를 비교할 수 있다.
- 거절과 시간 초과를 보고 어디가 잘못됐는지 좁힐 수 있다.
:::

::: tip 시작하기 전에
[31장](/study/kubernetes/31-pod-network)의 라우팅 표와 [32장](/study/kubernetes/32-service)의 서비스를 알고 있어야 한다. farm-api 셋과 farm-web 둘이 떠 있으면 된다. 4절의 nftables 출력은 이 클러스터가 아니라, 같은 클러스터를 보게 해 따로 띄운 kube-proxy에서 얻었다. eBPF를 쓰는 Cilium은 깔아 보지 않고 공식 문서를 따랐다.
:::

[21장](/study/kubernetes/21-configmap-secret)에서 farm-web의 nginx는 `farm-api:8080`을 부르다가 시간 초과가 났다. farm-api 서비스는 80번만 열어 두었으니 번호가 틀린 것은 맞다. 소라가 걸린 것은 실패한 모습이다. 7장에서 컨테이너의 없는 포트를 두드렸을 때는 곧바로 `Connection refused`가 나왔다. 아무도 없으면 없다고 답이 오는 법인데, 이번에는 아무 말도 없이 시간만 흘렀다.

없는 문을 두드렸는데 없다는 답조차 없다면, 그 주소에는 대체 누가 있는 것일까. [12장](/study/kubernetes/12-first-deploy)에서는 서비스가 떠 있는 프로그램이 아니라 노드마다 깔린 규칙이라고만 하고 넘어갔다. 이제 그 규칙을 열어 볼 때다.

## 1. 그 주소를 가진 장비는 없다

31장에서 쓴 `box`를 다시 띄우고, 21장에서 본 실패부터 되살려 본다. 없는 번호를 한 번은 서비스에, 한 번은 farm-api 파드 하나에 대고 부른다. 파드의 주소는 `kubectl get pods -o wide`에 나온 것이고, `-T 5`는 5초까지만 기다리라는 옵션이다.

```bash
kubectl run box --image=busybox:1.37 -- sleep 7200
kubectl wait --for=condition=Ready pod/box
kubectl exec box -- wget -T 5 -O- http://farm-api:8080
kubectl exec box -- wget -T 5 -O- http://10.244.2.39:80
```

```text
…
Connecting to farm-api:8080 (10.96.116.227:8080)
wget: download timed out
…

Connecting to 10.244.2.39:80 (10.244.2.39:80)
wget: can't connect to remote host (10.244.2.39): Connection refused
…
```

파드는 거절했고 서비스는 말이 없다. 파드의 주소에는 답할 컴퓨터가 있다. 80번을 듣는 프로그램이 없다는 것을 그 컴퓨터의 커널이 알고 거절해 준다. 그러면 `10.96.116.227`은 누구의 주소일까. 클러스터의 노드 셋이 가진 주소를 모두 뒤져 본다.

```bash
for n in saessak-control-plane saessak-worker saessak-worker2; do
  docker exec $n ip addr | grep -c 10.96.116.227
done
```

```text
0
0
0
```

한 줄도 없다. 파드의 주소도 노드의 주소도 아니다. 아무도 갖고 있지 않은 주소인데, 80번으로 부르면 멀쩡히 답이 온다.

이 주소는 규칙 속에만 있다. 노드의 커널에는 "`10.96.116.227`의 80번으로 가는 패킷이 있으면 목적지를 farm-api 파드의 주소로 바꾸라"는 규칙이 적혀 있다. 80번으로 부르면 이 규칙에 걸려 진짜 파드로 간다. 8080번으로 부르면 걸리는 규칙이 없다. 그 패킷은 31장에서 본 라우팅 표를 따라가다가, 맞는 줄이 없으니 `default`를 타고 노드 밖으로 나가 사라진다. 거절해 줄 이조차 없어서 시간 초과가 난 것이다. 32장에서 ClusterIP라고 부른 주소의 정체가 이것이다. 규칙에만 적혀 있는 가짜 주소다.

::: warning ping으로 확인하지 않는다
서비스가 살아 있는지 보려고 주소에 `ping`을 보내는 것은 아무것도 알려 주지 않는다. 규칙은 80번으로 가는 TCP에만 걸려 있어 핑은 규칙을 비켜 간다. 밖으로 나간 핑에 엉뚱한 장비가 답하는 네트워크도 있어서, 답이 와도 믿을 수 없다. 서비스가 여는 포트로 요청을 보내 확인한다.
:::

## 2. 규칙을 따라가 보기

규칙은 노드에서 읽는다. 7장에서 도커의 규칙을 보여 준 iptables가 여기서도 쓰인다. `box`가 떠 있는 노드에 들어가 farm-api의 것만 찾는다. 노드의 이름은 `kubectl get pod box -o wide`에 나온 것을 쓴다. 읽기 쉽게 줄의 순서를 바꾸고 주석을 뺐다. 출발지까지 바꿔야 할 때 표시를 다는 `KUBE-MARK-MASQ` 줄도 덜어 냈다.

```bash
docker exec saessak-worker2 iptables-save -t nat | grep farm/farm-api
```

```text
-A KUBE-SERVICES -d 10.96.116.227/32 -p tcp … --dport 80 -j KUBE-SVC-2MNXBL43C6LAH5H5

-A KUBE-SVC-2MNXBL43C6LAH5H5 … --mode random --probability 0.33333333349 -j KUBE-SEP-HGTM3IX445AISKSU
-A KUBE-SVC-2MNXBL43C6LAH5H5 … --mode random --probability 0.50000000000 -j KUBE-SEP-LRSDPWRM4QKDI7LE
-A KUBE-SVC-2MNXBL43C6LAH5H5 … -j KUBE-SEP-DXZPQKHESANQT22C

-A KUBE-SEP-HGTM3IX445AISKSU -p tcp … -j DNAT --to-destination 10.244.1.63:8080
-A KUBE-SEP-LRSDPWRM4QKDI7LE -p tcp … -j DNAT --to-destination 10.244.1.68:8080
-A KUBE-SEP-DXZPQKHESANQT22C -p tcp … -j DNAT --to-destination 10.244.2.39:8080
```

길어 보이지만 꼴은 하나다. `-A` 뒤가 이 줄이 든 묶음의 이름이고, 가운데가 조건, `-j` 뒤가 맞았을 때 할 일이다. 세 걸음으로 읽는다.

첫 줄이 1절에서 말로 적은 그 규칙이다. 목적지(`-d`)가 서비스의 주소이고 포트(`--dport`)가 80이면 `KUBE-SVC-…`라는 묶음으로 간다. 주소와 포트가 모두 맞아야 하므로 8080번은 여기서 걸리지 않는다.

`KUBE-SVC` 묶음은 파드를 고른다. 파드가 셋이라 줄도 셋이고, 앞의 두 줄에는 확률이 붙어 있다. 이 숫자는 3절에서 푼다.

`KUBE-SEP` 묶음은 파드마다 하나씩 있다. 여기서 `DNAT`가 목적지를 파드의 주소와 포트로 바꿔 적는다. 서비스에 `port: 80`, `targetPort: 8080`이라고 적은 것이 이 줄에서 이루어진다. 목적지가 `10.244.1.63`으로 바뀐 다음부터는 서비스와 상관없는 보통 패킷이고, 31장의 길을 따라 파드로 간다.

같은 명령을 다른 노드에서 쳐도 똑같은 규칙이 나온다. 어느 노드의 파드가 부르든 그 노드가 제자리에서 고르고 바꾼다. 요청이 모이는 가운데 서버가 없으니, 서비스가 붐벼서 막히는 곳도 없다.

33장에서 노드마다 연 30080번 문도 같은 꼴이다. farm-web이 `NodePort`이던 때의 규칙에서 볼 줄만 옮기면 이렇다.

```text
-A KUBE-SERVICES … -m addrtype --dst-type LOCAL -j KUBE-NODEPORTS
-A KUBE-NODEPORTS -p tcp … --dport 30080 -j KUBE-EXT-2JIBXKPXZ4YI4CIN
-A KUBE-EXT-2JIBXKPXZ4YI4CIN … -j KUBE-MARK-MASQ
-A KUBE-EXT-2JIBXKPXZ4YI4CIN -j KUBE-SVC-2JIBXKPXZ4YI4CIN
```

목적지가 이 노드 자신의 주소이고(`--dst-type LOCAL`) 포트가 30080이면 farm-web의 `KUBE-SVC` 묶음으로 보낸다. 그 번호를 듣는 프로그램이 없는데도 답이 온 까닭이 이것이다. 셋째 줄의 `KUBE-MARK-MASQ`는 출발지를 바꾸라는 표시를 단다. 표시가 붙은 패킷은 노드를 떠날 때 출발지가 노드의 주소로 바뀐다. 33장의 로그에서 손님의 주소가 사라진 자리가 여기다.

### 규칙을 적는 프로그램

이 줄들을 적은 것이 13장에서 이름만 본 kube-proxy다. 노드마다 하나씩 떠서 API 서버의 서비스와 엔드포인트슬라이스를 지켜보다가, 바뀌면 자기 노드의 규칙을 고친다. 32장에서 본 "뒤에 누가 있나"의 목록이 여기서 규칙이 된다.

![kube-proxy는 API 서버를 보고 규칙을 적고, box가 서비스 주소로 보낸 패킷은 노드의 커널이 파드의 주소로 바꾸는 모습](/images/study-kubernetes/34-rewrite-light.png)
![kube-proxy는 API 서버를 보고 규칙을 적고, box가 서비스 주소로 보낸 패킷은 노드의 커널이 파드의 주소로 바꾸는 모습](/images/study-kubernetes/34-rewrite-dark.png)

위쪽 점선이 규칙을 적는 길이고, 아래쪽이 패킷이 가는 길이다. 둘은 만나지 않는다. 이름에 프록시가 들어 있어 요청이 kube-proxy를 거칠 것 같지만, 요청을 받아 바꾸고 보내는 것은 커널이다. 그래서 kube-proxy가 잠깐 죽어도 적어 둔 규칙으로 요청은 계속 간다. 다만 그동안 바뀐 파드의 목록은 따라가지 못한다.

### 돌아오는 길

그림에는 돌아오는 화살표도 있다. `box`는 `10.96.116.227`을 불렀는데 `10.244.1.63`에서 답이 오면 모르는 상대라고 버릴 것이다. 그래서 커널은 바꾼 것을 연결마다 적어 두었다가, 답이 오면 보낸 이를 다시 서비스의 주소로 되돌려 놓는다. 이 장부의 이름이 **conntrack**이다. 4초 걸리는 요청을 보내 놓고 그사이에 장부를 읽어 본다. 끝난 연결(`TIME_WAIT`)은 덜어 내고, 긴 줄은 둘로 나눴다.

```bash
kubectl exec box -- wget -qO- 'http://farm-api/slow?s=4' &
sleep 2; docker exec saessak-worker2 conntrack -L -p tcp --orig-dst 10.96.116.227
```

```text
tcp … ESTABLISHED  src=10.244.1.19 dst=10.96.116.227 sport=34610 dport=80
                   src=10.244.1.63 dst=10.244.1.19 sport=8080 dport=34610 [ASSURED] …

tcp … SYN_SENT     src=10.244.1.19 dst=10.96.116.227 sport=51912 dport=8080 [UNREPLIED]
                   src=10.96.116.227 dst=172.18.0.5 sport=8080 dport=51912 …
```

연결마다 두 토막이 적힌다. 앞은 `box`가 보낸 그대로이고, 뒤는 답이 올 때의 모습이다. 위의 연결은 앞의 목적지가 서비스의 80번인데 뒤에서 답할 상대는 파드의 8080번이다. 목적지가 바뀌었다는 증거다.

아래의 연결은 1절에서 실패한 것이다. 2분쯤 지나면 장부에서 지워지니, 보이지 않으면 8080번을 한 번 더 부르고 읽는다. 답할 상대가 여전히 `10.96.116.227`이라 바뀐 것이 없다. 받을 쪽이 `172.18.0.5`, 곧 이 노드의 주소로 적힌 것은 31장에서 본 대로 노드 밖으로 내보냈다는 뜻이다. `UNREPLIED`라는 말처럼 답은 오지 않는다.

장부가 있으면 규칙은 연결의 첫 패킷에만 대어 보면 된다. 두 번째 패킷부터는 장부에 적힌 대로 같은 파드로 간다. 이 한 가지 때문에 다음 절의 일이 벌어진다.

## 3. 고르는 것은 무작위다

규칙에 적힌 확률은 `0.333`과 `0.5`였고 마지막 줄에는 아무것도 없었다. 뒤의 파드일수록 많이 받을 것처럼 보이지만, 앞줄에서 걸러진 것만 다음 줄로 온다는 것을 생각하면 달라진다.

![연결 300번이 확률 1/3, 남은 것의 1/2, 나머지의 차례로 갈려 파드마다 100번씩 가는 모습](/images/study-kubernetes/34-chance-light.png)
![연결 300번이 확률 1/3, 남은 것의 1/2, 나머지의 차례로 갈려 파드마다 100번씩 가는 모습](/images/study-kubernetes/34-chance-dark.png)

300번이 들어오면 첫 줄이 셋에 하나꼴로 100번을 데려간다. 남은 200번의 반을 둘째 줄이 데려가고, 그러고도 남은 100번이 마지막 줄로 간다. 셈으로는 100번씩이다. 정말 그런지 세어 본다.

```bash
kubectl exec box -- sh -c 'for i in $(seq 300); do wget -qO- http://farm-api; done' \
  | grep -o 'farm-api-[a-z0-9-]*' | sort | uniq -c
```

```text
 105 farm-api-589659794b-7tgsj
 104 farm-api-589659794b-w7mvr
  91 farm-api-589659794b-zj75k
```

고르게 갔지만 딱 떨어지지는 않는다. 차례로 돌아가며 주는 것이 아니라 매번 주사위를 던지기 때문이다. 파드가 얼마나 바쁜지도 보지 않는다. 연결이 많을 때는 이 정도로 넉넉하다. 문제는 연결이 적을 때 생긴다.

### 늘렸는데 새 파드만 논다

개발자가 새로 만든 앱에 요청이 몰리자 파드를 늘렸다. 그런데 새로 뜬 파드는 로그가 텅 비어 있고, 먼저 있던 파드만 여전히 바쁘다. 12장에서는 farm-api의 새 파드가 뜨자마자 요청을 나눠 받았는데 이번에는 왜 다를까.

farm-api는 답할 때마다 연결을 끊는 앱이라 이런 모습이 나오지 않는다. 연결을 이어 두는 nginx, 곧 farm-web으로 되살려 본다. 누가 답했는지 보이도록 주소를 하나 더한다. `farm-web.yaml`의 컨피그맵에서 `location /api/` 묶음 아래에 세 줄을 끼워 넣는다.

```yaml
      location = /who {       # 파드 이름, 몇 번째 연결인지, 그 연결의 몇 번째 요청인지
        return 200 "$hostname 연결 $connection 요청 $connection_requests\n";
      }
```

설정만 바뀌었으니 21장에서 배운 대로 다시 띄운다. 그런 다음 같은 요청 여섯 번을 두 가지로 보내 본다. 첫째는 `curl`을 여섯 번 돌리고, 둘째는 `curl` 한 번에 주소 여섯 개를 준다. `[1-6]`은 1부터 6까지 바꿔 가며 부르라는 `curl`의 표기다.

```bash
kubectl apply -f farm-web.yaml
kubectl rollout restart deployment/farm-web
kubectl rollout status deployment/farm-web
kubectl exec deployment/farm-web -- sh -c 'for i in 1 2 3 4 5 6; do curl -s http://farm-web/who; done'
kubectl exec deployment/farm-web -- curl -s 'http://farm-web/who?[1-6]'
```

```text
…
farm-web-866fdf4cc7-d85bl 연결 1 요청 1
farm-web-866fdf4cc7-d85bl 연결 2 요청 1
farm-web-866fdf4cc7-d85bl 연결 3 요청 1
farm-web-866fdf4cc7-fdlmz 연결 1 요청 1
farm-web-866fdf4cc7-fdlmz 연결 2 요청 1
farm-web-866fdf4cc7-d85bl 연결 4 요청 1

farm-web-866fdf4cc7-d85bl 연결 5 요청 1
farm-web-866fdf4cc7-d85bl 연결 5 요청 2
farm-web-866fdf4cc7-d85bl 연결 5 요청 3
farm-web-866fdf4cc7-d85bl 연결 5 요청 4
farm-web-866fdf4cc7-d85bl 연결 5 요청 5
farm-web-866fdf4cc7-d85bl 연결 5 요청 6
```

위에서는 부를 때마다 연결을 새로 맺어 두 파드가 섞였다. 아래에서는 연결 번호가 5에 멈춰 있고 요청 번호만 1에서 6으로 는다. `curl`이 먼저 맺은 연결을 이어 쓴 것이다. 서비스는 연결을 맺을 때 한 번 골랐을 뿐이라, 그 위로 보낸 요청 여섯은 모두 한 파드로 갔다.

앱은 대개 아래처럼 부른다. 연결을 맺는 데 드는 시간을 아끼려고 몇 개를 열어 두고 돌려쓴다. 그런 앱을 흉내 내어, 연결 넷을 열고 30초 동안 쓰면서 그사이에 farm-web을 늘려 본다.

```python
# pool.py: 연결 넷을 열어 두고 30초 동안 이어 쓴다
import collections, http.client, time

pool = [http.client.HTTPConnection("farm-web") for _ in range(4)]

for part in range(3):                       # 10초씩 세 번
    count = collections.Counter()
    for _ in range(10):
        for conn in pool:
            conn.request("GET", "/who")
            count[conn.getresponse().read().split()[0].decode()] += 1
        time.sleep(1)
    print(f"{part * 10}초부터", dict(count), flush=True)
```

```bash
kubectl exec -i deployment/farm-api -- python - < pool.py &
sleep 7; kubectl scale deployment/farm-web --replicas=3
kubectl rollout status deployment/farm-web
wait
kubectl get pods -l app=farm-web
```

```text
…
deployment "farm-web" successfully rolled out
0초부터 {'farm-web-866fdf4cc7-d85bl': 10, 'farm-web-866fdf4cc7-fdlmz': 30}
10초부터 {'farm-web-866fdf4cc7-d85bl': 10, 'farm-web-866fdf4cc7-fdlmz': 30}
20초부터 {'farm-web-866fdf4cc7-d85bl': 10, 'farm-web-866fdf4cc7-fdlmz': 30}

NAME                        READY   STATUS    RESTARTS   AGE
farm-web-866fdf4cc7-d85bl   1/1     Running   0          2m45s
farm-web-866fdf4cc7-f6k7p   1/1     Running   0          24s
farm-web-866fdf4cc7-fdlmz   1/1     Running   0          2m45s
```

![연결 넷이 두 파드에 하나와 셋으로 갈린 채, 파드를 셋으로 늘려도 새 파드로 가는 연결은 없는 모습](/images/study-kubernetes/34-pool-light.png)
![연결 넷이 두 파드에 하나와 셋으로 갈린 채, 파드를 셋으로 늘려도 새 파드로 가는 연결은 없는 모습](/images/study-kubernetes/34-pool-dark.png)

새 파드 `f6k7p`는 20초가 지나도록 요청을 하나도 받지 못했다. 규칙에는 벌써 들어가 있지만, 규칙을 대어 볼 새 연결이 없었다. 처음의 넷이 하나와 셋으로 치우친 것도 그대로 굳었다. 주사위를 네 번만 던졌으니 이런 일이 흔하다.

데이터베이스의 커넥션 풀이 이렇게 움직이고, gRPC가 특히 그렇다. gRPC는 앱끼리 함수를 부르듯 요청을 주고받는 방식인데, 연결 하나를 오래 열어 두고 그 위로 요청을 한꺼번에 여럿 보낸다. 부르는 파드마다 연결이 하나뿐일 때도 많아서 [쏠림이 그대로 드러난다](https://kubernetes.io/blog/2018/11/07/grpc-load-balancing-on-kubernetes-without-tears/). 푸는 길은 셋이다.

- 연결을 가끔 새로 맺는다. gRPC 서버의 연결 나이 제한, 커넥션 풀의 최대 수명 같은 설정을 몇 분으로 두면 그때마다 다시 고른다.
- 부르는 쪽이 직접 나눈다. 헤드리스 서비스(32장)로 파드의 주소를 모두 받아 연결을 고루 맺는다.
- 요청을 읽을 줄 아는 프록시를 사이에 둔다. [37장](/study/kubernetes/37-gateway-api)의 게이트웨이나 [60장](/study/kubernetes/60-service-mesh)의 서비스 메시가 요청마다 파드를 고른다.

앱을 가장 적게 고치는 것은 첫째이니 거기서 시작한다. 실험이 끝났으면 `/who` 세 줄을 지운다. 그다음 `kubectl delete deployment farm-web`으로 지우고 `kubectl apply -f farm-web.yaml`로 새로 넣으면, 설정도 둘이던 수도 처음으로 돌아온다.

## 4. 다른 방식들

kube-proxy가 규칙을 적는 방식은 하나가 아니다. 지금 무엇을 쓰는지는 설정에 있다.

```bash
kubectl -n kube-system get configmap kube-proxy -o yaml | grep mode:
```

```text
    mode: iptables
```

리눅스에서는 이것이 기본이다. 오래 쓰여 믿을 만하지만 약한 데가 있다. 2절의 `KUBE-SERVICES` 묶음에는 서비스마다 한 줄씩 들어 있고, 새 연결은 맞는 줄이 나올 때까지 위에서부터 하나씩 대어 본다. 서비스가 수십 개면 느낄 수 없는 차이지만, 서비스와 파드가 [수만 개](https://kubernetes.io/docs/reference/networking/virtual-ips/#optimizing-iptables-mode-performance)인 곳에서는 연결을 맺는 일도 규칙을 고치는 일도 느려진다.

![iptables는 줄을 위에서부터 대어 보다 네 번째에 찾고, nftables는 주소로 바로 찾는 모습](/images/study-kubernetes/34-list-map-light.png)
![iptables는 줄을 위에서부터 대어 보다 네 번째에 찾고, nftables는 주소로 바로 찾는 모습](/images/study-kubernetes/34-list-map-dark.png)

### nftables

그 자리를 물려받을 것이 **nftables**다. 리눅스가 iptables의 뒤를 잇도록 만든 기능이고, kube-proxy에서는 1.33에 정식이 됐다. 같은 클러스터를 보게 해 따로 띄운 kube-proxy에 이 방식을 쓰게 했더니, farm-api 서비스가 이렇게 적혔다. 볼 줄만 남겼다.

```text
map service-ips {
    …
    10.96.116.227 . tcp . 80 : goto service-B5RR2S43-farm/farm-api/tcp/,
    …
}

chain service-B5RR2S43-farm/farm-api/tcp/ {
    meta l4proto tcp dnat ip to numgen random mod 3 map { 0 : 10.244.1.63 . 8080, 1 : 10.244.1.68 . 8080, 2 : 10.244.2.39 . 8080 }
}
```

위의 `map`은 주소와 포트를 넣으면 갈 곳이 바로 나오는 표다. 줄을 훑지 않으니 서비스가 늘어도 [찾는 시간이 거의 그대로다](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/). 아래에서는 0부터 2까지 무작위로 하나를 뽑아(`numgen random mod 3`) 파드를 고른다. 확률을 차례로 적던 세 줄이 한 줄이 되었을 뿐, 연결마다 무작위로 고르는 것은 같다. 그러니 방식을 바꿔도 3절의 쏠림은 남는다.

규칙에 걸리지 않은 것을 다루는 법과 노드 포트를 여는 범위는 다르다.

| 들어온 것 | iptables | nftables |
|---|---|---|
| 서비스에 없는 포트 | 시간 초과 | 거절 |
| 서비스 주소로 보낸 핑 | 노드 밖으로 나간다 | 막힌다 |
| 노드 포트로 온 요청 | 노드의 모든 주소로 받는다 | 대표 주소로만 받는다 |

소라를 헷갈리게 한 21장의 시간 초과가 nftables에서는 거절로 바뀐다. 서비스의 주소인데 맞는 포트가 없으면 거절하라는 줄이 따로 있기 때문이다. 옮기기 전에 볼 [차이의 목록](https://kubernetes.io/docs/reference/networking/virtual-ips/#migrating-from-iptables-mode-to-nftables)이 공식 문서에 있다.

기본값은 1.40에서 nftables로 바뀐다. 방식을 적지 않고 기본에 맡긴 클러스터에는 1.37부터 `KubeProxyDefaultMode`라는 경고 이벤트가 남는다. 노드의 커널이 5.13 이상이어야 한다. 미리 겪어 보려면 12장의 `cluster.yaml`에 아래 두 줄을 더해 다른 이름의 클러스터를 하나 만든다. 쓰고 있는 클러스터의 설정을 연습 삼아 바꾸지는 않는다.

```yaml
networking:
  kubeProxyMode: "nftables"
```

### IPVS와 eBPF

검색하면 큰 클러스터에는 IPVS가 답이라는 글이 많이 나온다. 이제는 맞지 않는 말이다. IPVS는 리눅스에 들어 있는 부하 분산 기능인데, 서비스의 기능을 끝내 다 갖추지 못했다. [1.35에서 폐기가 예고됐고](https://kubernetes.io/docs/reference/networking/virtual-ips/#proxy-mode-ipvs), 1.40에서 기본으로 꺼지고 1.43에서 사라진다. 고르는 방법이 여럿이라는 장점도 크지 않다. 노드들이 서로의 연결 수를 모르니 가장 한가한 파드를 골라도 자기 노드에서 볼 때만 그렇다. 새로 고를 까닭이 없고, 쓰고 있다면 nftables로 옮긴다.

kube-proxy를 아예 두지 않는 길도 있다. eBPF는 커널 안에 작은 프로그램을 끼워 넣는 기능으로, 31장의 Cilium이 이것으로 서비스의 주소를 [직접 처리할 수 있다](https://docs.cilium.io/en/stable/network/kubernetes/kubeproxy-free/). 이런 클러스터에는 `kubectl get daemonsets -A`에 kube-proxy가 없고, 노드에서 2절의 명령을 쳐도 서비스의 규칙이 나오지 않는다. 고장이 아니라 규칙이 다른 곳에 있는 것이니 그 CNI의 도구로 본다.

무엇을 고를까. 보통의 클러스터라면 기본값을 그대로 쓰고, 판을 올리며 nftables로 넘어간다. CNI로 Cilium을 골랐다면 그쪽에 맡기는 것도 좋다. 방식을 바꾼다고 앱이나 매니페스트를 고칠 일은 없다.

## 5. 규칙이 늦게 바뀔 때

규칙은 목록의 사본이다. 파드가 사라지면 컨트롤러 매니저가 엔드포인트슬라이스를 고치고, 노드마다 있는 kube-proxy가 그것을 보고 저마다 제 규칙을 고친다. 원본이 바뀌고 사본이 따라오기까지는 틈이 있다. [18장](/study/kubernetes/18-pod-lifecycle)에서 새 판을 올리는 동안 요청 수십 건이 실패한 까닭이 이 틈이었다.

얼마나 되는지 재 보았다. 노드 셋의 규칙을 계속 들여다보게 해 놓고 farm-api 파드를 하나 지운 다음, 그 파드의 줄이 사라진 때를 적었다. 여섯 번 재니 빠르면 0.1초, 늦으면 0.6초였고 노드마다도 조금씩 달랐다. 노드 셋짜리 작은 클러스터의 값이라, 노드와 서비스가 많거나 붐비면 더 벌어진다. 18장에서 보았듯 5초를 넘기는 때도 있다. iptables 방식의 kube-proxy는 규칙을 [1초에 한 번](https://kubernetes.io/docs/reference/networking/virtual-ips/#minsyncperiod)까지만 고친다. 변화가 잦을 때 모아서 고치려는 것이다.

18장에서 `preStop`에 5초를 둔 것은 이 틈을 덮으려는 것이었다. 재는 동안 앱에 SIGTERM이 온 것은 늘 파드를 지운 지 5초 뒤였고, 그때는 어느 노드에도 그 파드로 가는 규칙이 없었다.

### 틈에 걸린 연결

틈에 걸렸을 때의 모습은 둘로 갈린다. 앱만 먼저 끝나고 파드의 주소가 아직 있으면 그 자리에서 거절당한다. 주소까지 사라졌으면 답할 이가 없으니 시간 초과가 날 때까지 기다린다.

기다리는 쪽이 더 고약하다. 2절에서 규칙은 첫 패킷에만 대어 보고 나머지는 conntrack의 장부를 따른다고 했다. 연결을 맺으려는 패킷은 답이 없으면 몇 번이고 다시 보내는데, 장부에 이미 죽은 파드의 주소가 적혀 있어 다시 보낸 것도 같은 곳으로 간다. 서비스 뒤에 일부러 빈 주소를 넣어 부르게 하고 곧바로 살아 있는 파드로 고쳐 보았다. 새로 부른 요청은 바로 답을 받았지만, 먼저 부른 요청은 시간이 다 될 때까지 멈춰 있었다. 규칙이 고쳐져도 그 연결은 구해지지 않는다.

그래서 부르는 앱에는 연결을 맺을 때의 시간 제한을 꼭 둔다. 1~2초 안에 맺어지지 않으면 버리고 다시 거는 편이 낫다. 다시 걸면 새 연결이라 규칙을 새로 대어 본다.

장부가 도와주는 때도 있다. 끝나는 파드가 규칙에서 빠진 뒤에도, 이미 맺은 연결은 장부를 따라 그 파드로 계속 간다. 18장에서 하던 요청을 마저 끝낼 수 있었던 것이 이 덕분이다.

### 거절인가, 시간 초과인가

서비스를 불렀는데 안 될 때, 실패한 모습이 첫 실마리가 된다. 뒤에 준비된 파드가 하나도 없으면 kube-proxy는 고르는 줄 대신 거절하는 줄을 적어 둔다. farm-web을 0으로 줄이고 불러 보면 이렇다.

```bash
kubectl scale deployment/farm-web --replicas=0
kubectl wait --for=delete pod -l app=farm-web --timeout=60s
kubectl exec box -- wget -T 5 -O- http://farm-web
docker exec saessak-worker2 iptables-save | grep farm/farm-web
```

```text
…
wget: can't connect to remote host (10.96.31.123): Connection refused
…

-A KUBE-SERVICES -d 10.96.31.123/32 -p tcp -m comment --comment "farm/farm-web has no endpoints" -m tcp --dport 80 -j REJECT --reject-with icmp-port-unreachable
```

까닭까지 주석에 적혀 있다. 서비스는 있는데 뒤에 아무도 없다(`has no endpoints`)는 말이다. 이 장에서 본 것을 모습에 따라 나누면 다음에 볼 곳이 정해진다.

| 모습 | 먼저 의심할 것 |
|---|---|
| 바로 거절 | 준비된 파드가 없다, `targetPort`가 틀렸다 |
| 시간 초과 | 서비스에 없는 포트, 방금 사라진 파드, 네트워크 폴리시 |

거절이면 `kubectl describe svc`의 `Endpoints:` 줄부터 본다. 비어 있으면 파드의 준비 상태나 라벨의 문제이고, 주소가 있으면 포트 번호를 파드가 듣는 것과 맞춰 본다. 시간 초과면 부른 포트가 서비스에 있는지부터 본다. 21장의 소라는 여기서 바로 찾았을 것이다.

다 보았으면 되돌려 놓는다.

```bash
kubectl scale deployment/farm-web --replicas=2
kubectl delete pod box --now
```

::: tip 핵심 정리
- 서비스의 주소를 가진 장비는 없다. 노드마다 있는 규칙이 그 주소와 포트로 가는 패킷의 목적지를 파드의 주소로 바꾼다.
- kube-proxy는 목록을 보고 규칙을 적을 뿐이고, 바꾸고 나르는 일은 커널이 한다. 바꾼 것은 conntrack에 연결마다 적힌다.
- 파드는 연결을 맺을 때 한 번 무작위로 고른다. 이어 둔 연결은 파드를 늘려도 옮겨 가지 않으니, 연결의 수명을 정하거나 요청을 나누는 프록시를 둔다.
- 기본은 iptables이고 1.40부터 nftables가 된다. IPVS는 1.40에서 기본으로 꺼지고 1.43에서 사라진다.
- 목록이 바뀌고 규칙이 바뀌기까지 틈이 있다. 받는 쪽은 `preStop`으로, 부르는 쪽은 연결의 시간 제한으로 덮는다.
- 바로 거절되면 뒤의 파드와 `targetPort`를, 시간 초과면 서비스에 있는 포트인지를 먼저 본다.
:::

## 문제로 확인하기

::: quiz 확인
어느 서비스의 규칙에서 파드를 고르는 줄만 뽑았다. 이 서비스로 새 연결이 1200번 들어오면, `KUBE-SEP-C`로 가는 것은 셈으로 몇 번인가?

```text
-A KUBE-SVC-X … --mode random --probability 0.25000000000 -j KUBE-SEP-A
-A KUBE-SVC-X … --mode random --probability 0.33333333349 -j KUBE-SEP-B
-A KUBE-SVC-X … --mode random --probability 0.50000000000 -j KUBE-SEP-C
-A KUBE-SVC-X … -j KUBE-SEP-D
```

답: 300 | 300번 | 약 300번

확률은 앞줄에서 남은 것에 대고 던진다. 첫 줄이 1200번의 4분의 1인 300번을 데려가 900번이 남고, 둘째 줄이 그 3분의 1인 300번을 데려가 600번이 남는다. 셋째 줄은 그 반인 300번이다. 넷째 줄이 나머지 300번을 받는다.

600이라고 답했다면 0.5를 전체에 곱한 것이다. 줄마다 숫자가 다른 것은 결과를 고르게 하려는 것이고, 실제로 세면 300을 중심으로 조금씩 흔들린다.
:::

::: quiz 확인
gRPC로 부르는 앱이 있다. 부르는 파드는 셋이고 저마다 연결을 하나씩 열어 오래 쓴다. 받는 쪽이 바빠서 파드를 둘에서 여섯으로 늘렸는데, 5분이 지나도 이런 모습이다. 앱의 코드를 가장 적게 고치고 푸는 방법은 무엇인가?

```text
NAME                     CPU(cores)
grpc-6d4f9c7b5-2kq8w     912m
grpc-6d4f9c7b5-7xn4p     455m
grpc-6d4f9c7b5-b9t6z     1m
grpc-6d4f9c7b5-hw2lc     1m
grpc-6d4f9c7b5-m5vrd     1m
grpc-6d4f9c7b5-zz8fj     1m
```

1. kube-proxy의 방식을 nftables로 바꾼다
2. 받는 파드를 열둘로 더 늘린다
3. 받는 쪽이 연결을 몇 분마다 끊게 하는 설정을 켠다
4. 서비스를 지웠다가 다시 만든다

답: 3

연결이 셋뿐이고 모두 파드가 둘일 때 맺은 것이라, 새 파드 넷으로 갈 연결이 없다. 연결에 나이를 정해 두면 끊기고 다시 맺을 때마다 여섯 가운데서 새로 고른다. 연결이 셋이라 한 번에 셋까지만 일을 받지만, 시간이 지나며 고루 돌아간다. 요청 하나하나를 나눠야 할 만큼 바쁘면 부르는 쪽이 여러 파드에 연결하게 하거나 프록시를 둔다.

nftables도 연결마다 고르는 것은 같다. 파드를 더 늘리면 노는 파드만 늘어난다. 서비스를 다시 만드는 것은 부르는 앱까지 끊어 놓을 뿐, 연결이 셋이고 오래 이어 쓴다는 까닭은 그대로 남는다.
:::

::: quiz 확인
iptables 방식의 클러스터다. farm-api 서비스는 80번을 열고 뒤에 준비된 파드가 셋 있다. farm-db 서비스는 5432번을 여는 보통 서비스인데 뒤의 파드가 아직 준비되지 않았다. 파드 안에서 아래 둘을 불렀을 때의 모습으로 맞는 것은 무엇인가?

```text
가. farm-api의 9000번
나. farm-db의 5432번
```

1. 가는 시간 초과가 나고, 나는 바로 거절당한다
2. 가는 바로 거절당하고, 나는 시간 초과가 난다
3. 둘 다 바로 거절당한다
4. 둘 다 시간 초과가 난다

답: 1

9000번은 서비스에 없는 포트라 걸리는 규칙이 없다. 패킷은 노드 밖으로 나가 사라지고 아무도 답하지 않는다. 5432번은 서비스에 있지만 넘겨줄 파드가 없어서, kube-proxy가 그 주소와 포트에 거절하는 줄을 적어 둔다.

nftables 방식이었다면 둘 다 거절당한다. 그쪽에는 서비스의 주소로 온 틀린 포트를 거절하는 줄이 따로 있다.
:::

## 다음 챕터

[클러스터의 이름 찾기: DNS](/study/kubernetes/35-cluster-dns)에서는 한 걸음 앞으로 돌아간다. 이 장에서 `farm-api`라고만 부른 이름이 `10.96.116.227`이라는 주소로 바뀌기까지 누가 무엇을 묻고 답하는지 본다.
