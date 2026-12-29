---
title: "파드 수 자동으로 늘리기: HPA"
description: "아침마다 손으로 고치던 파드의 수를 HPA에 맡긴다. 몇 개로 늘릴지 셈하는 법을 익히고, 부하를 주어 늘고 주는 모습을 시각과 함께 지켜본 다음, 늘어나지 않을 때 어디를 볼지 정리한다."
date: 2026-12-24
tags: [쿠버네티스, HPA, 자동 확장, metrics-server, 디플로이먼트]
prev: /study/kubernetes/28-priority-eviction
next: /study/kubernetes/30-vpa-node-autoscaling
---

# 파드 수 자동으로 늘리기: HPA

## 면접 질문

::: details Q1. (기본) HPA는 파드를 몇 개로 늘릴지 어떻게 정하는가?
지금 수에 지금 값과 목표 값의 비를 곱하고 올림한다. 파드 넷이 평균 120퍼센트를 쓰고 목표가 70퍼센트면 4 × 120 ÷ 70 = 6.86이라 일곱이 된다. 이 셈을 15초마다 되풀이하고, 나온 수가 최소와 최대를 벗어나면 그 안으로 맞춘다. 비가 1에서 10퍼센트 안쪽이면 움직이지 않는다. HPA가 고치는 것은 디플로이먼트의 `replicas`뿐이고, 파드를 만드는 일은 늘 하던 대로 레플리카셋이 한다.
:::

::: details Q2. (기본) 목표를 CPU 70퍼센트로 적었다. 무엇의 70퍼센트인가?
파드에 적은 CPU 요청의 70퍼센트다. 한도도 아니고 노드의 CPU도 아니다. 요청이 50m이면 파드마다 35m을 쓰는 데 맞춘다. 한도가 없는 파드는 요청보다 많이 쓸 수 있으므로 194퍼센트 같은 값도 나온다. 요청을 적지 않은 컨테이너가 하나라도 있으면 나눌 값이 없어 셈하지 못하고 `<unknown>`이 된다.
:::

::: details Q3. (기본) 부하가 끝났는데 파드가 바로 줄지 않는 까닭은 무엇인가?
줄일 때는 지난 5분 동안 셈한 값 가운데 가장 큰 것을 따르기 때문이다. 접속은 출렁이므로 잠깐 한산하다고 내렸다가 1분 뒤에 다시 띄우면 그 사이 손님이 느려진다. 늘릴 때는 기다리지 않는다. 늦게 늘리면 앱이 멈추지만 늦게 줄이면 돈이 조금 더 들 뿐이라 일부러 다르게 둔 것이다. 이 창의 길이와 한 번에 줄이는 수는 `behavior`에서 바꾼다.
:::

::: details Q4. (심화) HPA를 켠 디플로이먼트의 매니페스트에는 왜 `replicas`를 적지 않는가?
적어 두면 `kubectl apply`를 할 때마다 그 값으로 되돌아가기 때문이다. HPA가 여덟로 늘려 놓은 아침에 이미지만 고쳐 넣어도 파일에 적힌 셋으로 떨어진다. 뺄 때도 순서가 있다. 파일에서 그냥 지우면 `apply`가 그 칸을 지우라는 말로 알아듣고 기본값 1로 만든다. `kubectl apply set-last-applied`나 `edit-last-applied`로 지난번에 넣은 기록에서 먼저 뺀 다음 넣으면 수가 그대로 남는다.
:::

::: details Q5. (심화) CPU로 늘리게 해 두었는데 앱은 느리고 파드는 늘지 않는다. 무엇을 의심하는가?
앱이 CPU를 쓰지 않고 기다리는 중일 수 있다. 데이터베이스나 바깥 API의 답을 기다리는 요청은 아무리 쌓여도 CPU 사용률을 올리지 않는다. 그럴 때는 초당 요청 수나 대기 줄의 길이처럼 밀린 정도를 바로 보여 주는 지표로 바꾼다. 이런 지표는 metrics-server가 주지 않으므로 어댑터를 따로 깐다. 기다리는 까닭이 데이터베이스라면 파드를 늘려도 풀리지 않고 접속만 늘어난다.
:::

::: info 학습 목표
- 지금 수와 사용률과 목표를 보고 HPA가 파드를 몇 개로 고칠지 셈할 수 있다.
- 앱에 HPA를 붙이고, 파드 수가 떨어지지 않게 매니페스트에서 `replicas`를 뺄 수 있다.
- 늘 때와 줄 때 걸리는 시간이 다른 까닭을 설명하고, 줄이는 속도를 정할 수 있다.
- CPU가 맞는 신호인지 가려내고, 다른 지표를 쓰려면 무엇이 더 필요한지 말할 수 있다.
- 파드가 늘어나지 않을 때 출력을 차례로 읽어 까닭을 짚을 수 있다.
:::

::: tip 시작하기 전에
[25장](/study/kubernetes/25-requests-limits)에서 깐 metrics-server와, 요청을 적어 둔 `farm-api.yaml`을 쓴다. 5절의 요청 수로 늘리는 매니페스트는 어댑터를 깔지 않아 셈하지 못하는 데까지만 돌려 보았다.
:::

