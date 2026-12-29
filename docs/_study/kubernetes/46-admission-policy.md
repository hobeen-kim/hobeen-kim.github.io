---
title: "들어오는 요청 걸러 내기: 어드미션"
description: "저장되기 직전에 매니페스트를 열어 고치거나 거절하는 문을 들여다본다. 새싹농장만의 규칙을 CEL로 적어 걸고, 빈칸을 채워 넣고, 웹훅 서버가 죽었을 때 배포가 어떻게 되는지 직접 본다."
date: 2026-12-24
tags: [쿠버네티스, 보안, 어드미션, CEL, 웹훅, Kyverno]
prev: /study/kubernetes/45-pod-security
next: /study/kubernetes/47-supply-chain-secrets
---

# 들어오는 요청 걸러 내기: 어드미션

## 면접 질문

::: details Q1. (기본) 인가와 어드미션은 무엇이 다른가?
인가는 누가 무엇에 어떤 동작을 하려는지만 보고, 어드미션은 보낸 내용을 열어 본다. "개발자가 디플로이먼트를 만들어도 되는가"는 인가가, "그 디플로이먼트에 판 번호가 적혀 있는가"는 어드미션이 가린다. 어드미션은 인가를 지난 요청이 저장되기 직전에 있고, 거절만이 아니라 내용을 고치기도 한다. 저장할 것이 없는 읽기 요청은 지나지 않는다.
:::

::: details Q2. (기본) 고치는 일이 확인하는 일보다 먼저인 까닭은 무엇인가?
확인한 뒤에 내용이 바뀌면 확인한 것이 소용없어지기 때문이다. 먼저 고칠 것을 모두 고쳐 마지막 모습을 만들고, 그 모습을 확인해서 저장한다. 덕분에 빈칸을 채워 주는 규칙과 그 칸을 요구하는 규칙을 함께 걸 수 있다. 이를테면 `seccompProfile`을 채워 넣는 정책을 걸어 두면, 그 줄을 빠뜨린 파드도 파드 보안 표준의 `restricted`를 통과한다.
:::

::: details Q3. (기본) ValidatingAdmissionPolicy는 웹훅과 견주어 무엇이 좋고, 무엇을 하지 못하는가?
규칙을 CEL 식으로 적으면 API 서버가 직접 계산한다. 따로 띄울 서버도, 인증서도, 네트워크를 다녀오는 시간도 없고, 서버가 죽어 배포가 멈출 일도 없다. 대신 들어온 요청과 클러스터에 적힌 것만 볼 수 있다. 바깥 시스템에 물어봐야 하거나, 이미 있는 것을 훑거나, 다른 오브젝트를 만들어야 하면 웹훅이나 정책 도구가 필요하다. 규칙은 정책에, 어디에 어떻게 걸지는 바인딩에 나눠 적는다. 바인딩이 없으면 아무 일도 하지 않는다.
:::

::: details Q4. (심화) 어드미션 웹훅의 서버가 죽으면 클러스터는 어떻게 되는가?
그 웹훅이 보는 요청만 영향을 받고, 결과는 `failurePolicy`가 정한다. 기본인 `Fail`이면 거절된다. 파드를 보는 웹훅이라면 새 파드가 하나도 뜨지 못한다. 이미 도는 파드는 그대로다. `Ignore`면 확인 없이 통과하는데, 연결은 되고 답만 없는 상태라면 `timeoutSeconds`만큼 기다린 뒤에 통과하므로 모든 배포가 느려진다. 웹훅 서버의 파드까지 막히면 스스로 되살아나지 못하니 그 네임스페이스는 대상에서 빼 둔다. 급하면 웹훅 설정 오브젝트를 지워서 푼다.
:::

::: details Q5. (심화) 앱이 많이 돌고 있는 클러스터에 새 규칙을 어떻게 거는가?
막지 않고 알리는 것부터 켠다. 바인딩의 `validationActions`를 `Warn`과 `Audit`으로 두고 무엇이 걸리는지 모은 다음, 고치고 나서 `Deny`로 올린다. 넓이도 네임스페이스 하나에서 시작해 늘린다. 규칙을 걸기 전에 있던 것은 그대로 돌지만, 라벨 하나를 고치는 요청도 전체를 다시 보기 때문에 손대는 순간 걸린다. 급히 고쳐야 하는 날에 처음 알게 되지 않도록 미리 정리한다.
:::

::: info 학습 목표
- 어드미션이 요청을 고치고 확인하는 순서를 설명하고, 채워진 칸을 직접 찾아낼 수 있다.
- 거절 메시지를 보고 권한 때문인지, 내장 플러그인이나 정책이나 웹훅 때문인지 구분할 수 있다.
- CEL로 규칙을 적어 네임스페이스 하나에 걸고, 경고에서 거절로 올릴 수 있다.
- 웹훅 서버가 죽었을 때 무슨 일이 생기는지 설명하고, 막힌 클러스터를 풀 수 있다.
- 하려는 일에 맞춰 내장 정책, 웹훅, 정책 도구 가운데 하나를 고를 수 있다.
:::

::: tip 시작하기 전에
[45장](/study/kubernetes/45-pod-security)까지 쓰던 `farm` 네임스페이스와 `farm-api.yaml`을 쓴다. 어드미션 정책과 웹훅 설정은 네임스페이스에 담기지 않아 클러스터 전체에 걸릴 수 있다. 이 장에서는 모두 `farm`에만 걸고 끝나면 지운다.
:::

