---
title: "CPU와 메모리: 요청과 한도"
description: "파드가 쓸 CPU와 메모리를 요청과 한도로 적는다. 한도를 일부러 넘겨 느려지는 것과 죽는 것을 보고, 실제로 쓰는 양을 재서 숫자를 정하고, 네임스페이스에 울타리를 친다."
date: 2026-12-24
tags: [쿠버네티스, 자원 요청, 한도, OOMKilled, QoS, ResourceQuota]
prev: /study/kubernetes/24-job-cronjob
next: /study/kubernetes/26-scheduler
---

# CPU와 메모리: 요청과 한도

## 면접 질문

::: details Q1. (기본) 요청과 한도는 무엇이 다른가?
보는 이와 때가 다르다. 요청은 스케줄러가 파드를 놓을 노드를 고를 때 본다. 노드에 놓인 파드들의 요청을 더해 보고, 새 요청까지 얹어도 넘치지 않는 노드에만 놓는다. 한도는 파드가 뜬 뒤에 노드의 커널이 지킨다. 요청은 넘겨 써도 되지만 한도는 넘을 수 없다.
:::

::: details Q2. (기본) CPU 한도를 넘을 때와 메모리 한도를 넘을 때 무슨 일이 생기는가?
CPU는 느려지고 메모리는 죽는다. CPU는 0.1초마다 정해진 몫을 다 쓰면 다음 주기까지 멈춰 세우면 되지만, 이미 값을 적어 둔 메모리는 잠깐 빼앗을 방법이 없다. 그래서 커널이 컨테이너를 통째로 죽이고, 쿠버네티스에는 까닭이 `OOMKilled`, 종료 코드가 137로 남는다.
:::

::: details Q3. (기본) QoS 등급은 무엇이고 어떻게 정해지는가?
요청과 한도를 어떻게 적었는지에 따라 쿠버네티스가 파드에 붙이는 등급이다. 모든 컨테이너의 CPU와 메모리에 요청과 한도를 같게 적으면 Guaranteed, 아무것도 적지 않으면 BestEffort, 나머지는 모두 Burstable이다. 노드의 메모리가 갑자기 바닥나 커널이 죽일 것을 고를 때 이 등급에 따른 점수가 쓰인다.
:::

::: details Q4. (심화) CPU 한도를 적지 말라는 말이 있다. 까닭과 반대 의견은 무엇인가?
한도를 적으면 노드의 CPU가 놀고 있어도 쓰지 못해 답이 느려진다. 요청만 적어도 CPU가 모자랄 때는 요청의 비율대로 나눠 받으므로 남에게 밀려나지 않는다. 다만 이 말은 모두가 요청을 제대로 적었을 때만 맞다. 요청이 엉터리인 파드가 많거나, 언제 돌려도 걸리는 시간이 같아야 하는 일이면 한도를 적는 편이 낫다.
:::

::: details Q5. (심화) 노드의 메모리가 모자라면 어떤 파드부터 쫓겨나는가?
메모리를 요청보다 많이 쓰고 있는 파드부터다. 그런 파드가 여럿이면 우선순위가 낮은 것이 먼저이고, 우선순위가 같으면 많이 넘긴 것이 먼저다. 요청 안에서 쓰는 파드는 맨 뒤로 밀린다. kubelet은 이 순서를 정할 때 QoS 등급을 보지 않는다. BestEffort가 먼저 나가는 일이 많은 것은 요청이 0이라 얼마를 쓰든 넘긴 것이 되기 때문이다.
:::

::: details Q6. (심화) 디플로이먼트를 만들었다고 나왔는데 파드가 하나도 없다. 할당량과 어떤 관계가 있을 수 있는가?
네임스페이스에 ResourceQuota가 걸려 있으면 요청이나 한도를 적지 않은 파드는 합을 셀 수 없어 거절당한다. 디플로이먼트 자체는 파드가 아니어서 만들어지고, 거절은 레플리카셋의 이벤트에만 남는다. `kubectl describe replicaset`에서 `failed quota`나 `exceeded quota`를 찾는다. 요청을 적거나, LimitRange로 기본값을 채워 주면 풀린다.
:::

::: info 학습 목표
- 요청과 한도를 누가 언제 보는지 설명하고, 파드 안의 cgroup 파일에서 확인할 수 있다.
- 느린 컨테이너가 CPU 한도에 걸린 것인지, 다시 뜬 컨테이너가 메모리 때문에 죽은 것인지 출력에서 구분할 수 있다.
- 노드의 메모리가 모자랄 때 어떤 파드가 먼저 나가는지 셈할 수 있다.
- 실제로 쓰는 양을 재서 요청과 한도를 정하고, 까닭을 댈 수 있다.
- LimitRange와 ResourceQuota로 네임스페이스에 울타리를 칠 수 있다.
:::

