---
title: "오브젝트와 매니페스트"
description: "매니페스트의 네 칸을 읽는 법부터 익힌다. 같은 이름의 앱을 네임스페이스로 나눠 띄우고, 라벨 하나로 파드를 떼어 내고, 지워지지 않는 네임스페이스를 풀어 본다. 옛 글에서 가져온 파일이 거절당하는 까닭도 찾는다."
date: 2026-12-24
tags: [쿠버네티스, 매니페스트, 오브젝트, 네임스페이스, 라벨, API]
prev: /study/kubernetes/13-cluster-components
next: /study/kubernetes/15-kubectl-apply
---

# 오브젝트와 매니페스트

## 면접 질문

::: details Q1. (기본) 오브젝트의 `spec`과 `status`는 무엇이 다르고, 누가 적는가?
`spec`은 바라는 모습이고 사람이 적는다. `status`는 클러스터가 지금 본 모습이고 컨트롤러 같은 쿠버네티스의 부품이 적는다. 컨트롤러는 `spec`을 읽고 실제로 떠 있는 것을 센 다음 모자라면 만들고 남으면 지운다. `status`는 그때 본 것을 적어 두는 자리라, 우리가 늘 쓰는 주소로는 고쳐 적어도 바뀌지 않는다. `kubectl get deployment`의 `READY`와 `UP-TO-DATE`는 이 두 칸에서 뽑은 숫자다.
:::

::: details Q2. (기본) 네임스페이스는 무엇을 나누고, 무엇을 나누지 않는가?
이름을 나눈다. 그래서 같은 이름의 디플로이먼트를 운영용과 시험용으로 함께 둘 수 있고, 시험이 끝나면 통째로 지울 수 있다. 권한과 자원의 한도도 네임스페이스마다 정한다. 네트워크는 나누지 않는다. 다른 네임스페이스의 서비스도 `farm-api.farm`처럼 부르면 닿으므로, 막으려면 네트워크 폴리시가 따로 있어야 한다. 노드나 PV처럼 클러스터에 통째로 하나인 것은 어느 네임스페이스에도 들지 않는다.
:::

::: details Q3. (기본) 라벨과 애너테이션은 둘 다 키와 값인데 무엇이 다른가?
고르는 데 쓰느냐가 다르다. 서비스와 디플로이먼트는 라벨로 파드를 찾고, 사람도 `kubectl get pods -l app=farm-api`처럼 라벨로 골라 본다. 그래서 라벨의 값은 63자까지이고 영문과 숫자, 기호 몇 개만 쓸 수 있다. 애너테이션으로는 고를 수 없는 대신 긴 글이나 한글도 들어간다. 담당자 메모나 도구가 읽을 설정을 여기에 적는다.
:::

::: details Q4. (심화) 손님 요청을 받고 있는 파드의 라벨을 바꾸면 무슨 일이 생기는가?
셀렉터에 맞지 않게 된 파드는 서비스와 디플로이먼트에서 모두 빠진다. 서비스는 그 파드에 새 요청을 넘기지 않고, 디플로이먼트 쪽에서는 하나가 모자라므로 새 파드를 만든다. 라벨을 바꾼 파드는 꺼지지 않고 계속 돈다. 이상하게 구는 파드를 손님에게서 떼어 놓고 들여다볼 때 이 방법을 쓴다. 다만 주인이 없어진 파드라 디플로이먼트를 지워도 남는다. 다 본 뒤에 손으로 지운다.
:::

::: details Q5. (심화) 네임스페이스를 지웠는데 `Terminating`에서 몇 분째 멈춰 있다. 어떻게 푸는가?
대개 안에 든 오브젝트 하나에 finalizer가 남아 있다. finalizer는 지우기 전에 끝낼 일이 있다는 표시이고, 그 일을 맡은 프로그램이 떼어 줘야 지워진다. `kubectl describe namespace`를 치면 무엇이 몇 개 남았고 어떤 finalizer인지 나온다. 먼저 그 일을 맡은 프로그램이 도는지 보고, 꺼져 있으면 다시 켠다. 이미 없앤 도구의 것이라 떼어 줄 이가 없을 때만 손으로 뗀다. 손으로 떼면 남은 일을 건너뛰는 것이라 클라우드의 디스크 같은 것이 치워지지 않고 남을 수 있다.
:::

::: info 학습 목표
- 매니페스트를 거절한 오류를 읽고 어느 칸이 틀렸는지 찾을 수 있다.
- `spec`과 `status`를 견주어 바라는 것과 지금의 차이를 설명할 수 있다.
- 같은 이름의 앱을 네임스페이스로 나눠 띄우고, 네임스페이스가 나누지 않는 것을 말할 수 있다.
- 라벨을 바꿔 파드 하나를 서비스와 디플로이먼트에서 떼어 낼 수 있다.
- `Terminating`에 걸린 네임스페이스에서 까닭을 찾아 풀 수 있다.
:::

::: tip 시작하기 전에
[12장](/study/kubernetes/12-first-deploy)에서 만든 클러스터와 `farm-api.yaml`을 이어 쓴다. 파일에는 `replicas: 3`과 `farm-api:2.0`이 적혀 있고, 그대로 떠 있으면 된다.
:::

12장에서 소라는 `farm-api.yaml`을 적힌 대로 옮겨 앱을 올렸다. 앱은 잘 떴지만 파일을 읽을 줄 알게 된 것은 아니었다. 그런데 개발자가 부탁 세 가지를 해 왔다. 1.0 때의 동작을 다시 보고 싶으니 1.0이 도는 farm-api를 하나 더 띄워 달라고 한다. 파드 하나가 이상하니 손님 요청에서 떼어 놓고 들여다보게 해 달라고도 한다. 마지막은 새벽마다 통계를 낼 배치의 매니페스트를 보낼 테니 넣어 달라는 것이다.

셋 다 파일을 베끼는 것만으로는 들어줄 수 없다. 첫째는 이름이 어디까지 겹쳐도 되는지, 둘째는 라벨이 무엇과 무엇을 잇는지, 셋째는 첫 줄의 `apiVersion`이 무엇인지 알아야 한다. 그래서 파일을 읽는 법부터 익히고, 부탁을 하나씩 들어준다.

