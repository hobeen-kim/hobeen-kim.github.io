---
title: "CSI와 스냅샷"
description: "디스크를 만들고 붙이고 늘리고 찍어 두는 일을 누가 하는지 본다. 연습용 CSI 드라이버를 깔아 디스크를 늘리고, 지운 기록을 스냅샷에서 되살리고, 스냅샷만으로는 백업이 되지 못하는 까닭을 따진다."
date: 2026-12-24
tags: [쿠버네티스, CSI, 볼륨 스냅샷, VolumeSnapshot, 볼륨 확장, 스토리지클래스]
prev: /study/kubernetes/40-pv-pvc
next: /study/kubernetes/42-database-on-k8s
---

# CSI와 스냅샷

## 면접 질문

::: details Q1. (기본) CSI란 무엇이고 왜 생겼는가?
쿠버네티스와 저장소 사이의 약속이다. 디스크를 만들어라, 노드에 붙여라, 마운트해라, 늘려라 같은 일의 이름과 부르는 모양을 정해 두면, 저장소 회사가 거기에 맞춘 드라이버를 만들어 끼운다. 예전에는 저장소마다의 코드가 쿠버네티스 안에 들어 있었다. 그래서 버그 하나를 고쳐도 쿠버네티스의 새 판을 기다려야 했고, 그 코드의 잘못이 kubelet 같은 부품까지 멈추게 할 수 있었다.
:::

::: details Q2. (기본) PVC를 낸 다음 파드가 디스크를 쓰기까지 누가 무슨 일을 하는가?
세 단계다. 먼저 external-provisioner 사이드카가 PVC를 보고 드라이버에게 디스크를 만들게 한 다음 PV를 적는다. 파드의 노드가 정해지면 컨트롤러 매니저가 이 디스크를 그 노드에 붙여 달라고 적고, external-attacher 사이드카가 드라이버를 불러 붙인다. 마지막으로 그 노드의 kubelet이 드라이버를 불러 파일 시스템을 마운트하고 컨테이너를 시작한다. kubelet은 마운트만 한다. 붙이는 일은 하지 않는다.
:::

::: details Q3. (기본) 쓰고 있는 PVC의 크기를 바꿀 수 있는가?
늘릴 수는 있고 줄일 수는 없다. 스토리지클래스에 `allowVolumeExpansion: true`가 있고 드라이버가 할 줄 알면, PVC의 `resources.requests.storage`를 큰 값으로 고치면 된다. 저장소가 디스크를 늘린 다음 kubelet이 그 위의 파일 시스템을 넓히며, 대개 파드를 다시 띄우지 않아도 된다. 줄이고 싶거나 클래스가 늘릴 줄 모르면, 디스크를 새로 신청해 내용을 옮긴다.
:::

::: details Q4. (심화) 돌고 있는 데이터베이스의 디스크를 스냅샷으로 찍어도 되살릴 수 있는가?
데이터와 로그가 디스크 하나에 함께 있고 저장소가 정말 한순간의 모습을 찍는다면 된다. 데이터베이스는 전원이 갑자기 꺼졌던 것으로 보고, 다시 뜰 때 로그를 따라 마저 적는다. 데이터와 로그를 디스크 둘에 나눠 두었다면 따로 찍은 두 스냅샷의 순간이 어긋나 되살아나지 못할 수 있다. 그때는 볼륨 묶음 스냅샷처럼 둘을 같은 순간에 찍는 방법을 쓴다.
:::

::: details Q5. (심화) 스냅샷을 날마다 찍고 있다. 백업은 된 것인가?
아직 아니다. 스냅샷은 원본과 같은 저장소나 같은 계정 안에 있어서, 저장소나 계정을 잃으면 함께 잃는다. 쿠버네티스에서는 네임스페이스를 지우는 명령 하나에 디스크와 스냅샷이 같이 사라지기도 한다. 다른 지역이나 다른 계정으로 옮기고, 거기서 되살려 본 것까지가 백업이다. 스냅샷은 찍은 순간으로만 돌아갈 수 있다는 것도 기억한다. 사고 직전으로 돌아가려면 데이터베이스의 로그를 따로 보관해야 한다.
:::

::: info 학습 목표
- CSI 드라이버와 쿠버네티스가 디스크를 다루는 일을 어떻게 나누는지 설명할 수 있다.
- 이벤트를 보고 디스크를 만들다가, 붙이다가, 마운트하다가 멈춘 것을 구분할 수 있다.
- 파드를 끄지 않고 디스크를 늘릴 수 있다.
- 스냅샷을 찍고, 새 디스크로 되살려 지운 기록을 찾을 수 있다.
- 스냅샷이 막아 주는 사고와 막지 못하는 사고를 까닭과 함께 말할 수 있다.
:::

::: tip 시작하기 전에
[40장](/study/kubernetes/40-pv-pvc)의 PVC, PV, 스토리지클래스를 안다고 보고 시작한다. [23장](/study/kubernetes/23-statefulset)의 farm-db와 [21장](/study/kubernetes/21-configmap-secret)의 시크릿 `farm-db`가 클러스터에 있어야 한다. 1절에서 까는 연습용 드라이버는 노드의 폴더를 마음대로 다루므로 노트북의 클러스터에만 깐다.
:::

모종 철을 나면서 농장주들의 작업 기록이 부쩍 늘었다. 이 기록을 클러스터에 맡긴다면 디스크가 모자라는 날이 올 텐데, 그때 늘릴 수 있을까. 소라는 연습용으로 띄워 둔 farm-db에서 먼저 해 보기로 했다. 신청서의 크기는 나중에도 고칠 수 있다고 했으니, 1Gi로 신청한 디스크를 2Gi로 올려 본다.

```bash
kubectl patch pvc data-farm-db-0 -p '{"spec":{"resources":{"requests":{"storage":"2Gi"}}}}'
```

```text
Error from server (Forbidden): persistentvolumeclaims "data-farm-db-0" is forbidden: only dynamically provisioned pvc can be resized and the storageclass that provisions the pvc must support resize
```

