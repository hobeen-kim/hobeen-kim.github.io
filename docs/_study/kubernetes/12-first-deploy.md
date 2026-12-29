---
title: "클러스터를 만들고 첫 배포"
description: "노트북에 서버 세 대짜리 쿠버네티스 클러스터를 만들고 앱을 올린다. 지우면 다시 생기고, 파일 한 줄로 판이 바뀌고, 잘못 올린 판을 되돌리는 모습을 실제 출력으로 따라간다."
date: 2026-12-24
tags: [쿠버네티스, kind, kubectl, 파드, 디플로이먼트, 서비스]
prev: /study/kubernetes/11-why-kubernetes
next: /study/kubernetes/13-cluster-components
---

# 클러스터를 만들고 첫 배포

## 면접 질문

::: details Q1. (기본) 파드, 디플로이먼트, 서비스는 각각 무슨 일을 하는가?
파드는 컨테이너를 감싸 노드에 띄우는 가장 작은 단위다. 디플로이먼트는 어떤 파드가 몇 개 떠 있어야 하는지를 적어 둔 것으로, 모자라면 새로 만들고 틀이 바뀌면 조금씩 갈아 끼운다. 서비스는 그 파드들에게 바뀌지 않는 이름과 주소를 주고, 들어온 요청을 그 가운데 하나에게 넘긴다. 셋을 잇는 것은 라벨이다. 디플로이먼트도 서비스도 이름이 아니라 라벨로 파드를 찾으므로, 파드가 새로 만들어져 이름과 주소가 바뀌어도 고칠 것이 없다.
:::

::: details Q2. (기본) 파드를 직접 만들지 않고 디플로이먼트로 만드는 까닭은 무엇인가?
직접 만든 파드는 지워지거나 노드가 죽으면 그것으로 끝이기 때문이다. 클러스터에 적힌 것이 그 파드 하나뿐이라 되살릴 근거가 없다. 디플로이먼트에는 파드의 틀과 수가 적혀 있어서, 떠 있는 수가 모자라면 같은 틀로 새 파드를 만든다. 지운 파드가 되살아나는 것은 아니므로 이름과 IP 주소가 바뀌고, 안에 적어 둔 파일은 남지 않는다.
:::

::: details Q3. (기본) 같은 매니페스트를 `kubectl apply`로 두 번 넣으면 어떻게 되는가?
두 번째에는 `unchanged`라고만 나오고 아무 일도 생기지 않는다. `apply`는 만들라는 명령이 아니라 파일에 적힌 대로 맞춰 놓으라는 명령이다. 이미 맞으면 할 일이 없고, 파일에서 한 줄을 고쳤으면 그 차이만 클러스터에 반영한다. 그래서 처음 띄울 때도, 파드 수를 바꿀 때도, 새 판을 올릴 때도 같은 명령을 쓴다.
:::

::: details Q4. (심화) 없는 이미지로 새 판을 올렸는데도 앱은 계속 답한다. 까닭은 무엇이고, 어떻게 되돌리는가?
디플로이먼트가 새 파드가 뜬 것을 보고 나서 옛 파드를 내리기 때문이다. 새 파드가 이미지를 받지 못하면 롤아웃은 그 자리에서 멈추고, 남아 있는 옛 파드가 요청을 받는다. 멈췄다는 사실은 `kubectl apply`의 출력에 나오지 않으므로 `kubectl rollout status`로 확인해야 한다. 저절로 되돌아가지도 않는다. 매니페스트를 앞의 판으로 고쳐 다시 넣거나, 급하면 `kubectl rollout undo`를 친다. `undo`를 썼다면 파일에는 잘못된 판이 남아 있으니 파일도 고쳐 둔다.
:::

::: info 학습 목표
- kind로 노드 셋짜리 클러스터를 만들고, 쓸 준비가 됐는지 확인할 수 있다.
- 내 도커에는 있는 이미지인데 파드가 뜨지 않을 때, 출력에서 까닭을 찾아 고칠 수 있다.
- 디플로이먼트와 서비스를 매니페스트로 적어 앱을 올리고, 요청을 보내 볼 수 있다.
- 파드를 지웠을 때 무엇이 새로 생기고 무엇이 그대로인지 설명할 수 있다.
- 파일을 고쳐 파드 수와 앱의 판을 바꾸고, 잘못 올린 판을 되돌릴 수 있다.
:::

::: tip 시작하기 전에
[5장](/study/kubernetes/05-dockerfile)에서 구운 이미지 둘을 쓴다. `docker images farm-api`에 `1.0`과 `2.0`이 보이지 않으면 5장부터 따라 한다.
:::

새벽에 서버가 죽고 난 뒤, 소라는 그동안 손으로 해 온 일을 목록으로 적어 보았다. 앱을 어느 서버에 띄울지 고르고, 죽으면 다시 띄우고, 손님이 몰리면 늘리고, 새 판으로 바꾸고, 앱끼리 서로 찾게 해 주는 일이었다. 쿠버네티스가 이 다섯 가지를 대신한다는 말은 11장에서 들었다. 하지만 운영을 맡기려면 들은 것만으로는 모자란다.

그래서 노트북에서 먼저 시험해 보기로 했다. 서버 세 대짜리 환경을 노트북 안에 만들어 farm-api를 올린다. 잘 도는 앱을 일부러 지워 보고, 있지도 않은 판도 올려 본다. 그러면서 목록의 일이 정말 사람 손을 떠나는지 하나씩 확인한다. 명령을 순서대로 따라 치면, 장이 끝날 때쯤에는 읽는 사람의 노트북에도 farm-api가 떠 있다.

## 1. 노트북에 클러스터 만들기

