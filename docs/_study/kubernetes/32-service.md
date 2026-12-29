---
title: "서비스: 바뀌지 않는 주소"
description: "배포할 때마다 바뀌는 파드의 주소 앞에 바뀌지 않는 주소를 세운다. 뒤에 선 파드의 목록을 읽고, 포트의 이름들을 가르고, 거절당한 접속의 까닭을 찾고, 헤드리스 서비스와 가까운 곳으로 보내기까지 해 본다."
date: 2026-12-24
tags: [쿠버네티스, 서비스, ClusterIP, 엔드포인트슬라이스, 헤드리스]
prev: /study/kubernetes/31-pod-network
next: /study/kubernetes/33-nodeport-loadbalancer
---

# 서비스: 바뀌지 않는 주소

## 면접 질문

::: details Q1. (기본) 파드의 주소로 바로 부를 수 있는데 서비스는 왜 필요한가?
파드의 주소가 오래가지 않기 때문이다. 배포하거나 노드를 비우면 파드가 새로 만들어지고, 그때마다 주소도 새로 받는다. 파드가 여럿이면 그 가운데 어디로 갈지도 부르는 쪽이 정해야 한다. 서비스는 라벨로 고른 파드들 앞에 바뀌지 않는 주소와 이름을 하나 둔다. 부르는 쪽은 그 이름만 알면 되고, 뒤의 파드가 모두 바뀌어도 고칠 것이 없다.
:::

::: details Q2. (기본) port, targetPort, containerPort, nodePort는 어떻게 다른가?
`port`는 서비스가 받는 번호이고 `targetPort`는 서비스가 넘겨줄 파드의 번호다. 앱이 실제로 듣는 번호와 맞아야 하는 것은 `targetPort`다. `containerPort`는 파드에 적어 두는 메모여서 적지 않아도 접속은 되지만, 이름을 붙여 두면 `targetPort`에 번호 대신 그 이름을 쓸 수 있다. `nodePort`는 클러스터 밖에서 들어오도록 노드마다 여는 번호다.
:::

::: details Q3. (기본) 서비스는 뒤에 어떤 파드가 있는지 어떻게 아는가?
서비스에는 셀렉터만 적혀 있고 파드의 목록은 엔드포인트슬라이스라는 다른 오브젝트에 있다. 컨트롤러가 셀렉터에 맞는 파드를 찾아 주소와 상태를 거기에 적고, 노드마다 도는 kube-proxy가 그것을 읽어 규칙을 만든다. 준비되지 않은 파드도 목록에는 남는다. `ready`가 `false`로 적혀 있어서 요청을 받지 않을 뿐이다.
:::

::: details Q4. (심화) 헤드리스 서비스는 무엇이고 언제 쓰는가?
`clusterIP: None`으로 만든, 대표 주소가 없는 서비스다. 이름을 물으면 파드들의 주소가 그대로 나온다. 데이터베이스의 원본처럼 파드 하나를 골라 불러야 할 때나, 부르는 쪽이 파드들을 다 알고 직접 나눠 보낼 때 쓴다. 가운데서 넘겨주는 것이 없으므로 `targetPort`도 듣지 않는다. 파드가 여는 번호로 불러야 하고, 받은 주소를 오래 기억하면 배포 뒤에 없는 파드를 부르게 된다.
:::

::: details Q5. (심화) 서비스를 불렀더니 Connection refused가 나온다. 무엇부터 보는가?
엔드포인트슬라이스부터 본다. 주소가 없으면 셀렉터와 파드의 라벨이 어긋난 것이다. 주소는 있는데 포트가 비었으면 `targetPort`에 적은 이름이 파드에 없는 것이다. 둘 다 있으면 `READY`를 본다. 파드가 모두 `0/1`이면 보낼 곳이 없어서 거절되고, `1/1`이면 번호가 앱이 듣는 것과 다른지 본다. 네 경우 모두 부르는 쪽에는 같은 말이 나오므로 목록을 보지 않으면 가려낼 수 없다.
:::

::: info 학습 목표
- 배포한 뒤에 파드의 주소와 서비스의 주소가 어떻게 되는지 설명할 수 있다.
- 엔드포인트슬라이스를 읽고 어느 파드가 요청을 받는지 가려낼 수 있다.
- `port`와 `targetPort`를 맞게 적고, 거절당한 접속의 까닭을 진단할 수 있다.
- 헤드리스 서비스가 필요한 때를 고르고, 어느 번호로 불러야 하는지 말할 수 있다.
- `sessionAffinity`와 `trafficDistribution`이 연결을 어디로 모으는지 비교할 수 있다.
:::

::: tip 시작하기 전에
[21장](/study/kubernetes/21-configmap-secret)에서 만든 farm-api 셋과 farm-web 둘이 떠 있으면 된다. 파드끼리 어느 노드에 있든 주소로 서로 닿는다는 것은 [31장](/study/kubernetes/31-pod-network)에서 보았다.
:::

