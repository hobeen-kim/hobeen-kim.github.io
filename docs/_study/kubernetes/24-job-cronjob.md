---
title: "잡과 크론잡"
description: "새벽마다 밭 통계를 내는 배치를 클러스터에 맡긴다. 끝나는 일을 잡으로 띄우고, 실패하면 다시 하게 하고, 크론잡으로 시각을 정한 다음, 겹치거나 건너뛸 때 무슨 일이 생기는지 재 본다."
date: 2026-12-24
tags: [쿠버네티스, 잡, 크론잡, 배치]
prev: /study/kubernetes/23-statefulset
next: /study/kubernetes/25-requests-limits
---

# 잡과 크론잡

## 면접 질문

::: details Q1. (기본) 잡은 디플로이먼트와 무엇이 다른가?
바라는 결말이 다르다. 디플로이먼트는 파드가 늘 떠 있기를 바라므로, 할 일을 마치고 스스로 끝난 컨테이너도 다시 시작한다. 잡은 파드가 성공으로 끝나기를 바란다. 성공하면 거기서 멈추고, 실패하면 정해 둔 횟수까지 다시 한다. 그래서 잡의 `restartPolicy`에는 `Always`를 적을 수 없고 `Never`나 `OnFailure`만 적는다.
:::

::: details Q2. (기본) 잡의 파드가 실패하면 어떻게 되는가?
새 파드를 만들어 처음부터 다시 한다. 10초, 20초, 40초처럼 쉬는 시간을 두 배씩 늘리고, `backoffLimit`(기본 6)만큼 다시 해도 안 되면 잡이 `Failed`로 끝난다. 매달린 채 끝나지 않는 일은 `activeDeadlineSeconds`로 끊고, 다시 해도 소용없는 실패는 `podFailurePolicy`로 종료 코드를 보고 곧바로 끝낸다.
:::

::: details Q3. (기본) 크론잡의 시각을 정할 때 무엇을 조심해야 하는가?
시간대다. `timeZone`을 적지 않으면 쿠버네티스를 돌리는 쪽의 시간대로 읽는데, 대개 UTC라서 새벽 세 시로 적은 일이 한국에서는 낮 열두 시에 돈다. 앞의 것이 끝나지 않았을 때 어떻게 할지(`concurrencyPolicy`)와 제때 시작하지 못했을 때 언제까지 늦어도 되는지(`startingDeadlineSeconds`)도 함께 정한다.
:::

::: details Q4. (심화) 배치를 두 번 돌아도 괜찮게 만들어야 하는 까닭은 무엇인가?
일을 마친 파드가 끝났다고 알리기 전에 죽으면, 잡은 일이 끝난 줄 모르고 새 파드를 띄우기 때문이다. 크론잡이 같은 일정에 잡을 둘 만드는 드문 경우도 있다. 쿠버네티스는 꼭 한 번만 도는 것을 약속하지 않는다. 그래서 날짜를 기본 키로 삼아 덮어쓰는 식으로, 몇 번을 돌아도 결과가 같게 만든다.
:::

::: details Q5. (심화) 크론잡이 세 시간 멈췄다가 깨어나면, 매분 돌게 해 둔 일은 몇 번 도는가?
밀린 몫으로는 한 번뿐이다. 놓친 일정이 몇이든 가장 최근 것 하나만 시작하고 나머지는 버린다. 놓친 것이 100번을 넘으면 `TooManyMissedTimes`라는 경고를 남기지만 그래도 하나는 돈다. 놓친 몫을 모두 채워야 하는 일이라면 돈 횟수에 기대지 말고, 어디까지 처리했는지를 적어 두고 이어서 처리하게 만든다.
:::

::: info 학습 목표
- 한 번 하고 끝나는 일을 잡으로 띄우고, 끝났는지와 결과를 확인할 수 있다.
- 실패한 잡이 언제, 몇 번까지 다시 도는지 출력에서 읽고, 그 한도를 정할 수 있다.
- 큰 일을 번호가 붙은 파드 여럿에 나눠 맡길 수 있다.
- 크론잡의 일정과 시간대를 적고, 다음 날을 기다리지 않고 시험해 볼 수 있다.
- 앞의 잡이 끝나지 않았거나 일정을 놓쳤을 때 무엇이 도는지 설명할 수 있다.
:::

농장주들은 아침마다 밭 통계를 본다. 서버가 한 대이던 때는 그 서버의 crontab에 적은 한 줄이 새벽 세 시에 통계를 냈다. 앱을 쿠버네티스로 옮기고 나니 통계를 낼 곳이 없어졌다. 개발자가 보내온 크론잡 매니페스트는 [14장](/study/kubernetes/14-objects-manifests)에서 첫 줄 때문에 거절당했다.

