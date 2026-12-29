---
title: "헬름"
description: "시험용과 운영용으로 거의 같은 매니페스트가 두 벌씩 생겼을 때, 다른 곳만 값으로 빼서 한 벌로 관리한다. 차트를 직접 만들어 깔고 올리고 되돌리면서, 성공이라고 했는데 뜨지 않은 배포와 되돌아오지 않는 것을 확인한다."
date: 2026-12-24
tags: [쿠버네티스, 헬름, 차트, 릴리스, 템플릿, 배포]
prev: /study/kubernetes/52-managed-kubernetes
next: /study/kubernetes/54-kustomize
---

# 헬름

## 면접 질문

::: details Q1. (기본) 헬름은 어떤 문제를 풀고, 차트와 릴리스는 무엇인가?
환경마다 거의 같은 매니페스트를 여러 벌 두는 문제를 푼다. 어디서나 같은 줄은 템플릿에 한 번만 적고, 다른 곳은 값으로 빼서 환경마다 짧은 파일 하나로 적는다. 템플릿과 기본값을 묶은 폴더가 차트이고, 차트에 값을 끼워 클러스터에 깐 한 벌이 릴리스다. 차트 하나로 릴리스를 여럿 만들 수 있다. 남이 만든 프로그램을 깔 때도 차트를 받아 값만 적으면 된다.
:::

::: details Q2. (기본) `helm upgrade`가 성공했다고 했는데 새 파드가 뜨지 않았다. 왜 그런가?
헬름은 옵션이 없으면 API 서버가 매니페스트를 받아 준 것까지만 확인하기 때문이다. 이미지 이름이 틀려도 매니페스트로는 멀쩡하므로 `deployed`라고 나오고 종료 코드도 0이다. 배포를 CI에 맡겼다면 `--rollback-on-failure`와 `--timeout`을 붙인다. 파드가 준비될 때까지 기다리고, 시간 안에 안 되면 앞의 리비전으로 되돌린 다음 실패로 끝난다.
:::

::: details Q3. (기본) 컨피그맵의 값만 바꿔 올렸더니 앱이 옛 값을 쓴다. 헬름에서는 어떻게 푸는가?
디플로이먼트의 틀에는 컨피그맵의 이름만 적혀 있어, 내용이 바뀌어도 롤아웃이 일어나지 않는다. 그래서 컨피그맵의 내용에서 셈한 글자를 파드의 애너테이션에 적어 둔다. 설정이 바뀌면 이 글자가 바뀌고, 틀이 달라졌으니 파드가 새로 뜬다. 흔히 `checksum/config`라는 이름을 쓴다.
:::

::: details Q4. (심화) HPA를 켠 앱을 헬름 4로 올리려는데 충돌이 났다고 한다. 까닭과 고치는 법은?
헬름 4는 새로 까는 릴리스를 서버 쪽 적용으로 넣는데, 이 방식은 남이 적은 칸을 바꾸려 하면 멈춘다. `spec.replicas`는 HPA가 고쳐 적은 칸이고 차트에도 같은 칸이 있어서 부딪힌 것이다. 파드 수를 HPA에 맡겼다면 차트에서 `replicas`를 뺀다. 차트의 값이 맞다면 `--force-conflicts`로 칸을 가져온다. 헬름 3은 이런 칸을 말없이 덮어썼다.
:::

::: details Q5. (심화) `helm rollback`과 `helm uninstall`로 되돌아가지 않는 것은 무엇인가?
되돌리기는 매니페스트만 앞의 것으로 바꾼다. 데이터베이스에 적힌 데이터와 볼륨은 그대로다. 지울 때는 스테이트풀셋이 만든 PVC와 차트의 `crds/`에 든 CRD가 남는다. 거꾸로 템플릿에 직접 적은 PVC와 CRD는 함께 지워지고, CRD가 지워지면 그 종류로 만든 오브젝트까지 사라진다. 그래서 지우기 전에 `helm get manifest`로 무엇이 들어 있는지 본다.
:::

::: info 학습 목표
- 쓰던 매니페스트를 차트로 바꾸고, 환경마다 다른 줄을 값으로 뺄 수 있다.
- 클러스터에 넣기 전에 결과를 펼쳐 보고, 잘못 적은 값을 찾아낼 수 있다.
- 배포가 정말 끝났는지 확인하게 하고, 실패한 배포를 되돌릴 수 있다.
- 릴리스를 되돌리거나 지운 뒤에도 남는 것과 사라지는 것을 구분할 수 있다.
- 남이 만든 차트를 깔기 전에 무엇을 확인할지 고를 수 있다.
:::

::: tip 시작하기 전에
[45장](/study/kubernetes/45-pod-security)까지 고친 `farm-api.yaml`, [21장](/study/kubernetes/21-configmap-secret)의 `farm-config.yaml`과 시크릿 `farm-db`, [28장](/study/kubernetes/28-priority-eviction)의 `farm-api-pdb.yaml`을 쓴다.
:::

모종 철을 앞두고 소라는 운영과 똑같이 생긴 시험용을 한 벌 두기로 했다. 지금까지 시험용에는 되는대로 올린 것이 떠 있어서, 거기서 잘 돈다고 운영에서도 잘 돌 것이라 믿기 어려웠다. `farm-test`라는 방을 만들고, farm-api의 세 파일을 `test/` 폴더에 베껴 몇 줄씩 고쳐 넣었다. 세 파일이 두 벌이니 모두 여섯 개가 되었다.

