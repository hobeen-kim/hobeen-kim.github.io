---
title: "Kustomize"
description: "매니페스트에 구멍을 뚫지 않고 바탕은 그대로 둔 채, 환경마다 다른 줄만 덧씌운다. 패치를 틀리게 적었을 때 무슨 일이 생기는지, 설정이 바뀌면 파드가 저절로 다시 뜨게 하는 법은 무엇인지 돌려 본다."
date: 2026-12-24
tags: [쿠버네티스, Kustomize, 덧씌우기, 패치, 컨피그맵, 배포]
prev: /study/kubernetes/53-helm
next: /study/kubernetes/55-gitops
---

# Kustomize

## 면접 질문

::: details Q1. (기본) Kustomize는 무엇이고 헬름과 어떻게 다른가?
환경마다 조금씩 다른 매니페스트를 템플릿 없이 만드는 도구다. 헬름은 매니페스트에 자리를 뚫어 두고 값을 끼운다. Kustomize는 바탕이 되는 매니페스트를 그대로 두고, 다른 줄만 적은 파일을 위에 덧씌운다. 바탕이 언제나 멀쩡한 YAML이라 그대로 `kubectl apply`를 할 수도 있다. kubectl에 들어 있어서 따로 깔지 않고 `kubectl apply -k`로 쓴다.
:::

::: details Q2. (기본) 바탕(base)과 덧씌우기(overlay)는 어떻게 나누는가?
어디서나 같은 것은 `base` 폴더에, 환경마다 다른 것은 `overlays/prod`와 `overlays/test`에 둔다. 덧씌우기의 `kustomization.yaml`은 바탕의 폴더를 가리키고, 네임스페이스와 파드 수와 이미지의 판처럼 바꿀 것만 적는다. 바탕을 고치면 모든 환경에 함께 들어가고, 덧씌우기에 적힌 줄은 모두 그 환경에서만 일부러 다르게 한 것이 된다.
:::

::: details Q3. (기본) 컨피그맵 생성기가 이름 뒤에 글자를 붙이는 까닭은?
설정이 바뀌면 파드가 저절로 새로 뜨게 하려는 것이다. 붙는 글자는 내용에서 셈하므로 값이 바뀌면 이름도 바뀐다. 디플로이먼트가 가리키는 이름까지 함께 고쳐 주니 틀이 달라져 롤아웃이 일어난다. 옛 컨피그맵은 지워지지 않고 남아서, `kubectl rollout undo`를 하면 설정까지 앞의 것으로 돌아온다.
:::

::: details Q4. (심화) 떠 있는 앱에 `commonLabels`를 더해 넣었더니 접속이 끊겼다. 왜 그런가?
`commonLabels`는 라벨만이 아니라 셀렉터에도 같은 라벨을 넣는다. 디플로이먼트의 셀렉터는 바꿀 수 없어 거절되지만, 서비스의 셀렉터는 바뀐다. `kubectl apply`는 하나씩 넣으므로 서비스는 이미 새 라벨을 찾고 있고, 파드에는 그 라벨이 없다. 서비스 뒤가 비어 접속이 끊긴다. 지금은 셀렉터를 건드리지 않는 `labels`를 쓴다.
:::

::: info 학습 목표
- 바탕과 덧씌우기로 폴더를 나누고, 환경마다 다른 것만 적을 수 있다.
- 패치 두 가지를 구분해 쓰고, 조용히 무시된 패치를 찾아낼 수 있다.
- 설정을 고치면 파드가 저절로 새로 뜨게 만들고, 그 원리를 설명할 수 있다.
- 헬름과 Kustomize 가운데 상황에 맞는 것을 고를 수 있다.
:::

::: tip 시작하기 전에
[53장](/study/kubernetes/53-helm)에서 만든 네임스페이스 `farm-test`와 그 안의 시크릿 `farm-db`를 이어 쓴다. 앞 장의 릴리스를 모두 지운 상태에서 시작한다.
:::

