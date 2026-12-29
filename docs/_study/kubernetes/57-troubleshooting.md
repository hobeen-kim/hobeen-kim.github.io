---
title: "문제 해결"
description: "고장 여덟 가지를 한꺼번에 만들어 놓고 찾아가는 순서를 익힌다. 목록의 세 칸에서 시작해 이벤트와 마지막 상태와 로그로 좁히고, 접속이 안 될 때는 밖에서 안으로 한 걸음씩 들어간다."
date: 2026-12-24
tags: [쿠버네티스, 문제 해결, CrashLoopBackOff, 종료 코드, kubectl debug]
prev: /study/kubernetes/56-metrics-logs
next: /study/kubernetes/58-crd
---

# 문제 해결

## 면접 질문

::: details Q1. (기본) 파드에 문제가 있다는 연락을 받았다. 어떤 순서로 살펴보는가?
`kubectl get pods`에서 파드가 목록에 있는지, 그다음 `RESTARTS`, `STATUS`, `READY`를 본다. 목록에 없으면 레플리카셋의 이벤트를, 다시 시작하고 있으면 `Last State`와 `kubectl logs --previous`를 본다. 뜨지 못했으면 파드의 이벤트를, 떴는데 준비되지 않았으면 프로브의 이벤트와 로그를 본다. 네 가지가 모두 멀쩡한데 답이 없으면 파드가 아니라 가는 길을 살핀다. 방금 배포한 뒤에 생긴 일이라면 로그와 상태를 옮겨 두고 먼저 되돌린다.
:::

::: details Q2. (기본) `STATUS`가 `Running`이면 멀쩡한 파드인가?
그렇지 않다. 뜨기는 했지만 준비되지 않아 요청을 받지 못하는 파드도, 몇 분마다 메모리를 넘겨 죽었다가 다시 뜬 파드도 `Running`이다. 앞의 것은 `READY`가 `0/1`이고 뒤의 것은 `RESTARTS`가 늘어난다. 단계(phase)로 고르는 것도 마찬가지다. 되풀이해 죽는 파드의 단계가 Running이라서 `status.phase!=Running`으로 걸러도 나오지 않는다.
:::

::: details Q3. (기본) 컨테이너가 종료 코드 137로 끝났다. 메모리가 모자랐던 것인가?
그럴 때가 많지만 137이 말해 주는 것은 SIGKILL로 강제로 끝났다는 것뿐이다. `Last State`의 까닭이 `OOMKilled`면 메모리 한도를 넘긴 것이다. `Error`라면 끝내라는 신호를 받고도 유예 시간 안에 끝나지 못했거나, liveness 프로브가 실패해 kubelet이 끝냈는지를 이벤트에서 확인한다.
:::

::: details Q4. (기본) 서비스를 불렀을 때 `Connection refused`와 시간 초과는 무엇이 다른가?
거절은 어딘가에 닿았는데 받는 이가 없다는 뜻이다. 준비된 파드가 없거나, `targetPort`가 틀렸거나, 앱이 다른 주소에서 듣고 있다. 시간 초과는 보낸 패킷이 가다가 버려져 아무 답도 없다는 뜻이다. 네트워크 폴리시, 서비스에 없는 포트, 끊긴 노드를 의심한다. 거절이면 파드 쪽을, 시간 초과면 길을 먼저 본다.
:::

::: details Q5. (심화) `kubectl port-forward`로 열면 되는데 서비스로 부르면 안 된다. 어디를 의심하는가?
port-forward는 노드의 kubelet을 거쳐 파드 안의 `localhost`로 들어간다. 서비스도, 네트워크 폴리시도, 파드의 IP도 지나지 않는다. 그러니 앱은 돌고 있고, 건너뛴 것 가운데 하나가 문제다. 서비스의 셀렉터와 `targetPort`, 네트워크 폴리시, 그리고 앱이 `127.0.0.1`에서만 듣고 있지 않은지 본다.
:::

::: details Q6. (심화) 셸이 없는 이미지로 뜬 파드에 문제가 생겼다. 어떻게 들여다보는가?
`kubectl debug`로 도구가 든 컨테이너를 그 파드에 잠깐 붙인다. 파드를 다시 띄우지 않고, 네트워크를 함께 쓰므로 `127.0.0.1`로 앱을 부를 수 있다. `--target`에 앱의 컨테이너를 적으면 프로세스와 파일도 보인다. 뜨자마자 죽는 파드라면 `--copy-to`로 사본을 만들고 실행할 명령만 셸로 바꾼다. 앱의 환경 변수와 비밀번호까지 읽을 수 있으므로, 이 권한은 아무에게나 주지 않는다.
:::

::: info 학습 목표
- 파드 목록의 세 칸을 보고 이벤트, `Last State`, 로그 가운데 무엇을 볼지 고를 수 있다.
- `STATUS`의 이름과 종료 코드에서 까닭의 범위를 좁힐 수 있다.
- 접속이 안 될 때 서비스, 파드의 주소, 컨테이너 안을 차례로 불러 막힌 곳을 찾을 수 있다.
- 한 노드에 몰린 고장을 알아보고 노드의 상태와 kubelet을 확인할 수 있다.
- 도구가 없는 파드에 `kubectl debug`로 컨테이너를 붙여 진단할 수 있다.
:::

::: tip 시작하기 전에
앞의 장들에서 만난 고장을 모은 장이다. 까닭을 자세히 푼 장을 자리마다 적어 두었으니 필요한 곳만 되짚는다. 노드가 `NotReady`가 되는 이야기는 27장에서 노드를 꺼 본 결과를 따랐다.
:::

