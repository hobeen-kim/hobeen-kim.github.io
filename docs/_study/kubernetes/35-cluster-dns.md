---
title: "클러스터의 이름 찾기: DNS"
description: "farm-api라고만 불러도 되는 까닭을 파드 안의 파일 한 장에서 찾는다. 이름의 규칙을 익히고, 바깥 이름을 부를 때 나가는 헛걸음을 세어 보고, 이름이 안 풀릴 때 볼 순서를 정한다."
date: 2026-12-24
tags: [쿠버네티스, DNS, CoreDNS, ndots, 서비스]
prev: /study/kubernetes/34-kube-proxy
next: /study/kubernetes/36-ingress
---

# 클러스터의 이름 찾기: DNS

## 면접 질문

::: details Q1. (기본) 파드에서 서비스를 `http://farm-api`라고 짧게 불러도 되는 까닭은 무엇인가?
파드 안의 `/etc/resolv.conf` 때문이다. kubelet은 파드를 띄우면서 이 파일에 클러스터 DNS 서버의 주소와 검색 목록을 적어 준다. 짧은 이름을 부르면 검색 목록의 첫 줄인 `farm.svc.cluster.local`이 뒤에 붙어 전체 이름이 되고, CoreDNS가 그 서비스의 주소를 답한다. 검색 목록은 파드가 있는 네임스페이스로 시작하므로, 다른 네임스페이스의 것은 짧은 이름만으로 찾지 못한다.
:::

::: details Q2. (기본) 다른 네임스페이스의 서비스는 어떻게 부르고, 헤드리스 서비스의 이름은 무엇이 다른가?
`farm-api.farm`처럼 뒤에 네임스페이스를 붙인다. 전체 이름은 `farm-api.farm.svc.cluster.local`이고, 나머지는 검색 목록이 채운다. 보통 서비스의 이름은 서비스의 주소 하나로 풀린다. 헤드리스 서비스의 이름은 준비된 파드들의 주소로 풀리고, 스테이트풀셋이면 `farm-db-0.farm-db`처럼 파드 하나를 골라 부를 수도 있다.
:::

::: details Q3. (심화) `ndots:5`는 무엇이고, 바깥 API를 많이 부르는 앱에서 왜 문제가 되는가?
이름에 든 점이 다섯 개보다 적으면 검색 목록부터 붙여 보라는 설정이다. 바깥 이름은 대개 점이 두셋이라 검색 목록 셋을 모두 헛되이 물은 다음에야 진짜 이름을 묻는다. IPv4와 IPv6 주소를 함께 물으니 질의가 여덟 번 나간다. 연결을 이어 쓰는 것이 먼저이고, 그래도 많으면 이름 끝에 점을 찍거나 그 앱의 `ndots`를 2로 낮춘다.
:::

::: details Q4. (심화) 질의를 줄이려고 `ndots`를 1로 낮추면 무슨 일이 생기는가?
`farm-api.farm`처럼 점이 하나인 클러스터 안의 이름까지 바깥 이름으로 보고 먼저 밖에 묻는다. 그다음은 이미지의 C 라이브러리에 달렸다. 데비안 계열의 glibc는 답이 없으면 검색 목록을 붙여 다시 묻지만, 알파인의 musl은 거기서 포기해 이름이 풀리지 않는다. 같은 매니페스트가 이미지에 따라 되기도 하고 안 되기도 하는 셈이라, 낮추더라도 2까지만 낮춘다.
:::

::: details Q5. (심화) 파드에서 이름이 풀리지 않는다. 무엇부터 보는가?
그런 이름이 없다는 답이 온 것인지, 아무 답도 없는 것인지부터 가른다. 바로 실패하면 앞의 것이다. 오타인지, 네임스페이스를 빠뜨렸는지, 헤드리스 서비스라면 준비된 파드가 있는지 본다. 몇 초를 기다렸다가 실패하면 DNS 서버에 닿지 못한 것이다. 파드의 `/etc/resolv.conf`, CoreDNS 파드와 로그, `kube-dns` 서비스 뒤의 주소, 네트워크 폴리시의 차례로 본다.
:::

::: info 학습 목표
- 짧은 이름이 전체 이름으로 바뀌어 주소를 얻기까지의 과정을 설명할 수 있다.
- 서비스, 헤드리스 서비스, 스테이트풀셋 파드의 이름을 적고 무엇으로 풀리는지 구분할 수 있다.
- 이름 하나를 풀 때 나가는 질의의 수를 계산하고, 줄이는 방법을 고를 수 있다.
- CoreDNS의 설정에서 클러스터 안의 이름과 바깥 이름을 맡은 줄을 찾을 수 있다.
- 이름 풀이가 실패한 모습을 보고 어디부터 확인할지 진단할 수 있다.
:::

::: tip 시작하기 전에
[23장](/study/kubernetes/23-statefulset)의 farm-db와 [32장](/study/kubernetes/32-service)의 서비스를 알고 있어야 한다. `farm`에 farm-api, farm-web, farm-db가 떠 있으면 된다. DNS가 이름을 어떻게 나눠 맡는지는 [DNS의 계층과 질의](/study/infosec-engineer/75-dhcp-dns)를 다룬 글에 따로 있다. 여기서는 이름을 물으면 주소를 답하는 서버라고만 알아도 된다.
:::