통계가 제때 나오기 시작하자 소라는 [3장](/study/kubernetes/03-namespaces-cgroups)의 일이 떠올랐다. 장부 프로그램이 결산을 하다가 서버의 메모리를 모두 써 버려서, 곁에 있던 farm-api까지 느려졌던 일이다. 그때 배운 답은 컨테이너에 `--memory`를 주는 것이었다. 그런데 지금 클러스터에 뜬 새싹농장의 파드 가운데 한도를 적은 것은 하나도 없다. 어느 새벽 `field-stats`가 밭 수만 곳을 한꺼번에 읽어 들이면, 같은 노드의 farm-api가 똑같은 일을 겪는다.

걸리는 것이 하나 더 있다. 서버가 한 대일 때는 무엇을 어디에 띄울지 소라가 정했다. 이제는 스케줄러가 고른다. 파드마다 얼마를 쓰는지 아무도 알려 주지 않았는데, 스케줄러는 무엇을 보고 자리를 골랐을까.

## 1. 요청은 자리, 한도는 천장

`farm-api.yaml`에서 `image` 바로 아래에 여섯 줄을 끼워 넣는다.

```yaml
          image: farm-api:2.0
          resources:
            requests:          # 이만큼은 있어야 한다
              cpu: 50m
              memory: 64Mi
            limits:            # 이보다 더는 쓰지 못한다
              memory: 128Mi
```

CPU는 개수로 센다. `1`이면 CPU 하나를 통째로 쓰는 양이고, `50m`은 그 1000분의 50, 곧 0.05개다. 메모리는 바이트로 세는데 `64Mi`가 3장에서 본 67108864바이트다. CPU에 쓰던 `m`을 메모리에 붙이지 않게 조심한다. 메모리 `400m`은 0.4바이트라는 뜻이 되는데, 경고만 나오고 그대로 받아 준다.

CPU 한도가 없는 것은 빠뜨린 것이 아니다. 까닭은 2절에서 나온다. 먼저 넣고, 파드가 놓인 노드를 들여다본다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl describe node saessak-worker
```

```text
…
Allocatable:
  cpu:                4
  …
  memory:             3999852Ki
…
Non-terminated Pods:          (15 in total)
  Namespace      Name                        CPU Requests  CPU Limits  Memory Requests  Memory Limits  Age
  ---------      ----                        ------------  ----------  ---------------  -------------  ---
  …
  farm           farm-api-589659794b-hrp9l   50m (1%)      0 (0%)      64Mi (1%)        128Mi (3%)     2s
  …
  kube-system    kindnet-jcfwn               100m (2%)     0 (0%)      50Mi (1%)        0 (0%)         4d11h
  …
Allocated resources:
  (Total limits may be over 100 percent, i.e., overcommitted.)
  Resource           Requests      Limits
  --------           --------      ------
  cpu                430m (10%)    0 (0%)
  memory             1050Mi (26%)  1888Mi (48%)
  …
```

위의 `Allocatable`은 이 노드가 파드에 내줄 수 있는 양이다. 보통은 운영체제와 kubelet이 쓸 몫을 [미리 떼고](https://kubernetes.io/docs/tasks/administer-cluster/reserve-compute-resources/) 남은 것인데, kind는 떼지 않아 노드 전체와 같다. 아래의 `Allocated resources`는 이 노드에 놓인 파드의 숫자를 모두 더한 것이다. 줄인 줄의 파드까지 더한 값이라 위에 보이는 둘보다 훨씬 크고, 무엇이 떠 있는지에 따라 사람마다 다르다.

**요청**(request)은 스케줄러가 이 합을 셀 때 쓴다. 새 파드가 오면 노드마다 지금의 합에 새 요청을 얹어 보고, 내줄 수 있는 양을 넘지 않는 노드에만 놓는다. 이 셈에는 실제로 얼마나 쓰고 있는지가 들어가지 않는다. 요청을 크게 적어 놓고 잠만 자는 파드도 자리를 그만큼 차지하고, 요청을 적지 않은 파드는 0으로 세어 이미 허덕이는 노드에도 들어간다. 지금까지 스케줄러는 새싹농장의 파드가 모두 0이라고 알고 자리를 고른 것이다.

**한도**(limit)는 노드의 커널이 지킨다. 파드 안에서 3장의 cgroup 파일을 읽으면 우리가 적은 숫자가 나온다.

```bash
kubectl exec deployment/farm-api -- sh -c 'cd /sys/fs/cgroup; grep . cpu.weight cpu.max memory.max'
```

```text
cpu.weight:11
cpu.max:max 100000
memory.max:134217728
```

`memory.max`에 128Mi가 바이트로 적혔다. `docker run --memory`가 적던 바로 그 파일이다. CPU 한도는 적지 않았으니 `cpu.max`가 `max`다. 그런데 처음 보는 `cpu.weight`에도 숫자가 들어 있다. 한도가 아니라 CPU 요청 50m에서 나온 값이다.

![메모리 요청과 CPU 요청은 스케줄러로, CPU 요청과 두 한도는 노드 커널의 cgroup 파일로 가는 모습](/images/study-kubernetes/25-two-readers-light.png)
![메모리 요청과 CPU 요청은 스케줄러로, CPU 요청과 두 한도는 노드 커널의 cgroup 파일로 가는 모습](/images/study-kubernetes/25-two-readers-dark.png)

CPU 요청만 화살표가 둘이다. 자리를 고를 때 한 번 쓰이고, 파드가 뜬 뒤에도 커널에게 가서 일을 한다. 무슨 일인지는 CPU를 모자라게 만들어 보면 드러난다.

## 2. CPU가 모자라면 느려진다

CPU 한도를 적으면 어떻게 되는지부터 보자. farm-api는 그대로 두고, 같은 이미지에 한도 `200m`을 건 파드를 따로 띄운다.

```yaml
# cpu-test.yaml
apiVersion: v1
kind: Pod
metadata:
  name: cpu-test
