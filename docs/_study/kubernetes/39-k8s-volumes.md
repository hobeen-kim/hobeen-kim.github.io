---
title: "볼륨"
description: "컨테이너가 다시 뜨면 안에 적은 파일이 사라진다. 파드에 딸린 emptyDir, 노드의 폴더를 붙이는 hostPath, 설정과 이미지를 파일로 붙이는 볼륨을 돌려 보며 무엇이 언제까지 남는지 가른다."
date: 2026-12-24
tags: [쿠버네티스, 볼륨, emptyDir, hostPath, 이미지 볼륨]
prev: /study/kubernetes/38-network-policy
next: /study/kubernetes/40-pv-pvc
---

# 볼륨

## 면접 질문

::: details Q1. (기본) 컨테이너가 다시 뜰 때와 파드가 새로 뜰 때, 앱이 적은 파일은 각각 어떻게 되는가?
컨테이너가 죽으면 kubelet은 멈춘 것을 다시 켜지 않고 이미지에서 새로 만든다. 그래서 컨테이너 안에 적은 파일은 사라지고, `emptyDir`처럼 파드에 딸린 볼륨에 적은 파일은 남는다. 파드가 새로 만들어지면 `emptyDir`도 빈 폴더로 새로 시작한다. 배포를 하거나 노드를 비울 때마다 파드가 새로 만들어지므로, 계속 남아야 하는 데이터는 파드와 노드 밖의 디스크에 두어야 한다.
:::

::: details Q2. (기본) `emptyDir`은 언제 쓰는가?
잃어도 다시 만들 수 있는 파일과, 한 파드의 컨테이너끼리 주고받는 파일에 쓴다. 작게 줄인 사진을 담아 두는 캐시나 압축을 푸는 자리가 그렇다. 노드의 디스크를 쓰므로 `sizeLimit`으로 한도를 적어 두고, 디스크에 남으면 안 되는 것은 `medium: Memory`로 메모리에 둔다. 데이터베이스나 손님이 올린 원본에는 쓰지 않는다.
:::

::: details Q3. (기본) 보통 앱이 `hostPath`를 쓰지 않는 까닭은 무엇인가?
첫째, 파드가 다른 노드로 가면 그 노드의 폴더를 보게 되어 데이터가 이어지지 않는다. 둘째, 노드의 폴더에는 kubelet의 설정과 다른 파드의 파일이 함께 있어서, 앱이 뚫렸을 때 피해가 노드 전체로 번진다. 읽기 전용으로 붙여도 읽히는 것은 막지 못한다. 그래서 로그를 모으거나 디스크를 붙여 주는, 노드를 돌보는 프로그램만 쓰게 하고 나머지는 네임스페이스에 정책을 걸어 막는다.
:::

::: details Q4. (심화) `emptyDir`의 `sizeLimit`을 넘기면 어떻게 되는가?
디스크에 둔 것과 메모리에 둔 것이 다르다. 디스크에서는 쓰기가 막히지 않는다. kubelet이 1분마다 크기를 재다가 한도를 넘은 것을 보면 파드를 통째로 쫓아낸다. 메모리에 둔 것은 `sizeLimit`이 그대로 파일 시스템의 크기가 되어, 넘기는 순간 `No space left on device`가 나고 파드는 산다. 대신 거기에 적은 만큼은 컨테이너가 쓴 메모리로 센다.
:::

::: details Q5. (심화) 이미지 볼륨은 어떤 때 컨피그맵보다 나은가?
앱과 따로 바뀌면서 컨피그맵에 담기에는 큰 파일을 붙일 때다. 컨피그맵은 1MiB까지만 담지만, 이미지 볼륨은 이미지에 든 파일을 읽기 전용 폴더로 붙이므로 크기 걱정이 적고 태그로 판을 관리할 수 있다. 1.36에서 정식이 됐다. 내용을 바꾸려면 새 태그로 굽고 파드를 새로 띄워야 하니, 자주 고치는 설정에는 컨피그맵이 맞다.
:::

::: info 학습 목표
- 컨테이너가 다시 뜰 때와 파드가 새로 뜰 때 어떤 파일이 남는지 설명할 수 있다.
- `emptyDir`에 한도를 적고, 한도를 넘긴 파드가 쫓겨난 까닭을 이벤트에서 찾을 수 있다.
- 보통 앱이 `hostPath`를 쓰면 안 되는 까닭 두 가지를 설명할 수 있다.
- 둘 파일의 성격을 보고 알맞은 볼륨을 고를 수 있다.
:::