farm-api를 새로 배포한 아침, 화면은 뜨는데 밭 목록만 나오지 않는다는 연락이 왔다. 파드는 모두 `Running`이고, farm-api를 직접 불러 보면 멀쩡히 답한다. 까닭은 farm-web의 설정에 있었다. 어제 개발자가 어디가 느린지 재 보려고 nginx의 `proxy_pass`를 farm-api 파드 하나의 주소로 바꿔 두었다가, 되돌리는 것을 잊은 것이다.

그런데 그 설정으로도 어제 저녁까지는 잘 되었다. 31장에서 확인했듯 파드의 주소는 클러스터 어디서나 통하니 틀린 주소도 아니었다. 하룻밤 사이에 달라진 것은 배포 한 번뿐이다.

## 1. 파드의 주소는 계속 바뀐다

어제부터 오늘까지를 짧게 다시 해 보자. farm-api 파드의 주소를 적어 두고, farm-web 안에서 그 주소를 바로 부른다. nginx가 하던 일과 같다.

```bash
kubectl get pods -l app=farm-api -o wide
kubectl exec deployment/farm-web -- wget -T 5 -qO- http://10.244.2.79:8080
```

```text
NAME                        READY   STATUS    …   IP             NODE              …
farm-api-589659794b-gqbtt   1/1     Running   …   10.244.2.79    saessak-worker    …
farm-api-589659794b-n2pck   1/1     Running   …   10.244.1.117   saessak-worker2   …
farm-api-589659794b-vln27   1/1     Running   …   10.244.1.116   saessak-worker2   …

{…, "version": "2.0", "pod": "farm-api-589659794b-gqbtt"}
```

첫 번째 파드가 답했다. 이제 오늘 아침의 배포를 흉내 낸다. 바꿀 것이 없어도 파드를 모두 새로 띄우는 `rollout restart`면 된다. 옛 파드는 끝내기 전에 몇 초를 더 버티니(18장), 목록에서 `Terminating`이 모두 사라진 다음 같은 주소를 다시 부른다.

```bash
kubectl rollout restart deployment/farm-api
kubectl rollout status deployment/farm-api
kubectl get pods -l app=farm-api -o wide
kubectl exec deployment/farm-web -- wget -T 5 -O- http://10.244.2.79:8080
```

```text
…
NAME                        READY   STATUS    …   IP             NODE              …
farm-api-84475d59cb-8s55b   1/1     Running   …   10.244.1.119   saessak-worker2   …
farm-api-84475d59cb-9mtkm   1/1     Running   …   10.244.2.81    saessak-worker    …
farm-api-84475d59cb-dt4mg   1/1     Running   …   10.244.1.120   saessak-worker2   …

Connecting to 10.244.2.79:8080 (10.244.2.79:8080)
wget: download timed out
command terminated with exit code 1
```

세 파드의 주소가 모두 새것이다. `10.244.2.79`를 쓰던 파드는 사라졌고, 그 주소로 보낸 말에는 답할 이가 없어 시간만 흘렀다. 시간 초과는 그래도 나은 편이다. 7장에서 farm-api가 꺼진 틈에 다른 컨테이너가 그 주소를 가져갔듯, 다른 파드가 이어받으면 엉뚱한 앱이 답을 한다.

주소가 바뀌는 때는 배포만이 아니다. 컨테이너가 죽었다가 그 자리에서 다시 뜨면 파드의 주소는 그대로지만, 파드가 새로 만들어지면 늘 바뀐다. 노드를 비우거나, HPA가 늘렸다 줄이거나, 메모리가 모자라 쫓겨났을 때가 그렇다. 새벽에도 사람 모르게 일어나는 일들이다.

그러니 파드의 주소는 적어 둘 것이 못 된다. 가게에 전화할 때를 생각해 보자. 오늘 누가 전화를 받는지는 몰라도 된다. 직원이 바뀌어도 대표 번호는 그대로이기 때문이다. 파드들 앞에도 대표 번호가 하나 있어야 한다.

## 2. 바뀌지 않는 주소와 이름

그 대표 번호를 맡는 것이 12장에서 `farm-api.yaml` 끝에 적어 둔 서비스다. 배포가 끝난 지금 서비스의 주소를 본다.

```bash
kubectl get service farm-api
kubectl exec deployment/farm-web -- wget -qO- http://farm-api
```

```text
NAME       TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE
farm-api   ClusterIP   10.96.166.63   <none>        80/TCP    48s

{…, "version": "2.0", "pod": "farm-api-84475d59cb-9mtkm"}
```

배포 전에 보았을 때도 `10.96.166.63`이었다. 뒤의 파드가 셋 다 바뀌는 동안 이 주소는 그대로였고, 이름으로 부르니 새 파드가 답했다. `TYPE`에 적힌 **ClusterIP**는 클러스터 안에서만 통하는 주소라는 뜻이다. 매니페스트에 `type`을 적지 않으면 이것이 된다. 밖에서 부를 수 있는 종류는 [다음 장](/study/kubernetes/33-nodeport-loadbalancer)에서 본다.

