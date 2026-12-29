# 사실: 배포와 관찰, 종합, 명령어 부록 (53~57장, 62장, appendix-kubectl)

조사일 2026-12-24. "실습"은 실습 클러스터(Kubernetes 1.37.0, containerd 2.3.4, kubectl 1.37.0, Helm 4.3.3, metrics-server 0.9.2)에서 직접 돌린 결과다. Argo CD와 Flux는 깔지 않고 공식 문서와 저장소로 확인했다. 줄 번호는 기준 커밋의 옛 글에서 센 것이다. "43:182"는 옛 43장 182줄이다.

## 0. 새 장마다 볼 곳
| 새 장 | 볼 절 |
|---|---|
| 53 헬름 | 2절, 1절의 3과 4 |
| 54 Kustomize | 3절 |
| 55 GitOps | 4절, 1절의 3 |
| 56 지표와 로그 | 5절, 1절의 7 |
| 57 문제 해결 | 6절, 1절의 2, 5, 6 |
| 62 종합 | 7절, 1절 전체 |
| appendix-kubectl | 8절 |
| appendix-glossary, appendix-references, README | 8.5절 |
| 8, 9, 23, 42장(PostgreSQL 18의 데이터 자리) | 1절의 1 |
| 12, 19, 32장(엔드포인트를 보는 명령) | 1절의 2 |
| 20, 29장(HPA와 `replicas`) | 1절의 3 |
| 5, 18, 25장(종료 코드, 다시 시작하는 간격, OOMKilled) | 6.3, 6.4절, 1절의 6 |
| 15장(kubectl 습관, kuberc) | 8.3절 |

