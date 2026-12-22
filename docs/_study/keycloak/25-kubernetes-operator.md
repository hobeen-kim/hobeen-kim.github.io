---
title: "쿠버네티스와 Operator"
description: "Keycloak을 쿠버네티스에 올릴 때 사람이 챙겨야 할 일을 Operator에 맡기고, 들어오는 길과 Realm, 자원, 저장소 관리가 닿는 범위를 정한다."
date: 2026-12-22
tags: [Keycloak, Kubernetes, Operator, GitOps]
prev: /study/keycloak/24-clustering
next: /study/keycloak/26-database-performance
---

# 쿠버네티스와 Operator

::: info 학습 목표
- Keycloak을 Deployment로 올렸을 때 남는 일을 짚고, Operator가 그 가운데 무엇을 대신하는지 설명할 수 있다.
- DB와 주소와 TLS를 정한 `Keycloak` 리소스를 쓰고, 어떤 요청이 Pod까지 닿는지 설명할 수 있다.
- `KeycloakRealmImport`와 Argo CD가 지켜 주는 범위를 구분하고, Realm 설정을 맡길 도구를 고를 수 있다.
- 로그인 수로 CPU를 어림하고, 이미지를 바꿀 때 서버가 멈추는지 판단할 수 있다.
:::

::: tip 시작하기 전에
운영 모드에 필요한 설정은 [23장](/study/keycloak/23-production-config)에, 여러 대가 서로를 찾고 세션을 나누는 방법은 [24장](/study/keycloak/24-clustering)에 있다. Pod, Service, Secret이 낯설면 [쿠버네티스 스터디](/study/kubernetes/)를 먼저 본다. 이 장은 2장의 실습 환경에서 이어지지 않는다. 따라 하려면 쿠버네티스 클러스터와 PostgreSQL이 먼저 있어야 한다. 여기 실은 YAML은 26.8.4의 공식 정의에 맞는지까지 확인했고, 클러스터에 올려 본 결과는 아니다.
:::

24장까지 소라는 Keycloak 두 대를 손으로 띄웠다. 그런데 새싹농장의 웹과 API는 진작부터 쿠버네티스에서 돌고 있고, 둘 다 Deployment에 이미지 이름과 대수를 적는 것으로 충분했다. 계정 서버도 같은 방법으로 옮기면 될까? 파일은 스무 줄이면 쓴다. 하지만 Keycloak은 여러 대가 서로를 찾아 묶이고 새 판이 뜨면서 DB를 고치는 서버라, 띄운 다음에 사람이 챙겨야 할 일이 따라온다. 그 일이 무엇인지 꺼내 본 다음, Keycloak을 잘 아는 프로그램에 맡겨 보자.

## 1. Deployment로 올리면 남는 일

웹을 올리던 방식 그대로 적으면 이런 파일이 된다.

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: keycloak
spec:
  replicas: 2
  selector:
    matchLabels: { app: keycloak }
  template:
    metadata:
      labels: { app: keycloak }
    spec:
      containers:
        - name: keycloak
          image: quay.io/keycloak/keycloak:26.8.4
          args: ["start"]
