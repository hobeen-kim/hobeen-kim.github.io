---
title: "밖에서 들어오는 길"
description: "클러스터 밖의 손님이 앱에 닿게 한다. 노드에 문을 열고, 노트북에서 로드밸런서의 주소를 받아 보고, 로그에서 사라진 손님의 주소를 되찾는다. 거꾸로 클러스터 안에서 바깥의 서버를 이름으로 부르는 법도 다룬다."
date: 2026-12-24
tags: [쿠버네티스, 서비스, NodePort, LoadBalancer, externalTrafficPolicy]
prev: /study/kubernetes/32-service
next: /study/kubernetes/34-kube-proxy
---

# 밖에서 들어오는 길

## 면접 질문

::: details Q1. (기본) ClusterIP, NodePort, LoadBalancer는 어떤 관계인가?
뒤의 것이 앞의 것을 품고 한 겹씩 넓어진다. ClusterIP는 클러스터 안에서만 통하는 주소다. NodePort는 거기에 더해 모든 노드에 같은 번호의 문을 열어 노드의 주소로도 들어오게 한다. LoadBalancer는 그 노드들 앞에 로드밸런서를 하나 세워 바깥의 주소를 준다. 그래서 `LoadBalancer`로 만든 서비스에도 ClusterIP와 노드 포트가 함께 있다.
:::

::: details Q2. (기본) type: LoadBalancer로 만든 서비스의 EXTERNAL-IP가 계속 pending이다. 왜 그런가?
로드밸런서를 만들어 줄 프로그램이 클러스터에 없기 때문이다. 쿠버네티스는 이런 것이 필요하다고 적어 둘 뿐 스스로 만들지 않는다. 클라우드에서는 클라우드의 컨트롤러가 이것을 보고 만들고, 자기 서버라면 MetalLB 같은 것을 깔아야 한다. 맡은 이가 아예 없으면 오류도 이벤트도 남지 않는다.
:::

::: details Q3. (심화) 앱의 로그에 손님 대신 노드의 주소가 찍힌다. 까닭과 해결책은?
요청을 받은 노드가 다른 노드의 파드로 넘기면서 출발지를 자기 주소로 바꾸기 때문이다. 답장이 자기를 거쳐 돌아오게 하려는 것이다. 서비스에 `externalTrafficPolicy: Local`을 적으면 자기 노드의 파드에게만 보내므로 바꿀 필요가 없어 손님의 주소가 남는다. 그 대신 파드가 없는 노드로 들어온 요청은 버려지고, 노드마다 파드 수가 다르면 일이 쏠린다. 앞의 로드밸런서가 연결을 새로 맺는 종류라면 이렇게 해도 로드밸런서의 주소가 보인다.
:::

::: details Q4. (심화) 클러스터 밖의 데이터베이스를 서비스 이름으로 부르는 두 방법은 어떻게 다른가?
이름이 있으면 ExternalName, 주소만 있으면 셀렉터 없는 서비스다. ExternalName은 DNS에서 다른 이름을 알려 주기만 하므로 포트를 바꿔 주지 않는다. 셀렉터 없는 서비스는 엔드포인트슬라이스에 바깥 주소를 직접 적는 것이고, 대표 주소를 거치므로 포트도 바꿀 수 있다. ExternalName은 HTTPS에서 탈이 나기 쉽다. 부른 이름과 인증서의 이름이 다르기 때문이다.
:::

::: info 학습 목표
- `ClusterIP`, `NodePort`, `LoadBalancer`가 무엇을 하나씩 더하는지 설명할 수 있다.
- `EXTERNAL-IP`가 `<pending>`에 멈춘 까닭을 진단할 수 있다.
- `externalTrafficPolicy`의 두 값을 비교하고 앱에 맞는 쪽을 고를 수 있다.
- 클러스터 밖의 서버를 클러스터 안의 이름으로 부르게 만들 수 있다.
- 들어오는 길 다섯 가지 가운데 상황에 맞는 것을 고를 수 있다.
:::

::: tip 시작하기 전에
[32장](/study/kubernetes/32-service)의 서비스와 [21장](/study/kubernetes/21-configmap-secret)에서 만든 farm-web을 쓴다. 클라우드의 로드밸런서는 만들어 보지 않았고, 노트북에서 흉내 내는 도구로 대신했다.
:::

클러스터 안은 이제 이름 하나로 다 통한다. farm-web은 farm-api를, farm-api는 farm-db를 이름으로 부른다. 그런데 정작 손님인 민지가 들어올 길이 없다. 그동안 소라는 `kubectl port-forward`로 화면을 확인했다. 이 길은 소라의 노트북에만 있고, 창을 닫으면 사라진다. `farm.saessak.example`을 치는 농장주들에게 줄 수 있는 길이 아니다.

