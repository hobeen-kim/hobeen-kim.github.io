---
title: "로그인 흐름 바꾸기"
description: "운영 담당에게만 OTP를 더 묻는다는 요구 하나를 끝까지 이루면서, 인증 흐름의 층마다 걸리는 규칙과 흐름을 복사하고 묶고 되돌리는 법을 익힌다."
date: 2026-12-22
tags: [Keycloak, 인증 흐름, OTP]
prev: /study/keycloak/13-token-exchange
next: /study/keycloak/15-password-policy
---

# 로그인 흐름 바꾸기

::: info 학습 목표
- 인증 흐름의 나무를 따라가며 누구에게 무엇을 묻게 되는지 예측할 수 있다.
- 한 층에 실행 조건을 섞었을 때 빠지는 단계를 찾아낼 수 있다.
- 기본 흐름을 복사해, 역할에 따라 OTP를 더 묻는 흐름을 만들 수 있다.
- 새 흐름을 앱 하나에서 시험한 뒤 Realm에 묶고, 잘못 묶었을 때 되돌릴 수 있다.
- OTP를 등록하지 않은 사람이 OTP 단계에서 어떻게 되는지 실행 조건별로 구분할 수 있다.
:::

::: tip 시작하기 전에
기본 로그인 흐름을 처음 훑은 [3장](/study/keycloak/03-core-concepts)의 4절과, 역할을 다룬 [8장](/study/keycloak/08-roles-groups)을 먼저 읽는다. 여기서 만든 흐름은 16장에서 이어 쓰므로 지우지 않는다.

따라 해 보려면 준호에게만 OTP를 등록해 둔다. 계정 콘솔의 "계정 보안"에서 하고, 휴대폰 앱이 없으면 16장 2절의 짧은 코드로 번호를 만든다. 민지와 소라에게는 없어야 하니, 7장에서 시험 삼아 등록했다면 관리 콘솔에서 `Users`의 `Credentials` 탭을 열어 지운다.
:::

소라는 새싹농장의 운영 담당이다. 모든 농장의 자료를 볼 수 있어서 소라의 비밀번호 하나가 새면 농장 전체가 샌다. 그래서 운영 담당이 로그인할 때는 비밀번호에 더해 휴대폰의 일회용 번호(OTP)까지 묻기로 했다. 농장주와 작업자는 지금처럼 비밀번호만으로 들어오고, 스스로 OTP를 등록한 사람만 번호를 더 넣는다. 개인정보를 다루는 사람이 밖에서 시스템에 들어올 때 일회용 비밀번호 같은 안전한 인증수단을 쓰게 하는 것은 「개인정보의 안전성 확보조치 기준」이 정한 [의무](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준)이기도 하다.

한 문장으로 끝나는 요구라 금방 될 것 같다. 그런데 실습 서버에서 해 보니 단계를 분명히 넣었는데 아무것도 묻지 않기도 하고, 소라만 붙잡으려다 모두가 못 들어오기도 했다. 부딪힌 자리마다 규칙이 하나씩 있었으니, 그 순서대로 따라가 보자.

## 1. 흐름은 나무다

무엇을 더할지 정하려면 지금 무엇을 묻고 있는지부터 알아야 한다. `Authentication`의 `Flows` 탭에서 `browser`를 누르면 3장에서 글자로 본 기본 흐름이 나온다. `Organization`의 안쪽은 접어 두었다.

![기본 browser 흐름의 단계와 실행 조건이 들여쓰기로 늘어선 관리 콘솔 화면](/images/study-keycloak/14-browser-flow-light.png)
![기본 browser 흐름의 단계와 실행 조건이 들여쓰기로 늘어선 관리 콘솔 화면](/images/study-keycloak/14-browser-flow-dark.png)

한 줄이 실행 단계(execution) 하나다. 이름 앞에 `execution`이나 `Step`이라고 적힌 줄이 실제로 무언가를 확인한다. 맨 위층에 놓이면 `execution`, 그 안쪽에 놓이면 `Step`이라고 나올 뿐 둘은 같은 것이다. `flow`라고 적힌 줄은 스스로 확인하는 것 없이 다른 단계를 담고 있다. 이런 줄을 **하위 흐름**(sub-flow)이라고 하고, 담긴 단계는 그 아래에 한 칸 들여 쓰여 있다. 그래서 위아래로 늘어선 목록처럼 보여도 실은 가지를 친 나무다. `condition`이라고 적힌 줄도 사용자에게 묻는 것이 없다. 자기가 든 하위 흐름을 할지 말지만 정한다.

실행 단계는 자리이고, 그 자리에서 실제로 일하는 코드를 **Authenticator**라고 부른다. 같은 코드를 여러 자리에 놓을 수 있어서, 뒤에서는 `OTP Form`이 한 흐름에 두 번 나온다.

### 세 사람을 따라가 보면

나무는 사람을 하나 정해 따라가 보면 쉽게 읽힌다. 민지가 오늘 처음 로그인한다고 하자. 브라우저에 쿠키가 없으니 `Cookie`는 볼 것이 없다. 실패한 것이 아니라 해당이 없는 것이라서 Keycloak은 다음 줄로 넘어간다. `Kerberos`는 꺼져 있고, 그 아래의 둘도 바깥 로그인 서버나 Organizations를 쓸 때만 나서므로 그냥 지나간다. `forms`에 이르러서야 `Username Password Form`이 화면을 띄우고, 흐름은 거기서 멈춰 민지를 기다린다. 비밀번호가 틀리면 같은 화면을 다시 띄우고 맞으면 다음 줄로 간다.