```

이대로 적용하면 서버가 뜨지 않는다. 23장에서 본 대로 `start`는 DB와 주소와 인증서를 정하라며 멈춘다. 셋을 환경 변수로 채우면 뜨기는 하지만, 그 뒤에도 챙길 일이 셋 남는다.

첫째는 요청을 언제부터 보내도 되느냐다. Keycloak은 뜨는 데 몇 초가 걸리고, 새 판이 DB를 고칠 때는 몇 분이 걸리기도 한다. 쿠버네티스는 따로 일러 주지 않으면 컨테이너가 뜬 것만 보고 로그인 요청을 보내고, 사용자는 오류 화면을 만난다. 그러니 준비가 끝났는지를 `/health/ready`에 물어보라고 적어 두어야 한다. 쿠버네티스가 이렇게 Pod의 상태를 되풀이해 물어보는 것을 탐침(probe)이라고 한다.

둘째는 여러 대가 함께 움직일 때다. Deployment는 Pod 여럿을 한꺼번에 띄우고 한꺼번에 내릴 수 있다. 그런데 로그인 도중의 기록은 Keycloak 몇 대의 메모리에 나뉘어 있어서, 여러 대가 동시에 빠지면 그 기록이 사라진다(24장). 공식 안내서는 한 대씩 차례로 띄우고 내리는 StatefulSet을 쓰라고 하며, Deployment는 지원하지도 권하지도 않는다고 적는다([공식 안내서](https://www.keycloak.org/getting-started/getting-started-scaling-and-tuning)).

셋째는 이미지를 바꿀 때다. Deployment는 새 Pod를 띄운 뒤에 옛 Pod를 내린다. 웹이라면 멈추지 않아서 좋은 방식이다. 하지만 Keycloak의 새 판은 처음 뜰 때 DB의 테이블을 새 모양으로 고친다. 그 순간 아직 돌고 있는 옛 판은 낯선 모양의 DB를 만난다. 그래서 어떤 판은 모두 내린 다음에 올려야 한다.

쿠버네티스는 이런 사정을 모른다. Keycloak을 아는 사람이 옆에 붙어 있어야 하는데, 그 사람이 할 일을 프로그램으로 만들어 쿠버네티스 안에 세워 둔 것이 **Operator**다.

Operator에게 일을 시키는 방법은 주문서를 내는 것과 같다. "계정 서버 두 대, DB는 여기, 주소는 이것"이라고 적어 내면 Operator가 읽고 StatefulSet과 Service를 만든다. 그 뒤로도 주문서와 실제를 견주다가 어긋나면 다시 맞춘다. 쿠버네티스에서는 이 주문서를 커스텀 리소스(Custom Resource)라고 부른다. 쿠버네티스는 본래 `Keycloak`이라는 종류의 리소스를 모르므로, Operator를 설치할 때 그런 종류가 있다고 함께 등록한다. 이 등록 정보가 CRD다. 종류를 등록하는 원리와 Operator가 상태를 맞추는 방식은 쿠버네티스 스터디의 [37장](/study/kubernetes/37-crd)과 [38장](/study/kubernetes/38-operator)에 있다.

![우리가 적는 리소스를 Operator가 읽어 StatefulSet과 Service 같은 것을 만들고, 데이터베이스는 따로 있는 모습](/images/study-keycloak/25-operator-structure-light.png)
![우리가 적는 리소스를 Operator가 읽어 StatefulSet과 Service 같은 것을 만들고, 데이터베이스는 따로 있는 모습](/images/study-keycloak/25-operator-structure-dark.png)

왼쪽이 우리가 적는 것이고 오른쪽이 Operator가 만드는 것이다. 앞에서 꼽은 세 가지와, 그 밖에 손이 가던 일은 이렇게 넘어간다.

| 챙길 일 | Operator가 하는 일 |
|---|---|
| 요청을 받을 때가 됐는지 보기 | 탐침 세 가지를 붙인다 |
| 한 대씩 띄우고 내리기 | StatefulSet으로 만든다 |
| 이미지가 바뀔 때 | 모두 내렸다 올릴지, 한 대씩 바꿀지 가른다 |
| 첫 관리자 만들기 | 비밀번호를 지어 Secret에 넣는다 |
| 서버끼리 쓰는 포트 지키기 | 같은 Keycloak의 Pod만 들어오게 막는다 |

그림에서 혼자 떨어져 있는 것이 DB다. Operator는 DB를 만들지도 백업하지도 않는다. 클라우드의 관리형 DB를 쓰거나, [CloudNativePG](https://www.keycloak.org/high-availability/single-cluster/deploy-cnpg)처럼 DB를 맡는 다른 Operator로 따로 준비한다.

## 2. 설치하고 첫 서버 띄우기

Operator도 쿠버네티스 안에서 도는 프로그램이라 먼저 설치해야 한다. 공식 저장소에 판마다 설치 파일이 있다([공식 안내서](https://www.keycloak.org/operator/installation)).

```bash
kubectl create namespace keycloak
kubectl apply -k 'github.com/keycloak/keycloak-k8s-resources/kubernetes?ref=26.8.4'
```

끝의 `ref`에 적은 것이 Operator의 판이고, 따로 정하지 않았을 때 띄울 Keycloak의 판이기도 하다. 이렇게 설치한 Operator는 자기가 있는 네임스페이스만 지켜보므로, 앞으로 만드는 리소스도 모두 `keycloak` 네임스페이스에 둔다.

::: warning OLM으로 설치한다면
OLM은 쿠버네티스에서 Operator를 설치하고 새 판으로 올려 주는 도구다. 자동 승인으로 두면 Operator가 저절로 올라간다. 공식 이미지를 그대로 쓰는 곳에서는 Keycloak까지 따라 올라가며 DB를 고치는데, 한번 고친 DB는 되돌릴 수 없다. 공식 안내서는 `installPlanApproval: Manual`로 두고 사람이 승인하기를 강하게 권한다.
:::

### 주문서 쓰기

이제 주문서를 쓸 차례다. 23장에서 `start`가 정하라고 했던 것은 데이터를 둘 DB, 밖에서 부르는 주소, 그리고 TLS였다. 이 가운데 DB와 주소부터 적는다. TLS는 들어오는 길을 열 때 함께 정하려고, 우선 HTTP로 듣게 하고 밖으로 통하는 길은 닫아 둔다.

DB의 계정과 비밀번호는 Secret에 따로 넣는다.

```bash
kubectl -n keycloak create secret generic keycloak-db-secret \
  --from-literal=username=keycloak \
  --from-literal=password='여기에 DB 비밀번호'
```

그리고 `keycloak.yaml`을 쓴다.

```yaml
apiVersion: k8s.keycloak.org/v2beta1
kind: Keycloak
metadata:
  name: saessak-kc
  namespace: keycloak
spec:
  instances: 1
  db:
    vendor: postgres
    host: postgres-db
    usernameSecret:
      name: keycloak-db-secret
      key: username
    passwordSecret:
      name: keycloak-db-secret
      key: password
  hostname:
    hostname: https://auth.saessak.example
  http:
    httpEnabled: true
  ingress:
    enabled: false
```

`db`에는 어디에 붙을지를 적는다. 비밀번호 자리에 비밀번호가 아니라 Secret의 이름이 들어가므로, 이 파일을 저장소에 올려도 비밀번호가 새지 않는다. `hostname`은 토큰의 `iss`에 찍힐 주소라서 `https://`부터 적는다. `ingress`를 끈 것은 아무 말이 없으면 Operator가 밖으로 통하는 문까지 만들기 때문이다. 문은 3절에서 우리 손으로 낸다.

```bash
kubectl apply -f keycloak.yaml
kubectl -n keycloak wait --for=condition=Ready keycloaks/saessak-kc --timeout=5m
```

5분이 지나도 `Ready`가 되지 않으면 까닭은 리소스의 상태에 적혀 있다. 예를 들어 DB 비밀번호가 든 Secret이 없으면 `HasErrors` 조건의 메시지에 그 이름이 나온다.

```bash
kubectl -n keycloak get keycloaks/saessak-kc \
  -o jsonpath='{range .status.conditions[*]}{.type}={.status} {.message}{"\n"}{end}'
```

서버가 뜨면 다음 이름들이 생겨 있다. 앞부분은 모두 우리가 붙인 `saessak-kc`다.

- `saessak-kc-0`: Keycloak이 도는 Pod. 두 대로 늘리면 `saessak-kc-1`이 더 생긴다.
- `saessak-kc-service`: 앱의 요청을 받는 8080과, 탐침이 쓰는 관리 포트 9000을 여는 Service.
- `saessak-kc-initial-admin`: 첫 관리자의 이름과 비밀번호가 든 Secret.
- `saessak-kc-network-policy`: 누가 어느 포트로 들어올 수 있는지 정한 규칙.