쿠버네티스는 서버 여러 대를 한 덩어리로 묶어 다룬다. 그 덩어리를 **클러스터**(cluster), 거기에 든 서버 하나하나를 **노드**(node)라고 한다. 운영에서는 노드가 진짜 서버나 가상 머신이지만, 연습하려고 서버 세 대를 빌리기는 부담스럽다. kind를 쓰면 1부에서 배운 도커만으로 된다. Kubernetes in Docker를 줄인 이름 그대로, 도커 컨테이너 하나를 서버 한 대로 치고 그 안에 쿠버네티스를 깔아 주는 도구다. 진짜 서버에 세우는 일은 [48장](/study/kubernetes/48-kubeadm)에서 본다.

새로 깔 것은 둘이다. 클러스터를 만드는 kind와, 만들어진 클러스터에 명령을 보내는 kubectl이다.

```bash
# 맥
brew install kind kubectl
# 리눅스 (ARM CPU라면 주소의 amd64를 arm64로 바꾼다)
curl -Lo kind https://kind.sigs.k8s.io/dl/v0.33.0/kind-linux-amd64 && sudo install kind /usr/local/bin/
curl -LO https://dl.k8s.io/release/v1.37.0/bin/linux/amd64/kubectl && sudo install kubectl /usr/local/bin/
```

