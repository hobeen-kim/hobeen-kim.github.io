---
title: "운영 설정: 주소, 프록시, 인증서, 이미지"
description: "개발 모드로 잘 되던 Keycloak을 운영 모드로 띄우며 만나는 오류를 하나씩 풀고, 밖에서 부르는 주소와 프록시, 이미지까지 정한다."
date: 2026-12-22
tags: [Keycloak, hostname, 프록시, 배포]
prev: /study/keycloak/22-custom-user-storage
next: /study/keycloak/24-clustering
---

# 운영 설정: 주소, 프록시, 인증서, 이미지

::: info 학습 목표
- 운영 모드로 띄울 때 나오는 오류를 읽고 무엇을 더 정해야 하는지 찾을 수 있다.
- 같은 설정이 여러 곳에 적혀 있을 때 어느 값이 쓰이는지 확인할 수 있다.
- API가 멀쩡한 토큰을 모두 거절할 때 주소 설정이 원인인지 진단할 수 있다.
- 프록시 뒤에 둘 때 필요한 설정과 밖에 열 경로를 정할 수 있다.
- 빌드할 때 정하는 옵션과 띄울 때 정하는 옵션을 나눠 운영용 이미지를 만들 수 있다.
:::

::: tip 시작하기 전에
[2장](/study/keycloak/02-quickstart)에서 띄운 실습 서버를 쓴다. API가 토큰에서 무엇을 확인하는지는 [OAuth 스터디 9장](/study/oauth/09-token-lifecycle)에 있다.
:::

소라는 새싹농장의 운영을 맡고 있다. 개발팀이 실습용 Keycloak으로 로그인을 다 붙였으니, 이제 진짜 사용자를 받을 서버를 띄울 차례다. 그래서 그동안 잘 쓰던 명령에서 `start-dev`를 `start`로 바꿨다. 한 낱말을 바꿨을 뿐인데 서버가 뜨지 않았다.

개발 모드는 운영자가 정해야 할 것을 대신 정해 준다. 운영 모드는 대신 정하지 않고 되묻는다. 소라가 만난 오류는 고장이 아니라 그 물음이고, 하나씩 답하다 보면 운영 서버가 갖춰야 할 것이 모두 나온다.

## 1. `start`로 바꾸면 뜨지 않는다

화면에 나온 것 가운데 필요한 두 줄만 옮기면 이렇다.

```text
WARNING: Usage of the default value for the db option in the production profile is deprecated. Please explicitly set the db instead.
Key material not provided to setup HTTPS. Please configure your keys/certificates, or if HTTPS access is not needed see the `http-enabled` option. If you meant to start the server in development mode, see the `start-dev` command.
```

서버를 멈춘 것은 둘째 줄이다. HTTPS에 쓸 인증서가 없다는 말이다. 로그인 서버에는 비밀번호와 토큰이 오가므로, 운영 모드는 암호화하지 않은 길을 알아서 열어 주지 않는다. 답은 둘 가운데 하나다. Keycloak에 인증서를 직접 주거나, 앞에 둔 프록시가 HTTPS를 대신 맡는다면 `--http-enabled=true`로 HTTP를 열겠다고 분명히 적는다. 새싹농장은 인증서를 프록시에 달아 두었으므로 소라는 뒤의 것을 골랐다. 둘을 고르는 기준은 4절에서 본다.

첫 줄은 경고다. DB를 정하지 않으면 Keycloak은 자기 폴더 안의 파일을 DB로 쓴다. 이 값의 이름이 `dev-file`이다. 이름 그대로 개발용이라, 컨테이너로 띄웠다면 컨테이너를 지울 때 사용자까지 함께 사라진다. 26.8은 경고만 하고 넘어가므로 놓치기 쉽다. 운영에서는 `--db=postgres`처럼 종류를 적고 주소와 계정을 함께 준다.

두 가지를 적고 다시 띄우자 이번에는 조금 더 가다가 멈췄다.

```text
ERROR: Failed to start server in (production) mode
ERROR: Failed to start quarkus
ERROR: hostname is not configured; either configure hostname, or set hostname-strict to false
```

둘째 줄의 Quarkus는 Keycloak을 떠받치는 자바 프레임워크다. 로그에 이름이 자주 보이지만 따로 다룰 일은 없다. 눈여겨볼 것은 셋째 줄로, 밖에서 이 서버를 어떤 주소로 부르는지 알려 달라는 말이다. 메시지는 `hostname-strict`를 끄는 길도 일러 주지만 그쪽으로 가면 안 된다. 끄면 서버가 요청에 적힌 이름을 자기 주소로 믿어서, 남의 서버를 가리키는 메일까지 보내게 된다(3절). 주소까지 적고 나서야 서버가 떴다.

```bash
export KC_DB_PASSWORD=…
kc.sh start \
  --db=postgres --db-url=jdbc:postgresql://db.internal:5432/keycloak --db-username=keycloak \
  --http-enabled=true --proxy-headers=xforwarded \
  --hostname=https://auth.saessak.example
```

`kc.sh`는 Keycloak에 딸린 명령이다. 컨테이너 이미지는 이것을 시작 명령으로 품고 있으므로, 컨테이너로 띄운다면 `docker run` 뒤에 `start`부터 똑같이 적는다. 비밀번호만 환경 변수로 뺀 것은 명령줄에 적은 값이 프로세스 목록에 그대로 남기 때문이다(2절). `--proxy-headers`는 프록시가 적어 준 원래 주소를 읽게 하는 옵션이다(4절).

