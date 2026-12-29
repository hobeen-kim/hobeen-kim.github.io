---
title: "PV와 PVC: 디스크를 신청해서 쓰기"
description: "PVC로 디스크를 신청하면 PV가 생겨 묶이기까지를 이벤트로 따라간다. 디스크를 쥔 앱의 롤아웃이 멈추는 까닭, 지운 PVC의 디스크를 되살리는 법, 묶이지 않을 때 읽을 이벤트를 실제 출력으로 본다."
date: 2026-12-24
tags: [쿠버네티스, PV, PVC, 스토리지클래스, reclaimPolicy]
prev: /study/kubernetes/39-k8s-volumes
next: /study/kubernetes/41-csi-snapshot
---

# PV와 PVC: 디스크를 신청해서 쓰기

## 면접 질문

::: details Q1. (기본) PV와 PVC를 둘로 나눈 까닭은 무엇인가?
앱을 만드는 사람이 저장소의 사정을 몰라도 되게 하려는 것이다. PVC에는 크기와 쓰는 방식만 적고, 파드는 그 PVC의 이름만 가리킨다. 실제 디스크가 무엇이고 어디에 있는지는 PV에 적힌다. 그래서 같은 매니페스트를 노트북에 넣으면 노드의 폴더가, 클라우드에 넣으면 네트워크 디스크가 붙는다. PVC는 네임스페이스에 들고 PV는 클러스터 전체의 것이며, 둘은 하나씩만 묶인다.
:::

::: details Q2. (기본) PVC를 만들었는데 계속 `Pending`이다. 고장인가?
이벤트를 봐야 안다. `WaitForFirstConsumer`라면 정상이다. 그 PVC를 쓰는 파드가 생겨 갈 노드가 정해질 때까지 디스크를 만들지 않고 기다리는 것이다. 디스크를 먼저 만들면 파드가 갈 수 없는 노드나 가용 영역에 생길 수 있기 때문이다. `not found`나 `ProvisioningFailed`라면 클래스 이름이 틀렸거나 그 저장소가 못 하는 방식을 신청한 것이다.
:::

::: details Q3. (기본) `ReadWriteOnce`는 파드 하나만 쓸 수 있다는 뜻인가?
아니다. 노드 하나에만 붙는다는 뜻이다. 같은 노드에 뜬 파드라면 여럿이 함께 읽고 쓴다. 클러스터를 통틀어 파드 하나로 묶으려면 `ReadWriteOncePod`를 쓴다. 여러 노드에서 함께 쓰려면 `ReadWriteMany`인데, 이것은 NFS처럼 여럿이 함께 쓰도록 만든 저장소라야 된다.
:::

::: details Q4. (심화) 디스크를 쓰는 디플로이먼트에 새 판을 올렸더니 롤아웃이 끝나지 않는다. 까닭은 무엇인가?
새 파드와 옛 파드가 서로를 기다리고 있을 때가 많다. 롤링 업데이트는 새 파드가 준비된 다음에야 옛 파드를 끝내는데, 새 파드는 옛 파드가 디스크를 놓아야 뜰 수 있다. `ReadWriteOncePod`이면 늘 그렇고, `ReadWriteOnce`라도 새 파드가 다른 노드로 가면 그렇다. `strategy`를 `Recreate`로 바꿔 옛 파드부터 끝내게 하면 풀린다. 그동안은 앱이 멈춘다.
:::

::: details Q5. (심화) PVC를 지우면 데이터는 어떻게 되는가? 남기려면 어떻게 하는가?
PV의 `persistentVolumeReclaimPolicy`가 정한다. 저절로 만들어진 PV는 스토리지클래스의 값을 물려받는데 기본이 `Delete`라, PVC를 지우면 PV와 디스크까지 지워진다. 잃으면 안 되는 것은 PV를 `Retain`으로 고쳐 둔다. 그러면 PVC를 지워도 PV가 `Released`로 남는다. 다시 쓰려면 PV에 적힌 옛 PVC의 고유 번호를 지우고 PVC를 다시 넣는다. 실수를 막는 장치일 뿐 백업은 아니다.
:::

::: info 학습 목표
- PVC를 적어 파드에 디스크를 붙이고, 파드가 바뀌어도 파일이 남는 것을 확인할 수 있다.
- PVC를 넣은 뒤 디스크가 생기기까지 누가 무엇을 하는지 순서대로 설명할 수 있다.
- 접근 방식 넷을 구분하고, 디스크를 쥔 앱의 롤아웃이 멈추는 까닭을 설명할 수 있다.
- PVC를 지워도 디스크가 남게 해 두고, 남은 디스크를 다시 붙일 수 있다.
- `Pending`에 걸린 PVC와 파드의 이벤트를 읽고 까닭을 찾을 수 있다.
:::

::: tip 시작하기 전에
[39장](/study/kubernetes/39-k8s-volumes)의 `farm-photo.yaml`을 이어서 고친다. 명령의 출력은 노트북의 클러스터에서 돌린 것이고, 클라우드의 디스크를 말하는 자리는 공식 문서를 따랐다.
:::

민지의 사진을 둘 자리를 찾다가 39장이 끝났다. 파드가 새로 떠도 남는 디스크가 있어야 하는데, 앱의 매니페스트에 저장소의 주소를 박고 싶지는 않다. 회사에서 노트북이 필요할 때를 떠올려 보자. 필요한 사양을 신청서에 적어 내면 되고, 그것이 어느 창고의 몇 번 선반에 있는지는 몰라도 된다.

쿠버네티스에서는 디스크도 신청서를 내고 받는다. [23장](/study/kubernetes/23-statefulset)의 farm-db가 이미 그렇게 했다. 그때는 스테이트풀셋이 신청서를 대신 써 주었고, 이번에는 직접 쓴다.

