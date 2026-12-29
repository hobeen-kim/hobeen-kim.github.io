---
title: "스케줄러는 어디에 두나"
description: "노드는 놀고 있는데 파드가 Pending에서 움직이지 않는다. 스케줄러가 노드를 거르고 점수를 매기는 순서를 따라가며 까닭을 읽고, 노드를 고르는 규칙과 파드끼리 떼어 놓는 규칙을 적어 본다."
date: 2026-12-24
tags: [쿠버네티스, 스케줄러, Pending, nodeSelector, 어피니티]
prev: /study/kubernetes/25-requests-limits
next: /study/kubernetes/27-taints-spread
---

# 스케줄러는 어디에 두나

## 면접 질문

::: details Q1. (기본) 스케줄러는 파드를 둘 노드를 어떻게 고르는가?
두 걸음으로 고른다. 먼저 그 파드를 둘 수 없는 노드를 거른다. 요청한 CPU와 메모리가 남은 자리에 들어가는지, 파드가 고른 라벨이 노드에 있는지, 함께 있으면 안 되는 파드가 있는지를 본다. 그다음 남은 노드에 점수를 매겨 가장 높은 곳을 고르고, 그 이름을 파드에 적는다. 컨테이너를 띄우는 일은 그 노드의 kubelet이 한다.
:::

::: details Q2. (기본) 노드의 CPU 사용률은 10%쯤인데 새 파드가 `Insufficient cpu`로 뜨지 못한다. 까닭은 무엇인가?
스케줄러가 보는 것은 실제 사용량이 아니라 그 노드에 놓인 파드들의 요청을 더한 값이기 때문이다. 요청을 크게 적고 잠만 자는 파드도 적은 만큼 자리를 차지한다. `kubectl describe node`의 `Allocated resources`에서 합을 확인하고, 지나치게 크게 적은 요청을 재 본 값으로 줄이거나 노드를 늘린다.
:::

::: details Q3. (기본) nodeSelector와 노드 어피니티는 무엇이 다른가?
둘 다 노드의 라벨을 보고 고른다. nodeSelector는 라벨이 똑같은 노드만 남기는 단단한 조건 하나뿐이다. 노드 어피니티는 "이 가운데 하나", "이것만 아니면" 같은 조건을 적을 수 있고, 꼭 지킬 조건(required)과 되도록 지킬 조건(preferred)을 나눈다. preferred로 적으면 맞는 노드가 꽉 찼을 때 다른 노드로 간다. 어느 쪽이든 놓을 때만 보므로, 뜬 뒤에 노드의 라벨이 바뀌어도 파드는 그대로 있다.
:::

::: details Q4. (심화) 노드마다 하나씩 두려고 파드 안티어피니티를 required로 걸었더니 다음 배포가 멈췄다. 왜 그런가?
복제본 수가 노드 수와 같으면 모든 노드에 옛 파드가 하나씩 있다. 새 파드는 옛 파드와도 함께 있을 수 없어 갈 곳이 없고, 디플로이먼트는 새 파드가 떠야 옛 파드를 끈다. 서로 기다리느라 멈춘 것이다. `maxUnavailable`을 1로 두어 옛 파드를 먼저 끄게 하거나, 규칙을 preferred로 바꾼다.
:::

::: details Q5. (심화) 노드를 하나 더 늘렸는데 떠 있던 파드가 옮겨 가지 않는다. 왜 그런가?
스케줄러는 노드가 정해지지 않은 파드만 다루기 때문이다. 한 번 정해지면 더 나은 자리가 생겨도 다시 보지 않는다. 새 노드에는 앞으로 새로 뜨는 파드부터 간다. 나눠 놓고 싶으면 `kubectl rollout restart`로 파드를 새로 띄우거나, 조건에 어긋난 파드를 골라 내보내는 descheduler를 쓴다.
:::

::: info 학습 목표
- 스케줄러가 노드를 거르고 점수를 매기는 순서를 예를 들어 설명할 수 있다.
- `FailedScheduling` 메시지를 읽고 노드마다 왜 안 되는지 구분할 수 있다.
- nodeSelector와 노드 어피니티 가운데 알맞은 것을 골라 매니페스트에 적을 수 있다.
- 파드끼리 떼어 놓는 규칙이 롤아웃을 멈추는 까닭을 설명하고 고칠 수 있다.
- 노드가 비어도 파드가 옮겨 가지 않는 까닭을 설명할 수 있다.
:::

::: tip 시작하기 전에
[25장](/study/kubernetes/25-requests-limits)에서 `farm-api.yaml`에 요청과 한도를 적어 둔 상태에서 이어진다. 25장의 할당량(`farm-quota`)이 남아 있으면 이 장의 파드가 막히므로 지웠는지 확인한다.
:::

개발자가 지난 한 해의 밭 통계를 다시 뽑겠다며 잡을 하나 올렸다. 일을 셋으로 나눠 한꺼번에 돌리고, CPU는 넉넉하게 `2500m`씩 요청했다. 그런데 둘만 뜨고 하나는 `Pending`에서 움직이지 않는다. 소라가 노드를 들여다보니 CPU는 열에 하나쯤 쓰이고 있을 뿐이다. 노드가 이렇게 놀고 있는데 어째서 자리가 없다는 것일까.