밭의 모습을 사진으로도 남기고 싶다고 민지가 부탁해 왔다. 개발자는 사진을 받아 보관하는 앱 farm-photo를 만들기 시작했고, 시험판을 클러스터에 올려 사진 몇 장을 넣어 둔 채 퇴근했다. 아침에 보니 사진이 한 장도 없다. 파드의 이름도 주소도 어제 그대로이고, 달라진 것은 `RESTARTS`가 0에서 1이 된 것뿐이다.

[8장](/study/kubernetes/08-volumes)에서는 볼륨을 붙여 이런 일을 막았다. 쿠버네티스에도 볼륨이 있는데, 종류가 여럿이고 종류마다 파일이 남아 있는 기간이 다르다. 사진을 어디에 맡겨야 할지 하나씩 시험해 본다.

## 1. 컨테이너가 다시 뜨면 사라진다

먼저 아침의 일을 되풀이한다. 사진을 받는 기능은 아직 만드는 중이니 farm-api의 이미지를 대신 띄우고, 사진 대신 한 줄짜리 글을 손으로 넣는다.

```yaml
# farm-photo.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-photo
spec:
  replicas: 1
  selector:
    matchLabels:
      app: farm-photo
  template:
    metadata:
      labels:
        app: farm-photo
    spec:
      containers:
        - name: photo
          image: farm-api:1.0
```

앞들 논의 사진을 한 장 넣고, [13장](/study/kubernetes/13-cluster-components)에서 쓴 `/crash`로 앱을 죽인다.

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl exec deployment/farm-photo -- sh -c 'mkdir /tmp/photos; echo "앞들 논, 4월 2일" > /tmp/photos/apdeul.txt; ls /tmp/photos'
kubectl exec deployment/farm-photo -- wget -qO- http://127.0.0.1:8080/crash
kubectl get pods -l app=farm-photo -o wide
kubectl exec deployment/farm-photo -- ls /tmp/photos
```

```text
…
apdeul.txt

command terminated with exit code 137

NAME                          READY   STATUS    RESTARTS     AGE   IP             NODE             …
farm-photo-7f4676c9f9-r5hdt   1/1     Running   1 (4s ago)   5s    10.244.2.198   saessak-worker   …

ls: /tmp/photos: No such file or directory
…
```

앱은 곧바로 다시 떴는데 사진은 폴더째 없다. 8장을 떠올리면 이상한 일이다. 도커에서는 컨테이너를 멈췄다 켜도 안에 적은 파일이 남았고, `docker rm`으로 지워야 사라졌다. 노드에 들어가 이 파드의 컨테이너를 늘어놓으면 까닭이 보인다. 노드의 이름은 자기 화면에 나온 것을 넣는다.

```bash
docker exec saessak-worker crictl ps -a --name photo
```

```text
CONTAINER       …   CREATED         STATE     NAME    ATTEMPT   …   POD
e80fe4c635f04   …   4 seconds ago   Running   photo   1         …   farm-photo-7f4676c9f9-r5hdt
ca566952f0e59   …   4 seconds ago   Exited    photo   0         …   farm-photo-7f4676c9f9-r5hdt
```

컨테이너가 둘이다. 죽은 것은 `Exited`로 남아 있고, 지금 도는 것은 번호부터 다르다. kubelet은 멈춘 컨테이너를 다시 켜지 않는다. 같은 이미지에서 새로 하나 만들어, [깨끗한 상태로 다시 시작한다](https://kubernetes.io/docs/concepts/storage/volumes/#why-volumes-are-important). 죽을 때 무엇이 망가져 있었는지 모르니 처음부터 하는 편이 안전하기 때문이다. 앱이 적은 파일은 컨테이너마다 따로 있는 쓰기 계층에 쌓이므로([4장](/study/kubernetes/04-image-layers)), 옛 컨테이너와 함께 버려졌다.

그러니 `RESTARTS`가 하나 오를 때마다 컨테이너 안에 적은 것은 모두 사라진다고 보면 된다. 남겨야 할 파일은 컨테이너 밖에 두어야 한다.

## 2. 파드에 딸린 빈 폴더

컨테이너 밖이라면 어디일까. 가장 가까운 곳은 파드다. 컨테이너가 바뀌어도 파드는 그대로였으니, 폴더의 주인을 파드로 하면 된다. 이렇게 파드가 가지고 있다가 컨테이너에 붙여 주는 폴더를 **볼륨**(volume)이라고 한다. 8장의 볼륨은 도커가 이름을 붙여 돌보는 디스크 한 자리였지만, 쿠버네티스에서는 붙일 수 있는 것을 모두 볼륨이라고 부른다. 빈 폴더도, 노드의 폴더도, 컨피그맵도 볼륨이다.

그 가운데 `emptyDir`은 [17장](/study/kubernetes/17-pod)에서 두 컨테이너가 파일을 주고받을 때 썼다. 컨테이너가 하나뿐이어도 쓸모가 있다. `farm-photo.yaml`의 끝에 이어 적는다.

```yaml
          volumeMounts:
            - name: photos
              mountPath: /photos        # 컨테이너에서는 이 자리로 보인다
      volumes:
        - name: photos
          emptyDir: {}                  # 파드에 딸린 빈 폴더
