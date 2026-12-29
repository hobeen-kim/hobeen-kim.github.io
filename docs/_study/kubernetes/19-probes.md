---
title: "살아 있나, 준비됐나: 프로브"
description: "떠 있는데 답하지 않는 파드를 쿠버네티스가 알아채게 한다. readiness, liveness, startup 프로브를 하나씩 붙여 보고, 데이터베이스까지 확인하는 프로브가 장애를 키우는 모습을 재 본다."
date: 2026-12-24
tags: [쿠버네티스, 프로브, readiness, liveness, startup, 장애 대응]
prev: /study/kubernetes/18-pod-lifecycle
next: /study/kubernetes/20-deployment
---

# 살아 있나, 준비됐나: 프로브

## 면접 질문

::: details Q1. (기본) readiness, liveness, startup 프로브는 각각 무엇을 묻고, 실패하면 어떻게 되는가?
readiness는 지금 요청을 받아도 되는지 묻는다. 실패하면 서비스가 그 파드로 요청을 보내지 않을 뿐, 컨테이너는 그대로 둔다. liveness는 다시 시작해야 할 만큼 고장 났는지 묻는다. 실패하면 kubelet이 컨테이너를 끝내고 새로 띄운다. startup은 다 떴는지 묻는다. 성공할 때까지 나머지 둘을 미뤄 두어, 느리게 뜨는 앱이 뜨다가 죽지 않게 한다.
:::

::: details Q2. (기본) readiness 프로브가 없으면 새 판을 올릴 때 무슨 일이 생기는가?
컨테이너의 프로세스가 뜨자마자 준비된 것으로 친다. 앱이 설정을 읽고 연결을 맺는 몇 초 동안에도 서비스가 요청을 보내므로 그 요청들이 실패한다. 게다가 롤아웃은 새 파드가 준비됐다고 보고 곧바로 옛 파드를 지운다. 고장 난 판도 뜨기만 하면 셋이 모두 바뀐다. readiness가 있으면 새 파드가 제대로 답할 때까지 옛 파드가 남고, 끝내 답하지 못하면 롤아웃이 그 자리에서 멈춘다.
:::

::: details Q3. (기본) 느리게 뜨는 앱에 `initialDelaySeconds` 대신 startup 프로브를 쓰는 까닭은 무엇인가?
`initialDelaySeconds`는 무조건 기다리는 시간이라 맞추기가 어렵다. 짧으면 뜨다가 죽고, 길면 빨리 뜬 날에도 그만큼 살피지 않는다. startup 프로브는 물어보다가 성공하는 순간 끝나고 바로 liveness로 넘어간다. 그래서 가장 느린 날에 맞춰 넉넉히 잡아도 손해가 없다.
:::

::: details Q4. (심화) liveness 프로브가 데이터베이스 연결까지 확인하면 왜 위험한가?
데이터베이스가 멈추면 멀쩡한 앱까지 모두 다시 시작하기 때문이다. 앱을 다시 띄운다고 데이터베이스가 낫지는 않으므로 모든 파드가 죽고 뜨기를 되풀이하고, 데이터베이스 없이도 답할 수 있던 요청까지 끊긴다. 데이터베이스가 돌아온 뒤에도 `CrashLoopBackOff`로 쉬는 시간이 남아 회복이 늦어진다. liveness에는 그 프로세스 안에서 답할 수 있는 것만 묻는다.
:::

::: details Q5. (심화) liveness 프로브는 모든 앱에 넣어야 하는가?
아니다. 고장 나면 스스로 죽는 앱은 프로브가 없어도 kubelet이 다시 띄운다. liveness가 필요한 것은 프로세스는 살아 있는데 영영 답하지 못하고, 다시 시작하면 나아지는 고장이 있을 때다. 필요 없는 곳에 넣으면 바빠서 답이 늦은 앱을 죽여 남은 파드에 일을 몰아주는 부작용만 생긴다. readiness는 요청을 받는 앱이라면 늘 두고, liveness는 까닭이 있을 때만 둔다.
:::

::: info 학습 목표
- 프로세스가 살아 있는 것과 일하고 있는 것이 왜 다른지 예를 들어 설명할 수 있다.
- readiness 프로브를 붙여 준비되지 않은 파드로 요청이 가지 않게 할 수 있다.
- 앱의 고장을 보고 liveness가 필요한지, 있으면 무엇을 물어야 하는지 판단할 수 있다.
- 느리게 뜨는 앱에 맞는 startup 프로브의 횟수와 간격을 계산할 수 있다.
- 프로브의 숫자에서 고장을 알아채고 다시 띄우기까지 걸리는 시간을 셈할 수 있다.
:::

