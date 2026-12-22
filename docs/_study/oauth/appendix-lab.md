---
title: "실습 환경"
description: "본문의 요청과 응답을 직접 돌려 볼 수 있는 Keycloak 환경을 내려받아 띄우고, 가상의 서비스 새싹농장을 만드는 방법."
date: 2026-12-22
tags: [OAuth, Keycloak, 실습]
prev: /study/oauth/29-capstone
next: /study/oauth/appendix-glossary
---

# 실습 환경

본문에 실린 요청과 응답은 예시 값이라고 적은 것을 빼면 대부분 이 환경에서 돌려 얻은 것이다. 파일 세 개를 내려받으면 내 컴퓨터에서 같은 결과를 볼 수 있다. 준비물은 Docker와 Python 3.9 이상이고, Python 패키지는 따로 깔지 않아도 된다. 명령은 맥과 리눅스의 셸에 맞춰 적었으니 윈도우라면 WSL에서 친다.

## 1. 띄우기

빈 폴더를 하나 만들고 파일을 내려받는다.

```bash
mkdir auth-lab && cd auth-lab
curl -O https://hobeen-kim.github.io/files/auth-lab/compose.yaml
curl -O https://hobeen-kim.github.io/files/auth-lab/realm.py
curl -O https://hobeen-kim.github.io/files/auth-lab/login.py
docker compose up -d
docker compose logs -f keycloak
```

로그에 `Listening on: http://0.0.0.0:8080`이 나오면 준비가 끝난 것이다. `Ctrl+C`로 로그 보기를 멈추고 새싹농장을 만든다.

```bash
python3 realm.py saessak
```

이제 인가 서버가 `http://localhost:8180`에서 돈다. 관리 콘솔의 계정은 `admin`, 비밀번호도 `admin`이다. 띄운 것은 셋이다.

| 무엇 | 주소 | 쓰임 |
|---|---|---|
| Keycloak 26.8.4 | `http://localhost:8180` | 인가 서버와 관리 콘솔 |
| Mailpit | `http://localhost:8025` | Keycloak이 보낸 메일 보기 |
| PostgreSQL 18 | 밖에서 접속하지 않는다 | Keycloak의 데이터베이스 |

Keycloak이 메일을 보내면 실제로 발송되지 않고 Mailpit에 쌓인다. 비밀번호 찾기나 이메일 확인을 실험할 때 여기서 메일을 열어 본다.

비밀번호가 모두 뻔하고 HTTPS도 쓰지 않는 연습용이다. 내 컴퓨터 밖에서는 접속할 수 없게 묶어 두었지만, 이 설정을 그대로 서버에 올리면 안 된다.

## 2. 만들어진 것

`realm.py`는 가상의 서비스 "새싹농장"에 필요한 사용자, 앱, 스코프를 한 번에 만든다. 이 묶음을 Keycloak에서는 Realm이라고 부르고, 이름은 `saessak`이다.

사용자는 셋이고 비밀번호는 모두 `1234`다.

| 사용자 | 이름 | 역할 |
|---|---|---|
| `minji` | 민지 | 농장주 |
| `junho` | 준호 | 작업자 |
| `sora` | 소라 | 새싹농장 회사의 운영 담당 |

등록된 앱은 여섯이다. 앱마다 성격이 달라서, 장마다 알맞은 것을 골라 쓴다.

| 앱 | 무엇 | 시크릿 |
|---|---|---|
| `farm-web` | 서버에서 도는 웹 앱 | `farm-web-secret` |
| `farm-app` | 휴대폰 앱 | 없음(PKCE 필수) |
| `farm-api` | 토큰을 받는 API | `farm-api-secret` |
| `field-batch` | 새벽에 도는 배치 | `field-batch-secret` |
| `tractor-terminal` | 키보드가 없는 단말기 | 없음 |
| `harvest-diary` | 다른 회사가 만든 수확일지 | `harvest-diary-secret` |