지금까지 고장을 여럿 만났다. 이미지를 못 받기도 하고, 메모리를 넘겨 죽기도 하고, 라벨을 잘못 적어 요청이 가지 않기도 했다. 그때는 쉬웠다. 어느 장을 읽고 있는지가 곧 힌트였기 때문이다.

진짜 고장에는 제목이 없다. 개발자가 보낸 말은 "안 돼요" 한마디다. 소라는 그 한마디에서 까닭까지 가는 길을 미리 걸어 보기로 했다. 고장 여덟 가지를 한꺼번에 만들어 놓고, 아무것도 모르는 척 처음부터 찾아간다.

## 1. 어디서부터 볼까

고장은 파일 하나에 모아 두었다. 이름은 나중에 알아보기 쉽게 지었고, 무엇이 틀렸는지는 주석에 적혀 있다. 스스로 찾아보고 싶다면 읽지 말고 넣기부터 한다.

::: details broken.yaml 전체
```yaml
# broken.yaml
apiVersion: v1
kind: Pod
metadata:
  name: too-big
spec:
  containers:
    - name: app
      image: farm-api:2.0
      resources:
        requests:
          memory: 64Gi            # 64Mi를 적으려다 틀렸다
        limits:
          memory: 64Gi
---
apiVersion: v1
kind: Pod
metadata:
  name: no-image
spec:
  containers:
    - name: app
      image: farm-api:9.9         # 굽지 않은 판
---
apiVersion: v1
kind: Pod
metadata:
  name: no-key
spec:
  containers:
    - name: app
      image: farm-api:2.0
      env:
        - name: DB_PASSWORD
          valueFrom:
            secretKeyRef:
              name: farm-db
              key: passwd         # 시크릿에는 password로 들어 있다
---
apiVersion: v1
kind: Pod
metadata:
  name: no-file
spec:
  containers:
    - name: app
      image: farm-api:2.0
      volumeMounts:
        - name: map
          mountPath: /map
  volumes:
    - name: map
      configMap:
        name: crop-list           # 만든 적이 없다
---
apiVersion: v1
kind: Pod
metadata:
  name: bad-command
spec:
  containers:
    - name: app
      image: farm-api:2.0
      command: [pyhton, app.py]   # python의 오타
---
apiVersion: v1
kind: Pod
metadata:
  name: not-ready
spec:
  containers:
    - name: app
      image: farm-api:2.0
      readinessProbe:
        httpGet:
          path: /ready            # 앱의 주소는 /readyz다
          port: 8080
---
apiVersion: v1
kind: Pod
metadata:
  name: leaky
spec:
  containers:
    - name: app
      image: farm-api:2.0
      command:                    # 2초마다 1MB씩 쥐고 놓지 않는다
        - python
        - -c
        - |
          import time
          held = []
          while True:
              held.append(b"x" * (1 << 20))
              print(len(held), "MB", flush=True)
              time.sleep(2)
      resources:
        limits:
          memory: 48Mi
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: no-account
spec:
  selector:
    matchLabels:
      app: no-account
  template:
    metadata:
      labels:
        app: no-account
    spec:
      serviceAccountName: crop-bot   # 만든 적이 없다
      containers:
        - name: app
          image: farm-api:2.0
```
:::

```bash
kubectl apply -f broken.yaml
# 4분 30초쯤 뒤에
kubectl get pods
```

```text
…
NAME          READY   STATUS                       RESTARTS       AGE
bad-command   0/1     CrashLoopBackOff             5 (104s ago)   4m32s
…
leaky         1/1     Running                      2 (94s ago)    4m32s
no-file       0/1     ContainerCreating            0              4m32s
no-image      0/1     ImagePullBackOff             0              4m32s
no-key        0/1     CreateContainerConfigError   0              4m32s
not-ready     0/1     Running                      0              4m32s
too-big       0/1     Pending                      0              4m32s
```

farm-api처럼 멀쩡한 파드는 덜어 냈다. 여덟을 넣었는데 일곱뿐이다. `STATUS`가 요란한 다섯은 눈에 띄지만, `leaky`와 `not-ready`는 `Running`이라 지나치기 쉽다.

파드가 수백 개라면 눈으로 훑을 수 없으니 조건을 걸어 고르고 싶어진다. 이럴 때 인터넷에서 자주 보이는 것이 단계(phase)가 Running이 아닌 것만 뽑는 명령이다.

```bash
kubectl get pods --field-selector=status.phase!=Running
```

```text
NAME       READY   STATUS                       RESTARTS   AGE
no-file    0/1     ContainerCreating            0          4m32s
no-image   0/1     ImagePullBackOff             0          4m32s
no-key     0/1     CreateContainerConfigError   0          4m32s
too-big    0/1     Pending                      0          4m32s
```

고장의 절반만 나왔다. 되풀이해 죽고 있는 `bad-command`가 빠진 것이 가장 아프다. [18장](/study/kubernetes/18-pod-lifecycle)에서 본 대로 `CrashLoopBackOff`는 kubectl이 지어 보이는 말이고, 이 파드의 단계는 Running이다. 단계는 컨테이너가 죽고 있는지, 준비됐는지를 말해 주지 않는다. 그래서 한 칸만 믿지 않고 다섯 가지를 차례로 묻는다.

![파드가 목록에 있는지, RESTARTS와 STATUS와 READY가 어떤지, 부르면 답하는지를 차례로 묻고 저마다 볼 곳으로 갈라지는 순서](/images/study-kubernetes/57-where-to-look-light.png)
![파드가 목록에 있는지, RESTARTS와 STATUS와 READY가 어떤지, 부르면 답하는지를 차례로 묻고 저마다 볼 곳으로 갈라지는 순서](/images/study-kubernetes/57-where-to-look-dark.png)

