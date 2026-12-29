---
title: "파드의 한살이"
description: "파드가 뜨고, 죽고, 다시 뜨고, 끝나는 동안 벌어지는 일을 차례로 따라간다. 새 판을 올리는 동안 끊기는 요청을 직접 세어 보고, 설정 몇 줄로 줄인다."
date: 2026-12-24
tags: [쿠버네티스, 파드, CrashLoopBackOff, 초기화 컨테이너, 사이드카, SIGTERM, preStop]
prev: /study/kubernetes/17-pod
next: /study/kubernetes/19-probes
---

# 파드의 한살이

## 면접 질문

::: details Q1. (기본) `CrashLoopBackOff`는 무슨 뜻이고, 어디부터 보는가?
컨테이너가 떴다가 곧 죽는 일이 되풀이되어, 다음에 다시 시작할 때까지 쉬고 있다는 뜻이다. 오류의 이름이 아니라 기다리는 중이라는 표시라서 까닭은 따로 찾아야 한다. 컨테이너가 한 번은 떴으니 로그가 있다. `kubectl logs`로 죽기 전에 남긴 말을 보고, 그새 다시 떴다면 `--previous`를 붙여 앞서 죽은 것의 로그를 본다. `kubectl describe pod`의 `Last State`에는 종료 코드가 있다. 쉬는 시간은 10초에서 두 배씩 늘어 5분까지 간다.
:::

::: details Q2. (기본) 파드를 지우면 무슨 일이 어떤 순서로 벌어지는가?
API 서버가 파드에 마감 시각을 적으면 파드가 `Terminating`이 된다. 그 소식을 듣고 두 쪽이 함께 움직인다. 노드의 kubelet은 preStop이 있으면 먼저 돌리고 컨테이너의 1번 프로세스에 SIGTERM을 보낸다. 서비스 쪽은 그 파드를 요청 받을 목록에서 뺀다. 기본 30초의 유예 시간 안에 앱이 스스로 끝나면 거기서 마치고, 남아 있으면 SIGKILL로 강제로 끝낸다. 유예 시간은 preStop이 도는 시간까지 합친 것이다.
:::

::: details Q3. (기본) 초기화 컨테이너와 사이드카는 무엇이 다른가?
초기화 컨테이너는 앱보다 먼저 돌고 끝난다. 여럿이면 적은 차례대로 하나씩 돌고, 모두 성공해야 앱이 뜬다. 사이드카는 앱보다 먼저 떠서 앱이 사는 동안 곁에서 계속 돌고, 앱이 끝난 다음에 끝난다. 둘 다 `initContainers`에 적는데, 사이드카에는 `restartPolicy: Always`를 붙인다. 준비 작업은 초기화 컨테이너에, 로그를 옮기거나 통신을 대신하는 일은 사이드카에 맡긴다.
:::

::: details Q4. (심화) 롤링 업데이트를 하는데도 요청이 끊기는 까닭은 무엇이고, 어떻게 막는가?
옛 파드를 지울 때 앱에 SIGTERM을 보내는 일과 서비스의 목록에서 빼는 일이 동시에 시작되기 때문이다. 앱이 먼저 문을 닫으면, 노드의 규칙이 바뀌기 전까지 들어온 요청은 닫힌 문으로 가서 거절된다. preStop에 `sleep` 5초를 두면 앱은 그동안 계속 답하고, 규칙이 바뀐 뒤에 SIGTERM을 받는다. 준비되기 전의 새 파드로 요청이 가는 것은 다른 문제라서 readiness 프로브로 막는다. 둘 다 있어야 한다.
:::

::: details Q5. (심화) `kubectl get pods`의 STATUS와 파드의 단계(phase)는 어떻게 다른가?
단계는 클러스터에 저장된 값으로 Pending, Running, Succeeded, Failed, Unknown 다섯뿐이고, Unknown은 이제 쓰이지 않는다. STATUS는 kubectl이 단계와 컨테이너의 상태를 보고 사람이 읽기 좋게 지어 보이는 말이다. 그래서 STATUS가 `CrashLoopBackOff`인 파드의 단계는 Running이고, `ErrImagePull`인 파드의 단계는 Pending이다. 단계로 거르는 스크립트를 만들면 자꾸 죽는 파드를 멀쩡한 것으로 세기 쉽다.
:::

::: info 학습 목표
- `kubectl get pods`의 STATUS를 보고 파드가 어디까지 왔는지, 이벤트와 로그 가운데 무엇을 볼지 고를 수 있다.
- 자꾸 죽는 컨테이너의 로그와 종료 코드를 찾아 까닭을 짚을 수 있다.
- 앱보다 먼저 끝나야 하는 일과 앱 곁에서 계속 돌아야 하는 일을 매니페스트에 나눠 적을 수 있다.
- 파드를 지울 때 벌어지는 일을 순서대로 설명하고, 지우는 데 30초가 걸리는 앱을 고칠 수 있다.
- 새 판을 올리는 동안 끊기는 요청을 세고, 유예 시간과 preStop을 정해 줄일 수 있다.
:::

::: tip 시작하기 전에
[17장](/study/kubernetes/17-pod)에서 만든 `farm-web-pod.yaml`을 고쳐 쓴다. farm-api 2.0이 셋 떠 있어야 한다.
:::

