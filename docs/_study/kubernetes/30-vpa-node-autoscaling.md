---
title: "크기와 노드 늘리기"
description: "파드의 수를 늘리는 것만으로 풀리지 않는 일을 다룬다. 크기를 재서 맞추는 VPA, 노드를 더하고 합치는 Cluster Autoscaler와 Karpenter, 일이 없으면 0개까지 줄이는 KEDA를 새벽 통계를 옮기며 살펴본다."
date: 2026-12-24
tags: [쿠버네티스, VPA, Cluster Autoscaler, Karpenter, KEDA, 자동 확장]
prev: /study/kubernetes/29-hpa
next: /study/kubernetes/31-pod-network
---

# 크기와 노드 늘리기

## 면접 질문

::: details Q1. (기본) HPA와 VPA는 무엇이 다르고, 언제 VPA를 쓰는가?
HPA는 파드의 수를 바꾸고 VPA는 파드 하나의 CPU와 메모리 요청을 바꾼다. 여럿으로 나눠 받을 수 있는 앱은 HPA로 늘린다. 수를 늘리기 어려운 앱이거나, 요청을 얼마로 적어야 할지 모르는 앱이면 VPA가 맞는다. 처음에는 권고만 받는 `Off`로 켜 두고, 며칠 동안 나온 값을 보고 사람이 매니페스트를 고치는 데서 시작한다.
:::

::: details Q2. (기본) Cluster Autoscaler는 무엇을 보고 노드를 늘리는가?
자리가 없어 `Pending`에 머문 파드를 본다. 노드의 CPU 사용률은 보지 않는다. 그 파드가 요청한 만큼의 자리가 새 노드에는 나는지 셈해 보고, 나면 클라우드의 노드 그룹에 한 대를 더해 달라고 한다. 그래서 요청을 너무 크게 적으면 노드가 놀고 있는데도 늘고, 요청을 적지 않으면 바빠도 늘지 않는다.
:::

::: details Q3. (심화) HPA와 VPA를 같은 디플로이먼트에 함께 켜면 왜 문제가 되는가?
둘 다 CPU를 보면 서로의 셈을 흔든다. HPA의 사용률은 요청에 견준 값인데 VPA가 그 요청을 바꾸기 때문이다. 쓰는 양은 그대로인데 VPA가 요청을 두 배로 올리면 HPA가 보는 사용률은 절반이 된다. HPA가 그것을 보고 수를 바꾸면 파드마다 쓰는 양이 달라져 VPA가 또 요청을 고친다. HPA는 CPU로, VPA는 메모리만 맡게 나누거나, VPA를 `Off`로 두고 권고만 받는다.
:::

::: details Q4. (심화) 노드가 한가한데 Cluster Autoscaler가 줄이지 않는다. 무엇을 확인하는가?
그 노드에 옮길 수 없는 파드가 있는지 본다. 빠질 수 있는 수가 0인 PDB에 걸린 파드, 주인 없이 만든 파드, 노드의 디스크를 쓰는 `emptyDir`이나 `hostPath`를 단 파드, 내보내지 말라는 애너테이션이 붙은 파드가 하나라도 있으면 노드를 비우지 않는다. 다음은 요청의 합이다. 실제 사용량이 적어도 요청의 합이 절반을 넘으면 한가한 노드로 치지 않는다. 둘 다 아니라면 한가해진 지 10분이 지났는지 본다.
:::

::: details Q5. (심화) 할 일이 없을 때 파드를 0개로 줄이려면 CPU로 하는 HPA로는 왜 안 되는가?
파드가 하나도 없으면 잴 CPU가 없어서 언제 다시 띄울지 알 수 없기 때문이다. 0에서 깨어나려면 파드 밖에 있는 것, 이를테면 밀린 일의 수를 봐야 한다. KEDA가 이 일을 맡는다. 바깥의 값을 읽어 0에서 1로 깨우는 것은 직접 하고, 1보다 많을 때는 HPA를 만들어 맡긴다. 깨어나는 데 수십 초가 걸리므로 손님의 요청을 바로 받는 앱보다 밀린 일을 나중에 처리하는 앱에 맞는다.
:::

::: info 학습 목표
- 떠 있는 파드의 요청을 제자리에서 바꾸는 일과 VPA가 하는 일을 견주어 설명할 수 있다.
- 자리가 없는 파드가 생긴 때부터 새 노드에 앉을 때까지를 순서대로 말할 수 있다.
- 한가한 노드가 줄지 않을 때 붙잡고 있는 파드를 찾을 수 있다.
- 일이 없으면 0개로 줄여도 되는 앱과 안 되는 앱을 가려내고, 무엇을 보고 깨울지 정할 수 있다.
- 부하가 몰릴 때 HPA와 노드 자동 확장이 이어지는 데 걸리는 시간을 어림하고, 그 틈을 메울 방법을 고를 수 있다.
:::

