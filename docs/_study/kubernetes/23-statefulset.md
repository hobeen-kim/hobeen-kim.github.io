---
title: "스테이트풀셋: 이름이 있는 파드"
description: "디플로이먼트로 띄운 데이터베이스는 파드가 바뀔 때마다 기록을 잃는다. 번호가 붙은 이름, 저마다의 주소, 저마다의 디스크를 하나씩 더해 가며 파드를 지워도 기록이 남는 farm-db를 만든다."
date: 2026-12-24
tags: [쿠버네티스, 스테이트풀셋, 헤드리스 서비스, PVC, PostgreSQL]
prev: /study/kubernetes/22-daemonset
next: /study/kubernetes/24-job-cronjob
---

# 스테이트풀셋: 이름이 있는 파드

## 면접 질문

::: details Q1. (기본) 스테이트풀셋은 디플로이먼트와 무엇이 다른가?
디플로이먼트의 파드는 서로 바꿔 써도 되는 것들이고, 스테이트풀셋의 파드는 저마다 누구인지가 정해져 있다. 이름이 `farm-db-0`, `farm-db-1`처럼 번호로 고정되어 다시 만들어져도 같은 이름을 쓴다. 그 이름으로 된 주소가 있고, 그 이름에 묶인 디스크가 있어서 새 파드가 옛 파드의 데이터를 이어받는다. 띄우고 줄이고 바꾸는 순서도 번호를 따른다. 데이터베이스처럼 데이터를 저마다 들고 있는 프로그램에 쓴다.
:::

::: details Q2. (기본) 헤드리스 서비스는 무엇이고 스테이트풀셋에 왜 필요한가?
`clusterIP: None`이라고 적어 대표 주소를 두지 않는 서비스다. 보통 서비스의 이름을 물으면 대표 주소 하나가 나오고, 연결할 때마다 뒤의 파드 가운데 하나로 넘어간다. 헤드리스 서비스의 이름을 물으면 파드들의 주소가 그대로 나온다. 스테이트풀셋과 함께 쓰면 `farm-db-0.farm-db`처럼 파드마다 이름이 생겨서, 원본 데이터베이스 하나를 콕 집어 부를 수 있다.
:::

::: details Q3. (기본) 스테이트풀셋의 파드 수를 줄이거나 스테이트풀셋을 지우면 디스크는 어떻게 되는가?
그대로 남는다. 디스크를 달라는 신청서인 PVC는 기본 설정에서 스테이트풀셋과 함께 지워지지 않는다. 그래서 수를 다시 늘리면 새 파드가 옛 디스크를 찾아가 예전 데이터를 그대로 본다. 정말 버리려면 PVC를 따로 지워야 하고, 클라우드에서는 지우지 않은 디스크의 값이 계속 나간다. `persistentVolumeClaimRetentionPolicy`를 `Delete`로 두면 함께 지워지게 할 수 있다.
:::

::: details Q4. (심화) PostgreSQL을 스테이트풀셋으로 셋 띄우면 데이터가 셋으로 복제되는가?
되지 않는다. 스테이트풀셋은 이름과 디스크가 따로인 PostgreSQL을 셋 띄워 줄 뿐이고, 셋은 서로를 모르는 별개의 데이터베이스다. 원본의 내용을 나머지가 따라 받게 하고, 원본이 죽었을 때 다른 하나를 원본으로 올리는 일은 PostgreSQL의 설정과 그것을 돌보는 프로그램이 해야 한다. 쿠버네티스에서는 보통 데이터베이스 오퍼레이터가 이 일을 맡는다.
:::

::: details Q5. (심화) 스테이트풀셋에 잘못된 판을 올렸다가 매니페스트를 되돌렸는데도 고장 난 파드가 그대로다. 왜 그런가?
스테이트풀셋은 기본 설정에서 파드를 하나씩 바꾸고, 바꾼 파드가 준비될 때까지 기다린다. 고장 난 파드는 영영 준비되지 않으므로 틀을 되돌려도 기다림이 끝나지 않는다. 문서에 적혀 있는 알려진 문제다. 매니페스트를 바로잡은 다음 고장 난 파드를 직접 지우면, 바로잡은 틀로 다시 만들어지고 롤아웃이 이어진다.
:::

::: details Q6. (심화) 노드가 갑자기 꺼지면 스테이트풀셋의 파드는 곧바로 다른 노드에서 뜨는가?
뜨지 않는다. 밖에서는 노드가 꺼졌는지 연락만 끊겼는지 알 수 없다. 옛 파드가 살아 있는데 같은 이름의 파드를 또 띄우면 둘이 같은 디스크에 쓸 수 있으므로, 옛 파드가 끝났다는 것이 확인될 때까지 새로 만들지 않는다. 사람이 노드가 정말 꺼진 것을 확인하고 노드 오브젝트를 지워 주면 풀린다. 디스크가 그 노드 안에만 있는 것이라면 그래도 다른 노드에서는 뜨지 못한다.
:::