개발 모드가 대신 정해 주던 것을 나란히 놓으면 다음과 같다.

| 정할 것 | `start-dev`의 답 | `start`의 태도 |
|---|---|---|
| 들어오는 길 | HTTP를 연다 | 인증서가 없으면 멈춘다 |
| 밖에서 부르는 주소 | 요청을 보고 그때그때 정한다 | 적지 않으면 멈춘다 |
| 데이터베이스 | 폴더 안의 파일 | 적지 않으면 경고한다 |
| 다른 서버와 묶기 | 혼자 돈다 | 같은 DB를 보는 서버와 묶인다 |
| 로그인 화면의 테마 파일 | 고칠 때마다 다시 읽는다 | 한 번 읽어 담아 둔다 |

위의 셋은 적지 않으면 화면에 드러난다. 아래 둘은 아무 말 없이 달라진다. 서버를 묶는 이야기는 [24장](/study/keycloak/24-clustering)에서, 테마를 올리는 이야기는 [19장](/study/keycloak/19-theme)에서 이어진다.

## 2. 설정이 읽히는 순서

명령이 길어지자 소라는 옵션 몇 개를 `conf/keycloak.conf` 파일로 옮겼다. 그런데 다시 띄운 서버가 자기 주소를 `https://auth-test.saessak.example`이라고 말했다. 파일에는 `https://auth.saessak.example`을 적었는데, 시험 서버를 띄울 때 넣어 둔 환경 변수가 남아 있었던 것이다.

같은 옵션이 여러 곳에 적혀 있으면 Keycloak은 아래 표의 위쪽에 있는 것을 쓴다.

| 순서 | 적는 곳 | 적는 꼴 |
|---:|---|---|
| 1 | 명령줄 | `--db-url=…` |
| 2 | 환경 변수 | `KC_DB_URL=…` |
| 3 | `conf/keycloak.conf` | `db-url=…` |
| 4 | 자바 KeyStore 파일 | `kc.db-url` |

이름은 정해진 규칙대로 바뀐다. 파일에는 앞의 줄표 둘을 떼고 적는다. 환경 변수로 적을 때는 글자를 대문자로, 남은 줄표를 밑줄로 바꾸고 앞에 `KC_`를 붙인다. `--proxy-headers`라면 `KC_PROXY_HEADERS`가 된다. 그래서 공식 문서에서 옵션 이름 하나만 찾으면 어디에든 적을 수 있다.

어느 값이 이겼는지는 `show-config`가 알려 준다. 소라의 서버에서 치면 다음과 같이 나온다. 상관없는 줄은 뺐다.

```text
$ kc.sh show-config
Current Mode: production
Current Configuration:
  kc.hostname =  https://auth-test.saessak.example (ENV)
  kc.proxy-headers =  xforwarded (keycloak.conf)
  kc.http-enabled =  true (keycloak.conf)
  kc.db =  postgres (Persisted)
  kc.db-url =  jdbc:postgresql://db.internal:5432/keycloak (ENV)
  kc.db-password =  ******* (ENV)
```

괄호 안이 그 값이 온 곳이다. `kc.hostname` 뒤에 `ENV`가 붙었으니 파일을 아무리 고쳐도 소용없고, 환경 변수를 지워야 한다. `kc.db` 뒤의 `Persisted`는 이미지를 만들 때 미리 정해 둔 값이라는 뜻이다. 5절에서 다시 나온다.

비밀번호를 적을 때는 두 가지를 더 살핀다. 하나는 적는 자리다. 명령줄에 적은 값은 같은 컴퓨터의 프로세스 목록과 셸 기록에 그대로 남는다. 1절의 명령에서 비밀번호만 환경 변수로 뺀 까닭이다. 암호를 걸어 파일째 잠가 두고 싶다면 표의 넷째에 있는 KeyStore 파일에 넣는다.