개발자가 프로브의 간격을 고치려고 53장의 차트를 열었다. 편집기는 `farm-api.yaml`에 빨간 줄을 잔뜩 그어 놓았다. 고친 것이 맞는지 보려고 늘 하던 대로 kubectl에 넣어 보았지만 이런 답이 왔다.

```bash
kubectl apply -f farm-api/templates/farm-api.yaml --dry-run=server
```

```text
error: error parsing farm-api/templates/farm-api.yaml: error converting YAML to JSON: yaml: line 50: did not find expected node content
```

중괄호가 들어간 순간부터 이 파일은 매니페스트가 아니라 매니페스트를 만드는 글이 되었다. 헬름을 거치기 전에는 편집기도 kubectl도 읽지 못한다. 남이 가져다 쓸 차트라면 그만한 값을 치를 만하다. 그런데 새싹농장의 시험용과 운영용은 대여섯 줄이 다를 뿐이다. 그 몇 줄 때문에 파일 전체를 읽기 어렵게 만들어야 할까.

## 1. 템플릿 없이

거꾸로 하는 방법이 있다. 매니페스트에는 손대지 않고, 다른 줄만 적은 파일을 그 위에 덧씌우는 것이다. 이 일을 하는 도구가 **Kustomize**다. kubectl에 들어 있어서 새로 깔 것도 없다. 폴더를 셋 만들어 쓰던 파일을 나눠 넣는다.

```bash
mkdir -p deploy/base deploy/overlays/test deploy/overlays/prod
cp farm-api.yaml farm-config.yaml deploy/base/
cp farm-api-pdb.yaml deploy/overlays/prod/
cd deploy
```

어디서나 같은 것을 둔 `base`가 **바탕**(base)이고, 환경마다 다른 것을 둔 `overlays` 아래의 폴더가 **덧씌우기**(overlay)다. PodDisruptionBudget은 운영에만 필요하니 처음부터 `prod`에 넣었다. `base/farm-api.yaml`은 `preStop`을 10초로, 이미지를 `farm-api:2.0`으로 맞춰 둔다.

폴더마다 `kustomization.yaml`을 하나씩 둔다. 바탕에는 어느 파일을 쓸지만 적는다.

```yaml
# base/kustomization.yaml
resources:
  - farm-config.yaml
  - farm-api.yaml
```

시험용은 바탕을 통째로 가져와 두 가지를 바꾼다.

```yaml
# overlays/test/kustomization.yaml
resources:
  - ../../base            # 바탕의 폴더
namespace: farm-test      # 모두 이 방에 넣는다
replicas:
  - name: farm-api
    count: 1
```

운영은 파일을 하나 더하고 이미지의 판을 바꾼다.

```yaml
# overlays/prod/kustomization.yaml
resources:
  - ../../base
  - farm-api-pdb.yaml     # 운영에만 있는 것
namespace: farm
images:
  - name: farm-api
    newTag: "1.0"         # 2.0은 시험용에서 먼저
```

`replicas`와 `images`는 자주 바꾸는 칸이라고 따로 마련해 둔 자리다. 이름만 적으면 바탕에서 찾아 고쳐 준다. 다만 두 `name`이 가리키는 것은 다르다. `replicas`의 것은 디플로이먼트의 이름이고, `images`의 것은 `image:`에 적힌 이미지의 이름이다. 여기서는 둘이 우연히 같다. 53장에서 중괄호를 뚫고 값 파일에 적던 일이 여기서는 이름과 새 값만으로 끝난다.

![바탕의 매니페스트 위에 시험용과 운영용 덧씌우기를 얹어 매니페스트 두 벌이 나오는 모습](/images/study-kubernetes/54-base-overlays-light.png)
![바탕의 매니페스트 위에 시험용과 운영용 덧씌우기를 얹어 매니페스트 두 벌이 나오는 모습](/images/study-kubernetes/54-base-overlays-dark.png)

바탕은 하나뿐이고 가운데의 덧씌우기가 결과를 둘로 가른다. 덧씌운 결과는 `kubectl kustomize`로 펼쳐 본다. 두 환경의 것을 견주어 보자.

