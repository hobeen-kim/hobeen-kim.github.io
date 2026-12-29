---
title: "명령어 모음"
description: "일하다가 펼쳐 보는 쪽이다. 보기, 만들고 고치기, 들여다보기, 노드와 권한, 접속 설정, 도커와 헬름의 명령을 하고 싶은 일로 찾는다. 끝에는 명령 한 줄로 푸는 연습 열 개가 있다."
date: 2026-12-24
tags: [쿠버네티스, kubectl, 도커, 헬름, Kustomize, 부록]
prev: /study/kubernetes/62-capstone
next: /study/kubernetes/appendix-spring-boot
---

# 명령어 모음

본문을 다 읽은 사람이 일하다가 펼쳐 보는 쪽이다. 명령의 이름이 아니라 하고 싶은 일로 찾도록 묶었다. 까닭과 자세한 이야기는 셋째 칸의 장에 있고, 거기에 "여기"라고 적힌 것은 이 쪽에서 처음 소개하는 명령이다. 본문처럼 문맥의 기본 네임스페이스를 `farm`으로 정해 두었다고 보고 `-n`을 뺐다. `{파드}`처럼 중괄호로 감싼 자리에는 이름을 넣고, `…`는 앞부분이 윗줄의 명령과 같다는 표시다.

::: details 이 페이지의 차례
[[toc]]
:::

## 1. 보기

### 목록과 자세히

무엇이 떠 있는지 보고, 이상한 것 하나를 골라 자세히 보는 순서로 적었다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 앱과 파드를 함께 보기 | `kubectl get deployment,pods` | [12장](/study/kubernetes/12-first-deploy) |
| 노드와 IP까지 보기 | `kubectl get pods -o wide` | [12장](/study/kubernetes/12-first-deploy) |
| 모든 네임스페이스에서 보기 | `kubectl get pods -A` | [14장](/study/kubernetes/14-objects-manifests) |
| 하나를 자세히 보기 | `kubectl describe pod {파드}` | [12장](/study/kubernetes/12-first-deploy) |
| 클러스터에 적힌 그대로 보기 | `kubectl get pod {파드} -o yaml` | [14장](/study/kubernetes/14-objects-manifests) |
| 서비스 뒤의 파드 보기 | `kubectl describe svc farm-api` | [32장](/study/kubernetes/32-service) |
| 칸의 뜻 묻기 | `kubectl explain deployment.spec` | [14장](/study/kubernetes/14-objects-manifests) |
| 종류와 줄임말 보기 | `kubectl api-resources` | [14장](/study/kubernetes/14-objects-manifests) |

`kubectl get all`은 이름과 달리 전부가 아니다. 컨피그맵, 시크릿, 인그레스, PVC가 빠지므로 `kubectl get deploy,svc,cm,secret,ingress,pvc`처럼 종류를 적는다.

### 골라 보기

파드가 많아지면 라벨(`-l`)이나 필드(`--field-selector`)로 거르고 `--sort-by`로 줄을 세운다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 라벨로 고르기 | `kubectl get pods -l app=farm-api` | [14장](/study/kubernetes/14-objects-manifests) |
| 여러 값 가운데 하나 | `… -l 'app in (farm-api,farm-web)'` | 여기 |
| 라벨을 모두 보기 | `… --show-labels` | [14장](/study/kubernetes/14-objects-manifests) |
| 라벨 하나를 칸으로 보기 | `… -L app` | [42장](/study/kubernetes/42-database-on-k8s) |

괄호는 셸이 먼저 풀어 버리므로 작은따옴표로 감싼다. `app!=farm-api`로 고르면 `app` 라벨이 아예 없는 파드도 함께 나온다. 라벨이 없는 것만 찾을 때는 `-l '!app'`으로 적는다.

```bash
# 한 노드에 뜬 파드
kubectl get pods -A -o wide --field-selector spec.nodeName=saessak-worker
# 많이 다시 시작한 파드가 아래로 오게
kubectl get pods -A --sort-by='.status.containerStatuses[0].restartCount'
# 준비되지 않은 파드만(끝난 잡의 파드는 뺀다)
kubectl get pods -A | awk 'NR==1 || ($4!="Completed" && (split($3,r,"/") && r[1]!=r[2]))'
```

고장 난 파드를 찾겠다고 `--field-selector=status.phase!=Running`을 쓰면 가장 흔한 고장을 놓친다. `CrashLoopBackOff`인 파드도, 떴지만 준비되지 않은 파드도 단계는 `Running`이다([57장](/study/kubernetes/57-troubleshooting)). 실습 클러스터에 그런 파드를 하나씩 띄워 놓고 끝난 잡까지 뺀 조건(`status.phase!=Running,status.phase!=Succeeded`)으로 찾았더니 `No resources found`가 나왔다. 위의 셋째 명령은 `READY` 칸의 두 수가 다른 것을 고르므로 둘 다 잡는다. 죽었다가 방금 다시 떠서 `1/1`인 파드는 이것으로도 안 보이니 둘째 명령을 함께 친다.