첫 관리자의 비밀번호는 Operator가 지어 넣은 것이라 Secret을 열어야 알 수 있다.

```bash
kubectl -n keycloak get secret saessak-kc-initial-admin \
  -o jsonpath='{.data.password}' | base64 --decode
```

사용자 이름은 `temp-admin`이다. 말 그대로 임시 계정이므로, 콘솔에 처음 들어가면 자기 계정을 만들고 이것부터 지운다. 그 순서는 [4장](/study/keycloak/04-realm-organizations)에 있다.

### 두 대로 늘리기

한 대가 멈춰도 로그인이 이어지려면 두 대가 필요하다. 늘리는 일은 `instances`의 숫자를 바꾸는 것으로 끝난다. 두 대는 DB에 적힌 명단으로 서로를 찾고 세션도 DB에 있으므로, 캐시에 관해 더 적을 것이 없다.

대신 DB에 붙는 연결이 대수만큼 늘어난다. Keycloak 한 대가 쓸 수 있는 연결은 기본 100개라서 두 대면 200개가 되고, PostgreSQL이 기본으로 받아 주는 100개를 넘긴다. 그래서 대수를 늘릴 때는 한 대의 몫도 함께 정한다.

```yaml
spec:
  instances: 2
  db:
    poolInitialSize: 30
    poolMinSize: 30
    poolMaxSize: 30
```