spec:
  containers:
    - name: api
      image: farm-api:2.0
      resources:
        requests:
          cpu: 50m
          memory: 64Mi
        limits:
          cpu: 200m            # farm-api에는 없는 줄
          memory: 128Mi
      readinessProbe:
        httpGet: {path: /readyz, port: 8080}
```

맨 아래 두 줄은 [19장](/study/kubernetes/19-probes)의 프로브로, 앱이 답할 수 있을 때까지 기다리려고 넣었다. farm-api의 `/burn?ms=1000`은 CPU를 꼬박 1초 쓰는 계산을 시킨다. 한도가 있는 쪽과 없는 쪽에 같은 일을 시키고 시계로 잰다.

```bash
kubectl apply -f cpu-test.yaml
kubectl wait --for=condition=Ready pod/cpu-test
kubectl exec cpu-test -- sh -c 'time wget -qO- "http://127.0.0.1:8080/burn?ms=1000"'
kubectl exec deployment/farm-api -- sh -c 'time wget -qO- "http://127.0.0.1:8080/burn?ms=1000"'
```

```text
…
{"burned_ms": "1000"}
real	0m 4.97s
…

{"burned_ms": "1000"}
real	0m 1.00s
…
```

한도가 없는 farm-api는 1초, 한도가 200m인 쪽은 5초쯤이다. `200m`은 0.1초마다 0.02초만 쓰라는 말이므로, 1초어치 일을 하려면 쉰 번을 끊어 가야 한다. 3장에서 본 스로틀링이 파드에서도 똑같이 일어났다. 앞뒤로 `cpu.stat`을 읽어 보니 그 사이의 52주기 가운데 50번을 멈춰 서 있었다.

그때 노드의 CPU 네 개는 거의 놀고 있었다. 한도는 남이 쓰지 않아 남는 것까지 못 쓰게 막는다. 그렇다고 오류가 나는 것도 아니어서, 까닭 없이 느린 파드로만 보인다. 의심스러우면 `kubectl exec cpu-test -- cat /sys/fs/cgroup/cpu.stat`에서 `nr_throttled`가 늘고 있는지 본다.

### 한도가 없으면 독차지하지 않을까

한도를 적지 않으면 바쁜 파드 하나가 노드의 CPU를 다 가져갈 것 같다. 남을 때는 정말 그렇게 하고, 그래도 된다. 모자랄 때가 문제인데, 이때 나서는 것이 `cpu.weight`다. 여럿이 한꺼번에 CPU를 달라고 하면 커널은 [이 숫자의 비율로](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/#how-pods-with-resource-limits-are-run) 나눠 준다.

![CPU가 남을 때는 farm-api가 필요한 만큼 쓰고, 모자랄 때는 요청의 비율대로 나누는 두 막대](/images/study-kubernetes/25-cpu-share-light.png)
![CPU가 남을 때는 farm-api가 필요한 만큼 쓰고, 모자랄 때는 요청의 비율대로 나누는 두 막대](/images/study-kubernetes/25-cpu-share-dark.png)

요청을 50m씩 적은 farm-api와 `field-stats`가 맞붙으면 11 대 11이니 반씩 갖는다. 요청을 적지 않은 파드의 `cpu.weight`는 1이라 구석으로 밀린다. 그러니 CPU 요청은 아무리 붐벼도 지켜지는 몫이고, 남을 때는 그보다 더 써도 된다.

그래서 이 스터디는 CPU에는 요청만 적고, 한도는 까닭이 있을 때만 적는다. 언제 돌려도 걸리는 시간이 같아야 하는 성능 시험이나, 노드 하나를 여러 손님에게 나눠 빌려주며 돈을 낸 만큼만 쓰게 해야 하는 경우가 그렇다.

반대 의견도 새겨 둘 만하다. 요청의 비율로 나눈다는 것은 모두가 요청을 제대로 적었을 때의 이야기다. 요청이 엉터리인 파드가 많은 클러스터라면 한도가 마지막 울타리가 된다. CPU 수를 보고 그만큼 일꾼(일을 나눠 맡는 스레드나 프로세스)을 띄우는 앱도 따로 챙긴다. 3장에서 본 자바처럼 한도를 읽을 줄 아는 앱도 한도가 없으면 노드의 CPU를 센다. CPU가 64개인 노드라면 요청이 50m이어도 일꾼을 64개 띄우니, 한도를 적거나 일꾼의 수를 정해 준다.

## 3. 메모리가 넘으면 죽는다

CPU는 다음 주기에 나눠 받으면 되지만, 이미 쥐고 있는 메모리는 잠깐 내놓을 수가 없다. 그래서 한도에 걸렸을 때의 모습도 다르다. farm-api의 `/leak`은 받은 만큼 메모리를 붙잡고 놓지 않는다. 메모리가 새는 앱을 흉내 낸 것이다. 한도가 128Mi인 파드 하나를 골라 50MB를 쥐게 하고, 이어서 100MB를 더 쥐게 한다.

```bash
POD=$(kubectl get pod -l app=farm-api -o name | head -1)
kubectl exec $POD -- wget -qO- "http://127.0.0.1:8080/leak?mb=50"
kubectl exec $POD -- wget -qO- "http://127.0.0.1:8080/leak?mb=100"
kubectl get pods -l app=farm-api
```

```text
{"held_mb": 50}

