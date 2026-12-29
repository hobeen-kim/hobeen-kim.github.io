---
title: "파드"
description: "nginx 곁에 알림을 적어 주는 도우미를 붙여 보며 파드가 왜 필요한지 본다. 한 파드의 컨테이너가 함께 쓰는 것, 데이터베이스까지 한 파드에 넣으면 깨지는 것, 파드를 직접 만들지 않는 까닭을 실제 출력으로 확인한다."
date: 2026-12-24
tags: [쿠버네티스, 파드, pause, emptyDir, 사이드카, 매니페스트]
prev: /study/kubernetes/16-controllers
next: /study/kubernetes/18-pod-lifecycle
---

# 파드

## 면접 질문

::: details Q1. (기본) 파드란 무엇이고, 왜 컨테이너를 그대로 띄우지 않고 한 겹을 더 두는가?
파드는 한 노드에 함께 놓이고 함께 지워지는 컨테이너의 묶음이고, 쿠버네티스가 앱을 띄우는 가장 작은 단위다. 앱 곁에서 파일을 건네거나 로그를 옮기는 도우미는 앱과 같은 노드에 있어야 하는데, 컨테이너를 하나씩 따로 놓으면 그렇게 된다는 보장이 없다. 묶음을 단위로 삼으면 자리를 고를 때도, 수를 늘릴 때도, 지울 때도 늘 함께 움직인다. 다만 대부분의 파드에는 컨테이너가 하나만 들어 있다.
:::

::: details Q2. (기본) 한 파드의 컨테이너들은 무엇을 함께 쓰고 무엇을 따로 쓰는가?
주소와 포트와 호스트 이름을 함께 쓴다. 그래서 서로를 `localhost`로 부르고, 같은 포트를 둘이 열 수는 없다. 파일 시스템과 프로세스 목록은 따로다. 파일을 주고받으려면 `emptyDir` 같은 볼륨을 파드에 두고 두 컨테이너에 함께 붙인다. 리눅스 네임스페이스로 말하면 net, uts, ipc는 함께 쓰고 mnt와 pid는 따로 쓴다.
:::

::: details Q3. (기본) 앱과 데이터베이스를 한 파드에 넣으면 무엇이 곤란한가?
늘리는 일과 바꾸는 일이 한데 묶인다. 앱을 셋으로 늘리면 데이터베이스도 셋이 되고 저마다 다른 데이터를 갖는다. 앱의 설정 한 줄만 바꿔도 파드가 새로 만들어지면서 데이터베이스까지 다시 뜬다. 따로 늘리거나 따로 바꿀 일이 있으면 파드를 나누고 서비스의 이름으로 부른다. 한 파드에 함께 넣는 것은 떨어지면 일을 못 하는 도우미뿐이다.
:::

::: details Q4. (심화) 컨테이너가 죽었다 다시 떠도 파드의 IP가 그대로인 까닭은 무엇인가?
주소를 붙잡고 있는 것이 앱 컨테이너가 아니기 때문이다. 파드가 뜰 때 `pause`라는 작은 컨테이너가 먼저 떠서 리눅스 네트워크 네임스페이스를 붙잡고, 앱 컨테이너들은 그 안에 들어간다. 앱이 죽어 다시 떠도 `pause`가 남아 있으니 주소가 그대로다. 요청이 `pause`를 지나가는 것은 아니다. 앱이 그 안에서 포트를 직접 연다. 파드가 새로 만들어지면 그때는 주소도 새로 받는다.
:::

::: details Q5. (심화) 파드를 직접 만들지 않고 디플로이먼트에 맡기는 까닭은 무엇인가?
직접 만든 파드에는 되살려 줄 컨트롤러가 없다. 컨테이너가 죽으면 그 노드의 kubelet이 다시 시작해 주지만, 파드가 지워지거나 노드가 죽으면 그것으로 끝이다. 다른 노드로 옮겨지지도 않는다. 게다가 떠 있는 파드는 이미지를 비롯한 몇 칸 말고는 고칠 수 없어서, 바꾸려면 지우고 다시 만들어야 한다. 디플로이먼트는 두 가지를 모두 새 파드를 만드는 것으로 해결한다.
:::

