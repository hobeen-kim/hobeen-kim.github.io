---
title: "쿠버네티스에서 데이터베이스를 돌릴까"
description: "디스크가 붙었다고 데이터베이스를 맡길 수 있는 것은 아니다. CloudNativePG로 PostgreSQL 셋을 띄워 프라이머리가 죽었을 때를 겪어 보고, 디스크를 고르고, 관리형 서비스와 견주어 어디에 둘지 정한다."
date: 2026-12-24
tags: [쿠버네티스, 데이터베이스, PostgreSQL, CloudNativePG, 오퍼레이터, 승격]
prev: /study/kubernetes/41-csi-snapshot
next: /study/kubernetes/43-auth-rbac
---

# 쿠버네티스에서 데이터베이스를 돌릴까

## 면접 질문

::: details Q1. (기본) 스테이트풀셋에 PVC를 붙였다. 데이터베이스를 운영할 준비가 된 것인가?
아니다. 스테이트풀셋은 바뀌지 않는 이름과 그 이름에 묶인 디스크를 줄 뿐이다. 원본의 변경을 다른 서버로 보내는 복제, 원본이 죽었을 때 다른 서버를 올리는 승격, 밖에 두는 백업, 데이터베이스의 판 올리기는 해 주지 않는다. 복제본을 셋으로 늘려도 서로를 모르는 데이터베이스 셋이 생길 뿐이다. 이 넷을 맡을 사람이나 오퍼레이터나 관리형 서비스가 있어야 한다.
:::

::: details Q2. (기본) 데이터베이스 오퍼레이터는 무슨 일을 하는가?
데이터베이스를 돌보는 사람의 일을 프로그램으로 옮긴 컨트롤러다. "PostgreSQL 셋"이라고 적은 오브젝트를 보고 파드와 디스크를 만들고, 복제를 맺고, 누가 프라이머리인지 지켜보다가 죽으면 레플리카를 올린다. 판을 바꿀 때도 레플리카부터 바꾸고 프라이머리를 맨 나중에 바꾼다. 백업을 어디에 둘지, 되살아나는지는 여전히 사람이 정하고 확인한다.
:::

::: details Q3. (심화) CloudNativePG에서 프라이머리가 바뀌면 앱은 새 프라이머리를 어떻게 찾는가?
앱은 `farm-pg-rw` 같은 서비스 하나로만 접속한다. 이 서비스는 `cnpg.io/instanceRole=primary` 라벨이 붙은 파드를 고른다. 승격이 끝나면 오퍼레이터가 라벨을 새 프라이머리로 옮기므로 서비스가 가리키는 곳이 저절로 바뀐다. 이미 맺어 둔 연결은 끊기니, 앱은 끊긴 연결을 버리고 다시 접속할 줄 알아야 한다.
:::

::: details Q4. (심화) 데이터베이스의 디스크로 로컬 디스크와 네트워크 디스크 가운데 무엇을 고르는가?
데이터베이스가 스스로 복제하느냐로 가른다. 레플리카가 다른 노드에 있다면 로컬 디스크를 쓸 수 있다. 빠르고 고르지만 노드가 사라지면 디스크도 사라지므로, 새 레플리카가 데이터를 통째로 다시 베껴야 한다. 네트워크 디스크는 다른 노드로 옮겨 붙일 수 있는 대신 느리고 속도가 들쭉날쭉할 수 있다. 어느 쪽이든 쓰기 전에 재 본다.
:::

::: details Q5. (기본) 데이터베이스를 쿠버네티스에서 돌려야 하는가, 관리형 서비스를 써야 하는가?
관리형을 먼저 본다. 새벽에 데이터베이스를 고칠 사람이 없고 쓰는 클라우드에 관리형이 있다면 고민할 까닭이 적다. 관리형이 지원하지 않는 확장 기능이 필요하거나, 데이터를 밖에 둘 수 없거나, 데이터베이스가 아주 많아 값이 문제라면 클러스터를 생각한다. 그때도 스테이트풀셋을 손으로 쓰지 않고 오퍼레이터를 쓴다.
:::

::: info 학습 목표
- 스테이트풀셋이 데이터베이스에 해 주지 않는 일 넷을 들고, 저마다 왜 필요한지 설명할 수 있다.
- 오퍼레이터로 PostgreSQL을 띄우고, 프라이머리가 바뀔 때 서비스가 어떻게 따라가는지 출력으로 확인할 수 있다.
- 로컬 디스크와 네트워크 디스크가 내주는 것을 견주어 고를 수 있다.
- 우리 회사의 사정을 네 가지로 물어 관리형과 클러스터 가운데 하나를 고를 수 있다.
:::

::: tip 시작하기 전에
[23장](/study/kubernetes/23-statefulset)과 [41장](/study/kubernetes/41-csi-snapshot)에서 이어진다. 복제와 승격의 원리는 [데이터베이스 스터디 55장](/study/database/55-replication)에 있고, 여기서는 필요한 만큼만 되짚는다. 2절의 실습은 메모리를 300MB쯤 더 쓴다.
:::

