# 사실: 네트워크와 저장소 (새 31~42장)

조사일 2026-12-24. `24:49`는 옛 24장 49줄이다. **[실습]**은 실습 클러스터(Kubernetes 1.37.0, kindnet, kube-proxy는 iptables 방식, containerd 2.3.4)에서 직접 본 것이고, 나머지는 함께 적은 주소가 근거다. `D/`는 `https://kubernetes.io/docs/`, `B/`는 `https://kubernetes.io/blog/`, `S/`는 `https://github.com/kubernetes/kubernetes/blob/v1.38.0/`다. 출력의 `r-d`는 조사용 네임스페이스다. 본문에는 `farm`으로 적는다.

되풀이할 때 쓰는 파일은 `{임시 폴더}/lab/work/r-d/`에 두었다(도구 컨테이너에서는 `/work/r-d/`). `traefik.yaml`, `gateway-api-standard-1.7.1.yaml`, `my-coredns.yaml`, `count2.sh`, `csi-snapshot-crds-8.7.1.yaml`, `csi-lab.yaml`, `farm-pg.yaml`, `failover.sh`, `i2g/`.

## 0. 새 장마다 볼 곳

| 새 장 | 절 | 가장 먼저 볼 것 |
|---|---|---|
| 31 파드의 주소와 CNI | 2.1 | 노드에 브리지가 없다. 길 따라가기 출력 |
| 32 서비스 | 2.2, 1.1 | 요청마다가 아니라 연결마다 고른다. 헤드리스는 targetPort를 바꿔 주지 않는다 |
| 33 밖에서 들어오는 길 | 2.3 | 손님 주소 표, cloud-provider-kind |
| 34 kube-proxy | 2.4, 1.2 | **핑으로 보이지 않는다.** nftables 출력 |
| 35 DNS | 2.5 | 질의 수 표, 공용 CoreDNS를 안 건드리고 로그 보기 |
| 36 인그레스 | 2.6, 2.6.1 | Traefik 깔고 지우기, ingress-nginx 은퇴 |
| 37 게이트웨이 API | 2.7, 2.6.1 | 1.7.1 표준 채널, 네임스페이스 건너기 실습 |
| 38 네트워크 폴리시 | 2.8 | 한 칸과 두 칸의 접속 표 |
| 39 볼륨 | 2.9 | emptyDir 축출은 2분쯤 뒤에 온다 |
| 40 PV와 PVC | 2.10 | 접근 방식이 실제로 막는 범위, Retain 되살리기 |
| 41 CSI와 스냅샷 | 2.11 | csi-hostpath 깔고 지우기, 붙는 순서 |
| 42 DB를 돌릴까 | 2.12 | CloudNativePG 승격 7초 |
| 62 종합 | 2.7의 끝 | 게이트웨이 오브젝트가 하나 더 있어야 한다 |

공유 결정(guide.md)의 근거: 결정 7은 2.8, 결정 8은 2.6과 2.7, 결정 9는 2.12.

## 1. 여러 장에 걸친 문제

### 1.1 옛 글이 틀렸고 다른 장에도 번지는 것

| 주제 | 옛 글 | 맞는 답 | 걸리는 장 |
|---|---|---|---|
| 서비스가 파드를 고르는 때 | 25:188 "요청마다 백엔드를 임의로 고른다" | **연결마다** 고른다. 이어 둔 연결 하나로 보낸 요청 여섯이 모두 한 파드로 갔다 [실습] | 12, 32, 34, 60 |
| 고르는 법 | 26:60, 26:89 | iptables와 nftables는 무작위다. 돌아가며(round robin)는 IPVS의 기본 스케줄러 이야기다. 300번을 부르니 113, 100, 87이었다 [실습] | 12, 32, 34 |
| kube-proxy의 방식 | 26 전체에 nftables가 없고 IPVS를 윗길로 친다 | 1.2절 | 13, 34 |
| 오퍼레이터와 스테이트풀셋 | 32:150 "내부적으로 StatefulSet을 활용한다" | CloudNativePG와 Strimzi 모두 쓰지 않는다 | 23, 42, 59 |
| 디스크를 붙이는 쪽 | 31:89~91 kubelet이 노드 플러그인을 부르고 그것이 attach한다 | 붙이기(attach)는 컨트롤러 매니저와 external-attacher가 먼저 한다. kubelet은 마운트만 한다 | 13, 41 |
| ingress-nginx | 27장 전체의 예 | 2026년 3월에 은퇴했고 저장소는 보관됐다 | 36, 37, 62 |

### 1.2 kube-proxy 방식의 지금 (모든 장이 같은 답)

| 무엇 | 값 | 근거 |
|---|---|---|
| 리눅스의 기본 | 1.37과 1.38 모두 `iptables` | `S/cmd/kube-proxy/app/server_linux.go`의 `platformApplyDefaults`, `D/reference/networking/virtual-ips/` |
| 바뀔 예정 | **1.40에서 기본이 `nftables`가 된다.** 방식을 적지 않은 클러스터에는 1.37부터(1.36의 소스에는 없다) 경고 이벤트 `KubeProxyDefaultMode`가 남는다 | 같은 소스의 경고문 |
| nftables | 1.29 알파, 1.31 베타, 1.33 정식. 커널 5.13 이상. 공식 권장은 1.36부터 | `S/pkg/features/kube_features.go`, `B/2026/11/16/ipvs-removal/` |
| IPVS | 1.35에 폐기 예고. 1.40에서 기본으로 꺼지고 1.43에서 사라진다(문서, KEP-5495, 1.38 소스) | 날짜가 엇갈린다. 4절의 1 |
| 실습 클러스터 | `iptables`. kind가 설정에 직접 적어 둔다 | [실습] `kubectl -n kube-system get cm kube-proxy -o yaml \| grep mode:` |

### 1.3 판과 날짜 (2026-12-24)

| 무엇 | 값 |
|---|---|
| Gateway API | 1.7.1(12-18). 1.7.0은 10-29, 1.6.0은 06-29, 1.5.0은 02-27 |
| Traefik / Envoy Gateway / NGINX Gateway Fabric | 3.8.3 / 1.10.1 / 2.9.2 |
| cloud-provider-kind / MetalLB / ingress2gateway | 0.12.0(10-02) / 0.16.2(11-04) / 1.2.0(07-07) |
| Calico / Cilium / flannel | 3.33.1 / 1.20.6 / 0.29.0 |
| CNI 규격 / CNI 라이브러리 / 기본 플러그인 | 1.1.0 / 1.3.1 / 1.10.0 |
| ClusterNetworkPolicy | 0.3.1(11-19), API 판 `v1beta1` |
| CSI 규격 / external-snapshotter / csi-hostpath | 1.14.0(11-17) / 8.7.1(11-23) / 1.19.0 |
| CloudNativePG | 1.31.0(12-10). Kubernetes 1.35~1.37, PostgreSQL 15~19 |

출처는 각 저장소의 releases 페이지다.

### 1.4 정식이 된 판 (`S/pkg/features/kube_features.go`)

`trafficDistribution`의 `PreferSameZone`과 `PreferSameNode` 1.35, 서비스 주소 범위를 늘리는 ServiceCIDR 1.33, 이미지 볼륨 1.36, VolumeAttributesClass 1.34, 늘리기 실패 되돌리기 1.34, ReadWriteOncePod 1.29(문서). PVC의 `Unused` 상태는 1.37 베타(켜짐).

## 2. 장마다

### 2.1 31장 파드의 주소와 CNI (옛 24)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 24:19~26 | "4원칙" | 공식 문서가 세는 것은 셋이다. 파드마다 클러스터에서 하나뿐인 주소(파드 안의 컨테이너가 나눠 쓴다), 파드끼리는 NAT와 프록시 없이 닿는다, 노드의 프로그램은 **그 노드의** 파드에 닿는다 | `D/concepts/services-networking/` |
| 24:24 | 모든 노드의 에이전트가 모든 파드와 통신 | 자기 노드의 파드까지만 보장한다 | 위와 같다 |
| 24:67 | 보통 브리지나 veth로 연결 | CNI마다 다르다. 실습 노드에는 브리지가 없고 veth마다 길이 한 줄씩 있다 | [실습] |
| 24:71, 24:143 | `ADD`/`DEL` | 1.1.0의 명령은 `ADD`, `DEL`, `CHECK`, `GC`, `STATUS`, `VERSION` 여섯 | https://github.com/containernetworking/cni/blob/main/SPEC.md |
| 24:90, 24:100 | Flannel은 NetworkPolicy 미지원 | `flanneld`는 막지 않지만 헬름 차트의 `netpol.enabled`로 컨트롤러를 함께 깔 수 있다 | https://github.com/flannel-io/flannel |
| 24:91, 24:102 | Calico는 오버레이 없이 L3 | 설치 파일의 기본은 감싸는 쪽이다. 오퍼레이터 방식은 `VXLANCrossSubnet`, `calico.yaml`은 IPIP `Always` | 저장소의 `manifests/`(v3.33.1) |
| 24:92 | Cilium은 라우팅 또는 VXLAN | 아무것도 안 고르면 VXLAN으로 감싼다 | https://github.com/cilium/cilium/blob/v1.20.6/Documentation/network/concepts/routing.rst |
| 24:95 | Calico가 표준에 가깝다 | 근거 없는 말이다. 뺀다 | |
| 24:108 | `kube-system`에서만 CNI를 찾는다 | flannel은 `kube-flannel`처럼 다른 네임스페이스에 깔린다. `kubectl get ds -A`로 찾는다 | flannel README |