```

이번에는 `/photos`에 사진을 넣고 다시 앱을 죽인다.

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl exec deployment/farm-photo -- sh -c 'echo "앞들 논, 4월 2일" > /photos/apdeul.txt'
kubectl exec deployment/farm-photo -- wget -qO- http://127.0.0.1:8080/crash
kubectl get pods -l app=farm-photo -o wide
kubectl exec deployment/farm-photo -- ls /photos
```

```text
…
NAME                          READY   STATUS    RESTARTS     AGE   IP            NODE              …
farm-photo-56df588459-slj55   1/1     Running   1 (4s ago)   5s    10.244.1.21   saessak-worker2   …

apdeul.txt
```

컨테이너가 새로 만들어졌는데 사진이 남았다. 이 폴더가 정말 어디에 있는지도 찾아보자.

```bash
docker exec saessak-worker2 find /var/lib/kubelet/pods -name apdeul.txt
```

```text
/var/lib/kubelet/pods/511136f6-059c-45a5-8938-2a27d26d7154/volumes/kubernetes.io~empty-dir/photos/apdeul.txt
```

파드가 뜬 노드의 디스크에, 파드의 고유 번호를 이름으로 삼은 폴더가 있고 그 안에 사진이 들어 있다. 컨테이너가 몇 번을 바뀌든 kubelet은 새 컨테이너에 이 폴더를 다시 붙여 준다.

![첫 컨테이너의 쓰기 계층은 버려지고 새 컨테이너는 빈 쓰기 계층으로 시작하지만 emptyDir은 둘이 이어 쓰는 모습](/images/study-kubernetes/39-new-container-light.png)
![첫 컨테이너의 쓰기 계층은 버려지고 새 컨테이너는 빈 쓰기 계층으로 시작하지만 emptyDir은 둘이 이어 쓰는 모습](/images/study-kubernetes/39-new-container-dark.png)

그림에서 컨테이너를 감싼 바깥 상자가 파드다. 바깥 상자가 있는 동안은 아래의 폴더도 있다. 거꾸로 말하면 파드가 없어질 때 폴더도 없어진다. 파드를 지워 확인한다.

```bash
kubectl delete pod farm-photo-56df588459-slj55
kubectl rollout status deployment/farm-photo
kubectl get pods -l app=farm-photo -o wide
kubectl exec deployment/farm-photo -- ls /photos
```

```text
pod "farm-photo-56df588459-slj55" deleted from farm namespace

deployment "farm-photo" successfully rolled out

NAME                          READY   STATUS    RESTARTS   AGE   IP            NODE              …
farm-photo-56df588459-xmrzl   1/1     Running   0          1s    10.244.1.22   saessak-worker2   …
```

마지막 명령의 답이 비어 있다. 새 파드가 같은 노드에 떴는데도 사진은 없다. 노드에서 옛 파드의 폴더가 통째로 지워졌기 때문이다. 새 판을 배포할 때도, 노드를 비울 때도 파드는 새로 만들어진다. 사진의 원본을 여기에 두면 배포할 때마다 잃는다.

그렇다고 쓸모없는 폴더는 아니다. 잃어도 다시 만들 수 있는 파일에는 잘 맞는다. farm-photo도 목록 화면에 쓸 작은 사진은 원본에서 다시 줄이면 된다. 이런 캐시, 압축을 푸는 자리, 컨테이너끼리 주고받는 파일이 `emptyDir`의 일이다.

### 한도를 넘으면 파드가 쫓겨난다

이번에는 작게 줄인 사진을 담아 둘 자리로 써 본다. 캐시는 내버려 두면 끝없이 커지니 한도를 적는다. 앞에서 이어 적은 부분을 이렇게 바꾼다.

