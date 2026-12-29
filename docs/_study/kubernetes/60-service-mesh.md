---
title: "서비스 메시"
description: "앱 하나가 느려지자 줄줄이 멈춘 아침에서 시작한다. 시간 제한과 다시 시도와 암호화를 앱 밖의 프록시에 맡기는 서비스 메시를 사이드카와 엔비언트로 풀고, 새싹농장에 들일지 값으로 따진다."
date: 2026-12-24
tags: [쿠버네티스, 서비스 메시, Istio, 사이드카, 엔비언트, mTLS]
prev: /study/kubernetes/59-operator
next: /study/kubernetes/61-multi-tenancy
---

# 서비스 메시

## 면접 질문

::: details Q1. (기본) 서비스 메시는 무엇이고 어떤 문제를 푸는가?
앱끼리 주고받는 통신을 앱 밖의 프록시가 떠맡는 구조다. 앱이 많아지면 시간 제한, 다시 시도, 암호화, 호출 기록처럼 어느 앱에나 필요한 일을 언어마다 다시 만들어야 한다. 메시는 그 일을 파드 옆이나 노드에 둔 프록시에 맡기고, 규칙은 한곳에 적어 모든 프록시에 나눠 준다. 앱은 고치지 않아도 되지만, 그 대신 프록시가 쓰는 자원과 돌봐야 할 부품이 하나 늘어난다.
:::

::: details Q2. (기본) 사이드카 방식과 엔비언트 방식은 무엇이 다른가?
프록시를 어디에 두느냐가 다르다. 사이드카는 파드마다 프록시를 하나씩 끼워 넣는다. 엔비언트는 노드마다 하나씩 두는 ztunnel이 암호화와 신원 확인을 맡고, HTTP를 읽어야 하는 규칙은 필요한 곳에만 세우는 웨이포인트가 맡는다. 엔비언트는 파드를 건드리지 않으므로 메시에 넣거나 메시의 판을 올릴 때 앱을 다시 띄우지 않아도 되고, 프록시의 수도 크게 준다.
:::

::: details Q3. (심화) Istio를 깔고 네임스페이스에 라벨도 달았다. 이제 파드 사이의 통신은 모두 암호화되는가?
아니다. 두 가지를 더 봐야 한다. 사이드카 방식이라면 라벨을 달기 전부터 떠 있던 파드에는 프록시가 없으므로 다시 띄워야 한다. 그리고 Istio의 기본값은 `PERMISSIVE`라서 메시 밖에서 온 암호화하지 않은 연결도 받아 준다. 부르는 쪽이 모두 메시에 들어온 것을 확인한 다음 `STRICT`로 바꿔야 평문이 막힌다.
:::

::: details Q4. (심화) 상호 TLS로 얻는 신원과 네트워크 폴리시는 어떻게 다른가? 하나만 있으면 되는가?
네트워크 폴리시는 라벨로 고른 파드의 주소를 보고 CNI가 연결을 막는다. 상호 TLS는 인증서에 적힌 서비스 어카운트를 보고 프록시가 막으며, 오가는 내용도 암호화한다. 주소가 아니라 신원을 확인하므로 주소를 속여서는 지나갈 수 없다. 둘은 막는 층이 달라 함께 쓴다. 다만 뚫린 앱이 자기 신원으로 부르는 것은 둘 다 막지 못한다.
:::

::: details Q5. (심화) 앱이 네댓 개인 팀이 서비스 메시를 들이려 한다. 무엇을 보고 정하는가?
바라는 것이 무엇인지부터 적는다. 암호화만이면 CNI의 WireGuard, 막기만이면 네트워크 폴리시, 새 판에 조금만 보내는 것이면 게이트웨이 API로 된다. 시간 제한과 다시 시도는 앱의 라이브러리로 충분할 때가 많다. 메시는 앱이 수십 개이고 언어가 여럿이라 앱마다 고칠 수 없을 때, 또는 클러스터 안의 통신까지 신원을 확인하라는 요구가 있을 때 값을 한다. 석 달마다 나오는 새 판을 따라갈 사람이 있는지도 함께 본다.
:::

::: info 학습 목표
- 시간 제한과 다시 시도와 암호화를 앱 밖으로 빼는 까닭을 설명할 수 있다.
- 사이드카와 엔비언트에서 요청이 지나는 프록시를 차례로 짚을 수 있다.
- 서비스에 붙인 `HTTPRoute`를 읽고 어떤 요청에 어떤 규칙이 걸리는지 설명할 수 있다.
- 상호 TLS가 막는 것과 막지 못하는 것을 구분할 수 있다.
- 메시를 들일지 말지를 값과 대안을 견주어 판단할 수 있다.
:::

