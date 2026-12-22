---
title: "클라우드의 열린 문"
description: "하루짜리 행사에 준 권한이 운영 DB까지 이어진 사고와, 토큰 하나가 사흘 만에 관리자가 된 사고를 따라가며 역할을 좁히고, 열린 저장소를 닫고, 계정에서 먼저 켤 것을 고른다."
date: 2026-12-22
tags: [보안, 클라우드, AWS, 접근 권한]
prev: /study/security/13-ci-cd
next: /study/security/15-ssrf
---

# 클라우드의 열린 문

::: info 학습 목표
- 클라우드에서 난 사고를 보고, 클라우드 회사가 맡은 몫과 우리가 맡은 몫을 가를 수 있다.
- 역할 하나의 권한이 다음 권한을 여는 과정을 설명하고, 어느 걸음에서 끊을지 고를 수 있다.
- 배포 역할을 하는 일 하나만큼으로 좁히고, 계정 바깥에 울타리를 두르는 설정을 쓸 수 있다.
- 저장소와 공유 링크가 누구에게 언제까지 열려 있는지 점검할 수 있다.
- 클라우드 계정에서 이미 되어 있는 것과 직접 켜야 하는 것을 구별할 수 있다.
:::

13장에서 새싹농장은 저장소에서 AWS 키를 없앴다. 이제 빌드는 배포할 때마다 AWS의 **역할**(role)을 하나 빌려 쓴다. 역할은 권한을 적어 둔 옷과 같아서, 입고 있는 동안 거기 적힌 일을 할 수 있다. 누가 이 옷을 빌릴 수 있는지는 13장에서 정했다. 옷에 무엇을 적을지는 아직 정하지 않았다.

그 일이 왜 따로 한 장이 되는지는 두 사고가 보여 준다. 하나는 아무도 쓰지 않던 GitHub 권한에서, 다른 하나는 편집기의 확장 하나에서 시작했다. 들어온 길은 작고 흔했다. 피해의 크기를 정한 것은 그다음에 손에 들어온 권한이었다.

## 1. 하루짜리 행사 때문에 받은 권한

2018년 4월, 미국의 주류 배달 서비스 드리즐리가 사내에서 하루짜리 해커톤을 열었다. 회사는 한 임원이 참가할 수 있도록 GitHub 저장소를 볼 권한을 주었다. 행사는 그날로 끝났다. 임원은 그 뒤로 저장소를 한 번도 열지 않았고, 2020년 초에는 다른 자회사로 옮겨 갔다. 권한은 그대로 남아 있었다.