![배포 전과 뒤에 서비스의 주소는 같고 파드 셋의 주소는 모두 바뀌어, 파드를 주소로 바로 부르던 길만 끊긴 모습](/images/study-kubernetes/32-stable-address-light.png)
![배포 전과 뒤에 서비스의 주소는 같고 파드 셋의 주소는 모두 바뀌어, 파드를 주소로 바로 부르던 길만 끊긴 모습](/images/study-kubernetes/32-stable-address-dark.png)

왼쪽과 오른쪽에서 달라진 것은 맨 아래 줄뿐이다. 가운데의 서비스를 거친 길은 새 파드로 이어졌고, 주황 점선으로 바로 가던 길은 빈자리에 닿았다. 개발자의 설정이 이 점선이었다.

서비스의 주소는 서비스를 만들 때 하나 떼어 주고, 서비스를 지울 때까지 바꾸지 않는다. 떼어 주는 묶음도 파드와 다르다. 이 클러스터에서 파드는 `10.244`로, 서비스는 `10.96`으로 시작하는 주소를 받는다. `kubectl get servicecidr`를 치면 서비스에 줄 주소의 범위인 `10.96.0.0/16`이 나온다. 이상한 점이 하나 있기는 하다. 노드를 다 뒤져도 이 주소를 가진 랜카드는 나오지 않는다. 주인 없는 주소로 보낸 말이 어떻게 파드에 닿는지는 [34장](/study/kubernetes/34-kube-proxy)에서 따라가 본다.

그래도 매니페스트나 설정에는 주소가 아니라 이름을 적는다. `farm-api`라는 이름을 `10.96.166.63`으로 바꿔 주는 일은 클러스터의 DNS가 한다([35장](/study/kubernetes/35-cluster-dns)). 주소는 클러스터마다 다르지만 이름은 어느 클러스터에 올려도 같다. 7장에서는 이름이 도커 한 대 안에서만 통했는데, 여기서는 어느 노드에 있는 파드든 이 이름으로 부른다.

::: warning 서비스를 지웠다 다시 만들면 주소가 바뀐다
이름까지 같으니 괜찮아 보이지만 그렇지 않다. `kubectl delete service farm-api`를 치고 곧바로 다시 넣었더니 주소가 `10.96.13.178`로 바뀌었다. 새로 부르는 `wget`은 잘 되는데 farm-web의 밭 목록은 시간 초과가 났다. nginx는 뜰 때 이름을 한 번 풀고 그 주소를 계속 쓰기 때문이다. `kubectl rollout restart deployment/farm-web`으로 다시 띄우고 나서야 돌아왔다. 이렇게 이름을 한 번만 푸는 프로그램이 적지 않다. 고칠 것이 있으면 지우지 말고 파일을 고쳐 `apply`한다.
:::

## 3. 뒤에 누가 있나

서비스는 새 파드 셋을 어떻게 알았을까. 서비스 자체에는 `app: farm-api`라는 라벨을 찾으라는 셀렉터만 적혀 있다. 찾아낸 결과는 다른 오브젝트에 적힌다. **엔드포인트슬라이스**(EndpointSlice)라고 하고, 어느 서비스의 것인지는 라벨에 적혀 있다.

```bash
kubectl get endpointslices -l kubernetes.io/service-name=farm-api
```

```text
NAME             ADDRESSTYPE   PORTS   ENDPOINTS                               AGE
farm-api-79276   IPv4          8080    10.244.1.119,10.244.2.81,10.244.1.120   12s
```

1절에서 본 새 파드의 주소 셋과 포트가 있다. 우리는 만든 적이 없다. 13장에서 본 컨트롤러 매니저 안에 이 목록만 맡은 컨트롤러가 있어서, 파드가 생기고 사라질 때마다 고쳐 적는다. 그러면 노드마다 도는 kube-proxy가 바뀐 목록을 보고 자기 노드의 규칙을 고친다. 배포하는 동안 우리가 아무것도 하지 않은 까닭이 여기에 있다.

