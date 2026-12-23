---
title: "클라우드 보안"
description: "클라우드에서 제공자가 지키는 것과 고객이 지키는 것을 가른다. 인스턴스 메타데이터와 감사 로그, 권한 정책(JSON), 저장소의 공개 설정을 읽고 점검 도구의 결과에서 먼저 고칠 것을 고른다."
date: 2026-12-22
tags: [정보보안기사, 시스템 보안, 클라우드, IaaS, 메타데이터, IAM, CSPM]
prev: /study/infosec-engineer/37-memory-attacks
next: /study/infosec-engineer/39-container-security
---

# 클라우드 보안

::: info 학습 목표
- IaaS, PaaS, SaaS에서 고객이 지켜야 할 것을 가를 수 있다.
- 인스턴스 메타데이터가 표적이 되는 까닭과 IMDSv2가 막는 것을 설명할 수 있다.
- 감사 로그 한 건에서 누가, 언제, 어디서, 무엇을 했는지 읽을 수 있다.
- 권한 정책(JSON)과 저장소의 공개 설정을 읽고 요청이 허용되는지 판단할 수 있다.
- 상황에 맞는 클라우드 보안 도구를 고르고, 점검 결과에서 먼저 고칠 것을 정할 수 있다.
:::

::: tip 시작하기 전에
[17장](/study/infosec-engineer/17-access-control-basics)의 최소 권한과 [35장](/study/infosec-engineer/35-logs)의 로그 읽기를 이어서 쓴다.
:::

농장 현장의 카메라와 준호의 휴대폰은 날마다 사진을 올린다. 한 해 치가 쌓이자 웹 서버 `web`의 디스크가 거의 찼다. 소라는 디스크를 더 사는 대신 사진만 클라우드로 옮기기로 했다. 아마존의 클라우드인 AWS의 화면에서 버튼을 몇 번 누르자 사진을 담을 저장소가 생겼고, 사진을 보여 줄 서버 `photo`도 5분 만에 떴다.

편해진 만큼 낯선 물음이 따라온다. 그 서버가 있는 건물의 문은 누가 잠그나. 운영체제의 패치는 누가 하나. 사진이 새면 누구의 잘못인가. 게다가 클라우드에서는 저장소를 온 세상에 여는 일도 버튼 하나로 된다. 그래서 이 장에는 공격자가 벽을 뚫는 이야기보다 우리가 문을 열어 두는 이야기가 많다. 누가 무엇을 지키는지 가르는 데서 시작해, 열린 문을 찾아 닫는 데까지 간다.

2027년 출제기준에서 크게 늘어난 주제이기도 하다. 지금까지는 살펴본 필기 스물한 회차에 세 문항, 실기 서른두 회차에 한 문항이 나왔고, 모두 서비스 모델이나 위협의 개념을 물었다. 새 기준은 메타데이터, 감사 로그, 구성 오류, 과도한 권한을 이름으로 적었다. 그래서 정책과 로그를 실제 모양으로 읽는 데 힘을 싣는다. 모양은 AWS의 공식 문서를 따랐다.

## 1. 서비스 모델과 책임 나누기

돈을 내고 남의 서버를 빌리는 일은 예전에도 있었다. 무엇이 더해져야 클라우드라고 부를까. 미국의 NIST는 [다섯 가지 특징](https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf)을 든다. 소라가 한 일에도 다섯이 모두 들어 있다.

- 주문형 셀프서비스(on-demand self-service): AWS의 직원과 통화하지 않고 화면에서 직접 저장소를 만들었다.
- 폭넓은 네트워크 접근(broad network access): 사무실 PC에서도 밭에 있는 휴대폰에서도 닿는다.
- 자원 풀링(resource pooling): 여러 고객이 같은 장비를 나눠 쓴다. 사진이 정확히 어느 디스크에 있는지는 알 수 없다.
- 신속한 탄력성(rapid elasticity): 사진이 몰리는 수확철에 늘렸다가 겨울에 줄인다.
- 측정 가능한 서비스(measured service): 쓴 만큼 재서 요금을 낸다.

### 어디까지 빌리나: IaaS, PaaS, SaaS

클라우드의 서비스 모델은 어디까지 빌리느냐로 나눈다. 서버와 저장소와 네트워크만 빌리고 그 위는 우리가 꾸리면 **IaaS**(Infrastructure as a Service, 서비스형 인프라)다. 소라가 띄운 `photo`가 여기에 든다. 빈 리눅스 한 대가 떴을 뿐이라 프로그램을 깔고 패치하는 일은 소라의 몫이다.

여기서 더 나아가 코드만 올리면 실행할 환경을 알아서 갖춰 주는 것이 **PaaS**(Platform as a Service, 서비스형 플랫폼)다. 완성된 프로그램을 브라우저로 쓰기만 하면 **SaaS**(Software as a Service, 서비스형 소프트웨어)라고 한다. 새싹농장이 쓰는 화상 회의와 전자 결재가 SaaS다. 보안 기능을 구독해 쓰는 SECaaS(Security as a Service)도 완성된 프로그램을 빌리는 셈이라, 필기에서는 SaaS의 한 갈래로 보았다.

이름이 헷갈리면 빌린 뒤에 우리 손에 남는 일이 무엇인지 보면 된다. 운영체제를 패치하고 있으면 IaaS, 코드만 올리면 PaaS, 계정과 설정 화면만 만지면 SaaS다.

### 빌려도 남는 책임