23장에서 farm-db를 띄우며 배우려고 띄운 것이라고 밝혀 두었다. 농장주의 진짜 기록을 여기에 맡길지는 뒤로 미뤘는데, 이제 정할 때가 됐다. 개발자는 된다고 한다. 디스크는 파드가 죽어도 남고, 41장에서 보았듯 클래스만 잘 고르면 늘릴 수도 있고 스냅샷도 찍을 수 있으니 갖출 것은 다 갖춘 것 아니냐는 것이다.

소라는 [11장](/study/kubernetes/11-why-kubernetes)의 새벽을 떠올렸다. 서버가 죽어 farm-db를 전날 밤의 백업으로 되살렸고, 그 뒤에 적힌 기록 몇 건은 끝내 찾지 못했다. 지금의 farm-db라면 그 새벽이 달라졌을까?

## 1. 디스크가 있다고 데이터베이스가 되지는 않는다

farm-db가 있는 노드가 새벽에 죽었다고 하자. 노트북의 `standard`가 내준 디스크는 그 노드의 폴더이니 [노드와 함께 잃는다](/study/kubernetes/40-pv-pvc). 클라우드의 네트워크 디스크라면 데이터는 남는다. 하지만 스테이트풀셋은 옛 파드가 정말 끝났다는 확인이 있기 전에는 같은 이름의 파드를 또 띄우지 않는다고 23장에서 보았다. 누군가 일어나 확인해 줄 때까지 앱은 기록을 적지 못한다. 소라가 바라던 새벽이 아니다.

그러면 셋을 띄워 두면 어떨까. `replicas: 3`으로 늘려 본 결과도 23장에 있다. 0번에 적은 것을 1번은 몰랐다. 스테이트풀셋이 보기에 세 파드는 번호만 다른 같은 파드이고, 안에서 도는 것이 데이터베이스인지 메시지 서버인지는 알지 못한다. 그러니 데이터베이스만의 일은 모두 남는다.

첫째는 복제다. 원본이 바뀔 때마다 그 내용을 다른 서버가 받아 적어야 한다. 데이터베이스에서는 쓰기를 받는 원본을 프라이머리(primary), 따라 적는 쪽을 레플리카(replica)라고 부른다. 둘을 이어 주는 설정은 PostgreSQL에 해야 하고, 늦어지지 않는지도 지켜봐야 한다.

둘째는 승격이다. 프라이머리가 죽으면 레플리카 하나를 프라이머리로 올리고 앱이 그쪽에 접속하게 한다. 이때 죽은 줄 알았던 옛 프라이머리가 살아 있으면 둘이 저마다 쓰기를 받아 데이터가 갈라진다. `farm-db-0`을 늘 프라이머리로 삼도록 시작 스크립트를 짜는 방법이 널리 퍼져 있지만, 그것은 처음 뜰 때의 역할을 정할 뿐이다. 0번이 죽었을 때 1번을 올려 주는 이는 없다.

셋째는 백업이다. 레플리카가 있으면 백업이 필요 없을 것 같지만, 레플리카는 프라이머리가 한 일을 그대로 따라 한다. 실수로 지운 것도 따라 지운다. 40장의 `Retain`이나 41장의 스냅샷도 그것만으로는 백업이 되지 못했다.

