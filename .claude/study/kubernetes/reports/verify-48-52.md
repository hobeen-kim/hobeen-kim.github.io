# 48~52장 검증 보고

2026-12-28에 했다. 독자 시험(reader-43-52.md) 가운데 48~52장의 막힘 1곳과 걸림 12곳, 본문에 없던 면접 답 조각 2곳을 모두 고쳤다. 그림 열여덟 벌은 라이트와 다크를 모두 열어 보았고, 본문을 따라 하나(50-where-to-recover)를 다시 그렸다. 바깥 링크 79개는 모두 200으로 열린다. 린트는 ERROR 0, WARN 0이다.

## 고친 것과 근거

### 독자가 막힌 곳

| 장 | 무엇이 | 어떻게 | 근거 |
|---|---|---|---|
| 49 3절 | 한 블록에 `kubectl drain`, `sudo apt-get`, `kubectl uncordon`이 섞여 어디서 치는지 몰랐다 | `kubectl`은 소라의 노트북, `sudo`는 올리는 노드라고 먼저 밝히고, 블록을 셋으로 나눠 첫 줄에 치는 곳을 적었다. 앞의 블록들에도 `# cp-1에서`처럼 달았다. 워커 노드는 `drain`에 `--delete-emptydir-data`를 더한 줄을 따로 실어 4절과 맞췄다 | https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/upgrading-linux-nodes/ (`execute this command on a control plane node`. 워커 노드에서 치지 않는다는 뜻이다) |
| 49 1절 | "세 판을 건너가는 셈" | "마이너 셋을 차례로 올라가야 한다" | https://kubernetes.io/releases/version-skew-policy/ |
| 48 2절 | `product_uuid`의 뜻과 보는 명령이 없었다 | 한마디 풀이와 `ip link`, `sudo cat /sys/class/dmi/id/product_uuid` | https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/ |
| 48 4절 | CNI의 주소 범위를 맞추라는 말이 이미 깔고 난 뒤에 나왔다 | 명령 앞으로 옮기고, Calico의 이 파일은 kubeadm에 준 범위를 스스로 찾으므로 고칠 것이 없다고 밝혔다 | https://docs.tigera.io/calico/latest/getting-started/kubernetes/self-managed-onprem/onpremises . v3.33.1의 calico.yaml에서 `CALICO_IPV4POOL_CIDR`이 주석인 것도 보았다 |
| 50 1절, Q1, 핵심 정리, 그림 | 시크릿이 Git에 없다는 말이 47장의 결정(SOPS로 잠가 Git에)과 어긋났다 | "명령으로 넣은 시크릿"으로 좁히고, 잠가 둔 것도 푸는 열쇠를 잃으면 마찬가지라고 적었다 | 47장 4절 |
| 51 도입 | 48장의 시험용 클러스터는 죽었는데 여기서는 한 해째 돌고 있었다 | 48장의 것은 운영을 맡고, 따로 시연용 클러스터가 하나 더 있다고 밝혔다. 뒤의 "시험용"도 모두 "시연용"으로 맞췄다 | 48장, 61장 4절 |
| 51 1절 | 손님인 `etcdctl`이 왜 `server.crt`를 내밀었나(47장이 넘긴 것) | etcd의 CA가 서명했고 손님 노릇에도 쓸 수 있게 만들어 둔다고 적었다 | 실습 노드의 `etcd/server.crt`에 `TLS Web Server Authentication, TLS Web Client Authentication`이 함께 있다 |
| 51 1절 | "metrics-server 같은 다른 API 서버" | `kubectl top`의 요청을 넘기는 이야기로 풀었다 | https://kubernetes.io/docs/tasks/extend-kubernetes/configure-aggregation-layer/ . 실습 클러스터의 `extension-apiserver-authentication`에 `front-proxy-ca`와 `front-proxy-client`가 적혀 있다 |
| 51 4절, Q4, 핵심 정리 | 문제 51-2의 정답인 길이 본문에 없었다 | 남은 사람을 새 그룹으로 옮기고 옛 그룹의 롤바인딩을 지우는 길을 더했다 | 네임스페이스 `e48`에서 옛 그룹은 `no`, 새 그룹은 `yes`가 되는 것을 확인했다 |
| 51 5절 | `kubernetes-admin`을 쓴 두 곳이 누구였나(47장이 넘긴 것) | 소라의 노트북과, 소라가 사무실 컴퓨터에 복사해 두고 잊은 파일. 끝에서 둘 다 지운다 | 이야기 |
| 52 1절 표, 3절, 핵심 정리 | Auto Mode가 풀이보다 먼저 나왔고 "둘까지"를 개수로 읽었다 | "3절의 Auto Mode를 고르면", 컨트롤 플레인을 올리면 노드와 기본 부품까지 AWS가 올려 준다는 문장을 3절에 넣었다 | https://docs.aws.amazon.com/eks/latest/userguide/auto-upgrade.html |
| 52 5절 | 공인 주소가 왜 셋인가 | NAT에 하나, ALB에 가용 영역마다 하나씩 둘 | https://docs.aws.amazon.com/elasticloadbalancing/latest/application/application-load-balancers.html (영역을 적어도 둘 골라야 한다) |

