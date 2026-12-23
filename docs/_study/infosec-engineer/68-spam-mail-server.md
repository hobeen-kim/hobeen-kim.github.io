---
title: "스팸과 메일 서버 보안"
description: "보낸 사람을 속인 메일을 SPF, DKIM, DMARC로 가려내고, RBL과 SpamAssassin으로 스팸을 거르고, sendmail의 access 설정과 로그로 열린 릴레이를 찾아 막는다."
date: 2026-12-22
tags: [정보보안기사, 어플리케이션 보안, 스팸, SPF, DKIM, DMARC, sendmail]
prev: /study/infosec-engineer/67-email
next: /study/infosec-engineer/69-http-tls
---

# 스팸과 메일 서버 보안

::: info 학습 목표
- 메일을 노리는 공격을 통하는 방법에 따라 구분할 수 있다.
- SPF, DKIM, DMARC가 저마다 메일의 어디를 보는지 설명하고, 판정 결과가 적힌 헤더를 읽을 수 있다.
- 스팸을 거르는 방법을 접속, 봉투, 본문, 배달의 단계로 나눠 비교할 수 있다.
- sendmail의 `access` 파일을 요구에 맞게 쓰고, 열린 릴레이를 찾아 막을 수 있다.
- STARTTLS와 처음부터 TLS로 붙는 방식의 차이를 설명하고, 메일 로그에서 한 통이 지나간 길을 읽을 수 있다.
:::

::: tip 시작하기 전에
봉투의 `MAIL FROM`과 편지지의 `From`이 다를 수 있다는 것, `Received`를 읽는 법은 [67장](/study/infosec-engineer/67-email)에서 배운 것을 이어서 쓴다. DKIM은 [12장](/study/infosec-engineer/12-digital-signature)의 전자서명이다. sendmail과 Postfix의 설정과 로그는 직접 돌린 것이 아니라 공식 문서의 모양을 따른 예시다.
:::

월요일 아침, 소라의 책상에 메일 문제가 셋이나 올라왔다. 민지는 새싹농장에서 모종 대금을 보낼 계좌가 바뀌었다는 메일이 왔다며 전화했다. 보낸 사람은 분명히 `sora@saessak.example`인데 소라는 그런 메일을 쓴 적이 없다. 직원들의 편지함에는 주말 사이 스팸이 수북하다. 게다가 새싹농장이 보낸 견적서가 거래처에서 되돌아온다. 새싹농장의 메일 서버가 스팸을 보내는 서버의 목록에 올랐다는 까닭이 붙어 있다.

셋의 뿌리는 하나다. 메일을 나르는 SMTP는 보내는 사람이 누구라고 하든 묻지 않고 받아서 날라 준다. 그래서 확인하는 일을 바깥에 덧붙여야 한다. 누가 우리 이름을 쓰는지는 DNS에 적어 두고, 우리에게 오는 것은 단계마다 거르고, 우리 서버가 날라 줄 상대는 설정으로 좁힌다.

실기에서 힘을 실을 장이다. 살펴본 서른두 회차에서 일곱 문항이 나왔는데, 넷이 sendmail의 릴레이 제한이고 셋이 SPF와 DKIM이다.

## 1. 메일을 노리는 공격

메일은 누구나 보낼 수 있고 받는 쪽은 막을 새 없이 편지함에 쌓인다. 공격자에게는 회사 안쪽까지 닿는 문이 언제나 열려 있는 셈이다. 그 문으로 들어오는 방법은 무엇이 있어야 통하느냐에 따라 갈린다.

열어 보기만 해도 당하는 것이 액티브 콘텐츠 공격(active content attack)이다. 메일이 웹 페이지처럼 HTML로 되어 있으면 그 안에 스크립트를 넣을 수 있고, 메일 프로그램이 그것을 실행해 주면 읽는 순간 공격이 시작된다. 첨부를 열어야 통하는 것은 트로이 목마([25장](/study/infosec-engineer/25-malware))다. `견적서.pdf.exe`처럼 문서인 척하는 실행 파일이나 매크로가 든 문서([27장](/study/infosec-engineer/27-client-security))로 온다. 메일 프로그램의 빈틈을 노리는 것도 있다. 제목이나 첨부 파일의 이름을 아주 길게 적어 프로그램이 준비한 자리를 넘치게 하는 버퍼 오버플로([37장](/study/infosec-engineer/37-memory-attacks))다.

내용이 아니라 양으로 밀어붙이기도 한다. 한 사람이나 한 서버에 메일을 쏟아부어 편지함과 디스크를 채우는 메일 폭탄(mail bomb)이다.

사람을 속이는 공격은 보낸 사람의 이름에서 시작한다. 민지가 받은 메일처럼 보낸 사람 자리에 남의 이름을 적는 것을 이메일 스푸핑(email spoofing)이라고 한다. [55장](/study/infosec-engineer/55-sniffing-spoofing)의 다른 스푸핑처럼 확인하지 않고 믿는 틈을 노린 것이고, 그렇게 얻은 믿음으로 돈이나 비밀번호를 내놓게 하면 [22장](/study/infosec-engineer/22-access-control-attacks)의 피싱이 된다.

| 공격 | 통하는 조건 | 막는 방법 |
|---|---|---|
| 액티브 콘텐츠 | 메일을 열기만 해도 됨 | 스크립트 실행을 끔, 글자로만 보기 |
| 트로이 목마 | 첨부를 열어야 함 | 실행 파일 첨부 차단, 백신 |
| 버퍼 오버플로 | 메일 프로그램에 빈틈이 있어야 함 | 패치 |
| 메일 폭탄 | 받는 양에 한도가 없어야 함 | 크기와 접속 수 제한 |
| 이메일 스푸핑 | 받는 쪽이 보낸 사람을 확인하지 않아야 함 | SPF, DKIM, DMARC |

앞의 넷은 받는 쪽의 프로그램과 설정으로 막는다. 마지막 하나는 혼자 막을 수 없다. 이름의 주인이 확인할 거리를 내놓아야 받는 쪽이 견주어 볼 수 있기 때문이다.

## 2. SPF, DKIM, DMARC

### 보낸 서버의 주소를 보는 SPF

새싹농장의 메일은 `mail` 한 대에서만 나간다. 이 사실을 누구나 볼 수 있는 곳에 적어 두면, 다른 주소에서 새싹농장의 이름으로 온 메일은 가짜라고 가려낼 수 있다. 이것이 **SPF**(Sender Policy Framework)다. 적는 곳은 DNS의 TXT 레코드다. TXT는 도메인에 글 한 줄을 적어 두는 레코드로, [75장](/study/infosec-engineer/75-dhcp-dns)에서 다른 레코드와 함께 배운다.

```text
saessak.example.   IN TXT   "v=spf1 ip4:203.0.113.20 mx -all"
```

우리 도메인의 메일은 203.0.113.20이나 MX 레코드가 가리키는 서버에서만 나가고 나머지는 모두 가짜라는 뜻이다. 지금은 둘 다 `mail`을 가리킨다. 받는 서버는 접속해 온 상대의 IP 주소와 봉투의 `MAIL FROM`에 적힌 도메인을 가지고 이 줄을 찾아본다. 민지에게 온 메일은 198.51.100.23에서 접속해 봉투에 `sora@saessak.example`이라고 적었다. 목록에 없는 주소이니 실패(fail)다.

