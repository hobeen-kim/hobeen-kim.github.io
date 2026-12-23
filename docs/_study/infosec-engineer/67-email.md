---
title: "이메일의 길과 암호화"
description: "메일 한 통이 SMTP로 서버를 거쳐 편지함에 닿는 길을 헤더의 Received로 되짚고, 서명하고 압축해 암호화하는 PGP와 인증서로 믿는 S/MIME을 실제 메시지로 견준다."
date: 2026-12-22
tags: [정보보안기사, 어플리케이션 보안, SMTP, 메일 헤더, PGP, S/MIME, IMAP]
prev: /study/infosec-engineer/66-ftp
next: /study/infosec-engineer/68-spam-mail-server
---

# 이메일의 길과 암호화

::: info 학습 목표
- 메일을 나르는 MUA, MSA, MTA, MDA의 일과 프로토콜, 포트를 짝지을 수 있다.
- SMTP 대화를 명령의 차례대로 쓰고, 봉투의 주소와 화면에 보이는 보낸 사람을 구분할 수 있다.
- `Received` 줄을 아래에서 위로 읽어 메일이 온 길을 되짚고, 믿을 수 없는 줄을 가려낼 수 있다.
- PGP가 서명, 압축, 암호화를 하는 차례와 단계마다 쓰는 키를 설명할 수 있다.
- PGP, S/MIME, PEM이 공개키를 믿는 방법을 비교할 수 있다.
:::

::: tip 시작하기 전에
글은 세션 키로, 세션 키는 공개키로 암호화하는 [9장](/study/infosec-engineer/09-public-key)의 하이브리드 암호와 [12장](/study/infosec-engineer/12-digital-signature)의 전자서명, [13장](/study/infosec-engineer/13-pki)의 인증서를 이어서 쓴다.
:::

민지가 토양 분석 결과를 소라에게 메일로 보냈다. 몇 초 만에 도착했으니 둘 사이에 곧은 선이 하나 놓인 것 같지만, 메일은 그사이 서버를 세 대 거쳤다. 봉하지 않은 편지가 우체국을 옮겨 다닌 셈이다. 거쳐 가는 곳에서는 누구나 꺼내 읽을 수 있고, 보낸 사람 자리에 남의 이름을 적어 넣어도 우체국은 따지지 않는다.

그래서 메일을 받은 소라에게는 물음이 셋 생긴다. 어디를 거쳐 왔을까, 오는 동안 누가 읽지 않았을까, 정말 민지가 보냈을까. 먼저 메일이 가는 길을 따라가며 첫째 물음에 답하고, 그다음 메일 자체를 암호화하고 서명해 나머지 둘에 답한다.

살펴본 필기 스물한 회차 가운데 열일곱 회차에서 이 장의 내용을 물었다. PGP가 열한 문항으로 가장 많고 메일 프로토콜이 일곱 문항으로 그다음이다.

## 1. 메일이 가는 길

민지와 소라의 메일 프로그램 사이에는 이런 곳들이 있다.

![민지의 메일 프로그램에서 두 메일 서버와 편지함을 거쳐 소라의 메일 프로그램에 닿는 길과 프로토콜, 포트](/images/study-infosec-engineer/67-mail-path-light.png)
![민지의 메일 프로그램에서 두 메일 서버와 편지함을 거쳐 소라의 메일 프로그램에 닿는 길과 프로토콜, 포트](/images/study-infosec-engineer/67-mail-path-dark.png)

민지가 쓰는 메일 프로그램이 출발점이다. 사용자 대신 메일을 쓰고 읽어 주는 이 프로그램을 **MUA**(Mail User Agent)라고 한다. 보내기를 누르면 MUA는 민지가 가입한 메일 회사의 서버 `smtp.customer.example`에 메일을 맡긴다. 맡기는 일을 제출이라고 하고, 로그인을 확인하며 제출을 받는 쪽이 **MSA**(Mail Submission Agent)다.

메일을 맡은 서버는 받는 사람의 서버로 메일을 나른다. 서버에서 서버로 나르는 일꾼이 **MTA**(Mail Transfer Agent)이고, sendmail과 Postfix가 여기에 든다. 어느 서버로 가야 하는지는 DNS에 묻는다. 도메인마다 메일을 받는 서버의 이름을 적어 둔 것이 MX 레코드다. `saessak.example`의 MX를 물으면 `mail.saessak.example`이 돌아온다. 레코드를 읽는 법은 [75장](/study/infosec-engineer/75-dhcp-dns)에서 배운다.

새싹농장의 `mail`이 메일을 받으면 소라의 편지함에 넣는다. 이 마지막 배달이 **MDA**(Mail Delivery Agent)의 일이다. 소라가 메일 프로그램을 열어 편지함에서 메일을 꺼내면 길이 끝난다. 꺼내 오는 일을 떼어 MRA(Mail Retrieval Agent)라고 부르기도 한다.

### 넣을 때는 SMTP, 꺼낼 때는 POP3와 IMAP

그림의 화살표를 보면 편지함에 들어갈 때까지는 모두 SMTP(Simple Mail Transfer Protocol)이고 꺼낼 때만 이름이 다르다. SMTP는 보내는 쪽이 상대에게 밀어 넣는 프로토콜이다. 소라의 PC는 밤에 꺼져 있을 수 있으니 언제나 켜져 있는 서버의 편지함에 먼저 넣어 두고, 소라가 필요할 때 꺼내 가게 한 것이다.

꺼내는 방법은 둘이다. POP3(Post Office Protocol)는 편지함에서 내려받고 서버의 것은 보통 지운다. IMAP(Internet Message Access Protocol)은 서버에 그대로 둔 채 본다. 휴대폰에서 읽은 메일이 PC에서도 읽음으로 보이려면 원본이 서버에 있어야 하므로 IMAP이 맞는다.

| 프로토콜 | 포트 | 처음부터 TLS | 하는 일 |
|---|---:|---:|---|
| SMTP | 25 | 없음 | 서버에서 서버로 |
| SMTP 제출 | 587 | 465 | 자기 서버에 맡기기 |
| POP3 | 110 | 995 | 내려받고 지우기 |
| IMAP | 143 | 993 | 서버에 두고 보기 |

둘째 칸의 포트는 평문으로 접속해 도중에 암호화로 바꾸고, 셋째 칸의 포트는 접속하자마자 TLS부터 맺는다. 둘의 차이와 지금의 권고는 [68장](/study/infosec-engineer/68-spam-mail-server) 5절에서 다룬다.

### SMTP의 대화

민지의 메일 프로그램이 메일을 맡길 때 오간 말이다. C가 민지의 프로그램, S가 `smtp.customer.example`이다. 465번에 TLS로 접속한 다음의 대화라서 길목에서는 암호문으로 보인다.

