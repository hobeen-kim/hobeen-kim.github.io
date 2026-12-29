---
title: "kubeadm으로 클러스터 세우기"
description: "kind가 대신해 준 일을 진짜 서버에서 하나씩 한다. 노드를 준비하고, kubeadm init이 만드는 것을 단계마다 들여다보고, CNI를 깔아 노드를 준비 상태로 만든 다음, 컨트롤 플레인을 셋으로 늘린다."
date: 2026-12-24
tags: [쿠버네티스, kubeadm, containerd, 컨트롤 플레인, CNI]
prev: /study/kubernetes/47-supply-chain-secrets
next: /study/kubernetes/49-upgrade-drain
---

# kubeadm으로 클러스터 세우기

## 면접 질문

::: details Q1. (기본) kubeadm은 무엇을 해 주고, 무엇을 해 주지 않는가?
이미 준비된 서버를 클러스터로 엮는 일을 해 준다. `kubeadm init`이 인증서와 컨트롤 플레인의 매니페스트를 만들어 첫 노드를 세우고, `kubeadm join`이 나머지 서버를 붙인다. 서버를 마련하고, 컨테이너 런타임과 kubelet을 깔고, CNI를 고르고 까는 일은 사람이 한다. 그래서 `init`이 성공했다고 나와도 CNI를 깔기 전에는 앱을 띄울 수 없다.
:::

::: details Q2. (기본) `kubeadm init`을 마친 직후 노드가 `NotReady`인 까닭은 무엇인가?
파드에 주소를 줄 CNI가 아직 없기 때문이다. kubelet이 컨테이너 런타임에게 네트워크가 준비됐는지 물으면 CNI 플러그인이 없다는 답이 오고, kubelet은 그것을 노드의 상태에 적는다. 고장이 아니라 다음 차례를 기다리는 모습이다. CNI를 깔면 `Ready`가 되고, `Pending`이던 CoreDNS도 그때 뜬다.
:::

::: details Q3. (기본) 새 서버와 클러스터는 `kubeadm join`을 할 때 서로를 어떻게 믿는가?
명령에 든 값 둘로 양쪽을 확인한다. CA 인증서의 해시로는 새 서버가 자기가 말을 건 상대가 진짜 그 클러스터인지 확인하고, 토큰으로는 클러스터가 새 서버를 들여보내도 되는지 확인한다. 토큰은 24시간이면 끝나는 임시 출입증이다. 새 서버는 이것으로 들어가 제 이름의 인증서를 받고, 그 뒤로는 인증서로 접속한다.
:::

::: details Q4. (심화) 컨트롤 플레인 한 대로 시작해 나중에 셋으로 늘리려면 처음에 무엇을 해 두어야 하는가?
`kubeadm init`에 `--control-plane-endpoint`로 서버의 주소가 아닌 이름을 적어 둔다. 이 이름은 API 서버의 인증서와 모든 노드의 접속 설정에 들어간다. 지금은 이름이 첫 서버를 가리키게 하고, 늘릴 때 로드밸런서로 돌리면 노드는 고칠 것이 없다. 이 옵션 없이 만든 클러스터를 여러 대로 늘리는 것은 kubeadm이 지원하지 않는다.
:::

::: details Q5. (심화) 컨트롤 플레인이 셋이면 부품 셋이 모두 동시에 일하는가?
부품마다 다르다. API 서버는 셋이 모두 요청을 받는다. etcd는 셋이 같은 내용을 나눠 갖고, 쓰는 일은 과반이 적었다고 답해야 끝난다. 스케줄러와 컨트롤러 매니저는 셋이 떠 있어도 하나씩만 일한다. 둘이 함께 세면 모자란 파드를 두 번 만들 수 있어서다. 맡은 쪽이 표시를 제때 갱신하지 못하면 기다리던 다른 하나가 넘겨받는다.
:::

::: info 학습 목표
- 클러스터를 세울 때 kubeadm이 하는 일과 사람이 하는 일을 가려낼 수 있다.
- 서버를 노드로 쓸 수 있게 준비하고, 빠진 것을 사전 점검으로 찾을 수 있다.
- `kubeadm init`이 어디까지 갔는지 출력을 보고 짚고, 무엇이 파일로 남고 무엇이 클러스터에 적히는지 설명할 수 있다.
- 노드가 `NotReady`일 때 CNI가 없어서인지 가려내고, 새 노드를 붙일 수 있다.
- 컨트롤 플레인을 셋으로 두는 구성을 그리고, 처음에 정해야 하는 것을 고를 수 있다.
:::

::: tip 시작하기 전에
[13장](/study/kubernetes/13-cluster-components)의 부품과 정적 파드, [31장](/study/kubernetes/31-pod-network)의 CNI에서 이어진다. 서버가 여러 대 있어야 해서 이 장은 읽는 장이다. 2절에서 서버에 도구를 까는 명령은 공식 문서를 따랐고 돌려 보지 않았다. `kubeadm init`부터 Calico를 깔고 워커 노드를 붙이는 데까지는 서버 대신 kind의 노드 이미지로 띄운 컨테이너에서 순서대로 돌려 확인했다. 컨트롤 플레인을 더 붙이는 5절은 새 etcd가 합류하는 데까지만 보았다. 4절의 화면에서 판 번호는 서버에 새로 깔았을 때의 것으로 바꿔 적었다. `docker`로 시작하는 명령은 노트북에서 그대로 해 볼 수 있다.
:::

