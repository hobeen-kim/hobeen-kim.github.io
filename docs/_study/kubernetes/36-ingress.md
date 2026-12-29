---
title: "인그레스"
description: "주소 하나로 여러 앱을 받는다. 규칙만 적으면 아무 일도 생기지 않는 까닭을 보고, 컨트롤러를 깔아 이름과 경로로 요청을 나누고 인증서를 단다. 인그레스로 못 하는 일과 ingress-nginx의 은퇴까지 짚는다."
date: 2026-12-24
tags: [쿠버네티스, 인그레스, Traefik, TLS, ingress-nginx]
prev: /study/kubernetes/35-cluster-dns
next: /study/kubernetes/37-gateway-api
---

# 인그레스

## 면접 질문

::: details Q1. (기본) 인그레스와 인그레스 컨트롤러는 어떻게 다른가?
인그레스는 어떤 이름과 경로로 온 요청을 어느 서비스로 보낼지 적어 둔 규칙이다. 규칙은 스스로 아무 일도 하지 않는다. 그 규칙을 지켜보다가 제 설정에 옮기고, 실제로 요청을 받아 나누는 프로그램이 인그레스 컨트롤러다. 디플로이먼트의 컨트롤러와 달리 클러스터에 들어 있지 않아서 골라 깔아야 한다. 컨트롤러가 없는 클러스터에 인그레스를 넣으면 오류도 이벤트도 없이 `ADDRESS`가 빈 채로 남는다.
:::

::: details Q2. (기본) type: LoadBalancer 서비스가 있는데 인그레스를 왜 쓰는가?
로드밸런서 서비스는 앱마다 로드밸런서와 공인 주소가 하나씩 생기기 때문이다. 33장의 로드밸런서는 주소와 포트까지만 보므로, 한 주소로 들어온 요청이 어느 앱을 찾는지 가르지 못한다. 인그레스 컨트롤러는 HTTP 요청을 읽어 `Host` 머리말과 경로로 앱을 가른다. 그래서 로드밸런서 하나를 컨트롤러 앞에만 두고 여러 앱이 함께 쓴다. 인증서도 이 자리 한곳에서 관리한다. HTTP가 아닌 것은 인그레스로 나눌 수 없다.
:::

::: details Q3. (기본) pathType의 Prefix와 Exact는 무엇이 다른가?
`Exact`는 경로가 글자까지 똑같을 때만 맞고, `Prefix`는 앞부분이 맞으면 그 아래까지 맞는다. 다만 글자가 아니라 `/`로 나눈 마디로 견준다. `Prefix`로 적은 `/fields`는 `/fields/7`에 맞지만 `/fieldsX`에는 맞지 않는다. 여러 규칙이 함께 맞으면 긴 경로가 이긴다.
:::

::: details Q4. (심화) 인그레스에서 TLS를 끝낸다는 것은 무슨 뜻이고, 그 뒤의 통신은 어떻게 되는가?
손님과 맺은 암호화 연결을 컨트롤러가 받아 풀고, 파드에는 평문 HTTP로 넘긴다는 뜻이다. 인증서와 개인 키를 `kubernetes.io/tls` 시크릿에 담아 인그레스와 같은 네임스페이스에 두고 `tls`에서 가리킨다. 앱마다 인증서를 넣지 않아도 되는 대신, 클러스터 안의 구간은 암호화되지 않는다. 그 구간까지 지켜야 하면 서비스 메시 같은 것이 따로 필요하다.
:::

::: details Q5. (심화) ingress-nginx가 은퇴했다. 인그레스를 쓰면 안 되는가?
은퇴한 것은 컨트롤러 하나이지 인그레스 API가 아니다. API는 그대로 남아 있고 다른 컨트롤러로 계속 쓸 수 있다. 다만 새 기능은 더해지지 않으므로, 새로 만드는 길이라면 게이트웨이 API로 시작한다. ingress-nginx를 쓰는 클러스터는 사정이 다르다. 2026년 3월 뒤로 보안 수정이 나오지 않는데 손님의 요청을 맨 앞에서 받는 자리이므로, 다른 컨트롤러나 게이트웨이 API로 옮긴다.
:::

::: info 학습 목표
- 로드밸런서와 인그레스 컨트롤러가 요청의 어디까지 읽고 넘기는지 비교할 수 있다.
- 인그레스만 넣었을 때 아무 일도 생기지 않는 까닭을 설명하고, 컨트롤러를 깔아 요청이 지나가게 할 수 있다.
- 이름과 경로로 요청을 나누고, 404를 낸 것이 컨트롤러인지 앱인지 가려낼 수 있다.
- 인증서를 시크릿에 담아 HTTPS로 받을 수 있다.
- 표준 인그레스로 못 하는 일을 들고, 지금 무엇으로 길을 낼지 고를 수 있다.
:::

