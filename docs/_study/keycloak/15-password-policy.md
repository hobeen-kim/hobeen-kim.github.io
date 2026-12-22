---
title: "비밀번호 정책과 계정 잠금"
description: "석 달마다 비밀번호를 바꾸게 해야 하는지부터 따져 정책을 고르고, 비밀번호를 끝없이 넣어 보는 공격을 막는 잠금이 언제 걸리고 어떻게 풀리는지 실제 응답으로 확인한다."
date: 2026-12-22
tags: [Keycloak, 비밀번호, 무차별 대입, 계정 잠금]
prev: /study/keycloak/14-auth-flow
next: /study/keycloak/16-mfa-passkey
---

# 비밀번호 정책과 계정 잠금

::: info 학습 목표
- 지금의 권고에 맞춰 비밀번호 정책을 고르고, 주기적으로 바꾸게 하지 않는 까닭을 설명할 수 있다.
- 정책을 바꿨을 때 누구에게 언제 걸리는지 구분할 수 있다.
- 틀린 횟수에 따라 계정이 얼마 동안 잠기는지 계산할 수 있다.
- "비밀번호가 맞는데 안 된다"는 신고를 받고 원인을 가려낼 수 있다.
- 임시 잠금과 영구 잠금을 저마다 맞는 방법으로 풀 수 있다.
:::

::: tip 시작하기 전에
비밀번호가 저장되는 모습과 필수 작업은 [7장](/study/keycloak/07-users-credentials)에, 로그인할 때 비밀번호 다음에 무엇을 더 묻는지는 [14장](/study/keycloak/14-auth-flow)에 있다. 14장에서 준호에게 등록한 OTP는 지우고 시작한다. 남아 있으면 맞는 비밀번호를 넣은 다음에도 번호를 더 묻는다.
:::

초록영농조합이 새싹농장을 쓰기로 하면서 보안 점검표를 보내왔다. 그 가운데 이런 줄이 있다. "비밀번호를 3개월마다 변경하도록 강제하는가?" 소라는 `master`의 관리자 계정으로 콘솔에 들어가 정책 목록에서 `Expire Password`를 찾았다. 그러다 90을 적으려던 손을 멈췄다. 늘 그렇게 해 왔다는 것 말고는 까닭을 댈 수 없었다.

석 달마다 바꾸게 하면 정말 안전해질까? 이 물음에 답하다 보면 비밀번호에 무엇을 요구해야 하는지가 정해진다. 그다음은 비밀번호를 끝없이 넣어 보는 공격을 막을 차례다. 잠금을 켜는 일은 금방 끝나지만, 잠긴 사람을 풀어 주는 일에는 속기 쉬운 자리가 있다.

## 1. 비밀번호 정책 고르기

### 석 달마다 바꾸게 하면

