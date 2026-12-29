---
title: "게이트웨이 API"
description: "문과 규칙을 나눠 적어 저마다 자기 것만 고친다. 인그레스가 못 하던 경로 고치기, 새 판에 10퍼센트만 보내기, 네임스페이스를 건너는 길까지 Traefik으로 돌려 보고, 인그레스에서 옮겨 가는 순서를 정한다."
date: 2026-12-24
tags: [쿠버네티스, 게이트웨이 API, HTTPRoute, 카나리, ingress2gateway]
prev: /study/kubernetes/36-ingress
next: /study/kubernetes/38-network-policy
---

# 게이트웨이 API

## 면접 질문

::: details Q1. (기본) 게이트웨이 API는 인그레스와 무엇이 다른가?
한 오브젝트에 몰려 있던 것을 셋으로 나눴다. 어떤 프록시가 받을지는 `GatewayClass`, 포트와 인증서 같은 문은 `Gateway`, 요청을 어디로 보낼지는 `HTTPRoute`에 적는다. 고치는 사람이 다르니 권한도 따로 줄 수 있다. 애너테이션에 기대던 경로 고치기, 비율로 나누기, 머리말로 가르기도 정해진 칸으로 들어왔다. 쿠버네티스에 들어 있지 않으므로 CRD와 컨트롤러를 깔아야 쓸 수 있다.
:::

::: details Q2. (기본) 파드 수로 하는 카나리와 HTTPRoute의 weight로 하는 카나리는 어떻게 다른가?
서비스 하나 뒤에 두 판을 섞으면 비율이 파드 수로 정해진다. 100번에 한 번만 보내려면 파드가 백 개 있어야 한다. `HTTPRoute`는 판마다 서비스를 따로 두고 `weight`로 비율을 적으므로 파드 수와 상관이 없다. 새 판이 파드 하나뿐이어도 10퍼센트만 보낼 수 있고, 되돌릴 때는 숫자만 고친다. 연결이 아니라 요청마다 세는 것도 다르다. 다만 문을 지나온 요청에만 걸리고, 클러스터 안에서 서비스를 바로 부르는 요청은 나누지 않는다.
:::

::: details Q3. (심화) 라우트가 Accepted인데 요청이 실패한다. 무엇을 보는가?
`Accepted`는 문이 이 라우트를 받아 주었다는 뜻일 뿐이다. 다음으로 `ResolvedRefs`를 본다. `False`면 가리킨 서비스가 없거나 다른 네임스페이스의 것이라 허락이 없는 것이고, 그 규칙에 걸린 요청은 500을 받는다. `PartiallyInvalid`가 `True`면 구현이 모르는 기능을 쓴 규칙이 빠진 것이다. 문이 여럿이면 하나에만 붙어도 `Accepted`가 되므로, 게이트웨이의 `attachedRoutes`로 문마다 몇 개가 붙었는지도 센다.
:::

::: details Q4. (심화) 다른 네임스페이스의 라우트를 받으려면 무엇이 필요한가?
양쪽이 서로 허락해야 한다. 라우트가 남의 문에 붙으려면 게이트웨이의 `allowedRoutes`가 그 네임스페이스를 받아 주어야 한다. 기본은 같은 네임스페이스만이다. 라우트가 남의 서비스를 가리키려면 서비스가 있는 네임스페이스에 `ReferenceGrant`가 있어야 한다. 허락은 늘 빌려주는 쪽이 적는다. 그래서 라우트를 만들 권한만으로는 남의 앱을 밖에 열 수 없다.
:::

::: details Q5. (심화) ingress-nginx에서 게이트웨이 API로 멈추지 않고 옮기려면 어떻게 하는가?
옛 문을 그대로 둔 채 새 문을 옆에 세운다. `ingress2gateway`로 초안을 만들고, 도구가 옮기지 못했다고 알려 준 애너테이션을 손으로 채운다. DNS를 바꾸기 전에 `curl --resolve`로 새 문의 주소를 찍어 시험한다. 결과가 같으면 DNS를 새 주소로 바꾸고, 옛 문으로 오는 요청이 끊긴 것을 로그로 본 다음 지운다. 문제가 생기면 DNS만 되돌리면 된다.
:::

::: info 학습 목표
- `GatewayClass`, `Gateway`, `HTTPRoute`를 누가 맡고 왜 나눴는지 설명할 수 있다.
- 게이트웨이와 라우트를 적어 요청을 받고, 넘기면서 경로를 고칠 수 있다.
- 라우트의 상태를 읽어 어디서 막혔는지 진단할 수 있다.
- 새 판에 요청의 일부만 보내고, 다른 네임스페이스의 앱을 같은 문으로 받을 수 있다.
- 인그레스에서 게이트웨이 API로 옮기는 순서를 계획할 수 있다.
:::

