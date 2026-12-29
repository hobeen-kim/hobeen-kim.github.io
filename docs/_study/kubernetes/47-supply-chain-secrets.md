---
title: "이미지와 비밀값 지키기"
description: "도는 이미지가 정말 우리가 만든 것인지 서명으로 확인하고, 스캔 결과에서 고칠 것을 가려낸다. 시크릿이 etcd에 어떻게 들어 있는지 직접 보고, 원본을 둘 곳과 누가 읽었는지 찾는 법까지 정한다."
date: 2026-12-24
tags: [쿠버네티스, 보안, 이미지 서명, 취약점, 시크릿, 감사 로그]
prev: /study/kubernetes/46-admission-policy
next: /study/kubernetes/48-kubeadm
---

# 이미지와 비밀값 지키기

## 면접 질문

::: details Q1. (기본) 이미지를 다이제스트로 적는 것과 서명을 확인하는 것은 무엇이 다른가?
다이제스트는 언제 받아도 같은 이미지라는 것을 보장하고, 서명은 그 이미지를 누가 만들었는지를 보장한다. 다이제스트는 내용에서 나온 지문이라 태그처럼 옮겨 붙지 않는다. 하지만 처음에 적은 값이 엉뚱한 이미지의 것이었다면 엉뚱한 이미지를 한결같이 받을 뿐이다. 서명은 개인 키를 가진 쪽만 만들 수 있으므로, 공개 키로 확인하면 우리 빌드 서버가 내보낸 것인지 알 수 있다. 어느 쪽도 그 안에 취약점이 없다는 뜻은 아니다.
:::

::: details Q2. (기본) 이미지를 스캔했더니 취약점이 수십 건 나왔다. 어떻게 하겠는가?
건수를 0으로 만들려 하지 않고 순서를 정한다. 고친 판이 나와 있는 것부터 본다. 대개 바탕 이미지를 새것으로 바꾸거나 패키지를 올리면 한꺼번에 줄어든다. 남은 것은 우리 앱이 그 기능을 쓰는지 따져서, 쓰지 않으면 까닭과 다시 볼 날짜를 적어 예외로 둔다. 이미지는 그대로여도 새 취약점은 계속 알려지므로, 구울 때만이 아니라 도는 이미지도 주기로 다시 살핀다.
:::

::: details Q3. (기본) 시크릿은 etcd에 암호화되어 저장되는가?
따로 켜지 않으면 원래 글자 그대로 저장된다. YAML에서 보이는 base64는 주고받을 때의 표기일 뿐이고 etcd에는 그것조차 없다. 그래서 etcd의 백업 파일을 가진 사람은 비밀번호를 그대로 읽는다. 막으려면 API 서버에 저장할 때 암호화하는 설정을 준다. 관리형 서비스는 다를 수 있어서, EKS는 처음부터 켜져 있다.
:::

::: details Q4. (심화) 저장 암호화를 켠 뒤에 꼭 해야 할 일은 무엇이고, 켜도 막지 못하는 것은 무엇인가?
있던 시크릿을 모두 다시 써야 한다. 암호화는 쓸 때 일어나므로 켜기 전에 저장된 것은 원래 글자로 남아 있다. 그리고 열쇠를 etcd 백업과 다른 곳에 보관한다. 열쇠를 잃으면 백업을 되살려도 읽을 수 없다. 막지 못하는 것은 둘이다. API로 시크릿을 읽을 권한이 있는 사람에게는 풀어서 보여 주고, 열쇠 파일을 노드에 두었다면 컨트롤 플레인 노드에 들어온 사람은 열쇠까지 가져간다.
:::

::: details Q5. (심화) 누가 시크릿을 읽었는지 나중에 알 수 있으려면 무엇이 필요한가?
API 서버의 감사 로그를 미리 켜 두어야 한다. 읽기만 한 요청은 이벤트로도 오브젝트로도 흔적이 남지 않는다. 정책에서 시크릿은 누가, 언제, 어느 것을 읽었는지까지만 남기고 내용은 적지 않게 한다. 사람마다 다른 신분증을 써야 이름이 뜻을 가지며, 로그는 노드 밖으로 보내 두어야 지워지지 않는다. 파드를 띄워 간접으로 읽는 길도 있으므로 만들고 고치는 요청도 함께 남긴다.
:::

::: info 학습 목표
- 이미지의 서명을 확인하고, 실패했을 때 서명이 없는 것인지 다른 사람의 서명인지 구분할 수 있다.
- 스캔 결과를 읽고 고칠 것, 예외로 둘 것, 배포를 막을 것을 가를 수 있다.
- 저장 암호화가 막는 것과 막지 못하는 것을 설명하고, 켜는 순서를 말할 수 있다.
- 시크릿의 원본을 Git에 잠가 둘지 바깥 저장소에 둘지 고를 수 있다.
- 감사 로그에서 시크릿을 읽은 사람을 찾을 수 있다.
:::

::: tip 시작하기 전에
[4장](/study/kubernetes/04-image-layers)의 태그와 다이제스트, [21장](/study/kubernetes/21-configmap-secret)의 시크릿, [43장](/study/kubernetes/43-auth-rbac)의 권한 이야기를 이어 간다. 암호화를 켜는 것과 감사 로그는 API 서버의 옵션을 바꿔야 해서, 따로 띄운 같은 판의 API 서버에서 얻은 출력을 싣는다. 4절의 External Secrets Operator 매니페스트는 돌려 본 것이 아니라 공식 문서의 모양을 따른 예시다.
:::

농장 수십 곳이 모인 영농조합에서 새싹농장을 함께 쓰고 싶다는 연락이 왔다. 계약에 앞서 보안 질문지가 한 장 딸려 왔는데, 물음은 다섯이었다. 지금 도는 이미지가 새싹농장이 만든 것임을 어떻게 확인하는가. 이미지에 알려진 취약점이 있는지 살피는가. 비밀번호는 저장될 때 암호화되는가. 비밀번호의 원본은 어디에 두는가. 누가 비밀번호를 읽었는지 나중에 알 수 있는가.

43장부터 네 장에 걸쳐 사람과 파드의 권한을 좁히고, 어긋난 매니페스트를 돌려보내게 했다. 그런데도 소라는 다섯 칸 가운데 하나도 자신 있게 채우지 못했다. 지금까지 지킨 것은 클러스터로 들어오는 요청이었고, 질문지가 묻는 것은 들어온 이미지의 속과 안에 쌓인 비밀값이었다. 한 칸씩 채워 보기로 했다.