한동안은 잘 돌아갔다. 그러던 어느 날 시험용에서 멀쩡하던 2.0을 운영에 올렸더니 요청 몇 건이 끊겼다. 같은 이미지인데 시험용에서는 하나도 끊기지 않았다. 소라는 운영을 1.0으로 되돌려 놓고 두 파일을 견주어 보았다.

## 1. 거의 같은 파일이 두 벌

```bash
diff farm-api.yaml test/farm-api.yaml
```

```text
6c6
<   replicas: 3
---
>   replicas: 1
22c22
<           image: farm-api:1.0
---
>           image: farm-api:2.0
47c47
<                 seconds: 5
---
>                 seconds: 10
```

`<`가 운영, `>`가 시험용이다. 앞의 둘은 일부러 다르게 둔 것이다. 시험용은 파드 하나면 되고, 새 판은 시험용에 먼저 올린다. 마지막 줄은 [18장](/study/kubernetes/18-pod-lifecycle)에서 넣은 `preStop`의 시간이다. 시험하다가 요청이 끊기는 것을 본 개발자가 10초로 늘려 놓고, 운영의 파일에는 옮기지 않았다.

고약한 것은 세 줄이 똑같아 보인다는 점이다. `diff`는 다르다고만 할 뿐, 일부러 다르게 둔 줄인지 옮기기를 잊은 줄인지는 말해 주지 않는다. 조심하자고 다짐해도 언젠가 또 잊는다. farm-web과 farm-db의 파일까지 두 벌이 되면 더 그렇다.

파일을 두 벌 두지 않으면 잊을 일도 없다. [14장](/study/kubernetes/14-objects-manifests)에서는 `sed`로 이미지의 판만 바꿔 `farm-dev`에 넣은 적이 있다. 파일 한 벌로 두 곳을 채운 셈이다. 그 방법을 넓혀 보자. 어디서나 같은 줄은 한 번만 적고 다른 자리는 비워 둔다. 이렇게 자리를 비워 둔 글이 **템플릿**(template)이다. 곳마다 다른 것은 값으로 빼서 따로 적어 두었다가, 클러스터에 넣을 때 템플릿에 끼워 매니페스트를 만든다.

![차트 하나에 시험용 값과 운영용 값을 저마다 끼워 farm-test와 farm에 릴리스를 하나씩 만드는 모습](/images/study-kubernetes/53-template-values-light.png)
![차트 하나에 시험용 값과 운영용 값을 저마다 끼워 farm-test와 farm에 릴리스를 하나씩 만드는 모습](/images/study-kubernetes/53-template-values-dark.png)

이 일을 하는 도구가 **헬름**(Helm)이다. 템플릿과 기본값을 담은 폴더를 **차트**(chart), 차트에 값을 끼워 클러스터에 깐 한 벌을 **릴리스**(release)라고 한다. 그림에서 차트는 하나이고 릴리스는 둘이다. 두 곳의 차이는 값 파일 둘에만 적혀 있으니, 거기 적힌 줄은 모두 일부러 다르게 둔 것이다. 템플릿에서 고친 줄은 두 곳에 함께 들어간다.

