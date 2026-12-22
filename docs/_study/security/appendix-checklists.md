---
title: "점검표 모음"
description: "앞의 장들에서 해 보자고 한 일을 예와 아니오로 답할 수 있는 물음 154개로 바꿔 분야별로 모았다. 월요일마다 한 묶음씩 펴고, 아니오가 나온 줄에 걸린 장을 연다."
date: 2026-12-22
tags: [보안, 점검표, 보안 점검, 부록]
prev: /study/security/appendix-timeline
next: /study/security/appendix-glossary
---

# 점검표 모음

앞의 장들에서 해 보자고 한 일을 모아 물음으로 바꿨다. 처음부터 읽는 쪽이 아니라 월요일 회의에 펴 놓고 답하는 쪽이다. 한 번에 한 묶음이면 된다.

## 쓰는 법

위에서부터 "예"와 "아니오"로 답한다. 모르겠으면 "아니오"다. 설정을 적어 두었다는 것만으로는 "예"가 아니고, 걸린 것을 눈으로 보았을 때 "예"라고 답한다. "아니오"가 나온 줄에는 맡을 사람과 고칠 날을 적어 [32장](/study/security/32-capstone) 4절의 달력에 더한다. 왜 하는지와 어떻게 하는지는 그 줄에 걸린 장에 있다. "6장의 명령으로 찾는다"처럼 적은 줄은 그 명령을 돌리면 답이 나온다.

물음은 모두 154개인데, 다 하라는 뜻이 아니다. 무엇부터 할지는 [32장](/study/security/32-capstone)에서 열다섯 가지로 골라 두었다. 시작은 거기서 하고, 그다음에 남은 빈칸을 찾을 때 이 쪽을 편다. 우리에게 없는 것을 묻는 묶음은 건너뛴다. 묶음 안에서는 먼저 할 것을 위에 놓았다. 이 차례와 아래의 때는 새싹농장만 한 팀을 떠올리며 정한 것이다(추론).

어느 묶음을 언제 펼지는 이렇게 나눈다.

| 때 | 펴 볼 묶음 |
|---|---|
| 달마다 | 가져다 쓰는 코드, 알림과 기록 |
| 석 달마다 | 사람과 계정, 저장소와 빌드, 클라우드, 서버와 데이터베이스, 컨테이너, 백업, 사고가 나기 전에 |
| 해마다 | 로그인 화면과 운영 화면, 개인정보와 업체, 모두 함께 볼 것 |
| 만들거나 바꿀 때 | 앱의 코드, AI 도구를 쓸 때, 우리가 만든 AI 기능 |
| 사고가 난 날 | 사고가 난 날 |

석 달이면 월요일이 열세 번쯤 온다. 달마다 볼 둘을 세 번씩 펴고 석 달마다 볼 일곱을 한 번씩 펴면 열셋이니, 월요일마다 한 묶음이면 된다. 해마다 볼 셋은 날을 따로 잡는다.

## 사람과 계정

운영을 맡은 사람이 석 달에 한 번 편다. 5번과 6번은 사람이 떠나거나 외주가 끝나는 날에 바로 본다.

1. 회사로 들어오는 문을 모두 적고, 쓰지 않는 문은 없앴나? [6장](/study/security/06-stolen-credentials)
2. 남긴 문마다 다중 인증을 의무로 걸었나? AWS에서 빠진 사용자는 [6장](/study/security/06-stolen-credentials)의 명령으로 찾는다.
3. 회사 계정마다 Passkey나 보안 키를 둘씩 등록했나? [7장](/study/security/07-mfa-bypass-passkey)
4. GitHub 조직에서 문자처럼 약한 방식의 인증을 막았나? [7장](/study/security/07-mfa-bypass-passkey)
5. 떠난 사람과 끝난 외주의 계정, 키, 저장소 초대를 없앴나? [8장](/study/security/08-secrets-and-leftover-access)
6. 떠난 사람이 알던 공용 비밀번호와 서명키를 새것으로 바꿨나? [8장](/study/security/08-secrets-and-leftover-access)
7. 석 달 넘게 쓰이지 않은 접속키를 껐나? [8장](/study/security/08-secrets-and-leftover-access)의 명령으로 찾는다.
8. 관리자 권한을 평소 계정에서 떼어, 따로 만든 계정 둘에만 주었나? [17장](/study/security/17-lateral-movement)
9. 저장소마다 볼 사람을 나눠서, 맡은 것만 보이게 했나? [32장](/study/security/32-capstone)
10. 직원의 메일 주소가 이미 샌 목록에 있는지 보았나? [6장](/study/security/06-stolen-credentials)

