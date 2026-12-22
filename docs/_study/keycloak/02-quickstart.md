---
title: "띄우고 첫 로그인까지"
description: "명령 하나로 Keycloak을 띄우고 관리 콘솔에서 Realm, 앱, 사용자를 손으로 만든 뒤, 민지로 로그인해 받은 토큰을 펼쳐 본다. 나머지 장에서 쓸 실습 환경도 여기서 갖춘다."
date: 2026-12-22
tags: [Keycloak, Docker, 실습, 토큰]
prev: /study/keycloak/01-overview
next: /study/keycloak/03-core-concepts
---

# 띄우고 첫 로그인까지

::: info 학습 목표
- Keycloak을 명령 하나로 띄우고, 뜨지 않을 때 까닭을 구분할 수 있다.
- 관리 콘솔에서 Realm, 클라이언트, 사용자를 만들고 엉뚱한 Realm에 만든 실수를 진단할 수 있다.
- 앱 없이 브라우저와 `curl`로 받은 토큰에서 발급자, 대상, 만료를 찾아 설명할 수 있다.
- 띄운 방법에 따라 자료가 어디에 있고 언제 사라지는지 설명할 수 있다.
:::

::: tip 시작하기 전에
로그인할 때 브라우저와 앱 사이에 오가는 요청은 [OAuth 스터디 6장](/study/oauth/06-authorization-code-flow)에 있다.
:::

이 장이 끝나면 내 컴퓨터에서 도는 Keycloak에 민지로 로그인하고, 그 결과로 나온 토큰을 손에 쥐게 된다. 처음에는 모두 손으로 해 본다. 새싹농장 웹은 아직 없으니 앱이 할 일까지 우리가 대신한다. 한 번 해 보고 나면 같은 것을 명령 하나로 만들어, 나머지 장에서는 그것을 쓴다.

준비물은 Docker와 Python 3.9 이상이다. 명령은 맥과 리눅스의 셸에 맞춰 적었고, 윈도우라면 WSL에서 친다. 토큰을 받는 4절까지 30분쯤 잡으면 된다.

## 1. 컨테이너로 띄우기

터미널을 열고 다음 명령을 친다.

```bash
docker run --name keycloak -p 127.0.0.1:8180:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak:26.8.4 start-dev
```

처음에는 265MB쯤 되는 이미지를 내려받느라 시간이 걸린다. 다 받으면 Keycloak이 DB에 테이블을 만들며 뜨기 시작하는데, 처음 한 번은 길면 1분쯤 걸린다. 로그에 `Listening on: http://0.0.0.0:8080`이 나오면 준비가 끝난 것이다. 이 터미널은 로그를 보는 창으로 두고, 뒤에 나오는 명령은 새 터미널에서 친다.

명령의 끝에 있는 `start-dev`는 개발 모드로 띄우라는 뜻이다. 인증서가 없어도 HTTP로 열어 주고, 서버의 주소를 정해 주지 않아도 되고, DB를 따로 준비하지 않으면 컨테이너 안의 파일에 저장한다. 연습을 바로 시작할 수 있게 까다로운 것을 모두 풀어 둔 모드라서 이대로 서비스에 쓰면 안 된다. 무엇이 풀려 있는지는 6절에서 다시 본다.

`-p`는 내 컴퓨터의 8180번을 컨테이너의 8080번에 잇는다. 앞에 `127.0.0.1`을 붙였으므로 내 컴퓨터에서만 접속할 수 있다. 8080번은 우리가 만들 앱이 쓸 때가 많아 비켜 두었다. 이 스터디에서 Keycloak의 주소는 늘 `http://localhost:8180`이다.

`KC_BOOTSTRAP_ADMIN_`으로 시작하는 두 값은 첫 관리자의 아이디와 비밀번호다. DB가 비어 있을 때, 곧 처음 뜰 때 한 번만 쓰인다. 나중에 이 값을 바꿔 다시 띄워도 관리자의 비밀번호는 그대로다. 검색해서 나온 글에 `KEYCLOAK_ADMIN`이라고 적혀 있다면 26.0에서 폐기가 예고된 옛 이름이다. 이 블로그의 [예전 글](/posts/tech/2025-10-01-keycloak)에도 그 이름이 남아 있다.