개발자가 새 기능을 시험하려고 `farm-dev`라는 방을 다시 만들었다. [14장](/study/kubernetes/14-objects-manifests)에서 하던 대로 `farm`에서 쓰는 파일을 그대로 넣었더니 farm-api 셋이 금세 떴다. 그런데 작업 기록을 적어 보면 답 없이 연결이 끊긴다. 로그에는 `Name does not resolve`, 이름을 풀지 못했다는 말이 남아 있었다.

이상한 일이다. 이미지도 같고 데이터베이스의 자리도 한 글자 다르지 않게 적었다. 그 설정으로 `farm`의 farm-api는 몇 주째 잘 돌고 있다. 달라진 것은 부르는 방뿐이다. 이름을 주소로 바꿔 주는 누군가가 부르는 쪽이 어느 방에 있는지까지 보고 있는 것일까.

## 1. farm-api라고만 불러도 되는 까닭

개발자가 한 일을 그대로 되살려 본다. 비밀번호는 21장에서 만든 것과 같은 값을 넣는다.

```bash
kubectl create namespace farm-dev
kubectl create secret generic farm-db -n farm-dev --from-literal=password=change-me-please
kubectl apply -n farm-dev -f farm-config.yaml -f farm-api.yaml
kubectl rollout status -n farm-dev deployment/farm-api
kubectl exec -n farm-dev deployment/farm-api -- wget -qO- 'http://farm-api/worklogs?add=test'
kubectl logs -n farm-dev -l app=farm-api --tail=-1 | grep gaierror
```

```text
…
deployment "farm-api" successfully rolled out

wget: error getting response: …
command terminated with exit code 1

socket.gaierror: [Errno -2] Name does not resolve
```

`wget`이 부른 `farm-api`는 풀렸다. 요청이 앱까지 갔으니 앱의 로그에 오류가 남은 것이다. 풀리지 않은 이름은 앱이 부른 `farm-db-0.farm-db`다. 23장에서 0번 데이터베이스를 콕 집어 부르려고 `DB_HOST`에 적은 이름이다.

이름을 주소로 바꾸는 일을 흔히 이름을 푼다고 한다. 앱이 이 일을 스스로 다 하지는 않는다. 파이썬이든 nginx든 리눅스의 프로그램은 `/etc/resolv.conf`라는 파일을 보고 어디에 어떻게 물을지 정한다. 두 방에서 이 파일을 꺼내 견주어 보자.

```bash
kubectl exec deployment/farm-api -- cat /etc/resolv.conf
kubectl exec -n farm-dev deployment/farm-api -- cat /etc/resolv.conf
```

```text
search farm.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.96.0.10
options ndots:5

search farm-dev.svc.cluster.local svc.cluster.local cluster.local
nameserver 10.96.0.10
options ndots:5
```

`nameserver`가 물어볼 곳인데, 두 방이 같은 곳에 묻는다. `10.96.0.10`은 32장에서 본 서비스의 주소처럼 생겼고, 실제로 `kube-system`에 있는 서비스의 것이다.

```bash
kubectl get service kube-dns -n kube-system
kubectl get pods -n kube-system -l k8s-app=kube-dns
```

```text
NAME       TYPE        CLUSTER-IP   EXTERNAL-IP   PORT(S)                  AGE
kube-dns   ClusterIP   10.96.0.10   <none>        53/UDP,53/TCP,9153/TCP   4d11h

NAME                       READY   STATUS    …   AGE
coredns-559f6c778d-mq64v   1/1     Running   …   4d11h
coredns-559f6c778d-vnb6c   1/1     Running   …   4d11h
```

