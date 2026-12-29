---
title: "클러스터의 부품"
description: "지운 파드를 누가 채우고 누가 자리를 골랐는지 이벤트에서 이름을 찾아, 컨트롤 플레인의 네 부품과 노드의 부품을 실제 클러스터에서 확인한다. 파드 하나가 뜨는 순서와, 부품이 멈췄을 때 이어지는 일과 끊기는 일을 따라간다."
date: 2026-12-24
tags: [쿠버네티스, 컨트롤 플레인, API 서버, etcd, kubelet, 스케줄러]
prev: /study/kubernetes/12-first-deploy
next: /study/kubernetes/14-objects-manifests
---

# 클러스터의 부품

## 면접 질문

::: details Q1. (기본) 컨트롤 플레인의 네 부품은 각각 무슨 일을 하는가?
API 서버는 모든 요청을 받아 확인하는 문이고, etcd는 클러스터에 적힌 것을 담아 두는 저장소다. 스케줄러는 자리가 정해지지 않은 파드에 노드 이름을 적는다. 컨트롤러 매니저는 적힌 것과 지금을 견주어 좁히는 컨트롤러 수십 개를 모아 둔 프로그램으로, 모자란 파드를 만드는 것도 여기서 한다. 넷은 서로를 직접 부르지 않는다. API 서버를 지켜보다가 제 일이 보이면 하고, 한 일을 다시 API 서버에 적는다. etcd에 붙는 것은 API 서버뿐이다.
:::

::: details Q2. (기본) kubelet, 컨테이너 런타임, kube-proxy는 노드에서 무엇을 하는가?
kubelet은 자기 노드에 배정된 파드를 띄우고, 죽은 컨테이너를 다시 시작하고, 상태를 API 서버에 알린다. 컨테이너를 실제로 만드는 것은 containerd 같은 컨테이너 런타임이고 kubelet은 시키기만 한다. kube-proxy는 서비스의 주소로 온 요청이 파드로 가도록 노드에 규칙을 깐다. 요청을 넘기는 것은 그 규칙을 따르는 리눅스 커널이라, 요청이 kube-proxy를 지나가지는 않는다.
:::

::: details Q3. (기본) `kubectl apply`로 디플로이먼트를 넣으면 파드가 뜨기까지 무슨 일이 일어나는가?
API 서버가 요청을 확인하고 etcd에 적는다. 지켜보던 컨트롤러 매니저가 파드를 만드는데, 이때 노드 칸은 비어 있다. 스케줄러가 그 칸에 노드 이름을 적으면, 그 노드의 kubelet이 보고 런타임에 시켜 컨테이너를 띄우고 상태를 알린다. 마지막으로 컨트롤러 매니저가 준비된 파드의 주소를 서비스 뒤의 목록에 넣는다. 부품끼리 부르는 일은 없고 모두 API 서버에 적고 읽는다.
:::

::: details Q4. (심화) 컨트롤 플레인이 멈추면 돌던 앱은 어떻게 되는가?
계속 답한다. 컨테이너는 노드에서 돌고, 서비스의 규칙도 노드에 깔려 있어서 요청은 컨트롤 플레인을 지나지 않는다. 컨테이너가 죽어도 그 노드의 kubelet이 다시 시작한다. 대신 바꾸는 일이 모두 멈춘다. 배포도, 파드 수 바꾸기도, 노드가 죽었을 때 다른 곳에 새로 띄우기도 안 된다. 그래서 운영에서는 컨트롤 플레인을 셋 이상 두거나 클라우드에 맡긴다.
:::

::: details Q5. (심화) API 서버도 파드로 떠 있다. 그 파드는 누가 띄웠는가?
그 노드의 kubelet이다. kubelet은 API 서버가 맡긴 파드 말고도 노드의 정해진 폴더(`/etc/kubernetes/manifests`)에 있는 매니페스트를 읽어 스스로 띄운다. 이런 파드를 정적 파드라고 한다. API 서버가 없어도 뜨기 때문에 컨트롤 플레인을 처음 세울 때 쓴다. `kubectl`에 보이는 것은 목록에 비친 모습일 뿐이라, 지워도 진짜 컨테이너는 멈추지 않는다.
:::

::: details Q6. (심화) `kubectl get pods`는 되는데 `kubectl logs`만 실패한다. 어디를 의심하는가?
API 서버에서 그 노드의 kubelet으로 가는 길이다. `get`은 API 서버가 적힌 것을 읽어 답하면 끝나지만, `logs`와 `exec`와 `port-forward`는 API 서버가 노드의 kubelet(10250번)에 직접 접속해서 받아 온다. 방화벽이 이 포트를 막았거나 그 노드의 kubelet이 멈췄으면 이런 명령만 실패한다.
:::