::: info 학습 목표
- 컨테이너를 하나씩 놓지 않고 파드로 묶어 노드에 놓는 까닭을 설명할 수 있다.
- 한 파드의 컨테이너들이 함께 쓰는 것과 따로 쓰는 것을 구분할 수 있다.
- 두 컨테이너를 한 파드에 넣을지 나눌지 판단하고 까닭을 댈 수 있다.
- 컨테이너가 다시 뜬 것과 파드가 새로 만들어진 것을 구분하고, 무엇이 남는지 말할 수 있다.
- 파드의 매니페스트에서 파드에 하나뿐인 칸과 컨테이너마다 있는 칸을 가려 읽을 수 있다.
:::

::: tip 시작하기 전에
[12장](/study/kubernetes/12-first-deploy)에서 만든 클러스터를 이어 쓴다. 이 장에서 새로 쓰는 이미지는 노드가 도커 허브에서 받는다.
:::

새싹농장의 첫 화면에 오늘의 알림을 한 줄 띄우기로 했다. "오늘 밤 서리 주의" 같은 말이다. 화면을 내주는 것은 9장에서 본 farm-web, 곧 nginx다. 그런데 nginx는 폴더에 놓인 파일을 내줄 줄만 알지 알림을 가져올 줄은 모른다. 그래서 개발자는 사무실의 시스템에서 알림을 받아 파일로 적어 두는 작은 프로그램을 따로 만들었다. 이름은 `notice`다.

서버가 한 대이던 때라면 고민할 것이 없다. 컨테이너 둘을 띄우고 볼륨 하나를 양쪽에 붙이면 된다. 이제는 노드가 여럿이고, 어느 노드에 띄울지는 스케줄러가 고른다. 하나는 이 노드에, 하나는 저 노드에 떨어지면 둘은 같은 폴더를 볼 수 없다.

## 1. 왜 컨테이너가 아니라 파드인가

nginx와 `notice`는 꼭 같은 노드에 있어야 한다. 그것만으로는 모자란다. 손님이 몰려 nginx를 셋으로 늘리면 `notice`도 셋이 되어 하나씩 곁에 붙어야 하고, 지울 때도 함께 사라져야 한다. 쿠버네티스가 컨테이너를 하나씩 다뤘다면 이런 짝이 나올 때마다 붙어 다니라는 규칙을 따로 적어야 했을 것이다.

