---
title: "파드의 신원: 서비스 어카운트"
description: "파드가 API 서버에 말을 걸 때 누구로 보이는지, 그 토큰이 어디서 와서 언제 못 쓰게 되는지 열어 보며 확인한다. 필요 없는 파드에서는 끄고, 클라우드의 권한은 열쇠 파일 없이 받는다."
date: 2026-12-24
tags: [쿠버네티스, 서비스 어카운트, 토큰, RBAC, OIDC, Pod Identity]
prev: /study/kubernetes/43-auth-rbac
next: /study/kubernetes/45-pod-security
---

# 파드의 신원: 서비스 어카운트

## 면접 질문

::: details Q1. (기본) 서비스 어카운트는 무엇이고, 사람의 계정과 무엇이 다른가?
파드가 API 서버에 자기를 밝힐 때 쓰는 계정이다. 사람은 클러스터에 적혀 있지 않고 바깥의 인증서나 로그인 서버가 신원을 정한다. 서비스 어카운트는 네임스페이스에 든 오브젝트라서 `kubectl`로 만들고 지울 수 있다. 권한을 주는 방법은 사람과 같아 롤바인딩으로 묶는다. 파드에 계정을 적지 않으면 그 네임스페이스의 `default`가 붙는다.
:::

::: details Q2. (기본) 파드 안의 토큰은 어디서 오고, 언제 못 쓰게 되는가?
kubelet이 파드를 띄울 때 API 서버에서 받아 파일로 놓고, 한 시간쯤마다 새것으로 바꾼다. 토큰에는 계정의 이름과 함께 어느 파드의 것인지가 적혀 있다. 저절로 들어온 토큰에 적힌 만료는 1년 뒤지만, API 서버는 그 파드가 아직 있는지도 확인하므로 파드를 지우면 10초쯤 뒤부터 거절된다. 그래서 토큰이 샜을 때 할 일은 만료를 기다리는 것이 아니라 파드를 지우는 것이다.
:::

::: details Q3. (기본) `automountServiceAccountToken: false`는 언제, 왜 적는가?
API 서버를 부르지 않는 파드에 적는다. 적지 않으면 쓰지도 않을 토큰이 파드마다 들어가, 앱에 구멍이 났을 때 들어온 사람이 그 토큰으로 API 서버에 말을 걸 수 있다. 지금은 `default`에 권한이 없더라도 누가 나중에 롤을 묶으면 모든 파드가 한꺼번에 힘을 얻는다. 서비스 어카운트에 적으면 그 계정을 쓰는 파드 모두에 듣고, 파드에도 적혀 있으면 파드 쪽이 이긴다.
:::

::: details Q4. (심화) 파드에서 S3를 써야 한다. 액세스 키를 시크릿에 넣지 않으려면 어떻게 하는가?
파드의 토큰을 클라우드의 짧은 자격 증명과 바꾼다. 클러스터가 서명한 토큰에는 어느 네임스페이스의 어느 계정인지가 적혀 있다. 클라우드는 클러스터가 내놓은 공개 키로 서명을 확인하고, 그 계정에 이어 둔 역할의 자격 증명을 내준다. EKS에는 이 방식을 그대로 쓰는 IRSA와, 노드의 에이전트가 대신 바꿔다 주는 Pod Identity가 있고 AWS는 뒤의 것을 권한다. 한참 뒤에도 통하는 열쇠가 어디에도 남지 않는다.
:::

::: info 학습 목표
- 파드에 서비스 어카운트와 롤을 주어 필요한 API만 부르게 할 수 있다.
- 파드에 든 토큰을 열어 누구의 것이고 무엇에 묶여 있는지 읽을 수 있다.
- 토큰이 샜을 때 무엇을 해야 못 쓰게 되는지 설명할 수 있다.
- API 서버를 부르지 않는 파드에서 토큰을 빼고, 잘못 뺐을 때의 오류를 진단할 수 있다.
- 클라우드의 권한을 열쇠 파일 없이 받는 원리를 설명할 수 있다.
:::

::: tip 시작하기 전에
[43장](/study/kubernetes/43-auth-rbac)의 롤과 롤바인딩, [24장](/study/kubernetes/24-job-cronjob)에서 만든 크론잡 `field-stats`를 쓴다. 4절에 나오는 AWS의 설정은 직접 돌린 것이 아니라 공식 문서의 모양을 따른 예시다.
:::