### 필요한 칸만 꺼내기

사람이 볼 표에는 `custom-columns`가, 스크립트에 넘길 값 하나에는 `jsonpath`가 맞는다. 칸의 자리는 `-o yaml`의 들여쓰기를 점으로 이은 것이다([15장](/study/kubernetes/15-kubectl-apply)).

```bash
# 파드마다 노드와 이미지
kubectl get pods -o custom-columns='NAME:.metadata.name,NODE:.spec.nodeName,IMAGE:.spec.containers[*].image'
# 파드의 이름과 IP를 한 줄에 하나씩
kubectl get pods -o jsonpath='{range .items[*]}{.metadata.name}{"\t"}{.status.podIP}{"\n"}{end}'
# 앞서 죽은 컨테이너의 까닭
kubectl get pod {파드} -o jsonpath='{.status.containerStatuses[0].lastState.terminated.reason}'
```

`jsonpath`는 자리를 틀리게 적어도 대개 오류 없이 빈 줄을 낸다. 아무것도 나오지 않으면 값이 없다고 믿기 전에 `-o yaml`로 자리를 확인한다. 이름만 필요하면 `-o name`이 가장 짧다.

### 기다리기와 이벤트

`-w`는 사람이 바뀌는 모습을 볼 때, `wait`는 스크립트가 다음 줄로 넘어가도 되는지 물을 때 쓴다. 무슨 일이 있었는지는 이벤트에 묻는다.

```bash
kubectl get pods -w                      # Ctrl+C로 끝낸다
kubectl wait --for=condition=Available deployment/farm-api --timeout=60s
kubectl wait --for=jsonpath='{.status.readyReplicas}'=3 deployment/farm-api --timeout=60s
kubectl wait --for=delete pod/{파드} --timeout=60s
kubectl events --for pod/{파드}          # 하나에 얽힌 이벤트만
kubectl events --types=Warning           # 경고만
```

`condition`으로 물을 수 없는 것은 `jsonpath`로 묻는다([32장](/study/kubernetes/32-service)). `wait`는 시간을 넘기면 종료 코드 1로 끝나고, `--timeout`을 적지 않으면 30초만 기다린다. 잡이 끝나기를 `condition=Complete`로 기다릴 때는 조심한다. 잡이 이미 실패했어도 `wait`는 그것을 모르고 시간을 다 채운다.

이벤트는 한 시간이 지나면 사라진다([56장](/study/kubernetes/56-metrics-logs)). 옛 글에 자주 나오는 `kubectl get events`는 시간순으로 나오지 않으므로 `--sort-by=.lastTimestamp`를 붙인다.

## 2. 만들고 고치기

### 파일로 넣기

운영에서 바꾸는 일은 이 순서로 한다. 견주고, 넣고, 다 될 때까지 기다린다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 무엇이 바뀌는지 보기 | `kubectl diff -f farm-api.yaml` | [15장](/study/kubernetes/15-kubectl-apply) |
| 받아 줄지만 물어보기 | `kubectl apply -f farm-api.yaml --dry-run=server` | [14장](/study/kubernetes/14-objects-manifests) |
| 넣기 | `kubectl apply -f farm-api.yaml` | [12장](/study/kubernetes/12-first-deploy) |
| 끝날 때까지 기다리기 | `kubectl rollout status deployment/farm-api` | [12장](/study/kubernetes/12-first-deploy) |

`diff`는 다른 것이 있으면 종료 코드 1을 내는데, 실패했다는 뜻이 아니다. `apply`는 여럿을 한 덩어리로 다루지 않으므로 중간에 하나가 거절돼도 앞의 것은 이미 바뀌어 있다. 폴더를 통째로 넣을 때는 `-f 폴더/`로 적는다.

### 파일의 뼈대 만들기

`--dry-run=client -o yaml`을 붙이면 클러스터에 보내지 않고 매니페스트만 찍는다([15장](/study/kubernetes/15-kubectl-apply)). 뒤에 `> 파일`을 붙여 받아 두고, 모자란 칸을 채워 `apply`로 넣는다.