앞의 파일에 새로 더하거나 바꾼 줄만 적었다. 뒤에 나오는 조각도 마찬가지다. 30은 [공식 예시](https://www.keycloak.org/high-availability/single-cluster/deploy-keycloak)의 값이고, 우리에게 맞는 수를 셈하는 법은 [26장](/study/keycloak/26-database-performance)에 있다.

### 우리 이미지 쓰기

지금까지는 `image`를 적지 않아서 Operator와 같은 판의 공식 이미지가 쓰였다. 이 이미지는 빌드를 마치지 않은 것이라 Pod가 뜰 때마다 빌드를 새로 한다. 23장에서 빌드까지 끝내 둔 우리 이미지가 있으면 그것을 적는다.

```yaml
spec:
  image: registry.saessak.example/saessak-keycloak:26.8.4-1
```

`image`가 적혀 있으면 Operator는 빌드를 마친 이미지라고 여기고 `--optimized`를 붙여 띄운다. 그러니 빌드할 때 정하는 옵션은 이미지와 리소스가 같아야 한다. 가장 걸리기 쉬운 것이 `health-enabled`다. Operator는 탐침을 쓰려고 이 옵션을 늘 켜서 넘기는데, 이미지를 만들 때 빠뜨렸으면 Pod는 `The following build time options have values that differ from what is persisted … kc.health-enabled`라는 말을 남기고 멈춘다. 23장의 Dockerfile대로 만들었다면 이미 들어 있다.

빌드하지 않은 이미지를 꼭 써야 한다면 `startOptimized: false`를 함께 적는다. 뜰 때마다 빌드하느라 늦어지지만 뜨기는 한다.

23장의 옵션 가운데 리소스에 자리가 없는 것은 `additionalOptions`에 적는다. 앞의 줄표 둘을 뺀 이름과 값을 그대로 옮기면 된다. `--log-console-output=json`은 이렇게 된다.

```yaml
spec:
  additionalOptions:
    - name: log-console-output
      value: json
```

## 3. 들어오는 길과 TLS

서버는 떴지만 아직 쿠버네티스 밖에서는 부를 수 없다. `https://auth.saessak.example`로 온 요청이 Pod까지 가는 길을 내야 한다. 23장에서 프록시가 서 있던 자리에 쿠버네티스에서는 Ingress가 선다. 밖에서 온 HTTP 요청을 받아 안쪽 Service로 넘기는 문이다. 문을 낼 때 정할 것도 23장과 같다. 암호를 어디서 풀지, 누가 적은 헤더를 믿을지, 어떤 경로를 열지다.

![브라우저의 요청은 Ingress에서 TLS를 풀고 Pod로 가고, 밖에서 온 관리용 경로와 다른 Pod의 직접 요청은 막히는 모습](/images/study-keycloak/25-traffic-path-light.png)
![브라우저의 요청은 Ingress에서 TLS를 풀고 Pod로 가고, 밖에서 온 관리용 경로와 다른 Pod의 직접 요청은 막히는 모습](/images/study-keycloak/25-traffic-path-dark.png)

초록 화살표가 낼 길이고 주황 점선이 막을 길이다. 관리자가 쓰는 `/admin/`과 `/realms/master/`는 밖에서 오면 Ingress에서 걸리고, 다른 Pod가 곧장 보낸 요청은 Pod 앞에서 걸린다.

### 암호를 푸는 곳과 믿을 헤더

새싹농장은 23장에서 프록시가 암호를 풀고 안쪽으로는 HTTP로 넘기는 방식(edge)으로 시작했다. 여기서도 그대로 간다. 공식 안내서가 더 권하는 것은 안쪽까지 다시 암호화하는 re-encrypt이고, 그 까닭은 [23장](/study/keycloak/23-production-config) 4절에 있다.

따로 적지 않으면 Operator는 Pod가 HTTPS를 직접 받는다고 보고, HTTP로는 듣지 않고 헤더도 읽지 않는다. 그래서 edge에서는 둘을 켜 주어야 한다. HTTP로 듣는 것은 2절에서 `http.httpEnabled`로 켜 두었으니, 남은 일은 Ingress가 적어 준 `X-Forwarded-*` 헤더를 읽게 하는 것이다. 명령줄의 `--proxy-headers`가 리소스에서는 `proxy.headers`다.

헤더를 믿기로 했으면 Ingress만 그 헤더를 적을 수 있게 해야 한다. 쿠버네티스 안에서는 다른 Pod도 `saessak-kc-service`로 곧장 요청을 보낼 수 있고, 그 Pod가 헤더를 지어내도 Keycloak은 그대로 믿기 때문이다. 23장에서 방화벽이 하던 일을 여기서는 NetworkPolicy가 한다.

```yaml
spec:
  proxy:
    headers: xforwarded
  networkPolicy:
    http:
      - namespaceSelector:
          matchLabels:
            kubernetes.io/metadata.name: ingress
```

맨 아랫줄의 `ingress`는 Ingress를 처리하는 프로그램(컨트롤러)이 설치된 네임스페이스의 이름이다. 이렇게 적으면 Operator가 2절에서 본 `saessak-kc-network-policy`에 옮겨 적고, 그 네임스페이스에서 온 연결만 8080에 닿는다. 연결을 실제로 막는 일은 쿠버네티스의 네트워크 플러그인이 하므로, 쓰는 플러그인이 NetworkPolicy를 지원하는지 확인한다([쿠버네티스 스터디 29장](/study/kubernetes/29-network-policy)).

23장에서 헤더를 지키려고 함께 한 나머지 둘은 이렇게 달라진다. 밖에서 붙여 온 헤더를 지우고 새로 적는 일은 이제 Ingress의 몫이다. 프록시의 주소를 적어 두는 `--proxy-trusted-addresses`는 쓰기 어렵다. Ingress도 Pod에서 도는 프로그램이라, 새로 뜰 때마다 주소가 바뀌기 때문이다.

NetworkPolicy로 막고 나면 같은 쿠버네티스에 있는 새싹농장 API도 Service로 바로 들어오지 못한다. 23장에서 본 안쪽 주소(`--hostname-backchannel-dynamic`)와는 함께 쓰기 어렵다는 뜻이다. 공개 키를 받을 때도 밖에서 쓰는 주소로 부르게 하거나, 안쪽 요청만 받는 문을 하나 더 세운다([공식 안내서](https://www.keycloak.org/server/reverseproxy)).

23장에서 본 세 방식을 리소스로 옮기면 이렇게 된다.

| 방식 | 리소스에 적을 것 | 막는 규칙의 자리 |
|---|---|---|
| edge | `http.httpEnabled`, `proxy.headers` | `networkPolicy.http` |
| re-encrypt | `http.tlsSecret`, `proxy.headers` | `networkPolicy.https` |
| passthrough | `http.tlsSecret` | `networkPolicy.https` |

`http.tlsSecret`에는 Pod가 쓸 인증서가 든 Secret의 이름을 적는다. 그러면 Pod가 8443에서 HTTPS로 듣는다. 안쪽 구간까지 암호화하는 re-encrypt로 옮길 때는 Ingress도 안쪽으로 HTTPS를 쓰게 해야 하는데, 이 설정은 컨트롤러마다 다르다. passthrough에서 원래 IP를 받는 `--proxy-protocol-enabled`는 리소스에 자리가 없으므로 `additionalOptions`에 적는다.

### 열어 둘 경로

2절에서 Operator의 Ingress를 꺼 둔 까닭이 하나 더 있다. 그 Ingress는 들어온 요청을 가리지 않고 모두 넘긴다. 켜는 순간 관리 콘솔이 있는 `/admin/`까지 인터넷에 열린다. 시험용이라면 `ingress.enabled: true`와 `ingress.tlsSecret`만 적어 그대로 써도 되지만, 운영에서는 23장에서 밖에 열기로 한 세 경로만 적은 Ingress를 직접 만든다.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: saessak-kc-public
  namespace: keycloak
spec:
  ingressClassName: public
  tls:
    - hosts: [auth.saessak.example]
      secretName: auth-tls
  rules:
    - host: auth.saessak.example
      http:
        paths:
          - path: /realms/saessak/
            pathType: Prefix
            backend: { service: { name: saessak-kc-service, port: { name: http } } }
          - path: /resources/
            pathType: Prefix
            backend: { service: { name: saessak-kc-service, port: { name: http } } }
          - path: /.well-known/
            pathType: Prefix
            backend: { service: { name: saessak-kc-service, port: { name: http } } }
```

`/admin/`과 관리 포트 9000은 적지 않았으므로 밖에서 온 요청은 갈 곳이 없다. 23장의 프록시와 다른 줄은 첫 경로다. 거기서는 `/realms/`를 통째로 열고 그 안의 `/realms/master/`만 막았는데, 표준 Ingress에는 막는 규칙이 없다. 대신 여는 곳을 좁힌다. 밖에서 쓰는 Realm이 `saessak` 하나라서 `/realms/saessak/`만 적었고, 그러면 `/realms/master/`로 온 요청도 갈 곳이 없다.

이렇게 좁혀도 로그인은 막히지 않는다. 실습 서버에서 로그인하고 계정 콘솔을 여는 동안 브라우저가 부른 주소를 모아 보니, 모두 그 Realm의 경로와 `/resources/` 아래였다. 밖에 여는 Realm이 늘면 줄을 하나씩 더한다.

관리자가 들어갈 문은 사내망 쪽에 따로 낸다. 콘솔이 쓸 주소는 `hostname.admin`에 `https://auth-admin.saessak.example`이라고 적는다. Operator가 이 주소의 문까지 내 주지는 않으므로 Ingress도 하나 더 만든다. 조심할 것은 로그인이다. 콘솔은 새 주소에서 열려도 관리자의 로그인 화면은 원래 주소의 `/realms/master/`에서 나온다. 그래서 사내망의 문에는 두 주소를 모두 적고, 사내망에서 `auth.saessak.example`을 부르면 이 문으로 오게 사내 DNS를 맞춘다.

::: details 사내망에만 여는 Ingress
`internal`은 사내망에서만 닿는 컨트롤러의 이름이고, `auth-internal-tls`에는 두 주소가 모두 든 인증서를 넣는다.

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: saessak-kc-internal
  namespace: keycloak
spec:
  ingressClassName: internal
  tls:
    - hosts: [auth-admin.saessak.example, auth.saessak.example]
      secretName: auth-internal-tls
  rules:
    - host: auth-admin.saessak.example    # 콘솔과 Admin API
      http:
        paths:
          - path: /admin/
            pathType: Prefix
            backend: { service: { name: saessak-kc-service, port: { name: http } } }
          - path: /resources/
            pathType: Prefix
            backend: { service: { name: saessak-kc-service, port: { name: http } } }
    - host: auth.saessak.example          # 관리자의 로그인
      http:
        paths:
          - path: /realms/
            pathType: Prefix
            backend: { service: { name: saessak-kc-service, port: { name: http } } }
          - path: /resources/
            pathType: Prefix
            backend: { service: { name: saessak-kc-service, port: { name: http } } }
```

이 컨트롤러가 다른 네임스페이스에서 돈다면 앞의 `networkPolicy.http`에 그 네임스페이스도 더한다. 빠뜨리면 Ingress까지 온 요청이 Pod 앞에서 막힌다.
:::

`ingressClassName`에는 설치된 컨트롤러의 이름을 적는다. 널리 쓰이던 ingress-nginx는 2026년 3월에 유지보수가 끝났으므로([공지](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/)), 새로 고른다면 다른 컨트롤러나 Gateway API를 본다([쿠버네티스 스터디 27장](/study/kubernetes/27-ingress-gateway)).

인증서는 `auth-tls`라는 Secret에 들어 있다. 만료를 놓치면 그날 모든 앱의 로그인이 멈추므로, 발급과 갱신은 사람이 기억하지 않고 cert-manager 같은 도구에 맡긴다.

::: details cert-manager로 인증서를 받는 예
발급자(`ClusterIssuer`)를 `letsencrypt-prod`라는 이름으로 만들어 두었다고 하자. 다음을 적용하면 인증서를 받아 `auth-tls`에 넣고, 만료되기 전에 갱신한다.

```yaml
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: auth-tls
  namespace: keycloak
spec:
  secretName: auth-tls
  dnsNames:
    - auth.saessak.example
  issuerRef:
    kind: ClusterIssuer
    name: letsencrypt-prod
```
:::

## 4. Realm 넣기

사내망에서 콘솔에 들어가 보면 `master` Realm만 있다. `saessak` Realm을 손으로 만들 수도 있지만, 시험 환경을 새로 만들 때마다 같은 일을 되풀이하게 된다. 그래서 Operator는 Realm의 첫 모습을 적어 넣는 주문서를 하나 더 받는다.

```yaml
apiVersion: k8s.keycloak.org/v2beta1
kind: KeycloakRealmImport
metadata:
  name: saessak-realm
  namespace: keycloak
spec:
  keycloakCRName: saessak-kc
  realm:
    realm: saessak
    displayName: 새싹농장
    enabled: true
    clients:
      - clientId: terraform
        secret: ${TERRAFORM_SECRET}
        serviceAccountsEnabled: true
        standardFlowEnabled: false
        defaultClientScopes: [basic, roles, kc-admin-api]
    users:
      - username: service-account-terraform
        enabled: true
        serviceAccountClientId: terraform
        clientRoles:
          realm-management: [manage-clients]
  placeholders:
    TERRAFORM_SECRET:
      secret:
        name: terraform-client
        key: client-secret
```

`keycloakCRName`은 어느 서버에 넣을지를 가리키고, `realm` 아래는 [28장](/study/keycloak/28-backup-restore)에서 내보낼 Realm 파일과 같은 모양이다. `${TERRAFORM_SECRET}`은 비워 둔 자리다. 여기에는 `placeholders`가 가리키는 Secret의 값이 들어가므로, 클라이언트 시크릿을 파일에 적지 않아도 된다. 리소스를 적용하면 Operator는 한 번 돌고 끝나는 작업인 Job을 띄워 `kc.sh import`를 돌린다.

적은 것은 Realm의 뼈대뿐이고 `farm-web` 같은 앱은 없다. 앱은 [27장](/study/keycloak/27-admin-api)에서 Terraform의 코드로 적는다. 여기에도 적으면 새 서버를 세우는 날 둘이 어긋난다. 이 파일에 남은 옛 모습이 먼저 만들어지고, 새로 만들려던 Terraform은 이미 있다는 409를 받고 멈춘다. 다만 Terraform이 들어올 계정은 그보다 먼저 있어야 하므로 `terraform` 하나만 넣었다.

`users`에 적은 것은 사람이 아니라 `terraform`의 서비스 계정이다. 이 계정의 역할은 클라이언트가 아니라 계정에 붙어 있어서 따로 적어야 한다. 실습 서버에 `users`를 빼고 들여와 보니, 토큰은 받아도 클라이언트 목록을 달라는 첫 요청부터 403이었다.

### 처음 한 번뿐이다

이름만 보면 이 리소스가 Realm을 계속 맞춰 줄 것 같다. 그렇지 않다. Job이 돌리는 명령에는 `--override=false`가 붙어 있어서, 같은 이름의 Realm이 이미 있으면 다음 한 줄을 남기고 끝난다.

```text
Realm 'saessak' already exists. Import skipped
```

그래서 Realm이 한번 생긴 뒤에는 이 리소스로 할 수 있는 일이 없다([공식 안내서](https://www.keycloak.org/operator/realm-import)).

| 우리가 한 일 | Realm에 생기는 일 |
|---|---|
| 처음 적용한다 | 새로 만들어진다 |
| 파일에 클라이언트를 더해 다시 적용한다 | 바뀌지 않는다 |
| 콘솔에서 클라이언트를 고친다 | 고친 채로 남는다 |
| 리소스를 지운다 | 바뀌지 않는다 |

둘째와 셋째 줄이 자주 오해를 산다. 파일을 고쳐 적용하면 `kubectl`은 잘됐다고 답하지만 Realm은 그대로다. 거꾸로 콘솔에서 고친 것을 파일의 내용으로 되돌려 주지도 않는다. 그러니 이 리소스는 서버를 처음 세울 때 한 번 쓰고, 다 들어갔으면 지운다. 지우면 Job도 함께 정리되고 Realm은 남는다.

클라이언트를 쿠버네티스 리소스로 적는 길도 생기고 있다. 26.8에 미리 보기로 들어온 `KeycloakOIDCClient`는 파일을 고치면 클라이언트를 고치고, 지우면 지운다. 다만 콘솔에서 바꾼 것을 알아채지 못하고 다음에 맞출 때 덮어쓴다([공식 안내서](https://www.keycloak.org/operator/managing-clients)). 정식이 되기 전까지는 이런 것이 있다고만 알아 둔다.

::: warning 이 리소스를 고칠 수 있는 사람
`Keycloak`이나 `KeycloakRealmImport`를 만들고 고칠 수 있는 사람은 네임스페이스의 관리자나 마찬가지다. `image`를 바꾸면 그 이미지가 DB 비밀번호를 읽을 수 있고, `realm`에 `${…}` 꼴의 빈자리를 적으면 서버의 환경 변수를 꺼내 볼 수 있다. 이 권한은 앱 개발자에게 나눠 주지 않는다.
:::

## 5. 자원과 탐침, 중단 예산

서버가 뜨고 길도 났다. 이제 붐비는 날에도, 장비를 점검하는 날에도 버티게 할 차례다. Pod에 줄 자원과 상태를 묻는 방법, 한 번에 빠져도 되는 대수를 정한다.

### CPU와 메모리

Pod 하나에 얼마를 줄지는 비밀번호로 로그인하는 사람 수에서 시작한다. Keycloak이 쓰는 CPU의 대부분은 비밀번호 해시를 셈하는 데 들어가기 때문이다. 공식 안내서는 시험해서 얻은 값을 이렇게 적는다([공식 안내서](https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing)).

| 하는 일 | vCPU 하나가 1초에 | 시험한 한계(1초에) |
|---|---:|---:|
| 비밀번호 로그인 | 15번 | 300번 |
| 클라이언트 자격 증명으로 토큰 받기 | 120번 | 2,000번 |
| 리프레시 토큰으로 갱신 | 120번 | 435번 |

새싹농장에서는 작업을 시작하는 아침 6시가 가장 붐빈다. 작업자 3천 명이 1분 안에 몰려 로그인한다고 하자(예시 값). 1초에 로그인 50번과, 이미 들어와 있던 사람들의 갱신 10번이 들어온다. 로그인에 3.3, 갱신에 0.1을 더해 3.4 vCPU가 필요하고, 두 대로 나누면 한 대에 1.7이다. 안내서는 갑자기 몰리거나 한 대가 빠질 때를 위해 150%를 더 얹으라고 한다. 그러면 한도는 1.7의 2.5배인 4.25가 된다. 한 대가 빠져 남은 한 대가 3.4를 혼자 맡아도 견딘다.

```yaml
spec:
  resources:
    requests:
      cpu: 1700m
    limits:
      cpu: 4250m
```

메모리는 적지 않았다. 비워 두면 Operator가 요청 1700MiB, 한도 2GiB를 넣는다. 공식 시험에서는 캐시를 채운 한 대가 1250MB쯤을 썼으므로 이 기본값은 넉넉한 편이다. 처음에는 그대로 두고 [29장](/study/keycloak/29-events-monitoring)의 지표를 보며 줄인다. 컨테이너 안의 Keycloak은 한도의 70%를 자바 힙으로 잡으므로 `-Xmx`를 따로 적을 일은 없다.

붐비는 때에만 대수를 늘리고 싶다면 쿠버네티스의 HPA가 StatefulSet이 아니라 `Keycloak` 리소스를 가리키게 한다. 대수를 정하는 자리가 `instances`이기 때문이다. HPA는 [쿠버네티스 스터디 23장](/study/kubernetes/23-autoscaling)에 있다.

### 탐침 세 가지

23장에서 다시 시작할지는 `/health/live`로, 요청을 보낼지는 `/health/ready`로 정하기로 했다. Operator는 이 구분을 그대로 탐침으로 옮기고, 막 뜨는 Pod를 위한 것을 하나 더한다.

| 탐침 | 묻는 주소 | 계속 실패하면 |
|---|---|---|
| startup | `/health/started` | 다시 시작한다 |
| liveness | `/health/live` | 다시 시작한다 |
| readiness | `/health/ready` | 요청을 보내지 않는다 |

새 판이 DB를 고치느라 10분이 걸린다고 하자. 그동안 앞의 둘은 괜찮다고 답하고 readiness만 아직이라고 답한다. 그래서 쿠버네티스는 요청을 보내지 않으면서도, 고치는 도중의 Pod를 죽이지는 않는다([공식 안내서](https://www.keycloak.org/server/configuration-production)). 뜨는 것이 늦다고 사람이 Pod를 지우면 이 배려가 소용없어진다.

묻는 간격과 몇 번 실패해야 하는지는 `readinessProbe.periodSeconds`와 `readinessProbe.failureThreshold`처럼 탐침마다 바꿀 수 있다. 묻는 주소는 Operator가 정한다.

### 중단 예산

쿠버네티스에서 노드는 Keycloak 한 대가 아니라 Pod가 올라가는 장비를 말한다. 노드를 점검하려고 비우면 그 위의 Pod는 다른 노드로 쫓겨난다. Keycloak Pod 둘이 같은 때에 쫓겨나면 로그인이 멈춘다. 한 번에 몇 대까지 빠져도 되는지를 적어 두는 것이 중단 예산(PodDisruptionBudget)이고, 이것은 Operator가 만들어 주지 않는다.

```yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: saessak-kc
  namespace: keycloak
spec:
  maxUnavailable: 1
  selector:
    matchLabels:
      app: keycloak
      app.kubernetes.io/instance: saessak-kc
```

이 예산은 노드를 비울 때처럼 일부러 쫓아내는 경우에만 지켜진다. 장비가 갑자기 죽을 때나, 7절에서 볼 것처럼 이미지를 바꾸며 서버를 모두 내릴 때는 막아 주지 않는다([쿠버네티스 문서](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/)). Pod를 서로 다른 노드에 흩어 놓는 규칙은 Operator가 기본으로 넣는다. 자리가 모자라면 한 노드에 둘을 올리기도 하는 느슨한 규칙이라, 꼭 나누고 싶으면 `scheduling`에 더 강한 규칙을 적는다.

::: details 여기까지 모은 keycloak.yaml
```yaml
apiVersion: k8s.keycloak.org/v2beta1
kind: Keycloak
metadata:
  name: saessak-kc
  namespace: keycloak
spec:
  instances: 2
  image: registry.saessak.example/saessak-keycloak:26.8.4-1
  db:
    vendor: postgres
    host: postgres-db
    usernameSecret:
      name: keycloak-db-secret
      key: username
    passwordSecret:
      name: keycloak-db-secret
      key: password
    poolInitialSize: 30
    poolMinSize: 30
    poolMaxSize: 30
  hostname:
    hostname: https://auth.saessak.example
    admin: https://auth-admin.saessak.example
  http:
    httpEnabled: true
  proxy:
    headers: xforwarded
  ingress:
    enabled: false
  networkPolicy:
    http:
      - namespaceSelector:
          matchLabels:
            kubernetes.io/metadata.name: ingress
  resources:
    requests:
      cpu: 1700m
    limits:
      cpu: 4250m
  additionalOptions:
    - name: log-console-output
      value: json
```
:::

## 6. 저장소로 관리하기

지금까지 만든 파일을 소라의 노트북에만 두면, 누가 언제 무엇을 바꿨는지 알 길이 없다. 그래서 파일을 Git 저장소에 두고, 저장소의 내용과 쿠버네티스의 상태를 견주어 맞추는 일을 도구에 맡긴다. 이 방식을 GitOps라고 하고, 대표 도구가 Argo CD와 Flux다([쿠버네티스 스터디 44장](/study/kubernetes/44-kustomize-gitops)).

```text
keycloak-deploy/
├── base/
│   ├── keycloak.yaml
│   ├── ingress.yaml
│   ├── pdb.yaml
│   └── kustomization.yaml
├── overlays/
│   ├── stage/              # 한 대, 시험용 주소
│   └── prod/               # 두 대, 운영 주소
└── once/
    └── saessak-realm.yaml  # 서버를 처음 세울 때 손으로 한 번
```

Argo CD는 저장소의 파일과 쿠버네티스의 리소스가 같으면 `Synced`, 다르면 `OutOfSync`라고 보여 준다. `selfHeal`을 켜 두면 다를 때 저장소의 내용으로 되돌리기까지 한다. 누가 급한 마음에 `kubectl edit`로 `instances`를 1로 줄여도 곧 2로 돌아온다.

### 어디까지 지켜 주나

이번에는 소라가 관리 콘솔에서 `farm-web`의 redirect URI를 고쳤다고 하자. Argo CD의 화면은 여전히 `Synced`다. 되돌리지도 않는다. 콘솔에서 고친 값은 쿠버네티스가 아니라 Keycloak의 DB에 들어가고, 쿠버네티스 쪽에서는 아무것도 달라지지 않았기 때문이다.

![저장소에서 Pod까지는 Argo CD가 맞추고, 클라이언트와 역할이 든 DB는 Terraform이나 관리 콘솔이 Admin API로 고치는 모습](/images/study-keycloak/25-gitops-boundary-light.png)
![저장소에서 Pod까지는 Argo CD가 맞추고, 클라이언트와 역할이 든 DB는 Terraform이나 관리 콘솔이 Admin API로 고치는 모습](/images/study-keycloak/25-gitops-boundary-dark.png)

위쪽 줄은 저장소에서 Pod까지 한 줄로 이어지지만, 아래쪽 줄에는 Argo CD가 설 자리가 없다. 저장소에 `KeycloakRealmImport`가 들어 있어도 마찬가지다. Argo CD가 지키는 것은 그 리소스가 쿠버네티스에 있느냐까지이고, 그 안에 적힌 클라이언트가 Realm에 정말 그 모습으로 있는지는 보지 않는다. 오히려 4절에서 다 넣었으면 지우라고 한 이 리소스를, 저장소에 있다는 까닭으로 다시 만들어 놓는다. 다시 만들어도 Job이 건너뛸 뿐이라 해는 없지만, 지켜지고 있다는 착각을 준다. 앞의 폴더에서 `once`를 따로 둔 것이 이 때문이다. Argo CD에는 `overlays` 아래만 보게 한다.

그러니 저장소가 둘로 나뉜다고 생각하면 편하다. 서버를 몇 대, 어떤 이미지로, 어느 주소에 띄울지는 이 저장소와 Argo CD가 맡는다. 클라이언트와 역할과 로그인 흐름처럼 Realm 안에 있는 것은 27장의 Terraform이 맡고, 콘솔에서 손으로 바꾼 것을 찾아내는 일도 그쪽에서 한다. 같은 것을 두 저장소에 적지는 않는다. 4절의 import 파일에 뼈대만 남긴 것이 그래서다.

### 비밀은 저장소에 두지 않는다

저장소에 올리면 안 되는 것이 하나 있다. Secret이다. Secret의 값은 base64로 적혀 있을 뿐이라 파일을 본 사람은 누구나 풀 수 있다. 길은 둘이다. 암호로 잠근 파일을 올리고 쿠버네티스 안에서만 풀리게 하는 방법이 있고([Sealed Secrets](https://github.com/bitnami/sealed-secrets)), 저장소에는 어디서 가져올지만 적고 쿠버네티스가 비밀 저장소에서 직접 받아 오게 하는 방법이 있다([External Secrets](https://external-secrets.io/)). 어느 쪽이든 결과는 같은 이름의 Secret이므로 `Keycloak` 리소스는 고칠 것이 없다.

DB 비밀번호를 바꿔 Secret이 달라지면 Operator가 1분쯤 안에 알아채고 Pod를 차례로 다시 띄운다. 새 비밀번호를 알리려고 서버를 손으로 다시 시작할 일은 없다.

## 7. 판 올리기

서버를 새 판으로 바꾸는 일은 `image`의 태그를 고치는 한 줄이다. 그런데 이 한 줄을 적용하면 서버가 멈춘다. Operator는 이미지가 바뀌면 Pod를 모두 내린 다음 새 이미지로 올리는 것이 기본이기 때문이다. 1절에서 본 대로 옛 판과 새 판이 같은 DB를 함께 쓰는 일을 피하려는 것이다.

늘 멈춰야 하는 것은 아니다. 26.8.3에서 26.8.4처럼 맨 뒤 숫자만 바뀌는 수정판은 한 대씩 바꿔도 된다. 그때마다 Operator가 스스로 가려내게 하려면 `Auto`로 둔다.

```yaml
spec:
  update:
    strategy: Auto
```

고를 수 있는 값은 셋이다([공식 안내서](https://www.keycloak.org/operator/rolling-updates)).

| `update.strategy` | 이미지가 바뀌면 |
|---|---|
| `RecreateOnImageChange`(기본값) | 언제나 모두 내렸다가 올린다 |
| `Auto` | 되는지 따져 보고, 되면 한 대씩 바꾼다 |
| `Explicit` | 사람이 적은 `revision`이 그대로면 한 대씩 바꾼다 |

`Auto`는 이미지가 바뀔 때마다 Job을 하나 띄워 옛 이미지와 새 이미지를 견준다. 된다는 답이 나오면 한 대씩, 아니면 모두 내린다. 따라서 `Auto`로 두었어도 26.7에서 26.8로 올릴 때는 멈춘다. 어떻게 올렸는지는 상태의 `RecreateUpdateUsed` 조건에 남는다. `false`면 한 대씩 바꾼 것이고, `true`면 모두 내린 것이다. 까닭은 메시지에 적혀 있다.

이미지는 그대로 두고 설정만 바꿀 때는 기본값도 한 대씩 다시 띄운다. 두 대 이상이면 멈추지 않는다. `Auto`는 이때도 견줘 보고, 옛 설정과 새 설정이 함께 돌 수 없으면 모두 내린다.

Operator 자신의 판도 맞춰야 한다. `image`를 적지 않고 쓰는 곳에서는 Operator를 올리는 것이 곧 Keycloak을 올리는 일이 되므로, 멈춰도 되는 시각에 한다. 우리 이미지를 쓰는 곳에서는 `image`를 먼저 새 판으로 바꾸고, 서버가 모두 바뀐 뒤에 Operator를 올리라고 안내서가 권한다.

수정판만 멈추지 않고 올릴 수 있는 까닭과 그래도 안 되는 예외, 올리기 전에 할 일은 [30장](/study/keycloak/30-upgrade)에서 다룬다.

::: tip 핵심 정리
- Operator는 주문서(커스텀 리소스)를 읽어 StatefulSet, 탐침, 첫 관리자 같은 것을 만들고 어긋나면 다시 맞춘다. DB는 우리가 따로 준비한다.
- `proxy.headers`로 헤더를 믿기 시작하면 `networkPolicy`로 Ingress에서 온 연결만 받게 한다. `/admin/`과 `/realms/master/`는 밖에 열지 않는다.
- `KeycloakRealmImport`는 새 Realm을 한 번 만들 뿐이다. 고쳐도 반영되지 않으므로 뼈대만 적고, 클라이언트는 처음부터 Terraform에 적는다.
- Argo CD가 지키는 것은 쿠버네티스 리소스까지다. Realm 안의 설정은 Terraform이 맡는다.
- 이미지를 바꾸면 기본으로 모두 멈춘다. `update.strategy: Auto`로 두면 수정판은 한 대씩 바꾼다.
:::

::: details 확인 문제
1. 소라가 급한 요청을 받고 관리 콘솔에서 `farm-web`에 redirect URI를 하나 더했다. 이튿날 Argo CD 화면을 보니 모두 `Synced`다. 이 변경은 저장소에 남아 있는가? 다음에 서버를 새로 세워도 남게 하려면 무엇을 해야 하는가?
2. `saessak-realm.yaml`에 새 클라이언트를 더해 `kubectl apply`했더니 오류 없이 끝났다. 그런데 콘솔에 그 클라이언트가 없다. 왜 그런가?
3. 사용자 이벤트에 남은 접속 주소가 모두 `10.0.3.17`로 같다. 어느 설정이 빠진 것이고, 그 설정을 켤 때 함께 정해야 하는 것은 무엇인가?

**답 가이드**
1. 남아 있지 않다. 콘솔에서 바꾼 값은 Keycloak의 DB에 들어가고, Argo CD는 쿠버네티스 리소스만 견주므로 달라진 것이 없다고 본다. 클라이언트를 맡은 Terraform 파일에 같은 내용을 적어야 한다. `saessak-realm.yaml`에는 Realm의 뼈대만 있고 `farm-web`이 없으므로 고칠 것이 없다.
2. `KeycloakRealmImport`는 없는 Realm을 만들기만 한다. 같은 이름의 Realm이 있으면 건너뛰므로 파일을 고쳐도 반영되지 않는다. 더한 줄은 빼고 Terraform에 적는다.
3. `10.0.3.17`은 Ingress의 주소다. `proxy.headers: xforwarded`가 빠져서 Ingress가 적어 준 원래 주소를 읽지 않는다. 켤 때는 아무나 헤더를 지어내지 못하도록 `networkPolicy.http`로 Ingress에서 온 연결만 받게 하고, Ingress가 헤더를 덮어쓰는지도 확인한다.
:::

## 다음 챕터

[26장](/study/keycloak/26-database-performance)에서는 Operator가 맡아 주지 않는 DB로 내려간다. 민지 한 사람의 정보가 어느 테이블에 있는지 보고, 연결 수와 느린 조회를 다룬다.