왼쪽의 앞 네 물음은 `kubectl get pods` 한 번이면 답이 나온다. 걸리는 줄에서 오른쪽으로 빠져나가 거기 적힌 것을 본다. 어느 줄에서 걸리든 이상한 파드가 한 노드에만 몰려 있다면 파드보다 노드가 먼저다. 그 이야기는 4절에 있다.

::: warning 고치기 전에 옮겨 적는다
방금 배포한 뒤에 생긴 고장이라면 까닭을 찾기 전에 앞의 판으로 되돌린다([20장](/study/kubernetes/20-deployment)). 손님을 기다리게 하면서 공부할 일이 아니다. 다만 되돌리는 순간 고장 난 파드가 지워지고, [56장](/study/kubernetes/56-metrics-logs)에서 본 대로 로그와 `Last State`도 함께 사라진다. 되돌리기 전에 `kubectl describe pod`와 `kubectl logs --previous`의 출력을 파일로 옮겨 둔다. 파드째 남기고 싶으면 [14장](/study/kubernetes/14-objects-manifests)처럼 `app` 라벨을 바꿔 떼어 놓는다.
:::

## 2. 안 뜨는 파드

그림의 위쪽 네 갈래는 파드가 제대로 뜨지 못한 것이다. 파드마다 `describe`를 치기 전에, 네임스페이스에 쌓인 경고를 한 번에 본다.

```bash
kubectl events --types=Warning
```

```text
…   REASON             OBJECT                             MESSAGE
…   FailedScheduling   Pod/too-big                        0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient memory. …
…   FailedCreate       ReplicaSet/no-account-77bdc899bc   Error creating: pods "no-account-77bdc899bc-" is forbidden: … serviceaccount "crop-bot" not found
…   Failed             Pod/bad-command                    Error: failed to create containerd task: … exec: "pyhton": executable file not found in $PATH
…   BackOff            Pod/leaky                          Back-off restarting failed container app in pod leaky_farm(…)
…   Failed             Pod/no-image                       Failed to pull image "farm-api:9.9": … pull access denied, repository does not exist or may require authorization …
…   Unhealthy          Pod/not-ready                      Readiness probe failed: HTTP probe failed with statuscode: 404
…   FailedMount        Pod/no-file                        MountVolume.SetUp failed for volume "map" : configmap "crop-list" not found
…   Failed             Pod/no-key                         Error: couldn't find key passwd in Secret farm/farm-db
```

되풀이된 줄은 덜어 내고 하나에 한 줄씩만 남겼다. 여덟 가지 고장이 다 있고, 일곱은 까닭까지 적혀 있다. 명령 하나로 거의 끝난 셈이다.

목록에 없던 여덟째도 여기서 나왔다. `no-account`는 파드가 아니라 레플리카셋의 이름으로 이벤트를 남겼다. 파드를 만들려다 거절당했으니 파드의 목록에는 없는 것이 당연하다. `kubectl get deployment no-account`를 치면 `0/1`이라고만 나온다. 거절하는 문은 여럿이라 할당량([25장](/study/kubernetes/25-requests-limits))이나 파드 보안([45장](/study/kubernetes/45-pod-security))에 걸려도 똑같이 보인다. 어느 문에서 막혔는지는 메시지에 적힌 말로 가리고, 그 목록은 [46장](/study/kubernetes/46-admission-policy)의 2절에 있다.

`no-file`과 `no-key`는 견주어 볼 만하다. 둘 다 넣어 줄 값이 없어서 멈췄는데 `STATUS`가 다르다. 환경 변수로 읽으려던 쪽은 `CreateContainerConfigError`이고, 볼륨으로 붙이려던 쪽은 `ContainerCreating`에 머문다. 뒤의 것은 이미지를 받느라 늦는 것처럼 보여 마냥 기다리기 쉽다. `ContainerCreating`이 1분을 넘기면 이벤트를 본다. 둘 다 빠진 것을 채워 주면 파드를 지우지 않아도 저절로 풀린다.

다른 이름을 만나면 이 표에서 찾는다.

| STATUS | 까닭 | 먼저 볼 것 | 장 |
|---|---|---|---:|
| `Pending` | 놓을 노드나 디스크가 없다 | 이벤트 | 26, 40 |
| `ContainerCreating` | 볼륨이나 주소를 못 받았다 | 이벤트 | 31, 41 |
| `Init:0/1`, `Init:Error` | 초기화 컨테이너가 안 끝났다 | `logs -c 이름` | 18 |
| `ImagePullBackOff` | 이미지를 받지 못했다 | 이벤트 | 4, 12 |
| `InvalidImageName` | 이미지 이름의 모양이 틀렸다 | 이벤트 | 4 |
| `CreateContainerConfigError` | 값이 없거나 root 이미지다 | 이벤트 | 21, 45 |
| `RunContainerError` | 첫 실행 파일이 없다 | `Last State` | 5 |
| `CrashLoopBackOff`, `Error` | 떴다가 끝난다 | `logs --previous` | 18 |
| `OOMKilled` | 메모리 한도를 넘었다 | `Last State` | 25 |
| `Running`인데 `0/1` | 준비되지 않았다 | 이벤트, `logs` | 19 |
| `ContainerStatusUnknown` | 노드에서 쫓겨났다 | `describe` | 28 |
| `Terminating`에 머문다 | 노드가 끊겼거나 finalizer가 있다 | `describe` | 14, 27 |

`ImagePullBackOff`와 `CrashLoopBackOff`의 뒤에 붙은 `BackOff`는 다시 해 보기 전에 쉬고 있다는 말이다. 쉬는 시간이 끝나 다시 해 보는 순간에는 `ErrImagePull`이나 `Error`로 잠깐 바뀐다. 같은 고장의 두 얼굴이니 따로 찾지 않는다.

### 죽은 까닭은 Last State에