```bash
diff <(kubectl kustomize overlays/test) <(kubectl kustomize overlays/prod)
```

```text
7c7
<   namespace: farm-test
---
>   namespace: farm
…
27c27
<   replicas: 1
---
>   replicas: 3
49c49
<         image: farm-api:2.0
---
>         image: farm-api:1.0
75a76,86
> ---
> apiVersion: policy/v1
> kind: PodDisruptionBudget
…
```

53장을 열었던 `diff`와 견주면 달라진 것이 있다. 그때는 세 줄 가운데 어느 것이 잊은 것인지 알 수 없었다. 지금 나온 줄은 모두 덧씌우기에 적어 둔 것이다. 나머지는 바탕 하나에서 나왔으니 다를 수가 없다.

넣을 때는 `-f` 대신 `-k`를 쓰고 폴더를 준다.

```bash
kubectl apply -k overlays/prod
kubectl apply -k overlays/test
kubectl rollout status deployment/farm-api
kubectl rollout status -n farm-test deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
kubectl exec -n farm-test deployment/farm-api -- wget -qO- http://farm-api
```

```text
configmap/farm-config created
service/farm-api created
deployment.apps/farm-api created
poddisruptionbudget.policy/farm-api created

…

{"message": "새싹농장에 오신 것을 환영합니다", "version": "1.0", "pod": "farm-api-699757c8b6-ljhlr"}
{"message": "새싹농장에 오신 것을 환영합니다", "version": "2.0", "pod": "farm-api-f79689cbf-bnmwm"}
```

`-k`는 덧씌운 결과를 만들어 `apply`에 넘겨줄 뿐이다. 15장에서 본 `kubectl diff`도 `-k`를 받으므로, 넣기 전에 무엇이 바뀔지 똑같이 물어볼 수 있다.

## 2. 환경마다 다른 것만 적기

파드 수와 이미지에는 바꾸는 자리가 따로 있었다. 그런 자리가 없는 칸은 패치(patch)로 바꾼다. 원본은 그대로 두고 고칠 곳만 적은 것을 말하는데, 적는 방법이 둘 있다.

### 조각을 겹치기

모종 철에는 운영의 메모리 한도를 조금 넉넉히 두고 싶다. 바꿀 칸까지 가는 길만 적은 매니페스트 조각을 만든다.

```yaml
# overlays/prod/memory.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-api
spec:
  template:
    spec:
      containers:
        - name: api
          resources:
            limits:
              memory: 192Mi
```

`overlays/prod/kustomization.yaml`의 끝에 이 조각을 쓰라고 적는다.

```yaml
patches:
  - path: memory.yaml
```

`kubectl diff -k overlays/prod`로 물어보면 바뀔 칸은 `128Mi`에서 `192Mi`가 되는 메모리 한도뿐이다. 조각에 적지 않은 `requests`나 이미지는 바탕의 것이 그대로 남는다. 컨테이너는 목록인데도 통째로 갈리지 않았다. 쿠버네티스는 컨테이너의 목록을 이름으로 짝짓기 때문에, `name: api`를 보고 어느 것을 고칠지 알아낸다. 이렇게 겹치는 방식을 전략적 병합 패치(strategic merge patch)라고 한다.

### 한 칸을 짚어 고치기

시험용에서는 새 판을 자주 올리니 옛 파드가 10초씩 버티는 것이 답답하다. `lifecycle`을 아예 빼고 싶다. 조각은 있는 것을 바꾸거나 더하기에 좋고, 빼는 일은 자리를 짚어 시키는 편이 분명하다. `overlays/test/kustomization.yaml`의 끝에 적는다.

```yaml
patches:
  - target:                    # 누구를
      kind: Deployment
      name: farm-api
    patch: |-                  # 어떻게
      - op: remove
        path: /spec/template/spec/containers/0/lifecycle
```

`path`는 매니페스트의 맨 위에서 그 칸까지 가는 길이다. `containers/0`은 첫째 컨테이너를 가리킨다. `op`에는 `remove` 말고도 `add`와 `replace`를 쓸 수 있다. 이 방식의 이름은 JSON 패치(JSON Patch)다.