개발자가 메모를 적어 두려고 작은 앱 `memo`를 띄워 두었다. 어제까지 잘 되던 것이 오늘 아침부터 이상했다. 매니페스트는 한 글자도 바뀌지 않았다. 들여다보니 이미지에 `nginx`라고만 적혀 있었다. 태그가 없으면 `latest`이고, 밤사이 파드가 다른 노드로 옮겨 가면서 어제와 다른 이미지를 받은 것이다.

판 번호를 꼭 적자는 것은 [4장](/study/kubernetes/04-image-layers)에서 이미 정했다. 위키에도 적어 두었지만 바쁜 날 위키를 펴 보는 사람은 없다. 소라는 45장처럼 클러스터가 지키게 하고 싶었는데, 파드 보안 표준에는 이미지의 이름을 보는 항목이 없다. 표준에 없는 우리만의 규칙은 어디에 거는 것일까.

## 1. 저장되기 직전의 문

43장에서 요청이 지나는 문 셋을 보았다. 누구인지 묻는 인증, 해도 되는지 보는 인가, 그리고 내용을 열어 보는 어드미션이다. 셋째 문이 무엇을 하는지 가장 쉽게 보는 방법은 보낸 것과 저장되는 것을 견주는 것이다. `--dry-run=server`는 요청을 문까지 다 통과시키고 저장만 하지 않는다. 이름과 이미지만 적은 파드를 그렇게 보내 본다.

```bash
kubectl run box --image=busybox:1.37 --dry-run=server -o yaml
```

```text
…
spec:
  containers:
  - image: busybox:1.37
    …
    volumeMounts:
    - mountPath: /var/run/secrets/kubernetes.io/serviceaccount
      name: kube-api-access-2zw59
      readOnly: true
  …
  priority: 0
  …
  serviceAccountName: default
  …
  tolerations:
  - effect: NoExecute
    key: node.kubernetes.io/not-ready
    operator: Exists
    tolerationSeconds: 300
  …
  volumes:
  - name: kube-api-access-2zw59
  …
```

적은 적 없는 칸이 잔뜩 붙어 돌아왔다. 하나씩 보면 앞에서 만난 것들이다. 볼륨은 44장에서 본 토큰이 들어올 자리다. `tolerationSeconds: 300`은 노드가 죽어도 5분을 기다리게 하는, [27장](/study/kubernetes/27-taints-spread)의 그 톨러레이션이다. 모두 저장되기 전에 여기서 채워 넣은 것이다. `imagePullPolicy`처럼 종류마다 정해진 기본값도 함께 붙지만, 위의 네 가지는 어드미션이 한 일이다.

이 문은 고치기만 하는 것이 아니라 거절도 한다. 45장에서 `restricted`에 걸린 파드가 여기서 돌아갔다. 두 일에는 순서가 있다.

![인가를 지난 요청이 어드미션 안에서 고치기, 스키마 검사, 확인하기를 차례로 지나 etcd에 저장되는 모습](/images/study-kubernetes/46-inside-door-light.png)
![인가를 지난 요청이 어드미션 안에서 고치기, 스키마 검사, 확인하기를 차례로 지나 etcd에 저장되는 모습](/images/study-kubernetes/46-inside-door-dark.png)

고치는 일이 모두 끝난 다음에 확인한다. 확인하고 나서 내용이 바뀌면 확인한 것이 헛일이 되기 때문이다. 가운데의 스키마 검사는 칸의 이름과 값의 종류가 맞는지 보는 일이다. 고치는 쪽에도 확인하는 쪽에도 일꾼은 세 가지다. API 서버에 처음부터 들어 있는 플러그인, 우리가 규칙을 적어 넣는 정책, 바깥의 서버에 물어보는 웹훅이다. 이 순서대로 하나씩 본다.

