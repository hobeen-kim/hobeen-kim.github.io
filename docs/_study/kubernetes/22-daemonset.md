---
title: "데몬셋: 노드마다 하나씩"
description: "로그를 모으는 프로그램은 노드마다 꼭 하나씩 있어야 한다. 파드의 수 대신 노드를 세는 데몬셋을 만들어 보고, 컨트롤 플레인에도 띄우고, 새 판으로 바꿀 때 무엇이 다른지 본다."
date: 2026-12-24
tags: [쿠버네티스, 데몬셋, 노드, 로그, 톨러레이션]
prev: /study/kubernetes/21-configmap-secret
next: /study/kubernetes/23-statefulset
---

# 데몬셋: 노드마다 하나씩

## 면접 질문

::: details Q1. (기본) 데몬셋은 디플로이먼트와 무엇이 다른가?
디플로이먼트는 파드가 몇 개인지를 지키고, 데몬셋은 노드마다 하나씩인지를 지킨다. 그래서 데몬셋에는 `replicas`가 없다. 조건에 맞는 노드의 수가 곧 파드의 수라서, 노드가 들어오면 파드가 하나 늘고 노드가 빠지면 하나 준다. 로그나 지표를 모으는 프로그램, 네트워크 부품처럼 그 노드의 일을 그 노드에서 해야 하는 것에 쓴다. 요청을 받는 앱은 손님의 수에 맞춰 늘려야 하므로 디플로이먼트에 맡긴다.
:::

::: details Q2. (기본) 데몬셋을 만들었는데 컨트롤 플레인 노드에는 파드가 없다. 까닭은 무엇인가?
컨트롤 플레인 노드에 앱을 받지 않는다는 표시인 테인트가 붙어 있기 때문이다. 데몬셋이라고 이 표시를 무시하지는 않는다. 그 노드에도 띄우려면 파드의 틀에 `node-role.kubernetes.io/control-plane`을 견딘다는 톨러레이션을 적는다. kube-proxy가 컨트롤 플레인에도 떠 있는 것은 모든 테인트를 견디게 적혀 있어서다.
:::

::: details Q3. (심화) 데몬셋을 새 판으로 바꿀 때 디플로이먼트와 순서가 다른 까닭은 무엇인가?
기본 설정의 데몬셋은 노드 하나의 옛 파드를 먼저 지우고 그 자리에 새 파드를 띄운다. 노드의 포트나 파일을 붙잡고 있는 프로그램은 한 노드에 둘이 함께 뜰 수 없으므로, 옛것이 비켜야 새것이 들어간다. 대신 바꾸는 동안 그 노드에는 잠깐 아무것도 없다. 둘이 함께 있어도 되는 프로그램이라면 `maxSurge`를 1로, `maxUnavailable`을 0으로 적어 새것을 먼저 띄우게 할 수 있다.
:::

::: info 학습 목표
- 어떤 프로그램을 데몬셋에 맡겨야 하는지 고를 수 있다.
- 데몬셋을 만들고, 파드가 몇 개 뜰지 노드를 보고 셈할 수 있다.
- 컨트롤 플레인 노드나 라벨이 붙은 노드에만 파드를 띄울 수 있다.
- 새 판이 노드를 하나씩 돌며 바뀌는 모습을 읽고, 멈춘 롤아웃을 고칠 수 있다.
:::

::: tip 시작하기 전에
[21장](/study/kubernetes/21-configmap-secret)까지 쓰던 클러스터에서 이어 간다. farm-api 셋과 farm-web 둘이 떠 있으면 된다. 이 장에서는 farm-web을 쓰지 않아, 출력에서 그 파드들의 줄은 덜어 냈다.
:::

아침에 민지가 전화를 걸어 왔다. 어제 저녁에 새싹농장 화면이 한참 열리지 않았다고 한다. 소라는 farm-api의 로그부터 찾아보려 했다. 그런데 밤사이 새 판이 올라가서 어제 저녁에 떠 있던 파드는 하나도 남아 있지 않다. 파드 하나를 지워 보면 무엇이 곤란한지 바로 드러난다. 이름은 자기 화면에 나온 것을 넣는다.

```bash
kubectl delete pod farm-api-8497c59974-cnwvc
kubectl logs farm-api-8497c59974-cnwvc
```

