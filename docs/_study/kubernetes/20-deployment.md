---
title: "디플로이먼트: 멈추지 않고 판 바꾸기"
description: "판마다 레플리카셋이 하나씩 생겨 한쪽은 늘고 한쪽은 주는 롤아웃을 출력으로 따라간다. 몇 개씩 바꿀지 셈하고, 멈춘 배포를 그 자리에서 알아채고, 되돌리고, 새 판을 일부에게만 먼저 내보낸다."
date: 2026-12-24
tags: [쿠버네티스, 디플로이먼트, 레플리카셋, 롤아웃, 카나리]
prev: /study/kubernetes/19-probes
next: /study/kubernetes/21-configmap-secret
---

# 디플로이먼트: 멈추지 않고 판 바꾸기

## 면접 질문

::: details Q1. (기본) 디플로이먼트와 레플리카셋은 어떻게 다른가?
레플리카셋은 파드의 수를 지키고, 디플로이먼트는 판을 바꾼다. 레플리카셋의 틀을 고쳐도 떠 있는 파드는 그대로이고, 다음에 만드는 파드부터 새 틀로 나온다. 디플로이먼트는 틀이 바뀌면 새 레플리카셋을 하나 더 만들어 조금씩 늘리고, 옛 레플리카셋은 그만큼 줄인다. 수가 0이 된 옛 레플리카셋도 지우지 않고 남겨 두므로, 되돌리기는 그것을 다시 늘리는 일이 된다.
:::

::: details Q2. (기본) `maxSurge`와 `maxUnavailable`은 무엇을 정하는가?
판을 바꾸는 동안 파드 수가 적어 둔 수에서 얼마나 벗어나도 되는지를 정한다. `maxSurge`는 위로 몇 개까지 더 띄울지, `maxUnavailable`은 아래로 몇 개까지 모자라도 될지다. 둘 다 기본값이 25%이고, 앞의 것은 올림하고 뒤의 것은 내림한다. 복제본이 셋이면 1과 0이 되어, 늘 셋이 요청을 받으면서 넷까지 뜬다. 둘 다 0으로 적으면 한 걸음도 뗄 수 없으므로 API 서버가 받지 않는다.
:::

::: details Q3. (기본) 배포가 멈춘 것을 어떻게 알아채는가?
`kubectl apply`는 적었다는 답만 하므로 그 뒤에 `kubectl rollout status`를 친다. `progressDeadlineSeconds`(기본 600초) 동안 한 걸음도 나아가지 못하면 디플로이먼트의 `Progressing` 조건이 `False`가 되고, 이 명령은 종료 코드 1로 끝난다. 배포 스크립트가 그 코드를 보고 멈추게 하면 사람이 지켜보지 않아도 된다. 쿠버네티스는 멈췄다고 표시만 할 뿐 앞의 판으로 되돌리지는 않는다.
:::

::: details Q4. (심화) `kubectl rollout undo`로 되돌렸는데 앱이 예전처럼 돌지 않는다. 무엇을 의심하는가?
되돌아가는 것은 파드의 틀뿐이라는 점부터 본다. 틀 밖에 있는 컨피그맵의 값, 데이터베이스의 테이블, 서비스, 복제본 수는 그대로다. 새 판이 테이블을 고쳐 놓았다면 옛 판이 그 테이블을 읽지 못할 수 있다. 어느 리비전으로 갔는지도 확인한다. `undo`는 마지막으로 멀쩡했던 판이 아니라 바로 앞의 리비전으로 가므로, 그것도 잘못된 판이었을 수 있다.
:::

::: details Q5. (심화) 롤링 업데이트 말고 다른 방식은 언제 고르는가?
두 판이 함께 떠 있으면 안 되는 앱은 `Recreate`로 모두 내린 뒤 새로 띄운다. 그동안은 멈춘다. 새 판을 손님의 일부에게만 먼저 내보내고 싶으면 카나리를, 한 번에 바꾸고 한 번에 되돌리고 싶으면 블루그린을 쓴다. 디플로이먼트에는 뒤의 둘이 없어서 디플로이먼트 둘과 서비스의 셀렉터로 직접 꾸미거나 Argo Rollouts 같은 도구를 쓴다. 롤링, 카나리, 블루그린은 모두 두 판이 한동안 함께 떠 있으므로, 새 판이 바꾼 데이터를 옛 판도 읽을 수 있어야 한다.
:::

::: info 학습 목표
- 판을 바꾸는 동안 두 레플리카셋의 수가 어떻게 엇갈려 바뀌는지 출력을 보고 설명할 수 있다.
- 복제본 수와 `maxSurge`, `maxUnavailable`로 롤아웃하는 동안의 최소와 최대 파드 수를 계산할 수 있다.
- 멈춘 배포를 종료 코드로 알아채고, 파드의 이벤트에서 까닭을 찾을 수 있다.
- 리비전 기록을 읽어 원하는 판으로 되돌리고, 함께 되돌아오지 않는 것을 구분할 수 있다.
- 두 판이 함께 떠도 되는지, 남는 자리가 있는지를 따져 배포 방식을 고를 수 있다.
:::

