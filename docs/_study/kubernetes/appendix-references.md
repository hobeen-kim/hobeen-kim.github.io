---
title: "참고 자료"
description: "쿠버네티스와 도커 스터디의 본문이 근거로 든 공식 문서와 블로그, 규격 가운데 다시 찾아 읽을 만한 것을 골라, 무엇이 담겼고 어느 장에서 썼는지 적었다."
date: 2026-12-24
tags: [쿠버네티스, 도커, 참고 자료]
prev: /study/kubernetes/appendix-glossary
next: false
---

# 참고 자료

본문이 문장에 건 바깥 링크는 500개가 넘는다. 그 가운데 다시 찾아 읽을 만한 것을 고르고, 본문에는 없지만 곁에 두면 좋은 것을 몇 개 더해 78개를 갈래로 나눴다. 줄마다 무엇이 담겼는지 적고, 괄호에 그 이야기가 나오는 장의 번호를 붙였다. 링크는 2026년 12월 28일에 모두 열어 보았다.

자료는 거의 영어로 되어 있다. 처음부터 다 읽을 필요는 없다. 본문을 읽다가 더 알고 싶은 자리가 생겼을 때, 그 장의 번호가 붙은 것부터 펴 보면 된다. 도구의 문서는 판마다 내용이 달라지니, 내가 쓰는 판의 것인지 먼저 확인한다.

::: details 이 쪽의 차례
[[toc]]
:::

## 1. 컨테이너와 도커

Dockerfile을 고치다 막혔을 때와, 컨테이너가 속에서 어떻게 도는지 궁금할 때 펴 본다.