멈추고 싶으면 로그가 나오는 터미널에서 `Ctrl+C`를 누른다. 다시 켤 때는 다음 명령을 쓴다. 지금까지 만든 것이 그대로 남아 있다.

```bash
docker start -a keycloak
```

### 뜨지 않을 때

처음에 걸릴 만한 자리는 셋이고, 오류의 끝부분을 보면 가려낼 수 있다.

- `address already in use`나 `port is already allocated`: 8180번을 다른 프로그램이 쓰고 있다. 그 프로그램을 끈 다음, 만들다 만 컨테이너를 `docker rm -f keycloak`으로 지우고 다시 띄운다.
- `The container name "/keycloak" is already in use`: 앞서 만든 컨테이너가 남아 있다. 이어서 쓰려면 위의 `docker start`로 켠다. 처음부터 다시 하려면 `docker rm -f keycloak`으로 지우고 띄운다.
- 오류 없이 로그가 끊기고 컨테이너가 꺼진다: 메모리를 의심한다. Docker에 준 메모리가 2GB라면 3GB 이상으로 늘린다.

## 2. 관리 콘솔 둘러보기

브라우저에서 `http://localhost:8180`을 열면 로그인 화면이 나온다. 방금 정한 대로 아이디와 비밀번호에 모두 `admin`을 넣는다.

![왼쪽 위에 지금 고른 Realm의 이름이, 그 아래에 두 묶음으로 나뉜 메뉴가 있는 관리 콘솔의 첫 화면](/images/study-keycloak/02-console-menu-light.png)
![왼쪽 위에 지금 고른 Realm의 이름이, 그 아래에 두 묶음으로 나뉜 메뉴가 있는 관리 콘솔의 첫 화면](/images/study-keycloak/02-console-menu-dark.png)

이 화면이 관리 콘솔(Admin Console)이다. 맨 위의 노란 띠는 고장이 아니라 당부다. 환경 변수로 만든 관리자는 임시 계정이니, 진짜 관리자를 만든 다음 이 계정을 지우라는 말이다. 연습하는 동안에는 그대로 써도 되고, 바꾸는 순서는 [4장](/study/keycloak/04-realm-organizations)에 있다.

왼쪽 메뉴는 두 묶음이다. `Manage` 아래에는 앱(`Clients`)과 사용자(`Users`), 지금 로그인해 있는 사람(`Sessions`)처럼 서비스를 돌리는 동안 자주 드나드는 것이 모여 있다. `Configure` 아래에는 로그인할 때 무엇을 물을지(`Authentication`), 카카오 같은 바깥 계정을 어떻게 이을지(`Identity providers`)처럼 처음에 정해 두고 가끔 손보는 규칙이 있다. 낯선 이름은 [3장](/study/keycloak/03-core-concepts)에서 로그인 한 번을 따라가며 하나씩 만난다.

메뉴를 누르기 전에 볼 곳이 하나 있다. 그림에서 주황 상자로 둘러싼 왼쪽 위에는 지금 고른 Realm의 이름이 나온다. **Realm**은 사용자와 앱과 설정을 한데 묶은 구역이고, 그 아래 모든 메뉴는 지금 고른 Realm의 것만 보여 준다. 처음 띄운 Keycloak에는 `master`라는 Realm 하나만 있다. 화면에는 표시 이름인 `Keycloak`이 나와 제품 이름처럼 보이지만, 지금 `master` 안에 있다는 뜻이다.

`master`는 Keycloak을 관리하는 사람이 쓰는 구역이다. 새싹농장의 앱과 사용자를 여기에 두면 관리자와 회원이 한 곳에 섞인다. 그래서 가장 먼저 할 일은 새싹농장의 Realm을 따로 만드는 것이다.

## 3. Realm, 클라이언트, 사용자 만들기

### Realm 만들기

