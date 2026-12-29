# 43~47장 검증 보고

2026-12-28. 48~52장은 다른 담당이 맡았고 읽기만 했다. 고친 곳은 24곳이고, 용어 "공개 열쇠"를 "공개 키"로 바꾼 것(44장 다섯 곳과 그림 하나)은 한 곳으로 셌다.

## 고친 것과 근거

### 43장
- 5절 `cluster-admin`(막힘): 빌릴 이름을 `farm-admin`으로 정하고 `farm-admin.yaml`을 실었다. `cluster-admin`을 그 이름에 묶는 클러스터롤바인딩과, 그 이름만 빌리게 하는 클러스터롤 `borrow-farm-admin`이다. 소라에게는 `view`와 `borrow-farm-admin`만 묶고, 뒤의 것은 클러스터롤바인딩이어야 한다고 적었다. 감사 로그에 두 이름이 함께 적힌다는 것과, 이 파일이 운영 클러스터의 것이라는 말도 넣었다. 면접 Q5의 답과 핵심 정리를 여기에 맞췄다.
  - https://kubernetes.io/docs/reference/access-authn-authz/user-impersonation/ (`resourceNames` 예, "requires using a ClusterRole and a ClusterRoleBinding")
  - https://kubernetes.io/docs/concepts/security/rbac-good-practices/#least-privilege
  - https://kubernetes.io/docs/reference/config-api/apiserver-audit.v1/ (`user`와 `impersonatedUser`)