## 1. 여러 장에 걸친 문제
1. **`postgres:18` 이미지는 데이터 자리가 바뀌었다.** 볼륨을 `/var/lib/postgresql`에 붙인다. `PGDATA`는 `/var/lib/postgresql/18/docker`다. 17까지 쓰던 `/var/lib/postgresql/data`에 붙이면 컨테이너가 바로 끝난다(실습). 첫 줄은 `Error: in 18+, these Docker images are configured to store database data in a format which is compatible with "pg_ctlcluster"`이고, `there appears to be PostgreSQL data in: /var/lib/postgresql/data (unused mount/volume)`가 이어진다. 이미지 안의 `postgres` 사용자는 uid와 gid가 999다. 근거: https://github.com/docker-library/postgres/pull/1259
2. **`kubectl get endpoints`는 폐기 경고를 낸다**(`Warning: v1 Endpoints is deprecated in v1.33+; use discovery.k8s.io/v1 EndpointSlice`). 대신 `kubectl get endpointslices -l kubernetes.io/service-name=farm-api`를 쓴다. 주의: 엔드포인트슬라이스의 ENDPOINTS 칸에는 **준비 안 된 파드의 주소도 나온다**(실습). 준비된 것만 보려면 `kubectl describe svc farm-api`의 `Endpoints:` 줄을 본다. 준비된 것이 없으면 그 줄이 비어 있다.
3. **HPA를 쓰는 디플로이먼트에는 `spec.replicas`를 적지 않는다.** 파일에 `replicas: 1`이 있으면 HPA가 3으로 올린 뒤에도 같은 파일을 다시 `kubectl apply`하는 순간 1로 떨어진다(실습). 헬름 4에서는 떨어지는 대신 업그레이드가 충돌로 실패한다(2.7절). Argo CD도 Git에 `replicas`를 두지 말라고 한다(https://argo-cd.readthedocs.io/en/stable/user-guide/best_practices/).
4. **Bitnami 이미지를 예제에 쓰지 않는다.** 판 번호가 붙은 무료 이미지가 2025년에 사라졌다(2.8절). 옛 43장의 의존성 예제가 이것이다.
5. **STATUS 칸은 phase가 아니다.** phase는 `Pending`, `Running`, `Succeeded`, `Failed`, `Unknown` 다섯뿐이고 `CrashLoopBackOff`, `ImagePullBackOff`는 kubectl이 컨테이너 상태의 이유를 보여 주는 말이다. `CrashLoopBackOff`인 파드의 phase는 `Running`이다(실습). 그래서 옛 부록의 `--field-selector=status.phase!=Running`은 가장 흔한 고장을 못 찾는다(8.1절).
6. **메모리 초과의 이유가 `OOMKilled`가 아니라 `Error`로 보일 때가 있다.** 노드 여럿이 커널 하나를 나눠 쓰는 kind에서 생기고 까닭은 6.4절에 있다. 쿠버네티스의 본래 동작은 `OOMKilled`이므로 25장은 그렇게 쓴다.
7. **이벤트는 한 시간 뒤에 사라진다**(kube-apiserver `--event-ttl` 기본 `1h0m0s`). 옛 글 어디에도 없다. "어젯밤에 왜 죽었나"를 이벤트로 찾을 수 없다. 실습에서도 02:25에는 01:27의 이벤트가 남아 있었는데 02:29에는 가장 오래된 것이 01:29였다. 근거: https://kubernetes.io/docs/reference/command-line-tools-reference/kube-apiserver/
8. **ingress-nginx는 2026년 3월에 은퇴했다.** 옛 47장과 용어집이 예로 든다. 근거: https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/
9. **다른 스터디가 옛 장을 가리킨다.** 파일 이름이 바뀌면 끊긴다. 이 묶음의 것: observability 33:129(44-kustomize-gitops), 16:105와 20:28(41-logging-tracing), 37:23(43-helm), 37:69(38-operator), keycloak 25:517(44-kustomize-gitops). 나머지는 security 15, 16장, infosec-engineer 13, 45, 56, 61장, keycloak 25장, android-internals 여섯 곳(01-container-basics)이다.
10. **실습 가상 머신은 여럿이 함께 쓰면 컨트롤 플레인이 흔들린다.** 조사하는 동안 kube-controller-manager와 kube-scheduler가 네 번 다시 시작했다(로그 `leaderelection lost`). 그때는 디플로이먼트를 만들어도 1분쯤 파드가 안 생긴다. 이상한 결과가 나오면 `kubectl -n kube-system get pod`의 RESTARTS를 먼저 본다.

## 2. 53장 헬름
### 2.1 판과 지원
| 무엇 | 값 | 출처 |
|---|---|---|
| 헬름 4.0.0 | 2025-11-12 | https://helm.sh/blog/helm-4-released/ |
| 지금 안정판 | 4.3.3(2026-12-06). Kubernetes 1.34~1.37을 받친다. 1.38은 아직 표에 없다 | https://helm.sh/docs/topics/version_skew/ |
| 헬름 3의 마지막 기능판 | 3.22.0(2026-09-09). 지금 3.22.2 | https://github.com/helm/helm/releases |
| 헬름 3의 지원 | 버그 수정은 2026-09-09에 끝났고 보안 수정은 **2027-02-10까지**다. 그 뒤로는 아무 판도 나오지 않는다 | https://helm.sh/blog/helm-v3-end-of-life |

"헬름 3의 지원이 끝났다"는 아직 틀린 말이다. 4.0 발표 글의 날짜(2026-07-08, 2026-11-11)는 2026-06-02 글에서 석 달씩 미뤄졌다.

### 2.2 옛 43장에서 틀린 것과 낡은 것
| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 43:34 외 전체 | 헬름 3만 있다 | 4가 안정판이고 기본 동작이 여럿 바뀌었다(2.3절) |
| 43:112~130 | `deployment.yaml` 예제 | 설치되지 않는다. `spec.selector`와 파드 라벨이 없다. 실습: `Deployment.apps "oldie-myapp" is invalid: [spec.selector: Required value, …` |
| 43:76, 214, 238~241 | Bitnami 저장소의 postgresql 13.x | 차트는 받아지지만 이미지 `bitnami/postgresql:16.1.0-debian-11-r25`가 404라 `ImagePullBackOff`가 된다(실습) |
| 43:182~187, 258 | `--atomic --wait` | 이름이 `--rollback-on-failure`로 바뀌었다. 켜면 `--wait`도 켜진다. `--atomic`은 경고를 내고 아직 된다 |
| 43:191~202 | 그림에서 `helm rollback 2`가 rev2로 돌아간다 | 되돌리기도 새 번호를 만든다. rev3에서 되돌리면 rev4가 생기고 설명이 `Rollback to 2`다(실습) |
| 43:172 | 각 리비전의 매니페스트가 보관된다 | 기본 10개까지만(`--history-max`, `HELM_MAX_HISTORY`) |
| 43:152 | `helm install --dry-run --debug` | `--dry-run`만 쓰면 폐기 경고. `--dry-run=client`나 `=server`로 적는다 |
| 43:204 | 지우면 이력까지 지워진다 | 맞지만 남는 것이 있다는 말이 없다(2.6절) |

### 2.3 헬름 4에서 바뀐 것 (https://helm.sh/docs/overview/ , https://helm.sh/docs/changelog/)
| 무엇 | 헬름 3 | 헬름 4 (아래 두 줄은 문서, 나머지는 실습) |
|---|---|---|
| 적용 방식 | 클라이언트가 세 가지를 견줘 고친다 | 새로 설치하면 서버 쪽 적용(`managedFields`가 `helm`, `Apply`). 헬름 3으로 깐 릴리스를 4로 올리면 옛 방식을 이어 가고, `--server-side=true`를 주면 넘어간다 |
| 손이나 HPA가 바꾼 칸 | 조용히 덮는다 | 충돌로 실패한다. `--force-conflicts`로 덮는다 |
| 옵션 없이 기다리는 것 | 훅만 | 훅만(`hookOnly`). `--wait`는 `watcher`(kstatus), 옛 방식은 `--wait=legacy` |
| `--force` | 통째로 갈아 끼우기(replace) | `--force-replace`로 이름이 바뀌었고 서버 쪽 적용과 함께 못 쓴다. 헬름 4로 깐 릴리스를 CI가 `--force`로 올리면 `cannot use server-side apply and force replace together`로 실패한다 |
| `helm list` | deployed와 failed만. `-a`로 모두 | 모든 상태를 보여 준다. `-a`는 없어져 오류가 난다 |
| 플러그인 | 바로 설치 | 묶음(`.tgz`)으로 깔면 서명을 확인한다. 없으면 실패 |
| `--post-renderer` | 실행 파일 | 플러그인 이름 |
| `helm registry login` | 주소 전체도 됨 | 도메인만 |

### 2.4 가장 작은 차트 (실습)
파일 넷이면 된다. `Chart.yaml`(`apiVersion: v2`, `name: farm-api`, `version: 0.1.0`, `appVersion: "1.0"`), `values.yaml`(`replicas: 1`, `image.repository`, `image.tag: ""`, `greeting`, `resources`), `templates/deployment.yaml`, `templates/service.yaml`. 돌려 본 차트는 `{임시 폴더}/lab/work/r-f/farm-api/`에 있다. 템플릿에서 새로 배울 줄은 이만큼이다.

```yaml
metadata: {name: {{ .Release.Name }}}
spec:
  replicas: {{ .Values.replicas }}
  # …
          image: "{{ .Values.image.repository }}:{{ .Values.image.tag | default .Chart.AppVersion }}"
          env:
            - name: GREETING
              value: {{ .Values.greeting | quote }}
          {{- with .Values.resources }}
          resources:
            {{- toYaml . | nindent 12 }}
          {{- end }}
```

`helm create`가 만드는 골격은 파일이 열둘(HPA, 인그레스, HTTPRoute, 시험 파드까지)이라 처음 보기에 많다. 작은 것부터 쓰고 골격은 뒤에 보여 준다. 골격의 디플로이먼트는 `{{- if not .Values.autoscaling.enabled }}`일 때만 `replicas`를 적는다.

### 2.5 설치하고, 올리고, 되돌리기 (실습)
`helm template dev ./farm-api -f values-dev.yaml`로 결과를 먼저 보고, `helm install prod ./farm-api -f values-prod.yaml`을 돌린다. 바로 `kubectl get deploy`를 보면 `0/2`인데 헬름은 이미 `STATUS: deployed`, `DESCRIPTION: Install complete`라고 한다. 옵션 없이는 파드를 기다리지 않는다. 릴리스 기록은 시크릿이다: `sh.helm.release.v1.prod.v1`, 종류는 `helm.sh/release.v1`. 안에 차트와 값과 매니페스트가 통째로 들어 있다(값에 적은 비밀번호도).

없는 태그 `9.9`로 `helm upgrade`하면 **성공으로 끝난다**(`Happy Helming!`, 종료 코드 0). 파드는 `ErrImagePull`이고 옛 파드 둘이 계속 받는다. `--rollback-on-failure --timeout 25s`를 붙이면 25초 뒤 실패하고 스스로 되돌린다(`Error: UPGRADE FAILED: release prod failed, and has been rolled back due to rollback-on-failure being set: … status: InProgress, message: Updated: 1/2`). 그때까지의 `helm history prod`:

```text
REVISION  STATUS      CHART           APP VERSION  DESCRIPTION
1         superseded  farm-api-0.1.0  1.0          Install complete
2         superseded  farm-api-0.1.0  1.0          Upgrade complete
3         superseded  farm-api-0.1.0  1.0          Upgrade complete
4         superseded  farm-api-0.1.0  1.0          Rollback to 2
5         failed      farm-api-0.1.0  1.0          Upgrade "prod" failed: resource Deployment/…
6         deployed    farm-api-0.1.0  1.0          Rollback to 4
```

3번은 없는 태그로 올린 것인데 `deployed`였다. `image.tag`를 값으로 바꾸면 APP VERSION은 `1.0` 그대로다. 지금 도는 이미지는 이 표로 알 수 없다.

### 2.6 되돌려도, 지워도 돌아오지 않는 것 (실습)
| 것 | rollback | uninstall | 근거 |
|---|---|---|---|
| DB에 적힌 데이터 | 그대로(되돌아가지 않는다) | PVC에 남는다 | 되돌린 뒤에도 파일이 그대로였다 |
| 스테이트풀셋이 만든 PVC | 그대로 | **남는다**. 다시 설치하면 옛 데이터가 보인다 | |
| `templates/`에 직접 적은 PVC | 그대로 | **지워진다**. `helm.sh/resource-policy: keep`을 붙이면 남고 `These resources were kept due to the resource policy`가 나온다 | |
| `crds/`의 CRD | 그대로 | 남는다. **upgrade해도 고쳐지지 않는다**(스키마에 칸을 더해 올렸는데 그대로였다) | https://helm.sh/docs/chart_best_practices/custom_resource_definitions/ |
| `templates/`에 적은 CRD | 그대로 | **지워지고, 사람이 따로 만든 그 종류의 오브젝트까지 모두 사라진다**(실습). 오퍼레이터를 지우다 데이터베이스를 잃는 사고가 이것이다(59장) | 지우기 전에 `helm get manifest`로 CRD가 있는지 본다 |
| 훅이 만든 잡 | 그대로 | 남는다. 다음 실행 직전에 지우고 새로 만드는 것이 기본(`before-hook-creation`) | https://helm.sh/docs/topics/charts_hooks/ |
| 네임스페이스(`--create-namespace`) | 그대로 | 남는다 | |

### 2.7 자주 걸리는 함정 (실습)
| 한 일 | 생긴 일 | 피하는 법 |
|---|---|---|
| `helm upgrade prod ./farm-api --set image.tag=2.0` | 지난번에 준 값이 모두 기본값으로 돌아간다. 복제본 2가 1로, 인사말도 처음 것으로 | 값 파일을 늘 함께 준다. 급하면 `--reuse-values`. 값을 하나도 안 주면 지난 값을 그대로 쓴다 |
| `values.yaml`에 `tag: 1.10` | 이미지가 `farm-api:1.1`이 된다. `tag: 20261224`는 `2.0261224e+07` | 따옴표를 붙인다. `--set`으로 준 `1.10`은 그대로 나온다 |
| `--set imgae.tag=2.0`(오타) | 아무 말 없이 무시된다 | `values.schema.json`에 `additionalProperties: false`. 오류: `at '': additional properties 'imgae' not allowed` |
| 컨피그맵만 바꿔 올림 | 파드가 다시 뜨지 않아 옛 값을 쓴다 | 파드 애너테이션에 `checksum/config: {{ include (print $.Template.BasePath "/configmap.yaml") . \| sha256sum }}` |
| `kubectl scale`이나 HPA가 복제본을 바꾼 뒤 upgrade | `Apply failed with 1 conflict: conflict with "kube-controller-manager" with subresource "scale" using apps/v1: .spec.replicas`. rollback도 같은 까닭으로 실패한다 | 차트에서 `replicas`를 뺀다. 한 번은 `--force-conflicts` |
| 이미 `kubectl apply`로 만든 앱을 헬름으로 설치 | `exists and cannot be imported into the current release: invalid ownership metadata` | `helm install … --take-ownership`. 파드는 다시 뜨지 않는다. 그다음 값을 바꿀 때 `kubectl-client-side-apply`와 충돌하면 `--force-conflicts`를 한 번 |

올리기 전에 미리 보기는 플러그인 없이도 된다: `helm template prod ./farm-api -f values-prod.yaml | kubectl diff -f -`. `helm-diff`(3.15.16)는 널리 쓰는 바깥 플러그인이다.

### 2.8 남의 차트
- 순서: `helm show values`로 값을 읽고, `helm template`으로 무엇이 만들어지는지 보고, 바꿀 값만 파일에 적고, `--version`으로 판을 고정해 설치한다.
- 예로 쓰기 좋은 것은 **metrics-server**다. kind에는 없어서 독자가 실제로 필요하다. `helm repo add metrics-server https://kubernetes-sigs.github.io/metrics-server/`, 차트 3.14.0(앱 0.9.0), `--set "args={--kubelet-insecure-tls}"`(kind의 kubelet 인증서 때문. 연습용).
- OCI 레지스트리: `helm package farm-api` → `helm push farm-api-0.1.0.tgz oci://…/charts` → `helm install prod oci://…/charts/farm-api --version 0.1.0`. 다이제스트로도 받는다(`oci://…/farm-api@sha256:…`). `helm repo add`와 `helm search repo`는 OCI에 쓰지 않는다. 실습에서 만든 차트 묶음은 860바이트였다.
- **Bitnami**: 2025-08-28부터 바뀌어 공개 카탈로그를 2025-09-29에 정리했다. 무료로 남은 것은 일부 이미지의 `latest`뿐이고(개발용), 판 번호가 붙은 옛 이미지는 고침이 끊긴 `docker.io/bitnamilegacy`로 옮겼다. 차트 소스는 Apache 2.0으로 남아 있고 OCI 차트도 나오지만 기본 이미지가 `bitnami/postgresql:latest`다. 근거: https://github.com/bitnami/containers/issues/83267 , 실습(태그 조회).
- 옛 방식의 저장소는 목록 파일을 통째로 받는다. Bitnami의 목록은 27MB가 넘어 메모리 256MB인 컨테이너에서 `helm repo add`가 OOM으로 죽었다.

살릴 것: `version`과 `appVersion`의 구분(43:64), `include`와 `template`의 차이(43:146), 서브차트에 값 넘기기(43:225). 빠졌던 것: 위 2.6과 2.7 전체, 시크릿 값이 릴리스 기록에 남는 것.

## 3. 54장 Kustomize
### 3.1 판
kubectl 1.37에 든 것은 5.8.1이다(`kubectl version`이 보여 준다). 따로 나오는 것은 5.8.3(2026-10-08). `kustomize edit`는 kubectl에 없고 따로 깔아야 한다. 근거: https://github.com/kubernetes-sigs/kustomize/releases

### 3.2 옛 44장 1~3절
| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 44:32 | `commonLabels` | 폐기됐다. `labels`를 쓴다. `commonLabels`는 셀렉터까지 바꾼다(3.4절의 사고) |
| 44:132 | `helmCharts` 칸으로 차트를 펼친다 | `--enable-helm`이 있어야 하고 **`kubectl apply -k`에는 그 옵션이 없다**. `kubectl kustomize --enable-helm . \| kubectl apply -f -`. 내려받아 둔 차트는 그 폴더의 `charts/` 아래에 있어야 한다 |
| 44:69~86 | 복제본을 패치로 바꾼다 | 되지만 `replicas:` 칸이면 두 줄이다 |
| 44:116 | 생성기를 한 문장으로 끝낸다 | 이 도구의 가장 쓸모 있는 기능이라 절 하나로 푼다(3.4절) |

아직 되지만 경고가 나오는 칸: `bases` → `resources`, `patchesStrategicMerge`와 `patchesJson6902` → `patches`, `commonLabels` → `labels`, `vars` → `replacements`. 경고 모양은 `# Warning: 'commonLabels' is deprecated. Please use 'labels' instead. Run 'kustomize edit fix' to update your Kustomization automatically.`이다. 문서는 `commonLabels`를 v1beta1에서 없애지 않겠다고 한다: https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/commonlabels/

### 3.3 도는 예 (실습)
```yaml
# base/kustomization.yaml
resources: [deployment.yaml, service.yaml]
configMapGenerator:
  - name: farm-config
    literals: ["GREETING=안녕하세요, 새싹농장입니다"]
images:
  - {name: farm-api, newTag: "1.0"}
```

```yaml
# overlays/prod/kustomization.yaml
resources: [../../base]
namespace: farm
images:
  - {name: farm-api, newTag: "2.0"}
replicas:
  - {name: farm-api, count: 2}
configMapGenerator:
  - name: farm-config
    behavior: merge
    literals: ["GREETING=새싹농장 운영 서버입니다"]
labels:
  - pairs: {env: prod}
    includeTemplates: true        # 파드에도 붙인다. 셀렉터는 건드리지 않는다
patches:
  - path: memory.yaml             # 이름이 적힌 조각. target이 없어도 된다
  - target: {kind: Service, name: farm-api}
    patch: |-
      - op: add
        path: /metadata/annotations
        value: {owner: farm-team}
```

`memory.yaml`은 `apiVersion`, `kind`, `metadata.name`과 바꿀 칸(`limits.memory: 192Mi`)만 적은 디플로이먼트 조각이다(돌려 본 것은 `{임시 폴더}/lab/work/r-f/kz/`). `kubectl kustomize overlays/prod`로 보고 `kubectl diff -k`로 견준 다음 `kubectl apply -k`로 넣는다. `kubectl diff`는 다른 것이 있으면 종료 코드가 1이다.

### 3.4 해시가 붙은 이름과 사고 하나 (실습)
- 생성된 컨피그맵의 이름은 `farm-config-d8t8t7fmdh`이고 디플로이먼트의 참조도 함께 바뀐다. 값을 고쳐 다시 넣으면 `farm-config-5cbc25gd7h`가 새로 생기고 파드가 저절로 다시 뜬다. 헬름의 checksum 애너테이션이 하던 일이다.
- 옛 컨피그맵은 지워지지 않고 쌓인다. 덕분에 `kubectl rollout undo`를 하면 설정까지 옛것으로 돌아온다(실습). `kubectl delete -k`도 지금 이름의 것만 지운다.
- `generatorOptions.disableNameSuffixHash: true`로 끌 수 있지만 끄면 저절로 다시 뜨지 않는다. 그 파일에 적은 생성기에만 듣는다(덧씌우기에 적어도 바탕의 이름은 그대로였다).
- **사고**: 이미 떠 있는 앱에 `commonLabels: {team: farm}`을 더해 넣었더니 디플로이먼트는 거절되고(`spec.selector: … field is immutable`) 서비스는 이미 바뀌어 있었다. 서비스의 셀렉터에 `team: farm`이 들어가 엔드포인트가 비었다. `kubectl apply`는 한 덩어리로 되돌려 주지 않는다는 것까지 보여 주는 좋은 예다.

### 3.5 조용한 실수 (실습)
| 실수 | 결과 |
|---|---|
| `target`의 이름을 틀린 JSON 패치 | **오류 없이 무시된다**. 복제본이 그대로 1이었다 |
| 이름이 틀린 조각(전략적 병합) | `no matches for Id Deployment.v1.apps/farm-apii`로 멈춘다 |
| 폴더 밖의 파일을 읽기 | `security; file '…/base/service.yaml' is not in or below '…'` |

### 3.6 헬름과 견주기
| | 헬름 | Kustomize |
|---|---|---|
| 다른 것을 적는 법 | 자리를 비워 두고 값을 넣는다 | 바탕을 그대로 두고 다른 줄만 덧씌운다 |
| 조건, 반복 | 된다 | 없다 |
| 설치 이력과 되돌리기 | 있다 | 없다(Git과 `kubectl rollout undo`가 맡는다) |
| 없어진 오브젝트 치우기 | upgrade가 치운다 | 안 치운다 |
| 남에게 나눠 주기 | 차트로 묶어 레지스트리에 | 폴더나 Git 주소 |
| 알맞은 곳 | 남이 만든 것을 깔 때, 여러 곳에 나눠 줄 때 | 우리 앱의 환경별 차이가 몇 줄일 때 |

## 4. 55장 GitOps
### 4.1 네 원칙 (OpenGitOps v1.0.0)
Declarative(적어 둔다), Versioned and Immutable(이력을 남기고 바꾸지 않는다), Pulled Automatically(가져온다), Continuously Reconciled(계속 맞춘다). 근거: https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md . 원칙은 "Git"이라고 못 박지 않는다. 이력이 남고 바뀌지 않는 저장소면 되고 Git은 대표적인 예다(같은 곳의 GLOSSARY.md, State Store).

### 4.2 판과 상태
| | Argo CD | Flux |
|---|---|---|
| 지금 안정판 | 3.6.7(2026-12-15). 3.7은 후보판(정식은 2027-02-02 예정) | 2.10.2(2026-12-10) |
| CNCF 졸업 | 2022-12-06(Argo) | 2022-11-30 |
| 받치는 Kubernetes | 3.6은 1.34~1.37로 시험했다 | 2.10은 1.35~1.37 |
| 고쳐 주는 판 | 최근 세 마이너. 석 달마다 새 마이너 | 최근 세 쿠버네티스 마이너만 지원 |
| 헬름 | `helm template`으로 펼치기만 한다. `helm ls`에 안 보인다. 3.5부터 헬름 4만 쓴다 | 헬름으로 설치하고 되돌린다(`HelmRelease`) |
| 화면 | 웹 화면이 있다 | 본체에는 없다(Flux Operator가 웹 화면을 준다) |
| 회사 사정 | | 만들던 Weaveworks가 2024년 2월에 문을 닫았다. 핵심 유지보수자 둘이 ControlPlane으로 옮겨 이어 갔다 |

출처: https://argo-cd.readthedocs.io/en/stable/developer-guide/release-process-and-cadence/ , https://www.cncf.io/projects/argo/ , https://www.cncf.io/projects/flux/ , https://github.com/fluxcd/flux2/releases/tag/v2.10.0 , https://www.cncf.io/announcements/2024/03/19/cloud-native-computing-foundations-fluxcd-project-gains-new-corporate-support/

### 4.3 Argo CD에서 알아야 할 것 (공식 문서)
- 깔기: `kubectl create namespace argocd` 다음 `kubectl apply -n argocd --server-side --force-conflicts -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml`. `--server-side`가 필요한 까닭은 CRD가 커서 클라이언트 쪽 적용의 애너테이션 한도(262KB)를 넘기 때문이다. install.yaml은 2.1MB이고 파드는 일곱(디플로이먼트 여섯, 스테이트풀셋 하나)이다.
- 메모리: 공식 최소 사양은 없다. install.yaml에는 자원 요청도 한도도 없다. argo-helm 차트가 주석으로 적어 둔 예시값을 더하면 요청 약 740Mi, 한도 약 1.2Gi다(https://github.com/argoproj/argo-helm/blob/main/charts/argo-cd/values.yaml). 노트북의 kind에는 `core-install.yaml`(화면과 API 서버 없음)이 가볍다.
- `Application`의 최소 모양: `project: default`, `source`(`repoURL`, `targetRevision`, `path`), `destination`(`server: https://kubernetes.default.svc`, `namespace`). 옛 44:160~179의 예는 맞다.
- Git을 **3분마다** 묻는다(120초에 흔들기 최대 60초). 바로 알리려면 웹훅.
- `automated`만 켜면 Git에서 사라진 것을 지우지 않고(`prune: false`), 손으로 고친 것도 되돌리지 않는다(`selfHeal: false`). 둘 다 따로 켠다. `selfHeal`은 5초 뒤에 다시 맞춘다.
- **자동 맞추기를 켜면 Argo CD의 되돌리기 단추를 못 쓴다**(`Rollback cannot be performed against an application with automated sync enabled`). 되돌리기는 `git revert`다.
- 같은 커밋으로 한 번 실패하면 다시 시도하지 않는 것이 기본이다(`retry`로 바꾼다).
- `Application`을 지워도 앱은 남는다. 함께 지우려면 `resources-finalizer.argocd.argoproj.io`를 붙인다.
- 두 가지 상태를 함께 본다: Synced/OutOfSync(Git과 같은가), Healthy/Progressing/Degraded(잘 도는가).

출처: https://argo-cd.readthedocs.io/en/stable/getting_started/ , …/faq/ , …/user-guide/auto_sync/ , …/operator-manual/declarative-setup/ (이 누리집은 자동 요청을 429로 돌려보내 같은 문서를 저장소의 v3.6.7 태그에서 읽었다)

### 4.4 Flux에서 알아야 할 것
`GitRepository`(`source.toolkit.fluxcd.io/v1`)가 가져오고 `Kustomization`(`kustomize.toolkit.fluxcd.io/v1`)이 넣는다. 이름이 같은 Kustomize의 `Kustomization`(`kustomize.config.k8s.io/v1beta1`)과 다른 오브젝트다. 옛 44:185~198의 예는 맞다. `spec.interval`마다 서버 쪽 적용으로 어긋난 것을 찾아 고친다(최소 60초). `prune`은 꼭 적어야 하는 칸이다. 멈추려면 `spec.suspend: true`. HPA가 바꾸는 칸은 2.9부터 `spec.ignore`로 비켜 갈 수 있다. 출처: https://fluxcd.io/flux/components/kustomize/kustomizations/

### 4.5 깔지 않고 보는 작은 GitOps (실습)
3초마다 `git pull` 하고 `kubectl diff -k`가 다르다고 하면 `kubectl apply -k`를 하는 반복문이다. 네 원칙이 그대로 보여서 Argo CD 앞에 두기 좋다.

```bash
while true; do
  git -C agent pull -q
  kubectl diff -k agent/overlays/prod >/dev/null || kubectl apply -k agent/overlays/prod
  sleep 3
done
```

```text
11:05:18 다르다. 맞춘다 (7cb5b79)      처음 올린 것
11:05:27                               손으로 kubectl scale … --replicas=1
11:05:30 다르다. 맞춘다 (7cb5b79)      3초 만에 2로 돌아왔다
11:05:35                               git push: API를 1.0으로
11:05:37 다르다. 맞춘다 (3e9745c)
11:05:43                               git revert, 공지 컨피그맵을 Git에서 지움
11:05:44 다르다. 맞춘다 (2a7daa4)      2.0으로 돌아왔다. 공지 컨피그맵은 클러스터에 남았다
```

마지막 줄이 `prune`이 필요한 까닭이다. `kubectl apply --prune`은 1.37에서도 알파이고, `--applyset`은 `KUBECTL_APPLYSET=true`를 켜야 보이는 알파다. 진짜 도구를 쓸 이유가 된다.

### 4.6 비밀값, 이미지 판, 저장소, 되돌리기
- 비밀값: Argo CD는 클러스터 안에서 채우는 방식(Sealed Secrets, External Secrets Operator, Secrets Store CSI Driver)을 강하게 권하고, 매니페스트를 만들 때 끼워 넣는 방식은 말린다. 만든 매니페스트가 Redis에 평문으로 남기 때문이다: https://argo-cd.readthedocs.io/en/stable/operator-manual/secret-management/ . Flux는 SOPS로 잠근 파일을 스스로 푼다. 자세한 것은 47장.
- 이미지 판: CI가 설정 저장소의 태그를 고쳐 커밋하거나(`kustomize edit set image`는 따로 깐 kustomize에만 있다) 도구가 새 이미지를 보고 커밋한다. Flux는 image-automation-controller가 있고, Argo CD Image Updater는 README가 중요한 운영에는 아직 권하지 않는다고 적는다: https://github.com/argoproj-labs/argocd-image-updater
- 저장소: 앱 소스와 설정을 나누라고 한다. 복제본만 바꿀 때 빌드가 돌지 않고, CI가 설정을 커밋해 스스로를 다시 부르는 고리를 막는다: https://argo-cd.readthedocs.io/en/stable/user-guide/best_practices/
- 되돌리기: `git revert`. DB와 PVC의 데이터, 이미 지워진 것은 돌아오지 않는다(2.6절과 같다).
- 헬름 차트나 바깥 바탕을 `HEAD`로 가리키면 Git은 그대로인데 결과가 달라진다. 판을 고정한다(같은 문서).

## 5. 56장 지표와 로그
### 5.1 옛 40, 41장
| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 40:51 | "Summary API(`/metrics/resource`)" | 둘은 다른 주소다. metrics-server가 읽는 것은 `/metrics/resource`, Summary API는 `/stats/summary` |
| 40:75 | 약 15초 윈도로만 들고 있다 | 15초는 긁는 간격(`--metric-resolution=15s`, 매니페스트의 값)이다. 응답의 `window`가 CPU를 잰 구간이고 실습에서 `11.935s`였다 |
| 40:182 | "억제(silence)" | 억제는 inhibition이고 silence는 잠시 끄기다. 관측성 스터디의 몫 |
| 40:195 | `rate(kube_pod_container_status_restarts_total[5m])…>0` | 다시 시작하는 간격이 5분까지 벌어지면 놓친다. 표준 규칙은 `max_over_time(kube_pod_container_status_waiting_reason{reason="CrashLoopBackOff"}[5m]) >= 1`이 15분(5.6절) |
| 41:45 | 로그 돌려쓰기를 "일정 크기"라고만 | `10Mi`씩 5개. `kubectl logs`는 마지막 파일만 읽는다(5.4절) |
| 41:59 | Loki 수집기로 Promtail | 2026-03-02에 지원이 끝났다. Grafana Alloy로 옮긴다: https://grafana.com/docs/loki/latest/send-data/promtail/ |

옛 40장 3~5절(Prometheus, Grafana, Alertmanager)과 41장 2~5절(EFK, Loki, 트레이스)은 관측성 스터디의 5~23장과 37장이 맡는다. 새 56장에서는 한 문단과 링크로 끝낸다.

### 5.2 `kubectl top`은 어디서 오나 (실습)
길: kubelet(안에 든 cAdvisor가 cgroup을 읽음) → metrics-server가 15초마다 모음 → `metrics.k8s.io` API → `kubectl top`과 HPA. metrics-server는 저장하지 않는다. README는 감시 도구로 쓰지 말고 필요하면 kubelet의 `/metrics/resource`를 직접 긁으라고 한다.
- API 판: 1.37에서 `metrics.k8s.io/v1`이 정식이 됐고 공식 문서의 예도 v1이다. **metrics-server 0.9.2는 아직 `v1beta1`만 내준다.** 그대로 치면 `the server could not find the requested resource`다. 예제는 `kubectl get --raw /apis/metrics.k8s.io/v1beta1/namespaces/farm/pods`로 쓴다.
- 파드가 뜬 직후에는 `podmetrics.metrics.k8s.io "…" not found`가 나온다. 15~30초 기다린다.
- kubelet의 주소(실습에서 받은 크기): `/metrics/resource`(11KB, CPU와 메모리만), `/metrics/cadvisor`(860KB, 컨테이너의 모든 것), `/metrics`(282KB, kubelet 자신), `/stats/summary`(51KB, JSON). `kubectl get --raw /api/v1/nodes/saessak-worker/proxy/metrics/resource`로 볼 수 있다.
- 깔기: `kubectl apply -f https://github.com/kubernetes-sigs/metrics-server/releases/latest/download/components.yaml`. kind는 `--kubelet-insecure-tls`가 있어야 한다.

### 5.3 top의 메모리와 free의 메모리 (실습)
`top`의 메모리는 working set이다: cgroup의 `memory.current`에서 `inactive_file`(당장 버려도 되는 파일 캐시)을 뺀 값. 40MB 파일을 되풀이해 쓰는 파드에서 이렇게 갈렸다.

```text
NAME        CPU(cores)   MEMORY(bytes)
cache-new   22m          1Mi

memory.current 42819584      (파드 안의 /sys/fs/cgroup/memory.current)
inactive_file  39923712      (같은 곳의 memory.stat)
anon             385024
```

- `free`가 다른 까닭: 컨테이너 안에서 `free`를 치면 컨테이너가 아니라 노드 전체가 나온다. 실습 노드에서 `free`의 used는 3062MB, `kubectl top node`는 312Mi였다. kind는 노드가 모두 컨테이너라 `free`가 가상 머신 전체를 보여 주는 탓도 크다.
- kind의 노드 셋은 저마다 메모리 4GB를 가진 것처럼 보이지만(`kubectl describe node`의 Capacity) 실제로는 한 가상 머신의 4GB를 나눠 쓴다.
- kubelet도 `memory.available`을 같은 셈으로 구하고 `free -m`을 쓰지 말라고 한다: https://kubernetes.io/docs/concepts/scheduling-eviction/node-pressure-eviction/#memory-signals

### 5.4 로그 (실습)
- 자리: `/var/log/pods/{네임스페이스}_{파드}_{UID}/{컨테이너}/{다시 시작한 횟수}.log`. `/var/log/containers/`에는 그 파일로 가는 심볼릭 링크가 있다. 한 줄의 모양은 `2026-12-24T01:44:26.980373358Z stdout F {"time": …}`(시각, 흐름, 온전한 줄인지, 내용)이다.
- 돌려쓰기: kubelet의 `containerLogMaxSize` `10Mi`, `containerLogMaxFiles` 5, 살펴보는 간격 `containerLogMonitorInterval` 10초. 로그를 빠르게 쏟으면 10초 사이에 20MB까지 커진 파일도 생겼다.

```text
-rw-r----- 1 root root  7396469 … 0.log
-rw-r----- 1 root root   378811 … 0.log.20261224-014814.gz
-rw-r----- 1 root root 20074880 … 0.log.20261224-014834
```

- **`kubectl logs`는 마지막 파일만 읽는다.** 마흔 덩이(약 30MB)를 쏟은 파드에서 `kubectl logs`는 34번째 덩이부터 보여 줬다. 공식 문서도 같은 말을 한다: https://kubernetes.io/docs/concepts/cluster-administration/logging/#log-rotation
- `--previous`는 바로 앞의 것 하나만이다. 여섯 번 죽은 파드의 폴더에는 `5.log`만 있었다.
- 파드를 지우면 로그도 없다: `error from server (NotFound): pods "chatty" not found`. 노드의 폴더도 곧 지워진다.
- 표준 출력으로 내지 않고 파일에 적은 로그는 `kubectl logs`에 안 나온다.
- 기본값: 라벨로 고르면(`-l`) 한 파드에 마지막 10줄만, `-f`로 따라가는 것은 한꺼번에 5개까지(`--max-log-requests`). 디플로이먼트의 모든 파드는 `kubectl logs deploy/farm-api --all-pods --prefix`. 그냥 `kubectl logs deploy/farm-api`는 파드 하나만 고른다(`Found 2 pods, using pod/…`).

### 5.5 이벤트
- 기본 한 시간. 같은 일이 되풀이되면 한 줄로 합치고 횟수를 센다(`85s (x103 over 6m27s)`).
- `kubectl events`가 시간순으로 보여 준다. `--for pod/farm-api-…`, `--types=Warning`, `--watch`. `kubectl get events`는 시간순이 아니라 `--sort-by=.lastTimestamp`를 붙여야 한다.
- 이벤트에 나오지 않는 것: 메모리 초과(파드의 `Last State`에만 있다), 앱의 오류.
- 이벤트는 네임스페이스에 속한다. `-n`을 빠뜨리면 `No events found in default namespace.`만 보인다.

### 5.6 처음 켤 알림
kubernetes-mixin(kube-prometheus-stack에 든 표준 규칙)에서 고른 것이다. 이름을 그대로 쓰면 찾아보기 쉽다. 근거: https://github.com/kubernetes-monitoring/kubernetes-mixin/tree/master/alerts

| 알림 | 조건 | 이어지는 시간 |
|---|---|---|
| KubePodCrashLooping | 이유가 `CrashLoopBackOff` | 15분 |
| KubePodNotReady | 준비되지 않은 파드 | 15분 |
| KubeDeploymentReplicasMismatch | 원하는 수와 도는 수가 다름 | 15분 |
| KubeNodeNotReady | 노드가 Ready가 아님 | 15분 |
| KubePersistentVolumeFillingUp | 남은 자리 3% 아래 | 1분 |
| 같은 이름(경고) | 15% 아래이고 나흘 안에 찰 것 같음 | 1시간 |
| KubeJobFailed | 실패한 잡 | 15분 |
| KubeHpaMaxedOut | HPA가 최댓값에 붙어 있음 | 15분 |

손님이 겪는 것(응답 시간, 오류 비율)에 거는 알림이 먼저라는 말은 관측성 15장으로 넘긴다.

## 6. 57장 문제 해결
### 6.1 옛 42장
| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 42:43 | "문제의 80%가 여기서 드러난다" | 근거 없는 숫자 |
| 42:63 | `0/3 nodes are available: insufficient cpu` | 지금 모양은 6.5절. 노드마다의 까닭을 세어 적고 밀어내기 결과를 덧붙인다 |
| 42:74 | `manifest unknown`, `unauthorized` | 레지스트리마다 다르다. 6.5절의 문장으로 |
| 42:84, 100 | 137은 OOMKilled, 126/127은 명령 문제 | 137은 SIGKILL이다. 이유가 `OOMKilled`인지 함께 본다. 실행 파일이 아예 없으면 127이 아니라 **128과 `StartError`**다(6.4절) |
| 42:88~98 | 상태 그림에 `ContainerCreating`, `CrashLoopBackOff`를 단계로 | phase가 아니다. 1절의 5 |
| 42:124 | MemoryPressure면 새 파드 거부 | `BestEffort` 파드만이다. 다른 등급은 톨러레이션이 저절로 붙어 배치된다: https://kubernetes.io/docs/concepts/scheduling-eviction/taint-and-toleration/#taint-nodes-by-condition |
| 42:126 | PIDPressure는 배치 거부만 | 축출도 한다(`pid.available`) |
| 42:143 | `cordon`을 하고 `drain` | `drain`이 막기부터 한다. emptyDir을 쓰는 파드가 있으면 `--delete-emptydir-data`가 없을 때 거절한다 |
| 42:161 | `kubectl get endpoints` | 1절의 2 |
| 42:169 | `jessie-dnsutils:1.3` | 공식 예는 `registry.k8s.io/e2e-test-images/agnhost:2.39`: https://kubernetes.io/docs/tasks/administer-cluster/dns-debugging-resolution/ |
| 42:201 | 파드가 안 생기면 controller-manager를 본다 | 거의 늘 거절된 것이다. 레플리카셋의 이벤트를 본다(6.7절) |
| 42:210 | 노드 디버그 | 끝나도 `node-debugger-…` 파드가 남는다. 직접 지운다 |

살릴 것: 안에서 밖으로 좁히는 네트워크 순서(42:149~156), 증상과 부품 짝짓기(42:201의 뒤 두 가지). 빠졌던 것: 6.3의 `CreateContainerConfigError`와 `FailedMount`, 6.7, 지워지지 않는 파드, 이벤트가 한 시간 뒤 사라지는 것.

### 6.2 어디서부터 볼까 (그림의 재료)
1. `kubectl get pod`: STATUS, READY, RESTARTS 세 칸. 2. 파드가 없으면 `kubectl describe rs`. 3. 있는데 안 뜨면 `kubectl describe pod`의 Events와 Last State. 4. 떴다 죽으면 `kubectl logs --previous`. 5. 떠 있는데 접속이 안 되면 `kubectl describe svc`의 Endpoints, 그다음 클러스터 안에서 불러 보기. 6. 노드 하나에 몰리면 `kubectl describe node`.

### 6.3 상태 이름별 (모두 실습)
고장을 한꺼번에 만들어 놓고 8분 뒤에 본 모습이다(줄 순서만 바꿨다). 뒤의 둘은 언뜻 멀쩡해 보인다.

```text
NAME                        READY   STATUS                       RESTARTS        AGE
too-big                     0/1     Pending                      0               8m11s
bad-image                   0/1     ImagePullBackOff             0               8m11s
bad-command                 0/1     CrashLoopBackOff             6 (2m39s ago)   8m11s
no-config                   0/1     CreateContainerConfigError   0               8m11s
no-config-volume            0/1     ContainerCreating            0               8m11s
notready-78497b4b9f-gzcwm   0/1     Running                      0               7m24s
oom                         1/1     Running                      1 (5m5s ago)    5m10s
```

| STATUS | 까닭 | 어디에 보이나 | 맡은 장 |
|---|---|---|---|
| `Pending` | 둘 노드가 없음, PVC가 묶이지 않음 | Events `FailedScheduling` | 26, 40 |
| `ContainerCreating`에서 멈춤 | 볼륨으로 붙일 컨피그맵이 없음, 디스크나 CNI | Events `FailedMount` | 21, 31, 40 |
| `Init:0/1`, `Init:Error` | 초기화 컨테이너가 안 끝남, 실패 | `kubectl logs 파드 -c 초기화컨테이너` | 18 |
| `ErrImagePull` ↔ `ImagePullBackOff` | 이미지 이름, 태그, 권한 | Events의 문장(6.5절). `logs`는 `is waiting to start: trying and failing to pull image` | 4, 47 |
| `InvalidImageName` | 이름의 모양이 틀림(대문자) | Events `InspectFailed` | 4 |
| `CreateContainerConfigError` | 환경 변수로 읽을 컨피그맵, 시크릿이 없음. root 이미지에 `runAsNonRoot` | Events `configmap "farm-config" not found` | 21, 45 |
| `RunContainerError` ↔ `CrashLoopBackOff` | 실행 파일이 없음 | Last State `StartError`, 128. `logs`는 비어 있다 | 5 |
| `Error` ↔ `CrashLoopBackOff` | 앱이 끝남 | Last State의 종료 코드, `logs --previous` | 18 |
| `OOMKilled`, 또는 `Running`인데 RESTARTS가 늘어남 | 메모리 한도 | Last State. **이벤트에는 없다** | 25 |
| `Running`, READY `0/1` | readiness 프로브 실패 | Events `Readiness probe failed: HTTP probe failed with statuscode: 404` | 19 |
| 지웠는데 안 사라짐 | finalizer가 남으면 컨테이너가 끝난 뒤 `Completed`로 보인 채 남는다. 노드가 사라지면 `Terminating` | `-o jsonpath='{.metadata.finalizers}'` | 14, 27 |
| `ContainerStatusUnknown` 또는 `Evicted` | 쫓겨난 파드. phase는 `Failed`, reason은 `Evicted` | `describe`의 Message | 28 |

- 같은 컨피그맵이 없어도 환경 변수로 읽으면 `CreateContainerConfigError`, 볼륨으로 붙이면 `ContainerCreating`에서 멈춘다. 둘 다 컨피그맵을 만들면 10초 안에 저절로 풀렸다.
- `ErrImagePull`은 받아 보고 실패한 순간, `ImagePullBackOff`는 다음 시도를 기다리는 동안이다. 번갈아 보인다. 기다리는 시간은 5분까지 는다: https://kubernetes.io/docs/concepts/containers/images/#imagepullbackoff
- 다시 시작하는 간격(kubelet 로그로 잰 것): 첫 번은 바로, 그 뒤 10초, 20초, 40초, 1분 20초, 2분 40초, 5분에서 멈춘다. 1.35부터 노드 설정으로 최댓값을 줄일 수 있다(`crashLoopBackOff.maxContainerRestartPeriod`, 기본 `5m0s`).

### 6.4 종료 코드 (모두 실습)
| 코드 | 뜻 | 이렇게 만들었다 |
|---:|---|---|
| 0 | 잘 끝났다(서버라면 끝나면 안 되는데 끝났다) | `exit 0`, STATUS `Completed` |
| 1 | 앱이 오류로 끝났다 | 파이썬 예외, `/crash` |
| 126 | 파일은 있는데 실행 권한이 없다 | `sh: /tmp/a.sh: Permission denied` |
| 127 | 셸이 명령을 못 찾았다 | `sh -c "pyhton app.py"`, 로그 `sh: pyhton: not found` |
| 128 | 컨테이너를 시작하지 못했다(`StartError`) | `command: ["pyhton", "app.py"]`, 메시지 `exec: "pyhton": executable file not found in $PATH`. 로그는 없다 |
| 134 | SIGABRT(128+6) | |
| 137 | SIGKILL(128+9). 이유가 `OOMKilled`면 메모리, 아니면 종료 유예를 넘겼거나 누가 죽였다 | `/leak` |
| 139 | SIGSEGV(128+11) | |
| 143 | SIGTERM(128+15). 끝내라는 말을 듣고 끝났다 | |
| 255 | CPU 종류가 다른 이미지 | 로그 `exec /bin/sh: exec format error` |

- **kind에서 `OOMKilled`가 안 보일 때**: kind로 노드를 여럿 띄우면 노드들이 커널 하나를 나눠 쓰다 inotify 인스턴스 한도(`fs.inotify.max_user_instances`, 기본 128)가 찬다. 그러면 containerd가 메모리 초과 신호를 놓쳐 이유가 `Error`(137)로 찍힌다. 노드의 containerd 로그에 `failed to watch oom events … too many open files`가 남는다. 512로 올리니 늘 `OOMKilled`로 나왔다. 독자도 만날 수 있으니 57장에 한두 문장으로 적는다. 근거: https://kind.sigs.k8s.io/docs/user/known-issues/
- 애플 실리콘 맥의 도커는 다른 CPU용 이미지도 흉내 내어 돌리므로 맥에서는 되고 서버에서 255로 죽을 수 있다(실습 환경에서도 amd64 이미지는 그냥 돌았다). 매니페스트의 `command`에 `$$`를 적으면 쿠버네티스가 `$` 하나로 바꾼다.

### 6.5 문장 읽기 (실습)
| 고장 | 이벤트의 문장 |
|---|---|
| 태그가 없음 | `failed to resolve reference "docker.io/library/nginx:9.9.9": … not found` |
| 저장소가 없거나 비공개(도커 허브) | `pull access denied, repository does not exist or may require authorization` |
| 없거나 비공개(ghcr) | `failed to authorize: failed to fetch anonymous token: … 403 Forbidden` |
| 레지스트리 주소가 틀림 | `dial tcp: lookup registry.saessak.example …: no such host` |
| 메모리 자리가 없음 | `0/3 nodes are available: 1 node(s) had untolerated taint(s), 2 Insufficient memory. preemption: 0/3 nodes are available: 3 Preemption is not helpful for scheduling.`(taint라고 한 하나는 컨트롤 플레인 노드다. 고장이 아니다) |
| nodeSelector에 맞는 노드가 없음 | `… 2 node(s) didn't match Pod's node affinity/selector …` |
| PVC가 안 묶임 | 파드 `pod has unbound immediate PersistentVolumeClaims`, PVC `storageclass.storage.k8s.io "fast-ssd" not found` |
| PVC가 없음 | `persistentvolumeclaim "farm-data" not found` |

### 6.6 떴는데 접속이 안 될 때 (실습, 클러스터 안의 파드에서 부름)
| 고장 | 보이는 것 | 걸린 시간 | 확인 |
|---|---|---|---|
| 이름이 틀림 | `Name does not resolve` | 0.1초 | `kubectl get svc`. 다른 네임스페이스면 `이름.네임스페이스` |
| 셀렉터가 틀림 | `Connection refused` | 1초 | `describe svc`의 Endpoints가 비었고 `endpointslices`도 `<unset>` |
| 준비 안 됨 | `Connection refused` | 1초 | Endpoints는 비었는데 `endpointslices`에는 주소가 있다(`ready: false`) |
| `targetPort`가 틀림 | `Connection refused` | 바로 | Endpoints가 `10.244.2.50:80`처럼 엉뚱한 포트 |
| 앱이 `127.0.0.1`에만 열림 | `Connection refused` | 바로 | Endpoints는 멀쩡하다. **`kubectl port-forward`로는 200이 나온다.** 파드 안에서 `netstat -ltn` |
| 네트워크 폴리시가 막음 | 시간 초과 | 정한 시간만큼 | `kubectl get networkpolicy`. 이름은 풀린다 |

외울 것 하나: 거절(refused)은 닿았는데 받는 이가 없다는 뜻이고, 시간 초과는 가다가 버려졌다는 뜻이다. `port-forward`는 서비스와 네트워크 폴리시를 거치지 않고 파드의 localhost로 들어가므로(모두 막은 파드에도 200이 나왔다) "포트포워드로는 되는데"는 서비스의 셀렉터와 포트, 네트워크 폴리시, 127.0.0.1에만 열린 앱 가운데 하나라는 단서다.

### 6.7 파드가 아예 안 생길 때 (실습)
`kubectl get deploy`가 `0/1`인데 `kubectl get pod`가 비어 있다. 디플로이먼트의 이벤트에는 `Scaled up replica set … from 0 to 1`만 있고 까닭은 **레플리카셋**에 있다(`kubectl describe rs`, 또는 `kubectl events --types=Warning`). 디플로이먼트의 Conditions에는 `ReplicaFailure True FailedCreate`가 붙는다.

- 파드 보안 표준: `pods "…" is forbidden: violates PodSecurity "restricted:latest": allowPrivilegeEscalation != false …`
- 할당량: `failed quota: small: must specify limits.memory for: farm-api`
- 서비스 어카운트: `error looking up service account …: serviceaccount "farm-sa" not found`

### 6.8 노드가 이상할 때
- kubelet은 10초마다 `kube-node-lease`의 리스를 새로 적는다(실습: 02:10:56 → 02:11:06). 소식이 끊기고 50초가 지나면(`--node-monitor-grace-period` 기본 50s) `NotReady`가 되고, 그로부터 5분 뒤에 파드를 옮긴다. 그 사이 `kubectl get pod`는 여전히 `Running`이라고 한다. 근거: https://kubernetes.io/docs/reference/command-line-tools-reference/kube-controller-manager/ , https://kubernetes.io/docs/concepts/architecture/nodes/#node-controller
- `kubectl describe node`의 Conditions(Ready, MemoryPressure, DiskPressure, PIDPressure), Allocated resources(요청의 합)를 본다. 노드 안에서는 `systemctl status kubelet`, `journalctl -u kubelet`, `crictl ps`, `df -h`.
- 노드를 끄는 실험은 함께 쓰는 클러스터라 하지 않았다. 출력 예는 https://kubernetes.io/docs/tasks/debug/debug-cluster/ 의 down 노드 예에 있다.

### 6.9 kubectl debug (실습)
- 도구 없는 이미지에 `exec`하면 `exec: "sh": executable file not found in $PATH`.
- `kubectl debug 파드 -it --image=busybox:1.37 --target=api -- sh`: 파드를 다시 띄우지 않고 임시 컨테이너를 붙인다. 네트워크는 늘 함께 쓴다(`wget -qO- http://127.0.0.1:8080/healthz`). `--target`이 있어야 앱의 프로세스가 보이고(`PID 1 python app.py`), `/proc/1/root/app`으로 앱의 파일도 본다. 없으면 자기 프로세스만 보인다.
- 붙인 것은 지울 수 없고 파드가 없어질 때 함께 없어진다. `kubectl get pod`의 READY와 RESTARTS는 그대로다.
- 뜨자마자 죽는 파드는 복제해서 명령만 바꾼다: `kubectl debug bad-command -it --copy-to=bad-command-debug --container=api -- sh`. 라벨은 복사되지 않아 서비스의 손님을 받지 않는다. 다 보면 직접 지운다. 이미지를 바꿔 복제하려면 `--set-image=api=farm-api:2.0`.
- 노드: `kubectl debug node/saessak-worker -it --image=busybox:1.37 -- chroot /host sh`. 노드의 파일이 `/host`에 붙고 호스트의 네트워크와 프로세스를 본다. 실습에서는 `systemctl is-active kubelet`과 `crictl ps`까지 됐다. 공식 문서는 기본 프로필로는 `chroot`가 안 된다고 적는다(10절). 안 되면 `--profile=sysadmin`.
- 기본 프로필은 1.36부터 `general`이다(그 전은 `legacy`. 1.39에서 없앨 예정).
- **`restricted`를 건 네임스페이스에서는 기본 프로필이 거절된다**(`must not include "SYS_PTRACE"`). `--profile=restricted`에 더해 사용자를 정해 줘야 한다. `{"securityContext":{"runAsUser":10001}}`을 파일로 적어 `--custom=파일`로 주니 됐다. 앱과 같은 uid면 `/proc/1/root`도 읽힌다. root로 도는 busybox에 `--profile=restricted`만 주면 `container has runAsNonRoot and image will run as root`로 뜨지 않는다. 노드 디버그는 이런 네임스페이스에서 못 한다.
- 권한은 `pods/ephemeralcontainers`가 따로다. 내장 `edit`, `admin` 롤에는 없다: https://kubernetes.io/docs/tasks/debug/debug-application/debug-running-pod/#ephemeral-container-permissions

### 6.10 앱의 마지막 말 남기기 (실습)
컨테이너에 `terminationMessagePolicy: FallbackToLogsOnError`를 적으면 죽을 때의 마지막 로그가 `kubectl describe pod`의 Message에 남는다. `KeyError: 'DB_HOST'`까지 그대로 보였다. 2048바이트나 80줄까지. 한 줄로 얻는 것이 커서 권할 만하다. 근거: https://kubernetes.io/docs/tasks/debug/debug-application/determine-reason-pod-failure/

## 7. 62장 종합
### 7.1 옛 47장에서 틀리거나 낡은 것
| 줄 | 옛 글 | 맞는 내용 |
|---|---|---|
| 47:332~347, 365~366 | `rewrite-target: /`에 `/api` 앞자리 맞추기. `/api/todos`가 `/todos`로 간다 | 뒤가 잘려 모두 `/`로 간다. `path: /api(/\|$)(.*)`, `ImplementationSpecific`, `/$2`여야 한다: https://kubernetes.github.io/ingress-nginx/examples/rewrite/ . 새 글은 nginx의 `proxy_pass http://farm-api/;`(끝에 빗금)로 한다 |
| 47:324, 335 | ingress-nginx가 있다고 본다 | 은퇴했다. 게이트웨이 API로 |
| 47:365 | `https://`로 들어온다 | TLS 설정이 없다 |
| 47:205와 380~400 | `replicas: 2`와 HPA를 함께 | 1절의 3 |
| 47:42 | `node:20-alpine` | Node 20은 2026-04-30에 지원이 끝났다. 새 이야기는 파이썬 앱이라 필요 없다 |
| 47:148~169 | `postgres:16-alpine`에 `/var/lib/postgresql/data` | 18에서는 경로가 다르다. 1절의 1 |
| 47:276 | API 서버가 컨피그맵을 읽는다고 가정한 RBAC | farm-api는 API를 부르지 않는다. `automountServiceAccountToken: false`가 맞다 |
| 47:439 | `get all`로 전체를 한눈에 | 컨피그맵, 시크릿, PVC, PDB, 네트워크 폴리시, 인그레스는 안 나온다(실습) |

빠졌던 것: 보안 문맥, 네트워크 폴리시, PDB, 고르게 펴기, 크론잡, 노드 비우기, 백업.

### 7.2 컴포즈에서 옮기기
| 9장의 컴포즈 | 쿠버네티스 |
|---|---|
| `services.farm-api` | 디플로이먼트와 서비스 |
| `ports` | 게이트웨이와 HTTPRoute(배울 때는 `kubectl port-forward`) |
| `environment` | 컨피그맵과 시크릿 |
| `volumes` | 스테이트풀셋의 `volumeClaimTemplates` |
| `healthcheck` | 프로브 |
| `depends_on` | **해당하는 것이 없다.** 앱이 DB를 기다리거나 다시 이어야 한다. farm-api는 요청이 올 때 잇는다 |
| `restart: always` | 기본 동작 |
| `networks` | 네트워크 폴리시 |

### 7.3 매니페스트 (이 모양 그대로 돌려 확인했다)
풀어 쓴 온전한 한 벌(파일 일곱, 약 460줄)은 `{임시 폴더}/lab/work/r-f/capstone/`에 있고 그대로 돌아간다. 여기에는 까다로운 둘만 싣는다. 나머지는 이렇다.
- 컨피그맵 `farm-config`(`GREETING`), 시크릿 `farm-db`(`password`), 서비스 `farm-db`(`clusterIP: None`, 5432), `farm-api`와 `farm-web`(80 → `http`).
- `farm-api`: `replicas`를 적지 않는다. `envFrom` farm-config, `env`에 `DB_HOST: farm-db`와 시크릿에서 온 `DB_PASSWORD`(사용자와 DB 이름은 앱의 기본값이 `farm`이다). readiness `/readyz` 3초마다, `preStop: {sleep: {seconds: 5}}`, 한도 128Mi, `readOnlyRootFilesystem: true`, 노드마다 고르게 펴기(`ScheduleAnyway`). HPA는 2~3, CPU 60%. PDB는 `minAvailable: 1`.

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata: {name: farm-db}
spec:
  serviceName: farm-db
  replicas: 1
  selector: {matchLabels: {app: farm-db}}
  template:
    metadata: {labels: {app: farm-db}}
    spec:
      automountServiceAccountToken: false
      securityContext: {runAsNonRoot: true, runAsUser: 999, runAsGroup: 999, fsGroup: 999, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: postgres
          image: postgres:18
          ports: [{name: postgres, containerPort: 5432}]
          env:
            - {name: POSTGRES_USER, value: farm}      # DB 이름도 farm이 된다
            - {name: POSTGRES_PASSWORD, valueFrom: {secretKeyRef: {name: farm-db, key: password}}}
          readinessProbe: {exec: {command: [pg_isready, -h, 127.0.0.1, -U, farm]}, periodSeconds: 5}
          resources: {requests: {cpu: 100m, memory: 256Mi}, limits: {memory: 256Mi}}
          securityContext: {allowPrivilegeEscalation: false, capabilities: {drop: [ALL]}}
          volumeMounts: [{name: data, mountPath: /var/lib/postgresql}]   # …/data가 아니다
  volumeClaimTemplates:
    - metadata: {name: data}
      spec: {accessModes: [ReadWriteOnce], resources: {requests: {storage: 1Gi}}}
---
apiVersion: apps/v1
kind: Deployment
metadata: {name: farm-web}
spec:
  replicas: 2
  selector: {matchLabels: {app: farm-web}}
  template:
    metadata: {labels: {app: farm-web}}
    spec:
      automountServiceAccountToken: false
      securityContext: {runAsNonRoot: true, runAsUser: 101, seccompProfile: {type: RuntimeDefault}}
      containers:
        - name: nginx
          image: nginx:1.29-alpine
          ports: [{name: http, containerPort: 80}]
          readinessProbe: {httpGet: {path: /, port: http}, periodSeconds: 3}
          lifecycle: {preStop: {sleep: {seconds: 5}}}
          resources: {requests: {cpu: 20m, memory: 32Mi}, limits: {memory: 64Mi}}
          securityContext: {allowPrivilegeEscalation: false, readOnlyRootFilesystem: true, capabilities: {drop: [ALL]}}
          volumeMounts:
            - {name: conf, mountPath: /etc/nginx/conf.d}
            - {name: html, mountPath: /usr/share/nginx/html}
            - {name: cache, mountPath: /var/cache/nginx}   # 읽기 전용 파일 시스템에서 nginx가 쓰는 두 곳
            - {name: run, mountPath: /run}
      volumes:
        - {name: conf, configMap: {name: farm-web, items: [{key: default.conf, path: default.conf}]}}
        - {name: html, configMap: {name: farm-web, items: [{key: index.html, path: index.html}]}}
        - {name: cache, emptyDir: {}}
        - {name: run, emptyDir: {}}
```

네트워크 폴리시 여섯(모두 실습으로 확인. 포트는 번호 대신 이름 `http`, `postgres`로 적어도 됐다):

| 이름 | 고르는 파드 | 들어오는 쪽 | 나가는 쪽 |
|---|---|---|---|
| `default-deny` | 모두 | 막음 | 막음 |
| `allow-dns` | 모두 | | kube-system의 `k8s-app: kube-dns`, 53(UDP, TCP) |
| `farm-web` | `app: farm-web` | 누구나 `http` | farm-api `http` |
| `farm-api` | `app: farm-api` | farm-web, field-stats | farm-db `postgres` |
| `farm-db` | `app: farm-db` | farm-api | (막힌 채) |
| `field-stats` | `app: field-stats` | | farm-api `http` |

- `farm-web`의 컨피그맵: `default.conf`는 `listen 80;`, `location / { root /usr/share/nginx/html; }`, `location /api/ { proxy_pass http://farm-api/; }`. nginx는 뜰 때 이름을 풀어 보므로 `farm-api` 서비스가 먼저 있어야 한다. 없으면 `host not found in upstream "farm-api"`로 죽는다(실습).
- root가 아닌 nginx가 80 포트를 여는 것은 containerd 2의 기본 설정(`enable_unprivileged_ports = true`) 덕분이다. 파드 안의 `/proc/sys/net/ipv4/ip_unprivileged_port_start`가 0이었다. 권한(capabilities)을 모두 떼도 된다.
- `command: [nginx, -g, "daemon off; pid /tmp/nginx.pid;"]`처럼 `pid`를 또 적으면 `"pid" directive is duplicate`로 죽는다. 명령은 그대로 두고 `/run`과 `/var/cache/nginx`에 `emptyDir`를 붙인다.
- 배치 `field-stats`: `schedule: "0 3 * * *"`, `timeZone: Asia/Seoul`, `concurrencyPolicy: Forbid`, `startingDeadlineSeconds: 3600`. farm-api 이미지로 `http://farm-api/worklogs`를 읽어 찍는 파이썬 다섯 줄이면 된다. 파드 라벨 `app: field-stats`가 있어야 폴리시가 길을 연다.
- 네임스페이스에 `pod-security.kubernetes.io/enforce: restricted`를 걸어도 위의 것이 모두 들어간다(postgres도).
- 게이트웨이: 조사할 때 클러스터에 게이트웨이 API가 없어 HTTPRoute는 돌리지 못했다. 37장의 방법으로 깔고 `parentRefs`, `hostnames: [farm.saessak.example]`, `backendRefs: farm-web:80` 하나를 더한다. 컨트롤러가 다른 네임스페이스에 있으므로 `farm-web`의 폴리시는 어디서 와도 받게 열어 뒀다. `api.saessak.example`을 farm-api로 바로 보내려면 farm-api의 폴리시에도 게이트웨이의 네임스페이스를 더해야 한다.

### 7.4 올리고 확인하기 (실습)
파일 이름 앞의 번호 순서로 `kubectl apply -f farm/`. 11초 안팎에 모두 떴다(이미지가 노드에 있을 때). `kubectl port-forward svc/farm-web 8080:80` 뒤에:

```text
$ curl http://127.0.0.1:8080/api/
{"message": "새싹농장에 오신 것을 환영합니다", "version": "1.0", "pod": "farm-api-f65ddd7fb-wqk94"}
$ curl -G http://127.0.0.1:8080/api/worklogs --data-urlencode "add=앞들 논에 물을 댔다"
[{"id": 1, "body": "앞들 논에 물을 댔다"}]
$ kubectl create job --from=cronjob/field-stats stats-now
$ kubectl logs job/stats-now
최근 작업 2 건: ['언덕 밭 콩을 솎았다', '앞들 논에 물을 댔다']
```

`kubectl top pod`: farm-api 23Mi, farm-db 35~62Mi, farm-web 5~7Mi. 한글을 주소에 넣으려면 `--data-urlencode`가 필요하다.

### 7.5 일부러 고장 내기 (실습)
| 한 일 | 결과 |
|---|---|
| farm-api 파드 하나 지우기 | 2초 만에 새 파드가 `1/1` |
| farm-db-0 지우기 | 같은 이름으로 다시 뜨고 작업 기록이 그대로 |
| 1.0에서 2.0으로 바꾸며 24초 동안 379번 부르기 | 379번 모두 200(1.0이 116번, 2.0이 263번) |
| 없는 판 2.1로 바꾸고 203번 부르기 | 새 파드만 `ErrImagePull`, 옛 파드 셋이 받아 203번 모두 200. `kubectl rollout undo`로 끝 |
| `/burn`으로 부하 | 30초쯤 뒤 HPA `316%/60%`, 40초쯤 뒤 2 → 3. 막 만든 HPA는 처음 1~2분 동안 `cpu: <unknown>`이다 |
| DB를 0으로 | `/api/`는 200, `/api/worklogs`는 502. **farm-api는 계속 READY다**(readiness가 DB를 보지 않으므로. 공유 결정 3) |
| farm-db 시크릿의 비밀번호만 바꾸고 API를 다시 띄우기 | 502. 로그 `password authentication failed for user "farm"`. `POSTGRES_PASSWORD`는 빈 디스크로 처음 뜰 때만 쓰인다. DB 안에서도 바꿔야 한다 |
| farm-web에서 farm-db로 바로 | 막힘(시간 초과). 정책이 듣는다 |
| 노드 비우기 | farm-api는 다른 노드로 옮겨 갔다. **farm-db-0은 `Pending`**: `1 node(s) didn't match PersistentVolume's node affinity`. kind의 디스크(local-path)는 노드에 묶인다. `uncordon`하면 돌아온다. 비운 뒤 farm-api 셋이 한 노드에 몰렸고 저절로 펴지지 않았다 |

노드 비우기는 `kubectl drain saessak-worker2 --ignore-daemonsets --delete-emptydir-data`. 함께 쓰는 클러스터에서 연습할 때는 `--pod-selector='app in (farm-api,farm-db,farm-web)'`를 붙이면 내 파드만 나간다. `rollout undo`는 1.36부터 `apply`로 만든 것에 경고를 붙인다(`Rolling back will not update the kubectl.kubernetes.io/last-applied-configuration annotation …`). 파일도 되돌려 적으라는 뜻이다.

### 7.6 남은 일
TLS(37), 비밀값을 Git에 두지 않기(47), DB를 관리형이나 오퍼레이터로(42)와 백업(42), 배포를 GitOps로(55), 지표와 알림(56), 이미지 다이제스트와 서명(47), 할당량(25), 로그 모으기(관측성), 앱의 준비 상태를 더 똑똑하게(19).

## 8. 명령어 부록
### 8.1 옛 두 부록을 1.37에서 모두 돌린 결과
"드릴"은 appendix-imperative-drills.md, "치트"는 appendix-kubectl-cheatsheet.md의 줄 번호다.

| 자리 | 옛 명령이나 설명 | 결과 |
|---|---|---|
| 드릴 217 | 컨테이너 이름이 틀리면 아무 일도 일어나지 않는다 | **틀렸다.** `error: unable to find container named "wrongname"`, 종료 코드 1 |
| 치트 71 | `kubectl set image deploy/web web=nginx:1.27` | 실패. `create deployment web --image=nginx`가 만든 컨테이너 이름은 `web`이 아니라 `nginx`다(이미지 이름에서 온다) |
| 드릴 248~254, 치트 155~156 | `status.phase!=Running`으로 고장 난 파드를 추린다 | `CrashLoopBackOff`와 READY `0/1`은 빠지고, 잘 끝난 잡의 파드가 섞인다. 대신 아래 한 줄을 쓴다 |
| 드릴 74, 111 | `expose deployment web --port=80 --target-port=8080` | nginx는 80에서 듣는다. 만들어지지만 접속이 거절된다 |
| 치트 162 | `kubectl get endpoints` | 폐기 경고 |
| 치트 153 | `kubectl get all`이 모든 리소스 | 7.1절의 마지막 줄 |
| 드릴 233 | `cordon` 다음 `drain` | `drain` 하나면 된다 |
| 드릴 135~136 | zsh도 `complete -F __start_kubectl k` | bash 전용이다. zsh는 `source <(kubectl completion zsh)`면 별칭도 된다 |
| 드릴 108, 210 | `nginx:1.27` | 낡은 판. 예제는 `farm-api:2.0`으로 바꾼다 |

나머지는 모두 됐다. 터미널이 필요한 것(`edit`, `-it`, `-w`)과 문맥을 바꾸는 것은 돌리지 않았다. 고장 난 파드만 추리는 한 줄(실습):

```bash
kubectl get pods -A | awk 'NR==1 || ($4!="Completed" && (split($3,r,"/") && r[1]!=r[2]))'
```

### 8.2 경고나 오류로 바뀐 것
| 명령 | 지금 |
|---|---|
| `kubectl exec 파드 명령` | 1.35부터 오류. `Use exec [POD] -- [COMMAND] instead` |
| `kubectl autoscale --cpu-percent=60` | 폐기 경고. `--cpu=60%` |
| `kubectl run --generator`, `kubectl version --short` | 없는 옵션 |
| `kubectl get componentstatuses` | 폐기 경고(1.19부터). `kubectl get --raw '/readyz?verbose'` |
| `create`로 만든 것을 `apply` | `missing the kubectl.kubernetes.io/last-applied-configuration annotation` 경고. 한 번 뒤로는 안 나온다 |
| `kubectl run --rm -it` | 입력이 로그에 남으니 비밀값을 치지 말라는 안내가 나온다 |

### 8.3 새로 넣을 것 (실습으로 확인)
`kubectl events --for`, `kubectl logs deploy/… --all-pods --prefix`, `--since=10m`, `kubectl wait --for=condition=Available deploy/…`, `--for=jsonpath='{.status.readyReplicas}'=2`, `kubectl debug`, `kubectl auth whoami`, `kubectl create token`, `kubectl diff`(다르면 종료 코드 1), `kubectl set env`, `kubectl set resources`, `kubectl get pod -L app`, `kubectl delete -i`(지울 것을 보여 주고 묻는다), `-o kyaml`(1.37에서 정식).

`~/.kube/kuberc`: 별칭과 기본 옵션을 적는 파일. 1.37의 kubectl은 `kubectl.config.k8s.io/v1beta1`만 읽고 `v1`은 1.38부터다(실습에서 `v1`은 `no valid preferences found`). 지울 때 늘 묻게 하는 설정이 15장의 "실수를 막는 습관"에 알맞다. 별칭은 명령의 맨 앞에 와야 한다(`kubectl pods -n farm`). 모양은 `kind: Preference`에 `defaults: [{command: delete, options: [{name: interactive, default: "true"}]}]`. 자세한 것은 facts-cluster.md의 15-4. 근거: https://kubernetes.io/docs/reference/kubectl/kuberc/

### 8.4 다시 묶는 안 (자주 쓰는 순서)
1. **지금 어떤가**: `get pods`(`-o wide`, `-w`, `-A`), `get deploy,svc`, `describe`, `events`, `top`
2. **왜 안 되나**: `logs`(`--previous`, `-f`, `--all-pods`), `describe pod`, `exec`, `debug`, `port-forward`, 고장 난 파드 추리기
3. **바꾸기**: `diff`, `apply -f`, `apply -k`, `rollout status`, `rollout undo`, `rollout restart`, `set image`, `scale`
4. **어디에 하고 있나**: `config get-contexts`, `use-context`, `set-context --current --namespace`, `auth whoami`, `auth can-i`
5. **파일 뼈대 만들기**: `create deployment … --dry-run=client -o yaml`, `create job --from=cronjob/…`, `create configmap`, `create secret`, `expose`, `explain`
6. **골라 보기**: `-l`, `--field-selector`, `--sort-by`, `-o jsonpath`, `-o custom-columns`, `-L`
7. **노드 돌보기**: `cordon`, `drain`, `uncordon`, `debug node/…`
8. **지우기와 편의**: `delete -f`, `-l`, `--force --grace-period=0`이 위험한 까닭. 자동 완성, `alias k=kubectl`, kuberc

절마다 표 하나, 표의 첫 칸은 "하고 싶은 일"로 쓴다. 옛 드릴의 문제 열둘은 본문의 확인 문제와 겹치므로 여섯 안팎만 남긴다. 예제의 이름은 `web`과 `nginx`가 아니라 `farm-api`로 바꾸면 본문과 이어진다.

### 8.5 용어집, 참고 자료, README
- 용어집(옛 표의 말 56개)에서 고칠 것: Endpoints(폐기, 엔드포인트슬라이스로), Ingress Controller의 예(ingress-nginx 은퇴), ReplicationController(빼도 된다). 빠진 말: 게이트웨이 API, 엔드포인트슬라이스, 파드 보안 표준, 임시 컨테이너, 서버 쪽 적용, 차트와 릴리스, Kustomize, GitOps, 이벤트.
- 옛 40~44장, 47장, 부록의 바깥 링크 77개를 모두 열어 봤다. 끊긴 것은 없다(`docs.cilium.io`와 `readthedocs.io`는 자동 요청을 거절해 미확인). 옮겨 간 것 둘: `reference/kubectl/cheatsheet/` → `reference/kubectl/quick-reference/`, `tasks/run-application/horizontal-pod-autoscale/` → `concepts/workloads/autoscaling/horizontal-pod-autoscale/`. 더할 것: Gateway API, Helm 4 개요, OpenGitOps, Flux, kind, kubectl 빠른 참고.
- README의 "완전 정복", "빠짐없이" 같은 말은 새 글의 목적과 맞지 않는다.

## 9. 흔히 잘못 알려진 것
| 널리 퍼진 말 | 맞는 말 |
|---|---|
| `helm upgrade`가 성공이면 배포가 된 것이다 | 옵션이 없으면 API 서버가 받아 준 것까지만 본다 |
| `helm rollback`은 모든 것을 되돌린다 | 매니페스트만 되돌린다. DB, PVC, CRD는 아니다 |
| `helm uninstall`은 깨끗이 지운다 | 스테이트풀셋의 PVC, CRD, 훅의 잡이 남는다 |
| `kubectl apply`는 다 되거나 다 안 되거나다 | 하나씩 넣는다. 중간에 실패하면 앞의 것은 이미 바뀌었다 |
| `CrashLoopBackOff`는 고장의 이름이다 | 다시 띄우기 전에 기다리는 중이라는 말이다. 까닭은 앞서 죽은 컨테이너에 있다 |
| 137이면 메모리 부족이다 | SIGKILL이다. 종료 유예를 넘겨도 137이다 |
| 명령을 못 찾으면 127이다 | 셸이 못 찾으면 127, 컨테이너의 첫 실행 파일이 없으면 128 |
| 메모리 초과는 이벤트에 나온다 | 파드의 이벤트에는 없다. `Last State`를 본다 |
| `kubectl logs`는 파드가 쓴 로그 전부다 | 마지막 파일 하나, 최대 10Mi쯤이다 |
| `kubectl top`은 `free`와 같아야 한다 | 재는 범위도 셈도 다르다(5.3절) |
| metrics-server가 있으면 감시가 된다 | 지금 값만 있다. 지난 값과 알림은 없다 |
| 포트포워드가 되면 서비스도 된다 | 포트포워드는 서비스를 거치지 않는다 |
| GitOps는 Git에 올리면 배포되는 CI다 | 클러스터 안에서 가져와 계속 맞추는 것이다. CI가 밀어 넣는 것은 아니다 |
| Argo CD는 켜기만 하면 손으로 고친 것을 되돌린다 | `selfHeal`과 `prune`은 기본이 꺼짐이다 |
| 시크릿을 바꾸면 DB 비밀번호가 바뀐다 | 앱이 쓰는 값만 바뀐다 |
| `kubectl get all`은 전부다 | 파드, 서비스, 워크로드, HPA뿐이다 |

## 10. 미확인과 불일치
- **불일치**: 공식 문서는 `kubectl debug`의 기본 프로필을 `legacy`라고 적지만 1.37의 도움말과 동작은 `general`이다. 1.36 변경 기록과도 맞는 쪽은 `general`이다.
- **불일치**: 공식 문서는 노드 디버그에서 `chroot /host`가 실패한다고 적지만 실습(containerd 2.3.4)에서는 됐다. 기본 권한에 `SYS_CHROOT`가 있는 런타임이어서로 보인다. 다른 런타임은 미확인.
- **불일치**: 공식 문서의 지표 API 예는 `metrics.k8s.io/v1`, metrics-server 0.9.2는 `v1beta1`만. `kubectl top`은 둘 다 안다.
- **불일치**: 헬름 3의 지원 날짜는 4.0 발표 글과 2026-06-02 글이 다르다. 뒤의 것이 맞다. metrics-server의 FAQ는 간격의 기본을 60초로 적지만 배포 매니페스트는 15초를 준다.
- **미확인**: Argo CD가 실제로 쓰는 메모리(깔지 않았다). 큰 구성은 저장소와 앱의 수에 따라 크게 는다.
- **미확인**: HTTPRoute를 더한 종합 장의 한 벌. 노드가 `NotReady`가 되는 모습(노드를 끄지 않았다). 헬름 4와 Kubernetes 1.38의 짝(지원표에 아직 없다).

## 11. 목차에 대한 의견
1. **57장을 56장 바로 뒤에 둔 것은 좋다.** 다만 6.3의 표가 앞 장들의 고장을 모으므로 그림 하나(6.2)와 표 셋(상태, 종료 코드, 접속)으로 줄여야 500줄을 넘지 않는다. 문장 표(6.5)는 접어 둔다.
2. **56장 4절(처음 켤 알림)** 은 지표를 모으는 도구 없이는 켤 수 없다. "무엇을 지켜볼까"까지만 쓰고 켜는 법은 관측성 37장으로 넘긴다.
3. **55장 3절 앞에 4.5의 작은 반복문을 두면** 깔지 않는 장에도 직접 해 볼 것이 생긴다. Argo CD의 모습은 그다음에 공식 예로 보인다.
4. **53장이 가장 길어진다.** 2.6과 2.7의 표 둘이 핵심이고, 의존성(서브차트)은 한 문단이면 된다. 헬름 3에서 넘어오는 이야기는 짧은 상자 하나로.
5. **62장**의 매니페스트는 약 460줄이라 본문에 다 실을 수 없다. 받을 파일로 두고 본문에는 앞 장과 달라진 줄만 보인다. 노드 비우기에서 DB가 `Pending`이 되는 것을 숨기지 말고 42장의 결론(운영 DB는 이렇게 두지 않는다)으로 잇는다.
6. 53장과 54장의 순서는 그대로가 낫다. 해시 이름(54장)이 53장에서 겪은 "설정만 바꾸면 안 바뀐다"의 답이 된다.