::: tip 시작하기 전에
1절의 프록시와 4절의 엿보기, 계정 만들기는 kind에서 실제로 돌린 것이다. Istio는 깔아 보지 않았고, 2절부터 나오는 Istio의 매니페스트와 출력은 [공식 문서](https://istio.io/latest/docs/)의 모양을 따랐다. [18장](/study/kubernetes/18-pod-lifecycle)의 사이드카와 [37장](/study/kubernetes/37-gateway-api)의 `HTTPRoute`를 이어서 쓴다. `farm`에 farm-api가 떠 있어야 하고, 38장의 네트워크 폴리시가 남아 있으면 지우고 시작한다.
:::

새싹농장의 앱은 넷이었다. 손님이 늘면서 날씨를 가져오는 앱, 알림을 보내는 앱, 정산하는 앱이 붙더니 어느새 서른 개가 됐다고 하자. 어느 아침 날씨 앱이 느려졌다. 답을 기다리던 farm-api가 함께 느려졌고, farm-api를 기다리던 farm-web까지 멈췄다. 고장 난 것은 하나인데 민지의 화면이 통째로 뜨지 않았다.

개발자가 찾아낸 까닭은 싱거웠다. 부르는 쪽 어디에도 얼마나 기다리다 그만둘지가 적혀 있지 않았다. 그런데 고치는 일은 싱겁지 않다. 앱이 파이썬, 자바, Go로 제각각이라 같은 일을 언어마다 만들어 서른 곳에 넣어야 한다. 이 장은 그 일을 앱 밖으로 빼내는 길을 따라간다. 그리고 앱이 넷뿐인 지금의 새싹농장에도 그것이 필요한지 따져 본다.

## 1. 앱이 서른 개가 되면

앱이 다른 앱을 부를 때 챙길 것은 시간 제한만이 아니다. 잠깐 끊긴 것이면 다시 시도하고, 계속 실패하는 곳에는 그만 보내고, 오가는 내용은 암호화하고, 누가 누구를 얼마나 불렀는지도 남겨야 한다. 모두 그 앱이 하려는 일과는 상관이 없는데 어느 앱에나 똑같이 필요하다.

이런 일을 대신해 줄 프로그램을 앱 옆에 붙이면 어떨까. 비슷한 것은 이미 써 봤다. farm-web의 nginx는 `/api/`로 온 요청을 받아 farm-api에 넘긴다. [36장](/study/kubernetes/36-ingress)에서 프록시라고 부른, 가운데서 요청을 대신 넘겨 주는 프로그램이다. 넘기는 김에 시간까지 재게 하는 것은 nginx 설정 한 줄이면 된다. farm-api를 부르는 앱이 하나 있다고 치고, 그 옆에 nginx를 붙여 보자. 먼저 nginx의 설정이다.

```yaml
# caller.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: proxy
data:
  default.conf: |
    server {
      listen 8081;
      location / {
        proxy_pass http://farm-api;   # farm-api로 넘기되
        proxy_read_timeout 2s;        # 2초 동안 답이 없으면 끊는다
      }
    }
```

이 설정을 읽는 nginx를 18장에서 본 사이드카로 파드에 넣는다. 부르는 앱은 작은 도구 모음인 busybox의 `wget`으로 대신한다.

```yaml
---
apiVersion: v1
kind: Pod
metadata:
  name: caller
spec:
  initContainers:
    - name: proxy
      image: nginx:1.29-alpine
      restartPolicy: Always           # 앱과 함께 끝까지 도는 사이드카
      volumeMounts:
        - name: conf
          mountPath: /etc/nginx/conf.d
  containers:
    - name: app                       # farm-api를 부르는 앱
      image: busybox:1.37
      command: [sleep, infinity]
  volumes:
    - name: conf
      configMap:
        name: proxy
```

```bash
kubectl apply -f caller.yaml
kubectl wait --for=condition=Ready pod/caller
kubectl get pod caller
```

```text
configmap/proxy created
pod/caller created

pod/caller condition met

NAME     READY   STATUS    RESTARTS   AGE
caller   2/2     Running   0          1s
```

준비가 끝났으면 느려진 날씨 앱을 흉내 낸다. farm-api의 `/slow?s=5`는 5초를 끌다가 답하는 주소다. 같은 것을 한 번은 바로 부르고, 한 번은 옆의 프록시를 거쳐 부른다.

```bash
kubectl exec caller -c app -- time wget -qO- 'http://farm-api/slow?s=5'
kubectl exec caller -c app -- time wget -qO- 'http://127.0.0.1:8081/slow?s=5'
```

```text
{"slept": "5"}
real    0m 5.01s
…

wget: server returned error: HTTP/1.1 504 Gateway Time-out
real    0m 2.00s
…
```

앞의 것은 5초를 꼬박 기다렸다. 뒤의 것은 2초 만에 504를 받고 물러났다. 부르는 앱에 시간을 재는 코드는 한 줄도 넣지 않았다. 부르는 주소만 바꿨는데 시간 제한이 생겼으니, 앱을 파이썬으로 짰든 자바로 짰든 똑같이 통한다.

하지만 이대로 서른 개에 붙이려면 곧 세 가지가 걸린다. 앱마다 `farm-api` 대신 `127.0.0.1:8081`을 부르도록 고쳐야 한다. nginx의 설정도 앱마다 하나씩, 서른 벌을 손으로 맞춰야 한다. 그리고 오가는 내용은 여전히 암호화되지 않는다. 이 셋을 풀어 주는 도구가 서비스 메시다.

## 2. 옆에 붙는 프록시: 사이드카

**서비스 메시**(service mesh)는 앱 사이의 통신을 프록시들이 떠맡고, 그 프록시들의 설정을 한곳에서 나눠 주는 구조다. 앱마다 붙은 프록시가 서로 이어진 모습이 그물(mesh) 같아서 붙은 이름이다. 널리 쓰이는 것이 Istio인데, 옆에 붙이는 프록시로 nginx 대신 Envoy를 쓴다.

Istio를 깐 클러스터에서는 네임스페이스에 라벨을 하나 달면 그 안의 파드가 메시에 들어온다.

```bash
kubectl label namespace farm istio-injection=enabled
kubectl rollout restart deployment/farm-api
kubectl get pods
```

```text
namespace/farm labeled

deployment.apps/farm-api restarted

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-5c9d7f6b8d-4kq2m   2/2     Running   0          14s
…
```

`READY`가 `2/2`다. 매니페스트에는 컨테이너를 하나만 적었는데 둘이 떴다. 파드를 만들라는 요청을 [46장](/study/kubernetes/46-admission-policy)에서 본 고치는 웹훅이 받아 프록시를 끼워 넣은 것이다. [파드가 만들어질 때만](https://istio.io/latest/docs/setup/additional-setup/sidecar-injection/) 일어나는 일이라, 라벨을 달기 전부터 떠 있던 파드는 다시 띄워야 메시에 들어온다.

![farm-web과 farm-api의 파드마다 프록시가 붙어 서로 암호화한 요청을 주고받고, istiod가 두 프록시에 설정과 인증서를 나눠 주는 모습](/images/study-kubernetes/60-sidecar-light.png)
![farm-web과 farm-api의 파드마다 프록시가 붙어 서로 암호화한 요청을 주고받고, istiod가 두 프록시에 설정과 인증서를 나눠 주는 모습](/images/study-kubernetes/60-sidecar-dark.png)

걸렸던 셋이 그림에서 하나씩 풀린다. 앱은 여전히 `http://farm-api`를 부른다. [34장](/study/kubernetes/34-kube-proxy)에서 노드의 규칙이 목적지를 바꿨던 것처럼, 여기서는 파드 안에 심은 규칙이 나가고 들어오는 연결을 모두 프록시로 돌린다. 앱은 프록시를 지난다는 것조차 모른다.

덤도 하나 따라온다. 쿠버네티스의 서비스는 연결을 맺을 때 파드를 한 번 고르고 끝이라, 34장에서 본 gRPC처럼 연결 하나를 오래 이어 쓰면 요청이 한 파드에 몰린다. 프록시는 HTTP를 읽을 줄 알아서, 같은 연결로 온 요청도 하나하나 [덜 바쁜 파드로](https://istio.io/latest/docs/concepts/traffic-management/) 보낸다.

설정은 istiod가 맡는다. 클러스터에 하나 떠 있으면서, 우리가 적은 규칙을 프록시가 읽을 설정으로 바꿔 모두에게 나눠 준다. 암호화에 쓸 인증서도 istiod가 내주는데, 그 이야기는 4절에서 이어진다. 요청이 실제로 지나가는 프록시들을 **데이터 플레인**(data plane)이라 하고, istiod처럼 그들을 부리는 쪽을 메시의 컨트롤 플레인이라 한다. 하는 일이 닮아 이름을 빌려 왔을 뿐, 쿠버네티스의 컨트롤 플레인과는 다른 것이다.

### 규칙은 HTTPRoute로 적는다

1절의 `proxy_read_timeout 2s`는 이제 어디에 적을까. 새로 배울 것은 거의 없다. 37장의 `HTTPRoute`를 그대로 쓴다. 게이트웨이에 붙이면 밖에서 들어오는 요청에 걸리고, 서비스에 붙이면 [클러스터 안에서 그 서비스를 부르는 요청](https://gateway-api.sigs.k8s.io/docs/mesh/mesh-overview/)에 걸린다.

```yaml
# farm-api-route.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: farm-api
spec:
  parentRefs:
    - group: ""             # 37장에서는 여기에 게이트웨이를 적었다
      kind: Service
      name: farm-api
      port: 80
```

37장과 다른 곳은 `parentRefs`뿐이다. 여기에 규칙을 이어 적는다. 밭 목록을 읽는 `/fields`에는 시간 제한과 다시 시도를 걸고, 나머지는 그대로 지나가게 둔다.

```yaml
  rules:
    - matches:
        - path:
            type: PathPrefix
            value: /fields
      timeouts:
        request: 2s         # 다시 시도한 것까지 합쳐 2초
      retry:
        attempts: 2         # 503을 받으면 두 번까지 더 보낸다
        codes: [503]
      backendRefs:
        - name: farm-api
          port: 80
    - backendRefs:          # 나머지 요청은 그대로 넘긴다
        - name: farm-api
          port: 80
```

`HTTPRoute`라는 종류는 37장 끝에서 CRD와 함께 지웠다. 그러니 이 파일을 넣기 전에 36장의 `standard-install.yaml`부터 [다시 깐다](https://istio.io/latest/docs/tasks/traffic-management/ingress/gateway-api/#setup). 이번에 라우트를 읽는 것은 Istio라서 Traefik은 없어도 된다.

이 파일 하나를 넣으면 메시 안에서 `farm-api`를 부르는 모든 앱에 같은 규칙이 걸린다. 서른 벌이 한 벌로 줄었다. `backendRefs`에 두 판을 적고 `weight`를 주면, 새 판에 10퍼센트만 보내던 37장의 일도 클러스터 안에서 똑같이 된다.

마지막 규칙은 없어도 될 것 같지만 빼면 사고가 난다. 서비스에 라우트를 하나라도 붙이고 나면, 어느 규칙에도 맞지 않는 요청은 그냥 지나가는 것이 아니라 [거절된다](https://gateway-api.sigs.k8s.io/docs/mesh/mesh-overview/). `/fields`만 적어 넣은 순간부터 작업 기록을 부르던 앱이 모두 실패한다.

::: warning 다시 보내도 되는 요청인가
위의 파일에서 작업 기록을 적는 `/worklogs`에는 `retry`를 걸지 않았다. farm-api가 기록을 적고 나서 답만 실패했다면, 다시 보낸 요청이 같은 기록을 한 줄 더 적는다. 다시 시도는 [24장](/study/kubernetes/24-job-cronjob)의 배치처럼 두 번 해도 결과가 같은 요청에만 건다.

적지 않았다고 다시 보내지 않는 것도 아니다. Istio는 [아무 말이 없으면 두 번까지](https://istio.io/latest/docs/concepts/traffic-management/#retries) 다시 보낸다. 연결을 맺지 못했을 때처럼 [몇 가지 실패로 좁혀 두었지만](https://github.com/istio/istio/blob/release-1.32/pilot/pkg/networking/core/route/retry/retry.go), 두 번 처리되면 큰일 나는 요청이라면 `attempts: 0`을 적어 끈다.
:::

## 3. 사이드카 없는 방식: 엔비언트

사이드카는 알기 쉽지만 파드마다 하나씩이다. 앱 서른 개를 셋씩 띄우면 프록시도 아흔 개가 뜬다. 저마다 메모리를 쓰고, 메시의 판을 올리는 날에는 프록시를 바꾸려고 아흔 개를 모두 다시 띄워야 한다. 바라는 것이 암호화뿐인 앱에도 HTTP를 한 줄씩 읽는 무거운 프록시가 따라붙는다.

그래서 Istio는 프록시가 하던 일을 두 층으로 쪼개 파드 밖으로 뺐다. 이 방식을 **엔비언트**(ambient)라고 한다. 아래층은 ztunnel이다. [22장](/study/kubernetes/22-daemonset)의 데몬셋처럼 노드마다 하나씩 떠서, 그 노드의 파드가 주고받는 연결을 암호화하고 상대가 누구인지 확인한다. HTTP의 내용은 [읽지 않는다](https://istio.io/latest/docs/ambient/overview/). 위층은 웨이포인트(waypoint)다. 경로를 보고 나누거나 실패한 요청을 다시 보내려면 HTTP를 읽어야 하는데, 그 일만 맡는 Envoy를 네임스페이스에 하나씩 필요한 곳에만 세운다.

![노드마다 ztunnel이 있고, farm-web에서 farm-api로 가는 요청은 웨이포인트를 거치고 farm-db로 가는 연결은 ztunnel끼리 잇는 모습](/images/study-kubernetes/60-ambient-light.png)
![노드마다 ztunnel이 있고, farm-web에서 farm-api로 가는 요청은 웨이포인트를 거치고 farm-db로 가는 연결은 ztunnel끼리 잇는 모습](/images/study-kubernetes/60-ambient-dark.png)

아래쪽 길은 ztunnel끼리만 잇는다. farm-api와 farm-db가 주고받는 것은 HTTP가 아니니 읽을 규칙도 없고, 암호화만 하면 된다. 위쪽 길에는 웨이포인트가 끼어 있다. farm-api를 부르는 요청에는 2절의 규칙이 걸려 있어서, 누군가 HTTP를 읽고 시간을 재야 하기 때문이다.

메시에 넣는 방법은 이번에도 라벨이다. 웨이포인트는 Istio의 명령줄 도구로 세운다.

```bash
kubectl label namespace farm istio.io/dataplane-mode=ambient
istioctl waypoint apply -n farm --enroll-namespace
```

첫 줄만 쳐도 `farm`의 파드가 모두 아래층에 들어온다. 파드에 끼워 넣는 것이 없으므로 [다시 띄울 필요가 없고](https://istio.io/latest/docs/ambient/usage/add-workloads/) 사이드카가 없던 파드라면 `READY`도 `1/1` 그대로다. 둘째 줄은 HTTP의 규칙이 필요할 때 친다. 엔비언트에서 `HTTPRoute`를 읽는 것은 웨이포인트라서, 세우지 않으면 `farm-api-route.yaml`을 넣어도 아무 일이 없다. 요청마다 파드를 고르는 덤도 웨이포인트를 세워야 얻는다.

2절의 사이드카와는 둘 가운데 하나만 쓴다. 두 라벨을 함께 달아 두면 이미 프록시가 붙은 파드는 [사이드카 쪽을 따른다](https://istio.io/latest/docs/ambient/usage/add-workloads/#pod-selection-logic-for-ambient-and-sidecar-modes). 사이드카에서 옮겨 온다면 새 라벨을 단 다음 `istio-injection` 라벨을 떼고, [맨 나중에](https://istio.io/latest/docs/ambient/migrate/enable-ambient-mode/) 파드를 다시 띄워 프록시를 뺀다.

인터넷의 예제에는 `HTTPRoute` 대신 `VirtualService`라는 Istio만의 오브젝트가 자주 나온다. 사이드카에서는 지금도 쓰지만 엔비언트에서는 [아직 알파 단계](https://istio.io/latest/docs/ambient/usage/l7-features/)이고, `HTTPRoute`와 섞어 쓰는 것은 지원하지 않는다. 새로 적는 규칙은 `HTTPRoute`로 적는다.

## 4. 서로 확인하고 암호화하기: mTLS

1절에서 걸린 셋 가운데 암호화가 남았다. 메시가 없는 지금은 어떤지부터 보자. [57장](/study/kubernetes/57-troubleshooting)의 `kubectl debug`로 1절의 `caller` 파드에 도구를 하나 붙여, 파드를 드나드는 것을 엿본다.

```bash
kubectl debug -it pod/caller --image=alpine:3 --profile=netadmin -- \
  sh -c 'apk add -q tcpdump && tcpdump -lnqA -i eth0 "port 80 and greater 100"'
```

이 창은 그대로 두고, 새 창에서 로그인한 손님의 토큰을 달아 밭 목록을 부른다.

```bash
kubectl exec caller -c app -- wget -qO- \
  --header 'Authorization: Bearer minji-token' http://farm-api/fields
```

첫 창에 지나간 것이 그대로 찍힌다. 앞뒤의 깨진 글자와 몇 줄은 덜어 냈다.

```text
12:22:50.336035 IP 10.244.1.66.53450 > 10.96.110.108.80: tcp 112
GET /fields HTTP/1.1
Host: farm-api
…
Authorization: Bearer minji-token

12:22:50.349958 IP 10.96.110.108.80 > 10.244.1.66.53450: tcp 97
[{"id": 1, "name": "...... ...", "crop": "..."}, {"id": 2, …}]
```

토큰이 글자 그대로 보인다. 한글이 점으로 찍힌 것은 암호화되어서가 아니라 도구가 영문만 보여 주기 때문이다. 쿠버네티스는 파드 사이의 통신을 [암호화해 주지 않는다](https://kubernetes.io/docs/concepts/security/multi-tenancy/#network-isolation). [36장](/study/kubernetes/36-ingress)의 TLS는 손님의 브라우저에서 클러스터의 입구까지만 지킨다. 그 안쪽은 노드 하나를 손에 넣은 사람이 이렇게 읽을 수 있다.

암호화에는 이번에도 TLS를 쓴다. TLS가 하는 일은 보안 스터디의 [4장](/study/security/04-hash-encryption-signature)에 풀어 두었다. 브라우저로 접속할 때는 서버만 인증서를 내밀고, 브라우저가 그것을 확인한다. 클러스터 안에서는 farm-api도 누가 부르는지 알고 싶다. 그래서 두 쪽이 모두 인증서를 내밀고 서로 확인하는데, 이것을 **상호 TLS**(mutual TLS, mTLS)라고 한다. 서른 개의 앱에 인증서를 만들어 주고 만료되기 전에 갈아 주는 일은 사람이 할 만한 일이 아니다. 메시에서는 프록시와 istiod가 알아서 한다.

![farm-web의 프록시가 istiod에게 인증서를 받아 두고, farm-api의 프록시와 서로 인증서를 내밀어 확인한 다음 암호화한 요청을 보내는 순서](/images/study-kubernetes/60-mtls-light.png)
![farm-web의 프록시가 istiod에게 인증서를 받아 두고, farm-api의 프록시와 서로 인증서를 내밀어 확인한 다음 암호화한 요청을 보내는 순서](/images/study-kubernetes/60-mtls-dark.png)

1번에서 프록시는 [44장](/study/kubernetes/44-service-accounts)의 서비스 어카운트 토큰을 내밀어 자기가 누구인지 밝힌다. istiod는 그 이름을 적은 인증서를 내준다. 그러니 인증서에 적힌 신원은 파드의 이름이나 IP가 아니라 `cluster.local/ns/farm/sa/farm-web`이다. `farm` 네임스페이스의 `farm-web` 서비스 어카운트라는 뜻이다. 인증서는 [하루짜리](https://istio.io/latest/docs/reference/commands/pilot-agent/)이고, 절반쯤 지나면 프록시가 새것을 받아 온다. 훔쳐 가도 오래 쓰지 못한다.

그런데 44장까지 쓰던 farm-web은 계정을 적지 않아 `default`로 돈다. 이대로 메시에 넣으면 farm-web도 farm-api도 `field-stats`도 인증서에 똑같이 `sa/default`라고 적혀 서로를 가를 수 없다. 앱마다 계정부터 나눈다. `farm-web.yaml`의 맨 앞에 계정을 적고, 디플로이먼트의 틀에 그 이름을 한 줄 더한다.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: farm-web
---
```

```yaml
    spec:
      serviceAccountName: farm-web          # 이 계정으로 뜬다
      automountServiceAccountToken: false   # 44장에서 적은 줄
```

```bash
kubectl apply -f farm-web.yaml
kubectl rollout status deployment/farm-web
kubectl get pods -l app=farm-web -o custom-columns=NAME:.metadata.name,ACCOUNT:.spec.serviceAccountName
```

```text
serviceaccount/farm-web created
configmap/farm-web unchanged
deployment.apps/farm-web configured
service/farm-web unchanged

…
deployment "farm-web" successfully rolled out

NAME                        ACCOUNT
farm-web-5c7c4b4df5-9mm9w   farm-web
farm-web-5c7c4b4df5-qvgc8   farm-web
```

farm-api와 `field-stats`에도 저마다 같은 이름의 계정을 만들어 준다. 토큰을 넣지 않기로 한 44장의 줄은 그대로 둔다. 프록시가 내밀 토큰은 [Istio가 따로 끼워 넣는다](https://github.com/istio/istio/blob/release-1.32/manifests/charts/istio-control/istio-discovery/files/injection-template.yaml).

그림의 3번부터가 상호 TLS다. 서로의 인증서를 확인하고 나서야 8번의 요청이 간다. 앱은 이 가운데 아무것도 모른 채 여전히 `http://`로 부르고, 프록시와 프록시 사이만 암호화된다.

신원이 생겼으니 누가 부를 수 있는지도 신원으로 정할 수 있다. 7번에서 farm-api의 프록시가 보는 규칙이 이것이다.

```yaml
apiVersion: security.istio.io/v1
kind: AuthorizationPolicy
metadata:
  name: farm-api
spec:
  selector:
    matchLabels:
      app: farm-api
  action: ALLOW
  rules:
    - from:
        - source:
            principals:
              - cluster.local/ns/farm/sa/farm-web
              - cluster.local/ns/farm/sa/field-stats
```

farm-api를 부를 수 있는 것은 이 둘뿐이라는 말이다. [38장](/study/kubernetes/38-network-policy)의 네트워크 폴리시와 닮았지만 보는 것이 다르다. 네트워크 폴리시는 라벨로 고른 파드의 주소를 보고 CNI가 막는다. 이쪽은 인증서에 적힌 신원을 보고 프록시가 막으므로, 주소를 속여도 인증서가 없으면 지나가지 못한다. 엔비언트에서 웨이포인트를 세웠다면 `selector` 대신 `targetRefs`로 서비스를 가리킨다.

### 깔았다고 모두 암호화된 것은 아니다

라벨을 달고 나면 다 된 것 같지만, Istio의 기본값은 [`PERMISSIVE`](https://istio.io/latest/docs/concepts/security/#permissive-mode)다. 암호화한 연결도 받고, 메시 밖에서 온 평문(암호화하지 않은 연결)도 받는다. 옮겨 가는 동안 아직 메시에 들어오지 않은 앱이 끊기지 않게 하려는 것이다. 그래서 모두 들어온 다음에는 문을 잠그는 일이 하나 더 남는다.

```yaml
apiVersion: security.istio.io/v1
kind: PeerAuthentication
metadata:
  name: default
spec:
  mtls:
    mode: STRICT            # 평문은 받지 않는다
```

순서를 뒤집으면 사고가 난다. 메시에 넣는 것을 잊은 배치가 새벽 세 시에 farm-api를 부르다 끊기는 식이다. 부르는 쪽이 모두 들어왔는지 지표로 확인하고 잠근다. 노드의 kubelet도 메시 밖에 있지만 프로브까지 막히지는 않는다. Istio가 프로브가 지날 길을 [따로 내 두기](https://istio.io/latest/docs/ops/configuration/mesh/app-health-check/) 때문이다.

상호 TLS가 막지 못하는 것도 알아 둔다. farm-web이 뚫리면 공격자는 farm-web의 신원으로 farm-api를 부르고, 프록시는 그것을 통과시킨다. 화면 앞의 손님이 민지가 맞는지 확인하는 일도 여전히 앱의 몫이다.

## 5. 들일까

좋은 것만 적었으니 값을 볼 차례다. Istio의 공식 문서에는 [1.24로 잰 값](https://istio.io/latest/docs/ops/deployment/performance-and-scalability/)이 있다. 1KB짜리 요청을 1초에 1,000번 흘렸을 때 프록시 하나가 쓴 자원이다.

| 프록시 | 몇 개가 뜨나 | CPU(vCPU) | 메모리(MB) |
|---|---|---:|---:|
| 사이드카 | 파드마다 하나 | 0.20 | 60 |
| ztunnel | 노드마다 하나 | 0.06 | 12 |
| 웨이포인트 | 세운 만큼 | 0.25 | 60 |

앱 서른 개를 셋씩 띄운 클러스터에 대 보자. 사이드카 아흔 개면 메모리만 90 × 60MB, 5.4GB다. 엔비언트라면 노드 다섯 대에 ztunnel 다섯, 웨이포인트 둘을 세워도 180MB다. 요청이 적으면 CPU는 이보다 덜 들지만, 메모리는 놀고 있어도 붙잡고 있다.

사람에게 드는 값은 더 크다. Istio는 석 달쯤마다 새 판이 나오는데, 두 판 뒤의 것이 나오고 6주가 지나면 [지원이 끝난다](https://istio.io/latest/docs/releases/supported-releases/). 2026년 5월에 나온 1.30은 11월에 1.32가 나오자 12월에 지원이 끝났다. 한 판을 일곱 달밖에 쓰지 못한다. [49장](/study/kubernetes/49-upgrade-drain)의 판 올리기가 하나 더 생기는 셈이다. 접속이 안 될 때 살필 곳도 는다. 부르는 쪽과 받는 쪽의 프록시가 57장의 순서에 새로 끼어든다.

그러니 바라는 것이 하나뿐이라면 메시 없이 하는 길부터 본다.

| 바라는 것 | 메시 없이 하는 법 | 볼 곳 |
|---|---|---|
| 파드 사이의 암호화 | CNI의 WireGuard | [31장](/study/kubernetes/31-pod-network) |
| 아무나 부르지 못하게 | 네트워크 폴리시 | 38장 |
| 새 판에 조금만 보내기 | 게이트웨이 API | 37장 |
| 시간 제한과 다시 시도 | 앱의 HTTP 라이브러리 | 앱의 코드 |
| 누가 누구를 불렀는지 | 트레이스 | [관측성](/study/observability/20-distributed-tracing-basics) |

지금의 새싹농장은 어떤가. 앱은 넷이고 서로 부르는 길은 셋뿐이다. 시간 제한은 nginx 설정 한 줄과 farm-api의 코드 한 줄로 되고, 아무나 부르지 못하게 하는 일은 38장에서 끝났다. 소라는 들이지 않기로 하고, 다시 생각할 때를 적어 두었다.

- 앱이 수십 개로 늘고 언어가 여럿이라, 같은 일을 라이브러리로 맞출 수 없을 때
- 규정이나 큰 손님이 클러스터 안의 통신까지 암호화하고 신원을 확인하라고 할 때
- 메시를 돌보고 판을 올릴 사람이 정해졌을 때

### 들이기로 했다면

한꺼번에 다 켜지 않는다. 엔비언트의 아래층부터 깔면 라벨 하나로 암호화와 신원을 얻고, 웨이포인트는 HTTP의 규칙이 필요한 네임스페이스에만 나중에 세우면 된다.

Istio 말고도 널리 쓰이는 것이 둘 더 있다. Linkerd는 할 수 있는 일을 줄인 대신 단순하고, 메시에 넣은 파드끼리는 상호 TLS가 처음부터 켜진다. 다만 2024년 2월부터 오픈소스 프로젝트는 [안정판을 내지 않고](https://linkerd.io/releases/), edge라고 부르는 판을 매주 낼 뿐이다. 안정판은 이것을 만든 회사의 배포판으로 받는데, 직원이 50명보다 적은 회사는 [운영에도 값을 내지 않고](https://buoyant.io/pricing/) 쓴다. Cilium은 CNI로 이미 쓰고 있다면 따로 깔 것이 적다. 그런데 옛 글에서 권하는 상호 인증 기능은 [폐기되어 1.21에서 빠지므로](https://github.com/cilium/cilium/blob/v1.20.6/Documentation/network/servicemesh/mutual-authentication/mutual-authentication.rst) 새로 켜지 않는다.

1절에서 띄운 것은 지우고 넘어간다. 앱마다 나눠 준 계정은 메시가 없어도 쓸모가 있으니 남겨 둔다.

```bash
kubectl delete -f caller.yaml
```

::: tip 핵심 정리
- 서비스 메시는 시간 제한, 다시 시도, 암호화, 호출 기록을 앱 밖의 프록시에 맡기고, 그 설정을 한곳에서 나눠 주는 구조다.
- 사이드카는 파드마다 프록시를 끼워 넣는다. 엔비언트는 노드마다 하나인 ztunnel이 암호화를, 필요한 곳에 세우는 웨이포인트가 HTTP의 규칙을 맡는다.
- 규칙은 `HTTPRoute`를 서비스에 붙여 적는다. 하나라도 붙이면 어느 규칙에도 맞지 않는 요청은 거절된다.
- 상호 TLS는 두 쪽이 서비스 어카운트가 적힌 인증서를 내밀어 서로 확인하는 것이다. Istio의 기본은 평문도 받으므로 모두 들어온 뒤 `STRICT`로 잠근다.
- 메시는 기본으로 까는 것이 아니다. 바라는 것이 하나뿐이면 CNI, 네트워크 폴리시, 게이트웨이 API, 앱의 라이브러리로 먼저 푼다.
:::

## 문제로 확인하기

::: quiz 확인
사이드카 방식의 Istio를 쓴다. `farm` 네임스페이스에 `istio-injection=enabled` 라벨을 달고 farm-api만 다시 띄웠다. 아래는 그 뒤의 모습이고 값은 예시다. 이대로 `farm`에 `PeerAuthentication`을 `STRICT`로 넣으면 어떻게 되는가?

```text
NAME                        READY   STATUS    AGE
farm-api-5c9d7f6b8d-4kq2m   2/2     Running   3m
farm-api-5c9d7f6b8d-x8w7t   2/2     Running   3m
farm-web-7d4b9c5f6-p2m9k    1/1     Running   9d
```

1. 라벨이 붙은 네임스페이스라 둘 다 메시 안에 있으니 달라지는 것이 없다
2. farm-web에도 곧 프록시가 끼워지고 암호화한 연결로 바뀐다
3. farm-api가 뜨지 못하고 `Pending`에 머문다
4. farm-web이 farm-api를 부르지 못한다

답: 4

`READY`가 `1/1`인 farm-web에는 프록시가 없다. 라벨을 달기 전에 만들어진 파드이기 때문이다. 프록시가 없으니 내밀 인증서도 없고, 암호화하지 않은 연결을 보낸다. 지금까지는 기본값인 `PERMISSIVE` 덕분에 통했지만 `STRICT`에서는 farm-api의 프록시가 받지 않는다.

프록시는 파드가 만들어질 때만 끼워지므로 기다려도 생기지 않는다. farm-web을 다시 띄워 `2/2`가 된 것을 보고 나서 잠근다.
:::

::: quiz 확인
메시 안의 `farm-api` 서비스에 아래 `HTTPRoute` 하나만 붙였다. farm-web이 `http://farm-api/worklogs`를 부르면 어떻게 되는가?

```yaml
spec:
  parentRefs:
    - {group: "", kind: Service, name: farm-api, port: 80}
  rules:
    - matches:
        - path: {type: PathPrefix, value: /fields}
      timeouts:
        request: 2s
      backendRefs:
        - {name: farm-api, port: 80}
```

1. 맞는 규칙이 없으므로 요청이 거절된다
2. 맞는 규칙이 없으므로 메시가 없을 때처럼 지나간다
3. 2초 시간 제한이 걸린 채 지나간다
4. 두 번 다시 시도한 뒤 지나간다

답: 1

서비스에 라우트가 하나라도 붙으면 그 서비스로 가는 요청은 규칙 가운데 하나에 맞아야 지나간다. `/worklogs`는 `/fields`로 시작하지 않으니 갈 곳이 없다. `matches`를 적지 않은 규칙을 하나 더해 나머지를 받게 하면 풀린다.

메시가 없을 때처럼 지나가는 것은 라우트가 하나도 없을 때의 이야기다. 시간 제한은 그것을 적은 규칙에 맞은 요청에만 걸린다.
:::

::: quiz 확인
노드 넷짜리 클러스터에 앱 스무 개를 파드 셋씩 띄웠다. 바라는 것은 파드 사이의 암호화뿐이다. 5절의 표로 어림하면 프록시의 메모리는 사이드카일 때 (ㄱ)MB, 엔비언트일 때 (ㄴ)MB다. 빈칸에 들어갈 수는?

답: ㄱ = 3600 | 3,600 | 3600MB | 3,600MB / ㄴ = 48 | 48MB

사이드카는 파드마다 하나이니 20 × 3 = 60개이고, 하나에 60MB씩 3,600MB다. 엔비언트에서는 암호화를 노드마다 하나인 ztunnel이 맡으므로 넷이면 되고, 하나에 12MB씩 48MB다.

ㄴ에 웨이포인트의 60MB를 더했다면 바라는 것을 다시 본다. 경로를 보고 나누거나 다시 시도하는 규칙이 없으면 웨이포인트는 세우지 않아도 된다.
:::

## 다음 챕터

[여러 팀, 여러 클러스터](/study/kubernetes/61-multi-tenancy)에서는 클러스터 하나를 여러 팀이 나눠 쓴다. 팀마다 방을 내주고 울타리를 치는 법과, 그것으로 모자라 클러스터를 나눠야 하는 때를 본다.