`Manage realms`를 누르고 `Create realm`을 누른다. `Realm name`에 `saessak`이라고 적고 `Create`를 누르면 끝이다. 나머지는 손대지 않는다. 왼쪽 위의 이름이 `saessak`으로 바뀌었는지 확인한다. 이제부터 만드는 것은 모두 이 안에 들어간다.

::: warning 만들기 전에 왼쪽 위를 본다
콘솔을 새로 열 때마다 `master`에서 시작한다. `saessak`으로 가려면 `Manage realms`에서 이름을 누른다. 화면이 똑같이 생겨서 `master`에 만들고도 모르기 쉽고, 콘솔은 아무 경고도 하지 않는다. 뒤에서 로그인할 때 화면에 `Client not found.`가 나오거나, 맞게 넣은 비밀번호에 `Invalid username or password.`가 나오면 그 앱과 사용자가 어느 Realm에 있는지부터 본다.
:::

### 클라이언트 만들기

새싹농장 웹을 등록할 차례다. Keycloak에 등록한 앱을 클라이언트라고 부르고, 등록하지 않은 앱의 로그인은 받아 주지 않는다. `Clients`에서 `Create client`를 누르면 세 단계로 묻는다.

첫 단계인 `General settings`에서는 이름을 정한다. `Client ID`에 `farm-web`, `Name`에 `새싹농장 웹`을 적고 `Next`를 누른다. `Client ID`는 앱이 요청을 보낼 때 자기를 밝히는 이름이다.

둘째 단계인 `Capability config`에서는 어떤 앱인지 알려 준다. 여기서 `Client authentication`을 켠다.

![Client authentication을 켜고 Standard flow는 켜진 그대로 둔, 클라이언트 만들기의 둘째 단계](/images/study-keycloak/02-client-capability-light.png)
![Client authentication을 켜고 Standard flow는 켜진 그대로 둔, 클라이언트 만들기의 둘째 단계](/images/study-keycloak/02-client-capability-dark.png)

새싹농장 웹은 서버에서 도는 앱이라 비밀을 지킬 수 있다. 이 스위치를 켜면 앱은 토큰을 받으러 올 때마다 시크릿으로 자기를 증명해야 한다. 이미 켜져 있는 `Standard flow`가 인가 코드 흐름이다. 나머지는 끈 채로 두고 `Next`를 누른다.

셋째 단계인 `Login settings`에서는 로그인을 마친 사람을 돌려보낼 주소를 적는다. `Valid redirect URIs`에 다음 주소를 넣고 `Save`를 누른다.

```text
http://localhost:8090/login/oauth2/code/keycloak
```

아직 이 주소에는 아무것도 없다. 나중에 새싹농장 웹이 8090번에서 돌면 로그인한 사람을 여기서 맞이한다. Keycloak은 이 칸에 적힌 주소로만 사용자를 돌려보내므로 미리 적어 둔다. 등록 화면의 다른 설정은 [5장](/study/keycloak/05-clients)에서 하나씩 정한다.

저장하고 나면 `farm-web`의 설정 화면이 열린다. `Credentials` 탭으로 가서 `Client Secret` 옆의 복사 단추를 누르고, 새 터미널에 붙여 넣어 변수에 담아 둔다. 4절에서 쓴다.

```bash
SECRET='복사한 값'
```

### 사용자 만들기

이제 로그인할 사람이 필요하다. `Users`에서 `Create new user`를 누르고 네 칸을 채운 다음 `Create`를 누른다. 사용자가 하나라도 있으면 이 단추의 이름은 `Add user`로 바뀐다.

- `Username`: `minji`
- `Email`: `minji@saessak.example`
- `First name`: `민지`
- `Last name`: `김`

별표가 붙은 칸은 `Username` 하나뿐이라 나머지를 비우고도 만들 수 있다. 다만 그렇게 만든 사용자는 처음 로그인할 때 다음 화면을 만난다.

![이름과 메일을 비워 둔 사용자에게 로그인 도중 메일과 이름과 성을 채우라고 하는 화면](/images/study-keycloak/02-update-account-light.png)
![이름과 메일을 비워 둔 사용자에게 로그인 도중 메일과 이름과 성을 채우라고 하는 화면](/images/study-keycloak/02-update-account-dark.png)

