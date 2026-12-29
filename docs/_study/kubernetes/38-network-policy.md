---
title: "네트워크 폴리시"
description: "처음에는 어느 파드든 데이터베이스까지 닿는다. 모두 막은 다음 이름 풀이부터 하나씩 열어 가며 누가 누구에게 닿는지 표로 견주고, 하이픈 하나로 옆방 전체가 열리는 함정을 피한다."
date: 2026-12-24
tags: [쿠버네티스, 네트워크 폴리시, CNI, 보안, DNS]
prev: /study/kubernetes/37-gateway-api
next: /study/kubernetes/39-k8s-volumes
---

# 네트워크 폴리시

## 면접 질문

::: details Q1. (기본) 네트워크 폴리시가 하나도 없는 네임스페이스와 하나라도 있는 네임스페이스는 무엇이 다른가?
하나도 없으면 모든 파드가 서로에게, 바깥으로도 마음대로 접속한다. 어떤 파드를 고르는 폴리시가 하나라도 생기면 그 파드의 그 방향은 적힌 것만 통하는 상태로 바뀐다. 막으라는 규칙은 따로 없고 여는 규칙만 있으며, 폴리시가 여럿이면 합쳐진다. 그래서 아무것도 열지 않은 폴리시로 네임스페이스를 모두 막아 두고, 필요한 길을 하나씩 더하는 방법을 쓴다.
:::

::: details Q2. (기본) farm-web이 farm-api를 부를 수 있게 하려면 무엇을 열어야 하는가? 포트는 몇 번을 적는가?
양쪽 방향이 모두 막혀 있다면 farm-web의 나가는 길과 farm-api의 들어오는 길을 둘 다 연다. 한쪽만 열면 여전히 시간 초과가 난다. 포트에는 서비스가 받는 80번이 아니라 파드가 듣는 8080번을 적는다. CNI가 패킷을 볼 때는 목적지가 이미 파드의 주소와 포트로 바뀌어 있기 때문이다. 돌아오는 답은 따로 열지 않아도 된다.
:::

::: details Q3. (심화) 모두 막는 폴리시를 넣었더니 앱의 로그에 이름을 풀지 못한다는 오류가 쏟아진다. 왜 그런가?
이름을 물으러 CoreDNS로 가는 길까지 막혔기 때문이다. 접속하기 전에 이름부터 풀어야 하므로 앱은 길이 막혔다는 말 대신 이름을 못 풀었다는 말을 한다. `kube-system`에 있는 `k8s-app: kube-dns` 파드로 나가는 53번을 UDP와 TCP 모두 연다. 그러고 나면 이름은 풀리고, 아직 열지 않은 상대에게는 시간 초과가 난다.
:::

::: details Q4. (심화) `from`에 `namespaceSelector`와 `podSelector`를 한 칸에 쓸 때와 두 칸으로 나눠 쓸 때는 무엇이 다른가?
한 칸에 쓰면 둘 다 맞아야 한다. 그 네임스페이스에 있는 그 라벨의 파드만 들어온다. 두 칸으로 나누면 하나만 맞아도 된다. 그 네임스페이스의 모든 파드와, 우리 네임스페이스에서 그 라벨을 단 파드가 함께 들어온다. YAML에서는 하이픈 하나 차이이고 둘 다 오류 없이 들어가므로, `kubectl describe networkpolicy`에서 `From:`이 몇 번 나오는지 확인한다.
:::

::: details Q5. (심화) 폴리시를 넣었는데 막히지 않는다. 무엇을 의심하는가?
먼저 CNI가 네트워크 폴리시를 지켜 주는지 본다. 지켜 주지 않는 CNI에서도 폴리시는 오류 없이 만들어진다. 그다음은 시험한 자리다. 파드가 있는 노드에서 부른 것과 그 노드의 네트워크를 쓰는 파드가 부른 것은 막지 않는다. 다른 폴리시가 같은 길을 열어 두었는지, 막기 전에 맺은 연결을 이어 쓰고 있는지도 확인한다.
:::

::: info 학습 목표
- 네임스페이스의 파드가 서로 어디까지 닿는지 재고, 막기 전과 뒤를 비교할 수 있다.
- 모두 막는 폴리시와 이름 풀이를 여는 폴리시를 적을 수 있다.
- 보내는 쪽과 받는 쪽을 함께 열어 필요한 길만 통하게 할 수 있다.
- `from`에 적은 칸을 읽고 누가 들어오는지 구분할 수 있다.
- 폴리시를 넣어도 막히지 않을 때 원인이 CNI인지, 시험한 자리인지 진단할 수 있다.
:::

::: tip 시작하기 전에
[31장](/study/kubernetes/31-pod-network)의 CNI와 [35장](/study/kubernetes/35-cluster-dns)의 이름 풀이를 이어서 쓴다. `farm`에 farm-api, farm-web, farm-db가 떠 있고, 35장에서 만든 `farm-dev`에도 farm-api가 떠 있어야 한다. `farm-dev`를 지웠다면 35장 1절의 앞 네 줄로 다시 만든다. 4절에 한 번 나오는 [36장](/study/kubernetes/36-ingress)의 Traefik은 37장 끝에서 지웠을 테니, 그 자리는 출력을 눈으로 따라간다.
:::