다른 하나는 `$`라는 글자다. Keycloak은 값 안의 `$$`를 `$` 하나로 줄이고 `${이름}`을 다른 설정의 값으로 바꿔 넣는다. 자동으로 만든 비밀번호에 `$`가 섞여 있으면, 엉뚱한 글자로 바뀌어 DB에 접속하지 못한다. 이런 값은 `KC_DB_PASSWORD` 대신 `KCRAW_DB_PASSWORD`로 주면 적은 그대로 쓰인다([공식 안내서](https://www.keycloak.org/server/configuration)).

## 3. 밖에서 부르는 주소

틀렸을 때 까닭을 찾기 가장 어려운 설정이 `hostname`이다. 서버는 멀쩡히 뜨고, 탈은 엉뚱한 곳에서 나기 때문이다.

### 로그인은 되는데 API가 모두 거절한다

서비스를 연 지 몇 달 뒤, 회사가 주소를 정리하면서 로그인 서버의 이름도 바꾸기로 했다. 소라는 `--hostname`을 `https://auth.saessak.example`에서 `https://id.saessak.example`로 고치고, 새싹농장 웹의 설정도 새 주소로 맞췄다. 로그인은 잘 됐다. 그런데 로그인한 뒤의 화면에 밭이 하나도 나오지 않았다. 새싹농장 API가 모든 요청에 이렇게 답하고 있었다.

```http
HTTP/1.1 401
WWW-Authenticate: Bearer error="invalid_token", error_description="An error occurred while attempting to decode the Jwt: The iss claim is not valid", …
```

토큰은 방금 받은 진짜이고 서명도 맞다. 걸린 것은 토큰의 `iss` 한 줄이다. Keycloak은 토큰을 만들 때 `iss`에 자기 주소와 Realm을 적는데, 그 주소를 `--hostname`에서 가져온다. 그래서 옵션을 바꾼 순간부터 토큰에는 `https://id.saessak.example/realms/saessak`이 적혀 나갔다. 한편 API의 설정에는 믿을 발급자로 여전히 `https://auth.saessak.example/realms/saessak`이 적혀 있었다. API는 둘을 글자 그대로 견주고, 다르면 모르는 곳에서 만든 토큰으로 보고 거절한다. API가 이 확인을 하는 코드는 [OAuth 스터디 20장](/study/oauth/20-spring-resource-server)에 있다.

![새싹농장 웹이 받은 토큰의 iss가 API 설정의 발급자와 달라 401로 거절되는 순서](/images/study-keycloak/23-issuer-mismatch-light.png)
![새싹농장 웹이 받은 토큰의 iss가 API 설정의 발급자와 달라 401로 거절되는 순서](/images/study-keycloak/23-issuer-mismatch-dark.png)

2번에서 적은 주소와 5번에서 견주는 주소가 다르다. 두 값은 서로 다른 서버의 설정에 있으므로, 한쪽만 고치면 언제든 이렇게 어긋난다.

글자 그대로 견주므로 아주 작은 차이도 같은 결과를 낳는다. `https`를 `http`로 적거나, `:8443` 같은 포트가 붙거나, 사이에 `/auth` 같은 경로가 끼어도 API는 401을 돌려준다. 이 오류를 만나면 서버가 지금 자기 주소를 뭐라고 적는지부터 본다.

```bash
curl -s https://auth.saessak.example/realms/saessak/.well-known/openid-configuration | jq -r .issuer
```

나온 주소와 API 설정의 발급자를 나란히 놓으면 어디가 다른지 보인다. `--hostname`은 맞는데 엉뚱한 주소가 나온다면 관리 콘솔에서 `Realm settings`의 `General` 탭을 연다. `Frontend URL`에 값이 있으면 그 Realm만 서버의 설정 대신 그 주소를 쓴다.

### 서버는 부르는 대로 대답한다

주소가 이렇게 까다롭다면 서버가 스스로 알아내게 하면 되지 않을까? 개발 모드가 실제로 그렇게 한다. 실습 서버를 두 가지 주소로 불러 보자.

```text
$ curl -s http://localhost:8180/realms/saessak/.well-known/openid-configuration | jq -r .issuer
http://localhost:8180/realms/saessak
$ curl -s http://127.0.0.1:8180/realms/saessak/.well-known/openid-configuration | jq -r .issuer
http://127.0.0.1:8180/realms/saessak
```

같은 서버인데 부르는 대로 자기 이름을 바꾼다. 그러다 보니 `localhost`로 받은 리프레시 토큰을 `127.0.0.1`로 내면, 서버는 자기가 만든 토큰도 받아 주지 않는다.

```json
{
  "error": "invalid_grant",
  "error_description": "Invalid token issuer. Expected 'http://127.0.0.1:8180/realms/saessak'"
}
```

불편할 뿐 아니라 위험하다. 서버가 이름을 알아내는 단서는 요청의 `Host` 헤더인데, 이 헤더는 보내는 사람이 마음대로 적을 수 있다. 실습 Realm에서 비밀번호 찾기를 켜고, 민지의 아이디를 넣으면서 `Host`에 남의 서버 이름을 적어 보냈다. 민지의 메일함에는 이런 링크가 도착했다.

```text
http://attacker.example/realms/saessak/login-actions/action-token?key=eyJhbGciOi…
```

메일은 진짜 Keycloak이 보냈고 링크만 공격자의 서버를 가리킨다. 민지가 누르면 새 비밀번호를 정할 수 있는 토큰이 공격자에게 넘어간다. 주소를 고정한 다음 같은 요청을 되풀이하자, `Host`에 무엇을 적든 링크는 고정한 주소로 나왔다.

운영 모드가 주소를 적지 않으면 뜨지 않겠다고 버틴 까닭이 이것이다. 1절의 오류 메시지가 알려 준 `hostname-strict=false`는 이 잠금을 푸는 옵션이므로, 오류를 없애려고 붙이면 안 된다.

### 전체 주소로 적고, 바꾸지 않는다

`--hostname`에는 `auth.saessak.example`처럼 이름만 적을 수도 있다. 그러면 `https`인지, 포트가 몇인지는 요청에서 가져온다. 프록시 뒤에서는 이 나머지가 어긋나 `https://auth.saessak.example:8443`처럼 밖에서 열리지 않는 주소가 나가기 쉽다. `--hostname=https://auth.saessak.example`처럼 전체를 적으면, 어디로 들어온 요청이든 밖으로 나가는 이름은 하나가 된다([공식 안내서](https://www.keycloak.org/server/hostname)).

한번 정한 주소는 서비스를 연 뒤에 바꾸지 않는 편이 낫다. 소라가 겪은 것처럼 모든 API의 설정을 함께 고쳐야 하고, 이미 로그인한 사람은 토큰이 거절돼 다시 로그인해야 한다. 카카오나 구글에 등록해 둔 돌아올 주소도 달라진다. Passkey는 더 곤란하다. 따로 정해 두지 않았다면 등록할 때의 서버 이름에 묶이므로, 이름이 바뀌면 사용자가 모두 다시 등록해야 한다([16장](/study/keycloak/16-mfa-passkey)). 이 일들을 헤아려 본 소라는 주소를 원래대로 되돌렸다.

### 길마다 주소를 달리하고 싶을 때

밖으로 나가는 이름이 하나라고 해서 들어오는 길까지 하나일 필요는 없다. 새싹농장 API는 Keycloak과 같은 내부망에 있다. 공개 키를 받을 때마다 인터넷으로 나갔다 돌아오는 대신 안쪽 주소로 바로 부르고 싶다. 이럴 때 `--hostname-backchannel-dynamic=true`를 더한다. 그러면 안쪽 주소로 들어온 요청에는 토큰과 키를 받는 주소를 그 안쪽 주소로 알려 주고, 로그인 화면의 주소와 `iss`는 밖의 주소 그대로 둔다. API에는 발급자로 밖의 주소를, 키를 받을 곳으로 안쪽 주소를 적으면 된다.

관리 콘솔만 다른 이름으로 여는 옵션도 있다. `--hostname-admin=https://auth-admin.saessak.example`을 더하면 관리 콘솔이 그 주소를 쓴다. 다만 이 옵션이 문을 잠가 주지는 않는다. 원래 주소의 `/admin/` 아래로 Admin API를 부르면 여전히 답한다. 잠그는 일은 앞에 선 프록시의 몫이다.

## 4. 앞에 프록시를 둘 때

운영에서는 대개 Keycloak을 인터넷에 바로 내놓지 않고 앞에 프록시를 세운다. 로드밸런서나 쿠버네티스의 Ingress도 같은 자리에 선다. 프록시는 밖에서 온 요청을 받아 안쪽의 Keycloak에 새 요청으로 넘긴다. 그래서 Keycloak이 만나는 상대는 민지의 브라우저가 아니라 늘 프록시다. 프록시 뒤에서 생기는 문제는 거의 모두 여기서 나온다.

![인터넷의 요청이 프록시를 거쳐 Keycloak의 8080으로 들어가고, 관리 포트 9000은 안쪽에서만 쓰이는 모습](/images/study-keycloak/23-proxy-path-light.png)
![인터넷의 요청이 프록시를 거쳐 Keycloak의 8080으로 들어가고, 관리 포트 9000은 안쪽에서만 쓰이는 모습](/images/study-keycloak/23-proxy-path-dark.png)

밖에서 보이는 주소는 하나지만 안쪽에서는 포트가 둘로 나뉜다. 8080은 로그인과 토큰을 맡고, 9000은 상태 확인과 지표만 맡는다. 인터넷에서 온 요청은 프록시가 고른 세 경로로만 8080에 닿는다.

### TLS를 어디서 푸나

프록시 없이 8080번을 인터넷에 바로 열면 어떻게 될까? 브라우저에는 로그인 화면 대신 `HTTPS required`라는 말이 나온다. Keycloak은 사설망 밖에서 온 HTTP 요청을 [기본으로 막는다](https://www.keycloak.org/docs/latest/server_admin/index.html#_ssl_modes). 그러니 어디선가 HTTPS를 받아 그 암호화, 곧 TLS를 풀어야 한다. 어디서 푸느냐에 따라 세 방식이 있다.

| 방식 | 프록시와 Keycloak 사이 | Keycloak에 줄 것 |
|---|---|---|
| 풀고 넘기기(edge) | HTTP로 그대로 드러난다 | `http-enabled`, `proxy-headers` |
| 풀고 다시 감싸기(re-encrypt) | 새로 암호화한다 | 인증서, `proxy-headers` |
| 풀지 않고 넘기기(passthrough) | 밖에서 암호화한 그대로다 | 인증서, `proxy-protocol-enabled` |

[공식 안내서](https://www.keycloak.org/server/reverseproxy)가 운영에서 가장 흔한 선택으로 꼽는 것은 가운데의 re-encrypt다. 프록시가 요청을 들여다보며 경로를 막을 수 있고, 안쪽 망에서도 암호화가 이어진다. edge는 안쪽 구간이 암호화되지 않으므로 그 망을 믿을 수 있을 때만 고른다. 소라는 프록시와 Keycloak이 같은 사설망에 있어 우선 edge로 시작했다. passthrough에서는 프록시가 내용을 볼 수 없어 경로를 막지 못한다. 대신 암호화가 끝까지 이어지므로, 클라이언트 인증서로 본인을 확인하는 서비스에 맞는다.

re-encrypt로 옮길 때는 `--http-enabled=true`를 빼고 `--https-certificate-file`과 `--https-certificate-key-file`에 PEM 파일의 경로를 적는다. 요청은 8080이 아니라 8443으로 받는다. 인증서 파일은 한 시간마다 다시 읽으므로, 인증서를 갱신했다고 서버를 다시 띄우지는 않아도 된다([공식 안내서](https://www.keycloak.org/server/enabletls)).

### 원래 요청의 모습을 전해 받기

프록시가 TLS를 풀면 Keycloak에는 HTTP 요청이 온다. 원래는 HTTPS였다는 것도, 누가 보냈는지도 요청만 봐서는 알 수 없다. 그래서 프록시는 그 정보를 헤더에 적어 함께 넘긴다. `X-Forwarded-Proto`에는 `https`가, `X-Forwarded-For`에는 보낸 사람의 IP가, `X-Forwarded-Host`에는 밖에서 부른 이름이 들어간다.

Keycloak은 이 헤더가 와도 기본으로는 읽지 않는다. 누구나 지어낼 수 있는 헤더이기 때문이다. `--proxy-headers=xforwarded`를 적어야 비로소 믿는다. 표준 헤더인 `Forwarded`를 쓰는 프록시라면 값을 `forwarded`로 적는다.

이 옵션을 빼먹으면 로그인은 되는데 계정 콘솔만 열리지 않는 묘한 일이 생긴다. 새싹농장 웹은 서버가 토큰을 받으러 가지만, 계정 콘솔은 브라우저 안에서 도는 앱이라 브라우저가 직접 받으러 간다. 브라우저는 이런 요청에 `Origin: https://auth.saessak.example`을 붙여 어느 사이트에서 보냈는지 알린다. 그런데 HTTP로 넘어온 요청을 받은 Keycloak은 자기가 `http://auth.saessak.example`로 불린 줄 안다. `https`와 `http`가 다르니 남의 사이트에서 온 요청으로 보고 막는다. 실습 서버에 같은 모양의 요청을 보내면 이 거절을 볼 수 있다.

```bash
curl -i http://localhost:8180/realms/saessak/protocol/openid-connect/token \
  -H 'Host: auth.saessak.example' -H 'Origin: https://auth.saessak.example' \
  -d grant_type=authorization_code -d client_id=account-console \
  -d code=none -d redirect_uri=none
```

```http
HTTP/1.1 403 Forbidden
Content-Type: application/json

{"error":"Invalid origin"}
```

`Origin`을 `http://auth.saessak.example`로 바꿔 보내면 403 대신 `Code not valid`가 나온다. 출처 검사를 지나, 지어낸 코드를 확인하는 데까지 간 것이다.

주소를 `https://`부터 전부 고정해 두어도 결과는 같았다. `--hostname`은 밖으로 나가는 이름을 정할 뿐, 들어온 요청이 원래 무엇이었는지는 알려 주지 않기 때문이다. 다행히 Keycloak은 이 빈자리를 알아채고 띄울 때 경고한다. 로그에 `Likely misconfiguration detected`로 시작하는 줄이 보이면 주소와 프록시 설정을 다시 본다.

기록도 흐려진다. 로그인 이벤트에 남는 IP가 모두 프록시의 것이 되어, 누가 남의 비밀번호를 넣어 보고 있는지 가려낼 수 없다.

헤더를 믿기로 했다면, 그 헤더를 프록시만 적을 수 있게 해야 한다. 밖에서 지어낸 값이 통하면 공격자가 자기 IP를 마음대로 속인다. 세 가지를 함께 한다.

- 프록시는 밖에서 붙여 온 `Forwarded`와 `X-Forwarded-*`를 지우고 자기가 아는 값으로 새로 적는다.
- Keycloak의 포트에는 프록시만 접속할 수 있게 방화벽으로 막는다.
- `--proxy-trusted-addresses=10.0.1.10`처럼 프록시의 주소를 적어, 다른 곳에서 온 헤더는 무시하게 한다.

passthrough에서는 프록시가 헤더를 적을 수 없다. 이때는 `--proxy-headers`를 쓰지 않고, 보낸 사람의 IP는 `--proxy-protocol-enabled=true`로 받는다. 둘을 함께 적으면 서버가 뜨지 않는다.

### 밖에 열 경로

프록시가 모든 경로를 넘길 필요는 없다. 사용자의 로그인에 필요한 것은 세 경로뿐이고, 나머지는 안에서만 열거나 아예 열지 않는다. 공식 안내서도 같은 목록을 권한다.

| 경로 | 밖에 여나 | 무엇이 있나 |
|---|---|---|
| `/realms/` | 연다 | 로그인 화면, 토큰, 공개 키 |
| `/resources/` | 연다 | 화면의 CSS와 그림 |
| `/.well-known/` | 연다 | 서버 정보 |
| `/realms/master/` | 안에서만 | 관리자의 로그인 |
| `/admin/` | 안에서만 | 관리 콘솔과 Admin API |
| 포트 9000 전체 | 열지 않는다 | 상태 확인과 지표 |

`/admin/`을 막았다면 `/realms/master/`도 함께 막는다. 관리자는 `master` Realm에서 로그인하므로([4장](/study/keycloak/04-realm-organizations)), 이 문이 열려 있으면 밖에서도 관리자의 비밀번호를 넣어 볼 수 있다. 관리 포트 9000은 프록시의 바깥쪽 설정에 아예 적지 않는다. 지표에는 로그인 실패가 몇 번 있었는지 같은 속사정이 그대로 나온다.

[17장](/study/keycloak/17-ldap)의 SCIM을 켰다면 하나 더 본다. SCIM의 주소도 `/realms/saessak/scim/` 아래라서 `/realms/`를 열 때 함께 열린다. 이 경로는 인사 시스템의 IP 주소에서 온 요청만 받게 좁힌다.

헤더를 지우고 경로를 막는 프록시 설정의 완성된 예는 공식 안내서의 [HAProxy 편](https://www.keycloak.org/server/haproxy-reencrypt)과 [Traefik 편](https://www.keycloak.org/server/traefik-reencrypt)에 있다.

## 5. 이미지 만들기

소라의 서버는 이제 뜬다. 그런데 컨테이너를 새로 띄울 때마다 다음 줄이 나오고 한참을 기다려야 했다.

```text
Changes detected in configuration. Updating the server image.
```

Keycloak은 뜨기 전에 설정에 맞춰 자기 자신을 다시 짜 맞춘다. PostgreSQL과 이야기하는 부분을 넣을지, 지표를 내보낼지, 어떤 기능과 확장을 켤지를 정해 프로그램에 굳혀 두는 일이다. 이 일을 빌드(`build`)라고 한다. 실습에 쓴 컴퓨터에서는 21초가 걸렸다. 컨테이너는 새로 만들 때마다 처음 상태에서 시작하므로, 그때마다 이 시간을 다시 쓴다. 장애가 나서 새로 띄울 때도 그만큼 늦게 돌아온다.

그래서 빌드를 미리 끝낸 이미지를 만들어 둔다. 공식 안내서의 예를 새싹농장에 맞게 고치면 다음과 같다.

```dockerfile
FROM quay.io/keycloak/keycloak:26.8.4 AS builder
ENV KC_DB=postgres
ENV KC_HEALTH_ENABLED=true
ENV KC_METRICS_ENABLED=true
ENV KC_EVENT_METRICS_USER_ENABLED=true
# 확장이 있으면 빌드보다 먼저 넣는다
# COPY --chown=keycloak:keycloak --chmod=644 saessak-spi.jar /opt/keycloak/providers/
RUN /opt/keycloak/bin/kc.sh build

FROM quay.io/keycloak/keycloak:26.8.4
COPY --from=builder /opt/keycloak/ /opt/keycloak/
ENTRYPOINT ["/opt/keycloak/bin/kc.sh"]
```

`ENV` 네 줄은 DB의 종류를 정하고 상태 확인과 지표를 켠다. 마지막 줄은 로그인 성공과 실패의 횟수까지 지표로 내보내게 한다. 기본으로는 나오지 않으므로, [29장](/study/keycloak/29-events-monitoring)에서 알림을 만들려면 여기서 켜 두어야 한다.

앞 단계에서 빌드하고, 뒤 단계에는 그 결과만 옮겨 담는다. 서버가 읽기만 하는 파일도 이미지에 넣어 두면 모든 서버가 같은 것을 본다. [15장](/study/keycloak/15-password-policy)의 비밀번호 금지 목록이라면 뒤 단계에 `COPY farm-denylist.txt /opt/keycloak/data/password-blacklists/`를 더한다.

이렇게 만든 이미지는 `start --optimized`로 띄운다. 빌드가 이미 끝났으니 다시 살피지 말고 바로 뜨라는 뜻이다. 같은 컴퓨터에서 8~10초 만에 떴다.

```bash
docker build -t saessak-keycloak:26.8.4-1 .
docker run -d --name keycloak -p 8080:8080 -m 2g \
  -e KC_DB_URL=jdbc:postgresql://db.internal:5432/keycloak \
  -e KC_DB_USERNAME=keycloak -e KC_DB_PASSWORD \
  -e KC_HOSTNAME=https://auth.saessak.example \
  -e KC_HTTP_ENABLED=true -e KC_PROXY_HEADERS=xforwarded \
  saessak-keycloak:26.8.4-1 start --optimized
```

`-e KC_DB_PASSWORD`처럼 이름만 적으면 지금 셸에 있는 값을 넘기므로 명령에 비밀번호가 남지 않는다. 메모리 한도(`-m`)는 꼭 적는다. 컨테이너 안의 Keycloak은 한도의 70%까지 힙으로 쓰는데, 한도가 없으면 컴퓨터 전체 메모리를 기준으로 삼는다. [공식 안내서](https://www.keycloak.org/server/containers)는 작은 운영 서버에 2GB를 권한다.

맨 처음 띄울 때만 `KC_BOOTSTRAP_ADMIN_USERNAME`과 `KC_BOOTSTRAP_ADMIN_PASSWORD`도 함께 준다. 이렇게 생긴 관리자는 임시 계정이다. 자기 계정으로 바꾸는 순서는 [4장](/study/keycloak/04-realm-organizations)에 있다.

### 빌드할 때 정하는 것과 띄울 때 정하는 것

Dockerfile에는 DB의 종류만 있고 주소는 없다. `docker run`은 그 반대다. 편한 대로 나눈 것이 아니다. 프로그램의 모양을 바꾸는 옵션은 빌드할 때, 서버를 놓는 자리마다 다른 옵션은 띄울 때 정하게 돼 있다.

![빌드로 만든 이미지 하나를 시험 서버와 운영 서버가 저마다 다른 주소와 DB 설정으로 띄우는 모습](/images/study-keycloak/23-build-run-light.png)
![빌드로 만든 이미지 하나를 시험 서버와 운영 서버가 저마다 다른 주소와 DB 설정으로 띄우는 모습](/images/study-keycloak/23-build-run-dark.png)

이렇게 갈라 두면 시험 서버에서 확인한 이미지를 그대로 운영에 쓸 수 있다. 자리가 바뀌어도 달라지는 것은 환경 변수뿐이다. 자주 쓰는 옵션을 나눠 놓으면 이렇다.

| 정할 것 | 빌드할 때 | 띄울 때 |
|---|---|---|
| DB | `db` | `db-url`, `db-username`, `db-password` |
| 들어오는 길 | `http-relative-path` | `hostname`, `proxy-headers`, `http-enabled` |
| 지켜보기 | `health-enabled`, `metrics-enabled` | `log-level` |
| 기능 | `features`, 확장 jar | 없다 |
| 서버 묶기 | 없다 | `cache-`로 시작하는 옵션 |

어느 쪽인지 헷갈리면 `kc.sh build --help-all`을 본다. 거기에 나오면 빌드할 때 정하는 옵션이다.

둘을 섞으면 두 가지 일이 생긴다. 먼저, 빌드할 때의 옵션을 띄울 때 바꾸려 하면 서버가 거절한다. 지표를 켜지 않고 만든 이미지를 `start --optimized --metrics-enabled=true`로 띄우면 이렇게 나온다.

```text
The following build time options have values that differ from what is persisted - the new values will NOT be used until another build is run: kc.metrics-enabled
```

이미지를 다시 만들라는 말이다. 반대로 `--optimized`를 빼먹으면 1절에서 본 DB 경고 한 줄만 남기고 지나가서 알아채기 어렵다. 서버는 이미지에 굳혀 둔 값을 버리고 지금 받은 설정만으로 다시 빌드한다. 위의 이미지라면 `db`를 다시 적어 주지 않았으므로 `dev-file`로 돌아가고, 상태 확인 주소와 지표도 꺼진다.

26.8에서는 `--optimized`를 붙이는 것이 표준이지만, 이 플래그는 27에서 없어진다고 [예고됐다](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes). 판을 올릴 때 시작 명령을 함께 고친다([30장](/study/keycloak/30-upgrade)).

비밀 값은 이미지에 넣지 않는다. 빌드할 때 준 옵션은 이미지 안에 평문으로 남고, Dockerfile의 `ENV`도 이미지를 받은 사람이면 누구나 볼 수 있다.

### 떠 있는지, 준비됐는지

이미지를 만들며 켠 `KC_HEALTH_ENABLED`와 `KC_METRICS_ENABLED`는 포트 9000을 연다. 사용자가 쓰는 포트와 따로 둔 이 포트를 **관리 포트**(management port)라고 한다. 로드밸런서와 감시 도구가 여기로 묻는다. 지표는 `/metrics`에 나오고 읽는 법은 29장에 있다. 지금은 상태를 묻는 주소 둘을 구별해 두자.

`/health/live`는 서버가 살아 있는지를 답한다. 실패하면 서버를 다시 시작해야 한다. `/health/ready`는 지금 요청을 받을 수 있는지를 답한다. 실패하면 요청을 보내지 말고 기다려야 한다. 둘 다 괜찮으면 200, 아니면 503을 돌려주고, `ready`는 무엇을 확인했는지도 알려 준다.

```json
{
    "status": "UP",
    "checks": [
        { "name": "Graceful Shutdown", "status": "UP" },
        { "name": "Keycloak Initialized", "status": "UP" },
        { "name": "Keycloak database connections async health check", "status": "UP" }
    ]
}
```

이 가운데 DB 연결은 지표를 함께 켰을 때만 확인한다. 이미지에서 둘을 나란히 켠 까닭이다.

`live`와 `ready`를 섞어 쓰면 장애를 키운다. DB가 잠깐 끊기면 `ready`는 503으로 바뀌지만 `live`는 그대로다. 이때 `ready`를 보고 서버를 다시 시작하면 DB는 돌아오지 않고 뜨는 시간만 더 든다. 다시 시작할지는 `live`로, 요청을 보낼지는 `ready`로 정한다.

서버가 막 떴을 때도 `ready`를 봐야 한다. 로그에 `started in`이 찍혔다고 준비가 끝난 것이 아니다. 빈 DB에 처음 붙였을 때는 그 뒤로도 테이블을 만드느라 15초쯤 `Keycloak Initialized`가 `DOWN`이었다. 포트는 이미 열려 있어서, 그사이에 들어온 요청은 503과 함께 `Bootstrap in progress. Retry in 12 seconds.` 같은 답을 받는다. 포트가 열렸는지만 보는 로드밸런서는 이런 서버로 사람을 보낸다.

로드밸런서가 볼 주소를 찾다 보면 `/lb-check`라는 이름도 나온다. 사용자가 쓰는 포트에 있어 편해 보이지만 기본 설정에서는 404다. 클러스터 여럿을 함께 돌리는 구성에서만 생기는 주소라서([24장](/study/keycloak/24-clustering) 5절), 지금은 9000의 `/health/ready`를 본다.

사용자 포트를 HTTPS로 열면 관리 포트도 따라서 HTTPS가 된다. 묻는 쪽이 HTTP만 쓴다면 `--http-management-scheme=http`로 관리 포트만 되돌린다. 컨테이너 이미지에는 `curl`이 없으므로 상태는 컨테이너 밖에서 부른다([공식 안내서](https://www.keycloak.org/observability/health)).

## 6. 띄우기 전 점검표

사용자를 받기 전에 지금까지 정한 것을 한 번에 확인한다. 설정 파일을 다시 읽는 것으로는 모자란다. 밖에서 실제로 불러 봐야 프록시까지 거친 결과를 알 수 있다.

회사 밖의 망에서는 세 가지를 본다.

1. `/realms/saessak/.well-known/openid-configuration`의 `issuer`가 모든 API 설정의 발급자와 글자까지 같다.
2. `/admin/`과 `/realms/master/`는 거절되고, 포트 9000은 연결조차 되지 않는다.
3. 민지로 로그인해 계정 콘솔까지 열린다. 여기서 403이 나오면 `proxy-headers`를 본다.

서버 쪽에서는 네 가지를 본다.

1. `show-config`의 첫 줄이 `Current Mode: production`이고, `kc.db`가 `postgres (Persisted)`다.
2. 시작 로그에 `Likely misconfiguration detected`가 없다.
3. 방금 한 로그인의 이벤트에 프록시가 아니라 내 IP가 남았다.
4. 로드밸런서가 `/health/ready`를 보고 있다. 서버를 멈춰 실제로 빠지는지 확인한다.

사람과 자료도 챙긴다.

1. 임시 관리자를 지웠고, 관리자마다 자기 계정에 두 번째 인증을 걸었다([16장](/study/keycloak/16-mfa-passkey)).
2. DB 백업이 돌고 있고, 한 번은 되살려 봤다([28장](/study/keycloak/28-backup-restore)).
3. 이미지와 저장소에 비밀번호나 인증서의 개인 키가 없다.

여기까지 마치면 서버 하나는 제대로 선 것이다. 남은 걱정은 그 하나가 멈추는 순간이다.

::: tip 핵심 정리
- 운영 모드는 인증서나 HTTP 허용, DB, 밖에서 부르는 주소를 직접 정하라고 요구한다.
- 같은 옵션은 명령줄, 환경 변수, 파일의 순서로 이긴다. 지금 값과 온 곳은 `show-config`로 본다.
- `--hostname`의 주소가 토큰의 `iss`가 된다. API 설정과 한 글자라도 다르면 모든 요청이 401이다. 전체 주소로 적고, 서비스를 연 뒤에는 바꾸지 않는다.
- 프록시가 TLS를 풀면 `--proxy-headers`가 필요하다. 빼먹으면 계정 콘솔이 `Invalid origin`으로 막히고 이벤트의 IP가 프록시의 것이 된다.
- `/admin/`과 `/realms/master/`는 안에서만 열고, 관리 포트 9000은 밖에 열지 않는다.
- 프로그램의 모양은 빌드할 때, 자리마다 다른 값은 띄울 때 정한다. 로드밸런서는 `/health/ready`를 본다.
:::

::: details 확인 문제
1. 로그인은 잘 되는데 새싹농장의 모든 API가 갑자기 401을 돌려준다. 어제 소라가 Keycloak을 새 서버로 옮겼다고 한다. 무엇을 어떤 순서로 확인하겠는가?
2. 시험 서버에서 잘 돌던 이미지를 운영에 띄우려 한다. 운영에서는 DB 주소가 다르고, 지표도 새로 켜고 싶다. 이미지를 다시 만들어야 하는가?
3. Keycloak 앞에 로드밸런서를 새로 두면서 "8080 포트가 열려 있으면 정상"으로 판단하게 했다. 평소에는 문제가 없었다. 언제 사용자가 오류를 보게 되는가?

**답 가이드**
1. 토큰을 하나 풀어 `iss`를 보거나 `/.well-known/openid-configuration`의 `issuer`를 읽는다. 그 값을 API 설정의 발급자와 글자 그대로 견준다. 다르다면 `show-config`로 `kc.hostname`이 어디서 온 값인지 찾는다. 옮기면서 환경 변수나 파일이 바뀌었을 가능성이 크다. 주소가 같다면 401 응답의 `WWW-Authenticate`에 적힌 까닭을 다시 읽는다. `iss`가 아니라 서명이나 `aud`가 걸린 것일 수 있다.
2. DB 주소는 띄울 때 정하는 옵션이므로 환경 변수만 바꾸면 된다. 지표는 빌드할 때 정하는 옵션이라 이미지를 다시 만들어야 한다. `start --optimized`에 `--metrics-enabled=true`를 붙이면 서버가 뜨지 않는다.
3. 서버가 막 떴을 때다. 포트는 먼저 열리지만 DB를 준비하는 동안의 요청에는 503이 나간다. DB와 연결이 끊긴 서버에도 계속 요청을 보내게 된다. 관리 포트의 `/health/ready`를 보게 고친다.
:::

## 다음 챕터

[24장](/study/keycloak/24-clustering)에서는 이 서버를 두 대로 늘리고, 한 대를 일부러 죽여 로그인이 이어지는지 확인한다.
