---
title: "컨트롤러와 조정 루프"
description: "지우는 족족 되살아나는 파드를 따라가며 누가 무엇을 보고 맞추는지 찾는다. 컨트롤러가 차례로 일을 넘기는 모습, 소식을 놓쳐도 괜찮은 까닭, 주인을 지울 때의 순서를 실제 출력으로 확인한다."
date: 2026-12-24
tags: [쿠버네티스, 컨트롤러, 조정 루프, 레플리카셋, watch, 가비지 컬렉션]
prev: /study/kubernetes/15-kubectl-apply
next: /study/kubernetes/17-pod
---

# 컨트롤러와 조정 루프

## 면접 질문

::: details Q1. (기본) 컨트롤러와 조정 루프란 무엇인가?
컨트롤러는 적힌 것과 지금을 견주어 차이를 줄이는 프로그램이다. 레플리카셋 컨트롤러라면 적힌 파드 수를 읽고, 라벨이 맞는 파드를 세고, 모자라면 만들고 넘치면 지운다. 한 번 맞추고 끝내지 않고 이 일을 끝없이 되풀이하는 것이 조정 루프다. 그래서 파드가 죽든 누가 손으로 지우든 다시 맞춰진다. 쿠버네티스의 기능은 대부분 이런 작은 루프로 되어 있고, 기본으로 딸려 오는 것은 컨트롤러 매니저라는 프로그램 하나에 모여 있다.
:::

::: details Q2. (기본) 디플로이먼트가 띄운 파드를 지우면 누가 되살리는가? 레플리카셋을 지우면?
파드를 지우면 레플리카셋 컨트롤러가 모자란 수를 채운다. 레플리카셋을 지우면 디플로이먼트 컨트롤러가 같은 틀로 레플리카셋을 다시 만들고, 그것을 본 레플리카셋 컨트롤러가 파드를 만든다. 노드는 스케줄러가 정하고, 컨테이너는 그 노드의 kubelet이 띄운다. 이들은 서로를 부르지 않는다. 저마다 API 서버에 적힌 것을 보고 제 몫만 한다. 그러니 앱을 내리려면 파드가 아니라 맨 위의 디플로이먼트를 고쳐야 한다.
:::

::: details Q3. (기본) `kubectl apply`가 탈 없이 끝났는데 앱은 아직 옛 판으로 답한다. 고장인가?
고장이 아닐 수 있다. `apply`가 끝났다는 것은 바라는 것이 API 서버에 적혔다는 뜻이다. 그 뒤에 컨트롤러와 스케줄러와 kubelet이 차례로 따라잡으므로, 그동안은 적힌 것과 실제가 다르다. 배포 스크립트라면 `kubectl rollout status`나 `kubectl wait`로 끝난 것을 확인하고 다음 일로 넘어가야 한다. 기다려도 끝나지 않으면 그때 고장을 찾는다.
:::

::: details Q4. (심화) 컨트롤러는 바뀐 것을 어떻게 알고, 소식을 놓치면 어떻게 되는가?
처음에 목록을 한 번 받고 그 뒤로는 바뀐 것만 받는다(watch). 받은 것은 메모리에 사본으로 두고, 들여다볼 오브젝트의 이름만 작업 줄에 세운다. 일꾼은 이름을 꺼내 사본에서 지금 상태를 세어 보고 맞춘다. 무슨 일이 있었는지가 아니라 지금 어떤지를 보고 정하므로(level-triggered), 소식을 놓치거나 두 번 받아도 결과가 같다. 연결이 오래 끊겨 이어 받을 수 없으면 목록부터 다시 받는다.
:::

::: details Q5. (심화) 디플로이먼트를 지우면 레플리카셋과 파드는 누가, 어떤 순서로 지우는가?
가비지 컬렉터라는 컨트롤러가 지운다. 딸린 오브젝트에는 주인이 `ownerReferences`로 적혀 있어서, 주인이 사라진 것을 찾아 지운다. 아무것도 붙이지 않으면 주인부터 지우고 딸린 것이 뒤따르므로(background), 명령이 끝난 뒤에도 파드가 잠시 남는다. `--cascade=foreground`는 딸린 것이 모두 사라진 다음에 주인을 지우고, `--cascade=orphan`은 주인만 지우고 딸린 것을 남긴다.
:::

::: info 학습 목표
- 파드나 레플리카셋을 지웠을 때 누가 무엇을 보고 되살리는지 설명할 수 있다.
- 이벤트를 읽고 디플로이먼트와 컨테이너 사이의 어느 층에서 멈췄는지 찾을 수 있다.
- 컨트롤러가 소식을 놓치거나 두 번 받아도 같은 결과에 이르는 까닭을 설명할 수 있다.
- 주인을 지우는 세 방식을 견주고 상황에 맞게 고를 수 있다.
- 적힌 것과 된 것을 가려서 확인하는 배포 스크립트를 짤 수 있다.
:::

::: tip 시작하기 전에
[15장](/study/kubernetes/15-kubectl-apply)을 마친 클러스터를 이어 쓴다. `farm` 네임스페이스에 farm-api 2.0 파드 셋이 떠 있고, `farm-api.yaml`에는 `replicas: 3`과 `farm-api:2.0`이 적혀 있으면 된다.
:::

