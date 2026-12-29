---
title: "GitOps"
description: "사람이 노트북에서 apply를 치는 대신, 클러스터 쪽에서 Git을 들여다보고 스스로 맞춘다. 짧은 반복문으로 원리를 직접 돌려 본 다음 Argo CD로 옮겨 가고, 비밀값과 이미지의 판과 되돌리기를 정한다."
date: 2026-12-24
tags: [쿠버네티스, GitOps, Argo CD, Flux, 배포, Git]
prev: /study/kubernetes/54-kustomize
next: /study/kubernetes/56-metrics-logs
---

# GitOps

## 면접 질문

::: details Q1. (기본) GitOps란 무엇인가?
클러스터가 어떤 모습이어야 하는지를 Git에 적어 두고, 클러스터 쪽에서 도는 프로그램이 그것을 가져와 계속 맞추는 운영 방식이다. 원칙은 넷이다. 바라는 모습을 적어 둔다, 이력을 남기고 지난 것은 고치지 않는다, 사람이 밀어 넣지 않고 프로그램이 가져온다, 한 번으로 끝내지 않고 계속 맞춘다. 바꾸고 싶으면 클러스터가 아니라 Git을 고친다.
:::

::: details Q2. (기본) CI가 `kubectl apply`를 하는 것과 무엇이 다른가?
방향이 다르다. CI가 밀어 넣으려면 클러스터 밖의 CI가 관리자에 가까운 열쇠를 갖고 있어야 한다. GitOps에서는 클러스터 안의 프로그램이 Git을 읽어 오므로 바깥에 열쇠를 줄 일이 없다. 때도 다르다. CI는 커밋이 있을 때만 움직여서, 그 뒤에 누가 손으로 고친 것은 모른다. GitOps 도구는 쉬지 않고 견주므로 어긋난 것을 알아챈다.
:::

::: details Q3. (기본) Argo CD를 켜 두면 손으로 고친 것이 늘 되돌려지는가?
아니다. 자동 맞추기를 켜도 기본은 Git이 바뀔 때만 맞춘다. 손으로 고친 것까지 되돌리려면 `selfHeal`을, Git에서 지운 오브젝트를 클러스터에서도 지우려면 `prune`을 따로 켠다. 둘 다 기본은 꺼짐이다. 켜지 않았을 때는 `OutOfSync`라고 표시만 해 준다.
:::

::: details Q4. (심화) GitOps에서는 어떻게 되돌리고, 돌아오지 않는 것은 무엇인가?
`git revert`로 앞의 커밋을 뒤집는 커밋을 새로 올린다. 도구가 그것을 가져가 클러스터를 맞춘다. 클러스터에서 `kubectl rollout undo`를 하면 Git과 어긋나 다시 덮인다. 돌아오는 것은 매니페스트뿐이다. 데이터베이스의 내용과 이미 지워진 볼륨의 데이터는 Git에 없으니 백업에서 되살린다.
:::

::: details Q5. (심화) 비밀번호도 Git에 두어야 하는가?
평문으로는 두지 않는다. 길은 둘이다. SOPS 같은 도구로 값을 잠가서 두거나, 바깥의 비밀값 저장소에 두고 Git에는 어디서 가져올지만 적는다. 어느 쪽이든 푸는 일은 되도록 클러스터 안에서 하게 한다. GitOps 도구가 매니페스트를 펼치면서 비밀값을 끼워 넣으면, 펼친 결과를 저장해 두는 곳에 평문이 남기 때문이다.
:::

::: info 학습 목표
- 사람이나 CI가 밀어 넣는 배포와 클러스터가 가져오는 배포를 비교할 수 있다.
- GitOps의 네 원칙을 짧은 반복문의 줄마다 짚어 설명할 수 있다.
- Argo CD에 앱을 등록하는 매니페스트를 읽고, `selfHeal`과 `prune`을 켤지 고를 수 있다.
- 비밀값, 이미지의 판, 저장소를 어떻게 나눌지 정하고 배포를 되돌릴 수 있다.
:::