## 1. 신청서와 디스크

신청서의 이름은 **PVC**(PersistentVolumeClaim)다. `farm-photo.yaml`의 맨 앞에 이것을 적고 `---`를 그어 디플로이먼트 앞에 둔다.

```yaml
apiVersion: v1
kind: PersistentVolumeClaim
metadata:
  name: photos
spec:
  accessModes: [ReadWriteOnce]    # 노드 하나에 붙여 읽고 쓴다
  resources:
    requests:
      storage: 1Gi                # 이만한 크기로
---
```

적은 것은 쓰는 방식과 크기뿐이다. 어떤 디스크인지, 어디에 있는지는 한 글자도 없다. 디플로이먼트의 볼륨은 아직 39장의 `hostPath` 그대로 두고, 신청서만 냈을 때 무슨 일이 생기는지 먼저 본다.

```bash
kubectl apply -f farm-photo.yaml
kubectl get pvc
kubectl describe pvc photos
```

```text
persistentvolumeclaim/photos created
deployment.apps/farm-photo created

NAME     STATUS    VOLUME   CAPACITY   ACCESS MODES   STORAGECLASS   …   AGE
photos   Pending                                      standard       …   6s

…
Used By:       <none>
Events:
  Type    Reason                Age   From                         Message
  ----    ------                ----  ----                         -------
  Normal  WaitForFirstConsumer  6s    persistentvolume-controller  waiting for first consumer to be created before binding
```

`Pending`이지만 고장은 아니다. 이벤트를 보면 이 신청서를 쓸 첫 손님, 곧 파드가 생기기를 기다리고 있다. 왜 기다리는지는 2절에서 보고, 파드부터 붙여 준다. 디플로이먼트의 끝에서 `hostPath`이던 볼륨을 신청서의 이름으로 바꾼다.

```yaml
          volumeMounts:
            - name: photos
              mountPath: /photos
      volumes:
        - name: photos
          persistentVolumeClaim:
            claimName: photos           # 신청서의 이름
```

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl get pvc
```

```text
persistentvolumeclaim/photos unchanged
deployment.apps/farm-photo configured

…
deployment "farm-photo" successfully rolled out

NAME     STATUS   VOLUME                                     CAPACITY   ACCESS MODES   STORAGECLASS   …
photos   Bound    pvc-59b53336-ecbb-4648-8d9b-39b5673e88a4   1Gi        RWO            standard       …
```

`Bound`, 디스크를 받았다는 뜻이다. 39장에서 사진을 잃었던 일을 다시 해 본다. 사진을 넣고 파드를 지운다.

```bash
kubectl exec deployment/farm-photo -- sh -c 'echo "앞들 논, 4월 2일" > /photos/apdeul.txt'
kubectl delete pod farm-photo-5474f65b7d-x5fpf
kubectl rollout status deployment/farm-photo
kubectl get pods -l app=farm-photo -o wide
kubectl exec deployment/farm-photo -- ls /photos
```

```text
pod "farm-photo-5474f65b7d-x5fpf" deleted from farm namespace

deployment "farm-photo" successfully rolled out

NAME                          READY   STATUS    …   IP           NODE              …
farm-photo-5474f65b7d-s8wm2   1/1     Running   …   10.244.1.4   saessak-worker2   …