::: tip 시작하기 전에
[18장](/study/kubernetes/18-pod-lifecycle)을 끝낸 상태에서 이어 간다. `farm-api.yaml`에 `START_DELAY`, `readinessProbe`, `preStop`이 들어 있고, `client` 파드와 `load.py`가 있어야 한다.
:::

아직 프로브라는 것을 몰랐던 때의 일이다. 모종 철의 어느 아침, 민지가 화면이 이상하다고 알려 왔다. 어떤 때는 바로 뜨고, 어떤 때는 하염없이 돌기만 한다는 것이다. 소라가 파드를 보니 셋 다 `1/1 Running`이고 `RESTARTS`도 0이었다. 아무 데도 탈이 없어 보였다.

까닭은 한참 뒤에 나왔다. 파드 하나가 멈춰 있었다. 앱 안의 두 작업이 서로 상대가 끝나기만 기다리는 버그였다. 프로세스는 떠 있지만 어떤 요청에도 답하지 못했고, 서비스는 그것을 모른 채 세 번에 한 번꼴로 그 파드에 요청을 보냈다. 버그는 개발자가 고쳤다. 하지만 다음번에는 사람이 찾아내기 전에 쿠버네티스가 먼저 알아채야 한다.

## 1. 떠 있는데 답이 없다

그날의 모습을 다시 만들어 보자. 프로브가 없는 파드를 farm-api와 같은 라벨을 달아 하나 더 띄우면 서비스 뒤에 함께 선다. 명령 끝의 `stuck`은 앱에는 아무 뜻이 없고, 노드에서 이 프로세스만 골라내려고 붙인 꼬리표다.

```bash
kubectl run stuck --image=farm-api:2.0 --labels=app=farm-api --command -- python app.py stuck
kubectl wait --for=condition=Ready pod/stuck --timeout=2m
kubectl get pod stuck -o wide
```

`NODE`에 나온 노드에 들어가 프로세스를 얼린다. SIGSTOP은 프로세스를 끝내지 않고 그 자리에 멈춰 세우는 신호다. 떠 있지만 아무 일도 하지 못하니 그날의 파드와 겉모습이 같다.

```bash
docker exec saessak-worker pkill -STOP -f 'app.py stuck'
kubectl get pods -l app=farm-api
kubectl exec client -- sh -c 'for i in 1 2 3 4 5 6 7 8 9 10 11 12; do wget -T 2 -qO- http://farm-api || echo 답이 없다; done'
```

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-56c6f96856-k55tq   1/1     Running   0          30s
farm-api-56c6f96856-pddtx   1/1     Running   0          30s
farm-api-56c6f96856-td5fn   1/1     Running   0          30s
stuck                       1/1     Running   0          26s