```yaml
          volumeMounts:
            - name: cache
              mountPath: /cache
      volumes:
        - name: cache
          emptyDir:
            sizeLimit: 10Mi             # 이만큼까지만
```

한도는 10MiB인데 20MiB를 적어 본다.

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl exec deployment/farm-photo -- dd if=/dev/zero of=/cache/big bs=1M count=20
kubectl exec deployment/farm-photo -- df -h /cache
```

```text
…
20+0 records in
20+0 records out
20971520 bytes (20.0MB) copied, 0.028218 seconds, 708.8MB/s

Filesystem                Size      Used Available Use% Mounted on
/dev/vdb1                39.1G     11.8G     25.3G  32% /cache
```

아무 일 없이 적혔다. `df`가 보여 주는 크기도 10MiB가 아니라 노드의 디스크 전체다. 그러면 한도는 무엇을 하는 것일까. 파드의 준비 상태가 풀릴 때까지 기다렸다가 다시 본다.

```bash
kubectl wait --for=condition=Ready=false pod -l app=farm-photo --timeout=3m
kubectl get pods -l app=farm-photo
kubectl get events --field-selector reason=Evicted
```

```text
pod/farm-photo-7d6f8cd78d-h9tbr condition met

NAME                          READY   STATUS              RESTARTS   AGE
farm-photo-7d6f8cd78d-2rlgh   0/1     ContainerCreating   0          0s
farm-photo-7d6f8cd78d-h9tbr   0/1     Completed           0          35s

LAST SEEN   TYPE      REASON    OBJECT                            MESSAGE
0s          Warning   Evicted   pod/farm-photo-7d6f8cd78d-h9tbr   Usage of EmptyDir volume "cache" exceeds the limit "10Mi".
```

파드가 통째로 쫓겨나고 그 자리에 새 파드가 뜨는 중이다. [28장](/study/kubernetes/28-priority-eviction)에서 본 축출이다. 거기서도 보았듯 `STATUS`의 `Completed`는 일을 마쳤다는 뜻이 아니고, 까닭은 이벤트의 `Evicted`에 있다.

쫓겨나기까지 걸리는 시간은 그때그때 다르다. 일곱 번 재 보니 빠르면 32초, 늦으면 76초였다. kubelet이 볼륨의 크기를 [1분마다 재기](https://kubernetes.io/docs/reference/config-api/kubelet-config.v1beta1/) 때문에, 적은 순간이 언제였느냐에 따라 들키는 때가 다르다. 그러니 `sizeLimit`은 넘지 못하게 세운 벽이 아니라 넘으면 울리는 경보에 가깝다. 새로 뜬 파드도 같은 앱이라 캐시를 또 쌓고 또 쫓겨난다. 오래된 파일을 지우는 일은 앱이 맡아야 한다.

그래도 한도는 적어 두는 편이 낫다. 적지 않으면 노드의 디스크가 바닥날 때까지 쌓인다. 그때는 잘못이 없는 다른 파드까지 함께 쫓겨난다.

### 메모리에 두면 그 자리에서 막힌다

디스크 대신 메모리에 둘 수도 있다. 8장의 tmpfs가 쿠버네티스에서는 `emptyDir`의 한 갈래다.

```yaml
          emptyDir:
            medium: Memory
            sizeLimit: 16Mi
```

같은 20MiB를 적으면 이번에는 결과가 다르다.

```text
dd: error writing '/cache/big': No space left on device
…

Filesystem                Size      Used Available Use% Mounted on
tmpfs                    16.0M     16.0M         0 100% /cache
```

`sizeLimit`이 곧 파일 시스템의 크기가 되어, 16MiB에서 쓰기가 막혔다. 파드는 쫓겨나지 않는다. 대신 여기에 적은 것은 [컨테이너가 쓴 메모리로 센다](https://kubernetes.io/docs/reference/storage/volume-types/#emptydir). 적기 전에 11MB이던 메모리가 28MB가 되어 있었다. 25장에서 정한 메모리 한도에는 이 몫까지 넣어 잡아야 한다. 디스크에 남으면 안 되는 값이나 아주 자주 읽고 쓰는 작은 파일에 쓴다.

## 3. 노드의 폴더를 쓰지 않는 까닭

`emptyDir`은 파드와 함께 사라지지만 노드의 디스크는 그대로 있다. 그렇다면 아예 노드의 폴더에 적어 두면 어떨까. 파드가 새로 떠도 폴더는 남을 것이다. 파드가 뜬 노드의 폴더를 그대로 붙이는 볼륨이 `hostPath`다. [22장](/study/kubernetes/22-daemonset)의 `log-agent`가 노드의 로그를 읽을 때 썼다. 볼륨을 이렇게 바꿔 넣는다.

```yaml
          volumeMounts:
            - name: photos
              mountPath: /photos
      volumes:
        - name: photos
          hostPath:
            path: /srv                  # 노드의 이 폴더를
            type: Directory             # 이미 있을 때만 붙인다