apdeul.txt
```

파드의 이름도 주소도 바뀌었는데 사진은 그대로다. 그러면 `VOLUME` 칸의 긴 이름은 무엇일까. 우리는 그런 것을 만든 적이 없다.

```bash
kubectl get pv
```

```text
NAME                                       CAPACITY   ACCESS MODES   RECLAIM POLICY   STATUS   CLAIM         …
…
pvc-59b53336-ecbb-4648-8d9b-39b5673e88a4   1Gi        RWO            Delete           Bound    farm/photos   …
```

이것이 디스크 쪽이다. 클러스터가 쓸 수 있는 디스크 하나하나를 나타내는 오브젝트를 **PV**(PersistentVolume)라고 한다. 23장의 farm-db가 떠 있다면 그 디스크도 함께 나온다. `CLAIM` 칸에는 이 디스크를 받아 간 신청서가 `farm/photos`라고 적혀 있다.

![farm 네임스페이스의 파드가 PVC를 가리키고, PVC는 클러스터 전체에 속한 PV와 묶이고, PV가 실제 디스크를 가리키는 모습](/images/study-kubernetes/40-claim-and-disk-light.png)
![farm 네임스페이스의 파드가 PVC를 가리키고, PVC는 클러스터 전체에 속한 PV와 묶이고, PV가 실제 디스크를 가리키는 모습](/images/study-kubernetes/40-claim-and-disk-dark.png)

왼쪽은 앱을 만드는 사람의 몫이고 오른쪽은 저장소를 돌보는 쪽의 몫이다. 파드는 PVC의 이름만 알고, 진짜 디스크가 무엇인지는 PV에만 적혀 있다. 한번 묶이면 [하나에 하나씩](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#binding)이라 다른 신청서가 끼어들지 못한다. 덕분에 같은 신청서가 노트북에서도 클라우드에서도 통한다. 노트북에서는 노드의 폴더가, 클라우드에서는 네트워크 디스크가 오른쪽에 올 뿐이다.

## 2. 디스크는 누가 만들었나

신청서만 냈는데 디스크가 생겼으니 누군가 만들어 준 것이다. 누구인지는 PVC의 `STORAGECLASS` 칸에 있던 `standard`를 따라가면 나온다.

```bash
kubectl get storageclass
```

```text
NAME                 PROVISIONER             RECLAIMPOLICY   VOLUMEBINDINGMODE      ALLOWVOLUMEEXPANSION   AGE
standard (default)   rancher.io/local-path   Delete          WaitForFirstConsumer   false                  4d11h
```

**스토리지클래스**(StorageClass)는 디스크의 종류마다 하나씩 두는 오브젝트다. 어떤 디스크를 누가 어떻게 만들지가 적혀 있다. `PROVISIONER`가 디스크를 만드는 프로그램의 이름인데, 이런 프로그램을 프로비저너(provisioner)라고 한다. kind에는 노드의 폴더를 디스크로 내주는 `local-path`가 깔려 있다. PVC에 `storageClassName`을 적으면 그 클래스를 쓰고, 적지 않으면 `(default)`가 붙은 것이 맡는다. 빠른 디스크와 값싼 디스크를 클래스 둘로 나눠 두면, 앱은 이름으로 고르기만 하면 된다.

### 노드를 고르고 나서 만든다

1절에서 PVC는 파드가 생길 때까지 `Pending`이었다. 그사이에 무슨 일이 있었는지 이벤트를 차례대로 늘어놓고, 순서를 볼 줄만 남겼다.

```bash
kubectl get events --sort-by=.metadata.creationTimestamp
```

```text
LAST SEEN   …   REASON                  OBJECT                            MESSAGE
11s         …   WaitForFirstConsumer    persistentvolumeclaim/photos      waiting for first consumer to be created before binding
5s          …   SuccessfulCreate        replicaset/farm-photo-…           Created pod: farm-photo-5474f65b7d-x5fpf
5s          …   Provisioning            persistentvolumeclaim/photos      External provisioner is provisioning volume for claim "farm/photos"
2s          …   ProvisioningSucceeded   persistentvolumeclaim/photos      Successfully provisioned volume pvc-59b53336-…
0s          …   Scheduled               pod/farm-photo-5474f65b7d-x5fpf   Successfully assigned farm/farm-photo-5474f65b7d-x5fpf to saessak-worker2
```

파드가 만들어진 다음에 디스크를 만들기 시작했다. 그리고 디스크가 다 된 다음에야 파드의 자리가 정해졌다(`Scheduled`). [26장](/study/kubernetes/26-scheduler)에서는 스케줄러가 노드를 고르면 곧바로 배정했는데, 이번에는 그 사이에 디스크를 만드는 일이 끼어 있다.

![PVC는 파드를 기다리고, 스케줄러가 노드를 고르면 프로비저너가 그 노드에 디스크를 만들고, 묶인 다음 파드가 배정되는 순서](/images/study-kubernetes/40-wait-for-pod-light.png)
![PVC는 파드를 기다리고, 스케줄러가 노드를 고르면 프로비저너가 그 노드에 디스크를 만들고, 묶인 다음 파드가 배정되는 순서](/images/study-kubernetes/40-wait-for-pod-dark.png)

3번에서 스케줄러는 고른 노드를 PVC에 적어 두고 기다린다. 프로비저너가 그것을 보고 바로 그 노드에 디스크를 만든다. 이렇게까지 하는 까닭은 디스크에도 자리가 있기 때문이다. PV를 들여다보면 이 디스크를 쓸 수 있는 노드가 적혀 있다.

```bash
kubectl describe pv pvc-59b53336-ecbb-4648-8d9b-39b5673e88a4
```

```text
…
Node Affinity:
  Required Terms:
    Term 0:        kubernetes.io/hostname in [saessak-worker2]
…
```

신청서를 받자마자 디스크부터 만들었다고 해 보자. `saessak-worker`에 만들었는데 마침 그 노드에 파드가 들어갈 메모리가 없으면, 디스크는 이쪽에 있고 파드는 저쪽에만 갈 수 있어 영영 뜨지 못한다. 클라우드의 디스크도 대개 가용 영역 하나에 묶여 있어 사정이 같다([27장](/study/kubernetes/27-taints-spread)). 그래서 파드가 갈 곳을 먼저 정한다. 클래스의 `VOLUMEBINDINGMODE`에 적힌 [`WaitForFirstConsumer`](https://kubernetes.io/docs/concepts/storage/storage-classes/#volume-binding-mode)가 그 뜻이고, 신청하자마자 만드는 쪽은 `Immediate`다.

39장의 `hostPath`와 갈리는 곳도 여기다. 둘 다 결국 노드의 폴더지만, 이번에는 어느 노드의 것인지가 PV에 적혀 있다. 스케줄러가 그것을 보고 파드를 늘 `saessak-worker2`로 돌려보냈기 때문에 사진이 이어졌다. 대신 그 노드가 고장 나면 파드는 갈 곳이 없고 사진도 함께 잃는다. 노드가 고장 나도 남는 디스크를 받으려면 클라우드의 네트워크 디스크처럼 노드 밖에 있는 것을 내주는 클래스가 있어야 한다. PVC는 그때도 그대로다.

크기도 클래스에 따라 뜻이 달라진다. 1Gi를 신청했는데 안에서 재 보면 엉뚱한 값이 나온다.

```bash
kubectl exec deployment/farm-photo -- df -h /photos
```

```text
Filesystem                Size      Used Available Use% Mounted on
/dev/vdb1                39.1G     11.7G     25.4G  31% /photos
```

`local-path`는 폴더를 하나 만들어 줄 뿐이라 노드의 디스크를 통째로 보여 준다. 1Gi를 넘겨 써도 막지 않는다. 클라우드의 디스크는 신청한 크기로 만들어지니 다 차면 쓰기가 막힌다. 노트북에서 괜찮았다고 크기를 대충 적어 두면 운영에서 탈이 난다.

### 미리 만들어 둔 디스크

프로비저너 없이 사람이 PV를 미리 만들어 둘 수도 있다. 이미 자료가 든 디스크를 붙일 때 이렇게 한다. 39장 끝에서 앱의 매니페스트에 박혀 있던 파일 서버의 주소가 PV로 옮겨 온다.

```yaml
apiVersion: v1
kind: PersistentVolume
metadata:
  name: nas-photos