…
{…, "version": "2.0", "pod": "farm-api-56c6f96856-td5fn"}
{…, "version": "2.0", "pod": "farm-api-56c6f96856-pddtx"}
…
답이 없다
…
답이 없다
{…, "version": "2.0", "pod": "farm-api-56c6f96856-td5fn"}
{…, "version": "2.0", "pod": "farm-api-56c6f96856-k55tq"}
…
```

목록에는 넷이 모두 `1/1 Running`이다. 그런데 열두 번 부르는 동안 두 번은 2초를 기다려도 답이 오지 않았다. 서비스가 그 두 번은 `stuck`을 골랐기 때문이다. 고르는 것은 무작위라 자기 화면에서는 한 번도 안 나오거나 네댓 번이 나오기도 한다. 민지의 화면이 됐다 안 됐다 한 까닭이 이것이다.

쿠버네티스를 탓할 일은 아니다. kubelet이 아는 것은 컨테이너의 1번 프로세스가 떠 있다는 것뿐이다. 프로세스가 죽으면 곧바로 알아채고 다시 띄우지만, 살아서 아무 일도 하지 않는 것은 밖에서 구별할 수 없다. 앱에게 직접 물어보는 수밖에 없다. 그렇게 kubelet이 때맞춰 앱에 던지는 물음을 **프로브**(probe)라고 한다.

![kubelet이 앱에 묻는 세 가지 물음과, 답이 없을 때 저마다 다르게 하는 일](/images/study-kubernetes/19-three-questions-light.png)
![kubelet이 앱에 묻는 세 가지 물음과, 답이 없을 때 저마다 다르게 하는 일](/images/study-kubernetes/19-three-questions-dark.png)

물음은 세 가지다. 가운데의 readiness는 18장에서 이미 켜 두었다. 셋은 묻는 말보다 오른쪽 칸, 곧 답이 없을 때 하는 일이 다르다. readiness는 요청만 끊고, 나머지 둘은 컨테이너를 다시 시작한다. 이것을 헷갈리면 고치려고 넣은 프로브가 멀쩡한 앱을 죽이게 된다.

물어보는 방법은 네 가지이고, 어느 프로브에나 쓸 수 있다.

- `httpGet`: 정한 주소를 불러 200에서 399 사이의 답이 오면 성공이다.
- `tcpSocket`: 포트에 연결만 해 본다. 연결되면 성공이다.
- `exec`: 컨테이너 안에서 명령을 돌린다. 종료 코드가 0이면 성공이다.
- `grpc`: gRPC로 답하는 앱에 묻는다. gRPC는 앱끼리 함수를 부르듯 요청을 주고받는 방식인데, 상태를 묻고 답하는 법이 따로 정해져 있어 앱이 그것을 갖춰야 한다.

HTTP로 답하는 앱이라면 `httpGet`이 알맞다. farm-api에는 이 물음에 답하는 주소가 둘 있다. `/readyz`는 요청을 받을 준비가 되었을 때만 200으로 답하고, `/healthz`는 살아 있기만 하면 200으로 답한다.

## 2. 준비됐나: readiness

18장에서 켜 두기만 했던 readiness부터 보자. 무엇을 막아 주고 있었는지는 꺼 보면 안다. `farm-api.yaml`에서 `readinessProbe`부터 `periodSeconds`까지 다섯 줄을 지우고, 18장에서 했던 것처럼 요청을 보내면서 파드를 모두 새것으로 바꾼다.

그 전에 1절에서 얼린 `stuck`부터 치운다. 그대로 두면 요청 넷에 하나꼴이 `stuck`으로 가서, 끊긴 것이 롤아웃 탓인지 가릴 수 없다. 얼어 있는 앱은 SIGTERM도 듣지 못하므로 지우는 데 30초가 걸린다.

```bash
kubectl delete pod stuck
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl exec -i client -- python - < load.py &
sleep 3; kubectl rollout restart deployment/farm-api
wait
```

```text
…
{'성공': 1412, 'TimeoutError': 88}
```

1,500건 가운데 88건이 실패했다. 18장에서 readiness를 켜고 쟀을 때는 1건이었다. 실패한 것은 모두 1초를 기다려도 답이 없던 요청이고, 거의 다 4초 남짓한 사이에 몰려 있었다.

readiness 프로브가 없으면 쿠버네티스는 컨테이너가 뜨자마자 준비됐다고 친다. 하지만 이 앱은 뜬 뒤에도 3초가 지나야 답할 수 있다. 롤아웃은 새 파드가 준비됐다고 믿고 기다림 없이 옛 파드를 지워 나갔고, 파드 셋이 2초도 안 되어 모두 바뀌었다. 그때부터 새 파드가 준비를 마칠 때까지는 답할 수 있는 파드가 하나도 없었다. 옛 파드는 preStop 덕분에 5초를 더 살아 있었지만, 서비스의 목록에서는 이미 빠진 뒤라 요청이 가지 않았다.

preStop까지 없앤 것도 재어 18장의 결과와 함께 놓았다. 모두 세 번의 가운데 값이다.

| 설정 | 보낸 요청 | 실패 |
|---|---:|---:|
| 둘 다 없음 | 1,500 | 141 |
| `preStop`만 | 1,500 | 88 |
| readiness만 | 1,500 | 31 |
| 둘 다 | 1,500 | 1 |

readiness는 새 파드가 뜰 때의 틈을, preStop은 옛 파드가 끝날 때의 틈을 막는다. 하나만 두면 다른 쪽에서 샌다. 둘 다 두고도 드물게 남는 실패는 18장에서 보았듯 노드의 규칙이 늦게 바뀐 탓으로 보인다.

12장에서 남겨 둔 걱정도 여기서 풀린다. 뜨기는 하는데 제대로 답하지 못하는 판을 올리면 어떻게 될까. 준비됐다는 답이 오지 않으니 롤아웃은 첫 파드에서 멈추고, 옛 파드가 계속 요청을 받는다. 지웠던 다섯 줄은 되돌려 적고 `kubectl apply -f farm-api.yaml`을 다시 친다.

### 떠 있는 동안에도 묻는다

readiness는 뜰 때 한 번만 묻고 마는 것이 아니라 파드가 사는 내내 묻는다. 1절의 얼어 있던 파드에 이 프로브가 있었다면 어땠을지 본다. 이번에는 프로브까지 적어야 하니 `kubectl run` 대신 파일로 띄운다.

```yaml
# stuck.yaml
apiVersion: v1
kind: Pod
metadata:
  name: stuck
  labels:
    app: farm-api
