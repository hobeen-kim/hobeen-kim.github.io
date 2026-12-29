---
title: "여러 팀, 여러 클러스터"
description: "통계 팀이 생겨 클러스터 하나를 나눠 쓰게 된 날에서 시작한다. 네임스페이스에 네 가지 울타리를 치고 팀이 그것을 지울 수 있는지 시험한 다음, 클러스터를 나눠야 할 때와 여러 개를 다루는 법을 본다."
date: 2026-12-24
tags: [쿠버네티스, 멀티테넌시, 네임스페이스, 할당량, 가상 클러스터, 멀티클러스터]
prev: /study/kubernetes/60-service-mesh
next: /study/kubernetes/62-capstone
---

# 여러 팀, 여러 클러스터

## 면접 질문

::: details Q1. (기본) 네임스페이스로 팀을 나누면 서로 격리되는가?
이름만 나뉜다. 팀마다 같은 이름의 오브젝트를 가질 수 있을 뿐, 파드끼리는 그대로 닿고 노드의 자원도 함께 쓴다. 그래서 네임스페이스마다 울타리 넷을 함께 친다. 남의 방에 손대지 못하게 하는 RBAC, 자원을 다 잡지 못하게 하는 ResourceQuota, 길을 막는 네트워크 폴리시, 위험한 파드를 거르는 파드 보안 라벨이다.
:::

::: details Q2. (기본) 울타리를 쳤는데도 네임스페이스로는 나눌 수 없는 것이 무엇인가?
셋이다. CRD나 스토리지클래스처럼 클러스터에 하나뿐인 오브젝트, 여러 팀의 파드가 함께 앉는 노드와 커널, 모두가 부르는 API 서버와 etcd다. 그래서 팀마다 다른 판의 오퍼레이터가 필요하거나, 서로 믿지 못하는 코드를 돌리거나, 판을 따로 올려야 하면 네임스페이스만으로는 모자란다.
:::

::: details Q3. (심화) 팀에게 네임스페이스의 `admin` 롤을 주었다. 그 팀이 걷어 낼 수 있는 울타리는 무엇인가?
네트워크 폴리시다. `admin`은 할당량과 LimitRange를 보기만 하고 네임스페이스의 라벨도 고치지 못하지만, 네트워크 폴리시는 만들고 지울 수 있다. 지우기만 막아서도 안 된다. 폴리시는 여는 규칙의 합이라, 다 열어 주는 것을 하나 더하면 길이 열린다. 지킬 대상이 있는 쪽 네임스페이스에서 들어오는 길을 막고, 팀의 방에서는 어드미션 정책으로 폴리시를 만들고 고치고 지우는 일을 모두 막는다.
:::

::: details Q4. (심화) 팀마다 클러스터를 하나씩 주는 것과 클러스터 하나를 나눠 쓰는 것 가운데 무엇을 고르겠는가?
클러스터 하나를 네임스페이스로 나누는 데서 시작한다. 클러스터는 하나 늘 때마다 컨트롤 플레인과 로드밸런서 값이 붙고, 애드온과 판 올리기도 한 벌씩 더 돌봐야 하기 때문이다. 나누는 것은 까닭이 있을 때다. 시험과 운영을 가를 때, 서로 믿지 못하는 코드를 돌릴 때, 자료를 둘 지역이 정해져 있을 때, 한쪽의 사고가 다른 쪽까지 번지면 안 될 때다. CRD만 따로 쓰면 되는 정도라면 가운데 길로 가상 클러스터가 있다.
:::

::: info 학습 목표
- 네임스페이스에 권한, 할당량, 네트워크 폴리시, 파드 보안을 묶어 팀의 방을 만들 수 있다.
- 팀의 권한으로 어느 울타리를 걷어 낼 수 있는지 확인하고, 막는 정책을 적을 수 있다.
- 네임스페이스로 나눌 수 없는 것 세 가지를 예를 들어 설명할 수 있다.
- 네임스페이스, 가상 클러스터, 클러스터 가운데 하나를 까닭을 대며 고를 수 있다.
- 클러스터가 둘이 됐을 때 접속, 배포, 네트워크에서 달라지는 것을 설명할 수 있다.
:::

::: tip 시작하기 전에
울타리마다의 자세한 이야기는 앞의 장에 있다. 할당량은 [25장](/study/kubernetes/25-requests-limits), 네트워크 폴리시는 [38장](/study/kubernetes/38-network-policy), 권한은 [43장](/study/kubernetes/43-auth-rbac), 파드 보안은 [45장](/study/kubernetes/45-pod-security)이다. 1절과 2절은 `farm`에 farm-api가 떠 있는 kind에서 실제로 돌렸다. 가상 클러스터와 4절의 도구는 깔아 보지 않았고 공식 문서의 모양을 따랐다.
:::

