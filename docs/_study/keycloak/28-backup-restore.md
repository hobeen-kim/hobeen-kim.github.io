---
title: "백업과 복구"
description: "DB를 백업해 되살리는 순서와, Realm을 파일로 들여오다가 사용자를 모두 지우는 사고를 피하는 법, 되살린 뒤 확인할 것을 다룬다."
date: 2026-12-22
tags: [Keycloak, 백업, 복구, PostgreSQL]
prev: /study/keycloak/27-admin-api
next: /study/keycloak/29-events-monitoring
---

# 백업과 복구

::: info 학습 목표
- 잃으면 곤란한 것이 어디에 저장되는지 구분하고, 저마다 맞는 보관 방법을 고를 수 있다.
- `kc.sh import`가 지금 있는 Realm에 무슨 일을 하는지 예측하고, 안전한 명령을 고를 수 있다.
- 개발에서 만든 Realm을 서명 키와 시크릿 없이 운영으로 옮길 수 있다.
- DB 백업으로 되살린 서버와 내보낸 파일로 되살린 서버의 차이를 설명할 수 있다.
- 되살린 서버를 다시 열기 전에 확인할 것을 순서대로 정할 수 있다.
:::

::: tip 시작하기 전에
사용자와 세션이 어느 테이블에 있는지는 [26장](/study/keycloak/26-database-performance)에, 설정을 코드로 적는 법은 [27장](/study/keycloak/27-admin-api)에 있다.
:::

목요일 오후 다섯 시, 소라가 시험용 Realm을 지우려다 운영의 `saessak`을 지웠다. 콘솔 창 둘을 띄워 놓고 하나를 착각한 것이다. 새싹농장의 로그인이 모두 멈췄다.

대책을 묻자 답이 둘 나왔다. 한 사람은 매일 새벽에 떠 두는 DB 덤프(DB의 내용을 통째로 적은 파일)가 있다고 하고, 다른 사람은 어제 Realm을 JSON으로 내보내 둔 것이 있다고 한다. 둘 다 백업처럼 들리지만, 어느 것으로 되살리느냐에 따라 내일 아침 고객센터에 걸려 올 전화의 수가 달라진다.

## 1. 무엇을 잃으면 곤란한가

백업을 이야기하기 전에, 잃은 것을 다시 만들 수 있는지부터 따져 본다. 클라이언트와 역할과 로그인 흐름은 다시 만들 수 있다. 27장의 코드가 있으면 몇 분이고, 없어도 며칠 고생하면 된다.

사용자는 그렇지 않다. Keycloak에는 비밀번호가 해시로만 있어서, 잃고 나면 원래 비밀번호를 아는 곳이 없다. 사용자 ID도 문제다. 새싹농장 DB는 밭의 주인을 토큰의 `sub`, 곧 이 ID로 적어 두었다. 민지가 같은 아이디로 다시 가입해도 ID는 새로 붙고, 민지는 자기 밭을 볼 수 없게 된다.

서명 키는 성격이 다르다. 잃어버리면 이미 나간 토큰이 모두 거절되지만, 새 키를 만들고 다시 로그인하면 수습된다. 정작 무서운 것은 이 키가 남의 손에 들어가는 일이다. 그 사람은 `saessak`의 이름으로 토큰을 찍어 낼 수 있다. 그러니 백업에 키가 들어 있다면, 그 백업도 키만큼 지켜야 한다.

| 무엇 | 어디에 있나 | 잃으면 |
|---|---|---|
| 사용자와 비밀번호 | DB | 다시 만들 수 없다 |
| 클라이언트, 역할, 흐름 | DB | 코드가 있으면 다시 만든다 |
| 서명 키 | DB | 나간 토큰이 모두 거절된다 |
| 세션 | DB | 모두 다시 로그인한다 |
| 이벤트(저장을 켰다면) | DB | 감사 기록이 끊긴다 |
| 확장과 테마 | 이미지 | 기능과 화면이 빠진다 |
| 서버 옵션, 인증서 | 배포 저장소 | 서버를 띄우지 못한다 |

앞의 다섯은 모두 DB 한 곳에 있고, 뒤의 둘은 DB에 없다. [23장](/study/keycloak/23-production-config)에서 만든 이미지와 [25장](/study/keycloak/25-kubernetes-operator)의 저장소가 뒤의 둘을 맡는다. 앞의 다섯을 맡길 방법은 넷인데, 담는 범위가 저마다 다르다.