관리자는 비워 두어도 되지만 사용자에게는 꼭 있어야 하는 값이라서, 로그인을 잠시 세우고 본인에게 묻는 것이다. 어떤 값을 꼭 받을지는 바꿀 수 있고 [7장](/study/keycloak/07-users-credentials)에서 다룬다.

비밀번호는 사용자를 만든 다음에 따로 정한다. 민지의 `Credentials` 탭에서 `Set password`를 누르고 `1234`를 두 번 적는다. 저장하기 전에 `Temporary`를 끈다.

![Temporary를 끄고 민지의 비밀번호를 정하는 창](/images/study-keycloak/02-set-password-light.png)
![Temporary를 끄고 민지의 비밀번호를 정하는 창](/images/study-keycloak/02-set-password-dark.png)

`Save`를 누르면 한 번 더 묻는데, `Save password`를 눌러 마친다. `Temporary`를 켠 채로 저장하면 임시 비밀번호가 되어, 민지가 로그인하자마자 새 비밀번호를 정하라는 화면이 나온다. 관리자가 남의 비밀번호를 정해 줄 때는 그편이 옳다. 관리자가 아는 비밀번호를 그 사람이 계속 쓰지 않게 되기 때문이다. 지금은 민지 노릇도 우리가 하므로 꺼 둔다.

## 4. 로그인해서 토큰 받기

### 계정 콘솔에 먼저 들어가 본다

만든 것이 제대로 되는지 가장 빨리 확인하는 길은 계정 콘솔(Account Console)이다. 사용자가 자기 정보와 비밀번호를 스스로 고치는 화면이고, Realm을 만들면 저절로 생긴다. 다음 주소를 연다.

```text
http://localhost:8180/realms/saessak/account/
```

관리 콘솔에 로그인해 둔 브라우저인데도 다시 로그인하라고 한다. 관리 콘솔에는 `master`의 `admin`으로 들어갔고, 여기는 `saessak`이기 때문이다. Realm이 다르면 로그인도 따로 한다. `minji`와 `1234`를 넣어 `Personal info` 화면이 나오면 Realm과 사용자와 비밀번호가 모두 제대로 된 것이다.

### 앱이 할 일을 손으로 한다

새싹농장 웹이 있었다면, 로그인 단추를 누른 브라우저를 Keycloak의 로그인 주소로 보냈을 것이다. 앱이 없으니 그 주소를 우리가 직접 연다. 방금 계정 콘솔에 들어갔던 브라우저의 주소창에 한 줄로 붙여 넣는다.

```text
http://localhost:8180/realms/saessak/protocol/openid-connect/auth?client_id=farm-web&response_type=code&scope=openid&state=test1234&redirect_uri=http://localhost:8090/login/oauth2/code/keycloak
```

로그인 화면은 나오지 않고 곧바로 사이트에 연결할 수 없다는 화면이 뜬다. 실패한 것처럼 보이지만 여기까지 모두 맞게 됐다. 로그인을 묻지 않은 것은 조금 전에 계정 콘솔에서 로그인한 것을 Keycloak이 기억하기 때문이다. 연결할 수 없는 것은 8090번에 아직 앱이 없기 때문이다. 받을 앱이 없을 뿐, Keycloak이 보낸 값은 주소창에 고스란히 남아 있다.

```text
http://localhost:8090/login/oauth2/code/keycloak?state=test1234&session_state=yBhhPSG2-g81WRtNqIom7Wer&iss=http%3A%2F%2Flocalhost%3A8180%2Frealms%2Fsaessak&code=9e4f1029-15cc-9792-f667-d0f78064fc05.yBhhPSG2-g81WRtNqIom7Wer.77554b3f-f5be-4fd9-8417-a3fde2a466fc
```

맨 뒤의 `code=` 다음이 인가 코드다. 앱은 이 코드에 자기 시크릿을 붙여 Keycloak에 보내고 토큰을 받는다. `SECRET`을 담아 둔 터미널에서 그 일을 `curl`로 해 보자. 코드는 한 번만, 그것도 1분 안에만 쓸 수 있다. 아래 명령을 편집기에 옮겨 두고 `CODE`만 바꿔 넣는 편이 편하다.

