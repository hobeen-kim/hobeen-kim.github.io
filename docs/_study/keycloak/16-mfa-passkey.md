---
title: "OTP, Passkey, 복구 코드"
description: "비밀번호가 새는 사고와 속아서 넘기는 사고에 무엇이 버티는지 가른 다음, OTP와 Passkey와 복구 코드를 켜고 정말로 걸렸는지 로그인해서 확인한다. 중요한 화면에서만 한 번 더 묻는 법도 만든다."
date: 2026-12-22
tags: [Keycloak, OTP, Passkey, 다중 인증]
prev: /study/keycloak/15-password-policy
next: /study/keycloak/17-ldap
---

# OTP, Passkey, 복구 코드

::: info 학습 목표
- 비밀번호가 새는 사고와 속아서 넘기는 사고에 OTP와 Passkey가 저마다 버티는지 설명할 수 있다.
- OTP 번호가 계산되는 과정을 설명하고, 맞는 번호가 거절되는 까닭을 찾을 수 있다.
- Passkey를 켜고, 켠 뒤에도 남는 비밀번호 길과 주소의 제약을 챙길 수 있다.
- 두 번째 확인을 강제하고, 정말로 걸렸는지 로그인해서 확인할 수 있다.
- 중요한 화면에서만 한 번 더 묻게 만들고, 그 결과를 토큰에서 확인할 수 있다.
:::

::: tip 시작하기 전에
실행 조건과 `farm-browser` 흐름은 [14장](/study/keycloak/14-auth-flow)에서, Passkey가 무엇이고 왜 가짜 화면에 속지 않는지는 [OAuth 스터디 26장](/study/oauth/26-passkey)에서 먼저 읽는다. 4절부터는 14장에서 만든 `farm-browser`가 Realm에 묶여 있어야 한다. 그 뒤에 `realm.py`로 Realm을 다시 만들었다면 14장 4절의 스크립트를 돌리고 14장 5절처럼 묶는다.
:::

민지는 15장의 정책에 맞춰 열여덟 자짜리 비밀번호를 지었다. 잘 지은 것 같아서 자주 가는 쇼핑몰에도 똑같이 썼는데, 그 쇼핑몰이 털렸다. 며칠 뒤 누군가 민지의 아이디와 비밀번호를 들고 새싹농장에 왔다. 한 번에 맞는 비밀번호를 넣으니 길이 규칙도 계정 잠금도 할 일이 없다.

여기서 멈춰 세우려면 비밀번호 말고 다른 것을 하나 더 확인해야 한다. Keycloak에는 세 가지가 준비돼 있다. 휴대폰이 30초마다 새로 보여 주는 번호인 OTP, 휴대폰이나 노트북에 든 열쇠로 로그인하는 Passkey, 종이에 적어 두는 복구 코드다. 켜는 일은 셋 다 금방 끝난다. 정작 어려운 것은 어느 사고를 막으려고 켜는지 아는 일과, 걸었다고 믿은 것이 정말로 걸려 있는지 확인하는 일이다.

## 1. 어떤 사고를 막으려는가

맞을 때까지 넣어 보는 공격은 15장에서 막았다. 그래도 맞는 비밀번호를 통째로 빼앗기는 길이 둘 남는다.

