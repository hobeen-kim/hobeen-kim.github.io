---
title: "종합: 새싹농장을 클러스터에 올리기"
description: "컴포즈로 시작한 앱을 네임스페이스부터 게이트웨이까지 한 벌로 갖춰 빈 클러스터에 올린다. 파드를 지우고, 없는 판을 올리고, 부하를 주고, 노드를 비우며 무엇이 버티고 무엇이 멈추는지 본다."
date: 2026-12-24
tags: [쿠버네티스, 종합, Kustomize, 게이트웨이 API, 장애 대응]
prev: /study/kubernetes/61-multi-tenancy
next: /study/kubernetes/appendix-kubectl
---

# 종합: 새싹농장을 클러스터에 올리기

## 면접 질문

::: details Q1. (기본) 컴포즈로 돌리던 앱을 쿠버네티스로 옮기면 무엇이 무엇으로 바뀌는가?
띄울 앱은 디플로이먼트가, 앱끼리 부르는 이름은 서비스가 맡는다. 데이터베이스와 볼륨은 스테이트풀셋과 PVC로, 밖으로 연 포트는 게이트웨이와 라우트로, 환경 변수와 비밀값은 컨피그맵과 시크릿으로 간다. 헬스체크는 프로브가 된다. 뜨는 순서를 정하던 `depends_on`은 짝이 없다. 쿠버네티스는 모두 한꺼번에 띄우므로, 앱이 데이터베이스가 늦게 떠도 견디고 끊기면 다시 이어야 한다.
:::

::: details Q2. (기본) 손님의 요청 하나가 앱에 닿기까지 무엇을 지나는가?
DNS가 이름을 로드밸런서의 주소로 풀고, 로드밸런서가 게이트웨이의 프록시로 넘긴다. 프록시는 거기서 TLS를 풀고, 호스트 이름과 경로를 라우트에 적힌 규칙과 견주어 갈 서비스를 고른다. 그 서비스의 준비된 파드 가운데 하나로 요청을 보낸다. 들어가는 길에 네트워크 폴리시가 있으면 허락된 곳에서 온 것만 통과한다. 앱이 다른 앱을 부를 때는 서비스의 이름을 쓰고, 노드의 규칙이 파드를 고른다.
:::

::: details Q3. (기본) 파일로 모두 적어 두면 클러스터를 잃어도 되살릴 수 있는가?
적어 둔 것은 되살아나고 담아 둔 것은 되살아나지 않는다. 매니페스트를 다시 넣으면 앱과 길과 규칙은 몇 분이면 돌아온다. 데이터베이스에 쌓인 기록과, Git에 평문으로 올리지 않은 비밀값은 돌아오지 않는다. 그래서 비밀값은 잠가서 두고 푸는 열쇠를 따로 보관하며, 데이터는 클러스터 밖으로 백업해 되살리는 연습까지 해 둔다.
:::

::: details Q4. (심화) 노드 하나를 비워도 손님이 모르게 하려면 무엇이 있어야 하는가?
복제본이 둘 이상이고 서로 다른 노드에 있어야 한다. PodDisruptionBudget으로 한 번에 하나씩만 빠지게 하고, readiness 프로브로 새 파드가 준비된 뒤에 다음 것이 빠지게 한다. 끝나는 파드는 preStop으로 몇 초 더 받아 주고 SIGTERM을 받으면 하던 요청을 마친다. 디스크를 쥔 파드는 이것으로 풀리지 않는다. 디스크가 노드에 묶여 있으면 옮겨 갈 수 없으므로, 노드 밖의 디스크를 쓰거나 다른 노드에 복제본을 둔 데이터베이스여야 한다.
:::

::: details Q5. (심화) 이 구성을 운영에 올리기 전에 무엇부터 더하겠는가?
되돌릴 수 없는 것부터 챙긴다. 데이터베이스를 관리형으로 옮기고 백업에서 되살려 본다. 그다음은 고장을 먼저 아는 일이다. 손님이 겪는 오류율과 응답 시간에 알림을 건다. 하나뿐인 부품도 찾는다. 앱은 둘씩 띄우고 문을 맡은 프록시는 하나만 두는 일이 흔하다. 배포는 GitOps로 옮겨 누가 무엇을 바꿨는지 남긴다. 서비스 메시처럼 있으면 좋은 것은 곤란한 일이 생긴 뒤에 들인다.
:::

::: info 학습 목표
- 컴포즈 파일을 보고 클러스터에 필요한 오브젝트를 골라 짝지을 수 있다.
- 한 벌의 매니페스트를 어떤 차례로 넣어야 하는지, 무엇은 차례가 없어도 되는지 구분할 수 있다.
- 파드, 이미지, 부하, 노드의 고장을 일부러 내고 손님이 겪는 것을 잴 수 있다.
- 버티지 못하는 자리를 찾아 고칠 방법을 고를 수 있다.
- 이 구성을 고른 까닭과 한계를 자기 말로 설명할 수 있다.
:::

::: tip 시작하기 전에
[12장](/study/kubernetes/12-first-deploy)의 클러스터에 이미지 `farm-api:1.0`, `farm-api:2.0`, `farm-web:1.0`이 들어 있고 [25장](/study/kubernetes/25-requests-limits)의 metrics-server가 떠 있으면 된다. 명령은 [36장](/study/kubernetes/36-ingress)의 `traefik.yaml`, `farm.crt`, `farm.key`가 있는 폴더에서 친다. 운영용 덧씌우기는 올려 볼 클러스터가 없어 펼쳐 보고 API 서버에 시험 삼아 물어보기까지만 했다.
:::

61장에서 운영과 시험으로 클러스터를 나누기로 했다. 소라는 이참에 운영 클러스터도 새로 세워 옮기기로 했고, 그러려면 아무것도 없는 클러스터에 새싹농장의 앱을 처음부터 올려야 한다. 그런데 파일을 모으던 소라의 손이 멈췄다. 매니페스트는 장마다 하나씩 늘었고, 시험해 보고 치운 것도 많다. 게이트웨이는 37장 끝에서, 네트워크 폴리시는 38장 끝에서 지웠다. 45장에서 네임스페이스에 건 라벨도 뗐다. 하나씩은 모두 켜 보았지만 한꺼번에 켠 적은 한 번도 없다.

운영에 올리는 날 처음 켜 볼 수는 없다. 그래서 노트북의 클러스터를 비우고 아무것도 없는 데서 끝까지 올려 보기로 했다. 다 올린 다음에는 하나씩 고장을 낸다. 버티라고 넣어 둔 것들이 정말 버티는지는 부러뜨려 보아야 안다.

## 1. 무엇을 지켜야 하나