::: tip 시작하기 전에
[21장](/study/kubernetes/21-configmap-secret)의 farm-api와 farm-web이 떠 있으면 된다. [33장](/study/kubernetes/33-nodeport-loadbalancer)에서 본 로드밸런서와 `<pending>`을 아는 것으로 보고 시작한다. 노트북에서는 `curl`과 `openssl`을 쓴다.
:::

33장에서 소라는 바깥에 문을 열 앱이 farm-web 하나라고 했다. 그 말은 일주일을 못 갔다. 개발자가 휴대폰 앱을 만들기 시작하면서, 앱이 부를 수 있게 API도 `api.saessak.example`로 열어 달라고 한 것이다. farm-api의 서비스에도 `type: LoadBalancer`를 적으면 되는 일이지만 소라는 손을 멈췄다. 다음 달에는 관리자 화면이, 그다음 달에는 또 무엇이 올지 모른다.

## 1. 앱마다 로드밸런서를 둘 수는 없다

로드밸런서는 공짜가 아니다. [52장](/study/kubernetes/52-managed-kubernetes)에서 셈해 볼 AWS의 값으로는 하나에 한 달 $16이 넘는다. 주소와 인증서와 방화벽 규칙도 하나마다 따로 챙겨야 한다. 로드밸런서 하나로 두 앱을 받을 수는 없을까.

33장의 로드밸런서는 연결이 어느 주소의 몇 번 포트로 왔는지만 보고 노드로 넘긴다. 두 이름을 한 주소에 걸어 두면, 화면을 찾아온 민지도 밭 목록을 찾아온 휴대폰 앱도 똑같이 그 주소의 같은 포트로 들어온다. 로드밸런서에게는 둘을 가를 거리가 없다.

어느 앱을 찾는지는 연결에 실려 오는 HTTP 요청에 적혀 있다. 휴대폰 앱이 밭 목록을 부를 때 보내는 글은 이렇게 시작한다.

```text
GET /fields HTTP/1.1
Host: api.saessak.example
```

둘째 줄의 `Host`는 부른 쪽이 어떤 이름을 보고 찾아왔는지 적는 머리말이다. 이 줄을 읽으면 어느 앱을 찾는지 알 수 있고, 첫 줄을 읽으면 그 앱의 어디를 찾는지까지 안다. 그러니 문 앞에 요청을 읽고 알맞은 앱으로 넘겨 주는 프로그램을 하나 두면 된다. 이렇게 가운데서 요청을 받아 대신 넘기는 프로그램을 **프록시**(proxy)라고 한다. farm-web의 nginx가 `/api/`로 온 요청을 farm-api에 넘기던 것도 프록시의 일이었다.

![왼쪽은 앱마다 로드밸런서가 하나씩 있고, 오른쪽은 로드밸런서 하나와 프록시 하나가 이름을 보고 두 앱으로 나누는 모습](/images/study-kubernetes/36-one-door-light.png)
![왼쪽은 앱마다 로드밸런서가 하나씩 있고, 오른쪽은 로드밸런서 하나와 프록시 하나가 이름을 보고 두 앱으로 나누는 모습](/images/study-kubernetes/36-one-door-dark.png)

오른쪽에서는 앱이 늘어도 로드밸런서가 그대로다. 느는 것은 프록시가 읽을 규칙뿐이다.

nginx를 하나 더 띄우고 그 규칙을 손으로 적어도 되기는 한다. 그러면 앱이 하나 늘 때마다 누군가 설정 파일을 고치고, 돌고 있는 nginx에게 다시 읽혀야 한다. 쿠버네티스에서는 다른 일들과 같은 방식으로 푼다. 규칙은 오브젝트로 적어 두고, 프록시를 규칙에 맞추는 일은 프로그램에게 맡긴다.

## 2. 규칙과 일꾼

규칙을 적는 오브젝트가 **인그레스**(Ingress)다. 밖에서 안으로 들어오는 길이라는 뜻이다. `farm-ingress.yaml`을 새로 만들어 farm-web으로 가는 길부터 적는다.

```yaml
# farm-ingress.yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: farm
spec:
  ingressClassName: traefik           # 이 규칙을 맡을 일꾼의 이름
  rules:
    - host: farm.saessak.example      # 이 이름으로 온 요청 가운데
      http:
        paths:
          - path: /                   # 이 경로에 맞는 것을
            pathType: Prefix
            backend:
              service:                # 이 서비스로 보낸다
                name: farm-web
                port:
                  number: 80
```

`pathType`은 3절에서 본다. `ingressClassName`에 이름을 적어 둔 일꾼은 아직 클러스터에 없다. 없는 채로 넣으면 어떻게 될까.

```bash
kubectl apply -f farm-ingress.yaml
kubectl get ingress
kubectl describe ingress farm
```