## 1. 노드의 문 열기

서비스의 주소를 알려 주면 되지 않을까. 클러스터 밖에 컴퓨터를 한 대 두고 불러 본다. 노드들이 붙어 있는 도커 네트워크 `kind`에 컨테이너를 하나 띄워, 이것을 민지의 컴퓨터인 셈 친다. 맥과 윈도우에서는 노드가 도커의 가상 머신 안에 있어 노트북에서 바로 닿지 않는데, 이렇게 하면 어디서나 같은 결과를 본다.

```bash
docker run -d --name guest --network kind alpine:3 sleep infinity
kubectl get service farm-web
docker exec guest wget -T 5 -O- http://10.96.110.25/ping
```

```text
…
NAME       TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE
farm-web   ClusterIP   10.96.110.25   <none>        80/TCP    3s

Connecting to 10.96.110.25 (10.96.110.25:80)
wget: download timed out
```

답이 없다. `10.96.110.25`는 클러스터의 노드들만 아는 주소라서, 바깥의 컴퓨터는 어디로 보내야 할지 모른다. 바깥에서도 알 수 있는 것은 노드의 주소다. 그러니 노드에 문을 내면 된다. `farm-web.yaml` 끝의 서비스에 두 줄을 더한다.

```yaml
spec:
  type: NodePort           # 노드마다 문을 연다
  selector:
    app: farm-web
  ports:
    - port: 80
      targetPort: 80
      nodePort: 30080      # 그 문의 번호
```

넣고 나서 노드 셋을 차례로 두드려 본다. `kind` 네트워크 안에서는 7장에서 본 대로 컨테이너의 이름이 통하므로 노드의 이름을 그대로 쓴다.

```bash
kubectl apply -f farm-web.yaml
kubectl get service farm-web
for n in saessak-control-plane saessak-worker saessak-worker2; do docker exec guest wget -T 5 -qO- http://$n:30080/ping; done
```

```text
…
NAME       TYPE       CLUSTER-IP     EXTERNAL-IP   PORT(S)        AGE
farm-web   NodePort   10.96.110.25   <none>        80:30080/TCP   9s

web ok
web ok
web ok
```

셋 다 답했다. farm-web의 파드는 워커 노드 둘에만 있는데 컨트롤 플레인을 두드려도 답이 온다. **NodePort**는 파드가 있는 노드만이 아니라 클러스터의 모든 노드에 같은 번호의 문을 연다. 어느 노드로 들어오든 32장에서 본 규칙을 타고 파드로 넘어간다. 문이라고 했지만 그 번호를 듣고 있는 프로그램은 없다. 노드에서 열린 포트를 살펴봐도 30080번은 나오지 않는다. 이것도 커널의 규칙이 한다([34장](/study/kubernetes/34-kube-proxy)).

`PORT(S)`의 `80:30080`은 앞이 서비스의 번호, 뒤가 노드의 번호다. `docker run -p`와 순서가 반대라 헷갈리기 쉽다. 뒤의 번호는 아무거나 쓸 수 없다. 80을 적어 넣으면 거절당한다.

```text
The Service "farm-web" is invalid: spec.ports[0].nodePort: Invalid value: 80: provided port is not in the valid range. The range of valid ports is 30000-32767
```

노드가 스스로 쓰는 번호와 부딪히지 않게 떼어 놓은 범위다. `nodePort`를 적지 않으면 이 안에서 빈 번호를 골라 준다.

밖에서 닿기는 했는데 손님에게 이대로 줄 수 있을까. 주소 뒤에 `:30080`을 붙여 달라고 해야 한다. 노드가 셋이니 어느 주소를 알려 줄지도 골라야 한다. 하나를 골라 알려 주었다가 그 노드가 멈추면, 다른 두 노드가 멀쩡해도 손님은 들어오지 못한다. 노드들 앞에서 살아 있는 쪽으로 나눠 보내 줄 것이 하나 더 필요하다.

::: warning 문은 모든 노드에 열린다
노드에 공인 주소가 붙어 있으면 `NodePort` 하나로 온 인터넷에 문이 열린다. 클라우드라면 보안 그룹 같은 방화벽에서 30000~32767번을 막아 두고, 로드밸런서만 지나가게 연다.
:::

## 2. 로드밸런서는 누가 만드나