::: tip 시작하기 전에
[36장](/study/kubernetes/36-ingress)에서 깐 Traefik과 게이트웨이 API의 CRD, 시크릿 `farm-tls`와 `farm.crt`를 그대로 쓴다. `kubectl -n traefik port-forward service/traefik 8080:80 8443:443`을 켜 둔 창이 닫혔다면 다시 연다.
:::

`/api`를 떼지 못한 채로 며칠이 지났다. 그사이 사고가 하나 있었다. 개발자가 API에 새 경로를 하나 열려고 `farm-ingress.yaml`을 고치다가 `tls` 세 줄을 함께 지웠다. `apply`는 `configured`라고만 했다. 몇 분 뒤 민지가 인증서 경고가 뜬 화면을 찍어 보냈다.

개발자를 탓할 일은 아니었다. 경로 한 줄을 더하는 사람에게 인증서까지 든 파일을 열게 한 것이 문제였다.

## 1. 한 파일을 셋이 고치지 않게

`farm-ingress.yaml`에는 성격이 다른 것 셋이 섞여 있다. 어떤 프록시로 받을지, 문에 어떤 포트와 인증서를 달지, 어느 요청을 어느 앱으로 보낼지다. 첫째는 클러스터를 세울 때 한 번 정하고 만다. 둘째는 소라가 가끔 고친다. 셋째는 개발자가 배포할 때마다 바뀐다. **게이트웨이 API**(Gateway API)는 이 셋을 서로 다른 오브젝트로 떼어 놓는다.

![GatewayClass는 클러스터를 세운 사람이, Gateway는 소라가, HTTPRoute는 개발자가 맡고 라우트가 위쪽 문에 붙는 모습](/images/study-kubernetes/37-three-owners-light.png)
![GatewayClass는 클러스터를 세운 사람이, Gateway는 소라가, HTTPRoute는 개발자가 맡고 라우트가 위쪽 문에 붙는 모습](/images/study-kubernetes/37-three-owners-dark.png)

화살표는 누가 누구의 이름을 적는지를 나타낸다. **게이트웨이**(Gateway)는 어떤 클래스로 만들지 적고, **라우트**(route)는 어느 게이트웨이에 붙을지 적는다. HTTP 요청의 라우트가 `HTTPRoute`다. 앱이 늘면 라우트만 늘고 문은 그대로다.

오브젝트가 나뉘면 권한도 나눌 수 있다. 무엇을 해도 되는지 적은 권한 목록을 롤이라고 하는데([43장](/study/kubernetes/43-auth-rbac)), 개발자에게 `HTTPRoute`만 고칠 수 있는 롤을 주면 실수로라도 인증서를 건드리지 못한다.

이 종류들은 쿠버네티스에 들어 있지 않다. 그래서 36장에서 `standard-install.yaml`로 먼저 더했다. 이렇게 클러스터에 새로 더하는 오브젝트의 종류를 CRD라고 하며, 자세한 것은 [58장](/study/kubernetes/58-crd)이 맡는다. 클래스는 `traefik.yaml`이 만들어 두었다.

```bash
kubectl get gatewayclass
```

```text
NAME      CONTROLLER                      ACCEPTED   AGE
traefik   traefik.io/gateway-controller   True       80s
```

인그레스클래스와 닮았는데 `ACCEPTED`라는 칸이 더 있다. Traefik이 이 클래스를 맡겠다고 답한 것이다. 게이트웨이 API의 오브젝트에는 이렇게 맡은 쪽의 답이 적힌다. 잘못 적어도 조용하던 인그레스와 가장 크게 달라지는 점이고, 2절에서 이 답을 읽어 고장을 찾는다.

## 2. 첫 길 내기

소라의 몫부터 적는다. 문은 80번과 443번에 하나씩 둘이다.

```yaml
# farm-gateway.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: Gateway
metadata:
  name: farm
spec:
  gatewayClassName: traefik
  listeners:                    # 문의 목록
    - name: http
      protocol: HTTP
      port: 80
    - name: https
      protocol: HTTPS
      port: 443
      tls:
        certificateRefs:
          - name: farm-tls      # 36장에서 만든 시크릿
```

`listeners`의 한 항목이 문 하나이고, **리스너**(listener)라고 부른다. 36장의 인그레스는 지우고 시작한다. 같은 이름의 요청을 둘이 함께 받으면 어느 쪽이 답했는지 헷갈린다. 파일은 5절에서 다시 쓰니 남겨 둔다.

```bash
kubectl delete ingress farm
kubectl apply -f farm-gateway.yaml
kubectl get gateway
```

```text
ingress.networking.k8s.io "farm" deleted from farm namespace

gateway.gateway.networking.k8s.io/farm created

NAME   CLASS     ADDRESS   PROGRAMMED   AGE
farm   traefik             True         2s
```

`PROGRAMMED`가 `True`면 적은 내용이 Traefik에 들어간 것이다. `ADDRESS`는 36장에서처럼 로드밸런서가 주소를 받아야 채워진다.