35장에서 개발자의 시험용 앱은 이름 하나를 고쳐 적고는 `farm`의 데이터베이스에 `test`라는 줄을 써 넣었다. 배우려고 띄운 farm-db라 소라가 그 줄을 지우는 것으로 끝났다. 농장주의 기록이 든 데이터베이스였다면 민지가 적은 적 없는 작업을 보고 물어 왔을 것이다. 조심하자는 약속만으로는 다음번을 막지 못한다. 시험용 앱이 그 데이터베이스에 닿을 까닭이 애초에 없다.

그러고 보니 닿을 까닭이 없는 앱이 하나 더 있다. farm-web은 화면을 내주는 nginx일 뿐이라 데이터베이스를 부를 일이 없다. 그런데 바깥 손님의 요청이 가장 먼저 닿는 우리 앱이 farm-web이다. nginx에서 심각한 취약점이 나와 누가 이 파드 안에서 명령을 돌릴 수 있게 된다면, 거기서 데이터베이스까지는 한 걸음이다. 남는 것은 비밀번호 하나뿐이다.

## 1. 처음에는 누구나 누구에게나

걱정이 맞는지 재어 보자. 부르는 파드 셋이 상대 셋에게 접속해 보고, 되면 `O`, 안 되면 `X`를 찍는 스크립트를 만든다. 이 장 내내 같은 스크립트를 돌려 앞뒤를 견준다.

```bash
#!/bin/bash
# reach.sh: 누가 누구에게 닿는지 표로 찍는다
printf '%-20s %-10s %-10s %s\n' from farm-web farm-api farm-db
for from in farm/farm-web farm/farm-api farm-dev/farm-api; do
  row=""
  for to in farm-web:80 farm-api:80 farm-db:5432; do
    mark=X
    kubectl exec -n ${from%/*} deployment/${from#*/} -- \
      nc -z -w 3 ${to%:*}.farm ${to#*:} >/dev/null 2>&1 && mark=O
    [ $from = farm/${to%:*} ] && mark=-        # 자기 자신은 세지 않는다
    row="$row $(printf '%-10s' $mark)"
  done
  echo "$(printf '%-20s' $from)$row"
done
```

`nc -z`는 데이터를 보내지 않고 문이 열리는지만 두드려 보는 명령이고, `-w 3`은 3초까지만 기다리라는 뜻이다. 부르는 이름에는 `.farm`을 붙여 어느 방에서든 `farm`의 것을 찾게 했다.

```bash
bash reach.sh
```

```text
from                 farm-web   farm-api   farm-db
farm/farm-web        -          O          O
farm/farm-api        O          -          O
farm-dev/farm-api    O          O          O
```

막힌 곳이 하나도 없다. 맨 오른쪽 열이 데이터베이스인데 셋 모두에게 열려 있다. 31장에서 본 규칙대로다. 파드는 어느 노드의 어느 파드에게든 주소로 바로 닿고, 네임스페이스는 그 길을 막지 않는다.

![손님과 farm-web과 farm-api와 farm-db를 잇는 필요한 길 셋과, 데이터베이스와 farm-api로 난 필요 없는 길 셋](/images/study-kubernetes/38-flat-light.png)
![손님과 farm-web과 farm-api와 farm-db를 잇는 필요한 길 셋과, 데이터베이스와 farm-api로 난 필요 없는 길 셋](/images/study-kubernetes/38-flat-dark.png)

앱이 돌아가는 데 필요한 길은 초록색 셋이다. 주황색은 쓸 까닭이 없는데도 열려 있는 길이고, 그 가운데 걱정되는 셋만 그렸다. 필요한 길만 남기도록 적는 규칙이 **네트워크 폴리시**(NetworkPolicy)다. 어느 파드에게 누가 들어와도 되고 그 파드가 어디로 나가도 되는지를 라벨로 적는다. 적힌 것을 보고 패킷을 막는 일은 노드의 CNI가 한다.

## 2. 모두 막고 시작하기

주황색 길만 골라 막으면 될 것 같지만, 막을 것을 다 떠올리기란 어렵다. 다음 달에 새 앱이 생기면 그 길도 열린 채로 시작한다. 거꾸로 모두 막아 두고 필요한 길만 열면 빠뜨린 것이 저절로 안전한 쪽에 남는다. `farm-policy.yaml`을 이렇게 시작한다.

```yaml
# farm-policy.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
spec:
  podSelector: {}                   # 이 네임스페이스의 파드 모두
  policyTypes: [Ingress, Egress]    # 들어오는 길과 나가는 길을 함께 다룬다
```

`podSelector`는 이 폴리시를 어느 파드에 걸지 고른다. 비워 두면 네임스페이스의 파드 모두다. `Ingress`는 그 파드로 들어오는 방향, `Egress`는 나가는 방향이다. 36장의 인그레스와 낱말은 같지만 여기서는 방향을 가리키는 말일 뿐이다.

