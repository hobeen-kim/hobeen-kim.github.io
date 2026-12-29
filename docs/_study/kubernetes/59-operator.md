---
title: "오퍼레이터"
description: "보고서 부탁을 지켜보다가 잡을 띄우고, 다 되면 상태를 적고, 지우면 함께 치우는 컨트롤러를 파이썬으로 만들어 돌린다. 그다음 진짜로 만들 때 쓰는 도구와 남이 만든 오퍼레이터를 고르는 눈을 다룬다."
date: 2026-12-24
tags: [쿠버네티스, 오퍼레이터, 컨트롤러, 조정 루프, Kubebuilder, 집계 계층]
prev: /study/kubernetes/58-crd
next: /study/kubernetes/60-service-mesh
---

# 오퍼레이터

## 면접 질문

::: details Q1. (기본) 오퍼레이터란 무엇인가? 디플로이먼트 컨트롤러와는 무엇이 다른가?
특정한 프로그램이나 업무를 돌보는 지식을 담은 컨트롤러다. 대개 CRD와 짝을 이뤄, 사람이 커스텀 리소스에 바라는 것을 적으면 오퍼레이터가 파드나 잡 같은 오브젝트를 만들어 맞춘다. 적힌 것과 지금을 견주어 맞추는 방식은 디플로이먼트 컨트롤러와 같다. 다른 것은 담긴 지식과 도는 자리다. 디플로이먼트 컨트롤러는 컨트롤러 매니저 안에 들어 있고, 오퍼레이터는 우리가 파드로 띄운다.
:::

::: details Q2. (기본) 앱을 헬름으로 깔면 되는데 오퍼레이터는 언제 필요한가?
깔고 난 뒤에도 사람의 판단이 계속 필요할 때다. 헬름은 매니페스트를 만들어 넣고 나면 손을 뗀다. 데이터베이스처럼 누가 프라이머리인지 보고 승격해야 하거나, 판을 올릴 때 순서를 지켜야 하거나, 부탁이 올 때마다 일을 만들어야 하면 지켜보는 이가 있어야 한다. 상태를 갖지 않는 앱이라면 디플로이먼트와 헬름으로 충분하고, 오퍼레이터는 돌볼 것을 하나 늘릴 뿐이다.
:::

::: details Q3. (심화) 조정 함수가 오브젝트의 이름만 받는 까닭은 무엇이고, 여러 번 불려도 괜찮게 하려면 어떻게 짜는가?
무슨 일이 있었는지가 아니라 지금 어떤 모습인지를 보고 움직이기 때문이다. 이름으로 지금의 오브젝트를 읽어 와 있어야 할 것을 셈하고, 없으면 만들고 있으면 둔다. 만들 것의 이름을 늘 같은 값에서 셈해 내면 두 번 불려도 하나만 생긴다. 상태에는 본 것만 적고 지금 시각처럼 부를 때마다 달라지는 값은 넣지 않는다. 상태가 바뀌면 그것도 소식으로 돌아와 나를 다시 부르므로, 적을 때마다 값이 다르면 끝없이 되풀이된다.
:::

::: details Q4. (심화) 남이 만든 오퍼레이터를 깔기 전에 무엇을 확인하는가?
어떤 권한을 달라고 하는지부터 본다. 클러스터 전체의 시크릿을 읽는 오퍼레이터라면 그 파드가 뚫렸을 때 모든 비밀값이 샌다. 그다음은 오브젝트나 CRD를 지웠을 때 데이터가 어떻게 되는지, 오퍼레이터가 멈춰도 앱이 도는지, 우리 클러스터의 판을 지원하는지, 최근까지 릴리스가 나왔는지를 본다. 성숙도 등급은 만든 쪽이 스스로 매긴 것이라 참고만 한다.
:::

::: details Q5. (심화) CRD 대신 API 집계 계층을 쓰는 때는 언제인가?
etcd에 저장할 값이 아니거나 정해진 읽고 쓰기만으로는 모자랄 때다. API 서버가 어떤 그룹의 요청을 내가 만든 서버로 넘겨주므로, 무엇을 답할지와 어디에 저장할지를 마음대로 정한다. metrics-server가 그 예로, 파드의 CPU 사용량을 저장하지 않고 물을 때마다 최근에 잰 값을 답한다. 대신 API 서버 노릇을 하는 프로그램과 인증서를 직접 돌봐야 해서 대부분은 CRD로 시작한다.
:::

::: info 학습 목표
- 사람이 하던 운영 일을 있어야 할 모습과 맞추는 규칙으로 바꿔 적을 수 있다.
- 커스텀 리소스를 지켜보다가 잡을 만들고 상태를 적는 컨트롤러를 클러스터에 띄울 수 있다.
- 여러 번 불려도 결과가 같은 조정 함수를 짜고, 그렇지 않은 코드에서 무엇이 되풀이되는지 진단할 수 있다.
- 남이 만든 오퍼레이터가 바라는 권한을 읽고 깔아도 되는지 판단할 수 있다.
- CRD와 집계 계층 가운데 하나를 까닭을 대며 고를 수 있다.
:::

::: tip 시작하기 전에
[58장](/study/kubernetes/58-crd)에서 완성한 `fieldreport-crd.yaml`이 들어 있는 클러스터를 이어 쓴다. 조정 루프는 [16장](/study/kubernetes/16-controllers), 파드의 계정과 토큰은 [44장](/study/kubernetes/44-service-accounts)에서 이어진다. 2절의 파이썬과 3절의 Go 코드는 실제로 돌려 본 것이다. Kubebuilder는 뼈대를 만드는 데까지만 돌려 보았고, 이미지를 구워 배포하는 명령은 공식 문서를 따랐다.
:::

