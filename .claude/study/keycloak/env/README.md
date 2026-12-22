# 실습 환경 (OAuth, Keycloak 스터디 공용)

Keycloak 26.8.4(start-dev, Postgres 18)와 메일 확인용 Mailpit이 떠 있다. 모든 에이전트가 이 하나를 함께 쓴다. 새로 띄우거나 끄거나 다시 시작하지 않는다.

Keycloak은 컨테이너가 아니라 맥에서 직접 돈다. Docker 가상 머신의 메모리가 2GB뿐이라, 컨테이너로 띄우자 다른 작업의 프로그램까지 죽었기 때문이다. 독자에게 주는 환경은 `compose.yaml`이고 결과는 같다.

| 무엇 | 주소 |
|---|---|
| Keycloak | http://localhost:8180 (관리자 admin / admin) |
| 관리 포트(health, metrics) | http://localhost:9180 |
| 받은 메일 | http://localhost:8025 |
| DB | `docker exec study-auth-db psql -U keycloak keycloak` |
| kcadm 등 CLI | `{임시 폴더}/kc/server/keycloak/bin/kcadm.sh …`, `kc.sh …`. 앞에 `JAVA_HOME={JDK 21 폴더}`을 붙인다. 독자에게 보이는 명령은 `docker compose exec keycloak /opt/keycloak/bin/kcadm.sh …`로 적는다 |
| 서버 로그 | `{임시 폴더}/kc/server/keycloak.log` |

## Realm은 저마다 따로 만든다

```bash
cd .claude/study/keycloak/env
export MAIL_HOST=localhost                   # 집필용 환경에서만 필요하다
python3 realm.py saessak-{내 표시}            # 가상의 서비스 "새싹농장" Realm을 만든다. 몇 초 걸린다
python3 realm.py saessak-{내 표시} --delete   # 끝나면 지운다
TOKEN=$(python3 realm.py --token)             # 관리자 토큰. curl로 Admin API를 부를 때 쓴다
```

- 내 표시는 장 번호나 역할이다(예: ch06, rv1). 남의 Realm과 `saessak`, `master`의 설정은 바꾸지 않는다.
- 사용자(minji, junho, sora. 비밀번호 1234), 클라이언트, 스코프는 `realm.py`의 머리말에 있다.
- 설정을 바꾸는 일은 Admin API(curl, python)로 한다. `kcadm.sh`는 한 번에 2초쯤 걸린다.

## 실제 로그인을 HTTP로 밟기

```bash
python3 login.py saessak-{내 표시} farm-web minji --scope "openid fields.read" --decode
```

브라우저 대신 로그인 화면과 동의 화면을 넘기며 오간 HTTP와 토큰을 그대로 보여 준다. 옵션은 파일 머리말에 있다. 본문에 싣는 요청과 응답은 여기서 나온 진짜 값을 쓰고, 긴 토큰만 `eyJhbGciOi…`처럼 줄인다.

## 지킬 것

- 컨테이너를 새로 띄우지 않는다. 지침에서 "컨테이너 필요"라고 적힌 장만 하나씩, `--memory 256m` 안에서 띄우고 끝나면 바로 지운다. Keycloak을 하나 더 띄우는 실험은 하지 않는다.
- 새로 받는 파일과 빌드는 임시 폴더에서 한다. 저장소에는 맡은 파일만 쓴다.
- 이 저장소는 공개돼 있다. 실제 회사 이름, 사내 시스템 이름, 개인정보를 적지 않는다.

## 확장과 테마를 시험하는 서버 (19~22장을 맡은 에이전트만)

공용 서버에는 파일을 넣을 수 없으므로 따로 켜고 끄는 서버를 쓴다.

```bash
cd {임시 폴더}/kc/lab
./ext.sh start 8290      # 30초쯤 걸린다. 관리자 admin / admin, DB는 폴더 안의 H2
#   확장은 ext-8290/providers/ 에, 테마는 ext-8290/themes/ 에 넣고 켠다
KC_BASE=http://localhost:8290 MAIL_HOST=localhost python3 {이 폴더}/realm.py saessak
python3 {이 폴더}/login.py saessak farm-web minji --base http://localhost:8290
./ext.sh stop 8290       # 시험이 끝나면 바로 끈다. 켜 둔 채로 글을 쓰지 않는다
```

- 포트는 맡은 장에 적힌 것을 쓴다. 둘을 한꺼번에 켜지 않는다.
- 자바 확장은 Maven이나 Gradle 없이 `javac`로도 만들 수 있다. 필요한 라이브러리는 `ext-8290/lib/lib/main/` 아래에 이미 있다. 본문에는 독자가 따라 할 수 있게 Maven 설정을 싣고, `mvn package`로 한 번은 실제로 확인한다(처음 한 번만 받아 온다. 임시 폴더에서).
- 화면은 shot.mjs에 `--host http://localhost:8290`을 붙여 찍는다.