::: info 학습 목표
- 디플로이먼트로 데이터베이스를 띄우면 무엇을 잃는지 설명할 수 있다.
- 스테이트풀셋과 헤드리스 서비스를 적고, 파드 하나를 이름으로 부를 수 있다.
- 파드를 지우고, 줄이고, 다시 늘렸을 때 어느 디스크가 붙는지 말할 수 있다.
- 스테이트풀셋이 해 주는 일과 데이터베이스가 스스로 해야 하는 일을 가를 수 있다.
- 멈춘 롤아웃을 풀고, 남은 디스크를 정리할 수 있다.
:::

::: tip 시작하기 전에
[21장](/study/kubernetes/21-configmap-secret)에서 만든 시크릿 `farm-db`를 쓴다. `kubectl get secret farm-db`에 나오지 않으면 `kubectl create secret generic farm-db --from-literal=password=change-me-please`로 만든다.
:::

farm-api와 farm-web은 클러스터로 옮겼지만 작업 기록을 담는 farm-db는 아직 옛 서버의 컴포즈에 남아 있다. 그 서버가 또 멈추면 앱이 셋이든 넷이든 소용이 없다. 소라는 데이터베이스도 옮겨 보기로 했다.

먼저 밝혀 둘 것이 있다. 여기서 띄우는 farm-db는 배우려고 띄우는 것이다. 농장주의 진짜 기록을 클러스터에 맡길지, 맡긴다면 어떻게 할지는 [42장](/study/kubernetes/42-database-on-k8s)에서 따로 따진다.

## 1. 디플로이먼트로 DB를 띄우면

지금까지 하던 대로 디플로이먼트로 적어 본다. 이미지는 8장에서 쓴 PostgreSQL 18이다.

```yaml
# farm-db.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-db
spec:
  replicas: 1
  selector:
    matchLabels:
      app: farm-db
  template:
    metadata:
      labels:
        app: farm-db
    spec:
      containers:
        - name: db
          image: postgres:18
          env:
            - name: POSTGRES_USER
              value: farm
            - name: POSTGRES_PASSWORD
              valueFrom:
                secretKeyRef:              # 21장에서 만든 시크릿
                  name: farm-db
                  key: password
          readinessProbe:                  # 접속을 받으면 준비된 것이다
            exec:
              command: [pg_isready, -h, 127.0.0.1, -U, farm]
            periodSeconds: 5
```

`pg_isready`는 이미지에 들어 있는 작은 도구로, 데이터베이스가 접속을 받는지만 묻는다. 띄운 다음 같은 이미지에 든 `psql`로 표를 하나 만들고 한 줄을 적는다.

```bash
kubectl apply -f farm-db.yaml
kubectl rollout status deployment/farm-db
kubectl get pods -l app=farm-db
kubectl exec deployment/farm-db -- psql -U farm -c "CREATE TABLE note (body text)" -c "INSERT INTO note VALUES ('seeding')"
```

```text
deployment.apps/farm-db created

…
deployment "farm-db" successfully rolled out

NAME                       READY   STATUS    RESTARTS   AGE
farm-db-79bb894ffc-5gm7s   1/1     Running   0          7s

CREATE TABLE
INSERT 0 1
```

잘 도는 것 같다. 이제 파드를 지워 본다. 노드가 죽거나 판을 바꿀 때도 똑같이 파드가 새로 만들어지니, 언젠가 꼭 겪을 일이다.

```bash
kubectl delete pod farm-db-79bb894ffc-5gm7s
kubectl rollout status deployment/farm-db
kubectl get pods -l app=farm-db
kubectl exec deployment/farm-db -- psql -U farm -c "SELECT * FROM note"
```

```text
pod "farm-db-79bb894ffc-5gm7s" deleted from farm namespace

…
deployment "farm-db" successfully rolled out

NAME                       READY   STATUS    RESTARTS   AGE
farm-db-79bb894ffc-9cz7v   1/1     Running   0          8s

ERROR:  relation "note" does not exist
LINE 1: SELECT * FROM note
                      ^
command terminated with exit code 1
```

적어 둔 줄만 없어진 것이 아니라 표까지 없다. 새 파드가 빈 폴더에서 데이터베이스를 처음부터 만들었기 때문이다. 8장에서 컨테이너를 다시 만들었다가 겪은 일이 그대로 되살아났다. 그때는 볼륨을 붙여 막았다.

이름도 바뀌었다. farm-api라면 신경 쓸 일이 아니다. 셋 가운데 누가 답하든 같은 답을 하니 이름이 무엇이든 상관없었다. 데이터베이스는 그렇지 않다. 기록을 들고 있는 파드와 갓 태어난 빈 파드는 같은 틀에서 나왔어도 서로 바꿔 쓸 수 없다.

그러니 데이터베이스의 파드에는 세 가지가 있어야 한다. 새로 만들어져도 그대로인 이름, 그 이름으로 찾아가는 주소, 그 이름에 묶인 디스크다. 이 셋을 챙겨 주는 것이 **스테이트풀셋**(StatefulSet)이다. 상태(state), 곧 저마다 들고 있는 데이터가 있는 파드를 돌본다는 뜻이다. 하나씩 더해 가며 본다.

