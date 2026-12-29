# 7부 보안(43~47장)과 10부 넓히기(58~61장) 사실 자료
조사일 2026-12-24. 실습은 Kubernetes 1.37.0(kind 0.33, containerd 2.3.4, 커널 6.8, arm64) 클러스터에서 했다. 부품의 설정을 바꿔야 하는 것(인증 설정 파일, etcd 암호화, 감사 로그, 파일로 두는 정책)은 바깥과 끊긴 도커 네트워크에 kube-apiserver 1.37.0과 etcd만 따로 띄워 확인했다.
- `D/`는 `https://kubernetes.io/docs/`, `FG/`는 `https://kubernetes.io/docs/reference/command-line-tools-reference/feature-gates/`(기능마다 상태가 적힌 표), `B/`는 `https://kubernetes.io/blog/`를 줄인 것이다.
- "[실습]"은 직접 돌려 얻은 것이다. 출력은 돌린 그대로라 네임스페이스가 `r-e`, 정책 이름이 `r-e-`로 시작한다. 본문에 쓸 때는 이름을 바꿔 다시 돌린다.
- 58장과 59장의 CRD, 컨트롤러, 매니페스트는 돌려 본 그대로 아래에 실었다.

## 새 장마다 볼 곳
| 새 장 | 볼 절 | 꼭 가져갈 것 |
|---|---|---|
| 43 인증과 RBAC | 1, 43 | `auth can-i create pods/exec`은 엉뚱한 것을 묻는다. 관리자 인증서의 그룹이 바뀌었다 |
| 44 서비스 어카운트 | 1, 44 | 파일의 토큰은 한 시간쯤마다 바뀌지만 토큰에 적힌 만료는 1년 뒤다 |
| 45 파드 보안 | 1, 45 | 쿠버네티스는 seccomp를 켜 주지 않는다. kind에서는 AppArmor와 사용자 네임스페이스가 돌지 않는다 |
| 46 어드미션 | 1, 46 | Kyverno의 `ClusterPolicy`는 1.20부터 돌지 않는다. 고치는 일도 CEL로 된다(1.36 GA) |
| 47 이미지와 비밀값 | 1, 47 | `aescbc`를 권하지 않는다. cosign 3은 열쇠로 서명해도 공개 서비스를 부른다 |
| 58 CRD | 1, 58 | `additionalProperties: false`는 틀린 조언이다. CRD를 지우면 오브젝트가 모두 사라진다 |
| 59 오퍼레이터 | 1, 59 | 70줄짜리 파이썬 컨트롤러가 돈다. 파일 이름을 `operator.py`로 짓지 않는다 |
| 60 서비스 메시 | 1, 60 | 엔비언트에서는 `VirtualService`가 알파다. Cilium의 상호 인증은 없어진다 |
| 61 여러 팀 | 1, 61 | `admin` 롤은 네트워크 폴리시를 지울 수 있다. HNC와 KubeFed는 보관됐다 |