소라는 파일을 고치기 전에 이 앱이 지켜야 할 것을 다섯 줄로 적었다. 11장의 새벽부터 겪은 일을 뒤집어 놓은 것이다.

1. 서버 한 대가 멈춰도 손님은 화면을 본다.
2. 새 판을 올리는 동안 끊기지 않고, 잘못 올린 판은 손님에게 닿지 않는다.
3. 모종 철 아침에는 저절로 늘어난다.
4. 밖에서는 정해 둔 두 이름으로만 들어오고, 데이터베이스에는 farm-api만 닿는다.
5. 클러스터를 통째로 잃어도 파일만으로 다시 세운다.

출발점은 [9장](/study/kubernetes/09-compose)의 `compose.yaml`이다. 거기에 적었던 칸이 클러스터에서 무엇이 되었는지 짝을 지으면 뼈대가 나온다.

| compose.yaml | 클러스터에서 | 맡은 장 |
|---|---|---|
| `farm-api`, `farm-web` | 디플로이먼트와 서비스 | 20, 32 |
| `farm-db`와 `volumes` | 스테이트풀셋과 PVC | 23, 40 |
| `ports` | 게이트웨이와 라우트 | 37 |
| `environment` | 컨피그맵 | 21 |
| `.env`와 `secrets` | 시크릿 | 21, 47 |
| `healthcheck` | readiness 프로브 | 19 |
| `restart` | 적지 않아도 된다 | 18 |
| `depends_on` | 짝이 없다 | 19 |

마지막 줄이 가장 낯설다. 컴포즈에서는 farm-db가 건강해진 다음에 farm-api를 띄우라고 적었는데, 쿠버네티스에는 앱 사이의 순서를 적는 자리가 없다. 모두 한꺼번에 뜨고, 먼저 뜬 쪽이 견딘다. farm-api는 요청을 받을 때마다 데이터베이스에 새로 연결하므로 늦게 떠도, 도중에 꺼졌다 켜져도 다음 요청부터 풀린다. 처음에 한 번 연결하고 실패하면 죽는 앱이라면 옮기기 전에 그것부터 고친다.

표의 오른쪽을 모두 갖춰도 첫째부터 넷째까지의 요구는 아직 다 지켜지지 않는다. 서버가 한 대뿐이던 컴포즈에는 적을 자리도 없던 일이라서다. 파드를 여럿 띄워 노드마다 펴 두고, 한꺼번에 빠지지 않게 예산을 정하고, 바쁘면 늘리고, 부를 일이 없는 길은 막는 것을 새로 더한다. 다 갖추면 이런 모습이 된다.

![손님의 요청이 Traefik을 지나 farm-web과 farm-api로 갈리고, farm-api가 데이터베이스를 부르는 전체 모습](/images/study-kubernetes/62-whole-light.png)
![손님의 요청이 Traefik을 지나 farm-web과 farm-api로 갈리고, farm-api가 데이터베이스를 부르는 전체 모습](/images/study-kubernetes/62-whole-dark.png)

들어오는 문은 Traefik 하나이고, 이름을 보고 길이 갈린다. 운영에서는 그 앞에 로드밸런서가 하나 더 선다. `farm.saessak.example`은 화면을 맡은 farm-web으로, 휴대폰 앱이 부르는 `api.saessak.example`은 farm-api로 바로 간다. 화살표가 없는 길은 네트워크 폴리시가 막는다. 데이터베이스는 둘로 그렸다. 노트북에서는 `farm-db-0`을 띄우지만 운영에서는 오른쪽의 관리형으로 간다. [42장](/study/kubernetes/42-database-on-k8s)에서 새벽에 데이터베이스를 고칠 사람이 없다는 까닭으로 그렇게 정했다.

## 2. 매니페스트 한 벌

파일은 [54장](/study/kubernetes/54-kustomize)의 `deploy/`처럼 바탕과 덧씌우기로 나눴다. 우리 앱은 Kustomize로 다루기로 했기 때문이다. 다 합쳐 500줄이 넘으니 받아서 쓴다. 주소의 중괄호는 `curl`이 하나씩 풀어 받고, `#1` 자리에 그 이름을 넣어 저장한다.

```bash
URL=https://hobeen-kim.github.io/files/study-kubernetes/farm
curl --create-dirs -o "farm/base/#1" "$URL/base/{kustomization.yaml,namespace.yaml,default.conf,farm-api.yaml,farm-web.yaml,field-stats.yaml,farm-pdb.yaml,farm-policy.yaml,farm-gateway.yaml,farm-web-route.yaml,farm-api-route.yaml}"
curl --create-dirs -o "farm/overlays/laptop/#1" "$URL/overlays/laptop/{kustomization.yaml,farm-db.yaml,hpa.yaml}"
curl --create-dirs -o "farm/overlays/prod/#1" "$URL/overlays/prod/{kustomization.yaml,farm-db.yaml}"
```

`base`에는 어디서나 같은 것이, `overlays`의 두 폴더에는 그곳에서만 다른 것이 들어 있다. 파일 이름은 앞 장에서 쓰던 그대로다. 새 이름은 PDB를 모은 `farm-pdb.yaml`과 `api.saessak.example`을 여는 `farm-api-route.yaml` 정도다. 뒤의 것은 60장에서 메시를 연습하며 만든 같은 이름의 파일과는 다르다. 안을 열어 보아도 대부분 낯익은 줄이라 달라진 곳만 짚는다.

### 앞 장과 달라진 줄

`farm-api.yaml`에서 셋이 바뀌었다. 먼저 `replicas`가 없다. 파드의 수는 [29장](/study/kubernetes/29-hpa)의 HPA가 정하므로, 파일에 수를 적어 두면 넣을 때마다 HPA가 맞춘 수를 되돌려 놓는다. 나머지 둘은 이렇다.

```yaml
      # farm-api.yaml, 파드의 spec에서
      topologySpreadConstraints:
        - topologyKey: kubernetes.io/hostname
          maxSkew: 1
          whenUnsatisfiable: ScheduleAnyway     # 못 지키더라도 띄운다
          labelSelector:
            matchLabels:
              app: farm-api
          matchLabelKeys: [pod-template-hash]   # 새 판의 파드끼리만 센다
      containers:
        - name: api
          # …
          env:
            - name: DB_HOST
              value: farm-db
```

앞의 것은 [27장](/study/kubernetes/27-taints-spread)의 분산 제약이다. 첫째 요구를 지키려면 파드가 둘이어도 한 노드에 모여 있어서는 소용이 없다. 다만 꼭 지키라는 `DoNotSchedule`은 쓰지 않았다. 워커가 둘뿐이라 하나를 비우는 동안에는 펼 곳이 없고, 그때 멈추는 것보다 한 노드에 몰려서라도 떠 있는 편이 낫다.

