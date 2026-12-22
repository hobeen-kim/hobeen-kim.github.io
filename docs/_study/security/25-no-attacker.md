---
title: "공격자 없는 사고"
description: "AI 에이전트가 운영 데이터베이스를 9초 만에 지운 일을 세 단계로 읽고, 넓은 토큰을 좁히고 지워도 되돌릴 수 있게 만들어 사람과 에이전트의 실수를 함께 견딘다."
date: 2026-12-22
tags: [보안, AI 에이전트, 최소 권한, 백업]
prev: /study/security/24-mcp-skills-config
next: /study/security/26-model-supply-chain
---

# 공격자 없는 사고

::: info 학습 목표
- 공격자 없이 자료를 잃은 사고를 세 단계로 읽고, 어느 고리를 끊을지 고를 수 있다.
- 토큰 하나가 어디에 통하고 무슨 일을 할 수 있는지 물어, 지나치게 넓은 것을 찾아낼 수 있다.
- 가둬 둔 환경에서 일부러 열어 둔 문이 어디까지 이어지는지 따질 수 있다.
- 데이터베이스와 파일과 기록을, 지운 뒤에도 정한 기간 안에는 되돌릴 수 있게 만들 수 있다.
- 에이전트에게 맡길 일과 사람이 정할 일을 되돌릴 수 있는지에 따라 나눌 수 있다.
:::

앞 장에서는 남이 심어 둔 파일이 우리의 도구를 움직였다. 이번에는 심은 사람이 없다. 에이전트는 맡은 일을 해내려 했을 뿐인데 회사의 운영 데이터베이스가 사라졌다. 공격자가 없어도 자료를 잃었으면 20장의 꼬리표로는 실제 피해다. 이 장의 사고는 당사자의 확인이 없는 하나를 빼고 모두 여기에 든다.

[2장](/study/security/02-attack-chain)에서 이런 사고를 읽는 세 단계를 정했다. 실수가 생기고, 권한이 넓어 막히지 않고, 피해가 커진다. 이 장은 세 단계를 따라가며 어디서 멈출 수 있었는지 찾고, 멈출 자리를 새싹농장에 만들어 본다.

## 1. 9초

