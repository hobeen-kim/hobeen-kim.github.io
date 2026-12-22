---
title: "가져다 쓰는 코드가 뚫릴 때"
description: "설치 한 번이 GitHub의 내부 저장소까지 이어진 사고를 따라가고, 잠금 파일과 사흘 유예와 설치 스크립트 차단을 걸어 본 뒤 그 설정이 정말 동작하는지 확인한다."
date: 2026-12-22
tags: [보안, 공급망 공격, 의존성, 잠금 파일, 출처 증명]
prev: /study/security/11-late-patch
next: /study/security/13-ci-cd
---

# 가져다 쓰는 코드가 뚫릴 때

::: info 학습 목표
- 고르지 않은 패키지까지 우리 서비스에 들어오는 까닭을 의존성의 수로 설명할 수 있다.
- 공급망 공격이 계정, 빌드, 사람의 신뢰 가운데 어디를 뚫었는지 구분할 수 있다.
- 잠금 파일, 유예, 설치 스크립트 차단이 저마다 막는 것을 비교하고 우리 패키지 관리자에 걸 수 있다.
- 걸어 둔 설정이 정말 동작하는지 명령으로 확인할 수 있다.
- 출처 증명이 말해 주는 것과 말해 주지 않는 것을 구분할 수 있다.
:::

11장에서는 고친 판을 너무 늦게 받아서 뚫렸다. 이번에는 새 판을 너무 빨리 받아서 뚫린다. 받은 이름도, 받은 곳도 틀리지 않았다. 늘 쓰던 라이브러리의 새 판이 늘 받던 곳에서 왔다. 다만 그것을 올린 손이 공격자의 것이었다.

우리가 쓰는 코드는 만든 사람의 컴퓨터에서 출발해 저장소와 빌드를 거쳐 우리에게 온다. 이 길을 공급망이라고 한다. 길의 어딘가를 뚫어 그 코드를 쓰는 사람들에게 악성 코드를 보내는 것이 **공급망 공격**(supply chain attack)이다. 집집마다 문을 두드리는 대신 수돗물이 나오는 정수장을 노리는 셈이다.

## 1. 한 번의 설치가 GitHub까지