```bash
kubectl create deployment farm-web --image=farm-web:1.0 --replicas=2 --port=80 --dry-run=client -o yaml
kubectl expose deployment farm-api --port=80 --target-port=8080 --dry-run=client -o yaml
kubectl create cronjob field-stats --image=busybox:1.37 --schedule="0 3 * * *" --dry-run=client -o yaml -- date
kubectl create secret generic farm-db --from-literal=password=change-me-please --dry-run=client -o yaml
kubectl create role job-reader --verb=get,list --resource=jobs --dry-run=client -o yaml
kubectl create pdb farm-api --selector=app=farm-api --max-unavailable=1 --dry-run=client -o yaml
```

`create deployment`가 짓는 컨테이너의 이름은 이미지의 이름이다. 본문처럼 `web`이나 `api`로 부르려면 고쳐 적는다. 자원 요청과 프로브는 뼈대에 없으니 직접 넣는다. 시크릿의 뼈대에는 비밀번호가 base64로 적혀 나오므로 그대로 Git에 올리지 않는다([47장](/study/kubernetes/47-supply-chain-secrets)).

### 판 바꾸고 되돌리기

롤아웃을 다루는 명령은 모두 `kubectl rollout`으로 시작하고, 뒤에 `deployment/farm-api`를 붙인다. 데몬셋과 스테이트풀셋에도 듣지만 `pause`와 `resume`만은 디플로이먼트에서만 된다.

| 하고 싶은 것 | `kubectl rollout` 뒤에 | 처음 나온 장 |
|---|---|---|
| 지난 리비전 보기 | `history` | [20장](/study/kubernetes/20-deployment) |
| 바로 앞으로 되돌리기 | `undo` | [12장](/study/kubernetes/12-first-deploy) |
| 번호를 골라 되돌리기 | `undo --to-revision=2` | [20장](/study/kubernetes/20-deployment) |
| 파드를 모두 새로 띄우기 | `restart` | [18장](/study/kubernetes/18-pod-lifecycle) |
| 멈춰 두기, 이어 가기 | `pause`, `resume` | 여기 |

`pause`는 여러 칸을 따로따로 고치면서 롤아웃은 한 번만 하고 싶을 때 쓴다. 멈춰 둔 동안 이미지와 환경 변수를 차례로 바꿔도 파드는 그대로이고, `resume`을 치면 한꺼번에 나간다. 잊고 두면 다음 배포가 아무리 기다려도 나가지 않는다. `undo`는 클러스터만 되돌린다. 파일도 같은 판으로 고쳐 두지 않으면 다음 `apply`가 도로 올린다.

### 급할 때 바로 고치기

파일을 거치지 않고 클러스터를 바로 바꾸는 명령이다. 쓰고 나면 파일에도 되돌려 적는다([15장](/study/kubernetes/15-kubectl-apply)).

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 파드 수 바꾸기 | `kubectl scale deployment/farm-api --replicas=3` | [15장](/study/kubernetes/15-kubectl-apply) |
| 이미지 바꾸기 | `kubectl set image deployment/farm-api api=farm-api:2.0` | [15장](/study/kubernetes/15-kubectl-apply) |
| 환경 변수 바꾸기 | `kubectl set env deployment/farm-api GREETING=안녕` | [15장](/study/kubernetes/15-kubectl-apply) |
| 편집기로 고치기 | `kubectl edit deployment/farm-api` | [15장](/study/kubernetes/15-kubectl-apply) |
| 크론잡을 지금 돌리기 | `kubectl create job stats-now --from=cronjob/field-stats` | [24장](/study/kubernetes/24-job-cronjob) |
| 파드를 떼어 두기 | `kubectl label pod {파드} app=debug --overwrite` | [14장](/study/kubernetes/14-objects-manifests) |

`set image`의 `api`는 컨테이너의 이름이고, 틀리면 `unable to find container named "…"`라는 오류로 끝난다. 환경 변수와 라벨은 `GREETING-`처럼 이름 뒤에 `-`를 붙여 뗀다. 마지막 줄은 고장 난 파드를 남겨 두고 싶을 때 쓴다. 서비스의 요청이 끊기고 빈자리는 새 파드가 채운다.

### 지우기

지우는 명령은 되묻지 않는다. 칠 때마다 `--dry-run=server`나 `--interactive`로 무엇이 지워지는지 먼저 본다.

| 하고 싶은 것 | 명령 | 벌어지는 일 |
|---|---|---|
| 파일에 적힌 것 지우기 | `kubectl delete -f farm-api.yaml` | 그 앱이 멈춘다 |
| 보여 주고 묻게 하기 | `kubectl delete -f farm-api.yaml --interactive` | `y`를 쳐야 지운다 |
| 파드 하나 지우기 | `kubectl delete pod {파드}` | 주인이 있으면 새로 뜬다 |
| 네임스페이스 지우기 | `kubectl delete namespace {이름}` | 안의 것과 데이터까지 사라진다 |
| 기다리지 않고 지우기 | `kubectl delete pod {파드} --force` | 컨테이너가 계속 돌 수 있다 |