새싹농장에 통계 팀이 생겼다. `field-stats`를 넘겨받아 밭마다 거둘 양을 어림하는 일을 맡았다. 처음에는 `farm` 네임스페이스를 함께 썼다. 그러다 모종 철의 어느 아침, 통계 팀이 시험 삼아 띄운 배치가 CPU 요청을 크게 잡는 바람에 farm-api가 늘어날 자리를 찾지 못했다. 며칠 뒤에는 통계 팀이 자기 것을 치우다가 `farm-config`까지 지웠다. 나쁜 뜻은 없었다. 한 방을 쓰면서 무엇이 누구의 것인지 정해 두지 않았을 뿐이다.

소라에게는 길이 셋 있다. 클러스터 안에 방을 따로 내주거나, 클러스터를 하나 더 세우거나, 그 사이의 어딘가를 고르는 것이다. 돈이 가장 덜 드는 첫째부터 해 보고, 어디서 모자라는지 본다.

## 1. 방을 나눠 주기: 네 가지 울타리

12장에서 앱을 둘 방으로 `farm`을 만들었듯이, 통계 팀에게 `stats`라는 네임스페이스를 내준다. 이렇게 클러스터 하나를 나눠 쓰는 팀이나 손님 하나하나를 **테넌트**(tenant)라고 한다. 한 건물에 세 든 사람을 부르는 말이다. 다음 팀이 올 때도 쓰게 파일로 적는다.

```yaml
# stats-team.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: stats
  labels:
    tenant: stats            # 누구에게 내준 방인지
```

방을 만들고, 통계 팀의 파드인 셈 치고 `probe`를 하나 띄운다. 그리고 옆방의 farm-api를 불러 본다. 서비스 이름 뒤에 `.farm`을 붙이면 다른 네임스페이스에서도 찾는다([35장](/study/kubernetes/35-cluster-dns)).

```bash
kubectl apply -f stats-team.yaml
kubectl -n stats run probe --image=busybox:1.37 --command -- sleep infinity
kubectl -n stats wait --for=condition=Ready pod/probe
kubectl -n stats exec probe -- wget -qO- -T 3 http://farm-api.farm/fields
```

```text
namespace/stats created
pod/probe created
pod/probe condition met
[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
```

[14장](/study/kubernetes/14-objects-manifests)에서 본 대로, 방을 나눠도 답이 온다. 38장의 네트워크 폴리시를 `farm`에 그대로 두었다면 여기서 벌써 막히지만, 그것이 없으면 이렇게 열려 있다. 네임스페이스는 이름을 나눌 뿐 벽이 아니어서 길도, 노드의 자원도 그대로 함께 쓴다. 벽은 따로 세워야 하는데, 재료는 앞의 장들에서 이미 다 배웠다.

![통계 팀이 다른 방의 오브젝트, 노드의 자원, 옆방의 파드, 노드 자체에 손대려는 것을 네 울타리가 하나씩 막는 모습](/images/study-kubernetes/61-fences-light.png)
![통계 팀이 다른 방의 오브젝트, 노드의 자원, 옆방의 파드, 노드 자체에 손대려는 것을 네 울타리가 하나씩 막는 모습](/images/study-kubernetes/61-fences-dark.png)

네 울타리는 저마다 막는 것이 달라서, 하나라도 빠지면 그 줄은 뚫린다. 권한과 할당량과 파드 보안은 API 서버가 요청을 받을 때 가려내고, 네트워크 폴리시는 노드의 CNI가 지킨다. 그림의 위에서부터 `stats-team.yaml`에 이어 적는다. 기본 네임스페이스는 `farm`이니 이 파일에는 `namespace`를 빠짐없이 적는다.

첫째는 권한이다. 통계 팀의 그룹에 `admin` 롤을 묶되, 롤바인딩을 `stats`에 두어 이 방에서만 통하게 한다. `admin`은 네임스페이스 하나를 통째로 맡길 때 쓰라고 쿠버네티스가 처음부터 넣어 둔 롤이다.

```yaml
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: stats-team
  namespace: stats           # 이 방 안에서만
subjects:
  - apiGroup: rbac.authorization.k8s.io
    kind: Group
    name: stats-team
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: ClusterRole
  name: admin
```

둘째는 할당량이다. 방 안의 파드가 잡을 수 있는 자원 요청의 합에 천장을 둔다. 지난번처럼 배치 하나가 노드를 다 차지하는 일은 여기서 멈춘다. 그런데 할당량이 걸린 방에는 요청과 한도를 적지 않은 파드가 들어가지 못한다. 그래서 25장에서처럼 기본값을 채워 주는 LimitRange도 함께 둔다.

```yaml
---
apiVersion: v1
kind: ResourceQuota
metadata:
  name: stats-team
  namespace: stats
spec:
  hard:
    requests.cpu: "2"
    requests.memory: 2Gi
    limits.memory: 4Gi
    pods: "20"
---
apiVersion: v1
kind: LimitRange             # 숫자를 적지 않은 파드에 채워 줄 값
metadata:
  name: stats-team
  namespace: stats
spec:
  limits:
    - type: Container
      defaultRequest: {cpu: 50m, memory: 64Mi}
      default: {memory: 64Mi}
```