command terminated with exit code 137

NAME                        READY   STATUS    RESTARTS     AGE
farm-api-589659794b-4bm42   1/1     Running   1 (4s ago)   35s
farm-api-589659794b-hrp9l   1/1     Running   0            35s
farm-api-589659794b-z7gjj   1/1     Running   0            35s
```

두 번째 요청에는 답이 오지 않았다. 앱만 죽은 것이 아니라 그 안에서 돌던 `wget`까지 137로 함께 죽었다. 3장에서는 메모리를 쥔 `dd`만 죽고 셸은 살아남았는데, 쿠버네티스는 컨테이너의 `memory.oom.group`을 켜 두어 [안에 든 것을 모두 함께 죽인다](https://docs.kernel.org/admin-guide/cgroup-v2.html). 반쯤 망가진 채 떠 있는 것보다 통째로 다시 시작하는 편이 낫기 때문이다.

파드 목록만 보면 `RESTARTS`가 1 늘었을 뿐 다시 멀쩡하다. 왜 죽었는지는 `describe`의 `Last State`에 있다.

```bash
kubectl describe $POD
kubectl logs $POD --previous --tail=1
```

```text
…
    Last State:     Terminated
      Reason:       OOMKilled
      Exit Code:    137
…

{"time": "12:50:13", "pod": "farm-api-589659794b-4bm42", "method": "GET", "path": "/leak?mb=50", "status": 200}
```

`OOMKilled`가 답이다. 앞 컨테이너의 마지막 로그는 50MB를 쥐었을 때의 것이고, 죽는다는 말은 없다. 이벤트에도 메모리 이야기는 남지 않으니 `Last State`를 보지 않으면 까닭을 놓친다. 몇 번 되풀이되면 [18장](/study/kubernetes/18-pod-lifecycle)의 `CrashLoopBackOff`로 이어진다.

노드에 메모리가 얼마나 남아 있었는지는 상관이 없다. 남은 것이 3GB라도 한도를 넘으면 죽는다. 그렇다고 한도를 올리는 것이 늘 답은 아니다. 앱이 원래 그만큼 쓰는 것이면 올리고, `/leak`처럼 새는 것이면 올려도 죽는 날이 미뤄질 뿐이다. 자바처럼 뜰 때 메모리의 크기를 미리 정하는 앱은 한도와 힙을 함께 맞춰야 하는데, 그 이야기는 [Spring Boot 부록](/study/kubernetes/appendix-spring-boot)에 있다.

## 4. 급할 때 누가 먼저 나가나

파드마다 한도를 지켜도 노드가 모자랄 수 있다. 1절의 출력에 `Total limits may be over 100 percent`라는 말이 있었다. 스케줄러는 요청만 더하므로 한도의 합은 노드보다 커도 막지 않는다. 요청이 64Mi인데 한도가 128Mi인 파드는 노드에게 약속받지 않은 64Mi를 더 쓸 수 있고, 그런 파드 여럿이 한꺼번에 한도까지 쓰면 노드의 메모리가 바닥난다.

그 전에 kubelet이 먼저 움직인다. 남은 메모리가 정해 둔 선 아래로 내려가면 파드를 골라 내보내 자리를 비운다. 이것을 **축출**(eviction)이라고 한다. 누구를 내보낼지는 [세 가지를 차례로](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/#pod-selection-for-kubelet-eviction) 본다.

1. 메모리를 요청보다 많이 쓰고 있는가
2. 파드의 우선순위가 낮은가
3. 요청을 얼마나 많이 넘겼는가

우선순위는 파드의 중요도를 숫자로 적은 것이다([28장](/study/kubernetes/28-priority-eviction)). 우선순위가 같은 파드 셋이 있다고 하고, 예시 값으로 순서를 매겨 본다.

![요청을 136Mi 넘긴 파드가 먼저, 요청 없이 40Mi 쓰는 파드가 다음, 요청 안에서 쓰는 파드가 맨 뒤인 순서](/images/study-kubernetes/25-evict-order-light.png)
![요청을 136Mi 넘긴 파드가 먼저, 요청 없이 40Mi 쓰는 파드가 다음, 요청 안에서 쓰는 파드가 맨 뒤인 순서](/images/study-kubernetes/25-evict-order-dark.png)

메모리를 가장 많이 쓰는 것은 셋째다. 그래도 자기 요청 안에서 쓰고 있으니 맨 뒤로 밀린다. 약속한 만큼 쓰는 파드는 지켜 주고, 약속보다 많이 쓰는 파드부터 내보내는 것이다. 메모리의 요청과 한도를 같게 적으라는 말이 여기서 나온다. 둘이 같으면 요청을 넘겨 쓸 길이 없어서 언제나 뒤쪽에 선다. 다만 자기 한도를 넘으면 3절처럼 죽는 것은 똑같다.

### 커널이 고를 때: QoS 등급

메모리가 너무 빨리 차서 kubelet이 손쓸 틈이 없으면 커널이 나선다. 커널은 프로세스마다 점수를 매겨 높은 것부터 죽이는데, 쿠버네티스가 그 점수에 미리 손을 써 둔다. 파드에 요청과 한도를 어떻게 적었는지에 따라 등급을 나누고, 등급마다 다른 숫자를 더하게 한 것이다. 이 등급이 **QoS**(quality of service)다. farm-api 곁에 파드 둘을 더 띄우고 물어보았다. `qos-none`에는 아무것도 적지 않았고, `qos-same`에는 CPU와 메모리의 요청과 한도를 똑같이 적었다.

```bash
kubectl get pods -o custom-columns=NAME:.metadata.name,QOS:.status.qosClass
```

```text
NAME                        QOS
…
farm-api-589659794b-z7gjj   Burstable
qos-none                    BestEffort
qos-same                    Guaranteed
```

파드 안에서 `/proc/1/oom_score_adj`를 읽으면 커널에 넘긴 숫자가 나온다.

| 등급 | 적은 모양 | `oom_score_adj` |
|---|---|---:|
| BestEffort | 요청도 한도도 없다 | 1000 |
| Burstable | 나머지 모두(farm-api) | 984 |
| Guaranteed | CPU와 메모리의 요청이 한도와 같다 | -997 |

숫자가 클수록 먼저 죽는다. Burstable의 값은 메모리 요청이 노드의 메모리에서 차지하는 몫이 클수록 작아지므로, 노드의 크기가 다르면 다르게 나온다. Guaranteed가 되려면 모든 컨테이너에 CPU 한도까지 적어야 하므로, 2절처럼 CPU 한도를 비워 두면 메모리를 같게 적어도 Burstable이다. 보통의 앱은 그것으로 충분하다. 데이터베이스처럼 갑자기 죽으면 곤란한 것만 CPU까지 같게 적어 Guaranteed로 만든다.

BestEffort, Burstable, Guaranteed의 차례로 쫓겨난다고 적은 글이 많다. 커널이 고를 때는 대체로 그렇다. 하지만 kubelet은 [등급을 보지 않는다](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/#pod-selection-for-kubelet-eviction). 위의 그림에서도 요청이 없는 BestEffort보다 요청을 많이 넘긴 Burstable이 먼저 나갔다.

## 5. 숫자 정하기

이제 남은 것은 farm-api에 적은 50m과 64Mi가 맞는 숫자인지다. 어림으로 적었으니 재 봐야 한다. 파드가 지금 쓰는 양은 `kubectl top`으로 보는데, 값을 모아 주는 metrics-server가 있어야 한다. kind에는 없어서 따로 깐다.

```bash
kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/download/v0.9.2/components.yaml
kubectl patch deployment metrics-server -n kube-system --type=json \
  -p '[{"op":"add","path":"/spec/template/spec/containers/0/args/-","value":"--kubelet-insecure-tls"}]'