넷째는 판 올리기다. PostgreSQL 18.6에서 18.7로 가는 작은 판은 이미지만 바꾸면 된다. 그래도 레플리카부터 바꾸고 프라이머리를 맨 나중에 바꿔야 덜 멈춘다. 18에서 19로 가는 큰 판은 데이터 파일의 모양이 달라져서, 이미지만 바꾸면 뜨지 않는다. [따로 옮기는 절차](https://www.postgresql.org/docs/18/upgrading.html)가 있다.

넷을 모두 스크립트로 짤 수는 있다. 그런데 새벽에 도는 승격 스크립트가 틀리면 멈추는 것으로 끝나지 않고 데이터를 잃는다. 이런 것은 직접 짜기보다 여럿이 오래 다듬은 것을 가져다 쓰는 편이 낫다.

## 2. 오퍼레이터에 맡기기

데이터베이스를 돌보는 사람은 무슨 일을 할까. 프라이머리가 살아 있는지 보고, 죽었으면 가장 많이 따라온 레플리카를 골라 올리고, 빈자리에 새 레플리카를 만든다. 지켜보다가 바라는 모습과 다르면 맞추는 것이니 [16장](/study/kubernetes/16-controllers)에서 본 컨트롤러의 일과 닮았다. 이렇게 특정한 프로그램을 돌보는 지식을 담은 컨트롤러를 **오퍼레이터**(operator)라고 한다. 어떻게 만드는지는 [59장](/study/kubernetes/59-operator)에서 보고, 여기서는 만들어진 것을 써 본다.

PostgreSQL을 맡는 오퍼레이터 가운데 CloudNativePG를 고른다.

```bash
kubectl apply --server-side -f https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/release-1.31/releases/cnpg-1.31.0.yaml
kubectl -n cnpg-system rollout status deployment/cnpg-controller-manager
```

```text
…
customresourcedefinition.apiextensions.k8s.io/clusters.postgresql.cnpg.io serverside-applied
…
deployment.apps/cnpg-controller-manager serverside-applied
…

deployment "cnpg-controller-manager" successfully rolled out
```

`cnpg-system` 네임스페이스에 오퍼레이터가 떴고, 클러스터에는 새로운 종류의 오브젝트가 여럿 생겼다. 보통의 `apply`는 넣은 파일을 애너테이션에 통째로 남기는데([15장](/study/kubernetes/15-kubectl-apply)), 이 가운데는 정의가 애너테이션에 담을 수 있는 262144바이트를 넘는 것이 있다. 그래서 [공식 문서가 시키는 대로](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/installation_upgrade.md) 서버 쪽 적용(`--server-side`)으로 넣었다. 이제 PostgreSQL을 바라는 대로 적는다.

```yaml
# farm-pg.yaml
apiVersion: postgresql.cnpg.io/v1
kind: Cluster                          # PostgreSQL 한 무리
metadata:
  name: farm-pg
spec:
  instances: 3                         # 프라이머리 하나와 레플리카 둘
  imageName: ghcr.io/cloudnative-pg/postgresql:18.7-minimal-trixie
  bootstrap:
    initdb:                            # 처음 만들 데이터베이스와 그 주인
      database: farm
      owner: farm
  storage:
    size: 1Gi                          # 파드마다 하나씩
  resources:
    requests:
      cpu: 50m
      memory: 192Mi
    limits:
      memory: 192Mi
```

`kind`가 `Cluster`라서 헷갈리기 쉬운데, 쿠버네티스 클러스터가 아니라 함께 움직이는 PostgreSQL 서버 한 무리를 가리킨다. `imageName`을 빼면 이 판의 오퍼레이터는 PostgreSQL 19를 띄우므로, 지금까지 쓴 18에 맞춰 적었다.

```bash
kubectl apply -f farm-pg.yaml
kubectl wait --for=condition=Ready cluster/farm-pg --timeout=5m
kubectl get cluster
kubectl get pods -L cnpg.io/instanceRole -o wide
```

```text
Warning: This cluster has no synchronous replication configured. A primary failure can cause data loss for transactions not yet replicated. Consider configuring .spec.postgresql.synchronous to protect against data loss.
cluster.postgresql.cnpg.io/farm-pg created

cluster.postgresql.cnpg.io/farm-pg condition met

NAME      AGE   INSTANCES   READY   STATUS                     PRIMARY
farm-pg   50s   3           3       Cluster in healthy state   farm-pg-1

NAME        READY   STATUS    …   IP            NODE              …   INSTANCEROLE
farm-pg-1   1/1     Running   …   10.244.1.8    saessak-worker2   …   primary
farm-pg-2   1/1     Running   …   10.244.2.60   saessak-worker    …   replica
farm-pg-3   1/1     Running   …   10.244.1.13   saessak-worker2   …   replica
```

이미지를 받아 둔 뒤라 1분이 걸리지 않았다. 하나가 먼저 떠서 데이터베이스를 만들고, 나머지 둘이 차례로 그것을 통째로 베껴 레플리카가 됐다. `-L`은 라벨을 칸으로 보여 달라는 옵션이다. 누가 프라이머리인지가 라벨에 적혀 있다. 맨 위의 경고는 잠시 뒤에 다시 본다.

23장의 스테이트풀셋과 닮았지만, 스테이트풀셋은 없다.

```bash
kubectl get statefulset
kubectl get pod farm-pg-1 -o jsonpath='{.metadata.ownerReferences[0].kind}{"\n"}'
kubectl get pvc -l cnpg.io/cluster=farm-pg
kubectl get service -l cnpg.io/cluster=farm-pg -o wide
```

```text
No resources found in farm namespace.

Cluster

NAME        STATUS   VOLUME                                     CAPACITY   …
farm-pg-1   Bound    pvc-f0ff0c5f-c007-4fd6-9baa-ac73a43fced5   1Gi        …
farm-pg-2   Bound    pvc-f14e106f-61cb-41f1-b4b9-ed94d08179ca   1Gi        …
farm-pg-3   Bound    pvc-571be99b-8eb4-4151-90e9-157f44670d7a   1Gi        …

NAME         TYPE        CLUSTER-IP      …   SELECTOR
farm-pg-r    ClusterIP   10.96.240.139   …   cnpg.io/cluster=farm-pg,cnpg.io/podRole=instance
farm-pg-ro   ClusterIP   10.96.77.99     …   cnpg.io/cluster=farm-pg,cnpg.io/instanceRole=replica
farm-pg-rw   ClusterIP   10.96.230.4     …   cnpg.io/cluster=farm-pg,cnpg.io/instanceRole=primary
```

23장의 farm-db가 남아 있다면 첫 출력에 그것만 나온다. 오퍼레이터는 파드와 PVC를 [직접 만들고 직접 돌본다](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/controller.md). 스테이트풀셋은 번호밖에 모르지만, 무엇을 먼저 바꾸고 누구를 나중에 끌지는 번호가 아니라 누가 프라이머리인지가 정하기 때문이다.

서비스 셋은 고르는 라벨이 다르다. `-rw`는 프라이머리만, `-ro`는 레플리카만 고르고, `-r`은 아무나 고른다. 쓰는 앱에게는 `farm-pg-rw`라는 이름 하나만 알려 주면 된다. 비밀번호는 오퍼레이터가 지어 `farm-pg-app`이라는 시크릿에 넣어 두었다.

![오퍼레이터가 Cluster를 지켜보며 파드 셋과 디스크를 돌보고, 프라이머리가 레플리카 둘에 변경을 보내는 구조](/images/study-kubernetes/42-operator-light.png)
![오퍼레이터가 Cluster를 지켜보며 파드 셋과 디스크를 돌보고, 프라이머리가 레플리카 둘에 변경을 보내는 구조](/images/study-kubernetes/42-operator-dark.png)

::: info farm-api를 붙여 보고 싶다면
5장에서 구운 farm-api는 여기에 접속하지 못한다. CloudNativePG는 접속을 TLS로 암호화하는데, 이미지에 든 `pg8000`과 `scramp`의 판이 서로 맞지 않아 TLS로 접속할 때 오류를 낸다. `requirements.txt`에 `scramp==1.4.18` 한 줄을 더해 다시 구우면 된다. 그런 다음 `DB_HOST`를 `farm-pg-rw`로, 비밀번호를 읽을 시크릿을 `farm-pg-app`으로 바꾼다.
:::

### 프라이머리를 지워 보면

그 새벽을 다시 만들어 볼 차례다. 끊기는 순간을 보려면 쉬지 않고 적는 것이 있어야 하니, 0.5초마다 작업 기록을 한 줄씩 넣는 파드를 띄운다.

::: details writer.yaml: 0.5초마다 한 줄씩 적는 파드
```yaml
# writer.yaml
apiVersion: v1
kind: Pod
metadata:
  name: writer
spec:
  terminationGracePeriodSeconds: 1       # 셸은 SIGTERM을 듣지 않으니 오래 기다리지 않는다
  containers:
    - name: writer
      image: postgres:18
      env:
        - name: PGHOST
          value: farm-pg-rw              # 프라이머리로 가는 서비스
        - name: PGUSER
          value: farm
        - name: PGDATABASE
          value: farm
        - name: PGPASSWORD
          valueFrom:
            secretKeyRef:
              name: farm-pg-app          # 오퍼레이터가 만든 시크릿
              key: password
        - name: PGCONNECT_TIMEOUT
          value: "1"
      command: [bash, -c]
      args:
        - |
          psql -qc "CREATE TABLE IF NOT EXISTS worklog (id serial PRIMARY KEY, body text)"
          for i in $(seq 1 100000); do
            if psql -qc "INSERT INTO worklog (body) VALUES ('work $i')" 2>/dev/null
            then echo "$(date +%T) work $i ok"
            else echo "$(date +%T) work $i FAILED"
            fi
            sleep 0.5
          done
```
:::

```bash
kubectl apply -f writer.yaml
kubectl wait --for=condition=Ready pod/writer --timeout=1m
kubectl exec farm-pg-2 -c postgres -- psql -d farm -c "SELECT count(*) FROM worklog"
kubectl exec farm-pg-2 -c postgres -- psql -d farm -c "INSERT INTO worklog (body) VALUES ('x')"
```

```text
pod/writer created

pod/writer condition met

 count
-------
    10
(1 row)

ERROR:  cannot execute INSERT in a read-only transaction
command terminated with exit code 1
```

레플리카인 2번에도 기록이 들어와 있다. 23장에서는 옆 파드가 표가 있는 줄도 몰랐던 것과 다르다. 그리고 레플리카는 쓰기를 받지 않는다. 이제 프라이머리인 1번을 지운다.

```bash
kubectl delete pod farm-pg-1
kubectl get pods -L cnpg.io/instanceRole
kubectl logs writer
```

```text
pod "farm-pg-1" deleted from farm namespace

NAME        READY   STATUS            RESTARTS   AGE   INSTANCEROLE
farm-pg-1   0/1     PodInitializing   0          2s
farm-pg-2   1/1     Running           0          48s   primary
farm-pg-3   1/1     Running           0          34s   replica
writer      1/1     Running           0          13s

…
13:07:50 work 15 ok
13:07:51 work 16 FAILED
13:07:53 work 17 FAILED
13:07:53 work 18 ok
13:07:54 work 19 ok
…
```

두 번 실패하고 이어졌다. 끊긴 시간은 2초 남짓이다. 그사이 오퍼레이터가 프라이머리가 사라진 것을 알아채고, 레플리카 둘 가운데 2번을 골라 올렸다. 1번은 자기 디스크로 다시 떠서 10여 초 뒤에 레플리카로 돌아왔다. 아무도 일어나지 않았다.

`writer`에는 손대지 않았는데 새 프라이머리를 찾아갔다. `farm-pg-rw`의 셀렉터도 그대로다. 바뀐 것은 라벨이다. 오퍼레이터가 `primary`를 2번으로 옮겨 붙이자, 라벨로 파드를 고르는 서비스가 저절로 2번을 가리켰다.

![지우기 전에는 farm-pg-rw가 1번을 고르고, 2초 뒤에는 primary 라벨이 옮겨 간 2번을 고르는 모습](/images/study-kubernetes/42-promote-light.png)
![지우기 전에는 farm-pg-rw가 1번을 고르고, 2초 뒤에는 primary 라벨이 옮겨 간 2번을 고르는 모습](/images/study-kubernetes/42-promote-dark.png)

걸리는 시간은 그때그때 다르다. 붐비는 날에는 7초가 걸리기도 했다. `writer`는 한 줄마다 새로 접속해서 저절로 이어졌지만, 연결을 오래 쥐고 있는 앱이라면 끊긴 연결을 버리고 다시 맺을 줄 알아야 한다.

### 예고 없이 굳으면

방금은 파드를 지운 것이라 프라이머리가 끝날 준비를 할 수 있었다. 남은 로그를 레플리카에 보내고 자리를 내놓은 다음 끝났다. 진짜 사고는 이렇게 점잖지 않다. 노드의 전원이 나가거나, 프로세스가 살아 있는 채로 굳어 버린다.

그래서 노드에 들어가 프라이머리의 컨테이너를 얼려 보았다. 프로세스는 그대로 있는데 아무 일도 하지 못하는 상태다. 두 번 해 보니 쓰기가 한 번은 1분쯤, 한 번은 1분 반쯤 끊겼다. 앞의 것은 kubelet이 컨테이너를 다시 띄워 같은 파드가 이어 갔고, 뒤의 것은 그사이 레플리카가 올라왔다. 어느 쪽이든 2초와는 거리가 멀다.

시간은 정말 죽었는지 가리는 데 든다. 밖에서 보면 굳은 것과 잠깐 느린 것이 같아 보이므로 프로브가 몇 번 이어서 실패할 때까지 기다린다. 그다음에는 프라이머리의 자리를 넘겨받아야 한다. 프라이머리는 지금 내가 맡고 있다는 표시를 몇 초마다 API 서버에 새로 적는데([13장](/study/kubernetes/13-cluster-components)의 컨트롤러 매니저가 쓰던 방식이다), 자리를 내놓지 않고 사라졌다면 그 표시가 [15초 동안 바뀌지 않는 것을 보고서야](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/failover.md) 다른 쪽이 가져간다. 서두르다 프라이머리가 둘이 되는 것보다 잠깐 멈추는 쪽을 고른 것이다. 둘이 되면 어떤 일이 생기는지는 데이터베이스 스터디 55장에 있다.

### 답한 기록을 잃지 않으려면

만들 때 나온 경고로 돌아가자. 동기 복제를 정하지 않아서, 프라이머리가 갑자기 죽으면 아직 건너가지 않은 기록을 잃을 수 있다고 했다. 기본은 비동기다. 프라이머리는 제 디스크에만 적으면 "됐다"고 답하고 레플리카에는 그 뒤에 보낸다. 그 사이에 죽으면 민지는 저장됐다는 답을 받았는데 기록은 어디에도 없다. 그런 일이 있으면 안 된다면 `spec` 아래에 네 줄을 더해 레플리카 하나가 받아 적을 때까지 기다리게 한다.

```yaml
  postgresql:
    synchronous:
      method: any
      number: 1              # 레플리카 하나가 받아 적으면 답한다
```

```bash
kubectl apply -f farm-pg.yaml
kubectl exec farm-pg-2 -c postgres -- psql -c "SELECT application_name, state, sync_state FROM pg_stat_replication"
```

```text
cluster.postgresql.cnpg.io/farm-pg configured

 application_name |   state   | sync_state
------------------+-----------+------------
 farm-pg-1        | streaming | quorum
 farm-pg-3        | streaming | quorum
(2 rows)
```

몇 초 뒤에 보면 `async`이던 `sync_state`가 `quorum`으로 바뀌어 있다. 둘 가운데 먼저 받아 적은 하나만 있으면 된다는 뜻이다. 대신 레플리카가 둘 다 멈추면 받아 적을 이가 없어 [쓰기도 멈춘다](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/replication.md). 답이 늦어지는 만큼과 잃을 수 있는 만큼을 견주는 이야기는 데이터베이스 스터디 55장이 맡는다.

### 오퍼레이터가 막아 주지 않는 것

이번에는 41장에서 본 사고다. 적기를 멈추고, 조건을 빠뜨린 `DELETE`를 프라이머리에서 친다.

```bash
kubectl delete pod writer
kubectl exec farm-pg-2 -c postgres -- psql -d farm -c "DELETE FROM worklog"
kubectl exec farm-pg-3 -c postgres -- psql -d farm -c "SELECT count(*) FROM worklog"
```

```text
pod "writer" deleted from farm namespace

DELETE 136

 count
-------
     0
(1 row)
```

건강한 레플리카일수록 빨리 따라 지운다. 여기서 돌아오려면 백업이 있어야 한다. CloudNativePG는 데이터를 통째로 뜬 것과 그 뒤의 로그를 S3 같은 객체 저장소에 계속 보내 두었다가, 원하는 시점까지 되살려 새 `Cluster`를 만들 수 있다. 다만 보낼 곳을 적어 주기 전에는 아무것도 하지 않는다. 이 기능은 [따로 까는 플러그인](https://cloudnative-pg.io/plugin-barman-cloud/)으로 옮겨 갔고, 안에 들어 있던 옛 방식은 1.32에서 사라진다. 날마다 `pg_dump`를 돌리는 크론잡으로는 뜬 시각으로만 돌아간다. 사고 직전으로 가려면 [로그를 이어 붙여야](/study/database/58-restore-pitr) 한다.

하나 더 조심할 것이 있다. 다 보았으니 치우면서 확인한다.

```bash
kubectl delete cluster farm-pg
kubectl get pvc -l cnpg.io/cluster=farm-pg
```

```text
cluster.postgresql.cnpg.io "farm-pg" deleted from farm namespace

No resources found in farm namespace.
```

디스크가 하나도 남지 않았다. 방금 지운 직후라면 `Terminating`이 잠깐 보이다 사라진다. 스테이트풀셋은 지워도 PVC를 남겼지만, 여기서는 PVC의 주인이 `Cluster`라 함께 지워진다. `standard` 클래스는 `Delete`라서 디스크의 내용까지 사라졌다. 정말 쓰는 데이터베이스라면 40장에서 권한 대로 `reclaimPolicy: Retain`인 클래스를 따로 두고, `spec.storage.storageClass`에 그 이름을 적는다.

오퍼레이터도 지운다.

```bash
kubectl delete -f https://raw.githubusercontent.com/cloudnative-pg/cloudnative-pg/release-1.31/releases/cnpg-1.31.0.yaml
```

## 3. 빠른 디스크와 옮겨 갈 수 있는 디스크

데이터베이스는 바꾼 내용을 확정할 때마다 로그를 디스크에 내려 적고, 적혔다는 답을 받은 다음에 "됐다"고 한다. 이 확정을 커밋(commit)이라고 한다. 디스크가 답하는 시간이 거의 그대로 커밋의 시간이 되는 것이다. 그래서 앱의 디스크로는 괜찮던 것이 데이터베이스에서는 답답할 수 있다.

클러스터에서 고를 수 있는 디스크는 크게 둘이다. 하나는 노드에 바로 꽂힌 로컬 디스크다. 가까워서 빠르고, 다른 서버와 나눠 쓰지 않아 속도가 고르다. 다른 하나는 네트워크 너머에 있는 디스크다. 노드가 죽어도 남아 다른 노드에 붙일 수 있지만, 오가는 시간이 들고 이웃이 바쁘면 속도가 흔들린다.

![노드가 죽으면 로컬 디스크는 새 레플리카가 데이터를 다시 베끼고, 네트워크 디스크는 떼어서 다른 노드에 붙이는 모습](/images/study-kubernetes/42-disks-light.png)
![노드가 죽으면 로컬 디스크는 새 레플리카가 데이터를 다시 베끼고, 네트워크 디스크는 떼어서 다른 노드에 붙이는 모습](/images/study-kubernetes/42-disks-dark.png)

혼자 도는 데이터베이스라면 왼쪽은 고를 수 없다. 노드와 함께 유일한 데이터가 사라진다. 레플리카가 다른 노드에 있으면 사정이 바뀐다. 데이터는 이미 여러 벌이므로 하나를 잃어도 남은 것에서 다시 베끼면 된다. 실은 앞 절의 `farm-pg`가 바로 이렇게 돌았다. `standard`가 노드의 폴더를 내주니 셋 다 로컬 디스크였다.

네트워크 디스크도 거저는 아니다. 40장과 41장에서 보았듯 죽은 노드에서 떼어 내는 데 시간이 걸리고, 가용 영역을 넘지 못하는 것이 많다. 그 영역이 통째로 멈추면 디스크는 멀쩡해도 붙일 노드가 없다.

CloudNativePG는 저장소에게 여러 벌 베껴 두게 하지 말고 [PostgreSQL이 복제하게 하라](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/architecture.md)고 권한다. 저장소가 세 벌씩 적고 데이터베이스도 셋을 두면 한 줄을 아홉 번 적는 셈이 된다. 읽고 쓰기가 아주 잦거나 데이터가 아주 크면 로컬 디스크가 [더 맞는다](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/storage.md)고도 적어 두었다. 다만 클수록 다시 베끼는 시간도 길어진다. 그동안은 레플리카가 하나 모자란 채로 버텨야 한다.

어느 쪽이든 이름만 보고 고르지 않는다. 디스크는 `fio`로, 데이터베이스는 PostgreSQL에 딸려 오는 `pgbench`로 재 보고 정한다.

## 4. 관리형 서비스와 견주기

오퍼레이터에 디스크까지 골랐으니 클러스터에서 돌리는 모습은 대강 그려졌다. 소라는 정하기 전에 다른 선택지를 옆에 놓았다. AWS의 RDS처럼 클라우드 회사가 데이터베이스를 통째로 돌봐 주는 관리형 서비스다. 1절의 네 가지 일을 누가 맡는지 견주어 보면 차이가 드러난다.

| 할 일 | 스테이트풀셋 | 오퍼레이터 | 관리형 |
|---|---|---|---|
| 복제 맺기 | 나 | 오퍼레이터 | 서비스 |
| 승격 | 나 | 오퍼레이터 | 서비스 |
| 백업 뜨기 | 나 | 정해 주면 한다 | 기본으로 켜짐 |
| 되살리기 연습 | 나 | 나 | 나 |
| 판 올리기 | 나 | 내가 시작한다 | 내가 때를 고른다 |
| 노드와 디스크 | 나 | 나 | 서비스 |
| 오퍼레이터 돌보기 | 없음 | 나 | 없음 |

가운데 열이 가장 어중간하다. 새벽의 승격은 맡겼지만, 노드와 디스크는 그대로 내 몫이고 돌볼 것이 하나 더 늘었다. 오퍼레이터가 고장 나면 데이터베이스는 돌아도 승격해 줄 이가 없다. 그럴 때 고칠 사람은 PostgreSQL과 쿠버네티스를 둘 다 알아야 한다. 되살리기 연습은 어느 열에서도 넘길 수 없다.

그래서 이 순서로 묻는다. 공식 문서에 있는 것은 아니고 글쓴이가 정리한 것이다.

1. 새벽에 데이터베이스가 멈추면 고칠 사람이 있는가.
2. 쓰고 있는 클라우드에 관리형이 있는가.
3. 관리형으로는 안 되는 것이 있는가. PostgreSQL에 끼워 쓰는 [확장 기능이 목록에 없거나](https://docs.aws.amazon.com/AmazonRDS/latest/PostgreSQLReleaseNotes/postgresql-extensions.html), 데이터를 회사 밖에 둘 수 없거나, 데이터베이스가 수십 개라 값이 감당되지 않는 경우가 그렇다.
4. 디스크와 백업에서 데이터베이스를 되살려 본 적이 있는가.

첫째가 "없다"이고 둘째가 "있다"면 거기서 끝난다. 관리형을 쓴다. 셋째에서 분명한 까닭이 나와야 클러스터를 생각하고, 그때도 넷째에 "있다"고 답할 수 있을 때까지는 손님의 데이터를 올리지 않는다.

거꾸로 클러스터가 잘 맞는 자리도 있다. 개발자마다 하나씩 띄웠다 지우는 시험용 데이터베이스는 매니페스트 한 장으로 끝나니 편하다. 잃어도 다시 만들면 되는 데이터라면 위의 물음도 필요 없다. 데이터베이스를 전담하는 팀이 있어 같은 방식으로 수십 개를 돌리는 회사도 그렇다.

새싹농장에서 새벽에 일어나 데이터베이스를 고칠 사람은 소라 하나뿐이고, 소라가 쉬는 날에는 아무도 없다. 첫 물음에서 답이 나왔다. 농장주의 기록은 관리형에 두고, 앱에게는 [33장](/study/kubernetes/33-nodeport-loadbalancer)에서 본 ExternalName으로 이름을 이어 준다. 38장처럼 나가는 길을 막아 두었다면 데이터베이스가 있는 주소의 범위를 `ipBlock`에 적고 5432번을 연다. `farm-db`는 이 스터디에서 배우는 동안만 쓴다.

## 5. 그래도 띄운다면

사정이 있어 클러스터에 두기로 했다면, 손님의 데이터를 넣기 전에 다음을 하나씩 확인한다.

1. 백업이 클러스터 밖으로 나가고 있는가. 그것으로 빈 곳에 되살려 보고 걸린 시간을 적어 둔다. 해 보지 않은 되살리기는 [없는 것과 같다](/study/database/58-restore-pitr).
2. 셋이 저마다 다른 노드에 있는가. 2절의 출력을 다시 보면 1번과 3번이 같은 `saessak-worker2`에 떴다. 그 노드가 죽으면 둘을 한꺼번에 잃는다. 오퍼레이터의 기본은 [되도록 나누라는 것](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/scheduling.md)이라 노드가 모자라면 겹친다. `spec.affinity.podAntiAffinityType`을 `required`로 바꾸고, 클라우드라면 가용 영역 셋에 하나씩 둔다([27장](/study/kubernetes/27-taints-spread)).
3. 다른 앱에 밀려나지 않는가. 메모리는 요청과 한도를 같게 두고([25장](/study/kubernetes/25-requests-limits)), 데이터베이스만 앉는 노드를 테인트로 갈라 둔다.
4. 디스크가 찰 때를 대비했는가. 남은 자리에 알림을 걸고, 늘릴 수 있는 클래스인지 본다. 지울 때 디스크가 남는 `Retain`인지도 함께 본다.
5. 노드를 비워도 멈추지 않는가. 오퍼레이터는 [PodDisruptionBudget](/study/kubernetes/28-priority-eviction)을 알아서 만든다. 프라이머리가 있는 노드를 비우는 연습은 한낮에 사람이 보고 있을 때 해 본다.
6. 앱이 다시 접속하는가. 프라이머리를 일부러 지워 보고, 앱에서 오류가 얼마나 이어지는지 잰다.
7. 셋의 판이 서로 맞는가. 오퍼레이터마다 [지원하는 쿠버네티스와 PostgreSQL의 판](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/supported_releases.md)이 정해져 있다. 1.31은 쿠버네티스 1.35부터 1.37까지다. 클러스터의 판을 올리기 전에 오퍼레이터부터 본다([49장](/study/kubernetes/49-upgrade-drain)).
8. 복제가 얼마나 늦는지 보고 있는가. 레플리카가 한 시간 뒤처져 있으면 승격은 한 시간을 잃는 일이 된다.

여덟 가지를 다 채우는 데 드는 시간이 관리형 서비스의 값이라고 보면, 비싼지 싼지 가늠하기 쉽다.

::: tip 핵심 정리
- 스테이트풀셋은 이름과 디스크만 준다. 복제, 승격, 백업, 판 올리기는 따로 맡을 이가 있어야 한다.
- 오퍼레이터는 누가 프라이머리인지 알고 움직인다. CloudNativePG는 스테이트풀셋을 쓰지 않고 파드와 PVC를 직접 다룬다.
- 앱은 `-rw` 서비스로 접속한다. 승격하면 라벨이 옮겨 가고 서비스가 따라간다. 파드를 지웠을 때는 몇 초, 예고 없이 굳었을 때는 1분 넘게 끊길 수 있다.
- 레플리카는 지운 것도 따라 지운다. `Cluster`를 지우면 디스크도 함께 지워진다. 백업은 클러스터 밖에 둔다.
- 데이터베이스가 복제한다면 로컬 디스크도 고를 수 있다. 혼자 도는 데이터베이스는 노드 밖의 디스크에 둔다.
- 관리형 서비스를 먼저 본다. 클러스터에 둘 분명한 까닭이 있고 되살려 본 적이 있을 때만 직접 돌린다.
:::

## 문제로 확인하기

::: quiz 확인
새 앱을 올렸더니 목록은 잘 보이는데 저장만 모두 실패한다. 무엇을 고쳐야 하는가?

```text
NAME        READY   STATUS    …   INSTANCEROLE
shop-pg-1   1/1     Running   …   replica
shop-pg-2   1/1     Running   …   replica
shop-pg-3   1/1     Running   …   primary

ERROR:  cannot execute INSERT in a read-only transaction
```

1. 프라이머리가 1번이 되도록 3번을 지운다
2. 앱의 접속 주소를 `shop-pg-ro`에서 `shop-pg-rw`로 바꾼다
3. 앱의 접속 주소를 `shop-pg-3`으로 적는다
4. 레플리카가 쓰기를 받도록 동기 복제를 켠다

답: 2

읽기는 되고 쓰기만 안 되는 것은 레플리카에 접속했다는 뜻이다. `-ro` 서비스는 레플리카만 고른다. `-rw`로 바꾸면 라벨이 `primary`인 파드로 간다.

지금의 프라이머리를 콕 집어 적으면 당장은 되지만, 다음 승격 때 같은 오류가 돌아온다. 번호가 1이어야 프라이머리인 것도 아니다. 동기 복제는 프라이머리가 언제 답할지를 정할 뿐 레플리카에 쓰기를 열어 주지 않는다.
:::

::: quiz 확인
CloudNativePG로 인스턴스 셋을 동기 복제로 돌리고, 새벽 세 시의 백업과 그 뒤의 로그를 객체 저장소에 보관한다. 오후 두 시에 누군가 `DELETE FROM worklog`를 쳤고 10분 뒤에 알아챘다. 어떻게 되돌리는가?

1. 아직 따라 지우지 않은 레플리카를 골라 승격한다
2. 프라이머리 파드를 지워 레플리카가 이어받게 한다
3. 백업에 로그를 오후 두 시 직전까지 이어 붙여 새 `Cluster`로 되살린다
4. 레플리카의 PVC를 지워 데이터를 다시 베끼게 한다

답: 3

레플리카는 10분이 아니라 거의 그 순간에 따라 지웠다. 동기 복제라면 더욱 그렇다. 승격하든 다시 베끼든 이미 지워진 데이터가 이어질 뿐이다. 지우기 직전으로 돌아가려면 새벽의 백업을 풀고 그 뒤의 로그를 사고 직전까지 따라가야 한다. 되살린 새 `Cluster`에서 잃은 기록을 꺼내 옮긴다.
:::

::: quiz 확인
`standard` 클래스(`RECLAIMPOLICY`는 `Delete`)로 띄운 시험용 PostgreSQL이 있다. 인스턴스는 셋이다. 개발자가 스테이트풀셋 때처럼 디스크는 남으려니 하고 `kubectl delete cluster test-pg`를 쳤다. 몇 분 뒤 이 데이터베이스의 PVC는 몇 개 남아 있는가?

답: 0 | 0개 | 없다 | 없음 | 영

CloudNativePG가 만든 PVC의 주인은 `Cluster`다. 주인을 지우면 16장의 가비지 컬렉터가 딸린 것을 모두 지운다. 클래스가 `Delete`이니 디스크의 내용도 함께 사라진다. 셋이라고 답했다면 23장의 스테이트풀셋을 떠올린 것이다. 그쪽은 PVC를 일부러 남긴다.
:::

## 다음 챕터

[누구인가, 무엇을 할 수 있나: 인증과 RBAC](/study/kubernetes/43-auth-rbac)에서는 누가 이런 명령을 칠 수 있는지를 다룬다. `kubectl delete` 한 줄에 디스크까지 사라지는 것을 보았으니, 개발자에게 어디까지 허락할지 정할 때가 됐다.