```bash
CODE='주소창에서 복사한 코드'
curl -s http://localhost:8180/realms/saessak/protocol/openid-connect/token \
  -u "farm-web:$SECRET" \
  -d grant_type=authorization_code \
  -d "code=$CODE" \
  -d redirect_uri=http://localhost:8090/login/oauth2/code/keycloak \
  -o token.json
cat token.json
```

토큰이 나왔다. 긴 값은 앞부분만 남기고 줄을 나눠 적으면 이렇게 생겼다.

```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIs…",
  "expires_in": 300,
  "refresh_expires_in": 1800,
  "refresh_token": "eyJhbGciOiJIUzUxMiIs…",
  "token_type": "Bearer",
  "id_token": "eyJhbGciOiJSUzI1NiIs…",
  "not-before-policy": 0,
  "session_state": "yBhhPSG2-g81WRtNqIom7Wer",
  "scope": "openid profile email"
}
```

낯선 이름 둘은 지금은 지나쳐도 된다. `session_state`는 이 로그인을 적어 둔 세션의 ID이고, `not-before-policy`는 이 시각보다 먼저 나간 토큰은 받지 말라는 값이다. 0이면 정한 것이 없다는 뜻이다. 앞의 것은 3장에서, 뒤의 것은 [10장](/study/keycloak/10-sessions-tokens)에서 다시 만난다.

토큰이 아니라 `Code not valid`가 나왔다면 1분이 지났거나 같은 코드를 두 번 쓴 것이다. 로그인 주소를 다시 열면 새 코드가 나온다. `Invalid client or Invalid client credentials`가 나왔다면 시크릿을 잘못 옮긴 것이다.

지금까지 브라우저와 터미널을 오가며 한 일을 한 장에 모으면 이렇게 된다.

![브라우저로 로그인해 받은 인가 코드를 터미널로 옮기고, 터미널이 앱 대신 코드와 시크릿을 보내 토큰을 받는 순서](/images/study-keycloak/02-by-hand-light.png)
![브라우저로 로그인해 받은 인가 코드를 터미널로 옮기고, 터미널이 앱 대신 코드와 시크릿을 보내 토큰을 받는 순서](/images/study-keycloak/02-by-hand-dark.png)

5번부터의 일을 앱의 서버가 맡으면 그대로 인가 코드 흐름이 된다. 실제 앱은 여기에 코드를 가로채도 쓰지 못하게 하는 PKCE를 더하는데, 켜는 법은 5장에서 본다.

검색하다 보면 아이디와 비밀번호를 `curl`에 바로 적어 한 번에 토큰을 받는 예제도 나온다. `grant_type=password`라고 적힌 방식이다. 앱이 사용자의 비밀번호를 손에 쥐어야 하는 [옛 흐름](/study/oauth/10-oauth21)이라 새로 만든 클라이언트에는 꺼져 있고, 이 스터디에서도 쓰지 않는다.

### 토큰을 펼쳐 본다

앱이 API를 부를 때 내미는 것이 `access_token`에 담긴 액세스 토큰이다. 이 글자는 점 두 개로 나뉜 세 토막이고, 가운데 토막에 내용이 들어 있다. 감춘 것이 아니라 바꿔 적은 것이라 누구나 풀어 볼 수 있다.

```bash
python3 -c '
import base64, json
token = json.load(open("token.json"))["access_token"]
body = token.split(".")[1]
print(json.dumps(json.loads(base64.urlsafe_b64decode(body + "==")), indent=2, ensure_ascii=False))'
```

서른 줄 넘게 나오는데 지금은 네 줄만 본다.

```json
{
  "exp": 1797904578,
  "iat": 1797904278,
  "iss": "http://localhost:8180/realms/saessak",
  "aud": "account"
}
```

`iss`는 발급자, 곧 이 토큰을 만든 Realm의 주소다. API는 이 주소를 보고 자기가 믿는 곳에서 온 토큰인지 가려낸다.