## 로그인 화면과 운영 화면

로그인을 맡은 개발자와 운영을 맡은 사람이 해마다 한 번 함께 본다. 두 화면을 고치는 날에도 편다.

1. 운영 화면을 회사 망에서만 열리게 했나? 휴대폰의 와이파이를 끄고 열어 보면 안다. [9장](/study/security/09-broken-access-control)
2. 운영 화면에 비밀번호만으로는 들어가지 못하게 했나? [7장](/study/security/07-mfa-bypass-passkey)
3. 자료를 한꺼번에 내려받기 전에 로그인을 다시 묻나? [7장](/study/security/07-mfa-bypass-passkey)
4. 새 Passkey를 등록하거나 지울 때도 Passkey를 다시 묻나? [7장](/study/security/07-mfa-bypass-passkey)
5. 걸려 온 전화로 계정을 풀어 주지 않고, 등록된 번호로 다시 거나? [5장](/study/security/05-social-engineering)
6. 새 비밀번호를 적어 주는 칸을 없애고, 재설정 링크만 보내나? [5장](/study/security/05-social-engineering)
7. 여러 고객의 자료를 여는 화면이 왜 열었는지를 남기나? [3장](/study/security/03-who-and-why)
8. 이미 샌 비밀번호를 가입할 때와 로그인할 때 거절하나? [6장](/study/security/06-stolen-credentials)
9. 로그인 실패를 계정, 주소, 전체로 나눠 세나? [6장](/study/security/06-stolen-credentials)
10. 비밀번호를 Argon2id로 저장하고, 권고한 값을 직접 적었나? [4장](/study/security/04-hash-encryption-signature)

## 저장소와 빌드

배포를 맡은 개발자가 석 달에 한 번 본다. 워크플로 파일을 고치는 날에는 4번부터 9번까지 다시 본다.

1. 지난 커밋까지 훑어서 나온 비밀값을 모두 끊었나? [8장](/study/security/08-secrets-and-leftover-access)의 명령으로 훑는다.
2. 비밀값 검사가 커밋하기 전과 CI에서 모두 도나? [8장](/study/security/08-secrets-and-leftover-access)
3. 오래 사는 접속키 없이 배포하나? [13장](/study/security/13-ci-cd)
4. 배포 역할을 우리 저장소의 `main`에만 내주게 좁혔나? [13장](/study/security/13-ci-cd)
5. 빌드에 맡긴 비밀값을 `main`에서 온 작업만 받게 했나? [32장](/study/security/32-capstone)
6. `main`에는 다른 사람이 리뷰한 코드만 들어오나? [13장](/study/security/13-ci-cd)
7. 워크플로마다 `permissions`를 적었나? [13장](/study/security/13-ci-cd)
8. 점검 도구와 바깥 사람의 코드가 도는 작업에서 비밀값을 뺐나? [13장](/study/security/13-ci-cd)
9. 액션을 잠금 파일이나 커밋 해시로 고정했나? [13장](/study/security/13-ci-cd)
10. 시험 자료에서 실제 사람의 이름과 전화번호를 뺐나? [32장](/study/security/32-capstone)

## 가져다 쓰는 코드

배포를 맡은 개발자가 달마다, 묵혀 둔 새 판을 올리는 날에 함께 본다.