`--force`는 노드의 답을 기다리지 않고 장부에서 먼저 지운다. 그래서 목록에서 사라진 뒤에도 노드에서는 아직 돌고 있을 수 있다. 스테이트풀셋의 파드에 쓰면 같은 이름의 데이터베이스 둘이 한 디스크에 쓰는 일이 생길 수 있다([23장](/study/kubernetes/23-statefulset)). `Terminating`에서 멈춘 네임스페이스는 강제로 지우는 대신 무엇이 붙잡고 있는지 본다([14장](/study/kubernetes/14-objects-manifests)).

## 3. 들여다보기

### 로그

파드가 지워지면 로그도 사라진다. 고장 난 파드를 지우거나 되돌리기 전에 `--previous`의 출력부터 파일로 옮긴다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 지금 컨테이너의 로그 | `kubectl logs {파드}` | [12장](/study/kubernetes/12-first-deploy) |
| 앞서 죽은 컨테이너의 로그 | `… --previous` | [18장](/study/kubernetes/18-pod-lifecycle) |
| 마지막 50줄부터 따라가기 | `… -f --tail=50` | [18장](/study/kubernetes/18-pod-lifecycle) |
| 최근 10분 | `… --since=10m` | [56장](/study/kubernetes/56-metrics-logs) |
| 파드 안의 모든 컨테이너 | `… --all-containers --prefix` | [18장](/study/kubernetes/18-pod-lifecycle) |
| 디플로이먼트의 모든 파드 | `kubectl logs deployment/farm-api --all-pods` | [56장](/study/kubernetes/56-metrics-logs) |

`deployment/farm-api`만 적으면 파드 하나를 골라 보여 준다. `-l app=farm-api`로 고르면 여럿이 나오지만 파드마다 마지막 10줄뿐이라, 다 보려면 `--tail=-1`을 붙인다.

### 안에 들어가기와 길 내기

떠 있는 파드 안에서 명령을 돌리거나, 노트북에서 파드로 잠깐 길을 낸다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 명령 하나 돌리기 | `kubectl exec {파드} -- env` | [12장](/study/kubernetes/12-first-deploy) |
| 컨테이너를 골라 돌리기 | `kubectl exec {파드} -c api -- env` | [17장](/study/kubernetes/17-pod) |
| 셸로 들어가기 | `kubectl exec -it {파드} -- sh` | 여기 |
| 노트북에서 길 내기 | `kubectl port-forward service/farm-api 8080:80` | [12장](/study/kubernetes/12-first-deploy) |
| 파일 꺼내기 | `kubectl cp {파드}:/app/app.py ./app.py` | 여기 |

`cp`는 컨테이너 안의 `tar`를 빌려 쓰므로 그것이 없는 이미지에서는 안 되고, `deployment/farm-api`가 아니라 파드의 이름을 적어야 한다. `port-forward`는 서비스의 이름을 적어도 파드 하나로 곧장 이어진다. 답이 와도 서비스가 멀쩡하다는 증거는 아니므로([57장](/study/kubernetes/57-troubleshooting)), 서비스까지 확인하려면 잠깐 쓸 파드를 띄워 안에서 부른다.

```bash
kubectl run tmp --rm -it --restart=Never --image=busybox:1.37 -- sh
```

프롬프트에서 `wget -qO- http://farm-api`를 친다. `--rm`을 붙였으니 나오면 파드가 저절로 지워진다. 여기서 친 말은 컨테이너의 로그에 남으므로 비밀번호를 적지 않는다. 네임스페이스에 `restricted`를 걸어 두었다면([45장](/study/kubernetes/45-pod-security)) 이 파드는 거절된다. 그때는 떠 있는 파드에서 `kubectl exec`로 부른다.

### 도구가 없는 파드

셸이 없는 이미지에는 도구가 든 컨테이너를 붙인다. `debug.yaml`에는 `securityContext.runAsUser`에 앱의 사용자 번호를 적어 둔다. 옵션마다의 까닭은 [57장](/study/kubernetes/57-troubleshooting)에 있다.

```bash
# 떠 있는 파드에 붙이기
kubectl debug -it {파드} --image=busybox:1.37 --target=api --profile=restricted --custom=debug.yaml -- sh
# 뜨자마자 죽는 파드는 사본을 만들어 셸로 띄우기
kubectl debug -it {파드} --copy-to=farm-api-debug --container=api -- sh
# 노드에 들어가기
kubectl debug -it node/saessak-worker --image=busybox:1.37 -- chroot /host sh
```