- **빠진 것**: 따라가 볼 수 있는 실제 길. 밖으로 나갈 때는 노드의 주소로 바뀐다는 것. 클라우드의 CNI(AWS VPC CNI는 VPC의 진짜 주소를 준다. facts-cluster.md 52장).
- **살릴 것**: pause 컨테이너가 네트워크 네임스페이스를 잡고 있어 앱이 다시 떠도 주소가 그대로인 것(24:49), 오버레이의 MTU 경고(24:137. VXLAN은 패킷마다 50바이트).

**실습 31-1. 길 따라가기.** `box`(10.244.1.6, worker2)에서 worker의 파드 10.244.2.4까지.

```text
# 파드 안: ip addr, ip route                 (cat /sys/class/net/eth0/iflink → 7)
2: eth0@if7: … mtu 1500    inet 10.244.1.6/24
default via 10.244.1.1 dev eth0
# docker exec saessak-worker2 ip -br addr / ip route
veth33e32717@if2   UP   10.244.1.1/32            ← 노드의 7번. 파드 쪽 랜선의 반대 끝
10.244.1.5 dev vethc9fcabbf scope host           ← 이 노드의 파드마다 한 줄
10.244.1.6 dev veth33e32717 scope host
10.244.0.0/24 via 172.18.0.4 dev eth0            ← 남의 노드는 대역으로 한 줄
10.244.2.0/24 via 172.18.0.3 dev eth0
# traceroute -n 10.244.2.4                       # 같은 노드의 10.244.1.5
 1  10.244.1.1                                    1  10.244.1.1
 2  172.18.0.3                                    2  10.244.1.5
 3  10.244.2.4
```

- `eth0@if7`의 7이 노드 쪽 인터페이스 번호다. 이것으로 짝을 찾는다.
- 받는 쪽 파드에서 `netstat -tn`을 보면 상대가 `10.244.1.6`이다. 주소가 바뀌지 않았다(요청이 살아 있는 동안 봐야 하니 `/slow?s=3`을 부른다).
- 노드의 대역: `kubectl get nodes -o 'custom-columns=NAME:.metadata.name,PODCIDR:.spec.podCIDR'` → 컨트롤 플레인 10.244.0.0/24, worker 10.244.2.0/24, worker2 10.244.1.0/24.
- 밖으로 나갈 때만 바꾼다: `iptables-save -t nat`의 `KIND-MASQ-AGENT`가 `10.244.0.0/16`이면 그냥 보내고 나머지는 `MASQUERADE`.
- pause와 앱은 네트워크 네임스페이스가 같고(`net:[4026533391]`) PID와 파일 시스템은 다르다. 노드에서 `crictl inspectp`로 PID를 찾아 `/proc/{PID}/ns/net`을 견준다.

**실습 31-2. CNI의 자리.** `/etc/cni/net.d/10-kindnet.conflist`의 `plugins`는 `ptp`(veth를 만든다. 주소는 `host-local`이 나눠 준다)와 `portmap`(hostPort)이다. 실행 파일은 `/opt/cni/bin/`. 부르는 것은 containerd다. kubelet은 1.24부터 CNI를 모른다(`D/concepts/extend-kubernetes/compute-storage-net/network-plugins/`).