`aud`는 대상, 곧 이 토큰을 받아도 되는 쪽의 이름이다. `account`는 계정 콘솔이 부르는 API의 이름으로, Keycloak이 기본으로 넣는다. 새싹농장 API의 이름은 보이지 않는다. 넣으라고 시킨 적이 없기 때문이다. 이대로라면 새싹농장 API는 자기 앞으로 온 토큰이 아니라며 거절해야 맞다. 이름을 넣는 법은 [9장](/study/keycloak/09-client-scope-mapper)에서 다룬다.

`exp`는 만료 시각이다. 1970년부터 센 초라서 그대로는 읽기 어렵지만, 만든 시각인 `iat`을 빼 보면 300이 나온다. 5분 동안만 쓸 수 있는 토큰이라는 뜻이다.

나머지 줄이 어디서 왔는지는 3장에서 하나씩 짚는다. 토큰의 짜임새와 서명을 확인하는 법은 [OAuth 스터디 12장](/study/oauth/12-jwt)에 있다. 토큰을 붙여 넣으면 풀어 주는 웹사이트도 있지만 운영에서 나온 토큰은 넣지 않는다. 만료되기 전까지는 그 글자를 가진 누구나 민지 행세를 할 수 있기 때문이다.

## 5. 한 번에 만들어 두기

손으로 만든 것은 앱 하나와 사용자 하나다. 뒤로 가면 휴대폰 앱과 배치와 수확일지가 나오고, Keycloak이 보낸 메일을 열어 볼 곳도 있어야 한다. 이것까지 손으로 만들면 장마다 준비가 길어지므로, 한 번에 갖춰 주는 실습 파일을 쓴다. 먼저 지금 떠 있는 것을 지운다. 새로 띄울 Keycloak도 8180번을 쓰기 때문이다.

```bash
docker rm -f keycloak
```

손으로 만든 `saessak`도 함께 사라진다. 왜 사라지는지는 6절에서 본다. 이제 빈 폴더에 파일 셋을 내려받아 띄운다.

```bash
mkdir auth-lab && cd auth-lab
curl -O https://hobeen-kim.github.io/files/auth-lab/compose.yaml
curl -O https://hobeen-kim.github.io/files/auth-lab/realm.py
curl -O https://hobeen-kim.github.io/files/auth-lab/login.py
docker compose up -d
docker compose logs -f keycloak
```

이번에는 셋이 함께 뜬다. Keycloak, 자료를 저장할 PostgreSQL, 그리고 메일을 받아 보여 주는 Mailpit이다. 로그에 `Listening on`이 나오면 `Ctrl+C`로 로그 보기를 멈추고 새싹농장을 만든다.

```bash
python3 realm.py saessak
```

몇 초 만에 다음이 만들어진다. 사용자의 비밀번호는 모두 `1234`다.

| 만들어지는 것 | 이름 | 자세히 다루는 장 |
|---|---|---|
| 사용자 | `minji`, `junho`, `sora` | 7장 |
| 사람이 로그인하는 앱 | `farm-web`, `farm-app`, `harvest-diary`, `tractor-terminal` | 5장 |
| 혼자 도는 배치 | `field-batch` | 6장 |
| 토큰을 받는 API | `farm-api` | 9장 |
| 역할 | `farm-owner`, `worker`, `operator` | 8장 |
| 스코프 | `fields.read`, `fields.write`, `worklog.read` | 9장 |

관리 콘솔에 다시 로그인해 `Manage realms`를 열면 새로 만든 `saessak`이 보인다. 콘솔의 아이디와 비밀번호는 이번에도 `admin`이다. Keycloak이 보내는 메일은 실제로 나가지 않고 `http://localhost:8025`에 쌓인다.