spec:
  capacity:
    storage: 5Gi
  accessModes: [ReadWriteMany]
  persistentVolumeReclaimPolicy: Retain
  storageClassName: ""                  # 클래스 없이 손으로 만든 것
  nfs:
    server: nas.saessak.example
    path: /photos
```

PVC에도 `storageClassName: ""`라고 적어야 이것과 묶인다. 줄을 아예 빼면 기본 클래스로 가서 새 디스크를 만들어 버린다. 크기는 신청한 것 이상이면 맞는 것으로 친다. 1Gi를 신청해 이 PV와 묶어 보니 PVC의 `CAPACITY`에 5Gi가 나왔다. 하나에 하나씩이라 남는 4Gi를 다른 신청서가 나눠 쓰지는 못한다.

## 3. 읽고 쓰는 방식

신청서의 `accessModes`에 적은 `ReadWriteOnce`는 이름만 보면 하나만 쓸 수 있다는 말 같다. 정말 그런지 파드를 둘로 늘려, 저마다 자기 이름을 같은 파일에 적게 해 본다.

```bash
kubectl scale deployment/farm-photo --replicas=2
kubectl rollout status deployment/farm-photo
kubectl get pods -l app=farm-photo -o wide
kubectl exec farm-photo-5474f65b7d-9dfp4 -- sh -c 'hostname >> /photos/who.txt'
kubectl exec farm-photo-5474f65b7d-s8wm2 -- sh -c 'hostname >> /photos/who.txt'
kubectl exec deployment/farm-photo -- cat /photos/who.txt
```

```text
…
NAME                          READY   STATUS    …   NODE              …
farm-photo-5474f65b7d-9dfp4   1/1     Running   …   saessak-worker2   …
farm-photo-5474f65b7d-s8wm2   1/1     Running   …   saessak-worker2   …

farm-photo-5474f65b7d-9dfp4
farm-photo-5474f65b7d-s8wm2
```

둘 다 뜨고 둘 다 적었다. `Once`가 세는 것은 파드가 아니라 노드다. 디스크가 붙은 노드 안에서는 파드가 몇이든 함께 쓴다. 23장에서 데이터베이스 둘이 한 디스크에 써서 표를 잃은 사고도 그래서 막히지 않았다. 적을 수 있는 방식은 모두 [넷](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#access-modes)이다.

| 접근 방식 | 줄임말 | 붙는 곳 |
|---|---|---|
| `ReadWriteOnce` | RWO | 노드 하나, 그 안의 파드 여럿 |
| `ReadOnlyMany` | ROX | 여러 노드, 읽기 |
| `ReadWriteMany` | RWX | 여러 노드, 읽고 쓰기 |
| `ReadWriteOncePod` | RWOP | 클러스터를 통틀어 파드 하나 |

이 칸은 저장소가 할 수 있는 것 가운데서 고르는 자리다. 적는다고 없던 재주가 생기지는 않는다. `standard`에 RWX를 신청하면 디스크를 만들지 못하고 `NodePath only supports ReadWriteOnce and ReadWriteOncePod`라는 이벤트가 남는다. 클라우드의 디스크도 대개 RWO까지만 되고, 여러 노드에서 함께 쓰려면 NFS처럼 그러라고 만든 저장소가 있어야 한다.

쓰기를 막는 자물쇠도 아니다. ROX라고 적었다고 저절로 읽기 전용이 되지는 않으니, 막으려면 `volumeMounts`에 `readOnly: true`를 적는다. 쓰는 파드의 수를 세어 막아 주는 것도 RWOP뿐이다. 문서에는 RWOP가 CSI 드라이버가 만든 디스크에서만 된다고 적혀 있다. CSI 드라이버는 저장소 회사가 정해진 약속에 맞춰 만든 프로그램으로, 다음 장에서 하나 깔아 본다. `standard`는 그런 드라이버가 아닌데도, 해 보니 스케줄러가 막았다.

### 디스크를 쥔 앱의 롤아웃

사진을 한 파드만 고쳐 쓰게 하려고 RWOP로 바꾸기로 했다. `farm-photo.yaml`의 `ReadWriteOnce`를 `ReadWriteOncePod`로 고쳐 넣는다.

```bash
kubectl apply -f farm-photo.yaml
```

```text
The PersistentVolumeClaim "photos" is invalid: spec: Forbidden: spec is immutable after creation except resources.requests and volumeAttributesClassName for bound claims
…
```

신청서는 낸 다음에 고칠 수 없다. 바꿀 수 있는 것은 크기와, 디스크의 성능을 고르는 `volumeAttributesClassName`뿐이다([41장](/study/kubernetes/41-csi-snapshot)). 아직 시험이라 잃어도 되니 통째로 지우고 다시 넣은 다음 사진도 다시 넣는다. 진짜 사진이 들어 있었다면 이렇게 지우면 안 된다. 그때의 이야기는 4절에 있다.

```bash
kubectl delete -f farm-photo.yaml
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl exec deployment/farm-photo -- sh -c 'echo "앞들 논, 4월 2일" > /photos/apdeul.txt'
```

그리고 개발자가 2.0을 내놓았다. 이미지를 `farm-api:2.0`으로 고쳐 넣는다.

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo --timeout=20s
kubectl get pods -l app=farm-photo
kubectl describe pod farm-photo-8447855767-8tpsv
```