58장에서 만든 양식은 잘 돌았다. 개발자들은 밭 이름과 날수만 적어 넣고 간다. 그런데 게시판에 붙은 부탁을 읽는 것은 여전히 소라다. 하루에 몇 번 `kubectl get fr`를 쳐 보고, 새 것이 있으면 잡을 만들고, 잡이 끝나면 상태를 고쳐 적는다. 소라가 쉬는 날에는 부탁 열두 개가 `PHASE`가 빈 채로 하루를 묵었다.

소라가 하는 일에는 판단이라고 할 것이 거의 없다. 그렇다면 프로그램이 대신 읽고 일하게 할 수 있다. 그 프로그램을 만들어 본다.

## 1. 운영하는 법을 코드로

만들기 전에 소라가 하던 일부터 적어 본다. 처음 적은 메모는 이랬다. 새 부탁을 보면 잡을 만든다. 잡이 끝나면 상태를 적는다. 부탁이 고쳐지면 잡을 다시 돌린다. 부탁이 지워지면 잡도 지운다.

이대로 옮기면 [16장](/study/kubernetes/16-controllers)에서 본 함정에 빠진다. 일이 벌어질 때마다 움직이는 방식이라, 프로그램이 멈춘 사이에 들어온 부탁은 영영 모르고 지나간다. 그래서 할 일의 순서 대신 있어야 할 모습으로 고쳐 적었다.

- 부탁마다 지금 적힌 내용으로 만든 잡이 하나 있다.
- 부탁의 상태에는 그 잡이 어디까지 됐는지가 적혀 있다.
- 부탁이 없으면 잡도 없다.

이제 언제 들여다보아도 할 일이 정해진다. 적힌 것을 읽고, 있어야 할 것이 있는지 보고, 없으면 만든다. 디플로이먼트 컨트롤러가 레플리카셋을 맞추던 것과 같은 조정 루프다.

![소라가 적은 FieldReport를 오퍼레이터가 지켜보며 잡을 만들고 상태를 적고, 디플로이먼트 컨트롤러도 같은 모양으로 도는 모습](/images/study-kubernetes/59-same-loop-light.png)
![소라가 적은 FieldReport를 오퍼레이터가 지켜보며 잡을 만들고 상태를 적고, 디플로이먼트 컨트롤러도 같은 모양으로 도는 모습](/images/study-kubernetes/59-same-loop-dark.png)

위아래가 같은 모양이고, 다른 것은 가운데에 담긴 지식이다. 위의 컨트롤러는 파드의 수를 맞출 줄 알고, 아래의 것은 새싹농장에서 보고서를 어떻게 만드는지 안다. [42장](/study/kubernetes/42-database-on-k8s)에서 이런 컨트롤러를 오퍼레이터라고 불렀다. CloudNativePG에는 레플리카를 골라 프라이머리로 올리는 지식이 들어 있었다. 우리 것에 담을 지식은 그보다 훨씬 작지만 움직이는 방식은 같다.