2026년 5월 11일, 자바스크립트로 화면을 만들 때 널리 쓰는 TanStack의 [패키지 42개](https://tanstack.com/blog/npm-supply-chain-compromise-postmortem)에 새 판이 두 개씩 올라왔다. 84개 모두 공격자의 것이었다. 비밀번호를 훔치지도, 누구를 속이지도 않았다. 몇 시간 전에 바깥 사람이 보냈다가 금세 닫은 PR 하나가 빌드 서버의 캐시에 파일을 남겨 두었다. 나중에 정식 배포가 그 파일을 꺼내 쓰자, 거기 섞인 코드가 배포 작업 안에서 돌면서 배포할 권한을 가져갔다.

올라온 악성 코드는 그해 봄부터 스스로 옮겨 다니며 번진 웜 [Mini Shai-Hulud](https://slsa.dev/blog/2026/05/mini-shai-hulud-what-slsa-can-and-cannot-do)의 한 갈래다. 이 웜이 저장소의 설정에 눌러앉은 이야기는 [24장](/study/security/24-mcp-skills-config)에 있고, 빌드에서 벌어진 일은 [13장](/study/security/13-ci-cd)에서 다시 본다. 여기서는 올라온 악성 판을 따라가 보자.

올라온 지 77분 뒤, 개발 도구 Nx를 함께 만드는 한 사람이 다른 저장소에서 늘 하던 대로 패키지를 설치했다. 그 저장소에는 이런 날을 위한 설정이 적혀 있었다. 나온 지 7일이 안 된 판은 받지 말라는 한 줄이다. 그런데 저장소가 쓰도록 정해 둔 패키지 관리자 pnpm이 그 설정이 생기기 전의 판이었다. 옛 pnpm은 모르는 설정을 만나고도 [아무 말 없이 지나쳤다](https://nx.dev/blog/nx-console-v18-95-0-postmortem). 악성 판이 깔렸고, 깔리는 순간 그 안의 코드가 돌아 그 사람의 GitHub 토큰을 가져갔다. 일주일 동안 아무도 몰랐다.

그 사람은 Nx Console이라는 확장을 배포할 수 있는 사람이기도 했다. 확장은 VS Code 같은 편집기에 기능을 더해 주는 작은 프로그램이다. 핵심 기여자라면 누구나 다른 사람의 승인 없이 이 확장의 새 판을 낼 수 있었다. 5월 18일, 공격자는 그 사람의 이름으로 이 확장의 악성 판을 냈다. 배포를 알리는 자동 메일이 관리자에게 갔고, 관리자는 낼 계획이 없던 판임을 알아채고 VS Code의 마켓에서 11분 만에 내렸다.

그 짧은 사이에 받아 간 컴퓨터들이 있었다. 확장은 새 판이 나오면 저절로 바뀌기 때문이다. 그 가운데 하나가 GitHub 직원의 노트북이었다. 이번에도 토큰이 새어 나갔고, 공격자는 GitHub의 [내부 저장소 약 4,300개](https://blog.github.com/security/update-on-the-may-2026-github-security-incident/)를 복사해 갔다. 고객의 저장소에 들어간 증거는 없다고 GitHub은 밝혔다.

![TanStack에서 Nx의 개발자와 편집기 확장을 거쳐 GitHub의 내부 저장소까지 이어진 다섯 고리와 끊을 자리](/images/study-security/12-tanstack-chain-light.png)
![TanStack에서 Nx의 개발자와 편집기 확장을 거쳐 GitHub의 내부 저장소까지 이어진 다섯 고리와 끊을 자리](/images/study-security/12-tanstack-chain-dark.png)

악성 판이 올라온 것은 금세 들통났다. TanStack의 것은 바깥 연구자가 26분 만에 찾아냈고, Nx의 관리자는 메일을 받자마자 확장을 내렸다. GitHub의 자동 탐지도 토큰이 새어 나간 지 85분 만에 울렸다. 그런데도 사슬은 끝까지 이어졌다. TanStack의 악성 판은 찾아낸 뒤에도 npm에서 모두 내려가기까지 네 시간이 더 걸렸고, 그사이에 Nx의 개발자가 받아 갔다. 확장도 내려가기 전에 이미 받아 간 컴퓨터가 있었다.

고리마다 끊을 사람은 다르다. TanStack은 배포하는 빌드에서 [캐시를 껐고](https://tanstack.com/blog/incident-followup), Nx는 확장을 낼 때 관리자 두 사람의 승인을 받게 했다. GitHub은 평소와 다르게 쓰이는 토큰을 저절로 끊는 장치를 만들고 있다. 받아 쓰는 우리가 눈여겨볼 것은 둘째 고리다. 여기를 끊을 설정은 이미 적혀 있었다. Nx는 그 설정이 실제로 동작했다면 사슬이 그 자리에서 끊겼을 것이라고 적었다. 설정을 적은 것과 설정이 동작하는 것은 다른 일이다.

## 2. 왜 막기 어려운가

### 고른 것은 다섯, 깔린 것은 98

새싹농장의 웹을 새로 만든다고 하자. 화면을 그리는 `react`와 `react-dom`, 개발 서버인 `vite`, 코드의 실수를 잡아 주는 `typescript`와 `eslint`까지 다섯 개를 골랐다. 무엇이 깔리는지 패키지 관리자 npm에게 물어보았다. 내려받지는 않고 목록만 만든 다음, 마지막 줄만 남겼다.

```text
$ npm install --package-lock-only react react-dom vite typescript eslint
$ npm ci --dry-run
added 98 packages in 137ms
```

98개다. 93개는 고른 적이 없고 이름도 대개 처음 본다. 11장에서 의존성 여섯 줄이 라이브러리 79개가 된 것과 같은 까닭이다. 고른 것이 다른 것에 기대고, 그것이 또 다른 것에 기댄다.

한 걸음 더 가 보자. 이 98개에 새 판을 올릴 수 있는 계정은 몇 개일까? npm에 적힌 관리자 계정을 모두 모아 겹치는 것을 빼니 119개였다. 2026년 12월 22일에 센 수다.

![고른 패키지 5개, 함께 깔린 패키지 98개, 그 패키지에 새 판을 올릴 수 있는 계정 119개](/images/study-security/12-chosen-and-followed-light.png)
![고른 패키지 5개, 함께 깔린 패키지 98개, 그 패키지에 새 판을 올릴 수 있는 계정 119개](/images/study-security/12-chosen-and-followed-dark.png)

다섯을 골랐는데 119개 계정을 믿게 됐다. 그 가운데 하나만 뚫려도 우리 컴퓨터에 악성 코드가 들어올 수 있다.

### 설치하는 순간 코드가 돈다

받아 온 코드는 우리가 부를 때까지 가만히 있을 것 같다. 꼭 그렇지는 않다. npm의 패키지에는 설치하면서 저절로 돌릴 명령을 넣을 수 있다. 이것을 설치 스크립트라고 한다. 파일 하나를 적는 것이 전부인 작은 패키지를 만들어 보았다.

```json
{
  "name": "seed-label",
  "version": "1.0.0",
  "scripts": { "postinstall": "node hello.js" }
}
```

이 글을 쓰는 컴퓨터에 깔려 있던 npm 11.20.0으로 설치했다.

```text
$ npm install ../seed-label/seed-label-1.0.0.tgz
added 1 package in 11s

$ cat 누가-실행했나.txt
npm install 중에 seed-label/hello.js 가 실행됐다
```

이 패키지를 쓰는 코드는 한 줄도 적지 않았다. 설치만 했는데 그 안의 코드가 내 권한으로 돌았다. 내 홈 폴더의 토큰도 읽을 수 있는 권한이다. 1절의 첫 토큰도 이렇게 설치하는 동안 새어 나갔다. 나쁜 뜻으로 만든 기능은 아니다. 컴퓨터마다 다른 실행 파일을 골라 받거나, C로 쓴 부분을 그 자리에서 빌드하는 데 쓴다.

### 믿는 통로로 온다

마지막 까닭은 모든 것이 평소와 같아 보인다는 점이다. 수상한 사이트에서 받은 것이 아니다. 늘 쓰던 이름의 새 판이 늘 받던 곳에서 왔다. [1장](/study/security/01-what-security-protects)에서 본 chalk와 debug도 그랬다. 악성 판이 떠 있던 것은 두 시간쯤이다. 보안 회사 Wiz가 고객들의 클라우드를 살펴보니 그사이에 [적어도 열 곳 가운데 한 곳](https://www.wiz.io/blog/widespread-npm-supply-chain-attack-breaking-down-impact-scope-across-debug-chalk)에 들어가 있었다. 새 판이 나오면 나오는 대로 받는 곳이 그만큼 많다는 뜻이다(추론).

## 3. 뚫리는 세 자리

악성 코드는 어디에서 섞여 들어갈까? 코드가 우리에게 오는 길을 펴 놓고, 가까운 쪽부터 거슬러 올라가 보자.

![만드는 사람에게서 새싹농장까지 코드가 오는 길과, 사람과 빌드와 패키지 저장소에서 뚫린 세 자리](/images/study-security/12-three-doors-light.png)
![만드는 사람에게서 새싹농장까지 코드가 오는 길과, 사람과 빌드와 패키지 저장소에서 뚫린 세 자리](/images/study-security/12-three-doors-dark.png)

우리에게 가장 가까운 자리는 패키지 저장소에 올리는 계정이다. 2026년 3월 31일, 자바스크립트로 서버에 요청을 보낼 때 많이 쓰는 axios에 [악성 판 두 개](https://github.com/axios/axios/issues/10636)가 올라왔다. 공격자는 두 주에 걸쳐 대표 관리자 한 사람을 겨눈 속임수를 썼고, 그의 컴퓨터를 멀리서 부릴 수 있게 됐다. axios는 그 사람의 계정 하나로 배포할 수 있었다. 이상하다고 알리는 사용자들의 글도 같은 계정으로 지워졌다. 다른 협력자가 npm에 직접 연락해 내리기까지 세 시간쯤 걸렸다.

가운데는 빌드다. 네트워크 관리 소프트웨어를 만드는 SolarWinds에서는 [소스 저장소가 깨끗했다](https://www.solarwinds.com/blog/an-investigative-update-of-the-cyberattack). 공격자는 빌드하는 환경에 숨어 있다가 제품이 만들어지는 도중에 코드를 끼워 넣었다. 소스를 아무리 읽어도 보이지 않으니, 2020년 봄에 내보낸 갱신의 문제를 그해 12월에 바깥에서 알려 준 뒤에야 알았다. 악성 갱신을 내려받았을 수 있는 고객은 많게는 18,000곳이고, 실제로 해킹된 곳은 100곳이 안 된다고 회사는 추정한다. 1절의 TanStack도 이 자리가 뚫린 것이다.

맨 왼쪽은 사람이다. 압축 도구 xz에서는 무엇을 훔칠 필요도 없었다. 공격자는 [여러 해에 걸쳐 관리자의 신뢰를 얻어](https://www.cisa.gov/news-events/news/lessons-xz-utils-achieving-more-sustainable-open-source-ecosystem) 함께 관리하는 사람이 됐고, 배포 파일을 [직접 만들고 서명했다](https://tukaani.org/xz-backdoor/). 뒷문을 살려 내는 부분은 공개된 저장소에는 없고 [배포 파일에만](https://www.redhat.com/en/blog/urgent-security-alert-fedora-41-and-rawhide-users) 들어 있었다. 2024년 3월, 한 개발자가 [SSH 접속이 느려진 것](https://www.redhat.com/en/blog/understanding-red-hats-response-xz-security-incident)을 이상하게 여겨 파고든 덕분에 리눅스의 정식판에 널리 퍼지기 전에 드러났다.

뚫린 자리는 저마다 달라도 셋 다 만드는 쪽에서 벌어진 일이다. 우리 손은 거기까지 닿지 않는다. 우리가 할 수 있는 것은 받는 쪽의 문턱을 높이는 일이다.

## 4. 막는 법

### 어제 받은 그대로 받는다

`package.json`에는 판을 대개 `^7.8.0`처럼 적는다. 7로 시작하는 새 판이 나오면 받아도 좋다는 뜻이다. 그래서 같은 파일로 설치해도 어제와 오늘 깔리는 것이 다를 수 있다. **잠금 파일**(lockfile)은 실제로 깔린 판과 그 파일의 해시를 빠짐없이 적어 둔 파일이다. npm 팀이 만드는 작은 패키지 `semver`를 깔았더니 `package-lock.json`에 이렇게 적혔다. 해시는 앞부분만 남겼다.

```json
"node_modules/semver": {
  "version": "7.8.6",
  "integrity": "sha512-9lpSSU4Mly3mrtruwLs1eLK6..."
}
```

잠금 파일은 저장소에 함께 올리고, 빌드 서버에서는 `npm install` 대신 `npm ci`를 쓴다. `npm ci`는 적힌 것만 그대로 깔고, `package.json`과 어긋나면 고쳐 적지 않고 멈춘다. 받은 파일이 적어 둔 것과 달라도 멈춘다. 적힌 해시를 한 글자 바꿔 보니 `EINTEGRITY`라는 오류로 끝났다.

axios 사고 때도 [판을 묶어 두고 그 세 시간에 새로 설치하지 않은 곳](https://github.com/axios/axios/issues/10636)은 무사했다. 다만 잠금 파일은 어제까지를 지켜 줄 뿐이다. 새 판으로 올리는 날은 다른 것이 맡는다.

### 새 판은 사흘 묵힌다

11장에서 말한 유예다. 남들이 먼저 겪고 찾아낼 시간을 버는 일이다. 앞의 사고들에서 악성 판이 떠 있던 시간을 사흘과 나란히 놓아 보았다.

![chalk와 axios와 TanStack의 악성 판은 다섯 시간 안에 사라지고 xz만 사흘을 넘겨 34일 동안 남아 있던 시간 비교](/images/study-security/12-cooldown-light.png)
![chalk와 axios와 TanStack의 악성 판은 다섯 시간 안에 사라지고 xz만 사흘을 넘겨 34일 동안 남아 있던 시간 비교](/images/study-security/12-cooldown-dark.png)

위의 셋은 다섯 시간을 넘기지 못하고 내려갔다. 사흘을 기다렸다면 만날 일이 없었다. xz는 달랐다. 뒷문이 든 판이 [나온 날부터](https://github.com/tukaani-project/xz/blob/master/NEWS) 34일 동안 아무도 몰랐으니 사흘로는 걸러지지 않는다. 유예는 금세 들키는 악성 판을 비켜 가게 해 줄 뿐, 오래 숨는 것까지 막아 주지는 못한다.

이름도 단위도 도구마다 다르다. 아래는 모두 사흘이라는 뜻이다. 오른쪽에 그 설정을 아는 가장 낮은 판을 적었다.

```text
# .npmrc                         npm 11.10, 단위는 일
min-release-age=3

# pnpm-workspace.yaml            pnpm 10.16, 단위는 분
minimumReleaseAge: 4320

# .yarnrc.yml                    Yarn 4.11
npmMinimalAgeGate: "3d"

# bunfig.toml                    Bun 1.3, 단위는 초
[install]
minimumReleaseAge = 259200

# pyproject.toml                 uv 0.9.17
[tool.uv]
exclude-newer = "3 days"

# pip.conf                       pip 26.1
[install]
uploaded-prior-to = P3D
```

숫자를 옮겨 적을 때는 단위를 조심한다. npm의 3은 사흘이지만 pnpm의 3은 3분이다. 값을 적지 않아도 묵혀 주는 도구가 있기는 하다. 다음에 볼 설치 스크립트의 기본값과 함께 모으면 이렇다.

| 도구 | 적지 않았을 때의 유예 | 의존성의 설치 스크립트 |
|---|---|---|
| npm 12 | 없다 | 돌리지 않는다 |
| npm 11 | 없다 | 돌린다 |
| pnpm 11부터 | 하루 | 돌리지 않고 설치를 멈춘다 |
| Yarn 4.15부터 | 하루 | 돌리지 않는다 |
| Bun 1.3 | 없다 | 정해 둔 것만 돌린다 |
| pip, uv | 없다 | 소스로 받으면 빌드 코드가 돈다 |

하루를 기본으로 묵혀 주는 도구에서도 값을 직접 적는 편이 낫다. Yarn의 기본값은 새로 시작한 프로젝트의 것이다. 쓰던 프로젝트에서 Yarn의 판만 올리면, 예전처럼 움직이도록 설정 파일에 [유예 0과 스크립트 허용을 적어 넣는다](https://github.com/yarnpkg/berry/blob/%40yarnpkg/cli/4.15.0/packages/plugin-essentials/sources/commands/install.ts). pnpm의 하루는 [느슨하게 걸려 있어서](https://pnpm.io/settings/dependency-resolution), 묵은 판이 없으면 새 판으로 물러선다. pnpm 12.21.0에서 몇 시간 전에 나온 판을 콕 집어 부르니, 예외 목록에 스스로 적어 넣고 설치를 마쳤다. 4320을 적어 두고 다시 부르자 이번에는 오류로 멈췄다.

정말 급할 때 문을 여는 법도 정해 둔다. 11장에서 보안 수정은 그 판만 예외로 두기로 했다.

```text
# npm 11.17부터: 이번 한 번만 연다. 설정 파일은 그대로다
npm install 패키지@고친판 --min-release-age-exclude=패키지

# pnpm-workspace.yaml: 판까지 적는다
minimumReleaseAgeExclude:
  - 패키지@고친판
```

pnpm은 판까지 적을 수 있어서 그다음 판부터는 다시 묵힌다. npm의 예외는 이름으로만 걸린다. `.npmrc`에 적어 두면 그 패키지는 앞으로도 묵히지 않으니 명령에 한 번만 붙인다. uv에서는 [`exclude-newer-package`](https://docs.astral.sh/uv/concepts/resolution/)에 그 패키지를 적는다.

편집기의 확장도 저절로 새 판을 받는다는 점에서 다르지 않다. 지금의 VS Code는 새 판이 나와도 [12시간을 기다렸다가](https://code.visualstudio.com/docs/configure/extensions/extension-marketplace) 받는다. 설정에서 `extensions.autoUpdateDelay`를 72로 바꾸면 이쪽도 사흘이 된다.

### 설치 스크립트를 끈다

2절의 `seed-label`을 다른 도구로도 깔아 보았다. pnpm 12.21.0은 스크립트를 돌리지 않았고, 검토하지 않은 스크립트가 있다며 설치를 실패로 끝냈다. Bun 1.3.6도 막고 알려 주었다. npm 11.20.0은 일단 돌린 다음에 검토하지 않은 스크립트가 하나 있다고 알렸다. npm도 [12부터는](https://blog.github.com/changelog/2026-07-08-npm-install-time-security-and-gat-bypass2fa-deprecation/) 돌리지 않는 쪽으로 기본값을 바꿨다. 아직 11을 쓴다면 `.npmrc`에 한 줄을 더한다. 11.16부터 아는 설정이다.

```ini
strict-allow-scripts=true
```

다시 깔아 보니 이번에는 돌리기 전에 `ESTRICTALLOWSCRIPTS` 오류로 멈췄다. 막아 두면 불편하지 않을까? 2절의 98개를 살펴보니 설치 스크립트가 있는 것은 하나뿐이었다. 꼭 필요한 것은 `npm approve-scripts 패키지`로 허락한다. 허락한 것은 `package.json`에 판과 함께 적히므로 리뷰에서 눈에 띈다.

파이썬에서는 소스로 받은 패키지를 깔 때 그 안의 빌드 코드가 돈다. pip에 `--only-binary :all:`을 붙이면 미리 빌드해 둔 것만 받는다.

### 정말 걸렸는지 본다

1절의 저장소에도 설정은 적혀 있었다. 그래서 적은 다음에는 걸렸는지를 본다. 가장 확실한 방법은 방금 새 판이 나온 패키지를 골라 보게 하는 것이다. 이날 `electron-to-chromium`에는 몇 시간 전에 나온 1.5.514가 있었다. 사흘을 적은 npm에게 물었다. 이번에도 내려받지는 않는다.

```text
$ npm view electron-to-chromium version
1.5.514
$ npm install --package-lock-only electron-to-chromium
$ jq -r '.packages["node_modules/electron-to-chromium"].version' package-lock.json
1.5.513
```

가장 새 판은 514인데 513을 골랐다. 걸린 것이다. 같은 컴퓨터에 깔려 있던 다른 도구에도 저마다 사흘을 적고, 사흘이 안 된 새 판이 있는 패키지로 시험했다.

| 도구와 적은 곳 | 결과 |
|---|---|
| npm 11.20.0, `.npmrc` | 걸렸다 |
| pnpm 12.21.0, `pnpm-workspace.yaml` | 걸렸다 |
| pnpm 12.21.0, `.npmrc` | 말없이 지나쳤다 |
| uv 0.9.8, `pyproject.toml` | 경고만 하고 지나쳤다 |
| pip 24.2, `pip.conf` | 말없이 지나쳤다 |

다섯 가운데 셋이 걸리지 않았고, 셋 다 명령은 성공으로 끝났다. uv와 pip은 판이 낮아서 사흘이라는 말을 몰랐다. pnpm은 판이 아니라 자리가 문제였다. 예전에는 `.npmrc`에 적던 설정인데, 11부터는 그 파일에서 [로그인과 저장소 주소만 읽는다](https://pnpm.io/blog/releases/11.0). 1절의 저장소도 `.npmrc`에 적고 있었다. pnpm의 판만 올리고 자리를 옮기지 않았다면, 적어 둔 7일은 또 무시되고 기본값인 하루만 남았을 것이다(추론).

설정값을 되묻는 것으로는 모자란다. pip에게 `pip config list`로 물으니 적어 둔 `P3D`를 그대로 읽어 주었다. 적힌 글자를 되읽은 것이지 뜻을 안다는 말이 아니었다. 그래서 새싹농장은 두 가지를 본다. 도구의 판이 그 설정을 아는 판인지, 그리고 정말 옛 판을 고르는지다.

판은 사람마다 달라지기 쉬우니 저장소에 못을 박아 둔다. npm이라면 `package.json`에 적는다.

```json
"devEngines": {
  "packageManager": { "name": "npm", "version": ">=11.17", "onFail": "error" }
}
```

조건보다 낮은 npm으로 설치하면 `EBADDEVENGINES` 오류로 멈춘다. 개발자의 노트북과 빌드 서버가 같은 문턱을 갖게 된다. 이 칸은 10.9보다 옛 npm이 읽지 못하므로, 빌드 서버에서는 첫 줄에 `npm -v`도 찍어 둔다.

### Gradle은 따로 켠다

새싹농장의 API는 Gradle로 빌드한다. 여기서는 사정이 조금 다르다. 라이브러리를 받는 것만으로 도는 설치 스크립트가 없고, 판을 하나로 정해 적으니 새 판이 저절로 들어오는 일도 드물다. 모자란 것은 받은 파일이 어제의 그 파일인지 확인하는 일이다. 명령 한 번으로 켠다.

```bash
./gradlew --write-verification-metadata sha256 help
```

`gradle/verification-metadata.xml`이 생기고, 이 파일이 있으면 다음 빌드부터 [저절로 확인한다](https://docs.gradle.org/current/userguide/securing_dependencies.html). 11장의 본보기 프로젝트에서는 파일 495개의 해시가 적혔다. 라이브러리 79개보다 훨씬 많은 것은 빌드하는 동안 도는 플러그인과 도구까지 적기 때문이다. 적힌 해시를 한 글자 바꾸고 빌드하자 이렇게 멈췄다.

```text
> Dependency verification failed for configuration ':runtimeClasspath'
  One artifact failed verification: postgresql-42.7.15.jar (org.postgresql:postgresql:42.7.15) from repository MavenRepo
  This can indicate that a dependency has been compromised. Please carefully verify the checksums.
```

판까지 잠그려면 빌드 파일에 `dependencyLocking { lockAllConfigurations() }`를 적고 `./gradlew dependencies --write-locks`를 돌린다. 그러면 `gradle.lockfile`이 생기고, 적힌 것과 다른 판이 끼어들면 빌드가 멈춘다. 유예에 해당하는 기능은 Gradle의 문서에서 찾지 못했다. 그래서 새 판으로 올리는 일은 Dependabot에 맡긴다. 따로 정하지 않아도 [나온 지 사흘이 지난 판](https://blog.github.com/changelog/2026-07-14-dependabot-version-updates-introduce-default-package-cooldown/)만 제안하고, 보안 수정은 바로 제안한다.

### 의존성이 바뀌는 PR을 본다

잠금 파일이 바뀌는 PR은 남의 코드가 들어오는 문이다. 사람은 이름을 본다. 판 하나를 올렸다는데 처음 보는 이름이 늘었다면 까닭을 묻는다. axios의 악성 판도 본래의 코드를 고친 것이 아니라 새 의존성 하나를 더한 것이었다.

기계는 알려진 목록과 견준다. OSV-Scanner는 잠금 파일을 읽고, PR로 [새로 들어오는 취약점](https://google.github.io/osv-scanner/github-action/)이 있으면 실패로 표시한다. 이 도구가 쓰는 자료에는 취약점뿐 아니라 [악성으로 신고된 판](https://google.github.io/osv.dev/data/)도 들어 있다. axios의 그 판을 물어보았다.

```text
$ curl -s https://api.osv.dev/v1/query \
    -d '{"version":"1.14.1","package":{"name":"axios","ecosystem":"npm"}}' \
    | jq -r '.vulns[] | select(.id | startswith("MAL-")) | .id + "  " + .summary'
MAL-2026-2307  Malicious code in axios (npm)
```

이 점검 도구도 남이 만든 코드다. 13장에서 볼 것처럼 똑같이 판을 고정하고 묵혀서 쓴다.

## 5. 출처 증명이 말하는 것

패키지에 서명이 있으면 안심해도 되지 않을까? [4장](/study/security/04-hash-encryption-signature)에서 서명은 누가 만들었고 그 뒤로 바뀌지 않았다는 표시라고 했다. 요즘 패키지에는 한 걸음 더 나아간 것이 붙기도 한다. 어느 저장소의 어느 커밋에서 어떤 빌드로 만들어졌는지를 빌드 서비스가 적고 서명한 기록이다. 이것을 **출처 증명**(provenance)이라고 한다. 앞에서 깐 `semver`로 확인해 보았다.

```text
$ npm audit signatures
audited 1 package in 1s

1 package has a verified registry signature

1 package has a verified attestation
```

둘째 줄이 패키지 저장소의 서명, 셋째 줄이 출처 증명이다. 증명 안에는 이런 것이 적혀 있었다.

| 적힌 것 | 값 |
|---|---|
| 패키지 | `semver@7.8.6` |
| 저장소 | `github.com/npm/node-semver` |
| 빌드 파일 | `.github/workflows/release.yml` |
| 브랜치와 커밋 | `main`, `b37b033b...` |
| 빌드한 곳 | GitHub이 빌려주는 서버 |

모두 어디서 만들어졌는가에 대한 답이다. 안에 든 코드가 안전한가에 대한 말은 한 줄도 없다. TanStack의 악성 판 84개에도 [유효한 출처 증명](https://slsa.dev/blog/2026/05/mini-shai-hulud-what-slsa-can-and-cannot-do)이 붙어 있었다. 적힌 저장소도 빌드 파일도 진짜였다. 빌드가 뚫렸으니, 진짜 공장의 진짜 생산 라인에서 악성 물건이 나온 셈이다. 출처 증명은 어디서 왔는지를 말할 뿐 안전하다고 말해 주지는 않는다.

그래도 쓸모는 있다. 있을 때보다 없을 때 더 많은 것을 알려 준다. Nx는 2025년 8월에도 토큰을 빼앗겨 악성 판이 올라간 적이 있는데, 그 판에는 늘 붙던 출처 증명이 없었다. 회사는 [그것을 보고](https://nx.dev/blog/s1ngularity-postmortem) 자기네 빌드에서 나온 것이 아님을 알아챘다. 다만 증명이 없다고 설치가 막히지는 않는다고도 적었다. 막으려면 받는 쪽에서 켜야 한다. pnpm에는 앞 판들보다 증명이 약해진 판을 거절하는 [설정](https://pnpm.io/settings/dependency-resolution)이 있고, 기본은 꺼져 있다.

```yaml
# pnpm-workspace.yaml
trustPolicy: no-downgrade
```

켜 놓고 `chokidar@4.0.3`을 골라 달라고 해 보았다. 앞서 나온 판에는 증명이 있는데 이 판에는 없는 실제 패키지다.

```text
High-risk trust downgrade for "chokidar@4.0.3" (possible package takeover)
```

이 판이 악성으로 신고된 적은 없다. 증명이 사라진 것은 의심할 단서이지 나쁘다는 판결이 아니다. 그래서 켜 두면 이런 판을 하나씩 확인해 예외로 적는 품이 든다.

## 6. AI가 지어낸 패키지 이름

지금까지는 진짜 이름이 뚫린 이야기였다. 처음부터 없던 이름이 문이 될 수도 있다. AI 코딩 도구에게 어떤 일을 해 주는 패키지를 추천해 달라고 하면 그럴듯한 이름이 나오는데, 그 이름이 세상에 없을 때가 있다. 연구자들이 모델 열여섯 개로 코드 57만 6천 개를 만들게 하니, 거기에 나온 패키지의 [19.7%가 없는 이름](https://arxiv.org/abs/2406.10279)이었다. 2024년 1월까지 나온 모델로 잰 값이라 지금 쓰는 도구는 다를 수 있다.

이 이름들이 위험해질 수 있는 까닭은 되풀이되기 때문이다. 같은 질문을 열 번 했더니 지어낸 이름의 43%가 열 번 모두 나왔다. 무엇을 지어낼지 미리 알 수 있다면, 누군가 그 이름을 먼저 차지하고 악성 코드를 넣어 둘 수 있다. 이런 수법을 slopsquatting이라고 부른다. AI가 쏟아 낸 글을 낮춰 부르는 slop과, 남이 쓸 이름을 먼저 차지하는 squatting을 붙인 말이다.

다만 겁을 부풀리지는 말자. 2026년 12월까지 이 수법으로 뚫렸다고 확인된 사고는 찾지 못했다. 확인된 것은 그럴 수 있다는 시연이다. 한 연구자가 AI가 지어낸 이름으로 해롭지 않은 패키지를 올려 두니 [석 달 동안 3만 번 넘게](https://www.aikido.dev/blog/slopsquatting-ai-package-hallucination-attacks) 내려받아졌다. 이것을 전한 보안 회사는 같은 수법처럼 보이는 악성 패키지도 보았지만, 정말 그것을 노렸는지는 증명할 수 없다고 적었다. 2026년에 [다시 잰 연구](https://www.infoworld.com/article/4200884/top-ais-invent-same-fake-pypl-and-npm-package-names.html)는 다섯 모델이 똑같이 지어낸 이름 127개를 찾았다. 아직 심사를 거치지 않은 연구이고, 그 이름이 공격에 쓰인 증거는 나오지 않았다.

막는 법은 새것이 아니다. 처음 보는 이름은 들이기 전에 언제 생겼고 누가 만드는지 본다.

```text
$ npm view semver time.created repository.url
time.created = '2011-02-12T00:20:25.690Z'
repository.url = 'git+https://github.com/npm/node-semver.git'
```

없는 이름이면 `E404`로 끝나니 차라리 안전하다. 조심할 것은 답은 나오는데 만든 지 며칠 되지 않은 이름이다. 4절의 유예와 설치 스크립트 차단은 사람이 고른 이름에도, AI가 지어낸 이름에도 똑같이 걸린다. AI 도구가 패키지를 스스로 깔게 둔다면 더더욱 이 둘부터 켜 둔다. 도구에게 어디까지 맡길지는 [23장](/study/security/23-ai-agents)에서 정한다.

## 7. 악성 판을 받았다면

쓰는 패키지가 뚫렸다는 소식은 어느 날 갑자기 온다. 그때 먼저 펴는 것이 잠금 파일이다. 지금 파일에 그 판이 없어도 지난 며칠 사이에 들어왔다 나갔을 수 있으니 이력까지 찾는다.

```bash
git log --oneline -S 'axios-1.14.1.tgz' -- package-lock.json
```

커밋이 하나라도 나오면 그동안 이 저장소에서 설치를 돌린 컴퓨터는 모두 뚫린 것으로 본다. 개발자의 노트북도, 빌드 서버도 들어간다. 패키지를 지우는 것으로 끝나지 않는다. 깔리는 순간 이미 돌았을 수 있기 때문이다. axios의 안내도 그 컴퓨터에 있던 [비밀값과 토큰을 모두 바꾸라고](https://github.com/axios/axios/issues/10636) 했다. 바꾸는 순서는 [8장](/study/security/08-secrets-and-leftover-access) 5절에 있다.

소식보다 먼저 알 길도 있다. 설치는 패키지 저장소에만 말을 걸면 되는 일이라, 설치하는 동안 다른 주소로 나가는 연결은 이상한 신호다(추론). 아무도 돌리지 않은 배포나 지워진 실행 기록도 그렇다. GitHub의 Dependabot도 저장소가 쓰는 의존성이 악성으로 신고되면 알려 주는데, [직접 켜야 하는 기능이라](https://blog.github.com/changelog/2026-07-28-dependabot-alerts-on-malicious-packages-across-more-ecosystems/) 새싹농장은 켜 두었다. 이런 신호를 한자리에 모으는 법은 [27장](/study/security/27-detection)에 있다.

::: tip 오늘 할 수 있는 것
- 쓰는 패키지 관리자에 사흘 유예를 적는다. npm이라면 `npm -v`가 11.10 이상인지 보고 `.npmrc`에 `min-release-age=3`을 적는다. 그다음 방금 새 판이 나온 패키지로 정말 옛 판을 고르는지 본다.
- 빌드 서버가 `npm install`을 돌리고 있으면 `npm ci`로 바꾼다. Gradle이라면 `./gradlew --write-verification-metadata sha256 help`를 돌려 생긴 파일을 커밋한다.
- `code --list-extensions --show-versions`로 편집기의 확장을 뽑아 쓰지 않는 것을 지운다.
:::

::: tip 핵심 정리
- 몇 개를 골라도 수십, 수백 개가 따라오고, 거기에 새 판을 올릴 수 있는 계정을 모두 믿게 된다. 설치하는 것만으로 남의 코드가 내 권한으로 돌 수도 있다.
- 잠금 파일은 어제 받은 것을 지키고, 유예는 새 판을 올리는 날을 지킨다. 유예는 금세 들키는 악성 판을 비켜 가게 할 뿐 오래 숨는 것은 막지 못한다.
- 설정을 적은 것과 걸린 것은 다르다. 판이 낮거나 자리가 틀리면 도구는 대개 말없이 지나친다. 방금 나온 판으로 시험한다.
- 출처 증명은 어디서 만들어졌는지를 말할 뿐 안전하다고 말해 주지 않는다. 늘 있던 증명이 사라진 것이 더 쓸모 있는 신호다.
- 악성 판을 한 번이라도 깔았다면 지우는 것으로 끝나지 않는다. 그 컴퓨터에 있던 비밀값을 모두 바꾼다.
:::

::: details 확인 문제
1. 새싹농장 웹의 `.npmrc`에는 `min-release-age=3`이 있다. 어제 저녁, 쓰는 패키지의 악성 판이 두 시간 떠 있었다는 소식을 들었다. 동료는 "사흘 유예가 있으니 괜찮다"고 한다. 무엇을 확인하겠는가?
2. 올리려는 새 판에 유효한 출처 증명이 붙어 있다. 유예를 건너뛰어도 되는가?
3. 1절의 사슬에서 새싹농장이 고리 하나만 끊을 수 있다면 어디를 고르겠는가? 끊었는지는 어떻게 확인하겠는가?

**답 가이드**
1. 설정이 있다는 것만으로는 모른다. 빌드 서버와 노트북의 npm이 11.10 이상인지, 명령에 예외를 붙인 적은 없는지 본다. 그리고 잠금 파일과 그 이력에서 문제의 판을 찾는다. 나왔다면 그때 설치를 돌린 컴퓨터의 비밀값을 모두 바꾼다. 나오지 않았다면 방금 새 판이 나온 다른 패키지로 유예가 정말 걸리는지 시험해 둔다.
2. 건너뛰지 않는다. 출처 증명은 그 저장소의 그 빌드에서 만들어졌다는 말까지만 해 준다. TanStack의 악성 판에도 유효한 증명이 있었다. 보안 수정이라서 급하다면 증명이 아니라 공식 공지와 11장의 기한을 보고 그 판만 예외로 둔다.
3. 둘째 고리다. 남의 빌드와 남의 배포 절차는 우리가 고칠 수 없지만, 갓 나온 판을 받지 않는 것은 우리가 정할 수 있다. 도구의 판이 설정을 아는 판인지 보고, 방금 새 판이 나온 패키지에서 옛 판을 고르는지 확인한다.
:::

## 다음 챕터

[빌드와 배포가 뚫릴 때](/study/security/13-ci-cd)에서는 받아 온 코드를 모아 제품으로 만드는 자리, 곧 모든 열쇠를 쥐고 있는 빌드 서버를 다룬다.