```text
persistentvolumeclaim/photos unchanged
deployment.apps/farm-photo configured

Waiting for deployment "farm-photo" rollout to finish: 1 old replicas are pending termination...
error: timed out waiting for the condition

NAME                          READY   STATUS    RESTARTS   AGE
farm-photo-5474f65b7d-vz7rz   1/1     Running   0          25s
farm-photo-8447855767-8tpsv   0/1     Pending   0          20s

…
  Warning  FailedScheduling  20s   default-scheduler  0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 node(s) unavailable due to PersistentVolumeClaim with ReadWriteOncePod access mode already in-use by another pod. …
```

새 파드가 자리를 얻지 못한다. 디스크를 다른 파드가 쓰고 있다는데, 그 다른 파드가 바로 1.0이다. 기다리면 풀릴까.

![롤링 업데이트에서는 옛 파드가 디스크를 쥔 채 새 파드를 기다리고, Recreate에서는 옛 파드를 먼저 끝내 새 파드가 디스크를 이어받는 모습](/images/study-kubernetes/40-rollout-stuck-light.png)
![롤링 업데이트에서는 옛 파드가 디스크를 쥔 채 새 파드를 기다리고, Recreate에서는 옛 파드를 먼저 끝내 새 파드가 디스크를 이어받는 모습](/images/study-kubernetes/40-rollout-stuck-dark.png)

왼쪽이 지금 모습이다. 롤링 업데이트는 새 파드가 준비된 다음에 옛 파드를 끝낸다. 그런데 새 파드는 옛 파드가 끝나야 디스크를 받는다. 서로가 먼저 움직이기를 기다리니 며칠을 두어도 그대로다. [20장](/study/kubernetes/20-deployment)에서 본 `Recreate`가 여기에 쓰라고 있는 것이다. `replicas: 1` 아래에 두 줄을 더한다.

```yaml
  strategy:
    type: Recreate            # 옛 파드를 끝낸 다음에 새 파드를 띄운다
```

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl get pods -l app=farm-photo
kubectl exec deployment/farm-photo -- ls /photos
```

```text
…
deployment "farm-photo" successfully rolled out

NAME                          READY   STATUS      RESTARTS   AGE
farm-photo-5474f65b7d-vz7rz   0/1     Completed   0          26s
farm-photo-8447855767-8tpsv   1/1     Running     0          21s

apdeul.txt
```

옛 파드가 끝나며 디스크를 놓자, 기다리던 `8tpsv`가 곧바로 떴다. 사진도 이어졌다. 값으로 치른 것은 파드가 바뀌는 동안 답할 앱이 없는 몇 초다.

이 일은 RWOP에서만 생기지 않는다. 클라우드의 RWO 디스크는 노드 하나에만 붙으므로, 새 파드가 다른 노드로 가면 똑같이 걸린다. 이때는 스케줄러가 아니라 디스크를 노드에 붙이는 단계에서 막혀 `ContainerCreating`에 머문다. 이벤트의 이유는 `FailedAttachVolume`이고, 내용은 1.37부터 `Waiting for detach for volume …`, 그전에는 [`Multi-Attach error for volume …`](https://github.com/kubernetes/kubernetes/blob/v1.36.0/pkg/controller/volume/attachdetach/reconciler/reconciler.go)이다. 운 좋게 같은 노드에 뜬 날은 멀쩡히 넘어가서 더 헷갈린다. 디스크 하나를 쓰는 디플로이먼트라면 처음부터 `Recreate`로 적어 둔다.

여기서 farm-photo의 한계도 보인다. 디스크 하나에 묶인 앱은 파드를 여럿으로 늘려 나눠 받기 어렵다. 파드마다 자기 데이터를 가져도 되는 앱이면 스테이트풀셋으로 디스크를 하나씩 주고, 모두가 같은 파일을 봐야 하면 RWX가 되는 저장소를 찾는다. 사진처럼 통째로 올리고 통째로 받는 파일은 S3 같은 객체 저장소에 두면 디스크를 붙일 일부터 없어진다. 파일을 네트워크 너머의 주소로 올리고 받는 저장소다.

## 4. 지우면 디스크는

몇 달이 지나 소라가 쓰지 않는 PVC를 치운다고 하자. 목록에서 `photos`를 보고 시험하던 것이려니 하고 지우면 사진은 어떻게 될까. 답은 `kubectl get pv`의 `RECLAIM POLICY` 칸에 있다. PVC가 지워진 다음 디스크를 어떻게 할지를 정하는 값이다.

지금은 `Delete`다. PVC를 지우면 PV와 그 뒤의 디스크까지 함께 지워진다. 우리가 고른 것이 아니라 스토리지클래스의 `reclaimPolicy`를 물려받은 것이고, 클래스에 따로 적지 않으면 [기본이 `Delete`](https://kubernetes.io/docs/concepts/storage/storage-classes/#reclaim-policy)다. 쓰고 버리는 디스크라면 편하지만 민지의 사진에는 맞지 않는다. 사고가 나기 전에 이 디스크만 `Retain`으로 바꿔 둔다. PV의 이름은 자기 것을 넣는다.

```bash
kubectl patch pv pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6 -p '{"spec":{"persistentVolumeReclaimPolicy":"Retain"}}'
```

이제 PVC를 지워 본다. 그냥 지우면 명령이 끝나지 않고 멈춰 있으므로 기다리지 말라는 옵션을 붙였다.

```bash
kubectl delete pvc photos --wait=false
kubectl get pvc photos
kubectl exec deployment/farm-photo -- ls /photos
```

```text
persistentvolumeclaim "photos" deleted from farm namespace

NAME     STATUS        VOLUME                                     CAPACITY   …
photos   Terminating   pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6   1Gi        …