`DB_HOST`는 `farm-db-0.farm-db`이던 것을 `farm-db`로 줄였다. [23장](/study/kubernetes/23-statefulset)에서는 여러 파드 가운데 원본인 0번을 콕 집어 부르는 법을 배웠다. 헤드리스 서비스의 이름은 준비된 파드의 주소로 풀리는데, 여기서는 파드가 하나라 어느 이름으로 불러도 같은 곳에 닿는다. 짧은 쪽을 고른 까닭은 곧 나온다. 운영에서 `farm-db`라는 이름이 가리키는 곳을 바꿀 것이다.

`farm-web.yaml`에는 farm-api에만 있던 `preStop`과 자원 요청, 분산 제약을 똑같이 넣었다. PDB도 farm-web의 것을 하나 더 두었다. [49장](/study/kubernetes/49-upgrade-drain)에서 노드를 비울 때 farm-web의 파드 둘이 나란히 나가 버린 일이 있었기 때문이다. nginx의 설정은 `default.conf`라는 파일로 빼고 `kustomization.yaml`의 생성기가 컨피그맵으로 만든다. 그러면 설정만 고쳐도 파드가 새로 뜬다.

네트워크 폴리시는 [38장](/study/kubernetes/38-network-policy)의 `farm-policy.yaml`에 새벽의 통계가 지날 길을 더한 것이다. 낮에는 아무도 모르다가 새벽에 드러난다고 했던 그 길이다.

```yaml
  # farm-policy.yaml, farm-api로 들어오는 규칙
  ingress:
    - from:
        - podSelector:
            matchExpressions:
              - key: app
                operator: In
                values: [farm-web, field-stats]   # 화면과 새벽의 통계
        # … 38장에서 연 Traefik의 길은 그대로
```

`field-stats` 쪽에서 나가는 문을 여는 폴리시도 하나 늘었다. 길 하나에 문이 둘이기 때문이다. 나머지 파일은 옮겨 적기만 했다. [60장](/study/kubernetes/60-service-mesh)에서 farm-web에 붙인 서비스 어카운트도 그대로 있다. `farm-gateway.yaml`과 `farm-web-route.yaml`은 [37장](/study/kubernetes/37-gateway-api) 2절의 처음 모습이고, `farm-api-route.yaml`은 거기서 이름과 갈 곳만 바꿨다.

### 노트북과 운영에서 다른 셋

바탕의 목록에는 데이터베이스가 없다. 노트북과 운영에서 있는 곳이 다르기 때문이다. 이것까지 세어 두 곳에서 다른 것은 셋뿐이다.

| 다른 것 | `overlays/laptop` | `overlays/prod` |
|---|---|---|
| `farm-db` | 스테이트풀셋 하나 | 관리형으로 가는 이름 |
| 이미지 | 노드에 넣어 둔 것 | 레지스트리의 다이제스트 |
| farm-api의 수 | 둘에서 셋 | 셋에서 여섯 |

노트북의 것은 [45장](/study/kubernetes/45-pod-security)에서 다듬은 `farm-db.yaml`에 자원 요청을 더한 것이다. 운영의 `farm-db.yaml`에는 파드가 없다.

```yaml
# overlays/prod/farm-db.yaml
apiVersion: v1
kind: Service
metadata:
  name: farm-db                     # 앱은 노트북에서와 같은 이름을 부른다
spec:
  type: ExternalName
  externalName: db.saessak.example
# … 이 아래에 farm-api가 그 주소의 5432번으로 나가는 폴리시가 하나 있다
```

이 서비스는 [33장](/study/kubernetes/33-nodeport-loadbalancer)의 ExternalName이다. 거기서 `records-db`였던 이름만 `farm-db`로 바꿨다. 이제 앱은 어디서나 `farm-db`를 부르고, 그 이름이 무엇인지는 덧씌우기가 정한다. `farm-db-0.farm-db`라고 적어 두었다면 파드가 없는 운영에서는 통하지 않아 앱의 설정까지 고쳐야 했을 것이다. 바깥의 데이터베이스에는 라벨이 없으니 폴리시는 주소의 범위로 연다. 바탕의 폴리시는 고치지 않고 하나를 더하기만 했다. 폴리시는 합쳐지기 때문이다.

```yaml
# overlays/prod/kustomization.yaml에서
images:                             # 다이제스트는 레지스트리에 올릴 때 나온 값
  - name: farm-api
    newName: registry.saessak.example/farm-api
    newTag: "1.0"
    digest: sha256:f2520921e460…
  # … farm-web도 같다
```

운영의 이미지는 판 번호와 다이제스트를 함께 적는다. 번호는 사람이 읽고, 노드는 [다이제스트](/study/kubernetes/04-image-layers)를 보고 받는다. 노트북의 이미지는 `kind load`로 넣은 것이라 레지스트리에서 받은 다이제스트가 없어 번호만 적었다. HPA의 수는 바탕에 셋에서 여섯으로 적고, 노트북에서는 메모리를 아끼려고 조각 하나로 낮췄다.

넣기 전에 `diff <(kubectl kustomize farm/overlays/laptop) <(kubectl kustomize farm/overlays/prod)`로 펼친 것을 견주어 본다. 이 셋에 딸린 줄 말고는 다른 것이 없다.

파일로 두지 않은 것이 둘 남았다. 데이터베이스의 비밀번호와 인증서의 개인 키다. 비밀번호의 원본은 [47장](/study/kubernetes/47-supply-chain-secrets)에서 정한 대로 SOPS로 잠가 Git에 두고, 넣을 때 소라가 푼다. 나중에 [55장](/study/kubernetes/55-gitops)의 Argo CD에 `overlays/prod`를 맡기더라도 이 둘만은 사람이 먼저 넣는다.

## 3. 올리고 확인하기

쓰던 네임스페이스부터 `kubectl delete namespace farm`으로 지운다. 그 안의 앱도, `farm-db`의 디스크와 거기 쌓인 작업 기록도 함께 사라진다. 다섯째 요구를 시험하는 셈이니 알고 지운다.

### 차례가 있는 것 넷

한 벌이라고 해도 처음부터 끝까지 한 번에 넣을 수는 없다. 앞의 것이 있어야 뒤의 것이 들어가는 자리가 넷 있다.

![CRD, Traefik, 네임스페이스, 시크릿을 차례로 넣고 나머지는 한꺼번에 넣는 순서](/images/study-kubernetes/62-order-light.png)
![CRD, Traefik, 네임스페이스, 시크릿을 차례로 넣고 나머지는 한꺼번에 넣는 순서](/images/study-kubernetes/62-order-dark.png)

