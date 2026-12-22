---
title: "컨테이너와 쿠버네티스 침해"
description: "암호 없는 관리 화면으로 들어와 파드에서 채굴을 한 사고에서 시작해, 컨테이너가 무엇으로 갇혀 있고 파드 하나의 피해가 어떻게 클러스터로 번지는지 따라간 다음 파드를 조이는 순서를 정한다."
date: 2026-12-22
tags: [보안, 컨테이너, 쿠버네티스, 파드 보안]
prev: /study/security/15-ssrf
next: /study/security/17-lateral-movement
---

# 컨테이너와 쿠버네티스 침해

::: info 학습 목표
- 컨테이너와 가상 머신이 갇혀 있는 방식의 차이를 커널로 설명할 수 있다.
- 뚫린 파드 하나가 노드와 클러스터로 번지는 길을 짚고, 길마다 무엇으로 끊을지 고를 수 있다.
- 파드를 조이는 설정을 경고부터 볼 수 있는 것과 켜면 바로 멈추는 것으로 나누어 켜는 순서를 정할 수 있다.
- 채굴 프로그램이 나왔을 때 무엇을 의심하고 무엇부터 확인할지 설명할 수 있다.
:::

::: tip 시작하기 전에
쿠버네티스를 써 본 적이 없다면 [쿠버네티스란](/study/kubernetes/06-what-is-k8s)과 [Pod](/study/kubernetes/15-pod)를 먼저 읽는다.
:::

앞 장은 물음 하나를 남겼다. 서버 안에서 공격자의 코드가 돌기 시작하면 어떻게 되는가? 새싹농장의 프로그램은 모두 컨테이너에 담겨 쿠버네티스에서 돈다. 컨테이너는 프로그램을 가둬 두는 상자처럼 보이니, 하나가 뚫려도 피해가 그 안에 머물 것 같다. 이 기대는 반만 맞다. 상자가 얼마나 단단한지는 그것을 어떻게 띄웠느냐에 달려 있다.

## 1. 암호 없는 관리 화면

2018년 2월, 보안 회사 RedLock이 인터넷에 열린 쿠버네티스 관리 화면 하나를 찾았다고 알렸다. 테슬라의 것이었고, 비밀번호를 묻지 않았다. 쿠버네티스는 여러 서버에 컨테이너를 나눠 띄우고 지켜보는 도구라서, 관리 화면에 들어온 사람은 그 서버들에서 무엇이 도는지 보고 고칠 수 있다.

