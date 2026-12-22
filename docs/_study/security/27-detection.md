---
title: "알아채기"
description: "경보가 울렸는데도 놓친 두 회사의 이야기에서 시작해, 무엇을 남기고 어떤 알림으로 사람을 깨울지 정한다. 낯선 곳에서 쓰인 키를 잡는 규칙 하나를 끝까지 만들어 본다."
date: 2026-12-22
tags: [보안, 탐지, 로그, 알림, 오탐]
prev: /study/security/26-model-supply-chain
next: /study/security/28-incident-response
---

# 알아채기

::: info 학습 목표
- 경보가 울렸는데도 놓치는 까닭을 네 걸음으로 나누고, 우리 팀이 어느 걸음에서 끊기는지 짚을 수 있다.
- 무엇을 얼마나 오래 남길지 정하고, 기록을 서버 밖에 모을 수 있다.
- 밤에 사람을 깨울 일과 아침에 볼 일을 나눠 알림 목록을 만들 수 있다.
- 낯선 곳에서 쓰인 키를 잡는 규칙을 만들고, 헛되이 울리지 않게 다듬을 수 있다.
- 미끼를 놓을 자리와 놓지 말아야 할 자리를 고를 수 있다.
:::

지금까지는 고리를 끊는 이야기였다. 그러면서도 장마다 끝에 가서는 "이런 일은 알림으로 만든다"고 적고 지나갔다. 고리를 아무리 끊어도 어느 날은 뚫리기 때문이다. 이제 그 말들을 모아 지킬 차례다.

적어 둔 것을 모두 알림으로 만들면 될 것 같지만, 그렇게 한 팀은 머지않아 알림을 읽지 않게 된다. 새싹농장은 일곱 명이 일하는 회사다. 보안을 맡은 사람도, 밤에 깨어 있는 사람도 없다. 그런 팀이 정말로 일어나서 볼 것만 골라 보자.

## 1. 경보는 울렸다

[9장](/study/security/09-broken-access-control)에서 본 아이스크림미디어의 사고에는 뒷이야기가 있다. 2025년 6월, 누군가 관리자 페이지에서 회원번호를 하나씩 바꿔 가며 여덟 시간 동안 46만 번쯤 조회했다. 그 직후 회사에 경보 메일이 왔다. 디도스(DDoS), 곧 요청을 쏟아부어 서비스를 멈추게 하는 공격이 의심된다는 메일이었다. 회사는 감시 도구를 열었고, 바깥에서 회원 조회 페이지를 수없이 연 것까지 [확인했다](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12700). 이야기는 거기서 멈춘다. 그 조회로 약 45만 건이 빠져나갔다는 것은 아홉 달 뒤에야 드러났다. 한국인터넷진흥원(KISA)이 다른 사고를 조사하다가 정황을 찾아 알려 준 것이다.

2026년 5월 30일 토요일 저녁 6시에는 티빙에서도 경보가 울렸다. 데이터베이스 서버의 CPU가 100%라는 알림이었다. 훔친 키로 들어온 공격자가 회원 자료를 통째로 꺼내려고 조회를 돌리고 있었다. 회사는 그 작업을 멈췄다. 무엇이 서버를 무겁게 하는지는 찾은 것이다. 그런데 시스템의 과부하로 보았고 해킹으로는 보지 않았다고 [조사단](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156780195)은 설명했다. 이튿날 저녁 공격자는 다른 키로 돌아와 자료를 빼냈다. 이번에는 CPU를 10% 안쪽으로만 썼고, 경보는 울리지 않았다.

두 회사에는 경보도 있었고, 울린 경보를 들여다본 사람까지 있었다. 그 자리에 내가 있었다면 달랐을까? 디도스라고 적힌 메일을 받으면 누구나 서비스가 느려졌는지부터 본다. CPU 경보를 받으면 무거운 작업부터 찾는다. 경보의 이름이 물음을 정해 버리는 셈이다(추론). "누가 이렇게 많이 읽고 있지?"라고 묻게 하는 경보였다면 그날의 이야기는 달라졌을 것이다.

그러니 로그가 있는 것과 알아채는 것은 다른 일이다. 둘 사이에는 걸음이 넷 있다. 일어난 일이 기록에 남아야 하고, 그 기록을 보고 알림이 울려야 하고, 알림이 맡은 사람에게 닿아야 하고, 받은 사람이 그 뜻을 바로 읽어야 한다. 하나라도 끊기면 모르는 것과 같다.

![기록이 남고, 알림이 울리고, 맡은 사람에게 닿고, 뜻을 바로 읽는 네 걸음과 티빙에서 걸음마다 끊긴 자리](/images/study-security/27-four-steps-light.png)
![기록이 남고, 알림이 울리고, 맡은 사람에게 닿고, 뜻을 바로 읽는 네 걸음과 티빙에서 걸음마다 끊긴 자리](/images/study-security/27-four-steps-dark.png)

아랫줄은 조사단의 발표에서 걸음마다 하나씩 옮긴 것이다. 맨 왼쪽은 나중에야 드러났다. 첫 키가 어디서 새었는지 거슬러 찾으려 했을 때, VPN의 접속 기록은 엿새 치만 남아 있었다. 어느 것도 이 회사만의 일은 아니다. 우리 팀에 대 보아도 끊기는 걸음이 하나쯤은 나올 것이다. 이제 그 걸음을 차례로 이어 보자. 3절이 기록, 4절과 5절이 알림, 6절이 뜻을 읽는 일이다.

## 2. 얼마나 늦게 아나

보통은 얼마나 늦게 알게 될까? 보안 회사 Mandiant가 2025년에 조사한 사고에서, 공격자가 들어온 날부터 누군가 알아챈 날까지는 중앙값으로 [14일](https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf)이었다. 한 해 전의 11일보다 길어졌다. 오래 숨어 있으려는 쪽은 훨씬 더 길다. 첩보를 노린 침입, 그리고 신분을 속이고 취업한 북한 IT 인력의 사고는 중앙값이 122일이었다.