## 1. 이 이미지는 우리가 만든 것인가

`farm-api.yaml`에는 `farm-api:1.0`처럼 판 번호까지 적혀 있고, [46장](/study/kubernetes/46-admission-policy)의 정책은 판 번호가 빠진 이름을 돌려보낸다. 하지만 판 번호도 태그이고, 태그는 옮겨 붙는 이름표다. 레지스트리에 올릴 권한을 가진 누군가가 다른 이미지를 `1.0`으로 올리면, 그다음에 뜨는 파드는 그것을 받는다. 정책이 보기에는 흠잡을 데 없는 이름이다.

4장에서 권한 대로 다이제스트까지 적으면 이 일은 막힌다.

```yaml
          image: registry.saessak.example/farm-api:1.0@sha256:f2520921e460e715df99a1da7ba69641199bd643f0483975aad8e716f4f202a5
```

이제 1.0이라는 이름표가 어디로 옮겨 가든 파드는 늘 이 내용만 받는다. 남는 물음은 이 긴 글자를 어디서 얻었느냐다. 레지스트리에 있는 것을 보고 베껴 적었다면, 그 전에 바뀐 이미지였을 수도 있다. 다이제스트는 언제나 같은 것임을 보장할 뿐 누가 만들었는지는 말해 주지 않는다.

그 말을 해 주는 것이 [서명](/study/security/04-hash-encryption-signature)이다. 빌드 서버가 자기만 가진 개인 키로 다이제스트에 서명해 두면, 누구나 짝이 되는 공개 키로 확인할 수 있다. 개인 키가 없는 사람은 이미지를 바꿔 올릴 수는 있어도 맞는 서명을 붙이지 못한다.

### 먼저 남의 서명을 확인해 보기