이름에 조각(slice)이라는 말이 붙은 것은 나눠 적기 때문이다. 파드가 수천 개인 서비스에서 하나가 바뀔 때마다 긴 목록을 노드마다 새로 보내면 부담이 크다. 그래서 한 장에 [100개까지만](https://kubernetes.io/docs/concepts/services-networking/endpoint-slices/) 적고 넘치면 새 장을 만든다. 옛 글에 나오는 `kubectl get endpoints`는 한 장에 모두 적던 시절의 것이고, 1.33부터 [쓰지 말라는 경고](https://kubernetes.io/docs/concepts/services-networking/service/#endpoints)가 나온다.

### 준비되지 않은 파드

라벨만 맞으면 다 요청을 받을까. 같은 라벨을 달았지만 10분 뒤에야 답하기 시작하는 파드를 하나 세워 본다.

```yaml
# slow.yaml
apiVersion: v1
kind: Pod
metadata:
  name: slow
  labels:
    app: farm-api          # 서비스가 찾는 라벨
spec:
  containers:
    - name: api
      image: farm-api:2.0
      env:
        - name: START_DELAY
          value: "600"     # 10분 뒤에야 답하기 시작한다
      readinessProbe:
        httpGet:
          path: /readyz
          port: 8080
```

```bash
kubectl apply -f slow.yaml
kubectl wait --for=jsonpath='{.status.phase}'=Running pod/slow
kubectl get pod slow
kubectl get endpointslices -l kubernetes.io/service-name=farm-api
```

```text
…
NAME   READY   STATUS    RESTARTS   AGE
slow   0/1     Running   0          3s

NAME             ADDRESSTYPE   PORTS   ENDPOINTS                                           AGE
farm-api-79276   IPv4          8080    10.244.1.119,10.244.2.81,10.244.1.120 + 1 more...   15s
```

`+ 1 more...`가 붙었다. 준비되지 않은 `slow`도 목록에 들어간 것이다. 그런데 farm-web에서 스무 번을 불러 답한 파드를 세어 보면 `slow`는 한 번도 나오지 않는다.

```bash
kubectl exec deployment/farm-web -- sh -c 'for i in $(seq 20); do wget -qO- http://farm-api; done' | grep -o 'farm-api-[a-z0-9-]*\|slow' | sort | uniq -c
```

```text
   9 farm-api-84475d59cb-8s55b
   7 farm-api-84475d59cb-9mtkm
   4 farm-api-84475d59cb-dt4mg
```

목록을 `-o yaml`로 펼쳐 `slow`의 자리를 찾아보면 주소 옆에 상태가 함께 적혀 있다.

```text
  - addresses:
    - 10.244.2.87
    conditions:
      ready: false
      serving: false
      terminating: false
    nodeName: saessak-worker
    targetRef:
      kind: Pod
      name: slow
      …
```

`ready`가 `false`다. 19장의 readiness 프로브가 통과하면 이 자리가 `true`로 바뀐다. 준비된 파드가 하나라도 있으면 kube-proxy는 `true`인 것만 규칙에 넣는다.

![라벨이 맞는 파드 넷이 모두 엔드포인트슬라이스에 적히지만 노드의 규칙에는 준비된 셋만 들어가는 모습](/images/study-kubernetes/32-ready-list-light.png)
![라벨이 맞는 파드 넷이 모두 엔드포인트슬라이스에 적히지만 노드의 규칙에는 준비된 셋만 들어가는 모습](/images/study-kubernetes/32-ready-list-dark.png)

두 칸을 차례로 지나는 셈이다. 라벨이 맞으면 가운데 목록에 적히고, 준비까지 되어야 오른쪽 규칙으로 넘어간다. 그래서 `ENDPOINTS`에 주소가 보인다는 것만으로는 요청을 받는다고 말할 수 없다. 준비된 것만 보고 싶으면 `kubectl describe service farm-api`의 `Endpoints:` 줄을 본다. 거기에는 셋만 나온다.

나머지 두 칸은 파드가 끝날 때 쓰인다. 18장에서 파드가 지워지기 시작하면 서비스의 목록에서 빠진다고 했다. 정확히는 `terminating`이 `true`, `ready`가 `false`가 되어 규칙에서 먼저 빠지고, 파드가 정말 사라지면 줄이 지워진다. `serving`은 끝나는 중이어도 아직 답은 하고 있는지를 적는 칸이다. 준비된 파드가 하나도 남지 않으면 kube-proxy는 이 칸을 보고, 끝나는 중이지만 아직 답하는 파드로 보낸다. 다 보았으면 `kubectl delete pod slow`로 치운다.

## 4. 포트의 이름들

서비스 매니페스트에는 번호가 둘 나온다. 12장에서 `port: 80`, `targetPort: 8080`이라고 적었다. 파드에 적는 `containerPort`와 다음 장에 나올 `nodePort`까지 넷이 비슷한 이름을 달고 있어 헷갈리기 쉽다. 요청이 지나가는 순서로 늘어놓으면 자리가 잡힌다.

- `nodePort`: 클러스터 밖에서 노드를 두드릴 때의 번호. 다음 장에서 쓴다.
- `port`: 서비스가 받는 번호. `http://farm-api`라고 부르면 80번이다.
- `targetPort`: 서비스가 넘겨줄 파드의 번호. 앱이 듣는 번호와 같아야 한다. 적지 않으면 `port`와 같은 것으로 친다.
- `containerPort`: 파드에 적어 두는 메모. 17장에서 보았듯 적지 않아도 접속은 된다.

앞의 셋은 틀리면 접속이 안 되고, 마지막 하나는 없어도 된다. 그런데도 `containerPort`를 적는 까닭은 이름을 붙일 수 있어서다.

### 번호 대신 이름

개발자가 farm-api가 듣는 번호를 8080에서 9090으로 바꾸고 싶어 한다. 앱과 서비스를 한꺼번에 고쳐 넣으면 될 것 같지만, 롤아웃하는 동안에는 8080을 듣는 옛 파드와 9090을 듣는 새 파드가 함께 떠 있다. 서비스에 어느 번호를 적든 한쪽은 틀린다. 실제로 한 번에 바꾸면서 farm-web에서 계속 불러 보니 173번 가운데 44번이 거절당했다.

파드마다 번호가 달라도 같은 이름으로 부르면 이 문제가 풀린다. 파드의 포트에 `http`라는 이름을 붙이고, 서비스에는 번호 대신 그 이름을 적는다. 순서가 있다. 이름이 없는 파드에 이름으로 넘기라고 하면 보낼 곳이 없어지므로 파드 쪽을 먼저 바꾼다. `farm-api.yaml`의 디플로이먼트를 이렇게 고쳐 넣고 롤아웃이 끝나기를 기다린다.

```yaml
          image: farm-api:2.0
          ports:
            - name: http               # 이 포트를 http라고 부른다
              containerPort: 8080
          # …
          readinessProbe:
            httpGet:
              path: /readyz
              port: http               # 프로브에도 이름을 쓸 수 있다
```

그다음 서비스의 `targetPort: 8080`을 `targetPort: http`로 고쳐 다시 넣는다. 여기까지는 겉으로 달라지는 것이 없다. 이제 번호를 바꾼다. `containerPort`를 9090으로 고치고, 앱에도 환경 변수 `PORT`로 `"9090"`을 알려 준다. 넣고 나서 5초쯤 뒤, 새 파드와 옛 파드가 함께 떠 있을 때 목록을 본다.

```bash
kubectl apply -f farm-api.yaml
sleep 5
kubectl get endpointslices -l kubernetes.io/service-name=farm-api
```

```text
…
NAME             ADDRESSTYPE   PORTS   ENDPOINTS                               AGE
farm-api-tzqxn   IPv4          9090    10.244.1.126,10.244.2.89                5s
farm-api-v2dwp   IPv4          8080    10.244.1.124,10.244.2.88,10.244.1.125   20s
```

목록이 두 장이 되었다. 한 장에 적은 포트는 거기에 든 주소 모두에 걸리므로, 번호가 다른 파드를 나눠 적은 것이다. 새 파드에게는 9090번으로, 옛 파드에게는 8080번으로 간다.

![farm-web이 80번으로 부르면 서비스가 http라는 이름을 옛 파드에서는 8080, 새 파드에서는 9090으로 풀어 넘기는 모습](/images/study-kubernetes/32-ports-light.png)
![farm-web이 80번으로 부르면 서비스가 http라는 이름을 옛 파드에서는 8080, 새 파드에서는 9090으로 풀어 넘기는 모습](/images/study-kubernetes/32-ports-dark.png)

부르는 쪽은 여전히 80번만 안다. 이번에도 바꾸는 동안 189번을 불렀는데 거절은 하나도 없었다. 시험은 끝났으니 `farm-api.yaml`을 처음 모양으로 되돌려 넣는다. 다음 장부터는 번호로 적은 것을 그대로 쓴다.

### 잘못 적으면 모두 같은 말을 한다

셀렉터와 포트는 손으로 적는 글자라서 틀리기 쉽다. 틀리면 어떻게 보이는지 미리 봐 두자. `wrong.yaml`에 서비스 셋을 적는데, 저마다 한 군데씩 틀렸다.

::: details wrong.yaml 전체
```yaml
apiVersion: v1
kind: Service
metadata:
  name: wrong-label
spec:
  selector:
    app: farm-apii         # 라벨의 오타
  ports:
    - port: 80
      targetPort: 8080
---
apiVersion: v1
kind: Service
metadata:
  name: wrong-name
spec:
  selector:
    app: farm-api
  ports:
    - port: 80
      targetPort: web      # 파드에 없는 포트 이름
---
apiVersion: v1
kind: Service
metadata:
  name: wrong-number
spec:
  selector:
    app: farm-api
  ports:
    - port: 80
      targetPort: 9999     # 아무도 듣지 않는 번호
```
:::

```bash
kubectl apply -f wrong.yaml
kubectl exec deployment/farm-web -- wget -T 5 -O- http://wrong-label
```

```text
…
Connecting to wrong-label (10.96.233.157:80)
wget: can't connect to remote host (10.96.233.157): Connection refused
command terminated with exit code 1
```

`apply`는 셋 다 군말 없이 받아 주었고, `wrong-name`과 `wrong-number`를 불러도 똑같이 `Connection refused`가 나온다. 부르는 쪽의 말만으로는 무엇이 틀렸는지 알 수 없다. 목록을 보면 갈린다.

```bash
kubectl get endpointslices
```

```text
NAME                 ADDRESSTYPE   PORTS     ENDPOINTS                                AGE
…
wrong-label-sn9n6    IPv4          <unset>   <unset>                                  6s
wrong-name-vtkq9     IPv4          <unset>   10.244.2.112,10.244.2.111,10.244.1.144   6s
wrong-number-wttms   IPv4          9999      10.244.2.111,10.244.1.144,10.244.2.112   6s
```

`ENDPOINTS`가 비었으면 셀렉터에 맞는 파드가 없다. 주소는 있는데 `PORTS`가 비었으면 그런 이름의 포트가 파드에 없다. 둘 다 차 있는데 거절된다면 번호가 앱이 듣는 것과 다르거나, 3절의 `slow`처럼 파드가 모두 준비되지 않은 것이다. 마지막 둘은 `kubectl get pods`의 `READY`로 가른다. 확인했으면 `kubectl delete -f wrong.yaml`로 치운다.

거절이 아니라 시간 초과가 났다면 볼 곳이 다르다. 21장에서 `farm-api:8080`을 불렀을 때처럼 서비스에 없는 번호를 두드렸거나, 31장처럼 노드 사이의 길이 끊긴 것이다.

## 5. 대표 주소가 없는 서비스

대표 번호가 오히려 걸리적거릴 때도 있다. 23장의 farm-db가 그랬다. 쓰기는 원본만 받을 수 있는데 대표 번호로 걸면 누가 받을지 고를 수 없다. 그래서 `clusterIP: None`이라고 적어 헤드리스 서비스로 만들었다. farm-api에도 하나 만들어 보통 서비스와 견주어 본다.

```yaml
# farm-api-all.yaml
apiVersion: v1
kind: Service
metadata:
  name: farm-api-all
spec:
  clusterIP: None          # 대표 주소를 두지 않는다
  selector:
    app: farm-api
  ports:
    - port: 80
      targetPort: 8080
```

```bash
kubectl apply -f farm-api-all.yaml
kubectl exec deployment/farm-web -- nslookup farm-api.farm.svc.cluster.local
kubectl exec deployment/farm-web -- nslookup farm-api-all.farm.svc.cluster.local
```

```text
…
Name:	farm-api.farm.svc.cluster.local
Address: 10.96.13.178

…
Name:	farm-api-all.farm.svc.cluster.local
Address: 10.244.2.112
Name:	farm-api-all.farm.svc.cluster.local
Address: 10.244.1.144
Name:	farm-api-all.farm.svc.cluster.local
Address: 10.244.2.111
```

보통 서비스의 이름은 대표 주소 하나로 풀리고, 헤드리스 서비스의 이름은 파드 셋의 주소로 바로 풀린다. 여기까지는 23장에서 본 그대로다. 이번에는 `port: 80`, `targetPort: 8080`이라고 적었으니 80번으로 불러 본다.

```bash
kubectl exec deployment/farm-web -- wget -T 5 -O- http://farm-api-all
kubectl exec deployment/farm-web -- wget -T 5 -qO- http://farm-api-all:8080
```

```text
Connecting to farm-api-all (10.244.2.112:80)
wget: can't connect to remote host (10.244.2.112): Connection refused
command terminated with exit code 1

{…, "version": "2.0", "pod": "…"}
```

80번은 거절당했다. `wget`은 DNS에서 파드의 주소를 받아 그 파드의 80번을 곧바로 두드렸다. 80번을 8080번으로 바꿔 주는 것은 대표 주소로 온 연결을 넘기면서 하는 일인데, 헤드리스에는 넘기는 자리가 없다. `targetPort`를 적어도 소용이 없으니 파드의 번호로 부른다. 헷갈리지 않으려면 23장의 farm-db처럼 두 번호를 같게 적는다.

헤드리스가 맞는 자리는 둘이다. 하나는 파드를 골라 불러야 할 때이고, 다른 하나는 부르는 쪽이 파드들을 모두 알고 직접 나눠 보내려 할 때다. 둘째는 34장의 gRPC 이야기에서 다시 나온다. 그 밖에는 보통 서비스를 쓴다. 2절의 nginx처럼 이름을 한 번만 푸는 프로그램에 헤드리스의 이름을 주면, 파드의 주소를 손으로 적어 둔 것과 같아서 배포할 때마다 1절의 일이 되풀이된다. 시험이 끝났으면 `kubectl delete service farm-api-all`로 지운다.

## 6. 붙어 있기와 가까운 곳으로

보통 서비스가 파드를 고르는 법을 조금 더 들여다보자. 지금 파드가 어느 노드에 있는지 먼저 보고, 3절에서 한 것처럼 이번에는 서른 번을 불러 센다. 이 파드 목록과 세는 명령은 이 절에서 계속 쓴다.

```bash
kubectl get pods -o wide
kubectl exec deployment/farm-web -- sh -c 'for i in $(seq 30); do wget -qO- http://farm-api; done' | grep -o 'farm-api-[a-z0-9-]*' | sort | uniq -c
```

```text
NAME                        READY   …   IP             NODE              …
farm-api-84475d59cb-6ssdq   1/1     …   10.244.2.112   saessak-worker    …
farm-api-84475d59cb-dwpxm   1/1     …   10.244.2.111   saessak-worker    …
farm-api-84475d59cb-tjvrc   1/1     …   10.244.1.153   saessak-worker2   …
farm-web-5bdbf4b7b5-mtptn   1/1     …   10.244.1.123   saessak-worker2   …
farm-web-5bdbf4b7b5-phfwg   1/1     …   10.244.2.86    saessak-worker    …
…

  10 farm-api-84475d59cb-6ssdq
  11 farm-api-84475d59cb-dwpxm
   9 farm-api-84475d59cb-tjvrc
```

거의 고르게 나뉘었다. 번갈아 고른 것은 아니고 연결할 때마다 무작위로 고른 결과다. 여기서 눈여겨볼 말은 연결이다. 서비스는 요청의 내용을 읽지 않으므로 연결을 맺는 순간 한 번 고르고 끝낸다. `wget`은 부를 때마다 새로 연결해서 고르게 흩어졌을 뿐, 연결 하나를 이어 두고 요청을 여러 번 보내면 모두 한 파드로 간다. 이것이 말썽을 일으키는 모습은 34장에 있다.

### 같은 손님은 같은 파드로

로그인한 정보를 파드의 메모리에만 담아 두는 앱이라면 연결마다 파드가 바뀌는 것이 곤란하다. 손님은 부를 때마다 다시 로그인하게 된다. 서비스의 `spec`에 한 줄을 더하면 부른 쪽의 주소를 기억했다가 같은 파드로 보낸다.

```yaml
spec:
  sessionAffinity: ClientIP      # 같은 주소에서 온 연결은 같은 파드로
```

넣고 나서 다시 서른 번을 센다.

```text
  30 farm-api-84475d59cb-6ssdq
```

한 파드가 모두 받았다. 마지막으로 부른 뒤 [세 시간 동안](https://kubernetes.io/docs/reference/networking/virtual-ips/#session-stickiness-timeout) 기억한다. 그런데 이 결과는 걱정거리이기도 하다. farm-api가 보는 손님은 민지가 아니라 farm-web의 파드다. 손님이 천 명이어도 farm-web 파드 둘의 주소로만 보이니, farm-api 셋 가운데 많아야 둘만 일하게 된다. 사무실 하나가 공유기 뒤에서 주소 하나로 나올 때도 마찬가지로 몰린다. 게다가 그 파드가 배포로 사라지면 기억해 둔 로그인도 함께 없어진다. 로그인 정보는 파드 밖에 두고, 이 줄은 옛 앱을 옮기는 동안의 버팀목으로만 쓴다.

### 가까운 파드부터

이번에는 반대로 일부러 모으고 싶은 경우다. 클라우드에서는 27장에서 본 가용 영역을 넘나드는 데이터에 [요금이 붙는다](/study/kubernetes/52-managed-kubernetes). 서비스는 어디에 있는 파드인지 따지지 않고 고르므로, 영역이 셋이면 셋에 둘은 영역을 넘어간다. 가까운 곳을 먼저 고르라고 적는 칸이 `trafficDistribution`이다. 노트북에는 영역이 없으니 노드로 해 본다. 앞의 `sessionAffinity` 줄을 이것으로 바꿔 넣는다.

```yaml
spec:
  trafficDistribution: PreferSameNode     # 같은 노드의 파드부터
```

```text
  30 farm-api-84475d59cb-tjvrc
```

이번에는 `tjvrc`가 모두 받았다. 명령이 들어간 farm-web 파드가 `saessak-worker2`에 있었고, 그 노드에 있는 farm-api는 이것 하나다. 목록을 `-o yaml`로 보면 주소마다 `hints`라는 칸이 새로 생겨서, 어느 노드가 이 주소를 쓰면 되는지 적혀 있다. 영역으로 묶으려면 값을 `PreferSameZone`으로 적는다. 노드의 어느 라벨로 영역을 아는지는 [27장](/study/kubernetes/27-taints-spread)에서 보았다.

얻는 것과 잃는 것이 한 화면에 있다. 노드를 건너지 않아 가깝지만, 파드 셋 가운데 하나가 혼자 일했다. 부르는 쪽과 답하는 쪽이 자리마다 고르게 퍼져 있지 않으면 이렇게 쏠린다. 27장에서 본 것처럼 파드를 고르게 편 다음에 켠다.

가까운 곳에 준비된 파드가 하나도 없으면 먼 곳으로 보낸다. 이름 그대로 되도록 그렇게 하라는 부탁이다. `internalTrafficPolicy: Local`이라는 비슷한 칸은 부탁이 아니라 규칙이다. 같은 노드에 파드가 없으면 다른 데로 보내지 않고 버린다. 22장의 데몬셋처럼 노드마다 반드시 하나씩 있는 것에만 쓴다.

다 해 보았으면 `trafficDistribution` 줄을 지우고 처음 모습으로 돌려놓는다. 1절의 `rollout restart`가 틀에 적은 시각은 `apply`로 지워지지 않으니, 26장에서처럼 디플로이먼트를 지우고 새로 넣는다. 서비스는 지우지 않으므로 주소는 그대로다.

```bash
kubectl delete deployment farm-api
kubectl apply -f farm-api.yaml
```

개발자의 설정도 `proxy_pass http://farm-api/;`로 돌아왔다. 이제 farm-api를 하루에 몇 번 배포하든 farm-web은 모르고 지나간다.

::: tip 핵심 정리
- 파드의 주소는 파드가 새로 만들어질 때마다 바뀐다. 서비스의 주소는 서비스를 지울 때까지 그대로다. 설정에는 서비스의 이름을 적는다.
- 서비스에는 셀렉터만 있고 파드의 목록은 엔드포인트슬라이스에 있다. 준비되지 않은 파드도 목록에는 남지만 `ready: false`라서 요청을 받지 않는다.
- `port`는 서비스가 받는 번호, `targetPort`는 파드로 넘기는 번호다. 포트에 이름을 붙여 두면 앱의 번호를 바꾸는 동안에도 끊기지 않는다.
- `Connection refused`가 나오면 엔드포인트슬라이스를 본다. 주소가 비었으면 셀렉터, 포트가 비었으면 포트의 이름, 둘 다 있으면 `READY`와 번호를 확인한다.
- 헤드리스 서비스는 이름을 파드의 주소로 바로 풀어 준다. `targetPort`가 듣지 않으니 파드의 번호로 부른다.
- 서비스는 연결마다 무작위로 고른다. `sessionAffinity`는 같은 손님을 한 파드로, `trafficDistribution`은 가까운 파드로 모은다. 모으면 쏠린다.
:::

## 문제로 확인하기

::: quiz 확인
일정을 보여 주는 앱 `calendar`를 새로 올렸다. 다른 파드에서 `http://calendar`를 부르면 `Connection refused`가 나온다. 다음 출력을 보고 까닭을 고르라.

```text
NAME                        READY   STATUS    RESTARTS   AGE
calendar-7dc5474dd6-74b8l   0/1     Running   0          8s
calendar-7dc5474dd6-bp5w4   0/1     Running   0          8s

NAME             ADDRESSTYPE   PORTS   ENDPOINTS                   AGE
calendar-rp5vk   IPv4          80      10.244.2.114,10.244.1.151   8s
```

1. 서비스의 셀렉터가 파드의 라벨과 다르다
2. `targetPort`에 적은 이름이 파드에 없다
3. 두 파드가 모두 준비되지 않아 규칙에 들어간 주소가 없다
4. 엔드포인트슬라이스가 아직 만들어지지 않았다

답: 3

목록에 주소와 포트가 다 있으니 셀렉터와 포트 이름은 맞다. 하지만 두 파드 모두 `READY`가 `0/1`이라 주소 옆의 `ready`가 `false`로 적혀 있고, 규칙에는 하나도 들어가지 못했다. `kubectl describe service calendar`를 치면 `Endpoints:` 줄이 비어 있다.

이럴 때 고칠 곳은 서비스가 아니라 파드다. `kubectl describe pod`로 readiness 프로브가 왜 실패하는지 본다.
:::

::: quiz 확인
다음 서비스가 가리키는 파드의 앱은 3000번을 듣는다. 같은 네임스페이스의 파드에서 `http://calendar-peers:번호`로 부를 때, 답이 오는 번호는 몇 번인가?

```yaml
apiVersion: v1
kind: Service
metadata:
  name: calendar-peers
spec:
  clusterIP: None
  selector:
    app: calendar
  ports:
    - port: 80
      targetPort: 3000
```

답: 3000 | 3000번

`clusterIP: None`이라 이름이 파드의 주소로 바로 풀린다. 부른 쪽은 파드의 문을 직접 두드리므로 앱이 실제로 듣는 3000번이어야 한다.

80번이라고 답했다면 보통 서비스로 본 것이다. 80을 3000으로 바꿔 주는 일은 대표 주소로 온 연결을 넘길 때 일어나는데, 이 서비스에는 대표 주소가 없다.
:::

::: quiz 확인
farm-web은 `saessak-worker`에 하나, `saessak-worker2`에 하나 떠 있고, farm-api 셋은 모두 `saessak-worker2`에 있다. farm-api 서비스에 `trafficDistribution: PreferSameNode`를 적었다. `saessak-worker`의 farm-web이 farm-api를 부르면 어떻게 되는가?

1. 같은 노드에 파드가 없으므로 시간 초과가 난다
2. `saessak-worker2`의 farm-api가 답한다
3. 같은 노드에 파드가 없으므로 거절된다
4. farm-api 하나가 `saessak-worker`로 옮겨 와 답한다

답: 2

되도록 같은 노드로 보내라는 부탁이므로, 가까운 곳에 준비된 파드가 없으면 다른 노드의 파드로 보낸다. 접속이 끊기지는 않고 노드를 한 번 건너갈 뿐이다.

1번처럼 되는 것은 `internalTrafficPolicy: Local`을 적었을 때다. 이쪽은 같은 노드에 파드가 없으면 버린다. 서비스의 설정은 이미 떠 있는 파드의 자리를 옮기지 않으므로 4번은 일어나지 않는다.
:::

## 다음 챕터

[밖에서 들어오는 길](/study/kubernetes/33-nodeport-loadbalancer)에서는 클러스터 밖의 손님이 farm-web에 닿게 한다. 노드에 문을 열고, 그 앞에 로드밸런서를 세우고, 그러다 로그에서 사라진 손님의 주소를 되찾는다.