문은 열렸고 규칙은 아직 없다. 이제 개발자의 몫을 적는다.

```yaml
# farm-web-route.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: farm-web
spec:
  parentRefs:
    - name: farm                        # 이 게이트웨이에 붙는다
  hostnames: [farm.saessak.example]
  rules:
    - backendRefs:                      # 조건이 없으면 모든 요청을
        - name: farm-web                # 이 서비스로
          port: 80
```

```bash
kubectl apply -f farm-web-route.yaml
curl -H 'Host: farm.saessak.example' http://localhost:8080/
curl --cacert farm.crt --resolve farm.saessak.example:8443:127.0.0.1 https://farm.saessak.example:8443/
```

두 번 모두 새싹농장의 첫 화면이 나온다. 라우트는 게이트웨이의 이름만 적었으므로 문 둘에 다 붙었고, 이 파일에는 인증서 이야기가 한 줄도 없다. 개발자가 무엇을 지우더라도 민지의 화면에 경고가 뜰 일은 없다. 휴대폰 앱이 쓰던 `api.saessak.example`도 이런 라우트를 하나 더 적으면 되는데, 모양이 같으니 여기서는 줄인다.

### 경로를 고쳐 넘기기

36장에서 막힌 일을 다시 해 본다. `farm-web-route.yaml`의 `rules`에 규칙을 하나 더 이어 적는다.

```yaml
    - matches:
        - path:
            type: PathPrefix
            value: /api                   # /api로 시작하면
      filters:
        - type: URLRewrite                # 넘기기 전에 경로를 고친다
          urlRewrite:
            path:
              type: ReplacePrefixMatch    # 맞은 앞부분을
              replacePrefixMatch: /       # /로 바꾼다
      backendRefs:
        - name: farm-api
          port: 80
```

`matches`가 조건이고 `backendRefs`가 갈 곳이다. 그 사이의 `filters`가 인그레스에는 없던 자리로, 넘기기 전에 요청에 할 일을 적는다.

```bash
kubectl apply -f farm-web-route.yaml
curl -i -H 'Host: farm.saessak.example' http://localhost:8080/api/fields
```

```text
httproute.gateway.networking.k8s.io/farm-web configured

HTTP/1.1 200 OK
…
Server: BaseHTTP/0.6 Python/3.14.11

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
```

`/api/fields`로 불렀는데 farm-api가 `/fields`로 알아듣고 답했다. `Server`에 nginx가 아니라 파이썬이 적힌 것을 보면 farm-web을 거치지도 않았다. 이제 farm-web의 nginx 설정에서 `/api/`를 빼도 되지만, 뒤의 장들이 그 길을 쓰니 그대로 둔다.

::: details 평문으로 온 손님을 HTTPS로 돌려보내려면
36장의 남은 빈칸도 `filters`로 채운다. 80번 문에만 붙는 라우트를 하나 두고 돌려보내는 필터를 적는다. `sectionName`이 붙을 리스너를 고르는 칸이다.

```yaml
# to-https.yaml: 이름이 to-https인 HTTPRoute의 spec
spec:
  parentRefs:
    - name: farm
      sectionName: http
  hostnames: [farm.saessak.example]
  rules:
    - filters:
        - type: RequestRedirect
          requestRedirect: {scheme: https, statusCode: 301}
```

`farm-web` 라우트의 `parentRefs`에는 `sectionName: https`를 적어 443번 문에만 붙인다. 그러면 평문으로 온 요청은 `301`과 `Location: https://farm.saessak.example/api/fields`를 받는다. 이 장의 나머지는 명령을 짧게 하려고 평문으로 부르니, 해 보았다면 되돌려 둔다.
:::

### 답을 읽는 법

인그레스에서는 서비스의 이름을 틀려도 아무 말이 없었다. 라우트에서 같은 실수를 해 본다. `farm-api`를 `farm-apii`로 고쳐 넣고 `/api/fields`를 부르면 500이 온다. `kubectl get httproute`에는 이름만 나오므로 `describe`의 맨 아래를 본다.

```bash
kubectl describe httproute farm-web
```

```text
…
Status:
  Parents:
    Conditions:
      …
      Reason:                Accepted
      Status:                True
      Type:                  Accepted
      …
      Message:               Cannot load HTTPBackendRef farm/farm-apii: getting service: service "farm-apii" not found
      …
      Reason:                BackendNotFound
      Status:                False
      Type:                  ResolvedRefs
```

답이 둘이다. `Accepted`는 문이 이 라우트를 받아 주었는지, `ResolvedRefs`는 라우트가 가리킨 것을 모두 찾았는지를 말한다. 받아 주기는 했는데 갈 곳을 못 찾았고, 그 까닭까지 적혀 있다. `Accepted`만 보고 다 되었다고 여기면 이 고장을 놓친다. 이름을 고쳐 다시 넣어 둔다.

