---
title: "노드를 가리고 고르게 펴기"
description: "노드 하나를 통계에만 내주려고 테인트와 톨러레이션을 쓴다. 노드가 죽고 5분이 넘어서야 파드가 옮겨지는 까닭을 같은 장치로 풀고, 파드를 노드와 가용 영역에 고르게 펴다가 셋째가 멈추는 함정을 겪는다."
date: 2026-12-24
tags: [쿠버네티스, 테인트, 톨러레이션, topologySpreadConstraints, 가용 영역]
prev: /study/kubernetes/26-scheduler
next: /study/kubernetes/28-priority-eviction
---

# 노드를 가리고 고르게 펴기

## 면접 질문

::: details Q1. (기본) 테인트와 톨러레이션은 노드 어피니티와 무엇이 다른가?
방향이 반대다. 어피니티는 파드가 갈 노드를 고르는 조건이고, 테인트는 노드가 파드를 거절하는 표시다. 테인트가 붙은 노드에는 그것을 견딘다고 톨러레이션을 적은 파드만 들어간다. 다만 톨러레이션은 들어가도 된다는 허락일 뿐 그리로 보내 주지는 않는다. 노드를 한 앱에만 내주려면 테인트로 남을 막고, 라벨과 nodeSelector로 그 앱을 그리로 보낸다.
:::

::: details Q2. (기본) 테인트의 효과 세 가지는 떠 있는 파드에게 어떻게 다른가?
`NoSchedule`은 새 파드만 막고 떠 있는 파드는 그대로 둔다. `PreferNoSchedule`은 되도록 피하게 할 뿐이라 자리가 모자라면 새 파드도 들어온다. `NoExecute`는 새 파드를 막는 데 더해, 견디지 못하는 파드라면 떠 있는 것까지 내보낸다. 톨러레이션에 `tolerationSeconds`를 적으면 그 시간만큼만 버틴다.
:::

::: details Q3. (기본) 노드가 갑자기 죽었다. 그 위의 파드는 언제 다른 노드에 새로 뜨는가?
기본값대로라면 6분쯤 뒤다. kubelet의 소식이 50초 동안 끊기면 노드가 `NotReady`가 되고 `NoExecute` 테인트가 붙는다. 모든 파드에는 이 테인트를 300초 동안 견디는 톨러레이션이 저절로 들어 있어, 그 시간이 지나야 지워지고 새로 만들어진다. 더 빨리 옮기려면 파드에 `tolerationSeconds`를 짧게 적는다. 처음 50초 동안에는 죽은 파드로도 요청이 가므로 복제본을 여러 노드에 나눠 두는 것이 먼저다.
:::

::: details Q4. (심화) 워커 노드 둘에 복제본 셋을 `maxSkew: 1`로 고르게 펴라고 했더니 하나가 `Pending`이다. 왜 그런가?
앱이 갈 수 없는 컨트롤 플레인 노드까지 셈에 들어가기 때문이다. 셋째를 워커에 놓으면 2, 1, 0이 되어 가장 많은 곳과 적은 곳의 차이가 2가 된다. `nodeTaintsPolicy: Honor`를 적으면 견디지 못하는 테인트가 붙은 노드를 빼고 세므로 2와 1로 놓인다.
:::

::: details Q5. (심화) 여러 노드에 복제본을 나눠 두었는데도 데이터센터 한 곳의 정전으로 앱이 통째로 멈췄다. 무엇을 놓쳤는가?
노드는 달라도 모두 같은 가용 영역에 있었던 것이다. `kubernetes.io/hostname`만 보고 펴면 영역이 겹치는 것은 막지 못한다. `topologyKey`에 `topology.kubernetes.io/zone`을 적은 규칙을 더해 영역마다 나눈다. 클라우드의 노드에는 이 라벨이 저절로 붙지만, 직접 세운 클러스터에는 사람이 붙여야 한다.
:::

::: info 학습 목표
- 테인트와 톨러레이션과 라벨을 함께 써서 노드를 한 가지 일에만 내줄 수 있다.
- 테인트의 세 가지 효과를 비교하고 알맞은 것을 고를 수 있다.
- 노드가 멈춘 뒤 파드가 옮겨지기까지의 시간을 계산하고, 줄이는 법을 매니페스트에 적을 수 있다.
- 파드를 노드와 가용 영역에 고르게 펴는 규칙을 적고, `Pending`에 걸렸을 때 까닭을 진단할 수 있다.
:::

::: tip 시작하기 전에
[26장](/study/kubernetes/26-scheduler)에서 이어진다. 노드에 붙이는 표시는 그 노드의 모든 파드에 영향을 주므로 연습용 클러스터에서만 따라 한다. 사람이 `NoExecute`를 붙여 파드를 내보내는 장면은 직접 돌린 것이 아니라 공식 문서와 소스 코드를 따라 설명한다.
:::