게이트웨이라는 종류를 먼저 등록해야 그 종류의 오브젝트를 받아 준다. 그다음이 그것을 읽고 일할 Traefik이다. 37장에서 지운 순서를 거꾸로 밟으면 된다. 네임스페이스는 시크릿이 들어갈 방이니 시크릿보다 앞선다. 꼭 지켜야 하는 것은 CRD가 게이트웨이보다, 네임스페이스가 시크릿보다 먼저라는 둘이고, 나머지는 기다리는 파드를 줄이려고 맞춘 차례다.

```bash
kubectl apply -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml
kubectl apply -f traefik.yaml
kubectl -n traefik rollout status deployment/traefik

kubectl apply -f farm/base/namespace.yaml
sops decrypt farm-db-secret.enc.yaml | kubectl apply -f -
kubectl create secret tls farm-tls --cert=farm.crt --key=farm.key
```

```text
…
deployment "traefik" successfully rolled out

namespace/farm created
secret/farm-db created
secret/farm-tls created
```

47장의 잠근 파일이 없다면 `sops`로 시작하는 줄 대신 `kubectl create secret generic farm-db --from-literal=password=change-me-please`를 친다. 시크릿을 잊고 다음으로 넘어가도 돌이킬 수 없는 것은 아니다. 비밀번호를 읽는 파드만 `CreateContainerConfigError`에 걸려 기다리다가, 시크릿을 넣으면 저절로 뜬다.

### 나머지는 한꺼번에

이제 노트북용 덧씌우기를 통째로 넣는다. 스물세 줄이 지나가니 처음과 끝만 남겼다.

```bash
kubectl apply -k farm/overlays/laptop
kubectl wait --for=condition=Available deployment --all --timeout=2m
kubectl rollout status statefulset/farm-db
kubectl get pods -o wide
```

```text
namespace/farm unchanged
serviceaccount/farm-web created
configmap/farm-config-kh8ktfm8g5 created
…
networkpolicy.networking.k8s.io/field-stats created

deployment.apps/farm-api condition met
deployment.apps/farm-web condition met
…
partitioned roll out complete: 1 new pods have been updated...

NAME                        READY   STATUS    RESTARTS   AGE   …   NODE
farm-api-5f4b4b6946-bgvx4   1/1     Running   0          10s   …   saessak-worker2
farm-api-5f4b4b6946-kfbsc   1/1     Running   0          10s   …   saessak-worker
farm-db-0                   1/1     Running   0          10s   …   saessak-worker2
farm-web-7fdcc8d6d7-m72ht   1/1     Running   0          10s   …   saessak-worker2
farm-web-7fdcc8d6d7-qx658   1/1     Running   0          10s   …   saessak-worker
```

10초 만에 모두 떴다. 이미지가 노드에 있어서 빠른 것이고, 레지스트리에서 받는다면 그 시간이 더해진다. farm-api와 farm-web은 2초 안에 준비됐고 farm-db는 빈 디스크에 데이터베이스를 만드느라 10초를 다 썼다. 그 사이에 작업 기록을 부르면 502가 돌아오지만 화면과 밭 목록은 나온다. farm-api가 데이터베이스에 닿지 못해 답을 못 한 채 연결을 끊으면, 그 앞의 farm-web이 그것을 502로 알리는 것이다. 1절에서 짝이 없다고 한 `depends_on`의 자리를 이 몇 초가 메운다.

`NODE` 칸도 본다. farm-api와 farm-web이 저마다 두 노드에 하나씩 나뉘었다. 파일에 수를 적지 않은 farm-api는 하나로 시작하지만, HPA가 곧바로 최소인 둘로 맞췄다. farm-db가 있는 노드는 4절에서 다시 찾으니 기억해 둔다.

파드 말고도 넣은 것이 많은데, 이름과 달리 `kubectl get all`은 전부를 보여 주지 않는다. 컨피그맵, PDB, 네트워크 폴리시, 라우트가 빠진다. 넣은 것을 빠짐없이 보려면 넣을 때 쓴 폴더를 그대로 주어 `kubectl get -k farm/overlays/laptop`을 친다.

### 손님의 길로 들어가 보기

파드가 `Running`이라고 손님이 들어올 수 있는 것은 아니다. 문에서부터 들어가 본다. 창을 하나 더 열어 `kubectl -n traefik port-forward service/traefik 8080:80 8443:443`을 켜 두고, 원래 창에서는 손님 노릇을 할 짧은 함수를 만든다. 36장에서 인증서와 이름을 맞추느라 길게 적었던 `curl`을 담아 둔 것이다. 이름과 경로만 주면 된다.

```bash
visit() { curl -s --cacert farm.crt --resolve "$1:8443:127.0.0.1" "https://$1:8443$2" "${@:3}"; }

visit farm.saessak.example /
visit api.saessak.example /
visit farm.saessak.example /api/worklogs
visit farm.saessak.example /api/worklogs -G --data-urlencode "add=앞들 논 물 대기"
visit farm.saessak.example /api/worklogs -G --data-urlencode "add=언덕 밭 콩 솎기"
```

```text
<!doctype html>
…
<h1>새싹농장</h1>

{"message": "새싹농장에 오신 것을 환영합니다", "version": "1.0", "pod": "farm-api-5f4b4b6946-kfbsc"}

[]

[{"id": 1, "body": "앞들 논 물 대기"}]

[{"id": 2, "body": "언덕 밭 콩 솎기"}, {"id": 1, "body": "앞들 논 물 대기"}]
```

첫째는 화면이, 둘째는 farm-api가 답했다. 나머지 셋은 문에서 farm-web, farm-api를 거쳐 데이터베이스까지 다녀왔다. 눈여겨볼 것은 셋째의 빈 목록이다. 앱도 길도 규칙도 파일에서 고스란히 돌아왔는데, 지난 장까지 쌓은 작업 기록은 돌아오지 않았다. 다섯째 요구는 반만 지켜졌다. 파일은 앱을 되살리고, 데이터는 백업이 되살린다.

새벽의 통계도 기다리지 않고 한 번 돌려 본다. 그리고 막혀 있어야 할 길을 하나 두드린다. 잘 되는 것만 보고 넘어가면 폴리시가 아무 일도 하지 않는 것을 놓친다.

```bash
kubectl create job stats-now --from=cronjob/field-stats
kubectl wait --for=condition=Complete job/stats-now --timeout=1m
kubectl logs job/stats-now
kubectl exec deployment/farm-web -- nc -zv -w 3 farm-db 5432
```

