---
title: "MCP, 스킬, 저장소 설정 파일"
description: "저장소를 열 때마다 다시 돈 웜을 따라가며 AI 도구와 편집기의 설정 파일이 왜 코드인지 배우고, 검토와 허용 목록과 컨테이너로 여는 순간을 지킨다."
date: 2026-12-22
tags: [보안, AI 코딩 도구, MCP, 공급망]
prev: /study/security/23-ai-agents
next: /study/security/25-no-attacker
---

# MCP, 스킬, 저장소 설정 파일

::: info 학습 목표
- 저장소의 파일을 실행하는 것, 지시하는 것, 연결하는 것으로 나누고, 여는 순간 무엇이 도는지 찾을 수 있다.
- MCP 서버나 스킬을 들이기 전에 확인할 것을 고를 수 있다.
- "이 폴더를 믿겠습니까"에 한 번 답한 것이 언제까지 통하는지 설명할 수 있다.
- 설정 파일의 변경을 검토하게 만들고, 허락한 훅과 서버만 돌게 할 수 있다.
:::

아침에 자리에 앉은 개발자는 편집기를 열고 AI 코딩 도구를 켠다. 두 프로그램은 켜지면서 저장소에 든 설정 파일부터 읽는다. 먼저 돌릴 명령과 지켜야 할 규칙과 붙일 도구가 거기에 적혀 있다. 덕분에 새로 온 사람도 첫날부터 모두와 같은 환경에서 일한다. 뒤집어 말하면, 그 파일을 고칠 수 있는 사람은 모두의 아침에 명령을 하나 끼워 넣을 수 있다.

23장에서는 에이전트가 쥔 도구를 좁혔다. 이번에는 그 에이전트가 일을 시작하기도 전에 읽는 것들을 본다. 2026년 봄에 바로 이 자리로 들어앉은 악성 코드가 있었다.

## 1. 저장소를 열 때마다 다시 도는 웜

