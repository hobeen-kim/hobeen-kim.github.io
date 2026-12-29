---
title: "etcd 백업과 되살리기"
description: "클러스터의 기억이 담긴 etcd를 열어 보고, 스냅샷을 떠서 따로 띄운 etcd에 되살린다. 되살린 뒤 번호가 뒤로 가서 컨트롤러가 소식을 놓치는 모습과 막는 방법, 스냅샷에 들어 있지 않은 것까지 확인한다."
date: 2026-12-24
tags: [쿠버네티스, etcd, 백업, 스냅샷, etcdutl]
prev: /study/kubernetes/49-upgrade-drain
next: /study/kubernetes/51-certificates-access
---

# etcd 백업과 되살리기

## 면접 질문

::: details Q1. (기본) 매니페스트가 모두 Git에 있는데도 etcd를 백업해야 하는가?
해야 한다. Git에 있는 것은 우리가 적어 넣은 것뿐이다. 어느 PVC가 어느 디스크를 쓰는지는 클러스터가 정해 etcd에만 적는다. 명령으로 넣은 시크릿과 급할 때 명령으로 고친 것도 파일에 없다. Git으로 새 클러스터를 세우면 앱은 뜨지만 빈 디스크를 받는다. 거꾸로 서비스 하나를 잘못 지운 정도라면 etcd를 되살릴 일이 아니라 Git의 파일을 다시 넣으면 된다.
:::

::: details Q2. (기본) etcd를 세 대로 두면 백업은 없어도 되는가?
아니다. 막아 주는 것이 다르다. 셋으로 두면 한 대가 고장 나도 나머지 둘이 과반이라 계속 돈다. 하지만 누가 네임스페이스를 지우면 그 일도 세 대에 똑같이 적힌다. 두 대가 한꺼번에 망가져 과반을 잃어도 스스로 돌아오지 못한다. 이 두 경우에 필요한 것이 스냅샷이다.
:::

::: details Q3. (기본) 스냅샷은 어떻게 뜨고, 제대로 떴는지는 어떻게 확인하는가?
도는 etcd에 `etcdctl snapshot save`를 치고, 나온 파일을 `etcdutl snapshot status`로 읽어 번호와 키의 수를 본다. 도는 etcd의 데이터 파일을 그냥 복사하면 적는 도중의 어긋난 모습이 담길 수 있어 쓰지 않는다. etcd 3.6부터는 `etcdctl snapshot status`가 없어졌는데, 쳐 보면 도움말만 나오고 종료 코드가 0이라 스크립트는 성공한 줄 안다. 가장 확실한 확인은 따로 띄운 etcd에 되살려 보는 것이다.
:::

::: details Q4. (심화) 스냅샷에서 되살리는 순서를 설명하라.
API 서버를 모두 멈추는 것이 먼저다. 되살리는 동안 누가 적으면 안 되기 때문이다. 그다음 스냅샷으로 새 데이터 폴더를 만들고, etcd가 그 폴더를 보게 고쳐 띄운다. etcd가 뜨면 API 서버, 스케줄러와 컨트롤러 매니저의 차례로 올리고 kubelet도 다시 시작한다. etcd가 여러 대면 같은 스냅샷으로 대마다 되살린다. 그동안 떠 있던 앱은 계속 답한다.
:::

::: details Q5. (심화) 되살릴 때 `--bump-revision`과 `--mark-compacted`를 붙이는 까닭은 무엇인가?
되살린 etcd의 번호가 스냅샷을 뜬 때로 돌아가기 때문이다. 컨트롤러는 마지막으로 본 번호 다음부터 소식을 달라고 하는데, 그 번호가 아직 오지 않은 번호가 된다. 그러면 오류도 없이 조용히 기다리면서 그사이의 변화를 놓친다. 번호를 크게 올리고 그 앞을 모두 정리된 것으로 표시하면, 옛 번호로 물었을 때 너무 오래됐다는 답이 나온다. 그 답을 받은 컨트롤러는 사본을 버리고 목록부터 다시 받는다.
:::

::: info 학습 목표
- etcd에 든 것을 Git으로 되살릴 수 있는 것과 없는 것으로 나눌 수 있다.
- 스냅샷을 뜨고, 스크립트가 속지 않게 확인할 수 있다.
- 따로 띄운 etcd에 스냅샷을 되살려 안에 무엇이 있는지 볼 수 있다.
- 진짜 클러스터에서 되살리는 순서와 까닭을 설명할 수 있다.
- 되살린 뒤 컨트롤러가 소식을 놓치는 까닭을 설명하고, 막는 옵션을 고를 수 있다.
:::

::: tip 시작하기 전에
[16장](/study/kubernetes/16-controllers)의 지켜보기와 [48장](/study/kubernetes/48-kubeadm)의 `/etc/kubernetes/manifests`에서 이어진다. farm-api와 [21장](/study/kubernetes/21-configmap-secret)의 `farm-config`, `farm-db`가 떠 있는 kind 클러스터를 쓴다. 되살리는 연습은 따로 띄운 컨테이너에서 하므로 쓰던 클러스터는 망가지지 않는다. 3절 끝의 진짜 클러스터를 되살리는 명령은 따로 세운 한 대짜리 컨트롤 플레인에서 돌려 확인했다.
:::

