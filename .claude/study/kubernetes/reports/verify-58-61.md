# 58~61장 검증 보고

2026-12-28. 53~57장은 다른 담당이 맡았고 읽기만 했다. 고친 곳은 19곳이다(59장의 상태 이야기는 본문 두 곳, 면접 답, 핵심 정리를 한 곳으로 셌다). 그림 열두 벌은 라이트와 다크를 모두 열어 보았고 고칠 것이 없었다. 바깥 링크는 모두 200으로 열리고, 새로 건 앵커 둘도 있다. 린트는 ERROR 0, WARN 0이다.

## 고친 것과 근거

### 58장

- 2절: "`properties`와 같은 줄에 맞아야"를 들여쓰기가 같아야 한다는 말로 고쳤다.
- 4절 "옛 판 거두기": v2에 `status`를 적으라는 말이 없었다. 돌려 보니 정말로 `front`의 `Done`이 사라졌다. v1 덩이를 통째로 베껴 이름만 바꾸게 하고, 빠뜨리면 사라진다는 것을 한 문단으로 적었다. 이 순서로 5절까지 다시 돌려 출력 두 곳을 바꾸고, "v2에 컬럼을 적지 않아서다"를 뺐다.
- 4절: 저장 판 옮기기에 걸린 시간을 "20초에서 82초"에서 "짧으면 3초, 길면 82초"로. 이번에 3초와 43초가 나왔다.

### 59장

- 2절과 3절(독자가 크게 막힌 곳, **사실이 틀림**): "매번 적으면 끝없이 돈다"는 값이 같을 때는 맞지 않는다. Go 코드는 그대로 두고 글을 고쳤다. 끝없이 도는 것은 적을 때마다 값이 달라질 때다. 면접 Q3과 핵심 정리도 맞췄다.
  - 실험(1.37.0): 같은 상태를 PATCH 세 번, PUT `/status` 세 번 보냈더니 `resourceVersion`이 그대로이고 지켜보기에도 소식이 없었다. 값을 바꾸자 하나가 왔다. PUT은 Go의 `Status().Update`가 보내는 요청과 같은 것이다.
  - 실험: 견주는 줄을 뺀 `reconcile.py`는 상태가 바뀔 때마다 한 번 더 불리고 멈췄다. 지금 시각을 적을 칸을 스키마에 더해 매번 적게 하자 5초 사이에 207번 불렸다.
  - 근거: https://github.com/kubernetes/kubernetes/blob/v1.37.0/staging/src/k8s.io/apiserver/pkg/storage/etcd3/store.go#L562 (저장할 내용이 같으면 쓰지 않고 돌아온다), https://github.com/kubernetes/community/blob/master/contributors/devel/sig-architecture/api-conventions.md#considerations-for-put-operations (`should not change the resource`). kubernetes.io의 문서에서는 이 말을 찾지 못했다.
  - 옛 판: 같은 비교가 1.8, 1.18, 1.23, 1.24, 1.26의 소스에도 있다. 다만 서버 쪽 적용으로 커스텀 리소스에 같은 값을 적을 때 `resourceVersion`이 헛되이 오르는 버그가 있었고 1.31에서 고쳤다(1.31 CHANGELOG, PR 125263과 125317). 이 장은 서버 쪽 적용을 쓰지 않아 본문에는 적지 않았다. 옛 판에서 직접 돌려 보지는 않았다.
- 문제 3: finalizer를 다는 코드를 넣어 돌렸다. 오퍼레이터를 끈 채 지우면 `--force`를 붙여도 남아 있고, 다시 띄우자 1초쯤 뒤에 사라졌다. 답은 그대로 맞다.
- 5절: metrics-server가 "다시 잰다"를 "kubelet에게 다시 묻는다"로(56장 1절과 맞춤).
- 4절: OperatorHub의 등급을 만든 쪽이 적는다는 것을 짐작에서 사실로 바꿨다. https://k8s-operatorhub.github.io/community-operators/packaging-required-fields/ (`capabilities`가 제출하는 쪽이 채우는 칸이다)

### 60장