```

`type`을 적지 않으면 아무것도 확인하지 않는다. `Directory`로 적어 두면 폴더가 없는 노드에서는 파드가 `ContainerCreating`에 머물고 `hostPath type check failed`라는 이벤트가 남아, 경로를 잘못 적은 것을 알아챌 수 있다. 사진을 넣어 본다.

```bash
kubectl apply -f farm-photo.yaml
kubectl rollout status deployment/farm-photo
kubectl exec deployment/farm-photo -- sh -c 'echo "앞들 논, 4월 2일" > /photos/apdeul.txt'
kubectl exec deployment/farm-photo -- ls -ld /photos
```

```text
…
sh: line 0: can't create /photos/apdeul.txt: Permission denied
command terminated with exit code 1

drwxr-xr-x    2 root     root          4096 Aug  3 00:00 /photos
```

첫걸음부터 막혔다. 노드의 폴더는 대개 root의 것이고, farm-api의 이미지는 6장에서 정한 대로 root가 아닌 10001번으로 돈다. 2절의 `emptyDir`도 노드에 있는 폴더였지만, 그것은 kubelet이 [누구나 쓸 수 있게](https://github.com/kubernetes/kubernetes/blob/v1.37.0/pkg/volume/emptydir/empty_dir.go) 만들어 준 것이라 막히지 않았다. 컨테이너를 root로 돌리거나 노드마다 들어가 권한을 고치면 쓸 수는 있다. 하지만 그렇게까지 해도 두 가지 문제가 남는다.

하나는 파드가 옮겨 다닌다는 것이다. 스케줄러는 그 폴더에 무엇이 들어 있는지 모른다. 새 파드를 다른 노드에 띄우면 같은 `/srv`라도 다른 서버의 폴더다.

![saessak-worker의 폴더에 사진을 적은 파드가 지워지고, saessak-worker2에 뜬 새 파드는 빈 폴더를 보는 모습](/images/study-kubernetes/39-host-path-light.png)
![saessak-worker의 폴더에 사진을 적은 파드가 지워지고, saessak-worker2에 뜬 새 파드는 빈 폴더를 보는 모습](/images/study-kubernetes/39-host-path-dark.png)

사진은 왼쪽 노드에 멀쩡히 있지만 오른쪽의 새 파드에게는 없는 것과 같다. 어떤 날은 보이고 어떤 날은 안 보이니, 아주 사라진 것보다 까닭을 찾기가 더 어렵다.

다른 하나는 안전이다. 노드의 디스크에는 사진만 있는 것이 아니다. kubelet이 API 서버에 자기를 밝힐 때 쓰는 인증서도 있고, 2절에서 보았듯 다른 파드의 볼륨도 모두 한 폴더 아래에 모여 있다. 앱이 뚫렸을 때 피해가 컨테이너 안에서 끝나려면 이런 것이 보이지 않아야 한다. `hostPath`는 그 벽에 문을 내는 일이다. 읽기 전용으로 붙여도 쓰지 못할 뿐 읽는 것은 막지 못한다. 공식 문서도 [되도록 쓰지 말라](https://kubernetes.io/docs/reference/storage/volume-types/#hostpath)고 적어 두었다.

그래서 앱을 두는 네임스페이스에서는 아예 막아 둔다. 네임스페이스에 라벨 하나를 붙이면 되는데, 붙이기 전에 걸리는 파드가 있는지부터 물어볼 수 있다.

```bash
kubectl label --dry-run=server --overwrite namespace farm pod-security.kubernetes.io/enforce=baseline
```

```text
Warning: existing pods in namespace "farm" violate the new PodSecurity enforce level "baseline:latest"
Warning: farm-photo-78dd876657-ggxzr: hostPath volumes
namespace/farm labeled (server dry run)
```

`--dry-run=server`라 정말 붙은 것은 아니다. 이 라벨이 무엇을 더 막는지는 [45장](/study/kubernetes/45-pod-security)에서 본다. 막아도 되는 까닭은, `hostPath`가 필요한 것이 노드를 돌보는 프로그램뿐이기 때문이다. 로그를 모으는 데몬셋이나 디스크를 붙여 주는 드라이버([41장](/study/kubernetes/41-csi-snapshot))는 노드를 들여다보는 것이 일이라 따로 네임스페이스를 두고 허락한다.

## 4. 넣어 주는 파일도 볼륨이다

지금까지는 앱이 적는 파일이었다. 앱이 읽기만 하는 파일도 볼륨으로 넣는다. [21장](/study/kubernetes/21-configmap-secret)에서 nginx의 설정을 붙일 때 이미 해 보았다. 파드의 `volumes`에 `emptyDir` 대신 `configMap`을 적었더니, 키가 파일 이름이 되고 값이 내용이 된 폴더가 생겼다. 시크릿도 똑같이 붙인다. 다른 점은 시크릿을 붙인 폴더가 노드의 디스크가 아니라 [메모리에 놓인다](https://kubernetes.io/docs/reference/storage/volume-types/#secret)는 것이다. 이 파일들은 원본이 클러스터에 있으므로, 파드가 새로 떠도 다시 채워진다.

컨피그맵에는 1MiB라는 끝이 있었다. farm-photo의 화면에는 작물마다 언제 무엇을 할지 적은 안내서도 함께 보여 주기로 했는데, 그림까지 넣으면 수십 MB가 된다. 앱의 이미지에 넣자니 안내서의 글자 하나를 고칠 때마다 앱을 다시 구워야 한다. 이럴 때는 안내서만 담은 이미지를 따로 굽는다. `farm-guide` 폴더를 만들고 거기에 Dockerfile을 적는다.

```dockerfile
FROM scratch
COPY crops.txt /
```

`scratch`는 아무것도 들어 있지 않은 바탕이다. 프로그램도 셸도 없이 파일 하나만 든 이미지가 된다. 굽고, 12장에서처럼 노드에 넣는다.

```bash
printf '벼: 못자리는 4월 중순\n콩: 심는 때는 5월 하순\n' > farm-guide/crops.txt
docker build -t farm-guide:1.0 farm-guide
kind load docker-image farm-guide:1.0 --name saessak
```

띄울 프로그램이 없으니 이 이미지로는 컨테이너를 만들 수 없다. 대신 다른 컨테이너에 폴더로 붙인다.

```yaml
# guide.yaml
apiVersion: v1
kind: Pod
metadata:
  name: guide