```text
S: 220 smtp.customer.example ESMTP
C: EHLO minji-pc
S: 250-smtp.customer.example
S: 250-SIZE 26214400
S: 250 AUTH PLAIN LOGIN
C: AUTH PLAIN AG1pbmppAE...
S: 235 2.7.0 Authentication successful
C: MAIL FROM:<minji@customer.example>
S: 250 2.1.0 Ok
C: RCPT TO:<sora@saessak.example>
S: 250 2.1.5 Ok
C: DATA
S: 354 End data with <CR><LF>.<CR><LF>
C: From: Minji <minji@customer.example>
C: To: Sora <sora@saessak.example>
C: Subject: Soil test result
C:
C: pH 5.4, organic matter 21 g/kg ...
C: .
S: 250 2.0.0 Ok: queued as 7C1F2a
C: QUIT
S: 221 2.0.0 Bye
```

`EHLO`는 인사이면서 어떤 확장 기능을 쓸 수 있는지 묻는 말이다. 서버가 늘어놓은 기능 가운데 `AUTH`를 골라 로그인한 다음, `MAIL FROM`으로 보내는 주소를, `RCPT TO`로 받는 주소를 댄다. `DATA`에 354가 돌아오면 `From`과 `Subject` 같은 줄이 모인 헤더와 본문을 보내고, 점 하나만 있는 줄로 끝을 알린다. 마지막은 `QUIT`다. 옛 인사인 `HELO`에는 기능을 묻는 뜻이 없다. 응답 번호의 첫 자리는 [66장](/study/infosec-engineer/66-ftp)의 FTP와 읽는 법이 같다. 2는 됐다, 3은 더 보내라, 4는 지금은 안 된다, 5는 안 된다.

시험은 이 차례를 그대로 묻는다. `EHLO`, `AUTH`, `MAIL FROM`, `RCPT TO`, `DATA`, `QUIT`다. 서버끼리 25번 포트에서 나누는 대화도 같은데 `AUTH`만 빠진다. 세상의 모든 메일 서버가 서로 계정을 만들어 둘 수는 없으니 로그인 없이 받아 주는 것이다.

### 봉투와 편지지

대화를 다시 보면 보낸 사람이 두 번 나온다. `MAIL FROM`에 한 번, `DATA` 안의 `From:`에 또 한 번이다. 종이 편지로 치면 앞의 것은 봉투에, 뒤의 것은 편지지에 적은 이름이다. 서버는 봉투만 보고 나르고, 소라의 화면에는 편지지의 이름만 보인다.

SMTP는 두 이름이 서로 달라도, 보낸 사람이 정말 그 주소의 주인인지도 따지지 않는다. 메일에서 남의 이름을 대기 쉬운 까닭이 여기에 있다. 받는 쪽이 이 틈을 메우는 SPF, DKIM, DMARC는 68장에서 배운다. 그 전에 메일이 온 길이라도 확인할 방법이 있다.

## 2. 메일 헤더 읽기

### Received를 아래에서 위로

메일 프로그램에서 원본 보기를 누르면 화면에는 나오지 않던 헤더가 드러난다. 소라가 민지의 메일을 열어 보았다. 긴 줄은 접어 적었다.

```text
Return-Path: <minji@customer.example>
Received: from relay.customer.example (relay.customer.example [198.51.100.40])
        by mail.saessak.example with ESMTPS id 6BM1F7ab002216
        for <sora@saessak.example>; Tue, 22 Dec 2026 10:15:07 +0900
Received: from smtp.customer.example (smtp.customer.example [198.51.100.41])
        by relay.customer.example with ESMTP id 4X9dQk2ZbTz1;
        Tue, 22 Dec 2026 10:15:05 +0900
Received: from minji-pc (unknown [198.51.100.77])
        by smtp.customer.example with ESMTPSA id 7C1F2a;
        Tue, 22 Dec 2026 10:15:03 +0900
From: Minji <minji@customer.example>
To: Sora <sora@saessak.example>
Subject: Soil test result
Date: Tue, 22 Dec 2026 10:15:02 +0900
Message-ID: <20261222101502.7C1F2a@smtp.customer.example>
```

