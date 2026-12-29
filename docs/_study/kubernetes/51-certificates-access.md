---
title: "인증서와 접속 권한"
description: "아무도 건드리지 않은 클러스터가 한 해 만에 접속을 거절하는 까닭을 인증서의 만료에서 찾는다. 갱신이 저절로 되는 것과 안 되는 것을 가르고, 사람의 신분증을 만들고 거두는 법을 정한다."
date: 2026-12-24
tags: [쿠버네티스, 인증서, kubeadm, kubeconfig, OIDC]
prev: /study/kubernetes/50-etcd-backup
next: /study/kubernetes/52-managed-kubernetes
---

# 인증서와 접속 권한

## 면접 질문

::: details Q1. (기본) kubeadm으로 세운 클러스터가 한 해 만에 갑자기 접속되지 않는다. 무엇을 의심하고 어떻게 고치는가?
컨트롤 플레인의 인증서가 만료된 것을 의심한다. kubeadm이 만드는 인증서는 1년짜리이고, 판을 올리면 함께 새로 만들어지지만 한 해 넘게 손대지 않으면 한꺼번에 끝난다. `kubeadm certs check-expiration`으로 확인하고, `kubeadm certs renew all`로 새로 만든 다음 컨트롤 플레인의 정적 파드 넷을 다시 띄운다. 관리자의 kubeconfig에도 인증서가 들어 있으니 새 파일로 다시 복사한다. 이미 떠 있던 앱은 그동안에도 돈다.
:::

::: details Q2. (기본) 쿠버네티스에서 인증서로 들어온 사용자의 이름과 그룹은 어디서 오는가?
인증서에 적힌 글자에서 온다. `CN`이 이름이고 `O`가 그룹이다. API 서버는 클러스터의 CA가 서명한 것인지와 기한만 확인하고, 적힌 글자를 그대로 믿는다. 사용자 명단은 따로 없다. 그래서 CA의 개인 키를 가진 사람은 어떤 이름의 신분증이든 만들 수 있고, 이 열쇠를 지키는 일이 클러스터를 지키는 일이 된다.
:::

::: details Q3. (기본) `admin.conf`와 `super-admin.conf`는 무엇이 다른가?
`admin.conf`의 그룹은 `kubeadm:cluster-admins`이고, 이 그룹에 `cluster-admin`을 주는 클러스터롤바인딩이 있어서 힘을 갖는다. 그 바인딩을 지우면 힘도 사라진다. `super-admin.conf`의 그룹은 `system:masters`로, 인가를 아예 거치지 않는다. RBAC으로는 거둘 수 없다. 권한 설정이 망가졌을 때 쓰는 비상용이므로 노드에서 꺼내 따로 잠가 두고, 둘 다 사람들에게 나눠 주지 않는다.
:::

::: details Q4. (심화) 인증서로 클러스터에 들어오던 개발자가 회사를 떠났다. 접속을 끊으려면 무엇을 해야 하는가?
그 인증서 하나만 못 쓰게 하는 방법은 없다. 쿠버네티스는 인증서 폐기를 지원하지 않는다. 권한을 이름에 묶어 두었다면 바인딩을 지워 할 수 있는 일을 없앤다. 그룹에 묶어 두었다면 그 사람만 뺄 수 없다. 만료를 기다리거나, 남은 사람들을 새 그룹으로 옮기고 옛 그룹의 바인딩을 지우거나, CA를 바꿔 모두의 인증서를 다시 만들어야 한다. 그래서 사람에게는 인증서 대신 회사의 로그인 서버가 내주는 몇 분짜리 토큰을 쓰게 한다. 계정을 끄면 새 토큰이 나오지 않는다.
:::

::: details Q5. (심화) etcd의 CA를 클러스터의 CA와 따로 두는 까닭은 무엇인가?
etcd는 자기 CA가 서명한 인증서를 가진 쪽이면 누구에게나 모든 자료를 내주기 때문이다. 쿠버네티스처럼 이름을 보고 권한을 가르지 않는다. 클러스터의 CA는 개발자나 kubelet의 인증서에도 서명하므로, 둘이 같다면 파드 목록만 볼 수 있어야 할 사람이 etcd에 바로 들어가 시크릿을 읽을 수 있다.
:::

::: info 학습 목표
- 컨트롤 플레인의 인증서가 저마다 누가 누구에게 내미는 것인지 설명할 수 있다.
- 접속 오류를 보고 서버의 인증서가 끝난 것인지 내 kubeconfig의 인증서가 끝난 것인지 구분할 수 있다.
- 저절로 갱신되는 것과 사람이 갱신해야 하는 것을 가르고, 만료 전에 할 일을 정할 수 있다.
- 요청서를 승인해 한 사람의 신분증을 만들 수 있다.
- 나눠 준 인증서를 거둘 수 없는 까닭을 설명하고, 대신 쓸 방법을 고를 수 있다.
:::

::: tip 시작하기 전에
[43장](/study/kubernetes/43-auth-rbac)의 롤과 롤바인딩 `farm-developers`를 쓴다. 신분증이 있으면 무엇을 할 수 있는지는 43장이, 신분증이 어떻게 생기고 언제 끝나는지는 이 장이 맡는다. 노드 안을 들여다보는 명령과 4절의 요청서는 연습용 클러스터에서 따라 할 수 있다. 만료와 갱신, 로그인 서버, 5절의 실험은 따로 띄운 같은 판의 API 서버에서 얻은 출력이다. 정적 파드를 다시 띄우는 명령은 돌려 보지 않고 공식 문서를 따랐다.
:::