```bash
kubectl kustomize overlays/test | grep -c preStop
```

```text
0
```

`preStop`이 사라졌다. 숫자를 세어 본 데는 까닭이 있다. `target`의 이름을 일부러 `farm-apii`로 틀리게 적고 같은 명령을 쳐 보았다.

```text
1
```

`preStop`이 그대로 있는데 오류도 경고도 없다. 조건에 맞는 것이 하나도 없으면 고칠 것도 없다고 보고 지나간 것이다. 조각 쪽에서 이름을 틀리면 `no matches for Id Deployment.v1.apps/farm-apii`라며 멈춘다. 그러니 `target`을 쓰는 패치를 더한 날에는 결과에서 정말 바뀌었는지 찾아본다.

이름을 바로잡고 `kubectl apply -k`로 둘 다 넣는다.

### 라벨 두 줄로 앱이 멈춘 날

소라가 운영의 것임을 알아보기 쉽게 모두에 `env: prod` 라벨을 붙이기로 했다. 오래된 글에서 본 대로 `overlays/prod/kustomization.yaml`에 두 줄을 더해 넣었다.

```yaml
commonLabels:
  env: prod
```

```bash
kubectl apply -k overlays/prod
kubectl describe service farm-api | grep -E 'Selector|Endpoints'
```

```text
# Warning: 'commonLabels' is deprecated. Please use 'labels' instead. …
configmap/farm-config configured
service/farm-api configured
poddisruptionbudget.policy/farm-api configured
The Deployment "farm-api" is invalid: spec.selector: Invalid value: {"matchLabels":{"app":"farm-api","env":"prod"}}: field is immutable

Selector:                 app=farm-api,env=prod
Endpoints:                
```

