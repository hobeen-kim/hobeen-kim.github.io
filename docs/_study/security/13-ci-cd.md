---
title: "빌드와 배포가 뚫릴 때"
description: "보안 점검 도구가 비밀값을 훔치는 통로가 된 사고를 따라가며, 빌드가 쥔 권한을 나누고 남의 액션을 고정하고 키 없이 배포하는 법을 GitHub Actions 설정으로 익힌다."
date: 2026-12-22
tags: [보안, CI/CD, GitHub Actions, 공급망]
prev: /study/security/12-dependency-supply-chain
next: /study/security/14-cloud-misconfiguration
---

# 빌드와 배포가 뚫릴 때

::: info 학습 목표
- 빌드에 들인 도구가 뚫렸을 때 무엇을 잃는지, 빌드가 쥔 권한으로 설명할 수 있다.
- 태그, 커밋 해시, 잠금 파일이 저마다 막는 것과 막지 못하는 것을 비교할 수 있다.
- 바깥 사람의 코드나 글이 비밀값과 만나는 자리를 워크플로에서 찾아 고칠 수 있다.
- AWS 키를 저장소에 두지 않고 배포하면서, 그 역할을 받을 수 있는 저장소와 브랜치를 좁힐 수 있다.
:::

12장에서는 남이 만든 코드가 우리 제품에 섞여 들어왔다. 이번에는 그 코드를 모아 제품으로 만드는 자리를 본다. 새싹농장의 개발자가 코드를 올리면 어딘가의 서버에서 시험이 돌고, 컨테이너 이미지가 만들어지고, 운영 환경에 올라간다. 시험과 배포를 이렇게 사람 손 없이 이어 둔 것을 **CI/CD**(지속적 통합과 배포)라고 부른다. 이 장에서는 그 한 바퀴를 줄여서 빌드라고 하겠다.

빌드는 밤새 혼자 일하는 직원과 비슷하다. 지켜보는 사람은 없는데 모든 방의 열쇠를 쥐고 있다. 소스코드를 읽고, 이미지를 올리고, 운영 환경을 바꾸려면 그 열쇠가 다 필요하기 때문이다. 이 장의 사고는 모두 이 직원의 열쇠 꾸러미를 노렸다.

## 1. 보안 도구가 비밀값을 훔쳤다

Trivy는 컨테이너 이미지와 코드를 훑어 알려진 취약점을 찾아 주는 오픈소스 도구다. 빌드에 넣어 두면 코드를 올릴 때마다 저절로 점검해 준다. 보안을 챙기려고 들이는 도구다.

