---
title: "kubectl과 선언형 관리"
description: "손으로 늘려 둔 파드가 다음 배포에서 말없이 줄어드는 까닭을 찾는다. kubectl이 접속할 곳을 고르는 법, apply가 견주는 세 가지, 파일에 적은 칸과 뺀 칸이 어떻게 되는지를 실제 출력으로 따라간다."
date: 2026-12-24
tags: [쿠버네티스, kubectl, kubeconfig, apply, 선언형, 서버 쪽 적용]
prev: /study/kubernetes/14-objects-manifests
next: /study/kubernetes/16-controllers
---

# kubectl과 선언형 관리

## 면접 질문

::: details Q1. (기본) `kubectl create`와 `kubectl apply`는 어떻게 다른가?
`create`는 만들라고 시키는 명령이고, `apply`는 파일에 적힌 대로 되어 있어야 한다고 알리는 명령이다. 그래서 같은 파일을 두 번 넣으면 `create`는 이미 있다며 실패하고 `apply`는 바꿀 것이 없다고 한다. `apply`는 처음 만들 때도 고칠 때도 같은 명령을 쓰고, 원하는 모습이 파일로 남아 Git에서 누가 왜 바꿨는지 볼 수 있다. 운영에는 `apply`를 쓰고, `create`나 `scale`처럼 시키는 명령은 배울 때나 급할 때 쓴다.
:::

::: details Q2. (기본) kubeconfig에는 무엇이 들어 있고, 문맥(context)은 무엇인가?
목록 셋이 들어 있다. 어디로 갈지(클러스터의 주소), 누구로 들어갈지(인증서나 토큰), 그리고 그 둘에 기본 네임스페이스를 묶어 이름을 붙인 문맥이다. kubectl은 `current-context`에 적힌 문맥으로 간다. 클러스터가 여럿이면 지금 문맥이 어디인지 모르고 친 명령이 운영으로 가는 사고가 나기 쉽다. 바꾸는 명령 앞에서 `kubectl config current-context`를 보고, 운영에는 `--context`를 명령에 직접 적는 편이 안전하다.
:::

::: details Q3. (기본) `kubectl scale`로 늘려 둔 파드가 다음 배포 뒤에 줄었다. 까닭과 막는 법은?
파일에 옛 `replicas`가 그대로 적혀 있었기 때문이다. `apply`는 방금 고친 줄만이 아니라 파일 전체를 클러스터에 맞추므로, 이미지만 고쳐 넣어도 파드 수까지 파일의 값으로 되돌린다. 경고도 나오지 않는다. `scale`로 고쳤으면 파일도 같은 값으로 고쳐 두고, 넣기 전에 `kubectl diff`로 바뀔 칸을 확인한다. 파드 수를 HPA에 맡겼다면 파일에서 `replicas`를 뺀다.
:::

::: details Q4. (심화) `kubectl apply`는 무엇과 무엇을 견주는가? 파일에서 칸을 지우면 어떻게 되는가?
이번 파일, 지난번에 넣은 파일, 지금 클러스터의 셋을 견준다. 지난번 파일은 오브젝트의 애너테이션에 적혀 있다. 이번 파일에 있는 칸은 파일의 값으로 맞춘다. 지난번에는 있었는데 이번에 없는 칸은 일부러 뺀 것으로 보고 지운다. 두 번 다 없는 칸은 남이 적은 것이라 건드리지 않는다. 그래서 `replicas`를 파일에서 빼고 넣으면 칸이 지워지고 기본값인 1이 들어가, 파드가 하나로 줄 수 있다.
:::

::: details Q5. (심화) 서버 쪽 적용(Server-Side Apply)은 무엇이 다른가?
견주는 일을 kubectl이 아니라 API 서버가 하고, 칸마다 누가 적었는지를 보고 정한다. 남이 적은 칸을 다른 값으로 바꾸려 하면 말없이 덮지 않고 충돌 오류를 내며 멈춘다. 그러면 파일에서 그 칸을 빼서 양보하거나 `--force-conflicts`로 가져온다. 여러 도구가 한 오브젝트를 나눠 적을 때 알맞다. kubectl의 기본은 아직 클라이언트 쪽이라 `--server-side`를 붙여야 한다.
:::

::: info 학습 목표
- kubeconfig를 읽고 명령이 어느 클러스터에 누구로 가는지 말할 수 있다.
- 시키는 명령과 적어 두는 명령의 차이를 설명하고 상황에 맞게 고를 수 있다.
- 파일에 적은 칸, 뺀 칸, 적은 적 없는 칸이 `kubectl apply` 뒤에 어떻게 될지 예측할 수 있다.
- 서버 쪽 적용의 충돌 오류를 읽고 칸의 주인을 찾아 풀 수 있다.
- 넣기 전에 `kubectl diff`로 바뀔 것을, 넣은 뒤에 `kubectl wait`로 끝난 것을 확인할 수 있다.
:::