spec:
  containers:
    - name: api
      image: farm-api:2.0
      command: [python, app.py, stuck]
      readinessProbe:
        httpGet:
          path: /readyz        # 이 주소가
          port: 8080
        periodSeconds: 3       # 3초마다 답하는지 본다
```

띄우고 나서 같은 방법으로 얼린다. 새 파드는 다른 노드에 놓일 수 있으니 `NODE`를 다시 보고 그 이름을 넣는다. 10초쯤 지나면 목록이 달라진다. 끝의 두 명령이 내놓은 것만 옮겼다.

```bash
kubectl apply -f stuck.yaml
kubectl wait --for=condition=Ready pod/stuck --timeout=2m
kubectl get pod stuck -o wide
docker exec saessak-worker pkill -STOP -f 'app.py stuck'
kubectl wait --for=condition=Ready=false pod/stuck --timeout=1m
kubectl get pod stuck
kubectl get endpointslices -l kubernetes.io/service-name=farm-api -o jsonpath='{range .items[*].endpoints[*]}{.targetRef.name}{"\t"}{.conditions.ready}{"\n"}{end}'
```

```text
NAME    READY   STATUS    RESTARTS   AGE
stuck   0/1     Running   0          41s

farm-api-…	true
farm-api-…	true
farm-api-…	true
stuck	false
```

`READY`가 `0/1`이 됐다. 아래의 네 줄은 서비스 뒤에 선 파드의 목록인 엔드포인트슬라이스([32장](/study/kubernetes/32-service))다. `stuck`은 목록에서 지워지지 않고 `false`라는 표시를 달았다. 요청을 나르는 규칙은 `true`인 파드만 쓴다. 규칙이 바뀌는 1~2초가 지나면 1절의 명령으로 몇 번을 불러도 답이 없는 요청은 나오지 않는다. 민지에게는 아무 일도 없었던 것처럼 보인다.

그런데 `RESTARTS`는 여전히 0이다. readiness는 요청을 끊기만 할 뿐 고치려 들지 않는다. 잠깐 바빠서 답을 못 한 앱이라면 이것으로 충분하다. 한숨 돌리고 다시 답하기 시작하면 목록의 표시도 저절로 `true`로 돌아온다. 하지만 `stuck`은 며칠이 지나도 돌아오지 않는다. 자리만 차지한 채 일꾼 하나가 빠진 셈이다.

::: warning 포트만 확인하는 프로브
`tcpSocket`은 앱이 포트를 열었는지만 본다. 앱이 멈춰 있어도 운영체제가 한동안은 연결을 대신 받아 주므로 성공으로 나온다. 뜨는 데 오래 걸리면서 포트부터 여는 앱도 마찬가지다. HTTP로 물을 수 있으면 `httpGet`을 쓴다.
:::

## 3. 살아 있나: liveness

그날 소라는 멈춘 파드를 어떻게 고쳤을까. 지워서 새로 띄웠다. 버그의 까닭은 몰랐어도 다시 시작하면 나아졌다. 이 일을 대신 맡기는 것이 liveness 프로브다. `stuck.yaml`의 끝에 넉 줄을 더한다. 간격과 횟수를 적지 않으면 10초마다 묻고, 잇달아 세 번 답이 없으면 고장으로 친다. 이 숫자는 5절에서 따진다.

```yaml
      livenessProbe:
        httpGet:
          path: /healthz
          port: 8080
```

지우고, 다시 띄우고, 노드를 확인해 다시 얼린다. 이번에는 `--watch`로 바뀌는 모습을 지켜본다.

```bash
kubectl delete pod stuck
kubectl apply -f stuck.yaml
kubectl wait --for=condition=Ready pod/stuck --timeout=2m
kubectl get pod stuck -o wide
docker exec saessak-worker pkill -STOP -f 'app.py stuck'
kubectl get pod stuck --watch
```

```text
NAME    READY   STATUS    RESTARTS     AGE
stuck   1/1     Running   0            31s
stuck   0/1     Running   0            41s
stuck   0/1     Running   1 (0s ago)   92s
stuck   1/1     Running   1 (1s ago)   93s
```

얼린 것은 `AGE`가 31초이던 때다. 10초 만에 readiness가 요청을 끊은 것까지는 앞과 같다. 그런데 얼린 지 1분쯤 뒤에 `RESTARTS`가 1이 되더니, 1초 만에 다시 `1/1`로 돌아왔다. 아무도 손대지 않았다. 그사이에 있었던 일은 이벤트에 남는다. 볼 줄만 추렸다.

```bash
kubectl describe pod stuck
```

```text
…
    Last State:     Terminated
      Reason:       Error
      Exit Code:    137