::: info 학습 목표
- 이벤트를 보고 어떤 일을 어느 부품이 했는지 짚을 수 있다.
- 컨트롤 플레인의 네 부품과 노드의 부품이 맡은 일을 구분할 수 있다.
- `kubectl apply`부터 파드가 요청을 받기까지의 순서를 설명할 수 있다.
- 부품 하나가 멈췄을 때 이어지는 일과 끊기는 일을 가려내고, 증상에서 부품을 짚을 수 있다.
:::

::: tip 시작하기 전에
[12장](/study/kubernetes/12-first-deploy)에서 만든 클러스터와 farm-api 2.0 파드 셋을 그대로 쓴다. 지웠다면 12장 6절의 다섯 줄로 다시 만든다.
:::

12장을 따라 하는 동안 소라가 가장 자주 쓴 말은 "저절로"였다. 파드의 자리는 저절로 정해졌고, 받지 못한 이미지는 저절로 다시 받아 왔고, 지운 파드는 저절로 채워졌다. 고맙지만 운영을 맡을 사람에게는 찜찜한 말이기도 하다. 저절로 되던 일이 어느 날 안 되면 어디를 봐야 할까. 이 장에서는 "저절로"라고 했던 일마다 누가 했는지 이름을 찾고, 그들이 어디에서 도는지 들여다본다.

## 1. 명령을 받는 쪽과 일하는 쪽

이름은 이미 화면에 나와 있었다. 쿠버네티스의 부품은 일을 하나 할 때마다 누가 무엇을 했는지 짧은 기록을 남기는데, 이 기록을 **이벤트**(event)라고 한다. 12장에서 이미지를 받지 못했을 때 `describe`의 맨 아래에서 읽던 것이다. 그때 덜어 낸 칸을 이번에는 그대로 둔다. 파드 하나를 지우고, 새로 생긴 파드의 기록을 본다. 지울 파드는 `kubectl get pods`에 나온 셋 가운데 아무거나 고른다. 셋째 줄에는 둘째 줄의 결과에서 나이가 가장 어린 파드의 이름을 넣는다.

```bash
kubectl delete pod farm-api-8497c59974-nnxfs
kubectl get pods
kubectl describe pod farm-api-8497c59974-4hh9x
```

```text
pod "farm-api-8497c59974-nnxfs" deleted from farm namespace

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-8497c59974-4hh9x   1/1     Running   0          5s
farm-api-8497c59974-8926j   1/1     Running   0          27s
farm-api-8497c59974-g8g99   1/1     Running   0          27s

…
Events:
  Type    Reason     Age   From               Message
  ----    ------     ----  ----               -------
  Normal  Scheduled  5s    default-scheduler  Successfully assigned farm/farm-api-8497c59974-4hh9x to saessak-worker2
  Normal  Pulled     4s    kubelet            … Container image "farm-api:2.0" already present on machine …
  Normal  Created    4s    kubelet            … Container created
  Normal  Started    4s    kubelet            … Container started
```

`From` 칸이 "저절로"의 정체다. 자리를 고른 것은 `default-scheduler`이고, 이미지를 챙기고 컨테이너를 띄운 것은 `kubelet`이다. 그런데 모자란 파드를 채우려고 이 파드를 만든 이는 보이지 않는다. 파드가 생기기 전의 일이라 파드의 기록에는 남지 않았다. 그 이름은 2절에서 찾기로 하고, 먼저 이들이 어디에서 도는지 본다.

쿠버네티스의 부품도 대부분 파드로 떠 있다. 앱과 섞이지 않도록 `kube-system`이라는 네임스페이스에 따로 모여 있으니, 그 방을 노드 순서로 들여다본다.

```bash
kubectl get pods -n kube-system -o wide --sort-by=.spec.nodeName
```

```text
NAME                                            READY   STATUS    …   NODE                    …
kube-apiserver-saessak-control-plane            1/1     Running   …   saessak-control-plane   …
coredns-559f6c778d-vnb6c                        1/1     Running   …   saessak-control-plane   …
etcd-saessak-control-plane                      1/1     Running   …   saessak-control-plane   …
kindnet-57g6l                                   1/1     Running   …   saessak-control-plane   …
coredns-559f6c778d-mq64v                        1/1     Running   …   saessak-control-plane   …
kube-controller-manager-saessak-control-plane   1/1     Running   …   saessak-control-plane   …
kube-proxy-6zgql                                1/1     Running   …   saessak-control-plane   …
kube-scheduler-saessak-control-plane            1/1     Running   …   saessak-control-plane   …
kindnet-jcfwn                                   1/1     Running   …   saessak-worker          …
kube-proxy-75jr5                                1/1     Running   …   saessak-worker          …
kindnet-v2tcw                                   1/1     Running   …   saessak-worker2         …
kube-proxy-gnvd6                                1/1     Running   …   saessak-worker2         …
```

`NODE` 칸을 따라 내려가면 둘로 갈린다. 워커 노드에는 둘씩뿐인데 `saessak-control-plane`에는 여덟이 몰려 있다. 그 가운데 이름이 노드 이름으로 끝나는 넷, 곧 `kube-apiserver`, `etcd`, `kube-controller-manager`, `kube-scheduler`는 워커 노드에 아예 없다. 이 넷이 클러스터 전체를 돌보는 부품이고, 12장에서 들은 컨트롤 플레인이 바로 이 넷을 묶어 부르는 이름이다.