spec:
  containers:
    - name: web
      image: nginx:1.29-alpine
      volumeMounts:
        - name: crops
          mountPath: /usr/share/nginx/html/guide
  volumes:
    - name: crops
      image:                            # 이미지에 든 파일을 폴더로
        reference: farm-guide:1.0
```

```bash
kubectl apply -f guide.yaml
kubectl wait --for=condition=Ready pod/guide --timeout=1m
kubectl exec guide -- wget -qO- http://127.0.0.1/guide/crops.txt
kubectl exec guide -- sh -c 'echo x > /usr/share/nginx/html/guide/crops.txt'
```

```text
pod/guide created

pod/guide condition met

벼: 못자리는 4월 중순
콩: 심는 때는 5월 하순

sh: can't create /usr/share/nginx/html/guide/crops.txt: Read-only file system
…
```

nginx의 이미지에는 없는 파일을 nginx가 내주고 있다. 이것을 [이미지 볼륨](https://kubernetes.io/docs/tasks/configure-pod-container/image-volumes/)이라고 한다. 1.36에서 정식이 된 기능이다. 늘 읽기 전용으로 붙고, 레지스트리에서 받아 오는 방법과 권한은 컨테이너의 이미지와 같다. 안내서를 고치면 `farm-guide:1.1`로 굽고 매니페스트의 태그를 바꾼다. 앱의 이미지는 그대로다.

컨피그맵처럼 떠 있는 파드의 파일이 저절로 바뀌지는 않는다. 파드가 뜰 때 한 번 정해지므로, 새 내용은 새 파드부터 보인다. 자주 고치는 짧은 설정은 컨피그맵에, 크고 가끔 바뀌는 자료는 이미지 볼륨에 두면 된다.

## 5. 노드보다 오래 사는 디스크

사진으로 돌아오자. 세 군데를 시험해 보았고, 저마다 파일을 잃는 때가 달랐다.

![파일이 남는 기간을 컨테이너 안, emptyDir, hostPath, 노드 밖의 디스크 순으로 견준 네 줄의 막대](/images/study-kubernetes/39-how-long-light.png)
![파일이 남는 기간을 컨테이너 안, emptyDir, hostPath, 노드 밖의 디스크 순으로 견준 네 줄의 막대](/images/study-kubernetes/39-how-long-dark.png)

아래로 갈수록 오래 남는다. 컨테이너 안에 적은 것은 컨테이너와, `emptyDir`은 파드와, `hostPath`는 노드와 운명을 같이한다. 민지의 사진은 이 셋 어디에도 둘 수 없다. 노드가 고장 나도 남아 있고 다른 노드의 파드에도 붙일 수 있는, 맨 아랫줄의 디스크가 있어야 한다.

그런 디스크는 회사마다 다르다. 사무실에 있다면 여러 서버가 네트워크로 함께 쓰는 파일 서버(NFS)일 것이고, 클라우드라면 서버에 붙였다 떼는 네트워크 디스크일 것이다. NFS라면 사실 지금 배운 것만으로도 붙일 수 있다. 모양만 보면 이렇다.

```yaml
      volumes:
        - name: photos
          nfs:
            server: nas.saessak.example   # 파일 서버의 주소
            path: /photos