…
Events:
  Type     Reason     …  Message
  ----     ------     …  -------
  Warning  Unhealthy  …  Liveness probe failed: Get "http://10.244.2.252:8080/healthz": context deadline exceeded …
  Normal   Killing    …  Container api failed liveness probe, will be restarted
  Normal   Started    …  Container started
…
```

liveness가 답을 세 번 받지 못하자 kubelet이 컨테이너를 끝내고 새로 띄웠다. 새로 뜬 프로세스는 얼어 있지 않으니 바로 답했고, readiness도 통과해 다시 요청을 받는다. 새벽 세 시에 벌어졌어도 아무도 깨지 않았을 것이다.

그렇다고 모든 앱에 넣을 것은 아니다. 고장 나면 스스로 죽는 앱은 18장에서 본 대로 프로브가 없어도 다시 뜬다. liveness가 필요한 것은 살아 있으면서 영영 답하지 못하는 고장이고, 그중에서도 다시 시작하면 나아지는 것이다. 디스크가 가득 찼거나 설정이 틀린 것은 몇 번을 다시 시작해도 낫지 않는다.

멈춘 까닭을 고칠 수 있다면 그것이 먼저다. liveness는 까닭을 찾는 동안 버티게 해 주는 장치이지만, 자꾸 다시 떠서 겉보기에 멀쩡하면 버그가 있다는 것을 모르고 지나가기도 한다. farm-api의 버그는 이미 고쳤으니 소라는 readiness만 남겨 두기로 했다.

## 4. 다 떴나: startup

뜨는 데 오래 걸리는 앱에 liveness를 걸면 다른 탈이 난다. 뜨면서 읽어 들이는 것이 많은 앱은 몇십 초가 지나야 첫 답을 한다. `START_DELAY`로 40초 늦게 뜨는 앱을 흉내 내고, 거기에 3절의 프로브를 그대로 걸어 보았다.

```yaml
# slow.yaml
apiVersion: v1
kind: Pod
metadata:
  name: slow
spec:
  containers:
    - name: api
      image: farm-api:2.0
      env:
        - name: START_DELAY
          value: "40"
      livenessProbe:
        httpGet:
          path: /healthz
          port: 8080
```

```bash
kubectl apply -f slow.yaml
kubectl get pod slow --watch
```

```text
NAME   READY   STATUS    RESTARTS     AGE
slow   1/1     Running   0            0s
slow   1/1     Running   1 (0s ago)   41s
slow   1/1     Running   2 (0s ago)   81s
slow   1/1     Running   3 (0s ago)   2m1s
slow   1/1     Running   4 (0s ago)   2m41s
```

40초마다 한 번씩 다시 시작하고 있다. 뜨는 데 40초가 걸리는데 liveness는 10초마다 세 번, 30초쯤 만에 고장이라고 판정한다. 끝내라는 신호를 받은 앱은 뜨던 것을 마치자마자 꺼지고, 새로 뜬 것도 같은 길을 밟는다. 이대로 두면 영영 뜨지 못한다. 더 고약한 것은 `READY`다. readiness가 없으니 한 번도 답한 적이 없는 파드가 내내 `1/1`로 보인다.

18장에서는 죽을 때마다 쉬는 시간이 길어졌는데, 여기서는 쉬지 않고 곧바로 다시 떴다. liveness가 끝낸 컨테이너를 다시 띄울 때는 쉬는 시간을 방금 끝난 때가 아니라 그 앞의 것이 끝난 때부터 [세기 때문이다](https://github.com/kubernetes/kubernetes/blob/v1.37.0/pkg/kubelet/kuberuntime/kuberuntime_manager.go). 그때부터 벌써 40초가 지났으니 10초나 20초는 이미 쉰 셈이 된다. 쉬는 시간이 40초보다 길어지면 그제야 기다림이 드러난다. 더 두고 보니 다섯 번까지는 이렇게 뜨다가 여섯 번째에서 `CrashLoopBackOff`에 걸렸다.

아직 뜨는 중인 것과 멈춰 버린 것은 밖에서 보면 똑같이 답이 없다. 그래서 뜨는 동안에만 쓰는 프로브를 따로 둔다. startup 프로브가 성공할 때까지 kubelet은 liveness도 readiness도 묻지 않는다. `slow.yaml`의 끝에 더한다.

```yaml
      startupProbe:
        httpGet:
          path: /healthz
          port: 8080
        periodSeconds: 2        # 2초마다 물어서
        failureThreshold: 60    # 60번까지 봐준다
