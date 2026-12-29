---
title: "CRD: 나만의 오브젝트"
description: "밭 보고서라는 새 종류를 클러스터에 등록한다. 틀린 값을 거절하는 스키마와 규칙을 달고, 컬럼과 상태를 붙이고, 칸 이름을 바꿨을 때 값이 사라지는 것과 종류를 지웠을 때 벌어지는 일을 실제 출력으로 본다."
date: 2026-12-24
tags: [쿠버네티스, CRD, 커스텀 리소스, 스키마, CEL, API]
prev: /study/kubernetes/57-troubleshooting
next: /study/kubernetes/59-operator
---

# CRD: 나만의 오브젝트

## 면접 질문

::: details Q1. (기본) CRD란 무엇이고, 넣으면 클러스터에서 무엇이 달라지는가?
새로운 종류를 API 서버에 등록하는 오브젝트다. 종류의 이름과 API 그룹, 적을 수 있는 칸을 적어 넣으면 API 서버에 그 종류의 주소가 생긴다. 그 뒤로는 파드나 디플로이먼트처럼 `kubectl apply`, `get`, `delete`로 다루고, 값은 etcd에 저장되고, RBAC으로 권한도 나눌 수 있다. API 서버의 코드를 고치거나 다시 띄울 필요가 없다.
:::

::: details Q2. (기본) CRD를 넣고 그 종류의 오브젝트도 만들었다. 그런데 아무 일도 일어나지 않는다. 까닭은 무엇인가?
CRD가 하는 일은 받아서 검사하고 저장하는 데까지이기 때문이다. 디플로이먼트를 넣으면 파드가 뜨는 것은 디플로이먼트 컨트롤러가 지켜보다가 움직여서다. 새로 만든 종류에는 그런 컨트롤러가 없다. 적힌 것을 보고 일할 컨트롤러를 따로 만들어 띄워야 하고, 그 컨트롤러에 운영하는 지식을 담은 것을 오퍼레이터라고 부른다.
:::

::: details Q3. (심화) 이미 쓰고 있는 CRD에서 칸의 이름을 바꾸려고 한다. 무엇을 조심해야 하는가?
새 판을 더하기만 하면 값이 사라질 수 있다. etcd에는 저장 판 하나의 모양으로만 들어가고, 변환을 따로 정하지 않으면 API 서버는 `apiVersion`의 글자만 바꿔 준다. 이름이 달라진 칸은 저쪽 판에 없는 칸이라 오류 없이 버려진다. 이름을 바꾸는 대신 칸을 하나 더하는 것이 가장 안전하고, 꼭 바꿔야 하면 두 판을 서로 옮겨 주는 변환 웹훅을 만든다.
:::

::: details Q4. (심화) `status`를 서브리소스로 켜는 까닭은 무엇인가?
바라는 것을 적는 문과 본 것을 적는 문을 나누려는 것이다. 켜면 보통 주소로 보낸 요청은 `status`를 건드리지 못하고, `/status`로 보낸 요청은 `spec`을 건드리지 못한다. 사람과 컨트롤러가 서로의 칸을 덮지 않고, 권한도 `fieldreports/status`처럼 따로 줄 수 있다. `metadata.generation`이 상태를 적을 때는 오르지 않아서, 컨트롤러가 어느 `spec`까지 처리했는지도 견줄 수 있다.
:::

::: details Q5. (심화) 컨피그맵으로 충분할 때와 CRD를 만들 때를 어떻게 가르는가?
누가 읽는지로 가른다. 파드 안의 앱이 켜질 때 읽을 설정이면 컨피그맵이다. 사람이 부탁을 적고 컨트롤러가 그것을 보고 다른 오브젝트를 만들어야 하면 CRD다. 값의 검사, 상태 칸, 종류마다 나뉜 권한이 필요하다는 것도 CRD 쪽의 신호다. 손님의 데이터처럼 많고 자주 바뀌는 것은 둘 다 아니고 데이터베이스에 둔다.
:::

::: info 학습 목표
- 새 종류를 CRD로 적어 등록하고, 그 종류의 오브젝트를 만들고 읽을 수 있다.
- 스키마와 CEL 규칙으로 틀린 값을 거절하고, 거절 메시지를 보고 무엇을 고칠지 찾을 수 있다.
- `spec`과 `status`의 문을 나누는 까닭을 설명하고, `kubectl get`에 나올 컬럼을 정할 수 있다.
- 두 판을 함께 둘 때 값이 사라지는 까닭을 설명하고, 옛 판을 탈 없이 거둘 수 있다.
- 컨피그맵, CRD, 데이터베이스 가운데 하나를 까닭을 대며 고를 수 있다.
:::

::: tip 시작하기 전에
[12장](/study/kubernetes/12-first-deploy)의 클러스터만 있으면 되고 앱은 떠 있지 않아도 된다. 매니페스트의 네 칸과 `status`는 [14장](/study/kubernetes/14-objects-manifests), 롤은 [43장](/study/kubernetes/43-auth-rbac)에서 이어진다. 4절의 변환 웹훅만 만들어 보지 않고 공식 문서를 따라 설명했다.
:::