## 2. 고정된 이름과 순서

파일에서 고칠 곳은 두 줄이다. `kind`의 `Deployment`를 `StatefulSet`으로 바꾸고, `replicas` 위에 `serviceName: farm-db`를 더한다. `serviceName`은 파드의 주소를 맡을 서비스의 이름인데, 3절에서 만든다. `kind`가 바뀌면 다른 오브젝트가 되므로 앞의 디플로이먼트는 지우고 넣는다.

```bash
kubectl delete deployment farm-db
kubectl apply -f farm-db.yaml
kubectl rollout status statefulset/farm-db
kubectl get pods -l app=farm-db -o wide
```

```text
deployment.apps "farm-db" deleted from farm namespace

statefulset.apps/farm-db created

Waiting for 1 pods to be ready...
partitioned roll out complete: 1 new pods have been updated...

NAME        READY   STATUS    …   AGE   IP             NODE              …
farm-db-0   1/1     Running   …   6s    10.244.1.141   saessak-worker2   …
```

파드의 이름이 짧아졌다. 뒤섞인 글자 대신 0번이라는 번호가 붙었다. 지우면 어떻게 되는지 본다.

```bash
kubectl delete pod farm-db-0
kubectl rollout status statefulset/farm-db
kubectl get pods -l app=farm-db -o wide
```

```text
pod "farm-db-0" deleted from farm namespace

…

NAME        READY   STATUS    …   AGE   IP             NODE              …
farm-db-0   1/1     Running   …   8s    10.244.1.145   saessak-worker2   …
```

이름이 그대로다. 나이가 8초이고 IP 주소도 바뀌었으니 되살아난 것이 아니라 새로 만든 파드인데, 빈자리의 이름을 그대로 물려받았다.

### 0번부터 차례로

`replicas`를 3으로 고쳐 넣는다. 새 창에서 `kubectl get pods -l app=farm-db --watch`를 먼저 띄워 두면 순서가 보인다.

```text
NAME        READY   STATUS              RESTARTS   AGE
farm-db-0   1/1     Running             0          8s
farm-db-1   0/1     Pending             0          0s
farm-db-1   0/1     ContainerCreating   0          0s
farm-db-1   0/1     Running             0          0s
farm-db-1   1/1     Running             0          16s
farm-db-2   0/1     Pending             0          0s
farm-db-2   0/1     ContainerCreating   0          0s
farm-db-2   0/1     Running             0          1s
farm-db-2   1/1     Running             0          7s
```

되풀이되는 줄은 덜어 냈다. 디플로이먼트라면 둘을 한꺼번에 만들었을 것이다. 여기서는 1번의 `READY`가 `1/1`이 된 다음에야 2번이 생긴다. 줄일 때는 거꾸로 끝 번호부터 하나씩 지운다.

![띄울 때는 0번부터 2번으로, 줄이거나 판을 바꿀 때는 2번부터 0번으로 가는 순서](/images/study-kubernetes/23-order-light.png)
![띄울 때는 0번부터 2번으로, 줄이거나 판을 바꿀 때는 2번부터 0번으로 가는 순서](/images/study-kubernetes/23-order-dark.png)

여럿이 무리를 이루는 프로그램에는 이 순서가 도움이 된다. 데이터베이스라면 0번을 원본으로 삼고, 1번과 2번은 이미 떠 있는 0번에게서 내용을 받아 시작하게 짤 수 있다. 줄일 때는 원본인 0번이 끝까지 남는다. 순서가 필요 없는 프로그램이라면 `podManagementPolicy: Parallel`을 적어 한꺼번에 띄운다.

## 3. 저마다의 주소

이름은 생겼지만 그 이름으로 부를 수는 아직 없다. farm-api에게 데이터베이스의 자리를 알려 주려면 주소가 있어야 하고, 파드의 IP는 방금 보았듯 새로 뜰 때마다 바뀐다.

12장에서는 서비스를 앞에 두어 이 문제를 풀었다. 그런데 그때의 서비스는 연결할 때마다 뒤의 파드 가운데 하나를 무작위로 골랐다. farm-db에는 이것이 독이 된다. 셋이 같은 내용을 들고 있는지 확인해 보자.

```bash
kubectl exec farm-db-0 -- psql -U farm -c "CREATE TABLE note (body text)" -c "INSERT INTO note VALUES ('seeding')"
kubectl exec farm-db-1 -- psql -U farm -c "SELECT * FROM note"
```

```text
CREATE TABLE
INSERT 0 1

ERROR:  relation "note" does not exist
LINE 1: SELECT * FROM note
                      ^
command terminated with exit code 1
```

