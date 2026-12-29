---
title: "자리가 모자랄 때: 우선순위와 쫓아내기"
description: "아무도 지우지 않은 파드가 사라지는 까닭을 하나씩 만들어 본다. 급한 파드가 밀어낼 때, 노드가 힘들어 내보낼 때, 사람이 노드를 비울 때를 구분하고, 한꺼번에 비지 않게 PodDisruptionBudget을 적는다."
date: 2026-12-24
tags: [쿠버네티스, 우선순위, 축출, PodDisruptionBudget]
prev: /study/kubernetes/27-taints-spread
next: /study/kubernetes/29-hpa
---

# 자리가 모자랄 때: 우선순위와 쫓아내기

## 면접 질문

::: details Q1. (기본) 우선순위가 높은 파드가 들어갈 자리가 없으면 어떻게 되는가?
스케줄러가 우선순위가 더 낮은 파드를 내보내 자리를 만든다. 이것을 밀어내기(preemption)라고 한다. 밀려난 파드는 유예 시간 동안 하던 일을 마치고 지워지고, 디플로이먼트가 만든 것이라면 새 파드가 만들어져 자리가 날 때까지 `Pending`으로 기다린다. 우선순위를 적지 않은 파드는 모두 0이고, 같은 값끼리는 밀어내지 않는다.
:::

::: details Q2. (기본) OOMKilled와 kubelet의 축출은 어떻게 다른가?
OOMKilled는 컨테이너가 자기 한도를 넘었을 때 커널이 그 컨테이너를 죽인 것이다. 파드는 그대로 있고 같은 자리에서 다시 시작하므로 `RESTARTS`가 오른다. 축출은 노드에 남은 메모리나 디스크가 모자랄 때 kubelet이 파드를 통째로 끝내는 것이다. 그 파드는 끝난 채로 목록에 남아 다시 뜨지 않고, 디플로이먼트가 새 파드를 만든다. 앞은 그 앱의 한도를, 뒤는 노드 전체의 요청과 사용량을 살펴야 한다.
:::

::: details Q3. (기본) PodDisruptionBudget은 무엇을 막고 무엇을 막지 못하는가?
축출 API로 들어온 부탁만 막는다. `kubectl drain`이나 노드를 줄이는 도구가 이 API를 쓰므로, 노드를 비울 때 같은 앱의 파드가 한꺼번에 빠지지 않는다. `kubectl delete pod`, 디플로이먼트의 롤아웃, 노드가 죽는 일, 노드가 모자라 kubelet이 내보내는 일은 막지 못한다. 그래서 복제본을 둘 이상 여러 노드에 나눠 두는 일과 함께 써야 한다.
:::

::: details Q4. (심화) 노드의 메모리가 바닥나 간다. kubelet은 어느 파드부터 내보내는가?
요청보다 많이 쓰고 있는 파드가 먼저다. 그런 파드가 여럿이면 우선순위가 낮은 것부터, 우선순위도 같으면 요청을 더 많이 넘긴 것부터 나간다. 쓰는 양이 가장 많은 파드가 먼저 나가는 것이 아니다. QoS 등급으로 정하는 것도 아니지만, 요청을 적지 않은 `BestEffort`는 늘 요청을 넘긴 셈이라 앞줄에 선다.
:::

::: details Q5. (심화) 노드를 비우려는데 PodDisruptionBudget 때문에 끝나지 않는다. 무엇을 보는가?
`kubectl get pdb -A`에서 `ALLOWED DISRUPTIONS`가 0인 것을 찾는다. 까닭은 대개 셋 가운데 하나다. `minAvailable`이 복제본 수와 같거나, 복제본이 하나뿐이거나, 파드가 준비되지 않은 상태로 멈춰 있다. 앞의 둘은 `maxUnavailable: 1`로 고치거나 복제본을 늘려서 풀고, 마지막은 `unhealthyPodEvictionPolicy: AlwaysAllow`를 적어 고장 난 파드가 노드를 붙잡지 못하게 한다.
:::

::: info 학습 목표
- 우선순위를 적어 급한 앱이 먼저 자리를 얻게 하고, 밀려난 파드가 어떻게 되는지 설명할 수 있다.
- 사라진 파드의 이벤트와 상태를 보고 밀어내기, kubelet의 축출, OOM을 구분할 수 있다.
- PodDisruptionBudget을 적고, 한 번에 몇 개까지 비울 수 있는지 계산할 수 있다.
- 노드를 영영 비우지 못하게 만드는 예산을 찾아 고칠 수 있다.
:::

::: tip 시작하기 전에
[12장](/study/kubernetes/12-first-deploy)의 클러스터에 [25장](/study/kubernetes/25-requests-limits)까지 고친 `farm-api.yaml`이 떠 있으면 된다. kind의 노드는 메모리와 디스크가 모자라도 파드를 내보내지 않게 설정돼 있다. 그래서 2절에서 노드가 바닥나는 이야기는 공식 문서를 따라 쓰고, 실습은 파드 하나의 디스크 한도로 한다.
:::

모종 철이 시작된 주에, 소라는 아무도 지우지 않은 파드가 사라지는 일을 세 번 보았다. 월요일 아침에는 지난해 통계를 다시 셈하던 파드 하나가 없어졌고, 그 자리에 farm-api가 앉아 있었다. 수요일 새벽에는 farm-api 하나가 오류 표시만 남긴 채 새 파드로 바뀌었다. 금요일에는 소라가 서버 한 대를 점검하려고 비웠는데, 하필 farm-api 셋 가운데 둘이 그 서버에 있어서 함께 나갔다.

셋 다 고장은 아니다. 자리가 모자라거나 자리를 비워야 할 때 쿠버네티스가 원래 하는 일이다. 다만 내보낸 쪽이 저마다 다르고, 그래서 막는 방법도 다르다. 누가 무슨 까닭으로 내보냈는지 월요일부터 차례로 따라가 본다.