막으라는 말은 어디에도 없다. 네트워크 폴리시에는 그런 말을 적을 칸이 없고, 대신 규칙이 하나 있다. 어떤 파드를 고르는 폴리시가 하나라도 생기면 그 파드의 그 방향은 [적어 둔 것만 통한다](https://kubernetes.io/docs/concepts/services-networking/network-policies/#the-two-sorts-of-pod-isolation). 여기에는 통하게 할 것을 하나도 적지 않았으니 모두 막힌다.

```bash
kubectl apply -f farm-policy.yaml
bash reach.sh
kubectl get pods
```

```text
networkpolicy.networking.k8s.io/default-deny created

from                 farm-web   farm-api   farm-db
farm/farm-web        -          X          X
farm/farm-api        X          -          X
farm-dev/farm-api    X          X          X

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-f66f689cc-h5555    1/1     Running   0          64s
farm-api-f66f689cc-nxzv4    1/1     Running   0          64s
farm-api-f66f689cc-t7j5c    1/1     Running   0          64s
farm-db-0                   1/1     Running   0          116s
farm-web-6958588647-rxvkv   1/1     Running   0          2m21s
farm-web-6958588647-zhcm4   1/1     Running   0          2m21s
```

안 되는 것마다 끝까지 기다리느라 표가 다 나오는 데 40초쯤 걸린다. 넣은 폴리시가 노드에 퍼지기까지 1초쯤 걸릴 때도 있으니, `O`가 섞여 나오면 한 번 더 친다. 모두 `X`가 되었다. `farm-dev`에는 폴리시를 하나도 두지 않았는데도 막혔다. 들어오는 쪽에서 문을 닫았기 때문이다. 남의 방에서 오는 것을 막을 때는 이렇게 지킬 것이 있는 방에 규칙을 둔다.

그런데 파드는 모두 `1/1`이다. farm-api의 readiness 프로브는 8080번을 두드려 보는 것이니 함께 막혔어야 할 것 같다. 프로브를 보내는 것은 파드와 같은 노드에 있는 kubelet이고, [자기 노드에서 오는 것](https://kubernetes.io/docs/concepts/services-networking/network-policies/)은 폴리시가 막지 않는다. `kubectl exec`가 여전히 되는 것도 비슷하다. 이 명령은 파드의 네트워크가 아니라 노드의 kubelet을 거쳐 들어간다.

### 막았더니 이름도 안 풀린다

앱의 눈에는 이 상황이 어떻게 보일까. farm-web에서 farm-api를 불러 본다.

```bash
kubectl exec deployment/farm-web -- wget -qO- -T 3 http://farm-api/fields
```

```text
wget: bad address 'farm-api'
command terminated with exit code 1
```

5초를 기다린 끝에 이름이 틀렸다고 한다. 이름은 맞다. 35장에서 답이 없는 DNS를 만났을 때 본 모습이 이것이다. 접속하려면 이름부터 풀어야 하는데, `kube-system`의 CoreDNS로 물으러 가는 길까지 막힌 것이다. 폴리시를 넣은 사람이 아니라면 DNS가 고장 났다고 여기기 쉽다.

이름 풀이는 모든 앱에 필요하니 가장 먼저 연다. `farm-policy.yaml`에 이어 적는다.

```yaml
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns
spec:
  podSelector: {}
  policyTypes: [Egress]
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
          podSelector:
            matchLabels:
              k8s-app: kube-dns     # CoreDNS의 파드만
      ports:
        - {protocol: UDP, port: 53}
        - {protocol: TCP, port: 53}
```

`egress` 아래가 처음 적는 여는 규칙이다. `to`에는 어디로 가도 되는지를, `ports`에는 몇 번으로 가도 되는지를 적는다. 네임스페이스는 이름이 아니라 라벨로 고른다. `kubernetes.io/metadata.name`은 쿠버네티스가 네임스페이스마다 [저절로 붙여 두는 라벨](https://kubernetes.io/docs/concepts/services-networking/network-policies/#targeting-a-namespace-by-its-name)이고 값이 곧 이름이다. DNS는 주로 UDP로 묻지만 답이 길면 TCP로 다시 물으므로 둘 다 연다.

`default-deny`는 고치지도 지우지도 않고 그대로 둔다. 모두 막는 폴리시가 남아 있으면 `allow-dns`를 더해도 막힐 것 같지만, 앞에서 보았듯 폴리시에는 막으라는 말이 없다. 한 파드를 고르는 폴리시가 여럿이면 저마다 적어 둔 여는 규칙이 [모두 합쳐지고](https://kubernetes.io/docs/concepts/services-networking/network-policies/#the-two-sorts-of-pod-isolation), 그 가운데 하나에만 맞아도 통한다. `default-deny`는 여는 규칙이 없어 보탠 것이 없고, `allow-dns`가 53번을 보탠다. 그러니 이제 `farm`의 파드에게 열린 길은 CoreDNS로 나가는 53번 하나다. 3절에서 앱마다 폴리시를 더하는 것도 이 목록에 길을 하나씩 보태는 일이다.

```bash
kubectl apply -f farm-policy.yaml
kubectl exec deployment/farm-web -- wget -qO- -T 3 http://farm-api/fields
```

```text
networkpolicy.networking.k8s.io/default-deny unchanged
networkpolicy.networking.k8s.io/allow-dns created

wget: download timed out
command terminated with exit code 1
```

말이 바뀌었다. 이름은 풀렸고 이번에는 접속하다가 시간이 다 됐다. 34장의 말로 하면 거절이 아니라 패킷이 사라진 것이다. 막힌 길에서는 늘 이 모습이 나온다.

## 3. 필요한 길만 열기

초록색 길을 하나씩 살린다. 앱마다 폴리시를 하나씩 두고, 거기에 누가 나를 부르는지와 내가 누구를 부르는지를 함께 적기로 한다. farm-web부터 이어 적는다.

```yaml
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: farm-web
spec:
  podSelector:
    matchLabels:
      app: farm-web                 # farm-web 파드에 거는 폴리시
  policyTypes: [Ingress, Egress]
  ingress:
    - ports:                        # from이 없으니 누구나 80번으로 들어온다
        - {protocol: TCP, port: 80}
  egress:
    - to:                           # 나가는 곳은 farm-api의 8080번뿐
        - podSelector:
            matchLabels:
              app: farm-api
      ports:
        - {protocol: TCP, port: 8080}
```

화면은 누구에게나 보여 주는 것이라 들어오는 쪽에는 포트만 적었다. 나가는 쪽은 farm-api로만 열었다. 이만하면 farm-web이 farm-api를 부를 수 있을 것 같다.

```bash
kubectl apply -f farm-policy.yaml
kubectl exec deployment/farm-web -- wget -qO- -T 3 http://farm-api/fields
```

```text
…
networkpolicy.networking.k8s.io/farm-web created

wget: download timed out
command terminated with exit code 1
```

아직이다. 길 하나에 문이 둘 있기 때문이다.

![farm-web에서 나가는 문과 farm-api로 들어오는 문이 따로 있어 둘 다 열려야 연결되는 모습](/images/study-kubernetes/38-two-doors-light.png)
![farm-web에서 나가는 문과 farm-api로 들어오는 문이 따로 있어 둘 다 열려야 연결되는 모습](/images/study-kubernetes/38-two-doors-dark.png)

방금 연 것은 왼쪽, farm-web에서 나가는 문이다. 오른쪽, farm-api로 들어오는 문을 여는 규칙은 아직 어느 폴리시에도 없다. 둘 다 열려야 연결이 맺어진다. farm-api의 폴리시를 이어 적는다.

```yaml
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: farm-api
spec:
  podSelector:
    matchLabels:
      app: farm-api
  policyTypes: [Ingress, Egress]
  ingress:
    - from:                         # 들어오는 것은 farm-web만
        - podSelector:
            matchLabels:
              app: farm-web
      ports:
        - {protocol: TCP, port: 8080}
```

```bash
kubectl apply -f farm-policy.yaml
kubectl exec deployment/farm-web -- wget -qO- -T 3 http://farm-api/fields
```

```text
…
networkpolicy.networking.k8s.io/farm-api created

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
```

밭 목록이 돌아왔다. 답이 되돌아가는 길은 적지 않았는데도 통한다. 허락받고 맺은 연결이면 거기에 실려 오는 답은 저절로 지나간다.

### 적는 것은 파드의 포트다

`wget`은 80번으로 불렀는데 폴리시에는 8080번을 적었다. 둘 다 80으로 고쳐 넣으면 다시 시간 초과가 난다. 34장에서 본 대로 서비스의 주소와 80번은 노드의 규칙에만 있는 것이고, 패킷이 길을 떠나기 전에 파드의 주소와 8080번으로 바뀐다. CNI가 견주어 보는 것은 바뀐 다음의 번호다. 그래서 폴리시에는 서비스의 `port`가 아니라 앱이 듣는 번호를 적는다. 고르는 것도 마찬가지여서 서비스의 이름을 적을 칸은 없고 파드의 라벨만 적는다.

이제 farm-api에서 farm-db로 가는 길이 남았다. 바로 앞에 적은 farm-api 폴리시에 `egress`를 이어 붙이고, farm-db의 폴리시를 새로 적는다.

```yaml
  egress:
    - to:                           # farm-api가 나가는 곳은 farm-db뿐
        - podSelector:
            matchLabels:
              app: farm-db
      ports:
        - {protocol: TCP, port: 5432}
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: farm-db
spec:
  podSelector:
    matchLabels:
      app: farm-db
  policyTypes: [Ingress, Egress]    # 나가는 길은 적지 않아 막힌 채다
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: farm-api
      ports:
        - {protocol: TCP, port: 5432}
```

```bash
kubectl apply -f farm-policy.yaml
bash reach.sh
```

```text
…
networkpolicy.networking.k8s.io/farm-db created

from                 farm-web   farm-api   farm-db
farm/farm-web        -          O          X
farm/farm-api        X          -          O
farm-dev/farm-api    O          X          X
```

1절의 표와 견주어 보자. 일곱이던 `O`가 셋만 남았다. farm-db에 닿는 것은 farm-api뿐이다. farm-web이 뚫려도 거기서 데이터베이스의 문을 두드릴 수는 없다. 개발자의 앱도 이제 `farm`의 데이터베이스에 글을 쓰지 못한다.

![손님에서 farm-web, farm-api, farm-db로 이어지는 길 셋만 남고 나머지 길은 막힌 모습](/images/study-kubernetes/38-after-light.png)
![손님에서 farm-web, farm-api, farm-db로 이어지는 길 셋만 남고 나머지 길은 막힌 모습](/images/study-kubernetes/38-after-dark.png)

`farm-dev`에서 farm-web으로 가는 길은 열려 있다. 누구나 볼 수 있는 화면이니 손님과 같은 문으로 들어오는 것까지 막지는 않았다.

::: warning 잊은 길은 나중에 드러난다
방금 적은 목록에는 빠진 것이 있다. [24장](/study/kubernetes/24-job-cronjob)의 `field-stats`는 새벽 세 시에 farm-api를 부른다. 크론잡을 걸어 두었다면 낮에는 아무도 모르다가 새벽에 잡이 실패한다. API 서버에 말을 거는 앱도 마찬가지로 막힌다([44장](/study/kubernetes/44-service-accounts)).

그래서 이미 손님을 받고 있는 앱이라면 순서를 뒤집는다. 앱 하나에만 폴리시를 붙여 며칠 지켜보고, 다음 앱으로 넘어가고, `default-deny`는 맨 마지막에 넣는다. 운영에서 이 순서를 밟는 이야기는 보안 스터디의 [컨테이너와 쿠버네티스](/study/security/16-container-kubernetes)에 있다.
:::

## 4. 고르는 법의 함정

빠진 길이 하나 더 있다. 36장에서 휴대폰 앱을 위해 연 `api.saessak.example`은 farm-web을 거치지 않고 Traefik이 farm-api로 바로 보낸다. Traefik은 `traefik` 네임스페이스에 있는데, `podSelector`만 적으면 폴리시와 같은 네임스페이스의 파드만 고른다. 다른 방의 파드는 2절의 `allow-dns`에서처럼 `namespaceSelector`를 함께 적어 고른다. farm-api 폴리시의 `from`에 다섯 줄을 더 넣는다.

```yaml
    - from:
        - podSelector:              # farm-web이거나
            matchLabels:
              app: farm-web
        - namespaceSelector:        # traefik 네임스페이스에 있는
            matchLabels:
              kubernetes.io/metadata.name: traefik
          podSelector:              # Traefik 파드이거나
            matchLabels:
              app: traefik
      ports:
        # …
```

37장의 끝에서 Traefik을 지웠다면 폴리시만 적어 넣고, 아래에서는 넣기 전과 뒤의 답이 어떻게 바뀌었는지만 본다. 없는 네임스페이스를 적어도 오류는 나지 않는다.

```bash
kubectl exec -n traefik deployment/traefik -- wget -qO- -T 3 http://farm-api.farm/fields
kubectl apply -f farm-policy.yaml
kubectl exec -n traefik deployment/traefik -- wget -qO- -T 3 http://farm-api.farm/fields
```

```text
wget: download timed out
command terminated with exit code 1

…
networkpolicy.networking.k8s.io/farm-api configured
networkpolicy.networking.k8s.io/farm-db unchanged

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]
```

`from` 아래에서 하이픈으로 시작하는 덩어리 하나를 칸이라고 하자. 칸이 여럿이면 하나만 맞아도 들어온다. 한 칸 안에 함께 적은 것은 모두 맞아야 한다. 위의 규칙은 칸이 둘이고, 둘째 칸에는 네임스페이스와 파드의 조건이 함께 들어 있다.

### 하이픈 하나의 차이

개발자가 부탁을 하나 해 왔다. `farm-dev`에서 `field-stats`를 새로 만드는 동안만 `farm`의 밭 목록을 읽게 해 달라는 것이다. 잠깐 열 길이니 파일을 따로 둔다. 2절에서 보았듯 폴리시는 합쳐지므로, 앞의 것을 고치지 않고 하나를 더 넣었다가 다 쓰면 그것만 지우면 된다.

```yaml
# open-dev.yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: open-dev
spec:
  podSelector:
    matchLabels:
      app: farm-api
  policyTypes: [Ingress]
  ingress:
    - from:
        - namespaceSelector:        # farm-dev에 있는
            matchLabels:
              kubernetes.io/metadata.name: farm-dev
          podSelector:              # field-stats만
            matchLabels:
              app: field-stats
      ports:
        - {protocol: TCP, port: 8080}
```

그 라벨을 단 파드를 하나 띄워 불러 보고, 라벨이 다른 파드에서도 불러 본다.

```bash
kubectl run field-stats -n farm-dev --image=busybox:1.37 --labels=app=field-stats -- sleep 7200
kubectl wait -n farm-dev --for=condition=Ready pod/field-stats
kubectl apply -f open-dev.yaml
kubectl exec -n farm-dev field-stats -- wget -qO- -T 3 http://farm-api.farm/fields
kubectl exec -n farm-dev deployment/farm-api -- wget -qO- -T 3 http://farm-api.farm/fields
```

```text
…
networkpolicy.networking.k8s.io/open-dev created

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]

wget: download timed out
command terminated with exit code 1
```

`field-stats`만 들어왔다. 이제 손이 미끄러져 `podSelector` 앞에 하이픈이 하나 더 붙었다고 하자.

```yaml
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: farm-dev
        - podSelector:              # 하이픈이 붙어 새 칸이 되었다
            matchLabels:
              app: field-stats
```

고쳐 넣고 같은 두 줄을 다시 친 다음, 쿠버네티스가 이것을 어떻게 읽었는지 묻는다.

```bash
kubectl apply -f open-dev.yaml
kubectl exec -n farm-dev field-stats -- wget -qO- -T 3 http://farm-api.farm/fields
kubectl exec -n farm-dev deployment/farm-api -- wget -qO- -T 3 http://farm-api.farm/fields
kubectl describe networkpolicy open-dev
```

```text
networkpolicy.networking.k8s.io/open-dev configured

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]

[{"id": 1, "name": "앞들 논", "crop": "벼"}, {"id": 2, "name": "언덕 밭", "crop": "콩"}]

…
  Allowing ingress traffic:
    To Port: 8080/TCP
    From:
      NamespaceSelector: kubernetes.io/metadata.name=farm-dev
    From:
      PodSelector: app=field-stats
…
```

오류는 없었는데 막혀야 할 파드까지 들어왔다. `From:`이 두 번 나온 것이 단서다. 칸이 둘이 되면서 뜻도 "`farm-dev`에 있는 `field-stats`"에서 "`farm-dev`에 있는 파드 모두, 또는 `farm`의 `field-stats`"로 바뀌었다. 받는 쪽 문이 엉뚱한 파드에게까지 열린 것이다.

![한 칸에 적으면 farm-dev의 field-stats만, 두 칸으로 나누면 farm-dev의 모든 파드와 farm의 field-stats가 들어오는 모습](/images/study-kubernetes/38-one-or-two-light.png)
![한 칸에 적으면 farm-dev의 field-stats만, 두 칸으로 나누면 farm-dev의 모든 파드와 farm의 field-stats가 들어오는 모습](/images/study-kubernetes/38-one-or-two-dark.png)

너무 많이 연 규칙은 누구의 접속도 망가뜨리지 않으므로 아무도 불평하지 않는다. 그래서 폴리시를 넣은 다음에는 들어와야 할 파드만이 아니라 막혀야 할 파드에서도 불러 본다. 시험이 끝났으면 `kubectl delete -f open-dev.yaml`로 이 길만 거둔다.

### 클러스터 밖의 주소

나가는 길을 막았으니 35장에서 이야기한 날씨 API도 부를 수 없다. 바깥에는 라벨이 없으므로 주소의 범위를 적는 `ipBlock`을 쓴다. farm-api의 `egress`에 한 칸을 더하면 이런 모양이다.

```yaml
    - to:
        - ipBlock:
            cidr: 0.0.0.0/0         # 어디든 되지만
            except: [10.0.0.0/8, 172.16.0.0/12, 192.168.0.0/16]   # 안쪽 주소는 뺀다
      ports:
        - {protocol: TCP, port: 443}
```

넣고 보니 바깥의 443번에는 닿고, 클러스터 안의 443번은 막힌 그대로였다. `api.weather.example`처럼 이름으로는 적지 못한다. 바깥 서비스의 주소는 바뀌기 마련이라 보통은 이만큼 넓게 연다. 이름으로 막아야 한다면 [Cilium](https://docs.cilium.io/en/stable/security/policy/layer3/#dns-based)처럼 자기만의 규칙을 더 가진 CNI를 쓴다.

## 5. 지켜 주는 것은 CNI다

지금까지 막힌 것은 12장에서 kind가 깔아 준 kindnet이 폴리시를 지켜 주기 때문이다. 쿠버네티스는 폴리시를 받아 적기만 한다. 지켜 주지 않는 CNI를 쓰는 클러스터에서도 `kubectl apply`는 `created`라고 답하고, `kubectl get networkpolicy`에도 멀쩡히 나온다. [아무 일도 일어나지 않을 뿐이다](https://kubernetes.io/docs/concepts/services-networking/network-policies/#prerequisites). 31장에서 견준 것 가운데서는 flannel이 그렇다.

그러니 새 클러스터에서는 믿기 전에 재 본다. 빈 네임스페이스에 앱 둘을 띄우고 `default-deny`를 넣은 다음, 2절처럼 표가 모두 `X`로 바뀌는지 보면 된다. 이때 속기 쉬운 자리가 둘 있다.

첫째는 노드에서 부르는 것이다. farm-api 파드 하나를 골라 두 노드에서 불러 보았다. 주소가 `10.244.2.220`인 이 파드는 `saessak-worker`에 있다.

```bash
docker exec saessak-worker curl -sS -m 3 http://10.244.2.220:8080/healthz
docker exec saessak-worker2 curl -sS -m 3 http://10.244.2.220:8080/healthz
```

```text
{"alive": true}

curl: (28) Connection timed out after 3002 milliseconds
```

같은 노드에서 부른 것은 통하고 다른 노드에서 부른 것은 막혔다. 프로브가 살아 있던 까닭이 이 한 줄이다. 시험을 파드와 같은 노드에서 했다면 폴리시가 듣지 않는다고 잘못 알기 쉽다. 이것은 틈이기도 하다. `hostNetwork: true`로 노드의 네트워크를 쓰는 파드가 부르면 노드가 부른 것과 구별되지 않는다. 같은 노드에 그런 파드를 띄워 보니 폴리시를 지나 farm-api에 닿았다. 아무나 그런 파드를 띄우지 못하게 하는 일은 [45장](/study/kubernetes/45-pod-security)이 맡는다.

둘째는 막 뜬 파드다. 띄우자마자 farm-web을 네 번 두드리는 파드를 `farm`에 하나 띄웠다. 주소는 farm-web 파드의 것이다. 이 파드에는 `default-deny`가 걸리니 네 번 다 막혀야 한다.

```bash
kubectl run fresh --image=busybox:1.37 --restart=Never -- \
  sh -c 'for i in 1 2 3 4; do nc -z -w 1 10.244.2.213 80 && echo O || echo X; sleep 1; done'
sleep 10; kubectl logs fresh
```

```text
O
X
X
X
```

첫 번째가 새어 나갔다. 몇 번을 다시 해도 그랬다. 새 파드의 주소가 kindnet의 규칙에 들어가기까지 짧은 틈이 있기 때문으로 보인다. 틈이 있는지, 얼마나 긴지는 CNI마다 다르다. `kubectl run`으로 한 번 불러 보고 "안 막힌다"고 하지 말고, 떠 있던 파드에서 재거나 몇 번 되풀이한다. 막기 전에 맺은 연결도 살아남을 수 있다. 8초 걸리는 요청을 보내 놓고 2초 뒤에 모두 막아 보았더니, 그 요청은 끝까지 답을 받았다. 이것도 [CNI가 정하기 나름](https://kubernetes.io/docs/concepts/services-networking/network-policies/#networkpolicy-s-impact-on-existing-connections)이다.

31장에서 남겨 둔 걱정도 여기서 풀린다. 노드와 같은 네트워크에 있는 컴퓨터가 길을 알면 파드에 바로 닿는다고 했다. 폴리시를 넣고 같은 실험을 다시 하니, 누구에게나 연 farm-web에는 여전히 닿았지만 farm-db에는 닿지 못했다.

### 네트워크 폴리시가 하지 않는 일

보는 것은 주소와 포트까지다. `/fields`는 되고 `/crash`는 안 된다는 식으로 요청의 속을 가리지 못하고, 부르는 쪽이 누구인지 인증서로 확인하지도 않는다. 그런 일은 [60장](/study/kubernetes/60-service-mesh)의 서비스 메시가 한다. 막았다는 기록도 남지 않는다. 시간 초과가 났을 때 폴리시 때문인지는 사람이 `kubectl get networkpolicy`를 쳐 보고 짐작해야 한다.

그리고 폴리시는 네임스페이스의 물건이라, 그 방을 맡은 사람이 지울 수 있다. 어느 방에서도 뒤집지 못하는 규칙을 클러스터 전체에 두고 싶을 때 쓰라고 나온 것이 [ClusterNetworkPolicy](https://network-policy-api.sigs.k8s.io/)다. 관리자가 정하고, 여는 규칙만이 아니라 막는 규칙(`Deny`)도 적을 수 있다. 네임스페이스의 폴리시보다 먼저 볼지, 아무 폴리시도 없을 때의 기본으로 쓸지도 고른다. 아직 베타이고, Calico 3.32나 Cilium 1.20처럼 [이것을 지원하는 CNI](https://network-policy-api.sigs.k8s.io/implementations/)가 있어야 한다. 여러 팀이 클러스터를 나눠 쓰는 [61장](/study/kubernetes/61-multi-tenancy)에서 이 고민이 다시 나온다.

### 치우기

여기서 만든 폴리시는 모두 지운다. 다음 장부터 새 파드를 여럿 띄워 보는데, 그때마다 길을 열어야 하면 배우는 데 방해가 된다. 그래도 `farm-policy.yaml`은 버리지 않는다. [62장](/study/kubernetes/62-capstone)에서 앱을 처음부터 다시 올리며 함께 넣는다.

```bash
kubectl delete -f farm-policy.yaml
kubectl delete pod fresh
kubectl delete namespace farm-dev
kubectl get networkpolicy
```

```text
…
No resources found in farm namespace.
```

::: tip 핵심 정리
- 폴리시가 없으면 어느 파드든 어느 파드에게나 닿는다. 파드를 고르는 폴리시가 하나라도 생기면 그 방향은 적힌 것만 통한다. 폴리시가 여럿이면 여는 규칙이 합쳐진다.
- 네임스페이스마다 모두 막고 필요한 길을 연다. 이름 풀이(CoreDNS의 53번)를 가장 먼저 열지 않으면 접속 문제가 DNS 고장처럼 보인다.
- 길 하나에 문이 둘이다. 보내는 쪽의 `egress`와 받는 쪽의 `ingress`를 모두 열고, 서비스의 포트가 아니라 파드의 포트를 적는다.
- 한 칸에 적은 조건은 모두 맞아야 하고, 칸이 여럿이면 하나만 맞아도 된다. `describe`의 `From:`을 세고, 막혀야 할 파드에서도 불러 본다.
- 지켜 주는 것은 CNI다. 같은 노드에서 오는 것은 막지 않으며, 막 뜬 파드로 시험하면 속을 수 있다.
:::

## 문제로 확인하기

::: quiz 확인
일정을 보여 주는 앱 `calendar`에 모두 막기를 걸고, farm-web에서 들어오는 길을 열었다. farm-web의 나가는 길에도 `calendar`를 같은 번호로 적었다. 그런데 `http://calendar`를 부르면 시간 초과가 난다. 폴리시의 `port`를 몇 번으로 고쳐야 하는가?

```yaml
kind: Service
metadata:
  name: calendar
spec:
  selector:
    app: calendar
  ports:
    - port: 80
      targetPort: 3000
---
kind: NetworkPolicy
# …
  ingress:
    - from:
        - podSelector:
            matchLabels:
              app: farm-web
      ports:
        - {protocol: TCP, port: 80}
```

답: 3000 | 3000번

80번은 서비스가 받는 번호다. 패킷은 노드에서 파드의 주소와 3000번으로 바뀐 다음 CNI의 규칙을 만나므로, 폴리시에는 앱이 듣는 3000을 적는다. 보내는 쪽인 farm-web의 `egress`도 함께 고친다.

번호 대신 파드의 포트에 붙인 이름을 적어도 된다. 어느 쪽이든 서비스에 적은 `port`는 폴리시와 상관이 없다.
:::

::: quiz 확인
`farm`의 farm-db에는 들어오는 길을 모두 막는 폴리시와 아래 폴리시가 함께 걸려 있다. 부르는 쪽의 나가는 길을 막는 폴리시는 없다. farm-db의 5432번에 닿지 **못하는** 파드는 무엇인가?

```yaml
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: stats
        - podSelector:
            matchLabels:
              app: report
      ports:
        - {protocol: TCP, port: 5432}
```

1. `farm`에 있는, `app: report` 라벨을 단 파드
2. `stats`에 있는, `app: report` 라벨을 단 파드
3. `stats`에 있는, 아무 라벨도 없는 파드
4. `farm`에 있는, `app: farm-web` 라벨을 단 파드

답: 4

모두 막는 폴리시가 함께 있어도 여는 규칙은 합쳐지므로, 아래의 규칙에 맞는 파드는 들어온다. 하이픈이 둘이니 칸도 둘이고, 하나만 맞으면 된다. 첫 칸은 `stats`의 모든 파드를, 둘째 칸은 폴리시와 같은 `farm`에서 `app: report`를 단 파드를 연다. farm-web은 어느 칸에도 맞지 않는다.

아무 라벨도 없는 `stats`의 파드가 막힌다고 보았다면 두 조건을 함께 본 것이다. `stats`의 `report`만 열 생각이었다면 `podSelector` 앞의 하이픈을 지워 한 칸으로 만든다.
:::

::: quiz 확인
사무실의 서버로 세운 시험용 클러스터에 2절의 `default-deny`를 넣었다. 1분이 지나 떠 있던 파드에서 재 보니 이렇다. 가장 그럴듯한 까닭은 무엇인가?

```text
$ kubectl get networkpolicy
NAME           POD-SELECTOR   AGE
default-deny   <none>         62s

$ bash reach.sh
from                 farm-web   farm-api   farm-db
farm/farm-web        -          O          O
farm/farm-api        O          -          O
farm-dev/farm-api    O          O          O
```

1. `POD-SELECTOR`가 `<none>`이라 아무 파드도 고르지 못했다
2. 이 클러스터의 CNI가 네트워크 폴리시를 지키지 않는다
3. 이름 풀이를 열지 않아 폴리시가 아직 켜지지 않았다
4. `farm-dev`에도 같은 폴리시를 넣어야 켜진다

답: 2

폴리시는 만들어졌는데 막힌 길이 하나도 없다. 규칙을 받아 적은 쿠버네티스와 막는 일을 하는 CNI가 따로라서 생기는 모습이다. 지켜 주는 CNI로 바꾸거나 그런 기능을 더해 주는 것을 함께 깐다.

`<none>`은 고르는 조건이 없다는 뜻이고, 조건이 없으면 네임스페이스의 파드 모두를 고른다. 2절의 클러스터에서도 똑같이 `<none>`이라고 나왔지만 모두 막혔다. 이름 풀이나 `farm-dev`의 폴리시는 이 폴리시가 켜지는 것과 상관이 없다.
:::

## 다음 챕터

[볼륨](/study/kubernetes/39-k8s-volumes)부터는 저장소로 넘어간다. 컨테이너가 다시 뜨면 안에 적은 파일이 어디까지 남는지부터 확인한다.