apdeul.txt
```

`deleted`라고 했지만 아직 있다. 쓰는 파드가 있는 동안에는 지우기를 [미뤄 두기](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#storage-object-in-use-protection) 때문이다. 달리는 앱의 발밑에서 디스크를 빼는 일은 막아 준다. 다만 미뤄 둔 것이지 취소한 것이 아니어서, 파드가 없어지는 순간 정말 지워진다. `kubectl delete pvc`가 한참 멈춰 있다면 `describe`의 `Used By:`에서 누가 쓰고 있는지 본다.

앱까지 지우고 어떻게 되는지 보자.

```bash
kubectl delete deployment farm-photo
kubectl wait --for=delete pvc/photos --timeout=1m
kubectl get pv pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6
```

```text
deployment.apps "farm-photo" deleted from farm namespace

persistentvolumeclaim/photos condition met

NAME                                       CAPACITY   …   RECLAIM POLICY   STATUS     CLAIM         …
pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6   1Gi        …   Retain           Released   farm/photos   …
```

PVC는 사라졌지만 PV는 `Released`라는 상태로 남았다. 주인은 떠났고 디스크는 그대로 있다는 뜻이다.

### 남은 디스크를 되살리기

그러면 `farm-photo.yaml`을 다시 넣으면 될 것 같다.

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl exec deployment/farm-photo -- ls /photos
kubectl get pv
```

```text
persistentvolumeclaim/photos created
deployment.apps/farm-photo created

…
deployment "farm-photo" successfully rolled out

NAME                                       CAPACITY   …   RECLAIM POLICY   STATUS     CLAIM         …
pvc-5c1b056f-aee6-4cb7-af75-4cec02508f86   1Gi        …   Delete           Bound      farm/photos   …
pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6   1Gi        …   Retain           Released   farm/photos   …
```

앱은 떴는데 `ls`의 답이 비었다. 옛 디스크를 두고 새 디스크를 하나 더 만든 것이다. 이름이 같은 `farm/photos`인데 왜 옛것과 묶이지 않을까. PV는 주인을 이름만이 아니라 고유 번호(uid)까지 적어 두는데, 새로 낸 신청서는 이름만 같고 번호가 다르다. 앞사람의 자료가 든 디스크를 이름이 같다는 까닭만으로 내주지 않는 것이다.

주인이 맞다는 것은 사람이 안다. 빈 디스크를 받은 앱과 PVC를 먼저 치우고, 옛 PV에서 주인을 적은 칸인 `claimRef`의 번호만 지운다.

```bash
kubectl delete -f farm-photo.yaml
kubectl patch pv pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6 --type=json -p '[{"op":"remove","path":"/spec/claimRef/uid"}]'
kubectl get pv pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6
```

```text
persistentvolumeclaim "photos" deleted from farm namespace
deployment.apps "farm-photo" deleted from farm namespace

persistentvolume/pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6 patched

NAME                                       CAPACITY   …   RECLAIM POLICY   STATUS      CLAIM         …
pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6   1Gi        …   Retain           Available   farm/photos   …
```