셋 다 뒤처리가 남는다. 붙인 컨테이너는 떼어 낼 수 없어 파드를 새것으로 바꿔야 하고, 사본과 `node-debugger-…` 파드는 직접 지운다. 셋째는 노드의 root가 되는 명령이다.

### 얼마나 쓰나

지금 쓰는 CPU와 메모리는 metrics-server가 깔려 있어야 나온다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 파드마다 | `kubectl top pods` | [25장](/study/kubernetes/25-requests-limits) |
| 메모리를 많이 쓰는 차례로 | `kubectl top pods -A --sort-by=memory` | 여기 |
| 노드마다 | `kubectl top nodes` | [26장](/study/kubernetes/26-scheduler) |

방금 뜬 파드에는 `metrics not available yet`이라고 나온다. 고장이 아니라 아직 재지 못한 것이다. 노드에 자리가 있는지는 `top`이 아니라 요청의 합으로 보고, 그 값은 `kubectl describe node {노드}`의 `Allocated resources`에 있다.

## 4. 노드와 권한

### 노드

노드에 거는 명령은 내 네임스페이스를 넘어 그 노드의 모든 파드에 미친다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 라벨 붙이기 | `kubectl label node {노드} disk=ssd` | [22장](/study/kubernetes/22-daemonset) |
| 테인트 붙이기 | `kubectl taint node {노드} only=batch:NoSchedule` | [27장](/study/kubernetes/27-taints-spread) |
| 새 파드 막기 | `kubectl cordon {노드}` | [26장](/study/kubernetes/26-scheduler) |
| 막은 것 풀기 | `kubectl uncordon {노드}` | [26장](/study/kubernetes/26-scheduler) |

라벨과 테인트는 끝에 `-`를 붙여 뗀다. 테인트의 `NoSchedule`을 `NoExecute`로 적으면 이미 떠 있는 파드까지 쫓겨난다. 점검하려고 노드를 비울 때는 `drain`을 쓴다([49장](/study/kubernetes/49-upgrade-drain)). 노드를 막는 일까지 함께 하므로 `cordon`을 먼저 칠 필요는 없다. 첫 줄로 누가 쫓겨나고 어떤 앱이 막히는지 본 다음 둘째 줄로 비운다.

```bash
kubectl drain {노드} --ignore-daemonsets --delete-emptydir-data --dry-run=server --timeout=60s
kubectl drain {노드} --ignore-daemonsets --delete-emptydir-data
```

`--delete-emptydir-data`는 `emptyDir`에 든 것을 버려도 좋다는 말이다. `--force`를 더하면 주인이 없는 파드까지 지워지고, 그런 파드는 다시 만들어지지 않는다. 점검이 끝나면 `uncordon`으로 푸는 것을 잊지 않는다. 풀어도 나갔던 파드가 저절로 돌아오지는 않는다.

### 권한

막힌 것이 권한 때문인지는 쳐 보기 전에 물어볼 수 있다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 내가 누구인지 | `kubectl auth whoami` | [43장](/study/kubernetes/43-auth-rbac) |
| 이것을 할 수 있는지 | `kubectl auth can-i delete pods` | [43장](/study/kubernetes/43-auth-rbac) |
| 할 수 있는 일 모두 | `kubectl auth can-i --list` | [43장](/study/kubernetes/43-auth-rbac) |
| 파드에 딸린 것 묻기 | `… create pods --subresource=exec` | [43장](/study/kubernetes/43-auth-rbac) |
| 다른 사람으로 묻기 | `… --as=dev --as-group=farm-developers` | [43장](/study/kubernetes/43-auth-rbac) |
| 한 시간짜리 토큰 만들기 | `kubectl create token job-report` | [44장](/study/kubernetes/44-service-accounts) |

앱의 권한을 물을 때는 `--as=system:serviceaccount:farm:job-report`처럼 긴 이름을 적는다. `no`일 때는 종료 코드가 1이라 스크립트에서도 쓸 수 있다. `yes`라고 해도 다 된다는 뜻은 아니다. 권한 다음의 어드미션에서 막히는 것은 여기에 나오지 않는다([61장](/study/kubernetes/61-multi-tenancy)).

## 5. 접속 설정

### 문맥과 네임스페이스