::: tip 시작하기 전에
[19장](/study/kubernetes/19-probes)까지 쓰던 클러스터와 `farm-api.yaml`을 이어 쓴다. 파일의 컨테이너에는 18장의 `preStop`과 19장의 `readinessProbe`가 들어 있다.
:::

금요일 저녁, 개발자가 farm-api의 설정을 조금 고쳐 올리고 퇴근했다. `kubectl apply`는 여느 때처럼 `configured`라고 답했다. 월요일 아침에 소라가 파드 목록을 열어 보니 옛 파드 셋이 그대로 돌고 있고, 새 파드 하나가 `0/1`인 채로 사흘째 서 있다.

잘못된 것을 올렸는데도 손님은 아무 일도 겪지 않았다. 그것은 다행이지만, 새 설정이 사흘 동안 한 번도 쓰이지 않았다는 것을 아무도 몰랐다. 옛 파드는 왜 하나도 줄지 않았을까. 새 파드는 왜 셋이 아니라 하나만 생겼을까. 금요일 저녁에 바로 알아챌 길은 없었을까. 12장에서 지나가듯 본 롤아웃을 이번에는 한 걸음씩 따라가 본다.

## 1. 판마다 레플리카셋이 하나

16장에서 디플로이먼트 컨트롤러는 레플리카셋을 맞추고, 레플리카셋 컨트롤러는 파드의 수를 맞춘다고 했다. 파드를 만들고 지우는 것이 레플리카셋이라면 판을 바꾸는 일도 거기에 맡기면 될 것 같다. 왜 한 층이 더 있는지 보려고, 이번에는 디플로이먼트 없이 레플리카셋만 만들어 본다.

```yaml
# farm-rs.yaml
apiVersion: apps/v1
kind: ReplicaSet          # 디플로이먼트가 아니다
metadata:
  name: farm-rs
spec:
  replicas: 2
  selector:
    matchLabels:
      app: farm-rs        # 서비스가 고르지 않게 라벨을 따로 붙였다
  template:
    metadata:
      labels:
        app: farm-rs
    spec:
      containers:
        - name: api
          image: farm-api:1.0
```

칸은 12장의 디플로이먼트와 똑같고 `kind`만 다르다. 이것을 넣어 파드 둘을 띄운 다음, 파일의 이미지를 `farm-api:2.0`으로 고쳐 다시 넣는다. 그리고 파드마다 어느 이미지로 떠 있는지 본다.

```bash
kubectl apply -f farm-rs.yaml
kubectl get pods -l app=farm-rs -o custom-columns='NAME:.metadata.name,IMAGE:.spec.containers[0].image'
```

```text
replicaset.apps/farm-rs configured

NAME            IMAGE
farm-rs-hzcw4   farm-api:1.0
farm-rs-p5g9p   farm-api:1.0
```

`configured`라고 했는데 둘 다 아직 1.0이다. 기다려도 바뀌지 않는다. 하나를 지우면 그제야 달라진다.

```bash
kubectl delete pod farm-rs-hzcw4
kubectl get pods -l app=farm-rs -o custom-columns='NAME:.metadata.name,IMAGE:.spec.containers[0].image'
```

```text
pod "farm-rs-hzcw4" deleted from farm namespace

NAME            IMAGE
farm-rs-p5g9p   farm-api:1.0
farm-rs-w8cgc   farm-api:2.0
```

새로 채운 `w8cgc`만 2.0이다. 레플리카셋은 둘이 떠 있는지만 센다. 틀은 새 파드를 찍을 때 들여다볼 뿐이고, 떠 있는 파드가 지금의 틀에서 나왔는지는 따지지 않는다. 이대로라면 옛 파드를 하나씩 지우는 것도, 새 파드가 제대로 떴는지 살피는 것도, 잘못됐을 때 옛 틀을 찾아 되돌리는 것도 사람이 해야 한다.

그 일을 맡는 층이 디플로이먼트다. 디플로이먼트는 레플리카셋의 틀을 고치지 않는다. 틀이 바뀌면 새 틀로 레플리카셋을 하나 더 만들고, 새것의 수를 늘리면서 옛것의 수를 줄인다. 두 레플리카셋은 여전히 저마다 적힌 수를 지키기만 하면 된다. 그래서 레플리카셋을 손으로 적을 일은 거의 없다. 다 보았으면 `kubectl delete -f farm-rs.yaml`로 치운다.

## 2. 조금씩 바꾸기

늘리고 줄이는 모습을 처음부터 보려고 farm-api를 새로 올린다. `farm-api.yaml`의 이미지를 `farm-api:1.0`으로 고쳐 두고, 디플로이먼트를 지웠다가 다시 넣는다.

```bash
kubectl delete deployment farm-api
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl get replicaset
```

```text
…
deployment "farm-api" successfully rolled out

NAME                 DESIRED   CURRENT   READY   AGE
farm-api-786594486   3         3         3       2s
```