[12장](/study/kubernetes/12-first-deploy)에서 소라는 어느 서버에 띄울지 고르는 일을 목록에서 지웠다. 스케줄러가 대신 골라 주기 때문이다. 하지만 맡겨 놓은 일이 뜻대로 되지 않을 때는 맡은 쪽이 무엇을 보고 고르는지 알아야 한다.

## 1. 거르고, 점수를 매긴다

[13장](/study/kubernetes/13-cluster-components)에서 스케줄러는 노드 칸이 빈 파드를 찾아 노드의 이름을 적는 부품이라고 했다. 빈 파드가 여럿이면 줄을 세워 하나씩 꺼내고, 하나를 꺼낼 때마다 [두 걸음](https://kubernetes.io/docs/concepts/scheduling-eviction/kube-scheduler/#kube-scheduler-implementation)으로 노드를 고른다.

첫 걸음은 거르기(filtering)다. 이 파드를 둘 수 없는 노드를 모두 뺀다. 여러 가지를 보지만 자주 걸리는 것은 넷이다.

- 요청한 CPU와 메모리가 남은 자리에 들어가는가
- 파드가 고른 라벨이 노드에 붙어 있는가(3절)
- 함께 있으면 안 되는 파드가 이미 있는가(4절)
- 아무나 오지 말라는 표시가 노드에 있는가([27장](/study/kubernetes/27-taints-spread))

하나라도 어긋난 노드는 빠진다. 컨트롤 플레인 노드에 앱이 뜨지 않은 것은 마지막 것에 걸렸기 때문이다. 남은 노드가 하나도 없으면 파드는 `Pending`으로 기다린다.

둘 이상 남으면 점수를 매기는(scoring) 둘째 걸음으로 간다. 기준이 여럿이고 저마다 0점에서 100점까지 준다. 대표로 하나만 셈해 보자. 요청이 덜 쌓인 노드에 높은 점수를 주는 [기준](https://kubernetes.io/docs/reference/scheduling/config/#scheduling-plugins)이다. CPU가 4개인 노드에 요청이 `1000m` 쌓여 있고 새 파드가 `500m`을 요청한다면, 놓고 난 뒤 남는 몫은 4000m 가운데 2500m이다. 62.5%이니 소수점을 버려 62점이다. `2000m`이 쌓여 있던 노드라면 37점이 된다.

![노드 셋 가운데 컨트롤 플레인이 빠지고, 남은 둘 가운데 점수가 높은 saessak-worker가 뽑히는 모습](/images/study-kubernetes/26-filter-score-light.png)
![노드 셋 가운데 컨트롤 플레인이 빠지고, 남은 둘 가운데 점수가 높은 saessak-worker가 뽑히는 모습](/images/study-kubernetes/26-filter-score-dark.png)

실제로는 메모리도 같은 식으로 셈해 CPU와 평균을 낸다. 여기에 이미지가 이미 있는 노드인지, 같은 앱의 파드가 적은 노드인지 같은 다른 기준의 점수를 저마다 무게를 달리해 더한다. 합이 가장 높은 노드를 고르고, 같은 점수가 나오면 그 가운데서 무작위로 고른다. 노드가 백 대를 넘으면 모두 살피느라 늦어지지 않도록, 둘 수 있는 노드를 [어느 정도 찾은 데서](https://kubernetes.io/docs/concepts/scheduling-eviction/scheduler-perf-tuning/) 멈추고 그 안에서 고른다.

12장부터 farm-api의 파드 셋이 두 노드에 나뉘어 뜬 것도 이 점수 덕분이다. 셋을 나누라고 적은 적이 없는데, 같은 앱의 파드가 적은 노드에 점수가 더 붙었다. 점수는 어디까지나 견주어 고르는 것이라 꼭 그렇게 된다는 약속은 아니다. 꼭 지켜야 하는 것은 첫 걸음에서 걸리게 적어야 한다.

## 2. 자리가 없으면

이제 개발자의 잡을 그대로 올려 보자. [24장](/study/kubernetes/24-job-cronjob)에서 쓰던 잡과 같은 꼴이고, 셈하는 대신 40초 동안 잠만 잔다.

```yaml
# stats-year.yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: stats-year
spec:
  completions: 3
  parallelism: 3              # 셋을 한꺼번에
  template:
    metadata:
      labels:
        app: stats-year
    spec:
      restartPolicy: Never
      containers:
        - name: stats
          image: busybox:1.37
          command: [sleep, "40"]     # 셈하는 척 잠만 잔다
          resources:
            requests:
              cpu: 2500m      # 노드 CPU의 절반이 넘는 값
              memory: 32Mi
            limits:
              memory: 32Mi
```

이 글의 노드는 CPU가 4개씩이다. `kubectl describe node`의 `Allocatable`에서 자기 노드의 CPU를 확인하고, 절반이 조금 넘는 값을 적어야 같은 모습이 나온다. CPU가 8개라면 `4500m`이다.

```bash
kubectl apply -f stats-year.yaml
kubectl get pods -l app=stats-year -o wide
kubectl describe pod stats-year-9np5c      # Pending인 파드의 이름
```

```text
job.batch/stats-year created

NAME               READY   STATUS    …   AGE   IP            NODE              …
stats-year-5xl6k   1/1     Running   …   13s   10.244.2.34   saessak-worker    …
stats-year-9np5c   0/1     Pending   …   13s   <none>        <none>            …
stats-year-lb4bb   1/1     Running   …   13s   10.244.1.85   saessak-worker2   …

…
Events:
  Type     Reason            …  From               Message
  ----     ------            …  ----               -------
  Warning  FailedScheduling  …  default-scheduler  0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient cpu. preemption: …
```

스케줄러가 남긴 까닭은 노드의 수로 나눠 읽는다. 노드 셋 가운데 놓을 수 있는 곳이 0이고, 하나는 앱을 받지 않는 컨트롤 플레인이라 빠졌고, 나머지 둘은 CPU가 모자라다. 여기서는 노드마다 까닭이 하나씩이라 앞의 숫자를 더하면 노드의 수가 된다. 한 노드에 CPU와 메모리가 함께 모자라면 두 까닭에 모두 세어져, 합이 노드 수보다 커지기도 한다.

CPU가 모자라다고 하지만 소라가 본 노드는 한가했다. 두 명령의 숫자를 나란히 놓아 보자.

```bash
kubectl top node
kubectl describe node saessak-worker
```

```text
NAME                    CPU(cores)   CPU(%)   …
saessak-control-plane   412m         10%      …
saessak-worker          415m         10%      …
saessak-worker2         502m         12%      …

…
Allocated resources:
  …
  Resource           Requests     …
  --------           --------     …
  cpu                3070m (76%)  …
  memory             890Mi (22%)  …
```

`top`이 보여 주는 것은 실제로 쓰는 양이고, `describe`의 76%는 그 노드에 놓인 파드들의 요청을 더한 값이다. `saessak-worker2`도 요청의 합이 `3110m`이었다. 이 합에는 `kindnet`처럼 쿠버네티스가 스스로 띄운 파드의 몫도 들어 있어 화면마다 조금씩 다르다.

![두 노드의 요청의 합과 실제 사용량을 막대로 견주고, 2500m짜리 파드가 빈칸보다 큰 것을 보인 그림](/images/study-kubernetes/26-request-usage-light.png)
![두 노드의 요청의 합과 실제 사용량을 막대로 견주고, 2500m짜리 파드가 빈칸보다 큰 것을 보인 그림](/images/study-kubernetes/26-request-usage-dark.png)

파란 막대에 남은 빈칸은 900m 안팎인데 기다리는 파드는 2500m을 달라고 한다. 먼저 뜬 둘이 잠만 자고 있어도 스케줄러에게는 2500m씩 차지한 파드다. 25장에서 말로만 들은 셈법이 이렇게 드러난다.

### 실패가 아니라 기다림

그렇다면 앞의 둘이 끝나면 어떻게 될까. `--watch`를 붙여 두고 지켜본다.

```bash
kubectl get pods -l app=stats-year -o wide --watch
```

```text
NAME               READY   STATUS              …   AGE   NODE              …
…
stats-year-5xl6k   0/1     Completed           …   41s   saessak-worker    …
stats-year-lb4bb   0/1     Completed           …   41s   saessak-worker2   …
…
stats-year-9np5c   0/1     Pending             …   42s   saessak-worker    …
stats-year-9np5c   0/1     ContainerCreating   …   42s   saessak-worker    …
…
```

아무도 손대지 않았는데 셋째에게 노드가 생겼고, 곧 `Running`이 되었다. 끝난 파드는 목록에 남아 있어도 자리를 차지하지 않는다. 스케줄러는 놓지 못한 파드를 버리지 않고 따로 모아 두었다가, 파드가 끝나거나 노드가 늘어나는 것처럼 사정이 달라지면 다시 꺼내 본다. 그러니 `Pending`은 고장이 아니라 줄을 서 있는 상태다. 급하지 않은 배치라면 두어도 된다. 늘 떠 있어야 할 앱이 줄을 섰다면 손을 써야 한다.

무엇을 할지는 메시지에 적힌 말이 정한다. 노드마다 붙는 까닭 가운데 자주 만나는 것은 이렇다.

- `Insufficient cpu`, `Insufficient memory`: 남은 자리보다 요청이 크다. 요청을 재 본 값으로 줄이거나, 다른 파드를 줄이거나, 노드를 늘린다([30장](/study/kubernetes/30-vpa-node-autoscaling)).
- `didn't match Pod's node affinity/selector`: 파드가 고른 라벨이 노드에 없다(3절).
- `didn't match pod anti-affinity rules`: 함께 있으면 안 되는 파드가 이미 있다(4절).
- `were unschedulable`: 누군가 노드를 막아 두었다(5절).
- `had untolerated taint(s)`, `didn't match pod topology spread constraints`: 노드의 표시나 고르게 펴는 규칙에 걸렸다(27장).
- `Too many pods`: CPU와 메모리가 남아도 노드가 받는 파드의 수가 찼다. 따로 정하지 않으면 노드마다 [110개](https://kubernetes.io/docs/setup/best-practices/cluster-large/)이고, 클라우드에서는 더 적을 수 있다([52장](/study/kubernetes/52-managed-kubernetes)).

뒤에 붙는 `preemption:`부터는 다른 파드를 밀어내면 자리가 나는지 따져 본 결과다. 이 이야기는 [28장](/study/kubernetes/28-priority-eviction)에서 한다. `Pending`인데 이벤트가 한 줄도 없다면 스케줄러가 아예 들여다보지 않은 것이니, 13장의 끝에서 본 대로 스케줄러가 살아 있는지부터 확인한다.

## 3. 노드 고르기

돌려 보니 이 잡은 중간 결과를 파일에 잔뜩 쓴다. 마침 `saessak-worker2`에 빠른 SSD가 꽂혀 있다고 하자. 스케줄러는 그런 사정을 모른다. 사람이 노드에 라벨을 붙여 알려 주고, 파드에는 그 라벨이 있는 노드만 고르라고 적는다.

[22장](/study/kubernetes/22-daemonset)의 데몬셋에 썼던 `nodeSelector`를 잡에도 쓴다. `restartPolicy` 바로 위에 두 줄을 넣는다. 이번에는 노드 하나에 둘까지 들어가도록 요청을 `1500m`으로 줄이고(CPU가 8개라면 `3000m`), 천천히 들여다보도록 `sleep`을 `"90"`으로 늘린다.

```yaml
    spec:
      nodeSelector:
        saessak.example/disk: ssd      # 이 라벨이 붙은 노드에만
```

24장에서 보았듯 잡의 틀은 고쳐 넣을 수 없다. 앞의 잡을 지우고 파드가 다 사라진 다음 새로 넣는다.

```bash
kubectl delete job stats-year
kubectl wait --for=delete pod -l app=stats-year --timeout=1m
kubectl apply -f stats-year.yaml
kubectl get pods -l app=stats-year -o wide
```

```text
…
job.batch/stats-year created

NAME               READY   STATUS    …   AGE   IP       NODE     …
stats-year-2w58l   0/1     Pending   …   5s    <none>   <none>   …
stats-year-p9wcn   0/1     Pending   …   5s    <none>   <none>   …
stats-year-spg75   0/1     Pending   …   5s    <none>   <none>   …
```

셋 다 `Pending`이다. 이벤트에는 `2 node(s) didn't match Pod's node affinity/selector`가 찍힌다. 아직 아무 노드에도 라벨을 붙이지 않았으니 맞는 노드가 없다. 라벨을 붙이고 다시 본다.

```bash
kubectl label node saessak-worker2 saessak.example/disk=ssd
kubectl get pods -l app=stats-year -o wide
```

```text
node/saessak-worker2 labeled

NAME               READY   STATUS    …   AGE   IP            NODE              …
stats-year-2w58l   1/1     Running   …   11s   10.244.1.54   saessak-worker2   …
stats-year-p9wcn   0/1     Pending   …   11s   <none>        <none>            …
stats-year-spg75   1/1     Running   …   11s   10.244.1.53   saessak-worker2   …
```

둘이 `saessak-worker2`로 갔고 하나가 남았다. 이번 까닭은 `1 Insufficient cpu, 1 node(s) didn't match Pod's node affinity/selector`다. SSD가 있는 노드는 꽉 찼고, 자리가 남은 노드에는 SSD가 없다. `nodeSelector`는 거르는 조건이라 옆 노드가 비어 있어도 양보하지 않는다.

### 되도록이면

개발자에게 물어보니 SSD가 없어도 느릴 뿐 돌기는 한다고 한다. 그렇다면 바라는 바는 "꼭"이 아니라 "되도록"이다. 이런 조건은 **노드 어피니티**(node affinity)로 적는다. 어피니티는 끌린다는 뜻이다. `nodeSelector` 두 줄을 지우고 그 자리에 넣는다.

```yaml
      affinity:
        nodeAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:   # 되도록이면
            - weight: 100                                    # 1~100, 클수록 세게 끌린다
              preference:
                matchExpressions:
                  - key: saessak.example/disk
                    operator: In
                    values: [ssd]
```

앞에서처럼 잡을 지우고 새로 넣으면 이번에는 셋 다 뜬다.

```text
NAME               READY   STATUS    …   AGE   IP            NODE              …
stats-year-4tx4q   1/1     Running   …   5s    10.244.1.58   saessak-worker2   …
stats-year-cmr6w   1/1     Running   …   5s    10.244.1.57   saessak-worker2   …
stats-year-tsjlm   1/1     Running   …   5s    10.244.2.3    saessak-worker    …
```

둘은 SSD가 있는 노드로 갔고, 거기에 자리가 없는 셋째는 옆 노드로 갔다. `preferred`는 거르는 데 쓰이지 않고 점수에 `weight`만큼 보태진다. 그래서 다른 점수가 더 크게 벌어지면 자리가 있는데도 다른 노드로 갈 수 있다.

`preferred` 자리에 `required`로 시작하는 긴 이름을 적으면 `nodeSelector`처럼 거르는 조건이 된다. 바로 아래의 모양이 조금 다르다.

```yaml
          requiredDuringSchedulingIgnoredDuringExecution:    # 꼭
            nodeSelectorTerms:
              - matchExpressions:
                  - key: kubernetes.io/arch
                    operator: In
                    values: [amd64, arm64]                   # 이 가운데 하나면 된다
```

`nodeSelector`로는 적을 수 없는 조건을 적으려고 쓴다. `operator`에는 `In` 말고도 `NotIn`(이것만 아니면), `Exists`(값이 무엇이든 있으면), `DoesNotExist`(없어야)가 있고, 숫자를 견주는 `Gt`와 `Lt`도 있다. `matchExpressions` 안에 조건을 여럿 적으면 모두 맞아야 하고, `nodeSelectorTerms`에 묶음을 여럿 적으면 하나만 맞아도 된다. `kubernetes.io/arch`처럼 kubelet이 스스로 붙이는 라벨도 많다. 한쪽 CPU용으로만 구운 이미지가 있다면 이 라벨로 갈 곳을 좁힌다. 어떤 라벨이 붙어 있는지는 `kubectl get nodes --show-labels`로 본다.

이름의 뒷부분 `IgnoredDuringExecution`은 이미 떠 있는 파드에는 상관하지 않는다는 뜻이다. 확인하는 김에 라벨도 떼어 치운다.

```bash
kubectl label node saessak-worker2 saessak.example/disk-
kubectl get pods -l app=stats-year -o wide
```

끌리던 라벨이 사라졌는데도 목록은 앞과 같다. `4tx4q`와 `cmr6w`는 여전히 `saessak-worker2`에서 돈다. `nodeSelector`도 마찬가지다. 노드를 고르는 조건은 모두 놓을 때 한 번만 본다. 다 봤으면 `kubectl delete job stats-year`로 지운다.

::: warning 노드 이름을 바로 적는 길
파드에는 `nodeName`이라는 칸도 있다. 노드의 이름을 적으면 스케줄러를 거치지 않고 바로 그 노드의 kubelet에게 간다. 거르는 걸음이 없으니 자리가 없어도 보내진다. CPU 4개인 노드에 8개를 요청하는 파드를 이렇게 보내면 `Pending`으로 기다리지 않고 `OutOfcpu`라는 `STATUS`로 실패한다. 노드가 바뀌면 매니페스트도 고쳐야 하니, 고르고 싶을 때는 라벨을 쓴다.
:::

## 4. 파드끼리 떼어 놓기

이번에는 farm-api의 차례다. 지금 뜬 자리를 보니 셋 가운데 둘이 한 노드에 있다. 점수로 고른 것이라 셋이 모두 한 노드에 몰리는 날도 있을 수 있다. 그 노드가 멈추면 복제본을 셋 둔 보람이 없다.

노드의 라벨로는 이 바람을 적을 수 없다. 어느 노드인지는 상관없고, 같은 앱의 파드가 이미 있는 곳만 피하면 되기 때문이다. 노드가 아니라 다른 파드를 보고 고르는 조건이 파드 어피니티와 **파드 안티어피니티**(pod anti-affinity)다. 앞의 것은 가까이, 뒤의 것은 멀리 둔다. 노드 둘에 하나씩 두기로 하고 `farm-api.yaml`의 `replicas`를 2로 고친 다음, `containers` 위에 넣는다.

```yaml
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            - labelSelector:
                matchLabels:
                  app: farm-api                    # 이 라벨이 붙은 파드가
              topologyKey: kubernetes.io/hostname  # 이미 있는 노드에는 놓지 않는다
```

`topologyKey`는 어디까지를 한곳으로 칠지 정하는 노드의 라벨이다. `kubernetes.io/hostname`은 노드마다 값이 다르니 노드 하나하나가 한곳이 된다. 데이터센터의 구역을 적은 라벨을 쓰면 같은 구역의 노드들을 한곳으로 친다. 규칙이 처음부터 먹은 모습을 보도록 디플로이먼트를 지우고 새로 넣는다.

```bash
kubectl delete deployment farm-api
kubectl wait --for=delete pod -l app=farm-api --timeout=1m
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl get pods -o wide
```

```text
…
deployment "farm-api" successfully rolled out

NAME                        READY   STATUS    …   AGE   IP            NODE              …
farm-api-6cfdcf6695-jgd6n   1/1     Running   …   1s    10.244.2.11   saessak-worker    …
farm-api-6cfdcf6695-lx4nf   1/1     Running   …   2s    10.244.1.62   saessak-worker2   …
```

바라던 대로 하나씩 나뉘었다. 이제 새 판을 올릴 날이 왔다고 하자. `rollout restart`는 틀에 시각을 적어 파드를 모두 새로 띄우게 하는 명령이라, 새 판을 올린 것과 똑같은 일이 벌어진다.

```bash
kubectl rollout restart deployment/farm-api
kubectl rollout status deployment/farm-api --timeout=20s
kubectl get pods -o wide
```

```text
deployment.apps/farm-api restarted

Waiting for deployment "farm-api" rollout to finish: 1 out of 2 new replicas have been updated...
error: timed out waiting for the condition

NAME                        READY   STATUS    …   AGE   IP            NODE              …
farm-api-69df7b6557-458bc   0/1     Pending   …   20s   <none>        <none>            …
farm-api-6cfdcf6695-jgd6n   1/1     Running   …   22s   10.244.2.11   saessak-worker    …
farm-api-6cfdcf6695-lx4nf   1/1     Running   …   23s   10.244.1.62   saessak-worker2   …
```

배포가 멈췄다. 새 파드의 이벤트에는 `2 node(s) didn't match pod anti-affinity rules`가 찍혀 있다. 아무리 기다려도 풀리지 않는다.

![새 farm-api는 두 노드에 옛 파드가 있어 갈 곳이 없고, 옛 파드는 새 파드가 떠야 끌 수 있어 서로 기다리는 모습](/images/study-kubernetes/26-anti-rollout-light.png)
![새 farm-api는 두 노드에 옛 파드가 있어 갈 곳이 없고, 옛 파드는 새 파드가 떠야 끌 수 있어 서로 기다리는 모습](/images/study-kubernetes/26-anti-rollout-dark.png)

새 파드에도 `app: farm-api` 라벨이 붙으니 옛 파드와 한 노드에 있을 수 없다. 노드 둘에 모두 옛 파드가 있어 갈 곳이 없다. 그런데 [20장](/study/kubernetes/20-deployment)에서 본 대로 디플로이먼트는 새 파드가 준비되어야 옛 파드를 끈다. 복제본이 둘이면 모자라도 되는 수(`maxUnavailable`)의 기본값 25%가 내림해서 0이 되기 때문이다. 양쪽이 서로 기다린다.

푸는 길은 둘이다. 노드마다 하나라는 규칙이 정말 필요하다면 옛 파드를 먼저 끄게 한다. `replicas` 아래에 세 줄을 넣어 다시 `apply`하면, 옛 파드 하나가 꺼지고 그 자리에 새 파드가 들어가면서 멈춰 있던 배포가 이어진다. 대신 바꾸는 동안에는 파드 하나로 버텨야 한다.

```yaml
  strategy:
    rollingUpdate:
      maxUnavailable: 1      # 하나는 먼저 꺼도 된다
```

farm-api에는 그만큼 단단한 규칙이 필요하지 않다. 되도록 흩어지면 되고, 노드가 모자라면 겹쳐서라도 떠 있는 편이 낫다. 방금 넣은 `strategy`와 `required` 규칙을 지우고, `replicas`는 3으로 돌려놓고 `preferred`로 적는다.

```yaml
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
            - weight: 100
              podAffinityTerm:
                labelSelector:
                  matchLabels:
                    app: farm-api
                topologyKey: kubernetes.io/hostname
```

이 파일을 곧바로 `apply`하면 또 멈춘다. 이번에는 `2 node(s) didn't satisfy existing pods anti-affinity rules`라고 한다. 스케줄러는 새 파드의 규칙만이 아니라 [이미 떠 있는 파드의 규칙도](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/#inter-pod-affinity-and-anti-affinity) 지켜 주는데, 옛 파드에는 아직 `required`가 적혀 있다. 연습이니 한 번 더 디플로이먼트를 지우고 새로 넣는다. 멈출 수 없는 앱이라면 `maxUnavailable: 1`을 남겨 둔 채 규칙부터 바꾸고, 다 바뀐 다음에 수를 늘린다.

새로 넣은 뒤에 `rollout restart`를 해 보면 이번에는 끝까지 간다.

```text
NAME                        READY   STATUS    …   AGE   IP            NODE              …
farm-api-55979b9fc8-7ggb8   1/1     Running   …   13s   10.244.2.17   saessak-worker    …
farm-api-55979b9fc8-9grvk   1/1     Running   …   12s   10.244.1.71   saessak-worker2   …
farm-api-55979b9fc8-nr7xm   1/1     Running   …   9s    10.244.2.19   saessak-worker    …
```

### 가까이 두기

반대로 곁에 두고 싶을 때도 있다. farm-api는 요청마다 farm-db를 몇 번씩 부르니, 같은 노드나 같은 구역에 있으면 오가는 시간이 준다. `podAntiAffinity` 자리에 `podAffinity`를 적고 `labelSelector`를 `app: farm-db`로 하면 된다. 나머지 모양은 같다.

다만 가까이 두려는 마음과 흩어 두려는 마음은 부딪힌다. farm-db 곁으로 모두 모이면 그 노드가 멈출 때 함께 멈춘다. 그래서 가까이 두는 규칙은 `preferred`로 적고, `topologyKey`를 노드보다 넓은 구역으로 잡는 편이 무난하다. 부르려는 상대가 복제본이 여럿인 앱이라면 곁에 두어도 얻는 것이 적다. 서비스는 가까운 파드를 골라 주지 않고 [무작위로 고르기](/study/kubernetes/32-service) 때문이다.

파드끼리 견주는 규칙은 셈도 무겁다. 새 파드 하나를 놓을 때마다 노드에 있는 파드들을 살펴야 해서, 공식 문서는 노드가 [수백 대를 넘는 클러스터에서는 권하지 않는다](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/#inter-pod-affinity-and-anti-affinity). 고르게 나누는 것이 목적이라면 그 일만 하는 규칙이 따로 있고, 다음 장에서 배운다.

## 5. 한 번 정하면 옮기지 않는다

`saessak-worker2`를 점검하느라 잠깐 새 파드를 받지 않게 막아 둔 날이었다고 하자. 노드를 막는 명령은 `kubectl cordon`이다. `farm-api.yaml`에서 `affinity`를 지워 규칙이 없는 처음 모습으로 돌려놓고, 막아 둔 동안에 새로 띄운다.

```bash
kubectl delete deployment farm-api
kubectl cordon saessak-worker2
kubectl get nodes
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl get pods -l app=farm-api -o wide
```

```text
…
node/saessak-worker2 cordoned

NAME                    STATUS                     ROLES           …
saessak-control-plane   Ready                      control-plane   …
saessak-worker          Ready                      <none>          …
saessak-worker2         Ready,SchedulingDisabled   <none>          …

…
deployment "farm-api" successfully rolled out

NAME                        READY   STATUS    …   AGE   IP            NODE             …
farm-api-589659794b-4nnw7   1/1     Running   …   4s    10.244.2.22   saessak-worker   …
farm-api-589659794b-lwmmv   1/1     Running   …   4s    10.244.2.23   saessak-worker   …
farm-api-589659794b-lzpzs   1/1     Running   …   4s    10.244.2.21   saessak-worker   …
```

막힌 노드에 `SchedulingDisabled`가 붙었고 셋이 모두 `saessak-worker`로 갔다. 갈 곳이 하나뿐이었으니 당연하다. 점검이 끝나 노드를 풀어 준다. 이제 둘로 나뉠까.

```bash
kubectl uncordon saessak-worker2
kubectl get pods -l app=farm-api -o wide
```

```text
node/saessak-worker2 uncordoned

NAME                        READY   STATUS    …   AGE   IP            NODE             …
farm-api-589659794b-4nnw7   1/1     Running   …   28s   10.244.2.22   saessak-worker   …
farm-api-589659794b-lwmmv   1/1     Running   …   28s   10.244.2.23   saessak-worker   …
farm-api-589659794b-lzpzs   1/1     Running   …   28s   10.244.2.21   saessak-worker   …
```

풀어 준 지 20초가 넘었는데 그대로다. 하루를 기다려도 마찬가지다. 스케줄러는 노드 칸이 빈 파드만 꺼내 보는데, 이 셋은 칸이 이미 채워져 있다. 떠 있는 파드를 다른 노드로 옮기는 기능은 처음부터 없다. 옮기려면 지우고 새로 띄우는 수밖에 없고, 멀쩡히 돌던 앱을 스케줄러가 마음대로 껐다 켜면 그쪽이 더 곤란하다.

![한 노드를 막고 띄우자 셋이 몰리고, 막은 것을 풀어도 그대로이다가 다시 띄운 뒤에야 나뉘는 모습](/images/study-kubernetes/26-stay-light.png)
![한 노드를 막고 띄우자 셋이 몰리고, 막은 것을 풀어도 그대로이다가 다시 띄운 뒤에야 나뉘는 모습](/images/study-kubernetes/26-stay-dark.png)

그림의 마지막처럼 나누려면 파드를 새로 띄운다. `kubectl rollout restart deployment/farm-api`를 치면 하나씩 갈아 끼우면서 자리를 다시 고른다.

```text
NAME                        READY   STATUS    …   AGE   IP            NODE              …
farm-api-6f7f7fd676-2f4v4   1/1     Running   …   10s   10.244.1.77   saessak-worker2   …
farm-api-6f7f7fd676-cvk9d   1/1     Running   …   9s    10.244.2.26   saessak-worker    …
farm-api-6f7f7fd676-rd9nj   1/1     Running   …   8s    10.244.1.78   saessak-worker2   …
```

노드를 새로 더했을 때도 똑같다. 새 노드는 다음에 뜨는 파드가 올 때까지 비어 있다. 자주 배포하는 앱이라면 저절로 섞이므로 신경 쓸 일이 적다. 몇 달씩 그대로 도는 앱이 많고 노드가 자주 들고 나는 클러스터라면 [descheduler](https://github.com/kubernetes-sigs/descheduler)를 쓴다. 이름은 스케줄러의 반대말 같지만 하는 일은 하나다. 한 노드에 겹친 복제본이나 규칙에 어긋난 자리에 있는 파드를 정해 둔 때마다 찾아 내보낸다. 새로 생긴 파드의 자리를 고르는 것은 여전히 스케줄러다. 내보낼 때는 28장에서 배우는 PodDisruptionBudget을 지키므로 한꺼번에 다 꺼지지는 않는다. 쿠버네티스에 들어 있는 부품이 아니라 따로 깔아야 한다.

`rollout restart`가 틀에 적은 시각은 `farm-api.yaml`을 다시 `apply`해도 지워지지 않는다. 다음 장이 같은 자리에서 시작하도록 지우고 새로 넣어 둔다.

```bash
kubectl delete deployment farm-api
kubectl apply -f farm-api.yaml
```

::: tip 핵심 정리
- 스케줄러는 둘 수 없는 노드를 거르고, 남은 노드에 점수를 매겨 하나를 고른다. 꼭 지켜야 할 것은 거르는 조건으로 적는다.
- 자리는 실제 사용량이 아니라 요청의 합으로 셈한다. 노드가 한가해도 요청이 차 있으면 파드는 `Pending`이다.
- `FailedScheduling`은 노드의 수로 나눠 읽는다. 까닭 앞의 숫자가 그 까닭으로 빠진 노드의 수다. CPU와 메모리가 함께 모자란 노드는 양쪽에 모두 세어진다.
- 노드는 라벨로 고른다. 꼭이면 `nodeSelector`나 `required`, 되도록이면 `preferred`다.
- 노드 수만큼 띄운 앱에 파드 안티어피니티를 `required`로 걸면 다음 롤아웃이 멈춘다.
- 한 번 놓인 파드는 노드가 비어도 옮겨 가지 않는다. 다시 띄울 때 자리를 새로 고른다.
:::

## 문제로 확인하기

::: quiz 확인
워커 노드 셋이 저마다 CPU 4개(`4000m`)를 내줄 수 있다. 여기에 CPU `1000m`을 요청하는 파드를 띄우면 어디로 가는가? 메모리는 넉넉하고 다른 조건은 없다.

```text
노드   요청의 합   실제 사용량
가     3500m      200m
나     2800m      2400m
다     3900m      80m
```

1. 실제로 가장 한가한 다
2. 요청을 얹어도 넘지 않는 나
3. 실제 사용량과 요청이 모두 중간인 가
4. 어디에도 가지 못하고 `Pending`

답: 2

거르는 걸음에서 요청의 합에 새 요청을 얹어 본다. 가는 4500m, 다는 4900m이 되어 4000m을 넘으므로 빠지고, 3800m인 나만 남는다. 남은 노드가 하나면 점수를 견줄 것도 없다.

실제 사용량만 보면 나가 가장 바쁘다. 그래도 스케줄러는 그 열을 보지 않는다.
:::

::: quiz 확인
어떤 파드의 이벤트가 다음과 같다. 이 파드의 메모리 요청만 줄인다면, 갈 수 있게 되는 노드는 많아야 몇 개인가?

```text
0/6 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient memory, 3 node(s) didn't match Pod's node affinity/selector.
```

답: 2 | 2개 | 둘 | 두 개

메모리가 모자라다고 한 노드는 둘이다. 나머지 넷은 다른 까닭으로 빠졌으므로 메모리를 줄여도 그대로다. 하나는 아무나 오지 말라는 표시가 있고, 셋에는 파드가 고른 라벨이 없다.

셋까지 쓰고 싶다면 노드에 라벨을 붙이거나, 파드의 조건을 `preferred`로 바꾼다.
:::

::: quiz 확인
워커 노드가 셋인 클러스터에 아래 조각이 든 디플로이먼트를 `replicas: 3`으로 띄웠고, 파드가 노드마다 하나씩 떴다. `strategy`는 적지 않았다. 이미지를 새 판으로 고쳐 `apply`하면 어떻게 되는가?

```yaml
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            - labelSelector:
                matchLabels:
                  app: farm-web
              topologyKey: kubernetes.io/hostname
```

1. 옛 파드 셋이 한꺼번에 꺼지고 새 파드 셋이 뜬다
2. 규칙은 떠 있는 파드를 상관하지 않으므로 노드마다 옛 파드와 새 파드가 잠시 함께 뜬다
3. 새 파드 하나가 컨트롤 플레인 노드로 가고 나머지가 이어서 바뀐다
4. 새 파드 하나가 `Pending`에 걸리고 옛 파드 셋이 계속 답한다

답: 4

세 노드에 모두 옛 파드가 있어 새 파드가 갈 곳이 없다. 셋의 25%는 0.75이고 내림하면 0이라, 옛 파드를 먼저 끄지도 못한다. 앱은 멀쩡하지만 새 판은 올라가지 않는다.

2번처럼 읽기 쉬운 이름이 `IgnoredDuringExecution`이다. 이 말은 떠 있는 파드를 내쫓지 않는다는 뜻이지, 새 파드를 놓을 때 떠 있는 파드를 세지 않는다는 뜻이 아니다.
:::

## 다음 챕터

[노드를 가리고 고르게 펴기](/study/kubernetes/27-taints-spread)에서는 거꾸로 노드가 파드를 가려 받게 한다. 노드가 죽고 5분이 지나서야 파드가 옮겨지는 까닭과, 파드를 노드와 구역에 고르게 펴는 규칙도 함께 본다.
