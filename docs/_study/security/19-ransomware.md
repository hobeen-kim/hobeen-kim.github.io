---
title: "랜섬웨어"
description: "같은 가을에 당한 두 회사의 백업이 어떻게 됐는지 따라간다. 관리자도 지울 수 없는 백업을 Terraform으로 만들고, 빈 계정에서 되살려 보며 무엇이 없어서 막히는지 찾는다."
date: 2026-12-22
tags: [보안, 랜섬웨어, 백업, 복구 훈련]
prev: /study/security/18-saas-oauth
next: /study/security/20-llm-app-basics
---

# 랜섬웨어

::: info 학습 목표
- 랜섬웨어가 인질로 잡는 두 가지를 나누고, 백업이 구할 수 있는 것과 없는 것을 구분할 수 있다.
- 관리자 권한을 빼앗은 공격자의 눈으로 우리 백업을 보고, 지워질 것과 남을 것을 가려낼 수 있다.
- 다른 계정에 잠긴 사본을 두는 설정을 Terraform으로 쓰고, 두 잠금 모드 가운데 하나를 까닭을 들어 고를 수 있다.
- 되살리기를 연습하며 걸린 시간과 잃은 기록을 재고, 데이터 말고 무엇이 없어서 막히는지 찾을 수 있다.
- 몸값을 내기 전에 확인할 것을 순서대로 댈 수 있다.
:::

앞 장의 공격자는 자료를 들고 나가는 데서 그쳤다. 랜섬웨어를 쓰는 공격자는 한 걸음을 더 간다. 남은 자료를 잠그고 돈을 요구한다. [2장](/study/security/02-attack-chain)에서는 잠긴 파일은 백업이 있으면 되살릴 수 있다고 했다. 그렇다면 백업만 잘 받아 두면 되는 것 아닐까?

그 말에는 조건 둘이 숨어 있다. 공격자가 백업에 손대지 못해야 하고, 그 백업으로 서비스가 정말 다시 떠야 한다. 이 장에는 백업을 함께 잃은 회사도 나오고, 멀쩡한 백업을 쥐고도 두 달 반 동안 목록 하나 열지 못한 도서관도 나온다. 두 이야기에서 조건을 하나씩 꺼내 새싹농장에 채워 넣어 보자.

## 1. 같은 가을, 두 회사