1. "열려 있고 악용 중이면 사흘"을 팀 문서에 적었나? [11장](/study/security/11-late-patch)
2. 알려진 취약점을 찾는 점검이 밤마다 도나? [11장](/study/security/11-late-patch)
3. 쓰는 의존성이 악성으로 신고되면 알려 주는 기능을 켰나? [12장](/study/security/12-dependency-supply-chain)
4. 새 판을 사흘 묵히게 하고, 방금 나온 판으로 정말 걸리는지 보았나? [12장](/study/security/12-dependency-supply-chain)
5. 빌드가 잠금 파일에 적힌 판을 그대로 받나? [12장](/study/security/12-dependency-supply-chain)
6. 의존성의 설치 스크립트가 저절로 돌지 않게 막았나? [12장](/study/security/12-dependency-supply-chain)
7. 배포할 때마다 의존성 목록을 파일로 남기나? [11장](/study/security/11-late-patch)
8. 지금 배포된 이미지에 든 JDK의 판을 답할 수 있나? [11장](/study/security/11-late-patch)의 명령으로 본다.
9. 임시로 막아 둔 취약점마다 걷어 낼 날을 적었나? [11장](/study/security/11-late-patch)
10. 편집기에서 쓰지 않는 확장을 지웠나? [12장](/study/security/12-dependency-supply-chain)의 명령으로 뽑는다.

## 앱의 코드

기능을 만드는 개발자가 새 기능을 내놓기 전에 본다. 이미 있는 코드라면 2번과 3번부터 훑는다.

1. 짓기 전에 그림 한 장을 그리고 네 물음을 던졌나? [30장](/study/security/30-secure-by-design)
2. 번호를 받는 주소마다 다른 사람의 토큰으로 불러 보는 시험이 있나? [9장](/study/security/09-broken-access-control)
3. 주인을 묻지 않고 번호로만 꺼내는 자리를 없앴나? [9장](/study/security/09-broken-access-control)의 명령으로 찾는다.
4. 규칙에 적지 않은 주소를 닫아 두었나? [9장](/study/security/09-broken-access-control)
5. 응답에 보여 줄 칸만 따로 적었나? [9장](/study/security/09-broken-access-control)
6. 질의와 화면에 남이 적은 글을 이어 붙인 자리를 없앴나? [10장](/study/security/10-injection-rce)의 명령으로 찾는다.
7. 올린 파일의 속을 확인하고, 실행되지 않는 곳에 두나? [10장](/study/security/10-injection-rce)
8. 사용자가 준 주소를 여는 코드에 접속 직전의 필터를 걸었나? [15장](/study/security/15-ssrf)
9. 권한 확인에 실패하면 닫히게 했나? 열어 주는 자리는 [30장](/study/security/30-secure-by-design)의 명령으로 찾는다.
10. 점검에서 나온 문제마다 맡은 사람, 고칠 날, 닫는 조건을 적었나? [30장](/study/security/30-secure-by-design)

## 클라우드

배포를 맡은 개발자가 석 달에 한 번 본다. 앞의 넷은 한 번 해 두면 되는 것이라, 그다음부터는 풀린 것이 없는지만 본다.

1. 루트의 접속키를 지우고 다중 인증을 걸었나? [14장](/study/security/14-cloud-misconfiguration)
2. 계정 전체에 S3 공개 차단의 네 칸을 모두 켰나? [14장](/study/security/14-cloud-misconfiguration)
3. GuardDuty를 모든 리전에 켜고, 가짜 탐지가 메일로 오는 것을 보았나? [14장](/study/security/14-cloud-misconfiguration)
4. 서버가 IMDSv2만 받게 했나? 아직 아닌 서버는 [15장](/study/security/15-ssrf)의 명령으로 찾는다.
5. 운영 데이터베이스에 지우기 보호를 걸고 자동 백업을 켰나? [25장](/study/security/25-no-attacker)의 명령으로 본다.
6. 배포 역할에서 관리자 권한과 역할을 만드는 권한을 뺐나? [14장](/study/security/14-cloud-misconfiguration)
7. 운영 계정과 개발 계정을 나눴나? [14장](/study/security/14-cloud-misconfiguration)
8. 역할 만들기, 기록 끄기, 조직에서 나가기를 계정 바깥의 울타리(SCP)로 막았나? [14장](/study/security/14-cloud-misconfiguration)
9. 요금이 예산을 넘을 것 같으면 메일이 오게 했나? [14장](/study/security/14-cloud-misconfiguration)
10. 밖으로 내주는 링크를 파일 하나, 읽기, 짧은 시간으로 좁혔나? [14장](/study/security/14-cloud-misconfiguration)