![DB에 든 설정과 사용자와 세션을 DB 백업은 모두, Realm 내보내기는 세션을 빼고, Partial export와 Terraform은 설정만 담는 구조](/images/study-keycloak/28-what-where-light.png)
![DB에 든 설정과 사용자와 세션을 DB 백업은 모두, Realm 내보내기는 세션을 빼고, Partial export와 Terraform은 설정만 담는 구조](/images/study-keycloak/28-what-where-dark.png)

DB의 칸을 모두 덮는 막대는 DB 백업 하나다. 그래서 백업은 DB로 한다. 나머지 셋은 저마다 쓸모가 따로 있고, 그 쓸모를 백업과 헷갈릴 때 사고가 난다. 그림의 `Realm 내보내기`와 `Partial export`는 둘 다 Realm을 JSON 파일로 적어 낸다. 앞의 것은 서버에서 치는 `kc.sh export`이고 뒤의 것은 관리 콘솔의 단추다. 이 둘은 3절에서, Terraform과 나눠 쓰는 법은 4절에서 본다.

## 2. 데이터베이스 백업

PostgreSQL이라면 `pg_dump`가 가장 손쉽다. DB의 내용을 파일 하나로 적어 내는 명령이다. 실습 서버의 DB를 떠 보자.

```bash
docker compose exec -T db pg_dump -U keycloak -Fc keycloak > keycloak.dump
```

`-Fc`는 압축된 형식으로 적으라는 뜻이고, 되살릴 때 쓸 `pg_restore`가 이 형식을 읽는다. `-T`는 터미널을 붙이지 말라는 뜻인데, 빼먹으면 파일에 엉뚱한 글자가 섞여 못 쓰게 될 수 있다. 여럿이 함께 쓰던 28MB짜리 실습 DB는 5초 만에 1.3MB 파일이 됐고, 테이블 101개가 세션과 이벤트까지 모두 들어 있었다.