### 면접 답에만 있던 조각

- 48장 Q5: 5절에 etcd의 과반과, 표시를 쥔 쪽이 제때 적지 못하면 다른 하나가 넘겨받는 과정을 한 문장씩 넣었다.
- 50장 Q3: 2절에 도는 etcd의 폴더를 복사하면 안 되는 까닭을 넣었다. 파일을 가져와도 되는 것은 etcd가 쓰지 않는 폴더일 때뿐이다(https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/#built-in-snapshot).

### 사실이 틀렸거나 서로 어긋난 것

- 52장 5절: "파드가 새로 뜰 때마다" 이미지를 밖에서 받는다고 했다. 노드에 있는 이미지는 다시 받지 않으므로 "새 판을 올리거나 노드가 새로 뜰 때마다"로 고쳤다.
- 52장 5절: 컨트롤 플레인이 "세 곳 모두 시간당 $0.10이 기본"이라고 하고 바로 아래에서 AKS에 무료 등급이 있다고 했다. "운영에 쓰는 등급이라면"으로 좁혔다.
- 52장 4절: 33장의 서비스가 `<pending>`에 멈춘 채 끝난 것처럼 읽혔다. "노트북에서는 따로 띄운 도구로 흉내 냈다"를 넣고 표도 맞췄다.
- 48장 4절: "네임스페이스마다 길을 막아 두고 쓰므로"가 38장의 끝(폴리시를 지운다)과 어긋났다. 연습용에서는 지웠고 이 클러스터에는 앱을 올릴 때부터 걸어 둔다고 고쳤다.
- 50장 5절: 볼륨과 데이터베이스를 뭉뚱그려 41장과 42장의 방법으로 백업한다고 했다. `standard`의 farm-db는 스냅샷을 찍을 수 없으니 `pg_dump`로 뽑고, 농장주의 기록은 관리형 데이터베이스의 백업을 쓴다고 나눴다(41장 4절, 42장 끝).
- 49장 3절과 51장 3절: 인증서가 끝나지 않게 하는 조건이 "한 해에 한 번 넘게", "한 해에 한 번이라도"로 달랐다. 둘 다 "올리는 사이가 한 해를 넘지 않으면"으로 맞췄다(https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/ 의 `less than 1 year in between each upgrade`).
- 48장 3절: 소라가 `admin.conf`를 노트북에도 복사해 쓴다고 적었다. 49장(노트북에서 `kubectl`), 51장 5절(그 복사본을 지운다)과 이어진다.
- 51장 5절: 힘을 빌리는 자리에 43장이 정한 `--as=farm-admin`을 적었다.
- 50장: 컨트롤러를 "손님"이라고 부른 세 곳을 고쳤다(같은 장에서 손님은 농장주다). etcd의 스냅샷이 41장의 볼륨 스냅샷과 다르다는 것을 정의에 넣었다.

### 다시 확인했고 고칠 것이 없던 것

- 판과 날짜: 1.38, 1.37, 1.36, 1.35의 나온 날과 끝나는 날, 1.37.4(https://kubernetes.io/releases/ , https://kubernetes.io/releases/patch-releases/). containerd 2.2는 2026-11-06에 끝났다(https://containerd.io/releases/).
- EKS에는 1.37까지만 있고 1.37의 표준 지원은 2027-12-01에 끝난다(https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html , 12월 28일에 봄). 본문에 "이 글을 쓰는 12월 말의 EKS에는"이라고 때를 적었다.
- 52장의 단가표: AWS가 로그인 없이 공개하는 가격 파일에서 서울 리전의 값을 모두 다시 보았고 그대로다. 컨트롤 플레인 0.10과 연장 0.50, ALB 0.0225, 공인 IPv4 0.005, 영역 사이 0.01, 인터넷 0.126, CloudWatch 0.76은 `https://pricing.us-east-1.amazonaws.com/offers/v1.0/aws/{서비스}/current/ap-northeast-2/index.csv`, t3.medium 0.052, gp3 0.0912, NAT 0.059와 0.059는 AWS 요금 페이지가 읽는 `https://b0.p.awsstatic.com/pricing/2.0/meteredUnitMaps/`의 파일이다. 합 $223, 컨트롤 플레인 3분의 1, 세 대 $114, Auto Mode $9(t3.medium에 시간당 0.00624), 연장 $438과 $1,314, 영역 넘기 $40을 다시 셈했다.

## 받아들이지 않은 지적과 까닭

- "까닭이다"가 되풀이된다: 51장 앞쪽의 셋은 고쳤다. 다른 장은 한 장에 한 번 이하라 두었다.
- 49장과 50장의 파드 이름 가운데 글자(`589659794b`)가 45장 뒤의 것과 다르다: 45장이 `farm-api.yaml`에 보안 문맥을 더하므로 독자의 화면에서는 다른 글자가 나온다. 출력을 모두 다시 얻어야 해서 두었다. 53장과 56장 뒤로도 장마다 다르다.

## 별도의 작은 클러스터로 돌려 보기

하지 않았다. 글을 다 고친 뒤 22:43부터 22:52까지 열 번 넘게 보았는데 1분 부하 평균이 17~130(5분 평균 18~55)으로 조건(6 아래)을 한 번도 채우지 못했다. 쓸 수 있는 메모리도 0.96~1.5GB를 오갔다. 다른 담당의 컨테이너(`k10-dind`, `spring-registry` 등)가 돌고 있었다. 그래서 48장과 50장의 "돌려 보지 않았다"는 안내와 `NotReady` 예시 화면은 그대로 두었다. 함께 쓰는 클러스터는 건드리지 않았다.

한가할 때 할 사람을 위해 알아본 것

- 노드 이미지는 `kindest/node@sha256:a1ed56cfb0e7…`로 이미 있다. kind가 노드를 띄우는 옵션은 `--privileged --security-opt seccomp=unconfined --security-opt apparmor=unconfined --cgroupns private --tmpfs /run --tmpfs /tmp --volume /var -v /lib/modules:/lib/modules:ro`다.
- 본문의 Calico는 그대로 깔 수 없다. arm64의 `calico/node` 이미지가 137MB라 100MB 규칙에 걸린다(`calico/calico` 87MB, `third-party-cni-plugins` 17MB). 노드 이미지에 든 kindnet으로 대신하거나 규칙을 풀어야 한다.
- 확인할 것: `init`의 출력, CNI를 깔기 전의 `NotReady`, `join`, 50장 2절의 `snapshot save`, 3절의 되살리는 순서.

## 다른 묶음에서 고칠 것

- 61장 4절: "소라는 운영과 시험으로 클러스터 둘을 두고"는 51장의 시연용 클러스터와 부딪히지 않는다. 다만 61장이 시험 클러스터를 새로 두는 것으로 읽히게 한마디 있으면 좋다.
- 지침의 공유 결정 23: `admin.conf`를 노트북에 복사해 쓰는 것은 48장부터 51장까지뿐이고, 51장 끝에서 지운다.
- 사실 파일(facts-cluster.md) 50장: `etcdctl snapshot restore`를 옵션 없이 치면 종료 코드가 0이다. 1이라고 적혀 있다.
- 57장: 두 오류를 가르는 법을 51장 2절로 가리키는 링크는 그대로 맞다.

## 끝내 확인하지 못한 사실

- `kubeadm upgrade apply`와 `upgrade node`, 패키지 올리기: 돌려 보지 않았다. 공식 문서의 순서와 견주기만 했고 49장이 "시작하기 전에"에 밝혀 두었다.
- 49장 3절의 `kubectl drain cp-1 --ignore-daemonsets`가 Calico를 깐 노드에서 옵션을 더 달라고 하지 않는지: 돌려 보지 않았다. 매니페스트로는 `emptyDir`을 쓰는 것이 데몬셋(`calico-node`)뿐이고 `calico-kube-controllers`에는 볼륨이 없어 이 옵션이면 된다.
- 48장의 `kubeadm init`, `join`과 50장의 진짜 클러스터 되살리기는 아래에서 뒤늦게 돌려 확인했다. `reset`은 돌려 보지 않았다.
- EKS, GKE, AKS는 문서와 가격표로만 보았다. 접속하지 않았다.

## 실제로 돌려 본 것 (2026-12-28 23:26~23:34, 오케스트레이터)

함께 쓰는 클러스터와 별개로 kindest/node:v1.37.0 컨테이너 셋(cp-1, worker-1, cp-2)에서 했다. 컨테이너라 `--ignore-preflight-errors=all`과 kube-proxy의 `conntrack.maxPerCore: 0`이 필요했다(본문에는 적지 않는다).

- 48장: `kubeadm init`(본문의 옵션 그대로), `NotReady`와 `KubeletNotReady … cni plugin not initialized`, CoreDNS의 `Pending`, Calico v3.33.1을 깔고 `Ready`, 파드 주소가 10.244 안에서 나오는 것, `kubeadm join`과 `Approved,Issued`인 신청
- 48장 5절: `--control-plane`으로 붙인 cp-2에서 새 etcd가 `member list`에 `started`로 나오고 네 부품이 뜨는 데까지. 부하가 120까지 올라 노드로 등록되는 것은 보지 않고 치웠다
- 50장: 스냅샷을 뜨고, 서비스와 컨피그맵을 지우고, 새 컨피그맵을 만든 다음 3절의 순서로 되살렸다. 지운 것이 돌아오고 새로 만든 것은 없었다. 파드 둘은 `RESTARTS` 0으로 그대로였고, 되살린 뒤 셋으로 늘리는 것도 되었다. 부품이 멈추는 데 31초