어느 클러스터에 누구로 가는지는 문맥이 정한다. 기본 네임스페이스도 문맥마다 따로 적히고, `kubectl config set-context --current --namespace=farm`으로 바꾼다([12장](/study/kubernetes/12-first-deploy)).

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 문맥의 목록 | `kubectl config get-contexts` | [15장](/study/kubernetes/15-kubectl-apply) |
| 지금 문맥 | `kubectl config current-context` | [12장](/study/kubernetes/12-first-deploy) |
| 문맥 옮기기 | `kubectl config use-context {문맥}` | [15장](/study/kubernetes/15-kubectl-apply) |
| 이번 명령만 다른 문맥으로 | `kubectl --context={문맥} get pods` | [15장](/study/kubernetes/15-kubectl-apply) |
| 문맥의 이름 바꾸기 | `kubectl config rename-context {옛 이름} {새 이름}` | 여기 |

### KUBECONFIG를 나눠 쓰기

접속 정보를 클러스터마다 다른 파일에 두면 터미널마다 다른 곳을 보게 할 수 있다. `KUBECONFIG`는 그 터미널에서만 듣고, `unset KUBECONFIG`로 되돌린다.

```bash
# 이 터미널은 운영만 본다
export KUBECONFIG=$HOME/.kube/saessak-prod
# 두 파일을 함께 본다. 같은 이름이 있으면 앞의 것을 쓴다
export KUBECONFIG=$HOME/.kube/config:$HOME/.kube/saessak-prod
# 둘을 한 파일로 합친다. 개인 키까지 들어가므로 나만 읽게 만든다
(umask 077; kubectl config view --flatten > $HOME/.kube/merged)
```

### 엉뚱한 클러스터에 치지 않으려면

`use-context`는 파일에 적힌다. 같은 파일을 보는 다른 터미널도 함께 옮겨 가므로, 한 창에서 운영을 보다가 다른 창에서 연습용인 줄 알고 지우는 사고가 여기서 난다. 손이 덜 가는 것부터 적었다.

1. 지금 문맥은 늘 연습용으로 두고 운영에는 `--context`를 적는다([15장](/study/kubernetes/15-kubectl-apply)).
2. 운영의 접속 정보는 다른 파일에 두고, 운영을 볼 창에서만 `KUBECONFIG`로 가리킨다.
3. 지금 문맥을 아예 비운다. `kubectl config unset current-context`를 쳐 두면 `--context`를 빠뜨린 명령은 `localhost:8080`을 두드리다 실패한다.
4. 지울 때 늘 되묻게 한다. kuberc에 한 줄이면 된다([15장](/study/kubernetes/15-kubectl-apply)).
5. 평소에는 읽기만 되는 신분으로 들어간다([43장](/study/kubernetes/43-auth-rbac)).

::: details 자동 완성과 짧은 이름 켜기
```bash
# zsh는 ~/.zshrc에. compdef를 찾을 수 없다고 나오면 첫 줄을 넣는다
autoload -Uz compinit && compinit
source <(kubectl completion zsh)
alias k=kubectl
```

```bash
# bash는 ~/.bashrc에. 마지막 줄이 있어야 k에도 듣는다
source <(kubectl completion bash)
alias k=kubectl
complete -o default -F __start_kubectl k
```
:::

## 6. 도커, 컴포즈, 헬름, Kustomize

### 도커

서버 한 대에서 컨테이너를 다룰 때 쓴다. `web`은 컨테이너의 이름이다.

| 하고 싶은 것 | 명령 | 처음 나온 장 |
|---|---|---|
| 띄우기 | `docker run -d --name web -p 8080:80 nginx:1.29-alpine` | [2장](/study/kubernetes/02-first-container) |
| 멈춘 것까지 보기 | `docker ps -a` | [2장](/study/kubernetes/02-first-container) |
| 로그 따라가기 | `docker logs -f web` | [2장](/study/kubernetes/02-first-container) |
| 셸로 들어가기 | `docker exec -it web sh` | [2장](/study/kubernetes/02-first-container) |
| 멈추고 지우기 | `docker rm -f web` | [2장](/study/kubernetes/02-first-container) |
| 이미지 굽기 | `docker build -t farm-api:1.0 .` | [5장](/study/kubernetes/05-dockerfile) |
| CPU와 메모리 보기 | `docker stats` | 여기 |
| 디스크를 얼마나 쓰는지 | `docker system df` | 여기 |

`docker rm -f`는 앱이 하던 일을 마칠 틈을 주지 않으므로 데이터베이스라면 `docker stop`부터 친다. 뜻밖에 끝난 컨테이너는 `docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' web`으로 종료 코드와, 메모리를 넘겨 죽었는지를 함께 본다([3장](/study/kubernetes/03-namespaces-cgroups)). 디스크가 찼다고 `docker volume prune -a`를 치지는 않는다. 그 순간 아무 컨테이너도 쓰지 않는 볼륨이면 이름을 붙여 둔 데이터베이스까지 지운다([8장](/study/kubernetes/08-volumes)).