[13장](/study/kubernetes/13-cluster-components)에서 이름만 본 `coredns`가 여기 있다. **CoreDNS**는 클러스터의 이름을 맡은 DNS 서버다. API 서버에서 서비스와 그 뒤의 파드 목록을 지켜보다가, 이름을 물으면 주소를 답한다. 앞에 선 서비스의 이름이 `kube-dns`인 것은 [예전에 쓰던 프로그램의 이름](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/#check-if-the-dns-pod-is-running)을 물려받아서다.

두 파일에서 다른 곳은 `search` 줄이다. 짧은 이름을 부르면 이 줄에 적힌 것을 뒤에 하나씩 붙여 가며 물어보기 때문에 **검색 목록**(search list)이라고 부른다. `farm`의 파드가 `farm-api`를 부르면 첫 번째 것을 붙인 `farm-api.farm.svc.cluster.local`을 CoreDNS에 묻는다. CoreDNS에는 이렇게 완성된 이름이 도착하므로, 누가 어느 방에서 묻는지는 따질 필요가 없다. 방을 가른 것은 답하는 쪽이 아니라 묻는 쪽의 파일이었다.

![farm의 파드와 farm-dev의 파드가 같은 짧은 이름을 불렀지만 CoreDNS에는 서로 다른 전체 이름을 묻는 순서](/images/study-kubernetes/35-lookup-light.png)
![farm의 파드와 farm-dev의 파드가 같은 짧은 이름을 불렀지만 CoreDNS에는 서로 다른 전체 이름을 묻는 순서](/images/study-kubernetes/35-lookup-dark.png)

개발자의 앱이 왜 실패했는지 여기서 보인다. 앱은 `farm-db-0.farm-db`라고 똑같이 불렀지만, `farm-dev`에서는 뒤에 붙는 것이 달라 `farm-db-0.farm-db.farm-dev.svc.cluster.local`을 물었다. 그 방에는 farm-db가 없으니 없는 이름이다. 목록의 나머지 둘을 붙여 보아도, 아무것도 붙이지 않고 물어보아도 마찬가지였다.

이 파일은 이미지에 들어 있던 것이 아니다. kubelet이 파드를 띄울 때마다 그 파드의 네임스페이스를 넣어 적어 준다. 덕분에 앱은 설정을 고치지 않고도 어느 방에서나 자기 방의 farm-api를 찾는다. 대신 자기 방에 없는 것은 짧은 이름으로 찾지 못한다.

## 2. 이름의 규칙

그러면 옆방의 데이터베이스는 어떤 이름으로 불러야 할까. 긴 이름을 토막 내 보면 규칙이 나온다.

![farm-db-0, farm-db, farm, svc, cluster.local의 다섯 토막에 파드, 서비스, 네임스페이스라는 뜻을 적고 줄여 부를 수 있는 범위를 표시한 모습](/images/study-kubernetes/35-name-parts-light.png)
![farm-db-0, farm-db, farm, svc, cluster.local의 다섯 토막에 파드, 서비스, 네임스페이스라는 뜻을 적고 줄여 부를 수 있는 범위를 표시한 모습](/images/study-kubernetes/35-name-parts-dark.png)

서비스의 이름, 네임스페이스, `svc`, 그리고 클러스터에 붙인 도메인인 `cluster.local`이 차례로 이어진다. 파드 하나를 고를 때만 맨 앞에 파드의 이름이 더 붙는다. 뒤쪽 토막은 검색 목록이 채워 주므로 같은 방이면 서비스 이름까지만, 다른 방이면 네임스페이스까지만 적으면 된다.

이름마다 무엇이 나오는지 직접 물어보자. 이름을 물어보는 도구 `dig`를 넣은 파드를 하나 띄운다. `+short`는 답만 짧게 보이라는 옵션이다.

```bash
kubectl run dig --image=alpine:3 -- sleep 7200
kubectl wait --for=condition=Ready pod/dig
kubectl exec dig -- apk add bind-tools
kubectl exec dig -- dig +short farm-api.farm.svc.cluster.local
kubectl exec dig -- dig +short farm-db.farm.svc.cluster.local
kubectl exec dig -- dig +short farm-db-0.farm-db.farm.svc.cluster.local
kubectl exec dig -- dig +short dig.farm.svc.cluster.local
```

```text
…
10.96.117.248

10.244.1.169

10.244.1.169

```

첫째는 보통 서비스다. 뒤에 파드가 몇이든 서비스의 주소 하나가 나온다. 둘째는 헤드리스 서비스라 파드의 주소가 바로 나온다. 지금은 farm-db가 하나뿐이어서 하나지만, 셋이면 23장에서처럼 셋이 다 나온다. 셋째는 그 가운데 0번 파드 하나다.

넷째는 답이 비었다. 방금 띄운 `dig`는 멀쩡히 떠 있는 파드인데도 이름으로는 찾을 수 없다. 이름이 생기는 것은 서비스와, 헤드리스 서비스에 속한 스테이트풀셋의 파드다. 디플로이먼트의 파드는 늘 바뀌는 것이니 서비스를 거쳐 부르라는 뜻이기도 하다. 옛 글에는 `10-244-1-169.farm.pod.cluster.local`처럼 주소를 적은 파드의 이름이 나오는데, 있지도 않은 `1-2-3-4.farm.pod.cluster.local`을 물어도 `1.2.3.4`라고 답한다. 적은 것을 되돌려줄 뿐이라 쓸모가 없다.

이제 개발자의 앱을 고칠 수 있다. 다른 방의 것이니 네임스페이스까지 적는다. 그러면 검색 목록의 둘째인 `svc.cluster.local`이 나머지를 채운다.

```bash
kubectl set env -n farm-dev deployment/farm-api DB_HOST=farm-db-0.farm-db.farm
kubectl rollout status -n farm-dev deployment/farm-api
kubectl exec -n farm-dev deployment/farm-api -- wget -qO- 'http://farm-api/worklogs?add=test'
```

```text
deployment.apps/farm-api env updated
…
[{"id": 3, "body": "test"}, {"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
```

이름이 풀렸다. 그런데 답을 읽은 소라의 얼굴이 굳었다. `seeding`과 `watering`은 23장에서 `farm`의 데이터베이스에 적어 둔 것이다. 시험하던 앱이 바로 거기에 `test`라는 줄을 적어 넣었다. 지금이야 배우려고 띄운 farm-db지만, 진짜 장부였다면 농장주들의 기록 사이에 `test`가 끼었을 것이다.

14장에서 말한 그대로다. 네임스페이스는 이름을 나눌 뿐 길을 막지 않는다. 이름을 덜 적어 실패하던 것이 오히려 막이 노릇을 하고 있었다. 시험은 `farm-dev`에 데이터베이스를 따로 띄워 하는 것이 맞고, 실수로라도 닿지 못하게 길을 막는 일은 [38장](/study/kubernetes/38-network-policy)에서 한다. `farm-dev`는 그때 다시 쓰니 이대로 둔다.

::: info 환경 변수로도 주소가 들어온다
파드 안에서 `env`를 치면 `FARM_API_SERVICE_HOST=10.96.117.248` 같은 줄이 보인다. 파드가 뜰 때 같은 네임스페이스에 있던 서비스의 주소를 kubelet이 넣어 준 것이다. [뜬 뒤에 만든 서비스는 들어오지 않고](https://kubernetes.io/docs/concepts/services-networking/service/#environment-variables), 서비스를 지웠다 다시 만들어 주소가 바뀌어도 옛 값이 남는다. 이름은 부를 때마다 새로 물으므로 이런 일이 없다.
:::

## 3. 바깥 이름을 부를 때의 헛걸음

개발자가 시험하려던 새 기능은 바깥의 날씨 API를 부르는 것이다. 검색 목록은 클러스터 안의 이름을 위한 것이니, 바깥 이름은 붙이는 것 없이 바로 물으면 될 것이다. 정말 그런지 `www.kubernetes.io`를 날씨 API인 셈 치고 물어본다. `+search`는 앱처럼 검색 목록을 쓰라는 뜻이고, `+showsearch`는 도중에 물은 것까지 보이라는 뜻이다. 긴 출력에서 물은 이름과 답만 골랐다.

```bash
kubectl exec dig -- dig +search +showsearch www.kubernetes.io | grep -E 'status:|IN.A$'
```

```text
;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 17229
;www.kubernetes.io.farm.svc.cluster.local. IN A
;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 51776
;www.kubernetes.io.svc.cluster.local. IN  A
;; ->>HEADER<<- opcode: QUERY, status: NXDOMAIN, id: 54676
;www.kubernetes.io.cluster.local. IN      A
;; ->>HEADER<<- opcode: QUERY, status: NOERROR, id: 2247
;www.kubernetes.io.             IN        A
```

`NXDOMAIN`은 그런 이름이 없다는 답이다. 세 번 헛걸음하고 네 번째에야 진짜 이름을 물었다.

까닭은 아직 읽지 않은 셋째 줄, `options ndots:5`에 있다. 이름에 든 점이 다섯 개보다 적으면 덜 적은 이름으로 보고 검색 목록부터 붙여 보라는 설정이다. `www.kubernetes.io`에는 점이 둘뿐이라 여기에 걸린다. 다섯이나 되는 까닭은 클러스터 안에서 쓰는 긴 이름을 [`cluster.local` 없이도 부를 수 있게](https://github.com/kubernetes/kubernetes/issues/33554#issuecomment-266251056) 하려는 것이다. 가장 긴 것은 포트까지 이름으로 묻는 `_http._tcp.farm-api.farm.svc` 같은 이름인데 점이 넷이다. 이것까지 덜 적은 이름으로 보려면 다섯이어야 한다.

앱에서는 한 번이 두 번이 된다. 프로그램은 보통 IPv4 주소(`A`)와 IPv6 주소(`AAAA`)를 함께 묻는다. 이름이 넷이니 모두 여덟 번이다.

![www.kubernetes.io 하나를 풀려고 검색 목록을 붙인 이름 셋을 헛되이 묻고 네 번째에 답을 얻는 모습](/images/study-kubernetes/35-ndots-light.png)
![www.kubernetes.io 하나를 풀려고 검색 목록을 붙인 이름 셋을 헛되이 묻고 네 번째에 답을 얻는 모습](/images/study-kubernetes/35-ndots-dark.png)

부르는 이름에 따라 얼마나 달라지는지 farm-api의 이미지에서 세어 보았다. 세는 법은 4절에 있다. 오른쪽은 `ndots`를 2로 낮췄을 때의 수다.

| 부른 이름 | `ndots:5` | `ndots:2` |
|---|---:|---:|
| `farm-api` | 2 | 2 |
| `farm-api.farm` | 4 | 4 |
| farm-api의 전체 이름 | 8 | 2 |
| 전체 이름 끝에 점 하나 | 2 | 2 |
| `www.kubernetes.io` | 8 | 2 |
| `www.kubernetes.io.` | 2 | 2 |

셋째 줄이 뜻밖이다. `farm-api.farm.svc.cluster.local`이라고 다 적어 주면 빠를 것 같은데 가장 많이 묻는다. 점이 넷이라 이것도 덜 적은 이름으로 보인다. 여기서 끝난 이름이라고 알려 주려면 맨 끝에 점을 하나 더 찍어야 한다. 이렇게 끝까지 적은 이름을 **FQDN**(fully qualified domain name)이라고 한다. 클러스터 안의 것을 부를 때는 짧은 이름이 가장 적게 묻고 읽기도 쉽다.

### 고쳐야 할 때와 고치는 법

여덟 번이라고 해서 느린 것은 아니다. farm-api에서 쉰 번씩 풀어 평균을 내 보니 `www.kubernetes.io`는 1밀리초, 끝에 점을 찍은 것은 0.2밀리초가 걸렸다. 웬만한 앱이라면 그냥 둔다. 문제가 되는 것은 바깥 API를 초마다 수백 번씩 부르면서 부를 때마다 이름을 새로 묻는 앱이다. CoreDNS는 모두가 함께 쓰는 서버라, 이런 앱 하나가 질의를 여덟 배로 보내면 다른 앱의 이름까지 늦게 풀린다.

그럴 때는 먼저 연결을 이어 쓰게 고친다. 맺어 둔 연결로 보내는 요청은 이름을 다시 묻지 않는다. 그것으로 모자라면 바깥 이름의 끝에 점을 찍거나, 그 앱의 `ndots`만 2로 낮춘다. 디플로이먼트의 파드 틀에 이렇게 적는다.

```yaml
    spec:
      dnsConfig:
        options:
          - name: ndots
            value: "2"          # 점이 둘 이상이면 적힌 그대로 먼저 묻는다
      containers:
        # …
```

표의 오른쪽 열이 이 설정이다. 바깥 이름은 대개 점이 둘 이상이라 곧바로 묻고, `farm-api.farm`처럼 점이 하나인 이름은 지금까지처럼 검색 목록을 쓴다.

::: warning 1로 낮추면 알파인에서는 옆방의 이름이 풀리지 않는다
`ndots:1`이면 `farm-api.farm`도 바깥 이름으로 보고 먼저 밖에 묻는다. 없다는 답을 받은 다음이 이미지마다 다르다. 데비안 계열 이미지에 든 glibc는 검색 목록을 붙여 다시 묻지만, 알파인의 musl은 거기서 포기한다. 알파인으로 구운 farm-api에서 해 보니 `farm-api.farm`은 물론 `DB_HOST`에 적은 `farm-db-0.farm-db`도 풀리지 않았다. `ndots:2`에서도 점이 둘인 `farm-db-0.farm-db.farm`은 같은 까닭으로 풀리지 않으니, 이런 이름은 전체를 다 적는다.
:::

## 4. CoreDNS 들여다보기

지금까지는 묻는 쪽만 보았다. 이번에는 답하는 쪽이 무엇을 보고 답하는지 설정을 열어 본다. 설정 파일의 이름은 `Corefile`이고 컨피그맵에 담겨 있다. 상태를 알리는 줄처럼 이 이야기와 상관없는 것은 덜어 냈다.

```bash
kubectl get configmap coredns -n kube-system -o jsonpath='{.data.Corefile}'
```

```text
.:53 {
    errors
    …
    kubernetes cluster.local in-addr.arpa ip6.arpa {
       …
    }
    …
    forward . /etc/resolv.conf {
       …
    }
    cache 30 {
       disable success cluster.local
       disable denial cluster.local
    }
    …
}
```

한 줄이 기능 하나이고, 이름에 따라 맡는 줄이 갈린다. `cluster.local`로 끝나는 이름은 `kubernetes` 줄이 맡아, API 서버에서 본 목록으로 직접 답한다. 같은 줄의 `in-addr.arpa`와 `ip6.arpa`는 거꾸로 주소를 주고 이름을 물을 때 쓰는 이름이다. 그 밖의 이름은 `forward` 줄이 다른 DNS 서버로 넘긴다. 여기 적힌 `/etc/resolv.conf`는 노드에서 물려받은 것이라, 결국 노드가 쓰는 DNS 서버에게 묻는 셈이다. 안쪽 이름은 풀리는데 바깥 이름만 안 풀린다면 이 줄이 가리키는 곳을 본다. `cache`는 답을 30초 동안 기억해 두라는 줄이다. 그 안의 `disable` 두 줄이 `cluster.local`은 빼라고 하므로, 기억하는 것은 바깥 이름의 답뿐이다.

없는 줄도 하나 눈에 띈다. 누가 무엇을 물었는지 남기는 `log`가 없다. 한 낱말만 더하면 되지만 연습으로 고칠 파일은 아니다. 클러스터의 모든 파드가 이 서버에 묻고 있으니, 손이 미끄러지면 모든 앱에서 이름이 풀리지 않는다. 대신 `farm`에 하나를 더 띄워 거기에 `log`를 켠다. `my-coredns.yaml`을 설정부터 적는다.

```yaml
# my-coredns.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: my-coredns
data:
  Corefile: |
    .:53 {
        log                             # 질의마다 한 줄씩 남긴다
        errors
        kubernetes cluster.local
        forward . /etc/resolv.conf
    }
```

이 설정을 읽을 파드와 그 앞의 서비스는 늘 보던 모양이라 접어 두었다. 바로 아래에 이어 적는다.

::: details my-coredns.yaml의 나머지
```yaml
---
apiVersion: v1
kind: Pod
metadata:
  name: my-coredns
  labels:
    app: my-coredns
spec:
  serviceAccountName: my-coredns
  dnsPolicy: Default                    # 노드의 resolv.conf를 물려받는다
  containers:
    - name: coredns
      image: registry.k8s.io/coredns/coredns:v1.14.6
      args: [-conf, /etc/coredns/Corefile]
      volumeMounts:
        - name: conf
          mountPath: /etc/coredns
  volumes:
    - name: conf
      configMap:
        name: my-coredns
---
apiVersion: v1
kind: Service
metadata:
  name: my-coredns
spec:
  selector:
    app: my-coredns
  ports:
    - port: 53
      protocol: UDP                     # DNS는 주로 UDP로 묻는다
```
:::

CoreDNS는 API 서버에서 서비스 목록을 읽어야 답할 수 있다. 아래의 첫 두 줄은 그 목록을 읽어도 되는 신분을 만들어 주는 명령이고, 뜻은 [43장](/study/kubernetes/43-auth-rbac)과 [44장](/study/kubernetes/44-service-accounts)에서 푼다.

```bash
kubectl create serviceaccount my-coredns
kubectl create clusterrolebinding my-coredns --clusterrole=system:coredns --serviceaccount=farm:my-coredns
kubectl apply -f my-coredns.yaml
kubectl wait --for=condition=Ready pod/my-coredns
kubectl get service my-coredns
```

```text
…
pod/my-coredns condition met

NAME         TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE
my-coredns   ClusterIP   10.96.240.169   <none>        53/UDP    0s
```

이 서버에 묻는 파드도 있어야 한다. kubelet이 적어 주는 `resolv.conf`는 늘 `10.96.0.10`을 가리키므로, `dnsPolicy: None`으로 그 일을 그만두게 하고 `dnsConfig`에 직접 적는다. `nameservers`에는 방금 나온 자기 화면의 주소를 넣는다.

```yaml
# asker.yaml
apiVersion: v1
kind: Pod
metadata:
  name: asker
spec:
  dnsPolicy: None                       # 쿠버네티스가 적어 주지 않는다
  dnsConfig:                            # 대신 여기 적은 대로 만든다
    nameservers: [10.96.240.169]
    searches: [farm.svc.cluster.local, svc.cluster.local, cluster.local]
    options:
      - name: ndots
        value: "5"
  containers:
    - name: api
      image: farm-api:2.0
```

띄운 다음 바깥 이름을 한 번 풀고 로그를 본다. `getaddrinfo`는 앱이 이름을 풀 때 부르는 함수다.

```bash
kubectl apply -f asker.yaml
kubectl wait --for=condition=Ready pod/asker
kubectl exec asker -- python -c "import socket; socket.getaddrinfo('www.kubernetes.io', 443)"
kubectl logs my-coredns
```

```text
…
[INFO] 10.244.1.227:40316 … "AAAA IN www.kubernetes.io.farm.svc.cluster.local. …" NXDOMAIN … 0.000184189s
[INFO] 10.244.1.227:40316 … "A IN www.kubernetes.io.farm.svc.cluster.local. …" NXDOMAIN … 0.000176898s
[INFO] 10.244.1.227:44130 … "AAAA IN www.kubernetes.io.svc.cluster.local. …" NXDOMAIN … 0.000021415s
[INFO] 10.244.1.227:44130 … "A IN www.kubernetes.io.svc.cluster.local. …" NXDOMAIN … 0.00001179s
[INFO] 10.244.1.227:51313 … "AAAA IN www.kubernetes.io.cluster.local. …" NXDOMAIN … 0.000043204s
[INFO] 10.244.1.227:51313 … "A IN www.kubernetes.io.cluster.local. …" NXDOMAIN … 0.000055703s
[INFO] 10.244.1.227:60007 … "AAAA IN www.kubernetes.io. …" NOERROR … 0.001133753s
[INFO] 10.244.1.227:60007 … "A IN www.kubernetes.io. …" NOERROR … 0.003751723s
```

3절에서 셈한 여덟 번이 그대로 찍혔다. 왼쪽부터 물은 파드의 주소, 물은 것의 종류와 이름, 답, 걸린 시간이다. 앞의 여섯은 손에 든 목록만 보면 되니 0.0002초가 안 걸렸고, 바깥에 물어본 끝의 둘만 1밀리초를 넘겼다. 3절의 표도 이 로그의 줄을 세어 만든 것이다. 어느 앱이 무엇을 그렇게 많이 묻는지 찾을 때도 같은 줄을 본다.

클러스터가 커져 CoreDNS가 붐비면 이 길을 짧게 줄이는 방법도 있다. [NodeLocal DNSCache](https://kubernetes.io/docs/tasks/administer-cluster/nodelocaldns/)는 노드마다 답을 기억하는 작은 DNS 서버를 데몬셋으로 둔다. 파드는 같은 노드에서 답을 받고, 모르는 것만 CoreDNS까지 간다.

## 5. 이름이 안 풀릴 때

이름이 안 풀린다는 말에는 두 가지가 섞여 있다. 하나는 그런 이름이 없다는 답을 받은 것이고, 다른 하나는 아무 답도 받지 못한 것이다. `asker`에서 둘 다 만들어 보자. 먼저 `farm-web`을 잘못 적은 이름을 풀고, 그다음 `my-coredns`를 지워 물어볼 곳을 없앤 뒤 맞는 이름을 푼다.

```bash
kubectl exec asker -- python -c "import socket; socket.getaddrinfo('farm-wbe', 80)"
kubectl delete pod my-coredns
kubectl exec asker -- python -c "import socket; socket.getaddrinfo('farm-api', 80)"
```

```text
…
socket.gaierror: [Errno -2] Name does not resolve

pod "my-coredns" deleted from farm namespace

…
socket.gaierror: [Errno -3] Try again
```

앞의 것은 바로 나왔고, 뒤의 것은 5초를 기다린 끝에 나왔다. 이름은 맞게 적었는데도 풀리지 않았고, 말은 "다시 해 보라"로 바뀌었다. 34장에서 거절과 시간 초과를 가르던 것과 닮은 갈림길이다. 다만 프로그램마다 쓰는 말이 다르니 짝을 알아 두면 좋다.

| 부르는 쪽 | 없는 이름 | 답이 없음 |
|---|---|---|
| 알파인의 파이썬 | `Name does not resolve` | `Try again` |
| 데비안의 `psql` | `Name or service not known` | `Temporary failure in name resolution` |
| `wget`(busybox) | `bad address`, 바로 | `bad address`, 5초쯤 뒤 |

busybox의 `wget`은 두 경우에 같은 말을 하므로 걸린 시간으로 가른다.

![이름이 안 풀릴 때 바로 실패하면 이름과 네임스페이스와 헤드리스의 파드를, 몇 초 뒤 실패하면 resolv.conf부터 네트워크 폴리시까지 차례로 보는 갈림길](/images/study-kubernetes/35-checklist-light.png)
![이름이 안 풀릴 때 바로 실패하면 이름과 네임스페이스와 헤드리스의 파드를, 몇 초 뒤 실패하면 resolv.conf부터 네트워크 폴리시까지 차례로 보는 갈림길](/images/study-kubernetes/35-checklist-dark.png)

바로 실패했다면 DNS는 제 할 일을 한 것이니 이름을 본다. 오타가 아니라면 1절처럼 네임스페이스를 빠뜨렸기 쉽다. `kubectl get service -A | grep farm-db`로 어느 방에 있는지 찾는다. 헤드리스 서비스라면 하나를 더 의심한다. 보통 서비스는 파드가 없어도 이름이 풀리지만, 헤드리스는 답할 주소가 파드의 것뿐이다. farm-db를 0으로 줄였더니 `farm-db`도 `farm-db-0.farm-db`도 없는 이름이 되었다. 이름이 틀린 것이 아니라 데이터베이스가 내려간 것이다.

몇 초 뒤에 실패했다면 물어보러 가는 길을 앞에서부터 짚는다.

1. 파드의 `/etc/resolv.conf`를 연다. `nameserver`가 `kube-dns` 서비스의 주소와 같아야 한다.
2. `kubectl get pods -n kube-system -l k8s-app=kube-dns`로 CoreDNS가 떠 있는지 본다.
3. `kubectl logs -n kube-system -l k8s-app=kube-dns`에 오류가 쌓이는지 본다. `log`가 없어도 `errors` 줄이 있어 고장은 남는다.
4. `kubectl get endpointslices -n kube-system -l kubernetes.io/service-name=kube-dns`로 서비스 뒤에 주소가 있는지 본다.
5. 여기까지 멀쩡한데 한 네임스페이스나 한 노드에서만 안 된다면 가는 길이 막힌 것이다. 네트워크 폴리시나 노드의 방화벽을 본다. [EKS의 한 노드 그룹에서만 이름이 안 풀리던 일](/posts/infra/2025-01-24-eksdnsresolve)이 그런 예다.

1번에서 `nameserver`가 다르게 나오는 파드가 있다. 노드의 네트워크를 그대로 쓰는 `hostNetwork: true`인 파드다. 이런 파드는 노드의 `resolv.conf`를 물려받아 바깥 이름만 알고 `farm-api`는 모른다. 클러스터의 이름까지 쓰게 하려면 `dnsPolicy: ClusterFirstWithHostNet`을 적는다. 이것까지 `dnsPolicy`의 값은 [네 가지](https://kubernetes.io/docs/concepts/services-networking/dns-pod-service/#pod-s-dns-policy)다.

- `ClusterFirst`: 적지 않으면 이것이다. CoreDNS에 묻는다.
- `ClusterFirstWithHostNet`: 노드의 네트워크를 쓰는 파드도 CoreDNS에 묻게 한다.
- `Default`: 노드의 `resolv.conf`를 물려받는다. 이름과 달리 기본값이 아니다.
- `None`: `dnsConfig`에 적은 것만 쓴다.

확인이 끝났으면 이 장에서 띄운 것을 치운다. `farm-dev`만 남긴다.

```bash
kubectl delete pod dig asker
kubectl delete service,configmap,serviceaccount my-coredns
kubectl delete clusterrolebinding my-coredns
```

::: tip 핵심 정리
- 짧은 이름이 통하는 것은 kubelet이 파드마다 적어 준 `/etc/resolv.conf`의 검색 목록 덕분이다. 목록은 그 파드의 네임스페이스로 시작한다.
- 같은 방이면 `farm-api`, 다른 방이면 `farm-api.farm`이라고 부른다. 보통 서비스는 서비스의 주소로, 헤드리스는 준비된 파드의 주소로 풀린다.
- 이름이 풀리는 것과 길이 열린 것은 다르다. 네임스페이스는 이름만 나눈다.
- `ndots:5` 때문에 바깥 이름과 끝에 점이 없는 전체 이름은 여덟 번 묻는다. 줄여야 한다면 연결을 이어 쓰고, 끝에 점을 찍거나 그 앱의 `ndots`를 2로 낮춘다. 1로는 낮추지 않는다.
- 바로 실패하면 이름과 네임스페이스를, 몇 초 뒤에 실패하면 `resolv.conf`, CoreDNS, 가는 길의 차례로 본다.
:::

## 문제로 확인하기

::: quiz 확인
`stats` 네임스페이스에 뜬 파드가 `farm-api.farm`을 부른다. `resolv.conf`는 kubelet이 적어 준 그대로다. CoreDNS가 가장 먼저 받는 이름을 끝의 점을 빼고 적어라.

답: farm-api.farm.stats.svc.cluster.local

검색 목록의 첫 번째는 부르는 파드의 네임스페이스로 시작하므로 `stats.svc.cluster.local`이 붙는다. 그런 이름은 없으니 `NXDOMAIN`을 받고, 두 번째인 `svc.cluster.local`을 붙여 `farm-api.farm.svc.cluster.local`을 묻는다. 여기서 답을 얻는다.

곧바로 두 번째 이름을 묻는다고 생각하기 쉽지만, 파드는 `farm`이 네임스페이스인지 서비스 이름의 일부인지 모른다. 그저 목록에 적힌 차례로 붙여 볼 뿐이다.
:::

::: quiz 확인
클라우드의 노드는 자기 검색 도메인을 하나 갖고 있고, kubelet은 그것을 파드의 목록 끝에 더해 준다. 이런 파드에서 앱이 `api.weather.example`의 IPv4와 IPv6 주소를 함께 물으면 질의는 모두 몇 번 나가는가? 이름은 있는 이름이다.

```text
search farm.svc.cluster.local svc.cluster.local cluster.local corp.internal
nameserver 10.96.0.10
options ndots:5
```

답: 10 | 10번 | 열 번 | 열

점이 둘이라 다섯보다 적으니 목록의 네 가지를 먼저 붙여 본다. 넷 다 헛걸음이고 다섯 번째에 적힌 그대로 묻는다. 이름 다섯에 종류가 둘이니 열 번이다.

검색 목록이 길어질수록 헛걸음이 늘어난다. 이름 끝에 점을 찍어 `api.weather.example.`로 적으면 목록의 길이와 상관없이 두 번으로 끝난다.
:::

::: quiz 확인
노드마다 하나씩 도는 수집기 데몬셋을 `hostNetwork: true`로 올렸더니, `http://farm-api.farm`을 부르다가 이름을 풀지 못한다. 다른 파드에서는 같은 이름이 잘 풀린다. 수집기 파드의 파일은 이렇다. 무엇을 고치면 되는가?

```text
nameserver 192.168.5.2
options ndots:0
```

1. `kubectl rollout restart`로 CoreDNS를 다시 띄운다
2. 이름을 `farm-api.farm.svc.cluster.local`로 끝까지 적는다
3. 파드의 틀에 `ndots`를 5로 적는다
4. 파드의 틀에 `dnsPolicy: ClusterFirstWithHostNet`을 적는다

답: 4

`nameserver`가 클러스터의 DNS가 아니라 노드가 쓰는 서버를 가리킨다. 노드의 네트워크를 쓰는 파드는 따로 적지 않으면 노드의 파일을 물려받는다. `ClusterFirstWithHostNet`을 적으면 `10.96.0.10`과 검색 목록이 들어온다.

이름을 끝까지 적어도 묻는 곳이 그대로라 소용이 없다. 바깥의 DNS 서버는 `cluster.local`을 모른다. `ndots`도 같은 까닭으로 답이 아니다. 다른 파드에서 잘 풀리니 CoreDNS는 멀쩡하다.
:::

## 다음 챕터

[인그레스](/study/kubernetes/36-ingress)에서는 클러스터 밖의 이름으로 눈을 돌린다. `farm.saessak.example`과 `api.saessak.example`로 들어온 손님을 문 하나에서 받아 알맞은 서비스로 보낸다.
