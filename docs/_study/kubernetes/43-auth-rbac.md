---
title: "누구인가, 무엇을 할 수 있나: 인증과 RBAC"
description: "개발자에게 farm 네임스페이스만 열어 주는 롤과 롤바인딩을 적고, 거절 메시지를 읽어 모자란 규칙을 채운다. 파드를 만들 권한이 왜 시크릿을 볼 권한과 같은지도 직접 돌려 확인한다."
date: 2026-12-24
tags: [쿠버네티스, RBAC, 인증, 인가, 롤, 보안]
prev: /study/kubernetes/42-database-on-k8s
next: /study/kubernetes/44-service-accounts
---

# 누구인가, 무엇을 할 수 있나: 인증과 RBAC

## 면접 질문

::: details Q1. (기본) `kubectl apply`로 보낸 요청은 저장되기까지 무엇을 거치는가?
API 서버 안에서 인증, 인가, 어드미션을 차례로 지난다. 인증은 누가 보냈는지 알아내고, 인가는 그 사람이 이 일을 해도 되는지 보고, 어드미션은 보낸 내용을 열어 고치거나 거절한다. 신분증이 틀리면 인증에서 401이, 권한이 없으면 인가에서 403이 나온다. `get`이나 `list`처럼 읽기만 하는 요청은 저장할 내용이 없으므로 어드미션을 지나지 않는다.
:::

::: details Q2. (기본) 쿠버네티스에는 사용자 목록이 없다. 그러면 누가 요청했는지 어떻게 아는가?
요청에 딸려 온 신분증에 적힌 이름과 그룹을 읽는다. 인증서라면 클러스터의 인증 기관이 서명했는지 확인하고 `CN`을 이름으로, `O`를 그룹으로 쓴다. 회사 계정으로 로그인한 사람이라면 로그인 서버가 서명한 토큰에 적힌 값을 쓴다. 명단과 맞춰 보는 것이 아니어서, 명단에서 지워 내보낼 수도 없다. 나눠 준 인증서는 만료될 때까지 통한다.
:::

::: details Q3. (기본) 롤과 클러스터롤, 롤바인딩과 클러스터롤바인딩은 어떻게 다른가?
롤과 클러스터롤은 무엇을 할 수 있는지 적은 목록이고, 바인딩은 그 목록을 누구에게 줄지 적은 것이다. 힘이 미치는 넓이는 바인딩이 정한다. 클러스터롤이라도 롤바인딩으로 묶으면 그 네임스페이스에서만 듣는다. 그래서 `view`처럼 여러 곳에서 쓸 목록은 클러스터롤로 하나만 두고 네임스페이스마다 롤바인딩으로 묶는다. 클러스터롤바인딩으로 묶으면 모든 네임스페이스와 노드 같은 클러스터 전체의 것에까지 힘이 미친다.
:::

::: details Q4. (심화) 개발자에게 디플로이먼트 만들기는 주고 시크릿 읽기는 뺐다. 시크릿은 지켜지는가?
지켜지지 않는다. 시크릿의 이름을 적은 파드를 띄우면 값이 컨테이너에 들어오고, 앱이 그것을 로그로 찍으면 보인다. RBAC은 디플로이먼트를 만들어도 되는 사람인지만 묻고, 거기에 적힌 시크릿을 읽어도 되는 사람인지는 묻지 않는다. 시크릿을 읽어 넣어 주는 것이 만든 사람이 아니라 kubelet이기 때문이다. 보여서는 안 되는 값은 다른 네임스페이스에 두거나, 사람이 직접 만드는 대신 검토를 거친 매니페스트만 들어가게 한다.
:::

::: details Q5. (심화) 클러스터를 돌보는 사람에게도 `cluster-admin`을 늘 쥐여 주지 않는 까닭은 무엇인가?
실수와 유출의 크기가 클러스터 전체가 되기 때문이다. 접속한 곳을 헷갈려 친 삭제 명령을 막아 줄 것이 없고, 노트북에서 파일이 새면 모든 시크릿이 함께 샌다. 평소에는 읽기만 되는 계정으로 일한다. `cluster-admin`은 아무도 로그인하지 않는 이름에 묶어 두고, 고칠 일이 있을 때만 `--as`로 그 이름을 빌린다. 앱에는 더욱 주지 않는다. 그 파드 하나가 뚫리면 클러스터가 통째로 넘어간다.
:::

::: info 학습 목표
- 401과 403을 보고 신분증의 문제인지 권한의 문제인지 구분할 수 있다.
- 지금 클러스터에 누구로 들어가 있는지, 그 이름이 어디에 적혀 있는지 확인할 수 있다.
- 롤과 롤바인딩을 적어 한 사람의 권한을 네임스페이스 하나로 좁힐 수 있다.
- 거절 메시지를 읽고 모자란 규칙을 찾아 적을 수 있다.
- 이름보다 큰 힘을 주는 권한을 알아보고, 왜 그런지 설명할 수 있다.
:::

::: tip 시작하기 전에
[12장](/study/kubernetes/12-first-deploy)에서 만든 클러스터와 farm-api, [21장](/study/kubernetes/21-configmap-secret)에서 만든 시크릿 `farm-db`를 쓴다.
:::

개발자가 소라에게 부탁을 하나 했다. farm-api의 로그를 볼 때도, 새 판을 올릴 때도 번번이 소라를 불러야 하니 자기도 클러스터에 들어갈 수 있게 해 달라는 것이었다. 소라의 kubectl은 노트북에 있는 kubeconfig 파일(`~/.kube/config`)로 클러스터에 들어간다. 그 파일을 복사해 주면 1분이면 끝날 일이다.

