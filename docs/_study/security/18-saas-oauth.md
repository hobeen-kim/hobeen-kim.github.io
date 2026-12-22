---
title: "연동된 서비스를 타고"
description: "상담 챗봇 회사 한 곳이 뚫려 고객사 수백 곳의 자료가 나간 사고를 따라가고, 연결을 맡긴 쪽과 남의 토큰을 맡은 쪽이 할 일을 나눠 정한다."
date: 2026-12-22
tags: [보안, SaaS, OAuth, 토큰]
prev: /study/security/17-lateral-movement
next: /study/security/19-ransomware
---

# 연동된 서비스를 타고

::: info 학습 목표
- 연동 업체 한 곳의 사고가 여러 고객사로 번지는 과정을 단계로 설명할 수 있다.
- 비밀번호를 바꿔도 연결이 끊기지 않는 까닭을 설명하고, 무엇을 끊어야 하는지 고를 수 있다.
- 우리 서비스에 붙어 있는 연결을 찾아 좁히거나 끊을 수 있다.
- 고객의 토큰을 맡은 서비스가 미리 갖출 것을 설계할 수 있다.
- 업체를 고를 때 물을 것과, 어떤 답이면 되는지를 정할 수 있다.
:::

17장의 공격자는 한 회사 안에서 옆 서버로 옮겨 다녔다. 이번에는 회사와 회사 사이를 건너간다. 그 길은 공격자가 뚫은 것이 아니라 우리가 놓은 것이다. 새로 들인 서비스의 설정 화면에서 "연결" 단추를 누를 때마다 길이 하나씩 생긴다.

이 이야기에는 자리가 둘 있다. 단추를 누른 쪽과, 누르라고 단추를 만든 쪽이다. 새싹농장은 둘 다에 앉아 있고, 이 글을 읽는 사람도 대개 그럴 것이다. 앞의 세 절에서 사고를 함께 읽고, 4절에서는 누른 쪽이, 5절에서는 만든 쪽이 할 일을 정한다.

## 1. 챗봇 회사에서 고객 수백 곳으로