31장에서 방화벽을 열어 살려 놓았던 개발자의 시험용 클러스터가 죽었다. 컨트롤 플레인을 맡던 서버의 디스크가 나갔다. 13장에서 본 대로 다른 서버의 앱은 계속 답했지만, `kubectl`은 한마디도 하지 못했다. 다시 세우려니 개발자는 그때 무엇을 쳤는지 기억하지 못한다. 어느 글에 있던 명령을 위에서부터 붙여 넣었고, 되기에 그대로 썼다고 한다.

이번에는 소라가 함께 앉았다. 서버 다섯 대를 구해 셋은 컨트롤 플레인으로, 둘은 워커 노드로 쓰기로 했다. 명령을 칠 때마다 그것이 무엇을 만드는지 적는다. 무엇이 만들어졌는지 알아야, 다음에 망가졌을 때 무엇을 고칠지도 안다.

## 1. kind가 대신해 준 일

12장에서는 `kind create cluster` 한 줄이면 1분 만에 클러스터가 섰다. 그때 덜어 낸 출력의 가운데에 이 장에서 할 일이 차례로 적혀 있다. 줄마다 붙는 체크 표시는 뺐다.

```text
Ensuring node image (kindest/node:v1.37.0)
Preparing nodes
Writing configuration
Starting control-plane
Installing CNI
Installing StorageClass
Joining worker nodes
```

노드 이미지 안에는 containerd와 kubelet이 미리 깔려 있었다. kind는 그 이미지로 서버 셋을 흉내 낸 다음 컨트롤 플레인을 띄우고, CNI를 깔고, 워커 노드를 붙였다. 그 가운데 컨트롤 플레인을 띄우는 일과 노드를 붙이는 일은 kind가 직접 하지 않는다. 노드 안에 그 일을 한 도구가 남아 있다.

```bash
docker exec saessak-control-plane kubeadm version -o short
docker exec saessak-control-plane grep -E 'kubernetesVersion|Subnet' /kind/kubeadm.conf
```

```text
v1.37.0

kubernetesVersion: v1.37.0
  podSubnet: 10.244.0.0/16
  serviceSubnet: 10.96.0.0/16
```

**kubeadm**은 준비된 서버를 쿠버네티스 클러스터로 엮어 주는 공식 도구다. 아래의 세 줄은 kind가 kubeadm에게 건넨 설정의 일부다. `podSubnet`은 파드가 받을 주소의 범위이고 `serviceSubnet`은 서비스가 받을 주소의 범위다. 31장과 32장에서 보던 `10.244`와 `10.96`이 여기서 정해졌다. 진짜 서버에서는 이런 값을 우리가 정해서 준다.

![서버 마련하기부터 노드 붙이기까지 다섯 걸음 가운데 셋은 사람이, 둘은 kubeadm이 맡는 모습](/images/study-kubernetes/48-five-steps-light.png)
![서버 마련하기부터 노드 붙이기까지 다섯 걸음 가운데 셋은 사람이, 둘은 kubeadm이 맡는 모습](/images/study-kubernetes/48-five-steps-dark.png)