보내기 직전에 소라는 손을 멈췄다. 이 파일로 못 하는 일이 하나도 없다는 것이 떠올랐기 때문이다. 개발자가 명령을 한 번 잘못 치면 `farm` 네임스페이스가 통째로 사라질 수 있다. 누가 그랬는지 찾으려 해도 둘이 같은 파일을 쓰니 한 사람으로 보인다. 개발자는 개발자의 이름으로 들어와서, `farm` 안에서, 맡은 일만 할 수 있어야 한다.

## 1. 요청이 지나는 세 문

아무 권한도 받지 못한 사람은 클러스터에 무엇을 할 수 있을까. kubectl의 명령은 모두 API 서버로 가는 HTTP 요청이므로([13장](/study/kubernetes/13-cluster-components)), 신분증을 뺀 요청을 `curl`로 직접 보내 보면 알 수 있다. 첫 줄은 소라의 파일에서 API 서버의 주소를 꺼내고, 둘째 줄은 `farm`의 파드 목록을 달라고 한다.

```bash
SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')
curl -sk $SERVER/api/v1/namespaces/farm/pods
```

```text
{
  "kind": "Status",
  …
  "message": "pods is forbidden: User \"system:anonymous\" cannot list resource \"pods\" in API group \"\" in the namespace \"farm\"",
  "reason": "Forbidden",
  …
  "code": 403
}
```

`-k`는 서버의 인증서를 확인하지 말라는 옵션으로, 연습이라 붙였다. 답은 403, 허락하지 않는다는 뜻이다. 이름을 대지 않았는데도 `system:anonymous`라는 이름이 붙었고, 그 사람은 파드 목록을 볼 수 없다고 한다. 이번에는 아무렇게나 적은 신분증을 내밀어 본다.

```bash
curl -sk -H "Authorization: Bearer wrong" $SERVER/api/v1/namespaces/farm/pods
```

```text
{
  …
  "message": "Unauthorized",
  "reason": "Unauthorized",
  "code": 401
}
```

401로 바뀌었고, 이제는 이름도 나오지 않는다. 두 요청은 서로 다른 문에서 돌아왔다.

API 서버에 들어온 요청은 문 셋을 차례로 지난다. 첫째 문은 누가 보냈는지 묻는다. 요청에 딸려 온 신분증을 확인해 이름을 알아내는 이 일을 **인증**(authentication)이라고 한다. 신분증이라고 부른 것은 인증서나 토큰이고, 문서에서는 자격 증명(credential)이라고 한다. 알아볼 수 없는 것이면 여기서 401로 돌려보낸다. 신분증이 아예 없으면 이름 없는 손님으로 쳐서 다음 문으로 보내는데, 첫 요청이 그렇게 지나갔다. 둘째 문은 그 사람이 이 일을 해도 되는지를 본다. 이것이 **인가**(authorization)이고, 안 되면 403이 나온다.

두 문은 누가 무엇에 어떤 동작을 하려는지만 본다. 보낸 매니페스트에 무엇이 적혔는지는 열어 보지 않는다. 그래서 누가 파드를 만들어도 되는지는 정할 수 있어도, root로 도는 파드는 안 된다는 규칙은 걸 수 없다. 그 일은 셋째 문이 한다. 저장하기 직전에 내용을 열어 고치거나 거절하는 문으로, **어드미션**(admission)이라고 한다. 여기서 무엇을 걸러 낼 수 있는지는 [46장](/study/kubernetes/46-admission-policy)에서 본다.

![요청이 API 서버 안에서 인증, 인가, 어드미션을 차례로 지나 etcd에 저장되고, 문마다 거절되는 모습](/images/study-kubernetes/43-three-doors-light.png)
![요청이 API 서버 안에서 인증, 인가, 어드미션을 차례로 지나 etcd에 저장되고, 문마다 거절되는 모습](/images/study-kubernetes/43-three-doors-dark.png)