## 서버와 데이터베이스

배포를 맡은 개발자가 석 달에 한 번 본다. 서버를 새로 만든 날에는 1번의 목록에 한 줄을 더한다.

1. 인터넷에서 닿는 서버와 주소마다 챙기는 사람의 이름을 적었나? [11장](/study/security/11-late-patch)
2. 챙길 사람이 없는 서버를 인터넷에서 떼어 놓았나? [29장](/study/security/29-korean-incidents)
3. 서버와 노트북에 적힌 열쇠를 찾아 치웠나? [17장](/study/security/17-lateral-movement)의 명령으로 찾는다.
4. 서버에 들어가는 문을 하나로 모으고 22번 포트를 닫았나? [17장](/study/security/17-lateral-movement)
5. 데이터베이스에는 그것을 쓰는 프로그램과 작업용 서버만 닿나? [17장](/study/security/17-lateral-movement)
6. 데이터베이스와 작업용 서버에서 밖으로 나가는 길을 줄였나? [17장](/study/security/17-lateral-movement)
7. 프로그램마다 데이터베이스 계정을 따로 두었나? [1장](/study/security/01-what-security-protects)의 명령으로 본다.
8. 앱의 계정에서 테이블을 만들고 지우는 권한을 뺐나? [10장](/study/security/10-injection-rce)
9. 밖에 나가 있는 기기마다 인증서가 달라서, 잃어버린 하나만 끊을 수 있나? [29장](/study/security/29-korean-incidents)
10. 그 인증서의 기한을 짧게 두고, 기한이 끝난 기기가 돌아올 길을 만들었나? [29장](/study/security/29-korean-incidents)

## 컨테이너

배포를 맡은 개발자가 석 달에 한 번 본다. 앞의 여덟은 쿠버네티스를 쓰는 팀의 것이다. 컨테이너만 쓴다면 9번만 답한다.

1. 쿠버네티스의 관리 화면을 인터넷에서 닫고, 안에서도 로그인을 묻게 했나? [16장](/study/security/16-container-kubernetes)
2. 은퇴한 ingress-nginx를 치웠나? [16장](/study/security/16-container-kubernetes)의 명령으로 찾는다.
3. 앱의 이름공간에 Pod Security 경고를 켜고, 나온 것을 고쳤나? [16장](/study/security/16-container-kubernetes)
4. 특권이 꼭 필요한 파드를 다른 이름공간에 모았나? [16장](/study/security/16-container-kubernetes)
5. 파드에서 쓰지 않는 서비스 계정의 토큰을 뺐나? [16장](/study/security/16-container-kubernetes)
6. 파드가 노드의 역할을 빌리지 못하게 막았나? [16장](/study/security/16-container-kubernetes)
7. 파드마다 오갈 곳을 적고, 그 규칙이 우리 클러스터에서 정말 걸리는지 보았나? [16장](/study/security/16-container-kubernetes)
8. 노드를 새 이미지로 바꾸는 날을 정했나? [16장](/study/security/16-container-kubernetes)
9. 이미지의 층에 비밀번호가 남지 않게 빌드하나? [13장](/study/security/13-ci-cd)

## AI 도구를 쓸 때

코드를 쓰는 사람이 저마다 답한다. 도구를 새로 들이거나 도구가 크게 바뀐 날에 편다.