### 컴포즈

`compose.yaml`이 있는 폴더에서 친다. 이름은 컨테이너의 것이 아니라 파일에 적은 것을 쓴다. 까닭은 [9장](/study/kubernetes/09-compose)에 있고 `--build`만 여기서 처음 나온다.

| 하고 싶은 것 | 명령 |
|---|---|
| 띄우고 준비될 때까지 기다리기 | `docker compose up -d --wait` |
| 이미지를 다시 굽고 띄우기 | `docker compose up -d --build` |
| 안에서 명령 돌리기 | `docker compose exec farm-db psql -U farm` |
| 변수를 채운 결과 보기 | `docker compose config` |
| 치우기(볼륨은 남는다) | `docker compose down` |
| 데이터까지 지우기 | `docker compose down -v` |

마지막 두 줄은 두 글자 차이인데 `-v`를 붙이면 데이터베이스에 넣은 것이 모두 사라진다.

### 헬름과 Kustomize

까닭은 [53장](/study/kubernetes/53-helm)과 [54장](/study/kubernetes/54-kustomize)에 있고, `helm get values`와 표 아래의 `--install`만 여기서 처음 나온다. Kustomize는 kubectl에 들어 있어 `-f` 대신 `-k`에 폴더를 적는다.

| 하고 싶은 것 | 명령 |
|---|---|
| 만들어질 것 미리 보기 | `helm template farm-api ./farm-api -f values-prod.yaml` |
| 깔린 릴리스의 목록 | `helm list -A` |
| 지금 쓰는 값 보기 | `helm get values farm-api` |
| 지난 리비전 보기 | `helm history farm-api` |
| 번호를 골라 되돌리기 | `helm rollback farm-api 2` |
| 지우기 | `helm uninstall farm-api` |
| 덧씌운 결과만 보기 | `kubectl kustomize overlays/prod` |
| 클러스터와 견주기 | `kubectl diff -k overlays/prod` |
| 넣기 | `kubectl apply -k overlays/prod` |

헬름으로 올릴 때는 클러스터와 견준 다음, 없으면 설치하고 있으면 올리는 한 줄을 쓴다.

```bash
helm template farm-api ./farm-api -f values-prod.yaml | kubectl diff -f -
helm upgrade --install farm-api ./farm-api -f values-prod.yaml --rollback-on-failure --timeout 2m
```

`--rollback-on-failure`가 없으면 파드가 뜨지 않아도 성공으로 끝난다. `helm rollback`에 번호를 빼면 바로 앞 리비전으로 가는데, 그것이 실패한 배포여도 가리지 않는다. 실습에서도 `failed`인 2번으로 되돌아가 없는 이미지가 다시 올라왔다. `helm history`에서 멀쩡하던 번호를 보고 적는다. 지우기 전에는 `helm get manifest farm-api`로 CRD가 들었는지 본다. 들어 있으면 그 종류로 만든 오브젝트까지 모두 사라진다.

`-k`를 `-f`로 잘못 치면 `kustomization.yaml`에서 `apiVersion not set, kind not set`이라는 오류가 난다. 바탕 폴더였다면 다른 파일은 덧씌우지 않은 채로 이미 들어간 뒤이니, 오류만 보고 아무 일도 없었다고 여기지 않는다.

## 7. 손에 익히기

하고 싶은 일을 읽고 명령을 먼저 떠올린 다음 답을 편다. 연습용 클러스터에서 직접 쳐 보면 더 좋다. 12장의 `farm-api`를 다시 띄우면 대부분 따라 할 수 있다. 5번에는 21장의 시크릿이, 6번에는 24장의 크론잡이 있어야 하고, 9번은 읽기만 한다.

::: details 1. `farm-web:1.0`으로 복제본 둘인 디플로이먼트의 매니페스트를 파일로 받아라. 클러스터에는 만들지 않는다
```bash
kubectl create deployment farm-web --image=farm-web:1.0 --replicas=2 --dry-run=client -o yaml > farm-web.yaml
```

`--dry-run=server`로 적으면 서버가 채워 넣은 칸까지 섞여 나와 파일로 쓰기에 나쁘다.
:::

::: details 2. `farm-api`를 2.0으로 바꾸고, 1분 안에 다 바뀌지 않으면 실패로 끝나게 하라
```bash
kubectl set image deployment/farm-api api=farm-api:2.0
kubectl rollout status deployment/farm-api --timeout=60s
```

`=` 앞은 디플로이먼트가 아니라 컨테이너의 이름이다. 끝나면 `farm-api.yaml`의 이미지도 2.0으로 고친다. 그대로 두면 다음 `apply`가 1.0으로 되돌린다.
:::