민지가 앞들 논의 지난 이레 작업 기록을 한 장으로 뽑아 달라고 했다. 소라는 [24장](/study/kubernetes/24-job-cronjob)의 잡을 베껴 밭 이름과 날수를 고쳐 돌렸다. 소문이 나자 같은 부탁이 하루에 열 건씩 들어왔다. 견디다 못해 매니페스트를 개발자에게 넘겼더니 이번에는 사고가 났다. 서른 줄 가운데 고칠 곳은 두 칸뿐인데, 엉뚱하게 이미지를 고쳐 놓거나 400일치를 뽑느라 데이터베이스를 붙들었다.

부탁하는 사람이 알아야 할 것은 어느 밭의 며칠치인가뿐이다. 디플로이먼트에 `replicas: 3`이라고만 적으면 나머지를 쿠버네티스가 하듯이, 보고서에도 그 두 가지만 적으면 되는 종류가 있으면 좋겠다. 쿠버네티스에 그런 종류가 있을 리 없으니 직접 만든다. 이 장에서는 부탁을 받는 양식까지 만들고, 양식을 보고 일하는 쪽은 다음 장에서 만든다.

## 1. 오브젝트를 하나 더

양식을 만들기 전에, 다 되면 무엇을 적게 될지부터 써 본다. 14장에서 본 네 칸을 그대로 쓴다.

```yaml
# front-report.yaml
apiVersion: saessak.example/v1
kind: FieldReport
metadata:
  name: front
spec:
  field: 앞들 논
  days: 7
```

```bash
kubectl apply -f front-report.yaml
```

```text
error: resource mapping not found for name: "front" namespace: "" from "front-report.yaml": no matches for kind "FieldReport" in version "saessak.example/v1"
ensure CRDs are installed first
```

14장에서 `apiVersion`을 틀렸을 때 본 그 오류다. 이런 종류는 없다고 한다. 다만 이번에는 CRD부터 깔았는지 보라는 줄이 하나 더 붙었다. **CRD**(CustomResourceDefinition)는 새로운 종류를 API 서버에 등록하는 오브젝트다. [37장](/study/kubernetes/37-gateway-api)의 `HTTPRoute`도, [42장](/study/kubernetes/42-database-on-k8s)의 `Cluster`도 이렇게 들어온 종류였다. 남이 만든 것을 넣기만 하다가 이번에는 직접 적는다.

```yaml
# fieldreport-crd.yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata:
  name: fieldreports.saessak.example    # {복수형}.{그룹}
spec:
  group: saessak.example                # apiVersion의 빗금 앞
  scope: Namespaced                     # 네임스페이스마다 따로 둔다
  names:
    kind: FieldReport
    plural: fieldreports                # 주소에 들어갈 이름
    singular: fieldreport
    shortNames: [fr]
  versions:
    - name: v1                          # apiVersion의 빗금 뒤
      served: true
      storage: true
      schema:
        openAPIV3Schema:
          type: object
          properties:
            spec:
              type: object
              properties:
                field: {type: string, description: 보고서를 만들 밭의 이름}
                days: {type: integer, description: 며칠치를 모을지}
```

위쪽 절반은 이름을 짓는 자리다. 그룹에는 자기가 가진 도메인을 쓴다. 다른 회사도 `FieldReport`를 만들 수 있으니 라벨 앞에 도메인을 붙이던 것처럼 겹치지 않게 하는 것이다. `metadata.name`은 마음대로 짓지 못하고, 복수형과 그룹을 점으로 이은 이름이어야 한다.

아래쪽의 `versions`는 판마다 하나씩 적는다. 지금은 `v1` 하나뿐이니 `served`와 `storage`의 뜻은 4절로 미룬다. `openAPIV3Schema` 아래가 양식의 본문이다. `spec`에 적을 수 있는 칸은 둘이고, `field`는 글자, `days`는 정수라고 적었다. 이렇게 칸과 값의 모양을 적은 것을 **스키마**(schema)라고 한다.

```bash
kubectl apply -f fieldreport-crd.yaml
kubectl wait --for=condition=Established crd/fieldreports.saessak.example
kubectl apply -f front-report.yaml
kubectl get fieldreports
```

```text
customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example created

customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example condition met

fieldreport.saessak.example/front created

NAME    AGE
front   0s
```

방금 거절당한 파일이 이번에는 들어갔다. API 서버를 고치지도, 다시 띄우지도 않았다. 달라진 것은 주소다. 14장에서 오브젝트마다 웹 주소가 하나씩 있다고 했는데, CRD를 넣자 이 종류의 주소가 새로 열렸다.

```bash
kubectl get --raw /apis/saessak.example/v1/namespaces/farm/fieldreports/front
```

```text
{"apiVersion":"saessak.example/v1","kind":"FieldReport","metadata":{…,"name":"front","namespace":"farm",…},"spec":{"days":7,"field":"앞들 논"}}
```

![CRD가 API 서버에 새 주소를 열고, 그 주소로 들어온 FieldReport가 etcd에 저장되지만 지켜보는 컨트롤러는 없는 모습](/images/study-kubernetes/58-new-kind-light.png)
![CRD가 API 서버에 새 주소를 열고, 그 주소로 들어온 FieldReport가 etcd에 저장되지만 지켜보는 컨트롤러는 없는 모습](/images/study-kubernetes/58-new-kind-dark.png)