줄은 왼쪽부터 견주다가 [처음 맞는 것에서 멈춘다](https://www.rfc-editor.org/rfc/rfc7208.html#section-4.6.2). 그래서 무엇에나 맞는 `all`은 맨 끝에 둔다. 표의 위 세 줄은 보내도 되는 서버를 적는 말이고, 아래 두 줄은 나머지를 어떻게 볼지 정하는 말이다.

| 적는 말 | 뜻 |
|---|---|
| `ip4:`, `ip6:` | 이 주소나 대역에서 나간다 |
| `a`, `mx` | 도메인의 A, MX 레코드가 가리키는 서버에서 나간다 |
| `include:` | 그 도메인의 SPF가 통과시키는 곳에서도 나간다 |
| `-all` | 나머지는 실패(fail) |
| `~all` | 나머지는 의심(softfail) |

`~all`은 가짜 같지만 단정하지는 않겠다는 뜻이다. `include:`는 메일 발송을 다른 회사에 맡겼을 때 쓴다. 가져오는 것은 통과뿐이라서, 그쪽 줄의 끝에 `-all`이 있어도 우리 줄의 다음 말로 넘어간다. 한 도메인에는 SPF 레코드를 하나만 둔다. 둘이 있거나, `include:`처럼 DNS를 다시 묻게 하는 말이 열 번을 넘으면 오류(permerror)가 된다.

SPF에는 빈틈이 있다. 보는 것이 봉투와 주소뿐이라는 점이다. 공격자가 봉투에는 자기 도메인을 적고 편지지의 `From`에만 소라의 주소를 적으면 SPF는 통과한다. 반대로 정상 메일도 받는 사람이 다른 주소로 자동 전달하게 해 두면, 마지막에 접속한 서버가 우리 것이 아니라서 실패한다.

### 서명을 보는 DKIM

그렇다면 주소가 아니라 메일에 표시를 해 두면 어떨까? **DKIM**(DomainKeys Identified Mail)은 메일을 내보내는 서버가 도메인의 개인키로 서명해 헤더에 붙이는 방법이다. 소라가 보내는 메일마다 `mail`이 이런 헤더를 단다.

```text
DKIM-Signature: v=1; a=rsa-sha256; c=relaxed/relaxed; d=saessak.example; s=s2027;
        h=from:to:subject:date; bh=i2yjih07+1lHmLcWGAIuxvogOwq33PkniutWDjUmVoY=;
        b=Kd0vRk3...
```

`d`는 서명한 도메인, `a`는 알고리즘이다. SHA-256으로 해시하고 RSA로 서명했다. `c`는 옮기는 동안 빈칸이 조금 바뀌어도 같은 글로 볼지를 정하고, `relaxed`면 그렇게 본다. `h`는 함께 서명한 헤더의 목록, `bh`는 본문의 해시값(body hash), `b`가 서명이다. `s`는 선택자(selector)로, 어느 키인지를 가리키는 이름표다.

받는 서버가 서명을 확인하려면 공개키가 있어야 한다. 인증기관도 신뢰의 망도 없이 DNS에서 가져온다. 선택자와 도메인을 이어 `s2027._domainkey.saessak.example`의 TXT 레코드를 물으면 공개키가 나온다.

```text
s2027._domainkey.saessak.example.   IN TXT   "v=DKIM1; k=rsa; p=MIIBIjANBgkqhkiG9w0BAQEF..."
```

도메인의 DNS는 그 도메인의 주인만 고칠 수 있으니, 거기 있는 공개키로 확인되면 그 도메인이 서명한 것이다. 선택자를 두는 까닭은 키를 바꿀 때 드러난다. 새 키를 다른 선택자로 먼저 올려 두면 옛 키로 서명한 메일도 당분간 확인할 수 있다.

본문이 한 글자라도 바뀌면 `bh`가 달라진다. 소라의 메일 본문 한 줄을 해시한 값과, `ready`를 `reedy`로 한 글자 고친 값을 견주어 보았다.

```text
$ printf 'Your FTP address is ready.\r\n' | openssl dgst -sha256 -binary | base64
i2yjih07+1lHmLcWGAIuxvogOwq33PkniutWDjUmVoY=
$ printf 'Your FTP address is reedy.\r\n' | openssl dgst -sha256 -binary | base64
ZVEh1Tx3btopIA5h4dH7LQl/NuZUvfUxR+Xy6t8APGI=
```

그래서 DKIM은 내용만 그대로면 몇 번을 전달해도 통과하지만, 메일링 리스트처럼 중간에서 제목에 머리말을 달거나 본문 끝에 안내를 붙이면 실패한다. 67장의 PGP와도 갈라 둔다. PGP는 사람이 서명하고 받는 사람이 확인한다. DKIM은 서버가 도메인의 이름으로 서명하고 받는 서버가 확인하며, 본문을 암호화하지 않는다.

### 화면의 이름과 맞춰 보는 DMARC

DKIM에도 같은 빈틈이 남는다. 공격자가 자기 도메인으로 서명하고 `d`에 자기 도메인을 적으면 서명은 멀쩡히 통과한다. 두 방법 모두 민지의 눈에 보이는 `From`은 보지 않았기 때문이다. **DMARC**(Domain-based Message Authentication, Reporting, and Conformance)가 그 자리를 메운다. SPF나 DKIM이 통과한 도메인이 `From`의 도메인과 맞는지 보고, 맞지 않으면 어떻게 할지까지 도메인의 주인이 정해 둔다.

![접속한 주소와 봉투는 SPF가, 서명은 DKIM이 보고, DMARC가 두 결과를 편지지의 From과 맞춰 보는 구조](/images/study-infosec-engineer/68-three-checks-light.png)
![접속한 주소와 봉투는 SPF가, 서명은 DKIM이 보고, DMARC가 두 결과를 편지지의 From과 맞춰 보는 구조](/images/study-infosec-engineer/68-three-checks-dark.png)

왼쪽의 네 줄이 메일 한 통에서 이름이나 주소가 적힌 자리다. SPF는 위의 둘을, DKIM은 셋째를 본다. DMARC는 둘의 결과를 받아 넷째와 견준다. 도메인이 맞는 것을 정렬(alignment)이라고 하고, SPF와 DKIM 가운데 하나만 통과하고 정렬되면 DMARC도 통과다. 메일 네 통으로 확인해 보자.

| 메일 | SPF | DKIM | DMARC |
|---|---|---|---|
| 새싹농장이 보낸 메일 | 통과 | 통과 | 통과 |
| 봉투와 `From`을 모두 속인 메일 | 실패 | 없음 | 실패 |
| `From`만 속인 메일 | 통과 | 없음 | 실패(정렬 안 됨) |
| 정상 메일을 자동 전달한 것 | 실패 | 통과 | 통과 |

셋째 줄이 DMARC가 필요한 까닭이고, 넷째 줄이 DKIM을 함께 쓰는 까닭이다. 규칙은 `_dmarc`라는 이름의 TXT 레코드에 적는다.

```text
_dmarc.saessak.example.   IN TXT   "v=DMARC1; p=reject; adkim=r; aspf=r; rua=mailto:dmarc@saessak.example"
```

`p`가 실패한 메일을 어떻게 해 달라는 정책(policy)이다. `none`은 그대로 두고 보고만 해 달라, `quarantine`은 의심스러우니 스팸함 같은 곳에 떼어 놓아 달라, `reject`는 받지 말아 달라는 뜻이다. 마지막 판단은 받는 서버가 하지만, 이 줄이 있어야 도메인 주인의 뜻을 알고 움직인다. `adkim`과 `aspf`는 정렬을 얼마나 엄하게 볼지 정한다. `r`(relaxed)이면 `news.saessak.example`처럼 같은 조직의 도메인까지 맞은 것으로 보고, `s`(strict)면 똑같아야 한다. `rua`는 받는 서버들이 결과를 모아 보내 줄 주소다.

처음부터 `reject`로 두면 우리가 잊고 있던 정상 메일까지 버려질 수 있다. 설문을 대신 보내 주는 회사처럼 우리 이름으로 보내는 곳이 더 있을지 모르기 때문이다. 그래서 [`none`으로 한 달 넘게 보고를 모아](https://www.rfc-editor.org/rfc/rfc9989.html#section-7.4) 빠진 발송처를 채운 다음 `quarantine`, `reject`로 올린다. 하루 5,000통 넘게 보내는 곳이라면 고를 문제가 아니다. [구글](https://support.google.com/mail/answer/81126)과 [마이크로소프트](https://techcommunity.microsoft.com/blog/microsoftdefenderforoffice365blog/strengthening-email-ecosystem-outlook%E2%80%99s-new-requirements-for-high%E2%80%90volume-senders/4399730)는 그런 발송자에게 셋을 모두 갖추라고 요구한다.

::: warning 교재와 지금이 다른 것
DMARC의 근거가 2026년 5월에 RFC 7489에서 [RFC 9989](https://www.rfc-editor.org/rfc/rfc9989.html)로 바뀌었다. 옛 자료에는 정책을 적용할 비율을 정하는 `pct`가 나오는데 새 표준에서 없어졌고, 시험 중이라는 뜻의 `t=y`가 일부를 대신한다. DKIM에서는 `rsa-sha1`로 서명하는 것이 금지됐고 RSA 키는 [2,048비트 이상을 권한다](https://www.rfc-editor.org/rfc/rfc8301.html). 시험에서 `p`의 세 값과 뜻을 물으면 예전과 똑같이 답한다.
:::

### 판정 결과 읽기

받는 서버는 확인한 결과를 [`Authentication-Results`](https://www.rfc-editor.org/rfc/rfc8601.html)라는 헤더로 남긴다. 민지가 받은 가짜 메일의 원본에 이런 줄이 있었다.

```text
Authentication-Results: mx.customer.example;
        spf=fail smtp.mailfrom=saessak.example;
        dkim=none;
        dmarc=none header.from=saessak.example
```

맨 앞은 확인한 서버의 이름이다. SPF는 실패했고 DKIM 서명은 없었다. 그런데도 메일이 편지함에 들어간 까닭은 마지막 줄에 있다. `dmarc=none`은 새싹농장이 DMARC 레코드를 올려 두지 않았다는 말이다. 앞에서 본 `p=none`과는 글자만 같다. 그쪽은 주인이 그대로 두라고 정한 것이고, 이쪽은 정해 둔 것이 아예 없다. 민지의 서버는 수상하다는 것을 알면서도 어떻게 해 달라는 말이 없어 그냥 넣었다. 소라가 레코드를 올리고 정책을 `reject`까지 높인 뒤에 같은 메일이 오면 `dmarc=fail`이 되고, 민지의 서버는 그 뜻에 따라 편지함에 넣기 전에 거절할 수 있다.

이 헤더도 글자일 뿐이라 보내는 사람이 미리 써넣을 수 있다. 67장의 `Received`처럼 우리 서버의 이름으로 시작하는 것만 믿는다.

세 방법은 보는 곳도, 레코드를 두는 자리도 다르다. 레코드를 올리는 것은 이름의 주인이고, 확인하는 것은 받는 쪽이다.

| 견줄 것 | SPF | DKIM | DMARC |
|---|---|---|---|
| 확인하는 것 | 보낸 서버의 주소 | 도메인의 서명 | `From`과의 정렬 |
| 보는 도메인 | 봉투의 `MAIL FROM` | 서명의 `d` | 편지지의 `From` |
| TXT의 자리 | 도메인 | `선택자._domainkey` | `_dmarc` |
| 실패하기 쉬운 때 | 자동 전달 | 내용이 바뀔 때 | 둘 다 실패하거나 `From`과 다를 때 |

## 3. 스팸을 거르는 방법

셋을 모두 통과했다고 스팸이 아닌 것은 아니다. 스팸을 보내는 사람도 자기 도메인을 사서 SPF와 DKIM을 갖출 수 있다. 그래서 받는 서버는 메일이 들어오는 단계마다 다른 거름망을 둔다.

![들어온 메일이 접속, 봉투, 본문, 배달의 네 단계를 지나 편지함에 닿는 그림](/images/study-infosec-engineer/68-filter-stages-light.png)
![들어온 메일이 접속, 봉투, 본문, 배달의 네 단계를 지나 편지함에 닿는 그림](/images/study-infosec-engineer/68-filter-stages-dark.png)

앞 단계에서 거를수록 서버의 힘이 덜 든다. 본문까지 받지 않고 끊을 수 있기 때문이다. 뒤로 갈수록 볼 것이 많아져 정확해진다. 접속 칸의 `sendmail access`는 4절에서 볼 설정 파일인데, 접속한 주소뿐 아니라 봉투의 주소로도 거른다.

### 접속과 봉투에서 거르기

맨 앞에서 쓰는 것이 **RBL**(Real-time Blackhole List, 실시간 차단 목록)이다. 스팸을 보낸 서버의 IP 주소를 모아 둔 것으로, DNS에 물어볼 수 있어 DNSBL이라고도 한다. 주소를 거꾸로 적고 목록의 도메인을 붙여 물으면, 올라 있을 때만 [답이 돌아온다](https://www.rfc-editor.org/rfc/rfc5782.html).

```text
198.51.100.23을 rbl.example에 물을 때

23.100.51.198.rbl.example.   IN A   127.0.0.2
```

127.0.0.2는 갈 수 있는 주소가 아니라 목록에 있다는 표시다. 새싹농장의 견적서가 되돌아온 것도 거래처의 서버가 203.0.113.20을 이런 목록에서 찾았기 때문이다. 까닭을 고친 다음 목록을 운영하는 곳에 빼 달라고 신청해야 한다.

상대의 주소에 이름이 있는지도 이때 본다. DNS에서 주소로 이름을 거꾸로 찾는 역방향 조회([75장](/study/infosec-engineer/75-dhcp-dns))를 해 보는 것이다. 67장의 가짜 메일에 적혀 있던 `unknown`이 이름을 찾지 못했다는 표시다. 구글은 메일을 보내는 서버의 주소에 [이름을 등록해 두라고](https://support.google.com/mail/answer/81126) 요구한다. 이름 없는 주소에서 온 메일은 그만큼 의심을 산다.

회색 목록(greylisting)은 봉투를 받는 단계에서 쓴다. 처음 보는 상대에게 [지금은 안 된다는 4번대 응답](https://www.rfc-editor.org/rfc/rfc6647.html)을 돌려준다. 정상 서버는 조금 뒤 다시 보내지만, 스팸을 뿌리는 프로그램은 다시 오지 않는 일이 흔하다. 대신 처음 거래하는 사람의 메일이 늦게 도착한다.

### 본문을 보고 점수를 매기는 SpamAssassin

접속과 봉투가 멀쩡하면 내용을 읽어야 한다. [SpamAssassin](https://spamassassin.apache.org/)은 규칙마다 점수를 매겨 더하고, 문턱을 넘으면 스팸이라고 표시한다. 편지함에 쌓인 스팸 하나의 헤더에는 점수와 걸린 규칙의 이름이 적혀 있었다.

```text
X-Spam-Flag: YES
X-Spam-Status: Yes, score=8.5 required=5.0 tests=BAYES_99,HTML_IMAGE_ONLY_08,
        RCVD_IN_PBL autolearn=no version=4.0.2
```

문턱 5.0에 8.5점이 나왔고, 점수를 준 규칙이 셋이다. `RCVD_IN_PBL`은 거쳐 온 주소가 블랙리스트에 있다는 것이고, `HTML_IMAGE_ONLY_08`은 본문에 글은 거의 없고 그림만 있다는 것이다. `BAYES_99`는 베이즈 필터의 판정이다. 사람이 스팸으로 표시한 메일과 그렇지 않은 메일에 어떤 낱말이 얼마나 나오는지 배워 두었다가, 새 메일이 스팸일 확률을 99% 넘게 본 것이다. 이처럼 판정의 근거는 머리글과 본문의 모양, 블랙리스트, 학습한 확률이다.

SpamAssassin은 표시만 할 뿐 메일을 옮기지 않는다. 그 표시를 보고 나누는 것은 배달하는 단계의 **Procmail**이 한다. 규칙 하나는 세 줄로 되어 있다.

```text
:0:
* ^X-Spam-Flag: YES
spam
```

첫 줄은 규칙의 시작이고, `*`로 시작하는 줄이 조건, 마지막 줄이 할 일이다. 머리글에 `X-Spam-Flag: YES`가 있으면 `spam` 편지함에 넣는다. SpamAssassin은 점수를 매기는 도구, Procmail은 나누는 도구라고 갈라 두면 헷갈리지 않는다.

::: warning 교재와 지금이 다른 것
예전에는 화이트도메인 등록이 스팸 대책의 하나였다. 정상으로 메일을 보내는 도메인을 한국인터넷진흥원에 등록하던 제도인데 [2024년 6월 28일에 끝났다](https://spam.kisa.or.kr/spam/na/ntt/selectNttInfo.do?mi=1019&bbsId=1001&nttSn=2361). 지금 그 일은 SPF, DKIM, DMARC가 한다. SpamAssassin이 첨부 파일을 검사하지 않는다는 옛 기출의 답도 이제는 맞지 않는다. 지금은 [문서의 매크로](https://spamassassin.apache.org/full/4.0.x/doc/Mail_SpamAssassin_Plugin_OLEVBMacro.html)를 보는 기능이 있고, 2026년 12월에 나온 4.0.3에는 PDF와 압축 파일을 다루는 기능이 [더해졌다](https://spamassassin.apache.org/news.html). 그래도 백신처럼 악성코드를 잡아내는 도구는 아니다.
:::

광고 메일을 보내는 쪽이 지킬 동의와 표시의 의무는 [95장](/study/infosec-engineer/95-network-act)에서 다룬다.

## 4. sendmail의 접근 설정과 릴레이

### 남의 메일을 날라 주는 열린 릴레이

새싹농장의 서버가 왜 스팸 목록에 올랐을까? 주말 새벽에 은행의 이름을 단 메일 수천 통이 우리 서버를 거쳐 나갔다. 보낸 사람도 받는 사람도 새싹농장과 아무 관계가 없었다.

메일 서버가 받은 메일을 다른 서버로 넘기는 것을 릴레이(relay)라고 한다. 릴레이 자체는 메일 서버가 늘 하는 일이고, 문제는 누구의 것이든 날라 줄 때 생긴다.

![바깥에서 직원에게 오는 메일은 받고, 사무실에서 바깥으로 가는 메일은 내보내고, 바깥에서 바깥으로 가는 메일은 거절하는 메일 서버](/images/study-infosec-engineer/68-relay-light.png)
![바깥에서 직원에게 오는 메일은 받고, 사무실에서 바깥으로 가는 메일은 내보내고, 바깥에서 바깥으로 가는 메일은 거절하는 메일 서버](/images/study-infosec-engineer/68-relay-dark.png)

보내는 쪽이나 받는 사람 가운데 하나는 우리와 관계가 있어야 한다. 셋째 줄처럼 양쪽이 모두 바깥인데도 날라 주는 서버를 **열린 릴레이**(open relay)라고 한다. 스팸을 뿌리는 사람은 이런 서버를 찾아다닌다. 자기 주소는 숨고 메일은 우리 서버의 이름으로 나가기 때문이다. 우리 도메인을 사칭한 메일이라면 더 나쁘다. 우리 서버의 주소에서 나갔으니 SPF까지 통과한다.

sendmail은 [8.9판부터 릴레이를 거절하는 것이 기본](https://raw.githubusercontent.com/freebsd/freebsd-src/main/contrib/sendmail/cf/README)이다. 그런데 새싹농장에서는 출장 간 직원이 바깥에서도 메일을 보낼 수 있게 하려고 설정의 밑그림인 `/etc/mail/sendmail.mc`에 이 줄을 넣어 두었다.

```text
FEATURE(`promiscuous_relay')dnl
```

누구에게나 날라 주던 옛 동작으로 되돌리는 줄이다. 지우고 설정을 다시 만들면, 실제로 쓰이는 `/etc/mail/sendmail.cf`에서 관계없는 상대를 거절하는 줄이 살아난다. 점검할 때는 이 줄이 주석으로 막혀 있지 않은지 본다.

```text
R$*			$#error $@ 5.7.1 $: "550 Relaying denied"
```

바깥에 있는 직원은 주소로 가릴 수 없으니 로그인으로 가린다. 67장에서 민지가 그랬듯 465번이나 587번으로 접속해 `AUTH`로 자기를 밝히면 어디에 있든 날라 준다. 60장의 정책표는 `mail`의 465번을 사무실에만 열었으니, 바깥에서 오는 465번 줄을 방화벽에 더하거나 62장의 VPN으로 들어와 보내게 한다.

### access 파일로 허락과 거절 정하기

주소나 도메인마다 다르게 다루려면 `/etc/mail/access`에 적는다. 소라는 다섯 줄을 적었다.

```text
Connect:192.168.30        RELAY
Connect:198.51.100.141    OK
Connect:198.51.100.23     REJECT
From:ads.example          DISCARD
From:trap.example         ERROR:5.7.1:"550 Mail from this domain is refused"
```

왼쪽은 누구를, 오른쪽은 어떻게 할지다. 차례로 읽으면 사무실의 PC가 맡긴 메일은 바깥으로 날라 주고, 거래처의 서버가 보낸 메일은 받아 주고, 공격자의 주소는 거절한다. 광고를 뿌리는 도메인의 메일은 말없이 버리고, 마지막 도메인은 까닭을 적어 거절한다.

왼쪽의 꼬리표 `Connect:`는 접속해 온 서버, `From:`은 봉투의 보낸 사람, `To:`는 봉투의 받는 사람을 가리킨다. 꼬리표 없이 `192.168.30 RELAY`처럼 적은 옛 꼴을 만나기도 하는데, 지금도 듣지만 더는 권하지 않는다.

| 값 | 하는 일 | 보낸 쪽이 아는가 |
|---|---|---|
| `RELAY` | 받고, 다른 곳으로 날라 준다 | 받았다고 안다 |
| `OK` | 다른 규칙이 막아도 받는다 | 받았다고 안다 |
| `REJECT` | 받지 않고 거절을 알린다 | 거절된 것을 안다 |
| `DISCARD` | 받는 척하고 버린다 | 모른다 |
| `ERROR:` | 적어 둔 번호와 글로 거절한다 | 까닭까지 안다 |

`OK`와 `RELAY`가 헷갈리기 쉽다. 둘째 줄의 거래처 서버는 어느 블랙리스트에 잘못 올라 있어 `OK`로 받아 주기로 했다. 그래도 그 서버가 다른 회사로 가는 메일을 맡기면 거절한다. `OK`는 우리에게 오는 메일을 받아 줄 뿐 날라 주는 허락이 아니다.

`RELAY`는 `Connect:`나 `To:`에만 준다. `From:`에 적힌 주소는 보내는 사람이 마음대로 쓰는 봉투의 글이라, 우리 도메인을 적었다고 날라 주면 누구나 우리 도메인을 적고 들어온다. 그리고 sendmail이 보는 것은 접속과 봉투뿐이다. 화면에 보이는 `From`은 이 파일로 거르지 못한다.

파일을 고친 다음에는 꼭 한 단계가 더 있다. sendmail이 읽는 것은 글로 적은 이 파일이 아니라 찾기 빠르게 바꾼 `access.db`다. 바꾸는 명령은 `makemap`이다.

```bash
makemap hash /etc/mail/access < /etc/mail/access
```

이 파일을 쓰려면 `sendmail.mc`에 ``FEATURE(`access_db')``도 들어 있어야 한다. 하는 일이 비슷해 보이는 파일과도 갈라 둔다. `/etc/aliases`는 누구의 편지함에 넣을지, `/etc/mail/local-host-names`는 어떤 도메인을 우리 것으로 볼지를 정한다.

### 정보를 흘리는 명령 막기

SMTP에는 메일을 보내는 것 말고 묻는 명령도 있다. `VRFY`는 그런 사용자가 있는지, `EXPN`은 메일링 리스트에 누가 들어 있는지 알려 준다. 스팸을 보낼 주소와 비밀번호를 넣어 볼 계정을 공짜로 내주는 셈이라 끈다. `sendmail.cf`에서는 이 한 줄이다.

```text
O PrivacyOptions=authwarnings,novrfy,noexpn,restrictqrun
```

`novrfy`와 `noexpn`이 두 명령을 끈다. `restrictqrun`은 서버에 계정이 있는 일반 사용자가 보내려고 쌓아 둔 메일의 대기열을 함부로 처리하지 못하게 한다. 정보를 흘리는 명령을 한꺼번에 막는 `goaway`도 있지만 `restrictqrun`은 [들어 있지 않으므로](https://raw.githubusercontent.com/freebsd/freebsd-src/main/contrib/sendmail/doc/op/op.me) 따로 적는다.

Postfix를 쓰는 서버라면 같은 일을 하는 설정의 이름이 다르다. 주요정보통신기반시설을 점검하는 상세가이드(2026년판)의 항목과 함께 모아 둔다.

| 점검할 것 | sendmail | Postfix | 항목 |
|---|---|---|---|
| 판과 패치 | 최신판 유지 | 최신판 유지 | U-45 |
| 일반 사용자의 대기열 처리 | `restrictqrun` | `postsuper`의 실행 권한 | U-46 |
| 릴레이 제한 | `access`, 기본 거절 | `smtpd_relay_restrictions` | U-47 |
| `VRFY`, `EXPN` | `novrfy`, `noexpn` | `disable_vrfy_command` | U-48 |

Postfix의 릴레이 제한은 처음부터 우리 망과 로그인한 사용자만 허락하게 되어 있고, `EXPN`은 아예 받지 않는다.

## 5. 암호화 접속과 메일 로그

### STARTTLS와 처음부터 TLS

출장 간 직원이 호텔의 무선랜에서 메일 서버에 로그인한다고 하자. 평문이라면 66장의 FTP처럼 비밀번호가 그대로 보인다. 암호화하는 방법은 언제 TLS를 켜느냐로 갈린다.

STARTTLS는 평문으로 접속한 다음 도중에 바꾸는 방식이다. 서버가 `EHLO`에 답하면서 할 수 있는 일을 늘어놓을 때 `STARTTLS`가 있으면, 클라이언트가 그 명령을 보내 암호화로 넘어간다.

```text
S: 250-mail.saessak.example
S: 250 STARTTLS
C: STARTTLS
S: 220 2.0.0 Ready to start TLS
```

약한 곳은 넘어가기 전이다. 길목에 있는 공격자가 `250 STARTTLS` 줄을 지워 버리면, 클라이언트는 서버가 암호화를 모르는 줄 알고 평문으로 로그인한다. 그래서 TLS로 바꾸지 못하면 접속을 끊도록 클라이언트에 정해 두어야 한다.

다른 방식은 접속하자마자 TLS부터 맺는다. 암시적 TLS라고 하고, 포트가 따로 있다. IMAPS는 993번, POP3S는 995번, 메일을 맡기는 submissions는 465번이다. 평문으로 오가는 순간이 없으니 지워 버릴 줄도 없다. 2018년의 [RFC 8314](https://www.rfc-editor.org/rfc/rfc8314.html)는 사용자의 접속에 이쪽을 앞세우라고 권한다.

서버끼리 메일을 넘길 때는 처음부터 TLS로 붙는 포트가 없다. 25번에서 만나 STARTTLS가 되면 쓰고 안 되면 평문으로 보낸다. 그래서 우리 도메인으로 오는 메일은 반드시 TLS로 보내 달라고 알리는 방법으로 [MTA-STS](https://www.rfc-editor.org/rfc/rfc8461.html)와 [DANE](https://www.rfc-editor.org/rfc/rfc7672.html)이 있다.

::: warning 교재와 지금이 다른 것
465번을 폐지된 포트라고 적은 자료가 있다. 한때 smtps라는 이름으로 등록됐다가 거둬들여진 적이 있어서다. RFC 8314가 이 번호를 submissions라는 이름으로 되살렸고 지금은 587번보다 먼저 권한다. 587번도 당분간 함께 지원한다. 시험에서 메일을 맡기는 포트를 물으면 보기에 587과 465 가운데 무엇이 있는지 보고, 둘 다 있으면 물음이 STARTTLS를 말하는지 처음부터 TLS를 말하는지로 가른다.
:::

### 한 통의 길을 로그에서 잇기

메일 서버는 받을 때와 보낼 때 따로 기록을 남긴다. 소라가 67장에서 받은 민지의 메일에 답장을 보내자, sendmail의 `/var/log/maillog`에 두 줄이 생겼다.

```text
Dec 22 10:31:20 mail sendmail[2263]: 6BM1VKab002263: from=<sora@saessak.example>, size=1432, class=0, nrcpts=1, msgid=<20261222.1031@saessak.example>, proto=ESMTPSA, daemon=MSA, relay=pc11.saessak.example [192.168.30.11]
Dec 22 10:31:22 mail sendmail[2265]: 6BM1VKab002263: to=<minji@customer.example>, delay=00:00:02, xdelay=00:00:01, mailer=esmtp, pri=121432, relay=mx.customer.example. [198.51.100.42], dsn=2.0.0, stat=Sent (Ok: queued as 5E20B)
```

두 줄을 잇는 열쇠는 `6BM1VKab002263`이라는 대기열 ID다. 로그가 뒤섞여 있어도 이 값으로 찾으면 한 통의 기록만 모인다. 읽을 칸은 몇 개 되지 않는다.

- `from=`과 `to=`: 봉투의 보낸 사람과 받는 사람
- `nrcpts`: 받는 사람의 수
- `proto=`: 67장의 `with`와 같은 표시. 소라는 TLS로 접속해 로그인했으므로 S와 A가 붙었다
- `relay=`: `from` 줄에서는 우리에게 맡긴 쪽, `to` 줄에서는 우리가 넘긴 쪽
- `stat=`: 결과. `Sent`는 넘겼다, `Deferred`는 잠깐 실패해 다시 보낸다, `User unknown`은 그런 사람이 없다

같은 이름의 `relay=`가 줄에 따라 반대쪽을 가리키는 것만 조심하면 된다. 이제 주말 새벽의 기록을 읽을 수 있다.

```text
Dec 13 03:12:44 mail sendmail[1841]: 6BCICiQ2001841: from=<notice@bank.example>, size=3120, class=0, nrcpts=48, msgid=<9921@bank.example>, proto=ESMTP, daemon=MTA, relay=[198.51.100.23]
Dec 13 03:12:46 mail sendmail[1843]: 6BCICiQ2001841: to=<park@other.example>, delay=00:00:02, xdelay=00:00:01, mailer=esmtp, pri=1533120, relay=mx.other.example. [198.51.100.90], dsn=2.0.0, stat=Sent (Ok: queued as 80D11)
```

맡긴 쪽은 로그인도 하지 않은(`proto=ESMTP`) 바깥의 198.51.100.23이고, 받는 사람도 바깥의 `other.example`이다. 그런데도 `stat=Sent`, 곧 날라 주었으니 열린 릴레이의 흔적이다. 한 번에 마흔여덟 명에게 보낸 `nrcpts=48`도 사람이 쓴 메일로는 보기 어렵다. 설정을 고친 뒤에 주소를 바꿔 다시 찾아온 시도는 이렇게 남았다.

```text
Dec 22 10:16:11 mail sendmail[2240]: 6BM1GBab002240: ruleset=check_rcpt, arg1=<park@other.example>, relay=[198.51.100.88], reject=550 5.7.1 <park@other.example>... Relaying denied
```

`Relaying denied`는 릴레이 제한이 일하고 있다는 좋은 소식이다. Postfix에서는 같은 일이 다음처럼 적힌다.

```text
Dec 22 10:16:11 mail postfix/smtpd[2310]: NOQUEUE: reject: RCPT from unknown[198.51.100.88]: 454 4.7.1 <park@other.example>: Relay access denied; from=<notice@bank.example> to=<park@other.example> proto=ESMTP helo=<bank.example>
```

거절하는 번호가 sendmail은 550인데 여기서는 454다. Postfix의 처음 설정이 릴레이를 4번대, 곧 지금은 안 된다는 번호로 거절하기 때문이다. 날라 주지 않는 것은 같다. `NOQUEUE`는 대기열에 넣기도 전에 거절했다는 뜻이고, 보낸 메일의 결과는 `status=sent`, `deferred`, `bounced`로 적는다. 여러 장비의 기록을 시각에 맞춰 함께 읽는 법은 [79장](/study/infosec-engineer/79-log-correlation)에서 이어진다.

::: tip 핵심 정리
- SPF는 보낸 서버의 IP 주소를 봉투의 도메인으로, DKIM은 도메인의 서명을 DNS의 공개키로 확인한다. DMARC는 두 결과를 화면의 `From`과 맞춰 보고 실패하면 어떻게 할지(`none`, `quarantine`, `reject`) 정한다.
- 레코드는 이름의 주인이 DNS의 TXT에 올리고 확인은 받는 서버가 한다. 결과는 `Authentication-Results`에 남는다.
- 스팸은 접속(RBL), 봉투(SPF, 회색 목록), 본문(DMARC, SpamAssassin), 배달(Procmail)의 단계에서 거른다. SpamAssassin은 점수를 매기고 Procmail은 나눈다.
- 보내는 쪽과 받는 사람이 모두 바깥인 메일을 날라 주면 열린 릴레이다.
- sendmail의 `access`에서 `RELAY`는 날라 주고, `OK`는 받기만 하고, `REJECT`는 거절을 알리고, `DISCARD`는 말없이 버린다. 고친 뒤 `makemap hash`로 `access.db`를 만들어야 듣는다.
- `VRFY`와 `EXPN`은 `novrfy`, `noexpn`으로 끈다.
- STARTTLS는 평문으로 시작해 바꾸고, 465, 993, 995번은 처음부터 TLS다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2019년 1회 필기
항공사의 상담원이 고객의 메일을 미리 보기 창으로 읽었다. 첨부 파일은 없었고 링크도 누르지 않았는데 PC에서 모르는 프로그램이 돌기 시작했다. 메일의 원본을 보니 HTML 본문 안에 스크립트가 들어 있었다. 이 공격은?

1. 트로이 목마 공격
2. 액티브 콘텐츠 공격
3. 메일 폭탄
4. 열린 릴레이

답: 2

읽기만 했는데 본문 속의 스크립트가 실행됐다. 메일 프로그램이 움직이는 내용을 처리해 주는 것을 노린 액티브 콘텐츠 공격이다. 스크립트 실행을 끄고 글자로만 보게 해서 막는다.

트로이 목마는 사용자가 첨부 파일을 열거나 실행해야 통하는데 첨부가 없었다. 메일 폭탄은 양으로 편지함을 채우는 공격이고, 열린 릴레이는 남의 메일을 날라 주는 서버의 잘못된 설정이다(1절).
:::

::: quiz 기출 2022년 1회 필기
쇼핑몰 `shop.example`이 보낸 것으로 보이는 메일을 받은 서버가 다음 헤더를 남겼다. 바르게 읽은 것은?

```text
Authentication-Results: mx.reader.example;
        spf=pass smtp.mailfrom=bulk-mailer.example;
        dkim=none;
        dmarc=fail header.from=shop.example
```

1. 메일을 보낸 서버의 주소를 `shop.example`의 SPF 레코드가 허락했다
2. `shop.example`이 DMARC 레코드를 올리지 않아 판정하지 못했다
3. 봉투의 도메인은 SPF를 통과했지만 화면의 `From`과 달라 DMARC가 실패했다
4. DKIM 서명을 확인했더니 본문이 중간에 바뀌어 있었다

답: 3

`spf=pass` 옆의 도메인은 `bulk-mailer.example`이다. 봉투에 적힌 그 도메인의 서버에서 온 것은 맞지만, 사용자가 보는 `From`은 `shop.example`이다. 정렬되지 않았고 DKIM 서명도 없으니 DMARC는 실패다.

1번은 SPF가 통과했다는 말만 본 답이다. 어느 도메인으로 통과했는지를 함께 보아야 한다. 레코드가 없으면 `dmarc=none`으로 적히므로 2번도 아니다. `dkim=none`은 서명이 아예 없었다는 뜻이고, 바뀐 것이 드러나면 `dkim=fail`이 된다(2절).
:::

::: quiz 기출 2022년 1회 필기
신문사의 메일 서버에서 SpamAssassin이 메일에 다음 헤더를 붙였다. 이 도구가 점수를 매기는 근거로 보기 **어려운** 것은?

```text
X-Spam-Status: Yes, score=8.5 required=5.0 tests=BAYES_99,HTML_IMAGE_ONLY_08,RCVD_IN_PBL
```

1. 첨부한 프로그램을 가상 컴퓨터에서 실행해 본 결과
2. 거쳐 온 서버의 주소가 블랙리스트에 있는지
3. 스팸과 정상 메일을 학습해 셈한 확률
4. 머리글과 본문에 나타나는 모양

답: 1

SpamAssassin은 머리글과 본문의 규칙, 블랙리스트, 베이즈 필터의 확률에 저마다 점수를 주고 더한다. 헤더의 세 규칙이 차례로 확률(`BAYES_99`), 본문의 모양(`HTML_IMAGE_ONLY_08`), 블랙리스트(`RCVD_IN_PBL`)다.

파일을 실행해 보고 판정하는 것은 샌드박스를 쓰는 다른 장비의 일이다. 옛 기출의 답은 첨부 파일을 아예 보지 않는다는 것이었지만, 지금은 문서의 매크로 같은 것을 보고 점수를 주는 기능이 있다. 그래도 실행해 보지는 않는다(3절).
:::

::: quiz 기출 2013년 2회 필기
학교의 sendmail 서버에서 `/etc/mail/access`를 다음과 같이 고쳤다. 설명으로 **틀린** 것은?

```text
Connect:10.30             RELAY
Connect:198.51.100.144    OK
From:lotto.example        REJECT
From:coupon.example       DISCARD
```

1. 10.30으로 시작하는 주소의 PC는 이 서버를 거쳐 바깥으로 메일을 보낼 수 있다
2. `lotto.example`에서 보낸 메일은 거절되고, 보낸 쪽도 거절된 것을 안다
3. `coupon.example`에서 보낸 메일은 받는 사람에게 전달되지 않는다
4. 198.51.100.144는 이 서버를 거쳐 다른 회사로 메일을 보낼 수 있다

답: 4

`OK`는 다른 규칙이 막더라도 우리에게 오는 메일을 받아 준다는 뜻이다. 다른 곳으로 날라 주는 허락은 `RELAY`라야 한다. 198.51.100.144가 다른 회사로 가는 메일을 맡기면 거절된다.

`REJECT`와 `DISCARD`는 둘 다 전달하지 않지만, 앞의 것은 보낸 쪽에 거절을 알리고 뒤의 것은 말없이 버린다. 고친 다음에는 `makemap hash`로 `access.db`를 다시 만들어야 한다(4절).
:::

::: quiz 기출 2026년 1회 실기 단답형 3점
시청의 sendmail 서버에서 릴레이를 제한하려고 한다. 청사 안의 PC(10.20으로 시작하는 주소)가 바깥으로 보내는 메일은 날라 주고, `spam.example`이 보낸 메일은 보낸 쪽에 알리지 않고 버린다. 아래는 `/etc/mail/access`의 두 줄과, 고친 내용을 적용하는 명령이다. 빈칸을 채워라.

```text
Connect:10.20         (ㄱ)
From:spam.example     (ㄴ)

(ㄷ) hash /etc/mail/access < /etc/mail/access
```

답: ㄱ = RELAY / ㄴ = DISCARD / ㄷ = makemap

`RELAY`는 다른 곳으로 날라 주는 허락이고, `DISCARD`는 받는 척하고 버리는 값이다. 거절을 알려야 한다면 `REJECT`를 쓴다.

`makemap`은 글로 적은 파일을 sendmail이 읽는 `access.db`로 바꾼다. 이 명령을 빠뜨리면 파일을 고쳐도 아무것도 바뀌지 않는다. (ㄱ)에 `OK`를 쓰면 받기만 할 뿐 바깥으로 나르지 않는다(4절).
:::

::: quiz 기출 2026년 2회 실기 서술형 12점
대학의 전산실에 학교 이름으로 온 피싱 메일을 받았다는 신고가 이어졌다. 보낸 사람은 `notice@univ.example`이었지만 학교의 서버에서 나간 메일이 아니었다. 물음에 답하라.

1. SPF가 확인하는 것과, 받는 서버가 무엇을 무엇과 견주는지 쓰라.
2. DKIM이 확인하는 것과, 서명에 쓰는 키와 확인에 쓰는 키, 확인에 쓰는 키를 받는 쪽에 나눠 주는 방법을 쓰라.
3. SPF와 DKIM의 결과를 화면에 보이는 보낸 사람의 도메인과 맞춰 보고 처리 방침까지 정하는 기술의 이름을 쓰고, 그 정책 값 셋의 뜻을 쓰라.

답: 서술

1. 메일을 보낸 서버가 그 도메인이 허락한 서버인지 확인한다. 받는 서버는 접속해 온 상대의 IP 주소를, 봉투의 보낸 사람(`MAIL FROM`) 도메인의 DNS에 TXT 레코드로 올라 있는 SPF의 주소 목록과 견준다.
2. 메일이 그 도메인에서 서명한 것이고 중간에 바뀌지 않았는지 확인한다. 보내는 서버가 도메인의 개인키로 헤더와 본문의 해시에 서명하고, 받는 서버는 공개키로 확인한다. 공개키는 도메인의 주인이 `선택자._domainkey.도메인`의 TXT 레코드에 올려 두고, 받는 서버가 DNS에 물어 가져간다.
3. DMARC다. `none`은 그대로 두고 결과만 보고하기, `quarantine`은 스팸함처럼 의심하는 곳으로 떼어 놓기, `reject`는 받지 않고 거절하기다.

채점 기준(4점씩)

- 1번: 보낸 서버의 IP 주소를 DNS의 SPF 레코드(TXT)와 견준다고 썼다. IP 주소와 DNS 가운데 하나를 빠뜨리면 2점이다.
- 2번: 개인키로 서명하고 공개키로 확인한다는 것과, 공개키를 DNS의 TXT 레코드로 나눠 준다는 것을 모두 썼다. 하나만 쓰면 2점이다.
- 3번: DMARC라는 이름과 세 값의 뜻을 모두 썼다. 이름만 맞거나 값의 뜻을 하나 틀리면 2점이다.

DKIM이 메일을 암호화한다고 쓰면 틀린다. 서명만 붙이므로 본문은 누구나 읽을 수 있다(2절).
:::

::: quiz 기출 2021년 2회 실기 실무형 16점
박물관에 액자를 만들어 주는 업체의 이름으로 청구서가 고쳐졌다는 메일이 왔다. 받은 메일의 헤더와, 업체의 도메인에 올라 있는 DNS 레코드다. 물음에 답하라.

```text
[메일 헤더]
Authentication-Results: mx.museum.example;
        spf=softfail smtp.mailfrom=frame.example;
        dkim=fail header.d=frame.example header.s=m1;
        dmarc=fail header.from=frame.example
Received: from mail.frame.example (unknown [198.51.100.177])
        by mx.museum.example with ESMTP id C2210; Fri, 15 Jan 2027 08:11:37 +0900
DKIM-Signature: v=1; a=rsa-sha256; d=frame.example; s=m1;
        h=from:to:subject:date; bh=9rJ2...; b=Qm71...
From: Order Desk <order@frame.example>
Subject: Revised invoice

[DNS의 TXT 레코드]
frame.example.                 "v=spf1 ip4:198.51.100.32 ~all"
m1._domainkey.frame.example.   "v=DKIM1; k=rsa; p=MIIBIj..."
_dmarc.frame.example.          "v=DMARC1; p=quarantine"
```

1. 박물관의 서버에 메일을 넘긴 주소를 쓰고, SPF가 `fail`이 아니라 `softfail`인 까닭을 쓰라.
2. `a=rsa-sha256`에서 두 알고리즘이 맡은 일과, `dkim=fail`이 뜻하는 것을 쓰라.
3. 업체가 정해 둔 방침대로라면 이 메일은 어떻게 처리되는지 쓰라.
4. 이 메일을 가짜로 보는 근거를 SPF와 DKIM에서 하나씩 들고, 업체가 레코드에서 고칠 것을 쓰라.

답: 서술

1. 198.51.100.177이다. SPF 레코드가 허락한 주소는 198.51.100.32뿐이라 맞지 않는다. 레코드의 끝이 `-all`이 아니라 `~all`이라서, 나머지는 실패로 단정하지 않고 의심스럽다고만 판정한다.
2. SHA-256은 본문과 헤더의 해시값을 구하고, RSA는 그 해시값에 개인키로 서명하고 공개키로 확인하는 데 쓴다. `dkim=fail`은 `m1._domainkey.frame.example`의 공개키로 확인했더니 서명이 맞지 않았다는 뜻이다. 업체의 개인키로 만든 서명이 아니거나 서명한 뒤 내용이 바뀌었다.
3. DMARC의 정책이 `p=quarantine`이므로 스팸함처럼 의심하는 곳으로 떼어 놓는다.
4. SPF에서는 메일을 넘긴 주소가 업체가 허락한 서버가 아니다. DKIM에서는 업체의 공개키로 서명이 확인되지 않는다. SPF의 끝을 `-all`로, DMARC의 정책을 `p=reject`로 고쳐 가짜 메일을 거절하게 한다. 그 전에 보고를 모아 정상 발송처가 빠지지 않았는지 확인한다.

채점 기준(4점씩)

- 1번: 198.51.100.177에 2점, `~all`이 의심으로 판정하게 한다는 까닭에 2점이다.
- 2번: 해시와 서명의 일을 바르게 나눴고, 공개키로 확인했더니 서명이 맞지 않았다는 뜻을 썼다. 한쪽만 쓰면 2점이다.
- 3번: `quarantine`에 따라 스팸함 등으로 떼어 놓는다고 썼다. 거절된다고 쓰면 점수가 없다.
- 4번: SPF와 DKIM의 근거를 모두 쓰면 2점, `-all`이나 `p=reject`로 고친다고 쓰면 2점이다.

`Received`의 이름만 보면 업체의 서버 같지만 `mail.frame.example`은 상대가 스스로 댄 이름이다. 판정에는 괄호 안의 주소를 쓴다(2절).
:::

### 예상 문제

::: quiz 예상 필기
연구소 `lab.example`의 SPF 레코드와, 거기서 가리키는 발송 대행사의 레코드다. 받는 서버의 판정으로 맞는 것은?

```text
lab.example.           "v=spf1 ip4:198.51.100.64/28 include:_spf.sender.example ~all"
_spf.sender.example.   "v=spf1 ip4:192.0.2.32/27 -all"
```

1. 198.51.100.70에서 오면 fail이다
2. 192.0.2.40에서 오면 softfail이다
3. 192.0.2.80에서 오면 fail이다
4. 198.51.100.80에서 오면 softfail이다

답: 4

198.51.100.64/28은 64번부터 79번까지다. 198.51.100.80은 여기에 들지 않고 대행사의 대역에도 없으니 마지막 `~all`에 걸려 softfail이 된다.

3번이 헷갈린다. 192.0.2.32/27은 32번부터 63번까지라 192.0.2.80은 대행사의 레코드에서 `-all`에 걸린다. 그러나 `include`는 통과만 가져오므로 우리 줄의 다음 말로 넘어가고, 결국 `~all`의 softfail이 된다. 198.51.100.70과 192.0.2.40은 허락한 대역에 있으므로 둘 다 pass다(2절).
:::

::: quiz 예상 필기
호텔의 무선랜을 쓰는 출장 직원이 회사 메일 서버에 메일을 맡긴다. 같은 무선랜의 공격자가 서버의 응답에서 `250 STARTTLS` 줄을 지워 버렸다. 이 공격에 당하지 않는 설정은?

1. 587번으로 접속하고, STARTTLS가 되면 쓰고 안 되면 평문으로 보내게 한다
2. 465번으로 접속하고, 처음부터 TLS를 맺게 한다
3. 25번으로 접속하고, `AUTH`로 로그인하게 한다
4. 143번으로 접속하고, 메일을 서버에 둔 채 읽게 한다

답: 2

465번은 접속하자마자 TLS부터 맺으므로 평문으로 오가는 안내가 없다. 지울 줄이 없으니 공격도 통하지 않는다.

1번이 바로 이 공격이 노리는 설정이다. `STARTTLS`가 보이지 않으면 서버가 모르는 줄 알고 평문으로 로그인한다. 587번을 쓰더라도 TLS가 안 되면 끊도록 하면 막을 수 있다. 25번은 서버끼리 메일을 넘기는 포트이고, 143번은 메일을 읽는 IMAP의 평문 포트다(5절).
:::

::: quiz 예상 필기
출판사 `book.example`의 메일 서버에서 뽑은 로그다. 사내의 PC는 172.16.5로 시작하는 주소를 쓴다. 이 서버가 열린 릴레이라는 증거가 되는 메일은? 긴 줄은 필요한 칸만 남겼다.

```text
A001: from=<edit@book.example>, nrcpts=1, relay=[172.16.5.20]
A001: to=<kim@press.example>, relay=mx.press.example., stat=Sent
A002: from=<news@press.example>, nrcpts=1, relay=mx.press.example. [198.51.100.11]
A002: to=<edit@book.example>, relay=local, stat=Sent
A003: from=<win@prize.example>, nrcpts=50, relay=[198.51.100.202]
A003: to=<lee@inbox.example>, relay=mx.inbox.example., stat=Sent
A004: ruleset=check_rcpt, arg1=<lee@inbox.example>, relay=[198.51.100.202], reject=550 5.7.1
```

1. A001
2. A002
3. A003
4. A004

답: 3

A003은 맡긴 쪽(198.51.100.202)도 받는 사람(`inbox.example`)도 바깥인데 `stat=Sent`로 날라 주었다. 한 번에 쉰 명에게 보낸 것도 스팸의 모양이다.

A001은 사내의 PC가 바깥으로 보낸 것이고, A002는 바깥에서 우리 직원에게 온 것이라 둘 다 메일 서버가 할 일이다. A004도 바깥에서 바깥으로 가려던 메일이지만 550으로 거절했으니 거꾸로 릴레이 제한이 일하고 있다는 증거다(4절, 5절).
:::

::: quiz 예상 실기 실무형 16점
방송사 `radio.example`의 메일 서버가 블랙리스트에 올라 보내는 메일이 자꾸 되돌아온다. 사내의 PC는 172.16.40으로 시작하는 주소를 쓴다. 설정과 로그에서 뽑은 것을 보고 물음에 답하라.

```text
[/etc/mail/sendmail.mc]
FEATURE(`access_db')dnl
FEATURE(`promiscuous_relay')dnl

[/etc/mail/sendmail.cf]
O PrivacyOptions=authwarnings

[/var/log/maillog]
Jan 16 02:40:10 mail sendmail[3120]: 70FHeAx1003120: from=<prize@lotto.example>, size=2210, class=0, nrcpts=60, proto=ESMTP, daemon=MTA, relay=[198.51.100.201]
Jan 16 02:40:13 mail sendmail[3122]: 70FHeAx1003120: to=<user1@inbox.example>, delay=00:00:03, mailer=esmtp, relay=mx.inbox.example. [198.51.100.15], dsn=2.0.0, stat=Sent
```

1. 로그에서 무슨 일이 있었는지, 근거가 되는 칸과 함께 쓰라.
2. 원인이 된 설정 줄을 쓰고 어떻게 고칠지 쓰라.
3. 사내의 PC가 보내는 메일만 날라 주고 198.51.100.201의 접속은 거절을 알리며 막도록 `/etc/mail/access`에 쓸 두 줄과, 적용하는 명령을 쓰라.
4. `PrivacyOptions`에 더할 값 두 가지와, 저마다 막는 것을 쓰라.

답: 서술

1. 바깥의 198.51.100.201(`from` 줄의 `relay=`)이 맡긴 메일을, 역시 바깥인 `inbox.example`의 사용자(`to=`)에게 날라 주었다(`stat=Sent`). 우리와 관계없는 두 곳 사이의 메일을 중계한 열린 릴레이이고, 한 번에 60명(`nrcpts=60`)에게 보낸 스팸이다.
2. ``FEATURE(`promiscuous_relay')dnl``이다. 릴레이를 모두 허락하는 줄이므로 지우고, `sendmail.cf`를 다시 만들어 sendmail을 다시 시작한다. sendmail은 기본으로 릴레이를 거절한다.
3. `Connect:172.16.40 RELAY`와 `Connect:198.51.100.201 REJECT`를 적고 `makemap hash /etc/mail/access < /etc/mail/access`를 실행한다.
4. `novrfy`는 사용자가 있는지 묻는 `VRFY`를, `noexpn`은 메일링 리스트의 구성원을 보여 주는 `EXPN`을 막는다. 일반 사용자가 대기열을 처리하지 못하게 하는 `restrictqrun`이나, 정보를 흘리는 명령을 한꺼번에 막는 `goaway`도 답이 된다.

채점 기준(4점씩)

- 1번: 맡긴 쪽과 받는 사람이 모두 바깥이라는 것을 칸을 들어 쓰고, 열린 릴레이나 중계라고 썼다. 스팸을 보냈다고만 쓰면 2점이다.
- 2번: `promiscuous_relay` 줄을 찾아 지운다고 썼다. 줄만 찾으면 2점이다.
- 3번: 두 줄에 2점, `makemap` 명령에 2점이다. `RELAY` 자리에 `OK`를 쓰면 두 줄의 점수가 없다.
- 4번: 값 둘과 저마다 막는 것을 썼다. 하나만 맞으면 2점이다.

고친 뒤에는 로그에 `Relaying denied`가 남는지 확인하고, 블랙리스트를 운영하는 곳에 빼 달라고 신청해야 메일이 다시 전달된다(4절, 5절).
:::

## 다음 챕터

[HTTP와 TLS](/study/infosec-engineer/69-http-tls)에서는 웹이 주고받는 요청과 응답을 읽고, 이 장에서 이름만 부른 TLS가 어떤 차례로 연결을 맺는지 본다.