농장으로 치면 사무실과 밭이다. 사무실은 주문을 받아 장부에 적고, 어느 밭에 맡길지 정하고, 빠진 일이 없는지 살핀다. 땅을 가는 일은 밭에서 한다. 컨트롤 플레인과 워커 노드도 그렇게 나뉜다.

![컨트롤 플레인의 API 서버로 소라, 스케줄러, 컨트롤러 매니저, 두 노드의 kubelet과 kube-proxy가 말을 거는 모습](/images/study-kubernetes/13-cluster-map-light.png)
![컨트롤 플레인의 API 서버로 소라, 스케줄러, 컨트롤러 매니저, 두 노드의 kubelet과 kube-proxy가 말을 거는 모습](/images/study-kubernetes/13-cluster-map-dark.png)

화살표는 먼저 말을 거는 쪽에서 나간다. 부품이 여럿인데도 화살표는 거의 모두 가운데의 API 서버로 모이고, 스케줄러와 kubelet처럼 이어서 일하는 것끼리도 서로 잇는 선이 없다. 왜 이렇게 생겼는지는 부품을 하나씩 보고 나면 드러난다.

## 2. 컨트롤 플레인의 네 부품

12장의 `docker ps`에서 노트북으로 포트가 열려 있던 노드는 `saessak-control-plane` 하나였다. 그 6443번 문 뒤에 있는 것이 **API 서버**(kube-apiserver)다. kubectl의 명령은 모두 이리로 오는 HTTP 요청이고, 다른 부품도 무엇을 묻거나 적으려면 이 문을 지난다. API 서버는 먼저 누가 보냈는지 확인하고(인증), 그 일을 해도 되는 이인지 본다(인가). 무엇을 만들거나 고치거나 지우는 요청이라면 내용이 규칙에 맞는지 한 번 더 거른다(어드미션). 목록을 보거나 지켜보는 것처럼 읽기만 하는 요청은 셋째 문을 지나지 않는다. 앞의 두 문은 [43장](/study/kubernetes/43-auth-rbac), 셋째 문은 [46장](/study/kubernetes/46-admission-policy)에서 본다.

문을 지난 것은 **etcd**에 적힌다. 이름을 주면 값을 돌려주는 단순한 저장소인데, `farm-api.yaml`로 넣은 디플로이먼트와 서비스부터 파드 하나하나의 상태까지 클러스터가 기억하는 것은 모두 여기에 있다. 사무실의 장부인 셈이다. etcd에 직접 붙는 것은 API 서버뿐이고, 나머지는 장부를 보고 싶으면 API 서버에 묻는다. 그러니 이 장부를 잃으면 클러스터는 무엇을 돌리고 있었는지 잊어버린다. 백업하고 되살리는 법은 [50장](/study/kubernetes/50-etcd-backup)이 맡는다.

이 둘은 받아서 적을 뿐 무엇을 할지 정하지는 않는다. 정하는 것은 남은 둘이다.

**스케줄러**(kube-scheduler)는 파드를 어느 노드에 둘지만 정한다. 노드 칸이 비어 있는 파드를 찾아 알맞은 노드를 고르고, 그 이름을 파드에 적는다. 1절의 `Successfully assigned`가 이름을 적었다는 기록이다. 노드에 가서 띄우는 것까지 하지는 않는다. 어떤 기준으로 고르는지는 [26장](/study/kubernetes/26-scheduler)에 있다.

이제 1절에서 찾지 못한 이름의 차례다. 파드를 만든 기록만 골라서 본다.

```bash
kubectl get events --field-selector reason=SuccessfulCreate \
  -o custom-columns=FROM:.reportingComponent,MESSAGE:.message --sort-by=.metadata.creationTimestamp
```

```text
FROM                    MESSAGE
…
replicaset-controller   Created pod: farm-api-8497c59974-8926j
replicaset-controller   Created pod: farm-api-8497c59974-4hh9x
```

맨 아래가 방금 채워진 파드다. 만든 이는 `replicaset-controller`라고 한다. 앞의 이름은 **레플리카셋**(ReplicaSet)에서 왔다. 디플로이먼트가 파드의 수를 세게 하려고 만들어 두는 것인데, 우리가 적은 적이 없어서 지금까지 눈에 띄지 않았다.

그런데 `kube-system`의 목록에는 `replicaset-controller`라는 파드가 없었다. `kube-controller-manager` 안에 들어 있기 때문이다. 11장의 `keep.sh`처럼 적힌 것과 지금을 견주어 좁히는 일을 맡은 것을 **컨트롤러**(controller)라고 한다. 파드의 수를 세는 것, 새 판으로 바꾸는 것, 노드의 소식을 듣는 것, 디스크를 노드에 붙이는 것까지 저마다 한 가지 일만 맡는다. 이렇게 작은 것이 마흔 개가 넘으니 하나씩 따로 띄우는 대신 프로그램 하나에 모아 두었고, 그것이 **컨트롤러 매니저**(kube-controller-manager)다. 안에서 어떻게 도는지는 [16장](/study/kubernetes/16-controllers)에서 따라가 본다.

