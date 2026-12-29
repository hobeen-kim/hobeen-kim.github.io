# 사실 조사: 첫걸음과 클러스터 돌보기 (새 11~16장, 48~52장)
조사한 날 2026-12-24. 기준 판은 1.37이다(실습 클러스터: 쿠버네티스 1.37.0, containerd 2.3.4, etcd 3.7.0, CoreDNS 1.14.6, kindnet, metrics-server 0.9.2). 검토한 옛 글은 06~14장과 부록 둘(imperative-drills, kubectl-cheatsheet)이다.
- `06:125`는 옛 06장의 125번째 줄이다. "실습"은 실습 클러스터에서 직접 본 것이고, 나머지는 함께 적은 주소가 근거다. 시각은 UTC다.
- 출력의 `r-b`는 조사용 네임스페이스다. 본문에는 `farm`으로 적는다. 조사에 쓴 farm-api 매니페스트는 복제본 2, 컨테이너 이름 `api`, `readinessProbe`의 `periodSeconds: 2`, 요청 `20m`/`32Mi`, 한도 메모리 `96Mi`였다. 지침의 값으로 다시 돌려 싣는다.

## 0. 새 장마다 볼 곳
| 새 장 | 이 파일의 절 | 함께 볼 곳 |
|---|---|---|
| 11 why-kubernetes | 11장 | 1.1 |
| 12 first-deploy | 12장 | 1.3, 11장의 실습 11-1 |
| 13 cluster-components | 13장 | 1.1 |
| 14 objects-manifests | 14장 | 50장의 50-1 |
| 15 kubectl-apply | 15장 | 1.1 |
| 16 controllers | 16장 | 13-1, 14-4 |
| 48 kubeadm | 48장 | 1.2, 13-2 |
| 49 upgrade-drain | 49장 | 1.2, 1.3 |
| 50 etcd-backup | 50장 | 14-1, 16-3 |
| 51 certificates-access | 51장 | 48-4 |
| 52 managed-kubernetes | 52장 | 1.2 |
| 모든 장 | "흔히 잘못 알려진 것" | 1.1 |