::: tip 시작하기 전에
[54장](/study/kubernetes/54-kustomize)에서 만든 `deploy/` 폴더를 이어 쓴다. 3절의 반복문은 직접 돌려 본 것이고, 4절부터 나오는 Argo CD와 Flux는 깔지 않고 공식 문서의 모양을 따랐다.
:::

월요일 아침에 보니 운영의 farm-api가 파드 하나로 버티고 있었다. `deploy/`에는 분명히 셋이라고 적혀 있다. 토요일 밤에 누가 줄였다가 잊은 모양인데, 물어도 아는 사람이 없다. 소라가 `kubectl apply -k`로 셋을 되찾자 이번에는 개발자가 놀랐다. 금요일에 올린 인사말이 사라졌다는 것이다. 소라의 노트북에 있던 폴더가 목요일의 것이었다.

## 1. 누가 언제 무엇을 바꿨나

파일로 적어 두었는데도 이런 일이 생긴 까닭은 파일이 여러 벌이어서다. 소라의 노트북에 하나, 개발자의 노트북에 하나 있고, 클러스터는 마지막에 `apply`를 친 사람의 것을 따른다. 53장에서 시험용과 운영용으로 갈라졌던 파일이 이번에는 사람마다 갈라졌다.

먼저 할 일은 폴더를 Git 저장소로 만들어 한 벌로 모으는 것이다. 그러면 누가 언제 왜 바꿨는지가 커밋에 남는다. 하지만 저장소만으로는 모자란다. 커밋하지 않고 `apply`부터 칠 수 있고, 커밋만 하고 `apply`를 잊을 수도 있다. `kubectl scale`은 아예 파일을 거치지 않는다. 저장소는 파일의 이력을 말해 줄 뿐, 지금 클러스터가 그 파일과 같은지는 말해 주지 않는다.

`apply`를 사람 대신 CI에 맡기면 조금 나아진다. 커밋이 올라오면 CI가 저장소의 파일을 클러스터에 밀어 넣으니, 잊거나 옛 파일을 넣을 일은 없다. 그래도 걱정이 둘 남는다.

![CI가 클러스터의 열쇠를 들고 밀어 넣는 방식과, 클러스터 안의 프로그램이 Git에서 가져오는 방식을 견준 그림](/images/study-kubernetes/55-push-pull-light.png)
![CI가 클러스터의 열쇠를 들고 밀어 넣는 방식과, 클러스터 안의 프로그램이 Git에서 가져오는 방식을 견준 그림](/images/study-kubernetes/55-push-pull-dark.png)

하나는 열쇠다. 위쪽에서 CI는 운영을 마음대로 고칠 수 있는 kubeconfig를 쥐고 있다. CI에서 도는 스크립트 하나가 잘못되면 운영까지 뚫린다. 다른 하나는 때다. CI는 커밋이 올라올 때만 움직인다. 토요일 밤에 손으로 줄인 파드는 다음 커밋이 올 때까지 아무도 모른다.

아래쪽은 화살표가 거꾸로다. 클러스터 안에서 도는 프로그램이 Git을 읽어 와서 스스로 맞춘다. 열쇠는 클러스터 밖으로 나가지 않는다. 늘 지켜보고 있으니 토요일 밤의 일도 알아챈다.

## 2. 네 가지 원칙