kubectl rollout status deployment/metrics-server -n kube-system
```

둘째 명령은 kubelet의 인증서를 확인하지 않고 접속하게 한다. kind의 kubelet은 스스로 만든 인증서를 쓰기 때문인데, 연습용 클러스터에서만 이렇게 한다. 1분쯤 지나 값이 모이면 한가할 때를 먼저 재고, 요청 300건을 0.1초씩 쉬어 가며 보낸 다음 다시 잰다.

```bash
kubectl top pods -l app=farm-api
kubectl exec deployment/farm-api -- sh -c \
  'for i in $(seq 300); do wget -qO- "http://farm-api/burn?ms=20" > /dev/null; sleep 0.1; done'
kubectl top pods -l app=farm-api
```

```text
NAME                        CPU(cores)   MEMORY(bytes)
farm-api-589659794b-4h5r2   1m           12Mi
farm-api-589659794b-g6cl2   1m           9Mi
farm-api-589659794b-l2wjc   1m           12Mi

NAME                        CPU(cores)   MEMORY(bytes)
farm-api-589659794b-4h5r2   74m          12Mi
farm-api-589659794b-g6cl2   46m          9Mi
farm-api-589659794b-l2wjc   58m          12Mi
```

CPU는 한가할 때 1m이다가 바쁠 때 46m에서 74m까지 올랐고, 메모리는 내내 10Mi 언저리다. 둘은 숫자를 정하는 법도 다르다.

CPU 요청은 바쁜 때에 꾸준히 쓰는 양에 맞춘다. 잠깐 튀는 것은 노드의 남는 CPU가 받아 준다. 너무 작게 적으면 노드 하나에 파드가 몰려 다 같이 느려지고, 너무 크게 적으면 놀고 있는 노드에도 자리가 없다. 방금 잰 셋의 평균은 59m이다. 이것이 아침 아홉 시의 모습이라면 50m은 조금 모자라고 60m쯤이 알맞다. 모자란 10m쯤은 노드에 남는 CPU로 채워지니, 이 스터디에서는 뒤의 장까지 셈하기 쉬운 50m으로 둔다.

메모리는 가장 많이 썼을 때를 기준으로 삼는다. 거기에 여유를 얹은 값을 요청과 한도에 똑같이 적는 것을 출발점으로 한다. 한 번이라도 넘으면 죽기 때문이다. farm-api는 둘 다 64Mi로 적어도 넉넉하다. 여기서 한도만 128Mi로 둔 것은 요청과 한도가 저마다 다른 일을 하는 것을 보이려고 일부러 다르게 적은 것이다.

::: warning 한 번 잰 값으로 정하지 않는다
`top`은 지난 십몇 초의 값만 보여 준다. 접속이 몰리는 아침 아홉 시와 통계가 도는 새벽 세 시가 모두 든 며칠 치를 봐야 가장 바쁜 때를 안다. 값을 모아 두고 보는 법은 [56장](/study/kubernetes/56-metrics-logs)에서 다룬다.
:::

`field-stats.yaml`에도 같은 식으로 적는다. 컨테이너의 `image` 아래에 요청은 CPU `50m`과 메모리 `64Mi`, 한도는 메모리 `64Mi`다. 이제 새벽의 통계가 메모리를 넘기면 죽는 것은 통계 하나이고, 24장에서 본 대로 잡이 다시 해 본다. farm-web과 farm-db는 연습이라 비워 두지만, 운영에서는 빠뜨리지 않는다. 요청을 비워 둔 데이터베이스는 메모리를 얼마를 쓰든 요청을 넘긴 파드가 되어 4절의 순서에서 앞줄에 선다.

### 다시 띄우지 않고 바꾸기

디플로이먼트의 숫자를 고치면 틀이 바뀐 것이므로 파드가 모두 새로 뜬다. 하지만 메모리가 거의 다 찬 파드를 지금 당장 살려야 할 때도 있다. 떠 있는 파드의 요청과 한도는 [그 자리에서 고칠 수 있다](https://kubernetes.io/docs/tasks/configure-pod-container/resize-container-resources/). 쿠버네티스 1.35부터 정식 기능이다. 2절의 `cpu-test`에서 한도를 `1`로 올려 본다.

```bash
kubectl patch pod cpu-test --subresource resize \
  -p '{"spec":{"containers":[{"name":"api","resources":{"limits":{"cpu":"1"}}}]}}'