## 1. 여러 장에 걸친 문제
### 1.1 옛 글이 틀리게 적었고 다른 장에도 번지는 것
| 주제 | 옛 글 | 맞는 답 | 걸리는 새 장 |
|---|---|---|---|
| `kubectl apply`와 남이 바꾼 값 | 09:104, 09:116, 09:265 "HPA가 바꾼 replicas를 3-way merge가 지켜 준다" | 파일에 적은 필드는 누가 바꿨든 되돌린다. 지켜지는 것은 파일에 없는 필드뿐이다(실습 15-2) | 15, 20, 29, 54, 55 |
| PDB와 `kubectl delete pod` | 12:185 "보호함" | 막지 못한다. PDB는 축출 API(eviction)만 막는다(실습 49-1) | 28, 49 |
| 시크릿이 etcd에 저장된 모습 | 08:191 "base64 인코딩으로 저장", 13:201 "평문" | base64는 API가 JSON과 YAML로 보여 줄 때의 표기다. etcd에는 평문 바이트가 그대로 있다(실습 14-1) | 21, 47, 50 |
| resync | 10:113 "연결이 끊기면 list로 다시 채우는 것" | 손에 든 사본을 처리기에 한 번 더 넘기는 것이다. API 서버에 묻지 않는다 | 16, 50, 59 |
| 모두 API 서버와만 말한다 | 07:26, 07:155, 07:190 | API를 쓰는 길은 그렇다. 거꾸로 API 서버가 kubelet의 10250번으로 직접 거는 길이 있다(logs, exec, port-forward) | 13, 57 |
| 재시작과 파드 IP | 06:28, 06:139 "재시작마다 바뀐다" | 컨테이너만 다시 뜨면 그대로다(실습 11-1) | 11, 17, 31, 32 |
| `etcdctl snapshot restore`, `status` | 13:99, 13:154, 13:252, 13:254 | etcd 3.6에서 없어졌다. `etcdutl`이 맡는다(https://github.com/etcd-io/etcd/blob/main/CHANGELOG/CHANGELOG-3.6.md) | 50 |
| 베타 API는 기본으로 켜져 있다 | 08:201 | 내장 베타 API는 기본으로 꺼져 있다. 기능 게이트의 베타(대개 켜짐)와 다른 이야기다 | 14, 49 |
| kube-proxy의 방식 | 07:123 "iptables 또는 IPVS" | 리눅스의 기본은 iptables, nftables는 1.33부터 정식, IPVS는 1.35에 폐기 예고 | 13, 34 |
| admin.conf의 권한 | 14:288 "사실상 cluster-admin" | 맞다. 다만 1.29부터 `system:masters`가 아니라 RBAC으로 준 권한이다. `system:masters`는 `super-admin.conf`다 | 43, 48, 51 |

### 1.2 모든 장이 같은 숫자를 쓰게
| 무엇 | 값(2026-12-24) | 출처 |
|---|---|---|
| 지원되는 쿠버네티스와 끝나는 날 | 1.38(2028-02-28), 1.37(2027-10-28), 1.36(2027-06-28), 1.35(2027-02-28) | https://kubernetes.io/releases/ |
| 가장 새 패치 | 1.38.0, 1.37.4, 1.36.8, 1.35.12 | https://kubernetes.io/releases/patch-releases/ |
| kubeadm이 까는 etcd | 1.35는 3.6.6, 1.36은 3.6.8, 1.37은 3.7.0, 1.38은 3.7.3. **3.6이 아니라 3.7을 기준으로 쓴다** | https://github.com/kubernetes/kubernetes/blob/v1.37.0/cmd/kubeadm/app/constants/constants.go (판마다의 `DefaultEtcdVersion`) |
| containerd | 2.3(LTS, 2028-04-30까지)과 2.4(2027-05-16까지). 1.7은 2026-09-30에, 2.2는 2026-11-06에 지원이 끝났다 | https://containerd.io/releases/ |
| 도구와 CNI | kind 0.33.0, Calico 3.33.1, Cilium 1.20.6, flannel 0.29.0 | 각 저장소의 releases/latest |
| EKS | 1.37까지. 1.38은 아직 없다 | https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html |

### 1.3 실습할 때 걸리는 것
- **`kubectl drain`은 그 노드에 있는 모든 네임스페이스의 파드를 쫓아낸다.** `--pod-selector=app=farm-api`를 줘도 라벨이 같은 다른 네임스페이스의 파드까지 나갔다. 여럿이 쓰는 실습 클러스터에서는 장 번호가 든 라벨로 고르고, 먼저 `--dry-run=server`로 명단을 본다.
- `kubectl run tmp --rm -i --restart=Never -- 짧은명령`은 출력의 끝이 잘릴 때가 있다(5번 중 2번). 명령 앞뒤에 `sleep 1`을 넣으면 된다. 붙을 때 `All commands and output from this session will be recorded in container logs, …`라는 안내가 먼저 나온다.
- busybox 1.37의 `nslookup kubernetes.default`는 NXDOMAIN이다. 전체 이름(`kubernetes.default.svc.cluster.local`)은 된다. `wget http://farm-api/`는 짧은 이름으로도 된다(35장).
- 실습 클러스터는 붐비면 컨트롤 플레인이 흔들린다(13-6). 시간 초과나 `connection refused`가 나오면 잠시 뒤 다시 하고, 글에 실을 시각표는 조용할 때 잰다.
- `kubectl cluster-info`의 주소는 실습 도구에서 `https://saessak-control-plane:6443`으로 나온다. 독자에게는 `https://127.0.0.1:{그때그때 다른 포트}`다(https://kind.sigs.k8s.io/docs/user/configuration/).

## 11장. 서버가 여러 대가 되면 (옛 06)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 06:28, 06:139 | 컨테이너(파드)의 IP는 재시작마다 바뀐다 | 컨테이너가 죽어 다시 떠도 파드의 이름, 노드, IP는 그대로다. 파드가 새로 만들어질 때, 또는 샌드박스가 다시 만들어질 때 바뀐다 | 실습 11-1 |
| 06:31 | 운영 비용이 기하급수적으로 는다 | 근거가 없는 말이다. "서버와 앱이 늘 때마다 챙길 것이 는다" 정도로 쓴다 | |
| 06:62 | 매니페스트를 어느 클라우드에서나 거의 그대로 | 디플로이먼트와 서비스까지는 맞다. `LoadBalancer`, 스토리지클래스, 인그레스의 애너테이션, 권한 연결은 클라우드마다 다르다 | 52장 |
| 06:125 | 컨테이너가 죽거나 헬스 체크에 실패하거나 노드가 죽으면 대체 파드를 다른 노드에 띄운다 | 셋의 결과가 다르다(11-2) | https://kubernetes.io/docs/concepts/architecture/self-healing/ |
| 06:125 | 무슨 일이 있어도 3개로 수렴한다 | 자리가 없으면 `Pending`으로 남는다(26장) | |
| 06:147~152 | 서비스가 요청을 받아 파드에 넘기는 장비처럼 그린 그림 | 그런 프로세스는 없다. 노드마다 깔린 규칙이 목적지를 바꾼다(34장) | |
| 06:157 | 문제가 감지되면 이전 판으로 되돌릴 수 있다 | 저절로 되돌리지 않는다. 롤아웃이 멈춰 설 뿐이고 사람이 `kubectl rollout undo`를 친다 | 실습 12-6 |
| 06:97, 06:160 | `nginx:1.27`, `nginx:1.28` | farm-api로 바꾼다 | |

- **빠진 것**: 노드가 죽었을 때 옮겨지기까지 걸리는 시간. 자동 되돌리기가 없다는 것. 쿠버네티스가 해 주지 않는 것.
- **살릴 것**: 온도를 맞춰 두는 것에 빗댄 선언형(06의 3절). 쓰지 않는 편이 나을 때 네 가지(앱이 한두 개, 돌볼 사람이 없음, 나눠 띄우기 어려운 옛 시스템, 지연에 아주 민감한 일). K8s의 8은 K와 s 사이의 글자 수.

### 쓸 사실과 실습
- **실습 11-1. 다시 뜬 것과 새로 만든 것은 다르다.** `/crash`를 부르면 컨테이너의 주 프로세스가 끝난다. 이름, IP, 노드가 그대로이고 `RESTARTS`만 오른다.
```text
farm-api-6f6f6b85dc-6q5ln   1/1   Running   0            4m49s   10.244.2.77   saessak-worker
farm-api-6f6f6b85dc-6q5ln   1/1   Running   1 (1s ago)   4m50s   10.244.2.77   saessak-worker
```
곧바로 한 번 더 죽이면 `0/1 CrashLoopBackOff 1 (4s ago)`가 되고 이벤트에 `Back-off restarting failed container api in pod …`가 찍힌다. 다른 파드에서 샌드박스를 멈추면(`crictl stopp`) 파드의 uid는 같은데 IP가 10.244.1.49에서 10.244.1.50으로 바뀌고 이벤트 `SandboxChanged: Pod sandbox changed, it will be killed and re-created.`가 남는다. 노드가 껐다 켜졌을 때 생기는 일이 이것이다(노드를 끄는 실험은 하지 않았다).
- **11-2. 무엇이 죽었나에 따라 다르다**

| 죽은 것 | 누가 | 무엇을 하나 | 걸리는 시간 |
|---|---|---|---|
| 컨테이너의 주 프로세스 | 그 노드의 kubelet | 같은 파드 안에서 컨테이너만 다시 시작 | 첫 번은 곧바로, 되풀이되면 점점 길어진다(18장) |
| liveness 실패 | kubelet | 컨테이너를 끝내고 다시 시작 | 19장 |
| readiness 실패 | kubelet과 엔드포인트슬라이스 컨트롤러 | 다시 시작하지 않는다. 서비스의 뒤에서 빠질 뿐이다 | 19장 |
| 파드를 지움 | 레플리카셋 컨트롤러 | 새 파드(새 이름, 새 IP)를 만든다 | 실습에서 새 파드가 0.1초 안에 생기고 2초 안에 준비됐다 |
| 노드 | 노드 컨트롤러와 레플리카셋 컨트롤러 | 소식이 50초 끊기면 `Ready=Unknown`, 다시 300초 뒤에 축출하고 다른 노드에 새 파드 | 합쳐 6분쯤 |

근거: https://kubernetes.io/docs/concepts/architecture/nodes/ (5분), https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/ (`--node-monitor-grace-period` 50s). 300초는 파드마다 저절로 붙는 `node.kubernetes.io/unreachable` 톨러레이션의 `tolerationSeconds: 300`이다(실습에서 파드의 YAML로 확인).
- **11-3. 어디서 왔나.** 그리스어로 조타수라는 뜻이고 구글이 2014년에 공개했다. 구글이 15년 넘게 컨테이너를 돌린 경험(Borg)을 옮긴 것이다. CNCF에 2016-03-10에 들어가 2018-03-06에 졸업했다. https://kubernetes.io/docs/concepts/overview/ , https://kubernetes.io/blog/2015/04/borg-predecessor-to-kubernetes/ , https://www.cncf.io/projects/kubernetes/
- **11-4. 해 주지 않는 것**(공식 개요의 목록): 코드를 빌드하지 않는다. 메시지 큐, 데이터베이스, 캐시 같은 것을 기본으로 주지 않는다. 로그와 지표와 경보의 정답을 정해 주지 않는다. 기계(서버)를 설정하고 고치는 일은 하지 않는다. https://kubernetes.io/docs/concepts/overview/

## 12장. 클러스터를 만들고 첫 배포 (새로 쓰는 장)
아래를 처음부터 끝까지 차례로 돌렸다.
- **12-0. 클러스터.** `cluster.yaml`과 `kind create cluster --config cluster.yaml`의 출력(그림 문자는 뺐다). 실습에서 56초 걸렸다(노드 이미지를 받는 시간은 회선에 따라 다르다).
```yaml
kind: Cluster
apiVersion: kind.x-k8s.io/v1alpha4
name: saessak
nodes:
  - role: control-plane
  - role: worker
  - role: worker
```
```text
Creating cluster "saessak" ...
 ✓ Ensuring node image (kindest/node:v1.37.0)
 ✓ Preparing nodes
 ✓ Writing configuration
 ✓ Starting control-plane
 ✓ Installing CNI
 ✓ Installing StorageClass
 ✓ Joining worker nodes
Set kubectl context to "kind-saessak"
```
- `kubectl get nodes`: 셋 다 `Ready`, 판 `v1.37.0`. 워커의 `ROLES`가 `<none>`인 것은 정상이다(컨트롤 플레인에만 라벨이 붙는다). 컨트롤 플레인에는 테인트 `node-role.kubernetes.io/control-plane:NoSchedule`이 있어 앱은 워커에만 뜬다(27장).
- kind가 kubeconfig의 지금 문맥을 `kind-saessak`으로 바꾼다. 다른 클러스터를 쓰던 독자에게 알린다.
- 이미지 넣기: `kind load docker-image farm-api:1.0 farm-api:2.0 --name saessak`. 출력은 `Image: "farm-api:1.0" with ID "sha256:…" not yet present on node "saessak-worker", loading...`이다(kind 0.33.0 소스로 확인. 돌려 보지는 않았다).
- 태그가 `:latest`이거나 없으면 넣어 둔 이미지를 두고도 받으러 간다(`imagePullPolicy`의 기본이 `Always`가 된다). https://kind.sigs.k8s.io/docs/user/quick-start/
- 메모리: kind 문서의 "최소 6GB, 8GB 권장"은 쿠버네티스를 직접 빌드할 때의 숫자다. 실습에서 재 보니 컨트롤 플레인 860MiB, 워커 330MiB씩이었다(작은 파드 열 개 남짓). 치우기는 `kind delete cluster --name saessak`.
- **12-1. 첫 파드**
```text
$ kubectl run farm-api --image=farm-api:1.0
pod/farm-api created
$ kubectl get pods              (바로)
farm-api   0/1   ContainerCreating   0   0s
$ kubectl get pods -o wide      (3초 뒤)
farm-api   1/1   Running   0   4s   10.244.1.3   saessak-worker2
$ kubectl logs farm-api
{"time": "01:31:44", "pod": "farm-api", "event": "started", "version": "1.0"}
$ curl localhost:8080/          (다른 창에서 kubectl port-forward pod/farm-api 8080:8080)
{"message": "안녕하세요, 새싹농장입니다", "version": "1.0", "pod": "farm-api"}
```
`kubectl describe pod farm-api`의 이벤트는 `Scheduled`(default-scheduler), `Pulled`(`Container image "farm-api:1.0" already present on machine and can be accessed by the pod`), `Created`, `Started`(kubelet)의 차례다.
- **12-2. 맨 파드를 지우면 끝이다**: `pod "farm-api" deleted from r-b namespace` → `No resources found in r-b namespace.`
- **12-3. 디플로이먼트**: `deployment.apps/farm-api created` 뒤 바로 보면 `0/2`이고 레플리카셋은 `2 2 0`, 파드 둘은 `ContainerCreating`이다. `kubectl rollout status deployment/farm-api`는 `Waiting for deployment "farm-api" rollout to finish: 0 of 2 updated replicas are available...`, `… 1 of 2 …`, `deployment "farm-api" successfully rolled out`을 차례로 찍는다. 파드 이름은 `farm-api-6f6f6b85dc-lkwdw`처럼 디플로이먼트, 레플리카셋의 해시, 무작위 다섯 글자다. 두 워커에 하나씩 떴다.
- **12-4. 서비스**: `farm-api   ClusterIP   10.96.7.220   <none>   80/TCP`. 엔드포인트슬라이스 `farm-api-qdcgm   IPv4   8080   10.244.1.4,10.244.2.3`. 클러스터 안에서 `http://farm-api/`를 되풀이해 부르면 응답의 `pod`에 두 이름이 섞여 나온다.
- **12-5. 지우면 다시 생긴다.** `kubectl get pods -w`를 켜 두고 하나를 지우면, 지운 파드가 `Terminating`이 되는 것과 새 파드가 `Pending`으로 나타나는 것이 같은 초에 보인다. 새 파드는 이름이 다르다.
```text
$ kubectl delete pod farm-api-6f6f6b85dc-8j8r2
$ kubectl get pods
farm-api-6f6f6b85dc-nz26d   1/1   Running   0   6s
farm-api-6f6f6b85dc-zrwh2   1/1   Running   0   1s
```
- **12-6. 늘리고, 바꾸고, 되돌리기**
- `kubectl scale deployment farm-api --replicas=3` → `scaled`. 옛 둘은 그대로이고 하나가 늘었다.
- 이미지를 `:2.0`으로 바꿔 apply하면 `configured`. 레플리카셋이 둘이 된다: 새 것 `farm-api-6db9654f74   3 3 3`, 옛 것 `farm-api-6f6f6b85dc   0 0 0`(되돌릴 때 쓰려고 남는다). 약 3초 걸렸다.
- 없는 이미지로 바꾸면 새 파드 하나만 막히고 옛 셋은 계속 돈다. **저절로 되돌아가지 않는다.**
```text
$ kubectl set image deployment/farm-api api=farm-api:9.9
$ kubectl rollout status deployment/farm-api --timeout=12s
Waiting for deployment "farm-api" rollout to finish: 1 out of 3 new replicas have been updated...
error: timed out waiting for the condition                 (종료 코드 1)
$ kubectl get pods
farm-api-6db9654f74-2t6mt   1/1   Running        0   28s      (옛 파드 셋이 모두 이렇다)
farm-api-8b66d67d4-mh7fg    0/1   ErrImagePull   0   12s
$ kubectl rollout undo deployment/farm-api
Warning: resource deployments/farm-api was previously managed with 'kubectl apply'. Rolling back will not update the kubectl.kubernetes.io/last-applied-configuration annotation, which may cause unexpected behavior on future 'kubectl apply' operations. …
deployment.apps/farm-api rolled back
```
되돌린 뒤 `rollout history`는 1, 3, 4다(2번으로 되돌리면 2번이 4번이 된다). `CHANGE-CAUSE`는 모두 `<none>`이다. 경고의 뜻은 "파일도 고쳐 두라"이므로 공유 결정 6과 이어진다.
- **12-7. 요청이 하나도 안 끊긴다고 쓰지 않는다.** 쉬지 않고 부르는 손님 파드로 재니 1.0에서 2.0으로 바꾸는 몇 초 동안 두 판의 응답이 섞였고, 49번 중 3번이 실패했다(`Connection refused` 둘, `Connection reset by peer` 하나). readiness 프로브가 있었는데도 그랬다. 까닭과 고치는 법은 18장, 20장이 맡는다.
- **12-8. 치우기**: `kubectl delete -f`로 지운 직후에는 파드가 잠깐 `Terminating`으로 남는다. 네임스페이스를 지우면 안의 것이 모두 사라진다.

## 13장. 클러스터의 부품 (옛 07)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 07:26, 07:155, 07:190 | 부품은 서로 직접 말하지 않고 반드시 API 서버를 거친다 | API를 쓰는 길은 그렇다. 예외가 있다: API 서버가 kubelet의 10250번으로 거는 길(logs, exec, port-forward), kubelet과 런타임(CRI 소켓), etcd끼리(2380) | https://kubernetes.io/docs/concepts/architecture/control-plane-node-communication/ , 13-3 |
| 07:123 | kube-proxy는 iptables 또는 IPVS | 리눅스의 기본은 iptables. nftables는 1.33부터 정식. IPVS는 1.35에 폐기 예고. kube-proxy는 빼고 CNI가 대신할 수도 있다 | https://kubernetes.io/blog/2026/11/16/ipvs-removal/ , https://kubernetes.io/docs/concepts/architecture/ |
| 07:155 | watch로 변화에 반응하는 것이 level-triggered | 거꾸로다. level은 "무슨 일이 있었나"가 아니라 "지금 상태가 어떤가"를 보고 정한다는 뜻이다(16장) | https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md |
| 07:107~119 | 노드의 부품을 같은 급으로 늘어놓음 | kubelet과 containerd는 systemd 서비스이고, kube-proxy와 CNI는 데몬셋 파드다 | 실습 13-2 |
| 07:177~179 | 컨테이너가 뜨면 끝 | 샌드박스와 네트워크, 이미지, 시작, readiness, 엔드포인트슬라이스가 남아 있다. `Running`과 준비됨은 다르다 | 실습 13-1 |

- **빠진 것**: 컨트롤 플레인이 정적 파드로 도는 것, 심장 박동(Lease), 부품이 죽었을 때의 표, 듣는 포트.
- **살릴 것**: 요청이 API 서버에서 지나는 문(인증, 인가, 어드미션), 서로 부르지 않고 지켜보기만 하는 느슨한 짜임, 부품 표.

### 쓸 사실과 실습
- **실습 13-1. 파드 하나가 뜨기까지.** `kubectl apply`부터 준비까지 1.9초. 순서도의 번호로 쓴다. 이미지는 노드에 있었다.

| 번호 | 시각(초) | 일어난 일 | 한 부품 |
|---:|---:|---|---|
| 1 | 27.638 | `kubectl apply` 시작. 27.689에 디플로이먼트가 저장됨 | kubectl, API 서버 |
| 2 | 27.696 | 레플리카셋이 생김 | 컨트롤러 매니저(디플로이먼트) |
| 3 | 27.707 | 파드가 생김. 노드 칸은 비어 있고 `Pending` | 컨트롤러 매니저(레플리카셋) |
| 4 | 27.720 | 파드에 노드 이름이 적힘(`PodScheduled`) | 스케줄러 |
| 5 | 27.739 | kubelet이 받아 감(`Initialized`) | 그 노드의 kubelet |
| 6 | 28.342~28.441 | 샌드박스와 네트워크 준비(`PodReadyToStartContainers`) | containerd, CNI |
| 7 | 28.461~28.511 | `Pulled`, `Created`, `Started` | kubelet, containerd |
| 8 | 28.518 | `phase=Running`, IP가 적힘, 준비 안 됨. 엔드포인트슬라이스에도 `ready=false`로 오름 | kubelet, 컨트롤러 매니저 |
| 9 | 29.496 | readiness 통과. 엔드포인트슬라이스 `ready=true` | kubelet, 컨트롤러 매니저 |
| 10 | 29.511 | 디플로이먼트 `available 1` | 컨트롤러 매니저 |

**지울 때**: 50.080 요청 → 50.137 `deletionTimestamp`(요청 시각 + 30초) → 50.143 엔드포인트슬라이스 `ready=false, serving=true, terminating=true` → 50.148 `Killing` → **50.160 새 파드가 생김(옛 파드가 끝나기 전)** → 50.645 옛 파드가 끝남 → 51.786 새 파드 준비됨 → 51.832 옛 파드가 목록에서 사라짐. 18장이 이 순서를 이어 쓴다.
- **실습 13-2. 정적 파드.** 컨트롤 플레인 노드의 `/etc/kubernetes/manifests`에 `etcd.yaml`, `kube-apiserver.yaml`, `kube-controller-manager.yaml`, `kube-scheduler.yaml`이 있다. 이 네 파드의 주인(`ownerReferences`)은 노드이고 `hostNetwork: true`, 우선순위는 `system-node-critical`이다. CoreDNS는 디플로이먼트, kube-proxy와 kindnet은 데몬셋이다.
- 워커의 그 폴더에 파일을 하나 넣으면 `rb-static-saessak-worker`(이름 뒤에 노드 이름이 붙는다)가 저절로 생긴다. `kubectl delete`해도 3초 만에 다시 보이고 **컨테이너 ID가 그대로다.** 보이는 것은 거울일 뿐이라 진짜 컨테이너는 다시 시작하지도 않는다. 파일을 빼면 20초 안팎 뒤에 사라진다(`fileCheckFrequency` 20s).
- 그 폴더에 백업 파일을 두지 않는다. kubelet은 점으로 시작하지 않는 파일을 확장자와 상관없이 모두 읽는다. https://kubernetes.io/docs/tasks/configure-pod-container/static-pod/
- **13-3. 누가 누구에게 붙어 있나(노드에서 연결을 세었다)**: etcd 2379에 붙은 것은 kube-apiserver뿐이다. API 서버 6443에는 kubelet, kube-proxy, CNI, 컨트롤러 매니저, 스케줄러가 붙는다. 거꾸로 API 서버가 워커의 kubelet 10250에 붙어 있다. 듣는 포트: 6443(API 서버), 2379와 2380(etcd), 10250(kubelet), 10256(kube-proxy 상태), 10257(컨트롤러 매니저, 127.0.0.1만), 10259(스케줄러, 127.0.0.1만). https://kubernetes.io/docs/reference/networking/ports-and-protocols/
- **실습 13-4. 스케줄러가 하는 일은 노드 이름을 적는 것이다.** `schedulerName: nobody`로 만든 파드는 이벤트도 없이 `Pending`이다. 파드의 `binding`에 노드 이름을 손으로 적어 보내니 바로 `Running`이 됐다.
- **13-5. 부품이 죽으면**(https://kubernetes.io/docs/tasks/debug/debug-cluster/)

| 죽은 것 | 계속되는 것 | 못 하게 되는 것 |
|---|---|---|
| API 서버 | 이미 도는 파드와 서비스 | 새로 만들기, 고치기, 지우기. `kubectl`이 모두 실패한다 |
| etcd(자료를 잃음) | kubelet은 같은 파드를 계속 돌리고 서비스 규칙도 남는다 | API 서버가 뜨지 못한다. 손으로 되살려야 한다(50장) |
| 컨트롤러 매니저 | 도는 파드 | 죽은 파드 채우기, 롤아웃, 엔드포인트슬라이스 갱신 |
| 스케줄러 | 도는 파드 | 새 파드가 `Pending`으로 쌓인다 |
| kubelet | 그 노드에서 돌던 컨테이너 | 그 노드에 새 파드 띄우기. 약 50초 뒤 노드가 `NotReady`가 되고 약 5분 뒤 다른 노드에 새 파드가 뜬다 |
| 노드 | 다른 노드의 파드 | 그 노드의 파드가 멈춘다. 11-2의 시간이 걸린다 |

- **13-6. 조사하다 우연히 본 것.** 여럿이 쓰던 가상 머신이 붐빈 1분 반 동안 스케줄러와 컨트롤러 매니저가 두 번씩 죽었다 다시 떴다. API 서버가 늦어지니 리더 자리(Lease)를 제때 갱신하지 못했고, 그러면 스스로 끝나게 돼 있다. 그동안 CoreDNS, kube-proxy, 앱 파드의 `RESTARTS`는 모두 0이었다. "부품이 죽어도 앱은 돈다"의 실물이다. 일부러 만들지 않는다. 남은 이벤트와 기록: 02:03:51 `Lease/kube-scheduler … stopped leading`, 02:04:25 `"Leaderelection lost"`(종료 코드 1, kubelet이 다시 띄움), 02:04:53 컨트롤러 매니저 `"Failed to renew lease"`, 02:05:18과 02:05:24 `became leader`.
- **13-7. 숫자**: kubelet은 10초마다 `kube-node-lease`의 Lease를 갱신한다(기간 40초). 스케줄러와 컨트롤러 매니저의 리더 Lease는 15초다. 이 작은 클러스터에서 메모리는 API 서버 402Mi, etcd 82Mi, 컨트롤러 매니저 83Mi, 스케줄러 34Mi, kube-proxy 21Mi, CoreDNS 17Mi였다.

## 14장. 오브젝트와 매니페스트 (옛 08)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 08:96, 08:238 | 컨트롤러는 spec과 status를 비교한다 | 견주는 것은 spec과 **실제로 센 것**(라벨이 맞는 파드의 수 같은 것)이다. status는 본 것을 적어 두는 칸이다. 옛 글의 그림(98~105)은 맞다 | https://git.k8s.io/community/contributors/devel/sig-architecture/api-conventions.md |
| 08:116 | 네임스페이스가 리소스를 격리한다 | 이름, 권한, 할당량의 경계다. 네트워크는 막지 않는다(38장) | https://kubernetes.io/docs/concepts/overview/working-with-objects/namespaces/ |
| 08:131, 08:141 | 애너테이션은 길고 자유롭다 | 한 오브젝트의 애너테이션을 모두 더해 256KiB(262144바이트)까지다 | 실습 14-2 |
| 08:175 | etcd가 키마다 resourceVersion을 준다 | etcd 전체에서 하나로 오르는 번호다. 실습에서 `resourceVersion` 4071이 그 키의 `mod_revision` 4071과 같았다 | 실습 14-1 |
| 08:191 | 시크릿은 etcd에 base64로 저장된다 | 평문 그대로 저장된다 | 실습 14-1 |
| 08:201 | 베타 API는 기본으로 켜져 있다 | 1.22보다 먼저 나온 것만 빼고 꺼져 있다. 실습 클러스터의 `kubectl api-versions`에 내장 베타 API는 하나도 없다 | https://kubernetes.io/docs/reference/using-api/ |
| 08:206~224 | 정식 API도 폐기 뒤 정해진 기간만 동작한다 | 정식(GA) API는 쿠버네티스 1.x 안에서 없애지 않는다. 사라지는 것은 베타다(폐기 뒤 9개월 또는 세 판 가운데 긴 쪽) | https://kubernetes.io/docs/reference/deprecation-policy/ (주소가 옮겨졌다) |
| 08:226 | `extensions/v1beta1`의 디플로이먼트와 인그레스 | 디플로이먼트는 1.16, 인그레스는 1.22에서 사라졌다. 가장 최근에 사라진 것은 1.32의 `flowcontrol.apiserver.k8s.io/v1beta3`다 | https://kubernetes.io/docs/reference/using-api/deprecation-guide/ |

- **빠진 것**: 이름과 라벨의 글자 규칙, 권장 라벨, `ownerReferences`와 finalizer, `metadata.generation`, 셀렉터를 못 바꾼다는 것, 자주 보는 오류 메시지.
- **살릴 것**: 그룹과 판과 종류가 REST 주소가 되는 설명, 라벨과 애너테이션의 차이, 함께 고칠 때의 충돌(resourceVersion).

### 쓸 사실과 실습
- **실습 14-1. etcd 속.** 키는 `/registry/pods/r-b/farm-api-…`, `/registry/services/specs/r-b/farm-api`, `/registry/minions/saessak-worker`(노드의 옛 이름)처럼 생겼다. 막 만든 클러스터의 키 899개 가운데 495개가 이벤트였다. 값은 JSON이 아니라 `k8s\x00`으로 시작하는 이진 형식(protobuf)이고, 시크릿의 값 `ssak-1234`가 그 안에 그대로 보인다. 같은 시크릿을 `kubectl get -o yaml`로 보면 `c3Nhay0xMjM0`이다.
- **14-2. 이름과 라벨의 규칙(1.37 API 서버에 넣어 확인)**

| 무엇 | 길이 | 글자 |
|---|---|---|
| 대부분의 이름(컨피그맵, 디플로이먼트 등) | 253자까지 | 소문자, 숫자, `-`, `.` |
| 네임스페이스 | 63자까지 | 소문자, 숫자, `-`. 점은 안 된다(`must not contain dots`) |
| 서비스 | 63자까지 | 네임스페이스와 같다. 1.37부터 숫자로 시작해도 된다 |
| 라벨의 값 | 63자까지, 비어도 된다 | 영문 대소문자, 숫자, `-`, `_`, `.`. 한글과 빈칸은 안 된다 |
| 라벨의 키 | 이름 63자 + 앞에 붙는 도메인 253자 | `app.kubernetes.io/name`의 앞쪽이 도메인이다. `kubernetes.io/`와 `k8s.io/`는 예약돼 있다 |
| 애너테이션의 값 | 모두 더해 256KiB | 한글과 줄바꿈도 된다 |

https://kubernetes.io/docs/concepts/overview/working-with-objects/names/ , https://kubernetes.io/docs/concepts/overview/working-with-objects/labels/
- 처음부터 있는 네임스페이스: `default`, `kube-system`, `kube-public`, `kube-node-lease`. `kube-`로 시작하는 이름은 쓰지 않는다. 네임스페이스마다 `kubernetes.io/metadata.name` 라벨이 저절로 붙는다(38장이 쓴다).
- 권장 라벨 여섯: `app.kubernetes.io/`의 `name`, `instance`, `version`, `component`, `part-of`, `managed-by`. 강제가 아니다. https://kubernetes.io/docs/concepts/overview/working-with-objects/common-labels/
- `kubectl api-resources`는 73줄이다. 네임스페이스에 들지 않는 것: 노드, 네임스페이스, PV, 스토리지클래스, 클러스터롤.
- **14-3. 자주 보는 오류**

| 한 일 | 메시지 |
|---|---|
| 이름에 대문자나 `_` | `a lowercase RFC 1123 subdomain must consist of lower case alphanumeric characters, '-' or '.'` |
| 필드를 잘못 적음(`replica`) | `strict decoding error: unknown field "spec.replica"` |
| 사라진 API 판 | `no matches for kind "Deployment" in version "extensions/v1beta1"` |
| 셀렉터와 파드 라벨이 다름 | `` `selector` does not match template `labels` `` |
| 셀렉터를 바꿈 | `field is immutable`(지우고 다시 만들어야 한다) |
| 옛 번호로 덮어씀 | `Operation cannot be fulfilled … the object has been modified; please apply your changes to the latest version and try again` |

status를 `kubectl patch`로 고치면 오류 없이 `(no change)`가 된다. status는 따로 있는 문(subresource)으로만 고친다.
- **실습 14-4. 주인과 지우기.** 파드의 주인은 레플리카셋, 레플리카셋의 주인은 디플로이먼트다(`ownerReferences`, `controller: true`). https://kubernetes.io/docs/concepts/architecture/garbage-collection/
- 그냥 지우면(background) 주인이 먼저 사라지고 파드가 뒤따라 `Terminating`이 된다. `--cascade=foreground`는 주인에 `foregroundDeletion` finalizer가 붙어 자식이 끝날 때까지 남는다. `--cascade=orphan`은 레플리카셋과 파드를 남긴다.
- finalizer는 "지우기 전에 할 일이 남았다"는 표시다. `farm.example/backup`을 단 컨피그맵을 지우면 `deleted`라고 찍힌 뒤 멈추고(`error: timed out waiting for the condition`), `deletionTimestamp`만 찍힌 채 목록에는 평소처럼 보인다. 실제로 만나는 예는 쓰는 중인 디스크를 지키는 `kubernetes.io/pv-protection`이다(40장).
- **실습 14-5. `Terminating`에 걸린 네임스페이스.** 그 컨피그맵이 든 네임스페이스를 지우니 이렇게 걸렸다. finalizer를 비우자 3초 안에 사라졌다.
```text
r-b-stuck   Terminating   11s
status.conditions: NamespaceFinalizersRemaining=True
  "Some content in the namespace has finalizers remaining: farm.example/backup in 1 resource instances"
새로 만들기: … is forbidden: unable to create new content in namespace r-b-stuck because it is being terminated
```
finalizer를 손으로 떼기 전에 그 일을 맡은 컨트롤러가 도는지부터 본다. https://kubernetes.io/docs/concepts/overview/working-with-objects/finalizers/
- **14-6. 설명 보기**: `kubectl explain deployment.spec.replicas`는 `GROUP: apps`, `VERSION: v1`, `FIELD: replicas <integer>`, `Defaults to 1`을 보여 준다. `pod.spec.restartPolicy`는 `ENUM`으로 고를 수 있는 값 셋을 보여 준다.

## 15장. kubectl과 선언형 관리 (옛 09, 부록 imperative-drills의 1절)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 09:104, 09:116, 09:127, 09:265 | HPA가 바꾼 `replicas`를 apply가 지켜 준다 | 파일에 `replicas`가 있으면 되돌린다. 지키려면 파일에서 뺀다. 빼는 순서도 틀리면 1이 된다 | 실습 15-2 |
| 09:139 | 서버 쪽 적용이 지금의 방식 | 1.22부터 정식이지만 `kubectl apply`의 기본은 1.37과 1.38 모두 클라이언트 쪽이다(`--server-side=false`) | 두 판의 `kubectl apply --help` |
| 09:84 | create 뒤 apply는 위험하다 | 경고가 한 번 나오고 애너테이션이 저절로 붙는다. 다만 파일에 없는 칸은 지워지지 않고 남는다 | 실습 15-1 |
| 09:217 | `kubectl get all`이 주요 리소스를 한눈에 | 컨피그맵, 시크릿, 인그레스, PVC, 롤은 나오지 않는다 | 실습 |
| 09:228 | 이벤트로 원인을 본다 | 맞지만 1시간만 남는다(`--event-ttl` 기본 1h) | https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/ |
| 09:248 | `kubectl diff` | 다른 점이 있으면 종료 코드가 1이다. `set -e`를 쓰는 배포 스크립트가 멈춘다 | 실습 15-5 |
| 09:57, 09:207 | 문서 링크 둘 | 옮겨졌다: https://kubernetes.io/docs/concepts/workloads/management/ , https://kubernetes.io/docs/reference/kubectl/quick-reference/ | |
| imperative-drills:217 | 컨테이너 이름이 틀리면 아무 일도 일어나지 않는다 | `error: unable to find container named "nginx"`로 끝난다 | 실습 |
| cheatsheet:162 | `kubectl get endpoints` | 경고가 나온다: `v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice`. `endpointslices`로 바꾼다 | 실습 |

- **빠진 것**: 칸의 주인(managedFields)과 충돌 메시지, 이벤트가 사라지는 시간, 개인 설정 파일(kuberc), 남이 준 kubeconfig를 믿으면 안 되는 까닭.
- **살릴 것**: `--dry-run=client -o yaml`로 뼈대 뽑기. get, describe, explain, diff, apply로 이어지는 리듬. "지금 어느 클러스터인가"부터 보는 습관.

### 쓸 사실과 실습
- **실습 15-1. apply가 견주는 셋.** 클라이언트 쪽 apply는 파일, 지금 상태, 지난번에 적은 것(애너테이션 `kubectl.kubernetes.io/last-applied-configuration`)을 견준다. 지난번에 있었는데 이번 파일에 없는 칸은 지운다. 같은 파일을 다시 넣으면 `unchanged`, `kubectl create`를 두 번 하면 `AlreadyExists`다. https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/
- 서버 쪽 적용에는 이 애너테이션이 없다. 칸마다의 주인을 `managedFields`에 적는다. `kubectl get -o yaml`은 이것을 숨기므로 `--show-managed-fields`를 붙여야 보인다.
- **실습 15-2. replicas를 두고 다툴 때**

| 순서 | 결과 |
|---|---|
| 파일 `replicas: 2` apply → `scale --replicas=3` → 같은 파일 apply | **2로 돌아간다. 경고도 없다** |
| 다시 `scale --replicas=3` → 파일에서 `replicas`를 빼고 apply | **1이 된다**(지난번에 적었던 칸을 지웠으니 기본값) |
| 그다음 `scale --replicas=3` → `replicas`가 없는 같은 파일 apply | 3이 유지된다 |
| 서버 쪽: `replicas: 2` apply → `scale` 3 → 다시 apply | `error: Apply failed with 1 conflict: conflict with "kubectl" with subresource "scale" using apps/v1: .spec.replicas` |
| 서버 쪽: 파일에서 `replicas`를 빼고 apply | 칸의 주인이 따로 있으면(HPA나 `scale`이 한 번 고쳤으면) 3이 유지된다. 주인이 나뿐이면 지워지고 기본값 1이 된다(15장 담당이 다시 돌려 확인) |

HPA에 넘길 때의 안전한 순서는 https://kubernetes.io/docs/reference/using-api/server-side-apply/#transferring-ownership 에 있다. 29장과 숫자를 맞춘다.
- **실습 15-3. 두 관리자가 같은 칸을 적으면.** `farm-team`이 `region: chungbuk`을, `ops-team`이 `region: jeonnam`을 적었다(`kubectl apply --server-side --field-manager=…`).
```text
error: Apply failed with 1 conflict: conflict with "farm-team": .data.region
Please review the fields above--they currently have other managers. Here
are the ways you can resolve this warning:
* If you intend to manage all of these fields, please re-run the apply
  command with the `--force-conflicts` flag.
* If you do not intend to manage all of the fields, please edit your
  manifest to remove references to the fields that should keep their
  current managers.
* You may co-own fields by updating your manifest to match the existing
  value; …
```
- `--force-conflicts`를 주면 `region`의 주인이 `ops-team`으로 넘어간다(`managedFields`의 `f:region`이 옮겨 간다). 같은 값을 적으면 둘이 함께 주인이 된다.
- 충돌은 서버 쪽 적용끼리만 난다. `patch`, `edit`, `scale`은 묻지 않고 주인을 가져간다.
- **15-4. 개인 설정(kuberc)**: `~/.kube/kuberc`에 명령마다 기본 옵션을 적는다. 1.34 베타, 1.38부터 정식(`kubectl.config.k8s.io/v1`). 문서가 권하는 기본값이 `apply`의 `server-side: "true"`와 `delete`의 `interactive: "true"`다. 실습에서 켜 보니 지우기 전에 `Do you want to continue? (y/N)`를 물었다. https://kubernetes.io/docs/reference/kubectl/kuberc/
- **15-5. 출력들**
- `kubectl diff`: 바뀔 줄만 `-`와 `+`로 보인다(`- image: farm-api:1.0` / `+ image: farm-api:2.0`, `generation: 1`이 `2`로). 다르면 종료 코드 1, 같으면 0.
- `kubectl wait --for=condition=Available deployment/farm-api --timeout=40s` → `condition met`.
- `kubectl get pods`가 실제로 부르는 주소는 `/api/v1/namespaces/…/pods?limit=500`이다(`--v=6`으로 보인다).
- **15-6. kubeconfig**: 클러스터(어디로), 사용자(누구로), 문맥(둘과 네임스페이스의 묶음). 남이 준 kubeconfig는 열어 보고 쓴다. 접속할 때 실행할 명령을 적을 수 있어 악성 코드가 돌 수 있다. https://kubernetes.io/docs/concepts/configuration/organize-cluster-access-kubeconfig/

## 16장. 컨트롤러와 조정 루프 (옛 10)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 10:113 | 연결이 끊기면 list와 watch로 사본을 다시 채운다(resync). 주기적 list로 유실을 메운다 | 끊기면 마지막 `resourceVersion`부터 watch를 다시 건다. 그 번호가 너무 오래됐을 때만(410 `Expired`) 목록부터 다시 받는다(relist). resync는 손에 든 사본을 처리기에 다시 넘기는 것이고 API 서버에 묻지 않는다. 때마다 목록을 다시 받는 일은 없다 | https://git.k8s.io/community/contributors/devel/sig-api-machinery/controllers.md , client-go 1.37의 `shared_informer.go` |
| 10:51~52 | 매번 API 서버에 조회하는 그림 | 미리 받아 둔 사본에서 읽는다. 쓸 때만 API 서버로 간다. 옛 글의 4절과도 어긋난다 | 위와 같다 |
| 10:80 | 노드 컨트롤러가 파드를 정리 | 쫓아내는 일은 `taint-eviction-controller`가 맡는다 | https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/ |
| 10:133 | 작업 줄로 일을 직렬화한다 | 같은 이름의 오브젝트만 겹치지 않게 한다. 다른 것은 일꾼 여럿이 나란히 한다(디플로이먼트와 레플리카셋 모두 기본 5) | 위와 같다 |
| 10:133 | controller-runtime 링크 | 엉뚱한 쪽이다. https://github.com/kubernetes-sigs/controller-runtime | |

- **빠진 것**: 410과 relist, 작업 줄의 재시도 간격, `observedGeneration`, 여러 대가 뜬 컨트롤러 가운데 하나만 일하는 것(리더 선출), 라벨을 떼는 실험.
- **살릴 것**: 온도 조절기, 디플로이먼트가 레플리카셋에 맡기는 층, "apply 직후의 중간 상태는 정상이다", 수준(level)과 변화(edge).

### 쓸 사실과 실습
- **실습 16-1. 줄줄이 이어지는 컨트롤러**: 13-1의 표에서 2, 3, 4번이다. 이벤트의 `From`에 `deployment-controller`, `replicaset-controller`, `default-scheduler`, `kubelet`이 차례로 나온다.
- **실습 16-2. 셀렉터가 센다**
```text
$ kubectl label pod farm-api-6f6f6b85dc-2qsw9 app=quarantine --overwrite
farm-api-6f6f6b85dc-2qsw9   1/1   Running   27s   app=quarantine      (주인이 없어졌다. 계속 돈다)
farm-api-6f6f6b85dc-bxxlg   1/1   Running   4s    app=farm-api        (모자란 하나를 새로 만들었다)
farm-api-6f6f6b85dc-kcsml   1/1   Running   7s    app=farm-api
```
- 라벨을 되돌리면 셋이 되니 하나를 지운다. 문제가 난 파드를 서비스에서 떼어 살펴볼 때 쓰는 방법이다(57장).
- 라벨이 같은 파드를 손으로 만들면(`handmade`) 만들자마자 `Terminating`이 된다. 레플리카셋이 제 것으로 삼고 넘치는 수를 지웠다: `Deleted pod: handmade`.
- 레플리카셋만 3으로 늘려도 디플로이먼트가 곧 2로 되돌린다.
- **실습 16-3. watch의 실물.** `kubectl get --raw '/api/v1/namespaces/farm/pods?watch=1&resourceVersion=…'`은 한 줄에 하나씩 `{"type":"MODIFIED",…}`, `ADDED`, `DELETED`, `BOOKMARK`를 보낸다. 오래된 번호로 걸면 이렇게 끝난다. 이때 목록부터 다시 받는다. etcd의 옛 기록은 API 서버가 5분마다 정리한다(`--etcd-compaction-interval` 5m).
```text
{"type":"ERROR","object":{…"message":"too old resource version: 1 (4331)","reason":"Expired","code":410}}
```
1.37의 client-go는 처음 목록도 watch로 받는다(`sendInitialEvents=true`. 끝나면 `k8s.io/initial-events-end` 표시가 붙은 `BOOKMARK`가 온다). WatchList는 1.38부터 정식이다. https://kubernetes.io/docs/reference/using-api/api-concepts/
- **16-4. 숫자**: 재시도는 5밀리초에서 시작해 두 배씩, 길어야 1000초. 전체로는 초당 10건, 몰리면 100건(client-go의 `default_rate_limiters.go`). 컨트롤러 매니저의 resync는 12~24시간 사이(`--min-resync-period` 기본 12h). 컨트롤러 매니저 하나 안에 컨트롤러가 49개 있다(1.37의 `--controllers` 목록. 셋은 기본으로 꺼져 있다).
- **16-5. 직접 만든 자동화가 지킬 것**: apply가 끝난 것은 "적었다"일 뿐이다. `kubectl rollout status`나 `kubectl wait`로 기다린다. API로 직접 볼 때는 `status.observedGeneration`이 `metadata.generation`과 같아진 다음의 status를 믿는다. 디플로이먼트는 애너테이션만 바꿔도 `generation`이 오른다(실습).
- **16-6. 하나만 일한다**: 컨트롤러 매니저와 스케줄러는 여러 대를 띄워도 `kube-system`의 Lease를 쥔 하나만 일한다. 갱신하지 못하면 스스로 끝난다(13-6이 실제 모습이다).

## 48장. kubeadm으로 클러스터 세우기 (옛 11)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 11:23~38, 11:155~176, 11:319 | 컨트롤 플레인 다음에 etcd | 1.37의 차례는 48-1이다. etcd 매니페스트를 먼저 쓰고, kubelet이 뜨면서 정적 파드 넷을 한꺼번에 띄운다 | `kubeadm init --help` |
| 11:65~93, 11:314 | `overlay`, `br_netfilter`, `bridge-nf-call-iptables`를 반드시 | 지금 공식 문서가 요구하는 것은 `net.ipv4.ip_forward = 1` 하나다. 브리지에 파드를 붙이는 CNI(flannel의 기본)를 iptables 방식 kube-proxy와 쓸 때만 `br_netfilter`가 필요하고, 1.30부터 kubeadm은 이것을 검사하지 않는다. 실습 노드에는 이 설정이 없는데도 서비스가 된다 | https://kubernetes.io/docs/setup/production-environment/container-runtimes/ , https://github.com/flannel-io/flannel |
| 11:56~62 | 스왑을 꺼야 한다 | 끄거나 허용한다. kubelet의 기본이 거부(`failSwapOn: true`)인 것은 맞다. 1.34부터 스왑 지원이 정식이라 `failSwapOn: false`와 `memorySwap.swapBehavior: LimitedSwap`(기본은 `NoSwap`)으로 쓸 수 있다 | https://kubernetes.io/docs/concepts/cluster-administration/swap-memory-management/ |
| 11:101 | `apt-get install containerd` | 배포판에 든 판이 낡았다(Debian 13은 1.7.24, Ubuntu 24.04는 2.2.1). 둘 다 containerd 쪽의 지원이 끝난 판이다. containerd나 도커가 내는 2.3 이상을 쓴다 | https://containerd.io/releases/ |
| 11:105~113 | `plugins."io.containerd.grpc.v1.cri"` 아래의 `SystemdCgroup` | 2.x는 경로가 다르다(48-3). 옛 경로를 새 기본 설정에 붙이면 **경고 한 줄만 남기고 무시된다** | 실습 48-3 |
| 11:108 | kubelet의 드라이버도 맞춘다 | kubelet이 런타임에 물어 저절로 맞춘다(1.34부터 정식) | https://kubernetes.io/docs/setup/production-environment/container-runtimes/ |
| 11:126~136 | 패키지 저장소 v1.31 | 1.31은 2025-11-11에 지원이 끝났다. 저장소는 마이너 판마다 따로다: `https://pkgs.k8s.io/core:/stable:/v1.37/deb/`. 지금 1.37.0-1.1~1.37.4-1.1이 있다 | 저장소의 Packages로 확인 |
| 11:146~153 | `--control-plane-endpoint=10.0.0.10`(노드 IP) | DNS 이름을 쓴다. 이 옵션 없이 만든 클러스터를 나중에 여러 대로 늘리는 것은 kubeadm이 지원하지 않는다 | https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/ |
| 11:172 | `healthz` | `/livez`와 `/readyz` | |
| 11:216 | Calico v3.28.0 | 3.33.1(주소가 열리는 것을 확인) | |
| 11:302 | `busybox:1.28 nslookup kubernetes.default` | 1.28로만 된다. 새 busybox로는 전체 이름을 적는다 | 실습 |

- **빠진 것**: kubeadm 설정 파일(v1beta4), `super-admin.conf`, 컨트롤 플레인을 셋으로 늘리는 명령, `kubeadm reset`, cgroup v2 요구(1.35부터 cgroup v1 노드에서는 kubelet이 뜨지 않는다. `failCgroupV1` 기본 `true`), 토큰이 24시간 뒤 끝나는 것, 포트 표.
- **살릴 것**: init 직후 `NotReady`이고 CNI를 깔면 `Ready`가 되는 흐름, 노드가 토큰으로 인증서를 받아 오는 설명, 단계별 점검표.

### 쓸 사실과 실습
- **48-1. `kubeadm init`의 단계**(1.37의 `--help`): preflight → certs → kubeconfig → **etcd → control-plane → kubelet-start** → wait-control-plane → upload-config → upload-certs → mark-control-plane → bootstrap-token → kubelet-finalize → addon(CoreDNS, kube-proxy) → show-join-command. `kubeadm join`은 preflight → control-plane-prepare → kubelet-start → etcd-join → kubelet-wait-bootstrap → control-plane-join → wait-control-plane이고, 워커는 이 가운데 컨트롤 플레인과 etcd의 몫을 건너뛴다.
- **48-1b. 노드 준비의 지금 차례**(install-kubeadm 문서): `net.ipv4.ip_forward=1` → containerd 2.3 이상과 `SystemdCgroup = true` → 저장소 열쇠(`https://pkgs.k8s.io/core:/stable:/v1.37/deb/Release.key`)를 `/etc/apt/keyrings/`에, 주소를 `/etc/apt/sources.list.d/kubernetes.list`에 → `apt-get install kubelet kubeadm kubectl` → `apt-mark hold kubelet kubeadm kubectl` → `systemctl enable --now kubelet`. 이때 kubelet이 몇 초마다 죽었다 뜨는 것은 정상이다. kubeadm이 할 일을 알려 주기를 기다리는 것이다.
- **실습 48-2. 클러스터가 서는 순서**(kind도 안에서 kubeadm을 쓴다. 이벤트의 시각)
```text
01:27:02  컨트롤 플레인의 kubelet 시작, 정적 파드 넷
01:27:10  CoreDNS  FailedScheduling: 0/1 nodes are available: 1 node(s) had untolerated taint(s) …
          kube-proxy와 kindnet은 뜬다(노드 네트워크를 쓰고 테인트를 견딘다)
01:27:14  워커 둘이 등록됨
01:27:21  saessak-control-plane  NodeReady
01:27:28  saessak-worker, saessak-worker2  NodeReady
```
`kubectl get csr`에는 노드가 인증서를 받은 자취가 남아 있다: `kubernetes.io/kube-apiserver-client-kubelet   system:bootstrap:abcdef   Approved,Issued`.
- **실습 48-3. containerd 2.x의 cgroup 설정**
```toml
[plugins.'io.containerd.cri.v1.runtime'.containerd.runtimes.runc.options]
  SystemdCgroup = true
```
- 기본 설정(`containerd config default`)은 `version = 4`, `SystemdCgroup = false`다. `sed -i 's/SystemdCgroup = false/SystemdCgroup = true/'`는 그대로 통한다.
- 옛 경로를 덧붙였을 때: `level=warning msg="Ignoring unknown key in TOML for plugin" … plugin=io.containerd.grpc.v1.cri`, 값은 `false` 그대로. `version = 2`로 시작하는 옛 설정 파일을 통째로 쓰는 것은 저절로 옮겨져 통한다.
- kubelet의 기록: `"Using cgroup driver setting received from the CRI runtime" cgroupDriver="systemd"`.
- **48-4. kubeadm 설정**: `apiVersion: kubeadm.k8s.io/v1beta4`. v1beta3은 1.37에서 읽지 못한다(`your configuration file uses an old API spec: "kubeadm.k8s.io/v1beta3" … Please use kubeadm v1.36 instead and run 'kubeadm config migrate …'`). `extraArgs`는 이제 맵이 아니라 `- name:`과 `value:`의 목록이다. 기본값: 토큰 24시간, 인증서 `8760h`(1년), CA `87600h`(10년), 드라이버 `systemd`, `rotateCertificates: true`. 확인은 `kubeadm config validate --config 파일`. https://kubernetes.io/docs/reference/config-api/kubeadm-config.v1beta4/
- **48-5. 노드 붙이기**: 토큰이 끝났으면 `kubeadm token create --print-join-command`.
- **48-6. 컨트롤 플레인을 셋으로**: `kubeadm init --control-plane-endpoint "이름:포트" --upload-certs` 뒤 나머지에서 `kubeadm join … --control-plane --certificate-key …`. 올려 둔 인증서와 열쇠는 2시간 뒤 사라진다. etcd를 같은 노드에 두는 구성은 최소 셋, etcd를 따로 두는 구성은 셋과 셋이라 기계가 두 배다. https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/ha-topology/ , https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/high-availability/
- **48-7. 요구 사항**: 메모리 2GB 이상, 컨트롤 플레인 CPU 둘 이상, 노드마다 다른 이름과 MAC과 `product_uuid`. 포트: 컨트롤 플레인 6443, 2379~2380, 10250, 10257, 10259. 노드 10250, 10256, 30000~32767. https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/install-kubeadm/

## 49장. 판 올리기와 노드 점검 (옛 12)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 12:185 | PDB가 `kubectl delete pod`도 막는다 | 막지 않는다 | 실습 49-1, https://kubernetes.io/docs/concepts/workloads/pods/disruptions/ |
| 12:188~202 | PDB 컨트롤러가 허용하거나 거부한다 | API 서버가 PDB의 `status.disruptionsAllowed`를 보고 429로 거절한다. 컨트롤러는 그 숫자를 세어 둘 뿐이다 | 1.37의 `eviction.go` |
| 12:80~86, 12:219~231 | 패키지만 새 판으로 올린다 | **패키지 저장소의 주소부터 다음 마이너 판으로 바꿔야 한다.** 빠뜨리면 apt가 새 판을 찾지 못한다 | https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/change-package-repository/ |
| 12:65, 12:227 | 노드에서 kube-proxy를 올린다 | kube-proxy는 데몬셋이다. 컨트롤 플레인이 모두 올라간 뒤 kubeadm이 함께 올린다 | https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/ |
| 12:146 | `--ignore-daemonsets`가 없으면 멈춘다 | 오류를 내고 끝난다. `--force`(주인 없는 파드)도 빠졌다 | 실습 49-2 |
| 12:150 | 하나씩 축출한다 | 노드의 파드 모두에 한꺼번에 축출을 요청한다 | 실습 49-1, `drain.go` |
| 12:258 | `kubectl get pods -A \| grep -v Running` | 머리줄과 `Completed`가 섞인다. `--field-selector=status.phase!=Running,status.phase!=Succeeded` | |

- **빠진 것**: 저장소 주소 바꾸기, 되풀이해 실행해도 되는 것(실패하면 다시), 사라질 API를 찾는 지표, 새 노드로 갈아 끼우는 방식과의 비교, 판마다의 지원 기간.
- **살릴 것**: 컨트롤 플레인 먼저, 마이너 판은 하나씩, 올리기 전 점검표.

### 쓸 사실과 실습
- **49-0. 판과 지원 기간**(https://kubernetes.io/releases/ , https://kubernetes.io/releases/patch-releases/). 한 해에 세 번쯤 나온다(2026년은 4월 22일, 8월 26일, 12월 16일). 저마다 14개월쯤 돌본다(1년과 마무리 두 달). 패치는 달마다 나온다.

| 판 | 나온 날 | 마무리 기간 시작 | 끝 |
|---|---|---|---|
| 1.38 | 2026-12-16 | 2027-12-28 | 2028-02-28 |
| 1.37 | 2026-08-26 | 2027-08-28 | 2027-10-28 |
| 1.36 | 2026-04-22 | 2027-04-28 | 2027-06-28 |
| 1.35 | 2025-12-17 | 2026-12-28 | 2027-02-28 |

**어긋나도 되는 판**(https://kubernetes.io/releases/version-skew-policy/)

| 부품 | API 서버보다 |
|---|---|
| 다른 API 서버(여러 대일 때) | 가장 새것과 옛것의 차이가 하나까지 |
| 컨트롤러 매니저, 스케줄러 | 같거나 하나 아래. 높으면 안 된다 |
| kubelet | 셋 아래까지. 높으면 안 된다 |
| kube-proxy | 셋 아래까지. 같은 노드의 kubelet과는 위아래로 셋까지 |
| kubectl | 하나 위아래 |

API 서버는 마이너 판을 건너뛸 수 없다. kubelet은 셋까지 뒤처져도 되니 컨트롤 플레인을 하나씩 세 번 올리는 동안 노드는 한 번만 바꿀 수도 있다.
- **실습 49-1. 노드 비우기.** 복제본 3, `minAvailable: 2`, 그 노드에 파드 둘(다른 네임스페이스의 파드가 함께 쫓겨난 줄은 뺐다. 1.3).
```text
$ kubectl drain saessak-worker2 --pod-selector=app=farm-api --ignore-daemonsets
node/saessak-worker2 cordoned
evicting pod r-b/farm-api-6f6f6b85dc-q82ck
evicting pod r-b/farm-api-6f6f6b85dc-7m27b
error when evicting pods/"farm-api-6f6f6b85dc-q82ck" -n "r-b" (will retry after 5s): Cannot evict pod as it would violate the pod's disruption budget.
pod/farm-api-6f6f6b85dc-7m27b evicted
evicting pod r-b/farm-api-6f6f6b85dc-q82ck
pod/farm-api-6f6f6b85dc-q82ck evicted
node/saessak-worker2 drained                       (모두 8초)
$ kubectl get node saessak-worker2
saessak-worker2   Ready,SchedulingDisabled   <none>   20m   v1.37.0
```
- 막아 두면(cordon) 테인트 `node.kubernetes.io/unschedulable:NoSchedule`이 붙는다. `uncordon`해도 옮겨 간 파드는 돌아오지 않는다.
- 이어서 `kubectl delete pod -l app=farm-api`를 치니 PDB가 있는데도 셋이 한꺼번에 지워졌다.
- 복제본 1에 `minAvailable: 1`이면 `ALLOWED DISRUPTIONS`가 0이라 노드를 영영 못 비운다(28장).
- **실습 49-2. drain이 거절하는 까닭**

| 메시지 | 붙일 옵션 | 뜻 |
|---|---|---|
| `cannot delete DaemonSet-managed Pods (use --ignore-daemonsets to ignore)` | `--ignore-daemonsets` | 데몬셋 파드는 두고 간다 |
| `cannot delete Pods with local storage (use --delete-emptydir-data to override)` | `--delete-emptydir-data` | emptyDir의 내용이 사라진다 |
| `cannot delete Pods that declare no controller (use --force to override)` | `--force` | 다시 만들어 줄 주인이 없다. 지우면 끝이다 |

`--dry-run=server`를 붙이면 막지 않고 명단만 본다.
- **실습 49-3. `kubeadm upgrade plan`**(1.37.0에서)
```text
[upgrade/versions] Cluster version: 1.37.0
… remote version is much newer: v1.38.0; falling back to: stable-1.37
[upgrade/versions] Target version: v1.37.4
Components that must be upgraded manually after you have upgraded the control plane …
kubelet                   saessak-control-plane   v1.37.0   v1.37.4
Upgrade to the latest version in the v1.37 series:
kube-apiserver            saessak-control-plane   v1.37.0   v1.37.4
kube-proxy                                        1.37.0    v1.37.4
CoreDNS                                           v1.14.6   v1.14.6
etcd                      saessak-control-plane   3.7.0-0   3.7.0-0
```
- **49-4. 1.37에서 1.38로 올리는 차례**(문서. 돌려 보지 않았다)
1. 릴리스 노트를 읽고 백업한다. 지금 판의 마지막 패치로 먼저 올린다. 그다음 패키지 저장소의 주소를 `v1.38`로 바꾼다.
2. 첫 컨트롤 플레인: kubeadm 패키지를 올리고 `kubeadm upgrade plan`, `kubeadm upgrade apply v1.38.x`, CNI, 노드 비우기, kubelet과 kubectl 패키지, `systemctl daemon-reload`, `systemctl restart kubelet`, `uncordon`.
3. 나머지 컨트롤 플레인: 같은 차례에서 `apply` 대신 `kubeadm upgrade node`.
4. 워커: kubeadm 패키지, `kubeadm upgrade node`, 노드 비우기, kubelet, `uncordon`. 하나씩 또는 몇 대씩.
- kubelet의 마이너 판을 올리기 전에는 **반드시** 노드를 비운다. `kubeadm upgrade`는 컨트롤 플레인의 인증서도 함께 갱신한다. 중간에 실패하면 같은 명령을 다시 쳐도 된다. 옛 매니페스트는 `/etc/kubernetes/tmp/`에 남는다.
- 공식 문서는 노드를 비운 뒤 **새 노드로 바꾸는 것**과 그 자리에서 kubelet을 올리는 것을 나란히 적는다. https://kubernetes.io/docs/tasks/administer-cluster/cluster-upgrade/
- **49-5. 사라질 API 찾기**: `kubectl get --raw /metrics | grep apiserver_requested_deprecated_apis`. 실습에서 `{group="",resource="endpoints",version="v1",removed_release=""} 1`이 나왔다(누군가 옛 Endpoints를 부른다). `kubectl`의 `Warning:` 줄도 단서다. `kubectl convert`는 기본으로 들어 있지 않은 플러그인이다.
- **49-6. 1.38에서 바뀐 것**(개선 69가지: 정식 12, 베타 28, 알파 29). 정식: 파드 단위 자원 요청과 그 제자리 조정(25, 30장), kuberc(15장), WatchList(16장), `exec`와 `port-forward`의 웹소켓. 사라짐: `metrics.k8s.io/v1alpha1`, `apidiscovery.k8s.io/v2beta1`, 정식이 된 지 오래된 기능 게이트들(`NodeSwap` 등). etcd 기본 3.7.3. `kubectl drain`이 노드에 `DrainInProgress`, `Drained` 조건을 적는 것은 알파이고 `KUBECTL_DRAIN_NODE_CONDITIONS=true`일 때만이다. https://kubernetes.io/blog/2026/12/16/kubernetes-v1-38-release/

## 50장. etcd 백업과 되살리기 (옛 13)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 13:99, 13:252 | `etcdctl snapshot status` | `etcdutl snapshot status`. 3.7의 `etcdctl snapshot status 파일`은 도움말만 찍고 **종료 코드 0**이라 스크립트가 성공으로 안다 | 실습 50-2 |
| 13:154, 13:254 | `etcdctl snapshot restore` | `etcdutl snapshot restore`. `etcdctl`로 하면 실패한다(종료 코드는 치는 법에 따라 0일 때도 있다. 2026-12-28 다시 확인) | 실습 50-2 |
| 13:48, 13:67, 13:154 | `ETCDCTL_API=3` | 필요 없다. 3.7은 이 변수를 보지 않는다 | 실습 |
| 13:60 | 노드에서 `etcdctl`을 친다 | kubeadm 노드에는 없다. etcd 파드 안에 있고 그 이미지에는 셸도 없다. `kubectl -n kube-system exec etcd-… -- etcdctl …`로 부른다 | 실습 |
| 13:108 | 데이터 폴더 복사는 안 된다 | 돌고 있는 etcd에서는 맞다. 멈춘 etcd의 `member/snap/db`는 복사해 쓸 수 있다(되살릴 때 `--skip-hash-check`) | https://kubernetes.io/docs/tasks/administer-cluster/configure-upgrade-etcd/ |
| 13:116~118 | cron 줄을 `\`로 이어 적음 | 돌아가지 않는다. crontab의 명령은 줄바꿈에서 끝난다. `%`도 `\%`로 적어야 한다 | https://man7.org/linux/man-pages/man5/crontab.5.html |
| 13:147~151 | 정적 파드 매니페스트를 빼고 되살린다 | API 서버를 **모두** 멈추고, 되살린 뒤 스케줄러와 컨트롤러 매니저와 kubelet도 다시 띄운다 | 위 쿠버네티스 문서 |
| 13:158 | etcd 매니페스트의 폴더만 바꾼다 | `kubeadm-config`의 `etcd.local.dataDir`도 바꾼다. 안 그러면 다음 `kubeadm upgrade`가 옛 폴더로 되돌린다 | 위 쿠버네티스 문서 |
| 13:221 | 실수로 지운 리소스는 스냅샷으로 되살린다 | 클러스터 전체가 그 시점으로 돌아간다. 몇 개를 지운 것이라면 Git의 매니페스트를 다시 넣는다 | 50-5 |
| 13:219~225 | 복구 시간 숫자 | 근거가 없다. 직접 재라고 쓴다 | |

- **빠진 것**: `--bump-revision`과 `--mark-compacted`, `/etc/kubernetes/pki`(특히 `ca.key`, `sa.key`)를 따로 백업해야 하는 것, 볼륨 안의 자료는 스냅샷에 없는 것, 여러 대일 때는 같은 스냅샷으로 멤버마다 되살리는 것.
- **살릴 것**: "되살려 본 적 없는 백업은 백업이 아니다", 스냅샷 암호화와 다른 곳에 두기, 홀수로 두는 까닭.

### 쓸 사실과 실습
- **50-1.** 무엇이 들어 있나는 14-1에 있다. 상태 보기: `etcdctl endpoint health` → `is healthy: successfully committed proposal: took = 14.650475ms`. `endpoint status -w table`은 `VERSION 3.7.0`, `DB SIZE 9.5 MB`, `IN USE 8.0 MB`, `QUOTA 2.1 GB`, `IS LEADER true`를 보여 준다(열이 많아 나눠 싣는다).
- **실습 50-2. 스냅샷 뜨기**(공용 클러스터의 etcd 파드에서. 9.5MB에 0.18초)
```text
$ etcdctl … snapshot save /var/lib/etcd/snap.db
Snapshot saved at /var/lib/etcd/snap.db
Server version 3.7.0
$ etcdutl snapshot status /var/lib/etcd/snap.db -w table
┌─────────┬──────────┬────────────┬────────────┬─────────┐
│  HASH   │ REVISION │ TOTAL KEYS │ TOTAL SIZE │ VERSION │
├─────────┼──────────┼────────────┼────────────┼─────────┤
│ f9dfca0 │     3938 │        900 │     9.5 MB │   3.7.0 │
└─────────┴──────────┴────────────┴────────────┴─────────┘
```
- 접속 옵션 셋: `--cacert=/etc/kubernetes/pki/etcd/ca.crt`, `--cert=…/server.crt`, `--key=…/server.key`.
- 스냅샷 파일에서 시크릿의 값 `ssak-1234`가 `grep`으로 나온다. 스냅샷은 비밀값 묶음으로 다룬다.
- **실습 50-3. 되살리면 번호가 뒤로 간다**(따로 띄운 etcd 하나에서)

| 한 일 | 번호(revision) | 키 |
|---|---:|---:|
| 키 20개를 넣고 스냅샷 | 21 | 20 |
| 10개를 더 넣고 하나를 지움 | 32 | 29 |
| `etcdutl snapshot restore snap.db --data-dir d2`로 띄움 | **21** | 20(지운 것이 살아나고 새것은 없다) |
| 32까지 본 손님이 33부터 지켜보는 동안 셋을 더 넣음 | 24 | 손님은 **하나도 못 본다. 오류도 없다** |
| `--bump-revision 1000000000 --mark-compacted`로 되살림 | 1000000021 | 20 |
| 같은 손님이 33부터 지켜봄 | | `watch was canceled (etcdserver: mvcc: required revision has been compacted)` |

마지막 줄의 오류가 바라던 것이다. 컨트롤러가 사본이 낡은 것을 알고 목록부터 다시 받는다(16-3의 410). etcd 문서는 쿠버네티스를 되살릴 때 이 옵션을 강하게 권하고(쿠버네티스 문서의 예에는 빠져 있다), 10억은 초당 1,500번보다 덜 쓰는 클러스터에서 일주일 지난 스냅샷까지 넉넉하다고 한다. https://etcd.io/docs/v3.7/op-guide/recovery/ . 이미 있는 폴더에는 되살리지 못한다(`data-dir "…" not empty or could not be read`).
- **50-4. 되살리는 차례**(문서): API 서버를 모두 멈춘다(정적 파드 매니페스트를 폴더 밖으로) → 멤버마다 `etcdutl snapshot restore`로 새 폴더를 만든다 → etcd 매니페스트의 `hostPath`와 `kubeadm-config`의 폴더를 새 것으로 → etcd → API 서버 → 스케줄러, 컨트롤러 매니저, kubelet 다시 시작. 문서에는 etcd 파드를 `kubectl delete pod`로 다시 띄우라는 줄이 있는데, 거울 파드를 지워도 컨테이너는 다시 시작하지 않는다(실습 13-2). kubelet은 바뀐 매니페스트를 20초 안팎에 스스로 알아챈다.
- **50-5. 이것으로 충분한가.** 실습 클러스터의 스냅샷(나중에 다시 뜬 것, 17MB)을 따로 되살려 보니 스냅샷 전에 만든 컨피그맵은 있고 뒤에 만든 것은 없었다. 스냅샷에 없는 것: 볼륨 안의 자료, 인증서와 열쇠(`/etc/kubernetes/pki`), 이미지. 매니페스트는 Git에 있어야 한다. 관리형(EKS)에서는 etcd에 손댈 수 없으니 이 장의 방법을 쓰지 못한다.
- **50-6. 몇 대를 잃어도 되나**(https://etcd.io/docs/v3.7/faq/): 1대는 0, 3대는 1, 4대도 1, 5대는 2, 7대는 3. SSD를 권한다. 과반을 잃으면 새로 만들거나 바꿀 수 없지만 이미 뜬 파드는 계속 돈다.

## 51장. 인증서와 접속 권한 (옛 14)
### 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 14:278 | `kubectl auth can-i … --as=alice`로 확인 | 그룹(dev)에 준 권한은 이렇게 하면 `no`다. `--as=alice --as-group=dev`라야 `yes` | 실습 |
| 14:33 | CA가 kubelet 인증서에 서명한다 | 클러스터 CA가 서명하는 것은 kubelet의 클라이언트 인증서다. 10250번의 서버 인증서는 노드가 스스로 서명한 것이 기본이다 | 실습 51-1, https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/ |
| 14:64 | `ca.key`나 `sa.key`가 새면 admin 인증서를 위조한다 | `ca.key`는 아무 사용자의 인증서, `sa.key`는 아무 서비스 어카운트의 토큰을 위조할 수 있다 | https://kubernetes.io/docs/setup/best-practices/certificates/ |
| 14:287 | 인증서 자체 폐기는 까다롭다 | 하나만 골라 폐기하는 방법이 없다. 사람에게는 OIDC를 권한다 | https://kubernetes.io/docs/concepts/security/hardening-guide/authentication-mechanisms/ |
| 14:288 | admin.conf는 사실상 cluster-admin | 맞다. 1.29부터는 그룹 `kubeadm:cluster-admins`에 RBAC으로 준 것이라 클러스터롤바인딩을 지우면 거둘 수 있다. `super-admin.conf`(`system:masters`)는 RBAC을 건너뛴다 | https://kubernetes.io/docs/setup/production-environment/tools/kubeadm/create-cluster-kubeadm/ |
| 14:42~53, 14:77~84 | 파일 목록과 `check-expiration` 출력 | etcd 쪽 클라이언트 인증서 둘과 `super-admin.conf`, `CERTIFICATE AUTHORITY` 열이 빠졌다 | 실습 51-2 |
| 14:118~122 | 매니페스트를 뺐다 넣는다 | 맞다. 20초 기다려야 하고, 컨트롤 플레인이 여럿이면 모두에서 한다 | 위 kubeadm-certs 문서 |

- **빠진 것**: 갱신이 저절로 되는 것과 안 되는 것의 구분, 인증서를 받는 요청(CSR)의 실제 흐름, 권한을 거둬도 신원은 남는다는 것.
- **살릴 것**: CN이 사용자이고 O가 그룹이라는 것, 쿠버네티스에 사용자 오브젝트는 없다는 것.

### 쓸 사실과 실습
- **실습 51-1. 누가 누구에게 보이나**

| 파일 | 주체 | 쓰는 곳 |
|---|---|---|
| `apiserver.crt` | SAN에 `kubernetes`, `kubernetes.default.svc.cluster.local`, 10.96.0.1, 노드 이름과 주소 | 손님이 API 서버를 확인 |
| `apiserver-kubelet-client.crt` | API 서버 | kubelet 10250에 걸 때 |
| `apiserver-etcd-client.crt` | API 서버 | etcd에 걸 때 |
| `kubelet-client-current.pem` | `O=system:nodes, CN=system:node:saessak-worker` | kubelet이 API 서버에 걸 때 |
| kubelet의 서버 인증서 | 발급자가 `CN=saessak-control-plane-ca@…`(스스로 서명) | 10250번 |
| `admin.conf` | `O=kubeadm:cluster-admins, CN=kubernetes-admin` | 관리자 |
| `super-admin.conf` | `O=system:masters, CN=kubernetes-super-admin` | RBAC이 망가졌을 때만. `kubeadm init`을 한 노드에만 있다 |

- **실습 51-2. 만료일**
```text
$ kubeadm certs check-expiration
CERTIFICATE                EXPIRES                  RESIDUAL TIME   CERTIFICATE AUTHORITY   EXTERNALLY MANAGED
admin.conf                 Dec 24, 2027 01:26 UTC   364d            ca                      no
apiserver-etcd-client      Dec 24, 2027 01:26 UTC   364d            etcd-ca                 no
…
CERTIFICATE AUTHORITY   EXPIRES                  RESIDUAL TIME   EXTERNALLY MANAGED
ca                      Dec 21, 2036 01:26 UTC   9y              no
```
- **51-3. 저절로 되는 것과 안 되는 것**(https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/)

| 저절로 | 손으로 |
|---|---|
| kubelet의 클라이언트 인증서(`rotateCertificates: true`) | 컨트롤 플레인의 인증서: `kubeadm certs renew all` 뒤 정적 파드 넷을 다시 띄운다 |
| `kubeadm upgrade`를 하면 컨트롤 플레인의 인증서도 함께 | 내 컴퓨터에 복사해 둔 kubeconfig: 갱신 뒤 다시 복사한다 |
| | CA(10년): kubeadm이 바꿔 주지 않는다 |

한 해에 한 번 넘게 판을 올리면 만날 일이 없고, 한 해 넘게 손대지 않은 클러스터가 어느 날 멈춘다.
- **실습 51-4. 인증서로 신원 만들기**: 열쇠와 요청서를 만들고(`openssl req -subj "/CN=alice/O=dev"`) `CertificateSigningRequest`로 낸다(`signerName: kubernetes.io/kube-apiserver-client`, `expirationSeconds: 86400`. 가장 짧게 10분) → `Pending` → `kubectl certificate approve` → `Approved,Issued` → `kubectl config set-cluster`, `set-credentials`, `set-context`.
```text
$ kubectl auth whoami
Username   alice
Groups     [dev system:authenticated]
$ kubectl get pods
Error from server (Forbidden): pods is forbidden: User "alice" cannot list resource "pods" in API group "" in the namespace "r-b"
```
`dev` 그룹에 `edit`을 주는 롤바인딩을 만들자 그 네임스페이스에서만 됐고 노드 조회와 다른 네임스페이스는 여전히 `Forbidden`이다. **롤바인딩과 CSR을 지운 뒤에도 `whoami`는 여전히 alice다.** 권한은 거둘 수 있지만 신원은 만료일까지 남는다. 승인된 CSR 오브젝트는 1시간 뒤 저절로 지워진다. 더 짧은 길: `kubeadm kubeconfig user --client-name alice --org dev --validity-period 24h`. https://kubernetes.io/docs/tasks/tls/certificate-issue-client-csr/ , https://kubernetes.io/docs/reference/access-authn-authz/certificate-signing-requests/

## 52장. 관리형 쿠버네티스 (새로 쓰는 장)
모두 공식 문서와 AWS의 공개 가격표로 확인했다(2026-12-24). 접속해 보지 않았다.
- **52-1. 나눠 맡기**

| AWS가 맡는다 | 내가 맡는다 |
|---|---|
| API 서버 둘 이상과 etcd 셋을 세 가용 영역에 두고, 고장 나면 바꾸고, 늘린다 | 언제 판을 올릴지 정하기. 노드 그룹의 판은 따로 올린다 |
| 컨트롤 플레인의 패치와 etcd 백업 | 내가 지운 오브젝트를 되살리기(Git, 백업 도구) |
| 가용성 약속(SLA) 99.95% | 노드의 운영체제 패치, 보안 그룹, 애드온의 판, 앱, 권한 |

https://docs.aws.amazon.com/eks/latest/userguide/eks-architecture.html , https://docs.aws.amazon.com/eks/latest/userguide/security.html , https://aws.amazon.com/eks/sla/ . 컨트롤 플레인의 로그는 기본으로 꺼져 있다. https://docs.aws.amazon.com/eks/latest/userguide/control-plane-logs.html
- **52-2. 노드를 맡기는 정도**(https://docs.aws.amazon.com/eks/latest/userguide/eks-compute.html)

| 방식 | AWS가 하는 것 | 내가 하는 것과 못 하는 것 | 따로 드는 돈 |
|---|---|---|---|
| 관리형 노드 그룹 | 만들기, 바꾸기, 갈아 끼울 때 노드 비우기(PDB를 지킨다) | 새 이미지로 올리는 것은 내가 시작한다. 영역 균형 맞추기와 줄이기 때는 PDB를 지키지 않는다 | 없다(EC2 값만) |
| Auto Mode | 노드 고르기, 늘리고 줄이기, 패치, 로드밸런서와 디스크와 DNS 부품 | 노드에 SSH로 못 들어간다. 노드는 길어야 21일 산다 | EC2 값의 12%쯤(m7i.large $0.01487/시간) |
| Fargate | 파드마다 작은 가상 머신. 노드가 보이지 않는다 | 데몬셋, 특권 컨테이너, GPU, EBS, HostPort를 못 쓴다. 사설 서브넷만 | vCPU $0.04656/시간, 메모리 GB $0.00511/시간 |

Karpenter를 직접 까는 길은 30장이 맡는다. https://docs.aws.amazon.com/eks/latest/userguide/managed-node-groups.html , https://docs.aws.amazon.com/eks/latest/userguide/automode.html , https://docs.aws.amazon.com/eks/latest/userguide/fargate.html
- **52-3. 클라우드와 만나는 곳**

| 무엇 | 사실 | 출처 |
|---|---|---|
| 파드의 주소 | VPC의 진짜 사설 주소를 쓴다. 그래서 노드 크기가 파드 수를 정한다: `ENI 수 × (ENI마다 주소 - 1) + 2`. t3.small 11, t3.medium 17, t3.large 35, m7g.large 29, m7i.xlarge 58. 주소를 묶음(prefix)으로 받으면 늘어난다. 서브넷의 주소가 바닥날 수 있다 | https://docs.aws.amazon.com/eks/latest/userguide/choosing-instance-type.html , https://docs.aws.amazon.com/eks/latest/userguide/cni-increase-ip-addresses.html |
| 로드밸런서 | AWS Load Balancer Controller를 깔아야 인그레스는 ALB, `type: LoadBalancer`는 NLB가 된다. 없으면 옛 방식의 Classic 로드밸런서가 생긴다. 게이트웨이 API도 된다(2.14부터) | https://docs.aws.amazon.com/eks/latest/userguide/aws-load-balancer-controller.html |
| 디스크 | EBS CSI 드라이버를 애드온으로 깔고 IAM 권한을 줘야 한다. 빠뜨리면 PVC가 `could not create volume in EC2: UnauthorizedOperation`에 걸린다. Auto Mode에는 들어 있지만 스토리지클래스를 만들어 주지 않고, 이름도 `ebs.csi.eks.amazonaws.com`으로 다르다(보통은 `ebs.csi.aws.com`) | https://docs.aws.amazon.com/eks/latest/userguide/ebs-csi.html , https://docs.aws.amazon.com/eks/latest/userguide/create-storage-class.html |
| 파드의 권한 | Pod Identity를 권한다(노드마다 에이전트. 리눅스 EC2 노드만). Fargate와 EKS 밖에서는 IRSA(클러스터마다 OIDC 공급자를 등록)를 쓴다 | https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html , https://docs.aws.amazon.com/eks/latest/userguide/service-accounts.html |
| 사람의 권한 | access entry. `aws-auth` 컨피그맵은 옛 방식이다 | https://docs.aws.amazon.com/eks/latest/userguide/access-entries.html |

- **52-4. 서울 리전의 값**(2026-12-10~23에 게시된 공개 가격표, 달러, 세금 전)

| 항목 | 값 | 새는 까닭 |
|---|---|---|
| 컨트롤 플레인 | 시간당 $0.10(한 달 730시간에 $73) | 개발용 클러스터를 여럿 두면 곱해진다 |
| 연장 지원 | 시간당 $0.50이 더 붙어 $0.60(한 달 $438) | 판을 올리지 않으면 저절로 넘어간다 |
| 노드 | t3.medium $0.052, t3.large $0.104, m7g.large $0.1003 | 요청을 크게 적으면 빈 노드가 는다(25장) |
| NAT 게이트웨이 | 시간당 $0.059, 지나간 1GB마다 $0.059 | 이미지를 밖에서 받을 때마다 |
| 로드밸런서 | ALB와 NLB 시간당 $0.0225, 쓴 만큼 $0.008(ALB)과 $0.006(NLB) | 서비스마다 하나씩 만들 때 |
| 공인 IPv4 | 하나에 시간당 $0.005 | 로드밸런서와 NAT에도 붙는다 |
| 가용 영역 사이 | 1GB에 $0.01을 보내는 쪽과 받는 쪽 모두 | 서비스가 영역을 가리지 않고 나눠 보낸다(32장) |
| 인터넷으로 | 1GB에 $0.126(한 달 100GB까지 무료) | |
| 디스크, 로그 | gp3 1GB에 한 달 $0.0912, CloudWatch 로그 1GB에 $0.76 | 켜 둔 컨트롤 플레인 로그 |

계산 예(이 표로 셈한 것): 컨트롤 플레인 73 + t3.medium 둘 75.92 + NAT 하나 43.07 + ALB 하나 16.43 + 공인 IPv4 셋 10.95 + gp3 40GB 3.65 = 한 달 약 $223. 오가는 자료와 로그는 빼고다. https://aws.amazon.com/eks/pricing/
- **52-5. 지원 기간**: 판마다 표준 14개월과 연장 12개월. 1.37은 2026-10-01에 나와 표준이 2027-12-01, 연장이 2028-12-01까지다. 지금 표준은 1.37, 1.36, 1.35이고 연장은 1.34, 1.33, 1.32다. 업그레이드 정책의 기본이 `EXTENDED`라 가만히 두면 연장 요금이 붙고, 연장까지 끝나면 저절로 올라간다. 마이너 판은 하나씩 올리고, 올린 뒤 7일 안에는 되돌릴 수 있다. https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html , https://docs.aws.amazon.com/eks/latest/userguide/update-cluster.html
- **52-6. GKE와 AKS의 다른 점**
- GKE: 시간당 $0.10, 연장 지원이면 $0.60. 결제 계정마다 한 달 $74.40을 깎아 준다(Autopilot이나 영역 하나짜리 클러스터 하나 값). Autopilot은 노드가 아니라 파드가 요청한 자원으로 값을 매긴다. 판을 저절로 올린다. https://cloud.google.com/kubernetes-engine/pricing , https://docs.cloud.google.com/kubernetes-engine/docs/release-schedule
- AKS: 컨트롤 플레인이 무료인 등급(SLA 없음, 노드 10대 미만 권장)이 있다. Standard는 시간당 $0.10, 두 해 지원(LTS)은 Premium 등급에서 $0.60. https://learn.microsoft.com/en-us/azure/aks/free-standard-pricing-tiers , https://learn.microsoft.com/en-us/azure/aks/supported-kubernetes-versions
- 세 곳 모두 컨트롤 플레인이 시간당 $0.10이고, 지원 기간을 늘려 쓰면 $0.60이다(EKS는 저절로 넘어가고 AKS는 골라야 한다).

## 흔히 잘못 알려진 것
| 널리 퍼진 말 | 바른 말 | 볼 곳 |
|---|---|---|
| 파드가 재시작하면 IP가 바뀐다 | 컨테이너가 다시 뜬 것이면 그대로다. 파드가 새로 만들어져야 바뀐다 | 11-1 |
| 노드가 죽으면 곧바로 옮겨 간다 | 기본값으로 6분쯤 걸린다 | 11-2 |
| 배포가 실패하면 저절로 되돌아간다 | 멈춰 설 뿐이다 | 12-6 |
| readiness 프로브만 있으면 요청이 끊기지 않는다 | 끝나는 파드로 가는 요청이 남는다 | 12-7 |
| 옛 파드가 끝난 뒤에 새 파드를 만든다 | 지우라고 하자마자 새것을 만든다 | 13-1 |
| 컨트롤 플레인이 죽으면 서비스가 멈춘다 | 도는 앱은 계속 돈다. 바꾸지 못할 뿐이다 | 13-5, 13-6 |
| 컨트롤 플레인 파드는 `kubectl delete`로 다시 띄운다 | 거울만 지워진다. 매니페스트 파일을 뺐다 넣는다 | 13-2 |
| 시크릿은 etcd에 base64로 저장된다 | 평문이다 | 14-1 |
| 네임스페이스가 네트워크를 나눈다 | 네트워크 폴리시가 나눈다 | 14장 |
| 베타 API는 기본으로 켜져 있다 | 내장 API의 베타는 꺼져 있다 | 14장 |
| finalizer는 떼면 그만이다 | 남은 일을 건너뛰는 것이다. 클라우드의 로드밸런서나 디스크가 남을 수 있다 | 14-5 |
| apply는 남이 바꾼 값을 지켜 준다 | 파일에 적은 칸은 되돌린다 | 15-2 |
| `kubectl get all`은 모두를 보여 준다 | 컨피그맵, 시크릿, 인그레스, PVC가 빠진다 | 15장 |
| 요즘 `kubectl apply`는 서버 쪽 적용이다 | 1.38도 기본은 클라이언트 쪽이다 | 15장 |
| resync는 API 서버에서 다시 받는 것이다 | 손에 든 사본을 다시 훑는 것이다 | 16장 |
| 스왑은 무조건 꺼야 한다 | 1.34부터 정식으로 쓸 수 있다. 기본값이 거부일 뿐이다 | 48장 |
| `bridge-nf-call-iptables`는 필수다 | CNI에 따라 다르다. 공식 문서에서 빠졌다 | 48장 |
| PDB가 있으면 파드를 못 지운다 | 축출만 막는다 | 49-1 |
| etcd 스냅샷이면 백업이 끝났다 | 볼륨, 인증서와 열쇠, Git의 매니페스트가 따로 있어야 한다 | 50-5 |
| `admin.conf`는 `system:masters`다 | 1.29부터 아니다 | 51-1 |
| 인증서를 폐기하면 된다 | 하나만 폐기하는 방법이 없다 | 51-4 |
| EKS를 쓰면 노드와 애드온도 저절로 올라간다 | 컨트롤 플레인만 맡긴 것이다(Auto Mode는 예외) | 52-1 |

## 미확인과 불일치
### 공식 출처끼리 다른 것
- **IPVS가 없어지는 판**: 문서(virtual-ips), KEP-5495, 1.38 소스의 경고문, 1.37 발표 글은 1.40에 기본으로 꺼지고 1.43에 사라진다고 한다. 2026-11-16의 글만 1.40에 없앤다고 한다. **앞쪽을 따른다**(지침의 공유 결정 31. 근거는 facts-network-storage.md 4절).
- **containerd 1.x**: 1.35 때 "1.x를 지원하는 마지막 판"이라고 알렸지만(EKS 문서도 그렇게 적는다) 1.37의 kubelet에도 대체 동작이 남아 있다. 없애는 때는 1.36, 1.37, 1.38로 세 번 미뤄졌고 1.38의 변경 기록은 1.39라고 적는다. "2.x를 쓴다"로 끝낸다.
- **kubeadm과 스왑**: 문서(implementation-details)는 오류, 소스는 경고다. 업그레이드 문서는 아직 "꺼야 한다"고 적는다.
- **etcd 문서**: 쿠버네티스 문서는 `etcdctl snapshot restore`와 `status`를 "3.6에서 없앨 예정"이라고 적어 두었지만 이미 없다.
- **etcd 대수**: 쿠버네티스 문서는 운영에 다섯을, kubeadm 문서는 최소 셋을 말한다. "셋부터, 더 단단히 하려면 다섯"으로 쓴다.
- **kubelet의 판 차이**: 정책 문서의 앞쪽은 셋, 올리는 차례 절은 둘까지로 적는다. 정책(셋)을 따른다.
- **네임스페이스 이름**: 문서는 영문자로 시작해야 한다고 하나 1.37은 `1farm`을 받았다.

### 확인하지 못한 것
- `kubeadm init`, `join`, `upgrade apply`, 컨트롤 플레인 여러 대, 과반을 잃은 etcd는 돌려 보지 않았다(실습 규칙). 문서와 `--help`, kind 클러스터에 남은 자취로 확인했다.
- 노드를 실제로 끄고 6분을 재 보지 않았다. 기본값으로 셈한 것이다.
- GKE의 서울 단가(쪽의 예는 미국 아이오와), AKS Automatic의 추가 요금, AKS 가격표에 2026-10-01부터 있는 `FreeTierInfrastructureCost`(시간당 $0.05)가 무엇인지. 문서는 무료 등급이 무료라고 한다.
- `deleted from … namespace` 문구와 `rollout undo`의 경고가 어느 판부터인지. 판을 적지 않으면 된다.
- 1.38에서 노드 비우기 상태를 알리는 블로그 글은 2026-12-31자로 예약돼 있다. 아직 열리지 않으니 링크하지 않는다.

## 목차에 대한 의견
1. **13장 4절의 괄호 "모두 API 서버와만 말한다"를 고친다.** API 서버가 kubelet에 거는 길(logs, exec, port-forward)이 있고, 57장에서 "로그만 안 보일 때"의 답이 된다. "일을 시키는 말은 모두 API 서버를 거친다"가 맞다.
2. **14장 5절(주인과 지우기)이 무겁다.** 14장에는 주인과 `Terminating`에 걸린 예 하나만 두고, foreground와 orphan은 16장 5절로 옮기는 편이 낫다. 지우기도 조정이기 때문이다.
3. **15장의 replicas 실험(15-2)은 29장과 짝이다.** 29장이 "HPA를 켰으면 매니페스트에서 `replicas`를 뺀다. 빼는 순서가 있다"를 15장 링크로 끝내면 된다. 20장, 54장, 55장도 같은 답을 한다.
4. **12장 5절의 "되돌리기"**: 자동 되돌리기가 없다는 것과 요청이 몇 건 끊긴다는 것을 한 문장씩만 두고 18장과 20장으로 넘긴다. 접속해 보기는 `kubectl port-forward`로 한다(33장 5절이 뜻을 푼다).
5. **48장은 독자가 그대로 따라 할 수 없다**(kind 노드에는 이미 클러스터가 서 있어 `kubeadm init`을 해 볼 자리가 없다). 읽는 장으로 두고, 실습은 "kind가 해 둔 것을 노드 안에서 확인하기"(`/etc/kubernetes/manifests`, `kubeadm certs check-expiration`, `kubectl get csr`, `kubeadm config print init-defaults`)로 잡는다. 5절의 과반 셈은 50장(50-6)에 맡긴다.
6. **49장 4절과 28장 3, 4절이 겹친다.** 지침대로 노드 비우기는 49장, PDB의 셈은 28장이 맡는다. 실습 49-1의 출력은 49장에만 싣는다.
7. **50장은 etcd 3.7로 쓴다.** 4절(되살린 뒤에 어긋나는 것)은 실습 50-3을 독자도 할 수 있다: etcd 이미지(`registry.k8s.io/etcd:3.7.0-0`)를 컨테이너로 하나 띄우면 된다.
8. **51장 4절과 43장이 겹친다.** 43장은 롤과 롤바인딩, 51장은 신원이 어떻게 생기고 왜 거둘 수 없는가만 맡는다.
9. **52장 3절의 "세 가지 방법"**은 관리형 노드 그룹, Auto Mode, Fargate로 잡는다. Karpenter는 30장으로 보낸다. 값은 52-4의 표 하나에 날짜와 함께 모은다.
10. **정할 것: 본문의 `kubectl apply`를 어느 쪽으로 통일할까.** 기본(클라이언트 쪽)을 권한다. 서버 쪽은 출력이 `created`, `configured` 대신 `serverside-applied`로 나와 장마다 화면이 달라진다. 서버 쪽 적용은 15장 4절에서만 쓴다.