```text
job.batch/stats-now created
job.batch/stats-now condition met

밭 2 곳: {'벼': 1, '콩': 1}

nc: farm-db (10.244.1.192:5432): Operation timed out
command terminated with exit code 1
```

통계는 폴리시에 새로 연 길로 farm-api를 불렀다. farm-web에서 farm-db로는 이름이 풀리고도 시간이 다 되어 끊겼다. 화면을 맡은 파드가 뚫려도 데이터베이스의 문까지는 가지 못한다.

버릇처럼 하던 일 하나가 이 방에서는 통하지 않는다. `restricted`를 걸었으므로 `kubectl run client --image=busybox:1.37`처럼 아무것도 적지 않은 파드는 `violates PodSecurity "restricted:latest"`로 거절된다. 들여다볼 일이 생기면 [57장](/study/kubernetes/57-troubleshooting)의 `kubectl debug`를 쓰되, `--profile=restricted`와 앱의 사용자 번호를 적은 `--custom=debug.yaml`을 함께 준다. 노드에 들어가는 파드는 다른 네임스페이스에서 띄운다.

## 4. 일부러 고장 내기

다 떴으니 부러뜨릴 차례다. 고장을 내는 동안 손님이 무엇을 겪는지 재려고 함수를 하나 더 만든다. 9장에서 판을 바꾸며 쳤던 반복문이다. 0.2초마다 예순 번을 부르고 상태 코드를 센다. 이 창에서 `count`를 돌려 두고, 새 창에서 고장을 낸다.

```bash
count() {
  for i in $(seq 60); do
    visit farm.saessak.example "$1" -m 1 -o /dev/null -w '%{http_code}\n'
    sleep 0.2
  done | sort | uniq -c
}
```

### 파드 지우기

farm-api의 파드 하나를 지운다. `--wait=false`는 파드가 다 끝나기를 기다리지 말고 명령을 바로 마치라는 옵션이다.

```bash
# 창 1
count /api/

# 창 2
kubectl delete pod farm-api-5f4b4b6946-bgvx4 --wait=false
kubectl get pods -l app=farm-api
```

```text
NAME                        READY   STATUS        RESTARTS   AGE
farm-api-5f4b4b6946-bgvx4   1/1     Terminating   0          22s
farm-api-5f4b4b6946-kfbsc   1/1     Running       0          22s
farm-api-5f4b4b6946-rz659   0/1     Running       0          2s

# 창 1
  60 200
```

예순 번이 모두 200이다. 9장에서는 farm-api가 죽으면 다시 뜰 때까지 손님이 502를 받았다. 이번에는 새 파드가 준비되는 동안 남은 하나가 받았고, 지운 파드도 `preStop` 10초 동안은 오던 요청을 마저 받아 주었다.

이번에는 하나뿐인 것을 지운다. 데이터베이스다.

```bash
# 창 1
count /api/worklogs
visit farm.saessak.example /api/worklogs

# 창 2
kubectl delete pod farm-db-0
kubectl get pods
```

```text
NAME                        READY   STATUS    RESTARTS   AGE
farm-api-5f4b4b6946-kfbsc   1/1     Running   0          37s
farm-api-5f4b4b6946-rz659   1/1     Running   0          17s
farm-db-0                   1/1     Running   0          3s
…

# 창 1
  53 200
   7 502
[{"id": 2, "body": "언덕 밭 콩 솎기"}, {"id": 1, "body": "앞들 논 물 대기"}]
```

같은 이름의 파드가 같은 디스크를 찾아가 기록 두 건이 그대로 나온다. 대신 받아 줄 파드가 없던 3초 동안은 502가 섞였다. 그동안에도 farm-api는 `1/1`이었고 `/api/fields`는 200으로 답했다. [19장](/study/kubernetes/19-probes)에서 readiness가 데이터베이스를 보지 않게 해 둔 덕이다. 거기까지 보게 했다면 farm-api가 한꺼번에 목록에서 빠져, 기록만이 아니라 화면 뒤의 모든 것이 멈췄을 것이다.

### 새 판과 없는 판

`farm/overlays/laptop/kustomization.yaml`에서 `newTag`를 `"2.0"`으로 고친다. 넣기 전에 무엇이 바뀌는지 물어보고, 창 1에서 `count /api/`를 돌리며 넣는다.

```bash
kubectl diff -k farm/overlays/laptop | grep image:
kubectl apply -k farm/overlays/laptop
kubectl rollout status deployment/farm-api
```

```text
-        image: farm-api:1.0
+        image: farm-api:2.0
-            image: farm-api:1.0
+            image: farm-api:2.0

…
deployment "farm-api" successfully rolled out

# 창 1
  60 200
```

한 줄을 고쳤는데 통계의 이미지까지 함께 올라갔다. 같은 이미지를 쓰는 크론잡이 옛 판에 남아 있을 걱정이 없다. 손님은 이번에도 모두 200을 받았다. 9장에서는 같은 일을 하며 예순 번 가운데 두 번이 실패했다. 새 파드가 준비된 다음에 옛 파드가 빠지고, 빠지는 파드가 10초를 더 버텨 준 차이다.

다음은 실수를 흉내 낸다. `newTag`를 구운 적 없는 `"2.1"`로 고쳐 넣는다.

```bash
kubectl apply -k farm/overlays/laptop
kubectl rollout status deployment/farm-api --timeout=15s
kubectl get pods -l app=farm-api
```

```text
…
Waiting for deployment "farm-api" rollout to finish: 1 out of 2 new replicas have been updated...
error: timed out waiting for the condition

NAME                        READY   STATUS             RESTARTS   AGE
farm-api-54bf9748fc-kn9fd   1/1     Running            0          32s
farm-api-54bf9748fc-krm7z   1/1     Running            0          30s
farm-api-5bb94cb4bd-5r5qr   0/1     ImagePullBackOff   0          15s
```

`apply`는 아무 불평이 없었고, 잘못을 알려 준 것은 `rollout status`다. 새 파드 하나가 `ImagePullBackOff`에 걸려 있는 동안 2.0의 파드 둘은 손도 대지 않았다. 이 상태로 `count /api/`를 돌려도 예순 번이 모두 200이다. 잘못된 판이 손님에게 닿지 않는다는 둘째 요구가 지켜졌다. 다음으로 가기 전에 파일을 `"2.0"`으로 고쳐 다시 넣어 되돌린다. 운영이라면 [55장](/study/kubernetes/55-gitops)대로 그 커밋을 `git revert`한다.

### 부하

모종 철 아침을 흉내 낸다. `/burn?ms=50`은 CPU를 0.05초 쓰고 답하는 주소다. 문밖에서 1초에 네 번씩, 100초 동안 부른다.