1. 회사 일을 회사 계정으로 하나? [22장](/study/security/22-ai-data-leak)
2. 허락한 도구와 넣어도 되는 것을 표 하나에 적었나? [22장](/study/security/22-ai-data-leak)
3. 에이전트가 일하는 자리에서 운영에 닿는 열쇠를 치웠나? [25장](/study/security/25-no-attacker)
4. 샌드박스를 켜고, 나갈 곳을 패키지 저장소로 좁혔나? [23장](/study/security/23-ai-agents)
5. 모르는 저장소는 열쇠가 없는 컨테이너에서 여나? [24장](/study/security/24-mcp-skills-config)
6. 이슈나 PR의 글을 읽는 AI 작업에서 셸과 쓰기 권한을 뗐나? [21장](/study/security/21-prompt-injection)의 명령으로 찾는다.
7. MCP 서버와 스킬을 만든 곳의 문서에서 찾아 받고, 판을 고정했나? [24장](/study/security/24-mcp-skills-config)
8. 도구가 저절로 읽는 설정 파일과 거기서 부르는 스크립트도 승인을 받아야 바뀌나? [24장](/study/security/24-mcp-skills-config)
9. 로그를 붙여 넣기 전에 비밀값 검사를 거치나? [22장](/study/security/22-ai-data-leak)의 명령으로 본다.
10. 위험한 명령을 막는 훅을 일부러 죽여, 그때도 막는지 보았나? [23장](/study/security/23-ai-agents)

## 우리가 만든 AI 기능

기능을 맡은 개발자가 내놓기 전에, 그리고 모델이나 도구를 바꿀 때마다 본다. 모델을 들이는 날에는 [26장](/study/security/26-model-supply-chain) 6절의 열두 물음도 함께 편다.

1. AI를 돌리는 서버를 인터넷에서 닫고, 로그인을 걸고, 고친 판으로 올렸나? [20장](/study/security/20-llm-app-basics)
2. 비공개 자료, 남이 쓴 글, 밖으로 나가는 길이 한 번의 일에 모이지 않게 했나? [21장](/study/security/21-prompt-injection)
3. 도구가 비서의 것이 아니라 묻는 사람의 토큰으로 움직이나? [23장](/study/security/23-ai-agents)
4. 모델이 채우는 칸에서 사용자와 고객의 번호를 뺐나? [23장](/study/security/23-ai-agents)
5. 되돌릴 수 없는 일과 밖으로 알리는 일은 사람이 누르나? [23장](/study/security/23-ai-agents)
6. 찾는 질의 안에 묻는 사람을 넣었나? [22장](/study/security/22-ai-data-leak)
7. 답에 든 그림은 그리지 않고, 링크는 허락한 것만 남기나? [21장](/study/security/21-prompt-injection)
8. 시스템 지시를 손님이 읽어도 괜찮은 글로만 채웠나? [20장](/study/security/20-llm-app-basics)
9. 대화 기록을 가려서 저장하고, 지우는 날을 정했나? [22장](/study/security/22-ai-data-leak)
10. 모델 키마다 용도와 한도를 적고, 쓰임을 모르는 키를 끊었나? [26장](/study/security/26-model-supply-chain)

## 알림과 기록

당번과 운영을 맡은 사람이 달마다, 지난달에 울린 것을 솎는 날에 함께 본다.

1. AWS의 활동 기록이 모든 리전에서, 운영 계정 밖에, 1년 넘게 쌓이나? 쌓고 있는지는 [27장](/study/security/27-detection)의 명령으로 본다.
2. 자료를 열어 줄 때마다 누가 누구의 것을 어디에서 열었는지 남나? [27장](/study/security/27-detection)
3. 로그에서 비밀번호와 토큰을 뺐나? [27장](/study/security/27-detection)
4. 밤에 울리는 것을 열 가지 안으로 줄였나? [27장](/study/security/27-detection)
5. 알림마다 울리면 처음 볼 것을 적었나? [27장](/study/security/27-detection)
6. 알람을 일부러 울려, 당번의 전화가 몇 분 만에 울리는지 쟀나? [27장](/study/security/27-detection)의 명령으로 울린다.
7. 프로그램이 쓰는 키가 낯선 곳에서 쓰이면 울리나? [27장](/study/security/27-detection)
8. 지난달에 울린 것을 펴 놓고, 볼 필요가 없던 것을 솎았나? [27장](/study/security/27-detection)
9. 서버와 자원마다 주인과 하는 일을 적었나? [27장](/study/security/27-detection)
10. 미끼를 놓고, 놓은 자리와 날짜를 팀이 모두 알게 했나? [27장](/study/security/27-detection)