`get`, `list`, `watch`처럼 읽기만 하는 요청은 점선을 따라간다. 새로 저장할 내용이 없으니 [셋째 문을 지나지 않는다](https://kubernetes.io/docs/concepts/security/controlling-access/#admission-control). 어느 문에서 돌아왔는지를 알면 고칠 곳도 정해진다. 401이면 신분증을, 403이면 권한을, 어드미션의 거절이면 매니페스트를 고친다. 401에는 `Unauthorized`라는 말이 붙어 있어 권한 문제로 읽기 쉽지만, 누구인지 모르겠다는 답이다. kubectl에서는 `You must be logged in to the server`라는 말로 나온다.

## 2. 사용자 명단은 없다

그렇다면 소라는 누구로 들어가고 있을까. 내가 누구로 보이는지 묻고, 내친김에 사용자 목록도 달라고 해 본다.

```bash
kubectl auth whoami
kubectl get users
```

```text
ATTRIBUTE                                           VALUE
Username                                            kubernetes-admin
Groups                                              [kubeadm:cluster-admins system:authenticated]
Extra: authentication.kubernetes.io/credential-id   [X509SHA256=a7e29a54…]

error: the server doesn't have a resource type "users"
```

이름은 `kubernetes-admin`이라는데, 사용자라는 종류는 없다고 한다. 쿠버네티스는 파드도 서비스도 모두 오브젝트로 적어 두면서 [사람은 적어 두지 않는다](https://kubernetes.io/docs/reference/access-authn-authz/authentication/#users-in-kubernetes). 그러면 저 이름은 어디서 나왔을까. 소라의 파일에 든 인증서를 꺼내 보면 그대로 적혀 있다.

```bash
kubectl config view --raw --minify -o jsonpath='{.users[0].user.client-certificate-data}' \
  | base64 -d | openssl x509 -noout -subject -enddate
```

```text
subject=O=kubeadm:cluster-admins, CN=kubernetes-admin
notAfter=Dec 24 01:26:55 2027 GMT
```

맥에 든 openssl은 `/O=…/CN=…` 꼴로 보여 주지만 내용은 같다. kubeconfig에는 인증서와 짝이 되는 개인 키도 함께 들어 있다. 인증서는 그 키를 가진 사람이 누구인지 적고 인증 기관(CA)이 서명한 증명서다. 클러스터는 만들어질 때 자기 CA를 하나 갖는다. API 서버는 그 CA가 서명한 것인지만 확인하고, `CN`에 적힌 것을 이름으로, `O`에 적힌 것을 그룹으로 [받아들인다](https://kubernetes.io/docs/reference/access-authn-authz/authentication/#x509-client-certificates). 명단이 없으니 맞춰 보는 일도 없다.

파일을 보내지 않기를 잘했다. 명단이 없다는 것은 명단에서 지워 내보낼 수도 없다는 뜻이다. 이 파일을 한번 받은 사람은 회사를 떠난 뒤에도 인증서가 만료될 때까지, 위의 날짜라면 2027년 12월까지 `kubernetes-admin`이다. 신분증을 새로 만드는 법과 거둘 수 없는 신분증을 다루는 법은 [51장](/study/kubernetes/51-certificates-access)에서 이어진다.

사람이 여럿이면 인증서를 한 장씩 만드는 대신 회사의 로그인 서버에 맡기는 편이 낫다. 회사 계정으로 로그인하면 로그인 서버가 이름과 그룹을 적고 서명한 토큰을 내주고, API 서버는 그 토큰을 신분증으로 받는다. 이 방식을 OIDC(OpenID Connect)라고 하며, 토큰에 무엇이 적히고 어떻게 확인하는지는 [OAuth 스터디 13장](/study/oauth/13-id-token)에서 다루었다. 떠난 사람은 로그인 서버에서 계정을 끄면 된다. 이미 받아 간 토큰은 [거둘 수 없으므로](https://kubernetes.io/docs/reference/access-authn-authz/authentication/#openid-connect-tokens) 몇 분이면 끝나게 짧게 낸다.

파드가 들고 오는 토큰까지 더하면 신분증은 대개 셋 가운데 하나다.

| 신분증 | 이름과 그룹이 적힌 곳 | 주로 쓰는 쪽 |
|---|---|---|
| 클라이언트 인증서 | `CN`과 `O` | 클러스터를 세운 사람, kubelet |
| OIDC 토큰 | 정해 둔 칸(예: `email`, `groups`) | 회사 계정이 있는 사람 |
| 서비스 어카운트 토큰 | `sub` 칸 | 파드([44장](/study/kubernetes/44-service-accounts)) |

무엇을 내밀든 API 서버가 꺼내는 것은 이름과 그룹이라는 글자이고, 둘째 문은 그 글자만 본다. 소라가 못 하는 일이 없는 까닭도 거기에 있다. `kubeadm:cluster-admins`라는 그룹에 무엇이 걸려 있는지 보자.

```bash
kubectl get clusterrolebinding kubeadm:cluster-admins -o wide
```

```text
NAME                     ROLE                        AGE   USERS   GROUPS                   SERVICEACCOUNTS
kubeadm:cluster-admins   ClusterRole/cluster-admin   11h           kubeadm:cluster-admins
```

이 그룹에 `cluster-admin`이라는 권한 묶음을 준다고 적혀 있다. 소라의 힘은 이 한 줄에서 나온다. 누구에게 무엇을 줄지는 이렇게 오브젝트로 적어 두는 것이니, 개발자에게 줄 것도 같은 방법으로 적으면 된다.

::: info 옛 글에 나오는 system:masters
1.29보다 먼저 쓴 글에는 관리자 인증서의 그룹이 `system:masters`라고 적혀 있다. 이 그룹은 둘째 문을 아예 거치지 않아서, 무엇을 지워도 [힘이 그대로 남는다](https://kubernetes.io/docs/concepts/security/rbac-good-practices/#least-privilege). 그래서 kubeadm은 1.29부터 관리자의 파일(`admin.conf`)에 `kubeadm:cluster-admins`를 적고, `system:masters`를 적은 것은 `super-admin.conf`라는 비상용 파일로 떼어 놓았다.
:::

## 3. farm만 열어 주기: 롤과 롤바인딩

신분증을 만드는 일은 51장에 맡기고 권한부터 적는다. 개발자는 `dev`라는 이름과 `farm-developers`라는 그룹으로 들어온다고 정했다. 신분증이 없어도 확인은 할 수 있다. kubectl에는 다른 사람인 척 요청을 보내는 옵션이 있어서, `--as`에 이름을, `--as-group`에 그룹을 적으면 된다. 아무나 되는 것은 아니고 남의 이름을 빌릴 권한이 있어야 하는데, 소라는 못 하는 일이 없으니 된다. 개발자에게 아무것도 주지 않은 지금은 어떤지부터 본다.

```bash
kubectl get pods --as=dev --as-group=farm-developers
```

```text
Error from server (Forbidden): pods is forbidden: User "dev" cannot list resource "pods" in API group "" in the namespace "farm"
```

적어 둔 것이 없는 사람은 아무것도 할 수 없다. 쿠버네티스의 권한에는 되는 것만 적고, [안 된다고 적는 칸은 없다](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#role-and-clusterrole). 권한을 줄일 때도 금지를 더하는 것이 아니라 준 것을 뺀다.

사람마다 권한을 하나하나 적으면 사람이 늘 때마다 같은 일을 되풀이하게 된다. 그래서 맡은 일마다 권한을 묶어 두고 사람을 그 일에 잇는다. 이 방식을 **RBAC**(role-based access control)라고 한다. 적을 것은 둘이고, 먼저 적는 것은 맡은 일에 필요한 권한의 목록인 **롤**(Role)이다.

```yaml
# farm-developers.yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: farm-developers
rules:
  - apiGroups: [""]               # 파드처럼 apiVersion이 v1인 것
    resources: [pods, pods/log]
    verbs: [get, list, watch]     # 읽기만
  - apiGroups: [apps]             # apps/v1에서 빗금 앞
    resources: [deployments]
    verbs: [get, list, watch, create, update, patch]
```

규칙 하나는 무엇에(`resources`) 어떤 동작을(`verbs`) 해도 되는지를 적는다. `apiGroups`에는 그것이 든 API 그룹을 적는데, [14장](/study/kubernetes/14-objects-manifests)에서 본 대로 `apiVersion`의 빗금 앞부분이다. 파드가 든 그룹에는 이름이 없으므로 빈 글자 `""`를 적는다. `pods/log`는 파드에 딸린 로그를 가리킨다. 파드를 볼 수 있다고 로그까지 보이는 것은 아니어서 둘을 나란히 적었다.

동작의 이름은 API 서버에 보내는 요청의 종류다. `get`은 하나를 읽고, `list`는 목록을 읽고, `watch`는 바뀌는 것을 이어서 받는다. `kubectl apply`는 `get`으로 지금 모습을 본 다음, 없으면 `create`를, 있으면 `patch`를 보낸다. `delete`는 일부러 뺐다.

남은 하나는 이 목록을 누구에게 주는지다. 이것을 **롤바인딩**(RoleBinding)이라고 한다. 같은 파일에 `---`를 긋고 잇는다.

```yaml
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: farm-developers
subjects:                         # 누구에게
  - kind: Group
    name: farm-developers
    apiGroup: rbac.authorization.k8s.io
roleRef:                          # 어느 롤을
  kind: Role
  name: farm-developers
  apiGroup: rbac.authorization.k8s.io
```

`farm-developers`가 세 번 나오지만 서로 다른 것이다. 맨 위는 이 롤바인딩의 이름, 가운데는 신분증에 적혀 올 그룹, 맨 아래는 방금 적은 롤이다. `dev`라는 사람이 아니라 그룹에 묶었으므로 개발자가 늘어도 이 파일은 고치지 않는다. 새로 온 사람의 신분증에 이 그룹을 적어 주기만 하면 된다.

```bash
kubectl apply -f farm-developers.yaml
kubectl get pods --as=dev --as-group=farm-developers
kubectl get pods -n kube-system --as=dev --as-group=farm-developers
kubectl get nodes --as=dev --as-group=farm-developers
```

```text
role.rbac.authorization.k8s.io/farm-developers created
rolebinding.rbac.authorization.k8s.io/farm-developers created

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-74c6465d6d-6pnq7   1/1     Running   0          2s
…

Error from server (Forbidden): pods is forbidden: User "dev" cannot list resource "pods" in API group "" in the namespace "kube-system"

Error from server (Forbidden): nodes is forbidden: User "dev" cannot list resource "nodes" in API group "" at the cluster scope
```

`farm`의 파드는 보이고, 옆 네임스페이스에서는 막힌다. 노드는 어느 네임스페이스에도 들어 있지 않아 `at the cluster scope`라는 말이 붙었다. 파일을 넣은 순간부터 들었고, 다시 띄운 것은 없다.

![롤바인딩이 개발자의 그룹과 롤을 잇고, 롤은 farm 안의 디플로이먼트와 파드와 로그에만 닿는 모습](/images/study-kubernetes/43-role-binding-light.png)
![롤바인딩이 개발자의 그룹과 롤을 잇고, 롤은 farm 안의 디플로이먼트와 파드와 로그에만 닿는 모습](/images/study-kubernetes/43-role-binding-dark.png)

롤바인딩이 가운데에서 양쪽을 가리킨다. 롤도 롤바인딩도 `farm` 안에 든 오브젝트라서 그 힘이 `farm`을 벗어나지 못한다. 시크릿으로 가는 화살표가 없는 것은 따로 막아서가 아니라 적지 않아서다.

::: warning 롤바인딩에서 자주 걸리는 두 가지
그룹을 `farm-develpers`라고 잘못 적어도 롤바인딩은 잘 만들어진다. 그런 그룹이 없다고 알려 줄 명단이 없기 때문이다. 권한을 주었는데도 막히면 `kubectl get rolebinding -o wide`로 적힌 이름부터 맞춰 본다.

가리키는 롤을 바꿔 넣으면 이번에는 `field is immutable`이라는 오류가 난다. `roleRef`는 [고칠 수 없는 칸](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#clusterrolebinding-example)이라, 롤바인딩을 지우고 다시 만든다.
:::

### 네임스페이스 밖까지 주려면

노드를 보거나 모든 네임스페이스를 한꺼번에 보게 하려면 네임스페이스에 담기지 않는 짝을 쓴다. **클러스터롤**(ClusterRole)과 **클러스터롤바인딩**(ClusterRoleBinding)이다. 적는 칸은 롤, 롤바인딩과 같고, 힘이 어디까지 미치는지는 묶는 쪽이 정한다.

| 묶는 것 | 가리키는 것 | 힘이 미치는 곳 |
|---|---|---|
| 롤바인딩 | 롤 | 그 네임스페이스 |
| 롤바인딩 | 클러스터롤 | 그 네임스페이스 |
| 클러스터롤바인딩 | 클러스터롤 | 모든 네임스페이스와 노드 |

가운데 줄이 가장 자주 쓰인다. 목록은 클러스터롤로 한 번만 적어 두고 네임스페이스마다 롤바인딩으로 빌려 쓰는 것이다. 쿠버네티스가 처음부터 넣어 둔 [클러스터롤 넷](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#user-facing-roles)도 이렇게 쓴다.

| 기본 클러스터롤 | 앱 고치기 | 시크릿 읽기 | 롤바인딩 만들기 |
|---|---|---|---|
| `view` | 안 됨 | 안 됨 | 안 됨 |
| `edit` | 됨 | 됨 | 안 됨 |
| `admin` | 됨 | 됨 | 됨 |
| `cluster-admin` | 됨 | 됨 | 됨 |

`admin`까지는 한 네임스페이스 안의 일을 맡기려고 만든 것이고, `cluster-admin`은 클러스터의 모든 것이다. 로그와 상태만 볼 사람이라면 롤을 새로 적을 것 없이 `view`를 묶으면 된다. 소라가 개발자에게 `edit`를 묶지 않은 것은 시크릿 읽기가 들어 있어서다. DB 비밀번호까지 보여 줄 생각은 없었다.

나중에 클러스터에 새 종류를 더하면([58장](/study/kubernetes/58-crd)) `view`, `edit`, `admin`에는 저절로 들지 않는다. [정해진 라벨](https://kubernetes.io/docs/reference/access-authn-authz/rbac/#aggregated-clusterroles)을 붙인 클러스터롤을 하나 만들면 쿠버네티스가 그 규칙을 합쳐 준다.

## 4. 거절 메시지에 답이 있다

이 권한으로 충분한지 보려면 개발자가 할 일을 그대로 해 보면 된다. 새 판을 올려 보자. `farm-api.yaml`에서 이미지의 판 번호를 지금 1.0이면 2.0으로, 2.0이면 1.0으로 바꿔 넣는다.

```bash
kubectl apply -f farm-api.yaml --as=dev --as-group=farm-developers
```

```text
deployment.apps/farm-api configured
Error from server (Forbidden): error when retrieving current configuration of:
…
from server for: "farm-api.yaml": services "farm-api" is forbidden: User "dev" cannot get resource "services" in API group "" in the namespace "farm"
```

반만 되었다. 디플로이먼트는 들어갔는데 같은 파일에 든 서비스에서 막혔다. 메시지가 길어도 읽을 곳은 `User`부터다.

![거절 메시지의 다섯 조각이 저마다 롤바인딩의 subjects, 롤의 verbs, resources, apiGroups, 네임스페이스에 들어맞는 모습](/images/study-kubernetes/43-message-to-rule-light.png)
![거절 메시지의 다섯 조각이 저마다 롤바인딩의 subjects, 롤의 verbs, resources, apiGroups, 네임스페이스에 들어맞는 모습](/images/study-kubernetes/43-message-to-rule-dark.png)

누가 어떤 동작을 무엇에 하려다 막혔는지, 그것이 어느 API 그룹의 것이고 어디에 있는지가 차례로 적혀 있다. 조각마다 옮겨 적을 칸이 정해져 있으니 이 줄을 그대로 옮기면 모자란 규칙이 된다. `farm-developers.yaml`의 `rules` 끝에 더한다.

```yaml
  - apiGroups: [""]
    resources: [services]
    verbs: [get, list, watch, create, update, patch]
```

메시지에는 지금 막힌 동작만 나온다. `get`만 열면 다음에는 `patch`에서 막힐 테니 `apply`가 쓰는 것을 함께 적었다. 고친 롤을 소라의 이름으로 넣고 나서 같은 명령을 다시 치면 끝까지 간다.

```bash
kubectl apply -f farm-developers.yaml
kubectl apply -f farm-api.yaml --as=dev --as-group=farm-developers
```

```text
role.rbac.authorization.k8s.io/farm-developers configured
rolebinding.rbac.authorization.k8s.io/farm-developers unchanged

deployment.apps/farm-api unchanged
service/farm-api unchanged
```

막혀 보기 전에 물어볼 수도 있다. `kubectl auth can-i` 뒤에 동작과 대상을 적는다.

```bash
kubectl auth can-i patch deployments --as=dev --as-group=farm-developers
kubectl auth can-i delete deployments --as=dev --as-group=farm-developers
kubectl auth can-i patch deployments --as=dev
```

```text
yes

no

no
```

셋째는 첫째와 같은 물음에서 그룹만 뺐다. 권한을 그룹에 묶었으니 `dev`라는 이름만으로는 아무 힘이 없다. 분명히 준 권한이 없다고 나오면 `--as-group`을 빠뜨리지 않았는지 본다. 할 수 있는 일을 한꺼번에 보려면 `kubectl auth can-i --list`를 쓴다.

`Forbidden`이 붙었다고 모두 롤의 문제는 아니다. 할당량을 넘겼을 때의 `exceeded quota`([25장](/study/kubernetes/25-requests-limits))처럼 셋째 문에서 돌아온 거절에도 같은 말이 붙는다. `User "…" cannot`이 보이지 않으면 내용 때문에 막힌 것이라 롤을 아무리 고쳐도 풀리지 않는다.

### 물음이 틀리면 답도 틀린다

신분증을 받은 개발자가 자기 이름으로 일하기 시작하고 얼마 뒤, farm-api가 이상한 날이 있었다. 소라는 개발자가 파드 안을 들여다볼 수 있게 `kubectl exec`를 잠깐 열어 주었다. 급한 일이라 파일 대신 명령으로 만들었고, 권한은 더해지기만 하므로 원래 롤은 건드리지 않았다.

```bash
kubectl create role farm-exec --verb=create --resource=pods/exec
kubectl create rolebinding farm-developers-exec --role=farm-exec --group=farm-developers
```

`exec`는 파드에 새 접속을 하나 만드는 일이라 동작이 `create`다. 며칠 뒤 이 권한을 거두었는지 기억나지 않아 물어보았다.

```bash
kubectl auth can-i create pods/exec --as=dev --as-group=farm-developers
```

```text
no
```

거둔 줄 알았는데 개발자는 여전히 들어갈 수 있었다. `auth can-i`에서는 빗금 뒤가 이름을 적는 자리다. 롤에 적던 대로 `pods/exec`라고 물으면 `exec`라는 이름의 파드를 만들 수 있느냐는 물음이 된다. 파드에 딸린 것은 옵션으로 따로 적어야 한다.

```bash
kubectl auth can-i create pods --subresource=exec --as=dev --as-group=farm-developers
```

```text
yes
```

거두는 일은 쉽다. 잠깐 줄 권한을 따로 묶어 둔 덕에 그것만 떼면 되고, 지운 순간부터 같은 물음의 답이 `no`로 바뀐다.

```bash
kubectl delete rolebinding farm-developers-exec
kubectl delete role farm-exec
```

## 5. 파드를 만들 수 있으면 시크릿이 보인다

개발자에게 시크릿은 열어 주지 않았다. 직접 읽으려 하면 막힌다.

```bash
kubectl get secret farm-db --as=dev --as-group=farm-developers
```

```text
Error from server (Forbidden): secrets "farm-db" is forbidden: User "dev" cannot get resource "secrets" in API group "" in the namespace "farm"
```

그런데 며칠 뒤 소라는 어느 파드의 로그에서 DB 비밀번호를 보았다. 개발자가 접속 오류를 쫓다가, 비밀번호가 앱까지 제대로 들어오는지 보려고 작은 디플로이먼트를 하나 띄운 것이다.

```yaml
# db-check.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: db-check
spec:
  selector:
    matchLabels:
      app: db-check
  template:
    metadata:
      labels:
        app: db-check
    spec:
      containers:
        - name: check
          image: farm-api:1.0
          command: [sh, -c, 'echo "DB_PASSWORD=$DB_PASSWORD"; sleep 3600']
          env:
            - name: DB_PASSWORD
              valueFrom:
                secretKeyRef:       # farm-api에 쓰던 그대로
                  name: farm-db
                  key: password
```

```bash
kubectl apply -f db-check.yaml --as=dev --as-group=farm-developers
kubectl rollout status deployment/db-check --as=dev --as-group=farm-developers
kubectl logs deployment/db-check --as=dev --as-group=farm-developers
```

```text
deployment.apps/db-check created

…
deployment "db-check" successfully rolled out

DB_PASSWORD=change-me-please
```

읽을 수 없다던 값이 그대로 찍혔다. 규칙에 구멍이 난 것이 아니라 RBAC이 묻는 것이 거기까지다.

![개발자가 시크릿 읽기는 거절당하지만, 디플로이먼트를 만들면 kubelet이 시크릿을 읽어 파드에 넣고 그 로그를 보는 순서](/images/study-kubernetes/43-secret-by-pod-light.png)
![개발자가 시크릿 읽기는 거절당하지만, 디플로이먼트를 만들면 kubelet이 시크릿을 읽어 파드에 넣고 그 로그를 보는 순서](/images/study-kubernetes/43-secret-by-pod-dark.png)

3번에서 개발자가 보낸 요청은 디플로이먼트를 만들어 달라는 것이고, 그 권한은 있다. 거기에 적힌 시크릿을 이 사람이 읽어도 되는지는 아무도 묻지 않는다. 시크릿을 읽은 것은 5번의 kubelet이다. 파드를 띄우는 데 필요하니 kubelet에게는 그 권한이 있다. 개발자는 자기가 띄운 파드의 로그를 보았을 뿐이다.

그러니 어느 네임스페이스에 파드를 만들 수 있는 사람은 [그곳의 시크릿을 모두 볼 수 있다고](https://kubernetes.io/docs/concepts/security/rbac-good-practices/#workload-creation) 보아야 한다. 디플로이먼트든 잡이든 파드를 만드는 것이면 마찬가지다. 시크릿만이 아니라 그 네임스페이스의 볼륨도 붙일 수 있고, 다른 앱의 신분으로 파드를 띄울 수도 있다. 네임스페이스 안에 친 울타리는 낮아서, 믿고 맡길 범위는 네임스페이스로 나눠야 한다.

farm-api가 쓰는 비밀번호는 `farm`에 있어야 하므로 개발자도 볼 수 있다고 친다. 앱이 쓰지 않는 것, 이를테면 DB 관리자의 비밀번호는 다른 네임스페이스에 둔다. 더 나아가 사람에게는 `view`만 주고, 만드는 일은 Git에서 검토를 거친 매니페스트만 들어가게 하는 방법도 있다([55장](/study/kubernetes/55-gitops)). 다 보았으면 `kubectl delete deployment db-check`으로 치운다.

### 이름보다 큰 힘을 주는 권한

이름만 보아서는 크기를 모르는 권한이 더 있다. 공식 문서가 [조심하라고 꼽은 것](https://kubernetes.io/docs/concepts/security/rbac-good-practices/#privilege-escalation-risks)에서 자주 만나는 것을 추렸다.

| 권한 | 함께 따라오는 힘 |
|---|---|
| `secrets`의 `list`, `watch` | 시크릿의 값 전부 |
| `pods/exec`의 `create` | 그 파드가 쥔 비밀값과 신원 |
| `serviceaccounts/token`의 `create` | 그 계정으로 행세하기 |
| `nodes/proxy`의 `get` | 그 노드의 모든 파드에서 명령 돌리기 |
| `persistentvolumes`의 `create` | 노드의 디스크(PV에 노드의 폴더를 적을 수 있다) |
| `namespaces`의 `patch` | 네임스페이스에 걸어 둔 보안 라벨 바꾸기 |
| `escalate`, `bind`, `impersonate` | 자기에게 없는 권한 |
| `*` | 앞으로 새로 생길 종류까지 모두 |

가장 속기 쉬운 것은 `list`와 `nodes/proxy`다. `list`는 이름만 늘어놓을 것 같지만 `kubectl get secrets -o yaml`이 보내는 요청이 바로 `list`이고, 답에는 값이 다 들어 있다. `nodes/proxy`는 `get`이라 읽기 전용으로 보이지만 노드의 kubelet에게 직접 말을 거는 길이다. API 서버를 거치지 않으므로, 누가 무엇을 했는지 API 서버가 적어 두는 감사 로그에도 남지 않고 어드미션도 지나지 않은 채 파드에서 명령을 돌릴 수 있다. 지표를 모으는 도구가 이 권한을 달라고 하면 `nodes/metrics`와 `nodes/stats`로 [좁혀 준다](https://kubernetes.io/blog/2026/04/24/kubernetes-v1-36-fine-grained-kubelet-authorization-ga/).

`escalate`와 `bind`는 RBAC의 안전장치를 끄는 동사다. 원래는 롤을 만들 수 있는 사람이라도 자기에게 없는 권한을 적어 넣으면 `attempting to grant RBAC permissions not currently held`라며 거절당한다. 두 동사를 가진 사람은 이 확인을 건너뛴다.

받는 쪽을 적을 때도 조심할 것이 있다. `system:unauthenticated`에 묶으면 1절의 이름 없는 손님에게, `system:authenticated`에 묶으면 신분증이 하나라도 있는 모두에게 준 것이 된다. 파드도 신분증을 갖고 있으니 여기에 든다.

### cluster-admin은 누구에게 주나

`cluster-admin`은 API 그룹도, 종류도, 동작도 모두 `*`인 클러스터롤이다. 지금까지처럼 이 힘으로 무엇이든 하는 것은 노트북의 연습용 클러스터에서만이고, 새싹농장은 운영 클러스터에서는 사람에게도 앱에게도 주지 않기로 했다.

사람에게 주지 않는 것은 못 믿어서가 아니라 실수의 크기 때문이다. 접속한 곳을 헷갈려 운영 클러스터에 삭제 명령을 쳐도 막아 줄 문이 없다. 소라도 예외가 아니다. 그렇다고 `view`만 갖고 있으면 정작 고칠 일이 생겼을 때 손을 쓰지 못한다.

그래서 큰 힘은 아무도 로그인하지 않는 이름에 묶어 두고, 소라는 필요할 때만 3절의 `--as`로 그 이름을 [빌린다](https://kubernetes.io/docs/concepts/security/rbac-good-practices/#least-privilege). 리눅스에서 늘 root로 지내지 않고 `sudo`를 붙이는 것과 같다. 빌릴 이름을 `farm-admin`으로 정하고, 이 이름에 힘을 주는 것과 이 이름을 빌려도 된다는 허락을 따로 적는다.

```yaml
# farm-admin.yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRoleBinding
metadata:
  name: farm-admin
subjects:
  - kind: User
    name: farm-admin              # 이 이름으로는 신분증을 만들지 않는다
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: ClusterRole
  name: cluster-admin
  apiGroup: rbac.authorization.k8s.io
---
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: borrow-farm-admin
rules:
  - apiGroups: [""]
    resources: [users]
    resourceNames: [farm-admin]   # 빌려도 되는 이름
    verbs: [impersonate]          # 남의 이름 빌리기
```

소라가 로그인하는 이름에는 `view`와 `borrow-farm-admin`만 묶는다. 신분을 빌리는 일은 네임스페이스 하나에 가둘 수 없어서, 뒤의 것은 꼭 [클러스터롤바인딩](https://kubernetes.io/docs/reference/access-authn-authz/user-impersonation/)으로 묶어야 한다. 그러면 소라가 습관처럼 친 `kubectl delete`는 403으로 막히고, 끝에 `--as=farm-admin`을 붙인 것만 통한다. `resourceNames`에 없는 이름은 빌리지 못한다. 힘을 빌려 한 일도 감사 로그에는 소라의 이름과 빌린 이름이 [함께 적힌다](https://kubernetes.io/docs/reference/config-api/apiserver-audit.v1/).

이 파일은 운영 클러스터에 넣을 것이다. 연습용 클러스터에서는 소라의 파일이 이미 모든 힘을 쥐고 있어 넣어도 달라지는 것이 없다. 운영에서는 클러스터를 만들 때 나온 그런 파일을 잠가 두고 비상시에만 꺼낸다.

앱에는 더 조심한다. 설치 안내를 따라 넣다 보면 `cluster-admin`을 묶는 클러스터롤바인딩이 섞여 있는 도구가 있다. 그 파드에 구멍이 하나 나면 클러스터가 통째로 넘어간다. 넣기 전에 매니페스트에서 `cluster-admin`과 `*`를 찾아보고, 정말 쓰는 것만 남길 수 있는지 본다. 지금 누가 이 힘을 쥐고 있는지는 한 줄로 볼 수 있다.

```bash
kubectl get clusterrolebindings -o wide | grep -E 'NAME|cluster-admin'
```

```text
NAME                     ROLE                        AGE   USERS   GROUPS                   SERVICEACCOUNTS
cluster-admin            ClusterRole/cluster-admin   11h           system:masters
kubeadm:cluster-admins   ClusterRole/cluster-admin   11h           kubeadm:cluster-admins
```

처음부터 있던 두 줄뿐이다. 모르는 이름이 보이면 언제 왜 준 것인지부터 찾는다. 그 이름으로 무엇을 했는지까지 알려면 감사 로그가 있어야 하는데, 그 이야기는 [47장](/study/kubernetes/47-supply-chain-secrets)이 맡는다.

소라는 끝내 자기 파일을 보내지 않았다. 개발자는 자기 이름으로 들어와, `farm` 안에서, 맡은 일만 한다.

::: tip 핵심 정리
- 요청은 인증, 인가, 어드미션을 차례로 지난다. 401은 누구인지 모른다는 뜻이고 403은 그 사람에게 권한이 없다는 뜻이다. 읽기만 하는 요청은 어드미션을 지나지 않는다.
- 쿠버네티스에는 사용자 명단이 없다. 신분증에 적힌 이름과 그룹을 그대로 믿으므로, 나눠 준 인증서는 만료될 때까지 거둘 수 없다.
- 롤은 무엇을 할 수 있는지, 롤바인딩은 누구에게 줄지를 적는다. 되는 것만 적고, 힘이 미치는 넓이는 묶는 쪽이 정한다.
- 거절 메시지의 조각을 롤의 칸에 옮기면 모자란 규칙이 나온다. 딸린 것의 권한은 `--subresource`로 묻는다.
- 파드를 만들 수 있는 사람은 그 네임스페이스의 시크릿을 볼 수 있다. 숨길 것은 네임스페이스로 나눈다.
- `cluster-admin`은 사람에게도 앱에게도 주지 않는다. 아무도 로그인하지 않는 이름에 묶어 두고 필요할 때만 `--as`로 빌린다.
:::

## 문제로 확인하기

::: quiz 확인
개발자에게 `view`도 함께 묶어 주었다. 크론잡은 잘 보이는데 도는 시각을 바꾸려니 이렇게 막혔다. 롤에 더할 규칙은 무엇인가?

```text
Error from server (Forbidden): cronjobs.batch "field-stats" is forbidden: User "dev" cannot patch resource "cronjobs" in API group "batch" in the namespace "farm"
```

1. `apiGroups: [""]`, `resources: [cronjobs]`, `verbs: [patch]`
2. `apiGroups: [batch]`, `resources: [cronjobs]`, `verbs: [patch]`
3. `apiGroups: [batch]`, `resources: [cronjobs/patch]`, `verbs: [update]`
4. `apiGroups: [apps]`, `resources: [cronjobs]`, `verbs: ["*"]`

답: 2

메시지의 `cannot patch`가 동작, `resource "cronjobs"`가 대상이고 API 그룹은 `batch`라고 적혀 있다. 그대로 옮기면 된다. 보는 권한은 `view`가 이미 주고 있다.

API 그룹이 다르면 같은 이름을 적어도 듣지 않는다. 빈 글자는 파드나 서비스처럼 `apiVersion`이 `v1`인 것에 쓰고, 크론잡의 `apiVersion`은 `batch/v1`이다. 4번은 API 그룹이 틀린 데다, 맞게 고친다고 해도 지우는 권한까지 함께 준다.
:::

::: quiz 확인
일을 도우러 온 사람들의 그룹에 다음을 넣었다. 이 그룹의 사람이 할 수 있는 일은 무엇인가?

```yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: helper-view
  namespace: farm
subjects:
  - kind: Group
    name: helpers
    apiGroup: rbac.authorization.k8s.io
roleRef:
  kind: ClusterRole
  name: view
  apiGroup: rbac.authorization.k8s.io
```

1. 모든 네임스페이스의 파드 목록 보기
2. `farm`에 든 시크릿의 값 보기
3. `farm`에 뜬 파드의 로그 보기
4. 노드의 목록 보기

답: 3

가리키는 것은 클러스터롤이지만 묶은 것이 롤바인딩이라 힘은 `farm` 안에만 미친다. 그래서 다른 네임스페이스도, 네임스페이스에 들지 않는 노드도 볼 수 없다. 모든 네임스페이스를 보게 하려면 클러스터롤바인딩으로 묶어야 한다.

`view`에는 파드와 로그 읽기가 들어 있지만 시크릿은 빠져 있다. 시크릿을 읽을 수 있으면 거기에 든 비밀값으로 더 큰 힘을 얻을 수 있기 때문이다.
:::

::: quiz 확인
배포를 돌리는 도구의 계정에 아래 권한만 주었다. 시크릿 읽기는 일부러 뺐다. 이 계정이 새어 나갔을 때 `farm`의 시크릿 `farm-db`는 어떻게 되는가?

```yaml
rules:
  - apiGroups: [batch]
    resources: [jobs]
    verbs: [create]
  - apiGroups: [""]
    resources: [pods, pods/log]
    verbs: [get, list]
```

1. `secrets`가 규칙에 없으므로 값을 알아낼 수 없다
2. `farm-db`를 환경 변수로 넣은 잡을 띄우고 로그를 읽으면 값이 보인다
3. 잡을 만들 때 API 서버가 시크릿 권한까지 확인해 거절한다
4. 파드를 직접 만들 권한이 없으므로 시크릿을 쓰는 파드는 뜨지 않는다

답: 2

잡을 만들면 잡 컨트롤러가 파드를 만들고, kubelet이 그 파드에 적힌 시크릿을 읽어 넣어 준다. 두 일 모두 이 계정의 권한으로 하는 것이 아니어서 막히지 않는다. 로그까지 읽을 수 있으니 값이 그대로 드러난다.

API 서버는 잡을 만들어도 되는 계정인지만 본다. 그 안에 적힌 시크릿을 읽어도 되는지는 확인하지 않는다. 디플로이먼트든 잡이든 파드를 만들어 내는 것이면 같은 힘을 갖는다.
:::

## 다음 챕터

[파드의 신원: 서비스 어카운트](/study/kubernetes/44-service-accounts)에서는 사람이 아니라 파드가 API 서버에 말을 걸 때를 본다. 파드는 누구로 보이는지, 그 신분증이 어디서 와서 언제 못 쓰게 되는지 토큰을 열어 확인한다.
