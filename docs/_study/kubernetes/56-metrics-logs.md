---
title: "지표와 로그"
description: "어제 아침에 느렸다는 전화를 받고 클러스터를 뒤져 보지만 남은 것이 없다. top과 로그와 이벤트가 저마다 어디에서 오고 얼마나 남는지 확인하고, 무엇을 지켜보고 무엇을 따로 모아 둘지 정한다."
date: 2026-12-24
tags: [쿠버네티스, 지표, 로그, 이벤트, metrics-server, 알림]
prev: /study/kubernetes/55-gitops
next: /study/kubernetes/57-troubleshooting
---

# 지표와 로그

## 면접 질문

::: details Q1. (기본) metrics-server를 깔았다. 이제 클러스터를 감시하고 있다고 말할 수 있는가?
아니다. metrics-server는 파드와 노드가 지금 쓰는 CPU와 메모리만 알려 준다. 15초마다 노드의 kubelet에게 물어 마지막 값만 들고 있고, 지난 값은 버린다. `kubectl top`과 HPA가 쓰라고 만든 것이다. 어제의 값을 보거나 넘었을 때 알림을 받으려면, 때마다 값을 읽어 쌓아 두는 도구가 따로 있어야 한다.
:::

::: details Q2. (기본) `kubectl logs`가 보여 주는 것은 어디에 있고, 언제 사라지는가?
파드가 뜬 노드의 `/var/log/pods` 아래 파일에 있다. 앱이 표준 출력에 찍은 말을 컨테이너 런타임이 거기에 적고, `kubectl logs`는 그 노드의 kubelet에게 읽어 달라고 부탁한다. 파일이 10Mi를 넘으면 새 파일로 바뀌는데 `kubectl logs`는 지금 적는 파일만 읽으므로, 많이 찍는 앱은 파드가 멀쩡해도 앞의 것이 안 보인다. 파드를 지우면 파일까지 지워진다.
:::

::: details Q3. (기본) 새벽에 파드가 한 번 죽었다 다시 떴다. 아침에 까닭을 찾으려면 무엇을 보는가?
이벤트는 한 시간이 지나면 지워지므로 아침에는 없다. 파드가 그대로 있다면 두 가지가 남아 있다. `kubectl describe pod`의 `Last State`에 까닭과 종료 코드와 시각이 있고, `kubectl logs --previous`에 앞 컨테이너의 마지막 로그가 있다. 둘 다 바로 앞의 한 번만 남으므로 다시 죽기 전에, 그리고 파드를 지우기 전에 옮겨 둔다.
:::

::: details Q4. (심화) 컨테이너의 cgroup에는 메모리를 33MB 쓴다고 적혀 있는데 `kubectl top`은 1Mi라고 한다. 어느 쪽이 맞는가?
둘 다 맞고 세는 것이 다르다. cgroup의 `memory.current`에는 파일을 읽고 쓰며 커널이 잡아 둔 캐시까지 들어 있다. 메모리가 모자라면 커널이 언제든 비울 수 있는 몫이다. `top`은 거기서 오래 쓰이지 않은 캐시를 뺀 값(working set)을 보여 준다. 앱이 정말 쥐고 있어서 빼앗을 수 없는 양에 가까우므로, 한도를 정할 때도 이쪽을 본다.
:::

::: details Q5. (심화) 쿠버네티스에 앱을 올렸다. 알림은 무엇에 거는가?
손님이 겪는 것부터 건다. 오류의 비율과 응답 시간이다. 그다음에 쿠버네티스가 스스로 고치지 못하고 있는 상태를 건다. 되풀이해 죽는 파드, 바라는 수에 못 미치는 디플로이먼트, 실패한 잡, 차오르는 디스크, `NotReady`인 노드가 그렇다. 파드 하나가 죽었다 다시 뜬 것처럼 저절로 나은 일로는 부르지 않으므로, 대개 15분쯤 이어질 때만 울리게 한다.
:::

::: info 학습 목표
- `kubectl top`의 값이 지나온 길을 설명하고, 값이 나오지 않을 때 어디를 볼지 고를 수 있다.
- 로그가 노드의 어느 파일에 쌓이고 언제 사라지는지 설명할 수 있다.
- 지난 일을 찾을 때 이벤트, `Last State`, 로그 가운데 무엇이 아직 남아 있을지 판단할 수 있다.
- 앱을 운영하면서 지켜볼 것을 고르고, 그것을 고른 까닭을 말할 수 있다.
:::

::: tip 시작하기 전에
[25장](/study/kubernetes/25-requests-limits)에서 깐 metrics-server와, 그 뒤로 써 온 `farm-api.yaml`을 쓴다. 5절에 나오는 도구는 깔지 않는다. 지표와 로그를 모으고 보는 법은 [관측성 스터디](/study/observability/)가 따로 다룬다.
:::