먼저 온 사람이 있었다. 누군가 파드 안에서 [가상자산을 캐고 있었다](https://web.archive.org/web/20180222103919/https://blog.redlock.io/cryptojacking-tesla). 파드는 쿠버네티스가 컨테이너를 띄우는 가장 작은 단위다. 파드 하나에는 AWS의 키도 놓여 있었고, 그 키로 닿는 S3 버킷에는 원격 측정 자료처럼 민감한 것이 들어 있었다. 그것까지 가져갔는지는 보고에 나오지 않는다. 테슬라는 알림을 받고 바로 고쳤다.

![테슬라 사고의 세 고리와 고리마다 끊을 수 있던 자리](/images/study-security/16-tesla-chain-light.png)
![테슬라 사고의 세 고리와 고리마다 끊을 수 있던 자리](/images/study-security/16-tesla-chain-dark.png)

테슬라만의 일은 아니었다. RedLock은 그 몇 달 전에도 비밀번호 없이 열린 쿠버네티스 관리 화면을 수백 개 보았다고 적었다. 관리 화면은 대개 안에서만 쓸 생각으로 띄운다. 그러니 로그인을 붙이지 않고, 잠깐 밖에서 보려고 문을 열었다가 닫는 것을 잊는다(추론). 안에서만 볼 화면이라도 로그인을 붙이고, 밖에서 볼 일이 생기면 화면을 여는 대신 VPN처럼 안으로 들어오는 길을 쓴다.

이 사고에서 눈에 띄는 것은 채굴이지만, 정작 봐야 할 것은 그 밑에 있다. 채굴은 컴퓨터에 계산을 시켜 돈을 버는 일이라, 남의 서버에서 돌리면 요금은 서버 주인이 낸다. 그래서 채굴 프로그램이 나오면 요금이 조금 새었다고 여기고 지우는 데서 끝내기 쉽다. 그런데 채굴은 결과다. 원인은 누군가 우리 자리에서 자기 코드를 돌릴 수 있다는 것이다. 같은 문으로 비밀번호를 찾는 프로그램도 들어올 수 있다. 미국 CISA와 FBI가 2022년에 알린 연방 기관 침해에서는 채굴 프로그램과 [자격 증명을 훔치는 도구가 함께](https://www.cisa.gov/news-events/alerts/2022/11/16/cisa-and-fbi-release-advisory-iranian-government-sponsored-apt-actors-compromising-federal-network) 깔려 있었다.

그래서 물을 것은 "얼마나 캤나"가 아니라 "그 코드가 어디까지 갈 수 있었나"다. 답은 컨테이너가 무엇으로 갇혀 있느냐에 달려 있다.

## 2. 컨테이너는 벽이 아니다

### 커널을 함께 쓴다

컨테이너에 들어가 보면 작은 컴퓨터 같다. 자기만의 파일이 있고, 프로세스 목록에는 자기 것만 보인다. 그런데 없는 것이 하나 있다. **커널**이다. 커널은 운영체제의 한가운데에서 파일을 읽고, 메모리를 나눠 주고, 네트워크로 자료를 보내는 프로그램이다. 앱은 이런 일을 스스로 하지 못하고 커널에 부탁한다.

가상 머신은 저마다 커널을 하나씩 갖고 있다. 컨테이너에는 커널이 없다. 쿠버네티스에서는 파드가 올라가는 서버를 노드라고 부르는데, 노드 한 대에 컨테이너가 서른 개 떠 있으면 서른 개가 모두 그 노드의 커널 하나에 부탁한다.

![가상 머신은 저마다 커널을 갖고, 컨테이너는 노드의 커널 하나를 함께 쓰는 모습](/images/study-security/16-shared-kernel-light.png)
![가상 머신은 저마다 커널을 갖고, 컨테이너는 노드의 커널 하나를 함께 쓰는 모습](/images/study-security/16-shared-kernel-dark.png)

컨테이너 안의 앱도 노드에서 보면 그저 프로세스 가운데 하나다. 커널이 그 앱에게 제 파일과 제 프로세스만 보여 주고 위험한 부탁은 들어주지 않아서, 갇힌 것처럼 보일 뿐이다.

가상 머신이 따로 지은 집이라면 컨테이너는 한 집 안의 방이다. 방마다 문이 있지만 열쇠는 모두 집주인 한 사람이 쥐고 있다. 그러니 방에서 나가는 길은 둘이다. 집주인을 속이거나, 처음부터 집주인에게서 열쇠를 받았거나. AWS의 문서도 [컨테이너는 보안의 경계가 아니라고](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html) 적으면서, 같은 노드의 파드들이 커널을 함께 쓴다는 것을 까닭으로 든다.

집주인을 속이는 길이 커널의 취약점이다. 2026년 4월에 공개된 "Copy Fail"(CVE-2026-31431)은 2017년 뒤에 만든 커널을 쓰는 [주요 리눅스 배포판에 모두](https://cert.europa.eu/publications/security-advisories/2026-005/) 들어 있던 구멍이다. 보통 사용자로 도는 프로그램이 이 구멍으로 관리자가 될 수 있었고, 이틀 뒤에는 CISA의 [실제로 악용된 취약점 목록](https://www.cisa.gov/known-exploited-vulnerabilities-catalog?search_api_fulltext=CVE-2026-31431)에 올랐다. 유럽연합의 보안 기관 CERT-EU는 쿠버네티스의 노드와 CI 서버부터 고치라고 했다. 컨테이너 이미지를 아무리 깨끗하게 만들어도 이 구멍은 그대로다. 구멍은 이미지가 아니라 노드에 있다.

### 특권 파드

열쇠를 받아 나가는 길은 우리가 열어 준 것이다. 파드의 설정에 `privileged: true`라고 적으면, 커널은 그 컨테이너를 [거의 가리지도 막지도 않는다](https://kubernetes.io/docs/concepts/security/pod-security-standards/). 이렇게 띄운 파드를 **특권 파드**라고 한다. 안에서 도는 프로그램은 노드의 디스크와 장치를 그대로 만질 수 있어서 노드의 관리자나 다름없다.

없애야 할 기능은 아니다. 파드의 네트워크를 이어 주거나 디스크를 붙여 주는 프로그램은 노드를 직접 만져야 하므로 이 권한이 있어야 한다. 곤란한 것은 보통의 앱에도 같은 줄을 적을 수 있다는 점이다. 권한이 모자란다는 오류는 이 한 줄이면 사라지니, 급한 날 넣었다가 잊기 쉽다.

### 파드에서 노드로, 노드에서 클러스터로

노드 여러 대를 하나로 묶은 것이 **클러스터**다. 그 가운데 노드 하나를 빼앗기는 것은 앱 하나를 잃는 것과 다르다. 노드 위에는 다른 열쇠들이 함께 놓여 있기 때문이다.

![뚫린 파드에서 노드의 열쇠로, 다시 클러스터의 관리 서버와 클라우드로 번지는 길](/images/study-security/16-pod-node-cluster-light.png)
![뚫린 파드에서 노드의 열쇠로, 다시 클러스터의 관리 서버와 클라우드로 번지는 길](/images/study-security/16-pod-node-cluster-dark.png)

노드에는 다른 앱의 파드도 함께 떠 있다. 파드가 쿠버네티스에 자기를 밝힐 때 쓰는 계정을 [서비스 계정](/study/kubernetes/33-authn-authz-rbac)이라고 하는데, 그 계정임을 보이는 토큰이 파드 안에 파일로 놓인다. 특권 파드에 들어온 사람은 그 노드에서 쓰이는 [모든 비밀값에 닿을 수 있다](https://kubernetes.io/docs/concepts/configuration/secret/). 노드마다 도는 관리 프로그램 kubelet도 제 이름의 자격 증명을 갖고 있다. 하나하나는 작은 열쇠라도 그 가운데 권한이 큰 것이 하나만 섞여 있으면, 클러스터의 관리 서버(API 서버)를 거쳐 다른 노드와 앱으로 이어진다.

그림 아래쪽의 점선은 노드를 빼앗지 않고도 가는 지름길이다. 파드 안에서 [15장](/study/security/15-ssrf)의 메타데이터에 물으면 파드의 것이 아니라 노드의 역할이 나온다. 막아 두지 않으면 그 노드에 뜨는 파드는 모두 노드의 역할을 빌려 쓸 수 있다.

## 3. 취약점 없이도

커널의 구멍은 아무나 찾지 못하니 웬만해서는 괜찮을 것 같다. 2025년에 한 가상자산 회사가 수백만 달러어치를 잃은 사고는 구멍이 없어도 된다는 것을 보여 준다. 회사 이름은 가려져 있고, 공격 조직을 UNC4899라고 부르는 Google의 [위협 보고서](https://services.google.com/fh/files/misc/cloud_threat_horizons_report_h12026.pdf)가 과정을 남겼다.

시작은 사람이었다. 공개 프로젝트를 함께 하자는 말에 한 개발자가 압축 파일을 받았고, 개인 기기에서 회사 노트북으로 옮겨 열었다. 그 안의 프로그램이 노트북에 자리를 잡자 공격자는 클라우드로 넘어갔다. 개발자가 로그인해 둔 상태를 탄 것으로 보고서는 보았다.

다음은 쿠버네티스였다. 공격자는 배포 설정을 고쳐, 새로 뜨는 파드마다 자기 프로그램을 내려받게 했다. 그리고 CI 도구의 설정에 명령을 끼워 넣어, CI가 쓰는 서비스 계정의 토큰이 로그에 찍히게 했다. 권한이 큰 계정이라, 그 토큰만으로 클러스터의 네트워크를 맡은 파드에 들어갈 수 있었다. 2절에서 말한 특권 파드였다. 공격자의 손은 거기서 노드에까지 닿았다.

마지막 문은 환경 변수였다. 고객 계정을 다루는 파드의 환경 변수에 데이터베이스 비밀번호가 그대로 들어 있었다. 공격자는 그것으로 데이터베이스에 들어가 값나가는 고객 계정 몇 개의 비밀번호와 다중 인증을 다시 정했고, 그 계정으로 출금했다.

![개발자의 노트북에서 고객 계정의 출금까지 이어진 다섯 고리와 끊을 수 있던 자리](/images/study-security/16-unc4899-chain-light.png)
![개발자의 노트북에서 고객 계정의 출금까지 이어진 다섯 고리와 끊을 수 있던 자리](/images/study-security/16-unc4899-chain-dark.png)

조사한 쪽은 공격자가 커널의 취약점을 쓰지 않고도 노드에 닿은 것으로 보았다. 다섯 고리에 낯선 기술은 없다. 배포 설정을 고치고, CI에서 명령을 돌리고, 파드에 들어가는 것은 운영하는 사람이 날마다 하는 일이다. 그래서 하나씩 보면 이상해 보이지 않았을 것이다(추론).

대신 끊을 수 있던 자리는 또렷하다. CI의 계정은 앱을 배포하는 데 그치지 않고 네트워크를 맡은 파드에까지 들어갈 수 있었다. 들어간 곳은 특권 파드였다. 데이터베이스의 비밀번호는 환경 변수에 있었다. 비밀번호를 두는 자리는 [8장](/study/security/08-secrets-and-leftover-access)에서 다뤘고, 처음에 받은 압축 파일을 어떻게 열어야 하는지는 [5장](/study/security/05-social-engineering)에 있다. 여기서는 계정과 특권 파드를 새싹농장에 대 본다.

계정부터 보자. 새싹농장에서 새 이미지로 파드를 바꾸는 일은 클러스터 안의 배포 도구가 맡는다. 그 도구의 계정은 `farm` 이름공간의 배포를 바꾸는 일만 하면 된다. 이름공간은 클러스터 안을 나누는 칸이다. 다른 칸에는 손대지 못하게 하고, 도는 파드에 들어가는 권한(`pods/exec`)도 뺀다. [권한을 적는 법](/study/kubernetes/33-authn-authz-rbac)은 쿠버네티스 스터디에 있다.

그래도 남는 것이 있다. 배포를 바꿀 수 있으면 파드를 띄울 수 있고, 파드를 띄울 수 있으면 특권 파드도 띄울 수 있다. 그래서 어떤 모양의 파드가 떠도 되는지는 계정이 아니라 이름공간에서 정한다.

## 4. 파드를 조이기

조일 것은 넷이다. 특권 파드가 뜨지 못하게 하고, 쓰지 않는 토큰을 빼고, 노드의 역할로 가는 지름길을 막고, 오가는 길은 필요한 것만 남긴다.

오늘 한꺼번에 켜고 싶지만 켜는 방식이 서로 다르다. 막지 않고 경고만 낼 수 있는 것은 무엇이 걸리는지 보고 고친 다음 켜면 된다. 그런 중간 단계가 없는 것은, 맞지 않는 앱이 있으면 켜는 대로 멈춘다.

| 설정 | 미리 보는 방법 | 맞지 않는 앱이 멈추는 때 |
|---|---|---|
| Pod Security | 경고만 켠다 | 파드가 새로 뜰 때 |
| 토큰 끄기 | 없다 | 파드가 새로 뜰 때 |
| 메타데이터 걸음 수 1 | 없다 | 노드에 적용하는 즉시 |
| NetworkPolicy | 표준에는 없다 | 켜는 즉시 |

그래서 첫 줄은 오늘 경고부터 켜고, 나머지 셋은 앱이나 노드를 하나씩 골라 되돌릴 준비를 하고 켠다. 표의 차례대로 본다.

### 특권 파드가 뜨지 못하게

쿠버네티스에는 파드의 모양을 검사하는 [Pod Security](https://kubernetes.io/docs/concepts/security/pod-security-admission/)가 처음부터 들어 있다. 수준은 셋이다. `privileged`는 아무것도 막지 않는다. `baseline`은 특권 파드처럼 알려진 위험을 막고, `restricted`는 앱에 필요 없는 권한까지 빼게 한다. 이름공간에 라벨을 붙여 어느 수준으로 볼지, 그리고 어긋난 파드를 경고만 할지(`warn`), 기록할지(`audit`), 막을지(`enforce`) 정한다. 새싹농장은 `restricted`를 목표로 하되 경고와 기록부터 켠다.

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: farm
  labels:
    pod-security.kubernetes.io/warn: restricted
    pod-security.kubernetes.io/audit: restricted
```

이제 배포할 때마다 어긋난 곳이 경고로 나온다. 어떤 말이 나올지 미리 보려고, 보안 설정을 하나도 적지 않은 배포 파일을 같은 규칙으로 검사했다. 클러스터 없이 파일만 읽는 검사기 Kyverno 1.19.2를 썼고, 출력에서 까닭만 남겼다.

```text
violates PodSecurity "restricted:latest"
  allowPrivilegeEscalation != false
  unrestricted capabilities
  runAsNonRoot != true
  seccompProfile
```

위험한 것을 적어서 걸린 것이 아니다. 아무것도 적지 않으면 컨테이너는 넉넉한 권한을 받고 뜨므로, 필요 없다고 적어 주어야 통과한다. 새싹농장 API에는 [10장](/study/security/10-injection-rce)에서 세 줄을 적어 두었다. 거기에 나머지를 채우면 이렇게 된다.

```yaml
# Deployment의 spec.template.spec
serviceAccountName: farm-api
automountServiceAccountToken: false     # 토큰을 넣지 않는다. 다음 소절에서 다룬다
securityContext:
  runAsNonRoot: true                    # 관리자로 돌지 않는다
  seccompProfile:
    type: RuntimeDefault                # 커널에 할 수 있는 부탁을 줄인다
containers:
  - name: api
    image: registry.example/farm-api:1.4.2
    securityContext:
      allowPrivilegeEscalation: false   # 도는 중에 권한을 늘리지 못한다
      readOnlyRootFilesystem: true      # 파일을 심을 자리를 줄인다
      capabilities:
        drop: ["ALL"]                   # 관리자의 권한 조각을 모두 내려놓는다
    volumeMounts:
      - name: tmp
        mountPath: /tmp                 # 톰캣이 쓰는 임시 폴더만 열어 준다
volumes:
  - name: tmp
    emptyDir: {}
```

이 파일은 같은 검사를 통과했다. `readOnlyRootFilesystem`은 `restricted`의 조건이 아니지만, 공격자가 프로그램을 내려받아 둘 자리를 줄여 주므로 그대로 둔다.

경고가 사라지면 `enforce` 라벨을 더한다. 이때부터 어긋난 파드는 뜨지 않는다. 헷갈리기 쉬운 점이 하나 있다. 막히는 것은 배포 파일이 아니라 [거기서 나오는 파드다](https://kubernetes.io/docs/concepts/security/pod-security-admission/). 배포 명령은 성공했다고 나오는데 파드가 뜨지 않으면 이 라벨부터 의심한다. 이미 돌던 파드는 그대로 돌다가 다음에 새로 뜰 때 걸린다. 그러니 붙이기 전에 `kubectl label --dry-run=server`로 시험한다. 아무것도 바꾸지 않고, 지금 도는 파드 가운데 무엇이 걸릴지 [알려 준다](https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-namespace-labels/).

특권이 정말 필요한 파드도 있다. 그런 것은 `farm`이 아닌 이름공간에 모으고, 그 이름공간에 파드를 띄우거나 들어갈 수 있는 계정을 줄인다. 3절의 공격자가 CI 계정으로 들어간 곳이 바로 그런 파드였다.

### 신분증은 필요한 것만

파드에 들어온 공격자가 곧바로 손에 넣는 신분증은 둘이다. 파드 안에 놓인 토큰과, 메타데이터로 빌리는 노드의 역할이다.

토큰은 대부분의 앱에 필요 없다. 새싹농장 API도 쿠버네티스의 관리 서버를 부를 일이 없으므로, 앞의 설정에서 [토큰을 넣지 않게](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/) 했다. 클러스터를 들여다보는 도구처럼 정말 부르는 앱에서 끄면 그 기능이 멈춘다. 앱 하나씩 끄고 지켜본다.

AWS에 내미는 신분증은 필요하다. 사진을 S3에서 읽어야 하기 때문이다. 그렇다고 키를 파드에 넣으면 1절의 테슬라와 같아진다. EKS(AWS가 관리해 주는 쿠버네티스)에서는 Pod Identity라는 기능으로 서비스 계정마다 역할을 하나씩 묶는다. 그러면 파드는 키 없이도 [제 역할의 짧은 자격 증명](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html)을 받는다.

```hcl
# farm 이름공간에서 farm-api 계정으로 도는 파드에만 이 역할을 준다
resource "aws_eks_pod_identity_association" "farm_api" {
  cluster_name    = "farm"
  namespace       = "farm"
  service_account = "farm-api"
  role_arn        = aws_iam_role.farm_api.arn
}
```

모든 파드가 제 역할을 받으면 노드의 역할을 빌릴 까닭이 없다. 이제 지름길을 막는다. 15장에서 본 걸음 수가 여기서 쓰인다. 노드에서 파드로 가는 것도 한 걸음으로 치므로, 1로 줄이면 메타데이터의 번호표가 [파드에 닿지 못한다](https://docs.aws.amazon.com/eks/latest/best-practices/identity-and-access-management.html). 널리 쓰이는 도구 eksctl로 만든 노드는 2로 되어 있으니, 노드를 띄우는 설정(시작 템플릿)에 적어 준다.

```hcl
metadata_options {
  http_endpoint               = "enabled"
  http_tokens                 = "required"
  http_put_response_hop_limit = 1
}
```

노드의 역할에 기대고 있던 파드는 이 순간 권한을 잃는다. 그래서 역할을 모두 나눠 준 다음에 한다. 노드의 네트워크를 그대로 쓰는 파드(`hostNetwork: true`)는 [이렇게 해도 메타데이터에 닿는다](https://docs.aws.amazon.com/eks/latest/userguide/pod-identities.html). 다행히 이런 파드는 Pod Security의 `baseline`부터 걸린다. 한 설정의 빈틈을 다른 설정이 메워 주는 셈이다.

### 오가는 길은 적어 둔 것만

규칙을 하나도 정하지 않은 클러스터에서는 모든 파드가 서로에게, 그리고 인터넷으로 [마음대로 접속한다](https://kubernetes.io/docs/concepts/services-networking/network-policies/). 3절의 공격자가 새 파드마다 바깥에서 프로그램을 내려받게 할 수 있던 것도 이 길이 열려 있어서다(추론). [NetworkPolicy](/study/kubernetes/29-network-policy)는 파드가 오갈 수 있는 곳을 적어 두고 나머지를 막는 규칙이다.

적기 전에 확인할 것이 있다. 이 규칙을 지키게 하는 것은 클러스터의 네트워크 프로그램이다. 지원하지 않는 프로그램을 쓰고 있으면 규칙을 만들어도 아무 일이 일어나지 않고, 오류도 나지 않는다. EKS에서는 기본으로 깔리는 네트워크 프로그램에서 [이 기능을 따로 켜야 한다](https://docs.aws.amazon.com/eks/latest/userguide/cni-network-policy-configure.html). 새싹농장 API의 규칙은 이렇게 적는다.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: farm-api
  namespace: farm
spec:
  podSelector:
    matchLabels:
      app: farm-api
  policyTypes: ["Ingress", "Egress"]
  ingress:
    # 바깥의 요청이 들어오는 입구, 그리고 웹과 농사 비서
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: gateway
        - podSelector:
            matchExpressions:
              - { key: app, operator: In, values: [farm-web, farm-assistant] }
      ports:
        - { protocol: TCP, port: 8080 }
  egress:
    # 농사 비서
    - to:
        - podSelector:
            matchLabels:
              app: farm-assistant
      ports:
        - { protocol: TCP, port: 8080 }
    # 이름을 풀어 주는 DNS
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
          podSelector:
            matchLabels:
              k8s-app: kube-dns
      ports:
        - { protocol: UDP, port: 53 }
        - { protocol: TCP, port: 53 }
    # 데이터베이스와 로그인 서버, AWS로 가는 사설 통로가 있는 서브넷(예시 주소)
    - to:
        - ipBlock: { cidr: 192.0.2.0/24 }
      ports:
        - { protocol: TCP, port: 5432 }
        - { protocol: TCP, port: 443 }
    # 지도 서비스와 메일 서비스(예시 주소)
    - to:
        - ipBlock: { cidr: 203.0.113.0/24 }
      ports:
        - { protocol: TCP, port: 443 }
    # 파드에 역할을 건네주는 EKS의 프로그램
    - to:
        - ipBlock: { cidr: 169.254.170.23/32 }
      ports:
        - { protocol: TCP, port: 80 }
```

[1장](/study/security/01-what-security-protects)의 지도에서 이 API에 닿아 있던 화살표에, 거기 그리지 않은 로그인 서버와 바깥 서비스 둘을 더해 옮긴 것이다. 이 파드가 인터넷에서 갈 수 있는 곳은 지도와 메일 서비스뿐이다. 뚫리더라도 다른 데서 도구를 내려받거나 다른 데로 자료를 곧장 보내지 못한다. 맨 끝에 연 169.254.170.23은 역할의 키를 받는 곳이고, 메타데이터(169.254.169.254)는 적지 않았으니 닿지 못한다. 15장에서 떼어 낸 사진 프로그램의 규칙은 이것과 거꾸로다. 안쪽을 빼고 인터넷을 연다. 둘을 나눠 두었기 때문에 저마다 한쪽을 닫을 수 있다.

이 규칙은 이름이 아니라 숫자로 된 주소를 적는다. 그래서 주소가 자주 바뀌는 바깥 서비스는 적어 두기 어렵다. 그럴 때는 나가는 요청을 모아 보내는 프록시를 하나 두고, 파드는 그 프록시에만 닿게 한다.

켤 때는 앱 하나씩 규칙을 붙여 보고, 모든 앱에 붙은 다음 이 규칙으로 문을 닫는다.

```yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny
  namespace: farm
spec:
  podSelector: {}                      # 이 이름공간의 모든 파드
  policyTypes: ["Ingress", "Egress"]   # 허락한 것이 없으면 오가지 못한다
```

규칙은 서로 더해지므로 앱마다 적어 둔 허락은 그대로 남고, 허락받지 못한 것만 막힌다. 순서를 거꾸로 하면 아직 규칙을 적지 않은 앱이 한꺼번에 멈춘다. 빠뜨리기 쉬운 것은 DNS다. 이름을 풀지 못하면 어디에도 접속하지 못해서, 모든 기능이 함께 고장 난 것처럼 보인다. 네트워크 프로그램 가운데는 막지 않고 [기록만 하는 모드](https://docs.cilium.io/en/stable/security/policy-creation/)를 따로 둔 것도 있다. 쓰고 있는 것에 그런 모드가 있으면 시험용 클러스터에서 먼저 돌려 본다.

### 커널은 노드에서 고친다

지금까지는 열쇠를 건네주지 않는 일이었다. 집주인을 속이는 쪽, 곧 커널의 취약점은 파드의 설정으로 없앨 수 없다. 노드의 커널을 갱신해야 한다. 노드를 새 이미지로 바꿔 띄우는 날을 정해 두고, 급한 것은 [11장](/study/security/11-late-patch)의 기준으로 앞당긴다.

그사이를 버티게 도와주는 설정도 있다. 앞에서 적은 `seccompProfile`은 앱이 커널에 할 수 있는 부탁의 가짓수를 줄인다. Copy Fail 때 CERT-EU는 그 취약점이 쓰는 기능을 이 방법으로 막으면 [고치지 않은 커널에서도 공격이 통하지 않는다](https://cert.europa.eu/publications/security-advisories/2026-005/)고 안내했다. 다만 그 기능을 콕 집어 막는 설정이었다. 앞에서 적은 `RuntimeDefault`가 모든 구멍을 막아 주지는 않는다.

하나 더 있다. 파드에 `hostUsers: false`를 적으면 컨테이너 안에서 관리자인 프로그램도 [노드에서는 아무 권한 없는 사용자](https://kubernetes.io/docs/concepts/workloads/pods/user-namespaces/)가 된다. 쿠버네티스 1.36부터 정식 기능이지만 파드마다 적어야 걸린다. 노드에는 리눅스 6.3과 containerd 2.0 이상이 필요하고, NFS 볼륨을 붙인 파드는 뜨지 않는다. 이것도 앱 하나씩 켠다.

## 5. 은퇴한 부품

파드를 다 조여도 낡은 부품 하나가 남아 있으면 그리로 들어온다. 클러스터에는 바깥에서 온 요청을 알맞은 파드로 보내 주는 [입구](/study/kubernetes/27-ingress-gateway)가 있다. 그 입구로 널리 쓰이던 것이 ingress-nginx다. 쿠버네티스 운영위원회는 [절반쯤 되는 환경이 여기에 기댄다](https://kubernetes.io/blog/2026/01/29/ingress-nginx-statement/)고 적었다.

2025년 3월 이 부품에서 심각한 취약점이 나왔다. IngressNightmare라고 불린 CVE-2025-1974다. ingress-nginx에는 설정이 맞는지 미리 검사하는 창구가 있는데, 파드 네트워크에 닿는 것이면 무엇이든 로그인 없이 이 창구로 [클러스터를 빼앗을 수 있었다](https://kubernetes.io/blog/2025/03/24/ingress-nginx-cve-2025-1974/). 기본 설정의 ingress-nginx가 클러스터의 모든 비밀값을 읽을 수 있던 탓이다. 이때는 수정판이 함께 나왔다.

다음번에는 나오지 않는다. 이 프로젝트는 여러 해 동안 [한두 사람이 퇴근 뒤와 주말에](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) 돌보던 것이었다. 도와줄 사람을 끝내 구하지 못해 2026년 3월에 은퇴했고, 그 뒤로는 새 판도 보안 수정도 나오지 않는다. 11월에 새 취약점(CVE-2026-116472)이 알려졌을 때 쿠버네티스의 답은 [고치지 않는다](https://www.openwall.com/lists/oss-security/2026/11/05/4)였다. 심각도가 낮은 것이었지만 다음 것도 그러리라는 보장은 없다.

은퇴한 부품이 까다로운 것은 잘 돌기 때문이다. 멈추지도 않고 경고하지도 않으니 찾아본 사람만 안다. 운영위원회가 성명에 적어 둔 확인 명령은 이것이다.

```bash
kubectl get pods --all-namespaces --selector app.kubernetes.io/name=ingress-nginx
```

무언가 나오면 옮길 날부터 정한다. 뒤를 이은 것은 Gateway API이고, 다른 입구 프로그램으로 바꿔도 된다. 그대로 갈아 끼울 수 있는 것은 없다고 성명이 못 박았으니 시험할 시간을 넉넉히 잡는다.

1절에서 본 것 같은 관리 화면도 같은 길을 갔다. 가장 널리 알려진 관리 화면이던 쿠버네티스 대시보드는 2026년에 [보관 처리되었다](https://kubernetes.io/blog/2026/06/01/dashboard-to-headlamp/). 쓰는 부품의 목록을 만들 때 이름과 판만 적지 말고, 아직 돌보는 사람이 있는지를 한 칸 더 적는다. 목록을 만드는 법은 11장에 있다.

## 6. 오래 들키지 않는 까닭과 드러나는 자리

채굴 프로그램이라고 하면 CPU 사용량이 끝까지 차오른 그래프를 떠올리기 쉽다. RedLock이 테슬라의 화면에서 본 사용량은 높지 않았다. 들키지 않으려고 일부러 조금만 쓰게 한 듯하다. 이렇게 오래 버티려는 쪽은 눈에 띄는 일을 하나씩 피해 간다. 숨는 방법마다 그래도 드러나는 자리를 짝지어 보았다(짝은 추론이다).

| 숨는 방법 | 그래도 드러나는 자리 |
|---|---|
| CPU를 조금만 쓴다 | 밤에도 떨어지지 않는 사용량 |
| 알려진 채굴 주소를 피한다 | 처음 보는 바깥 접속 |
| 정상 프로그램처럼 이름을 짓는다 | 이미지에 없던 프로그램의 실행 |
| 사람이 서버에 들어오면 멈춘다 | 서버 밖에 모아 둔 기록 |
| 훔친 계정으로 새 서버를 만든다 | 처음 쓰는 지역과 사양, 늘어난 요금 |

위의 두 줄은 테슬라에서 실제로 쓰인 방법이다. 그다음 두 줄은 2021년부터 리눅스 서버 수천 대에 퍼진 악성코드가 썼다. 한 관리자는 CPU 경보를 받고 서버에 들어갈 때마다 [프로세스가 멈췄다가, 나오면 다시 돌았다](https://arstechnica.com/security/2024/10/persistent-stealthy-linux-malware-has-infected-thousands-since-2021/)고 적었다. 들어가서 보는 것만으로는 찾지 못한다는 뜻이다. 마지막 줄은 파드가 아니라 클라우드 계정에서 벌어진다. Microsoft가 본 공격에서는 피해 회사에 [30만 달러가 넘는 요금](https://www.microsoft.com/en-us/security/blog/2023/07/25/cryptojacking-understanding-and-defending-against-cloud-compute-resource-abuse/)이 나온 일도 있었다.

오른쪽 칸은 모두 평소와 견줘야 보이는 것들이다. 컨테이너는 견주기 쉬운 편이다. 같은 이미지로 뜬 파드는 늘 같은 프로그램을 돌리고 같은 곳에 접속한다. 새싹농장 API의 파드에서 처음 보는 프로그램이 돌거나 처음 보는 곳으로 접속이 나가면, 그 자체가 신호다. [Falco](/study/kubernetes/36-supplychain-runtime-security) 같은 도구가 이런 움직임을 지켜본다. AWS의 GuardDuty도 관리 화면이 인터넷에 열렸을 때, 시스템 파드에 누가 들어갔을 때, 낯설게 특권 파드가 떴을 때 [경보를 낸다](https://docs.aws.amazon.com/guardduty/latest/ug/guardduty-finding-types-eks-audit-logs.html). 어떤 경보로 사람을 깨울지는 [27장](/study/security/27-detection)에서 고른다.

채굴 프로그램이 나왔다면 파드를 지우는 것으로 끝내지 않는다. 지우면 어떻게 들어왔는지 알려 줄 흔적도 함께 사라지고, 문이 그대로면 다시 들어온다. 사본을 먼저 뜬다. 그다음 그 파드가 닿을 수 있던 비밀값과 역할을 모두 바꾸고, 특권 파드였다면 같은 노드의 다른 파드까지 의심한다. 처음 한 시간의 순서는 [28장](/study/security/28-incident-response)에 있다.

::: tip 오늘 할 수 있는 것
- `kubectl label ns farm pod-security.kubernetes.io/warn=restricted`처럼 앱의 이름공간에 경고 라벨을 붙인다. 막는 것은 없고, 다음 배포부터 어긋난 곳이 나온다.
- `kubectl label --dry-run=server --overwrite ns --all pod-security.kubernetes.io/enforce=baseline`을 돌린다. 바꾸는 것 없이, 특권 파드처럼 기본 수준에도 걸리는 것을 알려 준다.
- 5절의 `kubectl get pods` 명령으로 은퇴한 ingress-nginx가 남아 있는지 본다.
:::

::: tip 핵심 정리
- 채굴 프로그램은 누군가 우리 자리에서 코드를 돌릴 수 있다는 증거다. 얼마나 캤는지보다 그 코드가 어디까지 갈 수 있었는지를 묻는다.
- 컨테이너는 노드의 커널을 함께 쓰는 프로세스다. 커널의 구멍이나 특권 설정 하나로 노드가 넘어가고, 노드 위의 열쇠들이 클러스터로 이어진다.
- 취약점 없이도 된다. 권한 큰 배포 계정, 특권 파드, 환경 변수의 비밀번호만 있으면 평범한 운영 작업으로 끝까지 갈 수 있다.
- Pod Security는 경고부터 켜고, 토큰과 메타데이터와 NetworkPolicy는 앱 하나씩 켠다. 커널은 파드가 아니라 노드에서 고친다.
:::

::: details 확인 문제
1. 새싹농장의 파드 하나에서 채굴 프로그램이 나왔다고 하자. 개발자가 파드를 지웠더니 CPU 사용량이 내려갔고, 그래서 끝났다고 한다. 무엇을 더 확인하자고 하겠는가?
2. 새싹농장에 로그를 모으는 프로그램을 들이는데 권한 오류로 뜨지 않는다고 하자. 한 개발자가 `privileged: true`를 넣자고 한다. 무엇이 걱정되고, 무엇부터 제안하겠는가?
3. `enforce: restricted`, `default-deny`, 메타데이터 걸음 수 1을 금요일 저녁에 한꺼번에 켜자고 누가 말한다면, 어떤 순서로 바꾸자고 하겠는가?

**답 가이드**
1. 채굴은 결과이고 코드를 돌릴 수 있게 한 문이 따로 있다. 그 파드가 어떻게 뚫렸는지, 특권 설정이나 서비스 계정 토큰이나 메타데이터로 어디까지 닿을 수 있었는지 본다. 닿을 수 있던 비밀값과 역할은 바꾼다. 다음번에는 지우기 전에 사본부터 뜬다.
2. 그 파드가 뚫리면 노드의 관리자를 내준 것과 같고, 같은 노드에 뜬 다른 앱의 비밀값까지 닿는다. 오류가 말하는 권한이 무엇인지 먼저 보고 그것만 준다. 로그를 읽는 일이라면 노드의 정해진 폴더를 읽기 전용으로 붙이는 것으로 되는지 본다. 노드의 폴더를 붙이는 것도 `baseline`에 걸리므로, 앱과 다른 이름공간으로 옮기고 거기에 들어갈 수 있는 계정을 줄인다.
3. 오늘은 `warn`과 `audit` 라벨만 붙인다. 막지 않으므로 금요일이어도 된다. 다음 주에 경고를 고치고 `--dry-run=server`로 확인한 다음 `enforce`를 붙인다. 걸음 수는 노드의 역할에 기대는 파드에 역할을 모두 나눠 준 뒤에 줄인다. NetworkPolicy는 앱마다 규칙을 붙여 보고 `default-deny`를 맨 마지막에 켠다. 켜면 바로 멈추는 것은 지켜볼 사람이 있는 낮에 한다.
:::

## 다음 챕터

[옮겨 다니는 공격자](/study/security/17-lateral-movement)에서는 한 자리에서 얻은 계정과 비밀번호로 서버에서 서버로, 사무실에서 클라우드로 넘어가는 길을 따라가고 그 길을 끊는 법을 다룬다.