2025년 9월 29일 아침 7시쯤, 일본 맥주 회사 아사히 그룹(Asahi Group)의 시스템에 장애가 났다. 까닭을 찾다 보니 파일이 암호화돼 있었다. 회사는 11시쯤 네트워크를 끊고 데이터 센터를 떼어 놓았다. 조사해 보니 공격자는 [열흘쯤 전에](https://www.asahigroup-holdings.com/en/newsroom/detail/20260218-0201.html) 그룹 거점의 네트워크 장비로 들어와 있었다. 주문과 출하를 맡은 시스템이 멈춰서 사람들은 손으로 주문을 받아 물건을 내보냈다.

이때 회사가 한 일 하나가 눈에 띈다. 백업 시스템을 일부러 멈춘 것이다. 보고서에는 백업 데이터를 온전하게 지키려고 그랬다고 적혀 있다. 백업은 보통 정해진 시각에 저절로 돈다. 파일이 잠긴 채로 그대로 돌면 잠긴 파일이 새 사본으로 들어가고, 온전한 옛 사본은 기한이 차는 대로 지워질 수 있다(추론).

20일 뒤인 10월 19일 아침에는 사무용품을 파는 아스쿨(Askul)이 [랜섬웨어를 발견했다](https://pdf.irpocket.com/C2678/PDLX/Lwee/XqJV.pdf). 아스쿨의 물류 창고는 자동으로 움직인다. 창고를 움직이는 시스템이 잠기자 출하가 통째로 멈췄고, 열흘이 지나서야 팩스로 주문받은 37개 품목부터 다시 보내기 시작했다. 인터넷 주문은 24일 뒤인 11월 12일부터 차례로 다시 받았다.

공격자는 외주 업체에 내준 관리자 계정으로 들어왔다. 예외로 두어 다중 인증이 걸려 있지 않던 계정이다. 들어온 뒤에는 계정 정보를 더 모으고, 악성코드를 잡는 보호 프로그램을 끄고, 서버 사이를 옮겨 다녔다. 그리고 여러 서버에 랜섬웨어를 한꺼번에 퍼뜨리면서 같은 때에 백업 파일을 지웠다. 데이터 센터에 있던 백업도 일부가 암호화됐다.

백업을 허투루 해서 생긴 일은 아니다. 아스쿨은 서버를 온라인으로, 곧 네트워크에 늘 이어진 채로 백업하고 있었다. 다만 랜섬웨어를 떠올리고 만든 백업은 아니었다고 보고서에 적었다. 그럴 만하다. 백업을 만들 때 우리가 떠올리는 것은 디스크가 고장 난 날이나 누가 파일을 잘못 지운 날이다. 그런 날에는 원본 가까이에 있는 백업이 가장 빠르고 편하다. 고장은 백업을 찾아다니지 않는다. 공격자는 찾아다닌다.

![아스쿨 사고의 네 단계와 단계마다 끊을 수 있던 자리](/images/study-security/19-askul-chain-light.png)
![아스쿨 사고의 네 단계와 단계마다 끊을 수 있던 자리](/images/study-security/19-askul-chain-dark.png)

아랫줄의 넷은 아스쿨이 보고서에 적은 대책을 옮긴 것이다. 예외 없는 다중 인증은 [7장](/study/security/07-mfa-bypass-passkey)에서, 관리자 권한을 줄이는 일은 [17장](/study/security/17-lateral-movement)에서 다뤘고, 지켜보는 일은 [27장](/study/security/27-detection)에서 다룬다. 이 장이 맡을 것은 맨 끝의 하나다.

두 회사를 나란히 놓아 보자.

| 물음 | 아사히 | 아스쿨 |
|---|---|---|
| 어디로 들어왔나 | 거점의 네트워크 장비 | 외주 업체의 관리자 계정 |
| 백업은 어떻게 됐나 | 회사가 멈췄고 무사했다 | 공격자가 지우고 잠갔다 |
| 무엇으로 되살렸나 | 안전을 확인한 백업 | 처음부터 새로 지은 환경 |
| 주문은 언제 돌아왔나 | 두 달 뒤 | 24일 뒤부터 차례로 |

백업이 있었느냐고 물으면 두 회사의 답은 같다. 둘 다 있었다. 둘을 가른 것은 공격자가 그 백업에 닿을 수 있었느냐다(추론). 아스쿨에서는 닿았다. 아사히의 보고서에는 공격자가 백업을 건드렸다는 말이 없고, 안전하다고 확인한 백업으로 되살렸다고만 나온다. 공격자가 찾지 못한 것인지 손댈 수 없었던 것인지는 알 수 없지만, 아사히에는 돌아갈 자리가 남아 있었다.

그런데 표의 마지막 줄은 뜻밖이다. 백업을 지킨 아사히가 오히려 더 오래 걸렸다. 회사의 크기도 멈춘 시스템도 다르니 날짜로 견줄 수는 없다. 그래도 하나는 알 수 있다. 백업이 무사하다고 이튿날 문이 열리지는 않는다. 아사히는 안전을 확인한 시스템부터 하나씩 열었고, 공격을 막고 되살리고 다시 조이는 데 [두 달쯤](https://www.asahigroup-holdings.com/en/newsroom/detail/20251127-0104.html) 걸렸다.

그래서 물음이 둘이 된다. 공격자가 닿지 못하는 백업은 어떻게 만드나? 그 백업으로 정말 일어설 수 있는지는 어떻게 아나? 앞의 것은 4절에서, 뒤의 것은 5절에서 답한다. 그 전에 공격자가 왜 백업을 그토록 찾아다니는지부터 보자.

## 2. 인질이 둘이다

아사히에서도 아스쿨에서도 공격자는 파일을 잠그기만 한 것이 아니라 자료도 빼냈다. 2장의 골프존에서도 그랬다. 인질을 둘 잡은 셈이다. 잠근 파일을 두고는 풀어 줄 테니 돈을 내라고 하고, 빼낸 자료를 두고는 퍼뜨리지 않을 테니 돈을 내라고 한다. 이것을 **이중 협박**(double extortion)이라고 부른다. 백업이 구할 수 있는 것은 앞의 인질뿐이다.

뒤의 인질만 잡는 공격자도 있다. 2023년 5월, 회사끼리 파일을 주고받는 제품 MOVEit의 취약점으로 자료를 도둑맞은 조직은 [2,773곳](https://www.emsisoft.com/en/blog/44123/unpacking-the-moveit-breach-statistics-and-analysis/)이다. 보안 회사가 공개된 신고와 공격자의 게시물을 모아 센 수다. 공격자는 파일을 잠그지 않고 피해 조직을 하나씩 협박했다. 서비스가 멈추지 않았으니 백업이 완벽했어도 쓸 자리가 없다. 이 인질은 처음부터 잡히지 않게 하는 수밖에 없다. 필요 없어진 자료를 지우고, 서버에서 밖으로 나가는 길을 좁히는 일이다.

앞의 인질, 곧 잠긴 파일은 사정이 다르다. 백업이 있으면 돈을 낼 까닭이 없어진다. 공격자도 그것을 안다. 그래서 파일만 잠그지 않고 백업까지 없애려 든다. 보안 회사 Mandiant는 2025년에 조사한 사고를 묶은 [보고서](https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf)에서, 랜섬웨어 조직이 이제 되살리는 능력을 부순다고 적었다. 백업이 어디에 있는지 찾아 지우고, 계정을 관리하는 시스템과 가상 서버를 다스리는 시스템까지 노린다는 것이다.

17장에서 사무실 망을 거쳐 클라우드의 관리자가 된 공격자가 그다음에 한 일이 이것이다. 자료를 빼낸 다음 [스냅샷과 복구 지점, 저장소, 백업 보관함을](https://siliconangle.com/2025/08/27/microsoft-report-warns-storm-0501-turning-cloud-features-ransomware-weapons/) 한꺼번에 지웠다. 스냅샷은 어느 한 순간의 디스크나 데이터베이스를 통째로 떠 둔 사본이다. 지우지 못하게 잠가 둔 것을 만나면 그 잠금부터 지우려 했고, Microsoft의 분석으로는 여럿이 실제로 지워졌다. 잠금이 끝까지 버틴 것은 새 열쇠로 다시 암호화하고 그 열쇠를 지웠다. 그 잠금은 지우는 것만 막았지, 새 열쇠로 다시 암호화하는 것까지 막지는 않았다.

지워진 잠금들은 왜 버티지 못했을까? 누가 실수로 지우는 일을 막으려고 관리자가 걸어 둔 것이었기 때문이다. 관리자가 건 잠금은 관리자가 풀 수 있고, 그때 공격자는 이미 관리자였다. 그러니 백업을 볼 때는 잠갔는지와 함께 누가 풀 수 있는지를 물어야 한다. 이 물음은 4절에서 다시 나온다.

## 3. 백업이 있어도 못 살린 까닭

### 함께 잠긴 백업

KISA의 [보고서](https://www.boho.or.kr/kr/bbs/view.do?bbsId=B0000127&menuNo=205021&nttId=72145)를 보면, 2026년 상반기에 랜섬웨어를 신고한 기업 가운데 84.1%가 백업을 갖고 있었다. 2년 전의 69.6%보다 늘었다. 그런데 백업까지 감염된 비율이 38.5%였다. 백업을 받는 곳은 많아졌지만 그 백업까지 함께 당하는 일도 흔하다.

왜 함께 잠길까? 새싹농장의 처음 모습을 보면 알 수 있다. 개발자들은 운영 데이터베이스의 백업이 세 벌 있다고 믿었다. 실시간으로 따라오는 예비 데이터베이스가 있고, RDS가 날마다 떠 주는 자동 백업이 있고, 큰 작업을 앞두고 손으로 떠 둔 스냅샷이 있다. 이 세 벌을 공격자의 눈으로 다시 세어 보자.

예비 데이터베이스는 백업이 아니다. 원본이 꺼지면 바로 이어받으려고 원본을 그대로 따라 하는 것이라, 원본의 기록이 지워지면 예비의 기록도 곧바로 지워진다. 2024년 2월 미국의 의료비 청구를 처리하는 회사 Change Healthcare가 이것을 겪었다. 서버와 데이터 센터를 겹쳐 두었는데도 공격은 [주 환경과 예비 환경을 함께 덮쳤다](https://www.govinfo.gov/content/pkg/CHRG-118shrg63595/html/CHRG-118shrg63595.htm). 겹쳐 둔 것은 어느 한 곳이 꺼진 날을 위한 것이었다고 회사는 답했다. 서비스를 되살린 것은 사고 전 날짜의 백업이었다.

자동 백업과 스냅샷은 진짜 사본이다. 하지만 원본과 같은 AWS 계정에 있다. 그 계정의 관리자 권한을 쥔 사람은 원본을 지우는 그 손으로 사본도 지울 수 있다. 자동 백업은 더 허술하다. 데이터베이스를 지울 때 남기겠다고 따로 고르지 않으면 [함께 지워지고 되살릴 수 없다](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DeleteInstance.html).

S3에 둔 밭 사진에는 사본조차 없었다. S3는 디스크가 고장 나도 파일을 잃지 않게 해 주므로 맡겨 두면 그만이라고 여겼다. 그러나 권한이 있는 사람이 지우라고 하면 S3는 지운다.

세 벌이라고 믿었지만 공격자에게는 한 벌이다. 모두 관리자 권한 하나로 지워지기 때문이다.

### 되살릴 곳이 없던 백업

백업이 무사해도 끝은 아니다. 2023년 10월 28일 새벽, 영국 국립도서관에서 자료 440GB가 [빠져나갔다](https://www.bl.uk/home/british-library-cyber-incident-review-8-march-2024.pdf). 공격자는 이어서 파일을 암호화하고, 되살리지 못하게 서버까지 망가뜨렸다. 그래도 도서관에는 디지털로 모아 온 소장 자료의 안전한 사본이 모두 있었다.

그런데 온라인 목록 검색이 돌아온 것은 이듬해 1월 15일이다. 두 달 반이 걸렸다. 사본이 있는데 왜 그랬을까? 도서관은 안전한 사본은 있지만 그것을 되살려 놓을 기반 시설이 없어 막혀 있다고 보고서에 적었다. 이삿짐은 무사한데 들어갈 집이 무너진 셈이다. 쓸 수 있는 백업이 어디에 남아 있는지 확인한 것도 12월에 들어서였다.

서버를 새로 마련한다고 다 풀리지도 않았다. 중요한 프로그램 몇은 만든 회사가 더는 지원하지 않거나, 새로 지은 안전한 환경에서 돌지 않아 예전 모습으로 되살릴 수 없었다. 오래된 시스템은 지키기 어려운 데서 그치지 않고 되살리기가 몹시 어렵다는 것이 도서관이 남긴 교훈 가운데 하나다.

앞에서 본 KISA의 보고서는 할 일도 꼽았다. 운영망에서 떼어 놓은 백업이나 바꿀 수 없는 백업을 만들고, 정기적으로 복구 훈련을 하라는 것이다. 앞의 것은 백업이 함께 잠기는 일을 막고, 뒤의 것은 되살릴 곳이 없다는 사실을 미리 알려 준다. 새싹농장도 이 순서로 한다.

## 4. 지울 수 없는 백업

### 한 벌은 벽 너머에 둔다

백업에는 오래된 규칙이 있다. [3-2-1 규칙](https://www.cisa.gov/sites/default/files/publications/data_backup_options.pdf)이다. 자료를 세 벌 두고(원본 하나와 사본 둘), 두 종류의 장치에 나눠 담고, 한 벌은 다른 장소에 둔다. 디스크가 고장 나도, 한 종류의 장치가 한꺼번에 말썽을 부려도, 건물에 불이 나도 한 벌은 남게 하려는 것이다.

고장과 화재는 이 규칙으로 버틴다. 여기에 빠진 것은 세 벌을 모두 지울 권한이 공격자의 손에 들어가는 날이다. 그래서 조건을 하나 더한다. 한 벌은 운영 관리자가 지울 수 없는 곳에 둔다. 영국 국립도서관도 백업을 다시 지으면서 바꿀 수 없는 사본과 망에서 떼어 낸 사본을 넣기로 했다.

AWS에서는 계정이 그 벽이 된다. 계정이 다르면, 따로 허락하지 않는 한 한쪽의 관리자가 다른 쪽의 것을 건드릴 수 없다. [14장](/study/security/14-cloud-misconfiguration)에서 새싹농장은 운영 계정과 개발 계정을 나눴다. 이번에는 사본만 넣어 둘 계정을 하나 더 만든다. 백업 계정이라고 부르겠다.

![백업이 모두 운영 계정에 있어 함께 지워지는 처음과, 한 벌이 백업 계정에 잠겨 있어 남는 나중의 모습](/images/study-security/19-locked-copy-light.png)
![백업이 모두 운영 계정에 있어 함께 지워지는 처음과, 한 벌이 백업 계정에 잠겨 있어 남는 나중의 모습](/images/study-security/19-locked-copy-dark.png)

위가 3절의 모습이다. 관리자 계정 하나가 넘어가면 원본과 사본이 함께 사라진다. 아래에서도 공격자는 운영 계정을 휘젓지만 벽 너머의 한 벌에는 닿지 못한다. 운영 계정이 백업 계정에 할 수 있는 일은 사본을 넣는 것뿐이고, 그 밖의 요청은 [받아 주지 않는다](https://docs.aws.amazon.com/aws-backup/latest/devguide/create-cross-account-backup.html). 백업 계정에 들어갈 수 있는 사람은 둘로 정하고, 평소에는 아무도 들어가지 않는다.

### 누가 풀 수 있는 잠금인가

벽을 세웠는데 왜 잠금까지 걸까? 벽 너머로 들어갈 수 있는 사람이 둘 있기 때문이다. 그 가운데 한 사람의 로그인이 새면 공격자도 백업 계정의 관리자가 되어 사본을 지울 수 있다. 그날을 위해 사본을 담은 상자에도 자물쇠를 단다.

새싹농장은 AWS Backup을 쓴다. 데이터베이스와 파일 저장소의 사본을 정한 때에 함께 떠 주는 서비스다. 사본을 담는 상자를 보관함(vault)이라고 하고, 보관함을 잠그면 그 안의 사본은 보관 기간이 끝날 때까지 지울 수 없다. 공격자가 파일을 잠그는 것은 읽지 못하게 하는 일이고, 우리가 보관함을 잠그는 것은 지우지 못하게 하는 일이다.

잠그는 [모드](https://docs.aws.amazon.com/aws-backup/latest/devguide/vault-lock.html)는 둘이다. **거버넌스 모드**(governance mode)는 열쇠가 있는 자물쇠다. 권한을 받은 관리자가 풀 수 있다. **컴플라이언스 모드**(compliance mode)는 때가 되어야 열리는 시한 금고다. 걸고 나서 정해 둔 유예 기간이 지나면 우리도, 루트도, AWS도 풀지 못한다.

| 상황 | 거버넌스 모드 | 컴플라이언스 모드 |
|---|---|---|
| 누가 풀 수 있나 | 권한을 받은 관리자 | 아무도 못 푼다 |
| 백업 계정까지 빼앗기면 | 풀고 지울 수 있다 | 사본이 남는다 |
| 보관 기간을 잘못 적으면 | 고치면 된다 | 기한까지 못 지운다 |

둘째 줄만 보면 컴플라이언스 모드가 낫고, 셋째 줄만 보면 거버넌스 모드가 낫다. 새싹농장은 거버넌스 모드로 시작하고, 둘째 줄의 빈틈은 14장에서 본 울타리(SCP)로 메웠다. 운영 계정에 친 `farm-guardrail`을 고친 것이 아니라, 같은 모양의 울타리를 하나 더 만들어 백업 계정에 쳤다. 그 안에서는 누구도 잠금을 고치거나 풀지 못하고, 사본과 암호화 열쇠를 지우지 못한다. 조직에서 나가지도 못한다. 나간 계정에서는 [울타리가 사라지기](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_accounts_remove.html) 때문이다.

이러면 백업 계정의 관리자가 되어도 잠금을 풀지 못한다. 우리가 정말 풀어야 할 때는 조직을 대표하는 관리 계정에서 울타리를 걷으면 되니 실수도 되돌릴 수 있다.

그 말은 관리 계정까지 빼앗기면 공격자도 울타리를 걷을 수 있다는 뜻이다. 관리 계정은 [묶인 계정에 관리자로 들어갈 수도 있다](https://docs.aws.amazon.com/organizations/latest/userguide/orgs_manage_accounts_access.html). 그날도 버티려면 아무도 못 푸는 컴플라이언스 모드로 바꾼다. 보관 기간이 맞는지, 그 사본으로 정말 되살아나는지 확인한 다음의 일이다. 이 모드로도 막지 못하는 것이 하나 있는데, 계정을 통째로 닫는 일이다. 닫힌 계정의 사본은 90일 동안 남아 있다가 지워지므로, 그 안에 계정을 다시 열어야 한다.

### Terraform으로 건다

먼저 백업 계정에 보관함을 만들고 잠근다.

```hcl
# 사본을 암호화하는 열쇠도 백업 계정에 둔다
resource "aws_kms_key" "backup" {
  description             = "farm backup"
  deletion_window_in_days = 30 # 누가 지우려 해도 30일 동안은 되돌릴 수 있다
}

resource "aws_backup_vault" "locked" {
  name        = "farm-locked"
  kms_key_arn = aws_kms_key.backup.arn
}

# 들어온 사본은 보관 기간이 끝날 때까지 지울 수 없다 (거버넌스 모드)
resource "aws_backup_vault_lock_configuration" "locked" {
  backup_vault_name  = aws_backup_vault.locked.name
  min_retention_days = 7  # 이보다 짧게 둘 사본은 받지 않는다
  max_retention_days = 35 # 이보다 오래 둘 사본도 받지 않는다
}

# 운영 계정이 여기에 할 수 있는 일은 사본을 넣는 것뿐이다
data "aws_iam_policy_document" "copy_in" {
  statement {
    actions   = ["backup:CopyIntoBackupVault"]
    resources = ["*"]

    principals {
      type        = "AWS"
      identifiers = ["arn:aws:iam::111122223333:root"]
    }
  }
}

resource "aws_backup_vault_policy" "locked" {
  backup_vault_name = aws_backup_vault.locked.name
  policy            = data.aws_iam_policy_document.copy_in.json
}
```

보관 기간을 35일까지 잡은 데에는 까닭이 있다. 파일이 잠긴 날은 공격자가 들어온 날이 아니다. 아사히에서는 열흘쯤 앞서 들어와 있었다. 사본을 이레 치만 두면 남은 것이 모두 공격자가 들어온 뒤의 것이 된다. 들어오기 전으로 돌아가려면 그보다 오래된 사본이 있어야 한다. 공격자가 35일보다 오래 숨어 있었다면 그런 사본은 없다. 그래도 사본에 든 것은 데이터뿐이고 서버와 앱은 코드로 새로 지으므로, 서버에 심어 둔 백도어까지 되살아나지는 않는다(추론).

암호화 열쇠를 백업 계정에 따로 만든 데에도 까닭이 있다. 사본이 무사해도 열쇠가 없으면 읽을 수 없다. 2절의 공격자가 마지막에 지운 것이 바로 열쇠였다. 벽 너머의 사본을 운영 계정의 열쇠로 암호화해 두면, 운영 계정을 잃는 날 그 사본도 함께 잃는다.

잠금이 걸린 것을 확인한 다음 관리 계정에서 울타리를 친다. 먼저 치면 우리도 잠금을 걸지 못한다.

::: details 백업 계정에 치는 울타리
14장의 것과 모양이 같다. 막을 요청과 붙일 계정이 다르다.

```hcl
# 백업 계정에서는 누구도 잠금을 풀거나 사본을 지우지 못한다
data "aws_iam_policy_document" "backup_guardrail" {
  statement {
    effect = "Deny"
    actions = [
      "backup:PutBackupVaultLockConfiguration",
      "backup:DeleteBackupVaultLockConfiguration",
      "backup:DeleteRecoveryPoint",
      "kms:ScheduleKeyDeletion",
      "organizations:LeaveOrganization",
    ]
    resources = ["*"]
  }
}

resource "aws_organizations_policy" "backup_guardrail" {
  name    = "farm-backup-guardrail"
  type    = "SERVICE_CONTROL_POLICY"
  content = data.aws_iam_policy_document.backup_guardrail.json
}

resource "aws_organizations_policy_attachment" "backup" {
  policy_id = aws_organizations_policy.backup_guardrail.id
  target_id = "123456789012" # 백업 계정
}
```
:::

운영 계정에서는 데이터베이스와 밭 사진을 한 계획에 묶어 새벽마다 뜨고, 뜬 사본을 백업 계정에 하나 더 넣는다.

```hcl
# 덮어쓰거나 지운 사진의 옛 판을 남긴다. AWS Backup이 S3를 뜨려면 켜져 있어야 한다
resource "aws_s3_bucket_versioning" "photos" {
  bucket = aws_s3_bucket.photos.id

  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_backup_plan" "farm" {
  name = "farm"

  rule {
    rule_name                    = "nightly"
    schedule                     = "cron(0 3 * * ? *)" # 새벽 3시
    schedule_expression_timezone = "Asia/Seoul"
    target_vault_name            = aws_backup_vault.near.name # 가까운 사본

    lifecycle {
      delete_after = 7
    }

    # 잠긴 사본: 백업 계정(123456789012)에 하나 더 넣는다
    copy_action {
      destination_vault_arn = "arn:aws:backup:ap-northeast-2:123456789012:backup-vault:farm-locked"

      lifecycle {
        delete_after = 35
      }
    }
  }
}

resource "aws_backup_selection" "farm" {
  name         = "db-and-photos"
  plan_id      = aws_backup_plan.farm.id
  iam_role_arn = aws_iam_role.backup.arn
  resources    = [aws_db_instance.farm.arn, aws_s3_bucket.photos.arn]
}
```

두 사본은 쓰임이 다르다. 가까운 사본은 누가 실수로 지운 날 바로 꺼내 쓰고, 잠긴 사본은 운영 계정을 통째로 잃은 날 쓴다. RDS의 자동 백업도 그대로 둔다. [5분쯤 전까지](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_PIT.html) 되돌릴 수 있어 평소의 실수에는 이쪽이 가장 낫다.

이제 운영 계정을 빼앗은 공격자가 할 수 있는 일은 앞으로 들어갈 사본을 멈추거나 망가뜨리는 것까지다. 이미 들어간 사본은 지우지도, 2절에서처럼 새 열쇠로 다시 암호화하지도 못한다.

이 장의 Terraform은 모두 AWS 공급자 6.75.0에서 `terraform validate`로 이름과 문법을 확인했다. 가까운 사본을 담는 보관함과 AWS Backup이 쓸 역할은 여기서 줄였다.

::: warning 되돌릴 수 없는 모드를 실수로 걸지 않는다
앞의 잠금에 `changeable_for_days = 3` 한 줄을 더하면 컴플라이언스 모드가 된다. 사흘이 지나면 아무도 풀 수 없고 `terraform destroy`도 듣지 않는다. 보관 기간에 0을 하나 더 적었다면 그 기간 내내 지우지 못한 채 요금을 낸다. 도구가 말려 주지도 않는다. 이 한 줄을 넣고 `terraform validate`를 돌려 보니 `Success!`라고만 나왔다. 앞의 울타리를 쳐 두었다면 이 변경은 거기서 거절당한다.

- 운영에 쓰는 보관함에서 처음 해 보지 않는다. 빈 보관함을 새로 만들어 하루짜리 사본으로 시험한다.
- `max_retention_days`를 먼저 적는다. 이보다 오래 두려는 사본은 들어오지 못하고 실패하므로 운영 쪽의 오타가 여기서 걸린다.
- 유예 기간은 사흘보다 넉넉히 잡고, 끝나기 전날 둘이서 설정을 다시 읽는다. 그날까지는 풀 수 있다.
- S3의 파일을 하나씩 잠그는 Object Lock에도 [같은 두 모드](https://docs.aws.amazon.com/AmazonS3/latest/userguide/object-lock.html)가 있다. 기간의 단위가 `days`인지 `years`인지 본다.
:::

::: details 처음 걸 때 막히기 쉬운 두 자리
하나는 조직의 스위치다. 다른 계정으로 복사하려면 두 계정이 같은 조직에 있어야 하고, 관리 계정에서 AWS Backup의 계정 사이 복사를 [켜 두어야 한다](https://docs.aws.amazon.com/aws-backup/latest/devguide/create-cross-account-backup.html).

다른 하나는 데이터베이스의 열쇠다. RDS를 암호화하면서 열쇠를 고르지 않으면 AWS가 관리하는 기본 열쇠가 쓰이는데, 이 열쇠로 암호화한 데이터베이스의 사본은 [다른 계정으로 복사되지 않는다](https://docs.aws.amazon.com/aws-backup/latest/devguide/encryption.html). 암호화 열쇠를 맡아 주는 KMS에서 우리 열쇠를 만들어 쓰고, 그 열쇠를 백업 계정도 쓸 수 있게 해 주어야 한다. 이미 돌고 있는 데이터베이스의 열쇠는 [그 자리에서 바꿀 수 없다](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/Overview.Encryption.html). 새 열쇠로 데이터베이스를 하나 더 만들어 옮겨 가야 하니 날을 잡아서 한다.
:::

### 지우려는 손을 알아챈다

파일을 잠그는 것은 공격의 마지막 장면이다. 그 앞에는 며칠이 있다. Change Healthcare에서 공격자가 들어온 것은 파일이 잠기기 [아흐레 전](https://www.govinfo.gov/content/pkg/CHRG-118shrg63595/html/CHRG-118shrg63595.htm)이었다. 공격자는 그사이에 안을 살피며 계정 정보를 모으고 백업을 찾는다. 이때 알아채면 아직 늦지 않았다. 그런데 Mandiant가 2025년에 조사한 랜섬웨어 사고의 [44%는](https://services.google.com/fh/files/misc/m-trends-2026-executive-edition-en.pdf) 공격자가 알려 주어서 드러났다. 요구서를 받고서야 안 것이다.

새싹농장은 백업에 알림을 둘 걸었다. 하나는 잠금을 풀거나 사본을 지우려는 요청이다. 울타리에 막혀 거절된 요청도 기록에는 남고, 평소에 아무도 하지 않는 일이라 울리면 거의 진짜다(추론). 다른 하나는 사본의 나이다. 백업이 실패했다는 알림은 공격자가 백업 계획을 꺼 버리면 함께 조용해진다. 그래서 받는 쪽인 백업 계정에서 가장 새 사본이 언제 것인지 날마다 보고, 하루가 넘었으면 알린다.

```bash
aws backup list-recovery-points-by-backup-vault --backup-vault-name farm-locked \
  --query 'max_by(RecoveryPoints, &CreationDate).CreationDate'
```

잠금이나 사본을 건드리는 요청은 [27장](/study/security/27-detection)의 밤에도 울릴 아홉 가지에 들어가고, 사본의 나이는 아침에 본다. 요청을 잡는 규칙은 그 장 5절에 있다.

## 5. 되살려 보기

백업이 어제도 성공했다는 초록 표시는 사본이 저장됐다는 뜻이다. 그 사본으로 서비스가 다시 뜬다는 뜻은 아니다. 영국 국립도서관이 사고 뒤에 알게 된 것을 사고 전에 알 방법이 있다. 되살려 보면 된다.

### 새싹농장의 첫 훈련

토요일 오전 10시, 소라와 개발자 둘이 모였다. 규칙은 하나다. 운영 계정은 통째로 없어진 셈 친다. 쓸 수 있는 것은 GitHub의 코드와 백업 계정의 사본, 전날 새로 만든 빈 AWS 계정뿐이다. 농장주 민지로 로그인해 밭 목록이 보이면 훈련을 끝낸다. 지어낸 이야기지만 하나하나는 어느 팀에나 있을 법한 일이다.

시작은 순조로웠다. 다른 계정에 있는 사본으로 바로 되살릴 수는 없어서, 백업 계정의 사본을 빈 계정으로 [먼저 복사하고](https://docs.aws.amazon.com/aws-backup/latest/devguide/create-cross-account-backup.html) 거기서 데이터베이스를 띄웠다.

그런데 앱을 올릴 서버가 뜨지 않았다. AWS 계정마다 한꺼번에 띄울 수 있는 서버의 한도가 있고, 흔히 쓰는 종류의 서버는 기본 한도가 모두 합쳐 [vCPU 5개](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/ec2-on-demand-instances.html)다. 새싹농장의 서버는 한 대가 vCPU를 4개씩 쓰므로 세 대 가운데 한 대만 떴다. 운영 계정의 한도는 쓰는 만큼 저절로 늘어나 있어서 그런 것이 있는 줄도 몰랐다. 늘려 달라고 신청하고 한 시간을 기다렸다. 클라우드에서는 서버가 얼마든지 나온다고 여겼지만, 그날만큼은 되살릴 곳이 없던 도서관과 같은 처지였다.

서버가 뜨자 이번에는 앱이 켜지지 않았다. 데이터베이스 비밀번호도, 문자를 보내 주는 서비스의 API 키도 비밀값 보관소에 있는데, 그 보관소가 운영 계정에 있었다. 컨테이너 이미지를 둔 저장소도 마찬가지라 GitHub의 코드로 처음부터 다시 만들었다. 겨우 앱을 켜고 나니 휴대폰 앱이 새 서버를 찾지 못했다. `api.saessak.example`이라는 이름이 어느 서버를 가리킬지 정하는 도메인 설정도 운영 계정에 있었다.

오후 3시 40분, 민지의 밭 목록이 보였다. 막힌 자리는 넷이었지만 까닭은 하나다. 백업해 둔 것은 데이터뿐이고, 그 데이터를 서비스로 만들어 주는 나머지는 모두 잃은 쪽에 있었다.

### 두 숫자를 잰다

훈련을 마치면 숫자 둘을 적는다. 먼저 걸린 시간이다. 10시부터 3시 40분까지 5시간 40분이 걸렸다. 그다음은 얼마나 옛날로 돌아갔느냐인데, 이것은 되살린 데이터베이스에 물어본다.

```sql
SELECT count(*) AS logs, max(created_at) AS last_log FROM work_logs;
```

사본은 새벽 3시에 뜬다. 사고가 그날 오후 5시에 났다면 어떻게 될까? 시험용 데이터베이스(H2 2.5.252)에 지어낸 기록으로 그 하루를 만들고, 새벽의 사본으로 되살려 보았다.

```text
사고 직전  logs=2015  last_log=2026-12-21 16:58
되살린 뒤  logs=1942  last_log=2026-12-21 02:57
```

그날 적은 73건이 사라졌다. 작업자 준호가 낮에 일하고 적은 시간도 그 안에 있다. 훈련에서 잰 시간까지 얹으면 이런 그림이 된다.

![새벽 3시의 사본과 오후 5시의 사고 사이가 잃는 기록, 사고부터 밤 10시 40분까지가 멈춘 시간인 시간표](/images/study-security/19-restore-clock-light.png)
![새벽 3시의 사본과 오후 5시의 사고 사이가 잃는 기록, 사고부터 밤 10시 40분까지가 멈춘 시간인 시간표](/images/study-security/19-restore-clock-dark.png)

왼쪽 칸은 잃는 기록이고 오른쪽 칸은 멈춘 시간이다. 어디까지 참을 수 있는지는 저마다 한도를 정해 둔다. 잃어도 되는 기록의 한도를 **RPO**(Recovery Point Objective, 복구 시점 목표), 멈춰도 되는 시간의 한도를 **RTO**(Recovery Time Objective, 복구 시간 목표)라고 [부른다](https://docs.aws.amazon.com/wellarchitected/latest/reliability-pillar/disaster-recovery-dr-objectives.html).

새싹농장의 한도는 이미 적어 둔 것이 있다. [1장](/study/security/01-what-security-protects)의 표에서 작업 기록을 쓸 수 없으면 하루는 종이로 버틴다고 했으니, 5시간 40분은 견딜 만하다. 기록을 잃는 쪽은 그렇지 않다. 열네 시간 치가 비면 품삯을 셈할 수 없다. 그래서 새싹농장은 사본을 여섯 시간마다 뜨기로 했다. 잃더라도 여섯 시간 치에서 멈춘다.

실제 사고라면 5시간 40분보다 오래 걸린다. 공격자를 내보내고 어느 사본이 깨끗한지 가리는 시간이 앞에 붙는다. 아사히의 두 달에는 그 시간이 들어 있다.

### 막힌 자리를 메운다

훈련에서 막힌 자리가 곧 다음에 할 일이 된다.

| 막힌 자리 | 미리 해 둘 일 |
|---|---|
| 서버의 한도 | 훈련에 쓴 계정을 남겨 두고 한도를 올려 둔다 |
| 비밀값 | 이름, 새로 받는 곳, 받을 수 있는 사람을 적어 둔다 |
| 컨테이너 이미지 | 새로 올릴 때마다 훈련 계정에도 복제한다 |
| 도메인 설정 | 운영 계정이 아닌 곳에서 관리한다 |

비밀값은 값이 아니라 목록을 남긴다. 계정을 빼앗긴 뒤라면 [8장](/study/security/08-secrets-and-leftover-access)에서 본 것처럼 모두 끊고 새로 만들어야 하므로 옛 값은 쓸모가 없다. 목록은 [종이로도 한 부](https://www.cisa.gov/stopransomware/ransomware-guide) 뽑아 둔다. 그날은 사내 위키도 열리지 않을 수 있다.

훈련을 이어 가려면 기계와 사람이 나눠 맡는 편이 낫다. AWS Backup에는 정한 때에 사본을 골라 되살려 보고, 걸린 시간을 적고, 지워 주는 [기능](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing.html)이 있다. 새싹농장은 토요일 새벽마다 이것으로 데이터베이스를 띄워 보게 했다. 사람은 석 달에 한 번 빈 계정에서 서비스까지 띄운다.

::: details Terraform으로 매주 되살려 보기
백업 계정에 더한다. 되살릴 때 쓸 역할은 줄였다.

```hcl
# 토요일 새벽마다 가장 새 사본으로 DB를 띄워 보고, 한 시간 뒤에 지운다
resource "aws_backup_restore_testing_plan" "weekly" {
  name                         = "weekly"
  schedule_expression          = "cron(0 4 ? * SAT *)"
  schedule_expression_timezone = "Asia/Seoul"

  recovery_point_selection {
    algorithm             = "LATEST_WITHIN_WINDOW"
    include_vaults        = [aws_backup_vault.locked.arn]
    recovery_point_types  = ["SNAPSHOT"]
    selection_window_days = 7
  }
}

resource "aws_backup_restore_testing_selection" "db" {
  name                      = "farm_db"
  restore_testing_plan_name = aws_backup_restore_testing_plan.weekly.name
  protected_resource_type   = "RDS"
  protected_resource_arns   = ["*"]
  iam_role_arn              = aws_iam_role.restore_test.arn
  validation_window_hours   = 1
}
```

데이터베이스는 백업 계정의 기본 VPC에 뜬다. 기본 VPC를 지운 계정이라면 `restore_metadata_overrides`에 [놓을 자리를 적어야 한다](https://docs.aws.amazon.com/aws-backup/latest/devguide/restore-testing-inferred-metadata.html).
:::

1장의 예스24는 두 번째 공격 때 훨씬 빨리 돌아왔다. 백업이 있었던 덕이지만 한 번 겪어 본 몫도 있었을 것이다(추론). 훈련은 그 첫 번째를 사고 없이 겪어 보는 일이다.

## 6. 돈을 낼까

준비를 해 두어도 돈을 요구하는 글을 마주하는 날은 올 수 있다. 낼지 말지는 이 글이 정해 줄 수 없다. 대신 그 자리에 먼저 섰던 곳들에서 무슨 일이 있었는지는 볼 수 있다. 드문 일도 아니다. Sophos가 2026년 초에 [설문한](https://assets.sophos.com/X24WTUEQ/at/jbww7pmb8n3gp99wr6hfq4/sophos-state-ransomware-report-2026.pdf) 조직 가운데 자료가 암호화된 곳의 48%가 돈을 냈다고 답했다.

### 며칠을 몰라서 낸 돈

[6장](/study/security/06-stolen-credentials)의 콜로니얼 파이프라인은 440만 달러를 냈다. 대표가 의회에서 말한 까닭은 이렇다. 백업으로 되살릴 수 있는지를 [며칠 동안 알 수 없었고](https://www.govinfo.gov/content/pkg/CHRG-117hhrg45085/html/CHRG-117hhrg45085.htm), 그래서 쓸 수 있는 방법은 모두 쥐어야 했다. 받은 도구는 결함이 있어도 돌아갔다. 그러나 회사를 되살린 것은 백업이었고, 도구는 없어도 되는 것이었다. 백업은 처음부터 멀쩡했다. 없었던 것은 멀쩡하다는 확신이다. 되살려 보지 않은 백업은 결정해야 하는 순간에 없는 것과 다름없다.

### 낸 곳과 내지 않은 곳

콜로니얼이 산 것은 파일을 푸는 도구였다. 빼낸 자료를 퍼뜨리지 말아 달라고 돈을 낸 곳들은 그 뒤가 달랐다.

| 사고 | 한 일 | 그 뒤 |
|---|---|---|
| Change Healthcare | 2,200만 달러를 냈다 | 일부가 다크웹에 올랐다 |
| PowerSchool | 돈을 냈다 | 같은 자료로 다시 협박받았다 |
| 영국 국립도서관 | 내지 않았다 | 경매를 거쳐 공개됐다 |
| 아스쿨 | 연락하지 않았다 | 세 차례 공개됐다 |

Change Healthcare는 돈을 냈지만, 훔친 파일로 보이는 화면 [22장이](https://www.govinfo.gov/content/pkg/CHRG-118shrg63595/html/CHRG-118shrg63595.htm) 일주일쯤 다크웹에 올라 있었다. [약 1억 9천만 명](https://www.hhs.gov/hipaa/for-professionals/special-topics/change-healthcare-cybersecurity-incident-frequently-asked-questions/index.html)에게 알리는 일도 피하지 못했다. 학교의 학생 정보를 관리하는 PowerSchool은 자료를 지웠다는 약속과 증거까지 받았다. 다섯 달 뒤 교육청 여러 곳이 [그 자료로 다시 협박받았다](https://www.cbe.ab.ca/about-us/policies-and-regulations/freedom-of-information-and-protection-of-privacy-foip/Documents/20250507-PowerSchool-Data-Breach-Letter.pdf). 내지 않은 두 곳의 자료도 공개됐다.

돈이 할 수 있는 일과 할 수 없는 일이 여기서 갈린다. 푸는 도구는 받아서 돌려 보면 되는지 안 되는지 안다. 지웠다는 약속은 확인할 길이 없다.

### 내기 전에 확인할 것

그러니 낼지 말지를 말하기 전에 답할 물음이 넷 있다.

1. 백업으로 되살릴 수 있는가, 며칠이 걸리는가? 훈련 기록이 있으면 그 자리에서 답한다. 없으면 이것부터 알아본다.
2. 돈으로 사려는 것이 푸는 도구인가, 퍼뜨리지 않겠다는 약속인가? 뒤의 것은 지켜졌는지 확인할 방법이 없다.
3. 돈 없이 푸는 길은 없는가? 2025년 7월 SGI서울보증의 잠긴 자료는 금융보안원이 [푸는 데 성공했다](https://www.fsc.go.kr/no010101/85029). 금융보안원 스스로 매우 드문 경우라고 했으니 기대할 일은 아니지만, 물어볼 까닭은 된다.
4. 낸 뒤에도 남는 일은 무엇인가? 들어온 길을 막고, 환경을 새로 짓고, 자료가 나간 사람들에게 알리는 일은 그대로 남는다.

신고도 남는다. 돈을 냈든 내지 않았든, 자료가 나가지 않고 잠기기만 했든 알려야 하는 기한이 있다. 그날 처음 한 시간에 할 일은 [28장](/study/security/28-incident-response)에서, 누구에게 언제까지 알려야 하는지는 [31장](/study/security/31-law-and-standards)에서 다룬다.

네 물음 가운데 첫째는 사고가 나기 전에 답을 만들어 둘 수 있다. 4절의 잠긴 사본과 5절의 훈련 기록이 그 답이다. 되살릴 수 있고, 얼마나 걸리고, 얼마나 잃는지를 그날 바로 말할 수 있으면 돈 이야기는 훨씬 짧아진다.

::: tip 오늘 할 수 있는 것
- `aws backup list-backup-vaults --query 'BackupVaultList[].[BackupVaultName,Locked,LockDate]'`로 보관함마다 잠겨 있는지 본다. 보관함이 없다면, 지금 쓰는 관리자 계정으로 지울 수 없는 백업이 있는지부터 적어 본다.
- 운영 데이터베이스를 새 이름으로 되살려 본다. RDS라면 `aws rds restore-db-instance-to-point-in-time --source-db-instance-identifier farm-prod --target-db-instance-identifier farm-drill --use-latest-restorable-time`이다. 걸린 시간과 마지막 기록의 시각을 적고 시험용은 지운다.
- 운영 계정이 없어졌다고 치고 서비스를 띄우는 데 필요한 것을 종이에 적는다. 비밀값, 이미지, 도메인 설정 가운데 운영 계정에만 있는 것에 표시한다.
:::

::: tip 핵심 정리
- 백업이 있느냐보다 공격자가 그 백업에 닿을 수 있느냐를 먼저 묻는다. 운영 관리자가 지울 수 있는 백업은 관리자 권한을 빼앗은 공격자도 지운다.
- 백업이 구하는 것은 잠긴 파일이다. 빼낸 자료는 빼낼 것을 줄이고 나가는 길을 좁혀서 지킨다.
- 한 벌은 다른 계정에 두고 잠근다. 관리자가 풀 수 있는 잠금은 관리자 권한과 함께 뚫리고, 아무도 못 푸는 잠금은 우리 실수도 되돌리지 못한다. 풀 수 있는 잠금에 울타리를 둘러 시작하고, 확인한 뒤에 바꾼다.
- 되살려 보지 않은 백업은 결정할 때 없는 것과 같다. 빈 계정에서 띄워 보며 걸린 시간과 잃은 기록을 재고, 데이터 말고 무엇이 없어서 막히는지 적는다.
- 돈으로 푸는 도구를 살 수는 있어도, 빼낸 자료를 지웠다는 약속은 확인할 수 없다.
:::

::: details 확인 문제
1. 동료가 이렇게 말한다. "우리 데이터베이스는 예비가 실시간으로 따라오고 자동 백업도 35일 치가 있으니 랜섬웨어가 와도 괜찮다." 무엇을 되묻겠는가?
2. 백업 계정의 보관함을 고치는 변경이 올라왔다. 더해진 것은 `changeable_for_days = 3` 한 줄이고 `terraform validate`는 통과했다. 승인하기 전에 무엇을 확인하겠는가?
3. 월요일 아침 운영 서버가 모두 암호화됐고, 돈을 내지 않으면 회원 자료를 퍼뜨리겠다는 글이 떴다. 석 달 전 훈련 기록에는 서비스를 띄우는 데 5시간 40분이 걸렸다고 적혀 있다. 돈을 낼지 묻는 대표에게 무엇부터 말하겠는가?

**답 가이드**
1. 운영 계정의 관리자 권한을 빼앗은 사람이 그것들을 지울 수 있는지 묻는다. 예비는 원본을 그대로 따라 하므로 원본이 지워지면 함께 지워진다. 자동 백업은 같은 계정에 있고, 데이터베이스를 지울 때 남기겠다고 고르지 않으면 함께 사라진다. 다른 계정에 잠긴 사본이 있는지, 그것으로 마지막에 되살려 본 날이 언제인지도 묻는다.
2. 이 한 줄이 들어가면 사흘 뒤에는 아무도 되돌릴 수 없다. 보관 기간의 상한이 적혀 있는지, 사본의 보관 기간에 0이 하나 더 붙지 않았는지, 이 보관함의 사본으로 실제로 되살려 보았는지 확인한다. 빈 보관함에서 먼저 시험했는지도 묻는다. 울타리를 친 계정이라면 이 변경은 적용할 때 거절되므로, 언제 걷고 언제 다시 칠지도 적혀 있어야 한다. `validate`는 이름과 문법만 보므로 통과했다는 것이 안전하다는 뜻은 아니다.
3. 인질이 둘이라고 나눠 말한다. 암호화된 서버는 되살릴 수 있다. 다만 백업 계정의 사본이 남아 있는지, 그 가운데 공격자가 들어오기 전의 것이 있는지부터 확인해야 하고, 공격자를 내보내는 시간까지 더하면 5시간 40분보다 오래 걸린다. 빠져나간 자료는 돈을 내도 지워졌는지 확인할 길이 없다. 어느 쪽을 고르든 신고와 통지는 남으니 그 일은 바로 시작한다.
:::

## 다음 챕터

[LLM 앱은 무엇이 다른가](/study/security/20-llm-app-basics)부터는 AI 이야기가 시작된다. 지금까지의 공격자는 서버와 계정과 백업을 노렸다. 이제는 말을 알아듣고 답하는 프로그램, 새싹농장의 농사 비서가 표적이 된다.