맥에서는 `brew install helm`으로 깔고, 다른 운영체제에서 까는 법은 [공식 문서](https://helm.sh/docs/intro/install/)에 있다. `helm version`에 `v4`로 시작하는 판이 나오면 된다.

::: info 헬름 3을 쓰고 있다면
헬름 4는 2025년 11월에 나왔다. 3은 버그 수정이 이미 끝났고 보안 수정도 [2027년 2월 10일까지](https://helm.sh/blog/helm-v3-end-of-life)다. 3에서 쓰던 차트는 4에서 [그대로 돈다](https://helm.sh/docs/overview/). 이 장에서 만나는 차이는 둘이다. 새로 까는 릴리스는 남이 고친 칸 앞에서 멈추고, `--atomic`이라는 옵션은 `--rollback-on-failure`로 이름이 바뀌었다.
:::

## 2. 가장 작은 차트

차트라고 하면 거창하게 들리지만 새로 쓸 파일은 하나뿐이다. 폴더를 만들고 쓰던 매니페스트를 `templates/`에 그대로 베낀다.

```bash
mkdir -p farm-api/templates
cp farm-api.yaml farm-config.yaml farm-api-pdb.yaml farm-api/templates/
```

베낀 `farm-api.yaml`에서 `preStop`의 시간은 10초로 맞춰 둔다. 그리고 이 폴더가 무엇인지 알려 주는 이름표를 붙인다.

```yaml
# farm-api/Chart.yaml
apiVersion: v2
name: farm-api
version: 0.1.0        # 차트의 판
appVersion: "2.0"     # 담긴 앱의 판
```

판이 둘인 까닭은 따로 바뀌기 때문이다. 프로브의 간격을 고치면 앱은 그대로이고 차트만 0.1.1이 된다. `apiVersion: v2`는 차트의 형식이 둘째 판이라는 뜻이고 헬름의 판과는 상관이 없다.

이것으로 차트가 되었다. 무엇이 만들어지는지는 클러스터에 넣지 않고도 펼쳐 볼 수 있다. 앞의 `farm-api`가 릴리스의 이름, 뒤의 `./farm-api`가 차트의 자리다.

```bash
helm template farm-api ./farm-api
```

```text
---
# Source: farm-api/templates/farm-api-pdb.yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: farm-api
…
---
# Source: farm-api/templates/farm-config.yaml
…
```

값을 끼울 자리를 아직 하나도 뚫지 않았으니, 베껴 넣은 내용이 그대로 나온다.

## 3. 다른 곳만 값으로 빼기

이제 곳마다 다른 줄에 자리를 뚫는다. `farm-api/templates/farm-api.yaml`에서 파드의 수부터 고친다.

```yaml
  replicas: {{ .Values.replicas }}
```

중괄호 두 개로 감싼 곳에 값이 들어간다. `.Values`는 값을 모아 둔 꾸러미이고, 거기서 `replicas`를 꺼내라는 말이다. 이미지는 이렇게 고친다.

```yaml
          image: "farm-api:{{ .Values.image.tag | default .Chart.AppVersion }}"
```

세로줄은 셸의 파이프처럼 왼쪽의 값을 오른쪽 함수에 넘긴다. `default`는 넘어온 값이 비었을 때 대신 쓸 것을 정하는 함수다. 판을 따로 적지 않으면 `Chart.yaml`의 `appVersion`인 2.0이 들어간다. 인사말은 `farm-config.yaml`에 있다.

```yaml
  GREETING: {{ .Values.greeting | quote }}
```

`quote`는 값을 따옴표로 감싼다. 이것을 빼고 `모종 철: 3월 2일부터`라는 인사말을 넣어 보니 `mapping values are not allowed in this context`라는 오류가 났다. 헬름은 글자를 끼워 넣을 뿐이라, 끼운 다음의 글이 YAML로 읽혀야 한다. 인사말 속의 쌍점이 YAML의 쌍점으로 읽힌 것이다. 사람이 적는 글에는 `quote`를 붙여 둔다.

값 하나가 아니라 묶음을 끼울 때도 있다. 자원 요청과 한도가 그렇다. `resources:` 아래의 다섯 줄을 지우고 한 줄로 바꾼다.

```yaml
          resources:
            {{- toYaml .Values.resources | nindent 12 }}
```

`toYaml`은 묶음을 YAML로 풀어 적고, `nindent 12`는 줄을 바꾼 다음 줄마다 앞을 12칸 띄운다. 여는 괄호에 붙은 `-`는 그 앞의 빈칸과 줄바꿈을 지우라는 표시다. YAML은 들여쓰기에 따라 뜻이 달라지므로 칸 수를 직접 세어 적는다. 남의 차트를 열면 가장 자주 보이는 모양이기도 하다.

PodDisruptionBudget은 운영에만 있으면 된다. 시험용은 파드가 하나뿐이고 잠깐 멈춰도 괜찮다. `farm-api-pdb.yaml`은 통째로 조건 안에 넣는다.

```yaml
{{- if .Values.pdb }}
apiVersion: policy/v1
kind: PodDisruptionBudget
# … 나머지는 그대로
{{- end }}
```

뚫은 자리에 들어갈 기본값은 차트 안의 `values.yaml`에 모은다.

```yaml
# farm-api/values.yaml
replicas: 1
image:
  tag: ""             # 비우면 Chart.yaml의 appVersion
greeting: 새싹농장에 오신 것을 환영합니다
pdb: false
resources:
  requests:
    cpu: 50m
    memory: 64Mi
  limits:
    memory: 128Mi
```

시험용과 운영용은 기본값과 다른 것만 적어 차트 바깥, `farm-api/` 폴더 옆에 둔다.

```yaml
# values-test.yaml
greeting: 여기는 시험용입니다
```

```yaml
# values-prod.yaml
replicas: 3
image:
  tag: "1.0"          # 2.0은 시험용에서 먼저
pdb: true
```

`-f`로 값 파일을 주면 기본값 위에 덮인다. 두 결과에서 볼 줄만 뽑아 본다.

```bash
helm template farm-api ./farm-api -f values-test.yaml | grep -E '^kind|replicas:|image:|GREETING'
helm template farm-api ./farm-api -f values-prod.yaml | grep -E '^kind|replicas:|image:|GREETING'
```

```text
kind: ConfigMap
  GREETING: "여기는 시험용입니다"
kind: Service
kind: Deployment
  replicas: 1
          image: "farm-api:2.0"

kind: PodDisruptionBudget
kind: ConfigMap
  GREETING: "새싹농장에 오신 것을 환영합니다"
kind: Service
kind: Deployment
  replicas: 3
          image: "farm-api:1.0"
```

적은 대로 갈렸고, `preStop`의 10초처럼 템플릿에 있는 줄은 두 곳이 같다. 남이 만든 차트를 열면 낯선 것이 둘 더 나온다. `.Release.Name`은 깔 때 붙인 릴리스의 이름이다. 한 차트를 여러 번 깔아도 이름이 겹치지 않게 앞에 붙여 쓴다. `_helpers.tpl`은 여러 템플릿이 함께 쓰는 조각을 [이름 붙여 모아 둔 파일](https://helm.sh/docs/chart_template_guide/named_templates/)이고, `include`로 불러다 끼운다. 여기까지 알면 대부분의 차트를 읽을 수 있다. `helm create 이름`을 치면 HPA와 HTTPRoute까지 갖춘 골격이 나오는데, 파일이 열둘이나 되니 작은 것을 써 본 다음에 열어 본다.

### 조용히 틀리는 값

끼워 넣은 결과를 먼저 펼쳐 보는 습관은 값을 잘못 적었을 때 빛을 낸다. 판 번호 1.10을 따옴표 없이 적은 파일과, `image`의 철자를 틀린 명령을 넣어 보았다.

```bash
helm template farm-api ./farm-api -f bad.yaml | grep image:        # tag: 1.10
helm template farm-api ./farm-api --set imgae.tag=1.0 | grep image:
```

```text
          image: "farm-api:1.1"

          image: "farm-api:2.0"
```

둘 다 오류 없이 엉뚱한 답이 나왔다. YAML에서 따옴표 없는 `1.10`은 글자가 아니라 숫자라서 1.1과 같다. 둘째는 템플릿 어디에서도 쓰지 않는 `imgae`에 값을 넣은 셈이라 아무 일도 하지 않았다. `--set`은 값을 파일 대신 명령에 바로 적는 옵션이다.

쓸 수 있는 이름과 종류를 차트의 `values.schema.json`에 적어 두면 헬름이 끼우기 전에 [견주어 준다](https://helm.sh/docs/topics/charts/). `image.tag`에는 `"type": "string"`을, 맨 위에는 `"additionalProperties": false`를 적는다. 앞은 글자만 받겠다는 말이고, 뒤는 목록에 없는 이름은 받지 않겠다는 말이다. 같은 명령을 다시 치면 이번에는 둘 다 멈춘다.

```text
Error: values don't meet the specifications of the schema(s) in the following chart(s):
farm-api:
- at '/image/tag': got number, want string

…
- at '': additional properties 'imgae' not allowed
```

## 4. 설치하고, 올리고, 되돌리기

`farm`에는 `kubectl apply`로 넣어 둔 farm-api가 이미 있다. 그대로 깔면 헬름은 `exists and cannot be imported into the current release`라며 멈춘다. 자기가 만들지 않은 것을 함부로 제 것으로 삼지 않는 것이다. 연습이니 지우고 새로 깐다. 앱을 끊지 않고 넘겨받아야 하는 곳에서는 `--take-ownership`을 붙인다.

```bash
kubectl delete -f farm-api.yaml -f farm-config.yaml -f farm-api-pdb.yaml --ignore-not-found
helm install farm-api ./farm-api -f values-prod.yaml
kubectl get deployment farm-api
```

```text
…
STATUS: deployed
REVISION: 1
DESCRIPTION: Install complete
…

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   0/3     3            0           1s
```

헬름은 `deployed`라는데 준비된 파드는 아직 없다. 몇 초 뒤에는 셋이 다 뜨지만, 저 말이 앱이 떴다는 뜻은 아니라는 것을 기억해 둔다. 시험용도 이어서 깐다. 소라의 `farm-test`가 우리 클러스터에는 아직 없으니 방과 시크릿부터 만든다. 방이 다르면 릴리스의 이름이 같아도 된다.

```bash
kubectl create namespace farm-test
kubectl create secret generic farm-db -n farm-test --from-literal=password=only-for-test
helm install farm-api ./farm-api -n farm-test -f values-test.yaml
helm list -A
kubectl get secret
```

```text
…
NAME      NAMESPACE  REVISION  …  STATUS    CHART           APP VERSION
farm-api  farm-test  1         …  deployed  farm-api-0.1.0  2.0
farm-api  farm       1         …  deployed  farm-api-0.1.0  2.0

NAME                             TYPE                 DATA   AGE
farm-db                          Opaque               1      9m55s
sh.helm.release.v1.farm-api.v1   helm.sh/release.v1   1      2s
```

`APP VERSION`은 둘 다 2.0인데 운영에서 도는 것은 1.0이다. 차트에 적힌 것을 옮겨 보여 줄 뿐이라, 값으로 판을 바꾸면 맞지 않는다. 지금 도는 이미지는 `kubectl get deployment -o wide`로 본다.

아래쪽의 `sh.helm.release.v1.farm-api.v1`은 헬름이 남긴 기록이다. 릴리스에 손댈 때마다 하나씩 생기고, 끼워 넣은 값과 만들어진 매니페스트가 통째로 들어 있다. 되돌리기는 이 기록으로 한다. 뒤집어 말하면 값에 비밀번호를 적으면 그것도 여기에 남고, 값 파일을 Git에 올리면 저장소에도 남는다. 그래서 `farm-db`는 차트에 넣지 않고 따로 만들었다. 운영의 원본은 [47장](/study/kubernetes/47-supply-chain-secrets)에서 정한 대로 SOPS로 잠가 Git에 둔다.

### 성공했다는데 뜨지 않는다

`values-prod.yaml`의 판을 `"2.0"`으로 고쳐 `helm upgrade farm-api ./farm-api -f values-prod.yaml`을 치면 운영도 2.0이 된다. 다음 날 소라는 손이 미끄러져 없는 판 `"9.9"`를 적어 올렸다.

```bash
helm upgrade farm-api ./farm-api -f values-prod.yaml
kubectl get pods
```

```text
Release "farm-api" has been upgraded. Happy Helming!
…
STATUS: deployed
REVISION: 3
DESCRIPTION: Upgrade complete
…

NAME                        READY   STATUS         RESTARTS   AGE
farm-api-8584667fdc-rgvxh   0/1     ErrImagePull   0          4s
farm-api-f79689cbf-d7kwt    1/1     Running        0          19s
farm-api-f79689cbf-mjdbk    1/1     Running        0          19s
farm-api-f79689cbf-sm5rm    1/1     Running        0          18s
```

[12장](/study/kubernetes/12-first-deploy)에서 본 장면이다. 옛 파드 셋이 버텨 주어 손님은 모르지만 배포는 실패했다. 그런데 헬름은 성공이라 했고 종료 코드도 0이다. 배포를 CI에 맡겼다면 초록불이 켜진 채 모두 퇴근했을 것이다. 헬름이 확인한 것은 API 서버가 매니페스트를 받아 주었다는 데까지다. 되돌리고 이력을 본다.

```bash
helm rollback farm-api
helm history farm-api
```

```text
Rollback was a success! Happy Helming!

REVISION  …  STATUS      CHART           APP VERSION  DESCRIPTION
1         …  superseded  farm-api-0.1.0  2.0          Install complete
2         …  superseded  farm-api-0.1.0  2.0          Upgrade complete
3         …  superseded  farm-api-0.1.0  2.0          Upgrade complete
4         …  deployed    farm-api-0.1.0  2.0          Rollback to 2
```

2번으로 돌아갔다기보다, 2번과 내용이 같은 4번을 새로 만들었다. 번호는 늘 앞으로만 간다.

![1번부터 4번까지 이어지는 리비전에서 4번이 2번의 매니페스트를 다시 쓰는 모습](/images/study-kubernetes/53-revisions-light.png)
![1번부터 4번까지 이어지는 리비전에서 4번이 2번의 매니페스트를 다시 쓰는 모습](/images/study-kubernetes/53-revisions-dark.png)

실패한 3번도 이력에는 멀쩡한 배포처럼 `Upgrade complete`로 남는다. 나중에 `helm rollback farm-api 3`처럼 번호를 골라 되돌릴 때 속기 쉽다. 번호를 적지 않아도 조심할 것이 있다. 헬름은 바로 앞의 리비전으로 갈 뿐 그것이 잘 돌던 것인지는 따지지 않는다. 실패한 배포가 두 번 이어졌다면 이력에서 잘 돌던 번호를 찾아 적는다. 기록은 [열 개까지만](https://helm.sh/docs/helm/helm_upgrade/) 두고 오래된 것부터 지운다.

처음부터 뜨는 것까지 보고 성공이라 말하게 하려면 옵션을 붙인다. `9.9`가 적힌 파일을 다시 올려 본다.

```bash
helm upgrade farm-api ./farm-api -f values-prod.yaml --rollback-on-failure --timeout 20s
```

```text
…
Error: UPGRADE FAILED: release farm-api failed, and has been rolled back due to rollback-on-failure being set: resource Deployment/farm/farm-api not ready. status: InProgress, message: Updated: 1/3
context deadline exceeded
```

![옵션 없이 올리면 API 서버가 받은 때 끝나고, 옵션을 붙이면 파드를 기다렸다가 되돌리고 실패로 끝나는 순서](/images/study-kubernetes/53-deployed-means-light.png)
![옵션 없이 올리면 API 서버가 받은 때 끝나고, 옵션을 붙이면 파드를 기다렸다가 되돌리고 실패로 끝나는 순서](/images/study-kubernetes/53-deployed-means-dark.png)

그림의 위쪽에서 헬름은 매니페스트를 넣자마자 성공이라고 말하고(화살표 3) 자리를 떴다. 아래쪽은 파드가 준비되기를 기다리다가 시간이 다 되자 앞의 것으로 되돌리고, 종료 코드 1로 끝났다. CI에는 늘 이 옵션을 붙인다. 20초는 연습이라 짧게 준 것이고, 실제로는 앱이 뜨는 시간보다 넉넉해야 한다. 적지 않으면 5분이다.

### 설정만 고치면 파드는 그대로다

판을 `"2.0"`으로 바로잡고, `values-prod.yaml` 끝에 `greeting: 모종 철이 시작됐습니다`를 더해 올린다.

```bash
helm upgrade farm-api ./farm-api -f values-prod.yaml
kubectl rollout status deployment/farm-api
kubectl exec deployment/farm-api -- wget -qO- http://farm-api
```

```text
…
deployment "farm-api" successfully rolled out

{"message": "새싹농장에 오신 것을 환영합니다", "version": "2.0", "pod": "farm-api-f79689cbf-sm5rm"}
```

컨피그맵은 바뀌었는데 앱은 옛 인사말을 한다. 21장에서 겪은 대로, 파드의 틀에는 `farm-config`라는 이름만 적혀 있어 롤아웃이 일어나지 않는다. 헬름을 쓸 때는 설정에서 셈한 글자를 파드의 틀에 [함께 적어 둔다](https://helm.sh/docs/howto/charts_tips_and_tricks/). `templates/farm-api.yaml`에서 파드의 `labels` 아래에 넣는다.

```yaml
      annotations:
        checksum/config: {{ include (print $.Template.BasePath "/farm-config.yaml") . | sha256sum }}
```

`include`는 `farm-config.yaml`을 값까지 끼운 모습으로 불러오고, `sha256sum`은 거기서 64글자를 셈해 낸다. 인사말이 한 글자라도 달라지면 이 글자도 달라진다. 파드의 틀이 바뀌었으니 파드가 새로 뜬다. 괄호 안은 `templates/` 폴더의 경로에 파일 이름을 이어 붙인 것이고, 뒤에 혼자 선 점은 지금 가진 값을 모두 넘긴다는 뜻이다. 다른 차트에서도 파일 이름만 바꿔 그대로 베껴 쓰면 된다.

다시 올리고, 옛 파드가 `preStop`의 10초를 채우고 물러난 뒤에 불러 보면 인사말이 바뀌어 있다.

```text
{"message": "모종 철이 시작됐습니다", "version": "2.0", "pod": "farm-api-868b9987bf-f78ks"}
```

### 남이 고친 칸 앞에서 멈춘다

한가한 저녁이라 소라가 `kubectl scale deployment farm-api --replicas=2`로 파드를 줄여 두었다. 그 뒤에 개발자가 같은 차트를 올린다.

```bash
helm upgrade farm-api ./farm-api -f values-prod.yaml
```

```text
…
Error: UPGRADE FAILED: conflict occurred while applying object farm/farm-api apps/v1, Kind=Deployment: Apply failed with 1 conflict: conflict with "kubectl" with subresource "scale" using apps/v1: .spec.replicas
```

[15장](/study/kubernetes/15-kubectl-apply)에서 `kubectl apply`는 소라가 바꾼 수를 말없이 되돌렸다. 헬름 4는 새로 까는 릴리스를 서버 쪽 적용으로 넣으므로, 남이 적은 칸을 만나면 멈추고 묻는다. 소라가 줄인 것은 그날 저녁뿐이었고 값 파일의 셋이 맞으니, `--force-conflicts`를 붙여 칸을 가져온다.

```bash
helm upgrade farm-api ./farm-api -f values-prod.yaml --force-conflicts
kubectl rollout status deployment/farm-api
kubectl get deployment farm-api
```

```text
…
deployment "farm-api" successfully rolled out

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     3            3           62s
```

셋으로 돌아왔고 이 칸의 주인도 헬름이 되었으니, 누가 다시 고치기 전에는 걸리지 않는다. HPA가 파드 수를 고치는 앱도 같은 자리에서 걸리는데, 그때는 가져오지 말고 차트에서 `replicas`를 뺀다([29장](/study/kubernetes/29-hpa)). 골격으로 나오는 차트도 HPA를 켜면 그 줄을 적지 않게 되어 있다.

멈춰 주지도 않아서 더 위험한 실수가 하나 있다. 급하다고 값 파일 없이 판만 적어 올리는 것이다.

```bash
helm upgrade farm-api ./farm-api --set image.tag=1.0
kubectl get deployment,pdb
```

```text
…
NAME                       READY   UP-TO-DATE   AVAILABLE   AGE
deployment.apps/farm-api   1/1     1            1           67s
```

파드가 하나로 줄고 PodDisruptionBudget은 사라졌다. 값을 아무것도 주지 않으면 헬름은 지난번 값을 그대로 쓰지만, 하나라도 주면 나머지를 잊고 기본값에서 다시 시작한다. 그래서 올릴 때는 언제나 값 파일을 함께 준다. 이런 일로 막혔을 때 화면의 말로 찾아볼 수 있게 모았다.

| 화면에 나온 말 | 까닭 | 할 일 |
|---|---|---|
| `cannot be imported` | 헬름이 만들지 않은 것이 있다 | 지우거나 `--take-ownership` |
| `conflict with …` | 남이 고친 칸이다 | 차트에서 빼거나 `--force-conflicts` |
| `another operation … is in progress` | 앞의 명령이 도중에 끊겼다 | `helm rollback` |
| `additional properties … not allowed` | 값의 이름이 틀렸다 | 철자를 고친다 |
| `mapping values are not allowed` | 끼운 결과가 YAML이 아니다 | `quote`와 들여쓰기 확인 |

셋째 줄은 CI가 배포 도중에 꺼졌을 때 나온다. 릴리스가 `pending-upgrade`에 머물러 있어 다음 배포가 모두 막히는데, `helm rollback`을 한 번 치면 풀린다.

### 되돌려도, 지워도 돌아오지 않는 것

되돌리기가 명령 하나로 끝나니 무엇이든 돌아올 것 같지만, 돌아가는 것은 매니페스트뿐이다. 2.0이 데이터베이스의 테이블을 고쳤다면 `helm rollback`은 앱만 1.0으로 돌려놓는다. 고쳐진 테이블은 그대로 있고, 1.0은 자기가 모르는 테이블을 만난다.

지울 때는 거꾸로 남는 것이 있다. `helm uninstall`은 이력까지 지우지만 다음은 저마다 다르다.

| 차트로 생긴 것 | 지운 뒤 | 까닭 |
|---|---|---|
| 스테이트풀셋이 만든 PVC | 남는다 | 헬름이 만든 것이 아니다 |
| 템플릿에 적은 PVC | 지워진다 | 릴리스에 든 것이다 |
| `crds/` 폴더의 CRD | 남는다 | 헬름이 일부러 두고 간다 |
| 템플릿에 적은 CRD | 지워진다 | 릴리스에 든 것이다 |
| `--create-namespace`의 방 | 남는다 | 릴리스에 들지 않는다 |

남는 쪽은 치우면 그만이고, 무서운 것은 지워지는 쪽이다. 템플릿에 적은 PVC에는 `helm.sh/resource-policy: keep`이라는 애너테이션을 붙여야 디스크가 남는다. 넷째 줄은 더 크게 번진다. CRD는 클러스터에 새 종류의 오브젝트를 더하는 것인데([58장](/study/kubernetes/58-crd)), 이것이 지워지면 사람이 만들어 둔 그 종류의 오브젝트까지 모두 함께 사라진다. 데이터베이스를 돌보는 도구를 지우다가 데이터베이스를 잃는 사고가 이렇게 난다. 지우기 전에 `helm get manifest 이름 | grep '^kind'`로 무엇이 들어 있는지 훑어본다.

`crds/`의 것은 지워지지 않는 대신 `helm upgrade`를 해도 [고쳐지지 않는다](https://helm.sh/docs/chart_best_practices/custom_resource_definitions/). 차트의 판을 올릴 때 CRD가 바뀌었는지 안내문을 읽고 손으로 넣는다.

## 5. 남의 차트 쓰기

우리 앱 하나만 보면 헬름이 조금 무거워 보일 수도 있다. 널리 쓰이는 까닭은 남이 만든 프로그램을 깔 때 드러난다. [36장](/study/kubernetes/36-ingress)에서 깐 Traefik은 연습하려고 추린 파일이었다. 운영에서는 만든 곳이 내놓은 차트를 쓴다. 차트는 컨테이너 이미지처럼 레지스트리에 올려 두고 받아 쓰며, `oci://`로 시작하는 주소가 그것이다. 깔기 전에 기본값부터 받아 본다.

```bash
CHART=oci://ghcr.io/traefik/helm/traefik
helm show values $CHART --version 43.4.0 > traefik-defaults.yaml
wc -l traefik-defaults.yaml
grep -nE 'isDefaultClass|^  kubernetes(CRD|Gateway):' traefik-defaults.yaml
```

```text
…
    1865 traefik-defaults.yaml

137:  isDefaultClass: true
328:  kubernetesCRD:
391:  kubernetesGateway:
```

1,865줄을 다 읽지는 않는다. 맨 왼쪽에 붙은 이름만 훑으며 우리와 어긋날 기본값을 찾는다. `isDefaultClass: true`는 클래스를 적지 않은 인그레스까지 Traefik이 맡겠다는 뜻이다. `kubernetesCRD`는 Traefik에만 있는 오브젝트를 쓰는 기능인데 새싹농장은 쓰지 않는다. 바꿀 것만 우리 파일에 적는다.

```yaml
# traefik-values.yaml
deployment:
  replicas: 2
ingressClass:
  isDefaultClass: false       # 클래스를 적지 않은 인그레스는 맡지 않는다
providers:
  kubernetesCRD:
    enabled: false            # Traefik만의 오브젝트는 쓰지 않는다
resources:
  requests:
    cpu: 50m
    memory: 64Mi
  limits:
    memory: 128Mi
```

그다음에는 우리 차트에서 하던 대로 무엇이 만들어지는지 펼쳐 본다.

```bash
helm template traefik $CHART --version 43.4.0 -n traefik -f traefik-values.yaml | grep -E '^kind|image:'
```

```text
…
kind: ServiceAccount
kind: ClusterRole
kind: ClusterRoleBinding
kind: Role
kind: RoleBinding
kind: Service
kind: Deployment
        image: docker.io/traefik:v3.8.3
kind: IngressClass
```

이 목록에서 오래 볼 것은 `ClusterRole`이다. 펼쳐 보면 모든 네임스페이스의 시크릿을 읽는 권한이 들어 있다. 인증서를 읽어야 하는 문지기라서 필요한 권한이지만, 차트를 까는 것은 만든 이에게 그만큼의 권한을 주는 일이다. 그럴 만한 곳인지 확인하고 깐다.

```bash
helm install traefik $CHART --version 43.4.0 -n traefik --create-namespace \
  --skip-crds -f traefik-values.yaml --wait
```

20초쯤 지나 Traefik 파드 둘이 떴다. `--version`으로 판을 못 박지 않으면 다음에 깔 때 다른 것이 들어온다. `--skip-crds`는 차트의 `crds/`에 든 CRD 스물다섯 개를 빼라는 옵션이다. 쓰지 않을 것인 데다 4절에서 본 대로 지워도 남는다. 다 보았으면 `helm uninstall traefik -n traefik`과 `kubectl delete namespace traefik`으로 치운다.

### 믿을 수 있나

차트는 누구나 만들어 올릴 수 있다. 깔기 전에 셋을 본다.

- 프로그램을 만든 곳의 공식 문서가 가리키는 주소인가. 검색해서 나온 차트는 이름만 같은 남의 것일 수 있다.
- 어떤 권한을 달라고 하는가. 방금처럼 펼쳐서 `ClusterRole`과 `hostPath`, `privileged`가 있는지 찾는다.
- 이미지를 어디서 받는가. 차트가 멀쩡해도 이미지가 사라지면 뜨지 않는다.

셋째는 정말 있었던 일이다. 널리 쓰이던 Bitnami는 2025년에 판 번호가 붙은 무료 이미지를 [거두어들였다](https://github.com/bitnami/containers/issues/83267). 그 차트로 띄운 앱은 새 노드로 옮겨 가는 순간 이미지를 받지 못했다. 오래 쓸 차트라면 차트와 이미지를 회사의 레지스트리에 옮겨 두고 거기서 받는다.

우리가 만든 차트도 같은 길로 나눠 준다. `helm package farm-api`가 파일 하나로 묶고, `helm push farm-api-0.1.0.tgz oci://registry.saessak.example/charts`가 [레지스트리에 올린다](https://helm.sh/docs/topics/registries/). 옛 글에 자주 나오는 `helm repo add`는 목록 파일을 두고 받아 가던 예전 방식이고, `oci://` 주소에는 필요 없다.

차트 안에 다른 차트를 넣을 수도 있다. `Chart.yaml`의 `dependencies`에 이름과 판과 주소를 적고 `helm dependency update`를 치면 `charts/` 폴더로 받아 온다. 이렇게 딸린 차트를 서브차트(subchart)라고 하고, 값은 그 이름 아래에 적어 넘긴다. 편해 보이지만 한 릴리스로 묶여 함께 올라가고 함께 지워진다. 데이터베이스처럼 앱보다 오래 살아야 하는 것은 따로 깐다.

연습한 것을 치운다. 다음 장은 빈자리에서 시작한다.

```bash
helm uninstall farm-api
helm uninstall farm-api -n farm-test
```

::: tip 핵심 정리
- 같은 줄은 차트에 한 번만 적고, 환경마다 다른 것만 값 파일에 적는다. 값 파일에 있는 줄은 모두 일부러 다르게 둔 것이다.
- 넣기 전에 `helm template`으로 펼쳐 본다. 따옴표 빠진 판 번호와 철자가 틀린 값은 오류 없이 지나간다.
- `deployed`는 API 서버가 받아 주었다는 말이다. CI에는 `--rollback-on-failure`와 `--timeout`을 붙인다.
- 올릴 때마다 값 파일을 함께 준다. `--set` 하나만 주면 나머지가 기본값으로 돌아간다.
- 되돌리기는 매니페스트만 되돌린다. 데이터와 볼륨은 그대로이고, 템플릿에 적은 PVC와 CRD는 지울 때 함께 사라진다.
- 남의 차트는 기본값을 훑고, 펼쳐서 권한을 보고, 판을 못 박아 깐다.
:::

## 문제로 확인하기

::: quiz 확인
CI가 `helm upgrade farm-web ./farm-web -f values-prod.yaml`을 돌렸고 작업은 초록불로 끝났다. 잠시 뒤의 모습이다. 바른 설명은 무엇인가?

```text
NAME                        READY   STATUS             RESTARTS   AGE
farm-web-5d8f7c9b6-k2x4m    0/1     CrashLoopBackOff   3          70s
farm-web-7b6d9f5c44-9qzrt   1/1     Running            0          2d
farm-web-7b6d9f5c44-w7hnp   1/1     Running            0          2d
```

1. 헬름이 실패를 알아채고 옛 파드 둘을 되돌려 놓은 것이다
2. 헬름은 API 서버가 받아 준 것까지만 보고 성공이라 했다
3. 파드가 다 뜨면 저절로 끝나므로 기다리면 된다
4. 종료 코드가 0이니 `helm history`에는 `failed`로 남는다

답: 2

옵션이 없으면 헬름은 파드가 뜨는지 기다리지 않는다. 옛 파드 둘이 남아 있는 것은 헬름이 아니라 디플로이먼트의 롤아웃이 새 파드를 기다리느라 멈춘 덕분이다.

이력에는 `deployed`로 남으니 나중에 되돌릴 때 이 번호를 고르지 않게 조심한다. CI의 명령에 `--rollback-on-failure --timeout`을 붙이면 이런 배포가 빨간불로 끝난다.
:::

::: quiz 확인
`values.yaml`에는 `replicas: 1`, `values-prod.yaml`에는 `replicas: 4`와 `image.tag: "3.1"`이 적혀 있다. 운영은 이 값 파일로 깔았다. 밤에 급히 `helm upgrade farm-api ./farm-api --set image.tag=3.2`를 쳤다. 디플로이먼트의 파드는 몇 개가 되는가?

답: 1 | 1개 | 하나 | 한 개

값을 하나라도 주면 지난번에 준 값을 이어받지 않고 차트의 `values.yaml`에서 다시 시작한다. 판은 3.2가 되지만 4라고 적은 파일을 주지 않았으므로 파드 수는 기본값 1이다.

`-f values-prod.yaml --set image.tag=3.2`라고 쳤다면 넷이 그대로다. 급한 일이 지나가면 값 파일에도 3.2를 적어 둔다.
:::

::: quiz 확인
어떤 차트를 지우려고 한다. `helm get manifest`로 보니 `CustomResourceDefinition`과 `PersistentVolumeClaim`이 들어 있고, `helm.sh/resource-policy` 애너테이션은 없다. `helm uninstall`을 하면 어떻게 되는가?

1. 둘 다 남으므로 나중에 손으로 치워야 한다
2. PVC는 지워지고 CRD는 헬름이 두고 간다
3. CRD는 지워지고 PVC는 남는다
4. 둘 다 지워지고, 그 CRD로 만든 오브젝트도 함께 사라진다

답: 4

`helm get manifest`에 나온다는 것은 템플릿에서 만들어져 릴리스에 들어 있다는 뜻이다. 릴리스에 든 것은 모두 지워진다. CRD가 사라지면 사람이 따로 만든 그 종류의 오브젝트도 남지 못한다.

헬름이 두고 가는 것은 차트의 `crds/` 폴더에 든 CRD와, 스테이트풀셋이 만든 PVC다. 이 둘은 `helm get manifest`에 나오지 않는다.
:::

## 다음 챕터

[Kustomize](/study/kubernetes/54-kustomize)에서는 같은 문제를 템플릿 없이 푼다. 매니페스트에 구멍을 뚫지 않고 바탕을 그대로 둔 채, 다른 줄만 위에 덧씌운다.