다음 줄은 `Browser - Conditional 2FA`다. 2FA(two-factor authentication)는 비밀번호에 더하는 두 번째 확인을 가리킨다. 안에 걸린 조건은 둘이다. `Condition - user configured`는 두 번째 확인 수단을 등록해 둔 사람인지 보고, `Condition - credential`은 비밀번호 대신 Passkey([16장](/study/keycloak/16-mfa-passkey))로 들어온 사람을 빼 준다. 민지는 비밀번호로 들어왔지만 등록한 것이 없어서 첫 조건에서 어긋난다. 이 하위 흐름을 통째로 건너뛰고 로그인이 끝난다.

잠시 뒤 민지가 같은 브라우저로 수확일지를 열면 이번에는 `Cookie`에서 바로 통과한다. 하나가 통과하는 순간 나머지는 보지 않으므로, `forms` 안에 무엇이 들어 있든 민지에게는 닿지 않는다. 이 사실은 5절에서 문제가 된다.

준호는 계정 콘솔에서 OTP를 스스로 등록해 두었다. 비밀번호까지는 민지와 같고, 그다음에는 두 조건이 모두 맞으므로 `OTP Form`이 번호를 묻는다.

그러면 소라는 어디에 해당할까? 소라는 OTP를 등록한 적이 없으니 민지와 똑같이 비밀번호만으로 들어온다. 기본 흐름은 "등록했는가"를 묻는데, 우리가 묻고 싶은 것은 "운영 담당인가"다. 흐름을 고쳐야 하는 까닭이 여기에 있다.

## 2. 실행 조건 네 가지

가장 먼저 떠오르는 방법은 비밀번호 바로 밑에 `OTP Form`을 하나 놓는 것이다. 기본 흐름에는 단계를 더할 수 없으므로 복사본을 만들어 `forms` 안에 넣고, 그 복사본을 시험할 앱에 묶었다(복사하고 묶는 법은 4절에 있다). 남은 일은 오른쪽 `Requirement` 칸의 값을 고르는 것인데, 이 값을 **실행 조건**(requirement)이라고 한다. `OTP Form`에서 고를 수 있는 값은 셋이다. 하나씩 바꿔 가며 OTP가 없는 소라와 민지로 로그인해 보았다.

| `OTP Form`의 실행 조건 | 소라에게 물은 것 | 민지에게 물은 것 |
|---|---|---|
| `Disabled`(넣은 직후) | 비밀번호 | 비밀번호 |
| `Alternative` | 비밀번호 | 비밀번호 |
| `Required` | 비밀번호, OTP 등록 | 비밀번호, OTP 등록 |

새로 넣은 단계는 `Disabled`로 들어가므로 값을 바꾸는 것을 잊으면 넣지 않은 것과 같다. `Required`는 모두에게 묻고, OTP가 없으면 그 자리에서 등록하게 한다. 이상한 것은 가운데 줄이다. 분명히 켜 두었는데 아무에게도 묻지 않았다. 관리 콘솔에도 로그인 화면에도 경고가 없었고, 단서는 서버 로그에만 있었다.

```text
WARN  [org.keycloak.authentication.DefaultAuthenticationFlow]
  REQUIRED and ALTERNATIVE elements at same level!
  Those alternative executions will be ignored: [auth-otp-form]
```

한 층에 `Required`와 `Alternative`가 섞여 있어서 `Alternative`를 무시했다는 말이다.

### 층마다 걸리는 규칙

실행 조건은 단계 하나의 성질처럼 보이지만, 실은 같은 층에 나란히 놓인 단계끼리 맺은 약속이다.

- `Required`: 이 층의 `Required`는 모두 통과해야 한다. 하나라도 통과하지 못하면 층이 실패한다.
- `Alternative`: 이 층의 `Alternative` 가운데 하나만 통과하면 된다. 통과한 것이 나오면 그 아래는 보지 않는다.
- `Conditional`: 하위 흐름에만 붙인다. 안에 든 조건이 모두 맞으면 `Required`처럼, 하나라도 어긋나면 `Disabled`처럼 움직인다.
- `Disabled`: 없는 것과 같다.

`condition`이라고 적힌 줄은 이 셈에 넣지 않는다. 자기가 든 하위 흐름을 할지 말지만 정하고 빠지기 때문이다. 하위 흐름이 `Conditional`이 아니면 조건은 보지도 않는다. 운영 담당인지 묻는 조건과, 들어온 사람을 막는 단계인 `Deny access`를 `Required`인 하위 흐름에 넣어 보니 운영 담당이 아닌 민지까지 막혔다.

층의 결과는 그 층을 담은 하위 흐름의 결과가 되어 한 층 위로 올라간다. 민지의 첫 로그인을 그려 보면 결과가 올라가는 길이 보인다.

![민지의 로그인에서 조건, 비밀번호, forms의 결과가 층마다 정해져 맨 위까지 올라가는 나무](/images/study-keycloak/14-tree-results-light.png)
![민지의 로그인에서 조건, 비밀번호, forms의 결과가 층마다 정해져 맨 위까지 올라가는 나무](/images/study-keycloak/14-tree-results-dark.png)

맨 아래부터 읽는다. 민지는 OTP를 등록하지 않았으므로 조건이 어긋나고, `Browser - Conditional 2FA`는 없는 셈이 된다. 이제 `forms` 안에는 비밀번호 하나만 남았고 그것이 통과했으니 `forms`도 통과한다. 맨 위층은 하나만 통과하면 되는 층이라, 앞의 셋에 해당이 없었어도 로그인은 성공한다.

### 한 층에 섞으면 Alternative는 버려진다