::: tip 시작하기 전에
[29장](/study/kubernetes/29-hpa)의 HPA와 [25장](/study/kubernetes/25-requests-limits)의 요청을 알고 읽는다. VPA, Cluster Autoscaler, Karpenter, KEDA는 돌려 보지 않았다. 매니페스트는 공식 문서의 모양을 따랐고, VPA의 권고처럼 화면에 나오는 숫자는 예시 값이다. 1절의 제자리 바꾸기와 4절의 거절 메시지는 직접 돌린 것이다.
:::

HPA를 켠 뒤로 아침 아홉 시는 조용해졌다. 이번에는 새벽이 문제다. 새싹농장을 쓰는 농장이 수백 곳으로 늘자, 세 시에 시작한 통계가 아홉 시가 되도록 끝나지 않는다. 개발자는 일을 나누기로 했다. 농장마다 할 일 한 줄씩을 farm-db의 표 `stats_queue`에 적어 두면, `stats-worker`라는 일꾼 파드 여럿이 한 줄씩 꺼내 처리한다. 28장에서 자리만 붙잡고 있던 그 이름을 이번에는 진짜 일꾼이 쓴다.

프로그램은 다 됐고, 올리는 일은 소라의 몫이다. 그런데 매니페스트를 쓰다가 세 번 멈췄다. 처음 돌려 보는 일꾼인데 CPU와 메모리를 얼마로 적어야 할까. 새벽에 여럿을 한꺼번에 띄우면 노드에 자리가 있을까. 할 일이 없는 낮에도 일꾼을 세워 두어야 할까. 셋 모두 파드의 수를 늘리는 것만으로는 풀리지 않는다.

## 1. 파드의 크기 맞추기

크기를 정하는 법은 25장에서 배웠다. 재고, 요청을 정하고, 고쳐 적는다. 그때 떠 있는 파드를 다시 띄우지 않고 바꾸는 명령도 써 보았다. 그것이 어디까지 통하는지 farm-api로 되살려 보자. 파드 하나의 CPU 요청을 100m으로 올린다.

```bash
kubectl patch pod farm-api-589659794b-cp2dp --subresource resize \
  -p '{"spec":{"containers":[{"name":"api","resources":{"requests":{"cpu":"100m"}}}]}}'
kubectl get pods -o custom-columns=NAME:.metadata.name,CPU:.spec.containers[0].resources.requests.cpu,RESTARTS:.status.containerStatuses[0].restartCount
```

```text
pod/farm-api-589659794b-cp2dp patched

NAME                        CPU    RESTARTS
farm-api-589659794b-cp2dp   100m   0
farm-api-589659794b-nnhpp   50m    0
farm-api-589659794b-v6frb   50m    0
```

다시 시작하지 않고 요청만 두 배가 됐다. 그럼 이 파드가 사라지면 어떻게 될까. 지우고 새 파드가 뜬 다음 같은 명령으로 다시 본다.

```bash
kubectl delete pod farm-api-589659794b-cp2dp
kubectl get pods -o custom-columns=NAME:.metadata.name,CPU:.spec.containers[0].resources.requests.cpu,RESTARTS:.status.containerStatuses[0].restartCount
```

```text
pod "farm-api-589659794b-cp2dp" deleted from farm namespace

NAME                        CPU   RESTARTS
farm-api-589659794b-jf44z   50m   0
farm-api-589659794b-nnhpp   50m   0
farm-api-589659794b-v6frb   50m   0
```

새로 뜬 `jf44z`는 도로 50m이다. 파드 하나를 고쳤을 뿐 파드를 찍어 내는 틀은 그대로이기 때문이다. 게다가 얼마로 고칠지는 여전히 사람이 재서 정해야 한다. 앱이 수십 개로 늘고 쓰는 양이 철마다 달라지면 25장의 일을 끝없이 되풀이하게 된다.