그 앞자리를 맡는 장비가 로드밸런서다. 쿠버네티스에서는 `type` 한 줄로 부탁한다. `NodePort`를 `LoadBalancer`로 고쳐 넣는다.

```bash
kubectl apply -f farm-web.yaml
kubectl get service farm-web
kubectl describe service farm-web
```

```text
…
NAME       TYPE           CLUSTER-IP     EXTERNAL-IP   PORT(S)        AGE
farm-web   LoadBalancer   10.96.110.25   <pending>     80:30080/TCP   16s

…
Events:                   <none>
```

`EXTERNAL-IP`가 `<pending>`이다. 몇 분을 기다려도 그대로이고, 까닭을 찾으려고 `describe`를 쳐도 이벤트 한 줄 없다. 고장이 난 것이 아니라 이 부탁을 받을 이가 없다. 쿠버네티스에는 로드밸런서가 들어 있지 않다. `type: LoadBalancer`는 로드밸런서가 하나 필요하다고 적어 둔 신청서일 뿐이다.

클라우드에서는 13장에서 이름만 본 cloud-controller-manager나 클라우드가 따로 내놓은 컨트롤러가 이 신청서를 보고 진짜 로드밸런서를 만든다. 자기 서버에 세운 클러스터에서는 [MetalLB](https://metallb.io/)처럼 그 일을 맡을 것을 직접 깐다. 노트북에는 kind를 만든 이들이 내놓은 [cloud-provider-kind](https://github.com/kubernetes-sigs/cloud-provider-kind)가 있다. 클라우드인 척하면서 도커 컨테이너로 로드밸런서를 만들어 준다.

```bash
docker run -d --name cloud-provider-kind --network host \
  -v /var/run/docker.sock:/var/run/docker.sock \
  registry.k8s.io/cloud-provider-kind/cloud-controller-manager:v0.12.0 \
  --gateway-channel disabled --enable-default-ingress=false --enable-lb-port-mapping
kubectl wait --for=jsonpath='{.status.loadBalancer.ingress[0].ip}' service/farm-web --timeout=2m
kubectl get service farm-web
```

```text
…
service/farm-web condition met

NAME       TYPE           CLUSTER-IP     EXTERNAL-IP   PORT(S)        AGE
farm-web   LoadBalancer   10.96.110.25   172.18.0.7    80:30080/TCP   19s
```

주소가 나왔다. 컨테이너를 만들어야 하니 3장에서 조심하라고 한 도커 소켓을 넘겨주었다. 노트북에서 실습할 때만 이렇게 한다. 마지막 줄의 옵션 셋 가운데 앞의 둘은 36, 37장에서 다른 것으로 해 볼 기능을 꺼 두는 것이고, 마지막은 노트북에서도 열어 볼 수 있게 포트를 하나 내 달라는 것이다. 무엇이 생겼는지 도커에게 물어본다.

```bash
docker ps --format 'table {{.Names}}\t{{.Image}}\t{{.Ports}}'
docker exec guest wget -T 5 -qO- http://172.18.0.7/
```

```text
NAMES                  IMAGE                      PORTS
kindccm-291a9c5fe1ea   envoyproxy/envoy:v1.33.2   0.0.0.0:32770->80/tcp, …
cloud-provider-kind    …
guest                  alpine:3
…

…
<h1>새싹농장</h1>
```

`kindccm-…`이라는 컨테이너가 로드밸런서다. 이제 손님은 이상한 번호 없이 주소만으로 들어온다. 노트북의 브라우저에서 보려면 `PORTS`에 나온 번호로 `localhost:32770`을 연다. 번호는 만들 때마다 다르다.

![손님이 로드밸런서, 노드의 30080번, 서비스의 규칙을 차례로 지나 파드에 닿고 세 종류가 한 겹씩 넓어지는 모습](/images/study-kubernetes/33-three-doors-light.png)
![손님이 로드밸런서, 노드의 30080번, 서비스의 규칙을 차례로 지나 파드에 닿고 세 종류가 한 겹씩 넓어지는 모습](/images/study-kubernetes/33-three-doors-dark.png)

아래의 선 셋이 서비스의 종류다. 새 종류로 바꿀 때마다 앞의 것이 없어지지 않고 바깥쪽에 한 겹이 붙었다. 방금 출력에도 `CLUSTER-IP`와 `30080`이 그대로 남아 있다. 로드밸런서는 1절에서 연 노드의 문을 두드린다. 살아 있는지 물어보고 답이 없는 노드는 빼 주니, 노드 하나가 멈춰도 손님은 다른 노드로 들어온다.

간편한 만큼 값이 든다. 클라우드에서는 서비스 하나에 로드밸런서가 하나씩 생기고, 하나마다 [달마다 요금이 나간다](/study/kubernetes/52-managed-kubernetes). 앱이 열 개라고 열 개를 만들 수는 없다. 주소 하나로 여러 앱을 받는 방법은 [36장](/study/kubernetes/36-ingress)에서 이어진다.

## 3. 손님의 주소가 사라진다

문을 연 지 며칠 뒤, 로그인에 실패한 기록이 수백 건 쌓였다. 소라가 farm-web의 로그를 보니 모두 한 주소에서 왔다. 막으려고 찾아보니 그 주소의 주인은 새싹농장의 노드였다. 다른 손님들의 주소도 모두 노드의 것으로 찍혀 있었다.

그 모습을 다시 만들어 보자. `guest`의 주소를 먼저 보고, farm-web이 없는 컨트롤 플레인의 문을 두드린 다음 답한 파드의 로그를 본다.

```bash
docker exec guest hostname -i
docker exec guest wget -T 5 -qO- http://saessak-control-plane:30080/ping
kubectl logs -l app=farm-web --prefix --tail=1
```

```text
172.18.0.6

web ok

…
[pod/farm-web-8697f79dff-7ht6l/web] 172.18.0.4 - - [28/Dec/2026:12:38:42 +0000] "GET /ping HTTP/1.1" 200 7 "-" "Wget" "-"
```

손님은 `172.18.0.6`인데 nginx는 `172.18.0.4`가 왔다고 적었다. 컨트롤 플레인 노드의 주소다. 31장에서 파드끼리 바로 부를 때는 주소가 끝까지 그대로였는데, 여기서는 중간에 바뀌었다.

바꾼 것은 문을 열어 준 노드다. 요청을 받은 컨트롤 플레인에는 farm-web이 없으니 다른 노드의 파드로 넘겨야 한다. 이때 손님의 주소를 그대로 두면 파드는 답장을 손님에게 바로 보낸다. 손님이 보기에는 `172.18.0.4`에 말을 걸었는데 모르는 주소에서 답이 온 셈이라 버리고 만다. 답장도 자기를 거쳐 돌아오도록, 노드는 넘기기 전에 출발지를 자기 주소로 고쳐 적는다. 7장에서 컨테이너가 바깥으로 나갈 때 하던 NAT와 같은 일이다.

### 자기 노드의 파드에게만

다른 노드로 넘기지 않으면 고쳐 적을 까닭도 없다. 서비스에 그렇게 하라고 적는 칸이 **externalTrafficPolicy**다. `type` 아래에 한 줄을 더한다.

```yaml
spec:
  type: LoadBalancer
  externalTrafficPolicy: Local     # 받은 노드에 있는 파드에게만 보낸다
```

```bash
kubectl apply -f farm-web.yaml
docker exec guest wget -T 5 -O- http://saessak-control-plane:30080/ping
docker exec guest wget -T 5 -qO- http://saessak-worker2:30080/ping
kubectl logs -l app=farm-web --prefix --tail=1
```

```text
…
Connecting to saessak-control-plane:30080 (172.18.0.4:30080)
wget: download timed out

web ok

…
[pod/farm-web-8697f79dff-7ht6l/web] 172.18.0.6 - - [28/Dec/2026:12:38:51 +0000] "GET /ping HTTP/1.1" 200 7 "-" "Wget" "-"
```

파드가 있는 `saessak-worker2`로 들어가니 손님의 진짜 주소 `172.18.0.6`이 찍혔다. 그 대신 파드가 없는 컨트롤 플레인은 아무 답도 하지 않는다.

![Cluster에서는 컨트롤 플레인이 출발지를 바꿔 다른 노드로 넘기고, Local에서는 파드가 없는 노드가 버리는 모습](/images/study-kubernetes/33-client-address-light.png)
![Cluster에서는 컨트롤 플레인이 출발지를 바꿔 다른 노드로 넘기고, Local에서는 파드가 없는 노드가 버리는 모습](/images/study-kubernetes/33-client-address-dark.png)

왼쪽의 `Cluster`가 적지 않았을 때의 값이다. 어느 노드로 들어와도 답하는 대신 손님의 주소를 잃는다. 오른쪽의 `Local`은 주소를 지키는 대신 파드가 없는 노드로는 들어올 수 없다.

| 견줄 것 | `Cluster`(기본) | `Local` |
|---|---|---|
| 파드가 보는 손님 | 노드의 주소 | 손님의 주소 |
| 파드 없는 노드로 오면 | 다른 노드로 넘긴다 | 버린다 |
| 나뉘는 단위 | 파드마다 비슷하게 | 노드마다 비슷하게 |

마지막 줄은 파드가 고르게 퍼져 있지 않을 때 드러난다. 한 노드에 파드가 하나, 다른 노드에 셋 있다고 하자. 로드밸런서가 두 노드에 반씩 보내면 `Local`에서는 혼자 있는 파드가 전체의 절반을 떠안는다. 손님의 주소로 접속을 막거나 기록을 남겨야 할 때 `Local`을 고르고, 그때는 27장의 방법으로 파드를 노드마다 고르게 편다. 그럴 일이 없으면 기본값을 그대로 둔다.

::: warning 로드밸런서가 주소를 가리기도 한다
같은 요청을 로드밸런서의 주소 `172.18.0.7`로 보냈더니, `Local`인데도 로그에는 `172.18.0.7`이 찍혔다. 이 로드밸런서는 손님의 연결을 자기가 받고 노드로는 연결을 새로 맺는다. 노드가 보기에는 로드밸런서가 손님이다. 클라우드에도 이런 종류와 패킷을 그대로 넘기는 종류가 [둘 다 있다](https://kubernetes.io/docs/tutorials/services/source-ip/#cross-platform-support). 앞의 것은 원래 손님의 주소를 HTTP 머리말에 적어 보내는데, 그 머리말을 읽는 이야기는 36장으로 미룬다.
:::

### 로드밸런서에도 목록이 있다

파드가 없는 노드가 요청을 버린다면, 로드밸런서는 그 노드로 보내지 않아야 한다. 어느 노드에 파드가 있는지는 어떻게 알까. `Local`로 바꾸는 순간 쿠버네티스는 노드마다 물어볼 창구를 하나 더 연다. 그 번호는 서비스에 적혀 있다.

```bash
kubectl get service farm-web -o jsonpath='{.spec.healthCheckNodePort}'
docker exec guest wget -T 5 -O- http://saessak-control-plane:31063/healthz
docker exec guest wget -T 5 -qO- http://saessak-worker:31063/healthz
```

```text
31063

Connecting to saessak-control-plane:31063 (172.18.0.4:31063)
wget: server returned error: HTTP/1.1 503 Service Unavailable

{
	…
	"localEndpoints": 1,
	"serviceProxyHealthy": true
}
```

파드가 없는 노드는 503으로, 하나 있는 노드는 200으로 답한다. 로드밸런서는 이 창구를 되풀이해 두드려 보고 503인 노드를 자기 목록에서 뺀다.

여기서 18장에서 미뤄 둔 이야기가 나온다. 배포하다가 어떤 노드의 마지막 파드가 끝나면 그 노드는 503으로 답하기 시작한다. 하지만 로드밸런서가 알아채는 것은 다음번에 두드릴 때다. AWS에서 연결을 그대로 넘겨 주는 로드밸런서인 NLB는 [기본으로 30초마다](https://docs.aws.amazon.com/elasticloadbalancing/latest/network/target-group-health-checks.html) 묻고 두 번 이어 실패해야 뺀다. 길게는 1분 동안 파드가 사라진 노드로 손님을 계속 보낸다는 말이다. 컨트롤러가 다른 값을 정해 두기도 하니 자기 로드밸런서의 값을 확인해 둔다.

그 사이를 버티는 것은 끝나 가는 파드다. 준비된 파드가 없는 노드에서는, 끝나는 중이지만 아직 답할 수 있는 파드로 [요청을 넘겨준다](https://kubernetes.io/docs/reference/networking/virtual-ips/#traffic-to-terminating-endpoints). 32장에서 본 `serving` 칸이 이때 쓰인다. 그러니 `Local`을 쓰면 `preStop`의 5초로는 모자란다. 로드밸런서가 알아채는 시간보다 길게 늘리고, 유예 시간인 `terminationGracePeriodSeconds`도 그만큼 함께 늘린다.

로드밸런서가 노드의 문을 거치지 않을 때도 있다. 31장의 EKS처럼 파드가 클라우드 네트워크의 주소를 그대로 가지면, 로드밸런서의 목록에 노드 대신 파드를 바로 올릴 수 있다. 목록이 늦게 바뀌는 것은 똑같아서 `preStop`도 똑같이 길게 둔다. 그 틈에서 생긴 오류를 세어 가며 줄인 기록이 [쿠버네티스 무중단 RollingUpdate](/posts/infra/2025-09-22-rollingupdate)에 있다.

노드로 보내는 `Cluster`에서는 이런 걱정이 덜하다. 어느 노드로 와도 살아 있는 파드로 넘기므로, 파드가 옮겨 다녀도 목록을 고칠 일이 없다.

## 4. 바깥의 서버를 이름으로 부르기

이제 방향을 돌려, 안에서 밖을 부르는 경우를 보자. 1부의 옛 서버에는 아직 옮기지 못한 정산 프로그램이 남아 있다. 앱의 설정에 그 서버의 주소를 적으면 당장은 된다. 나중에 정산까지 클러스터로 옮기는 날, 그 주소를 적은 앱을 모두 찾아 고쳐야 한다. 처음부터 `billing`이라는 이름으로 부르게 해 두면 그때 이름이 가리키는 곳만 바꾸면 된다.

farm-api 1.0을 클러스터 밖에 띄워 옛 서버인 셈 치고, 주소를 확인한다.

```bash
docker run -d --name old-server --network kind farm-api:1.0
docker inspect -f '{{.NetworkSettings.Networks.kind.IPAddress}}' old-server
```

```text
…
172.18.0.8
```

32장에서 서비스는 셀렉터로 파드를 찾고, 찾은 결과가 엔드포인트슬라이스에 적힌다고 했다. 셀렉터를 빼면 아무도 찾지 않으니 목록도 생기지 않는다. 그 목록을 손으로 적는다.

```yaml
# billing.yaml
apiVersion: v1
kind: Service
metadata:
  name: billing
spec:                                      # 셀렉터가 없다
  ports:
    - port: 80
      targetPort: 8080
---
apiVersion: discovery.k8s.io/v1
kind: EndpointSlice
metadata:
  name: billing-1
  labels:
    kubernetes.io/service-name: billing    # 어느 서비스의 목록인가
addressType: IPv4
ports:
  - port: 8080
endpoints:
  - addresses: ["172.18.0.8"]              # 옛 서버의 주소
```

```bash
kubectl apply -f billing.yaml
kubectl exec deployment/farm-web -- wget -T 5 -qO- http://billing
```

```text
service/billing created
endpointslice.discovery.k8s.io/billing-1 created

{…, "version": "1.0", "pod": "60ebd0cf9bd2"}
```

판이 1.0이고 `pod` 칸에 컨테이너의 번호가 나왔다. 클러스터 밖의 `old-server`가 답한 것이다. 부르는 쪽은 `http://farm-api`를 부를 때와 다를 것이 없고, 80번을 8080번으로 바꿔 주는 것까지 똑같다. 손으로 적은 목록이라 아무도 대신 고쳐 주지 않는다는 점만 기억한다. 옛 서버가 멈춰도 목록에는 그대로 남는다.

### 주소 대신 이름이 있으면

클라우드의 관리형 데이터베이스를 쓰면 주소 대신 이름을 받는다. 뒤의 주소는 클라우드가 마음대로 바꾸니 적어 두면 안 된다. 이럴 때는 이름에 이름을 이어 준다.

```yaml
# records-db.yaml
apiVersion: v1
kind: Service
metadata:
  name: records-db
spec:
  type: ExternalName
  externalName: db.saessak.example         # 이 이름으로 가라
```

```bash
kubectl apply -f records-db.yaml
kubectl get service records-db
kubectl exec deployment/farm-web -- nslookup records-db.farm.svc.cluster.local
```

```text
…
NAME         TYPE           CLUSTER-IP   EXTERNAL-IP          PORT(S)   AGE
records-db   ExternalName   <none>       db.saessak.example   <none>    3s

…
records-db.farm.svc.cluster.local	canonical name = db.saessak.example
```

`db.saessak.example`은 연습용 이름이라 주소까지는 나오지 않지만, 하는 일은 다 보인다. **ExternalName**은 `records-db`가 무엇이냐고 물으면 `db.saessak.example`의 다른 이름이라고 답하고 끝낸다. 대표 주소도, 뒤의 목록도 없다.

![셀렉터 없는 서비스는 80번을 8080번으로 바꿔 옛 서버로 넘기고, ExternalName은 DNS가 다른 이름만 알려 주는 모습](/images/study-kubernetes/33-outside-names-light.png)
![셀렉터 없는 서비스는 80번을 8080번으로 바꿔 옛 서버로 넘기고, ExternalName은 DNS가 다른 이름만 알려 주는 모습](/images/study-kubernetes/33-outside-names-dark.png)

위쪽은 연결이 서비스를 지나가고, 아래쪽은 이름만 물어본 다음 직접 찾아간다. 그래서 아래쪽은 포트를 바꿔 주지 못한다. 옛 서버를 ExternalName으로 가리켜 놓고 80번으로 불러 보니 거절당했고, 8080번으로 불러야 답이 왔다.

HTTP와 HTTPS에서는 [탈이 하나 더 난다](https://kubernetes.io/docs/concepts/services-networking/service/#externalname). 앱은 `https://records-db`를 불렀으니 상대가 `records-db`라는 이름의 인증서를 보여 주기를 기다린다. 상대가 가진 것은 `db.saessak.example`의 인증서라 확인에 실패한다. 이름으로 사이트를 가르는 웹 서버라면 모르는 이름이 왔다며 엉뚱한 화면을 주기도 한다. ExternalName은 데이터베이스처럼 이름을 따지지 않는 연결에 쓰고, 웹 API라면 그쪽의 진짜 이름을 설정에 적는 편이 낫다.

## 5. 잠깐 열어 보기, 그리고 고르기

끝으로 이제까지 써 온 `port-forward`가 어디에 드는지 보자. 다른 길을 다 만든 지금도 쓸모가 있다.

```bash
kubectl port-forward service/farm-web 8080:80
```

새 창에서 `curl localhost:8080/ping`을 치고 farm-web의 로그를 보면, 손님의 주소가 이번에는 `127.0.0.1`이다.

```text
[pod/farm-web-8697f79dff-24qr4/web] 127.0.0.1 - - [28/Dec/2026:12:39:02 +0000] "GET /ping HTTP/1.1" 200 7 "-" "curl/8.24.0" "-"
```

앞의 길들과 지나는 곳이 전혀 다르기 때문이다. 요청은 kubectl에서 API 서버로, 거기서 파드가 있는 노드의 kubelet으로 건너가 파드 안에서 나온다. 노드의 문도 서비스의 규칙도 지나지 않으니 클러스터에 아무것도 열 필요가 없다. farm-db처럼 밖에 열면 안 되는 것을 잠깐 들여다볼 때 알맞다. 그 대신 파드 하나에만 이어지고, 그 파드가 사라지면 길도 끊긴다. API 서버에 접속할 권한이 있는 사람만 쓸 수 있으니 손님에게 줄 길은 아니다.

이제 소라는 상황에 따라 길을 고를 수 있다.

| 길 | 부르는 이 | 알맞은 때 |
|---|---|---|
| `ClusterIP` | 클러스터 안의 파드 | 앱끼리 부를 때 |
| `NodePort` | 노드의 주소를 아는 장비 | 앞에 로드밸런서를 직접 둘 때 |
| `LoadBalancer` | 바깥의 손님 | 앱 하나를 통째로 열 때 |
| 인그레스, 게이트웨이 API | 바깥의 손님 | 웹 앱 여럿을 주소 하나로 열 때 |
| `port-forward` | 권한이 있는 사람 | 잠깐 들여다볼 때 |

첫 줄이 기본이고, 밖에서 부를 일이 없는 앱은 거기서 멈춘다. farm-api와 farm-db가 그렇다. 문을 열어야 하는 것은 farm-web 하나인데, 웹 앱이니 넷째 줄이 맞다. 그 길을 내는 36장까지 farm-web은 다시 닫아 둔다.

### 치우는 순서

`farm-web.yaml`에서 `type`, `externalTrafficPolicy`, `nodePort` 세 줄을 지워 넣고, 로드밸런서가 사라진 것을 본 다음 cloud-provider-kind를 끈다.

```bash
kubectl apply -f farm-web.yaml
docker ps --format '{{.Names}}'          # kindccm-…이 없어졌는지 본다
docker rm -f cloud-provider-kind guest old-server
kubectl delete -f billing.yaml -f records-db.yaml
```

순서를 바꾸면 탈이 난다. 로드밸런서를 만든 서비스에는 `service.kubernetes.io/load-balancer-cleanup`이라는 finalizer가 붙는다. 14장에서 본 대로 맡은 프로그램이 떼어 주어야 지워지는 표시다. cloud-provider-kind를 먼저 끄고 서비스를 지우면, 떼어 줄 이가 없어 서비스도 네임스페이스도 `Terminating`에 멈춘다. 그럴 때는 다시 켜 주면 밀린 일을 마치고 풀린다.

::: tip 핵심 정리
- `ClusterIP`, `NodePort`, `LoadBalancer`는 한 겹씩 넓어진다. `NodePort`는 모든 노드에 30000~32767번 가운데 같은 번호의 문을 연다.
- `type: LoadBalancer`는 신청서다. 만들어 줄 컨트롤러가 없으면 `<pending>`에 머물고 이벤트도 남지 않는다.
- 기본값 `Cluster`에서는 노드가 출발지를 자기 주소로 바꾼다. `Local`이면 손님의 주소가 남지만 파드가 없는 노드로 온 요청은 버린다.
- 로드밸런서의 목록은 늦게 바뀐다. `Local`을 쓰거나 로드밸런서가 파드로 바로 보내면 `preStop`을 상태 확인에 걸리는 시간보다 길게 둔다.
- 바깥의 서버는 주소가 있으면 셀렉터 없는 서비스와 엔드포인트슬라이스로, 이름이 있으면 ExternalName으로 잇는다. ExternalName은 포트를 바꾸지 못하고 HTTPS에서 이름이 어긋난다.
:::

## 문제로 확인하기

::: quiz 확인
사무실 서버에 직접 세운 클러스터에서 앱을 열었는데 30분째 이런 모습이다. 다른 서비스는 모두 잘 되고, `kubectl describe`에도 이벤트가 없다. 무엇을 해야 하는가?

```text
NAME       TYPE           CLUSTER-IP      EXTERNAL-IP   PORT(S)        AGE
calendar   LoadBalancer   10.96.201.14    <pending>     80:31840/TCP   30m
```

1. MetalLB처럼 로드밸런서를 만들어 줄 것을 클러스터에 깐다
2. 서비스의 셀렉터가 파드의 라벨과 같은지 확인한다
3. 서비스를 지우고 다시 만든다
4. `nodePort`를 80으로 고친다

답: 1

신청서를 받아 줄 프로그램이 없는 것이다. 자기 서버에 세운 클러스터에는 그런 것이 저절로 들어 있지 않다. 그때까지는 이미 열려 있는 노드의 31840번으로 들어올 수 있다.

셀렉터가 틀렸다면 주소는 나오고 접속만 거절된다. 다시 만들어도 받아 줄 이가 없는 것은 그대로이고, `nodePort`에는 30000~32767번만 적을 수 있다.
:::

::: quiz 확인
노드가 다섯 대인 클러스터에 `calendar` 파드가 셋 있다. 한 노드에 둘, 다른 한 노드에 하나다. 서비스는 `type: NodePort`이고 `externalTrafficPolicy: Local`이다. 밖에서 다섯 노드의 노드 포트를 한 번씩 두드리면 몇 대가 답하는가?

답: 2 | 2대 | 두 대 | 둘

`Local`에서는 받은 노드에 있는 파드에게만 보낸다. 파드가 있는 노드가 둘이니 두 대만 답하고, 나머지 세 대로 보낸 요청은 버려져 시간 초과가 난다.

셋이라고 답했다면 파드의 수를 센 것이다. 이 값이 가르는 것은 노드다. 적지 않았을 때의 값인 `Cluster`라면 다섯 대가 모두 답한다.
:::

::: quiz 확인
개발자가 날씨 회사의 API를 클러스터 안의 이름으로 부르려고 다음 서비스를 만들었다. 앱에서 `https://weather`를 부르니 인증서 오류가 난다. 가장 알맞은 해결책은 무엇인가?

```yaml
apiVersion: v1
kind: Service
metadata:
  name: weather
spec:
  type: ExternalName
  externalName: api.weather.example
```

1. `ports`에 443을 적어 포트를 알려 준다
2. 서비스를 `type: LoadBalancer`로 바꾼다
3. `externalTrafficPolicy: Local`을 적는다
4. 앱의 설정에 `https://api.weather.example`을 그대로 적는다

답: 4

ExternalName은 DNS에서 다른 이름을 알려 줄 뿐이라, 앱은 여전히 `weather`라는 이름의 인증서를 기다린다. 상대가 보여 주는 것은 `api.weather.example`의 인증서이므로 확인에 실패한다. 부르는 이름을 진짜 이름으로 맞추면 된다.

연결은 이미 되었고 이름만 어긋났으니 포트를 적어도 달라지지 않는다. 2번과 3번은 밖에서 들어오는 길의 설정이라 안에서 나가는 요청과 상관이 없다.
:::

## 다음 챕터

[kube-proxy: 가짜 주소의 비밀](/study/kubernetes/34-kube-proxy)에서는 32장부터 미뤄 온 물음을 푼다. 아무도 갖고 있지 않은 서비스의 주소로 보낸 패킷이 어떻게 파드에 닿는지, 노드의 규칙을 한 줄씩 따라가 본다.