12장에서 1.0의 레플리카셋은 가운데 글자가 `6c89bddd55`였다. 이름은 틀에서 셈해 내는데, 그사이 틀에 프로브와 `preStop`이 들어갔으니 다른 이름이 나왔다. 이제 이미지를 `farm-api:2.0`으로 고쳐 넣고, 끝난 뒤에 디플로이먼트가 남긴 이벤트를 읽는다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl describe deployment farm-api
```

```text
…
RollingUpdateStrategy:  25% max unavailable, 25% max surge
…
Events:
  Type    Reason             Age   From                   Message
  ----    ------             ----  ----                   -------
  …
  Normal  ScalingReplicaSet  11s   deployment-controller  Scaled up replica set farm-api-5c545fd8d5 from 0 to 1
  Normal  ScalingReplicaSet  6s    deployment-controller  Scaled down replica set farm-api-786594486 from 3 to 2
  Normal  ScalingReplicaSet  6s    deployment-controller  Scaled up replica set farm-api-5c545fd8d5 from 1 to 2
  Normal  ScalingReplicaSet  5s    deployment-controller  Scaled down replica set farm-api-786594486 from 2 to 1
  Normal  ScalingReplicaSet  5s    deployment-controller  Scaled up replica set farm-api-5c545fd8d5 from 2 to 3
  Normal  ScalingReplicaSet  1s    deployment-controller  Scaled down replica set farm-api-786594486 from 1 to 0
```

레플리카셋 둘의 숫자가 엇갈려 바뀐다. 2.0의 `5c545fd8d5`를 0에서 1로 늘린 다음에는 5초 동안 아무 일도 없다. 새 파드가 떠서 준비될 때까지 기다린 시간이다. 준비된 것을 보고서야 1.0의 `786594486`을 셋에서 둘로 줄이고, 곧바로 새것을 하나 더 늘린다. 이 걸음을 세 번 되풀이하면 끝난다.

![1.0 파드가 셋에서 0으로 줄고 2.0 파드가 0에서 셋으로 느는 동안 준비된 파드가 늘 셋인 다섯 장면](/images/study-kubernetes/20-rollout-steps-light.png)
![1.0 파드가 셋에서 0으로 줄고 2.0 파드가 0에서 셋으로 느는 동안 준비된 파드가 늘 셋인 다섯 장면](/images/study-kubernetes/20-rollout-steps-dark.png)

점선으로 그린 것이 아직 준비되지 않은 새 파드다. 어느 장면을 보아도 준비된 파드는 셋이다. 손님이 보기에는 답하는 파드가 줄어든 적이 없다.

롤아웃이 도는 동안에는 두 판의 파드가 모두 `app: farm-api` 라벨을 달고 있다. 덕분에 서비스는 두 판에 고루 요청을 넘기는데, 레플리카셋끼리는 서로의 파드를 제 것으로 세지 않을까. 디플로이먼트가 레플리카셋을 만들 때 셀렉터와 파드에 `pod-template-hash`라는 라벨을 하나 더 붙여 둔다. 값은 이름의 가운데 글자와 같다. 틀이 다르면 값도 달라서 두 레플리카셋은 저마다 제 파드만 센다.

### 몇 개까지 벗어나도 되나

왜 하필 하나씩이었을까. 답은 `describe`에 찍힌 `RollingUpdateStrategy`에 있다. 판을 바꾸는 동안에는 파드 수가 적어 둔 수에서 조금 벗어날 수밖에 없는데, 얼마나 벗어나도 되는지를 두 칸이 정한다. `maxSurge`는 위로 몇 개까지 더 띄워도 되는지, `maxUnavailable`은 아래로 몇 개까지 모자라도 되는지다. 둘 다 적지 않으면 25%다.

셋의 25%는 0.75개다. 딱 떨어지지 않으면 `maxSurge`는 올리고 `maxUnavailable`은 [내린다](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#max-unavailable). 그래서 셋일 때는 1과 0이 되어, 넷까지 띄울 수 있고 셋 아래로는 내려가지 못한다. 옛것을 먼저 줄일 수 없으니 새것을 하나 띄우는 것부터 시작했고, 넷이 차면 더 띄울 수 없으니 준비되기를 기다렸다. 복제본 수가 달라지면 기본값의 뜻도 달라진다.

| 복제본 | `maxSurge` | `maxUnavailable` | 롤아웃 중의 파드 |
|---:|---:|---:|---|
| 1 | 1 | 0 | 1~2 |
| 2 | 1 | 0 | 2~3 |
| 3 | 1 | 0 | 3~4 |
| 4 | 1 | 1 | 3~5 |
| 10 | 3 | 2 | 8~13 |

넷부터는 하나가 모자라도 되는 것으로 친다. 열이면 여덟이 열의 몫을 떠안는 순간이 있다. 모종 철 아침처럼 하나도 아쉬운 때에 배포해야 한다면 `maxUnavailable`을 0으로 적어 둔다.

```yaml
spec:
  replicas: 10
  strategy:
    rollingUpdate:
      maxSurge: 3           # 열셋까지 띄운다
      maxUnavailable: 0     # 열 아래로는 내려가지 않는다