셋째는 네트워크 폴리시다. 같은 방의 파드끼리와 이름을 찾는 DNS만 열고 나머지는 모두 막는다.

```yaml
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: stats-only
  namespace: stats
spec:
  podSelector: {}
  policyTypes: [Ingress, Egress]
  ingress:
    - from:
        - podSelector: {}    # 같은 방의 파드
  egress:
    - to:
        - podSelector: {}
    - to:                    # DNS
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
      ports:
        - {protocol: UDP, port: 53}
        - {protocol: TCP, port: 53}
```

넷째인 파드 보안은 라벨 한 줄이다. 맨 위 네임스페이스의 `labels`에 `pod-security.kubernetes.io/enforce: restricted`를 더한다. 다 적었으면 파일을 다시 넣고 farm-api를 또 불러 본다.

```bash
kubectl apply -f stats-team.yaml
kubectl -n stats exec probe -- wget -qO- -T 3 http://farm-api.farm/fields
```

```text
Warning: existing pods in namespace "stats" violate the new PodSecurity enforce level "restricted:latest"
Warning: probe: allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
namespace/stats configured
rolebinding.rbac.authorization.k8s.io/stats-team created
resourcequota/stats-team created
limitrange/stats-team created
networkpolicy.networking.k8s.io/stats-only created

wget: download timed out
…
```

이번에는 막혔다. 앞의 경고는 45장에서 본 그대로다. 떠 있던 `probe`는 쫓겨나지 않고, 새로 만드는 파드부터 걸린다. 이제 파일 하나에 방 하나가 다 적혀 있으니, 다음 팀이 오면 이름만 바꿔 한 벌 더 넣으면 된다.

### 그 울타리를 팀이 지울 수 있나

방의 열쇠를 넘겨주었으니 팀이 무엇까지 할 수 있는지도 봐야 한다. 43장처럼 `--as`로 통계 팀원의 신분을 빌려, 이 방에서 할 수 있는 일을 모두 묻는다. 길게 나오는 답에서 울타리와 관계있는 줄만 남겼다.

```bash
kubectl auth can-i --list -n stats --as=stats-dev --as-group=stats-team
```

```text
Resources                           …   Verbs
…
networkpolicies.networking.k8s.io   …   [create delete deletecollection patch update get list watch]
…
limitranges                         …   [get list watch]
…
namespaces                          …   [get list watch]
…
resourcequotas                      …   [get list watch]
…
```

할당량은 보기만 할 수 있다. 네임스페이스도 보기만 할 수 있으니 파드 보안 라벨을 떼지 못한다. 그런데 네트워크 폴리시에는 `delete`가 있다. `admin`보다 좁은 `edit`를 주어도 이 줄은 같다. 정말 지워지는지 팀원이 되어 해 본다.

```bash
kubectl delete networkpolicy stats-only -n stats --as=stats-dev --as-group=stats-team
kubectl -n stats exec probe -- wget -qO- -T 3 http://farm-api.farm/fields
```

```text
networkpolicy.networking.k8s.io "stats-only" deleted from stats namespace

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
```

울타리 하나를 방 주인이 스스로 걷어 냈고, 길은 다시 열렸다. 나쁜 뜻이 없어도 일어나는 일이다. 배치가 바깥의 날씨 API에 닿지 않아 답답하면, 까닭을 찾기 전에 막는 것부터 지우기 쉽다.

farm-api만 지키려는 것이라면 답은 어렵지 않다. 38장처럼 `farm` 쪽에 들어오는 길을 막는 폴리시를 둔다. 그 방에는 통계 팀의 권한이 없으니 지울 수 없다. 지킬 것이 있는 쪽에 문을 다는 것이 먼저이고, 남의 방에 세운 울타리는 덤이다. 하지만 `stats`에서 인터넷으로 나가는 길처럼 그 방에서만 막을 수 있는 것도 있다.

그럴 때 지우는 것만 막아서는 모자란다. 네트워크 폴리시에는 여는 규칙만 있고, 여럿이면 합쳐진다. `stats-only`를 그대로 둔 채 다 열어 주는 폴리시를 하나 더 넣어도 길은 열린다. 그러니 팀에게 내준 방에서는 네트워크 폴리시를 만들고 고치고 지우는 일을 모두 운영 담당만 하게 한다. 롤에는 `admin`에서 하나만 빼는 문법이 없다. 나머지 수십 줄을 옮겨 적는 대신 [46장](/study/kubernetes/46-admission-policy)의 ValidatingAdmissionPolicy로 막는다.