`Received`는 메일을 받은 서버가 찍는 소인이다. 서버는 자기 줄을 [언제나 맨 위에 붙이고](https://www.rfc-editor.org/rfc/rfc5321.html#section-4.4) 이미 있는 줄은 건드리지 않는다. 그래서 가장 아래에 있는 것이 가장 먼저 찍힌 소인이 된다.

![세 서버를 지나는 동안 Received 줄이 맨 위에 하나씩 쌓이고, 읽을 때는 아래에서 위로 올라가는 그림](/images/study-infosec-engineer/67-received-stack-light.png)
![세 서버를 지나는 동안 Received 줄이 맨 위에 하나씩 쌓이고, 읽을 때는 아래에서 위로 올라가는 그림](/images/study-infosec-engineer/67-received-stack-dark.png)

아래에서 위로 읽으면 메일이 온 길이 된다. 10시 15분 3초에 198.51.100.77의 `minji-pc`가 `smtp.customer.example`에 메일을 맡겼다. 2초 뒤 이 서버는 바깥으로 내보내는 일을 맡은 `relay.customer.example`에 넘겼고, 다시 2초 뒤 그 서버가 새싹농장의 `mail`에 전했다. 1절의 그림에는 메일 회사의 서버를 하나만 그렸지만, 이렇게 받는 서버와 내보내는 서버를 따로 두기도 한다.

한 줄은 `from` 누구에게서, `by` 누가, `with` 어떤 방식으로, 언제 받았는지의 차례다. `with` 뒤의 말도 알아 두면 쓸모가 있다. [ESMTP에 S가 붙으면 TLS로, A가 붙으면 로그인하고](https://www.rfc-editor.org/rfc/rfc3848.html) 받았다는 뜻이다. 맨 아래의 ESMTPSA는 민지가 암호화된 연결로 로그인해 맡겼다는 말이고, 가운데의 ESMTP는 회사 안에서 평문으로 넘겼다는 말이다.

### 꾸며 낸 줄 가려내기

같은 날 비료를 대는 거래처의 이름으로 계좌가 바뀌었다는 메일이 왔다. 헤더를 열어 보니 이랬다.

```text
Return-Path: <billing@biryo.example>
Received: from mail.biryo.example (unknown [198.51.100.88])
        by mail.saessak.example with ESMTP id 6BM2gVab002390
        for <sora@saessak.example>; Tue, 22 Dec 2026 11:42:31 +0900
Received: from pc7.biryo.example (pc7.biryo.example [198.51.100.146])
        by mail.biryo.example with ESMTPSA id 3Q81Kd;
        Tue, 22 Dec 2026 11:42:02 +0900
From: Billing <billing@biryo.example>
Subject: Our new bank account
```

아래 줄만 읽으면 거래처의 직원이 자기 회사 서버에 로그인해 보낸 메일 같다. 그런데 소인을 찍은 서버가 어디인지 생각해 보아야 한다. 소라가 믿을 수 있는 것은 우리 서버인 `mail.saessak.example`이 찍은 위의 줄뿐이다. 그 아래는 우리 서버에 닿기 전부터 있던 글이라, 보낸 사람이 미리 써넣어도 알 수 없다.

위의 줄도 두 부분으로 나눠 읽는다. `from` 바로 뒤의 `mail.biryo.example`은 상대가 `EHLO`로 스스로 댄 이름이다. 괄호 안의 198.51.100.88은 우리 서버가 접속해 온 상대에게서 직접 본 주소다. 이름은 꾸밀 수 있어도 이 주소는 응답을 주고받아야 하니 꾸미기 어렵다. 앞의 `unknown`은 이 주소에 붙은 이름이 없다는 말이다. 로그인해서 맡긴 민지의 PC라면 이상할 것이 없지만, 메일을 나르는 회사의 서버라면 이름을 등록해 두는 것이 보통이다. 거래처의 서버라고 댄 이름과 실제 주소가 맞지 않으니, 소라는 메일에 적힌 번호가 아니라 원래 알던 번호로 거래처에 전화를 걸어 확인했다.

헤더의 줄마다 누가 적는지를 알면 무엇을 믿을지도 정해진다.

| 헤더의 줄 | 적는 쪽 | 꾸밀 수 있나 |
|---|---|---|
| 맨 위의 `Received` | 우리 서버 | 괄호 안의 주소는 믿는다 |
| 그 아래의 `Received` | 거쳐 온 서버 | 꾸밀 수 있다 |
| `Return-Path` | 배달한 서버가 봉투에서 옮김 | 봉투를 꾸밀 수 있다 |
| `From`, `Subject`, `Date` | 보낸 사람 | 꾸밀 수 있다 |

화면에 보이는 것은 대부분 마지막 줄의 것이다. 길은 이렇게 되짚을 수 있지만 내용이 새지 않았는지, 정말 그 사람이 썼는지는 헤더만으로 답할 수 없다.

## 3. PGP

### 구간만 잠가서는 모자라다

서버와 서버 사이를 TLS로 암호화하면 될 것 같다. 길목에서 엿듣는 사람은 막힌다. 그러나 메일은 서버마다 멈췄다 간다. 서버는 TLS를 풀어 메일을 디스크에 저장했다가 다음 서버로 보내므로, 거쳐 가는 서버 안에는 평문이 남는다. [3장](/study/infosec-engineer/03-crypto-basics)에서 본 링크 암호화와 같은 처지다. 서버가 뚫리거나 관리하는 사람이 마음을 먹으면 모두 읽힌다.

그러니 메일 자체를 민지의 PC에서 잠그고 소라의 PC에서만 열리게 해야 한다. 3장에서 배운 종단간 암호화다. 필 짐머만이 [1991년에 내놓은](https://www.philzimmermann.com/EN/essays/WhyIWrotePGP.html) 프로그램이 이 일을 했다. 이름은 **PGP**(Pretty Good Privacy)이고, 그 메시지의 모양이 OpenPGP라는 [표준](https://www.rfc-editor.org/rfc/rfc9580.html)이 되었다.

### 서명하고 압축하고 암호화한다

민지가 원하는 것은 둘이다. 소라만 읽을 수 있어야 하고(기밀성), 소라가 민지의 글이라고 믿을 수 있어야 한다(인증). 앞의 것은 9장의 하이브리드 암호로, 뒤의 것은 12장의 전자서명으로 푼다. PGP는 이 둘을 엮고 압축과 글자 바꾸기를 보탠 것이다.

![서명, 압축, 암호화, 세션 키 감싸기, 글자로 바꾸기의 다섯 단계에서 메일의 모양과 쓰는 키가 바뀌는 그림](/images/study-infosec-engineer/67-pgp-steps-light.png)
![서명, 압축, 암호화, 세션 키 감싸기, 글자로 바꾸기의 다섯 단계에서 메일의 모양과 쓰는 키가 바뀌는 그림](/images/study-infosec-engineer/67-pgp-steps-dark.png)

1. 글의 해시값을 구해 민지의 개인키로 서명하고 글에 붙인다.
2. 서명과 글을 함께 압축한다.
3. 이번 메일에만 쓸 세션 키를 난수로 만들어, 압축한 것을 대칭키 암호로 암호화한다.
4. 세션 키를 소라의 공개키로 감싸 암호문 앞에 붙인다.
5. 옛 메일 서버도 옮길 수 있도록 글자로만 된 모양으로 바꾼다.

받은 소라는 거꾸로 간다. 글자를 원래의 바이트로 되돌리고, 자기 개인키로 세션 키를 꺼내고, 세션 키로 암호문을 풀고, 압축을 풀고, 민지의 공개키로 서명을 확인한다. 단계마다 키의 주인이 바뀌는 것이 헷갈리면 9장의 물음으로 돌아간다. 혼자만 할 수 있어야 하는 일이 서명이면 보내는 민지의 개인키가, 읽기면 받는 소라의 개인키가 쓰인다.

차례에도 까닭이 있다. 서명을 안에 넣고 암호화하면 누가 서명했는지도 밖에서 보이지 않는다. 압축은 [서명 뒤, 암호화 앞](https://www.rfc-editor.org/rfc/rfc4880.html#section-2.3)에 온다. 압축하기 전의 글에 서명해 두어야, 소라가 압축을 푼 글과 서명만 보관해도 나중에 다시 확인할 수 있다. 암호화보다 먼저 압축하는 까닭은 실제로 해 보면 드러난다. 센서 기록 16,951바이트를 압축하니 2,420바이트로 줄었다. 같은 기록을 암호화한 다음 압축하자 16,982바이트로 오히려 늘었다. 압축은 되풀이되는 모양을 찾아 줄이는 일인데, 잘 만든 암호문에는 되풀이가 보이지 않는다.

### 메시지를 열어 보면

GnuPG 2.3.3으로 민지의 글에 서명하고 암호화한 다음, 소라의 키로 메시지의 속을 들여다보았다. GnuPG는 OpenPGP를 구현한 공개 프로그램이다. 설명에 필요한 줄만 남겼다.

```text
$ gpg --list-packets note.asc
:pubkey enc packet: version 3, algo 1, keyid 3DF9AC194E70659C
:aead encrypted packet: cipher=9 aead=2 cb=16
:compressed packet: algo=2
:onepass_sig packet: keyid 16E5CD8D9E652797
:literal data packet:
	mode b (62), created 1797925428, name="note.txt",
	raw data: 158 bytes
:signature packet: algo 1, keyid 16E5CD8D9E652797
	digest algo 10, begin of digest 6b 11
```

위가 바깥쪽이라 그림의 단계가 거꾸로 나온다. 첫 줄이 소라의 공개키로 감싼 세션 키다. `keyid`가 소라의 암호화용 키를 가리키고, `algo 1`은 RSA다. 둘째 줄이 암호문으로, `cipher=9`는 AES-256이다. `aead`는 [11장](/study/infosec-engineer/11-mac)에서 본 인증 암호화를 쓴다는 표시라서 암호문이 바뀌면 풀 때 드러난다. 그 안에 압축한 덩어리가 있고, 다시 그 안에 글과 서명이 들어 있다. 서명의 `keyid`는 민지의 키이고 `digest algo 10`은 SHA-512다.

### 누가 이 공개키를 보증하나

소라가 메시지를 풀자 글과 함께 이런 말이 나왔다.

```text
gpg: Good signature from "Minji <minji@customer.example>" [unknown]
gpg: WARNING: This key is not certified with a trusted signature!
gpg:          There is no indication that the signature belongs to the owner.
```

서명은 맞는데 경고가 붙었다. 이 공개키로 확인되는 서명인 것은 틀림없지만, 그 공개키가 정말 민지의 것이라는 보증이 없다는 말이다. 공격자가 자기 키에 민지의 이름을 달아 보냈더라도 첫 줄은 똑같이 나온다.

PGP에는 13장의 인증기관이 없다. 대신 사용자끼리 서로의 공개키에 서명해 준다. 준호는 민지를 직접 만나 공개키가 맞는지 확인하고 거기에 자기 서명을 붙였다. 소라는 준호의 키를 이미 확인했고 준호가 허투루 서명하지 않는다고 믿는다. 그러면 준호의 서명을 거쳐 민지의 키도 믿을 수 있다. 준호가 서명한 민지의 키를 받아 다시 확인하자 경고가 사라졌다.

```text
gpg: Good signature from "Minji <minji@customer.example>" [full]
```

이렇게 아는 사람의 보증이 그물처럼 이어진 것을 **신뢰의 망**(web of trust)이라고 한다. GnuPG는 온전히 믿는 사람이면 하나, 어느 정도 믿는 사람이면 셋이 보증해야 그 키를 믿는다.

### 다섯 기능과 주지 않는 것

시험은 PGP가 하는 일을 다섯으로 정리해 묻는다. 네 가지는 이미 보았고, 하나가 분할과 재조립이다. 큰 메시지를 받지 않는 서버를 위해 여러 조각으로 나눠 보내고 받는 쪽에서 합친다.

| 기능 | 쓰는 것 |
|---|---|
| 인증(무결성, 송신 부인방지 포함) | 전자서명 |
| 기밀성 | 세션 키로 암호화, 공개키로 세션 키 감싸기 |
| 압축 | ZIP |
| 전자우편 호환성 | Radix-64 |
| 분할과 재조립 | 조각마다 붙이는 번호 |

전자우편 호환성은 위의 5번이 하는 일이다. 메일은 본디 영문 글자만 나르도록 만들어져서, 아무 값이나 섞인 암호문을 그대로 실으면 길에서 깨질 수 있다. 그래서 글자로 바꿔 보낸다. Radix-64는 바이트를 글자 64가지로 바꿔 적는 Base64에 오류를 찾는 검사값을 더한 것이다. 앞의 그림에서 `-----BEGIN PGP MESSAGE-----` 아래에 오는 글자들이 그 결과다.

주지 않는 것도 함께 알아 둔다. 서명은 민지가 보냈다는 것을 증명할 뿐 소라가 받았다는 것은 증명하지 못하므로, 소라가 받지 않았다고 잡아떼는 것(수신 부인)은 막을 수 없다. 메일이 사라지거나 늦는 일도 막지 못한다. 그리고 암호화하는 것은 본문과 첨부라서 제목과 받는 사람은 그대로 보인다. 제목에 비밀을 적지 않는다.

::: warning 교재와 지금이 다른 것
1996년에 [문서로 나온 PGP](https://www.rfc-editor.org/rfc/rfc1991.html)는 대칭키로 IDEA, 공개키로 RSA, 해시로 MD5를 썼다. 그래서 AES는 PGP의 알고리즘이 아니라고 답해야 하던 문제도 있었다. 2024년에 나온 지금의 표준은 [AES-128을 반드시 갖추게 하고](https://www.rfc-editor.org/rfc/rfc9580.html) SHA-256과 X25519, Ed25519를 쓰게 한다. IDEA, 3DES, CAST5로 새로 암호화하거나 MD5, SHA-1로 새로 서명하는 것은 막았다. 분할에 쓰던 머리글도 이 표준에서 없어졌다. 시험에서 처음의 PGP나 교재의 PGP를 물으면 IDEA, RSA, MD5로, 지금 표준을 물으면 AES와 SHA-256으로 답한다.
:::

## 4. S/MIME

신뢰의 망은 서로 아는 사람끼리는 잘 돌아가지만 회사에는 맞지 않는다. 직원이 바뀔 때마다 거래처 사람들과 만나 키에 서명을 주고받을 수는 없기 때문이다. 회사에는 이미 공개키의 주인을 보증하는 방법이 있다. 13장의 인증기관이 내주는 X.509 인증서다. **S/MIME**(Secure/Multipurpose Internet Mail Extensions)은 PGP와 같은 일을 하되 상대의 공개키를 인증서로 믿는다.

이름의 MIME은 메일에 글자가 아닌 것을 싣는 약속이다. 영문 글자만 나르던 메일에 싣도록 MIME은 그림이나 문서를 글자로 바꿔 싣고, 무엇을 실었는지 `Content-Type`에 적게 한다. S/MIME은 그 자리에 서명과 암호문을 싣는다. 그래서 S/MIME을 모르는 메일 프로그램에는 낯선 첨부 파일로 보인다.

### 서명한 메일과 암호화한 메일

OpenSSL 3.5.10으로 민지의 메일에 서명하면 이런 모양이 된다. 경계를 나타내는 긴 글자는 줄였다.

```text
Subject: Soil test
Content-Type: multipart/signed; protocol="application/pkcs7-signature"; micalg="sha-256"; boundary="----E628A3"

------E628A3
Content-Type: text/plain

Soil test: pH 5.4

------E628A3
Content-Type: application/pkcs7-signature; name="smime.p7s"
Content-Transfer-Encoding: base64

MIIGJQYJKoZIhvcNAQcCoIIGFjCCBhICAQExDTALBglghkgBZQMEAgEwCwYJKoZI
...
```

글이 그대로 있고, 서명은 `smime.p7s`라는 첨부로 따라온다. S/MIME을 모르는 프로그램에서도 글은 읽을 수 있다. 소라의 인증서로 암호화하면 글도 첨부 속으로 들어간다.

```text
Subject: Soil test
Content-Type: application/pkcs7-mime; smime-type=enveloped-data; name="smime.p7m"
Content-Transfer-Encoding: base64

MIIB0wYJKoZIhvcNAQcDoIIBxDCCAcACAQAxggFrMIIBZwIBADBPMDcxGzAZBgNV
...
```

본문은 알아볼 수 없게 됐지만 `Subject`는 여전히 읽힌다. PGP와 마찬가지로 머리글은 암호화하지 않는 것이 기본이다.

S/MIME이 만드는 메시지는 네 가지로 나눈다. 위의 첫째 보기가 순수 서명, 둘째 보기가 봉인이다.

| 이름 | 담긴 것 | 파일 이름 |
|---|---|---|
| 봉인된 데이터(enveloped) | 암호문과 감싼 세션 키 | `smime.p7m` |
| 서명된 데이터(signed) | 글과 서명을 한데 묶은 것 | `smime.p7m` |
| 순수 서명(clear-signed) | 그대로 둔 글과 서명 | `smime.p7s` |
| 서명과 봉인(signed and enveloped) | 서명한 뒤 봉인한 것 | `smime.p7m` |

서명된 데이터는 글까지 묶어 Base64로 바꾸므로 S/MIME을 모르는 프로그램에서는 글도 읽을 수 없다. 순수 서명과 갈리는 자리가 여기다. 봉인은 세션 키로 글을 암호화하고 받는 사람의 공개키로 세션 키를 감싸는, 9장의 전자봉투 그대로다.

### 인증기관을 믿어야 확인된다

서명을 확인하는 일은 13장의 순서를 따른다. 서명에 함께 실려 온 민지의 인증서를 보고, 그것을 발급한 인증기관을 내가 믿는지 따진다. 인증기관의 인증서를 알려 줄 때와 알려 주지 않을 때를 견주어 보았다. 오류 줄은 까닭만 남겼다.

```text
$ openssl cms -verify -in signed.eml -CAfile ca.pem
CMS Verification successful

$ openssl cms -verify -in signed.eml
CMS Verification failure
Verify error: unable to get local issuer certificate
```

둘째는 서명이 틀려서 실패한 것이 아니다. 민지의 인증서를 누가 내주었는지 알 수 없어 받아들이지 않았다. PGP에서 준호의 서명이 하던 일을 여기서는 인증기관이 한다.

암호화 알고리즘도 달라졌다. 1999년의 [S/MIME 3판](https://www.rfc-editor.org/rfc/rfc2633.html)은 3DES, RC2, SHA-1을 썼지만 [지금의 S/MIME 4.0](https://www.rfc-editor.org/rfc/rfc8551.html)은 AES-GCM과 SHA-256을 쓴다. AES-GCM으로 봉인하면 `smime-type`도 `authEnveloped-data`로 바뀐다. 서비스가 멈추지 않게 하는 가용성이나 악성 메일을 걸러 내는 기능은 예나 지금이나 S/MIME의 일이 아니다.

## 5. PGP, S/MIME, PEM 견주기

셋 가운데 가장 먼저 표준이 된 PEM(Privacy Enhanced Mail)은 가장 엄격하기도 했다. [1993년의 이 표준](https://www.rfc-editor.org/rfc/rfc1421.html)은 온 세상의 인증서를 뿌리 하나 아래에 [층층이 세워](https://www.rfc-editor.org/rfc/rfc1422.html) 중앙에서 관리하려고 했다. 그러나 MIME 메일을 다루지 못했고 널리 쓰이지도 못해서 지금은 이름만 남아 있다. `-----BEGIN CERTIFICATE-----`로 시작하는 인증서 파일을 PEM 형식이라고 부르는 것이 [이 표준에서 온 말](https://www.rfc-editor.org/rfc/rfc7468.html)이다.

지금 쓰는 둘은 하는 일이 거의 같다. 갈리는 것은 상대의 공개키를 누구의 말을 듣고 믿느냐다.

![소라가 준호의 보증을 거쳐 민지의 공개키를 믿는 PGP와 인증기관이 발급한 인증서를 거쳐 믿는 S/MIME](/images/study-infosec-engineer/67-trust-light.png)
![소라가 준호의 보증을 거쳐 민지의 공개키를 믿는 PGP와 인증기관이 발급한 인증서를 거쳐 믿는 S/MIME](/images/study-infosec-engineer/67-trust-dark.png)

모양은 같고 꼭대기에 있는 이가 다르다. 왼쪽은 내가 아는 사람이고 오른쪽은 모두가 믿기로 한 기관이다. 그래서 개인끼리는 PGP가, 인증서를 나눠 줄 수 있는 회사에서는 S/MIME이 쓰기 쉽다.

| 견줄 것 | PGP | S/MIME | PEM |
|---|---|---|---|
| 공개키를 믿는 근거 | 사용자끼리의 서명 | 인증기관의 인증서 | 하나의 뿌리에서 내린 인증서 |
| 표준 문서 | RFC 9580(OpenPGP) | RFC 8551 | RFC 1421~1424 |
| 담는 것 | 글, 파일 | MIME 메일 | 글자 메시지 |
| 지금 | 쓴다 | 쓴다 | 쓰지 않는다 |

셋은 모두 메일 자체를 지키는 방법이다. 메일과 함께 자주 나오는 SSL과 TLS는 이 묶음에 들지 않는다. 서버와 서버 사이처럼 전송하는 구간을 지킬 뿐, 서버에 저장된 메일은 지키지 않는다.

PGP와 S/MIME에도 걱정은 남는다. 세션 키가 메일에 함께 실려 있으므로, 받는 사람의 개인키가 새면 보관해 둔 지난 메일까지 한꺼번에 열린다. 9장에서 본 순방향 비밀성이 없는 것이다. 그래서 개인키는 비밀번호를 걸어 보관하고, 잃어버렸거나 샌 것 같으면 바로 폐지를 알린다.

::: tip 핵심 정리
- 메일은 MUA에서 MSA, MTA를 거쳐 MDA가 편지함에 넣고, 받는 사람은 POP3나 IMAP으로 꺼낸다. 넣을 때까지는 모두 SMTP다.
- 포트는 SMTP 25, 제출 587과 465, POP3 110과 995, IMAP 143과 993이다.
- SMTP의 차례는 EHLO, AUTH, MAIL FROM, RCPT TO, DATA, QUIT다. `MAIL FROM`은 봉투, `From:`은 편지지라서 서로 다를 수 있다.
- `Received`는 아래에서 위로 읽는다. 믿을 수 있는 것은 우리 서버가 붙인 줄에서 괄호 안의 IP 주소다.
- PGP는 서명(보내는 사람의 개인키), 압축, 암호화(세션 키), 세션 키 감싸기(받는 사람의 공개키), 글자로 바꾸기의 차례다.
- PGP는 사용자끼리 보증하는 신뢰의 망을, S/MIME은 인증기관의 X.509 인증서를 믿는다. PEM은 쓰이지 않는 옛 표준이다.
- 어느 쪽도 제목을 가리지 않고, 받은 사람이 받지 않았다고 하는 것을 막지 못한다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2021년 2회 필기
회사 방화벽에서 메일 서버로 오는 접속 가운데 아래 네 가지를 허용하려고 한다. 용도와 포트가 **잘못** 짝지어진 것은?

1. 다른 회사의 메일 서버가 우리에게 메일을 넘기는 접속: TCP 25
2. 직원이 휴대폰에서 메일을 맡기는 접속: TCP 465
3. 직원이 TLS로 IMAP 편지함을 여는 접속: TCP 993
4. 직원이 TLS로 POP3 편지함을 여는 접속: TCP 143

답: 4

143번은 IMAP의 평문 포트다. POP3를 TLS로 여는 포트는 995번이고 평문 포트는 110번이다.

서버끼리 메일을 넘기는 SMTP는 25번을 쓴다. 사용자가 자기 서버에 메일을 맡길 때는 587번이나 처음부터 TLS로 시작하는 465번을 쓴다. 993번은 IMAP의 TLS 포트다(1절).
:::

::: quiz 기출 2020년 2회 필기
구청이 받은 메일의 헤더에서 `Received` 줄만 뽑았다. `mx.gu.example`은 구청의 메일 서버다. 이 메일을 처음 맡긴 컴퓨터가 있던 주소를 알려면 어디를 보아야 하고, 그 값은 얼마나 믿을 수 있는가?

```text
Received: from out3.post.example (out3.post.example [198.51.100.62])
        by mx.gu.example with ESMTPS id 9AF20; Wed, 13 Jan 2027 09:20:44 +0900
Received: from sub1.post.example (sub1.post.example [198.51.100.60])
        by out3.post.example with ESMTP id 71C0D; Wed, 13 Jan 2027 09:20:41 +0900
Received: from notebook (unknown [198.51.100.205])
        by sub1.post.example with ESMTPSA id 5D9E1; Wed, 13 Jan 2027 09:20:38 +0900
```

1. 맨 위의 198.51.100.62이고, 구청의 서버가 적었으므로 믿을 수 있다
2. 맨 아래의 198.51.100.205이고, 구청의 서버가 적은 값이 아니므로 꾸며졌을 수도 있다
3. 맨 아래의 198.51.100.205이고, 표준이 고치지 못하게 했으므로 언제나 믿을 수 있다
4. 가운데의 198.51.100.60이고, 두 서버의 이름이 모두 있으므로 믿을 수 있다

답: 2

서버는 자기 줄을 맨 위에 덧붙인다. 그래서 가장 아래가 가장 먼저 붙은 줄이고, 시각도 9시 20분 38초로 가장 이르다. 처음 메일을 맡긴 컴퓨터는 198.51.100.205에 있었다.

3번이 헷갈린다. 표준은 거쳐 가는 서버에 앞의 줄을 고치지 말라고 할 뿐, 보내는 사람이 처음부터 가짜 줄을 써 넣는 것까지 막지는 못한다. 확실히 믿을 수 있는 것은 구청의 서버가 직접 본 198.51.100.62까지다. 나머지는 `post.example`이 믿을 만한 곳인지에 달려 있다. 1번은 믿을 수 있는 값이지만 처음 맡긴 컴퓨터가 아니라 바로 앞 서버의 주소다(2절).
:::

::: quiz 기출 2021년 1회 필기
어느 연구소의 연구원이 다른 연구소의 팀장에게 PGP로 서명하고 암호화한 메일을 보낸다. 연구원의 컴퓨터에서 일어나는 일을 바르게 늘어놓은 것은?

1. 팀장의 공개키로 서명하고, 압축한 다음, 세션 키로 암호화하고, 세션 키를 연구원의 개인키로 감싼다
2. 연구원의 개인키로 서명하고, 세션 키로 암호화한 다음, 압축하고, 세션 키를 팀장의 공개키로 감싼다
3. 연구원의 개인키로 서명하고, 압축한 다음, 세션 키로 암호화하고, 세션 키를 팀장의 공개키로 감싼다
4. 압축한 다음, 팀장의 공개키로 글 전체를 암호화하고, 암호문에 연구원의 개인키로 서명한다

답: 3

서명은 보내는 연구원만 할 수 있어야 하므로 연구원의 개인키로 한다. 읽는 일은 받는 팀장만 할 수 있어야 하므로 세션 키를 팀장의 공개키로 감싼다. 글 자체는 빠른 대칭키인 세션 키로 암호화한다.

2번은 압축의 자리가 틀렸다. 암호문에는 되풀이되는 모양이 없어 압축해도 줄지 않으므로 압축을 먼저 한다. 4번은 느린 공개키로 글 전체를 암호화한다고 했으니 하이브리드 암호가 아니다. 1번은 두 사람의 키를 맞바꾸었다(3절).
:::

::: quiz 기출 2022년 2회 필기
법률 사무소가 의뢰인과 주고받는 메일에 S/MIME을 쓰기로 했다. S/MIME으로 얻을 수 **없는** 것은?

1. 메일 서버를 관리하는 사람도 첨부한 계약서를 읽지 못한다
2. 계약서가 오는 동안 한 글자라도 바뀌었으면 알아챈다
3. 메일을 보낸 변호사가 나중에 보내지 않았다고 하기 어렵다
4. 메일 서버가 공격을 받아 멈춰도 메일이 제때 도착한다

답: 4

서비스가 멈추지 않게 하는 것은 가용성이고, S/MIME은 이것을 주지 않는다. 암호화와 서명은 메일의 내용을 지키는 일이라 서버가 멈추는 것은 막지 못한다.

1번은 봉인으로 얻는 기밀성, 2번은 서명으로 얻는 무결성, 3번은 서명으로 얻는 송신 부인방지다. 악성 메일을 막는 일도 S/MIME의 기능이 아니다. 공격자도 자기 인증서로 서명한 악성 메일을 보낼 수 있다(4절).
:::

::: quiz 기출 2022년 1회 실기 단답형 3점
메일을 암호화하고 서명하는 두 방법의 설명이다. 빈칸을 채워라.

- 필 짐머만이 처음 만든 (ㄱ)은 인증기관을 두지 않는다. 사용자끼리 서로의 공개키에 서명해 주고, 그렇게 이어진 (ㄴ)을 따라 상대의 키를 믿는다.
- (ㄷ)은 인증기관이 발급한 X.509 인증서로 상대의 공개키를 믿는다. 서명은 `smime.p7s`라는 첨부로 따라온다.

답: ㄱ = PGP | Pretty Good Privacy | OpenPGP / ㄴ = 신뢰의 망 | 신뢰망 | 신뢰의 그물 | 신뢰의 그물망 | 신뢰의 웹 | web of trust | 웹 오브 트러스트 / ㄷ = S/MIME | SMIME | Secure/Multipurpose Internet Mail Extensions

기능은 거의 같고 공개키를 누가 보증하느냐가 다르다. PGP는 아는 사람들이, S/MIME은 인증기관이 보증한다.

인증서를 쓰는 옛 표준에는 PEM도 있다. 하나의 뿌리 아래 엄격한 계층을 세우려 했고 지금은 쓰지 않는다. `smime.p7s`라는 파일 이름이 (ㄷ)을 가르는 단서다(3절, 4절, 5절).
:::

### 예상 문제

::: quiz 예상 필기
여행사의 메일 서버와 다른 회사의 서버가 나눈 SMTP 대화다. 빈칸 (가)와 (나)에 들어갈 것은?

```text
C: EHLO mail.tour.example
S: 250 mx.hotel.example
C: MAIL FROM:<booking@tour.example>
S: 250 2.1.0 Ok
C: (가)
S: 250 2.1.5 Ok
C: DATA
S: (나)
C: From: Booking <booking@tour.example>
C: To: Front Desk <front@hotel.example>
```

1. (가) `RCPT TO:<front@hotel.example>`, (나) `354 End data with <CR><LF>.<CR><LF>`
2. (가) `RCPT TO:<front@hotel.example>`, (나) `250 2.0.0 Ok: queued as 4410B`
3. (가) `AUTH PLAIN AGJvb2tpbmc...`, (나) `354 End data with <CR><LF>.<CR><LF>`
4. (가) `QUIT`, (나) `221 2.0.0 Bye`

답: 1

`MAIL FROM`으로 보내는 주소를 댄 다음에는 `RCPT TO`로 받는 주소를 댄다. `DATA`를 보내면 서버는 354로 이제 본문을 보내라고 답한다.

2번의 250은 점 하나만 있는 줄로 본문을 끝낸 뒤에 온다. 3번의 `AUTH`는 사용자가 자기 서버에 메일을 맡길 때 `EHLO` 다음에 하는 로그인이다. 받는 주소를 대지 않고 `DATA`로 갈 수는 없다(1절).
:::

::: quiz 예상 필기
출판사 직원이 거래처에 메일을 보냈다. 자기 회사 서버의 로그에는 메일을 거래처 서버에 넘겼다는 기록(`status=sent`)이 있고, 거래처 서버의 로그에도 받았다는 기록이 있다. 그런데 받는 사람의 편지함에는 메일이 없다. 가장 먼저 살펴볼 곳은?

1. 직원의 메일 프로그램(MUA)과 회사 서버의 제출(MSA)
2. 회사 서버가 거래처를 찾을 때 쓴 MX 레코드
3. 거래처 서버에서 편지함에 넣는 MDA와 그 앞의 거르기 규칙
4. 회사 서버에서 거래처 서버로 가는 25번 포트의 방화벽

답: 3

거래처 서버가 받았다는 기록이 있으니 제출, MX 찾기, 서버 사이의 전달은 모두 끝났다. 남은 것은 받은 메일을 편지함에 넣는 MDA의 일이다. 스팸으로 갈라 다른 폴더에 넣었거나 편지함이 가득 찼을 수 있다.

나머지 셋은 모두 거래처 서버가 메일을 받기 전의 구간이다. 그곳에서 막혔다면 거래처 서버의 로그에 기록이 남지 않는다(1절).
:::

::: quiz 예상 필기
암호화한 PGP 메시지의 속을 `gpg --list-packets`로 본 것이다. 보낸 사람은 기자, 받는 사람은 편집장이다. 바르게 읽은 것은?

```text
:pubkey enc packet: version 3, algo 1, keyid 5B20C7719AE4D103
:aead encrypted packet: cipher=9 aead=2 cb=16
:compressed packet: algo=2
:onepass_sig packet: keyid C41190FE2B6A7788
:literal data packet:
:signature packet: algo 1, keyid C41190FE2B6A7788
```

1. 5B20C7719AE4D103은 기자의 키이고, 기자의 개인키로 본문을 암호화했다
2. 본문은 RSA로 암호화했고, 세션 키는 AES로 암호화했다
3. 압축은 암호화를 마친 암호문에 했다
4. C41190FE2B6A7788은 기자의 키이고, 편집장은 기자의 공개키로 서명을 확인한다

답: 4

서명 줄의 키는 서명한 사람, 곧 보낸 기자의 것이다. 편집장은 그 짝인 공개키로 서명을 확인한다.

첫 줄은 받는 편집장의 공개키로 감싼 세션 키다. 그래서 5B20C7719AE4D103은 편집장의 키이고, 본문을 암호화한 것은 둘째 줄의 대칭키 암호(AES)다. 2번은 둘을 뒤바꿨다. 목록은 바깥에서 안쪽의 차례라 압축이 암호문 안에 있다. 압축하고 나서 암호화했다는 뜻이다(3절).
:::

::: quiz 예상 필기
메일을 지키는 방법에 대한 설명으로 맞는 것은?

1. 서버와 서버 사이를 TLS로 암호화하면 거쳐 가는 메일 서버의 관리자도 내용을 읽지 못한다
2. S/MIME으로 암호화한 메일의 제목은 기본으로 가려지지 않는다
3. PGP로 서명한 메일은 받는 사람이 받지 않았다고 잡아떼지 못하게 한다
4. PEM은 사용자끼리 공개키에 서명해 주는 방식이라 인증기관이 필요 없다

답: 2

S/MIME과 PGP는 본문과 첨부를 암호화하고 제목, 보낸 사람, 받는 사람 같은 머리글은 기본으로 그대로 둔다. 머리글까지 지키는 방법이 2025년에 표준으로 더해졌지만 따로 켜야 한다.

1번이 가장 그럴듯하다. TLS는 구간을 지킬 뿐이고, 서버는 메일을 풀어 저장했다가 다시 보내므로 서버 안에는 평문이 있다. 3번은 서명이 막는 것이 보낸 사람의 부인이라는 점을 놓쳤다. 4번은 PGP의 설명이다(3절, 4절, 5절).
:::

::: quiz 예상 실기 서술형 12점
건설 회사의 설계팀장이 협력사 소장에게 PGP로 서명하고 암호화한 견적서를 메일로 보내려고 한다. 물음에 답하라.

1. 팀장의 컴퓨터에서 견적서가 거치는 단계를 차례대로 쓰고, 키를 쓰는 단계에는 누구의 어떤 키인지 함께 쓰라.
2. 압축을 암호화보다 먼저 하는 까닭을 쓰라.
3. 소장이 견적서를 풀었더니 서명은 맞지만 이 키를 보증하는 사람이 없다는 경고가 나왔다. 경고의 뜻과, 소장이 해야 할 일을 쓰라.

답: 서술

1. 견적서의 해시값에 팀장의 개인키로 서명한다. 서명과 견적서를 압축한다. 난수로 만든 세션 키(대칭키)로 압축한 것을 암호화한다. 세션 키를 소장의 공개키로 암호화해 암호문에 붙인다. 메일로 나를 수 있게 Radix-64(Base64)로 글자로 바꾼다.
2. 압축은 되풀이되는 모양을 찾아 줄이는 일이다. 암호문은 무작위처럼 보여 되풀이가 없으므로 암호화한 뒤에는 크기가 줄지 않는다.
3. 서명을 확인한 공개키가 정말 팀장의 것인지 보증되지 않았다는 뜻이다. 공격자가 자기 키에 팀장의 이름을 붙여 보냈을 수도 있다. 소장은 원래 알던 전화번호로 연락하거나 직접 만나 팀장의 공개키가 맞는지 확인하고 서명해 두거나, 자기가 믿는 사람이 서명해 준 팀장의 키를 받아 쓴다.

채점 기준(4점씩)

- 1번: 서명, 압축, 세션 키로 암호화, 세션 키를 공개키로 암호화를 차례대로 쓰고, 서명은 팀장의 개인키, 세션 키는 소장의 공개키라고 썼다. 차례는 맞고 키의 주인이 하나라도 틀리면 2점이다. 글자로 바꾸는 단계는 빠져도 감점하지 않는다.
- 2번: 암호문에는 되풀이가 없어 압축되지 않는다고 썼다. 메일이 작아진다고만 쓰면 2점이다.
- 3번: 공개키의 주인이 보증되지 않았다는 뜻과, 다른 길로 키를 확인하거나 믿는 사람의 보증을 받는다는 할 일을 모두 썼다. 하나만 쓰면 2점이다.

서명이 맞았다는 말을 팀장이 보냈다는 말로 읽으면 3번을 놓친다. 서명은 그 키의 주인이 서명했다는 것까지만 증명한다(3절).
:::

::: quiz 예상 실기 실무형 16점
시청 회계과에 온 메일의 헤더다. `mx.city.example`은 시청의 메일 서버이고, 거래하는 인쇄소의 메일 서버는 198.51.100.120이다. 물음에 답하라.

```text
Return-Path: <account@print.example>
Received: from mail.print.example (unknown [198.51.100.187])
        by mx.city.example with ESMTP id B1207; Thu, 14 Jan 2027 14:03:19 +0900
Received: from desk1.print.example (desk1.print.example [198.51.100.121])
        by mail.print.example with ESMTPSA id 0F3C2; Thu, 14 Jan 2027 14:02:51 +0900
From: Account <account@print.example>
To: finance@city.example
Subject: Changed bank account for January
```

1. 시청의 서버에 이 메일을 넘긴 컴퓨터의 IP 주소와, 그렇게 본 근거를 쓰라.
2. 이 메일이 인쇄소에서 온 것이 아니라고 의심할 근거를 쓰라.
3. 둘째 `Received` 줄에는 인쇄소의 직원이 로그인해 보낸 것처럼 적혀 있다. 이 줄을 믿을 수 없는 까닭을 쓰라.
4. 회계과 직원이 할 일과, 인쇄소의 메일이 진짜인지 다음부터 확인할 수 있게 하는 기술 하나를 쓰라.

답: 서술

1. 198.51.100.187이다. 시청의 서버 `mx.city.example`이 붙인 맨 위의 `Received` 줄에서 괄호 안에 있는 주소로, 서버가 접속한 상대에게서 직접 본 값이다.
2. 스스로 댄 이름은 `mail.print.example`인데 실제 주소는 인쇄소의 메일 서버인 198.51.100.120이 아니고, 그 주소에 붙은 이름도 없다(`unknown`). 게다가 계좌가 바뀌었다며 돈을 보낼 곳을 고치라고 한다.
3. 시청의 서버가 붙인 줄보다 아래에 있다. 시청에 닿기 전부터 있던 글이므로 보낸 사람이 처음부터 꾸며 넣었을 수 있다.
4. 메일에 적힌 연락처가 아니라 전부터 알던 번호로 인쇄소에 확인하고, 그 전에는 돈을 보내지 않는다. 기술로는 PGP나 S/MIME의 전자서명을 쓴다. 받는 서버에서 SPF, DKIM, DMARC로 확인하는 것도 답이 된다.

채점 기준(4점씩)

- 1번: 198.51.100.187과, 맨 위의 줄을 시청의 서버가 적었다는 근거를 썼다. 주소만 맞으면 2점이다.
- 2번: 댄 이름과 실제 주소가 맞지 않는다는 것을 주소를 들어 썼다. 제목이 수상하다고만 쓰면 2점이다.
- 3번: 믿을 수 있는 줄은 우리 서버가 붙인 것뿐이고 아래 줄은 보낸 사람이 써넣을 수 있다고 썼다. 헤더는 꾸밀 수 있다고만 쓰면 2점이다.
- 4번: 다른 길로 확인하는 일과 기술 하나를 모두 썼다. 하나만 쓰면 2점이다.

198.51.100.121을 1번의 답으로 쓰면 아래에서 위로 읽는 법만 외운 것이다. 온 길을 되짚는 차례와, 믿을 수 있는 줄을 가리는 일은 따로 한다(2절).
:::

## 다음 챕터

[스팸과 메일 서버 보안](/study/infosec-engineer/68-spam-mail-server)에서는 남의 이름을 단 메일을 받는 서버가 가려내는 SPF, DKIM, DMARC를 읽고, 우리 메일 서버가 스팸의 발판이 되지 않게 설정한다.