## 백업

배포를 맡은 개발자가 석 달에 한 번, 빈 계정에서 되살려 보는 날에 본다.

1. 사본 한 벌이 운영 계정의 관리자도 지울 수 없는 다른 계정에 있나? [19장](/study/security/19-ransomware)
2. 지난 석 달 안에 빈 계정에서 서비스까지 띄워 보았나? [19장](/study/security/19-ransomware)
3. 그때 걸린 시간과 잃은 기록을 적어 두었나? [19장](/study/security/19-ransomware)
4. 가장 새 사본이 하루를 넘기면 알림이 오나? [19장](/study/security/19-ransomware)
5. 잠금을 풀거나 사본을 지우려는 요청에도 알림이 오나? [19장](/study/security/19-ransomware)
6. 사본을 여는 암호화 열쇠를 백업 계정에 따로 두었나? [19장](/study/security/19-ransomware)
7. 공격자가 들어오기 전으로 돌아갈 만큼 사본을 오래 두나? [19장](/study/security/19-ransomware)
8. 운영 계정에만 있는 비밀값, 이미지, 도메인 설정을 적어 두었나? [19장](/study/security/19-ransomware)
9. 앱에서 지운 것을 되돌릴 수 있는 기간을 정했나? [25장](/study/security/25-no-attacker)

## 사고가 나기 전에

운영을 맡은 사람이 석 달에 한 번, 대응 계획을 다시 보는 날에 편다. 10번의 파일은 해마다 고친다.

1. 그날 정하는 사람과, 닿지 않을 때의 다음 사람을 정했나? [28장](/study/security/28-incident-response)
2. 조사를 맡길 회사까지, 전화할 곳을 종이에 적어 두었나? [28장](/study/security/28-incident-response)
3. 회사 계정을 쓰지 않는 단체방에 지금 일하는 사람이 모두 들어 있나? [28장](/study/security/28-incident-response)
4. 기관에 신고할 사람을 두 명 정하고, 이용자에게 보낼 글의 초안을 만들었나? [31장](/study/security/31-law-and-standards)
5. 지어낸 사고 하나로 30분짜리 말 연습을 해 보았나? [28장](/study/security/28-incident-response)
6. 비밀값마다 쓰는 곳과 바꾸면 멈추는 것을 적었나? [28장](/study/security/28-incident-response)
7. 개발 환경에서 비밀값을 모두 바꿔 보고 걸린 시간을 쟀나? [28장](/study/security/28-incident-response)
8. 서버를 켜 둔 채 망에서 떼는 법을 여러 사람이 해 보았나? [28장](/study/security/28-incident-response)
9. 로그마다 며칠 뒤에 지워지는지 적어 두었나? [28장](/study/security/28-incident-response)의 명령으로 뽑는다.
10. `security.txt`를 올리고, 온 제보를 볼 사람을 정했나? [30장](/study/security/30-secure-by-design)

## 사고가 난 날

그날 정하는 사람이 편다. 앞의 일곱은 처음 한 시간에 할 일이니 위에서부터 차례로 본다.