::: details 3. 모든 네임스페이스에서 되풀이해 죽거나 준비되지 않은 파드를 찾아라
```bash
kubectl get pods -A | awk 'NR==1 || ($4!="Completed" && (split($3,r,"/") && r[1]!=r[2]))'
kubectl get pods -A --sort-by='.status.containerStatuses[0].restartCount' | tail
```

`status.phase!=Running`으로 거르면 `CrashLoopBackOff`가 빠진다. 외우기 어려우면 `kubectl get pods -A`를 치고 `READY`와 `RESTARTS` 두 칸을 눈으로 훑는 편이 틀린 조건보다 낫다.
:::

::: details 4. 파드가 다시 시작했다. 앞서 죽은 컨테이너의 마지막 로그 스무 줄과 종료 코드를 보아라
```bash
kubectl logs {파드} --previous --tail=20
kubectl get pod {파드} -o jsonpath='{.status.containerStatuses[0].lastState.terminated.exitCode}'
```

`kubectl describe pod`의 `Last State`를 읽어도 된다. 둘 다 바로 앞의 한 번만 남아 있으므로 또 죽기 전에 본다.
:::

::: details 5. 시크릿 `farm-db`의 `password`를 원래 글자로 보아라
```bash
kubectl get secret farm-db -o jsonpath='{.data.password}' | base64 -d
```

한 줄로 나온다는 것은 시크릿을 읽을 수 있는 사람이면 누구나 비밀번호를 안다는 뜻이다. base64는 암호화가 아니다([21장](/study/kubernetes/21-configmap-secret)).
:::

::: details 6. 새벽 세 시에 도는 `field-stats`를 지금 한 번 돌리고, 끝나면 로그를 보아라
```bash
kubectl create job stats-now --from=cronjob/field-stats
kubectl wait --for=condition=Complete job/stats-now --timeout=60s
kubectl logs job/stats-now
```

`wait`가 시간을 다 채우고 실패했다면 잡이 실패한 것일 수도 있다. `kubectl get job stats-now`의 `STATUS`를 본다. 손으로 만든 잡은 다 보고 나서 지운다.
:::

::: details 7. 서비스 어카운트 `job-report`가 잡을 보기만 하게 하고, 지우지 못하는 것까지 확인하라
```bash
kubectl create serviceaccount job-report
kubectl create role job-reader --verb=get,list --resource=jobs
kubectl create rolebinding job-report --role=job-reader --serviceaccount=farm:job-report
kubectl auth can-i list jobs --as=system:serviceaccount:farm:job-report      # yes
kubectl auth can-i delete jobs --as=system:serviceaccount:farm:job-report    # no
```

`--serviceaccount`에는 `네임스페이스:이름`을, `--as`에는 `system:serviceaccount:`로 시작하는 긴 이름을 적는다.
:::

::: details 8. 서비스 `farm-api`가 클러스터 안에서 답하는지, 잠깐 쓸 파드로 확인하고 흔적을 남기지 마라
```bash
kubectl run tmp --rm -it --restart=Never --image=busybox:1.37 -- sh
wget -qO- http://farm-api/fields      # 프롬프트가 나오면
exit
```

`kubectl port-forward`로 확인하면 서비스를 거치지 않으므로 셀렉터나 포트를 잘못 적은 것을 놓친다.
:::

::: details 9. 지금 문맥은 `kind-saessak`이다. 그대로 둔 채 `saessak-prod`의 경고 이벤트를 보아라
```bash
kubectl --context=saessak-prod events --types=Warning
```

`use-context`로 옮겨서 보고 돌려놓는 것을 잊으면, 연습용에 치려던 다음 명령이 운영으로 간다.
:::

::: details 10. 내일 `saessak-worker`를 비운다. 누가 쫓겨나고 어떤 앱이 막히는지 아무것도 건드리지 않고 보아라
```bash
kubectl drain saessak-worker --ignore-daemonsets --delete-emptydir-data --dry-run=server --timeout=60s
```

주인 없는 파드가 있으면 `cannot delete Pods that declare no controller`가 나온다. 내일 `--force`를 붙이는 대신 오늘 누가 왜 띄웠는지 알아본다. 어떤 앱이 계속 거절하면 그 앱의 PodDisruptionBudget을 본다([49장](/study/kubernetes/49-upgrade-drain)).
:::

## 다음 챕터

[Spring Boot 앱 올리기](/study/kubernetes/appendix-spring-boot)에서는 이미지의 층, 메모리 한도, 프로브처럼 자바 앱을 쿠버네티스에 올릴 때 따로 챙길 것을 모았다.