```

백분율 대신 개수로 적어도 된다. 이렇게 적으면 마음은 놓이지만 노드에 파드 셋이 더 들어갈 자리가 있어야 한다. 자리가 빠듯한 클러스터라면 거꾸로 `maxSurge: 0`, `maxUnavailable: 1`로 적는다. 옛것을 먼저 하나 내리고 그 자리에 새것을 띄우므로 파드가 늘지 않는 대신, 바꾸는 내내 하나가 모자란다. 복제본이 셋일 때 두 칸을 세 가지로 적어 보면 벗어나도 되는 범위가 갈린다.

![세 가지 설정에서 준비된 파드와 떠 있는 파드의 수가 셋을 기준으로 위아래로 움직이는 범위](/images/study-kubernetes/20-surge-range-light.png)
![세 가지 설정에서 준비된 파드와 떠 있는 파드의 수가 셋을 기준으로 위아래로 움직이는 범위](/images/study-kubernetes/20-surge-range-dark.png)

둘 다 1로 적은 가운데 줄은 첫 순간부터 다르다. 이렇게 적고 판을 바꿔 보니 새것을 하나 늘린 그 초에 옛것도 하나 줄였다. 하나쯤 모자라도 된다고 적어 두었으니 새 파드가 준비되기를 기다릴 까닭이 없다. 가장 빠르지만 요청을 받는 파드가 둘까지 줄어든다. 둘 다 0으로 적으면 늘릴 수도 줄일 수도 없어서, API 서버가 `may not be 0 when maxSurge is 0`이라며 받지 않는다.

### 넷까지라더니 여섯이 보일 때

롤아웃 도중에 파드 목록을 보면 셈이 맞지 않아 보인다. 방금 2.0으로 바꾸던 7초째의 모습이다.

```bash
kubectl get pods -l app=farm-api
```

```text
NAME                        READY   STATUS              RESTARTS   AGE
farm-api-5c545fd8d5-2dbm7   1/1     Running             0          7s
farm-api-5c545fd8d5-94xc5   1/1     Running             0          2s
farm-api-5c545fd8d5-wtf8q   0/1     ContainerCreating   0          1s
farm-api-786594486-b2bzl    1/1     Terminating         0          17s
farm-api-786594486-tx728    1/1     Terminating         0          17s
farm-api-786594486-vfqm9    1/1     Running             0          17s
```

최대 넷이라더니 여섯이다. 끝나는 중인 파드(`Terminating`)는 [세지 않기](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/) 때문이다. 둘을 빼면 넷이 맞다. farm-api는 18장에서 넣은 `preStop`으로 5초를 더 버티다 끝나므로 이런 파드가 겹쳐 보인다. 끝내는 데 1분이 걸리는 앱이라면 그 파드들이 1분 동안 메모리를 차지한다. 노드의 자리를 셈할 때는 이것까지 넣어 넉넉히 본다.

새 파드를 언제부터 준비된 것으로 셀지는 프로브가 정한다. readiness 프로브가 없으면 컨테이너가 뜨자마자 준비된 것으로 치므로, 답도 못 하는 새 파드를 믿고 옛 파드를 줄여 나간다. 뜬 지 몇 초 만에 죽는 판까지 걸러 내고 싶으면 `minReadySeconds`를 적는다. 준비된 뒤로 그 시간을 무사히 넘긴 새 파드만 세어 옛 파드를 줄인다. 기본은 0초다.

::: info 로드밸런서가 앞에 있다면
클라우드의 로드밸런서가 파드로 바로 요청을 보내는 구성에서는, 파드가 끝나는 것을 로드밸런서가 늦게 알아채 요청이 끊길 수 있다. 그 간격을 `preStop`의 시간으로 메운 기록이 [쿠버네티스 무중단 RollingUpdate](/posts/infra/2025-09-22-rollingupdate)에 있다.
:::

## 3. 잘못된 판을 올리면

이제 금요일 저녁으로 가 보자. 개발자는 앱이 듣는 포트를 8080에서 8000으로 옮기려고 `farm-api.yaml`에 환경 변수를 하나 더했다. `PORT`는 farm-api가 뜰 때 읽는 값이다. 기다리는 시간을 줄이려고 연습에서는 `progressDeadlineSeconds`도 함께 적는다.

```yaml
spec:
  replicas: 3
  progressDeadlineSeconds: 30     # 30초 동안 나아가지 못하면 멈춘 것으로 본다
  # …
      containers:
        - name: api
          image: farm-api:2.0
          env:
            - name: PORT
              value: "8000"
          # …
```

readiness 프로브의 포트는 8080 그대로다. 개발자가 빠뜨린 것이 이것이다. 파일을 넣고 끝날 때까지 기다려 본다. `$?`는 바로 앞 명령의 종료 코드다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
echo $?
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

Waiting for deployment "farm-api" rollout to finish: 1 out of 3 new replicas have been updated...
error: deployment "farm-api" exceeded its progress deadline

1
```

`apply`는 이번에도 아무 말이 없었지만 `rollout status`는 30초 뒤에 오류로 끝났다. 금요일에 이 한 줄을 더 쳤다면 퇴근하기 전에 알았을 것이다. 지금 모습을 보자.

```bash
kubectl get deployment farm-api
kubectl get pods -l app=farm-api
```

```text
NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     1            3           64s

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-5c545fd8d5-2dbm7   1/1     Running   0          53s
farm-api-5c545fd8d5-94xc5   1/1     Running   0          48s
farm-api-5c545fd8d5-wtf8q   1/1     Running   0          47s
farm-api-6688cbdb98-cwdq5   0/1     Running   0          31s
```