`Endpoints`가 비었다. 파드 셋은 멀쩡히 떠 있는데 손님은 아무도 들어오지 못한다. `commonLabels`는 라벨을 붙이는 데서 그치지 않고 셀렉터에도 같은 라벨을 넣는다. 디플로이먼트의 셀렉터는 만든 뒤에 [바꿀 수 없어](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/#label-selector-updates) 거절되었고, 파드는 옛 라벨 그대로다. 그런데 서비스는 그보다 앞서 들어가 `env=prod`가 붙은 파드를 찾기 시작했다. 그런 파드는 없다.

`kubectl apply`가 여럿을 한 번에 넣는다고 해서 다 되거나 다 안 되는 것은 아니다. 하나씩 넣다가 하나가 막혀도 앞의 것은 이미 바뀌어 있다. 두 줄을 지우고 다시 넣으면 서비스의 셀렉터가 돌아오고 접속도 풀린다. 라벨은 경고가 권한 대로 [`labels`](https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/labels/)로 붙인다.

```yaml
labels:
  - pairs:
      env: prod
    includeTemplates: true     # 파드에도 붙인다. 셀렉터는 그대로 둔다
```

## 3. 설정이 바뀌면 저절로 다시 뜨게

53장에서는 인사말을 고쳐 올려도 앱이 옛 인사말을 했다. 파드의 틀에는 컨피그맵의 이름만 적혀 있고, 이름이 그대로라 롤아웃이 일어나지 않았다. 그때는 설정에서 셈한 글자를 애너테이션에 적어 풀었다. Kustomize는 그 글자를 이름에 붙인다.

컨피그맵을 파일로 두는 대신 만들어 달라고 적으면 된다. `base/farm-config.yaml`을 지우고 바탕의 `kustomization.yaml`을 이렇게 고친다.

```yaml
# base/kustomization.yaml
resources:
  - farm-api.yaml
configMapGenerator:
  - name: farm-config
    literals:
      - GREETING=새싹농장에 오신 것을 환영합니다
```

`base/farm-api.yaml`의 `configMapRef`에는 여전히 `farm-config`라고 적혀 있다. 펼쳐 보면 어떻게 될까.

```bash
kubectl kustomize overlays/prod | grep farm-config
```

```text
  name: farm-config-kh8ktfm8g5
            name: farm-config-kh8ktfm8g5
```

윗줄이 만들어진 컨피그맵이고 아랫줄이 디플로이먼트에서 그것을 가리키는 자리다. 이름 뒤에 글자가 붙었고, 가리키는 쪽도 함께 고쳐졌다. `kubectl apply -k overlays/prod`로 넣은 다음, 운영의 인사말을 바꿔 본다. 바탕의 생성기에 덧씌울 때는 `behavior: merge`를 적는다. `overlays/prod/kustomization.yaml`의 끝에 더한다.

```yaml
configMapGenerator:
  - name: farm-config
    behavior: merge            # 바탕의 것에 덧씌운다
    literals:
      - GREETING=모종 철이 시작됐습니다
```

```bash
kubectl apply -k overlays/prod
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
kubectl get configmap
```

```text
configmap/farm-config-55k8f4c9t2 created
service/farm-api unchanged
deployment.apps/farm-api configured
…
deployment "farm-api" successfully rolled out

{"message": "모종 철이 시작됐습니다", "version": "1.0", "pod": "farm-api-6648bdc989-5g279"}

NAME                     DATA   AGE
farm-config              1      31s
farm-config-55k8f4c9t2   1      17s
farm-config-kh8ktfm8g5   1      21s
kube-root-ca.crt         1      31s
```

인사말 한 줄을 고쳤을 뿐인데 `deployment.apps/farm-api`까지 `configured`가 되었고 파드가 새로 떴다. 끝나는 중인 옛 파드가 답하면 옛 인사말이 나올 수 있으니 10초쯤 뒤에 부른다.

![인사말이 바뀌면 이름 뒤의 글자가 바뀌고, 틀이 가리키는 이름이 바뀌어 새 파드가 뜨는 흐름](/images/study-kubernetes/54-hash-name-light.png)
![인사말이 바뀌면 이름 뒤의 글자가 바뀌고, 틀이 가리키는 이름이 바뀌어 새 파드가 뜨는 흐름](/images/study-kubernetes/54-hash-name-dark.png)

그림의 아랫줄이 새로 생겼다고 윗줄이 사라지지는 않는다. 앞의 목록에 옛 컨피그맵이 남아 있던 까닭이다. 어수선해 보이지만 쓸모가 있다. [21장](/study/kubernetes/21-configmap-secret)에서 번호를 손으로 붙여 풀었던 일이 저절로 된다. 되돌려 보자.

```bash
kubectl rollout undo deployment/farm-api
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
```

```text
…
deployment "farm-api" successfully rolled out

{"message": "새싹농장에 오신 것을 환영합니다", "version": "1.0", "pod": "farm-api-7f56d95c77-8hfr6"}
```

옛 틀이 가리키는 `farm-config-kh8ktfm8g5`가 그대로 있어서 인사말까지 돌아왔다. 다만 파일에는 새 인사말이 적혀 있으니, 되돌릴 생각이면 파일도 고쳐야 한다. 여기서는 `kubectl apply -k overlays/prod`를 한 번 더 쳐서 새 인사말로 맞춰 둔다. 쌓인 컨피그맵은 아무도 지워 주지 않으므로 이따금 치우되, 되돌아갈 만한 판이 가리키는 것은 남긴다. 가리키던 것이 없으면 되돌려도 새 파드가 뜨지 못한다.

이름이 달라지는 것이 싫다면 `generatorOptions`에 `disableNameSuffixHash: true`를 적어 끌 수 있다. 끄면 이름이 그대로이니 저절로 다시 뜨는 일도 함께 사라진다.

시크릿을 만드는 `secretGenerator`도 있지만 여기서는 쓰지 않는다. 값이 든 파일이 이 폴더에 함께 있어야 해서, Git에 올리는 순간 비밀번호가 새어 나간다. 바탕과 덧씌우기에는 `farm-db`라는 이름만 두고, 값은 [47장](/study/kubernetes/47-supply-chain-secrets)에서 정한 대로 SOPS로 잠가 따로 넣는다.

## 4. 헬름과 견주기

두 장에 걸쳐 같은 일을 두 번 했다. 무엇이 달랐는지 놓고 보면 어디에 무엇을 쓸지 드러난다.

| 견줄 것 | 헬름 | Kustomize |
|---|---|---|
| 다른 것을 적는 법 | 자리를 뚫고 값을 끼운다 | 바탕 위에 덧씌운다 |
| 조건과 반복 | 있다 | 없다 |
| 올린 이력 | 릴리스에 남는다 | 남지 않는다 |
| 파일에서 뺀 오브젝트 | 올릴 때 지워진다 | 클러스터에 남는다 |
| 남에게 나눠 주기 | 레지스트리에 올린다 | Git 주소를 알려 준다 |

가르는 물음은 하나다. 고치는 사람이 매니페스트의 속을 아는가. 남의 프로그램을 까는 사람은 속을 모르므로 이름 붙은 값 몇 개만 고치게 해 주는 헬름이 편하다. 우리 앱은 속을 다 아니, 매니페스트를 그대로 읽고 다른 줄만 덧씌우는 편이 낫다. 조건이 늘어 덧씌우기가 바탕만큼 길어지면 그때 차트를 생각한다. 새싹농장은 자기 앱은 Kustomize로, Traefik 같은 남의 프로그램은 헬름으로 두기로 했다.

섞어 쓰기도 한다. 남의 차트에 바꾸고 싶은 칸이 값으로 나와 있지 않을 때가 있다. `kustomization.yaml`의 `helmCharts` 칸에 차트를 적으면 펼친 결과에 패치를 덧씌울 수 있다. 다만 `kubectl apply -k`는 이 칸을 받아 주지 않는다. `kubectl kustomize --enable-helm . | kubectl apply -f -`로 펼쳐서 넘긴다. 이렇게 넣은 것은 헬름의 릴리스가 아니라서 `helm list`에도 나오지 않는다.

### 뺐는데 남아 있다

표의 넷째 줄은 직접 겪어 볼 만하다. 운영의 `kustomization.yaml`에서 `farm-api-pdb.yaml` 줄을 지우고 넣어 보았다.

```bash
kubectl apply -k overlays/prod
kubectl get pdb
```

```text
configmap/farm-config-55k8f4c9t2 unchanged
service/farm-api unchanged
deployment.apps/farm-api unchanged

NAME       MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
farm-api   N/A             1                 1                     52s
```

파일에는 없는데 클러스터에는 있다. 15장에서 본 `apply`의 버릇 그대로다. 적힌 것만 맞추고 적히지 않은 것은 들여다보지 않는다. 헬름은 지난번에 무엇을 넣었는지 릴리스에 적어 두어서 빠진 것을 알아채지만, Kustomize에는 그런 기록이 없다. 누가 언제 무엇을 넣었는지도 남지 않는다. 이 빈자리를 메우는 것이 다음 장의 GitOps다.

지운 줄을 되살리고, 클러스터에서 연습한 것을 치운다. `deploy/` 폴더는 다음 장에서 그대로 쓴다.

```bash
kubectl delete -k overlays/prod
kubectl delete configmap farm-config farm-config-kh8ktfm8g5
kubectl delete namespace farm-test
cd ..
```

`delete -k`도 지금 이름의 컨피그맵만 지우므로 옛것은 따로 지웠다.

::: tip 핵심 정리
- 바탕에는 어디서나 같은 매니페스트를, 덧씌우기에는 그 환경에서만 다른 줄을 둔다. 바탕은 언제나 kubectl이 읽을 수 있는 YAML이다.
- 파드 수와 이미지는 `replicas`와 `images`로, 나머지는 패치로 바꾼다. 더하고 바꾸는 데는 조각, 빼는 데는 JSON 패치가 알맞다.
- `target`이 틀린 패치는 말없이 무시된다. `kubectl kustomize`로 펼쳐서 바뀐 것을 확인한다.
- 생성기가 붙인 글자 덕분에 설정을 고치면 파드가 새로 뜨고, `rollout undo`를 하면 설정도 돌아온다.
- `commonLabels`는 셀렉터까지 바꾼다. 떠 있는 앱에는 `labels`를 쓴다.
- 우리 앱의 작은 차이는 Kustomize로, 남의 프로그램은 헬름으로 다룬다.
:::

## 문제로 확인하기

::: quiz 확인
운영의 farm-web에 메모리 한도를 늘리는 패치를 더했다. `kubectl apply -k overlays/prod`는 오류 없이 `deployment.apps/farm-web unchanged`라고 답했다. 디플로이먼트의 이름은 `farm-web`이다. 까닭은 무엇인가?

```yaml
patches:
  - target:
      kind: Deployment
      name: web
    patch: |-
      - op: replace
        path: /spec/template/spec/containers/0/resources/limits/memory
        value: 128Mi
```

1. 패치는 바탕에만 적을 수 있다
2. 메모리 한도는 디플로이먼트를 지웠다 만들어야 바뀐다
3. `target`의 이름에 맞는 것이 없어 패치가 말없이 무시되었다
4. `op`에는 `replace`를 쓸 수 없다

답: 3

`target`에는 컨테이너가 아니라 오브젝트의 이름을 적는다. `web`은 컨테이너의 이름이라 맞는 디플로이먼트가 없고, Kustomize는 고칠 것이 없다고 보고 지나간다. 그래서 결과가 전과 같고 `unchanged`가 나온다.

매니페스트 조각을 겹치는 방식이었다면 이름이 틀렸을 때 오류로 멈춘다. 어느 쪽이든 `kubectl kustomize overlays/prod`로 펼쳐 보면 넣기 전에 알 수 있다.
:::

::: quiz 확인
`configMapGenerator`로 `farm-config`를 만들어 앱을 띄웠다. 그 뒤로 인사말을 서로 다른 글로 두 번 고쳐, 그때마다 `kubectl apply -k`를 했다. 클러스터에 이 생성기가 만든 컨피그맵은 몇 개 있는가?

답: 3 | 3개 | 셋 | 세 개

내용이 달라질 때마다 이름이 다른 컨피그맵이 새로 생기고, 옛것은 지워지지 않는다. 처음 하나에 고칠 때마다 하나씩 더해 셋이다.

하나라고 답했다면 이름이 같은 컨피그맵을 고쳐 쓴다고 본 것이다. 그렇게 하는 것은 `disableNameSuffixHash: true`로 글자를 떼었을 때다. 그때는 설정을 고쳐도 파드가 다시 뜨지 않는다.
:::

::: quiz 확인
두 가지 일이 있다. 도구를 가장 알맞게 고른 것은 무엇인가?

- 가: 다른 회사가 만든 모니터링 프로그램을 깐다. 만든 곳이 차트를 내놓는다
- 나: 우리 앱 하나를 시험용과 운영용으로 띄운다. 파드 수와 이미지의 판만 다르다

1. 가는 헬름, 나는 Kustomize
2. 가는 Kustomize, 나는 헬름
3. 둘 다 `sed`로 고쳐 넣는다
4. 둘 다 파일을 환경마다 베껴 둔다

답: 1

가는 속을 모르는 프로그램이라, 만든 곳이 이름 붙여 내놓은 값만 고치는 편이 안전하다. 판을 올릴 때도 새 차트를 받아 같은 값 파일로 올리면 된다.

나는 `replicas`와 `images` 두 칸이면 끝난다. 차트를 만들어도 되지만 매니페스트에 중괄호를 뚫어야 하고, 그러면 kubectl이 그대로 읽지 못한다. 파일을 베끼는 방법은 53장의 첫머리처럼 한쪽만 고치는 날이 온다.
:::

## 다음 챕터

[GitOps](/study/kubernetes/55-gitops)에서는 `deploy/` 폴더를 Git 저장소로 만든다. 사람이 `apply`를 치는 대신, 클러스터가 저장소를 들여다보고 스스로 맞추게 한다.