거절당했다. 이 디스크를 만들어 준 스토리지클래스가 크기 바꾸기를 할 줄 알아야 한다는 것이다. 40장의 `standard`는 노드에 폴더를 하나 만들어 내줄 뿐이라 늘릴 줄 모르고, 지금 모습을 찍어 둘 줄도 모른다.

그런 일을 할 줄 아는 저장소는 많다. 그런데 클라우드의 디스크와 전산실의 저장 장비는 만드는 법도 늘리는 법도 저마다 다르다. 쿠버네티스는 그 많은 저장소에게 어떻게 일을 시킬까?

## 1. 저장소 회사가 끼우는 자리

처음에는 쿠버네티스가 저마다의 방법을 다 알고 있었다. AWS의 디스크를 붙이는 코드, 구글의 디스크를 붙이는 코드, 저장 장비 회사들의 코드가 [쿠버네티스 안에 들어 있어서](https://kubernetes.io/blog/2019/01/15/container-storage-interface-ga/) 함께 빌드되고 함께 나왔다. 저장소 회사는 버그 하나를 고쳐도 쿠버네티스의 다음 판이 나올 때까지 기다려야 했다. 더 곤란한 것은 그 코드가 kubelet과 컨트롤러 매니저 안에서 돈다는 점이었다. 디스크를 다루던 코드가 잘못되면 파드를 돌보던 부품까지 [함께 멈출 수 있었다](https://github.com/kubernetes/design-proposals-archive/blob/main/storage/container-storage-interface.md).

그래서 코드를 밖으로 빼고 끼울 자리만 남겼다. 디스크를 만들어라, 이 노드에 붙여라, 늘려라, 지금 모습을 찍어 둬라처럼 저장소에 시킬 일의 목록과 부르는 모양을 정해 둔 것이다. 이 약속을 **CSI**(Container Storage Interface)라고 하고, 약속에 맞춰 저장소 회사가 만든 프로그램을 CSI 드라이버라고 한다. [31장](/study/kubernetes/31-pod-network)의 CNI가 네트워크를 끼우는 자리였다면 이쪽은 저장소를 끼우는 자리다. 지금은 [백 개가 넘는 드라이버](https://kubernetes-csi.github.io/docs/drivers.html)가 나와 있고, 안에 들어 있던 AWS와 구글의 코드도 저마다의 드라이버로 옮겨 갔다.

### 드라이버를 하나 깔아 보기

노트북에는 진짜 저장소가 없으니, CSI를 시험하라고 쿠버네티스 쪽에서 만들어 둔 hostpath 드라이버를 쓴다. 노드의 폴더를 디스크인 셈 치는 것은 `standard`와 같지만, 늘리기와 스냅샷까지 할 줄 안다. 필요한 것만 추려 [`csi-lab.yaml`](/files/study-kubernetes/csi-lab.yaml)에 모아 두었다.

```bash
curl -O https://hobeen-kim.github.io/files/study-kubernetes/csi-lab.yaml
kubectl kustomize "https://github.com/kubernetes-csi/external-snapshotter/client/config/crd?ref=v8.7.1" | kubectl create -f -
kubectl apply -f csi-lab.yaml
kubectl -n csi-lab rollout status statefulset/csi-hostpath
```

```text
…
customresourcedefinition.apiextensions.k8s.io/volumesnapshotclasses.snapshot.storage.k8s.io created
customresourcedefinition.apiextensions.k8s.io/volumesnapshotcontents.snapshot.storage.k8s.io created
customresourcedefinition.apiextensions.k8s.io/volumesnapshots.snapshot.storage.k8s.io created

namespace/csi-lab created
…
csidriver.storage.k8s.io/hostpath.csi.k8s.io created
deployment.apps/snapshot-controller created
statefulset.apps/csi-hostpath created
storageclass.storage.k8s.io/csi-lab created
volumesnapshotclass.snapshot.storage.k8s.io/csi-lab created

…
partitioned roll out complete: 1 new pods have been updated...
```

둘째 명령은 4절에서 쓸 스냅샷 오브젝트의 종류를 클러스터에 더한다. 스냅샷은 쿠버네티스에 처음부터 들어 있는 종류가 아니라서 [따로 깔아야](https://github.com/kubernetes-csi/external-snapshotter/tree/v8.7.1#usage) 한다. 깃허브의 폴더를 통째로 읽어 오는 명령이라 컴퓨터에 git이 있어야 돌아간다. 셋째 명령이 드라이버를 띄운다. 무엇이 생겼는지 보자.

```bash
kubectl get csidriver
kubectl get csinode
kubectl -n csi-lab get pod csi-hostpath-0 -o jsonpath='{range .spec.containers[*]}{.name}{"\n"}{end}'
```

```text
NAME                  ATTACHREQUIRED   …   MODES                  AGE
hostpath.csi.k8s.io   true             …   Persistent,Ephemeral   51s

NAME                    DRIVERS   AGE
saessak-control-plane   0         4d11h
saessak-worker          1         4d11h
saessak-worker2         0         4d11h

hostpath
node-driver-registrar
csi-provisioner
csi-attacher
csi-resizer
csi-snapshotter
```

`csidriver`에는 클러스터에 깔린 드라이버의 이름이 나온다. `csinode`는 노드마다 쓸 수 있는 드라이버가 몇 개인지다. 드라이버 파드가 `saessak-worker`에 떴으므로 그 노드만 1이다. 다른 노드에 떴다면 거기가 1로 나온다.

셋째 출력은 드라이버 파드에 든 컨테이너다. 여섯이나 되지만 저장소 회사가 만드는 것은 맨 위의 `hostpath` 하나뿐이다. 나머지는 [17장](/study/kubernetes/17-pod)에서 본 사이드카이고, 쿠버네티스 쪽이 [만들어 나눠 준다](https://kubernetes-csi.github.io/docs/sidecar-containers.html). 드라이버는 PVC가 무엇인지 모른다. API 서버를 지켜보다가 할 일이 생기면 드라이버를 부르고, 결과를 오브젝트에 적는 일은 사이드카가 맡는다. 40장에서 본 프로비저너의 자리에 앉는 것이 `csi-provisioner`다. PVC가 생기면 드라이버를 불러 디스크를 만들게 하고, 크기가 바뀌면 `csi-resizer`가 나서서 늘리게 한다. 덕분에 저장소 회사는 자기 디스크를 다루는 일만 알면 된다. 공식 문서에서는 이 사이드카들을 external-provisioner, external-attacher처럼 부르니 이름이 달라 보여도 같은 것이다.

![클러스터에 한 벌 있는 드라이버는 사이드카 넷이 부르고, 노드마다 있는 드라이버는 kubelet이 부르는 구조](/images/study-kubernetes/41-driver-parts-light.png)
![클러스터에 한 벌 있는 드라이버는 사이드카 넷이 부르고, 노드마다 있는 드라이버는 kubelet이 부르는 구조](/images/study-kubernetes/41-driver-parts-dark.png)

그림은 운영에서 쓰는 드라이버의 모습이다. 디스크를 만들거나 늘리는 일은 저장소에 부탁하는 것이라 어디서 하든 상관없지만, 마운트는 파드가 뜬 바로 그 노드에서만 할 수 있다. 그래서 왼쪽은 디플로이먼트로 띄우고 오른쪽은 [22장](/study/kubernetes/22-daemonset)의 데몬셋으로 노드마다 하나씩 띄운다. `node-driver-registrar`는 이 노드에 드라이버가 있다고 kubelet에게 알리는 사이드카다.

연습용은 둘을 파드 하나에 몰아 두었다. 노드 하나에만 떠 있으니, 이 드라이버의 디스크를 쓰는 파드도 모두 그 노드로 가게 된다.

[39장](/study/kubernetes/39-k8s-volumes)에서 앱에게는 막아 두자고 한 `hostPath`를 드라이버는 쓴다. 디스크를 파드의 폴더에 마운트해 주려면 kubelet이 파드들의 볼륨을 모아 두는 노드의 폴더를 만져야 하기 때문이다. 그만큼 센 권한이라 앱과 섞지 않고 네임스페이스 `csi-lab`에 따로 두었다.

## 2. 디스크 하나가 붙기까지

이제 이 드라이버가 만든 디스크에 데이터베이스를 띄운다. 늘리고 지우고 되살려 볼 것이라 23장부터 이어 쓰는 farm-db는 건드리지 않고, 이 장에서 쓰고 버릴 `db-lab`을 따로 만든다.

```yaml
# disk-lab.yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: db-lab
spec:
  storageClassName: csi-lab       # standard 대신 방금 깐 것으로
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 1Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: db-lab
spec:
  containers:
    - name: db
      image: postgres:18
      env:
        - name: POSTGRES_USER
          value: farm
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: farm-db
              key: password
      readinessProbe:
        exec:
          command: [pg_isready, -h, 127.0.0.1, -U, farm]
        periodSeconds: 5
      volumeMounts:
        - name: data
          mountPath: /var/lib/postgresql
  volumes:
    - name: data
      persistentVolumeClaim:
        claimName: db-lab
```

40장의 신청서와 달라진 것은 `storageClassName` 한 줄이다. 넣고 나서 PVC와 파드의 이벤트를 차례로 읽는다.

```bash
kubectl apply -f disk-lab.yaml
kubectl wait --for=condition=Ready pod/db-lab --timeout=2m
kubectl describe pvc db-lab
kubectl describe pod db-lab
```

```text
…
Events:
  Type    Reason                 Age   From                        Message
  ----    ------                 ----  ----                        -------
  Normal  ExternalProvisioning   14s   persistentvolume-controller Waiting for a volume to be created either by the external provisioner 'hostpath.csi.k8s.io' …
  Normal  Provisioning           14s   hostpath.csi.k8s.io_…       External provisioner is provisioning volume for claim "farm/db-lab"
  Normal  ProvisioningSucceeded  14s   hostpath.csi.k8s.io_…       Successfully provisioned volume pvc-5eca8f7b-9f5d-4b81-9110-f9edbf41ca0d

…
Events:
  Type     Reason                  Age   From                     Message
  ----     ------                  ----  ----                     -------
  Warning  FailedScheduling        13s   default-scheduler        0/3 nodes are available: pod has unbound immediate PersistentVolumeClaims. …
  Normal   Scheduled               13s   default-scheduler        Successfully assigned farm/db-lab to saessak-worker
  Normal   SuccessfulAttachVolume  13s   attachdetach-controller  AttachVolume.Attach succeeded for volume "pvc-5eca8f7b-9f5d-4b81-9110-f9edbf41ca0d"
  …
  Normal   Started                 7s    kubelet                  spec.containers{db}: Container started
```

`From` 칸을 따라가면 일을 이어받은 순서가 보인다. 먼저 `csi-provisioner`가 드라이버를 불러 디스크를 만들었다. 이 클래스는 40장에서 본 `Immediate`라 파드를 기다리지 않았다. 그사이 스케줄러는 묶이지 않은 PVC가 있다며 한 번 물러났다가, 디스크가 묶이자마자 파드를 `saessak-worker`로 보냈다.

그다음 줄의 `attachdetach-controller`는 [13장](/study/kubernetes/13-cluster-components)에서 본 컨트롤러 매니저 안에 있다. 디스크를 노드에 붙이는 일을 이쪽이 챙긴다. 붙이는 방법은 저장소마다 다르니 직접 하지는 않고, 이 디스크를 이 노드에 붙여 달라는 쪽지를 오브젝트로 적는다.

```bash
kubectl get volumeattachment
```

```text
NAME                ATTACHER              PV               NODE             ATTACHED   AGE
csi-2b5b109a7704…   hostpath.csi.k8s.io   pvc-5eca8f7b-…   saessak-worker   true       14s
```

`csi-attacher`가 이 쪽지를 보고 드라이버를 부르고, 다 됐으면 `ATTACHED`를 `true`로 고친다. 클라우드의 디스크라면 이때 가상 머신에 디스크가 꽂힌다. 맨 마지막이 kubelet이다. 붙은 디스크를 마운트해 파드의 폴더로 보이게 한 다음 컨테이너를 시작한다.

![사이드카가 드라이버를 불러 디스크를 만들고 붙이고, 끝으로 노드의 kubelet이 마운트한 뒤 컨테이너를 시작하는 순서](/images/study-kubernetes/41-attach-order-light.png)
![사이드카가 드라이버를 불러 디스크를 만들고 붙이고, 끝으로 노드의 kubelet이 마운트한 뒤 컨테이너를 시작하는 순서](/images/study-kubernetes/41-attach-order-dark.png)

그림에서는 API 서버를 뺐다. 5번도 컨트롤러 매니저가 사이드카를 직접 부르는 것이 아니라, API 서버에 적은 쪽지를 사이드카가 읽어 가는 것이다. 드라이버가 받은 부름은 드라이버의 로그에 남는다.

```bash
kubectl -n csi-lab logs csi-hostpath-0 -c hostpath | grep -E 'GRPC call: .*(CreateVolume|Publish|Stage)'
```

```text
I1228 13:02:25.406839       1 server.go:98] GRPC call: /csi.v1.Controller/CreateVolume
I1228 13:02:30.391545       1 server.go:98] GRPC call: /csi.v1.Node/NodeStageVolume
I1228 13:02:30.399492       1 server.go:98] GRPC call: /csi.v1.Node/NodePublishVolume
```

앞의 것이 만들기이고 뒤의 둘이 마운트다. 6번의 붙이기(`ControllerPublishVolume`)는 보이지 않는다. 폴더를 디스크인 셈 치는 드라이버라 꽂을 것이 없기 때문이다.

### 어디서 멈췄나

디스크 때문에 파드가 뜨지 않으면 세 단계 가운데 어디서 멈췄는지부터 가린다. 멈춘 자리마다 볼 곳이 다르다.

| 보이는 모습 | 멈춘 단계 | 볼 곳 |
|---|---|---|
| PVC가 `Pending` | 만들기 | provisioner 사이드카 |
| 파드에 `FailedAttachVolume` | 붙이기 | VolumeAttachment |
| 파드에 `FailedMount` | 마운트 | 그 노드의 드라이버 파드 |

첫째 줄을 겪어 보려고 드라이버를 꺼 놓고 PVC를 하나 내 보았다. 오류는 나지 않았다. 드라이버가 만들어 주기를 기다린다는 `ExternalProvisioning` 이벤트만 남은 채 `Pending`에 머물렀고, 드라이버를 다시 켜자 곧바로 묶였다. 이미 떠 있던 `db-lab`은 드라이버가 없는 동안에도 멀쩡히 읽고 썼다. 드라이버는 붙이고 떼는 일을 할 뿐, 읽고 쓰는 길에 서 있지 않다.

둘째 줄은 노드가 갑자기 죽었을 때 자주 만난다. 디스크가 죽은 노드에 붙은 것으로 적혀 있어서 새 노드에 붙이지 못한다. 쿠버네티스는 그 노드가 정말 멈췄는지 확신할 수 없어서, 파드를 지우는 일이 끝나지 않은 채 [6분이 지나야](https://kubernetes.io/docs/concepts/cluster-administration/node-shutdown/#storage-force-detach-on-timeout) 억지로 떼어 낸다.

## 3. 늘리기

드라이버가 하는 일을 보았으니 처음에 거절당한 일을 `db-lab`에서 다시 해 본다. 먼저 나중에 확인할 기록을 두 줄 넣어 둔다.

```bash
kubectl exec db-lab -- psql -U farm -c "CREATE TABLE worklog (id serial PRIMARY KEY, body text)" -c "INSERT INTO worklog (body) VALUES ('seeding'), ('watering')"
kubectl patch pvc db-lab -p '{"spec":{"resources":{"requests":{"storage":"2Gi"}}}}'
kubectl get pvc db-lab
```

```text
CREATE TABLE
INSERT 0 2

persistentvolumeclaim/db-lab patched

NAME     STATUS   VOLUME                                     CAPACITY   …
db-lab   Bound    pvc-5eca8f7b-9f5d-4b81-9110-f9edbf41ca0d   1Gi        …
```

이번에는 받아 주었다. `csi-lab` 클래스에는 `allowVolumeExpansion: true`가 적혀 있다. 그런데 `CAPACITY`는 아직 1Gi다. 이때 `kubectl describe pvc db-lab`을 치면 `Conditions`에 이런 말이 보인다.

```text
Waiting for user to (re-)start a pod to finish file system resize of volume on node.
```

파드를 다시 띄우라는 말처럼 들리지만 그럴 필요는 없다. 그대로 두고 기다려 본다.

```bash
kubectl wait --for=jsonpath='{.status.capacity.storage}'=2Gi pvc/db-lab --timeout=3m
kubectl get pvc db-lab
kubectl get pod db-lab
kubectl describe pvc db-lab
```

```text
persistentvolumeclaim/db-lab condition met

NAME     STATUS   VOLUME                                     CAPACITY   …
db-lab   Bound    pvc-5eca8f7b-9f5d-4b81-9110-f9edbf41ca0d   2Gi        …

NAME     READY   STATUS    RESTARTS   AGE
db-lab   1/1     Running   0          78s

…
  Normal  Resizing                    59s   external-resizer hostpath.csi.k8s.io   External resizer is resizing volume pvc-5eca8f7b-…
  Normal  FileSystemResizeRequired    59s   external-resizer hostpath.csi.k8s.io   Require file system resize of volume on node
  Normal  FileSystemResizeSuccessful  0s    kubelet                                MountVolume.NodeExpandVolume succeeded for volume "pvc-5eca8f7b-…" …
```

1분쯤 지나 2Gi가 됐고, `RESTARTS`는 0이다. 데이터베이스는 디스크가 커지는 줄도 몰랐다. 이벤트를 보면 늘리는 일도 둘로 나뉘어 있다. 저장소가 디스크를 늘리는 일은 금방 끝났지만, 그 위의 파일 시스템을 새 크기에 맞춰 넓히는 일은 노드에서만 할 수 있어서 kubelet이 볼륨을 다시 살필 때까지 기다린 것이다. [40장](/study/kubernetes/40-pv-pvc)의 `standard`와 마찬가지로 이 드라이버도 폴더를 내주므로 `df`로는 달라진 것이 보이지 않는다. 진짜 디스크라면 파드 안에서 커진 크기가 보인다.

너무 키운 것 같아 되돌리려고 하면 막힌다.

```bash
kubectl patch pvc db-lab -p '{"spec":{"resources":{"requests":{"storage":"1Gi"}}}}'
```

```text
The PersistentVolumeClaim "db-lab" is invalid: spec.resources.requests.storage: Forbidden: field can not be less than status.capacity
```

지금 크기보다 [작게 고치는 것은 받지 않는다](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#expanding-persistent-volumes-claims). 줄이고 싶으면 작은 디스크를 새로 신청해 내용을 옮기는 수밖에 없다. 그러니 처음부터 넉넉하게 잡기보다 모자랄 때 늘리는 편이 낫다.

크기 말고 속도를 바꾸고 싶을 때도 있다. 클라우드의 디스크는 1초에 몇 번 읽고 쓸지를 따로 정한다. 그런 값을 적어 둔 [VolumeAttributesClass](https://kubernetes.io/docs/concepts/storage/volume-attributes-classes/)를 만들어 두고 PVC의 `volumeAttributesClassName`을 갈아 적으면, 디스크를 새로 만들지 않고 성능만 바뀐다. 1.34에서 정식이 됐고 드라이버가 할 줄 알아야 한다.

### 늘릴 줄 모르는 클래스에 있다면

거절당한 farm-db는 어떻게 할까. `standard`는 늘릴 줄 모르고, 40장에서 보았듯 낸 신청서의 클래스는 바꾸지 못한다. 그러니 늘릴 줄 아는 클래스로 디스크를 새로 신청해 내용을 옮겨야 한다. 데이터베이스라면 내용을 파일로 뽑았다가 새 디스크에 넣으면 된다.

1. farm-api의 복제본을 0으로 줄인다. 옮기는 동안 적힌 기록은 따라오지 않기 때문이다.
2. `kubectl exec farm-db-0 -- pg_dump -U farm farm > farm.sql`로 내용을 뽑고, 파일을 열어 기록이 들어 있는지 본다.
3. PV를 40장처럼 `Retain`으로 바꿔 옛 디스크가 남게 해 둔 다음, 스테이트풀셋과 `data-farm-db-0`을 지운다.
4. `farm-db.yaml`의 `volumeClaimTemplates`에 `storageClassName`과 새 크기를 적어 다시 넣는다.
5. `kubectl exec -i farm-db-0 -- psql -U farm < farm.sql`로 빈 데이터베이스에 넣고, farm-api를 되돌린다. 옛 PV는 다 옮겨진 것을 보고 나서 치운다.

클래스는 `standard`로 둔 채 크기만 고쳐 이 순서를 밟아 보니 기록이 그대로 옮겨졌다. 그동안 앱은 멈춰 있고, 데이터가 클수록 오래 멈춘다. 소라는 이번에는 옮기지 않기로 했다. farm-db는 배우려고 띄운 것이고, `standard`는 1Gi를 넘겨 써도 막지 않으니 급할 것이 없다. 대신 농장주의 기록을 맡길 디스크라면 처음부터 늘릴 줄 아는 클래스로 신청하기로 했다.

::: warning 스테이트풀셋의 디스크를 늘릴 때
늘릴 줄 아는 클래스에 있어도 챙길 것이 하나 남는다. 23장에서 보았듯 `volumeClaimTemplates`는 고칠 수 없다. PVC를 하나씩 `patch`로 늘리면 디스크는 커지지만 틀에는 옛 크기가 남아, 나중에 복제본을 늘리면 새 파드만 작은 디스크를 받는다. 틀까지 맞추려면 `kubectl delete statefulset`에 `--cascade=orphan`을 붙여 파드를 남긴 채 스테이트풀셋만 지우고, 크기를 고친 파일을 다시 넣는다. 해 보니 돌고 있던 파드가 다시 뜨지 않고 그대로 새 스테이트풀셋의 것이 됐다.
:::

## 4. 스냅샷과 되살리기

`db-lab`으로 돌아오자. 디스크가 넉넉해지니 이번에는 개발자가 오래된 기록을 정리하겠다고 한다. SQL 한 줄이면 된다는데, 소라는 그 한 줄이 무섭다. 지우기 전에 디스크의 지금 모습을 찍어 두기로 했다. 이렇게 어느 순간의 디스크를 찍어 둔 것을 **스냅샷**(snapshot)이라고 한다.

```yaml
# snapshot.yaml
apiVersion: snapshot.storage.k8s.io/v1
kind: VolumeSnapshot
metadata:
  name: before-cleanup
spec:
  volumeSnapshotClassName: csi-lab
  source:
    persistentVolumeClaimName: db-lab      # 이 디스크를 찍어 달라
```

```bash
kubectl apply -f snapshot.yaml
kubectl wait --for=jsonpath='{.status.readyToUse}'=true volumesnapshot/before-cleanup --timeout=2m
kubectl get volumesnapshot
kubectl get volumesnapshotcontent
```

```text
volumesnapshot.snapshot.storage.k8s.io/before-cleanup created

volumesnapshot.snapshot.storage.k8s.io/before-cleanup condition met

NAME             READYTOUSE   SOURCEPVC   …   RESTORESIZE   SNAPSHOTCLASS   SNAPSHOTCONTENT          …
before-cleanup   true         db-lab      …   2Gi           csi-lab         snapcontent-b6d1dbe4-…   …

NAME                     READYTOUSE   …   DELETIONPOLICY   DRIVER                …   VOLUMESNAPSHOT   …
snapcontent-b6d1dbe4-…   true         …   Delete           hostpath.csi.k8s.io   …   before-cleanup   …
```

하나를 넣었는데 둘이 생겼다. 40장의 신청서와 디스크가 여기서도 되풀이된다. `VolumeSnapshot`이 찍어 달라는 신청서이고, `VolumeSnapshotContent`가 저장소에 실제로 찍어 둔 것을 나타낸다. 어느 드라이버로 찍을지, 신청서를 지웠을 때 찍어 둔 것도 지울지는 `VolumeSnapshotClass`에 적혀 있다. 스토리지클래스에 해당하는 것이고, `csi-lab.yaml`이 하나 만들어 두었다.

이제 개발자가 SQL을 돌렸다. 조건을 적는 `WHERE`를 빠뜨렸다.

```bash
kubectl exec db-lab -- psql -U farm -c "DELETE FROM worklog" -c "SELECT * FROM worklog"
```

```text
DELETE 2
 id | body
----+------
(0 rows)
```

모두 지워졌다. 되살릴 때도 PVC를 하나 낸다. 빈 디스크 대신 스냅샷의 내용으로 채워 달라고 적는 칸이 `dataSource`다.

```yaml
# restore.yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: db-restored
spec:
  storageClassName: csi-lab
  dataSource:                              # 이것으로 채워 달라
    apiGroup: snapshot.storage.k8s.io
    kind: VolumeSnapshot
    name: before-cleanup
  accessModes: [ReadWriteOnce]
  resources:
    requests:
      storage: 2Gi                         # 스냅샷보다 작으면 안 된다
```

이 아래에 `---`를 긋고 `disk-lab.yaml`의 파드를 옮겨 적는다. 파드의 `name`과 `claimName`만 `db-restored`로 바꾼다.

```bash
kubectl apply -f restore.yaml
kubectl wait --for=condition=Ready pod/db-restored --timeout=2m
kubectl exec db-restored -- psql -U farm -c "SELECT * FROM worklog"
```

```text
persistentvolumeclaim/db-restored created
pod/db-restored created

pod/db-restored condition met

 id |   body
----+----------
  1 | seeding
  2 | watering
(2 rows)
```

지운 두 줄이 돌아왔다. 다만 `db-lab`은 여전히 비어 있다. 되살리기는 원래 디스크를 옛날로 돌리는 일이 아니라, 옛 모습이 담긴 디스크를 하나 더 만드는 일이다.

![원래 PVC를 스냅샷이 source로 가리키고, 새 PVC가 스냅샷을 dataSource로 가리키며, 셋이 저마다 실물의 기록과 짝을 이룬 모습](/images/study-kubernetes/41-snapshot-objects-light.png)
![원래 PVC를 스냅샷이 source로 가리키고, 새 PVC가 스냅샷을 dataSource로 가리키며, 셋이 저마다 실물의 기록과 짝을 이룬 모습](/images/study-kubernetes/41-snapshot-objects-dark.png)

크기는 스냅샷의 `RESTORESIZE` 이상으로 적는다. 1Gi로 적어 보았더니 PVC가 `Pending`에 머물고 이런 이벤트가 남았다.

```text
… requested volume size 1073741824 is less than the size 2147483648 for the source snapshot before-cleanup
```

되살린 디스크를 어떻게 쓸지는 잃은 것에 달렸다. 몇 줄만 잃었다면 `db-restored`에서 그 줄을 꺼내 원래 데이터베이스에 넣는다. 통째로 되돌려야 한다면 디스크를 바꿔 끼운다. 스테이트풀셋은 디스크를 이름으로만 찾아가므로, 되살린 디스크에 그 이름을 붙이면 된다. 스테이트풀셋 `farm-db`의 디스크가 `csi-lab`처럼 스냅샷을 찍을 줄 아는 클래스에 있다면 순서가 이렇다.

1. 복제본을 0으로 줄여 파드를 내린다.
2. `data-farm-db-0`을 지운다. 되살린 것에 필요한 기록이 다 있는지 확인한 다음에만 한다.
3. `restore.yaml`처럼 같은 클래스와 `dataSource`를 적은 PVC를 `data-farm-db-0`이라는 이름으로 만든다.
4. 복제본을 1로 되돌린다.

연습용 스테이트풀셋으로 해 보니 `farm-db-0`이 새로 만든 디스크를 제 것인 줄 알고 붙였고, 스냅샷에 있던 기록이 나왔다. 지금의 farm-db는 이렇게 되돌릴 수 없다. `standard`로는 찍어 둘 수가 없으니, 큰 정리를 하기 전에 3절처럼 파일로 뽑아 둔다.

## 5. 스냅샷은 백업인가

명령 한 번에 찍히고 몇 초 만에 되살아나니, 날마다 하나씩 찍어 두면 백업은 끝난 것 같다. 그 전에 두 가지를 따져 봐야 한다. 찍어 둔 것이 온전한가, 그리고 필요한 날에 그것이 남아 있는가.

### 돌고 있는 데이터베이스를 찍어도 되나

소라는 `db-lab`이 돌고 있는 채로 디스크를 찍었다. 데이터베이스에게 멈추라고 하지도, 곧 찍는다고 알리지도 않았다. 되살린 쪽의 로그를 보면 데이터베이스가 이 일을 어떻게 받아들였는지 알 수 있다.

```bash
kubectl logs db-restored
```

```text
…
… LOG:  database system was interrupted; last known up at 2026-12-28 13:02:37 UTC
… LOG:  database system was not properly shut down; automatic recovery in progress
… LOG:  redo starts at 0/1BC6F30
… LOG:  redo done at 0/1C49EA8 …
… LOG:  database system is ready to accept connections
```

제대로 꺼지지 않았다고 적혀 있다. 디스크만 놓고 보면 어느 순간 전원이 뽑힌 서버와 다를 것이 없기 때문이다. 데이터베이스는 그런 일에 대비해 고칠 내용을 로그에 먼저 적어 둔다. PostgreSQL은 이 로그를 WAL이라고 부르며, 다시 뜰 때 로그를 따라 마저 적는다. 위의 `redo`가 그 일이다([데이터베이스 스터디 46장](/study/database/46-log-recovery)). 그래서 데이터와 WAL이 디스크 하나에 함께 있으면, 돌고 있을 때 찍어도 [되살아난다](https://www.postgresql.org/docs/18/backup-file.html).

디스크가 둘이면 이야기가 달라진다. 속도를 내려고 데이터와 WAL을 다른 디스크에 두는 일이 흔한데, 스냅샷을 하나씩 따로 찍으면 두 순간이 어긋난다. 데이터에는 있는 변경이 WAL에는 없을 수 있어서 로그를 따라가도 맞춰지지 않는다. 이때는 같은 라벨을 붙인 PVC 여럿을 한순간에 찍어 주는 [볼륨 묶음 스냅샷](https://kubernetes.io/blog/2026/05/08/kubernetes-v1-36-volume-group-snapshot-ga/)(VolumeGroupSnapshot)을 쓴다. 1.36에서 정식이 됐고, 이것도 드라이버가 할 줄 알아야 한다. 그럴 수 없으면 찍는 동안 데이터베이스를 세운다.

::: info 연습용 드라이버는 한순간을 찍지 못한다
hostpath 드라이버는 폴더를 [차례로 묶어 베낀다](https://github.com/kubernetes-csi/csi-driver-host-path/blob/v1.19.0/pkg/hostpath/hostpath.go). 베끼는 사이에 파일이 바뀌면 앞뒤가 어긋난다. 여기서는 그동안 아무도 쓰지 않아서 탈이 없었다. 운영에서 쓸 저장소라면 스냅샷이 한순간의 모습을 담는지 문서에서 확인한다.
:::

### 그것은 어디에 있나

온전하게 찍혔다면 다음은 찍어 둔 자리다. 드라이버 파드가 뜬 노드를 들여다보자. 1절의 `csinode`에서 1이 나온 노드다.

```bash
docker exec saessak-worker ls /var/lib/csi-hostpath-data
```

```text
1c5449a6-02bf-11f2-b9a5-ea4d52f37049.snap
1d095275-02bf-11f2-b9a5-ea4d52f37049
ed882530-02be-11f2-b9a5-ea4d52f37049
state.json
```

`.snap`으로 끝나는 것이 스냅샷이고, 그 아래 둘이 `db-restored`와 `db-lab`의 디스크다. 셋이 한 폴더에 나란히 있다. 이 노드를 잃는 날에는 원본도 스냅샷도 함께 잃는다.

진짜 저장소는 이보다 낫지만 울타리가 없는 것은 아니다. 저장 장비의 스냅샷은 보통 그 장비 안에 남는다. AWS의 네트워크 디스크인 EBS는 스냅샷을 디스크와 다른 곳에 두고, 한 지역(리전) 안의 [모든 가용 영역에 베껴 둔다](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-snapshots.html). 지역은 가까운 가용 영역 몇 개를 묶은 것이다. 디스크가 고장 나는 것은 막아 주지만, 같은 지역이고 같은 계정이다. 계정을 빼앗기거나 누군가 지워 버리면 역시 함께 사라진다.

쿠버네티스 안에도 함께 잃는 길이 있다. `VolumeSnapshot`은 네임스페이스에 든 오브젝트이고, `csi-lab` 클래스의 `deletionPolicy`는 `Delete`다. 네임스페이스를 새로 하나 만들어 디스크와 스냅샷을 두고, 네임스페이스를 지워 보았다. 몇 초 만에 PVC와 PV와 스냅샷이 모두 없어졌고 노드의 폴더에서도 파일이 사라졌다. 명령 하나에 원본과 사본이 같이 지워진 것이다.

![디스크와 스냅샷은 한 저장소와 계정 안에 있어 함께 사라질 수 있고, 다른 지역과 계정으로 옮긴 것만 따로 남는 모습](/images/study-kubernetes/41-same-place-light.png)
![디스크와 스냅샷은 한 저장소와 계정 안에 있어 함께 사라질 수 있고, 다른 지역과 계정으로 옮긴 것만 따로 남는 모습](/images/study-kubernetes/41-same-place-dark.png)

오른쪽으로 건너간 것만 백업이라고 부를 수 있다. 클라우드라면 스냅샷을 [다른 지역이나 다른 계정으로 복사](https://docs.aws.amazon.com/ebs/latest/userguide/ebs-copy-snapshot.html)하고, 그럴 수 없으면 되살린 디스크에서 데이터베이스의 내용을 파일로 뽑아 밖으로 보낸다. 오브젝트와 볼륨을 함께 묶어 정해 둔 때마다 밖으로 옮겨 주는 [Velero](https://velero.io/docs/) 같은 도구도 있다. 몇 벌을 어디에 얼마나 오래 둘지는 [데이터베이스 스터디 57장](/study/database/57-backup)이 맡는다. 또 하나, 스냅샷으로는 찍은 순간으로만 돌아간다. 새벽 세 시에 찍은 것으로는 낮에 적은 기록을 찾지 못한다. 사고 직전으로 돌아가려면 그 뒤의 로그까지 보관해야 하고, 그 방법은 [58장](/study/database/58-restore-pitr)에 있다.

그렇다고 스냅샷이 쓸모없는 것은 아니다. 빠르고 가벼워서 판을 올리기 직전이나 큰 정리를 하기 직전에 되돌아올 자리를 만들어 두기에 이만한 것이 없다. 소라가 방금 한 일이 그것이었다.

### 치우기

연습이 끝났으니 치운다. 순서가 있다. 디스크와 스냅샷을 실제로 지우는 것도 드라이버의 일이라, 드라이버를 먼저 지우면 지워 줄 이가 없어 PV가 `Released`로 남는다.

```bash
kubectl delete pod db-lab db-restored
kubectl delete volumesnapshot before-cleanup
kubectl delete pvc db-lab db-restored
kubectl delete -f csi-lab.yaml
kubectl kustomize "https://github.com/kubernetes-csi/external-snapshotter/client/config/crd?ref=v8.7.1" | kubectl delete -f -
```

::: tip 핵심 정리
- CSI는 저장소를 끼우는 자리다. 저장소 회사는 드라이버만 만들고, API 서버를 지켜보다가 드라이버를 부르는 일은 사이드카가 한다.
- 디스크는 만들고, 노드에 붙이고, 마운트하는 세 단계를 거친다. 붙이기는 컨트롤러 매니저와 external-attacher가, 마운트는 kubelet이 한다.
- `allowVolumeExpansion`이 켜진 클래스라면 PVC의 크기를 고쳐 돌고 있는 채로 늘릴 수 있다. 줄이지는 못한다. 늘릴 줄 모르는 클래스에 있으면 새 디스크로 내용을 옮긴다.
- 스냅샷에서 되살리면 원래 디스크가 돌아가는 것이 아니라 새 디스크가 생긴다. 새 PVC의 `dataSource`에 스냅샷을 적는다.
- 디스크 하나에 든 데이터베이스는 스냅샷에서 되살아난다. 디스크가 둘이면 같은 순간에 찍어야 한다.
- 스냅샷은 원본과 같은 저장소나 계정 안에 있다. 밖으로 옮겨야 백업이다.
:::

## 문제로 확인하기

::: quiz 확인
클러스터에 노드 `node-4`를 새로 붙인 뒤로, 디스크를 쓰는 파드가 그 노드에 가면 시작하지 못한다. 다른 노드에서는 멀쩡하다. 가장 먼저 볼 것은 무엇인가?

```text
NAME          STATUS   VOLUME     CAPACITY   …
report-data   Bound    pvc-7d1e   20Gi       …

Events:
  Normal   SuccessfulAttachVolume  …  AttachVolume.Attach succeeded for volume "pvc-7d1e"
  Warning  FailedMount             …  … driver name ebs.csi.aws.com not found in the list of registered CSI drivers
```

1. 스토리지클래스에 `allowVolumeExpansion`이 있는지 본다
2. provisioner 사이드카의 로그를 본다
3. PVC를 지우고 다시 만든다
4. 드라이버의 데몬셋 파드가 `node-4`에 떠 있는지 본다

답: 4

PVC는 `Bound`이고 붙이기도 성공했으니 앞의 두 단계는 끝났다. 멈춘 곳은 그 노드의 kubelet이 드라이버를 불러 마운트하는 자리인데, kubelet은 그런 드라이버를 모른다고 한다. 노드 쪽 드라이버가 떠서 kubelet에게 알려야 목록에 오른다. `kubectl get csinode`에서 이 노드의 수가 모자라게 나올 것이다. 새 노드의 테인트가 데몬셋의 파드를 막고 있지 않은지도 본다.

provisioner는 디스크를 만드는 단계의 사이드카라 이미 제 일을 마쳤다. PVC를 지우면 고쳐지기는커녕 데이터를 잃을 수 있다.
:::

::: quiz 확인
스테이트풀셋 `queue`는 복제본이 셋이고 `volumeClaimTemplates`의 크기는 10Gi다. 디스크가 차서 PVC 셋을 `kubectl patch`로 30Gi까지 늘렸고, 다른 것은 건드리지 않았다. 한 달 뒤 복제본을 넷으로 늘리면 `data-queue-3`의 크기는 몇 Gi인가?

답: 10 | 10Gi | 10GB

새 PVC는 틀에서 찍어 낸다. PVC를 늘려도 틀은 바뀌지 않으므로 넷째만 10Gi로 태어난다. 같은 일을 하는 파드 넷 가운데 하나만 먼저 꽉 차는 까닭이 된다.

틀의 크기는 고쳐 넣을 수 없는 칸이다. `--cascade=orphan`으로 스테이트풀셋만 지우고 30Gi로 고친 파일을 다시 넣어 둔다.
:::

::: quiz 확인
데이터베이스가 데이터와 로그를 PVC 둘에 나눠 쓴다. 새벽마다 크론잡이 데이터 쪽 스냅샷을 찍고, 끝나면 이어서 로그 쪽을 찍는다. 되살리는 연습을 해 보니 어떤 날의 것으로는 데이터베이스가 시작되고, 어떤 날의 것으로는 시작되지 않는다. 무엇을 고쳐야 하는가?

1. 두 PVC에 같은 라벨을 붙이고 묶음 스냅샷으로 한순간에 찍는다
2. 되살릴 PVC의 크기를 스냅샷보다 크게 잡는다
3. 스냅샷 클래스의 `deletionPolicy`를 `Retain`으로 바꾼다
4. 하루에 한 번이 아니라 한 시간마다 찍는다

답: 1

두 스냅샷 사이에 쓰기가 있었던 날은 데이터와 로그가 서로 다른 순간을 담는다. 그러면 로그를 따라가도 맞춰지지 않는다. 쓰기가 없던 날에만 우연히 맞았던 것이다. 둘을 같은 순간에 찍거나, 찍는 동안 데이터베이스를 세운다.

크기가 모자랐다면 날마다 똑같이 `Pending`에서 멈췄을 것이다. `deletionPolicy`는 지울 때의 일이고, 더 자주 찍어도 두 순간이 어긋나는 것은 그대로다.
:::

## 다음 챕터

[쿠버네티스에서 데이터베이스를 돌릴까](/study/kubernetes/42-database-on-k8s)에서는 디스크와 스냅샷까지 갖춘 클러스터에 농장의 기록을 맡겨도 되는지 따진다. 원본이 죽었을 때 저절로 이어받는 데이터베이스를 띄워 보고, 관리형 서비스와 견준다.