```yaml
# keep-fences.yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: keep-fences
spec:
  matchConstraints:
    resourceRules:
      - apiGroups: [networking.k8s.io]
        apiVersions: [v1]
        resources: [networkpolicies]
        operations: [CREATE, UPDATE, DELETE]
  validations:
    - expression: >-
        request.userInfo.username == 'farm-admin' ||
        request.userInfo.groups.exists(g,
          g in ['kubeadm:cluster-admins', 'system:serviceaccounts:kube-system'])
      message: 네트워크 폴리시는 운영 담당이 넣는다
```

요청한 쪽이 셋 가운데 하나일 때만 통과시킨다. 첫째인 `farm-admin`은 43장에서 큰 힘을 묶어 둔 이름이다. 운영 클러스터의 소라는 고칠 일이 있을 때 `--as=farm-admin`으로 이 이름을 빌린다. 그때 정책이 보는 것은 빌린 이름뿐이고 소라의 이름과 그룹은 없다. 그래서 이 줄을 빼고 해 보니 `--as=farm-admin`을 붙인 요청까지 거절당했다.

둘째인 `kubeadm:cluster-admins`는 연습용 클러스터의 kubectl이 속한 그룹이다. 자기 것이 무엇인지는 `kubectl auth whoami`로 확인해 적는다. 셋째는 네임스페이스를 지울 때 그 안을 치우는 컨트롤러의 그룹이다. 빼먹으면 방을 지우라고 해도 폴리시가 남아, 14장에서 본 `Terminating`에 걸린다.

"통계 팀이면 거절"이라고 적으면 짧을 텐데 그러지 않은 데는 까닭이 있다. `admin`은 서비스 어카운트를 만들어 자기와 같은 권한을 줄 수 있다. 팀의 이름만 막으면 그쪽으로 돌아갈 수 있으니, 들여보낼 쪽을 적는다. [55장](/study/kubernetes/55-gitops)의 Argo CD로 울타리를 넣기로 했다면 그 서비스 어카운트의 그룹인 `system:serviceaccounts:argocd`도 여기에 더한다.

이 정책을 `tenant` 라벨이 달린 방에만 건다. 앞에서 적어 둔 라벨이 여기서 쓰인다.

```yaml
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: keep-fences
spec:
  policyName: keep-fences
  validationActions: [Deny]
  matchResources:
    namespaceSelector:
      matchExpressions:
        - {key: tenant, operator: Exists}
```

두 파일을 넣어 울타리를 되살리고, 다시 팀원이 되어 지워 본다. 정책은 넣고 나서 1초쯤 지나야 듣기 시작하므로 잠깐 쉬었다가 지운다.

```bash
kubectl apply -f stats-team.yaml -f keep-fences.yaml
sleep 5
kubectl delete networkpolicy stats-only -n stats --as=stats-dev --as-group=stats-team
```

```text
…
networkpolicy.networking.k8s.io/stats-only created
validatingadmissionpolicy.admissionregistration.k8s.io/keep-fences created
validatingadmissionpolicybinding.admissionregistration.k8s.io/keep-fences created

The networkpolicies "stats-only" is invalid: : ValidatingAdmissionPolicy 'keep-fences' with binding 'keep-fences' denied request: 네트워크 폴리시는 운영 담당이 넣는다
```

이번에는 막혔다. 그런데 통계 팀이 지울 수 있는지 `kubectl auth can-i`로 물으면 여전히 `yes`라고 답한다. 43장에서 본 세 문 가운데 권한을 보는 둘째 문에만 묻는 명령인데, 정책은 셋째 문인 어드미션에서 막기 때문이다. 권한 목록만 훑어서는 이 울타리가 보이지 않으니, `stats-team.yaml` 옆에 함께 둔다.