```

파드가 어느 노드에 뜨든 같은 서버의 같은 폴더를 보니 앞의 문제는 풀린다. 대신 앱의 매니페스트에 저장소의 주소가 박혔다. 파일 서버를 바꾸면 그것을 쓰는 앱의 파일을 모두 찾아 고쳐야 하고, 이 매니페스트는 개발자의 노트북에서는 뜨지도 않는다. 클라우드 디스크라면 한술 더 떠서, 누군가 디스크를 먼저 만들고 그 번호까지 알려 주어야 한다.

앱을 만드는 사람이 알고 싶은 것은 주소가 아니다. "사진을 둘 1GiB짜리 디스크 하나"라고만 적으면 되었으면 좋겠다. 그렇게 적는 법이 다음 장에 있다. 거기까지 넣어, 무엇을 어디에 둘지 정리해 둔다.

| 둘 파일 | 볼륨 |
|---|---|
| 다시 만들 수 있는 캐시, 컨테이너끼리 나누는 파일 | `emptyDir` |
| 디스크에 남으면 안 되는 작은 파일 | `emptyDir`에 `medium: Memory` |
| 설정, 비밀번호, 인증서 | 컨피그맵, 시크릿 |
| 크고 가끔 바뀌는 읽기 전용 자료 | 이미지 볼륨 |
| 노드의 로그처럼 노드를 돌볼 때 볼 것 | `hostPath`, 읽기 전용 |
| 잃으면 안 되는 데이터 | PVC([40장](/study/kubernetes/40-pv-pvc)) |

표에서 고르는 물음은 하나다. 이 파일을 잃으면 다시 만들 수 있는가. 다시 만들 수 있으면 위쪽에서 고르고, 그럴 수 없으면 맨 아랫줄이다.

여기서 띄운 것은 치운다. `farm-photo.yaml`은 다음 장에서 이어 고치니 지우지 않는다.

```bash
kubectl delete deployment farm-photo
kubectl delete pod guide
```

::: tip 핵심 정리
- 컨테이너가 죽으면 kubelet은 새 컨테이너를 만든다. 컨테이너 안에 적은 파일은 `RESTARTS`가 오를 때마다 사라진다.
- `emptyDir`은 파드에 딸린 빈 폴더다. 컨테이너가 다시 떠도 남고, 파드가 새로 만들어지면 빈 채로 시작한다.
- 디스크에 둔 `emptyDir`의 `sizeLimit`은 쓰기를 막지 않는다. 넘긴 것을 kubelet이 뒤늦게 알아채 파드를 쫓아낸다. 메모리에 둔 것은 그 자리에서 막히고, 적은 만큼 컨테이너의 메모리로 센다.
- `hostPath`는 노드마다 다른 폴더를 보여 주고 노드의 비밀까지 드러낸다. 노드를 돌보는 프로그램만 쓴다.
- 컨피그맵, 시크릿, 이미지도 볼륨으로 붙인다. 잃으면 안 되는 데이터에는 노드 밖의 디스크가 필요하다.
:::

## 문제로 확인하기

::: quiz 확인
아래 파드의 앱은 뜰 때마다 `/tmp`와 `/cache`에 새 이름으로 파일을 하나씩 더 적고, 지우지는 않는다. 이미지의 `/tmp`는 비어 있다. 지금 앱이 볼 수 있는 파일은 두 폴더를 합쳐 몇 개인가?

```text
NAME                    READY   STATUS    RESTARTS   AGE
stamp-7c9d8b6f5-x2k4p   1/1     Running   3          12m
```

```yaml
          volumeMounts:
            - name: cache
              mountPath: /cache
      volumes:
        - name: cache
          emptyDir: {}