위쪽이 처음부터 있던 디플로이먼트의 길이고 아래쪽이 새로 난 길이다. API 서버를 지나 etcd에 저장되는 데까지는 다를 것이 없다. 그래서 줄인 이름으로 부르는 `kubectl get fr`도, 칸의 설명을 보여 주는 `kubectl explain fr.spec`도, 16장에서 본 지켜보기도 모두 된다. 이렇게 새 종류로 만든 오브젝트를 **커스텀 리소스**(custom resource)라고 한다. CRD가 빈 양식이라면 커스텀 리소스는 그 양식에 적어 낸 한 장이다.

그러면 민지의 보고서는 만들어지고 있을까.

```bash
kubectl get jobs,pods
```

```text
No resources found in farm namespace.
```

아무것도 뜨지 않았다. 앞의 장에서 띄운 앱이 남아 있다면 그것만 나온다. 그림의 오른쪽을 보면 까닭이 보인다. 디플로이먼트에는 지켜보다가 파드를 맞추는 컨트롤러가 있지만 `FieldReport`에는 없다. 게시판에 부탁이 붙었는데 읽는 사람이 없는 셈이다. CRD는 받아서 검사하고 저장하는 일만 한다. 읽고 움직일 컨트롤러는 [59장](/study/kubernetes/59-operator)에서 만들고, 그 전에 양식부터 제대로 만든다.

## 2. 틀린 값은 받지 않기

사고를 냈던 400일치를 다시 넣어 보자. 이번에는 밭 이름까지 빠뜨렸다.

```yaml
# bad-report.yaml
apiVersion: saessak.example/v1
kind: FieldReport
metadata:
  name: bad
spec:
  days: 400
```

`kubectl apply`로 넣으면 `fieldreport.saessak.example/bad created`라며 받아 준다. 스키마에 적은 것은 `days`가 정수라는 것뿐이고, 400도 정수이기 때문이다. `days: 일주일`이라고 적었을 때만 `must be of type integer`라며 거절한다. `kubectl delete fr bad`로 지우고, `fieldreport-crd.yaml`에서 `openAPIV3Schema:`부터 끝까지를 이렇게 바꾼다.

```yaml
        openAPIV3Schema:
          type: object
          required: [spec]
          properties:
            spec:
              type: object
              required: [field]           # 꼭 적어야 하는 칸
              properties:
                field:
                  type: string
                  minLength: 1
                  maxLength: 40
                  description: 보고서를 만들 밭의 이름
                days:
                  type: integer
                  minimum: 1
                  maximum: 31
                  default: 7              # 적지 않으면 채워 준다
                  description: 며칠치를 모을지
                format:
                  type: string
                  enum: [text, csv]       # 이 둘 가운데 하나
                  default: text
                  description: 보고서의 모양
```

바라는 것이 늘어 보고서의 모양을 고르는 `format`도 더했다. 다시 넣고 같은 파일을 보낸다.

```bash
kubectl apply -f fieldreport-crd.yaml
kubectl apply -f bad-report.yaml
```

```text
customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example configured

The FieldReport "bad" is invalid:
* spec.days: Invalid value: 400: spec.days in body should be less than or equal to 31
* spec.field: Required value
```

어느 칸이 왜 틀렸는지를 한꺼번에 알려 준다. 새 규칙이 퍼지는 데 1, 2초가 걸리므로 바로 이어 쳤을 때 받아 버렸다면 지우고 다시 넣는다. 거절만 하는 것이 아니라 빈칸도 채운다. 1절에서 만든 `front`에는 `format`을 적은 적이 없는데, 지금 읽으면 들어 있다.

```bash
kubectl get fr front -o jsonpath='{.spec}'
```

```text
{"days":7,"field":"앞들 논","format":"text"}
```

