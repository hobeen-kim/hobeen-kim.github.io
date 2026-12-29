---
title: "관리형 쿠버네티스"
description: "손으로 돌보던 컨트롤 플레인을 클라우드에 맡기면 무엇이 사라지고 무엇이 남는지 본다. EKS를 예로 노드를 맡기는 정도, 노트북의 매니페스트에서 고칠 줄, 한 달 값이 새는 곳을 따라간다."
date: 2026-12-24
tags: [쿠버네티스, 관리형 쿠버네티스, EKS, Auto Mode, Fargate, 클라우드 비용]
prev: /study/kubernetes/51-certificates-access
next: /study/kubernetes/53-helm
---

# 관리형 쿠버네티스

## 면접 질문

::: details Q1. (기본) 관리형 쿠버네티스에 맡기면 무엇이 사라지고 무엇이 남는가?
컨트롤 플레인을 돌보는 일이 사라진다. API 서버와 etcd를 여러 대로 띄우고, 고장 난 것을 바꾸고, etcd를 백업하는 일을 클라우드 회사가 한다. 판을 올리는 일은 때를 정하는 것만 남는다. 앱과 권한과 네트워크 폴리시는 그대로 내 몫이고, 노드와 애드온은 고른 방식에 따라 다르다. 클라우드가 etcd를 백업한다고 해서 내가 실수로 지운 네임스페이스를 되살려 주지는 않으므로, 매니페스트는 Git에 두고 볼륨은 따로 백업한다.
:::

::: details Q2. (기본) 관리형 노드 그룹, Auto Mode, Fargate는 무엇이 다른가?
노드를 얼마나 맡기느냐가 다르다. 관리형 노드 그룹에서는 노드가 내 계정의 가상 머신이고, 몇 대를 둘지와 언제 새 이미지로 바꿀지를 내가 정한다. Auto Mode는 노드를 고르고 늘리고 고치는 일까지 AWS가 하고, 그 대신 EC2 값의 12%쯤을 더 받는다. Fargate는 파드마다 작은 가상 머신을 하나씩 줘서 노드가 아예 보이지 않지만 데몬셋과 EBS 디스크를 쓰지 못한다. 돌볼 사람이 적으면 Auto Mode, 노드에 손을 대야 하면 관리형 노드 그룹이 출발점이다.
:::

::: details Q3. (심화) CPU와 메모리가 남는데 EKS의 파드가 `Pending`에 걸려 있다. 무엇을 의심하는가?
노드가 달 수 있는 IP 주소의 수다. EKS의 파드는 VPC의 진짜 주소를 하나씩 쓰므로, 노드 하나에 올릴 수 있는 파드 수가 인스턴스의 크기로 정해진다. t3.medium이면 17개가 끝이다. `kubectl describe pod`의 이벤트에 `Too many pods`가 보이면 이 경우다. 더 큰 노드를 쓰거나, 노드를 늘리거나, 주소를 묶음으로 받게 설정한다.
:::

::: details Q4. (심화) 노트북의 kind에서 돌던 매니페스트를 EKS로 옮긴다. 무엇을 고쳐야 하는가?
디플로이먼트와 컨피그맵은 그대로 두고, 쿠버네티스가 바깥과 만나는 자리만 고친다. 이미지는 노드가 받아 갈 레지스트리의 주소로 바꾼다. 손님에게 여는 서비스나 인그레스에는 로드밸런서의 애너테이션을 단다. PVC가 쓸 스토리지클래스를 만들고 디스크 드라이버에 권한을 준다. AWS를 부르는 파드에는 열쇠를 넣는 대신 서비스 어카운트에 IAM 역할을 잇는다.
:::

::: details Q5. (심화) 클러스터의 한 달 값이 생각보다 많이 나왔다. 어디부터 보는가?
지원 기간이 지난 판을 쓰고 있지 않은지부터 본다. 그러면 컨트롤 플레인 값이 여섯 배가 된다. 그다음은 컨트롤 플레인의 둘레다. 자원 요청을 크게 적어 반쯤 빈 노드, 서비스마다 하나씩 생긴 로드밸런서, NAT 게이트웨이를 지나 밖에서 받는 이미지, 가용 영역을 넘나드는 앱 사이의 통신을 차례로 본다. 아무도 쓰지 않는 개발용 클러스터가 켜져 있는 일도 흔하다.
:::

::: info 학습 목표
- 컨트롤 플레인을 맡겼을 때 사라지는 일과 남는 일을 나눠 설명할 수 있다.
- 관리형 노드 그룹, Auto Mode, Fargate 가운데 하나를 까닭을 대며 고를 수 있다.
- 노트북에서 돌던 매니페스트를 클라우드에 올릴 때 고쳐야 하는 줄을 짚을 수 있다.
- 작은 클러스터의 한 달 값을 항목별로 계산하고, 값이 새는 곳을 찾을 수 있다.
:::