| 고르기 | 노드를 건너는 법(기본) | 네트워크 폴리시 | kube-proxy 대신 |
|---|---|---|---|
| flannel | VXLAN | 따로 켜야 한다 | 아니다 |
| Calico | 서브넷이 다를 때만 VXLAN(오퍼레이터) | 된다. 3.32부터 ClusterNetworkPolicy | eBPF 방식에서만(https://docs.tigera.io/calico/latest/operations/ebpf/enabling-ebpf) |
| Cilium | VXLAN | 된다. 1.20부터 ClusterNetworkPolicy | `kubeProxyReplacement=true`(기본은 false) |
| AWS VPC CNI | 감싸지 않는다 | 1.14부터(켜야 한다) | 아니다 |
| kindnet(실습) | 라우팅 표 | 된다 | 아니다 |

### 2.2 32장 서비스 (옛 25의 1, 2, 5)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 25:188 | 요청마다 고른다 | 연결마다 고른다 | [실습] 34-3 |
| 25:141, 25:153 | 헤드리스는 파드 주소를 돌려준다 | 맞다. 그런데 `targetPort`가 적용되지 않는다. `port: 80, targetPort: 8080`인 헤드리스에 80으로 가면 거절된다 | [실습] |
| 25:186 | kube-proxy가 같은 존으로 우선 보낸다 | 저절로 하지 않는다. `trafficDistribution`을 적어야 한다 | `D/reference/networking/virtual-ips/` |
| 25:168 | Endpoints는 과거의 것 | 1.33에서 정식으로 폐기 예고됐다. 한 조각에 기본 100개, 최대 1000개 | `D/concepts/services-networking/endpoint-slices/` |

- **빠진 것**: 접속이 안 될 때 모습으로 까닭을 가리는 법, 포트의 이름으로 `targetPort` 적기, `trafficDistribution`, 서비스 주소의 범위, `internalTrafficPolicy`.
- **살릴 것**: 셀렉터 설명(25:23), NAT 뒤의 손님들이 한 파드로 몰리는 한계(25:198).

**실습 32-1. 잘못 적은 서비스 넷.** 손님 쪽에서는 모두 `Connection refused`라 구별이 안 된다. 엔드포인트슬라이스를 봐야 갈린다.

| 실수 | `kubectl get endpointslices` | 거절하는 쪽 |
|---|---|---|
| 셀렉터 오타(`app: farm-apii`) | `PORTS <unset>  ENDPOINTS <unset>` | 노드의 규칙(`has no endpoints … REJECT`) |
| 없는 포트 이름(`targetPort: web`) | `PORTS <unset>`, 주소는 있다 | 노드의 규칙 |
| 틀린 번호(`targetPort: 9090`) | `PORTS 9090`, 주소도 있다 | 파드(그 포트에 아무도 없다) |
| 헤드리스에 80으로 | `PORTS 8080`, 주소도 있다 | 파드. 8080으로 부르면 된다 |

- 준비 안 된 파드는 `ready: false, serving: false, terminating: false`로 목록에 남는다(공유 결정 26). `START_DELAY=600`을 준 파드로 보이기 쉽다. 지우는 중인 파드는 `ready: false, terminating: true`가 됐다가 빠진다.
- 주소 범위: `kubectl get servicecidr` → `kubernetes   10.96.0.0/16`. `kubectl get ipaddresses`는 서비스마다 하나씩 보인다.
- **붙어 있기**: `sessionAffinity: ClientIP`로 바꾸니 20번이 모두 한 파드로 갔다. 기본 시간은 10800초.
- **가까운 곳으로**: `trafficDistribution: PreferSameNode`로 바꾸니 30번이 모두 같은 노드의 두 파드로 갔다(8, 22). 엔드포인트슬라이스에 `hints.forNodes`가 붙는다. 값은 `PreferSameZone`, `PreferSameNode`이고 `PreferClose`는 앞엣것의 폐기된 별명이다. 가까운 곳에 없으면 먼 곳으로 보낸다. 주의: 1.37의 `kubectl explain`은 아직 `PreferClose`만 말한다.
- `internalTrafficPolicy: Local`은 다르다. 같은 노드에 없으면 **버린다**(다른 노드에서 부르니 시간 초과) [실습].

### 2.3 33장 밖에서 들어오는 길 (옛 25의 3, 4)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 25:80 | 어느 노드로 들어와도 서비스로 간다 | `externalTrafficPolicy: Cluster`(기본)일 때만. nftables 방식은 노드의 대표 주소에서만 받는다 | [실습], `D/reference/networking/virtual-ips/` |
| 25:97, 25:122 | LoadBalancer는 늘 NodePort를 품는다 | `allocateLoadBalancerNodePorts: false`로 뗄 수 있다. 그러면 PORT(S)가 `80/TCP`로만 나온다 | [실습] |
| 25:97 | 클라우드 컨트롤러가 만든다 | 맞다. 없는 곳에서는 `<pending>`에 머물고 **이벤트도 남지 않는다** | [실습] |
| 25:139 | 별칭이라 간단하다 | HTTP와 HTTPS에서 탈이 난다. `Host` 머리말과 인증서의 이름이 안쪽 이름과 다르다 | `D/concepts/services-networking/service/#externalname` |

- **빠진 것**: 손님의 주소가 바뀌는 일, 셀렉터 없는 서비스, `externalIPs` 폐기, 노트북에서 로드밸런서 흉내 내기.
- `spec.externalIPs`는 1.36에서 폐기 예고됐다. 만들면 `Warning: spec.externalIPs is deprecated and may no longer be implemented in some clusters`가 나온다 [실습]. 빨라야 1.40에 꺼지고 1.43에 사라진다(`B/2026/05/14/kubernetes-v1-36-deprecation-and-removal-of-service-externalips/`). `loadBalancerIP`는 1.24에 폐기 예고됐다.

**실습 33-1. 손님의 주소.** 손님은 172.18.0.5, 파드는 worker2(172.18.0.2)에 하나. nginx의 `$remote_addr`를 돌려주게 했다.

| 들어온 노드 | `Cluster` | `Local` |
|---|---|---|
| 컨트롤 플레인 172.18.0.4 | 파드가 본 주소 172.18.0.4 | 시간 초과(curl 종료 코드 28) |
| worker 172.18.0.3 | 172.18.0.3 | 시간 초과 |
| worker2 172.18.0.2 | 10.244.1.1 | **172.18.0.5** |

`Local`에서는 로드밸런서가 `healthCheckNodePort`로 파드 있는 노드를 가려 보낸다. 노드에서 `ss -ltn`을 봐도 노드 포트에 듣는 프로그램은 없다(규칙이 받는다).

**실습 33-2. 로드밸런서 흉내.** kind에는 cloud-provider-kind가 가장 쉽다. 클러스터 안에 까는 것이 없다.

```bash
docker run -d --name cloud-provider-kind --network host -v /var/run/docker.sock:/var/run/docker.sock \
  registry.k8s.io/cloud-provider-kind/cloud-controller-manager:v0.12.0 \
  --gateway-channel disabled --enable-default-ingress=false
```

- 10초쯤 뒤 `<pending>`이 `172.18.0.6`으로 바뀌고 `EnsuredLoadBalancer` 이벤트가 남는다. 서비스마다 `kindccm-…`이라는 Envoy 컨테이너가 하나씩 뜬다. 메모리는 60MiB와 23MiB.
- 맥과 윈도우에서는 그 주소에 바로 닿지 않는다. `--enable-lb-port-mapping`을 주고 `docker ps`에 보이는 포트로 간다(README. 맥에서는 돌려 보지 않았다).
- **치우는 순서**: `LoadBalancer` 서비스를 먼저 지우고 공급자를 끈다. 거꾸로 했더니 서비스가 finalizer `service.kubernetes.io/load-balancer-cleanup` 때문에 지워지지 않고 네임스페이스가 `Terminating`에 멈췄다. 공급자를 다시 켜니 6초 만에 풀렸다. 14장 finalizer의 좋은 예다.
- 실습 가상 머신에서 여럿이 쓸 때는 모든 네임스페이스의 `LoadBalancer`에 손댄다는 점을 조심한다.
- 자기 서버에서는 MetalLB. `IPAddressPool`에 줄 주소를, `L2Advertisement`에 알리는 방식을 적는다(https://metallb.io/configuration/).

**실습 33-3. 밖의 서비스 부르기.** 셀렉터 없는 서비스 `old-db`(5432)와 라벨 `kubernetes.io/service-name: old-db`를 단 EndpointSlice에 바깥 서버의 주소를 적으니 `http://old-db:5432/`로 닿았다. ExternalName은 `canonical name = db.saessak.example`만 돌려준다.

**실습 33-4. port-forward.** `svc/farm-api`에 길을 내고 여섯 번 불러도 모두 한 파드다. 시작할 때 파드 하나를 고른다. 12장이 이미 다뤘으니 짧게.

### 2.4 34장 kube-proxy (옛 26)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 26 전체 | iptables, IPVS, eBPF 셋 | nftables가 빠졌다 | 1.2절 |
| 26:15, 26:66~92, 26:147 | IPVS가 iptables보다 낫다 | 폐기 예고됐다. 서비스의 기능을 끝내 다 갖추지 못했다 | `B/2026/11/16/ipvs-removal/` |
| 26:83 | 규칙 맞추기가 iptables보다 효율적 | 한꺼번에 많이 바뀌면 더 느릴 수 있다. 묶어서 고치는 API가 없다 | 위와 같다 |
| 26:82, 26:89 | 여러 스케줄러가 장점 | 노드끼리 상태를 나누지 않아 대부분 무작위보다 낫지 않다 | 위와 같다 |
| 26:59 | 바뀔 때마다 표 전체를 다시 쓴다 | 1.28부터 바뀐 서비스의 것만 고친다 | `D/reference/networking/virtual-ips/` |
| 26:63 | 서비스 수천 개면 느리다 | 문서가 드는 규모는 파드와 서비스 수만 개다 | 위와 같다 |
| 26:114, 26:118 | `cilium status`, `cilium service list` | 파드 안의 명령은 `cilium-dbg`다 | https://github.com/cilium/cilium/blob/v1.20.6/Documentation/network/kubernetes/kubeproxy-free.rst |

- **살릴 것**: 직접 나르지 않고 커널에 규칙만 적어 둔다는 설명(26:21), 확률 1/3, 1/2, 나머지의 그림(26:48~54).

**실습 34-1. 핑은 보기로 쓰지 않는다.** 실습 환경에서 ClusterIP에 핑을 보내면 **답이 온다**(`64 bytes from 10.96.225.51: … ttl=62`). 서비스가 답한 것이 아니다. 아무도 안 쓰는 10.96.123.123도, 문서용 주소 192.0.2.55도 답한다. 규칙에 걸리지 않은 패킷이 노드 밖으로 나가고, 가상 머신의 바깥 네트워크가 아무 주소에나 답해 준 것이다. 독자의 환경에 따라 답이 오기도 안 오기도 하므로 다음 셋으로 바꿔 보인다.
1. 노드 셋의 `ip addr`에 그 주소가 없다(세 노드 모두 0줄).
2. 서비스에 없는 포트(81)로 부르면 시간 초과다. 규칙이 `주소 + 포트`에만 걸리기 때문이다.
3. `conntrack`에 바뀐 목적지가 남는다(아래).

**실습 34-2. 규칙 따라가기.** `docker exec saessak-worker2 iptables-save -t nat | grep farm/echo3`

```text
-A KUBE-SERVICES -d 10.96.239.225/32 -p tcp … --dport 80 -j KUBE-SVC-JN5EJA4KF3ERPH3W
-A KUBE-SVC-JN5EJA4KF3ERPH3W … --mode random --probability 0.33333333349 -j KUBE-SEP-VVBRGJ42V26LWWGC
-A KUBE-SVC-JN5EJA4KF3ERPH3W … --mode random --probability 0.50000000000 -j KUBE-SEP-PBIAYMWR36P6NSGI
-A KUBE-SVC-JN5EJA4KF3ERPH3W … -j KUBE-SEP-WFIEKEDZ7PCS73UX
-A KUBE-SEP-VVBRGJ42V26LWWGC -p tcp … -j DNAT --to-destination 10.244.1.131:80
```

```text
# conntrack -L -p tcp --orig-dst 10.96.239.225 : 앞은 보낸 그대로, 뒤는 답이 올 상대
src=10.244.1.6 dst=10.96.239.225 sport=48822 dport=80  src=10.244.1.131 dst=10.244.1.6 sport=80 dport=48822
```

파드를 고르는 줄은 `KUBE-SVC`의 `--mode random`이고, 주소를 바꾸는 줄은 `KUBE-SEP`의 `DNAT`다. 뒤에 아무도 없는 서비스는 `filter` 표에 `has no endpoints … REJECT`가 있다.

**실습 34-3. 이어 둔 연결.** `curl -s http://echo3/ http://echo3/ …`(주소 여섯 개를 한 번에)은 연결 하나를 다시 쓴다. 여섯 답이 모두 같은 파드이고 요청 번호만 1에서 6으로 는다. 명령을 여섯 번 나눠 치면 섞인다. farm-api는 답할 때마다 연결을 끊으므로 이 실험은 nginx로 한다(`return 200 "pod=$hostname conn=$connection req=$connection_requests\n"`). gRPC와 DB 연결 풀이 한쪽에 몰리는 까닭이 이것이다.

**실습 34-4. nftables로는.** 클러스터를 건드리지 않고, 따로 띄운 컨테이너에서 kube-proxy 1.37.0을 nftables 방식으로 돌려 얻었다. 같은 서비스가 한 줄이다.

```text
map service-ips { … 10.96.239.225 . tcp . 80 : goto service-6ELKYMH3-…/echo3/tcp/ … }
chain service-6ELKYMH3-…/echo3/tcp/ {
    meta l4proto tcp dnat ip to numgen random mod 3 map { 0 : 10.244.1.131 . 80, 1 : 10.244.2.224 . 80, 2 : 10.244.2.225 . 80 }
}
```

서비스를 찾을 때 줄을 훑지 않고 표(map)에서 한 번에 찾는다. 서비스가 늘어도 느려지지 않는 까닭이다. 모양도 다르다.

| 상황 | iptables | nftables |
|---|---|---|
| 서비스에 없는 포트 | 시간 초과(밖으로 새 나간다) | 바로 거절 |
| 아무도 안 쓰는 서비스 주소 | 시간 초과 | 버린다(시간 초과) |
| ClusterIP에 핑 | 규칙에 안 걸려 밖으로 나간다 | 막힌다 |
| 노드 포트를 받는 주소 | 노드의 모든 주소 | 대표 주소만 |

- 끝나는 파드: 엔드포인트가 바뀐 뒤 노드마다 규칙이 고쳐지기까지 틈이 있다(iptables의 `minSyncPeriod` 기본 1초). 서비스를 만들자마자 부르면 거절되기도 한다 [실습]. 순서는 18장(facts-workload.md 2.2).

### 2.5 35장 DNS (옛 28)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 28:59, 28:70 | `backend.default.svc.cluster.local`이 FQDN | 끝에 점이 없으면 FQDN으로 치지 않는다. 점이 넷이라 `ndots:5`에 걸려 헛걸음을 먼저 한다 | [실습] |
| 28:81~88 | 파드는 `10-244-1-7.default.pod…` 레코드를 갖는다 | 옛 방식이고 증거가 못 된다. `1-2-3-4.{ns}.pod.cluster.local`을 물으니 없는 파드인데도 `1.2.3.4`라고 답했다 | [실습], `D/concepts/services-networking/dns-pod-service/` |
| 28:130~141 | `None`의 예에 `searches: custom.svc.cluster.local` | 그대로 쓰면 짧은 이름이 안 풀린다 | |
| 28:144 | `api.github.com`은 여러 번 헛조회 | 여섯 번이다(아래) | [실습] |

- **빠진 것**: 실제 질의 수, CoreDNS 설정과 로그, 확인하는 순서, NodeLocal DNSCache.
- **살릴 것**: 환경 변수 방식은 파드보다 먼저 있던 서비스만 보인다는 비교(28:151), `dnsPolicy`의 `Default`가 기본값이 아니라는 것.

**실습 35-1. 질의 수.** 파드 안 tcpdump로 셌다(glibc의 `getent ahosts`. A와 AAAA를 함께 묻는다). `/etc/resolv.conf`는 `search farm.svc.cluster.local svc.cluster.local cluster.local`, `nameserver 10.96.0.10`, `options ndots:5`.

| 부른 이름 | `ndots:5` | `ndots:1` |
|---|---:|---:|
| `farm-api` | 2 | 2 |
| `kubernetes.io` | **8**(이름 넷 × 둘) | 2 |
| `kubernetes.io.`(끝에 점) | 2 | 재지 않음 |
| `farm-api.r-d.svc.cluster.local` | **8** | 재지 않음 |
| `farm-api.r-d` | 재지 않음 | 6(바깥에 먼저 묻는다) |

- 안에서는 **짧은 이름이 가장 빠르다.** 전체 이름은 끝에 점을 찍어야 빨라진다. `ndots`를 낮추면 `서비스.네임스페이스`가 바깥 DNS로 먼저 새 나간다.
- 여덟 번에 걸린 시간은 모두 5밀리초였다. "느리다"는 부를 때마다 이름을 묻거나 CoreDNS가 붐빌 때의 이야기다.
- 도구마다 다르다. alpine의 `curl`은 `farm-api`에 다섯 번 물었다. `dig`는 `+search`를 주지 않으면 검색 목록을 안 쓴다. busybox의 `nslookup farm-api`는 답을 찾고도 종료 코드가 1이고, `nslookup farm-api.farm`처럼 점이 있으면 못 찾는다.
- 재현: 파드에 `alpine:3`(`apk add tcpdump bind-tools`)과 `postgres:18`(glibc) 컨테이너를 함께 두고, 앞에서 `count2.sh 3`을 돌리는 동안 뒤에서 `getent`를 부른다.
- tcpdump 없이는 `dig +search +showsearch +noall +comments +question kubernetes.io`가 `NXDOMAIN` 셋과 `NOERROR` 하나를 차례로 보여 준다.

**레코드 [실습]**: 서비스는 ClusterIP 하나, 헤드리스는 파드마다 하나, `farm-db-0.farm-db.{ns}.svc.cluster.local`은 그 파드 하나. SRV `_http._tcp.farm-api…`는 `0 100 80 farm-api…`, 헤드리스는 파드마다 한 줄이고 포트가 8080(파드의 포트)이다. 보통 파드의 이름(`box.{ns}.svc…`)은 레코드가 없다.

**실습 35-2. CoreDNS의 로그.** 기본 Corefile에는 `log`가 없어 질의가 남지 않는다. 공용 설정을 고치지 말고 자기 네임스페이스에 하나 더 띄운다.
1. `kubectl create sa my-coredns`, `kubectl create clusterrolebinding k35-my-coredns --clusterrole=system:coredns --serviceaccount=k35:my-coredns`
2. `my-coredns.yaml` 적용(이미지는 노드에 이미 있다).
3. 파드를 `dnsPolicy: None`과 `dnsConfig`(그 서비스의 주소, 검색 목록 셋, ndots 5)로 띄우고 이름을 부른 뒤 `kubectl logs my-coredns`.

```text
[INFO] 10.244.2.233:36436 - 36415 "A IN kubernetes.io.svc.cluster.local. udp 49 false 512" NXDOMAIN qr,aa,rd 142 0.000228627s
[INFO] 10.244.2.233:55285 - 65278 "A IN kubernetes.io. udp 31 false 512" NOERROR qr,rd,ra 89 0.009365534s
```

- 확인하는 순서(`D/tasks/administer-cluster/dns-debugging-resolution/`): 파드의 `/etc/resolv.conf` → CoreDNS 파드가 떠 있나 → 그 로그 → `kube-dns` 서비스와 엔드포인트슬라이스 → 네임스페이스를 맞게 적었나 → 네트워크 폴리시(38장). 서비스 이름이 `kube-dns`인 것은 옛 이름을 물려받아서다.
- NodeLocal DNSCache: 노드마다 캐시를 두는 데몬셋. 같은 노드에서 답하고 UDP의 연결 추적 문제를 피한다. 네트워크 폴리시로 DNS를 열 때 상대가 노드의 주소(169.254.…)가 되므로 규칙이 달라진다.

### 2.6 36장 인그레스 (옛 27의 1~4)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 27:29, 65~82, 91, 104 | ingress-nginx | 은퇴했다(아래) | |
| 27:50 | `Prefix`는 접두사 | 글자가 아니라 **경로의 마디**로 견준다. `/fields`는 `/fields/1`에 맞고 `/fieldsX`에는 안 맞는다. 여럿이 맞으면 긴 쪽, 길이가 같으면 `Exact`가 이긴다 | `D/concepts/services-networking/ingress/` |
| 27:222 | 점차 대체하는 중 | 프로젝트가 게이트웨이를 쓰라고 권하고 인그레스 API는 더 바꾸지 않는다(frozen). 없어지는 것은 아니다 | 위와 같다 |

**ingress-nginx의 은퇴**: 2025-11-11에 알렸고(`B/2025/11/11/ingress-nginx-retirement/`), 2026-01-29에 운영 위원회와 보안 위원회가 다시 경고했다(`B/2026/01/29/ingress-nginx-statement/`). 마지막 판은 controller-v1.15.1(2026-03-19)이고 저장소는 보관됐다. 깔린 것은 계속 돌지만 보안 수정이 없다. 까닭은 돌볼 사람이 한두 명뿐이었고, 설정을 그대로 끼워 넣는 `snippet` 같은 기능이 보안 구멍이 됐기 때문이다. 쓰는지 확인: `kubectl get pods -A --selector app.kubernetes.io/name=ingress-nginx`. F5가 만드는 NGINX Ingress Controller는 다른 제품이고 은퇴하지 않았다.

- **빠진 것**: 규칙만 적었을 때의 모습, 경로를 고쳐 주지 않는다는 것, 이름이 안 맞을 때의 답.
- **살릴 것**: "인그레스 자체는 아무 일도 하지 않는다"(27:63), 애너테이션에 기대는 것이 한계라는 말(27:91), cert-manager 한 줄(27:129).

#### 2.6.1 실습용 컨트롤러: Traefik (36장과 37장이 함께 쓴다)

고른 까닭: 셋 가운데 인그레스와 HTTPRoute를 하나로 받는 것은 Traefik뿐이다(Envoy Gateway와 NGINX Gateway Fabric은 게이트웨이 API만). 이미지 59MB, 메모리 33~41MiB, 까는 데 19초 [실습]. Traefik 3.8은 Gateway API 1.7.0 표준을 지원한다고 적는다.

```bash
# 깔기: CRD 먼저. 이름은 장 번호로 바꾼다
{lab}/bin/t kubectl apply -f /work/r-d/gateway-api-standard-1.7.1.yaml
sed 's/traefik-lab/k36-gw/g' {lab}/work/r-d/traefik.yaml | {lab}/bin/k apply -f -
{lab}/bin/k -n k36-gw rollout status deploy/traefik
# 부르기: 로드밸런서가 없으니 port-forward로
kubectl -n k36-gw port-forward svc/traefik 8080:80
curl -H 'Host: farm.saessak.example' http://127.0.0.1:8080/fields
# 지우기: 라우트와 게이트웨이 → 컨트롤러 → CRD
sed 's/traefik-lab/k36-gw/g' {lab}/work/r-d/traefik.yaml | {lab}/bin/k delete -f -
{lab}/bin/t kubectl delete -f /work/r-d/gateway-api-standard-1.7.1.yaml
```

- 독자용 CRD 주소: `https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml`(보통의 `kubectl apply`로 깔린다 [실습]).
- `ingressClassName`과 `gatewayClassName`은 바꾼 이름(`k36-gw`)이다. 두 장이 함께 돌면 CRD는 나중에 끝나는 쪽이 지운다. CRD를 지우면 모든 네임스페이스의 라우트가 함께 사라진다.
- 매니페스트에서 바꾸면 안 되는 두 줄(둘 다 [실습]으로 걸린 것이다).
  - `--providers.kubernetesingress.strictprefixmatching=true`: Traefik의 기본값은 인그레스 규격을 지키지 않는다. 빼면 `/fieldsX`가 `/fields` 규칙에 걸리고, `Exact /fields`가 `Prefix /`에 밀린다.
  - `--entryPoints.web.address=:80`: 게이트웨이의 `port: 80`은 Traefik이 듣는 포트와 같아야 한다. 8000으로 두면 `Accepted=False(PortUnavailable)`이다. root가 아니어도 80을 연다(공유 결정 21).
- cloud-provider-kind를 기본 옵션으로 켜면 인그레스와 게이트웨이까지 대신한다. 다만 CRD 1.6.1을 스스로 깔고, 1.7.1이 먼저 있으면 `safe-upgrades` 정책에 막혀 뜨지 못한다. `URLRewrite`도 못 한다(37-4). 그래서 주소를 받는 데만 쓴다.

**실습 36-1. 규칙만 적으면.** 없는 클래스 `nginx`로 인그레스를 만들면 오류 없이 만들어지고 `ADDRESS`가 빈 채로 남는다. 이벤트도 없다.

**실습 36-2. 나누기.** `/fields`(Prefix)는 farm-api, `/`는 nginx(farm-web 자리를 대신했다)로 보냈다. 이름이 다르거나 `Host` 없이 부르면 컨트롤러가 `404 page not found`를 준다. `/api/fields`는 farm-api에 그 경로 그대로 가서 앱이 404를 냈다. **표준 인그레스에는 경로를 고치는 칸이 없다.** 이것이 37장으로 넘어가는 까닭이 된다. 없는 서비스를 가리킨 경로(`/none`)는 오류가 아니라 `/` 규칙으로 흘러 다른 앱이 200을 냈다. `kubectl describe ingress`에는 `<error: services "no-such" not found>`가 보인다.

**실습 36-3. TLS.** `openssl`로 만든 인증서를 `kubectl create secret tls farm-tls`로 넣고 `tls`에 적으니 443이 HTTP/2로 답했다. 80은 여전히 평문으로 답한다(저절로 돌려보내지 않는다. ingress-nginx는 돌려보냈다). 목록에 없는 이름으로 오면 `CN=TRAEFIK DEFAULT CERT`를 준다. 파드가 본 손님 주소는 컨트롤러의 것이고 진짜 주소는 `X-Forwarded-For`에 있다.

### 2.7 37장 게이트웨이 API (옛 27의 4, 5)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 27:148~152 | 오브젝트 셋 | 1.7.1 표준 채널에는 열이 있고 모두 `v1`이다: GatewayClass, Gateway, HTTPRoute, GRPCRoute, TLSRoute, TCPRoute, UDPRoute, ReferenceGrant, BackendTLSPolicy, ListenerSet | 배포 파일을 열어 확인 |
| 27:173 | `gatewayClassName: nginx` | ingress-nginx와 헷갈린다. 그것은 게이트웨이를 지원하지 않는다 | |
| 27:184 | `from: All` | 기본은 `Same`이다. 예로는 `Selector`를 쓴다 | [실습] |
| 27:209 | 재작성도 표준 필드 | 칸은 표준이지만 꼭 지원해야 하는 것은 아니다. `requestHeaderModifier`, `requestRedirect`는 필수(Core), `urlRewrite`, `responseHeaderModifier`, `requestMirror`, `cors`는 선택(Extended) | 1.7.1 CRD의 설명 |

- 표준이 된 때: BackendTLSPolicy 1.4, ListenerSet, TLSRoute, CORS, ReferenceGrant 1.5, TCPRoute와 UDPRoute 1.6, HTTPRoute의 `retry` 1.7(`B/2026/04/21/gateway-api-v1-5/`, `B/2026/08/03/gateway-api-v1-6-release/`, 1.7.0 릴리스 노트). 실험용은 이름이 `X`로 시작하고 그룹이 `gateway.networking.x-k8s.io`다.
- 쿠버네티스에 들어 있지 않다. 없이 만들면 `no matches for kind "HTTPRoute" … ensure CRDs are installed first`.
- `kubernetes.io`의 게이트웨이 문서는 아직 "안정된 종류 넷"이라고 적는다. 게이트웨이 API 쪽이 맞다.
- **살릴 것**: 역할을 나눈 표(27:148), 가중치 예(27:211).

**실습 37-1. 상태 읽기.** `kubectl get gateway`의 `PROGRAMMED`가 `True`여야 한다. 라우트는 `kubectl get httproute`에 상태가 안 나온다. `status.parents[].conditions`의 `Accepted`와 `ResolvedRefs`를 본다.

**실습 37-2. 나눠 보내기.** `/api`에 `URLRewrite`(`ReplacePrefixMatch: /`)를 걸고 `weight` 90과 10으로 1.0과 2.0을 나눴다. 200번에 180과 20(Traefik은 차례로 섞어 정확히 맞는다). 머리말 `x-canary: yes`가 있으면 늘 2.0. HTTP를 HTTPS로 보내는 것은 `RequestRedirect`(`301`, `Location: https://…`).

**실습 37-3. 네임스페이스 건너기.** 다른 네임스페이스의 라우트가 게이트웨이에 붙고, 게이트웨이 쪽 네임스페이스의 서비스를 가리키게 했다.

| 단계 | Accepted | ResolvedRefs | 부르면 |
|---|---|---|---|
| 그대로 | `False(NotAllowedByListeners)` | `False(RefNotPermitted)` | |
| 리스너에 `allowedRoutes`(라벨로 고르기) | `True` | `False(RefNotPermitted)` | 500 |
| 서비스 쪽에 ReferenceGrant | `True` | `True` | 200 |

함정: 라벨로 고르게 바꾸는 순간, 라벨이 없는 게이트웨이 자신의 네임스페이스에 있던 라우트가 `NotAllowedByListeners`로 떨어졌다.

**실습 37-4. 선택 기능의 함정.** 같은 라우트를 cloud-provider-kind의 게이트웨이에 붙이니 `Accepted=True`인데 `/api`가 다른 앱으로 갔다. `PartiallyInvalid=True`, `Dropped Rule(s): rule[0] has unsupported filter type "URLRewrite"`. 구현을 고를 때 지원표를 보라는 말의 실물이다.

**옮겨 가기**: `ingress2gateway`(1.2.0)가 인그레스를 읽어 게이트웨이와 라우트를 적어 준다. 가장 흔한 `rewrite-target: /$2`는 옮기지 못하고 `Path rewrites with capture group references are not supported`라고 알린다 [실습]. 정규식은 `(?i)/api(/|$)(.*).*`가 된다. ingress-nginx의 정규식이 대소문자를 가리지 않고 앞부분만 맞춰 왔기 때문이다(`B/2026/02/27/ingress-nginx-before-you-migrate/`). 순서: 변환한 파일과 경고를 읽는다 → 새 게이트웨이를 옆에 띄운다 → `curl --resolve`로 시험한다 → DNS를 옮긴다 → 옛것을 지운다. Traefik에는 `nginx.ingress.kubernetes.io` 애너테이션을 그대로 읽는 제공자(`kubernetesIngressNGINX`)도 있다.

**62장에**: `capstone/70-gateway.yaml.txt`에는 HTTPRoute만 있다. 이름이 `farm`인 Gateway가 하나 더 있어야 붙는다.

### 2.8 38장 네트워크 폴리시 (옛 29)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 29:109 | frontend가 아니면 모두 거부 | 그 파드가 있는 **노드에서 오는 것은 늘 들어온다**. 그래서 프로브가 산다 | [실습], `D/concepts/services-networking/network-policies/` |
| 29:27 | 거부 규칙은 없다 | 네트워크 폴리시에는 없다. 클러스터 전체용 ClusterNetworkPolicy에는 `Deny`가 있다 | 아래 |
| 29:210~218 | DNS를 `kube-system` 전체에 연다 | `k8s-app: kube-dns`까지 같은 칸에 적어 좁힌다 | [실습] |
| 29:147 | 들여쓰기 한 칸 차이 | 들여쓰기가 아니라 `-` 하나의 차이다 | |

- **빠진 것**: 보내는 쪽과 받는 쪽이 **둘 다** 열려야 한다는 것, 포트는 서비스가 아니라 파드의 포트라는 것, 막힌 모습, 읽은 대로 보여 주는 `kubectl describe`.
- **살릴 것**: 폴리시가 하나라도 걸리면 그 방향이 막힌 상태로 바뀐다는 설명(29:25), CNI가 지키지 않으면 아무 효과가 없다는 경고(29:174).

**실습 38-1. 한 걸음씩.** farm-web에서 DB를 부른다.

| 단계 | 결과 |
|---|---|
| 처음 | 네 파드(두 네임스페이스) 모두 닿는다 |
| 모두 막기(Ingress, Egress) | `bad address 'db:5432'`. **이름을 찾다 20초** 만에 포기한다. 주소로 부르면 3초 시간 초과(wget의 `-T 3`) |
| DNS 열기 | 이름은 풀리고 접속이 시간 초과 |
| farm-web에서 나가는 쪽만 열기 | 아직 시간 초과 |
| DB로 들어오는 쪽도 열기 | 된다. 다른 파드는 막힌다 |

DB 파드는 내내 `1/1`이었다(프로브는 막히지 않는다).

**실습 38-2. 한 칸과 두 칸.** DB의 `ingress.from`. O는 닿음, X는 시간 초과.

| 적은 것 | 우리 farm-web | 우리 guest | partner의 farm-web | partner의 guest |
|---|:-:|:-:|:-:|:-:|
| `podSelector`만 | O | X | X | X |
| 한 칸에 `namespaceSelector`와 `podSelector` | X | X | O | X |
| 두 칸으로 나눠서 | O | X | O | **O** |
| `namespaceSelector: {}` | O | O | O | O |
| `ingress: [{}]` | O | O | O | O |
| `ingress: []` | X | X | X | X |

`kubectl describe networkpolicy`에서 `From:`이 한 번 나오면 한 칸, 두 번이면 두 칸이다.

- **포트**: farm-web → farm-api의 `egress`에 80(서비스의 포트)을 적으면 막히고, 8080이나 이름 `http`를 적으면 된다 [실습].
- 이미 맺은 연결: 막기 전에 시작한 7초짜리 요청은 끝까지 갔다. 이것은 CNI마다 다르다(문서: implementation defined).
- 핑도 막혔다. 문서는 TCP, UDP, SCTP만 보장하고 ICMP는 정하지 않는다.
- 모두 막아도 `kubectl exec`은 된다 [실습]. 파드의 네트워크를 지나지 않고 노드의 kubelet을 거치기 때문이다. port-forward도 같다(facts-ops.md 6절).
- 지키는 CNI인지 확인하는 법: 모두 막는 폴리시를 넣고 다른 노드의 파드에서 불러 본다. 같은 노드의 노드 주소에서 부르면 늘 되므로 속는다.
- 클러스터 전체: ClusterNetworkPolicy(`policy.networking.k8s.io/v1beta1`)가 옛 AdminNetworkPolicy와 BaselineAdminNetworkPolicy를 합쳤다. `tier: Admin`(네임스페이스가 못 뒤집는다) → 네트워크 폴리시 → `tier: Baseline`의 차례로 보고, 동작은 `Accept`, `Deny`, `Pass`다. Calico 3.32, Cilium 1.20부터(https://network-policy-api.sigs.k8s.io/implementations/). kindnet은 CRD가 없다. 아래 예는 CRD를 잠깐 깔아 서버 쪽 검사를 통과시킨 것이다.

```yaml
apiVersion: policy.networking.k8s.io/v1beta1
kind: ClusterNetworkPolicy
metadata: {name: keep-partner-out}
spec:
  tier: Admin
  priority: 10                 # 작을수록 먼저
  subject: {namespaces: {matchLabels: {kubernetes.io/metadata.name: farm}}}
  ingress:
  - {name: from-partner, action: Deny, from: [{namespaces: {matchLabels: {team: partner}}}]}
```

### 2.9 39장 볼륨 (옛 30의 1, 2)

- 틀린 곳은 적다. 옛 예제 `shared-cache`(30:47)는 돈다. 30:99의 hostPath 경고는 살린다. 빠진 것은 `sizeLimit`, 메모리에 두는 emptyDir가 메모리 한도에 잡히는 것, 이미지 볼륨이다.

**실습 39-1.** 컨테이너의 1번 프로세스를 끝내니 `/tmp/inside.txt`는 사라지고 emptyDir의 `/data/note.txt`는 남았다(RESTARTS 1). 옆 컨테이너에 `readOnly: true`로 붙이면 `Read-only file system`. 파드를 지우면 노드의 `/var/lib/kubelet/pods/{UID}/volumes/kubernetes.io~empty-dir/`째로 사라진다.

**실습 39-2. 한도를 넘기면.** `sizeLimit: 10Mi`에 20MB를 적었다. 적는 순간에는 아무 일도 없고 **약 2분 뒤**에 쫓겨났다.

```text
cache-5dcc95bbf9-7kj6q   0/1   Error     0   2m10s     ← STATUS는 Evicted가 아니라 Error
cache-5dcc95bbf9-gvcdb   1/1   Running   0   1s
Warning  Evicted  Usage of EmptyDir volume "cache" exceeds the limit "10Mi".
```

파드의 `status.reason`은 `Evicted`다. 디플로이먼트가 새 파드를 띄우므로 같은 일이 되풀이된다.

- `medium: Memory`는 다르다. `sizeLimit: 16Mi`가 그대로 파일 시스템의 크기가 되어 넘기면 `No space left on device`다. 적은 만큼 컨테이너의 메모리로 센다(8MB를 적으니 `memory.current`가 11.5MB).
- hostPath: 없는 폴더를 `type: Directory`로 적으면 `ContainerCreating`에 머물고 `hostPath type check failed`. 노드의 `/etc`를 붙이면 kubelet의 설정까지 보인다는 데까지만 쓴다.
- 이미지 볼륨(1.36 정식): `volumes: [{name: i, image: {reference: "saessak/farm-api:1.0"}}]`. 이미지의 파일이 읽기 전용으로 붙는다 [실습].

### 2.10 40장 PV와 PVC (옛 30의 3~6)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 30:113~140 | NFS 서버 10.0.0.10 | 돌릴 수 없다. `standard`로 바꾼다 | |
| 30:229, 30:226~231 | 접근 방식이 마운트를 제한한다 | 짝을 지을 때와 노드에 붙일 때만 쓴다. ROX라고 적어도 쓰기를 막아 주지 않는다. 정말 막는 것은 RWOP뿐이다 | `D/concepts/storage/persistent-volumes/#access-modes` |
| 30:233 | EBS는 본질적으로 RWO만 | io2의 Multi-Attach가 있다. 파일 시스템 없이(`volumeMode: Block`)만 되고 앱이 조율해야 한다 | https://github.com/kubernetes-sigs/aws-ebs-csi-driver/blob/master/docs/multi-attach.md |
| 30:233 | 못 하는 방식이면 마운트가 실패 | 그 전에 멈춘다. PVC가 `Pending`이고 `ProvisioningFailed` | [실습] |
| 30:249 | 용량은 요청 이상 | 맞다. 그런데 **한도는 아니다**. 5Mi를 신청하고 40MB를 적어도 됐다(`standard`는 노드의 폴더다). 클라우드 디스크는 그 크기로 만들어진다 | [실습] |

- **빠진 것**: 이벤트로 본 순서, Retain에서 되살리는 법, 디플로이먼트에 디스크 하나를 붙였을 때의 롤아웃.
- **살릴 것**: 신청과 제공을 나눈 까닭(30:104), 상태 넷(30:170), 운영 DB는 Retain(30:220).

**실습 40-1. 순서.** PVC만 만들면 `Pending`, `WaitForFirstConsumer  waiting for first consumer to be created before binding`. 파드를 만들면 `Provisioning` → `ProvisioningSucceeded`(3초) → **그다음에** 파드가 `Scheduled`. PV에는 그 노드에만 붙는다는 `nodeAffinity`가 적힌다. 기다리는 까닭: 디스크를 먼저 만들면 파드가 못 가는 노드에 생길 수 있다. 파드에 `nodeName`을 직접 적으면 스케줄러를 건너뛰어 PVC가 계속 `Pending`이다(문서).

**실습 40-2. 접근 방식.**

| 해 본 것 | 결과 |
|---|---|
| RWO에 파드 둘, 같은 노드 | 둘 다 쓴다(한 파일에 두 줄) |
| RWO, 다른 노드로 보내면 | `didn't match PersistentVolume's node affinity`(이 디스크가 노드에 묶여 있어서다) |
| RWOP에 두 번째 파드 | `Pending`, `PersistentVolumeClaim with ReadWriteOncePod access mode already in-use by another pod` |
| RWX | PVC `Pending`, `NodePath only supports ReadWriteOnce and ReadWriteOncePod (1.22+) access modes` |

문서는 RWOP가 CSI 볼륨만 된다고 적지만 CSI가 아닌 `standard`에서도 스케줄러가 막았다.

**실습 40-3. 롤아웃이 멈춘다.** RWOP 디스크를 쓰는 디플로이먼트를 다시 굴리니 새 파드가 `Pending`이고 끝나지 않았다. 옛 파드가 디스크를 쥐고 있기 때문이다. `strategy: Recreate`로 바꾸니 끝났다. 클라우드의 RWO 디스크에서 새 파드가 다른 노드로 가도 같은 일이 생긴다.

**실습 40-4. 지우기.** 쓰는 중에 PVC를 지우면 `Terminating`에 머문다(finalizer `kubernetes.io/pvc-protection`). 파드가 사라지면 PVC, PV, 데이터가 함께 사라졌다(`Delete`).
**Retain에서 되살리기**: `kubectl patch pv {이름} -p '{"spec":{"persistentVolumeReclaimPolicy":"Retain"}}'` → PVC를 지우면 PV가 `Released` → `volumeName`을 적어 PVC를 다시 내면 `already bound to a different claim`으로 `Pending` → PV의 `spec.claimRef`를 비우면 `Available` → `Bound`. 옛 파일이 그대로 있었다. 스토리지클래스의 `reclaimPolicy`를 물려받아 기본이 `Delete`이므로, 만든 뒤에 PV를 고쳐야 한다.

**묶이지 않을 때의 이벤트 [실습]**: 클래스 이름 오타 → `storageclass.storage.k8s.io "fast-ssd" not found`. `storageClassName: ""`이고 맞는 PV 없음 → `no persistent volumes available for this claim and no storage class is set`. 5Gi PV에 3Gi를 신청하면 5Gi를 통째로 차지하고, 뒤이은 1Gi 신청은 기다린다.
만든 뒤 바꿀 수 있는 것은 크기와 `volumeAttributesClassName`뿐이다.

### 2.11 41장 CSI와 스냅샷 (옛 31)

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 31:81~88 | 파드를 노드에 배정한 뒤 디스크를 만든다 | 스케줄러가 노드를 **골라 PVC에 적고**, 디스크가 생긴 뒤에 배정한다 | [실습] 40-1 |
| 31:89~91 | kubelet → 노드 플러그인 → 클라우드에 attach | 배정 뒤 컨트롤러 매니저가 VolumeAttachment를 만들고 external-attacher가 붙인다. 그다음 kubelet이 마운트한다 | [실습] |
| 31:33~46 | 사이드카 넷 | 노드마다 뜨는 node-driver-registrar가 빠졌다. 스냅샷에는 snapshot-controller도 있어야 한다 | https://kubernetes-csi.github.io/docs/sidecar-containers.html |
| 31:161, 31:202 | 줄일 수 없다 | `status.capacity`보다 작게는 못 한다. 아직 끝나지 않은 늘리기의 요청은 낮출 수 있다(1.34 정식) | `D/concepts/storage/persistent-volumes/` |
| 31:155, 32:190 | 블록 스냅샷만으로는 깨진다 | 디스크 하나에 데이터와 WAL이 함께 있으면 PostgreSQL은 갑자기 꺼진 것으로 보고 WAL을 다시 돌려 살아난다. 디스크가 둘로 나뉘면 같은 순간에 떠야 한다 | https://www.postgresql.org/docs/18/backup-file.html |

- **빠진 것**: VolumeAttributesClass(크기 말고 성능을 바꾼다. 1.34 정식, 드라이버가 지원해야 한다), 볼륨 묶음 스냅샷(`groupsnapshot.storage.k8s.io/v1`. 라벨로 PVC를 고른다. 1.36에서 정식. `B/2026/05/08/kubernetes-v1-36-volume-group-snapshot-ga/`), 스냅샷을 지우지 못하는 때.
- **살릴 것**: 저장소 코드가 쿠버네티스 안에 있던 시절의 문제(31:21), 오브젝트 셋을 PV와 PVC에 견준 설명(31:100).

**실습용 드라이버 깔고 지우기.** 공식 csi-hostpath를 한 네임스페이스로 줄였다. 컨테이너 여섯(드라이버, node-driver-registrar, provisioner, attacher, resizer, snapshotter)과 snapshot-controller. 처음에는 이미지를 받느라 40초쯤 걸린다.

```bash
{lab}/bin/t kubectl apply -f /work/r-d/csi-snapshot-crds-8.7.1.yaml
sed 's/csi-lab/k41-csi/g' {lab}/work/r-d/csi-lab.yaml | {lab}/bin/k apply -f -
{lab}/bin/k -n k41-csi rollout status sts/csi-hostpath      # 스토리지클래스와 스냅샷 클래스의 이름도 k41-csi
# 지우기: 파드와 PVC와 스냅샷 먼저, 그다음 드라이버, 마지막에 CRD
```

드라이버가 노드 하나에만 떠서 `volumeBindingMode: Immediate`로 두었다. `WaitForFirstConsumer`로 하면 다른 노드가 골라져 `no topology key found for node saessak-worker`로 멈춘다. 진짜 드라이버는 데몬셋으로 노드마다 뜬다.

**실습 41-1. 붙기까지.**

| 시각 | 누가 | 무엇 |
|---|---|---|
| 59:26 | external-provisioner | `Provisioning` → 드라이버 `CreateVolume` |
| 59:27 | external-provisioner | `ProvisioningSucceeded`, PV가 생기고 `Bound` |
| 59:31 | 스케줄러 | `Scheduled` |
| 59:32 | attachdetach-controller | `SuccessfulAttachVolume`. `kubectl get volumeattachment`에 `ATTACHED true` |
| 59:41 | kubelet | 드라이버 `NodeStageVolume` → `NodePublishVolume` |
| 59:42 | kubelet | 컨테이너 시작 |

이 드라이버는 붙이는 일이 없어 `ControllerPublishVolume`은 불리지 않는다. 클라우드 디스크에서는 이 자리에서 서버에 디스크가 붙는다.

**실습 41-2. 늘리기.** 50Mi를 80Mi로 고치면 `Resizing` → `FileSystemResizePending`을 거쳐 약 70초 뒤 `FileSystemResizeSuccessful`. 파드는 다시 뜨지 않았다(RESTARTS 0). 작업 중에 60Mi로 낮춘 요청은 받아들여졌지만 이미 진행되던 80Mi로 끝났다. 끝난 뒤 줄이면 `field can not be less than status.capacity`. `standard`에서는 `the storageclass that provisions the pvc must support resize`로 거절된다.

**실습 41-3. 스냅샷.** 두 줄 적고 스냅샷, 그 뒤 한 줄 더 적었다. 되살린 PVC에는 두 줄, 원본을 바로 복제한 PVC에는 세 줄이 있었다.

```text
NAME             READYTOUSE   SOURCEPVC   RESTORESIZE   SNAPSHOTCLASS   SNAPSHOTCONTENT        AGE
before-upgrade   true         db-data     80Mi          r-d-csi         snapcontent-5f8771ca…  5s
```

- 작은 크기로 되살리면 `requested volume size 10485760 is less than the size 83886080`.
- 원본 PVC를 지워도 스냅샷은 남는다(이 드라이버). 스냅샷을 쓰는 PVC가 `Pending`이면 스냅샷이 지워지지 않는다: `SnapshotDeletePending  Snapshot is being used to restore a PVC`.
- "스냅샷은 백업인가"의 답: 같은 저장소 안에 있으므로 저장소나 계정을 잃으면 함께 잃는다. 다른 곳으로 옮겨야 백업이다.

### 2.12 42장 쿠버네티스에서 데이터베이스를 돌릴까 (옛 32의 4~6)

23장의 몫(옛 32의 1~3절)은 facts-workload.md 2.7에 있다.

| 줄 | 옛 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 32:150 | 오퍼레이터도 안에서 스테이트풀셋을 쓴다 | CloudNativePG는 파드와 PVC를 직접 다룬다. 까닭: PVC 크기를 못 바꾸고, 주 서버와 레플리카를 구별하지 못하고, WAL 디스크만 지워지면 빈 것으로 다시 만들어 망가뜨린다 | https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/controller.md |
| 32:137 | `db-0`을 주 서버로 정하는 패턴 | 뜰 때의 역할만 정한다. 그 파드가 죽어도 아무도 승격되지 않는다 | |
| 32:175 | 최신 판에서 PVC 정리 | 1.32에 정식이 됐다 | |
| 32:191 | `pg_dump`나 PITR을 크론잡으로 | 둘은 다르다. 시점 복구에는 물리 백업과 이어지는 WAL 보관이 있어야 한다. `pg_dump`로는 안 된다 | https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/backup.md |

- **살릴 것**: 디스크가 있다고 백업이 되는 것은 아니다(32:188), 되살려 보지 않은 백업(32:194), 이름 규칙에 맞춰 PVC를 미리 깔아 두는 되살리기(32:194).

**실습 42-1. 승격.** 오퍼레이터를 `kubectl apply --server-side`로 깔고(CRD가 커서 공식 설명도 이렇게 한다) `farm-pg.yaml`(인스턴스 셋, 256Mi, 한도 192Mi)을 넣었다. 셋이 다 뜨기까지 2분 남짓. 메모리는 오퍼레이터 41MiB, 인스턴스마다 40~61MiB.

```text
NAME      INSTANCES   READY   STATUS                     PRIMARY
farm-pg   3           3       Cluster in healthy state   farm-pg-1
```

- `kubectl get sts`는 비어 있다. 파드의 주인은 `Cluster/farm-pg`다. 서비스 셋: `farm-pg-rw`(주 서버), `farm-pg-ro`(레플리카), `farm-pg-r`(아무나).
- 0.5초마다 적으면서 주 서버 파드를 지우니 4초 안에 `farm-pg-2`가 주 서버가 됐고, **쓰기는 7초 끊겼다**. 옛 주 서버는 33초 뒤 레플리카로 돌아왔다. 앱은 다시 접속하기만 하면 된다.
- 만들 때 경고가 나온다: `This cluster has no synchronous replication configured. A primary failure can cause data loss for transactions not yet replicated.` 기본은 비동기 복제다. 잃으면 안 되면 `.spec.postgresql.synchronous`.
- 승격은 쿠버네티스 Lease로 하나만 하게 지킨다. 한 클러스터 안에서만 저절로 되고, 다른 클러스터로 넘기는 것은 사람이 한다.
- 백업은 플러그인으로 옮기는 중이다. 안에 든 객체 저장소 백업은 1.31이 마지막이고 1.32에서 사라진다.

| 디스크 | 좋은 점 | 내주는 것 |
|---|---|---|
| 로컬 | 빠르고 고르다. 노드마다 나뉘어 있다 | 노드가 사라지면 그 디스크도 사라진다. 레플리카에서 다시 베껴야 한다 |
| 네트워크 | 파드가 다른 노드로 가도 다시 붙는다 | 느리고 들쭉날쭉하다. 존을 넘지 못하는 것이 많다 |

CloudNativePG의 권장: 저장소가 복제하게 하지 말고 PostgreSQL이 복제하게 한다. 존 셋에 하나씩, PostgreSQL 전용 노드를 라벨과 테인트로 가르고, 쓰기 전에 `fio`와 `pgbench`로 잰다. 거래가 많거나 아주 큰 DB에는 로컬이 맞다(https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/architecture.md, 같은 폴더의 storage.md).

**관리형과 견주기. 묻는 순서(공유 결정 9의 근거)**: 새벽에 DB를 고칠 사람이 있나 → 쓰는 클라우드에 관리형이 있나 → 그것이 못 하는 것이 있나(확장, 판, 규정, 비용) → 디스크와 백업을 되살려 본 적이 있나. 앞의 둘이 "없다, 있다"면 관리형이다. 이 순서는 공식 문서의 것이 아니라 조사한 사람의 정리다.

## 3. 흔히 잘못 알려진 것

1. "서비스는 요청을 돌아가며 나눠 준다": 연결마다 무작위로 고른다(32, 34장).
2. "ClusterIP에 핑이 되면 서비스가 산 것이다": 엉뚱한 곳이 답할 수 있다(34장).
3. "kube-proxy가 노드 포트를 열고 듣는다", "모든 트래픽이 kube-proxy를 지난다": 커널의 규칙이 한다.
4. "IPVS가 가장 빠르니 바꾸라": 폐기 예고됐다. 갈 곳은 nftables다.
5. "전체 이름으로 부르면 DNS가 빠르다": 끝에 점이 없으면 가장 느리다(35장).
6. "헤드리스도 80을 8080으로 바꿔 준다": 아니다(32장).
7. "LoadBalancer 타입을 쓰면 로드밸런서가 생긴다": 만들어 줄 컨트롤러가 있어야 한다(33장).
8. "인그레스가 사라진다": 사라진 것은 ingress-nginx다. API는 남아 있고 새 기능만 없다(36장).
9. "라우트가 `Accepted`면 잘 도는 것이다": `ResolvedRefs`와 `PartiallyInvalid`도 본다(37장).
10. "들어오는 쪽만 막으면 된다", "서비스의 포트를 적는다": 양쪽이 열려야 하고 파드의 포트를 적는다(38장).
11. "모두 막으면 프로브도 죽는다": 같은 노드에서 오는 것은 막히지 않는다(38장).
12. "RWO는 파드 하나만 쓴다": 노드 하나다. 파드 하나는 RWOP다(40장).
13. "PVC의 크기는 쓸 수 있는 한도다": 저장소에 따라 다르다(40장).
14. "PVC를 지우면 데이터는 남는다": 기본은 함께 지운다(40장).
15. "스냅샷이 있으니 백업은 됐다": 같은 저장소 안에 있다(41장).
16. "스테이트풀셋이면 DB가 이중화된다": 이름과 디스크만 준다(42장).
17. "`emptyDir`의 `sizeLimit`을 넘기면 쓰기가 막힌다": 디스크에서는 쓰인 뒤에 파드가 쫓겨난다(39장).

## 4. 불일치와 미확인

1. **IPVS가 사라지는 판**: 문서(`virtual-ips`), KEP-5495, 1.38의 소스 경고문, 1.37 발표 글은 "1.40에서 기본으로 꺼지고 1.43에서 사라진다". 2026-11-16 블로그만 "1.40에서 없앨 계획". **앞쪽을 권한다**(넷이 같고 1.38 소스가 블로그보다 나중이다). facts-cluster.md는 뒤쪽("1.40에 없앨 계획")을 권하므로 하나로 정해야 한다.
2. **게이트웨이 API의 안정된 종류**: `kubernetes.io`는 넷, 배포 파일은 열.
3. **RWOP**: 문서는 CSI만, 실습은 `standard`에서도 막혔다.
4. **`trafficDistribution`의 값**: 문서는 셋, 1.37의 `kubectl explain`은 `PreferClose`만.
5. 미확인: Calico 3.33의 기본 데이터플레인(iptables인지 nftables인지). Cilium의 Kafka L7 정책(24:104)이 지금도 권해지는지. 맥에서 cloud-provider-kind의 `--enable-lb-port-mapping`. Docker Desktop에서 ClusterIP 핑의 결과.
6. 돌려 보지 않은 것: 볼륨 묶음 스냅샷, VolumeAttributesClass, NodeLocal DNSCache, MetalLB, Envoy Gateway, NGINX Gateway Fabric, 100개를 넘는 엔드포인트슬라이스. 문서로만 확인했다.
7. nftables의 출력은 클러스터가 아니라 따로 띄운 kube-proxy의 것이다. 본문에 실을 때 밝힌다.
8. 실습에 남은 것: 노드 `saessak-worker2`의 `/var/lib/csi-hostpath-data`와 `/var/lib/kubelet/plugins/csi-hostpath`. 노드 안의 폴더를 지우는 명령이 안전장치에 막혀 그대로 두었다. 볼륨은 모두 지워져 비어 있고, 41장이 다시 깔 때 이어 쓴다. 나머지(네임스페이스, CRD, 클러스터롤, 이미지, 컨테이너)는 치웠다.

## 5. 목차에 대한 의견

1. **31장 1절 "규칙 네 가지"는 셋으로.** 공식 문서의 모델이 셋이다(2.1).
2. **34장 1절의 "핑을 보내면"은 바꾼다.** 독자의 환경에 따라 답이 온다. "노드 어디에도 그 주소가 없다"와 "없는 포트로 부르면"으로(34-1).
3. **36장과 37장은 컨트롤러 하나를 이어 쓴다.** CRD와 Traefik을 36장에서 함께 깔고 37장은 있는 것으로 시작한다. 36장의 끝은 "경로를 고치지 못한다"로 맺으면 37장의 `URLRewrite`로 이어진다.
4. **33장 2절에 cloud-provider-kind를 넣는다.** `<pending>`이 주소로 바뀌는 모습까지 보일 수 있다.
5. **41장 5절은 디스크가 하나일 때와 둘일 때로 나눈다.** "스냅샷이면 깨진다"고 뭉뚱그리면 틀린다.
6. 40장 3절에 롤아웃이 멈추는 실험(40-3)을 넣는다. 처음 겪는 사람이 가장 많이 막히는 자리다.
7. 장의 순서와 나눔은 그대로 좋다. 35장을 32장 바로 뒤로 옮길 필요는 없다. 32장은 이름이 된다는 것만 쓰고 넘어간다.
8. 정해 줄 것: `traefik.yaml`(91줄)과 `csi-lab.yaml`(131줄)을 독자가 받을 파일로 `/files/study-kubernetes/`에 둘지. 본문에 접어 싣기에는 길다.