소라는 아침마다 `kubectl get jobs`를 친다. 새벽 세 시에 도는 `field-stats`가 제대로 끝났는지 보려는 것이다. 날마다 같은 시각에 같은 명령을 치는 일이라면 사람이 할 까닭이 없다. 이 명령을 대신 치고 결과를 남기는 배치를 하나 두면 된다.

그런데 43장에서 보았듯이 API 서버는 신분증부터 본다. 소라의 파일에는 인증서가 들어 있고, 개발자는 로그인 서버에서 토큰을 받는다. 배치는 로그인 화면 앞에 앉을 수 없다. 파드는 무엇을 내밀고 들어가야 할까.

## 1. 파드도 API를 부른다

볼 잡이 하나는 있어야 하니 밤까지 기다리지 않고 `field-stats`를 지금 한 번 돌려 둔다. 그리고 아무 준비 없이 배치부터 띄워 본다. kubectl만 든 공식 이미지에 `get jobs`를 시키는 잡이다.

```yaml
# job-report.yaml
apiVersion: batch/v1
kind: Job
metadata:
  name: job-report
spec:
  backoffLimit: 0                 # 실패해도 다시 하지 않는다
  template:
    spec:
      restartPolicy: Never
      containers:
        - name: report
          image: registry.k8s.io/kubectl:v1.37.0
          args: [get, jobs]
```

권한을 준 적이 없으니 막힐 것이다. 실패할 때까지 기다렸다가 로그를 본다.

```bash
kubectl create job stats-today --from=cronjob/field-stats
kubectl apply -f job-report.yaml
kubectl wait --for=condition=Failed job/job-report --timeout=2m
kubectl logs job/job-report
```

```text
job.batch/stats-today created

job.batch/job-report created

job.batch/job-report condition met

Error from server (Forbidden): jobs.batch is forbidden: User "system:serviceaccount:farm:default" cannot list resource "jobs" in API group "batch" in the namespace "farm"
```

막힌 것은 짐작대로인데 이름이 눈에 띈다. 43장에서 신분증 없이 보낸 요청은 `system:anonymous`였다. 이번에는 `system:serviceaccount:farm:default`다. 이 파드에 이름을 지어 준 사람은 없다.

`farm` 네임스페이스에 든 `default`라는 **서비스 어카운트**(ServiceAccount)를 가리키는 이름이다. 서비스 어카운트는 사람이 아니라 파드에게 주는 계정이고, 서비스 계정이라고 옮긴 글도 많다. 사람은 명단이 없지만 이 계정은 오브젝트로 적혀 있어서 목록을 볼 수 있다.

```bash
kubectl get serviceaccounts
```

```text
NAME      AGE
default   …
```