이 되풀이를 맡는 것이 **VPA**(VerticalPodAutoscaler)다. HPA가 파드를 옆으로 늘어세운다면 VPA는 파드를 위로 키운다. 쓰기를 원본 하나가 모두 받는 데이터베이스처럼, 복제본을 늘려도 일을 나눠 받지 못하는 앱은 키우는 수밖에 없다. VPA는 HPA와 달리 쿠버네티스에 들어 있지 않아 [따로 깔아야](https://github.com/kubernetes/autoscaler/tree/master/vertical-pod-autoscaler) 하고, 깔면 부품 셋이 뜬다. 첫째는 metrics-server의 값을 1분쯤마다 모아 두었다가 알맞은 요청을 셈하는 부품이다. 둘째는 지금 요청이 그 권고에서 크게 벗어난 파드를 찾아 바꾼다. 셋째는 새로 만들어지는 파드에 권고를 적어 넣는다. 방금 손으로 바꾼 파드에서 풀리지 않았던 것을 이 셋째 부품이 푼다.

```yaml
# stats-worker-vpa.yaml
apiVersion: autoscaling.k8s.io/v1
kind: VerticalPodAutoscaler
metadata:
  name: stats-worker
spec:
  targetRef:                 # 누구의 크기를 볼까
    apiVersion: apps/v1
    kind: Deployment
    name: stats-worker
  updatePolicy:
    updateMode: "Off"        # 권고만 하고 바꾸지는 않는다
```

`Off`로 두면 파드는 건드리지 않고 권고만 적어 둔다. 일꾼의 요청은 우선 어림으로 적어 올리고, 며칠 새벽을 지낸 다음 권고를 본다.

```bash
kubectl get vpa stats-worker
```

```text
NAME           MODE   CPU    MEM       PROVIDED   AGE
stats-worker   Off    410m   262144k   True       6d
```

소라는 첫 번째 물음의 답을 여기서 얻는다. CPU 요청은 410m쯤이면 된다. 권고는 최근 며칠 동안 쓴 양에서 [열 번 가운데 아홉 번은 넘지 않았던 값](https://github.com/kubernetes/autoscaler/blob/vertical-pod-autoscaler-1.8.1/vertical-pod-autoscaler/docs/flags.md)을 바탕으로 여유를 얹어 셈한다. 메모리는 그대로 받아 적기 전에 한 번 의심한다. `262144k`는 250Mi인데, VPA가 파드 하나에 권하는 메모리의 바닥값이다. 10Mi를 쓰는 작은 앱에도 이보다 적게 권하지 않는다.

### 바꾸는 일까지 맡기면

`updateMode`를 바꾸면 권고를 적용하는 일까지 맡길 수 있다. 얼마나 맡기느냐에 따라 [네 가지](https://kubernetes.io/docs/concepts/workloads/autoscaling/vertical-pod-autoscale/#update-modes)를 쓴다.

| `updateMode` | 새로 뜨는 파드 | 떠 있는 파드 |
|---|---|---|
| `Off` | 그대로 | 그대로 |
| `Initial` | 권고대로 | 그대로 |
| `Recreate` | 권고대로 | 내보내고 새로 띄운다 |
| `InPlaceOrRecreate` | 권고대로 | 제자리에서, 안 되면 새로 |

넷째가 앞에서 손으로 한 일을 VPA가 대신하는 방식이다. 다만 이름의 뒤쪽 `OrRecreate`를 잊으면 안 된다. 노드에 자리가 모자라거나 QoS 등급이 바뀌게 되면 파드를 내보내고 새로 띄운다. 이때는 28장의 PDB를 지키고, 복제본이 하나뿐인 앱은 건드리지 않는 것이 기본이다. 옛 글에 자주 나오는 `Auto`는 폐기 예고가 붙었고 지금은 `Recreate`와 똑같이 움직인다.

### HPA와 함께 쓸 때

farm-api에도 VPA를 켜면 더 좋을까. HPA가 이미 CPU를 보고 있으니 그대로 켜면 둘이 부딪힌다. 요청이 50m인 파드가 100m을 쓰고 있다고 하자. HPA에게는 200퍼센트이니 파드를 늘리려 한다. 그런데 VPA도 같은 100m을 보고 요청을 120m으로 올린다. 접속은 그대로인데 HPA가 보는 값은 83퍼센트로 뚝 떨어진다. HPA는 앱이 얼마나 바쁜지 알려고 이 값을 보는데, 이제는 VPA가 요청을 언제 고쳤는지까지 섞여 든다. HPA가 파드 수를 바꾸면 파드마다 쓰는 양이 달라지고, VPA는 그것을 보고 요청을 또 고친다. 서로의 움직임을 쫓느라 수도 크기도 가라앉지 않는다.

그래서 [같은 값을 둘이 보게 하지 않는다](https://github.com/kubernetes/autoscaler/blob/vertical-pod-autoscaler-1.8.1/vertical-pod-autoscaler/docs/known-limitations.md). HPA가 CPU를 본다면 VPA에는 메모리만 맡긴다. `resourcePolicy`에 `controlledResources: [memory]`라고 적으면 된다. 더 조심스러운 방법은 VPA를 `Off`로만 두고, 권고를 보고 사람이 매니페스트를 고치는 것이다. 새싹농장은 이쪽을 골랐다.

## 2. 노드가 모자라면

크기를 정했으니 새벽에 일꾼 여럿을 띄운다. [26장](/study/kubernetes/26-scheduler)에서 통계 잡 셋을 한꺼번에 올렸을 때를 떠올려 보자. 둘은 떴고 하나는 `Pending`에 머물렀다. 이벤트에는 `Insufficient cpu`가 남아 있었다. HPA도 마찬가지다. HPA는 `replicas`를 고칠 뿐 앉을 자리가 있는지는 보지 않는다. 아침에 셋이던 파드를 열로 늘리라고 적어도, 자리가 여섯뿐이면 넷은 기다린다.

서버를 직접 산 회사라면 여기서 한 대를 더 주문한다. 클라우드에서는 노드도 부탁하면 생기는 가상 머신이므로 이 일도 프로그램에 맡길 수 있다. 가장 오래 쓰인 것이 **Cluster Autoscaler**다.

![스케줄러가 자리가 없다고 한 파드를 보고 Cluster Autoscaler가 클라우드에 노드를 부탁해 파드가 앉기까지의 순서](/images/study-kubernetes/30-node-scale-up-light.png)
![스케줄러가 자리가 없다고 한 파드를 보고 Cluster Autoscaler가 클라우드에 노드를 부탁해 파드가 앉기까지의 순서](/images/study-kubernetes/30-node-scale-up-dark.png)

2번이 이 도구의 눈이다. [10초마다](https://github.com/kubernetes-sigs/cluster-autoscaler/blob/main/pkg/FAQ.md) 자리가 없어 기다리는 파드가 있는지 본다. 있으면 곧바로 노드를 부르지 않고 3번에서 먼저 셈해 본다. 노드를 한 대 더하면 이 파드가 앉을 수 있는가. CPU 64개를 달라는 파드처럼 더해 봐야 소용없는 것이면 부르지 않는다. 앉을 수 있으면 클라우드에 한 대를 부탁하고, 노드가 준비되면 [26장](/study/kubernetes/26-scheduler)에서 본 대로 스케줄러가 기다리던 파드를 앉힌다.

노드의 CPU 사용률은 어디에도 나오지 않는다. 스케줄러가 요청의 합으로 자리를 정하니 노드를 늘리는 쪽도 [요청만 본다](https://kubernetes.io/docs/concepts/cluster-administration/node-autoscaling/). 요청을 필요한 것의 네 배로 적어 두면 노드가 텅텅 비어 있는데도 자리가 없다며 새 노드가 생기고, 그만큼 청구서가 는다. 거꾸로 요청을 적지 않은 파드는 어디든 앉을 수 있으므로 노드가 허덕여도 새 노드가 생기지 않는다. 25장에서 잰 숫자가 여기서 돈이 된다.

### 어떤 기계를 부를까

4번의 노드 그룹은 같은 모양의 가상 머신을 묶어 둔 것이다. [52장](/study/kubernetes/52-managed-kubernetes)에 나오는 관리형 노드 그룹이 그 예다. Cluster Autoscaler는 미리 만들어 둔 그룹의 대수만 고친다. CPU 4개짜리 그룹만 만들어 두었다면 늘 4개짜리가 온다. 메모리를 많이 쓰는 통계와 CPU를 쓰는 farm-api를 함께 돌리려면 그룹을 종류마다 만들어 두어야 한다.

**Karpenter**는 그룹을 두지 않는다. 기다리는 파드들의 요청을 모아 보고, 거기에 맞는 기계를 그때그때 골라 부른다. 사람은 어떤 기계까지 괜찮은지 울타리만 적는다.

```yaml
apiVersion: karpenter.sh/v1
kind: NodePool
metadata:
  name: default
spec:
  template:
    spec:
      nodeClassRef:                  # 클라우드마다 다른 설정은 따로 적어 둔다
        group: karpenter.k8s.aws
        kind: EC2NodeClass
        name: default
      requirements:                  # 이 안에서 골라라
        - key: kubernetes.io/arch
          operator: In
          values: [amd64, arm64]
        - key: karpenter.sh/capacity-type
          operator: In
          values: [on-demand]
  limits:
    cpu: "40"                        # 모두 더해 CPU 40개까지만
```

어느 쪽을 쓸지는 대개 클라우드가 정해 준다.

| 견줄 것 | Cluster Autoscaler | Karpenter |
|---|---|---|
| 부르는 단위 | 노드 그룹에 한 대 | 파드에 맞는 기계 |
| 미리 만들 것 | 종류마다 노드 그룹 | 고를 범위 |
| 붙은 클라우드 | 대부분 | AWS, Azure 등 몇 곳 |
| 낡은 노드 바꾸기 | 하지 않는다 | 기본 30일마다 |

어느 것이든 위쪽 울타리를 꼭 적는다. Cluster Autoscaler는 그룹마다 최대 대수, Karpenter는 `limits`다. 앱 하나가 잘못되어 파드를 끝없이 늘리면 노드도 따라 늘고, 막아 주는 것은 이 숫자뿐이다. AWS가 관리해 주는 쿠버네티스인 EKS에 Karpenter를 깔고 `NodePool`을 적는 과정은 [이 글](/posts/infra/2025-09-15-autoscaling)에 있다.

## 3. 줄일 때가 어렵다

아침이 되어 일꾼들이 일을 마쳤다. 새벽에 부른 노드는 돈을 받으며 서 있다. 이제 줄여야 하는데, 더할 때처럼 쉽지 않다. 빈 노드가 새로 와서 다칠 파드는 없지만, 노드를 없애려면 거기 있는 파드를 내보내야 하기 때문이다.

![요청의 합이 40, 40, 35퍼센트인 노드 셋에서 셋째 노드의 파드를 앞의 둘로 옮기고 노드를 지운 모습](/images/study-kubernetes/30-consolidate-light.png)
![요청의 합이 40, 40, 35퍼센트인 노드 셋에서 셋째 노드의 파드를 앞의 둘로 옮기고 노드를 지운 모습](/images/study-kubernetes/30-consolidate-dark.png)

CPU가 2개인 노드 셋에 파드가 듬성듬성 앉아 있다. 셋째 노드의 파드 둘은 앞의 두 노드에도 들어간다. 그러니 주황 테두리의 둘을 옮기면 노드 하나를 없앨 수 있다. 옮긴다고 했지만, 28장에서 본 대로 내보낸 파드는 거기서 끝나고 다른 노드에 새 파드가 뜨는 것이다.

Cluster Autoscaler는 [요청의 합이 절반에 못 미치고](https://github.com/kubernetes-sigs/cluster-autoscaler/blob/main/pkg/FAQ.md), 파드가 모두 다른 노드에 앉을 수 있는 노드를 고른다. 그런 채로 10분이 지나면 새 파드가 앉지 못하게 테인트를 붙이고, 축출 API로 하나씩 내보낸 다음 가상 머신을 없앤다. 10분을 기다리는 까닭은 HPA의 5분과 같다. 방금 없앤 노드를 1분 뒤에 다시 부르는 일을 막으려는 것이다.

Karpenter는 한 걸음 더 나간다. 노드를 없애는 것 말고도, 큰 노드 둘에 남은 파드를 더 싼 노드 하나로 옮겨 담기도 한다. 기본 설정이 꽤 부지런해서 기다리지 않고 합치므로, 파드가 자주 나갔다 들어오는 것이 싫으면 `disruption`의 `consolidateAfter`에 기다릴 시간을 적는다. 합치기와 별개로 노드가 [30일을 넘기면](https://karpenter.sh/docs/concepts/disruption/) 새 노드로 바꾼다. 어느 쪽이든 노드가 언제든 사라질 수 있다고 보고 앱을 만들어야 한다.

### 노드를 붙잡는 파드

새 노드가 며칠째 텅 비다시피 했는데 없어지지 않을 때가 있다. 옮기면 안 되는 파드가 하나라도 있으면 그 노드를 통째로 남겨 두기 때문이다. Cluster Autoscaler가 [옮기지 않는 파드](https://github.com/kubernetes-sigs/cluster-autoscaler/blob/main/pkg/FAQ.md#what-types-of-pods-can-prevent-ca-from-removing-a-node)는 이렇다.

- 빠질 수 있는 수가 0인 PDB에 걸린 파드
- 디플로이먼트나 잡 같은 주인 없이 직접 만든 파드
- 노드의 디스크를 쓰는 파드(`hostPath`, 메모리가 아닌 `emptyDir`)
- 다른 노드에는 앉을 수 없는 파드
- `cluster-autoscaler.kubernetes.io/safe-to-evict: "false"` 애너테이션이 붙은 파드

앞의 둘은 28장과 [12장](/study/kubernetes/12-first-deploy)에서 본 이야기이고, 많이들 놓치는 것은 셋째다. [17장](/study/kubernetes/17-pod)에서 두 컨테이너가 파일을 나누려고 썼던 `emptyDir` 하나만 있어도 노드가 붙잡힌다. 노드를 비우면 거기 적힌 것이 사라지므로 조심하는 것이다. 없어져도 되는 파일이라면 파드에 `safe-to-evict: "true"`를 붙여 알려 준다.

마지막 애너테이션은 거꾸로 일부러 붙이기도 한다. 다섯 시간째 돌고 있는 통계를 노드를 아끼겠다고 내보내면 처음부터 다시 해야 한다. 이런 잡에는 `"false"`를 붙여 끝날 때까지 기다리게 한다. Karpenter에서는 `karpenter.sh/do-not-disrupt: "true"`가 같은 일을 한다.

## 4. 일이 없으면 0까지

세 번째 물음이 남았다. `stats-worker`는 새벽 몇 시간만 바쁘고 나머지 스무 시간은 할 일이 없다. 최소를 하나로 두면 그 하나가 온종일 놀고, 그 파드가 앉은 노드도 줄지 않는다. 29장의 HPA에서 최소를 0으로 적으면 어떨까. 시험 삼아 `farm-api.yaml`의 `minReplicas`를 `0`으로 고쳐 넣어 보았다.

```bash
kubectl apply -f farm-api.yaml
```

```text
deployment.apps/farm-api unchanged
service/farm-api unchanged
The HorizontalPodAutoscaler "farm-api" is invalid: spec.metrics: Forbidden: must specify at least one Object or External metric to support scaling to zero replicas
```

받아 주지 않는다. CPU는 떠 있는 파드에서 재는 값이라, 파드가 0개면 다시 바빠졌는지 알 길이 없다. 0에서 깨어나려면 파드 밖에 있는 것을 봐야 한다. 메시지가 `Object`나 `External` 지표를 하나는 적으라고 하는 까닭이다. 그런 지표만 있으면 HPA도 [1.37부터 0까지 줄인다](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/#scaling-to-and-from-zero). 하지만 29장에서 본 것처럼 그 지표를 가져다줄 어댑터가 있어야 한다. 고친 줄은 `3`으로 되돌려 둔다.

어댑터 노릇과 0에서 깨우는 일을 함께 해 주는 것이 **KEDA**(Kubernetes Event-driven Autoscaling)다. 메시지 큐, 데이터베이스, 시각표처럼 볼 수 있는 곳이 수십 가지다. 새싹농장의 할 일은 farm-db의 표에 쌓이니 PostgreSQL을 본다.

```yaml
# stats-worker-scaler.yaml
apiVersion: keda.sh/v1alpha1
kind: ScaledObject
metadata:
  name: stats-worker
spec:
  scaleTargetRef:
    name: stats-worker           # 이 디플로이먼트의 수를 고친다
  minReplicaCount: 0             # 할 일이 없으면 0
  maxReplicaCount: 10
  triggers:
    - type: postgresql
      metadata:
        host: farm-db.farm.svc.cluster.local
        port: "5432"
        userName: farm
        dbName: farm
        sslmode: disable
        query: "SELECT count(*) FROM stats_queue WHERE done_at IS NULL"
        targetQueryValue: "20"   # 스무 건마다 하나
      authenticationRef:
        name: farm-db            # 비밀번호는 시크릿에서
---
apiVersion: keda.sh/v1alpha1
kind: TriggerAuthentication
metadata:
  name: farm-db
spec:
  secretTargetRef:
    - parameter: password
      name: farm-db              # 21장의 시크릿
      key: password
```

새벽 세 시에 할 일 130건이 쌓였다고 하자. KEDA는 [30초마다](https://keda.sh/docs/2.21/reference/scaledobject-spec/) 이 질의를 던지다가 0보다 큰 수를 보고 일꾼을 하나 깨운다. 여기까지가 KEDA가 직접 하는 일이다. 하나에서 여럿으로 늘리는 일은 KEDA가 만들어 둔 HPA가 맡는다. 130 ÷ 20 = 6.5를 올려 일곱으로 고친다. 일이 다 끝나 질의가 0을 돌려주면 5분을 더 기다렸다가 0으로 줄인다. 노드에 남은 파드가 없으면 3절의 도구가 그 노드도 거둬 간다.

속에서 HPA를 만들어 쓰므로, 같은 디플로이먼트에 손으로 만든 HPA를 또 붙이지 않는다. 비밀번호를 `ScaledObject`에 그대로 적은 예제도 피한다. 시크릿을 가리키게 하면 이 파일을 그대로 Git에 올릴 수 있다. 깔기 전에는 KEDA가 [시험해 본 쿠버네티스의 판](https://keda.sh/docs/2.21/operate/cluster/#kubernetes-compatibility)에 우리 클러스터가 드는지도 확인한다.

### 시각을 보고 미리 늘리기

볼 수 있는 것에는 시각도 있다. 29장에서 HPA는 부하가 온 뒤에야 움직였다. 모종 철의 아침 아홉 시처럼 언제 올지 아는 부하라면 십 분 먼저 늘려 두는 편이 낫다. farm-api의 HPA를 지우고 `ScaledObject`로 바꾼다면 이렇게 적는다.

```yaml
  minReplicaCount: 3             # 29장에서 정한 바닥
  maxReplicaCount: 10
  triggers:
    - type: cron
      metadata:
        timezone: Asia/Seoul
        start: 50 8 * * *        # 8시 50분부터
        end: 0 11 * * *          # 11시까지
        desiredReplicas: "6"     # 적어도 여섯
    - type: cpu
      metricType: Utilization
      metadata:
        value: "70"
```

29장에서 본 대로 여럿을 적으면 가장 큰 쪽을 따른다. 그래서 8시 50분부터는 한가해도 여섯이고, 그보다 바빠지면 CPU를 보고 더 늘린다. 29장에서 끈 여덟 시 오십 분의 알람이 하던 일을 `cron`의 네 줄이 한다.

::: warning 손님이 기다리는 앱은 0으로 두지 않는다
0개일 때 들어온 HTTP 요청은 받을 파드가 없어 실패한다. 깨어나는 데도 질의를 기다리는 시간과 파드가 뜨는 시간을 더해 수십 초가 걸린다. 할 일이 표나 큐에 남아 있어 늦게 시작해도 되는 앱에만 0을 쓴다. farm-api는 29장에서 정한 셋이 바닥이다.
:::

## 5. 넷을 함께 쓰는 그림

29장의 HPA까지 네 도구가 나왔다. 보는 것도 바꾸는 것도 저마다 달라서, 서로 갈아 쓰는 것이 아니라 겹쳐 쓴다.

![HPA, KEDA, VPA, 노드 자동 확장이 저마다 보는 것과 바꾸는 것을 줄마다 이은 그림](/images/study-kubernetes/30-four-scalers-light.png)
![HPA, KEDA, VPA, 노드 자동 확장이 저마다 보는 것과 바꾸는 것을 줄마다 이은 그림](/images/study-kubernetes/30-four-scalers-dark.png)

이어지는 자리는 주황 선 하나다. 위의 둘이 파드를 늘렸는데 앉을 자리가 없으면, 그 `Pending`이 맨 아랫줄을 깨운다. 노드를 늘리는 도구에 "아침에 바쁘니 노드를 더하라"고 따로 말할 필요가 없는 까닭이다.

대신 시간이 더해진다. 부하가 몰린 때부터 HPA가 알아채고 파드를 늘리는 데 수십 초, 노드가 모자란 것을 알아채는 데 10초 남짓, 가상 머신이 켜져 노드가 되는 데 [몇 분](https://github.com/kubernetes-sigs/cluster-autoscaler/blob/main/pkg/FAQ.md)이다. 모두 더하면 5분쯤 걸리는 일이 흔하다. 앞의 수십 초는 목표를 낮게 잡아 버텼지만 5분은 그렇게 버티기 어렵다.

이 틈은 미리 자리를 맡아 두어 메운다. 28장에서 우선순위가 낮은 파드는 급한 파드가 오면 자리를 내주었다. 이것을 거꾸로 써서, 아무 일도 하지 않고 자리만 차지하는 파드를 [낮은 우선순위로 띄워 둔다](https://kubernetes.io/docs/tasks/administer-cluster/node-overprovisioning/). 아침에 farm-api가 늘면 이 파드를 밀어내고 곧바로 앉는다. 밀려난 파드는 `Pending`이 되고, 그것을 본 Cluster Autoscaler가 새 노드를 부른다. 손님이 기다리던 5분을 자리만 맡던 파드가 대신 기다리는 셈이다. 늘 빈자리만큼 값을 내는 방법이므로, 시각을 아는 부하라면 4절의 cron이 먼저다.

이때 우선순위를 무턱대고 낮게 적으면 안 된다. Cluster Autoscaler는 [-10보다 낮은 파드](https://github.com/kubernetes-sigs/cluster-autoscaler/blob/main/pkg/FAQ.md#how-does-cluster-autoscaler-work-with-pod-priority-and-preemption)를 자리가 남을 때만 도는 것으로 보고, 그런 파드가 기다려도 노드를 부르지 않는다. 28장의 `farm-batch`가 마침 -10이니, 그때 지운 `priority.yaml`을 다시 넣어 쓰면 된다. -1000으로 적으면 자리만 내주고 새 노드는 오지 않는다.

어디서부터 시작할지도 이 그림이 알려 준다. HPA의 사용률도 노드의 자리도 요청으로 셈하므로, 요청이 어림이면 둘 다 어긋난다. 그러니 먼저 재서 요청을 적고, 손님을 받는 앱에 HPA를 켠다. 그래서 `Pending`이 생기기 시작하면 노드를 맡긴다. 밀린 일을 처리하는 앱이 생기면 그때 KEDA를 더한다. VPA는 `Off`로 켜 두고 첫 단계의 숫자를 다시 볼 때 쓴다.

다음 장부터는 파드 셋을 놓고 네트워크를 따라간다. 수가 저절로 바뀌면 화면을 맞춰 보기 어려우니 노트북에서는 HPA를 떼어 둔다. `farm-api.yaml`에서 HPA를 적은 부분을 지우고 `replicas: 3`을 되살린 다음 넣는다. 15장에서 본 것처럼 파일에서 지웠다고 클러스터의 HPA가 사라지지는 않으므로 따로 지운다.

```bash
kubectl delete hpa farm-api
kubectl apply -f farm-api.yaml
```

::: tip 핵심 정리
- HPA와 KEDA는 파드의 수를, VPA는 파드의 크기를, Cluster Autoscaler와 Karpenter는 노드의 수를 바꾼다.
- VPA는 `Off`로 권고만 받는 데서 시작한다. HPA와 같은 값을 보게 하지 않는다.
- 노드는 사용률이 아니라 자리가 없어 `Pending`인 파드를 보고 늘어난다. 셈하는 바탕은 요청이다.
- 줄일 때는 파드를 내보내야 한다. PDB, 주인 없는 파드, `emptyDir`, 애너테이션이 노드를 붙잡는다.
- 0개에서 깨어나려면 파드 밖의 값을 봐야 한다. KEDA가 밀린 일이나 시각을 보고 깨운다. 손님이 기다리는 앱은 0으로 두지 않는다.
- 노드까지 늘어나면 5분쯤 걸린다. 시각을 알면 미리 늘리고, 모르면 낮은 우선순위의 파드로 자리를 맡아 둔다.
:::

## 문제로 확인하기

::: quiz 확인
클라우드의 노드 넷이 모두 CPU 사용률 90퍼센트를 넘겼다. Cluster Autoscaler가 켜져 있는데 노드는 늘지 않고, `kubectl get pods -A`를 보니 모든 파드가 `Running`이다. 까닭은 무엇인가?

1. 사용률이 90퍼센트를 10분 넘게 유지해야 노드를 늘린다
2. 자리가 없어 기다리는 파드가 없으므로 늘릴 까닭이 없다고 본다
3. PodDisruptionBudget이 노드를 늘리는 것을 막고 있다
4. HPA가 켜져 있으면 Cluster Autoscaler는 움직이지 않는다

답: 2

Cluster Autoscaler는 `Pending`인 파드만 본다. 요청을 실제보다 작게 적었거나 아예 적지 않으면, 파드가 모두 앉은 채로 노드만 바빠진다. 25장의 방법으로 재서 요청을 올리면, 다시 앉히는 과정에서 자리가 모자란 파드가 생기고 그때 노드가 는다.

10분은 줄일 때 기다리는 시간이다. PDB도 파드를 내보내는 일, 곧 노드를 줄일 때만 끼어든다.
:::

::: quiz 확인
아래 `ScaledObject`가 붙은 디플로이먼트가 있다. 지금 표에는 처리하지 않은 일이 90건 있다. 일꾼은 몇 개까지 늘어나는가?

```yaml
  minReplicaCount: 0
  maxReplicaCount: 5
  triggers:
    - type: postgresql
      metadata:
        query: "SELECT count(*) FROM stats_queue WHERE done_at IS NULL"
        targetQueryValue: "15"
```

답: 5 | 5개 | 다섯

90 ÷ 15 = 6이지만 `maxReplicaCount`가 5라서 다섯에서 멈춘다. 일을 처리해 60건 아래로 내려가면 넷이면 되지만 HPA는 5분을 지켜본 뒤에 줄인다. 모두 끝나 0건이 되면 KEDA가 5분을 더 기다렸다가 0으로 줄인다.
:::

::: quiz 확인
새벽에 늘어난 노드 하나가 낮이 되어도 없어지지 않는다. 그 노드의 요청의 합은 12퍼센트이고, 다른 노드에는 자리가 넉넉하다. 데몬셋을 빼고 남은 파드는 넷이다. 노드를 붙잡고 있는 것은 무엇인가?

1. 디플로이먼트가 만든 `farm-web`. PDB의 `ALLOWED DISRUPTIONS`는 1이다
2. 잡이 만든 `field-stats`. 이미 `Completed`다
3. 디플로이먼트가 만든 `report`. 두 컨테이너가 `emptyDir`로 파일을 나눈다
4. 디플로이먼트가 만든 `farm-api`. 설정을 컨피그맵 볼륨으로 받는다

답: 3

`emptyDir`은 노드의 디스크에 적히고 파드가 나가면 사라진다. Cluster Autoscaler는 그런 파드를 옮기지 않으므로 노드가 통째로 남는다. 없어져도 되는 파일이면 `cluster-autoscaler.kubernetes.io/safe-to-evict: "true"`를 붙이거나, `emptyDir`의 `medium`을 `Memory`로 바꾼다.

컨피그맵과 시크릿 볼륨은 노드에 남길 것이 없어 걸리지 않는다. PDB도 하나가 빠질 수 있으면 막지 않는다.
:::

## 다음 챕터

[파드의 주소와 CNI](/study/kubernetes/31-pod-network)에서는 자리를 잡은 파드들이 서로 어떻게 말을 주고받는지로 넘어간다. 노드가 달라도 파드의 주소로 바로 닿는 길을 직접 따라가 본다.