0번에 적은 것을 1번은 모른다. 스테이트풀셋은 이름이 다른 PostgreSQL을 셋 띄웠을 뿐이고, 셋은 서로를 모르는 별개의 데이터베이스다. 원본의 내용을 나머지가 계속 받아 가게 하는 것을 복제라고 한다. 원본이 죽었을 때 다른 하나를 원본으로 올리는 일은 승격이다. 둘 다 스테이트풀셋이 해 주지 않는다. PostgreSQL을 그렇게 설정하고 지켜보는 일이 따로 있고, 그 이야기는 42장으로 미룬다.

복제가 되어 있더라도 사정은 비슷하다. 쓰기는 원본만 받을 수 있으므로 아무 파드에나 연결되면 안 된다. 셋 가운데 하나를 콕 집어 부를 방법이 필요하다.

### 헤드리스 서비스

`farm-db.yaml`의 맨 앞에 서비스를 하나 더한다. 이번에는 파일의 끝이 아니라 앞이다. 파드의 주소를 맡을 서비스를 스테이트풀셋보다 먼저 만들기 위해서다.

```yaml
apiVersion: v1
kind: Service
metadata:
  name: farm-db            # serviceName에 적은 이름
spec:
  clusterIP: None          # 대표 주소를 두지 않는다
  selector:
    app: farm-db
  ports:
    - port: 5432
---
```

12장의 서비스와 크게 다른 것은 `clusterIP: None` 한 줄이다. 보통 서비스는 대표 주소를 하나 갖고, 거기로 온 연결을 뒤의 파드로 넘긴다. 이 줄을 적으면 대표 주소가 없어지고 넘겨주는 일도 없어진다. 남는 것은 이름뿐이다. 대표가 없다고 해서 **헤드리스 서비스**(headless service)라고 부른다. 그 이름을 물으면 무엇이 나오는지, 클러스터 안의 farm-api에서 물어본다.

```bash
kubectl apply -f farm-db.yaml
kubectl get pods -l app=farm-db -o wide
kubectl exec deployment/farm-api -- nslookup farm-db.farm.svc.cluster.local
```

```text
service/farm-db created
statefulset.apps/farm-db unchanged

NAME        READY   STATUS    …   IP             NODE              …
farm-db-0   1/1     Running   …   10.244.1.145   saessak-worker2   …
farm-db-1   1/1     Running   …   10.244.2.93    saessak-worker    …
farm-db-2   1/1     Running   …   10.244.1.149   saessak-worker2   …

…
Name:	farm-db.farm.svc.cluster.local
Address: 10.244.2.93
Name:	farm-db.farm.svc.cluster.local
Address: 10.244.1.145
Name:	farm-db.farm.svc.cluster.local
Address: 10.244.1.149
```

`nslookup`은 이름을 주소로 바꿔 보는 도구다. 서비스의 이름 하나를 물었는데 파드 셋의 주소가 모두 나왔다. 이름 뒤에 붙은 `farm.svc.cluster.local`은 `farm` 네임스페이스의 서비스라는 뜻이고, 같은 네임스페이스 안에서는 `farm-db`라고만 불러도 된다([35장](/study/kubernetes/35-cluster-dns)). 이번에는 그 앞에 파드의 이름을 붙여 묻는다.

```bash
kubectl exec deployment/farm-api -- nslookup farm-db-1.farm-db.farm.svc.cluster.local
```

```text
…
Name:	farm-db-1.farm-db.farm.svc.cluster.local
Address: 10.244.2.93
```

1번의 주소 하나만 나온다. 파드가 새로 떠서 IP가 바뀌어도 이 이름은 새 주소를 가리킨다.

![farm-db라는 이름은 파드 셋의 주소로, farm-db-1.farm-db라는 이름은 1번 파드의 주소로 이어지는 모습](/images/study-kubernetes/23-headless-names-light.png)
![farm-db라는 이름은 파드 셋의 주소로, farm-db-1.farm-db라는 이름은 1번 파드의 주소로 이어지는 모습](/images/study-kubernetes/23-headless-names-dark.png)

그러니 farm-api에게는 `farm-db-0.farm-db`라고 알려 주면 된다. 앞이 파드의 이름, 뒤가 서비스의 이름이다. 디플로이먼트의 파드에는 이런 이름이 생기지 않는다.

한 가지만 조심한다. 헤드리스 서비스는 이름을 주소로 바꿔 줄 뿐 연결에 끼어들지 않으므로, 포트를 바꿔 주지도 않는다. 12장처럼 `port: 80`, `targetPort: 8080`으로 적어도 80번으로는 접속되지 않는다. 늘 파드가 연 포트로 부른다([32장](/study/kubernetes/32-service)).

## 4. 저마다의 디스크

이름과 주소가 생겼어도 데이터는 여전히 파드와 함께 사라진다. 디스크를 붙일 차례다. 그런데 디스크 하나를 마련해 1절의 디플로이먼트에 붙이는 것으로는 안 될까.