## 1. 여러 장에 걸친 문제
1. **"모든 요청은 인증, 인가, 어드미션을 지난다"는 틀렸다**(옛 33:27, 33:235). 읽는 요청(`get`, `list`, `watch`)은 어드미션을 지나지 않는다(D/reference/access-authn-authz/admission-controllers/). 13, 14, 43, 46장이 같은 답을 해야 한다.
2. **seccomp의 기본값이 도커와 다르다.** 같은 이미지를 도커로 띄우면 `Seccomp: 2`(켜짐)와 `docker-default (enforce)`(AppArmor), 쿠버네티스로 띄우면 `Seccomp: 0`이다 [실습]. 적지 않으면 `Unconfined`이고, 노드의 kubelet에 `seccompDefault: true`를 켰을 때만 달라진다(D/tutorials/security/seccomp/). 3, 6, 10, 45장.
3. **1024 아래의 포트는 root가 아니어도, 권한 조각을 모두 버려도 열린다.** containerd 2.0부터 컨테이너 안의 `net.ipv4.ip_unprivileged_port_start`가 0이다(https://github.com/containerd/containerd/blob/main/docs/containerd-2.0.md . 호스트 네트워크와 사용자 네임스페이스를 쓰는 파드는 빠진다). uid 101, `drop: ["ALL"]`인 nginx가 80 포트를 열었다 [실습]. `NET_BIND_SERVICE`를 더하라는 옛 조언(35:92)은 필요 없다. 6, 36, 45장.
4. **kubeadm의 `admin.conf`는 `system:masters`가 아니다**(옛 33:56~64). 1.29부터 `O=kubeadm:cluster-admins`이고, RBAC을 건너뛰는 `system:masters`는 `super-admin.conf`로 나뉘었다 [실습](https://github.com/kubernetes/kubernetes/blob/master/CHANGELOG/CHANGELOG-1.29.md). 43, 48, 51장.
5. **`aescbc`는 공식 문서가 "Weak", "Not recommended"라고 적는다**(D/tasks/administer-cluster/encrypt-data/). 옛 36:103~117의 예를 21, 47, 50장이 옮기지 않는다.
6. **Kyverno의 `ClusterPolicy`는 이제 돌지 않는다.** 46, 47, 61장.
7. **`metrics.k8s.io`는 1.37에서 `v1`이 됐다**(B/2026/08/27/kubernetes-v1-37-metrics-api-ga/). 다만 HPA는 1.37까지 `v1beta1`만 쓰고, 실습 클러스터의 metrics-server 0.9.2도 `v1beta1`로 등록돼 있다 [실습]. 29, 56, 59장.
8. **옛 글의 죽은 링크 둘**: `https://kubernetes.io/docs/concepts/security/supply-chain-security/`(36:21. `D/concepts/security/cloud-native-security/`나 `D/tasks/administer-cluster/verify-signed-artifacts/`로), `https://docs.sigstore.dev/cosign/overview/`(36:38. `https://docs.sigstore.dev/cosign/signing/overview/`로). 33:107의 `#bound-service-account-tokens` 앵커도 없다.
9. **다른 스터디가 옛 파일 이름으로 링크한다.** 내 묶음을 가리키는 것: security/16:70과 16:91(33-authn-authz-rbac), security/16:320(36-supplychain-runtime-security), observability/37:69(38-operator), keycloak/25:58(37-crd, 38-operator). 옛 장 전체로는 29곳이다(android-internals 6, infosec-engineer 4, keycloak 6, observability 5, security 8). 찾는 명령: `grep -rnoE 'kubernetes/[0-9]{2}-[a-z0-9-]+' --include='*.md' docs/_study | grep -v '_study/kubernetes/'`

### 기능의 상태 (1.37 기준. 근거는 FG/의 표와 [실습]의 `kubernetes_feature_enabled` 지표)
| 기능 | 상태 | 장 |
|---|---|---:|
| 인증 설정 파일(`AuthenticationConfiguration` v1), 익명 요청을 주소로 좁히기 | GA 1.34 | 43 |
| 인가 설정 파일(`AuthorizationConfiguration` v1) | GA 1.32 | 43 |
| 좁힌 신분 빌리기(`impersonate:user-info` 등) | 베타, 기본 켜짐(1.36부터) | 43 |
| kubelet API의 잘게 나눈 권한(`nodes/metrics`, `nodes/stats`, `nodes/pods`) | GA 1.36 | 43 |
| `exec`를 웹소켓으로 부를 때도 `create`를 확인 | 베타, 기본 켜짐(1.35부터). 1.38에서 GA | 43 |
| 조건이 붙는 인가(`ConditionalAuthorization`) | 1.38부터 알파 | 43 |
| 이미지 받을 때 파드의 토큰 쓰기(kubelet credential provider) | 베타, 기본 켜짐(1.34부터) | 44 |
| 노드에 이미 있는 비공개 이미지도 자격을 확인 | 베타, 기본 켜짐(1.35부터) | 44, 61 |
| 파드 인증서와 `ClusterTrustBundle` | GA 1.37 | 44, 60 |
| 사용자 네임스페이스, `procMount` / AppArmor 필드 | GA 1.36 / 필드 1.30, GA 1.31 | 45 |
| 볼륨 마운트의 `bindMountOptions`(noexec 등) | 1.37 알파 | 45 |
| seccomp 프로필을 레지스트리에서 받기 | 1.38부터 알파 | 45 |
| `ValidatingAdmissionPolicy` / `MutatingAdmissionPolicy` | GA 1.30 / GA 1.36 | 46 |
| 컨트롤 플레인의 파일로 두는 어드미션 정책 | 베타, 기본 켜짐(1.37부터) | 46 |
| 이미지 볼륨 | GA 1.36(기본 켜짐은 1.35부터) | 47 |
| KMS v2 / KMS v1 | GA 1.29 / 1.29부터 기본 꺼짐 | 47 |
| 저장 판 옮기기(`storagemigration.k8s.io/v1`) | GA 1.37 | 47, 58 |
| CRD의 느슨한 검증(ratcheting) / 필드 셀렉터 | GA 1.33 / GA 1.32 | 58 |

### 도구의 지금 판 (2026-12-24, 각 저장소의 GitHub 릴리스 쪽. CNCF 단계는 https://www.cncf.io/projects/ )
| 도구 | 판 | CNCF 단계나 덧붙임 |
|---|---|---|
| Kyverno / OPA Gatekeeper | 1.20.0(2026-11-12) / 3.24.0(12-09) | Kyverno graduated(2026-03-16), Kubernetes 1.34~1.37 지원. OPA graduated |
| cosign / policy-controller | 3.1.7(12-17) / 0.15.1(03-26) | Sigstore |
| Trivy / Trivy Operator / Grype | 0.77.0 / 0.37.0 / 0.124.0 | |
| Falco / Tetragon | 0.45.2(10-29) / 1.8.0(10-30) | Falco graduated |
| External Secrets Operator | 3.0.0(12-18) | sandbox. 가장 새 마이너 판만 지원 |
| Secrets Store CSI Driver | 1.6.2(11-05) | Kubernetes SIG |
| Kubebuilder / controller-runtime | 4.16.0(09-10) / 0.25.3(11-16) | controller-runtime 0.25가 Kubernetes 1.37과 짝 |
| Operator SDK / Java Operator SDK / kopf | 1.42.3(06-26) / 5.7.1 / 1.45.2 | Operator Framework가 incubating |
| Istio / Linkerd / Cilium | 1.32.2 / 2.20(edge-26.12.5) / 1.20.6 | 셋 다 graduated |
| Gateway API / MCS API / ClusterNetworkPolicy | 1.7.1 / 0.5.2 / 0.3.1 | 뒤의 둘은 API가 v1beta1 |
| vCluster / Capsule / Kueue | 0.38.1 / 0.16.1 / 0.21.2 | |
| Cluster API / Argo CD / Karmada / OCM | 1.15.1 / 3.6.7 / 1.19.2 / 1.4.0 | Karmada graduated(2026-09-03), OCM incubating(2026-11-04) |
| Cluster Inventory API | 0.2.0(10-14) | `ClusterProfile`이 v1alpha2 |

## 43. 인증과 RBAC
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 33:23 | 인증 모듈을 통과하지 못하면 401 | 신분증이 **틀리면** 401. **없으면** `system:anonymous`로 들어가 대개 403을 받는다 | [실습], D/reference/access-authn-authz/authentication/ |
| 33:27, 33:235 | 모든 요청이 어드미션까지 간다 | 읽는 요청은 가지 않는다 | 1절의 1 |
| 33:54 | 인증 모듈을 순서대로 시도한다 | 먼저 알아본 모듈의 답을 쓰지만 순서는 보장하지 않는다 | 같은 문서. `D/concepts/security/controlling-access/`는 "in sequence"라고 적는다(불일치) |
| 33:56~64 | kubeadm의 관리자 인증서가 `system:masters` | 1절의 4 | [실습] |
| 33:70~76 | OIDC를 `--oidc-*` 옵션으로만 | 옵션은 아직 되지만 발급자 하나만 된다. 설정 파일은 여럿, CEL 규칙, 재시작 없는 반영이 된다. 둘을 함께 적으면 API 서버가 뜨지 않는다 | 같은 문서 |
| 33:78 | IdP에서 계정을 끄면 접근도 끊긴다 | 이미 받은 `id_token`은 거둘 수 없고 만료까지 통한다. 짧게 발급한다 | 같은 문서 |
| 33:92~105 | 디플로이먼트 예 | **적용되지 않는다.** `spec.selector`와 템플릿의 라벨이 없다 | [실습] |
| 33:217 | 위험한 동사 셋 | 더 자주 주는 위험한 권한이 빠졌다(아래 표) | D/concepts/security/rbac-good-practices/ |

### 빠진 것과 살릴 것
- 빠진 것: 거절 메시지 읽는 법(누가, 무엇을, 어디서가 모두 적혀 있다), `kubectl auth whoami`, 그룹에 묶기, 기본 롤 넷의 차이, 자기 권한보다 큰 것은 못 준다는 것, `roleRef`를 바꿀 수 없다는 것.
- 빠진 것: 감사 로그(audit log). "누가 시크릿을 읽었나"에 답하는 것은 이것뿐인데 목차에도 없다. 47장 (5)에 자료를 두었다.
- 살릴 것: 인증은 "누구인가", 인가는 "해도 되는가"로 나누는 설명. RBAC에는 허용만 있고 거부가 없다는 것(33:123). 롤바인딩이 클러스터롤을 가리키는 흔한 모양(33:208).

### 쓸 사실
- 인증 방식: 클라이언트 인증서, 서비스 어카운트 토큰, JWT(OIDC), 부트스트랩 토큰, 정적 토큰 파일, 웹훅, 인증 프록시. 사용자 오브젝트는 없다. 인증서는 `CN`이 이름, `O`가 그룹이고 **폐기할 방법이 없다**(만료까지 유효) (D/reference/access-authn-authz/authentication/).
- 기본 롤 [실습]: `view`는 시크릿을 못 읽는다. `edit`는 시크릿 읽기, `pods/exec`, 서비스 어카운트 토큰 만들기까지 된다. `admin`은 거기에 롤바인딩 만들기가 더해진다. 셋 다 ResourceQuota와 네임스페이스는 못 고친다.
- 집계된 클러스터롤 [실습]: `view`, `edit`, `admin`은 라벨로 모아 만든 롤이라, CRD를 새로 만들어도 그 권한이 저절로 생기지 않는다. `rbac.authorization.k8s.io/aggregate-to-view: "true"` 라벨을 붙인 클러스터롤을 만들자 2초 안에 `view`와 `edit`가 읽게 됐다(`edit`의 만들기는 여전히 no).
- 관리자는 평소에 낮은 권한으로 일하고 필요할 때 `--as`로 빌린다(D/concepts/security/rbac-good-practices/). 1.36부터 "이 사람인 척, 이 일만"으로 좁힐 수 있다. `impersonate:user-info`와 `impersonate-on:user-info:list`를 준 계정은 파드 목록은 봤지만 같은 신분으로 파드 하나를 `get` 하자 거절됐다 [실습] (D/reference/access-authn-authz/user-impersonation/).

### 주면 안 되는 권한(D/concepts/security/rbac-good-practices/)
| 권한 | 사실상 주는 것 |
|---|---|
| `secrets`의 `get`, `list`, `watch` | 값 전부. `list`도 내용을 돌려준다 |
| 파드(와 디플로이먼트, 잡) 만들기 | 그 네임스페이스의 모든 시크릿과 모든 서비스 어카운트의 권한. 파드 보안을 걸지 않았으면 노드까지 |
| `pods/exec` | 도는 파드의 신원과 비밀값 |
| `nodes/proxy`의 `get` | 읽기 전용이 아니다. kubelet API에 닿아 감사 로그와 어드미션을 비켜 간다. 지표를 모으는 도구에는 `nodes/metrics`, `nodes/stats`를 준다(B/2026/04/24/kubernetes-v1-36-fine-grained-kubelet-authorization-ga/) |
| `serviceaccounts/token`의 `create` | 그 계정이 되는 것 |
| `escalate`, `bind`, `impersonate` | 자기보다 큰 권한 |
| PV 만들기, 웹훅 설정, CSR 승인, 네임스페이스 고치기 | 노드의 디스크, 모든 오브젝트의 내용, 아무 이름의 인증서, 파드 보안 라벨 풀기 |

### 실습
(1) `pods`와 `pods/log`를 읽는 롤 `pod-reader`를 만들어 사용자 `sora`에게 묶었다. 지침에서 소라는 운영 담당이니 본문은 개발자 계정으로 바꾼다.
```text
$ kubectl --as=sora -n r-e delete pod web
Error from server (Forbidden): pods "web" is forbidden: User "sora" cannot delete resource "pods" in API group "" in the namespace "r-e"
$ kubectl --as=sora get pods -A
Error from server (Forbidden): pods is forbidden: User "sora" cannot list resource "pods" in API group "" at the cluster scope
$ kubectl --as=sora -n r-e exec web -- id
error: unable to upgrade connection: pods "web" is forbidden: User "sora" cannot create resource "pods/exec" in API group "" in the namespace "r-e"
```
(2) 그룹에 `edit`를 묶고(`kubectl create rolebinding farm-dev-edit --clusterrole=edit --group=farm-dev`) `--as=dev --as-group=farm-dev`로 물었다. 디플로이먼트 만들기 yes, 시크릿 읽기 yes, 롤바인딩 만들기 no, 다른 네임스페이스 no, 노드 보기 no. `--as=dev`만 적으면 디플로이먼트 만들기도 no다(그룹이 따라오지 않는다).

(3) **`auth can-i`의 함정.** `pods/exec`만 준 사용자로 물었다. 실제로 `kubectl exec`를 하려면 `pods`의 `get`도 있어야 한다(먼저 파드를 읽는다).
```text
$ kubectl auth can-i create pods/exec --as=minho -n r-e
no                         # exec라는 이름의 파드를 만들 수 있느냐고 물은 것
$ kubectl auth can-i create pods --subresource=exec --as=minho -n r-e
yes
```
(4) 자기에게 없는 권한은 나눠 주지 못한다. 롤을 만들 수 있지만 시크릿 권한이 없는 사용자로 시켰다. `roleRef`를 고치면 `roleRef: Invalid value: …: field is immutable`이 나온다(지우고 다시 만든다).
```text
$ kubectl -n r-e --as=yuna create role too-much --verb=get --resource=secrets
Error from server (Forbidden): roles.rbac.authorization.k8s.io "too-much" is forbidden: user "yuna" (groups=["system:authenticated"]) is attempting to grant RBAC permissions not currently held:
{APIGroups:[""], Resources:["secrets"], Verbs:["get"]}
```
(5) 신분증 없이 파드 목록을 부르면 403(`User "system:anonymous" cannot list resource "pods"`), 틀린 토큰이면 401이고 `/livez`도 401이다. 기본 클러스터에서 익명으로 되는 것은 `/healthz`, `/livez`, `/readyz`, `/version`과 `kube-public`의 `cluster-info`다(kubeadm join이 읽는다). `AuthenticationConfiguration`의 `anonymous.conditions`에 `/livez`, `/readyz`, `/healthz`만 적자 `/version`과 `/api`가 403이 아니라 401이 됐다.

(6) `kubectl auth whoami`:
```text
ATTRIBUTE                                           VALUE
Username                                            kubernetes-admin
Groups                                              [kubeadm:cluster-admins system:authenticated]
Extra: authentication.kubernetes.io/credential-id   [X509SHA256=a7e29a54…]
```

## 44. 서비스 어카운트
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 33:107 | 단명 토큰이 자동 갱신되며 만료된다 | 파일은 한 시간 주기로 바뀌지만, 자동으로 넣어 준 토큰의 `exp`는 **1년 뒤**다. 옛 클라이언트를 위한 `--service-account-extend-token-expiration`이 기본으로 켜져 있다. EKS는 90일 | [실습], https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html |
| 33:107 | 영구 시크릿 토큰은 과거 이야기 | 저절로 만들지 않을 뿐(1.24부터) 손으로 만들면 지금도 만료 없는 토큰이 나온다 | [실습], D/reference/access-authn-authz/service-accounts-admin/ |

### 빠진 것
- 토큰의 진짜 안전장치는 만료가 아니라 **묶임**이다. 파드가 지워지면 만료 전이라도 거절된다.
- 투영된 볼륨에 무엇이 들어 있나(token, ca.crt, namespace), 받는 쪽을 적은 토큰(audience), 권한이 하나도 없는 `default` 계정, 이미지 받기에 토큰을 쓰는 길, 클라우드 연합.
- 앱은 토큰 파일을 켜질 때 한 번만 읽으면 안 된다. 공식 문서는 5분마다 다시 읽는 정도면 된다고 적는다(D/tasks/configure-pod-container/configure-service-account/).

### 쓸 사실
- 규칙: 파드에 `serviceAccountName`이 없으면 `default`. 없는 계정을 적으면 파드가 거절된다(`error looking up service account`). 도는 파드의 계정은 바꿀 수 없다. `automountServiceAccountToken`은 계정과 파드 양쪽에 적을 수 있고 파드가 이긴다 [실습].
- kubelet은 토큰이 수명의 80%를 넘거나 24시간이 지나면 새로 받는다(같은 문서). `kubectl create token`의 기본은 1시간, 가장 짧게는 10분(`may not specify a duration less than 10 minutes`) [실습].
- 이름: `system:serviceaccount:{네임스페이스}:{이름}`. 그룹: `system:serviceaccounts`, `system:serviceaccounts:{네임스페이스}`, `system:authenticated`.
- 묶인 파드가 없어지면 그 토큰은 바로 거절된다. 파드가 지워지는 중에 오래 머물면 삭제를 시작한 때에서 60초가 지나면 거절된다(D/reference/access-authn-authz/service-accounts-admin/). 바깥 시스템이 서명만 확인하면 지워진 파드의 토큰도 만료까지 통한다. 확실히 하려면 TokenReview로 묻는다(D/concepts/security/service-accounts/).
- 클라우드: EKS는 Pod Identity(권장)와 IRSA 둘이다. Pod Identity는 OIDC 공급자 등록이 필요 없고 EKS에서만 된다(위 AWS 문서). GKE는 Workload Identity Federation(https://docs.cloud.google.com/kubernetes-engine/docs/concepts/workload-identity), AKS는 Workload ID(https://learn.microsoft.com/en-us/azure/aks/workload-identity-overview). 모두 "클러스터가 서명한 토큰을 클라우드의 짧은 자격 증명과 바꾼다"는 같은 원리다.
- 이미지 받기: `imagePullSecrets` 대신 파드의 토큰을 레지스트리 자격 증명과 바꾸는 플러그인을 kubelet에 둘 수 있다(베타. D/tasks/administer-cluster/kubelet-credential-provider/).
- 1.37에서 파드 인증서가 GA가 됐다. 토큰은 보여 주면 남이 되쓸 수 있지만 인증서는 개인 키를 내보이지 않는다. 서명하는 컨트롤러는 따로 깔아야 한다(B/2026/08/28/kubernetes-v1-37-pod-certificates-and-cluster-trust-bundles/). 한 문장이면 된다.

### 실습
(1) 파드에 들어온 토큰을 풀어 본 모습(서명은 버리고 가운데 칸만, uid와 jti는 뺐다). `exp - iat`은 31,536,000초(1년), `warnafter - iat`은 3,607초다. 매니페스트에는 `expirationSeconds: 3607`로 적혀 있다.
```json
{ "aud": ["https://kubernetes.default.svc.cluster.local"], "iss": "https://kubernetes.default.svc.cluster.local",
  "iat": 1798076127, "exp": 1829612127,
  "kubernetes.io": { "namespace": "r-e", "node": {"name": "saessak-worker"}, "pod": {"name": "loose"},
    "serviceaccount": {"name": "default"}, "warnafter": 1798079734 },
  "sub": "system:serviceaccount:r-e:default" }
```
(2) 묶임: 그 토큰으로 밖에서 API를 부르면 403(누구인지는 안다). 파드를 지우고 11초 뒤에 부르니 401(더는 모른다). 5초 뒤까지는 403이었다.

(3) 바뀌는 파일: `expirationSeconds: 600`인 토큰의 해시를 5초마다 찍었다. 01:38:23, 01:47:04, 01:55:13에 바뀌었다(약 8분 = 600초의 80%).

(4) 배치가 잡 목록을 보는 이야기(44장 1절에 그대로 쓸 수 있다). `registry.k8s.io/kubectl:v1.37.0`(19.5MB)을 `args: ["get","jobs"]`로 띄우면 파드의 계정으로 API를 부른다.
```text
# 롤이 없을 때
Error from server (Forbidden): jobs.batch is forbidden: User "system:serviceaccount:r-e:field-stats" cannot list resource "jobs" in API group "batch" in the namespace "r-e"
# kubectl create role job-reader --verb=get,list --resource=jobs.batch 와 롤바인딩 뒤
NAME   STATUS     COMPLETIONS   DURATION   AGE
demo   Complete   1/1           7s         21s
# automountServiceAccountToken: false (마지막 줄)
The connection to the server localhost:8080 was refused - did you specify the right host or port?
```
(5) 옛 방식의 시크릿 토큰(`type: kubernetes.io/service-account-token`)을 손으로 만들면 `iss`가 `kubernetes/serviceaccount`이고 `exp`가 없다. 시크릿을 지우고 12초 뒤에 부르니 401이었다.

## 45. 파드를 단단하게
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 35:92, 35:100 | `NET_BIND_SERVICE`를 다시 더한다 | 1절의 3 | [실습] |
| 35:106~117 | seccomp를 켜면 좋다 | 기본이 꺼져 있다는 말이 없다(1절의 2) | [실습] |
| 35:140~157 | AppArmor는 1.30부터 필드 | 맞다. 다만 노드가 지원하지 않으면 파드가 `AppArmor` 상태로 **거절된다**. kind가 그렇다 | [실습] |
| 35 전체 | | 사용자 네임스페이스가 없다(1.36 GA) | D/concepts/workloads/pods/user-namespaces/ |
| 35:36~66 | 네임스페이스 라벨만 | 이미 도는 파드는 그대로 돈다. 디플로이먼트는 만들어지고 파드가 막힌다. 미리 묻는 법이 있다 | [실습] |

살릴 것: 경고와 기록부터 켜고 막기로 올리는 순서(35:58), 층을 겹쳐 막는다는 결론(35:172). 보안 16장 4절이 같은 순서를 새싹농장 이야기로 이미 풀었으니 45장은 **안에서 확인하는 명령**에 집중하고 링크한다.

### 쓸 사실
- 컨테이너의 root는 노드의 root와 같은 번호(0)다. 다만 권한 조각을 41개 중 14개만 받는다(`a80425fb`): CHOWN, DAC_OVERRIDE, FOWNER, FSETID, KILL, SETGID, SETUID, SETPCAP, NET_BIND_SERVICE, NET_RAW, SYS_CHROOT, MKNOD, AUDIT_WRITE, SETFCAP.
- `baseline`이 막는 것: 호스트 네임스페이스, `privileged`, hostPath, hostPort, 위 목록(NET_RAW 제외) 밖의 권한 조각 더하기, seccomp `Unconfined`, 프로브와 훅의 `host`(1.34부터). `restricted`가 더 요구하는 것: `runAsNonRoot: true`, `allowPrivilegeEscalation: false`, `drop: ["ALL"]`, seccomp 적기, 볼륨 종류 제한. `readOnlyRootFilesystem`은 조건이 아니다(D/concepts/security/pod-security-standards/).
- 라벨이 없는 네임스페이스는 `privileged`다. 클러스터 전체의 기본값은 API 서버의 `AdmissionConfiguration`으로 정한다(D/tasks/configure-pod-container/enforce-standards-admission-controller/). `enforce`만 걸어도 `warn`이 같은 수준으로 따라온다 [실습].
- `runAsNonRoot`는 숫자 UID만 확인한다. Dockerfile의 `USER nobody`처럼 이름이면 뜨지 않는다. farm-api는 `USER 10001`이라 통과한다(그룹은 0으로 남아 `runAsGroup`도 적을 만하다) [실습].
- 사용자 네임스페이스: `hostUsers: false` 한 줄. 커널 6.3 이상, containerd 2.0 이상, runc 1.2 이상. 호스트 네트워크와 함께 못 쓰고 NFS 볼륨이 안 된다. 켜면 파드 보안이 `runAsNonRoot`와 `runAsUser`를 묻지 않는다. `procMount: Unmasked`는 `hostUsers: false`일 때만 받아 준다.
- 1.38부터 `restricted`가 컨테이너에 cgroup 쓰기를 주는 새 필드도 막는다.

### 실습
(1) 한 칸씩 켜고 `/proc/1/status`를 읽는다(busybox:1.37). CapEff는 지금 쓰는 권한 조각, CapBnd는 얻을 수 있는 천장이다.

| 켠 것 | UID | CapEff | CapBnd | NoNewPrivs | Seccomp |
|---|---:|---|---|---:|---:|
| 아무것도 안 적음 | 0 | a80425fb | a80425fb | 0 | 0 |
| `runAsUser: 10001` | 10001 | 0 | a80425fb | 0 | 0 |
| 더해서 `drop: ["ALL"]` | 10001 | 0 | 0 | 0 | 0 |
| 더해서 `allowPrivilegeEscalation: false` | 10001 | 0 | 0 | 1 | 0 |
| 더해서 `seccompProfile: RuntimeDefault` | 10001 | 0 | 0 | 1 | 2 |

`readOnlyRootFilesystem: true`면 `touch /etc/x`가 `Read-only file system`으로 막히고, `emptyDir`를 붙인 `/tmp`는 써진다.

(2) 흔히 겪는 실패. `nginx:1.29-alpine`은 `runAsUser: 101`과 `/var/cache/nginx`, `/run`에 `emptyDir`를 주면 `restricted`의 칸을 모두 채운 채 80 포트로 돈다. farm-web에 그대로 쓸 수 있다.
```text
CreateContainerConfigError | container has runAsNonRoot and image will run as root
CreateContainerConfigError | container has runAsNonRoot and image has non-numeric user (nobody), cannot verify user is non-root
nginx + readOnlyRootFilesystem:  mkdir() "/var/cache/nginx/client_temp" failed (30: Read-only file system)
nginx + drop ALL (root):         chown("/var/cache/nginx/client_temp", 101) failed (1: Operation not permitted)
```
(3) 미리 묻고, 걸고, 거절당하기:
```text
$ kubectl label --dry-run=server --overwrite ns r-e pod-security.kubernetes.io/enforce=restricted
Warning: existing pods in namespace "r-e" violate the new PodSecurity enforce level "restricted:latest"
Warning: web: allowPrivilegeEscalation != false, unrestricted capabilities, runAsNonRoot != true, seccompProfile
$ kubectl apply -f plain.yaml
Error from server (Forbidden): … pods "plain" is forbidden: violates PodSecurity "restricted:v1.37": allowPrivilegeEscalation != false (container "app" must set securityContext.allowPrivilegeEscalation=false), unrestricted capabilities (…drop=["ALL"]), runAsNonRoot != true (…), seccompProfile (… "RuntimeDefault" or "Localhost")
$ kubectl create deployment quiet --image=busybox:1.37 -- sleep 100      # 경고만 나오고 만들어진다
$ kubectl get deploy quiet
quiet   0/1     0            0           3s
$ kubectl get events --field-selector reason=FailedCreate   → Error creating: pods "quiet-…" is forbidden: violates PodSecurity …
```
`baseline`에서 `hostNetwork`, `hostPID`, `privileged`, hostPath를 쓴 파드는 네 가지가 한 줄에 나온다: `host namespaces (hostNetwork=true, hostPID=true), hostPath volumes (volume "h"), privileged (…)`.

(4) `restricted` 네임스페이스에서는 `kubectl debug`도 거절된다. `--profile=restricted`를 붙이면 된다(57장에도 알릴 것).

(5) 사용자 네임스페이스는 **실습 클러스터에서 돌지 않는다.** 노드의 `status.runtimeHandlers`는 `userNamespaces: true`라고 하지만, kind의 노드가 컨테이너라서 파드가 `ContainerCreating`에 머문다(`error mounting "sysfs" to rootfs at "/sys" … operation not permitted`). 대신 노드에서 원리를 보일 수 있다. AppArmor는 도커로 보인다(`docker run --rm alpine:3 cat /proc/1/attr/current` → `docker-default (enforce)`).
```text
$ docker exec saessak-worker bash -c 'unshare --user --map-users=0:200000:65536 --map-groups=0:200000:65536 --setuid 0 --setgid 0 bash -c "id; cat /proc/self/uid_map; touch /etc/x; sleep 7"'
uid=0(root) gid=0(root) groups=0(root)
         0     200000      65536
touch: cannot touch '/etc/x': Permission denied
$ docker exec saessak-worker bash -c 'grep Uid /proc/$(pgrep -xf "sleep 7")/status'      # 그 사이 다른 창에서
Uid:	200000	200000	200000	200000
```

## 46. 어드미션
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 34:115~136 | Kyverno `ClusterPolicy`, `validationFailureAction` | **1.20(2026-11)에서 실행이 사라졌다.** 만들거나 고치는 것도 막힌다. CRD는 1.21에서 없어진다. `ValidatingPolicy`(`policies.kyverno.io/v1`, CEL)로 쓴다 | [실습], https://kyverno.io/blog/2026/11/12/announcing-kyverno-release-1.20 |
| 34:115 | validate, mutate, generate | 종류가 나뉘었다: `ValidatingPolicy`, `MutatingPolicy`, `GeneratingPolicy`, `ImageValidatingPolicy`, `DeletingPolicy`(와 네임스페이스용) | 같은 글 |
| 34:138 | 표현력이 필요하면 Gatekeeper(Rego), 쉬우면 Kyverno | 둘 다 CEL을 쓰고 둘 다 내장 `ValidatingAdmissionPolicy`를 만들어 줄 수 있다. 가르는 기준은 이미 쓰는 Rego 정책이 있나, 만들기와 고치기와 서명 확인이 필요한가다 | https://open-policy-agent.github.io/gatekeeper/website/docs/validating-admission-policy , https://kyverno.io/docs/policy-types/validating-policy/ |
| 34:179~187 | 내장 정책은 검증만 된다 | `MutatingAdmissionPolicy`가 1.36에서 GA. 기본값 채우기, 라벨 붙이기는 웹훅 없이 된다 | D/reference/access-authn-authz/mutating-admission-policy/ |
| 34:42~47 | 내장 컨트롤러 여섯 | 기본으로 25개가 켜진다(아래) | [실습] |
| 39:118~134 | 라벨을 더하는 웹훅의 JSON Patch 예 | 라벨이 하나도 없는 파드에서 실패한다. `add`는 부모(`/metadata/labels`)가 있어야 한다 | RFC 6902 |

살릴 것: 고치기가 먼저, 확인하기가 나중인 까닭(34:36). `failurePolicy`의 두 갈래(39:184~185), 웹훅이 자기 파드를 막아 되살아나지 못하는 이야기(39:198), 웹훅의 범위를 좁히라는 표(39:202~208). 옛 34와 39가 웹훅을 두 번 설명하니 46장으로 합친다.

### 쓸 사실
- 순서: 내장 고치기 → `MutatingAdmissionPolicy` → 고치는 웹훅 → 스키마 검사 → `ValidatingAdmissionPolicy` → 확인하는 웹훅 → ResourceQuota.
- 1.37에서 기본으로 켜진 25개(`kube-apiserver --help`) [실습]: NamespaceLifecycle, LimitRanger, ServiceAccount, TaintNodesByCondition, PodSecurity, Priority, DefaultTolerationSeconds, DefaultStorageClass, StorageObjectInUseProtection, PodGroupProtection, PersistentVolumeClaimResize, RuntimeClass, CertificateApproval, CertificateSigning, ClusterTrustBundleAttest, CertificateSubjectRestriction, DefaultIngressClass, PodTopologyLabels, NodeDeclaredFeatureValidator, PodResizeValidator, MutatingAdmissionPolicy, MutatingAdmissionWebhook, ValidatingAdmissionPolicy, ValidatingAdmissionWebhook, ResourceQuota. 문서의 목록은 20개다(불일치). kubeadm은 NodeRestriction을 더 켠다.
- 웹훅의 기본값 [실습]: `failurePolicy: Fail`, `timeoutSeconds: 10`(1~30), `matchPolicy: Equivalent`, 셀렉터 없음(모든 네임스페이스).
- 정책은 묶기(Binding)가 있어야 산다. `validationActions`는 `Deny`, `Warn`, `Audit`. CEL의 없는 칸 다루기: `object.metadata.?labels.orValue({})`.
- 1.37부터 정책을 컨트롤 플레인의 파일로도 둘 수 있다. API로 보이지도 지워지지도 않아 관리자 실수를 막는다. 이름이 `.static.k8s.io`로 끝나야 한다(D/reference/access-authn-authz/manifest-admission-control/). 파일로 둔 "이 네임스페이스는 못 지운다" 정책이 `system:masters`의 `kubectl delete ns`도 막았고 `kubectl get validatingadmissionpolicies`에는 나오지 않았다 [실습].

### 실습
(1) 라벨이 없으면 거절. 매니페스트의 핵심(이름은 본문용으로 줄였다):
```yaml
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicy
metadata: {name: require-team}
spec:
  matchConstraints:
    resourceRules:
    - {apiGroups: ["apps"], apiVersions: ["v1"], operations: ["CREATE", "UPDATE"], resources: ["deployments"]}
  validations:
  - expression: "'team' in object.metadata.?labels.orValue({})"
    messageExpression: "'Deployment ' + object.metadata.name + '에 team 라벨이 없습니다'"
---
apiVersion: admissionregistration.k8s.io/v1
kind: ValidatingAdmissionPolicyBinding
metadata: {name: require-team}
spec:
  policyName: require-team
  validationActions: ["Deny"]
  matchResources: {namespaceSelector: {matchLabels: {kubernetes.io/metadata.name: farm}}}
```
```text
$ kubectl create deployment farm-api --image=farm-api:1.0
error: failed to create deployment: deployments.apps "farm-api" is forbidden: ValidatingAdmissionPolicy 'r-e-require-team' with binding 'r-e-require-team' denied request: Deployment farm-api에 team 라벨이 없습니다
```
이미 있는 디플로이먼트에서 라벨을 떼는 것(`kubectl label … team-`)도 막힌다. `["Warn","Audit"]`로 바꾸면 만들어지면서 `Warning: Validation failed for ValidatingAdmissionPolicy …`가 나온다. 필드 이름을 틀리면(`replcas`) 만들어지기는 하고 `status.typeChecking.expressionWarnings`에 `undefined field`가 적힌다. 만든 직후에는 아직 걸리지 않을 수 있어 실습에서는 3초를 기다렸다.

(2) 고치기: `seccompProfile`을 적지 않은 파드에 `RuntimeDefault`를 채우는 `MutatingAdmissionPolicy`를 걸었다. 파드의 `spec.securityContext`에 값이 생겼고 안에서 `Seccomp: 2`가 됐다. 1절의 2와 잇기 좋은 예다. 핵심은 `matchConditions`에 `!has(object.spec.securityContext) || !has(object.spec.securityContext.seccompProfile)`, `patchType: ApplyConfiguration`에 `Object{spec: Object.spec{securityContext: Object.spec.securityContext{seccompProfile: Object.spec.securityContext.seccompProfile{type: "RuntimeDefault"}}}}`.

(3) 웹훅 서버가 죽으면(내 네임스페이스로 좁혀 컨피그맵을 만들어 봤다). `Ignore`도 느려지는 것은 막지 못한다. 파드를 막는 웹훅이면 디플로이먼트는 만들어지고 파드가 안 생기며, 까닭은 레플리카셋의 `FailedCreate` 이벤트에 있다.

| 서버 | `Fail` | `Ignore` |
|---|---|---|
| 파드가 없다 | 바로 거절: `failed calling webhook … connect: connection refused` | 바로 만들어진다 |
| 답이 없다(`timeoutSeconds: 5`) | 5초 뒤 거절: `context deadline exceeded` | **5초 기다린 뒤** 만들어진다 |

(4) Kyverno 1.20.0의 CLI로 옛 34:117의 정책을 넣으면 아래처럼 멈춘다. 새 문법은 (1)과 거의 같다. `apiVersion: policies.kyverno.io/v1`, `kind: ValidatingPolicy`, `spec.validationActions: ["Deny"]`(묶기가 따로 없다). 같은 CLI에서 라벨이 없는 디플로이먼트는 `fail: 1`, 있는 것은 `pass: 1`이 나왔다.
```text
Error: … kyverno.io/v1 ClusterPolicy: Kyverno v1.20 removed execution of legacy kyverno.io policy types and no longer accepts create or update requests for them …
```

## 47. 이미지와 비밀값 지키기
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 36:40~47 | `cosign sign --key …`이면 끝 | cosign 3은 열쇠가 있어도 공개 Sigstore의 설정을 받아 오고, 기본대로면 **공개 투명성 로그에 기록을 남긴다.** 사내 이미지의 명령은 아래 (1) | [실습], https://github.com/sigstore/cosign/blob/main/CHANGELOG.md (v3.0.0) |
| 36:53~76 | Kyverno `verifyImages` | `ImageValidatingPolicy` | 46장의 표 |
| 36:103~117 | `aescbc`로 암호화 | 1절의 5. 직접 연다면 `secretbox`, 되도록 KMS v2 | D/tasks/administer-cluster/encrypt-data/ |
| 36:119 | `identity`를 첫 줄에 두고 순서를 바꿔 간다 | 첫 줄이 `identity`면 암호화가 꺼진 것이다. 암호화를 첫 줄, `identity`를 끝에 두고, 있던 시크릿을 모두 다시 쓴다 | [실습], 같은 문서 |
| 36:119 | `get … \| kubectl replace -f -`로 다시 쓴다 | 지금도 되지만 1.37부터 `StorageVersionMigration` 오브젝트가 대신한다 | B/2026/08/31/kubernetes-v1-37-storage-version-migration-ga/ |
| 36:123~131 | 쓸 때마다 KMS에 묻는 그림 | KMS v2는 씨앗 하나를 KMS로 감싸 두고 쓸 때마다 그 씨앗에서 일회용 열쇠를 뽑는다. 씨앗은 KMS의 열쇠가 바뀔 때 바뀐다. 켜질 때는 풀어 달라는 요청이 몰릴 수 있다 | D/tasks/administer-cluster/kms-provider/ |
| 36:145~155 | Falco 규칙(WARNING) | 지금 기본 규칙은 조건이 더 많고 우선순위가 NOTICE다 | https://github.com/falcosecurity/rules |

살릴 것: 무결성과 취약점을 두 축으로 나누는 설명(36:23), 스캔은 한 번으로 끝나지 않는다는 것(36:88), 막는 것과 알아채는 것의 구분(36:157). 보안 스터디 13장 1절이 Trivy 사고(2026-03)를, 12장 5절이 출처 증명을 이미 풀었다. 47장은 "점검 도구도 다이제스트로 고정한다"는 한 문장과 링크로 끝낸다. 사고의 근거는 `.claude/study/security/facts-code-cloud.md` 13장 절과 https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23 .

### 쓸 사실과 실습
(1) 서명 확인. 쿠버네티스가 내는 이미지로 바로 해 볼 수 있다(D/tasks/administer-cluster/verify-signed-artifacts/) [실습]. "누가 서명했나"를 함께 적지 않으면 뜻이 없다는 것이 요점이다.
```text
$ cosign verify registry.k8s.io/pause:3.10 --certificate-identity krel-trust@k8s-releng-prod.iam.gserviceaccount.com --certificate-oidc-issuer https://accounts.google.com
Verification for registry.k8s.io/pause:3.10 --
  - The cosign claims were validated
  - Existence of the claims in the transparency log was verified offline
  - The code-signing certificate was verified using trusted certificate authority certificates
$ … --certificate-identity someone@saessak.example …
Error: no matching signatures: none of the expected identities matched what was in the certificate, got subjects [krel-trust@k8s-releng-prod.iam.gserviceaccount.com] …
$ cosign verify docker.io/library/busybox:1.37 …
Error: no signatures found
```
사내 이미지를 열쇠로, 바깥 서비스 없이 서명하고 확인하기(바깥이 막힌 네트워크에서 farm-api로 확인):
```text
$ cosign generate-key-pair
$ cosign signing-config create --out private-signing.json          # 바깥 서비스를 하나도 적지 않은 설정
$ cosign sign --key cosign.key --signing-config private-signing.json -y {이미지}@{다이제스트}
$ cosign verify --key cosign.pub --rekor-threshold=0 {이미지}@{다이제스트}
WARNING: Skipping tlog verification is an insecure practice …
  - The signatures were verified against the specified public key
```
`--signing-config` 없이 서명하면 `error getting signing config from TUF`로, `--rekor-threshold=0` 없이 확인해도 공개 저장소에 닿지 못해 실패한다. 다른 열쇠로 확인하면 `no matching attestations`. `--insecure-ignore-tlog`는 폐기 경고가 나온다. **저장소 main의 문서에 보이는 `--no-signing-config`는 3.1.7에 없다**(`unknown flag`). 태그로 서명하면 다른 이미지를 서명할 수 있다고 경고한다. 서명은 이미지 옆에 OCI 참조로 붙고, 참조 API가 없는 레지스트리(registry:3)에는 `sha256-{다이제스트}` 태그가 생긴다. 쿠버네티스가 스스로 서명을 확인하지는 않는다. 강제하려면 46장의 도구나 policy-controller가 있어야 한다.

(2) 스캔. farm-api:1.0을 Trivy 0.77.0으로 봤다 [실습]. `--severity HIGH,CRITICAL --exit-code 1`이면 종료 코드 1, `CRITICAL`만이면 0이다. 다섯 건 모두 고친 판이 있다(Status `fixed`). 우리가 쓰지 않는 busybox의 wget 구멍까지 나온다: 숫자가 아니라 "고친 판이 있나, 우리가 그 기능을 쓰나"로 읽는다. 내려받는 DB는 148MB, 풀면 1.8GB다.
```text
farm.tar (alpine 3.25.1)      Total: 4 (HIGH: 4, CRITICAL: 0)   busybox 1.38.0-r9 → 1.38.0-r12, sqlite-libs 3.54.1-r0 → 3.54.1-r1
Python (python-pkg)           Total: 1 (HIGH: 1, CRITICAL: 0)   setuptools 70.3.0 → 78.1.1
```
(3) etcd 속의 시크릿 [실습]. `kubectl -n kube-system exec etcd-saessak-control-plane -- etcdctl --cacert=/etc/kubernetes/pki/etcd/ca.crt --cert=/etc/kubernetes/pki/etcd/server.crt --key=/etc/kubernetes/pki/etcd/server.key get /registry/secrets/r-e/db-login | hexdump -C`로 보면 base64도 아닌 원래 글자가 보인다. 따로 띄운 API 서버에서 `secretbox`를 켜자 설정 파일은 재시작 없이 다시 읽혔고(`--encryption-provider-config-automatic-reload`, 45초 안), **있던 시크릿은 그대로 평문**이고 새로 쓴 것만 아래 둘째 덩어리처럼 바뀌었다. 모두 다시 쓰자 옛것도 바뀌었고 `kubectl get secret`은 똑같이 읽혔다.
```text
000000f0  72 64 12 09 66 61 72 6d  2d 31 32 33 34 1a 06 4f  |rd..farm-1234..O|      # 켜기 전
00000000  6b 38 73 3a 65 6e 63 3a  73 65 63 72 65 74 62 6f  |k8s:enc:secretbo|      # 켠 뒤 새로 쓴 것
00000010  78 3a 76 31 3a 6b 65 79  31 3a b0 b7 c1 eb f6 9e  |x:v1:key1:......|
```
열쇠를 설정에서 빼면 API 서버가 준비되지 않고(`/readyz` 500) 읽기가 `data from the storage is not transformable … no matching prefix found`로 실패한다. **열쇠를 잃으면 etcd 백업도 쓸모없다.** 열쇠는 백업과 다른 곳에 따로 보관한다(50장과 맞출 것). 풀 수 없게 된 오브젝트를 API로 지우는 기능(`AllowUnsafeMalformedObjectDeletion`)은 1.37부터 베타로 켜져 있지만 되살려 주지는 않는다. 이 암호화가 막는 것은 etcd의 파일과 백업을 가져간 사람이다. API로 읽을 권한이 있는 사람과, 열쇠 파일이 있는 컨트롤 플레인에 들어온 사람은 막지 못한다. EKS는 1.28부터 모든 API 자료를 KMS v2로 저절로 암호화한다(https://docs.aws.amazon.com/eks/latest/userguide/envelope-encryption.html).

(4) 바깥 저장소(https://external-secrets.io/latest/introduction/overview/ , https://external-secrets.io/latest/introduction/stability-support/ , https://secrets-store-csi-driver.sigs.k8s.io/ )

| | External Secrets Operator | Secrets Store CSI Driver |
|---|---|---|
| 하는 일 | 바깥 값을 읽어 쿠버네티스 시크릿을 만들고 주기로 맞춘다 | 파드에 볼륨으로 바로 넣는다 |
| etcd에 남나 | 남는다((3)이 여전히 필요하다) | 남지 않는다. 시크릿으로도 만들게 하면 남는다(알파) |
| 환경 변수로 | 그대로 된다 | 시크릿으로 맞춰야 된다 |
| 오브젝트 | `SecretStore`, `ExternalSecret`(`external-secrets.io/v1`. v1beta1은 3.0에서 사라졌다) | `SecretProviderClass` |
| 알아 둘 것 | 새 마이너 판이 나오면 앞 판의 지원이 바로 끝난다 | 핵심은 안정, 값 자동 교체는 알파 |

(5) 지켜보기. 누가 했나는 감사 로그, 컨테이너 안에서 무슨 일이 있나는 Falco나 Tetragon이다.
- kubeadm 클러스터는 감사 로그가 꺼져 있다. `--audit-policy-file`과 `--audit-log-path`를 주면 아래 같은 줄이 남는다(칸을 골라 옮겼다) [실습]. 시크릿은 내용까지 적히지 않게 `Metadata` 수준으로 둔다.
```json
{"level":"Metadata","verb":"get","user":{"username":"sora","groups":["farm-dev","system:authenticated"]},
 "objectRef":{"resource":"secrets","namespace":"farm","name":"db-login"},"responseStatus":{"reason":"Forbidden","code":403},
 "annotations":{"authorization.k8s.io/decision":"forbid"}}
```
- Falco는 커널의 이벤트를 보고 규칙에 맞으면 알린다. 드라이버는 modern eBPF(기본)와 커널 모듈 둘이고 옛 eBPF 프로브는 빠졌다(https://falco.org/docs/concepts/event-sources/kernel/). Tetragon은 알리는 데 그치지 않고 커널에서 호출을 거절하거나 프로세스를 끝낼 수 있다(https://tetragon.io/docs/concepts/enforcement/).

(6) 이미지 볼륨: 이미지를 읽기 전용 볼륨으로 붙인다. 모델이나 정적 파일을 앱 이미지와 따로 내보낼 때 쓴다. `volumes: [{name: assets, image: {reference: "farm-api:1.0"}}]`로 `/assets/app/app.py`가 보였고 `touch`는 `Read-only file system`이었다. `restricted`에서도 된다 [실습]. 4장이나 39장에서 한 문장이면 된다.

## 58. CRD
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 37:130 | `additionalProperties: false`로 모르는 필드를 금지 | `properties`와 함께 쓰면 CRD가 거절된다(`mutual exclusive`). 모르는 칸은 기본으로 버려지고, kubectl이 엄격한 검사로 거절해 준다 | [실습] |
| 37:197 | 저장 판을 바꾼 뒤 손으로 다시 쓰고 `storedVersions`를 정리 | 1.37부터 `StorageVersionMigration` 하나로 끝나고 `storedVersions`도 저절로 정리된다 | [실습] |
| 37:269 | 수만 개 단위까지 적당 | 공식 문서는 오브젝트 하나가 몇 kB를 넘거나 **수천 개**를 넘게 담는 것을 "선언형 API가 아닐 수 있다는 신호"로 든다 | D/concepts/extend-kubernetes/api-extension/custom-resources/ |

살릴 것: "CRD만으로는 아무 일도 일어나지 않는다"(37:88), 만들기 전에 묻는 세 질문(37:273~281), cert-manager의 `Certificate`처럼 이미 쓰고 있는 CRD 이야기(37:283).

### 돌려 본 CRD (본문에서는 그룹을 `saessak.example`로. 59장 코드의 주소와 롤의 그룹도 함께 바꾼다)
```yaml
apiVersion: apiextensions.k8s.io/v1
kind: CustomResourceDefinition
metadata: {name: fieldreports.r-e.saessak.example}    # {복수형}.{그룹}
spec:
  group: r-e.saessak.example
  scope: Namespaced
  names: {plural: fieldreports, singular: fieldreport, kind: FieldReport, shortNames: [fr]}
  versions:
  - name: v1
    served: true
    storage: true
    schema:
      openAPIV3Schema:
        type: object
        required: [spec]
        properties:
          spec:
            type: object
            required: [field]
            properties:
              field: {type: string, minLength: 1, maxLength: 40, description: 보고서를 만들 밭의 이름}
              days: {type: integer, minimum: 1, maximum: 31, default: 7, description: 며칠치를 모을지}
              format: {type: string, enum: [text, csv], default: text}
            x-kubernetes-validations:
            - rule: "self.format != 'csv' || self.days <= 7"
              message: csv 보고서는 7일치까지만 만들 수 있습니다
            - rule: "self.field == oldSelf.field"             # 고칠 때만 본다
              message: field는 바꿀 수 없습니다. 보고서를 새로 만드세요
          status:
            type: object
            properties: {phase: {type: string}, job: {type: string}, observedGeneration: {type: integer, format: int64}}
    subresources: {status: {}}
    additionalPrinterColumns:
    - {name: Field, type: string, jsonPath: .spec.field}
    - {name: Days, type: integer, jsonPath: .spec.days}
    - {name: Phase, type: string, jsonPath: .status.phase}
    - {name: Age, type: date, jsonPath: .metadata.creationTimestamp}
```

### 실습
(1) 전과 후: `error: the server doesn't have a resource type "fieldreports"` → CRD를 넣고 → `No resources found in r-e namespace.` 만든 직후에는 `kubectl explain`이 몇 초 동안 모를 수 있다. `field`만 적었는데 `{"days":7,"field":"앞들 논","format":"text"}`로 채워졌다.
```text
$ kubectl get fr
NAME    FIELD        DAYS   PHASE   AGE
front   앞들 논         7              1s
```
(2) 거절되는 메시지. 오타를 `--validate=ignore`로 넣으면 그 칸만 조용히 사라진 채 만들어진다.
```text
days: 40             spec.days: Invalid value: 40: spec.days in body should be less than or equal to 31
format: pdf          spec.format: Unsupported value: "pdf": supported values: "text", "csv"
field 없음            spec.field: Required value
csv, 14일            spec: Invalid value: csv 보고서는 7일치까지만 만들 수 있습니다
dyas(오타)            strict decoding error: unknown field "spec.dyas"
field를 고침          spec: Invalid value: field는 바꿀 수 없습니다. 보고서를 새로 만드세요
```
(3) 상태: `status`를 서브리소스로 켜면 `kubectl patch`로 `status`를 고쳐도 `patched (no change)`이고, `--subresource=status`를 붙여야 바뀐다. `metadata.generation`은 `spec`을 고칠 때만 오른다(1 → 2). `scale` 서브리소스를 켠 CRD는 `kubectl scale`이 되고, 안 켠 것은 `NotFound`가 난다.

(4) 판 두 개, 변환 `None`: v2에서 칸 이름을 `days`에서 `period`로 바꾸고 저장은 v1로 두었다. v1로 읽으면 `{"days":14,"field":"앞들 논"}`, **v2로 읽으면 `{"field":"앞들 논"}`**. 값이 옮겨지지 않고 안 보인다. 칸이 바뀌면 변환 웹훅이 있어야 한다. `deprecated: true`를 적은 판을 부르면 경고가 나온다. 판을 적지 않으면 kubectl은 v2를 골랐다.

(5) 저장 판 바꾸기: 저장을 v2로 바꾸면 `storedVersions`가 `["v1","v2"]`가 되고 etcd에는 v1로 남아 있다. v1을 빼려 하면 `must remain in spec.versions until a storage migration ensures no data remains persisted in v1`로 거절된다. `StorageVersionMigration`(`spec.resource: {group, resource}`)을 만들자 82초 뒤 `Succeeded`, `storedVersions`는 `["v2"]`가 됐다.

(6) 규칙을 조이면: 이미 있던 `days: 14`는 라벨을 바꾸는 수정이 되고, `days`를 13으로 고치는 것은 거절된다(상한 5로 조인 뒤). 바뀐 칸만 새 규칙으로 본다.

(7) **CRD를 지우면 그 종류의 오브젝트가 모두 지워지고, 딸린 것(ownerReferences)까지 지워진다.** 오퍼레이터를 지우다 CRD까지 지우면 맡겨 둔 데이터베이스가 함께 지워질 수 있다(추론). 53장과 59장에 경고로 넣는다.

(8) CEL 규칙이 비싸면 만들 때 거절된다(`estimated rule cost exceeds budget`). `maxItems`, `maxLength`를 적으면 풀린다. CRD를 만들 권한과 그 오브젝트를 다룰 권한은 다르다. 43장의 집계 라벨로 `view`, `edit`에 더해 준다.

## 59. 오퍼레이터
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 38:42, 139, 188, 212 | controller-runtime, Operator SDK, OperatorHub, 성숙도의 링크 | 넷 다 쿠버네티스 문서의 오퍼레이터 쪽을 가리킨다. 차례로 https://github.com/kubernetes-sigs/controller-runtime , https://sdk.operatorframework.io/ , https://operatorhub.io/ , https://sdk.operatorframework.io/docs/overview/operator-capabilities/ | 확인함 |
| 38:81~87 | 지금 `spec`과 견줘 다르면 `Update` | 서버가 채운 기본값 때문에 늘 다르다고 나와 끝없이 고칠 수 있다. 서버 쪽 적용(`client.Apply`)이 요즘 방식이다 | controller-runtime 0.25의 `client.Writer` |
| 38:93 | `Status.Phase = "Running"`을 늘 적는다 | 실제를 보지 않고 적는 상태는 거짓말이 된다. 만든 것의 상태를 읽어 적는다 | 아래 코드와 비교 |
| 38:134 | `ctrl.Result{Requeue: true}` | 폐기 예정. `RequeueAfter`나 오류를 돌려준다 | controller-runtime 0.25 `pkg/reconcile` |
| 38:159 | `make deploy`가 이미지를 빌드해 배포 | 빌드하지 않는다. `make docker-build docker-push IMG=…` 다음에 `make deploy IMG=…` | Kubebuilder 4.16의 Makefile |
| 38:165~167 | 구조체 위에 `Minimum`, `Maximum` 마커 | 숫자 칸 위에 붙여야 한다. 구조체에 붙이면 생성기가 `must apply minimum to a numeric value`로 멈춘다 | controller-tools 0.22 `validation.go` |
| 39:54 | 저장소를 가질 수도 있고(metrics처럼) | 거꾸로다. metrics-server는 저장소가 없다. etcd에는 `APIService` 등록 하나만 있다 | [실습] |

살릴 것: 되풀이해도 같은 결과라는 설명(38:133), 상태 없는 앱에는 필요 없다는 경고(38:232), CRD와 집계의 표(39:60~66).

### 쓸 사실
- 관계: controller-runtime(라이브러리) 위에 Kubebuilder(뼈대 만들기), 그 위에 Operator SDK(Helm과 Ansible로 만드는 길과 OLM 배포를 더한 것)가 있다. **새로 만든다면 Kubebuilder부터 본다.** Operator SDK 1.42.3은 아직 Kubernetes 1.33 라이브러리(controller-runtime 0.21, Kubebuilder 4.6)에 머물러 있다(https://github.com/operator-framework/operator-sdk/blob/v1.42.3/go.mod). Go가 아니면 Java Operator SDK(스프링을 쓰는 독자에게 알맞다), kopf(파이썬).
- controller-runtime은 Kubernetes 마이너 판마다 마이너 판 하나를 낸다(0.25 ↔ 1.37, 0.26 ↔ 1.38).
- 성숙도: 1 Basic Install, 2 Seamless Upgrades, 3 Full Lifecycle, 4 Deep Insights, 5 Auto Pilot. OperatorHub의 등급은 만든 쪽이 스스로 매긴 것이니 그대로 믿지 않는다(추론).
- 고를 때 볼 것: 어떤 클러스터 권한을 달라고 하나(43장의 표), CRD를 지울 때 자료가 어떻게 되나, 판을 올리는 방법, 최근 릴리스.
- 집계 계층: API 서버가 어떤 그룹의 요청을 다른 서버로 넘긴다. `kubectl get apiservices`에서 `SERVICE`가 `Local`이 아닌 것. 실습 클러스터에는 `v1beta1.metrics.k8s.io → kube-system/metrics-server` 하나다. 그 서버가 죽으면 그 그룹만 `False`가 된다.

### 돌려 본 컨트롤러 `reconcile.py` (python:3.14-alpine, 표준 라이브러리만)
처음 배우는 사람에게 보일 만하다. 토큰, 롤, 지켜보기, 조정, 주인, 상태가 모두 나온다. 본문에는 `reconcile`만 싣고 나머지는 내려받게 하는 것을 권한다.
```python
"""FieldReport를 지켜보다가 보고서를 만드는 잡을 띄우는 작은 컨트롤러."""
import json, os, ssl, time, urllib.error, urllib.request

SA = "/var/run/secrets/kubernetes.io/serviceaccount/"
API = f"https://{os.environ['KUBERNETES_SERVICE_HOST']}:{os.environ['KUBERNETES_SERVICE_PORT']}"
NS = open(SA + "namespace").read()
CTX = ssl.create_default_context(cafile=SA + "ca.crt")
REPORTS = f"/apis/r-e.saessak.example/v1/namespaces/{NS}/fieldreports"
JOBS = f"/apis/batch/v1/namespaces/{NS}/jobs"


def call(method, path, body=None, kind="application/json", timeout=10):
    req = urllib.request.Request(API + path, method=method,
                                 data=json.dumps(body).encode() if body else None)
    req.add_header("Authorization", "Bearer " + open(SA + "token").read())  # 토큰은 바뀐다. 매번 읽는다
    req.add_header("Content-Type", kind)
    return urllib.request.urlopen(req, context=CTX, timeout=timeout)


def get(path):
    """있으면 오브젝트를, 없으면 None을 돌려준다."""
    try:
        return json.load(call("GET", path))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return None
        raise


def reconcile(name):
    """이름 하나를 받아 있어야 할 모습에 맞춘다. 몇 번을 불러도 결과가 같다."""
    report = get(f"{REPORTS}/{name}")
    if report is None:
        return print(f"{name}: 없다. 할 일도 없다", flush=True)
    spec, meta = report["spec"], report["metadata"]
    job_name = f"report-{name}-{meta['generation']}"        # spec이 바뀌면 번호가 올라 새 잡이 된다
    job = get(f"{JOBS}/{job_name}")
    if job is None:
        job = json.load(call("POST", JOBS, {
            "apiVersion": "batch/v1", "kind": "Job",
            "metadata": {"name": job_name, "ownerReferences": [{   # 보고서를 지우면 잡도 지워진다
                "apiVersion": report["apiVersion"], "kind": "FieldReport",
                "name": name, "uid": meta["uid"], "controller": True}]},
            "spec": {"backoffLimit": 2, "template": {"spec": {
                "restartPolicy": "Never",
                "containers": [{"name": "report", "image": "busybox:1.37",
                                "command": ["sh", "-c", 'sleep 3; echo "$FIELD: 최근 $DAYS일의 작업 기록"'],
                                "env": [{"name": "FIELD", "value": spec["field"]},
                                        {"name": "DAYS", "value": str(spec["days"])}],
                                "resources": {"limits": {"cpu": "50m", "memory": "32Mi"}}}]}}}}))
        print(f"{name}: 잡 {job_name}을 만들었다", flush=True)
    done = {c["type"] for c in job.get("status", {}).get("conditions", []) if c["status"] == "True"}
    phase = "Done" if "Complete" in done else "Failed" if "Failed" in done else "Running"
    status = {"phase": phase, "job": job_name, "observedGeneration": meta["generation"]}
    if report.get("status") != status:
        call("PATCH", f"{REPORTS}/{name}/status", {"status": status}, "application/merge-patch+json")
        print(f"{name}: {phase}", flush=True)


while True:
    try:
        listing = json.load(call("GET", REPORTS))
        for item in listing["items"]:                       # 먼저 모두 한 번씩 맞춘다
            reconcile(item["metadata"]["name"])
        rv = listing["metadata"]["resourceVersion"]
        for line in call("GET", f"{REPORTS}?watch=1&resourceVersion={rv}&timeoutSeconds=10", timeout=20):
            reconcile(json.loads(line)["object"]["metadata"]["name"])   # 그다음은 바뀐 것만
    except Exception as e:
        print("다시 시도한다:", e, flush=True)
        time.sleep(3)
```
코드는 `kubectl create configmap report-operator-code --from-file=reconcile.py`로 넣고, 서비스 어카운트, 롤, 롤바인딩, 디플로이먼트를 `report-operator`라는 이름으로 만든다. 롤의 규칙과 파드 스펙:
```yaml
rules:                                                      # 롤
- {apiGroups: ["r-e.saessak.example"], resources: ["fieldreports"], verbs: ["get", "list", "watch"]}
- {apiGroups: ["r-e.saessak.example"], resources: ["fieldreports/status"], verbs: ["patch"]}
- {apiGroups: ["batch"], resources: ["jobs"], verbs: ["get", "create"]}
---                                                         # 디플로이먼트의 파드 스펙
serviceAccountName: report-operator
terminationGracePeriodSeconds: 1
securityContext: {runAsNonRoot: true, runAsUser: 10001, seccompProfile: {type: RuntimeDefault}}
containers:
- name: operator
  image: python:3.14-alpine
  command: ["python", "/code/reconcile.py"]
  resources: {requests: {cpu: 10m, memory: 32Mi}, limits: {memory: 64Mi}}
  securityContext: {allowPrivilegeEscalation: false, readOnlyRootFilesystem: true, capabilities: {drop: ["ALL"]}}
  volumeMounts: [{name: code, mountPath: /code}]
volumes: [{name: code, configMap: {name: report-operator-code}}]
```

### 실습
1. 컨트롤러 없이 보고서를 만들면 `PHASE`가 빈 채로 아무 일도 없다. 잡도 없다.
2. 컨트롤러를 띄우면 밀려 있던 보고서부터 처리한다. 처음에는 `Running`, 15초 뒤에 다시 보니 `Done`이었다(잡은 6초 걸렸다). `kubectl logs job/report-front-1`은 `앞들 논: 최근 7일의 작업 기록`.
```text
NAME                                    FIELD        DAYS   PHASE   AGE
fieldreport.r-e.saessak.example/front   앞들 논         7      Done    79s
NAME                       STATUS     COMPLETIONS   DURATION   AGE
job.batch/report-front-1   Complete   1/1           6s         15s
```
3. `days`를 3으로 고치면 `report-front-2`가 새로 생긴다(`최근 3일의 작업 기록`).
4. 잡을 지우면 8초 안에 다시 생긴다. 컨트롤러를 0개로 줄인 사이에 만든 보고서도 다시 띄우면 처리한다.
5. 보고서를 지우면 4초 안에 잡과 파드가 함께 사라진다. CRD를 지워도 보고서와 잡이 모두 사라진다.
6. 롤에서 `jobs`의 `create`를 빼면 로그에 `HTTP Error 403: Forbidden`이 되풀이되고, 되돌리면 저절로 따라잡는다.

주의할 것: 파일 이름을 `operator.py`로 지으면 파이썬 표준 모듈과 부딪혀 뜨지 않는다. 컨트롤러가 SIGTERM을 받아 주지 않으므로 `terminationGracePeriodSeconds: 1`을 적는다. 안 적으면 0개로 줄인 뒤에도 30초 동안 옛 파드가 일을 한다(이것 때문에 4의 뒷부분 실험이 처음에 틀렸다). 메모리는 13Mi쯤이다(컨피그맵을 만들던 첫 판으로 잰 값). 이 컨트롤러는 잡을 지켜보지 않고 10초마다 전체를 다시 훑는다. 진짜 도구는 만든 것도 지켜보고(`Owns`), 두 대를 띄워 한 대만 일하게 한다(리더 선출).

## 60. 서비스 메시 (깔아 보지 않았다)
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 45:95~141 | `VirtualService`가 `subset: v1`, `v2`를 가리킨다 | 함께 실은 `DestinationRule`에 `subsets`가 없어 그대로는 돌지 않는다. 새 글은 `HTTPRoute`로 쓴다 | https://istio.io/latest/docs/concepts/traffic-management/ |
| 45:82 | 메시가 모든 통신을 상호 인증하고 암호화한다 | Istio의 기본은 `PERMISSIVE`라 평문도 받는다. 막으려면 `STRICT` | https://istio.io/latest/docs/concepts/security/ |
| 45:52 | 초기화 컨테이너와 사이드카 | 1.27부터 프록시가 쿠버네티스의 사이드카 컨테이너(18장)로 들어간다 | https://istio.io/latest/news/releases/1.27.x/announcing-1.27/upgrade-notes/ |
| 45:164~166 | 엔비언트는 "동향" | 핵심(ztunnel, 웨이포인트)이 Stable이다. **엔비언트에서 `VirtualService`는 Alpha, `HTTPRoute`는 Stable** | https://istio.io/latest/docs/releases/feature-stages/ |
| 45:67~74 | Linkerd는 가볍고 단순하다 | 배포 정책이 빠졌다(아래) | https://linkerd.io/releases/ |

살릴 것: 데이터 플레인과 컨트롤 플레인의 구분(45:25~30), 도입을 재는 기준(45:172), "기본으로 까는 것이 아니다"(45:174).

### 쓸 사실
- Istio 1.32(2026-11-09). 분기마다 나오고 지원은 두 판 뒤 6주까지다(https://istio.io/latest/docs/releases/supported-releases/).
- 비용(Istio 1.24, 초당 1,000 요청, 1KB): 사이드카 0.20 vCPU와 60MB, ztunnel 0.06 vCPU와 12MB, 웨이포인트 0.25 vCPU와 60MB(https://istio.io/latest/docs/ops/deployment/performance-and-scalability/). 사이드카는 파드마다, ztunnel은 노드마다다.
- 엔비언트: 네임스페이스에 `istio.io/dataplane-mode=ambient`. L4(암호화, 누구인지)는 ztunnel, L7(경로, 다시 시도)은 웨이포인트. 사이드카는 `istio-injection=enabled`.
- Istio는 HTTP 요청을 적지 않아도 두 번 다시 시도한다(위 traffic-management 문서). 결제처럼 되풀이하면 안 되는 요청이 있으면 알아야 한다.
- Linkerd: 2024년 2월(2.15)부터 오픈소스 프로젝트는 안정판을 내지 않고 매주 edge 판만 낸다. 안정판은 Buoyant의 배포판이고, 직원 50명 미만인 회사는 운영에도 무료다(https://buoyant.io/pricing/). 2.20이 최신(2026-06-23). 메시에 넣으면 상호 TLS가 기본으로 켜진다.
- Cilium 1.20: "Mutual Authentication(베타)"은 폐기돼 1.21에서 빠진다. 대신 ztunnel을 쓰는 암호화가 베타다. GAMMA는 같은 네임스페이스의 라우트(producer)만 지원한다(https://github.com/cilium/cilium/tree/v1.20.6/Documentation/network/servicemesh).
- 게이트웨이 API의 메시(GAMMA): 1.1부터 표준 채널. `HTTPRoute`의 `parentRefs`에 게이트웨이 대신 `Service`를 적는다. 라우트를 하나라도 붙이면 어디에도 맞지 않는 요청은 거절된다(https://gateway-api.sigs.k8s.io/docs/mesh/mesh-overview/). 그 문서의 예는 `group: core`지만 규격(`ParentReference`의 설명)은 빈 문자열을 적으라고 한다(불일치). 빈 문자열로 쓴다.
```yaml
kind: HTTPRoute
spec:
  parentRefs: [{group: "", kind: Service, name: farm-api, port: 80}]
  rules:
  - backendRefs: [{name: farm-api-v1, port: 80, weight: 90}, {name: farm-api-v2, port: 80, weight: 10}]
```
- 대안: 암호화만이면 CNI의 WireGuard, 막기만이면 네트워크 폴리시, 재시도와 시간 제한만이면 앱의 라이브러리, 나눠 보내기만이면 게이트웨이.

## 61. 여러 팀, 여러 클러스터
### 틀린 것과 낡은 것
| 옛 글 | 적힌 것 | 맞는 것 | 근거 |
|---|---|---|---|
| 46:19~30 | 소프트와 하드로 나뉜다 | 공식 문서는 정해진 정의가 없고 넓은 띠로 보라고 적는다 | D/concepts/security/multi-tenancy/ |
| 46:102~113 | 팀의 네트워크 폴리시로 격리한다 | **`admin` 롤은 자기 네임스페이스의 네트워크 폴리시를 지울 수 있다.** 팀이 못 바꾸는 규칙은 `ClusterNetworkPolicy`(v1beta1, CNI가 지원해야 한다)나 46장의 정책으로 | [실습], https://network-policy-api.sigs.k8s.io/ |
| 46:54~122 | 울타리 셋 | 파드 보안 라벨이 빠졌다. 넷이다: RBAC, 할당량, 네트워크 폴리시, 파드 보안 | 45장 |
| 46:144~147 | 연합 | KubeFed는 2023-04-25에 보관됐다. 이어받은 것이 Karmada다 | https://github.com/kubernetes-retired/kubefed |
| 46:165 | Google Anthos | 이름이 사라졌다. GKE는 이제 등급 없는 제품 하나다 | https://docs.cloud.google.com/kubernetes-engine/enterprise/docs/release-notes |
| 46:167 | Kyverno 정책 엔진 | 문법이 바뀌었다 | 46장의 표 |

살릴 것: 클러스터를 나누는 까닭 넷(46:136), "기본은 클러스터 하나와 네임스페이스"라는 출발점(46:159).

### 쓸 사실과 실습
- 네임스페이스에 담기지 않는 종류가 1.37 실습 클러스터에서 38가지, 담기는 것이 35가지다(`kubectl api-resources --namespaced=false`): CRD, 노드, PV, 스토리지클래스, 우선순위 클래스, 클러스터롤, 웹훅과 어드미션 정책, 인그레스 클래스, 네임스페이스 자신.
- 네임스페이스의 `admin`에게 물은 결과: 네임스페이스 만들기 no, 라벨 고치기 no(그래서 파드 보안 라벨을 못 푼다), CRD와 우선순위 클래스 no, 할당량과 LimitRange 만들기 no, 네트워크 폴리시 지우기 **yes**.
- 아무것도 막지 않은 상태에서 다른 네임스페이스의 서비스가 `http://api.r-e2/`로 바로 열렸다. 이름만 나뉘고 길은 이어져 있다.
- 함께 쓰는 것은 셋: API 서버(한 팀의 폭주. 우선순위와 공정성 기능이 덜어 준다), 노드와 커널, 클러스터 전체 오브젝트(CRD의 판을 팀마다 다르게 할 수 없다). 노드에 받아 둔 다른 팀의 비공개 이미지는 1.35부터 자격을 확인한다(D/concepts/containers/images/).
- 네임스페이스를 묶어 다루기: HNC는 2025-04-17에 보관됐다(https://github.com/kubernetes-retired/hierarchical-namespaces). Capsule이 살아 있다.
- vCluster: 팀마다 API 서버를 하나씩 주고 파드는 함께 쓰는 노드에서 돈다. 오픈 소스판은 노드를 함께 쓰는 방식뿐이고 "믿지 못하는 테넌트에게는 보안의 경계가 아니다"라고 스스로 적는다. 노드까지 나누려면 라이선스가 있어야 한다(https://www.vcluster.com/docs/vcluster/overview/what-is-vcluster).
- Kueue: 배치와 학습 잡을 줄 세우고 팀의 몫을 나눈다. 스케줄러를 바꾸지 않고 "이 잡을 지금 시작해도 되나"만 정한다. 여러 클러스터로 보내는 MultiKueue가 있다. 0.21에서 v1beta1이 빠졌다(https://kueue.sigs.k8s.io/docs/overview/).

### 여러 클러스터 도구
| 하려는 일 | 도구 | 지금 |
|---|---|---|
| 클러스터를 만들고 올리기 | Cluster API 1.15 | 클러스터와 노드를 오브젝트로 다룬다 |
| 같은 앱을 여러 곳에 | Argo CD ApplicationSet, Flux | ApplicationSet은 2.3부터 들어 있다. 클러스터 목록에서 앱을 찍어 낸다 |
| 파드를 여러 클러스터에 나눠 놓기 | Karmada 1.19 | 2026-09 graduated |
| 등록과 정책 | Open Cluster Management 1.4, Rancher Fleet | |
| 서비스를 클러스터 너머로 | MCS API(v1beta1): Cilium, Submariner, GKE | |
| 클러스터 명부의 표준 | Cluster Inventory API(`ClusterProfile`, v1alpha2) | OCM, GKE, KubeFleet이 만들고 Argo CD, MultiKueue가 읽는다. 아직 알파(https://multicluster.sigs.k8s.io/implementations/cluster-inventory-api-implementations/) |

## 흔히 잘못 알려진 것
1. "파드의 토큰은 한 시간이면 못 쓴다." 기본 설정에서는 1년이다. 대신 파드를 지우면 곧 막힌다(44).
2. "`kubectl auth can-i create pods/exec`이 no이니 안전하다." `exec`라는 파드를 물은 것이다. `--subresource=exec`(43).
3. "`list`만 주면 값은 못 본다." `list`와 `watch`도 내용을 돌려준다(43).
4. "`nodes/proxy`의 `get`은 읽기 전용이다." 아니다(43).
5. "`edit`는 개발자에게 줘도 되는 안전한 롤이다." 시크릿과 `exec`가 들어 있다(43).
6. "인증서를 준 사람이 나가면 인증서를 폐기하면 된다." 폐기가 없다. 바인딩을 지우거나 CA를 바꾼다(43, 51).
7. "컨테이너는 기본으로 seccomp가 걸려 있다." 도커는 그렇고 쿠버네티스는 아니다(45).
8. "80 포트를 열려면 root나 `NET_BIND_SERVICE`가 필요하다." containerd 2부터는 아니다(45).
9. "파드 보안을 걸면 위반한 파드가 쫓겨난다." 도는 파드는 그대로다. 다음에 뜰 때 막힌다(45).
10. "`failurePolicy: Ignore`면 웹훅이 죽어도 영향이 없다." 시간 제한만큼 느려진다(46).
11. "정책을 걸려면 Kyverno나 Gatekeeper를 깔아야 한다." 확인도 고치기도 내장으로 된다(46).
12. "시크릿은 etcd에 base64로 들어 있다." 원래 글자 그대로 들어 있다. base64는 YAML과 JSON에 적을 때의 모양이다(21, 47).
13. "암호화를 켰으니 있던 시크릿도 암호화됐다." 다시 써야 바뀐다(47).
14. "서명이 있으면 안전한 이미지다." 누가 서명했는지 함께 확인해야 하고, 취약점이 없다는 뜻도 아니다(47).
15. "CRD를 지워도 만든 것은 남는다." 모두 지워진다(58).
16. "오퍼레이터는 Go로 만들어야 한다." API를 부를 수 있으면 무엇이든 된다(59).
17. "메시를 깔면 모두 암호화된다." 메시에 들어온 파드끼리만이고, Istio의 기본은 평문도 받는다(60).
18. "네임스페이스를 나누면 서로 못 닿는다." 이름만 나뉜다(61).

## 미확인과 불일치
| 무엇 | 내용 |
|---|---|
| 인증 모듈의 순서 | authentication 쪽은 "순서를 보장하지 않는다", controlling-access 쪽은 "차례로 시도한다". 앞을 따른다 |
| 기본 어드미션 목록 | 1.37 문서는 20개, `kube-apiserver --help`는 25개. 실제를 따른다 |
| `StorageVersionMigrator`의 상태 | 기능 표는 "베타, 꺼짐", 블로그와 작업 문서와 실습은 GA. 뒤를 따른다 |
| 이미지 볼륨과 `restricted` | 표준 문서의 허용 볼륨 목록에 `image`가 없지만 소스(`check_restrictedVolumes.go`)와 실습에서는 허용된다 |
| 메시용 라우트의 `group` | 게이트웨이 API의 메시 문서는 `core`, 규격은 빈 문자열. 규격을 따른다 |
| Karmada와 OCM의 단계 | 자기 문서에는 옛 단계(incubating, sandbox)가 남아 있다. CNCF 쪽을 따른다 |
| Istio의 비용 수치 | 최신 문서에도 1.24의 측정값이다. 판을 함께 적는다 |
| cosign 열쇠 서명이 공개 로그에 남는 것 | 공개 설정을 받으러 가는 것까지 실습으로 봤다. 실제 기록은 일부러 하지 않았다(변경 기록과 도움말이 근거) |
| 사용자 네임스페이스와 AppArmor의 실제 동작 | 실습 노드에서 확인하지 못했다. 공식 문서의 모양으로 쓴다 |
| OIDC 로그인, KMS, Gatekeeper, Istio, Linkerd, Cilium, Falco, Tetragon, ESO, CSI 드라이버, vCluster, Karmada | 깔아 보지 않았다. 문서와 릴리스 노트만 봤다. docs.cilium.io는 자동 요청을 거절해 GitHub의 같은 판 원본으로 확인했다 |

## 목차에 대한 의견
1. **감사 로그가 목차 어디에도 없다.** 47장 5절 "도는 동안 지켜보기"의 첫 이야기로 넣는 것을 권한다. "누가 시크릿을 읽었나"는 43장의 권한 이야기와도 이어진다.
2. 43장 5절이 가장 중요하다. 표로 끝내지 말고 "파드를 만들 수 있으면 시크릿을 볼 수 있다" 하나를 이야기로 풀고 나머지는 표로 둔다. 44장과 45장으로 가는 까닭이 된다.
3. 45장 5절(사용자 네임스페이스)과 4절의 AppArmor는 독자의 kind에서 돌지 않는다. "시작하기 전에"에 밝히고, 위 `unshare` 실험과 도커의 `docker-default`로 대신한다.
4. 46장 3절 제목이 "거절하기"인데 고치기(`MutatingAdmissionPolicy`)도 GA다. 3절에 한 문단을 더한다.
5. 47장 3절은 독자의 클러스터에서 "평문이 보인다"까지만 한다. 암호화를 켜는 것은 API 서버의 설정을 바꿔야 해서 kind를 새로 만들어야 한다. 위 실습 결과를 글로 옮기고 50장(백업)에서 열쇠 이야기를 받는다.
6. 58장과 59장의 이름을 `FieldReport`(그룹 `saessak.example`)로 정하고 그대로 돌려 봤다. 두 장을 같은 사람이 쓰는 것이 좋다. 59장 5절(집계 계층)은 56장의 metrics-server와 이어 반 쪽이면 된다.
7. 60장은 36, 37장(나눠 보내기)과 38장(막기)을 읽은 뒤라야 뜻이 산다. 지금 자리가 맞다. 예는 `HTTPRoute`로 통일해 37장의 글을 그대로 잇는다.
8. 61장 1절의 "네 가지 울타리"는 RBAC(43), 할당량(25), 네트워크 폴리시(38), 파드 보안(45)으로 정한다. 새로 풀지 않고 링크로 모으고, "울타리를 팀이 지울 수 있나"를 새 이야기로 삼는다.