모종 철이 한창이다. 아침 아홉 시면 농장주들이 한꺼번에 들어와 그날 할 일을 본다. 소라는 [12장](/study/kubernetes/12-first-deploy)에서 하던 대로 여덟 시 오십 분에 알람을 맞춰 두고 `replicas`를 고쳐 왔다. 어제는 저녁에 되돌리는 것을 잊어, 늘려 둔 파드가 밤새 놀았다. 오늘은 밤사이 비가 그쳤다. 밭에 일찍 나갈 수 있게 된 농장주들이 일곱 시부터 몰려들었고, 민지가 화면이 안 뜬다고 연락해 왔을 때 소라는 아직 지하철에 있었다.

[11장](/study/kubernetes/11-why-kubernetes)에서 목록에 적어 둔 일 가운데 하나가 아직 소라의 손에 남아 있는 셈이다. 몰리면 늘리고 빠지면 줄이는 일이다.

## 1. 손으로 늘리던 일

소라가 아침마다 하던 일을 뜯어보면 셋이다. `kubectl top pods`로 파드들이 CPU를 얼마나 쓰는지 본다. 그 정도면 몇 개가 있어야 할지 어림한다. 그리고 `replicas`를 고친다. 이 셋을 15초마다 대신해 주는 것이 **HPA**(HorizontalPodAutoscaler)다. 이름의 horizontal은 옆으로 늘린다는 뜻으로, 파드를 크게 만드는 것이 아니라 같은 크기의 파드를 더 세운다. 크기를 키우는 쪽은 [30장](/study/kubernetes/30-vpa-node-autoscaling)에서 본다.

![kubelet이 잰 CPU를 metrics-server가 모으고, HPA가 그 값으로 디플로이먼트의 replicas를 고치는 고리](/images/study-kubernetes/29-hpa-loop-light.png)
![kubelet이 잰 CPU를 metrics-server가 모으고, HPA가 그 값으로 디플로이먼트의 replicas를 고치는 고리](/images/study-kubernetes/29-hpa-loop-dark.png)

점선은 잰 값이 올라가는 길이고 실선은 고친 수가 내려오는 길이다. HPA도 [16장](/study/kubernetes/16-controllers)에서 본 컨트롤러의 하나다. 다만 다른 컨트롤러는 적힌 수에 파드를 맞추는데, HPA는 적힌 수를 고쳐 쓴다. 파드를 직접 만들지는 않는다. `replicas`가 바뀌면 그다음은 사람이 고쳤을 때와 똑같이 레플리카셋이 파드를 세우거나 내린다.

### 숫자에서 손 떼기

맡기기 전에 할 일이 있다. `farm-api.yaml`에는 `replicas: 3`이 적혀 있다. 그대로 두면 한 칸을 둘이 고치게 된다. HPA가 아침에 여덟로 늘려 놓았는데 소라가 이미지를 고쳐 `apply`하면, [15장](/study/kubernetes/15-kubectl-apply)에서 겪은 대로 파일에 적힌 셋으로 떨어진다. 그러니 파일에서 그 줄을 지운다. 지우고 나서 무엇이 바뀔지 먼저 물어보자.

```bash
kubectl diff -f farm-api.yaml | grep replicas:
```

```text
-  replicas: 3
+  replicas: 1
```

이것도 15장에서 본 모습이다. `apply`는 지난번에 넣은 파일의 기록을 가지고 있다가, 거기에는 있는데 이번 파일에 없는 칸을 지운다. 빈칸이 된 `replicas`에는 기본값 1이 들어간다. 그렇다면 지난번 기록에서 먼저 빼면 된다. `set-last-applied`는 클러스터에 도는 것은 건드리지 않고 기록만 지금 파일로 바꿔 적는 명령이다.

```bash
kubectl apply set-last-applied -f farm-api.yaml
kubectl apply -f farm-api.yaml
kubectl get deployment farm-api
```

```text
deployment.apps/farm-api configured
service/farm-api configured

deployment.apps/farm-api configured
service/farm-api configured

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     3            3           27s
```