```

2초마다 60번이니 뜨는 데 2분까지 기다려 준다. 파드를 지우고 새로 넣으니 이번에는 한 번에 떴다.

```bash
kubectl delete pod slow
kubectl apply -f slow.yaml
kubectl wait --for=condition=Ready pod/slow --timeout=2m
kubectl get pod slow
```

```text
NAME   READY   STATUS    RESTARTS   AGE
slow   1/1     Running   0          42s
```

2분을 다 채우고 기다린 것은 아니다. 40초에 앱이 답하자 startup은 거기서 끝났고, 그때부터 liveness가 3절에서처럼 살피기 시작했다. 비슷한 일을 하는 칸으로 `initialDelaySeconds`가 있다. 처음 몇 초 동안 묻지 않게 하는 값인데, 앱이 10초 만에 뜬 날에도 정한 만큼 무조건 기다린다. startup은 성공하면 곧바로 끝나므로 가장 느린 날에 맞춰 넉넉히 잡아도 손해가 없다. 스프링 부트로 만든 앱의 프로브는 [부록](/study/kubernetes/appendix-spring-boot)에 따로 모았다.

## 5. 숫자 정하기

매니페스트에 적지 않은 숫자는 API 서버가 기본값으로 채운다. 3절에서 넉 줄만 적고도 프로브가 돈 것은 이 값들 덕분이다.

| 칸 | 뜻 | 기본값 |
|---|---|---:|
| `periodSeconds` | 몇 초마다 묻나 | 10 |
| `timeoutSeconds` | 답을 몇 초 기다리나 | 1 |
| `failureThreshold` | 잇달아 몇 번 실패하면 | 3 |
| `successThreshold` | 잇달아 몇 번 성공하면 | 1 |
| `initialDelaySeconds` | 처음에 몇 초 쉬나 | 0 |

이 숫자들로 고장을 알아채는 데 걸리는 시간을 셈할 수 있다. 간격에 횟수를 곱하면 된다. `stuck`의 readiness는 3초마다 세 번이니 9초쯤, liveness는 10초마다 세 번이니 30초쯤이다. 고장이 난 때가 물음과 물음 사이의 어디였느냐에 따라 한 번의 간격만큼 짧아질 수 있다. liveness는 알아챈 다음에도 할 일이 남는다. 컨테이너를 끝내는 것이니 18장의 순서를 그대로 밟는다. 얼어 있는 앱은 SIGTERM을 듣지 못해 유예 시간 30초를 꽉 채운다.

![앱이 얼어붙은 뒤 readiness가 요청을 끊는 때와 liveness가 컨테이너를 다시 띄우는 때를 견준 시간 그림](/images/study-kubernetes/19-frozen-timeline-light.png)
![앱이 얼어붙은 뒤 readiness가 요청을 끊는 때와 liveness가 컨테이너를 다시 띄우는 때를 견준 시간 그림](/images/study-kubernetes/19-frozen-timeline-dark.png)

손님이 겪는 것은 맨 앞의 주황 칸뿐이다. readiness가 먼저 요청을 끊어 두면, 뒤에서 다시 띄우는 데 1분이 걸려도 눈에 띄지 않는다. 그래서 readiness는 빠르게, liveness는 느긋하게 잡는다. readiness가 잘못 짚으면 몇 초 요청을 덜 받고 말지만, liveness가 잘못 짚으면 하던 일을 모두 버리고 다시 떠야 한다.

`timeoutSeconds`의 1초도 눈여겨볼 값이다. 이 장을 쓰면서 `stuck`을 얼리지 않고 띄워 둔 적이 있는데, 노드가 다른 일로 한창 붐비던 때에 `RESTARTS`가 저 혼자 올라가 있었다. 이벤트에는 1초 안에 답을 받지 못했다는 liveness의 말이, 앞서 끝난 컨테이너에는 종료 코드 0이 남아 있었다. SIGTERM을 듣고 하던 일을 정리할 만큼 멀쩡한 앱을, 답이 늦다는 까닭으로 다시 띄운 것이다. liveness를 둔다면 기다리는 시간이나 횟수를 늘려 바쁜 것과 멈춘 것을 가를 여유를 준다.

farm-api에는 readiness만 3초 간격으로 남긴다. 늦게 뜨는 흉내도 끝났으니 `farm-api.yaml`에서 `env:`부터 `START_DELAY`의 값까지 세 줄을 지우고, 시험하던 파드들을 치운 다음 고친 파일을 넣는다. 다음 장부터는 `readinessProbe`와 `preStop`이 든 이 파일을 이어 쓴다.

```bash
kubectl delete pod stuck slow client
kubectl apply -f farm-api.yaml
```

## 6. 프로브가 장애를 키울 때

프로브에 무엇을 물을지도 정해야 한다. 농장주에게 작업 기록을 보여 주려면 데이터베이스가 있어야 하니, 데이터베이스까지 확인하면 더 꼼꼼한 프로브가 될 것 같다. 정말 그런지 farm-api를 세 벌 띄워 견주어 보았다. 하나는 liveness로 데이터베이스를 읽는 주소인 `/worklogs`를 묻고, 하나는 readiness로 같은 주소를 묻는다. 나머지 하나는 지금의 farm-api처럼 데이터베이스를 묻지 않는다. 저마다 파드는 둘이다.

그런 다음 데이터베이스를 껐다가 4분 뒤에 켰다. 그동안 세 앱의 `/fields`를 1초마다 하나씩 불렀다. 밭의 이름을 돌려주는 이 주소는 데이터베이스가 없어도 답할 수 있다.

![데이터베이스가 4분 멈춘 동안 세 앱의 /fields가 답하지 못한 때를 주황으로 칠한 시간 그림](/images/study-kubernetes/19-db-outage-light.png)
![데이터베이스가 4분 멈춘 동안 세 앱의 /fields가 답하지 못한 때를 주황으로 칠한 시간 그림](/images/study-kubernetes/19-db-outage-dark.png)

주황은 `/fields`가 답하지 못한 때다. 데이터베이스가 필요 없는 요청이니 어느 앱도 놓칠 까닭이 없었다.

| 데이터베이스를 묻는 곳 | 파드마다 다시 시작 | 실패한 `/fields` |
|---|---:|---:|
| liveness | 6번 | 241건 중 59건 |
| readiness | 0번 | 241건 중 230건 |
| 묻지 않음 | 0번 | 0건 |

liveness로 물은 앱은 30초마다 파드 둘이 함께 다시 시작했다. 같은 데이터베이스를 물으니 실패하는 때도 같다. 그러다 4절에서처럼 쉬는 시간이 다시 시작하는 간격보다 길어지자 `CrashLoopBackOff`에 걸려, 가운데의 넓은 주황 칸처럼 50초 넘게 아무도 답하지 못했다. 데이터베이스가 돌아온 뒤에도 파드 하나는 남은 시간을 마저 쉬느라 76초를 더 기다렸다. 앱에는 처음부터 아무 탈이 없었다.

readiness로 물은 앱은 한 번도 다시 시작하지 않았고, 데이터베이스가 돌아오자 5초 만에 회복했다. 하지만 그동안은 가장 많이 놓쳤다. 두 파드가 함께 준비되지 않은 것이 되면서, 서비스가 요청을 보낼 곳이 사라졌기 때문이다.

그러면 무엇을 물어야 할까. 기준은 실패했을 때 하는 일에서 나온다.

liveness에는 다시 시작하면 나아지는 것만 묻는다. 데이터베이스가 멈춘 것은 앱을 다시 띄운다고 낫지 않는다. 그 프로세스가 스스로 답할 수 있는 `/healthz`면 된다. 다른 서비스를 부르는 주소를 여기에 적으면, 그쪽의 고장이 이쪽의 다시 시작으로 번진다.

readiness에는 요청을 다른 파드로 돌리면 나아지는 것을 묻는다. 데이터베이스는 모든 파드가 함께 쓰므로 돌릴 곳이 없다. 데이터베이스 없이는 정말 아무것도 답할 수 없는 앱이 아니라면, readiness에도 넣지 않는 편이 낫다. farm-api의 `/readyz`가 제 준비만 확인하는 까닭이다. 데이터베이스가 멈췄다는 것은 프로브가 아니라 지표와 알림으로 안다([56장](/study/kubernetes/56-metrics-logs)).

::: tip 핵심 정리
- 프로브가 없으면 쿠버네티스는 1번 프로세스가 떠 있는지만 안다. 떠 있으면서 답하지 않는 앱은 `1/1 Running`으로 보인다.
- readiness가 실패하면 그 파드로 요청을 보내지 않는다. 다시 시작하지는 않는다. 요청을 받는 앱에는 늘 둔다.
- liveness가 실패하면 컨테이너를 다시 시작한다. 다시 시작하면 나아지는 고장이 있을 때만 두고, 데이터베이스 같은 바깥을 묻지 않는다.
- 느리게 뜨는 앱에는 startup을 둔다. 성공할 때까지 나머지 둘을 미루고, 성공하면 바로 끝난다.
- 알아채는 시간은 간격에 횟수를 곱한 값이다. readiness는 빠르게, liveness는 느긋하게 잡는다.
- 새 판을 요청 하나 흘리지 않고 올리려면 readiness와 preStop이 모두 있어야 한다.
:::

## 문제로 확인하기

::: quiz 확인
farm-api의 readiness 프로브에 `/readyz`를 적으려다 `/ready`라고 잘못 적어 올렸다. 1분 뒤의 모습이다. 지금 손님이 보낸 요청은 어떻게 되고 있는가?

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-5c99ddf994-2fths   0/1     Running   0          60s
farm-api-8497c59974-6zwjc   1/1     Running   0          2m1s
farm-api-8497c59974-h7nj7   1/1     Running   0          2m1s
farm-api-8497c59974-v8n69   1/1     Running   0          2m1s
```