윈도우를 비롯한 다른 방법은 [kind](https://kind.sigs.k8s.io/docs/user/quick-start/#installation)와 [kubectl](https://kubernetes.io/docs/tasks/tools/)의 공식 문서에 있다. kubectl이 이미 깔려 있다면 그대로 써도 된다. 다만 클러스터와 [한 판 차이까지만](https://kubernetes.io/releases/version-skew-policy/#kubectl) 맞으니, 오래된 것이면 새로 깐다. 다 깔았으면 작업할 폴더를 하나 만들고, 어떤 클러스터를 원하는지 `cluster.yaml`에 적는다.

```yaml
# cluster.yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: saessak
nodes:
  - role: control-plane
  - role: worker
  - role: worker
```

`nodes` 아래의 세 줄이 서버 세 대다. `worker`라고 적은 둘은 앱이 도는 워커 노드다. `control-plane`이라고 적은 하나는 컨트롤 플레인으로, 우리가 보낸 명령을 받아 클러스터 전체를 돌본다. 그 안에서 무엇이 도는지는 [13장](/study/kubernetes/13-cluster-components)에서 열어 보고, 지금은 만들기부터 한다.

```bash
kind create cluster --config cluster.yaml
```

```text
Creating cluster "saessak" ...
 Ensuring node image (kindest/node:v1.37.0)
 …
 Joining worker nodes
Set kubectl context to "kind-saessak"
…
```

가운데에 부품을 까는 줄이 몇 개 더 지나가는데 덜어 냈고, 줄마다 붙는 체크 표시와 그림도 뺐다. 처음 한 번은 노드로 쓸 350MB가 넘는 이미지를 받느라 몇 분이 걸리지만, 받아 둔 다음부터는 1분이면 된다. 끝의 `Set kubectl context`는 kubectl이 이제부터 이 클러스터에 말을 건다는 뜻이다. 그러면 노드가 다 떴는지 물어보자.

```bash
kubectl get nodes
```

```text
NAME                    STATUS   ROLES           …   VERSION
saessak-control-plane   Ready    control-plane   …   v1.37.0
saessak-worker          Ready    <none>          …   v1.37.0
saessak-worker2         Ready    <none>          …   v1.37.0
```

셋 다 `Ready`면 앱을 받을 준비가 끝난 것이다. 워커 노드의 `ROLES`가 `<none>`인 것은 정상이다. 만든 직후라 `NotReady`가 섞여 있다면 `kubectl wait --for=condition=Ready node --all --timeout=2m`을 쳐 둔다. 셋이 모두 준비되면 명령이 끝난다.

이 서버들이 어디에 있는지는 2장에서 쓰던 명령이 알려 준다.

```bash
docker ps
```

```text
CONTAINER ID   IMAGE                  …   PORTS                       NAMES
4cd24f99a184   kindest/node:v1.37.0   …                               saessak-worker
0ecc45556572   kindest/node:v1.37.0   …                               saessak-worker2
fd9ddc345944   kindest/node:v1.37.0   …   127.0.0.1:55399->6443/tcp   saessak-control-plane
```

쿠버네티스가 노드라고 부르는 셋이 도커에게는 컨테이너 셋이다. 앞으로 올릴 farm-api는 이 컨테이너 안에서 다시 컨테이너로 돈다. 노트북으로 포트가 열린 것은 `saessak-control-plane` 하나뿐인데, kubectl이 보내는 명령은 모두 이 문으로 들어간다. 서버 세 대를 흉내 내는 만큼 메모리도 든다. 재 보니 셋이 1.5GB쯤 썼다. 도커에 준 메모리가 4GB보다 작다면 늘려 두는 편이 낫다.

::: warning 이미 쓰던 클러스터가 있다면
kind는 클러스터를 만들면서 kubectl이 보는 곳을 새 클러스터로 바꿔 놓는다. 회사 클러스터에 접속하던 노트북이라면 지금 어느 쪽에 명령을 보내는지 헷갈리기 쉽다. 이 스터디의 명령을 치기 전에 `kubectl config current-context`를 쳐서 `kind-saessak`이 나오는지 확인한다. 이렇게 접속할 곳에 붙인 이름을 문맥(context)이라고 하며, 여러 곳을 오가는 법은 [15장](/study/kubernetes/15-kubectl-apply)에 있다.
:::

### 앱을 둘 방 만들기

클러스터에는 새싹농장의 앱만 사는 것이 아니다. 방금 만든 곳에도 쿠버네티스가 스스로 쓰는 프로그램이 벌써 열 개 넘게 돌고 있다. 서로 섞이지 않도록 클러스터 안을 이름 붙인 방으로 나눠 쓰는데, 이 방을 **네임스페이스**(namespace)라고 한다. 3장에서 본 리눅스 네임스페이스와는 이름만 같은 다른 것이고, 자세한 이야기는 [14장](/study/kubernetes/14-objects-manifests)이 맡는다. 새싹농장의 방은 `farm`으로 한다.

```bash
kubectl create namespace farm
kubectl config set-context --current --namespace=farm
kubectl get pods
```

```text
namespace/farm created

Context "kind-saessak" modified.

No resources found in farm namespace.
```

첫째 명령이 방을 만들고, 둘째 명령은 앞으로 kubectl이 따로 말하지 않아도 그 방을 보게 한다. 셋째는 무엇이 떠 있는지 묻는 명령인데, 아직 빈방이라고 한다. 대답에 `farm`이라는 이름이 보이면 제대로 된 것이다. 이 스터디의 명령에는 네임스페이스를 적지 않으므로, 둘째 명령을 빠뜨리면 앱이 `default`라는 다른 방으로 들어간다.

## 2. 첫 파드

도커에서는 `docker run` 한 줄이면 앱이 떴다. kubectl에도 닮은 명령이 있으니, 5장에서 구운 이미지로 바로 띄워 본다.

```bash
kubectl run farm-api --image=farm-api:1.0
kubectl get pods
```

```text
pod/farm-api created

NAME       READY   STATUS         RESTARTS   AGE
farm-api   0/1     ErrImagePull   0          8s
```

만들었다고 나온 것은 컨테이너가 아니라 **파드**(pod)다. 쿠버네티스는 컨테이너를 그대로 띄우지 않고 한 겹 감싸서 다루는데, 그렇게 감싼 것이 파드다. 지금은 파드 하나에 컨테이너 하나가 들어 있다고 보면 된다. 왜 한 겹을 더 두는지는 [17장](/study/kubernetes/17-pod)에서 본다.

그 파드가 뜨지 못했다. `READY`의 `0/1`은 컨테이너 하나 가운데 준비된 것이 없다는 뜻이다. `STATUS`는 언제 보느냐에 따라 조금씩 다르다. 처음 몇 초는 `ContainerCreating`이고, 이미지를 받지 못하면 `ErrImagePull`, 다시 받아 볼 때까지 쉬는 동안에는 `ImagePullBackOff`가 나온다. 왜 못 받았는지는 `describe`로 묻는다. 길게 나오는 출력의 맨 아래 `Events`에서 두 줄만 남겼다.

```bash
kubectl describe pod farm-api
```

```text
…
Events:
  Type     Reason     …  Message
  ----     ------     …  -------
  Normal   Scheduled  …  Successfully assigned farm/farm-api to saessak-worker
  …
  Warning  Failed     …  … failed to resolve reference "docker.io/library/farm-api:1.0": pull access denied, repository does not exist …
  …
```

첫 줄부터 읽어 보자. 이 파드의 자리가 `saessak-worker`로 정해졌다고 한다. 자기 화면에는 `saessak-worker2`가 나올 수도 있다. 우리는 어느 노드에 띄우라고 말한 적이 없고, 노드들을 견주어 자리를 고른 것은 스케줄러(scheduler)라는 부품이다([26장](/study/kubernetes/26-scheduler)). 어느 서버에 띄울지 고르는 일은 소라의 목록에서 벌써 지워졌다.

막힌 곳은 다음 줄이다. `farm-api`처럼 앞에 아무것도 붙이지 않은 이름은 도커 허브(`docker.io`)의 `library`에서 찾는데, 거기에 그런 저장소가 없다고 한다. 하지만 5장에서 분명히 구웠고, 노트북에서 `docker images`를 치면 멀쩡히 나온다. 이미지가 없는 것이 아니라 있는 곳이 달랐다.

![도커의 이미지 창고에는 farm-api가 있지만 노드 셋의 창고에는 없어 도커 허브로 받으러 가는 모습](/images/study-kubernetes/12-image-store-light.png)
![도커의 이미지 창고에는 farm-api가 있지만 노드 셋의 창고에는 없어 도커 허브로 받으러 가는 모습](/images/study-kubernetes/12-image-store-dark.png)

노드는 저마다 이미지 창고를 따로 가진 서버라서, 노트북의 도커가 무엇을 가지고 있는지 모른다. 자기 창고에 없으면 이름만 보고 도커 허브로 받으러 간다. 우리는 거기에 올린 적이 없으니 주황 화살표처럼 빈손으로 돌아온다. 운영에서는 이미지를 레지스트리에 올려 두고 노드가 받아 가게 하지만([5장](/study/kubernetes/05-dockerfile)), 노트북에서는 kind가 도커의 이미지를 노드의 창고로 바로 옮겨 준다.

```bash
kind load docker-image farm-api:1.0 farm-api:2.0 --name saessak
```

```text
Image: "farm-api:1.0" with ID "sha256:f26f7fc37d9d…" not yet present on node "saessak-worker", loading...
Image: "farm-api:1.0" with ID "sha256:f26f7fc37d9d…" not yet present on node "saessak-worker2", loading...
…
```

창고가 따로 있으니 노드마다 한 벌씩 넣는다. 2.0은 5절에서 쓸 것이라 함께 넣어 두었다. 다른 이미지로 따라 한다면 태그에 판 번호를 꼭 붙인다. 태그가 없거나 `latest`이면 노드는 창고에 있는 것을 두고도 [매번 받으러 간다](https://kind.sigs.k8s.io/docs/user/quick-start/#loading-an-image-into-your-cluster).

이미지를 넣었으니 파드를 지우고 다시 띄워야 할까. 아무것도 하지 않고 기다려 본다.

```bash
kubectl wait --for=condition=Ready pod/farm-api --timeout=5m
kubectl get pods
```

```text
pod/farm-api condition met

NAME       READY   STATUS    RESTARTS   AGE
farm-api   1/1     Running   0          36s
```

저절로 떴다. `kubectl run`은 시키고 끝나는 심부름이 아니라, 이런 파드가 있어야 한다고 클러스터에 적어 두는 일이었다. 노드는 적힌 대로 될 때까지 되풀이해서 해 보고 있었고, 창고에 이미지가 들어오자 다음번에 성공했다. 11장의 온도 조절기가 하던 일이 이것이다. 실패가 이어지면 다시 해 보는 간격이 [길게는 5분까지](https://kubernetes.io/docs/concepts/containers/images/#imagepullbackoff) 벌어지므로, 기다리기 지루하면 파드를 지우고 다시 만들어도 된다.

### 말을 걸어 보기

떴으니 말을 걸어 본다. 파드에도 주소가 있지만 클러스터 안에서만 통한다. 도커에서는 `-p`로 포트를 열었고, 여기서는 kubectl이 노트북과 파드 사이에 길을 하나 이어 준다.

```bash
kubectl port-forward pod/farm-api 8080:8080
```

`8080:8080`에서 앞이 노트북의 포트, 뒤가 파드의 포트다. 노트북의 8080을 다른 프로그램이 쓰고 있다면 `18080:8080`처럼 앞만 바꾼다. `Forwarding from 127.0.0.1:8080`이라고 나온 채 멈춰 있으면 길이 이어진 것이다. 이 창은 그대로 두고 새 창에서 요청을 보낸다.

```bash
curl localhost:8080
```

```text
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "farm-api"}
```

노트북 속의 클러스터에서 첫 대답이 왔다. 끝의 `pod`는 답한 파드의 이름인데, 앞으로 이 칸을 자주 보게 된다. 앱이 남긴 로그는 `docker logs` 대신 `kubectl logs farm-api`로 본다.

`port-forward`는 앱이 잘 도는지 들여다볼 때 쓰는 길이다. 명령을 끄면 길도 사라지고, 한 번에 파드 하나하고만 이어진다. 손님이 들어올 길은 따로 내는데, 그 이야기는 [33장](/study/kubernetes/33-nodeport-loadbalancer), [36장](/study/kubernetes/36-ingress), [37장](/study/kubernetes/37-gateway-api)에서 이어진다.

### 이 파드가 죽는다면

이대로 손님에게 내놓아도 될까. `Ctrl+C`로 길을 닫고, 파드가 죽은 셈 치고 지워 본다.

```bash
kubectl delete pod farm-api
kubectl get pods
```

```text
pod "farm-api" deleted from farm namespace

No resources found in farm namespace.
```

몇 번을 다시 물어도 빈방이다. 클러스터에 적힌 것은 그 파드 하나뿐이었고, 지우면서 적힌 것까지 지웠으니 되살릴 근거가 없다. 새벽에 이런 일이 생기면 소라는 또 일어나야 한다. 소라가 바라는 것은 이 파드 하나가 아니라, 이런 파드가 늘 셋 떠 있는 것이다.

## 3. 디플로이먼트와 서비스

그 바람을 그대로 적는 자리가 **디플로이먼트**(Deployment)다. 어떤 파드가 몇 개 떠 있어야 하는지를 적어 두면 쿠버네티스가 그 수를 지킨다. 안에서 누가 수를 세는지는 [16장](/study/kubernetes/16-controllers)에서 보고, 여기서는 적는 법부터 익힌다. 이번에는 명령에 옵션을 붙이는 대신 파일로 적는다. 쿠버네티스에 바라는 것을 적은 파일을 **매니페스트**(manifest)라고 한다. `cluster.yaml` 옆에 `farm-api.yaml`을 만들고 이렇게 시작한다.

```yaml
# farm-api.yaml
apiVersion: apps/v1
kind: Deployment      # 디플로이먼트를
metadata:
  name: farm-api      # farm-api라는 이름으로 둔다
spec:
  replicas: 3         # 파드는 셋
```

무엇을(`kind`) 어떤 이름으로(`name`) 둘지 적고, `spec` 아래에 바라는 모습을 적는다. `apiVersion`은 `kind`마다 정해진 짝이라 지금은 그대로 옮기면 된다([14장](/study/kubernetes/14-objects-manifests)). 이제 무엇을 셋 띄울지 알려 줄 차례다. 바로 아래에 이어 적으면 파일이 완성된다.

```yaml
  selector:
    matchLabels:
      app: farm-api       # 이 라벨이 붙은 파드를 센다
  template:               # 파드를 찍어 낼 틀
    metadata:
      labels:
        app: farm-api     # 찍어 낸 파드마다 붙일 라벨
    spec:
      containers:
        - name: api
          image: farm-api:1.0
```

아래쪽의 `template`부터 보자. 파드를 찍어 낼 틀이다. 맨 끝에는 파드에 넣을 컨테이너가 적혀 있는데, 이름은 `api`로 지었고 이미지는 2절에서 `kubectl run`에 주었던 것이다. 새로 나온 것은 그 위의 **라벨**(label)이다. 파드에 붙이는 표시인데, 이름과 달리 여럿에 같은 것을 붙일 수 있다. 틀에서 찍어 낸 파드는 이름을 쿠버네티스가 짓고, 새로 만들 때마다 달라진다. 그래서 우리 앱의 파드를 가리킬 때는 이름 대신 라벨을 쓴다. 디플로이먼트가 자기 파드를 셀 때도 마찬가지여서, 어느 라벨이 붙은 파드를 셀지 `selector`에 적었다.

파일을 클러스터에 넣는 명령은 `kubectl apply`다. 이어서 `rollout status`를 치면 적은 대로 될 때까지 기다렸다가 알려 준다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl get pods -o wide
```

```text
deployment.apps/farm-api created

Waiting for deployment "farm-api" rollout to finish: 0 of 3 updated replicas are available...
Waiting for deployment "farm-api" rollout to finish: 1 of 3 updated replicas are available...
Waiting for deployment "farm-api" rollout to finish: 2 of 3 updated replicas are available...
deployment "farm-api" successfully rolled out

NAME                        READY   STATUS    …   IP             NODE              …
farm-api-6c89bddd55-htq7g   1/1     Running   …   10.244.2.31    saessak-worker    …
farm-api-6c89bddd55-kfgvx   1/1     Running   …   10.244.1.162   saessak-worker2   …
farm-api-6c89bddd55-w2ds2   1/1     Running   …   10.244.2.32    saessak-worker    …
```

파드 셋이 두 노드에 나뉘어 떴다. 이름 가운데의 `6c89bddd55`는 같은 틀에서 나왔다는 표시이고, 끝의 다섯 글자는 파드마다 다르다. 그런데 `IP` 칸을 보면 새 걱정이 생긴다. 주소가 셋이고, 파드가 새로 만들어지면 또 달라진다. farm-web이 farm-api를 부르려면 셋 가운데 어디로 가야 할까.

### 바뀌지 않는 이름

9장의 컴포즈에서는 `farm-api`라는 이름만 부르면 됐다. 쿠버네티스에서 그 이름을 맡는 것이 **서비스**(Service)다. 파드들 앞에 바뀌지 않는 이름과 주소를 두고, 거기로 온 요청을 뒤의 파드에게 넘긴다. 자세한 것은 [32장](/study/kubernetes/32-service)에 맡기고 하나 세워 본다. `farm-api.yaml`의 끝에 `---`를 긋고 이어 적는다. 여기서부터 다른 것을 적는다는 표시다.

```yaml
---
apiVersion: v1
kind: Service
metadata:
  name: farm-api
spec:
  selector:
    app: farm-api         # 이 라벨이 붙은 파드에게
  ports:
    - port: 80            # 80번으로 받아
      targetPort: 8080    # 8080번으로 넘긴다
```

서비스도 디플로이먼트처럼 라벨로 파드를 찾는다. 다 적었으면 파일을 통째로 다시 넣는다.

```bash
kubectl apply -f farm-api.yaml
kubectl get service farm-api
```

```text
deployment.apps/farm-api unchanged
service/farm-api created

NAME       TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE
farm-api   ClusterIP   10.96.91.157   <none>        80/TCP    1s
```

디플로이먼트 쪽은 `unchanged`다. `apply`는 만들라는 명령이 아니라 파일에 적힌 대로 맞춰 놓으라는 명령이어서, 이미 맞는 것은 건드리지 않고 없던 서비스만 만들었다. 덕분에 앞으로 할 일이 단순해진다. 무엇을 바꾸든 파일을 고치고 이 명령을 다시 치면 된다. 지금 클러스터에 있는 것을 그려 보면 저마다 맡은 자리가 보인다.

![디플로이먼트가 두 노드에 파드 셋을 만들고, 서비스가 요청을 받아 같은 라벨이 붙은 파드에게 넘기는 모습](/images/study-kubernetes/12-deployment-service-light.png)
![디플로이먼트가 두 노드에 파드 셋을 만들고, 서비스가 요청을 받아 같은 라벨이 붙은 파드에게 넘기는 모습](/images/study-kubernetes/12-deployment-service-dark.png)

그림에서 디플로이먼트와 서비스를 잇는 선은 없다. 위에서는 디플로이먼트가 파드를 만들어 수를 지키고, 아래에서는 서비스가 요청을 넘긴다. 둘이 같은 파드를 가리키는 것은 이름이 같아서가 아니라 같은 라벨을 보기 때문이다. 서비스를 상자로 그렸지만 그런 프로그램이 따로 떠 있는 것은 아니다. 노드마다 깔린 규칙이 이 일을 하는데, [34장](/study/kubernetes/34-kube-proxy)에서 그 규칙을 따라가 본다.

이제 요청을 보낸다. 서비스의 주소도 클러스터 안에서만 통하므로 안으로 들어가서 불러야 한다. `kubectl exec`는 `docker exec`처럼 떠 있는 파드 안에서 명령을 돌려 준다. farm-api 파드 하나에 들어가, 그 이미지에 든 `wget`으로 서비스의 이름을 여섯 번 부른다.

```bash
kubectl exec deployment/farm-api -- sh -c 'for i in 1 2 3 4 5 6; do wget -qO- http://farm-api; done'
```

```text
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-w2ds2"}
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-kfgvx"}
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-kfgvx"}
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-w2ds2"}
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-htq7g"}
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-w2ds2"}
```

부른 이름은 하나인데 답한 파드는 셋이다. 차례로 돌아가는 것이 아니라 연결할 때마다 무작위로 고르므로, 여섯 번에 둘만 나올 때도 있다. 그러면 한 번 더 쳐 본다. 앱끼리 서로 찾게 해 주던 일이 이제 이름 하나로 끝난다.

::: warning port-forward로는 이 모습이 보이지 않는다
`kubectl port-forward service/farm-api 8080:80`으로 길을 내고 `curl`을 여러 번 보내면, 몇 번을 보내도 한 파드만 답한다. 서비스의 이름을 적었어도 kubectl은 처음에 [파드 하나를 골라](https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/) 그 파드하고만 길을 잇기 때문이다. 요청을 나눠 받는지 보려면 방금처럼 클러스터 안에서 부른다.
:::

## 4. 지워 보기

2절의 파드는 지우자 그대로 사라졌다. 디플로이먼트가 만든 파드는 어떨까. 지금 떠 있는 것을 먼저 보고, 하나를 골라 지운 다음 곧바로 다시 본다. 이름 끝의 다섯 글자는 저마다 다르니 자기 화면에 나온 것을 넣는다.

```bash
kubectl get pods
kubectl delete pod farm-api-6c89bddd55-w2ds2
kubectl get pods
```

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-6c89bddd55-htq7g   1/1     Running   0          19s
farm-api-6c89bddd55-kfgvx   1/1     Running   0          19s
farm-api-6c89bddd55-w2ds2   1/1     Running   0          19s

pod "farm-api-6c89bddd55-w2ds2" deleted from farm namespace

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-6c89bddd55-2cr88   1/1     Running   0          2s
farm-api-6c89bddd55-htq7g   1/1     Running   0          22s
farm-api-6c89bddd55-kfgvx   1/1     Running   0          22s
```

여전히 셋이다. 그런데 `w2ds2`가 없어지고 나이가 2초인 `2cr88`이 들어와 있다. 지운 파드가 되살아난 것이 아니라 같은 틀로 새 파드를 찍어 낸 것이다.

![파드를 지우기 전 셋, 지운 순간 둘, 2초 뒤 이름과 노드와 주소가 다른 파드가 들어와 다시 셋이 된 모습](/images/study-kubernetes/12-self-heal-light.png)
![파드를 지우기 전 셋, 지운 순간 둘, 2초 뒤 이름과 노드와 주소가 다른 파드가 들어와 다시 셋이 된 모습](/images/study-kubernetes/12-self-heal-dark.png)

가운데가 파드를 지운 순간이다. 적힌 수는 셋인데 떠 있는 것은 둘이다. 쿠버네티스는 이 둘을 쉬지 않고 견주다가 모자란 하나를 곧바로 채웠다. 소라가 가장 지우고 싶던 줄, 죽으면 다시 띄우는 일이 2초 만에 끝났다. 새벽 세 시였어도 똑같았을 것이다.

새 파드는 이름만 바뀐 것이 아니다. IP 주소도 다르고, 자리를 새로 고르다 보니 이번에는 노드까지 바뀌었다. 주소가 바뀌었는데 부르는 쪽은 괜찮을까. 3절의 `kubectl exec` 명령으로 다시 여섯 번 불러 본다.

```text
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-htq7g"}
…
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-2cr88"}
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-kfgvx"}
…
```

아무것도 고치지 않았는데 `2cr88`이 벌써 요청을 받고 있다. 틀에서 찍혀 나올 때 `app: farm-api` 라벨이 붙었고, 서비스는 그 라벨만 보기 때문이다. 이어지지 않는 것도 있다. 지운 파드가 안에 적어 둔 파일이 있었다면 파드와 함께 사라졌다. 남겨야 할 것을 파드 밖에 두는 법은 [39장](/study/kubernetes/39-k8s-volumes)부터 배운다.

### 노드가 통째로 멈추면

11장의 새벽에 멈춘 것은 앱 하나가 아니라 서버 한 대였다. 노드가 멈추면 다른 노드에 있던 파드가 계속 답하고, 멈춘 노드에 있던 파드는 다른 노드에 새로 만들어진다. 다만 이번에는 2초로 끝나지 않는다. 소식이 끊긴 노드가 정말 죽었는지, 네트워크가 잠깐 끊겼을 뿐인지 밖에서는 가릴 수 없다. 그래서 쿠버네티스는 이상을 알아챈 뒤에도 [5분을 더 기다렸다가](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/#taint-based-evictions) 옮긴다. 알아채는 시간까지 더하면 6분쯤이다. 그동안을 버티는 것은 다른 노드의 파드이니, 하나만 띄우지 않고 셋을 나눠 띄운 보람이 여기서 나온다. 그사이 요청이 어디로 가는지, 왜 5분이고 어떻게 줄이는지는 [27장](/study/kubernetes/27-taints-spread)에서 본다.

## 5. 늘리고, 판을 바꾸고, 되돌리기

목록에 남은 일은 둘이다. 손님이 몰리면 늘리는 일과 새 판으로 바꾸는 일이다. 모종 철의 아침 아홉 시에는 접속이 몰리고 철이 지나면 한가하니, 먼저 한가한 때라 치고 파드를 줄여 본다. `farm-api.yaml`에서 `replicas: 3`을 `replicas: 2`로 고쳐 다시 넣는다.

```bash
kubectl apply -f farm-api.yaml
kubectl get pods
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

NAME                        READY   STATUS        RESTARTS   AGE
farm-api-6c89bddd55-2cr88   1/1     Terminating   0          18s
farm-api-6c89bddd55-htq7g   1/1     Running       0          38s
farm-api-6c89bddd55-kfgvx   1/1     Running       0          38s
```

이번에는 `configured`다. 파일과 다른 곳을 찾아 고쳤다는 뜻이고, 파드 하나가 꺼지고 있다(`Terminating`). 다시 바쁜 철이 왔다고 하자. `2`를 `3`으로 돌려놓고 같은 명령을 치면 `farm-api-6c89bddd55-w9g28`이라는 새 파드가 1초 만에 뜬다. 줄일 때도 늘릴 때도 한 일은 숫자 하나를 고친 것이니, 더 몰리면 더 큰 수를 적으면 된다. 새 파드에도 같은 라벨이 붙으므로 서비스는 곧바로 요청을 나눠 준다. 붐비는 정도를 보고 이 숫자를 대신 고쳐 주는 장치는 [29장](/study/kubernetes/29-hpa)에 있다.

### 2.0으로 바꾸기

개발자가 farm-api 2.0을 내놓았다. 노드의 창고에는 2절에서 이미 넣어 두었으므로, 파일에서 이미지를 `farm-api:2.0`으로 고치기만 하면 된다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

Waiting for deployment "farm-api" rollout to finish: 1 out of 3 new replicas have been updated...
…
deployment "farm-api" successfully rolled out
```

셋을 한꺼번에 끄고 새로 켠 것이 아니다. 2.0 파드를 하나 띄우고, 그것이 뜬 것을 보고 나서 1.0 파드를 하나 끈다. 셋이 다 바뀔 때까지 이 걸음을 되풀이한다. 새 판으로 조금씩 갈아 끼우는 이 일을 **롤아웃**(rollout)이라고 한다. 파드가 많으면 몇 개씩 묶어 바꾸는데, 그 수를 정하는 법은 [20장](/study/kubernetes/20-deployment)에 있다.

몇 초 만에 롤아웃이 끝났다. 3절의 명령으로 다시 불러 보면 여섯 번 모두 `"version": "2.0"`이라고 답한다. 틀이 바뀌었으니 답한 파드의 이름도 가운데가 `8497c59974`로 달라졌다. 끝나자마자 부르면 막 사라진 파드로 간 요청이 답 없이 멈춰 있을 때도 있다. 그러면 `Ctrl+C`로 끊고 다시 친다(까닭은 34장에 있다). 바꾸는 동안에도 늘 누군가 떠 있었으므로 앱이 통째로 멈춘 순간은 없다. 그래도 막 뜨는 파드나 꺼지는 파드로 간 요청 몇 개는 끊길 수 있다. 그것까지 없애는 법은 [18장](/study/kubernetes/18-pod-lifecycle)에서 직접 세어 보며 찾는다.

### 없는 판을 올렸을 때

이번에는 손이 미끄러져, 아직 굽지도 않은 `farm-api:3.0`을 적어 넣었다고 하자.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api --timeout=30s
kubectl get pods
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

Waiting for deployment "farm-api" rollout to finish: 1 out of 3 new replicas have been updated...
error: timed out waiting for the condition

NAME                        READY   STATUS         RESTARTS   AGE
farm-api-64656778f7-2r8xf   0/1     ErrImagePull   0          30s
farm-api-8497c59974-c2xrf   1/1     Running        0          34s
farm-api-8497c59974-xf45c   1/1     Running        0          35s
farm-api-8497c59974-xsgh9   1/1     Running        0          35s
```

`apply`는 2.0 때와 똑같이 `configured`라고만 했다. 파일을 받아 적었다는 말이지 앱이 떴다는 말은 아니다. 잘못은 `rollout status`가 30초를 기다리다 포기하면서 드러났다. 그래서 배포한 다음에는 이 명령까지 친다.

파드 목록을 보면 이름의 가운데가 혼자 다른 파드가 하나 끼어 있다. 3.0의 틀에서 나온 것이고, 2절에서 본 `ErrImagePull`에 걸려 있다. 새것이 뜨지 않으니 옛것을 끌 차례도 오지 않았다. 2.0 파드 셋은 그대로 떠서 요청을 받고 있고, 손님은 아직 아무것도 모른다. 하지만 기다린다고 풀리지는 않는다. 쿠버네티스는 멈춰 서 있을 뿐 저절로 되돌리지 않으므로 사람이 앞의 판으로 돌려놓는다.

```bash
kubectl rollout undo deployment/farm-api
kubectl get pods
```

```text
Warning: resource deployments/farm-api was previously managed with 'kubectl apply'. … Consider using 'kubectl apply' with your previous configuration file instead.
deployment.apps/farm-api rolled back

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-8497c59974-c2xrf   1/1     Running   0          36s
farm-api-8497c59974-xf45c   1/1     Running   0          37s
farm-api-8497c59974-xsgh9   1/1     Running   0          37s
```

걸려 있던 파드가 사라졌고, 2.0 파드 셋은 이름도 나이도 이어진다. 잘못된 판을 올렸다 내리는 동안 한 번도 꺼지지 않은 것이다.

위에 붙은 긴 경고는 파일 이야기다. 클러스터는 2.0으로 돌아갔지만 `farm-api.yaml`에는 아직 3.0이 적혀 있다. 이대로 두면 다음번 `apply`가 잘못된 판을 다시 올린다. 파일도 `2.0`으로 고치고 `kubectl apply -f farm-api.yaml`을 한 번 더 쳐서 둘을 맞춘다. 처음부터 파일을 고쳐 넣어도 결과는 같고, 경고가 권하는 것도 그쪽이다. `undo`는 앞의 판이 무엇이었는지 찾아볼 겨를도 없을 때 쓰는 지름길이다. 어디까지 돌아갈 수 있는지는 20장에서 이어진다.

롤아웃이 이렇게 멈춰 주는 것만 믿을 수는 없다. 지금 쿠버네티스가 보는 것은 컨테이너가 떴는지뿐이다. 3.0이 멀쩡히 뜬 다음 엉뚱한 답을 하는 판이었다면 셋이 모두 바뀌었을 것이다. 제대로 답하는지까지 보고 넘어가게 하는 장치가 [19장](/study/kubernetes/19-probes)의 프로브다.

## 6. 치우고 다시 만들기

목록을 다시 보자. 띄울 자리는 쿠버네티스가 골랐고, 지워진 파드는 사람이 없어도 새로 떴고, 앱은 이름 하나로 서로를 찾는다. 수를 늘리고 판을 바꾸는 일은 파일 한 줄을 고치는 일이 되었다. 서버마다 들어가 명령을 치던 일은 다섯 가지 모두에서 사라졌다. 소라에게 남은 것은 언제 몇으로 늘릴지 정하는 일인데, 그것까지 맡기는 법은 29장에 있다.

여기서 만든 클러스터와 `farm-api.yaml`은 다음 장부터 계속 쓴다. 그러니 아래 명령은 지금 치지 말고, 다 쓴 뒤에 치우는 법으로만 알아 둔다.

```bash
kubectl delete namespace farm        # farm에 든 것을 모두 지운다
kind delete cluster --name saessak   # 클러스터까지 없앤다
```

네임스페이스를 지우면 그 안의 디플로이먼트와 서비스와 파드가 모두 함께 사라진다. 정말 지울지 되묻지도 않고, 되돌리는 명령도 없다. 그래도 적어 둔 파일이 있으면 겁낼 일이 아니다. 시험 삼아 `farm`을 지우고, 네임스페이스를 다시 만들어 `farm-api.yaml`을 넣어 보았다. 10초도 안 되어 파드 셋과 서비스가 돌아왔다.

실습하다 클러스터가 꼬였을 때나, 노트북을 껐다 켠 뒤 노드가 `Ready`로 돌아오지 않을 때도 마찬가지다. 고치려고 애쓰기보다 `kind delete cluster --name saessak`으로 지우고 새로 만드는 편이 빠르다. 이 장에서 한 일은 다섯 줄로 줄어든다.

```bash
kind create cluster --config cluster.yaml
kind load docker-image farm-api:1.0 farm-api:2.0 --name saessak
kubectl create namespace farm
kubectl config set-context --current --namespace=farm
kubectl apply -f farm-api.yaml
```

서버가 죽은 새벽에 소라가 기억을 더듬어 하던 일이 이제 파일 두 개에 적혀 있다.

::: tip 핵심 정리
- 파드는 앱을 띄우는 가장 작은 단위다. 직접 만든 파드는 지워지면 그것으로 끝이다.
- 디플로이먼트에는 파드의 틀과 수를 적는다. 모자라면 새 파드를 만들고, 틀이 바뀌면 조금씩 갈아 끼운다.
- 서비스는 파드들 앞에 바뀌지 않는 이름을 둔다. 디플로이먼트도 서비스도 라벨로 파드를 찾으므로 파드가 바뀌어도 고칠 것이 없다.
- 노드의 이미지 창고는 노트북의 도커와 따로다. kind에서는 `kind load docker-image`로 넣어 준다.
- 바꿀 때는 파일을 고쳐 `kubectl apply`로 넣고, 끝났는지는 `kubectl rollout status`로 본다. 멈춘 롤아웃은 저절로 되돌아가지 않으니 앞의 판으로 되돌리고 파일도 맞춘다.
:::

## 문제로 확인하기

::: quiz 확인
개발자가 farm-api를 고쳐 노트북에서 `farm-api:2.1`로 굽고, 매니페스트의 이미지를 2.1로 바꿔 `kubectl apply`했다. 40초 뒤의 모습이다. 무엇을 하면 되는가?

```text
NAME                        READY   STATUS         RESTARTS   AGE
farm-api-8497c59974-c2xrf   1/1     Running        0          89s
farm-api-8497c59974-xf45c   1/1     Running        0          90s
farm-api-8497c59974-xsgh9   1/1     Running        0          90s
farm-api-b8dd56749-rwqsf    0/1     ErrImagePull   0          40s
```

1. 걸린 파드를 지워 새로 만들어지게 한다
2. `kind load docker-image`로 2.1을 노드에 넣고 기다린다
3. 2.0 파드 셋을 지워 2.1이 뜰 자리를 만든다
4. 이미지를 굽는 일부터 다시 한다

답: 2

2.1은 노트북의 도커에만 있고 노드의 창고에는 없다. 넣어 주기만 하면 노드가 다음번에 찾아내고, 멈췄던 롤아웃도 저절로 이어져 셋이 모두 2.1로 바뀐다.

걸린 파드를 지우면 같은 틀로 새 파드가 나오는데, 창고가 그대로이니 같은 자리에서 또 걸린다. 2.0 파드를 지워도 소용이 없다. 자리가 아니라 이미지가 없는 것이고, 지운 2.0 파드는 수를 지키려고 다시 만들어진다. 이미지를 다시 구워도 노트북의 도커에 생길 뿐 노드의 창고는 그대로다.
:::

::: quiz 확인
farm-web을 새로 올렸다. `apply`는 오류 없이 끝났고 파드 둘도 `Running`인데, 클러스터 안에서 `http://farm-web`을 부르면 `Connection refused`가 나온다. 매니페스트에서 관계있는 줄만 뽑았다. 까닭은 무엇인가?

```yaml
kind: Deployment
metadata:
  name: farm-web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: web
  template:
    metadata:
      labels:
        app: web
    # …
---
kind: Service
metadata:
  name: farm-web
spec:
  selector:
    app: farm-web
  ports:
    - port: 80
      targetPort: 80
```

1. 디플로이먼트와 서비스의 이름이 같아 서로 부딪힌다
2. 받는 포트와 넘기는 포트가 같다
3. 서비스를 만들 때는 파드가 셋 이상이어야 한다
4. 서비스가 찾는 라벨을 단 파드가 없다

답: 4

서비스는 `app: farm-web`이 붙은 파드를 찾는데, 틀에서 찍혀 나온 파드에는 `app: web`이 붙어 있다. 넘겨줄 파드가 하나도 없으니 연결이 거절된다. 서비스의 셀렉터를 `app: web`으로 고쳐 다시 넣으면 바로 답이 온다.

이름은 이 일과 상관이 없다. 이 장의 farm-api도 디플로이먼트와 서비스의 이름이 같았다. 포트도 앱이 80번에서 듣는다면 둘 다 80으로 적는 것이 맞다.
:::

::: quiz 확인
소라가 3.0을 잘못 올렸다가 `kubectl rollout undo` 하나로 2.0으로 되돌리고 퇴근했다. 이튿날 개발자가 같은 매니페스트 파일에서 `replicas: 3`만 `replicas: 2`로 고쳐 `kubectl apply`했다. 이때 클러스터가 새로 띄우려는 파드의 이미지는 몇 판인가?

답: 3.0 | 3 | 3.0판 | farm-api:3.0

`undo`는 클러스터에 적힌 것만 되돌린다. 파일에는 3.0이 그대로 남아 있었으니, `apply`는 파드 수와 함께 이미지까지 파일에 맞춘다. 실제로 해 보면 2.0 파드는 둘로 줄고, 3.0 파드 하나가 이미지를 받지 못해 걸린다.

2.0이라고 답했다면 `apply`가 방금 고친 줄만 넣는다고 본 것이다. `apply`는 파일 전체를 적힌 대로 맞춘다. 되돌린 사람이 파일까지 고쳐 두어야 하는 까닭이다.
:::

## 다음 챕터

[클러스터의 부품](/study/kubernetes/13-cluster-components)에서는 이 장에서 저절로 된 일을 누가 했는지 찾아간다. 파드의 자리를 고르고, 이미지를 되풀이해 받아 보고, 모자란 파드를 채운 부품이 저마다 어디에서 도는지 본다.