::: tip 시작하기 전에
[14장](/study/kubernetes/14-objects-manifests)을 마친 클러스터를 이어 쓴다. `farm` 네임스페이스에 farm-api가 떠 있고, `farm-api.yaml`에는 `replicas: 3`과 `farm-api:2.0`이 적혀 있다.
:::

운영을 맡기기 전에 소라와 개발자는 모종 철의 하루를 흉내 내 보기로 했다. 한가한 새벽처럼 파드를 둘만 띄워 놓고 시작했다. 아침 아홉 시, 접속이 몰린 셈 치고 소라가 명령 한 줄로 셋으로 늘렸다. 오후에는 개발자가 새 판을 올렸다. 파일에서 고친 것은 이미지 한 줄이었고 `kubectl apply`도 탈 없이 끝났다. 그런데 파드가 다시 둘이 되어 있었다.

줄이라고 한 사람은 없다. 오류도 경고도 나오지 않았다. 진짜 모종 철이었다면 앱이 느려진 것을 손님이 먼저 알았을 것이다. 누가 왜 줄였을까. 명령이 어디로 갔는지부터 확인하고, 두 사람이 친 명령이 어떻게 다른지 본 다음, `apply`가 무엇과 무엇을 견주는지 들여다본다.

## 1. kubectl은 무엇을 보고 접속하나

앞뒤가 맞지 않을 때 가장 먼저 의심할 것은 명령이 간 곳이다. 두 사람의 명령이 서로 다른 클러스터로 갔다면 이런 일이 생기고도 남는다. 그러고 보면 kubectl에 접속할 주소를 알려 준 적이 없다. 그런데도 늘 같은 클러스터로 간 것은 홈 폴더의 `~/.kube/config`를 읽기 때문이다. 이런 접속 정보 파일을 **kubeconfig**라고 하고, 12장에서 kind가 클러스터를 만들면서 적어 넣었다.

```bash
kubectl config view
```

```text
apiVersion: v1
clusters:
- cluster:
    certificate-authority-data: DATA+OMITTED
    server: https://127.0.0.1:55399
  name: kind-saessak
contexts:
- context:
    cluster: kind-saessak
    namespace: farm
    user: kind-saessak
  name: kind-saessak
current-context: kind-saessak
kind: Config
users:
- name: kind-saessak
  user:
    client-certificate-data: DATA+OMITTED
    client-key-data: DATA+OMITTED
```

목록이 셋이고 저마다 다른 물음에 답한다. `clusters`는 어디로 갈지다. 12장의 `docker ps`에 나온 포트가 API 서버의 주소로 적혀 있는데, 번호는 클러스터를 만들 때마다 다르다. `users`는 누구로 들어갈지다. 신분을 증명할 인증서나 토큰이 들어가는데, 화면에는 `DATA+OMITTED`로 가려서 나온다. `contexts`는 이 둘을 짝지어 이름을 붙인 것으로, 12장에서 말한 문맥(context)이다. 따로 말하지 않았을 때 쓸 네임스페이스도 문맥에 적는다. `namespace: farm`은 12장에서 `kubectl config set-context --current --namespace=farm`을 쳤을 때 적혔다.

가운데의 `current-context`가 지금 쓰는 문맥이다. kubectl은 명령마다 여기서 출발해 갈 곳과 신분을 찾는다.

![kubectl이 지금 문맥에서 클러스터와 사용자를 찾아 노트북의 클러스터로 가고, 운영 문맥은 쓰이지 않는 모습](/images/study-kubernetes/15-kubeconfig-light.png)
![kubectl이 지금 문맥에서 클러스터와 사용자를 찾아 노트북의 클러스터로 가고, 운영 문맥은 쓰이지 않는 모습](/images/study-kubernetes/15-kubeconfig-dark.png)

클러스터가 하나일 때는 신경 쓸 것이 없다. 그림처럼 운영 클러스터가 하나 더 생기면 이야기가 달라진다. 접속 정보를 예로 하나 더 적어 넣고 문맥의 목록을 보았다.

```bash
kubectl config get-contexts
```

```text
CURRENT   NAME           CLUSTER        AUTHINFO       NAMESPACE
*         kind-saessak   kind-saessak   kind-saessak   farm
          saessak-prod   saessak-prod   sora           farm
```