## 1. 급한 파드가 먼저 앉는다

[26장](/study/kubernetes/26-scheduler)에서 자리를 못 찾은 파드는 `Pending`으로 기다린다고 했다. 모종 철 아침 아홉 시에 farm-api를 하나 더 띄우려는데 노드가 꽉 차 있어도 그럴까. 자리를 차지한 것이 급할 것 없는 통계 일이라면 억울한 일이다.

꽉 찬 노드부터 만들어 보자. CPU를 잔뜩 요청해서 채울 수도 있지만, 얼마를 적어야 차는지는 노트북마다 다르다. 그래서 노드마다 딱 하나뿐인 자원을 지어내기로 한다. 쿠버네티스는 CPU와 메모리가 아니어도 노드에 이름과 수를 적어 두면 [요청으로 셈해 준다](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#extended-resources). 노드에 꽂힌 그래픽 카드를 셀 때 쓰는 방법이다. 이름은 `seat`, 자리라고 지었다.

```bash
kubectl patch node saessak-worker saessak-worker2 --subresource=status \
  -p '{"status":{"capacity":{"saessak.example/seat":"1"}}}'
```

이제 워커 노드마다 자리가 하나씩 있다. 두 자리를 지난해 통계를 다시 셈하는 일꾼 둘이 먼저 차지한다. 실제로 셈을 하지는 않고 자리만 붙잡고 있다.

```yaml
# stats-worker.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: stats-worker
spec:
  replicas: 2
  selector:
    matchLabels:
      app: stats-worker
  template:
    metadata:
      labels:
        app: stats-worker
    spec:
      terminationGracePeriodSeconds: 5   # 끝낼 때 5초까지만 기다린다
      containers:
        - name: worker
          image: busybox:1.37
          command: [sleep, infinity]
          resources:
            limits:
              saessak.example/seat: 1    # 자리 하나. 지어낸 자원은 요청도 같은 값이 된다
```

그다음에 온 것이 아침 아홉 시에 하나 더 띄우려는 farm-api다. 실험하기 쉽게 파드 하나로 적는다.

```yaml
# farm-api-rush.yaml
apiVersion: v1
kind: Pod
metadata:
  name: farm-api-rush
  labels:
    app: farm-api
spec:
  containers:
    - name: api
      image: farm-api:2.0
      resources:
        limits:
          saessak.example/seat: 1
```

```bash
kubectl apply -f stats-worker.yaml
kubectl rollout status deployment/stats-worker
kubectl apply -f farm-api-rush.yaml
kubectl describe pod farm-api-rush
```

```text
…
Events:
  Type     Reason            …  From               Message
  ----     ------            …  ----               -------
  Warning  FailedScheduling  …  default-scheduler  0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient saessak.example/seat. preemption: 0/3 nodes are available: 1 Preemption is not helpful for scheduling, 2 No preemption victims found for incoming pod.
```

앞부분은 26장에서 읽던 말이다. 컨트롤 플레인은 테인트 때문에 못 가고, 워커 둘에는 자리가 없다. 이번에는 `preemption:` 뒤도 보자. 다른 파드를 내보내면 들어갈 수 있는지까지 따져 보았다는 말이다. 답은 `No preemption victims found`, 내보낼 만한 파드가 없다고 한다.

통계 일꾼이 둘이나 있는데 왜 없다고 할까. 어느 쪽이 급한지 적어 준 적이 없기 때문이다. 사람이 보면 뻔하지만 스케줄러에게는 둘 다 똑같은 파드다.

### 순위를 적어 준다

파드의 급한 정도를 **우선순위**(priority)라고 하고 숫자로 적는다. 파드에 숫자를 바로 쓰지 않고, 이름을 붙인 `PriorityClass`를 만들어 두고 그 이름을 적는다.

```yaml
# priority.yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: farm-front
value: 1000              # 클수록 먼저다
description: 손님이 바로 쓰는 앱
---
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: farm-batch
value: -10               # 아무것도 적지 않은 파드(0)보다도 뒤다
description: 밀려나도 나중에 다시 하면 되는 일
```

```bash
kubectl apply -f priority.yaml
kubectl get priorityclass
```

```text
priorityclass.scheduling.k8s.io/farm-front created
priorityclass.scheduling.k8s.io/farm-batch created

NAME                      VALUE        …   PREEMPTIONPOLICY
farm-batch                -10          …   PreemptLowerPriority
farm-front                1000         …   PreemptLowerPriority
system-cluster-critical   2000000000   …   PreemptLowerPriority
system-node-critical      2000001000   …   PreemptLowerPriority
```

아래 둘은 처음부터 있던 것이다. [13장](/study/kubernetes/13-cluster-components)에서 본 CoreDNS와 kube-proxy 같은 부품이 이 이름을 달고 있다. 이들이 밀려나면 노드가 제구실을 못 하기 때문이다. 우리가 적을 수 있는 값은 [10억까지](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/#priorityclass)라서 실수로도 이 둘을 넘지 못한다.

`farm-api-rush.yaml`의 `spec:` 바로 아래에 `priorityClassName: farm-front` 한 줄을 넣는다. 통계 일꾼은 그대로 둔다. 아무것도 적지 않은 파드는 0이라 이미 1000보다 낮다. `farm-batch`는 조금 뒤에 순위를 나눌 때 쓴다.

우선순위는 만들어진 파드에서 고칠 수 없으므로, 기다리던 farm-api-rush를 지우고 다시 넣은 다음 곧바로 목록을 본다.

```bash
kubectl delete pod farm-api-rush
kubectl apply -f farm-api-rush.yaml
kubectl get pods -o wide
```

```text
…
NAME                            READY   STATUS        …   AGE   NODE              NOMINATED NODE
farm-api-rush                   0/1     Pending       …   0s    <none>            saessak-worker2
stats-worker-75568d9f5d-67tb4   1/1     Running       …   3s    saessak-worker    <none>
stats-worker-75568d9f5d-fffsh   0/1     Pending       …   0s    <none>            <none>
stats-worker-75568d9f5d-jgklc   1/1     Terminating   …   3s    saessak-worker2   <none>
```

원래 있던 farm-api 셋은 그대로라 덜어 냈다. 일꾼의 `AGE`는 앞에서 띄운 지 오래됐을수록 길게 나온다. 급한 파드를 넣자마자 통계 일꾼 하나가 꺼지기 시작했다. `NOMINATED NODE`는 스케줄러가 이 파드를 앉히려고 비우는 중인 노드다. 비워질 때까지 기다렸다가 다시 본다.

```bash
kubectl wait --for=condition=Ready pod/farm-api-rush --timeout=2m
kubectl get pods -o wide
kubectl get events --field-selector reason=Preempted
```

```text
pod/farm-api-rush condition met

…
NAME                            READY   STATUS    …   AGE   NODE              NOMINATED NODE
farm-api-rush                   1/1     Running   …   6s    saessak-worker2   <none>
stats-worker-75568d9f5d-67tb4   1/1     Running   …   9s    saessak-worker    <none>
stats-worker-75568d9f5d-fffsh   0/1     Pending   …   6s    <none>            <none>

LAST SEEN   TYPE     REASON      OBJECT                              MESSAGE
5s          Normal   Preempted   pod/stats-worker-75568d9f5d-jgklc   Preempted by pod 6ad375d3-… on node saessak-worker2
```

6초 만에 farm-api-rush가 앉았고, 일꾼 하나는 갈 곳을 잃었다. 이렇게 급한 파드가 들어가도록 스케줄러가 덜 급한 파드를 내보내는 일을 **밀어내기**(preemption)라고 한다. 월요일 아침에 통계 파드가 사라진 까닭이 이것이다. 이벤트의 `Preempted`가 증거로 남는다.

![자리가 찬 노드에서 통계 파드가 밀려나고 그 자리에 farm-api-rush가 들어가며, 새 통계 파드는 기다리는 모습](/images/study-kubernetes/28-preemption-light.png)
![자리가 찬 노드에서 통계 파드가 밀려나고 그 자리에 farm-api-rush가 들어가며, 새 통계 파드는 기다리는 모습](/images/study-kubernetes/28-preemption-dark.png)

밀려난 `jgklc`가 줄의 맨 뒤로 돌아간 것이 아니라는 점을 눈여겨보자. 그 파드는 지워졌고, 디플로이먼트가 모자란 수를 채우려고 `fffsh`라는 새 파드를 만들었다. 자리가 나면 이 새 파드가 처음부터 다시 일한다. 손으로 띄운 파드였다면 새로 만들어 줄 주인이 없으니 그대로 사라졌을 것이다.

내보낼 때도 예의는 지킨다. [18장](/study/kubernetes/18-pod-lifecycle)의 순서대로 SIGTERM을 보내고 유예 시간을 기다린다. `stats-worker`는 신호를 듣지 않는 `sleep`이라 적어 둔 5초를 꽉 채웠고, 그래서 급한 파드도 그만큼 늦게 떴다. 배치의 유예 시간을 짧게 적어 두면 그만큼 빨리 비켜 준다.

### 순위를 정하는 법

편한 대로 적다 보면 모든 앱이 1000이 된다. 모두가 급하면 아무도 급하지 않은 것과 같아서, 자리가 모자랄 때 다시 먼저 온 쪽이 차지한다. 새싹농장은 셋으로 나누기로 했다. 손님이 바로 쓰는 farm-api와 farm-web은 `farm-front`, 새벽에 다시 돌려도 되는 통계는 `farm-batch`, 나머지는 적지 않고 0으로 둔다.

줄을 앞에 서되 남을 내보내지는 않게 할 수도 있다. `PriorityClass`에 [`preemptionPolicy: Never`](https://kubernetes.io/docs/concepts/scheduling-eviction/pod-priority-preemption/#non-preempting-priority-class)를 적으면 자리가 저절로 날 때까지 기다린다. 이름만 보고 "나를 밀어내지 말라"로 읽기 쉬운데, 그런 뜻이 아니다. 자기보다 높은 파드가 오면 이 파드도 밀려난다.

`PriorityClass`는 네임스페이스에 속하지 않아 클러스터 어디서나 쓸 수 있다. 파드를 만들 수 있는 사람이면 누구든 `farm-front`를 적어 남의 파드를 내보낼 수 있다는 말도 된다. 여러 팀이 함께 쓰는 클러스터라면 25장의 `ResourceQuota`로 [어느 네임스페이스가 어느 클래스를 쓸지](https://kubernetes.io/docs/concepts/policy/resource-quotas/#resource-quota-per-priorityclass) 정해 둔다.

노트북에는 자리를 다툴 앱이 없으니, 우선순위 클래스까지 실험에 쓴 것을 모두 치운다. 마지막 명령은 노드에 지어낸 자리를 지운다.

```bash
kubectl delete -f farm-api-rush.yaml -f stats-worker.yaml -f priority.yaml
kubectl patch node saessak-worker saessak-worker2 --subresource=status --type=json \
  -p '[{"op":"remove","path":"/status/capacity/saessak.example~1seat"}]'
```

## 2. 노드가 힘들면 kubelet이 내보낸다

수요일 새벽에는 자리를 탐낸 파드가 없었다. 스케줄러도 아무 일을 하지 않았다. 이때 파드를 내보낸 것은 그 노드의 kubelet이다.

25장에서 요청은 자리를 잡아 두는 값일 뿐, 실제로 쓰는 양은 그보다 많을 수 있다고 했다. 한 노드의 파드 여럿이 한꺼번에 요청보다 많이 쓰면 노드에 남은 메모리가 바닥난다. 바닥까지 가면 kubelet과 containerd까지 멈춰 그 노드의 파드를 모두 잃는다. 그 지경이 되기 전에 몇을 내보내 나머지를 살리는 것이 **노드 압박 축출**(node-pressure eviction)이다.

kubelet은 10초마다 노드에 남은 양을 재고, [정해 둔 기준](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/#hard-eviction-thresholds)보다 적으면 움직인다. 따로 정하지 않은 리눅스 노드의 기준은 이렇다.

- 남은 메모리가 `100Mi`보다 적다.
- 노드의 디스크가 10%보다 적게 남았다. 이미지를 두는 디스크를 따로 쓴다면 그쪽은 15%다.
- 디스크에 파일을 더 만들 수 있는 수(아이노드)가 5%보다 적게 남았다.

디스크가 모자랄 때는 끝난 컨테이너와 아무도 쓰지 않는 이미지부터 지운다. 그래도 모자라거나 모자란 것이 메모리라면 파드를 고른다.

### 누구부터 나가나

가장 많이 쓰는 파드가 먼저일 것 같지만 그렇지 않다. kubelet은 [세 가지를 차례로](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/#pod-selection-for-kubelet-eviction) 견준다.

1. 요청보다 많이 쓰고 있는 파드가 먼저 나간다.
2. 그런 파드가 여럿이면 우선순위가 낮은 것이 먼저다.
3. 우선순위도 같으면 요청을 더 많이 넘긴 것이 먼저다.

메모리를 `64Mi` 요청하고 `110Mi`를 쓰는 farm-api와, `512Mi`를 요청하고 `400Mi`를 쓰는 farm-db가 한 노드에 있다고 하자. 쓰는 양은 farm-db가 네 배 가까이 많지만 먼저 나가는 것은 farm-api다. farm-db는 달라고 한 만큼만 쓰고 있으니 약속을 어긴 적이 없다. 요청을 실제에 맞게 적어 두는 일이 자리를 잡는 데만 쓸모 있는 것이 아니라, 힘들 때 버티게도 해 주는 셈이다. 25장의 QoS 등급은 이 차례를 어림한 것이고, kubelet이 등급을 보고 고르지는 않는다. 아무것도 적지 않은 `BestEffort`가 앞줄에 서는 일이 많은 것은, 요청이 0이라 얼마를 쓰든 넘긴 것이 되기 때문이다.

기준을 넘긴 노드에는 [27장](/study/kubernetes/27-taints-spread)에서 본 것처럼 테인트가 붙어 새 파드가 오지 않는다. 숨통이 트인 뒤에도 5분은 그대로 둔다. 바로 풀면 새 파드가 몰려와 다시 모자라지기 쉽기 때문이다.

### OOM과 어떻게 다른가

메모리 때문에 죽는 일은 25장에서도 보았다. 그때는 한도를 넘긴 컨테이너가 `OOMKilled`로 죽었다. 둘은 죽이는 쪽도, 그 뒤에 벌어지는 일도 다르다.

![커널이 컨테이너를 죽이면 같은 파드에서 다시 뜨고, kubelet이 축출하면 기록만 남고 새 파드가 생기는 모습](/images/study-kubernetes/28-oom-vs-eviction-light.png)
![커널이 컨테이너를 죽이면 같은 파드에서 다시 뜨고, kubelet이 축출하면 기록만 남고 새 파드가 생기는 모습](/images/study-kubernetes/28-oom-vs-eviction-dark.png)

위쪽은 컨테이너가 제 한도를 넘긴 경우다. 노드에 메모리가 남아돌아도 일어난다. 파드는 그 자리에 있고 컨테이너만 다시 떠서 `RESTARTS`가 오른다. 아래쪽은 노드가 모자란 경우다. 한도를 넘지 않은 파드도 나갈 수 있다. 그 파드에서는 다시 뜨지 않고, 디플로이먼트가 만든 새 파드가 다른 자리를 찾는다. 그러니 앞의 것은 그 앱의 한도를, 뒤의 것은 노드에 있는 파드들의 요청을 살펴야 한다. 두 파드가 한 노드의 메모리를 다툴 때 어느 쪽이 어떻게 꺼지는지는 [Eviction과 oom_killer의 차이](/posts/infra/2025-09-05-podeviction)에 따로 적어 두었다.

### 직접 내보내 보기

우리 클러스터의 노드는 바닥이 나도 파드를 내보내지 않는다. kubelet이 지금 쓰는 설정을 물어보면 드러난다.

```bash
kubectl get --raw /api/v1/nodes/saessak-worker/proxy/configz | grep -o '"evictionHard":{[^}]*}'
```

```text
"evictionHard":{"imagefs.available":"0%","nodefs.available":"0%","nodefs.inodesFree":"0%"}
```

디스크 기준이 모두 0이다. kind의 노드는 노트북의 디스크를 함께 쓰므로, 노트북이 조금만 차도 파드가 쫓겨나는 일을 피하려고 이렇게 해 두었다. 메모리 기준은 아예 보이지 않는다. 기준을 하나라도 직접 적으면 적지 않은 나머지는 기본값이 아니라 [0이 되기 때문](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/#hard-eviction-thresholds)이다. 운영 노드에서 디스크 기준만 고쳤다가 메모리 쪽을 꺼 버리는 실수가 여기서 나온다.

노드를 바닥내는 대신 파드 하나의 디스크에 한도를 걸면 kubelet이 내보내는 모습을 볼 수 있다. `farm-api.yaml`의 `limits`에 한 줄을 더한다.

```yaml
            limits:
              memory: 128Mi
              ephemeral-storage: 50Mi    # 컨테이너가 노드의 디스크에 쓸 수 있는 양
```

컨테이너가 안에 적은 파일, 표준 출력으로 남긴 로그, `emptyDir`에 둔 것은 모두 노드의 디스크에 쌓인다. 파드가 사라지면 함께 사라지는 것들이라 [임시 저장소](https://kubernetes.io/docs/concepts/storage/ephemeral-storage/)(ephemeral storage)라고 부른다. 개발자가 로그를 파일로도 남기게 고쳤다고 치고, 한 파드에 60MB짜리 파일을 만든다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl get pods -l app=farm-api
kubectl exec farm-api-6cf7d7f7d6-59g6q -- dd if=/dev/zero of=/tmp/app.log bs=1M count=60
```

```text
…
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-6cf7d7f7d6-59g6q   1/1     Running   0          10s
farm-api-6cf7d7f7d6-fsf2f   1/1     Running   0          14s
farm-api-6cf7d7f7d6-pjsx2   1/1     Running   0          9s

60+0 records in
60+0 records out
62914560 bytes (60.0MB) copied, 0.329788 seconds, 181.9MB/s
```

한도를 넘겼는데도 메모리와 달리 바로 죽지 않는다. kubelet이 다음번에 디스크를 재 볼 때 걸린다. 이번에는 12초쯤 걸렸다. 1분쯤 기다렸다가 다시 본다.

```bash
kubectl get pods -l app=farm-api
kubectl describe pod farm-api-6cf7d7f7d6-59g6q
```

```text
NAME                        READY   STATUS      RESTARTS   AGE
farm-api-6cf7d7f7d6-59g6q   0/1     Completed   0          99s
farm-api-6cf7d7f7d6-fsf2f   1/1     Running     0          103s
farm-api-6cf7d7f7d6-pjsx2   1/1     Running     0          98s
farm-api-6cf7d7f7d6-wzwlz   1/1     Running     0          64s

…
Events:
  Type     Reason     Age   From               Message
  ----     ------     ----  ----               -------
  …
  Warning  Evicted    67s   kubelet            Pod ephemeral local storage usage exceeds the total limit of containers 50Mi.
  Normal   Killing    67s   kubelet            spec.containers{api}: Stopping container api
```

다시 시작한 것이 아니라 `59g6q`는 끝났고, 디플로이먼트가 `wzwlz`를 새로 만들어 셋을 채웠다. 왜 끝났는지는 이벤트의 `Evicted`에 적혀 있다.

`STATUS`의 `Completed`에는 속지 않아야 한다. kubelet은 이럴 때 유예 시간을 주지 않는데, farm-api가 그 짧은 틈에 스스로 종료 코드 0으로 끝나 버리면 할 일을 마친 것처럼 적힌다. 그 틈에 끝나지 못하면 `STATUS`는 `Error`나 `ContainerStatusUnknown`이 되고, `describe`의 위쪽에 `Status: Failed`와 `Reason: Evicted`가 함께 적힌다. 네 번 해 보니 두 번씩 갈렸다. 어느 쪽이든 이벤트에는 `Evicted`가 남는다.

쫓겨난 파드는 지워지지 않고 목록에 남는다. 까닭을 읽으라고 남겨 두는 것이라, 다 읽었으면 `kubectl delete pod`로 치운다. 이런 파드가 수십 개 쌓여 있다면 쫓겨나고 새로 뜨는 일이 밤새 되풀이된 것이다. 새 파드도 같은 앱이니 같은 파일을 또 쌓는다. 로그는 파일 대신 표준 출력으로 내보내면 kubelet이 크기를 보고 잘라 준다([56장](/study/kubernetes/56-metrics-logs)). 확인이 끝났으면 `ephemeral-storage` 줄을 지우고 다시 넣어 둔다.

## 3. 우리가 비울 때는 예산을 둔다

금요일의 일은 앞의 둘과 다르다. 쿠버네티스가 알아서 한 것이 아니라 소라가 시킨 일이다. 서버를 고치거나 쿠버네티스의 판을 올리려면 그 노드의 파드를 모두 내보내야 한다. 고장은 때를 고를 수 없지만, 이런 일은 하나씩 천천히 비울 수 있다. 문서에서는 이것을 [자발적 중단](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)(voluntary disruption)이라고 부른다.

소라는 farm-api가 셋 가운데 둘은 늘 답해 주기를 바란다. 그런데 노드를 비우는 도구는 그것을 모른다. 앱 쪽에서 "한꺼번에 이만큼은 빼지 말라"고 적어 두는 자리가 **PodDisruptionBudget**이다. 이름이 길어 PDB로 줄여 쓴다.

```yaml
# farm-api-pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: farm-api
spec:
  minAvailable: 2          # 준비된 파드가 적어도 둘은 남아야 한다
  selector:
    matchLabels:
      app: farm-api
```

```bash
kubectl apply -f farm-api-pdb.yaml
kubectl get pdb farm-api
```

```text
poddisruptionbudget.policy/farm-api created

NAME       MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
farm-api   2               N/A               1                     3s
```

볼 것은 `ALLOWED DISRUPTIONS`다. 지금 준비된 파드가 셋이고 둘은 남아야 하니, 하나까지 빠져도 된다. 컨트롤러가 파드의 준비 상태를 지켜보며 이 수를 고쳐 적는다.

### 비켜 달라는 부탁

이 예산이 언제 쓰이는지 보려면 노드를 비우는 도구가 하는 말을 직접 해 보면 된다. 노드를 비우는 `kubectl drain`은 파드를 지우지 않는다. 파드마다 API 서버에 비켜 달라고 부탁한다. 이 부탁을 받는 문이 [축출 API](https://kubernetes.io/docs/concepts/scheduling-eviction/api-eviction/)(Eviction API)다. 노드 하나를 통째로 비우는 일은 [49장](/study/kubernetes/49-upgrade-drain)에서 하고, 여기서는 파드 하나씩 부탁해 본다. kubectl에는 축출만 하는 명령이 없어서 짧은 함수를 만들어 쓴다.

```bash
evict() {
  echo "{\"apiVersion\":\"policy/v1\",\"kind\":\"Eviction\",\"metadata\":{\"name\":\"$1\"}}" |
    kubectl create --raw "/api/v1/namespaces/farm/pods/$1/eviction" -f -
}
kubectl get pods -l app=farm-api
```

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-589659794b-f2vfv   1/1     Running   0          14m
farm-api-589659794b-hzfcf   1/1     Running   0          13m
farm-api-589659794b-qjwsg   1/1     Running   0          13m
```

셋이 모두 준비된 것을 보고 둘에게 잇달아 부탁한다.

```bash
evict farm-api-589659794b-f2vfv
evict farm-api-589659794b-hzfcf
kubectl get pdb farm-api
```

```text
{"kind":"Status","apiVersion":"v1","metadata":{},"status":"Success","code":201}

Error from server (TooManyRequests): Cannot evict pod as it would violate the pod's disruption budget.

NAME       MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
farm-api   2               N/A               0                     69s
```

첫 부탁은 받아들여졌고(201), 둘째는 거절당했다. 하나가 빠지는 순간 남은 예산이 0이 됐기 때문이다. `TooManyRequests`는 HTTP의 429로, 틀린 부탁이 아니라 지금은 안 되니 나중에 다시 하라는 뜻이다. 빠진 자리에 새 파드가 떠서 준비되면 예산이 1로 돌아오고, 그때 다시 부탁하면 들어준다. 노드를 비우는 도구는 이것을 되풀이하며 하나씩 내보낸다.

### 막지 못하는 것

이쯤 되면 PDB가 파드를 늘 둘 이상으로 지켜 줄 것 같다. 예산이 0인 지금 남은 파드 둘을 그냥 지워 본다. `--wait=false`는 다 끝날 때까지 기다리지 말라는 옵션이다.

```bash
kubectl delete pod farm-api-589659794b-hzfcf farm-api-589659794b-qjwsg --wait=false
kubectl get pods -l app=farm-api
```

```text
pod "farm-api-589659794b-hzfcf" deleted from farm namespace
pod "farm-api-589659794b-qjwsg" deleted from farm namespace

NAME                        READY   STATUS              RESTARTS   AGE
farm-api-589659794b-f2vfv   1/1     Terminating         0          14m
farm-api-589659794b-fld58   0/1     ContainerCreating   0          0s
farm-api-589659794b-hzfcf   1/1     Terminating         0          13m
farm-api-589659794b-kbhst   0/1     ContainerCreating   0          0s
farm-api-589659794b-pnnxc   0/1     ContainerCreating   0          0s
farm-api-589659794b-qjwsg   1/1     Terminating         0          13m
```

아무도 말리지 않았다. 셋이 모두 꺼지는 중이고, 새로 뜬 셋은 아직 준비되지 않았다. `kubectl delete`는 비켜 달라는 부탁이 아니라 지우라는 명령이라 예산을 묻지 않는다.

![축출 API로 온 부탁만 PodDisruptionBudget을 거치고, 삭제와 롤아웃과 kubelet의 축출은 파드로 바로 가는 모습](/images/study-kubernetes/28-eviction-door-light.png)
![축출 API로 온 부탁만 PodDisruptionBudget을 거치고, 삭제와 롤아웃과 kubelet의 축출은 파드로 바로 가는 모습](/images/study-kubernetes/28-eviction-door-dark.png)

PDB가 지키는 문은 위쪽 하나뿐이다. 아래쪽 길로 오는 것들은 저마다 다른 장치로 다스린다. 롤아웃하는 동안 몇이 빠져도 되는지는 [20장](/study/kubernetes/20-deployment)의 `maxUnavailable`이 정하고, 노드가 죽는 일은 파드를 여러 노드에 펴 두어 견딘다. PDB는 고장을 막아 주는 장치가 아니라, 일부러 비우는 사람과 앱의 주인 사이의 약속이다.

## 4. 예산을 잘못 적으면

너무 조심스럽게 적으면 반대쪽에서 탈이 난다. 소라가 "하나도 빠지면 안 된다"는 마음으로 `minAvailable: 3`이라고 적었다고 하자. 복제본도 셋이니 빠져도 되는 수는 늘 0이다. 이 앱의 파드가 하나라도 있는 노드는 영영 비워지지 않는다. 앱을 적은 사람은 모르고 지내다가, 몇 달 뒤 판을 올리려는 사람이 막힌다.

숫자는 복제본 수와 짝으로 봐야 한다. 모든 파드가 준비됐을 때 한 번에 뺄 수 있는 수를 복제본이 셋일 때와 둘일 때로 나눠 재 보았다.

| 적은 것 | 복제본 셋 | 복제본 둘 |
|---|---:|---:|
| `minAvailable: 3` | 0 | 0 |
| `minAvailable: 2` | 1 | 0 |
| `minAvailable: 50%` | 1 | 1 |
| `maxUnavailable: 1` | 1 | 1 |
| `maxUnavailable: 30%` | 1 | 1 |

둘째 줄이 함정이다. 3절에서 잘 듣던 `minAvailable: 2`가, 한가한 철에 복제본을 둘로 줄이는 순간 노드를 막는 벽이 된다. 다음 장처럼 복제본 수가 저절로 바뀌면 더 알아채기 어렵다. 빠져도 되는 쪽을 적는 `maxUnavailable: 1`은 복제본이 몇이든 하나씩 비울 수 있어서, [공식 문서도 이쪽을 권한다](https://kubernetes.io/docs/tasks/run-application/configure-pdb/#specifying-a-poddisruptionbudget). 백분율은 둘 다 올림한다. 셋의 50%는 1.5이므로 둘이 남아야 하고, 셋의 30%는 0.9이므로 하나가 빠질 수 있다.

복제본이 하나인 앱은 어떻게 적어도 마음에 들지 않는다. `minAvailable: 1`이면 노드를 못 비우고, `maxUnavailable: 1`이면 비우는 동안 답할 파드가 없다. 예산으로 풀 수 있는 문제가 아니라 복제본을 둘로 늘려야 풀리는 문제다. 멈추면 안 되는 앱에 복제본 둘과 PDB를 함께 두라고 하는 까닭이 이것이다. 하나만 띄울 수밖에 없는 앱이라면 PDB 없이 두고, 비우는 동안의 짧은 멈춤을 받아들인다.

### 고장 난 앱이 노드를 붙잡는다

숫자를 잘 적어도 막힐 때가 있다. `farm-api-pdb.yaml`을 `maxUnavailable: 1`로 고쳐 넣고, 일부러 고장을 냈다. `farm-api.yaml`에서 readiness 프로브의 포트를 8000으로 틀리게 적고, 디플로이먼트를 지웠다가 다시 넣어 처음부터 준비되지 않는 파드 셋을 띄웠다.

```bash
kubectl get pods -l app=farm-api
kubectl get pdb farm-api
evict farm-api-c8c88b486-qlwqq
```

```text
NAME                       READY   STATUS    RESTARTS   AGE
farm-api-c8c88b486-qlwqq   0/1     Running   0          31s
farm-api-c8c88b486-z8vhp   0/1     Running   0          31s
farm-api-c8c88b486-zzsjp   0/1     Running   0          32s

NAME       MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
farm-api   N/A             1                 0                     5m7s

Error from server (TooManyRequests): Cannot evict pod as it would violate the pod's disruption budget.
```

셋 다 준비되지 않았으니 이미 셋이 빠진 것으로 친다. 더 뺄 예산이 없어서 답도 못 하는 파드를 내보내지 못한다. 밤에 고장 난 앱 하나 때문에 노드 점검이 통째로 멈추는 일이 이렇게 생긴다. `spec`에 한 줄을 더해 다시 넣으면 풀린다.

```yaml
spec:
  maxUnavailable: 1
  unhealthyPodEvictionPolicy: AlwaysAllow   # 준비 안 된 파드는 예산을 따지지 않고 내보낸다
```

```bash
kubectl apply -f farm-api-pdb.yaml
evict farm-api-c8c88b486-qlwqq
```

```text
poddisruptionbudget.policy/farm-api configured

{"kind":"Status","apiVersion":"v1","metadata":{},"status":"Success","code":201}
```

기본값은 준비 안 된 파드에게도 나아질 시간을 주려고 붙잡아 두는 쪽이다. 하지만 대개는 다른 노드에서 새로 뜨는 편이 낫고, 공식 문서도 노드를 비울 일을 생각해 [`AlwaysAllow`를 권한다](https://kubernetes.io/docs/tasks/administer-cluster/safely-drain-node/#configure-poddisruptionbudget). 새싹농장의 PDB는 모두 이 두 줄로 적기로 한다. 프로브의 포트는 8080으로 되돌려 넣어 둔다.

하나 더 조심할 것이 있다. 한 파드가 PDB 둘에 걸리면 축출은 예산이 남아 있어도 거절된다. 라벨을 넓게 잡은 PDB를 하나 더 만들었다가 이런 일이 생긴다. 앱 하나에 PDB 하나, 셀렉터는 디플로이먼트와 같게 적는다.

## 5. 쫓겨난 파드는 어디로 가나

한 주 동안 본 것에 27장의 테인트를 더하면 파드가 쫓겨나는 길은 넷이다. 누가 내보내는지가 다르고, PDB를 지키는지도 다르다.

| 쫓아내기 | 누가 | 언제 | PDB |
|---|---|---|---|
| 밀어내기 | 스케줄러 | 급한 파드의 자리가 없을 때 | 되도록 지킨다 |
| 노드 압박 축출 | kubelet | 노드의 자원이 바닥날 때 | 보지 않는다 |
| 축출 API | 사람과 도구 | 노드를 비울 때 | 지킨다 |
| 테인트 | 컨트롤러 매니저 | 못 견딜 테인트가 붙을 때 | 보지 않는다 |

첫 줄의 "되도록"은 말 그대로다. 스케줄러는 예산을 깨지 않는 파드를 먼저 찾지만, 없으면 깨고 내보낸다. 1절의 통계 일꾼에 `minAvailable: 2`인 PDB를 걸고 같은 실험을 해 보았더니 그래도 밀려났다. 마지막 줄은 노드가 죽었을 때 5분 뒤에 일어나던 일이다. 살아 있는 노드에 사람이 `NoExecute` 테인트를 붙여도 예산을 묻지 않고 한꺼번에 내보낸다. 그래서 노드를 비울 때 테인트를 쓰지 않는다.

어느 길로 나갔든 그 파드가 다른 노드로 옮겨 가는 것은 아니다. 쫓겨난 파드는 거기서 끝난다. 다른 노드에 뜨는 것은 디플로이먼트 같은 주인이 만든 새 파드다. 이름도 주소도 다르고, 안에 적어 둔 파일은 없다. 새 파드가 앉을 자리가 없으면 `Pending`으로 기다리고, 주인이 없던 파드라면 아무것도 새로 생기지 않는다.

파드가 왜 사라졌는지는 이벤트의 `REASON`으로 가른다.

- 밀어내기: 밀려난 파드에 `Preempted`가 남는다.
- kubelet의 축출: `Evicted`가 남고, 끝난 파드도 목록에 남는다.
- 테인트: `TaintManagerEviction`이 남는다.
- 축출 API와 `kubectl delete`: 컨테이너를 멈춘다는 `Killing`만 남는다. 누가 불렀는지는 API 서버가 받은 요청을 하나하나 적어 두는 감사 로그를 봐야 안다([47장](/study/kubernetes/47-supply-chain-secrets)).

이벤트는 한 시간이 지나면 없어진다. 월요일의 일을 금요일에 찾으면 이미 늦으니, 되짚어 볼 일이 잦다면 이벤트도 로그처럼 모아 둔다.

소라는 이 주에 겪은 일로 앱마다 확인할 것을 셋 적어 두었다. 요청을 실제로 쓰는 만큼 적었는가. 배치에는 낮은 우선순위를 주었는가. 복제본이 둘 이상이고 PDB가 있는가. 앞의 둘은 자리가 모자랄 때 누가 남을지를, 마지막은 자리를 비울 때 몇이 남을지를 정한다.

::: tip 핵심 정리
- 자리가 없으면 스케줄러가 우선순위가 낮은 파드를 밀어낸다. 적지 않은 파드는 모두 0이고 같은 값끼리는 밀어내지 않는다.
- 노드가 바닥나면 kubelet이 내보낸다. 요청을 넘겨 쓰는 파드, 우선순위가 낮은 파드, 많이 넘긴 파드의 차례다.
- OOM은 컨테이너가 죽고 같은 파드에서 다시 뜬다. 축출은 파드가 끝나고 새 파드가 생긴다.
- PDB는 축출 API만 막는다. `kubectl delete pod`, 롤아웃, 노드 고장은 막지 못한다.
- PDB는 `maxUnavailable: 1`과 `unhealthyPodEvictionPolicy: AlwaysAllow`로 적고, 복제본을 둘 이상 둔다. `ALLOWED DISRUPTIONS`가 늘 0이면 노드를 비울 수 없다.
- 쫓겨난 파드는 옮겨 가지 않는다. 주인이 있으면 새 파드가 생기고, 없으면 그것으로 끝이다.
:::

## 문제로 확인하기

::: quiz 확인
노드에 남은 메모리가 기준 아래로 내려갔다. 이 노드에 있는 파드 넷의 모습이다. kubelet은 어느 파드부터 내보내는가?

| 파드 | 요청 | 쓰는 양 | 우선순위 |
|---|---:|---:|---:|
| ㄱ | 1Gi | 900Mi | 0 |
| ㄴ | 64Mi | 200Mi | 1000 |
| ㄷ | 128Mi | 150Mi | 0 |
| ㄹ | 256Mi | 250Mi | -10 |

1. ㄱ
2. ㄴ
3. ㄷ
4. ㄹ

답: 3

요청을 넘겨 쓰는 것은 ㄴ과 ㄷ뿐이다. 둘 가운데 우선순위가 낮은 ㄷ이 먼저 나간다. 넘긴 양은 ㄴ이 훨씬 많지만, 넘긴 양은 우선순위가 같을 때에만 견준다.

ㄱ은 가장 많이 쓰지만 요청한 만큼 안에 있다. ㄹ은 우선순위가 가장 낮아도 역시 요청 안에서 쓰고 있어서, 요청을 넘긴 파드가 남아 있는 동안에는 차례가 오지 않는다.
:::

::: quiz 확인
farm-web의 복제본은 10이고 PDB에는 `minAvailable: 75%`라고 적혀 있다. 지금 준비된 파드는 9개다. 이 순간 축출 API로 한꺼번에 내보낼 수 있는 파드는 몇 개인가?

답: 1 | 1개 | 하나 | 한 개

10의 75%는 7.5이고 올림하므로 여덟은 남아야 한다. 준비된 것이 아홉이니 뺄 수 있는 것은 하나다.

셈은 지금 준비된 수에서 시작한다. 복제본 수인 10에서 빼면 둘이 되는데, 준비되지 않은 하나는 이미 빠진 것으로 친다. 내림해서 일곱으로 셈해도 둘이 나온다.
:::

::: quiz 확인
아침에 파드 목록을 보니 이렇다. 밤사이에 무슨 일이 있었는가?

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-589659794b-7xk2p   0/1     Error     0          9h
farm-api-589659794b-c4mzt   1/1     Running   0          9h
farm-api-589659794b-hq8wd   1/1     Running   0          6h
farm-api-589659794b-v9nrl   1/1     Running   0          9h
```

`kubectl describe pod farm-api-589659794b-7xk2p`에는 `Status: Failed`, `Reason: Evicted`라고 적혀 있다.

1. 컨테이너가 메모리 한도를 넘겨 커널이 죽였다
2. 급한 파드가 들어오면서 스케줄러가 밀어냈다
3. 누가 노드를 비워 축출 API로 내보냈다
4. 노드나 파드가 쓴 디스크, 메모리가 기준을 넘어 kubelet이 내보냈다

답: 4

`Failed`인 파드가 `Evicted`라는 까닭과 함께 남는 것은 kubelet이 내보냈을 때뿐이다. 세 시간 뒤인 새벽에 디플로이먼트가 `hq8wd`를 새로 만들어 셋을 채웠다. 무엇이 모자랐는지는 `Reason` 아래의 `Message`에 적혀 있다.

한도를 넘긴 것이라면 같은 파드에서 다시 시작해 `RESTARTS`가 올랐을 것이다. 밀어내기와 축출 API는 파드를 지우므로 목록에 아무것도 남지 않는다.
:::

## 다음 챕터

[파드 수 자동으로 늘리기: HPA](/study/kubernetes/29-hpa)에서는 아침 아홉 시마다 손으로 늘리던 파드 수를 쿠버네티스에 맡긴다. 얼마나 바쁜지 재서 몇 개로 할지 셈하는 공식을 풀고, 부하를 주어 늘어나는 모습을 시각과 함께 본다.