이제 바깥으로 나가는 길이 필요하면 통계 팀이 소라에게 말한다. CNI가 받쳐 준다면 네임스페이스의 폴리시보다 먼저 보는 [ClusterNetworkPolicy](https://network-policy-api.sigs.k8s.io/)로 같은 일을 할 수도 있다. 아직 베타다. 팀이 많아져 방을 묶어 다뤄야 하면 [Capsule](https://projectcapsule.dev/) 같은 도구가 이런 파일을 대신 만들어 준다. 옛 글에 자주 나오는 HNC는 [2025년에 보관되어](https://github.com/kubernetes-retired/hierarchical-namespaces) 새로 쓰지 않는다.

## 2. 네임스페이스로 나눌 수 없는 것

방을 아무리 잘 나눠도 건물은 하나라서, 함께 쓸 수밖에 없는 것이 셋 있다. 첫째는 어느 방에도 들지 않는 오브젝트다. 통계 팀이 [58장](/study/kubernetes/58-crd)의 `FieldReport`에 칸을 더해 자기들이 쓸 CRD로 넣으려 하자 이런 답이 왔다.

```text
Error from server (Forbidden): … customresourcedefinitions.apiextensions.k8s.io is forbidden: User "stats-dev" cannot create resource "customresourcedefinitions" in API group "apiextensions.k8s.io" at the cluster scope
```

까닭은 끝의 `at the cluster scope`에 있다. CRD는 방 안에 두는 것이 아니라 클러스터에 통째로 하나인 것이라, 방 하나를 맡은 권한으로는 손댈 수 없다. 이런 종류가 얼마나 되는지 세어 본다.

```bash
kubectl api-resources --namespaced=false -o name | wc -l
```

```text
38
```

서른여덟 가지다. 앞의 장에서 무엇을 깔아 두었는지에 따라 한둘 다르게 나온다. 네임스페이스와 노드와 PV 말고도 스토리지클래스, 클러스터롤, 우선순위 클래스가 모두 여기에 든다. 1절에서 넣은 정책도 그렇다. 덕분에 통계 팀이 정책을 걷어 낼 수 없었는데, 같은 까닭으로 자기 CRD도 넣지 못한다.

소라가 대신 넣어 줄 수는 있다. 하지만 이름이 같은 CRD는 하나뿐이라, `farm`이 쓰는 것과 통계 팀이 바라는 것이 다르면 둘 다 들어줄 수 없다. 오퍼레이터도 CRD를 함께 쓰므로 한 클러스터에 두 판을 나란히 두기 어렵다.

둘째는 노드다. 파드는 방이 아니라 노드에 앉고, 스케줄러는 자리를 고를 때 네임스페이스를 보지 않는다. 노드 하나에 누가 앉아 있는지 보자.

```bash
kubectl get pods -A -o wide --field-selector spec.nodeName=saessak-worker2
```

```text
NAMESPACE     NAME                        …   NODE
farm          farm-api-7c4bc7b8d4-cwbqv   …   saessak-worker2
kube-system   kindnet-v2tcw               …   saessak-worker2
kube-system   kube-proxy-gnvd6            …   saessak-worker2
stats         probe                       …   saessak-worker2
```

세 방의 파드가 한 노드에 섞여 있다. 할당량은 CPU와 메모리의 요청을 막을 뿐이라, 디스크를 쉬지 않고 읽는 이웃까지 막아 주지는 못한다. 커널도 함께 쓴다. 컨테이너를 뚫고 노드로 나온 코드라면 옆 파드의 것에도 손이 닿는다.

팀마다 노드를 따로 주려면 [27장](/study/kubernetes/27-taints-spread)의 테인트를 쓴다. 다만 톨러레이션은 파드를 적는 사람이 붙이는 것이라, 남의 노드를 견디겠다고 적는 것까지 정책으로 막아야 나뉜다. 커널까지 따로 주려면 [10장](/study/kubernetes/10-container-runtime)에서 본 gVisor나 Kata를 쓴다.

셋째는 컨트롤 플레인이다. 모든 팀이 같은 API 서버를 부른다. 통계 팀의 스크립트가 1초에 수백 번씩 목록을 물어도 다른 팀의 요청이 밀리지 않도록, API 서버는 [부르는 사람마다 줄을 나눠 세운다](https://kubernetes.io/docs/concepts/cluster-administration/flow-control/). 따로 켜지 않아도 돌고 있는 장치다. 컨피그맵을 10만 개 만들어 etcd를 채우는 것은 줄 세우기로 막지 못하니, 할당량에 [`count/configmaps`](https://kubernetes.io/docs/concepts/policy/resource-quotas/#quota-on-object-count)처럼 개수도 적어 둔다. 그래도 판을 올리는 날은 하나다. 통계 팀이 아직 준비가 안 됐다고 해도, 클러스터를 올리면 모두 함께 올라간다.

실습은 여기까지다. 방을 지우면 그 안의 울타리와 파드가 함께 사라지고, 방 밖에 있는 정책은 따로 지워야 한다.

```bash
kubectl delete namespace stats
kubectl delete -f keep-fences.yaml
```

## 3. 클러스터를 나눌 때

팀마다 클러스터를 하나씩 주면 나눌 수 없던 셋이 한꺼번에 풀린다. 그 대신 [52장](/study/kubernetes/52-managed-kubernetes)에서 셈한 값이 클러스터마다 붙는다. 노드를 한 대도 세우기 전에 컨트롤 플레인, NAT 게이트웨이, 로드밸런서, 공인 주소로 한 달 $143쯤이 나간다. 애드온과 지표를 모으는 곳도 한 벌씩 더 돌봐야 하고, [49장](/study/kubernetes/49-upgrade-drain)의 판 올리기는 클러스터 수만큼 되풀이한다. 한쪽의 노드가 놀고 있어도 다른 클러스터의 파드는 그 자리에 앉지 못한다.

그래서 팀이 다르다는 것만으로는 나누지 않는다. 나눌 만한 까닭은 넷이다.

- 시험과 운영을 가른다. 클러스터 전체에 걸리는 것은 먼저 해 볼 곳이 있어야 한다. 46장의 웹훅 하나를 잘못 넣으면 그 클러스터의 모든 배포가 멈춘다.
- 서로 믿지 못하는 사이다. 손님이 올린 코드를 돌려 준다면 커널을 함께 쓰는 것부터가 위험하다.
- 지역이 정해져 있다. 자료를 그 나라 안에 두라는 규정이 있거나, 먼 곳의 손님 가까이에 앱을 둬야 한다.
- 함께 무너지면 안 된다. 한 클러스터에서 난 사고가 다른 쪽까지 멈추게 해서는 안 되는 일이 있다.

새싹농장에 해당하는 것은 첫째뿐이다. 지금까지 시험용은 운영 클러스터의 `farm-test` 방에 있었고, [51장](/study/kubernetes/51-certificates-access)의 시연용 클러스터는 손님에게 보여 줄 것이라 망가뜨릴 수 없다. 소라는 시험 클러스터를 새로 세워 시험용을 그리로 옮기고, 통계 팀은 운영 클러스터의 방 하나로 받기로 했다. 49장의 판 올리기도 이제 시험 클러스터에서 먼저 해 볼 수 있다.

### 가운데 길: 가상 클러스터

통계 팀이 자기 CRD를 꼭 써야 하는데 클러스터를 새로 세울 만큼은 아니라면, 가운데 길이 있다. 노드는 함께 쓰고 컨트롤 플레인만 팀마다 하나씩 주는 것이다. 이렇게 만든 것을 **가상 클러스터**(virtual cluster)라고 하고, [vCluster](https://www.vcluster.com/docs/vcluster/overview/what-is-vcluster)가 널리 쓰인다. 통계 팀의 컨트롤 플레인은 바깥 클러스터의 네임스페이스 하나에서 파드로 돈다. 팀의 kubectl은 그 안의 API 서버에 붙으므로 CRD도 네임스페이스도 마음대로 만든다. 거기에 만든 파드는 바깥 API 서버로 넘어가 함께 쓰는 노드에서 돈다.

![네임스페이스, 가상 클러스터, 클러스터로 나눌 때 API 서버와 노드를 함께 쓰는지 따로 쓰는지 견준 그림](/images/study-kubernetes/61-three-ways-light.png)
![네임스페이스, 가상 클러스터, 클러스터로 나눌 때 API 서버와 노드를 함께 쓰는지 따로 쓰는지 견준 그림](/images/study-kubernetes/61-three-ways-dark.png)

왼쪽에서 오른쪽으로 갈수록 함께 쓰는 것이 준다. 가운데의 가상 클러스터는 컨트롤 플레인까지만 나뉘고 노드와 커널은 함께 쓴다. 그래서 한 회사의 팀끼리 나눌 때는 좋지만, 서로 믿지 못하는 사이를 가르는 벽으로는 쓰지 않는다. vCluster의 문서도 노드를 함께 쓰는 방식은 믿지 못하는 테넌트를 막는 경계가 아니라고 적는다. 노드까지 따로 붙이는 방식도 있지만 라이선스가 있어야 한다.

| 나누는 방법 | CRD와 판 | 노드와 커널 | 팀마다 더 드는 것 |
|---|---|---|---|
| 네임스페이스 | 함께 | 함께 | 거의 없다 |
| 가상 클러스터 | 따로 | 함께 | 작은 컨트롤 플레인 |
| 클러스터 | 따로 | 따로 | 한 벌 전부 |

고르는 순서도 이 표의 위에서 아래다. 네임스페이스로 시작하고, CRD나 판이 부딪히면 가상 클러스터를, 노드와 커널까지 갈라야 하면 클러스터를 본다. 새싹농장의 시험 클러스터는 맨 아래 줄이다. 판 올리기를 먼저 겪어 볼 곳이라 컨트롤 플레인부터 따로여야 한다.

## 4. 여러 클러스터 다루기

운영과 시험, 둘로 나눈 순간 늘 하던 일 셋이 달라진다. 들어가는 일, 앱을 올리는 일, 서로 닿는 일이다.

![Git 저장소 하나를 두 클러스터가 저마다 당겨 가고, 손님은 DNS를 거쳐 운영 클러스터로 들어오는 모습](/images/study-kubernetes/61-two-clusters-light.png)
![Git 저장소 하나를 두 클러스터가 저마다 당겨 가고, 손님은 DNS를 거쳐 운영 클러스터로 들어오는 모습](/images/study-kubernetes/61-two-clusters-dark.png)

### 접속: 엉뚱한 곳에 치지 않기

kubeconfig의 문맥이 둘이 된다. 시험 클러스터인 줄 알고 친 `kubectl delete`가 운영에서 돌 수 있다는 뜻이다. 다행히 운영의 소라는 51장부터 평소에 `view`만 갖고 있어서, 습관처럼 친 명령은 권한에서 막힌다. 무서운 것은 `--as=farm-admin`을 붙인 명령이다. 이것은 1절의 울타리도 막아 주지 않는다. 그런 명령에는 [15장](/study/kubernetes/15-kubectl-apply)처럼 `--context=saessak-prod`를 함께 적어, 어디에 치는지 눈으로 보고 친다. 바꾸는 일 자체도 되도록 사람의 손 대신 55장처럼 Git을 거치게 한다.

### 배포: 같은 것을 여러 곳에

그림처럼 클러스터마다 Argo CD를 두고 같은 저장소를 저마다 당겨 가게 하면, 두 곳의 차이는 저장소의 폴더 둘로 드러난다([54장](/study/kubernetes/54-kustomize)). 클러스터가 열 개쯤으로 늘면 Argo CD 하나가 모두를 맡게 할 수도 있다. ApplicationSet은 등록된 클러스터의 목록에서 앱을 [하나씩 찍어 낸다](https://argo-cd.readthedocs.io/en/stable/operator-manual/applicationset/Generators-Cluster/).

```yaml
apiVersion: argoproj.io/v1alpha1
kind: ApplicationSet
metadata:
  name: farm
  namespace: argocd
spec:
  goTemplate: true
  generators:
    - clusters:
        selector:
          matchLabels:
            env: prod               # 이 라벨이 붙은 클러스터마다
  template:
    metadata:
      name: 'farm-{{.name}}'        # 앱을 하나씩 만든다
    spec:
      project: default
      source:
        repoURL: https://git.saessak.example/farm/deploy.git
        targetRevision: main
        path: overlays/prod
      destination:
        server: '{{.server}}'
        namespace: farm
      syncPolicy:
        automated: {}               # 만들어지면 곧바로 맞춘다
```

새 클러스터에 `env: prod` 라벨을 달아 등록하면 앱이 저절로 그리로도 간다. 편한 만큼 조심할 것도 있다. 이 Argo CD 하나가 모든 클러스터의 열쇠를 쥐게 되므로, 뚫리면 모두 뚫린다. 클러스터마다 하나씩 두는 그림의 방식은 열쇠를 한곳에 모으지 않는다.

### 네트워크: 되도록 건너지 않게

두 클러스터의 파드는 서로를 모른다. 서비스의 이름도 ClusterIP도 자기 클러스터 안에서만 통한다. 같은 앱을 두 클러스터에 띄워 손님을 나눠 받을 때도, DNS가 손님을 한쪽으로 보내고 그 요청은 들어온 클러스터 안에서 끝나게 하는 것이 가장 쉽다.

꼭 건너야 한다면 [다중 클러스터 서비스 API](https://github.com/kubernetes/enhancements/tree/master/keps/sig-multicluster/1645-multi-cluster-services-api)(MCS API)라는 규격이 있다. 내줄 서비스와 이름이 같은 `ServiceExport`를 만들면, `farm` 네임스페이스가 있는 다른 클러스터에서 `farm-api.farm.svc.clusterset.local`이라는 이름으로 부를 수 있다. 규격일 뿐이라 Cilium이나 Submariner처럼 이것을 구현한 도구를 두 클러스터에 깔아야 한다.

```yaml
apiVersion: multicluster.x-k8s.io/v1beta1
kind: ServiceExport
metadata:
  name: farm-api                    # 내줄 서비스와 같은 이름
  namespace: farm
```

앱보다 어려운 것은 자료다. farm-api는 두 곳에 띄우면 그만이지만, 손님이 어느 쪽으로 들어오든 작업 기록은 한곳에 적혀야 한다. [42장](/study/kubernetes/42-database-on-k8s)의 권고대로 데이터베이스를 클러스터 밖의 관리형으로 두었다면, 손님을 나눠 받는 클러스터들이 같은 곳을 보면 된다. 시험 클러스터에는 시험용을 따로 준다. 지역까지 나누면 그때부터는 데이터베이스를 어떻게 [복제하느냐](/study/database/55-replication)의 문제가 된다.

### 일마다 다른 도구

여러 클러스터를 다룬다는 도구는 이름이 많아 헷갈린다. 하려는 일로 나누어 보면 찾아볼 이름이 하나둘로 줄어든다.

| 하려는 일 | 도구 |
|---|---|
| 클러스터를 매니페스트로 만들고 올리기 | Cluster API |
| 같은 앱을 여러 클러스터에 올리기 | Argo CD ApplicationSet, Flux |
| 파드를 여러 클러스터에 나눠 놓기 | Karmada |
| 배치를 줄 세워 빈 클러스터로 보내기 | Kueue(MultiKueue) |
| 클러스터를 등록하고 정책을 맞추기 | Open Cluster Management |
| 서비스를 클러스터 너머로 잇기 | Cilium, Submariner |

여러 클러스터를 하나처럼 묶는다던 KubeFed도 옛 글에 자주 나오지만 [2023년에 보관되었다](https://github.com/kubernetes-retired/kubefed). 그 일을 이어받은 것이 [Karmada](https://karmada.io/)다. 운영과 시험, 둘을 돌보는 새싹농장은 아직 이 표에서 고를 것이 없다. Git 저장소 하나와 클러스터마다 하나씩 둔 Argo CD, 문맥 둘이면 된다.

::: tip 핵심 정리
- 네임스페이스는 이름만 나눈다. 팀에게 내줄 때는 권한, 할당량, 네트워크 폴리시, 파드 보안의 네 울타리를 함께 친다.
- 네임스페이스의 `admin`과 `edit`는 네트워크 폴리시를 지우고 만들 수 있다. 지킬 것이 있는 쪽에 문을 달고, 팀의 방에서는 어드미션 정책으로 막는다.
- CRD 같은 클러스터 전체의 오브젝트, 노드와 커널, 컨트롤 플레인은 네임스페이스로 나눌 수 없다.
- 클러스터는 까닭이 있을 때 나눈다. 시험과 운영, 믿지 못하는 사이, 정해진 지역, 함께 무너지면 안 되는 것이다. CRD만 부딪히면 가상 클러스터가 있다.
- 클러스터가 여럿이면 바꾸는 일은 Git 하나로 모으고, 요청은 들어온 클러스터 안에서 끝나게 한다.
:::

## 문제로 확인하기

::: quiz 확인
소라가 급하게 정책을 넣느라 `keep-fences.yaml`의 `operations`에 `DELETE` 하나만 적었다. `stats`에는 `stats-only` 폴리시가 있다. 이때 통계 팀원이 아래 매니페스트를 넣으면 어떻게 되는가?

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: open
  namespace: stats
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
    - {}
```

1. 정책이 막아 만들어지지 않는다
2. 만들어지고, `stats`의 파드가 밖으로 나가는 길이 모두 열린다
3. 만들어지지만, 먼저 있던 `stats-only`가 이겨 길은 닫힌 채다
4. 만들어지고, `stats-only`가 저절로 지워진다

답: 2

네트워크 폴리시에는 막는 규칙이 없다. 파드 하나에 여럿이 걸리면 어느 하나라도 열어 준 길은 열린다. `egress: [{}]`는 어디로든 나가도 된다는 뜻이라, `stats-only`를 지우지 않고도 나가는 쪽이 모두 열린다. 실제로 넣어 보면 막혔던 farm-api가 곧바로 답한다.

먼저 만든 것이 이기거나 좁은 것이 이기는 일은 없다. 그래서 정책의 `operations`에 `CREATE`와 `UPDATE`까지 적어야 한다.
:::

::: quiz 확인
두 팀이 한 클러스터를 네임스페이스로 나눠 쓴다. 한 팀은 어떤 오퍼레이터의 1.x를, 다른 팀은 CRD의 모양이 달라진 2.x를 써야 한다. 같은 회사의 팀이라 노드를 함께 쓰는 것은 괜찮고, 값은 되도록 아끼고 싶다. 무엇이 가장 알맞은가?

1. 네임스페이스마다 CRD를 하나씩 따로 넣는다
2. 두 팀의 노드를 테인트로 나눈다
3. 할당량에 CRD의 개수를 적는다
4. 한 팀에게 가상 클러스터를 준다

답: 4

부딪히는 것은 CRD다. 클러스터에 하나뿐인 오브젝트라 네임스페이스로는 나눌 수 없고, 가상 클러스터는 API 서버가 따로라서 그 안에 다른 판을 넣을 수 있다. 노드는 함께 쓰므로 클러스터를 새로 세우는 것보다 값이 덜 든다.

테인트로 노드를 나눠도 API 서버와 CRD는 여전히 하나다. 네임스페이스마다 CRD를 넣는 방법은 없다.
:::

::: quiz 확인
통계 팀에게 `stats`의 `admin` 롤을 묶어 주었고, 어드미션 정책은 아직 넣지 않았다. 통계 팀원이 할 수 있는 일은 무엇인가?

1. `stats`의 할당량을 두 배로 늘린다
2. `stats`의 파드 보안 라벨을 `privileged`로 바꾼다
3. `stats`의 네트워크 폴리시를 지운다
4. `farm`의 파드 목록을 본다

답: 3

`admin`에는 네트워크 폴리시를 만들고 지우는 권한이 들어 있다. 할당량과 네임스페이스는 보기만 할 수 있어서, 할당량을 늘리지도 라벨을 고치지도 못한다. `farm`에서는 롤바인딩이 없으니 아무것도 보지 못한다.

팀에게 롤을 주기 전에 `kubectl auth can-i --list`로 이렇게 한 번 훑어 보면, 넘겨주려던 것보다 많이 준 자리가 드러난다.
:::

## 다음 챕터

[종합: 새싹농장을 클러스터에 올리기](/study/kubernetes/62-capstone)에서는 지금까지 만든 것을 한 벌로 모은다. 9장에서 컴포즈로 띄웠던 앱을 네임스페이스부터 게이트웨이까지 갖춰 클러스터에 올리고, 일부러 고장 내며 버티는지 본다.