지난해 통계를 다시 뽑는 날이면 farm-api의 답이 느려진다. 같은 노드에서 CPU를 나눠 쓰기 때문이다. 소라는 `saessak-worker2`를 통계에만 내주기로 했다. 26장에서 배운 대로 라벨을 붙이고 통계에 `nodeSelector`를 적으면 통계는 모두 그리로 간다.

그런데 이것으로는 반만 된다. farm-api도 여전히 그 노드로 온다. 막으려면 farm-api에도, farm-web에도, 앞으로 올릴 모든 앱에도 그 노드만 빼 달라고 적어야 한다. 한 사람만 잊어도 소용이 없다. 파드마다 부탁하는 대신 노드가 스스로 거절하게 할 수는 없을까.

## 1. 아무나 오지 못하게

이미 그렇게 하는 노드가 하나 있다. 컨트롤 플레인이다. [22장](/study/kubernetes/22-daemonset)에서 그 노드에 **테인트**(taint)가 붙어 있는 것을 보았다. 얼룩이라는 뜻인데, 노드에 묻혀 두면 그것을 견디지 못하는 파드는 오지 않는다. 워커 노드에도 같은 것을 붙여 본다.

```bash
kubectl taint node saessak-worker2 saessak.example/only=batch:NoSchedule
kubectl describe node saessak-worker2 | grep Taints
kubectl get pods -o wide
```

```text
node/saessak-worker2 tainted

Taints:             saessak.example/only=batch:NoSchedule

NAME                        READY   STATUS    …   AGE   IP            NODE              …
farm-api-589659794b-h77wj   1/1     Running   …   92s   10.244.1.84   saessak-worker2   …
farm-api-589659794b-lvzfm   1/1     Running   …   92s   10.244.2.33   saessak-worker    …
farm-api-589659794b-tmrd5   1/1     Running   …   92s   10.244.1.83   saessak-worker2   …
```

테인트는 세 토막이다. 앞의 `saessak.example/only`가 키이고 `batch`가 값이다. 쌍점 뒤의 `NoSchedule`은 효과로, 새 파드를 놓지 말라는 뜻이다. 새 파드라고 했으니 이미 떠 있던 farm-api 둘은 그대로 있다. 다시 띄우면 어떻게 될까.

```bash
kubectl rollout restart deployment/farm-api
kubectl rollout status deployment/farm-api
kubectl get pods -o wide
```

```text
…
deployment "farm-api" successfully rolled out

NAME                        READY   STATUS    …   AGE   IP            NODE             …
farm-api-5965b6fd54-96cf4   1/1     Running   …   8s    10.244.2.44   saessak-worker   …
farm-api-5965b6fd54-9n8zz   1/1     Running   …   7s    10.244.2.45   saessak-worker   …
farm-api-5965b6fd54-dzwnj   1/1     Running   …   9s    10.244.2.43   saessak-worker   …
```

셋이 모두 `saessak-worker`로 갔다. `farm-api.yaml`에는 한 글자도 더하지 않았다. 앞으로 어떤 앱이 새로 와도 마찬가지다. 워커가 둘뿐이라 farm-api가 한 노드에 몰렸는데, 연습이라 그렇다. 실제로 이렇게 하려면 앱이 쓸 노드를 둘 이상 남겨 둔다.

### 들어올 자격과 보내는 길

이제 통계를 들여보낼 차례다. 테인트를 견딘다고 파드에 적는 것이 **톨러레이션**(toleration)이다. 26장의 `stats-year.yaml`에서 `restartPolicy` 위에 있던 노드 고르는 규칙을 지우고, 그 자리에 다섯 줄을 넣는다. CPU 요청은 `500m`으로 줄인다.

```yaml
      tolerations:
        - key: saessak.example/only
          operator: Equal          # 키와 값이 모두 같으면
          value: batch
          effect: NoSchedule       # 이 효과를 견딘다
```

```bash
kubectl apply -f stats-year.yaml
kubectl get pods -l app=stats-year -o wide
```

```text
job.batch/stats-year created

NAME               READY   STATUS    …   AGE   IP            NODE              …
stats-year-5lxhb   1/1     Running   …   5s    10.244.1.92   saessak-worker2   …
stats-year-cbx2p   1/1     Running   …   5s    10.244.1.93   saessak-worker2   …
stats-year-kl674   1/1     Running   …   5s    10.244.2.48   saessak-worker    …
```

둘은 내준 노드로 갔는데 하나는 farm-api가 있는 노드로 가 버렸다. 고장이 아니다. 톨러레이션은 그 노드에 들어가도 된다는 허락이지, 그리로 가라는 지시가 아니다. 허락을 받은 파드에게는 두 노드가 모두 열려 있으니 스케줄러는 평소처럼 점수를 매겨 나눈다.

통계를 그리로만 보내는 일은 라벨이 맡는다. 노드에 라벨도 붙이고, 파드의 `tolerations` 위에 두 줄을 더한다. 라벨의 키와 값을 테인트와 같게 지으면 짝이라는 것이 한눈에 보인다.