- 3절: `--as`는 남의 이름을 빌릴 권한이 있어야 통한다고 밝혔다.
- 2절: 인증서와 짝이 되는 개인 키가 kubeconfig에 함께 들어 있다고 먼저 적었다.
- 5절 표: PV를 만드는 권한이 왜 노드의 디스크가 되는지 적었다(https://kubernetes.io/docs/concepts/security/rbac-good-practices/#persistent-volume-creation).
- 5절: "감사 기록"을 "감사 로그"로 맞추고 뜻을 한마디 붙였다.

### 44장
- 4절(막힘): 서비스 어카운트에 역할을 적는 애너테이션을 싣고, 볼륨과 환경 변수는 EKS의 웹훅이 끼워 넣는다고 적었다. 내가 적을 것은 `serviceAccountName` 한 줄이다. Pod Identity도 EKS가 끼워 넣는다.
  - https://docs.aws.amazon.com/eks/latest/userguide/pod-configuration.html
  - https://docs.aws.amazon.com/eks/latest/userguide/pod-id-how-it-works.html
- 2절: 인증서는 왜 베껴도 못 쓰는지 적었다.
- "공개 열쇠"를 47, 51장과 같은 "공개 키"로 바꿨다. 그림 `44-cloud-exchange`도 다시 그려 light와 dark를 열어 보았다.

### 45장
- 2절 끝: 시크릿을 붙이는 실험을 어느 파드에서 어떻게 하는지 적었다.
- 3절: 라벨이 없으면 `privileged`로 친다(면접 Q3의 조각). https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-admission-controller/

### 46장
- 3절: `[Warn, Audit]`(면접 Q5의 조각). https://kubernetes.io/docs/reference/access-authn-authz/validating-admission-policy/#validation-actions
- 3절: `has()`의 뜻과 물음표가 없어도 되는 까닭.
- 3절: "바인딩을 지우고 다시 넣자"를 바인딩을 지운 뒤 파드를 다시 넣은 것으로 읽히게 고쳤다.
- 3절: 27장의 테인트를 "붙여 두었다"고 했으나 27장 2절 끝에서 떼었다. "붙여 보았다"로 고쳤다.
- 3절: 식이 `containers`만 본다는 말을 더했다(독자의 남는 질문 5).

### 47장
- 1절: 짧은 인증서로 한 서명을 나중에도 믿는 까닭. https://docs.sigstore.dev/about/security/
- 1절: 서명 확인 도구도 웹훅이라 `failurePolicy`를 함께 정한다(남는 질문 4의 뒷부분).
- 2절: "적은 등급"을 "`--severity`에 적어 둔 등급"으로.
- 3절 KMS(사실을 고침): 씨앗은 API 서버가 켜질 때 스스로 만들어 메모리에 두고, KMS에는 잠그러 한 번 다녀온다. 독자 보고의 제안("켜질 때 KMS에서 씨앗을 푼다")은 순서가 달라 그대로 쓰지 않았다. https://github.com/kubernetes/enhancements/tree/master/keps/sig-auth/3299-kms-v2-improvements

## 돌려 본 것 (네임스페이스 e43)

- 정해 둔 이름만 빌려지는 것: 클러스터 전체에 거는 것은 만들지 않으려고 사용자 대신 서비스 어카운트로 흉내 냈다(이쪽은 네임스페이스 안의 롤로 된다). 그냥 지우면 403, `--as`를 붙이면 통과, 적어 두지 않은 이름은 `cannot impersonate`였다.
- `farm-admin.yaml`은 글에서 뽑아 `--dry-run=server`로 받아들여지는 것까지만 확인했다.
- `securityContext`를 적지 않은 파드에 `securityContext: {}`가 붙는 것(`--dry-run=server`).
- `defaultMode: 0400`인 시크릿이 10001번에게 막히고 `fsGroup: 10001`을 더하면 읽히는 것. 권한 표시가 본문과 같았다. `hostPath`는 붙이지 않았다.
- 그림 열일곱 쌍을 light와 dark 모두 열어 본문과 맞췄다. 바깥 링크 72개와 앵커가 모두 살아 있다.
- 다른 장을 가리키는 문장은 그 장에서 낱말을 찾아 맞췄다. 장을 통째로 다시 읽은 것은 아니다.
- 린트: ERROR 0, WARN 2(아직 없는 10장과 62장 링크).

## 받아들이지 않은 것

- 43~47장의 막힘과 걸림은 모두 받아들였다(문장은 다듬었고, KMS는 위처럼 사실을 고쳐 썼다).
- 남는 질문 4의 앞부분(Kyverno 서명 확인 정책의 모양)은 싣지 않았다. 깔아 보지 않은 매니페스트를 더하는 일이고 분량이 는다. 공식 문서 링크가 있다.

## 다른 묶음에서 고칠 것

- 51장 5절: "43장의 `--as`로 힘을 빌린다"에 `--as=farm-admin`을 적으면 43장과 이어진다. 소라의 이름에 묶는 것은 `view`와 `borrow-farm-admin`이다.
- 61장 1절: `keep-fences` 정책은 `kubeadm:cluster-admins` 그룹만 들여보낸다. 운영에서 `--as=farm-admin`으로 일하면 그룹이 `system:authenticated`뿐이라 소라도 막힌다. 운영에서는 `request.userInfo.username == 'farm-admin'`을 더한다고 한마디 적거나 식에 넣는다. 돌려 본 것은 아니고 정책이 빌린 신분을 본다는 데서 나온 짐작이다.
- 47장이 51장으로 미룬 둘(`etcdctl`에 준 `server.crt`, 관리자의 파일을 쓴 두 곳)은 51장이 답해야 한다.
- 지침의 공유 결정 10이나 23에 `farm-admin`을 더하면 좋다. 사전에는 신분 빌리기(impersonation)를 넣을 만하다.
- 10장과 62장은 확인할 때 아직 없었다(45장이 가리킨다).

## 끝내 확인하지 못한 사실

- 사용자 이름 `farm-admin`을 `cluster-admin`에 묶고 실제로 빌리는 것까지는 이번에 돌리지 않았다. 근거는 공식 문서, 위의 흉내, 집필 때의 실험(43-44 보고)이다.
- EKS의 웹훅과 Pod Identity, KMS v2는 문서만 보았다.