3절에서 만든 것과 다른 점이 셋 있다. 첫째, 콘솔의 왼쪽 위에 `saessak`이 아니라 표시 이름인 "새싹농장"이 나온다. `realm.py`로 여럿을 만들면 모두 이 이름으로 보이므로, 그때는 주소창의 `#/saessak/`처럼 적힌 자리에서 Realm을 가려낸다. 둘째, 로그인 화면이 한국어로 나온다. 셋째, `farm-web`이 돌려보낼 주소가 `http://localhost:8090/*`로 넓게 열려 있다. 별표는 연습을 편하게 하려고 둔 것이다. 서비스에서는 3절처럼 주소를 끝까지 적어야 하고, 까닭은 5장에 있다.

제대로 됐는지는 `login.py`로 확인한다. 4절에서 브라우저와 터미널을 오가며 한 일을 혼자 밟으면서, 오간 요청과 응답을 모두 보여 주는 파일이다.

```bash
python3 login.py saessak farm-web minji --scope "openid fields.read" --decode
```

요청과 응답이 차례로 지나간 뒤 풀어 쓴 토큰이 나온다. `access_token`에서 대상을 찾아보면 4절과 달라져 있다.

```json
"aud": [
  "farm-api",
  "account"
]
```

이번에는 새싹농장 API의 이름이 들어 있다. 요청에 `fields.read`를 적었더니 따라온 값이고, 어떻게 그렇게 되는지는 3장에서 따라가 본다. `login.py`의 다른 쓰임은 OAuth 스터디의 [실습 환경](/study/oauth/appendix-lab)에 정리돼 있다.

앞으로 설정을 이리저리 바꾸다 꼬이면 `python3 realm.py saessak`을 다시 돌린다. 있던 Realm을 지우고 처음 모습으로 만들어 준다. 그동안 바꾼 것도 함께 사라지므로, 남겨 두고 싶으면 다른 이름을 주어 하나 더 만든다. 다 쓴 것은 `--delete`로 지운다.

```bash
python3 realm.py saessak-test
python3 realm.py saessak-test --delete
```

앞 장에서 바꾼 설정이 꼭 있어야 하거나 없어야 하는 장에는 맨 위의 "시작하기 전에"에 그렇게 적어 두었다. 아무 말이 없으면 쓰던 Realm에서 그대로 따라 하면 된다.

## 6. 개발 모드와 운영 모드

지금까지는 모두 `start-dev`로 띄웠다. 서비스에서는 `start`로 띄운다. 이름은 비슷해도 태도가 정반대다. 개발 모드는 정하지 않은 것을 알아서 채워 주고, 운영 모드는 꼭 정해야 할 것이 빠져 있으면 뜨지 않고 멈춘다.

| 무엇 | `start-dev` | `start` |
|---|---|---|
| HTTP로 접속하기 | 된다 | 막혀 있다 |
| HTTPS 인증서 | 없어도 뜬다 | 없으면 뜨지 않는다 |
| 서버의 주소 | 요청이 온 주소를 믿는다 | 정해 주지 않으면 뜨지 않는다 |
| 여러 대로 묶기 | 하지 않는다 | 같은 DB를 보는 서버끼리 묶인다 |

까다로운 데는 까닭이 있다. HTTP로 열린 로그인 서버에서는 비밀번호와 토큰이 오가는 길목에서 그대로 읽힌다. 주소를 정하지 않은 서버는 요청의 `Host` 헤더에 적힌 이름을 자기 주소로 믿는다. 실습 서버에 `Host: attacker.example`이라고 적어 민지의 비밀번호 찾기를 요청했더니, 민지가 받은 메일의 링크가 `http://attacker.example/…`로 바뀌어 있었다. 민지가 이 링크를 누르면 비밀번호를 바꿀 수 있는 열쇠가 남의 서버로 간다. 운영 모드로 띄우며 무엇을 정해야 하는지는 [23장](/study/keycloak/23-production-config)에서 실제 오류를 하나씩 풀며 본다.

### 자료가 사라지는 때

연습하는 동안에도 부딪히는 차이가 하나 있다. 5절에서 컨테이너를 지우자 손으로 만든 `saessak`까지 사라졌다. DB를 따로 정하지 않으면 Keycloak은 H2라는 작은 DB에 자료를 저장하는데, 그 파일이 컨테이너 안의 `/opt/keycloak/data`에 있기 때문이다.