판을 올리기 전에 할 일의 목록에서 한 줄이 남았다. "etcd를 백업한다." 소라가 이 줄을 읽어 주자 개발자가 물었다. 매니페스트는 전부 Git에 있는데 무엇을 더 백업하느냐고. 클러스터가 통째로 날아가도 새로 세워 `kubectl apply`를 하면 되지 않느냐는 것이다.

맞는 말처럼 들렸다. 소라는 시험용 클러스터가 죽었을 때를 떠올렸다. 그때도 매니페스트는 있었고, 앱은 정말로 다시 떴다. 그런데 시험 삼아 넣어 둔 작업 기록이 하나도 없었다. 무엇이 Git에 없었는지 알려면 etcd를 열어 봐야 한다.

## 1. 클러스터의 기억

13장에서 etcd는 클러스터의 장부라고 했다. 이 장부에는 API 서버만 붙지만, 관리자는 컨트롤 플레인 노드에 있는 인증서를 내밀고 직접 들여다볼 수 있다. etcd 파드 안에 `etcdctl`이라는 도구가 들어 있다. 옵션이 길어서 짧은 이름을 붙여 둔다.

```bash
etcdctl() {
  kubectl -n kube-system exec etcd-saessak-control-plane -- etcdctl \
    --cacert=/etc/kubernetes/pki/etcd/ca.crt \
    --cert=/etc/kubernetes/pki/etcd/server.crt \
    --key=/etc/kubernetes/pki/etcd/server.key "$@"
}
etcdctl get /registry --prefix --keys-only | grep /farm/ | grep -v events
```

```text
/registry/configmaps/farm/farm-config
/registry/configmaps/farm/kube-root-ca.crt
/registry/deployments/farm/farm-api
/registry/endpointslices/farm/farm-api-5kqtj
/registry/pods/farm/farm-api-589659794b-df2vx
/registry/pods/farm/farm-api-589659794b-fhz2c
/registry/pods/farm/farm-api-589659794b-jm9lv
/registry/replicasets/farm/farm-api-589659794b
/registry/secrets/farm/farm-db
/registry/serviceaccounts/farm/default
/registry/services/endpoints/farm/farm-api
/registry/services/specs/farm/farm-api
```

`farm` 네임스페이스의 모든 것이 종류와 이름으로 된 키 하나씩으로 적혀 있다. `get`은 읽기만 하는 명령이다. `put`이나 `del`로 직접 고치면 API 서버의 검사를 건너뛰게 되므로 여기서는 쓰지 않는다.

이 가운데 우리가 파일로 적어 넣은 것은 디플로이먼트와 서비스, 그리고 `farm-config` 세 줄뿐이다. 개발자의 물음에 답하려면 나머지 아홉 줄이 어디서 왔는지 보면 된다.

### Git에 있는데 왜 백업하나

![etcd에 든 것 가운데 Git에도 있는 것, 저절로 다시 생기는 것, 여기에만 있는 것](/images/study-kubernetes/50-where-to-recover-light.png)
![etcd에 든 것 가운데 Git에도 있는 것, 저절로 다시 생기는 것, 여기에만 있는 것](/images/study-kubernetes/50-where-to-recover-dark.png)

가운데 칸은 걱정하지 않아도 된다. 레플리카셋과 파드는 디플로이먼트만 있으면 컨트롤러가 다시 만들고, 13장에서 본 살아 있다는 표시(`Lease`)도 부품들이 뜨면 새로 적는다. 문제는 오른쪽 칸이다.

- 21장에서 `farm-db`를 만들 때처럼 명령으로 넣은 시크릿은 etcd의 것이 유일하다. [47장](/study/kubernetes/47-supply-chain-secrets)에서 정한 대로 잠가서 Git에 둔 것은 되찾을 수 있지만, 푸는 열쇠를 잃으면 마찬가지다.
- PVC의 매니페스트에는 1Gi가 필요하다고만 적혀 있다. 그래서 받은 디스크가 어느 것인지는 저절로 만들어진 PV에 있다([40장](/study/kubernetes/40-pv-pvc)). 새 클러스터에 같은 PVC를 넣으면 짝을 잃은 옛 디스크 대신 빈 디스크를 받는다. 시험용 클러스터의 작업 기록이 이렇게 사라졌다.
- 급할 때 명령으로 고친 것과 만든 것은 파일에 없다. `kubectl create`로 만든 롤바인딩, 파일에서 일부러 뺀 `replicas`의 지금 값이 그렇다.