둘 다 `True`인데 엉뚱하게 도는 때도 있다. Traefik처럼 게이트웨이 API를 받아 주는 프로그램을 구현(implementation)이라고 하는데, 방금 쓴 `URLRewrite`는 적는 칸은 표준이어도 [모든 구현이 꼭 지원해야 하는 기능은 아니다](https://gateway-api.sigs.k8s.io/reference/api-types/httproute/). 33장의 cloud-provider-kind도 게이트웨이를 받을 줄 안다. 같은 라우트를 그쪽에 붙여 보니 `Accepted`와 `ResolvedRefs`가 모두 `True`인데 `/api/fields`가 farm-web으로 갔다. 까닭은 셋째 답에 있었다.

```text
      Message:               Dropped Rule(s): rule[1] has unsupported filter type "URLRewrite"
      …
      Reason:                UnsupportedValue
      Status:                True
      Type:                  PartiallyInvalid
```

`PartiallyInvalid`는 규칙 가운데 일부를 빼고 받아 주었다는 뜻이다. `/api` 규칙이 통째로 빠졌으니 모든 요청을 받는 규칙이 대신 받았다. 그래서 구현을 고를 때는 쓰려는 기능이 되는지부터 [지원표](https://gateway-api.sigs.k8s.io/docs/implementations/versions/v1.7/)에서 찾아본다. 이미 깐 것이라면 클래스에게 물어볼 수도 있다.

```bash
kubectl get gatewayclass traefik -o jsonpath='{.status.supportedFeatures[*].name}' | tr ' ' '\n' | grep Rewrite
```

```text
HTTPRouteBackendURLRewrite
HTTPRouteHostRewrite
HTTPRoutePathRewrite
```

## 3. 나눠 보내기

개발자가 farm-api 2.1을 내놓았다. [20장](/study/kubernetes/20-deployment)에서는 카나리를 하나 띄워 같은 서비스 뒤에 섞었다. 비율은 파드 수로 정해져서, 셋 가운데 하나면 손님의 3분의 1이 새 판을 만났다. 이번에는 비율을 숫자로 적는다. 그러려면 새 판을 따로 가리킬 수 있어야 하므로 서비스를 하나 더 둔다.

```yaml
# farm-api-canary.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: farm-api-canary
spec:
  replicas: 1
  selector:
    matchLabels:
      app: farm-api-canary
  template:
    metadata:
      labels:
        app: farm-api-canary      # farm-api 서비스가 고르지 않는 라벨
    spec:
      containers:
        - name: api
          image: farm-api:2.0
          env:
            - name: APP_VERSION   # 2.1을 구운 셈 치고 번호만 바꾼다
              value: "2.1"
---
apiVersion: v1
kind: Service
metadata:
  name: farm-api-canary
spec:
  selector:
    app: farm-api-canary
  ports:
    - port: 80
      targetPort: 8080
```

20장의 카나리는 `app: farm-api` 라벨을 함께 달아 같은 서비스에 섞였다. 여기서는 라벨이 달라서 `farm-api`를 부르는 앱들은 새 판을 만나지 않는다. 비율은 라우트에 적는다. `/api` 규칙의 `backendRefs`를 이렇게 고친다.

```yaml
      backendRefs:
        - name: farm-api
          port: 80
          weight: 90
        - name: farm-api-canary
          port: 80
          weight: 10
```

```bash
kubectl apply -f farm-api-canary.yaml
kubectl rollout status deployment/farm-api-canary
kubectl apply -f farm-web-route.yaml
for i in $(seq 200); do curl -s -H 'Host: farm.saessak.example' http://localhost:8080/api/; done \
  | grep -o '"version": "[^"]*"' | sort | uniq -c
```

```text
…
 180 "version": "2.0"
  20 "version": "2.1"
```

파드는 셋과 하나인데 요청은 90과 10으로 갈렸다. Traefik은 차례로 섞어 보내서 딱 맞아떨어졌고, 구현에 따라서는 조금 어긋날 수 있다. `weight`는 백분율이 아니라 [합에서 차지하는 몫](https://gateway-api.sigs.k8s.io/guides/user-guides/traffic-splitting/)이라 9와 1로 적어도 같다. 지켜보며 50과 50, 0과 100으로 옮겨 가고, 이상하면 100과 0으로 되돌린다. 파드를 새로 띄우거나 지우지 않으니 되돌리는 데 걸리는 시간이 없다시피 하다.

![HTTPRoute가 요청을 두 서비스에 90과 10으로 나누고, x-canary 머리말이 있으면 새 판으로만 보내는 모습](/images/study-kubernetes/37-split-light.png)
![HTTPRoute가 요청을 두 서비스에 90과 10으로 나누고, x-canary 머리말이 있으면 새 판으로만 보내는 모습](/images/study-kubernetes/37-split-dark.png)

아래쪽 길은 개발자가 쓴다. 열에 하나 걸리기를 기다리지 않고 새 판을 콕 집어 부르고 싶을 때, 정해 둔 머리말을 달면 늘 새 판으로 보내는 규칙이다. `/api` 규칙을 하나 더 복사해 조건을 더하고, 갈 곳을 카나리 하나로 둔다.

```yaml
    - matches:
        - path:
            type: PathPrefix
            value: /api
          headers:
            - name: x-canary
              value: "yes"
      # … filters는 앞의 /api 규칙과 같다
      backendRefs:
        - name: farm-api-canary
          port: 80
```

```bash
kubectl apply -f farm-web-route.yaml
for i in 1 2 3; do curl -s -H 'Host: farm.saessak.example' -H 'x-canary: yes' http://localhost:8080/api/; done
```

```text
…
{…, "version": "2.1", "pod": "farm-api-canary-5f5794ddf4-vdr8q"}
{…, "version": "2.1", "pod": "farm-api-canary-5f5794ddf4-vdr8q"}
{…, "version": "2.1", "pod": "farm-api-canary-5f5794ddf4-vdr8q"}
```

`/api` 규칙이 둘인데 헷갈리지 않는 까닭은 조건이 더 자세한 쪽이 이기기 때문이다. 경로가 긴 쪽을 먼저 보고, 같으면 맞은 머리말이 많은 쪽을 고른다. 파일에 적은 차례는 상관이 없다.

### 연결이 아니라 요청마다

90과 10은 요청을 세어 나눈 것이다. [34장](/study/kubernetes/34-kube-proxy)에서 서비스는 연결을 맺을 때 한 번만 파드를 골랐고, 오래 이어 둔 연결은 한 파드에 몰렸다. 문을 지나는 요청은 어떨까. curl은 주소에 `[1-6]`을 적으면 연결 하나로 여섯 번을 이어 보낸다. `-v`가 찍는 말에서 연결에 관한 줄만 함께 남긴다.

```bash
curl -sv -H 'Host: farm.saessak.example' 'http://localhost:8080/api/?n=[1-6]' 2>&1 \
  | grep -E 'Reusing|pod'
```

```text
{…, "version": "2.0", "pod": "farm-api-589659794b-hjsm6"}
* Reusing existing http: connection with host localhost
{…, "version": "2.0", "pod": "farm-api-589659794b-mg9kj"}
* Reusing existing http: connection with host localhost
{…, "version": "2.0", "pod": "farm-api-589659794b-9gh2x"}
…
```

연결은 하나인데 답한 파드는 매번 다르다. Traefik은 손님의 연결을 자기가 받고, 그 안의 요청을 하나씩 꺼내 파드를 새로 고른다. gRPC처럼 연결을 오래 쓰는 앱을 고루 나누려면 이렇게 요청을 읽는 것이 사이에 있어야 한다. 다만 밖에서 이 문을 지나온 요청만 그렇다. 클러스터 안에서 farm-web이 `http://farm-api`를 부르면 여전히 34장의 규칙을 탄다. 안쪽까지 이렇게 하는 것이 [60장](/study/kubernetes/60-service-mesh)의 서비스 메시다.

다 보았으면 `weight`와 머리말 규칙을 지워 라우트를 2절의 모습으로 되돌리고, `kubectl delete -f farm-api-canary.yaml`로 카나리를 거둔다.

## 4. 네임스페이스를 건너기

모종을 나눠 주는 행사를 앞두고 개발자가 행사 페이지를 만들었다. 철이 지나면 통째로 지우려고 `event`라는 네임스페이스를 따로 두었다. 주소는 `event.saessak.example`이고, 밭 목록만은 `farm`의 farm-api에서 가져온다. 이 페이지 하나 때문에 로드밸런서를 또 세울 수는 없으니 소라의 문을 함께 쓴다.

```bash
kubectl create namespace event
kubectl -n event create deployment event-web --image=nginx:1.29-alpine
kubectl -n event expose deployment event-web --port=80
```

라우트는 `event`에 두고, 문과 farm-api가 있는 `farm`을 가리킨다.

```yaml
# event-route.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: HTTPRoute
metadata:
  name: event
  namespace: event
spec:
  parentRefs:
    - name: farm
      namespace: farm           # 남의 네임스페이스에 있는 문
  hostnames: [event.saessak.example]
  rules:
    - backendRefs:
        - name: event-web
          port: 80
    - matches:
        - path:
            type: PathPrefix
            value: /fields
      backendRefs:
        - name: farm-api
          namespace: farm       # 남의 네임스페이스에 있는 서비스
          port: 80
```

넣고 불러 보면 첫 화면도 `/fields`도 404다. 상태를 읽어 보면 막힌 곳이 두 군데다. `Accepted`는 `False`에 까닭이 `NotAllowedByListeners`이고, `ResolvedRefs`도 `False`에 `RefNotPermitted`다. 문이 받아 주지 않았고, farm-api를 가리킬 허락도 없다.

당연한 일이다. 라우트를 만들 수 있다는 것만으로 아무 네임스페이스에서나 `farm.saessak.example`의 요청을 가로채거나 farm-api를 밖에 열 수 있다면 큰일이다. 그래서 [빌려주는 쪽이 허락을 적어야](https://gateway-api.sigs.k8s.io/docs/concepts/security/) 건널 수 있다.

![event의 라우트가 farm의 문에 붙으려면 게이트웨이의 allowedRoutes가, farm의 서비스를 가리키려면 ReferenceGrant가 있어야 하는 모습](/images/study-kubernetes/37-handshake-light.png)
![event의 라우트가 farm의 문에 붙으려면 게이트웨이의 allowedRoutes가, farm의 서비스를 가리키려면 ReferenceGrant가 있어야 하는 모습](/images/study-kubernetes/37-handshake-dark.png)

보라색 화살표 둘이 네임스페이스를 건너는 자리다. 둘 다 받는 쪽인 `farm`에 허락이 적혀 있어야 통한다. 첫째 허락은 소라가 문에 적는다. `farm-gateway.yaml`에서 `http` 리스너의 `port: 80` 아래에 이어 적는다.

```yaml
      allowedRoutes:
        namespaces:
          from: Selector                # 라벨로 고른 네임스페이스만
          selector:
            matchExpressions:
              - key: kubernetes.io/metadata.name
                operator: In
                values: [farm, event]
```

`kubernetes.io/metadata.name`은 쿠버네티스가 네임스페이스마다 이름을 값으로 달아 두는 라벨이다. 다시 넣으면 행사 페이지가 열린다. `/fields`는 아직 500이다. 둘째 허락은 farm-api를 가진 쪽이 **ReferenceGrant**로 적는다. 누가 무엇을 가리켜도 되는지 적은 허가증이고, 서비스와 같은 `farm`에 둔다.

```yaml
# farm-api-grant.yaml
apiVersion: gateway.networking.k8s.io/v1
kind: ReferenceGrant
metadata:
  name: event-to-farm-api
spec:
  from:                         # event의 HTTPRoute가
    - group: gateway.networking.k8s.io
      kind: HTTPRoute
      namespace: event
  to:                           # farm-api 서비스를 가리켜도 된다
    - group: ""                 # 서비스의 API 그룹은 이름이 없다(14장)
      kind: Service
      name: farm-api
```

허락을 하나씩 더할 때마다 상태에 남은 까닭과 돌아온 답이 이렇게 바뀌었다.

| 더한 것 | 상태에 남은 까닭 | `/` | `/fields` |
|---|---|---:|---:|
| 없음 | `NotAllowedByListeners`, `RefNotPermitted` | 404 | 404 |
| `allowedRoutes` | `RefNotPermitted` | 200 | 500 |
| `ReferenceGrant` | 없음 | 200 | 200 |

404는 문이 이 이름을 모른다는 말이고, 500은 문까지는 들어왔는데 갈 곳이 막혔다는 말이다. 행사가 끝나면 `event` 네임스페이스를 지우고 `farm`의 허락 둘도 거둔다.

::: warning 허락을 적다가 내 앱을 쫓아낸다
`allowedRoutes`를 적지 않았을 때의 기본값은 같은 네임스페이스만 받는 `Same`이다. `from: Selector`를 적으면 기본값은 사라지고 적은 것만 남는다. `values`에 `event`만 적었더니 행사 페이지는 열렸는데 `farm.saessak.example`이 404가 되었다. farm-web의 라우트가 80번 문에서 떨어진 것이다.

이때 farm-web 라우트의 `Accepted`는 여전히 `True`였다. 손대지 않은 443번 문에는 붙어 있었기 때문이다. 문마다 라우트가 몇 개 붙었는지는 게이트웨이가 안다.

```bash
kubectl get gateway farm -o jsonpath='{range .status.listeners[*]}{.name} {.attachedRoutes}{"\n"}{end}'
```

`http`에 1이 나왔다. farm-web과 event가 모두 붙었다면 2여야 한다.
:::

## 5. 인그레스에서 옮겨 가기

새싹농장은 인그레스가 하나뿐이라 새로 적는 편이 빨랐다. 몇 해 동안 인그레스를 수십 개 쌓은 곳이라면 사정이 다르다. 게이트웨이 API 프로젝트가 내놓은 [ingress2gateway](https://github.com/kubernetes-sigs/ingress2gateway)가 인그레스를 읽어 게이트웨이와 라우트로 적어 준다. `brew install ingress2gateway`로 깔거나 저장소의 릴리스에서 받는다. 남겨 둔 36장의 파일을 넣어 본다.

```bash
ingress2gateway print --providers=traefik --input-file farm-ingress.yaml
```

```text
…
kind: HTTPRoute
metadata:
  …
  name: farm-farm-saessak-example
spec:
  hostnames:
  - farm.saessak.example
  parentRefs:
  - name: traefik
  rules:
  - backendRefs:
    - name: farm-web
      port: 80
…
```

클러스터에 넣지는 않고 화면에 적어 주기만 한다. 덜어 낸 위쪽에는 게이트웨이도 하나 있는데, 이름과 포트마다 리스너를 하나씩 두어 넷이 되었다. 뜻은 같으니 다듬어 쓰면 된다. 36장의 파일이 이렇게 깔끔하게 옮겨진 것은 애너테이션이 없었기 때문이다. ingress-nginx에서 경로를 떼려고 흔히 쓰던 `rewrite-target: /$2`가 달린 인그레스를 넣으면 경고가 나온다.

```text
WARN  Failed to apply metadata.annotations."nginx.ingress.kubernetes.io/rewrite-target" …
      Path rewrites with capture group references are not supported
```

이 줄을 읽지 않고 결과만 넣으면 `/api`가 붙은 채로 앱에 간다. 36장에서 본 그 404다. 2절의 `URLRewrite`로 손수 바꿔 적어야 한다. ingress-nginx에는 [적지 않아도 저절로 걸리던 동작](https://kubernetes.io/blog/2026/02/27/ingress-nginx-before-you-migrate/)도 여럿이다. 정규식을 적은 경로는 대소문자를 가리지 않고 앞부분만 맞아도 통했다. 옮긴 뒤에 어떤 주소만 404가 나면 이런 자리를 의심한다.

그래서 한 번에 갈아 끼우지 않는다. 옛 문을 둔 채 새 문을 옆에 세우고, DNS로 손님을 옮긴다.

![옛 컨트롤러와 새 게이트웨이가 같은 파드로 이어진 채 나란히 떠 있고, DNS가 옛 주소에서 새 주소로 바뀌는 모습](/images/study-kubernetes/37-migrate-light.png)
![옛 컨트롤러와 새 게이트웨이가 같은 파드로 이어진 채 나란히 떠 있고, DNS가 옛 주소에서 새 주소로 바뀌는 모습](/images/study-kubernetes/37-migrate-dark.png)

두 문이 같은 파드를 가리키므로 앱은 건드릴 것이 없다. 순서는 이렇다.

1. 인그레스를 변환하고 경고를 모두 읽는다. 못 옮긴 애너테이션을 필터로 바꿔 적는다.
2. 새 컨트롤러를 깔고 게이트웨이와 라우트를 넣는다. 로드밸런서가 하나 더 생겨 새 주소가 나온다. 옛 인그레스는 그대로 둔다.
3. 시험한다. `curl --resolve farm.saessak.example:443:새주소`로 부르면 DNS를 바꾸지 않고도 새 문을 두드릴 수 있다. 옛 문과 새 문에 같은 요청을 보내 답을 견준다.
4. DNS에 적어 둔 유효 시간을 미리 줄여 놓고 새 주소로 바꾼다. 탈이 나면 옛 주소로 되돌린다.
5. 옛 문의 로그에 요청이 끊기면 인그레스와 옛 컨트롤러를 지운다.

### 치우는 순서

다음 장에는 문이 필요 없으니 두 장에 걸쳐 만든 것을 치운다. 라우트와 게이트웨이를 먼저 지우고, 그다음 컨트롤러, 마지막이 CRD다.

```bash
kubectl delete httproute,gateway,referencegrant --all
kubectl delete namespace event
kubectl delete -f traefik.yaml
kubectl delete -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml
```

```text
httproute.gateway.networking.k8s.io "farm-web" deleted from farm namespace
gateway.gateway.networking.k8s.io "farm" deleted from farm namespace
referencegrant.gateway.networking.k8s.io "event-to-farm-api" deleted from farm namespace

namespace "event" deleted

…
customresourcedefinition.apiextensions.k8s.io "httproutes.gateway.networking.k8s.io" deleted
…
```

마지막 줄은 여럿이 쓰는 클러스터에서 함부로 치지 않는다. 종류를 지우면 그 종류로 만든 것이 모든 네임스페이스에서 함께 지워진다. 남은 라우트가 있어도 묻지 않는다. `farm-gateway.yaml`과 `farm-web-route.yaml`은 [62장](/study/kubernetes/62-capstone)에서 앱을 한 벌로 올릴 때 다시 만나니 버리지 않는다.

::: tip 핵심 정리
- 게이트웨이 API는 프록시의 종류(`GatewayClass`), 문(`Gateway`), 규칙(`HTTPRoute`)을 나눠 적는다. 맡은 사람과 권한도 그대로 나뉜다.
- 경로 고치기, 돌려보내기, 비율, 머리말 조건이 애너테이션이 아니라 정해진 칸으로 들어왔다. 다만 꼭 지원해야 하는 기능과 골라서 지원하는 기능이 있으니 구현의 지원표를 본다.
- 라우트의 상태는 셋을 본다. 문이 받았는가(`Accepted`), 갈 곳을 찾았는가(`ResolvedRefs`), 빠진 규칙은 없는가(`PartiallyInvalid`).
- `weight`는 파드 수와 상관없이 요청마다 비율을 나눈다. 되돌릴 때는 숫자만 고친다.
- 네임스페이스를 건너려면 빌려주는 쪽이 허락한다. 문은 `allowedRoutes`로, 서비스는 `ReferenceGrant`로 연다.
- 옮길 때는 새 문을 옆에 세워 시험하고 DNS로 옮긴다. 변환 도구의 경고를 읽지 않으면 애너테이션이 하던 일이 사라진다.
:::

## 문제로 확인하기

::: quiz 확인
farm-api 파드가 둘, farm-api-canary 파드도 둘 떠 있다. 라우트에는 이렇게 적었다.

```yaml
      backendRefs:
        - name: farm-api
          port: 80
          weight: 3
        - name: farm-api-canary
          port: 80
          weight: 1
```

문을 지나 400번을 부르면 farm-api-canary는 몇 번쯤 답하는가?

답: 100 | 100번 | 약 100번 | 100번쯤

`weight`는 합에서 차지하는 몫이다. 합이 4이고 그 가운데 1이므로 4분의 1이다. 파드가 둘씩이라는 것은 셈에 들어가지 않는다.

200번이라고 답했다면 서비스 하나 뒤에 두 판을 섞은 20장의 카나리로 셈한 것이다. 새 판에 몇 번이나 갈지 정하는 것은 숫자이고, 파드 수는 그만큼을 견딜 수 있는지를 정한다.
:::

::: quiz 확인
2절의 `farm-web` 라우트를 다른 구현의 게이트웨이에 붙였다. `kubectl describe httproute farm-web`의 끝에서 까닭과 상태만 추리면 이렇다.

```text
Accepted=True          Accepted
ResolvedRefs=True      ResolvedRefs
PartiallyInvalid=True  UnsupportedValue: Dropped Rule(s): rule[1] has unsupported filter type "URLRewrite"
```

이때 `/api/fields`로 온 요청은 어떻게 되는가?

1. 문이 라우트를 받지 않았으므로 404가 난다
2. 경로를 고치지 않은 채 farm-api로 간다
3. 갈 곳을 찾지 못해 500이 난다
4. 조건이 없는 규칙에 맞아 farm-web으로 간다

답: 4

모르는 필터만 건너뛰는 것이 아니라 그 규칙이 통째로 빠졌다. 남은 규칙은 조건 없이 모두 farm-web으로 보내는 것 하나이므로 그쪽이 받는다. farm-web의 nginx가 아직 `/api/`를 넘겨 주고 있다면 밭 목록까지 멀쩡히 나와서 더 늦게 알아챈다.

2번처럼 되었다면 farm-api가 없는 주소라고 답했을 것이다. 3번의 500은 `ResolvedRefs`가 `False`일 때 나온다.
:::

::: quiz 확인
`notice` 네임스페이스의 라우트가 `farm`의 게이트웨이에 붙어, 첫 화면은 `notice`의 서비스로 보내고 `/fields`는 `farm`의 `farm-api`로 보낸다. 첫 화면은 200인데 `/fields`만 500이고, 상태에는 `ResolvedRefs=False`, `RefNotPermitted`가 적혀 있다. 무엇을 해야 하는가?

1. `notice`에 `farm-api`를 가리키는 ReferenceGrant를 만든다
2. `farm`에 `notice`의 HTTPRoute를 받아 주는 ReferenceGrant를 만든다
3. 게이트웨이의 `allowedRoutes`에 `notice`를 더한다
4. farm-api의 서비스를 `type: LoadBalancer`로 바꾼다

답: 2

허락은 빌려주는 쪽이 적는다. 서비스가 `farm`에 있으니 허가증도 `farm`에 둔다. 1번처럼 빌리는 쪽이 스스로 적은 허락은 아무 힘이 없다. 그것이 통한다면 누구나 남의 서비스를 밖에 열 수 있다.

첫 화면이 200이므로 라우트는 이미 문에 붙어 있다. 3번은 `NotAllowedByListeners`가 나왔을 때 할 일이다.
:::

## 다음 챕터

[네트워크 폴리시](/study/kubernetes/38-network-policy)에서는 거꾸로 길을 막는다. 바깥의 문은 하나로 모았지만 클러스터 안에서는 여전히 누구나 누구에게나 말을 걸 수 있다. farm-web이 뚫리면 데이터베이스까지 닿는 이 구조를 좁혀 본다.