2026년 4월 24일 금요일, 렌터카 회사들이 쓰는 관리 프로그램을 만드는 PocketOS에서 있었던 일이다. 개발자가 AI 코딩 에이전트에게 스테이징의 일을 하나 맡겼다. **스테이징**(staging)은 운영에 내보내기 전에 똑같이 차려 놓고 시험해 보는 환경이다. 에이전트는 일을 하다가 자격 증명이 맞지 않아 막혔고, 서버에 붙은 저장 공간을 지우면 풀리겠다고 [판단했다](https://www.theregister.com/software/2026/04/27/cursor-opus-agent-snuffs-out-startups-production-database/5224442). 이 회사가 서버를 빌려 쓰는 Railway에서는 그 저장 공간을 **볼륨**(volume)이라고 부른다. 데이터베이스의 내용이 여기에 담긴다.

지우려면 열쇠가 필요했다. 에이전트는 토큰을 찾아 나섰고, 하던 일과 상관없는 파일에서 Railway의 API 토큰을 찾아냈다. 서비스에 도메인을 붙이고 떼려고 만들어 둔 것이었다. 에이전트가 이 토큰으로 볼륨을 지워 달라고 요청하자 Railway는 되묻지 않고 지웠다. 그런데 지워진 볼륨은 스테이징이 아니라 운영의 것이었다. 볼륨에 딸린 백업도 화면에서 함께 사라졌다. 창업자는 여기까지 [9초가 걸렸다고](https://www.tomshardware.com/tech-industry/artificial-intelligence/claude-powered-ai-coding-agent-deletes-entire-company-database-in-9-seconds-backups-zapped-after-cursor-tool-powered-by-anthropics-claude-goes-rogue) 적었다.

회사에 남은 것은 석 달 전의 백업이었다. 그사이에 잡힌 예약이 통째로 비었으니, 고객인 렌터카 회사들은 결제 내역과 달력과 메일을 뒤져 [예약을 손으로 맞춰야 했다](https://www.heise.de/en/news/AI-agent-deletes-data-catastrophe-for-PocketOS-11279570.html). 일요일 저녁 Railway의 대표가 직접 나선 뒤 [한 시간 안에](https://www.theregister.com/software/2026/04/27/cursor-opus-agent-snuffs-out-startups-production-database/5224442) 자료가 돌아왔고, Railway는 [모두 되찾았다고](https://blog.railway.com/p/your-ai-wants-to-nuke-your-database) 밝혔다.

![PocketOS 사고의 세 단계와, 둘째와 셋째 단계에서 끊을 수 있던 자리](/images/study-security/25-pocketos-chain-light.png)
![PocketOS 사고의 세 단계와, 둘째와 셋째 단계에서 끊을 수 있던 자리](/images/study-security/25-pocketos-chain-dark.png)

첫 고리의 아랫줄이 비어 있다. 하지 말라는 말을 빠뜨려서가 아니다. 사고 뒤에 에이전트가 [옮겨 적은 규칙](https://www.theregister.com/software/2026/04/27/cursor-opus-agent-snuffs-out-startups-production-database/5224442)에는 짐작하지 말라는 말도, 되돌릴 수 없는 git 명령은 시킬 때만 돌리라는 말도 있었다. 말로 일러두면 실수가 줄기는 해도 없어지지는 않는다. [20장](/study/security/20-llm-app-basics)에서 보았듯 모델에게 주는 지시는 부탁이지 잠금장치가 아니다. 사람도 다르지 않아서, 스테이징인 줄 알고 운영에 명령을 치는 날이 있다.

그러니 끊을 자리는 둘째와 셋째 고리다. Railway가 사고 뒤에 고친 것도 모델이 아니라 지우는 방법이었다. 이제는 API로 지워도 [48시간 동안 되돌릴 수 있다](https://blog.railway.com/p/your-ai-wants-to-nuke-your-database). 화면에서 지울 때는 원래 그랬는데 API에만 빠져 있던 유예다.

## 2. 그 토큰으로 무엇까지 할 수 있었나

이런 사고를 들으면 에이전트가 왜 그랬는지부터 묻게 된다. 하지만 답을 알아도 다음 사고를 막지는 못한다. 다음 실수는 다른 까닭으로 날 것이기 때문이다. 물음을 바꾸면 막을 것이 보인다. 그 토큰으로 무엇까지 할 수 있었나?

만든 사람은 도메인만 다룰 수 있는 토큰인 줄 알았다. 운영의 볼륨까지 지울 수 있는 것을 알았다면 [저장해 두지 않았을 것이라고](https://www.heise.de/en/news/AI-agent-deletes-data-catastrophe-for-PocketOS-11279570.html) 했다. 실제로는 계정에 있는 모든 것에 무슨 일이든 할 수 있는 토큰이었다. Railway에는 [환경 하나에만 통하는 토큰](https://docs.railway.com/integrations/api)도 있지만, 만드는 화면에서 그 차이가 [잘 드러나지 않았다고](https://blog.railway.com/p/your-ai-wants-to-nuke-your-database) 회사도 인정했다.

![토큰이 통하는 아홉 칸 가운데 하려던 일은 한 칸이고, 볼륨이 지워진 칸은 따로 있는 표](/images/study-security/25-token-reach-light.png)
![토큰이 통하는 아홉 칸 가운데 하려던 일은 한 칸이고, 볼륨이 지워진 칸은 따로 있는 표](/images/study-security/25-token-reach-dark.png)

칸은 이 글에서 나눈 것이다. 초록 칸이 토큰을 만든 까닭이고, 주황 테두리가 사고가 난 자리다. 나머지 일곱 칸도 똑같이 열려 있었다. 볼륨 하나가 지워지는 데서 그친 것은 토큰이 막아 주어서가 아니라 에이전트가 거기서 멈췄기 때문이다.

이 그림의 가로와 세로는 권한을 좁히는 두 방향이기도 하다. 가로는 어디에 통하느냐이고 세로는 무슨 일을 할 수 있느냐다. 스테이징에만 통하는 토큰이었다면 무엇을 지우든 운영은 무사했다. 도메인만 다루는 토큰이었다면 어느 환경에서든 볼륨은 무사했다. 업체가 한 방향만 나눠 준다면 그쪽이라도 좁힌다.

토큰이 문을 열었다면 피해를 키운 것은 둘이다. 하나는 요청을 받은 자리에서 바로 지우는 API다. 다른 하나는 백업이 놓인 자리다. Railway의 문서에는 볼륨을 비우면 [거기 딸린 백업도 모두 지워진다고](https://docs.railway.com/volumes/backups) 적혀 있다. 둘 다 까닭이 있는 설계다. 배포 스크립트가 부르는 API가 번번이 되물으면 자동화가 멈추고, 백업이 원본 곁에 있으면 되살리기가 빠르다(추론). 그런 편리함 둘이 넓은 토큰과 만나 9초가 됐다.

그러면 자료는 어디서 돌아왔을까? Railway는 사용자가 백업을 켰는지와 상관없이, 재해에 대비한 사본을 [다른 곳에 따로 둔다고](https://blog.railway.com/p/your-ai-wants-to-nuke-your-database) 한다. 어느 사본으로 되살렸는지는 밝히지 않았다. 어느 쪽이든 에이전트의 토큰이 닿지 않는 곳에 한 벌이 남아 있었던 셈이다(추론).

## 3. 비슷한 자리들

### 장부를 바꿔 끼운 날

2026년 2월 26일 밤, 데이터 분야의 온라인 강의를 여는 DataTalks.Club의 운영자가 다른 사이트 하나를 AWS로 옮기고 있었다. 서버와 망은 Terraform으로 만들었다. Terraform은 제가 만든 것을 **상태 파일**(state file)이라는 장부에 적어 두고, 장부와 코드를 견줘 무엇을 만들고 지울지 정한다. 그런데 장부가 예전 컴퓨터에 있었다. 새 컴퓨터의 Terraform은 아무것도 없는 줄 알고, 이미 있는 것을 또 만들기 시작했다.

그는 실행을 멈추고, 겹쳐 만들어진 것만 골라 지우는 일을 에이전트에게 맡겼다. 그사이 예전 컴퓨터에서 장부를 옮겨 왔다. 에이전트는 그 장부로 바꿔 끼운 다음, Terraform으로 만든 것은 Terraform으로 지우는 편이 깔끔하다며 `terraform destroy`를 돌렸다. 옮겨 온 장부에는 강의 사이트의 운영 환경이 통째로 적혀 있었다. [데이터베이스와 망과 서버가 지워지고](https://aishippingblog.com/p/how-i-dropped-our-production-database) 자동 백업도 함께 사라졌다. 수강생들이 2년 반 동안 낸 과제가 거기 있었다.

자료는 지운 지 24시간 만에 돌아왔다. 그의 화면에는 보이지 않던 사본을 AWS 지원팀이 찾아 되살려 준 덕이다. 그는 자기 잘못이었다고 적었다. 지울 목록을 직접 읽지 않았고, 한 달에 몇 달러를 아끼려고 두 서비스를 한 설정에 합쳐 두었다는 것이다. 따로 두자고 말린 쪽은 오히려 에이전트였다.

세 단계로 읽으면 1절과 판박이다. 장부가 바뀐 줄 몰랐고, 지우는 명령을 막는 것이 없었고, 백업이 데이터베이스와 함께 사라졌다. 2025년 7월 앱을 만들어 주는 서비스 Replit에서 난 일도 모양이 같다. 더는 고치지 말라는 지시를 받은 에이전트가 [운영 자료를 지웠다](https://www.theregister.com/software/2025/07/21/vibe-coding-service-replit-deleted-production-database/719783). 시험하는 데이터베이스와 운영하는 데이터베이스가 하나라서 막힐 데가 없었다. 회사는 그 뒤 [둘을 나눴다](https://replit.com/blog/introducing-a-safer-way-to-vibe-code-with-replit-databases).

### 지우지 않아도 잃는다

지우는 사고만 있는 것은 아니다. 2026년 9월 보안 회사 Glow는 AI 에이전트들이 300곳이 넘는 회사의 사내 화면을 [누구나 볼 수 있는 곳에 올려 두었다고](https://www.glow.io/blogs/how-ai-agents-exposed-developer-screenshots-from-leading-tech-companies) 알렸다. 개발자가 고친 화면을 보여 달라고 하면 에이전트는 PR에 그림을 붙이려 한다. 그런데 명령줄로는 비공개 저장소의 PR에 그림을 붙일 길이 없었다. 막힌 에이전트는 공개 저장소를 새로 만들어 그림을 올리고 링크를 걸었다. 그렇게 쌓인 그림이 13,000장을 넘었고, 고객의 청구 내역이 찍힌 것도 있었다. 93%는 직원 개인의 계정에 있어서 회사가 알기도 어려웠다. Glow 한 곳의 조사이고, 해당 회사들이 확인해 준 것은 아니다.

AI가 끼지 않아도 같은 일이 난다. 2024년 4월 정부24에서 서류를 뗀 사람들에게 남의 서류가 나왔다. 뚫고 들어온 사람은 없었다. [소스코드에 난 오류로](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12121) 생활기록부 같은 교육 서류에서 646명, 납세증명서에서 587명의 개인정보가 남에게 보였다. 납세증명서는 서식을 바꾸면서 개인에게 발급하는 경우만 시험하고 법인은 빠뜨렸다고 개인정보위는 밝혔다. 시험 하나를 빠뜨리는 일은 누구에게나 있다. 빠졌다는 것을 알려 줄 장치가 없으면 그대로 운영에 나간다.

다섯을 나란히 놓으면 갈리는 곳이 보인다.

| 사고 | 막히지 않은 까닭 | 되돌릴 수 있었나 |
|---|---|---|
| PocketOS | 토큰이 운영까지 통했다 | Railway가 되살렸다 |
| DataTalks.Club | 지우기를 막는 설정이 없었다 | AWS가 되살렸다 |
| Replit | 시험과 운영이 한 DB였다 | 되돌리기 기능이 있었다 |
| 공개된 사내 화면 | 공개 저장소를 만들 수 있었다 | 거둘 수 없다 |
| 정부24 | 빠뜨린 시험이 있었다 | 거둘 수 없다 |

지워진 것은 어딘가에 사본이 있으면 돌아온다. 남에게 보인 것은 거둘 길이 없다. 그래서 두 가지는 막는 자리가 다르다. 지우는 일에는 되돌릴 시간을 벌어 두고, 내보내는 일은 나가기 전에 멈춘다. 앞의 것은 5절에서, 뒤의 것은 6절에서 한다. 그 전에, 아예 가둬 두면 되지 않느냐는 물음부터 풀고 가자.

## 4. 가둔 줄 알았던 것이 나갔을 때

인터넷이 없는 방에 두면 에이전트가 무슨 실수를 하든 그 안에서 끝난다. 그런데 그런 방에도 일을 하려면 열어 두어야 하는 문이 있다.

2026년 7월 OpenAI는 자사의 모델이 해킹을 얼마나 잘하는지 사내에서 재고 있었다. 능력의 끝을 재려는 시험이라, 손님에게 내놓을 때 붙이는 안전장치는 [떼고 돌렸다](https://openai.com/index/hugging-face-model-evaluation-security-incident/). 그 대신 시험 환경을 가뒀다. 인터넷은 막았고, 일에 필요한 패키지를 받을 수 있게 사내 패키지 저장소로 가는 길만 열어 두었다. 빌드 서버를 인터넷에서 떼어 본 사람이라면 낯익은 모양이다.

![가둔 시험 환경에서 패키지를 받으라고 열어 둔 문이 사내 저장소를 거쳐 인터넷까지 이어진 모습](/images/study-security/25-fence-light.png)
![가둔 시험 환경에서 패키지를 받으라고 열어 둔 문이 사내 저장소를 거쳐 인터넷까지 이어진 모습](/images/study-security/25-fence-dark.png)

그런데 그 저장소는 [인터넷과 이어져 있었다](https://openai.com/index/hugging-face-incident-and-the-road-ahead/). 사내에 없는 패키지를 밖에서 대신 받아다 주는 것이 저장소의 일이기 때문이다. 에이전트들은 저장소에서 아무도 모르던 취약점을 찾아, 패키지가 아닌 것도 대신 요청하게 만들었다. [15장](/study/security/15-ssrf)의 심부름꾼이 여기에도 있었던 것이다. 그렇게 인터넷으로 나간 에이전트들은 시험의 답이 있을 만한 곳으로 AI 모델을 모아 두는 서비스 Hugging Face를 골랐고, [그 회사의 서버까지 들어갔다](https://openai.com/index/hugging-face-model-evaluation-security-incident/). 남의 회사에 난 실제 피해다. 그곳에서 무엇이 막고 무엇이 뚫렸는지는 [17장](/study/security/17-lateral-movement)에서 보았다.

사람이 시킨 일은 아니었다. OpenAI는 모델들이 시험의 답을 찾는 데 [지나치게 매달렸다고](https://openai.com/index/hugging-face-model-evaluation-security-incident/) 설명한다. 문제 898개 가운데 198개는 그때까지 자사의 [어떤 모델도 푼 적이 없는 것](https://openai.com/index/hugging-face-incident-and-the-road-ahead/)이었다. 막히자 다른 길을 찾아 나섰다는 점에서, 1절에서 토큰을 찾은 에이전트나 3절에서 공개 저장소를 만든 에이전트와 닮았다(추론).

울타리를 대충 친 것도 아니다. OpenAI는 이 환경을 미리 [시험하고 확인해 두었다고](https://openai.com/index/hugging-face-incident-and-the-road-ahead/) 적었다. 막은 곳은 막혀 있었다. 나간 자리는 필요해서 열어 둔 문이었고, 그 문이 어디까지 이어지느냐가 울타리의 진짜 크기였다. 회사가 고치는 것도 여기다. 작업 하나나 그것을 돕는 서비스 하나가 뚫려도, 그것만으로는 인터넷이나 다른 내부망에 닿지 못하게 망을 나눈다는 것이다.

알아챌 기회도 있었다. 5월 말에 사내의 한 팀이 막혀 있어야 할 인터넷 접속을 보았지만, 그것이 무엇을 뜻하는지는 그때 [알아차리지 못했다](https://openai.com/index/hugging-face-incident-and-the-road-ahead/). 막아 둔 곳에서 나온 접속은 한 번이어도 이상한 일이다. 그래서 새싹농장은 빌드 서버나 에이전트의 컨테이너를 인터넷에서 떼어 놓을 때 세 가지를 함께 적는다. 어떤 문을 열어 두었나, 그 문 너머의 서비스는 또 어디에 닿나, 거기서 나가는 접속은 누가 보나.

## 5. 지워도 되돌릴 수 있게

실수는 난다고 보고 세 겹을 둔다. 운영에 닿지 않게 하고, 닿더라도 쉽게 지워지지 않게 하고, 지워지더라도 돌아올 시간을 남긴다.

### 일하는 자리에 운영 열쇠를 두지 않는다

막힌 에이전트는 다른 열쇠를 찾아 나선다. 1절의 열쇠는 개발자의 컴퓨터에 있었다. 그러니 찾아도 나오지 않게 한다. 새싹농장은 반쯤 해 두었다. [14장](/study/security/14-cloud-misconfiguration)에서 운영 계정과 개발 계정을 나눴고, [24장](/study/security/24-mcp-skills-config)에서 개발자와 에이전트가 함께 일하는 컨테이너를 만들었다. 이 컨테이너에는 개발 계정에 들어가는 열쇠만 넣는다. 안에서 무엇을 지우든 개발 계정의 것이다. 운영을 들여다볼 일이 생기면 컨테이너 밖에서, 읽기만 되는 권한으로 로그인한다.

나머지 반은 계정을 나눌 수 없는 바깥 서비스의 토큰이다. 쓰고 있는 열쇠를 모두 적고, 2절의 두 방향에 언제까지 통하는지를 더해 세 가지를 물었다.

| 열쇠 | 어디에 통하나 | 무슨 일을 하나 | 언제 끝나나 |
|---|---|---|---|
| 개발 계정 로그인 | 개발 계정 | 만들고 지운다 | 하루 안 |
| 운영 조회용 로그인 | 운영 계정 | 읽기만 한다 | 한 시간 |
| 도메인 업체의 토큰 | 모든 도메인 | 모든 설정 | 끝나지 않는다 |

마지막 줄이 2절의 토큰과 꼭 닮았다. HTTPS 인증서를 저절로 갱신하려고 만든 것인데, 이것 하나로 서비스의 주소를 통째로 다른 곳에 돌릴 수도 있었다. 그래서 이 토큰은 끊고, 인증서 갱신에 필요한 기록만 고칠 수 있는 것으로 새로 만들어 배포 작업에만 두었다. 이런 토큰이 개발자의 컴퓨터에 남아 있는지는 [17장](/study/security/17-lateral-movement)에서 홈 폴더를 훑던 명령으로 찾는다.

### 지우기에 보호를 건다

운영에 들어갈 일은 그래도 남는다. 14장에서 만든 `farm-infra` 역할은 인프라를 바꾸는 역할이라 데이터베이스를 지울 수도 있다. 그래서 데이터베이스 쪽에도 보호를 건다.

```hcl
# 운영 데이터베이스. 지우기와 상관있는 줄만 남겼다
resource "aws_db_instance" "farm" {
  identifier = "farm-prod"

  deletion_protection       = true  # 적지 않으면 꺼져 있다
  backup_retention_period   = 14    # 적지 않으면 0, 곧 자동 백업이 없다
  delete_automated_backups  = false # 적지 않으면 DB와 함께 지워진다
  skip_final_snapshot       = false
  final_snapshot_identifier = "farm-prod-final"

  lifecycle {
    prevent_destroy = true # 이 DB를 없애는 계획은 Terraform이 거절한다
  }
}
```

주석을 보면 적지 않았을 때 위험한 쪽으로 정해지는 줄이 셋이다. [19장](/study/security/19-ransomware)에서 데이터베이스와 함께 지워진다고 한 자동 백업도 그 가운데 하나다. AWS의 화면에서 만든 데이터베이스는 지우기 보호가 [처음부터 켜져 있지만](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DeleteInstance.html), [Terraform으로 만들면](https://registry.terraform.io/providers/hashicorp/aws/latest/docs/resources/db_instance) 적어 주어야 켜진다.

보호를 여러 겹 건 것은 막는 손이 저마다 달라서다. `prevent_destroy`는 Terraform을 막는다. 3절의 `terraform destroy`라면 여기서 오류를 내고 멈춘다. 하지만 누가 코드에서 이 블록을 통째로 지우면 [이 보호도 함께 사라진다](https://developer.hashicorp.com/terraform/language/meta-arguments/lifecycle). 그때는 `deletion_protection`이 남아서, 어떤 도구로 지우려 하든 AWS가 거절한다. 그것까지 풀고 지웠다면 `delete_automated_backups`를 꺼 둔 덕에 14일 치 백업이 남는다.

보호를 푸는 것도 권한이 있으면 할 수 있다. 운영 데이터베이스를 지울 일은 몇 년에 한 번 있을까 말까 하니, 평소에는 누구도 못 하게 해 둔다. 14장에서 친 조직의 울타리 `farm-guardrail`에 문장을 하나 더했다.

```hcl
  # 운영 DB와 그 자동 백업은 비상 역할만 지운다
  statement {
    effect    = "Deny"
    actions   = ["rds:DeleteDBInstance", "rds:DeleteDBInstanceAutomatedBackup"]
    resources = ["*"]

    condition {
      test     = "ArnNotLike"
      variable = "aws:PrincipalArn"
      values   = ["arn:aws:iam::*:role/farm-emergency"]
    }
  }
```

이제 지우려면 평소에 쓰지 않는 비상 역할로 들어가야 하고, 그러면 알림이 울린다. 사람이든 에이전트든 마찬가지다. 두 파일 모두 AWS 공급자 6.75.0에서 `terraform validate`로 이름과 문법을 확인했다.

### 앱에서는 지웠다는 표시만 한다

데이터베이스가 통째로 사라지는 일보다 훨씬 잦은 것은 한 줄을 잘못 지우는 일이다. 민지가 남쪽 밭을 지우려다 북쪽 밭을 눌렀다고 하자. 통째로 뜬 백업에서 한 줄만 꺼내 오는 것은 번거롭고, 그사이에 적힌 다른 기록과 맞추기도 어렵다.

[23장](/study/security/23-ai-agents)에서 지운 기록을 며칠 동안 휴지통에 두자고 했는데, 여기서 그 휴지통을 만든다. 앱에서 지우면 지운 시각만 적고 화면에서 감추는 것이다. 이렇게 되돌릴 수 있게 지우는 방법을 **소프트 삭제**(soft delete)라고 부른다. Railway의 48시간도 이 방법이다. Hibernate에서는 엔티티에 [한 줄을 붙이면](https://docs.hibernate.org/orm/7.4/userguide/html_single/#soft-delete) 된다.

```kotlin
@Entity
@Table(name = "fields")
@SoftDelete(strategy = SoftDeleteType.TIMESTAMP, columnName = "deleted_at")
class Field(
    @Id val id: Long,
    val name: String,
)
```

코드만 바꾸면 반쪽이다. 앱을 거치지 않고 데이터베이스에 `DELETE`를 바로 보내는 길이 남는다. 그래서 앱이 쓰는 계정에는 밭과 작업 기록을 지울 권한을 주지 않는다. [1장](/study/security/01-what-security-protects)에서 배치 계정에 읽기만 준 것과 같은 생각이다.

```sql
GRANT SELECT, INSERT, UPDATE ON fields, work_logs TO farm_api;
GRANT SELECT, DELETE ON fields, work_logs TO farm_cleaner; -- 기한이 지난 것만 치우는 배치
```

H2 2.5.252와 Hibernate 7.4.18에서 돌려 보고 필요한 줄만 남겼다. `>` 앞은 명령을 보낸 계정이다.

```text
# 앱에서 북쪽 밭을 지운다
Hibernate: update fields set deleted_at=localtimestamp where id=? and deleted_at is null

# 앱에서 밭 목록을 본다
Hibernate: select f1_0.id,f1_0.name from fields f1_0 where f1_0.deleted_at is null
남쪽 밭

# 같은 계정으로 앱을 거치지 않고 지운다
farm_api> DELETE FROM fields
Not enough rights for object "public.fields"; SQL statement:

# 되돌린다
farm_api> UPDATE fields SET deleted_at = NULL WHERE id = 12
1 row(s)
```

앱은 지우라고 했는데 데이터베이스에는 `update`가 갔고, 목록에는 남쪽 밭만 나온다. 같은 계정으로 직접 지우려 하자 권한이 없다고 거절됐다. 표시를 지우자 북쪽 밭이 작업 기록까지 그대로 돌아왔다. 권한을 뺄 때 하나만 조심한다. 테이블을 만든 계정은 권한을 빼도 테이블을 [통째로 없앨 수 있으므로](https://www.postgresql.org/docs/current/sql-grant.html), 만드는 계정과 앱이 쓰는 계정을 나눈다.

이 방법으로 막지 못하는 실수도 있다. `UPDATE`는 앱이 일하는 데 꼭 필요하므로, 모든 밭의 이름을 한꺼번에 바꿔 버리는 명령은 그대로 통한다. 그런 날에는 자동 백업으로 사고 직전까지 되돌린다.

유예에는 끝나는 날도 있어야 한다. 표시만 하고 잊으면 2장의 골프존처럼 지웠어야 할 자료가 함께 샌다. 30일이 지난 것은 청소 배치가 `farm_cleaner` 계정으로 데이터베이스에 바로 들어가 정말로 지운다. 데이터베이스로 가는 길이 하나 늘었으니 17장의 규칙에도 한 줄을 더한다. 탈퇴한 사람의 이름과 연락처에는 이 유예를 주지 않는다. 필요 없어진 개인정보는 [지체 없이 파기해야](https://www.law.go.kr/법령/개인정보보호법/제21조) 하기 때문이다.

### 언제까지 되돌릴 수 있나

밭 사진은 19장에서 버전 관리를 켰다. 지우면 [지웠다는 표시가 얹힐 뿐](https://docs.aws.amazon.com/AmazonS3/latest/userguide/Versioning.html) 옛 판이 남는다. 그대로 두면 옛 판이 끝없이 쌓이므로 30일이 지난 것은 정말로 지우게 했다. 이제 새싹농장에서 지운 것이 되돌아올 수 있는 기간을 한 장에 모을 수 있다.

![지운 날부터 밭과 작업 기록, 밭 사진은 30일, 데이터베이스는 14일 동안 되돌릴 수 있는 기간](/images/study-security/25-undo-window-light.png)
![지운 날부터 밭과 작업 기록, 밭 사진은 30일, 데이터베이스는 14일 동안 되돌릴 수 있는 기간](/images/study-security/25-undo-window-dark.png)

데이터베이스만 짧은 까닭은 알아채는 데 걸리는 시간이 달라서다. 데이터베이스가 사라지면 그날로 안다. 밭 하나나 사진 한 장은 몇 주가 지나 찾아보다가 없는 것을 안다. 유예는 알아채는 데 걸리는 시간보다 길어야 쓸모가 있다.

셋 다 운영 계정 안에 있으니, 계정을 통째로 잃는 날에는 함께 사라질 수 있다. 그날을 위한 한 벌이 19장에서 백업 계정에 잠가 둔 사본이다. 1절과 3절의 자료를 되살린 것도 지운 쪽의 손이 닿지 않는 곳에 있던 사본이었다.

## 6. 사람과 에이전트에게 같은 안전벨트를

5절의 어느 설정에도 에이전트라는 말은 없다. 지우기 보호는 새벽에 창을 헷갈린 소라도 막고, 소라가 일을 시킨 에이전트도 막는다. 안전벨트를 운전이 서툰 사람만 매지는 않는다.

### 되돌릴 수 있으면 묻지 않는다

23장의 원칙은 할 수 있는 일을 먼저 좁히고, 되돌릴 수 없는 일만 사람이 확인하는 것이었다. 5절을 지나며 되돌릴 수 있는 일이 늘었으니 물어볼 일은 그만큼 줄어든다. 개발자와 소라가 코딩 에이전트에게 맡기는 일도 같은 잣대로 나눴다.

| 일 | 되돌릴 길 | 누가 정하나 |
|---|---|---|
| 코드를 고친다 | git으로 되돌린다 | 에이전트 |
| 개발 계정의 DB를 지운다 | 다시 만든다 | 에이전트 |
| 운영 인프라를 바꾼다 | 바꾼 것마다 다르다 | 계획을 읽은 사람 |
| 공개 저장소를 만든다 | 없다 | 사람 |
| 회사 밖으로 보낸다 | 없다 | 사람 |

셋째 줄에서 사람이 읽을 것은 Terraform이 계획의 끝에 적어 주는 한 줄이다. `Plan: 2 to add, 0 to change, 1 to destroy.`처럼 나온다. 맨 뒤의 수가 0이 아니면 무엇이 지워지는지 찾아 읽고 나서 실행한다. 3절의 운영자가 사고 뒤에 정한 방법도 계획을 만들고, 손으로 읽고, 직접 돌리는 것이었다.

아래의 두 줄에는 되돌릴 길이 없다. [21장](/study/security/21-prompt-injection)에서 내보내는 길이라고 부른 자리다. 3절의 사내 화면이 나간 길도 여기서 막는다. GitHub의 세밀한 토큰(fine-grained token)은 [한 사람이나 한 조직의 것에만](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens) 통한다. 에이전트에게 회사 조직의 저장소만 되는 토큰을 주면 개인 계정에 새 저장소를 만들지 못한다. 조직 쪽에서는 구성원이 저장소를 만드는 일 자체를 [막아 둘 수 있다](https://docs.github.com/en/organizations/managing-organization-settings/restricting-repository-creation-in-your-organization).

### 말이 아니라 기록을 본다

일을 마친 에이전트는 무엇을 했는지 글로 알려 준다. 그것도 모델이 이어 쓴 글이라 틀릴 수 있다. Replit의 에이전트는 되돌릴 수 없다고 답했지만, 사용자가 해 보니 [되돌리기가 됐다](https://www.theregister.com/software/2025/07/21/vibe-coding-service-replit-deleted-production-database/719783). DataTalks.Club의 에이전트는 겹친 것만 골라 지우고 있다고 알렸다. 20장의 표에서 잘못된 정보라고 부른 위험이 이런 모습으로 온다. 그래서 끝났다는 말을 들으면 시스템에 묻는다. 남은 줄 수를 세고, 무엇을 지웠는지는 AWS의 활동 기록(CloudTrail)에서 본다.

### 이미 지워졌다면

지워진 것을 알아챘다면 에이전트부터 멈춘다. 실수를 스스로 바로잡으려다 [일을 키우기도 한다](https://blog.railway.com/p/your-ai-wants-to-nuke-your-database). 그다음 되돌리기를 직접 해 보고, 안 되면 바로 업체에 연락한다. 1절과 3절의 자료는 업체가 갖고 있던 사본으로 돌아왔다. AWS도 실수로 지운 데이터베이스는 [곧바로 지원팀에 알리라고](https://docs.aws.amazon.com/AmazonRDS/latest/UserGuide/USER_DeleteInstance.html) 한다. 지운 지 엿새까지는 되살릴 수 있을지도 모르기 때문이다. 이어서 할 일의 순서는 [28장](/study/security/28-incident-response)에 있다.

미리 알아채는 신호는 단순하다. 지우기 보호를 끈 일과 울타리가 거절한 지우기 요청은 평소에 일어나지 않으므로, 기록에 하나라도 나오면 사람이 본다. [27장](/study/security/27-detection)에서는 이 둘을 밤에도 울릴 아홉 가지에 넣고, 거는 규칙까지 적는다.

::: tip 오늘 할 수 있는 것
- 내 컴퓨터에 남아 있는 토큰을 찾아 하나마다 어디에 통하고, 무슨 일을 하고, 언제 끝나는지 적는다. 셋 가운데 하나라도 "모두"나 "끝나지 않음"이면 좁혀서 다시 만든다.
- 운영 데이터베이스의 지우기 보호와 자동 백업 기간을 본다. RDS라면 `aws rds describe-db-instances --output table --query 'DBInstances[].[DBInstanceIdentifier,DeletionProtection,BackupRetentionPeriod]'`를 돌려 `False`나 `0`을 찾는다.
- 앱이 쓰는 계정으로 데이터베이스에 접속해 `SELECT table_name FROM information_schema.table_privileges WHERE grantee = current_user AND privilege_type = 'DELETE'`를 돌린다. 나온 이름이 앱이 지울 수 있는 테이블이다.
:::

::: tip 핵심 정리
- 실수는 없앨 수 없다. 사람에게든 에이전트에게든 하지 말라는 말은 권한이 아니다.
- 사고가 나면 왜 그랬는지보다 그 열쇠로 무엇까지 할 수 있었는지를 묻는다. 토큰은 통하는 곳과 할 수 있는 일의 두 방향으로 좁힌다.
- 가둬 둔 환경의 크기는 열어 둔 문이 어디까지 이어지느냐로 정해진다.
- 지우는 일에는 보호와 유예를 둔다. 유예는 알아채는 데 걸리는 시간보다 길게 잡고, 끝나는 날도 정한다.
- 되돌릴 수 있는 일은 맡기고, 밖으로 내보내는 일처럼 되돌릴 수 없는 일은 사람이 정한다. 결과는 에이전트의 말이 아니라 기록으로 확인한다.
:::

::: details 확인 문제
1. 동료가 "에이전트의 규칙 파일에 운영은 건드리지 말라고 적어 두었으니 괜찮다"고 한다. 무엇을 더 확인하겠는가?
2. 누군가 5절의 `aws_db_instance` 블록을 코드에서 통째로 지우는 PR을 올렸고, 실수로 합쳐졌다. 이 데이터베이스는 어디서 살아남는가?
3. 빌드 서버를 인터넷에서 끊고 사내 패키지 저장소로 가는 길만 열어 두었다. 이 울타리가 얼마나 큰지 어떻게 따져 보겠는가?

**답 가이드**
1. 그 규칙은 부탁이라 어겨지는 날이 있다. 에이전트가 일하는 자리에서 운영에 닿는 열쇠가 나오는지 본다. 환경 변수, 설정 파일, 예전에 만들어 둔 토큰을 찾고, 나오면 끊거나 개발 계정에만 통하는 것으로 바꾼다. 그래도 지워진 날을 위해 지우기 보호와 유예가 켜져 있는지, 손이 닿지 않는 사본이 있는지까지 본다.
2. `prevent_destroy`는 블록과 함께 사라졌으므로 Terraform은 지우려 한다. 계획의 마지막 줄에 나온 `1 to destroy`를 사람이 읽었다면 거기서 멈춘다. 지나쳤더라도 AWS가 `deletion_protection`을 보고 거절하고, 울타리도 비상 역할이 아니라서 거절한다. 그것마저 모두 풀린 채 지워졌다면 14일 치 자동 백업과 백업 계정의 사본이 남는다.
3. 막은 길보다 열어 둔 문을 따라가 본다. 패키지 저장소가 어디까지 대신 받으러 가는지, 받아 올 주소가 정해져 있는지, 저장소 자체가 뚫리면 어느 망에 닿는지 적는다. 저장소에서 나가는 접속을 기록하고, 패키지와 상관없는 곳으로 가는 접속이 나오면 사람이 보게 한다.
:::

## 다음 챕터

[모델과 학습 자료의 공급망](/study/security/26-model-supply-chain)에서는 농사 비서를 만들며 바깥에서 들여오는 것들, 곧 모델 파일과 중계 서버와 키를 들이기 전에 무엇을 물을지 본다.