해 보면 더 나쁜 일이 생긴다. 디플로이먼트의 틀은 하나뿐이라, 틀에 디스크를 적으면 모든 파드가 같은 디스크를 쓴다. 그렇게 해 놓고 파드를 둘로 늘려 보았더니 둘 다 멀쩡히 떠서 `1/1`이 됐다. 하지만 한쪽에 만든 `note` 표가 다른 쪽에서는 보이지 않았다. 다른 쪽에도 표를 하나 만들어 기록을 적은 다음, 둘을 모두 내리고 하나만 다시 띄웠다. `note`는 통째로 사라지고 없었다. 두 데이터베이스가 서로 있는 줄도 모르고 같은 파일을 덮어쓴 것이다.

파드마다 자기 디스크가 있어야 한다. 그래서 스테이트풀셋에는 파드의 틀 말고 디스크의 틀을 적는 칸이 하나 더 있다. `farm-db.yaml`의 끝에 이어 적는다.

```yaml
          volumeMounts:
            - name: data
              mountPath: /var/lib/postgresql     # 8장에서 붙인 그 자리
  volumeClaimTemplates:                          # 디스크를 찍어 낼 틀
    - metadata:
        name: data
      spec:
        accessModes: [ReadWriteOnce]             # 노드 하나에 붙는 디스크
        resources:
          requests:
            storage: 1Gi                         # 크기
```

위의 세 줄은 컨테이너의 어느 폴더에 붙일지이고, `volumeClaimTemplates`부터가 새로 나온 것이다. 이름을 풀면 볼륨 신청서의 틀이다. 디스크가 필요할 때 이만한 것을 달라고 적어 내는 신청서를 **PVC**(PersistentVolumeClaim)라고 한다. 신청서를 받아 디스크를 만들어 주는 쪽의 이야기는 [40장](/study/kubernetes/40-pv-pvc)에서 하고, 여기서는 파드마다 신청서가 한 장씩 나온다는 것만 본다.

```bash
kubectl apply -f farm-db.yaml
```

```text
service/farm-db unchanged
The StatefulSet "farm-db" is invalid: spec.volumeClaimTemplates: Invalid value: …: field is immutable
```

거절당했다. 디스크의 틀은 만든 뒤에 바꿀 수 없는 칸이다. `serviceName`도 그렇다. 파드의 수, 파드의 틀, 바꾸는 방식 같은 것만 고칠 수 있다. 아직 잃을 것이 없으니 지우고 다시 만든다. 그 김에 `replicas`도 1로 되돌린다. 복제하지 않는 데이터베이스가 셋 있어 봐야 쓸 데가 없다.

```bash
kubectl delete statefulset farm-db
kubectl apply -f farm-db.yaml
kubectl rollout status statefulset/farm-db
kubectl get pvc
```

```text
statefulset.apps "farm-db" deleted from farm namespace

service/farm-db unchanged
statefulset.apps/farm-db created

…

NAME             STATUS   VOLUME                                     CAPACITY   ACCESS MODES   …
data-farm-db-0   Bound    pvc-2b67edbc-5187-41d1-bb2d-587d328729b6   1Gi        RWO            …
```

`data-farm-db-0`이라는 신청서가 생겼고, `Bound`이니 디스크를 받았다. 이름은 디스크의 틀 `data`에 파드의 이름 `farm-db-0`을 이은 것이다. 스테이트풀셋과 디스크를 잇는 것은 이 이름뿐이다. 0번 파드는 언제 새로 만들어지든 `data-farm-db-0`을 찾아간다.

### 파드를 지워도 남는가

farm-api를 이 데이터베이스에 연결해서 확인한다. 21장에서 `farm-api.yaml`의 `env`에 비밀번호를 넣어 두었다. 그 옆에 데이터베이스의 자리를 더한다.

```yaml
            - name: DB_HOST
              value: farm-db-0.farm-db       # 0번 파드를 콕 집어서
```

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- 'http://farm-api/worklogs?add=seeding'
kubectl exec deployment/farm-api -- wget -qO- 'http://farm-api/worklogs?add=watering'
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

…
deployment "farm-api" successfully rolled out

[{"id": 1, "body": "seeding"}]