오퍼레이터를 만든다고 하면 쿠버네티스의 속을 고치는 일처럼 들린다. 실제로는 [API를 부르는 프로그램](https://kubernetes.io/docs/concepts/extend-kubernetes/operator/) 하나를 파드로 띄우는 것이다. kubectl이 하던 `get`과 `create`를 사람 대신 코드가 부를 뿐이라, HTTP 요청을 보낼 줄 아는 언어면 무엇으로든 만든다. 여기서는 farm-api처럼 파이썬으로 쓴다.

## 2. 작은 조정 루프 만들기

58장의 파일로 부탁을 하나 넣어 둔다. `days`는 7이다.

```bash
kubectl apply -f front-report.yaml
kubectl get fr,jobs
```

```text
fieldreport.saessak.example/front created

NAME                                FIELD        DAYS   PHASE   AGE
fieldreport.saessak.example/front   앞들 논         7              2s
```

부탁은 있고 잡은 없다. 이 사이를 메울 `reconcile.py`를 쓴다. 앞부분은 API 서버에 요청을 보내는 연장이다. 파드 안에 놓인 토큰과 인증서로 요청을 보내는 것은 44장에서 kubectl이 하던 일과 같다. 길지만 새로울 것이 없어 접어 두었다.

::: details reconcile.py의 앞부분: API 서버에 요청 보내기
```python
# reconcile.py
"""FieldReport를 지켜보다가 보고서를 만드는 잡을 띄우는 작은 컨트롤러."""
import json, os, signal, ssl, sys, time, urllib.error, urllib.request

SA = "/var/run/secrets/kubernetes.io/serviceaccount/"
API = f"https://{os.environ['KUBERNETES_SERVICE_HOST']}:{os.environ['KUBERNETES_SERVICE_PORT']}"
NS = open(SA + "namespace").read()
CTX = ssl.create_default_context(cafile=SA + "ca.crt")
REPORTS = f"/apis/saessak.example/v1/namespaces/{NS}/fieldreports"
JOBS = f"/apis/batch/v1/namespaces/{NS}/jobs"
signal.signal(signal.SIGTERM, lambda *_: sys.exit())    # 끄라고 하면 바로 끝낸다


def call(method, path, body=None, kind="application/json", timeout=10):
    data = json.dumps(body).encode() if body else None
    req = urllib.request.Request(API + path, data=data, method=method)
    req.add_header("Authorization", "Bearer " + open(SA + "token").read())   # 바뀌므로 매번 읽는다
    req.add_header("Content-Type", kind)
    return urllib.request.urlopen(req, context=CTX, timeout=timeout)


def get(path):
    """있으면 오브젝트를, 없으면 None을 돌려준다."""
    try:
        return json.load(call("GET", path))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise
```
:::

그다음이 소라의 지식이다. 부탁 하나를 받아 잡의 매니페스트를 만든다. 소라가 손으로 두 칸을 고쳐 넣던 그 파일이다.

```python
def job_for(report, job_name):
    """부탁 하나를 처리할 잡의 매니페스트."""
    meta = report["metadata"]
    return {
        "apiVersion": "batch/v1",
        "kind": "Job",
        "metadata": {
            "name": job_name,
            "ownerReferences": [{                       # 주인은 부탁이다
                "apiVersion": report["apiVersion"], "kind": report["kind"],
                "name": meta["name"], "uid": meta["uid"], "controller": True}],
        },
        "spec": {"backoffLimit": 2, "template": {"spec": {
            "restartPolicy": "Never",
            "containers": [{
                "name": "report",
                "image": "busybox:1.37",
                "command": ["sh", "-c", 'sleep 3; echo "$FIELD: 최근 $DAYS일의 작업 기록 ($FORMAT)"'],
                "env": [{"name": k.upper(), "value": str(v)} for k, v in report["spec"].items()],
                "resources": {"limits": {"memory": "32Mi"}},
            }],
        }}},
    }
```

진짜 보고서라면 farm-api를 불러 기록을 모으겠지만, 여기서는 3초 쉬었다가 한 줄을 찍는 것으로 대신한다. 눈여겨볼 것은 `ownerReferences`다. 잡의 주인을 부탁으로 적어 두었다. 16장에서 본 가비지 컬렉터가 주인이 없어진 것을 치우므로, 셋째 줄 "부탁이 없으면 잡도 없다"는 코드를 한 줄도 쓰지 않고 지켜진다.

이제 가운데다. 이름 하나를 받아 있어야 할 모습에 맞춘다.

```python
def reconcile(name):
    """이름 하나를 받아 있어야 할 모습에 맞춘다."""
    report = get(f"{REPORTS}/{name}")
    if report is None:
        return                                          # 지워졌으면 할 일이 없다
    generation = report["metadata"]["generation"]       # spec을 고칠 때마다 오르는 번호
    job_name = f"report-{name}-{generation}"

    job = get(f"{JOBS}/{job_name}")
    if job is None:                                     # 있어야 할 잡이 없으면 만든다
        job = json.load(call("POST", JOBS, job_for(report, job_name)))
        print(f"{name}: 잡 {job_name}을 만들었다", flush=True)

    done = [c["type"] for c in job.get("status", {}).get("conditions", []) if c["status"] == "True"]
    phase = "Done" if "Complete" in done else "Failed" if "Failed" in done else "Running"
    status = {"phase": phase, "job": job_name, "observedGeneration": generation}
    if report.get("status") != status:                  # 달라졌을 때만 적는다
        call("PATCH", f"{REPORTS}/{name}/status", {"status": status}, "application/merge-patch+json")
        print(f"{name}: {phase}", flush=True)
```

받는 것은 이름뿐이다. 새로 생겼는지, 고쳐졌는지, 잡이 지워졌는지 묻지 않고 지금 모습을 읽어 온다. 몇 번을 불러도 괜찮은 까닭은 잡의 이름에 있다. 이름을 부탁의 이름과 `generation`에서 셈해 내므로, 같은 부탁이면 늘 같은 잡을 찾는다. 이미 있으면 만들지 않는다. `spec`이 고쳐지면 번호가 올라 이름이 달라지고, 그 이름의 잡은 아직 없으니 새로 만들어진다. "부탁이 고쳐지면"이라는 조건은 코드 어디에도 없다.

아래쪽은 상태다. 만들었으니 `Running`이라고 적는 것이 아니라 잡에게 물어본 대로 적는다.

적기 전에 견주는 것도 까닭이 있다. 상태가 바뀌면 그것도 부탁이 바뀌었다는 소식이 되어 이 함수를 다시 부른다. 그래서 적을 때마다 값이 달라지면 자기가 낸 소리에 자기가 대답하며 끝없이 돈다. 지금 시각을 적을 칸을 상태에 하나 더하고 매번 적게 해 보았더니, 부탁은 하나뿐인데 5초 사이에 이 함수가 207번 불렸다.

값이 그대로라면 견주지 않고 적어도 돌지는 않는다. API 서버는 [내용이 같으면 새로 저장하지 않고](https://github.com/kubernetes/kubernetes/blob/v1.37.0/staging/src/k8s.io/apiserver/pkg/storage/etcd3/store.go#L562), 저장한 것이 없으니 소식도 나가지 않는다. 그래도 보낼 까닭이 없는 요청이라 여기서는 미리 거른다.

마지막으로 이 함수를 언제 부를지 정한다. 16장의 컨트롤러처럼 목록을 한 번 받고, 그 뒤로는 바뀐 것만 받는다.

```python
while True:
    try:
        listing = json.load(call("GET", REPORTS))
        for item in listing["items"]:                   # 먼저 지금 있는 것을 모두 맞춘다
            reconcile(item["metadata"]["name"])
        since = listing["metadata"]["resourceVersion"]
        watch = f"{REPORTS}?watch=1&resourceVersion={since}&timeoutSeconds=10"
        for line in call("GET", watch, timeout=20):     # 그 뒤로 10초 동안은 바뀐 것만
            reconcile(json.loads(line)["object"]["metadata"]["name"])
    except Exception as e:
        print("다시 시도한다:", e, flush=True)
        time.sleep(3)
```

지켜보기는 10초마다 끊고 목록부터 다시 받는다. 잡이 끝났는지는 부탁의 소식으로 알 수 없어서, 가끔 전체를 훑어야 하기 때문이다. 오류가 나면 3초 쉬고 처음부터 다시 한다.

### 클러스터에 띄우기

이 파드는 API 서버에 부탁을 읽고, 상태를 적고, 잡을 만들겠다고 할 것이다. 딱 그만큼만 허락하는 롤을 적는다.

```yaml
# report-operator.yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: report-operator
rules:
  - apiGroups: [saessak.example]
    resources: [fieldreports]
    verbs: [get, list, watch]
  - apiGroups: [saessak.example]
    resources: [fieldreports/status]     # 상태는 문이 따로다
    verbs: [patch]
  - apiGroups: [batch]
    resources: [jobs]
    verbs: [get, create]
```

부탁의 `spec`을 고치는 권한이 없는 것이 눈에 띈다. 바라는 것은 사람이 적고 컨트롤러는 상태만 적는다. 서비스 어카운트와 롤바인딩은 44장과 같고 디플로이먼트도 늘 보던 모양이라 접어 두었다. 같은 파일에 이어 적는다.

::: details report-operator.yaml의 나머지: 계정, 롤바인딩, 디플로이먼트
```yaml
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: report-operator
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: report-operator
subjects:
  - kind: ServiceAccount
    name: report-operator
roleRef:
  kind: Role
  name: report-operator
  apiGroup: rbac.authorization.k8s.io
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: report-operator
spec:
  replicas: 1
  selector:
    matchLabels: {app: report-operator}
  template:
    metadata:
      labels: {app: report-operator}
    spec:
      serviceAccountName: report-operator
      containers:
        - name: operator
          image: farm-api:2.0            # 파이썬이 들어 있어 빌려 쓴다
          command: [python, /code/reconcile.py]
          resources: {requests: {cpu: 10m, memory: 32Mi}, limits: {memory: 64Mi}}
          securityContext:               # 45장에서 본 다섯 칸
            {runAsNonRoot: true, readOnlyRootFilesystem: true, allowPrivilegeEscalation: false,
             capabilities: {drop: [ALL]}, seccompProfile: {type: RuntimeDefault}}
          volumeMounts:
            - {name: code, mountPath: /code}
      volumes:
        - name: code
          configMap: {name: report-operator-code}
```
:::

코드는 이미지로 굽지 않고 [21장](/study/kubernetes/21-configmap-secret)처럼 컨피그맵에 담아 파일로 붙인다. 고쳐 가며 배우기에는 이 편이 빠르다. 따라 하며 파일 이름을 `operator.py`로 바꾸지 않는다. 파이썬에 같은 이름의 모듈이 들어 있어 부딪힌다.

```bash
kubectl create configmap report-operator-code --from-file=reconcile.py
kubectl apply -f report-operator.yaml
kubectl wait --for=jsonpath='{.status.phase}'=Done fr/front --timeout=1m
kubectl get fr,jobs
kubectl logs job/report-front-1
kubectl logs deployment/report-operator
```

```text
configmap/report-operator-code created

role.rbac.authorization.k8s.io/report-operator created
serviceaccount/report-operator created
rolebinding.rbac.authorization.k8s.io/report-operator created
deployment.apps/report-operator created

fieldreport.saessak.example/front condition met

NAME                                FIELD        DAYS   PHASE   AGE
fieldreport.saessak.example/front   앞들 논         7      Done    13s

NAME                       STATUS     COMPLETIONS   DURATION   AGE
job.batch/report-front-1   Complete   1/1           6s         10s

앞들 논: 최근 7일의 작업 기록 (text)

front: 잡 report-front-1을 만들었다
front: Running
front: Done
```

컨트롤러를 띄우기 전에 넣어 둔 부탁인데도 처리했다. 처음에 목록부터 받은 덕분이다. 소라가 손댄 것은 하나도 없는데 잡이 생기고 `PHASE`가 `Done`이 됐다.

### 고치고, 지우고, 멈춰 보기

정말 맞추고 있는지 흔들어 본다. 먼저 `front-report.yaml`의 `days`를 3으로 고쳐 넣고, 새 잡이 끝나면 그 잡을 지운다.

```bash
kubectl apply -f front-report.yaml
kubectl wait --for=condition=Complete job/report-front-2 --timeout=1m
kubectl logs job/report-front-2
kubectl delete job report-front-2
sleep 12
kubectl get jobs
```

```text
fieldreport.saessak.example/front configured

job.batch/report-front-2 condition met

앞들 논: 최근 3일의 작업 기록 (text)

job.batch "report-front-2" deleted from farm namespace

NAME             STATUS     COMPLETIONS   DURATION   AGE
report-front-1   Complete   1/1           6s         30s
report-front-2   Complete   1/1           6s         10s
```

고치자 `report-front-2`가 생겼고, 지웠더니 같은 이름으로 다시 생겼다. 나이가 10초이니 지운 지 2초 만이다. 레플리카셋을 지우면 디플로이먼트가 되살리던 것과 똑같다. 이번에는 컨트롤러를 잠깐 멈추고, 그사이에 뒷들 밭의 부탁을 넣는다. 58장의 `back-report.yaml`에서 `v2`를 `v1`로, `period: 2w`를 `days: 14`로 고쳐 쓴다.

```bash
kubectl scale deployment report-operator --replicas=0
kubectl wait --for=delete pod -l app=report-operator --timeout=1m
kubectl apply -f back-report.yaml
sleep 5
kubectl get fr back
kubectl scale deployment report-operator --replicas=1
kubectl wait --for=jsonpath='{.status.phase}'=Done fr/back --timeout=1m
kubectl delete fr front
sleep 5
kubectl get jobs
```

```text
deployment.apps/report-operator scaled

pod/report-operator-6b59ffcdb5-4wpcm condition met

fieldreport.saessak.example/back created

NAME   FIELD        DAYS   PHASE   AGE
back   뒷들 밭         14             5s

deployment.apps/report-operator scaled

fieldreport.saessak.example/back condition met

fieldreport.saessak.example "front" deleted from farm namespace

NAME            STATUS     COMPLETIONS   DURATION   AGE
report-back-1   Complete   1/1           6s         15s
```

멈춘 동안에는 부탁이 빈 채로 기다리다가, 다시 띄우자 밀린 것을 처리했다. 끝으로 `front`를 지우니 그 부탁으로 만든 잡 둘도 함께 사라졌다. 네 가지를 해 보았는데 `reconcile`에는 네 가지 경우가 적혀 있지 않다.

![이름을 받아 부탁이 있는지, 잡이 있는지, 상태가 달라졌는지를 차례로 묻고 맞추는 reconcile의 흐름](/images/study-kubernetes/59-reconcile-light.png)
![이름을 받아 부탁이 있는지, 잡이 있는지, 상태가 달라졌는지를 차례로 묻고 맞추는 reconcile의 흐름](/images/study-kubernetes/59-reconcile-dark.png)

어떤 일을 겪고 들어왔든 같은 세 물음을 지난다. 할 일이 없으면 아무것도 하지 않고 나온다. 새 경우가 떠올랐을 때 갈래를 하나 더 만들고 싶어지면, 먼저 있어야 할 모습을 잘못 적은 것이 아닌지 본다.

::: warning 권한이 모자라면 조용히 멈춘다
롤에서 `jobs`의 `create`를 빼고 부탁을 넣어 보았다. `kubectl apply`도 `created`라고 하고 파드도 `Running`인데 `PHASE`만 빈 채로 남는다. 까닭은 오퍼레이터의 로그에만 있다.

```text
다시 시도한다: HTTP Error 403: Forbidden
다시 시도한다: HTTP Error 403: Forbidden
```

롤을 되돌리면 손대지 않아도 따라잡는다. 커스텀 리소스를 만들었는데 아무 일도 없다면, 그 오브젝트의 `status`와 이벤트를 보고 그다음 오퍼레이터의 로그를 본다.
:::

## 3. 제대로 만들 때

아흔 줄로 소라의 일을 덜었다. 그래도 새싹농장의 부탁을 모두 맡기기에는 모자란 데가 있다.

- 잡이 끝난 것을 늦게 안다. 잡을 지켜보지 않으니 다음에 목록을 받을 때까지 10초쯤 `Running`으로 남는다.
- 부탁 하나가 말썽을 부리면 뒤에 선 부탁까지 막힌다. 오류가 나면 목록의 처음부터 다시 하는데, 또 그 부탁에서 넘어진다.
- 부탁이 수백 개가 되면 10초마다 수백 번씩 API 서버에 묻는다.
- 한 대가 멈추면 다시 뜰 때까지 아무도 없다. 그렇다고 두 대를 띄우면 둘이 같은 일을 하려 든다.

둘째 것은 이름이 예순 글자인 부탁 하나로 벌어졌다. 잡의 이름이 너무 길어 거절당했고, 그 뒤에 넣은 멀쩡한 부탁까지 `PHASE`가 빈 채로 멈췄다. 긴 부탁을 지우자 곧 풀렸다. 넷째 것도 해 보았다. 복제본을 둘로 늘리고 부탁 셋을 한꺼번에 넣자 한쪽의 로그에 `HTTP Error 409: Conflict`가 찍혔다. 같은 이름의 잡을 둘이 만들려다 하나가 거절당한 것이다. 이름을 셈해서 지은 덕에 잡은 셋만 생겼다. 이름을 무작위로 지었다면 보고서가 두 장씩 나왔을 것이다.

넷 다 16장에서 이미 답을 보았다. 사본을 두고, 소식이 오면 이름만 작업 줄에 세우고, 실패한 것은 그것만 쉬었다가 다시 세우고, 여러 대 가운데 한 대만 일하게 하는 것이다. 이것을 매번 새로 짤 까닭은 없다. 쿠버네티스의 컨트롤러들이 쓰는 부품을 묶어 둔 Go 라이브러리가 [controller-runtime](https://pkg.go.dev/sigs.k8s.io/controller-runtime)이다. 우리가 쓸 것은 조정 함수 하나와, 무엇을 지켜볼지 적은 몇 줄로 줄어든다.

```go
func (r *FieldReportReconciler) Reconcile(ctx context.Context, req ctrl.Request) (ctrl.Result, error) {
	var report reportv1.FieldReport
	if err := r.Get(ctx, req.NamespacedName, &report); err != nil {
		return ctrl.Result{}, client.IgnoreNotFound(err) // 지워졌으면 할 일이 없다
	}

	job := jobFor(&report)
	err := r.Get(ctx, client.ObjectKeyFromObject(job), job)
	if apierrors.IsNotFound(err) { // 있어야 할 잡이 없으면 만든다
		if err := ctrl.SetControllerReference(&report, job, r.Scheme); err != nil {
			return ctrl.Result{}, err
		}
		err = r.Create(ctx, job)
	}
	if err != nil {
		return ctrl.Result{}, err // 오류를 돌려주면 이것만 쉬었다가 다시 부른다
	}

	report.Status = statusOf(&report, job)
	return ctrl.Result{}, r.Status().Update(ctx, &report)
}

func (r *FieldReportReconciler) SetupWithManager(mgr ctrl.Manager) error {
	return ctrl.NewControllerManagedBy(mgr).
		For(&reportv1.FieldReport{}). // 부탁이 바뀌면 부른다
		Owns(&batchv1.Job{}).         // 내가 만든 잡이 바뀌어도 부른다
		Complete(r)
}
```

Go를 몰라도 파이썬의 `reconcile`과 나란히 놓으면 읽힌다. 이름을 받아 부탁을 읽고, 잡이 없으면 만들고, 본 것을 상태에 적는다. `jobFor`와 `statusOf`는 앞에서 쓴 것을 Go로 옮긴 함수라 뺐다. 목록을 받고 지켜보고 다시 시도하던 반복문은 통째로 사라졌다. 라이브러리가 맡는다.

다른 줄이 하나 눈에 띈다. 파이썬은 상태를 견주고 적었는데 여기서는 매번 `Update`를 부른다. 2절에서 본 대로 값이 그대로면 소식이 나가지 않으므로 이대로도 끝없이 돌지는 않는다. `statusOf`에 지금 시각 같은 것을 넣는 날에는 여기서도 견주어야 한다.

나아진 것은 아래쪽의 `Owns`다. 내가 주인인 잡이 바뀌면 그 주인의 이름을 줄에 세우라는 뜻이다. 이 코드를 돌려 놓고 잡을 지워 보니 10초를 기다릴 것 없이 3초 뒤에는 벌써 새 잡이 돌고 있었다. 한 대만 일하게 하는 것도 옵션 하나다. 켜 두면 16장에서 본 `Lease`가 이 네임스페이스에도 생기고, `HOLDER`를 쥔 쪽만 일한다.

### 뼈대는 도구가 만든다

프로젝트의 뼈대는 [Kubebuilder](https://book.kubebuilder.io/)가 만들어 준다.

```bash
kubebuilder init --domain example --repo saessak.example/report-operator
kubebuilder create api --group saessak --version v1 --kind FieldReport
```

폴더와 `Makefile`과 빈 `Reconcile`이 생긴다. 그룹은 `--group`과 `--domain`을 이은 `saessak.example`이 된다. 58장에서 손으로 적은 CRD도 여기서는 직접 쓰지 않는다. Go 구조체에 주석으로 규칙을 달아 두면 `make manifests`가 CRD와 롤을 적어 준다.

```go
type FieldReportSpec struct {
	Field string `json:"field"`

	// +kubebuilder:validation:Minimum=1
	// +kubebuilder:validation:Maximum=31
	// +kubebuilder:default=7
	Days int32 `json:"days,omitempty"`
}
```

이 구조체를 넣고 돌려 보니 `maximum: 31`과 `default: 7`이 든, 58장의 것과 같은 스키마가 나왔다. 코드와 양식이 한곳에 있으니 둘이 어긋날 일이 없다. 규칙은 그 칸의 바로 위에 적어야 듣는다. 그다음은 `make install`로 CRD를 넣고 `make run`으로 내 노트북에서 돌려 보며 고친다. 다 되면 이미지를 구워 올리고(`make docker-build docker-push IMG=…`) 배포한다(`make deploy IMG=…`). `deploy`가 이미지까지 구워 주지는 않는다.

Go가 부담스러우면 다른 언어의 도구도 있다. 스프링을 쓰던 팀이라면 [Java Operator SDK](https://javaoperatorsdk.io/), 파이썬이라면 [kopf](https://github.com/nolar/kopf)가 같은 일을 한다. 어느 것을 쓰든 짜야 할 것은 조정 함수 하나이고, 여러 번 불려도 같은 결과가 나와야 한다는 것도 같다.

### 클러스터 밖의 것을 치우려면

우리 보고서는 로그로만 남았다. 만약 파일로 만들어 클라우드 저장소에 올렸다면 부탁을 지웠을 때 그 파일은 남는다. 가비지 컬렉터는 클러스터 안의 오브젝트만 치우기 때문이다. 이럴 때 14장에서 본 [finalizer](https://kubernetes.io/docs/concepts/overview/working-with-objects/finalizers/)를 쓴다. 오퍼레이터가 부탁에 표시를 달아 두면, 지우라는 말이 와도 표시가 떨어질 때까지 부탁은 사라지지 않는다. 그사이에 오퍼레이터가 파일을 지우고 표시를 뗀다.

대신 순서가 생긴다. 오퍼레이터를 먼저 지우면 표시를 떼어 줄 이가 없어 부탁이 `Terminating`에 영영 머문다. 치울 때는 커스텀 리소스를 먼저 지우고, 다 사라진 것을 본 다음 오퍼레이터를, 맨 끝에 CRD를 지운다. [37장](/study/kubernetes/37-gateway-api)에서 라우트, 컨트롤러, CRD의 차례로 치운 까닭도 같다.

## 4. 남이 만든 것 고르기

대개는 만들기보다 고르게 된다. 인증서, 데이터베이스, 메시지 큐처럼 누구나 겪는 일에는 이미 오퍼레이터가 있고 [OperatorHub](https://operatorhub.io/)에 모여 있다. 카프카의 Strimzi와 42장의 CloudNativePG가 그런 것이다. 둘 다 스테이트풀셋에 맡기지 않고 파드와 디스크를 직접 다룰 만큼 깊은 지식을 담고 있다.

얼마나 깊은지를 가늠하는 [다섯 단계](https://sdk.operatorframework.io/docs/overview/operator-capabilities/)가 있다.

1. 깔고 설정한다.
2. 돌보는 앱과 자기 자신의 판을 올린다.
3. 백업하고, 되살리고, 망가지면 넘겨받게 한다.
4. 지표와 알림을 내준다.
5. 스스로 늘리고 줄이고, 탈을 알아채 고친다.

1단계라면 헬름 차트와 크게 다르지 않다. 새벽에 일어날 일을 덜어 주는 것은 3단계부터다. 다만 OperatorHub의 등급은 만든 쪽이 [스스로 적어 내는](https://k8s-operatorhub.github.io/community-operators/packaging-required-fields/) 것이니, 정말 그런지는 42장에서 한 것처럼 프라이머리를 지워 보고 되살려 보며 확인한다.

### 무엇을 달라고 하는가

깊이보다 먼저 볼 것이 권한이다. 42장에서 넣은 파일을 열어 `cnpg-manager`라는 클러스터롤을 찾으면 첫머리가 이렇다.

```yaml
kind: ClusterRole
metadata:
  name: cnpg-manager
rules:
- apiGroups:
  - ""
  resources:
  - configmaps
  - secrets
  - services
  verbs:
  - create
  - delete
  - get
  - list
  …
```

뒤에는 파드에 들어가 명령을 돌리는 `pods/exec`와, 롤과 롤바인딩을 만드는 권한도 이어진다. 그리고 이 롤은 클러스터롤바인딩으로 묶여 있다. 43장의 표로 읽으면 모든 네임스페이스의 시크릿을 읽고 고칠 수 있다는 뜻이다. 욕심을 부린 것은 아니다. 데이터베이스마다 비밀번호를 지어 시크릿에 넣고, 어느 네임스페이스에 `Cluster`가 생겨도 돌봐야 하니 필요하다. 하지만 이 파드의 토큰이 새면 새싹농장의 비밀값이 모두 샌다. 오퍼레이터를 까는 것은 비밀값을 모두 맡길 직원을 한 명 들이는 일에 가깝다.

그래서 [지켜볼 네임스페이스를 좁힐 수 있는지](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/operator_conf.md) 보고, 좁힐 수 있으면 롤바인딩으로 바꿔 묶는다. 오퍼레이터의 네임스페이스에는 아무나 파드를 띄우지 못하게 한다. 파드를 만들 수 있으면 그 계정을 빌려 쓸 수 있다는 것은 [43장](/study/kubernetes/43-auth-rbac)에서 보았다. 권한 말고도 깔기 전에 답을 찾아 둘 물음이 넷 있다.

- 커스텀 리소스를 지우면 데이터가 어떻게 되는가. `Cluster`를 지우자 디스크까지 사라졌다. CRD를 지우면 그 일이 모든 네임스페이스에서 한꺼번에 벌어진다.
- 오퍼레이터가 멈추면 어떻게 되는가. 대개 돌던 앱은 그대로 돌고, 돌봐 주는 이만 없어진다. 2절에서 컨트롤러를 멈췄을 때와 같다.
- 우리 클러스터의 판을 지원하는가. 클러스터를 올리기 전에 오퍼레이터의 지원표를 먼저 본다.
- 요즘도 릴리스가 나오는가. 돌보는 이가 없는 오퍼레이터는 클러스터의 판을 붙잡는 짐이 된다.

## 5. API를 넓히는 다른 길: 집계 계층

클러스터에 새 종류를 더하는 길은 CRD만이 아니다. [25장](/study/kubernetes/25-requests-limits)에서 깐 metrics-server를 떠올려 보자. `kubectl top`이 묻는 것은 `metrics.k8s.io`라는 그룹인데, `kubectl get crd`를 쳐도 그런 CRD는 없다. 그룹마다 누가 답하는지를 적은 목록에 답이 있다.

```bash
kubectl get apiservices
```

```text
NAME                              SERVICE                      AVAILABLE   AGE
…
v1.apps                           Local                        True        4d12h
v1.saessak.example                Local                        True        3m7s
…
v1beta1.metrics.k8s.io            kube-system/metrics-server   True        4d11h
```

디플로이먼트가 든 `apps`도, 우리가 더한 `saessak.example`도 `Local`이다. API 서버가 스스로 답한다는 뜻이다. `metrics.k8s.io` 한 줄에만 서비스의 이름이 적혀 있다. 이 그룹으로 온 요청은 API 서버가 그 서비스로 넘기고, 돌아온 답을 그대로 전해 준다. 이렇게 다른 서버를 API 서버 뒤에 이어 붙이는 자리를 **집계 계층**(aggregation layer)이라고 한다.

![apps와 saessak.example의 요청은 API 서버가 etcd에서 답하고, metrics.k8s.io의 요청은 metrics-server로 넘어가는 모습](/images/study-kubernetes/59-aggregation-light.png)
![apps와 saessak.example의 요청은 API 서버가 etcd에서 답하고, metrics.k8s.io의 요청은 metrics-server로 넘어가는 모습](/images/study-kubernetes/59-aggregation-dark.png)

그림의 오른쪽 아래에는 etcd로 가는 화살표가 없다. metrics-server는 파드가 CPU를 얼마나 쓰는지 15초마다 노드의 kubelet에게 다시 묻는다. 그런 값을 etcd에 적어 대면 정작 중요한 것을 적을 틈이 없으므로, 받은 값을 [메모리에만 두고](https://github.com/kubernetes-sigs/metrics-server) 물을 때 답한다. CRD로는 할 수 없는 일이다.

| 견줄 것 | CRD | 집계 계층 |
|---|---|---|
| 만들 것 | 매니페스트 하나 | API 서버 노릇을 할 프로그램 |
| 값이 있는 곳 | etcd | 마음대로 |
| 할 수 있는 일 | 읽고 쓰고 지켜보기 | 마음대로 |
| 돌볼 것 | 판 | 서버와 인증서 |

보고서처럼 바라는 것을 적어 두는 종류라면 왼쪽이면 된다. 오른쪽은 저장할 것이 아니거나 읽고 쓰기로 나타낼 수 없는 일일 때 꺼낸다. 직접 만들 일은 드물지만, 깔아 둔 것이 있다면 `AVAILABLE`이 `False`가 되지 않는지는 봐야 한다. 뒤에 선 서버가 죽으면 그 그룹만 답하지 못하는데, 남은 것을 모두 훑어야 하는 네임스페이스 지우기까지 [덩달아 멈춘다](https://github.com/kubernetes/kubernetes/blob/v1.37.0/pkg/controller/namespace/deletion/status_condition_utils.go).

연습이 끝났으면 부탁을 먼저 지우고, 오퍼레이터와 CRD를 차례로 치운다.

```bash
kubectl delete fr --all
kubectl delete -f report-operator.yaml
kubectl delete configmap report-operator-code
kubectl delete -f fieldreport-crd.yaml
```

::: tip 핵심 정리
- 오퍼레이터는 운영하는 지식을 담은 컨트롤러다. CRD로 부탁을 받고, 조정 루프로 있어야 할 것을 맞추고, 본 것을 `status`에 적는다.
- API를 부르는 프로그램 하나를 파드로 띄운 것이다. 언어는 가리지 않는다.
- 할 일의 순서가 아니라 있어야 할 모습을 적는다. 만들 것의 이름을 셈해서 짓고, 상태에 부를 때마다 달라지는 값을 넣지 않으면 몇 번을 불러도 결과가 같다.
- 딸린 것에 `ownerReferences`를 달면 치우는 일은 가비지 컬렉터가 한다. 클러스터 밖의 것은 finalizer로 치운다.
- 진짜로 만들 때는 controller-runtime과 Kubebuilder를 쓴다. 사본, 작업 줄, 다시 시도, 한 대만 일하기를 라이브러리가 맡는다.
- 남의 오퍼레이터를 깔기 전에 어떤 권한을 달라고 하는지, 지웠을 때 데이터가 어떻게 되는지부터 본다.
:::

## 문제로 확인하기

::: quiz 확인
끝난 잡이 쌓이는 것이 싫었던 개발자가 `job_for`의 잡 `spec`에 `"ttlSecondsAfterFinished": 5`를 더했다. 부탁은 `back` 하나뿐이고 아무도 고치지 않았는데 로그가 이렇게 이어진다. 까닭은 무엇인가?

```text
back: 잡 report-back-1을 만들었다
back: Running
back: Done
back: 잡 report-back-1을 만들었다
back: Running
back: Done
```

1. 상태를 적을 때마다 `generation`이 올라 새 부탁으로 친다
2. 컨트롤러의 파드가 되풀이해 죽고 다시 뜬다
3. 저절로 지워진 잡을 보고, 있어야 할 것이 없다며 다시 만든다
4. 잡이 실패해 `backoffLimit`만큼 다시 돌린다

답: 3

`reconcile`이 지키는 모습은 부탁마다 잡이 하나 있는 것이다. 끝난 잡이 5초 뒤에 지워지면 그 모습이 깨지므로 다음번에 또 만든다. 같은 보고서가 밤새 나온다. 지우기로 했다면 있어야 할 모습도 고쳐야 한다. 상태가 이미 `Done`이고 `observedGeneration`이 지금의 `generation`과 같으면 만들지 않고 나오게 한다.

상태를 적는 것으로는 `generation`이 오르지 않는다. 올랐다면 잡의 이름 끝이 `-2`가 됐을 것이다.
:::

::: quiz 확인
새 오퍼레이터를 띄우고 커스텀 리소스를 하나 만들었다. 바라던 잡은 떠서 잘 끝났는데, `kubectl get`에 나오는 `PHASE`가 계속 비어 있다. 오퍼레이터의 로그에는 `HTTP Error 403: Forbidden`이 되풀이된다. 롤에 무엇을 더해야 하는가?

1. `jobs`의 `create`
2. 커스텀 리소스의 `list`와 `watch`
3. `pods/log`의 `get`
4. 커스텀 리소스의 `/status`에 쓰는 권한

답: 4

잡이 떴으니 부탁을 읽는 것과 잡을 만드는 것은 된다. 막힌 곳은 그다음, 상태를 적는 자리다. `status`는 문이 따로라서 `fieldreports/status`처럼 적은 규칙이 있어야 한다. 규칙을 더하면 다시 시도하던 오퍼레이터가 곧 `Done`을 적는다.

`create`가 없었다면 잡부터 생기지 않았을 것이고, `list`가 없었다면 부탁이 있는 줄도 몰랐을 것이다.
:::

::: quiz 확인
어떤 오퍼레이터는 커스텀 리소스마다 finalizer를 달아 두고, 지워질 때 클라우드의 저장소를 비운다. 이제 쓰지 않기로 하고 오퍼레이터의 디플로이먼트부터 지운 다음 커스텀 리소스를 지웠더니 `Terminating`에서 넘어가지 않는다. 가장 먼저 해 볼 일은 무엇인가?

1. 오퍼레이터를 다시 띄워 마무리하게 한다
2. `kubectl delete`에 `--force`를 붙여 다시 친다
3. CRD를 지워 그 종류를 통째로 없앤다
4. API 서버를 다시 띄운다

답: 1

지우라는 말은 이미 전해졌고, 저장소를 비우고 표시를 떼어 줄 이를 기다리는 중이다. 오퍼레이터가 다시 뜨면 목록에서 이것을 발견하고 남은 일을 끝낸다. 다시 띄울 수 없을 때만 저장소를 손으로 비우고 finalizer를 직접 뗀다.

CRD를 지워도 남은 오브젝트의 finalizer를 기다리느라 CRD까지 함께 멈춘다. `--force`는 표시를 떼어 주지 않는다.
:::

## 다음 챕터

[서비스 메시](/study/kubernetes/60-service-mesh)에서는 앱이 서른 개로 늘었을 때를 본다. 시간 제한과 다시 시도와 암호화를 앱마다 넣는 대신, 앱 옆이나 노드에 둔 프록시에 맡긴다.