이번에는 점검하는 날을 연습한다. 점검하는 동안에는 손님 요청을 받지 않도록 farm-api를 잠깐 내려 두기로 했다. 일을 맡은 개발자가 파드 셋을 한꺼번에 지웠는데, 2초 뒤에 보니 셋이 새로 떠 있다. 12장에서는 고맙던 일이 이번에는 걸림돌이다.

그러면 파드를 만들어 내는 쪽을 지우면 될 것이다. 14장에서 파드의 주인은 레플리카셋이라고 했다. 디플로이먼트가 파드 수를 맡기려고 만들어 둔 오브젝트다. 개발자는 그것을 지웠다.

```bash
kubectl get replicaset
kubectl delete replicaset farm-api-8497c59974
kubectl get replicaset
```

```text
NAME                  DESIRED   CURRENT   READY   AGE
farm-api-8497c59974   3         3         3       25s

replicaset.apps "farm-api-8497c59974" deleted from farm namespace

NAME                  DESIRED   CURRENT   READY   AGE
farm-api-8497c59974   3         0         0       0s
```

지우자마자 다시 물었는데 이름까지 똑같은 것이 벌써 와 있다. 나이는 0초이고, `CURRENT`가 0이니 파드는 아직 만들지 못했다. 4초 뒤에는 파드 셋도 돌아왔다. 지우는 족족 되살리는 이가 있고, 그것도 층마다 하나씩 있는 모양이다. 누가 어떻게 알고 하는 일인지 아래층부터 따라가 본다.

## 1. 온도 조절기

파드를 되살린 이가 하는 일은 11장의 `keep.sh`와 같다. 적어 둔 수와 떠 있는 수를 견주어 모자라면 띄우고 남으면 지우던 스크립트다. 함께 떠올렸던 온도 조절기도 그렇게 움직인다. 24도에 맞춰 두었는데 재 보니 21도면 보일러를 켠다. 누가 창문을 열어 두었는지는 묻지 않는다.

레플리카셋에도 이런 조절기가 붙어 있다. 14장에서 `spec`을 읽고 `status`를 적는다고 한 컨트롤러 가운데 하나로, 이름은 레플리카셋 컨트롤러다. 맞춰 둔 온도에 해당하는 것은 레플리카셋에 적힌 파드 수이고, 재 보는 것은 라벨이 맞는 파드의 수다. 셋이 적혀 있는데 세어 보니 둘이면 하나를 만든다. 이렇게 적힌 것과 지금의 차이를 줄이는 일을 **조정**(reconcile)이라고 한다. 한 번 맞췄다고 끝내지 않고 보고, 견주고, 맞추기를 끝없이 되풀이하므로 이 고리를 **조정 루프**(reconcile loop)라고 부른다.

셈한 결과는 `describe`에 나온다.

```bash
kubectl describe replicaset farm-api-8497c59974
```

```text
…
Selector:       app=farm-api,pod-template-hash=8497c59974
…
Controlled By:  Deployment/farm-api
Replicas:       3 current / 3 desired
…
```

`Selector`의 라벨이 붙은 파드를 세어 보니 셋(`current`)이고, 적힌 것도 셋(`desired`)이다. 차이가 없으니 지금은 할 일이 없다.

그런데 정말 세고 있는 것일까. 지워진 파드가 있을 때마다 하나씩 채워 넣기만 해도 지금까지 본 것과 똑같아 보인다. 가려내려면 거꾸로 넘치게 만들어 보면 된다. 같은 라벨 둘을 붙인 파드를 손으로 하나 띄운다.

```bash
kubectl run handmade --image=farm-api:2.0 --labels=app=farm-api,pod-template-hash=8497c59974
kubectl get pods
kubectl describe replicaset farm-api-8497c59974
```

```text
pod/handmade created

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-8497c59974-57qcx   1/1     Running   0          12s
farm-api-8497c59974-kdrpr   1/1     Running   0          12s
farm-api-8497c59974-shnzj   1/1     Running   0          12s

…
Events:
  Type    Reason            Age   From                   Message
  ----    ------            ----  ----                   -------
  …
  Normal  SuccessfulDelete  2s    replicaset-controller  Deleted pod: handmade
```