CRD로 더한 종류의 오브젝트도 같은 셈을 한다. 37장의 `HTTPRoute`처럼 매니페스트로 넣은 것은 Git에 있지만, 컨트롤러가 일하면서 스스로 만든 것은 etcd에만 있다. 그러니 Git은 앱을 다시 세우는 길이고, etcd 백업은 클러스터가 기억하던 것까지 되찾는 길이다. 둘 가운데 하나를 고르는 문제가 아니다.

### 번호 하나로 센다

되살릴 때 중요해지는 숫자가 하나 있다. 서비스 하나를 etcd와 API에서 나란히 읽어 본다.

```bash
etcdctl get /registry/services/specs/farm/farm-api --write-out=fields | grep -a Revision
kubectl get service farm-api -o jsonpath='{.metadata.resourceVersion}{"\n"}'
```

```text
"Revision" : 142339
"CreateRevision" : 142191
"ModRevision" : 142191

142191
```

etcd는 무엇이든 한 번 적을 때마다 번호를 하나 올린다. 키마다 따로 세지 않고 전체가 번호 하나를 함께 쓴다. 이것을 **리비전**(revision)이라고 한다. 지금은 142339번까지 왔고, 이 서비스가 마지막으로 바뀐 것은 142191번이다. 14장에서 본 `resourceVersion`이 바로 이 번호였다. 컨트롤러가 "여기까지 받았으니 다음부터 달라"고 말할 때 쓰는 번호이기도 하다. 4절에서 이 번호가 말썽을 부린다.

## 2. 스냅샷 뜨기

41장에서는 디스크의 모습을 스냅샷으로 찍었다. etcd에도 같은 이름의 기능이 있는데, etcd의 **스냅샷**(snapshot)은 어느 한 순간의 장부를 통째로 담은 파일이다. 도는 etcd에서 뜨고, 뜨는 동안에도 클러스터는 멈추지 않는다.