`Farm2026!`을 쓰던 사람에게 새 비밀번호를 정하라고 하면 무엇을 고를까? `Farm2027!`을 떠올리기 쉽다. 외워야 할 것이 자꾸 바뀌면 사람은 외울 수 있는 만큼만 바꾼다. 노스캐롤라이나대학 연구진이 실제 계정의 비밀번호 이력을 분석해 보니, 바로 앞의 비밀번호를 알면 계정의 17%는 [다섯 번도 안 돼 다음 비밀번호를 맞힐 수 있었다](https://www.ftc.gov/policy/advocacy-research/tech-at-ftc/2016/03/time-rethink-mandatory-password-changes). 게다가 비밀번호를 훔친 사람이 석 달을 기다려 줄 까닭도 없다.

그래서 미국 표준기술연구소(NIST)가 2025년에 내놓은 지침(SP 800-63B 4판)은 정기적으로 바꾸게 하는 것을 [금지한다](https://pages.nist.gov/800-63-4/sp800-63b.html#passwordver). 바꾸게 해야 하는 때는 하나, 비밀번호가 새어 나갔다는 증거가 있을 때다.

우리나라 규정도 같은 쪽으로 움직였다. 온라인 서비스에서 개인정보를 다루는 직원의 비밀번호를 [반기에 한 번 이상 바꾸게](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000204678) 하던 고시는 2023년 9월에 폐지됐다. 지금의 [고시](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준)에는 인증수단을 안전하게 관리하라는 말이 있을 뿐 주기는 없다. 그러니 점검표에는 이렇게 답하면 된다. "주기적으로 바꾸게 하지 않는다. 대신 길이와 유출 여부를 확인하고, 새어 나간 것이 의심되면 바로 바꾸게 한다."

### 대신 요구할 것

주기를 빼고 나면 무엇이 남을까? 같은 지침이 가장 먼저 보는 것은 길이다. 비밀번호 하나로만 로그인하면 15자 이상, 휴대폰의 일회용 번호(OTP) 같은 두 번째 확인이 따로 있으면 8자 이상을 요구한다. 길게 쓰려는 사람을 막지 않도록 적어도 64자까지는 받아 주라고도 한다. 15자가 길어 보이지만 낱말 몇 개를 이으면 어렵지 않고, 비밀번호를 대신 기억해 주는 프로그램에 맡기면 외울 일도 없다.

길이 다음은 이미 알려진 비밀번호인지 보는 일이다. 새어 나간 적이 있거나 서비스 이름처럼 누구나 떠올릴 말이면 거절하고, 왜 안 되는지 알려 준다.

하지 말라는 것도 있다. 대문자와 숫자와 특수문자를 섞으라고 요구하지 않는다. `password`를 쓰려던 사람은 그런 규칙을 만나면 `Password1!`로 맞추고, 공격하는 쪽도 그것을 알고 먼저 넣어 본다.

### Keycloak에 옮기기

새 Realm에는 비밀번호 정책이 [하나도 없다](https://www.keycloak.org/docs/latest/server_admin/index.html#_password-policies). 실습 Realm에서 `1234`가 통한 것도 그래서다. `Authentication`의 `Policies` 탭에서 `Password policy`를 열고 `Add policy`에서 하나씩 골라 더한다. 앞의 권고를 옮기는 데는 네 줄이면 된다.

![최소 길이 15, 아이디와 이메일 금지, 금지 목록 파일까지 네 가지를 더한 Password policy 화면](/images/study-keycloak/15-password-policy-light.png)
![최소 길이 15, 아이디와 이메일 금지, 금지 목록 파일까지 네 가지를 더한 Password policy 화면](/images/study-keycloak/15-password-policy-dark.png)

`Not Contains Username`은 아이디가 들어간 비밀번호를, `Not Email`은 이메일 주소를 그대로 쓴 비밀번호를 막는다. `Digits`나 `Special Characters`처럼 글자 종류를 요구하는 정책도 목록에 있지만 앞에서 본 까닭으로 넣지 않았다. 긴 비밀번호는 처음부터 막지 않으므로 64자는 따로 챙길 것이 없다.

정책은 Realm에 하나뿐이라 사람마다 다르게 걸 수 없다. 비밀번호만 쓰는 사람과 OTP까지 쓰는 사람이 섞여 있으면 긴 쪽인 15자에 맞춘다. 운영 담당에게만 더 엄하게 하고 싶으면 비밀번호 규칙이 아니라 14장처럼 흐름에 확인을 하나 더한다.

### 금지 목록 만들기

`Password Blacklist`의 값은 파일 이름이다. 막을 비밀번호를 [한 줄에 하나씩](https://www.keycloak.org/docs/latest/server_admin/index.html#password-blacklist) 적은 파일을 서버의 `data/password-blacklists` 폴더에 두고, 그 이름을 정책에 적는다. 컨테이너라면 `/opt/keycloak` 아래의 `data`다.

그런 목록은 어디서 구할까? 새어 나간 비밀번호를 모은 곳으로는 Have I Been Pwned가 널리 알려져 있지만, 거기서 내려받을 수 있는 것은 원래 글자를 알아볼 수 없게 바꾼 [해시](https://haveibeenpwned.com/Passwords)라 이 파일에 넣을 수 없다. 글자 그대로 모은 것이 필요하면 보안 점검용 목록을 모아 둔 [SecLists](https://github.com/danielmiessler/SecLists/tree/master/Passwords/Common-Credentials)에서 고른다. 흔한 비밀번호 100만 개가 든 목록을 받아 세어 보니 15자 이상은 5천 개 남짓, 0.5%뿐이었다. 나머지는 길이 규칙이 이미 막아 주므로 파일에는 긴 것만 추리고, 새싹농장을 쓰는 사람이 떠올릴 만한 말을 보탠다.

```bash
BASE=https://raw.githubusercontent.com/danielmiessler/SecLists/master/Passwords
curl -sO $BASE/Common-Credentials/Pwdb_top-1000000.txt
awk 'length($0) >= 15' Pwdb_top-1000000.txt > farm-denylist.txt
printf '%s\n' saessak-farm-2026 saessaknongjang >> farm-denylist.txt

# 이미지에는 이 폴더가 없으므로 만든 다음 복사한다
docker compose exec keycloak mkdir -p /opt/keycloak/data/password-blacklists
docker compose cp farm-denylist.txt keycloak:/opt/keycloak/data/password-blacklists/
```

Keycloak은 대소문자를 가리지 않고 견주지만, 통째로 같을 때만 막는다. `saessak-farm-2026`을 적어 두면 `Saessak-Farm-2026`은 막히고 `saessak-farm-2026!`은 통과한다. 없는 파일의 이름을 적으면 정책이 저장되지 않고, 서버 로그에 `Password denylist … not found!`가 남는다.

이렇게 복사한 파일은 컨테이너를 새로 만들 때 함께 사라진다. 서버는 Realm을 읽어 올 때 정책에 적힌 파일까지 찾으므로, 파일 없이 다시 뜨면 그 Realm의 로그인이 모두 500으로 끝난다(추론). 그러니 실습을 마치면 장 끝의 명령으로 정책을 비운다. 실제로 쓸 때는 [23장](/study/keycloak/23-production-config)에서 만드는 컨테이너 이미지에 파일을 넣어 둔다. 서버가 여러 대여도 모두 같은 파일을 갖게 된다.

## 2. 정책이 언제 확인되나

최소 길이를 15로 저장한 다음 민지로 로그인해 보았다. 민지의 비밀번호는 여전히 `1234`인데 아무 일 없이 들어갔다. 정책은 비밀번호를 새로 정할 때만 확인하기 때문이다. 이미 저장된 것은 해시뿐이라, 규칙에 맞지 않는 사람이 몇 명인지 세어 볼 수도 없다.

새로 정하는 자리에서는 바로 걸린다. 준호의 비밀번호를 아이디와 똑같은 `junho`로 바꾸려 하자 이런 답이 왔다.

```http
PUT /admin/realms/saessak/users/463b9db2-6a40-4a29-979c-9bd080687da5/reset-password HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{"type": "password", "value": "junho", "temporary": false}

HTTP/1.1 400 Bad Request
Content-Type: application/json

{
  "error": "invalidPasswordMinLengthMessage",
  "error_description": "잘못된 비밀번호: 최소 길이는 15입니다."
}
```

짧은 데다 아이디까지 들어 있는데 돌아온 까닭은 하나다. 여러 규칙을 어겨도 먼저 걸린 것만 알려 주므로, 사용자는 하나를 고치면 다음 규칙에 또 거절당한다. 규칙을 적게 두어야 하는 까닭이 여기에도 있다.

이미 있는 사람에게도 새 정책을 적용하려면 비밀번호를 새로 정하게 해야 한다. 민지에게 7장에서 본 필수 작업 `Update Password`를 달고 다시 로그인해 보았다. 이번에는 `1234`를 넣자 새 비밀번호를 정하는 화면이 나왔고, 거기에 짧은 것을 적자 같은 문구로 거절했다. 사람이 많으면 [27장](/study/keycloak/27-admin-api)에서처럼 목록을 빠짐없이 읽어 오며 한 명씩 달아 준다.

### 만료 정책은 켜는 날이 고비다

계약 때문에 어쩔 수 없이 `Expire Password`를 켜야 할 때도 있다. 이 정책만은 이미 있는 비밀번호에도 걸린다. 90을 적어 저장하고, 비밀번호를 정한 지 100일 된 준호와 30일 된 민지로 로그인해 보았다. 민지는 그대로 들어갔고 준호는 비밀번호를 바꾸라는 화면을 만났다. 비밀번호를 정한 지 90일이 넘은 사람 모두가 켠 날부터 한꺼번에 이 화면을 본다는 뜻이다. 화면이 없는 곳은 아예 멈춘다. 준호의 비밀번호로 토큰을 청하자 400과 `Account is not fully set up`이 돌아왔다.

준호가 새 비밀번호 칸에 쓰던 비밀번호를 그대로 다시 넣자 통과했다. 바꾸게 했을 뿐 달라진 것은 없다. 같은 비밀번호를 막으려면 최근에 쓴 것을 기억해 두는 `Not Recently Used`까지 함께 걸어야 한다. 그래도 1절에서 본 대로 끝자리만 바꾸는 것까지 막지는 못한다.

## 3. 무차별 대입 막기

정책을 지킨 비밀번호도 사람이 지은 것이라, 끝없이 넣어 볼 수 있으면 언젠가는 맞는다. 가능한 것을 하나씩 넣어 보는 이런 공격을 **무차별 대입**(brute force)이라고 한다. 얼마나 빨리 넣어 볼 수 있을까? 실습 서버에서 준호의 비밀번호를 40번 틀리는 데 1.2초가 걸렸다. 한 번에 하나씩만 넣어도 하루에 288만 개다. 40번을 틀린 다음 맞는 비밀번호를 넣자 아무 일 없었다는 듯 로그인됐다. 틀린 횟수를 세어 계정을 잠그는 기능이 [처음에는 꺼져 있기](https://www.keycloak.org/docs/latest/server_admin/index.html#password-guess-brute-force-attacks) 때문이다.

개인정보를 다루는 서비스라면 켤지 말지 고민할 일도 아니다. 1절에서 본 지금의 고시는 인증에 일정 횟수 이상 실패하면 접근을 제한하라고 정해 두었다. `Realm settings`의 `Security defenses` 탭에서 `Brute force detection`을 열고 `Brute Force Mode`를 `Lockout temporarily`로 바꾼다.

![Brute Force Mode를 Lockout temporarily로 고르고 Max login failures를 10으로 정한 화면](/images/study-keycloak/15-brute-force-light.png)
![Brute Force Mode를 Lockout temporarily로 고르고 Max login failures를 10으로 정한 화면](/images/study-keycloak/15-brute-force-dark.png)

### 얼마나 잠기나

몇 번까지 봐주고 얼마나 기다리게 할까? 칸이 많지만 셋만 보면 된다. 몇 번 틀리면 잠글지, 곧 문턱은 `Max login failures`가 정한다. 한 번에 얼마씩 잠글지는 `Wait increment`가, 길어도 얼마까지 잠글지는 `Max wait`가 정한다. 문턱을 5번으로 두고 나머지를 기본값인 1분과 15분으로 두면 이렇게 된다.

| 몇 번째로 틀렸나 | 잠기는 시간 |
|---|---:|
| 1~4 | 없음 |
| 5~9 | 1분 |
| 10~14 | 2분 |
| 15~19 | 3분 |
| 75부터 | 15분 |

문턱에 닿은 뒤로는 한 번 틀릴 때마다 다시 잠긴다. 잠기는 시간은 틀린 횟수가 문턱의 배수에 닿을 때마다 1분씩 늘다가 15분에서 멈춘다. `Strategy to increase wait time`을 `Linear`로 바꾸면 배수를 기다리지 않고 틀릴 때마다 늘어난다. 잠겨 있는 동안 넣어 본 것은 횟수에 들어가지 않는다. 맞는 비밀번호로 로그인하거나 12시간 동안 틀리지 않으면(`Failure reset time`) 횟수는 0으로 돌아간다.

문턱에 닿지 않아도 잠길 때가 있다. 1초 안에 두 번 틀리면 사람이 치는 것이 아니라고 보고 바로 1분을 잠근다. 화면 아래쪽의 `Quick login check milliseconds`와 `Minimum quick login wait`가 이 두 값이다.

비밀번호를 맞게 넣고도 세는 일이 있다. 로그인 흐름의 `Deny access`([14장](/study/keycloak/14-auth-flow) 6절)에 막힌 것도 한 번으로 친다. 안내 문구를 보고도 몇 번 더 해 본 사람은 어느새 잠겨서, 그 뒤로는 맞는 비밀번호에도 틀렸다는 말을 듣는다.

이렇게 막으면 하루에 넣어 볼 수 있는 비밀번호가 크게 준다. 다음은 기본 대기 시간일 때 첫날에 몇 개를 넣어 볼 수 있는지 셈한 값이다.

| `Max login failures` | 첫날에 넣어 볼 수 있는 수 |
|---|---:|
| 막지 않을 때 | 2,880,000 |
| 30(기본값) | 308 |
| 10 | 175 |
| 5 | 135 |

효과의 대부분은 켜는 데서 나온다. 문턱을 30에서 5로 낮춰도 135개는 넣어 볼 수 있고, 사흘쯤 지나면 어느 쪽이든 15분에 하나꼴로 같아진다. 그런데 문턱이 낮을수록 몇 번 잘못 친 사람까지 잠긴다. 새싹농장은 10번으로 정했다.

### 비밀번호가 맞아도 틀렸다고 한다

잠긴 사람에게는 무엇이 보일까? 문턱을 5번으로 두고 준호의 비밀번호를 다섯 번 틀린 다음, 맞는 비밀번호를 넣어 보았다. 로그인되지 않는 것은 당연한데 화면의 문구가 뜻밖이었다. "잘못된 사용자 이름 또는 비밀번호입니다." 잠겼다는 말은 어디에도 없다. 잠기지 않은 민지의 비밀번호를 틀렸을 때도, 아예 없는 아이디인 `nobody`를 넣었을 때도 같은 문구였다. 세 화면의 HTML을 견줘 봐도 입력한 아이디와 열 때마다 바뀌는 값 말고는 다른 데가 없었다. 화면 없이 비밀번호로 토큰을 청해 봐도 셋 모두 400과 `Invalid user credentials`가 돌아왔다.

일부러 그렇게 만들었다. 잠긴 계정에 "계정이 잠겼습니다"라고 알려 준다면, 공격하는 쪽은 아무 아이디나 다섯 번씩 틀려 보는 것으로 그 아이디가 있는지 알아낸다. 없는 아이디는 잠기지 않기 때문이다. 그래서 Keycloak은 셋을 구별할 수 없는 [한 가지 말로](https://www.keycloak.org/docs/latest/server_admin/index.html#password-guess-brute-force-attacks) 답하고, 진짜 까닭은 이벤트에만 남긴다.

![비밀번호가 틀림, 잠긴 계정, 없는 아이디가 화면에는 같은 문구로, 이벤트에는 서로 다른 이름으로 남는 모습](/images/study-keycloak/15-one-answer-light.png)
![비밀번호가 틀림, 잠긴 계정, 없는 아이디가 화면에는 같은 문구로, 이벤트에는 서로 다른 이름으로 남는 모습](/images/study-keycloak/15-one-answer-dark.png)

Keycloak은 이벤트를 처음에는 저장하지 않는다. [29장](/study/keycloak/29-events-monitoring)의 방법으로 저장을 켜 두고 준호의 기록을 꺼내 보니, 어디서 잠겼는지가 드러났다. 앞쪽의 비슷한 줄은 뺐다.

```text
11:01:01  LOGIN_ERROR                         invalid_user_credentials
11:01:01  USER_DISABLED_BY_TEMPORARY_LOCKOUT  num_failures=5  not_before=11:02:01
11:01:02  LOGIN_ERROR                         user_temporarily_disabled
11:01:04  LOGIN_ERROR                         user_temporarily_disabled
```

다섯 번째로 틀린 순간 잠겼고 11시 2분 1초에 풀린다. 마지막 줄이 맞는 비밀번호를 넣은 때다. 그러니 "비밀번호가 맞는데 안 된다"는 전화를 받으면 다시 넣어 보라고 하기 전에 이벤트부터 본다.

사용자에게 불친절한 것은 사실이다. NIST의 지침도 [얼마나 기다려야 하는지 알려 주라고](https://pages.nist.gov/800-63-4/sp800-63b.html#passwordusability) 권한다. 잠겼을 때 쓰는 문구는 `accountTemporarilyDisabledMessage`라는 이름으로 따로 있어서, 이것만 고치면 잠긴 사람에게 다른 말을 보일 수 있다. 문구를 고치는 법은 [19장](/study/keycloak/19-theme)에 있다. 다만 그 순간부터 계정이 있다는 사실도 함께 알려 주게 되므로, 아이디가 이미 널리 알려진 사내 시스템 같은 곳에서만 고른다.

## 4. 임시 잠금과 영구 잠금

지금까지 본 것은 시간이 지나면 저절로 풀리는 **임시 잠금**(temporary lockout)이다. `Brute Force Mode`에는 `Lockout permanently`도 있다. 문턱에 닿은 계정을 관리자가 풀어 줄 때까지 막는 **영구 잠금**(permanent lockout)이다. 더 엄해 보이니, 운영 담당처럼 중요한 사람이 쓰는 Realm에는 이쪽이 맞을 것 같다.

그런데 계정을 잠그는 데는 비밀번호가 필요 없다. 소라의 아이디만 알면 누구든 아무 비밀번호나 몇 번 넣어 소라를 잠글 수 있다. 아이디가 이메일 주소라면 알아내기도 쉽다. 작업자 명단을 손에 넣은 사람은 수확철 아침에 농장 전체를 잠글 수도 있다. 공식 문서도 잠금이 [서비스를 멈추는 공격에 쓰일 수 있다고](https://www.keycloak.org/docs/latest/server_admin/index.html#downside-of-keycloak-brute-force-detection) 적어 둔다.

임시 잠금이라면 공격이 멈추고 길어야 15분 뒤에 저절로 풀린다. 영구 잠금에서는 요청 몇 번으로 만든 잠금이 관리자가 손댈 때까지 남는다. 그래서 새싹농장은 임시 잠금을 고른다. 관리자가 모여 있는 `master` Realm이라면 더 그렇다. 풀어 줄 사람까지 잠기면 되돌릴 길이 좁아진다.

둘을 잇는 `Lockout permanently after temporary lockout`도 있다. 임시 잠금을 정해 둔 횟수(`Maximum temporary lockouts`)만큼 겪고도 또 틀리면 그때 영구로 잠근다. 며칠씩 이어지는 공격에 끝을 두고 싶을 때 쓴다. NIST의 지침은 잇달아 틀리는 횟수를 [100번 이하로](https://pages.nist.gov/800-63-4/sp800-63b.html#throttle) 묶으라고 하는데, 문턱을 10, 임시 잠금 횟수를 90으로 두면 100번째에 영구로 잠긴다. 거기까지 가는 데 일곱 시간이 넘게 걸리므로, 아이디만 아는 사람이 남을 그 자리에서 영구로 잠그지는 못한다.

비밀번호를 이미 알아낸 사람이 OTP만 바꿔 가며 넣어 볼 수도 있다. OTP를 틀린 것도 같은 횟수에 들어가므로 임시 잠금은 똑같이 걸린다. 여기에 끝을 두는 값이 `Maximum Secondary Authentication Failures`다. OTP를 틀린 횟수가 이 수를 넘으면 임시 잠금을 골랐더라도 영구로 잠근다. 비밀번호를 맞힌 사람만 일으킬 수 있는 잠금이라, 아이디만 아는 사람이 남을 잠그는 데는 쓰지 못한다. 처음에는 쓰지 않는다는 뜻의 0이 들어 있다. 14장처럼 운영 담당에게 OTP를 강제했다면 공식 문서가 예로 드는 [100](https://www.keycloak.org/docs/latest/server_admin/index.html#secondary-authentication-failures-lockout)을 적어 둔다.

### 잠금으로 막지 못하는 공격

잠금은 계정마다 따로 센다. 그래서 수만 개의 아이디에 한 번씩만 넣어 보는 공격은 문턱에 닿지 않는다. 흔한 비밀번호 하나를 여러 아이디에 돌려 가며 넣어 보는 것을 **비밀번호 스프레이**(password spraying)라고 하고, 다른 서비스에서 새어 나온 아이디와 비밀번호를 짝지어 그대로 넣어 보는 것을 **크리덴셜 스터핑**(credential stuffing)이라고 한다.

앞의 공격은 흔한 비밀번호를 받지 않는 1절의 정책이 줄여 준다. 뒤의 공격에서는 비밀번호가 맞으므로 14장과 16장의 두 번째 확인이 있어야 막힌다. 한 주소에서 쏟아지는 요청은 Keycloak에 닿기 전에 앞에 둔 프록시나 방화벽에서 줄이고, 실패가 갑자기 늘지 않는지는 29장의 지표로 지켜본다.

## 5. 임시 잠금 풀기

임시 잠금은 기다리면 풀린다. 급하다면 관리자가 `Users`에서 준호를 열고 `Details` 탭 맨 아래의 `Temporarily locked`를 끈다. 여러 사람이 한꺼번에 잠겼으면 `Users` 목록 위쪽의 점 세 개를 눌러 `Unlock all users`를 고른다. 영구 잠금된 사람이 섞여 있다면 누르기 전에 6절을 먼저 읽는다.

API로는 상태를 먼저 읽는다.

```http
GET /admin/realms/saessak/attack-detection/brute-force/users/463b9db2-6a40-4a29-979c-9bd080687da5 HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…

HTTP/1.1 200 OK
Content-Type: application/json

{
  "failedLoginNotBefore": 1797904921,
  "numFailures": 5,
  "numTemporaryLockouts": 1,
  "disabled": true,
  "numSecondaryAuthFailures": 0,
  "lastIPFailure": "127.0.0.1",
  "lastFailure": 1797904861614
}
```

`disabled`가 `true`면 잠긴 것이고 `failedLoginNotBefore`는 풀리는 시각이다. 사용자를 조회했을 때 나오는 `enabled`는 여전히 `true`이므로 그 값으로는 알 수 없다.

풀기 전에 볼 것은 `lastIPFailure`다. 마지막으로 틀린 요청이 준호가 모르는 주소에서 왔다면 누군가 두드리고 있는 것이라, 풀어도 곧 다시 잠긴다. 그 주소부터 막는다. 누구를 조회해도 같은 주소가 나온다면 앞에 둔 프록시의 주소일 수 있다. 그럴 때는 [23장](/study/keycloak/23-production-config)의 `proxy-headers`를 맞춰야 진짜 주소가 보인다.

확인했으면 방금 읽은 경로에 `DELETE`를 보낸다. 204가 오고 틀린 횟수까지 0이 된다. 서버를 다시 시작하는 것으로는 풀리지 않는다. 26.8부터는 이 기록도 [DB에 남는다](/study/keycloak/24-clustering).

### 비밀번호를 바꿔도 풀리지 않을 때

사용자가 스스로 푸는 길도 있다. 기본 설정에서는 잠긴 준호가 비밀번호 찾기로 새 비밀번호를 정하자 그 자리에서 로그인되고 잠금도 풀렸다. 로그인에 성공하면 횟수가 0이 되기 때문이다.

14장처럼 `Force login after reset`을 켠 Realm에서는 달랐다. 비밀번호를 정한 뒤 곧바로 로그인되지 않으니 횟수도 그대로 남았다. 준호는 방금 정한 비밀번호를 넣고도 틀렸다는 말을 들었다. 이 설정을 쓴다면 비밀번호를 바꿨는데도 안 된다는 전화가 올 수 있다. 몇 분 뒤에 다시 해 보라고 하거나 관리자가 풀어 준다.

## 6. 영구 잠금 풀기

`Lockout permanently`로 바꾸고 준호를 다시 다섯 번 틀리게 했다. 상태를 읽으면 `failedLoginNotBefore`에 `9223372036854775807`이라는 수가 들어 있다. 이 칸에 적을 수 있는 가장 큰 값으로, 저절로 풀리는 때가 없다는 뜻이다.

5절에서 하던 대로 `DELETE`를 보내면 어떻게 될까? 이번에도 204가 온다. 상태를 다시 읽으면 풀린 것처럼 보인다.

```json
{
  "failedLoginNotBefore": 0,
  "numFailures": 0,
  "numTemporaryLockouts": 0,
  "disabled": false,
  "numSecondaryAuthFailures": 0,
  "lastIPFailure": "n/a",
  "lastFailure": 0
}
```

그런데 준호가 맞는 비밀번호를 넣어도 여전히 틀렸다고 나온다. 지워진 것은 횟수뿐이다. 영구 잠금은 문턱에 닿는 순간 사용자를 꺼 버리는 것이라, 사용자를 읽어 봐야 보인다. 볼 것만 남기면 이렇다.

```json
{
  "username": "junho",
  "enabled": false,
  "attributes": { "disabledReason": ["permanentLockout"] }
}
```

`enabled`가 `false`로 남아 있다. 풀려면 사용자를 다시 켠다. 이메일까지 지워지던 7장의 함정은 요청에 `attributes`를 넣을 때만 생기므로 여기서는 걱정하지 않아도 된다.

```http
PUT /admin/realms/saessak/users/463b9db2-6a40-4a29-979c-9bd080687da5 HTTP/1.1
Host: localhost:8180
Authorization: Bearer eyJhbGciOi…
Content-Type: application/json

{"enabled": true}

HTTP/1.1 204 No Content
```

준호는 바로 로그인했다. 켜는 순간 `disabledReason`과 틀린 횟수도 함께 지워졌다. 같은 요청을 임시 잠금된 사용자에게 보내 봐도 풀렸다. 그러니 자동화에는 `DELETE`보다 이 요청이 낫다. 다만 관리자가 일부러 끈 계정까지 켜 버리므로, 보내기 전에 `disabledReason`을 확인한다.

![임시 잠금은 시간이 지나거나 관리자가 풀고, 영구 잠금은 Enabled를 다시 켜야만 풀리는 상태 그림](/images/study-keycloak/15-lock-states-light.png)
![임시 잠금은 시간이 지나거나 관리자가 풀고, 영구 잠금은 Enabled를 다시 켜야만 풀리는 상태 그림](/images/study-keycloak/15-lock-states-dark.png)

주황 화살표가 옛 글과 자동화 스크립트에서 자주 틀리는 자리다. 204와 `disabled: false`만 보고 풀었다고 여기면 준호는 계속 밖에 서 있게 된다.

콘솔에서는 스위치 두 개를 짝지어 본다. 영구 잠금된 준호를 열면 이렇게 나온다.

![영구 잠금된 준호의 상세 화면. 오른쪽 위는 Disabled이고 아래의 Temporarily locked는 On이다](/images/study-keycloak/15-locked-user-light.png)
![영구 잠금된 준호의 상세 화면. 오른쪽 위는 Disabled이고 아래의 Temporarily locked는 On이다](/images/study-keycloak/15-locked-user-dark.png)

아래의 `Temporarily locked`는 이름과 달리 영구 잠금에서도 `On`이다. 이것을 끄면 콘솔은 `DELETE`가 아니라 방금 본 `PUT`을 보내므로, 어느 잠금이든 이 스위치 하나로 풀린다.

`Users` 목록의 `Unlock all users`는 거꾸로 `DELETE`를 보낸다. 영구 잠금된 사람은 풀리지 않고, 횟수가 지워진 탓에 `Temporarily locked`만 `Off`로 바뀐다. 관리자가 끈 계정과 똑같은 모습이 되어 가려내기가 더 어려워지므로, 영구 잠금된 사람이 있을 때는 누르지 않는다.

### 창구에서 할 순서

잠긴 사람과 꺼진 사람은 겪는 일이 조금씩 다르다. 전화를 받으면 무엇이 보이는지부터 묻는다.

| 무슨 일인가 | 콘솔의 두 스위치 | 맞는 비밀번호를 넣으면 | 비밀번호 찾기 메일 |
|---|---|---|---|
| 임시 잠금 | `Enabled`, `On` | 틀렸다고 한다 | 온다 |
| 영구 잠금 | `Disabled`, `On` | 틀렸다고 한다 | 오지 않는다 |
| 관리자가 끔 | `Disabled`, `Off` | 비활성화됐다고 한다 | 오지 않는다 |

영구 잠금된 사람이 가장 답답하다. 맞는 비밀번호를 틀렸다고 하고, 비밀번호 찾기는 메일을 보냈다고 하는데 메일은 끝내 오지 않는다. 두 가지를 함께 말하는 신고라면 영구 잠금부터 의심하고, 다음 순서로 푼다.

1. 전화한 사람이 준호가 맞는지 확인한다. 등록된 번호로 되거는 것이 확실하다.
2. `Users`에서 준호를 열고 두 스위치를 표와 견준다. `Disabled`와 `Off`라면 누군가 일부러 끈 것이니, 끈 사람에게 확인하기 전에는 켜지 않는다. 다만 누가 이미 `DELETE`를 보냈다면 영구 잠금도 이렇게 보인다. 그때는 준호의 화면이 여전히 틀렸다고 말하고, `Events` 탭에 `USER_DISABLED_BY_PERMANENT_LOCKOUT`이 남아 있다.
3. 같은 탭에서 틀린 요청이 온 주소를 본다. 준호가 모르는 주소면 프록시나 방화벽에서 막고 나서 다음으로 간다.
4. `Temporarily locked`를 끈다. 이미 `Off`로 보이는 영구 잠금이면 오른쪽 위의 스위치를 켠다. 8장에서 보기만 맡긴 계정으로는 403이 나므로 `master`의 관리자 계정으로 한다.
5. 준호가 비밀번호를 잊은 것이라면 7장의 메일로 새 비밀번호를 정하게 한다.
6. 전화를 끊기 전에 로그인되는지 확인한다.

::: details 까닭을 가려 푸는 스크립트
`realm.py`와 같은 폴더에 `unlock.py`로 저장하고 `python3 unlock.py junho`처럼 돌린다. 두 잠금은 풀고, 관리자가 끈 계정은 켜지 않고 알려 주기만 한다.

```python
import sys
from urllib.parse import quote
from realm import admin_token, call

TOKEN, API = admin_token(), "/admin/realms/saessak"
user = call("GET", f"{API}/users?exact=true&username={quote(sys.argv[1])}", token=TOKEN)[0]
reason = user.get("attributes", {}).get("disabledReason")

if user["enabled"] or reason == ["permanentLockout"]:
    call("PUT", f"{API}/users/{user['id']}", {"enabled": True}, TOKEN)
    print("잠금을 풀고 틀린 횟수를 지웠다")
else:
    print("잠긴 것이 아니라 누군가 끈 계정이다. 끈 사람에게 먼저 확인한다")
```
:::

::: warning 실험이 끝났으면 되돌린다
다음 장은 14장에서 만든 흐름을 이어 쓴다. 그러니 Realm을 통째로 다시 만들지 않고 이 장에서 바꾼 것만 되돌린다. 영구 잠금을 남겨 두면 다음 장에서 번호를 몇 번 틀렸을 때 계정이 꺼진다. `kc`는 14장 5절에서 만든 함수다.

```bash
kc update realms/saessak -s 'passwordPolicy=""' -s bruteForceProtected=false \
  -s permanentLockout=false -s failureFactor=30
for u in minji junho; do
  kc set-password -r saessak --username $u --new-password 1234
done
```
:::

::: tip 핵심 정리
- 주기적으로 바꾸게 하지 않는다. 길이를 15자로 늘리고, 이미 알려진 비밀번호를 막고, 새어 나간 것이 의심될 때 바꾸게 한다.
- 정책은 비밀번호를 새로 정할 때만 확인한다. `Expire Password`만은 이미 있는 비밀번호에도 걸려, 켜는 날 오래된 사람이 한꺼번에 막힌다.
- 틀린 횟수를 세는 기능은 처음에 꺼져 있다. 문턱을 낮추는 것보다 켜는 것이 훨씬 중요하다.
- 잠긴 사람은 비밀번호가 맞아도 틀렸다는 말을 듣는다. 진짜 까닭은 이벤트에만 남으므로 저장을 미리 켜 둔다.
- 잠금은 남의 계정을 막는 데도 쓰일 수 있으므로 임시 잠금을 기본으로 고른다.
- `attack-detection`에 보내는 `DELETE`는 임시 잠금만 푼다. 영구 잠금은 사용자를 다시 켜야 풀린다.
:::

::: details 확인 문제
1. 고객사가 계약 조건으로 "비밀번호 90일 변경"을 끝내 요구한다. `Expire Password`를 켜기 전에 무엇을 준비하겠는가?
2. 준호가 비밀번호가 맞는데 틀렸다고 나온다며 전화했다. 이벤트에는 `user_temporarily_disabled`가 한 시간째 이어지고, 틀린 요청은 준호가 모르는 주소에서 온다. 바로 풀어 주면 되는가?
3. 잠금을 풀어 주는 사내 도구가 `DELETE /attack-detection/brute-force/users/{id}`를 부르고, 상태의 `disabled`가 `false`면 "해제 완료"라고 적는다. 어떤 신고가 들어오게 되며, 무엇을 고쳐야 하는가?

**답 가이드**
1. 켜는 날 비밀번호를 정한 지 90일이 넘은 사람이 모두 걸린다. 미리 알리고 며칠에 나눠 새 비밀번호를 정하게 해 둔다. 사용자의 비밀번호로 토큰을 받는 프로그램이 있으면 그날 멈추므로 서비스 계정으로 바꿔 놓는다. 같은 비밀번호를 다시 넣지 못하게 `Not Recently Used`도 함께 건다. 정책은 Realm 전체에 걸리므로, 그 고객사만의 요구라면 고객사의 로그인 서버에 맡기는 방법(18장)도 견줘 본다.
2. 풀어도 공격이 이어지는 동안은 곧 다시 잠긴다. 프록시나 방화벽에서 그 주소를 먼저 막고 풀어 준다. 그 주소에서 성공한 `LOGIN`이 있었는지도 확인한다. 있었다면 비밀번호가 새어 나간 것이니 세션을 끊고 새로 정하게 한다.
3. 영구 잠금된 사람이 "풀었다는데도 안 된다"고 신고한다. `DELETE`는 횟수만 지우고 사용자는 꺼진 채로 두기 때문이다. 상태가 아니라 사용자의 `enabled`를 보고, `disabledReason`이 `permanentLockout`일 때만 다시 켠다. 까닭을 따지지 않고 켜면 관리자가 일부러 끈 계정까지 살아난다.
:::

## 다음 챕터

[16장](/study/keycloak/16-mfa-passkey)에서는 비밀번호 하나로 모자란 자리에 OTP와 Passkey를 더하고, 잃어버렸을 때 돌아오는 길까지 마련한다.