이 명령은 Keycloak을 켠 채로 돌려도 된다. `pg_dump`는 시작한 순간의 모습을 끝까지 보고 적으므로([PostgreSQL 문서](https://www.postgresql.org/docs/18/app-pgdump.html)), 도중에 누가 가입해도 파일의 앞뒤가 어긋나지 않는다. 관리형 DB를 쓴다면 자동 백업을 켜는 것이 이 일을 대신한다. 쿠버네티스에서 PostgreSQL을 직접 돌린다면 [공식 안내서](https://www.keycloak.org/high-availability/single-cluster/deploy-cnpg-recovery)의 구성을 따른다.

되살릴 때는 지금 쓰는 DB에 덮지 않는다. 새 DB를 만들어 거기에 되살리고, Keycloak의 `--db-url`을 새 DB로 바꾼다.

```bash
docker compose exec -T db createdb -U keycloak keycloak_restored
docker compose exec -T db pg_restore -U keycloak -d keycloak_restored < keycloak.dump
```

망가진 DB를 그대로 남겨 두면 되살리기가 잘못돼도 처음으로 돌아올 수 있고, 백업 뒤에 들어온 자료를 나중에 거기서 찾을 수도 있다.

실습 DB를 떠서 이렇게 새 DB에 되살려 보니 13초가 걸렸고, 테이블 101개가 모두 돌아왔다. 운영의 덤프는 훨씬 크니 걸리는 시간도 다르다. 급한 날 처음 쳐 보는 일이 없도록 시험용 DB에서 미리 해 보고 시간을 적어 둔다. 옵션은 [PostgreSQL 문서](https://www.postgresql.org/docs/18/app-pgrestore.html)에 있다.

### 파일을 어디에 두나

덤프에는 비밀번호 해시와 서명 개인 키, 클라이언트 시크릿이 들어 있다. OTP의 비밀 값은 해시로 바꿀 수가 없어서 원래 값 그대로 들어 있다([7장](/study/keycloak/07-users-credentials)). 그러니 암호화해서 보관하고, 볼 수 있는 사람을 운영 DB만큼 좁힌다.

두는 곳은 운영 서버와 떨어져 있어야 한다. 같은 서버나 같은 클라우드 계정에 두면, 서버를 날리거나 계정을 빼앗긴 날 백업도 함께 사라진다.

파일 이름에는 날짜와 함께 Keycloak의 판을 적어 둔다. 되살린 DB에는 덤프를 뜰 때와 같은 판의 이미지를 붙여야 하기 때문이다. 새 판을 붙이면 뜨면서 테이블을 고치고, 그러면 옛 판으로 돌아갈 수 없다([30장](/study/keycloak/30-upgrade) 5절).

## 3. Realm을 파일로 내보내고 들여오기

Keycloak에도 Realm을 JSON으로 적어 내는 명령이 있다. 이름이 `export`와 `import`라서 백업과 복구로 읽히기 쉽다. 하지만 공식 문서는 첫머리에서 [백업으로 쓰기에는 한계가 있다](https://www.keycloak.org/server/importExport)고 밝힌다. 어떤 한계인지 하나씩 만나 보자.

### 내보내기

이번에는 서버를 멈추고 시작한다. 여러 대라면 모두 멈춘다. `pg_dump`와 달리 이 명령은 한순간의 모습을 붙잡아 두지 않는다. 켜 둔 채로 돌리면 설정을 적고 나서 사용자를 적는 사이에 바뀐 것이 섞여, 앞뒤가 맞지 않는 파일이 나올 수 있다.

```bash
mkdir -p backup
docker compose stop keycloak
docker compose run --rm -v "$PWD/backup:/backup" keycloak \
  export --dir /backup --realm saessak
docker compose start keycloak
```

`export`는 이미지 안의 `kc.sh`에 붙이는 명령이고, DB 옵션은 서버를 띄울 때와 똑같이 준다. 여기서는 compose 파일의 환경 변수가 그 일을 한다. 컨테이너 안의 Keycloak은 UID 1000인 사용자로 돌기 때문에, 리눅스라면 그 사용자가 `backup` 폴더에 쓸 수 있어야 한다.

끝나는 데 1분쯤 걸린다. 서버를 띄울 때와 같은 준비를 마친 다음에 파일을 적기 때문이다. 로그에 이런 줄이 나오면 된 것이다.

```text
Realm 'saessak' - data exported
Users 0 - 3 exported
KC-SERVICES0035: Export finished successfully
```

폴더에는 `saessak-realm.json`과 `saessak-users-0.json`이 생겼다. 앞의 것이 설정이고 뒤의 것이 사용자다. 사용자는 기본으로 50명마다 파일을 나눠 담는다. 들여올 때 이 이름을 보고 찾으므로 파일 이름은 바꾸지 않는다.

인터넷에는 서버가 도는 컨테이너에 `exec`로 들어가 돌리는 예가 많은데, 공식 문서는 말린다. 같은 자리에서 돌리면 포트가 부딪칠 수 있고, 옵션이 조금만 달라도 서버 이미지가 다시 만들어져 다음 시작이 달라진다.

### 파일에 든 것과 빠진 것

`saessak-realm.json`은 2,473줄이다. 훑어보다 보면 손이 멈추는 줄이 있다. 긴 값은 줄였다.

```json
{ "name": "rsa-generated", "config": { "privateKey": ["MIIEowIBAAKCAQEAtqr5RfFk…"] } }

{ "clientId": "farm-web", "secret": "farm-web-secret" }
```

토큰에 서명하는 개인 키와 클라이언트 시크릿이 원래 값 그대로 적혀 있다. 사용자 파일에는 비밀번호 해시가 있다. 설정 파일처럼 생겼지만 덤프만큼 위험한 파일이라, Git에 올리면 안 된다. 이미 새어 나갔다면 파일에 든 키를 새것으로 바꾸고 옛 키를 끈다. 액세스 토큰에 서명하는 키만으로는 모자라고, 리프레시 토큰에 서명하는 `hmac-generated` 키까지 바꿔야 한다([10장](/study/keycloak/10-sessions-tokens) 6절). 클라이언트 시크릿도 모두 바꾼다.

정작 있어야 할 것 같은데 빠진 것도 있다. 세션, 사용자와 관리자의 이벤트, 폐기한 토큰, Workflows의 예약 상태는 담기지 않는다. 이 차이가 5절에서 드러난다. [11장](/study/keycloak/11-authorization-services)의 Authorization Services를 쓴다면 사용자끼리 나눠 준 허락과 자원의 ID도 [빠진다](https://github.com/keycloak/keycloak/blob/26.8.4/server-spi-private/src/main/java/org/keycloak/models/utils/ModelToRepresentation.java).

콘솔의 `Realm settings`에도 `Partial export`라는 메뉴가 있다. 서버를 켠 채로 쓸 수 있어 편하지만, 시크릿과 개인 키는 가려지고 사용자는 담기지 않는다. 두 서버의 설정을 견줄 때는 쓸 만해도 되살리는 데는 쓰지 못한다.

### 들여오기는 덮어쓰지 않게부터

이제 가장 조심할 명령이다. 들여올 때는 언제나 `--override false`를 붙이는 것에서 시작한다.

```bash
kc.sh import --dir /backup --override false
```

실습 환경에서는 앞의 `docker compose run` 뒤에 `export` 대신 이 `import`를 적으면 된다. 같은 이름의 Realm이 없으면 만들고, 있으면 건드리지 않는다. `saessak`이 있는 서버에서 돌리니 이런 줄을 남기고 그냥 끝났다.

```text
Realm 'saessak' already exists. Import skipped
```

::: warning 옵션을 빼면 있던 Realm을 지운다
`--override`의 기본값은 `true`다. 같은 이름의 Realm이 있으면 통째로 지우고 파일의 내용으로 다시 만든다. 정말 지울지 묻지도 않는다.

시험 서버에서 사용자 파일을 빼고 옵션 없이 들여와 봤다. 로그의 마지막은 성공이었고, 세 명이던 사용자는 0명이 됐다.

```text
Realm 'saessak' already exists. Removing it before import
Realm 'saessak' imported
KC-SERVICES0032: Import finished successfully
```

개발 서버에서 사용자를 빼고(`--users skip`) 내보낸 파일을 운영에 이렇게 들여오면 운영의 회원이 모두 사라진다. 꼭 덮어써야 한다면 서버를 모두 멈추고, 방금 뜬 DB 백업이 손에 있을 때만 한다.
:::

서버를 모두 멈추라는 데는 까닭이 있다. `import`는 DB에만 적고, 떠 있는 서버들에게는 알리지 않는다. 멈추지 않고 돌리면 서버들은 메모리에 든 옛 Realm을 계속 내준다.

### 하나만 되살리고 싶을 때

클라이언트 하나를 잘못 지웠다고 Realm을 통째로 들여올 일은 아니다. 27장의 코드가 있으면 `terraform apply`로 끝난다. 코드가 없으면 `Realm settings`의 `Action`에서 `Partial import`를 고른다.

![Realm settings 화면의 Action 메뉴에 Partial import와 Partial export가 나온 모습](/images/study-keycloak/28-partial-menu-light.png)
![Realm settings 화면의 Action 메뉴에 Partial import와 Partial export가 나온 모습](/images/study-keycloak/28-partial-menu-dark.png)

맨 아래의 `Delete`가 다섯 시에 소라가 누른 단추다. 그 두 칸 위의 `Partial import`에 `kc.sh export`로 만든 파일을 올리면, 그 안에서 무엇을 들여올지 고를 수 있다. 이미 있는 것을 만났을 때는 `Skip`을 고른다. 실습에서는 `harvest-diary`를 지운 다음, 콘솔 대신 같은 일을 하는 Admin API(`partialImport`)로 하나만 되살렸다. 시크릿까지 그대로 돌아와 수확일지에 다시 로그인됐다. 다만 내부 ID는 새로 붙었으므로, ID를 적어 둔 스크립트나 Terraform 상태 파일은 고쳐야 한다. 파일이 없고 덤프만 있다면 시험 서버에 되살린 다음 거기서 내보내 얻는다.

## 4. 개발에서 운영으로 옮기기

개발 서버에서 공들여 만든 `saessak` Realm을 운영으로 옮길 때가 됐다. 내보내고 들여오면 될 것 같은데, 3절을 지나온 눈으로 보면 이 방법은 두 번째부터 쓸 수 없다. 들여오기는 통째로 바꾸거나 아무것도 하지 않거나 둘 중 하나다. 운영에 회원이 쌓이기 시작한 뒤로는 앞의 것은 사고이고 뒤의 것은 헛수고다.

그래서 길을 둘로 나눈다. 빈 운영 서버를 처음 채울 때만 파일로 옮기고, 그 뒤로 되풀이해서 옮기는 것은 Terraform에 맡긴다.

![처음 한 번은 개발의 Realm을 파일로 내보내 손질한 뒤 운영에 들여오고, 그 뒤로는 코드 하나를 개발과 운영에 적용하는 두 길](/images/study-keycloak/28-two-roads-light.png)
![처음 한 번은 개발의 Realm을 파일로 내보내 손질한 뒤 운영에 들여오고, 그 뒤로는 코드 하나를 개발과 운영에 적용하는 두 길](/images/study-keycloak/28-two-roads-dark.png)

### 처음 한 번: 손질해서 들여오기

내보낸 파일을 그대로 들여오면 안 된다. 개발의 서명 키가 함께 가기 때문이다. 그러면 개발 서버를 만질 수 있는 사람은 누구나 운영에서 통하는 토큰을 만들 수 있다. 시크릿과 주소도 개발의 것이고, 시험 사용자까지 섞여 있다. 그래서 3절처럼 내보낸 파일을 하나씩 손질한다. 먼저 설정 파일이다.

```bash
mkdir -p prod
jq '
  del(.components["org.keycloak.keys.KeyProvider"])
  | (.clients[] | select(.clientId == "farm-web")) |= (
      .secret = "${FARM_WEB_SECRET}"
      | .redirectUris = ["${FARM_WEB_URL}/login/oauth2/code/keycloak"])
' backup/saessak-realm.json > prod/saessak-realm.json
```

키를 뺀 자리는 비워 두면 된다. 들여올 때 키가 없으면 Keycloak이 새로 만든다. 실습에서도 새 서버의 키 번호(`kid`)가 개발과 다르게 나왔다. `${…}`는 들여오는 순간 같은 이름의 환경 변수로 채워지는 빈자리다. 나머지 클라이언트의 시크릿과 메일 서버의 비밀번호, 소셜 로그인의 시크릿도 같은 방법으로 비운다. 빠뜨린 것은 이렇게 찾는다.

```bash
jq -r 'paths(strings) as $p
  | select($p | any(tostring
      | test("^(secret|clientSecret|password|privateKey|bindCredential)$")))
  | [($p | map(tostring) | join(".")), getpath($p)] | @tsv' prod/saessak-realm.json
```

```text
clients.4.secret	farm-api-secret
clients.6.secret	${FARM_WEB_SECRET}
clients.7.secret	field-batch-secret
clients.8.secret	harvest-diary-secret
```

아직 셋이 남았다. 값이 모두 `${`로 시작하면 비밀은 남아 있지 않다.

다음은 사용자 파일이다. 시험 사용자는 빼고 서비스 계정만 남긴다.

```bash
for f in backup/saessak-users-*.json; do
  jq '.users |= map(select(.serviceAccountClientId))' "$f" > "prod/$(basename "$f")"
done
```

내보낼 때 `--users skip`으로 사용자를 통째로 빼면 더 간단해 보인다. 하지만 서비스 계정에 준 역할은 클라이언트가 아니라 그 계정에 붙어 있어서 함께 빠진다. 시험 서버에서 그렇게 옮겨 보니 들여올 때는 아무 말이 없다가, 6장에서 `view-users`를 받은 밭 통계 배치가 Admin API를 부르자 403이 왔다. 서비스 계정을 남긴 파일로 옮겼을 때는 바로 200이었다.

이렇게 손질한 파일은 Git에 올려도 되고, 25장의 `KeycloakRealmImport`에 옮겨 적어도 된다. 다만 Terraform 코드에 이미 적은 앱은 파일에서 뺀다. 같은 앱이 두 곳에 있으면 나중에 어긋난다. 들여오는 일은 서버를 처음 띄울 때 함께 시킨다. 파일을 이미지의 `/opt/keycloak/data/import` 폴더에 두고 `--import-realm`을 붙인다.

```bash
export FARM_WEB_SECRET=… FARM_WEB_URL=https://farm.saessak.example
kc.sh start --optimized --import-realm
```

```text
KC-SERVICES0050: Initializing master realm
Realm 'saessak' imported
KC-SERVICES0077: Created temporary admin user with username admin
```

이 옵션은 같은 이름의 Realm이 있으면 언제나 건너뛴다. 다음에 서버를 다시 띄울 때 그대로 남아 있어도 해가 없다. 빈 서버를 채우는 데는 `kc.sh import`보다 이쪽이 낫다.

::: warning 빈 DB에 kc.sh import부터 돌리면 관리자가 없다
`master` Realm은 빈 DB에 처음 닿는 명령이 만든다. 첫 관리자의 이름과 비밀번호(`KC_BOOTSTRAP_ADMIN_USERNAME`, `KC_BOOTSTRAP_ADMIN_PASSWORD`)도 그 순간에만 쓰인다. 두 값을 주지 않고 `kc.sh import`부터 돌렸더니 `master`는 생겼지만 관리자가 없었다. 그다음 `start`에 값을 줘도 만들어지지 않아서, 관리자로 토큰을 받으려 하면 `Invalid user credentials`만 돌아왔다. 이미 이렇게 됐다면 서버를 멈추고 `kc.sh bootstrap-admin user`로 만든다.
:::

### 그 뒤로: 코드를 두 곳에

운영이 문을 연 뒤에는 27장의 코드가 옮기는 일을 맡는다. 파일로 넣은 클라이언트는 운영에 이미 있으므로 27장 5절의 `import` 블록으로 한 번 들여온다. 환경마다 다른 값만 변수로 뺀다.

```hcl
variable "farm_web_url" {
  type = string
}

resource "keycloak_openid_client" "farm_web" {
  # …
  valid_redirect_uris = ["${var.farm_web_url}/login/oauth2/code/keycloak"]
}
```

```bash
terraform plan -var farm_web_url=https://farm.saessak.example
```

```text
      ~ valid_redirect_uris = [
          - "http://localhost:8090/*",
          + "https://farm.saessak.example/login/oauth2/code/keycloak",
        ]
```

개발에서 적용해 보고, 같은 코드에 운영의 값을 넣어 plan을 읽은 다음 적용한다. 바뀐 칸만 고치므로 운영의 회원은 건드리지 않는다. 상태 파일에는 그 서버의 내부 ID가 적혀 있으므로 환경마다 따로 둔다.

## 5. 되살려 보기

목요일 오후 다섯 시로 돌아간다. DB 덤프와 내보낸 JSON 가운데 무엇을 고를까? 시험 서버에서 두 방법을 모두 해 봤다. 민지로 로그인해 토큰을 받아 두고 서버를 멈춘 다음, 한 번은 그 순간의 DB를 통째로, 한 번은 내보낸 파일로 되살려 그 토큰을 내 봤다.

| 되살린 뒤 본 것 | DB로 | 내보낸 파일로 |
|---|---|---|
| 서명 키(`kid`) | 같다 | 같다 |
| 사용자 ID와 비밀번호 | 같다 | 같다 |
| 옛 액세스 토큰으로 UserInfo | 200 | 401 |
| 옛 리프레시 토큰으로 갱신 | 200 | 400 `Session not active` |

DB로 되살린 쪽에서 민지는 사고가 있었는지도 모른다. 파일로 되살린 쪽은 세션이 비어 있어서 모두가 로그인 화면을 다시 만난다.

다만 소라가 가진 것은 방금 뜬 DB가 아니라 새벽 세 시의 덤프다. 세션에는 수명이 있어서, 기본값이라면 30분 동안 갱신이 없던 로그인은 끝난 것으로 친다. 덤프에 든 웹의 세션은 저녁이면 모두 때가 지나 있다. 유휴 시간을 1분으로 줄여 놓고 묵은 DB를 되살려 보니, 새싹농장 웹의 리프레시 토큰은 `Token is not active`로 거절되고 휴대폰 앱의 오프라인 토큰은 그대로 통했다. 웹을 쓰던 사람은 다시 로그인하지만 휴대폰 앱의 로그인은 이어지는 것이다. 파일로 되살렸다면 이것마저 끊긴다. 고를 수 있다면 언제나 DB다.

### 다섯 시부터의 순서

소라가 할 일을 순서대로 적으면 이렇다.

1. 로드밸런서에서 문을 닫고 Keycloak을 모두 멈춘다. 떠 있는 서버가 있으면 메모리의 옛 값을 내주거나 되살리는 DB에 손을 댄다.
2. 새 DB를 만들어 덤프를 되살린다. 망가진 DB는 이름도 건드리지 않고 둔다.
3. 덤프를 뜬 때와 같은 판의 이미지로 한 대만 띄운다. 바꾸는 것은 `--db-url` 하나이고, `--hostname`은 그대로 둔다.
4. 문을 열기 전에 사내망에서 아래의 것을 확인한다.
5. 나머지 서버를 띄우고 문을 연다.

확인은 되살아났는지부터 본다. 운영의 `kid`를 평소에 적어 두었다면 명령 하나로 견줄 수 있다.

```bash
curl -s https://auth.saessak.example/realms/saessak/protocol/openid-connect/certs |
  jq -r '.keys[] | [.use, .kid] | @tsv'
```

`kid`가 같으면 API들이 이미 받아 둔 공개 키로 새 토큰도 확인할 수 있다. 그다음 민지로 로그인해 보고, 밭 통계 배치와 자동화 계정의 토큰을 받아 본다. 휴대폰 앱에서 쓰던 토큰이 갱신되는지도 본다. 덤프를 뜰 때마다 사용자 수(`/users/count`)를 함께 적어 두면, 빠진 사람이 없는지도 숫자로 견줄 수 있다.

### 끊어 둔 것도 되살아난다

되살리기는 세 시로 돌아가는 일이다. 그 뒤에 한 일은 모두 없던 일이 되는데, 늘어난 것보다 끊은 것이 위험하다. 시험 서버에서 덤프를 뜬 다음 준호의 계정을 끄고, 휴대폰을 잃어버렸다고 치고 민지의 로그인을 모두 끊어 봤다. 덤프를 되살리자 준호는 다시 로그인할 수 있었고, 잃어버린 휴대폰의 토큰도 다시 통했다. 새어 나가서 바꾼 시크릿도 옛 값으로 돌아온다.

그래서 문을 열기 전에 다시 끊는다. 무엇을 끊었는지는 관리 이벤트에 있는데, 그 이벤트도 DB와 함께 세 시로 돌아갔다. 망가진 DB를 남겨 둔 까닭이 여기에도 있다. 실습에서 Realm을 지운 뒤에 들여다보니, 그 Realm의 관리 이벤트는 `admin_event_entity` 테이블에 그대로 남아 있었다. 다만 관리 이벤트는 저장을 켜 두어야 남는데, 처음에는 꺼져 있다. 켜는 법과 밖으로 보내 두는 법은 [29장](/study/keycloak/29-events-monitoring)에 있다.

침입 때문에 되살리는 것이라면 가리지 말고 `Sessions`의 `Sign out all active sessions`로 모두 끊는다. DB까지 읽혔을 수 있다면 3절에서처럼 키와 시크릿도 모두 바꾼다.

늘어난 것은 앱의 DB와 맞춰야 한다. 그날 가입한 농장주가 밭을 등록했다면, 새싹농장 DB에는 그 사람의 `sub`로 묶인 밭이 있는데 Keycloak에는 그 사람이 없다. 다시 가입해도 ID가 달라 자기 밭을 보지 못한다. 새 ID로 이어 주는 일은 앱 쪽에서 해야 하므로, 복구 계획에는 앱을 맡은 사람도 들어 있어야 한다.

### 시험 서버에 되살릴 때

연습은 시험 서버에서 한다. 이때 두 가지가 발목을 잡는다.

하나는 주소다. 다른 주소로 띄운 서버에 되살렸더니 `kid`가 같은데도 옛 토큰이 모두 거절됐다. 갱신 요청의 답에 까닭이 있었다.

```text
Invalid token issuer. Expected 'http://restore.localhost:8293/realms/saessak'
```

백업이 잘못된 것이 아니라 `iss`가 달라진 것이다([23장](/study/keycloak/23-production-config) 3절). 옛 토큰이 통하는지 보려면 `--hostname`을 운영과 같게 두고 띄운다.

다른 하나는 밖으로 나가는 연결이다. 운영 DB에는 운영의 메일 서버, LDAP, 소셜 로그인의 설정이 그대로 들어 있다. 27장의 Workflows도 함께 돌아와, 시험 서버가 진짜 작업자에게 "계정이 곧 잠깁니다"라는 메일을 보낼 수 있다(추론). 띄우기 전에 시험 서버에서 메일 서버로 나가는 길을 막고, 진짜 회원의 정보가 든 만큼 운영처럼 잠근다.

## 6. 얼마나 잃어도 되나

소라의 사고에서 잃은 것은 둘이다. 새벽 세 시부터 오후 다섯 시까지 열네 시간의 기록, 그리고 다시 로그인이 될 때까지의 시간이다. 앞의 것을 얼마나 견딜 수 있는지를 **RPO**(Recovery Point Objective), 뒤의 것을 얼마나 견딜 수 있는지를 **RTO**(Recovery Time Objective)라고 부른다. 이름은 낯설어도 묻는 것은 간단하다. 몇 시간 전으로 돌아가도 되는가? 몇 분 안에 다시 열어야 하는가?

![하루 한 번 덤프하면 14시간의 기록을, 변경 기록까지 보관하면 몇 분의 기록을 잃고 멈춘 시간은 따로 있는 두 시간표](/images/study-keycloak/28-recovery-clock-light.png)
![하루 한 번 덤프하면 14시간의 기록을, 변경 기록까지 보관하면 몇 분의 기록을 잃고 멈춘 시간은 따로 있는 두 시간표](/images/study-keycloak/28-recovery-clock-dark.png)

그림의 시각은 예시다. 잃는 양은 백업의 간격이, 멈추는 시간은 되살리는 속도가 정한다. 둘을 줄이는 방법도 다르다.

기록을 덜 잃으려면 PostgreSQL이 바뀐 내용을 적어 두는 기록([WAL](/study/database/18-transaction-acid))까지 계속 다른 곳에 복사한다. 이때 바탕이 되는 백업은 `pg_dump`가 아니라, DB의 파일을 통째로 복사한 것(`pg_basebackup`)이어야 한다. 그 위에 기록을 다시 적용하면 원하는 시각까지 갈 수 있다. 소라라면 Realm을 지우기 직전인 네 시 오십구 분으로 돌아간다. 이것을 시점 복구(Point-in-Time Recovery)라고 한다([PostgreSQL 문서](https://www.postgresql.org/docs/18/continuous-archiving.html)). 직접 꾸리기는 번거로워서 관리형 DB의 기능이나 pgBackRest 같은 도구를 쓴다.

멈춘 시간을 줄이려면 예비 DB를 옆에 두고 계속 복제한다. 다만 복제가 백업을 대신하지는 못한다. 소라가 지운 Realm은 예비 DB에서도 곧바로 지워진다. 복제는 서버가 죽은 날을 위한 것이고, 백업은 사람이 실수한 날을 위한 것이다.

### 되살려 보지 않은 백업

백업이 매일 성공했다는 알림은 파일이 생겼다는 뜻일 뿐이다. 되살아나는지는 되살려 봐야 안다. 날을 정해 시험 서버에 되살리고, 5절의 표를 채우고, 걸린 시간을 잰다. 종이에 적어 둔 RTO가 아니라 이 시간이 진짜 RTO다.

따로 날을 잡기 어렵다면 업그레이드에 얹는다. 새 판으로 올리기 전에 하는 연습의 첫 단계가 바로 운영 백업을 시험 서버에 되살리는 일이다(30장 3절). 제때 판을 올리는 팀은 1년에 네 번쯤 저절로 훈련하는 셈이다.

::: tip 핵심 정리
- 백업은 DB로 한다. 확장, 테마, 서버 옵션, 인증서는 이미지와 배포 저장소가 맡는다.
- `kc.sh import`는 같은 이름의 Realm을 지우고 다시 만드는 것이 기본이다. `--override false`를 붙이는 것에서 시작한다.
- 덤프와 내보낸 파일에는 서명 키, 시크릿, 비밀번호 해시가 들어 있다. Git에 올리지 않고, 암호화해서 떨어진 곳에 둔다.
- 빈 서버를 처음 채울 때만 파일로 옮긴다. 서명 키, 시크릿, 시험 사용자는 빼고 서비스 계정은 남긴다. 되풀이해 옮기는 설정은 Terraform이 맡는다.
- 되살린 뒤에는 서명 키와 옛 토큰을 확인하고, 백업 뒤에 끊은 계정과 시크릿을 다시 끊은 다음 문을 연다.
:::

::: details 확인 문제
1. 동료가 개발 Realm을 고칠 때마다 `kc.sh export --users skip`으로 내보내 운영에 `kc.sh import`로 들여오는 스크립트를 짰다. 처음 돌리면 무슨 일이 생기는가? 무엇으로 바꾸겠는가?
2. 새벽 세 시의 덤프로 저녁에 되살렸다. `kid`도 같고 로그인도 잘 된다. 문을 열기 전에 무엇을 더 확인하겠는가?
3. 시험 서버에 운영 백업을 되살리고, 운영에서 받아 둔 리프레시 토큰을 냈더니 400이 왔다. `kid`는 운영과 같다. 백업이 잘못된 것인가?

**답 가이드**
1. `--override`의 기본값이 `true`라 운영의 `saessak`을 지우고 파일대로 다시 만든다. 파일에 사용자가 없으니 운영의 회원이 모두 사라지고, 개발의 서명 키와 시크릿이 운영에 들어간다. 되풀이해 옮기는 일은 Terraform에 맡기고, 환경마다 다른 주소와 시크릿은 변수로 뺀다.
2. 세 시 뒤에 끊은 것이 되살아났는지 본다. 꺼 둔 계정, 바꾼 시크릿, 끊어 둔 휴대폰 앱의 로그인을 관리 이벤트나 남겨 둔 옛 DB에서 찾아 다시 끊는다. 그사이에 가입한 사람은 Keycloak에 없으므로, 앱의 DB에 그 사람의 자료가 남아 있는지도 앱 담당자와 맞춘다.
3. 아닐 가능성이 크다. 응답의 문구가 `Invalid token issuer`라면 시험 서버의 주소가 운영과 달라 `iss`가 어긋난 것이다. `--hostname`을 운영과 같게 두고 다시 해 본다. `Session not active`라면 세션이 없는 것이니, DB가 아니라 내보낸 파일로 되살린 것은 아닌지 확인한다.
:::

## 다음 챕터

되살릴 때마다 아쉬운 것이 하나 있었다. 그 사이에 누가 무엇을 했는지다. [29장](/study/keycloak/29-events-monitoring)에서는 로그인과 설정 변경의 기록을 남기고, 지표와 로그로 서버의 상태를 읽는다.