1. 준비된 파드가 하나도 없어 모두 거절된다
2. 새 파드로도 나뉘어 가서 넷에 하나꼴로 404를 받는다
3. 새 파드가 죽고 뜨기를 되풀이해 이따금 끊긴다
4. 옛 파드 셋이 모두 받아 정상으로 답한다

답: 4

`/ready`라는 주소가 없어 404가 돌아오니, 새 파드는 준비됐다는 답을 한 번도 하지 못한다. 준비되지 않은 파드로는 요청이 가지 않고, 롤아웃도 새 파드가 준비되기를 기다리느라 옛 파드를 지우지 않는다. 손님은 아무것도 모른다. 주소를 고쳐 다시 넣으면 멈췄던 롤아웃이 이어진다.

404는 kubelet이 프로브의 답으로 받은 것이지 손님이 받은 것이 아니다. readiness의 실패로는 컨테이너가 다시 시작하지도 않는다. `RESTARTS`가 0인 것이 그 표시다.
:::

::: quiz 확인
뜨는 데 보통 40초, 가장 느린 날에는 90초가 걸리는 앱이 있다. startup 프로브를 `periodSeconds: 5`로 둔다. 가장 느린 날에도 뜨다가 죽지 않으려면 `failureThreshold`는 적어도 얼마여야 하는가?