스코프는 밭 정보를 보는 `fields.read`, 밭 정보를 고치는 `fields.write`, 작업 기록을 보는 `worklog.read` 셋이다. 수확일지는 다른 회사의 앱이라 `fields.write`를 받을 수 없게 해 두었다.

## 3. 로그인을 한 단계씩 보기

`login.py`는 브라우저가 하는 일을 대신하며 오간 HTTP를 그대로 보여 준다.

```bash
python3 login.py saessak harvest-diary minji --scope "worklog.read" --decode
```

민지가 수확일지에 작업 기록을 보여 주기로 하고 토큰이 나올 때까지의 요청과 응답이 차례로 나온다. `--decode`를 붙이면 받은 토큰을 풀어 함께 보여 준다. 자주 쓰는 옵션은 다음과 같다.

| 옵션 | 하는 일 |
|---|---|
| `--scope "…"` | 요청할 스코프를 정한다. 기본값은 `openid`다 |
| `--decode` | 토큰을 풀어 헤더와 내용을 보여 준다 |
| `--quiet` | HTTP를 숨기고 토큰 응답만 JSON으로 낸다 |
| `--stop-at-code` | 코드를 토큰으로 바꾸지 않고 멈춘다. 코드와 `code_verifier`를 보여 준다 |
| `--no-pkce` | PKCE 없이 요청한다. 거절되는 모습을 볼 때 쓴다 |
| `--param 이름=값` | 인가 요청에 파라미터를 더한다. 여러 번 쓸 수 있다 |

받은 토큰을 다른 명령에 이어 쓰려면 `--quiet`를 쓴다.

```bash
TOKEN=$(python3 login.py saessak farm-web minji --scope "openid fields.read" --quiet \
  | python3 -c "import json, sys; print(json.load(sys.stdin)['access_token'])")
curl -s http://localhost:8180/realms/saessak/protocol/openid-connect/userinfo \
  -H "Authorization: Bearer $TOKEN"
```

## 4. 처음으로 되돌리기

설정을 이것저것 바꾸다 꼬이면 `realm.py`를 다시 돌린다. 있던 Realm을 지우고 처음 모습으로 만든다. 이때 사용자도 새로 만들어지므로, 토큰에서 사용자를 가리키는 번호인 `sub`도 새로 정해진다. 본문의 장마다 민지의 `sub`가 다르게 보이는 것은 그 사이에 실습 환경을 다시 만들었기 때문이다. 다른 이름을 주면 Realm이 하나 더 생기므로, 원래 것을 두고 따로 실험할 수도 있다.

```bash
python3 realm.py saessak           # 처음 모습으로
python3 realm.py saessak-test      # 실험용을 하나 더
python3 realm.py saessak-test --delete
```

모두 치우려면 다음과 같이 한다. `-v`를 빼면 데이터는 남고 컨테이너만 사라진다.

```bash
docker compose down -v
```

## 5. 잘 안 될 때

8180이나 8025, 서버의 상태를 보여 주는 9180 포트를 다른 프로그램이 쓰고 있으면 컨테이너가 뜨지 않는다. `compose.yaml`의 `ports`에서 그 숫자를 바꾸면 되고, 8180을 바꿨다면 두 스크립트에도 새 주소를 알려 준다. 8280으로 바꿨을 때의 예는 다음과 같다.

```bash
KC_BASE=http://localhost:8280 python3 realm.py saessak
python3 login.py saessak farm-web minji --base http://localhost:8280
```

메모리가 모자라면 Keycloak이 뜨는 도중에 꺼지고, `docker compose ps -a`에 `Exited (137)`로 나온다. Docker에 준 메모리가 2GB라면 3GB 이상으로 늘리고 `docker compose up -d`로 다시 띄운다.

`realm.py`가 `Connection refused`나 `Connection reset by peer` 같은 연결 오류로 끝나면 Keycloak이 아직 준비되지 않은 것이다. 로그에 `Listening on`이 나온 뒤에 다시 돌린다.