낮에 farm-api의 새 판을 올렸다. `rollout status`는 성공했다고 했고, 파드 셋은 모두 `Running`이었다. 그런데 조금 뒤 농장주 민지에게서 연락이 왔다. 작업 기록을 적고 저장을 누르니 오류 화면이 나왔는데, 다시 누르니 됐다고 한다. 시각을 물어보니 새 판을 올리던 바로 그때다.

소라는 로그를 뒤졌지만 오류는 남아 있지 않았다. 떠 있는 파드에는 아무 일도 없었고, 그때 답했을 옛 파드는 이미 사라졌다. 파드가 멀쩡히 떠 있는 동안이 아니라 뜨고 끝나는 짧은 틈에 무슨 일이 있었던 것이다. 그 틈을 찾으려고 소라는 파드의 한살이를 처음부터 따라가 보기로 했다.

## 1. Pending에서 Running까지

파드가 순하게 뜰 때는 볼 것이 없다. 몇 초 만에 `Running`이 되어 버린다. 그래서 일부러 중간에 멈추는 파드를 만들어 본다. 셋은 저마다 다른 데서 멈추게 했고, 마지막 하나는 한마디만 하고 끝나게 했다.

```bash
# 있지도 않은 라벨(disk=ssd)이 붙은 노드에만 놓으라고 한다
kubectl run no-seat --image=farm-api:2.0 --overrides='{"spec":{"nodeSelector":{"disk":"ssd"}}}'
# 굽지 않은 판을 쓴다
kubectl run no-image --image=farm-api:9.9
# 포트 번호 뒤에 글자가 딸려 들어갔다
kubectl run typo --image=farm-api:2.0 --env=PORT=8080a
# 한마디 하고 끝난다. 끝나도 다시 띄우지 않는다
kubectl run hello --image=busybox:1.37 --restart=Never -- echo 다 했다
```

10초쯤 뒤에 목록을 보면 넷의 `STATUS`가 모두 다르다. `no-image`와 `typo`는 다른 말로 바뀌기도 하니, 아래와 다르면 몇 초 뒤에 다시 쳐 본다.

```bash
kubectl get pods no-seat no-image typo hello
```

```text
NAME       READY   STATUS             RESTARTS     AGE
no-seat    0/1     Pending            0            7s
no-image   0/1     ErrImagePull       0            7s
typo       0/1     CrashLoopBackOff   1 (3s ago)   6s
hello      0/1     Completed          0            6s
```

위에서부터 파드가 지나는 길의 순서다. `no-seat`은 놓일 노드를 찾지 못했다. `no-image`는 노드까지는 정해졌는데 이미지를 받지 못했다. `typo`는 이미지를 받아 뜨기까지 했지만 자꾸 죽는다. `hello`는 할 일을 마치고 제대로 끝났다. `Completed`는 오류가 아니다. 다만 늘 떠 있어야 할 앱이 `Completed`라면, 할 일이 없다고 보고 스스로 끝나 버린 것이니 이상한 일이다.

`STATUS`는 사람이 읽기 좋게 kubectl이 지어 보이는 말이다. 클러스터에 실제로 적혀 있는 값은 따로 있고, 이쪽은 훨씬 거칠다.

```bash
kubectl get pods no-seat no-image typo hello -o custom-columns=NAME:.metadata.name,PHASE:.status.phase
```

```text
NAME       PHASE
no-seat    Pending
no-image   Pending
typo       Running
hello      Succeeded
```

이 값을 파드의 **단계**(phase)라고 한다. 아직 컨테이너가 뜨지 못했으면 Pending, 한 번이라도 떠서 돌고 있거나 다시 뜨려고 하면 Running이다. 컨테이너가 모두 끝났고 다시 띄우지도 않을 때는 둘로 갈린다. 모두 성공했으면 Succeeded, 하나라도 실패했으면 Failed다. 문서에는 Unknown까지 다섯이 나오는데, 이것은 이제 쓰이지 않는다.

![파드의 단계 Pending, Running, Succeeded와 Failed 안에서 벌어지는 일과 그때 보이는 STATUS](/images/study-kubernetes/18-phase-and-status-light.png)
![파드의 단계 Pending, Running, Succeeded와 Failed 안에서 벌어지는 일과 그때 보이는 STATUS](/images/study-kubernetes/18-phase-and-status-dark.png)

그림의 큰 상자가 단계, 아래에 적힌 말이 `STATUS`다. 가장 헷갈리는 것이 `typo`다. 앱은 한 번도 제대로 돌지 못했는데 단계는 Running이다. 단계는 파드 전체를 한마디로 줄인 값이라, 그 안에서 컨테이너가 돌고 있는지 죽어서 쉬고 있는지까지는 말해 주지 않는다. 컨테이너의 사정은 `describe`에 나온다.

```bash
kubectl describe pod typo
```

```text
…
    State:          Waiting
      Reason:       CrashLoopBackOff
    Last State:     Terminated
      Reason:       Error
      Exit Code:    1
…
```

컨테이너마다 상태가 따로 있고, 값은 기다림(Waiting), 도는 중(Running), 끝남(Terminated) 셋뿐이다. 옆에는 까닭(`Reason`)이 붙는다. `kubectl get`이 보여 준 `CrashLoopBackOff`도 `ErrImagePull`도 기다리는 까닭이었다.