클라우드에서 돌리는 클러스터에는 하나가 더 붙는다. 로드밸런서를 만들어 달라고 클라우드에 부탁하거나, 사라진 서버를 노드 목록에서 지우는 [cloud-controller-manager](https://kubernetes.io/docs/concepts/architecture/#cloud-controller-manager)다. 부탁할 클라우드가 없는 노트북에는 이것도 없다.

### 이 넷은 누가 띄웠나

넷 다 파드로 떠 있었다. 그런데 파드를 만들려면 API 서버가 있어야 하고, 자리를 정하려면 스케줄러가 있어야 한다. 그 둘이 아직 없을 때 둘을 띄운 것은 누구일까. 답은 컨트롤 플레인 노드의 폴더에 있다.

```bash
docker exec saessak-control-plane ls /etc/kubernetes/manifests
```

```text
etcd.yaml
kube-apiserver.yaml
kube-controller-manager.yaml
kube-scheduler.yaml
```

노드마다 도는 kubelet은 API 서버가 맡긴 파드 말고도, 이 폴더에 든 매니페스트를 읽어 [스스로 파드를 띄운다](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/). 아무에게도 묻지 않으니 API 서버가 없어도 된다. 이런 파드를 **정적 파드**(static pod)라고 하고, 이름 끝에 노드 이름이 붙는 것으로 알아볼 수 있다.

정적 파드는 지우려 해도 지워지지 않는다. `kubectl`에 보이는 것은 kubelet이 이런 것을 돌리고 있다고 알려 둔 모습이라, 거울에 비친 것을 지우는 셈이다. 워커 노드의 같은 폴더에 시험용 파드를 하나 적어 넣고 `kubectl delete`로 두 번 지워 보았다. 두 번 다 1분 남짓 뒤에 목록에 다시 나타났고, 그동안 컨테이너는 한 번도 다시 시작하지 않았다. 정말로 바꾸거나 멈추려면 폴더의 파일을 고치거나 뺀다. 이 폴더를 직접 다루는 일은 [48장](/study/kubernetes/48-kubeadm)에서 다시 나온다.

## 3. 노드의 부품

사무실을 보았으니 밭으로 간다. 1절에서 컨테이너를 띄웠다고 나온 `kubelet`은 `kube-system`의 목록에 없었다. 노드 안에서 찾아본다.

```bash
docker exec saessak-worker systemctl is-active kubelet containerd
docker exec saessak-worker crictl ps
```

```text
active
active

CONTAINER       …   STATE     NAME          …   POD                         NAMESPACE
14ab2c098a7cc   …   Running   api           …   farm-api-8497c59974-g8g99   farm
f23e7655924e7   …   Running   kindnet-cni   …   kindnet-jcfwn               kube-system
03344e4af7048   …   Running   kube-proxy    …   kube-proxy-75jr5            kube-system
```

kubelet과 containerd는 파드가 아니라 리눅스가 켜질 때 함께 켜지는 프로그램으로 돈다. 파드를 띄워 주는 쪽이 먼저 있어야 파드가 뜰 수 있어서다. 아래쪽은 10장에서 본 `crictl`로 이 노드의 컨테이너를 늘어놓은 것이다. 소라의 앱과 쿠버네티스의 부품이 한 노드에서 나란히 돈다.

**kubelet**은 노드마다 하나씩 있는 현장 책임자다. 자기 노드에 배정된 파드를 API 서버에서 받아 와, 적힌 대로 떠 있게 한다. 컨테이너를 직접 만들지는 않고 컨테이너 런타임인 containerd에 시킨다. 맡은 파드를 어떻게 지키는지는 앱을 죽여 보면 안다. farm-api에는 부르면 스스로 끝나 버리는 `/crash`라는 주소가 있다.

```bash
kubectl get pod farm-api-8497c59974-g8g99 -o wide
kubectl exec farm-api-8497c59974-g8g99 -- wget -qO- http://127.0.0.1:8080/crash
kubectl get pod farm-api-8497c59974-g8g99 -o wide
```

```text
NAME                        READY   STATUS    RESTARTS   AGE   IP           NODE             …
farm-api-8497c59974-g8g99   1/1     Running   0          28s   10.244.2.4   saessak-worker   …

command terminated with exit code 137

NAME                        READY   STATUS    RESTARTS     AGE   IP           NODE             …
farm-api-8497c59974-g8g99   1/1     Running   1 (2s ago)   30s   10.244.2.4   saessak-worker   …
```

가운데 줄은 앱이 죽으면서 명령도 함께 끊겼다는 말이고, 때에 따라 다른 문장이 나오기도 한다. 볼 것은 위아래의 차이다. 1절에서 파드를 지웠을 때는 이름이 다른 새 파드가 왔는데, 이번에는 이름도 IP 주소도 노드도 그대로이고 `RESTARTS`만 1이 되었다. 파드는 두고 그 안의 컨테이너만 다시 시작한 것이다. 이 파드의 기록을 `describe`로 다시 보면 누가 했는지도 나온다.

```text
Events:
  Type    Reason     Age               From               Message
  ----    ------     ----              ----               -------
  Normal  Scheduled  30s               default-scheduler  Successfully assigned …
  Normal  Pulled     2s (x2 over 26s)  kubelet            …
  Normal  Created    2s (x2 over 26s)  kubelet            … Container created
  Normal  Started    2s (x2 over 25s)  kubelet            … Container started
```

`x2`는 같은 일이 두 번 있었다는 표시다. kubelet의 줄은 모두 두 번인데 스케줄러의 줄은 한 번뿐이다. 노드를 새로 고를 일이 없으니 컨트롤 플레인의 손을 빌리지 않고 kubelet이 그 자리에서 끝냈다. 12장에서 없는 이미지를 되풀이해 받아 보던 것도 이 kubelet이었다. 이것으로 "저절로" 셋의 이름이 모두 나왔다.

kubelet은 소식을 알리는 일도 한다. 10초마다 API 서버에 살아 있다는 표시를 새로 적는다. 이 표시가 끊겼을 때 벌어지는 일은 5절에서 본다.

**kube-proxy**는 서비스를 맡는다. 12장에서 서비스는 떠 있는 프로그램이 아니라 노드마다 깔린 규칙이라고 했는데, 그 규칙을 깔고 고치는 것이 이것이다. 서비스의 주소로 온 요청을 어느 파드로 보낼지 리눅스에 적어 두면(보통 iptables라는 기능을 쓴다), 그다음부터는 커널이 알아서 넘긴다. 이름은 프록시지만 요청이 이 프로그램을 지나가지는 않는다. 규칙은 [34장](/study/kubernetes/34-kube-proxy)에서 한 줄씩 따라가 본다.

목록에 남은 이름은 둘이다. `kindnet`은 파드에 IP 주소를 주고 노드 사이의 길을 잇는다. 클러스터마다 다른 것을 골라 쓸 수 있는 부품이고, 고르는 이야기는 [31장](/study/kubernetes/31-pod-network)에 있다. `coredns`는 `farm-api`라는 이름을 서비스의 주소로 바꿔 준다([35장](/study/kubernetes/35-cluster-dns)).

그러고 보면 컨트롤 플레인 노드에도 `kindnet`과 `kube-proxy`가 있었다. kubelet과 containerd도 돈다. 컨트롤 플레인이 도는 곳도 노드 한 대이기 때문이다. 다만 앱이 몰려와 이 부품들의 자리를 빼앗지 않도록 막아 두어서 farm-api는 워커 노드에만 떴다. 막는 법은 [27장](/study/kubernetes/27-taints-spread)에서 배운다.

## 4. 파드 하나가 뜨기까지

부품을 다 만났으니 한 줄로 이어 본다. `kubectl apply`를 친 뒤 farm-api 파드 하나가 요청을 받기까지 이런 말이 오간다.

![apply부터 파드가 요청을 받기까지 다섯 부품이 API 서버를 사이에 두고 주고받는 열한 단계](/images/study-kubernetes/13-pod-start-light.png)
![apply부터 파드가 요청을 받기까지 다섯 부품이 API 서버를 사이에 두고 주고받는 열한 단계](/images/study-kubernetes/13-pod-start-dark.png)

소라가 파일을 넣으면(1번) API 서버가 문 셋을 거쳐 etcd에 적는다(2번). 소라의 화면에 `created`가 나오는 것이 이때다. 파드는 아직 하나도 없다.

디플로이먼트가 생겼다는 소식을 들은 컨트롤러 매니저가(3번) 틀대로 파드를 적는데, 노드 칸은 비워 둔다(4번). 실제로는 컨트롤러 둘이 2절에서 본 레플리카셋을 사이에 두고 이어서 하는 일이고, 그 속은 16장에서 펼쳐 본다. 스케줄러가 빈칸이 있는 파드를 보고(5번) 노드 이름을 적으면(6번), 그 노드의 kubelet이 제 몫이 생긴 것을 안다(7번).

여기까지는 모두 적는 일이었다. 컨테이너가 정말 뜨는 것은 8번이다. kubelet이 containerd에 시켜 네트워크를 잇고, 이미지가 없으면 받고, 컨테이너를 시작한다. 뜨고 나면 상태와 IP 주소를 알리고(9번), 파드가 준비된 것을 본 컨트롤러 매니저가(10번) 그 주소를 서비스 뒤의 목록에 넣는다(11번). kube-proxy가 이 목록을 보고 노드의 규칙을 고치면 비로소 요청이 온다.

이미지가 이미 있는 노드에서 세 번 재 보니, 2번에서 9번까지 0.6초쯤 걸렸다. 노드가 정해지는 6번까지는 0.1초도 되지 않았고, 나머지는 거의 다 8번에서 썼다. 이미지를 새로 받아야 한다면 8번만 길어진다.

순서를 알면 파드가 어디에서 멈췄는지도 짚을 수 있다. 파드가 목록에 아예 없으면 4번에 이르지 못한 것이다. `Pending`인데 `NODE` 칸이 비었으면 6번을 기다리는 중이고, 노드는 정해졌는데 `ContainerCreating`이나 `ErrImagePull`이면 8번에 걸려 있다. 상태 이름마다 확인할 것은 [57장](/study/kubernetes/57-troubleshooting)에 모아 두었다.

### 왜 서로 부르지 않나

점선은 API 서버가 알려 주는 소식이다. 그렇다고 API 서버가 부품을 찾아가는 것은 아니다. 부품이 먼저 API 서버에 연결을 걸어 두고 "내 일거리가 바뀌면 알려 달라"고 부탁해 둔 것이고, 이것을 **지켜보기**(watch)라고 한다.

컨트롤러 매니저가 스케줄러를 부르고 스케줄러가 kubelet을 부르면 더 빠를 것 같다. 하지만 그러면 하나가 자리를 비운 사이에 온 말은 사라진다. 지금 방식에서는 할 일이 장부에 남는다. 스케줄러가 잠깐 죽었다 살아나도, 노드 칸이 빈 파드는 그대로 적혀 있으니 돌아와서 이어 하면 된다. 부품을 하나 바꾸거나 더해도 다른 부품은 고칠 것이 없다.

일을 시키는 말은 이렇게 모두 API 서버를 거쳐 적힌다. 다만 1절의 그림에 그리지 않은 길이 하나 있다. `kubectl logs`, `kubectl exec`, `kubectl port-forward`를 치면 API 서버가 거꾸로 그 노드의 kubelet에 [직접 접속한다](https://kubernetes.io/docs/concepts/architecture/control-plane-node-communication/#api-server-to-kubelet). 컨테이너의 로그나 화면은 장부에 적힌 것이 아니라 노드에 있기 때문이다. 이때 쓰는 문이 kubelet의 10250번이다. 방화벽이 이 포트를 막으면 `kubectl get`은 멀쩡한데 `kubectl logs`만 실패하는 묘한 고장이 난다.

## 5. 부품이 멈추면

소라가 가장 궁금한 것은 이것이다. 사무실이 문을 닫으면 밭도 멈추는가. 컨트롤 플레인이 멈춰도 [떠 있는 앱은 계속 답한다](https://kubernetes.io/docs/tasks/debug/debug-cluster/#cluster-failure-modes).

![컨트롤 플레인이 멈춰 배포와 조회는 끊기지만, 요청은 노드의 규칙을 지나 파드에 닿는 모습](/images/study-kubernetes/13-two-paths-light.png)
![컨트롤 플레인이 멈춰 배포와 조회는 끊기지만, 요청은 노드의 규칙을 지나 파드에 닿는 모습](/images/study-kubernetes/13-two-paths-dark.png)

손님의 요청이 지나는 길에는 컨트롤 플레인이 없다. 노드에 깔린 규칙을 따라 파드로 가고, 규칙과 컨테이너는 이미 노드에 있다. 컨테이너가 죽더라도 3절에서 본 것처럼 kubelet이 그 자리에서 다시 시작한다. 끊기는 것은 바꾸는 길이다.

이 글의 실습에 쓴 클러스터에도 그 흔적이 남았다. 여럿이 함께 쓰다 몹시 붐빈 날의 `kube-system`에서 다섯 줄만 옮긴다.

```text
NAME                                            READY   STATUS    RESTARTS     AGE
coredns-559f6c778d-mq64v                        1/1     Running   0            10h
kube-apiserver-saessak-control-plane            1/1     Running   0            10h
kube-controller-manager-saessak-control-plane   1/1     Running   5 (9h ago)   10h
kube-proxy-75jr5                                1/1     Running   0            10h
kube-scheduler-saessak-control-plane            1/1     Running   5 (9h ago)   10h
```

스케줄러와 컨트롤러 매니저가 다섯 번씩 다시 시작했다. 이 둘은 여러 벌을 띄워도 한 벌만 일하도록, 지금은 내가 맡고 있다는 표시를 몇 초마다 API 서버에 새로 적는다. 붐벼서 제때 적지 못하자 스스로 끝났고, 그 노드의 kubelet이 다시 띄웠다. 그동안 나머지 부품의 `RESTARTS`는 0에서 움직이지 않았고, 붐비던 때 살펴본 앱의 파드도 마찬가지였다.

어느 부품이 멈췄느냐에 따라 못 하게 되는 일은 다르다.

| 멈춘 부품 | 이어지는 일 | 못 하게 되는 일 |
|---|---|---|
| API 서버나 etcd | 떠 있는 앱의 응답 | `kubectl`의 모든 명령 |
| 스케줄러 | 앱의 응답, 조회 | 새 파드의 자리 정하기 |
| 컨트롤러 매니저 | 앱의 응답, 조회 | 모자란 파드 채우기, 판 바꾸기 |
| 한 노드의 kubelet | 그 노드에 뜬 컨테이너 | 그 노드에서 띄우고 되살리기 |
| 한 노드의 kube-proxy | 이미 깔린 규칙 | 바뀐 파드의 주소 반영 |

어느 줄에서도 떠 있는 앱이 곧바로 멈추지는 않는다. 그렇다고 오래 두어도 된다는 뜻은 아니다. 컨트롤러 매니저가 멈춘 동안 노드까지 죽으면 빈자리를 채울 이가 없다. kubelet만 멈춘 노드도 문제다. 살아 있다는 표시가 50초 동안 오지 않으면 컨트롤 플레인은 그 노드가 죽은 것으로 보고, 12장에서 말한 5분을 더 기다린 다음 다른 노드에 새 파드를 띄운다.

부품이 아니라 컨트롤 플레인 노드가 통째로 꺼지면 이야기가 또 다르다. 1절의 목록에서 `coredns` 둘이 모두 `saessak-control-plane`에 있었다. 노트북의 이 클러스터에서 그 노드를 끄면 이름을 풀어 줄 것까지 사라져, 앱끼리 `farm-api`라는 이름으로 부르지 못한다. 운영에서는 이런 일이 없도록 컨트롤 플레인을 서버 셋 이상에 나눠 두거나(48장), 클라우드에 맡긴다([52장](/study/kubernetes/52-managed-kubernetes)).

### 스케줄러가 없는 척해 보기

표의 한 줄은 클러스터를 망가뜨리지 않고도 볼 수 있다. 파드에는 어느 스케줄러에게 맡길지 적는 칸이 있다. 여기에 있지도 않은 이름을 적으면, 그 파드에게는 스케줄러가 멈춘 것과 같다.

```yaml
# lonely.yaml
apiVersion: v1
kind: Pod
metadata:
  name: lonely
spec:
  schedulerName: nobody     # 이런 이름의 스케줄러는 없다
  containers:
    - name: api
      image: farm-api:2.0
```

```bash
kubectl apply -f lonely.yaml
kubectl get pod lonely -o wide
kubectl describe pod lonely
```

```text
pod/lonely created

NAME     READY   STATUS    RESTARTS   AGE   IP       NODE     …
lonely   0/1     Pending   0          30s   <none>   <none>   …

…
Events:                      <none>
```

30초가 지나도 `Pending`이고 `NODE`도 비어 있다. 눈여겨볼 것은 `Events`가 텅 빈 점이다. 자리가 모자라 뜨지 못하는 파드라면 스케줄러가 `FailedScheduling`이라는 이벤트로 까닭을 남긴다. 한 줄도 없다는 것은 이 파드를 들여다본 이가 아무도 없다는 뜻이다. 4절 그림의 5번에서 멈춰 있다.

그러면 스케줄러가 할 일을 손으로 대신해 본다. 이 파드의 자리는 `saessak-worker`라고 API 서버에 적어 보내는 것이 전부다.

```bash
kubectl create --raw /api/v1/namespaces/farm/pods/lonely/binding -f - <<'EOF'
{"apiVersion": "v1", "kind": "Binding", "metadata": {"name": "lonely"},
 "target": {"kind": "Node", "name": "saessak-worker"}}
EOF
kubectl wait --for=condition=Ready pod/lonely --timeout=20s
kubectl get pod lonely -o wide
```

```text
{"kind":"Status",…,"status":"Success","code":201}

pod/lonely condition met

NAME     READY   STATUS    RESTARTS   AGE   IP           NODE             …
lonely   1/1     Running   0          33s   10.244.2.5   saessak-worker   …
```

이름을 적자마자 떴다. 노드에 들어가지도, kubelet을 부르지도 않았다. 장부의 빈칸이 채워진 것을 본 kubelet이 나머지를 했다. 다 봤으면 `kubectl delete pod lonely`로 지운다.

### 어디부터 볼까

이제 소라의 처음 걱정에 답할 수 있다. 저절로 되던 일이 안 되면, 그 일을 하던 부품부터 의심한다.

- 새 파드가 이벤트도 없이 `Pending`에 머문다: 스케줄러
- 지운 파드가 채워지지 않고 `Pending`인 파드조차 없다: 컨트롤러 매니저
- 노드 하나의 파드만 뜨지 못하거나 되살아나지 않는다: 그 노드의 kubelet과 containerd
- `kubectl`의 명령이 모두 실패한다: API 서버와 etcd, 또는 거기까지 가는 길
- `logs`와 `exec`만 실패한다: API 서버에서 그 노드의 10250번으로 가는 길

::: tip 핵심 정리
- 컨트롤 플레인은 받아서 적고 정하는 쪽이고, 노드는 띄우는 쪽이다. API 서버와 etcd가 받아 적고, 스케줄러와 컨트롤러 매니저가 정한다.
- 스케줄러가 하는 일은 파드에 노드 이름을 적는 것이고, 컨테이너를 띄우고 되살리는 것은 그 노드의 kubelet이다.
- 부품은 서로를 부르지 않고 API 서버에 적힌 것을 지켜본다. 그래서 하나가 잠깐 멈춰도 할 일은 남는다.
- `logs`, `exec`, `port-forward`는 예외로, API 서버가 노드의 kubelet(10250번)에 직접 접속한다.
- 컨트롤 플레인의 넷은 kubelet이 노드의 폴더를 보고 띄운 정적 파드다. `kubectl delete`로는 멈추지 않는다.
- 컨트롤 플레인이 멈춰도 떠 있는 앱은 답한다. 배포하고, 늘리고, 빈자리를 채우는 일이 멈춘다.
:::

## 문제로 확인하기

::: quiz 확인
매니페스트에는 `replicas: 3`이 적혀 있다. 한 시간 전에 farm-api 파드 하나를 지웠는데 지금도 이런 모습이다. `kubectl`은 잘 되고 노드 셋도 모두 `Ready`다. 어느 부품이 멈췄다고 보는 것이 맞는가?

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-8497c59974-8926j   1/1     Running   0          3h
farm-api-8497c59974-g8g99   1/1     Running   0          3h
```

1. 스케줄러
2. 노드의 kubelet
3. 컨트롤러 매니저
4. kube-proxy

답: 3

모자란 것을 세어 파드를 만드는 일, 곧 4절 그림의 4번이 되지 않았다. 그 일은 컨트롤러 매니저 안의 컨트롤러가 한다.

스케줄러가 멈췄다면 파드는 만들어졌을 것이고, 노드가 정해지지 않아 `Pending`인 줄이 하나 보인다. kubelet이 멈췄다면 노드가 `NotReady`로 바뀐다. kube-proxy는 서비스의 규칙만 깔 뿐 파드의 수와는 상관이 없다.
:::

::: quiz 확인
API 서버가 10분 동안 멈췄다. 그사이에도 일어나는 일은 무엇인가?

1. 앱의 프로세스가 죽은 컨테이너가 같은 노드에서 다시 시작된다
2. 꺼진 노드에 있던 파드가 다른 노드에 새로 만들어진다
3. `replicas`를 늘린 파일을 넣으면 파드가 는다
4. `kubectl get pods`가 멈추기 직전의 목록을 보여 준다

답: 1

컨테이너를 되살리는 일은 그 노드의 kubelet이 혼자 한다. 맡은 파드가 무엇인지 이미 받아 두었으므로 API 서버가 답하지 않아도 할 수 있다.

나머지 셋은 모두 API 서버를 거친다. 새 파드를 만들려면 API 서버에 적어야 하고, 파일을 넣는 것도 목록을 보는 것도 API 서버에 보내는 요청이다. 하나도 되지 않는다.
:::

::: quiz 확인
스케줄러의 설정이 이상해 보여서, 소라가 다시 시작하려고 `kubectl delete pod -n kube-system kube-scheduler-saessak-control-plane`을 쳤다. 몇 분 뒤 목록에는 `AGE`가 1분인 같은 이름의 파드가 있는데, 스케줄러의 로그는 사흘 전부터 끊김 없이 이어져 있다. 까닭은 무엇인가?

1. 컨트롤러 매니저가 모자란 수를 채우며 옛 로그를 옮겨 왔다
2. 지운 파드가 다른 노드에서 다시 만들어졌다
3. etcd가 지우라는 요청을 거절했다
4. 진짜 컨테이너는 kubelet이 노드의 파일을 보고 돌리고 있고, 지운 것은 목록에 비친 모습뿐이다

답: 4

이름이 노드 이름으로 끝나는 정적 파드다. kubelet은 `/etc/kubernetes/manifests`의 파일대로 컨테이너를 돌리고, API 서버에는 이런 것이 돌고 있다고 비춰 둘 뿐이다. 비친 것을 지우면 kubelet이 다시 비추므로 `AGE`만 새로 시작한다. 정말로 바꾸려면 그 노드의 파일을 고친다.

컨트롤러 매니저가 채우는 것은 수가 적힌 파드이고, 새 파드로 로그를 옮겨 주지도 않는다. 지우라는 요청은 받아들여졌으니 거절된 것도 아니다.
:::

## 다음 챕터

[오브젝트와 매니페스트](/study/kubernetes/14-objects-manifests)에서는 부품들이 API 서버에 적고 읽던 것을 들여다본다. 매니페스트의 네 칸이 무엇을 뜻하고, 이름과 라벨이 무엇을 묶고 나누는지 본다.