고칠 것도 확인할 것도 없는 `get`, `list`, `watch`는 이 문을 [지나지 않는다](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/#what-are-they). 이미 저장된 것을 읽지 못하게 하는 일은 인가의 몫이다.

## 2. 이미 돌고 있는 것들

첫째 일꾼인 플러그인부터 보자. 1.37에서는 따로 켜지 않아도 스물다섯이 돈다. 지금까지 겪은 일 가운데 여럿이 이들이 한 것이었다.

| 플러그인 | 하는 일 | 만난 곳 |
|---|---|---|
| `LimitRanger` | 자원의 기본값 채우기 | 25장 |
| `ResourceQuota` | 할당량을 넘으면 거절 | 25장 |
| `DefaultTolerationSeconds` | 죽은 노드를 5분 견디게 하기 | 27장 |
| `Priority` | 우선순위를 숫자로 바꾸기 | 28장 |
| `DefaultStorageClass` | PVC에 기본 클래스 적기 | 40장 |
| `ServiceAccount` | 계정과 토큰 볼륨 넣기 | 44장 |
| `PodSecurity` | 파드 보안 표준 확인 | 45장 |

없는 네임스페이스에 무엇을 만들려 할 때 `namespaces "…" not found`로 막는 것도 `NamespaceLifecycle`이라는 플러그인이다. 더 켜거나 끄는 것은 API 서버의 옵션이라, 클러스터를 직접 세운 사람만 바꿀 수 있고 관리형 클러스터에서는 대개 손댈 수 없다. 어차피 여기에는 이미지의 판 번호를 보는 것이 없다.

거절당했을 때 어디서 걸렸는지 알아보는 눈도 여기서 만들어 두자. 인가에서 막혀도 어드미션에서 막혀도 화면에는 대개 `Forbidden`이 나와서 모두 권한 문제로 읽기 쉽다. 가려내려면 뒤에 붙은 말을 본다.

- 인가: `User "dev" cannot create resource …`
- 파드 보안: `violates PodSecurity "restricted:latest"`
- 할당량: `exceeded quota`
- 어드미션 정책(3절): `ValidatingAdmissionPolicy '…' denied request`
- 웹훅(4절): `admission webhook "…" denied the request`

첫 줄이면 롤을 고치고, 나머지면 매니페스트를 고친다. 어드미션에서 막힌 사람에게 권한을 더 주어 봐야 같은 자리에서 또 막힌다.

## 3. 규칙을 적어 거절하고 고치기

예전에는 우리만의 규칙을 걸려면 서버를 따로 만들어야 했다. 지금은 규칙을 오브젝트로 적으면 API 서버가 직접 지킨다. 이 오브젝트가 **ValidatingAdmissionPolicy**다. 어떤 요청을 볼지부터 적는다.

```yaml
# image-version.yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata:
  name: image-version
spec:
  matchConstraints:                 # 이런 요청이 오면
    resourceRules:
      - apiGroups: [apps]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [deployments, statefulsets, daemonsets]
```

롤의 규칙과 닮았는데 동사 대신 `operations`를 적는다. 이어서 무엇이 참이어야 하는지를 적는다.

```yaml
  validations:                      # 이 식이 참이어야 한다
    - expression: >-
        object.spec.template.spec.containers.all(c,
          c.image.matches(':[^/]+$') && !c.image.endsWith(':latest'))
      message: 이미지에 판 번호를 적으세요. 태그가 없거나 latest면 받지 않습니다
```

식은 **CEL**(Common Expression Language)이라는 작은 언어로 적는다. `object`가 들어온 매니페스트이고, 점을 찍어 칸을 따라 내려간다. `all(c, …)`은 컨테이너를 하나씩 `c`에 담아 뒤의 식이 모두 참인지 본다. 앞쪽 식은 이미지 이름의 끝에 `:무엇`이 붙어 있는지, 뒤쪽 식은 그것이 `latest`가 아닌지 묻는다. `[^/]`를 넣은 까닭은 `registry.saessak.example:5000/memo`처럼 포트 번호만 있고 태그가 없는 이름에 속지 않기 위해서다.

여기까지는 규칙을 적기만 한 것이라 아직 아무 일도 하지 않는다. 어디에 어떻게 걸지는 **바인딩**에 따로 적는다. 43장의 롤과 롤바인딩처럼 나뉘어 있다.

```yaml
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata:
  name: image-version
spec:
  policyName: image-version
  validationActions: [Warn]         # 아직은 알리기만
  matchResources:
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: farm
```

![정책 하나에 바인딩 둘을 이어 farm에서는 거절하고 stats에서는 경고만 하는 모습](/images/study-kubernetes/46-policy-binding-light.png)
![정책 하나에 바인딩 둘을 이어 farm에서는 거절하고 stats에서는 경고만 하는 모습](/images/study-kubernetes/46-policy-binding-dark.png)

나눠 둔 덕에 규칙은 한 번만 적고 네임스페이스마다 다르게 걸 수 있다. `kubernetes.io/metadata.name`은 네임스페이스마다 저절로 붙어 있는 라벨이라 이름 하나를 콕 집을 때 쓴다. `matchResources`를 빠뜨리면 클러스터 전체에 걸리니 처음에는 꼭 적는다. 정책은 넣고 나서 1, 2초쯤 지나야 듣기 시작하므로 잠깐 쉬었다가 해 본다.

```bash
kubectl apply -f image-version.yaml
sleep 5
kubectl create deployment memo --image=nginx --dry-run=server
```

```text
validatingadmissionpolicy.admissionregistration.k8s.io/image-version created
validatingadmissionpolicybinding.admissionregistration.k8s.io/image-version created

Warning: Validation failed for ValidatingAdmissionPolicy 'image-version' with binding 'image-version': 이미지에 판 번호를 적으세요. 태그가 없거나 latest면 받지 않습니다
deployment.apps/memo created (server dry run)
```

경고하고 받아 주었다. 경고는 명령을 친 사람의 화면에만 나온다. `[Warn, Audit]`으로 적으면 45장의 `audit`처럼 감사 로그에도 남아, 누가 무엇에 걸렸는지 [한데 모아 볼 수 있다](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/#validation-actions). 이렇게 며칠 지켜보다가, 고칠 것을 다 고쳤으면 `[Deny]`로 바꾼다.

```bash
kubectl apply -f image-version.yaml
sleep 5
kubectl create deployment memo --image=nginx
kubectl create deployment memo --image=nginx:1.29-alpine --dry-run=server
```

```text
…
error: failed to create deployment: deployments.apps "memo" is forbidden: ValidatingAdmissionPolicy 'image-version' with binding 'image-version' denied request: 이미지에 판 번호를 적으세요. 태그가 없거나 latest면 받지 않습니다

deployment.apps/memo created (server dry run)
```

이제 위키를 펴 보지 않아도 된다. 무엇을 고칠지까지 화면에 나온다. `message`를 우리말로, 고치는 법까지 적어 두면 소라에게 묻는 사람이 줄어든다.

### 규칙보다 먼저 있던 것

규칙을 걸기 전에 `latest`로 띄워 둔 앱이 있었다면 어떻게 될까. 45장에서처럼 계속 돈다. 그런데 손대는 순간 걸린다. 그런 디플로이먼트에 `kubectl label`로 라벨 하나를 붙이려 해 보니, 이미지는 건드리지도 않았는데 같은 메시지로 거절당했다. 고치는 요청이 오면 바뀐 칸만이 아니라 전체를 다시 보기 때문이다. 급히 환경 변수를 고쳐야 하는 날 여기서 막히면 곤란하니, `Warn`으로 두는 동안 옛것까지 정리해 둔다.

보는 대상도 짚어 둘 것이 있다. 이 정책은 디플로이먼트와 스테이트풀셋과 데몬셋만 본다. 배포하는 사람이 그 자리에서 답을 듣게 하려고 그랬다. 대신 `kubectl run`으로 직접 만든 파드나 잡은 지나간다. 빠져나갈 길이 없어야 하는 규칙이라면 `pods`에 건다. 무엇으로 만들든 결국 파드가 되기 때문이다. 그러면 45장에서 본 것처럼 디플로이먼트는 만들어지고 파드만 막히니, 까닭을 레플리카셋의 이벤트에서 찾아야 한다. 중요한 규칙은 양쪽에 모두 건다. 식이 `containers`만 훑는다는 것도 기억해 둔다. 앱보다 먼저 도는 `initContainers`까지 보려면 식을 하나 더 적는다.

### 규칙 하나 더: 빈칸이 있을 수 있을 때

27장에서는 노드 하나를 통계에만 내주려고 `saessak.example/only`라는 테인트를 붙여 보았다. 하지만 톨러레이션은 누구나 적을 수 있어서, 작정하면 어느 앱이든 들어갈 수 있었다. 그 문도 여기서 닫는다. `validations`에 하나를 더 적는다.

```yaml
    - expression: >-
        !object.spec.template.spec.?tolerations.orValue([]).exists(t,
          t.?key.orValue('') in ['', 'saessak.example/only'])
      message: 통계 노드(saessak.example/only)에는 잡만 보낼 수 있습니다
```

물음표가 새로 나왔다. 톨러레이션은 적지 않는 앱이 훨씬 많은데, 없는 칸을 그냥 읽으면 식이 오류로 끝나고 요청은 거절된다. `.?tolerations`는 없을 수도 있는 칸이라는 표시이고, `orValue([])`는 없으면 빈 목록으로 치라는 말이다. `exists`는 그 가운데 하나라도 맞는 것이 있는지 본다. 키가 빈 톨러레이션까지 막은 것은, 키를 적지 않으면 모든 테인트를 견디기 때문이다.

다시 넣고, `farm-api.yaml`의 `containers` 위에 27장의 톨러레이션 다섯 줄을 붙여 보내 보면 막힌다.

```bash
kubectl apply -f image-version.yaml
sleep 5
kubectl apply --dry-run=server -f farm-api.yaml
```

```text
…
The deployments "farm-api" is invalid: : ValidatingAdmissionPolicy 'image-version' with binding 'image-version' denied request: 통계 노드(saessak.example/only)에는 잡만 보낼 수 있습니다
```

붙였던 다섯 줄은 지운다. 식에서 볼 수 있는 것은 `object`만이 아니다. 고치기 전의 모습은 `oldObject`에, 누가 보냈는지는 `request.userInfo`에 있다. [61장](/study/kubernetes/61-multi-tenancy)에서는 이것으로 운영 담당만 울타리를 고칠 수 있게 한다.

식에서 칸의 이름을 틀리게 적어도 정책은 만들어진다. 오타가 있으면 `kubectl get validatingadmissionpolicy image-version -o yaml`의 `status.typeChecking`에 `undefined field`라고 적히니 새로 넣을 때마다 한 번 본다.

### 거절 대신 채워 넣기

45장에서는 `seccompProfile`을 앱마다 두 줄씩 적었다. 잊은 사람을 막는 대신 채워 줄 수도 있다. 이런 정책이 **MutatingAdmissionPolicy**이고 1.36부터 정식 기능이다.

```yaml
# default-seccomp.yaml
apiVersion: admissionregistration.k8s.io/v1
kind: MutatingAdmissionPolicy
metadata:
  name: default-seccomp
spec:
  matchConstraints:
    resourceRules:
      - apiGroups: [""]
        apiVersions: [v1]
        operations: [CREATE]
        resources: [pods]
  matchConditions:                  # 비어 있을 때만
    - name: not-set
      expression: "!has(object.spec.securityContext.seccompProfile)"
  reinvocationPolicy: Never
  mutations:
    - patchType: ApplyConfiguration
      applyConfiguration:
        expression: >-
          Object{spec: Object.spec{
            securityContext: Object.spec.securityContext{
              seccompProfile: Object.spec.securityContext.seccompProfile{
                type: "RuntimeDefault"}}}}
```

앞의 절반은 확인하는 정책과 같다. `matchConditions`로 스스로 적은 파드는 건드리지 않게 했다. `has()`는 그 칸이 있는지 묻는 함수다. 앞의 식과 달리 물음표가 없는 것은, 파드의 `securityContext`는 적지 않아도 빈 칸(`{}`)이 채워진 채로 여기에 오기 때문이다. `mutations`에는 더할 모양을 적는다. 길어 보이지만 칸을 한 층 내려갈 때마다 그 칸의 이름을 되풀이해 적는 문법일 뿐이고, 풀어 쓰면 `spec.securityContext.seccompProfile.type`에 `RuntimeDefault`를 넣으라는 말이다. `reinvocationPolicy`는 뒤의 웹훅이 내용을 또 바꿨을 때 이 정책을 다시 부를지 정한다. 여기서는 다시 볼 일이 없다.

바인딩도 앞과 같은 모양이다. 파일 끝에 `---`를 긋고 `kind`를 `MutatingAdmissionPolicyBinding`으로, `policyName`과 `name`을 `default-seccomp`로 적는다. 채워 넣기만 하니 `validationActions`는 없다. 넣고 나서 아무것도 적지 않은 파드를 띄워 본다.

```bash
kubectl apply -f default-seccomp.yaml
sleep 5
kubectl run box --image=busybox:1.37 -- sleep infinity
kubectl wait --for=condition=Ready pod/box
kubectl get pod box -o jsonpath='{.spec.securityContext}'
kubectl exec box -- grep Seccomp: /proc/1/status
```

```text
…
{"seccompProfile":{"type":"RuntimeDefault"}}

Seccomp:	2
```

적은 적 없는 줄이 채워졌고 거름망도 걸렸다. 1절의 순서도 여기서 확인된다. 네임스페이스에 `restricted`를 함께 걸고, `seccompProfile`만 빠뜨린 파드를 넣어 보니 통과했다. 채워 넣은 다음에 확인하기 때문이다. 바인딩을 지운 뒤 같은 파드를 다시 넣자 이번에는 `seccompProfile`에 걸렸다.

채워 넣기가 편하다고 많이 쓰면 다른 문제가 생긴다. 매니페스트에 적힌 것과 실제로 도는 것이 달라져서, 파일만 읽어서는 왜 그런지 알 수 없다. 꼭 있어야 하고 앱마다 다를 까닭이 없는 칸에만 쓴다. 다 보았으면 둘 다 치운다.

```bash
kubectl delete pod box --now
kubectl delete -f image-version.yaml -f default-seccomp.yaml
```

운영에서 이런 정책은 클러스터 관리자가 실수로 지울 수도 있다. 1.37부터는 컨트롤 플레인에 [파일로 두어](https://kubernetes.io/docs/reference/access-authn-authz/manifest-admission-control/) kubectl로는 지우지 못하게 하는 방법이 베타로 들어와 있다.

## 4. 바깥에 물어보기: 웹훅

규칙이 하나 더 생겼다. 모종 철의 아침 아홉 시에는 접속이 몰리는데, 그 시간에 배포했다가 화면이 느려진 일이 있었다. 그래서 배포를 쉬는 시간을 사내 달력에 적어 두고 지키기로 했다. 그런데 지금이 쉬는 시간인지는 매니페스트 어디에도 없다. 3절의 정책은 들어온 요청과 클러스터에 적힌 것만 볼 수 있어 달력을 펴 보지 못한다.

이럴 때는 물어볼 서버를 직접 세운다. API 서버가 저장하기 전에 그 서버로 매니페스트를 보내 답을 받는데, 이것을 어드미션 **웹훅**(webhook)이라고 한다. 오가는 것은 JSON이다. 작은 서버를 세워 받아 보니 이런 것이 왔다.

```json
{"kind": "AdmissionReview", "request": {
  "uid": "0a0cc581-73d4-4820-8d72-51fa42717e12",
  "operation": "CREATE", "namespace": "farm", "name": "memo",
  "userInfo": {"username": "kubernetes-admin", …},
  "object": {"kind": "Deployment", …}, …}}
```

3절의 식에서 보던 것과 같은 재료다. 서버는 달력을 확인한 다음 `uid`를 그대로 붙여 답한다.

```json
{"kind": "AdmissionReview", "response": {
  "uid": "0a0cc581-73d4-4820-8d72-51fa42717e12",
  "allowed": false,
  "status": {"message": "아침 아홉 시부터 열 시까지는 배포하지 않습니다"}}, …}
```

그러면 개발자의 화면에는 이렇게 나온다.

```text
error: failed to create deployment: admission webhook "change-window.saessak.example" denied the request: 아침 아홉 시부터 열 시까지는 배포하지 않습니다
```

웹훅에도 고치는 것과 확인하는 것이 있고, 고치는 웹훅은 답에 바꿀 내용을 함께 적어 보낸다. 서비스 메시가 파드마다 프록시를 끼워 넣는 것이 대표적인 보기다([60장](/study/kubernetes/60-service-mesh)). 직접 만들지 않아도 이미 쓰고 있을 때가 많다. 오퍼레이터나 정책 도구를 깔면 웹훅이 딸려 온다. `kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations`를 치면 지금 무엇이 걸려 있는지 나온다.

### 그 서버가 죽으면

이제 저장하는 길목에 우리가 만든 서버가 하나 서 있다. 이 서버가 멈추면 어떻게 될까. 웹훅의 설정만 넣고 서버는 띄우지 않으면 바로 볼 수 있다.

```yaml
# change-window.yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingWebhookConfiguration
metadata:
  name: change-window
webhooks:
  - name: change-window.saessak.example
    clientConfig:
      service:                      # 이 서비스에게 묻는다
        namespace: farm
        name: change-window
        path: /check
    rules:
      - apiGroups: [apps]
        apiVersions: [v1]
        operations: [CREATE, UPDATE]
        resources: [deployments]
    namespaceSelector:
      matchLabels:
        kubernetes.io/metadata.name: farm
    failurePolicy: Fail             # 답을 못 받으면 거절한다
    timeoutSeconds: 5               # 5초까지 기다린다
    sideEffects: None
    admissionReviewVersions: [v1]
```

```bash
kubectl apply -f change-window.yaml
sleep 5
kubectl create deployment memo --image=nginx:1.29-alpine
```

```text
validatingwebhookconfiguration.admissionregistration.k8s.io/change-window created

error: failed to create deployment: Internal error occurred: failed calling webhook "change-window.saessak.example": failed to call webhook: Post "https://change-window.farm.svc:443/check?timeout=5s": service "change-window" not found
```

설정의 맨 아래 두 줄은 빠뜨리면 받아 주지 않는 칸이다. 물어보는 것만으로는 서버가 아무것도 바꾸지 않는다는 표시와, 주고받을 JSON의 판을 적는다. API 서버는 HTTPS로만 묻기 때문에, 진짜로 쓸 때는 서버의 인증서를 확인할 `caBundle`도 함께 적는다.

거절 메시지를 보면 규칙을 어겨서가 아니라 물어볼 곳이 없어서 막혔다. 매니페스트를 아무리 고쳐도 통과하지 못한다. 앞의 `denied the request`와 달리 `failed calling webhook`이면 서버 쪽을 본다.

![API 서버가 웹훅 서버에 묻고 웹훅 서버가 달력을 확인해 거절하는 순서와, 서버가 죽은 뒤 failurePolicy대로 하는 순서](/images/study-kubernetes/46-webhook-light.png)
![API 서버가 웹훅 서버에 묻고 웹훅 서버가 달력을 확인해 거절하는 순서와, 서버가 죽은 뒤 failurePolicy대로 하는 순서](/images/study-kubernetes/46-webhook-dark.png)

9번에서 무엇을 할지 정하는 칸이 `failurePolicy`다. 적지 않으면 `Fail`이다. `Ignore`로 바꾸면 물어보지 못했을 때 그냥 통과시킨다. 규칙보다 배포가 급하면 이쪽을 고르지만, 이것도 공짜는 아니다. 이번에는 연결은 받아 주고 답은 하지 않는 가짜 서버를 세운다. `change-window.yaml`의 `Fail`을 `Ignore`로 고치고 해 보자.

```bash
kubectl apply -f change-window.yaml
kubectl run change-window --image=busybox:1.37 --port=443 --expose -- nc -lk -p 443 -e sleep 60
kubectl wait --for=condition=Ready pod/change-window
time kubectl create deployment memo --image=nginx:1.29-alpine
```

```text
…
deployment.apps/memo created

real	0m5.1s
```

통과는 했는데 5초가 걸렸다. `timeoutSeconds`만큼 기다린 다음에야 포기한 것이다. 이 칸을 적지 않으면 10초이고, 파드를 보는 웹훅이라면 파드 하나마다 이만큼씩 늦어진다. 같은 상태에서 `Fail`이면 5초 뒤에 `context deadline exceeded`로 거절당한다.

| 웹훅 서버가 | `Fail` | `Ignore` |
|---|---|---|
| 없거나 연결이 안 됨 | 바로 거절 | 바로 통과 |
| 연결만 되고 답이 없음 | 기다린 뒤 거절 | 기다린 뒤 통과 |

### 스스로를 막는 웹훅

가장 나쁜 경우는 `Fail`인 웹훅이 파드를 볼 때다. 웹훅의 서버도 파드로 돈다. 그 파드가 노드와 함께 죽으면 새 파드를 만들어야 하는데, 만들라는 요청이 죽은 웹훅에게 물어보러 간다. 답이 없으니 거절되고, 서버는 영영 돌아오지 못한다. 규칙을 `pods`로 바꿔 흉내 내 보니 디플로이먼트는 `0/1`인 채로 이런 이벤트만 쌓였다.

```text
  Warning  FailedCreate  1s (x10 over 4s)  replicaset-controller  Error creating: Internal error occurred: failed calling webhook "change-window.saessak.example": …
```

`namespaceSelector` 없이 이런 일이 나면 클러스터의 모든 새 파드가 같은 처지가 된다. 그래서 웹훅에는 보는 범위를 꼭 좁힌다. 서버가 사는 네임스페이스와 `kube-system`은 [빼고](https://kubernetes.io/docs/concepts/cluster-administration/admission-webhooks-good-practices/#avoid-self-mutation), 정말 봐야 하는 종류와 동작만 적는다. 기다리는 시간은 짧게 잡고, 서버는 복제본을 둘 이상 띄워 PodDisruptionBudget을 함께 둔다([28장](/study/kubernetes/28-priority-eviction)).

그래도 막혀 버렸다면 푸는 길은 하나 남아 있다. 웹훅 설정을 지우는 요청은 웹훅에게 물어보지 않는다. 설정을 지우면 막혀 있던 파드가 곧 뜬다. 흉내 낸 디플로이먼트도 12초 뒤에 `1/1`이 되어 있었다. 서버를 살린 다음에 설정을 다시 넣는다.

```bash
kubectl delete validatingwebhookconfiguration change-window
kubectl delete deployment memo
kubectl delete pod,service change-window --now
```

달력을 지키자고 배포 전체를 이 서버에 걸 것인지는 다시 생각해 볼 일이다. 새싹농장은 이 규칙을 클러스터가 아니라 배포를 돌리는 도구에서 확인하기로 했다. 거기서 탈이 나면 배포 하나가 멈추고 말지만, 여기서 탈이 나면 모든 배포가 멈춘다.

## 5. 정책 도구: Kyverno와 Gatekeeper

규칙이 스무 개쯤으로 늘면 3절의 정책만으로는 아쉬운 것이 나온다. 규칙을 걸기 전부터 있던 것 가운데 무엇이 어긋나 있는지 한눈에 보고 싶고, 네임스페이스를 만들 때마다 네트워크 폴리시도 함께 만들어지면 좋겠고, 우리가 서명한 이미지인지도 확인하고 싶다. 이런 것을 묶어 주는 도구가 Kyverno와 Gatekeeper다. 둘 다 컨트롤러와 웹훅으로 돌면서 정책을 오브젝트로 받는다.

3절의 규칙을 Kyverno로 옮기면 이렇게 된다.

```yaml
# kyverno-image-version.yaml
apiVersion: policies.kyverno.io/v1
kind: ValidatingPolicy
metadata:
  name: image-version
spec:
  validationActions: [Deny]         # 바인딩이 따로 없다
  matchConstraints:
    # … 3절과 같다
  validations:
    # … 3절과 같다
```

식이 똑같다. 내장 정책을 익혀 두면 그대로 옮겨 간다는 뜻이고, 거꾸로 이 정도 규칙이면 도구 없이도 된다는 뜻이다. 도구를 쓰면 더해지는 것이 있다. 이를테면 명령줄 도구로 클러스터 없이 파일끼리 맞춰 볼 수 있어서, 배포하기 전에 검토 단계에서 거를 수 있다. 이미지를 `nginx:latest`로 적은 매니페스트를 1.20.0으로 확인한 결과다.

```bash
kyverno apply kyverno-image-version.yaml --resource memo.yaml
```

```text
Applying 1 policy rule(s) to 1 resource(s)...
policy image-version -> resource farm/Deployment/memo failed:
1 - validation 이미지에 판 번호를 적으세요. 태그가 없거나 latest면 받지 않습니다

pass: 0, fail: 1, warn: 0, error: 0, skip: 0
```

::: warning 옛 글의 ClusterPolicy는 돌지 않는다
Kyverno를 소개하는 글에는 거의 다 `kind: ClusterPolicy`가 나온다. 이 종류는 2026년 11월에 나온 [1.20부터](https://kyverno.io/blog/2026/11/12/announcing-kyverno-release-1.20) 실행되지 않고, 새로 만들거나 고치는 것도 막힌다. 넣어 보면 `Kyverno v1.20 removed execution of legacy kyverno.io policy types`라며 멈춘다. 이미 쓰고 있다면 판을 올리기 전에 `ValidatingPolicy`, `MutatingPolicy`, `GeneratingPolicy`, `ImageValidatingPolicy`로 옮긴다.
:::

Gatekeeper는 Open Policy Agent라는 정책 엔진을 쿠버네티스에 붙인 것이다. Rego라는 전용 언어로 규칙을 적어 왔고, 지금은 [CEL도 받아](https://open-policy-agent.github.io/gatekeeper/website/docs/validating-admission-policy) 내장 정책을 만들어 주기도 한다. 다른 시스템에서 이미 Rego로 정책을 쓰는 회사라면 이쪽이 자연스럽다. 오브젝트를 새로 만들어 주거나 이미지 서명까지 확인하고 싶고 Rego를 써 온 적이 없다면 Kyverno가 맞는다.

어느 쪽이든 4절에서 본 웹훅이 클러스터에 하나 들어온다. 그러니 필요해질 때까지는 가벼운 것부터 쓴다.

| 하려는 일 | 쓸 것 |
|---|---|
| 잠그지 않은 파드 막기 | 네임스페이스의 파드 보안 라벨 |
| 매니페스트만 보면 아는 규칙, 빈칸 채우기 | 내장 어드미션 정책 |
| 있던 것 훑기, 딸린 것 만들기, 서명 확인 | Kyverno나 Gatekeeper |
| 바깥 시스템에 물어보기 | 직접 만든 웹훅 |

아래로 갈수록 할 수 있는 일이 늘지만 돌봐야 할 것도 는다. 새싹농장은 위의 두 줄로 시작했다. 서명 확인은 47장에서 필요해진다.

::: tip 핵심 정리
- 어드미션은 저장되기 직전에 내용을 열어 고치고 확인한다. 고치기가 모두 끝난 다음에 확인하고, 읽는 요청은 지나지 않는다.
- 거절 메시지의 `User "…" cannot`은 권한, 나머지는 매니페스트의 문제다. `failed calling webhook`이면 웹훅 서버를 본다.
- 규칙은 `ValidatingAdmissionPolicy`에 CEL로, 어디에 어떻게 걸지는 바인딩에 적는다. 바인딩이 없으면 아무 일도 없다.
- `Warn`으로 좁게 시작해 `Deny`로 올린다. 규칙보다 먼저 있던 것도 손대는 순간 걸린다.
- 웹훅 서버가 죽으면 `Fail`은 배포를 막고 `Ignore`는 기다린 만큼 늦춘다. 서버 자신의 네임스페이스와 `kube-system`은 대상에서 뺀다.
- 막혀서 아무것도 못 하게 되면 웹훅 설정 오브젝트를 지운다. 이 요청은 웹훅을 거치지 않는다.
:::

## 문제로 확인하기

::: quiz 확인
어제 정책 도구를 깔았다. 오늘 노드 하나가 죽은 뒤로 새 파드가 하나도 뜨지 않는다. 레플리카셋의 이벤트는 이렇다. 가장 먼저 할 일은 무엇인가?

```text
Error creating: Internal error occurred: failed calling webhook "validate.policy.example": failed to call webhook: Post "https://policy.policy-system.svc:443/validate?timeout=10s": dial tcp 10.96.41.7:443: connect: connection refused
```

1. 파드의 `securityContext`를 정책에 맞게 고친다
2. 레플리카셋 컨트롤러의 권한을 늘린다
3. 정책 도구의 파드가 떠 있는지 보고, 뜨지 못하면 웹훅 설정을 지웠다가 나중에 되돌린다
4. `timeoutSeconds`를 30으로 늘린다

답: 3

`denied the request`가 아니라 `failed calling webhook`이다. 규칙을 어긴 것이 아니라 물어볼 서버가 답하지 않는다. 정책 도구의 파드가 죽은 노드에 있었고, 새로 뜨려 해도 자기 웹훅에 막혀 있을 수 있다. 설정을 지우면 도구부터 다시 뜨고, 그다음에 되돌린다.

매니페스트를 고쳐도 확인해 줄 서버가 없으니 결과는 같다. 연결이 바로 거절되고 있으므로 더 오래 기다려도 달라지지 않는다.
:::

::: quiz 확인
소라가 `latest`를 막는 `ValidatingAdmissionPolicy`를 넣었다. `created`가 나왔고 1분이 지났는데도 `nginx:latest`로 디플로이먼트가 경고 하나 없이 만들어진다. 다음 화면을 보고 까닭을 고르면?

```text
kubectl get validatingadmissionpolicies
NAME           VALIDATIONS   PARAMKIND   AGE
image-version  1             <unset>     1m

kubectl get validatingadmissionpolicybindings
No resources found
```

1. 정책이 듣기 시작하려면 API 서버를 다시 띄워야 한다
2. `kubectl create`로 만든 것은 어드미션을 지나지 않는다
3. 식에 오타가 있어 늘 참이 된다
4. 정책을 네임스페이스에 거는 바인딩이 없다

답: 4

정책에는 규칙만 있고, 어디에 어떻게 걸지는 `ValidatingAdmissionPolicyBinding`에 적는다. 바인딩이 하나도 없으니 아무 요청에도 걸리지 않는다. 바인딩의 `validationActions`에 `Warn`부터 적어 넣으면 된다.

정책은 넣고 몇 초면 듣고, 저장하는 요청이면 어떤 명령으로 보내든 어드미션을 지난다. 식에서 칸의 이름을 틀렸다면 늘 참이 되는 것이 아니라 오류가 나서 거절된다.
:::

::: quiz 확인
디플로이먼트를 보는 웹훅이 있다. `failurePolicy: Ignore`이고 `timeoutSeconds`는 적지 않았다. 웹훅 서버의 앱이 멈춰서 연결은 받지만 답을 하지 않는다. 이때 `kubectl create deployment`를 치면 어떻게 되는가?

1. 바로 만들어진다
2. 10초쯤 멈춰 있다가 만들어진다
3. 10초쯤 멈춰 있다가 거절당한다
4. 웹훅 서버가 답할 때까지 끝없이 기다린다

답: 2

`Ignore`는 묻지 않는다는 뜻이 아니라 답을 못 받으면 통과시킨다는 뜻이다. 그래서 물어보고 기다리는 일은 그대로 한다. 기다리는 시간을 적지 않으면 10초다.

서버가 아예 없어 연결이 곧바로 거절되는 경우라면 1번이 맞다. 3번은 `failurePolicy: Fail`일 때의 모습이다.
:::

## 다음 챕터

[이미지와 비밀값 지키기](/study/kubernetes/47-supply-chain-secrets)에서는 판 번호가 적힌 그 이미지가 정말 우리가 만든 것인지부터 묻는다. 서명을 확인하고, 알려진 구멍을 살피고, etcd에 그대로 적혀 있는 시크릿을 감춘다.