어디서 멈췄는지 알면 어디를 볼지도 정해진다.

| STATUS | 멈춘 곳 | 먼저 볼 것 |
|---|---|---|
| `Pending` | 놓일 노드를 찾는 중 | `describe`의 이벤트 |
| `ErrImagePull` | 이미지를 받는 중 | `describe`의 이벤트 |
| `CrashLoopBackOff` | 뜬 다음 | `logs` |
| `Completed` | 끝까지 갔다 | `logs` |

가르는 기준은 컨테이너가 한 번이라도 떴느냐다. 뜬 적이 없으면 로그도 없다. `kubectl logs no-image`를 쳐 봐야 기다리는 중이라는 오류만 나온다. 그럴 때는 `describe`의 맨 아래 이벤트에 kubelet과 스케줄러가 적어 둔 말을 읽는다. 다른 이름의 `STATUS`를 만났을 때 찾아볼 목록은 [57장](/study/kubernetes/57-troubleshooting)에 있다.

## 2. 컨테이너가 죽으면

`typo`는 한 번 떴으니 로그가 있다.

```bash
kubectl logs typo
```

```text
Traceback (most recent call last):
  …
    server = ThreadingHTTPServer(("", int(os.environ.get("PORT", 8080))), Handler)
                                      ~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
ValueError: invalid literal for int() with base 10: '8080a'
```

`8080a`를 숫자로 바꾸다가 죽었다. 지금은 죽어서 쉬는 중이라 마지막으로 죽은 컨테이너의 로그가 그대로 나왔다. 이미 다시 떠서 돌고 있는 파드라면 로그도 새로 시작한 것이므로, `--previous`를 붙여 앞서 죽은 것의 로그를 봐야 한다.

까닭은 찾았는데, 그 사이에도 `RESTARTS`는 늘고 있다. 고쳐진 것이 없으니 몇 번을 다시 띄워도 같은 줄에서 죽는다. 그래도 kubelet은 계속 띄운다. 파드에 그러라고 적혀 있기 때문이다. 17장에서 기본값으로 채워져 있던 `restartPolicy: Always`가 그 줄이다.

| restartPolicy | 0으로 끝나면 | 다른 값으로 끝나면 |
|---|---|---|
| `Always` (기본) | 다시 시작한다 | 다시 시작한다 |
| `OnFailure` | 그대로 둔다 | 다시 시작한다 |
| `Never` | 그대로 둔다 | 그대로 둔다 |

0은 성공했다는 종료 코드다. 요청을 받는 앱은 성공으로든 실패로든 끝나면 안 되므로 `Always`가 맞고, 디플로이먼트는 이것만 받는다. 끝나는 것이 목표인 일에는 나머지 둘을 쓴다([24장](/study/kubernetes/24-job-cronjob)). `hello`는 `--restart=Never`로 띄웠기 때문에 `Completed`에 머물 수 있었다.

### 점점 길어지는 기다림

죽자마자 다시 띄우기를 되풀이하면 노드는 그 일만 하느라 바빠진다. 그래서 kubelet은 다시 죽을 때마다 쉬는 시간을 늘린다. 15분을 그대로 두었다가 다시 보았다.

```bash
kubectl get pod typo
kubectl get pod typo -o jsonpath='{.status.containerStatuses[0].state.waiting.message}'
```

```text
NAME   READY   STATUS             RESTARTS        AGE
typo   0/1     CrashLoopBackOff   7 (3m39s ago)   15m

back-off 5m0s restarting failed container=typo pod=typo_farm(…)
```