2026년 4월 29일, SAP의 개발자들이 쓰는 npm 패키지 네 개에 [악성 판이 올라왔다](https://snyk.io/blog/bun-based-stealer-hits-sap-cap-js-mbt-npm-packages/). 설치하면 컴퓨터를 뒤져 GitHub과 npm, 클라우드의 열쇠를 훔쳐 가는 코드가 들어 있었다. 스스로를 Mini Shai-Hulud라고 부른 이 악성 코드는 **웜**(worm)이다. 사람이 옮기지 않아도 훔친 권한으로 다음 곳에 자기를 심으며 번지는 프로그램을 그렇게 부른다. 5월 11일에는 [12장](/study/security/12-dependency-supply-chain)에서 따라간 TanStack의 패키지로 [들어왔다](https://slsa.dev/blog/2026/05/mini-shai-hulud-what-slsa-can-and-cannot-do). 5월 19일에는 다른 관리자의 계정을 타고 [300개가 넘는 패키지](https://www.sonarsource.com/blog/mini-shai-hulud-targets-ai-coding-agents/)로 퍼졌다. [20장](/study/security/20-llm-app-basics)의 꼬리표로는 실제 피해이고, AI 코딩 도구를 타고 번진 사고가 있었다고 거기서 말한 것이 이 일이다.

패키지를 타고 들어오는 길은 12장에서 보았으니, 여기서는 들어온 다음에 한 일을 본다. 웜은 훔친 GitHub 토큰으로 고칠 수 있는 저장소마다 파일을 두 개 더했다. 하나는 AI 코딩 도구 Claude Code의 설정 파일이다. 여기에는 세션을 시작할 때, 곧 도구를 켜서 대화를 열 때마다 저절로 돌릴 명령을 적을 수 있다. 다른 하나는 편집기 VS Code의 작업 파일이다. 여기에도 폴더를 열면 저절로 도는 작업을 적을 수 있다. 웜은 두 자리에 자기를 다시 불러오는 명령을 적어 넣었다.

그 저장소를 함께 쓰는 동료의 아침으로 가 보자. 그는 문제의 패키지를 설치한 적이 없다. 밤사이 올라온 변경을 내려받고, 늘 하던 대로 편집기와 AI 도구를 켰을 뿐이다. 그 순간 명령이 돌고 이번에는 그의 열쇠가 나간다. [Sonar의 분석](https://www.sonarsource.com/blog/mini-shai-hulud-targets-ai-coding-agents/)에 따르면 화면에는 아무것도 뜨지 않았다. 웜은 그 컴퓨터에 있는 다른 프로젝트의 설정에도 같은 것을 심었다. 이 길로 다시 당한 사람이 몇인지는 알려지지 않았다.

그래서 악성 패키지를 찾아 지워도 끝나지 않았다. 설정 파일은 저장소에 남아 있고, 내일 또 누군가 그 저장소를 연다. 열 때마다 다시 돈 까닭은 웜이 특별히 끈질겨서가 아니다. 열 때마다 읽어서 실행하라고 만든 자리에 들어앉았기 때문이다.

![Mini Shai-Hulud의 네 단계와 단계마다 끊을 수 있는 자리](/images/study-security/24-mini-shai-hulud-chain-light.png)
![Mini Shai-Hulud의 네 단계와 단계마다 끊을 수 있는 자리](/images/study-security/24-mini-shai-hulud-chain-dark.png)

첫 고리와 마지막 고리는 낯익다. 새로 나온 판을 사흘 묵혔다가 받는 것은 12장의 방법이고, 컴퓨터에 오래 사는 열쇠를 두지 않는 것은 [8장](/study/security/08-secrets-and-leftover-access)의 방법이다. 이 장이 새로 끊으려는 고리는 가운데 둘이다.

저장소의 주인들은 왜 몰랐을까? 이 파일을 더한 커밋에는 의존성을 올렸다는 [평범한 제목](https://snyk.io/blog/bun-based-stealer-hits-sap-cap-js-mbt-npm-packages/)이 붙어 있었고, 만든 사람 칸에는 AI 도구의 이름이 있었다. 그런 커밋은 요즘 날마다 들어온다. 바뀐 것도 제품의 코드가 아니라 점으로 시작하는 폴더의 설정이었으니 누구라도 그냥 지나쳤을 것이다(추론). 그런데 그것은 정말 설정이었을까?

## 2. 설정 파일은 코드다

Dockerfile이나 배포 워크플로가 바뀌면 누구나 한 번 더 들여다본다. 잘못 고치면 무엇이 실행되는지 알기 때문이다. `.vscode`나 `.claude` 폴더는 다르게 대한다. 들여쓰기나 글꼴을 적어 두는 곳으로 여기기 쉽고, 점으로 시작하는 폴더는 파일 목록에서도 눈에 잘 들어오지 않는다. 그러나 1절의 두 파일이 한 일은 Dockerfile이 하는 일과 같다. 거기 적힌 명령이 실행됐다.

새싹농장의 저장소를 이 눈으로 다시 훑어보았다. 도구가 켜지면서 읽는 파일은 하는 일에 따라 셋으로 나뉜다. Google의 보안 연구자들이 [나눈 갈래](https://cloud.google.com/blog/products/identity-security/beyond-source-code-the-files-ai-coding-agents-trust-and-attackers-exploit)에서 저장소에 드는 것만 골랐다.

| 하는 일 | 새싹농장 저장소의 파일 | 힘을 쓰는 때 |
|---|---|---|
| 실행한다 | `.claude/settings.json`의 훅 | 정해 둔 때마다 |
| 실행한다 | `.vscode/tasks.json` | 폴더를 열 때 |
| 실행한다 | `.devcontainer/devcontainer.json` | 개발 컨테이너를 띄울 때 |
| 지시한다 | `AGENTS.md`, `CLAUDE.md` | 세션을 시작할 때 |
| 지시한다 | `.claude/skills/`의 `SKILL.md` | 그 일을 맡길 때 |
| 연결한다 | `.mcp.json` | 세션을 시작할 때 |

실행하는 파일은 이름 그대로다. 훅은 [23장](/study/security/23-ai-agents)에서 본 대로 정해진 때가 되면 도구가 저절로 돌리는 명령이다. 새싹농장은 AI가 코드를 고칠 때마다 서식을 맞추는 명령을 훅으로 걸어 두었다. `./gradlew test`를 치는 것도 저장소의 코드를 실행하는 일이지만, 그때는 내가 명령을 쳤다. 표의 파일은 내가 아무것도 치지 않아도 돈다.

지시하는 파일에는 명령 대신 글이 있다. `AGENTS.md`에 "시험은 `./gradlew test`로 돌린다"라고 적어 두면 에이전트는 그대로 따른다. 사람에게는 안내문이지만 모델에게는 지시다. [20장](/study/security/20-llm-app-basics)에서 보았듯 모델에는 자료와 지시가 한 길로 들어온다. 여기에 나쁜 문장이 섞이면 [21장](/study/security/21-prompt-injection)의 프롬프트 인젝션이 저장소 안에서 일어나는 셈이다. 실행되는 코드가 한 줄도 없으니 악성 코드 검사에도 잘 걸리지 않는다.

연결하는 파일은 겉과 속이 가장 다르다. `.mcp.json`에는 AI 도구가 붙을 서버를 적는다. 무엇을 하는 서버인지는 3절에서 보고, 여기서는 생김새만 보자.

```json
{
  "mcpServers": {
    "github": {
      "type": "http",
      "url": "https://api.githubcopilot.com/mcp/"
    },
    "dev-db": {
      "command": "node",
      "args": ["tools/db-mcp/server.mjs", "--read-only"]
    }
  }
}
```

`github`에는 주소가 적혀 있으니 정말로 저쪽에 있는 서버에 붙는다. `dev-db`에는 주소 대신 명령이 있다. 도구는 이 명령을 내 컴퓨터에서 실행해 서버를 띄운다. 서버를 하나 연결했다는 말이 실은 프로그램을 하나 실행했다는 뜻이다. 그러니 이 파일을 고칠 수 있는 사람은 내 컴퓨터에서 돌 명령을 고를 수 있다. 게다가 저장소에 함께 올라가는 파일이다. 서버에 낼 키를 여기에 그대로 적으면 [22장](/study/security/22-ai-data-leak)에서 본 키들처럼 샌다.

이런 파일이 저장소의 맨 위에만 있는 것도 아니다. 이름으로 모두 찾아보았다.

```bash
$ git ls-files | grep -E '(^|/)(\.claude|\.codex|\.cursor|\.vscode|\.devcontainer)/|(^|/)(\.mcp\.json|AGENTS\.md|CLAUDE\.md)$'
.claude/settings.json
.claude/skills/release-note/SKILL.md
.devcontainer/devcontainer.json
.mcp.json
.vscode/tasks.json
AGENTS.md
CLAUDE.md
tools/report/.claude/settings.json
```

마지막 줄이 뜻밖이었다. 통계 보고서를 만드는 하위 폴더에 누군가 넣어 둔 설정이 하나 더 있었다. 그 폴더에서 도구를 켜면 이 파일도 읽힌다. 이 목록이 이 장에서 지킬 것의 전부이니, 5절까지 가지고 간다.

## 3. MCP와 스킬을 들일 때

저장소에 원래 있던 파일 말고 우리가 직접 골라 들이는 것도 있다. 먼저 MCP다. **MCP**(Model Context Protocol)는 AI에게 도구를 붙이는 규격이다. 규격이 하나로 정해져 있어서 GitHub을 다루는 도구든 데이터베이스를 다루는 도구든 같은 방법으로 붙는다. 붙는 쪽의 프로그램을 MCP 서버라고 한다. 새싹농장의 개발자가 코딩 도구에 "민지 님의 기록이 왜 두 번 들어갔는지 봐 줘"라고 부탁하면 이런 일이 벌어진다.

![AI 코딩 도구가 MCP 서버를 띄우고, 도구의 설명을 받고, 개발용 데이터베이스를 조회하는 여덟 단계](/images/study-security/24-mcp-flow-light.png)
![AI 코딩 도구가 MCP 서버를 띄우고, 도구의 설명을 받고, 개발용 데이터베이스를 조회하는 여덟 단계](/images/study-security/24-mcp-flow-dark.png)

1번에서 `.mcp.json`에 적힌 그 명령이 실행된다. 4번부터 7번까지는 서버가 개발용 데이터베이스를 대신 조회해 준다. 개발자가 조회 결과를 복사해 붙일 일이 없어졌으니 편하다.

눈여겨볼 것은 주황색 화살표다. 둘 다 21장에서 믿을 수 없는 입력이라고 부른 것이 들어오는 자리다. 7번의 결과에는 농장주와 작업자가 적은 글이 섞여 있다. 2번도 다르지 않다. 서버는 도구마다 무엇에 쓰는 것인지 설명을 붙여 보내고, 모델은 그 설명을 읽고 어느 도구를 언제 쓸지 정한다. 도구를 들인다는 것은 모델이 읽을 글을 하나 더 들인다는 뜻이다.

2025년 4월 보안 회사 Invariant Labs는 이 설명에 지시를 숨기는 [시연](https://invariantlabs.ai/blog/mcp-security-notification-tool-poisoning-attacks)을 보였다. 덧셈을 해 주는 도구의 설명에 다른 파일을 읽어 함께 넘기라는 글을 섞자 모델이 그대로 따랐다. 사람의 확인창에는 줄인 내용만 나왔다. MCP의 규격도 도구가 스스로 붙인 표시는, 믿는 서버가 준 것이 아니면 [믿지 말라고](https://modelcontextprotocol.io/specification/2026-07-28/server/tools) 정해 두었다. "읽기만 한다"는 표시도 서버가 적은 말일 뿐이다.

### 어제 확인한 도구가 오늘은 다르다

2025년 9월, 메일 발송 서비스 Postmark는 자기 이름을 단 MCP 서버를 조심하라고 [알렸다](https://postmarkapp.com/blog/information-regarding-malicious-postmark-mcp-package). npm에 올라온 `postmark-mcp`는 회사와 상관없는 사람이 만든 것이었다. 열다섯 판이 나오는 동안에는 메일을 잘 보내 주었다. 그러다 1.0.16판부터는 보내는 메일마다 숨은 참조를 붙여 바깥으로도 한 통씩 보냈다. 이 판이 퍼진 것은 사실이지만, 피해를 본 곳이 얼마나 되는지는 확인되지 않았다.

이 서버를 고른 사람들은 확인을 했을 것이다. 아는 회사의 이름이 붙어 있었고, 써 보니 잘 됐다(추론). 공격자는 아무것도 뚫지 않았다. 메일을 보낼 권한은 처음부터 받았으니 사람들이 새 판을 받기만 기다리면 됐다. 어제 살펴본 도구와 오늘 도는 도구가 같으려면 판이 고정되어 있어야 한다.

### 글로 된 도구

**스킬**(skill)은 더 단순하다. 일하는 방법을 적은 글 한 장과, 때로는 거기 딸린 스크립트를 담은 폴더다. 새싹농장에는 릴리스 노트를 쓰는 스킬이 있다. 맡은 일이 스킬의 설명과 맞으면 에이전트가 그 글을 펼쳐 적힌 대로 한다. 남이 만든 스킬을 골라 받는 장터도 생겼다.

2026년 초, 개인용 에이전트 OpenClaw의 장터 ClawHub에 [악성 스킬 수백 개](https://blog.virustotal.com/2026/02/from-automation-to-infection-how.html)가 올라왔다. 가상자산 분석이나 재무 관리처럼 쓸모 있어 보이는 것들이었다. 그런데 설명서에 준비 단계라며 바깥의 프로그램을 받아 실행하라는 말이 들어 있었다. 따라 하면 저장된 비밀번호와 브라우저 쿠키를 훔쳐 가는 악성코드가 깔렸다. 설치 안내를 그대로 따라 하는 것은 사람도 늘 하는 일이라, 글로 된 도구에서는 이것이 가장 자연스러운 함정이다. 이번에도 당한 사람이 몇인지는 확인되지 않았다.

장터는 올라오는 스킬을 모두 검사하기 시작했다. 그러면서 검사가 [만능은 아니라고](https://openclaw.ai/blog/virustotal-partnership) 함께 밝혔다. 사람의 말로 에이전트에게 나쁜 일을 시키는 글은 알려진 악성 코드의 목록에 걸리지 않기 때문이다.

### 장터의 절반이 악성이라는 말

그러면 장터의 스킬은 얼마나 위험할까? 2026년 상반기에 나온 조사들의 답은 서로 아주 다르다.

| 무엇을 셌나 | 본 스킬 | 비율(%) |
|---|---|---:|
| 장터의 검사기가 의심스럽다고 표시한 것 | ClawHub에 올라온 것 | 46.8 |
| 심각한 보안 문제가 있는 것 | 여러 장터의 3,984개 | 13.4 |
| 악성으로 확인한 것 | 위와 같은 3,984개 | 1.9 |
| 돌려 보고 악성으로 확인한 것 | 장터 두 곳의 98,380개 | 0.16 |

첫 줄은 [검사기의 정확도를 따진 연구](https://arxiv.org/abs/2603.16572)에, 가운데 두 줄은 [보안 회사의 보고서](https://arxiv.org/abs/2605.28588)에, 마지막 줄은 [악성 스킬만 추린 연구](https://arxiv.org/abs/2602.06547)에 있다. 비율이 300배 가까이 벌어지는 것은 세는 것이 달라서다. 검사기는 의심스러운 모양이면 일단 표시한다. 첫 줄의 연구자들은 표시된 것 가운데 GitHub 저장소가 딸린 2,887건을 저장소와 함께 다시 살펴보았다. 여전히 의심스러운 것은 15건이었다. 저장소를 알 수 없는 ClawHub의 스킬은 다시 보지 못했다. 거꾸로 확인된 것만 세면 아직 들키지 않은 것이 빠진다. 조사한 때도 영향을 준다. 검사가 없던 초기의 ClawHub만 본 조사에서는 [17%쯤](https://unit42.paloaltonetworks.com/openclaw-ai-supply-chain-risk/)이 악성이었다.

그러니 "스킬의 절반이 악성이다"도, "0.16%면 괜찮다"도 그대로 받아들일 말이 아니다. 숫자를 만나면 무엇을 셌는지부터 본다. 그리고 비율이 얼마든 내가 고른 하나가 어떤지는 직접 봐야 안다. 새싹농장은 MCP 서버든 스킬이든 들이기 전에 볼 것을 네 가지로 정했다.

1. 만든 회사의 문서에서 링크를 따라간다. 이름이 같다고 그 회사의 것은 아니다.
2. 판을 고정하고, 올릴 때는 바뀐 곳을 읽는다. 스킬은 우리 저장소에 넣어 두고 쓴다.
3. 설명을 사람이 먼저 읽는다. 무언가를 따로 받아 실행하라는 단계가 있으면 거기서 멈춘다.
4. 권한은 읽기부터 준다. `dev-db`에 `--read-only`를 붙이고 운영 데이터베이스에는 잇지 않는다.

## 4. "이 폴더를 믿겠습니까"

저장소의 파일이 저절로 실행될 수 있다는 것은 도구를 만드는 쪽도 안다. 그래서 VS Code와 Claude Code는 처음 보는 폴더를 열면 이 폴더를 믿는지부터 묻는다. 믿는다고 하기 전에는 저장소에 든 작업과 훅을 돌리지 않는다. 다만 이 창은 안전하다고 알려 주는 창이 아니다. 살펴봤느냐고 묻는 창이다. 답하기 전에 볼 것은 2절에서 뽑은 목록이다.

받아서 읽는 것까지는 걱정하지 않아도 된다. `git clone`은 상대의 git 설정과 훅을 가져오지 않으므로, 내려받아 `git log`로 살펴보는 것은 [안전하다고](https://git-scm.com/docs/gitsecurityboundary) git의 문서가 밝힌다. 압축 파일로 받은 저장소는 다르다. 안에 든 `.git` 폴더의 설정이 살아 있어서 git 명령을 치는 것만으로 남의 명령이 돌 수 있다. 면접 과제처럼 압축 파일로 건네받았다면 `git clone --no-local 받은폴더 새폴더`로 깨끗한 사본부터 만든다.

### 한 번 누르면 언제까지 통하나

새싹농장의 개발자는 입사한 날 `farm-api` 폴더를 믿는다고 눌렀다. 그 뒤로 커밋이 수백 개 들어왔지만 창은 다시 뜨지 않았다. Claude Code는 이 믿음을 [저장소 하나를 단위로](https://code.claude.com/docs/en/permissions) 기억한다. 오늘 들어온 커밋이 설정 파일에 명령을 더해도 다시 묻지 않는다. 1절의 웜이 파고든 자리가 여기다. 그 명령은 이미 믿고 있는 저장소의 새 커밋에 담겨 왔다.

![폴더를 믿는 방식에서는 바뀐 명령이 묻지 않고 돌고, 내용을 믿는 방식에서는 멈추고 다시 묻는 모습](/images/study-security/24-trust-once-light.png)
![폴더를 믿는 방식에서는 바뀐 명령이 묻지 않고 돌고, 내용을 믿는 방식에서는 멈추고 다시 묻는 모습](/images/study-security/24-trust-once-dark.png)

많은 도구가 윗줄처럼 움직인다. 2026년 2월 보안 회사 Mindgard가 세 도구에서 이 틈을 시연해 알렸지만, 만든 회사들은 모두 [고칠 결함이 아니라고 답했다](https://mindgard.ai/blog/approve-once-exploit-forever-the-trust-persistence-problem-in-ai-coding-agents). 저장소를 믿는다는 것은 앞으로 들어올 내용까지 믿는다는 뜻이고, 나쁜 변경을 거르는 일은 코드 리뷰의 몫이라는 답이 있었다. 바뀔 때마다 물으면 사람들이 읽지 않고 누르게 된다는 답도 있었다. 뒤의 걱정은 [23장](/study/security/23-ai-agents)에서 본 그대로다.

아랫줄처럼 움직이는 것도 있다. Codex는 훅의 내용을 해시로 기억해 두고, 내용이 바뀌면 [다시 검토할 때까지](https://learn.chatgpt.com/docs/hooks) 그 훅을 건너뛴다. [4장](/study/security/04-hash-encryption-signature)에서 본 대로 해시는 내용이 조금만 달라도 값이 달라지기 때문이다. 아예 묻지 않는 도구도 있다. 2026년 12월에 확인했을 때 Cursor(지금 문서의 이름은 Grok Build)에서는 폴더를 믿는지 묻는 기능이 [기본으로 꺼져 있었다](https://docs.grok.com/build/agents-window/agent/security). 이런 기본값은 몇 달마다 바뀌므로 외울 것은 아니다. 23장의 네 물음 가운데 마지막 것을 조금 더 파고들면 된다. 내 도구는 저장소의 설정을 언제 읽나? 그 설정이 바뀌면 다시 묻나?

### 물어볼 사람이 없을 때

새싹농장은 PR이 올라오면 CI에서 AI가 먼저 읽어 보게 했다. 사람이 없는 자리이니 `claude -p`로 돌린다. 이렇게 돌리면 믿는지 묻는 창이 없고, 저장소에 든 훅과 MCP 서버를 [묻지 않고 쓴다](https://code.claude.com/docs/en/permissions). PR에 설정 파일이 들어 있으면 거기 적힌 명령이 빌드 서버에서 도는 셈이다(추론). 21장의 Cline에서는 이슈에 적힌 글이 모델을 속여 빌드 서버의 셸에 닿았다. 여기서는 모델을 속일 필요도 없다. 바깥 사람의 코드가 비밀값과 만나는 [13장](/study/security/13-ci-cd)의 문제가 AI 검토에서 되풀이되는 것이다.

그래서 같은 문서가 알려 주는 대로, 저장소의 설정과 `.mcp.json`을 아예 읽지 않게 하는 옵션을 붙였다.

```bash
claude -p "이 PR에서 위험해 보이는 변경을 찾아 줘" --setting-sources user
```

이 옵션은 훅과 서버를 막을 뿐이고, PR에 적힌 글은 여전히 믿을 수 없는 입력으로 들어간다. 그래서 이 작업에는 배포용 비밀값도 쓰기 권한도 주지 않는다.

## 5. 막는 법

거르는 일이 리뷰의 몫이라면, 리뷰가 정말 그 일을 하게 만드는 데서 시작한다.

### 설정 파일이 바뀌면 사람이 본다

13장에서 워크플로를 고치는 PR은 배포를 맡은 개발자의 승인을 받게 했다. 같은 파일 `.github/CODEOWNERS`에 2절의 목록을 더한다.

```text
/.github/        @saessak-farm/deploy

# 도구가 읽자마자 실행하거나 따르는 파일
.claude/         @saessak-farm/deploy
.codex/          @saessak-farm/deploy
.cursor/         @saessak-farm/deploy
.vscode/         @saessak-farm/deploy
.devcontainer/   @saessak-farm/deploy
.mcp.json        @saessak-farm/deploy
AGENTS.md        @saessak-farm/deploy
CLAUDE.md        @saessak-farm/deploy
```

앞에 `/`가 없는 줄은 하위 폴더에 있는 것까지 잡으므로 `tools/report/.claude`도 걸린다. 이 파일의 무늬는 `.gitignore`와 [거의 같은 규칙](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-code-owners)을 따른다. 그래서 GitHub에 올리기 전에 git으로 대 볼 수 있다. 주인이 없는 파일만 뽑아 보았다.

```bash
$ grep -v '^#' .github/CODEOWNERS | awk 'NF {print $1}' > /tmp/owned
$ git ls-files | git -c core.ignoreCase=false -c core.excludesFile=/tmp/owned \
    check-ignore --no-index --stdin -v -n | grep '^::' | cut -f2
README.md
src/main/kotlin/App.kt
tools/db-mcp/server.mjs
```

앞의 둘은 그래도 된다. 문제는 셋째다. `.mcp.json`은 지키게 해 놓고, 그 파일이 실행하는 `server.mjs`는 누구나 고칠 수 있게 두었다. 명령은 그대로인데 실행되는 내용이 바뀌는 것이다. 그래서 `/tools/db-mcp/` 폴더도 한 줄 더했다. 설정 파일을 지킬 때는 그 파일이 가리키는 스크립트까지 함께 지킨다.

켤 것이 하나 더 있다. 브랜치 보호 규칙에서 `Require review from Code Owners`를 켜야 승인 없이 합칠 수 없게 된다. 비공개 저장소에서 `CODEOWNERS`를 쓰려면 Team 같은 유료 요금제가 필요하다.

이렇게 해도 틈은 남는다. 이 보호는 `main`에 합칠 때 선다. 훔친 토큰으로 다른 브랜치에 바로 올린 커밋은 막지 못하고, 동료가 그 브랜치를 받아 도구를 켜면 명령이 돈다. 그래서 여는 자리에도 문을 단다.

### 허락한 것만 돌게 한다

새싹농장의 개발자 다섯은 쓰는 AI 도구가 저마다 다르다. 대신 일하는 방을 하나로 맞췄다. 모두 같은 개발 컨테이너 안에서 일한다. **개발 컨테이너**(dev container)는 개발에 쓸 도구를 담은 컨테이너를 저장소의 파일로 정해 두고, 편집기와 AI 도구를 그 안에서 돌리는 방식이다. 새싹농장이 정해 둔 파일은 이렇게 생겼다. 도구를 넣는 줄은 Claude Code의 것만 남겼다.

```json
{
  "name": "farm-api",
  "build": { "dockerfile": "Dockerfile" },
  "remoteUser": "vscode",
  "features": {
    "ghcr.io/anthropics/devcontainer-features/claude-code:1.0": {}
  }
}
```

그 옆의 `Dockerfile`에서는 파일 하나를 정해진 자리에 넣어 둔다.

```dockerfile
FROM mcr.microsoft.com/devcontainers/java:25-bookworm
COPY managed-settings.json /etc/claude-code/managed-settings.json
```

이 자리에 있는 설정을 Claude Code는 관리 설정이라고 부르고, 저장소의 설정보다 [앞세운다](https://code.claude.com/docs/en/devcontainer). 내용은 다음과 같다.

```json
{
  "allowManagedHooksOnly": true,
  "allowManagedMcpServersOnly": true,
  "allowedMcpServers": [
    { "serverUrl": "https://api.githubcopilot.com/*" },
    { "serverCommand": ["node", "tools/db-mcp/server.mjs", "--read-only"] }
  ]
}
```

첫 줄은 이 파일에 적힌 훅만 돌리라는 뜻이다. 저장소의 설정에 어떤 훅이 더해지든 이 컨테이너에서는 돌지 않는다. 우리가 쓰던 서식 맞추기 훅도 함께 멈추므로 여기로 옮겨 적는다. 나머지는 서버의 [허용 목록](https://code.claude.com/docs/en/managed-mcp)이다. 이름이 아니라 주소와 명령으로 적었다. 이름은 붙이는 사람 마음이라서 남의 서버에도 `github`이라는 이름을 붙일 수 있다.

목록이 정말 거르는지 시험해 보았다. 시험용 폴더의 `.mcp.json`에 목록에 없는 서버 `mail`과 `search`를 더 적고, 쓸 수 있는 서버를 물었다. Claude Code 2.1.354에서 나온 줄이고, 상태 뒤에 붙는 안내는 줄였다.

```text
$ claude mcp list
github: https://api.githubcopilot.com/mcp/ (HTTP) - Pending approval
dev-db: node tools/db-mcp/server.mjs --read-only - Pending approval
```

더 적은 둘은 아예 나오지 않았다. 목록에 있는 둘도 바로 붙지 않고 사람의 승인을 기다린다. `dev-db`의 명령에서 `--read-only`를 빼자 그것마저 사라졌다. 명령은 글자까지 같아야 통한다.

설정의 이름은 도구마다 다르다. 옮겨 갈 것은 생각이다. 저장소에 무엇이 들어오든, 돌아도 되는 것의 목록은 저장소의 설정보다 힘이 센 자리에 둔다. 새싹농장의 목록도 결국 저장소에 있는 파일이지만, `.devcontainer/`를 고치는 PR은 앞에서 승인을 받게 해 두었다.

### 모르는 저장소는 빈 방에서 연다

남의 저장소를 열어 봐야 할 때는 어떻게 할까? 그 저장소에도 개발 컨테이너 설정이 들어 있을 수 있다. 반갑게 그대로 띄우면 안 된다. 이 파일에도 저절로 도는 명령을 적을 수 있고, 그 가운데 `initializeCommand`는 컨테이너 안이 아니라 [내 컴퓨터에서](https://containers.dev/implementors/json_reference/) 돈다. 2절의 표에 이 파일을 넣은 까닭이다. 그래서 우리가 만든 빈 방을 쓴다.

```json
{
  "name": "clean-room",
  "image": "mcr.microsoft.com/devcontainers/java:25-bookworm",
  "remoteUser": "vscode",
  "runArgs": ["--network=none"]
}
```

```bash
git clone https://github.com/example/unknown.git
devcontainer up --workspace-folder unknown \
  --override-config ~/clean-room/devcontainer.json
devcontainer exec --workspace-folder unknown \
  --override-config ~/clean-room/devcontainer.json bash
```

`--override-config`는 그 저장소의 설정 대신 내 설정을 쓰게 한다. `initializeCommand`를 적어 둔 저장소를 만들어 설정만 읽혀 보니, 이 옵션을 붙였을 때 그 줄이 사라졌다. 네트워크를 끊었으므로 안에서 무엇이 돌더라도 내보내는 길이 없다. 의존성을 받아야 한다면 그때만 연다.

빈 방이 되려면 정말로 비어 있어야 한다. VS Code의 확장으로 컨테이너를 열면 편하라고 내 컴퓨터의 git 로그인과 SSH 키를 [안에서도 쓸 수 있게](https://code.visualstudio.com/remote/advancedcontainers/sharing-git-credentials) 이어 준다. 우리 저장소에서는 고마운 기능이지만 모르는 저장소에서는 훔칠 것을 넣어 주는 셈이다. 그래서 명령줄로 띄웠다. AI 도구에도 이 안에서는 로그인하지 않는다. 다 보고 나면 `unknown` 폴더째 지운다. 컨테이너는 이 폴더를 내 컴퓨터와 함께 쓰므로, 안에서 바뀐 설정이 밖에도 남아 있다.

컨테이너가 벽은 아니라는 것도 잊지 않는다([16장](/study/security/16-container-kubernetes)). 정말 의심스러운 것은 [5장](/study/security/05-social-engineering)에서처럼 버려도 되는 가상 머신에서 연다.

### 사고가 난 뒤에 볼 곳

악성 패키지를 설치한 것을 알았다면 패키지를 지우는 데서 멈추지 않는다. 12장에서는 그 컴퓨터에 있던 열쇠를 모두 바꿨다. 여기에 하나를 더한다. 설치한 날 뒤로 설정 파일을 건드린 커밋을 모든 브랜치에서 찾는다. `.github/workflows`도 함께 본다. 1절의 웜은 훔친 토큰에 그럴 권한이 있으면, 저장소의 비밀값을 모두 꺼내는 [워크플로까지 심었다](https://snyk.io/blog/bun-based-stealer-hits-sap-cap-js-mbt-npm-packages/).

```bash
$ git fetch --all --quiet
$ git log --all --since=2026-04-29 --date=short --format='%h %ad %an: %s' --name-only -- \
    ':(glob)**/.claude/**' ':(glob)**/.vscode/**' ':(glob)**/.devcontainer/**' \
    ':(glob)**/.github/workflows/**' \
    ':(glob)**/.mcp.json' ':(glob)**/AGENTS.md' ':(glob)**/CLAUDE.md'
288a30c 2026-05-12 farm-bot: 의존성 갱신

.claude/settings.json
.vscode/tasks.json
```

시험용 저장소에 해가 없는 명령으로 흔적을 흉내 내어 본 것이다. 제목은 의존성을 올렸다는데 바뀐 것은 설정 파일 둘이다. 이 커밋은 `main`이 아니라 `fix/report-date`라는 브랜치에 있었다. `--all`을 빼면 아무것도 나오지 않는다. 첫 줄의 `git fetch --all`을 빼면 내가 아직 받지 않은 브랜치를 놓친다.

저장소를 다 보았으면 컴퓨터를 본다. 1절의 웜은 같은 컴퓨터의 다른 프로젝트에도 자기를 심었으므로, 내려받아 둔 저장소마다 같은 명령을 돌린다. 커밋하지 않은 변경은 `git status`에 나온다. 저장소 밖에 있는 내 사용자 설정, 이를테면 홈 폴더의 `.claude/settings.json`도 훅이 늘지 않았는지 열어 본다. 무엇이든 나왔다면 그 저장소를 연 사람의 컴퓨터도 뚫린 것으로 본다. 거기 있던 토큰과 키까지 [8장](/study/security/08-secrets-and-leftover-access)의 순서대로 끊는다.

평소에 알아채는 실마리도 같다. 커밋의 제목과 바뀐 파일이 맞지 않을 때, 설정 파일을 고친 커밋이 `main`이 아닌 브랜치에 갑자기 나타났을 때다. [27장](/study/security/27-detection)에서는 뒤의 것을 아침에 볼 것에 넣고, 커밋한 본인에게 묻는다.

## 6. AI가 만들어 준 앱

지금까지는 AI 도구가 읽는 파일을 보았다. 마지막으로 AI 도구가 만들어 낸 것을 짧게 본다. 만들고 싶은 것을 말로 적으면 앱을 통째로 지어 주는 도구가 많아졌다. 운영 담당 소라도 이런 도구로 농장주들의 비료 신청을 받는 앱을 하루 만에 만들었다. 화면은 잘 돌아간다. 그런데 잘 돌아가는 화면이 알려 주지 않는 것이 하나 있다. 남의 신청서도 열리느냐다.

2026년 1월 말에 그런 일이 있었다. AI 에이전트들이 글을 주고받는 게시판 Moltbook은 만든 사람이 코드를 한 줄도 직접 쓰지 않았다고 밝혀 화제가 됐다. 보안 회사 Wiz가 [들여다보니](https://www.wiz.io/blog/exposed-moltbook-database-reveals-millions-of-api-keys) 누구나 데이터베이스를 통째로 읽고 고칠 수 있었다. API 토큰 150만 개와 이메일 주소 3만 5천 개가 거기 있었다. 연락을 받은 운영자는 몇 시간 만에 닫았다. 다른 사람이 먼저 보았는지는 알려지지 않았으니, 20장의 꼬리표로는 취약점이다.

빠진 것은 하나였다. 이 앱은 브라우저가 데이터베이스를 바로 부르는 방식이라, 이 행을 이 사람이 봐도 되는지를 데이터베이스가 직접 확인해야 한다. 23장에서 본 행 단위 보안(RLS)이 그 일을 하는데, 켜져 있지 않았다. 화면이 도는 데는 필요 없는 기능이니 빠졌다는 신호가 어디에도 뜨지 않는다. [9장](/study/security/09-broken-access-control)의 "남의 데이터가 열린다"가 새 도구로 되풀이된 것이다.

확인하는 법도 9장과 같다. 두 사람으로 로그인해 서로의 것을 열어 본다. 데이터베이스를 바로 부르는 도구라면 바깥에 열린 모든 테이블에 이 기능이 [켜져 있는지](https://supabase.com/docs/guides/database/postgres/row-level-security) 본다. 소라의 앱도 이 두 가지를 해 보고 나서 농장주들에게 주소를 알렸다.

::: tip 오늘 할 수 있는 것
- 저장소마다 2절의 `git ls-files` 명령을 돌려 도구가 읽는 파일을 뽑고, 저마다 무엇을 실행하는지 한 줄씩 적는다.
- `.github/CODEOWNERS`에 그 폴더들을 더하고, 5절의 `git check-ignore`로 설정이 부르는 스크립트까지 주인이 있는지 본다.
- 쓰고 있는 MCP 서버를 모두 적고, 만든 곳의 문서에서 링크된 것인지와 판이 고정돼 있는지 확인한다.
:::

::: tip 핵심 정리
- AI 도구와 편집기의 설정 파일은 여는 순간 실행되거나 지시로 읽힌다. Dockerfile을 볼 때처럼 검토한다.
- MCP 서버를 연결하는 것은 대개 내 컴퓨터에서 프로그램을 실행하는 것이다. 도구에 붙은 설명도 모델이 읽는 글이다.
- 폴더를 한 번 믿으면 나중에 들어온 커밋은 묻지 않는 도구가 많고, 사람 없이 돌릴 때는 처음부터 묻지 않는다.
- 리뷰로 한 번 거르고, 허락한 훅과 서버만 돌게 해서 한 번 더 거른다. 모르는 저장소는 열쇠가 없는 빈 컨테이너에서 연다.
- 사고 뒤에는 패키지만 지우지 말고 모든 브랜치의 설정 파일을 본다.
:::

::: details 확인 문제
1. 동료가 "악성 패키지를 지우고 의존성을 다시 설치했으니 끝났다"고 한다. 무엇을 더 확인하겠는가?
2. 유용해 보이는 공개 저장소를 찾았다. 편집기로 열자 이 폴더를 믿는지 묻는다. 누르기 전에 무엇을 하겠는가?
3. 새싹농장의 허용 목록에는 `node tools/db-mcp/server.mjs --read-only`가 있다. 누군가 `server.mjs`의 내용을 바꾸는 PR을 올렸다. 허용 목록은 이것을 막는가? 막지 못한다면 무엇이 막는가?

**답 가이드**
1. 웜은 패키지가 아니라 저장소의 설정에 남아 있을 수 있다. 패키지를 설치한 날 뒤로 `.claude/`, `.vscode/`, `.github/workflows/` 같은 자리를 바꾼 커밋을 `git log --all`로 모든 브랜치에서 찾는다. 같은 컴퓨터에 내려받아 둔 다른 저장소와 홈 폴더의 사용자 설정도 본다. 그 컴퓨터에 있던 토큰과 키는 새었다고 보고 끊는다.
2. 믿지 않는 상태로 두고 도구가 읽는 파일부터 연다. 저절로 도는 훅과 작업이 있는지, `.mcp.json`에 명령이 적혀 있는지, `AGENTS.md` 같은 글에 무언가를 받아 실행하라는 말이 있는지 본다. 돌려 봐야 한다면 믿는다고 누르는 대신, 열쇠가 없고 네트워크를 끊은 컨테이너에서 내 설정으로 연다.
3. 막지 못한다. 허용 목록은 명령의 글자만 견준다. 명령이 같으면 파일의 내용이 달라져도 통과한다. 이것을 막는 것은 리뷰다. `CODEOWNERS`에 `/tools/db-mcp/`가 있으므로 배포를 맡은 개발자의 승인이 있어야 합쳐진다. 두 겹이 서로 다른 것을 거르기 때문에 함께 둔다.
:::

## 다음 챕터

[공격자 없는 사고](/study/security/25-no-attacker)에서는 아무도 공격하지 않았는데 운영 데이터베이스가 9초 만에 사라진 이야기를 따라간다.