컨테이너 이미지에 서명하고 확인하는 도구로는 [cosign](https://docs.sigstore.dev/cosign/signing/overview/)이 널리 쓰인다. 맥에서는 `brew install cosign`으로 깐다. 쿠버네티스는 자기 이미지에 서명해서 내보내므로, 클러스터에서 도는 API 서버의 이미지로 바로 해 볼 수 있다.

```bash
cosign verify registry.k8s.io/kube-apiserver:v1.37.0 \
  --certificate-identity krel-trust@k8s-releng-prod.iam.gserviceaccount.com \
  --certificate-oidc-issuer https://accounts.google.com
```

```text
Verification for registry.k8s.io/kube-apiserver:v1.37.0 --
The following checks were performed on each of these signatures:
  - The cosign claims were validated
  - Existence of the claims in the transparency log was verified offline
  - The code-signing certificate was verified using trusted certificate authority certificates
…
```

옵션 둘은 누가 서명했어야 하는지를 적은 것으로, 값은 [공식 문서](https://kubernetes.io/docs/tasks/administer-cluster/verify-signed-artifacts/)에 있다. 여기에 엉뚱한 이름을 적으면 어떻게 될까. 서명이 아예 없는 이미지도 함께 확인해 본다.

```bash
cosign verify registry.k8s.io/kube-apiserver:v1.37.0 \
  --certificate-identity sora@saessak.example \
  --certificate-oidc-issuer https://accounts.google.com
cosign verify nginx:1.29-alpine \
  --certificate-identity sora@saessak.example \
  --certificate-oidc-issuer https://accounts.google.com
```

```text
Error: no matching signatures: none of the expected identities matched what was in the certificate, got subjects […] with issuer https://accounts.google.com
…

Error: no signatures found
```

첫째는 서명이 있지만 우리가 말한 사람의 것이 아니라고 하고, 둘째는 서명이 없다고 한다. 서명은 누구나 할 수 있다. 그래서 물어야 할 것은 서명이 있느냐가 아니라 누구의 서명이냐다. 이름을 적지 않으면 cosign은 확인을 거절한다.

이 이미지들에는 공개 키가 따로 없다. 로그인한 계정으로 몇 분만 통하는 인증서를 받아 서명하고, 그 사실을 누구나 볼 수 있는 [공개 로그](https://docs.sigstore.dev/logging/overview/)에 남기는 방식을 썼기 때문이다. 로그에는 서명한 때도 함께 남는다. 그래서 인증서가 끝난 지 몇 달 뒤에 확인하더라도, 서명하던 때에 [살아 있던 인증서였는지](https://docs.sigstore.dev/about/security/)를 가릴 수 있다. 오래 보관할 열쇠가 없으니 잃어버릴 것도 없어서 공개된 프로젝트에 잘 맞는다.

### 우리 이미지에 서명하기

새싹농장의 이미지는 바깥에 내놓는 것이 아니다. 이름과 다이제스트가 공개 로그에 남는 것도 바라지 않는다. 이럴 때는 열쇠 한 쌍을 만들어 쓴다. [5장](/study/kubernetes/05-dockerfile)에서처럼 연습용 레지스트리를 띄우고 이미지를 올린다.

```bash
docker run -d --name registry -p 127.0.0.1:5001:5000 registry:3
docker tag farm-api:1.0 localhost:5001/farm-api:1.0
docker push localhost:5001/farm-api:1.0
```

```text
…
1.0: digest: sha256:f2520921e460e715df99a1da7ba69641199bd643f0483975aad8e716f4f202a5 size: 856
```

서명할 대상은 태그가 아니라 끝줄의 다이제스트다. 태그에 서명하면 그 사이에 옮겨 간 다른 이미지에 서명할 수도 있다. 값은 굽는 사람마다 다르니 자기 화면에 나온 것을 넣는다.

```bash
IMAGE=localhost:5001/farm-api@sha256:f2520921e460e715df99a1da7ba69641199bd643f0483975aad8e716f4f202a5
cosign generate-key-pair
cosign signing-config create --out private-signing.json
cosign sign --key cosign.key --signing-config private-signing.json $IMAGE
cosign verify --key cosign.pub --rekor-threshold=0 $IMAGE
```

```text
Private key written to cosign.key
Public key written to cosign.pub

Signing artifact...
Pushing signature to: localhost:5001/farm-api

WARNING: Skipping tlog verification is an insecure practice …

Verification for localhost:5001/farm-api@sha256:f2520921… --
The following checks were performed on each of these signatures:
  - The cosign claims were validated
  …
  - The signatures were verified against the specified public key
…
```

`generate-key-pair`는 개인 키를 잠글 암호를 묻는다. `sign`까지가 빌드 서버의 일이고, 마지막의 `verify`는 공개 키만 받은 쪽의 일이다. `private-signing.json`은 바깥 서비스를 하나도 적지 않은 설정 파일이다. 확인할 때 붙인 `--rekor-threshold=0`은 공개 로그의 기록을 요구하지 않는다는 뜻이어서, 그만큼 확인이 약해진다는 경고가 나온다. 로그에 남기지 않기로 했으니 치르는 값이다.

::: warning 열쇠로 서명해도 공개 로그에 남는다
cosign은 3부터 `--key`를 주어도 [기본으로 공개 서비스를 쓴다](https://github.com/sigstore/cosign/blob/main/CHANGELOG.md). `--signing-config` 없이 서명하면 사내 이미지의 이름과 다이제스트가 누구나 볼 수 있는 로그에 올라가고, 한번 올라간 것은 지울 수 없다. 옛 글의 `cosign sign --key cosign.key …`만 보고 따라 치지 않는다.
:::

이제 걱정하던 일을 일으켜 본다. 누가 레지스트리에 들어와 1.0을 다른 이미지로 바꿔 놓았다고 치고, 2.0에 1.0이라는 이름표를 붙여 올린다.

```bash
docker tag farm-api:2.0 localhost:5001/farm-api:1.0
docker push localhost:5001/farm-api:1.0
cosign verify --key cosign.pub --rekor-threshold=0 localhost:5001/farm-api:1.0
```

```text
…
1.0: digest: sha256:185c7957413b348eafcaec2a3b2fb991a72868db2608993abbdc99f8b1062b86 size: 856

…
Error: no signatures found
```

이름은 여전히 1.0이고 레지스트리도 그대로인데 확인에서 걸렸다.

![빌드 서버가 서명한 이미지는 확인을 통과하고, 태그를 다른 이미지로 옮긴 뒤에는 서명이 없어 거절되는 순서](/images/study-kubernetes/47-signature-light.png)
![빌드 서버가 서명한 이미지는 확인을 통과하고, 태그를 다른 이미지로 옮긴 뒤에는 서명이 없어 거절되는 순서](/images/study-kubernetes/47-signature-dark.png)

서명은 이름표가 아니라 다이제스트에 묶여 있다. 6번에서 이름표가 옮겨 가도 서명은 따라가지 않으므로, 8번에서 돌아온 이미지에는 붙어 있는 것이 없다.

확인을 사람이 손으로 하면 언젠가 빠뜨린다. 쿠버네티스는 파드를 띄울 때 서명을 [스스로 확인하지 않으므로](https://kubernetes.io/docs/tasks/administer-cluster/verify-signed-artifacts/#verifying-image-signatures-with-admission-controller), 저장되기 직전의 문에서 확인하게 한다. 46장의 내장 정책은 매니페스트에 적힌 글자만 보고 레지스트리에 다녀오지는 못한다. 46장 끝에서 남겨 둔 정책 도구가 여기서 필요해진다. Kyverno에는 서명 확인을 맡는 [`ImageValidatingPolicy`](https://kyverno.io/docs/policy-types/image-validating-policy/)가 있고, cosign을 만든 쪽에서 내놓은 [policy-controller](https://docs.sigstore.dev/policy-controller/overview/)도 있다. 정책에 공개 키를 적어 두면 서명이 없거나 다른 열쇠로 서명한 이미지는 파드가 되지 못한다. 둘 다 웹훅으로 돌기 때문에, 확인할 서버가 멈췄을 때 막을지 통과시킬지도 46장의 `failurePolicy`로 함께 정한다.

다 해 보았으면 `docker rm -f -v registry`로 레지스트리를 치우고 `cosign.key`도 지운다. 진짜 개인 키라면 빌드 서버만 닿는 곳에 둔다.

## 2. 알려진 구멍 살피기

서명은 누가 만들었는지만 말한다. 우리가 만든 이미지에도 구멍은 있을 수 있다. [6장](/study/kubernetes/06-small-safe-images)에서 세어 보니 farm-api에는 우리가 쓴 코드 말고도 알파인 패키지가 30개 들어 있었다. 그 가운데 하나에서 취약점이 발견되면 [CVE](https://www.cve.org/)라는 번호가 붙어 공개된다. 이미지에 든 패키지의 목록을 뽑아 이 번호들과 맞춰 보는 도구를 스캐너라고 하고, 여기서는 Trivy를 쓴다.

```bash
docker save farm-api:1.0 -o farm-api.tar
docker run --rm -v "$PWD/farm-api.tar:/scan/farm-api.tar:ro" \
  aquasec/trivy:0.77.0@sha256:6c905f47039ccead7e05e9c452b9a880e02d5a410d7eb6b70fa71fd9f7f54a36 \
  image --input /scan/farm-api.tar --severity HIGH,CRITICAL --exit-code 1
```

이미지를 파일로 꺼내 읽기 전용으로 건넸고, 스캐너의 이미지는 다이제스트로 적었다. 점검 도구도 남이 만든 프로그램이라, 로그인 정보나 도커를 부릴 권한까지 줄 까닭이 없다. 실제로 2026년 3월에 이 도구의 배포 과정이 뚫려 태그가 옮겨진 일이 있었다([보안 스터디 13장](/study/security/13-ci-cd)). 돌리면 취약점 목록부터 150MB쯤 받는다. 풀린 목록은 2GB 가까이 차지했다가 `--rm` 덕에 끝나면 함께 지워진다. 나온 표에서 볼 칸만 남겼다.

```text
/scan/farm-api.tar (alpine 3.25.1)
Total: 4 (HIGH: 4, CRITICAL: 0)

Library         Vulnerability     Severity   Status   Installed   Fixed        Title
busybox         CVE-2026-124747   HIGH       fixed    1.38.0-r9   1.38.0-r12   Heap buffer overflow in wget FTP resume …
busybox-binsh   …
sqlite-libs     CVE-2026-119586   HIGH       fixed    3.54.1-r0   3.54.1-r1    Arbitrary command execution via .recover command
ssl_client      CVE-2026-124747   HIGH       fixed    1.38.0-r9   1.38.0-r12   Heap buffer overflow in wget FTP resume …

Python (python-pkg)
Total: 1 (HIGH: 1, CRITICAL: 0)

setuptools      CVE-2025-47273    HIGH       fixed    70.3.0      78.1.1       Path Traversal Vulnerability in setuptools PackageIndex
```

심각한 것이 다섯 건이라니 가슴이 내려앉지만, 줄을 세지 말고 읽어 본다. CVE 번호가 셋이니 구멍은 다섯이 아니라 셋이다. busybox 하나가 패키지 셋으로 나뉘어 들어 있어 같은 구멍이 세 번 나왔다. `Status`가 모두 `fixed`인 것은 고친 판이 나와 있다는 뜻이고, 그 판이 `Fixed` 칸에 있다.

그다음은 우리가 그 기능을 쓰는지다. busybox의 구멍은 `wget`으로 FTP 내려받기를 이어받을 때 생기는데 farm-api는 그런 일을 하지 않는다. sqlite의 구멍은 `sqlite3`라는 명령줄 도구에 있고 이 이미지에는 그 도구가 없다. 당장 뚫릴 자리는 아니지만, 고친 판이 있으니 올리는 편이 따지는 것보다 빠르다.

보통은 바탕 이미지를 새로 받아 다시 굽기만 해도 된다. 이 글을 쓸 때는 `python:3.14-alpine`이 아직 고친 패키지로 다시 나오지 않아서, Dockerfile의 `USER` 앞에 `RUN apk upgrade --no-cache`를 한 줄 넣어 구웠다. 다시 살피니 넷이 사라지고 setuptools 한 건만 남았다.

### 남은 한 건

마지막 것은 올릴 수가 없다. 이미지에 setuptools를 깐 적이 없기 때문이다. 찾아보니 파이썬의 설치 도구 pip이 제 속에 넣어 다니는 조각이었고, 구멍이 있다는 `PackageIndex` 부분은 그 조각에 들어 있지도 않았다. pip이 새로 나와야 목록에서 사라질 텐데 그게 언제일지는 모른다.

이런 것까지 0으로 만들려다 보면 스캔을 아예 꺼 버리게 된다. 대신 왜 두는지와 언제 다시 볼지를 적는다.

```yaml
# trivyignore.yaml
vulnerabilities:
  - id: CVE-2025-47273
    statement: pip에 딸린 조각이고 구멍이 있는 부분은 들어 있지 않다
    expired_at: 2027-03-31        # 이날이 지나면 다시 나온다
```

이 파일도 `-v`로 `/scan` 아래에 붙이고 [`--ignorefile`](https://trivy.dev/docs/latest/guide/configuration/filtering/)로 가리키면 이 한 건은 넘어간다. 날짜를 지난 날로 바꿔 돌려 보니 다시 걸렸다. 잊어버려도 도구가 되물어 준다.

빌드 서버에서는 `--exit-code 1`이 문지기가 된다. `--severity`에 적어 둔 등급의 취약점이 하나라도 있으면 명령이 실패로 끝나고, 이미지는 레지스트리까지 가지 못한다. 어디까지 막을지는 이 옵션으로 정한다. 같은 이미지를 `CRITICAL`만으로 살피면 0으로 끝난다. `--ignore-unfixed`를 붙이면 고친 판이 없는 것은 빼 준다. 새싹농장은 고친 판이 있는 `HIGH`와 `CRITICAL`만 막고, 예외는 위의 파일로만 받기로 했다.

굽는 날 통과했다고 끝난 것도 아니다. 이미지는 그대로인데 목록이 날마다 자란다. 석 달 전에 올린 뒤로 손대지 않은 앱이 오히려 위험하다. [Trivy Operator](https://aquasecurity.github.io/trivy-operator/latest/)는 클러스터에서 도는 이미지를 주기로 살펴 결과를 오브젝트로 남겨 준다. 도구를 더 들이기 부담스럽다면 레지스트리에 있는 스캔 기능이나, 한 주에 한 번 도는 크론잡으로 시작해도 된다.

## 3. etcd 속의 시크릿

셋째 물음은 비밀번호가 저장될 때 암호화되느냐였다. 21장에서 base64는 암호화가 아니라고 했고, etcd에는 원래 글자가 그대로 들어 있다고 했다. 정말 그런지 연습용 클러스터에서 열어 본다. etcd 파드에 든 `etcdctl`로 `farm-db` 시크릿이 적힌 자리를 읽는다. 옵션 셋은 etcd에 내미는 인증서이고, [51장](/study/kubernetes/51-certificates-access)에서 무엇인지 본다.

```bash
kubectl -n kube-system exec etcd-saessak-control-plane -- etcdctl \
  --cacert=/etc/kubernetes/pki/etcd/ca.crt \
  --cert=/etc/kubernetes/pki/etcd/server.crt \
  --key=/etc/kubernetes/pki/etcd/server.key \
  get /registry/secrets/farm/farm-db | hexdump -C | tail -5
```

```text
000000e0  3a 7b 7d 7d 42 00 12 1c  0a 08 70 61 73 73 77 6f  |:{}}B.....passwo|
000000f0  72 64 12 10 63 68 61 6e  67 65 2d 6d 65 2d 70 6c  |rd..change-me-pl|
00000100  65 61 73 65 1a 06 4f 70  61 71 75 65 1a 00 22 00  |ease..Opaque..".|
00000110  0a                                                |.|
00000111
```

오른쪽에 `password`와 `change-me-please`가 보인다. base64조차 아니다. 이 명령을 칠 수 있는 사람은 이미 관리자이니 놀랄 일이 아니라고 할 수도 있다. 걱정할 것은 이 자료가 파일로 떠돌 때다. [50장](/study/kubernetes/50-etcd-backup)에서 날마다 뜰 etcd의 백업에는 클러스터의 모든 비밀번호가 이 모양으로 들어간다. 백업을 둔 저장소를 볼 수 있는 사람은 쿠버네티스의 권한이 하나도 없어도 읽을 수 있다.

### 저장할 때 암호화하기

API 서버는 etcd에 쓰기 직전에 내용을 잠그고, 읽을 때 풀 수 있다. 무엇을 어떻게 잠글지 파일에 적고 `--encryption-provider-config` 옵션으로 가리킨다. 연습용 클러스터의 API 서버를 고치다 잘못되면 클러스터가 통째로 멈추므로, 여기부터는 따로 띄운 API 서버에서 해 본 결과를 옮긴다.

```yaml
# encryption.yaml
apiVersion: apiserver.config.k8s.io/v1
kind: EncryptionConfiguration
resources:
  - resources: [secrets]
    providers:
      - secretbox:                  # 쓸 때는 맨 위의 방식으로
          keys:
            - name: key1
              secret: …             # head -c 32 /dev/urandom | base64
      - identity: {}                # 잠그지 않은 옛것도 읽는다
```

`providers`는 순서가 뜻을 가진다. 새로 쓸 때는 늘 첫째 것을 쓰고, 읽을 때는 적힌 것 가운데 맞는 것을 찾는다. `identity`는 아무것도 하지 않는 방식이다. 이것을 맨 위에 두면 설정 파일은 있는데 잠기는 것은 하나도 없다.

설정을 켠 다음 `mail`이라는 시크릿을 새로 만들어 etcd에서 읽어 보았다.

```text
00000000  2f 72 65 67 69 73 74 72  79 2f 73 65 63 72 65 74  |/registry/secret|
00000010  73 2f 66 61 72 6d 2f 6d  61 69 6c 0a 6b 38 73 3a  |s/farm/mail.k8s:|
00000020  65 6e 63 3a 73 65 63 72  65 74 62 6f 78 3a 76 31  |enc:secretbox:v1|
00000030  3a 6b 65 79 31 3a d9 49  aa 56 4d 0f 47 a9 e3 f6  |:key1:.I.VM.G...|
…
```

어느 방식과 어느 열쇠로 잠갔는지 적은 머리말만 읽히고 뒤는 알아볼 수 없다. `kubectl get secret`으로는 전과 똑같이 보인다. 그런데 같은 때에 `farm-db`를 다시 읽으니 `change-me-please`가 그대로 나왔다. 잠그는 일은 쓸 때 일어나므로, 켜기 전에 써 둔 것은 누가 다시 쓸 때까지 그대로 남는다.

모두 다시 쓰게 하는 일은 1.37부터 오브젝트 하나로 [시킬 수 있다](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/storage-version-migration/).

```yaml
apiVersion: storagemigration.k8s.io/v1
kind: StorageVersionMigration
metadata:
  name: encrypt-secrets
spec:
  resource:
    group: ""
    resource: secrets
```

넣고 나서 `status.conditions`의 `Succeeded`가 `True`가 되기를 기다렸다가 `farm-db`를 읽으니 이번에는 `k8s:enc:secretbox`로 시작했다. 그보다 앞의 판에서는 `kubectl get secrets -A -o json | kubectl replace -f -`로 같은 일을 한다.

### 열쇠는 어디에 두나

방금 쓴 `secretbox`는 열쇠가 `encryption.yaml`에 글자로 적혀 있다. 백업을 가져간 사람은 막지만, 컨트롤 플레인 노드에 들어온 사람은 열쇠까지 함께 가져간다. 열쇠를 클러스터 밖에 두려면 **KMS**(Key Management Service)를 쓴다. 열쇠를 맡아 두고 잠그고 푸는 일만 대신해 주는 서비스로, 클라우드마다 하나씩 있다.

| 방식 | 열쇠가 있는 곳 | 공식 문서의 평가 |
|---|---|---|
| `aescbc` | 노드의 파일 | 약함, 권하지 않음 |
| `secretbox` | 노드의 파일 | 강함 |
| KMS v2 | 클러스터 밖 | 가장 강함 |

`aescbc`는 옛 글의 예제에 가장 자주 나오지만 지금 [공식 문서](https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/#providers)는 권하지 않는다. 클라우드라면 KMS v2를, 직접 세운 클러스터에서 KMS가 없다면 `secretbox`를 고른다. KMS를 쓴다고 시크릿을 읽을 때마다 바깥에 다녀오는 것은 아니다. API 서버는 [켜질 때](https://github.com/kubernetes/enhancements/tree/master/keps/sig-auth/3299-kms-v2-improvements) 씨앗을 하나 만들어 메모리에 두고, 시크릿마다 쓸 열쇠를 [그 씨앗에서 뽑는다](https://kubernetes.io/docs/tasks/administer-cluster/kms-provider/). KMS에는 씨앗을 잠그러 한 번 다녀올 뿐이다. 잠긴 씨앗은 시크릿과 함께 etcd에 저장된다. API 서버를 다시 켜면 KMS에 물어 그것부터 풀고 옛 시크릿을 읽는다. EKS는 처음부터 이 방식으로 [켜져 있다](https://docs.aws.amazon.com/eks/latest/userguide/envelope-encryption.html).

![잠근 뒤에는 백업을 가져간 사람이 읽지 못하지만, 권한이 있는 사람과 노드에 들어온 사람에게는 보이는 모습](/images/study-kubernetes/47-etcd-encryption-light.png)
![잠근 뒤에는 백업을 가져간 사람이 읽지 못하지만, 권한이 있는 사람과 노드에 들어온 사람에게는 보이는 모습](/images/study-kubernetes/47-etcd-encryption-dark.png)

그림에서 막힌 것은 오른쪽 하나다. 왼쪽 사람은 43장의 권한으로 막아야 하고, 아래쪽은 열쇠를 노드에서 떼어 놓아야 줄어든다. 저장 암호화는 권한을 대신하지 않는다.

열쇠가 생기면 잃어버릴 걱정도 함께 생긴다. 설정에서 열쇠를 빼고 API 서버를 다시 띄워 보니 시크릿을 읽는 요청이 모두 이렇게 끝났고, API 서버는 준비되지 않은 채로 머물렀다.

```text
Error from server (InternalError): Internal error occurred: StorageError: corrupt object, … data from the storage is not transformable revision=0: no matching prefix found
```

etcd 백업을 아무리 잘 떠 두어도 열쇠가 없으면 되살린 시크릿을 읽을 수 없다. 그렇다고 백업 옆에 열쇠를 두면 잠근 뜻이 없어진다. 둘은 따로, 그러나 둘 다 챙긴다.

## 4. 원본은 어디에 두나

`farm-db`의 비밀번호는 21장에서 소라가 명령으로 넣었다. 매니페스트를 Git에 올릴 수 없어서였다. 그래서 새싹농장의 폴더에는 디플로이먼트도 서비스도 롤도 있는데 시크릿만 없다. 클러스터를 새로 세우는 날 이 값을 아는 것은 소라의 기억뿐이다. 원본을 둘 곳은 크게 둘이다.

### 잠가서 Git에

하나는 값만 잠가서 다른 매니페스트와 함께 Git에 두는 것이다. [SOPS](https://getsops.io/docs/)는 YAML의 구조는 두고 고른 칸의 값만 암호화한다. `age1…` 자리에는 [age](https://github.com/FiloSottile/age)라는 도구의 `age-keygen`으로 만든 공개 키를 넣는다.

```bash
sops encrypt --age age1… --encrypted-regex '^(data|stringData)$' \
  farm-db-secret.yaml > farm-db-secret.enc.yaml
```

```yaml
# farm-db-secret.enc.yaml
apiVersion: v1
kind: Secret
metadata:
    name: farm-db
stringData:
    password: ENC[AES256_GCM,data:j/bDwLSYIopfPLBO1B0EYg==,iv:k1/gYUry…,tag:y7Mq9b5I…,type:str]
sops:
    …
```

무엇이 바뀌었는지는 보이고 값은 보이지 않으니 검토도 할 수 있다. 넣을 때는 `sops decrypt farm-db-secret.enc.yaml | kubectl apply -f -`로 풀어서 넣는다. 개인 키가 없으면 풀리지 않는다. 비슷한 일을 하는 [Sealed Secrets](https://github.com/bitnami/sealed-secrets)는 푸는 열쇠를 클러스터 안의 컨트롤러가 갖는다. 잠근 채로 `kubectl apply`를 하면 컨트롤러가 풀어 시크릿을 만든다. 잠근 사람조차 다시 풀 수 없는 대신, 클러스터를 새로 세울 때 그 열쇠를 옮기지 않으면 Git에 있는 것을 모두 못 쓰게 된다.

어느 쪽이든 클러스터 밖에 새 서비스를 들일 필요가 없어서 시작하기 쉽다. 대신 값을 바꾸는 일은 사람이 한다. 떠난 사람이 옛 커밋과 열쇠를 갖고 있을 수 있으니, 누가 나가면 열쇠만이 아니라 비밀번호까지 새로 바꾼다.

### 바깥 저장소에

다른 하나는 비밀값만 맡아 주는 서비스에 두는 것이다. AWS의 Secrets Manager나 HashiCorp Vault가 그렇다. 누가 읽을 수 있는지를 따로 정하고, 읽은 기록이 남고, 정해 둔 날마다 비밀번호를 바꿔 주기도 한다. 그러면 거기에 든 값을 파드까지 옮겨 줄 것이 필요하다.

[External Secrets Operator](https://external-secrets.io/latest/introduction/overview/)는 클러스터에서 돌면서 바깥의 값을 읽어 시크릿을 만들어 준다. 사람이 적는 것은 어디서 무엇을 가져올지뿐이다.

```yaml
apiVersion: external-secrets.io/v1
kind: ExternalSecret
metadata:
  name: farm-db
spec:
  refreshInterval: 1h0m0s         # 한 시간마다 다시 읽는다
  secretStoreRef:
    kind: SecretStore
    name: aws                     # 어느 저장소에 어떤 신분으로 갈지는 여기에
  target:
    name: farm-db                 # 만들어 줄 시크릿
  data:
    - secretKey: password
      remoteRef:
        key: farm/db              # 저장소에서의 이름
        property: password
```

값이 한 글자도 없으니 이 파일은 Git에 그대로 올린다. 저장소에 갈 때 내미는 신분은 [44장](/study/kubernetes/44-service-accounts)에서 본 방법으로 서비스 어카운트에 이어 준다. 여기에 다시 액세스 키를 시크릿으로 넣으면 비밀값 하나를 지키려고 다른 비밀값을 두는 셈이 된다.

앱은 지금처럼 `farm-db`라는 시크릿을 읽으면 된다. 다만 시크릿이 생기는 이상 etcd에도 들어가므로 3절의 암호화는 여전히 필요하다. etcd에 아예 남기고 싶지 않다면 [Secrets Store CSI Driver](https://secrets-store-csi-driver.sigs.k8s.io/)가 있다. 시크릿을 만들지 않고 바깥의 값을 파드에 볼륨으로 바로 붙여 준다.

![잠근 매니페스트와 External Secrets는 시크릿을 거쳐 파드로 가고, CSI 드라이버는 etcd를 거치지 않고 볼륨으로 가는 모습](/images/study-kubernetes/47-secret-source-light.png)
![잠근 매니페스트와 External Secrets는 시크릿을 거쳐 파드로 가고, CSI 드라이버는 etcd를 거치지 않고 볼륨으로 가는 모습](/images/study-kubernetes/47-secret-source-dark.png)

맨 아랫길이 가장 안전해 보이지만 앱이 파일에서 읽을 줄 알아야 한다. farm-api처럼 환경 변수만 읽는 앱에 쓰려면 시크릿으로도 만들게 해야 하고, 그러면 etcd에 다시 남는다. 도는 동안 바뀐 값을 넣어 주는 기능도 [아직 알파](https://secrets-store-csi-driver.sigs.k8s.io/)다.

| 물음 | 잠가서 Git에 | External Secrets | CSI 드라이버 |
|---|---|---|---|
| 새로 돌볼 것 | 열쇠 | 저장소, 오퍼레이터 | 저장소, 드라이버 |
| etcd에 남나 | 남는다 | 남는다 | 남지 않는다 |
| 환경 변수로 쓰나 | 된다 | 된다 | 따로 맞춰야 된다 |
| 바꾼 값이 들어오는 때 | 다시 넣을 때 | 정한 간격마다 | 파드가 새로 뜰 때 |

새싹농장은 SOPS로 시작하고, 클라우드로 옮기면 External Secrets로 바꾸기로 했다. 시크릿이 바뀌어도 환경 변수로 받은 파드는 다시 띄워야 새 값을 읽는다는 것은 21장에서 본 그대로다.

## 5. 도는 동안 지켜보기

마지막 물음이 남았다. 누가 비밀번호를 읽었는지 나중에 알 수 있는가. 지금은 알 수 없다. `kubectl get secret`은 아무것도 바꾸지 않으므로 이벤트도 남기지 않고, 오브젝트의 어디에도 읽은 사람이 적히지 않는다.

모든 요청이 지나는 곳은 API 서버 하나다. 거기서 누가 언제 무엇을 했는지 한 줄씩 적게 한 것이 **감사 로그**(audit log)다. 직접 세운 클러스터에서는 꺼져 있고, 무엇을 남길지 적은 정책 파일을 주어야 켜진다.

```yaml
# audit-policy.yaml
apiVersion: audit.k8s.io/v1
kind: Policy
omitStages: [RequestReceived]       # 끝난 뒤의 줄만 남긴다
rules:
  - level: None                     # 부품들이 몇 초마다 고치는 것은 뺀다
    resources:
      - group: coordination.k8s.io
        resources: [leases]
      - group: ""
        resources: [events]
  - level: Metadata                 # 읽기만 해도 남긴다
    resources:
      - group: ""
        resources: [secrets, pods/exec]
  - level: Metadata                 # 나머지는 바꾼 것만 남긴다
    verbs: [create, update, patch, delete, deletecollection]
  - level: None
```

요청마다 위에서부터 견주어 [처음 맞는 규칙](https://kubernetes.io/docs/tasks/debug/debug-cluster/audit/#audit-policy) 하나를 따른다. `Metadata`는 누가 언제 무엇에 무슨 동작을 했는지까지만 남기라는 수준이다. 주고받은 내용까지 남기는 수준도 있지만, 시크릿에 그것을 걸면 비밀번호가 로그에 쌓인다. API 서버에는 `--audit-policy-file`로 이 파일을, `--audit-log-path`로 적을 곳을 알려 준다. kind에서는 클러스터를 만들 때 [함께 적어야 한다](https://kind.sigs.k8s.io/docs/user/auditing/).

따로 띄운 API 서버에 이 정책을 걸고, 주소가 다른 세 곳에서 잇달아 명령을 쳤다. 로그는 한 줄이 JSON 하나라서 `jq`로 고른다.

```bash
jq -r 'select(.objectRef.namespace == "farm")
  | [.requestReceivedTimestamp[11:19], .user.username, .verb, .objectRef.resource,
     .objectRef.name, .responseStatus.code, .sourceIPs[0]] | @tsv' audit.log
```

```text
13:11:38   kubernetes-admin   get      secrets       farm-db    200   172.21.0.8
13:11:39   dev                get      secrets       farm-db    403   172.21.0.7
13:11:39   dev                create   deployments   db-check   201   172.21.0.7
13:11:39   kubernetes-admin   get      secrets       farm-db    200   172.21.0.9
```

질문지의 답이 여기에 있다. `farm-db`를 읽은 것은 `kubernetes-admin`이고, `dev`는 읽으려다 403으로 막혔다. 막힌 요청까지 남으니 누가 기웃거렸는지도 보인다. 앱이 도는 클러스터라면 이름이 `system:node:`로 시작하는 줄도 섞여 나온다. 파드에 넣어 주려고 kubelet이 읽은 것이다.

그런데 줄 사이에 읽을 것이 더 있다. 셋째 줄에서 `dev`는 막히자마자 `db-check`라는 디플로이먼트를 만들었다. 43장에서 본 대로 파드를 만들 수 있으면 시크릿을 넣어 로그로 찍을 수 있다. 시크릿을 읽은 줄만 골랐다면 놓쳤을 것이고, 만들고 고친 요청을 함께 남긴 까닭이 이것이다. 첫 줄과 끝 줄은 이름이 같은데 주소가 다르다. 관리자의 파일 하나를 두 곳에서 쓴다는 뜻이고, 로그만으로는 둘이 누구인지 알 길이 없다. 이 이야기는 51장에서 이어진다.

앞 장들이 미뤄 둔 물음도 같은 로그로 풀린다. `replicas`를 `scale`로 바꾼 사람이 누구인지([15장](/study/kubernetes/15-kubectl-apply))는 `patch`나 `update`로 남은 줄에 있다. [28장](/study/kubernetes/28-priority-eviction)에서는 파드를 축출한 것이 누구인지 이벤트만으로 알 수 없었는데, 축출은 `pods/eviction`에 대한 `create`로 적힌다. 노드를 비운 사람의 이름이 파드마다 한 줄씩 남는 셈이다. 45장의 `audit` 라벨이 찾아낸 위반도 그 파드를 만든 줄에 함께 붙는다.

::: warning 켜는 것보다 옮기는 것이 먼저다
감사 로그의 파일은 컨트롤 플레인 노드에 쌓인다. 그 노드에 들어온 사람은 자기 흔적을 지울 수 있다. 로그를 모으는 도구로 [곧바로 밖에 보내 둔다](/study/kubernetes/56-metrics-logs). 켜기 전의 일은 남아 있지 않으니, 사고가 난 다음이 아니라 지금 켠다. 관리형 클러스터에서는 파일 대신 서비스의 설정에서 켠다([52장](/study/kubernetes/52-managed-kubernetes)).
:::

### 컨테이너 안에서 벌어지는 일

감사 로그는 API 서버를 지난 일만 안다. 앱의 구멍으로 누가 파드 안에 들어와 프로그램을 내려받아 돌려도, API 서버를 거치지 않았으니 한 줄도 남지 않는다. 이쪽은 노드의 커널에서 지켜봐야 한다. [3장](/study/kubernetes/03-namespaces-cgroups)에서 본 대로 컨테이너 속의 프로그램도 노드의 커널에 부탁해서 일하기 때문이다.

[Falco](https://falco.org/docs/concepts/event-sources/kernel/)는 [데몬셋](/study/kubernetes/22-daemonset)으로 노드마다 떠서 커널에서 일어나는 일을 보다가, 규칙에 맞으면 알린다. 기본 규칙에는 컨테이너 안에서 터미널이 붙은 셸이 떴다, 비밀번호 파일을 읽었다 같은 것이 [들어 있다](https://falcosecurity.github.io/rules/). [Tetragon](https://tetragon.io/docs/concepts/enforcement/)은 알리는 데서 그치지 않고 그 프로세스를 끝내게 할 수도 있다.

들이기 전에 생각할 것은 누가 그 알림을 볼 것인가다. 소라가 `kubectl exec`로 셸을 띄워도 같은 알림이 온다. 하루에 수십 건씩 울리면 아무도 보지 않게 된다. 이미지마다 늘 하는 일이 정해져 있다는 점을 살려, farm-api에서 처음 보는 프로그램이 돌 때처럼 정말 이상한 것 몇 가지만 남기고 시작한다. 어떤 알림으로 사람을 깨울지는 [보안 스터디 27장](/study/security/27-detection)이 다룬다.

앞의 네 절과 다섯째 절은 하는 일이 다르다. 서명과 스캔과 암호화는 미리 막는 것이고, 감사 로그와 Falco는 막지 못한 것을 알아채는 것이다. 막는 것이 아무리 촘촘해도 언젠가 하나는 뚫리므로 둘 다 있어야 한다. 소라는 질문지의 다섯 칸을 채우고, 오늘 할 수 있는 것과 아직 못 하는 것을 갈라 적어 보냈다.

::: tip 핵심 정리
- 다이제스트는 늘 같은 이미지임을, 서명은 누가 만들었는지를 보장한다. 확인할 때는 누구의 서명이어야 하는지를 함께 적는다.
- cosign 3은 열쇠로 서명해도 기본으로 공개 로그에 기록을 남긴다. 사내 이미지에는 `--signing-config`로 바깥 서비스를 뺀다.
- 스캔 결과는 건수가 아니라 고친 판이 있는지, 우리가 그 기능을 쓰는지로 읽는다. 남기는 것에는 까닭과 기한을 적는다.
- 시크릿은 etcd에 원래 글자 그대로 들어 있다. 저장 암호화를 켠 뒤에는 있던 것을 모두 다시 쓰고, 열쇠는 백업과 다른 곳에 둔다.
- 시크릿의 원본은 잠가서 Git에 두거나 바깥 저장소에 둔다. 시크릿이 만들어지는 길이면 etcd에도 남는다.
- 누가 읽었는지는 감사 로그만 안다. 미리 켜 두고, 노드 밖으로 보내고, 사람마다 다른 이름을 쓰게 한다.
:::

## 문제로 확인하기

::: quiz 확인
배포 전에 공개 키로 서명을 확인하던 빌드가 오늘 갑자기 실패했다. 어제까지는 같은 명령이 통과했다. 레지스트리와 공개 키는 바뀌지 않았다. 가장 먼저 의심할 것은 무엇인가?

```text
$ cosign verify --key cosign.pub --rekor-threshold=0 registry.saessak.example/farm-web:1.4
Error: no signatures found
```

1. 이미지에 심각한 취약점이 새로 알려졌다
2. 공개 키로는 확인할 수 없고 개인 키가 있어야 한다
3. `1.4`라는 태그가 서명하지 않은 다른 이미지로 옮겨졌다
4. 서명의 기한이 하루라서 끝났다

답: 3

서명은 태그가 아니라 다이제스트에 묶여 있다. 누가 같은 이름으로 다른 이미지를 올리면, 확인하는 쪽은 새 이미지의 서명을 찾다가 없다는 답을 받는다. 다시 굽고 서명을 빠뜨린 실수일 수도 있고 침입일 수도 있으니, 지금 `1.4`의 다이제스트를 어제 배포한 것과 견줘 본다.

서명은 취약점과 상관이 없다. 어제 서명한 이미지에 오늘 구멍이 알려져도 서명 확인은 그대로 통과한다.
:::

::: quiz 확인
저장 암호화를 켰다는 클러스터를 넘겨받았다. 설정은 아래와 같고, 방금 만든 시크릿을 etcd에서 읽으니 값이 글자 그대로 보인다. 까닭은 무엇인가?

```yaml
resources:
  - resources: [secrets]
    providers:
      - identity: {}
      - secretbox:
          keys:
            - name: key1
              secret: …
```

1. 새로 쓸 때는 맨 위의 `identity`를 쓰므로 아무것도 잠기지 않는다
2. 시크릿은 다시 쓰기 전까지 잠기지 않으므로 한 번 더 만들면 된다
3. `secretbox`는 권하지 않는 방식이라 API 서버가 건너뛴다
4. etcd에서 직접 읽으면 API 서버가 풀어서 보여 준다

답: 1

쓸 때는 목록의 첫째 방식만 쓴다. `identity`가 맨 위에 있으면 설정 파일이 있어도 암호화는 꺼진 것과 같다. 이 순서는 암호화를 그만두려고 옛것을 풀어 쓸 때나 쓴다. 두 줄의 자리를 바꾸고 있던 시크릿을 모두 다시 쓴다.

2번은 켜기 전에 있던 시크릿의 이야기다. 여기서는 방금 만든 것도 잠기지 않았다. etcd를 직접 읽으면 API 서버를 거치지 않으므로 저장된 모습 그대로 나온다.
:::

::: quiz 확인
`farm-db`의 비밀번호가 바깥에서 쓰인 흔적이 나왔다. 감사 로그에서 그날 밤 `farm`에서 있었던 일을 뽑으니 다음과 같다. 바르게 읽은 것은 무엇인가?

```text
02:10:04   helper   list     secrets       (목록)     403   203.0.113.20
02:11:31   helper   create   jobs          copy-1     201   203.0.113.20
02:12:02   helper   get      pods/exec     farm-api   403   203.0.113.20
```

1. 시크릿을 읽는 요청이 403으로 막혔으니 `helper`는 관계가 없다
2. 잡을 만든 것은 시크릿과 상관없으므로 셋째 줄부터 살핀다
3. `list`는 이름만 보여 주므로 성공했더라도 값은 새지 않았다
4. `copy-1`이 시크릿을 넣은 파드를 띄웠을 수 있으니 그 잡의 내용과 로그부터 본다

답: 4

파드를 만들 수 있는 사람은 그 네임스페이스의 시크릿을 파드에 넣어 볼 수 있다. 직접 읽기가 막힌 지 1분 만에 잡을 만들었으니 가장 의심스러운 줄이다. 잡이 지워지기 전에 매니페스트와 로그를 떠 두고, 비밀번호는 바로 바꾼다.

`list`의 답에는 값이 모두 들어 있다. 403으로 막혀서 새지 않은 것이지, `list`라서 안전한 것이 아니다. 셋째 줄도 막힌 요청이라 여기서 얻어 간 것은 없다.
:::

## 다음 챕터

[kubeadm으로 클러스터 세우기](/study/kubernetes/48-kubeadm)부터는 앱이 아니라 클러스터를 돌본다. kind가 1분 만에 해 준 일을 하나씩 풀어 보고, 진짜 서버에서는 무엇을 직접 해야 하는지 본다.