그 줄을 고친 파일이 돌아왔다. 소라는 새벽에 맡기기 전에, 안에 든 프로그램부터 눈앞에서 한 번 돌려 보기로 했다. 앱을 띄울 때 늘 하던 대로 `farm-api.yaml`의 디플로이먼트를 베껴, 이름과 라벨을 모두 `field-stats`로 바꾸고 컨테이너가 통계 프로그램을 실행하게 적어 넣었다. 라벨까지 바꾼 것은 `app: farm-api`가 남아 있으면 서비스 farm-api가 이 파드에도 요청을 보내기 때문이다.

미리 말해 두면 이것은 맞는 방법이 아니었다. 잡의 매니페스트가 나올 때까지는 따라 치지 말고 눈으로만 본다. 통계 프로그램은 거기에 그대로 들어 있다.

## 1. 끝나는 일

1분쯤 뒤에 로그와 파드를 보았다.

```bash
kubectl logs deployment/field-stats
kubectl get pods -l app=field-stats
```

```text
밭 2 곳: {'벼': 1, '콩': 1}

NAME                           READY   STATUS      RESTARTS      AGE
field-stats-56b7c9b578-n6sb4   0/1     Completed   3 (57s ago)   70s
```

통계는 제대로 나왔고 `STATUS`도 끝났다는 뜻의 `Completed`다. 그런데 `RESTARTS`가 이상하다. 1분 사이에 세 번이나 다시 시작했고, 지금은 [18장](/study/kubernetes/18-pod-lifecycle)에서 본 대로 쉬었다가 또 시작할 참이다. 그대로 두면 같은 통계를 밤새 되풀이해서 낸다.

프로그램은 잘못이 없다. 할 일을 마치고 종료 코드 0으로 얌전히 끝났을 뿐이다. 맡긴 곳이 맞지 않았다. 디플로이먼트는 파드가 늘 떠 있기를 바라므로 끝난 것도 멈춘 것으로 보고 다시 시작한다. 끝나도 두라고 `restartPolicy: Never`를 적으면 되지 않을까. 넣어 보면 `supported values: "Always"`라며 받아 주지 않는다.

성공으로 끝나는 것이 목표인 일은 **잡**(Job)에 맡긴다. 소라는 디플로이먼트를 지우고 `stats-job.yaml`을 새로 썼다. 여기서부터는 함께 따라 한다.

```yaml
# stats-job.yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: field-stats
spec:
  template:                    # 파드의 틀
    metadata:
      labels:
        app: field-stats
    spec:
      restartPolicy: Never     # 끝나면 그대로 둔다
      containers:
        - name: stats
          image: farm-api:2.0  # 파이썬이 들어 있어 빌려 쓴다
          command:
            - python
            - -c
            - |
              import collections, json, urllib.request
              fields = json.load(urllib.request.urlopen("http://farm-api/fields", timeout=5))
              crops = collections.Counter(f["crop"] for f in fields)
              print("밭", len(fields), "곳:", dict(crops))
```

`template` 아래는 늘 보던 파드의 틀이다. `restartPolicy`를 꼭 적어야 하고, 고를 수 있는 값은 `Never`와 `OnFailure` 둘뿐이다. 프로그램은 넉 줄이다. 서비스 이름으로 farm-api를 불러 밭의 목록을 받고, 작물마다 몇 곳인지 세어 찍는다.

```bash
kubectl apply -f stats-job.yaml
kubectl wait --for=condition=Complete job/field-stats --timeout=2m
kubectl get jobs,pods -l app=field-stats
kubectl logs job/field-stats
```

```text
job.batch/field-stats created

job.batch/field-stats condition met

NAME                    STATUS     COMPLETIONS   DURATION   AGE
job.batch/field-stats   Complete   1/1           3s         3s

NAME                    READY   STATUS      RESTARTS   AGE
pod/field-stats-4nmj6   0/1     Completed   0          3s

밭 2 곳: {'벼': 1, '콩': 1}
```

이번에는 끝난 것이 끝난 것으로 보인다. `COMPLETIONS`의 `1/1`은 성공해야 할 파드 하나가 성공했다는 뜻이다. 파드의 `READY`가 `0/1`인 것도 고장이 아니다. 끝났으니 요청을 받을 컨테이너가 없을 뿐이다.