48장에서 새로 세운 클러스터는 이제 운영을 맡고 있다. 새싹농장에는 그와 따로, 새로 가입할 농장에 앱을 보여 줄 때만 쓰는 시연용 클러스터가 하나 더 있다. 개발자가 한 해 전에 kubeadm으로 세웠고, 잘 돌아서 판을 올리지도 않고 두었다. 월요일 밤, 조금 전까지 잘 되던 시연용 클러스터가 갑자기 이런 답을 했다.

```text
Unable to connect to the server: tls: failed to verify certificate: x509: certificate has expired or is not yet valid: current time 2026-12-28T13:16:56Z is after 2026-12-28T13:16:48Z
```

그 사이에 바꾼 것은 아무것도 없다. 서버는 켜져 있고, 시연용 앱의 주소로 들어가 보면 화면도 나온다. 고장 낸 사람이 없는데 고장이 났다. 메시지에는 인증서가 8초 전에 끝났다고 적혀 있는데, 소라는 이 클러스터에 인증서를 넣은 기억이 없다.

## 1. 클러스터 안의 인증서들

인증서를 만든 것은 kubeadm이다. [48장](/study/kubernetes/48-kubeadm)에서 `kubeadm init`이 하는 일 가운데 하나로 지나갔다. 50장에서 따로 챙기라고 한 `pki` 폴더가 그것이다. 무엇이 들어 있는지 연습용 클러스터의 노드에서 본다. kind도 속에서 kubeadm을 쓰므로 모양이 같다.

```bash
docker exec saessak-control-plane ls /etc/kubernetes /etc/kubernetes/pki /etc/kubernetes/pki/etcd
```

```text
/etc/kubernetes:
admin.conf
controller-manager.conf
kubelet.conf
manifests
pki
scheduler.conf
super-admin.conf

/etc/kubernetes/pki:
apiserver-etcd-client.crt
apiserver-kubelet-client.crt
apiserver.crt
ca.crt
ca.key
etcd
front-proxy-ca.crt
front-proxy-client.crt
sa.key
…

/etc/kubernetes/pki/etcd:
ca.crt
healthcheck-client.crt
peer.crt
server.crt
…
```

`.crt`가 인증서이고 짝이 되는 개인 키 `.key`는 거의 다 덜어 냈다. 많아 보이지만 하는 일은 하나다. [36장](/study/kubernetes/36-ingress)에서는 웹 서버가 인증서를 내밀고 브라우저가 그것을 확인했다. 클러스터의 부품끼리는 양쪽이 모두 내민다. 거는 쪽은 상대가 진짜 API 서버인지 확인하고, 받는 쪽은 누가 걸어 왔는지 확인한다.

파일 이름에 그 방향이 적혀 있다. `apiserver.crt`는 API 서버가 손님을 맞을 때 내미는 것이고, `apiserver-etcd-client.crt`는 API 서버가 거꾸로 손님이 되어 etcd에 걸 때 내미는 것이다. 이름이 `.conf`로 끝나는 다섯은 부품과 관리자가 쓰는 kubeconfig이고, 저마다 내밀 인증서를 품고 있다. kubelet의 것만 인증서를 따로 두고 그 자리를 가리킨다.

![kubectl과 컨트롤러 매니저와 kubelet이 API 서버에 걸고, API 서버가 etcd와 kubelet에 걸 때 내미는 인증서](/images/study-kubernetes/51-who-shows-whom-light.png)
![kubectl과 컨트롤러 매니저와 kubelet이 API 서버에 걸고, API 서버가 etcd와 kubelet에 걸 때 내미는 인증서](/images/study-kubernetes/51-who-shows-whom-dark.png)

화살표는 거는 방향이고, 곁에 적은 것이 거는 쪽이 내미는 인증서다. 상자 속의 `apiserver.crt`와 `etcd/server.crt`는 받는 쪽이 내미는 것이다. kubelet과 API 서버 사이에 화살표가 둘인 것은 로그를 보거나 `exec`를 할 때 API 서버가 kubelet에게 거는 길이 따로 있어서다([13장](/study/kubernetes/13-cluster-components)).

### 믿는 뿌리는 셋

인증서는 서명한 쪽을 믿을 때만 뜻이 있다. 이 클러스터에는 서명하는 기관, 곧 CA가 셋 있다. 파일마다 누가 서명했는지 꺼내 보면 갈린다.

```bash
docker exec saessak-control-plane sh -c 'cd /etc/kubernetes/pki
for f in apiserver.crt apiserver-kubelet-client.crt apiserver-etcd-client.crt front-proxy-client.crt; do
  echo "$f  $(openssl x509 -in $f -noout -issuer)"
done'
```

```text
apiserver.crt  issuer=CN=kubernetes
apiserver-kubelet-client.crt  issuer=CN=kubernetes
apiserver-etcd-client.crt  issuer=CN=etcd-ca
front-proxy-client.crt  issuer=CN=front-proxy-ca
```

