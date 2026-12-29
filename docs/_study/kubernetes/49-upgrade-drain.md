---
title: "판 올리기와 노드 점검"
description: "쿠버네티스는 한 해에 세 번쯤 새 판이 나오고 판마다 14개월쯤 돌봐 준다. 사라질 API를 찾고, 컨트롤 플레인부터 한 판씩 올리고, 앱을 멈추지 않고 노드를 비웠다가 되돌리는 순서를 실제 출력으로 따라간다."
date: 2026-12-24
tags: [쿠버네티스, kubeadm, 업그레이드, drain]
prev: /study/kubernetes/48-kubeadm
next: /study/kubernetes/50-etcd-backup
---

# 판 올리기와 노드 점검

## 면접 질문

::: details Q1. (기본) 쿠버네티스 클러스터는 어떤 순서로 올리는가?
컨트롤 플레인을 먼저 올리고 노드를 나중에 올린다. 노드의 kubelet은 API 서버보다 낮아도 되지만 높으면 안 되기 때문이다. 컨트롤 플레인은 마이너 판을 하나씩만 올릴 수 있어 1.36에서 1.38로 가려면 1.37을 거친다. 노드는 한 대씩 비우고, kubelet을 올리고, 다시 파드를 받게 한다.
:::

::: details Q2. (기본) `kubectl cordon`과 `kubectl drain`은 무엇이 다른가?
`cordon`은 노드에 새 파드가 오지 않게 막기만 한다. 이미 떠 있는 파드는 그대로 돈다. `drain`은 노드를 막은 다음, 떠 있는 파드까지 축출 API로 내보내고 모두 끝날 때까지 기다린다. 점검이 끝나면 `uncordon`으로 푸는데, 나갔던 파드가 저절로 돌아오지는 않는다.
:::

::: details Q3. (기본) `kubectl drain`이 거절하는 파드에는 어떤 것이 있는가?
셋이다. 데몬셋의 파드는 내보내도 곧바로 다시 생기므로 `--ignore-daemonsets`로 두고 간다고 말해야 한다. `emptyDir`을 쓰는 파드는 그 안의 내용이 사라지므로 `--delete-emptydir-data`로 괜찮다고 해야 한다. 주인이 없는 파드는 지우면 다시 만들어 줄 것이 없어 `--force`가 있어야 한다. 옵션을 붙이기 전에 정말 없어져도 되는지 확인하라고 멈추는 것이다.
:::

::: details Q4. (심화) 다음 판에서 사라질 API를 쓰고 있는지 어떻게 찾는가?
API 서버의 지표 `apiserver_requested_deprecated_apis`를 본다. 폐기가 예고된 API를 누가 부르면 이 지표에 이름과 사라질 판이 남는다. 지금 부르는 것만 나오므로 Git에 있는 매니페스트도 새 판의 시험 클러스터에 `kubectl apply --dry-run=server`로 넣어 본다. 이미 저장된 오브젝트는 새 이름으로도 읽히므로, 고칠 것은 옛 이름으로 부르는 파일과 프로그램이다.
:::

::: details Q5. (심화) 노드를 제자리에서 올리는 것과 새 노드로 바꾸는 것은 어떻게 고르는가?
새 노드를 바로 만들 수 있는 클라우드라면 바꾸는 쪽이 낫다. 운영체제까지 한꺼번에 새것이 되고, 문제가 생기면 아직 지우지 않은 옛 노드로 돌아갈 수 있다. 대신 바꾸는 동안 서버가 더 들고 노드의 디스크에 둔 것은 남지 않는다. 서버를 더 구할 수 없거나 디스크에 데이터가 있는 곳은 제자리에서 올린다. 어느 쪽이든 노드를 비우는 단계는 같다.
:::

::: info 학습 목표
- 지금 쓰는 판의 지원이 언제 끝나는지 찾고, 올리는 계획을 세울 수 있다.
- 부품마다 허용되는 판 차이를 보고 올리는 순서가 맞는지 판단할 수 있다.
- 사라질 API를 부르는 곳을 지표와 시험 클러스터로 찾을 수 있다.
- 노드를 비우고 되돌리면서, 비워지지 않을 때 무엇이 막는지 찾을 수 있다.
- 제자리에서 올리기와 새 노드로 갈아 끼우기 가운데 상황에 맞는 쪽을 고를 수 있다.
:::

::: tip 시작하기 전에
노드 비우기는 [28장](/study/kubernetes/28-priority-eviction)의 PodDisruptionBudget에서 이어진다. 4절과 `kubeadm upgrade plan`의 출력은 실습 클러스터에서 얻은 것이다. 3절의 올리는 명령은 돌려 보지 않았고 공식 문서의 순서를 따랐다. kind 클러스터는 제자리에서 올리지 않고 새 판으로 다시 만들어 쓰기 때문이다.
:::