```yaml
      nodeSelector:
        saessak.example/only: batch
```

```bash
kubectl label node saessak-worker2 saessak.example/only=batch
kubectl delete job stats-year
kubectl wait --for=delete pod -l app=stats-year --timeout=1m
kubectl apply -f stats-year.yaml
kubectl get pods -l app=stats-year -o wide
```

```text
…
NAME               READY   STATUS    …   AGE   IP            NODE              …
stats-year-68l6d   1/1     Running   …   36s   10.244.1.94   saessak-worker2   …
stats-year-lcbmt   1/1     Running   …   36s   10.244.1.95   saessak-worker2   …
stats-year-zcnvs   1/1     Running   …   36s   10.244.1.96   saessak-worker2   …
```

이제 셋이 모두 내준 노드에 있다. 테인트는 남을 막고, 라벨은 통계를 데려온다. 파드에 무엇을 적었는지에 따라 갈 수 있는 곳이 이렇게 갈린다.

![아무것도 적지 않은 farm-api, 톨러레이션만 적은 통계, nodeSelector까지 적은 통계가 두 노드 가운데 갈 수 있는 곳](/images/study-kubernetes/27-taint-label-light.png)
![아무것도 적지 않은 farm-api, 톨러레이션만 적은 통계, nodeSelector까지 적은 통계가 두 노드 가운데 갈 수 있는 곳](/images/study-kubernetes/27-taint-label-dark.png)

왼쪽 칸이 비는 것은 라벨 덕분이고 오른쪽 칸이 비는 것은 테인트 덕분이다. 둘 가운데 하나만 쓰면 어느 한쪽이 샌다. 그래픽 카드가 꽂힌 비싼 노드를 아껴 쓸 때도, 팀마다 노드를 나눌 때도 같은 짝을 쓴다.

테인트가 자물쇠는 아니라는 것도 알아 두자. 톨러레이션은 파드를 적는 사람이 스스로 붙이는 것이라, 누구든 다섯 줄만 적으면 들어온다. 실수로 들어오는 것을 막는 장치이지 작정한 사람을 막는 장치가 아니다. 남의 노드를 견디겠다고 적는 것까지 막으려면 정책으로 거른다([46장](/study/kubernetes/46-admission-policy)).

## 2. 세 가지 효과

지난해 통계는 며칠에 한 번 돌린다. 나머지 날에는 노드 하나가 텅 비어 있는데, farm-api가 바쁜 날에도 거기를 쓰지 못한다. 아깝다면 거절을 부드럽게 바꾼다. 붙였던 테인트를 떼고, 효과를 `PreferNoSchedule`로 바꿔 다시 붙인다. 떼는 명령은 라벨처럼 끝에 `-`를 붙인다.

```bash
kubectl taint node saessak-worker2 saessak.example/only=batch:NoSchedule-
kubectl taint node saessak-worker2 saessak.example/only=batch:PreferNoSchedule
```

되도록 피하라는 뜻이다. 거르지 않고 점수만 깎는다. 정말 그런지 보려고 farm-api를 지웠다가 새로 띄우고, 톨러레이션도 `nodeSelector`도 없는 통계 파드 셋을 CPU `1500m`씩 요청하게 해서 함께 올려 보았다. 통계 둘이면 노드 하나가 거의 차는 양이다.

```text
NAME                        READY   STATUS    …   AGE   IP            NODE              …
farm-api-589659794b-6wnmk   1/1     Running   …   7s    10.244.2.53   saessak-worker    …
farm-api-589659794b-c4kqd   1/1     Running   …   7s    10.244.2.54   saessak-worker    …
farm-api-589659794b-drkmn   1/1     Running   …   7s    10.244.2.55   saessak-worker    …
stats-year-6w2j4            1/1     Running   …   7s    10.244.1.99   saessak-worker2   …
stats-year-f7btc            1/1     Running   …   7s    10.244.2.57   saessak-worker    …
stats-year-wnqxd            1/1     Running   …   7s    10.244.2.56   saessak-worker    …
```

다섯은 테인트가 없는 노드에 모였고, 더 들어갈 자리가 없는 하나만 `saessak-worker2`로 넘어갔다. `NoSchedule`이었다면 이 하나는 `Pending`으로 남았을 것이다.

거꾸로 더 단단한 것이 `NoExecute`다. 새 파드를 막을 뿐 아니라, 견디지 못하는 파드라면 떠 있는 것까지 내보낸다.

| 효과 | 새 파드 | 떠 있는 파드 |
|---|---|---|
| `PreferNoSchedule` | 되도록 피한다 | 그대로 둔다 |
| `NoSchedule` | 막는다 | 그대로 둔다 |
| `NoExecute` | 막는다 | 내보낸다 |