```text
pod "farm-api-8497c59974-cnwvc" deleted from farm namespace

error: error from server (NotFound): pods "farm-api-8497c59974-cnwvc" not found in namespace "farm"
```

파드가 사라지면 그 파드의 로그도 볼 수 없다. 컨테이너가 화면에 찍은 말은 노드의 `/var/log/pods` 아래에 파일로 쌓이는데, 파드가 지워지면 이 파일도 [함께 치워지기](https://kubernetes.io/docs/concepts/cluster-administration/logging/#how-nodes-handle-container-logs) 때문이다.

그러니 로그를 남기려면 파일이 치워지기 전에 누군가 읽어서 다른 곳으로 보내야 한다. 파일은 노드마다 따로 있다. 읽는 프로그램도 노드마다 하나씩 있어야 한다.

## 1. 노드마다 있어야 하는 것

소라는 디플로이먼트부터 떠올렸다. 워커 노드가 둘이니 `replicas`를 2로 적으면 하나씩 나뉘어 뜨지 않을까. 대개는 그렇게 된다. 스케줄러가 되도록 파드를 흩어 놓기 때문이다. 하지만 디플로이먼트가 지키는 것은 둘이라는 수뿐이고, 어디에 뜨는지는 약속하지 않는다.

![로그를 읽는 파드 둘이 한 노드에 몰려 다른 노드가 빈 모습과, 노드마다 하나씩 놓인 모습](/images/study-kubernetes/22-one-per-node-light.png)
![로그를 읽는 파드 둘이 한 노드에 몰려 다른 노드가 빈 모습과, 노드마다 하나씩 놓인 모습](/images/study-kubernetes/22-one-per-node-dark.png)

왼쪽처럼 둘이 한 노드에 몰려도 디플로이먼트가 보기에는 아무 문제가 없다. 그동안 옆 노드의 로그는 아무도 읽지 않는다. 노드를 한 대 늘렸을 때도 마찬가지다. 누군가 기억했다가 숫자를 3으로 고쳐야 한다.

이럴 때 쓰는 것이 **데몬셋**(DaemonSet)이다. 수를 적는 대신 노드마다 하나씩이라고 정해 두면, 쿠버네티스가 노드를 세어 오른쪽처럼 맞춘다. 데몬(daemon)은 뒤에서 조용히 도는 프로그램을 부르는 유닉스의 오래된 말이다.

12장에서 만든 클러스터에도 이미 데몬셋이 돌고 있다. 앱의 네임스페이스가 아니라 쿠버네티스가 스스로 쓰는 `kube-system`에 있다.

```bash
kubectl get daemonset -n kube-system
```

```text
NAME         DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR            …
kindnet      3         3         3       3            3           kubernetes.io/os=linux   …
kube-proxy   3         3         3       3            3           kubernetes.io/os=linux   …
```

13장에서 노드마다 하나씩 보이던 `kindnet`과 `kube-proxy`가 데몬셋이 만든 파드였다. 하나는 노드의 파드에 주소를 주고, 하나는 노드에 서비스의 규칙을 깐다. 둘 다 옆 노드의 일을 대신해 줄 수 없다. `DESIRED`가 3인 것은 누가 3이라고 적어서가 아니라 노드가 셋이기 때문이다.

데몬셋에 맡길 것은 이렇게 노드를 돌보는 프로그램이다. 로그를 모으는 것, 노드의 CPU와 메모리를 재는 것, 디스크를 붙여 주는 것([41장](/study/kubernetes/41-csi-snapshot))이 그렇다. farm-api처럼 요청을 받는 앱은 맡기지 않는다. 노드마다 하나씩이라 고르게 퍼지는 것은 좋아 보이지만, 손님이 몰릴 때 파드만 늘릴 수가 없다.

## 2. 만들어 보기

로그를 읽는 파드를 노드마다 하나씩 두어 보자. 로그를 모아서 보는 이야기는 [56장](/study/kubernetes/56-metrics-logs)에 있다. 여기서는 노드의 로그 폴더에 farm-api의 것이 무엇이 있는지 10초마다 찍기만 하는 `log-agent`를 만든다. 첫머리는 이렇다.

```yaml
# log-agent.yaml
apiVersion: apps/v1
kind: DaemonSet              # 노드마다 하나씩
metadata:
  name: log-agent
spec:
  selector:
    matchLabels:
      app: log-agent
  template:
    metadata:
      labels:
        app: log-agent
```

디플로이먼트와 견주면 `kind`가 다르고 `replicas`가 없다. 셀렉터로 파드를 세고 틀로 파드를 찍어 내는 것은 같다. 그 틀에 넣을 파드를 바로 아래에 이어 적는다.

```yaml
    spec:
      terminationGracePeriodSeconds: 5     # 끝낼 때 5초만 기다린다
      containers:
        - name: agent
          image: busybox:1.37
          command:
            - sh
            - -c
            - while true; do date +%T; ls /logs | grep ^farm_farm-api; sleep 10; done
          volumeMounts:
            - name: logs
              mountPath: /logs
              readOnly: true               # 읽기만 한다
      volumes:
        - name: logs
          hostPath:
            path: /var/log/pods            # 노드의 폴더를 그대로 붙인다
```

`hostPath`는 파드가 뜬 노드의 폴더를 컨테이너에 그대로 보여 준다. 보통 앱이 쓰면 노드의 비밀까지 들여다볼 수 있어 위험하고, 다른 노드로 가면 다른 폴더가 보인다([39장](/study/kubernetes/39-k8s-volumes)). 그런데 `log-agent`는 바로 그 노드의 폴더를 보려고 띄우는 것이라 여기에 맞는다. 유예 시간을 5초로 줄인 것은 17장의 `notice`처럼 셸이 끝내라는 신호를 듣지 않아서다.

```bash
kubectl apply -f log-agent.yaml
kubectl rollout status daemonset/log-agent
kubectl get daemonset log-agent
kubectl get pods -o wide
```

```text
daemonset.apps/log-agent created

…
daemon set "log-agent" successfully rolled out

NAME        DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE   NODE SELECTOR   AGE
log-agent   2         2         2       2            2           <none>          4s

NAME                        READY   STATUS    …   IP            NODE              …
farm-api-8497c59974-7b9xv   1/1     Running   …   10.244.2.31   saessak-worker    …
farm-api-8497c59974-kj8qw   1/1     Running   …   10.244.1.50   saessak-worker2   …
farm-api-8497c59974-qwkbg   1/1     Running   …   10.244.1.49   saessak-worker2   …
log-agent-4gffd             1/1     Running   …   10.244.2.32   saessak-worker    …
log-agent-7f6q4             1/1     Running   …   10.244.1.52   saessak-worker2   …
```

수를 적지 않았는데 `DESIRED`가 2다. 워커 노드 둘에 하나씩 떴다. `saessak-worker2`에 뜬 쪽이 무엇을 보고 있는지 물어본다.

```bash
kubectl logs log-agent-7f6q4
```

```text
11:21:56
farm_farm-api-8497c59974-kj8qw_f9a1bb66-fce3-4520-af77-d413ac4f1b54
farm_farm-api-8497c59974-qwkbg_5a9bd9fc-1a14-4f76-b7a3-f91505357027
```

폴더의 이름은 네임스페이스, 파드의 이름, 파드마다 다른 고유 번호를 이은 것이다. 같은 노드에 있는 둘만 보이고 `saessak-worker`에 있는 `7b9xv`는 보이지 않는다. 그쪽은 그 노드의 `log-agent`가 맡는다.

### 지워도 그 노드에 다시 뜬다

파드 하나를 지우면 디플로이먼트처럼 새 파드가 생긴다. 다른 점은 자리다.

```bash
kubectl delete pod log-agent-7f6q4
kubectl rollout status daemonset/log-agent
kubectl get pods -l app=log-agent -o wide
```

```text
pod "log-agent-7f6q4" deleted from farm namespace

…
daemon set "log-agent" successfully rolled out

NAME              READY   STATUS    …   AGE   IP            NODE              …
log-agent-4gffd   1/1     Running   …   15s   10.244.2.32   saessak-worker    …
log-agent-jlr46   1/1     Running   …   2s    10.244.1.55   saessak-worker2   …
```

몇 번을 지워도 새 파드는 빈 노드로 간다. 데몬셋을 돌보는 컨트롤러가 파드를 만들 때 갈 곳을 정해서 적어 넣기 때문이다. 새 파드를 꺼내 보면 우리가 적은 적 없는 칸이 있다.

```bash
kubectl get pod log-agent-jlr46 -o jsonpath='{.spec.affinity.nodeAffinity}'
```

```text
{"requiredDuringSchedulingIgnoredDuringExecution":{"nodeSelectorTerms":[{"matchFields":[{"key":"metadata.name","operator":"In","values":["saessak-worker2"]}]}]}}
```

길지만 뜻은 하나다. 이름이 `saessak-worker2`인 노드에만 놓으라는 조건이다. 컨트롤러는 파드가 없는 노드를 찾아 이런 조건을 붙인 파드를 만들고, 노드에 [놓는 일은 스케줄러가](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/#how-daemon-pods-are-scheduled) 한다. 그래서 그 노드에 자리가 없으면 데몬셋의 파드도 보통 파드처럼 `Pending`으로 기다린다. 이런 조건을 직접 적는 법은 [26장](/study/kubernetes/26-scheduler)에 있다.

### 노드가 늘고 줄면

노드가 새로 들어오면 정말 저절로 하나 더 뜰까. 노트북의 클러스터에 노드를 더하기는 번거로우니 라벨로 흉내 낸다. 라벨은 파드만이 아니라 노드에도 붙일 수 있다. `log-agent.yaml`의 `terminationGracePeriodSeconds` 위에 두 줄을 더해, 표시가 붙은 노드만 세게 한다.

```yaml
      nodeSelector:
        saessak.example/logs: "true"       # 이 라벨이 붙은 노드에만
```

이 라벨이 붙은 노드는 아직 없다. 파일을 넣으면 떠 있던 둘이 사라지고 `DESIRED`가 0이 된다. 거기서 노드 하나에 라벨을 붙인다. 데몬셋의 눈으로 보면 세어야 할 노드가 하나 새로 생긴 것이다.

```bash
kubectl apply -f log-agent.yaml
kubectl wait --for=delete pod -l app=log-agent --timeout=1m
kubectl get daemonset log-agent
kubectl label node saessak-worker2 saessak.example/logs=true
kubectl rollout status daemonset/log-agent
kubectl get daemonset log-agent
```

```text
daemonset.apps/log-agent configured

…

NAME        DESIRED   CURRENT   READY   …   NODE SELECTOR               …
log-agent   0         0         0       …   saessak.example/logs=true   …

node/saessak-worker2 labeled

…
daemon set "log-agent" successfully rolled out

NAME        DESIRED   CURRENT   READY   …   NODE SELECTOR               …
log-agent   1         1         1       …   saessak.example/logs=true   …
```

라벨을 붙이자 1초 만에 파드가 떴다. 데몬셋은 손대지 않았다. `kubectl label node saessak-worker2 saessak.example/logs-`처럼 키 뒤에 `-`를 붙여 라벨을 떼면, 파드가 지워지고 `DESIRED`는 다시 0이 된다.

흉내를 내려고 썼지만 `nodeSelector`는 실제로도 자주 쓴다. GPU가 꽂힌 노드에만 GPU를 살피는 프로그램을 두는 식이다. 확인했으면 라벨을 떼고, 더했던 두 줄을 지운 파일을 다시 넣어 둘이 뜬 모습으로 돌려놓는다.

노드를 따라 늘어난다는 것은 자원도 노드의 수만큼 곱해서 든다는 뜻이다. 메모리를 50MB 쓰는 작은 프로그램도 노드가 백 대면 모두 5GB를 쓴다. 데몬셋에 맡길 프로그램은 가벼울수록 좋다.

## 3. 컨트롤 플레인에도 띄우기

`log-agent`가 둘인 것이 마음에 걸린다. 노드는 셋이고, 1절의 `kube-proxy`는 셋이 떠 있었다. 빠진 곳은 컨트롤 플레인이다. API 서버와 스케줄러의 로그가 거기에 쌓이니 그 노드의 로그도 모으고 싶다.

13장에서 컨트롤 플레인 노드는 앱이 몰려오지 않게 막아 두었다고 했다. 막는 데 쓰는 표시가 **테인트**(taint)다. 노드에 붙여 두면 스케줄러가 파드를 그 노드에 놓지 않는다.

```bash
kubectl describe node saessak-control-plane | grep Taints
```

```text
Taints:             node-role.kubernetes.io/control-plane:NoSchedule
```

이 표시가 있어도 괜찮다고 파드에 적어 두면 그 파드는 들어갈 수 있다. 이렇게 적는 것을 **톨러레이션**(toleration), 우리말로 하면 견딤이라고 한다. 테인트와 톨러레이션을 고르고 적는 법은 [27장](/study/kubernetes/27-taints-spread)에서 배우니, 지금은 방금 본 것을 견디게만 한다. `containers` 바로 위에 더한다.

```yaml
      tolerations:
        - key: node-role.kubernetes.io/control-plane
          operator: Exists                 # 이 테인트가 있어도
          effect: NoSchedule               # 놓아도 된다
```

```bash
kubectl apply -f log-agent.yaml
kubectl rollout status daemonset/log-agent
kubectl get pods -l app=log-agent -o wide
```

```text
daemonset.apps/log-agent configured

…
daemon set "log-agent" successfully rolled out

NAME              READY   STATUS    …   AGE   IP            NODE                    …
log-agent-5f6zb   1/1     Running   …   16s   10.244.0.6    saessak-control-plane   …
log-agent-6rv6g   1/1     Running   …   9s    10.244.2.42   saessak-worker          …
log-agent-rtw49   1/1     Running   …   3s    10.244.1.66   saessak-worker2         …
```

이제 셋이다. 인터넷의 예제에는 `operator: Exists` 한 줄만 적은 것이 많다. 키를 적지 않으면 어떤 테인트든 모두 견딘다는 뜻이 된다. `kube-proxy`가 그렇게 적혀 있다. 어느 노드에서든 꼭 있어야 하는 부품이라면 맞지만, 그 밖의 프로그램에는 들어가도 되는 곳만 적는 편이 낫다.

적지 않았는데 붙어 있는 톨러레이션도 있다. 데몬셋의 파드를 `kubectl describe pod`로 보면 `Tolerations:`에 여섯 줄이 더 보인다. 노드가 힘들거나 막혀 있어도 견디라고 [컨트롤러가 붙인 것](https://kubernetes.io/docs/concepts/workloads/controllers/daemonset/#taints-and-tolerations)이다. 그래서 점검하려고 새 파드를 받지 않게 막아 둔 노드에도 데몬셋의 파드는 뜬다. 노드의 소식이 끊겼을 때도 다르다. 보통 파드는 5분쯤 뒤에 지워지고 다른 노드에 새로 뜨지만, 데몬셋의 파드는 그대로 남는다. 그 노드의 일을 다른 노드에서 할 수는 없으니 옮길 까닭이 없다.

## 4. 바꾸기

`log-agent`가 10초마다 찍는 것이 너무 잦아 보인다. 파일에서 `sleep 10`을 `sleep 30`으로 고쳐 넣고, 어떤 순서로 바뀌는지 지켜본다. 새 창을 하나 열어 파드를 지켜보는 명령을 먼저 띄워 둔다.

```bash
# 새 창에서
kubectl get pods -l app=log-agent -o wide --watch
# 원래 창에서
kubectl apply -f log-agent.yaml
```

```text
NAME              READY   STATUS        …   NODE                    …
log-agent-rtw49   1/1     Terminating   …   saessak-worker2         …
log-agent-hpfwj   0/1     Pending       …   saessak-worker2         …
log-agent-hpfwj   1/1     Running       …   saessak-worker2         …
log-agent-5f6zb   1/1     Terminating   …   saessak-control-plane   …
log-agent-wcflc   0/1     Pending       …   saessak-control-plane   …
log-agent-wcflc   1/1     Running       …   saessak-control-plane   …
log-agent-6rv6g   1/1     Terminating   …   saessak-worker          …
log-agent-t6hkb   0/1     Pending       …   saessak-worker          …
log-agent-t6hkb   1/1     Running       …   saessak-worker          …
```

지나간 줄 가운데 파드마다 두세 줄만 남겼다. 한 노드의 옛 파드를 지우고, 그 자리에 새 파드를 띄우고, 새 파드가 뜬 것을 보고 다음 노드로 간다. 노드의 순서는 저마다 다를 수 있다.

![노드 셋이 차례로 옛 파드를 비우고 새 파드로 바뀌는 시간의 흐름](/images/study-kubernetes/22-rolling-order-light.png)
![노드 셋이 차례로 옛 파드를 비우고 새 파드로 바뀌는 시간의 흐름](/images/study-kubernetes/22-rolling-order-dark.png)

12장의 디플로이먼트와는 앞뒤가 뒤집혔다. 디플로이먼트는 새 파드를 먼저 띄우고 옛것을 내렸다. 데몬셋이 띄우는 것 가운데는 노드의 포트를 열거나 노드의 파일을 붙잡고 있는 프로그램이 많다. 그런 프로그램은 한 노드에 둘이 함께 뜰 수 없으니, 옛것부터 지워야 새것이 들어갈 자리가 난다.

대신 그림의 점선처럼 노드마다 비는 때가 생긴다. 재 보니 6초쯤이었고, 그 가운데 5초는 옛 파드가 끝나기를 기다린 시간이다. 진짜 수집기는 어디까지 읽었는지 노드의 파일에 적어 두었다가, 다시 떴을 때 거기부터 읽어 이 틈을 메운다.

둘이 함께 있어도 되는 프로그램이라면 디플로이먼트처럼 새것을 먼저 띄울 수도 있다. `spec` 바로 아래에 이렇게 적는다. `log-agent`에는 넣지 않고 넘어간다.

```yaml
  updateStrategy:
    rollingUpdate:
      maxSurge: 1                # 새것을 하나 더 띄우고
      maxUnavailable: 0          # 비는 노드는 없게 한다
```

두 줄을 꼭 함께 적는다. `maxUnavailable`의 기본값이 1이라서, `maxSurge`만 적으면 `may not be set when maxUnavailable is non-zero`라며 거절당한다. 바꾸는 때를 사람이 정하고 싶으면 `updateStrategy.type`을 `OnDelete`로 둔다. 파일을 넣어도 아무 일이 없다가, 사람이 파드를 지운 노드만 새 판으로 뜬다. 네트워크 부품처럼 잘못되면 노드가 통째로 끊기는 것을 조심스럽게 바꿀 때 쓴다.

### 잘못된 판을 올리면

이미지의 판을 잘못 적어 보자. `busybox:1.37`을 `busybox:1.73`으로 고쳐 넣는다. 없는 판이다.

```bash
kubectl apply -f log-agent.yaml
kubectl rollout status daemonset/log-agent --timeout=30s
kubectl get pods -l app=log-agent -o wide
```

```text
daemonset.apps/log-agent configured

…
Waiting for daemon set "log-agent" rollout to finish: 1 out of 3 new pods have been updated...
error: timed out waiting for the condition

NAME              READY   STATUS             …   NODE                    …
log-agent-9tn8w   0/1     ImagePullBackOff   …   saessak-worker2         …
log-agent-t6hkb   1/1     Running            …   saessak-worker          …
log-agent-wcflc   1/1     Running            …   saessak-control-plane   …
```

첫 노드에서 걸렸고 나머지 둘은 옛 파드 그대로다. 새 파드가 뜬 것을 보고 다음 노드로 가기 때문에 고장이 번지지 않았다. 그래도 `saessak-worker2`는 지금 로그를 읽는 파드가 없다. 옛것을 먼저 지웠으니 디플로이먼트처럼 옛 파드가 버텨 주지 않는다.

고치는 법은 같다. 파일을 `1.37`로 돌려놓고 다시 넣는다.

```bash
kubectl apply -f log-agent.yaml
kubectl rollout status daemonset/log-agent
kubectl get pods -l app=log-agent -o wide
```

```text
daemonset.apps/log-agent configured

…
daemon set "log-agent" successfully rolled out

NAME              READY   STATUS    …   AGE   IP            NODE                    …
log-agent-khxmw   1/1     Running   …   2s    10.244.1.76   saessak-worker2         …
log-agent-t6hkb   1/1     Running   …   53s   10.244.2.46   saessak-worker          …
log-agent-wcflc   1/1     Running   …   59s   10.244.0.7    saessak-control-plane   …
```

걸려 있던 파드만 새것으로 바뀌었다. 나머지 둘은 이미 그 틀로 찍은 것이라 건드리지 않았다. 다 보았으면 `kubectl delete -f log-agent.yaml`로 치운다.

::: tip 핵심 정리
- 데몬셋은 조건에 맞는 노드마다 파드를 하나씩 둔다. `replicas`가 없고 노드의 수가 파드의 수를 정한다.
- 로그 수집기나 네트워크 부품처럼 그 노드의 일을 하는 프로그램에 쓴다. 요청을 받는 앱에는 쓰지 않는다.
- 컨트롤러가 갈 노드를 적어 파드를 만들고, 놓는 일은 스케줄러가 한다. `nodeSelector`로 노드를 추릴 수 있다.
- 컨트롤 플레인처럼 테인트가 붙은 노드에 띄우려면 톨러레이션을 적는다. 점검하려고 새 파드를 받지 않게 해 둔 노드에는 적지 않아도 뜬다.
- 새 판은 노드를 하나씩 돌며 옛 파드를 지운 자리에 띄운다. 새 파드가 뜨지 못하면 거기서 멈춘다.
:::

## 문제로 확인하기

::: quiz 확인
컨트롤 플레인 노드 하나와 워커 노드 다섯으로 된 클러스터가 있다. 컨트롤 플레인에는 `node-role.kubernetes.io/control-plane:NoSchedule` 테인트가 붙어 있고, 워커 하나는 점검하려고 새 파드를 받지 않게 막아 두었다. 톨러레이션과 `nodeSelector`를 적지 않은 데몬셋을 만들면 파드는 몇 개 뜨는가?

답: 5 | 5개 | 다섯 | 다섯 개

컨트롤 플레인의 테인트는 견딘다고 적지 않았으니 그 노드에는 뜨지 않는다. 막아 둔 워커는 다르다. 데몬셋의 파드에는 막힌 노드를 견디는 톨러레이션이 저절로 붙어서, 디플로이먼트의 파드가 가지 못하는 그 노드에도 하나가 뜬다. 그래서 워커 다섯에 하나씩이다.
:::

::: quiz 확인
노드가 열 대인 클러스터에서 지표를 모으는 데몬셋의 이미지를 새 판으로 바꿨다. 한 시간 뒤에 보니 이렇다. 무슨 일이 생긴 것인가?

```text
NAME            DESIRED   CURRENT   READY   UP-TO-DATE   AVAILABLE
node-exporter   10        10        9       1            9
```

1. 노드 한 대가 클러스터에서 빠졌다
2. 새 판이 첫 노드에서 뜨지 못해 롤아웃이 멈췄고, 아홉 대는 옛 판이 돌고 있다
3. 아홉 대는 새 판으로 바뀌었고 마지막 한 대가 남았다
4. 새 판이 모두 떴고 한 대만 다시 시작하는 중이다

답: 2

`UP-TO-DATE`는 새 틀로 찍은 파드의 수다. 한 시간이 지나도 1이고 준비된 것은 아홉이니, 처음 바꾼 하나가 준비되지 못해 다음 노드로 넘어가지 못한 것이다. 그 노드에는 지금 지표를 모으는 파드가 없다.

아홉 대가 바뀌었다면 `UP-TO-DATE`가 9였을 것이다. 노드가 빠졌다면 데몬셋이 세는 노드가 줄어 `DESIRED`부터 9가 된다.
:::

::: quiz 확인
개발자가 farm-api를 데몬셋으로 바꾸자고 한다. 노드마다 하나씩 떠서 고르게 퍼지기 때문이다. 이대로 바꾼 다음 모종 철에 접속이 세 배로 늘면 어떤 일을 겪는가?

1. 데몬셋의 파드에는 서비스를 붙일 수 없어 요청이 닿지 않는다
2. 파드가 노드마다 셋씩 늘어나 메모리가 모자라진다
3. 스케줄러가 파드를 한 노드로 몰아 고르게 퍼지지 않는다
4. 파드를 늘리려면 노드를 늘려야 한다

답: 4

데몬셋에는 파드의 수를 적는 칸이 없다. 노드 셋에 하나씩 셋이 떠 있다면, 노드에 자리가 남아 있어도 넷째 파드를 띄울 방법이 없다. 요청을 받는 앱은 디플로이먼트에 두고 수를 늘린다. 고르게 퍼뜨리고 싶은 것이라면 그렇게 하는 규칙이 따로 있다(27장).

서비스는 라벨로 파드를 찾으므로 누가 만든 파드인지 가리지 않는다. 붙일 수는 있다.
:::

## 다음 챕터

[스테이트풀셋: 이름이 있는 파드](/study/kubernetes/23-statefulset)에서는 농장의 기록을 담는 farm-db를 클러스터에 올린다. 디플로이먼트로 띄운 데이터베이스가 무엇을 잃는지 보고, 이름과 디스크가 그대로 돌아오게 만든다.