이번에는 셋이 그대로다. `configured`는 기록을 고쳐 적었다는 뜻이고 파드는 하나도 새로 뜨지 않았다. 지난번 기록에도 이번 파일에도 없는 칸이 되었으니, 앞으로는 `apply`가 `replicas`를 건드리지 않는다. 기록을 바꿀 때는 파일에서 이 한 줄만 지운 채로 친다. 다른 줄도 함께 지웠다면 그것까지 클러스터에 그대로 남는다. 공식 문서는 편집기를 열어 기록을 직접 고치는 [`edit-last-applied`](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#migrating-deployments-and-statefulsets-to-horizontal-autoscaling)를 쓰는데, 하는 일은 같다.

### HPA 적기

이제 `farm-api.yaml`의 끝에 `---`를 긋고 이어 적는다.

```yaml
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: farm-api
spec:
  scaleTargetRef:              # 누구의 수를 고칠까
    apiVersion: apps/v1
    kind: Deployment
    name: farm-api
  minReplicas: 1               # 아무리 한가해도 하나
  maxReplicas: 3               # 아무리 바빠도 셋
  metrics:                     # 무엇을 보고 정할까
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70   # 평균이 요청의 70퍼센트가 되게
```

위쪽은 누구의 수를 어디까지 고칠지, 아래쪽은 무엇을 보고 고칠지다. 최대를 셋으로 둔 것은 노트북이기 때문이고, 최소를 하나로 둔 것은 늘어나는 모습을 잘 보려는 것이다. 손님을 받는 앱이라면 [28장](/study/kubernetes/28-priority-eviction)에서 본 대로 최소를 둘 이상으로 둔다. 그 장에서 PDB를 `maxUnavailable: 1`로 고쳐 둔 덕에 이제 수가 저절로 바뀌어도 예산은 그대로 듣는다. 다만 HPA가 수를 줄일 때는 그 예산을 묻지 않는다. 지켜야 할 바닥은 최소에 적는다. 최대는 앱이 잘못되어 CPU를 끝없이 쓸 때 파드까지 끝없이 늘어나는 것을 막는 울타리라서, 빼면 받아 주지 않는다.

한가한 때에서 시작하려고 먼저 파드를 하나로 줄인 다음 파일을 넣는다.

```bash
kubectl scale deployment farm-api --replicas=1
kubectl apply -f farm-api.yaml
kubectl get hpa farm-api
```

```text
deployment.apps/farm-api scaled

deployment.apps/farm-api unchanged
service/farm-api unchanged
horizontalpodautoscaler.autoscaling/farm-api created

NAME       REFERENCE             TARGETS       MINPODS   MAXPODS   REPLICAS   AGE
farm-api   Deployment/farm-api   cpu: 2%/70%   1         3         1          0s
```

`TARGETS`는 지금 값과 목표를 나란히 보여 준다. 파드가 방금 떴다면 여기에 `<unknown>`이 나오기도 한다. 1분 안에 숫자로 바뀌면 괜찮다.

## 2. 몇 개로 할지 셈하기

숫자가 들어왔으니 HPA가 소라처럼 어림할 차례다. 어림 대신 [식 하나](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#algorithm-details)를 쓴다.

```text
필요한 수 = 올림( 지금 수 × 지금 값 ÷ 목표 값 )
```

파드 넷이 평균 120퍼센트를 쓰고 있고 목표가 70퍼센트라고 하자. 넷이 하는 일을 모두 더하면 480퍼센트어치다. 하나에 70퍼센트씩만 맡기려면 480 ÷ 70 = 6.86, 올려서 일곱이 있어야 한다. 일곱으로 늘고 나면 평균은 69퍼센트로 내려간다. 15초 뒤에 다시 셈해도 7 × 69 ÷ 70이라 여전히 일곱이고, HPA는 거기서 멈춘다.

딱 맞아떨어지지 않아도 멈춘다. 지금 값이 목표에서 10퍼센트 안쪽으로 벗어난 것은 없던 일로 친다. 목표가 70이면 63에서 77 사이에서는 아무것도 하지 않는다. 이 틈이 없으면 71퍼센트가 될 때마다 하나를 더 띄웠다가 다시 내리게 된다.

### 무엇의 70퍼센트인가

여기서 말하는 퍼센트는 25장에서 적은 CPU 요청에 견준 값이다. 한도에 견준 것도 노드에 견준 것도 아니다. farm-api의 요청은 50m이니 목표 70퍼센트는 파드 하나에 35m이다. 파드가 97m을 쓰면 194퍼센트가 되는데, farm-api에는 CPU 한도를 적지 않았으므로 100을 넘는 것은 이상한 일이 아니다.

그래서 요청을 고치면 HPA의 셈도 함께 바뀐다. 요청을 100m으로 올리면 같은 97m이 97퍼센트가 되어, 셋이 필요하던 부하에 둘이면 된다고 답한다. 25장에서 요청을 다시 재고 고쳤다면 목표도 다시 본다.

70이라는 수는 새 파드가 뜰 때까지 버틸 여유에서 나온다. HPA가 알아채고 파드가 준비되기까지는 3절에서 보듯 수십 초가 걸리고, 그동안 늘어난 요청은 이미 떠 있는 파드가 받아야 한다. 접속이 가파르게 몰리거나 뜨는 데 오래 걸리는 앱이면 목표를 더 낮게 잡는다.

### 요청을 적지 않으면

나눌 값이 없으면 어떻게 될까. 25장에서 개발자가 아무 숫자 없이 띄웠던 `stats-web`을 다시 띄우고 HPA를 붙여 본다. 시험 삼아 하나 만들 때는 `kubectl autoscale`이 빠르다.

```bash
kubectl create deployment stats-web --image=nginx:1.29-alpine
kubectl autoscale deployment stats-web --cpu=70% --min=1 --max=3
```

1분쯤 기다렸다가 들여다본다.

```bash
kubectl get hpa stats-web
kubectl describe hpa stats-web
```

```text
NAME        REFERENCE              TARGETS              MINPODS   MAXPODS   REPLICAS   AGE
stats-web   Deployment/stats-web   cpu: <unknown>/70%   1         3         1          60s

…
Conditions:
  Type           Status  Reason                   Message
  ----           ------  ------                   -------
  AbleToScale    True    SucceededGetScale        …
  ScalingActive  False   FailedGetResourceMetric  … failed to get cpu utilization: missing request for cpu in container nginx of Pod stats-web-65f47c6bf8-kc26n
…
```

아무리 기다려도 `<unknown>`이다. `describe`의 `Conditions`에 까닭이 적혀 있다. `ScalingActive`가 `False`이니 셈을 못 하고 있고, 컨테이너 `nginx`에 CPU 요청이 없다고 한다. 컨테이너가 둘인 파드라면 하나만 빠져도 이렇게 된다. HPA를 만들 때는 아무 경고가 없었으니, 만든 다음에 숫자가 들어오는지까지 보아야 한다. 다 보았으면 치운다.

```bash
kubectl delete hpa stats-web
kubectl delete deployment stats-web
```

## 3. 늘어나는 모습 보기

이제 아침 아홉 시를 흉내 낸다. 창을 둘 열어 한쪽에서는 HPA를 지켜본다.

```bash
kubectl get hpa farm-api --watch
```

다른 쪽에서는 부하를 준다. `/burn?ms=20`은 CPU를 0.02초 쓰고 답하는 주소다. 이것을 1초에 다섯 번씩 1분 동안 부르는 파드를 하나 띄운다.

```bash
kubectl run rush --image=busybox:1.37 --restart=Never -- sh -c \
  'for i in $(seq 300); do wget -qO- "http://farm-api/burn?ms=20" > /dev/null & sleep 0.2; done; wait'
```

몇이 될지 미리 셈해 보자. 1초에 0.02초씩 다섯 번이면 CPU 0.1개, 곧 100m이다. 파드 하나에 35m씩 맡기기로 했으니 100 ÷ 35 = 2.9, 셋이면 된다. 지켜보던 창에는 이렇게 나왔다. 필요 없는 칸은 덜어 냈다.

```text
NAME       …   TARGETS         …   REPLICAS   AGE
farm-api   …   cpu: 4%/70%     …   1          33s
farm-api   …   cpu: 106%/70%   …   1          48s
farm-api   …   cpu: 182%/70%   …   2          63s
farm-api   …   cpu: 162%/70%   …   3          79s
farm-api   …   cpu: 74%/70%    …   3          94s
```

셈한 대로 셋에서 멈췄다. 부하를 주기 시작한 것은 `AGE`가 21초일 때였다. 줄마다 HPA가 무엇을 셈했는지 그때부터 센 초로 옮겨 적으면 이렇다. 화면의 `REPLICAS`는 고치기 전의 수라서, 표의 "적은 수"는 화면에서 다음 줄에 나타난다.

| 부하를 준 뒤 | 사용률 | HPA의 셈 | 적은 수 |
|---:|---:|---|---:|
| 27초 | 106% | 1 × 106 ÷ 70 = 1.5 | 2 |
| 42초 | 182% | 2 × 91 ÷ 70 = 2.6 | 3 |
| 58초 | 162% | 3 × 54 ÷ 70 = 2.3 | 3 |
| 73초 | 74% | 목표의 10퍼센트 안 | 3 |

처음 27초 동안 HPA는 아무것도 몰랐다. 1절의 그림에서 값이 올라가는 두 걸음이 저마다 15초마다 돌기 때문이다. 27초에 나온 106퍼센트도 부하가 들어오기 전의 한가한 시간이 섞인 평균이라, 우선 둘로 늘리고 다음 셈에서 셋으로 고쳤다.

둘째 줄과 셋째 줄은 화면의 숫자와 셈에 넣은 숫자가 다르다. 막 뜬 파드의 CPU는 아직 [믿을 만한 값이 아니라서](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#algorithm-details) 화면의 평균에서 빼고, 늘릴지 셈할 때는 0퍼센트를 쓰는 것으로 친다. 42초에는 먼저 있던 파드의 182퍼센트를 둘로 나눈 91을, 58초에는 162퍼센트를 셋으로 나눈 54를 썼다. 이렇게 하지 않고 162를 그대로 넣었다면 3 × 162 ÷ 70 = 6.9라 일곱을 달라고 했을 것이다. 새로 뜬 둘이 곧 일을 나눠 받을 것을 미리 셈에 넣어 지나치게 늘리지 않는다. 73초에는 셋이 모두 제 몫을 하면서 평균이 74퍼센트로 내려앉았다.

무슨 일을 왜 했는지는 `describe`의 이벤트에도 남는다.

```bash
kubectl describe hpa farm-api
```

```text
…
Events:
  Type    Reason             …   Message
  ----    ------             …   -------
  Normal  SuccessfulRescale  …   New size: 2; reason: cpu resource utilization (percentage of request) above target
  Normal  SuccessfulRescale  …   New size: 3; reason: cpu resource utilization (percentage of request) above target
```

파드는 이미지가 노드에 있어서 3초 안에 준비됐다. 그래도 부하가 오고 셋이 되기까지 42초가 걸렸다. 자기 화면의 숫자는 조금 다를 것이다. 같은 실험을 두 번 더 해 보니 24초와 25초 만에 하나에서 셋으로 바로 갔다. 부하가 시작된 때가 15초 간격의 어디쯤이냐에 따라 첫 셈에 잡히는 값이 달라지기 때문이다. 뜨는 데 1분이 걸리는 앱이라면 그 1분이 더해진다. HPA는 부하가 온 다음에야 움직이므로, 몇 초 만에 치솟는 부하는 따라잡지 못한다. 그 틈은 최소를 넉넉히 두거나 목표를 낮게 잡아 떠 있는 파드의 여유로 버틴다. 아홉 시처럼 언제 몰릴지 아는 부하라면 미리 늘려 두는 방법도 있는데, 30장에서 본다.

## 4. 튀지 않게

1분 남짓한 부하가 끝나자 사용률은 곧 2퍼센트로 떨어졌다. 식대로라면 3 × 2 ÷ 70을 올림해 하나면 된다. 그런데 지켜보던 창의 `REPLICAS`는 3에서 꼼짝하지 않는다.

```text
NAME       …   TARGETS        …   REPLICAS   AGE
farm-api   …   cpu: 57%/70%   …   3          2m5s
farm-api   …   cpu: 2%/70%    …   3          2m20s
…
farm-api   …   cpu: 2%/70%    …   3          7m9s
```

이때 `describe`를 치면 `AbleToScale` 줄에 까닭이 있다.

```text
  AbleToScale  True  ScaleDownStabilized  recent recommendations were higher than current one, applying the highest recent recommendation
```

줄일 때는 방금 셈한 값을 곧바로 따르지 않는다. 지난 5분 동안 셈한 값을 모두 늘어놓고 그 가운데 가장 큰 것을 따른다. 이 5분을 **안정화 창**(stabilization window)이라고 한다.

![부하가 끝나자 사용률은 곧 떨어지지만 파드 수는 5분 동안 셋을 지키다 한 번에 하나가 되는 시각표](/images/study-kubernetes/29-timeline-light.png)
![부하가 끝나자 사용률은 곧 떨어지지만 파드 수는 5분 동안 셋을 지키다 한 번에 하나가 되는 시각표](/images/study-kubernetes/29-timeline-dark.png)

셋이 필요하다고 마지막으로 셈한 것은 사용률이 57퍼센트이던 때다. 그 셈이 5분 창에서 빠져나가자마자 `New size: 1; reason: All metrics below target`이라는 이벤트를 남기고 하나로 줄었다. 부하가 끝난 때부터 세면 5분 29초가 걸렸다. 클러스터가 한가할 때 한 번 더 재니 5분 17초였다.

늘릴 때는 수십 초인데 줄일 때는 5분인 것은 틀렸을 때 치르는 값이 다르기 때문이다. 늦게 늘리면 손님이 기다린다. 늦게 줄이면 파드 몇 개가 몇 분 더 놀 뿐이다. 게다가 아침의 접속은 고르게 오지 않는다. 9시 3분에 잠깐 뜸해졌다고 파드를 내리면 9시 4분에 다시 띄우느라 또 수십 초를 잃는다.

5분을 기다리기 싫어 손으로 줄이면 어떻게 될까. 셋이 떠 있을 때 `kubectl scale deployment farm-api --replicas=1`을 쳐 보았더니 하나로 줄었다가 18초 뒤에 다시 셋이 되어 있었다. 창 안에 셋이라는 셈이 남아 있으므로 HPA가 도로 늘린 것이다. 1절에서 파드를 먼저 줄인 다음 HPA를 넣은 까닭도 여기에 있다. 그때 손을 뗀 숫자는 이제 정말로 HPA의 것이다. 줄이는 속도가 마음에 들지 않으면 숫자가 아니라 규칙을 고친다.

### 속도를 정하기

규칙은 HPA의 `behavior`에 적는다. 창은 1분으로 줄이고, 그 대신 한꺼번에 내리지 않고 1분에 하나씩만 내리게 해 보자. `metrics`와 같은 깊이에 이어 적는다.

```yaml
  behavior:
    scaleDown:
      stabilizationWindowSeconds: 60   # 지난 1분만 돌아본다
      policies:
        - type: Pods
          value: 1                     # 한 번에 하나까지
          periodSeconds: 60            # 1분 동안
```

파일을 다시 넣고, 앞의 부하 파드를 지운 다음 3절의 `kubectl run rush` 명령을 한 번 더 친다. 5분쯤 뒤에 `describe`로 이벤트를 보았다.

```bash
kubectl apply -f farm-api.yaml
kubectl delete pod rush
```

```text
…
Events:
  Type    Reason             Age    …   Message
  ----    ------             ----   …   -------
  Normal  SuccessfulRescale  4m28s  …   New size: 3; reason: cpu resource utilization (percentage of request) above target
  Normal  SuccessfulRescale  2m43s  …   New size: 2; reason: All metrics below target
  Normal  SuccessfulRescale  103s   …   New size: 1; reason: All metrics below target
```

이번에는 셋에서 하나로 한 번에 뛰지 않고 둘을 거쳤다. 둘이 되고 하나가 되기까지 꼭 60초다. 부하가 끝난 때부터 2분 9초 만에 제자리로 돌아왔으니, 하나씩 내렸는데도 기본값보다 빨랐다. 늘리는 규칙은 건드리지 않았다. 하나에서 셋으로 바로 간 것은 이번 첫 셈에 210퍼센트가 잡혔기 때문이다.

적지 않은 칸에는 [기본값](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#default-behavior)이 들어간다. 늘릴 때의 기본값은 창이 없고, 15초마다 지금 수만큼 또는 네 개 가운데 많은 쪽까지 더한다. 하나에서 시작해도 다섯, 열로 빠르게 뛰는 까닭이다. 줄일 때의 기본값은 창이 5분이고, 창을 지나면 필요한 만큼 한 번에 내린다.

수십 개로 늘어나는 앱이라면 1분에 10퍼센트까지만 줄이는 것처럼 속도를 묶어 두는 편이 안전하다. 잘못 내렸을 때 되돌릴 틈이 생긴다. 줄면서 사라지는 파드가 하던 요청은 [18장](/study/kubernetes/18-pod-lifecycle)에서 넣어 둔 preStop과 SIGTERM 처리가 지켜 준다. HPA를 켜면 파드가 하루에도 몇 번씩 사라지므로, 그 장의 준비가 없는 앱은 줄어들 때마다 요청을 조금씩 흘린다.

## 5. CPU 말고 다른 것으로

HPA를 켜고 며칠 뒤, 아침에 또 느리다는 연락이 왔다. 이번에는 파드가 늘지도 않았다. 들여다보니 farm-db가 느려져 있었고, farm-api는 답을 기다리느라 멈춰 있었다. 그 아침을 흉내 내 보자. `/slow?s=5`는 CPU를 쓰지 않고 5초를 기다렸다가 답하는 주소다. 1초에 네 번씩 부른다.

```bash
kubectl run slow-rush --image=busybox:1.37 --restart=Never -- sh -c \
  'for i in $(seq 220); do wget -qO- "http://farm-api/slow?s=5" > /dev/null & sleep 0.25; done; wait'
```

50초쯤 뒤에 답을 기다리는 요청의 수와 HPA의 값을 함께 본다. 앞의 숫자는 부하 파드 안에 떠 있는 `wget`을 센 것이다.

```bash
kubectl exec slow-rush -- sh -c 'ps | grep -c "[w]get"'
kubectl get hpa farm-api
kubectl top pods -l app=farm-api
```

```text
21

NAME       REFERENCE             TARGETS       MINPODS   MAXPODS   REPLICAS   AGE
farm-api   Deployment/farm-api   cpu: 8%/70%   1         3         1          49s

NAME                        CPU(cores)   MEMORY(bytes)
farm-api-589659794b-lh2dj   4m           13Mi
```

스물한 건이 답을 기다리는데 사용률은 8퍼센트다. HPA의 눈에 farm-api는 한가한 앱이다. CPU 사용률은 앱이 셈을 하느라 바쁠 때만 오르고, 남의 답을 기다리는 동안에는 오르지 않는다. 이런 앱에는 일이 얼마나 밀렸는지를 바로 말해 주는 값이 맞는다. HPA가 볼 수 있는 값은 어디서 오느냐에 따라 다섯으로 나뉘고, `metrics`의 `type`에 적는다.

- `Resource`: 파드 전체의 CPU나 메모리. 지금까지 쓴 것이다.
- `ContainerResource`: 파드 안의 컨테이너 하나만 골라 본 CPU나 메모리. 사이드카가 함께 든 파드에서 쓴다.
- `Pods`: 앱이 파드마다 내놓는 값. 초당 요청 수가 그렇다.
- `Object`: 클러스터의 다른 오브젝트 하나에 딸린 값. 이를테면 바깥 요청을 받아 앱마다 나눠 주는 인그레스([36장](/study/kubernetes/36-ingress))가 받은 요청 수다.
- `External`: 클러스터 밖의 값. 클라우드의 큐에 쌓인 메시지 수가 그렇다.

초당 요청 수로도 늘리고 싶다면 `metrics` 아래, 적어 둔 CPU 다음에 이렇게 더한다.

```yaml
    - type: Pods
      pods:
        metric:
          name: http_requests_per_second
        target:
          type: AverageValue
          averageValue: "20"       # 파드 하나가 초당 20건씩
```

셈은 2절의 식 그대로다. 파드 셋이 평균 35건을 받고 있으면 3 × 35 ÷ 20 = 5.25라 여섯이 된다. CPU 요청에 견준 퍼센트가 아니라 값끼리 바로 나누는 것만 다르다. 그런데 넣고 나서 30초쯤 뒤에 보면 새로 더한 쪽만 숫자가 없다.

```bash
kubectl apply -f farm-api.yaml
kubectl get hpa farm-api
kubectl describe hpa farm-api
```

```text
…
horizontalpodautoscaler.autoscaling/farm-api configured

NAME       REFERENCE             TARGETS                     MINPODS   MAXPODS   REPLICAS   AGE
farm-api   Deployment/farm-api   cpu: 2%/70%, <unknown>/20   1         3         1          2m8s

…
Events:
  Type     Reason               …   Message
  ----     ------               …   -------
  Warning  FailedGetPodsMetric  …   unable to get metric http_requests_per_second: unable to fetch metrics from custom metrics API: no custom metrics API (custom.metrics.k8s.io) registered
```

metrics-server가 주는 것은 CPU와 메모리뿐이다. 나머지 셋은 누군가 값을 모아 [HPA가 묻는 자리에 내놓아야](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#support-for-metrics-apis) 한다. 그 일을 하는 프로그램을 어댑터라고 부른다. 지표를 모아 두는 프로그램인 Prometheus를 이미 쓰고 있다면 prometheus-adapter를 깔아 잇는다. 지표를 내고 모으는 법은 [관측성 스터디](/study/observability/)가 맡고, 어댑터와 다른 일까지 함께 해 주는 KEDA는 30장에 있다.

방금처럼 여러 값을 함께 적으면 HPA는 저마다 셈해 보고 가장 큰 수를 고른다. 둘 가운데 먼저 바빠진 쪽을 따라가는 것이다. 하나를 읽지 못해도 나머지로 셈하지만, [늘리기만 하고 줄이지는 않는다](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#algorithm-details). 못 읽은 쪽이 바쁠 수도 있으니 안전한 쪽을 고르는 셈이다. 어댑터를 깔 때까지는 더한 줄을 지우고 다시 넣어 둔다.

::: warning 메모리와 데이터베이스는 늘려도 풀리지 않을 때가 많다
메모리를 목표로 삼으면 한 번 늘어난 파드가 좀처럼 줄지 않는다. 많은 앱이 한번 잡은 메모리를 한가해져도 돌려주지 않기 때문이다. 파드가 늘어도 이미 있던 파드의 메모리는 그대로라 평균도 잘 내려가지 않는다.

느린 까닭이 farm-db라면 신호를 바꿔도 소용없다. farm-api가 늘어난 만큼 farm-db로 가는 접속만 늘어 더 느려진다. 파드를 늘리기 전에 기다리는 곳이 어디인지부터 본다.
:::

## 6. 안 늘어날 때

아침에 앱이 느린데 파드가 그대로라면, 값이 올라가는 길을 따라 앞에서부터 본다. 첫 명령은 늘 `kubectl get hpa`다. 어느 칸이 이상한지가 다음에 볼 곳을 정해 준다.

`TARGETS`가 `<unknown>`이면 셈을 못 하고 있는 것이다. 까닭은 `kubectl describe hpa`의 `ScalingActive` 줄에 있다. 앞에서 띄운 `stats-web`은 1분 사이에 이 줄이 두 번 바뀌었다.

```text
no metrics returned from resource metrics API
did not receive metrics for targeted pods (pods might be unready)
missing request for cpu in container nginx of Pod stats-web-65f47c6bf8-kc26n
```

첫째는 값이 아직 하나도 없다는 말이다. 파드가 막 떴으면 기다리면 되고, 1분이 지나도 그대로면 `kubectl top pods`를 쳐 본다. 그것도 안 되면 metrics-server가 없거나 멈춘 것이다. 둘째는 값은 왔는데 준비된 파드의 것이 아니라는 말이니 파드의 `READY`를 본다. 셋째는 2절에서 본 대로 요청을 적어야 풀린다. 컨테이너가 여럿이면 이름이 나온 컨테이너에 적는다.

숫자가 나오는데 목표보다 낮다면 HPA는 할 일을 다 했다. 그런데도 앱이 느리면 신호를 잘못 고른 것이니 5절로 돌아간다.

목표를 훌쩍 넘었는데도 늘지 않으면 `REPLICAS`가 `MAXPODS`와 같은지 본다. 같으면 최대에 닿은 것이다. 최대를 둘로 낮춰 놓고 3절의 부하를 다시 주면 이렇게 된다.

```text
Metrics:                                               ( current / target )
  resource cpu on pods  (as a percentage of request):  212% (106m) / 70%
…
Conditions:
  Type            Status  Reason           Message
  ----            ------  ------           -------
  …
  ScalingLimited  True    TooManyReplicas  the desired replica count is more than the maximum replica count
```

`ScalingLimited`가 `True`이면 더 띄우고 싶은데 적어 둔 최대에 막혔다는 뜻이다. 노드에 자리가 있는지 보고 최대를 올린다. 이때 첫 줄의 `percentage of request`도 눈여겨볼 만하다. 2절에서 말한 그대로, 요청에 견준 퍼센트라고 적혀 있다.

`REPLICAS`는 늘었는데 앱이 여전히 느리면, 적힌 수만 늘고 파드가 뜨지 못했을 수 있다. `kubectl get pods`에 `Pending`이 있으면 앉을 자리가 없는 것이고([26장](/study/kubernetes/26-scheduler)), 노드를 늘리는 이야기는 30장에서 이어진다. 파드가 아예 보이지 않으면 할당량에 막혔을 수 있으니 25장에서처럼 레플리카셋의 이벤트를 본다.

`REPLICAS`가 0인 채로 가만히 있을 때도 있다. 누군가 손으로 0으로 줄여 둔 것이다. 최소가 1이어도 디플로이먼트의 `replicas`가 0이면 HPA는 손을 뗀다. 시험해 보니 `ScalingActive`가 `False`가 되고 `scaling is disabled since the replica count of the target is zero`라고 적혔다. 앱을 잠깐 내려 둘 때 HPA를 지우지 않아도 되게 하려고 [일부러 이렇게 만든 것](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#implicit-maintenance-mode-deactivation)이다. 손으로 1 이상으로 돌려놓으면 다시 셈하기 시작한다.

### 새싹농장의 값으로

연습을 마쳤으니 부하 파드를 치우고 `farm-api.yaml`을 진짜로 쓸 값으로 고친다. 시험 삼아 더한 `behavior`는 지우고, `minReplicas`는 3, `maxReplicas`는 6으로 적는다. 12장부터 지켜 온 셋을 바닥으로 삼고 그 위쪽만 HPA에 맡기는 것이다.

```bash
kubectl delete pod rush slow-rush
kubectl apply -f farm-api.yaml
kubectl get hpa farm-api
```

```text
pod "rush" deleted from farm namespace
pod "slow-rush" deleted from farm namespace

deployment.apps/farm-api unchanged
service/farm-api unchanged
horizontalpodautoscaler.autoscaling/farm-api configured

NAME       REFERENCE             TARGETS       MINPODS   MAXPODS   REPLICAS   AGE
farm-api   Deployment/farm-api   cpu: 2%/70%   3         6         3          49s
```

사용률은 2퍼센트인데도 다음 셈에서 바로 셋이 되었다. 최소보다 적은 것은 사용률과 상관없이 채운다. 내일 아침 여덟 시 오십 분의 알람은 이제 꺼도 된다.

::: tip 핵심 정리
- HPA는 15초마다 지금 값을 목표와 견주어 디플로이먼트의 `replicas`를 고친다. 파드는 레플리카셋이 만든다.
- 필요한 수는 올림(지금 수 × 지금 값 ÷ 목표 값)이다. 목표에서 10퍼센트 안쪽이면 움직이지 않는다.
- CPU 사용률은 한도가 아니라 요청에 견준 값이다. 요청을 적지 않으면 셈하지 못한다.
- 늘릴 때는 바로, 줄일 때는 지난 5분의 가장 큰 값을 보고 움직인다. `behavior`로 바꾼다.
- HPA에 맡긴 매니페스트에는 `replicas`를 적지 않는다. 뺄 때는 지난번 기록에서 먼저 뺀다.
- 기다리느라 느린 앱은 CPU로 늘어나지 않는다. 밀린 정도를 보여 주는 지표와 그것을 가져다줄 어댑터가 필요하다.
:::

## 문제로 확인하기

::: quiz 확인
파드 다섯이 떠 있고 `kubectl get hpa`가 아래처럼 나온다. 다음 셈에서 HPA는 `replicas`를 몇으로 고치는가?

```text
NAME       REFERENCE             TARGETS        MINPODS   MAXPODS   REPLICAS   AGE
farm-web   Deployment/farm-web   cpu: 90%/50%   2         8         5          3d
```

답: 8 | 8개 | 여덟

5 × 90 ÷ 50 = 9지만 최대가 8이라 여덟에서 멈춘다. 이때 `describe`를 보면 `ScalingLimited`가 `True`다. 한 번에 늘리는 양에도 울타리가 있는데, 15초에 두 배(다섯) 또는 넷 가운데 큰 쪽까지라 셋을 더하는 것은 걸리지 않는다.
:::

::: quiz 확인
HPA가 붙은 farm-api가 아침에 여덟로 늘어나 있다. 매니페스트에는 `replicas: 3`이 그대로 적혀 있다. 이때 개발자가 환경 변수 하나를 고쳐 `kubectl apply`를 했다. 무슨 일이 생기는가?

1. HPA가 관리하는 칸이라 `replicas`는 무시되고 환경 변수만 바뀐다
2. 충돌이 났다며 `apply`가 거절된다
3. 수가 셋으로 떨어졌다가, HPA가 다음 셈에서 다시 늘린다
4. 수가 셋으로 떨어지고, 다음 날 아침까지 그대로다

답: 3

`apply`는 파일에 적힌 칸을 모두 파일대로 맞춘다. HPA는 15초마다 셈하므로 곧 다시 늘리지만, 가장 바쁜 때에 파드 다섯이 한꺼번에 내려갔다가 새로 뜨는 동안 남은 셋이 요청을 모두 떠안는다.

거절되는 것은 15장의 `--server-side`로 넣을 때다. 기본인 `apply`는 누가 고친 칸인지 묻지 않는다.
:::

::: quiz 확인
로그를 옮기는 사이드카를 더해 새 판을 올린 뒤로 HPA가 멈췄다. `describe`에는 아래 줄이 있다. 무엇을 고쳐야 하는가?

```text
ScalingActive  False  FailedGetResourceMetric  … missing request for cpu in container log-shipper of Pod farm-api-6f7d9c5b8-x2x7p
```

1. `log-shipper` 컨테이너에 CPU 요청을 적는다
2. `api` 컨테이너의 CPU 한도를 지운다
3. metrics-server를 다시 띄운다
4. HPA의 `averageUtilization`을 낮춘다

답: 1

`Resource` 지표는 파드에 든 컨테이너의 요청을 모두 더해 나눈다. 하나라도 빠지면 셈을 멈춘다. 사이드카에 요청을 적거나, `ContainerResource`로 바꿔 `api` 컨테이너만 보게 한다.

metrics-server가 멈춘 것이라면 컨테이너 이름을 짚어 주지 못하고 값이 없다고만 나온다.
:::

## 다음 챕터

[크기와 노드 늘리기](/study/kubernetes/30-vpa-node-autoscaling)에서는 파드의 수를 늘리는 것만으로 풀리지 않는 일로 넘어간다. 파드 하나를 키우고, 앉을 자리가 없으면 노드를 부르고, 일이 없으면 파드를 0개까지 줄인다.