기본값은 새로 받을 때만이 아니라 [저장된 것을 읽을 때도](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#defaulting) 채워진다. 덕분에 기본값이 있는 칸은 나중에 더해도 옛 오브젝트가 어긋나지 않는다.

### 모르는 칸은 조용히 사라진다

이번에는 `days`를 `dyas`로 잘못 적는다. kubectl로 넣으면 14장에서 본 대로 `unknown field "spec.dyas"`라며 막힌다. 그런데 막아 준 것은 스키마가 아니라 kubectl이다. kubectl이 모르는 칸이 있으면 거절해 달라고 함께 부탁했기 때문이다. API를 직접 부르는 프로그램은 대개 그런 부탁을 하지 않는다. `--validate=ignore`를 붙이면 그때의 모습이 된다.

```bash
sed 's/days: 7/dyas: 14/; s/name: front/name: typo/' front-report.yaml | kubectl apply --validate=ignore -f -
kubectl get fr typo -o jsonpath='{.spec}'
```

```text
fieldreport.saessak.example/typo created

{"days":7,"field":"앞들 논","format":"text"}
```

14일치를 부탁했는데 7일치가 적혔다. API 서버는 스키마에 없는 칸을 [버리고](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#field-pruning) 빈칸을 기본값으로 채웠다. 오류는 없었다. 다음 장에서 컨트롤러를 만들면 이런 일을 겪기 쉬우니 기억해 두고, `typo`는 지운다. JSON 스키마를 써 본 사람이라면 `additionalProperties: false`로 막고 싶을 텐데, CRD에서는 `properties`와 함께 쓸 수 없다며 CRD부터 거절당한다.

### 칸과 칸을 함께 보는 규칙

칸 하나씩만 봐서는 막지 못하는 부탁이 있다. csv는 기록을 한 줄도 줄이지 않고 담아서 금세 커지므로 이레치까지만 만들기로 했다. 그런데 `format`만 보면 csv도 맞고 `days`만 보면 14도 맞다. 둘을 함께 봐야 틀린 줄 안다. 이런 규칙은 [46장](/study/kubernetes/46-admission-policy)에서 정책을 적던 CEL로 쓴다. 파일의 맨 끝에 이어 붙인다. `x-`의 들여쓰기가 `spec` 바로 아래의 `properties`와 같아야 한다.

```yaml
              x-kubernetes-validations:
                - rule: self.format != 'csv' || self.days <= 7
                  message: csv 보고서는 7일치까지만 만들 수 있습니다
                - rule: self.field == oldSelf.field
                  message: field는 바꿀 수 없습니다. 보고서를 새로 만드세요
```

`self`는 이 규칙이 붙은 자리, 곧 `spec`이다. 첫 규칙은 csv가 아니거나 7일 안쪽이면 된다는 뜻이다. 둘째 규칙의 `oldSelf`는 고치기 전의 `spec`이라, 이 규칙은 만들 때는 건너뛰고 고칠 때만 본다. 앞들 논의 보고서를 뒷들 밭의 것으로 바꿔 쓰면 이름과 내용이 어긋나므로 막았다.

```bash
kubectl apply -f fieldreport-crd.yaml
kubectl patch fr front --type=merge -p '{"spec":{"format":"csv","days":14}}'
kubectl patch fr front --type=merge -p '{"spec":{"field":"뒷들 밭"}}'
```

```text
customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example configured

The FieldReport "front" is invalid: spec: Invalid value: csv 보고서는 7일치까지만 만들 수 있습니다

The FieldReport "front" is invalid: spec: Invalid value: field는 바꿀 수 없습니다. 보고서를 새로 만드세요
```

거절하는 글까지 우리가 적은 것이라 개발자가 소라에게 물어볼 일이 없다. 부탁 하나는 저장되기까지 네 곳을 지난다.

![부탁이 모르는 칸 버리기, 빈칸 채우기, 칸마다의 검사, 칸끼리의 규칙을 차례로 지나 저장되는 모습](/images/study-kubernetes/58-checks-light.png)
![부탁이 모르는 칸 버리기, 빈칸 채우기, 칸마다의 검사, 칸끼리의 규칙을 차례로 지나 저장되는 모습](/images/study-kubernetes/58-checks-dark.png)

앞의 둘은 고쳐서 받고, 뒤의 둘은 맞지 않으면 돌려보낸다. 넷 모두 API 서버 안에서 일어나므로 따로 띄워 둘 것이 없다. 밖의 데이터를 봐야 하는 검사, 이를테면 그런 이름의 밭이 정말 있는지는 여기서 확인하지 못한다. 그런 것은 컨트롤러가 보고 상태에 적는다.

## 3. 기본 종류처럼: 컬럼과 상태

부탁이 쌓이자 `kubectl get fr`가 아쉬워졌다. 이름과 나이만 나와서 어느 밭의 것인지, 다 됐는지를 알 수 없다. 디플로이먼트의 목록에 `READY`가 나오듯 우리 종류에도 볼 만한 칸을 붙인다. 파일 끝에 이어 적는다. `status`는 `spec`과, `subresources`와 `additionalPrinterColumns`는 `schema`와 줄을 맞춘다.

```yaml
            status:
              type: object
              properties:
                phase: {type: string, description: 어디까지 됐는지}
                job: {type: string, description: 보고서를 만드는 잡의 이름}
                observedGeneration: {type: integer, format: int64}
      subresources:
        status: {}                        # 상태를 적는 문을 따로 낸다
      additionalPrinterColumns:
        - {name: Field, type: string, jsonPath: .spec.field}
        - {name: Days, type: integer, jsonPath: .spec.days}
        - {name: Phase, type: string, jsonPath: .status.phase}
        - {name: Age, type: date, jsonPath: .metadata.creationTimestamp}
```

맨 아래가 컬럼이다. 머리글과, 그 자리에 보일 칸의 길을 적는다. 하나라도 적으면 기본으로 나오던 `AGE`가 빠지므로 함께 적었다. 위쪽의 `status`에는 컨트롤러가 적어 줄 칸 셋을 미리 마련해 두었다. 파일을 넣고, 아직 컨트롤러가 없으니 상태를 손으로 적어 본다.

```bash
kubectl apply -f fieldreport-crd.yaml
kubectl get fr
kubectl patch fr front --type=merge -p '{"status":{"phase":"Done"}}'
kubectl patch fr front --subresource=status --type=merge -p '{"status":{"phase":"Done"}}'
kubectl get fr
```

```text
customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example configured

NAME    FIELD        DAYS   PHASE   AGE
front   앞들 논         7              12s

fieldreport.saessak.example/front patched (no change)

fieldreport.saessak.example/front patched

NAME    FIELD        DAYS   PHASE   AGE
front   앞들 논         7      Done    12s
```

똑같이 `status`를 고쳤는데 첫 번째는 `no change`다. 14장에서 디플로이먼트의 `status`를 고치려 할 때 본 모습 그대로다. `subresources`에 `status: {}`를 적은 순간 문이 둘로 나뉘었다. 보통 주소로 보낸 것은 `status`를 건드리지 못하고, 끝에 `/status`가 붙은 주소로 보낸 것은 `spec`을 건드리지 못한다. 그래서 농장주의 부탁을 고치는 사람과 진행을 적는 컨트롤러가 서로의 칸을 덮을 일이 없다.

번호 하나도 이 문을 따라 움직인다. `metadata.generation`은 `spec`을 고칠 때만 오르고 상태를 적을 때는 그대로다. 컨트롤러는 자기가 처리한 번호를 `status.observedGeneration`에 적어 두고, 둘이 다르면 새로 할 일이 생긴 줄 안다. 16장에서 `rollout status`가 견주던 두 번호를 우리 종류도 갖게 됐다.

파드 수처럼 늘리고 줄일 칸이 있는 종류라면 `status` 옆에 [`scale`](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#scale-subresource)도 켠다. 그러면 `kubectl scale`이 듣고 [HPA](/study/kubernetes/29-hpa)를 붙일 수 있다. 보고서에는 늘릴 것이 없으니 두지 않는다.

### 누가 부탁할 수 있나

개발자가 부탁을 넣으려면 권한이 있어야 한다. 43장에서 만든 롤에는 새 종류가 없고, 쿠버네티스가 넣어 둔 `view`와 `edit`에도 저절로 들지 않는다. 개발자의 롤에는 `farm-developers.yaml`의 `rules` 끝에 `apiGroups: [saessak.example]`과 `resources: [fieldreports]`를 한 덩이 더하면 된다. `fieldreports/status`는 다른 자원으로 치므로, 적지 않으면 개발자는 상태를 고치지 못한다.

이미 `view`를 묶어 준 사람이 여럿이라면 롤을 하나씩 고치는 대신 `view`에 합친다.

```yaml
# fieldreport-view.yaml
apiVersion: rbac.authorization.k8s.io/v1
kind: ClusterRole
metadata:
  name: fieldreport-view
  labels:
    rbac.authorization.k8s.io/aggregate-to-view: "true"   # view에 합친다
rules:
  - apiGroups: [saessak.example]
    resources: [fieldreports]
    verbs: [get, list, watch]
```

`viewer`라는 사용자에게 `view`를 묶어 두고, 이 파일을 넣기 전과 뒤에 물어본다.

```bash
kubectl create rolebinding viewer --clusterrole=view --user=viewer
kubectl auth can-i list fieldreports --as=viewer
kubectl apply -f fieldreport-view.yaml
kubectl auth can-i list fieldreports --as=viewer
```

```text
rolebinding.rbac.authorization.k8s.io/viewer created

no

clusterrole.rbac.authorization.k8s.io/fieldreport-view created

yes
```

롤바인딩은 그대로 두었는데 답이 바뀌었다. 라벨을 본 쿠버네티스가 이 규칙을 `view`에 옮겨 적었기 때문이다. 고치는 권한은 같은 방식으로 `aggregate-to-edit`를 붙인다. 확인했으면 `kubectl delete rolebinding viewer`로 치운다.

## 4. 판 바꾸기

쓰다 보니 두 주치, 네 주치를 달라는 부탁이 많다. 개발자가 `days: 14` 대신 `period: 2w`로 적게 하자고 했다. 이미 `days`로 적어 둔 오브젝트가 있으니 `v1`을 고치는 대신 `v2`를 더하기로 한다. 파일을 `fieldreport-crd-v2.yaml`로 베끼고 끝에 판을 하나 붙인다.

```yaml
    - name: v2
      served: true
      storage: false                      # 저장은 아직 v1로
      schema:
        openAPIV3Schema:
          type: object
          required: [spec]
          properties:
            spec:
              type: object
              required: [field]
              properties:
                field: {type: string, minLength: 1, maxLength: 40}
                period: {type: string, pattern: '^[1-9][0-9]*[dw]$', default: 7d}   # 7d, 2w
```

1절에서 미뤄 둔 두 칸이 여기서 갈린다. `served`는 그 판의 주소를 열어 둘지를 정하고, 여러 판에 켤 수 있다. `storage`는 etcd에 어느 판의 모양으로 저장할지를 정하고, [하나에만](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definition-versioning/) 켠다. 두 판으로 오브젝트를 두 벌 저장하는 것이 아니라, 한 벌을 두 모양으로 보여 주는 것이다. 정말 그런지 두 판으로 넣고 읽어 본다. 뒷들 밭은 새 판으로 두 주치를 부탁한다.

```yaml
# back-report.yaml
apiVersion: saessak.example/v2
kind: FieldReport
metadata:
  name: back
spec:
  field: 뒷들 밭
  period: 2w
```

```bash
kubectl patch fr front --type=merge -p '{"spec":{"days":14}}'
kubectl apply -f fieldreport-crd-v2.yaml
kubectl apply -f back-report.yaml
kubectl get fieldreports.v2.saessak.example front back -o custom-columns=NAME:.metadata.name,SPEC:.spec
kubectl get fieldreports.v1.saessak.example front back -o custom-columns=NAME:.metadata.name,SPEC:.spec
```

```text
fieldreport.saessak.example/front patched

customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example configured

fieldreport.saessak.example/back created

NAME    SPEC
front   map[field:앞들 논]
back    map[field:뒷들 밭]

NAME    SPEC
front   map[days:14 field:앞들 논 format:text]
back    map[days:7 field:뒷들 밭 format:text]
```

이름 뒤에 `.v2.saessak.example`을 붙이면 그 판으로 읽는다. 위의 표부터 보자. 두 주치라고 적어 넣은 `back`을 같은 v2로 다시 읽었는데 `period`가 없다. 옛 판으로 읽으면 더 고약하다. 적은 적 없는 `days: 7`이 들어 있다. `front`의 14일도 새 판에서는 보이지 않는다. 그런데 넣을 때는 `created`라고만 했다.

![v2로 넣은 period가 v1 모양으로 저장되며 버려지는 모습과, 웹훅이 두 판의 값을 서로 옮겨 주는 모습](/images/study-kubernetes/58-two-versions-light.png)
![v2로 넣은 period가 v1 모양으로 저장되며 버려지는 모습과, 웹훅이 두 판의 값을 서로 옮겨 주는 모습](/images/study-kubernetes/58-two-versions-dark.png)

위쪽이 방금 벌어진 일이다. 저장은 v1의 모양으로 하는데, API 서버는 `period`와 `days`가 같은 뜻인 줄 모른다. 따로 정해 주지 않으면 `apiVersion`의 글자만 v1로 바꾼다. 그러고 나면 `period`는 v1에 없는 칸이라 저장하면서 버려진다. 다시 읽을 때는 빈 `days`가 기본값으로 채워지니, 처음부터 7일치를 부탁한 것처럼 보인다.

꼭 이름을 바꿔야 한다면 그림의 아래쪽처럼 두 판을 서로 옮겨 줄 프로그램을 띄우고 CRD의 `spec.conversion`에 그 주소를 적는다. 이것을 **변환 웹훅**(conversion webhook)이라고 한다. 46장의 웹훅처럼 인증서를 달아 늘 띄워 두어야 하고, 이것이 멈추면 다른 판으로는 [읽지도 쓰지도 못할 수 있다](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definition-versioning/#response). 칸 이름 하나를 바꾸는 값으로는 비싸다.

그래서 소라는 판을 올리지 않고 칸을 더하는 쪽을 골랐다. `v1`에 `period`를 꼭 적지 않아도 되는 칸으로 더하고 `days`도 그대로 둔다. 옛 오브젝트도 새 부탁도 한 판에서 읽힌다. 판을 올리지 않아도 되는 일이 하나 더 있다. 이미 있는 것보다 규칙을 조이는 일이다. `days`의 상한을 31에서 10으로 낮추면 14일짜리 `front`는 규칙에 어긋나지만, 라벨을 붙이는 것처럼 다른 곳을 고치는 요청은 그대로 받아 준다. 거절당하는 것은 [바뀐 칸이 어긋날 때](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#validation-ratcheting)뿐이다.

### 옛 판 거두기

판을 꼭 올려야 할 때도 있다. `v1beta1`로 시작한 종류를 `v1`로 굳히는 날이 그렇다. 칸이 똑같고 판 이름만 다르다면 웹훅 없이 옮길 수 있다. 베낀 파일에서 `period`가 든 v2 덩이를 지우고, 그 자리에 v1 덩이를 통째로 베껴 이름만 `v2`로 바꾼다. 이렇게 칸이 같은 두 판으로 만든 다음 v1을 거두어 보자.

`spec`만 똑같이 맞춰서는 모자란다. `status`를 빠뜨린 v2로도 해 보았더니, 옮기고 나서 `front`의 `Done`이 사라졌다. 다시 저장하면서 v2의 스키마에 없는 칸이 버려진 것이다. 통째로 베끼면 빠뜨릴 것이 없다.

먼저 저장할 판을 바꾼다. 베낀 v2에는 `storage: true`가 이미 있으니 v1만 `storage: false`로 고치고, 그 아래에 `deprecated: true`를 적는다.

```bash
kubectl apply -f fieldreport-crd-v2.yaml
kubectl get fieldreports.v1.saessak.example
kubectl get crd fieldreports.saessak.example -o jsonpath='{.status.storedVersions}'
```

```text
customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example configured

Warning: saessak.example/v1 FieldReport is deprecated; use saessak.example/v2 FieldReport
NAME    FIELD        DAYS   PHASE   AGE
back    뒷들 밭         7              2s
front   앞들 논         14     Done    15s

["v1","v2"]
```

옛 판을 부르는 사람에게는 이제 경고가 나온다. 마지막 줄은 etcd에 어느 판의 모양이 남아 있을 수 있는지다. 저장할 판을 바꿔도 이미 저장된 것은 그대로 있고, 누가 고칠 때에야 새 모양으로 다시 적힌다. 이대로 v1을 파일에서 지우면 읽을 수 없는 것이 생기므로 API 서버가 막는다.

```text
The CustomResourceDefinition "fieldreports.saessak.example" is invalid: status.storedVersions[0]: Invalid value: "v1": missing from spec.versions; v1 was previously a storage version, and must remain in spec.versions until a storage migration ensures no data remains persisted in v1 and removes v1 from status.storedVersions
```

그러니 남은 것을 모두 새 모양으로 다시 적어야 한다. 1.37부터는 이 일을 맡길 종류가 [정식으로](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/storage-version-migration/) 들어 있다.

```yaml
# migrate-reports.yaml
apiVersion: storagemigration.k8s.io/v1
kind: StorageVersionMigration
metadata:
  name: fieldreports-to-v2
spec:
  resource:
    group: saessak.example
    resource: fieldreports
```

```bash
kubectl apply -f migrate-reports.yaml
kubectl wait --for=condition=Succeeded storageversionmigration/fieldreports-to-v2 --timeout=5m
kubectl get crd fieldreports.saessak.example -o jsonpath='{.status.storedVersions}'
```

```text
storageversionmigration.storagemigration.k8s.io/fieldreports-to-v2 created

storageversionmigration.storagemigration.k8s.io/fieldreports-to-v2 condition met

["v2"]
```

오브젝트가 둘뿐인데도 걸린 시간은 해 볼 때마다 달라, 짧으면 3초이고 길면 82초였다. 목록에서 v1이 빠졌으니 이제 파일에서 v1을 통째로 지우고 넣으면 받아 준다. 그 전에 할 일이 하나 있다. 아직 `saessak.example/v1`이라고 적힌 매니페스트와 프로그램을 모두 고치는 것이다. 판이 사라지면 그쪽은 그런 종류가 없다는 답을 받는다.

## 5. 만들기 전에

CRD를 넣는 일은 파일 하나로 끝나지만, 한번 넣으면 판과 권한과 컨트롤러를 계속 돌봐야 한다. 그래서 만들기 전에 다른 길부터 본다. 먼저 떠오르는 것은 [21장](/study/kubernetes/21-configmap-secret)의 컨피그맵이다. 밭 이름과 날수를 컨피그맵에 적어 두고 컨트롤러가 그것을 읽게 해도 돌기는 한다.

| 견줄 것 | 컨피그맵 | CRD |
|---|---|---|
| 주로 읽는 쪽 | 파드 안의 앱 | 컨트롤러와 사람 |
| 값의 검사 | 없다 | 스키마와 CEL |
| 진행을 적을 칸 | 없다 | `status` |
| 권한의 단위 | 컨피그맵 모두 | 종류마다 |
| 넣는 데 드는 권한 | 네임스페이스 | 클러스터 |

보고서 부탁은 오른쪽이다. 400일치를 걸러야 하고, 다 됐는지를 적어야 하고, 개발자에게 설정은 못 보게 하면서 부탁만 넣게 하고 싶다. 거꾸로 farm-web의 `nginx.conf` 같은 것은 왼쪽이다. 읽는 쪽이 파드 안의 nginx이고, 이미 정해진 양식이 있다. [공식 문서](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/#should-i-use-a-configmap-or-a-custom-resource)도 이렇게 가른다.

CRD가 마음에 든 개발자는 한 걸음 더 나아갔다. 농장주의 작업 기록도 `WorkLog`라는 종류로 만들어 넣자는 것이다. 검사도 권한도 공짜로 따라오니 그럴듯하지만 이것은 데이터베이스에 둘 것이다. 커스텀 리소스는 파드와 디플로이먼트가 든 그 etcd에 함께 들어간다. 손님의 기록이 쌓여 etcd가 느려지면 클러스터 전체가 느려진다. 문서는 [하나가 몇 kB를 넘거나, 수천 개를 넘거나, 1초에 수십 번씩 읽고 쓰거나, 손님의 데이터를 담으려 하면](https://kubernetes.io/docs/concepts/extend-kubernetes/api-extension/custom-resources/#declarative-apis) 맞지 않는 신호로 본다. 보고서 부탁도 하루 열 건이면 한 해에 3,650개다. 다 본 것은 지우기로 정해 둔다.

마지막으로 남이 만들어 둔 것이 없는지 찾아본다. 인증서라면 cert-manager의 `Certificate`, PostgreSQL이라면 42장의 `Cluster`가 있다. 양식만이 아니라 읽고 일하는 컨트롤러까지 딸려 온다.

### 종류를 지우면

연습이 끝났으니 치운다. 37장에서 CRD는 맨 마지막에, 조심해서 지우라고 했다. 까닭을 눈으로 본다.

```bash
kubectl get fr --all-namespaces
kubectl delete crd fieldreports.saessak.example
kubectl apply -f fieldreport-crd.yaml
kubectl api-resources --api-group=saessak.example
kubectl get fr --all-namespaces
```

```text
NAMESPACE   NAME    FIELD        DAYS   PHASE   AGE
farm        back    뒷들 밭         7              6s
farm        front   앞들 논         14     Done    19s

customresourcedefinition.apiextensions.k8s.io "fieldreports.saessak.example" deleted

customresourcedefinition.apiextensions.k8s.io/fieldreports.saessak.example created

NAME           SHORTNAMES   APIVERSION           NAMESPACED   KIND
fieldreports   fr           saessak.example/v1   true         FieldReport

No resources found
```

볼 것은 마지막 줄이다. 양식을 지웠다가 다시 넣었더니 적어 낸 부탁이 하나도 없다. CRD를 지우면 그 종류로 만든 것이 모든 네임스페이스에서 [함께 지워진다](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/#delete-a-customresourcedefinition). 정말 지울지, 몇 개가 있는지 묻지도 않는다. 42장의 `Cluster`였다면 그것이 주인인 파드와 디스크까지 따라 사라진다. 도구를 치우는 명령에 CRD가 끼어 있는지부터 보고, 지우기 전에는 첫 줄의 명령으로 남은 것이 있는지 센다.

넷째 줄은 판이 v2에서 v1로 돌아간 것을 kubectl에게 알려 주려고 쳤다. kubectl은 종류의 목록을 잠시 기억해 두고 쓰므로, 이것을 건너뛰면 없어진 v2를 찾다가 `the server could not find the requested resource`라고 할 때가 있다. 지금 클러스터에는 3절에서 완성한 `fieldreport-crd.yaml`만 들어 있다. 다음 장이 여기서 시작한다. `kubectl delete storageversionmigration fieldreports-to-v2`로 옮기기에 쓴 것도 치운다.

::: tip 핵심 정리
- CRD는 새 종류를 API 서버에 등록하는 오브젝트다. 넣으면 주소가 열리고, 그 종류의 오브젝트를 파드처럼 넣고 읽고 권한을 나눌 수 있다.
- CRD만으로는 아무 일도 일어나지 않는다. 받아서 검사하고 저장할 뿐이고, 일은 지켜보는 컨트롤러가 한다.
- 틀린 값은 스키마로, 칸끼리의 관계와 바꾸면 안 되는 칸은 CEL로 막는다. 스키마에 없는 칸은 오류 없이 버려진다.
- `status`를 서브리소스로 켜면 바라는 것과 본 것을 적는 문이 나뉘고, `generation`은 `spec`을 고칠 때만 오른다.
- 칸 이름을 바꾼 새 판을 그냥 더하면 값이 사라진다. 칸을 더하는 쪽을 먼저 보고, 꼭 바꿔야 하면 변환 웹훅을 둔다.
- CRD를 지우면 그 종류로 만든 것이 모든 네임스페이스에서 함께 지워진다.
:::

## 문제로 확인하기

::: quiz 확인
어떤 CRD의 `spec`에는 칸이 둘이다. `size`는 꼭 적어야 하는 글자이고, `replicas`는 기본값이 3인 정수다. 사내 도구가 kubectl을 거치지 않고 API를 직접 불러 다음을 넣었고, 모르는 칸을 거절해 달라는 옵션은 쓰지 않았다. 만들어진 오브젝트의 `spec.replicas`는 얼마인가?

```yaml
spec:
  size: small
  replica: 5
```

답: 3 | 3개

`replica`는 스키마에 없는 칸이라 오류 없이 버려진다. 그러고 나면 `replicas`가 빈칸이므로 기본값인 3이 채워진다. 넣은 쪽은 성공했다는 답을 받으니 다섯을 부탁한 줄로 안다.

kubectl로 넣었다면 `unknown field "spec.replica"`라며 막혔을 것이다. 도구를 만들 때는 kubectl처럼 엄격하게 검사해 달라고 하거나, 넣은 다음 돌아온 오브젝트를 읽어 확인한다.
:::

::: quiz 확인
`v1beta1`과 `v1`을 함께 내주던 CRD에서 `v1beta1`을 지운 파일을 넣었더니 이런 답이 왔다. `storage: true`는 지난달에 `v1`로 옮겼고, 두 판의 칸은 똑같다. 가장 먼저 할 일은 무엇인가?

```text
… status.storedVersions[0]: Invalid value: "v1beta1": missing from spec.versions; …
```

1. CRD를 지우고 `v1`만 적힌 파일로 다시 넣는다
2. `StorageVersionMigration`을 만들어 남은 것을 `v1`의 모양으로 다시 적게 한다
3. 변환 웹훅을 만들어 `spec.conversion`에 적는다
4. `v1beta1`을 `served: false`로 바꾸고 하루를 기다린다

답: 2

저장할 판을 바꿔도 그 전에 저장된 것은 옛 모양으로 남아 있다. 누가 고치지 않은 오브젝트는 지난달의 모양 그대로다. 옮기기가 끝나면 `storedVersions`에서 `v1beta1`이 저절로 빠지고, 그다음에 판을 지울 수 있다.

CRD를 지우면 오류는 사라지지만 그 종류의 오브젝트도 모두 사라진다. 변환 웹훅은 칸의 모양이 다를 때 필요한 것이고, 주소를 닫아 두는 것만으로는 저장된 모양이 바뀌지 않는다.
:::

::: quiz 확인
새싹농장에 들어온 요청 넷이다. CRD를 만드는 것이 가장 알맞은 것은 무엇인가?

1. 밭의 센서가 1초마다 보내는 온도를 모아 둔다
2. farm-api가 켜질 때 읽을 인사말을 바꿀 수 있게 한다
3. 농장주가 올린 밭 사진의 목록을 보관한다
4. 개발자가 이름과 기간만 적으면 시험용 네임스페이스와 앱을 띄워 주고, 다 됐는지 보여 준다

답: 4

사람이 바라는 것을 짧게 적고, 컨트롤러가 그것을 보고 다른 오브젝트를 만들고, 진행을 상태로 돌려준다. 수가 많지 않고 자주 바뀌지도 않는다. CRD가 맡기 좋은 일의 모습이다.

센서의 값과 사진의 목록은 끝없이 쌓이는 데이터라 데이터베이스에 둔다. 인사말은 파드 안의 앱이 읽는 설정이니 컨피그맵이면 된다.
:::

## 다음 챕터

[오퍼레이터](/study/kubernetes/59-operator)에서는 게시판에 붙은 부탁을 읽고 일할 컨트롤러를 만든다. 보고서를 적으면 잡이 뜨고, 다 되면 `PHASE`가 바뀌고, 지우면 잡도 함께 사라지게 한다.