많이 빌릴수록 할 일은 줄지만 없어지지는 않는다. AWS는 이 경계를 [두 마디](https://aws.amazon.com/compliance/shared-responsibility-model/)로 가른다. 클라우드 자체의 보안(security of the cloud)은 제공자가 맡고, 클라우드 안에 둔 것의 보안(security in the cloud)은 고객이 맡는다. 이렇게 나눠 맡는 약속을 **공동 책임 모델**(shared responsibility model)이라고 한다. 경계선은 서비스 모델에 따라 움직인다.

![온프레미스, IaaS, PaaS, SaaS에서 자료부터 물리 서버까지 층마다 고객과 제공자 가운데 누가 맡는지 칠한 표](/images/study-infosec-engineer/38-responsibility-light.png)
![온프레미스, IaaS, PaaS, SaaS에서 자료부터 물리 서버까지 층마다 고객과 제공자 가운데 누가 맡는지 칠한 표](/images/study-infosec-engineer/38-responsibility-dark.png)

맨 왼쪽의 온프레미스(on-premises)는 새싹농장의 서버실처럼 우리 건물에 직접 둔 것이라 모든 칸이 고객의 몫이다. 오른쪽으로 갈수록 아래 칸부터 제공자에게 넘어간다. 건물과 물리 서버는 IaaS에서, 운영체제는 PaaS에서 넘어간다. 나눔이라고 적은 칸은 둘이 함께 맡는다. PaaS라면 올린 코드의 약점은 우리가, 그 코드를 돌려 주는 환경의 약점은 제공자가 고친다. SaaS라면 프로그램의 약점은 제공자가 고치고, 그 안의 설정과 접근 권한은 우리가 맡는다.

그런데 맨 윗줄은 끝까지 넘어가지 않는다. [자료와 설정과 계정](https://learn.microsoft.com/en-us/azure/security/fundamentals/shared-responsibility)은 어느 모델에서나 고객의 책임이다. SaaS를 쓰더라도 그만둔 직원의 계정을 지우고, 문서를 누구와 공유할지 정하는 일은 우리가 한다. 클라우드로 옮기면 보안은 제공자가 다 해 준다는 말이 틀린 까닭이다.

### 누구와 함께 쓰나: 배치 모델

클라우드는 누구와 함께 쓰느냐로도 나눈다. 이것을 배치 모델(deployment model)이라고 한다.

| 배치 모델 | 누가 쓰나 | 어디에 있나 |
|---|---|---|
| 사설(private) | 한 조직만 | 조직의 안이나 밖 |
| 커뮤니티(community) | 관심사가 같은 여러 조직 | 조직들의 안이나 밖 |
| 공용(public) | 누구나 | 제공자의 시설 |
| 하이브리드(hybrid) | 둘 이상을 이어 쓰는 조직 | 섞여 있음 |

사설 클라우드를 우리 건물 안의 클라우드라고 외우면 틀린다. 남의 데이터센터에 있고 남이 운영해도 쓰는 조직이 하나면 사설이다. 새싹농장이 쓰는 AWS는 공용 클라우드다. 서버실까지 사설 클라우드로 꾸며 둘을 이어 쓴다면 하이브리드가 된다.

### 맡기고, 나눠 쓰고, 흩어진다

빌려 쓰는 방식 자체에서 나오는 위협도 있다. 먼저 자료를 남의 시설에 맡긴다. 제공자 쪽의 사고나 내부자 때문에 자료가 샐 수 있고, 제공자가 멈추면 우리 서비스도 함께 멈춘다.

그 시설을 다른 고객과 나눠 쓰기도 한다. 장비 하나를 여러 고객이 쓰므로 사이의 칸막이가 깨지면 옆 고객의 자료가 보인다. 이 칸막이는 [39장](/study/infosec-engineer/39-container-security)에서 들여다본다.

게다가 자원이 여러 지역과 서비스에 흩어져 있고, 새것이 몇 분 만에 생긴다. 서버실에서는 모든 접속이 방화벽 하나를 지나게 하면 됐지만, 클라우드에서는 보안을 한곳에서 고르게 걸기가 더 어렵다.

관리 화면이 인터넷에 있다는 점도 다르다. 서버실의 서버를 끄려면 문을 열고 들어가야 했다. 클라우드에서는 관리자 계정 하나를 빼앗기면 어디서든 서버를 지우고 저장소를 열 수 있다. 그래서 모든 권한을 가진 루트 계정과 관리자 계정에는 [18장](/study/infosec-engineer/18-user-authentication)의 다중 인증부터 건다.

클라우드에 맡길 때 지킬 법은 [96장](/study/infosec-engineer/96-other-laws-ethics), 제공자가 받는 클라우드 보안 인증은 [90장](/study/infosec-engineer/90-management-certification)에서 다룬다.

## 2. 인스턴스 메타데이터와 감사 로그

클라우드에는 서버실에 없던 것이 둘 있다. 하나는 서버가 자기에 대해 묻는 창구이고, 다른 하나는 누가 무엇을 시켰는지 적는 장부다. 창구는 서버에 열쇠를 내주고, 장부는 그 열쇠로 한 일을 적는다.

### 서버가 자기에 대해 묻는 창구

클라우드에서 띄운 가상 서버 한 대를 인스턴스(instance)라고 한다. 인스턴스는 한 대씩 설치하지 않는다. 운영체제와 프로그램을 미리 담아 둔 틀에서 찍어 내는데, 이 틀을 이미지(image)라고 한다. 같은 틀에서 열 대를 찍으면 열 대가 모두 똑같으므로, 저마다 자기 번호와 주소를 알아낼 길이 있어야 한다. 그래서 서버 안에서만 닿는 주소를 하나 마련해 두고, 거기에 물으면 자기에 관한 값을 알려 준다. 이 값이 **인스턴스 메타데이터**(instance metadata)다. AWS의 서버는 `http://169.254.169.254`에 묻는다. 169.254로 시작하는 주소는 라우터를 넘지 못하는 주소(링크 로컬 주소)라서 인터넷에서는 이 창구를 부를 수 없다.

창구가 내주는 것 가운데 가장 값진 것은 열쇠다. `photo`가 저장소에서 사진을 꺼내려면 권한이 있어야 한다. 프로그램이 쓰는 아이디와 비밀번호인 액세스 키를 서버의 파일에 적어 두면, 파일이 새는 순간 키도 샌다. 그래서 서버에는 키 대신 **역할**(role)을 붙인다. [20장](/study/infosec-engineer/20-access-control-models)에서 본 권한의 묶음을 사람 대신 서버에 입히는 것이다. 역할이 붙은 서버는 창구에서 임시 자격 증명을 받아 쓴다. 시간이 지나면 못 쓰게 되고 [저절로 새것으로 바뀌는](https://docs.aws.amazon.com/AWSEC2/latest/UserGuide/instance-metadata-security-credentials.html) 키다. 적어 둘 키도, 바꾸러 다닐 키도 없다.

### 서버를 심부름꾼으로 쓰는 SSRF

밖에서 부를 수 없으니 안전할까. `photo`에는 다른 사이트의 사진 주소를 넣으면 가져와 저장해 주는 기능이 있다. 공격자가 사진 주소 대신 `http://169.254.169.254/`로 시작하는 주소를 넣으면, 서버는 시키는 대로 자기 창구에 묻고 받은 답을 화면에 돌려준다. 공격자는 문을 넘지 않았다. 안에 있는 서버를 심부름꾼으로 썼을 뿐이다. 이렇게 서버가 엉뚱한 곳에 대신 요청하게 만드는 공격을 SSRF(Server-Side Request Forgery, 서버측 요청 위조)라고 한다. 코드에서 막는 법은 [72장](/study/infosec-engineer/72-web-attacks)이 맡고, 여기서는 창구 쪽에서 막는 법을 본다.

![공격자가 사진 서버를 거쳐 메타데이터 창구에 물을 때 IMDSv1은 임시 자격 증명을 내주고 IMDSv2는 거절하는 흐름](/images/study-infosec-engineer/38-imds-ssrf-light.png)
![공격자가 사진 서버를 거쳐 메타데이터 창구에 물을 때 IMDSv1은 임시 자격 증명을 내주고 IMDSv2는 거절하는 흐름](/images/study-infosec-engineer/38-imds-ssrf-dark.png)

창구의 정식 이름은 인스턴스 메타데이터 서비스(Instance Metadata Service, IMDS)이고 방식이 둘이다. 옛 방식인 IMDSv1은 주소를 부르기만 하면 답한다. 그래서 그림의 2번에서 요청 한 번으로 열쇠가 나갔다. 새 방식인 IMDSv2는 두 걸음을 요구한다. 먼저 PUT 요청으로 토큰을 받고, 다음 요청의 헤더에 그 토큰을 붙여야 한다. 사진을 가져오는 기능은 GET만 보낼 줄 알아 첫걸음을 떼지 못하고, 7번에서 `401`로 거절된다.

그래서 서버의 프로그램이 새 방식으로 물을 때는 명령이 둘이다.

```bash
TOKEN=$(curl -s -X PUT "http://169.254.169.254/latest/api/token" \
  -H "X-aws-ec2-metadata-token-ttl-seconds: 300")
curl -s -H "X-aws-ec2-metadata-token: $TOKEN" \
  http://169.254.169.254/latest/meta-data/instance-id
```

첫 명령이 300초짜리 토큰을 받고, 둘째 명령이 그 토큰을 내밀어 자기 번호를 묻는다. 새 방식이 있어도 옛 방식까지 함께 받으면 공격자는 옛 방식으로 묻는다. 그래서 v2만 받게 서버마다 설정한다.

```bash
aws ec2 modify-instance-metadata-options \
  --instance-id i-0123456789abcdef0 \
  --http-tokens required \
  --http-put-response-hop-limit 1
```

`--http-tokens`가 `optional`이면 v1도 받고 `required`면 v2만 받는다. 홉 제한을 1로 두면 토큰이 담긴 응답은 네트워크를 한 번만 건널 수 있어, 서버 안에서 따로 네트워크를 쓰는 컨테이너까지는 가지 못한다. 두 방식은 묻는 법이 다르고, 그래서 막히는 공격도 다르다.

| 견줄 것 | IMDSv1 | IMDSv2 |
|---|---|---|
| 묻는 법 | GET 한 번 | PUT으로 토큰을 받고 GET |
| 토큰의 수명 | 토큰이 없음 | 1초에서 6시간 |
| 주소만 바꾸는 SSRF | 뚫림 | 막힘 |
| 이 방식만 받는 설정 | 없음 | `--http-tokens required` |

그래도 v2는 한 겹일 뿐이다. 공격자가 서버 안에서 코드를 실행하거나 요청의 메서드와 헤더까지 마음대로 정할 수 있으면, 정상 절차를 그대로 밟아 토큰을 받는다. 클라우드의 방화벽인 보안 그룹도 이 창구로 가는 길은 [거르지 않는다](https://docs.aws.amazon.com/vpc/latest/userguide/vpc-security-groups.html). 그러니 열쇠가 새도 할 수 있는 일이 적도록 역할의 권한을 줄여 두어야 한다. 서버를 띄울 때 넘기는 시작 스크립트(사용자 데이터)도 같은 창구로 읽히므로 비밀번호를 적지 않는다.

웹 서버의 접근 로그에서는 이 공격이 눈에 띈다.

```text
198.51.100.23 - - [09/Nov/2026:02:11:40 +0900] "GET /import?url=http://169.254.169.254/latest/meta-data/ HTTP/1.1" 200 312
```

사진 주소를 넣을 자리에 169.254.169.254를 적을 손님은 없다. 이 주소가 보이면 SSRF를 의심한다. 끝의 200은 서버가 정상으로 답했다는 뜻이므로, 자격 증명이 새어 나갔다고 보고 그것으로 한 일이 있는지 찾는다. 찾을 곳이 두 번째로 볼 장부다.

### 감사 로그 한 건 읽기

이틀 뒤 아침, 소라는 사진 저장소가 인터넷에 열려 있는 것을 알아챘다. 누가 열었을까. 클라우드에서는 서버를 띄우고 설정을 바꾸는 일이 모두 제공자의 API를 거친다. 화면에서 버튼을 눌러도 뒤에서는 API가 불린다. 그래서 API 호출만 적어 두면 누가 무엇을 시켰는지가 한곳에 남는다. 이 기록이 **감사 로그**(audit log)이고, AWS에서는 CloudTrail이라는 서비스가 남긴다. 소라가 찾은 한 건에서 필요한 칸만 남겼다.

```json
{
  "userIdentity": {
    "type": "IAMUser",
    "arn": "arn:aws:iam::111122223333:user/cam-upload",
    "accessKeyId": "AKIAIOSFODNN7EXAMPLE",
    "userName": "cam-upload"
  },
  "eventTime": "2026-11-10T18:04:11Z",
  "eventSource": "s3.amazonaws.com",
  "eventName": "DeleteBucketPublicAccessBlock",
  "awsRegion": "ap-northeast-2",
  "sourceIPAddress": "198.51.100.23",
  "userAgent": "aws-cli/2.31.0",
  "requestParameters": { "bucketName": "saessak-photos" },
  "responseElements": null,
  "readOnly": false
}
```

칸이 많아도 35장에서처럼 누가, 언제, 어디서, 무엇을 했는지만 찾으면 된다.

| 물음 | 볼 칸 | 이 기록의 값 |
|---|---|---|
| 누가 | `userIdentity` | 카메라용 계정 `cam-upload` |
| 언제 | `eventTime` | 18시 4분 11초(UTC) |
| 어디서 | `sourceIPAddress` | 198.51.100.23 |
| 무엇을 | `eventName` | 공개 차단을 지움 |
| 무엇에 | `requestParameters` | 저장소 `saessak-photos` |
| 됐나 | `errorCode` | 칸이 없으므로 성공 |

`eventTime` 끝의 Z는 세계 표준시(UTC)라는 표시다. 우리 시각은 아홉 시간을 더해 11월 11일 새벽 3시 4분이 된다. 실패한 호출에는 `errorCode` 칸이 생기고, 권한이 없어서였다면 `AccessDenied`라고 적힌다. 여기에는 그 칸이 없다. 저장소가 공개되지 않게 막아 주던 장치가 정말로 지워진 것이다.

이 한 건에서 어긋난 곳은 셋이다. `cam-upload`는 농장의 카메라가 사진을 올릴 때만 쓰는 계정이라 저장소의 설정을 바꿀 까닭이 없다. 농장의 장비가 인터넷으로 나가면 방화벽의 바깥 주소인 203.0.113.2로 바뀌어 찍혀야 하는데([44장](/study/infosec-engineer/44-ip-addressing)) 처음 보는 주소다. 시각도 카메라가 쉬는 새벽이다. 사진 서버의 역할과는 다른 길로, 카메라에 넣어 둔 액세스 키가 새어 나갔다고 봐야 한다.

그래서 소라는 그 키부터 껐다.

```bash
aws iam update-access-key --user-name cam-upload \
  --access-key-id AKIAIOSFODNN7EXAMPLE --status Inactive
```

그다음 저장소를 다시 닫고, 같은 키로 한 다른 일을 로그에서 모두 찾는다. 공격자가 그 사이에 새 키나 새 계정을 만들어 두었다면 이 키를 꺼도 다시 들어올 수 있기 때문이다.

### 로그를 남기고 지키기

이만큼 알아낸 것은 로그가 남아 있던 덕분이다. CloudTrail은 따로 켜지 않아도 설정을 바꾼 기록(관리 이벤트)을 [90일 동안](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/view-cloudtrail-events.html) 보여 준다. 그보다 오래된 일은 알 수 없다. 누가 어느 사진을 내려받았는지 같은 기록(데이터 이벤트)은 [따로 켜지 않으면](https://docs.aws.amazon.com/AmazonS3/latest/userguide/cloudtrail-logging-s3-info.html) 처음부터 남지 않는다. 그래서 네 가지를 챙긴다.

- 모든 리전(region, 데이터센터를 모아 둔 지역)에서 켜고 저장소에 오래 쌓는다. 쓰지 않는 리전에 몰래 띄운 서버까지 잡기 위해서다.
- 로그는 다른 계정의 저장소에 모은다. 이 계정을 빼앗겨도 로그는 지우지 못한다.
- 무결성 검증을 켠다. 한 시간마다 로그의 해시를 모은 파일에 [전자서명](https://docs.aws.amazon.com/awscloudtrail/latest/userguide/cloudtrail-log-file-validation-intro.html)을 해 두므로, 나중에 고치거나 지운 로그가 드러난다.
- 로그를 끄거나 문을 여는 호출에 알림을 건다.

알림은 다음 `eventName`부터 건다.

| `eventName` | 벌어진 일 |
|---|---|
| `StopLogging`, `DeleteTrail` | 감사 로그를 끄거나 지움 |
| `DeleteBucketPublicAccessBlock`, `PutBucketPolicy` | 저장소가 열렸을 수 있음 |
| `AuthorizeSecurityGroupIngress` | 서버로 들어오는 문을 엶 |
| `CreateAccessKey`, `AttachUserPolicy` | 새 키나 새 권한을 줌 |

첫 줄을 맨 앞에 둔 까닭이 있다. 로그가 꺼지면 그 뒤에 무슨 일이 있었는지 알 길이 없다.

## 3. 구성 오류와 과도한 권한

키가 샌 것은 첫째 잘못이다. 둘째 잘못은 그 키로 저장소의 설정까지 바꿀 수 있었다는 것이다. 사진만 올리면 되는 카메라에게 왜 그런 권한이 있었을까. 계정에 붙은 정책을 열어 보자.

### 권한 정책 읽기

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "CamUpload",
      "Effect": "Allow",
      "Action": "s3:*",
      "Resource": "*"
    }
  ]
}
```

AWS의 [권한 정책](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_elements.html)은 이런 JSON으로 적는다. `Statement` 안의 덩어리 하나가 규칙 하나다. `Effect`는 허용(Allow)인지 거부(Deny)인지, `Action`은 무엇을 하는지, `Resource`는 어디에 하는지를 적는다. 여럿이면 대괄호로 묶는다. `Sid`는 규칙에 붙인 이름표다. `Version`은 정책을 쓴 날이 아니라 문법의 판이라서 늘 이 날짜를 적는다.

`s3:*`는 저장소 서비스인 S3에서 할 수 있는 모든 일이고, `Resource`의 `*`는 모든 저장소다. 사진을 올리라고 만든 계정이 사진을 지우고, 다른 저장소를 뒤지고, 공개 설정을 바꿀 수도 있었다. 처음에 권한이 모자라 자꾸 거절되자 일단 다 열어 둔 것이 그대로 남은 것이다. 17장의 최소 권한대로라면 이렇게 줄인다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "CamUpload",
      "Effect": "Allow",
      "Action": "s3:PutObject",
      "Resource": "arn:aws:s3:::saessak-photos/cam/*"
    }
  ]
}
```

이제 이 계정은 `saessak-photos` 저장소의 `cam` 폴더에 파일을 넣는 일만 할 수 있다. 키가 다시 새더라도 저장소를 열지는 못한다. `arn:aws:s3:::`으로 시작하는 긴 이름은 ARN(Amazon Resource Name)이라고 하는데, AWS에 있는 것마다 붙는 고유한 이름이다.

정책을 훑을 때는 별표부터 찾는다. `Action`이나 `Resource`가 `*`뿐이거나 `s3:*`처럼 서비스 하나를 통째로 열었으면 꼭 필요한지 따진다.

### 허용과 거부가 부딪치면

한 사람에게 정책이 여러 개 붙는 일은 흔하다. 하나는 된다고 하고 하나는 안 된다고 하면 어떻게 될까. AWS는 [정해진 차례](https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_policies_evaluation-logic_policy-eval-denyallow.html)로 판단한다.

![요청이 오면 맞는 Deny가 있는지 먼저 보고, 없으면 맞는 Allow가 있는지 보아 허용과 두 가지 거부로 갈리는 순서도](/images/study-infosec-engineer/38-policy-order-light.png)
![요청이 오면 맞는 Deny가 있는지 먼저 보고, 없으면 맞는 Allow가 있는지 보아 허용과 두 가지 거부로 갈리는 순서도](/images/study-infosec-engineer/38-policy-order-dark.png)

아무 데도 적혀 있지 않은 요청은 거부된다. 이것이 **암묵적 거부**(implicit deny)이고, 2장의 안전한 기본값과 같은 생각이다. `Deny`라고 적어서 막은 것은 **명시적 거부**(explicit deny)라고 한다. 허용이 몇 개 있든 명시적 거부 하나가 이긴다.

준호의 계정에 붙은 정책으로 확인해 보자.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "ListPhotos",
      "Effect": "Allow",
      "Action": "s3:ListBucket",
      "Resource": "arn:aws:s3:::saessak-photos"
    },
    {
      "Sid": "ReadWithMfa",
      "Effect": "Allow",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::saessak-photos/*",
      "Condition": { "Bool": { "aws:MultiFactorAuthPresent": "true" } }
    },
    {
      "Sid": "NeverDelete",
      "Effect": "Deny",
      "Action": "s3:DeleteObject",
      "Resource": "arn:aws:s3:::saessak-photos/*"
    }
  ]
}
```

S3에서는 저장소 하나를 버킷(bucket)이라고 부른다. 목록 보기는 버킷에, 파일 읽기는 버킷 안의 것(`/*`)에 하는 일이라 `Resource`가 서로 다르다. 둘째 규칙의 `Condition`은 이 규칙이 통하는 조건이다. 다중 인증을 하고 들어온 때만 내려받을 수 있다는 뜻이다. 준호의 요청 넷을 넣어 보면 결과가 이렇게 갈린다.

| 준호의 요청 | 맞는 규칙 | 결과 |
|---|---|---|
| 사진 목록 보기 | `ListPhotos` | 허용 |
| 다중 인증 없이 내려받기 | 없음 | 암묵적 거부 |
| 새 사진 올리기 | 없음 | 암묵적 거부 |
| 사진 지우기 | `NeverDelete` | 명시적 거부 |

셋째와 넷째는 둘 다 거부지만 성질이 다르다. 누군가 준호에게 `s3:*`를 허용하는 정책을 하나 더 붙이면 셋째는 허용으로 바뀐다. 넷째는 그래도 막힌다. 절대로 일어나서는 안 되는 일을 `Deny`로 적어 두는 까닭이 여기에 있다.

### 저장소가 온 세상에 열리는 길

지금까지 본 정책은 사람이나 서버에 붙인 것이다. 버킷에도 정책을 붙일 수 있는데, 이때는 누구에게 허용하는지를 `Principal`에 적는다. 공격자는 공개를 막던 장치를 지운 다음 버킷에 이런 정책을 붙여 두었다.

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "PublicRead",
      "Effect": "Allow",
      "Principal": "*",
      "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::saessak-photos/*"
    }
  ]
}
```

`Principal`이 `*`면 누구나라는 뜻이다. AWS 계정이 없는 사람도 주소만 알면 사진을 모두 내려받는다. 이런 정책을 공격자만 쓰는 것은 아니다. 사진이 안 보인다는 말을 들은 담당자가 급히 붙였다가 잊어도 결과는 똑같다.

그래서 누가 어떤 정책을 붙이든 공개되지 않게 막는 장치가 따로 있다. 로그에서 지워졌던 S3의 [공개 차단](https://docs.aws.amazon.com/AmazonS3/latest/userguide/access-control-block-public-access.html)(Block Public Access)이 그것이고, 스위치 넷으로 되어 있다.

| 스위치 | 하는 일 | 이미 열린 것은 |
|---|---|---|
| `BlockPublicAcls` | 공개 ACL을 새로 못 붙이게 함 | 그대로 열림 |
| `IgnorePublicAcls` | 붙어 있는 공개 ACL을 무시함 | 닫힘 |
| `BlockPublicPolicy` | 공개 정책을 새로 못 붙이게 함 | 그대로 열림 |
| `RestrictPublicBuckets` | 우리 계정과 AWS 서비스만 쓰게 함 | 닫힘 |

여기서 ACL은 버킷이나 파일마다 누구에게 열지 적던 옛 방식이다. 앞의 둘은 ACL을, 뒤의 둘은 정책을 맡는다. 짝마다 하나는 새로 여는 것을 거절하고, 하나는 이미 열린 것을 닫는다. 그러니 넷을 모두 켜야 빈틈이 없다. 다만 공개 차단이 정책을 지워 주지는 않는다. 스위치를 끄면 남아 있던 정책이 다시 살아나므로 공개 정책도 함께 지운다.

버킷마다 켜면 하나쯤 빠뜨리기 쉬워서 계정 전체에 켜 둔다. 버킷 하나의 상태는 이렇게 확인하고, 네 값이 모두 `true`여야 한다.

```text
$ aws s3api get-public-access-block --bucket saessak-photos
{
    "PublicAccessBlockConfiguration": {
        "BlockPublicAcls": true,
        "IgnorePublicAcls": true,
        "BlockPublicPolicy": true,
        "RestrictPublicBuckets": true
    }
}
```

::: warning 교재와 지금이 다른 것
예전에는 화면이 아니라 명령이나 API로 만든 버킷은 공개 차단이 [꺼진 채로 생겨서](https://aws.amazon.com/blogs/aws/heads-up-amazon-s3-security-changes-are-coming-in-april-of-2023/) 만들 때마다 따로 켜야 했다. [2023년 4월부터](https://aws.amazon.com/about-aws/whats-new/2023/04/amazon-s3-security-best-practices-buckets-default/)는 어떻게 만들든 공개 차단이 켜지고 ACL이 꺼진 채로 만들어진다. 그 전에 만든 버킷은 바뀌지 않았고, 새 버킷도 누군가 차단을 끄면 열린다. 시험에서 점검 방법을 물으면 공개 차단의 네 설정과 버킷 정책의 `Principal`을 확인한다고 답한다.
:::

### 열어 둔 문을 점검 항목으로 모으기

카메라 계정의 `*`는 공격자가 뚫은 구멍이 아니라 우리가 열어 둔 문이었다. 담당자가 급히 붙였다가 잊은 공개 정책도 마찬가지다. 필요한 것보다 많은 일을 할 수 있게 둔 것이 과도한 권한이고, 저장소나 포트를 잘못 열어 둔 것처럼 설정이 틀린 것이 구성 오류(misconfiguration)다. 주요정보통신기반시설을 점검하는 [기준](https://www.law.go.kr/행정규칙/주요정보통신기반시설취약점분석평가기준)에도 2025년 12월에 클라우드 항목 열아홉 개(CA-01~19)가 새로 들어왔다. 흔히 열어 두는 문마다 맞는 항목이 있다.

| 열어 둔 문 | 흔한 모습 | 점검 항목 |
|---|---|---|
| 저장소 공개 | `Principal`이 `*` | CA-10 |
| 과도한 권한 | `Action`이나 `Resource`가 `*` | CA-01, 02, 05, 06 |
| 열린 포트 | 22번, 3389번이 `0.0.0.0/0` | CA-07, 09 |
| 다중 인증 없음 | 관리자가 비밀번호로만 로그인 | CA-03 |
| 기록 없음 | 감사 로그가 꺼짐 | CA-13~17 |
| 암호화와 백업 없음 | 저장한 자료가 평문 | CA-11, 12, 18 |

`0.0.0.0/0`은 모든 주소라는 뜻이다. 22번은 SSH, 3389번은 원격 데스크톱의 포트라서 아무에게나 열면 안 된다. 어느 포트를 누구에게 여는지 정하는 보안 그룹은 [65장](/study/infosec-engineer/65-software-defined-network)에서 규칙표로 읽는다. 열린 저장소와 넓은 권한 때문에 실제로 난 사고는 보안 스터디의 [클라우드의 열린 문](/study/security/14-cloud-misconfiguration)에 있다.

## 4. 클라우드 보안 도구

새싹농장의 버킷은 몇 개뿐이라 눈으로 볼 수 있다. 버킷이 수백 개이고 하루에도 여러 사람이 설정을 바꾸는 회사라면, 어제 맞던 설정이 오늘도 맞는지 사람이 따라갈 수 없다. 그래서 클라우드만 살피는 도구가 여럿 나왔다. 줄임말이 비슷하므로 무엇을 들여다보는지로 가른다.

- CSPM(Cloud Security Posture Management, 클라우드 보안 형상 관리): 클라우드의 설정이 기준에 맞는지 계속 살핀다.
- CWPP(Cloud Workload Protection Platform, 클라우드 워크로드 보호 플랫폼): 서버와 컨테이너처럼 돌고 있는 것을 지킨다.
- CASB(Cloud Access Security Broker, 클라우드 접근 보안 중개): 직원과 클라우드 사이의 길목에서 누가 무엇을 올리는지 본다.
- CIEM(Cloud Infrastructure Entitlement Management, 클라우드 인프라 권한 관리): 계정마다 권한이 지나치지 않은지 본다.
- CNAPP(Cloud-Native Application Protection Platform, 클라우드 네이티브 앱 보호 플랫폼): CSPM, CWPP, CIEM을 한 제품으로 묶은 것이다.

상황에 대어 보면 가르기 쉽다.

| 벌어진 일 | 알아채는 도구 |
|---|---|
| 버킷이 공개로 바뀌었다 | CSPM |
| 컨테이너 안에서 채굴 프로그램이 돈다 | CWPP |
| 직원이 회사가 모르는 서비스에 고객 명단을 올린다 | CASB |
| 석 달째 쓰지 않은 관리자 권한이 남아 있다 | CIEM |

CSPM과 CWPP가 헷갈리기 쉽다. 버킷이 열린 것은 설정이 틀린 것이라 CSPM이 찾는다. 설정에는 잘못이 없는 서버에 악성 프로그램이 들어와 도는 것은 CWPP가 찾는다. 셋째 줄처럼 회사가 모르는 사이에 직원이 쓰는 서비스를 섀도 IT(shadow IT)라고 하는데, 이것을 드러내는 것이 CASB의 일이다.

### ScoutSuite의 결과 읽기

계속 지켜보는 도구를 들이기 전에, 지금 상태가 어떤지부터 한 번 훑어볼 수 있다. 출제기준에 이름이 오른 [ScoutSuite](https://github.com/nccgroup/ScoutSuite)가 이 일을 한다. AWS, Azure, Google Cloud의 API로 설정을 모아 정해 둔 규칙과 견주고, 걸린 것을 HTML 보고서로 보여 준다. 서버를 찔러 보는 것이 아니라 설정을 읽기만 하므로 읽기 전용 권한이면 된다.

```bash
python scout.py aws --profile audit
```

`audit`은 읽기 권한만 준 점검용 계정의 이름이다. 보고서의 첫 화면에는 서비스마다 한 줄씩 나온다.

```text
Service       Resources   Rules   Findings   Checks
CloudTrail            1       9          2        9
EC2                   4      29          3       87
IAM                   9      37          2      118
S3                    3      18          4       54
```

EC2는 인스턴스를 빌려주는 서비스이고, IAM은 계정과 역할과 정책을 다루는 서비스의 이름이다. `Resources`는 찾은 자원의 수, `Rules`는 견준 규칙의 수, `Checks`는 견줘 본 횟수다. 볼 것은 `Findings`다. 규칙에 걸린 것의 수라서 0이 아니면 눌러 들어간다. S3를 누르면 걸린 규칙이 위험(Danger)과 주의(Warning)로 나뉘어 나오고, 하나를 펼치면 이런 카드가 열린다.

```text
[Danger] Get Actions Authorized to All Principals
  Description
    Allowing IAM actions to all principals is contrary to
    the principle of least privilege ...
  Bucket Policy Statements checked: 2
  Bucket Policy Statements flagged: 1
```

모든 사람에게 읽기(Get)를 허용한 버킷 정책이 두 규칙 가운데 하나 있다는 말이다. 3절에서 본 그 정책이다. 카드에는 설명과 함께 고치는 법(Remediation)과 맞춰 볼 기준의 번호(Compliance)가 붙기도 한다.

소라는 네 서비스에서 걸린 것을 추려 할 일을 적었다.

| 걸린 것 | 수준 | 할 일 |
|---|---|---|
| 버킷 정책이 모두에게 읽기 허용 | Danger | 정책을 지우고 공개 차단 켜기 |
| SSH 포트가 모두에게 열림 | Danger | 사무실 주소만 남기기 |
| 로그의 무결성 검증이 꺼짐 | Danger | 검증 켜기 |
| 90일 넘게 바꾸지 않은 액세스 키 | Danger | 새 키나 역할로 바꾸기 |
| 버킷의 접근 기록이 꺼짐 | Warning | 필요한 버킷부터 켜기 |

수준만 보고 차례를 정하지는 않는다. 같은 Danger라도 인터넷에서 바로 닿는 위의 둘이 먼저다. 거꾸로 사이트에 띄울 그림만 담은 버킷처럼 일부러 공개한 것도 있다. 그런 것은 뜻한 공개인지 확인하고 까닭을 적어 예외로 남긴다.

이 보고서는 한순간을 찍은 사진과 같다. 이튿날 누가 다시 열어도 알려 주지 않으므로, 계속 지켜보는 일은 CSPM이 맡는다. 게다가 ScoutSuite는 [2024년 5월의 판](https://github.com/nccgroup/ScoutSuite/releases) 뒤로 새로 나오지 않아, 그 뒤에 생긴 서비스의 설정은 놓칠 수 있다. 실무에서 새로 고른다면 꾸준히 고쳐지는 Prowler 같은 도구도 함께 본다. 시험에서는 클라우드 계정의 설정을 API로 모아 점검하는 도구라고 답하면 된다. 컨테이너 이미지를 보는 Trivy는 39장에서 다룬다.

::: tip 핵심 정리
- 어느 서비스 모델에서나 자료, 설정, 계정은 고객의 책임이다. 운영체제는 온프레미스와 IaaS에서만 고객이 맡는다.
- 사설 클라우드는 한 조직만 쓰는 클라우드다. 어디에 있는지는 상관없다.
- 인스턴스 메타데이터(169.254.169.254)는 서버의 역할에 임시 자격 증명을 준다. SSRF로 새지 않게 IMDSv2만 받고(`--http-tokens required`) 역할의 권한을 줄인다.
- 감사 로그는 `userIdentity`(누가), `eventTime`(언제, UTC), `sourceIPAddress`(어디서), `eventName`(무엇을)으로 읽는다. `errorCode`가 없으면 성공이다.
- 정책은 명시적 거부가 허용을 이기고, 적혀 있지 않으면 암묵적 거부다. `Principal`의 `*`는 누구나라는 뜻이다.
- S3 공개 차단은 네 스위치를 모두 켜고, 공개 정책도 지운다.
- CSPM은 설정, CWPP는 돌고 있는 것, CASB는 길목, CIEM은 권한을 본다. ScoutSuite는 계정의 설정을 한 번 훑는 점검 도구다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2019년 1회 필기
출판사가 원고 검색 프로그램을 클라우드에 올렸다. 직원은 코드만 올리고, 실행 환경을 갖추고 서버를 늘리는 일은 제공자가 한다. 오늘 이 서비스가 쓰는 운영체제에 심각한 취약점이 알려졌다. 서비스 모델과 운영체제를 고칠 쪽을 바르게 짝지은 것은?

1. IaaS, 출판사
2. PaaS, 제공자
3. PaaS, 출판사
4. SaaS, 제공자

답: 2

코드만 올리고 실행 환경은 받아 쓰므로 PaaS다. 운영체제는 PaaS부터 제공자가 맡는다.

3번은 모델만 맞았다. 출판사에 남는 것은 올린 코드와 그 설정, 자료, 계정이지 운영체제가 아니다. 가상 서버를 빌려 리눅스부터 직접 꾸렸다면 IaaS이고, 그때는 출판사가 고쳐야 한다. SaaS는 완성된 프로그램을 쓰기만 하는 것이라 코드를 올릴 일이 없다(1절).
:::

::: quiz 기출 2022년 1회 필기
병원이 예약 시스템을 공용 클라우드로 옮기기 전에 위험을 정리했다. **틀린** 것은?

1. 제공자의 시설에 장애가 나면 예약 시스템도 함께 멈출 수 있다
2. 다른 고객과 장비를 나눠 쓰므로 칸막이가 깨지면 자료가 샐 수 있다
3. 관리 화면이 인터넷에 있어 관리자 계정이 새면 피해가 커진다
4. 자원이 여러 곳에 흩어져 있어 보안을 고르게 걸기가 더 쉽다

답: 4

자원이 여러 지역과 서비스에 흩어져 있고 새것이 몇 분 만에 생기므로, 보안을 고르게 걸기는 오히려 어려워진다. 서버실에서는 모든 접속이 방화벽 하나를 지나게 할 수 있었다.

1번은 자료와 서비스를 맡기는 데서, 2번은 장비를 나눠 쓰는 데서 생기는 위협이다. 3번 때문에 루트 계정과 관리자 계정에는 다중 인증을 건다(1절).
:::

::: quiz 기출 2018년 2회 실기 단답형 3점
화물 회사가 클라우드에서 쓰는 것 셋이다. 빈칸에 들어갈 서비스 모델의 이름을 적어라.

- (ㄱ): 가상 서버와 디스크를 빌렸다. 운영체제의 보안 패치는 화물 회사가 한다.
- (ㄴ): 배송 조회 코드를 올리면 돌아갈 환경까지 제공자가 갖춰 준다. 운영체제도 제공자가 고친다.
- (ㄷ): 완성된 인사 관리 프로그램을 브라우저로 쓴다. 화물 회사는 계정과 공유 설정만 다룬다.

답: ㄱ = IaaS | Infrastructure as a Service | 서비스형 인프라 | 서비스형 인프라스트럭처 | 인프라형 서비스 / ㄴ = PaaS | Platform as a Service | 서비스형 플랫폼 | 플랫폼형 서비스 / ㄷ = SaaS | Software as a Service | 서비스형 소프트웨어 | 소프트웨어형 서비스

빌린 뒤에 회사의 손에 남는 일을 보고 가른다. 운영체제를 패치하고 있으면 IaaS, 코드만 올리면 PaaS, 계정과 설정만 만지면 SaaS다.

셋 모두에서 회사에 남는 일이 있다. 자료와 설정과 계정을 지키는 일은 SaaS를 쓰더라도 제공자에게 넘어가지 않는다(1절).
:::

### 예상 문제

::: quiz 예상 필기
은행 한 곳만 쓰려고 만든 클라우드가 있다. 장비는 통신사의 데이터센터에 있고 운영도 통신사가 한다. NIST의 정의로 볼 때 이 클라우드의 배치 모델은?

1. 사설 클라우드
2. 공용 클라우드
3. 커뮤니티 클라우드
4. 하이브리드 클라우드

답: 1

배치 모델은 누가 쓰느냐로 가른다. 쓰는 조직이 하나면 장비가 밖에 있고 남이 운영해도 사설 클라우드다.

통신사의 시설에 있다고 2번이 되지는 않는다. 공용이 되려면 누구나 쓸 수 있어야 한다. 관심사가 같은 여러 은행이 함께 쓴다면 3번, 은행의 사설 클라우드와 공용 클라우드를 이어 쓴다면 4번이다(1절).
:::

::: quiz 예상 필기
택배 회사의 배차 담당 계정에 붙은 정책이다. 이 계정에 다른 정책은 없다. 허용되는 요청은?

```json
{
  "Version": "2012-10-17",
  "Statement": [
    { "Effect": "Allow", "Action": "s3:*",
      "Resource": ["arn:aws:s3:::parcel-lists", "arn:aws:s3:::parcel-lists/*"] },
    { "Effect": "Deny", "Action": "s3:DeleteObject",
      "Resource": "arn:aws:s3:::parcel-lists/*" },
    { "Effect": "Deny", "Action": "s3:GetObject",
      "Resource": "arn:aws:s3:::parcel-lists/customers/*" }
  ]
}
```

1. `parcel-lists`에서 지난달 목록을 지운다
2. `parcel-lists`의 `customers` 폴더에서 명단을 내려받는다
3. `parcel-lists`에 오늘의 배송 목록을 올린다
4. 다른 버킷 `parcel-photos`에서 사진을 내려받는다

답: 3

올리기(`s3:PutObject`)는 첫 규칙의 `s3:*`에 들고, 막는 규칙이 없으므로 허용된다.

1번과 2번도 첫 규칙에는 맞지만 둘째와 셋째 규칙이 `Deny`로 막는다. 명시적 거부가 허용을 이긴다. 4번은 어느 규칙에도 `parcel-photos`가 없어 암묵적 거부가 된다. 결과는 같은 거부라도, 다른 정책으로 허용을 더했을 때 풀리는 것은 4번뿐이다(3절).
:::

::: quiz 예상 필기
여행사의 웹 서버는 사용자가 적은 주소를 대신 열어 미리 보기 그림을 만든다. 접근 로그에 다음 줄이 남았다. 서버의 역할이 받은 임시 자격 증명이 이 길로 새는 것을 막는 설정은?

```text
198.51.100.88 - - [14/Dec/2026:01:20:07 +0900] "GET /preview?url=http://169.254.169.254/latest/meta-data/iam/ HTTP/1.1" 200 41
```

1. 보안 그룹의 아웃바운드에서 169.254.169.254를 뺀다
2. 감사 로그를 모든 리전에서 켠다
3. 인스턴스의 `--http-tokens`를 `optional`로 둔다
4. 인스턴스의 `--http-tokens`를 `required`로 바꾼다

답: 4

공격자가 서버에게 메타데이터 주소를 대신 열게 한 SSRF다. `required`로 바꾸면 IMDSv2만 받으므로, PUT으로 토큰을 받지 못하는 이 요청은 `401`로 거절된다.

1번이 그럴듯하지만 보안 그룹은 메타데이터로 가는 길을 거르지 않는다. 2번은 훔친 자격 증명으로 한 일을 나중에 찾는 데 쓰일 뿐 새는 것을 막지 못한다. 3번은 IMDSv1도 함께 받겠다는 뜻이라 지금과 달라지는 것이 없다(2절).
:::

::: quiz 예상 필기
박물관의 버킷에는 작년부터 `Principal`이 `*`인 정책이 붙어 있어 누구나 파일을 내려받는다. 담당자가 이 버킷의 공개 차단을 다음과 같이 바꿨다. 어떻게 되는가?

```text
BlockPublicAcls        true
IgnorePublicAcls       true
BlockPublicPolicy      true
RestrictPublicBuckets  false
```

1. 붙어 있던 정책이 그대로 살아 있어 누구나 계속 내려받는다
2. 붙어 있던 정책이 지워져 아무도 내려받지 못한다
3. 붙어 있던 정책은 남지만 우리 계정만 내려받을 수 있다
4. 새 공개 정책은 붙일 수 있지만 옛 정책은 막힌다

답: 1

이미 붙은 공개 정책을 닫는 스위치는 `RestrictPublicBuckets`인데 꺼져 있다. `BlockPublicPolicy`는 앞으로 새로 붙이는 것만 거절한다.

3번은 `RestrictPublicBuckets`까지 켰을 때의 모습이다. 공개 차단은 정책을 지워 주지 않으므로 2번도 아니다. 네 스위치를 모두 켜고 공개 정책까지 지워야 끝난다(3절).
:::

::: quiz 예상 필기
화물 회사의 보안 담당이 바라는 일과 알맞은 도구를 **잘못** 짝지은 것은?

1. 밤사이 공개로 바뀐 저장소를 바로 알고 싶다: CSPM
2. 직원이 허락 없이 쓰는 파일 공유 서비스를 찾고 싶다: CASB
3. 돌고 있는 서버에 들어온 악성 프로그램을 잡고 싶다: CIEM
4. 지금 계정의 설정을 한 번 훑어 보고서로 받고 싶다: ScoutSuite

답: 3

돌고 있는 서버와 컨테이너를 지키는 것은 CWPP다. CIEM은 쓰지 않는 관리자 권한처럼 지나친 권한을 찾는다.

1번과 4번은 둘 다 설정을 보지만, CSPM은 계속 지켜보고 ScoutSuite는 돌린 때의 상태를 한 번 찍는다. 2번의 섀도 IT는 직원과 클라우드 사이의 길목을 보는 CASB가 찾아낸다(4절).
:::

::: quiz 예상 실기 단답형 3점
AWS의 감사 로그에서 뽑은 한 건이다. 이 호출은 우리 시각으로 12월 (ㄱ)일 새벽 (ㄴ)시에 있었다. 권한이 없어 실패했다면 (ㄷ) 칸에 `AccessDenied`가 남았을 것이다. 빈칸을 채워라.

```json
{
  "userIdentity": { "type": "IAMUser", "userName": "backup-bot" },
  "eventTime": "2026-12-07T17:00:32Z",
  "eventSource": "cloudtrail.amazonaws.com",
  "eventName": "StopLogging",
  "sourceIPAddress": "198.51.100.23"
}
```

답: ㄱ = 8 | 8일 / ㄴ = 2 | 02 | 2시 / ㄷ = errorCode

`eventTime` 끝의 Z는 UTC다. 17시에 아홉 시간을 더하면 26시, 곧 이튿날인 8일 새벽 2시다. 날짜까지 넘어가는 것을 빠뜨리기 쉽다.

실패한 호출에는 `errorCode`와 `errorMessage`가 붙는다. 여기에는 없으니 감사 로그가 정말로 꺼졌다. 로그부터 다시 켜고 `backup-bot`의 키를 끈 다음, 꺼지기 전에 그 키로 한 일을 찾는다(2절).
:::

::: quiz 예상 실기 서술형 12점
클라우드에서 도는 문서 변환 서버는 사용자가 적은 주소의 파일을 대신 내려받는다. 공격자가 이 기능으로 서버에 붙은 역할의 임시 자격 증명을 빼냈다. 물음에 답하라.

1. 이 공격의 이름을 쓰고, 인터넷에서 닿지 못하는 메타데이터의 값이 어떻게 새어 나갔는지 쓰라.
2. IMDSv2만 받게 했다면 막을 수 있었던 까닭을 쓰라.
3. 자격 증명이 새더라도 피해를 줄이는 방법 두 가지를 까닭과 함께 쓰라.

답: 서술

1. SSRF(Server-Side Request Forgery, 서버측 요청 위조)다. 공격자가 파일 주소 자리에 메타데이터의 주소(169.254.169.254)를 넣자, 그 주소에 닿을 수 있는 서버가 대신 요청해 받은 값을 공격자에게 돌려주었다.
2. IMDSv2는 PUT 요청으로 토큰을 먼저 받고 그 토큰을 헤더에 붙여야 답한다. 주소만 바꿀 수 있는 SSRF는 GET만 보내므로 토큰을 받지 못해 거절된다.
3. 역할의 권한을 그 서버가 쓰는 저장소와 동작으로 줄인다. 훔친 자격 증명으로 할 수 있는 일이 적어진다. / 감사 로그를 켜고 알림을 건다. 낯선 주소에서 자격 증명이 쓰이면 빨리 알아채고 끊을 수 있다.

채점 기준(4점씩)

- 1번: SSRF라는 이름과, 서버가 대신 요청해 답을 돌려주었다는 과정을 썼다. 이름만 쓰면 2점이다.
- 2번: 토큰을 먼저 받아야 한다는 것과, 주소만 바꾸는 공격은 그 요청을 만들지 못한다는 까닭을 썼다. 토큰이 필요하다고만 쓰면 2점이다.
- 3번: 피해를 줄이는 방법 두 가지를 까닭과 함께 썼다. 하나만 쓰거나 까닭이 없으면 2점이다.

3번에 IMDSv2를 다시 쓰면 점수가 없다. 새는 것을 막는 방법이지 새고 난 뒤의 피해를 줄이는 방법이 아니다.
:::

::: quiz 예상 실기 실무형 16점
꽃집 체인의 클라우드 계정에서 뽑은 자료다. 본사에서 나간 접속은 모두 198.51.100.150으로 찍힌다. `order-bot`은 `flower-orders` 버킷의 `new` 폴더에 주문서를 올리는 일만 한다.

```text
[계정 order-bot에 붙은 정책]
"Effect": "Allow", "Action": "*", "Resource": "*"

[버킷 flower-orders에 붙은 정책]
"Effect": "Allow", "Principal": "*", "Action": "s3:GetObject",
"Resource": "arn:aws:s3:::flower-orders/*"

[버킷 flower-orders의 공개 차단]
BlockPublicAcls=false        IgnorePublicAcls=false
BlockPublicPolicy=false      RestrictPublicBuckets=false

[감사 로그. errorCode 칸은 없다]
userIdentity     order-bot
eventTime        2026-12-03T16:20:05Z
sourceIPAddress  198.51.100.23
eventName        CreateAccessKey
```

1. 감사 로그의 호출을 누가, 우리 시각으로 언제, 어디서, 무엇을 했는지 쓰고, 성공했는지 근거와 함께 쓰라.
2. `order-bot`에 붙은 정책의 문제를 쓰고, `Action`과 `Resource`를 고쳐 쓰라.
3. 버킷의 문제를 쓰고, 고칠 것을 정책과 공개 차단으로 나누어 쓰라.
4. 침해사고로 보고, 액세스 키와 감사 로그를 두고 바로 할 일을 하나씩 쓰라.

답: 서술

1. `order-bot`의 자격 증명으로 12월 4일 새벽 1시 20분에, 본사가 아닌 198.51.100.23에서 새 액세스 키를 만들었다. `errorCode` 칸이 없으므로 성공했다.
2. 계정의 모든 것을 할 수 있는 과도한 권한이라 최소 권한에 어긋난다. `Action`은 `s3:PutObject`로, `Resource`는 `arn:aws:s3:::flower-orders/new/*`로 줄인다.
3. `Principal`이 `*`라서 누구나 주문서를 내려받을 수 있다. 이 정책을 지우고, 공개 차단의 네 값을 모두 `true`로 바꾼다.
4. `order-bot`이 쓰던 키와 새로 만들어진 키를 모두 비활성으로 바꾼다. 감사 로그에서 두 키로 한 다른 일을 찾아 되돌린다.

채점 기준(4점씩)

- 1번: 계정, 우리 시각, 본사가 아닌 주소, 새 키를 만든 일을 맞게 읽고 `errorCode`를 근거로 성공이라고 썼다. 시각을 UTC 그대로 쓰면 2점이다.
- 2번: 과도한 권한이라는 문제와 줄인 두 값을 썼다. 한 값만 맞으면 2점이다.
- 3번: 누구나 내려받는다는 문제, 정책 삭제, 공개 차단 켜기를 썼다. 하나를 빠뜨리면 2점이다.
- 4번: 두 키를 모두 끄는 일과, 로그에서 그 키로 한 일을 찾는 일을 썼다. 하나만 쓰면 2점이다.

새로 만들어진 키를 그대로 두는 답이 나오기 쉽다. 샌 키만 끄면 공격자는 자기가 만든 키로 다시 들어온다.
:::

## 다음 챕터

[가상화와 컨테이너 보안](/study/infosec-engineer/39-container-security)에서는 한 장비를 나눠 쓰는 칸막이가 어떻게 만들어지는지 보고, 이미지에 든 약점을 Trivy로 찾아 고친다.