```

답: 5 | 5개 | 다섯 | 다섯 개

`RESTARTS`가 3이니 컨테이너는 처음 것까지 모두 네 번 떴다. `/cache`는 파드에 딸린 폴더라 네 번 적은 파일이 모두 남아 있다. `/tmp`는 컨테이너마다 새로 시작하므로 지금 도는 넷째 컨테이너가 적은 하나뿐이다.

여덟이라고 답했다면 `/tmp`도 이어진다고 본 것이고, 넷이라고 답했다면 `/tmp`의 하나를 빠뜨린 것이다.
:::

::: quiz 확인
보고서를 만드는 앱이 하루에 몇 번씩 새 파드로 바뀐다. 이벤트를 모아 보니 이렇다. 가장 먼저 할 일은 무엇인가?

```text
TYPE      REASON    OBJECT                        MESSAGE
Warning   Evicted   pod/report-6f7c9d4b8b-2mzqv   Usage of EmptyDir volume "work" exceeds the limit "500Mi".
Warning   Evicted   pod/report-6f7c9d4b8b-9xk7d   Usage of EmptyDir volume "work" exceeds the limit "500Mi".
```

1. 컨테이너의 메모리 한도를 500Mi보다 크게 올린다
2. 노드를 하나 더 늘려 파드가 갈 자리를 만든다
3. `work`에 무엇이 쌓이는지 보고, 다 쓴 파일을 앱이 지우게 한다
4. 볼륨을 `medium: Memory`로 바꿔 쫓겨나지 않게 한다

답: 3

`work`라는 `emptyDir`에 적은 양이 한도를 넘어 kubelet이 파드를 쫓아냈다. 새 파드도 같은 앱이라 같은 일을 되풀이한다. 쌓이는 파일을 앱이 치우게 하고, 정말 그만큼 필요한 것이라면 `sizeLimit`을 올린다.

메모리 한도는 디스크에 둔 `emptyDir`과 상관이 없다. 메모리로 옮기면 쫓겨나지는 않지만 쓰기가 막혀 보고서가 만들어지지 않고, 500MiB가 고스란히 메모리에서 나간다. 노드를 늘려도 한도는 파드마다 있으니 달라지지 않는다.
:::

::: quiz 확인
사진을 올리고 화면을 여러 번 새로 고치면 보였다 안 보였다 한다. 파드는 셋 다 멀쩡하고 `RESTARTS`는 0이다. 매니페스트에는 아래의 볼륨이 있다. 까닭은 무엇인가?

```text
NAME                     READY   STATUS    …   NODE
album-5d8f7b9c6d-4hx2m   1/1     Running   …   node-1
album-5d8f7b9c6d-8tq9z   1/1     Running   …   node-2
album-5d8f7b9c6d-v6wlp   1/1     Running   …   node-1
```

```yaml
      volumes:
        - name: photos
          hostPath:
            path: /data/album
```

1. 사진이 한 노드의 폴더에만 있어서, 다른 노드의 파드가 답하면 보이지 않는다
2. 컨테이너가 다시 뜰 때마다 폴더가 비워진다
3. 세 파드가 한 폴더를 함께 써서 서로의 사진을 지운다
4. `type`을 적지 않아 폴더가 읽기 전용으로 붙었다

답: 1

`hostPath`는 파드가 뜬 노드의 폴더를 붙인다. node-1의 두 파드는 같은 폴더를 보고 node-2의 파드는 다른 폴더를 본다. 서비스가 어느 파드를 고르느냐에 따라 사진이 있기도 하고 없기도 하다.

`RESTARTS`가 0이니 다시 뜬 컨테이너는 없고, 노드의 폴더는 다시 떠도 비워지지 않는다. `type`은 붙이기 전에 무엇을 확인할지 정할 뿐 쓰기와는 상관이 없다.
:::

## 다음 챕터

[PV와 PVC](/study/kubernetes/40-pv-pvc)에서는 저장소의 주소를 모르는 채로 디스크를 신청하고, 받은 디스크에 민지의 사진을 둔다.