2026년 3월 19일, 이 도구를 GitHub의 빌드에 붙여 주는 부품 `trivy-action`에서 이상한 일이 일어났다. 판마다 하나씩 붙은 이름표(태그) 77개 가운데 [76개가 한꺼번에 공격자의 코드를 가리키게](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23) 된 것이다. 빌드에 `0.28.0`이라고 적어 둔 곳은 여전히 `0.28.0`을 불렀지만 받아 온 것은 다른 코드였다. 이 코드는 빌드 서버에 있던 비밀값을 모아 밖으로 보낸 다음, 원래 하던 점검을 그대로 마쳤다. 점검 결과가 [평소처럼 나왔으니](https://www.aquasec.com/blog/trivy-supply-chain-attack-what-you-need-to-know/) 쓰는 쪽에서는 이상한 것을 볼 수 없었다.

어떻게 남의 이름표를 옮길 수 있었을까? 시작은 3주쯤 앞선 2월 말이다. Trivy 프로젝트의 빌드 설정에 실수가 하나 있었고, 그 틈으로 권한이 큰 토큰이 새어 나갔다. 프로젝트는 3월 1일에 이 일을 알리고 비밀값을 바꿨다. 다만 바꾸는 데 며칠이 걸렸고, 그동안 옛 값 가운데 일부가 아직 통했다. 공격자가 그 값으로 새로 넣은 값까지 가져갔을 수 있다고 [프로젝트의 공지](https://github.com/aquasecurity/trivy/security/advisories/GHSA-69fq-xp46-6x23)는 적었다. 하나를 바꾸고, 서비스가 멀쩡한지 보고, 다음 것으로 넘어가는 것은 누가 보아도 조심스러운 방법이다. 이번에는 그 조심스러움이 틈이 됐다. [8장](/study/security/08-secrets-and-leftover-access)에서 새어 나간 비밀값은 한꺼번에 끊으라고 한 까닭이 여기에 있다.

3월 19일에 돌아온 공격자는 배포를 맡은 봇 계정을 썼다. 이름표를 옮기고 Trivy의 악성 판도 하나 올렸다. 프로젝트는 세 시간쯤 만에 악성 판을 내렸지만, 옮겨진 이름표를 모두 치우기까지는 12시간쯤 걸렸다. 사흘 뒤에는 공격자가 또 들어와 도커 이미지까지 올렸다. 한 번 넘어간 권한을 남김없이 거두는 일이 그만큼 어렵다.

![Trivy 사고의 다섯 단계와 단계마다 끊을 수 있던 자리](/images/study-security/13-trivy-chain-light.png)
![Trivy 사고의 다섯 단계와 단계마다 끊을 수 있던 자리](/images/study-security/13-trivy-chain-dark.png)

앞의 세 고리는 Trivy에서 일어난 일이고, 뒤의 두 고리는 Trivy를 쓰던 곳에서 일어난 일이다. 여러 AI 모델을 같은 방법으로 부르게 해 주는 도구 LiteLLM도 빌드에서 Trivy로 점검하고 있었다. 거기서 [배포 토큰이 새어 나갔고](https://blog.pypi.org/posts/2026-04-02-incident-report-litellm-telnyx-supply-chain-attack/), 닷새 뒤 LiteLLM의 악성 판이 올라왔다. 이 이야기는 [26장](/study/security/26-model-supply-chain)에서 이어진다.

### 점검 도구에게 배포 토큰이 필요했을까

이 사고에서 "Trivy를 쓰지 말자"만 배우면 다음 도구가 뚫린 날 같은 일을 겪는다. 어떤 도구든 언젠가 뚫릴 수 있으니, 물어야 할 것은 그날 우리 빌드에서 무엇이 새느냐다. 점검 도구가 하는 일은 파일을 읽고 목록을 뽑는 것이다. 비밀값은 하나도 필요 없다. 그런데 점검과 배포를 한자리에 두면, 배포에 쓸 토큰이 점검 도구의 손이 닿는 곳에 놓인다.

새싹농장의 빌드도 처음에는 그랬다. GitHub에서는 빌드가 할 일을 저장소 안의 YAML 파일에 적는다. 이 파일을 워크플로(workflow)라고 하고, 그 안에서 할 일을 묶는 단위를 작업(job)이라고 한다. 새싹농장은 시험, 점검, 이미지 올리기를 작업 하나에 차례로 적어 두었다. 한 작업에 든 것들은 같은 컴퓨터에서 돌고, 그 작업에 쓸 비밀값은 시작할 때 한꺼번에 건너온다. 맨 끝에 이미지를 올릴 때만 쓰는 값도 처음부터 메모리에 있으니, 점검하는 단계에 섞여 든 코드가 꺼내 갈 수 있다.

GitHub이 빌려주는 서버를 쓰면 작업마다 새 가상 머신이 뜬다. 그래서 작업을 둘로 나누고 권한도 따로 주었다. 작업마다 하는 일은 빼고 권한만 보면 이렇다.

```yaml
permissions: {}          # 맨 위에서는 아무 권한도 주지 않는다

jobs:
  check:                 # 시험과 점검. 코드를 읽기만 한다
    runs-on: ubuntu-latest
    permissions:
      contents: read

  image:                 # 이미지 올리기. AWS에 들어갈 수 있는 작업은 이것뿐이다
    needs: check
    runs-on: ubuntu-latest
    permissions:
      contents: read
      id-token: write    # 4절에서 쓴다
```

`permissions`는 GitHub이 작업에 쥐여 주는 토큰의 권한이다. 작업이 돌 때마다 GitHub은 그 저장소를 다룰 수 있는 임시 토큰을 하나 만들어 준다. 권한을 적지 않으면 [저장소의 기본값](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/enabling-features-for-your-repository/managing-github-actions-settings-for-a-repository)을 따르는데, 만든 지 오래된 조직과 저장소에서는 그 기본값이 쓰기일 수 있다. 맨 위에서 비워 두고 작업마다 필요한 것만 적으면 새 작업을 더할 때도 권한 없이 시작한다. 저장소에 등록해 둔 비밀값도 이름을 적은 작업에만 건너간다. 이제 `check` 작업의 도구가 뚫려도 거기서 샐 수 있는 것은 소스코드까지다.

## 2. 태그는 옮겨질 수 있다

이름표가 한꺼번에 76개나 옮겨졌다는 말이 이상하게 들릴 수 있다. 판 번호는 한 번 정하면 그대로인 것 아닌가? GitHub이 직접 만드는 부품으로 확인해 보았다. 코드를 내려받아 주는 `actions/checkout`의 이름표가 지금 어느 커밋을 가리키는지 물었다.

```bash
$ git ls-remote --tags https://github.com/actions/checkout 'refs/tags/v7*'
3d3c42e5aac5ba805825da76410c181273ba90b1  refs/tags/v7
9c091bb21b7c1c1d1991bb908d89e4e9dddfe3e0  refs/tags/v7.0.0
3d3c42e5aac5ba805825da76410c181273ba90b1  refs/tags/v7.0.1
```

`v7`은 지금 7.0.1과 같은 커밋을 가리킨다. 새 판이 나올 때마다 이름표를 옮겨 달아 두면, `v7`이라고만 적은 사람도 고친 판을 저절로 받는다. 태그를 옮기는 일은 원래 쓰는 사람을 편하게 하려는 것이다.

워크플로에서 이렇게 가져다 쓰는 부품을 **액션**(action)이라고 하고, `uses: actions/checkout@v7`의 `@` 뒤에 적는 것이 태그다. 태그는 커밋에 붙인 이름일 뿐이라서, 그 저장소에 쓸 수 있는 사람은 언제든 다른 커밋으로 옮길 수 있다. 고친 판으로 옮기는 것과 나쁜 판으로 옮기는 것이 똑같은 동작이다. 한 해 전인 2025년 3월에도 널리 쓰이던 액션 `tj-actions/changed-files`의 태그가 [같은 방법으로 옮겨졌다](https://www.cisa.gov/news-events/alerts/2025/03/18/supply-chain-compromise-third-party-tj-actionschanged-files-cve-2025-30066-and-reviewdogaction).

### 커밋 해시로 적는다

막는 방법은 이름표 대신 커밋을 직접 적는 것이다. 커밋의 해시는 내용에서 계산한 값이라([4장](/study/security/04-hash-encryption-signature)) 내용이 달라지면 값도 달라진다. 남이 태그를 어디로 옮기든 우리 빌드는 적어 둔 그 커밋을 부른다. 뒤의 주석은 사람이 알아보려고 붙인다. 해시를 옮겨 적을 때는 그 커밋이 [원래 저장소의 것인지](https://docs.github.com/en/actions/reference/security/secure-use) 본다. 남이 사본(포크)에 올린 커밋도 원래 저장소의 이름으로 불리기 때문이다. GitHub에서 그 커밋을 열면 어느 브랜치와 태그에 들어 있는지 나온다. 아무것도 나오지 않는 커밋은 쓰지 않는다.

```yaml
- uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
```

Trivy 사고에서도 이렇게 적어 둔 곳은 태그가 옮겨져도 무사했다. 그런데 예외가 있었다. `trivy-action`은 돌면서 `setup-trivy`라는 다른 액션을 부르는데, 그쪽의 태그도 함께 옮겨졌다. 2025년 4월 9일 전의 `trivy-action`은 이 액션을 태그로 불렀다. 그래서 그때의 커밋에 고정해 둔 곳은 부른 액션은 멀쩡했지만 그 액션이 안에서 부른 것이 악성이었다. 아래 그림의 가운데 줄이다.

![태그, 커밋 해시, 잠금 파일로 액션을 불렀을 때 바깥 액션과 안쪽 액션이 각각 어느 커밋으로 도는지 견준 그림](/images/study-security/13-tag-moves-light.png)
![태그, 커밋 해시, 잠금 파일로 액션을 불렀을 때 바깥 액션과 안쪽 액션이 각각 어느 커밋으로 도는지 견준 그림](/images/study-security/13-tag-moves-dark.png)

### 안쪽 액션까지 잠근다

셋째 줄이 이 빈틈을 메우는 방법이다. 2026년 10월에 정식이 된 [잠금 파일](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles)은 패키지 관리자의 잠금 파일처럼, 워크플로가 부르는 액션과 그 액션이 안에서 부르는 액션을 모두 커밋으로 적어 둔다. GitHub의 명령줄 도구에 확장을 하나 깔고 저장소의 맨 위에서 돌린다.

```bash
gh extension install github/gh-actions-lock
gh actions-lock
```

그러면 `.github/workflows/actions.lock`이 생기고, 액션마다 다음과 같은 칸이 하나씩 들어간다. GitHub 문서의 예시를 `checkout`에 맞춰 옮긴 것이다.

```yaml
dependencies:
  'actions/checkout@v7.0.1':
    ref: 'v7.0.1'
    commit: 'sha1-3d3c42e5aac5ba805825da76410c181273ba90b1'
    owner_id: 44036562
    repo_id: 197814629
```

이 파일을 커밋해 두면 워크플로에는 `@v7.0.1`처럼 읽기 쉬운 이름을 그대로 두어도 잠긴 커밋만 돈다. 아래 두 번호는 주인과 저장소에 하나씩 매겨진 번호라서, 이름은 같은데 주인이 바뀐 저장소를 걸러 낸다.

태그가 옮겨지면 어떻게 될까? 돌리기 전에 GitHub은 잠긴 커밋이 그 태그의 이력에 [아직 있는지 확인한다](https://docs.github.com/en/actions/concepts/security/workflow-dependency-lockfiles). 다음 판으로 옮겨 간 태그라면 이력에 남아 있으니 잠긴 커밋이 그대로 돈다. 이력에 없으면 거절하고 빌드를 멈춘다. 엉뚱한 커밋으로 옮겨졌거나, 처음부터 남의 포크에만 있던 커밋이라는 뜻이다. 어느 쪽이든 옮겨진 판이 도는 일은 없다.

새 판으로 올리는 일은 Dependabot에게 맡긴다. 액션의 판을 올리자는 PR(pull request, 고친 코드를 합쳐 달라는 요청)을 보낼 때 잠금 파일의 칸도 함께 고쳐 준다. 따로 정하지 않아도 [나온 지 사흘이 지난 판](https://blog.github.com/changelog/2026-07-14-dependabot-version-updates-introduce-default-package-cooldown/)만 제안하므로, 세 시간쯤 떠 있다 사라진 Trivy의 악성 판 같은 것은 제안되기 전에 지나갔을 것이다(추론).

세 방법이 막는 것을 견주면 이렇다.

| 적는 법 | 남이 태그를 옮기면 | 안쪽 액션이 태그로 적혀 있으면 |
|---|---|---|
| `@v7` 같은 태그 | 따라간다 | 따라간다 |
| 커밋 해시 | 그대로다 | 따라간다 |
| 잠금 파일 | 그대로이거나 멈춘다 | 그대로이거나 멈춘다 |

하나만 고른다면 잠금 파일이다. GitHub도 이것을 두었다면 해시로 적지 않아도 된다고 안내한다. 이 장의 예제는 잠금 파일이 없는 저장소에서도 통하도록 해시로 적었다.

셋 다 막지 못하는 것도 있다. 고정은 어제 본 그 코드가 오늘도 돌게 할 뿐, 그 코드가 착한지는 말해 주지 않는다. 이미 나쁜 판을 적으면 나쁜 판이 고정된다. 돌면서 인터넷에서 새로 내려받는 것도 고정되지 않는다. 액션은 고정했지만 `version: latest`라고 적어 도구를 늘 최신판으로 받던 곳은 Trivy 사고 때 악성 판을 받았다. 그래서 고정과 함께 1절처럼 권한도 줄인다. 고정은 뚫릴 일을 줄이고, 권한은 뚫렸을 때 잃는 것을 줄인다.

만드는 쪽에서 막는 방법도 있다. 1절의 이름표 77개 가운데 끝까지 옮겨지지 않은 하나는, 한 번 내면 태그와 파일을 바꿀 수 없는 [불변 릴리스](https://blog.github.com/changelog/2025-10-28-immutable-releases-are-now-generally-available/)로 낸 판이었다고 공지는 적었다. 남에게 내주는 액션이나 라이브러리가 있다면 켜 둘 만하다.

## 3. 바깥 사람의 코드가 비밀값과 만날 때

지금까지는 우리가 불러온 코드가 문제였다. 이번에는 부르지 않았는데 찾아오는 코드다.

새싹농장이 밭 기록을 엑셀 파일로 바꿔 주는 작은 라이브러리를 공개 저장소로 내놓았다고 하자. 누구나 고친 코드를 PR로 보내올 수 있다. PR이 오면 시험을 돌리고 결과를 댓글로 달아 주고 싶어서, `pull_request`라는 이벤트에 워크플로를 걸었다. 그런데 시험은 도는데 댓글이 달리지 않는다. GitHub이 일부러 막은 것이다. 바깥 사람이 쓴 코드를 돌리는 자리라서 [비밀값을 주지 않고 토큰도 읽기만 되게 한다](https://docs.github.com/en/actions/reference/security/securely-using-pull_request_target).

방법을 찾던 개발자는 `pull_request_target`을 발견한다. 이 이벤트로 돌면 우리 저장소의 비밀값과 쓰기 토큰을 받으므로 댓글이 달린다. 대신 PR의 코드가 아니라 우리 기본 브랜치의 코드를 내려받는다. 시험하려는 것은 PR의 코드이니, 그쪽을 내려받도록 한 줄을 더 적었다.

```yaml
# 고치기 전
on: pull_request_target                                     # (1)

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}    # (2)
      - run: |
          echo "검사하는 PR: ${{ github.event.pull_request.title }}"
          ./gradlew test                                    # (3)
```

한 줄씩 보면 저마다 까닭이 있다. 그런데 셋이 모이면 우리 비밀값과 쓰기 토큰을 쥔 작업이(1) 바깥 사람의 코드를 내려받아(2) 실행하게 된다(3). `./gradlew test`는 PR에 든 빌드 파일을 그대로 돌린다. 누구든 PR 하나만 보내면 우리 권한으로 자기 코드를 돌릴 수 있고, 우리가 그 PR을 읽거나 합칠 때까지 기다릴 필요도 없다.

웹 분석 도구를 만드는 PostHog가 2025년 11월에 [이렇게 당했다](https://posthog.com/blog/nov-24-shai-hulud-attack-post-mortem). 바깥 사람의 PR에도 리뷰어가 저절로 붙게 하려던 변경이었고, 고친 사람도 검토한 사람도 안전하다고 알고 있었다.

### 제목도 명령이 된다

PR의 코드를 내려받지 않으면 괜찮을까? 위의 파일에는 문제가 하나 더 있다. 제목을 찍는 줄이다. GitHub은 스크립트를 셸에 넘기기 전에 `${{ }}` 자리를 값으로 바꿔 끼운다. 그래서 제목은 셸이 읽는 명령의 일부가 된다. 누군가 화면 크기를 적느라 `7" 태블릿에서 줄이 밀리는 문제`라는 제목으로 PR을 보냈다고 하자. 끼워진 뒤의 두 줄을 스크립트로 옮겨 돌려 보았다.

```bash
$ cat step.sh
echo "검사하는 PR: 7" 태블릿에서 줄이 밀리는 문제"
./gradlew test

$ bash -e step.sh
step.sh: line 1: unexpected EOF while looking for matching `"'
```

시험은 돌지도 못하고 문법 오류로 멈췄다. 제목 속의 따옴표를 셸이 글자가 아니라 문법으로 읽은 것이다. 착한 제목이 명령을 망가뜨릴 수 있다면, 작정하고 쓴 제목은 명령을 하나 더 넣을 수 있다. [10장](/study/security/10-injection-rce)에서 본, 값과 명령이 섞이는 문제가 빌드에서도 똑같이 일어난다.

12장에 나온 Nx는 그 사고보다 아홉 달 앞선 2025년 8월에 이 자리로 뚫린 적이 있다. PR의 제목이 형식에 맞는지 보는 작업이었다. 그 작업에는 npm에 올릴 토큰이 없었다. 하지만 저장소의 기본값이 읽기와 쓰기여서, 공격자는 작업이 받은 토큰으로 배포 작업을 대신 돌렸고 거기에 있던 npm 토큰을 [빼냈다](https://nx.dev/blog/s1ngularity-postmortem). GitHub은 2023년에 새 저장소의 기본값을 읽기로 바꿨지만 전에 만든 저장소는 그대로 두었고, Nx의 저장소가 그런 곳이었다. 1절처럼 워크플로에 `permissions`를 적어 두면 저장소의 기본값이 무엇이든 상관없다.

### 만나지 않게 나눈다

고치는 원칙은 하나다. 바깥의 코드를 돌리는 작업에는 비밀값을 주지 않고, 비밀값이 있는 작업은 바깥의 코드를 돌리지 않는다.

![PR의 코드와 비밀값이 한 작업에서 만나는 경우와 만나지 않는 두 경우](/images/study-security/13-code-meets-secret-light.png)
![PR의 코드와 비밀값이 한 작업에서 만나는 경우와 만나지 않는 두 경우](/images/study-security/13-code-meets-secret-dark.png)

가운데 줄이 고치기 전의 파일이다. 이것을 윗줄과 아랫줄의 두 작업으로 나눈다. 시험을 돌리는 윗줄은 이렇게 된다.

```yaml
# 고친 뒤
on: pull_request

permissions:
  contents: read

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - env:
          TITLE: ${{ github.event.pull_request.title }}
        run: |
          echo "검사하는 PR: $TITLE"
          ./gradlew test
```

이벤트를 `pull_request`로 되돌렸으니 비밀값이 없는 자리에서 돈다. 제목은 환경 변수로 넘겼다. 그러면 셸은 명령을 먼저 읽은 다음 그 자리에 값을 채우므로, 제목에 무엇이 들어 있든 글자로만 다룬다. 앞의 태블릿 제목을 이렇게 넘겼더니 따옴표까지 그대로 찍혔다. `persist-credentials: false`는 코드를 내려받을 때 쓴 토큰을 컴퓨터에 남기지 않게 한다.

댓글을 다는 아랫줄은 다른 워크플로로 떼어 낸다. [`workflow_run`](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#workflow_run)이라는 이벤트에 걸면 앞의 시험이 끝난 다음에 돌고, 시험 쪽에는 주지 않은 쓰기 토큰도 받는다. 시험이 통과했는지만 읽어 댓글을 달고 PR의 코드는 내려받지 않으니, 바깥의 코드와 쓰기 토큰은 여전히 만나지 않는다.

나눠 둔 작업을 캐시가 다시 이어 버리기도 한다. 빌드는 내려받은 라이브러리를 캐시에 넣어 두었다가 다음번에 그대로 꺼내 쓴다. [12장](/study/security/12-dependency-supply-chain)의 TanStack 사고에서는 바깥 PR로 돈 작업이 공용 캐시에 넣어 둔 파일을, 나중에 배포 작업이 제 것인 줄 알고 꺼내 썼다. 바깥의 코드와 배포할 권한이 거기서 만났다. 그래서 새싹농장은 배포하는 작업에서 캐시를 쓰지 않는다.

### GitHub이 막아 준 것과 남은 것

비슷한 사고가 되풀이되자 GitHub도 기본값을 바꿔 왔다. 2026년 6월부터는 믿을 수 없는 이벤트로 돈 작업이 [공용 캐시에 쓰지 못한다](https://blog.github.com/changelog/2026-06-26-read-only-actions-cache-for-untrusted-triggers/). 같은 달에 나온 `checkout` 7판은 `pull_request_target`에서 [바깥 PR의 코드를 내려받기를 거부하고](https://blog.github.com/changelog/2026-06-18-safer-pull_request_target-defaults-for-github-actions-checkout/), 이 변경은 옛 판에도 들어갔다. 12월 2일부터는 공개 저장소에서 `pull_request_target` 자체가 [기본으로 막힌다](https://blog.github.com/changelog/2026-12-02-github-actions-will-block-pull-request-target-by-default-in-affected-public-repo/). 위의 고치기 전 파일은 공개 저장소에서 이제 돌지 않고, `workflow_run`으로 떼어 낸 쪽은 그대로 돈다. PR에 라벨을 붙이는 일처럼 `pull_request_target`을 안전하게 쓰던 파일도 함께 막히니, 그런 것은 하나씩 골라 허락하는 규칙을 만든다.

그래도 우리 파일을 직접 열어 봐야 하는 까닭이 셋 있다.

- 비공개 저장소에서는 이 이벤트가 막히지 않는다.
- `git fetch`로 직접 내려받으면 `checkout`의 검사를 비켜 간다.
- 해시로 고정해 둔 `checkout`은 저절로 새 판이 되지 않는다. 고정한 지 오래된 곳에는 이 보호가 아직 없다.

마지막 것은 고정의 대가다. 나쁜 변경과 함께 좋은 변경도 막히므로, 고정했다면 새 판으로 올리는 일까지 맡을 사람이나 도구가 있어야 한다. 2절에서 Dependabot을 함께 켠 까닭이다.

빌드를 돌리는 서버도 가려 쓴다. 우리 서버를 빌드 서버로 붙여 두면 바깥 사람의 코드가 우리 망 안에서 돌게 된다. GitHub은 공개 저장소에서는 [거의 언제나 피하라고](https://docs.github.com/en/actions/reference/security/secure-use) 한다.

## 4. 키 없이 배포하기

1절에서 배포에 쓸 권한을 `image` 작업에만 주었다. 그 작업은 AWS에 이미지를 올려야 한다. 예전의 새싹농장은 AWS의 접속키를 만들어 저장소의 비밀값에 넣어 두었다. 이 키는 지울 때까지 통한다. 1절 같은 일이 한 번 일어나면 공격자는 빌드가 끝난 뒤에도 몇 달이고 그 키를 쓸 수 있다.

키를 두지 않는 방법이 있다. 작업이 돌 때마다 GitHub이 "이것은 새싹농장의 farm-api 저장소, main 브랜치에서 도는 작업이다"라고 적고 서명한 신분증을 내준다. 작업은 이 신분증을 AWS에 보이고, AWS는 서명과 적힌 내용을 확인한 뒤 한 시간짜리 자격 증명을 내준다. 신분증의 형식이 OAuth 스터디에서 다룬 [OIDC](/study/oauth/11-why-oidc)라서, 이 방식을 흔히 OIDC로 배포한다고 말한다.

![배포 작업이 GitHub에서 신분증을 받아 AWS의 한 시간짜리 자격 증명으로 바꾸고 이미지를 올리는 순서](/images/study-security/13-oidc-flow-light.png)
![배포 작업이 GitHub에서 신분증을 받아 AWS의 한 시간짜리 자격 증명으로 바꾸고 이미지를 올리는 순서](/images/study-security/13-oidc-flow-dark.png)

워크플로에서는 AWS가 만든 액션이 1번부터 5번까지를 대신해 준다. `image` 작업의 할 일을 채우면 이렇다.

```yaml
    permissions:
      contents: read
      id-token: write
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: aws-actions/configure-aws-credentials@789683517d297d8e6dae7a179e3ab5483a61a739 # v6.3.3
        with:
          role-to-assume: arn:aws:iam::111122223333:role/farm-deploy
          aws-region: ap-northeast-2
      - run: ./deploy/push-image.sh
```

`id-token: write`는 이름과 달리 무언가를 쓰는 권한이 아니다. 신분증을 발급받아도 된다는 허락이다. `role-to-assume`에는 받고 싶은 역할의 이름을 적는다. 역할은 AWS에서 권한을 담아 두고 필요할 때 빌려 입는 옷 같은 것인데, 무엇을 담을지는 [14장](/study/security/14-cloud-misconfiguration)에서 정한다. 여기서는 누가 이 옷을 빌릴 수 있는지만 정한다.

### 누가 이 역할을 받을 수 있나

그림의 4번에서 AWS가 확인할 조건은 우리가 적는다. 역할마다 붙는 이 조건을 신뢰 정책이라고 한다. 새싹농장은 Terraform으로 이렇게 적었다.

```hcl
# GitHub이 서명한 신분증을 믿겠다고 등록한다
resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]
}

# 이 역할을 받을 수 있는 작업
data "aws_iam_policy_document" "deploy_trust" {
  statement {
    actions = ["sts:AssumeRoleWithWebIdentity"]

    principals {
      type        = "Federated"
      identifiers = [aws_iam_openid_connect_provider.github.arn]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:aud"
      values   = ["sts.amazonaws.com"]
    }

    condition {
      test     = "StringEquals"
      variable = "token.actions.githubusercontent.com:sub"
      values   = ["repo:saessak-farm@123456/farm-api@456789:ref:refs/heads/main"]
    }
  }
}
```

`sts:AssumeRoleWithWebIdentity`는 신분증을 내고 역할을 받아 가는 동작의 이름이고, `principals`에는 그 신분증을 내준 곳을 적는다. 그 아래 둘이 조건이다. `aud`는 이 신분증이 AWS에 보이려고 만든 것인지를 본다. 누구의 작업인지는 `sub`가 가린다. GitHub을 쓰는 세상의 모든 저장소가 같은 발급처에서 신분증을 받으므로, `sub`를 적지 않으면 남의 저장소도 우리 역할을 받을 수 있다. 워낙 위험한 실수라서 지금은 AWS가 `sub`를 보지 않는 신뢰 정책으로 [역할을 만들거나 고치는 것을 거절한다](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_providers_oidc_secure-by-default.html). 다만 전에 만들어 둔 역할은 검사하지 않으니 직접 열어 봐야 한다.

### 우리 저장소의 `sub`는 어느 모양인가

`sub`는 앞뒤 두 토막으로 되어 있다. 앞에는 어느 저장소인지, 뒤에는 어떤 작업인지가 적힌다. 앞 토막의 모양은 [저장소를 만든 때에 따라](https://docs.github.com/en/actions/reference/security/oidc) 다르다.

| 저장소를 만든 때 | `sub`의 앞 토막 |
|---|---|
| 2026년 7월 15일 전 | `repo:saessak-farm/farm-api` |
| 그 뒤 | `repo:saessak-farm@123456/farm-api@456789` |

7월 15일 뒤에 이름을 바꾸거나 다른 조직으로 옮긴 저장소도 아랫줄의 모양이 된다. 이름 뒤에 번호가 붙은 까닭은 2절의 태그와 닮았다. 저장소의 이름도 이름표라서, 우리가 지우거나 바꾼 이름을 남이 차지할 수 있다. 번호는 다시 쓰이지 않으므로 이름을 차지해도 역할은 받지 못한다.

오래된 예제에는 윗줄의 모양만 나온다. 새 저장소에서 그대로 베끼면 배포가 거부되고, 급한 마음에 별표로 넓히기 쉽다. 넓히기 전에 우리 저장소가 어느 쪽인지 GitHub에 물어본다. 공개 저장소는 로그인 없이도 물을 수 있어서, 2019년에 만든 저장소와 2026년 10월에 만든 저장소로 해 보았다.

```bash
$ curl -s https://api.github.com/repos/actions/checkout/actions/oidc/customization/sub
{"use_default":true,"use_immutable_subject":false,"sub_claim_prefix":"repo:actions/checkout"}

$ curl -s https://api.github.com/repos/github/replica/actions/oidc/customization/sub
{"use_default":true,"use_immutable_subject":true,"sub_claim_prefix":"repo:github@9919/replica@1421266992"}
```

`sub_claim_prefix`가 앞 토막이다. 비공개인 새싹농장 저장소는 로그인한 명령줄 도구로 `gh api repos/saessak-farm/farm-api/actions/oidc/customization/sub`라고 물어서, 나온 값을 신뢰 정책에 그대로 옮겨 적었다.

뒤 토막은 작업이 도는 자리를 따른다. `main` 브랜치에 올려서 돌면 `:ref:refs/heads/main`이 붙는다. 배포 환경(environment)을 지정한 작업에는 브랜치 대신 `:environment:prod`처럼 환경의 이름이 붙는다. 환경을 쓰면 브랜치 이름이 사라지는 셈이다. 그래서 환경의 설정에서 배포할 수 있는 브랜치를 `main`으로 묶어 두지 않으면, 아무 브랜치에나 `environment: prod`라고 적은 워크플로를 올려 역할을 받을 수 있다.

별표를 피하는 까닭도 같다. `sub`를 `repo:saessak-farm@123456/*`로 적으면 조직의 어느 저장소, 어느 브랜치에서 돈 작업이든 운영 배포 역할을 받는다. 개발자 한 사람의 토큰만 새어도 그런 작업은 만들 수 있다. [5장](/study/security/05-social-engineering)의 1Password 사고에서도 공격자는 훔친 개발자 토큰으로, 검토받지 않은 코드에 배포용 태그를 달아 운영 서버에 올렸다.

`sub`를 `main`으로 좁혔다면 `main`에 들어오는 길도 지켜야 한다. 누구나 바로 올릴 수 있는 `main`이면 좁힌 보람이 없다. 새싹농장은 브랜치 보호 규칙을 켜서, 다른 사람의 리뷰를 거친 코드만 `main`에 들어오게 했다. 환경에도 배포 직전에 사람의 승인을 받는 기능이 있지만, 비공개 저장소에서는 [Enterprise 요금제에만](https://docs.github.com/en/actions/reference/workflows-and-actions/deployments-and-environments) 있다. 그래서 이 리뷰가 그 승인을 대신한다.

이제 저장소에는 훔칠 AWS 키가 없다. 그렇다고 배포가 안전해진 것은 아니다. OIDC가 없애 준 것은 키이지 권한이 아니어서, 이 역할을 받은 작업이 무엇까지 할 수 있는지는 그대로 남아 있다. 그 이야기가 14장이다.

## 5. 빌드가 남기는 것

키를 없애도 빌드에는 비밀값이 조금 남는다. 사내 패키지 저장소의 비밀번호 같은 것이다. 이런 값은 빌드가 끝난 뒤 결과물에 묻어 나가기도 한다.

### 이미지의 층

2021년에 Codecov에서 그런 일이 있었다. 시험이 코드를 얼마나 덮었는지 보여 주는 서비스다. 회사가 공개한 도커 이미지의 [중간 층에 접속키가 남아 있었다](https://about.codecov.io/apr-2021-post-mortem/). 고객들이 빌드에서 내려받아 돌리는 스크립트를 보관하던 곳의 키였다. 공격자는 이 키로 스크립트를 고쳤고, 두 달 동안 그것을 돌린 빌드의 환경 변수가 밖으로 나갔다.

이미지는 투명한 종이를 겹쳐 놓은 것과 비슷하다. 파일을 바꾸는 명령 하나가 종이 한 장이 되고, 그 장을 층이라고 부른다. 위층에서 파일을 지우면 아래층의 파일 위에 "지워졌다"는 표시가 덧붙을 뿐이다. 컨테이너를 띄우면 보이지 않아도, 이미지를 받은 사람은 아래층을 꺼내 볼 수 있다. 새싹농장 API의 Dockerfile도 같은 모양이었다.

```dockerfile
# 고치기 전: 마지막에 지웠지만 앞 층에 남아 있다
FROM eclipse-temurin:25-jdk
WORKDIR /app
COPY . .
RUN ./gradlew bootJar --no-daemon
RUN rm gradle.properties
CMD ["java", "-jar", "build/libs/farm-api.jar"]
```

프로젝트 폴더의 `gradle.properties`에 사내 패키지 저장소의 비밀번호가 적혀 있다. 마지막에 `rm`으로 지웠어도 `COPY`가 만든 층에는 그대로 들어 있다. 그래서 비밀번호를 홈 폴더의 `gradle.properties`로 옮기고, 빌드하는 동안에만 파일을 빌려주는 도커의 기능을 썼다.

```dockerfile
# 고친 뒤: 빌드하는 동안에만 보이고 어느 층에도 남지 않는다
FROM eclipse-temurin:25-jdk AS build
WORKDIR /app
COPY . .
RUN --mount=type=secret,id=gradle,target=/root/.gradle/gradle.properties \
    ./gradlew bootJar --no-daemon

FROM eclipse-temurin:25-jre
COPY --from=build /app/build/libs/farm-api.jar /farm-api.jar
CMD ["java", "-jar", "/farm-api.jar"]
```

빌드할 때 `docker build --secret id=gradle,src=$HOME/.gradle/gradle.properties .`처럼 파일을 건네면 [그 `RUN`이 도는 동안에만](https://docs.docker.com/build/building/secrets/) 보인다. 빌드와 실행을 두 단계로 나눈 것도 한 겹의 보호다. 마지막 이미지에는 `COPY --from`으로 옮긴 파일만 담기므로, 앞 단계에서 실수로 흘린 것이 따라 나오지 않는다.

### 실행 기록

로그도 빌드가 남기는 결과물이다. 2절의 tj-actions 사고에서는 비밀값이 실행 기록에 찍혔고, 공개 저장소의 실행 기록은 누구나 볼 수 있었다. GitHub은 등록해 둔 비밀값이 로그에 나오면 가려 주지만 [글자가 똑같을 때만](https://docs.github.com/en/actions/reference/security/secure-use) 알아본다. 다른 형식으로 변환했거나 JSON에 묶어 넣은 값은 그대로 찍힐 수 있다. 문제를 찾느라 환경 변수를 통째로 찍어 둔 줄이 있으면 지운다.

### 받아서 바로 돌리는 스크립트

Codecov의 사고를 찾아낸 사람은 고객이었다. 내려받은 스크립트의 해시를 회사가 공개한 값과 견주다가 다른 것을 알아챘다. 새싹농장의 빌드에도 인터넷에서 받아 바로 실행하는 줄이 하나 있었다. 그 사이에 확인을 한 줄 넣고, 파일 끝에 한 줄을 더해 시험해 보았다.

```bash
$ echo "$SHA256  upload.sh" | sha256sum -c -
upload.sh: FAILED
sha256sum: WARNING: 1 computed checksum did NOT match
```

명령이 실패로 끝나므로 빌드는 스크립트를 돌리기 전에 멈춘다. `$SHA256`에는 처음 살펴본 날의 해시를 적어 둔다.

## 6. 우리 파이프라인 점검

지금까지 본 것을 워크플로마다 눈으로 찾기는 어렵다. zizmor는 워크플로 파일을 읽고 위험한 모양을 찾아 주는 도구다. [`brew install zizmor`](https://docs.zizmor.sh/installation/)로 깔 수 있다. 3절의 고치기 전 파일을 넣어 보았다. 1.33.1의 출력에서 항목의 제목 줄만 남겼다.

```text
$ zizmor --offline .
warning[artipacked]: credential persistence through GitHub Actions artifacts
warning[excessive-permissions]: overly broad permissions
error[dangerous-triggers]: use of fundamentally insecure workflow trigger
error[template-injection]: code injection via template expansion
error[unpinned-uses]: unpinned action reference
```

차례대로 토큰을 컴퓨터에 남긴 것, 권한을 적지 않은 것, 위험한 이벤트를 쓴 것, 제목을 명령에 끼운 것, 태그로 부른 것이다. 고친 파일을 넣으면 `No findings to report`라고 답한다. 도구가 알려 줘도 사람이 넘기면 소용은 없다. PostHog에서도 정적 분석 도구가 합치기 전에 경고했지만 안전하게 쓰고 있다고 여겨 닫았다. 새싹농장은 경고를 끌 때 까닭을 PR에 적기로 했다.

같은 점검을 빌드에도 걸어 둔다. 점검 도구도 남의 코드이므로 앞에서 정한 규칙을 똑같이 지킨다. 작업을 따로 떼고, 읽기만 주고, 해시로 고정한다. 새 판을 묵혔다 올리는 일은 2절처럼 Dependabot이 맡는다.

```yaml
on: pull_request

permissions: {}

jobs:
  zizmor:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      actions: read
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1
        with:
          persist-credentials: false
      - uses: zizmorcore/zizmor-action@1b4550e929643b8b26a62303c6bd64814271a4f1 # v0.9.2
        with:
          advanced-security: false
```

`advanced-security: false`는 GitHub의 유료 보안 기능이 없는 비공개 저장소에서 쓰는 설정이다. 이 액션은 안에서 내려받는 도구까지 해시로 묶어 둔다. 2절에서 본 `latest`의 빈틈이 없는 셈인데 모든 액션이 그렇지는 않으니, 새 액션을 들일 때는 돌면서 무엇을 내려받는지 본다.

도구가 보지 못하는 것은 사람이 본다. 새싹농장은 워크플로 파일을 고치는 PR이면 배포를 맡은 개발자의 승인을 꼭 받게 했다. 저장소의 `.github/CODEOWNERS`에 한 줄을 적고, 4절에서 켠 브랜치 보호 규칙에 코드 소유자의 리뷰를 필수로 더한다.

```text
/.github/ @saessak-farm/deploy
```

뚫렸을 때 알아채는 자리는 두 곳이다. GitHub에서는 아무도 하지 않은 일을 찾는다. 새벽에 저절로 나간 배포, 갑자기 공개로 바뀐 저장소, 지워진 실행 기록이 그렇다. Nx와 PostHog의 공격자는 쓰고 난 실행 기록을 지웠다. AWS에는 역할을 받아 간 기록이 남는다. 활동을 기록하는 CloudTrail에서 `AssumeRoleWithWebIdentity`를 찾으면 신분증의 [`sub`가 적혀 있다](https://docs.aws.amazon.com/IAM/latest/UserGuide/cloudtrail-integration.html). 처음 보는 브랜치나 환경의 이름이 있으면 그 작업부터 열어 보고, 우리가 돌린 것이 아니면 역할을 끊는다. 끊는 법은 14장 6절에 있다.

알림은 [27장](/study/security/27-detection)에서 건다. 새벽에 나간 배포와 공개로 바뀐 저장소는 밤에도 울릴 아홉 가지에 들어가고, 지워진 실행 기록은 아침에 본다. `main`이 아닌 곳에서 배포 역할을 빌리려 하면 울리는 규칙은 그 장 5절에 있다.

::: tip 오늘 할 수 있는 것
- 저장소의 맨 위에서 `zizmor .`를 돌리고, `template-injection`과 `dangerous-triggers`로 나온 것부터 고친다.
- 저장소 설정의 `Actions` > `General`에서 `Workflow permissions`가 읽기 전용인지 보고, 워크플로마다 `permissions`를 적는다.
- GitHub용으로 만들어 둔 AWS 역할의 신뢰 정책을 열어 `sub`가 저장소와 브랜치까지 좁혀져 있는지 본다.
:::

::: tip 핵심 정리
- 빌드에 들인 도구가 뚫리면 그 작업이 쥐고 있던 것이 함께 샌다. 작업을 나누고 권한은 비워 둔 채 시작한다.
- 태그는 옮길 수 있는 이름표다. 잠금 파일이나 커밋 해시로 고정하되, 고정이 그 코드의 안전까지 보증하지는 않는다.
- 바깥 사람의 코드를 돌리는 작업에는 비밀값을 주지 않고, 비밀값이 있는 작업은 바깥의 코드를 돌리지 않는다. 제목 같은 글은 환경 변수로 넘긴다.
- 배포는 OIDC로 하고 `sub`를 저장소와 브랜치까지 좁힌다. 키가 없어져도 역할의 권한은 그대로 남는다.
- 비밀값은 이미지의 층과 로그에도 남는다. 빌드하는 동안에만 빌려주고, 로그는 남이 본다고 생각한다.
:::

::: details 확인 문제
1. 동료가 "액션을 모두 해시로 고정했으니 Trivy 같은 사고는 이제 상관없다"고 한다. 무엇이라고 답하고, 무엇을 더 하겠는가?
2. 공개 저장소에 온 PR에 라벨을 저절로 붙이고 싶다. `pull_request`로 만들었더니 권한이 없다며 실패한다. 어떻게 만들겠는가?
3. 지난달에 저장소의 이름을 바꾼 뒤로 배포 작업이 AWS에서 거부된다. 동료가 `sub` 조건을 `repo:saessak-farm/*`로 넓히자고 한다. 무엇부터 확인하고 어떻게 고치겠는가?

**답 가이드**
1. 고정한 액션이 안에서 태그로 부르는 액션, 돌면서 내려받는 도구, 처음부터 나빴던 판은 해시로 막지 못한다. 잠금 파일로 안쪽까지 묶는다. 그리고 점검하는 작업을 따로 떼어 비밀값과 쓰기 권한을 뺀다. 그래야 다음에 어떤 도구가 뚫리든 새는 것이 적다.
2. `pull_request_target`으로 돌리되 PR의 코드를 내려받지 않는다. 라벨을 붙이는 데는 PR의 번호와 바뀐 파일의 목록이면 충분하다. 권한은 `pull-requests: write` 하나만 주고, 제목이나 브랜치 이름을 쓸 때는 환경 변수로 넘긴다. 공개 저장소에서는 이 이벤트가 기본으로 막혀 있으므로 이 워크플로 파일만 골라 허락한다.
3. 2026년 7월 15일 뒤에 이름을 바꾼 저장소는 `sub`의 앞 토막에 번호가 붙는다. `sub_claim_prefix`를 물어 지금 모양을 확인하고, 신뢰 정책의 값을 그 모양으로 고친다. 동료의 별표는 번호가 붙은 모양에 맞지도 않는다. 번호까지 넣어 맞춘다 해도, 조직의 모든 저장소와 브랜치가 운영 배포 역할을 받게 된다.
:::

## 다음 챕터

[클라우드의 열린 문](/study/security/14-cloud-misconfiguration)에서는 이렇게 받은 역할 하나가 어디까지 갈 수 있는지, 그 권한을 어떻게 줄이는지를 다룬다.