```text
ingress.networking.k8s.io/farm created

NAME   CLASS     HOSTS                  ADDRESS   PORTS   AGE
farm   traefik   farm.saessak.example             80      0s

…
Rules:
  Host                  Path  Backends
  ----                  ----  --------
  farm.saessak.example
                        /   farm-web:80 (10.244.2.132:80,10.244.1.182:80)
Annotations:            <none>
Events:                 <none>
```

오류도 없고 이벤트도 없다. 그런데 `ADDRESS`가 비어 있고, 몇 분을 기다려도 그대로다. 33장의 `<pending>`과 같은 사정이다. [16장](/study/kubernetes/16-controllers)에서 보았듯 오브젝트는 바라는 모습을 적어 둔 것이고, 그것을 보고 움직이는 쪽은 컨트롤러다. 디플로이먼트의 컨트롤러는 클러스터에 처음부터 들어 있지만 인그레스를 맡을 컨트롤러는 [따로 골라 깔아야 한다](https://kubernetes.io/docs/concepts/services-networking/ingress-controllers/). 지금은 규칙이 적혀만 있고 읽는 이가 없다.

### 컨트롤러 깔기

**인그레스 컨트롤러**(ingress controller)는 대개 프록시에 규칙을 지켜보는 기능을 붙인 프로그램이다. 클러스터의 인그레스가 바뀌면 제 설정을 거기에 맞추고, 들어온 요청을 설정대로 나눈다. 클라우드가 내놓은 것 가운데는 클러스터 안에 프록시를 띄우는 대신 자기네 로드밸런서에 규칙을 심는 것도 있다.

여기서는 Traefik이라는 프록시를 쓴다. 인그레스와 다음 장의 게이트웨이 API를 혼자서 다 받아 주기 때문이다. 운영에서는 만든 곳이 매니페스트를 한 묶음으로 내놓은 [헬름 차트](https://doc.traefik.io/traefik/setup/kubernetes/)로 까는 편이 낫고([53장](/study/kubernetes/53-helm)), 연습용으로는 꼭 필요한 것만 추린 [`traefik.yaml`](/files/study-kubernetes/traefik.yaml)을 마련해 두었다.

```bash
curl -O https://hobeen-kim.github.io/files/study-kubernetes/traefik.yaml
kubectl apply -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml
kubectl apply -f traefik.yaml
kubectl -n traefik rollout status deployment/traefik
```

```text
customresourcedefinition.apiextensions.k8s.io/backendtlspolicies.gateway.networking.k8s.io created
customresourcedefinition.apiextensions.k8s.io/gatewayclasses.gateway.networking.k8s.io created
…

namespace/traefik created
serviceaccount/traefik created
clusterrole.rbac.authorization.k8s.io/traefik created
clusterrolebinding.rbac.authorization.k8s.io/traefik created
deployment.apps/traefik created
service/traefik created
ingressclass.networking.k8s.io/traefik created
gatewayclass.gateway.networking.k8s.io/traefik created

deployment "traefik" successfully rolled out
```

`apply`가 둘인 것은 37장까지 내다보고 깔기 때문이다. 첫째는 게이트웨이 API가 쓸 오브젝트의 종류를 클러스터에 더한다. `traefik.yaml`의 끝에도 그 종류로 만든 것이 하나 들어 있어서, 순서를 바꾸면 `no matches for kind "GatewayClass"`라며 그것만 거절당한다.

둘째가 진짜 일꾼이다. 네임스페이스 `traefik`을 따로 만들어 Traefik 파드 하나를 띄우고, 모든 네임스페이스의 인그레스와 서비스와 시크릿을 읽을 권한을 준다. 앞에는 손님을 받을 서비스를 세우고, 끝으로 이 일꾼의 이름을 클러스터에 알린다. 마지막 둘을 들여다보자.

```bash
kubectl get ingressclass
kubectl -n traefik get service traefik
```

```text
NAME      CONTROLLER                      PARAMETERS   AGE
traefik   traefik.io/ingress-controller   <none>       3s

NAME      TYPE           CLUSTER-IP     EXTERNAL-IP   PORT(S)                      AGE
traefik   LoadBalancer   10.96.102.59   <pending>     80:32553/TCP,443:32754/TCP   3s
```

**인그레스클래스**(IngressClass)는 일꾼의 이름표다. 클러스터에 컨트롤러가 여럿일 수 있으므로, 인그레스마다 누구에게 맡길지를 이 이름으로 적는다. 아까 `ingressClassName`에 적은 `traefik`이 이것이다. 적지 않으면 [기본으로 정해 둔 클래스](https://kubernetes.io/docs/concepts/services-networking/ingress/#default-ingress-class)가 맡는데, 정해 둔 것이 없으면 아무도 맡지 않는다.

서비스는 33장에서처럼 `<pending>`이다. 클라우드라면 여기에 주소가 나오고, `farm.saessak.example`과 `api.saessak.example`을 모두 그 주소로 걸어 둔다. 로드밸런서는 이것 하나로 끝이다. 노트북에는 만들어 줄 이가 없으니 `port-forward`로 Traefik 앞까지 길을 낸다. 80번과 443번을 함께 열고, 이 창은 장이 끝날 때까지 그대로 둔다.

```bash
kubectl -n traefik port-forward service/traefik 8080:80 8443:443
```

새 창에서 불러 본다. `farm.saessak.example`은 진짜로 등록한 이름이 아니므로 `-H`로 `Host` 머리말을 직접 적는다. 두 번째는 적지 않고 부른다.

```bash
curl -H 'Host: farm.saessak.example' http://localhost:8080/
curl http://localhost:8080/
```

```text
<!doctype html>
<meta charset="utf-8">
<title>새싹농장</title>
<h1>새싹농장</h1>

404 page not found
```

farm-web의 첫 화면이 나왔다. 인그레스를 다시 넣지도 않았다. 새로 뜬 Traefik이 이미 적혀 있던 규칙을 읽은 것이다. 이름을 적지 않은 요청은 맞는 규칙이 없어 문에서 돌아섰다.

![Traefik이 API 서버에서 인그레스와 파드의 주소를 읽어 두고, 손님의 요청을 받아 farm-web 파드로 바로 넘기는 모습](/images/study-kubernetes/36-controller-light.png)
![Traefik이 API 서버에서 인그레스와 파드의 주소를 읽어 두고, 손님의 요청을 받아 farm-web 파드로 바로 넘기는 모습](/images/study-kubernetes/36-controller-dark.png)

점선은 규칙을 읽는 길이고 실선이 요청이 가는 길이다. 규칙에는 서비스의 이름을 적었지만 실선은 서비스의 주소를 지나지 않는다. Traefik은 서비스에서 뒤에 누가 있는지만 알아내고, 요청은 [파드로 바로 보낸다](https://doc.traefik.io/traefik/reference/routing-configuration/kubernetes/ingress/).

`ADDRESS`는 컨트롤러가 떠도 비어 있다. 로드밸런서가 받은 주소를 옮겨 적는 칸이라 노트북에서는 채울 것이 없다. 이 칸이 비었다고 해서 꼭 고장은 아니니, 노트북에서는 불러 보는 것으로 확인한다.

### 손님의 주소는 머리말에

가운데에 프록시가 끼었으니 33장의 걱정이 돌아온다. 농장주의 주소가 farm-web의 로그에 남을까. 방금 온 요청의 로그를 본다.

```bash
kubectl logs -l app=farm-web --prefix --tail=1
```

```text
…
[pod/farm-web-6958588647-98gtl/web] 10.244.1.222 - - [28/Dec/2026:12:39:53 +0000] "GET / HTTP/1.1" 200 89 "-" "curl/8.24.0" "127.0.0.1"
```

맨 앞의 `10.244.1.222`는 Traefik 파드의 주소다. farm-web에 연결을 맺은 것은 Traefik이니 당연하다. 손님의 주소는 줄의 맨 끝에 있다. 프록시는 자기에게 온 연결의 주소를 `X-Forwarded-For`라는 머리말에 적어 넘기고, nginx는 그 값을 여기에 찍는다. 지금은 `port-forward`로 들어와서 `127.0.0.1`이지만 농장주가 바로 들어왔다면 그 사람의 주소가 적힌다. 앞에 로드밸런서가 따로 있으면 Traefik이 본 연결도 로드밸런서의 것이므로, 거기서부터 손님의 주소를 이어 주도록 맞춘다. 이 머리말은 누구나 지어 보낼 수 있으니, 앱은 바로 앞의 프록시가 적은 값만 믿는다.

## 3. 이름과 경로로 나누기

이제 휴대폰 앱의 길을 낸다. farm-api에는 `/fields`와 `/worklogs` 말고도 `/crash`처럼 연습하려고 넣어 둔 주소가 있다. 바깥에 열 것은 앞의 둘뿐이니, `farm-ingress.yaml`의 `rules` 끝에 그 둘만 이어 적는다.

```yaml
    - host: api.saessak.example       # 이름이 다르면 규칙도 따로
      http:
        paths:
          - path: /fields
            pathType: Prefix
            backend:
              service:
                name: farm-api
                port:
                  number: 80
          - path: /worklogs
            pathType: Prefix
            backend:
              service:
                name: farm-api
                port:
                  number: 80
```

경로를 조금씩 바꿔 가며 다섯 번 부른다.

```bash
kubectl apply -f farm-ingress.yaml
for p in /fields /fields/ /fields/7 /fieldsX /crash; do
  echo "$p  $(curl -s -H 'Host: api.saessak.example' http://localhost:8080$p)"
done
```

```text
ingress.networking.k8s.io/farm configured

/fields  [{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
/fields/  {"error": "없는 주소"}
/fields/7  {"error": "없는 주소"}
/fieldsX  404 page not found
/crash  404 page not found
```

밭 목록이 나왔고, 밖에서 `/crash`를 불러 farm-api를 죽일 수도 없다. 나머지 넷은 모두 404인데 적힌 글이 두 가지다. `{"error": "없는 주소"}`는 farm-api가 쓰는 말이다. 규칙에 맞아 앱까지 갔지만 앱에 그런 주소가 없었다. `404 page not found`는 Traefik이 쓰는 말이고, 맞는 규칙이 없어 문에서 돌려보냈다는 뜻이다. 앞의 것이면 앱을 보고, 뒤의 것이면 인그레스를 본다.

`/fields/7`은 지나가고 `/fieldsX`는 막힌 것은 `pathType` 때문이다. `Prefix`는 앞부분이 맞으면 되지만 [글자가 아니라 `/`로 나눈 마디로 견준다](https://kubernetes.io/docs/concepts/services-networking/ingress/#path-types). `/fieldsX`의 첫 마디는 `fields`가 아니라 `fieldsX`여서 맞지 않는다. `Exact`로 바꾸면 더 좁아진다.

| 부른 경로 | `Prefix`인 `/fields` | `Exact`인 `/fields` |
|---|---|---|
| `/fields` | 맞는다 | 맞는다 |
| `/fields/` | 맞는다 | 안 맞는다 |
| `/fields/7` | 맞는다 | 안 맞는다 |
| `/fieldsX` | 안 맞는다 | 안 맞는다 |

셋째 값인 `ImplementationSpecific`은 견주는 법을 컨트롤러에게 맡긴다. 컨트롤러를 바꾸면 뜻도 바뀔 수 있으니 까닭이 없으면 쓰지 않는다. 한 이름에 `/`와 `/fields`를 함께 적어 둘 다 맞을 때는 긴 쪽이 이긴다.

::: warning 겹치는 경로는 불러서 확인한다
모든 컨트롤러가 규격을 그대로 지키지는 않는다. Traefik은 처음 설정대로라면 `/fieldsX`도 `/fields`에 맞춘다. `traefik.yaml`에 `strictprefixmatching=true`가 들어 있는 까닭이다. 이것을 켜고도 `Prefix`인 `/worklogs`와 `Exact`인 `/worklogs/help`를 함께 적어 보니, 규격과 달리 `/worklogs/help`가 앞의 규칙으로 갔다. 경로를 겹쳐 적었다면 하나씩 불러 본다.
:::

### 문에서 돌아설 때

규칙을 분명히 적었는데 `404 page not found`가 나온다고 하자. 서비스 이름에 오타를 내서 `/worklogs`의 `farm-api`를 `farm-apii`로 적으면 그렇게 된다. `apply`는 이번에도 아무 말이 없다. 틀린 곳은 `describe`의 `Backends`에 나온다.

```bash
kubectl describe ingress farm
```

```text
…
  api.saessak.example
              /fields     farm-api:80 (10.244.2.131:8080,10.244.1.180:8080,10.244.1.181:8080)
              /worklogs   farm-apii:80 (<error: services "farm-apii" not found>)
…
Events:                 <none>
```

괄호 안이 요청을 받을 파드들이다. `not found`면 서비스 이름이 틀린 것이고, `()`로 비어 있으면 서비스는 있는데 준비된 파드가 없는 것이다. Traefik은 보낼 곳이 없는 규칙을 빼 버려서 둘 다 404가 난다. 이 자리에 503을 내는 컨트롤러도 있다. 숫자만으로 짐작하지 말고 괄호부터 본다. 확인했으면 이름을 되돌려 다시 넣는다.

## 4. 인증서 달기

지금까지는 `http://`로 불렀다. 이대로 열면 농장주가 보내는 비밀번호가 지나는 길목마다 글자 그대로 보인다. HTTPS로 받으려면 서버에 인증서와 개인 키가 있어야 한다. 인증서는 이 서버가 정말 `farm.saessak.example`의 주인이라는 것을 보증하는 문서이고, 개인 키는 그 주인만 가진 비밀값이다.

앱마다 이 둘을 넣어 줄 필요는 없다. 손님이 암호화해 보낸 요청은 문에서 풀고, 안쪽으로는 암호화하지 않은 글, 곧 평문으로 넘기면 된다. HTTPS에서 암호화를 맡는 약속이 TLS라서 이것을 **TLS 종료**(TLS termination)라고 한다. 진짜 인증서는 인증 기관이 내주지만, 여기서는 연습용으로 스스로 서명한 것을 만든다.

```bash
openssl req -x509 -newkey rsa:2048 -nodes -days 365 \
  -keyout farm.key -out farm.crt -subj "/CN=farm.saessak.example" \
  -addext "subjectAltName=DNS:farm.saessak.example,DNS:api.saessak.example"
kubectl create secret tls farm-tls --cert=farm.crt --key=farm.key
kubectl describe secret farm-tls
```

```text
…
secret/farm-tls created

…
Type:  kubernetes.io/tls

Data
====
tls.crt:  1220 bytes
tls.key:  1704 bytes
```

21장에서 이름만 본 `kubernetes.io/tls` 시크릿이다. 키의 이름이 정해져 있어서 어느 컨트롤러든 `tls.crt`와 `tls.key`를 찾아 쓴다. 인그레스에는 어느 이름에 어느 시크릿을 쓸지 적는다. `ingressClassName` 아래에 세 줄을 더한다.

```yaml
spec:
  ingressClassName: traefik
  tls:                                # 새로 더한 세 줄
    - hosts: [farm.saessak.example, api.saessak.example]
      secretName: farm-tls
  rules:
    # … 그대로
```

부르는 법도 조금 달라진다. 암호화한 연결은 맺는 순간에 찾는 이름을 먼저 밝히고, 서버는 그 이름을 보고 내밀 인증서를 고른다. 그래서 머리말만 꾸며서는 안 되고 이름으로 불러야 한다. `--resolve`는 이 이름의 주소를 curl에게만 일러 주는 옵션이다. 첫 번째는 그냥 부르고, 두 번째는 방금 만든 인증서를 믿으라고 건네준다.

```bash
kubectl apply -f farm-ingress.yaml
curl --resolve farm.saessak.example:8443:127.0.0.1 https://farm.saessak.example:8443/
curl --cacert farm.crt --resolve farm.saessak.example:8443:127.0.0.1 https://farm.saessak.example:8443/
```

```text
ingress.networking.k8s.io/farm configured

curl: (60) SSL certificate problem: self-signed certificate
…

<!doctype html>
…
<h1>새싹농장</h1>
```

첫 번째가 거절된 것은 제대로 된 반응이다. 아무도 보증하지 않은 인증서이기 때문이다. 믿을 인증서를 건네주자 화면이 나왔다. farm-web은 아무것도 고치지 않았고, 요청이 HTTPS로 온 줄도 모른다.

![손님이 이름을 밝히며 연결하면 Traefik이 시크릿의 인증서를 내밀고, 암호를 풀어 farm-web에 평문으로 넘기는 순서](/images/study-kubernetes/36-tls-light.png)
![손님이 이름을 밝히며 연결하면 Traefik이 시크릿의 인증서를 내밀고, 암호를 풀어 farm-web에 평문으로 넘기는 순서](/images/study-kubernetes/36-tls-dark.png)

손님과 Traefik 사이는 암호로 오가고, Traefik과 farm-web 사이인 5번과 6번은 평문이다. 클러스터 안의 구간까지 암호화하는 이야기는 [60장](/study/kubernetes/60-service-mesh)에서 한다.

운영에서 걸리는 것이 셋 있다. 시크릿은 인그레스와 같은 네임스페이스에 있어야 한다. 찾지 못하면 Traefik은 멈추는 대신 `TRAEFIK DEFAULT CERT`라는 제 인증서를 내밀어, 손님의 브라우저에 경고가 뜬다. 인증서에는 끝나는 날이 있다. 사람이 갈아 끼우면 언젠가 잊으므로 [cert-manager](https://cert-manager.io/docs/usage/ingress/)를 깔아 받아 오고 바꾸는 일을 맡기는 것이 보통이다. 마지막으로, `tls`를 적어도 `http://`가 닫히지는 않는다. `http://localhost:8080`으로 부르면 여전히 200이 온다. 평문으로 온 손님을 `https://`로 돌려보내라고 적고 싶은데, 인그레스에는 그럴 칸이 없다.

## 5. 인그레스로 못 하는 일

없는 칸은 그것만이 아니다. farm-web은 지금 화면도 내주고 `/api/`로 온 요청도 farm-api에 넘긴다. 문이 생겼으니 넘기는 일은 문에 맡기고 싶다. `farm.saessak.example`의 `paths`에 `/api`를 더한다. 긴 경로가 이기므로 `/`와 함께 두어도 된다.

```yaml
          - path: /api
            pathType: Prefix
            backend:
              service:
                name: farm-api
                port:
                  number: 80
```

```bash
kubectl apply -f farm-ingress.yaml
curl -H 'Host: farm.saessak.example' http://localhost:8080/api/fields
kubectl logs -l app=farm-api --prefix --tail=1
```

```text
ingress.networking.k8s.io/farm configured

{"error": "없는 주소"}

[pod/farm-api-589659794b-4tfsh/api] {…, "method": "GET", "path": "/api/fields", "status": 404}
…
```

farm-web을 거칠 때는 잘 나오던 밭 목록이 없는 주소가 되었다. farm-api가 답했으니 길은 맞게 났다. 틀어진 것은 받은 경로다. farm-api가 아는 주소는 `/fields`인데 `/api/fields`를 그대로 받았다. nginx는 `proxy_pass http://farm-api/;`의 끝에 붙은 `/` 덕분에 넘기면서 `/api/`를 떼어 주었다. 인그레스에 같은 말을 적을 자리가 있는지 칸을 펼쳐 본다.

```bash
kubectl explain ingress.spec.rules.http.paths --recursive
```

```text
…
FIELDS:
  backend	<IngressBackend> -required-
    …
  path	<string>
  pathType	<string> -required-
…
```

`backend`, `path`, `pathType` 셋이 전부다. 어디로 보낼지는 적을 수 있어도 보내면서 무엇을 고칠지는 적을 수 없다. 새 판에 요청의 10퍼센트만 보내기, 답이 늦으면 끊기, 머리말을 보고 가르기도 마찬가지로 자리가 없다. HTTP가 아닌 것은 아예 받지 못한다. 데이터베이스 접속에는 `Host`도 경로도 없어 규칙에 대어 볼 것이 없으니, 그런 포트를 밖에 열 때는 [33장의 로드밸런서나 노드 포트를 쓴다](https://kubernetes.io/docs/concepts/services-networking/ingress/#what-is-ingress).

그래서 컨트롤러를 만드는 곳마다 저마다의 방법으로 메웠다. 가장 흔한 것이 14장에서 본 애너테이션이다. 인그레스의 `metadata`에 `nginx.ingress.kubernetes.io/…`나 `traefik.ingress.kubernetes.io/…`로 시작하는 줄을 달아 두면 그 컨트롤러가 읽고 따른다. 급한 불은 꺼지지만 값이 든다. 쿠버네티스는 그 줄의 뜻을 모르므로 오타를 내도 오류 없이 들어간다. 컨트롤러를 바꾸는 날에는 줄마다 새로 적어야 한다.

### 가장 널리 쓰이던 컨트롤러의 은퇴

그날이 실제로 왔다. 인그레스 컨트롤러 가운데 가장 널리 쓰이던 ingress-nginx가 [2026년 3월에 은퇴했다](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/). 쿠버네티스 프로젝트가 직접 돌보던 것인데, 여러 해 동안 한두 사람이 퇴근한 뒤에 만들어 왔다. 애너테이션으로 nginx의 설정을 그대로 끼워 넣을 수 있게 한 기능은 한때 장점이었다가 보안 구멍이 되었다. 쿠버네티스의 두 위원회는 1월에 [클라우드 네이티브 환경의 절반쯤이 이것에 기대고 있다](https://kubernetes.io/blog/2026/01/29/ingress-nginx-statement/)며 서둘러 옮기라고 다시 알렸다.

은퇴했다고 깔려 있는 것이 멈추지는 않는다. 그래서 더 위험하다. 손님의 요청을 맨 앞에서 받으면서 시크릿까지 읽을 수 있는 프로그램인데, 구멍이 나와도 고친 판이 나오지 않는다. 내 클러스터에 있는지는 이렇게 찾는다.

```bash
kubectl get pods -A --selector app.kubernetes.io/name=ingress-nginx
```

이름이 비슷한 NGINX Ingress Controller는 F5라는 회사가 만드는 다른 제품이고 은퇴하지 않았다. 인그레스 API도 사라지지 않는다. 쿠버네티스는 [없앨 계획이 없다](https://kubernetes.io/docs/concepts/services-networking/ingress/)고 밝혔다. 다만 더는 고치지도 않는다. 이 절에서 찾은 빈칸은 앞으로도 채워지지 않는다.

그러니 형편에 따라 할 일이 갈린다.

- 길을 새로 낸다면 다음 장의 게이트웨이 API로 시작한다.
- 다른 컨트롤러로 인그레스를 쓰고 있다면 서두르지 않아도 된다. 애너테이션이 늘기 전에 옮길 때를 정해 둔다.
- ingress-nginx를 쓰고 있다면 지금 옮긴다.

방금 더한 `/api` 규칙은 지우고 다시 넣어 둔다. Traefik과 `farm-ingress.yaml`과 인증서는 다음 장에서 이어 쓴다.

::: tip 핵심 정리
- 로드밸런서는 주소와 포트까지만 보고, 인그레스 컨트롤러는 HTTP 요청의 `Host`와 경로까지 읽는다. 그래서 주소 하나로 여러 앱을 받는다.
- 인그레스는 규칙이고 일은 컨트롤러가 한다. 컨트롤러가 없거나 `ingressClassName`이 맞지 않으면 오류도 이벤트도 없이 아무 일이 생기지 않는다.
- `Prefix`는 `/`로 나눈 마디로 견주고, 여럿이 맞으면 긴 경로가 이긴다.
- 404가 나오면 누가 쓴 글인지부터 본다. 컨트롤러의 것이면 `kubectl describe ingress`의 `Backends`를 확인한다.
- TLS는 문에서 끝나고 안쪽은 평문이다. 인증서 시크릿은 인그레스와 같은 네임스페이스에 둔다.
- 경로를 고치거나 비율로 나누는 칸은 표준에 없고 앞으로도 생기지 않는다. ingress-nginx는 은퇴했으니 새 길은 게이트웨이 API로 낸다.
:::

## 문제로 확인하기

::: quiz 확인
다른 회사의 매니페스트를 받아 새 클러스터에 넣었다. farm-web과 서비스는 잘 떠 있고 Traefik도 돌고 있는데, `farm.saessak.example`로 부르면 `404 page not found`만 나온다. `kubectl get ingress`와 `kubectl get ingressclass`의 출력을 이어 붙이면 이렇다.

```text
NAME   CLASS   HOSTS                  ADDRESS   PORTS   AGE
farm   nginx   farm.saessak.example             80      12m

NAME      CONTROLLER                      PARAMETERS   AGE
traefik   traefik.io/ingress-controller   <none>       3d
```

무엇을 고쳐야 하는가?

1. farm-web의 서비스를 `type: LoadBalancer`로 바꾼다
2. `pathType`을 `Exact`로 바꾼다
3. `ingressClassName`을 `traefik`으로 바꾼다
4. farm-web의 파드를 다시 띄운다

답: 3

이 인그레스는 `nginx`라는 일꾼에게 맡겨져 있는데 클러스터에 그런 이름표가 없다. Traefik은 제 이름이 적힌 규칙만 읽으므로 이 규칙이 있는 줄도 모르고, 찾아온 요청에는 맞는 규칙이 없다고 답한다. 없는 클래스를 적어도 `apply`는 거절하지 않는다.

`ADDRESS`가 빈 것만 보고 1번을 고르기 쉽다. farm-web의 서비스는 컨트롤러가 파드를 찾는 데 쓸 뿐이라 `ClusterIP`로 충분하다.
:::

::: quiz 확인
`farm.saessak.example`에 규칙을 둘 적었다. Traefik은 이 장의 `traefik.yaml`로 깔았다.

```yaml
          - path: /
            pathType: Prefix
            backend: {service: {name: farm-web, port: {number: 80}}}
          - path: /worklogs
            pathType: Prefix
            backend: {service: {name: farm-api, port: {number: 80}}}
```

`/worklogs-2025`를 부르면 어느 서비스로 가는가?

답: farm-web

`Prefix`는 글자가 아니라 마디로 견준다. `/worklogs-2025`의 첫 마디는 `worklogs-2025`이고 `worklogs`와 다르다. 둘째 규칙에 맞지 않으니 모든 경로에 맞는 `/`가 받는다.

앞의 글자가 같다고 farm-api를 고르면 `/worklogs/2025`와 헷갈린 것이다. 그쪽은 첫 마디가 `worklogs`라 둘째 규칙이 받는다.
:::

::: quiz 확인
인그레스에 `tls`를 적고 나니 브라우저가 인증서 경고를 띄운다. 어떤 인증서가 왔는지 보니 주인의 이름이 `TRAEFIK DEFAULT CERT`다. 인그레스는 `farm`에 있고, `kubectl get secret -A`로 찾은 시크릿은 하나뿐이다.

```text
NAMESPACE   NAME       TYPE                DATA   AGE
traefik     farm-tls   kubernetes.io/tls   2      5m
```

까닭은 무엇인가?

1. 시크릿이 인그레스와 다른 네임스페이스에 있다
2. 인증서의 기한이 끝났다
3. Traefik에게 시크릿을 읽을 권한이 없다
4. 시크릿의 종류가 `Opaque`가 아니다

답: 1

인그레스의 `secretName`에는 네임스페이스를 적을 칸이 없고, 늘 자기 네임스페이스에서 찾는다. `farm`에 그런 시크릿이 없으니 Traefik은 제가 가진 기본 인증서를 내밀었다. 시크릿을 `farm`에 만들면 풀린다.

기한이 끝났다면 경고는 떠도 내가 만든 인증서가 왔을 것이다. 인증서를 담는 종류는 `kubernetes.io/tls`가 맞다.
:::

## 다음 챕터

[게이트웨이 API](/study/kubernetes/37-gateway-api)에서는 `/api`를 떼어 farm-api에 넘기는 일부터 마저 한다. 문과 규칙을 나눠 적어 저마다 자기 것만 고치고, 새 판에 요청을 조금만 보내고, 다른 네임스페이스의 앱까지 한 문으로 받는다.