kubectl exec cpu-test -- cat /sys/fs/cgroup/cpu.max
kubectl exec cpu-test -- sh -c 'time wget -qO- "http://127.0.0.1:8080/burn?ms=1000"'
kubectl get pod cpu-test
```

```text
pod/cpu-test patched

100000 100000

{"burned_ms": "1000"}
real	0m 1.00s
…

NAME       READY   STATUS    RESTARTS   AGE
cpu-test   1/1     Running   0          27s
```

5초 걸리던 일이 1초가 됐고 `RESTARTS`는 0이다. 3장에서 `docker update`로 하던 일을 쿠버네티스가 대신해 준 셈이다. `--subresource resize`를 빠뜨리면 17장에서 본 `pod updates may not change fields`로 거절당한다.

급한 불을 끄는 방법이지 숫자를 정하는 방법은 아니다. 파드 하나만 바뀌고 디플로이먼트의 틀은 그대로라서, 다음에 새로 뜨는 파드는 옛 숫자를 달고 나온다. 고친 값은 파일에도 적어 둔다. 자바처럼 뜰 때 크기를 정하는 앱은 한도를 늘려 줘도 그대로 쓰지 못한다. 재고 고치는 일을 통째로 맡기는 방법은 [30장](/study/kubernetes/30-vpa-node-autoscaling)에서 본다.

## 6. 네임스페이스의 울타리

소라가 숫자를 다 적어 두어도, 다음 주에 누군가 아무것도 적지 않은 파드를 올리면 도로 제자리다. 사람의 기억 대신 네임스페이스에 규칙을 건다. 먼저 `farm`에서 쓸 수 있는 양의 합을 정한다.

```yaml
# farm-limits.yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: farm-quota
spec:
  hard:                        # 이 네임스페이스의 파드를 다 더해서
    requests.cpu: "1"
    requests.memory: 1Gi
    limits.memory: 1Gi