kubeadm이 맡는 것은 다섯 걸음 가운데 둘뿐이다. 서버에 [kubelet을 깔아 주지도 않고](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/#installing-kubeadm-kubelet-and-kubectl) CNI를 골라 주지도 않는다. 개발자가 따라 친 명령이 길었던 것은 나머지 셋이 그 안에 섞여 있었기 때문이다. 걸음마다 나눠서 본다.

## 2. 노드 준비

컨트롤 플레인이든 워커 노드든 준비는 같다. 다섯 대 모두에서 한다. 서버는 메모리가 2GB 이상이어야 하고, 컨트롤 플레인이 될 서버는 CPU가 둘 이상이어야 한다. 이름도 서로 달라야 하므로 `cp-1`, `cp-2`, `cp-3`, `worker-1`, `worker-2`로 지었다. 가상 머신을 복제해서 만들었다면 [MAC 주소와 `product_uuid`](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/#verify-mac-address)(기계마다 하나씩 붙는 번호)까지 같을 수 있다. 서버마다 `ip link`와 `sudo cat /sys/class/dmi/id/product_uuid`를 쳐서 견주어 본다. 명령은 우분투 24.04를 기준으로 적었다.

### 커널 설정 하나

노드는 라우터 노릇을 한다. 31장에서 보았듯이 파드가 보낸 패킷은 노드의 한 랜카드로 들어와 다른 랜카드로 나간다. 그런데 리눅스는 제게 온 것이 아닌 패킷을 처음에는 넘겨주지 않는다. 이것을 켜 둔다.

```bash
echo 'net.ipv4.ip_forward = 1' | sudo tee /etc/sysctl.d/k8s.conf
sudo sysctl --system
```

[공식 문서가 요구하는 커널 설정](https://kubernetes.io/docs/setup/production-environment/container-runtimes/#prerequisite-ipv4-forwarding-optional)은 이것 하나다. 개발자가 따라 한 글에는 `br_netfilter`와 `bridge-nf-call-iptables`도 있었다. 예전에는 문서에 있었지만 지금은 빠졌고, 노트북의 kind 노드에도 이 설정이 없는데 서비스가 잘 된다. [flannel](https://github.com/flannel-io/flannel)처럼 이것이 필요한 CNI가 있으니, 고른 CNI의 문서에 있을 때만 켠다.

스왑도 정해야 한다. 스왑은 메모리가 모자랄 때 디스크를 메모리처럼 쓰는 기능이다. kubelet은 스왑이 켜진 서버에서는 [시작하기를 거절하는 것이 기본](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/#swap-configuration)이다. 1.34부터는 설정을 바꿔 정식으로 쓸 수도 있지만, 메모리 한도를 넘긴 앱이 느려질지 죽을지까지 따져야 한다. 처음 세울 때는 끄는 쪽이 간단하다. `sudo swapoff -a`를 치고, 서버를 껐다 켜도 꺼져 있도록 `/etc/fstab`에서 스왑 줄을 지운다.

### 컨테이너 런타임

10장에서 본 containerd를 깐다. 우분투가 주는 `containerd` 패키지는 2.2.1인데, containerd 쪽에서 [지원을 이미 끝낸 판](https://containerd.io/releases/)이다. 도커의 저장소에는 더 새것이 `containerd.io`라는 이름으로 있다. [도커의 설치 안내](https://docs.docker.com/engine/install/ubuntu/)대로 저장소를 더하고 이것 하나만 깔면 된다. 2026년 12월에는 2.4.3이 깔린다.

```bash
sudo apt-get install -y containerd.io
```

깔기만 해서는 쓸 수 없다. 이 패키지에 든 설정 파일을 열어 보면 주석을 뺀 줄이 하나뿐이다.

```text
disabled_plugins = ["cri"]
```

CRI는 kubelet이 런타임에게 일을 시킬 때 쓰는 말이다. 도커만 쓰는 사람에게는 필요 없어서 꺼 둔 것인데, 이대로면 kubelet이 말을 걸 수 없다. 그래서 설정 파일을 통째로 기본값으로 바꾸고, 그 가운데 한 줄을 더 고친다.

```bash
containerd config default \
  | sed 's/SystemdCgroup = false/SystemdCgroup = true/' \
  | sudo tee /etc/containerd/config.toml > /dev/null
sudo systemctl restart containerd
```

`SystemdCgroup`은 3장에서 본 cgroup 폴더를 누가 만들지 정한다. 요즘 리눅스에서는 systemd가 이미 cgroup을 관리하고 있다. containerd가 따로 만들면 한 서버에 관리하는 이가 둘이 되므로 systemd에게 맡긴다. kubelet은 런타임이 어느 쪽인지 [물어보고 저절로 맞춘다](https://kubernetes.io/docs/setup/production-environment/container-runtimes/#systemd-cgroup-driver).

::: warning 옛 글의 설정을 붙여 넣지 않는다
containerd 2.x는 설정의 칸 이름이 1.x와 다르다. `io.containerd.grpc.v1.cri`로 시작하는 옛 칸을 새 설정 파일에 덧붙이면, 경고 한 줄만 로그에 남기고 무시한다. 오류가 나지 않으니 켜진 줄 알기 쉽다. 위처럼 새 기본값에서 한 줄만 바꾸는 편이 안전하다.
:::

### kubelet, kubeadm, kubectl

쿠버네티스의 패키지 저장소는 마이너 판마다 주소가 따로 있다. 1.37을 깔 것이므로 주소에 `v1.37`을 적는다.

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl gpg
curl -fsSL https://pkgs.k8s.io/core:/stable:/v1.37/deb/Release.key \
  | sudo gpg --dearmor -o /etc/apt/keyrings/kubernetes-apt-keyring.gpg
echo 'deb [signed-by=/etc/apt/keyrings/kubernetes-apt-keyring.gpg] https://pkgs.k8s.io/core:/stable:/v1.37/deb/ /' \
  | sudo tee /etc/apt/sources.list.d/kubernetes.list
sudo apt-get update
sudo apt-get install -y kubelet kubeadm kubectl
sudo apt-mark hold kubelet kubeadm kubectl
```

마지막 줄의 `hold`는 운영체제를 업데이트할 때 이 셋이 따라 올라가지 않게 묶는다. 판은 정해진 순서로만 올려야 하는데, 그 순서가 [다음 장](/study/kubernetes/49-upgrade-drain)의 이야기다.

여기까지 하고 kubelet의 상태를 보면 10초쯤마다 죽었다 다시 뜨고 있다. 무엇을 해야 하는지 적힌 설정이 아직 없어서다. kubeadm이 그 설정을 줄 때까지 [기다리는 모습](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/#component-installation)이니 고치려 들지 않아도 된다.

### 열어 둘 문

31장에서 방화벽 때문에 고생했으니 이번에는 포트를 먼저 연다. 모두 [노드끼리 주고받는 길](https://kubernetes.io/docs/reference/networking/ports-and-protocols/)이고, 6443번만 kubectl을 쓰는 사람에게도 연다.

| 어디에 | 포트 | 누가 부르나 |
|---|---|---|
| 컨트롤 플레인 | 6443 | 모든 노드, kubectl |
| 컨트롤 플레인 | 2379, 2380 | API 서버와 etcd끼리 |
| 모든 노드 | 10250 | API 서버 |
| 모든 노드 | CNI가 쓰는 포트 | 노드끼리 |

10250번은 13장에서 본 `kubectl logs`가 지나는 문이다. CNI의 포트는 고른 것에 따라 다르다. 시험용 클러스터에서 막혀 있던 UDP 8472번이 flannel의 것이었다. 노드포트를 쓸 생각이면 30000~32767번도 연다.

준비가 됐는지는 kubeadm에게 묻는다. `init`이 맨 먼저 하는 사전 점검만 따로 돌리는 명령이 있다.

```bash
sudo kubeadm init phase preflight
```

준비를 일부러 빠뜨린 컨테이너에서 돌려 보니 이렇게 나왔다. 긴 줄은 잘랐다.

```text
[preflight] Some fatal errors occurred:
	[ERROR CRI]: could not connect to the container runtime: … dial unix /var/run/containerd/containerd.sock: connect: no such file or directory
	…
	[ERROR FileContent--proc-sys-net-ipv4-ip_forward]: /proc/sys/net/ipv4/ip_forward contents are not set to 1
[preflight] If you know what you are doing, you can make a check non-fatal with `--ignore-preflight-errors=...`
```

첫 줄은 containerd가 없다는 말이고, 다음은 커널 설정을 빠뜨렸다는 말이다. 맨 끝에 검사를 건너뛰는 옵션을 알려 주지만, 그 옵션이 필요하다면 앞의 준비로 돌아가는 것이 먼저다.

## 3. 컨트롤 플레인 세우기

이제 `cp-1`에서 클러스터를 만든다.

```bash
sudo kubeadm init \
  --control-plane-endpoint=k8s-api.saessak.example:6443 \
  --pod-network-cidr=10.244.0.0/16 \
  --upload-certs
```

첫 옵션은 이 클러스터의 API 서버를 부를 이름이다. 서버의 주소를 적지 않고 이름을 만들어 적었다. 지금은 이 이름이 `cp-1`을 가리키게 해 둔다. 왜 굳이 이름인지는 5절에서 드러난다. 둘째는 파드가 받을 주소의 범위인데, 사무실이 이미 쓰는 주소와 [겹치지 않게](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/#pod-network) 고른다. 겹치면 노드가 사무실의 서버로 갈 패킷을 파드에게 보낸다. 셋째는 컨트롤 플레인을 더 붙일 때 쓴다.

### 먼저 연습해 보기

`init`에는 무엇을 할지 보여 주기만 하는 `--dry-run`이 있다. 노드 이미지에 kubeadm이 들어 있으니 노트북에서도 해 볼 수 있다. 버려도 되는 컨테이너에서 돌리므로 쓰던 클러스터는 건드리지 않는다.

```bash
docker run --rm --hostname cp-1 --entrypoint kubeadm kindest/node:v1.37.0 \
  init --dry-run --skip-phases=preflight \
  --control-plane-endpoint=k8s-api.saessak.example:6443 \
  --pod-network-cidr=10.244.0.0/16 --upload-certs > init.txt 2>&1
grep '^\[' init.txt | grep -v '^\[dryrun'
```

```text
[init] Using Kubernetes version: v1.37.4
[certs] Using certificateDir folder …
[certs] Generating "ca" certificate and key
[certs] Generating "apiserver" certificate and key
[certs] apiserver serving cert is signed for DNS names [cp-1 k8s-api.saessak.example kubernetes …] and IPs [10.96.0.1 172.17.0.2]
…
[kubeconfig] Writing "admin.conf" kubeconfig file
[kubeconfig] Writing "super-admin.conf" kubeconfig file
…
[etcd] Creating static Pod manifest for local etcd in …
[control-plane] Creating static Pod manifest for "kube-apiserver"
[control-plane] Creating static Pod manifest for "kube-controller-manager"
[control-plane] Creating static Pod manifest for "kube-scheduler"
[kubelet-start] Writing kubelet configuration to file …
[wait-control-plane] Waiting for the kubelet to boot up the control plane as static Pods …
[upload-config] Storing the configuration used in ConfigMap "kubeadm-config" in the "kube-system" Namespace
…
[upload-certs] Storing the certificates in Secret "kubeadm-certs" in the "kube-system" Namespace
…
[mark-control-plane] Marking the node cp-1 as control-plane by adding the taints [node-role.kubernetes.io/control-plane:NoSchedule]
[bootstrap-token] Using token: 937g8c.b30fswuorfgrymwp
…
[addons] Applied essential addon: CoreDNS
[addons] Applied essential addon: kube-proxy
```

대괄호 안이 단계의 이름이다. 중간에 멈추면 마지막으로 나온 이름이 멈춘 자리다. 줄은 많지만 하는 일은 셋으로 묶인다.

![kubeadm init이 파일을 쓰고, kubelet이 정적 파드를 띄우고, 그 뒤 API 서버에 적는 열 단계](/images/study-kubernetes/48-init-order-light.png)
![kubeadm init이 파일을 쓰고, kubelet이 정적 파드를 띄우고, 그 뒤 API 서버에 적는 열 단계](/images/study-kubernetes/48-init-order-dark.png)

4번까지는 파일을 쓸 뿐이다. 부품들이 서로를 알아볼 인증서와 열쇠를 만들고(2번), 그것을 담은 kubeconfig를 부품마다 하나씩 쓰고(3번), 컨트롤 플레인 네 부품의 매니페스트를 `/etc/kubernetes/manifests`에 놓는다(4번). 이때까지 떠 있는 것은 아무것도 없다.

가운데를 맡는 것이 kubelet이다. kubeadm이 설정을 주고 시작시키면(5번), kubelet은 폴더의 매니페스트를 읽어(6번) 넷을 띄운다(7번). 13장에서 API 서버를 띄운 것이 누구냐고 물었을 때의 답이 이 장면이다. kubeadm은 API 서버가 답할 때까지 기다린다(8번). 여기서 오래 멈춰 있으면 kubeadm이 아니라 kubelet과 컨테이너를 봐야 한다. `journalctl -u kubelet`과 `crictl ps -a`가 볼 곳이다.

API 서버가 답하면 나머지는 거기에 적는 일이다. 방금 쓴 설정을 컨피그맵으로 남기고, 앱의 파드가 오지 않도록 이 노드에 27장에서 본 테인트를 붙이고, 다른 서버를 들일 토큰을 만든다(9번). CoreDNS와 kube-proxy도 이때 올라간다(10번).

### init이 남긴 것

kind의 컨트롤 플레인 노드에도 같은 자리에 같은 것이 있다.

```bash
docker exec saessak-control-plane ls /etc/kubernetes /etc/kubernetes/manifests
```

```text
/etc/kubernetes:
admin.conf
controller-manager.conf
kubelet.conf
manifests
pki
scheduler.conf
super-admin.conf

/etc/kubernetes/manifests:
etcd.yaml
kube-apiserver.yaml
kube-controller-manager.yaml
kube-scheduler.yaml
```

`admin.conf`가 kubectl에게 줄 파일이다. `init`은 끝에 이것을 자기 폴더로 옮기는 세 줄을 알려 준다.

```bash
mkdir -p $HOME/.kube
sudo cp -i /etc/kubernetes/admin.conf $HOME/.kube/config
sudo chown $(id -u):$(id -g) $HOME/.kube/config
```

사람마다 신분증을 따로 만드는 [51장](/study/kubernetes/51-certificates-access)까지는 소라도 이 파일을 노트북에 복사해 쓴다. 그러면 노드에 접속하지 않고 노트북에서 `kubectl`을 칠 수 있다. 편한 만큼 조심할 파일이다. 이것을 가진 사람은 클러스터에서 못 하는 일이 없으니, 개발자에게 메신저로 보내 줄 것은 아니다. `super-admin.conf`는 권한 설정이 망가졌을 때 쓰는 비상용이라 [따로 옮겨 숨겨 두라](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/#more-information)고 한다. `pki` 폴더의 인증서는 거의 모두 1년짜리다. 만료일을 챙기는 일도 51장의 몫이다.

### 이 폴더를 직접 고칠 때

감사 로그를 켜는 것처럼 API 서버의 옵션을 바꿀 일이 생긴다. 정적 파드이므로 `kubectl`이 아니라 `manifests` 폴더의 파일을 고친다. kubelet이 20초쯤 안에 알아채고 그 파드를 새로 띄운다. 이때 조심할 것이 셋 있다.

첫째, 고치기 전에 뜬 사본을 이 폴더에 두지 않는다. kubelet은 [이름이 점으로 시작하지 않는 파일을 모두](https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/#configuration-files) 매니페스트로 읽는다. `kube-apiserver.yaml.bak`도 예외가 아니어서, 고친 것 대신 옛것이 뜰 수 있다. 사본은 다른 폴더로 옮긴다.

둘째, 오타를 내면 API 서버가 뜨지 못하고 `kubectl`도 함께 끊긴다. 물어볼 상대가 없으니 노드에서 `crictl ps -a`로 죽은 컨테이너를 찾고 `crictl logs`로 까닭을 읽는다. 컨트롤 플레인이 여럿이면 한 대씩 고치고, 뜨는 것을 본 다음에 옆 노드로 간다.

셋째, 고친 것을 kubeadm에게도 알려 둔다. kubeadm은 처음의 설정을 클러스터 안에 적어 두었다.

```bash
kubectl get configmap kubeadm-config -n kube-system -o jsonpath='{.data.ClusterConfiguration}'
```

```text
apiServer:
  …
apiVersion: kubeadm.k8s.io/v1beta4
…
controlPlaneEndpoint: saessak-control-plane:6443
…
etcd:
  local:
    dataDir: /var/lib/etcd
…
kubernetesVersion: v1.37.0
networking:
  dnsDomain: cluster.local
  podSubnet: 10.244.0.0/16
  serviceSubnet: 10.96.0.0/16
…
```

판을 올릴 때 kubeadm은 이 설정을 보고 매니페스트를 새로 쓴다. 파일만 고치고 여기를 그대로 두면, 몇 달 뒤 판을 올린 날 옵션이 옛날로 돌아간다. [고치는 순서](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-reconfigure/)는 공식 문서에 있다.

## 4. CNI를 깔기 전에는 NotReady

`init`이 성공했다는 말을 보고 노드를 물으면 실망스러운 답이 온다.

```bash
kubectl get nodes
kubectl describe node cp-1
```

```text
NAME   STATUS     ROLES           AGE   VERSION
cp-1   NotReady   control-plane   40s   v1.37.4

…
Conditions:
  Type    Status  …  Reason           Message
  ----    ------  …  ------           -------
  …
  Ready   False   …  KubeletNotReady  container runtime network not ready: NetworkReady=false reason:NetworkPluginNotReady message:Network plugin returns error: cni plugin not initialized
```

메시지의 끝에 까닭이 있다. CNI 플러그인이 아직 없다. kubelet은 containerd에게 네트워크가 준비됐는지 묻고, 그 답을 노드의 상태에 그대로 옮긴다. `init`은 CNI를 깔아 주지 않으므로 누가 세우든 이 자리를 한 번은 지난다.

이때 `kube-system`을 보면 파드가 둘로 갈려 있다. 컨트롤 플레인의 넷과 kube-proxy는 떠 있는데 CoreDNS는 `Pending`이다. 앞의 것들은 노드의 주소를 그대로 쓰는 파드라 CNI가 없어도 된다. CoreDNS는 제 주소를 받아야 하고, 준비되지 않은 노드에는 아무나 앉지 못하게 테인트가 붙어 있다.

이제 CNI를 고른다. 연습용 클러스터에서는 [38장](/study/kubernetes/38-network-policy)이 끝나고 네트워크 폴리시를 지웠지만, 여기에는 앱을 올릴 때부터 걸어 둘 생각이다. 그래서 네트워크 폴리시를 지키는 Calico를 골랐다.

깔기 전에 맞춰 볼 것이 하나 있다. CNI도 파드에게 줄 주소의 범위를 알아야 하고, 그것이 `init`에 준 `--pod-network-cidr`와 다르면 파드는 떠도 서로 닿지 않는다. Calico의 이 파일은 kubeadm에 준 범위를 [스스로 찾아 쓰므로](https://docs.tigera.io/calico/latest/getting-started/kubernetes/self-managed-onprem/onpremises) 고칠 것이 없다. 다른 CNI라면 설치 문서에서 kubeadm과 함께 쓰는 법부터 확인한다. 어느 것이든 하나만 깐다.

```bash
kubectl apply -f https://raw.githubusercontent.com/projectcalico/calico/v3.33.1/manifests/calico.yaml
kubectl wait --for=condition=Ready node/cp-1 --timeout=3m
```

kind도 같은 자리를 지나갔다. 12장의 클러스터가 만들어지던 때의 이벤트를 시각 순서로 옮기면 이렇다.

| 지난 시간(초) | 일어난 일 |
|---:|---|
| 0 | 컨트롤 플레인의 정적 파드 넷이 시작 |
| 8 | CoreDNS가 `FailedScheduling`, kube-proxy와 CNI는 뜸 |
| 12 | 워커 노드 둘이 등록됨 |
| 19 | 컨트롤 플레인이 `Ready` |
| 26 | 워커 노드 둘이 `Ready` |

등록되고 `Ready`가 되기까지 워커 노드도 14초를 기다렸다. 새 노드가 붙으면 CNI의 파드가 그 노드에도 하나씩 떠야 하기 때문이다. 그러니 붙은 지 얼마 안 된 노드가 `NotReady`이면 잠깐 두고, 몇 분이 지나도 그대로이면 그 노드의 CNI 파드부터 본다.

### 노드 붙이기

`init`은 맨 끝에 명령 둘을 알려 주었다. 그 가운데 짧은 것이 워커 노드의 몫이다. 연습할 때 만든 `init.txt`의 끝에도 있다.

```bash
sudo kubeadm join k8s-api.saessak.example:6443 --token 937g8c.b30fswuorfgrymwp \
  --discovery-token-ca-cert-hash sha256:{init이 알려 준 값}
```

이 명령을 `worker-1`에서 치면 처음 보는 둘이 만난다. 새 서버는 저쪽이 정말 새싹농장의 API 서버인지 모르고, API 서버는 이쪽이 들여도 되는 서버인지 모른다. 명령에 든 값 둘이 그 확인을 하나씩 맡는다.

![새 서버가 CA의 해시로 상대를 확인하고, 토큰으로 인증서를 신청해 받은 다음 노드로 등록되는 여섯 단계](/images/study-kubernetes/48-join-light.png)
![새 서버가 CA의 해시로 상대를 확인하고, 토큰으로 인증서를 신청해 받은 다음 노드로 등록되는 여섯 단계](/images/study-kubernetes/48-join-dark.png)

새 서버는 받아 온 CA 인증서의 해시가 명령에 적힌 값과 같은지 본다(2번). 누가 중간에서 API 서버인 척하면 여기서 어긋난다. 그다음 토큰을 내민다(3번). **부트스트랩 토큰**(bootstrap token)이라고 하는 임시 출입증인데, 이것으로 할 수 있는 일은 제 이름의 인증서를 신청하는 것 정도다. 컨트롤러 매니저가 신청을 승인하면(4번) kubelet은 받은 인증서로 다시 접속하고(6번), 토큰은 더 쓰지 않는다. kind로 막 만든 클러스터에서 `kubectl get csr`을 치면 그 자취가 있다. 필요한 칸만 남겼다.

```text
SIGNERNAME                                    REQUESTOR                 CONDITION
kubernetes.io/kube-apiserver-client-kubelet   system:bootstrap:abcdef   Approved,Issued
```

신청한 이의 이름 끝에 붙은 `abcdef`가 토큰의 앞부분이다. 승인된 신청은 한 시간쯤 뒤에 지워지므로 오래된 클러스터에서는 아무것도 나오지 않는다.

토큰은 [24시간이면 끝난다](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/adding-linux-nodes/). 명령을 적어 두었다가 다음 달에 서버를 더 붙이려고 치면 거절당한다. 그때는 컨트롤 플레인에서 새 토큰과 함께 명령을 통째로 다시 받는다.

```bash
sudo kubeadm token create --print-join-command
```

노드가 다 붙으면 CoreDNS를 한 번 다시 띄운다. 노드가 하나뿐일 때 떴기 때문에 둘 다 `cp-1`에 앉아 있다.

```bash
kubectl -n kube-system rollout restart deployment coredns
```

13장에서 노트북의 CoreDNS 둘이 모두 컨트롤 플레인에 있던 것도 같은 까닭이었다. 끝으로 farm-api를 올리고, 서로 다른 노드에 있는 파드끼리 불러 본다. 시험용 클러스터는 모두 `Running`인데도 노드를 건너는 길이 끊겨 있었다. `Ready`만 보고 끝내면 같은 일을 또 겪는다.

## 5. 컨트롤 플레인을 셋으로

시험용 클러스터가 죽은 것은 컨트롤 플레인이 한 대였기 때문이다. 이번에는 서버 셋에 나눠 둔다. 그런데 API 서버가 셋이 되면 kubectl과 kubelet은 그 가운데 누구를 불러야 할까. 저마다 하나씩 골라 적어 두면, 그 서버가 꺼진 날 거기에 적어 둔 노드가 모두 끊긴다. 그래서 앞에 로드밸런서를 두고 모두 그 주소만 부르게 한다.

![로드밸런서 뒤에 API 서버와 etcd와 스케줄러, 컨트롤러 매니저를 갖춘 컨트롤 플레인 셋이 선 모습](/images/study-kubernetes/48-three-control-planes-light.png)
![로드밸런서 뒤에 API 서버와 etcd와 스케줄러, 컨트롤러 매니저를 갖춘 컨트롤 플레인 셋이 선 모습](/images/study-kubernetes/48-three-control-planes-dark.png)

3절에서 이름을 적은 까닭이 이것이다. `k8s-api.saessak.example`은 노드마다 kubelet의 접속 설정에 적히고, API 서버의 인증서에도 들어갔다. 이름이 가리키는 곳을 `cp-1`에서 로드밸런서로 바꾸기만 하면 노드도 인증서도 고칠 것이 없다. 처음에 [이 옵션 없이 만든 클러스터](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/#considerations-about-apiserver-advertise-address-and-controlplaneendpoint)를 나중에 여러 대로 늘리는 것은 kubeadm이 지원하지 않는다. 지금은 한 대로 시작하더라도 이름은 적어 둔다.

로드밸런서는 내용을 열어 보지 않고 6443번의 연결을 그대로 넘기면 된다. 다만 이것이 한 대뿐이면 죽는 자리가 여기로 옮겨 온 것밖에 되지 않는다. 사무실에서는 HAProxy 둘이 주소 하나를 번갈아 맡게 하거나, 컨트롤 플레인 노드에서 kube-vip를 돌리는 방법을 [흔히 쓴다](https://github.com/kubernetes/kubeadm/blob/main/docs/ha-considerations.md).

앞이 준비되면 `cp-2`와 `cp-3`에서 차례로 붙인다. `init`이 알려 준 두 명령 가운데 긴 쪽이다.

```bash
sudo kubeadm join k8s-api.saessak.example:6443 --token 937g8c.b30fswuorfgrymwp \
  --discovery-token-ca-cert-hash sha256:{init이 알려 준 값} \
  --control-plane --certificate-key {init이 알려 준 열쇠}
```

컨트롤 플레인 셋은 같은 CA와 같은 서명 열쇠를 나눠 가져야 한다. 열쇠가 다르면 `cp-1`이 내준 인증서와 토큰을 `cp-2`가 알아보지 못한다. `--upload-certs`가 그것을 암호화해 클러스터에 올려 두었고, `--certificate-key`가 푸는 열쇠다. 오래 두기에는 위험한 것이라 [두 시간 뒤에 지워진다](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/#steps-for-the-first-control-plane-node). 늦었다면 `cp-1`에서 `sudo kubeadm init phase upload-certs --upload-certs`를 쳐서 다시 올린다.

붙을 때마다 그 노드의 etcd도 한 식구가 된다. 셋이 같은 내용을 나눠 갖고, 무엇을 적든 과반인 둘이 적었다고 답해야 끝난 것으로 친다. 그래서 하나가 꺼져도 나머지 둘로 돌아간다. 둘까지만 붙이고 멈추면 한 대일 때보다 나을 것이 없는데, 그 셈은 [50장](/study/kubernetes/50-etcd-backup)에서 한다. etcd를 다른 서버로 떼어 놓는 [구성](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/ha-topology/)도 있다. 서로의 고장에 덜 휘말리지만 서버가 여섯 대 든다.

### 셋이 떠 있어도 하나만 일하는 것

그림에서 스케줄러와 컨트롤러 매니저는 `cp-1`의 것에만 색을 칠했다. 16장에서 컨트롤러 둘이 한꺼번에 세면 파드를 두 번 만든다고 했다. 그래서 셋이 떠 있어도 표시를 쥔 하나만 일하고 나머지는 기다린다. 누가 쥐고 있는지는 노트북에서도 보인다. API 서버가 저마다 남기는 줄은 덜어 냈다.

```bash
kubectl get lease -n kube-system
```

```text
NAME                      HOLDER                                                       AGE
…
kube-controller-manager   saessak-control-plane_31f7e57b-4c5b-4a97-8db4-bbe33c0e7158   4d11h
kube-scheduler            saessak-control-plane_31d5d3be-b0ff-4205-8c74-07650a3fe0a4   4d11h
```

`HOLDER`의 앞부분이 노드 이름이다. 쥔 쪽은 몇 초마다 이 표시를 새로 적는다. 노드가 꺼져 제때 적지 못하면, 기다리던 다른 하나가 제 이름으로 바꿔 적고 일을 넘겨받는다. 두 줄의 이름이 서로 달라도 이상한 것이 아니다. 표시는 부품마다 따로 쥔다.

### 다시 세워야 할 때

중간에 잘못돼 처음부터 하고 싶으면 `init`을 다시 치기 전에 그 노드에서 `sudo kubeadm reset`을 친다. 만들어 둔 파일과 etcd의 자료를 지워 `init` 앞으로 되돌리는 명령이다. 도는 클러스터의 컨트롤 플레인에서 치면 그 노드의 etcd도 사라지니, 어느 서버에 접속해 있는지 꼭 보고 친다.

이렇게 세우고 나서 소라의 공책에는 정한 것 네 가지가 남았다. API 서버의 이름, 파드와 서비스의 주소 범위, 고른 CNI와 그 판, 컨테이너 런타임의 판이다. 명령은 문서에 다시 나오지만 이 넷은 어디에도 없다. 다음에 누가 세우더라도 같은 클러스터가 나오려면 이것이 있어야 한다.

::: tip 핵심 정리
- kubeadm이 하는 일은 컨트롤 플레인을 세우고(`init`) 서버를 붙이는(`join`) 것까지다. 런타임과 kubelet, CNI는 사람이 고르고 깐다.
- `init`은 먼저 인증서와 매니페스트를 파일로 쓴다. 띄우는 것은 kubelet이고, API 서버가 답한 뒤에야 나머지를 클러스터에 적는다.
- `init` 직후의 `NotReady`는 고장이 아니다. CNI를 깔면 풀린다.
- `join`의 해시는 새 서버가 클러스터를, 토큰은 클러스터가 새 서버를 확인하는 값이다. 토큰은 24시간 뒤에 끝난다.
- 한 대로 시작하더라도 `--control-plane-endpoint`에 이름을 적는다. 나중에 셋으로 늘릴 길이 이것 하나로 갈린다.
- `/etc/kubernetes/manifests`에는 사본을 두지 않고, 고친 것은 `kubeadm-config`에도 적는다.
:::

## 문제로 확인하기

::: quiz 확인
서버 한 대에서 `kubeadm init`이 성공했다. 5분이 지났는데도 이렇게 나온다. 무엇을 해야 하는가?

```text
NAME   STATUS     ROLES           AGE   VERSION
cp-1   NotReady   control-plane   5m    v1.37.4

NAME                           READY   STATUS
coredns-559f6c778d-6xk2p       0/1     Pending
etcd-cp-1                      1/1     Running
kube-apiserver-cp-1            1/1     Running
kube-controller-manager-cp-1   1/1     Running
kube-proxy-7l4wd               1/1     Running
kube-scheduler-cp-1            1/1     Running
```

1. `kubeadm reset`을 하고 `init`을 다시 한다
2. CNI를 깐다
3. CoreDNS 파드를 지워 다시 뜨게 한다
4. 워커 노드를 붙여 CoreDNS가 앉을 자리를 만든다

답: 2

목록에 CNI의 파드가 없다. `init`은 CNI를 깔아 주지 않으므로, 깔 때까지 노드는 `NotReady`이고 제 주소가 필요한 CoreDNS는 `Pending`으로 기다린다. 컨트롤 플레인의 네 부품은 모두 떠 있으니 다시 세울 까닭이 없다.

워커 노드를 붙여도 그 노드 역시 CNI가 없어 `NotReady`가 된다. 준비되지 않은 노드가 하나 더 늘 뿐이다.
:::

::: quiz 확인
`kubeadm init`이 다음 줄까지 찍고 멈췄다. 이때 `/etc/kubernetes/manifests`의 파일 수와 떠 있는 컨트롤 플레인 파드의 수는 어떻게 되는가?

```text
[etcd] Creating static Pod manifest for local etcd in …
[control-plane] Creating static Pod manifest for "kube-apiserver"
[control-plane] Creating static Pod manifest for "kube-controller-manager"
[control-plane] Creating static Pod manifest for "kube-scheduler"
```

1. 파일 0, 파드 0
2. 파일 4, 파드 4
3. 파일 4, 파드 0
4. 파일 4, 파드 1

답: 3

여기까지는 파일을 쓰는 단계다. 매니페스트 넷은 놓였지만, 그것을 읽어 띄울 kubelet은 아직 설정을 받지 못해 죽었다 뜨기를 되풀이하고 있다. 다음 단계인 `kubelet-start`에서 설정을 받고 나서야 넷이 뜬다.

파일이 있으니 파드도 있을 것이라고 보면 2번을 고르게 된다. 정적 파드도 띄우는 이가 있어야 뜬다.
:::

::: quiz 확인
석 달 전 `kubeadm init --pod-network-cidr=10.244.0.0/16`으로 컨트롤 플레인 한 대짜리 클러스터를 세웠다. 이제 컨트롤 플레인을 셋으로 늘리려 한다. 어떻게 되는가?

1. `kubeadm join`에 `--control-plane`만 붙이면 된다
2. 새 토큰을 만들어 `cp-2`와 `cp-3`에서 `init`을 다시 한다
3. 로드밸런서를 앞에 두면 kubeadm이 노드의 설정까지 바꿔 준다
4. 모두가 함께 부를 이름을 적지 않고 세워서, kubeadm이 지원하는 길이 없다

답: 4

`--control-plane-endpoint`가 빠졌다. 이 옵션이 없으면 노드의 접속 설정과 API 서버의 인증서에 첫 서버의 것만 들어간다. 그런 클러스터를 여러 대로 늘리는 것은 kubeadm이 지원하지 않으므로, 이름을 정해 새로 세우고 앱을 옮기는 편이 낫다.

`cp-2`에서 `init`을 하면 기존 클러스터에 붙는 것이 아니라 상관없는 새 클러스터가 하나 더 생긴다.
:::

## 다음 챕터

[판 올리기와 노드 점검](/study/kubernetes/49-upgrade-drain)에서는 이 클러스터를 멈추지 않고 새 판으로 올린다. 언제까지 지원되는지 확인하고, 컨트롤 플레인부터 한 대씩 바꾸고, 노드를 비웠다가 되돌린다.