2025년 8월 23일, 인터넷 인프라 회사 Cloudflare가 거래처의 연락을 받았다. 고객의 문의를 관리하려고 쓰는 Salesforce에서 이상한 활동이 있었다는 것이다. 살펴보니 [문의 기록이 이미 통째로 나간 뒤](https://blog.cloudflare.com/response-to-salesloft-drift-incident/)였다. 마지막으로 자료가 나간 것이 8월 17일이니 엿새가 지나 있었다.

Cloudflare의 서버가 뚫린 것도, 직원이 속은 것도 아니었다. Salesforce에 구멍이 있던 것도 아니다. 뚫린 곳은 홈페이지에 붙여 둔 상담 챗봇 Drift를 만드는 회사였다.

이야기는 다섯 달 앞에서 시작한다. 2025년 3월부터 6월 사이, 누군가 챗봇 회사 Salesloft의 GitHub 계정에 들어와 저장소를 내려받았다. 계정이 어떻게 뚫렸는지는 회사가 공개한 [조사 요약](https://trust.salesloft.com/?uid=Update+on+Mandiant+Drift+and+Salesloft+Application+Investigations)에 나오지 않는다. 공격자는 이어서 챗봇이 도는 AWS 환경으로 넘어갔고, 거기서 고객사들이 맡긴 토큰을 손에 넣었다. 챗봇이 상담 내용을 고객사의 Salesforce에 적어 넣을 수 있도록 고객사마다 내준 것이다. 토큰은 프로그램이 비밀번호 대신 내미는 허가증이라고 보면 된다.

8월 8일부터 열흘 동안 공격자는 이 토큰으로 고객사들의 Salesforce에 들어가 자료를 내려받았다. 이 사고를 분석한 Google의 위협 정보팀은 영향을 받았을 수 있는 조직이 [700곳이 넘는다고](https://cyberscoop.com/salesforce-salesloft-drift-attack-spree-google/) 했다. 피해가 확인된 수는 아니다. Cloudflare의 발표로는 공격자가 며칠에 걸쳐 자료의 크기와 구조를 살핀 다음, 17일에 3분 남짓 만에 문의 글을 모두 가져갔다.

공격자가 찾은 것은 문의 글이 아니라 그 속에 든 열쇠였다. 사람들은 문제를 설명하다가 접속키나 비밀번호를 그대로 붙여 넣기도 한다. Google은 공격자가 AWS의 접속키 같은 것을 골라 찾았다고 보았다. Cloudflare도 빠져나간 글을 스스로 뒤져 자사의 API 토큰 104개를 찾아내고 모두 바꿨다. 8월 20일에 챗봇 회사와 Salesforce가 토큰을 한꺼번에 끊고서야 공격자가 드나들던 길이 막혔다.

![Drift 사고의 네 단계와 단계마다 끊을 수 있던 자리](/images/study-security/18-drift-chain-light.png)
![Drift 사고의 네 단계와 단계마다 끊을 수 있던 자리](/images/study-security/18-drift-chain-dark.png)

그림에서 앞의 두 고리는 챗봇 회사 안에서, 뒤의 두 고리는 고객사 쪽에서 벌어졌다. 그래서 끊을 자리도 두 회사에 나뉘어 있다.

고객사들이 별난 일을 한 것은 아니다. 상담 내용을 손으로 옮겨 적지 않으려고 "연결"을 한 번 눌렀을 뿐이다. 그래도 Cloudflare는 우리가 고른 도구의 책임은 우리에게 있다고 적었다. 그 책임을 지려면 단추를 눌렀을 때 무슨 일이 생기는지부터 알아야 한다.

## 2. "연결" 단추를 누르면 일어나는 일

새싹농장이 같은 챗봇을 붙인다고 해 보자. 설정 화면에서 "연결"을 누르면 문의를 모아 둔 서비스의 화면이 열리고, 이 챗봇이 문의 기록을 읽고 쓰게 해 줄지 묻는다. "허용"을 누르면 그 서비스는 챗봇 회사에 토큰을 내준다. 비밀번호를 알려 주지 않고 일만 맡기는 이 방식이 OAuth이고, 원리는 [OAuth 스터디 4장](/study/oauth/04-what-oauth-solves)이 설명한다. 여기서 볼 것은 하나다. 그 토큰은 어디에 놓일까?

![여러 고객사의 토큰이 챗봇 회사 한 곳에 모이고, 훔친 토큰으로 고객사마다 들어가는 모습](/images/study-security/18-token-store-light.png)
![여러 고객사의 토큰이 챗봇 회사 한 곳에 모이고, 훔친 토큰으로 고객사마다 들어가는 모습](/images/study-security/18-token-store-dark.png)

토큰은 챗봇 회사의 서버에 저장된다. 새싹농장의 것만이 아니라 챗봇을 붙인 모든 회사의 토큰이 같은 곳에 쌓인다. 공격자의 자리에서 보면 고객사를 하나씩 뚫을 까닭이 없다. 가운데 상자 하나를 열면 오른쪽의 문이 모두 열린다. 게다가 토큰은 훔친 사람에게 편한 성질을 셋이나 갖고 있다.

첫째, 토큰을 쓸 때는 로그인 화면이 나오지 않는다. 비밀번호와 다중 인증은 연결하던 날 한 번 지나갔고, 그 뒤로는 토큰만 내밀면 된다. 직원 모두가 보안 키로 로그인하는 회사라도 이 문에서는 아무도 보안 키를 묻지 않는다.

둘째, 비밀번호를 바꿔도 대개 그대로 살아 있다. Google을 예로 들면, 비밀번호를 바꿀 때 함께 끊기는 것은 [메일 권한이 든 토큰](https://developers.google.com/identity/protocols/oauth2)이다. 사고 소식을 듣고 비밀번호부터 바꾸는 사람이 많지만 그것으로는 문이 닫히지 않는다. 연결 자체를 끊어야 한다. 금방 끝나는 액세스 토큰만 끊고, 새 토큰을 계속 받아 오는 리프레시 토큰을 남겨 두어도 소용없다. 두 토큰의 차이는 [OAuth 스터디 9장](/study/oauth/09-token-lifecycle)에 있다.

셋째, 기록에는 늘 오던 챗봇으로 남는다. 새벽 세 시에 문의 글을 통째로 읽어 가도 이름은 챗봇이다.

이 셋은 결함이 아니다. 사람이 자는 동안에도 챗봇이 일하려면 있어야 하는 성질이다. 그러니 토큰을 없앨 수는 없고, 맡기는 양과 통하는 기간과 쓸 수 있는 자리를 줄여야 한다. 그 가운데 기간이 얼마나 중요한지는 다음 두 사고가 보여 준다.

## 3. 열 달 뒤 같은 일

Drift 사고가 널리 알려진 뒤에도 같은 모양의 일이 되풀이됐다. 열 달 뒤인 2026년 6월 11일, 경쟁사 정보를 모아 주는 서비스 Klue의 연동 프로그램에 낯선 코드가 들어갔다. 회사 발표로는 공격자가 [예전에 새어 나간 GitHub 토큰](https://klue.com/blog/crowdstrike-investigation-summary-and-security-improvements)을 써서 넣은 코드였다. 이 코드는 고객사들이 맡긴 토큰을 모았고, 공격자는 그것으로 고객사들의 Salesforce를 읽었다. 이상을 먼저 알아채고 알려 준 쪽은 Salesforce였다.

이번에 당한 고객사 가운데 여럿은 보안 회사였다. 조심성이 모자라서 생기는 일이 아니라는 뜻이다. 그 가운데 한 곳인 Snyk은 문제의 GitHub 토큰이 [그만둔 시제품 때문에 만들고 끄지 않은 것으로 전해진다](https://snyk.io/blog/when-a-vendors-breach-becomes-yours-lessons-from-the-klue-incident/)고 적었다. [8장](/study/security/08-secrets-and-leftover-access)에서 본 남아 있는 권한이다. 시제품은 사라졌는데 그것을 위해 만든 열쇠는 남아서 고객사들의 문을 열어 주었다.

두 사고 사이에 하나가 더 있다. 2025년 11월, 고객 관리를 돕는 서비스 Gainsight에 내주었던 토큰이 고객사들의 Salesforce를 읽는 데 쓰였다. 이 사고에서 눈에 띄는 것은 토큰의 나이다. 공격자를 자처한 쪽이 보내온 토큰 285개를 살펴보니 [가장 새것이 2023년 8월, 가장 오래된 것이 2017년 10월](https://unchurned.gainsight.com/p/when-oauth-tokens-live-too-long-and)에 나온 것이었다. 나온 지 적어도 두 해가 지난 토큰이 그대로 통했다는 뜻이다.

![2017년에 나온 토큰은 8년을 묵었지만 로그는 마지막 1년만 남아, 토큰이 샌 때의 기록이 없는 시간표](/images/study-security/18-token-age-light.png)
![2017년에 나온 토큰은 8년을 묵었지만 로그는 마지막 1년만 남아, 토큰이 샌 때의 기록이 없는 시간표](/images/study-security/18-token-age-dark.png)

토큰이 샌 것으로 보이는 때는 로그가 남은 기간의 한참 왼쪽에 있다. 그래서 조사를 맡은 회사도 토큰이 어디서 새었는지 끝내 밝히지 못했다. 회사의 기술 책임자는 토큰을 안전하게 지키려던 생각이 토큰은 언젠가 샌다고 보고 그때의 피해를 줄이는 쪽으로 바뀌었다고 적었다. 그 뒤로 이 회사의 토큰은 몇 시간마다 새것으로 바뀌고, 리프레시 토큰은 한 번만 통하고, 믿는 주소에서 온 요청만 받는다.

세 사고를 겹쳐 보면 같은 물음이 남는다. 토큰이 모인 곳을 누가 열 수 있나, 그 안에 잊힌 토큰이 얼마나 있나, 훔친 토큰을 다른 곳에서도 쓸 수 있나. 맡긴 쪽과 맡은 쪽은 여기에 답하는 방법이 다르다.

## 4. 맡긴 쪽이 할 일

새싹농장은 먼저 단추를 누른 쪽이다. 남의 서버를 지켜 줄 수는 없지만, 거기에 무엇을 맡기고 언제 거둘지는 정할 수 있다.

### 무엇이 붙어 있는지 적는다

좁히든 끊든 무엇이 붙어 있는지부터 알아야 한다. 여러 사람이 저마다 단추를 눌렀을 테니 한 사람의 기억으로는 모자란다. 다행히 토큰을 내준 서비스의 관리 화면에는 모두 남아 있다. 메뉴 이름은 2026년 12월 22일에 각 서비스의 문서에서 확인했다.

- GitHub: 조직의 `Settings`에서 `Third-party Access` 아래에 있는 [`GitHub Apps`](https://docs.github.com/en/apps/using-github-apps/reviewing-and-modifying-installed-github-apps)와 [`OAuth app policy`](https://docs.github.com/en/organizations/managing-oauth-access-to-your-organizations-data/approving-oauth-apps-for-your-organization)
- Google Workspace: 관리 콘솔에서 `Security`, `Access and data control`, `API controls`를 차례로 열고 [`Manage App Access`](https://knowledge.workspace.google.com/admin/apps/control-which-apps-access-google-workspace-data)
- Slack: `Tools & settings`에서 `Manage apps`를 열고 [`Installed Apps`](https://slack.com/help/articles/360003125231-Remove-apps-and-customized-integrations-from-your-workspace)
- AWS: [14장](/study/security/14-cloud-misconfiguration)에서 켠 IAM Access Analyzer의 [외부 접근 분석](https://docs.aws.amazon.com/IAM/latest/UserGuide/what-is-access-analyzer.html). 다른 회사의 계정을 믿는 역할이 나온다

연결마다 이름, 할 수 있는 일, 붙인 사람과 까닭, 마지막으로 쓰인 때를 적는다. 붙인 사람과 까닭을 채우지 못하는 것이 가장 먼저 끊을 후보다.

새로 붙는 것도 한 번은 살핀다. 처음 설정은 서비스마다 다르다. GitHub의 새 조직에서는 구성원이 OAuth 앱을 [마음대로 붙이지 못한다](https://docs.github.com/en/organizations/managing-oauth-access-to-your-organizations-data/about-oauth-app-access-restrictions). Google Workspace와 [Slack](https://slack.com/help/articles/222386767-Manage-app-approval-for-your-workspace)은 따로 바꾸지 않으면 누구나 붙일 수 있으니, 관리자의 승인을 거치게 바꾼다. 한 사람이 붙인 도구가 회사 전체의 일이 되기도 한다. 2026년 4월 Vercel에서는 직원 한 명이 쓰던 외부 AI 도구가 뚫리면서 그 직원의 Google 계정을 거쳐 [회사 안쪽까지 열린 일](https://vercel.com/kb/bulletin/vercel-april-2026-security-incident)이 있었다.

### 좁히고, 끊는다

남기기로 한 연결은 할 수 있는 일을 줄인다. GitHub의 앱이라면 모든 저장소 대신 `Only select repositories`를 골라 필요한 저장소만 연다. 읽기만 하면 될 앱이 쓰기까지 달라고 하면 까닭을 묻는다.

끊을 때는 자리가 중요하다. 업체의 화면에서 "연결 해제"를 누르는 것은 업체에 토큰을 버려 달라고 부탁하는 일에 가깝다. 토큰을 내준 서비스에서 끊으면 그 토큰이 누구 손에 있든 통하지 않는다. 그래서 앞의 목록에 있는 화면에서 끊는다. 업체와 계약을 마친 날에도, 석 달 동안 쓰이지 않은 연결에도 이렇게 한다.

### 쓸 수 있는 자리를 묶는다

훔친 토큰은 업체의 서버가 아니라 공격자의 서버에서 쓰인다. Drift 사고 때도 챗봇 회사는 챗봇이 쓰는 주소의 목록을 내놓고, 그 밖의 주소에서 온 접속은 [모두 의심하라고](https://trust.salesloft.com/?uid=Update+on+Mandiant+Drift+and+Salesloft+Application+Investigations) 안내했다. 미리 그 주소로 묶어 두었다면 훔친 토큰은 쓸모가 없었을 것이다(추론).

국내에서도 같은 지적이 나왔다. 2026년 2월 개인정보보호위원회는 고객 관리 서비스에서 고객 정보가 샌 명품 브랜드 세 곳에 과징금을 매겼다. 서비스가 뚫린 것이 아니라, 직원의 계정을 빼앗기거나 직원이 [5장](/study/security/05-social-engineering)에서 본 것과 같은 전화에 속아 권한을 내준 일이었다. 세 곳 모두 [접속할 수 있는 주소를 제한하지 않았다](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11817).

묶는 방법은 서비스마다 다르다. AWS에서는 13장에서 본 신뢰 정책에 조건을 건다. 새싹농장이 서버를 지켜봐 주는 업체에 AWS를 읽게 해 주었다면, 업체가 쓸 역할의 신뢰 정책을 Terraform으로 이렇게 적는다. 17장의 코드처럼 문법까지만 확인했다.

```hcl
data "aws_iam_policy_document" "monitoring_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "AWS"
      identifiers = ["arn:aws:iam::444455556666:role/collector"] # 업체 계정 전체가 아니라 역할 하나
    }
    condition {
      test     = "StringEquals"
      variable = "sts:ExternalId"
      values   = ["farm-7f3a19"] # 업체가 고객마다 다르게 정해 주는 값
    }
    condition {
      test     = "IpAddress"
      variable = "aws:SourceIp"
      values   = ["198.51.100.0/24"] # 업체가 알려 준 접속 주소
    }
  }
}
```

업체에서 실제로 일하는 역할 하나만 믿고, 정해 둔 값이 맞아야 하고, 알려 준 주소에서 와야 한다. 가운데의 `ExternalId`만 적어 두는 일이 많은데 그것으로는 모자란다. 업체가 고객을 헷갈리지 않으려고 쓰는 값이라 AWS도 [비밀로 다루지 않는다](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_common-scenarios_third-party.html). 쓰지 않는 역할이라면 조건을 다듬을 것 없이 지운다. 2026년 10월에는 한 자료 처리 업체의 AWS 계정에서 자격 증명이 새어, 그 업체를 [그만 쓰고도 믿는 설정을 남겨 둔](https://www.theregister.com/security/2026/11/09/attackers-backdoor-trusted-aws-integrations-to-steal-secrets/5308553) 회사들까지 함께 열렸다.

주소를 묶을 수 없는 서비스도 많다. 그럴 때는 알아채는 쪽에 힘을 쓴다. 연동 앱은 17장의 서비스 계정처럼 늘 같은 곳에서 비슷한 양을 읽는다. 낯선 주소에서 왔을 때와 읽는 양이 갑자기 늘었을 때를 알림으로 만든다. 앞의 명품 브랜드 가운데 한 곳은 내려받은 기록을 점검하지 않아 석 달이 넘도록 유출을 몰랐다. 알림을 만드는 법은 [27장](/study/security/27-detection) 5절에 있다.

### 업체에서 사고 소식이 오면

연락을 받은 날 할 일은 순서까지 미리 정해 둔다.

1. 토큰을 내준 서비스에서 연결을 끊는다. 비밀번호를 바꾸는 일로 대신하지 않는다.
2. 그 연결이 언제 무엇을 읽었는지 기록에서 본다. 업체가 알려 준 기간보다 넉넉히 앞에서부터 본다.
3. 읽힌 자료에 들어 있던 비밀값을 모두 바꾼다. Cloudflare가 토큰 104개를 바꾼 것이 이 걸음이다.
4. 다시 붙일 때는 새 토큰으로, 전보다 좁게 붙인다.

읽힌 자료에 고객의 개인정보가 있었다면 알리는 일은 우리 몫이다. 앞의 위원회도 이런 서비스를 쓴다고 해서 개인정보를 안전하게 관리할 책임이 면제되거나 넘어가지 않는다고 했다. 누구에게 언제까지 알리는지는 [31장](/study/security/31-law-and-standards)에 있다.

## 5. 맡은 쪽이 할 일

이번에는 자리를 바꿔 보자. 새싹농장에는 작업 일정을 농장주의 Google 캘린더에 넣어 주는 기능이 있다. 민지가 "연결"을 누르면 Google이 새싹농장에 토큰을 내준다. 민지가 자리를 비운 새벽에도 일정을 넣어야 하니 [리프레시 토큰까지](/study/oauth/21-kakao-naver-login) 받아 둔다. 농장이 천 곳이면 토큰도 천 개다. 크기만 다를 뿐 새싹농장도 Drift와 같은 자리에 있다.

### 적게 맡고, 따로 둔다

지킬 것을 줄이는 일이 지키는 일보다 먼저다. Google 캘린더의 [권한](https://developers.google.com/workspace/calendar/api/auth)은 여러 단계로 나뉜다. `calendar`를 받으면 농장주가 볼 수 있는 모든 캘린더를 고치고 지울 수 있고, `calendar.app.created`를 받으면 새싹농장이 직접 만든 캘린더만 다룬다. 작업 일정을 넣는 데는 뒤의 것으로 충분하다. 이렇게 받아 두면 토큰이 모두 새더라도 공격자가 보는 것은 새싹농장이 써 넣은 일정뿐이다.

맡은 토큰은 다른 자료와 떼어 놓는다. 일정 연동만 하는 작은 프로그램을 따로 두고, 토큰을 읽고 푸는 권한은 그 프로그램에만 준다. 토큰은 암호화하고 열쇠는 다른 곳에 둔다. 열쇠가 자료 옆에 있으면 어떻게 되는지는 [4장](/study/security/04-hash-encryption-signature)에서 보았다.

잊기 쉬운 문도 하나 있다. Drift와 Klue에서 공격자가 처음 들어온 곳은 둘 다 GitHub이었다. 연동 프로그램의 코드를 고쳐 배포할 수 있는 사람은 그 프로그램이 다루는 토큰도 모두 가져갈 수 있다(추론). 그러니 이 저장소는 운영 데이터베이스만큼 조심해서 다룬다. 다른 사람의 검토를 거쳐야만 배포되게 하고, 오래 사는 개인 토큰은 들이지 않는다. Klue도 사고 뒤에 GitHub의 개인 토큰을 조직 전체에서 막았다. 배포를 지키는 법은 [13장](/study/security/13-ci-cd)에 있다.

맡는 줄 모르고 맡는 열쇠도 있다. 고객이 문의 글에 붙여 넣은 비밀번호와 접속키다. 새싹농장의 문의 창은 글을 저장하기 전에 키처럼 생긴 글자를 가린다. 사람이 지은 비밀번호는 정해진 모양이 없어 걸러지지 않으므로, 입력 칸 위에도 비밀번호를 적지 말아 달라고 적어 둔다.

### 나이를 잰다

3절을 읽고 나면 우리 쪽이 궁금해진다. 새싹농장이 맡은 토큰은 몇 개이고, 가장 오래된 것은 언제 것일까? 연결을 적어 둔 테이블이 있으면 질의 하나로 답이 나온다. 지어낸 연결 1,200개를 넣고 SQLite 3.54.0에서 돌려 보았다.

```sql
SELECT count(*)                                             AS tokens,
       min(created_at)                                      AS oldest,
       count(*) FILTER (WHERE last_used_at < '2026-09-22')  AS unused_3m
FROM calendar_link
WHERE revoked_at IS NULL;
```

| tokens | oldest | unused_3m |
|---:|---|---:|
| 1,092 | 2023-03-14 | 292 |

마지막 칸의 292개는 얻는 것 없이 위험만 안고 있는 토큰이다. 석 달 동안 쓰이지 않았으니 폐기하고, 농장주에게는 필요하면 다시 연결하면 된다고 알린다. 농장주가 연결을 끊거나 탈퇴했을 때는 기다리지 않고 그 자리에서 폐기한다. 이때 테이블에서 행만 지우면 토큰은 Google에서 여전히 통한다. Google에 폐기를 알리는 것이 먼저고 지우는 것이 나중이다.

### 한 번에 끊을 수 있게 해 둔다

사고가 난 날 가장 먼저 필요한 것은 맡은 토큰을 한꺼번에 폐기하는 작업이다. 그날 코드를 짜기 시작하면 늦는다. 새싹농장은 이런 작업을 미리 만들어 둔다.

```kotlin
class RevokeAll(private val links: CalendarLinks, private val http: RestClient) {

    /** 살아 있는 연결을 모두 끊고, 끊지 못한 연결의 번호를 돌려준다. */
    fun run(): List<Long> = links.active().filterNot(::revoke).map { it.id }

    private fun revoke(link: CalendarLink): Boolean = runCatching {
        http.post()
            .uri("https://oauth2.googleapis.com/revoke")
            .contentType(MediaType.APPLICATION_FORM_URLENCODED)
            .body(LinkedMultiValueMap<String, String>().apply { add("token", link.openToken()) })
            .retrieve()
            .toBodilessEntity()
        links.markRevoked(link.id)   // Google이 받아 준 뒤에만 끊겼다고 적는다
    }.isSuccess
}
```

한 건이 실패해도 멈추지 않고 다음으로 넘어가며, 끊지 못한 것의 번호를 남긴다. Google 대신 답하는 가짜를 세우고 셋 가운데 둘째만 실패하게 해 보았다(Spring Framework 7.1.1).

```text
끊지 못한 연결: [2]
끊긴 것으로 적은 연결: [1, 3]
```

모두 끊으면 농장주들의 연동이 멈춘다. 그래도 망설일 일은 아니다. 멈춘 연동은 다시 연결하면 이어지지만 나간 자료는 돌아오지 않는다. 막상 그날 처음 돌려 보는 일이 없도록, 분기마다 시험용 연결로 이 작업을 돌려 보고 얼마나 걸리는지 재 둔다.

### 아는 것부터 알린다

Cloudflare가 연락을 받은 것은 토큰이 끊기고 사흘이 지난 뒤였다. 누구의 무엇이 나갔는지 가려내는 데 시간이 들었을 것이다(추론). 하지만 그동안 고객은 자기 자료 속의 비밀값을 바꿀 수 없다. 그러니 다 알아낼 때까지 기다리지 말고 아는 것부터 알리고, 나머지는 알아내는 대로 보탠다.

고객이 움직이는 데 필요한 것은 넷이다. 언제부터 언제까지의 일인지, 어떤 권한의 토큰이었는지, 우리 서비스가 원래 쓰는 주소는 무엇인지, 지금 무엇을 해야 하는지. 셋째가 있어야 고객이 자기 기록에서 우리와 공격자를 가려낼 수 있다. 보낼 곳도 사고 전에 모아 둔다. 고객마다 이런 연락을 받을 사람을 가입할 때 물어 둔다.

## 6. 업체를 고를 때 물을 것

두 자리를 다 보았으니, 다음에 "연결"을 누르기 전에 업체에 무엇을 물을지도 정할 수 있다. 5절의 일을 이미 하고 있는 업체라면 물었을 때 바로 답한다. 다섯 가지면 된다.

| 물을 것 | 이런 답이면 된다 | 다시 물을 답 |
|---|---|---|
| 우리 토큰을 어디에 두나 | 따로 암호화하고 열쇠는 다른 곳에 | 암호화해서 안전하다 |
| 토큰은 얼마나 사나 | 쓸 때마다 바뀌고, 안 쓰면 끝난다 | 끊기 전까지 계속 통한다 |
| 권한을 줄여도 되나 | 기능마다 필요한 권한을 말한다 | 모두 필요하다 |
| 어느 주소에서 접속하나 | 정해진 주소의 목록을 준다 | 그때그때 다르다 |
| 사고가 나면 언제 알리나 | 기한과 연락처를 계약서에 적는다 | 공지로 알린다 |

앞의 넷은 훔친 토큰을 얼마나 쓸모없게 만드는지를 묻고, 마지막은 우리가 얼마나 빨리 움직일 수 있는지를 묻는다. 마지막 답을 계약서에 적을 때는 로그를 얼마나 보관하는지도 함께 적는다. Gainsight처럼 1년 치만 있으면 그보다 오래된 일은 업체도 알 수 없다.

모든 답이 마음에 드는 업체는 드물고, 작은 회사가 큰 업체의 방식을 바꾸기도 어렵다. 그럴 때는 답이 모자란 만큼 덜 맡긴다. 권한을 더 좁히고, 개인정보는 넣지 않고, 계약이 끝나는 날을 달력에 적어 그날 끊는다.

::: tip 오늘 할 수 있는 것
- GitHub 조직의 `Settings`에서 `Third-party Access` 아래 `GitHub Apps`를 열고, 모르는 앱과 모든 저장소를 여는 앱을 찾는다.
- Google Workspace를 쓴다면 `API controls`의 `Settings`에서 `Unconfigured third-party apps`를 바꿔, 관리자가 허락하지 않은 앱은 붙지 못하게 한다.
- 고객의 토큰을 맡고 있다면 몇 개이고 가장 오래된 것이 언제 것인지 세어 본다.
:::

::: tip 핵심 정리
- 연동 업체에는 고객사 모두의 토큰이 모인다. 공격자는 고객사를 하나씩 뚫지 않고 그 한 곳을 뚫는다.
- 토큰은 비밀번호와 다중 인증을 다시 묻지 않고, 비밀번호를 바꿔도 대개 살아 있다. 끊을 때는 토큰을 내준 서비스에서 연결을 끊는다.
- 맡긴 쪽은 붙어 있는 연결을 적고, 권한과 접속 주소를 좁히고, 쓰지 않는 것을 끊는다.
- 맡은 쪽은 적게 받아 따로 두고, 토큰의 나이를 재고, 한꺼번에 끊는 작업을 미리 만들어 둔다.
:::

::: details 확인 문제
1. 연동 업체가 침해 사실을 알려 왔다. 동료가 그 업체의 서비스에 로그인하는 비밀번호를 바꾸고는 다 됐다고 한다. 무엇이 더 남았는가?
2. 감시 업체에 준 AWS 역할을 보니 업체의 계정 전체를 믿고 있고, 조건은 `ExternalId` 하나다. 이 업체를 지금도 쓰는지는 아무도 모른다. 무엇부터 하겠는가?
3. 금요일 저녁, 농장주의 캘린더 토큰을 둔 곳에 낯선 접속이 있었다는 것을 알았다. 토큰이 나갔는지는 확실하지 않다. 모두 끊으면 농장 천 곳의 연동이 멈춘다. 어떻게 하겠는가?

**답 가이드**
1. 토큰은 비밀번호와 따로 살아 있다. 토큰을 내준 서비스의 관리 화면에서 그 연결을 끊는다. 그다음 그 연결이 읽어 간 자료를 기록에서 확인하고, 그 안에 있던 비밀값을 바꾼다. 다시 붙일 때는 새 토큰으로 권한을 좁힌다. 개인정보가 나갔다면 알려야 할 기한이 이미 흐르고 있으니 함께 확인한다.
2. 쓰이고 있는지부터 본다. `aws iam get-role`의 결과에서 `RoleLastUsed`에 마지막으로 쓰인 때가 나온다. 쓰이지 않았다면 조건을 다듬을 것 없이 역할을 지운다. 쓰고 있다면 업체가 실제로 쓰는 역할 하나만 믿게 바꾸고, 업체가 알려 준 주소에서만 통하게 한다. `ExternalId`는 비밀이 아니라서 그것만으로는 막지 못한다.
3. 끊는다. 멈춘 연동은 다시 연결하면 되지만 나간 자료는 돌아오지 않는다. 농장주에게는 왜 끊었는지와 다시 연결하는 방법을 그날 알린다. 접속 기록은 저절로 지워지지 않게 따로 떠 둔다. 확실하지 않더라도 알려야 하는 경우가 있으니 신고와 통지의 기한도 확인한다([31장](/study/security/31-law-and-standards)).
:::

## 다음 챕터

[랜섬웨어](/study/security/19-ransomware)에서는 공격자가 자료를 빼내는 데서 그치지 않고 잠가 버린다. 같은 가을에 당한 두 회사의 결말이 백업에서 갈린 이야기를 따라간다.