이벤트만으로 풀리지 않은 하나가 `leaky`다. `Back-off restarting failed container`는 자꾸 죽어서 쉬게 한다는 말일 뿐, 왜 죽는지는 아니다. 컨테이너가 끝난 까닭은 파드의 `Last State`에 있다.

```bash
kubectl describe pod leaky
kubectl logs leaky --previous --tail=2
```

```text
…
    State:          Running
      Started:      Mon, 28 Dec 2026 13:28:19 +0000
    Last State:     Terminated
      Reason:       OOMKilled
      Exit Code:    137
      Started:      Mon, 28 Dec 2026 13:26:39 +0000
      Finished:     Mon, 28 Dec 2026 13:28:07 +0000
…

43 MB
44 MB
```

25장에서 본 메모리 초과다. 한 번 도는 데 1분 28초가 걸리니, 그사이에 목록을 본 사람에게는 늘 `1/1 Running`이다. 고장을 알려 주는 것은 `RESTARTS` 한 칸뿐이다.

`bad-command`는 반대로 로그가 비어 있다. `Last State`를 보면 까닭이 `StartError`이고 종료 코드는 128이다. 앱이 한 줄도 실행되지 못했으니 남긴 말도 없다. 로그가 비었을 때 종료 코드가 실마리가 되는 일은 이것 말고도 많다.

| 종료 코드 | 뜻 | 볼 것 |
|---:|---|---|
| 0 | 할 일을 마치고 끝났다 | 앱이 뒤로 물러나지 않았나 |
| 1 | 앱이 오류를 내고 끝났다 | `logs --previous` |
| 126 | 실행 권한이 없는 파일이다 | 파일의 권한 |
| 127 | 셸이 그런 명령을 못 찾았다 | 명령의 철자, 이미지 |
| 128 | 컨테이너를 시작하지 못했다 | `Last State`의 메시지 |
| 137 | 강제로 끝났다(SIGKILL) | 까닭이 `OOMKilled`인가 |
| 139 | 엉뚱한 메모리를 건드렸다 | 앱과 라이브러리의 판 |
| 143 | 끝내라는 말을 듣고 끝났다 | 누가 끝냈나 |
| 255 | CPU가 다른 이미지일 수 있다 | 로그의 `exec format error` |

127과 128은 헷갈리기 쉽다. `command: [sh, -c, pyhton app.py]`처럼 셸을 거치면 셸이 뜬 다음 명령을 못 찾은 것이라 127이고, 로그에 `pyhton: not found`가 남는다. `bad-command`처럼 바로 실행하면 컨테이너가 시작도 못 해 128이다. 137도 메모리 때문이라고 단정하지 않는다. 까닭이 `Error`라면 [18장](/study/kubernetes/18-pod-lifecycle)의 유예 시간을 넘겼거나 [19장](/study/kubernetes/19-probes)의 liveness 프로브가 실패해 끝난 것이고, 뒤의 것은 이벤트에 `failed liveness probe`가 있다.