월요일 아침에 소라가 본 그 모습이다. 2절의 셈을 대 보면 왜 여기서 멈췄는지 나온다. 새 파드가 준비되지 않았으니 옛 파드를 줄이면 셋 아래로 내려간다. 옛 파드가 셋 다 남아 있으니 새 파드를 더 띄우면 넷을 넘는다. 줄일 수도 늘릴 수도 없어 그대로 서 있다. 손님을 지킨 것도, 새 판을 막은 것도 같은 두 숫자다.

`READY`의 `3/3`에 속기 쉽다. 이 칸은 옛 파드까지 센다. 새 판으로 바뀐 것이 몇인지는 `UP-TO-DATE`에 있고, 여기에는 1이라고 적혀 있다.

### 까닭 찾기

준비되지 않은 파드 하나를 열어 보면 까닭이 나온다. 파드 이름은 자기 화면의 것을 넣는다.

```bash
kubectl describe pod farm-api-6688cbdb98-cwdq5
```

```text
…
Events:
  Type     Reason     Age                From     Message
  ----     ------     ----               ----     -------
  …
  Warning  Unhealthy  1s (x11 over 29s)  kubelet  … Readiness probe failed: Get "http://10.244.2.50:8080/readyz": dial tcp 10.244.2.50:8080: connect: connection refused
```

앱은 8000번에서 듣는데 프로브는 8080번을 두드리고 있다. 프로브와 서비스의 `targetPort`까지 함께 8000으로 고쳐야 할 일이었다.

### 멈춤을 알리는 시계