## 1. 매니페스트의 네 칸

`farm-api.yaml`을 다시 열면 첫 줄부터 걸린다. 디플로이먼트에는 `apps/v1`이라고 적혀 있는데 아래쪽 서비스에는 `v1`뿐이다. 소라는 앞부분을 잘못 옮긴 줄 알고, 둘 다 `v1`로 맞춰 넣어 보았다.

```bash
kubectl apply -f farm-api.yaml
```

```text
service/farm-api unchanged
error: resource mapping not found for name: "farm-api" namespace: "" from "farm-api.yaml": no matches for kind "Deployment" in version "v1"
…
```

서비스는 그대로 통과했고 디플로이먼트만 거절당했다. 까닭은 오류의 끝에 있다. `v1`에는 `Deployment`라는 종류가 없다고 한다. 첫 두 줄은 따로 노는 칸이 아니라 함께 맞아야 하는 짝이었다.

이 짝이 무엇인지 알려면 클러스터에 무엇이 저장되는지부터 봐야 한다. 우리가 넣은 디플로이먼트도, 그것을 보고 만들어진 파드도, 클러스터 안에서는 모두 같은 꼴의 기록으로 남는다. 이 기록 하나하나를 **오브젝트**(object)라고 한다. 지금 `farm`에는 디플로이먼트 하나, 서비스 하나, 파드 셋이 저마다 오브젝트로 들어 있다. 매니페스트는 만들거나 고치고 싶은 오브젝트를 적은 글이고, 종류가 무엇이든 대개 네 칸으로 되어 있다.

- `kind`: 무엇인가. 디플로이먼트, 서비스, 파드 같은 종류다.
- `apiVersion`: 그 종류의 양식이 어느 묶음의 몇 번째 판인가.
- `metadata`: 누구인가. 이름, 네임스페이스, 라벨처럼 서로를 가려내는 데 쓰는 것이다.
- `spec`: 어떤 모습이기를 바라는가. 안에 적을 칸은 종류마다 다르다.