네임스페이스를 만들면 `default`가 저절로 생기고, 파드에 계정을 적지 않으면 [이것이 붙는다](https://kubernetes.io/docs/concepts/security/service-accounts/#default-service-accounts). 그러면 `default`에 잡을 볼 권한을 묶으면 될까. 되기는 한다. 하지만 `farm`에 뜬 파드는 거의 다 계정을 적지 않은 것들이라, 배치 하나에 주려던 권한을 farm-api도 farm-web도 함께 갖게 된다. 권한이 필요한 앱에는 계정을 따로 만들어 준다. `job-report.yaml`의 맨 위에 다음을 더한다.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: job-report
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: job-reader
rules:
  - apiGroups: [batch]
    resources: [jobs]
    verbs: [get, list]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: job-report
subjects:
  - kind: ServiceAccount          # 그룹 대신 서비스 어카운트에
    name: job-report
roleRef:
  kind: Role
  name: job-reader
  apiGroup: rbac.authorization.k8s.io
---
```

43장의 `farm-developers.yaml`과 같은 모양이고, 받는 쪽만 그룹에서 서비스 어카운트로 바뀌었다. 다른 네임스페이스의 계정에 줄 때는 `name` 아래에 `namespace`도 적는다. 이제 잡이 이 계정을 쓰게 할 차례다. `restartPolicy` 바로 위에 `serviceAccountName: job-report`를 한 줄 적는다. 이미 만든 잡의 틀은 고칠 수 없으므로 앞의 것을 지우고 넣는다.

```bash
kubectl delete job job-report
kubectl apply -f job-report.yaml
kubectl wait --for=condition=Complete job/job-report --timeout=2m
kubectl logs job/job-report
```

```text
job.batch "job-report" deleted from farm namespace

serviceaccount/job-report created
role.rbac.authorization.k8s.io/job-reader created
rolebinding.rbac.authorization.k8s.io/job-report created
job.batch/job-report created

job.batch/job-report condition met

NAME          STATUS     COMPLETIONS   DURATION   AGE
job-report    Running    0/1           7s         7s
stats-today   Complete   1/1           6s         10s
```

방금 돌린 통계가 6초 만에 끝났다고 나온다. 위의 `job-report`는 지금 목록을 뽑고 있는 자기 자신이다. 이 잡의 틀을 크론잡에 넣으면 아침마다 같은 목록이 로그로 남는다.

파드를 띄우지 않고 권한만 확인할 때는 `auth can-i`에 저 긴 이름을 적는다.

```bash
kubectl auth can-i list jobs --as=system:serviceaccount:farm:job-report
kubectl auth can-i delete jobs --as=system:serviceaccount:farm:job-report
```

```text
yes

no
```

::: warning 거절이 아니라 시간 초과가 난다면
[38장](/study/kubernetes/38-network-policy)의 네트워크 폴리시로 나가는 길을 모두 막아 두었다면 API 서버로 가는 길도 함께 막힌다. 이때는 `Forbidden` 대신 `dial tcp 10.96.0.1:443: i/o timeout`이 나오고, 고칠 것도 롤이 아니라 폴리시다. 열어 줄 곳은 서비스의 주소가 아니라 `kubectl get endpointslices -n default`에 나오는 API 서버의 주소와 6443번 포트다.
:::

## 2. 토큰은 어디서 오나

`job-report.yaml`에는 계정의 이름만 적었다. 비밀번호도 인증서도 넣지 않았는데 API 서버는 이 파드를 알아보았다. 무엇을 내밀었는지 보려면 파드 안을 들여다보면 된다. 배치의 파드는 이미 끝났으니 늘 떠 있는 farm-api에 들어가 본다.

```bash
kubectl exec deployment/farm-api -- ls /var/run/secrets/kubernetes.io/serviceaccount
```

```text
ca.crt
namespace
token
```

넣은 적 없는 파일이 셋 있다. `token`이 신분증이고, `ca.crt`는 상대가 진짜 API 서버인지 확인할 때 쓰는 인증서, `namespace`는 이 파드가 든 네임스페이스의 이름이다. 파드 안에서 도는 kubectl은 이 폴더를 스스로 찾아 쓰므로 따로 설정할 것이 없었다.

토큰은 점 두 개로 나뉜 긴 글자다. 가운데 토막을 풀면 적힌 내용이 [그대로 보인다](/study/oauth/12-jwt). farm-api의 이미지에는 파이썬이 들어 있으니 그것으로 푼다.

```bash
kubectl exec deployment/farm-api -- python -c '
import base64, json
token = open("/var/run/secrets/kubernetes.io/serviceaccount/token").read()
body = token.split(".")[1]
print(json.dumps(json.loads(base64.urlsafe_b64decode(body + "==")), indent=2))'
```

```text
{
  "aud": [
    "https://kubernetes.default.svc.cluster.local"
  ],
  "exp": 1829651612,
  "iat": 1798115612,
  …
  "kubernetes.io": {
    "namespace": "farm",
    …
    "pod": {
      "name": "farm-api-74c6465d6d-d925t",
      …
    },
    "serviceaccount": {
      "name": "default",
      …
    },
    "warnafter": 1798119219
  },
  …
  "sub": "system:serviceaccount:farm:default"
}
```

맨 아래의 `sub`가 거절 메시지에서 본 그 이름이다. `aud`는 이 토큰을 받아 줄 곳이고, 여기에는 클러스터의 API 서버가 적혀 있다. 눈여겨볼 것은 가운데의 `pod`다. 계정은 여럿이 함께 써도 토큰은 파드마다 따로 나온다. 누가 언제 넣어 주었는지 순서대로 보자.

![kubelet이 파드 몫의 토큰을 받아 파일로 놓고 한 시간쯤마다 바꾸며, 파드를 지운 뒤에는 베낀 토큰이 401을 받는 순서](/images/study-kubernetes/44-token-path-light.png)
![kubelet이 파드 몫의 토큰을 받아 파일로 놓고 한 시간쯤마다 바꾸며, 파드를 지운 뒤에는 베낀 토큰이 401을 받는 순서](/images/study-kubernetes/44-token-path-dark.png)

파드를 만들어 달라는 요청이 들어오면 API 서버는 저장하기 전에 토큰을 담을 볼륨을 매니페스트에 [끼워 넣는다](https://kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/#serviceaccount-admission-controller). 43장의 셋째 문이 내용을 고치는 보기가 이것이다. 그다음은 파드를 맡은 노드의 kubelet이 한다. 1번에서 이 파드의 몫으로 토큰을 받아 3번에서 파일로 놓고, 한 시간쯤마다 7번과 8번을 되풀이한다. 떠 있는 파드에서 재 보니 49분 만에 새것으로 바뀌었다.

### 파일은 한 시간, 만료는 1년

한 시간마다 바꾸는 토큰이니 한 시간이면 못 쓰게 될 것 같다. 그런데 위의 출력에서 만료(`exp`)와 받은 때(`iat`)를 빼 보면 31,536,000초, 꼭 1년이다.

옛 앱을 살리려고 늘려 둔 것이다. 토큰을 켜질 때 한 번만 읽어 두는 앱이라면 한 시간 뒤부터 모든 요청이 막힌다. 그래서 저절로 넣어 주는 토큰은 [만료를 1년으로 적고](https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/), 한 시간이 지난 토큰이 들어오면 거절하는 대신 기록만 남긴다. 그 시각이 `warnafter`다. 관리형 서비스는 값이 다를 수 있는데, EKS에서는 [90일](https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html)이다.

그렇다면 새어 나간 토큰은 1년 동안 통할까. farm-api 파드 하나의 토큰을 꺼내 노트북에서 써 본다.

```bash
POD=$(kubectl get pods -l app=farm-api -o jsonpath='{.items[0].metadata.name}')
TOKEN=$(kubectl exec $POD -- cat /var/run/secrets/kubernetes.io/serviceaccount/token)
SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
curl -sk -H "Authorization: Bearer $TOKEN" $SERVER/api/v1/namespaces/farm/pods | grep message
```

```text
  "message": "pods is forbidden: User \"system:serviceaccount:farm:default\" cannot list resource \"pods\" in API group \"\" in the namespace \"farm\"",
```

클러스터 밖에서 보냈는데도 누구인지 알아보았다. 토큰은 들고 있기만 하면 그 파드로 통한다. 이제 이 파드를 지우고, 10초 뒤에 같은 요청을 다시 보낸다.

```bash
kubectl delete pod $POD
sleep 10
curl -sk -H "Authorization: Bearer $TOKEN" $SERVER/api/v1/namespaces/farm/pods | grep message
```

```text
pod "farm-api-74c6465d6d-d925t" deleted from farm namespace

  "message": "Unauthorized",
```

할 수 없다던 답이 누구인지 모르겠다는 답으로 바뀌었다. 만료까지 1년이나 남았는데도 그렇다. API 서버는 서명과 만료만 보지 않고, 토큰에 적힌 파드가 [아직 있는지도 확인한다](https://kubernetes.io/docs/reference/access-authn-authz/service-accounts-admin/#bound-service-account-tokens). 한번 확인한 결과를 10초 동안 기억해 두기 때문에 지운 직후 몇 초만 더 통한다.

토큰이 샌 것을 알았을 때 할 일도 여기서 정해진다. 만료를 기다릴 것 없이 그 파드를 지우면 된다. 디플로이먼트가 새 파드를 띄우고, 새 파드는 새 토큰을 받는다. 앱을 만드는 쪽에서는 토큰을 한 번 읽어 들고 있지 말고 [몇 분에 한 번은 파일을 다시 읽는다](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/#launch-a-pod-using-service-account-token-projection). 쿠버네티스의 공식 클라이언트 라이브러리는 이 일을 알아서 한다.

파드가 살아 있는 동안에는 베낀 토큰도 통한다는 약점은 남는다. 토큰은 보내는 글자 자체가 신분증이라, 엿본 사람도 그대로 쓸 수 있다. 인증서는 짝이 되는 개인 키까지 있어야 쓸 수 있고, 그 키는 상대에게 보내지 않는다. 1.37부터는 파드마다 이런 인증서를 주는 [파드 인증서](https://kubernetes.io/blog/2026/08/28/kubernetes-v1-37-pod-certificates-and-cluster-trust-bundles/)도 정식으로 쓸 수 있지만, 서명해 줄 컨트롤러를 따로 깔아야 한다.

::: warning 시크릿에 든 토큰은 만료가 없다
1.24보다 앞의 클러스터는 서비스 어카운트마다 토큰을 시크릿으로 만들어 두었다. 이 토큰에는 만료도, 묶인 파드도 없다. 지금은 저절로 만들지 않지만 옛 글을 따라 `kubernetes.io/service-account-token` 종류의 시크릿을 만들면 여전히 나온다. `kubectl get secrets -A --field-selector type=kubernetes.io/service-account-token`으로 찾아보고, 쓰는 곳이 없으면 지운다. 클러스터 밖의 도구에 잠깐 줄 토큰이라면 `kubectl create token job-report`로 한 시간짜리를 만든다.
:::

## 3. 필요 없으면 끄기

farm-api에 든 토큰은 한 번도 쓰인 적이 없다. 이 앱은 DB와 이야기할 뿐 API 서버를 부르지 않는다. farm-web도, `field-stats`도 마찬가지다. 그런데도 파드마다 신분증이 하나씩 들어 있다.

앱에 구멍이 나서 누가 파드 안에 들어왔다고 하자. 가장 손쉽게 집어 갈 수 있는 것이 이 파일이다. `default`에 권한이 없는 지금은 할 수 있는 일이 거의 없다. 하지만 급하다고 `default`에 롤을 묶는 날이 오면, 그 순간 모든 파드의 토큰이 함께 힘을 얻는다. 쓰지 않는 신분증은 처음부터 넣지 않는 편이 낫다. `farm-api.yaml`에서 `containers` 위에 한 줄을 더한다.

```yaml
    spec:
      automountServiceAccountToken: false   # 토큰을 넣지 않는다
      containers:
        # …
```

```bash
kubectl apply -f farm-api.yaml
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- ls /var/run/secrets/kubernetes.io/serviceaccount
```

```text
deployment.apps/farm-api configured
service/farm-api unchanged

…
deployment "farm-api" successfully rolled out

ls: /var/run/secrets/kubernetes.io/serviceaccount: No such file or directory
command terminated with exit code 1
```

폴더째 없어졌고 앱은 그대로 답한다. farm-web과 `field-stats`의 틀에도 같은 줄을 넣는다.

![아무것도 적지 않으면 세 파드가 모두 default의 토큰을 들고, 끄고 나면 job-report만 제 계정의 토큰을 드는 모습](/images/study-kubernetes/44-who-holds-token-light.png)
![아무것도 적지 않으면 세 파드가 모두 default의 토큰을 들고, 끄고 나면 job-report만 제 계정의 토큰을 드는 모습](/images/study-kubernetes/44-who-holds-token-dark.png)

토큰을 든 파드가 셋에서 하나로 줄었고, 남은 하나도 잡 목록을 보는 것 말고는 하지 못한다. 앱이 늘 때마다 잊지 않고 적을 자신이 없다면 `default` 계정 쪽에 적어 둔다. 계정에 적으면 그 계정으로 새로 뜨는 파드 모두에 듣는다.

```yaml
# default-account.yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: default
automountServiceAccountToken: false
```

이 파일을 `kubectl apply`로 넣으면 처음 한 번은 애너테이션이 없다는 경고가 나온다. 쿠버네티스가 만들어 둔 것을 파일로 이어받는다는 말이니 그대로 두면 된다. 양쪽에 다르게 적혀 있으면 [파드에 적힌 것이 이긴다](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/#opt-out-of-api-credential-automounting). 계정에서 꺼 두고 꼭 필요한 파드에만 `true`를 적을 수도 있다.

정말 쓰는 파드에서 끄면 어떻게 될까. `job-report`에 같은 줄을 넣고 돌리면 로그가 이렇게 끝난다.

```text
The connection to the server localhost:8080 was refused - did you specify the right host or port?
```

권한 이야기는 한마디도 없고 엉뚱한 주소가 나온다. kubeconfig를 찾지 못했을 때 [15장](/study/kubernetes/15-kubectl-apply)에서 본 그 오류다. 파드에는 kubeconfig가 없으니, 토큰 파일마저 없으면 kubectl은 클러스터 안에 있는 줄도 모르고 기본 주소로 말을 건다. 파드 안의 도구가 `localhost:8080`을 찾으면 롤이 아니라 토큰이 빠지지 않았는지부터 본다.

## 4. 클라우드의 권한 받기

새싹농장을 클라우드로 옮긴 뒤를 그려 보자. farm-api가 밭 사진을 AWS의 객체 저장소인 S3에 올려야 한다. S3도 누가 올리는지부터 묻는다. 먼저 떠오르는 방법은 AWS에서 액세스 키를 만들어 시크릿에 넣는 것이다. 돌아가기는 하지만 2절의 토큰이 갖춘 것을 하나도 갖추지 못했다. 만료가 없고, 파드를 지워도 살아 있고, 새 키로 바꾸는 일은 사람이 해야 한다. `farm`에 파드를 만들 수 있는 사람이면 누구나 볼 수 있다는 것도 43장에서 확인했다.

2절의 토큰을 AWS에 내밀 수는 없을까. 거기에는 어느 네임스페이스의 어느 계정인지가 적혀 있고 클러스터의 서명도 있다. AWS가 그 서명을 확인할 수만 있으면 된다. 마침 클러스터는 확인에 쓸 것을 내놓고 있다.

```bash
kubectl get --raw /.well-known/openid-configuration
```

```text
{"issuer":"https://kubernetes.default.svc.cluster.local","jwks_uri":"https://172.18.0.4:6443/openid/v1/jwks",…}
```

`issuer`는 토큰을 낸 곳의 이름이고, `jwks_uri`에 가면 서명을 확인할 공개 키가 있다. 회사의 로그인 서버가 [내놓는 문서](/study/oauth/14-discovery-jwks-userinfo)와 같은 모양이다. 노트북의 클러스터는 이 주소가 안에서만 통하지만 EKS는 인터넷에 열어 둔다. 그러면 AWS는 클러스터를 로그인 서버처럼 믿을 수 있다. 이렇게 남이 서명한 신분증을 받아 주기로 약속하는 것을 **OIDC 연합**(federation)이라고 한다.

그렇다고 파드에 든 토큰을 그대로 보내면 곤란하다. 받은 쪽이 그것을 들고 API 서버에 가면 farm-api로 통하기 때문이다. 그래서 받는 쪽을 따로 적은 토큰을 새로 받는다.

```bash
TOKEN=$(kubectl create token job-report --audience=sts.amazonaws.com)
curl -sk -H "Authorization: Bearer $TOKEN" $SERVER/api/v1/namespaces/farm/pods | grep message
```

```text
  "message": "Unauthorized",
```

방금 만든 멀쩡한 토큰인데 API 서버가 받아 주지 않는다. `aud`에 자기가 아니라 AWS의 창구인 `sts.amazonaws.com`이 적혀 있어서다. 이 토큰은 거기서만 쓸모가 있다. 창구에서 일어나는 일은 이렇다.

![파드가 받는 쪽이 STS로 적힌 토큰을 내밀면, STS가 클러스터의 공개 키로 확인하고 한 시간짜리 자격 증명을 주는 순서](/images/study-kubernetes/44-cloud-exchange-light.png)
![파드가 받는 쪽이 STS로 적힌 토큰을 내밀면, STS가 클러스터의 공개 키로 확인하고 한 시간짜리 자격 증명을 주는 순서](/images/study-kubernetes/44-cloud-exchange-dark.png)

파드에는 처음부터 끝까지 오래 사는 열쇠가 없다. 5번에서 받은 자격 증명은 [한 시간이면 끝나고](https://docs.aws.amazon.com/STS/latest/APIReference/API_AssumeRoleWithWebIdentity.html), 1번의 토큰은 kubelet이 때맞춰 바꿔 놓는다.

AWS에서는 할 수 있는 일을 역할(role)로 묶어 IAM이라는 권한 서비스에 적어 둔다. 역할에는 누구에게 내줄지도 함께 적는데, 4번에서 AWS가 맞춰 보는 것이 이 칸이다.

```json
"Condition": {
  "StringEquals": {
    "oidc.eks.ap-northeast-2.amazonaws.com/id/EXAMPLE:sub": "system:serviceaccount:farm:farm-api",
    "oidc.eks.ap-northeast-2.amazonaws.com/id/EXAMPLE:aud": "sts.amazonaws.com"
  }
}
```

앞쪽은 새싹농장 클러스터의 주소다. `sub`와 맞춰 보는 값은 1절의 거절 메시지에서 보던 모양 그대로다. 클러스터 쪽에는 이 계정이 어느 역할을 쓸지 애너테이션으로 적는다.

```yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: farm-api
  annotations:                    # 쓸 역할. AWS에서는 이렇게 긴 이름으로 적는다
    eks.amazonaws.com/role-arn: arn:aws:iam::111122223333:role/farm-api-s3
```

그림의 1번에서 내민 토큰은 누가 파드에 넣었을까. 앞의 실험에서는 손으로 만들었지만 여기서는 그럴 일이 없다. 이 계정을 쓰는 파드를 만들면, 저장되기 직전에 [EKS의 웹훅](https://docs.aws.amazon.com/eks/latest/userguide/pod-configuration.html)이 토큰이 담길 볼륨을 매니페스트에 끼워 넣는다. 웹훅은 API 서버가 저장하기 전에 물어보는 바깥의 서버다([46장](/study/kubernetes/46-admission-policy)). 토큰 파일의 자리와 역할의 이름도 환경 변수로 함께 들어간다. 2절에서 API 서버에 내밀 토큰의 볼륨이 들어온 것과 같은 길이다. 그러니 `farm-api.yaml`에 적을 것은 `serviceAccountName: farm-api` 한 줄이다.

이 방식을 AWS에서는 [IRSA](https://docs.aws.amazon.com/eks/latest/userguide/iam-roles-for-service-accounts.html)(IAM roles for service accounts)라고 부른다. 나중에 나온 [EKS Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)는 노드마다 도는 에이전트가 파드 대신 자격 증명을 받아다 준다. 이때도 볼륨과 환경 변수는 [EKS가 끼워 넣는다](https://docs.aws.amazon.com/eks/latest/userguide/pod-id-how-it-works.html). 어느 계정에 어느 역할을 이을지는 애너테이션 대신 EKS에 적으므로 역할마다 클러스터의 주소를 적을 일이 없다.

| 견줄 것 | IRSA | Pod Identity |
|---|---|---|
| 클러스터마다 할 일 | IAM에 주소 등록 | 에이전트 깔기 |
| 역할이 믿는 상대 | 그 클러스터의 그 계정 | EKS |
| 계정과 역할을 잇는 곳 | 서비스 어카운트의 애너테이션 | EKS의 설정 |
| 쓸 수 있는 곳 | EKS 밖의 클러스터에서도 | EKS의 리눅스 EC2 노드 |

AWS는 되도록 [Pod Identity를 쓰라고 권한다](https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html). 어느 쪽이든 앱의 코드는 달라지지 않는다. AWS의 라이브러리가 끼워 넣은 환경 변수를 보고 자격 증명을 찾아 쓴다. GKE의 [Workload Identity Federation](https://docs.cloud.google.com/kubernetes-engine/docs/concepts/workload-identity)과 AKS의 [Workload ID](https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview)도 클러스터가 서명한 토큰을 클라우드의 짧은 자격 증명과 바꾼다는 점은 같다.

이제 계정을 앱마다 나눌 까닭이 하나 더 생겼다. 클라우드의 역할은 서비스 어카운트에 이어지므로, 모두가 `default`를 쓰면 사진을 올릴 권한을 farm-web까지 갖는다. farm-api에는 `farm-api`라는 계정을 만들어 주고 거기에만 역할을 잇는다. 3절에서 끈 것은 그대로 두어도 된다. `automountServiceAccountToken`은 API 서버에 내밀 토큰만 끄고, 클라우드에 내밀 토큰은 EKS가 따로 끼워 넣은 볼륨으로 들어온다.

2절과 다른 점도 하나 있다. 공개 키로 확인하는 쪽은 서명과 만료만 볼 뿐 그 파드가 아직 있는지는 [묻지 않는다](https://kubernetes.io/docs/concepts/security/service-accounts/#authenticating-in-code). 바깥에 내미는 토큰은 파드를 지워도 만료까지 통하니, 이쪽에서는 짧게 사는 것이 정말로 안전장치가 된다.

다 해 보았으면 `kubectl delete -f job-report.yaml`과 `kubectl delete job stats-today`로 치운다. `automountServiceAccountToken: false`를 넣은 `farm-api.yaml`은 남겨 둔다.

::: tip 핵심 정리
- 서비스 어카운트는 파드의 계정이다. 적지 않으면 `default`가 붙고, API 서버에는 `system:serviceaccount:네임스페이스:이름`으로 보인다.
- 권한이 필요한 앱에는 계정을 따로 만들어 롤바인딩으로 묶는다. `default`에 묶으면 그 네임스페이스의 파드가 모두 힘을 얻는다.
- 토큰 파일은 한 시간쯤마다 바뀌지만 적힌 만료는 1년 뒤다. 토큰을 막는 것은 만료가 아니라 파드를 지우는 일이다.
- API 서버를 부르지 않는 파드에는 `automountServiceAccountToken: false`를 적는다.
- 클라우드의 권한은 열쇠를 넣지 않고, 받는 쪽을 적은 토큰을 짧은 자격 증명과 바꿔 받는다.
:::

## 문제로 확인하기

::: quiz 확인
배치에 잡을 볼 권한을 주려고 `job-report`라는 서비스 어카운트와 롤과 롤바인딩을 만들었다. 셋 다 `created`가 나왔는데 새로 띄운 배치의 로그는 이렇다. 무엇을 빠뜨렸는가?

```text
Error from server (Forbidden): jobs.batch is forbidden: User "system:serviceaccount:farm:default" cannot list resource "jobs" in API group "batch" in the namespace "farm"
```

1. 롤의 `verbs`에 `watch`를 적지 않았다
2. 서비스 어카운트의 토큰을 시크릿으로 만들지 않았다
3. 롤바인딩 대신 클러스터롤바인딩을 써야 한다
4. 잡의 파드 틀에 `serviceAccountName`을 적지 않았다

답: 4

메시지의 이름이 `job-report`가 아니라 `default`다. 계정과 권한은 잘 만들었지만 파드가 그 계정을 쓰지 않고 있다. 틀에 `serviceAccountName: job-report`를 적고 다시 띄우면 된다.

권한이 모자란 것이었다면 메시지에 `farm:job-report`가 나왔을 것이다. 토큰은 kubelet이 받아다 넣어 주므로 시크릿으로 만들 필요가 없고, 볼 것이 `farm` 안의 잡뿐이라 롤바인딩이면 된다.
:::

::: quiz 확인
어느 파드의 토큰이 로그에 통째로 찍혀 밖으로 새어 나갔다. 파드 안에서 저절로 들어온 토큰이고, 열어 보니 `exp`까지 열 달이 남았다. 이 토큰을 가장 빨리 못 쓰게 만드는 방법은 무엇인가?

1. kubelet이 파일을 새 토큰으로 바꿀 때까지 한 시간 기다린다
2. 그 파드를 지운다
3. 서비스 어카운트에 `automountServiceAccountToken: false`를 적는다
4. 로그를 지우고 파드의 컨테이너만 다시 시작한다

답: 2

토큰은 파드에 묶여 있다. 파드가 없어지면 API 서버는 만료가 남았어도 10초쯤 뒤부터 401로 돌려보낸다. 디플로이먼트가 띄운 파드라면 새 파드가 새 토큰을 받아 이어서 일한다.

파일이 새것으로 바뀌어도 앞서 나간 토큰은 만료까지 살아 있다. 3번은 앞으로 뜰 파드에 토큰을 넣지 않게 할 뿐이고, 4번처럼 컨테이너만 다시 시작하면 파드는 그대로라 토큰도 그대로 통한다.
:::

::: quiz 확인
`farm`의 `default` 계정에 `automountServiceAccountToken: false`를 적어 두었다. 다음 파드 가운데 `/var/run/secrets/kubernetes.io/serviceaccount/token`이 들어 있는 것은 몇 개인가? 모두 그 뒤에 새로 떴다.

- farm-web: 계정도, `automountServiceAccountToken`도 적지 않았다
- farm-api: 파드에 `automountServiceAccountToken: false`를 적었다
- job-report: `serviceAccountName: job-report`만 적었다. 이 계정에는 이름 말고 적은 것이 없다
- debug: 계정은 적지 않고 파드에 `automountServiceAccountToken: true`를 적었다

답: 2 | 2개 | 둘 | 두 개

job-report와 debug에 들어 있다. job-report는 다른 계정을 쓰므로 `default`에 적은 것과 상관이 없고, 아무것도 적지 않으면 넣어 주는 것이 기본이다. debug는 `default`를 쓰지만 파드에 적은 `true`가 계정에 적은 `false`를 이긴다.

farm-web은 적은 것이 없어 `default`를 쓰고, 그 계정에서 꺼 두었으므로 들어오지 않는다.
:::

## 다음 챕터

[파드를 단단하게](/study/kubernetes/45-pod-security)에서는 눈을 노드로 돌린다. 이 장에서 줄인 것은 파드가 API 서버에 할 수 있는 일이고, 다음에 줄일 것은 파드가 자기가 뜬 노드에 할 수 있는 일이다.