::: tip 시작하기 전에
kind에서 친 명령의 출력은 실제로 돌린 것이다. EKS 쪽의 설정 파일과 명령은 계정에 접속해 돌려 보지 않았고 [EKS 사용자 안내서](https://docs.aws.amazon.com/eks/latest/userguide/what-is-eks.html)의 모양을 따랐다. [40장](/study/kubernetes/40-pv-pvc)의 스토리지클래스와 [44장](/study/kubernetes/44-service-accounts)의 서비스 어카운트를 먼저 읽는다.
:::

소라는 네 장에 걸쳐 클러스터를 손으로 돌봤다. 컨트롤 플레인을 세우고, 판을 올리고, etcd를 떠 두고, 인증서의 만료일을 챙겼다. 적어 놓고 보니 그 가운데 민지의 화면을 낫게 한 일은 하나도 없었다. 새싹농장이 파는 것은 작업 기록을 적는 앱이지 쿠버네티스가 아니다. 이 일을 할 줄 아는 사람이 소라뿐이라는 것도 마음에 걸린다. 소라가 쉬는 날 etcd가 멈추면 되살릴 사람이 없다.

클라우드 회사는 이 일을 대신해 준다. 컨트롤 플레인을 맡아 돌려 주는 쿠버네티스를 **관리형 쿠버네티스**(managed Kubernetes)라고 한다. AWS의 EKS, 구글의 GKE, 마이크로소프트의 AKS가 널리 쓰인다. 이 장은 EKS를 예로 들어, 맡기면 무엇이 사라지고 무엇이 남는지 가려 본다. 그런 다음 노트북에서 돌던 매니페스트를 그대로 올려도 되는지, 한 달에 얼마가 드는지를 따져 본다.

## 1. 맡기면 사라지는 일과 남는 일

무엇을 맡긴다는 것인지 보려면, 지금 클러스터에서 쿠버네티스가 스스로 쓰는 프로그램부터 다시 본다. 출력에서 같은 것이 여럿이면 하나만 남겼다.

```bash
kubectl get pods -n kube-system
```

```text
NAME                                            READY   STATUS    …
coredns-559f6c778d-mq64v                        1/1     Running   …
etcd-saessak-control-plane                      1/1     Running   …
kindnet-57g6l                                   1/1     Running   …
kube-apiserver-saessak-control-plane            1/1     Running   …
kube-controller-manager-saessak-control-plane   1/1     Running   …
kube-proxy-6zgql                                1/1     Running   …
kube-scheduler-saessak-control-plane            1/1     Running   …
…
```

이름이 `saessak-control-plane`으로 끝나는 넷이 [13장](/study/kubernetes/13-cluster-components)에서 본 컨트롤 플레인의 부품이다. EKS에서 같은 명령을 치면 이 네 줄이 나오지 않는다. 사라진 것이 아니라 AWS가 자기 쪽에서 돌리고 있어서 우리에게 보이지 않을 뿐이다. API 서버는 적어도 둘, etcd는 셋이 가용 영역 셋에 나뉘어 돌고, 하나가 고장 나면 [AWS가 새것으로 바꾼다](https://docs.aws.amazon.com/eks/latest/userguide/eks-architecture.html). 가용 영역은 한 리전(서울처럼 클라우드가 자리 잡은 지역) 안에서 전원과 네트워크를 따로 쓰는 데이터센터 묶음이다. 소라가 받는 것은 API 서버의 주소 하나이고, kubectl도 매니페스트도 쓰던 그대로 쓴다.

지난 네 장에서 하던 일이 누구에게 가는지 적어 보면 맨 위의 두 줄이 통째로 빠진다.

| 하던 일 | 직접 세웠을 때 | EKS에 맡겼을 때 |
|---|---|---|
| API 서버와 etcd를 띄우고 고치기 | 내가 | AWS가 |
| etcd 백업, 컨트롤 플레인의 인증서 | 내가 | AWS가 |
| 컨트롤 플레인의 판 올리기 | 내가 | 때는 내가, 일은 AWS가 |
| 노드의 운영체제와 kubelet | 내가 | 3절에서 고르기 나름 |
| CNI, CoreDNS, kube-proxy의 판 | 내가 | 내가(3절의 Auto Mode를 고르면 AWS가) |
| 앱, 권한, 네트워크 폴리시 | 내가 | 내가 |

새벽에 소라를 깨울 일 가운데 가장 무거운 것이 위의 두 줄에 모여 있었으니 맡길 만하다. 덤으로 얻는 것도 있다. [47장](/study/kubernetes/47-supply-chain-secrets)에서 본 대로 직접 세운 클러스터의 etcd에는 시크릿이 원래 글자 그대로 들어가지만, EKS는 저장할 때의 암호화를 [처음부터 켜 둔다](https://docs.aws.amazon.com/eks/latest/userguide/envelope-encryption.html).

### AWS의 백업은 내 실수를 되돌려 주지 않는다

표에서 오해하기 쉬운 것은 둘째 줄이다. AWS가 뜨는 etcd 백업은 컨트롤 플레인이 고장 났을 때 AWS가 쓰는 것이다. 소라가 문맥을 착각해 `kubectl delete namespace farm`을 쳤다면, 컨트롤 플레인에게 그것은 고장이 아니라 제대로 처리한 요청이다. 되돌려 달라고 할 곳이 없다. 그래서 매니페스트를 Git에 두는 일([55장](/study/kubernetes/55-gitops))과 볼륨을 백업하는 일([41장](/study/kubernetes/41-csi-snapshot))은 맡긴 뒤에도 그대로 내 몫이다.

로그도 미리 챙겨야 한다. 컨트롤 플레인의 로그는 [기본으로 꺼져 있다](https://docs.aws.amazon.com/eks/latest/userguide/control-plane-logs.html). 누가 시크릿을 읽었는지 나중에 찾아보려면 감사 로그(`audit`)를 미리 켜 둔다. 사고가 난 다음에 켜면 그 앞의 일은 남아 있지 않다.

### 판 올리기는 때를 정하는 일이 남는다

49장에서 한 단계씩 하던 일은 명령 하나로 줄어든다. 하지만 언제 올릴지는 여전히 소라가 정한다. EKS는 판마다 14개월을 지원하고, 그 뒤 12개월은 [값을 더 받으면서 지원한다](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html). 1.37이라면 앞의 기간이 2027년 12월 1일에 끝난다. 가만히 두면 값을 더 내는 기간으로 저절로 넘어가는데, 얼마나 더 내는지는 5절에서 본다.

컨트롤 플레인을 올려도 노드와 애드온은 따라 올라가지 않는다. 애드온(add-on)은 표의 CNI, CoreDNS, kube-proxy처럼 클러스터에 얹어 쓰는 부품이다. 한 판씩 올리고, 그다음 노드와 애드온을 올리는 순서는 [49장](/study/kubernetes/49-upgrade-drain)과 같다. EKS가 하나 더해 준 것은 물러설 길이다. 올린 뒤 [7일 안이면 앞의 판으로 되돌릴 수 있다](https://docs.aws.amazon.com/eks/latest/userguide/rollback-cluster.html).

새 판이 나오자마자 쓸 수 있는 것은 아니다. 1.38은 2026년 12월 16일에 나왔지만, 이 글을 쓰는 12월 말의 EKS에는 1.37까지만 있다. API 서버의 옵션을 손으로 고치거나 etcd에 직접 들어가는 일도 이제 할 수 없다. 이런 것이 꼭 필요한 곳만 48장의 길로 간다.

## 2. EKS로 본 클러스터의 모습

12장에서 노트북의 클러스터는 `cluster.yaml` 하나로 만들었다. EKS에도 닮은 도구가 있다. eksctl은 이런 파일을 읽어 클러스터와 그 둘레의 네트워크를 만들어 준다.

```yaml
# eks-cluster.yaml
apiVersion: eksctl.io/v1alpha5
kind: ClusterConfig
metadata:
  name: saessak
  region: ap-northeast-2      # 서울
  version: "1.37"
managedNodeGroups:
  - name: workers
    instanceType: t3.medium   # vCPU 둘, 메모리 4GiB
    desiredCapacity: 2        # 노드 두 대
```

```bash
eksctl create cluster -f eks-cluster.yaml
```

12장의 파일과 견주면 `role: control-plane`이라고 적은 줄이 없다. 컨트롤 플레인은 부탁하지 않아도 딸려 오고, 우리가 고르는 것은 노드뿐이다. 다 만들어지면 클러스터는 두 회사의 땅에 걸쳐 선다.

![AWS가 돌보는 컨트롤 플레인과 새싹농장의 VPC에 있는 노드가 ENI로 이어지고, 손님은 로드밸런서로 들어오는 모습](/images/study-kubernetes/52-eks-map-light.png)
![AWS가 돌보는 컨트롤 플레인과 새싹농장의 VPC에 있는 노드가 ENI로 이어지고, 손님은 로드밸런서로 들어오는 모습](/images/study-kubernetes/52-eks-map-dark.png)

위쪽은 AWS의 땅이고, 아래쪽은 새싹농장의 **VPC**다. VPC는 클라우드 안에 울타리를 친 내 네트워크이고, 그것을 가용 영역마다 나눈 조각을 서브넷이라고 한다. 노드는 서브넷에 선 가상 머신이다. AWS는 가상 머신을 EC2 인스턴스라고 부르고, `t3.medium`은 그 크기의 이름이다. 손님의 요청은 로드밸런서를 거쳐 이 안의 파드로 곧장 들어가므로, 위쪽을 지나지 않는다. 컨트롤 플레인이 잠깐 멈추더라도 떠 있는 앱은 계속 답한다는 13장의 이야기가 여기서도 그대로 통한다.

두 땅을 잇는 것은 AWS가 내 서브넷에 꽂아 두는 네트워크 카드다. ENI(Elastic Network Interface)라고 하며 클러스터마다 [둘에서 넷](https://docs.aws.amazon.com/eks/latest/userguide/network-reqs.html)이 생긴다. `kubectl logs`와 `kubectl exec`은 API 서버가 노드의 kubelet에게 거꾸로 거는 연결인데, 그 길이 이 카드를 지난다. 그래서 클라우드의 방화벽 규칙인 보안 그룹이 이 길을 막으면, 앱은 멀쩡한데 로그만 안 보이는 일이 생긴다.

소라의 kubectl이 찾아가는 문도 살펴 둔다. API 서버의 주소는 [기본으로 인터넷에 열려 있다](https://docs.aws.amazon.com/eks/latest/userguide/cluster-endpoint.html). 들어오려면 신분을 확인받아야 하지만 문 자체는 누구에게나 보인다. 운영에 쓸 클러스터라면 회사의 주소에서만 닿게 좁히거나, VPC 안쪽의 문만 남기고 바깥 문을 닫는다.

## 3. 노드를 맡기는 정도

컨트롤 플레인을 맡겼어도 노드 두 대는 아직 소라의 것이다. 운영체제에 구멍이 나면 고쳐야 하고, 모종 철 아침에는 늘려야 한다. 이것까지 맡길 수 있을까. EKS에서 흔히 고르는 길은 셋이고, 어디까지 맡기느냐가 다르다.

![직접 세운 클러스터, 관리형 노드 그룹, Auto Mode, Fargate에서 앱부터 컨트롤 플레인까지 누가 맡는지 나눈 표](/images/study-kubernetes/52-node-options-light.png)
![직접 세운 클러스터, 관리형 노드 그룹, Auto Mode, Fargate에서 앱부터 컨트롤 플레인까지 누가 맡는지 나눈 표](/images/study-kubernetes/52-node-options-dark.png)

왼쪽은 모두 내 몫이고, 오른쪽으로 갈수록 AWS의 칸이 아래에서부터 차오른다. 맨 윗줄의 앱만은 어느 길을 골라도 내 몫으로 남는다.

**관리형 노드 그룹**(managed node group)은 앞의 `eks-cluster.yaml`이 고른 방식이다. 같은 모양의 가상 머신 몇 대를 한 묶음으로 다룬다. 노드는 내 계정에 있어 들어가 볼 수도 있고, 웃돈 없이 가상 머신의 값만 낸다. 구멍을 메운 새 이미지는 AWS가 만들어 주지만 [그것으로 갈아 끼우는 일은 내가 시작한다](https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html). 시작하면 새 노드를 띄우고 옛 노드를 비우는 49장의 순서를 AWS가 대신 밟고, 이때는 PodDisruptionBudget도 지킨다. 다만 노드의 수를 줄이거나 가용 영역 사이의 균형을 맞출 때는 지키지 않으니, 노드를 줄이는 시각은 가려서 한다. 노드를 저절로 늘리고 줄이려면 [30장](/study/kubernetes/30-vpa-node-autoscaling)의 Cluster Autoscaler나 Karpenter를 따로 깐다.

**Auto Mode**는 그 일까지 가져간다. `eks-cluster.yaml`에서 `managedNodeGroups` 대신 아래 두 줄을 적으면 켜진다.

```yaml
autoModeConfig:
  enabled: true
```

자리를 못 찾은 파드가 생기면 AWS가 알맞은 노드를 골라 띄우고, 비면 치운다. CNI와 CoreDNS, 로드밸런서와 디스크를 만드는 부품도 들어 있다. 그래서 컨트롤 플레인의 판을 올리면 [노드와 이 부품들까지 AWS가 따라 올려 준다](https://docs.aws.amazon.com/eks/latest/userguide/auto-upgrade.html). 하지만 노드에는 [SSH로 들어갈 수 없고, 노드 하나는 길어야 21일을 산다](https://docs.aws.amazon.com/eks/latest/userguide/automode.html). 새 이미지로 갈아 끼우려고 일부러 바꾸는 것이다. 파드가 21일에 한 번은 옮겨 다닌다는 말이므로, 하던 요청을 마치고 꺼지는 앱이라야 편하다. [18장](/study/kubernetes/18-pod-lifecycle)의 끝내는 순서와 [28장](/study/kubernetes/28-priority-eviction)의 PodDisruptionBudget이 여기서 쓸모를 드러낸다. 맡기는 값으로는 인스턴스 값의 12%쯤을 더 낸다.

**Fargate**에는 노드가 없다. 파드 하나마다 작은 가상 머신을 하나씩 내주고, 거기에 잡아 준 CPU와 메모리로 값을 매긴다. 커널을 다른 파드와 나누지 않으므로 격리도 가장 세다. 노드가 없으니 [노드에 기대던 것도 못 쓴다](https://docs.aws.amazon.com/eks/latest/userguide/fargate.html). 데몬셋이 뜨지 않아 로그 모으는 프로그램은 파드마다 사이드카로 넣어야 하고, EBS 디스크도 붙일 수 없다. 값에도 함정이 하나 있다. 끝난 잡의 파드를 지우지 않으면 값이 계속 나간다. `field-stats` 같은 배치를 Fargate에서 돌린다면 [24장](/study/kubernetes/24-job-cronjob)의 `ttlSecondsAfterFinished`로 끝난 것을 치우게 한다.

셋은 한 클러스터에 섞어 쓸 수도 있다. 소라처럼 혼자 돌본다면 Auto Mode부터 보는 편이 낫다. 노드 두 대 값의 12%는 한 달에 $9쯤이고, 그 돈으로 소라의 새벽을 산다. 노드에 특별한 부품을 깔아야 하거나 들어가서 들여다봐야 한다면 관리형 노드 그룹을 고른다. Fargate는 남의 코드를 돌리는 것처럼 커널을 나누면 안 되는 일이 따로 있을 때 꺼낸다.

## 4. 노트북의 매니페스트를 그대로 올리면

이제 `farm-api.yaml`을 새 클러스터에 넣는다고 하자. 디플로이먼트와 서비스는 거의 그대로 통한다. 고칠 것은 이미지 이름이다. EKS의 노드는 `kind load`로 넣어 줄 수 없으므로, 레지스트리에 올리고 `registry.saessak.example/farm-api:1.0`처럼 주소까지 적는다. 그다음부터 걸리는 곳은 쿠버네티스가 바깥과 만나는 네 자리다.

### 파드의 주소: 노드가 비어 있는데 자리가 없다

노트북의 노드가 파드를 몇 개까지 받는지 물어본다.

```bash
kubectl get nodes -o custom-columns=NAME:.metadata.name,PODS:.status.allocatable.pods
```

```text
NAME                    PODS
saessak-control-plane   110
saessak-worker          110
saessak-worker2         110
```

110은 쿠버네티스의 기본값이다. t3.medium으로 만든 EKS의 노드에서는 이 자리에 17이 나온다. [31장](/study/kubernetes/31-pod-network)의 CNI는 클러스터 안에서만 통하는 주소를 파드에 붙였지만, EKS의 CNI는 VPC의 진짜 주소를 붙이기 때문이다. 덕분에 파드는 같은 VPC의 데이터베이스와 곧바로 통한다. 그 대신 노드 한 대가 달 수 있는 주소의 수가 파드 수의 천장이 된다. 인스턴스마다 꽂을 수 있는 네트워크 카드의 수와 카드 한 장이 갖는 주소의 수가 정해져 있어서, [천장은 셈으로 나온다](https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html).

```text
카드 수 × (카드마다 주소 - 1) + 2

t3.medium: 3 × (6 - 1) + 2 = 17
```

끝의 2는 노드의 주소를 그대로 쓰는 CNI와 kube-proxy의 몫이다. CoreDNS와 로그 모으는 데몬셋도 자리를 쓰니 앱에 돌아가는 것은 열다섯보다 적다. 천장에 닿으면 CPU와 메모리가 남아도 다음 파드는 `Too many pods`라는 까닭과 함께 `Pending`에 머문다([26장](/study/kubernetes/26-scheduler)). t3.large면 35개까지 받고, 주소를 하나씩이 아니라 [묶음으로 받게](https://docs.aws.amazon.com/eks/latest/userguide/cni-increase-ip-addresses.html) 설정하면 더 늘어난다.

서브넷도 넉넉해야 한다. `10.0.1.0/24` 서브넷에는 주소가 256개 있지만 [AWS가 다섯을 떼어 놓아](https://docs.aws.amazon.com/vpc/latest/userguide/subnet-sizing.html) 251개를 쓴다. 이것을 파드와 노드와 로드밸런서가 나눠 쓰고, 새 판을 올리는 동안에는 옛 파드와 새 파드가 함께 뜬다.

### 로드밸런서: 이번에는 정말 생긴다

[33장](/study/kubernetes/33-nodeport-loadbalancer)에서 `type: LoadBalancer`로 만든 서비스는 처음에 `<pending>`에 멈춰 있었다. 주소를 만들어 줄 쪽이 없어서, 노트북에서는 따로 띄운 도구로 흉내 냈다. EKS에서는 AWS Load Balancer Controller가 그 일을 한다. 이것을 깔면 `LoadBalancer` 서비스에는 NLB가, 인그레스와 게이트웨이 API의 `Gateway`에는 ALB가 [하나씩 생긴다](https://docs.aws.amazon.com/eks/latest/userguide/aws-load-balancer-controller.html). NLB는 연결을, ALB는 HTTP의 주소와 경로를 보고 넘기는 로드밸런서다.

그런데 생기고도 손님이 못 들어올 때가 있다. NLB는 [기본이 VPC 안쪽용](https://docs.aws.amazon.com/eks/latest/userguide/network-load-balancing.html)이어서, 바깥에 열려면 서비스에 애너테이션을 단다.

```yaml
metadata:
  name: farm-web
  annotations:
    service.beta.kubernetes.io/aws-load-balancer-scheme: internet-facing
```

이런 줄은 클라우드마다 다르다. 매니페스트를 다른 클라우드로 옮길 때 가장 많이 고치게 되는 것이 이 애너테이션들이다.

### 디스크: 맡아 줄 스토리지클래스가 없다

`farm-db`의 PVC에는 어떤 디스크를 달라는 말이 없다. 노트북에서는 그래도 디스크가 나왔다.

```bash
kubectl get storageclass
```

```text
NAME                 PROVISIONER             …   VOLUMEBINDINGMODE      …
standard (default)   rancher.io/local-path   …   WaitForFirstConsumer   …
```

이름 옆의 `(default)`가 답이다. 스토리지클래스를 적지 않은 PVC를 이것이 맡아 주었다. EKS에서는 이 표시가 붙은 것이 있는지부터 확인한다. Auto Mode만 해도 [스토리지클래스를 만들어 주지 않는다](https://docs.aws.amazon.com/eks/latest/userguide/create-storage-class.html). 맡아 줄 것이 없으면 PVC는 `Pending`에 머무니 하나 만들어 기본으로 정한다.

```yaml
apiVersion: storage.k8s.io/v1
kind: StorageClass
metadata:
  name: gp3
  annotations:
    storageclass.kubernetes.io/is-default-class: "true"
provisioner: ebs.csi.aws.com     # Auto Mode에서는 ebs.csi.eks.amazonaws.com
parameters:
  type: gp3
volumeBindingMode: WaitForFirstConsumer
```

디스크를 실제로 만드는 것은 [41장](/study/kubernetes/41-csi-snapshot)의 CSI 드라이버다. Auto Mode가 아니라면 EBS CSI 드라이버를 애드온으로 깔고 디스크를 만들 권한도 준다. 권한을 빠뜨리면 `kubectl describe pvc`에 `could not create volume in EC2: UnauthorizedOperation`이 [찍힌다](https://docs.aws.amazon.com/eks/latest/userguide/ebs-csi.html). 하나 더 기억할 것은 EBS 디스크가 따로 말하지 않으면 [가용 영역 하나에만 생긴다](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-volumes.html)는 점이다. 한번 생기고 나면 그것을 쓰는 파드도 그 영역의 노드에만 뜬다.

### 권한: 인증서 대신 IAM

파드가 S3 같은 AWS의 것을 부를 때는 열쇠를 시크릿에 넣지 않는다. 44장에서 본 대로 서비스 어카운트에 IAM 역할을 이어 준다. IAM은 AWS에서 누가 무엇을 할 수 있는지 정하는 곳이다.

사람도 IAM으로 들어온다. 51장의 인증서는 한 번 내주면 거둘 수 없었는데, EKS의 kubectl은 인증서 대신 [15분짜리 토큰](https://docs.aws.amazon.com/eks/latest/best-practices/identity-and-access-management.html)을 그때그때 받아 쓴다. 어느 IAM 역할이 쿠버네티스의 어느 그룹인지는 [접근 항목](https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html)(access entry)에 적는다.

```bash
aws eks create-access-entry --cluster-name saessak \
  --principal-arn arn:aws:iam::111122223333:role/farm-developer \
  --kubernetes-groups farm-developers
```

이렇게 이어 두면 `farm-developers` 그룹에 롤을 묶는 일은 [43장](/study/kubernetes/43-auth-rbac)과 똑같다. 개발자가 회사를 떠나면 이 항목을 지우거나 역할을 쓰지 못하게 하면 된다. 새 토큰을 받을 수 없으니 kubeconfig 파일이 남아 있어도 들어오지 못한다.

네 자리를 모으면 매니페스트를 옮기기 전에 볼 목록이 된다.

| 무엇 | 노트북의 kind | EKS |
|---|---|---|
| 이미지 | `kind load`로 넣는다 | 레지스트리에 올린다 |
| 노드 하나의 파드 수 | 110 | t3.medium은 17 |
| `LoadBalancer` 서비스 | 도구로 흉내 낸다 | NLB가 생긴다 |
| 기본 스토리지클래스 | `standard`가 있다 | 있는지 확인하고 만든다 |
| 사람의 신분증 | 인증서 | IAM 역할 |

## 5. 한 달 값과 새는 곳

소라는 결재를 올리려고 가장 작은 구성의 값을 셈해 보았다. t3.medium 노드 두 대, 바깥으로 나가는 문인 NAT 게이트웨이 하나, ALB 하나, 공인 주소 셋, 디스크 40GB다. 공인 주소는 NAT 게이트웨이에 하나가 붙고, 가용 영역을 [적어도 둘](https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html) 써야 하는 ALB에 영역마다 하나씩 붙는다. 한 달을 730시간으로 치면 $223쯤이 나온다.

![서울 리전에서 가장 작은 EKS 클러스터의 한 달 값을 항목별로 나눈 막대그래프](/images/study-kubernetes/52-monthly-bill-light.png)
![서울 리전에서 가장 작은 EKS 클러스터의 한 달 값을 항목별로 나눈 막대그래프](/images/study-kubernetes/52-monthly-bill-dark.png)

컨트롤 플레인은 3분의 1이다. $73이 비싸 보인다면 직접 세우는 쪽도 셈해 본다. 48장처럼 컨트롤 플레인을 셋으로 두려면 t3.medium만 써도 세 대에 $114가 든다. 거기에 소라의 시간이 더 든다. 그러니 아낄 곳은 컨트롤 플레인이 아니라 나머지 3분의 2이고, 앱이 자랄수록 커지는 것도 그쪽이다. 서울 리전의 단가는 이렇다. 2026년 12월에 공개된 가격표의 값이고 세금 전이다.

| 무엇 | 값(달러) | 이럴 때 샌다 |
|---|---|---|
| 컨트롤 플레인 | 시간당 0.10 | 안 쓰는 클러스터를 켜 둔다 |
| 연장 지원 | 시간당 0.50을 더 | 판을 올리지 않는다 |
| 노드(t3.medium) | 시간당 0.052 | 자원 요청을 크게 적는다 |
| NAT 게이트웨이 | 시간당 0.059, 1GB에 0.059 | 이미지를 밖에서 받는다 |
| ALB | 시간당 0.0225와 쓴 만큼 | 서비스마다 하나씩 만든다 |
| 공인 IPv4 주소 | 시간당 0.005 | 로드밸런서와 NAT에도 붙는다 |
| 가용 영역 사이 | 1GB에 양쪽에서 0.01씩 | 앱끼리 영역을 넘어 부른다 |
| 인터넷으로 나가기 | 1GB에 0.126 | 큰 파일을 직접 내준다 |
| 디스크(gp3) | 1GB에 한 달 0.0912 | 지운 앱의 볼륨이 남는다 |
| 로그(CloudWatch) | 1GB에 0.76 | 로그를 가리지 않고 켠다 |

가장 조용히 새는 것은 둘째 줄이다. 1절에서 본 14개월이 지나면 아무 일도 하지 않았는데 컨트롤 플레인 값이 시간당 $0.60, 한 달 $438이 된다. 클러스터의 [기본 설정이 연장](https://docs.aws.amazon.com/eks/latest/userguide/disable-extended-support.html)이기 때문이다. 값을 더 내느니 저절로 올라가는 편이 낫다면 앞의 기간이 끝나기 전에 바꿔 둔다.

```bash
aws eks update-cluster-config --name saessak \
  --upgrade-policy supportType=STANDARD
```

이미 연장에 들어간 클러스터에서는 이 설정을 바꿀 수 없고, 판을 올려야 벗어난다.

로드밸런서는 하나에 한 달 $16이 넘는다. 앱마다 `type: LoadBalancer`를 적으면 앱 열 개에 $160이 넘고, 공인 주소의 값도 하나씩 따라붙는다. 인그레스나 게이트웨이를 하나 두고 그 뒤에서 나눠 보내면 한 개로 줄어든다([37장](/study/kubernetes/37-gateway-api)).

앱끼리 주고받는 것에도 값이 붙는다. 서비스는 가용 영역을 가리지 않고 파드를 고르므로, 영역 셋에 고르게 편 앱이라면 요청의 3분의 2가 영역을 넘는다. 농장 앱이 한 달에 3,000GB를 주고받는다고 하자. 그 가운데 2,000GB가 넘어가고, 보내는 쪽과 받는 쪽에서 $0.01씩 받으니 $40이다. [32장](/study/kubernetes/32-service)의 `trafficDistribution`으로 같은 영역의 파드를 먼저 고르게 하면 이 값이 준다.

NAT 게이트웨이는 지나가는 양에도 값을 매긴다. 노드가 이미지를 바깥 레지스트리에서 받으면, 새 판을 올리거나 노드가 새로 뜰 때마다 그 길을 지난다. 같은 리전의 레지스트리를 쓰고 VPC 안에 [그리로 바로 가는 문](https://docs.aws.amazon.com/eks/latest/best-practices/cost-opt-networking.html)을 내면 NAT를 지나지 않는다.

그래도 가장 큰 덩어리는 대개 노드다. 파드가 실제로 쓰는 것이 아니라 적어 둔 자원 요청이 노드의 수를 정하므로, 요청을 두 배로 적으면 노드도 두 배가 된다. [25장](/study/kubernetes/25-requests-limits)에서처럼 재 보고 줄이는 것이 어떤 할인보다 먼저다. t3처럼 값이 싼 인스턴스는 CPU를 쓸 수 있는 몫을 모아 두었다 쓰는 방식이라 계속 바쁜 앱에는 맞지 않는데, 그 셈은 [CPU 크레딧을 다룬 글](/posts/infra/2023-10-20-cpucredit)에 있다.

### 다른 클라우드라면

맡기는 일과 남는 일을 가르는 금은 어디나 비슷하다. 컨트롤 플레인의 값도 운영에 쓰는 등급이라면 세 곳 모두 시간당 $0.10이다. 눈에 띄게 다른 점은 한 줄씩이다.

- GKE: 판을 저절로 올려 준다. Autopilot이라는 방식은 노드가 아니라 [파드가 요청한 자원](https://cloud.google.com/kubernetes-engine/pricing)으로 값을 매긴다.
- AKS: 가용성 약속이 없는 대신 컨트롤 플레인이 [무료인 등급](https://learn.microsoft.com/en-us/azure/aks/free-standard-pricing-tiers)이 있다. 시험용으로 권한다.

클러스터가 필요 없는 곳도 있다. 앱 하나가 서버 한 대로 넉넉하다면, 한 달 $223부터 시작하는 클러스터보다 [9장](/study/kubernetes/09-compose)의 컴포즈가 맞다. 새싹농장은 서버 한 대가 멈춰 앱이 통째로 죽는 일을 겪었으니 넘어올 까닭이 있었다.

이 뒤로도 실습은 노트북의 kind에서 이어 간다. 거기서 만드는 것은 이 장의 네 자리만 고치면 EKS에도 그대로 올라간다.

::: tip 핵심 정리
- 관리형 쿠버네티스는 컨트롤 플레인을 맡긴 것이다. API 서버와 etcd를 돌보는 일이 사라지고 앱, 권한, 백업은 그대로 남는다.
- 컨트롤 플레인을 올려도 노드와 애드온은 따라 올라가지 않는다. Auto Mode를 골랐을 때만 노드와 기본 부품까지 AWS가 올려 준다.
- 노트북의 매니페스트는 바깥과 만나는 네 자리에서 걸린다. 파드의 주소, 로드밸런서, 디스크, 권한이다.
- EKS에서는 노드의 크기가 파드 수를 정한다. t3.medium은 17개이고, 넘으면 CPU가 남아도 `Pending`이다.
- 값은 컨트롤 플레인보다 그 둘레에서 샌다. 지난 판, 빈 노드, 서비스마다 만든 로드밸런서, 영역을 넘는 통신을 차례로 본다.
:::

## 문제로 확인하기

::: quiz 확인
t3.medium 노드 두 대로 EKS를 시작했다. 앱을 여럿 올리다 보니 새 파드가 뜨지 않는다. 노드의 CPU는 30%, 메모리는 절반쯤만 요청이 잡혀 있다. 이벤트는 예시로 적은 것이다. 무엇을 해야 하는가?

```text
Events:
  Type     Reason            …  Message
  ----     ------            …  -------
  Warning  FailedScheduling  …  0/2 nodes are available: 2 Too many pods. …
```

1. 새 파드의 CPU 요청을 절반으로 줄인다
2. 멈춘 파드를 지워 다시 만들어지게 한다
3. 노드를 한 대 늘리거나 더 큰 인스턴스로 바꾼다
4. 기본 스토리지클래스를 만든다

답: 3

모자란 것은 CPU나 메모리가 아니라 파드에 붙일 주소다. t3.medium은 한 대에 17개까지만 받으므로, 두 대에 34개가 차면 자원이 남아도 더 받지 못한다. 노드를 늘리거나, t3.large처럼 주소를 더 달 수 있는 인스턴스로 바꾼다.

CPU 요청을 줄이는 것은 `Insufficient cpu`가 나왔을 때의 처방이다. 파드를 지워도 같은 자리에서 다시 걸린다. 스토리지클래스가 없을 때는 파드보다 PVC가 먼저 `Pending`에 머문다.
:::

::: quiz 확인
컨트롤 플레인을 1.36에서 1.37로 올렸고, 노드는 관리형 노드 그룹이다. 하루가 지난 뒤의 모습이다. 값은 예시다. 바른 설명은 무엇인가?

```text
NAME                                           STATUS   …   VERSION
ip-10-0-1-23.ap-northeast-2.compute.internal   Ready    …   v1.36.8-eks-…
ip-10-0-2-41.ap-northeast-2.compute.internal   Ready    …   v1.36.8-eks-…
```

1. 업그레이드가 실패했으니 컨트롤 플레인을 되돌려야 한다
2. 노드는 따라 올라가지 않는다. 노드 그룹과 애드온을 따로 올린다
3. 노드는 21일 안에 저절로 1.37로 바뀐다
4. 노드에 들어가 kubelet을 1.37로 바꿔 깔아야 한다

답: 2

맡긴 것은 컨트롤 플레인이다. 관리형 노드 그룹은 새 이미지로 갈아 끼우는 일을 내가 시작해야 하고, 시작하면 새 노드를 띄우고 옛 노드를 비우는 일은 AWS가 한다. CNI, CoreDNS, kube-proxy 같은 애드온도 따로 올린다. 노드가 한 판 뒤에 있는 것은 49장에서 본 허용 범위 안이라 그동안에도 앱은 돈다.

21일마다 노드를 바꿔 주는 것은 Auto Mode다. 노드에 들어가 손으로 고친 것은 노드가 바뀔 때 사라진다.
:::

::: quiz 확인
개발용으로 만든 EKS 클러스터가 셋 있다. 노드는 모두 지웠지만 클러스터는 켜 둔 채 잊었고, 셋 다 연장 지원에 들어갔다. 컨트롤 플레인 값만 한 달(730시간)에 모두 몇 달러인가?

답: 1314 | 1,314 | $1314 | $1,314 | 1314달러 | 1,314달러

연장 지원에 들어간 컨트롤 플레인은 시간당 $0.10에 $0.50이 더 붙어 $0.60이다. 0.60에 730을 곱하면 하나에 $438이고, 셋이면 $1,314다. 노드가 하나도 없어도 나간다.

$219라고 답했다면 처음 14개월의 값으로 셈한 것이다. 쓰지 않는 클러스터는 지우고, 매니페스트를 Git에 두었다가 필요할 때 다시 만든다.
:::

## 다음 챕터

[헬름](/study/kubernetes/53-helm)에서는 매니페스트가 늘어날 때의 일을 다룬다. 시험용과 운영용으로 거의 같은 파일이 두 벌씩 생겼을 때, 다른 곳만 값으로 빼서 한 벌로 관리하는 도구를 써 본다.