2020년 7월 초, 누군가 그의 GitHub 계정에 들어왔다. 다른 곳에서 샌 비밀번호를 그대로 넣어 본 것이다. 일곱 글자짜리 비밀번호를 여러 곳에서 돌려 쓰고 있었고 다중 인증은 꺼져 있었다. 저장소에는 소스코드와 함께 AWS와 데이터베이스의 접속 정보가 들어 있었다. 공격자는 이것으로 AWS의 보안 설정을 바꿔 운영 환경까지 길을 냈고, 약 250만 명의 기록이 든 사용자 테이블을 통째로 가져갔다. 회사는 스스로 알아채지 못했다. 고객의 계정이 다크웹에서 팔린다는 보도를 보고서야 알았다. 이 경위는 미국 연방거래위원회(FTC)의 [고발장](https://www.ftc.gov/system/files/ftc_gov/pdf/202-3185-Drizly-Complaint.pdf)에 적혀 있다.

![드리즐리 사고의 네 단계와 단계마다 끊을 수 있던 자리](/images/study-security/14-drizly-chain-light.png)
![드리즐리 사고의 네 단계와 단계마다 끊을 수 있던 자리](/images/study-security/14-drizly-chain-dark.png)

앞의 두 고리는 [8장](/study/security/08-secrets-and-leftover-access)에서 본 모양이다. 일이 끝났는데 남은 권한이 문을 열었고, 저장소에 적힌 키가 다음 문을 열었다. 8장에서 남은 것은 외주 업체에 내준 키였고 여기서는 저장소의 초대였다. 거두지 않아도 아무도 불편하지 않았다는 점이 같다. 행사를 준비하던 날, 이 권한이 2년 뒤에 쓰이리라고 떠올릴 수 있는 사람은 드물다. 그래서 하루짜리 권한은 줄 때 끝나는 날을 함께 정해 둔다.

고발장은 돈이 많이 들지 않는 방법 셋을 꼽았다. 권한을 정기적으로 훑어보기, 저장소에 들어오는 모든 직원에게 다중 인증을 요구하기, 저장소에서 비밀값을 찾아내기다. 이 가운데 하나만 했어도 막았을 가능성이 크다고 적었다. 새싹농장도 이참에 GitHub 조직의 설정에서 [다중 인증을 필수로](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-two-factor-authentication-for-your-organization/requiring-two-factor-authentication-in-your-organization) 바꿨다.

그런데 셋째 고리가 남는다. 저장소에서 나온 키로 어떻게 AWS의 보안 설정까지 바꿀 수 있었을까? 그 키에 그럴 권한이 있었기 때문이다. 이 장의 나머지는 이 고리에 관한 이야기다.

## 2. 누가 책임지나

이 사고에서 AWS가 뚫린 것은 아니다. 드리즐리의 데이터베이스는 RDS라는, AWS가 대신 돌려 주는 서비스에 있었다. 운영체제를 고치고 데이터베이스 프로그램을 새 판으로 올리는 일은 [AWS가 맡는다](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Welcome.html). 열린 것은 드리즐리가 맡은 쪽의 문이었다.

클라우드를 쓰는 것은 건물에 세 들어 사는 것과 비슷하다. 건물의 기초와 전기와 정문은 건물주가 맡는다. 우리 사무실의 문을 잠그고, 열쇠를 누구에게 줄지 정하고, 금고에 무엇을 넣을지 정하는 것은 세입자의 일이다. AWS는 이렇게 나눈 것을 [공동 책임 모델](https://aws.amazon.com/compliance/shared-responsibility-model/)이라고 부른다.

경계는 서비스마다 다르다. 같은 데이터베이스라도 가상 서버(EC2)에 직접 깔면 우리 일이 늘고, RDS에 맡기면 줄어든다.

![EC2에 직접 깐 DB, RDS에 맡긴 DB, S3에 둔 파일에서 우리와 AWS가 저마다 맡는 일](/images/study-security/14-shared-responsibility-light.png)
![EC2에 직접 깐 DB, RDS에 맡긴 DB, S3에 둔 파일에서 우리와 AWS가 저마다 맡는 일](/images/study-security/14-shared-responsibility-dark.png)

오른쪽으로 갈수록 AWS가 맡는 칸이 늘어난다. 하지만 위의 세 줄은 어느 서비스를 골라도 우리 몫이다. "관리형 서비스를 쓰니 보안은 맡겼다"는 말은 아래쪽 줄에 대해서만 맞다. 드리즐리의 문도, 다음 절에서 볼 회사의 문도 위의 세 줄에서 열렸다.

새싹농장은 이 그림대로 일을 나눴다. 아래쪽 줄은 되도록 맡긴다. 데이터베이스는 RDS에, 밭 사진은 S3에 둔다. 위의 세 줄은 맡길 수 없으므로 직접 본다. 누가 무엇을 할 수 있는지는 4절에서, 누가 닿을 수 있는지는 5절에서 좁힌다.

## 3. 토큰 하나에서 관리자까지 72시간

이번 회사는 키 없는 배포를 이미 하고 있었다. 13장에서 만든 그 방식이다. Google Cloud의 [위협 보고서](https://services.google.com/fh/files/misc/cloud_threat_horizons_report_h12026.pdf)가 회사 이름을 가리고 실은 이야기다.

첫날, 직원 한 명이 코드 편집기를 켰다. 편집기의 확장이 저절로 갱신되면서 13장에 나온 Nx의 악성 판이 함께 돌았고, 컴퓨터에 있던 GitHub 토큰이 밖으로 나갔다. 직원이 한 일은 편집기를 켠 것뿐이다.

이틀 뒤, 공격자는 그 토큰으로 회사의 GitHub을 둘러보았다. 빌드에 들어 있던 비밀값을 뽑아 서비스 계정을 하나 손에 넣었다. 서비스 계정은 사람이 아니라 프로그램이 쓰는 계정이다.

그다음 날에는 이 계정으로 배포 작업인 것처럼 AWS에 역할을 달라고 했다. AWS는 내주었다. 믿기로 한 GitHub에서 온 작업이었으니 정해 둔 규칙대로 한 것이다. 받은 것은 인프라를 만드는 배포 역할이었고, 거기에는 새 역할을 만들 권한까지 들어 있었다. 공격자는 새 역할을 하나 만들고 관리자 권한을 붙였다.

그 뒤로는 막을 것이 없었다. S3의 자료를 빼내고, 운영 서버와 데이터베이스를 지우고, 내부 저장소의 이름을 바꿔 공개로 돌렸다. 토큰 하나가 관리자가 되기까지 72시간이 걸리지 않았다. 회사는 첫 침입 사흘 뒤에 알아채고 접근을 모두 끊었다.

![GitHub 토큰에서 관리자 역할까지 걸음마다 다음 걸음을 열어 준 권한과 끊을 자리](/images/study-security/14-token-to-admin-light.png)
![GitHub 토큰에서 관리자 역할까지 걸음마다 다음 걸음을 열어 준 권한과 끊을 자리](/images/study-security/14-token-to-admin-dark.png)

가운데 칸을 위에서 아래로 읽어 보면 모두 누군가 일을 하라고 준 권한이다. AWS나 GitHub의 취약점을 뚫은 자리는 없다. 그 가운데 피해의 크기를 정한 것은 셋째 칸이다. 배포 역할은 관리자가 아니었다. 그래도 역할을 만들고 권한을 붙일 수 있으면 관리자와 다름없다. 내 옷에 없는 권한이 필요하면, 그 권한이 적힌 옷을 새로 지어 입으면 되기 때문이다.

그래서 역할을 볼 때는 지금 무엇을 할 수 있는지와 함께, 그것으로 무엇을 얻을 수 있는지를 묻는다. 정책에 다음 이름이 보이면 그 역할은 관리자가 될 수 있는 역할이다.

- `iam:AttachRolePolicy`, `iam:PutRolePolicy`: 역할에 권한을 더 붙인다.
- `iam:CreateRole`: 새 역할을 만든다. 위의 것과 함께 있으면 관리자를 만들어 낼 수 있다.
- `iam:UpdateAssumeRolePolicy`: 이미 있는 센 역할을 빌릴 수 있게 조건을 바꾼다.
- `iam:*`이나 `*`: 위의 것이 모두 들어 있다.

그림의 오른쪽 칸은 걸음마다 끊을 자리다. 맨 위는 개발자의 토큰을 필요한 저장소와 짧은 기간으로 좁히는 것이고, 그다음은 13장에서 `sub`를 좁힌 일이다. 어느 칸에서든 끊을 수 있지만 하나만 고른다면 셋째 칸이다. 앞의 둘이 뚫려도 피해가 거기서 멈춘다.

이 회사는 오래 사는 키 대신 OIDC로 배포하고 있었다. 그런데도 이렇게 됐다. OIDC는 키를 없애 주지만 역할의 권한까지 줄여 주지는 않는다. 권한을 줄이는 일은 따로 해야 한다.

## 4. 권한 줄이기

새싹농장의 배포 역할도 넓었다. 권한이 모자라 배포가 멈출 때마다 하나씩 더하다가, 어느 바쁜 날 관리자 권한을 통째로 붙였다. 그 뒤로 배포는 한 번도 막히지 않았고, 아무도 그 역할을 다시 열어 보지 않았다.

```hcl
# 고치기 전
resource "aws_iam_role_policy_attachment" "deploy" {
  role       = aws_iam_role.deploy.name
  policy_arn = "arn:aws:iam::aws:policy/AdministratorAccess"
}
```

### 역할 하나에 일 하나

줄이려면 이 역할이 실제로 하는 일부터 적어 본다. 이미지를 만들어 ECR(컨테이너 이미지를 두는 AWS의 저장소)에 올린다. 새 이미지로 파드를 바꾸는 일은 클러스터 안의 배포 도구가 맡고 있으니 이것이 전부다. 그러면 권한도 그만큼만 준다.

```hcl
resource "aws_ecr_repository" "farm_api" {
  name                 = "farm-api"
  image_tag_mutability = "IMMUTABLE" # 한 번 올린 태그는 다른 이미지로 바꿀 수 없다
}

resource "aws_iam_role" "deploy" {
  name               = "farm-deploy"
  assume_role_policy = data.aws_iam_policy_document.deploy_trust.json # 13장에서 만든 조건
}

# farm-api 이미지를 올리는 일만 한다
data "aws_iam_policy_document" "deploy" {
  statement {
    actions   = ["ecr:GetAuthorizationToken"]
    resources = ["*"]
  }

  statement {
    actions = [
      "ecr:BatchCheckLayerAvailability",
      "ecr:BatchGetImage",
      "ecr:InitiateLayerUpload",
      "ecr:UploadLayerPart",
      "ecr:CompleteLayerUpload",
      "ecr:PutImage",
    ]
    resources = [aws_ecr_repository.farm_api.arn]
  }
}

resource "aws_iam_role_policy" "deploy" {
  name   = "push-farm-api"
  role   = aws_iam_role.deploy.id
  policy = data.aws_iam_policy_document.deploy.json
}
```

[AWS 문서](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-push-iam.html)에 있는 이미지 올리기 권한을 `farm-api` 저장소 하나로 묶은 것이다. `ecr:GetAuthorizationToken`은 저장소를 지정할 수 없는 권한이라 별표로 둔다. 이 장의 Terraform은 모두 AWS 공급자 6.75.0에서 `terraform validate`로 이름과 문법을 확인했다.

이제 이 역할을 빼앗겨도 할 수 있는 일은 이미지를 올리는 것뿐이다. 그것도 가벼운 일은 아니라서 한 겹을 더 두었다. `IMMUTABLE`로 만든 저장소에서는 이미 있는 태그에 [다른 이미지를 덮어쓸 수 없다](https://docs.aws.amazon.com/AmazonECR/latest/userguide/image-tag-mutability.html). 13장에서 남의 태그가 옮겨져 당한 일이 우리 이미지에서 되풀이되지 않게 한 것이다.

### 역할을 만드는 일은 떼어 놓는다

Terraform으로 서버와 역할을 만드는 작업은 어떨까? 이 일에는 역할을 만드는 권한이 정말로 필요하다. 없앨 수 없으니 떼어 놓는다. 앞의 위협 보고서도 이런 권한은 늘 쥐고 있지 말고 승인을 거쳐 쓰라고 권한다. 새싹농장은 인프라 코드를 다른 저장소로 옮기고 `farm-infra`라는 역할을 따로 만들었다. 이 역할의 `sub` 조건은 인프라 저장소의 `main` 브랜치만 가리키고, `main`에는 다른 사람의 승인을 받은 변경만 들어간다. 이미지는 하루에도 몇 번씩 올리지만 인프라는 가끔 바꾸므로, 한 번 더 살핀다고 일이 느려지지도 않는다.

여기에 상한선을 더할 수도 있다. AWS의 [권한 경계](https://docs.aws.amazon.com/IAM/latest/UserGuide/access_policies_boundaries.html)는 역할이 가질 수 있는 권한의 최대치를 정해 둔다. `farm-infra`가 이 경계를 두른 역할만 만들 수 있게 해 두면, 이 역할을 빼앗겨도 관리자를 만들어 내지는 못한다.

### 조직의 울타리

역할을 잘 나눠 두어도 어느 바쁜 날 누군가 다시 넓힐 수 있다. 그날을 위해 계정 바깥에서 한 번 더 막는다. AWS Organizations를 쓰면 계정 여럿을 한 조직으로 묶고, 계정마다 넘지 못할 선을 그을 수 있다. 이 선을 적는 문서가 **SCP**(서비스 제어 정책)다. SCP는 권한을 주지 않고 막기만 하는데, 그 계정 안에서는 [관리자 역할도 루트도](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_policies_scps.html) 이 선을 넘지 못한다.

새싹농장은 먼저 운영 계정과 개발 계정을 나눴다. 그리고 운영 계정에 이런 선을 그었다.

```hcl
data "aws_iam_policy_document" "guardrail" {
  # 역할을 만들고 고치는 일은 정해 둔 역할만 한다
  statement {
    effect = "Deny"
    actions = [
      "iam:CreateRole",
      "iam:AttachRolePolicy",
      "iam:PutRolePolicy",
      "iam:UpdateAssumeRolePolicy",
    ]
    resources = ["*"]

    condition {
      test     = "ArnNotLike"
      variable = "aws:PrincipalArn"
      values = [
        "arn:aws:iam::*:role/farm-infra",
        "arn:aws:iam::*:role/farm-emergency", # 사고 때만 쓰는 비상문
      ]
    }
  }

  # 오래 사는 키를 만드는 일, 기록을 끄는 일, 조직에서 나가는 일은 아무도 못 한다
  statement {
    effect = "Deny"
    actions = [
      "iam:CreateUser",
      "iam:CreateAccessKey",
      "cloudtrail:StopLogging",
      "cloudtrail:DeleteTrail",
      "guardduty:DeleteDetector",
      "organizations:LeaveOrganization",
    ]
    resources = ["*"]
  }
}

resource "aws_organizations_policy" "guardrail" {
  name    = "farm-guardrail"
  type    = "SERVICE_CONTROL_POLICY"
  content = data.aws_iam_policy_document.guardrail.json
}

resource "aws_organizations_policy_attachment" "prod" {
  policy_id = aws_organizations_policy.guardrail.id
  target_id = "111122223333" # 운영 계정
}
```

첫 규칙은 3절의 셋째 걸음을 막는다. 배포 역할에 실수로 넓은 권한이 붙더라도 역할을 만들고 고칠 수는 없다. 알림을 지우거나 끄는 요청도 [27장](/study/security/27-detection)에서 이 규칙에 더한다. 둘째 규칙은 오래 사는 키를 새로 만드는 일과, 들어온 사람이 기록부터 끄는 일을 막는다. 조직에서 나가는 일도 막는데, 나간 계정에는 [SCP가 더는 걸리지 않기](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_accounts_remove.html) 때문이다. 사람이 쓸 키까지 막아도 되는 까닭은 개발자들이 통합 로그인(IAM Identity Center)으로 들어와 그때그때 짧은 자격 증명을 받기 때문이다.

![새어 나간 토큰이 배포 역할까지 가지만 역할을 만들지 못하고 멈추는 모습](/images/study-security/14-fence-light.png)
![새어 나간 토큰이 배포 역할까지 가지만 역할을 만들지 못하고 멈추는 모습](/images/study-security/14-fence-dark.png)

그림에서 새어 나간 토큰은 여전히 배포 역할까지 간다. 그러나 할 수 있는 일은 이미지를 올리는 것뿐이고, 3절에서 관리자를 만들어 낸 길은 막혀 있다.

울타리를 칠 때 조심할 것이 셋 있다. 먼저 비상문을 하나 남긴다. 빼앗긴 역할을 끊으려면 그 역할에 거부 정책을 붙여야 하는데, 이것도 첫 규칙이 막는 일이기 때문이다. 이 비상 역할은 평소에 관리할 때 쓰는 권한([17장](/study/security/17-lateral-movement)에서 나눈다)과 따로 두고, 사고가 난 날에만 쓴다. 빌릴 수 있는 사람은 소라와 그 주에 알림을 받는 당번뿐이고, 당번을 넘길 때 함께 바꾼다. 누가 빌리는 순간 알림이 울린다. 통합 로그인이 멈춘 날에는 이 역할을 빌리러 들어갈 문까지 닫힌다. 그래서 AWS가 [권하는 대로](https://docs.aws.amazon.com/wellarchitected/latest/security-pillar/sec_permissions_emergency_process.html) 비상용 계정을 따로 두고, 소라와 개발자 한 명의 사용자를 다중 인증까지 걸어 미리 만들어 둔다. 평소에는 쓰지 않으므로 여기에 누가 로그인하기만 해도 알림이 울리게 한다.

둘째로 SCP는 조직을 대표하는 관리 계정에는 걸리지 않는다. 그래서 관리 계정에는 서비스를 두지 않는다. 대신 선을 고칠 일이 생기면 여기서 고친다. 둘째 규칙에는 예외를 두지 않아서 비상 역할로도 새 키를 만들지 못한다. 키밖에 받지 못하는 업체처럼 새 키가 꼭 필요한 날에는, 관리 계정에서 키를 막는 두 줄만 잠깐 뺐다가 키를 만든 뒤 다시 넣는다. 번거로운 만큼 드물게 하게 된다.

마지막으로 잘못 그은 선은 운영 중인 일까지 멈춘다. AWS도 조직 전체에 바로 걸지 말고 계정을 하나씩 옮겨 가며 시험하라고 권한다.

### 쓰지 않는 권한 찾기

이미 넓어진 역할에서 무엇을 빼도 되는지는 알기 어렵다. IAM Access Analyzer가 도와주는 것이 셋 있다. 바깥에 열린 자원을 찾아 주고, 역할이 실제로 쓴 권한만 모아 정책의 초안을 만들어 주고, 오래 쓰지 않은 권한을 알려 준다. 앞의 둘은 [무료이고](https://aws.amazon.com/iam/access-analyzer/pricing/) 마지막 것은 역할과 사용자 수만큼 요금이 든다. 초안은 CloudTrail에 쌓아 둔 활동 기록을 [최대 90일](https://docs.aws.amazon.com/IAM/latest/UserGuide/access-analyzer-policy-generation.html)까지 보고 만든다. 반년에 한 번 도는 일의 권한은 빠질 수 있으니, 그대로 붙이지 말고 읽어 본 다음 붙인다.

## 5. 열린 저장소와 지나치게 넓은 링크

지금까지는 누가 무엇을 할 수 있는지를 좁혔다. 이번에는 누가 닿을 수 있는지다. 클라우드의 파일 저장소가 인터넷에 열려 있었다는 기사는 낯설지 않다. AWS의 S3는 파일을 버킷이라는 통에 담아 두는 서비스인데, 그런 기사 때문에 버킷은 원래 공개라고 아는 사람도 있다. 실제로는 [처음부터 비공개가 기본](https://aws.amazon.com/about-aws/whats-new/2022/12/amazon-s3-automatically-enable-block-public-access-disable-access-control-lists-buckets-april-2023/)이었다. 사고는 누군가 연 버킷에서 난다.

2023년 4월부터는 실수로 여는 길도 좁아졌다. 새로 만드는 버킷은 공개 차단(Block Public Access)이 [켜진 채로](https://aws.amazon.com/about-aws/whats-new/2023/04/amazon-s3-security-best-practices-buckets-default/) 나온다. 정책을 잘못 적어 모두에게 열더라도 이 차단이 먼저 걸린다. 남은 구멍은 둘이다. 그 전에 만든 버킷은 그대로이고, 새 버킷도 누가 차단을 끄면 열린다. 차단을 계정 전체에 걸면 둘 다 덮인다.

```hcl
resource "aws_s3_account_public_access_block" "this" {
  block_public_acls       = true
  ignore_public_acls      = true
  block_public_policy     = true
  restrict_public_buckets = true
}
```

적지 않은 값은 꺼진 것으로 치므로 넷을 모두 적는다. 앞의 둘은 파일마다 공개를 표시하던 옛 방식(ACL)을, 뒤의 둘은 버킷 정책으로 여는 방식을 막는다. 걸기 전에 일부러 열어 둔 버킷이 있는지 살핀다. 웹사이트의 그림처럼 누구나 봐도 되는 파일은 버킷을 여는 대신 앞에 CloudFront를 세우고, 버킷은 [CloudFront에게만](https://docs.aws.amazon.com/AmazonCloudFront/latest/DeveloperGuide/private-content-restricting-access-to-s3.html) 열어 준다.

### 링크도 열쇠다

저장소를 닫아 두어도 링크 하나가 열어 버리는 일이 있다. Microsoft의 AI 연구자가 GitHub에 학습 자료를 내려받을 링크를 올렸다. 링크 끝에는 SAS 토큰이라는 서명된 허가증이 붙어 있었다. 이것만 있으면 로그인하지 않아도 파일을 받을 수 있다. 자료가 든 저장소 계정은 비공개였고, 관리 화면에서 보아도 비공개였다. 그런데 이 허가증은 학습 자료만이 아니라 저장소 계정 전체를 열었고, 고치고 지우는 것까지 허락했으며, 2051년까지 통했다. 직원 두 명의 컴퓨터 백업을 포함해 38TB가 링크를 가진 누구에게나 열려 있던 셈이다.

이 일은 침해사고가 아니라 연구자의 발견으로 알려졌다. 보안 회사 [Wiz가 제보했고](https://www.wiz.io/blog/38-terabytes-of-private-data-accidentally-exposed-by-microsoft-ai-researchers) Microsoft는 이틀 뒤인 2023년 6월 24일에 막았다. [회사의 발표로는](https://www.microsoft.com/en-us/msrc/blog/2023/09/microsoft-mitigated-exposure-of-internal-information-in-a-storage-account-due-to-overly-permissive-sas-token) 고객 자료는 없었다. 회사의 자동 검사도 이 링크를 찾아낸 적이 있었지만, 오탐으로 잘못 표시되어 지나갔다고 한다.

새싹농장도 비슷한 링크를 쓴다. 밭 사진은 비공개 버킷에 두고, 농장주 민지가 사진을 열 때마다 서버가 그 사진만 볼 수 있는 링크를 만들어 준다. S3에서는 미리 서명한 링크(presigned URL)라고 부른다. 어떻게 생겼는지 AWS 문서의 예시 키로 만들어 보았다. 읽기 쉽게 줄을 나눴다.

```bash
$ aws s3 presign s3://saessak-field-photos/minji/field-12.jpg --expires-in 300
https://saessak-field-photos.s3.ap-northeast-2.amazonaws.com/minji/field-12.jpg
  ?X-Amz-Algorithm=AWS4-HMAC-SHA256
  &X-Amz-Credential=AKIAIOSFODNN7EXAMPLE%2F20261222%2Fap-northeast-2%2Fs3%2Faws4_request
  &X-Amz-Date=20261222T022201Z
  &X-Amz-Expires=300
  &X-Amz-SignedHeaders=host
  &X-Amz-Signature=4b2c32953dcf9f8b4817827d9a81…
```

어느 파일인지, 언제 만들었는지, 몇 초 동안 통하는지가 적혀 있고, 맨 끝의 서명이 이 내용을 고치지 못하게 한다. 인터넷을 막아 놓고 돌려도 링크는 만들어졌다. AWS에 묻지 않고 내 키로 서명만 하기 때문이다. 그래서 지금까지 어떤 링크를 만들었는지 알려 주는 목록이 없다. SAS 토큰도 만드는 사람의 컴퓨터에서 서명되므로, 관리자는 그런 토큰이 있는지조차 알 길이 없다고 Wiz는 지적했다. 나중에 찾아 거두기 어려우니 처음부터 좁게 만든다. 좁힐 것은 셋이다.

| 좁힐 것 | Microsoft의 링크 | 새싹농장의 사진 링크 |
|---|---|---|
| 열리는 범위 | 저장소 계정 전체 | 사진 한 장 |
| 할 수 있는 일 | 읽기, 고치기, 지우기 | 읽기 |
| 통하는 기간 | 2051년까지 | 5분 |

끊는 법도 알아 둔다. 링크에는 취소 단추가 없고, 서명에 쓴 자격 증명을 끊어야 [링크도 함께 끊긴다](https://docs.aws.amazon.com/AmazonS3/latest/userguide/using-presigned-url.html). 오래 사는 키로 서명한 링크는 7일까지 통할 수 있지만, 역할의 짧은 자격 증명으로 서명한 링크는 그 자격 증명이 끝날 때 함께 끝난다. 키를 만들지 않는 습관이 여기서도 도움이 된다.

## 6. 오늘 켤 것

이제 새싹농장의 AWS 계정에 들어가 지금 켤 수 있는 것을 켠다. 그 전에, 가만히 있어도 이미 되어 있는 것부터 가려낸다.

| 이미 되어 있는 것 | 언제부터 | 여기서 빠진 것 |
|---|---|---|
| 루트의 다중 인증 의무 | 2024년 5월부터 차례로 | 루트의 접속키 |
| 새 버킷의 공개 차단 | 2023년 4월 | 그 전에 만든 버킷 |
| 새 파일의 암호화 | 2023년 1월 | 그 전에 올린 파일 |
| 관리 작업의 90일 기록 | 계정을 만들 때부터 | 파일을 읽은 기록 |

기본값은 대개 새로 만드는 것에만 걸린다. 기본값이 바뀌었다는 소식을 들었다고 옛 버킷이 닫히지는 않으므로, 오른쪽 칸은 직접 열어 본다. 첫 줄의 루트는 AWS 계정을 만들 때 쓴 이메일로 들어가는 계정이고, 무엇이든 할 수 있다. AWS는 처음 로그인하려 한 뒤 [14일 안에](https://docs.aws.amazon.com/IAM/latest/UserGuide/enable-mfa-for-root.html) 다중 인증을 등록하게 한다. 예전에 만든 루트의 접속키가 남아 있으면 [지운다](https://docs.aws.amazon.com/IAM/latest/UserGuide/root-user-best-practices.html). 다른 사용자 가운데 다중 인증이 빠진 사람을 찾는 법은 [6장](/study/security/06-stolen-credentials)에 있다.

다음은 직접 켜야 하는 것이다.

| 직접 켜야 하는 것 | 켜면 달라지는 것 | 켜는 단위 |
|---|---|---|
| 계정 전체의 공개 차단 | 옛 버킷까지 닫힌다 | 계정 |
| GuardDuty | 훔친 자격 증명과 채굴을 찾는다 | 리전마다 |
| GuardDuty의 알림 | 찾은 것이 사람에게 온다 | 리전마다 |
| 예산 알림 | 요금이 튀면 메일이 온다 | 계정 |
| Access Analyzer의 외부 접근 분석 | 바깥에 열린 자원을 찾는다 | 리전마다 |
| IMDSv2만 받기 | 서버의 자격 증명을 지킨다 | 리전마다 |
| 활동 기록 따로 쌓기 | 90일 넘게 남는다 | 계정 |

리전마다 켜야 하는 것이 많은데, 쓰지 않는 리전도 빼지 않는다. AWS는 GuardDuty를 [쓰지 않는 리전까지 모두](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_settingup.html) 켜라고 권한다. 우리가 보지 않는 곳에 서버가 생기면 알아챌 사람이 없기 때문이다. IMDSv2는 서버가 자기 자격 증명을 아무 요청에나 내주지 않게 하는 방식인데, [15장](/study/security/15-ssrf)에서 다룬다. 활동 기록을 오래 쌓는 법은 [27장](/study/security/27-detection)에 있다. 공개 차단과 외부 접근 분석은 앞에서 보았으니, 여기서는 GuardDuty와 예산을 켠다.

### 찾은 것이 사람에게 닿게

GuardDuty는 계정의 활동 기록과 통신 기록을 AWS가 대신 살펴보고 이상한 것을 알려 주는 서비스다. 서버에만 준 자격 증명이 AWS 밖에서 쓰였거나, 서버가 채굴 서버와 통신하는 것을 찾아낸다. 처음 켜면 [30일은 무료](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-pricing.html)이고 그동안 예상 요금을 볼 수 있다. 다만 켜기만 하면 찾은 것이 콘솔에 쌓일 뿐이다. 그래서 메일로 보내는 규칙까지 만든다.

```hcl
resource "aws_guardduty_detector" "this" {
  enable = true
}

# 심각한 것, 계정의 규칙이 풀린 것, 기록이 꺼진 것만 고른다
resource "aws_cloudwatch_event_rule" "guardduty" {
  name = "guardduty-findings"
  event_pattern = jsonencode({
    source      = ["aws.guardduty"]
    detail-type = ["GuardDuty Finding"]
    detail = {
      "$or" = [
        { severity = [{ numeric = [">=", 7] }] },
        { type = [{ prefix = "Policy:" }, { prefix = "Stealth:" }] },
      ]
    }
  })
}

resource "aws_cloudwatch_event_target" "guardduty" {
  rule = aws_cloudwatch_event_rule.guardduty.name
  arn  = aws_sns_topic.security.arn
}

resource "aws_sns_topic" "security" {
  name = "farm-security"
}

resource "aws_sns_topic_subscription" "security" {
  topic_arn = aws_sns_topic.security.arn
  protocol  = "email"
  endpoint  = "security@saessak.example"
}

# 위의 규칙이 이 주제에 글을 보내도 된다는 허락
resource "aws_sns_topic_policy" "security" {
  arn    = aws_sns_topic.security.arn
  policy = data.aws_iam_policy_document.security_topic.json
}

data "aws_iam_policy_document" "security_topic" {
  statement {
    actions   = ["sns:Publish"]
    resources = [aws_sns_topic.security.arn]

    principals {
      type        = "Service"
      identifiers = ["events.amazonaws.com"]
    }
  }
}
```

고르는 조건을 둘 두었다. GuardDuty는 찾은 것마다 심각도를 1에서 10까지 매기고, 7 이상이면 [이미 뚫려 쓰이고 있다](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_findings-severity.html)고 본다. 그런데 이것만 고르면 이 장에서 본 일이 빠진다. 공개 차단을 끈 일, 루트를 쓴 일, 활동 기록을 끈 일은 모두 [낮음으로 매겨져 있다](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty_finding-types-active.html). 이런 탐지는 이름이 `Policy:`나 `Stealth:`로 시작하므로 따로 골라 넣었다. AWS가 공개한 규칙 엔진(event-ruler 2.3.0)에 지어낸 사건을 넣어 보니, 심각도 조건만으로는 놓치던 셋이 모두 이 조건에 걸렸다.

맨 아래의 허락은 빠뜨리기 쉽다. 규칙이 보내려 해도 [받는 쪽이 허락하지 않으면](https://docs.aws.amazon.com/eventbridge/latest/userguide/eb-use-resource-based.html) 메일이 오지 않는데, 그럴 때 눈에 띄는 오류도 없다. 구독을 확인하는 첫 메일의 링크를 누르지 않았을 때도 마찬가지다. 그래서 켠 날에 시험까지 한다. GuardDuty에는 [가짜 탐지를 만드는 명령](https://docs.aws.amazon.com/guardduty/latest/ug/sample_findings.html)이 있다. `--detector-id`에는 우리 것의 번호를 넣는다.

```bash
aws guardduty create-sample-findings \
  --detector-id 12abc34d567e8fa901bc2d34e56789f0 \
  --finding-types Backdoor:EC2/DenialOfService.Tcp
```

예산 알림은 보안 도구가 아니지만, 채굴처럼 돈으로 드러나는 사고를 알려 준다. AWS Budgets에서 한 달 예산을 정하고, 예상 요금이 그것을 넘을 것 같으면 메일을 받게 한다. [알림은 무료다](https://aws.amazon.com/aws-cost-management/aws-budgets/pricing/). 다만 요금 정보는 [하루에 세 번까지만](https://docs.aws.amazon.com/cost-management/latest/userguide/budgets-managing-costs.html) 갱신되므로 몇 시간은 늦는다. 첫 신호가 아니라 마지막 그물로 여긴다.

### 울렸어야 할 알림

이 장에서 다룬 일 가운데, 평소에는 거의 일어나지 않아서 울리는 순간 바로 볼 만한 것은 넷이다.

- 배포 역할이 새 역할을 만들거나 권한을 붙이려 했다.
- 누가 공개 차단을 껐다.
- 루트나 비상 역할이 쓰였다.
- 누가 활동 기록을 끄려 했다.

첫째 것은 위의 규칙에 걸리지 않는다. GuardDuty가 평소와 다른 권한 상승을 찾아내더라도 중간으로 매기기 때문이다. 비상 역할을 쓴 일도 GuardDuty는 모른다. 이런 것은 활동 기록에 직접 알림을 걸어 잡고, 울타리가 막아 낸 시도까지 함께 본다. 거절됐다는 것은 누군가 거기까지 왔다는 뜻이다. 거는 법은 27장 5절에 있다.

알림이 울렸고 역할을 빼앗긴 것이 분명하면 그 역할부터 끊는다. 두 가지를 차례로 한다. 먼저 신뢰 정책을 막아 새로 빌리지 못하게 한다. 이것만으로는 이미 빌려 간 한 시간짜리 자격 증명이 남는다. 그래서 IAM 콘솔에서 그 역할의 `Revoke active sessions`를 눌러 [그때까지 나간 것을 모두 막는다](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_roles_use_revoke-sessions.html). 4절에서 남겨 둔 비상문이 쓰이는 때다.

::: tip 오늘 할 수 있는 것
- AWS 콘솔에 루트로 들어가 접속키가 남아 있으면 지우고, 다중 인증을 passkey나 보안 키로 걸어 둔다.
- S3 콘솔의 `Block Public Access settings for this account`에서 네 칸을 모두 켠다. 일부러 열어 둔 버킷이 있는지 먼저 본다.
- `aws iam list-attached-role-policies --role-name 역할이름`으로 배포 역할에 `AdministratorAccess`가 붙어 있는지 본다.
:::

::: tip 핵심 정리
- 클라우드 회사가 건물을 지켜도, 누가 무엇을 할 수 있고 누가 닿을 수 있는지는 언제나 우리가 정한다.
- 피해의 크기는 들어온 길보다 역할의 권한이 정한다. 역할에는 하는 일 하나만큼만 준다.
- 역할을 만들고 권한을 붙일 수 있는 역할은 관리자로 본다. 그 권한은 떼어 놓고, 조직의 울타리로 한 번 더 막는다.
- 서명한 링크도 비밀값이다. 열리는 범위, 할 수 있는 일, 통하는 기간을 모두 좁힌다.
- 기본값은 대개 새로 만드는 것에만 걸린다. 켜는 데서 끝내지 않고, 알림이 사람에게 오는지까지 본다.
:::

::: details 확인 문제
1. 배포 역할의 정책에 `iam:CreateRole`과 `iam:AttachRolePolicy`가 있다. 담당자는 "관리자 권한은 붙이지 않았으니 괜찮다"고 한다. 무엇이 문제이고 어떻게 고치겠는가?
2. 바깥 업체에 밭 사진 천 장을 보내야 한다. 동료가 버킷을 잠시만 공개로 바꾸자고 한다. 어떻게 하겠는가?
3. 이번 달 예상 요금이 평소의 다섯 배라는 메일이 왔다. 쓰지 않는 리전에 큰 서버가 스무 대 떠 있고, 만든 것은 배포 역할이다. 무엇부터 하겠는가?

**답 가이드**
1. 이 둘이 있으면 관리자 권한이 붙은 역할을 새로 만들 수 있으므로, 그 역할은 이미 관리자와 같다. 배포에 정말 필요한 일을 적어 보고 둘을 뺀다. 인프라를 만드는 일이라 뺄 수 없다면 역할을 따로 떼어, 승인을 거친 변경만 그 역할로 돌게 한다. 다른 역할은 역할을 만들지 못하도록 SCP도 걸어 둔다.
2. 버킷을 열면 사진 천 장이 아니라 그 버킷의 파일 전부가, 업체가 아니라 모두에게 열린다. "잠시만"에는 끝나는 날도 없다. 사진을 한 파일로 묶어 읽기만 되는 링크를 하나 만들고, 업체가 받을 날에 맞춰 기간을 정한다. 계정의 공개 차단은 건드리지 않는다.
3. 서버를 지우기 전에 배포 역할부터 끊는다. 서버만 지우면 공격자가 다시 만든다. 새로 빌리는 길과 이미 빌려 간 자격 증명을 둘 다 막은 다음, 활동 기록에서 이 역할이 만든 것을 모두 찾는다. 다른 리전의 서버나 새로 만든 역할이 더 있을 수 있다. 서버는 조사에 쓸 사본을 뜬 뒤에 지운다([28장](/study/security/28-incident-response)).
:::

## 다음 챕터

[서버를 심부름꾼으로 쓰기](/study/security/15-ssrf)에서는 키도 토큰도 훔치지 않고, 서버에게 주소 하나를 대신 열어 보게 해서 그 서버의 역할을 빼앗는 공격을 다룬다.