![docker run으로 띄우면 자료가 컨테이너 안의 H2 파일에, compose로 띄우면 컨테이너 밖의 볼륨에 놓이는 모습](/images/study-keycloak/02-data-place-light.png)
![docker run으로 띄우면 자료가 컨테이너 안의 H2 파일에, compose로 띄우면 컨테이너 밖의 볼륨에 놓이는 모습](/images/study-keycloak/02-data-place-dark.png)

왼쪽처럼 띄웠을 때 껐다가 켜는 것은 괜찮다. 컨테이너를 지우는 순간 사용자도 설정도 함께 없어진다. 새 판으로 올릴 때 이 일이 벌어지기 쉽다. 새 이미지로 띄우려면 컨테이너를 새로 만들어야 하기 때문이다. 파일을 밖으로 꺼내 두었다 해도, H2에 쌓은 자료를 새 판으로 옮기는 것은 [지원하지 않는다](https://www.keycloak.org/docs/latest/upgrading/index.html).

오른쪽에서는 자료가 컨테이너 밖의 볼륨에 있다. `docker compose down`으로 컨테이너를 모두 지워도 `docker compose up -d`로 다시 띄우면 그대로 돌아온다. 볼륨까지 지우는 `docker compose down -v`를 쳤을 때만 처음으로 돌아간다. 하루라도 남겨 둘 자료가 있다면 오른쪽처럼 띄운다.

::: tip 핵심 정리
- `docker run`에 `start-dev`를 붙이면 명령 하나로 뜬다. 로그에 `Listening on`이 나오면 준비가 끝난 것이다.
- 관리 콘솔에서 무엇을 만들든 왼쪽 위의 Realm 이름부터 본다. `master`에는 Keycloak을 관리하는 사람만 둔다.
- 사용자의 이름과 메일을 비우면 로그인할 때 본인에게 묻고, 비밀번호의 `Temporary`를 켜 두면 새 비밀번호를 정하게 한다.
- 브라우저로 로그인해서 얻는 것은 코드다. 앱이 1분 안에 한 번, 시크릿과 함께 보내 토큰으로 바꾼다.
- 토큰을 받으면 발급자(`iss`), 대상(`aud`), 만료(`exp`)부터 본다.
- 개발 모드에서 DB를 정하지 않으면 자료가 컨테이너 안에 있어 컨테이너와 함께 사라진다.
:::

::: details 확인 문제
1. 콘솔에서 `farm-web`을 분명히 만들었는데, 로그인 주소를 열면 `Client not found.`가 나온다. 무엇부터 보겠는가?
2. 동료가 `docker run`으로 띄운 Keycloak을 새 판으로 올리려고 컨테이너를 지우고 새 이미지로 다시 띄웠더니 사용자가 모두 없어졌다. 왜 그런가? 처음에 어떻게 띄웠어야 하는가?
3. 소라가 새로 온 직원의 계정을 만들고 비밀번호를 메신저로 알려 주려고 한다. `Temporary`를 어떻게 두겠는가?

**답 가이드**
1. 콘솔 왼쪽 위의 Realm 이름을 본다. 콘솔은 열 때마다 `master`에서 시작하므로 `farm-web`이 `master`에 들어갔을 수 있다. `saessak`의 `Clients`에 보인다면 로그인 주소에 적은 Realm 이름과 `client_id`의 철자를 확인한다.
2. DB를 따로 정하지 않아 자료가 컨테이너 안의 H2 파일에 있었다. 컨테이너를 지울 때 파일도 함께 지워졌다. PostgreSQL 같은 바깥 DB를 붙이고, 그 자료를 볼륨에 두었어야 한다.
3. 켠 채로 둔다. 메신저에 남은 비밀번호는 첫 로그인까지만 통하고, 직원이 로그인하면서 자기만 아는 비밀번호로 바꾼다.
:::

## 다음 챕터

[3장](/study/keycloak/03-core-concepts)에서는 방금 받은 토큰의 값이 어디서 왔는지, 로그인 요청이 Keycloak 안에서 거치는 자리를 따라가며 찾는다.