첫 번째는 민지가 모르는 사이에 새는 것이다. 쇼핑몰이 털린 경우가 그렇다. 공격자의 손에는 비밀번호만 있고 민지의 휴대폰은 없으므로, 로그인할 때 휴대폰의 번호를 하나 더 물으면 거기서 멈춘다. 효과도 크다. 마이크로소프트가 회사용 계정을 조사해 보니, 비밀번호가 이미 샌 계정에서도 두 번째 확인을 켜 두면 빼앗길 위험이 [98% 넘게 줄었다](https://arxiv.org/abs/2305.00945).

두 번째는 민지가 제 손으로 넘겨주는 것이다. 새싹농장과 똑같이 생긴 가짜 화면이 비밀번호를 묻고, 이어서 번호까지 묻는다. 민지가 번호를 넣는 순간 공격자는 그것을 진짜 화면에 옮겨 넣는다. Keycloak이 보기에는 비밀번호도 번호도 맞으니 들여보낼 수밖에 없다. 이 장면이 한 걸음씩 어떻게 이어지는지는 OAuth 스터디 26장의 첫 그림에 있다.

그래서 로그인하는 방법마다 물음을 두 개씩 던져 본다. 비밀번호가 새어도 버티는가, 속아서 넣어도 버티는가.

| 로그인하는 방법 | 비밀번호가 새어도 | 속아서 넣어도 |
|---|---|---|
| 비밀번호만 | 뚫린다 | 뚫린다 |
| 비밀번호와 OTP | 버틴다 | 뚫린다 |
| 비밀번호와 복구 코드 | 버틴다 | 뚫린다 |
| Passkey | 버틴다 | 버틴다 |

OTP와 복구 코드가 오른쪽 칸에서 무너지는 까닭은 같다. 둘 다 사람이 눈으로 보고 옮겨 적는 값이라, 가짜 화면에도 똑같이 적을 수 있다. Passkey로 로그인할 때는 옮겨 적는 것이 없다. 지금 열린 주소가 등록한 주소인지도 사람 대신 브라우저가 견주므로, 민지가 속아도 가짜 화면에는 넘어갈 것이 없다.

그러면 Passkey만 켜면 될 것 같지만, 새싹농장에는 셋이 모두 필요하다. Passkey를 쓸 수 있는 기기가 없는 작업자도 있고, 기기를 잃어버린 날에는 다른 길로 들어와야 한다. 누구나 쓸 수 있는 OTP를 바닥에 깔고, 되는 사람부터 Passkey로 옮기고, 잃어버린 날을 위해 복구 코드를 남겨 두기로 했다. 이 순서로 하나씩 켠다.

## 2. OTP: 휴대폰이 하는 계산

민지가 계정 콘솔의 "계정 보안"에서 "로그인"을 열고 "인증모듈 애플리케이션 설정"을 누르면 QR 코드가 나온다. 휴대폰의 인증 앱으로 찍으면 앱에 여섯 자리 숫자가 뜨고, 그 숫자를 화면에 넣으면 등록이 끝난다. 다음 로그인부터는 비밀번호 다음에 이 번호를 묻는다. 기본 흐름이 등록한 사람에게는 번호를 묻게 돼 있어서 따로 켤 것이 없다.

그런데 휴대폰은 이 숫자를 어디서 받아 올까? 비행기 모드로 바꿔도 숫자는 30초마다 잘만 바뀐다. QR 코드 아래의 "스캔할 수 없습니까?"를 누르면 그 답이 글자로 나온다.

![키 서른두 글자와 시간 기반, SHA1, 6자리, 간격 30이 글자로 적힌 OTP 등록 화면](/images/study-keycloak/16-otp-key-light.png)
![키 서른두 글자와 시간 기반, SHA1, 6자리, 간격 30이 글자로 적힌 OTP 등록 화면](/images/study-keycloak/16-otp-key-dark.png)

무작위로 만든 키 하나와 계산하는 방법 네 줄이 전부다. 휴대폰은 이것을 한 번 받아 두고 그 뒤로는 혼자 계산한다. 무엇을 계산하는지 파이썬의 기본 기능만으로 따라 해 보자. 키는 화면에 나온 것을 그대로 옮겼다.

```python
import base64, hashlib, hmac, struct, time

def totp(key, now):
    secret = base64.b32decode(key.replace(" ", ""))
    count = int(now) // 30                              # 30초마다 1씩 커지는 수
    digest = hmac.new(secret, struct.pack(">Q", count), hashlib.sha1).digest()
    start = digest[-1] & 15                             # 마지막 바이트가 자를 자리를 정한다
    number = int.from_bytes(digest[start:start + 4], "big") & 0x7FFFFFFF
    return f"{number % 1_000_000:06}"

print(totp("OUYU SQKL JR3G UQ3Q K5KX GR3J KJST O4DV", time.time()))
```

키와 시각을 섞어서 여섯 자리로 자른다. 휴대폰 앱이 하는 일은 이것뿐이다. 휴대폰 대신 이 코드가 내놓은 `630786`을 등록 화면에 넣었더니 그대로 등록됐다. Keycloak도 같은 키를 가지고 같은 계산을 하기 때문이다.

![휴대폰과 Keycloak이 같은 키와 시각으로 저마다 번호를 계산하고 로그인할 때 견주는 모습](/images/study-keycloak/16-totp-light.png)
![휴대폰과 Keycloak이 같은 키와 시각으로 저마다 번호를 계산하고 로그인할 때 견주는 모습](/images/study-keycloak/16-totp-dark.png)

로그인할 때 확인하는 것은 번호 자체라기보다, 그 번호를 계산할 키를 가졌는지다. 이렇게 시각에서 만들어 내는 한 번짜리 번호를 **TOTP**(time-based one-time password)라고 하고, 계산하는 법은 [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238.html)이 정해 두었다. 어느 회사의 앱을 써도 같은 번호가 나오는 까닭이 여기에 있다.

Keycloak도 계산을 해야 하므로 키를 해시로 바꿔 두지 못하고 그대로 저장한다([7장](/study/keycloak/07-users-credentials) 4절). DB가 새면 비밀번호는 해시라서 버텨도 OTP의 키는 곧바로 쓸 수 있다는 뜻이다. DB와 그 백업을 지켜야 할 까닭이 하나 더 는 셈이다.

### 맞는 번호인데 거절할 때

번호를 제대로 넣었는데 틀렸다고 한다는 문의가 오면 까닭은 대개 둘 가운데 하나다. 화면은 어느 쪽이든 "잘못된 인증기 코드입니다."라고만 하므로 문구로는 가려지지 않는다.

먼저 시계를 본다. 양쪽이 시각으로 계산하니 시계가 어긋나면 번호도 어긋난다. Keycloak은 바로 앞과 바로 뒤의 번호까지는 받아 준다. 실습에서 시각을 30초씩 옮겨 계산한 번호를 넣어 보니, 한 칸까지는 통과하고 두 칸부터 거절됐다. 그러니 휴대폰의 시계가 30초 넘게 틀리면 될 때와 안 될 때가 섞이고, 1분을 넘으면 아예 들어오지 못한다. 한 사람만 그러면 그 휴대폰에서 시각을 자동으로 맞추게 하고, 모두가 그러면 서버의 시계를 본다.

시계가 맞다면 이미 쓴 번호일 수 있다. 한 번 통과한 번호는 다시 받지 않는다. 등록할 때 넣은 번호도 쓴 것으로 치기 때문에, 등록하자마자 로그인하면 휴대폰에 아직 떠 있는 그 번호가 거절된다. 숫자가 바뀔 때까지 기다리면 된다.

### 정책은 처음 값 그대로

알고리즘과 자릿수는 `Authentication`의 `Policies` 탭에 있는 `OTP Policy`에서 바꿀 수 있다. SHA256이나 8자리가 더 안전해 보이지만, 바꾸면 쓸 수 있는 앱이 줄어든다. 실습에서 둘 가운데 하나만 바꿔도 등록 안내에서 Microsoft Authenticator가 빠졌고, 간격을 60초로 늘리자 FreeOTP만 남았다. 이미 등록한 사람은 등록할 때 받은 값으로 계속 계산하므로, 그 사람들에게는 바꾼 정책이 걸리지도 않는다.

여섯 자리를 하나씩 넣어 보는 공격이 걱정이라면 자릿수를 늘리는 대신 횟수를 막는다. [15장](/study/keycloak/15-password-policy) 4절의 `Maximum Secondary Authentication Failures`가 그 값이다.

## 3. Passkey 켜기

Passkey의 원리는 OAuth 스터디 26장이 맡았으니, 여기서는 켜 보고 무엇이 달라지는지 확인한다. Keycloak은 26.4부터 Passkey를 [정식으로 지원](https://www.keycloak.org/2025/09/keycloak-2640-released)하지만, 새 Realm에서는 꺼져 있다. `Realm settings`의 `Login` 탭에서 `Enable Passkeys`를 켠다.

![Realm settings의 Login 탭에서 Enable Passkeys를 켠 모습. 옆에 톱니가 있다](/images/study-keycloak/16-enable-passkeys-light.png)
![Realm settings의 Login 탭에서 Enable Passkeys를 켠 모습. 옆에 톱니가 있다](/images/study-keycloak/16-enable-passkeys-dark.png)

명령으로는 한 줄이다. `kc`는 14장 5절에서 `kcadm.sh`를 짧게 부르려고 만든 함수다.

```bash
kc update realms/saessak -s webAuthnPolicyPasswordlessPasskeysEnabled=true
```

로그인 화면을 새로 열면 단추가 하나 늘어 있다.

![아이디와 비밀번호 칸 아래에 "패스키로 로그인" 단추가 생긴 로그인 화면](/images/study-keycloak/16-passkey-login-light.png)
![아이디와 비밀번호 칸 아래에 "패스키로 로그인" 단추가 생긴 로그인 화면](/images/study-keycloak/16-passkey-login-dark.png)

단추를 누르지 않아도 된다. 아이디 칸에 커서를 놓으면 브라우저가 이 주소에 등록된 Passkey를 저장된 비밀번호처럼 목록으로 띄운다. 스위치 옆의 톱니를 눌러 나오는 [`Passkey Mediation`](https://www.keycloak.org/docs/latest/server_admin/index.html#_passkeys-mediation)이 이 동작을 정하는데, 처음 값인 `conditional`이면 충분하다.

Passkey는 로그인한 사람이 계정 콘솔의 "로그인"에서 "패스키 설정"을 눌러 등록한다. 관리자가 시키려면 필수 작업 `Webauthn Register Passwordless`를 단다. 지문을 읽는 기기가 없어도 따라 해 볼 수 있다. Chrome의 개발자 도구에 있는 [WebAuthn 패널](https://developer.chrome.com/docs/devtools/webauthn)에서 가상 인증기를 만들면, 지문 창이 뜰 자리에서 그것이 대신 답한다. 아래의 결과도 이렇게 얻었다.

민지에게 Passkey를 등록하고 로그인했다. 2절에서 OTP를 등록해 두었는데도 아이디, 비밀번호, 번호를 모두 묻지 않았다. Passkey 하나로 기기를 가졌다는 것과 지문이나 PIN을 함께 확인하므로 두 번째 확인이 따로 필요 없다. 14장에서 본 `Condition - credential`이 이런 사람을 `Conditional 2FA`에서 빼 준 것이다.

앱은 로그인 방법이 바뀐 줄 모른다. 토큰의 `acr`은 두 방법 모두 `1`이다. 방법을 적는 `amr`을 싣도록 설정해 보아도, 한 화면에 함께 있는 비밀번호와 Passkey는 같은 값으로 나왔다. 앱이 둘을 구별해야 한다면 6절처럼 Passkey를 묻는 단계를 따로 둔다. 운영하는 쪽에서 알고 싶은 것뿐이라면 이벤트를 보면 된다. Passkey로 들어온 `LOGIN`에는 `credential_type`이 `webauthn-passwordless`로 남는다.

### 비밀번호 길은 그대로 열려 있다

스위치를 켰다고 1절의 두 사고가 사라지지는 않는다. Passkey만 등록한 사람으로 비밀번호를 넣어 보니 예전처럼 비밀번호 하나로 들어갔다. 훔친 비밀번호를 가진 사람은 Passkey 단추를 누르지 않고 그 위의 칸에 비밀번호를 넣을 것이다.

이 길을 막는 방법은 둘이다. 비밀번호로 들어오는 사람에게 번호를 요구하거나(5절), 비밀번호를 아예 없앤다. 관리자가 `Users`의 `Credentials` 탭에서 민지의 비밀번호를 지우자, 맞는 비밀번호를 넣어도 "잘못된 사용자 이름 또는 비밀번호입니다."만 나오고 Passkey로만 들어올 수 있었다. 이때 비밀번호 찾기를 켜 두었다면 조심한다. 메일의 링크로 새 비밀번호를 만들 수 있어서 막아 둔 길이 다시 열린다.

### 보안 키 설정과 헷갈리지 않기

`Authentication`의 `Policies` 탭에는 이름이 비슷한 설정이 나란히 있다. `WebAuthn Passwordless Policy`가 방금 켠 Passkey의 것이고, `WebAuthn Policy`는 비밀번호를 넣은 다음 두 번째로 꺼내는 보안 키의 것이다. 열쇠를 만드는 기술은 같지만 등록을 따로 하고, 서로 대신하지 못한다. 실습에서 흐름에 `WebAuthn Authenticator`를 걸자 Passkey를 이미 가진 사람에게도 새로 등록하라고 했다. 새싹농장은 Passkey 하나로 통일한다.

### 주소부터 정한다

Passkey는 등록할 때의 주소에 묶인다. 사람들이 `auth.saessak.example`에서 등록한 뒤에 로그인 서버를 `login.saessak.example`로 옮기면 어떻게 될까? 실습 서버를 두 이름으로 차례로 열어 보니, 옮긴 주소에서는 브라우저가 등록된 열쇠를 찾지 못했다. 모두가 다시 등록해야 한다는 뜻이다.

무엇에 묶을지는 `WebAuthn Passwordless Policy`의 `Relying party ID`가 정한다. 비워 두면 접속한 서버의 이름이고, `saessak.example`이라고 적으면 그 아래에 있는 이름에서 모두 통한다. 적어 두고 등록한 Passkey로는 두 주소에 다 들어갈 수 있었다. [규격](https://www.w3.org/TR/webauthn-3/#rp-id)이 자기 주소의 뒷부분까지는 허락하기 때문이다.

다만 첫 사람이 등록하기 전에 정해야 한다. 비워 둔 채로 등록한 다음 이 칸을 `saessak.example`로 바꿔 보니, 그 전에 만든 Passkey는 원래 주소에서도 통하지 않았다.

## 4. 휴대폰을 잃어버리면: 복구 코드

소라가 농장을 둘러보고 돌아오는 길에 휴대폰을 잃어버렸다. 번호를 계산하던 키가 그 안에 있었으니 로그인 화면이 묻는 번호를 댈 수 없다. 이런 날을 위해 미리 받아 종이에 적어 두는 것이 **복구 코드**(recovery code)다. 열두 개를 받아 두고 한 번에 하나씩 쓴다.

켜는 곳은 [두 군데](https://www.keycloak.org/docs/latest/server_admin/index.html#_recovery-codes)다. 한쪽만 켜면 코드를 가지고도 넣을 자리가 없거나, 넣을 자리는 있는데 아무도 코드를 받지 못한다.

1. 로그인할 때 받아 주게 한다. `Recovery Authentication Code Form`은 `Conditional 2FA` 안에 `Disabled`로 들어 있다. 14장에서 만든 `farm-browser`에서 이것을 `Alternative`로 바꾼다.
2. OTP를 등록할 때 함께 받게 한다. `Authentication`의 `Required actions` 탭에서 `Configure OTP`의 톱니를 눌러 `Add Recovery Codes`를 켠다.

두 번째 것을 명령으로 하면 이렇다.

```bash
kc update authentication/required-actions/CONFIGURE_TOTP/config -r saessak \
  -s 'config."add-recovery-codes"="true"'
```

이미 OTP를 등록한 사람은 등록 화면을 다시 만나지 않으므로, 계정 콘솔에서 스스로 만들게 하거나 필수 작업 `Recovery Authentication Codes`를 달아 준다. 코드는 만들 때 한 번만 보여 준다. 서버에는 해시만 남아서 관리자도 다시 보여 줄 수 없고, 새로 만들면 옛 코드는 모두 못 쓰게 된다. 종이에 적어 휴대폰과 다른 곳에 둔다. 화면을 휴대폰으로 찍어 두면 휴대폰과 함께 잃는다.

소라는 서랍에서 종이를 꺼냈다. 번호를 묻는 화면에서 "다른 방법을 시도하세요"를 누르고 "복구 인증 코드"를 고르면 이런 화면이 나온다.

![아이디 sora 아래에 "복구 코드 #1"을 넣는 칸이 있는 로그인 화면](/images/study-keycloak/16-recovery-login-light.png)
![아이디 sora 아래에 "복구 코드 #1"을 넣는 칸이 있는 로그인 화면](/images/study-keycloak/16-recovery-login-dark.png)

"#1"은 열두 개 가운데 첫 번째 코드를 넣으라는 뜻이다. 두 번째 코드를 먼저 넣어 보니 거절했고, 첫 번째를 넣자 들어갔다. 다음 로그인에서는 "#2"를 물었다. 적힌 순서대로 쓰고, 쓴 것에는 줄을 그어 둔다.

### 복구 코드도 없을 때

종이마저 없으면 관리자가 열어 주어야 한다. 14장에서 비밀번호 찾기로는 OTP를 바꾸지 못하게 막았으니 남은 문은 이 창구뿐이고, 그래서 공격자도 여기를 노린다(OAuth 스터디 26장 3절). 휴대폰을 잃어버렸다는 전화는 누구나 걸 수 있다. 급한 목소리에 떠밀리지 않도록 순서를 미리 정해 둔다.

1. 걸려 온 전화로 처리하지 않는다. 끊고, 전부터 알던 번호로 다시 걸어 본인인지 확인한다.
2. `Users`에서 그 사람을 열고 `Sessions` 탭의 `Logout all sessions`를 누른다. 잃어버린 휴대폰에 열려 있던 로그인이 끊긴다.
3. `Credentials` 탭에서 잃어버린 기기의 OTP와 Passkey, 남은 복구 코드를 지운다.
4. 이어서 같은 탭의 `Credential Reset`으로 메일을 보낸다. 시킬 작업은 `Update Password`와 `Configure OTP`다.
5. 등록이 끝나 `Credentials` 탭에 새 OTP가 나타난 것을 보고 통화를 마친다.

3번과 4번은 떼어 놓지 않는다. OTP를 지운 다음부터 새로 등록할 때까지는 소라의 비밀번호를 아는 사람이 먼저 자기 휴대폰을 등록할 수 있기 때문이다. 메일의 링크는 로그인을 거치지 않고 등록 화면을 바로 열어 주므로, 이어서 하면 이 틈이 몇 분으로 줄어든다. 소라로 해 보니 OTP 등록, 새 비밀번호, 복구 코드 화면이 차례로 나왔다. 누가 누구의 것을 지웠는지는 관리 이벤트에 남긴다([29장](/study/keycloak/29-events-monitoring)).

## 5. 두 번째 확인을 강제하기

지금까지는 등록한 사람만 번호를 만났다. 운영 담당처럼 빠짐없이 써야 하는 사람에게는 어떻게 강제할까?

### 등록시키는 것과 요구하는 것

손이 먼저 가는 것은 필수 작업이다. 준호에게 등록된 OTP가 없는 것을 확인하고 `Configure OTP`를 달아 보았다. 준호는 다음 로그인에서 OTP를 등록했고, 그다음부터는 번호를 물었다. 강제된 것 같지만 그렇지 않다. 준호가 계정 콘솔에서 등록한 것을 지우자 다시 비밀번호만으로 들어갔다. 필수 작업은 한 번 하고 나면 사라지는 할 일이고, 기본 흐름은 여전히 등록한 사람에게만 묻기 때문이다.

![필수 작업만 단 준호는 OTP를 지운 뒤 비밀번호만으로 들어오고, 흐름으로 강제한 소라는 다시 등록하는 모습](/images/study-keycloak/16-ask-or-require-light.png)
![필수 작업만 단 준호는 OTP를 지운 뒤 비밀번호만으로 들어오고, 흐름으로 강제한 소라는 다시 등록하는 모습](/images/study-keycloak/16-ask-or-require-dark.png)

위쪽은 등록을 한 번 시킨 것이고, 아래쪽은 로그인할 때마다 요구한 것이다. 빠짐없이 쓰게 하려면 14장의 인증 흐름이 있어야 한다. 필수 작업은 그 전에 등록을 권하는 데 쓴다.

### 204가 왔는데 아무도 걸리지 않았다

필수 작업에는 함정이 하나 더 있다. 여러 사람에게 달려고 API를 쓸 때, 이름을 틀려도 성공했다는 답이 온다. Passkey를 등록시키려고 준호에게 이렇게 보내 보았다.

```http
PUT /admin/realms/saessak/users/f29ca192-2fa8-4111-ad44-0e1422ba66f4 HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{"requiredActions": ["CONFIGURE_WEBAUTHN"]}

HTTP/1.1 204 No Content
```

그런데 준호를 다시 읽으면 `"requiredActions": []`다. `CONFIGURE_WEBAUTHN`이라는 작업은 없어서 말없이 버려졌다. 준호는 등록 화면을 만나지 않고 그대로 앱에 들어갔다.

작업자 3천 명에게 이 요청을 돌리고 204를 3천 번 세었다면, 모두에게 걸었다고 보고하면서 실제로는 한 사람도 걸지 못한 셈이다. 로그인이 잘 되니 이상하다고 알려 줄 사람도 없다. 그래서 이름은 짐작하지 않고 서버에 묻는다.

```bash
kc get authentication/required-actions -r saessak \
  --fields alias,enabled --format csv --noquotes
```

열네 줄이 나오는데, 이 장과 닿는 것만 옮기면 이렇다.

```text
CONFIGURE_TOTP,true
webauthn-register,true
webauthn-register-passwordless,true
CONFIGURE_RECOVERY_AUTHN_CODES,true
```

Passkey를 등록시키는 이름은 `webauthn-register-passwordless`다. 대문자와 소문자, 밑줄과 하이픈이 섞여 있어 외워서 맞히기는 어렵다. 이 이름으로 다시 보내자 준호에게 "패스키 등록" 화면이 나왔다.

### 운영 담당의 흐름 마무리하기

로그인할 때마다 요구하는 일은 14장에서 만든 `farm-browser`가 맡고 있다. 그런데 Passkey를 켠 뒤에는 이 흐름이 조금 어색해진다. 운영 담당이 Passkey로 들어와도 번호를 또 묻고, OTP가 없으면 등록하라고 했다. `Operator OTP`는 앞의 `Conditional 2FA`가 돌지 않은 사람을 붙잡는데, Passkey로 들어온 사람도 그 하위 흐름을 건너뛰었기 때문이다.

그래서 `Operator OTP`에 조건을 하나 더 건다. `Add condition`에서 `Condition - credential`을 넣고 톱니를 눌러 `Credentials`에 `webauthn-passwordless`를 고른다. `Included`는 끈 채로 둔다. 그러면 "Passkey로 들어온 사람이 아니면"이라는 뜻이 된다. 실행 조건을 `Required`로 바꾸고 나면 `forms`의 안쪽은 이런 모양이다.

```text
Username Password Form                     Required
Conditional 2FA                            Conditional
  Condition - user configured              Required
  Condition - credential                   Required
  OTP Form                                 Alternative
  Recovery Authentication Code Form        Alternative     4절에서 바꿨다
Operator OTP                               Conditional
  Condition - user role                    Required
  Condition - sub-flow executed            Required
  Condition - credential                   Required        새로 넣었다
  OTP Form                                 Required
```

다시 로그인해 보니 저마다 필요한 만큼만 물었다.

| 들어온 사람과 방법 | 물은 것 |
|---|---|
| 작업자, 비밀번호 | 비밀번호 |
| 운영 담당, Passkey | Passkey |
| 운영 담당, 비밀번호, OTP 있음 | 비밀번호, 번호나 복구 코드 |
| 운영 담당, 비밀번호, OTP 없음 | 비밀번호, OTP 등록 |

### 등록시킬까, 막을까

마지막 줄이 14장 6절에서 남겨 둔 고민이다. 등록 화면은 비밀번호를 아는 사람이면 누구에게나 열린다. Passkey만 등록한 운영 담당도 이 줄에 걸린다. 훔친 비밀번호를 가진 사람은 Passkey 단추를 피해 비밀번호를 넣고, 열린 화면에 자기 휴대폰을 등록하면 된다.

그래서 그 자리에서 등록시키는 구성은 처음 며칠에만 쓴다. 운영 담당이 모두 등록한 것을 `Credentials` 탭에서 확인했으면, `Operator OTP`의 `OTP Form`을 지우고 `Deny access`를 넣어 `Required`로 둔다. 바꾸고 나서 같은 운영 담당으로 비밀번호를 넣어 보니 톱니에 적어 둔 문구가 나오며 막혔고, Passkey로는 그대로 들어갔다. 그 뒤에 새로 온 운영 담당에게는 계정을 만들자마자 4절의 메일로 `Configure OTP`부터 시킨다.

### 걸었으면 로그인해서 확인한다

설정 화면이 그럴듯해 보여도, 204를 받았어도, 정말로 묻는지는 로그인해 봐야 안다. 흐름을 고칠 때마다 시험용 운영 담당 계정 하나로 이 순서를 밟는다.

1. 새 시크릿 창에서 비밀번호로 로그인한다. 번호를 묻거나, 등록하라고 하거나, 막아야 한다.
2. 계정 콘솔에서 OTP를 지우고 다시 로그인한다. 그냥 들어가지면 필수 작업만 걸려 있는 것이다.
3. Passkey로 로그인한다. 번호를 더 묻지 않아야 한다.
4. 14장 3절의 다른 문도 같은 계정으로 열어 본다. 비밀번호 찾기, `admin-cli`, 바깥 계정이다.
5. 서버 로그에 `at same level` 경고가 없는지 본다.

끝으로 이미 로그인해 있는 운영 담당의 세션을 끊는다. 새 흐름은 다음 로그인부터 걸리므로, 끊지 않으면 예전 방식으로 들어온 사람이 길게는 10시간 동안 남는다.

## 6. 밭의 주인을 바꿀 때만 한 번 더

농장주에게까지 로그인할 때마다 번호를 묻는 것은 지나치다. 민지가 하는 일은 대부분 밭을 둘러보는 것이다. 그런데 새싹농장 웹에는 밭의 주인을 바꾸는 "밭 넘기기" 단추가 있다. 이것만은 방금 Passkey나 OTP로 확인한 사람에게 열어 주고 싶다. OAuth 스터디 26장 5절에서 본 단계 올리기다. 거기서 앱과 API가 주고받는 것을 보았으니, 여기서는 Keycloak에 단계를 만든다.

Keycloak은 확인의 세기를 숫자로 매긴다. 이 숫자를 **LoA**(Level of Authentication)라고 한다. 앱은 숫자를 모르고 `acr`에 적힌 이름만 주고받으므로, 둘을 잇는 표를 `Realm settings`의 `General` 탭에 있는 [`ACR to LoA Mapping`](https://www.keycloak.org/docs/latest/server_admin/index.html#_mapping-acr-to-loa-realm)에 적는다. 새싹농장은 1을 `normal`, 2를 `strong`이라고 부르기로 했다.

흐름에서는 조건 하나가 일을 다 한다. `Condition - Level of Authentication`은 요청이 이 단계를 바라는데 지금 세션이 아직 거기에 못 미칠 때만 맞는 조건이다. 단계마다 하위 흐름을 만들고 맨 앞에 이 조건을 놓으면, 이미 지나온 단계는 건너뛰고 모자란 단계만 묻는다.

```text
Cookie                                     Alternative
Identity Provider Redirector               Alternative     기본 흐름과 같다
stepup organization                        Alternative     기본 흐름과 같다
stepup login                               Alternative
  level 1                                  Conditional
    Condition - Level of Authentication    Required        1, Max Age 36000
    Username Password Form                 Required
    login 2FA                              Conditional     등록한 사람. 농장주만 뺀다
    operator without 2FA                   Conditional     5절의 Operator OTP와 같다
  level 2                                  Conditional
    Condition - Level of Authentication    Required        2, Max Age 0
    WebAuthn Passwordless Authenticator    Alternative
    OTP Form                               Alternative
```

`Max Age`는 한 번 확인한 것을 몇 초 동안 인정할지다. 1단계는 세션의 최대 시간과 같은 10시간으로 두고, 2단계는 0으로 두어 그 요청 한 번에만 인정한다. 2단계에 있는 둘은 `Alternative`이므로 Passkey와 OTP 가운데 가진 것 하나로 통과한다. 여기서 `OTP Form`을 빼고 이름을 `phr`로 지으면 26장에서 쓴, 피싱에 강한 로그인만 받는 등급이 된다.

Realm에 묶을 수 있는 흐름은 하나뿐이라, 기본 흐름과 5절에서 정한 것도 이 안에 모두 옮겨야 한다. 옮기면서 하나만 바꿨다. 등록한 사람에게는 로그인할 때도 번호를 묻되 농장주는 뺀다. 밭을 넘기려고 등록한 것 때문에 날마다 하는 로그인이 번거로워지면, 농장주는 등록부터 미룰 것이기 때문이다. 콘솔에서 하나씩 놓으면 스물다섯 줄이 되므로 스크립트로 만드는 편이 빠르다.

::: details 흐름을 만들고 묶는 스크립트
`realm.py`와 같은 폴더에 `farm_stepup.py`로 저장하고 `python3 farm_stepup.py`로 돌린다. 마지막 줄이 Realm에 묶는 일까지 하므로, 묶기 전에 시험하려면 그 줄의 `browserFlow`를 빼고 14장 5절처럼 앱 하나에 먼저 묶는다. 14장에서 `farm-web`에 묶은 것이 남아 있으면 Realm에 묶어도 새싹농장 웹은 옛 흐름을 타므로 먼저 푼다. 5절에서 이미 막는 쪽으로 바꿨다면 `operator without 2FA`의 `auth-otp-form` 자리에 `deny-access-authenticator`를 넣는다.

```python
import json
from urllib.parse import quote
from realm import admin_token, call

TOKEN, REALM = admin_token(), "/admin/realms/saessak"
FLOWS, FLOW = f"{REALM}/authentication/flows", "farm-stepup"

def rows():
    return call("GET", f"{FLOWS}/{FLOW}/executions", token=TOKEN)

def add(parent, provider, requirement, config=None):
    """단계 하나를 넣고 실행 조건과 설정을 정한다."""
    before = {row["id"] for row in rows()}
    call("POST", f"{FLOWS}/{quote(parent)}/executions/execution", {"provider": provider}, TOKEN)
    row = next(row for row in rows() if row["id"] not in before)
    call("PUT", f"{FLOWS}/{FLOW}/executions", row | {"requirement": requirement}, TOKEN)
    if config:
        call("POST", f"{REALM}/authentication/executions/{row['id']}/config",
             {"alias": f"{parent} {provider}", "config": config}, TOKEN)

def sub(parent, name, requirement):
    """하위 흐름 하나를 넣는다."""
    call("POST", f"{FLOWS}/{quote(parent)}/executions/flow", {"alias": name, "type": "basic-flow"}, TOKEN)
    row = next(row for row in rows() if row["displayName"] == name)
    call("PUT", f"{FLOWS}/{FLOW}/executions", row | {"requirement": requirement}, TOKEN)

LOA = "conditional-level-of-authentication"
NO_PASSKEY = {"credentials": "webauthn-passwordless"}

call("POST", FLOWS, {"alias": FLOW, "providerId": "basic-flow", "topLevel": True}, TOKEN)
add(FLOW, "auth-cookie", "ALTERNATIVE")
# 바깥 계정과 조직의 단계는 기본 흐름과 같다
add(FLOW, "identity-provider-redirector", "ALTERNATIVE")
sub(FLOW, "stepup organization", "ALTERNATIVE")
sub("stepup organization", "find organization", "CONDITIONAL")
add("find organization", "conditional-user-configured", "REQUIRED")
add("find organization", "organization", "ALTERNATIVE")

sub(FLOW, "stepup login", "ALTERNATIVE")
sub("stepup login", "level 1", "CONDITIONAL")
add("level 1", LOA, "REQUIRED", {"loa-condition-level": "1", "loa-max-age": "36000"})
add("level 1", "auth-username-password-form", "REQUIRED")
# 등록한 사람에게는 로그인할 때도 두 번째 확인을 묻는다. 농장주만 뺀다
sub("level 1", "login 2FA", "CONDITIONAL")
add("login 2FA", "conditional-user-role", "REQUIRED", {"condUserRole": "farm-owner", "negate": "true"})
add("login 2FA", "conditional-user-configured", "REQUIRED")
add("login 2FA", "conditional-credential", "REQUIRED", NO_PASSKEY)
add("login 2FA", "auth-otp-form", "ALTERNATIVE")
add("login 2FA", "auth-recovery-authn-code-form", "ALTERNATIVE")
# 5절의 Operator OTP: 운영 담당은 등록하지 않으면 들어오지 못한다
sub("level 1", "operator without 2FA", "CONDITIONAL")
add("operator without 2FA", "conditional-user-role", "REQUIRED", {"condUserRole": "operator"})
add("operator without 2FA", "conditional-sub-flow-executed", "REQUIRED",
    {"flow_to_check": "login 2FA", "check_result": "not-executed"})
add("operator without 2FA", "conditional-credential", "REQUIRED", NO_PASSKEY)
add("operator without 2FA", "auth-otp-form", "REQUIRED")

sub("stepup login", "level 2", "CONDITIONAL")
add("level 2", LOA, "REQUIRED", {"loa-condition-level": "2", "loa-max-age": "0"})
add("level 2", "webauthn-authenticator-passwordless", "ALTERNATIVE")
add("level 2", "auth-otp-form", "ALTERNATIVE")

# 숫자에 이름을 붙이고 흐름을 묶는다
realm = call("GET", REALM, token=TOKEN)
realm["attributes"]["acr.loa.map"] = json.dumps({"normal": 1, "strong": 2})
call("PUT", REALM, realm | {"browserFlow": FLOW}, TOKEN)
```
:::

### 요청과 토큰

민지는 11시 46분에 비밀번호로 로그인했다. OTP도 Passkey도 등록해 두었지만 농장주라서 더 묻지 않았다. 받은 액세스 토큰에서 볼 것만 남기면 이렇다.

```json
{
  "sid": "Gy3wjHRSTZQDlEidY8Ubug3z",
  "auth_time": 1797907619,
  "acr": "normal"
}
```

11시 49분에 민지가 "밭 넘기기"를 눌렀다. 새싹농장 웹은 로그인할 때와 같은 요청에 `acr_values=strong`을 붙여 브라우저를 Keycloak으로 보낸다. 읽기 쉽게 줄을 나눴다.

```http
GET /realms/saessak/protocol/openid-connect/auth
    ?response_type=code
    &client_id=farm-web
    &redirect_uri=http://localhost:8090/login/oauth2/code/keycloak
    &scope=openid
    &acr_values=strong HTTP/1.1
Host: localhost:8180
```

Keycloak은 비밀번호를 다시 묻지 않고 Passkey만 물었다. "다른 방법을 시도하세요"를 누르면 OTP도 고를 수 있다. 확인을 마치고 받은 토큰이다.

```json
{
  "sid": "Gy3wjHRSTZQDlEidY8Ubug3z",
  "auth_time": 1797907740,
  "acr": "strong"
}
```

`sid`가 같으니 새로 로그인한 것이 아니라 쓰던 세션에 확인을 더한 것이다. `acr`이 올라갔고, `auth_time`도 방금 확인한 시각으로 옮겨 갔다. 새싹농장 API는 이 둘을 보고 밭을 넘겨 준다.

바깥 계정으로 들어온 사람에게는 이때 새싹농장의 비밀번호부터 묻는다. 로그인을 바깥에서 마쳐서 1단계를 지났다는 기록이 없기 때문이다. 그 기록을 남기는 법은 [18장](/study/keycloak/18-identity-brokering) 3절에 있다.

### 등급은 세션에 적힌다

둘 가운데 `acr`만 보면 구멍이 난다. 민지가 확인을 마친 뒤에 토큰을 갱신해 보니 새 토큰에도 `strong`이 적혀 나왔다. 밭 넘기기를 누르기 전에 받아 둔 리프레시 토큰으로 갱신해도 마찬가지였다. 등급이 토큰이 아니라 세션에 적히기 때문이다.

![세션의 등급이 확인할 때 strong으로 오르고 갱신에서는 그대로였다가 로그인 요청을 새로 보내면 normal로 내려오는 모습](/images/study-keycloak/16-stepup-light.png)
![세션의 등급이 확인할 때 strong으로 오르고 갱신에서는 그대로였다가 로그인 요청을 새로 보내면 normal로 내려오는 모습](/images/study-keycloak/16-stepup-dark.png)

2단계의 `Max Age`를 0으로 두었어도 그 값은 로그인 요청에만 걸리고 갱신에는 걸리지 않는다. 앱이 로그인 요청을 새로 보내기 전까지 `strong`은 갱신할 때마다 이어진다. 점심 전에 한 번 확인한 사람의 토큰이 저녁에도 밭을 넘길 수 있다는 뜻이다. 그러니 API는 `auth_time`까지 보고, 확인한 지 5분이 지났으면 26장의 401로 돌려보낸다.

앱이 돌아온 `acr`을 확인하지 않는 것도 구멍이 된다. `acr_values`는 부탁일 뿐이라, 이 흐름을 묶지 않은 Realm에 `strong`을 청해도 오류 없이 낮은 등급의 토큰이 나온다. 흐름을 묶는 것을 잊었거나 되돌렸을 때 아무도 모르게 뚫리는 자리다.

### 새 열쇠를 등록할 때도 묻는다

단계를 나누면 따라오는 것이 하나 있다. 기본 흐름에서는 Passkey를 가진 민지의 비밀번호만 알아도 계정 콘솔에서 새 OTP를 등록할 수 있었다. 방금 만든 흐름을 묶고 같은 일을 하자, Keycloak은 이미 가진 Passkey부터 확인했다. 자격 증명을 더하거나 지울 때는 그것이 속한 단계의 확인을 먼저 받도록 [정해져 있기](https://www.keycloak.org/docs/latest/server_admin/index.html#con-aia-reauth_server_administration_guide) 때문이다. 훔친 비밀번호로 자기 열쇠를 끼워 넣는 길이 닫힌다.

아직 아무것도 등록하지 않은 사람에게는 물을 것이 없으니 이 보호도 없다. 준호가 그렇다. 준호가 `strong`을 만나면 400과 함께 "잘못된 사용자 이름 또는 비밀번호입니다."에서 멈춘다. `Alternative`만 있는 층에 준비된 것이 하나도 없을 때 나오는, 14장 6절의 그 문구다. 화면만 봐서는 까닭을 알 수 없으므로, 앱이 단추를 누르기 전에 먼저 등록하라고 안내한다.

친절하게 하려고 2단계의 `OTP Form`을 `Required`로 바꾸면 준호에게 등록 화면이 열린다. 그러면 준호의 비밀번호를 훔친 사람도 자기 휴대폰을 등록하고 곧바로 `strong`을 받는다. 막아 두는 편이 낫다. 처음 등록할 때는 문자 번호라도 함께 확인하는 것이 좋지만(OAuth 스터디 26장 5절), Keycloak에는 문자를 보내는 단계가 없어 21장처럼 코드로 만들어 더해야 한다. 그러지 않는다면 비밀번호에 기대는 것이니, 등록됐다는 메일만은 본인에게 가도록 해 둔다(29장).

### 앱 하나에서만 한 번 더

14장 5절에서 미뤄 둔 요구가 있었다. 정산 앱에 들어갈 때만 한 번 더 확인하고 싶다는 것이다. 이 흐름이 Realm에 묶여 있으면 정산 앱의 클라이언트에서 `Advanced` 탭을 열고 `Minimum ACR Value`에 `strong`을 적는 것으로 끝난다. 새싹농장 웹에 비밀번호로 로그인해 둔 브라우저로 정산 앱을 열자, 쿠키가 있는데도 Passkey를 물었다. 앱이 `acr_values=normal`로 낮춰 청해도 똑같이 물었다.

정산 앱을 열 때마다 묻는 것이 번거로우면 2단계의 `Max Age`를 늘린다. 3600으로 두니 한 시간 안에 다시 열 때는 묻지 않았다. 그런데 그 한 시간 동안은 밭 넘기기도 묻지 않고 지나갔다. 같은 단계를 함께 쓰기 때문이다. 정산 앱은 하루에 한두 번 여는 앱이라, 새싹농장은 0을 그대로 두었다.

## 7. 새싹농장에 들여오는 순서

OAuth 스터디 26장 6절에서 Passkey를 들여오는 순서를 정했다. 그 다섯 걸음을 이 장에서 본 설정으로 옮기면 이렇다.

| 할 일 | Keycloak에서 | 어디서 보았나 |
|---|---|---|
| 주소를 정한다 | `Relying party ID` | 3절 |
| 잃었을 때의 길을 만든다 | 복구 코드, 창구의 순서 | 4절 |
| 로그인한 사람에게 권한다 | `kc_action`을 붙인 링크 | 바로 아래 |
| 운영 담당부터 의무로 한다 | `farm-browser`, `Deny access` | 5절 |
| 약한 길을 닫는다 | 비밀번호 지우기 | 3절 |

가운데 줄의 권하기는 앱에서 한다. 로그인을 마친 민지에게 "다음부터는 지문으로 들어올까요?"라고 묻고, 그러겠다고 하면 로그인 요청에 파라미터 하나를 붙여 보낸다.

```text
kc_action=webauthn-register-passwordless:skip_if_exists
```

Keycloak은 등록 화면만 보여 준 다음 앱으로 돌려보내고, 결과를 `kc_action_status`에 적어 준다. 등록을 마치면 `success`가, 그만두면 `cancelled`가 온다. 뒤에 붙인 [`skip_if_exists`](https://www.keycloak.org/docs/latest/server_admin/index.html#_webauthn_aia) 덕분에 이미 등록한 사람은 화면을 보지 않고 `success`로 돌아온다. 파라미터에 적는 이름은 5절에서 서버에 물어본 바로 그 이름이다.

### 몇 명이나 등록했나

권하기 시작했으면 얼마나 따라왔는지 세어 본다. 숫자가 있어야 다음 걸음을 언제 뗄지 정할 수 있다. 콘솔에는 이 숫자가 없으므로 DB에 물어본다.

```bash
docker compose exec db psql -U keycloak keycloak -c "
select c.type, count(distinct c.user_id)
  from credential c
  join user_entity u on u.id = c.user_id
  join realm r on r.id = u.realm_id
 where r.name = 'saessak'
 group by c.type;"
```

```text
         type          | count
-----------------------+-------
 otp                   |     2
 password              |     3
 recovery-authn-codes  |     2
 webauthn-passwordless |     1
```

실습 Realm의 세 사람 가운데 OTP는 둘, Passkey는 하나가 등록했다. 이 두 수가 `password`에 가까워질수록 비밀번호 하나로 들어오는 사람이 줄어든 것이다.

### 사람마다 다르게

세 역할은 잃을 것의 크기가 다르므로 요구하는 것도 다르게 둔다.

운영 담당은 몇 명뿐이고 모든 농장을 볼 수 있다. 가장 먼저, 예외 없이 한다. 기한을 알리고 그 안에 OTP와 Passkey를 모두 등록하게 한다. Passkey는 26장에서 권한 대로 USB 보안 키에 만들고, 하나를 잃을 때를 위해 두 개를 등록한다. `Credentials` 탭에서 한 사람씩 확인하고 나면 `Deny access`로 바꾸고, Passkey가 둘인 사람부터는 비밀번호도 지운다.

농장주에게는 로그인할 때마다 묻지 않는다. 밭 넘기기를 처음 누를 때 등록을 안내하고, 그 뒤로는 6절의 단계 올리기로 그 화면에서만 확인한다. 그때 등록한 Passkey는 로그인할 때도 쓸 수 있으니 비밀번호를 넣을 일도 함께 준다.

작업자에게는 권하기만 한다. 볼 수 있는 것이 자기 농장의 작업 기록뿐이고, 휴대폰 하나를 여럿이 돌려 쓰는 농장도 있다. OTP를 등록한 작업자에게는 로그인할 때 번호를 묻고, 나머지는 15장의 비밀번호 정책과 잠금이 지킨다.

::: warning 실험이 끝났으면 되돌린다
14장부터 여기까지 흐름과 세 사람의 자격 증명을 여러 번 바꿨다. 그대로 두면 다음 장에서 회사 계정으로 들어온 소라가 OTP부터 등록해야 한다. `python3 realm.py saessak`으로 Realm을 다시 만들고, 다음 장이 쓸 그룹은 [8장](/study/keycloak/08-roles-groups) 4절 끝의 명령으로 되살린다.
:::

::: tip 핵심 정리
- OTP와 복구 코드는 비밀번호가 새는 사고를 막지만, 속아서 넣는 사고에는 비밀번호와 함께 넘어간다. 둘 다 버티는 것은 Passkey다.
- OTP는 같은 키와 같은 시각으로 양쪽이 따로 하는 계산이다. 맞는 번호가 거절되면 시계와 이미 쓴 번호를 본다.
- Passkey를 켜도 비밀번호 길은 남는다. 등록을 받기 전에 `Relying party ID`부터 정한다.
- 필수 작업은 등록을 한 번 시킬 뿐이고, 로그인할 때마다 요구하는 것은 인증 흐름이다. 이름이 틀린 필수 작업은 204를 받고도 버려진다.
- 단계 올리기의 등급은 세션에 적혀 갱신해도 이어진다. API는 `acr`과 `auth_time`을 함께 본다.
- 흐름을 고칠 때마다 시험 계정으로 로그인해 정말로 묻는지 확인한다. 설정 화면이나 204는 증거가 되지 못한다.
:::

::: details 확인 문제
1. 보안 점검에서 "전 직원에게 OTP를 적용했다"는 보고를 받았다. 근거는 필수 작업을 다는 스크립트가 모든 사용자에게서 204를 받았다는 것이다. 무엇을 더 확인하겠는가?
2. 운영 담당 모두에게 Passkey를 등록하게 했고, 로그인도 Passkey로 잘 하고 있다. 그런데 한 사람의 비밀번호가 다른 서비스에서 샜다는 소식이 왔다. 이 비밀번호로 들어올 길이 남아 있는가?
3. 민지가 아침에 밭 하나를 넘기며 Passkey로 확인했다. 오후에 민지가 자리를 비운 사이 누군가 같은 브라우저에서 밭 넘기기를 누르자, 확인 없이 넘어갔다. 어디를 고쳐야 하는가?

**답 가이드**
1. 사용자를 다시 읽어 `requiredActions`에 값이 들어 있는지 본다. 이름이 틀리면 204를 받고도 비어 있다. 맞게 달렸더라도 등록을 한 번 시킨 것뿐이라, 시험 계정으로 OTP를 지우고 다시 로그인해서 그냥 들어가지는지 본다. 빠짐없이 쓰게 하려면 흐름으로 요구한다.
2. 남아 있을 수 있다. 비밀번호로 들어왔을 때 `Operator OTP`가 `OTP Form`이면 등록 화면이 열려 공격자가 자기 휴대폰을 등록할 수 있다. `Deny access`로 바꿔 두었거나 비밀번호를 지웠다면 막힌다. 먼저 그 사람의 비밀번호를 바꾸게 하고, 모르는 `LOGIN`과 새로 등록된 자격 증명이 있는지 본다.
3. API가 `acr`만 보고 있다. 등급은 세션에 적혀 갱신할 때마다 `strong`으로 나오므로, 아침의 확인이 오후까지 통했다. `auth_time`이 정해 둔 시간 안인지 함께 확인하고, 지났으면 401로 답해 앱이 다시 확인받게 한다.
:::

## 다음 챕터

[17장](/study/keycloak/17-ldap)에서는 우리 DB에 없는 사람들을 들인다. 회사의 LDAP과 인사 시스템에 이미 있는 계정으로 로그인하게 하고, 퇴사한 사람이 언제부터 들어오지 못하는지 따져 본다.