1. 사고로 열고, 시각과 본 것을 적었나? [28장](/study/security/28-incident-response)
2. 정하는 사람을 한 명 세웠나? [28장](/study/security/28-incident-response)
3. 회사 메일과 메신저가 아닌 곳에 모였나? [28장](/study/security/28-incident-response)
4. 자료가 지금도 나가고 있는지 보고, 나가고 있으면 그 길을 끊었나? [28장](/study/security/28-incident-response)
5. 샌 것이 분명한 열쇠를 사본을 기다리지 않고 끊었나? [28장](/study/security/28-incident-response)
6. 서버를 끄지도, 지우지도, 새로 설치하지도 않고 두었나? [28장](/study/security/28-incident-response)
7. 로그의 자동 삭제를 멈추고, 지금 도는 것을 적고, 서버를 켜 둔 채 망에서 떼고, 디스크의 사본을 떴나? [28장](/study/security/28-incident-response)
8. 같은 곳에 있던 열쇠까지 모두 바꾸고, 옛 값이 거절되는 것을 보았나? [8장](/study/security/08-secrets-and-leftover-access)
9. 안 때부터 24시간 안에 침해사고를 신고했나? [31장](/study/security/31-law-and-standards)
10. 개인정보가 샜다면 72시간 안에 신고하고 이용자에게 알렸나? 두 시간 이상 멈춘 침해사고도 이용자에게 알린다. [31장](/study/security/31-law-and-standards)

두 기한은 2026년 12월 22일에 확인한 것이다. 어떤 일이 신고할 일인지는 [31장](/study/security/31-law-and-standards)의 표로 가리고, 법이 그사이 바뀌지 않았는지도 함께 본다.

## 개인정보와 업체

대표와 운영을 맡은 사람이 해마다 한 번 본다. 업체와 계약하거나 끝내는 날에도 편다. 6번만은 석 달에 한 번이다.

1. 우리와 시스템이 이어진 회사를 모두 적고, 어디까지 닿는지 적었나? [3장](/study/security/03-who-and-why)
2. 붙어 있는 앱을 모두 적고, 붙인 사람과 까닭을 모르는 것을 끊었나? [18장](/study/security/18-saas-oauth)
3. 업체가 쓰는 AWS 역할을 업체의 역할 하나와 정해진 주소로 좁혔나? [18장](/study/security/18-saas-oauth)
4. 계약이 끝난 업체의 연결을 토큰을 내준 쪽에서 끊었나? [18장](/study/security/18-saas-oauth)
5. 업체의 인증 범위와 마지막 심사, 그 뒤의 사고를 물었나? [31장](/study/security/31-law-and-standards)
6. 고객이 맡긴 토큰을 한꺼번에 끊는 작업을 시험용 연결로 돌려 보았나? [18장](/study/security/18-saas-oauth)
7. 개인정보를 열어 본 기록을 1년 이상 두나? 2년을 두어야 하는 곳인지는 [31장](/study/security/31-law-and-standards)에서 가린다.
8. 탈퇴한 회원의 정보가 남는 자리를 모두 적고, 함께 지우나? [31장](/study/security/31-law-and-standards)
9. 암호화한 칸을 여는 열쇠를 자료와 다른 곳에 두었나? [4장](/study/security/04-hash-encryption-signature)
10. 생성형 AI가 답한다는 것을 미리 알리고, 결과물에도 표시하나? [31장](/study/security/31-law-and-standards)

## 모두 함께 볼 것

대표까지 모두 모여 해마다 한 번 본다. 앞의 묶음들이 놓친 것을 찾는 자리다.

1. 지도를 다시 그리고, 지킬 것마다 잃으면 어떻게 되는지 적었나? [1장](/study/security/01-what-security-protects)
2. 이상한 것을 올리는 채널이 있고, 누른 사람을 탓하지 않기로 했나? [5장](/study/security/05-social-engineering)
3. 보안의 여섯 갈래 가운데 통째로 빈 것이 없는지 보았나? [31장](/study/security/31-law-and-standards)
4. 지난 한 해에 바뀐 법을 확인했나? [31장](/study/security/31-law-and-standards)
5. 하지 않기로 한 일에 까닭과 다시 볼 때를 적었나? [32장](/study/security/32-capstone)
6. 계획을 처음부터 끝까지 읽는 사람을 한 명 정했나? [32장](/study/security/32-capstone)