`NoExecute`는 사람이 손으로 붙일 일이 드물다. 견디지 못하는 파드를 [한꺼번에 지우기](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/) 때문이다. 복제본 셋이 모두 그 노드에 있었다면 셋이 함께 꺼진다. 점검하려고 노드를 비울 때는 앱이 버틸 수 있는지 보며 내보내는 `kubectl drain`을 쓴다([49장](/study/kubernetes/49-upgrade-drain)).

### 쿠버네티스가 붙이는 테인트

테인트는 사람만 붙이는 것이 아니다. 26장에서 `kubectl cordon`으로 막은 노드를 `describe`로 보면 이런 줄이 있다.

```text
Taints:             node.kubernetes.io/unschedulable:NoSchedule
```

노드를 막아 두는 일도 테인트로 적힌다. 노드의 메모리나 디스크가 모자라면 `node.kubernetes.io/memory-pressure`나 `disk-pressure`가 [저절로 붙어](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/#taint-nodes-by-condition) 새 파드가 오지 않고, 사정이 나아지면 떨어진다. 22장의 데몬셋에 적지도 않은 톨러레이션이 여섯 줄 붙어 있던 것도 이 때문이다. 노드가 힘들어도 로그를 모으는 파드는 있어야 하니, 컨트롤러가 이런 테인트를 견디게 해 둔 것이다.

톨러레이션을 적을 때 값까지 견줄 필요가 없으면 `operator: Exists`를 쓰고 `value`를 뺀다. 저절로 붙는 테인트에는 값이 없으므로 이쪽을 쓴다. `effect`를 빼면 그 키의 모든 효과를 견딘다.

다음으로 넘어가기 전에 노드의 표시를 모두 떼고 통계도 지운다. 하나라도 남으면 뒤의 출력이 달라진다.

```bash
kubectl taint node saessak-worker2 saessak.example/only-
kubectl label node saessak-worker2 saessak.example/only-
kubectl delete job stats-year
```

## 3. 노드가 죽고 5분

[12장](/study/kubernetes/12-first-deploy)에서 노드가 통째로 멈추면 그 위의 파드가 다른 노드에 새로 뜨기까지 6분쯤 걸린다고 했다. 파드 하나를 지웠을 때는 2초였다. 왜 이렇게 오래 걸리는지 이제 풀 수 있다. 아무 표시도 하지 않은 farm-api 파드를 `kubectl describe pod`로 보면 우리가 적지 않은 줄이 있다.

```text
Tolerations:                 node.kubernetes.io/not-ready:NoExecute op=Exists for 300s
                             node.kubernetes.io/unreachable:NoExecute op=Exists for 300s
```

파드가 만들어질 때 쿠버네티스가 [모든 파드에 넣어 주는](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/#taint-based-evictions) 톨러레이션이다. `not-ready`는 kubelet이 스스로 준비되지 않았다고 알린 노드에, `unreachable`은 소식이 아예 끊긴 노드에 붙는 테인트다. 둘 다 효과가 `NoExecute`이니 원래라면 붙자마자 파드가 나가야 한다. 그것을 300초 동안 견디라고 적혀 있다.

서버 한 대의 전원이 나갔다고 하고 시간을 따라가 보자.

![노드가 멈추고 50초 뒤 테인트가 붙고, 톨러레이션이 견디는 300초가 지나 파드가 옮겨지는 시간 순서](/images/study-kubernetes/27-node-down-light.png)
![노드가 멈추고 50초 뒤 테인트가 붙고, 톨러레이션이 견디는 300초가 지나 파드가 옮겨지는 시간 순서](/images/study-kubernetes/27-node-down-dark.png)

전원이 나가도 처음에는 아무도 모른다. [13장](/study/kubernetes/13-cluster-components)에서 kubelet은 10초마다 살아 있다는 표시를 적는다고 했다. 한두 번 늦는 일은 흔하므로 컨트롤러 매니저는 50초를 기다려 본다. 그래도 소식이 없으면 노드를 `NotReady`로 바꾸고 `unreachable` 테인트를 붙인다. 이때 그 노드의 파드도 모두 준비 안 됨으로 바꾸기 때문에, 서비스는 더는 그리로 요청을 보내지 않는다.

테인트가 붙은 때부터 300초를 센다. 그동안 노드가 돌아오면 테인트가 떨어지고 아무 일도 없었던 것이 된다. 끝내 돌아오지 않으면 파드를 지우고, 디플로이먼트가 모자란 수를 다른 노드에 채운다. 50초와 300초를 더해 350초, 거의 6분이다.

셈이 맞는지 노트북의 클러스터에서 `saessak-worker2`를 강제로 꺼 보았다. farm-api 셋 가운데 둘이 거기 있었다. 5초마다 들여다보니 54초째에 노드에 테인트가 붙어 있었다. 그대로이던 두 파드는 350초를 조금 넘겨 `Terminating`으로 바뀌었고, 363초째에는 옆 노드에 새 파드 둘이 떠 있었다.

들여다보는 동안 속기 쉬운 것이 하나 있었다. 노드가 `NotReady`가 된 뒤에도 `kubectl get pods`에는 죽은 노드의 파드가 5분 내내 `1/1`에 `Running`으로 나왔다. 이 칸들은 kubelet이 마지막으로 적어 둔 컨테이너의 상태를 보여 주는데, 고쳐 적을 kubelet이 노드와 함께 꺼졌기 때문이다. 노드가 의심스러우면 파드의 목록이 아니라 `kubectl get nodes`부터 본다.

5분이나 봐주는 것은 끊긴 노드가 금세 돌아오는 일이 많아서다. 네트워크가 1분 끊겼다고 그 노드의 파드를 모두 옮기면, 남은 노드에 파드가 한꺼번에 몰리고 이미지도 새로 받아야 한다. 1분만 기다렸으면 될 일이 더 커진다.

손님에게 아픈 것은 5분보다 앞의 50초다. 그 사이에는 죽은 노드의 파드로도 요청이 간다. 위에서 노드를 껐을 때도 처음 1분 동안 보낸 요청 80건 가운데 35건이 1초 안에 답을 받지 못했다. 이 시간은 컨트롤 플레인의 설정이라 앱에서 줄일 수 없다. 그러니 복제본을 여러 노드에 나눠 두어, 끊기는 요청이 전부가 아니라 일부가 되게 하는 것이 먼저다. 나누는 법이 4절이다.

### 더 빨리 옮기려면

뒤의 300초는 앱마다 정할 수 있다. 복제본이 적어 하나라도 빨리 채워야 하는 앱이라면 `containers` 위에 직접 적는다.

```yaml
      tolerations:
        - key: node.kubernetes.io/unreachable
          operator: Exists
          effect: NoExecute
          tolerationSeconds: 30        # 300 대신
        - key: node.kubernetes.io/not-ready
          operator: Exists
          effect: NoExecute
          tolerationSeconds: 30
```

넣고 다시 `describe`로 보면 두 줄의 끝이 `for 30s`로 바뀌어 있다. 이제 80초쯤이면 옮겨진다. 짧을수록 좋은 것은 아니다. 네트워크 장비를 다시 켜는 1분 사이에도 파드가 옮겨 다니게 된다. 데이터를 노드의 디스크에 두고 쓰는 앱이라면 거꾸로 늘려서 돌아올 때까지 기다리게 한다.

옮겨진 다음에도 옛 파드는 목록에 `Terminating`으로 남는다. 지우라는 말을 들을 kubelet과 연락이 닿지 않기 때문이다. 네트워크만 끊긴 노드라면 그 안의 컨테이너는 아직 돌고 있을 수도 있다. 디플로이먼트는 상관하지 않고 새 파드를 띄우지만, 같은 이름이 둘이 되면 안 되는 스테이트풀셋은 띄우지 않고 기다린다([23장](/study/kubernetes/23-statefulset)).

::: info 노드가 한꺼번에 많이 끊기면
노드의 55% 이상이 한꺼번에 끊겼는지도 본다. 데이터센터를 여럿에 나눠 쓰는 클러스터라면 저마다 따로 센다. 그럴 때는 서버가 모두 죽었다기보다 컨트롤 플레인과의 사이가 끊겼을 가능성이 크다. 그래서 파드를 내보내는 속도를 늦추고, 노드가 50대 이하인 클러스터에서는 [아예 멈춘다](https://kubernetes.io/docs/concepts/architecture/nodes/#rate-limits-on-eviction).
:::

## 4. 고르게 펴기

노드 하나가 죽어도 버티려면 복제본이 나뉘어 있어야 한다. 26장에서 써 본 파드 안티어피니티는 둘 가운데 하나였다. `required`는 노드마다 하나까지만 허락해서 노드보다 많이 띄울 수 없었고, `preferred`는 되도록이라는 부탁이라 얼마나 고른지 정할 수 없었다. 바라는 것은 그 사이다. 하나 넘게 놓아도 좋으니 한쪽으로 기울지만 않으면 된다.

이 바람을 그대로 적는 칸이 **토폴로지 분산 제약**(topology spread constraints)이다. 이름은 길지만 하는 일은 수를 세어 견주는 것뿐이다. `farm-api.yaml`의 `containers` 위에 넣는다. 3절의 `tolerations`를 넣어 보았다면 먼저 지운다.

```yaml
      topologySpreadConstraints:
        - topologyKey: kubernetes.io/hostname    # 노드마다 세어서
          maxSkew: 1                             # 가장 많은 곳과 적은 곳의 차이는 1까지
          whenUnsatisfiable: DoNotSchedule       # 못 지키면 놓지 않는다
          labelSelector:                         # 셀 파드
            matchLabels:
              app: farm-api
```

`topologyKey`는 26장에서 본 것과 같다. 이 라벨의 값이 같은 노드들을 한 묶음으로 치고, 묶음마다 `labelSelector`에 맞는 파드를 센다. 새 파드를 놓은 다음 그 묶음의 수가 가장 적은 묶음보다 `maxSkew`를 넘겨 많아지면 그 노드에는 놓지 않는다. 워커 둘에 셋이면 2와 1로 나뉠 것이다.

```bash
kubectl delete deployment farm-api
kubectl wait --for=delete pod -l app=farm-api --timeout=1m
kubectl apply -f farm-api.yaml
kubectl get pods -o wide
kubectl describe pod farm-api-7c5786c8bc-mkv76      # Pending인 파드의 이름
```

```text
…
NAME                        READY   STATUS    …   AGE   IP             NODE              …
farm-api-7c5786c8bc-bn9jx   1/1     Running   …   9s    10.244.1.105   saessak-worker2   …
farm-api-7c5786c8bc-lhnll   1/1     Running   …   9s    10.244.2.62    saessak-worker    …
farm-api-7c5786c8bc-mkv76   0/1     Pending   …   9s    <none>         <none>            …

…
  Warning  FailedScheduling  …  0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 node(s) didn't match pod topology spread constraints. …
```

셋째가 `Pending`이다. 워커 둘이 모두 규칙에 걸렸다고 한다. 1과 1에서 하나를 더하면 2와 1이고 차이는 1인데, 왜 안 된다는 것일까.

![컨트롤 플레인을 0개로 세면 차이가 2가 되어 셋째를 못 놓고, 빼고 세면 차이가 1이 되어 놓는 모습](/images/study-kubernetes/27-spread-count-light.png)
![컨트롤 플레인을 0개로 세면 차이가 2가 되어 셋째를 못 놓고, 빼고 세면 차이가 1이 되어 놓는 모습](/images/study-kubernetes/27-spread-count-dark.png)

컨트롤 플레인 때문이다. 거기에도 `kubernetes.io/hostname` 라벨이 있으니 묶음 하나로 세어진다. 앱이 갈 수 없는 노드인데도 0개짜리 묶음이 되어, 셋째를 놓는 순간 2, 1, 0이 된다. 스케줄러는 테인트를 노드를 거를 때는 보지만, 묶음을 셀 때는 [따로 말하지 않으면](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/#spread-constraint-definition) 보지 않는다. 테인트도 살펴 세라고 한 줄을 더한다.

```yaml
          nodeTaintsPolicy: Honor                # 못 견디는 테인트가 붙은 노드는 세지 않는다
```

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl get pods -o wide
```

```text
…
deployment "farm-api" successfully rolled out

NAME                        READY   STATUS    …   AGE   IP             NODE              …
farm-api-865ff5cd64-5lp9m   1/1     Running   …   11s   10.244.1.106   saessak-worker2   …
farm-api-865ff5cd64-9bw8s   1/1     Running   …   12s   10.244.2.63    saessak-worker    …
farm-api-865ff5cd64-nl24g   1/1     Running   …   9s    10.244.1.107   saessak-worker2   …
```

셋이 모두 떴다. `Honor`는 노드가 죽거나 막혔을 때도 값을 한다. 죽은 노드에는 3절의 테인트가, `cordon`으로 막아 둔 노드에는 2절의 테인트가 붙으므로 셈에서 빠지고, 남은 노드에 새 파드를 놓을 수 있다. 이 글의 실습 중에도 노드 하나가 잠깐 `NotReady`가 된 적이 있는데, 그때 띄운 셋은 모두 다른 노드로 갔다. `Honor`를 적지 않으면 죽은 노드가 0개짜리 묶음으로 남아 옮겨 갈 파드를 붙잡는다.

판을 바꾸는 동안에는 옛 파드와 새 파드가 함께 세어진다. 둘을 합쳐 고르게 놓은 뒤 옛 파드가 빠지면 새 파드만으로는 기울 수 있다. `matchLabelKeys: [pod-template-hash]`를 함께 적으면 같은 틀에서 나온 파드끼리만 센다. `pod-template-hash`는 파드 이름의 가운데에 들어가는 `865ff5cd64` 같은 글자로, 파드에 라벨로도 붙어 있다. 틀이 바뀌면 이 값도 바뀌므로 옛 파드와 새 파드를 따로 세게 된다.

### 가용 영역까지

클라우드에서는 한 가지를 더 본다. 클라우드는 한 지역 안에서도 건물과 전기를 나눠 쓰지 않는 데이터센터 묶음을 여럿 두는데, 그 하나를 가용 영역(availability zone)이라고 한다. 노드가 달라도 영역이 같으면 정전 한 번에 함께 멈춘다.

![노드만 보고 펴서 한 가용 영역에 몰린 배치와, 영역마다 나눠 편 배치에서 영역 하나가 멈춘 모습](/images/study-kubernetes/27-zones-light.png)
![노드만 보고 펴서 한 가용 영역에 몰린 배치와, 영역마다 나눠 편 배치에서 영역 하나가 멈춘 모습](/images/study-kubernetes/27-zones-dark.png)

왼쪽도 노드로만 보면 고르다. 영역까지 보게 하려면 `topologyKey`를 `topology.kubernetes.io/zone`으로 바꾼다. 클라우드의 노드에는 이 라벨이 [저절로 붙는다](https://kubernetes.io/docs/reference/labels-annotations-taints/#topologykubernetesiozone). 노트북의 노드에는 없으니 흉내로 붙여 본다.

```bash
kubectl delete deployment farm-api
kubectl label node saessak-worker topology.kubernetes.io/zone=a
kubectl label node saessak-worker2 topology.kubernetes.io/zone=b
kubectl apply -f farm-api.yaml          # topologyKey를 바꾼 파일
kubectl rollout status deployment/farm-api
kubectl get pods -o wide
```

```text
…
deployment "farm-api" successfully rolled out

NAME                        READY   STATUS    …   AGE   IP             NODE              …
farm-api-7fb7d799b8-pcgc6   1/1     Running   …   1s    10.244.1.150   saessak-worker2   …
farm-api-7fb7d799b8-sqddd   1/1     Running   …   1s    10.244.1.149   saessak-worker2   …
farm-api-7fb7d799b8-zf7j6   1/1     Running   …   1s    10.244.2.113   saessak-worker    …
```

영역 a에 하나, b에 둘이다. 이때는 라벨을 먼저 붙이고 파드를 띄우는 순서를 지킨다. 이 규칙은 라벨이 없는 노드를 아예 후보에서 뺀다. 라벨을 붙이기 전에 띄웠더니 셋 다 `Pending`이고 까닭에 `(missing required label)`이 덧붙었다. 그 상태에서 `saessak-worker`에만 먼저 라벨을 붙이자 이번에는 셋이 모두 그 노드로 갔다. 영역이 하나뿐이면 견줄 상대가 없어 차이가 늘 0이다. 직접 세운 클러스터에서 노드 몇 대만 라벨을 빠뜨려도 같은 일이 생긴다.

운영에서는 두 규칙을 함께 적는다. 목록이므로 `-`로 시작하는 묶음을 하나 더 쓰면 되고, 둘 다 맞는 노드에만 놓인다.

### 꼭, 아니면 되도록

`whenUnsatisfiable`에 `ScheduleAnyway`를 적으면 못 지킬 때도 놓는다. 기울기를 줄이는 노드에 점수를 더 줄 뿐이다. 멈추는 것보다 기운 채로라도 떠 있는 편이 나은 앱이라면 이쪽이 맞다. farm-api처럼 복제본이 몇 안 되는 앱은 영역에는 `DoNotSchedule`, 노드에는 `ScheduleAnyway`로 시작해 보는 것도 방법이다.

아무 규칙도 적지 않은 파드에는 스케줄러가 [기본 규칙](https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/#internal-default-constraints)을 쓴다. 노드는 차이 3, 영역은 차이 5이고 둘 다 `ScheduleAnyway`다. `ScheduleAnyway`에서는 이 숫자가 막는 선이 아니어서, 차이가 그 안에 있어도 [덜 몰린 노드가 점수를 더 받는다](https://github.com/kubernetes/kubernetes/blob/v1.37.0/pkg/scheduler/framework/plugins/podtopologyspread/scoring.go). 12장부터 farm-api가 두 노드에 나뉘어 뜬 데에는 이 규칙의 몫이 있었다. 직접 적으면 기본 규칙은 쓰이지 않는다.

고르게 펴는 것도 놓을 때 한 번 하는 일이다. 복제본을 줄이거나 노드를 늘려서 기울어져도 떠 있는 파드를 옮기지는 않는다. 26장의 5절과 같은 까닭이고, 고치는 법도 같다.

두 장에 걸쳐 자리를 정하는 장치를 여럿 보았다. 무엇을 바라는지에 따라 고르면 된다.

| 바라는 것 | 쓰는 것 | 적는 곳 |
|---|---|---|
| 정해진 노드로 보내기 | nodeSelector, 노드 어피니티 | 파드 |
| 노드에 남이 못 오게 하기 | 테인트와 톨러레이션 | 노드와 파드 |
| 다른 파드 곁에 두거나 피하기 | 파드 어피니티, 파드 안티어피니티 | 파드 |
| 노드와 영역에 고르게 나누기 | 토폴로지 분산 제약 | 파드 |

많이 적을수록 갈 수 있는 노드가 줄어 `Pending`이 되기 쉽다. 꼭 필요한 것만 단단하게 적고 나머지는 되도록으로 둔다.

이제 연습한 것을 되돌린다. 노드의 라벨을 떼고, `farm-api.yaml`에서 `topologySpreadConstraints`를 지워 새로 넣는다. 규칙을 남겨 두면 파드의 틀이 달라져, 다음 장부터 나오는 파드 이름의 가운데 글자가 화면과 맞지 않는다.

```bash
kubectl label node saessak-worker saessak-worker2 topology.kubernetes.io/zone-
kubectl delete deployment farm-api
kubectl apply -f farm-api.yaml
kubectl describe nodes | grep Taints
```

마지막 명령에서 워커 둘이 `<none>`이면 노드도 처음 모습이다.

::: tip 핵심 정리
- 테인트는 노드가 파드를 거절하는 표시이고, 톨러레이션은 들어가도 된다는 허락이다. 그 노드로 보내는 일은 라벨과 nodeSelector가 맡는다.
- `NoSchedule`은 새 파드만 막고, `PreferNoSchedule`은 되도록 피하게 하고, `NoExecute`는 떠 있는 파드까지 내보낸다.
- 노드가 죽으면 50초 뒤에 테인트가 붙고, 파드마다 들어 있는 300초의 톨러레이션이 끝나야 옮겨진다. `tolerationSeconds`로 앱마다 줄이거나 늘린다.
- 토폴로지 분산 제약은 묶음마다 파드를 세어 차이를 `maxSkew` 안에 둔다. `nodeTaintsPolicy: Honor`가 없으면 갈 수 없는 노드까지 0으로 센다.
- 노드만 보고 펴면 한 가용 영역에 몰릴 수 있다. 영역으로 펴려면 모든 노드에 영역 라벨이 있어야 한다.
:::

## 문제로 확인하기

::: quiz 확인
노드 `gpu-1`에 테인트 `hardware=gpu:NoSchedule`을 붙이고, 사진을 분석하는 파드에 아래 조각을 적었다. 노드의 라벨은 건드리지 않았다. 바르게 말한 것은?

```yaml
      tolerations:
        - key: hardware
          operator: Equal
          value: gpu
          effect: NoSchedule
```

1. 이 파드는 `gpu-1`에만 놓인다
2. 테인트를 붙이기 전부터 `gpu-1`에 떠 있던 다른 앱은 곧 쫓겨난다
3. 이 파드는 `gpu-1`에도 놓일 수 있고 다른 노드에도 놓일 수 있다
4. 라벨이 없으므로 이 파드는 `Pending`에 머문다

답: 3

톨러레이션은 거절당하지 않게 해 줄 뿐이다. `gpu-1`이 후보에 더해졌을 뿐 다른 노드가 후보에서 빠진 것이 아니다. 그 노드에만 두려면 노드에 라벨을 붙이고 `nodeSelector`를 함께 적는다.

떠 있던 앱을 내보내는 효과는 `NoExecute`다. `NoSchedule`은 새로 오는 파드만 막는다.
:::

::: quiz 확인
어떤 앱의 파드에 `node.kubernetes.io/unreachable`을 `tolerationSeconds: 60`으로 견디게 적어 두었다. 컨트롤 플레인의 설정은 기본값이다. 노드의 전원이 나간 때부터 이 파드가 지워지기까지 대략 몇 초가 걸리는가?

답: 110 | 110초

소식이 50초 동안 끊겨야 노드에 테인트가 붙고, 그때부터 60초를 센다. 60초라고 답했다면 테인트가 붙기까지의 시간을 빠뜨린 것이다.

기본값 300초를 그대로 두었다면 350초다.
:::

::: quiz 확인
컨트롤 플레인 하나와 워커 셋으로 된 클러스터가 있다. 복제본 넷짜리 앱에 `topologyKey: kubernetes.io/hostname`, `maxSkew: 1`, `whenUnsatisfiable: DoNotSchedule`만 적어 새로 띄웠다. 앱에 톨러레이션은 없다. 어떻게 되는가?

1. 워커 셋에 하나씩 뜨고 넷째는 `Pending`이다
2. 워커 셋에 2, 1, 1로 넷이 모두 뜬다
3. 컨트롤 플레인까지 네 노드에 하나씩 뜬다
4. 넷이 모두 `Pending`이다

답: 1

셋까지는 1, 1, 1에 컨트롤 플레인의 0을 견주어도 차이가 1이라 놓인다. 넷째를 어느 워커에 놓든 2가 되고, 0과의 차이가 2라서 막힌다.

2번처럼 되게 하려면 `nodeTaintsPolicy: Honor`를 더한다. 그러면 컨트롤 플레인을 빼고 세므로 2와 1의 차이만 본다.
:::

## 다음 챕터

[자리가 모자랄 때: 우선순위와 쫓아내기](/study/kubernetes/28-priority-eviction)에서는 자리가 정말 없을 때 누가 양보하는지를 본다. 급한 파드가 덜 급한 파드를 밀어내고, 힘든 노드가 파드를 내보내고, 사람이 노드를 비우는 세 장면을 차례로 겪는다.