만들었다던 `handmade`가 목록에 없다. 빨리 물으면 꺼지는 모습이 잠깐 보이기도 한다. 맨 아래 이벤트를 보면 레플리카셋 컨트롤러가 지웠다. 세어 보니 넷이라 하나를 줄인 것이다. 사람이 일부러 띄웠다는 것은 따지지 않는다. 넷 가운데 `handmade`가 뽑힌 것도 손으로 만들어서가 아니라 가장 늦게 만들어서다. 수를 줄일 때는 아직 뜨지 못한 파드나 늦게 만든 파드부터 [고른다](https://kubernetes.io/docs/concepts/workloads/controllers/replicaset/#scaling-a-replicaset).

## 2. 디플로이먼트에서 파드까지

파드를 되살린 이는 찾았다. 그러면 레플리카셋은 누가 되살렸을까. 방금 본 출력에 `Controlled By: Deployment/farm-api`라는 줄이 있었다. 디플로이먼트에도 조절기가 따로 붙어 있다. 디플로이먼트 컨트롤러는 적힌 틀에 맞는 레플리카셋이 있는지 보고, 없으면 만든다. 이름이 똑같이 돌아온 것은 이름의 뒤쪽 글자를 틀에서 셈해 내기 때문이다. 틀이 그대로면 이름도 그대로다.

두 컨트롤러가 이어서 일하는 모습은 13장에서 본 이벤트로 볼 수 있다. `describe`는 하나에 딸린 것만 보여 주니, 이번에는 네임스페이스의 것을 한데 모아 본다. 창을 하나 더 열어 새 이벤트가 생기는 대로 찍히게 해 둔다.

```bash
kubectl get events --watch-only -o custom-columns='FROM:.reportingComponent,OBJECT:.involvedObject.name,MESSAGE:.message'
```

원래 창에서는 파드를 둘로 줄였다가 셋으로 되돌린다.

```bash
kubectl scale deployment farm-api --replicas=2
kubectl scale deployment farm-api --replicas=3
```

명령마다 이벤트가 몇 줄씩 찍힌다. 아래는 셋으로 되돌릴 때의 것이다.

```text
FROM                    OBJECT                      MESSAGE
…
deployment-controller   farm-api                    Scaled up replica set farm-api-8497c59974 from 2 to 3
replicaset-controller   farm-api-8497c59974         Created pod: farm-api-8497c59974-d7vf2
default-scheduler       farm-api-8497c59974-d7vf2   Successfully assigned farm/farm-api-8497c59974-d7vf2 to saessak-worker2
kubelet                 farm-api-8497c59974-d7vf2   Container image "farm-api:2.0" already present on machine …
kubelet                 farm-api-8497c59974-d7vf2   Container created
kubelet                 farm-api-8497c59974-d7vf2   Container started
```

일한 이를 적은 `FROM`을 위에서 아래로 읽어 보자. 디플로이먼트 컨트롤러가 한 일은 레플리카셋의 수를 2에서 3으로 고친 것뿐이고, 파드에는 손대지 않았다. 고쳐진 수를 본 레플리카셋 컨트롤러가 파드를 하나 만들었다. 이 파드에는 아직 갈 노드가 적혀 있지 않다. 스케줄러가 그 빈칸에 `saessak-worker2`를 적자, 그 노드의 kubelet이 컨테이너를 띄웠다.

![디플로이먼트에서 컨테이너까지, 부품마다 API 서버에 적힌 것을 보고 다음 것을 적는 모습](/images/study-kubernetes/16-controller-chain-light.png)
![디플로이먼트에서 컨테이너까지, 부품마다 API 서버에 적힌 것을 보고 다음 것을 적는 모습](/images/study-kubernetes/16-controller-chain-dark.png)

일하는 쪽끼리 바로 이어진 화살표는 하나도 없다. 디플로이먼트 컨트롤러가 레플리카셋 컨트롤러를 부르는 일은 없다는 뜻이다. 저마다 API 서버에 적힌 것을 보다가 제 몫이 보이면 하고, 한 일을 다시 API 서버에 적는다. 그렇게 적힌 것이 다음 차례의 일거리가 된다. [13장](/study/kubernetes/13-cluster-components)의 순서도에서 컨트롤러 매니저 하나로 그렸던 자리를 펼치면 이런 모습이다.

나눠 둔 덕에 하나하나는 단순하다. 레플리카셋 컨트롤러는 수만 셀 줄 알고, 새 판으로 바꾸는 순서는 디플로이먼트 컨트롤러가 안다. 컨트롤러 매니저라는 프로그램 하나에 이런 컨트롤러가 [마흔 개 넘게](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/) 들어 있다. 스케줄러와 kubelet은 따로 도는 프로그램이지만, 적힌 것을 보고 맞춘다는 점은 같다.

### 가운데를 고치면

층이 나뉘어 있다는 것을 모르고 가운데를 고치면 어떻게 될까. 디플로이먼트는 그대로 두고 레플리카셋의 수만 1로 줄여 본다.

```bash
kubectl scale replicaset farm-api-8497c59974 --replicas=1
kubectl get replicaset,pod
```

```text
replicaset.apps/farm-api-8497c59974 scaled

NAME                                  DESIRED   CURRENT   READY   AGE
replicaset.apps/farm-api-8497c59974   3         3         3       37s

NAME                            READY   STATUS    RESTARTS   AGE
pod/farm-api-8497c59974-kdrpr   1/1     Running   0          37s
pod/farm-api-8497c59974-nflhp   1/1     Running   0          4s
pod/farm-api-8497c59974-pshsn   1/1     Running   0          4s
```

`scaled`라는 답이 왔는데 몇 초 뒤에 보니 도로 3이다. 디플로이먼트에는 여전히 셋이라고 적혀 있으니 디플로이먼트 컨트롤러가 되돌려 놓았다. 그사이 애꿎은 파드 둘이 꺼지고 새로 떴다. 나이가 4초인 둘이 그것이다. 컨트롤러가 맞추고 있는 칸을 손으로 고치면 되돌려질 뿐 아니라 앱까지 흔들린다.

개발자의 일이 뜻대로 되지 않은 까닭도 여기에 있다. 파드도 레플리카셋도 결과일 뿐이고, 셋이라는 말은 맨 위의 디플로이먼트에 적혀 있었다. 앱을 내리고 싶으면 거기를 고친다.

```bash
kubectl scale deployment farm-api --replicas=0
kubectl get deployment,replicaset,pod
```

```text
deployment.apps/farm-api scaled

NAME                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/farm-api   0/0     0            0           67s

NAME                                  DESIRED   CURRENT   READY   AGE
replicaset.apps/farm-api-8497c59974   0         0         0       42s
```

파드만 사라지고 틀과 설정은 그대로 남았다. 점검이 끝났으면 `--replicas=3`으로 돌려놓는다. 파일에 적힌 수와도 다시 맞는다.

## 3. 바뀐 것을 어떻게 아나

레플리카셋 컨트롤러는 파드가 지워진 지 1초도 안 되어 새 파드를 만들었다. `keep.sh`는 1초마다 `docker ps`를 쳐서 알아챘다. 서버 한 대에서 셋을 셀 때는 그래도 된다. 하지만 마흔이 넘는 컨트롤러가 저마다 1초에 한 번씩 파드 수천 개의 목록을 달라고 하면 API 서버는 대답만 하다가 지친다. 그렇다고 뜸하게 물으면 늦게 안다.

그래서 묻는 대신 소식을 받는다. 한 번 걸어 두면 바뀔 때마다 API 서버가 알려 준다. 13장에서 본 지켜보기(watch)다. 2절의 이벤트 창도 이렇게 열려 있었다. 이번에는 파드를 지켜본다. 창 하나에 아래 명령을 걸어 두고, 다른 창에서 파드 하나를 지운다.

```bash
kubectl get pods --watch --output-watch-events
```

```text
EVENT      NAME                        READY   STATUS        …   AGE
ADDED      farm-api-8497c59974-g28ww   1/1     Running       …   14s
ADDED      farm-api-8497c59974-lftpq   1/1     Running       …   14s
ADDED      farm-api-8497c59974-mkrx5   1/1     Running       …   14s
MODIFIED   farm-api-8497c59974-g28ww   1/1     Terminating   …   17s
ADDED      farm-api-8497c59974-sq5jl   0/1     Pending       …   0s
…
MODIFIED   farm-api-8497c59974-sq5jl   1/1     Running       …   1s
…
DELETED    farm-api-8497c59974-g28ww   0/1     Completed     …   19s
```

처음 세 줄은 걸어 둔 순간에 이미 있던 파드다. 그다음부터는 바뀔 때마다 한 줄씩 온다. 지운 `g28ww`가 다 꺼지기도 전에 새 파드 `sq5jl`이 생기는 것도 보인다. 마지막 줄의 `Completed`는 `g28ww`의 앱이 끝내라는 말을 듣고 탈 없이 끝났다는 뜻이다.

컨트롤러도 같은 순서로 시작한다. 지금 있는 것의 목록을 한 번 받고, 그 뒤로는 바뀐 것만 받는다. 받은 것은 버리지 않고 메모리에 사본으로 쌓아 둔다. 그래서 파드가 몇인지 셀 때 API 서버까지 가지 않고 제 사본을 센다. API 서버로 가는 것은 무엇을 적을 때뿐이다.

### 이름만 적어 줄을 세운다

파드 하나가 지워지고 하나가 새로 뜨는 동안 소식은 열 번 넘게 왔다. 올 때마다 세고 맞추면 같은 일을 열 번 넘게 하게 된다. 그래서 컨트롤러는 소식을 받은 자리에서 일하지 않고, 들여다볼 오브젝트의 이름만 쪽지에 적어 줄을 세운다. 파드 소식이면 그 파드의 주인인 레플리카셋의 이름을 적는다. 같은 이름이 벌써 줄에 서 있으면 또 세우지 않는다. 이 줄을 **작업 줄**(work queue)이라고 한다.

![소식이 사본을 고치고 이름만 작업 줄에 서며, 일꾼이 사본을 세어 모자란 파드를 API 서버에 적는 모습](/images/study-kubernetes/16-watch-queue-light.png)
![소식이 사본을 고치고 이름만 작업 줄에 서며, 일꾼이 사본을 세어 모자란 파드를 API 서버에 적는 모습](/images/study-kubernetes/16-watch-queue-dark.png)

줄에서 쪽지를 꺼내는 것은 일꾼이다. 일꾼은 쪽지의 이름으로 사본에서 레플리카셋을 찾아 적힌 수를 읽고, 라벨이 맞는 파드를 세고, 모자라면 새 파드를 API 서버에 적는다. 일꾼은 기본으로 다섯이라 서로 다른 레플리카셋은 나란히 처리하지만, 같은 레플리카셋을 둘이 함께 만지는 일은 없다.

쪽지에는 이름뿐이다. 파드가 죽었다거나 둘이 지워졌다는 말은 적지 않는다. 그래도 되는 까닭은 4절에서 드러난다.

### 안 되면 쉬었다가 다시

파드를 만들려는데 거절당할 때도 있다. 파드를 둘로 줄인 다음, 이 네임스페이스에는 파드를 둘까지만 두라는 울타리를 치고(ResourceQuota, [25장](/study/kubernetes/25-requests-limits)) 셋으로 늘려 본다.

```bash
kubectl scale deployment farm-api --replicas=2
kubectl create quota farm-quota --hard=pods=2
kubectl scale deployment farm-api --replicas=3
kubectl get replicaset,pod
kubectl describe replicaset farm-api-8497c59974
```

```text
…
NAME                                  DESIRED   CURRENT   READY   AGE
replicaset.apps/farm-api-8497c59974   3         2         2       93s

NAME                            READY   STATUS    RESTARTS   AGE
pod/farm-api-8497c59974-lftpq   1/1     Running   0          51s
pod/farm-api-8497c59974-mkrx5   1/1     Running   0          51s

…
Events:
  Type     Reason        Age               From                   Message
  ----     ------        ----              ----                   -------
  …
  Warning  FailedCreate  13s               replicaset-controller  Error creating: pods "farm-api-8497c59974-79s27" is forbidden: exceeded quota: farm-quota, requested: pods=1, used: pods=2, limited: pods=2
  …
  Warning  FailedCreate  2s (x3 over 10s)  replicaset-controller  (combined from similar events): Error creating: …
```

레플리카셋은 셋을 바라는데 둘에 멈춰 있고, 파드 목록에는 멀쩡한 둘만 나온다. 만들어지지도 못한 파드는 목록에 없기 때문이다. 이렇게 수만 모자라고 이상한 파드가 보이지 않을 때는 한 층 위에 있는 레플리카셋의 이벤트를 본다. 거기에 `exceeded quota`, 정해 둔 수를 넘는다고 적혀 있다.

거절당한 컨트롤러는 포기하지 않고 쪽지를 다시 줄에 세운다. 다만 조금 쉬었다가 세우고, 쉬는 시간을 실패할 때마다 두 배로 늘린다. 이벤트에 남은 시각으로 재 보니 간격이 0.09초, 0.17초, 0.33초, 0.65초, 1.28초로 벌어졌다. 쉬는 시간은 [1000초](https://github.com/kubernetes/client-go/blob/v0.37.0/util/workqueue/default_rate_limiters.go)까지 늘어난다. 12장에서 이미지를 받지 못한 노드도 이렇게 간격을 벌려 가며 다시 받아 보았다.

그래서 막은 것을 치워도 바로 풀리지 않을 때가 있다. 50초쯤 두었다가 `kubectl delete quota farm-quota`로 울타리를 치웠더니, 셋째 파드는 36초가 더 지나서야 떴다. 쪽지가 다시 줄에 설 차례를 기다린 것이다. 까닭을 없앴는데도 그대로라면 다른 고장을 찾기 전에 조금 기다려 본다.

## 4. 몇 번을 해도 같은 결과

컨트롤러를 직접 짠다면, 파드가 죽었다는 소식이 올 때마다 하나씩 만드는 방법이 가장 먼저 떠오른다. 소식이 빠짐없이 한 번씩만 온다면 잘 돈다. 하지만 컨트롤러도 프로그램이라 멈췄다가 다시 뜨고, 네트워크는 끊긴다. 파드 셋을 지키는 일을 이렇게 짰을 때와 세어 보고 맞추게 짰을 때, 파드가 몇으로 끝나는지 셈해 본다.

| 벌어진 일 | 소식마다 하나 만들면 | 세어 보고 맞추면 |
|---|---:|---:|
| 하나가 죽고 소식이 한 번 왔다 | 3 | 3 |
| 하나가 죽고 소식이 두 번 왔다 | 4 | 3 |
| 하나가 죽었는데 소식을 놓쳤다 | 2 | 3 |
| 멈춘 사이에 둘이 죽었다 | 1 | 3 |

오른쪽은 늘 셋이다. 세어 보고 맞추는 쪽에게 소식은 이제 세어 보라고 울리는 초인종일 뿐이다. 무슨 일이 있었는지 따지지 않고 지금 몇인지를 세어 모자란 만큼 만든다. 하나를 놓쳤어도 다음번에 셀 때 드러나고, 다시 떴을 때는 처음부터 세고 시작한다.

왼쪽처럼 일어난 변화를 따라 움직이는 방식을 edge-triggered, 오른쪽처럼 지금의 수준을 보고 움직이는 방식을 level-triggered라고 한다. 쿠버네티스의 컨트롤러는 [뒤의 방식](https://github.com/kubernetes/community/blob/main/contributors/devel/sig-api-machinery/controllers.md)으로 짠다. 그래서 쪽지에는 이름만 있으면 된다. 무슨 일이 있었는지 적어 두어도 일꾼은 읽지 않는다.

### 지키는 이가 없는 동안

소식을 놓쳐도 정말 괜찮은지 해 보자. 클러스터의 컨트롤러를 끄는 대신 지킬 대상을 잠시 없앤다. `--cascade=orphan`을 붙이면 딸린 것은 두고 그것만 지운다. 디플로이먼트와 레플리카셋을 이렇게 지우면 파드 셋만 남고, 그 상태에서 파드 하나를 마저 지운다.

```bash
kubectl delete deployment farm-api --cascade=orphan
kubectl delete replicaset farm-api-8497c59974 --cascade=orphan
kubectl delete pod farm-api-8497c59974-c6lrf
kubectl get pods
```

```text
deployment.apps "farm-api" deleted from farm namespace

replicaset.apps "farm-api-8497c59974" deleted from farm namespace

pod "farm-api-8497c59974-c6lrf" deleted from farm namespace

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-8497c59974-lftpq   1/1     Running   0          3m27s
farm-api-8497c59974-mkrx5   1/1     Running   0          3m27s
```

이번에는 지운 파드가 되살아나지 않는다. 셋이라고 적힌 곳이 없어졌기 때문이다. 이제 파일을 다시 넣는다.

```bash
kubectl apply -f farm-api.yaml
kubectl get pods
```

```text
deployment.apps/farm-api created
service/farm-api unchanged

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-8497c59974-kmrrn   1/1     Running   0          2s
farm-api-8497c59974-lftpq   1/1     Running   0          3m33s
farm-api-8497c59974-mkrx5   1/1     Running   0          3m33s
```

디플로이먼트도 레플리카셋도 방금 새로 생겼는데, 파드는 셋이 아니라 하나만 만들었다. 그사이 하나가 지워졌다는 것은 어디에도 적혀 있지 않다. 컨트롤러는 라벨이 맞는 파드를 세어 보니 둘이라, 그 둘을 새 레플리카셋의 것으로 삼고 모자란 하나를 채웠을 뿐이다.

이렇게 몇 번을 해도 결과가 같은 성질을 **멱등성**(idempotency)이라고 한다. 하나 만들라는 말은 두 번 하면 둘이 생기지만, 셋이 되게 하라는 말은 열 번을 해도 셋이다. 15장에서 `apply`를 한 번 더 쳐도 `unchanged`이던 것도 같은 성질이다.

### 연결이 끊기면

지켜보던 연결이 끊기면 컨트롤러는 마지막으로 받은 소식 다음부터 이어서 달라고 한다. 어디까지 받았는지는 14장에서 본 `resourceVersion`으로 말한다. 그런데 API 서버는 지난 변화를 [5분쯤만](https://kubernetes.io/docs/reference/using-api/api-concepts/#efficient-detection-of-changes) 간직한다. 그보다 오래 끊겨 있었다면 이어 줄 것이 없다. 아주 옛 번호인 1 다음부터 달라고 해 보자.

```bash
kubectl get --raw '/api/v1/namespaces/farm/pods?watch=1&resourceVersion=1'
```

```text
{"type":"ERROR","object":{…,"message":"too old resource version: 1 (52150)","reason":"Expired","code":410}}
```

이 답을 받은 컨트롤러는 사본을 버리고 목록부터 다시 받는다. 끊긴 동안 무슨 일이 있었는지는 영영 모르지만, 목록에는 지금 모습이 모두 들어 있으니 아쉬울 것이 없다. 컨트롤러의 로그에서 `too old resource version`을 만나더라도 놀라지 않아도 된다.

### 여러 대를 띄워도 일하는 것은 하나

세어 보고 맞추는 방식에도 약한 자리는 있다. 같은 일을 맡은 컨트롤러 둘이 한꺼번에 세면, 둘 다 하나가 모자란다고 보고 하나씩 만들어 넷이 된다. 그래서 컨트롤러 매니저는 여러 대를 띄워 두어도 한 대만 일한다. 13장에서 말한, 지금은 내가 맡고 있다는 표시가 그것을 정한다. 이 표시도 `Lease`라는 오브젝트로 적혀 있다. `kubectl get lease -n kube-system`을 치면 `kube-controller-manager` 줄의 `HOLDER`에 지금 일하는 쪽의 이름이 나온다. 그쪽이 멈춰 표시를 제때 새로 적지 못하면, 기다리던 다른 한 대가 넘겨받는다. 컨트롤 플레인을 셋으로 늘리는 [48장](/study/kubernetes/48-kubeadm)에서 다시 만난다.

## 5. 지우기도 조정이다

되살아나는 까닭을 알았으니 이번에는 맨 위를 지운다. 디플로이먼트를 지우면 딸린 것까지 사라지는 것은 14장에서 보았다. 그런데 지운 직후를 들여다보면 한꺼번에 사라지는 것이 아니다.

```bash
kubectl delete deployment farm-api
kubectl get deployment,replicaset,pod
```

```text
deployment.apps "farm-api" deleted from farm namespace

NAME                            READY   STATUS        RESTARTS   AGE
pod/farm-api-8497c59974-kmrrn   1/1     Terminating   0          3s
pod/farm-api-8497c59974-lftpq   1/1     Terminating   0          3m34s
pod/farm-api-8497c59974-mkrx5   1/1     Terminating   0          3m34s
```

명령은 0.1초 만에 끝났고 디플로이먼트와 레플리카셋은 벌써 없다. 그런데 파드 셋은 아직 꺼지는 중이다. kubectl이 지운 것은 디플로이먼트 하나이고, 나머지는 컨트롤러 매니저 안의 **가비지 컬렉터**(garbage collector)가 뒤따라 지웠다. 이 컨트롤러는 오브젝트의 `ownerReferences`에 적힌 주인이 아직 있는지 보고, 주인이 없어진 것을 지운다. 디플로이먼트가 없어지면 레플리카셋이 주인을 잃고, 레플리카셋이 없어지면 파드가 주인을 잃는다. 있어야 할 것과 있는 것을 견주어 맞춘다는 점에서 지우기도 조정이다.

무엇부터 지울지는 `--cascade`로 고를 수 있다.

![background는 디플로이먼트부터, foreground는 파드부터 사라지고 orphan은 레플리카셋과 파드가 남는 모습](/images/study-kubernetes/16-delete-order-light.png)
![background는 디플로이먼트부터, foreground는 파드부터 사라지고 orphan은 레플리카셋과 파드가 남는 모습](/images/study-kubernetes/16-delete-order-dark.png)

아무것도 붙이지 않으면 [background](https://kubernetes.io/docs/concepts/architecture/garbage-collection/#cascading-deletion)다. 주인을 먼저 지우고 딸린 것은 뒤에서 치운다. 명령이 빨리 끝나는 대신, 끝났을 때 파드가 아직 남아 있을 수 있다.

파드까지 다 사라진 것을 보고 다음 일로 넘어가야 한다면 `--cascade=foreground`를 붙인다. 이번에는 아래부터 지운다. 파드가 모두 사라져야 레플리카셋이, 그다음에 디플로이먼트가 사라진다. 그동안 주인은 `foregroundDeletion`이라는 finalizer를 달고 기다리는데, 지우기 전에 끝낼 일이 있다는 14장의 그 표시다. 같은 앱으로 재 보니 명령은 1.8초 뒤에 끝났고, 곧바로 물었을 때 남은 파드가 없었다.

`--cascade=orphan`은 4절에서 쓴 것이다. 주인만 지우고 딸린 것은 둔다. 디플로이먼트의 셀렉터처럼 바꿀 수 없는 칸을 고치려고 지웠다가 다시 만들 때, 떠 있는 파드를 끄지 않고 할 수 있다. 남은 것의 라벨이 새 셀렉터에 맞으면 4절에서처럼 새로 만든 쪽이 제 것으로 삼는다. 맞지 않으면 레플리카셋과 파드가 주인 없이 계속 돌고, 아무도 치워 주지 않으니 사람이 지운다.

### 적힌 것과 된 것

명령이 먼저 끝나고 일은 뒤따라오는 것은 지울 때만이 아니다. `kubectl apply`도 바라는 것을 API 서버에 적으면 끝난다. 이것을 잊은 배포 스크립트는 엉뚱한 답을 낸다. `farm-api.yaml`을 다시 넣어 앱을 살린 다음, 급히 1.0으로 되돌리는 날이라고 하자. 이미지를 `farm-api:1.0`으로 고쳐 넣고 잘 됐는지 곧바로 불러 본다.

```bash
kubectl apply -f farm-api.yaml
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

{…, "version": "2.0", "pod": "farm-api-8497c59974-96snk"}
```

되돌렸는데 2.0이 답한다. 실패한 것이 아니라 너무 일찍 물었다. `kubectl rollout status deployment/farm-api`로 끝날 때까지 기다렸다가 다시 부르면 `"version": "1.0"`이라고 답한다. 적힌 것과 실제가 잠깐 어긋났다가 시간이 지나면 맞아떨어지는 이런 성질을 최종 일관성(eventual consistency)이라고 한다. 어긋나 있는 동안은 고장이 아니다.

배포 스크립트처럼 클러스터를 다루는 프로그램을 직접 만든다면, 컨트롤러가 지키는 것을 따라 지키면 된다.

- 적은 다음에는 될 때까지 기다린다. `kubectl rollout status`나 15장의 `kubectl wait`가 그 일을 한다.
- 몇 번을 돌려도 같은 결과가 되게 짠다. 하나 늘리는 대신 셋으로 맞추고, `create` 대신 `apply`를 쓴다. 그래야 중간에 멈춘 스크립트를 처음부터 다시 돌릴 수 있다.
- 컨트롤러가 맞추는 칸을 함께 고치지 않는다. 2절의 레플리카셋처럼 서로 되돌리는 동안 파드만 죽고 뜬다.

kubectl 없이 API를 직접 부르는 프로그램이라면 하나를 더 본다. 오브젝트에 적힌 것이 바뀔 때마다 `metadata.generation`의 번호가 오르고, 컨트롤러는 몇 번까지 보고 맞췄는지를 `status.observedGeneration`에 적는다. 두 번호가 다르면 `status`의 나머지 칸은 고치기 전의 이야기다. `rollout status`도 이 둘이 같아지기를 먼저 기다린다. 이런 규칙을 지키며 조정 루프를 직접 짜 보는 일은 [59장](/study/kubernetes/59-operator)에서 한다.

확인을 마쳤으면 파일을 `farm-api:2.0`으로 돌려놓고 `kubectl apply -f farm-api.yaml`을 한 번 더 친다.

::: tip 핵심 정리
- 컨트롤러는 적힌 것과 지금을 견주어 차이를 줄이는 일을 끝없이 되풀이한다. 모자라면 만들고 넘치면 지운다.
- 디플로이먼트 컨트롤러는 레플리카셋을, 레플리카셋 컨트롤러는 파드를 맞춘다. 스케줄러가 노드를 적으면 kubelet이 컨테이너를 띄운다. 서로 부르지 않고 API 서버에 적힌 것을 보고 움직인다.
- 결과를 지우면 되살아난다. 바꾸고 싶으면 맨 위에 적힌 것을 고친다.
- 소식은 세어 볼 때를 알릴 뿐이고, 할 일은 지금 상태를 세어 정한다. 그래서 소식을 놓치거나 두 번 받아도 결과가 같다.
- 주인을 지우면 가비지 컬렉터가 딸린 것을 치운다. 다 사라진 뒤에 명령이 끝나게 하려면 `--cascade=foreground`를 붙인다.
- `apply`가 끝난 것은 적혔다는 뜻이다. 다 됐는지는 `kubectl rollout status`나 `kubectl wait`로 확인한다.
:::

## 문제로 확인하기

::: quiz 확인
farm-web을 새로 올리고 30초를 기다렸는데 파드가 하나도 보이지 않는다. `kubectl get deployment,replicaset,pod`에서 farm-web의 것은 이 두 줄뿐이었다. 까닭을 알려면 무엇을 봐야 하는가?

```text
NAME                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/farm-web   0/2     0            0           31s

NAME                                  DESIRED   CURRENT   READY   AGE
replicaset.apps/farm-web-76ff95d559   2         0         0       31s
```

1. `kubectl logs deployment/farm-web`에 찍힌 앱의 로그
2. 스케줄러가 노드를 고르지 못한 까닭
3. `kubectl describe replicaset farm-web-76ff95d559`의 이벤트
4. 노드에 farm-web의 이미지가 들어 있는지

답: 3

디플로이먼트 컨트롤러는 제 일을 했다. 레플리카셋이 있고 거기에 2라고 적혀 있다. 그런데 파드가 하나도 없으니 막힌 곳은 파드를 만드는 레플리카셋 컨트롤러다. 이벤트에는 `Error creating: pods "farm-web-76ff95d559-" is forbidden: … serviceaccount "farm-web" not found`가 찍혀 있었다. 매니페스트에 적은 서비스 어카운트(파드의 신원)를 만들지 않은 것이다.

노드를 고르는 일과 이미지를 받는 일은 파드가 생긴 다음의 이야기다. 거기서 막혔다면 `Pending`이나 `ErrImagePull`인 파드가 목록에 보인다. 로그도 떠 있는 컨테이너가 있어야 나온다.
:::

::: quiz 확인
레플리카셋에 5가 적혀 있고 파드 다섯이 떠 있었다. 컨트롤러 매니저가 1분쯤 멈춘 사이에 파드 셋이 지워졌고, 개발자가 셀렉터에 맞는 라벨을 붙인 파드 하나를 손으로 띄웠다. 다시 뜬 레플리카셋 컨트롤러는 파드를 몇 개 만드는가?

답: 2 | 2개 | 둘 | 두 개

다시 뜬 컨트롤러는 목록을 받아 세어 본다. 남은 둘에 손으로 띄운 하나를 더해 셋이고, 적힌 수는 5이니 둘이 모자란다. 손으로 띄운 파드도 라벨이 맞으면 함께 센다.

3이라고 답했다면 지워진 수만큼 채운다고 본 것이다. 컨트롤러는 멈춘 사이에 몇이 지워졌는지 알지 못하고, 알 필요도 없다.
:::

::: quiz 확인
시험이 끝난 앱을 지우고 파드가 정말 없어졌는지 확인하는 스크립트다. 돌려 보면 늘 `남았다`가 나온다. 어떻게 고치는 것이 좋은가?

```bash
kubectl delete deployment farm-api
if [ -z "$(kubectl get pods -l app=farm-api -o name)" ]; then echo "치웠다"; else echo "남았다"; fi
```

1. 첫 줄에 `--cascade=foreground`를 붙인다
2. 첫 줄에 `--cascade=orphan`을 붙인다
3. 첫 줄 앞에서 레플리카셋을 먼저 지운다
4. 첫 줄을 한 번 더 친다

답: 1

아무것도 붙이지 않으면 디플로이먼트만 지우고 명령이 끝난다. 파드는 가비지 컬렉터가 뒤따라 지우므로 둘째 줄이 물을 때는 아직 꺼지는 중이다. foreground는 딸린 것이 모두 사라진 다음에 끝나니 같은 스크립트가 `치웠다`라고 답한다. 두 줄 사이에 `kubectl wait --for=delete pod -l app=farm-api`를 넣어도 된다.

orphan은 파드를 일부러 남기는 옵션이다. 레플리카셋을 먼저 지우면 디플로이먼트 컨트롤러가 곧바로 다시 만든다. 한 번 더 지우면 디플로이먼트가 이미 없다는 오류가 날 뿐, 파드가 사라질 때까지 기다려 주지는 않는다.
:::

## 다음 챕터

[파드](/study/kubernetes/17-pod)에서는 지금까지 맨 아래층으로만 나오던 파드를 열어 본다. 컨테이너를 그대로 띄우면 될 것을 왜 한 겹 감쌌는지, 한 파드에 컨테이너를 둘 넣으면 무엇을 함께 쓰는지 본다.