30초는 어디서부터 센 것일까. 배포를 시작한 때가 아니라 마지막으로 나아간 때부터다. 새 파드가 하나 준비될 때마다 시계는 처음으로 돌아간다. 파드 백 개를 바꾸느라 한 시간이 걸려도, 꾸준히 나아가는 동안에는 멈춘 것으로 치지 않는다. 기본값은 [600초](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#progress-deadline-seconds)다. 앱 하나가 떠서 준비되는 데 걸리는 시간보다 넉넉하게 잡되, 배포한 사람이 자리를 뜨기 전에 알 수 있을 만큼은 짧게 줄인다.

시간이 다 되면 디플로이먼트에는 이렇게 적힌다.

```bash
kubectl describe deployment farm-api
```

```text
…
Conditions:
  Type           Status  Reason
  ----           ------  ------
  Available      True    MinimumReplicasAvailable
  Progressing    False   ProgressDeadlineExceeded
…
```

요청을 받을 파드는 충분한데(`Available`) 롤아웃은 나아가지 못한다(`Progressing`). 쿠버네티스가 하는 일은 여기까지다. 표시만 남기고, 되돌리지도 않고 포기하지도 않는다. 지금이라도 까닭이 풀리면 롤아웃은 이어진다.

그러니 이 표시를 읽고 움직이는 것은 배포하는 쪽의 몫이다. 배포 스크립트라면 `apply` 다음에 `rollout status`를 두고, 종료 코드가 0이 아니면 거기서 실패로 끝낸다. 사람이 배포할 때도 순서는 같다.

## 4. 되돌리기

까닭을 고치는 데 시간이 걸린다면 앞의 판으로 돌려놓는 것이 먼저다. 디플로이먼트가 지금까지 거쳐 온 틀은 번호가 붙어 남아 있다. 이 번호를 **리비전**(revision)이라고 한다.

```bash
kubectl rollout history deployment/farm-api
kubectl rollout undo deployment/farm-api
kubectl rollout history deployment/farm-api
```

```text
deployment.apps/farm-api
REVISION  CHANGE-CAUSE
1         <none>
2         <none>
3         <none>

Warning: … Consider using 'kubectl apply' with your previous configuration file instead.
deployment.apps/farm-api rolled back

deployment.apps/farm-api
REVISION  CHANGE-CAUSE
1         <none>
3         <none>
4         <none>
```

1이 1.0, 2가 2.0, 3이 방금 멈춘 설정이다. 그런데 되돌리고 나니 2가 없어지고 4가 생겼다. 리비전이 어디에 남아 있는지 보면 까닭을 알 수 있다.

```bash
kubectl get replicaset -o custom-columns='NAME:.metadata.name,REVISION:.metadata.annotations.deployment\.kubernetes\.io/revision,DESIRED:.spec.replicas'
```

```text
NAME                  REVISION   DESIRED
farm-api-5c545fd8d5   4          3
farm-api-6688cbdb98   3          0
farm-api-786594486    1          0
```

리비전은 따로 적어 둔 기록이 아니라 레플리카셋 그 자체다. 판을 바꿀 때 옛 레플리카셋을 지우지 않고 수만 0으로 줄여 남겨 둔 까닭이 여기에 있다. 되돌리기는 새로 무엇을 만드는 일이 아니라, 남아 있던 레플리카셋을 다시 늘리는 일이다. 2번이던 `5c545fd8d5`를 다시 쓰면서 번호만 가장 새것인 4로 바꿔 달았다.

![되돌리기 전 2번이던 2.0의 레플리카셋이 되돌린 뒤 4번이 되고, 1번과 3번은 그대로 남은 모습](/images/study-kubernetes/20-revisions-light.png)
![되돌리기 전 2번이던 2.0의 레플리카셋이 되돌린 뒤 4번이 되고, 1번과 3번은 그대로 남은 모습](/images/study-kubernetes/20-revisions-dark.png)

번호를 바꿔 다는 것을 모르면 `undo`를 두 번 칠 때 당한다. 1.0까지 가려고 한 번 더 쳤더니 멈췄던 설정이 다시 올라왔다. `undo`는 언제나 바로 앞의 리비전으로 가는데, 되돌린 다음의 바로 앞은 방금 버린 3번이기 때문이다. 더 앞으로 가려면 번호를 적는다. `kubectl rollout undo deployment/farm-api --to-revision=1`처럼 쓰고, 그 번호에 무엇이 들었는지는 `kubectl rollout history deployment/farm-api --revision=1`로 먼저 확인한다.

남겨 두는 옛 레플리카셋은 [열 개](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#revision-history-limit)까지다. `revisionHistoryLimit`으로 바꿀 수 있고, 0으로 적으면 되돌아갈 곳도 없어진다. 어느 번호가 무엇이었는지 기억하기 어려우면 `metadata.annotations`에 `kubernetes.io/change-cause`를 적는다. 이미지와 함께 파일에서 고쳐 넣으면 `<none>` 자리에 그 글이 나온다. 매니페스트를 Git에 두고 있다면 커밋 메시지가 같은 일을 한다.

### 되돌아오지 않는 것

`undo`가 되돌리는 것은 파드의 틀(`spec.template`)뿐이다. 틀 바깥은 그대로 남으므로 되돌린 뒤에 따로 챙긴다.

- 파일: 12장에서 보았듯 `farm-api.yaml`에는 아직 잘못된 설정이 적혀 있다. 그대로 두면 다음 `apply`가 다시 올린다.
- 복제본 수와 서비스: 틀에 든 것이 아니라 함께 고쳤어도 돌아오지 않는다.
- 컨피그맵의 값: 틀에는 이름만 적혀 있다. 같은 이름으로 값을 고쳤다면, 되돌린 틀로 새로 뜬 파드도 고친 값을 읽는다([21장](/study/kubernetes/21-configmap-secret)).
- 데이터베이스: 2.0이 테이블의 열을 지웠다면 1.0으로 돌아가도 그 열은 없다.

마지막 것이 가장 아프다. 판을 바꾸는 몇 초 동안에도 두 판은 같은 데이터베이스를 함께 쓴다. 그래서 테이블을 바꿀 때는 옛 판이 읽어도 탈이 없게 나눠서 바꾼다. 열을 지우고 싶으면 먼저 그 열을 쓰지 않는 판을 올리고, 되돌아갈 일이 없어진 다음에 지운다.

파일을 되돌리는 것으로 `undo`를 대신할 수도 있다. `farm-api.yaml`에서 `env`의 세 줄과 `progressDeadlineSeconds`를 지우고 다시 넣으면 같은 틀이 되므로 같은 레플리카셋이 선다. 클러스터와 파일이 어긋날 틈이 없으니 급하지 않으면 이쪽이 낫다. 지금 그렇게 고쳐 넣어 둔다.

## 5. 다른 방식들

조금씩 바꾸는 방식을 롤링 업데이트(rolling update)라고 한다. 디플로이먼트가 따로 말하지 않으면 쓰는 방식이고 대개는 이것으로 충분하다. 다만 이 방식에서는 두 판이 한동안 함께 떠서 답한다. 그것이 곤란한 앱도 있고, 거꾸로 그 시간을 일부러 늘려 새 판을 살펴보고 싶을 때도 있다.

### 모두 내리고 바꾸기

밭 기록을 파일 하나에 적는 앱이 있다고 하자. 이 파일은 한 번에 한 프로그램만 고칠 수 있어서, 옛 판과 새 판이 함께 떠서 고치면 기록이 깨진다. 이럴 때는 `strategy`에 `Recreate`를 적는다.

```yaml
spec:
  strategy:
    type: Recreate
```

옛 파드를 모두 끝낸 다음에 새 파드를 띄운다. 두 판이 겹치지 않는 대신 답할 파드가 하나도 없는 틈이 생긴다. farm-api에 걸고 요청을 이어서 보내 보니 5초 넘게 아무도 답하지 않았다. 뜨는 데 1분이 걸리는 앱이라면 틈도 그만큼 길어진다. 새 판이 뜨지 않는 날에는 이 틈이 끝나지 않는다. 롤링 업데이트에서는 옛 파드가 버텨 주었지만 여기에는 남은 파드가 없다.

### 일부에게 먼저

멀쩡히 떠서 준비까지 된 판이 엉뚱한 답을 할 때도 있다. 프로브는 이런 것을 모른다. 손님 가운데 일부만 새 판을 만나게 하고 지켜보다가 괜찮으면 모두 바꾸는 방식을 **카나리**(canary)라고 한다. 광부들이 갱도의 가스를 먼저 알아채려고 데리고 들어가던 새에서 온 말이다.

디플로이먼트에 카나리라는 칸은 없지만, 서비스가 라벨만 본다는 점을 쓰면 꾸밀 수 있다. 연습으로 `farm-api.yaml`을 이미지 1.0, 복제본 2로 고쳐 넣고, 2.0 하나를 맡을 디플로이먼트를 따로 만든다. `farm-api.yaml`의 디플로이먼트를 `farm-api-canary.yaml`로 베껴 표시한 줄만 고친다.

```yaml
# farm-api-canary.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-api-canary       # 이름이 다르다
spec:
  replicas: 1                 # 하나만
  selector:
    matchLabels:
      app: farm-api
      track: canary           # 라벨을 하나 더 보고 고른다
  template:
    metadata:
      labels:
        app: farm-api         # 서비스가 찾는 라벨
        track: canary
    spec:
      containers:
        - name: api
          image: farm-api:2.0
          # … readinessProbe와 lifecycle은 그대로
```

둘 다 넣고 파드를 본다. `-L track`은 그 라벨의 값을 열로 보여 달라는 말이다. 이어서 서비스를 300번 불러 어느 판이 답했는지 센다.

```bash
kubectl apply -f farm-api.yaml
kubectl apply -f farm-api-canary.yaml
kubectl rollout status deployment/farm-api-canary
kubectl get pods -l app=farm-api -L track
kubectl exec deployment/farm-api -- sh -c 'for i in $(seq 300); do wget -qO- http://farm-api; done' \
  | grep -o '"version": "[^"]*"' | sort | uniq -c
```

```text
…
NAME                               READY   STATUS    RESTARTS   AGE   TRACK
farm-api-786594486-fkwvf           1/1     Running   0          31s
farm-api-786594486-q52j2           1/1     Running   0          16s
farm-api-canary-86b89fcf4d-8gwv5   1/1     Running   0          9s    canary

 209 "version": "1.0"
  91 "version": "2.0"
```

셋 가운데 하나가 2.0이니 답도 셋에 하나꼴로 2.0이다. 이상하면 `kubectl delete deployment farm-api-canary` 한 줄로 거두고, 괜찮으면 `farm-api.yaml`을 2.0으로 올린 다음 카나리를 지운다. 비율은 파드 수로만 정해진다. 100번에 한 번만 보내려면 파드가 백 개 있어야 한다. 파드 수와 상관없이 비율을 적는 일은 [37장](/study/kubernetes/37-gateway-api)의 게이트웨이 API가 맡는다.

### 한 번에 바꿔 끼우기

새 판을 옛 판과 같은 수로 미리 다 띄워 두고, 서비스가 가리키는 쪽만 바꾸는 방식도 있다. 두 벌을 파랑과 초록으로 불러 **블루그린**(blue-green)이라고 한다. 디플로이먼트 둘에 `track: blue`와 `track: green`을 붙이고, 서비스의 셀렉터를 이렇게 적는다.

```yaml
  selector:
    app: farm-api
    track: blue             # green으로 고쳐 넣으면 한 번에 넘어간다
```

요청을 500번 이어서 보내면서 바꿔 보았더니 실패는 없었고, 1.0이 답하다가 어느 순간부터 모두 2.0이 답했다. 되돌릴 때도 한 단어를 되돌리면 된다. 대신 두 벌이 함께 떠 있는 동안 자리가 두 배로 든다.

![롤링 업데이트, Recreate, 카나리, 블루그린에서 옛 판과 새 판이 떠 있는 시간을 견준 네 줄](/images/study-kubernetes/20-strategies-light.png)
![롤링 업데이트, Recreate, 카나리, 블루그린에서 옛 판과 새 판이 떠 있는 시간을 견준 네 줄](/images/study-kubernetes/20-strategies-dark.png)

네 줄에서 두 색이 위아래로 겹치는 구간이 두 판이 함께 떠 있는 시간이다. 겹치지 않는 것은 `Recreate`뿐이고, 그 줄에만 빈틈이 있다.

| 방식 | 두 판이 함께 답하나 | 더 드는 자리 | 되돌리기 |
|---|---|---|---|
| 롤링 업데이트 | 잠깐 | 25%쯤 | 다시 조금씩 |
| `Recreate` | 아니다 | 없다 | 다시 모두 내리고 |
| 카나리 | 살펴보는 동안 | 카나리 몫 | 카나리만 지운다 |
| 블루그린 | 아니다 | 두 배 | 셀렉터를 되돌린다 |

특별한 까닭이 없으면 롤링 업데이트로 시작한다. 카나리와 블루그린은 손으로 하면 순서를 틀리기 쉬워서, 자주 쓰게 되면 [Argo Rollouts](https://argoproj.github.io/rollouts/)나 [Flagger](https://flagger.app/) 같은 도구에 맡긴다. 새 판의 오류가 늘면 지표를 보고 알아서 거두는 것까지 해 준다.

연습이 끝났으면 카나리를 지우고, `farm-api.yaml`을 이미지 2.0, 복제본 3으로 돌려놓아 다시 넣는다.

::: tip 핵심 정리
- 레플리카셋은 수만 지킨다. 디플로이먼트는 틀이 바뀔 때마다 레플리카셋을 새로 만들어 늘리고, 옛것은 0까지 줄여 남겨 둔다.
- 롤아웃 중의 파드 수는 `maxSurge`만큼 넘칠 수 있고 `maxUnavailable`만큼 모자랄 수 있다. 복제본이 셋이면 기본값은 1과 0이다.
- 새 파드가 준비되지 않으면 롤아웃은 옛 파드를 남긴 채 멈춘다. 저절로 되돌아가지는 않는다.
- `apply` 뒤에는 `kubectl rollout status`를 치고 종료 코드를 본다. `READY`가 아니라 `UP-TO-DATE`가 새 판의 수다.
- 되돌리기는 남아 있던 레플리카셋을 다시 늘리는 일이다. 틀만 돌아오고 파일, 컨피그맵, 데이터베이스는 그대로다.
- 두 판이 겹치면 안 되면 `Recreate`, 일부에게 먼저 내보내려면 카나리, 한 번에 바꾸려면 블루그린을 쓴다.
:::

## 문제로 확인하기

::: quiz 확인
farm-web을 복제본 6으로 늘리고 `strategy`는 적지 않았다. 새 판을 올리는 동안 요청을 받을 준비가 된 파드는 적어도 몇 개인가?

답: 5 | 5개 | 다섯 | 다섯 개

적지 않으면 둘 다 25%이고, 여섯의 25%는 1.5다. `maxUnavailable`은 내림해서 1이므로 하나까지만 모자랄 수 있다. 여섯에서 하나를 뺀 다섯이 바닥이다.

`maxSurge`는 올림해서 2이므로 위로는 여덟까지 뜬다. 끝나는 중인 파드는 여기에 넣지 않으니 목록에는 더 많이 보일 수 있다.
:::

::: quiz 확인
개발자가 1.0과 2.0을 거쳐 2.1을 올렸는데 파드가 준비되지 않았다. 급히 고쳐 2.2를 올렸지만 이것도 준비되지 않았다. 지금 기록은 아래와 같고 요청은 2.0 파드들이 받고 있다. 여기서 `kubectl rollout undo deployment/farm-api`를 한 번 치면 어떻게 되는가?

```text
REVISION  CHANGE-CAUSE
1         1.0
2         2.0
3         2.1
4         2.2
```

1. 마지막으로 멀쩡했던 2.0으로 돌아가고 롤아웃이 끝난다
2. 2.1을 다시 띄우려다 또 멈춘다
3. 돌아갈 곳을 정하지 않았으므로 오류가 난다
4. 처음 판인 1.0으로 돌아간다

답: 2

`undo`는 바로 앞의 리비전으로 간다. 그 판이 멀쩡했는지는 따지지 않으므로 3번, 곧 2.1의 틀이 다시 올라오고 같은 까닭으로 멈춘다. 2.0으로 가려면 `--to-revision=2`를 붙인다.

이렇게 헤매는 동안에도 2.0 파드들은 계속 답한다. 준비된 새 파드가 하나도 없었으니 옛 파드를 줄인 적이 없다.
:::

::: quiz 확인
2.0을 조금만 내보내려고 `farm-api`(1.0)를 둘로 줄이고 아래의 디플로이먼트를 넣었다. 파드는 `1/1 Running`인데, 서비스 `farm-api`를 300번 불러도 2.0이 한 번도 답하지 않는다. 서비스의 셀렉터는 `app: farm-api`다. 무엇을 고쳐야 하는가?

```yaml
kind: Deployment
metadata:
  name: farm-api-canary
spec:
  replicas: 1
  selector:
    matchLabels:
      app: farm-api-canary
  template:
    metadata:
      labels:
        app: farm-api-canary
        track: canary
    spec:
      containers:
        - name: api
          image: farm-api:2.0
          # …
```

1. 파드가 하나뿐이라 고를 수 없으니 `replicas`를 늘린다
2. `maxSurge`를 적어 두 판이 함께 뜨게 한다
3. 디플로이먼트의 이름을 `farm-api`로 맞춘다
4. 틀의 라벨을 `app: farm-api`로 고치고 셀렉터도 거기에 맞춘다

답: 4

서비스는 파드의 라벨만 본다. 이 파드에는 `app: farm-api-canary`가 붙어 있으니 서비스가 찾는 파드가 아니다. 틀의 라벨을 `app: farm-api`와 `track: canary`로 고치고 셀렉터에도 둘을 적는다. 이미 만든 디플로이먼트의 셀렉터는 바꿀 수 없으므로 지우고 다시 넣는다.

파드를 늘려도 라벨이 그대로면 여전히 하나도 답하지 않는다. 디플로이먼트의 이름은 서비스가 보지 않고, 같은 이름으로 넣으면 1.0의 디플로이먼트를 고치려는 것이 된다.
:::

## 다음 챕터

[설정과 비밀값](/study/kubernetes/21-configmap-secret)에서는 `undo`로 돌아오지 않던 것 하나를 풀어 본다. 이미지에 박혀 있던 주소와 비밀번호를 밖으로 빼고, 고친 값이 언제 앱에 닿는지 재어 본다.