```

**ResourceQuota**는 [16장](/study/kubernetes/16-controllers)에서 파드의 수를 막을 때 잠깐 썼다. 이번에는 요청과 한도의 합을 막는다. 넣고 나서, 개발자가 통계 화면을 시험하려고 아무 숫자 없이 nginx를 하나 띄웠다고 해 보자.

```bash
kubectl apply -f farm-limits.yaml
kubectl create deployment stats-web --image=nginx:1.29-alpine
kubectl get deployment stats-web
kubectl describe replicaset -l app=stats-web
```

```text
resourcequota/farm-quota created

deployment.apps/stats-web created

NAME        READY   UP-TO-DATE   AVAILABLE   AGE
stats-web   0/1     0            0           6s

…
Events:
  Type     Reason        …  Message
  ----     ------        …  -------
  Warning  FailedCreate  …  Error creating: pods "stats-web-65f47c6bf8-ns2zz" is forbidden: failed quota: farm-quota: must specify limits.memory for: nginx; requests.cpu for: nginx; requests.memory for: nginx
  …
```

만들었다고 나왔는데 파드가 없다. 합을 막으려면 파드마다 얼마인지 알아야 하므로, 할당량이 걸린 네임스페이스는 숫자를 적지 않은 파드를 받지 않는다. 디플로이먼트는 파드가 아니어서 통과했고, 거절당한 것은 레플리카셋이 만들려던 파드다. 그래서 까닭도 레플리카셋의 이벤트에 있다.

모두에게 숫자를 외우게 하는 대신 기본값을 채워 주는 것이 **LimitRange**다. `farm-limits.yaml`에 이어 적는다.

```yaml
---
apiVersion: v1
kind: LimitRange
metadata:
  name: farm-defaults
spec:
  limits:
    - type: Container          # 컨테이너 하나마다
      defaultRequest:          # 요청을 안 적었으면
        cpu: 50m
        memory: 64Mi
      default:                 # 한도를 안 적었으면
        memory: 64Mi
      max:                     # 이보다 크게는 못 적는다
        memory: 512Mi
```

거절당한 레플리카셋은 간격을 벌려 가며 다시 해 보고 있어서, 두면 언젠가 뜬다. 기다리지 않고 지웠다가 다시 만든다.

```bash
kubectl apply -f farm-limits.yaml
kubectl delete deployment stats-web
kubectl create deployment stats-web --image=nginx:1.29-alpine
kubectl rollout status deployment/stats-web
kubectl get pod -l app=stats-web -o jsonpath='{.items[0].spec.containers[0].resources}'
kubectl describe quota farm-quota
```

```text
resourcequota/farm-quota unchanged
limitrange/farm-defaults created
…
deployment "stats-web" successfully rolled out

{"limits":{"memory":"64Mi"},"requests":{"cpu":"50m","memory":"64Mi"}}

…
Resource         Used   Hard
--------         ----   ----
limits.memory    576Mi  1Gi
requests.cpu     250m   1
requests.memory  320Mi  1Gi
```

적지 않은 숫자가 파드에 채워졌고, 합에도 들어갔다. 한도는 farm-api 셋이 384Mi, `cpu-test`가 128Mi, `stats-web`이 64Mi라 모두 576Mi다. 합이 1Gi를 넘기는 파드가 오면 이번에는 `exceeded quota`로 거절당한다.

둘은 하는 일이 다르다. LimitRange는 컨테이너 하나가 얼마까지인지를 보고, ResourceQuota는 네임스페이스를 통틀어 얼마까지인지를 본다. 할당량만 걸면 숫자를 빠뜨린 파드가 모두 막히므로 대개 함께 둔다. 둘 다 파드가 들어올 때만 보기 때문에 이미 떠 있는 파드는 건드리지 않는다. 팀마다 네임스페이스를 나눠 주고 이 울타리를 치는 이야기는 [61장](/study/kubernetes/61-multi-tenancy)에 있다.

연습한 것을 치운다. 할당량이 남아 있으면 다음 장부터 띄우는 파드가 막힌다. `farm-api.yaml`과 `field-stats.yaml`에 적은 숫자는 그대로 둔다.

```bash
kubectl delete deployment stats-web
kubectl delete pod cpu-test
kubectl delete -f farm-limits.yaml
```

::: tip 핵심 정리
- 요청은 스케줄러가 자리를 고를 때 더해 보는 숫자이고, 한도는 노드의 커널이 지키는 천장이다. 자리를 고를 때 실제 사용량은 보지 않는다.
- CPU는 한도에 걸리면 느려질 뿐 죽지 않는다. 모자랄 때는 요청의 비율로 나누므로 요청만 적고, 한도는 까닭이 있을 때만 적는다.
- 메모리는 한도를 넘으면 컨테이너가 통째로 죽는다. `describe`의 `Last State`에서 `OOMKilled`와 137을 찾는다.
- 노드의 메모리가 모자라면 요청을 넘겨 쓰는 파드, 그 가운데 우선순위가 낮고 많이 넘긴 파드부터 나간다. QoS 등급의 차례가 아니다.
- 숫자는 재고 나서 정한다. 메모리는 가장 많이 쓴 값에 여유를 얹어 요청과 한도를 같게 적는 데서 시작한다.
- LimitRange는 컨테이너마다 기본값과 최댓값을, ResourceQuota는 네임스페이스의 합을 정한다.
:::

## 문제로 확인하기

::: quiz 확인
farm-web의 파드가 하루에 두세 번씩 다시 시작한다. 로그의 끝에는 평소와 같은 요청 기록만 있다. `describe`와 `top`의 일부가 이렇다. 가장 그럴듯한 까닭은 무엇인가?

```text
    Last State:     Terminated
      Reason:       OOMKilled
      Exit Code:    137
    Restart Count:  5
    Limits:
      memory:  96Mi