::: info kind에서 OOMKilled가 Error로 보일 때
kind는 노드 셋이 커널 하나를 나눠 쓴다. 노드들이 [커널의 한도](https://kind.sigs.k8s.io/docs/user/known-issues/#pod-errors-due-to-too-many-open-files)(`fs.inotify.max_user_instances`)를 다 써 버리면 containerd가 메모리 초과를 알아채지 못해, 까닭이 `OOMKilled` 대신 `Error`로 적힌다. 137인데 다른 까닭이 보이지 않으면 이것도 의심한다. 운영 노드는 저마다 커널이 따로라 거의 겪지 않는다.
:::

### 앱이 마지막 말을 남기게

로그를 따로 뒤지지 않게 하는 한 줄이 있다. 컨테이너의 `image`와 나란히 `terminationMessagePolicy: FallbackToLogsOnError`를 적어 두면, 앱이 오류로 끝날 때 로그의 끝부분이 [파드의 상태에 함께 적힌다](https://kubernetes.io/docs/tasks/debug/debug-application/determine-reason-pod-failure/). 18장의 `typo`처럼 `PORT`에 `8080a`를 준 파드에 이 줄을 넣고 `describe`로 본 모습이다.

```text
…
    Last State:   Terminated
      Reason:     Error
      Message:    Traceback (most recent call last):
  …
ValueError: invalid literal for int() with base 10: '8080a'

      Exit Code:    1
…
```

까닭과 종료 코드와 앱의 마지막 말이 한자리에 모인다. 80줄이나 2048바이트까지만 담기지만, 오류 하나를 읽기에는 넉넉하다. 새로 만드는 매니페스트에는 넣어 두기를 권한다.

::: details 이벤트와 로그에 나오는 문장 모음
| 문장의 한 토막 | 뜻 |
|---|---|
| `pull access denied, repository does not exist` | 그런 저장소가 없거나 비공개다 |
| `docker.io/library/nginx:9.9.9: not found` | 저장소는 있는데 그 태그가 없다 |
| `lookup registry.saessak.example …: no such host` | 레지스트리의 주소가 틀렸다 |
| `repository name … must be lowercase` | 이미지 이름에 대문자가 있다 |
| `configmap "…" not found` | 컨피그맵이 없거나 다른 네임스페이스에 있다 |
| `couldn't find key … in Secret` | 시크릿은 있는데 그 키가 없다 |
| `image will run as root` | `runAsNonRoot`인데 이미지가 root로 뜨려 한다 |
| `Insufficient cpu`, `Insufficient memory` | 노드에 남은 자리보다 요청이 크다 |
| `didn't match Pod's node affinity/selector` | 파드가 고른 라벨이 노드에 없다 |
| `persistentvolumeclaim "…" not found` | PVC의 이름이나 네임스페이스가 틀렸다 |
| `unbound immediate PersistentVolumeClaims` | PVC가 묶이지 않았다. PVC의 이벤트를 본다 |
| `executable file not found in $PATH` | 첫 실행 파일이 이미지에 없다 |
| `serviceaccount "…" not found` | 서비스 어카운트를 만들지 않았다 |

`untolerated taint(s)`가 하나 섞여 있는 것은 대개 컨트롤 플레인 노드를 센 것이라 고장이 아니다.
:::

다 보았으면 `kubectl delete -f broken.yaml --now`로 치운다.

## 3. 떴는데 접속이 안 될 때

여덟을 치우자마자 개발자에게서 진짜 연락이 왔다. 밭 지도를 보여 주는 `farm-map`을 올렸는데, farm-api에서 부르면 안 된다는 것이다. 그런데 자기 노트북에서 `port-forward`로 열면 잘 나온다고 한다. 까닭은 매니페스트 안에 있지만, 눈으로 찾지 말고 명령으로 좁혀 가 보자.

```yaml
# farm-map.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-map
spec:
  selector:
    matchLabels:
      app: farm-map
  template:
    metadata:
      labels:
        app: farm-map
    spec:
      containers:
        - name: map
          image: farm-api:2.0       # 파이썬이 들어 있어 빌려 쓴다
          command: [python, -m, http.server, "8080", --bind, 127.0.0.1]
---
apiVersion: v1
kind: Service
metadata:
  name: farm-map
spec:
  selector:
    app: farm-map
  ports:
    - port: 80
      targetPort: 8080
```

파드는 `1/1 Running`이고 `RESTARTS`도 0이다. 그림의 마지막 물음까지 내려왔으니 이제 볼 것은 파드가 아니라 길이다. 손님이 밖에서 부르다 실패한 것이라면 먼저 클러스터 안에서 같은 서비스를 불러 본다. 안에서 되면 인그레스나 게이트웨이를, 안에서도 안 되면 서비스부터 본다. 이번에는 안에서 부르다 실패했으니 서비스부터 시작한다.

```bash
kubectl apply -f farm-map.yaml
kubectl rollout status deployment/farm-map
kubectl exec deployment/farm-api -- wget -T 5 -O- http://farm-map
```

```text
…
Connecting to farm-map (10.96.108.206:80)
wget: can't connect to remote host (10.96.108.206): Connection refused
command terminated with exit code 1
```

괄호 안에 주소가 나왔으니 이름은 풀렸다. 그리고 기다리지 않고 바로 거절당했다. 이 두 가지만으로도 볼 곳이 크게 줄어든다.

| 부르는 쪽에 보이는 것 | 뜻 | 볼 곳 | 장 |
|---|---|---|---:|
| 바로 `Name does not resolve` | 그런 이름이 없다 | 이름, 네임스페이스 | 35 |
| 5초 뒤 `Try again` | DNS의 답이 없다 | CoreDNS, 가는 길 | 35, 38 |
| 바로 `refused` | 닿았는데 받는 이가 없다 | `Endpoints`, `targetPort` | 32 |
| `timed out` | 가다가 버려졌다 | 네트워크 폴리시, 서비스에 없는 포트 | 34, 38 |
| 404, 500, 503 | 누군가 답은 했다 | 문인가, 앱인가 | 36, 37 |

앞의 두 줄은 앱의 이미지로 본 말이라 프로그램에 따라 달라진다. busybox의 `wget`은 두 경우 모두 `bad address`라고 하니 걸린 시간으로 가른다. 시간 초과는 파드가 뜬 노드가 끊겼을 때도 나오는데, 그 이야기는 4절에 있다. 우리는 셋째 줄이다. 한 걸음 안으로 들어가 서비스 뒤를 본다.

```bash
kubectl describe service farm-map
```

```text
…
Selector:                 app=farm-map
…
TargetPort:               8080/TCP
Endpoints:                10.244.2.114:8080
…
```

`Endpoints:`가 비어 있었다면 여기서 끝났을 것이다. 그때는 [32장](/study/kubernetes/32-service)에서처럼 엔드포인트슬라이스를 함께 본다. 거기에도 주소가 없으면 셀렉터에 맞는 파드가 없는 것이고, 주소는 있는데 `Endpoints:`만 비었으면 파드가 준비되지 않은 것이다. 지금은 준비된 파드의 주소가 제대로 있다. 그렇다면 서비스를 빼고 그 주소를 바로 불러 본다.

```bash
kubectl exec deployment/farm-api -- wget -T 5 -O- http://10.244.2.114:8080
```

```text
Connecting to 10.244.2.114:8080 (10.244.2.114:8080)
wget: can't connect to remote host (10.244.2.114): Connection refused
command terminated with exit code 1
```

서비스를 빼도 똑같이 거절당한다. 서비스는 죄가 없고, 파드까지 가는 길도 막히지 않았다. 남은 것은 파드의 안이다. 들어가서 앱이 어디에서 듣고 있는지 본다.

```bash
kubectl exec deployment/farm-map -- netstat -ltn
```

```text
Active Internet connections (only servers)
Proto Recv-Q Send-Q Local Address           Foreign Address         State
tcp        0      0 127.0.0.1:8080          0.0.0.0:*               LISTEN
```

`127.0.0.1:8080`에서만 듣고 있다. [7장](/study/kubernetes/07-container-network)에서 컨테이너로 겪은 일이 파드에서 되풀이됐다. 이 주소는 파드 안에서 자기 자신을 부를 때만 통한다. 서비스는 파드의 IP로 보내므로 그 요청을 받는 이가 없다. 매니페스트의 `127.0.0.1`을 `0.0.0.0`으로 고쳐 다시 넣으면 `200 OK`가 온다.

개발자의 노트북에서는 왜 됐을까. [33장](/study/kubernetes/33-nodeport-loadbalancer)에서 `port-forward`는 노드의 kubelet을 거쳐 파드 안에서 나온다고 했다. 파드 안의 `127.0.0.1`을 부르는 셈이라 이 고장이 보이지 않는다. 서비스의 셀렉터가 틀려도, 네트워크 폴리시가 막아도 마찬가지로 `port-forward`는 된다. 그러니 `port-forward`로 된다는 말은 앱이 돌고 있다는 뜻으로만 듣고, 건너뛴 것들을 살핀다.

매니페스트에 readiness 프로브가 있었다면 이 고장은 배포할 때 드러났다. 프로브도 파드의 IP로 물으므로 `0/1`에 머물고, 롤아웃은 거기서 멈췄을 것이다.

## 4. 노드가 이상할 때

파드도 길도 하나하나는 멀쩡해 보이는데 고장이 끊이지 않을 때가 있다. 이럴 때는 `-o wide`로 노드를 함께 본다. 이상한 파드가 모두 한 노드에 있다면 파드를 하나씩 고치는 것은 헛일이다.

```bash
kubectl get nodes
kubectl describe node saessak-worker
```

```text
…
Lease:
  HolderIdentity:  saessak-worker
  AcquireTime:     <unset>
  RenewTime:       Mon, 28 Dec 2026 13:22:51 +0000
Conditions:
  Type             Status  …   Reason                       Message
  ----             ------  …   ------                       -------
  MemoryPressure   False   …   KubeletHasSufficientMemory   kubelet has sufficient memory available
  DiskPressure     False   …   KubeletHasNoDiskPressure     kubelet has no disk pressure
  PIDPressure      False   …   KubeletHasSufficientPID      kubelet has sufficient PID available
  Ready            True    …   KubeletReady                 kubelet is posting ready status
…
```

건강한 노드는 이렇게 `Ready`만 `True`이고 나머지는 `False`다. `RenewTime`은 kubelet이 살아 있다고 마지막으로 적은 때다. 10초마다 새로 적으므로, 지금보다 1분 넘게 뒤처져 있으면 소식이 끊긴 것이다. 그때 `Ready`는 `False`가 아니라 `Unknown`이 되고 목록에는 `NotReady`로 나온다. 끊기고 50초쯤 지나야 이렇게 바뀌고, 파드가 다른 노드로 옮겨지는 것은 거기서 5분이 더 지난 뒤다([27장](/study/kubernetes/27-taints-spread)). 그동안 목록의 `STATUS`에는 여전히 `Running`이 나오니 속지 않아야 한다.

나머지 셋은 메모리와 디스크, 프로세스의 수가 바닥나고 있다는 표시다. 하나라도 `True`가 되면 kubelet이 파드를 내보내기 시작하고([28장](/study/kubernetes/28-priority-eviction)), 노드에는 새 파드를 막는 테인트가 붙는다. 다만 메모리가 모자랄 때 막히는 것은 요청도 한도도 적지 않은 `BestEffort` 파드뿐이다. 요청을 적은 파드는 [이 테인트를 견디도록](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/#taint-nodes-by-condition) 만들어져 계속 들어온다.

`NotReady`라면 노드에 들어가 kubelet부터 본다. kind에서는 `docker exec`로, 운영에서는 SSH나 클라우드의 접속 도구로 들어간다.

```bash
docker exec saessak-worker systemctl is-active kubelet containerd
docker exec saessak-worker crictl ps --name map
docker exec saessak-worker df -h /var
docker exec saessak-worker journalctl -u kubelet -n 50 --no-pager
```

```text
active
active

CONTAINER       IMAGE           CREATED          STATE     NAME   …   POD                         NAMESPACE
ca8f789b7015a   a5bfe1f11f172   13 seconds ago   Running   map    …   farm-map-598588d4f6-rw9wz   farm

Filesystem      Size  Used Avail Use% Mounted on
/dev/vdb1        40G   14G   24G  36% /var
…
```

순서에 뜻이 있다. kubelet과 containerd가 `active`인지, 컨테이너가 떠 있는지, 디스크가 찼는지를 보고 나서 kubelet의 로그를 읽는다. `crictl`은 API 서버를 거치지 않고 containerd에 바로 묻는 명령이라, 클러스터와 연락이 끊긴 노드에서도 무엇이 떠 있는지 볼 수 있다. kubelet이 멈춰 있으면 로그의 끝에 까닭이 있다. 잘못 고친 설정 파일이나 만료된 인증서가 흔하다.

노드가 `Ready`인데 거기 뜬 파드만 `kubectl logs`와 `kubectl exec`가 안 된다면 kubelet의 10250번으로 가는 길이 막힌 것이다. 이렇게 안 되는 일을 보고 멈춘 부품을 짚는 목록은 [13장](/study/kubernetes/13-cluster-components)의 끝에 있다.

`kubectl`의 명령이 하나도 안 될 때는 파드도 노드도 볼 수 없으니 접속부터 푼다. `x509: certificate has expired`나 `You must be logged in to the server`가 나오면 인증서의 문제이고, 둘을 가르는 법은 [51장](/study/kubernetes/51-certificates-access)의 2절에 있다. `connection refused`라면 API 서버가 멈춘 것이라 컨트롤 플레인 노드에 들어가 `crictl ps -a`로 죽은 컨테이너를 찾는다([48장](/study/kubernetes/48-kubeadm)).

## 5. 도구가 없는 이미지 들여다보기

farm-map은 이미지에 `netstat`이 있어서 쉽게 풀렸다. [6장](/study/kubernetes/06-small-safe-images)처럼 줄인 이미지에는 셸조차 없다. 클러스터에 이미 그런 파드가 있으니 들어가 보자.

```bash
kubectl exec -n kube-system deployment/coredns -- sh
```

```text
error: … exec: "sh": executable file not found in $PATH
```

이런 파드에는 도구가 든 컨테이너를 곁에 붙인다. 이미 떠 있는 파드에 나중에 끼워 넣는 컨테이너를 **임시 컨테이너**(ephemeral container)라고 하고, `kubectl debug`가 만들어 준다. 파드를 다시 띄우지 않으므로 고장 난 모습 그대로 볼 수 있다. farm-api 파드 하나를 골라 붙여 본다.

```bash
kubectl debug -it farm-api-7c9776f797-f8wzg --image=busybox:1.37 --target=api -- sh
```

그런데 아무리 기다려도 프롬프트가 나오지 않는다. `Ctrl+C`로 끊고 2절에서 하던 대로 이벤트를 보면 까닭이 있다.

```text
Error: container has runAsNonRoot and image will run as root (…, container: debugger-pjsfx)
```

45장에서 farm-api의 파드에 `runAsNonRoot`를 적어 두었다. 나중에 붙인 컨테이너도 같은 파드라 이 규칙을 따라야 하는데, busybox는 root로 뜨는 이미지다. 앱과 같은 사용자로 뜨게 하는 설정을 파일로 하나 만들어 함께 준다.

```yaml
# debug.yaml
securityContext:
  runAsUser: 10001        # farm-api의 사용자
```

```bash
kubectl debug -it farm-api-7c9776f797-f8wzg --image=busybox:1.37 --target=api \
  --profile=restricted --custom=debug.yaml -- sh
```

`--profile=restricted`는 붙이는 컨테이너를 45장의 `restricted`에 맞게 만들어 준다. 적지 않으면 `general`이라는 프로필로 뜨는데, 권한 조각을 하나 더하므로 `restricted`를 건 네임스페이스에서는 거절당한다. 두 옵션을 함께 주면 어느 쪽 네임스페이스에서도 된다. 프롬프트가 나오면 안에서 친다.

```bash
ps
netstat -ltn
wget -qO- http://127.0.0.1:8080/readyz
ls /proc/1/root/app
```

```text
PID   USER     TIME  COMMAND
    1 10001     0:00 python app.py
   22 10001     0:00 sh
   37 10001     0:00 ps

Active Internet connections (only servers)
Proto Recv-Q Send-Q Local Address           Foreign Address         State
tcp        0      0 0.0.0.0:8080            0.0.0.0:*               LISTEN

{"ready": true}

app.py
requirements.txt
```

busybox로 떴는데 farm-api의 프로세스가 1번으로 보인다. `--target=api`를 준 덕이다. 이것을 빼면 네트워크만 함께 쓰고 프로세스는 자기 것만 보인다. 앱의 파일은 `/proc/1/root` 아래에 있다. `debug.yaml`의 번호는 앱에 맞춰 바꾼다. 다른 번호로 떠도 프로세스는 보이지만, 앱의 파일을 열면 `Permission denied`가 나온다.

붙인 것은 떼어 낼 수 없다. 셸에서 나가면 멈추지만 파드의 기록에는 남아 있다가 파드가 지워질 때 함께 사라진다. 다 보았으면 파드를 지워 새것으로 바꾼다.

::: warning 볼 수 있는 것은 비밀번호까지다
앱의 프로세스가 보이면 환경 변수도 읽을 수 있고, 거기에는 `DB_PASSWORD`가 들어 있다. 셸에서 친 말과 출력은 그 컨테이너의 로그에도 남는다. 그래서 임시 컨테이너를 붙이는 권한(`pods/ephemeralcontainers`)은 [따로 떨어져 있고](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/#ephemeral-container-permissions), 기본으로 들어 있는 `edit`와 `admin` 롤에도 없다. [43장](/study/kubernetes/43-auth-rbac)처럼 맡을 사람에게만 준다.
:::

### 뜨자마자 죽는 파드

붙일 틈도 없이 죽는 파드는 사본을 만들어 본다. 2절의 `bad-command`로 해 보자(치웠다면 `broken.yaml`을 다시 넣는다). 같은 틀로 파드를 하나 더 만들되 실행할 명령만 셸로 바꾼다.

```bash
kubectl debug -it bad-command --copy-to=bad-command-debug --container=app -- sh
```

사본은 앱 대신 셸을 띄우니 죽지 않는다. 안에서 `which pyhton python`을 치면 `/usr/local/bin/python`만 나와 오타가 드러난다. 앱을 손으로 띄워 보며 환경 변수나 설정 파일을 하나씩 바꿔 볼 수도 있다. 사본에는 라벨이 붙지 않아 서비스의 요청이 오지 않으니 손님 걱정은 없다. 다 보면 `kubectl delete pod bad-command-debug --now`로 지운다.

### 노드에 들어가기

SSH가 없는 노드도 같은 명령으로 볼 수 있다. 노드의 이름을 주면 그 노드의 파일을 `/host`에 붙인 파드를 띄워 준다.

```bash
kubectl debug -it node/saessak-worker --image=busybox:1.37 -- chroot /host sh
```

여기서는 4절의 `systemctl`, `journalctl`, `crictl`이 그대로 된다. 런타임에 따라 `chroot`를 거절하기도 하는데, 그때는 `--profile=sysadmin`을 더한다. 노드의 root가 되는 것이나 마찬가지라 `restricted`를 건 네임스페이스에서는 어떤 프로필로도 뜨지 않는다. 나간 뒤에도 `node-debugger-saessak-worker-…`라는 파드가 `Completed`로 남으니 잊지 말고 지운다.

이 장에서 일부러 만든 고장도 마저 치운다. 다음 장은 멀쩡한 앱만 뜬 방에서 시작한다.

```bash
kubectl delete -f broken.yaml -f farm-map.yaml --ignore-not-found --now
```

::: tip 핵심 정리
- 파드가 목록에 있는지 보고 `RESTARTS`, `STATUS`, `READY`를 차례로 읽는다. `Running`이라고 멀쩡한 것이 아니고, 단계로 거르면 되풀이해 죽는 파드를 놓친다.
- 뜨기 전에 막혔으면 이벤트를, 떴다가 죽으면 `Last State`와 `logs --previous`를 본다. 파드가 아예 없으면 레플리카셋의 이벤트에 까닭이 있다.
- 137은 강제로 끝났다는 뜻일 뿐이다. 까닭이 `OOMKilled`인지 함께 본다. 셸이 못 찾은 명령은 127, 첫 실행 파일이 없으면 128이다.
- 접속이 안 되면 서비스, 파드의 주소, 파드 안의 차례로 한 걸음씩 불러 본다. 바로 거절되면 받는 이가 없는 것이고, 시간이 초과되면 길이 막힌 것이다.
- `port-forward`는 서비스와 네트워크 폴리시와 파드의 IP를 건너뛴다. 된다고 해서 서비스까지 된다는 뜻은 아니다.
- 도구가 없는 파드에는 `kubectl debug`로 임시 컨테이너를 붙이고, 바로 죽는 파드는 `--copy-to`로 사본을 만든다.
:::

## 문제로 확인하기

::: quiz 확인
`kubectl get pods`의 결과가 이렇다. `--field-selector=status.phase!=Running`을 붙여 다시 치면 몇 줄(파드 몇 개)이 나오는가?

```text
NAME          READY   STATUS             RESTARTS      AGE
api           1/1     Running            0             2d
api-new       0/1     ImagePullBackOff   0             5m
map           0/1     CrashLoopBackOff   6 (40s ago)   9m
stats-28441   0/1     Completed          0             6h
web           0/1     Running            0             3m
worker        0/1     Pending            0             3m
```

답: 3 | 3개 | 3줄 | 셋

단계가 Running이 아닌 것은 셋이다. `api-new`와 `worker`는 컨테이너가 뜬 적이 없으니 Pending이고, `stats-28441`은 할 일을 마쳤으니 Succeeded다.

정작 손봐야 할 `map`과 `web`은 빠진다. 되풀이해 죽는 `map`도, 준비되지 않은 `web`도 단계는 Running이다. 거꾸로 고장이 아닌 `stats-28441`은 나온다. 이 조건 하나로 고장을 찾으면 안 되는 까닭이다.
:::

::: quiz 확인
farm-api가 바쁜 시간마다 한두 번씩 다시 시작한다. 파드의 `describe`에서 관계있는 줄만 뽑았다. 가장 먼저 할 일은 무엇인가?

```text
    Last State:     Terminated
      Reason:       Error
      Exit Code:    137
…
  Warning  Unhealthy  …  Liveness probe failed: Get "http://10.244.2.31:8080/healthz": context deadline exceeded
  Normal   Killing    …  Container api failed liveness probe, will be restarted
```

1. 메모리 한도를 두 배로 올린다
2. 이미지의 실행 파일과 명령의 철자를 확인한다
3. 바쁠 때 `/healthz`가 왜 늦는지 보고, 프로브의 시간과 횟수를 다시 정한다
4. 노드를 하나 늘려 파드를 옮긴다

답: 3

137은 강제로 끝났다는 뜻이고, 누가 끝냈는지는 이벤트에 있다. liveness 프로브가 제때 답을 받지 못해 kubelet이 끝냈다. 앱이 바빠서 늦었을 뿐인데 다시 시작시키면 남은 파드가 더 바빠져 고장이 커진다.

메모리 때문이었다면 까닭이 `Error`가 아니라 `OOMKilled`였을 것이다. 실행 파일이 없었다면 128로, 처음부터 한 번도 뜨지 못했을 것이다.
:::

::: quiz 확인
새 네임스페이스로 옮긴 뒤로 farm-web에서 farm-api를 부르면 3초 뒤에 이렇게 끝난다. 파드는 모두 `1/1 Running`이다. 어디를 먼저 보는 것이 맞는가?

```text
Connecting to farm-api (10.96.40.12:80)
wget: download timed out
```

`kubectl describe service farm-api`의 `Endpoints:`에는 주소가 둘 있고, `kubectl port-forward service/farm-api 8080:80`으로 열어 부르면 200이 나온다.

1. `kubectl get networkpolicy`로 이 네임스페이스에 걸린 폴리시를 본다
2. farm-api의 셀렉터와 파드의 라벨을 맞춰 본다
3. CoreDNS의 파드와 로그를 본다
4. farm-api가 `127.0.0.1`에서만 듣는지 본다

답: 1

이름은 풀렸고, 뒤에 준비된 파드도 있고, 앱도 답한다. 그런데 거절이 아니라 시간이 다 됐으니 보낸 것이 가다가 버려진 것이다. `port-forward`는 네트워크 폴리시를 지나지 않아 200이 나온다.

셀렉터가 틀렸다면 `Endpoints:`가 비었을 것이다. DNS가 문제였다면 괄호 안에 주소가 나오지 않는다. `127.0.0.1`에서만 듣고 있었다면 시간 초과가 아니라 바로 거절당한다.
:::

## 다음 챕터

[CRD: 나만의 오브젝트](/study/kubernetes/58-crd)부터는 쿠버네티스를 넓힌다. 파드나 서비스처럼 쿠버네티스가 원래 아는 것 말고, 새싹농장만의 오브젝트를 하나 만들어 `kubectl`로 다뤄 본다.