쿠버네티스는 다루는 단위를 한 겹 키워서 이 일을 없앴다. 붙어 다녀야 할 컨테이너를 한 묶음으로 싸고, 자리를 고를 때도 늘릴 때도 지울 때도 묶음을 통째로 다룬다. 12장에서 컨테이너를 한 겹 감싼 것이라고만 했던 파드가 이 묶음이다. pod에는 [콩깍지](https://kubernetes.io/docs/concepts/workloads/pods/#what-is-a-pod)라는 뜻이 있다. 한 깍지에 든 콩은 늘 같은 자리에 달려 있고, 딸 때도 함께 딴다.

![컨테이너를 하나씩 놓아 폴더가 갈린 모습과, 파드로 묶어 한 노드에서 폴더를 함께 쓰는 모습](/images/study-kubernetes/17-why-pod-light.png)
![컨테이너를 하나씩 놓아 폴더가 갈린 모습과, 파드로 묶어 한 노드에서 폴더를 함께 쓰는 모습](/images/study-kubernetes/17-why-pod-dark.png)

왼쪽에서는 `web`이 들여다보는 폴더가 비어 있다. `notice`는 다른 노드의 폴더에 적고 있기 때문이다. 오른쪽처럼 파드로 묶으면 스케줄러가 어느 노드를 고르든 둘은 함께 간다.

컨테이너가 둘인 파드를 적어 보자. 시험이니 farm-web의 이미지 대신 nginx를 그대로 쓴다. 먼저 화면을 내주는 쪽이다.

```yaml
# farm-web-pod.yaml
apiVersion: v1
kind: Pod                      # 디플로이먼트 없이 파드 하나만
metadata:
  name: farm-web
  labels:
    app: farm-web
spec:
  containers:
    - name: web
      image: nginx:1.29-alpine
      volumeMounts:            # 이 컨테이너에 붙일 폴더
        - name: pages
          mountPath: /usr/share/nginx/html
```

`spec` 아래는 12장의 디플로이먼트에서 `template` 안에 적던 것과 같은 모양이다. 거기서도 `containers`는 목록이었는데, 하나만 적어서 드러나지 않았을 뿐이다. 이번에는 바로 아래에 도우미를 이어 적는다.

```yaml
    - name: notice
      image: busybox:1.37
      command:
        - sh
        - -c
        - while true; do date '+%T 오늘 밤 서리 주의' > /pages/index.html; sleep 5; done
      volumeMounts:
        - name: pages
          mountPath: /pages
  volumes:                     # 파드가 가진 폴더
    - name: pages
      emptyDir: {}             # 파드와 함께 생겼다가 함께 사라지는 빈 폴더
```

사무실의 시스템에 물어보는 대신 5초마다 시각과 함께 같은 말을 써넣게 했다. `emptyDir`은 이름 그대로 빈 폴더를 하나 만들어 준다. 폴더의 주인은 파드이고(`volumes`), 컨테이너는 저마다 원하는 자리에 그것을 붙여 쓴다(`volumeMounts`). 폴더 말고 붙일 수 있는 것들은 [39장](/study/kubernetes/39-k8s-volumes)에서 본다.

```bash
kubectl apply -f farm-web-pod.yaml
kubectl wait --for=condition=Ready pod/farm-web --timeout=2m
kubectl get pod farm-web -o wide
```

```text
pod/farm-web created

pod/farm-web condition met

NAME       READY   STATUS    …   IP            NODE              …
farm-web   2/2     Running   …   10.244.1.77   saessak-worker2   …
```

늘 `1/1`이던 `READY`가 `2/2`다. 컨테이너 둘이 모두 준비됐다는 뜻이다. 컨테이너는 둘이어도 파드는 하나이니 주소도 하나, 노드도 하나다.

## 2. 주소와 파일을 나눠 쓴다

주소가 하나라면 파드 안의 두 컨테이너는 서로를 어떻게 부를까. `notice`에 들어가 `localhost`를 불러 보고, nginx의 로그도 함께 본다. 컨테이너가 여럿인 파드에서는 어느 컨테이너인지 `-c`로 적는다. 빠뜨리면 맨 위에 적은 컨테이너로 간다.

```bash
kubectl exec farm-web -c notice -- wget -qO- http://localhost/
kubectl logs farm-web -c web --tail=1
```

```text
12:25:58 오늘 밤 서리 주의

127.0.0.1 - - [24/Dec/2026:12:26:00 +0000] "GET / HTTP/1.1" 200 34 "-" "Wget" "-"
```

`notice`에는 웹 서버가 없는데 답이 왔다. 답한 것은 nginx다. 로그에 찍힌 부른 쪽의 주소가 `127.0.0.1`이니, 요청은 파드 밖으로 나간 적이 없다. 7장에서 컨테이너 안의 `localhost`는 자기 자신이라고 했다. 파드 안에서는 그 자신이 컨테이너 하나가 아니라 파드 전체다.

답에 적힌 시각은 `notice`가 방금 써넣은 것이다. 폴더 하나를 사이에 두고 한쪽이 쓴 것을 다른 쪽이 읽어 내주었다. 파일은 왜 폴더를 따로 붙여야 건넬 수 있을까. 3장에서 본 리눅스 네임스페이스로 나눠 보면 함께 쓰는 것과 따로 쓰는 것이 갈린다.

| 리눅스 네임스페이스 | 담긴 것 | 두 컨테이너가 |
|---|---|---|
| net | 주소와 포트 | 함께 쓴다 |
| uts | 호스트 이름 | 함께 쓴다 |
| ipc | 프로세스끼리 나누는 메모리 | 함께 쓴다 |
| mnt | 파일 시스템 | 따로 쓴다 |
| pid | 프로세스 목록 | 따로 쓴다 |

두 컨테이너에서 `readlink /proc/self/ns/net`처럼 번호를 찍어 견준 결과다. 파일 시스템이 따로라서 `pages` 같은 폴더를 함께 붙여야 파일을 건넬 수 있고, `kubectl exec farm-web -c notice -- ps`를 쳐도 nginx는 보이지 않는다. 거꾸로 포트는 함께 쓰므로, 두 컨테이너가 같은 포트를 열 수는 없다.

### 주소를 붙잡고 있는 컨테이너

주소를 함께 쓴다면 그 주소는 누구의 것일까. nginx의 것이라면 nginx가 죽을 때 주소도 사라져야 한다. 노드에서 이 파드의 프로세스를 찾아보면 답이 보인다. `NETNS`는 프로세스가 든 리눅스 네트워크 네임스페이스의 번호다. 앞의 출력에서 `NODE`에 나온 이름을 넣는다.

```bash
docker exec saessak-worker2 ps -eo pid,netns,args
```

```text
    PID      NETNS COMMAND
…
 195335 4026532615 /pause
 195362 4026532615 nginx: master process nginx -g daemon off;
 195409 4026532615 sh -c while true; do date …
…
```

번호가 같은 프로세스 가운데 우리가 띄운 적 없는 `/pause`가 있다. 파드가 뜰 때는 이 작은 컨테이너가 먼저 떠서 리눅스 네트워크 네임스페이스를 붙잡고, 앱 컨테이너들은 그 안에 들어간다. **pause 컨테이너**가 하는 일은 이름대로 멈춰 있는 것이다. 주소를 붙잡은 채 잠만 잔다.

![파드 안에서 web, notice, pause가 주소와 호스트 이름을 함께 쓰고, web과 notice가 폴더로 파일을 주고받는 모습](/images/study-kubernetes/17-inside-pod-light.png)
![파드 안에서 web, notice, pause가 주소와 호스트 이름을 함께 쓰고, web과 notice가 폴더로 파일을 주고받는 모습](/images/study-kubernetes/17-inside-pod-dark.png)

바깥에서 온 요청이 pause를 지나가는 것은 아니다. nginx가 같은 주소에서 80번을 직접 열고 있으니 요청은 곧장 nginx로 간다. pause는 안에서 누가 죽든 주소가 사라지지 않게 할 뿐이다. 정말 그런지 nginx를 꺼 본다. 그 전에 컨테이너의 파일 시스템에 메모를 하나 남겨 둔다.

```bash
kubectl exec farm-web -c web -- touch /tmp/memo
kubectl exec farm-web -c web -- nginx -s stop
kubectl get pod farm-web -o wide
kubectl exec farm-web -c web -- ls /tmp /usr/share/nginx/html
```

```text
…
NAME       READY   STATUS    RESTARTS     …   IP            NODE              …
farm-web   2/2     Running   1 (3s ago)   …   10.244.1.77   saessak-worker2   …

/tmp:

/usr/share/nginx/html:
index.html
```

`RESTARTS`가 1이 됐다. 1번 프로세스가 끝나 컨테이너가 죽었고, 노드의 kubelet이 새로 띄웠다. 그런데 파드의 이름과 주소와 노드는 그대로이고, 함께 붙인 폴더의 `index.html`도 남아 있다. 사라진 것은 컨테이너의 파일 시스템에 적은 `/tmp/memo`뿐이다. 노드에서 프로세스를 다시 보면 nginx의 번호는 바뀌었는데 `/pause`의 번호는 그대로다.

그러니 다시 떴다는 말은 둘로 갈라 들어야 한다. 컨테이너가 다시 뜬 것이면 주소도 `emptyDir`의 파일도 남는다. 12장에서처럼 파드를 지워 새 파드가 떴다면 이름과 주소가 바뀌고 `emptyDir`도 빈 폴더로 새로 시작한다.

## 3. 함께 넣을 것과 나눌 것

`localhost`로 부를 수 있고 파일도 건넬 수 있으니 욕심이 난다. farm-api와 farm-db도 한 파드에 넣으면 서비스를 따로 세울 것도, 주소를 맞출 것도 없지 않을까. 실제로 해 보았다. `farm-api.yaml`을 `together.yaml`로 베껴 `replicas`를 1로 줄이고, `containers`를 이렇게 바꿨다.

```yaml
      containers:
        - name: api
          image: farm-api:2.0
          env:
            - name: DB_HOST
              value: 127.0.0.1         # 같은 파드에 있으니 자기 자신
            - name: DB_PASSWORD
              value: sprout            # 시험이라 그대로 적었다. 제대로 두는 법은 21장
        - name: db                     # 데이터베이스까지 한 파드에
          image: postgres:18
          env:
            - name: POSTGRES_USER
              value: farm
            - name: POSTGRES_PASSWORD
              value: sprout
```

띄워서 작업 기록 두 건을 적는다. 셋째 줄은 8장에서 쓴 것처럼 데이터베이스가 첫 준비를 마칠 때까지 기다린다. 그동안 오류가 몇 줄 찍히기도 하는데 그대로 둔다.

```bash
kubectl apply -f together.yaml
kubectl rollout status deployment/farm-api
until kubectl exec deployment/farm-api -c db -- pg_isready -q -h 127.0.0.1; do sleep 1; done
kubectl exec deployment/farm-api -c api -- wget -qO- 'http://127.0.0.1:8080/worklogs?add=seeding'
kubectl exec deployment/farm-api -c api -- wget -qO- 'http://127.0.0.1:8080/worklogs?add=watering'
```

```text
…
[{"id": 1, "body": "seeding"}]
[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
```

여기까지는 좋았다. 이제 모종 철이 왔다고 치고 파드를 둘로 늘린 다음, 이번에는 서비스를 거쳐 기록을 여섯 번 읽는다. 새 파드의 데이터베이스도 준비하는 데 몇 초가 걸린다. `wget`이 오류를 내거나 여섯 번 모두 같은 답이 나오면 둘째 명령만 다시 친다.

```bash
kubectl scale deployment farm-api --replicas=2
kubectl exec deployment/farm-api -c api -- sh -c 'for i in 1 2 3 4 5 6; do wget -qO- http://farm-api/worklogs; done'
```

```text
deployment.apps/farm-api scaled

[]
[]
[]
[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
[{"id": 2, "body": "watering"}, {"id": 1, "body": "seeding"}]
[]
```

기록이 있었다 없었다 한다. 늘리려던 것은 앱인데 데이터베이스까지 둘이 됐고, 새로 뜬 쪽은 텅 비어 있다. 서비스가 어느 파드를 고르느냐에 따라 답이 달라지니, 농장주 민지에게는 아침에 적은 기록이 새로 고칠 때마다 나타났다 사라진다.

바꿀 때도 탈이 난다. 앱의 인사말을 바꾸려고 `api`에 환경 변수 `GREETING` 하나를 더해 넣었더니, 이번에는 여섯 번 모두 `[]`가 나왔다. 파드는 통째로 새로 만들어지므로 손대지 않은 데이터베이스까지 새로 떴고, 적어 둔 기록은 옛 파드와 함께 사라졌다.

![앱과 데이터베이스를 한 파드에 넣고 늘려 기록이 갈린 모습과, 파드를 나눠 기록이 한 곳에 있는 모습](/images/study-kubernetes/17-app-and-db-light.png)
![앱과 데이터베이스를 한 파드에 넣고 늘려 기록이 갈린 모습과, 파드를 나눠 기록이 한 곳에 있는 모습](/images/study-kubernetes/17-app-and-db-dark.png)

오른쪽처럼 나누면 앱만 늘리고 앱만 바꿀 수 있다. 앱은 데이터베이스를 `localhost` 대신 서비스의 이름으로 부른다. 데이터베이스의 파드가 새로 떠도 기록이 남게 하는 법은 [40장](/study/kubernetes/40-pv-pvc)에서 따로 배운다.

한 파드에 넣을지 나눌지는 세 가지를 물어보면 갈린다.

- 둘이 다른 노드에 떨어지면 일을 못 하는가?
- 하나를 늘릴 때 다른 하나도 꼭 같은 수로 늘어야 하는가?
- 하나를 바꿀 때 다른 하나까지 새로 떠도 괜찮은가?

셋 다 그렇다면 함께 넣는다. `web`과 `notice`가 그렇다. 하나라도 아니면 나눈다. farm-api와 farm-db는 셋 다 아니다. 실제로는 나누는 쪽이 훨씬 많아서, 파드 하나에 앱 컨테이너 하나를 기본으로 삼는다. `notice`처럼 앱 곁에서 돕는 컨테이너는 **사이드카**(sidecar)라고 부르고, 로그를 모아 보내거나 설정을 새로 받아 오는 일을 흔히 맡긴다. 사이드카가 앱보다 먼저 뜨고 나중에 끝나게 하는 법은 [18장](/study/kubernetes/18-pod-lifecycle)에 있다.

따라 했다면 `kubectl apply -f farm-api.yaml`로 farm-api를 원래대로 돌려놓는다.

## 4. 파드를 직접 만들지 않는 까닭

`farm-web`은 시험하려고 파드를 직접 만들었다. 이대로 운영에 써도 될까. 알림의 말만 바꾸려 해도 벽에 부딪힌다. `farm-web-pod.yaml`에서 `오늘 밤 서리 주의`를 `내일 눈 소식`으로 고쳐 다시 넣는다.

```bash
kubectl apply -f farm-web-pod.yaml
```

```text
The Pod "farm-web" is invalid: spec: Forbidden: pod updates may not change fields other than `spec.containers[*].image`,`spec.initContainers[*].image`,`spec.activeDeadlineSeconds`,`spec.tolerations` (only additions to existing tolerations),…
…
```

떠 있는 파드에서 고칠 수 있는 칸은 이미지를 비롯한 몇 개뿐이라고 한다. 명령도 환경 변수도 볼륨도 바꾸지 못한다. 지금까지 디플로이먼트를 고치면 바뀌던 것은 떠 있는 파드를 고친 것이 아니었다. 고친 틀로 새 파드를 만들고 옛것을 지운 것이다. 직접 만든 파드라면 그 일을 사람이 해야 한다. 지우고 다시 만드는 동안에는 화면이 멈춘다.

노드가 죽을 때는 더 곤란하다. 컨테이너가 죽으면 그 노드의 kubelet이 다시 띄워 주는 것을 2절에서 보았다. 노드가 통째로 죽으면 그렇게 해 줄 kubelet도 함께 죽는다. 그렇다고 파드가 다른 노드로 [옮겨지지는 않는다](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-fault-recovery). 파드는 처음 정해진 노드에서 살다가 끝나고, 죽은 노드의 파드에는 몇 분 뒤 지우라는 표시가 붙을 뿐이다. 12장에서 다른 노드에 새로 뜬다고 한 것은 레플리카셋 컨트롤러가 모자란 수를 새 파드로 채운다는 뜻이었다. 16장에서 보았듯 그러려면 몇이어야 하는지가 어딘가에 적혀 있어야 하는데, 직접 만든 파드에는 그런 곳이 없다.

그래서 파드는 거의 늘 다른 것에 맡겨 만든다. 무엇에 맡길지는 일의 모양이 정한다.

| 일의 모양 | 맡길 것 | 다루는 장 |
|---|---|---|
| 늘 떠서 요청을 받는다 | 디플로이먼트 | [20장](/study/kubernetes/20-deployment) |
| 노드마다 하나씩 있어야 한다 | 데몬셋 | [22장](/study/kubernetes/22-daemonset) |
| 저마다 이름과 디스크가 있어야 한다 | 스테이트풀셋 | [23장](/study/kubernetes/23-statefulset) |
| 한 번 하고 끝난다 | 잡, 크론잡 | [24장](/study/kubernetes/24-job-cronjob) |

넷 다 파드의 틀을 적는 `template` 칸이 있고, 그 안에 적는 것은 이 장에서 적은 것과 같다. 어디에 맡기든 파드를 적을 줄은 알아야 한다.

## 5. 매니페스트 읽기

파드를 읽는 눈을 기르려면 클러스터에 저장된 것을 꺼내 보는 편이 빠르다. 스물다섯 줄 남짓 적은 `farm-web`이 어떻게 들어 있는지 본다.

```bash
kubectl get pod farm-web -o yaml
```

```text
…
spec:
  containers:
  - image: nginx:1.29-alpine
    imagePullPolicy: IfNotPresent
    name: web
    …
  nodeName: saessak-worker2
  …
  restartPolicy: Always
  …
  terminationGracePeriodSeconds: 30
  …
status:
  …
  podIP: 10.244.1.77
  …
```

꺼내 보면 백 줄을 훌쩍 넘는다. `nodeName`은 스케줄러가, `status`는 kubelet이 적었다. 우리가 적지 않은 나머지 칸은 14장에서 본 대로 API 서버가 기본값으로 채웠다. 기본값만 읽어도 파드의 버릇이 드러난다. 이미지가 노드에 있으면 다시 받지 않고(`imagePullPolicy`), 컨테이너가 끝나면 늘 다시 시작하고(`restartPolicy`), 끝내라고 한 다음에는 30초를 기다려 준다(`terminationGracePeriodSeconds`). `imagePullPolicy`의 기본값은 태그에 따라 다르다. 12장에서 쓰지 말라고 한 `latest`였다면 여기에 `Always`가 들어가, 노드에 있어도 매번 받으러 간다.

사람이 적는 칸은 두 층으로 나뉜다. 파드에 하나뿐인 것은 `spec` 바로 아래에, 컨테이너마다 다른 것은 `containers` 안에 적는다. 앞으로 만날 칸까지 자리를 잡아 보면 뼈대는 이렇다. 그대로 넣는 파일이 아니라 자리를 보이는 지도다.

```yaml
spec:
  containers:                # 여기부터는 컨테이너마다
    - name: api
      image: farm-api:2.0
      command: […]           # 무엇을 실행할까
      env: […]               # 환경 변수 (21장)
      ports: […]             # 여는 포트 (32장)
      resources: {…}         # CPU와 메모리 (25장)
      readinessProbe: {…}    # 요청을 받아도 되나 (19장)
      volumeMounts: […]      # 폴더를 어디에 붙이나
  initContainers: […]        # 여기부터는 파드에 하나. 먼저 도는 컨테이너 (18장)
  volumes: […]               # 파드가 가진 폴더 (39장)
  restartPolicy: Always      # 끝나면 다시 시작하나 (18장)
  nodeSelector: {…}          # 어느 노드에 놓나 (26장)
  serviceAccountName: …      # 파드의 신원 (44장)
```

층을 헷갈리면 14장에서 본 오류가 나온다. 환경 변수를 `spec` 바로 아래에 적어 넣어 보니 `strict decoding error: unknown field "spec.env"`라며 거절당했다. 칸의 이름은 맞는데 자리가 틀린 것이다. `kubectl explain pod.spec.containers.env`처럼 자리를 점으로 이어 물으면 맞는 자리인지 알 수 있다.

### 무엇을 실행할까

`notice`에는 `command`를 적었고 `web`에는 적지 않았다. 적지 않으면 이미지에 적힌 것이 실행된다. 5장에서 배운 `ENTRYPOINT`와 `CMD`다. 매니페스트에도 짝이 되는 칸이 둘 있어서 `command`는 `ENTRYPOINT`를, `args`는 `CMD`를 [대신한다](https://kubernetes.io/docs/tasks/inject-data-application/define-command-argument-container/). 이름만 보면 `command`가 `CMD`의 짝 같아서 헷갈리기 쉽다.

| 매니페스트에 적은 것 | 실행되는 것 |
|---|---|
| 없음 | `ENTRYPOINT`와 `CMD` |
| `args`만 | `ENTRYPOINT`와 `args` |
| `command`만 | `command`만 |
| 둘 다 | `command`와 `args` |

걸리기 쉬운 것은 셋째 줄이다. `command`만 적으면 이미지의 `CMD`까지 함께 버려진다. nginx나 PostgreSQL의 공식 이미지처럼 `ENTRYPOINT`가 준비 작업을 맡은 이미지도 있으니, 옵션만 바꾸고 싶을 때는 `args`를 쓴다. 그리고 두 칸 모두 셸을 거치지 않고 그대로 실행된다. `notice`를 `sh -c`로 시작한 것은 `while`과 `>`가 셸의 문법이기 때문이다.

`ports`는 적어 두는 메모에 가깝다. 적는다고 포트가 열리지 않고, 적지 않아도 앱이 연 포트로 접속된다. 12장의 farm-api가 `ports` 없이도 잘 답한 까닭이다. 그래도 적어 두면 어느 포트를 쓰는 앱인지 읽는 사람이 바로 알고, 이름을 붙여 서비스에서 부를 수도 있다([32장](/study/kubernetes/32-service)).

다 보았으면 시험하던 파드를 치운다. `farm-web-pod.yaml`은 다음 장에서 이어 쓰니, 알림을 `오늘 밤 서리 주의`로 돌려놓고 남겨 둔다.

```bash
kubectl delete pod farm-web
```

이번에는 명령이 끝나기까지 30초가 걸린다. `notice`의 셸이 끝내라는 신호를 듣지 않아서, 앞에서 본 `terminationGracePeriodSeconds`를 꽉 채운 다음에야 강제로 끝나기 때문이다. 5장에서 본 1번 프로세스와 신호 이야기가 파드에서도 이어진다.

::: tip 핵심 정리
- 파드는 한 노드에 함께 놓이고 함께 사라지는 컨테이너의 묶음이다. 자리를 고를 때도 늘릴 때도 지울 때도 파드가 단위다.
- 한 파드의 컨테이너는 주소와 포트와 호스트 이름을 함께 쓴다. 파일 시스템은 따로라서 볼륨을 함께 붙여 파일을 건넨다.
- 컨테이너만 다시 뜨면 파드의 주소와 `emptyDir`은 남는다. 파드가 새로 만들어지면 모두 새로 시작한다.
- 따로 늘리거나 따로 바꿀 것은 파드를 나눈다. 앱 컨테이너는 하나만 넣고, 떨어지면 일을 못 하는 도우미만 곁에 둔다.
- 떠 있는 파드는 거의 고칠 수 없고 다른 노드로 옮겨지지도 않는다. 그래서 디플로이먼트 같은 것에 맡겨 새로 만들게 한다.
- `command`는 이미지의 `ENTRYPOINT`를, `args`는 `CMD`를 대신한다. `command`만 적으면 `CMD`도 버려진다.
:::

## 문제로 확인하기

::: quiz 확인
개발자가 farm-api 1.0과 2.0의 답을 나란히 견주려고 둘을 한 파드에 넣었다. 20초 뒤에 보니 하나가 자꾸 죽는다. 까닭은 무엇인가?

```yaml
spec:
  containers:
    - name: api
      image: farm-api:1.0
    - name: next
      image: farm-api:2.0
```

```text
NAME       READY   STATUS   RESTARTS      AGE
farm-api   1/2     Error    2 (18s ago)   20s
```

1. 2.0 이미지가 노드에 없다
2. 같은 앱은 한 파드에 둘을 넣을 수 없다
3. 두 컨테이너가 모두 8080번 포트를 열려고 한다
4. 컨테이너마다 노드가 따로 정해져야 한다

답: 3

한 파드의 컨테이너는 포트를 함께 쓴다. 먼저 뜬 `api`가 8080번을 열었으니 `next`는 같은 포트를 열지 못한다. `kubectl logs farm-api -c next`의 끝에 `OSError: [Errno 98] Address in use`가 찍혀 있었다. 견주어 보려는 것이라면 파드를 둘로 나누면 된다.

같은 앱을 둘 넣지 못하게 막는 규칙은 없다. `next`에 환경 변수 `PORT`로 8081을 주면 둘 다 뜬다. 이미지가 없었다면 `Error`가 아니라 `ErrImagePull`이 나왔을 것이다.
:::

::: quiz 확인
디플로이먼트로 띄운 앱이 `emptyDir`로 붙인 폴더에 방문 수를 적는다. 어제는 앱이 죽어 `RESTARTS`가 1이 됐고, 오늘은 새 판을 올렸다. 방문 수는 어떻게 되었는가?

1. 어제는 이어졌고 오늘 0부터 다시 시작했다
2. 어제도 오늘도 이어졌다
3. 어제 0부터 다시 시작했고 오늘은 이어졌다
4. 어제도 오늘도 0부터 다시 시작했다

답: 1

`RESTARTS`가 올랐다는 것은 같은 파드 안에서 컨테이너만 다시 떴다는 뜻이다. `emptyDir`은 컨테이너가 아니라 파드의 것이라 그대로 남는다. 새 판을 올리면 새 틀로 새 파드가 만들어지고, 옛 파드의 `emptyDir`은 파드와 함께 사라진다.

방문 수처럼 이어져야 하는 값은 파드보다 오래 사는 곳에 둔다. 데이터베이스가 그런 곳이다.
:::

::: quiz 확인
farm-api의 Dockerfile은 `CMD ["python", "app.py"]`로 끝나고 `ENTRYPOINT`는 없다. 로그가 밀리지 않고 바로 찍히게 하려고 매니페스트의 컨테이너에 `command: ["python", "-u"]`를 더했더니 이렇게 됐다. `kubectl logs`에는 아무것도 없다. 까닭은 무엇인가?

```text
NAME       READY   STATUS      RESTARTS      AGE
farm-api   0/1     Completed   2 (25s ago)   26s
```

1. `-u`가 컨테이너 안에서는 쓸 수 없는 옵션이라 오류가 났다
2. 이미지의 `CMD`가 쓰이지 않아 `app.py`가 빠졌다
3. `command`와 `CMD`가 이어 붙어 `python -u python app.py`가 됐다
4. 떠 있는 파드의 명령은 바꿀 수 없어 옛 명령이 그대로 돈다

답: 2

`command`만 적으면 이미지의 `ENTRYPOINT`도 `CMD`도 쓰이지 않는다. 실행된 것은 `python -u`가 전부다. 돌릴 파일이 없으니 파이썬은 할 일이 없어 곧바로 끝나고, `restartPolicy`가 `Always`라 kubelet이 자꾸 다시 띄운다. 오류로 끝난 것이 아니어서 `STATUS`는 `Completed`이고 로그도 비어 있다.

`command: ["python", "-u", "app.py"]`처럼 끝까지 적으면 된다. 매니페스트와 이미지의 것이 이어 붙는 경우는 `args`만 적어 `ENTRYPOINT` 뒤에 올 때뿐이다. 떠 있는 파드의 명령을 고치려 했다면 이렇게 뜨는 대신 `apply`가 거절당했을 것이다.
:::

## 다음 챕터

[파드의 한살이](/study/kubernetes/18-pod-lifecycle)에서는 파드가 뜨고, 죽고, 끝날 때 무슨 일이 어떤 순서로 벌어지는지 따라간다. `notice`를 지울 때 걸린 30초도 거기서 풀린다.