`apiVersion`의 빗금 앞이 묶음의 이름이다. 종류가 많다 보니 쓰임새가 가까운 것끼리 묶어 두었는데, 이 묶음을 **API 그룹**(API group)이라고 한다. 디플로이먼트는 `apps` 그룹에, 정해진 시각에 일을 돌리는 크론잡은 `batch` 그룹에 들어 있다. 파드와 서비스처럼 처음부터 있던 종류의 [그룹에는 이름이 없어서](https://kubernetes.io/docs/reference/using-api/#api-groups) 판만 적는다. 그래서 하나는 `apps/v1`이고 하나는 `v1`이다. 짝을 외울 필요는 없다. 클러스터에 물으면 알려 준다.

```bash
kubectl api-resources
```

```text
NAME          SHORTNAMES   APIVERSION   NAMESPACED   KIND
…
nodes         no           v1           false        Node
…
pods          po           v1           true         Pod
services      svc          v1           true         Service
deployments   deploy       apps/v1      true         Deployment
cronjobs      cj           batch/v1     true         CronJob
…
```

`APIVERSION`과 `KIND`를 그대로 옮기면 매니페스트의 첫 두 줄이 된다. `SHORTNAMES`는 줄여 부르는 이름이라 `kubectl get deploy`라고 쳐도 된다. `nodes` 줄의 `no`도 아니라는 말이 아니라 node를 줄인 것이다. `NAMESPACED`는 3절에서 쓴다.

### 앞의 세 칸은 주소가 된다

짝이 틀리면 왜 받아 줄 수 없는지는 API 서버가 오브젝트를 찾는 법을 보면 드러난다. API 서버는 오브젝트마다 웹 주소를 하나씩 준다. `kubectl get --raw`를 쓰면 그 주소에 곧장 물어볼 수 있다.

```bash
kubectl get --raw /apis/apps/v1/namespaces/farm/deployments/farm-api
```

```text
{"kind":"Deployment","apiVersion":"apps/v1","metadata":{"name":"farm-api","namespace":"farm",…},"spec":{"replicas":3,…},"status":{…}}
```

웹 API를 만들어 본 사람에게는 낯익은 모양이다. 주소의 조각은 모두 매니페스트에서 왔다.

![매니페스트의 apiVersion, 네임스페이스, kind, name이 차례로 오브젝트 주소의 조각이 되는 모습](/images/study-kubernetes/14-object-address-light.png)
![매니페스트의 apiVersion, 네임스페이스, kind, name이 차례로 오브젝트 주소의 조각이 되는 모습](/images/study-kubernetes/14-object-address-dark.png)

네임스페이스는 파일에 적지 않았으므로 12장에서 기본으로 정해 둔 `farm`이 들어갔다. kubectl은 이렇게 만든 주소로 파일의 내용을 보낸다. 디플로이먼트에 `v1`을 적으면 `/api/v1/` 아래에서 디플로이먼트를 찾게 되는데, 거기에는 그런 종류가 없으니 보낼 곳도 없다.

주소가 같으면 같은 오브젝트다. 같은 네임스페이스에 같은 종류를 같은 이름으로 넣으면 하나가 더 생기는 것이 아니라 있던 것이 바뀐다. 이 규칙이 3절에서 개발자의 첫 부탁을 까다롭게 만든다.

### 모르는 칸은 받지 않는다

남은 한 칸인 `spec` 아래에는 그 종류의 양식에 있는 칸만 적을 수 있다. `apiVersion`을 제자리로 돌려놓은 다음, 이번에는 `replicas`에서 `s`를 빠뜨리고 넣어 본다.

```text
service/farm-api unchanged
The request is invalid: patch: Invalid value: "map[…]": strict decoding error: unknown field "spec.replica"
```

가운데의 `map[…]` 자리에는 보낸 내용이 통째로 찍혀 화면이 가득 찬다. 읽을 것은 맨 끝이다. 쿠버네티스의 오류는 길수록 끝에서부터 읽는 편이 빠르다. 여기서는 `spec.replica`라는 칸을 모른다고 한다. 점으로 이은 것은 칸의 자리여서, `spec` 아래의 `replica`라는 뜻이다. 이 스터디도 앞으로 칸을 이렇게 적는다.

## 2. 바라는 것과 지금: spec과 status

오타를 고친 파일에는 파드가 셋이라고 적혀 있다. 하지만 지금 정말 셋이 떠 있는지는 파일을 아무리 들여다보아도 알 수 없다. 파일에 적힌 것은 우리의 바람이고, 지금 모습은 클러스터가 따로 적어 두기 때문이다.

둘이 어긋난 순간을 보려고 12장의 실수를 일부러 되풀이한다. 이미지를 굽지도 않은 `farm-api:3.0`으로 고쳐 넣고, 이번에는 표 대신 오브젝트를 통째로 꺼낸다.

```bash
kubectl apply -f farm-api.yaml
kubectl get deployment farm-api -o yaml
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

apiVersion: apps/v1
kind: Deployment
metadata:
  …
  name: farm-api
  namespace: farm
  resourceVersion: "48571"
  uid: df02a313-fc0c-456b-bcae-373ffb12e755
spec:
  …
  replicas: 3
  …
      - image: farm-api:3.0
  …
status:
  …
  readyReplicas: 3
  …
  unavailableReplicas: 1
  updatedReplicas: 1
```

파일에는 스무 줄도 적지 않았는데 63줄이 나와서 볼 것만 남겼다. 가운데의 `spec`과 맨 아래의 `status`를 견주어 보자. `spec`에는 3.0이 셋이기를 바란다고 적혀 있다. 그런데 `status`에 따르면 3.0으로 바뀐 파드는 하나뿐이고(`updatedReplicas`), 그 하나마저 뜨지 못했다(`unavailableReplicas`). 준비된 셋(`readyReplicas`)은 아직 내리지 않은 2.0이다.

`spec`은 우리가 적고 `status`는 컨트롤러가 적는다. 13장에서 본, 컨트롤러 매니저 안에서 적힌 것과 지금을 견주던 그 프로그램이다.

![소라가 spec을 적고, 컨트롤러가 spec을 읽어 파드를 맞춘 다음 센 것을 status에 적는 모습](/images/study-kubernetes/14-spec-status-light.png)
![소라가 spec을 적고, 컨트롤러가 spec을 읽어 파드를 맞춘 다음 센 것을 status에 적는 모습](/images/study-kubernetes/14-spec-status-dark.png)

컨트롤러는 `spec`을 읽고, 떠 있는 파드를 세어 모자라면 만들고 남으면 지운다. 그러면서 본 것을 `status`에 적어 둔다. 컨트롤러가 견주는 것은 `spec`과 방금 센 파드이지 `spec`과 `status`가 아니다. 그림에서 `status`를 읽는 쪽이 소라인 것도 그래서다. `status`는 사람과 다른 프로그램이 보라고 걸어 두는 게시판에 가깝다.

늘 치던 `kubectl get`의 표도 이 두 칸을 간추린 것이다.

```bash
kubectl get deployment farm-api
```

```text
NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     1            3           27s
```

`READY`의 앞은 `status.readyReplicas`이고 뒤는 `spec.replicas`다. `3/3`만 보면 멀쩡해 보이지만 `UP-TO-DATE`가 1이다. 새 판으로 바뀐 것이 셋 가운데 하나뿐이라는 뜻이니, 배포한 뒤에는 이 칸까지 봐야 한다.

`status`를 우리가 고쳐 적을 수는 없을까. 오브젝트의 일부만 고쳐 넣는 `kubectl patch`로 `updatedReplicas`를 3이라고 보내 보면, 오류는 나지 않고 `patched (no change)`라고만 나온다. `status`를 고치는 주소는 끝에 `/status`가 붙어 따로 있고, 우리가 늘 쓰는 주소로 온 것은 버려진다. 바라는 쪽과 본 쪽이 서로의 칸을 덮지 않도록 문을 나눠 둔 것이다.

### 적지 않은 칸은 채워진다

63줄 가운데에는 `status`가 아니면서 우리가 적은 적도 없는 줄이 많다. `spec`의 빈칸은 API 서버가 기본값으로 채운다. 파드를 끝낼 때 30초까지 기다린다는 `terminationGracePeriodSeconds: 30`이 그렇게 들어왔다([18장](/study/kubernetes/18-pod-lifecycle)). `replicas`도 적지 않으면 1이 들어간다. 이 1이 다음 장에서 말썽을 일으키니 기억해 둔다.

`metadata`에는 번호 둘이 붙었다. `uid`는 오브젝트마다 하나뿐인 번호다. 지우고 같은 이름으로 다시 만들면 주소는 같아도 `uid`가 달라, 쿠버네티스는 다른 오브젝트로 친다. `resourceVersion`은 오브젝트가 바뀔 때마다 달라지는 번호다. 두 사람이 같은 것을 읽어 가 저마다 고친 다음 통째로 덮어쓰려 하면, 나중에 온 사람은 옛 번호를 들고 온 셈이라 `the object has been modified`라며 거절당한다. 먼저 고친 사람의 것을 모르고 지우는 일을 이 번호가 막아 준다. 거절당했으면 다시 읽어 와 고치면 된다.

볼 것을 다 봤으면 이미지를 `farm-api:2.0`으로 돌려놓고 `kubectl apply -f farm-api.yaml`을 한 번 더 친다. 이제 부탁을 들어줄 차례다.

## 3. 이름과 네임스페이스

첫 부탁은 1.0이 도는 farm-api를 하나 더 띄우는 것이다. 파일의 이미지를 1.0으로 고쳐 그대로 넣으면 될 것 같지만 그러면 큰일이 난다. 종류도 이름도 네임스페이스도 같으니 1절에서 본 주소가 같다. 하나가 더 생기는 대신, 손님이 쓰는 2.0이 1.0으로 바뀐다. 이름을 `farm-api-old`로 바꾸면 피할 수는 있다. 하지만 라벨과 셀렉터와 서비스까지 빠짐없이 고쳐야 하고, 다 쓴 뒤에는 하나씩 찾아 지워야 한다.

주소에는 바꿀 수 있는 조각이 하나 더 있다. 네임스페이스다. 방을 하나 더 만들면 파일을 그대로 쓸 수 있다.

```bash
kubectl create namespace farm-dev
sed 's/farm-api:2.0/farm-api:1.0/' farm-api.yaml | kubectl apply -n farm-dev -f -
kubectl rollout status -n farm-dev deployment/farm-api
kubectl get pods --all-namespaces -l app=farm-api
```

둘째 줄의 `sed`는 파일은 그대로 두고 이미지만 1.0으로 바꾼 글을 넘겨준다. `-f -`는 파일 대신 그 글을 읽으라는 뜻이고, `-n farm-dev`는 이번만 다른 방에 넣으라는 뜻이다. 넷째 줄은 모든 방(`--all-namespaces`, 줄여서 `-A`)에서 `app=farm-api` 라벨이 붙은 파드를 찾는다.

```text
namespace/farm-dev created

deployment.apps/farm-api created
service/farm-api created

…
deployment "farm-api" successfully rolled out

NAMESPACE   NAME                        READY   STATUS    …
farm-dev    farm-api-6c89bddd55-89ql8   1/1     Running   …
farm-dev    farm-api-6c89bddd55-phnvn   1/1     Running   …
farm-dev    farm-api-6c89bddd55-q485f   1/1     Running   …
farm        farm-api-8497c59974-4hd7b   1/1     Running   …
farm        farm-api-8497c59974-f9chd   1/1     Running   …
farm        farm-api-8497c59974-w7nk9   1/1     Running   …
```

이름이 같은 디플로이먼트가 둘인데 부딪히지 않는다. 앱이 서로를 부르는 이름도 방마다 따로 풀린다. `farm-dev`의 파드에 들어가 두 번 불러 보자.

```bash
kubectl exec -n farm-dev deployment/farm-api -- wget -qO- http://farm-api
kubectl exec -n farm-dev deployment/farm-api -- wget -qO- http://farm-api.farm
```

```text
{…, "version": "1.0", "pod": "farm-api-6c89bddd55-q485f"}

{…, "version": "2.0", "pod": "farm-api-8497c59974-4hd7b"}
```

이름만 부르면 자기 방의 것이 답하고, 뒤에 점과 방 이름을 붙이면 그 방의 것이 답한다. 이름이 풀리는 규칙은 [35장](/study/kubernetes/35-cluster-dns)에서 본다.

![이름이 같은 앱이 farm과 farm-dev에 하나씩 있고, farm-dev의 파드가 두 서비스를 모두 부르는 모습](/images/study-kubernetes/14-namespaces-light.png)
![이름이 같은 앱이 farm과 farm-dev에 하나씩 있고, farm-dev의 파드가 두 서비스를 모두 부르는 모습](/images/study-kubernetes/14-namespaces-dark.png)

그림에서 방을 넘어가는 화살표를 막는 것은 아무것도 없다. 네임스페이스는 이름을 나눌 뿐 오가는 길을 막지 않는다. 시험용 앱에 주소를 잘못 적으면 운영 쪽 데이터베이스에 그대로 닿는다. 길까지 막으려면 네트워크 폴리시를 따로 건다([38장](/study/kubernetes/38-network-policy)). 이름 말고 네임스페이스마다 따로 정하는 것은 누가 무엇을 해도 되는지([43장](/study/kubernetes/43-auth-rbac))와 CPU와 메모리를 얼마까지 쓸지([25장](/study/kubernetes/25-requests-limits))다.

아래쪽의 노드처럼 어느 방에도 들지 않는 것이 있다. 두 방의 파드는 같은 노드에 섞여 떠 있고, `kubectl get nodes -n farm-dev`라고 물어도 똑같은 셋이 나온다. 이렇게 클러스터에 통째로 하나인 종류는 1절의 목록에서 `NAMESPACED`가 `false`다. 네임스페이스 자신과, 디스크를 나타내는 PV([40장](/study/kubernetes/40-pv-pvc))도 그렇다.

### default에는 앱을 두지 않는다

12장에서 `farm`을 만들지 않았다면 앱은 `default`라는 방에 들어갔을 것이다. 클러스터를 만들면 처음부터 있는 방이라 편해 보이지만, 이 방은 통째로 치울 수가 없다.

```bash
kubectl delete namespace default --dry-run=server
```

```text
Error from server (Forbidden): namespaces "default" is forbidden: this namespace may not be deleted
```

`--dry-run=server`는 서버의 검사까지만 받아 보고 실제로는 하지 않는 옵션이다. `farm-dev`라면 지우는 명령 한 줄로 시험에 쓴 것이 모두 사라진다. `default`에 둔 것은 하나씩 찾아 지워야 한다. 게다가 네임스페이스를 정하지 않고 친 명령은 모두 이 방으로 온다. 일부러 둔 것과 실수로 들어온 것이 섞이면 무엇을 지워도 되는지 아무도 장담하지 못한다. 그래서 앱은 이름을 지어 준 방에 둔다. [공식 문서](https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/#initial-namespaces)도 운영에서는 `default`를 쓰지 말라고 권한다.

방을 얼마나 잘게 나눌지는 함께 지울 것끼리 묶는다고 생각하면 쉽다. farm-web과 farm-db는 farm-api와 함께 배포하고 함께 치울 것이니 `farm` 하나에 둔다. 방 이름에는 소문자와 숫자와 `-`만 쓸 수 있다. `Farm_Dev`라고 지으면 `must consist of lower case alphanumeric characters or '-'`라는 답이 돌아온다. `kube-`로 시작하는 이름은 쿠버네티스가 자기 방에 쓰는 것이니 피한다.

## 4. 라벨과 셀렉터

둘째 부탁은 이상하게 구는 파드를 들여다보는 것이다. 셋 가운데 하나가 이따금 늦게 답한다고 한다. 그대로 두고 살피자니 손님의 요청이 계속 들어오고, 지우자니 까닭을 알려 줄 파드가 함께 사라진다. 그 파드만 잠시 빼놓을 수 있으면 좋겠다.

파드를 서비스와 디플로이먼트에 이어 주는 것은 12장에서 붙인 라벨이다. 지금 무엇이 붙어 있는지 모두 꺼내 보자.

```bash
kubectl get pods --show-labels
```

```text
NAME                        READY   STATUS    …   LABELS
farm-api-8497c59974-4hd7b   1/1     Running   …   app=farm-api,pod-template-hash=8497c59974
farm-api-8497c59974-f9chd   1/1     Running   …   app=farm-api,pod-template-hash=8497c59974
farm-api-8497c59974-w7nk9   1/1     Running   …   app=farm-api,pod-template-hash=8497c59974
```

`app`은 우리가 틀에 적은 라벨이고, `pod-template-hash`는 어느 틀에서 찍었는지 쿠버네티스가 붙인 표시다. 이상한 파드가 `4hd7b`라고 하자. 따라 할 때는 자기 화면에 나온 이름 하나를 고른다. 이 파드에서 `app`의 값만 바꾼다. 이미 있는 라벨을 바꿀 때는 `--overwrite`를 붙인다.

```bash
kubectl label pod farm-api-8497c59974-4hd7b app=farm-api-debug --overwrite
kubectl get pods -o wide -L app
```

```text
pod/farm-api-8497c59974-4hd7b labeled

NAME                        READY   STATUS    …   AGE   IP            …   APP
farm-api-8497c59974-4hd7b   1/1     Running   …   49s   10.244.2.78   …   farm-api-debug
farm-api-8497c59974-dkt6m   1/1     Running   …   2s    10.244.1.12   …   farm-api
farm-api-8497c59974-f9chd   1/1     Running   …   50s   10.244.2.77   …   farm-api
farm-api-8497c59974-w7nk9   1/1     Running   …   51s   10.244.1.3    …   farm-api
```

`-L app`은 그 라벨의 값을 한 칸으로 보여 준다. 파드가 넷이 됐다. 셋을 지켜야 하는 디플로이먼트 쪽에서 세어 보니 `app=farm-api`가 둘뿐이라, 2초 전에 `dkt6m`을 새로 만든 것이다. 서비스는 누구에게 요청을 넘기고 있을까.

```bash
kubectl describe service farm-api
```

```text
…
Selector:                 app=farm-api
…
Endpoints:                10.244.1.3:8080,10.244.2.77:8080,10.244.1.12:8080
…
```

`Endpoints`는 요청을 넘길 파드의 주소다. `4hd7b`의 10.244.2.78이 빠지고 새 파드의 10.244.1.12가 들어왔다. 떼어 낸 파드는 꺼지지 않았으니, 이제 손님 걱정 없이 `kubectl logs`와 `kubectl exec`로 들여다보면 된다.

![라벨을 바꾼 파드는 홀로 떨어져 있고, 디플로이먼트와 서비스는 새 파드까지 셋을 가리키는 모습](/images/study-kubernetes/14-label-detach-light.png)
![라벨을 바꾼 파드는 홀로 떨어져 있고, 디플로이먼트와 서비스는 새 파드까지 셋을 가리키는 모습](/images/study-kubernetes/14-label-detach-dark.png)

디플로이먼트에도 서비스에도 파드의 이름을 적은 명단은 없다. 이런 라벨이 붙은 것이라는 조건만 적혀 있어서, 맞으면 들어오고 어긋나면 빠진다. 이 조건을 **셀렉터**(selector)라고 한다. 쿠버네티스에는 이 파드들이 앱 하나라고 적어 두는 자리가 따로 없다. 여럿을 하나로 묶는 방법은 라벨을 붙이고 셀렉터로 고르는 것뿐이다. 사람이 골라 볼 때도 같은 조건을 쓴다. `kubectl get pods -l app=farm-api`는 셋을, `-l 'app!=farm-api'`는 떼어 낸 하나를 보여 준다.

### 셀렉터에는 바뀌지 않을 것만

12장의 디플로이먼트에는 라벨이 두 군데 적혀 있다. 고를 조건인 `spec.selector`와 찍어 낼 틀인 `spec.template`이다. 둘이 다르면 찍어 낸 파드를 스스로 세지 못하므로, API 서버가 `` `selector` does not match template `labels` ``라며 받지 않는다. 그런데 서비스의 셀렉터는 틀려도 받아 준다. 파드보다 서비스를 먼저 만들 수도 있어서, 맞는 파드가 없다는 것만으로는 틀렸다고 할 수 없기 때문이다. 그래서 서비스의 셀렉터를 잘못 적으면 `apply`는 탈 없이 끝나고, 불러 보았을 때에야 `Connection refused`로 드러난다.

셀렉터를 정할 때 조심할 것이 하나 더 있다. 두 군데에 판 번호 라벨 `version: "2.0"`을 나란히 더해 넣어 보면 이런 답이 돌아온다.

```text
The Deployment "farm-api" is invalid: spec.selector: Invalid value: …: field is immutable
```

디플로이먼트의 셀렉터는 한 번 만들고 나면 바꿀 수 없다. 처음부터 판 번호를 넣어 만들었다면 다음 판을 올리는 날 이 오류를 만나고, 지우고 다시 만들어야 한다. 그러니 셀렉터에는 `app`처럼 앱이 사라질 때까지 그대로일 것만 적는다.

### 앱이 늘었을 때의 라벨

앱이 여럿이 되면 `app` 하나로는 모자란다. 이 앱이 어느 제품에 드는지, 무엇으로 배포했는지도 표시하고 싶어진다. 저마다 이름을 지으면 도구끼리 말이 통하지 않으므로, 쿠버네티스는 함께 쓸 [권장 라벨](https://kubernetes.io/docs/concepts/overview/working-with-objects/common-labels/)을 정해 두었다.

```yaml
metadata:
  name: farm-api
  labels:
    app.kubernetes.io/name: farm-api       # 앱의 이름
    app.kubernetes.io/part-of: saessak     # 어느 제품에 드는가
```

빗금 앞은 누가 정한 라벨인지 알리는 도메인이다. 남이 지은 라벨과 겹치지 않게 붙인다. 디플로이먼트와 서비스에 이렇게 적어 두면 `kubectl get deployments,services -l app.kubernetes.io/part-of=saessak` 한 줄로 새싹농장의 것이 모두 나온다. 지금은 앱이 하나뿐이니 `farm-api.yaml`은 그대로 둔다. 나중에 붙일 때는 자리를 살핀다. 위처럼 디플로이먼트의 `metadata`에 붙이면 파드는 그대로지만, 틀에 붙이면 틀이 바뀐 것이라 파드가 모두 새로 만들어진다.

고르는 데 쓰지 않을 메모는 라벨에 적지 않는다. 담당자 이름을 적어 보면 차이가 드러난다.

```bash
kubectl label deployment farm-api owner=소라
kubectl annotate deployment farm-api owner=소라
```

```text
error: invalid label value: "owner=소라": a valid label must be an empty string or consist of alphanumeric characters, '-', '_' or '.', …

deployment.apps/farm-api annotated
```

라벨의 값에는 영문과 숫자와 기호 셋만, [63자까지](https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/#syntax-and-character-set) 적을 수 있다. 둘째 명령이 붙인 **애너테이션**(annotation)도 키와 값이지만 골라내는 데는 쓸 수 없고, 그 대신 한글도 긴 글도 들어간다. 한 오브젝트에 붙은 것을 모두 더해 256KiB까지다. 사람이 읽을 메모나 도구가 읽을 설정을 적는 자리다. `kubectl apply`도 여기에 기록을 하나 남기는데, 다음 장에서 그 기록이 일을 벌인다.

## 5. 주인과 지우기

파드를 다 들여다봤으니 치울 차례다. 디플로이먼트를 지우면 떼어 낸 파드까지 함께 사라질까. 쿠버네티스는 무엇을 함께 지울지 가리려고 오브젝트마다 주인을 적어 둔다. 지우기 전에 파드의 주인이 누구인지 물어보자.

```bash
kubectl get pods -o custom-columns='NAME:.metadata.name,OWNER:.metadata.ownerReferences[0].name'
```

```text
NAME                        OWNER
farm-api-8497c59974-4hd7b   <none>
farm-api-8497c59974-dkt6m   farm-api-8497c59974
farm-api-8497c59974-f9chd   farm-api-8497c59974
farm-api-8497c59974-w7nk9   farm-api-8497c59974
```

`-o custom-columns`는 보고 싶은 칸만 뽑아 표로 만들어 준다. `metadata.ownerReferences`에는 이 오브젝트의 주인이 적혀 있다. 파드의 주인으로 나온 `farm-api-8497c59974`는 13장에서 이름을 들은 레플리카셋이다. 디플로이먼트가 틀마다 하나씩 만들어 파드 수를 세게 하는 오브젝트로([20장](/study/kubernetes/20-deployment)), 이 레플리카셋의 주인은 다시 디플로이먼트다. `4hd7b`에는 주인이 없다. 4절에서 라벨이 바뀌자 레플리카셋이 더는 자기 것이 아니라고 보고 표시를 떼어 냈다. 이제 디플로이먼트를 지운다.

```bash
kubectl delete deployment farm-api
kubectl wait --for=delete pod -l app=farm-api --timeout=60s
kubectl get pods,services
```

```text
deployment.apps "farm-api" deleted from farm namespace

pod/farm-api-8497c59974-dkt6m condition met
…

NAME                            READY   STATUS    RESTARTS   AGE
pod/farm-api-8497c59974-4hd7b   1/1     Running   0          51s

NAME               TYPE        CLUSTER-IP      EXTERNAL-IP   PORT(S)   AGE
service/farm-api   ClusterIP   10.96.203.138   <none>        80/TCP    57s
```

주인이 사라지자 딸린 것도 [따라 지워졌다](https://kubernetes.io/docs/concepts/architecture/garbage-collection/#cascading-deletion). 디플로이먼트가 없어지니 레플리카셋이, 레플리카셋이 없어지니 파드 셋이 사라졌다. 누가 어떤 차례로 치우는지는 [16장](/study/kubernetes/16-controllers)에서 본다. 남은 것은 둘이다. 서비스는 디플로이먼트와 이름이 같고 한 파일에 적혀 있어도 주인 사이가 아니라서 남았다. 주인이 없는 `4hd7b`는 앞으로도 아무도 치워 주지 않는다. 다 봤으니 `kubectl delete pod`로 직접 지우고, `kubectl apply -f farm-api.yaml`로 디플로이먼트를 되살린다. 이것으로 둘째 부탁이 끝났다.

### 지워지지 않는 네임스페이스

1.0을 견주어 보는 일도 끝나 `farm-dev`를 지우려고 한다. 그런데 개발자가 그사이 이 방에서 백업 도구를 하나 시험했다고 하자. 도구는 치웠지만 도구가 돌보던 오브젝트가 남아 있다. 그 모습을 그대로 만들어 본다. 컨피그맵(ConfigMap)은 설정 같은 짧은 글을 담는 오브젝트로, `spec` 대신 `data`에 내용을 적는다([21장](/study/kubernetes/21-configmap-secret)).

```yaml
# field-notes.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: field-notes
  finalizers:
    - saessak.example/backup    # 백업 도구가 붙여 둔 표시
data:
  memo: "3번 밭에 물을 줬다"
```

이것을 넣고 네임스페이스를 지운다. 끝나기를 하염없이 기다리지 않도록 20초만 기다리게 한다.

```bash
kubectl apply -n farm-dev -f field-notes.yaml
kubectl delete namespace farm-dev --timeout=20s
kubectl get namespace farm-dev
```

```text
configmap/field-notes created

namespace "farm-dev" deleted
error: timed out waiting for the condition on namespaces/farm-dev

NAME       STATUS        AGE
farm-dev   Terminating   49s
```

`deleted`라고 나왔지만 네임스페이스는 `Terminating`인 채 그대로 있다. 몇 시간을 두어도 마찬가지다. `kubectl get all -n farm-dev`를 쳐 봐도 `No resources found`라니 남은 것도 없어 보인다. 까닭은 네임스페이스의 `status`에 적혀 있고, `describe`가 읽기 좋게 풀어 준다.

```bash
kubectl describe namespace farm-dev
```

```text
…
Status:       Terminating
Conditions:
  Type                          Status  …  Message
  ----                          ------  …  -------
  …
  NamespaceContentRemaining     True    …  Some resources are remaining: configmaps. has 1 resource instances
  NamespaceFinalizersRemaining  True    …  Some content in the namespace has finalizers remaining: saessak.example/backup in 1 resource instances
…
```

컨피그맵이 하나 남았고 거기에 `saessak.example/backup`이라는 finalizer가 걸려 있다고 한다. `get all`은 이름과 달리 컨피그맵을 보여 주지 않아서 빈방처럼 보였다.

[**finalizer**](https://kubernetes.io/docs/concepts/overview/working-with-objects/finalizers/)는 지우기 전에 끝내야 할 일이 있다는 표시다. 표시가 붙은 오브젝트를 지우라고 하면 API 서버는 지우라고 한 시각만 `metadata.deletionTimestamp`에 적어 두고 기다린다. 그 일을 맡은 프로그램이 이것을 보고 할 일을 마친 다음 표시를 떼면, 그제야 오브젝트가 사라진다. 여기서는 백업 도구가 떼어 줄 차례인데 도구가 이미 없다. 그래서 컨피그맵이 남고, 컨피그맵이 남으니 네임스페이스도 남는다.

떼어 줄 이가 없는 것이 분명하면 손으로 뗀다.

```bash
kubectl patch configmap field-notes -n farm-dev --type=merge -p '{"metadata":{"finalizers":null}}'
kubectl wait --for=delete namespace/farm-dev --timeout=60s
```

```text
configmap/field-notes patched

namespace/farm-dev condition met
```

막혀 있던 컨피그맵이 풀리자 네임스페이스도 몇 초 만에 사라졌다.

::: warning 떼기 전에 맡은 이부터 찾는다
손으로 떼는 것은 일을 마친 것이 아니라 건너뛴 것이다. 클라우드에 로드밸런서나 디스크를 만들어 주는 오브젝트에도 finalizer가 붙는다. 이것을 억지로 떼면 클러스터에서는 사라지고 클라우드에는 남아 요금이 계속 나간다. 표시의 이름을 보고 그 일을 맡은 프로그램을 찾아, 꺼져 있으면 다시 켜는 것이 먼저다. 켜지면 밀린 일을 마치고 스스로 뗀다.
:::

## 6. API의 판

마지막 부탁이 남았다. 개발자가 새벽 통계 배치 `field-stats`의 매니페스트를 보내왔다. 몇 해 전 글에서 찾은 크론잡 예제를 고친 것이라고 한다. 앞부분은 이렇다.

```yaml
# field-stats.yaml
apiVersion: batch/v1beta1
kind: CronJob
metadata:
  name: field-stats
# …
```

```bash
kubectl apply -f field-stats.yaml
```

```text
error: resource mapping not found for name: "field-stats" namespace: "" from "field-stats.yaml": no matches for kind "CronJob" in version "batch/v1beta1"
…
```

1절에서 본 오류인데 까닭이 다르다. 이번에는 짝을 잘못 적은 것이 아니다. 그 글이 쓰일 때는 맞는 짝이었지만, `batch/v1beta1`이라는 판이 [쿠버네티스 1.25에서 사라졌다](https://kubernetes.io/docs/reference/using-api/deprecation-guide/#cronjob-v125).

새로 나온 종류는 시험을 거치며 조금씩 굳어진다. 어디까지 왔는지가 판의 이름에 드러난다. 꺼져 있는 판으로 적은 매니페스트는 API 서버가 받지 않는다.

| 판의 이름 | 처음부터 켜져 있나 | 사라지는 때 |
|---|---|---|
| `v1alpha1` | 아니요 | 예고 없이 언제든 |
| `v1beta1` | 아니요 | 예고하고 1년쯤 뒤 |
| `v1` | 예 | 1.x에서는 없음 |

베타가 사라지는 때는 폐기를 알리고 아홉 달과 세 판 가운데 긴 쪽이 지난 뒤다([폐기 정책](https://kubernetes.io/docs/reference/deprecation-policy/)). 새 판이 한 해에 세 번쯤 나오니 대개 1년이다. 그런데 처음부터 꺼져 있다면 옛 글은 어떻게 `v1beta1`을 쓰고 있을까. [1.22보다 먼저 나온 베타](https://kubernetes.io/docs/reference/using-api/#api-versioning)는 처음부터 켜져 있어서 누구나 그대로 쓸 수 있었고, 크론잡의 것도 그때 나왔다. 이제는 켜 두지 않으므로, 12장의 클러스터에서 `kubectl api-versions`를 쳐 보면 `beta`가 하나도 없다.

옛 글의 예제를 옮길 때 `beta`가 보이면 지금 쓰는 판부터 확인한다. `kubectl explain cronjob`을 치면 맨 위에 `GROUP: batch`, `VERSION: v1`이라고 나오니 `batch/v1`로 고치면 된다. 판이 바뀌며 칸의 이름이나 모양까지 달라진 종류도 있는데, 그것도 `explain`이 알려 준다. 칸의 자리를 점으로 이어 물으면 뜻과 기본값이 나온다.

```bash
kubectl explain deployment.spec.replicas
```

```text
GROUP:      apps
KIND:       Deployment
VERSION:    v1

FIELD: replicas <integer>

DESCRIPTION:
    Number of desired pods. This is a pointer to distinguish between explicit
    zero and not specified. Defaults to 1.
```

2절에서 빈칸에 들어간다던 1이 여기 적혀 있다. `explain`은 지금 접속한 클러스터가 아는 양식을 그대로 보여 주므로, 이 클러스터에 넣을 파일을 쓸 때는 어느 글보다 믿을 만하다. 지금 쓰는 파일 가운데 다음 판에서 사라질 것이 있는지 미리 찾는 법은 [49장](/study/kubernetes/49-upgrade-drain)에 있다.

소라는 첫 줄을 고쳐 개발자에게 돌려보냈다. 크론잡을 제대로 적어 넣는 일은 [24장](/study/kubernetes/24-job-cronjob)에서 한다. 부탁 셋이 끝났고, `farm`에는 처음처럼 farm-api 2.0 셋이 떠 있다.

::: tip 핵심 정리
- 매니페스트는 오브젝트를 적은 글이다. `apiVersion`과 `kind`는 함께 맞아야 하는 짝이고, 종류와 네임스페이스와 이름이 같으면 같은 오브젝트다.
- `spec`은 우리가 바라는 것, `status`는 컨트롤러가 본 것이다. 배포한 뒤에는 `READY`와 함께 `UP-TO-DATE`를 본다.
- 네임스페이스는 이름을 나누지만 네트워크는 나누지 않는다. 앱은 `default`가 아니라 이름을 지어 준 네임스페이스에 둔다.
- 서비스와 디플로이먼트는 셀렉터에 맞는 라벨로 파드를 찾는다. 라벨을 바꾸면 그 파드만 빠지고, 셀렉터에는 바뀌지 않을 것만 적는다.
- 주인을 지우면 딸린 것도 지워진다. `Terminating`에 걸리면 finalizer를 맡은 프로그램부터 찾는다.
- 옛 글의 `v1beta1`은 사라진 판일 수 있다. 지금의 양식은 `kubectl explain`에 묻는다.
:::

## 문제로 확인하기

::: quiz 확인
farm-web을 이 매니페스트로 띄워 두었다. 새 판을 올리려고 세 군데의 `1.0`을 모두 `2.0`으로 고쳐 `kubectl apply`했다. 무슨 일이 생기는가?

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: farm-web
      version: "1.0"
  template:
    metadata:
      labels:
        app: farm-web
        version: "1.0"
    spec:
      containers:
        - name: web
          image: farm-web:1.0
```

1. 파드가 하나씩 2.0으로 바뀐다
2. 1.0 파드 둘은 그대로 두고 2.0 파드 둘이 더 뜬다
3. 거절당하고 1.0 파드 둘이 그대로 돈다
4. 1.0 파드 둘이 먼저 지워지고 2.0 파드 둘이 뜬다

답: 3

디플로이먼트의 셀렉터는 만든 뒤에 바꿀 수 없으므로 `spec.selector: … field is immutable`이라며 거절당한다. 거절당한 `apply`는 아무것도 바꾸지 않으니 떠 있던 1.0은 그대로 돈다.

셀렉터를 두고 나머지 둘만 고쳐도 되지 않는다. 틀의 라벨이 셀렉터와 어긋나 `selector does not match template labels`로 막힌다. 판 번호처럼 바뀔 값은 처음부터 셀렉터에 넣지 않아야 한다.
:::

::: quiz 확인
`farm` 네임스페이스의 파드와 주인이 이렇게 나왔다. `kubectl delete deployment farm-web`을 치고 기다리면 이 가운데 몇 개가 남는가?

```text
NAME                       OWNER
farm-web-588f4bfcb-4pbvn   farm-web-588f4bfcb
farm-web-588f4bfcb-fpv7b   <none>
farm-web-588f4bfcb-pn2jt   farm-web-588f4bfcb
memo                       <none>
```

답: 2 | 2개 | 둘 | 두 개

주인이 있는 `4pbvn`과 `pn2jt`만 레플리카셋을 따라 지워진다. `fpv7b`는 이름만 보면 farm-web의 파드 같지만 주인이 없다. 누군가 라벨을 바꿔 떼어 낸 것으로 보인다. `memo`는 `kubectl run`으로 직접 만든 파드라 처음부터 주인이 없다.

함께 지워질지는 이름이 아니라 `metadata.ownerReferences`가 정한다. 떼어 낸 파드를 잊고 두면 아무도 쓰지 않는 앱이 계속 메모리를 차지한다.
:::

::: quiz 확인
클라우드에서 쓰던 네임스페이스를 지웠더니 10분째 `Terminating`이다. `kubectl describe namespace`에서 두 줄을 뽑았다. 가장 먼저 할 일은 무엇인가?

```text
NamespaceContentRemaining     True  …  Some resources are remaining: services. has 1 resource instances
NamespaceFinalizersRemaining  True  …  Some content in the namespace has finalizers remaining: service.kubernetes.io/load-balancer-cleanup in 1 resource instances
```

1. 로드밸런서를 치우는 일을 맡은 프로그램이 도는지 본다
2. 남은 서비스의 finalizer를 `kubectl patch`로 뗀다
3. 네임스페이스를 한 번 더 지운다
4. 같은 이름의 네임스페이스를 새로 만들어 덮어쓴다

답: 1

표시의 이름이 로드밸런서를 치우는 일이 남았다고 알려 준다. 맡은 프로그램이 꺼져 있거나 클라우드에 접속할 권한을 잃었을 것이다. 다시 돌게 하면 로드밸런서를 지우고 표시를 떼어, 서비스와 네임스페이스가 차례로 사라진다.

손으로 떼어도 네임스페이스는 사라진다. 하지만 클라우드의 로드밸런서는 남고, 클러스터에는 그것이 있었다는 기록조차 없어진다. 다시 지워도 이미 지우는 중이라 달라지지 않고, 지워지는 중인 네임스페이스에는 새로 만들 수도 없다.
:::

## 다음 챕터

[kubectl과 선언형 관리](/study/kubernetes/15-kubectl-apply)에서는 파일과 클러스터가 어긋났을 때를 본다. 손으로 늘려 둔 파드가 다음 배포에서 말없이 줄어드는 까닭을 찾고, `kubectl apply`가 무엇과 무엇을 견주는지 들여다본다.