처음 죽었을 때는 곧바로 다시 띄운다. 두 번째부터는 10초, 20초, 40초로 두 배씩 쉬고, [5분](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#restart-policy)에 이르면 더 늘리지 않는다. 15분 동안 일곱 번밖에 다시 뜨지 않은 까닭이다. `CrashLoopBackOff`는 이렇게 쉬고 있다는 표시다. 막 죽은 뒤에는 한동안 `Error`로 보이다가 이 말로 바뀐다.

이 규칙을 알면 기다릴 때와 손댈 때가 갈린다. 데이터베이스가 잠깐 멈춘 탓에 죽던 앱이라면, 데이터베이스가 돌아와도 길게는 5분을 더 쉰다. 그때는 파드를 지워 새로 만드는 편이 빠르다. 새 파드는 처음부터 다시 센다. `typo`처럼 설정이 틀렸다면 기다려도 소용이 없고 매니페스트를 고쳐야 한다. 한번 뜬 컨테이너가 10분 동안 탈 없이 돌면 쉬는 시간은 다시 처음으로 돌아간다.

로그에 아무것도 없을 때는 1절의 `describe`에 나온 `Exit Code`가 실마리가 된다. 2장에서 본 종료 코드다. 0이면 스스로 잘 끝낸 것이고, `typo`의 1처럼 작은 수는 앱이 오류를 내고 끝난 것이다. 128보다 크면 신호를 받아 죽은 것이라서, 137이 남았다면 128을 뺀 9번 SIGKILL로 강제로 끝난 것이다. 이 값은 4절에서 다시 만난다.

다 보았으면 넷을 지운다.

```bash
kubectl delete pod no-seat no-image typo hello
```

## 3. 먼저 도는 것과 곁에서 도는 것

지금까지는 컨테이너 하나가 뜨고 죽는 이야기였다. 둘이면 순서가 문제가 된다. 17장의 farm-web에서는 `notice`가 폴더에 알림을 적고 `web`이 그것을 내주었다. 그런데 진짜 알림은 사무실의 시스템에서 받아 와야 하니 몇 초가 걸린다. 그 시간을 흉내 내려고 `farm-web-pod.yaml`에서 `sleep 5;`를 `do` 바로 뒤로 옮기고, 띄우자마자 불러 보았다.

```bash
kubectl apply -f farm-web-pod.yaml
kubectl wait --for=condition=Ready pod/farm-web --timeout=2m
kubectl exec farm-web -c notice -- wget -qO- http://localhost/
```

```text
pod/farm-web created

pod/farm-web condition met

wget: server returned error: HTTP/1.1 403 Forbidden
…
```

nginx는 떴는데 내줄 파일이 없어 403으로 답했다. 5초 뒤에는 멀쩡해지지만, 파드가 새로 뜰 때마다 몇 사람은 이 화면을 본다. `containers`에 적은 것들은 서로를 기다려 주지 않는다. 알림을 한 번 받아 놓은 다음에 nginx가 떠야 한다면, 그 순서를 적을 자리가 따로 있다.

```yaml
spec:
  initContainers:              # 앱보다 먼저, 적은 차례대로 돈다
    - name: first
      image: busybox:1.37
      command:
        - sh
        - -c
        - sleep 3; date '+%T 첫 알림' > /pages/index.html
      volumeMounts:
        - name: pages
          mountPath: /pages
```

`initContainers`에 적은 것을 **초기화 컨테이너**(init container)라고 한다. `first`는 알림을 한 번 적고 끝난다. 초기화 컨테이너가 성공해야 다음 것으로 넘어가고, 모두 끝나야 `containers`가 뜬다. 실패하면 앱은 뜨지 않고 초기화 컨테이너만 2절의 규칙대로 다시 시작한다.

첫 알림은 이것으로 해결됐다. 5초마다 새로 적는 `notice`는 끝나지 않는 일이라 여기에 그대로 적으면 앱이 영영 뜨지 못한다. 그래서 한 줄을 더 붙인다. `containers`에 있던 `notice`를 떼어 `first` 아래로 옮기고 이렇게 적는다. `containers`에는 `web`만 남고, 그 아래는 17장과 같다.

```yaml
    - name: notice
      image: busybox:1.37
      restartPolicy: Always    # 끝나기를 기다리지 않고 곁에 둔다
      command:
        - sh
        - -c
        - while true; do sleep 5; date '+%T 오늘 밤 서리 주의' > /pages/index.html; done
      volumeMounts:
        - name: pages
          mountPath: /pages
```

17장에서 앱 곁에서 돕는 컨테이너를 사이드카라고 했다. 초기화 컨테이너에 `restartPolicy: Always`를 붙이면 쿠버네티스도 그것을 [사이드카](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/)로 다룬다. 뜨기만 하면 끝나기를 기다리지 않고 다음으로 넘어가고, 앱이 사는 동안 계속 돌리고, 죽으면 다시 띄운다. 파드 전체의 `restartPolicy`가 무엇이든 그렇다.

앞의 파드를 지우고 다시 넣는다. 이번에는 창을 하나 더 열어 `kubectl get pod farm-web --watch`를 켜 두면, 바뀔 때마다 한 줄씩 나온다. 되풀이된 줄은 덜어 냈다.

```bash
kubectl delete pod farm-web
kubectl apply -f farm-web-pod.yaml
```

```text
NAME       READY   STATUS            RESTARTS   AGE
farm-web   0/2     Init:0/2          0          0s
farm-web   0/2     Init:1/2          0          4s
farm-web   1/2     PodInitializing   0          5s
farm-web   2/2     Running           0          5s
```

`Init:0/2`는 초기화 컨테이너 둘 가운데 끝난 것이 아직 없다는 뜻이다. 4초에 `first`가 끝났고, 이어서 `notice`가 떴고, 마지막으로 `web`이 떴다. 뜨자마자 불러도 이제는 `첫 알림`이 나온다. `READY`의 `2/2`는 사이드카와 앱을 센 것이고, 할 일을 마친 `first`는 들어가지 않는다.

![초기화 컨테이너 first가 끝난 뒤 사이드카 notice와 앱 web이 차례로 뜨고, 지울 때는 web이 먼저 끝나는 모습](/images/study-kubernetes/18-init-sidecar-light.png)
![초기화 컨테이너 first가 끝난 뒤 사이드카 notice와 앱 web이 차례로 뜨고, 지울 때는 web이 먼저 끝나는 모습](/images/study-kubernetes/18-init-sidecar-dark.png)

사이드카의 막대는 앱의 막대를 앞뒤로 감싼다. 먼저 뜨는 까닭은 방금 보았고, 나중에 끝나는 것도 쓸모가 있다. 앱의 로그를 모아 보내는 사이드카가 앱과 함께 꺼지면, 앱이 끝나면서 남긴 마지막 몇 줄을 잃는다. 할 일을 마치면 끝나는 잡에서도 도움이 된다. `containers`에 넣은 도우미는 앱이 끝나도 혼자 돌며 잡이 끝나지 못하게 붙잡는다. 사이드카로 적은 도우미는 앱이 끝나면 함께 정리된다.

초기화 컨테이너에 흔히 맡기는 일은 데이터베이스가 뜰 때까지 기다리기, 설정 파일을 받아 폴더에 놓아 두기다. 다만 파드마다 한 번씩 돈다는 것은 기억해 둔다. 복제본이 셋이면 세 번 돌고, 새 판을 올리면 또 돈다. 데이터베이스의 표를 바꾸는 일처럼 딱 한 번만 해야 하는 일은 잡으로 뺀다.

## 4. 끝낼 때 생기는 일

파드가 뜨는 길은 다 보았다. 민지가 오류를 본 때는 새 파드가 뜨고 옛 파드가 끝나던 때이니, 이제 끝나는 쪽을 볼 차례다. 마침 17장에서 고치지 않고 넘어온 것이 있다. farm-web을 지우는 데 30초가 걸렸다.

```bash
time kubectl delete pod farm-web
```

```text
pod "farm-web" deleted from farm namespace

real	0m30.717s
…
```

지운다는 것은 곧바로 없앤다는 뜻이 아니다. 앱은 요청에 답하던 중일 수도 있고, 파일을 쓰던 중일 수도 있다. 그래서 쿠버네티스는 먼저 끝낼 준비를 하라고 알리고, 스스로 끝나기를 기다린다. 5장에서 `docker stop`이 하던 일과 같다.

순서대로 보면 이렇다. 지우라는 명령을 받은 API 서버는 파드를 지우는 대신 언제까지 끝내라는 마감 시각을 적는다. 이때부터 `STATUS`가 `Terminating`이다. 그 파드가 있는 노드의 kubelet이 이것을 보고 컨테이너의 1번 프로세스에 SIGTERM이라는 신호를 보낸다. 이제 그만 끝내라는 부탁이다. 앱이 하던 일을 마치고 스스로 끝나면 거기서 마무리된다. 마감이 되도록 남아 있으면 SIGKILL을 보내는데, 이것은 부탁이 아니라서 앱이 막거나 미룰 수 없다. 마감까지의 시간을 **유예 시간**(grace period)이라고 하고, 적지 않으면 30초다. 17장에서 본 `terminationGracePeriodSeconds: 30`이 이 값이다.

![파드를 지우면 API 서버의 소식을 듣고 서비스 쪽과 kubelet이 따로 움직이고, 앱이 SIGTERM을 받아 끝나는 순서](/images/study-kubernetes/18-termination-light.png)
![파드를 지우면 API 서버의 소식을 듣고 서비스 쪽과 kubelet이 따로 움직이고, 앱이 SIGTERM을 받아 끝나는 순서](/images/study-kubernetes/18-termination-dark.png)

farm-web은 6번에서 8번까지 30초를 꽉 채웠다. `web`은 곧바로 끝났지만 `notice`가 남아 있었다. 5장에서 보았듯 1번 프로세스는 신호를 받아 처리하겠다고 적어 두지 않으면 SIGTERM이 와도 그냥 흘려보낸다. `notice`의 1번 프로세스는 셸이고, 셸에게 그런 말을 해 준 적이 없다. `notice`의 명령 맨 앞에 한 마디를 끼워 넣는다.

```yaml
        - trap 'echo 끝낸다; exit' TERM; while true; do sleep 5; date '+%T 오늘 밤 서리 주의' > /pages/index.html; done
```

`trap`은 신호가 오면 할 일을 정해 두는 셸의 명령이다. 고친 파일을 넣고, 로그를 따라가면서 지워 본다. 컨테이너가 여럿이니 `--all-containers`로 모두 보고, `--prefix`로 누구의 로그인지 붙인다. nginx가 남긴 줄은 둘만 남겼다.

```bash
kubectl apply -f farm-web-pod.yaml
kubectl wait --for=condition=Ready pod/farm-web --timeout=2m
kubectl logs farm-web --all-containers --prefix -f &
time kubectl delete pod farm-web
```

```text
…
pod "farm-web" deleted from farm namespace
…
[pod/farm-web/web] 2026/12/28 12:00:40 [notice] 37#37: gracefully shutting down
…
[pod/farm-web/web] 2026/12/28 12:00:40 [notice] 1#1: exit
[pod/farm-web/notice] 끝낸다

real	0m4.150s
…
```

30초가 4초로 줄었다. 셸은 하던 `sleep 5`를 마쳐야 신호를 처리하므로 그때그때 다르지만 길어야 5초쯤이다. 로그의 순서도 3절의 그림과 맞는다. `web`이 끝난 다음에야 사이드카가 SIGTERM을 받고 `끝낸다`를 남겼다.

### 하던 요청은 끝까지

farm-api는 어떨까. 이 앱은 처음부터 SIGTERM을 듣도록 만들었다. 답하는 데 8초가 걸리는 요청을 보내 놓고 2초 뒤에 지워 본다. 요청을 보낼 `client`와 지울 `one`을 따로 띄운다. 요청을 보내는 줄의 IP에는 `kubectl get pod one -o wide`에 나온 것을 넣는다.

```bash
kubectl run client --image=farm-api:2.0
kubectl run one --image=farm-api:2.0
kubectl wait --for=condition=Ready pod/client pod/one --timeout=2m
kubectl logs one -f &
kubectl exec client -- wget -qO- 'http://10.244.2.96:8080/slow?s=8' &
sleep 2; kubectl delete pod one
```

```text
…
pod "one" deleted from farm namespace
{"time": "13:21:44", "pod": "one", "event": "stopping", "signal": "SIGTERM"}
{"time": "13:21:50", "pod": "one", "method": "GET", "path": "/slow?s=8", "status": 200}
{"slept": "8"}
{"time": "13:21:50", "pod": "one", "event": "stopped"}
```

`deleted`라는 말은 지우라는 명령을 받아 적었다는 뜻이라 맨 먼저 나온다. 앱은 SIGTERM을 받고도 바로 꺼지지 않았다. 새 연결만 받지 않고, 하던 요청에 200으로 답한 다음 스스로 끝났다. 앱이 이렇게 끝나는 것을 우아한 종료(graceful shutdown)라고 하고, 웹 프레임워크에는 대개 켜는 설정이 있다. 스프링 부트의 설정은 [부록](/study/kubernetes/appendix-spring-boot)에 모아 두었다.

기다려 주는 시간이 모자라면 이 노력도 소용이 없다. 이번에는 파드의 `spec` 바로 아래에 `terminationGracePeriodSeconds: 3`을 적어 유예 시간이 3초인 파드를 새로 띄우고, 같은 일을 해 보았다. 지우라고 한 지 3초 만에 요청이 `error getting response`로 끊겼고, 컨테이너는 종료 코드 137을 남겼다. 128에 SIGKILL의 번호 9를 더한 값이다. 그러니 유예 시간은 가장 오래 걸리는 요청보다 길어야 한다. 큰 파일을 받느라 1분씩 걸리는 앱이라면 이 값을 1분보다 길게 적는다.

## 5. 요청을 흘리지 않고 끝내기

여기까지 보면 farm-api는 나무랄 데가 없다. 하던 요청을 끝까지 마치고 꺼진다. 그런데도 민지는 오류를 보았으니, 짐작은 그만두고 세어 보기로 한다. 요청을 쉬지 않고 보내면서 파드를 모두 새것으로 바꾸고, 그동안 몇 건이 실패하는지 본다. 보내는 쪽은 파이썬 스크립트로 적었다.

```python
# load.py: 30초 동안 1초에 50번, 그때마다 새로 연결해 부른다
import collections, threading, time, urllib.request

count = collections.Counter()

def call():
    try:
        urllib.request.urlopen("http://farm-api/", timeout=1).read()
        count["성공"] += 1
    except OSError as e:
        count[type(getattr(e, "reason", e)).__name__] += 1

threads = [threading.Thread(target=call) for _ in range(1500)]
for t in threads:
    t.start()
    time.sleep(0.02)
for t in threads:
    t.join()
print(dict(count))
```

1초 안에 답이 없거나 연결이 거절되면 실패로 세고, 무엇 때문이었는지 이름을 적는다.

받는 쪽도 운영에 가깝게 맞춘다. 진짜 앱은 뜨는 데 몇 초가 걸리므로 farm-api도 3초 늦게 뜨게 한다. 그러면 아직 준비되지 않은 새 파드로 요청이 갈 수 있다. 그것을 막는 장치는 다음 장의 주제인데, 여기서는 먼저 켜 두고 시작한다. `farm-api.yaml`의 컨테이너에서 `image` 아래에 이어 적는다.

```yaml
          env:
            - name: START_DELAY      # 뜨는 데 3초 걸리는 앱을 흉내 낸다
              value: "3"
          readinessProbe:            # 준비됐다고 답한 파드에만 요청을 보낸다 (19장)
            httpGet:
              path: /readyz
              port: 8080
            periodSeconds: 3
```

넣고 나서 요청을 보내기 시작하고, 3초 뒤에 `rollout restart`를 친다. 틀은 그대로 둔 채 파드를 모두 새로 찍어 내라는 명령이다. 새 판을 올릴 때와 같은 순서로 하나씩 바뀐다.

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl exec -i client -- python - < load.py &
sleep 3; kubectl rollout restart deployment/farm-api
wait
```

```text
…
{'성공': 1469, 'ConnectionResetError': 3, 'ConnectionRefusedError': 5, 'TimeoutError': 23}
```

1,500건 가운데 31건이 실패했다. 세 번 돌려 가운데 값을 적은 것이고, 세 번 모두 30건 안팎이었다. 클러스터가 붐빌 때는 66건까지 늘었다. 실패는 파드를 하나 바꿀 때마다 한 무리씩, 옛 파드가 끝난 직후의 1~2초에 몰려 있었다. 거절당한 것(`ConnectionRefusedError`)이 먼저 나오고, 1초를 기다려도 답이 없는 것(`TimeoutError`)이 뒤를 이었다.

앱은 하던 요청을 다 마쳤는데 왜 실패하는 요청이 생길까. 4절의 그림에서 3번과 4번을 다시 보자. 파드가 끝난다는 소식은 두 곳으로 간다. kubelet은 앱에 SIGTERM을 보내고, 서비스 쪽은 요청을 받을 파드의 목록에서 이 파드를 뺀 다음 노드마다 깔린 규칙을 고친다. 둘은 서로를 기다려 주지 않는다. 앱이 문을 닫는 데는 0.1초도 걸리지 않지만, 바뀐 목록이 모든 노드의 규칙이 되기까지는 조금 더 걸린다. 그 사이에 들어온 요청은 옛 규칙을 따라 이미 닫힌 문으로 간다. 파드가 아직 남아 있으면 거절당하고, 파드까지 사라진 뒤라면 그 주소에 아무도 없으니 답이 오지 않는다.

![preStop이 없으면 규칙이 바뀌기 전에 앱이 문을 닫아 거절이 생기고, 5초를 두면 규칙이 바뀐 뒤에 끝나는 모습](/images/study-kubernetes/18-prestop-gap-light.png)
![preStop이 없으면 규칙이 바뀌기 전에 앱이 문을 닫아 거절이 생기고, 5초를 두면 규칙이 바뀐 뒤에 끝나는 모습](/images/study-kubernetes/18-prestop-gap-dark.png)

그림의 위쪽에서 주황 칸이 민지가 오류를 본 순간이다. 규칙이 먼저 바뀌게 할 수는 없으니 앱이 조금 늦게 닫으면 된다. 가게 문을 닫기 전에 간판부터 끄고, 이미 이쪽으로 오던 손님까지는 받는 셈이다. 그렇게 해 주는 칸이 **preStop**이다. SIGTERM을 보내기 전에 할 일을 적는다. `readinessProbe` 아래에 이어 적는다.

```yaml
          lifecycle:
            preStop:                 # SIGTERM을 보내기 전에
              sleep:
                seconds: 5           # 5초 동안 그대로 둔다
```

앱은 이 5초 동안 끝난다는 것을 모른 채 평소처럼 답한다. 그사이 규칙이 바뀌어 새 요청은 다른 파드로 가고, 그다음에 SIGTERM이 온다. 같은 명령을 다시 돌렸다.

```text
…
{'성공': 1499, 'TimeoutError': 1}
```

31건이 1건으로 줄었다. 세 번 재니 0건, 1건, 3건이었다. 다만 클러스터가 붐빌 때는 32건까지 나왔다.

| 설정 | 보낸 요청 | 실패 |
|---|---:|---:|
| preStop 없음 | 1,500 | 31 |
| `preStop.sleep` 5초 | 1,500 | 1 |

### 5초와 30초

preStop을 두면 유예 시간을 다시 셈해야 한다. 마감까지의 30초는 preStop이 시작할 때부터 흐른다. preStop이 5초를 쓰면 앱이 하던 일을 마칠 시간은 25초가 남는다. 가장 긴 요청이 40초라면 유예 시간은 적어도 45초여야 한다. preStop을 유예 시간보다 길게 적으면 API 서버가 받지 않는다.

5초는 규칙이 바뀌는 데 걸리는 시간을 덮으려고 잡은 값이다. 규칙을 고치는 kube-proxy는 목록이 바뀐 때부터 규칙이 될 때까지 걸린 시간을 숫자로 모아 둔다(이렇게 모아 두는 숫자를 지표라고 한다). 다른 실습까지 한꺼번에 돌려 붐비던 클러스터에서 두 시간치를 보니 열에 여덟은 2초 안에 끝났지만, 5초를 넘긴 것도 열다섯에 하나쯤 있었다. preStop을 두고도 남은 실패는 그렇게 늦은 때에 걸린 것으로 보인다.

그러니 노드가 늘 붐비는 곳에서는 5초보다 늘려 잡는다. 클러스터 앞에 로드밸런서가 따로 있을 때도 그쪽의 목록까지 바뀌어야 하므로 더 길어야 한다([33장](/study/kubernetes/33-nodeport-loadbalancer)). 다만 길수록 좋은 것은 아니다. 파드 하나가 끝날 때마다 그만큼 기다리게 된다.

옛 글에서는 `sleep` 대신 `exec`로 `sleep 5`라는 명령을 돌리는 것을 자주 본다. 그 방법은 이미지 안에 `sleep`이라는 프로그램이 있어야 하는데, 6장에서 본 작은 이미지에는 없을 때가 많다. 위에서 쓴 `sleep`은 kubelet이 기다려 주는 것이라 이미지에 아무것도 없어도 된다.

이제 소라는 민지의 오류를 설명할 수 있다. 저장을 누른 순간 그 요청은 막 문을 닫은 파드로 갔고, 다시 눌렀을 때는 다른 파드가 받았다. `farm-api.yaml`에 더한 것은 다음 장에서도 이어 쓰니 그대로 둔다. `client`도 남겨 둔다.

::: tip 핵심 정리
- `STATUS`는 kubectl이 지어 보이는 말이고, 파드의 단계는 Pending, Running, Succeeded, Failed로 거칠게 나뉜다. `CrashLoopBackOff`인 파드의 단계는 Running이다.
- 컨테이너가 한 번도 뜨지 못했으면 이벤트를, 떴다가 죽었으면 로그와 종료 코드를 본다. 이미 다시 떴다면 `logs --previous`다. 자꾸 죽으면 쉬는 시간이 10초에서 5분까지 두 배씩 늘어난다.
- 앱보다 먼저 끝나야 하는 일은 초기화 컨테이너에 적는다. 거기에 `restartPolicy: Always`를 붙이면 앱보다 먼저 뜨고 나중에 끝나는 사이드카가 된다.
- 파드를 지우면 SIGTERM을 보내고 유예 시간(기본 30초)을 기다린 뒤 SIGKILL을 보낸다. 앱은 SIGTERM을 받으면 하던 요청을 마치고 스스로 끝나야 한다.
- SIGTERM과 서비스의 목록에서 빠지는 일은 동시에 시작된다. `preStop.sleep`으로 몇 초를 더 받아 주어야 새 판을 올려도 요청이 끊기지 않는다.
- 유예 시간은 preStop과 가장 긴 요청을 더한 것보다 길게 잡는다.
:::

## 문제로 확인하기

::: quiz 확인
farm-api를 올렸는데 1분이 지나도 이 모습 그대로다. 매니페스트에는 초기화 컨테이너가 하나 있다. 로그를 보니 `기다린다`와 `nc: bad address 'farm-db'`가 되풀이된다. 무엇을 하면 되는가?

```yaml
  initContainers:
    - name: wait-db
      image: busybox:1.37
      command: [sh, -c, "until nc -z farm-db 5432; do echo 기다린다; sleep 2; done"]
```

```text
NAME       READY   STATUS     RESTARTS   AGE
farm-api   0/1     Init:0/1   0          65s
```

1. 파드를 지워 초기화 컨테이너가 처음부터 다시 돌게 한다
2. farm-api의 로그에서 오류를 찾아 앱을 고친다
3. `farm-db`라는 서비스와 데이터베이스가 떠 있는지 보고, 없으면 띄운다
4. `wait-db`에 `restartPolicy: Always`를 붙여 끝나지 않아도 넘어가게 한다

답: 3

`wait-db`는 `farm-db`의 5432번이 열릴 때까지 돌다가 열리면 끝나는 초기화 컨테이너다. 로그는 그런 이름을 찾을 수 없다고 말한다. 이름을 주는 서비스가 없는 것이니 그것부터 띄운다. 뜨고 나면 파드에 손대지 않아도 저절로 다음으로 넘어간다.

앱은 아직 뜬 적이 없으므로 farm-api에는 볼 로그가 없다. `restartPolicy: Always`를 붙이면 넘어가기는 하지만, 그러면 데이터베이스가 없는데도 앱이 뜬다. 기다리려고 둔 것을 없애는 셈이다.
:::

::: quiz 확인
보고서를 만들어 주는 앱이 있다. 가장 오래 걸리는 요청은 50초이고, 앱은 SIGTERM을 받으면 하던 요청을 마치고 끝난다. `preStop.sleep`을 10초로 두었다. 새 판을 올릴 때 요청이 하나도 끊기지 않으려면 `terminationGracePeriodSeconds`는 적어도 몇 초여야 하는가?

답: 60 | 60초

유예 시간은 preStop이 시작할 때부터 흐른다. preStop이 도는 10초 동안에도 앱은 새 요청을 받으므로, 그 끝에 50초짜리 요청이 하나 들어올 수 있다. 그 요청까지 마치려면 10초와 50초를 더한 60초가 필요하다. 실제로는 몇 초를 더 얹는다.

50이라고 답했다면 preStop의 시간을 따로 센 것이다. 기본값인 30초를 그대로 두면 preStop을 마친 뒤 20초 만에 SIGKILL이 와서 긴 요청이 끊긴다.
:::

::: quiz 확인
개발자가 이미지를 줄이려고 셸도 기본 명령도 없는 이미지로 바꾼 뒤부터, 새 판을 올릴 때마다 다시 요청이 몇 건씩 끊긴다. 파드를 지우면서 이벤트를 보니 아래와 같다. 무엇을 고쳐야 하는가?

```yaml
          lifecycle:
            preStop:
              exec:
                command: [sleep, "5"]
```

```text
REASON              MESSAGE
Killing             Stopping container api
FailedPreStopHook   PreStopHook failed
```

1. 유예 시간을 30초보다 길게 늘린다
2. `exec`로 돌리는 명령 대신 `preStop.sleep`에 `seconds: 5`를 적는다
3. `restartPolicy`를 `OnFailure`로 바꾼다
4. 이미지가 작아져 빨리 뜨니 preStop을 뺀다

답: 2

`exec`는 컨테이너 안에 있는 프로그램을 돌린다. 새 이미지에는 `sleep`이 없으니 preStop이 곧바로 실패하고, 기다리는 시간 없이 SIGTERM이 간다. 실제로 이런 파드는 5초를 기다리지 않고 1초 남짓 만에 지워졌다. `preStop.sleep`은 kubelet이 대신 기다려 주므로 이미지에 아무것도 없어도 된다.

유예 시간을 늘려도 기다리지 않는 preStop이 기다리게 되지는 않는다. 빨리 뜨는 것도 상관이 없다. 끊기는 것은 새 파드가 뜰 때가 아니라 옛 파드가 끝날 때의 요청이다.
:::

## 다음 챕터

[살아 있나, 준비됐나: 프로브](/study/kubernetes/19-probes)에서는 이 장에서 켜 두기만 한 `readinessProbe`를 꺼 본다. 준비되지 않은 파드로 요청이 가면 몇 건이 실패하는지 세어 보고, 떠 있는데 답하지 못하는 파드를 쿠버네티스가 알아채게 하는 법을 배운다.