```bash
( for i in $(seq 400); do visit api.saessak.example "/burn?ms=50" -o /dev/null & sleep 0.25; done; wait )
```

셈부터 해 본다. 0.05초씩 네 번이면 1초에 CPU 0.2개, 곧 200m이다. 파드 하나에 요청 50m의 70퍼센트인 35m씩 맡기기로 했으니 200 ÷ 35 = 5.7, 여섯이 필요하다. 노트북에서는 셋이 천장이다. 다른 창에서 이따금 물은 것과, 끝날 무렵에 본 `describe`의 한 줄이다.

```bash
kubectl get hpa farm-api
kubectl describe hpa farm-api
```

```text
NAME       REFERENCE             TARGETS         MINPODS   MAXPODS   REPLICAS   AGE
farm-api   Deployment/farm-api   cpu: 2%/70%     2         3         2          116s
farm-api   Deployment/farm-api   cpu: 191%/70%   2         3         2          2m20s
farm-api   Deployment/farm-api   cpu: 198%/70%   2         3         3          2m31s
farm-api   Deployment/farm-api   cpu: 140%/70%   2         3         3          2m57s

…
  ScalingLimited  True    TooManyReplicas   the desired replica count is more than the maximum replica count
```

부하를 주고 30초 만에 셋이 되었고, 거기서 멈췄다. 상태 코드를 세어 보니 400번 모두 200이었다. 아직 목표의 두 배인데 늘지 않는 까닭이 `ScalingLimited`에 적혀 있다. 필요한 수가 최대보다 많다는 말이다. 이 줄이 자주 `True`가 되면 최대를 올리거나 파드 하나가 하는 일을 줄여야 한다. 운영의 최대인 여섯이면 셈한 수와 꼭 맞는다. 다만 파드가 여섯으로 늘면 데이터베이스가 받을 연결도 그만큼 는다. 앱만 늘려서 풀리는 문제인지는 [부하 시험](/posts/infra/2025-09-29-loadtest)으로 미리 확인해 둔다.

부하를 주는 동안 `kubectl apply -k farm/overlays/laptop`을 한 번 더 쳐 보아도 파드는 셋 그대로다. 매니페스트에 `replicas`를 적었다면 이때 도로 줄었을 것이다.

### 노드 비우기

마지막은 첫째 요구다. 서버를 정말 끄는 대신 [49장](/study/kubernetes/49-upgrade-drain)처럼 노드를 비운다. 부하가 끝나고 5분쯤 지나 farm-api가 다시 둘이 된 다음에 이어 간다. 가장 약한 곳을 골라, `farm-db-0`이 있는 노드로 한다. 이 실행에서는 `saessak-worker2`다. 창 1에서는 `count /api/`를, 창을 하나 더 열어 `count /api/worklogs`를 함께 돌린다. 새 창에는 앞에서 만든 함수가 없으니, 같은 폴더에서 열고 `visit`과 `count`부터 다시 붙여 넣는다.

```bash
kubectl drain saessak-worker2 --ignore-daemonsets --delete-emptydir-data
kubectl get pods -o wide
```

```text
node/saessak-worker2 cordoned
…
pod/farm-db-0 evicted
pod/farm-web-7fdcc8d6d7-m72ht evicted
pod/farm-api-54bf9748fc-kn9fd evicted
node/saessak-worker2 drained

NAME                        READY   STATUS    RESTARTS   AGE   …   NODE
farm-api-54bf9748fc-krm7z   1/1     Running   0          11m   …   saessak-worker
farm-api-54bf9748fc-l7q4s   1/1     Running   0          30s   …   saessak-worker
farm-db-0                   0/1     Pending   0          28s   …   <none>
farm-web-7fdcc8d6d7-qx658   1/1     Running   0          12m   …   saessak-worker
farm-web-7fdcc8d6d7-rkh7c   1/1     Running   0          30s   …   saessak-worker

# count /api/
  60 200

# count /api/worklogs
   1 000
   1 200
  58 502
```

비우는 데 13초가 걸렸고, 앱은 그동안 한 번도 실패하지 않았다. farm-api와 farm-web은 옆 노드에 하나씩 새로 떴다. 그런데 작업 기록은 노드를 비우기 시작하자 멈춰서 돌아오지 않는다. `farm-db-0`이 `Pending`이다. `kubectl describe pod farm-db-0`에 까닭이 있다.

```text
  Warning  FailedScheduling  …  0/3 nodes are available: 1 node(s) didn't match PersistentVolume's node affinity,
                                1 node(s) had untolerated taint(s), 1 node(s) were unschedulable. …
```

노드 셋이 저마다 다른 까닭으로 빠졌다. 컨트롤 플레인에는 앱을 받지 않는 테인트가 있고, `saessak-worker2`는 방금 막았다. 남은 `saessak-worker`는 자리가 있는데도 안 된다. 디스크가 거기에 없기 때문이다.

![노드를 비운 뒤 앱의 파드는 옆 노드에 새로 떴지만 farm-db-0은 디스크가 있는 노드가 막혀 Pending인 모습](/images/study-kubernetes/62-drain-light.png)
![노드를 비운 뒤 앱의 파드는 옆 노드에 새로 떴지만 farm-db-0은 디스크가 있는 노드가 막혀 Pending인 모습](/images/study-kubernetes/62-drain-dark.png)

kind의 디스크는 노드 안의 폴더라서 파드를 따라가지 못한다. 매니페스트를 아무리 고쳐도 풀리지 않는다. 클라우드의 디스크처럼 노드 밖에 있는 것이라면 옆 노드에 다시 붙지만, 떼어 붙이는 동안은 멈추고 다른 가용 영역으로는 [가지 못한다](/study/kubernetes/40-pv-pvc). 데이터베이스가 하나뿐인 한 어떻게 해도 멈추는 틈이 생긴다. 틈을 줄이려면 다른 노드에 레플리카를 두고, 원본이 죽으면 올려 줄 오퍼레이터까지 돌봐야 한다. 그 오퍼레이터가 고장 난 새벽에 일어날 사람은 소라 하나뿐이다. 농장주의 기록을 관리형에 두기로 한 까닭을 눈으로 본 셈이다. 운영의 덧씌우기에 `farm-db-0`이 없는 것도 그래서다.

`kubectl uncordon saessak-worker2`로 노드를 되돌리면 `farm-db-0`은 1초 만에 디스크가 있는 자리에 다시 뜨고, 기록 두 건도 그대로 읽힌다. 돌아오지 않는 것은 앱 쪽이다. farm-api와 farm-web은 여전히 `saessak-worker` 하나에 몰려 있다. 한 번 앉은 파드는 옮기지 않으므로 `kubectl rollout restart deployment farm-api farm-web`으로 새로 띄워 두 노드에 다시 편다.