민지에게서 전화가 왔다. 어제 아침 아홉 시쯤 작업 기록이 한참 동안 열리지 않았는데 지금은 잘 된다고 한다. 소라는 터미널을 열고 아는 명령을 차례로 쳐 보았다.

`kubectl top pods`를 치니 파드들이 한가하다고 한다. 지금 한가한 것은 소라도 안다. `kubectl logs`는 어제 오후 세 시에서 시작한다. 그때 새 판을 올리면서 파드가 모두 바뀌었다. `kubectl events`는 아무것도 없다고 한다.

세 명령 모두 고장 난 것이 아니다. 저마다 다른 곳에서 답을 가져오고, 그곳에는 지난 일을 오래 두지 않는다. 무엇이 얼마나 남는지 알아야 무엇을 따로 모아 둘지 정할 수 있으니, 하나씩 거슬러 올라가 본다.

## 1. top은 어디서 오나

25장에서 `kubectl top`은 metrics-server를 깔고 나서야 답하기 시작했다. 그렇다고 metrics-server가 직접 재는 것은 아니다. 파드가 CPU와 메모리를 얼마나 쓰는지는 [3장](/study/kubernetes/03-namespaces-cgroups)에서 본 cgroup의 파일에 적혀 있고, 그 파일은 노드마다 따로 있다. 읽는 이는 그 노드의 kubelet이다.

![노드마다 kubelet이 파드의 cgroup을 읽고, metrics-server가 15초마다 물어 모은 값을 API 서버를 거쳐 kubectl top과 HPA가 받는 길](/images/study-kubernetes/56-top-path-light.png)
![노드마다 kubelet이 파드의 cgroup을 읽고, metrics-server가 15초마다 물어 모은 값을 API 서버를 거쳐 kubectl top과 HPA가 받는 길](/images/study-kubernetes/56-top-path-dark.png)

화살표는 묻는 방향이다. `kubectl top`이 API 서버에 물으면, API 서버는 그 물음을 metrics-server에게 넘긴다. metrics-server는 15초마다 노드를 돌며 받아 둔 값으로 답한다. 왼쪽 끝의 kubelet이 내주는 것부터 직접 받아 보자. `--raw`는 API 서버의 주소를 그대로 부르는 옵션이고, 여기서는 API 서버가 `saessak-worker`의 kubelet에게 대신 물어봐 준다. 파드 이름은 그 노드에 뜬 것으로 바꾼다.

```bash
kubectl get --raw /api/v1/nodes/saessak-worker/proxy/metrics/resource | grep farm-api-7c9776f797-j6fsp
```

```text
container_cpu_usage_seconds_total{container="api",namespace="farm",pod="farm-api-7c9776f797-j6fsp"} 0.23614 1798464373949
container_memory_working_set_bytes{container="api",namespace="farm",pod="farm-api-7c9776f797-j6fsp"} 1.247232e+07 1798464373949
…
```

이름 하나에 숫자 하나가 붙어 있다. 이렇게 때마다 잰 숫자를 **지표**(metric)라고 한다. 메모리는 12,472,320바이트로 바로 읽히는데, CPU의 `0.23614`는 조금 다르다. 지금 쓰는 양이 아니라 컨테이너가 뜬 뒤로 쓴 CPU 시간을 모두 더한 초다. 전기 계량기의 숫자처럼 늘기만 한다. 지금 얼마나 쓰는지 알려면 조금 뒤에 한 번 더 읽어 뺀 다음, 그사이에 흐른 시간으로 나눠야 한다. metrics-server가 하는 일이 이것이다.

```bash
kubectl get --raw /apis/metrics.k8s.io/v1beta1/namespaces/farm/pods/farm-api-7c9776f797-j6fsp
```

```text
{…,"timestamp":"2026-12-28T13:26:01Z","window":"19.95s","containers":[{"name":"api","usage":{"cpu":"448922n","memory":"12180Ki"}}]}
```

`window`가 두 번 읽은 사이의 시간이다. 19.95초 동안의 평균이 `448922n`인데, `n`은 10억 분의 1이라 CPU 하나의 0.0004쯤이다. `kubectl top pods`에는 올림해서 `1m`으로 나온다. HPA가 읽어 가는 것도 이 값이다.