[48장](/study/kubernetes/48-kubeadm)에서 세운 클러스터가 몇 달째 잘 돌고 있다. 소라는 달력을 넘기다 적어 둔 날짜 하나를 보았다. 2027년 10월 28일, 지금 쓰는 1.37의 지원이 끝나는 날이다. 그날이 지나도 클러스터는 멀쩡히 돈다. 하지만 구멍이 발견돼도 1.37을 고친 판은 더 나오지 않는다.

그러니 그 전에 올려야 하는데, 도는 앱을 싣고 달리면서 바퀴를 가는 일이라 겁이 난다. 순서를 지키면 손님은 모르고 지나간다. 무엇을 먼저 바꾸고, 바꾸는 동안 그 위에 있던 파드는 어디로 보내는지가 이 장의 이야기다.

## 1. 언제까지 지원되나

쿠버네티스의 판 번호 1.37.4에서 가운데의 37을 마이너, 끝의 4를 패치라고 한다. 패치는 달마다 나오고 구멍과 버그만 고친다. 새 기능과 사라지는 기능은 마이너에 담긴다. 이 장에서 "한 판"이라고 하면 마이너 하나를 말한다.

마이너는 [한 해에 세 번쯤](https://kubernetes.io/releases/release/) 나오고, 하나를 14개월쯤 돌봐 준다. 2026년 12월에 지원되는 판은 넷이다.

| 판 | 나온 날 | 지원이 끝나는 날 |
|---|---|---|
| 1.38 | 2026-12-16 | 2028-02-28 |
| 1.37 | 2026-08-26 | 2027-10-28 |
| 1.36 | 2026-04-22 | 2027-06-28 |
| 1.35 | 2025-12-17 | 2027-02-28 |

새 판이 넉 달마다 나오는데 돌봐 주는 것은 14개월이니, 가장 새것을 깔아도 한 해 남짓이면 올려야 한다. 한 해에 한 번만 올린다면 그때마다 마이너 셋을 차례로 올라가야 한다. 날짜는 바뀔 수 있으니 [릴리스 페이지](https://kubernetes.io/releases/)에서 확인해 달력에 적어 둔다.

### 어긋나도 되는 만큼

부품이 여럿인데 한순간에 모두 바꿀 수는 없다. 올리는 동안에는 새것과 옛것이 섞여 돈다. 그래서 쿠버네티스는 [얼마나 어긋나도 되는지](https://kubernetes.io/releases/version-skew-policy/)를 정해 두었고, 기준은 API 서버다.

![API 서버가 1.38일 때 컨트롤러 매니저와 kubelet과 kubectl이 있어도 되는 판의 범위](/images/study-kubernetes/49-version-skew-light.png)
![API 서버가 1.38일 때 컨트롤러 매니저와 kubelet과 kubectl이 있어도 되는 판의 범위](/images/study-kubernetes/49-version-skew-dark.png)

kubectl을 빼면 어느 칸도 API 서버보다 위로 올라가지 않는다. 옛 부품이 보내는 말은 새 API 서버가 알아듣지만, 새 부품이 옛 API 서버에게 없는 기능을 달라고 하면 답할 수 없기 때문이다. 올리는 순서가 여기서 정해진다. API 서버가 있는 컨트롤 플레인이 먼저고, 노드는 나중이다.

kubelet의 칸이 세 판 아래까지 내려가는 것도 쓸모가 있다. 컨트롤 플레인을 올려놓고 노드를 천천히 바꿔도 되고, 다른 일이 급하면 노드는 다음 판까지 미뤄도 된다. 다만 API 서버는 [마이너를 건너뛸 수 없다](https://kubernetes.io/releases/version-skew-policy/#supported-component-upgrade-order). 1.35에서 1.38로 가려면 컨트롤 플레인을 세 번 올린다.

## 2. 올리기 전에

판을 올리고 나서 앱이 안 뜨는 까닭은 대개 쿠버네티스가 아니라 우리 쪽 파일에 있다. [14장](/study/kubernetes/14-objects-manifests)에서 개발자가 보낸 크론잡이 `batch/v1beta1` 때문에 거절당했다. 그 이름은 1.25에서 사라진 것이었다. 1.24에서 잘 쓰던 회사라면 판을 올린 날 배포가 멈췄을 것이다.

### 사라질 API 찾기

폐기를 예고한 API를 누가 부르면 API 서버가 적어 둔다. 그 기록을 지표에서 꺼낸다.

```bash
kubectl get --raw /metrics | grep '^apiserver_requested_deprecated_apis'
```

```text
apiserver_requested_deprecated_apis{group="",removed_release="",resource="endpoints",subresource="",version="v1"} 1
```

누군가 옛 `Endpoints`를 읽고 있다. `removed_release`가 그 API가 사라질 판인데, 여기서는 비어 있다. 쓰지 말라고는 하지만 없앨 때를 정하지 않았다는 뜻이라 이번에는 걱정하지 않아도 된다. 여기에 `1.38`처럼 올라갈 판이 적혀 있으면 올리기 전에 고쳐야 한다. 같은 말을 kubectl은 경고로 알려 준다.

```bash
kubectl get endpoints farm-api
```

```text
Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice
…
```

지표에는 API 서버가 뜬 뒤로 실제로 불린 것만 남는다. 한 달에 한 번 쓰는 매니페스트는 여기에 없을 수 있다. 그런 것까지 찾으려면 올라갈 판으로 시험 클러스터를 하나 띄우고, Git에 있는 매니페스트를 모두 `kubectl apply --dry-run=server`로 넣어 본다. 받아 줄 수 있는지만 보고 만들지는 않는데, 그 판에 없는 이름이면 `no matches for kind`라는 오류가 난다. 무엇이 어느 판에서 사라졌고 무엇으로 바꾸는지는 [공식 안내](https://kubernetes.io/docs/reference/using-api/deprecation-guide/)에 판마다 정리돼 있다.

클러스터에 이미 들어 있는 오브젝트까지 겁낼 필요는 없다. 크론잡의 옛 이름이 사라져도 들어 있던 크론잡은 `batch/v1`으로 읽힌다. 깨지는 것은 옛 이름으로 부르는 파일과 프로그램이다.

### 올리는 날 아침의 점검

남은 준비는 네 가지다.

- 올라갈 판의 [릴리스 노트](https://github.com/kubernetes/kubernetes/tree/master/CHANGELOG)를 읽는다. 맨 앞의 `Urgent Upgrade Notes`에 미리 손봐야 할 것이 모여 있다.
- CNI, 인그레스 컨트롤러, 오퍼레이터처럼 얹어 쓰는 것이 새 판을 지원하는지 저마다의 문서에서 확인한다.
- etcd를 백업한다. 올린 판을 다시 내리는 순서는 공식 문서에 없으므로, 크게 잘못됐을 때 돌아갈 길은 백업뿐이다. 뜨고 되살리는 법은 [50장](/study/kubernetes/50-etcd-backup)이 맡는다.
- 노드를 비울 수 있는지 본다. `kubectl get pdb -A`에서 `ALLOWED DISRUPTIONS`가 0인 앱을 찾아 미리 푼다.

그리고 할 수 있으면 시험 클러스터를 먼저 올려 본다. 같은 순서를 한 번 겪어 보면 운영에서 걸릴 시간과 막히는 자리를 미리 안다.

## 3. 컨트롤 플레인부터

kubeadm으로 세운 클러스터는 kubeadm으로 올린다. 무엇이 어떻게 바뀔지는 컨트롤 플레인 노드에서 `kubeadm upgrade plan`이 알려 준다. 확인하느라 작은 파드 하나를 잠깐 띄울 뿐 바꾸는 것은 없으니 언제 쳐도 된다. kind라면 `docker exec saessak-control-plane kubeadm upgrade plan`이다.

```bash
sudo kubeadm upgrade plan
```

```text
…
[upgrade/versions] Cluster version: 1.37.0
[upgrade/versions] kubeadm version: v1.37.0
… remote version is much newer: v1.38.0; falling back to: stable-1.37
[upgrade/versions] Target version: v1.37.4
…
Components that must be upgraded manually after you have upgraded the control plane with 'kubeadm upgrade apply':
COMPONENT   NODE                    CURRENT   TARGET
kubelet     saessak-control-plane   v1.37.0   v1.37.4
kubelet     saessak-worker          v1.37.0   v1.37.4
kubelet     saessak-worker2         v1.37.0   v1.37.4

Upgrade to the latest version in the v1.37 series:

COMPONENT                 NODE                    CURRENT   TARGET
kube-apiserver            saessak-control-plane   v1.37.0   v1.37.4
kube-controller-manager   saessak-control-plane   v1.37.0   v1.37.4
kube-scheduler            saessak-control-plane   v1.37.0   v1.37.4
kube-proxy                                        1.37.0    v1.37.4
CoreDNS                                           v1.14.6   v1.14.6
etcd                      saessak-control-plane   3.7.0-0   3.7.0-0
…
```

1.38이 나왔다는 것을 알면서도 1.37.4까지만 권한다. kubeadm은 자기 판보다 높은 마이너로는 올리지 못한다. 그래서 언제나 kubeadm부터 새것으로 바꾼다. 아래 표는 kubeadm이 올려 줄 것이고, 위 표의 kubelet은 노드마다 사람이 올려야 한다. 13장에서 본 대로 kubelet은 파드가 아니라 노드에 깔린 프로그램이기 때문이다.

### 올리는 차례

지금 마이너의 마지막 패치로 먼저 올려 두고, 그다음에 1.38로 간다. 컨트롤 플레인이 셋이고 우분투라면 이런 차례가 된다.

![컨트롤 플레인 셋을 하나씩 1.38로 올린 다음 워커 노드 둘을 하나씩 올리는 차례](/images/study-kubernetes/49-upgrade-order-light.png)
![컨트롤 플레인 셋을 하나씩 1.38로 올린 다음 워커 노드 둘을 하나씩 올리는 차례](/images/study-kubernetes/49-upgrade-order-dark.png)

주황 칸에서 하는 일은 노드마다 거의 같은데, 명령을 치는 컴퓨터는 둘이다. `sudo`로 시작하는 것은 지금 올리는 노드에 접속해서 치고, `kubectl`은 소라의 노트북에서 친다. 워커 노드에는 kubeconfig를 둔 적이 없어서, 거기서 `kubectl`을 치면 15장에서 본 `localhost:8080` 오류만 나온다. 헷갈리지 않도록 블록마다 첫 줄에 치는 곳을 적었다.

패키지를 받아 오는 주소부터 바꾼다. 쿠버네티스의 패키지 저장소는 [마이너마다 주소가 다르다](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/change-package-repository/). 이것을 빠뜨리면 1.38이 나온 지 한참이 지나도 `apt`는 1.37까지만 보여 준다.

```bash
# 올릴 노드에서
sudo sed -i 's|/v1.37/|/v1.38/|' /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
sudo apt-mark unhold kubeadm
sudo apt-get install -y kubeadm='1.38.0-*'
sudo apt-mark hold kubeadm
```

`hold`는 운영체제를 업데이트할 때 판이 저절로 따라 올라가지 않게 묶어 두는 표시다. 올릴 때만 풀었다가 다시 묶는다. 이제 첫 컨트롤 플레인에서 계획을 다시 보고 올린다.

```bash
# cp-1에서
sudo kubeadm upgrade plan
sudo kubeadm upgrade apply v1.38.0
```

`apply`는 노드들이 준비됐는지와 판 차이를 확인하고, 새 이미지를 받은 다음, [48장](/study/kubernetes/48-kubeadm)에서 본 `/etc/kubernetes/manifests`의 파일을 하나씩 새 판으로 바꾼다. 컨트롤 플레인의 인증서도 이때 새로 만들어진다. 올리는 사이가 한 해를 넘지 않으면 인증서가 끝나는 날을 따로 챙기지 않아도 된다([51장](/study/kubernetes/51-certificates-access)). 중간에 끊겨도 같은 명령을 다시 치면 된다. [이미 된 것은 그대로 두고 나머지를 맞춘다](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/#recovering-from-a-failure-state).

컨트롤 플레인이 하나뿐이면 API 서버가 바뀌는 동안 `kubectl`이 답하지 않는다. 그래도 떠 있는 앱은 계속 돈다. 셋이면 나머지 둘이 받아 준다. 둘째와 셋째 컨트롤 플레인에서는 kubeadm을 올린 뒤 `apply` 대신 이렇게 친다.

```bash
# cp-2에서, 끝나면 cp-3에서
sudo kubeadm upgrade node
```

클러스터 전체의 설정은 첫째가 이미 바꿔 두었으니 제 노드의 것만 맞추면 된다. 셋이 모두 올라가면 kubeadm이 CoreDNS와 kube-proxy까지 새 판으로 바꾼다. CNI는 kubeadm이 깐 것이 아니어서 그쪽 문서대로 따로 올린다.

컨트롤 플레인 노드에도 kubelet이 있다. 노드를 비우고, kubelet과 kubectl을 올려 다시 시작한 다음, 노드를 되돌린다. 노트북과 노드를 오가야 해서 `cp-1`이라면 이렇게 셋으로 나뉜다.

```bash
# 노트북에서
kubectl drain cp-1 --ignore-daemonsets
```

```bash
# cp-1에서
sudo apt-mark unhold kubelet kubectl
sudo apt-get install -y kubelet='1.38.0-*' kubectl='1.38.0-*'
sudo apt-mark hold kubelet kubectl
sudo systemctl daemon-reload
sudo systemctl restart kubelet
```

```bash
# 다시 노트북에서
kubectl uncordon cp-1
```

컨트롤 플레인이 모두 끝나면 워커 노드로 넘어가 한 대씩 같은 길을 밟는다. 그 노드에서 저장소의 주소와 kubeadm을 바꾸고 `sudo kubeadm upgrade node`를 친 다음, 위의 세 블록을 노드 이름만 바꿔 되풀이한다. 달라지는 것은 노드를 비우는 첫 줄이다. 워커 노드에는 앱의 파드가 있어서 옵션이 하나 더 필요할 때가 많다.

```bash
# 노트북에서
kubectl drain worker-1 --ignore-daemonsets --delete-emptydir-data
```

이 옵션은 파드에 딸린 임시 폴더를 버려도 좋다는 허락이라 뜻을 알고 붙여야 한다. 손님에게 티가 난다면 그것도 이 줄에서 난다. 그래서 비우는 일만 따로 떼어 본다.

## 4. 노드 비우기

kubelet의 마이너를 올리기 전에는 [반드시 노드를 비운다](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/#additional-information). 메모리를 갈거나 커널을 올리느라 서버를 껐다 켤 때도 마찬가지다. 이 절은 kind 클러스터에서 그대로 따라 할 수 있고, 모두 노트북에서 친다.

비울 노드는 `saessak-worker`다. farm-api 셋과 28장의 PDB(`maxUnavailable: 1`)가 떠 있고, [45장](/study/kubernetes/45-pod-security)에서 `emptyDir`을 붙인 farm-web 둘과 `kubectl run`으로 띄운 `client`를 함께 두었다.

```bash
kubectl get pods -o wide
```

```text
NAME                        READY   STATUS    …   NODE
client                      1/1     Running   …   saessak-worker
farm-api-589659794b-5nd7r   1/1     Running   …   saessak-worker
farm-api-589659794b-dl5gb   1/1     Running   …   saessak-worker
farm-api-589659794b-mh2s5   1/1     Running   …   saessak-worker2
farm-web-6584f7cb6d-2chtf   1/1     Running   …   saessak-worker
farm-web-6584f7cb6d-rsxxg   1/1     Running   …   saessak-worker2
```

바로 비우지 말고 `--dry-run=server`를 붙여 누가 나가게 되는지부터 본다.

```bash
kubectl drain saessak-worker --dry-run=server
```

```text
node/saessak-worker cordoned (server dry run)
…
cannot delete Pods with local storage (use --delete-emptydir-data to override): farm/farm-web-6584f7cb6d-2chtf, …
cannot delete DaemonSet-managed Pods (use --ignore-daemonsets to ignore): kube-system/kindnet-jcfwn, kube-system/kube-proxy-75jr5
cannot delete Pods that declare no controller (use --force to override): farm/client, …
```

셋을 들어 못 하겠다고 한다. 옵션을 붙이면 지나가지만, 그 전에 왜 멈췄는지를 읽어야 한다.

- 데몬셋의 파드: 내보내도 [22장](/study/kubernetes/22-daemonset)의 규칙대로 같은 노드에 곧바로 다시 생긴다. 두고 가면 되니 `--ignore-daemonsets`는 늘 붙인다.
- `emptyDir`을 쓰는 파드: 파드가 나가면 그 폴더도 사라진다. 캐시처럼 없어져도 되는 것인지 확인하고 `--delete-emptydir-data`를 붙인다.
- 주인 없는 파드: 지우면 다시 만들어 줄 것이 없다. `--force`를 붙이는 대신 누가 왜 띄웠는지 알아보고 손으로 치운다.

`client`는 시험하느라 띄워 둔 것이니 지우고, 나머지 둘을 붙여 정말로 비운다.

```bash
kubectl delete pod client
kubectl drain saessak-worker --ignore-daemonsets --delete-emptydir-data
```

```text
pod "client" deleted from farm namespace

node/saessak-worker cordoned
…
evicting pod farm/farm-web-6584f7cb6d-2chtf
evicting pod farm/farm-api-589659794b-5nd7r
evicting pod farm/farm-api-589659794b-dl5gb
error when evicting pods/"farm-api-589659794b-5nd7r" -n "farm" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
pod/farm-web-6584f7cb6d-2chtf evicted
evicting pod farm/farm-api-589659794b-5nd7r
pod/farm-api-589659794b-dl5gb evicted
pod/farm-api-589659794b-5nd7r evicted
node/saessak-worker drained
```

모두 14초가 걸렸다. 가운데의 `error`에 놀라기 쉬운데, 잘못된 것이 아니라 PDB가 제 일을 한 자취다.

![drain이 노드를 막고 파드 둘에게 축출을 부탁했다가, 거절된 하나를 5초 뒤에 다시 부탁해 내보내는 순서](/images/study-kubernetes/49-drain-light.png)
![drain이 노드를 막고 파드 둘에게 축출을 부탁했다가, 거절된 하나를 5초 뒤에 다시 부탁해 내보내는 순서](/images/study-kubernetes/49-drain-dark.png)

`drain`은 먼저 노드를 막는다. 이것만 따로 하는 명령이 `kubectl cordon`이고, 막아 두지 않으면 내보낸 파드가 같은 노드로 돌아올 수 있다. 그다음 노드의 파드 모두에게 한꺼번에 비켜 달라고 부탁한다. farm-api는 한 번에 하나만 빠질 수 있어 둘 가운데 하나가 거절당했다. 5번에서 새 파드가 준비되자 예산이 돌아왔고, 5초 뒤의 두 번째 부탁은 받아들여졌다. 손님이 보기에는 farm-api가 내내 둘 이상 답하고 있었다.

### 되돌리기

```bash
kubectl get nodes
kubectl uncordon saessak-worker
kubectl get pods -o wide
```

```text
NAME                    STATUS                     ROLES           …   VERSION
saessak-control-plane   Ready                      control-plane   …   v1.37.0
saessak-worker          Ready,SchedulingDisabled   <none>          …   v1.37.0
saessak-worker2         Ready                      <none>          …   v1.37.0

node/saessak-worker uncordoned

NAME                        READY   STATUS    …   NODE
farm-api-589659794b-5dt9d   1/1     Running   …   saessak-worker2
farm-api-589659794b-jjdxx   1/1     Running   …   saessak-worker2
farm-api-589659794b-mh2s5   1/1     Running   …   saessak-worker2
farm-web-6584f7cb6d-rsxxg   1/1     Running   …   saessak-worker2
farm-web-6584f7cb6d-zr2jc   1/1     Running   …   saessak-worker2
```

`SchedulingDisabled`가 막아 둔 표시다. kubelet을 올리거나 서버를 껐다 켜는 일은 이 상태에서 한다. 일이 끝나 `uncordon`으로 풀어도 파드는 돌아오지 않는다. [26장](/study/kubernetes/26-scheduler)에서 보았듯 한 번 앉은 파드는 옮기지 않는다. 이대로 `saessak-worker2`를 비우면 farm-api 셋이 모두 다시 움직여야 하고, 그 노드가 갑자기 죽으면 한꺼번에 잃는다. 급하지 않은 앱이라도 다음 노드로 넘어가기 전에 `kubectl rollout restart deployment/farm-api`로 다시 펴 두는 편이 낫다.

`uncordon`을 잊는 일도 잦다. 노드가 `Ready`로 보이니 다 된 줄 알지만 그 노드에는 아무것도 오지 않는다. 판을 올린 뒤에 어떤 노드만 텅 비어 있다면 여기부터 본다.

### 끝나지 않을 때

이번에는 누가 PDB를 `minAvailable: 3`으로 고쳐 놓았다고 하자. 다시 돌려도 끝나지 않을 것을 알므로 `--timeout`을 붙인다. 파드가 모두 `saessak-worker2`에 있으니 이 노드를 비워 본다. 되풀이되는 줄은 덜어 냈다.

```bash
kubectl drain saessak-worker2 --ignore-daemonsets --delete-emptydir-data --timeout=12s
```

```text
node/saessak-worker2 cordoned
…
evicting pod farm/farm-web-6584f7cb6d-zr2jc
evicting pod farm/farm-api-589659794b-5dt9d
…
error when evicting pods/"farm-api-589659794b-5dt9d" -n "farm" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
…
pod/farm-web-6584f7cb6d-rsxxg evicted
pod/farm-web-6584f7cb6d-zr2jc evicted
…
error when evicting pods/"farm-api-589659794b-5dt9d" -n "farm": global timeout reached: 12s
…
```

farm-api 셋은 5초마다 거절당하기를 되풀이하다 시간이 다 됐다. `--timeout`이 없으면 이 줄이 끝없이 이어진다. 연습으로 돌리는 `--dry-run=server`도 마찬가지여서, 막힐 앱을 미리 찾으려면 `--timeout`을 함께 붙인다. 실패로 끝나도 노드는 막힌 채로 남으니, 오늘 그만둘 것이라면 `uncordon`으로 푼다.

막은 것을 찾으면 푸는 일은 28장 4절의 셈으로 돌아간다. `kubectl get pdb -A`에서 0인 줄을 찾아 복제본을 늘리거나 예산을 `maxUnavailable: 1`로 고친다. 급하다고 `--disable-eviction`을 붙이면 PDB를 묻지 않고 지워 버리므로, 앱을 멈춰도 된다고 주인과 이야기한 다음에만 쓴다.

출력에는 다른 문제도 하나 숨어 있다. farm-web의 두 파드가 나란히 나갔다. 둘 다 이 노드에 있었고 PDB가 없으니 말릴 것이 없었다. nginx는 금세 떠서 티가 덜 났지만, 뜨는 데 30초가 걸리는 앱이었다면 그동안 답할 파드가 하나도 없다. 노드를 비우기 전에 볼 것은 막는 PDB만이 아니라 PDB가 없는 앱이기도 하다.

노드의 디스크에 묶인 파드도 미리 살핀다. farm-db처럼 [그 노드에만 있는 볼륨](/study/kubernetes/40-pv-pvc)을 쓰는 파드는 다른 노드에서 뜰 수 없어, 노드를 되돌릴 때까지 `Pending`으로 기다린다. 그런 노드를 비울 때는 데이터베이스가 멈추는 시간을 따로 잡아야 한다.

## 5. 새 노드로 갈아 끼우기

지금까지는 노드를 비우고 그 자리에서 kubelet을 올렸다. 노드가 스무 대면 같은 일을 스무 번 하는데, 그러는 사이 어떤 노드는 순서를 건너뛰고 어떤 노드는 옛 설정이 남아 조금씩 달라진다. 새 서버를 얼마든지 만들 수 있는 곳이라면 다른 길이 있다. 새 판을 깐 노드를 붙이고, 옛 노드를 비운 다음, 옛 노드를 없앤다. [공식 문서](https://kubernetes.io/docs/tasks/administer-cluster/cluster-upgrade/#manual-deployments)도 둘을 나란히 적어 둔다.

![제자리에서는 노드 A를 비우고 올려 다시 쓰고, 갈아 끼울 때는 노드 B를 붙인 뒤 A를 비우고 지우는 모습](/images/study-kubernetes/49-replace-light.png)
![제자리에서는 노드 A를 비우고 올려 다시 쓰고, 갈아 끼울 때는 노드 B를 붙인 뒤 A를 비우고 지우는 모습](/images/study-kubernetes/49-replace-dark.png)

파란 칸이 파드를 맡고 있는 노드다. 위쪽에서는 가운데 단계에 노드 한 대만큼의 자리가 비고, 아래쪽에서는 B가 먼저 들어와 자리가 줄지 않는다. 대신 그동안 서버 한 대 값이 더 든다. 고를 때 볼 것은 이렇다.

| 볼 것 | 제자리 | 새 노드 |
|---|---|---|
| 더 드는 서버 | 없다 | 적어도 한 대 |
| 운영체제와 런타임 | 따로 올린다 | 함께 새것이 된다 |
| 잘못됐을 때 | 그 자리에서 고친다 | 옛 노드를 다시 쓴다 |
| 노드 디스크의 데이터 | 남는다 | 사라진다 |

새 노드 쪽은 잘못돼도 물러설 곳이 있다. 옛 노드를 지우기 전이라면 `uncordon`으로 풀어 다시 받게 하면 된다. 관리형 쿠버네티스가 [노드를 바꾸는 방식](/study/kubernetes/52-managed-kubernetes)이 이것이고, 노드를 자동으로 늘리는 도구를 쓰는 곳도 대개 이쪽이다. 사무실의 서버 몇 대로 돌리거나 노드의 디스크에 데이터를 두었다면 제자리에서 올리는 편이 맞다.

어느 쪽을 골라도 노드를 비우는 단계는 똑같이 지나간다. 복제본 둘 이상, PDB, readiness 프로브, 하던 요청을 마치고 끝나는 앱이 갖춰져 있으면 판 올리기는 평일 낮에도 할 수 있는 일이 된다. 하나라도 빠졌다면 손님이 없는 새벽을 골라야 한다.

### 다 올린 뒤에

마지막으로 세 가지를 확인한다.

```bash
kubectl get nodes
kubectl get pods -A
kubectl get --raw /metrics | grep '^apiserver_requested_deprecated_apis'
```

노드는 모두 `Ready`이고 `VERSION`이 새 판이어야 한다. `SchedulingDisabled`가 남아 있으면 되돌리기를 빠뜨린 것이다. 둘째 목록에서는 `READY`의 두 숫자가 다르거나 `RESTARTS`가 방금 늘어난 파드가 있는지 본다. `Completed`는 할 일을 마친 것이니 지나간다. `status.phase!=Running`으로 걸러서 보면 되풀이해 죽는 파드가 빠진다. 그런 파드도 단계는 `Running`이기 때문이다([57장](/study/kubernetes/57-troubleshooting)). 셋째는 2절의 지표다. 새 판에서 새로 폐기가 예고된 것이 있으면 여기에 나온다. 다음번에 올릴 때 할 일을 오늘 미리 적어 두는 셈이다.

소라는 달력에 다음 날짜를 적었다. 1.38의 지원이 끝나는 2028년 2월 28일이 아니라, 그보다 넉 달 앞선 10월 말이다.

::: tip 핵심 정리
- 새 판은 한 해에 세 번쯤 나오고 14개월쯤 돌봐 준다. 한 해에 한 번은 올릴 계획을 잡는다.
- 다른 부품은 API 서버보다 높으면 안 된다. 컨트롤 플레인을 마이너 하나씩 먼저 올리고, 노드는 그다음이다.
- 올리기 전에 사라질 API를 찾고, 얹어 쓰는 것들의 지원 여부를 보고, etcd를 백업한다.
- 노드는 `drain`으로 비우고 `uncordon`으로 되돌린다. 나갔던 파드는 돌아오지 않는다.
- `drain`이 끝나지 않으면 `ALLOWED DISRUPTIONS`가 0인 PDB를 찾는다. PDB가 없는 앱은 한꺼번에 나간다.
- 새 서버를 쉽게 만들 수 있으면 새 노드로 갈아 끼우고, 아니면 제자리에서 올린다.
:::

## 문제로 확인하기

::: quiz 확인
컨트롤 플레인의 판이 1.36이고 워커 노드도 모두 1.36이다. 1.38로 올리려 한다. 노드를 비우는 횟수를 줄이고 싶을 때, 허용되는 순서는 무엇인가?

1. 컨트롤 플레인을 1.38로 바로 올리고, 노드를 1.38로 올린다
2. 노드를 1.38로 먼저 올리고, 컨트롤 플레인을 1.37, 1.38로 올린다
3. 컨트롤 플레인을 1.37, 1.38로 차례로 올린 다음, 노드를 1.38 노드로 한 번에 바꾼다
4. 컨트롤 플레인과 노드를 1.37로 함께 올리되, 노드부터 시작한다

답: 3

컨트롤 플레인은 마이너를 하나씩 거쳐야 하지만, 노드는 API 서버보다 세 판까지 뒤처져도 된다. API 서버가 1.38이 됐을 때 노드가 1.36이면 두 판 차이라 허용된다. 그래서 노드는 한 번만 비워도 된다.

1번은 API 서버가 1.37을 건너뛴다. 2번과 4번은 노드의 kubelet이 API 서버보다 높은 때가 생긴다.
:::

::: quiz 확인
노드 하나를 비우려고 `kubectl drain`을 쳤더니 farm-web에서 같은 오류가 5초마다 되풀이된다. 다른 창에서 본 모습이다. 앱을 멈추지 않고 노드를 비우려면 무엇을 하는가?

```text
NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-web   2/2     2            2           40d

NAME       MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
farm-web   2               N/A               0                     40d
```

1. 복제본을 셋으로 늘린다
2. `--force`를 붙여 다시 친다
3. `--ignore-daemonsets`를 붙여 다시 친다
4. 거절된 파드를 `kubectl delete pod`로 지운다

답: 1

복제본이 둘인데 둘이 남아야 한다고 적었으니 뺄 수 있는 수가 늘 0이다. 셋으로 늘려 새 파드가 준비되면 `ALLOWED DISRUPTIONS`가 1이 되고, 기다리던 `drain`이 이어서 끝난다. 예산을 `maxUnavailable: 1`로 고쳐도 비울 수는 있다.

`--force`는 주인 없는 파드를 지우겠다는 말이지 PDB를 어기겠다는 말이 아니라서 그대로 막힌다. 손으로 지우면 PDB는 말리지 않지만, 새 파드가 준비되기 전에 하나로 버티게 된다. 약속을 어기는 길이다.
:::

::: quiz 확인
소라가 `saessak-worker`의 메모리를 갈고 서버를 켰다. 이틀 뒤에 보니 이 노드에는 데몬셋의 파드만 있고 앱의 파드가 하나도 없다. 그사이 새로 만들어진 파드도 모두 다른 노드로 갔다. 노드를 보면 이렇다. 어떤 명령을 치면 이 노드가 다시 파드를 받는가? 노드 이름까지 적어라.

```text
NAME              STATUS                     ROLES    AGE   VERSION
saessak-worker    Ready,SchedulingDisabled   <none>   90d   v1.38.0
saessak-worker2   Ready                      <none>   90d   v1.38.0
```

답: kubectl uncordon saessak-worker | uncordon saessak-worker | k uncordon saessak-worker

`SchedulingDisabled`는 비우면서 막아 둔 것이 그대로라는 뜻이다. 서버를 껐다 켜도 이 표시는 API 서버에 적혀 있어 풀리지 않는다. 데몬셋의 파드가 있는 것은 이 표시를 견디기 때문이다.

풀고 나서도 떠 있던 파드가 옮겨 오지는 않는다. 다음에 만들어지는 파드부터 이 노드에 놓인다.
:::

## 다음 챕터

[etcd 백업과 되살리기](/study/kubernetes/50-etcd-backup)에서는 이 장이 미뤄 둔 백업을 한다. 클러스터의 기억이 담긴 etcd를 들여다보고, 사본을 떠서 되살린 다음, 되살린 뒤에 무엇이 어긋나는지 본다.