운이 좋아 드러나지 않은 것도 있다. 이번에는 Traefik이 옆 노드에 있었다. 비운 노드에 있었다면 `port-forward`가 끊기고 `count`에는 `000`이 줄줄이 찍혔을 것이다. 앱을 둘씩 띄워 놓고 문은 하나만 둔 셈이다. 자기 화면에서 그렇게 되었다면 `port-forward`를 다시 열고 이어서 한다.

## 5. 남은 일

하나씩 부러뜨려 보니 지켜진 것과 아닌 것이 갈렸다.

| 일부러 한 일 | 손님이 겪은 것 | 받쳐 준 것 |
|---|---|---|
| farm-api 파드 지우기 | 없음 | 복제본, `preStop` |
| farm-db-0 지우기 | 기록만 잠깐 502 | 스테이트풀셋과 디스크 |
| 2.0으로 올리기 | 없음 | 프로브, `preStop` |
| 없는 판 올리기 | 없음 | 롤아웃 |
| 100초 동안의 부하 | 없음 | HPA |
| 노드 비우기 | 기록만 멈춤 | 앱은 복제본과 분산 제약 |

1절의 다섯 요구에 견주면 이렇다. 첫째는 앱만 지켜졌고 데이터베이스는 아니었다. 둘째와 넷째는 지켜졌다. 셋째는 노트북에서는 셋이 천장이라 거기까지만 보았다. 다섯째는 파일만 돌아오고 데이터는 돌아오지 않았다. 운영에 올리기 전에 할 일이 여기서 나온다. 모두 한꺼번에 하려 들면 시작하지 못하므로, 소라는 되돌릴 수 없는 것부터 줄을 세웠다.

손님을 받기 전에 끝낼 것은 데이터와 문이다. 데이터베이스를 관리형으로 만들고, 백업에서 한 번 되살려 걸린 시간을 적어 둔다([42장](/study/kubernetes/42-database-on-k8s)). 그 뒤에 이 클러스터의 `farm-db`는 시험용으로만 남는다. 문에서는 인증서를 사람이 갈아 끼우지 않도록 cert-manager에 맡기고([36장](/study/kubernetes/36-ingress)), 평문으로 온 손님은 `https`로 돌려보낸다([37장](/study/kubernetes/37-gateway-api)). 노드를 비울 때 드러났듯 Traefik도 하나뿐이다. [53장](/study/kubernetes/53-helm)의 차트로 깔면서 둘로 늘리고 PDB를 함께 둔다. 오류율과 응답 시간에 거는 알림도 이때 켠다([56장](/study/kubernetes/56-metrics-logs)). 고장은 손님의 전화가 아니라 알림으로 알아야 한다.

손님을 받기 시작하면 곧 할 것은 사람의 손을 줄이는 일이다. 배포를 Argo CD에 맡기고([55장](/study/kubernetes/55-gitops)), etcd의 암호화를 켜고, CI에서 이미지에 서명한다([47장](/study/kubernetes/47-supply-chain-secrets)). 노드는 가용 영역 셋에 나눠 두고 영역으로도 파드를 편다([27장](/study/kubernetes/27-taints-spread)). 판 올리기는 시험 클러스터에서 먼저 해 본다([49장](/study/kubernetes/49-upgrade-drain)).

나머지는 곤란해진 다음에 해도 늦지 않다. [서비스 메시](/study/kubernetes/60-service-mesh)는 앱이 넷뿐인 지금 들일 까닭이 없고, 노드를 저절로 늘리는 일은 접속이 얼마나 출렁이는지 한 철을 지켜본 다음에 정한다. 갖출 수 있다고 모두 갖추면 돌볼 것만 는다. 11장에서 쿠버네티스가 필요한지부터 물었던 것과 같은 물음을, 그 위에 얹을 것마다 다시 묻는다.

다 보았으면 치운다. 문을 맡은 것은 37장의 순서대로 라우트와 게이트웨이, Traefik, CRD의 차례로 지운다. 앞의 둘은 네임스페이스와 함께 사라진다.

```bash
kubectl delete namespace farm
kubectl delete -f traefik.yaml
kubectl delete -f https://github.com/kubernetes-sigs/gateway-api/releases/download/v1.7.1/standard-install.yaml
```

클러스터까지 필요 없어졌다면 `kind delete cluster --name saessak` 한 줄로 노드 셋이 모두 사라진다. `farm/` 폴더가 있으니 언제든 다시 세운다.

## 6. 이 이야기를 말로 하기

면접에서 "쿠버네티스를 써 보셨나요"라는 물음에 디플로이먼트와 서비스의 뜻을 늘어놓으면 이야기가 거기서 끝난다. 묻는 사람이 듣고 싶은 것은 무엇이 곤란했고, 왜 그것을 골랐고, 부러뜨려 보니 어땠는가이다. 이 장에서 한 일이 마침 그 순서다. 곤란했던 일에서 시작해, 지키려던 것과 고른 까닭을 대고, 요청이 지나는 길을 한 줄로 잇는다. 그다음 부러뜨려 본 결과를 숫자로 말하고, 버티지 못한 것과 그래서 정한 일로 맺는다. 1분쯤이면 이렇게 된다.

> 농장주의 작업 기록을 적는 작은 앱을 서버 한 대에서 컴포즈로 돌렸는데, 그 서버가 멈추면 되살릴 도커까지 함께 멈추는 것이 문제였습니다. 그래서 한 대가 멈춰도 답하고, 배포할 때 끊기지 않고, 파일만으로 다시 세울 수 있게 하는 것을 목표로 옮겼습니다. 요청은 게이트웨이에서 호스트 이름으로 갈려 웹과 API로 가고, 데이터베이스에는 API만 닿게 네트워크 폴리시로 막았습니다. 다 올린 다음에는 일부러 고장을 냈습니다. 파드를 지우거나 새 판을 올리는 동안 0.2초마다 요청을 보냈는데 실패가 없었습니다. 노드를 비웠을 때는 앱은 옆 노드에서 계속 답했지만 데이터베이스는 디스크가 노드에 묶여 있어 뜨지 못했습니다. 돌볼 사람도 저 하나여서 운영의 데이터베이스는 관리형에 두기로 했습니다.