답을 다시 보면 값이 하나뿐이다. 어제 아침의 값을 물을 칸이 없다. metrics-server는 셈에 쓸 마지막 값만 메모리에 들고 있고 어디에도 적어 두지 않는다. 만든 이들도 [자동으로 늘리고 줄이는 데만 쓰고](https://github.com/kubernetes-sigs/metrics-server#readme) 감시에는 쓰지 말라고 첫머리에 적어 두었다.

길을 알면 `top`이 답하지 않을 때도 볼 곳이 정해진다. 막 뜬 파드에 `podmetrics.metrics.k8s.io "…" not found`가 나오면 아직 두 번 읽지 못한 것이니 30초쯤 기다린다. `the server is currently unable to handle the request (get pods.metrics.k8s.io)`라고 하면 앱이 아니라 `kube-system`의 metrics-server 파드를 본다.

### 메모리는 무엇을 센 것인가

개발자가 이상한 것을 들고 왔다. 파드에 들어가 `free -m`을 쳤더니 메모리를 2GB 넘게 쓰고 있다는 것이다. `free`는 컨테이너를 모른다. 컨테이너 안에서 쳐도 노드 전체의 메모리를 보여 주므로 파드 하나를 볼 때는 쓰지 않는다.

그렇다고 cgroup의 숫자가 `top`과 똑같지도 않다. 30MB짜리 파일을 하나 써 두고 쉬는 파드를 띄워 둘을 견주어 본다.

```bash
kubectl run cache --image=busybox:1.37 -- \
  sh -c 'dd if=/dev/zero of=/tmp/big bs=1M count=30; sleep 3600'
# 값이 모이도록 1분쯤 기다렸다가
kubectl top pod cache
kubectl exec cache -- cat /sys/fs/cgroup/memory.current
kubectl exec cache -- grep -E '^(anon|inactive_file) ' /sys/fs/cgroup/memory.stat
```

```text
…
NAME    CPU(cores)   MEMORY(bytes)
cache   0m           1Mi

33386496

anon 245760
inactive_file 31465472
```

cgroup에는 33MB를 쓴다고 적혀 있는데 `top`은 1Mi라고 한다. 차이는 `inactive_file`의 31MB에서 나온다. 커널은 앱이 쓴 파일을 메모리에도 남겨 두었다가 다시 읽을 때 빨리 내준다. 메모리가 모자라면 언제든 비울 수 있는 몫이다. 앱이 정말 쥐고 있는 것은 `anon`의 0.2MB뿐이다. `top`은 전체에서 `inactive_file`을 뺀 값을 보여 주고, 이것을 작업 집합(working set)이라고 부른다. 위의 숫자로 빼면 1.8Mi쯤이다. 커널이 이 컨테이너를 돌보느라 쓴 메모리와, 재려고 들여보낸 `cat`의 몫까지 들어 있어 `anon`보다 크다. `top`은 소수점 아래를 버리고 1Mi라고 적는다. 노드에 메모리가 얼마나 남았는지 볼 때도 kubelet은 [같은 셈](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/#memory-signals)을 한다.

그러니 다른 화면에서 파드의 메모리가 한도에 붙어 있는 것을 보더라도 바로 놀랄 일은 아니다. 캐시까지 더한 값이라면 한도에 닿아도 커널이 캐시부터 비운다. 한도를 넘어 죽을지는 `top`의 값이 한도에 다가가는지로 본다. 다 보았으면 `kubectl delete pod cache --now`로 치운다.

## 2. 로그는 어디에 쌓이나

`top`이 지금의 값만 준다면 로그는 어떨까. farm-api는 로그 파일을 만들지 않는다. 화면에 찍듯 표준 출력으로 내보낼 뿐이다. 그 말을 containerd가 받아 노드의 파일에 적고, `kubectl logs`를 치면 kubelet이 그 파일을 읽어 준다. [22장](/study/kubernetes/22-daemonset)에서 노드의 `/var/log/pods`에 파드마다 폴더가 있는 것을 보았으니 이번에는 폴더 안을 연다. 볼거리가 있도록 파드 하나를 골라 죽여 둔다.

```bash
kubectl get pods -l app=farm-api -o wide
kubectl exec farm-api-7c9776f797-txqpd -- wget -qO- http://127.0.0.1:8080/crash
docker exec saessak-worker sh -c 'ls -l /var/log/pods/farm_farm-api-7c9776f797-txqpd_*/api'
docker exec saessak-worker sh -c 'cat /var/log/pods/farm_farm-api-7c9776f797-txqpd_*/api/0.log'
```

```text
NAME                        READY   STATUS    RESTARTS   AGE   IP             NODE              …
farm-api-7c9776f797-5gcnx   1/1     Running   0          4s    10.244.1.158   saessak-worker2   …
farm-api-7c9776f797-j6fsp   1/1     Running   0          4s    10.244.2.134   saessak-worker    …
farm-api-7c9776f797-txqpd   1/1     Running   0          4s    10.244.2.135   saessak-worker    …

command terminated with exit code 137

total 8
-rw-r----- 1 root root 250 Dec 28 13:23 0.log
-rw-r----- 1 root root 135 Dec 28 13:23 1.log

2026-12-28T13:23:55.295320559Z stdout F {"time": "13:23:55", "pod": "farm-api-7c9776f797-txqpd", "event": "started", "version": "2.0"}
2026-12-28T13:23:58.412108114Z stdout F {"time": "13:23:58", "pod": "farm-api-7c9776f797-txqpd", "event": "crash"}
```

둘째 줄의 137은 앱이 죽으면서 같은 컨테이너에서 돌던 `wget`까지 함께 끝났다는 말이다. 볼 것은 그 아래다. 파일 이름의 숫자는 다시 시작한 횟수다. 처음 뜬 컨테이너가 `0.log`에 적다가 죽었고, 다시 뜬 컨테이너는 `1.log`에 적고 있다. 앱이 찍은 말 앞에는 시각과, 어느 쪽으로 나온 말인지(`stdout`이나 `stderr`)가 붙는다. `F`는 줄이 잘리지 않고 끝까지 적혔다는 표시다. `kubectl logs`는 이 앞부분을 떼고 보여 주며, `--timestamps`를 붙이면 시각을 되살린다.

`kubectl logs`는 `1.log`를, `--previous`를 붙이면 `0.log`를 읽는다. 세 번째로 뜨면 `0.log`는 지워진다. 컨테이너마다 바로 앞의 것 하나만 남기기 때문이다. 밤새 열 번 죽은 파드라면 첫 번째 까닭은 이미 없다.

### 많이 찍으면 앞이 안 보인다

[28장](/study/kubernetes/28-priority-eviction)에서 로그를 파일로 쌓던 앱이 노드의 디스크를 채웠다. 표준 출력으로 내보내면 kubelet이 크기를 보고 잘라 준다고 했는데, 어떻게 자르는지 보자. 1초에 만 줄씩 60만 줄을 찍는 파드를 띄운다.

```bash
kubectl run chatty --image=busybox:1.37 -- \
  sh -c 'for i in $(seq 0 59); do seq $((i*10000+1)) $((i*10000+10000)); sleep 1; done; sleep 3600'
# 다 찍고 난 1분 반쯤 뒤에
kubectl logs chatty | head -1
kubectl logs chatty | tail -1
docker exec saessak-worker2 sh -c 'ls -l /var/log/pods/farm_chatty_*/chatty'
```

```text
pod/chatty created

540001
600000

total 17944
-rw-r----- 1 root root  2812707 Dec 28 13:26 0.log
-rw-r----- 1 root root  1489273 Dec 28 13:26 0.log.20261228-132610.gz
-rw-r----- 1 root root 14066466 Dec 28 13:26 0.log.20261228-132640
```

파드는 한 번도 죽지 않았는데 로그는 540,001번째 줄에서 시작한다. 60만 줄 가운데 6만 줄만 보인다.

![앱의 표준 출력이 0.log에 쌓이고, 커지면 이름을 바꿔 물러나며, kubelet은 0.log만 읽어 kubectl logs에 주는 모습](/images/study-kubernetes/56-log-files-light.png)
![앱의 표준 출력이 0.log에 쌓이고, 커지면 이름을 바꿔 물러나며, kubelet은 0.log만 읽어 kubectl logs에 주는 모습](/images/study-kubernetes/56-log-files-dark.png)

kubelet은 10초마다 파일의 크기를 본다. `10Mi`를 넘었으면 이름을 바꿔 물려 놓고 새 파일에 적게 하며, 컨테이너마다 [다섯 개까지만](https://kubernetes.io/docs/concepts/cluster-administration/logging/#log-rotation) 남긴다. 덕분에 로그가 노드의 디스크를 채울 일은 거의 없다. 대신 `kubectl logs`는 지금 적는 파일만 읽는다. 물러난 파일에 답이 있어도 명령으로는 볼 수 없다. 다 보았으면 `kubectl delete pod chatty --now`로 치운다.

10Mi가 넉넉한지는 앱이 정한다. farm-api의 요청 기록은 앞에 붙는 시각까지 148바이트이니 7만 줄쯤 들어간다. 파드 하나가 1초에 요청 100건을 받는다면 12분이면 찬다. 아침 아홉 시의 일을 아홉 시 반에 찾으면 벌써 늦는다.

파일이 아직 남아 있어도 파드가 지워지면 끝이다. 22장에서 보았듯 노드의 폴더까지 치워진다. 새 판을 올리면 파드가 모두 새것으로 바뀌므로, 배포할 때마다 그 전의 로그를 버리는 셈이다. 소라가 어제 아침의 로그를 찾지 못한 까닭이다.

### 파드가 여럿일 때

로그를 볼 때 파드 이름을 하나하나 적을 필요는 없다. 다만 디플로이먼트의 이름을 줄 때 조심할 것이 있다.

```bash
kubectl logs deployment/farm-api --since=1m
kubectl logs deployment/farm-api --all-pods --since=1m
```

```text
Found 3 pods, using pod/farm-api-7c9776f797-5gcnx
{"time": "13:27:37", "pod": "farm-api-7c9776f797-5gcnx", …, "path": "/fields", "status": 200}
{"time": "13:27:37", "pod": "farm-api-7c9776f797-5gcnx", …, "path": "/fields", "status": 200}

[pod/farm-api-7c9776f797-5gcnx/api] {"time": "13:27:37", …, "path": "/fields", "status": 200}
[pod/farm-api-7c9776f797-5gcnx/api] {"time": "13:27:37", …, "path": "/fields", "status": 200}
[pod/farm-api-7c9776f797-j6fsp/api] {"time": "13:27:37", …, "path": "/fields", "status": 200}
…
```

요청 여섯 개를 보낸 뒤인데 첫 명령에는 둘만 보인다. 이름만 주면 파드 하나를 골라 보여 주기 때문이다. `--all-pods`를 붙여야 모두 나오고, 줄마다 어느 파드의 말인지가 앞에 적힌다. 라벨로 고르는 `-l app=farm-api`에도 함정이 있다. 이때는 따로 말하지 않으면 파드마다 [마지막 10줄만](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_logs/) 나온다. 오류 하나가 수십 줄을 찍는 앱이라면 윗부분이 잘린다. 다 보려면 `--tail=-1`을 붙인다. 앱이 표준 출력 대신 컨테이너 안의 파일에 적은 로그는 어떤 옵션으로도 나오지 않는다.

## 3. 이벤트: 한 시간이면 사라진다

로그가 앱이 한 말이라면 이벤트는 쿠버네티스가 한 말이다. 스케줄러, kubelet, 컨트롤러가 무슨 일을 했고 무엇에 걸렸는지 한 줄씩 남긴다. 지금까지 `kubectl describe`의 맨 아래에서 읽던 것이 이것이다. 죽여 둔 파드의 것만 시간순으로 뽑아 본다.

```bash
kubectl events --for pod/farm-api-7c9776f797-txqpd
```

```text
LAST SEEN         TYPE      REASON      OBJECT                          MESSAGE
7s                Normal    Scheduled   Pod/farm-api-7c9776f797-txqpd   Successfully assigned farm/farm-api-7c9776f797-txqpd to saessak-worker
2s (x2 over 7s)   Normal    Pulled      Pod/farm-api-7c9776f797-txqpd   Container image "farm-api:2.0" already present on machine …
2s (x2 over 7s)   Normal    Created     Pod/farm-api-7c9776f797-txqpd   Container created
2s (x2 over 6s)   Normal    Started     Pod/farm-api-7c9776f797-txqpd   Container started
2s (x3 over 6s)   Warning   Unhealthy   Pod/farm-api-7c9776f797-txqpd   Readiness probe failed: … connection refused
```

`x2 over 7s`는 같은 일이 7초 동안 두 번 있었다는 뜻이다. 되풀이되는 일은 줄을 늘리지 않고 횟수만 센다. 컨테이너가 두 번 시작했으니(`Started`) 한 번 죽었다는 것을 짐작할 수 있다. 그런데 왜 죽었는지는 어느 줄에도 없다. 25장에서 메모리를 넘겨 죽었을 때도 그랬다. 이벤트에는 쿠버네티스가 한 일이 적히고, 컨테이너가 끝난 까닭은 파드의 `Last State`에 적힌다.

이벤트는 파드나 서비스처럼 API 서버에 저장되는 오브젝트인데, 수가 워낙 많아 오래 두지 않는다. 따로 정하지 않았다면 [한 시간](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/)이고, 되풀이되는 일은 마지막으로 되풀이된 때부터 센다. 정말 그런지 63분을 두었다가 같은 파드를 다시 보았다.

```bash
kubectl events --for pod/farm-api-7c9776f797-txqpd
kubectl describe pod farm-api-7c9776f797-txqpd
kubectl logs farm-api-7c9776f797-txqpd --previous
```

```text
LAST SEEN            TYPE      REASON      OBJECT                          MESSAGE
14m (x38 over 41m)   Warning   Unhealthy   Pod/farm-api-7c9776f797-txqpd   Readiness probe failed: … context deadline exceeded …

…
    Last State:     Terminated
      Reason:       Error
      Exit Code:    1
      Started:      Mon, 28 Dec 2026 13:23:55 +0000
      Finished:     Mon, 28 Dec 2026 13:23:58 +0000
…

{"time": "13:23:55", "pod": "farm-api-7c9776f797-txqpd", "event": "started", "version": "2.0"}
{"time": "13:23:58", "pod": "farm-api-7c9776f797-txqpd", "event": "crash"}
```

앞에서 본 다섯 줄은 하나도 남지 않았다. 한 줄 보이는 것은 다른 일이다. 그 뒤 실습 클러스터가 붐벼 프로브가 제때 답을 받지 못했고, 마지막이 14분 전이라 아직 남아 있다. 조용했다면 이 줄도 없었을 것이다. 새벽 세 시에 한 번 생긴 일을 아침에 이벤트로 찾을 수 없다는 말이다.

다행히 `Last State`와 앞 컨테이너의 로그는 그대로 있다. 둘은 시간이 아니라 파드를 따라다닌다. 파드가 그대로 있고 그 뒤로 다시 죽지 않았다면 며칠이 지나도 읽을 수 있다. 그래서 이상한 파드를 만나면 지우기 전에 이 둘부터 옮겨 적는다.

이제 소라의 빈손을 그림 하나로 설명할 수 있다.

![지금부터 거슬러 올라가 top은 마지막 값, 이벤트는 한 시간, 로그는 배포한 때까지 남고 모아 둔 것만 어제 아침에 닿는 모습](/images/study-kubernetes/56-how-long-light.png)
![지금부터 거슬러 올라가 top은 마지막 값, 이벤트는 한 시간, 로그는 배포한 때까지 남고 모아 둔 것만 어제 아침에 닿는 모습](/images/study-kubernetes/56-how-long-dark.png)

주황 점선이 민지가 말한 때다. 위의 세 줄은 어느 것도 거기에 닿지 못한다. 클러스터가 스스로 남기는 것은 지금 벌어지는 고장을 고치기에 알맞을 만큼뿐이다. 어제를 물으려면 맨 아래 줄처럼 누군가 때마다 읽어 다른 곳에 쌓아 두어야 한다.

## 4. 무엇을 지켜볼까

쌓기로 마음먹으면 이번에는 너무 많다. kubelet은 파드 하나를 두고도 쉰 가지가 넘는 지표를 내준다. 모두 그래프로 그려 놓아도 하루 종일 들여다볼 사람은 없다. 정할 것은 무엇이 어긋났을 때 사람을 부를지다.

먼저 부를 것은 손님이 겪는 일이다. 요청 가운데 오류로 끝난 비율과, 답하는 데 걸린 시간을 본다. 이 둘을 지켜보고 있었다면 민지가 전화하기 전에 소라가 먼저 알았을 것이다. 어디까지를 정상으로 볼지 정하는 법은 관측성 스터디의 [15장](/study/observability/15-slo-sli-alerting)에 있다. 까닭을 모르는 고장도 여기에 걸린다. [19장](/study/kubernetes/19-probes)에서 farm-api의 프로브는 데이터베이스를 확인하지 않게 했으니, farm-db가 멈춰도 farm-api는 모두 `1/1`이다. 파드 목록은 멀쩡하고 오류 비율만 치솟는다.

그다음은 쿠버네티스가 스스로 고치지 못하는 일이다. 파드 하나가 죽었다가 다시 뜬 것으로 사람을 깨울 까닭은 없다. 그러라고 쿠버네티스를 쓰는 것이다. 고쳐 보려고 애쓰는데도 한참 그대로일 때 부르면 된다. 널리 쓰는 [표준 규칙 모음](https://github.com/kubernetes-sigs/kubernetes-mixin/tree/master/alerts)에서 앞 장들의 고장과 짝이 맞는 것만 골랐다.

| 지켜볼 것 | 부르는 때 | 다룬 장 |
|---|---|---:|
| 되풀이해 죽는 파드 | 15분 이어질 때 | 18 |
| 준비되지 않는 파드 | 15분 이어질 때 | 19 |
| 바라는 수에 못 미치는 디플로이먼트 | 15분 이어질 때 | 16, 20 |
| 실패한 잡 | 15분 이어질 때 | 24 |
| 최대에 붙어 있는 HPA | 15분 이어질 때 | 29 |
| 차오르는 볼륨 | 3% 남았거나 나흘 안에 찰 때 | 40 |
| `NotReady`인 노드 | 15분 이어질 때 | 27 |

15분은 저절로 나을 틈을 주는 시간이다. 노드가 죽어 파드가 옮겨지는 데도 6분쯤이면 되니, 그보다 오래 끌면 사람이 볼 일이다. 디스크만 다르다. 저절로 비워지지 않으므로 차는 속도를 보고 미리 부른다.

이 목록은 바라는 것과 실제가 어긋난 것만 잡는다. 크론잡에는 빈틈이 하나 있다. 잡이 돌다 실패하면 걸리지만, [24장](/study/kubernetes/24-job-cronjob)의 `field-stats`가 멈춰 있거나(`suspend`) 때를 놓쳐 잡이 아예 만들어지지 않으면 실패한 잡도 없다. 통계처럼 날마다 나와야 하는 것은 실패가 아니라 마지막으로 성공한 때를 본다. 크론잡의 `status.lastSuccessfulTime`에 적혀 있고, 하루가 넘었으면 부른다.

거꾸로 CPU 사용률이 높다는 것만으로는 부르지 않는다. 손님이 느려진 것을 모른다면 노드를 알뜰하게 쓰는 중일 뿐이다. 늘려야 할 때라면 [29장](/study/kubernetes/29-hpa)의 HPA가 먼저 움직인다.

## 5. 모아서 보기

지켜볼 것이 정해졌으니 누가 모으는지 보자. 도구의 이름은 낯설어도 자리는 지금까지 본 것들 옆이다.

![Prometheus가 네 곳에서 지표를 읽어 쌓고, 노드마다 뜬 수집기가 로그를 저장소로 보내 Grafana에서 함께 보는 구성](/images/study-kubernetes/56-collect-light.png)
![Prometheus가 네 곳에서 지표를 읽어 쌓고, 노드마다 뜬 수집기가 로그를 저장소로 보내 Grafana에서 함께 보는 구성](/images/study-kubernetes/56-collect-dark.png)

위쪽이 지표다. **Prometheus**는 정해 둔 간격마다 여러 곳을 돌며 1절에서 본 것 같은 숫자를 읽어, 시각과 함께 쌓아 두는 프로그램이다. 파드의 CPU와 메모리는 metrics-server를 거치지 않고 kubelet에게 바로 묻고, 노드의 디스크와 메모리는 넷째 줄의 node-exporter에게 묻는다. 둘째 줄의 kube-state-metrics는 우리가 `kubectl get`으로 눈으로 보던 것을 숫자로 바꿔 준다. `RESTARTS`가 몇인지, 바라는 파드가 몇이고 준비된 것이 몇인지가 여기서 나온다. 4절의 표에서 볼륨을 뺀 나머지는 모두 이 숫자에 거는 규칙이다. 규칙에 걸리면 Alertmanager가 사람을 부른다.

맨 위의 요청 수와 걸린 시간은 앱이 내주어야 한다. farm-api에는 아직 그런 주소가 없다. 앱에 라이브러리를 넣어 `/metrics`를 열거나, 손님의 요청이 모두 지나는 문([37장](/study/kubernetes/37-gateway-api)의 게이트웨이)이 세어 둔 값을 쓴다.

아래쪽은 로그다. 22장에서 노드마다 하나씩 띄운 `log-agent`는 폴더의 이름만 찍었다. 진짜 수집기는 같은 자리에서 파일을 읽어 저장소로 보낸다. 파드가 지워져 파일이 사라져도 이미 옮겨 둔 뒤다. 이벤트도 같은 저장소로 보내 두면 한 시간이 지난 것까지 찾을 수 있다. 누가 무엇을 바꿨는지 적는 감사 로그([47장](/study/kubernetes/47-supply-chain-secrets))는 컨트롤 플레인 노드의 파일로 쌓이는데, 이것도 수집기가 바로 밖으로 내보내게 한다. 그 노드에 들어온 사람이 자기 흔적을 지우더라도 사본은 남는다. 이렇게 모은 지표와 로그를 한 화면에서 그려 보고 찾아보는 곳이 오른쪽의 Grafana다.

모으는 쪽은 줄 단위로 읽으므로 앱도 맞춰 주는 것이 좋다. farm-api처럼 한 줄에 한 사건을 JSON으로 찍으면 `status`가 500인 것만 고르는 일이 쉽다. 파이썬의 오류처럼 수십 줄로 나오는 말은 줄마다 따로 저장되어 흩어지니, 오류도 한 줄에 담아 찍게 한다. 비밀번호나 토큰은 찍지 않는다. 한번 모인 로그는 앱의 시크릿을 볼 수 없는 사람도 검색해 본다.

::: warning 지켜보는 도구를 어디에 둘까
클러스터 안에 두면 클러스터가 멈출 때 함께 멈춘다. 가장 알림이 필요한 날에 알림이 오지 않는 것이다. 적어도 앱의 주소를 밖에서 불러 보는 검사 하나와 사람을 부르는 길은 클러스터 밖에 둔다. 손이 모자란 팀이라면 저장소까지 관리형 서비스에 맡기는 것도 방법이다.
:::

직접 깔아 볼 때는 관측성 스터디를 이 순서로 읽으면 된다.

- 한꺼번에 깔기: [37장 Kubernetes 배포](/study/observability/37-kubernetes-deployment). 그림의 위쪽이 헬름 차트 하나에 들어 있다.
- 쌓인 지표에 묻는 법: [9장 PromQL 기초](/study/observability/09-promql-basics)
- 알림 규칙: [11장](/study/observability/11-recording-alerting-rules)
- 로그를 모으고 찾기: [16장 Loki](/study/observability/16-loki-architecture)
- 요청 하나가 여러 앱을 지나간 길: [20장 분산 트레이싱](/study/observability/20-distributed-tracing-basics)

이 구성이 있었다면 민지의 전화는 이렇게 끝났을 것이다. 어제 아침 아홉 시로 그래프를 돌려 farm-api의 응답 시간이 늘어난 때를 찾고, 같은 때의 CPU와 파드 수를 겹쳐 본 다음, 그 몇 분의 로그만 골라 읽는다. 명령으로 하던 일과 순서는 같고, 지금 대신 어제를 본다는 것만 다르다. 25장에서 어림으로 적어 둔 자원 요청도 이렇게 쌓인 며칠 치를 보고 다시 정한다.

::: tip 핵심 정리
- `kubectl top`의 값은 kubelet이 cgroup에서 읽고 metrics-server가 15초마다 모은 것이다. 지금 값만 있고 지난 값은 없다.
- `top`의 메모리는 비울 수 있는 파일 캐시를 뺀 값이다. 컨테이너 안의 `free`는 노드 전체를 보여 주므로 쓰지 않는다.
- 로그는 노드의 파일이다. `10Mi`마다 새 파일로 바뀌고 `kubectl logs`는 지금 적는 파일만 읽는다. 파드를 지우면 함께 지워진다.
- 이벤트는 한 시간 뒤에 사라진다. 그 뒤에는 파드의 `Last State`와 `kubectl logs --previous`를 보며, 둘 다 바로 앞의 한 번만 남는다.
- 알림은 손님이 겪는 것에 먼저 걸고, 쿠버네티스가 15분쯤 애써도 고치지 못한 것에 건다.
- 지난 일을 보려면 지표와 로그와 이벤트를 따로 모은다. 사람을 부르는 길은 클러스터 밖에도 둔다.
:::

## 문제로 확인하기

::: quiz 확인
아침 아홉 시에 출근해 보니 이렇다. 그새 배포한 적은 없다. 새벽 세 시쯤 죽은 까닭을 찾으려면 무엇을 치는 것이 맞는가?

```text
NAME                        READY   STATUS    RESTARTS      AGE
farm-api-7c9776f797-5gcnx   1/1     Running   0             2d
farm-api-7c9776f797-j6fsp   1/1     Running   1 (6h2m ago)  2d
```

1. `kubectl events --for pod/farm-api-7c9776f797-j6fsp`
2. `kubectl logs farm-api-7c9776f797-j6fsp | head`
3. `kubectl top pod farm-api-7c9776f797-j6fsp`
4. `kubectl describe pod farm-api-7c9776f797-j6fsp`

답: 4

파드가 그대로 있고 그 뒤로 다시 죽지 않았으니 `Last State`에 까닭과 종료 코드가 남아 있다. 이어서 `kubectl logs --previous`로 앞 컨테이너의 마지막 말을 읽는다.

이벤트는 다섯 시간 전에 지워졌다. 2번처럼 `--previous` 없이 치면 여섯 시간 전에 새로 뜬 컨테이너의 로그만 나온다. `top`은 지금 값만 알려 준다.
:::

::: quiz 확인
파일을 많이 읽고 쓰는 앱의 cgroup을 보니 이렇다. 1Mi는 1,048,576바이트다. `kubectl top`에는 메모리가 몇 Mi로 나오는가?

```text
memory.current  104857600
inactive_file    62914560
anon             36700160
```

답: 40 | 40Mi | 40 Mi

`top`은 `memory.current`에서 `inactive_file`을 뺀 값을 보여 준다. 104,857,600에서 62,914,560을 빼면 41,943,040이고, 1,048,576으로 나누면 40이다. 100이라고 답했다면 비울 수 있는 캐시까지 센 것이다. `anon`만 세면 35가 되는데, 요즘 쓰인 파일 캐시처럼 바로 비우기 어려운 몫이 빠진다.
:::

::: quiz 확인
개발자가 `kubectl logs`로 아홉 시 정각의 요청 기록을 찾는데, 로그가 아홉 시 이십 분에서 시작한다. 파드의 `RESTARTS`는 0이고 `AGE`는 `3d`다. 무슨 일이 있었는가?

1. 아홉 시 이십 분에 컨테이너가 죽었다가 다시 떴다
2. 로그 파일이 커져 새 파일로 바뀌었고, 앞의 것은 명령으로 보이지 않는다
3. 한 시간이 지난 로그를 API 서버가 지웠다
4. 아홉 시에는 요청이 하나도 오지 않았다

답: 2

`kubectl logs`는 지금 적고 있는 파일만 읽는다. 붐비는 아침에 `10Mi`가 차서 이름을 바꿔 물러났고, 새 파일은 아홉 시 이십 분부터 적혔다. 노드의 폴더에는 아직 앞의 파일이 남아 있을 수 있다.

다시 떴다면 `RESTARTS`가 1이었을 것이다. 한 시간 뒤에 지워지는 것은 이벤트이고, 로그는 API 서버가 아니라 노드에 있다.
:::

## 다음 챕터

[문제 해결](/study/kubernetes/57-troubleshooting)에서는 지금 벌어지고 있는 고장을 다룬다. 앞의 장들에서 하나씩 만난 고장을 한꺼번에 만들어 놓고, 어디서부터 보면 되는지 순서를 세운다.