`kubernetes`가 클러스터의 CA다. API 서버는 이 CA가 서명한 인증서를 내미는 손님을 받아들이고, 거기에 적힌 `CN`을 이름으로, `O`를 그룹으로 읽는다. 43장에서 본 대로다. `front-proxy-ca`는 API 서버가 스스로 답하지 못하는 요청을 [다른 서버에 넘길 때](https://kubernetes.io/docs/tasks/extend-kubernetes/configure-aggregation-layer/) 쓴다. [25장](/study/kubernetes/25-requests-limits)의 `kubectl top`이 그런 요청이다. API 서버는 사용량을 모르므로 metrics-server에 넘기면서, 자기가 넘기는 것이라는 표시로 이 CA가 서명한 인증서를 내민다.

셋 어디에도 들지 않는 것도 하나 있다. kubelet이 손님을 맞을 때 내미는 인증서는 [스스로 서명한 것](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/#kubelet-serving-certs)이다. 믿을 CA가 없으니 25장에서는 metrics-server에게 이 확인을 건너뛰게 했다.

etcd만 CA를 따로 둔 데에는 까닭이 있다. etcd에는 롤도 롤바인딩도 없다. 자기 CA가 서명한 인증서를 내밀면 누구든 모든 자료를 읽는다. 시험해 보니 상태 확인용으로 만든 `healthcheck-client.crt`로도 네임스페이스부터 시크릿까지 다 읽혔고, 43장의 개발자에게 줄 인증서로는 접속조차 되지 않았다. CA가 하나였다면 파드 목록만 볼 수 있어야 할 사람이 etcd에 바로 들어가 [47장](/study/kubernetes/47-supply-chain-secrets)에서 본 비밀번호를 읽었을 것이다.

47장과 50장에서 `etcdctl`에 `etcd/server.crt`를 준 것도 그래서 통했다. 본래 etcd가 손님을 맞을 때 내미는 것이지만 etcd의 CA가 서명했고, kubeadm이 손님 노릇에도 쓸 수 있게 만들어 둔다.

어느 쪽이든 서명만 맞으면 통한다. 그러니 이 폴더에서 가장 귀한 것은 인증서가 아니라 서명하는 열쇠다. 클러스터 CA의 개인 키인 `ca.key`를 가진 사람은 어떤 이름과 그룹이든 적어 신분증을 찍어 낼 수 있다. `sa.key`는 [44장](/study/kubernetes/44-service-accounts)의 서비스 어카운트 토큰에 서명하는 열쇠라서, 어느 파드의 신분이든 만들 수 있다. [50장](/study/kubernetes/50-etcd-backup)의 백업에 이 폴더를 함께 넣되, 아무나 볼 수 있는 곳에는 두지 않는다.

## 2. 어느 날 갑자기 접속이 안 된다

인증서마다 끝나는 날이 있다. 언제인지는 kubeadm이 한눈에 보여 준다. 오른쪽의 열 하나는 덜어 냈다.

```bash
docker exec saessak-control-plane kubeadm certs check-expiration
```

```text
…
CERTIFICATE                EXPIRES                  RESIDUAL TIME   CERTIFICATE AUTHORITY
admin.conf                 Dec 24, 2027 01:26 UTC   360d            ca
apiserver                  Dec 24, 2027 01:26 UTC   360d            ca
apiserver-etcd-client      Dec 24, 2027 01:26 UTC   360d            etcd-ca
apiserver-kubelet-client   Dec 24, 2027 01:26 UTC   360d            ca
controller-manager.conf    Dec 24, 2027 01:26 UTC   360d            ca
…

CERTIFICATE AUTHORITY   EXPIRES                  RESIDUAL TIME
ca                      Dec 21, 2036 01:26 UTC   9y
etcd-ca                 Dec 21, 2036 01:26 UTC   9y
front-proxy-ca          Dec 21, 2036 01:26 UTC   9y
```

클러스터를 만든 날 한꺼번에 찍었으니 끝나는 날도 모두 같다. CA는 10년이지만 나머지는 [1년](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/)이다. 시연용 클러스터에서는 한 해 전 같은 시각에 만든 인증서들이 한꺼번에 끝난 것이다. 짧은 인증서로 같은 일을 일으켜 보면 표가 이렇게 바뀐다.

```text
CERTIFICATE                EXPIRES                  RESIDUAL TIME   CERTIFICATE AUTHORITY
admin.conf                 Dec 28, 2026 13:16 UTC   <invalid>       ca
apiserver                  Dec 28, 2026 13:16 UTC   <invalid>       ca
…
```

API 서버의 인증서가 끝나면 아무도 API 서버를 믿지 않는다. kubectl만이 아니라 컨트롤러 매니저도, 노드의 kubelet도 마찬가지다. 그래도 시연용 앱의 화면은 나왔다. 이미 뜬 컨테이너는 API 서버에 묻지 않고 돌기 때문이다. 다만 그동안 파드가 죽으면 새로 만들어 줄 쪽이 없다. 앱이 멀쩡하다고 미뤄 둘 일이 아니다.

### 누구의 인증서가 끝났나

인증서 때문에 막힐 때 kubectl이 내는 말은 둘이고, 가리키는 쪽이 서로 반대다.

```text
Unable to connect to the server: tls: failed to verify certificate: x509: certificate has expired …

error: You must be logged in to the server (the server has asked for the client to provide credentials)
```

첫째는 kubectl이 서버를 거절한 것이다. 서버가 내민 인증서가 끝났으니 컨트롤 플레인에서 고쳐야 한다. 둘째는 서버가 나를 거절한 것이다. 43장에서 본 401이고, 끝난 것은 내 kubeconfig에 든 인증서다. 서버를 고친 다음에도 내 파일이 옛것이면 둘째 메시지로 바뀐다. 내 것의 기한은 43장처럼 꺼내 본다.

```bash
kubectl config view --raw --minify -o jsonpath='{.users[0].user.client-certificate-data}' \
  | base64 -d | openssl x509 -noout -enddate
```

```text
notAfter=Dec 24 01:26:55 2027 GMT
```

첫째 메시지의 `not yet valid`는 아직 시작되지 않은 인증서라는 뜻이다. 인증서는 멀쩡한데 컴퓨터의 시계가 틀려도 같은 말이 나온다. 만료일이 넉넉한데도 이 오류가 뜨면 노드와 노트북의 시각부터 맞춰 본다.

## 3. 갱신: 저절로 되는 것과 안 되는 것

앱을 돌리는 운영 클러스터는 이런 일을 겪지 않을 것이다. 소라가 [49장](/study/kubernetes/49-upgrade-drain)대로 판을 올리고 있기 때문이다. `kubeadm upgrade`는 컨트롤 플레인의 인증서를 [함께 새로 만든다](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/#automatic-certificate-renewal). 올리는 사이가 한 해를 넘지 않으면 만료를 만날 일이 없고, 손대지 않은 클러스터만 어느 날 멈춘다.

위의 표에 없던 것이 하나 있다. 노드마다 있는 kubelet의 인증서다. 이것은 kubelet이 스스로 바꾼다.

```bash
docker exec saessak-worker ls -l /var/lib/kubelet/pki
docker exec saessak-worker grep rotate /var/lib/kubelet/config.yaml
```

```text
…
-rw------- 1 root root 1122 Dec 24 01:27 kubelet-client-2026-12-24-01-27-14.pem
lrwxrwxrwx 1 root root   59 Dec 24 01:27 kubelet-client-current.pem -> /var/lib/kubelet/pki/kubelet-client-2026-12-24-01-27-14.pem
…

rotateCertificates: true
```

기한이 가까워지면 kubelet은 API 서버에 [새 인증서를 달라고 하고](https://kubernetes.io/docs/tasks/tls/certificate-rotation/), 받으면 `current`라는 링크를 새 파일로 옮긴다. 노드가 백 대여도 사람이 할 일이 없다. 다만 노드를 오래 꺼 두어 기한을 넘기면 새것을 달라고 할 신분마저 없어진다. 그때는 [손으로 되살려야 한다](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/troubleshooting-kubeadm/#kubelet-client-cert).

| 무엇 | 누가 바꾸나 |
|---|---|
| kubelet이 API 서버에 내미는 것 | kubelet이 스스로 |
| 컨트롤 플레인의 인증서와 `admin.conf` | 판을 올릴 때 kubeadm이, 아니면 사람이 |
| 내 컴퓨터에 복사해 둔 kubeconfig | 사람이 |
| CA | 사람이. kubeadm은 바꿔 주지 않는다 |

### 손으로 갱신하기

시연용 클러스터는 사람이 바꿀 차례다. 컨트롤 플레인 노드에서 한 줄을 친다. API 서버에 접속하지 못해도 된다. 노드에 있는 CA의 열쇠로 바로 찍어 내기 때문이다.

```bash
sudo kubeadm certs renew all
```

```text
certificate embedded in the kubeconfig file for the admin to use and for kubeadm itself renewed
certificate for serving the Kubernetes API renewed
certificate the apiserver uses to access etcd renewed
…
certificate embedded in the kubeconfig file for the super-admin renewed

Done renewing certificates. You must restart the kube-apiserver, kube-controller-manager, kube-scheduler and etcd, so that they can use the new certificates.
```

끝줄을 지나치기 쉽다. 바뀐 것은 디스크의 파일이고, 떠 있는 부품들은 켜질 때 읽은 옛 인증서를 쥐고 있을 수 있다. 넷을 다시 띄워야 갱신이 끝난다. 넷은 13장에서 본 정적 파드라 `kubectl delete pod`로는 다시 뜨지 않는다. 매니페스트 파일을 폴더에서 뺐다가 도로 넣는다.

```bash
sudo mkdir /tmp/manifests
sudo sh -c 'mv /etc/kubernetes/manifests/*.yaml /tmp/manifests/'
sleep 20
sudo sh -c 'mv /tmp/manifests/*.yaml /etc/kubernetes/manifests/'
```

kubelet은 이 폴더를 [20초마다](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/#manual-certificate-renewal) 훑는다. 파일이 없어진 것을 보면 파드를 내리고, 다시 나타나면 띄운다. `sudo crictl ps`에서 넷이 사라진 것을 보고 도로 넣으면 더 확실하다. 컨트롤 플레인이 셋이면 셋 모두에서 해야 하고, 한 대씩 하면 나머지 둘이 요청을 받아 준다.

남은 것은 내 파일이다. `admin.conf`가 새로 만들어졌으므로 노트북에 복사해 둔 것은 옛것이다. 그대로 두면 2절의 둘째 메시지를 만난다. 새 파일을 다시 가져오면 끝난다.

이번에는 막히고 나서야 알았지만 다음에는 미리 알고 싶다. 소라는 운영과 시연용 두 클러스터의 만료일을 달력에 적고, 그보다 석 달 앞에 판을 올리는 날을 잡았다. 인증서를 챙기는 가장 쉬운 방법은 판을 제때 올리는 것이다.

::: warning CA가 끝나는 날
CA의 10년은 길어 보이지만 언젠가 온다. 새나가서 바꿔야 할 수도 있다. CA를 바꾸면 거기서 나온 인증서를 모두 다시 만들어야 하고, 바꾸는 동안에는 옛 CA와 새 CA를 함께 믿게 두었다가 옛것을 뺀다. 부품을 차례로 여러 번 다시 띄우는 [긴 작업](https://kubernetes.io/docs/tasks/tls/manual-rotation-of-ca-certificates/)이라, 클러스터를 새로 세우고 앱을 옮기는 쪽이 빠를 때도 많다.
:::

## 4. 사람에게 신분증 주기

43장에서 개발자의 권한을 정했다. `farm-developers` 그룹에 롤을 묶고, `--as=dev --as-group=farm-developers`로 흉내만 내 보았다. 이제 진짜 신분증을 만든다. `CN`이 `dev`, `O`가 `farm-developers`이고 클러스터의 CA가 서명한 인증서면 된다.

만드는 순서에서 지킬 것이 하나 있다. 개인 키는 쓸 사람의 컴퓨터에서 만들고 거기서 나오지 않게 한다. 개발자는 개인 키와 함께 **인증서 요청서**(CSR, certificate signing request)를 만들어 요청서만 소라에게 보낸다. 이 열쇠의 주인을 이렇게 적어 서명해 달라는 신청서다.

```bash
openssl genrsa -out dev.key 3072
openssl req -new -key dev.key -subj "/O=farm-developers/CN=dev" -out dev.csr
```

받은 소라는 이것을 클러스터에 오브젝트로 올린다. 48장에서 새 노드가 제 인증서를 신청한 것과 같은 길이다. 노드의 것은 컨트롤러 매니저가 저절로 승인했지만 사람의 것은 사람이 승인한다. CA의 열쇠를 노드에서 꺼내 직접 서명하는 길도 있지만, 그러면 누가 누구에게 내주었는지 남는 것이 없다.

```bash
cat <<EOF | kubectl apply -f -
apiVersion: certificates.k8s.io/v1
kind: CertificateSigningRequest
metadata:
  name: dev
spec:
  request: $(base64 < dev.csr | tr -d '\n')
  signerName: kubernetes.io/kube-apiserver-client   # API 서버에 내밀 인증서
  expirationSeconds: 600                            # 10분. 이보다 짧게는 안 된다
  usages: [client auth]
EOF
kubectl get csr dev
```

```text
certificatesigningrequest.certificates.k8s.io/dev created

NAME   AGE   SIGNERNAME                            REQUESTOR          REQUESTEDDURATION   CONDITION
dev    0s    kubernetes.io/kube-apiserver-client   kubernetes-admin   10m                 Pending
```

끝나는 모습까지 보려고 기한을 가장 짧은 10분으로 했다. `Pending`은 승인을 기다린다는 뜻이다. 승인하기 전에 신청서에 적힌 이름과 그룹을 꼭 읽는다. 서명하는 순간 그 글자가 그대로 신분이 된다.

```bash
openssl req -in dev.csr -noout -subject
kubectl certificate approve dev
kubectl get csr dev
```

```text
subject=O=farm-developers, CN=dev

certificatesigningrequest.certificates.k8s.io/dev approved

NAME   AGE   SIGNERNAME                            REQUESTOR          REQUESTEDDURATION   CONDITION
dev    1s    kubernetes.io/kube-apiserver-client   kubernetes-admin   10m                 Approved,Issued
```

`Issued`가 붙었으면 인증서가 나온 것이다. 서명한 것은 소라가 아니라 CA의 열쇠를 쥔 컨트롤러 매니저다.

![개발자가 요청서만 보내고, 소라가 올려 승인하면 컨트롤러 매니저가 서명하고, 개발자가 인증서로 접속하는 순서](/images/study-kubernetes/51-csr-flow-light.png)
![개발자가 요청서만 보내고, 소라가 올려 승인하면 컨트롤러 매니저가 서명하고, 개발자가 인증서로 접속하는 순서](/images/study-kubernetes/51-csr-flow-dark.png)

오가는 것 가운데 비밀은 하나도 없다. 요청서도 인증서도 남이 봐도 되고, 개인 키는 1번이 일어난 노트북에만 있다.

::: warning 요청서를 읽지 않고 승인하면
요청서에는 무엇이든 적을 수 있다. `O`에 `system:masters`를 적은 것은 [API 서버가 받지 않는다](https://kubernetes.io/docs/reference/access-authn-authz/admission-controllers/#certificatesubjectrestriction). 하지만 `kubeadm:cluster-admins`를 적어 올려 보니 그대로 받아들였다. 승인했다면 관리자가 한 사람 더 생겼을 것이다.
:::

### 신분증으로 들어가기

소라는 인증서와 함께 클러스터의 주소, 그리고 서버를 확인할 CA의 인증서를 보낸다. 개발자는 이것을 자기 개인 키와 묶어 kubeconfig로 만든다. 연습에서는 한 폴더에서 이어서 친다.

```bash
kubectl get csr dev -o jsonpath='{.status.certificate}' | base64 -d > dev.crt
kubectl config view --raw --minify \
  -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d > ca.crt
SERVER=$(kubectl config view --minify -o jsonpath='{.clusters[0].cluster.server}')

export KUBECONFIG=dev.conf      # 여기부터 개발자의 파일
kubectl config set-cluster saessak --server=$SERVER --certificate-authority=ca.crt --embed-certs
kubectl config set-credentials dev --client-certificate=dev.crt --client-key=dev.key --embed-certs
kubectl config set-context dev --cluster=saessak --user=dev --namespace=farm
kubectl config use-context dev
kubectl auth whoami
kubectl get pods
kubectl get secrets
unset KUBECONFIG                # 다시 소라의 파일로
```

```text
…
ATTRIBUTE                                           VALUE
Username                                            dev
Groups                                              [farm-developers system:authenticated]
Extra: authentication.kubernetes.io/credential-id   [X509SHA256=4810835b…]

NAME                        READY   STATUS    RESTARTS   AGE
farm-api-5c445bcff4-7hf8z   1/1     Running   0          7s
…

Error from server (Forbidden): secrets is forbidden: User "dev" cannot list resource "secrets" in API group "" in the namespace "farm"
```

파드는 보이고 시크릿은 막힌다. 43장에서 흉내 내 본 그대로다. 롤도 롤바인딩도 손대지 않았는데 권한이 붙은 것은 신분증에 적힌 그룹이 롤바인딩에 적힌 이름과 같아서다.

### 준 것을 거둘 수 있을까

이 개발자가 회사를 떠난다고 하자. 롤바인딩을 지우고, 요청서도 지워 본다.

```bash
kubectl delete rolebinding farm-developers
kubectl delete csr dev
kubectl get pods --kubeconfig=dev.conf
kubectl auth whoami --kubeconfig=dev.conf
```

```text
rolebinding.rbac.authorization.k8s.io "farm-developers" deleted from farm namespace
certificatesigningrequest.certificates.k8s.io "dev" deleted

Error from server (Forbidden): pods is forbidden: User "dev" cannot list resource "pods" in API group "" in the namespace "farm"

ATTRIBUTE   VALUE
Username    dev
Groups      [farm-developers system:authenticated]
…
```

할 수 있는 일은 없어졌지만 API 서버는 여전히 이 사람을 `dev`로 알아본다. 요청서 오브젝트는 신청 기록일 뿐이라 지워도 인증서는 그대로다. 인증서는 서명과 기한만 맞으면 통하고, 쿠버네티스는 나눠 준 인증서를 [폐기하는 방법을 두지 않았다](https://kubernetes.io/docs/reference/access-authn-authz/authentication/#x509-client-certificates).

권한만 거두면 됐지 싶지만 방금 지운 롤바인딩을 다시 보자. 권한은 `dev`가 아니라 `farm-developers` 그룹에 묶여 있었다. 남은 개발자들이 있으니 이 롤바인딩은 되살려야 하고, 되살리는 순간 떠난 사람도 함께 살아난다. 그룹은 인증서에 새겨져 있어서 그 사람만 뺄 수가 없다. 그룹에 묶으라던 43장의 조언이 여기서는 발목을 잡는다.

10분이 지나자 답이 달라졌다.

```text
error: You must be logged in to the server (Unauthorized)
```

기한만이 이 신분증을 끝낸다. 한 해짜리로 내주었다면 한 해를 기다리거나, 3절의 CA 바꾸기로 모두의 인증서를 못 쓰게 만들어야 한다. 힘만이라도 먼저 끊으려면 길이 하나 더 있다. 남은 사람들에게 새 그룹을 적은 신분증을 다시 내주고, 새 그룹에 롤을 묶은 다음, 옛 그룹의 롤바인딩을 지운다. 떠난 사람은 이름만 있는 신분으로 남는다. 한 사람을 내보내려고 모두가 신분증을 바꾸는 셈이라 사람이 많을수록 큰일이 된다.

`kubectl apply -f farm-developers.yaml`로 롤바인딩을 되돌려 놓고 더 나은 방법을 찾는다.

### 사람은 로그인 서버로

거둘 수 없다면 오래가지 않게 하면 된다. 그렇다고 10분마다 요청서를 승인할 수는 없으니, 신분증을 내주는 일을 회사의 로그인 서버에 맡긴다. 43장에서 이름만 꺼낸 OIDC다. 공식 문서도 사람에게는 인증서보다 [이쪽을 권한다](https://kubernetes.io/docs/concepts/security/hardening-guide/authentication-mechanisms/).

![kubectl이 로그인 서버에서 몇 분짜리 토큰을 받아 API 서버에 내밀고, 계정을 끈 뒤에는 새 토큰을 받지 못하는 순서](/images/study-kubernetes/51-oidc-login-light.png)
![kubectl이 로그인 서버에서 몇 분짜리 토큰을 받아 API 서버에 내밀고, 계정을 끈 뒤에는 새 토큰을 받지 못하는 순서](/images/study-kubernetes/51-oidc-login-dark.png)

토큰도 한번 나가면 거둘 수 없는 것은 인증서와 같다. 달라지는 것은 2번의 몇 분이다. 개발자가 떠나는 날 로그인 서버에서 계정을 끄면 7번에서 새 토큰이 나오지 않고, 남아 있던 토큰은 몇 분 뒤에 스스로 끝난다. 그룹도 로그인 서버에 있으니 한 사람만 뺄 수 있다. 누가 언제 떠났는지 클러스터에 알려 줄 필요가 없다.

API 서버에는 어느 로그인 서버를 믿을지 파일로 적어 `--authentication-config`로 준다.

```yaml
# authentication.yaml
apiVersion: apiserver.config.k8s.io/v1
kind: AuthenticationConfiguration
jwt:
  - issuer:
      url: https://login.saessak.example/realms/saessak   # 이 서버가 서명한 것만
      audiences: [kubernetes]                             # 쿠버네티스 몫으로 낸 것만
    claimMappings:
      username: {claim: email, prefix: ""}                # 이름으로 쓸 칸
      groups: {claim: groups, prefix: ""}                 # 그룹으로 쓸 칸
```

따로 띄운 API 서버에 이 파일을 주고, 로그인 서버가 내줄 토큰을 흉내 내 만들어 내밀었더니 이렇게 알아보았다. 흉내 낸 서버의 인증서를 믿게 하려고 `issuer`에 `certificateAuthority`를 더 적은 것 말고는 위와 같다.

```bash
kubectl auth whoami
```

```text
ATTRIBUTE   VALUE
Username    dev@saessak.example
Groups      [farm-developers system:authenticated]
```

그룹이 같으므로 43장의 롤바인딩은 한 글자도 고치지 않는다. 신분증이 바뀌어도 권한은 그대로라는 것이 인증과 인가를 나눠 둔 덕이다. 토큰을 받아 오는 일은 [kubelogin](https://github.com/int128/kubelogin) 같은 플러그인이 맡는다. kubeconfig에 적어 두면 kubectl이 필요할 때 브라우저로 로그인 화면을 띄우고, 그 뒤에는 조용히 새 토큰을 받아 온다. 로그인 서버를 세우는 일은 [Keycloak 스터디](/study/keycloak/)가 맡고, OIDC가 OAuth에 무엇을 더한 것인지는 [따로 쓴 글](/posts/tech/2025-08-29-oidc)에 정리해 두었다.

로그인 서버를 둘 형편이 아니라면 인증서를 짧게 쓴다. 컨트롤 플레인 노드에서 한 줄로 하루짜리 kubeconfig를 만들 수 있다.

```bash
sudo kubeadm kubeconfig user --client-name dev --org farm-developers --validity-period 24h > dev.conf
```

이 길로 만든 것은 개인 키까지 파일에 들어 있어 건네는 동안 조심해야 하고, 누구에게 내주었는지 클러스터에 남지 않으니 따로 적어 둔다.

## 5. admin.conf를 돌려쓰지 않기

사람마다 신분증을 만들어 주기로 했으니 소라 자신의 것이 남았다. 지금 노트북의 `~/.kube/config`는 `admin.conf`를 복사한 것이다. kind는 이 복사까지 대신해 주었다. 47장의 감사 로그에서는 이 이름이 말썽이었다. `farm-db`를 읽은 `kubernetes-admin`이 두 줄 있었는데 주소가 서로 달랐다. 알아보니 하나는 소라의 노트북이고, 다른 하나는 소라가 사무실 컴퓨터에 복사해 두고 잊은 파일이었다. 둘 다 소라여서 다행이지만 로그만으로는 알 수 없었다. 파일 하나를 둘이 쓰면 로그에는 한 사람으로 남고, 한 사람이 떠나도 그 사람 것만 막을 수가 없다.

`/etc/kubernetes`에는 닮은 파일이 하나 더 있었다. `super-admin.conf`다. 둘 다 못 하는 일이 없지만 힘이 나오는 곳이 다르다. 따로 띄운 API 서버에서 `admin.conf`의 그룹에 묶인 클러스터롤바인딩을 지우고 견주어 보았다.

```bash
kubectl delete clusterrolebinding kubeadm:cluster-admins
kubectl get namespaces --kubeconfig=/etc/kubernetes/admin.conf
kubectl get namespaces --kubeconfig=/etc/kubernetes/super-admin.conf
```

```text
clusterrolebinding.rbac.authorization.k8s.io "kubeadm:cluster-admins" deleted

Error from server (Forbidden): namespaces is forbidden: User "kubernetes-admin" cannot list resource "namespaces" in API group "" at the cluster scope

NAME              STATUS   AGE
default           Active   16s
…
```

연습용 클러스터에서 따라 하지는 않는다. 자기 손의 권한부터 없어진다.

![admin.conf는 클러스터롤바인딩을 거쳐 힘을 얻고, super-admin.conf는 인가를 건너뛰어 모든 것에 닿는 모습](/images/study-kubernetes/51-admin-files-light.png)
![admin.conf는 클러스터롤바인딩을 거쳐 힘을 얻고, super-admin.conf는 인가를 건너뛰어 모든 것에 닿는 모습](/images/study-kubernetes/51-admin-files-dark.png)

위쪽 길에는 끊을 자리가 있고 아래쪽 길에는 없다. `super-admin.conf`에 적힌 `system:masters`는 [인가를 거치지 않는 그룹](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/)이라, 롤바인딩을 모두 지워도 그대로 통한다. 권한 설정을 잘못 고쳐 아무도 못 들어가게 된 날에 쓰라고 남겨 둔 비상 열쇠다. 그만큼 샜을 때 막을 방법이 CA를 바꾸는 것밖에 없다.

| 견줄 것 | `admin.conf` | `super-admin.conf` |
|---|---|---|
| 그룹 | `kubeadm:cluster-admins` | `system:masters` |
| 힘이 나오는 곳 | 클러스터롤바인딩 | API 서버에 박혀 있음 |
| 샜을 때 | 바인딩을 지운다 | CA를 바꾼다 |
| 쓰는 때 | kubeadm이 일할 때 | 권한이 망가졌을 때 |

`admin.conf`가 샜을 때도 바인딩을 지우는 것은 급한 불을 끄는 일이다. 그 인증서가 끝나는 날까지는 같은 이름의 바인딩을 되살릴 수 없으니, 관리자에게는 다른 그룹을 만들어 묶어야 한다. 애초에 새지 않게 하는 편이 훨씬 싸다.

소라는 운영 클러스터에서 셋을 바꾸었다. `super-admin.conf`는 컨트롤 플레인 노드에서 꺼내 [안전한 곳](https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/)에 따로 보관했다. `admin.conf`는 노드에만 두고 노트북과 사무실 컴퓨터에 복사했던 것은 지웠다. 자기도 개발자처럼 로그인 서버로 들어와 평소에는 `view`만 갖고, 고칠 일이 있을 때만 43장처럼 `--as=farm-admin`으로 힘을 빌린다. 이제 감사 로그에는 소라의 이름이 남는다. `kubernetes-admin`이 다시 보이는 날은 비상이거나, 누가 파일을 꺼내 쓴 날이다.

다 해 보았으면 `rm dev.key dev.csr dev.crt dev.conf ca.crt`로 연습한 파일을 치운다.

::: tip 핵심 정리
- 클러스터의 부품은 서로 인증서를 내밀어 확인한다. kubeadm이 만든 것은 1년, CA는 10년이다.
- `x509: certificate has expired`는 서버의 인증서가, `You must be logged in to the server`는 내 kubeconfig의 인증서가 끝났다는 뜻일 때가 많다.
- 판을 올리면 컨트롤 플레인의 인증서도 새로 만들어진다. 손으로 할 때는 `kubeadm certs renew all` 다음에 정적 파드 넷을 다시 띄우고 kubeconfig도 다시 복사한다.
- 나눠 준 인증서는 거둘 수 없다. 권한을 그룹에 묶었다면 그 사람만 뺄 수도 없어서, 남은 사람을 새 그룹으로 옮겨야 한다. 사람에게는 로그인 서버가 내주는 짧은 토큰을 쓴다.
- `admin.conf`의 힘은 바인딩을 지워 거둘 수 있지만 `super-admin.conf`는 CA를 바꿔야 한다. 둘 다 돌려쓰지 않는다.
- `ca.key`를 가진 사람은 누구든 될 수 있다. 백업에 넣되 따로 지킨다.
:::

## 문제로 확인하기

::: quiz 확인
컨트롤 플레인의 인증서를 갱신하고 정적 파드도 모두 다시 띄웠다. 노드에서 `kubeadm certs check-expiration`을 치니 남은 기간이 모두 364일이다. 그런데 노트북에서는 여전히 접속이 안 된다. 할 일은 무엇인가?

```text
error: You must be logged in to the server (the server has asked for the client to provide credentials)
```

1. 노트북의 kubeconfig를 새 `admin.conf`로 다시 복사한다
2. API 서버의 인증서가 아직 옛것이므로 갱신을 한 번 더 한다
3. `cluster-admin`을 주는 클러스터롤바인딩을 다시 만든다
4. CA가 만료되었으므로 CA부터 새로 만든다

답: 1

이 메시지는 서버가 나를 알아보지 못했다는 401이다. 노트북의 파일에는 갱신하기 전에 복사한 옛 인증서가 들어 있다. `kubeadm certs renew`는 노드에 있는 파일만 바꾸므로 복사본은 사람이 바꿔 준다.

서버의 인증서가 문제라면 `x509: certificate has expired`처럼 kubectl이 서버를 거절하는 말이 나온다. 바인딩이 없어서라면 401이 아니라 `Forbidden`이고 이름이 함께 찍힌다.
:::

::: quiz 확인
외주 개발자 한 사람에게 `O=farm-developers`를 적은 한 해짜리 인증서를 내주었다. 계약이 석 달 만에 끝났고, 같은 그룹에는 직원 네 사람이 있다. 바르게 말한 것은 무엇인가?

1. 요청서 오브젝트(CSR)를 지우면 그 인증서는 바로 못 쓰게 된다
2. 롤바인딩의 `subjects`에서 그 사람의 이름을 빼면 된다
3. 그 사람만 막을 방법이 없으므로, 직원들을 새 그룹으로 옮기고 옛 그룹의 바인딩을 지우는 식으로 돌아가야 한다
4. `kubectl certificate deny`로 이미 내준 인증서를 거절로 바꾼다

답: 3

그룹은 인증서에 새겨져 있어서 한 사람만 뺄 수 없다. 옛 그룹의 힘을 통째로 없애려면 직원 넷의 신분증을 새 그룹으로 다시 내주고 바인딩도 새 그룹에 묶어야 한다. 그 뒤에도 옛 인증서는 이름만 있는 신분으로 만료까지 남는다. 로그인 서버를 썼다면 계정 하나를 끄는 일이었다.

요청서는 신청 기록이라 지워도 인증서는 그대로 통한다. 롤바인딩에는 사람의 이름이 아니라 그룹이 적혀 있어 뺄 이름이 없다. `deny`는 아직 승인하지 않은 요청서에 쓴다.
:::

::: quiz 확인
한 해 넘게 판을 올리지 않은 클러스터를 넘겨받아 노드에서 확인하니 다음과 같았다. 이 클러스터에서 지금 벌어지고 있을 일로 알맞은 것은 무엇인가?

```text
CERTIFICATE                EXPIRES                  RESIDUAL TIME   CERTIFICATE AUTHORITY
admin.conf                 Dec 20, 2026 02:10 UTC   <invalid>       ca
apiserver                  Dec 20, 2026 02:10 UTC   <invalid>       ca
…
CERTIFICATE AUTHORITY   EXPIRES                  RESIDUAL TIME
ca                      Dec 18, 2035 02:10 UTC   8y
```

1. 떠 있던 앱의 컨테이너까지 모두 멈췄다
2. CA도 곧 끝나므로 갱신해도 소용이 없다
3. kubelet이 `apiserver` 인증서를 대신 갱신해 두었을 것이다
4. 떠 있던 앱은 돌지만, 파드가 죽어도 새로 만들어지지 않는다

답: 4

API 서버의 인증서가 끝나면 컨트롤러 매니저도 스케줄러도 kubelet도 API 서버와 이야기하지 못한다. 이미 뜬 컨테이너는 노드가 돌리고 있으니 그대로지만, 모자란 파드를 채우고 자리를 정하는 일이 멈춘다. CA는 8년이 남았으므로 `kubeadm certs renew all`로 되살릴 수 있다.

kubelet이 스스로 바꾸는 것은 자기가 API 서버에 내미는 인증서뿐이다. 컨트롤 플레인의 것은 판을 올리거나 사람이 갱신해야 한다.
:::

## 다음 챕터

[관리형 쿠버네티스](/study/kubernetes/52-managed-kubernetes)에서는 지난 네 장에서 손으로 한 일을 클라우드에 맡기면 무엇이 남는지 본다. 인증서의 만료일을 달력에 적는 일부터 빠진다.