마지막 두 문장이 앞의 것보다 오래 남는다. 무엇이 안 되는지 알고 그래서 어떻게 정했는지까지 말했기 때문이다. 해 보지 않은 것을 해 본 것처럼 말할 필요도 없다. 노트북에서 해 본 일이라고 밝히고, 운영이라면 무엇이 달라지는지 덧붙이면 된다. 2절의 표가 그 답이다.

이 이야기를 들은 사람이 이어서 물을 만한 것과, 답을 다시 볼 곳이다.

- readiness 프로브가 왜 데이터베이스를 보지 않나, liveness는 왜 두지 않았나: [19장](/study/kubernetes/19-probes)
- 메모리에는 한도를 적고 CPU에는 왜 적지 않았나: [25장](/study/kubernetes/25-requests-limits)
- 새 판을 올릴 때 요청이 끊기지 않는 까닭은: [18장](/study/kubernetes/18-pod-lifecycle)과 [20장](/study/kubernetes/20-deployment)
- 서비스의 주소로 보낸 패킷은 어떻게 파드에 닿나: [34장](/study/kubernetes/34-kube-proxy)
- 비밀번호는 어디에 두었나: [47장](/study/kubernetes/47-supply-chain-secrets)
- 파드가 뜨지 않으면 어디부터 보나: [57장](/study/kubernetes/57-troubleshooting)

모두 앞에서 한 번씩 풀어 본 물음이다. 장마다 맨 위에 둔 면접 질문을 접은 채로 읽고 소리 내어 답해 보면, 말이 막히는 자리가 다시 읽을 자리다.

::: tip 핵심 정리
- 옮기기 전에 지켜야 할 것부터 적는다. 컴포즈의 칸은 거의 다 짝이 있지만 `depends_on`은 없다. 앱이 늦게 뜬 상대를 견뎌야 한다.
- 어디서나 같은 것은 바탕에, 다른 것은 덧씌우기에 둔다. 앱이 부르는 이름을 같게 두면 데이터베이스가 어디에 있든 앱은 고치지 않는다.
- CRD, 컨트롤러, 네임스페이스, 시크릿은 차례로 넣고 나머지는 한꺼번에 넣는다. 저마다 준비되면 이어진다.
- 갖춘 것은 부러뜨려 확인한다. 고장을 내는 동안 문밖에서 요청을 보내 손님이 겪는 것을 센다.
- 파일은 앱을 되살리고 데이터는 백업이 되살린다. 디스크를 쥔 파드는 노드와 함께 멈출 수 있으므로 농장주의 기록은 관리형에 둔다.
- 남은 일은 되돌릴 수 없는 것부터 한다. 데이터, 문, 알림이 먼저이고 메시는 곤란해진 다음이다.
:::

## 문제로 확인하기

::: quiz 확인
새 클러스터에 앱을 올리면서 시크릿을 넣는 줄을 빠뜨리고 `kubectl apply -k`부터 쳤다. 12초 뒤의 모습이다. 지금 `farm-db`와 `farm-tls` 시크릿을 넣으면 어떻게 되는가?

```text
NAME                        READY   STATUS                       RESTARTS   AGE
farm-api-5f4b4b6946-fsm87   0/1     CreateContainerConfigError   0          12s
farm-api-5f4b4b6946-vcf5f   0/1     CreateContainerConfigError   0          12s
farm-db-0                   0/1     CreateContainerConfigError   0          12s
farm-web-655688c-gs5tb      1/1     Running                      0          12s
farm-web-655688c-vmcn5      1/1     Running                      0          12s
```

1. 파드를 지워야 새 파드가 시크릿을 읽고 뜬다
2. 아무것도 더 하지 않아도 세 파드가 저절로 뜬다
3. `kubectl apply -k`를 다시 쳐야 뜬다
4. farm-db는 뜨지만 farm-api는 데이터베이스보다 먼저 만들어져서 뜨지 못한다

답: 2

kubelet은 컨테이너를 만들지 못하면 그만두지 않고 되풀이해서 다시 해 본다. 시크릿이 생기면 다음번에 값을 찾아 컨테이너를 띄운다. 실제로 넣고 15초 안에 셋이 모두 `1/1`이 되었고, `RESTARTS`는 0이다.

파드를 새로 띄워야 하는 것은 이미 떠 있는 파드가 바뀐 값을 읽게 할 때다. 이 파드들은 아직 컨테이너가 뜬 적이 없다. 앱 사이에는 만드는 순서가 없으므로 4번과 같은 일도 없다.
:::

::: quiz 확인
개발자가 `farm-api.yaml`의 `DB_HOST`를 23장에서 쓰던 `farm-db-0.farm-db`로 되돌려 놓았다. 노트북에서는 잘 된다. 이대로 `overlays/prod`를 운영에 넣으면 어떻게 되는가?

1. farm-api의 파드가 준비되지 않아 롤아웃이 멈춘다
2. 관리형 데이터베이스의 첫째 서버로 이어진다
3. 네트워크 폴리시에 막혀 모든 요청이 시간 초과가 된다
4. 파드는 `1/1`이지만 작업 기록을 부르면 502가 온다

답: 4

운영의 `farm-db`는 파드를 고르는 서비스가 아니라 `db.saessak.example`의 다른 이름이다. 그 아래에 `farm-db-0`이라는 이름은 없어서 풀리지 않고, 데이터베이스가 필요한 요청만 실패한다.

readiness 프로브는 데이터베이스를 보지 않으므로 파드는 준비된 것으로 나온다. 그래서 `rollout status`까지 성공하고, 손님이 먼저 알아챈다. 배포한 뒤에 작업 기록을 한 번 불러 보는 확인이 필요한 까닭이다.
:::

::: quiz 확인
운영용 덧씌우기로 올린 farm-api는 CPU 요청이 `50m`, HPA의 목표가 70퍼센트, 최소 3, 최대 6이다. 아침에 들어온 요청을 모두 처리하는 데 CPU가 `160m` 든다. HPA가 맞출 파드의 수는 몇 개인가?

답: 5 | 5개 | 다섯 | 다섯 개

파드 하나에 맡기는 몫은 `50m`의 70퍼센트인 `35m`이다. 160 ÷ 35는 4.57이고 올림해서 다섯이다. 최소와 최대 사이에 있으니 그대로 다섯이 된다.

한도를 바탕으로 셈하거나 버림하면 다른 수가 나온다. 사용률은 언제나 요청에 견준 값이고, 모자라지 않도록 올린다.
:::

## 다음 챕터

본문은 여기서 끝난다. 부록의 첫 쪽인 [명령어 모음](/study/kubernetes/appendix-kubectl)은 앞에서 쓴 명령을 일의 순서대로 모아 둔 것이다. 순서대로 읽지 말고 클러스터 앞에서 막혔을 때 펼쳐 본다.