일을 마친 파드를 바로 지우지 않고 남겨 두는 것은 로그를 보라는 배려다. 대신 치우는 일이 남는다. 잡을 지우면 그 파드도 함께 사라지고, `spec` 아래에 `ttlSecondsAfterFinished: 3600`을 적어 두면 끝난 지 한 시간 뒤에 [저절로 지워진다](https://kubernetes.io/docs/concepts/workloads/controllers/job/#ttl-mechanism-for-finished-jobs).

한 번 더 돌리고 싶다고 `apply`를 다시 치면 `unchanged`만 나온다. 적힌 일은 이미 끝났으니 맞출 것이 없다. 틀을 고쳐 넣는 것도 `field is immutable`이라며 거절당한다. 다시 돌리려면 잡을 지우고 새로 만든다.

잡의 파드에 곁에서 돕는 컨테이너를 넣을 때는 18장의 사이드카로 적는다. `containers`에 나란히 적으면 통계가 끝난 뒤에도 도우미가 혼자 돌아서 잡이 끝나지 않는다.

## 2. 실패했을 때

통계는 farm-api가 답해야 낼 수 있다. 하필 새벽 세 시에 farm-api가 내려가 있으면 어떻게 될까. farm-api를 잠깐 치워 두고 잡을 다시 돌려 본다.

```bash
kubectl scale deployment farm-api --replicas=0
kubectl wait --for=delete pod -l app=farm-api --timeout=1m
kubectl delete job field-stats
kubectl apply -f stats-job.yaml
```

20초쯤 두었다가 본다.

```bash
kubectl get pods -l app=field-stats
kubectl logs job/field-stats --tail=1
```

```text
NAME                READY   STATUS   RESTARTS   AGE
field-stats-565q5   0/1     Error    0          20s
field-stats-7dzfm   0/1     Error    0          9s

Found 2 pods, using pod/field-stats-565q5
urllib.error.URLError: <urlopen error [Errno 111] Connection refused>
```

받을 파드가 없으니 연결이 거절됐다. 프로그램은 오류를 내며 0이 아닌 종료 코드로 끝났고, 파드는 `Error`로 남았다. 그런데 파드가 하나가 아니다. 잡이 실패한 것을 보고 새 파드로 처음부터 다시 해 본 것이다. farm-api를 되돌려 놓고 어떻게 끝나는지 기다린다.

```bash
kubectl scale deployment farm-api --replicas=3
kubectl wait --for=condition=Complete job/field-stats --timeout=3m
kubectl get pods -l app=field-stats --sort-by=.metadata.creationTimestamp
```

```text
deployment.apps/farm-api scaled

job.batch/field-stats condition met

NAME                READY   STATUS      RESTARTS   AGE
field-stats-565q5   0/1     Error       0          34s
field-stats-7dzfm   0/1     Error       0          23s
field-stats-4rxlm   0/1     Completed   0          2s
```

두 번 실패하고 세 번째에 성공했다. `AGE`를 견주면 둘째는 첫째보다 11초, 셋째는 둘째보다 21초 늦게 떴다. farm-api가 더 늦게 돌아왔다면 다음은 40초 뒤다. 실패할 때마다 10초에서 시작해 두 배씩, [길게는 10분까지](https://kubernetes.io/docs/concepts/workloads/controllers/job/#pod-backoff-failure-policy) 쉬었다가 다시 하기 때문이다. 새벽에 잠깐 있던 고장이라면 아침에 소라가 볼 것은 `Complete` 하나다.

### 언제 그만둘까

끝내 안 되는 일도 있다. 잡은 `backoffLimit`에 적은 횟수까지만 다시 하고, 적지 않으면 여섯 번이다. 쉬는 시간을 더하면 10분 반쯤 버티는 셈이다. 그래도 안 되면 잡의 `STATUS`가 `Failed`로 바뀌고, `kubectl describe job`의 맨 아래에 까닭이 남는다. 두 번까지만 다시 하게 해 두고 늘 실패하는 프로그램을 돌린 결과다.

```text
Events:
  Type     Reason                Age    From            Message
  ----     ------                ----   ----            -------
  Normal   SuccessfulCreate      4m14s  job-controller  Created pod: field-stats-bad-gx58v
  Normal   SuccessfulCreate      4m4s   job-controller  Created pod: field-stats-bad-l9z6d
  Normal   SuccessfulCreate      3m44s  job-controller  Created pod: field-stats-bad-m7lnx
  Warning  BackoffLimitExceeded  3m41s  job-controller  Job has reached the specified backoff limit
```

횟수로 끊을 수 없는 고장도 있다. 상대가 답을 하지 않아 프로그램이 매달려 있으면 실패도 성공도 아니어서 잡은 언제까지나 `Running`이다. 거꾸로, 입력이 잘못되어 몇 번을 해도 똑같이 실패할 일이라면 다시 하는 만큼 시간만 버린다. 두 경우를 막는 칸이 따로 있다.

```yaml
spec:
  backoffLimit: 2              # 두 번까지만 다시 한다
  activeDeadlineSeconds: 1800  # 다 합쳐 30분을 넘기면 그만둔다
  podFailurePolicy:
    rules:
      - action: FailJob        # 종료 코드가 42면 다시 하지 않는다
        onExitCodes:
          operator: In
          values: [42]
```

`activeDeadlineSeconds`는 다시 한 것까지 모두 더한 시간이다. 넘으면 돌고 있던 파드를 끝내고 `DeadlineExceeded`로 실패한다. `podFailurePolicy`는 프로그램과 하는 약속이다. 다시 해도 소용없다고 판단했을 때 42로 끝나게 짜 두면, 잡은 첫 파드에서 바로 `Failed`가 된다. 숫자는 우리가 정한다. 이 칸은 `restartPolicy`가 `Never`일 때만 쓸 수 있다.

`Never` 대신 `OnFailure`를 적으면 새 파드를 만들지 않고 같은 파드 안에서 컨테이너만 다시 시작한다. 파드가 쌓이지 않아 깔끔하지만, 한도에 닿으면 잡이 그 파드를 지워 버려서 로그도 함께 사라진다. 왜 실패했는지 보아야 하는 배치에는 `Never`가 낫다.

### 두 번 돌아도 괜찮게

다시 해 주는 것은 고맙지만 걱정이 하나 생긴다. 지금의 `field-stats`는 화면에 찍기만 한다. 앞으로 통계를 데이터베이스에 적는다면, 다 적어 놓고 끝나기 직전에 죽는 일도 있을 수 있다.

![첫 파드가 통계를 적은 뒤 노드가 죽어, 잡이 만든 새 파드가 같은 통계를 한 번 더 적는 순서](/images/study-kubernetes/24-twice-light.png)
![첫 파드가 통계를 적은 뒤 노드가 죽어, 잡이 만든 새 파드가 같은 통계를 한 번 더 적는 순서](/images/study-kubernetes/24-twice-dark.png)

그림의 3번에서 노드가 죽으면 잡이 아는 것은 성공했다는 소식이 없다는 사실뿐이다. 통계가 이미 적혔는지는 알 길이 없으니 다시 하는 수밖에 없다. 공식 문서도 하나만 돌게 적은 잡이 [두 번 시작될 때가 있다](https://kubernetes.io/docs/concepts/workloads/controllers/job/#handling-pod-and-container-failures)고 못 박는다. 새벽마다 잡을 만들어 줄 크론잡(4절)도 드물게는 같은 때의 잡을 [둘 만든다](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#job-creation).

막을 수 없다면 두 번 돌아도 탈이 없게 만든다. 날짜를 기본 키(표에서 같은 값이 두 줄 있을 수 없는 열)로 삼아, 그날 것이 있으면 새 줄을 더하지 않고 덮어쓰면 된다. 그림의 5번이 몇 번 되풀이되든 표에는 12월 28일이 한 줄이다. 이렇게 몇 번을 해도 결과가 같은 성질을 **멱등**(idempotent)이라고 한다. 메일을 보내는 일처럼 덮어쓸 수 없는 일이라면, 보냈다는 표시를 먼저 찾아보고 없을 때만 보낸다. 18장에서 잡으로 빼자고 했던, 데이터베이스의 표를 바꾸는 일도 마찬가지다. 잡에 맡겼다고 꼭 한 번만 돈다는 약속은 없으니, 이미 바꾼 표라면 그냥 지나가게 짠다.

## 3. 여러 개를 나눠서

밭이 두 곳일 때는 통계가 1초면 끝난다. 농장주가 늘어 밭이 수만 곳이 되고, 날씨까지 견주느라 하나로는 새벽 안에 끝나지 않는다고 해 보자. 일을 넷으로 갈라 파드 여럿이 나눠 하면 된다.

먼저 떠오르는 것은 파드의 수를 늘리는 것이다. 그런데 같은 틀로 찍어 낸 파드 넷은 똑같은 프로그램을 돌린다. 저마다 밭 전체를 훑으면 같은 일을 네 번 할 뿐이다. 나눠 하려면 파드마다 자기가 몇 번째인지 알아야 한다.

```yaml
# stats-split.yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: stats-split
spec:
  completions: 4               # 넷이 성공해야 끝난다
  parallelism: 2               # 한꺼번에 둘까지
  completionMode: Indexed      # 파드마다 0부터 번호를 준다
  template:
    metadata:
      labels:
        app: stats-split
    spec:
      restartPolicy: Never
      containers:
        - name: stats
          image: busybox:1.37
          command:
            - sh
            - -c
            - echo "4로 나눈 나머지가 $JOB_COMPLETION_INDEX 인 밭을 맡는다"; sleep 5
```

`completionMode: Indexed`를 적으면 파드마다 번호가 하나씩 돌아가고, 컨테이너는 그 번호를 환경 변수 `JOB_COMPLETION_INDEX`로 받는다. 여기서는 나누는 모습만 보려고 자기 몫을 말한 뒤 5초를 쉬게 했다. 진짜 프로그램이라면 밭의 번호를 4로 나눈 나머지가 자기 번호와 같은 것만 골라 읽는다.

```bash
kubectl apply -f stats-split.yaml
kubectl wait --for=condition=Complete job/stats-split --timeout=2m
kubectl get pods -l app=stats-split
kubectl logs -l app=stats-split
```

```text
job.batch/stats-split created

job.batch/stats-split condition met

NAME                  READY   STATUS      RESTARTS   AGE
stats-split-0-szssh   0/1     Completed   0          17s
stats-split-1-nlczc   0/1     Completed   0          17s
stats-split-2-7pbhm   0/1     Completed   0          9s
stats-split-3-m2gv9   0/1     Completed   0          9s

4로 나눈 나머지가 0 인 밭을 맡는다
4로 나눈 나머지가 1 인 밭을 맡는다
4로 나눈 나머지가 2 인 밭을 맡는다
4로 나눈 나머지가 3 인 밭을 맡는다
```

파드의 이름에도 번호가 붙었다. `AGE`를 보면 0번과 1번이 먼저 뜨고, 자리가 나는 대로 2번과 3번이 이어서 떴다. 실패했을 때도 번호가 도움이 된다. 2번이 실패하면 새 파드가 같은 2번을 이어받으므로 이미 끝난 몫은 다시 하지 않는다. 몫 하나가 끝내 실패하면 잡 전체가 멈추는데, `backoffLimitPerIndex`를 적으면 다시 하는 횟수를 [번호마다 따로 세어](https://kubernetes.io/docs/concepts/workloads/controllers/job/#backoff-limit-per-index) 나머지 몫은 끝까지 돈다.

번호로 가르려면 일을 미리 똑같이 나눌 수 있어야 한다. 몫마다 걸리는 시간이 들쭉날쭉하면 할 일을 큐에 쌓아 두고 파드가 하나씩 꺼내 가는 편이 낫다. 이때는 `completions`를 비우고 `parallelism`만 적는다. 주의할 것은 끝나는 규칙이다. 파드 하나라도 성공하면 잡은 [새 파드를 더 만들지 않고](https://kubernetes.io/docs/concepts/workloads/controllers/job/#parallel-jobs) 남은 것이 끝나기를 기다린다. 그러니 큐가 빈 것을 보았을 때만 성공으로 끝나게 짠다.

## 4. 새벽마다

프로그램도 잡도 확인했으니 새벽에 맡길 차례다. 정해진 때마다 잡을 만들어 주는 것이 **크론잡**(CronJob)이다. 언제 만들지는 crontab에서 쓰던 다섯 자리로 적는다.

![cron 일정의 다섯 자리에 분 0, 시 3이 적혀 있고 일, 월, 요일은 별표인 모습](/images/study-kubernetes/24-cron-fields-light.png)
![cron 일정의 다섯 자리에 분 0, 시 3이 적혀 있고 일, 월, 요일은 별표인 모습](/images/study-kubernetes/24-cron-fields-dark.png)

별표는 아무 때나 맞는다는 뜻이다. 그래서 `0 3 * * *`는 어느 날이든 세 시 0분이 된다. `*/5 * * * *`는 5분마다, `0 9 * * 1-5`는 월요일부터 금요일까지 아침 아홉 시다. 이제 개발자가 고쳐 온 `field-stats.yaml`을 읽어 보자.

```yaml
# field-stats.yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: field-stats
spec:
  schedule: "0 3 * * *"
  timeZone: Asia/Seoul         # 이 시각은 서울의 것이다
  jobTemplate:                 # 여기부터 잡의 틀
    spec:
      backoffLimit: 2
      template:
        # 1절의 template 아래와 같다
```

틀 안에 틀이 들었다. `jobTemplate`은 때마다 찍어 낼 잡이고, 그 안의 `template`은 잡이 찍어 낼 파드다. 옮겨 적다 보면 들여쓰기가 어긋나기 쉬우니 완성된 파일을 접어 둔다.

::: details field-stats.yaml 전체
```yaml
# field-stats.yaml
apiVersion: batch/v1
kind: CronJob
metadata:
  name: field-stats
spec:
  schedule: "0 3 * * *"
  timeZone: Asia/Seoul
  jobTemplate:
    spec:
      backoffLimit: 2
      template:
        metadata:
          labels:
            app: field-stats
        spec:
          restartPolicy: Never
          containers:
            - name: stats
              image: farm-api:2.0
              command:
                - python
                - -c
                - |
                  import collections, json, urllib.request
                  fields = json.load(urllib.request.urlopen("http://farm-api/fields", timeout=5))
                  crops = collections.Counter(f["crop"] for f in fields)
                  print("밭", len(fields), "곳:", dict(crops))
```
:::

시험하던 잡을 치우고 넣는다. 제대로 적었는지 보려고 새벽까지 기다릴 까닭은 없다. `--from`을 주면 크론잡의 틀로 잡을 지금 하나 만들 수 있다.

```bash
kubectl delete job field-stats stats-split
kubectl apply -f field-stats.yaml
kubectl create job stats-now --from=cronjob/field-stats
kubectl wait --for=condition=Complete job/stats-now --timeout=2m
kubectl get cronjobs,jobs
kubectl logs job/stats-now
```

```text
…

cronjob.batch/field-stats created

job.batch/stats-now created

job.batch/stats-now condition met

NAME                        SCHEDULE    TIMEZONE     SUSPEND   ACTIVE   LAST SCHEDULE   AGE
cronjob.batch/field-stats   0 3 * * *   Asia/Seoul   False     0        <none>          3s

NAME                  STATUS     COMPLETIONS   DURATION   AGE
job.batch/stats-now   Complete   1/1           3s         3s

밭 2 곳: {'벼': 1, '콩': 1}
```

`TIMEZONE`이 `<none>`이면 배포하기 전에 한 번 더 본다. 시간대를 적지 않은 크론잡은 컨트롤러 매니저의 시계를 따르는데, 컨트롤 플레인은 대개 UTC로 돈다. 우리 클러스터도 그렇다. UTC의 세 시는 서울의 낮 열두 시라, 아침에 볼 통계가 점심때 나온다.

날마다 돌고 나면 셋의 관계는 이렇게 된다.

![크론잡이 날마다 잡을 하나씩 만들고, 잡은 성공할 때까지 파드를 만드는 모습](/images/study-kubernetes/24-cron-job-pod-light.png)
![크론잡이 날마다 잡을 하나씩 만들고, 잡은 성공할 때까지 파드를 만드는 모습](/images/study-kubernetes/24-cron-job-pod-dark.png)

크론잡이 하는 일은 때맞춰 잡을 만드는 것까지다. 27일처럼 첫 파드가 실패했을 때 다시 하는 것은 그날의 잡이 맡는다. 잡의 이름은 `field-stats-29973240`처럼 크론잡의 이름 뒤에 숫자가 붙는다. 예정된 시각을 1970년부터 분으로 센 값이다. 이 숫자가 붙을 자리를 남겨야 해서 크론잡의 이름은 52자까지만 지을 수 있다.

끝난 잡은 크론잡이 알아서 치운다. [성공한 것 셋, 실패한 것 하나](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#jobs-history-limits)만 남기므로, 아침에 `kubectl get jobs`를 치면 사흘 치가 보인다. 더 두고 싶으면 `successfulJobsHistoryLimit`와 `failedJobsHistoryLimit`를 적는다. 손으로 만든 `stats-now`는 여기에 들지 않으니 직접 지운다.

::: warning 실패해도 아무도 부르지 않는다
crontab은 오류를 메일로 보내 주기라도 했지만, 크론잡은 `Failed`인 잡을 남길 뿐이다. 통계가 며칠째 나오지 않아도 `kubectl get jobs`를 쳐 보기 전에는 모른다. 잡의 실패를 알림으로 받는 이야기는 [56장](/study/kubernetes/56-metrics-logs)에서 이어진다.
:::

## 5. 겹쳐 돌고, 건너뛸 때

통계는 몇 초면 끝나고 하루에 한 번 돈다. 그런데 5분마다 도는 배치가 어느 날 7분 걸린다면, 앞의 것이 끝나지도 않았는데 다음 때가 온다. 이럴 때 어떻게 할지는 `concurrencyPolicy`가 정한다. 값은 셋이다. `Allow`는 겹쳐도 돌리고, `Forbid`는 앞의 것이 끝날 때까지 새로 만들지 않고, `Replace`는 앞의 것을 지우고 새로 만든다. 적지 않으면 `Allow`다.

말로는 뻔해 보여서 돌려 보았다. 90초를 쉬는 일을 `* * * * *`로 매분 만들게 하고, 값만 다르게 적은 크론잡 셋을 나란히 두었다. 만든 때와 끝난 때를 모아 그리면 셋이 전혀 다르게 돈다.

![매분 도는 93초짜리 잡이 Allow에서는 겹치고, Forbid에서는 밀리고, Replace에서는 모두 중간에 지워지는 시간표](/images/study-kubernetes/24-overlap-light.png)
![매분 도는 93초짜리 잡이 Allow에서는 겹치고, Forbid에서는 밀리고, Replace에서는 모두 중간에 지워지는 시간표](/images/study-kubernetes/24-overlap-dark.png)

뜨고 끝나는 시간까지 더해 하나가 93초씩 걸렸다. `Allow`에서는 1분마다 앞의 33초 동안 둘이 함께 돈다. 일이 점점 느려지면 셋, 넷으로 늘어 서로의 발목을 잡는다. `Replace`에서는 하나도 끝나지 못했다. 60초마다 앞의 것이 지워지니 90초짜리 일이 끝까지 갈 틈이 없다. 늘 새것만 뜻이 있고 금방 끝나는 일에나 맞는다.

`Forbid`는 이름만 보면 겹친 일정을 버릴 것 같다. 출력을 보면 조금 다르다. `예정`은 잡에 붙은 `batch.kubernetes.io/cronjob-scheduled-timestamp` 애너테이션의 값이다.

```text
잡                     예정       만든 때    끝난 때
slow-forbid-29974374   12:54:00   12:54:00   12:55:33
slow-forbid-29974375   12:55:00   12:55:33   12:57:06
slow-forbid-29974377   12:57:00   12:57:06   12:58:39
```

55분에 돌 차례였던 잡은 앞의 것이 끝나자마자 33초 늦게 시작했다. 그것이 도는 동안 지나간 56분의 것은 사라졌고, 다음에는 57분의 것이 또 조금 늦게 돈다. 앞의 것이 끝나면 밀린 일정 가운데 가장 최근 것 하나를 시작하는 것이다. `field-stats`는 같은 표를 둘이 함께 고치지 않도록 `Forbid`로 둔다.

### 놓친 일정

일정을 놓치는 일은 겹칠 때 말고도 있다. 클러스터를 점검하느라 컨트롤 플레인을 내렸거나, `suspend: true`로 크론잡을 쉬게 했을 때다. 매분 도는 크론잡을 멈춰 두고, 마지막으로 돈 때를 세 시간 전으로 고친 다음 깨워 보았다. 180번을 놓친 셈이다.

```text
LAST SEEN   TYPE      REASON               …   MESSAGE
6s          Warning   TooManyMissedTimes   …   too many missed start times. Set or decrease .spec.startingDeadlineSeconds or check clock skew
6s          Normal    SuccessfulCreate     …   Created job every-minute-29974374
…
```

이벤트에 찍힌 잡은 하나다. 180개가 한꺼번에 몰려나오지 않았다. 놓친 것이 몇이든 [가장 최근 하나만](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/#job-creation) 돈다. 놓친 것이 100번을 넘으면 시계가 틀어진 것은 아닌지 보라는 경고가 붙지만, 그래도 하나는 돈다. 버려진 179번의 몫까지 채워야 하는 일이라면 돈 횟수에 기대지 않게 짠다. 어디까지 처리했는지를 적어 두고, 돌 때마다 거기서부터 지금까지를 한꺼번에 처리하는 것이다.

하나가 도는 것이 늘 반가운 일도 아니다. 새벽에 멈춘 클러스터가 아침 아홉 시에 살아났다고 하자. 접속이 가장 몰리는 때에 새벽 세 시의 통계가 돌기 시작한다. 얼마나 늦게까지 시작해도 되는지는 `startingDeadlineSeconds`에 적는다. 하루 한 번 도는 크론잡 둘이 두 시간 반쯤 전의 일정을 놓치게 해 두고 깨워 보니, 적지 않은 쪽은 곧바로 돌았고 3600을 적은 쪽은 다음 날을 기다렸다.

`field-stats.yaml`의 `timeZone` 아래에 두 줄을 더해 다시 넣는다.

```yaml
  concurrencyPolicy: Forbid
  startingDeadlineSeconds: 3600  # 한 시간 안에 시작하지 못하면 건너뛴다
```

```bash
kubectl apply -f field-stats.yaml
kubectl delete job stats-now
```

너무 짧게 적으면 안 된다. 크론잡을 맡은 컨트롤러는 10초마다 돌아보므로, 10초보다 작으면 제때에도 놓칠 수 있다.

이제 새벽 세 시에 일어날 사람은 없다. 통계가 겹쳐 돌 일도, 아침 아홉 시에 뒤늦게 돌 일도 없다. 그런데 통계가 도는 그 몇 분 동안 같은 노드의 farm-api는 괜찮을까. 누가 얼마를 써도 되는지는 아직 어디에도 적지 않았다.

::: tip 핵심 정리
- 끝나는 일은 디플로이먼트가 아니라 잡에 맡긴다. 잡은 파드가 성공할 때까지 다시 하고, 성공하면 멈춘다.
- 실패하면 10초부터 두 배씩 쉬며 `backoffLimit`까지 새 파드로 다시 한다. 매달린 일은 `activeDeadlineSeconds`로 끊는다.
- 같은 일이 두 번 돌 수 있다. 날짜를 기본 키로 삼아 덮어쓰는 식으로 몇 번을 해도 결과가 같게 만든다.
- 나눠 할 때는 `completionMode: Indexed`로 파드마다 번호를 준다. 수만 늘리면 같은 일을 여러 번 한다.
- 크론잡에는 `timeZone`을 꼭 적는다. 적지 않으면 대개 UTC로 읽는다.
- 놓친 일정은 몇이든 가장 최근 하나만 돈다. `Forbid`에서도 밀린 하나가 늦게 돌며, 얼마나 늦어도 되는지는 `startingDeadlineSeconds`가 정한다.
:::

## 문제로 확인하기

::: quiz 확인
개발자가 창고 재고를 세는 크론잡을 올렸다. 관계있는 줄은 이것뿐이고, 컨트롤 플레인의 시계는 UTC다. 이 일은 서울 시각으로 몇 시 몇 분에 도는가?

```yaml
spec:
  schedule: "30 20 * * *"
  jobTemplate:
    # …
```

답: 05:30 | 5:30 | 5시 30분 | 새벽 5시 30분 | 오전 5시 30분

`timeZone`이 없으므로 컨트롤러 매니저의 시간대인 UTC로 읽는다. UTC 20시 30분에 아홉 시간을 더하면 서울은 이튿날 새벽 5시 30분이다.

저녁 8시 30분에 돌게 하려던 것이었다면 일정은 그대로 두고 `timeZone: Asia/Seoul` 한 줄을 더한다. 아홉 시간을 빼서 `30 11 * * *`로 적어도 시각은 맞지만, 읽는 사람이 번번이 셈해야 한다.
:::

::: quiz 확인
10분마다 도는 크론잡에 `concurrencyPolicy: Forbid`를 적었다. `startingDeadlineSeconds`는 없다. 09:00에 시작한 잡이 그날따라 25분이 걸려 09:25에 끝났다. 바로 다음에 벌어지는 일은 무엇인가?

1. 09:30이 될 때까지 아무것도 시작하지 않는다
2. 09:10과 09:20의 잡이 한꺼번에 시작한다
3. 09:20의 잡 하나가 09:25에 시작한다
4. 09:10의 잡이 먼저 돌고, 끝나면 09:20의 잡이 돈다

답: 3

앞의 잡이 끝나면 밀린 일정 가운데 가장 최근 것 하나를 시작한다. 09:10의 것은 버려진다.

겹친 일정을 아예 버리는 것이라면 1번이 맞겠지만, `Forbid`는 함께 도는 것을 막을 뿐 늦게 시작하는 것까지 막지는 않는다. 정말 건너뛰게 하려면 `startingDeadlineSeconds`를 60처럼 짧게 적는다. 그러면 5분이나 늦은 09:20의 것은 시작하지 않는다.
:::

::: quiz 확인
작업 기록을 농장주마다 세어 요금표에 한 줄씩 더하는 잡이 있다. 빨리 끝내려고 아래처럼 고쳤더니 모든 농장주의 요금이 세 번씩 적혔다. 까닭은 무엇인가?

```yaml
spec:
  completions: 3
  parallelism: 3
  template:
    # …
```

1. 파드마다 맡을 몫을 가르지 않아 셋이 같은 일을 했다
2. 두 번 실패해서 세 번째 파드가 다시 적었다
3. `parallelism`이 `completions`보다 작아야 한다
4. 잡이 끝난 뒤 크론잡이 두 번 더 만들었다

답: 1

셋은 똑같은 틀에서 나와 똑같은 프로그램을 돌린다. 번호를 받지 못했으니 저마다 농장주 전부를 세어 적었다. `completionMode: Indexed`를 더하고, 프로그램이 `JOB_COMPLETION_INDEX`를 보고 자기 몫만 고르게 고친다.

다시 하느라 두 번 적히는 일도 있지만, 그때는 실패한 파드가 `Error`로 남는다. 요금표의 기본 키를 농장주와 날짜로 잡고 덮어쓰게 했다면, 이번 실수도 요금이 세 번 적히는 데까지 가지는 않았다.
:::

## 다음 챕터

[CPU와 메모리: 요청과 한도](/study/kubernetes/25-requests-limits)에서는 파드마다 얼마를 쓸지 적는다. 적은 숫자를 누가 언제 보는지, 넘으면 무슨 일이 생기는지 직접 넘겨 보며 확인한다.