IBM의 2026년 보고서를 다룬 기사에는 [247일](https://www.helpnetsecurity.com/2026/07/30/ibm-cost-of-a-data-breach-2026/)이라는 숫자도 나온다. 둘은 재는 것이 다르다. 14일은 알아챌 때까지의 중앙값이고, 247일은 알아챈 다음 가두는 데 걸린 시간까지 더한 평균이다. 조사한 회사들도 다르니 둘을 나란히 놓고 견줄 수는 없다. 여기서 가져갈 것은 하나다. 알아채는 날은 들어온 날이 아니라 그보다 몇 주나 몇 달 뒤다.

누가 알아채는지도 눈여겨볼 만하다. 같은 Mandiant의 집계에서 스스로 알아챈 것은 52%였다. 34%는 바깥에서 알려 주었고, 14%는 공격자가 알려 주었다. 몸값을 내라는 글을 받고서야 아는 것이다. 이 스터디에서 본 사고도 그랬다. Capital One은 바깥의 제보로([15장](/study/security/15-ssrf)), 아이스크림미디어는 KISA의 연락으로 알았다. 쿠팡에는 협박 메일을 받은 [고객이 알려 왔다](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156744092).

그래서 준비할 것이 둘이다. 하나는 알려 주려는 사람이 연락할 자리다. 새싹농장은 `security@saessak.example`을 열어 두고, 온 메일을 누가 언제까지 볼지도 정했다. 그 방법은 [30장](/study/security/30-secure-by-design)에 있다. 다른 하나는 몇 달 뒤에 물어 와도 답할 수 있는 기록이다.

## 3. 무엇을 남기나

### 누가 누구의 것을 보았나

몇 달 뒤에 받을 물음은 정해져 있다. 누구의 자료가 나갔나? 쿠팡은 2025년 11월 19일에 계정 4,536개가 새었다고 신고했고, 열흘 뒤 3천만 개가 넘는다고 다시 신고했다. [조사단](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156744092)이 짚은 것은 접속 기록이었다. 무엇을 남길지 정한 기준이 없어서, 이용자 번호가 남은 것은 회원정보 페이지뿐이고 배송지와 주문 목록 페이지에는 없었다. 페이지가 열렸다는 것은 알아도 누구의 것이 열렸는지는 알기 어려운 기록이었던 셈이다.

그래서 새싹농장 API는 농장의 자료를 열어 줄 때마다 한 줄을 남긴다. 9장에서 거절한 요청을 적던 `audit` 로그에, 열어 준 요청도 적는 것이다. 누가, 누구의 것을, 어디에서, 무엇을 했는지가 한 줄에 들어간다.

```kotlin
private val audit = LoggerFactory.getLogger("audit")

audit.atInfo()
    .addKeyValue("actor", me.name)              // 누가
    .addKeyValue("farm", farm.id)               // 누구의 것을
    .addKeyValue("ip", request.remoteAddr)      // 어디에서
    .log("farm.view")                           // 무엇을 했나
```

이대로 두면 함정에 빠진다. 지어낸 값으로 Spring Boot 4.2.1에서 돌려 보니 이렇게 찍혔다.

```text
2026-12-22T11:50:52.058+09:00  INFO 5515 --- [main] audit : farm.view
```

덧붙인 세 값이 보이지 않는다. 기본으로 찍히는 모양에는 이 값을 적을 자리가 없기 때문이다. 설정 파일에 `logging.structured.format.console: logstash` 한 줄을 더하면 칸마다 이름이 붙은 JSON으로 바뀐다. 읽을 칸만 남겼다.

```json
{"@timestamp":"2026-12-22T11:50:52.621769+09:00","message":"farm.view",
 "actor":"sora","farm":1024,"ip":"198.51.100.50"}
```

코드에 적었다고 남는 것이 아니니, 찍힌 줄을 한 번은 눈으로 본다. `ip`에 이용자의 주소가 아니라 앞에 선 로드 밸런서의 주소가 찍혀 있다면, [6장](/study/security/06-stolen-credentials)에서 맞춘 [`server.request.header.forwarded.strategy`](https://docs.spring.io/spring-boot/how-to/webserver.html)가 빠진 것이다. 이런 것은 사고가 난 뒤에 알게 되면 되돌릴 길이 없다.

많이 남길수록 좋은 것도 아니다. 롯데카드는 온라인 결제 로그에 주민등록번호를 평문으로 적고 있었고, 개인정보보호위원회는 이것이 유출을 [키운 원인 가운데 하나](https://www.korea.kr/briefing/policyBriefingView.do?newsId=156748531)라고 보았다. 로그는 여러 곳으로 복사되고 여러 사람이 읽으니 새는 길도 그만큼 많다(추론). 비밀번호, 세션 값, 토큰, 키, 카드 번호는 [적지 않는다](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html). 앞의 코드에 농장의 이름이나 전화번호 대신 번호만 적은 것도 같은 까닭이다.

### 얼마나 오래

9장의 퍼스트 아메리칸에서는 남의 문서가 2014년 10월부터 2019년 5월까지 열려 있었다. 그동안 누가 얼마나 읽어 갔을까? 남아 있던 접속 기록은 [마지막 열한 달 치](https://www.dfs.ny.gov/industry_guidance/enforcement_discipline/ea20200721_first_american_statement_notice)뿐이라, 그 앞의 세 해 넘는 동안은 아무도 답하지 못한다. [17장](/study/security/17-lateral-movement)의 SK텔레콤도 넉 달 치보다 앞의 일은 확인하지 못했다. 공격자는 그보다 오래 머물기도 한다. Mandiant가 조사한 사고 가운데에는 심어 둔 뒷문이 [평균 393일](https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf) 동안 들키지 않은 것들이 있다. 90일 치만 남기는 회사라면, 알아챈 날에는 들어온 날의 기록이 이미 지워진 뒤다.

새싹농장은 400일을 두기로 했다. 한 해 전 같은 철과 견줄 수 있도록 1년을 조금 넘긴 예시 값이다. 개인정보를 열어 본 기록은 법이 1년 이상 두라고 하고, 5만 명 이상의 것을 다루는 곳에는 2년 이상을 요구한다. 그러니 우리 값은 [31장](/study/security/31-law-and-standards)을 함께 보고 정한다. 거꾸로 짧게 두는 것도 있다. 농사 비서와 나눈 말처럼 내용이 든 기록은 [22장](/study/security/22-ai-data-leak)에서 정한 대로 서른 날 뒤에 지운다. 오래 둘 것은 내용이 아니라 누가 언제 무엇을 했는지다.

아무것도 하지 않으면 얼마나 남을까? 새싹농장이 쓰는 것들을 그냥 두면 이렇다.

| 기록 | 그냥 두면 남는 기간 | 거기에 없는 것 |
|---|---|---|
| AWS의 활동 기록 | [90일](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) | 파일을 읽은 일 |
| GitHub 조직의 감사 기록 | [180일](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/reviewing-the-audit-log-for-your-organization) | 울려 주는 기능 |
| Keycloak의 로그인 이벤트 | 남지 않음 | 모두 |
| 파드가 찍은 로그 | [파드가 있는 동안](https://kubernetes.io/docs/concepts/cluster-administration/logging/) | 지워진 파드의 것 |

1년을 넘기는 것은 하나도 없다. Keycloak의 이벤트를 켜는 법은 [Keycloak 스터디 29장](/study/keycloak/29-events-monitoring)에, 파드의 로그를 모아 오래 쌓는 법은 [관측성 스터디 19장](/study/observability/19-log-pipeline-storage)에 있다. 여기서는 AWS의 활동 기록을 쌓는다. 14장에서 본 CloudTrail이다.

### 서버 밖으로

오래 두기만 해서는 모자라다. 공격자의 손이 닿는 곳에 있는 기록은 함께 지워진다. 2026년 5월에 GitHub의 사내 저장소를 복사해 간 공격자도 그랬다. 비밀값을 꺼내려고 돌린 작업의 [실행 기록을 지워](https://blog.github.com/security/update-on-the-may-2026-github-security-incident/) 흔적을 없앴다. 그런데도 회사는 어떤 비밀값이 나갔는지 정확히 가려냈다. 어느 작업에 어떤 비밀값이 건네졌는지가 감사 기록에도 남아 있었고, 공격자는 그것까지 지우지는 못했다.

새싹농장도 활동 기록을 운영 계정에 두지 않는다. 로그만 모으는 AWS 계정을 따로 만들고 그곳의 버킷으로 보낸다. 운영 계정을 통째로 빼앗겨도 그 버킷은 지워지지 않는다. CloudTrail의 보안 안내도 [이렇게 나누라고](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/best-practices-security.html) 권한다.

```hcl
resource "aws_cloudtrail" "farm" {
  name                       = "farm"
  s3_bucket_name             = "saessak-trail"                           # 로그만 모으는 계정의 버킷
  is_multi_region_trail      = true                                      # 쓰지 않는 리전의 일까지 남긴다
  enable_log_file_validation = true                                      # 나중에 고쳐졌는지 확인할 수 있다
  cloud_watch_logs_group_arn = "${aws_cloudwatch_log_group.trail.arn}:*" # 알림은 여기에 건다
  cloud_watch_logs_role_arn  = aws_iam_role.trail.arn
}
```

버킷에 쌓인 기록은 물음이 생겼을 때 꺼내 본다. 앞에서 정한 400일은 이 버킷의 [수명 주기 규칙](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lifecycle-mgmt.html)에 적는다. 코드의 마지막 두 줄은 같은 기록을 CloudWatch Logs라는 곳에도 한 벌 보낸다. 새로 들어오는 줄을 지켜보다가 알림을 울리는 일은 이쪽이 맡는다. 계정이 여럿이라면 조직의 관리 계정에서 [모든 계정의 기록을 한꺼번에](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/creating-trail-organization.html) 모을 수도 있다.

::: details 추적이 기록을 쓸 수 있게 해 주는 나머지
운영 계정에는 CloudWatch Logs의 자리와, 거기에 쓸 역할을 만든다.

```hcl
resource "aws_cloudwatch_log_group" "trail" {
  name              = "farm-trail"
  retention_in_days = 90 # 오래 둘 것은 버킷에 있다
}

resource "aws_iam_role" "trail" {
  name               = "farm-trail"
  assume_role_policy = data.aws_iam_policy_document.trail_trust.json
}

data "aws_iam_policy_document" "trail_trust" {
  statement {
    actions = ["sts:AssumeRole"]

    principals {
      type        = "Service"
      identifiers = ["cloudtrail.amazonaws.com"]
    }
  }
}

resource "aws_iam_role_policy" "trail" {
  name   = "write-trail"
  role   = aws_iam_role.trail.id
  policy = data.aws_iam_policy_document.trail_write.json
}

data "aws_iam_policy_document" "trail_write" {
  statement {
    actions   = ["logs:CreateLogStream", "logs:PutLogEvents"]
    resources = ["${aws_cloudwatch_log_group.trail.arn}:log-stream:*"]
  }
}
```

로그 계정의 버킷에는 400일이 지난 것을 지우는 규칙과, 이 추적만 쓸 수 있다는 정책을 붙인다. 읽고 지우는 권한은 운영 계정에 주지 않는다.

```hcl
resource "aws_s3_bucket_lifecycle_configuration" "trail" {
  bucket = "saessak-trail"

  rule {
    id     = "keep-400-days"
    status = "Enabled"
    filter {} # 버킷에 든 것 모두

    expiration {
      days = 400
    }
  }
}

data "aws_iam_policy_document" "trail_bucket" {
  statement {
    actions   = ["s3:GetBucketAcl"]
    resources = ["arn:aws:s3:::saessak-trail"]

    principals {
      type        = "Service"
      identifiers = ["cloudtrail.amazonaws.com"]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:SourceArn"
      values   = ["arn:aws:cloudtrail:ap-northeast-2:111122223333:trail/farm"]
    }
  }

  statement {
    actions   = ["s3:PutObject"]
    resources = ["arn:aws:s3:::saessak-trail/AWSLogs/111122223333/*"]

    principals {
      type        = "Service"
      identifiers = ["cloudtrail.amazonaws.com"]
    }
    condition {
      test     = "StringEquals"
      variable = "s3:x-amz-acl"
      values   = ["bucket-owner-full-control"]
    }
    condition {
      test     = "StringEquals"
      variable = "aws:SourceArn"
      values   = ["arn:aws:cloudtrail:ap-northeast-2:111122223333:trail/farm"]
    }
  }
}
```

이 장의 Terraform은 AWS 공급자 6.75.0에서 `terraform validate`로 이름과 문법까지 확인했다.
:::

## 4. 사람을 깨울 알림 고르기

### 깨우기 전에 묻는 세 가지

모인 기록으로 무엇을 울릴까? 새싹농장은 한 주씩 돌아가며 당번을 맡기로 했다. 밤에도 전화를 받는 사람이 하나는 있어야 하기 때문이다. 티빙에서 경보가 울린 날은 토요일이었고, 자료가 나간 날은 일요일이었다. 공격자는 우리가 출근할 때까지 기다려 주지 않는다.

그 대신 밤에 깨울 일은 까다롭게 고른다. 후보마다 세 가지를 묻는다.

1. 울리면 바로 할 일이 있나? 없다면 알림이 아니라 그래프로 둔다.
2. 아침까지 기다리면 더 잃나? 이미 막힌 시도라면 아침에 봐도 늦지 않다.
3. 열 번 울리면 몇 번이 진짜일까? 거의 헛것이라면 사람은 곧 읽지 않게 된다.

셋째 물음의 답은 켜 보기 전에도 짐작할 수 있다. 수상한 일이 기록에 나타나는 모양이 대개 셋 가운데 하나이고, 모양마다 헛되이 울리는 정도가 다르다.

![평소에 없던 점 하나, 늘 같은 줄에 찍히다 다른 줄에 찍힌 점, 문턱을 넘은 막대로 나타낸 세 모양](/images/study-security/27-three-shapes-light.png)
![평소에 없던 점 하나, 늘 같은 줄에 찍히다 다른 줄에 찍힌 점, 문턱을 넘은 막대로 나타낸 세 모양](/images/study-security/27-three-shapes-dark.png)

왼쪽은 평소에 아예 일어나지 않는 일이다. 비공개 저장소가 공개로 바뀌거나 비상 역할이 쓰이는 것이 그렇다. 한 번만 일어나도 울리면 된다. 가운데는 늘 같은 자리에 있던 것이 다른 자리에서 보이는 일이고, 오른쪽은 늘 있던 일이 갑자기 불어나는 것이다. 오른쪽으로 갈수록 평소가 어떤지 먼저 알아야 하고 헛되이 울리는 일도 잦다. 1절의 두 경보는 모두 오른쪽 모양이었다. 켜는 순서는 왼쪽부터다.

### 밤에도 울릴 아홉 가지

앞의 장들이 넘긴 것을 세 물음으로 걸러, 밤에도 당번의 전화를 울릴 것을 아홉 가지로 줄였다. 1번부터 5번까지는 없어야 하는 일, 6번과 7번은 처음 보는 일, 8번과 9번은 너무 많은 일이다.

| 무엇이 울리나 | 울리면 처음 볼 것 | 나온 장 |
|---|---|---|
| 1. GuardDuty가 심각하다고 본 일 | 어느 키, 어느 서버의 일인가 | [14장](/study/security/14-cloud-misconfiguration) |
| 2. 비상 역할, 손으로 만든 키와 역할과 서버 | 누구의 자격 증명으로 했나 | 14장 |
| 3. 지우기 보호를 끄거나 백업을 지우려는 요청 | 데이터와 잠긴 사본이 그대로인가 | [19장](/study/security/19-ransomware), [25장](/study/security/25-no-attacker) |
| 4. 공개로 바뀐 저장소, 밤에 돈 배포, 악성 의존성 | 누가 했고 무엇이 나갔나 | [12장](/study/security/12-dependency-supply-chain), [13장](/study/security/13-ci-cd) |
| 5. 건드려진 미끼 | 어느 자리에 놓은 것인가 | 이 장 7절 |
| 6. 낯선 곳에서 쓰이거나 낯선 일을 한 키 | 오늘 주소나 배포를 바꿨나 | [8장](/study/security/08-secrets-and-leftover-access) |
| 7. 파드의 낯선 프로그램과 접속 | 어느 이미지이고 언제 떴나 | [16장](/study/security/16-container-kubernetes) |
| 8. 너무 많이 읽은 계정이나 주소 | 본인인가, 누구의 것을 읽었나 | 9장 |
| 9. 몰려든 실패 | 그 속에 성공한 것이 있나 | 6장 |

가운데 칸을 먼저 채우고 나서 알림을 만들었다. 새벽에 깬 사람이 무엇을 볼지 적지 못하는 알림이라면 첫째 물음에서 떨어진 것이다.

1번은 14장에서 만든 규칙이 보낸다. 루트를 쓴 일, 공개 차단이나 활동 기록을 끈 일이 이미 들어 있다. GuardDuty는 7번의 파드와 8번의 데이터베이스도 봐 줄 수 있는데, 파드 안을 지켜보는 [런타임 감시](https://docs.aws.amazon.com/guardduty/latest/ug/runtime-monitoring.html)와 조회를 지켜보는 [RDS 보호](https://docs.aws.amazon.com/guardduty/latest/ug/rds-protection.html)를 저마다 켜야 한다. 켜더라도 문제가 하나 남는다. 파드에서 셸이 뜬 일은 심각도가 낮게 매겨지고, 자료를 한꺼번에 꺼낸 일도 우리 망 안에서 했다면 [낮음으로 매겨진다](https://docs.aws.amazon.com/guardduty/latest/ug/findings-rds-protection.html). 둘 다 14장의 규칙을 빠져나간다. 그래서 이름으로 고르는 조건에 둘을 더했다.

```hcl
# 14장의 event_pattern에서 type을 고르는 줄을 이것으로 바꾼다
{ type = [
  { prefix = "Policy:" }, { prefix = "Stealth:" },
  { prefix = "Execution:Runtime/" }, # 파드가 하지 않던 일을 했다
  { prefix = "Exfiltration:RDS/" },  # 데이터베이스에서 많이 꺼냈다
] }
```

14장처럼 지어낸 탐지를 AWS의 규칙 엔진(event-ruler 2.3.0)에 넣어 보았다. 셸이 뜬 일, 이미지에 없던 프로그램이 돈 일, 많이 꺼낸 조회를 고치기 전의 규칙은 모두 놓쳤고 고친 규칙은 모두 잡았다.

이 규칙에 걸리지 않는 2번과 3번은 활동 기록에 직접 건다. 여기서는 거절된 요청도 울린다. 막힌 시도는 아침에 본다고 했지만 이 둘은 다르다. 배포 역할이 권한을 만들려다 거절됐거나 데이터베이스를 지우려다 울타리에 막혔다면, 누군가 이미 그럴 만한 열쇠를 쥐고 있다는 뜻이다. 막히지 않는 것도 하나 있다. 운영 데이터베이스의 지우기 보호를 끄는 일이다. 용량을 늘리는 평소의 변경과 같은 요청(`ModifyDBInstance`)인데 [이것만 골라 막을 조건이 없어서](https://docs.aws.amazon.com/service-authorization/latest/reference/list_amazonrds.html), 이 알림이 유일한 신호다. 거는 법은 5절에서 본다.

4번은 GitHub 조직의 [웹훅](https://docs.github.com/en/webhooks/webhook-events-and-payloads)으로 받는다. 웹훅은 무슨 일이 생길 때마다 GitHub이 우리 주소로 보내 주는 글이다. 저장소가 공개로 바뀌면 `repository` 이벤트가, 배포가 끝나면 `workflow_run` 이벤트가 온다. 받는 쪽은 GitHub이 보낸 것이 맞는지 서명을 확인한 다음, 조건에 맞는 것만 당번에게 넘기는 작은 프로그램이면 된다. 새싹농장은 낮에만 배포하므로 밤 11시부터 아침 7시 사이에 돈 배포를 울리게 했다. 쓰던 의존성이 악성으로 신고된 일은 12장에서 켠 Dependabot이 [알려 온다](https://docs.github.com/en/code-security/concepts/supply-chain-security/malware-alerts).

8번은 우리 기록에서도 보인다. 하나는 3절의 `audit` 로그다. 9장에서 소라의 계정에는 한 시간에 백 명이라는 한도를 걸었다. 넘기면 화면이 먼저 멈추고, 멈췄다는 한 줄이 당번을 부른다. 다른 하나는 열쇠를 쓴 기록이다. 회원의 연락처는 암호화해 두었으니 읽으려면 KMS에 풀어 달라고 부탁해야 한다([4장](/study/security/04-hash-encryption-signature)). 부탁은 활동 기록에 하나씩 남는다. 한 시간에 쌓인 `Decrypt`가 평소의 몇 배로 뛰면 누군가 연락처를 한꺼번에 읽고 있는 것이다. 수가 많다고 추적에서 [KMS의 기록을 빼 두면](https://docs.aws.amazon.com/kms/latest/developerguide/logging-using-cloudtrail.html) 이 신호도 함께 사라진다.

9번도 기계가 먼저 움직인다. 로그인 실패가 평소의 몇 배로 늘면 로그인의 문턱부터 높이고 당번을 부른다. 몰리면 같은 전화를 울리는 실패가 셋 더 있다.

- 서명은 맞는데 그런 회원이 없는 토큰(4장). 누군가 우리 서명키로 토큰을 찍고 있을 수 있다. 쿠팡에는 이런 토큰이 [4,400만 개 넘게](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12171) 들어왔다
- 데이터베이스의 문법 오류([10장](/study/security/10-injection-rce)). 뚫릴 자리가 정말 있고, 누군가 거기를 두드리고 있다
- 권한 서버가 답하지 않아 막았다는 줄([30장](/study/security/30-secure-by-design)). 고장이라 해도 농장주는 이미 불편을 겪고 있다

이 아홉을 1절의 두 회사에 대 보자. 아이스크림미디어에서는 8번이 울렸을 것이다. 관리자 한 명이 한 시간에 5만 번 넘게 회원을 열고 있었으니, 받은 사람은 서비스가 느린지가 아니라 누구의 계정인지를 묻게 된다. 티빙에서는 6번이 1절의 경보보다 하루 먼저 울렸을 것이다. 8장에서 본 대로 공격자는 5월 29일 오후에 들어왔고, 33분 만에 운영 환경의 키를 처음 보는 곳에서 썼다. 그날을 놓쳤더라도 이틀 뒤 저녁, 자료를 모으려고 가상 서버를 만드는 순간 2번이 한 번 더 울린다(추론).

### 본인만 답할 수 있는 하나

열째 알림은 당번이 아니라 본인에게 간다. 인증 수단이 새로 등록되거나 풀렸을 때, 새 앱이 내 계정에 붙었을 때다([5장](/study/security/05-social-engineering), [7장](/study/security/07-mfa-bypass-passkey)). 처음 보는 기기에서 로그인했을 때, 몇 달 조용하던 계정이 깨어났을 때, 로그인한 기록도 없는 곳에서 내 세션이 쓰였을 때도 같다. 내가 한 일인지는 나만 안다. 본인에게는 바로 보내고, 아니라는 답이 오면 그때 당번이 움직인다. 답이 없는 것은 당번이 낮에 모아 본다. 직원의 계정이라면 인증 수단과 새 앱의 알림은 5장에서 정한 대로 관리자에게도 한 통이 간다. 속아서 제 손으로 허락한 사람은 내가 한 일이라고 답할 것이기 때문이다(추론).

### 아침에 볼 것

밤 목록에서 빠졌다고 버리지는 않는다. 당번이 아침마다 10분 동안 한 번에 훑는다. 먼저 이미 막힌 시도를 본다. 잃은 것이 없으니 밤에 할 일도 없지만, 누가 어느 문을 두드리는지는 알려 준다. 같은 계정이 되풀이해 나오면 낮에 들여다본다.

- 남의 번호나 안쪽 주소를 되풀이해 넣다가 거절당한 계정(9장, 15장)
- 비밀번호는 맞았는데 Passkey에서 멈춘 로그인(7장)
- 농사 비서의 답에서 지워진 바깥 주소, 부쩍 늘어난 도구 호출의 실패([21장](/study/security/21-prompt-injection), [23장](/study/security/23-ai-agents))

그다음은 하루 안에만 보면 되는 것들이다.

- 한 줄이라도 찍힌 SQL 문법 오류(10장). 고칠 자리를 알려 준 것이니 그날 고친다
- 지워진 실행 기록(13장). GitHub의 감사 기록에서 `action:workflows.delete_workflow_run`으로 [찾는다](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-security-settings-for-your-organization/audit-log-events-for-your-organization)
- `main`이 아닌 브랜치에서 `.claude/`나 `.vscode/`를 고친 커밋([24장](/study/security/24-mcp-skills-config)). 푸시 웹훅에 실려 오는 파일 이름으로 가려내 커밋한 본인에게 묻는다
- 하루가 넘은 백업의 사본(19장)
- 밤새 내려가지 않은 CPU(10장, 16장)

맨 끝의 CPU를 밤 목록에서 뺀 까닭은 1절에 있다. 바쁜 날에도 오르고, 공격자가 마음먹으면 오르지 않게 할 수 있는 값이다.

### 전화가 울리게

잠든 사람을 깨우는 메일은 없다. 새싹농장은 14장의 알림 통로인 `farm-security`에 메일과 함께 당번의 전화를 울리는 서비스를 이어 붙였다. 당번표를 돌리고, 받지 않으면 다음 사람에게 넘기는 일은 [관측성 스터디 42장](/study/observability/42-grafana-alerting-irm)에서 다뤘다. 글에는 "문턱 초과" 대신 누가 어디서 무엇을 했는지와 처음 할 일을 적는다. 1절에서 보았듯 경보의 이름이 물음을 정하기 때문이다.

## 5. 규칙 하나를 끝까지

4절 표의 6번을 직접 만들어 보자. 8장에서 넘어온 숙제다. 몇 달 동안 조용하던 키가 다시 쓰였을 때, 그리고 늘 같은 서버에서 쓰이던 키가 낯선 주소에서 쓰였을 때 울려야 한다.

새싹농장에는 오래 사는 AWS 키가 둘 남아 있다. 하나는 아직 역할로 옮기지 못한 밭 통계 배치의 키다. 다른 하나는 드론으로 밭을 찍어 주는 업체에 내준 키로, 여름에만 쓰인다. 8장대로라면 철이 지난 키는 꺼 두어야 하지만, 이 업체는 겨울에도 지난 사진을 다시 올릴 때가 있다. 그래서 쓰기 전에 전화하기로 하고 켜 두었다. 시험에 쓸 기록은 지어냈다. 9월 22일부터 12월 21일까지 석 달 치 2,404줄이고, 칸의 이름과 모양은 CloudTrail의 것을 따랐다.

### 첫 규칙은 116번 울렸다

처음에는 단순하게 정했다. 누구든 처음 보는 주소에서 나타나면 알린다. 앞의 30일은 평소를 배우는 데 쓰고, 그 뒤 60일 동안 몇 번 울리는지 세었다. 116번이었다. 하루에 두 번꼴이다. 수상한 일은 하나도 넣지 않았는데 그랬다.

열어 보니 76번은 GitHub이었다. 배포할 때마다 서버를 새로 빌려 주니 주소도 매번 새것이다. 39번은 사람이었다. 집에서도 열고 카페에서도 연다. 남은 한 번이 우리가 찾던 모양, 곧 배치의 키가 다른 주소에서 쓰인 일이었는데, 그것도 소라가 그날 밖으로 나가는 주소를 바꿨기 때문이었다. 이렇게 울렸지만 아무 일도 아닌 것을 **오탐**(false positive)이라고 한다. 이 규칙을 그대로 켜면 당번은 한 주를 넘기지 못하고 알림을 끄고 싶어진다.

사람은 여기저기서 일하니 주소로 가릴 수 없다. 늘 같은 곳에서 같은 일을 하는 것은 17장에서 본 것처럼 프로그램이 쓰는 계정이다. 그래서 프로그램의 키만 보고, 어디서 왔는지와 함께 무엇을 했는지도 본다. GitHub의 배포는 주소 대신 신분증에 적힌 저장소와 브랜치를 본다. 13장에서 역할을 빌려줄 때 확인하던 그 값이다.

```python
import json, sys
from datetime import datetime, timedelta, timezone

KST = timezone(timedelta(hours=9))

def pairs(e):
    """프로그램이 쓰는 키와 배포 역할만 본다. 사람은 보지 않는다"""
    u = e["userIdentity"]
    if u["type"] == "WebIdentityUser":                     # GitHub Actions의 배포
        role = e["requestParameters"]["roleArn"].split("/")[-1]
        return [(role, "처음 보는 곳", u["userName"])]     # 저장소와 브랜치
    if u.get("accessKeyId", "").startswith("AKIA"):        # 오래 사는 키
        return [(u["userName"], "처음 보는 곳", e["sourceIPAddress"]),
                (u["userName"], "처음 하는 일", e["eventName"])]
    return []

start = datetime.fromisoformat(sys.argv[1]).replace(tzinfo=KST)
seen = set()
for line in sys.stdin:
    e = json.loads(line)
    when = datetime.fromisoformat(e["eventTime"]).astimezone(KST)
    for pair in pairs(e):
        if pair not in seen and when >= start:             # 이날 전은 배우기만 한다
            print(f"{when:%m-%d %H:%M}", *pair)
        seen.add(pair)
```

누가 어디서 무엇을 했는지를 짝으로 묶어 모아 두고, 정한 날부터는 처음 보는 짝이 나올 때마다 한 줄을 찍는다. 기록의 마지막 날인 12월 21일에는 수상한 일 다섯을 심어 두었다.

```text
$ python3 watch.py 2026-10-22 < trail.jsonl
11-18 02:01 farm-batch 처음 보는 곳 198.51.100.24
12-03 02:04 farm-batch 처음 하는 일 GetParameter
12-21 03:41 farm-batch 처음 보는 곳 203.0.113.77
12-21 03:41 farm-batch 처음 하는 일 GetCallerIdentity
12-21 03:41 farm-batch 처음 하는 일 ListSecrets
12-21 04:10 farm-batch 처음 하는 일 ListUsers
12-21 13:20 drone-vendor 처음 보는 곳 192.0.2.44
12-21 13:20 drone-vendor 처음 하는 일 ListBuckets
12-21 16:02 farm-deploy 처음 보는 곳 repo:saessak-farm@123456/farm-api@456789:ref:refs/heads/fix-upload
```

60일 동안에는 두 번만 울렸다. 나가는 주소를 바꾼 날과, 배치에 새 기능을 넣은 날이다. 물으면 금방 풀릴 일이지만 둘 다 새벽 2시였으니 당번은 깼을 것이다. 그래서 주소나 배치를 바꾸는 변경에는 이 규칙을 고치는 줄도 함께 넣기로 했다. 116번과 두 번을 날마다 늘어놓으면 차이가 더 잘 보인다.

![같은 기록에서 첫 규칙은 거의 날마다 울리고, 고친 규칙은 두 번 울린 뒤 수상한 일을 심은 날에만 크게 울린 막대](/images/study-security/27-two-rules-light.png)
![같은 기록에서 첫 규칙은 거의 날마다 울리고, 고친 규칙은 두 번 울린 뒤 수상한 일을 심은 날에만 크게 울린 막대](/images/study-security/27-two-rules-dark.png)

첫 규칙도 마지막 날에 다섯 번 울렸다. 그러나 평소에도 그만큼 울리는 날이 있어서, 막대만 보고는 그날이 다른 날인지 알 수 없다. 고친 규칙에서는 한눈에 들어온다.

### 잡은 넷과 놓친 하나

심은 일 다섯 가운데 넷이 걸렸다. 새벽 3시 41분에는 훔친 배치 키가 밖에서 쓰였다. 4시 10분에는 배치 안에서 사용자 목록을 뽑는, 배치가 할 까닭이 없는 일이 있었다. 낮에는 여름에만 쓰이던 업체의 키가 전화도 없이 깨어났고, 오후에는 처음 보는 브랜치가 배포 역할을 빌리려다 거절당했다.

놓친 것은 4시 12분의 일이다. 배치가 도는 파드를 빼앗은 사람이, 배치의 키로, 배치가 늘 읽던 비밀값을 읽었다. 곳도 일도 평소와 같으니 이 규칙으로는 가려낼 수 없다. 이것까지 잡으려고 조건을 넓히면 116번으로 돌아간다. 그래서 하나를 넓히는 대신 다른 모양을 겹친다. 파드를 보는 7번과 양을 보는 8번이 따로 있는 까닭이다.

### 지켜보게 한다

이 스크립트는 지난 기록을 훑는 데 쓴다. 지금 들어오는 기록은 CloudWatch에 맡긴다. 프로그램의 평소는 이미 배웠으니, 그 값을 조건에 그대로 적는다.

```hcl
locals {
  rules = {
    batch-place = {
      when = "{ ($.userIdentity.accessKeyId = \"AKIAIOSFODNN7EXAMPLE\") && ($.sourceIPAddress != \"198.51.100.24\") }"
      say  = "배치 키가 배치 밖에서 쓰였다. 오늘 나가는 주소를 바꾼 사람이 없으면 키부터 끈다."
    }
    # 나머지 일곱은 아래에 접어 두었다
  }
}

# 조건에 맞는 줄을 센다
resource "aws_cloudwatch_log_metric_filter" "rule" {
  for_each       = local.rules
  name           = each.key
  log_group_name = aws_cloudwatch_log_group.trail.name
  pattern        = each.value.when

  metric_transformation {
    name      = each.key
    namespace = "farm/security"
    value     = "1"
  }
}

# 한 줄이라도 있으면 알린다
resource "aws_cloudwatch_metric_alarm" "rule" {
  for_each            = local.rules
  alarm_name          = each.key
  alarm_description   = each.value.say
  namespace           = "farm/security"
  metric_name         = each.key
  statistic           = "Sum"
  period              = 60
  evaluation_periods  = 1
  threshold           = 1
  comparison_operator = "GreaterThanOrEqualToThreshold"
  treat_missing_data  = "notBreaching"
  alarm_actions       = [aws_sns_topic.security.arn]
}
```

`when`은 울릴 조건이고 `say`는 당번이 받을 글이다. 어떤 문턱을 넘었는지가 아니라 무슨 일인지와 처음 할 일을 적었다.

::: details 규칙 여덟을 모두 적은 locals
본문의 `locals` 대신 넣는다. 4절 표의 2번(손으로 만든 것), 3번(지우기), 6번(키)이 모두 여기서 나온다. `by_hand`는 승인을 거친 인프라 변경이 아닌 것을 고른다. 쿠버네티스의 노드를 늘리는 역할처럼 스스로 서버를 만드는 것이 있으면 거기에 더 적는다.

```hcl
locals {
  batch_key  = "AKIAIOSFODNN7EXAMPLE"
  vendor_key = "AKIAI44QH8DHBEXAMPLE"
  role       = "arn:aws:iam::111122223333:role"

  by_hand = "(($.userIdentity.type = \"IAMUser\") || ($.userIdentity.sessionContext.sessionIssuer.userName != \"farm-infra\"))"

  rules = {
    batch-place = {
      when = "{ ($.userIdentity.accessKeyId = \"${local.batch_key}\") && ($.sourceIPAddress != \"198.51.100.24\") }"
      say  = "배치 키가 배치 밖에서 쓰였다. 오늘 나가는 주소를 바꾼 사람이 없으면 키부터 끈다."
    }
    batch-work = {
      when = "{ ($.userIdentity.accessKeyId = \"${local.batch_key}\") && ($.eventName != \"GetSecretValue\") && ($.eventName != \"DescribeDBInstances\") && ($.eventName != \"GetParameter\") }"
      say  = "배치 키가 하지 않던 일을 했다. 오늘 배치를 고친 사람이 없으면 키부터 끈다."
    }
    vendor-used = {
      when = "{ $.userIdentity.accessKeyId = \"${local.vendor_key}\" }"
      say  = "업체 키가 쓰였다. 오늘 쓴다는 전화가 없었으면 키를 끄고 업체에 묻는다."
    }
    deploy-place = {
      when = "{ ($.eventName = \"AssumeRoleWithWebIdentity\") && ($.requestParameters.roleArn = \"${local.role}/farm-deploy\") && ($.userIdentity.userName != \"repo:saessak-farm@123456/farm-api@456789:ref:refs/heads/main\") }"
      say  = "main이 아닌 곳에서 배포 역할을 빌리려 했다. 그 브랜치를 올린 사람에게 묻는다."
    }
    emergency-used = {
      when = "{ $.requestParameters.roleArn = \"${local.role}/farm-emergency\" }"
      say  = "비상 역할이 쓰였다. 당번이 모르는 일이면 사고로 본다."
    }
    power-made = {
      when = "{ ${local.by_hand} && (($.eventName = \"CreateRole\") || ($.eventName = \"AttachRolePolicy\") || ($.eventName = \"PutRolePolicy\") || ($.eventName = \"UpdateAssumeRolePolicy\") || ($.eventName = \"CreateUser\") || ($.eventName = \"CreateAccessKey\")) }"
      say  = "키나 권한을 만들었거나, 만들려다 거절됐다. 누구의 자격 증명인지 보고 그것부터 끊는다."
    }
    server-made = {
      when = "{ ${local.by_hand} && ($.eventName = \"RunInstances\") && ($.userIdentity.invokedBy NOT EXISTS) }"
      say  = "배포를 거치지 않은 서버가 생겼다. 만든 계정이 앞뒤로 무엇을 했는지 본다."
    }
    delete-guard = {
      when = "{ ($.eventName = \"DeleteDBInstance\") || ($.eventName = \"DeleteDBInstanceAutomatedBackup\") || (($.eventName = \"ModifyDBInstance\") && ($.requestParameters.deletionProtection IS FALSE)) || ($.eventName = \"DeleteRecoveryPoint\") || ($.eventName = \"PutBackupVaultLockConfiguration\") || ($.eventName = \"DeleteBackupVaultLockConfiguration\") || ($.eventName = \"ScheduleKeyDeletion\") || ($.eventName = \"LeaveOrganization\") }"
      say  = "지우기 보호를 끄거나 백업을 지우거나 조직에서 나가려 했다. 데이터베이스와 잠긴 사본이 그대로인지부터 본다."
    }
  }
}
```

마지막 규칙은 백업 계정에도 똑같이 건다. 잠긴 사본은 거기에 있기 때문이다.
:::

켜고 나서 자주 걸리는 자리가 둘 있다. 하나는 14장에서 본 허락이다. 새 알람은 CloudWatch가 보내므로, `farm-security` 주제의 정책에 [`cloudwatch.amazonaws.com`](https://docs.aws.amazon.com/AmazonCloudWatch/latest/monitoring/Notify_Users_Alarm_Changes.html)도 적어야 한다. 빠지면 알람은 울리는데 글은 오지 않는다. 다른 하나는 늦는 시간이다. 활동 기록은 일이 일어나고 [평균 5분쯤 뒤에](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/send-cloudtrail-events-to-cloudwatch-logs.html) 들어온다.

```hcl
# 14장의 security_topic 정책에서 고칠 줄
identifiers = ["events.amazonaws.com", "cloudwatch.amazonaws.com"]
```

그래서 켠 날에 한 번 울려 본다. 상태를 손으로 [울림으로 바꾸면](https://docs.aws.amazon.com/AmazonCloudWatch/latest/APIReference/API_SetAlarmState.html) 진짜로 울렸을 때와 같은 길로 글이 간다. 잠시 뒤에는 제 상태로 돌아온다.

```bash
aws cloudwatch set-alarm-state --alarm-name batch-place \
  --state-value ALARM --state-reason "연습"
```

알람과 `farm-security`는 운영 계정에 있으니, 그 계정의 관리자까지 빼앗은 사람은 이것부터 지울 수 있다. 그래서 `cloudwatch:DeleteAlarms`와 `sns:DeleteTopic`처럼 알림을 지우거나 끄는 요청도 14장 울타리의 첫 규칙에 더해, 인프라를 고치는 역할 `farm-infra`와 비상 역할 말고는 하지 못하게 막는다. 그리고 앞의 명령을 아침마다 저절로 돌게 해 둔다. 연습 알림이 오지 않은 날은 조용한 것이 아니라 통로가 끊긴 것이니, 로그 계정에 쌓인 기록부터 연다.

### 같은 생각을 다른 기록에

처음 보는 짝을 찾는 이 방법은 AWS에서만 통하는 것이 아니다. 평소가 늘 같은 것이라면 무엇이든 짝을 지을 수 있다.

| 지켜볼 것 | 평소의 짝 | 기록이 있는 곳 |
|---|---|---|
| 배치의 데이터베이스 계정 | 쿠버네티스 노드, 새벽 | 데이터베이스의 접속 로그 |
| 연동 앱의 토큰 | 업체가 알려 준 주소 | 그 서비스의 로그인 기록 |
| 농사 비서의 모델 키 | 쓰기로 한 모델 하나 | 모델 회사의 사용량 기록 |
| 웹 서버의 폴더 | 배포가 넣은 파일 | 서버의 디스크 |

첫 줄이 깨지는 것은 배치의 계정이 낮에 쓰이거나 작업용 서버에서 쓰인 때다(17장). 접속 로그는 꺼져 있을 수도 있으니 먼저 확인한다. PostgreSQL이라면 [`log_connections`](https://www.postgresql.org/docs/current/runtime-config-logging.html)를 켜야 남는다. 둘째 줄은 [18장](/study/security/18-saas-oauth)의 연동 앱이고, 이쪽은 읽은 양이 갑자기 늘지 않았는지도 함께 본다. 셋째 줄은 [26장](/study/security/26-model-supply-chain)에서 훔친 AI 키가 보이던 신호다. 모델 회사들은 키와 모델로 나눈 사용량을 프로그램으로 받아 볼 수 있게 해 둔다([Anthropic](https://platform.claude.com/docs/en/manage-claude/usage-cost-api), [OpenAI](https://platform.openai.com/docs/api-reference/usage)). 한 시간마다 받아 처음 보는 모델이 나왔는지, 답이 한두 낱말뿐인 요청이 늘었는지 본다. 마지막 줄은 [11장](/study/security/11-late-patch)의 웹셸을 찾는 법이다. 배포가 넣지 않은 파일이 하나라도 있으면 울린다. 컨테이너를 쓰는 새싹농장은 10장에서 파일을 새로 쓰지 못하게 잠갔으니 이 줄이 필요 없다.

사람도 볼 때가 있다. 개발자의 노트북에서 백신이 무언가를 지웠다고 알려 온 날이다. [3장](/study/security/03-who-and-why)에서 본 것처럼 그 노트북에 있던 로그인은 이미 남의 손에 있을지 모른다. 앞에서 사람을 뺀 것은 모두를 날마다 볼 수 없어서였다. 한 사람의 며칠 치라면 볼 수 있다. GitHub의 감사 기록, 회사 메일의 로그인 기록, AWS의 활동 기록에서 그 사람의 이름을 뽑아 본인이 모르는 주소를 찾는다.

## 6. 오탐에 묻히면

잘 다듬은 규칙에도 오탐은 섞인다. 그것을 어떻게 다루느냐가 무엇을 가르는지 보여 준 시험이 있다. 미국 사이버보안 기관 CISA가 2026년 8월에 공개한 모의해킹이다. 허락을 받고 두 조직을 같은 때 비슷한 방법으로 공격해 보았다.

수도 회사인 한쪽에서는 직원 셋이 시험용 피싱 메일에 걸렸다. 보안팀은 경보를 받고 세 컴퓨터를 각각 [2분, 10분, 20분 만에](https://www.waterisac.org/tlpclear-cisas-red-team-advisory-puts-a-water-utility-under-the-microscope-with-encouraging-results) 망에서 떼어 냈다. 다른 쪽은 끝까지 알아채지 못했다. 경보가 없었던 것이 아니다. [수천 건의 오탐](https://securityaffairs.com/197901/hacking/cisa-red-team-fully-compromised-two-critical-infrastructure-orgs.html)이 쌓여 있었고, 진짜보다 더 심각하다고 표시된 것이 많았다. 그 속에서 진짜를 열어 본 사람도 있었다. 그런데 경보가 가리킨 서버가 누구의 것이고 무엇을 하는 것인지 찾지 못했고, 결국 오탐이라고 적어 닫았다.

앞의 회사가 빨랐던 까닭을 WaterISAC(미국 수도 업계가 위협 정보를 나누는 모임)은 도구에서 찾지 않는다. 무엇이 평소인지 알아서 낯선 것이 눈에 띄었고, 막는 사람이 바로 움직일 수 있었다는 것이다. 그렇다고 끝까지 막아 낸 것은 아니다. CISA가 이미 들어온 셈 치고 안에서 다시 시작하자 클라우드의 메일까지 갔다. 빨리 알아채는 일이 고리를 끊는 일을 대신해 주지는 않는다.

### 주인을 적어 둔다

새벽 3시에 온 글에 `i-1234567890abcdef0` 같은 서버 번호만 적혀 있다면, 새싹농장의 당번도 같은 자리에서 막힌다. 그래서 만드는 것마다 주인과 하는 일을 적어 둔다. Terraform에서는 한 번 적으면 그 코드로 만드는 모든 것에 붙는다. AWS가 대신 띄우는 쿠버네티스 노드에는 [따라가지 않으므로](https://docs.aws.amazon.com/eks/latest/userguide/eks-using-tags.html), 노드 그룹의 시작 템플릿에 한 번 더 적는다.

```hcl
provider "aws" {
  region = "ap-northeast-2"

  default_tags {
    tags = {
      owner = "sora"       # 물어볼 사람
      what  = "farm-batch" # 하는 일
    }
  }
}
```

당번은 번호로 이름표를 찾는다.

```bash
aws ec2 describe-tags --filters "Name=resource-id,Values=i-1234567890abcdef0" \
  --query 'Tags[].[Key,Value]' --output text
```

이름표가 없는 서버가 나왔다면 그것도 답이다. 코드로 만든 것이 아니라는 뜻이니 사고로 보고 시작한다.

### 달마다 솎아 낸다

알림 목록은 그냥 두면 자란다. 새싹농장은 달마다 한 번, 그달에 울린 것을 모두 펴 놓고 셋으로 나눈다. 진짜였던 것, 헛것이지만 볼 만했던 것, 볼 필요가 없던 것이다. 마지막 것이 되풀이되면 조건을 좁히거나 아침 목록으로 내린다. 알림을 줄이는 다른 방법은 [관측성 스터디 15장](/study/observability/15-slo-sli-alerting)에 있다.

닫는 글에는 까닭을 한 줄 적는다. "모르겠다"도 받아 준다. 14장에서 본 Microsoft의 링크도 회사의 자동 검사가 한 번은 찾아냈지만 오탐으로 잘못 표시되어 지나갔다. 모르는 것을 모른다고 적어 두면 낮에 누군가 이어서 보지만, 오탐이라고 적으면 거기서 끝난다.

당번이 물어보지 않고 해도 되는 일도 미리 적어 둔다. CISA의 시험에서 늦은 쪽은 누가 움직여도 되는지 몰라서도 느려졌다. 새싹농장은 이것을 [28장](/study/security/28-incident-response)의 계획에 적는다.

## 7. 미끼 놓기

오탐이 거의 없는 알림을 만드는 방법이 하나 있다. 아무도 쓸 일이 없는 것을 일부러 놓아두고, 누가 건드리면 울리게 한다. 3절의 GitHub 사고에서 공격자는 이튿날부터 훔친 토큰으로 비밀값을 더 찾아다녔는데, 그 움직임을 알려 준 것이 [미끼](https://blog.github.com/security/update-on-the-may-2026-github-security-incident/)였다. 회사가 진짜처럼 꾸며 놓아둔 가짜 토큰이다. 쓰는 사람이 없으니, 울렸다면 누가 뒤지고 있다는 뜻이다.

만들기 쉬운 것은 가짜 AWS 키다. [Canarytokens](https://docs.canarytokens.org/guide/aws-keys-token.html)라는 웹사이트에서 만들면 진짜와 똑같이 생긴 파일을 준다. 누가 그 키를 써 보면 우리에게 알림이 온다. AWS의 기록을 거쳐 오기 때문에 2분에서 30분쯤 늦을 수 있다.

어디에 놓을까? 훔치러 온 사람은 뒤지고 우리는 볼 일이 없는 자리가 좋다. 새싹농장은 두 곳을 골랐다.

첫째는 작업용 서버의 `~/.aws/credentials`다. 17장에서 서버에 적힌 열쇠를 모두 치웠으니 거기 있는 키는 미끼뿐이다. 소라가 모르고 쓰는 일이 없도록 `default`가 아닌 이름으로 적는다. 둘째는 가짜 농장이다. 농장을 하나 만들고 목록과 검색에서 빼 두면, 화면을 눌러서는 거기에 갈 수 없다. 그 번호를 여는 것은 주소의 번호를 하나씩 올리는 쪽뿐이다. 1절에서도, 쿠팡에서도 공격자는 회원번호를 차례로 올렸다. 3절의 `audit` 로그에 이 농장의 번호가 찍히면, 열렸든 거절됐든 울린다. 서비스를 새로 들일 것도 없이 규칙 한 줄이면 된다.

놓지 말아야 할 자리도 있다. 공개 저장소에 두면 8장에서 본 것처럼 1분 안에 기계가 주워 가서, 훔친 사람이 없어도 울린다. 진짜 권한이 있는 키를 미끼로 쓰지도 않는다. 놓은 자리와 날짜는 팀이 모두 아는 곳에 적어 둔다. 모르고 써 본 동료가 없어야, 울린 날 망설이지 않는다.

미끼가 울렸다면 그 자리를 읽을 수 있는 사람이 안에 있다. 옆에 있던 진짜 비밀값도 모두 새었다고 보고 28장의 순서로 넘어간다.

::: tip 오늘 할 수 있는 것
- `aws cloudtrail describe-trails --query 'trailList[].[Name,IsMultiRegionTrail,S3BucketName]' --output text`를 쳐 본다. 아무것도 나오지 않으면 활동 기록은 90일 치뿐이다. 3절의 추적부터 만든다.
- 이미 켜 둔 알람 하나를 5절의 `aws cloudwatch set-alarm-state`로 울려, 당번의 휴대폰이 울릴 때까지 몇 분이 걸리는지 잰다.
- 서버 한 대에 미끼 키를 하나 놓고, 놓은 자리와 날짜를 팀 문서에 적는다.
:::

::: tip 핵심 정리
- 로그가 있는 것과 알아채는 것은 다르다. 기록이 남고, 알림이 울리고, 맡은 사람에게 닿고, 뜻을 바로 읽는 네 걸음이 모두 이어져야 한다.
- 기록에는 누가 누구의 것을 보았는지를 적고 비밀값은 적지 않는다. 서버 밖에 두고 1년을 넘겨 남긴다.
- 밤에 깨울 일은 열 가지를 넘기지 않는다. 바로 할 일이 있고, 아침까지 기다리면 더 잃고, 대개 진짜인 것만 남긴다.
- 사람이 아니라 프로그램의 평소를 배우면 적게 울리고도 잘 잡는다. 그래도 놓치는 것이 있으니 다른 모양의 알림을 겹친다.
- 뜻을 모르는 경보를 오탐이라고 닫지 않는다. 자산마다 주인을 적어 두고, 미끼를 놓아 오탐이 거의 없는 알림을 하나 둔다.
:::

::: details 확인 문제
1. 토요일 새벽 2시, 데이터베이스의 CPU가 95%라는 알림이 왔다. 무거운 조회 하나를 멈추자 값이 내려갔다. 다시 잠들기 전에 무엇을 더 보겠는가?
2. 지난달에 울린 알림 40번 가운데 38번이 "처음 보는 주소에서 로그인한 개발자"였고 모두 본인이었다. 동료가 이 알림을 끄자고 한다. 어떻게 하겠는가?
3. 작업용 서버에 놓아둔 미끼 키가 낮 2시에 쓰였다. 서버는 멀쩡해 보이고 다른 알림도 없다. 무슨 뜻이고, 무엇부터 하겠는가?

**답 가이드**
1. 무엇이 무거웠는지는 찾았으니 누가 돌렸는지를 본다. 접속한 계정과 주소가 평소의 짝인지, 배치나 배포의 일정과 맞는지 확인한다. 낯선 곳에서 왔다면 멈춘 것은 작업 하나일 뿐이고 열쇠는 그대로 남의 손에 있다. 사고로 보고 28장의 순서를 시작한다. 가리지 못했다면 과부하라고 닫지 말고 모른다고 적은 뒤 다른 사람을 깨운다.
2. 그냥 끄면 남이 로그인한 날도 보이지 않는다. 사람은 주소로 가리기 어려우니 받는 사람을 바꾼다. 당번 대신 본인에게 보내고, 본인이 아니라고 답할 때만 당번을 부른다. 당번에게는 프로그램의 키가 낯선 곳에서 쓰인 것만 남기고, 고친 뒤 한 달을 두고 다시 센다.
3. 그 서버의 파일을 읽을 수 있는 누군가가 안에 있다. 미끼는 쓸 사람이 없는 것이라, 다른 데가 멀쩡해 보인다는 것이 반대 증거가 되지 않는다. 서버를 끄거나 지우지 말고 사고로 연다. 같은 서버에 있던 비밀값과 거기 로그인했던 계정이 다른 곳에서 쓰였는지 본다.
:::

## 다음 챕터

[사고가 났을 때](/study/security/28-incident-response)는 울린 알림이 진짜였던 날의 이야기다. 처음 한 시간에 할 일과 하지 말아야 할 일, 끊고 바꾸고 알리는 순서를 미리 정해 둔다.