- [Dockerfile의 문법](https://docs.docker.com/reference/dockerfile/): Dockerfile에 적을 수 있는 줄이 모두 있다. `CMD`와 `ENTRYPOINT`를 함께 쓸 때의 표가 특히 쓸모 있다. (5장)
- [이미지를 잘 굽는 법](https://docs.docker.com/build/building/best-practices/): 도커가 권하는 습관을 모았다. 바탕 이미지를 고르고 다이제스트로 못 박는 이야기가 여기에 있다. (4, 5장)
- [여러 단계 빌드](https://docs.docker.com/build/building/multi-stage/): 짓는 방과 쓰는 방을 나누는 방법을 예제로 보여 준다. (6장)
- [distroless](https://github.com/GoogleContainerTools/distroless): 셸까지 뺀 이미지의 목록과, 안을 들여다봐야 할 때 쓰는 `debug` 태그를 설명한다. (6장)
- [도커와 방화벽](https://docs.docker.com/engine/network/packet-filtering-firewalls/): 도커가 연 포트를 ufw가 막지 못하는 까닭이 적혀 있다. 서버에 도커를 깔았다면 꼭 읽는다. (7장)
- [컴포즈 파일의 문법](https://docs.docker.com/reference/compose-file/): `compose.yaml`에 적을 수 있는 칸을 찾아볼 때 편다. (9장)
- [도커의 보안](https://docs.docker.com/engine/security/): 컨테이너의 벽이 무엇으로 이루어졌고 어디가 약한지 만든 쪽에서 설명한다. (1, 3장)
- [리눅스 네임스페이스](https://man7.org/linux/man-pages/man7/namespaces.7.html): 리눅스가 나눠 보여 줄 수 있는 여덟 가지의 목록이다. (3장)
- [cgroup v2](https://docs.kernel.org/admin-guide/cgroup-v2.html): `cpu.max`나 `memory.max` 같은 파일이 저마다 무슨 뜻인지 커널을 만드는 사람들이 적었다. 길어서 찾아보는 용도로 쓴다. (3, 25장)
- [OCI의 이미지 규격](https://github.com/opencontainers/image-spec): 이미지의 층과 설정과 목록이 어떤 모양이어야 하는지 정한 약속이다. (4, 10장)
- [dockershim이 빠진 일의 문답](https://kubernetes.io/blog/2022/02/17/dockershim-faq/): 쿠버네티스가 도커를 버렸다는 소문이 어디서 나왔고 실제로 무엇이 바뀌었는지 묻고 답한다. (10장)

## 2. 쿠버네티스를 처음 볼 때

전체의 모습을 잡고 싶을 때 읽는다. 앞의 둘은 짧아서 금방 끝난다.

- [쿠버네티스 소개](https://kubernetes.io/docs/concepts/overview/): 무엇을 해 주고 무엇을 해 주지 않는지 공식 문서가 직접 말한다. (11장)
- [쿠버네티스의 조상 Borg](https://kubernetes.io/blog/2015/04/borg-predecessor-to-kubernetes/): 구글이 사내에서 쓰던 것에서 무엇을 배워 왔는지 만든 사람들이 적었다. (11장)
- [클러스터의 구조](https://kubernetes.io/docs/concepts/architecture/): 컨트롤 플레인과 노드의 부품을 한 쪽에 모았다. (13장)
- [kind 시작하기](https://kind.sigs.k8s.io/docs/user/quick-start/): 노트북에 클러스터를 만들고, 직접 구운 이미지를 넣는 법이 있다. (12장)
- [kubectl 간추린 표](https://kubernetes.io/docs/reference/kubectl/quick-reference/): 자주 쓰는 명령을 모아 둔 공식 문서다. (15장, 부록 명령어 모음)
- [매니페스트로 관리하기](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/declarative-config/): `kubectl apply`가 무엇과 무엇을 견주어 고치는지 예를 들어 풀었다. (15장)
- [사라지는 API와 옮기는 법](https://kubernetes.io/docs/reference/using-api/deprecation-guide/): 어느 판에서 어떤 `apiVersion`이 없어지는지 적혀 있다. 판을 올리기 전에 본다. (14, 49장)
- [컨트롤러를 짜는 법](https://github.com/kubernetes/community/blob/main/contributors/devel/sig-api-machinery/controllers.md): 쿠버네티스 개발자들이 서로 지키는 규칙이다. 왜 변화가 아니라 지금 상태를 보는지 알 수 있다. (16장)
- [공식 용어집](https://kubernetes.io/docs/reference/glossary/): 영어 문서를 읽다가 모르는 말이 나오면 여기서 찾는다. (여러 장)

## 3. 파드와 워크로드

앱을 올리고 바꾸면서 가장 자주 펴게 되는 쪽들이다.

- [파드의 한살이](https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/): 단계, 다시 시작하는 규칙, 프로브, 끝낼 때의 차례가 모두 여기에 있다. 한 번은 끝까지 읽을 만하다. (17, 18장)
- [사이드카 컨테이너](https://kubernetes.io/docs/concepts/workloads/pods/sidecar-containers/): 앱보다 먼저 뜨고 나중에 끝나는 도우미를 적는 법이다. (18장)
- [디플로이먼트](https://kubernetes.io/docs/concepts/workloads/controllers/deployment/): 새 판으로 바꾸고, 멈추고, 되돌리는 일을 하나씩 보여 준다. (20장)
- [시크릿](https://kubernetes.io/docs/concepts/configuration/secret/): 저절로 암호화되지 않는다는 주의가 맨 앞에 있다. 만드는 법과 파드에 넣는 법을 다룬다. (21장)
- [스테이트풀셋](https://kubernetes.io/docs/concepts/workloads/controllers/statefulset/): 파드의 이름과 디스크를 어떻게 지켜 주고, 무엇은 해 주지 않는지 적혀 있다. (23장)
- [크론잡](https://kubernetes.io/docs/concepts/workloads/controllers/cron-jobs/): 시간대와 놓친 일정을 어떻게 다루는지 확인할 때 본다. (24장)

## 4. 자원과 자리, 자동으로 늘리기

파드가 `Pending`이거나 자꾸 쫓겨날 때 찾아보면 대개 답이 있다.

- [요청과 한도](https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/): 단위를 읽는 법과, 넘겼을 때 무슨 일이 생기는지 적혀 있다. (25, 28장)
- [노드 고르기](https://kubernetes.io/docs/concepts/scheduling-eviction/assign-pod-node/): 노드와 파드의 라벨을 보고 자리를 고르는 방법을 모두 모았다. (26장)
- [테인트와 톨러레이션](https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/): 노드가 끊겼을 때 파드가 5분 뒤에 옮겨지는 까닭도 여기에 있다. (12, 27, 57장)
- [노드가 바닥났을 때 내보내는 순서](https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/): 어느 파드부터 나가는지 정하는 세 가지 기준을 설명한다. (25, 28, 56장)
- [파드가 멈추는 까닭과 PDB](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/): 사람이 일부러 내보내는 것과 고장을 나누고, PDB가 어디까지 막는지 알려 준다. (28장)
- [HPA](https://kubernetes.io/docs/concepts/workloads/autoscaling/horizontal-pod-autoscale/): 파드 수를 셈하는 식과, 줄이는 속도를 늦추는 설정이 있다. (29, 30장)
- [Cluster Autoscaler의 자주 묻는 것](https://github.com/kubernetes-sigs/cluster-autoscaler/blob/main/pkg/FAQ.md): 노드가 왜 늘지 않고 왜 줄지 않는지 물음마다 답한다. (30장)
- [Karpenter가 노드를 치우는 법](https://karpenter.sh/docs/concepts/disruption/): 비거나 오래된 노드를 언제 어떻게 바꾸는지 적혀 있다. (30장)

## 5. 네트워크와 밖에서 들어오는 길

접속이 안 될 때는 57장의 차례를 따라가고, 이름이 풀리지 않는 것 같으면 아래의 진단 문서를 편다.

- [서비스](https://kubernetes.io/docs/concepts/services-networking/service/): 서비스의 종류와 칸을 빠짐없이 다룬다. 길지만 목차로 찾아 들어가기 쉽다. (32, 33, 35장)
- [가짜 주소와 kube-proxy](https://kubernetes.io/docs/reference/networking/virtual-ips/): 서비스의 주소가 노드에서 어떻게 파드의 주소로 바뀌는지, 방식마다 무엇이 다른지 설명한다. (32~34장)
- [kube-proxy의 nftables 방식](https://kubernetes.io/blog/2025/02/28/nftables-kube-proxy/): 규칙이 늘어도 왜 느려지지 않는지 잰 값과 그림으로 보여 준다. (34장)
- [gRPC가 한 파드로 쏠리는 까닭](https://kubernetes.io/blog/2018/11/07/grpc-load-balancing-on-kubernetes-without-tears/): 연결을 이어 쓰는 앱에서 서비스가 요청을 고르게 나누지 못하는 모습을 볼 수 있다. (34장)
- [손님의 주소가 바뀌는 곳](https://kubernetes.io/docs/tutorials/services/source-ip/): 서비스의 종류마다 앱에 어떤 주소가 보이는지 직접 해 보는 실습이다. (33장)
- [이름 풀이 진단하기](https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/): 이름이 풀리지 않을 때 볼 곳을 차례대로 적었다. (35장)
- [네트워크 폴리시](https://kubernetes.io/docs/concepts/services-networking/network-policies/): 모두 막기 같은 기본 예제가 있어 그대로 가져다 쓰기 좋다. (38장)
- [ingress-nginx의 은퇴](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/): 왜 그만두었고 쓰던 곳은 무엇을 해야 하는지 알린 글이다. (36장)
- [ingress-nginx에서 옮기기 전에](https://kubernetes.io/blog/2026/02/27/ingress-nginx-before-you-migrate/): 적지 않아도 걸려 있던 동작 다섯 가지를 짚는다. 모르고 옮기면 여기서 탈이 난다. (37장)
- [게이트웨이 API](https://gateway-api.sigs.k8s.io/): 오브젝트의 뜻부터 비율로 나누기까지 안내가 잘 되어 있다. (37장)
- [게이트웨이 API의 구현별 지원표](https://gateway-api.sigs.k8s.io/docs/implementations/versions/v1.7/): 내가 쓰는 프록시가 그 기능을 정말 지원하는지 확인한다. (37장)

## 6. 저장소와 데이터베이스

데이터가 걸린 일이니 명령을 치기 전에 먼저 읽는다.

- [PV와 PVC](https://kubernetes.io/docs/concepts/storage/persistent-volumes/): 디스크를 신청하고 늘리고 돌려주는 과정이 모두 있다. (40, 41장)
- [CSI 드라이버의 목록](https://kubernetes-csi.github.io/docs/drivers.html): 드라이버마다 스냅샷이나 크기 늘리기를 지원하는지 표로 볼 수 있다. (41장)
- [CloudNativePG가 원본을 바꾸는 과정](https://github.com/cloudnative-pg/cloudnative-pg/blob/v1.31.0/docs/src/failover.md): 원본이 죽은 뒤 무엇을 기다렸다가 누구를 올리는지 차례대로 적었다. (42장)

## 7. 권한과 보안

막는 설정은 틀려도 조용할 때가 많다. 적은 다음에는 정말 막히는지 꼭 시험한다.

- [RBAC](https://kubernetes.io/docs/reference/access-authn-authz/rbac/): 롤과 바인딩의 문법, 처음부터 들어 있는 롤의 목록이 있다. (43장)
- [RBAC에서 조심할 것](https://kubernetes.io/docs/concepts/security/rbac-good-practices/): 작아 보이지만 클러스터를 통째로 내주는 것과 같은 권한을 짚어 준다. (43장)
- [서비스 어카운트](https://kubernetes.io/docs/concepts/security/service-accounts/): 파드에 계정을 주는 법과 토큰을 다루는 법을 간추렸다. (44장)
- [파드 보안 표준](https://kubernetes.io/docs/concepts/security/pod-security-standards/): 세 단계가 저마다 어떤 칸을 막는지 표로 적혀 있다. (45장)
- [어드미션 정책](https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/): 규칙을 식으로 적고 거는 법을 예제와 함께 다룬다. (46장)
- [어드미션 웹훅을 잘 쓰는 법](https://kubernetes.io/docs/concepts/cluster-administration/admission-webhooks-good-practices/): 웹훅 서버가 죽어 클러스터가 멈추는 일을 피하려면 무엇을 지켜야 하는지 모았다. (46장)
- [시크릿을 잠가서 저장하기](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/): 저장 암호화를 켜고, 이미 있던 것을 다시 쓰는 차례가 있다. (47장)
- [cosign으로 서명하기](https://docs.sigstore.dev/cosign/signing/overview/): 이미지에 서명하는 방법과, 공개 로그에 무엇이 남는지 알려 준다. (47장)
- [SOPS](https://getsops.io/docs/): 매니페스트에서 값만 잠그는 도구의 설명서다. (47, 55장)
- [감사 로그](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/): 무엇을 얼마나 자세히 남길지 정책을 적는 법을 다룬다. (47장)

## 8. 클러스터를 세우고 돌보기

판을 올리는 날에는 앞의 셋을 펴 두고 한다.

- [쿠버네티스의 판과 지원 기간](https://kubernetes.io/releases/): 지금 돌봐 주는 판과 끝나는 날짜가 있다. (49장)
- [부품 사이에 허용되는 판 차이](https://kubernetes.io/releases/version-skew-policy/): 무엇부터 올려야 하는지가 이 규칙에서 나온다. (12, 49장)
- [kubeadm으로 판 올리기](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-upgrade/): 컨트롤 플레인과 노드에서 칠 명령을 차례대로 적었다. (49장)
- [kubeadm의 인증서](https://kubernetes.io/docs/tasks/administer-cluster/kubeadm/kubeadm-certs/): 언제 끝나는지 보고, 손으로 갈고, 갈고 나서 무엇을 다시 띄워야 하는지 적혀 있다. (50, 51장)
- [etcd 되살리기](https://etcd.io/docs/v3.7/op-guide/recovery/): 스냅샷에서 되살릴 때 붙일 옵션과 까닭을 설명한다. (50장)
- [EKS의 판과 추가 요금](https://docs.aws.amazon.com/eks/latest/userguide/kubernetes-versions.html): 지난 판을 계속 쓰면 언제부터 값이 더 붙는지 확인한다. (52장)
- [EKS의 네트워크 비용 줄이기](https://docs.aws.amazon.com/eks/latest/best-practices/cost-opt-networking.html): 가용 영역을 넘는 통신과 NAT 게이트웨이에서 돈이 새는 자리를 짚는다. (52장)

## 9. 배포 도구와 GitOps

도구를 고르기 전이라면 GitOps의 네 줄부터 읽는다.

- [헬름의 차트](https://helm.sh/docs/topics/charts/): 차트의 폴더에 무엇이 들어가는지 하나씩 설명한다. (53장)
- [차트를 만들 때의 요령](https://helm.sh/docs/howto/charts_tips_and_tricks/): 설정이 바뀌면 파드를 새로 띄우게 하는 방법이 여기에 있다. (53장)
- [Kustomize 파일의 칸](https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/): `kustomization.yaml`에 적을 수 있는 칸마다 예제가 달려 있다. (54장)
- [GitOps의 네 가지 원칙](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md): 여러 회사가 함께 정리한 짧은 정의다. (55장)
- [Argo CD를 잘 쓰는 법](https://argo-cd.readthedocs.io/en/stable/user-guide/best_practices/): 앱의 소스와 매니페스트를 다른 저장소에 두라는 까닭을 설명한다. (55장)

## 10. 문제 해결과 확장

첫째 것은 새벽에 불려 나왔을 때를 위해 즐겨찾기에 넣어 둘 만하다.

- [떠 있는 파드 진단하기](https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/): 임시 컨테이너를 붙이고 사본을 띄워 들여다보는 법이다. (57장)
- [쿠버네티스 장애 이야기 모음](https://k8s.af/): 여러 회사가 공개한 사고 기록의 링크를 모아 두었다. 남이 넘어진 자리를 미리 볼 수 있다. (57장)
- [쿠버네티스 알림 규칙 모음](https://github.com/kubernetes-sigs/kubernetes-mixin/tree/master/alerts): 무엇에 알림을 걸지 막막할 때 출발점으로 삼는다. (56장)
- [CRD 만들기](https://kubernetes.io/docs/tasks/extend-kubernetes/custom-resources/custom-resource-definitions/): 스키마와 검사 규칙을 적는 법이 예제와 함께 있다. (58장)
- [Kubebuilder 책](https://book.kubebuilder.io/): 오퍼레이터 하나를 처음부터 끝까지 만들어 보는 안내서다. (59장)
- [Istio의 엔비언트 방식](https://istio.io/latest/docs/ambient/overview/): 사이드카 없이 메시를 두는 구조를 그림으로 설명한다. (60장)
- [여러 팀이 한 클러스터를 쓸 때](https://kubernetes.io/docs/concepts/security/multi-tenancy/): 무엇을 나눌 수 있고 무엇은 나눌 수 없는지 정리했다. (60, 61장)
- [Spring Boot 이미지의 층 나누기](https://docs.spring.io/spring-boot/reference/packaging/container-images/efficient-images.html): 라이브러리와 우리 코드를 다른 층에 담아 받는 양을 줄이는 법이다. (부록 Spring Boot 앱 올리기)