아래쪽처럼 운영하는 방식을 **GitOps**라고 한다. 여러 회사가 모여 이 말의 뜻을 [네 줄로 정리해](https://github.com/open-gitops/documents/blob/v1.0.0/PRINCIPLES.md) 두었는데, 우리말로 옮기면 이렇다.

1. 적어 둔다. 바라는 모습을 명령이 아니라 선언으로 적는다.
2. 이력을 남긴다. 지난 것은 고치지 않고 새 판을 쌓는다.
3. 가져온다. 사람이 밀어 넣지 않고 프로그램이 스스로 가져온다.
4. 계속 맞춘다. 실제 모습을 지켜보며 적힌 것에 맞춘다.

첫째는 [15장](/study/kubernetes/15-kubectl-apply)부터 하던 일이다. 넷째도 낯설지 않다. [16장](/study/kubernetes/16-controllers)의 온도 조절기, 곧 바라는 것과 실제를 견주어 다르면 고치는 조정 루프다. 디플로이먼트가 파드의 수를 지키듯, 이번에는 클러스터에 올린 앱 전체를 저장소에 적힌 대로 지킨다. 새로 더해진 것은 둘째와 셋째다. 원칙에 Git이라는 말은 없다. 이력이 남고 지난 것이 바뀌지 않는 저장소면 되는데, 모두가 이미 쓰고 있는 것이 Git이다.

흔한 오해가 하나 있다. Git에 올리면 배포되는 것이 GitOps라고들 하는데, 그것만이라면 앞 그림의 위쪽도 그렇다. 가져오는가, 그리고 배포가 끝난 뒤에도 계속 맞추는가가 둘을 가른다.

## 3. 스스로 맞추는 가장 작은 것

도구를 깔기 전에 손으로 만들어 보면 원리가 훤히 보인다. 먼저 `deploy/`를 저장소로 만든다. 회사의 Git 서버 노릇은 옆에 둔 폴더 `deploy.git`이 한다.

```bash
cd deploy
git init -b main
git add .
git commit -m "운영과 시험용 매니페스트를 옮긴다"
git clone --bare . ../deploy.git
git remote add origin ../deploy.git
cd ..
git clone deploy.git agent
```

`deploy`는 소라가 고치는 곳이고, `agent`는 앞으로 돌릴 프로그램이 쓸 사본이다. 프로그램은 열 줄이면 된다. `deploy`와 `agent`가 나란히 보이는 폴더에 적는다.

```bash
# loop.sh
while true; do
  git -C agent pull -q                                        # 가져온다
  if ! kubectl diff -k agent/overlays/prod > /dev/null; then  # 견준다
    echo "$(date +%T) 다르다. 맞춘다 ($(git -C agent rev-parse --short HEAD))"
    kubectl apply -k agent/overlays/prod > /dev/null          # 맞춘다
  fi
  sleep 3
done
```

15장에서 `kubectl diff`는 다른 점이 있으면 종료 코드로 1을 낸다고 했다. 배포 스크립트를 멈춰 세우던 그 성질이 여기서는 쓸모가 된다. 새 창에서 `bash loop.sh`를 돌려 두고, 원래 창에서 클러스터와 저장소를 번갈아 건드려 본다.

클러스터는 비어 있으니 첫 바퀴에서 모두 만들어진다. 이제 토요일 밤의 일을 되풀이한다.

```bash
kubectl scale deployment farm-api --replicas=1
sleep 8
kubectl get deployment farm-api
```

```text
deployment.apps/farm-api scaled

NAME       READY   UP-TO-DATE   AVAILABLE   AGE
farm-api   3/3     3            3           18s
```

셋이 떠 있다. 아무도 되돌리라고 하지 않았다. 다음은 새 판이다. 이번에는 클러스터에 아무것도 시키지 않는다. `overlays/prod/kustomization.yaml`에서 `newTag`를 `"2.0"`으로 고쳐 저장소에 올리기만 한다.

```bash
cd deploy
git commit -am "운영을 2.0으로 올린다"
git push origin main
sleep 9
kubectl get deployment farm-api -o wide
```

```text
…
NAME       READY   UP-TO-DATE   AVAILABLE   AGE   CONTAINERS   IMAGES         SELECTOR
farm-api   3/3     3            3           27s   api          farm-api:2.0   app=farm-api
```

몇 초 만에 2.0이 되었다. 마지막으로 둘을 더 해 본다. `farm-api-pdb.yaml`을 저장소에서 지우고, `kustomization.yaml`에서도 그 줄을 뺀다. 그다음에는 2.0이 말썽이라 치고 앞의 커밋을 뒤집는다.

```bash
git rm overlays/prod/farm-api-pdb.yaml
git commit -am "farm-api의 PDB를 뺀다"
git push origin main
sleep 9
kubectl get pdb

git revert --no-edit HEAD~1      # 2.0으로 올린 커밋을 뒤집는다
git push origin main
sleep 8
kubectl get deployment farm-api -o wide
```

```text
…
NAME       MIN AVAILABLE   MAX UNAVAILABLE   ALLOWED DISRUPTIONS   AGE
farm-api   N/A             1                 1                     36s

…
NAME       READY   UP-TO-DATE   AVAILABLE   AGE   CONTAINERS   IMAGES         SELECTOR
farm-api   3/3     3            3           44s   api          farm-api:1.0   app=farm-api
```

새 창에 찍힌 기록 옆에 그때 한 일을 적어 넣었다.

```text
22:29:54 다르다. 맞춘다 (d177e56)     처음 만들었다
                                      22:30:03 손으로 파드를 하나로 줄였다
22:30:05 다르다. 맞춘다 (d177e56)     2초 만에 셋으로 되돌렸다
                                      22:30:12 2.0을 올렸다
22:30:12 다르다. 맞춘다 (864529b)
                                      22:30:21 PDB를 저장소에서 지웠다
                                      22:30:30 2.0을 뒤집었다
22:30:32 다르다. 맞춘다 (445e61b)     1.0으로 돌아왔다
```

괄호 안은 그때 맞춘 커밋이다. 둘째로 찍힌 줄은 첫 줄과 커밋이 같다. 저장소는 그대로인데 클러스터가 달라져서 움직였다는 뜻이다. CI가 밀어 넣는 방식이었다면 이 줄은 찍히지 않았다.

![반복문이 Git에서 가져와 API 서버와 견주고, 손으로 줄인 파드와 새 커밋을 저마다 다음 바퀴에 맞추는 순서](/images/study-kubernetes/55-loop-light.png)
![반복문이 Git에서 가져와 API 서버와 견주고, 손으로 줄인 파드와 새 커밋을 저마다 다음 바퀴에 맞추는 순서](/images/study-kubernetes/55-loop-dark.png)

1번은 사람이 클러스터를 건드린 것이고 5번은 저장소가 바뀐 것이다. 시작은 다른데 그 뒤의 세 걸음은 똑같다. 반복문은 누가 왜 어긋나게 했는지 묻지 않고, 다르면 저장소 쪽으로 맞춘다.

빈틈도 드러났다. PDB는 저장소에서 지웠는데 클러스터에 남았고, 반복문은 아무 말도 하지 않았다. 54장 끝에서 본 대로 `diff`도 `apply`도 적혀 있는 것만 보기 때문이다. 그 밖에도 모자란 것이 많다. API 서버가 잠깐 답하지 않아도 다르다고 여기고, 새 판이 뜨지 못해도 알리지 않고, 노트북을 덮으면 멈춘다. 이 일을 맡기려면 제대로 만든 도구가 있어야 한다.

`Ctrl+C`로 반복문을 끄고 치운다. 다음 장부터는 다시 `farm-api.yaml`을 쓴다. 이미지가 `farm-api:2.0`인지 보고 넣어 둔다.

```bash
cd ..
kubectl delete -k agent/overlays/prod
kubectl delete pdb farm-api
kubectl apply -f farm-config.yaml -f farm-api.yaml -f farm-api-pdb.yaml
```

## 4. Argo CD로 본 모습

널리 쓰이는 도구는 [Argo CD](https://argo-cd.readthedocs.io/en/stable/)와 [Flux](https://fluxcd.io/)다. 둘 다 클러스터 안에서 도는 컨트롤러이고 하는 일의 뼈대는 `loop.sh`와 같다. 웹 화면이 있어 처음 보기에 좋은 Argo CD로 살펴본다.

깔고 나면 `Application`이라는 종류가 클러스터에 더해진다. 어느 저장소의 어느 폴더를 어느 방에 맞출지 적는 오브젝트다. 반복문에서 `agent/overlays/prod`라고 적었던 것을 이렇게 옮긴다.

```yaml
apiVersion: argoproj.io/v1alpha1
kind: Application
metadata:
  name: farm
  namespace: argocd                 # Argo CD가 사는 방
spec:
  project: default                  # 권한을 나눌 때 쓰는 묶음. 없으면 default
  source:                           # 어디서 가져올까
    repoURL: https://git.saessak.example/farm/deploy.git
    targetRevision: main
    path: overlays/prod
  destination:                      # 어디에 맞출까
    server: https://kubernetes.default.svc
    namespace: farm
```

`server`에 적은 주소는 Argo CD가 도는 바로 그 클러스터다. `path`의 폴더에 `kustomization.yaml`이 있으면 Kustomize로, `Chart.yaml`이 있으면 헬름으로 알아서 펼친다. 헬름 차트도 펼쳐서 넣기만 하므로 `helm list`에는 나오지 않는다.

여기까지만 적으면 Argo CD는 견주기만 한다. 3분마다 Git을 들여다보고, 다르면 화면에 `OutOfSync`라고 표시한 채 사람이 단추를 누르기를 기다린다. 스스로 맞추게 하려면 이어서 적는다.

```yaml
  syncPolicy:
    automated:
      selfHeal: true                # 손으로 고친 것도 되돌린다
      prune: true                   # Git에서 지운 것은 클러스터에서도 지운다
```

`automated`만 적고 아래 두 줄을 빼면 [Git이 바뀔 때만](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/) 맞춘다. 토요일 밤에 줄인 파드는 `OutOfSync`로 보일 뿐 그대로 있고, 저장소에서 지운 PDB도 남는다. 둘 다 기본이 꺼짐이라, 켰다고 믿고 있다가 뒤늦게 알아채기 쉽다.

`prune`은 켜기 전에 한 번 더 생각한다. 폴더 이름을 잘못 고친 커밋 하나로 운영의 오브젝트가 몽땅 지워질 수 있다. 처음에는 끄고 시작해서, 화면이 지울 것을 제대로 짚어 주는지 본 다음에 켠다.

`selfHeal`을 켜면 급할 때의 버릇도 바꿔야 한다. 3분마다 들여다보는 것은 Git이고, 클러스터 쪽은 16장의 컨트롤러처럼 [늘 지켜보고 있다](https://argo-cd.readthedocs.io/en/stable/operator-manual/high_availability/). 그래서 손으로 고친 것은 5초쯤 뒤에 되돌아간다. 새벽에 파드를 늘려야 한다면 `kubectl scale`이 아니라 커밋으로 한다. HPA처럼 클러스터 안에서 고쳐 적는 칸은 Git에 아예 적지 않는다. 적어 두면 HPA가 늘린 것을 Argo CD가 되돌리는 줄다리기가 끝없이 이어진다. [29장](/study/kubernetes/29-hpa)에서 `replicas`를 뺀 까닭과 같다.

### 상태는 둘을 함께 본다

화면에는 앱마다 상태가 둘 나온다. 하나는 Git과 같은지이고, 하나는 잘 도는지다.

| Git과 같은가 | 잘 도는가 | 무슨 일인가 |
|---|---|---|
| `Synced` | `Healthy` | 적힌 대로 잘 돈다 |
| `OutOfSync` | `Healthy` | 누가 손댔거나 아직 맞추지 않았다 |
| `Synced` | `Degraded` | 적힌 대로 넣었는데 뜨지 않는다 |

셋째 줄을 조심한다. 없는 이미지를 적은 커밋을 올리면 Argo CD는 적힌 대로 넣었으니 `Synced`라고 한다. 53장에서 헬름이 `deployed`라고 했던 것과 같은 자리다. 배포가 끝났는지는 `Healthy`까지 보고 말한다.

### 깔기 전에 알아 둘 것

Argo CD를 깔면 파드 일곱 개가 뜬다. 화면이 없어도 되면 [가벼운 구성](https://argo-cd.readthedocs.io/en/stable/operator-manual/core/)이 있다. 그리고 `Application`을 지워도 앱은 남는다. 함께 지우려면 `Application`에 [정해진 finalizer](https://argo-cd.readthedocs.io/en/stable/user-guide/app_deletion/)를 붙여 둔다. finalizer는 [14장](/study/kubernetes/14-objects-manifests)에서 본, 지우기 전에 끝낼 일이 있다는 표시다.

Flux는 같은 일을 오브젝트 둘로 나눈다. `GitRepository`가 저장소를 가져오고 `Kustomization`이 클러스터에 넣는다. 54장의 `kustomization.yaml`과 이름이 비슷하지만 [다른 것](https://fluxcd.io/flux/components/kustomize/kustomizations/)이다. 이쪽은 클러스터에 넣는 Flux의 오브젝트이고, 54장의 것은 덧씌우기를 적은 파일이다. Flux의 본체에는 웹 화면이 없고, 헬름 차트는 펼치는 대신 헬름의 릴리스로 깐다. 화면에서 여러 앱을 보고 싶으면 Argo CD, 화면 없이 매니페스트만으로 굴리고 싶으면 Flux가 손에 맞는다.

## 5. 비밀값과 이미지의 판

바라는 모습을 모두 Git에 적기로 하면 두 가지가 걸린다. 적으면 안 되는 비밀값과, 새 판이 나올 때마다 바뀌는 이미지다.

### 비밀값

`farm-db`의 비밀번호를 그대로 커밋할 수는 없다. 나중에 지워도 이력에 남는다. [47장](/study/kubernetes/47-supply-chain-secrets)에서 새싹농장은 원본을 SOPS로 잠가 Git에 두기로 했다. 잠근 `farm-db-secret.enc.yaml`을 `deploy` 저장소에 함께 두면 되는데, `kustomization.yaml`의 `resources`에는 적지 않는다. 적으면 잠긴 글자가 풀리지 않은 채 비밀번호로 들어간다.

그러면 누가 풀어 넣을까. Flux는 푸는 열쇠를 클러스터에 넣어 두면 [스스로 풀어서](https://fluxcd.io/flux/guides/mozilla-sops/) 넣는다. Argo CD에는 그런 기능이 없다. 매니페스트를 펼칠 때 풀어 주는 플러그인을 붙일 수는 있지만 [공식 문서가 말린다](https://argo-cd.readthedocs.io/en/stable/operator-manual/secret-management/). 펼친 결과를 Argo CD가 캐시에 담아 두므로 거기에 평문이 남는다.

그래서 새싹농장은 시크릿만은 자동으로 맞추지 않는다. 값이 바뀌는 날 소라가 `sops decrypt farm-db-secret.enc.yaml | kubectl apply -f -`로 넣는다. 열쇠를 사람의 노트북에 두는 것보다 클러스터 안에서 풀게 하는 편이 낫지만, 자주 있는 일이 아니라 Argo CD를 쓰는 동안은 이렇게 타협했다. 클라우드로 옮기면 47장에서 정한 대로 External Secrets로 바꾼다. 그때 Git에 두는 것은 어디서 가져올지만 적은 `ExternalSecret`이라 다른 매니페스트와 함께 맞추게 할 수 있다. 값을 채우는 일은 클러스터 안의 오퍼레이터가 한다.

### 이미지의 판

개발자가 farm-api를 고칠 때마다 누군가 `newTag`를 고쳐 커밋해야 한다. 이것은 CI에 맡긴다. 앱의 저장소에 코드가 올라오면 CI가 이미지를 구워 레지스트리에 올리고, `deploy` 저장소의 `newTag`를 고치는 변경 요청(pull request)을 만든다. CI가 받는 열쇠는 레지스트리와 Git의 것뿐이고, 클러스터의 것은 없다.

![앱 저장소의 커밋이 CI를 거쳐 이미지와 deploy 저장소의 변경 요청이 되고, 합치면 Argo CD가 클러스터에 맞추는 흐름](/images/study-kubernetes/55-flow-light.png)
![앱 저장소의 커밋이 CI를 거쳐 이미지와 deploy 저장소의 변경 요청이 되고, 합치면 Argo CD가 클러스터에 맞추는 흐름](/images/study-kubernetes/55-flow-dark.png)

사람이 끼어드는 자리는 가운데의 변경 요청 하나다. 시험용은 CI가 바로 합치게 두고, 운영은 소라가 보고 합친다. 레지스트리를 지켜보다가 새 이미지가 나오면 스스로 커밋하는 도구도 있다. 어느 쪽이든 판을 못 박아 적는다. `latest`라고 적어 두면 이미지가 바뀌어도 Git은 그대로라, 견줄 것도 되돌릴 것도 없다.

## 6. 저장소 나누기와 되돌리기

앱의 코드와 매니페스트를 한 저장소에 두면 처음에는 편하다. 그러다 CI가 `newTag`를 고쳐 커밋하면 그 커밋이 다시 CI를 부르는 고리가 생긴다. 파드 수만 고쳐도 이미지를 새로 굽는다. 그래서 [둘로 나누는 것](https://argo-cd.readthedocs.io/en/stable/user-guide/best_practices/)을 권한다. 코드는 앱마다 저장소 하나, 매니페스트는 `deploy` 하나다.

`deploy` 안에서 시험용과 운영용은 가지(branch)가 아니라 폴더로 나눈다. 가지로 나누면 시험용 가지를 운영 가지에 합칠 때 일부러 다르게 둔 줄까지 함께 넘어온다. 53장의 첫머리에서 겪은, 일부러 다른 줄과 잊은 줄이 섞이는 일이 되풀이된다. 폴더로 나누면 `main` 하나만 보면 되고, 시험용에서 확인한 판을 운영에 올리는 일은 `overlays/prod`의 한 줄을 고치는 커밋이 된다.

저장소에 합칠 수 있는 사람이 곧 운영을 바꿀 수 있는 사람이 된다. 그러니 `main`에는 바로 올리지 못하게 막고, `overlays/prod`를 고치는 요청은 운영 담당이 보게 한다. 대신 사람이 클러스터를 직접 고칠 권한은 거둘 수 있다. 들여다보는 데는 [43장](/study/kubernetes/43-auth-rbac)의 `view`면 넉넉하고, 바꾸는 일은 커밋으로 한다. 누가 왜 바꿨는지도 커밋과 검토에 남는다.

### 되돌리기는 git revert

새 판이 말썽이면 3절에서 한 것처럼 `git revert`를 한다. 이력을 지우지 않고 뒤집는 커밋을 하나 더 쌓는 것이다. 새벽에 급하더라도 `kubectl rollout undo`는 답이 되지 않는다. `selfHeal`이 켜져 있으면 몇 초 뒤에 말썽 난 판이 되돌아온다. Argo CD의 화면에도 되돌리기 단추가 있지만, 자동으로 맞추게 해 둔 앱에서는 [쓸 수 없다](https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/).

되돌아오지 않는 것은 53장과 같다. 2.0이 데이터베이스의 테이블을 고쳤다면 커밋을 뒤집어도 테이블은 그대로다. `prune`이 지운 PVC의 데이터도 커밋을 되살린다고 돌아오지 않는다. Git이 지켜 주는 것은 적어 둔 것이지 담아 둔 것이 아니다. 데이터는 [42장](/study/kubernetes/42-database-on-k8s)의 백업이 맡는다.

클러스터가 통째로 사라진 날에는 이렇게 나눠 둔 것이 고맙다. 새 클러스터에 Argo CD를 깔고 `Application` 하나를 넣으면 `deploy`에 적힌 것이 모두 다시 선다. 소라가 챙길 것은 잠가 둔 시크릿을 풀 열쇠와 데이터베이스의 백업이다.

::: tip 핵심 정리
- GitOps는 바라는 모습을 이력이 남는 저장소에 적어 두고, 클러스터 쪽에서 가져와 계속 맞추는 방식이다. CI가 밀어 넣는 것과는 열쇠가 있는 곳과 지켜보는 때가 다르다.
- `git pull`, `kubectl diff`, `kubectl apply`를 되풀이하는 열 줄이 뼈대다. 저장소에서 지운 오브젝트는 이 방법으로 지워지지 않는다.
- Argo CD의 `selfHeal`과 `prune`은 기본이 꺼짐이다. 켜야 손으로 고친 것을 되돌리고, 저장소에서 지운 것을 지운다.
- `Synced`는 적힌 대로 넣었다는 말이다. 잘 도는지는 `Healthy`로 본다.
- 비밀값은 잠가서 두거나 어디서 가져올지만 적는다. 이미지는 판을 못 박고, CI에는 클러스터의 열쇠를 주지 않는다.
- 되돌릴 때는 `git revert`를 한다. 데이터는 Git으로 돌아오지 않는다.
:::

## 문제로 확인하기

::: quiz 확인
Argo CD에 등록한 앱의 설정이다. 저장소에는 `replicas: 3`이 적혀 있고 HPA는 쓰지 않는다. 밤에 누가 `kubectl scale deployment farm-web --replicas=1`을 쳤다. 아침에 어떤 모습인가?

```yaml
  syncPolicy:
    automated: {}
```

1. 파드는 하나이고 앱은 `OutOfSync`로 보인다
2. 5초쯤 뒤에 셋으로 돌아와 있다
3. 3분 안에 셋으로 돌아와 있다
4. 파드는 하나이고, 저장소의 숫자가 1로 바뀌어 있다

답: 1

`automated`만 적으면 저장소에 새 커밋이 있을 때만 맞춘다. 커밋이 없었으니 어긋났다고 표시만 하고 둔다. 스스로 되돌리게 하려면 `selfHeal: true`를 적는다. 5초는 그때의 이야기다.

3분은 Git을 들여다보는 간격이다. 들여다보아도 새 커밋이 없으면 움직이지 않는다. 저장소를 고치는 것은 언제나 사람이나 CI이고, Argo CD가 클러스터의 값을 Git에 옮겨 적지는 않는다.
:::

::: quiz 확인
새 판을 올리는 커밋을 합친 뒤 Argo CD의 화면에 `Synced`와 `Degraded`가 나란히 보인다. 이때 할 일로 알맞은 것은?

1. 아직 맞추는 중이니 단추를 눌러 다시 맞춘다
2. 커밋이 클러스터에 전해지지 않았으니 저장소의 주소를 확인한다
3. `selfHeal`을 켜서 저절로 고쳐지게 한다
4. 파드가 왜 뜨지 않는지 보고, 급하면 그 커밋을 `git revert`한다

답: 4

`Synced`는 저장소에 적힌 것이 클러스터에 그대로 들어갔다는 뜻이다. 전해지지 않은 것도, 덜 맞춘 것도 아니다. 적힌 것 자체에 문제가 있어 앱이 뜨지 못하고 있다.

`selfHeal`은 클러스터를 저장소에 맞추는 기능이라, 저장소에 적힌 것이 틀렸을 때는 도와주지 못한다. 틀린 것을 열심히 지킬 뿐이다.
:::

::: quiz 확인
`selfHeal`과 `prune`을 모두 켠 앱이 있다. 새 판에서 오류가 나자 당직자가 `kubectl rollout undo deployment/farm-api`를 쳤다. 화면이 잠깐 정상으로 돌아왔다가 곧 다시 오류가 났다. 까닭은 무엇인가?

1. `prune`이 옛 레플리카셋을 지웠다
2. 저장소에는 여전히 새 판이 적혀 있어 도로 맞춰졌다
3. `rollout undo`는 이미지를 되돌리지 못한다
4. 옛 이미지가 레지스트리에서 사라졌다

답: 2

`rollout undo`는 클러스터만 되돌린다. 저장소와 어긋났으므로 Argo CD가 몇 초 뒤에 새 판으로 도로 맞춘다. 잠깐이나마 정상이었으니 되돌리기 자체는 되었고 옛 이미지도 있었다.

GitOps로 운영하는 앱은 저장소에서 되돌린다. 새 판을 올린 커밋을 `git revert`해서 올리면 클러스터가 따라온다.
:::

## 다음 챕터

[지표와 로그](/study/kubernetes/56-metrics-logs)에서는 올려놓은 앱이 잘 지내는지 들여다본다. `kubectl top`의 숫자가 어디서 오는지, 지워진 파드의 로그는 어디로 가는지 따라가 본다.