NAME                        CPU(cores)   MEMORY(bytes)
farm-web-7d9c5b6f4d-x2k8p   3m           91Mi
```

1. 노드의 메모리가 모자라 kubelet이 이 파드를 쫓아냈다
2. 이 컨테이너가 자기 메모리 한도를 넘겨 커널이 죽였다
3. CPU 한도에 걸려 멈춰 있는 동안 응답이 없어 다시 시작했다
4. 프로그램이 스스로 오류를 내고 137로 끝났다

답: 2

`OOMKilled`는 메모리 때문에 커널이 죽였다는 뜻이고, 한도가 96Mi인데 벌써 91Mi를 쓰고 있다. 노드에 메모리가 아무리 남아 있어도 한도를 넘으면 죽는다.

쫓겨난 것이라면 같은 파드가 다시 시작하지 않는다. 그 파드는 끝나고 다른 이름의 새 파드가 뜬다. 137은 9번 신호로 죽었다는 표시라 스스로 끝낸 것과도 다르다. 다음 할 일은 며칠 동안 메모리가 늘기만 하는지 보는 것이다. 늘기만 하면 새는 것이고, 어느 선에서 멈추면 한도를 그 위로 올린다.
:::

::: quiz 확인
네임스페이스에 아래 할당량이 걸려 있고 떠 있는 파드는 없다. 컨테이너 하나에 메모리 요청 `128Mi`, 한도 `256Mi`를 적은 디플로이먼트를 `replicas: 10`으로 올리면 파드는 몇 개까지 뜨는가?

```yaml
spec:
  hard:
    requests.memory: 1Gi
    limits.memory: 1536Mi
```

답: 6 | 6개 | 여섯 | 여섯 개

요청만 보면 1024를 128로 나눠 여덟까지 들어간다. 한도의 합도 함께 막혀 있어서 1536을 256으로 나눈 여섯에서 먼저 멈춘다. 두 줄 가운데 먼저 차는 쪽이 정한다.

나머지 넷은 `Pending`으로도 보이지 않는다. 만들어지기 전에 거절당했으므로 `kubectl get deployment`는 `6/10`이고, 까닭은 레플리카셋의 이벤트에 `exceeded quota`로 남는다.
:::

::: quiz 확인
노드의 메모리가 모자라 kubelet이 파드를 내보내려 한다. 네 파드의 우선순위는 모두 같다. 가장 먼저 나가는 것은 어느 것인가?

| 파드 | 메모리 요청 | 메모리 한도 | 지금 쓰는 양 |
|---|---:|---:|---:|
| 가 | 없음 | 없음 | 30Mi |
| 나 | 512Mi | 512Mi | 500Mi |
| 다 | 256Mi | 512Mi | 240Mi |
| 라 | 64Mi | 256Mi | 180Mi |

1. 가
2. 나
3. 다
4. 라

답: 4

요청을 넘겨 쓰는 것은 가와 라 둘이다. 가는 요청이 0이니 30Mi를, 라는 116Mi를 넘겼다. 우선순위가 같으므로 많이 넘긴 라가 먼저 나가고 가가 그다음이다.

가는 BestEffort라 먼저 나갈 것처럼 보이지만 kubelet은 등급을 보지 않는다. 가장 많이 쓰는 나는 요청 안에서 쓰고 있어 뒤쪽에 선다.
:::

## 다음 챕터

[스케줄러는 어디에 두나](/study/kubernetes/26-scheduler)에서는 이 장에서 적은 요청을 스케줄러가 어떻게 쓰는지 따라간다. 자리가 없어 `Pending`에 걸린 파드의 까닭을 읽고, 노드를 고르는 규칙을 직접 적어 본다.