[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
```

작업 기록 두 건이 들어갔다. 1절에서 모든 것을 잃었던 그 일을 다시 해 본다.

```bash
kubectl delete pod farm-db-0
kubectl rollout status statefulset/farm-db
kubectl get pods -l app=farm-db -o wide
kubectl exec deployment/farm-api -- wget -qO- http://farm-api/worklogs
```

```text
pod "farm-db-0" deleted from farm namespace

…

NAME        READY   STATUS    …   AGE   IP             NODE              …
farm-db-0   1/1     Running   …   5s    10.244.1.172   saessak-worker2   …

[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
```

파드는 새것이고 주소도 바뀌었는데 기록이 그대로다. farm-api에는 손대지 않았다. 이름이 새 주소를 가리켰고, 새 파드는 같은 이름의 디스크를 찾아갔다.

![디플로이먼트의 새 파드는 빈 데이터베이스로 시작하고, 스테이트풀셋의 새 파드는 같은 디스크를 다시 붙이는 모습](/images/study-kubernetes/23-name-and-disk-light.png)
![디플로이먼트의 새 파드는 빈 데이터베이스로 시작하고, 스테이트풀셋의 새 파드는 같은 디스크를 다시 붙이는 모습](/images/study-kubernetes/23-name-and-disk-dark.png)

### 노드가 죽으면

파드가 아니라 노드가 통째로 멈추면 어떨까. 디스크가 따라가서 다른 노드에서 이어질 것 같지만, 두 가지가 맞아야 한다.

먼저 디스크가 다른 노드에서도 닿는 것이어야 한다. 클라우드의 네트워크 디스크는 떼어서 다른 노드에 붙일 수 있다. 12장에서 만든 클러스터는 다르다. kind가 내주는 디스크는 노드에 있는 폴더라서, `farm-db-0`은 처음 뜬 노드가 아니면 뜨지 못한다. 위에서 노드가 바뀌지 않은 것도 이 때문이다.

그리고 옛 파드가 정말 끝났다는 것이 확인돼야 한다. 12장에서 보았듯 밖에서는 노드가 죽었는지 네트워크만 끊겼는지 가릴 수 없다. 디플로이먼트의 파드라면 어느 쪽이든 새것을 띄우면 그만이다. 데이터베이스는 다르다. 옛 `farm-db-0`이 살아 있는데 하나를 더 띄우면, 둘이 같은 디스크에 쓰다가 앞에서 본 사고가 난다. 그래서 스테이트풀셋은 같은 이름의 파드가 [둘이 되는 일을 막는다](https://kubernetes.io/docs/tasks/run-application/force-delete-stateful-set-pod/#statefulset-considerations). 소식이 끊긴 노드의 파드는 `Terminating`으로 남고 새 파드는 생기지 않는다. 노드가 돌아오거나, 사람이 노드가 꺼진 것을 확인하고 `kubectl delete node`로 노드를 지워 줄 때까지 그대로 멈춰 있다. 시험용 스테이트풀셋이 뜬 노드를 꺼 보니 8분이 지나도 파드는 `Terminating`이었고, 노드를 다시 켜자 몇 초 만에 같은 이름으로 새로 떴다.

데이터를 지키려고 멈추는 쪽을 고른 것이다. 새벽에 멈춘 farm-db가 저절로 일어나게 하려면 복제와 승격이 있어야 하고, 그것이 42장에서 풀 숙제다.

## 5. 줄이고, 바꾸고, 지우기

디스크가 파드보다 오래 산다는 것은 치울 것이 남는다는 뜻이기도 하다. `replicas`를 다시 3으로 올려 디스크도 셋이 되게 한 다음, 끝 번호의 데이터베이스에 표시를 하나 남기고 1로 줄여 본다.

```bash
# farm-db.yaml의 replicas를 3으로 고치고
kubectl apply -f farm-db.yaml
kubectl rollout status statefulset/farm-db
kubectl exec farm-db-2 -- psql -U farm -c "CREATE TABLE note (body text)" -c "INSERT INTO note VALUES ('here')"
# replicas를 다시 1로 고치고
kubectl apply -f farm-db.yaml
kubectl wait --for=delete pod/farm-db-1 pod/farm-db-2 --timeout=1m
kubectl get pods -l app=farm-db
kubectl get pvc
```

```text
…

NAME        READY   STATUS    RESTARTS   AGE
farm-db-0   1/1     Running   0          2m24s

NAME             STATUS   VOLUME                                     CAPACITY   …
data-farm-db-0   Bound    pvc-2b67edbc-5187-41d1-bb2d-587d328729b6   1Gi        …
data-farm-db-1   Bound    pvc-0deafb02-1daf-42e3-bed6-b69a8965da79   1Gi        …
data-farm-db-2   Bound    pvc-8f3ecc42-1eed-431b-bdf9-2da5d19d9138   1Gi        …
```

파드는 하나인데 디스크는 셋이다. 수를 다시 3으로 고쳐 넣고 `farm-db-2`에서 `SELECT * FROM note`를 치면 아까 남긴 `here`가 그대로 나온다. 셋이 된 채로 두고 읽어 간다.

실수로 줄였을 때는 고마운 일이다. 하지만 몇 달 뒤에 다시 늘린다면 새 파드가 몇 달 묵은 데이터를 들고 뜬다. 클라우드라면 그동안 쓰지 않은 디스크의 값도 나간다. 다시 쓸 일이 없는 디스크는 `kubectl delete pvc data-farm-db-2`처럼 사람이 지운다. 스테이트풀셋에 `persistentVolumeClaimRetentionPolicy`를 적으면 줄일 때(`whenScaled`)나 지울 때(`whenDeleted`) 디스크도 [함께 지우게](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#persistentvolumeclaim-retention) 할 수 있다. 기본은 둘 다 남기는 `Retain`이다.

### 끝 번호부터 바꾼다

이번에는 설정을 바꿔 본다. 0.5초 넘게 걸린 쿼리를 로그에 남기려고 `image` 아래에 한 줄을 더했다. 그런데 설정의 이름을 잘못 적었다. 바른 이름은 `log_min_duration_statement`다.

```yaml
          args: [-c, log_min_duration=500]
```

```bash
kubectl apply -f farm-db.yaml
kubectl rollout status statefulset/farm-db --timeout=30s
kubectl get pods -l app=farm-db
kubectl logs farm-db-2
```

```text
service/farm-db unchanged
statefulset.apps/farm-db configured

…
error: timed out waiting for the condition

NAME        READY   STATUS             RESTARTS     …
farm-db-0   1/1     Running            0            …
farm-db-1   1/1     Running            0            …
farm-db-2   0/1     CrashLoopBackOff   2 (4s ago)   …

…
… FATAL:  unrecognized configuration parameter "log_min_duration"
```

스테이트풀셋은 끝 번호인 2번부터 바꾸고, 바꾼 파드가 준비된 다음에야 1번으로 간다. 2번이 뜨지 못하니 거기서 멈췄다. 작업 기록 두 건이 든 0번은 손도 대지 않은 채 돌고 있다. 원본을 0번에 두면 고장을 가장 나중에 만난다.

이름을 `log_min_duration_statement=500`으로 바로잡아 다시 넣는다. 데몬셋에서는 이것으로 끝났다.

```bash
kubectl apply -f farm-db.yaml
kubectl get pod farm-db-2 -o jsonpath='{.spec.containers[0].args}'
```

```text
service/farm-db unchanged
statefulset.apps/farm-db configured

["-c","log_min_duration=500"]
```

몇 번을 다시 보아도 2번은 옛 설정 그대로다. 스테이트풀셋은 바꾸다 만 2번이 준비되기를 기다리는 중인데, 잘못된 설정으로 뜬 파드는 영영 준비되지 않는다. 문서에도 적혀 있는 [알려진 문제](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/#forced-rollback)다. 기다리는 파드를 직접 지워 주어야 풀린다.

```bash
kubectl delete pod farm-db-2
kubectl rollout status statefulset/farm-db
```

지우자마자 2번이 바로잡은 틀로 뜨고, 1번과 0번이 차례로 바뀐다. 디스크는 따로 있으니 파드를 지워도 데이터는 다치지 않는다.

일부러 중간에 멈추게 할 수도 있다. `spec.updateStrategy.rollingUpdate.partition`에 2라고 적으면 2번 이상만 바뀌고, 나머지는 지워도 옛 틀로 다시 뜬다. 하루쯤 지켜본 다음 0으로 내리면 나머지가 이어서 바뀐다. 새 판을 하나에만 먼저 태워 보는 셈이다. 파드가 많아 하나씩이 너무 더디면 `maxUnavailable`로 한 번에 바꿀 수를 늘린다. 쿠버네티스 1.37부터 기본으로 켜진 베타 기능이다.

### 지우기

다 보았으니 `replicas`를 1로 되돌려 넣고, 마지막으로 스테이트풀셋을 통째로 지워 본다.

```bash
kubectl delete statefulset farm-db
kubectl get pvc
kubectl apply -f farm-db.yaml
kubectl rollout status statefulset/farm-db
kubectl exec deployment/farm-api -- wget -qO- http://farm-api/worklogs
```

```text
statefulset.apps "farm-db" deleted from farm namespace

NAME             STATUS   …
data-farm-db-0   Bound    …
data-farm-db-1   Bound    …
data-farm-db-2   Bound    …

…

[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
```

디스크 셋은 스테이트풀셋이 없는 동안에도 남아 있었고, 다시 만들자 0번이 자기 디스크를 찾아가 기록을 돌려주었다. 데이터가 정말 사라지는 것은 PVC를 지울 때다. 쓰지 않는 두 장은 `kubectl delete pvc data-farm-db-1 data-farm-db-2`로 지운다. 되돌릴 수 없는 명령이다. 이 클러스터에서는 신청서를 지우면 디스크의 내용까지 지워진다. 지워도 디스크가 남게 하는 법은 40장에 있다.

### 셋 가운데 무엇에 맡기나

파드를 늘 띄워 두는 세 가지를 모두 보았다. 가르는 것은 파드를 서로 바꿔 쓸 수 있느냐다.

| 맡길 것 | 파드의 수 | 파드의 이름 | 디스크 |
|---|---|---|---|
| 디플로이먼트 | 적어 둔 수 | 매번 바뀐다 | 있어도 다 함께 하나 |
| 데몬셋 | 노드의 수 | 매번 바뀐다 | 대개 노드의 폴더 |
| 스테이트풀셋 | 적어 둔 수 | 번호로 고정 | 파드마다 하나 |

요청을 받는 앱은 거의 디플로이먼트면 된다. 스테이트풀셋은 하나씩 차례로 움직이느라 느리고 남는 디스크도 챙겨야 하니, 이름이나 디스크가 정말 필요한 것에만 쓴다. 데이터베이스, 메시지를 쌓아 두는 서버, 검색 서버처럼 데이터를 나눠 들고 서로를 이름으로 부르는 프로그램이 그렇다.

데이터베이스라고 꼭 스테이트풀셋인 것도 아니다. 복제와 승격까지 맡아 주는 프로그램을 데이터베이스 오퍼레이터라고 하는데([59장](/study/kubernetes/59-operator)), PostgreSQL을 돌보는 CloudNativePG는 스테이트풀셋 대신 파드와 PVC를 [직접 다룬다](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/controller.md). 스테이트풀셋은 번호밖에 모르지만, 오퍼레이터는 누가 원본인지 보고 바꿀 순서를 정해야 하기 때문이다. 메시지를 쌓아 두는 서버인 카프카를 돌보는 Strimzi도 [스테이트풀셋을 쓰지 않는다](https://github.com/strimzi/strimzi-kafka-operator/blob/main/CHANGELOG.md).

::: tip 핵심 정리
- 스테이트풀셋의 파드는 번호가 붙은 이름을 쓰고, 새로 만들어져도 같은 이름으로 같은 디스크를 찾아간다.
- 헤드리스 서비스(`clusterIP: None`)를 함께 만들면 `farm-db-0.farm-db`처럼 파드 하나를 이름으로 부를 수 있다.
- `volumeClaimTemplates`가 파드마다 PVC를 하나씩 만든다. 파드를 줄이거나 스테이트풀셋을 지워도 PVC는 남는다.
- 띄울 때는 0번부터, 줄이거나 바꿀 때는 끝 번호부터 하나씩 간다. 고장 난 판을 바로잡은 뒤에는 멈춘 파드를 직접 지운다.
- 복제와 승격은 해 주지 않는다. 노드가 끊겨도 옛 파드가 끝난 것을 확인할 때까지 새 파드를 만들지 않는다.
:::

## 문제로 확인하기

::: quiz 확인
복제본이 다섯인 스테이트풀셋 `queue`의 매니페스트에 `partition: 3`을 적어 두었다. 여기서 이미지를 새 판으로 고쳐 넣고 롤아웃이 끝날 때까지 기다렸다. 새 판이 도는 파드는 몇 개인가?

답: 2 | 2개 | 둘 | 두 개

번호는 0부터 매기므로 파드는 `queue-0`부터 `queue-4`까지다. `partition`은 그 번호 이상만 바꾸라는 뜻이라 `queue-4`와 `queue-3`이 차례로 바뀌고 거기서 끝난다. 나머지 셋은 옛 판이고, 지워도 옛 판으로 다시 뜬다.
:::

::: quiz 확인
farm-db의 복제본을 1에서 3으로 늘리고, farm-api의 `DB_HOST`는 `farm-db`로 두었다. 그 뒤로 작업 기록을 읽을 때마다 답이 다르다. 까닭은 무엇인가?

```text
[]
[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
[]
```

1. 복제가 늦어 새 파드에 아직 기록이 도착하지 않았다
2. 세 파드가 디스크 하나를 함께 쓰다가 기록이 깨졌다
3. 새 파드가 준비되기 전이라 서비스가 요청을 버린다
4. `farm-db`가 세 파드의 주소로 풀리는데 기록은 0번에만 있다

답: 4

헤드리스 서비스의 이름은 파드 셋의 주소를 모두 준다. farm-api는 그때마다 그 가운데 하나로 연결하는데, 늘어난 1번과 2번은 저마다 빈 디스크로 시작한 별개의 데이터베이스다. `DB_HOST`를 `farm-db-0.farm-db`로 적고, 쓰지 않을 둘은 줄인다.

기다린다고 기록이 도착하지는 않는다. 복제를 설정한 적이 없기 때문이다. 디스크는 `volumeClaimTemplates`가 파드마다 따로 만들었으므로 함께 쓰지도 않는다.
:::

::: quiz 확인
시험이 끝난 스테이트풀셋 `queue`(복제본 3, 디스크 100Gi씩)를 `kubectl delete statefulset queue`로 지웠다. 한 달 뒤 클라우드 요금에 300Gi어치 디스크가 그대로 있다. 무엇을 하면 되는가?

1. PVC 셋을 지운다
2. 파드 셋을 강제로 지운다
3. 헤드리스 서비스를 지운다
4. 스테이트풀셋을 다시 만들어 복제본을 0으로 줄인다

답: 1

스테이트풀셋을 지우면 파드는 함께 지워지지만 PVC는 기본으로 남는다. 디스크를 붙잡고 있는 것이 PVC이므로 `kubectl get pvc`로 남은 것을 보고 지운다. 되돌릴 수 없으니 그 안에 남길 것이 없는지부터 본다.

복제본을 0으로 줄여도 기본 설정에서는 PVC가 남는다. 파드는 이미 없고, 서비스는 이름만 맡을 뿐 디스크와 상관이 없다.
:::

## 다음 챕터

[잡과 크론잡](/study/kubernetes/24-job-cronjob)에서는 늘 떠 있는 것이 아니라 한 번 하고 끝나는 일을 맡긴다. 새벽마다 밭 통계를 내는 `field-stats`를 돌려 보고, 실패했을 때와 겹쳤을 때 무슨 일이 생기는지 본다.