장부는 노드의 `/var/lib/etcd`에 파일로 있으니 그 폴더를 그냥 복사해도 될 것 같지만, 도는 동안에는 그러지 않는다. 복사하는 사이에도 etcd가 계속 적고 있어서 앞뒤가 어긋난 사본이 될 수 있다. 파일을 그대로 가져와도 되는 것은 [etcd가 꺼져 있을 때](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/#built-in-snapshot)뿐이다. 그래서 etcd에게 떠 달라고 시킨다.

```bash
etcdctl snapshot save /var/lib/etcd/snap.db
kubectl -n kube-system exec etcd-saessak-control-plane -- \
  etcdutl snapshot status /var/lib/etcd/snap.db -w table
```

```text
…
Snapshot saved at /var/lib/etcd/snap.db
Server version 3.7.0

┌─────────┬──────────┬────────────┬────────────┬─────────┐
│  HASH   │ REVISION │ TOTAL KEYS │ TOTAL SIZE │ VERSION │
├─────────┼──────────┼────────────┼────────────┼─────────┤
│ 502b34f │   142342 │       4078 │      44 MB │   3.7.0 │
└─────────┴──────────┴────────────┴────────────┴─────────┘
```

44MB를 뜨는 데 0.2초가 걸렸다. `REVISION`의 142342가 이 스냅샷이 기억하는 마지막 순간이다. 키가 4,078개나 되는 것은 이벤트 때문이다. 여럿이 쓰는 클러스터에서 잰 값인데 3,475개가 이벤트였다. 막 만든 클러스터라면 훨씬 적게 나온다.

둘째 명령은 `etcdctl`이 아니라 `etcdutl`이다. 앞의 것은 도는 etcd에 말을 거는 도구이고, 뒤의 것은 파일을 다루는 도구다. 예전에는 `etcdctl`이 파일까지 다뤘지만 [3.6부터 나뉘었다](https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.6.md). 오래된 글의 명령을 그대로 쓰면 이렇게 된다.

```bash
etcdctl snapshot status /var/lib/etcd/snap.db
echo $?
```

```text
Manages etcd node snapshots

Usage:
  etcdctl snapshot [command]
…
0
```

도움말만 나왔는데 종료 코드는 성공을 뜻하는 0이다. 백업 스크립트에 이 줄이 있으면, 파일이 깨져 있어도 확인을 통과했다고 믿는다. 판을 올린 뒤에는 스크립트의 명령도 새것인지 본다.

### 꺼내서 다른 곳에

스냅샷은 아직 etcd와 같은 디스크에 있다. 이 서버의 디스크가 나가면 원본과 백업이 함께 사라진다. 노트북으로 꺼내고 노드에서는 지운다. 진짜 서버라면 `/var/lib/etcd`가 노드의 폴더이므로 그 자리에서 바로 옮기면 된다.

```bash
docker cp saessak-control-plane:/var/lib/etcd/snap.db .
docker exec saessak-control-plane rm /var/lib/etcd/snap.db
grep -a -o change-me-please snap.db | head -1
```

```text
change-me-please
```

마지막 줄은 21장에서 시크릿에 넣은 비밀번호다. 스냅샷 파일을 글자로 뒤졌을 뿐인데 그대로 나왔다. 시크릿은 etcd에 원래 글자 그대로 들어 있고 base64는 API가 보여 줄 때의 표기라고 했으니, 그 사본인 스냅샷도 마찬가지다. 이 파일은 클러스터의 비밀값을 모두 모은 묶음으로 다룬다. 암호화해서 두고, 읽을 수 있는 사람을 좁힌다. [47장](/study/kubernetes/47-supply-chain-secrets)의 방법으로 저장할 때 암호화하고 있다면 스냅샷에도 암호화된 채로 담긴다. 그때는 푸는 열쇠를 다른 곳에 따로 둔다. 열쇠를 잃으면 스냅샷이 있어도 시크릿을 읽지 못한다.

얼마나 자주 뜰지는 몇 시간치를 잃어도 되는지로 정한다. 스냅샷 뒤에 바뀐 것은 되찾을 수 없기 때문이다. 판을 올리기 직전에는 늘 하나를 더 뜬다. 저절로 뜨게 해 두었다면 확인하는 명령까지 스크립트에 넣고, 실패했을 때뿐 아니라 새 파일이 생기지 않았을 때도 알림이 오게 한다.

## 3. 되살리기

### 되살릴 때와 아닐 때

48장에서 컨트롤 플레인을 셋으로 두었으니 etcd도 셋이다. 그 가운데 하나가 죽었다고 스냅샷을 꺼내지는 않는다. etcd는 무엇을 적을 때 [과반이 적었다고 답해야](https://etcd.io/docs/v3.7/faq/#why-an-odd-number-of-cluster-members) 끝난 것으로 친다. 거꾸로 과반만 살아 있으면 일은 이어진다.

| etcd의 수 | 과반 | 죽어도 되는 수 |
|---:|---:|---:|
| 1 | 1 | 0 |
| 2 | 2 | 0 |
| 3 | 2 | 1 |
| 4 | 3 | 1 |
| 5 | 3 | 2 |

둘로 늘려도 하나일 때보다 나을 것이 없다. 둘의 과반은 둘이라 하나만 죽어도 멈추는데, 죽을 수 있는 서버만 늘었다. 넷도 셋과 견디는 수가 같다. 그래서 홀수로 두고, 셋에서 시작해 더 단단히 하려면 다섯으로 간다.

작은 etcd 셋을 띄워 하나씩 꺼 보았다. 하나를 끄자 쓰기도 읽기도 그대로 됐다. 하나를 더 끄자 남은 하나는 떠 있는데도 쓰기가 `context deadline exceeded`로 끝났다. 혼자서는 과반이 아니어서 받아 적지 않은 것이다. 꺼 둔 것 하나를 되켜자 몇 초 만에 다시 적기 시작했다.

그러니 한 대가 죽으면 되살리는 것이 아니라 [그 한 대를 새것으로 바꾼다](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/#replacing-a-failed-etcd-member). 두 대가 꺼졌더라도 다시 켤 수 있으면 켜는 것이 먼저다. 스냅샷은 과반이 영영 돌아오지 않을 때, 또는 세 대가 모두 멀쩡한데 적힌 내용이 잘못됐을 때 꺼낸다. 누가 네임스페이스를 지우면 셋 모두에 지웠다고 똑같이 적힌다.

### 따로 띄워 되살려 본다

스냅샷을 믿어도 되는지는 되살려 봐야 안다. 쓰던 클러스터를 멈출 필요는 없다. 먼저 스냅샷 뒤에 변화를 둘 만든다. 실수로 서비스를 지우고, 컨피그맵을 하나 새로 넣는다.

```bash
kubectl delete service farm-api
kubectl create configmap harvest-notice --from-literal=text='수확 마감 안내'
```

그다음 노트북의 도커에 etcd를 하나 띄워, 스냅샷을 그 안에 푼다. 클러스터의 etcd와 같은 이미지를 쓴다.

```bash
docker volume create etcd-lab
docker run --rm -v "$PWD":/backup -v etcd-lab:/restore registry.k8s.io/etcd:3.7.0-0 \
  etcdutl snapshot restore /backup/snap.db --data-dir /restore/data \
  --bump-revision 1000000000 --mark-compacted
docker run -d --name etcd-lab -v etcd-lab:/restore registry.k8s.io/etcd:3.7.0-0 \
  etcd --data-dir /restore/data
```

되살린다는 것은 스냅샷 파일로 새 데이터 폴더를 만드는 일이다. 도는 etcd에 밀어 넣는 것이 아니어서, 이미 무엇이 든 폴더를 주면 `not empty`라며 거절한다. 마지막 두 옵션은 4절에서 푼다. etcd가 뜨면 안을 들여다본다. 출력에서 키 사이의 빈 줄은 뺐다.

```bash
docker exec etcd-lab etcdctl get /registry/services/specs/farm --prefix --keys-only
docker exec etcd-lab etcdctl get /registry/configmaps/farm --prefix --keys-only
```

```text
/registry/services/specs/farm/farm-api

/registry/configmaps/farm/farm-config
/registry/configmaps/farm/kube-root-ca.crt
```

지운 서비스가 돌아왔고, 나중에 넣은 `harvest-notice`는 없다. 스냅샷은 필요한 것만 골라 돌려주지 않는다. 클러스터 전체를 그 순간으로 데려간다. 새벽 세 시에 뜬 것으로 아침 아홉 시에 되살리면, 그 여섯 시간 동안 모두가 한 일이 없던 일이 된다.

### 진짜 클러스터라면

진짜로 되살릴 때는 순서가 중요하다. etcd만 바꿔치우면 그사이에도 API 서버가 적고 읽으려 들기 때문이다. 쿠버네티스 문서는 [API 서버를 모두 멈춘 다음에](https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/#restoring-an-etcd-cluster) 되살리라고 한다.

![API 서버와 etcd를 멈추고 새 폴더에 되살린 다음 etcd, API 서버, 나머지의 차례로 띄우는 순서](/images/study-kubernetes/50-restore-order-light.png)
![API 서버와 etcd를 멈추고 새 폴더에 되살린 다음 etcd, API 서버, 나머지의 차례로 띄우는 순서](/images/study-kubernetes/50-restore-order-dark.png)

컨트롤 플레인이 한 대라면 그 노드에서 root로 이렇게 한다. 번호는 그림과 같다.

```bash
# 1. 매니페스트를 폴더 밖으로 옮겨 네 부품을 멈춘다
mkdir -p /root/stopped
mv /etc/kubernetes/manifests/*.yaml /root/stopped/
crictl ps --name 'kube-apiserver|etcd'      # 아무것도 남지 않을 때까지 되풀이해 본다

# 2. 새 폴더에 되살린다
etcdutl snapshot restore /backup/snap.db --data-dir /var/lib/etcd-restored \
  --name cp-1 --initial-cluster cp-1=https://{cp-1의 주소}:2380 \
  --initial-advertise-peer-urls https://{cp-1의 주소}:2380 \
  --bump-revision 1000000000 --mark-compacted

# 3. etcd가 새 폴더를 보게 고쳐 띄운다
sed -i 's|path: /var/lib/etcd$|path: /var/lib/etcd-restored|' /root/stopped/etcd.yaml
mv /root/stopped/etcd.yaml /etc/kubernetes/manifests/

# 4, 5. API 서버, 그다음 나머지
mv /root/stopped/kube-apiserver.yaml /etc/kubernetes/manifests/
mv /root/stopped/kube-*.yaml /etc/kubernetes/manifests/
systemctl restart kubelet
```

48장에서 본 대로 이 폴더에 파일을 넣고 빼는 것이 정적 파드를 띄우고 멈추는 방법이다. `kubectl delete pod`로는 거울에 비친 것만 지워진다. 2번에서 새로 나온 세 옵션은 이 etcd의 이름과 주소이고, `etcd.yaml`에 적힌 값을 그대로 옮긴다. 빼고 되살리면 etcd가 제 주소를 `localhost`로 기억해서, 나중에 다른 etcd를 붙이려 해도 찾아올 수 없다. 옛 데이터 폴더는 지우지 않고 남겨 둔다. 되살린 것이 잘못됐을 때 돌아갈 자리다.

빠뜨리기 쉬운 것이 셋 있다.

- `etcdutl`은 kubeadm으로 세운 노드에 깔려 있지 않다. 되살릴 날에 찾지 않도록 [etcd의 배포 파일](https://github.com/etcd-io/etcd/releases)에서 같은 판을 미리 받아 스냅샷 곁에 둔다.
- 컨트롤 플레인이 셋이면 1번을 세 대 모두에서 끝낸 다음 2번으로 간다. 세 대가 같은 스냅샷으로 저마다 되살리고, `--name`에는 자기 이름을, [`--initial-cluster`](https://etcd.io/docs/v3.7/op-guide/recovery/#restoring-with-updated-membership)에는 셋의 이름과 주소를 모두 적는다.
- 새 폴더의 이름을 `kubeadm-config`의 `etcd.local.dataDir`에도 적는다. 그대로 두면 다음에 판을 올릴 때 kubeadm이 옛 폴더를 보는 매니페스트를 다시 쓴다.

따로 세운 클러스터에서 이 순서대로 해 보니 부품이 모두 멈추는 데 30초쯤 걸렸고, 다시 띄운 뒤에는 1분 안에 `kubectl`이 답했다. 떠 있던 farm-api의 파드는 `RESTARTS`가 0인 채 그대로였다. 이 일을 하는 내내 앱은 계속 답한다. 13장에서 본 대로 손님의 요청은 컨트롤 플레인을 지나지 않는다. 급하더라도 순서를 건너뛸 까닭은 없다.

## 4. 되살린 뒤에 어긋나는 것

되살린 etcd가 떴으니 끝난 것 같다. 그런데 기억하는 것은 etcd만이 아니다. 16장에서 본 컨트롤러는 목록을 한 번 받아 사본으로 쌓아 두고, 그 뒤로는 바뀐 것만 받았다. 어디까지 받았는지는 번호로 기억한다. `harvest-notice`를 본 컨트롤러가 기억하는 번호는 이것이다.

```bash
kubectl get configmap harvest-notice -o jsonpath='{.metadata.resourceVersion}{"\n"}'
```

```text
142420
```

스냅샷은 142342번에서 멈춰 있다. 3절의 두 옵션 없이 되살리면 etcd는 142343번부터 다시 센다. 컨트롤러가 142420번까지 받았다며 "142421번부터 달라"고 하면 무슨 일이 생길까. 옵션을 뺀 것을 하나 더 띄워 컨트롤러 노릇을 해 본다.

```bash
docker run --rm -v "$PWD":/backup -v etcd-lab:/restore registry.k8s.io/etcd:3.7.0-0 \
  etcdutl snapshot restore /backup/snap.db --data-dir /restore/plain
docker run -d --name etcd-plain -v etcd-lab:/restore registry.k8s.io/etcd:3.7.0-0 \
  etcd --data-dir /restore/plain
docker exec etcd-plain etcdctl watch /registry/configmaps/farm --prefix --rev=142421
```

지켜보는 창을 그대로 두고, 다른 창에서 키를 셋 적는다.

```bash
for i in 1 2 3; do
  docker exec etcd-plain etcdctl put /registry/configmaps/farm/new-$i hello
done
```

```text
OK
OK
OK
```

셋 다 적혔는데 지켜보는 창에는 아무것도 나오지 않는다. 오류도 없다. 새로 적힌 것은 142343번에서 142345번까지이고, 이쪽은 142421번이 오기를 기다리고 있다. 컨트롤러로 치면 사본이 어긋난 줄도 모르고 옛 사본으로 일하는 것이다. 번호가 142421에 이르면 소식이 다시 오기 시작하지만, 그 앞의 변화는 영영 듣지 못한다. 창은 Ctrl+C로 닫는다. 이번에는 3절에서 옵션을 붙여 되살린 쪽에 똑같이 묻는다.

```bash
docker exec etcd-lab etcdctl watch /registry/configmaps/farm --prefix --rev=142421
```

```text
watch was canceled (etcdserver: mvcc: required revision has been compacted)
Error: watch is canceled by the server
```

곧바로 거절당했다. 바라던 것이 이 오류다.

![스냅샷 뒤로 나아간 번호와, 옵션 없이 되살려 뒤로 간 번호와, 크게 올려 되살린 번호](/images/study-kubernetes/50-revision-line-light.png)
![스냅샷 뒤로 나아간 번호와, 옵션 없이 되살려 뒤로 간 번호와, 크게 올려 되살린 번호](/images/study-kubernetes/50-revision-line-dark.png)

`--bump-revision`은 되살리면서 번호를 그만큼 올린다. 142342에 10억을 더해 1000142342가 되었으니, 컨트롤러가 어떤 번호를 들고 와도 그보다 작다. `--mark-compacted`는 그 앞의 번호를 모두 정리해 버린 것으로 표시한다. 그래서 옛 번호를 든 컨트롤러를 조용히 기다리게 하지 않고, 그 번호는 이제 없다고 답한다.

이 두 etcd에 API 서버를 하나씩 붙여 확인해 보았다. 옵션 없이 되살린 쪽은 컨피그맵을 만들고 지워도 142420번 다음을 기다리는 쪽에 아무것도 보내지 않았다. 번호를 올린 쪽은 바로 이렇게 답했다.

```text
{"type":"ERROR","object":{…,"message":"too old resource version: 142420 (1000142342)","reason":"Expired","code":410}}
```

16장에서 아주 옛 번호로 물었을 때 받은 것과 같은 답이다. 이것을 받은 컨트롤러는 사본을 버리고 목록부터 다시 받는다. 되살리기를 위해 따로 만든 길이 아니라 늘 쓰던 길로 스스로 바로잡는다. etcd 문서는 쿠버네티스를 되살릴 때 [이 옵션을 쓰라고 강하게 권한다](https://etcd.io/docs/v3.7/op-guide/recovery/#restoring-with-revision-bump). 10억이라는 수는 초당 1,500번보다 덜 쓰는 클러스터라면 일주일 묵은 스냅샷까지 덮을 만큼이다. 쿠버네티스 문서의 예에는 이 옵션이 빠져 있으니 그대로 옮겨 치지 않는다. 그쪽 문서가 권하는 대로 스케줄러와 컨트롤러 매니저, kubelet까지 다시 시작하면 사본을 새로 받는 것이 더 확실해진다.

### 장부와 세상이 어긋난다

번호를 맞춰도 남는 어긋남이 있다. 장부는 그때로 돌아갔지만 세상은 그대로 있기 때문이다.

스냅샷 뒤에 지운 것은 장부에 다시 나타난다. 어제 걷어 낸 배치가 되살아나 새벽에 돌 수 있다. 스냅샷 뒤에 만든 것은 거꾸로 장부에서 사라진다. 그사이 만든 PVC의 디스크는 클라우드에 남아 있는데 클러스터는 그런 것이 있는 줄 모른다. 아무도 쓰지 않는 디스크의 요금이 나가고, 그 안의 데이터는 사람이 찾아 이어 줘야 한다.

그래서 되살린 뒤에는 스냅샷을 뜬 시각부터 지금까지 무엇을 바꿨는지 훑는다. 매니페스트로 한 일이라면 Git의 기록에 시각과 함께 남아 있어서, 최신 파일을 다시 `apply`하면 대부분 메워진다. 1절에서 Git과 etcd 백업이 둘 다 필요하다고 한 까닭이 여기서 한 번 더 드러난다.

## 5. 이것으로 충분한가

3절에서 지운 서비스는 아직 클러스터에 없다. 스냅샷이 있으니 되살려야 할까. 서비스 하나 때문에 클러스터 전체를 과거로 돌릴 까닭이 없다. 파일을 다시 넣는다.

```bash
kubectl apply -f farm-api.yaml
```

```text
deployment.apps/farm-api unchanged
service/farm-api created
```

지운 서비스만 돌아왔고 다른 사람이 한 일은 그대로다. 잃은 것이 무엇인지에 따라 되살리는 곳이 다르다.

| 잃은 것 | 되살리는 곳 |
|---|---|
| 디플로이먼트나 서비스 몇 개 | Git의 매니페스트 |
| etcd의 과반, 클러스터의 기억 전체 | etcd 스냅샷 |
| 데이터베이스와 볼륨 안의 데이터 | 그 데이터의 백업(41장, 42장) |
| 컨트롤 플레인의 인증서와 열쇠 | `/etc/kubernetes/pki`의 사본 |
| 이미지 | 레지스트리 |

셋째 줄을 오해하기 쉽다. etcd에는 어느 디스크를 쓰는지만 적혀 있고 디스크의 내용은 없다. 스냅샷으로 PV의 짝을 되찾아도 디스크가 지워졌다면 작업 기록은 돌아오지 않는다. 볼륨은 따로 백업한다. 스냅샷을 찍을 줄 아는 디스크라면 [41장](/study/kubernetes/41-csi-snapshot)처럼 찍어서 밖으로 옮긴다. 노트북의 farm-db가 쓰는 `standard`는 그럴 줄 모르니 `pg_dump`로 내용을 뽑아 둔다. 농장주의 진짜 기록은 [42장](/study/kubernetes/42-database-on-k8s)에서 관리형 데이터베이스에 맡기기로 했으므로 백업도 그쪽의 것을 쓴다.

넷째 줄은 서버를 통째로 잃었을 때 드러난다. 새 서버에 kubeadm으로 다시 세우면 CA와 서명 열쇠가 새로 만들어진다. 그러면 etcd를 되살려도 워커 노드가 들고 있는 인증서와 파드가 들고 있는 토큰을 새 API 서버가 알아보지 못한다. `pki` 폴더의 사본을 먼저 놓아두면 kubeadm은 [있는 CA를 그대로 쓴다](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/#custom-certificates). 다만 이 폴더의 `ca.key`와 `sa.key`를 가진 사람은 누구의 신분증이든 만들 수 있으니 스냅샷보다도 조심해서 둔다. 이 열쇠들이 무엇을 하는지는 다음 장에서 본다.

이 장의 방법은 etcd에 손댈 수 있는 클러스터에서만 쓴다. EKS 같은 관리형에서는 클라우드 회사가 etcd를 맡으므로 스냅샷을 뜰 수도, 되살릴 수도 없다([52장](/study/kubernetes/52-managed-kubernetes)). 표에서 둘째 줄과 넷째 줄이 빠지고, 나머지 세 줄은 그대로 우리 몫으로 남는다.

### 되살리는 연습

되살려 본 적 없는 백업은 백업인지 아닌지 모르는 파일이다. 소라는 석 달에 한 번 연습하는 날을 달력에 적었다. 할 일은 3절에서 이미 다 해 보았다. 가장 최근 스냅샷을 가져와 따로 띄운 etcd에 되살리고, 있어야 할 것이 있는지 본다. 그러면서 파일을 찾는 데 걸린 시간, 암호를 푸는 열쇠가 어디 있었는지, 순서를 적은 문서에서 막힌 자리를 적는다. 되살리는 데 얼마나 걸리느냐는 물음에는 이렇게 재 본 값으로만 답할 수 있다.

연습한 것을 치운다. 스냅샷에는 비밀번호가 들어 있으니 노트북에 남겨 두지 않는다.

```bash
docker rm -f etcd-lab etcd-plain
docker volume rm etcd-lab
rm snap.db
kubectl delete configmap harvest-notice
```

::: tip 핵심 정리
- etcd에는 클러스터가 기억하는 모든 것이 있다. PV와 PVC의 짝, 명령으로 넣은 시크릿과 명령으로 고친 것은 Git에 없으므로 매니페스트가 있어도 백업한다.
- `etcdctl snapshot save`로 뜨고 `etcdutl snapshot status`로 확인한다. `etcdctl snapshot status`는 아무것도 확인하지 않고 0으로 끝난다.
- etcd가 셋이면 하나까지 죽어도 된다. 스냅샷은 과반을 영영 잃었거나 적힌 내용이 잘못됐을 때 쓴다.
- 되살리기는 API 서버를 모두 멈추고, 새 폴더에 풀고, etcd부터 차례로 띄우는 일이다. 클러스터 전체가 그 순간으로 돌아간다.
- `--bump-revision`과 `--mark-compacted`를 붙인다. 빼면 컨트롤러가 오류도 없이 소식을 놓친다.
- 볼륨 안의 데이터와 `/etc/kubernetes/pki`는 스냅샷에 없다. 따로 백업하고, 되살리는 연습을 한다.
:::

## 문제로 확인하기

::: quiz 확인
밤마다 도는 백업 스크립트의 끝부분이다. etcd는 3.7이다. 어느 날 다른 서버로 옮기다 끊겨 `snap.db`가 반만 복사됐다. 이 스크립트는 무엇을 남기는가?

```bash
etcdctl snapshot status /backup/snap.db
if [ $? -eq 0 ]; then
  echo "백업 성공"
else
  echo "백업 실패"
fi
```

1. 해시가 맞지 않는다는 오류와 함께 `백업 실패`
2. 도움말과 함께 `백업 성공`
3. 키의 수가 적은 표와 함께 `백업 성공`
4. 모르는 명령이라는 오류와 함께 `백업 실패`

답: 2

3.6부터 `etcdctl`에는 파일을 확인하는 기능이 없다. 도움말을 찍고 종료 코드 0으로 끝나므로, 파일이 어떤 상태이든 늘 성공으로 적힌다. `etcdutl snapshot status`로 바꿔야 파일을 정말로 읽는다.

없어진 명령이면 오류가 날 것 같지만, 여기서는 `snapshot`까지만 알아듣고 쓰는 법을 알려 주며 끝난다.
:::

::: quiz 확인
컨트롤 플레인이 다섯인 클러스터에서 etcd 세 대가 있는 데이터센터의 전원이 나갔다. 한 시간 뒤면 다시 들어온다고 한다. 지금의 모습과 할 일로 맞는 것은?

1. 두 대가 남았으니 배포도 되고, 할 일은 없다
2. 떠 있던 앱까지 모두 멈췄으니 스냅샷으로 서둘러 되살린다
3. 떠 있던 앱은 답하지만 배포는 안 된다. 전원이 들어오기를 기다린다
4. 떠 있던 앱은 답하지만 배포는 안 된다. 남은 두 대에서 스냅샷을 되살린다

답: 3

다섯의 과반은 셋인데 둘만 남아 아무것도 적을 수 없다. 남은 곳의 노드에 떠 있던 앱은 컨트롤 플레인 없이도 답한다. 꺼진 세 대는 디스크에 자료를 그대로 갖고 있으므로 전원이 들어오면 과반이 되어 스스로 이어 간다.

4번처럼 되살리면 스냅샷 뒤의 변화를 버리게 되고, 한 시간 뒤에는 옛 자료를 가진 세 대까지 돌아와 일이 커진다. 스냅샷은 세 대가 영영 돌아오지 않을 때 꺼낸다.
:::

::: quiz 확인
스냅샷의 번호는 5000이었다. 그 뒤로 클러스터가 더 돌아 컨트롤러는 5300번까지 받았다. 옵션 없이 스냅샷을 되살린 다음, 개발자가 디플로이먼트를 고쳐 그 변화가 5010번으로 적혔다. 5300번을 기억한 채 다시 접속한 컨트롤러에게는 무슨 일이 생기는가?

1. 5010번의 소식을 받아 새 파드를 띄운다
2. `410`을 받고 목록부터 다시 받는다
3. 번호가 뒤로 간 것을 알아채고 스스로 끝난다
4. 아무 소식도, 오류도 받지 못한다

답: 4

컨트롤러는 5301번부터 달라고 했고, etcd는 아직 5010번이다. 앞으로 올 번호를 기다리는 것은 잘못이 아니므로 오류도 나지 않는다. 고친 디플로이먼트는 그대로 적혀 있는데 아무도 움직이지 않는다.

`410`은 달라는 번호가 이미 정리된 옛것일 때 나온다. `--bump-revision`과 `--mark-compacted`로 되살리면 5300번이 바로 그런 번호가 되어, 컨트롤러가 목록부터 다시 받는다.
:::

## 다음 챕터

[인증서와 접속 권한](/study/kubernetes/51-certificates-access)에서는 이 장에서 따로 챙기라고 한 `pki` 폴더를 연다. 부품들이 서로에게 무엇을 내미는지, 그것이 언제 끝나는지, 사람에게는 어떻게 권한을 주는지 본다.