그렇다면 `Required`와 `Alternative`가 한 층에 있을 때는 어느 약속을 따를까? Keycloak은 `Required`만 남기고 `Alternative`는 [아예 실행하지 않는다](https://www.keycloak.org/docs/latest/server_admin/index.html#_execution-requirements). 모두 통과해야 하는 것이 이미 있으니, 하나만 통과하면 되는 것까지 볼 필요가 없다고 여기는 것이다. 나중에 보는 것도 아니고, 보고 나서 눈감아 주는 것도 아니다. 비밀번호 옆에 둔 `OTP Form`은 그렇게 사라졌다. 기본 흐름의 `Browser - Conditional 2FA` 안에도 `Required`와 `Alternative`가 나란히 있지만, 그쪽의 `Required` 둘은 세지 않는 조건이라 섞인 것이 아니다.

이 실수는 알아채기가 어렵다. 단계가 빠지면 로그인은 오히려 잘 되므로 불편해하는 사람이 없고, 관리자는 OTP를 묻고 있다고 믿는다.

반대쪽으로 틀리면 모두가 막힌다. 이번에는 소라에게만 걸리도록 `Operator OTP`라는 하위 흐름을 만들어 `Conditional`로 두었다. 안에는 "`operator` 역할이 있는가"라는 조건과 `OTP Form`을 넣고, 이것을 맨 위층에서 `forms`의 바로 다음 줄에 나란히 놓았다. 로그인 화면을 지난 다음에 한 번 더 묻는다고 생각하면 자연스러워 보이는 자리다. 그러자 소라도 민지도 로그인 화면조차 보지 못했다. 주소를 열자마자 400과 함께 "잘못된 사용자 이름 또는 비밀번호입니다."가 나왔다. 아직 아무것도 넣지 않았는데도 그렇다. 로그에는 같은 경고가 있었다.

```text
REQUIRED and ALTERNATIVE elements at same level!
Those alternative executions will be ignored:
  [auth-cookie, identity-provider-redirector, null, null]
```

섞였는지 따질 때는 `Conditional`도 `Required`로 친다. 그래서 맨 위층에 `Conditional`을 하나 놓는 순간 `Cookie`부터 `forms`까지 네 개의 `Alternative`가 모두 버려졌다(하위 흐름은 `null`로 찍힌다). 혼자 남은 `Operator OTP`도 아직 누가 로그인하려는지 모르니 조건이 어긋나 없는 셈이 됐다. 통과한 것이 하나도 없으면 Keycloak은 이 문구를 보여 준다.

![forms 안에 섞으면 OTP Form이 빠진 채 통과하고, 맨 위층에 섞으면 Cookie와 forms가 빠져 모두 막히는 두 경우](/images/study-keycloak/14-mixed-level-light.png)
![forms 안에 섞으면 OTP Form이 빠진 채 통과하고, 맨 위층에 섞으면 Cookie와 forms가 빠져 모두 막히는 두 경우](/images/study-keycloak/14-mixed-level-dark.png)

왼쪽은 구멍이 뚫리고 오른쪽은 모두가 막히지만 까닭은 같다. 그러니 단계를 놓기 전에 그 층에 이미 무엇이 있는지부터 본다. `Alternative`가 모인 층에는 `Alternative`만, `Required`와 `Conditional`이 있는 층에는 그 둘만 놓는다. `Operator OTP`가 갈 곳은 맨 위층이 아니라 `forms` 안이다.

흐름을 고친 뒤에는 한 번 로그인해 보고 로그에서 이 경고를 찾는다. 아무것도 나오지 않아야 한다.

```bash
docker compose logs keycloak | grep 'at same level'
```

## 3. 미리 있는 흐름

`forms`를 고칠 것이니 손댈 흐름은 `browser`다. 그런데 소라가 들어올 수 있는 문이 `browser` 하나뿐일까? `Flows` 탭에는 흐름이 일곱 개 있고, Keycloak은 상황에 따라 다른 것을 돌린다.

| 흐름 | 도는 때 |
|---|---|
| `browser` | 브라우저로 로그인할 때 |
| `direct grant` | 앱이 비밀번호를 대신 받아 토큰을 청할 때 |
| `registration` | 스스로 가입할 때 |
| `reset credentials` | 비밀번호 찾기를 눌렀을 때 |
| `first broker login` | 바깥 계정으로 처음 들어왔을 때 |
| `clients` | 앱이 자기를 증명할 때 |
| `docker auth` | 도커 저장소의 로그인을 맡을 때 |

`clients`는 사람이 아니라 앱을 확인하고, `docker auth`를 쓰는 기능은 처음부터 꺼져 있다. 나머지 다섯은 사람이 지나가는 문이다. 이제 막 가입하는 사람이 운영 담당일 리는 없으므로 `registration`은 빼고, 남은 문을 하나씩 열어 보았다. `browser`에는 4절에서 완성할 흐름을 미리 묶어 두었다.

### 비밀번호 찾기

소라의 이름으로 비밀번호 찾기를 눌렀다. 메일에 온 링크를 열어 새 비밀번호를 정하자, 번호를 묻지 않고 곧장 앱으로 들어갔다. `browser`가 아니라 `reset credentials`를 지나왔기 때문이다.

소라가 OTP를 등록해 둔 뒤에는 결과가 더 나빴다. 메일의 링크는 지금 쓰는 번호를 묻는 대신 새 OTP를 등록하라는 화면을 열었다. 휴대폰을 잃어버린 사람을 도우려고 넣어 둔 단계지만, 소라의 메일함을 손에 넣은 사람이라면 비밀번호와 OTP를 한꺼번에 자기 것으로 바꿀 수 있다.

그래서 `reset credentials`도 `farm-reset`이라는 이름으로 복사해 두 곳을 고친다.

- `Reset - Conditional OTP`를 `Disabled`로 바꾼다. 비밀번호를 찾으면서 OTP까지 새로 등록하지 못하게 된다.
- `Send Reset Email`의 톱니를 눌러 `Force login after reset`을 `true`로 바꾼다. 새 비밀번호를 정한 사람도 처음부터 다시 로그인해야 한다.

이것을 묶고 다시 해 보니 메일의 링크로는 비밀번호만 바꿀 수 있었고, 로그인할 때 원래의 번호를 물었다. 그 대신 휴대폰을 정말 잃어버린 사람은 이제 혼자서 풀 수 없다. 본인인지 확인하고 도와주는 순서는 [16장](/study/keycloak/16-mfa-passkey)에서 정한다.

### 비밀번호로 바로 받는 토큰

`direct grant`는 앱이 사용자의 비밀번호를 대신 받아 토큰으로 바꾸는 [옛 방식](/study/oauth/10-oauth21)에서 돈다. 우리가 만든 앱에서는 [5장](/study/keycloak/05-clients)에서 정한 대로 모두 꺼 두었으니 닫힌 문 같다. 그런데 Realm마다 미리 들어 있는 `admin-cli`에는 켜져 있다. OTP를 아직 등록하지 않은 소라의 비밀번호를 여기에 내밀자 토큰이 그대로 나왔다.

소라가 등록을 마치면 이 흐름도 번호를 요구하므로 잠깐 열린 틈이기는 하다. 그래도 `saessak`의 `admin-cli`에서 `Direct access grants`를 끄면 아예 닫힌다. 관리 명령인 `kcadm.sh`는 `master`의 계정으로 쓰면 되니 잃는 것도 없다.

### 바깥 계정

카카오나 고객사의 계정처럼 로그인을 바깥에서 마치고 들어오는 문도 있다. 바깥 로그인 서버를 하나 두고 소라의 계정에 이어 그쪽으로 들어가 보니 번호를 묻지 않았다. 바깥에서 로그인이 끝나면 이 흐름의 나머지 단계를 밟지 않으므로 `forms` 안에 무엇을 넣어 두었든 닿지 않는다. 이 문에서도 묻게 하려면 로그인을 마친 다음에 돌릴 흐름을 `Post login flow`라는 자리에 따로 건다. 하는 법은 [18장](/study/keycloak/18-identity-brokering)의 3절에 있으니, 거기까지 마치기 전에는 운영 담당의 계정에 바깥 로그인을 잇지 않는다.

## 4. 복사해서 고치기

이제 `browser`를 복사해 `Operator OTP`를 제자리에 넣는다. 기본 흐름을 바로 고치지 않는 까닭은 둘이다. 단계를 더하거나 지우려고 하면 서버가 400으로 거절한다(`It is illegal to add execution to a built in flow`). 실행 조건은 바꿀 수 있지만, 그러다 망가지면 돌아갈 원본이 없어진다.

1. `Flows` 탭에서 `browser` 줄 끝의 점 세 개를 누르고 `Duplicate`를 고른다. 이름은 `farm-browser`로 짓는다. 안에 든 하위 흐름의 이름 앞에도 `farm-browser`가 붙는다.
2. `farm-browser forms` 줄의 더하기를 눌러 `Add sub-flow`를 고르고 `Operator OTP`를 만든다.
3. `Operator OTP` 줄의 더하기에서 `Add condition`을 골라 `Condition - user role`을 넣는다. 톱니를 눌러 `User role`에 `operator`를 고르고, `Alias`에는 알아보기 쉬운 이름을 적는다.
4. 같은 더하기에서 `Add execution`을 골라 `OTP Form`을 넣는다.
5. 새로 넣은 줄은 모두 `Disabled`다. `Operator OTP`는 `Conditional`로, 안의 둘은 `Required`로 바꾼다.
6. 흐름은 어딘가에 묶어야 돈다. 시험할 앱에만 먼저 묶는다. `Clients`에서 `farm-web`을 열고 `Advanced` 탭 맨 아래의 `Browser Flow`에서 `farm-browser`를 골라 저장한다.

뜻대로 됐는지 시크릿 창을 새로 열어 가며 OTP가 없는 두 사람으로 로그인해 보았다. 민지는 비밀번호만으로 들어갔고, 소라는 비밀번호 다음에 OTP를 등록하라는 화면을 만났다. 역할을 그룹에 붙여 둔 사람에게도 똑같이 걸렸다.

### 번호를 두 번 묻는다

다 된 줄 알았는데, 등록을 마친 소라가 다시 로그인하자 번호를 두 번 물었다. 첫 번째는 복사할 때 딸려 온 `Conditional 2FA`가 물은 것이다. 소라도 이제 OTP를 등록해 둔 사람이 되었기 때문이다. 두 번째는 우리가 넣은 `Operator OTP`가 물었다. 게다가 한 번 쓴 번호는 다시 받아 주지 않아서, 소라는 다음 번호가 나올 때까지 길면 30초를 기다려야 했다.

두 번째 물음은 첫 번째를 거치지 않은 사람에게만 필요하다. 앞의 하위 흐름이 돌았는지를 묻는 조건이 있으니 그것을 하나 더 건다.

1. `Operator OTP` 줄의 더하기에서 `Add condition`을 골라 `Condition - sub-flow executed`를 넣는다.
2. 톱니를 눌러 `Flow name`에 `farm-browser Browser - Conditional 2FA`를 적는다. 흐름 목록에 보이는 이름 그대로다. `Check result`는 `not-executed`로 고른다.
3. 이 줄도 `Required`로 바꾼다. 조건이 둘이면 둘 다 맞아야 하위 흐름이 돈다.

![farm-browser forms 안에 비밀번호, 2FA, 조건 둘과 OTP Form을 담은 Operator OTP가 차례로 놓인 화면](/images/study-keycloak/14-farm-browser-light.png)
![farm-browser forms 안에 비밀번호, 2FA, 조건 둘과 OTP Form을 담은 Operator OTP가 차례로 놓인 화면](/images/study-keycloak/14-farm-browser-dark.png)

이제 `Operator OTP`는 "운영 담당인데 두 번째 확인을 아직 하지 않은 사람"에게만 걸린다. 네 가지 처지로 다시 로그인해 보니 저마다 필요한 만큼만 물었다.

| 로그인한 사람 | `Conditional 2FA` | `Operator OTP` | 물은 것 |
|---|---|---|---|
| 민지, OTP 없음 | 건너뜀 | 건너뜀 | 비밀번호 |
| 준호, OTP 있음 | 번호를 물음 | 건너뜀 | 비밀번호, 번호 |
| 소라, OTP 없음 | 건너뜀 | 등록하게 함 | 비밀번호, 등록 |
| 소라, OTP 있음 | 번호를 물음 | 건너뜀 | 비밀번호, 번호 |

이 표는 비밀번호로 들어온 사람만 다룬다. 바깥 계정으로 들어온 운영 담당은 이 흐름의 나머지 단계를 거치지 않으므로, 3절에서 말한 `Post login flow`([18장](/study/keycloak/18-identity-brokering) 3절)까지 걸어야 번호를 묻는다. Passkey를 켠 뒤에도 손볼 것이 하나 있다. Passkey로 들어온 운영 담당에게 번호를 또 묻지 않게 하는 조건은 [16장](/study/keycloak/16-mfa-passkey) 5절에서 더한다.

`Flow name`은 하위 흐름의 이름을 글자로 적어 둔 값이라 저절로 따라 바뀌지 않는다. 나중에 `farm-browser`를 다시 복사하면 이 칸은 옛 이름을 가리킨 채 남는다. 그러면 조건이 언제나 맞아 번호를 또 두 번 묻게 되므로, 복사한 다음에는 이 칸부터 고친다.

::: details 같은 흐름을 Admin API로 만들기
`realm.py`와 같은 폴더에 `farm_flow.py`로 저장하고 `python3 farm_flow.py`로 돌린다. `realm.py`에 있는 함수를 빌려 쓴다. 묶는 일은 들어 있지 않으므로 앞의 6번은 따로 한다.

```python
from urllib.parse import quote
from realm import admin_token, call

TOKEN, AUTH = admin_token(), "/admin/realms/saessak/authentication"
FLOW, SUB = "farm-browser", "Operator OTP"


def post(path, body):
    call("POST", f"{AUTH}/{path}", body, TOKEN)


post("flows/browser/copy", {"newName": FLOW})
post(f"flows/{quote(FLOW + ' forms')}/executions/flow", {"alias": SUB, "type": "basic-flow"})
for step in ("conditional-user-role", "conditional-sub-flow-executed", "auth-otp-form"):
    post(f"flows/{quote(SUB)}/executions/execution", {"provider": step})

CONFIG = {
    "conditional-user-role": {"alias": "is operator", "config": {"condUserRole": "operator"}},
    "conditional-sub-flow-executed": {"alias": "no 2FA yet", "config": {
        "flow_to_check": f"{FLOW} Browser - Conditional 2FA", "check_result": "not-executed"}},
}
rows = call("GET", f"{AUTH}/flows/{FLOW}/executions", token=TOKEN)
first = [row["displayName"] for row in rows].index(SUB)
for row in rows[first:]:                       # 새로 넣은 네 줄
    row["requirement"] = "CONDITIONAL" if row["displayName"] == SUB else "REQUIRED"
    call("PUT", f"{AUTH}/flows/{FLOW}/executions", row, TOKEN)
    if row.get("providerId") in CONFIG:
        post(f"executions/{row['id']}/config", CONFIG[row["providerId"]])
```

실행 조건을 바꿀 때는 읽은 줄을 통째로 돌려보낸다. `id`와 `requirement`만 보내면 순서를 나타내는 `priority`가 0이 되어 그 줄이 층의 맨 앞으로 옮겨진다. 실습에서는 `Conditional 2FA`가 비밀번호보다 앞에 놓여, 누구인지 알기도 전에 조건을 따지게 됐다.
:::

사무실에서는 묻지 않고 밖에서 들어올 때만 번호를 묻고 싶을 수도 있다. 접속한 곳을 보는 조건은 목록에 없지만, 두 하위 흐름의 `OTP Form`을 `Conditional OTP Form`으로 바꿔 놓으면 된다. 톱니의 `Skip OTP for Header`에, 프록시가 적어 주는 사무실 주소를 `X-Forwarded-For: 203\.0\.113\..*`처럼 적는다. 헤더는 누구나 꾸며 보낼 수 있어서, 프록시의 헤더를 믿도록 설정한 서버([23장](/study/keycloak/23-production-config) 4절)에서만 [통한다](https://www.keycloak.org/docs/latest/upgrading/index.html#conditional-otp-authenticator-now-requires-a-trusted-proxy-for-header-based-rules). 그런 설정이 없는 실습 서버에서는 헤더를 붙여 보내도 번호를 물었다.

목록으로 되지 않는 확인은 단계를 코드로 만들어 더한다. 작업자의 사번을 묻는 단계를 [21장](/study/keycloak/21-custom-authenticator)에서 만든다.

## 5. 묶기와 되돌리기

흐름을 Realm에 묶으면 그 순간부터 모든 사람의 로그인이 새 흐름을 탄다. 2절처럼 층을 잘못 놓았다면 모두가 막힌다는 뜻이기도 하다. 그래서 4절에서는 앱 하나에만 먼저 묶었다.

### 앱 하나에서 시험하기

앱의 `Advanced` 탭 맨 아래에 있는 `Authentication flow overrides`에서 흐름을 고르면, 그 앱으로 들어오는 로그인만 새 흐름을 탄다. 이미 사람들이 쓰고 있는 Realm이라면 새싹농장 웹 대신 시험용 클라이언트를 하나 만들어 거기에 묶는다.

![클라이언트의 Authentication flow overrides에서 Browser Flow를 farm-browser로 고른 화면](/images/study-keycloak/14-client-override-light.png)
![클라이언트의 Authentication flow overrides에서 Browser Flow를 farm-browser로 고른 화면](/images/study-keycloak/14-client-override-dark.png)

시험할 때는 로그인마다 새 시크릿 창을 연다. 쿠키가 남아 있으면 `Cookie`에서 끝나 버려 고친 자리까지 내려가지 않는다. 4절의 네 가지 처지를 모두 밟아 보고 로그에 경고가 없는 것까지 확인했으면 Realm에 묶을 차례다.

### Realm에 묶고, 들어와 있는 사람 내보내기

`Authentication`에서 `farm-browser`를 열고 오른쪽 위 `Action`에서 `Bind flow`를 누른 다음 `Browser flow`를 골라 저장한다. `farm-reset`도 같은 방법으로 `Reset credentials flow`에 묶는다.

시험하려고 `farm-web`에 묶어 둔 것은 이제 푼다. 앱에 묶은 흐름이 Realm의 것보다 앞서므로, 남겨 두면 나중에 Realm의 흐름을 바꿔도 새싹농장 웹만 옛 흐름을 탄다. `Browser Flow`를 `Choose...`로 되돌리고 저장하면 된다. Admin API로는 `authenticationFlowBindingOverrides`에 `{"browser": ""}`를 보낸다. 빈 객체를 보내면 204가 와도 묶인 채로 남는다.

이것으로 끝은 아니다. 소라가 로그인해 있는 동안 새 흐름을 묶었더니, 소라는 같은 브라우저로 계속 번호 없이 들어왔다. 1절에서 본 대로 쿠키가 있으면 `forms`까지 내려가지 않기 때문이다. 이 세션은 길면 10시간을 간다. `Users`에서 소라를 열고 `Sessions` 탭의 `Logout all sessions`를 누르자 그제야 번호를 물었다.

### 앱 하나에만 묶어 둘 때

시험이 끝난 뒤에도 특정한 앱에만 다른 흐름을 남겨 두고 싶을 때가 있다. 이때도 쿠키가 끼어든다. 실습에서 새싹농장 웹에만 OTP 흐름을 묶고, 소라가 수확일지에 비밀번호로 먼저 로그인한 다음 새싹농장 웹을 열어 보았다. 번호를 묻지 않았다. 한 Realm의 앱들은 쿠키 하나를 나눠 쓰므로, 느슨한 앱에서 받은 쿠키가 엄한 앱에서도 통한다.

들여보낼 사람을 가리는 일이라면 검사를 로그인 다음에 놓으면 된다. 운영 담당만 쓰는 앱에 묶을 흐름을 새로 만들면 이런 모양이다.

```text
gate login                  Required
  Cookie                    Alternative
  Username Password Form    Alternative
gate check                  Conditional
  Condition - user role     Required       operator가 아니면 (Negate output)
  Deny access               Required
```

`Cookie`와 로그인 화면을 `Required`인 하위 흐름 하나로 묶고 검사를 그 옆에 두었다. 쿠키로 들어왔든 비밀번호로 들어왔든 맨 위층에서 다음 줄로 내려가므로 검사를 피할 수 없다. 이 흐름을 묶은 앱을 민지가 열자, 새싹농장 웹에 이미 로그인한 브라우저였는데도 `Deny access`에 적어 둔 문구가 나왔다.

다만 이 모양을 그대로 쓰면 뒷문이 하나 생긴다. 로그인할 때 비밀번호만 묻기 때문이다. 소라가 이 앱에 비밀번호만으로 들어간 다음 같은 브라우저로 새싹농장 웹을 열자, `farm-browser`를 Realm에 묶어 두었는데도 번호를 묻지 않았다. `Username Password Form`의 자리에 4절에서 만든 `forms`와 같은 하위 흐름을 넣으니 이 앱에서도 번호를 물었다. 같은 단계를 두 흐름에 두는 것이 번거로우면 하나로 합치는데, 그 모양은 [31장](/study/keycloak/31-capstone) 3절에 있다.

"이 앱에서만 OTP를 한 번 더"는 검사를 뒤에 놓는 방법으로 풀기 어렵다. 앱을 열 때마다 번호를 묻게 되기 때문이다. 이 요구는 중요한 화면에 들어갈 때만 한 번 더 확인하는 단계 올리기([16장](/study/keycloak/16-mfa-passkey))가 맡는다.

흐름을 달리할 앱이 많다면 하나씩 묶는 대신 5장의 클라이언트 정책에 `auth-flow-enforcer`를 넣어, 조건에 맞는 앱이 모두 같은 흐름을 타게 할 수도 있다. 이때 `Auth Flow Loa`는 비워 둔다. 처음 값인 1을 그대로 두면 이미 로그인한 사람에게도 1단계를 지났다는 [기록을 요구하는데](https://www.keycloak.org/docs/latest/upgrading/index.html#policy-selected-authentication-flows-enforce-assurance-for-sso), `farm-browser`에는 그 기록을 남기는 줄이 없다. 실습에서는 앱을 열 때마다 비밀번호부터 다시 물었다. 기록을 남기는 흐름은 16장에서 만든다.

### 스스로 잠겼을 때 돌아오는 법

흐름을 잘못 묶어 아무도 들어오지 못하게 됐다고 하자. 돌아오는 길은 어느 Realm의 흐름을 망가뜨렸는지에 달렸다.

`saessak`의 흐름이라면 `master`의 관리자로 콘솔에 들어가 되돌리면 된다. 콘솔에 들어가는 로그인은 `master`의 흐름을 타므로 `saessak`이 어떻게 망가졌든 영향을 받지 않는다. `browser`를 열어 다시 `Bind flow`를 누르면 모두가 바로 들어올 수 있다. [4장](/study/keycloak/04-realm-organizations)에서 만든 `saessak`만의 관리자 계정으로는 콘솔에 들어올 수 없다. 그 계정의 로그인도 지금 막힌 흐름을 타기 때문이다.

`master`의 흐름을 망가뜨렸다면 콘솔은 열리지 않는다. 그래도 `kcadm.sh`는 된다. 이 명령은 로그인 화면을 거치지 않고 비밀번호로 토큰을 받으므로 `browser`가 아니라 `direct grant` 흐름을 탄다.

```bash
kc() { docker compose exec -T keycloak /opt/keycloak/bin/kcadm.sh "$@"; }
kc config credentials --server http://localhost:8080 --realm master \
  --user admin --password admin
kc update realms/master -s browserFlow=browser
```

실습에서는 `master` 대신 `saessak`으로 같은 일을 해 보았다. 2절의 잘못된 흐름을 묶자 이 Realm의 관리 콘솔까지 400으로 막혔고, `saessak`의 관리자로 위의 명령을 치자 곧바로 풀렸다. 다만 3절에서 권한 대로 `saessak`의 `admin-cli`에서 `Direct access grants`를 껐다면 이 명령은 `Client not allowed for direct access grants`로 끝난다. 그때는 `master`의 관리자로 푼다.

`kcadm.sh`에는 함정이 하나 있다. 관리자가 OTP를 등록해 두었으면 이 명령도 막힌다. 번호를 넣을 자리가 없어서 `Invalid user credentials`로 끝난다. 관리자야말로 OTP를 쓰는 것이 맞으니, 이럴 때 쓸 서비스 계정을 `master`에 미리 하나 만들어 둔다. [6장](/study/keycloak/06-service-account)에서 본 대로 역할과 함께 `kc-admin-api` 스코프까지 붙여야 401을 받지 않는다. 들어갈 때는 `--user` 대신 클라이언트의 이름과 시크릿을 적는다.

```bash
kc config credentials --server http://localhost:8080 --realm master \
  --client rescue --secret {rescue의 시크릿}
```

서비스 계정마저 없으면 서버를 모두 멈추고 `kc.sh bootstrap-admin service`로 [임시 계정을 만드는](https://www.keycloak.org/server/bootstrap-admin-recovery) 수밖에 없다.

가장 싼 보험은 묶기 전에 든다. 콘솔을 열어 둔 창을 하나 남겨 두고 다른 브라우저로 시험하는 것이다. 이미 로그인한 창은 토큰을 갱신하며 계속 일하므로 새 흐름이 망가져도 막히지 않는다.

## 6. 준비하지 않은 단계를 만나면

4절에서 OTP가 없는 소라는 막히지 않고 등록 화면을 만났다. 언제나 그런 것은 아니다. 똑같은 `OTP Form`이라도 어떤 실행 조건으로 놓였느냐에 따라 셋으로 갈린다. 기본 흐름을 복사해 `Browser - Conditional 2FA`와 그 안에 든 `OTP Form`의 값만 바꿔 가며, OTP가 없는 민지로 로그인해 보았다.

| 하위 흐름 | `OTP Form` | OTP가 없는 민지 |
|---|---|---|
| `Conditional` | 어느 것이든 | 번호 없이 들어간다 |
| `Required` | `Alternative` | 400으로 막힌다 |
| `Required` | `Required` | 등록하고 들어간다 |

첫 줄은 `Condition - user configured`가 한 일이다. 등록한 것이 없으니 조건이 어긋나고 하위 흐름이 통째로 사라진다. 원하는 사람만 쓰게 하는 구성이다. 나머지 두 줄에서는 하위 흐름이 `Conditional`이 아니므로 이 조건을 보지 않는다.

둘째 줄은 2절의 규칙에서 나온다. `Alternative`가 모인 층에서는 준비되지 않은 단계를 해당 없음으로 넘기고 다음 후보를 찾는데, 뒤에 남은 후보가 없다. 통과한 것이 하나도 없으므로 하위 흐름이 실패하고, 맞는 비밀번호를 넣은 민지는 "잘못된 사용자 이름 또는 비밀번호입니다."라는 말을 듣는다. 하위 흐름만 `Required`로 바꾸고 안쪽을 그대로 두면 이렇게 된다. 4절에서 새 하위 흐름을 만들지 않고 `Conditional 2FA`의 조건만 역할로 바꿔 끼웠어도 소라는 똑같이 막혔을 것이다. 거기 든 `OTP Form`이 `Alternative`이기 때문이다.

셋째 줄에서만 등록 화면이 뜬다. 꼭 통과해야 하는데 준비가 안 됐으니 그 자리에서 준비시키는 것이고, 등록을 마치면 통과한 것으로 친다. 4절의 `Operator OTP`도 소라에게는 조건이 모두 맞아 `Required`처럼 움직였으므로 이 줄에 든다. 보안 키를 쓰는 `WebAuthn Authenticator`와 `Recovery Authentication Code Form`도 같은 방식으로 움직였다. 비밀번호를 대신하는 `WebAuthn Passwordless Authenticator`는 달랐다. `Required`로 두어도 등록 화면 없이 "자격 증명 설정이 필요합니다."라며 막았다.

### 등록 화면은 누구에게 열리나

등록 화면은 비밀번호를 아는 사람이면 누구에게나 열린다. 소라가 아직 등록하지 않은 사이에 소라의 비밀번호를 훔친 사람이 먼저 로그인하면, 그 사람의 휴대폰이 소라의 OTP가 된다. [공식 문서](https://www.keycloak.org/docs/latest/server_admin/index.html#creating-flows)도 이 화면에서 등록한 사람은 그 수단으로 본인임을 보인 것이 아니라고 경고한다. 그러니 흐름을 묶기 전에 운영 담당이 먼저 등록하게 하고, `Users`의 `Credentials` 탭에서 등록됐는지 확인한다.

더 엄하게 하려면 등록시키지 않고 막는다. `Operator OTP` 안의 `OTP Form`을 `Deny access`로 바꾸면, 두 번째 확인을 준비하지 않은 운영 담당은 거기 적어 둔 문구를 보고 돌아간다. 새로 온 운영 담당에게는 [7장](/study/keycloak/07-users-credentials)에서 본 메일로 OTP 등록(`CONFIGURE_TOTP`)부터 시킨다. 어느 쪽을 고를지, 농장주와 작업자까지 어떤 순서로 넓혀 갈지는 16장에서 정한다.

::: tip 핵심 정리
- 인증 흐름은 나무다. 층마다 통과했는지가 정해지고, 그 결과가 한 층 위로 올라간다.
- `Required`끼리는 모두, `Alternative`끼리는 하나만 통과하면 된다. 한 층에 섞이면 `Alternative`는 실행되지 않는다. `Conditional`은 `Required`로 치고, 조건 줄은 세지 않는다.
- 기본 흐름은 고치지 않고 복사해서 고친다. 새로 넣은 단계는 `Disabled`이므로 실행 조건을 꼭 바꾼다.
- `browser`만 고치면 뒷문이 남는다. 비밀번호 찾기, 비밀번호로 받는 토큰, 바깥 계정은 `forms`를 지나지 않는다.
- 앱 하나에서 시험한 다음 Realm에 묶고 앱에 묶은 것은 푼다. 이미 로그인한 사람의 세션도 끊는다. 잘못되면 `master`의 관리자나 `kcadm.sh`로 되돌린다.
- OTP가 없는 사람은 꼭 지나야 하는 하위 흐름에서 `OTP Form`이 `Required`일 때만 등록 화면을 만난다. `Alternative`면 막히고, 등록했는지 묻는 조건이 걸려 있으면 건너뛴다.
:::

::: details 확인 문제
1. 동료가 그만둔 사람을 막으려고 `forms` 안에 하위 흐름을 만들어 `Deny access`를 넣고 `Alternative`로 두었다. 그만둔 사람은 여전히 들어온다. 까닭은 무엇이고, 흔적은 어디에 남아 있을까?
2. 정산 앱에만 `farm-browser`를 묶었다. 아침에 새싹농장 웹에 로그인한 소라가 정산 앱을 열자 번호를 묻지 않는다. 어디가 새고 있으며, 무엇을 고치겠는가?
3. `master`에 새 흐름을 묶자마자 관리 콘솔의 로그인 화면이 400으로 바뀌었다. 열어 둔 콘솔 창은 없고, 관리자는 OTP를 쓴다. 무엇부터 해 보겠는가?

**답 가이드**
1. `forms` 안에는 `Required`인 비밀번호 단계가 있어서 `Alternative`는 실행되지 않는다. 서버 로그에 `REQUIRED and ALTERNATIVE elements at same level!`이 남아 있다. 하위 흐름을 `Conditional`로 바꾸고, 막을 사람을 가려내는 조건을 `Required`로 함께 넣는다. 그만둔 사람이라면 흐름을 고치기보다 사용자를 끄는 편이 간단하다.
2. 두 앱이 쿠키 하나를 나눠 쓰므로 `Cookie`에서 이미 통과했다. 운영 담당이라면 언제나 물어야 한다는 요구이므로 앱이 아니라 Realm에 묶는다. "정산 앱에 들어갈 때만 한 번 더"가 요구라면 16장의 단계 올리기를 쓴다.
3. 미리 만들어 둔 서비스 계정이 있으면 `kcadm.sh`로 들어가 `browserFlow`를 `browser`로 되돌린다. 관리자의 비밀번호로는 번호를 넣을 자리가 없어 들어가지 못한다. 서비스 계정도 없으면 서버를 모두 멈추고 `kc.sh bootstrap-admin service`로 임시 계정을 만든다. 다음부터는 앱 하나에서 먼저 시험하고, 콘솔 창을 열어 둔 채 묶는다.
:::

## 다음 챕터

[15장](/study/keycloak/15-password-policy)에서는 이 흐름의 첫 관문인 비밀번호로 돌아간다. 어떤 비밀번호를 받아 주고, 틀린 비밀번호를 몇 번까지 봐줄지 정한다.