`*`가 붙은 줄이 지금 문맥이다. `kubectl config use-context saessak-prod`를 치면 `*`가 아래로 옮겨 가고, 그때부터 모든 명령이 운영으로 간다. 네임스페이스 이름도 파일도 똑같으니 화면만 보아서는 어느 쪽인지 알 수 없고, kubectl은 되묻지도 않는다.

문맥을 아예 찾지 못하는 일도 있다. `The connection to the server localhost:8080 was refused`라는 오류가 그때 나온다. 클러스터가 죽었다는 뜻이 아니라, kubeconfig를 찾지 못한 kubectl이 아무도 없는 문을 두드렸다는 뜻이다. 리눅스에서 `sudo`를 붙였거나 다른 사용자로 로그인했을 때 흔히 본다.

### 엉뚱한 클러스터에 보내지 않으려면

바꾸는 명령을 치기 전에 `kubectl config current-context`를 먼저 치는 습관이 가장 값싸다. 그것만으로 불안하면 셋을 더한다.

- 지금 문맥은 늘 연습용으로 두고, 운영에는 `kubectl --context=saessak-prod get pods`처럼 명령마다 적는다. 깜빡 잊고 친 명령은 연습용으로 간다.
- 터미널 프롬프트에 문맥 이름을 띄운다. [kube-ps1](https://github.com/jonmosco/kube-ps1) 같은 도구가 해 준다.
- 지울 때는 되묻게 한다. `--interactive`를 붙이면 무엇을 지울지 보여 주고 답을 기다린다.

```bash
kubectl delete -f farm-api.yaml --interactive
```

```text
You are about to delete the following 2 resource(s):
deployment.apps/farm-api
service/farm-api
Do you want to continue? (y/N): n
deletion is cancelled
```

이 옵션을 붙이는 것도 잊을 것 같으면 늘 붙게 해 둔다. 명령마다 붙일 기본 옵션을 적어 두는 [kuberc](https://kubernetes.io/docs/reference/kubectl/kuberc/)라는 파일이 있고, 아래 명령이 거기에 한 줄을 적어 준다. 이 스터디의 출력은 이 설정을 켜지 않은 화면이다.

```bash
kubectl kuberc set --section defaults --command delete --option interactive=true
```

::: warning 남이 준 kubeconfig는 열어 보고 쓴다
`users`에는 접속할 때 실행할 프로그램도 적을 수 있다. 클라우드의 로그인 도구를 부르라고 둔 칸이지만, 나쁜 마음을 먹으면 아무 명령이나 적을 수 있다. 그런 파일로 `kubectl get pods`를 치면 내 컴퓨터에서 그 명령이 돈다. [공식 문서](https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/)는 남이 준 셸 스크립트처럼 먼저 열어 보라고 한다.
:::

확인해 보니 문맥은 하루 내내 `kind-saessak`이었다. 두 명령은 같은 곳으로 갔다.

## 2. 시키기와 적어 두기

간 곳이 같으니 이제 무엇을 보냈는지 볼 차례다. 소라는 `kubectl scale deployment farm-api --replicas=3`을, 개발자는 `kubectl apply -f farm-api.yaml`을 쳤다. 둘 다 클러스터를 바꾸지만 말하는 방식이 다르다. 소라의 명령은 셋으로 늘리라고 시킨다. 개발자의 명령은 이 파일처럼 되어 있어야 한다고 알린다. 11장에서 온도 조절기로 견준 두 방식이다. 시키는 쪽을 **명령형**(imperative), 적어 두는 쪽을 **선언형**(declarative)이라고 한다.

차이는 같은 파일을 한 번 더 넣어 보면 드러난다. farm-api가 떠 있는 채로 `create`와 `apply`를 차례로 친다.

```bash
kubectl create -f farm-api.yaml
kubectl apply -f farm-api.yaml
```

```text
Error from server (AlreadyExists): error when creating "farm-api.yaml": deployments.apps "farm-api" already exists
Error from server (AlreadyExists): error when creating "farm-api.yaml": services "farm-api" already exists

deployment.apps/farm-api unchanged
service/farm-api unchanged
```

`create`는 만들라는 말이라, 이미 있으면 할 수 없다고 한다. `apply`는 파일과 같게 맞추라는 말이라, 이미 같으면 할 일이 없다. 지금 상태를 따져 보지 않고 같은 명령을 몇 번이든 다시 쳐도 되니, 배포를 사람 대신 프로그램에 맡기기에도 좋다.

시키는 명령은 `create`와 `scale` 말고도 많다. `set image`는 이미지를 바꾸고, `edit`는 편집기를 열어 클러스터의 것을 바로 고친다. 14장에서 쓴 `label`과 `patch`도 여기에 든다. 짧고 빨라서 배울 때나 급할 때 좋지만 남는 것이 없다. 아침에 셋으로 늘렸다는 사실은 클러스터에만 있고, 왜 늘렸는지는 어디에도 없다. 그날의 파일에는 여전히 둘이라고 적혀 있었다.

적어 두는 쪽은 파일이 남는다. Git에 두면 누가 언제 왜 바꿨는지가 함께 남고, 클러스터를 새로 만들어도 파일로 되살린다. 그래서 이 스터디는 파일을 고쳐 `apply`로 넣는 것을 기본으로 삼는다. 급해서 시키는 명령을 썼으면 파일에도 되돌려 적는다. Git의 파일을 클러스터가 스스로 가져다 맞추게 하는 데까지 나아간 것이 [55장](/study/kubernetes/55-gitops)의 GitOps다.

시키는 명령이 파일을 쓰는 일을 덜어 주기도 한다. `--dry-run=client -o yaml`을 붙이면 클러스터에 보내지 않고, 보내려던 매니페스트만 찍어 준다.

```bash
kubectl create deployment farm-web --image=farm-web:1.0 --replicas=2 --dry-run=client -o yaml
```

```text
apiVersion: apps/v1
kind: Deployment
metadata:
  labels:
    app: farm-web
  name: farm-web
spec:
  replicas: 2
  selector:
    matchLabels:
      app: farm-web
  …
      containers:
      - image: farm-web:1.0
        name: farm-web
…
```

빈 화면에서 시작하는 대신 이것을 파일로 받아 고쳐 쓴다. 14장에서 본 `apiVersion`과 `kind`의 짝도, 셀렉터와 라벨의 짝도 벌써 맞춰져 있다.

## 3. apply가 견주는 것

이제 그날 하루를 그대로 다시 돌려 본다. `farm-api.yaml`에서 `replicas`를 2로, 이미지를 `farm-api:1.0`으로 고쳐 넣는다. 여기까지가 새벽이다. 아홉 시가 되자 소라가 셋으로 늘린다.

```bash
kubectl apply -f farm-api.yaml
kubectl scale deployment farm-api --replicas=3
kubectl get deployment farm-api
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

deployment.apps/farm-api scaled

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     3            3           5s
```

오후가 되어 개발자가 파일의 이미지를 `farm-api:2.0`으로 고쳐 넣는다. 고친 것은 그 한 줄이다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl get deployment farm-api
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

…
deployment "farm-api" successfully rolled out

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   2/2     2            2           8s
```

줄인 것은 개발자의 `apply`였다. 개발자는 이미지만 바꿨다고 여겼지만 파일에는 `replicas: 2`도 적혀 있다. `apply`는 방금 고친 줄을 찾아 넣는 명령이 아니라 파일 전체를 클러스터에 맞추는 명령이다. 파일에는 둘, 클러스터에는 셋이니 둘로 되돌렸다. 그 셋을 누가 왜 늘려 두었는지는 묻지 않았다.

### 지난번에 넣은 파일

파일에 적은 칸은 파일대로 된다. 그러면 적지 않은 칸은 어떻게 될까. 14장에서 보았듯 클러스터의 디플로이먼트에는 우리가 적지 않은 칸이 훨씬 많다. 파일에 없다고 모두 지우면 다른 이가 적어 둔 것까지 사라진다. 모두 그대로 두면, 필요 없어져 파일에서 뺀 줄이 클러스터에 영영 남는다. 일부러 뺀 것과 처음부터 적지 않은 것을 가려내려고 `apply`는 지난번에 넣은 파일을 적어 둔다.

```bash
kubectl apply view-last-applied deployment/farm-api
```

```text
apiVersion: apps/v1
kind: Deployment
metadata:
  annotations: {}
  name: farm-api
  namespace: farm
spec:
  replicas: 2
  …
      - image: farm-api:2.0
        name: api
```

방금 넣은 파일이 그대로 나온다. 디플로이먼트의 애너테이션 `kubectl.kubernetes.io/last-applied-configuration`에 통째로 들어 있던 것이다. `apply`는 지난번 파일과 이번 파일과 지금 클러스터, 이 셋을 놓고 칸마다 할 일을 [정한다](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/#how-apply-calculates-differences-and-merges-changes).

| 지난번 파일 | 이번 파일 | 클러스터의 칸 |
|---|---|---|
| 있든 없든 | 있다 | 이번 파일의 값이 된다 |
| 있다 | 없다 | 지워진다 |
| 없다 | 없다 | 그대로 남는다 |

지난번에 있다가 이번에 없으면 일부러 뺀 것으로 보고 지운다. 두 번 다 없으면 남이 적은 것으로 보고 건드리지 않는다. 기본값도, 다른 사람이 시키는 명령으로 더해 둔 칸도 여기에 든다.

### 그 줄을 빼면

소라는 답을 찾은 것 같았다. 적은 적 없는 칸은 건드리지 않는다니, 파일에서 `replicas` 줄을 빼면 손으로 늘린 수가 남을 것이다. 다시 셋으로 늘리고 파일에서 그 줄을 지웠다. 이번에는 넣기 전에 `kubectl diff`로 물어보았다. `apply`하면 무엇이 바뀔지 보여 주기만 하는 명령이다.

```bash
kubectl scale deployment farm-api --replicas=3
kubectl diff -f farm-api.yaml
```

```text
deployment.apps/farm-api scaled

…
 spec:
   progressDeadlineSeconds: 600
-  replicas: 3
+  replicas: 1
   revisionHistoryLimit: 10
…
```

셋도 둘도 아닌 하나가 된다고 한다. 연습용 클러스터이니 정말 그런지 넣어 본다.

```bash
kubectl apply -f farm-api.yaml
kubectl get deployment farm-api
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   1/1     1            1           11s
```

표의 둘째 줄에 걸렸다. 적은 적 없는 칸이 아니라 지난번에는 적었던 칸이다. `apply`는 그 칸을 지웠고, 빈칸에는 14장에서 본 기본값 1이 들어갔다. 아침 아홉 시에 이렇게 했다면 셋이 나눠 받던 요청을 하나가 떠안았을 것이다.

이 고비를 한 번 넘기고 나면 그다음부터는 바라던 대로 된다. 다시 셋으로 늘리고 같은 파일을 넣어 보자.

```bash
kubectl scale deployment farm-api --replicas=3
kubectl apply -f farm-api.yaml
kubectl get deployment farm-api
```

```text
deployment.apps/farm-api scaled

deployment.apps/farm-api unchanged
service/farm-api unchanged

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     3            3           12s
```

이번에는 `unchanged`이고 셋이 그대로다. 지난번 파일에도 이번 파일에도 그 줄이 없으니 표의 셋째 줄이다.

![클러스터에는 늘 셋이 떠 있었지만 지난번 파일과 이번 파일에 따라 둘, 하나, 셋으로 갈린 세 번의 apply](/images/study-kubernetes/15-three-way-light.png)
![클러스터에는 늘 셋이 떠 있었지만 지난번 파일과 이번 파일에 따라 둘, 하나, 셋으로 갈린 세 번의 apply](/images/study-kubernetes/15-three-way-dark.png)

세 번 다 클러스터에는 셋이 떠 있었는데 결과는 둘, 하나, 셋으로 갈렸다. 파일에 적은 칸은 누가 바꿨든 파일대로 돌아가고, 지난번에도 이번에도 파일에 없는 칸만 그대로 남는다. 그러니 급한 김에 `scale`로 고쳤다면 파일도 같은 값으로 고쳐 둔다. 파드 수를 자동으로 조절하는 HPA에 맡길 때는 파일에서 `replicas`를 뺀다. 방금처럼 하나로 떨어지지 않게 빼는 순서가 있는데, [29장](/study/kubernetes/29-hpa)에서 HPA와 함께 본다.

12장 5절에서 말없이 지나친 일도 이것으로 풀린다. `rollout undo`로 2.0으로 되돌린 뒤 파일도 2.0으로 고쳐 넣으면, 클러스터는 이미 2.0인데도 화면에는 `unchanged`가 아니라 `configured`가 나온다. `undo`는 클러스터만 되돌리고 지난번 파일의 기록은 3.0인 채로 둔다. 그 기록을 2.0으로 고쳐 적었다는 말이 `configured`다.

### 파일에서 통째로 빠진 오브젝트

칸과 달리 오브젝트는 파일에서 빼도 지워지지 않는다. `farm-api.yaml`에서 서비스를 적은 부분을 통째로 지우고 넣어 봐도 클러스터의 서비스는 그대로 있다. `apply`는 파일에 적힌 오브젝트마다 위의 셋을 견줄 뿐이라, 적혀 있지 않은 것은 들여다보지도 않는다. 없애려면 `kubectl delete service farm-api`처럼 직접 지운다. 파일에서 빠진 오브젝트까지 찾아 지우는 일은 GitOps 도구가 맡는다(55장). 따라 해 보았다면 지운 부분을 도로 적어 둔다.

## 4. 칸마다 주인이 있다

까닭은 찾았지만 찜찜함은 남는다. `apply`가 소라의 셋을 둘로 되돌릴 때 한마디만 했어도 막을 수 있었다. 사실 API 서버는 칸마다 누가 적었는지를 적어 두고 있다. kubectl이 평소에는 숨기므로 옵션을 붙여 꺼낸다.

```bash
kubectl get deployment farm-api -o yaml --show-managed-fields
```

```text
…
  managedFields:
  - …
      f:spec:
        f:replicas: {}
    manager: kubectl
    operation: Update
    subresource: scale
  - …
                f:image: {}
    …
    manager: kubectl-client-side-apply
    …
  - …
      f:status:
        f:availableReplicas: {}
        …
    manager: kube-controller-manager
    …
```

여든 줄이 넘는 기록에서 세 칸만 남겼다. `f:`는 칸의 이름 앞에 붙는 표시다. `replicas`를 마지막으로 적은 것은 `scale`이고, 이미지는 `apply`가, `status`는 14장에서 본 대로 컨트롤러가 적었다. 14장의 `ownerReferences`가 오브젝트의 주인을 적은 것이라면, 이것은 칸의 주인을 적은 것이다. 한 오브젝트 안에서도 칸마다 주인이 다르다. 다만 `manager`에는 사람이 아니라 도구의 이름이 적힌다. 누가 쳤는지까지 보려면 [47장](/study/kubernetes/47-supply-chain-secrets)의 감사 로그가 있어야 한다.

![디플로이먼트의 세 칸을 저마다 다른 이가 적었고, 서버 쪽 적용이 소라가 적은 칸 앞에서 멈추는 모습](/images/study-kubernetes/15-field-owners-light.png)
![디플로이먼트의 세 칸을 저마다 다른 이가 적었고, 서버 쪽 적용이 소라가 적은 칸 앞에서 멈추는 모습](/images/study-kubernetes/15-field-owners-dark.png)

이 기록을 보고, 남이 적은 칸을 바꾸려 하면 멈춰 세우는 방식이 **서버 쪽 적용**(Server-Side Apply)이다. 지금까지 쓴 `apply`에서는 셋을 견주는 일을 kubectl이 내 컴퓨터에서 했다. `--server-side`를 붙이면 그 일을 API 서버가 맡는다. 파일에 `replicas: 2`를 도로 적고 이번에는 이렇게 넣는다.

```bash
kubectl apply --server-side -f farm-api.yaml
```

```text
service/farm-api serverside-applied
error: Apply failed with 1 conflict: conflict with "kubectl" with subresource "scale" using apps/v1: .spec.replicas
Please review the fields above--they currently have other managers. Here
are the ways you can resolve this warning:
* If you intend to manage all of these fields, please re-run the apply
  command with the `--force-conflicts` flag.
* If you do not intend to manage all of the fields, please edit your
  manifest to remove references to the fields that should keep their
  current managers.
…
```

3절에서 말없이 되돌리던 자리에서 이번에는 멈췄다. `.spec.replicas`는 `scale`이 적은 칸이니 어떻게 할지 정하라고 한다. 길은 둘이다. 내 값이 맞으면 `--force-conflicts`를 붙여 칸을 가져온다. 그러면 파드가 둘이 되고 칸의 주인도 바뀐다. 남의 값이 맞으면 파일에서 그 줄을 뺀다. 빼고 다시 넣어 보았다.

```bash
kubectl apply --server-side -f farm-api.yaml
kubectl get deployment farm-api
```

```text
deployment.apps/farm-api serverside-applied
service/farm-api serverside-applied

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     3            3           19s
```

3절에서는 같은 줄을 뺐더니 하나가 됐는데 여기서는 셋이 그대로다. 그 칸을 적은 이가 따로 있는 것을 API 서버가 알기 때문이다. 적은 이가 나뿐인 칸이라면 서버 쪽 적용도 지우고 기본값을 넣는다.

이 방식은 여러 도구가 한 오브젝트를 나눠 적을 때 알맞다. 파드 수는 HPA가, 이미지는 배포 도구가 적어도 서로를 되돌리지 않는다. 배포 도구인 헬름 4([53장](/study/kubernetes/53-helm))는 새로 까는 앱을 이렇게 넣는다. 다만 멈춰 세우는 것은 `--server-side`로 넣을 때뿐이다. `scale`이나 `edit`는 여전히 묻지 않고 바꾸고 그 칸의 주인이 된다.

`kubectl apply`의 기본은 아직 내 컴퓨터에서 견주는 쪽이고, 이 스터디의 다른 장도 그대로 쓴다. 둘을 오가도 [탈은 없다](https://kubernetes.io/docs/reference/using-api/server-side-apply/#downgrading-from-server-side-apply-to-client-side-apply). 파일을 `replicas: 3`과 `farm-api:2.0`으로 돌려놓고 옵션 없이 `apply`하면 처음 모습으로 돌아온다.

## 5. 자주 쓰는 명령

kubectl의 명령은 많지만 하루 동안 묻는 것은 몇 가지로 모인다.

| 알고 싶은 것 | 명령 |
|---|---|
| 무엇이 떠 있나 | `kubectl get deployment,pods` |
| 왜 이런 상태인가 | `kubectl describe pod 이름` |
| 이 칸은 무엇인가 | `kubectl explain deployment.spec` |
| 넣으면 무엇이 바뀌나 | `kubectl diff -f farm-api.yaml` |
| 바란 대로 됐나 | `kubectl rollout status`, `kubectl wait` |

매니페스트를 고치는 날에는 이 표를 위에서 아래로 한 번 훑게 된다. 무엇이 떠 있는지 보고, 이상하면 까닭을 묻고, 고칠 칸을 찾아 고친 다음, 넣기 전에 견주고 넣은 뒤에 기다린다. 앞의 장들에서 하나씩 써 본 것이라 덧붙일 것만 적는다.

`get all`은 이름과 달리 전부가 아니다. 파드, 서비스, 디플로이먼트 같은 것만 나온다. 컨피그맵, 비밀값을 담는 시크릿([21장](/study/kubernetes/21-configmap-secret)), 바깥의 요청을 들이는 인그레스([36장](/study/kubernetes/36-ingress))는 빠진다. `describe`의 끝에 나오는 `Events`는 무슨 일이 있었는지를 보여 주지만 한 시간쯤 지나면 사라진다. 어젯밤에 있었던 일을 아침에 물으면 답이 없다.

`diff`는 다른 점이 있으면 종료 코드로 1을 낸다. 실패했다는 뜻이 아니라 다르다는 뜻이다. 그런데 오류가 나면 멈추도록 `set -e`를 적어 둔 배포 스크립트는 여기서 멈춰 버린다. 배포 전에 `diff`를 끼워 넣을 때 흔히 걸리는 자리다.

`wait`는 조건이 맞을 때까지 기다린다. 스크립트에서 `sleep 30`처럼 어림으로 기다리는 대신 쓴다. 준비되면 곧바로 넘어가고, 정한 시간을 넘기면 실패로 끝난다.

```bash
kubectl wait --for=condition=Available deployment/farm-api --timeout=60s
```

```text
deployment.apps/farm-api condition met
```

### 보고 싶은 칸만 뽑기

`get`은 칸 몇 개만 추려 보여 준다. `-o wide`는 칸을 더하고, `-o yaml`은 오브젝트를 통째로 꺼낸다. 그 사이에서 원하는 칸만 보고 싶을 때는 14장에서 쓴 `custom-columns`나 `jsonpath`에 칸의 자리를 적는다. 어떤 이미지가 떠 있는지 물어보자.

```bash
kubectl get pods -o custom-columns='NAME:.metadata.name,NODE:.spec.nodeName,IMAGE:.spec.containers[0].image'
kubectl get deployment farm-api -o jsonpath='{.spec.template.spec.containers[0].image}'
```

```text
NAME                        NODE              IMAGE
farm-api-8497c59974-5vsmp   saessak-worker    farm-api:2.0
farm-api-8497c59974-9k658   saessak-worker2   farm-api:2.0
farm-api-8497c59974-cscg8   saessak-worker2   farm-api:2.0

farm-api:2.0
```

자리는 `-o yaml`의 들여쓰기를 점으로 이은 것이다. `containers`처럼 여럿이 들어가는 칸은 `[0]`으로 첫째를 고른다. 사람이 볼 표에는 `custom-columns`가, 값 하나를 꺼내 스크립트에 넘길 때는 `jsonpath`가 편하다. 그 밖의 명령은 [명령어 모음](/study/kubernetes/appendix-kubectl)에 쓰임새별로 모아 두었다.

::: tip 핵심 정리
- kubectl은 kubeconfig의 지금 문맥으로 간다. 바꾸는 명령 앞에서 `kubectl config current-context`를 보고, 운영에는 `--context`를 직접 적는다.
- `scale`이나 `edit`로 고친 것은 클러스터에만 남는다. 파일을 고쳐 `apply`로 넣고, 급해서 시키는 명령을 썼으면 파일에도 되돌려 적는다.
- `apply`는 지난번 파일, 이번 파일, 지금 클러스터를 견준다. 파일에 적은 칸은 누가 바꿨든 파일대로 돌아가고, 두 번 다 파일에 없는 칸만 그대로 남는다.
- 적었던 칸을 파일에서 빼면 지워지고 기본값이 들어간다. `replicas`를 빼면 파드가 하나로 줄 수 있으니 넣기 전에 `kubectl diff`를 본다.
- 서버 쪽 적용은 남이 적은 칸을 바꾸려 하면 멈춘다. 파일에서 빼서 양보하거나 `--force-conflicts`로 가져온다.
:::

## 문제로 확인하기

::: quiz 확인
소라가 운영 클러스터를 들여다보다가 자리를 비웠다. 돌아와서 연습하던 것을 치우려고 `kubectl delete namespace farm-dev`를 쳤다. 문맥은 이렇다. 어디의 무엇이 지워지는가?

```text
CURRENT   NAME           CLUSTER        AUTHINFO       NAMESPACE
          kind-saessak   kind-saessak   kind-saessak   farm
*         saessak-prod   saessak-prod   sora           farm
```

1. 연습용 클러스터의 `farm-dev`
2. 운영 클러스터의 `farm-dev`
3. 운영 클러스터의 `farm`
4. 두 클러스터의 `farm-dev` 모두

답: 2

`*`가 붙은 줄이 지금 문맥이다. 운영을 들여다볼 때 `use-context`로 옮긴 뒤 돌려놓지 않았으므로 명령은 운영으로 간다. 표의 `NAMESPACE`는 네임스페이스를 따로 적지 않은 명령이 쓸 기본값이라, 지울 이름을 직접 적은 이 명령과는 상관이 없다.

운영에 `farm-dev`가 없었다면 찾을 수 없다는 오류로 끝나지만, 있었다면 되묻지 않고 지운다. 운영을 볼 때 `use-context` 대신 `--context=saessak-prod`를 명령에 붙였다면 이런 일이 생기지 않는다.
:::

::: quiz 확인
소라가 `kubectl set env deployment/farm-api GREETING=모종철입니다`를 쳐서 인사말을 바꿨다. 파일은 고치지 않았다. 다음 날 개발자가 아래 파일에서 이미지만 `farm-api:2.0`으로 고쳐 `kubectl apply`했다. 새로 뜬 파드는 어떤 인사말로 답하는가?

```yaml
# farm-api.yaml에서 컨테이너를 적은 부분
      containers:
        - name: api
          image: farm-api:2.0
```

1. 원래 인사말로 답한다. 파일에 없는 칸이라 지워진다
2. 인사말이 비어 있다. 칸은 남고 값만 지워진다
3. `모종철입니다`라고 답한다. 파일에 적은 적이 없는 칸이라 그대로 남는다
4. 새 파드가 뜨지 않는다. 주인이 다른 칸이 있어 `apply`가 멈춘다

답: 3

환경 변수는 지난번 파일에도 이번 파일에도 없다. 두 번 다 없는 칸은 남이 적은 것으로 보고 건드리지 않으므로, 이미지만 바뀌고 인사말은 남는다. 지워지려면 지난번 파일에는 있었어야 한다. 충돌로 멈추는 것은 `--server-side`를 붙였을 때의 일이고, 그때도 파일에 적지 않은 칸은 따지지 않는다.

남았다고 안심할 일은 아니다. 이 인사말이 어디서 왔는지 파일만 보아서는 알 수 없고, 클러스터를 파일로 다시 세우면 사라진다. 남길 값이면 파일에 적는다.
:::

::: quiz 확인
`farm-web.yaml`로 디플로이먼트를 처음 만든 뒤, 아래 명령을 차례로 쳤다. 모두 끝난 뒤 파드는 몇 개인가?

```bash
kubectl apply -f farm-web.yaml                       # 파일에 replicas: 2
kubectl scale deployment farm-web --replicas=4
kubectl apply -f farm-web.yaml                       # 이미지만 고쳤다. replicas: 2는 그대로
kubectl scale deployment farm-web --replicas=5
kubectl apply -f farm-web.yaml                       # replicas 줄을 지웠다
```

답: 1 | 1개 | 하나 | 한 개

셋째 명령에서 4가 파일의 2로 돌아간다. 이때 지난번 파일로 적히는 내용에도 `replicas: 2`가 들어 있다. 다섯째 명령에서는 지난번에 있던 줄이 이번에는 없으니, `apply`가 그 칸을 지우고 기본값 1이 들어간다.

5라고 답했다면 파일에 없는 칸은 늘 그대로 남는다고 본 것이다. 그대로 남는 것은 지난번 파일에도 없던 칸이다. 다섯째 명령까지 치르고 난 뒤라면 `scale`로 바꾼 수가 남는다.
:::

## 다음 챕터

[컨트롤러와 조정 루프](/study/kubernetes/16-controllers)에서는 파일을 넣은 뒤에 클러스터 안에서 벌어지는 일을 따라간다. 적힌 수와 떠 있는 수를 쉬지 않고 견주는 이가 누구이고, 바뀐 것을 어떻게 알아채는지 본다.