답: 18

5초마다 묻는 것을 몇 번까지 봐줘야 90초가 되는지를 셈한다. 90을 5로 나누면 18이다. 실제로는 더 느린 날에 대비해 조금 더 얹는다. startup은 성공하는 순간 끝나므로 넉넉히 잡아도 빨리 뜬 날에 늦어지지 않는다.

8이라고 답했다면 보통 때의 40초로 셈한 것이다. 그러면 가장 느린 날에 앱이 뜨다가 죽고, 다시 처음부터 뜨다가 또 죽는다.
:::

::: quiz 확인
뜨는 데 30초가 걸리는 앱에 readiness 프로브를 두었다. 그런데도 새 판을 올릴 때마다 요청 여러 건이 시간 초과로 실패한다. 까닭을 찾으려고 같은 프로브를 단 파드 `early`를 하나 띄웠더니 3초 만에 이렇게 되었고, 이때 불러 보면 답이 없다. 까닭은 무엇인가?

```yaml
      readinessProbe:
        tcpSocket:
          port: 8080
        periodSeconds: 3
```

```text
NAME    READY   STATUS    RESTARTS   AGE
early   1/1     Running   0          3s
```

1. 간격이 3초로 짧아 앱이 물음에 답하느라 뜨지 못한다
2. readiness는 다시 시작만 시킬 뿐 요청을 막지는 않는다
3. 포트가 열렸는지만 보므로 아직 답하지 못하는 앱도 통과한다
4. startup 프로브가 없으면 readiness는 묻지 않고 넘어간다

답: 3

이 앱은 포트부터 열어 두고 30초 동안 준비한다. 연결은 되니 `tcpSocket`은 바로 성공하고, 파드는 답할 수 없는데도 준비된 것이 된다. 롤아웃은 그것을 믿고 옛 파드를 지운다. `httpGet`으로 `/readyz`처럼 실제로 답하는 주소를 물으면 30초가 지나야 `1/1`이 된다.

요청을 막는 것이 readiness이고 다시 시작시키는 것은 liveness와 startup이다. startup 프로브가 없으면 readiness는 컨테이너가 뜨자마자 묻기 시작한다.
:::

## 다음 챕터

[디플로이먼트: 멈추지 않고 판 바꾸기](/study/kubernetes/20-deployment)에서는 이 장과 앞 장에서 여러 번 돌린 롤아웃의 속을 들여다본다. 새 파드와 옛 파드를 한 번에 몇 개씩 바꿀지 정하고, 멈춰 선 배포를 알아채고 되돌린다.