- 1절: 프록시의 굵은 정의를 빼고 36장에서 본 것으로 되살렸다. "한 글자도 고치지 않았는데"를 "시간을 재는 코드는 넣지 않았고 주소만 바꿨다"로 고쳤다.
- 2절: 37장 끝에서 CRD를 지웠으므로 36장의 `standard-install.yaml`을 다시 깐다고 적었다. 라우트를 읽는 것이 Istio라 Traefik은 없어도 된다. `retry` 칸은 게이트웨이 API 1.6.1의 표준 채널에는 없고 1.7.1에는 있다. https://istio.io/latest/docs/tasks/traffic-management/ingress/gateway-api/#setup
- 3절: 두 라벨이 함께 있을 때와 옮기는 순서. 독자 보고가 제안한 순서(앞의 라벨부터 떼기)는 공식 순서와 달라 그대로 쓰지 않았다. 새 라벨을 달고, 옛 라벨을 떼고, 파드는 맨 나중에 다시 띄운다. https://istio.io/latest/docs/ambient/migrate/enable-ambient-mode/
- 4절: farm-web의 서비스 어카운트를 만들어 붙이는 단계를 넣었다. 출력은 `e58-x`에서 얻었다. 44장의 `automountServiceAccountToken: false`를 두어도 되는 까닭(프록시의 토큰은 Istio가 따로 끼운다)도 적었다. Istio 1.32의 `injection-template.yaml`에 있는 `istio-token` 볼륨이 근거다.
- 4절: `STRICT`로 잠가도 kubelet의 프로브는 막히지 않는다(독자의 남는 질문 5). https://istio.io/latest/docs/ops/configuration/mesh/app-health-check/
- 5절: 지원 기간을 예로 풀었다. 1.30은 2026-05-14에 나와 12-17에 끝났다. https://istio.io/latest/docs/releases/supported-releases/

### 61장

- 1절 `keep-fences`(**매니페스트가 앞 장과 어긋남**): 조건에 `request.userInfo.username == 'farm-admin'`을 더하고 글을 맞췄다. `e58`에만 건 바인딩으로 확인했다.

| 요청한 쪽 | 옛 조건 | 새 조건 |
|---|---|---|
| `--as=farm-admin` | 거절 | 통과 |
| 통계 팀원 | (다시 재지 않음. 집필 때 거절) | 거절 |
| `farm-admin`이라는 이름의 서비스 어카운트 | 재지 않음 | 거절 |

  새 조건이 걸린 채로 네임스페이스도 지워졌다. `farm-admin`에는 `cluster-admin` 대신 `e58`의 `admin`만 묶어 시험했다.
- 1절: Argo CD로 울타리를 넣는다면 `system:serviceaccounts:argocd`도 더하라고 적었다. 돌려 본 것은 아니고 서비스 어카운트의 그룹 이름 규칙에서 나온 것이다.
- 1절: LimitRange를 `stats-team.yaml`에 넣고 출력에 한 줄을 더했다.
- 3절: 시험용이 `farm-test` 방에서 새 시험 클러스터로 옮겨 가고, 51장의 시연용과는 다른 것이라고 적었다(verify-48-52의 부탁).
- 4절 접속: "소라 자신이 관리자이기 때문이다"가 51장 5절(평소에는 `view`)과 어긋났다. 조심할 것은 `--as=farm-admin`을 붙인 명령이라고 고쳤다.
- 4절: 데이터베이스 링크를 `/study/database/55-replication`으로.

## 받아들이지 않은 것

- 59장의 Go 코드에 비교를 넣자는 안: 넣지 않아도 돌지 않으므로 까닭을 적는 쪽을 골랐다. 코드를 고치면 다시 컴파일해 확인해야 한다.
- 남는 질문 4(코드를 고치면 끝난 잡을 다시 만드는가): 분량 때문에 싣지 않았다. 이름이 `generation`에서만 나오므로, 코드만 보면 이미 있는 잡은 그대로다. 돌려 보지는 않았다.

## 다른 묶음에서 고칠 것

- 55장: Argo CD를 쓰는 클러스터에 61장의 정책을 걸면 Argo CD의 계정도 허락해야 한다. 61장에 적었으니 55장은 그대로 두어도 된다.
- 62장: 지금 글에는 farm-web의 계정 이야기가 없고 종합 매니페스트에도 `serviceAccountName`이 없다. 60장 끝에서 계정을 남겨 둔다고 했으니, 이어 가려면 `40-web.yaml`에 계정을 더한다. 없어도 앱은 돈다.
- 사실 파일 58장 (5): 저장 판 옮기기 82초는 여러 값 가운데 하나다(3초, 20초, 43초도 나왔다).

## 끝내 확인하지 못한 사실

- Istio는 깔지 않았다. 60장에 새로 적은 것도 공식 문서와 소스로만 확인했다.
- 59장의 Go 코드는 이번에 다시 컴파일하지 않았다. 같은 종류의 요청(PUT `/status`)으로만 확인했다.
- 58장의 변환 웹훅, 59장의 집계 서버가 죽었을 때는 집필 보고와 같이 돌려 보지 않았다.

## 치운 것

네임스페이스 `e58`, `e58-x`, CRD `fieldreports.saessak.example`, 정책과 바인딩 `e58-keep-fences`, 옮기기 오브젝트 `e58-to-v2`를 지웠다. 게이트웨이 API와 Traefik은 62장 담당의 것이라 건드리지 않았다(라우트는 `--dry-run=server`로만 넣어 보았다). 실습 파일은 `{임시 폴더}/lab/work/e58`과 `{임시 폴더}/e58src`에 남아 있다.