`Available`은 묶일 수 있는 빈 디스크라는 뜻이다. `claimRef`를 통째로 지워도 이 상태가 되지만, 그러면 아무 신청서나 먼저 온 쪽이 가져갈 수 있다. 번호만 지우면 `farm/photos`라는 이름이 남아 [자리를 맡아 둔 셈](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#reserving-a-persistentvolume)이 된다.

이제 같은 파일을 넣으면 되는데, 이번에는 PVC부터 묶고 파드는 그다음에 띄운다. 둘을 함께 넣으면 묶이기 직전의 짧은 틈에 스케줄러가 디스크가 없는 노드를 고를 때가 있다. 아홉 번 해 보니 한 번 그랬고, 파드는 `MountVolume.NodeAffinity check failed`라는 이벤트를 남긴 채 뜨지 못했다. 이미 그렇게 됐다면 파드를 지워 자리를 다시 고르게 한다. 파드 없이도 묶이는 것은 디스크가 이미 있어서 기다릴 까닭이 없기 때문이다.

```bash
# farm-photo.yaml의 replicas를 0으로 고치고
kubectl apply -f farm-photo.yaml
kubectl wait --for=jsonpath='{.status.phase}'=Bound pvc/photos --timeout=1m
kubectl get pvc
# replicas를 1로 되돌리고
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl exec deployment/farm-photo -- ls /photos
```

```text
…
persistentvolumeclaim/photos condition met

NAME     STATUS   VOLUME                                     CAPACITY   ACCESS MODES   …
photos   Bound    pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6   1Gi        RWOP           …

…
deployment "farm-photo" successfully rolled out

apdeul.txt
```

옛 디스크와 다시 묶였고 사진이 돌아왔다. 신청서에는 손댄 곳이 없다. 지금까지 PV가 지나온 길을 그리면 갈림길은 처음 한 곳뿐이다.

![PVC를 지울 때 Delete면 디스크까지 사라지고, Retain이면 Released로 남아 사람이 고친 뒤 다시 묶이는 PV의 상태 변화](/images/study-kubernetes/40-pv-states-light.png)
![PVC를 지울 때 Delete면 디스크까지 사라지고, Retain이면 Released로 남아 사람이 고친 뒤 다시 묶이는 PV의 상태 변화](/images/study-kubernetes/40-pv-states-dark.png)

아래쪽 길로는 되돌아올 수 있고 위쪽 길로는 돌아올 수 없다. PVC를 지우는 일은 직접 지울 때만 생기지 않는다. 네임스페이스를 지우면 그 안의 PVC도 모두 지워진다. 잃으면 안 되는 데이터가 있다면 PV를 하나씩 고치기보다 `reclaimPolicy: Retain`으로 적은 클래스를 따로 두고 그 클래스로 신청한다. 클래스는 앞으로 만들 PV에만 값을 물려주므로, 이미 만들어 둔 것은 방금처럼 `patch`로 고친다.

::: warning 이름이 비슷한 두 Retain
23장의 `persistentVolumeClaimRetentionPolicy`에도 `Retain`이 있었다. 그쪽은 스테이트풀셋을 줄이거나 지울 때 PVC를 남길지를 정하고, 여기의 `persistentVolumeReclaimPolicy`는 PVC가 지워진 다음 디스크를 남길지를 정한다. farm-db의 PVC가 남아 있다고 안심했다가 그 PVC를 손으로 지우면, 뒤의 것이 `Delete`인 한 데이터도 함께 사라진다.
:::

`Retain`에는 치울 일이 따라온다. 아무도 쓰지 않는 디스크도 지울 때까지 자리를 차지하고, 클라우드라면 값이 나간다. PV만 지우면 오브젝트가 없어질 뿐 [디스크는 남는다](https://kubernetes.io/docs/concepts/storage/persistent-volumes/#retain). 정말 버릴 때는 `Delete`로 되돌려 놓고 지워야 디스크까지 치워진다.

```bash
kubectl patch pv pvc-f26cd41d-1e26-4588-b838-7671cf6cd6d6 -p '{"spec":{"persistentVolumeReclaimPolicy":"Delete"}}'
kubectl delete -f farm-photo.yaml
```

그리고 `Retain`은 백업이 아니다. 실수로 PVC를 지운 것은 막아 주지만, 디스크가 고장 나거나 앱이 파일을 잘못 덮어쓴 것은 되돌려 주지 못한다. 어느 순간의 디스크를 따로 찍어 두는 법은 41장에서 본다.

## 5. 묶이지 않을 때

파드가 `Pending`이나 `ContainerCreating`에서 움직이지 않고 이벤트에 디스크 이야기가 보이면, 파드가 아니라 PVC부터 본다. 클래스 이름을 `fast-ssd`로 잘못 적은 신청서 `photos-fast`와 그것을 쓰는 파드 `use-photos`를 하나씩 만들어 보았다.

```bash
kubectl describe pod use-photos
kubectl get pvc
kubectl describe pvc photos-fast
```

```text
…
  Warning  FailedScheduling  12s   default-scheduler  0/3 nodes are available: pod has unbound immediate PersistentVolumeClaims. not found

NAME          STATUS    VOLUME   CAPACITY   ACCESS MODES   STORAGECLASS   …   AGE
photos-fast   Pending                                      fast-ssd       …   12s

…
  Warning  ProvisioningFailed  9s (x2 over 13s)  persistentvolume-controller  storageclass.storage.k8s.io "fast-ssd" not found
```

파드 쪽에는 묶이지 않은 PVC가 있다는 말뿐이고, 왜 묶이지 않았는지는 PVC의 이벤트에 있다. PVC가 `Pending`일 때 나오는 이벤트는 넷 가운데 하나일 때가 많다.

- `waiting for first consumer to be created before binding`: 정상이다. 이 PVC를 쓰는 파드가 아직 없다. 파드가 있는데도 이 상태라면 파드에 `nodeName`을 직접 적었는지 본다. [스케줄러를 건너뛰면](https://kubernetes.io/docs/concepts/storage/storage-classes/#volume-binding-mode) 노드를 골라 적어 줄 이가 없다.
- `storageclass.storage.k8s.io "…" not found`: 그런 클래스가 없다. `kubectl get storageclass`에 나온 이름과 견준다.
- `no persistent volumes available for this claim and no storage class is set`: 맡아 줄 클래스가 없고 조건에 맞는 PV도 없다. `storageClassName: ""`로 적었거나, 클러스터에 기본 클래스가 없다([52장](/study/kubernetes/52-managed-kubernetes)).
- `failed to provision volume with StorageClass …`: 클래스는 찾았는데 만들다 실패했다. 뒤에 까닭이 붙는다. 3절의 RWX처럼 그 저장소가 못 하는 방식이거나, 클라우드라면 디스크를 만들 권한이 없을 때다.

PVC가 `Bound`인데도 파드가 뜨지 못한다면 디스크가 있는 자리나 쓰는 파드가 문제다. 이때는 파드의 이벤트에 답이 있다.

- `persistentvolumeclaim "…" not found`: `claimName`이 틀렸거나 PVC가 다른 네임스페이스에 있다.
- `node(s) didn't match PersistentVolume's node affinity`: 디스크가 묶인 노드로 파드가 갈 수 없다. 노드가 꺼졌는지, `nodeSelector`가 다른 노드를 가리키는지 본다.
- `… already in-use by another pod`, `FailedAttachVolume`: 다른 파드나 다른 노드가 디스크를 쥐고 있다. 3절의 일이다.

잘못 적은 PVC는 고쳐 넣을 수 없으니 지우고 다시 만든다. 이때 그것을 쓰는 파드가 있으면 `Terminating`에 걸리므로 파드부터 치운다.

디스크가 붙었는데 앱이 `Permission denied`로 죽는 일도 있다. `local-path`는 누구나 쓸 수 있는 폴더를 주지만, 클라우드의 디스크는 대개 root만 쓸 수 있는 빈 파일 시스템으로 온다. 10001번으로 도는 앱은 여기에 쓰지 못한다. 파드의 `spec.securityContext.fsGroup`에 그룹 번호를 적으면 디스크를 붙일 때 [그 그룹이 쓸 수 있게](https://kubernetes.io/docs/tasks/configure-pod-container/security-context/#set-the-security-context-for-a-pod) 바꿔 준다.

::: tip 핵심 정리
- PVC에는 크기와 쓰는 방식만 적고 파드는 PVC의 이름만 가리킨다. 실제 디스크는 PV가 나타내며, 스토리지클래스의 프로비저너가 만들어 준다.
- `WaitForFirstConsumer`에서는 파드의 노드를 먼저 고르고 그 노드에 맞는 디스크를 만든다. 파드가 없을 때의 `Pending`은 정상이다.
- RWO는 노드 하나, RWOP는 파드 하나다. 디스크 하나를 쥔 디플로이먼트는 새 파드와 옛 파드가 서로를 기다려 멈추므로 `Recreate`로 둔다.
- 저절로 만들어진 PV는 기본이 `Delete`라 PVC를 지우면 데이터도 지워진다. 잃으면 안 되는 것은 `Retain`으로 두고, 되살릴 때는 `claimRef`의 `uid`를 지운다.
- 묶이지 않으면 `kubectl describe pvc`의 이벤트부터 읽는다. `Bound`인데 뜨지 않으면 파드의 이벤트를 읽는다.
:::

## 문제로 확인하기

::: quiz 확인
클라우드의 클러스터에서 보고서 앱에 새 판을 올렸는데 20분째 끝나지 않는다. 디스크는 `ReadWriteOnce`이고 복제본은 하나다. 무엇을 고쳐야 다음 배포부터 이런 일이 없는가?

```text
NAME                      READY   STATUS              …   NODE
report-6f7c9d4b8b-2mzqv   1/1     Running             …   node-1
report-86d5f4c7b9-k8w2x   0/1     ContainerCreating   …   node-2

Warning  FailedAttachVolume  …  Waiting for detach for volume "pvc-…" Volume is already used by pod(s) report-6f7c9d4b8b-2mzqv
```

1. PVC의 크기를 늘려 두 파드가 함께 쓸 자리를 만든다
2. 매니페스트의 `accessModes`를 `ReadWriteMany`로 고쳐 넣는다
3. 걸린 새 파드를 지워 다시 뜨게 한다
4. 디플로이먼트의 `strategy`를 `Recreate`로 바꾼다

답: 4

디스크는 node-1에 붙어 있고 새 파드는 node-2에 떴다. RWO 디스크는 노드 하나에만 붙으니 옛 파드가 끝나야 넘어오는데, 롤링 업데이트는 새 파드가 준비되기 전에는 옛 파드를 끝내지 않는다. 옛 파드부터 끝내게 하면 디스크가 풀려나 새 파드에 붙는다.

`accessModes`는 만든 뒤에 고칠 수 없고, 새로 만들어도 그 디스크가 RWX를 할 수 있어야 한다. 새 파드를 지우면 마침 node-1에 떠서 넘어갈 때도 있지만, 다음 배포에서 또 걸린다.
:::

::: quiz 확인
클러스터의 PV가 이렇다. 누군가 `kubectl delete namespace farm`을 쳤고 네임스페이스가 모두 지워졌다. 데이터가 남아 있는 디스크는 몇 개인가?

```text
NAME       CAPACITY   RECLAIM POLICY   STATUS   CLAIM
pvc-1f3a   1Gi        Retain           Bound    farm/photos
pvc-52c8   1Gi        Delete           Bound    farm/data-farm-db-0
pvc-9b07   5Gi        Retain           Bound    farm/reports
pvc-c4de   2Gi        Delete           Bound    stats/cache
```

답: 3 | 3개 | 셋 | 세 개

네임스페이스를 지우면 그 안의 PVC 셋이 모두 지워진다. 그 가운데 `Delete`인 `data-farm-db-0`은 디스크까지 사라지고, `Retain`인 `photos`와 `reports`는 `Released`로 남는다. `stats/cache`는 다른 네임스페이스의 것이라 아무 일도 없다.

하필 데이터베이스의 디스크가 사라졌다. 기본값을 그대로 두면 생기는 일이다. 둘이라고 답했다면 `stats/cache`를 빠뜨린 것이다.
:::

::: quiz 확인
새 클러스터에 앱을 옮겨 넣었더니 파드가 뜨지 않는다. 무엇을 해야 하는가?

```text
NAME                     READY   STATUS    RESTARTS   AGE
album-5d8f7b9c6d-4hx2m   0/1     Pending   0          6m

NAME     STATUS    VOLUME   CAPACITY   ACCESS MODES   STORAGECLASS   AGE
photos   Pending                                      gp3            6m

NAME                 PROVISIONER             …   VOLUMEBINDINGMODE      …
standard (default)   rancher.io/local-path   …   WaitForFirstConsumer   …
```

1. 파드가 들어갈 자리가 모자라니 노드를 하나 늘린다
2. PVC를 지우고 `storageClassName`을 이 클러스터에 있는 것으로 고쳐 다시 넣는다
3. 파드를 지워 디플로이먼트가 새로 만들게 한다
4. `WaitForFirstConsumer`라 정상이니 더 기다린다

답: 2

PVC가 찾는 클래스는 `gp3`인데 이 클러스터에는 `standard`뿐이다. 옛 클러스터에서 쓰던 이름이 따라온 것이다. 클래스 이름은 고쳐 넣을 수 없으므로 PVC를 지우고 다시 만든다. `storageClassName` 줄을 빼면 기본 클래스가 맡는다.

`WaitForFirstConsumer`는 `standard`에 적힌 값이고 이 PVC와는 상관이 없다. 그 까닭으로 기다리는 것이라면 파드가 생긴 순간 풀렸어야 한다. PVC가 묶이지 않는 한 노드를 늘리거나 파드를 새로 만들어도 같은 자리에서 걸린다.
:::

## 다음 챕터

[CSI와 스냅샷](/study/kubernetes/41-csi-snapshot)에서는 프로비저너 자리에 저장소 회사의 드라이버를 끼운다. 디스크를 늘리고, 어느 순간의 모습을 찍어 두었다가 되살려 본다.
