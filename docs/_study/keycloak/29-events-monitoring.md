---
title: "이벤트, 지표, 로그"
description: "계정이 도용됐다는 신고를 받아 이벤트로 누가 무엇을 했는지 따라가고, 다음에는 신고보다 먼저 알 수 있게 지표와 로그, 알림을 준비한다."
date: 2026-12-22
tags: [Keycloak, 이벤트, 모니터링, Prometheus]
prev: /study/keycloak/28-backup-restore
next: /study/keycloak/30-upgrade
---

# 이벤트, 지표, 로그

::: info 학습 목표
- 계정 도용 신고를 받았을 때 이벤트에서 누가, 언제, 무엇을 했는지 찾을 수 있다.
- 이벤트에 남지 않는 것을 들고, 그것을 어디서 채울지 고를 수 있다.
- 지표를 보고 로그인 실패, 느린 응답, 연결 대기를 진단할 수 있다.
- 알림마다 울렸을 때 먼저 볼 것을 정할 수 있다.
- 이벤트를 얼마나 오래 둘지 근거를 들어 정할 수 있다.
:::

::: tip 시작하기 전에
지표는 [23장](/study/keycloak/23-production-config) 5절에서 만든 이미지에 이미 켜 두었다. 이벤트에 나오는 세션은 [10장](/study/keycloak/10-sessions-tokens)을 먼저 읽으면 쉽다.
:::

아침에 출근한 소라가 말했다. "어젯밤에 제 계정으로 누가 들어온 것 같아요. 저는 자고 있었는데요." 운영 담당인 소라는 [8장](/study/keycloak/08-roles-groups)에서 사용자를 보기만 할 수 있었다. 그 뒤로 문의가 늘어 얼마 전부터는 고치는 권한까지 갖고 있다. 그러니 누가 들어왔는지뿐 아니라 무엇을 고쳤는지까지 알아야 한다.

관리 콘솔에서 `Events`를 열었다. 비어 있었다. Keycloak은 이런 기록을 기본으로 저장하지 않는다. 남은 것은 서버 로그의 몇 줄뿐이었고, 읽기 쉽게 줄이면 이런 모양이다.

```text
23:33:49 WARN  [org.keycloak.events] type="LOGIN_ERROR", realmName="saessak", clientId="farm-web",
  ipAddress="127.0.0.1", error="invalid_user_credentials", username="sora"
```

이런 줄이 셋 있었고, 모두 비밀번호를 틀린 기록이었다. 그런데 그다음에 정말 들어왔는지는 적혀 있지 않다. 이 로그에는 처음부터 실패만 찍히기 때문이다. 세션도 이미 끝나서 더 알아낼 길이 없었다. 기록은 일이 벌어지기 전에 켜 두어야 한다. 지금 켠다고 어젯밤이 돌아오지는 않는다.

그래서 저장을 켜고 같은 일을 실습 Realm에서 다시 일으켜 봤다. 소라의 계정으로 비밀번호를 세 번 틀리고, 네 번째에 들어와, 관리 콘솔에서 준호의 계정을 건드리는 것이다. 이번에는 무엇이 보일까?

## 1. 누가 언제 로그인했나

이 기록의 재료는 [20장](/study/keycloak/20-spi)에서 보안 시스템으로 내보냈던 이벤트다. 누가 로그인하거나 비밀번호를 바꿀 때마다 Keycloak이 한 건씩 만들고, 저장을 꺼 두어도 만드는 일은 멈추지 않는다. 달라지는 것은 그 이벤트가 어디에 남느냐다.

![사용자와 관리자가 한 일이 이벤트가 되어 DB 저장, 서버 로그, 지표의 세 길로 갈라지는 모습](/images/study-keycloak/29-event-paths-light.png)
![사용자와 관리자가 한 일이 이벤트가 되어 DB 저장, 서버 로그, 지표의 세 길로 갈라지는 모습](/images/study-keycloak/29-event-paths-dark.png)

처음부터 이어진 길은 가운데의 서버 로그 하나이고, 그나마 실패만 지나간다. 콘솔에서 찾아보려면 맨 위의 길을 켜야 한다. `Realm settings`의 `Events` 탭에서 `User events settings`를 열고, `Save events`를 켠 다음 `Expiration`에 보관할 기간을 적는다.

![User events settings에서 Save events를 켜고 Expiration을 30일로 적은 화면](/images/study-keycloak/29-event-settings-light.png)
![User events settings에서 Save events를 켜고 Expiration을 30일로 적은 화면](/images/study-keycloak/29-event-settings-dark.png)

기간을 비워 두면 이벤트가 끝없이 쌓인다. 얼마나 둘지는 6절에서 정하고 지금은 30일로 둔다. 같은 일을 Admin API로 하면 다음과 같다. 2절에서 쓸 관리 이벤트도 함께 켰다.

```http
PUT /admin/realms/saessak/events/config HTTP/1.1
Content-Type: application/json

{
  "eventsEnabled": true,
  "eventsExpiration": 2592000,
  "eventsListeners": ["jboss-logging"],
  "adminEventsEnabled": true,
  "adminEventsDetailsEnabled": true
}
```

30일을 초로 적은 것이 `eventsExpiration`이다. 이 값을 빼고 보내면 전에 정해 둔 기간까지 지워지므로 늘 함께 적는다.

켜 놓고 사건을 다시 일으키자 콘솔의 `Events`에 일곱 줄이 생겼다. 최근 것이 위에 있다.

![소라의 계정으로 생긴 LOGIN_ERROR 셋과 LOGIN, CODE_TO_TOKEN이 시간 순서로 보이는 Events 화면](/images/study-keycloak/29-user-events-light.png)
![소라의 계정으로 생긴 LOGIN_ERROR 셋과 LOGIN, CODE_TO_TOKEN이 시간 순서로 보이는 Events 화면](/images/study-keycloak/29-user-events-dark.png)

아래에서부터 읽는다. `LOGIN_ERROR`가 셋이고, 그 위의 `LOGIN`이 새싹농장 웹에 들어온 순간이다. `CODE_TO_TOKEN`은 앱이 인가 코드를 토큰으로 바꿨다는 뜻이다. 그런데 이야기가 거기서 끝나지 않는다. 바로 이어서 `security-admin-console`, 곧 관리 콘솔에도 `LOGIN`이 있다. 줄을 펼치면 자세한 값이 나온다. Admin API로 꺼내 필요한 것만 남기면 이렇다.

```json
[
  { "time": 1797904413782, "type": "LOGIN", "clientId": "security-admin-console",
    "sessionId": "_HjAj3F8eEzqO9SYj_kJvTxq", "ipAddress": "127.0.0.1",
    "details": { "username": "sora", "auth_method": "openid-connect" } },
  { "time": 1797904411036, "type": "LOGIN", "clientId": "farm-web",
    "sessionId": "_HjAj3F8eEzqO9SYj_kJvTxq", "ipAddress": "127.0.0.1",
    "details": { "username": "sora", "auth_method": "openid-connect" } }
]
```

두 로그인의 `sessionId`가 같다. 새싹농장 웹에 한 번 로그인한 브라우저로 관리 콘솔을 열었고, 이때는 비밀번호를 다시 묻지 않았다. [3장](/study/keycloak/03-core-concepts)에서 본 쿠키 덕분이다. 이렇게 `sessionId`로 묶으면 한 번의 침입에 딸린 일을 모두 모을 수 있다.

실습은 한 컴퓨터에서 해서 주소가 모두 `127.0.0.1`이다. 컨테이너로 띄운 서버라면 `172.21.0.1`처럼 Docker 네트워크의 주소가 나온다. 실제라면 이 칸이 가장 큰 단서다. 소라가 쓴 적 없는 주소, 이를테면 `203.0.113.7`이 나왔다면 그 주소로 다시 찾아본다. 같은 사람이 건드린 다른 계정까지 나온다.

```http
GET /admin/realms/saessak/events?ipAddress=203.0.113.7&dateFrom=2026-12-21 HTTP/1.1
```

이렇게 중요한 칸이라 평소에 제대로 찍히는지 확인해 둔다. 프록시 뒤에서 `--proxy-headers`를 빠뜨렸다면 모든 이벤트에 프록시의 주소가 찍혀, 정작 필요한 날에 쓸모가 없다([23장](/study/keycloak/23-production-config) 4절).

### 이벤트가 말해 주지 않는 것

- 어떤 기기와 브라우저였는지. 4절의 접근 로그에서 찾는다.
- 비밀번호를 넣고 들어왔는지, 쿠키로 바로 통과했는지. 앞뒤 이벤트의 `sessionId`를 견줘 짐작한다.
- 토큰을 언제 갱신했는지. 사람마다 5분에 한 번씩 생겨 금세 쌓이므로, 저장할 종류에서 처음부터 빠져 있다. 꼭 필요하면 앞의 설정 화면에 있는 `Add saved types`에서 `REFRESH_TOKEN`을 더한다.

아직 안에 있는지도 확인한다. `Users`에서 소라를 찾아 `Sessions` 탭을 열면 살아 있는 세션과 접속 주소가 나온다. 남아 있다면 더 알아보기 전에 끊고 비밀번호부터 바꾼다. 끊는 방법과 각각이 닿는 범위는 [10장](/study/keycloak/10-sessions-tokens)에 있다.

## 2. 누가 설정을 바꿨나

들어온 사람은 관리 콘솔까지 갔다. 소라의 권한으로 무엇을 했을까? 1절의 목록에는 답이 없다. 그것은 사용자가 로그인하고 비밀번호를 바꾼 일을 적는 **사용자 이벤트**(user event)다. 관리자가 콘솔이나 Admin API로 바꾼 일은 **관리 이벤트**(admin event)라는 다른 목록에 남고, 저장도 따로 켠다. 같은 `Events` 탭의 `Admin events settings`에서 `Save events`와 `Include representation`을 켠다. 뒤의 것은 무엇으로 바꿨는지 내용까지 남기는 스위치다.

켜 둔 덕분에 이번에는 세 줄이 보인다.

![준호의 계정에 역할 추가, 수정, 비밀번호 재설정이 남은 Admin events 화면과 펼친 메뉴](/images/study-keycloak/29-admin-events-light.png)
![준호의 계정에 역할 추가, 수정, 비밀번호 재설정이 남은 Admin events 화면과 펼친 메뉴](/images/study-keycloak/29-admin-events-dark.png)

`User` 칸의 ID는 모두 소라의 것이고, `Resource path`에는 바뀐 계정의 ID가 있다. 준호다. 오른쪽 끝의 점 세 개를 누르면 `Representation`에서 바꾼 내용을 볼 수 있다. 맨 아랫줄은 이렇다.

```json
{
  "time": 1797904415206,
  "operationType": "CREATE",
  "resourceType": "REALM_ROLE_MAPPING",
  "resourcePath": "users/9b9435a6-…/role-mappings/realm",
  "authDetails": { "userId": "0815b182-…", "ipAddress": "127.0.0.1" },
  "representation": "[{\"name\":\"operator\",\"description\":\"운영자\", … }]"
}
```

준호에게 `operator` 역할을 줬다. 다른 두 줄까지 펼치면 이어지는 일도 드러난다. 준호의 이메일을 `junho@example.com`으로 바꾸고, 비밀번호를 새로 정했다. 소라의 비밀번호가 바뀌더라도 준호의 계정으로 다시 들어오려고 문을 하나 더 만들어 둔 것이다.

두 목록을 시간 순서로 합치면 사건의 흐름이 한눈에 들어온다.

![소라의 계정으로 벌어진 일을 사용자 이벤트, 관리 이벤트, 기록 없음으로 나눠 시간 순서로 놓은 그림](/images/study-keycloak/29-incident-timeline-light.png)
![소라의 계정으로 벌어진 일을 사용자 이벤트, 관리 이벤트, 기록 없음으로 나눠 시간 순서로 놓은 그림](/images/study-keycloak/29-incident-timeline-dark.png)

첫 실패부터 마지막 변경까지 12초도 걸리지 않았다. 소라의 비밀번호만 바꾸고 끝냈다면 준호에게 만들어 둔 문은 그대로 남았을 것이다. 되돌릴 것은 관리 이벤트에 적힌 그대로다. 준호에게서 역할을 빼고, 이메일을 되돌리고, 비밀번호를 다시 정하고, 두 사람의 세션을 모두 끊는다.

그림의 맨 아래 칸도 봐야 한다. 이 사람은 바꾸기 전에 준호의 정보를 열어 봤는데, 관리 이벤트는 바꾼 일만 남기므로 이것은 두 목록 어디에도 없다. 그 밖에도 빠지는 것이 있다.

- 바꾸기 전의 값. 이메일이 원래 무엇이었는지는 앞선 이벤트나 백업에서 찾는다. 준호가 스스로 바꿨다면 사용자 이벤트에 앞뒤 값이 모두 남는다.
- 새 비밀번호와 클라이언트 시크릿. 이것은 일부러 뺀 것이다. 비밀번호를 정한 이벤트에는 내용이 없고, 시크릿은 `**********`로 가려져 있었다.
- DB를 직접 고치거나 `kc.sh import`로 덮은 일. Admin API를 거치지 않으면 관리 이벤트도 생기지 않는다.

준호 본인도 이 일을 알지 못한다. 관리자가 비밀번호를 바꿔도 준호의 사용자 이벤트에는 아무것도 생기지 않았다. 관리 이벤트를 켜 두지 않았다면 아무도 모르고 지나갔을 것이다.

소라에게 8장처럼 보는 권한만 있었다면 어땠을까? 고치는 권한을 떼고 똑같이 해 보니 세 가지 모두 403으로 막혔다. 권한을 넓혀 준 만큼 도용당했을 때의 피해도 넓어진다.

## 3. 지표: 몇 건인가, 얼마나 느린가

소라가 이상한 낌새를 알아채지 못했다면 아무도 `Events`를 열지 않았을 것이다. 이벤트는 무엇을 찾을지 알 때 쓰는 기록이다. 찾아볼 일이 생겼다는 것을 먼저 알려 주려면 다른 것이 필요하다.

**지표**(metric)는 로그인 몇 건, 응답 몇 초, 연결 몇 개처럼 시간에 따라 변하는 수다. 관리 포트의 `/metrics`를 부르면 지금 값이 모두 나온다. 관리 포트는 운영에서 9000, 실습 서버에서 9180이다.

```bash
curl -s http://localhost:9180/metrics | grep agroal_awaiting
```

```text
# TYPE agroal_awaiting_count gauge
# HELP agroal_awaiting_count Approximate number of threads blocked, waiting to acquire a connection.
agroal_awaiting_count{datasource="default"} 0.0
```

이름 뒤의 중괄호 안은 무엇을 잰 값인지 알려 주는 꼬리표로, 라벨(label)이라고 부른다. 맨 끝이 값이다. Prometheus 같은 도구가 몇십 초마다 이 주소를 불러 값을 쌓아 두면 그래프와 알림을 만들 수 있다. 모으는 법은 [관측성 스터디 7장](/study/observability/07-scraping-service-discovery)에 있다.

실습 서버의 `/metrics`는 1,900줄이 넘는다. 처음에는 다섯 가지만 본다.

| 묻는 것 | 볼 지표 |
|---|---|
| 로그인이 실패하고 있나 | `keycloak_user_events_total` |
| 로그인이 느리거나 오류가 나나 | `http_server_requests_seconds` |
| DB 연결을 기다리나 | `agroal_awaiting_count` |
| CPU와 메모리가 모자라나 | `process_cpu_usage`, `jvm_memory_used_bytes` |
| 서버들이 묶여 있나 | `vendor_cluster_size` |

셋째는 [26장](/study/keycloak/26-database-performance) 2절에서, 다섯째는 [24장](/study/keycloak/24-clustering) 3절에서 봤다. 넷째는 이름 그대로다. `process_cpu_usage`가 0.8이면 Keycloak이 서버 CPU의 80%를 쓰고 있다는 뜻이다. 남은 둘은 읽는 법이 조금 까다로우니 하나씩 본다.

### 로그인 실패

이 지표는 `--event-metrics-user-enabled`를 켜야 나온다. 23장의 이미지에는 켜 두었지만 2장의 실습 서버에는 없으므로, 따라 해 보려면 환경 변수 `KC_EVENT_METRICS_USER_ENABLED=true`를 더해 다시 띄운다. 로그인을 몇 번 한 뒤의 모습은 이렇다.

```text
keycloak_user_events_total{error="",event="login",realm="saessak"} 4.0
keycloak_user_events_total{error="invalid_user_credentials",event="login",realm="saessak"} 1.0
keycloak_user_events_total{error="user_not_found",event="login",realm="saessak"} 1.0
```

1절의 사용자 이벤트를 종류별로 센 것이다. `error`가 비어 있으면 성공이고, 아니면 실패한 까닭이 들어간다. 이벤트를 DB에 저장하지 않아도 이 수는 센다. 실패한 비율은 이렇게 구한다.

```promql
sum by (realm) (rate(keycloak_user_events_total{event="login", error!=""}[5m]))
  / sum by (realm) (rate(keycloak_user_events_total{event="login"}[5m]))
```

말로 옮기면 "최근 5분의 로그인 가운데 실패한 비율을 Realm마다 구하라"다. 이 문법이 PromQL이고, [관측성 스터디 9장](/study/observability/09-promql-basics)에서 배운다. 값은 서버가 다시 뜨면 0으로 돌아가고 서버마다 따로 세므로, 숫자를 그대로 보지 않고 늘어난 속도(`rate`)를 구해 더한다(`sum`).

어느 오류가 느는지도 단서가 된다. `invalid_user_credentials`가 늘면 있는 아이디에 비밀번호를 넣어 보는 것이다. `user_not_found`가 함께 치솟으면 다른 곳에서 새어 나간 아이디와 비밀번호 목록을 통째로 돌리고 있을 가능성이 크다. 다만 지표에는 누구의 계정인지, 어느 주소에서 왔는지가 없다. 거기서부터는 1절의 이벤트로 넘어간다.

HTTP 상태 코드로 로그인 실패를 세려는 사람도 있는데, 그러면 하나도 보이지 않는다. 비밀번호를 틀려도 Keycloak은 200으로 로그인 화면을 다시 보여 준다.

### 느린 응답

`http_server_requests_seconds`는 요청을 주소와 결과별로 나눠 센다. 처음에는 요청 수(`_count`), 걸린 시간의 합(`_sum`), 가장 오래 걸린 시간(`_max`)만 있다. 이것으로는 평균과 최악의 한 건만 알 수 있는데, 평균은 속기 쉽다. 아흔아홉 명이 0.05초 만에 들어오고 한 명이 10초를 기다려도 평균은 0.15초다.

그래서 정해 둔 시간 안에 끝난 요청의 비율을 본다. 서버를 띄울 때 `--http-metrics-slos=250`을 주면 250밀리초 안에 끝난 요청을 따로 세는 `_bucket`이 생긴다.

```promql
sum(rate(http_server_requests_seconds_bucket{uri=~"/realms/{realm}/(protocol|login-actions)/.*", le="0.25"}[5m]))
  / sum(rate(http_server_requests_seconds_count{uri=~"/realms/{realm}/(protocol|login-actions)/.*"}[5m]))
```

`uri`에는 진짜 Realm 이름 대신 `{realm}`이라는 글자가 그대로 들어 있다. `protocol`은 로그인 시작과 토큰 요청, `login-actions`는 비밀번호를 내는 화면의 주소다. 관리 콘솔의 요청까지 섞이지 않게 로그인에 쓰이는 주소만 골랐다. [공식 문서](https://www.keycloak.org/observability/keycloak-service-level-indicators)는 이 비율이 30일 동안 95%를 넘는 것을 목표의 예로 든다. 정해진 기준이 아니라 출발점이다.

그래프를 처음부터 그릴 필요는 없다. Keycloak 팀이 [Grafana 대시보드](https://www.keycloak.org/observability/grafana-dashboards) 둘을 내놓았다. 하나는 문제를 찾을 때, 하나는 서버 크기를 정할 때 쓴다.

## 4. 로그와 추적: 한 요청의 사정

지표가 이상을 알리고 이벤트가 누구인지 말해 줘도 남는 질문이 있다. 기록을 누가 지웠다면? 그 요청은 왜 3초나 걸렸을까? 이 답은 서버 로그와 추적에 있다.

### 지워지지 않는 사본

이벤트가 DB에만 있으면 약점이 있다. 콘솔의 `Events` 설정에는 `Clear user events`라는 단추가 있고, `manage-events` 권한이 있으면 누구나 누를 수 있다. 실습에서 사용자 이벤트를 모두 지워 봤더니 지웠다는 사실조차 관리 이벤트에 남지 않았다. 관리 이벤트까지 지우면 침입의 흔적이 통째로 사라진다.

그래서 이벤트를 서버 로그로도 내보내고, 로그는 Keycloak의 관리자가 손댈 수 없는 곳에 모은다. 기본은 실패만 찍으므로 성공까지 찍게 바꾼다.

```bash
kc.sh start --optimized \
  --spi-events-listener--jboss-logging--success-level=info \
  --log-console-output=json
```

첫 옵션을 주면 성공한 로그인과 관리자가 바꾼 일도 `org.keycloak.events`라는 이름으로 로그에 나온다. 로그에 적는 일은 `jboss-logging`이라는 이벤트 리스너가 맡는다. 이벤트가 생길 때마다 불려 가 할 일을 하는 부품이다. 로그 대신 다른 시스템으로 곧장 보내고 싶으면 [20장](/study/keycloak/20-spi)의 방법으로 리스너를 직접 만든다. 둘째 옵션은 로그 한 줄을 JSON으로 바꿔, 모으는 쪽이 글자를 쪼개지 않고도 읽게 한다([공식 문서](https://www.keycloak.org/server/logging)). 로그를 모아 두는 방법은 [관측성 스터디 19장](/study/observability/19-log-pipeline-storage)에서 이어진다.

### 이벤트가 모르는 것은 접근 로그에

앞에서 이벤트에 없던 것이 둘 있었다. 어떤 브라우저였는지, 그리고 바꾸지 않고 열어 보기만 한 일이다. HTTP 요청을 한 줄씩 적는 접근 로그에는 둘 다 있다.

```bash
kc.sh start --optimized --http-access-log-enabled=true --http-access-log-pattern=combined
```

`combined`는 시각, 주소, 요청한 경로, 상태 코드에 브라우저 정보를 더한 모양이다. 대신 누구의 요청인지는 적히지 않는다. 이벤트에서 찾은 시각과 IP로 접근 로그를 훑으면, 그 시각에 `/admin/realms/saessak/users/9b9435a6-…`를 `GET`으로 부른 줄이 나온다. 둘을 맞춰 봐야 전체가 보인다. 앞에 둔 프록시가 이미 접근 로그를 남기고 있다면 그것을 써도 된다.

### 한 요청의 시간을 쪼개기

어떤 로그인은 0.1초인데 어떤 로그인은 3초가 걸린다고 하자. 추적(tracing)은 요청 하나가 들어와서 나갈 때까지 거친 일을 토막 내어 시간을 적는다. DB에 물어본 시간, LDAP에 물어본 시간, 카카오의 서버가 답하기를 기다린 시간이 따로 보이므로 어느 토막이 긴지 바로 드러난다.

이미지를 만들 때 `--tracing-enabled=true`를 켜면 Keycloak이 OpenTelemetry라는 표준 형식으로 추적을 내보낸다. 받을 곳은 띄울 때 `--tracing-endpoint`로 정한다. 기본으로 모든 요청을 보내므로 운영에서는 `--tracing-sampler-ratio=0.1`처럼 열에 하나만 보내게 줄인다([공식 문서](https://www.keycloak.org/observability/tracing)). 추적을 켜면 로그의 줄마다 `traceId`가 붙어, 로그에서 본 요청을 추적에서 바로 찾을 수 있다. 추적이 처음이라면 [관측성 스터디 20장](/study/observability/20-distributed-tracing-basics)부터 읽는다.

지금까지 본 것을 질문으로 모으면 이렇다.

| 묻는 것 | 볼 곳 |
|---|---|
| 평소와 다른 일이 생겼나 | 지표 |
| 누가 언제 로그인했나 | 사용자 이벤트 |
| 누가 무엇을 바꿨나 | 관리 이벤트 |
| 누가 무엇을 열어 봤나 | 접근 로그와 이벤트 |
| 이 요청은 왜 느렸나 | 추적 |

## 5. 알림 정하기

알림은 자는 사람을 깨운다. 깨어나서 할 일이 없는 알림이 몇 번 울리면 다음부터는 아무도 보지 않는다. 그래서 알림은 적게 두고, 울렸을 때 무엇을 볼지까지 함께 정한다. 새싹농장은 다섯 개로 시작한다.

| 알림 | 조건 | 울리면 먼저 볼 것 |
|---|---|---|
| 로그인 실패가 몰린다 | 실패가 30%, 5분에 50건을 넘음 | 오류 종류와 IP |
| 로그인이 느리다 | 250ms 안에 끝난 요청이 95% 미만 | CPU, 연결 대기 |
| 서버 탓 오류가 난다 | 5xx가 0.1%를 넘음 | 서버 로그, DB 상태 |
| DB 연결을 기다린다 | 5분 내내 대기가 0보다 큼 | 26장 2절과 4절 |
| 서버가 줄었다 | 묶인 서버가 2대보다 적음 | 24장 6절 |

95%와 0.1%는 공식 문서의 예이고, 30%와 50건은 예시 값이다. 며칠 지켜보고 우리 서비스의 평소 수에 맞춰 고친다.

첫 알림의 조건이 둘인 데에는 까닭이 있다. 새벽 3시에 한 사람이 비밀번호를 한 번 틀리면 실패 비율은 100%다. 비율만 걸어 두면 이런 일로 매일 밤 울린다. 건수를 함께 걸면 진짜 몰릴 때만 울린다.

이 알림이 울리면 다음 순서로 본다. 먼저 3절의 지표를 `error`별로 나눠 어떤 실패인지 본다. 다음으로 `Events`에서 `LOGIN_ERROR`만 골라 IP를 본다. 주소 하나가 여러 계정을 두드리고 있으면 프록시나 방화벽에서 그 주소를 막는다. 여러 주소가 계정 하나를 노리면 막을 주소가 끝이 없으니, 계정을 잠그는 [15장](/study/keycloak/15-password-policy)의 방어가 켜져 있는지 확인한다. 어느 쪽이든 마지막에는 그 주소들에서 성공한 `LOGIN`이 있는지 본다. 하나라도 있으면 1절과 2절의 조사를 시작한다.

::: details 다섯 알림의 Prometheus 규칙
지표 이름과 라벨은 26.8.4의 것이다. `promtool`로 문법을 확인하고, 지어낸 값을 넣어 울릴 때와 울리지 않을 때를 시험했다. 규칙 파일을 쓰는 법은 [관측성 스터디 11장](/study/observability/11-recording-alerting-rules)에 있다.

```yaml
groups:
  - name: keycloak
    rules:
      - alert: KeycloakLoginFailures
        expr: |
          sum by (realm) (rate(keycloak_user_events_total{event="login", error!=""}[5m]))
            / sum by (realm) (rate(keycloak_user_events_total{event="login"}[5m])) > 0.3
          and
          sum by (realm) (increase(keycloak_user_events_total{event="login", error!=""}[5m])) > 50
        for: 5m
      # --http-metrics-slos=250 이 있어야 한다
      - alert: KeycloakAuthSlow
        expr: |
          sum(rate(http_server_requests_seconds_bucket{uri=~"/realms/{realm}/(protocol|login-actions)/.*", le="0.25"}[5m]))
            / sum(rate(http_server_requests_seconds_count{uri=~"/realms/{realm}/(protocol|login-actions)/.*"}[5m])) < 0.95
        for: 10m
      - alert: KeycloakAuthErrors
        expr: |
          sum(rate(http_server_requests_seconds_count{uri=~"/realms/{realm}/(protocol|login-actions)/.*", outcome="SERVER_ERROR"}[5m]))
            / sum(rate(http_server_requests_seconds_count{uri=~"/realms/{realm}/(protocol|login-actions)/.*"}[5m])) > 0.001
        for: 5m
      - alert: KeycloakDbPoolWaiting
        expr: agroal_awaiting_count > 0
        for: 5m
      - alert: KeycloakClusterShrunk
        expr: min(vendor_cluster_size) < 2
        for: 2m
```
:::

### 본인에게 알리기

이번 일을 가장 먼저 안 사람은 소라였다. Keycloak은 사용자에게 직접 메일을 보낼 수도 있다. `Event listeners`에 `email`을 더하면 된다. 그대로 켜면 비밀번호를 한 번 틀릴 때마다 "로그인 오류"라는 메일이 가서 금세 성가셔진다. 비밀번호나 OTP가 바뀌었을 때만 보내게 좁힌다.

```bash
kc.sh start --optimized \
  --spi-events-listener--email--include-events=UPDATE_CREDENTIAL,REMOVE_CREDENTIAL
```

이 메일은 이메일을 확인한 사용자에게만 가고, 본인이 바꿨을 때만 간다. 2절처럼 관리자가 바꾼 것은 알려 주지 않으므로, 관리자 계정을 지키는 일은 관리 이벤트의 몫으로 남는다.

## 6. 얼마나 오래, 누가 보나

이벤트에는 사람의 아이디와 접속한 주소, 시각이 들어 있다. 그 자체로 개인정보다. 많이 남길수록 조사하기는 쉬워지지만, 새어 나갔을 때 잃는 것도 커진다.

사용자를 지울 때 특히 놓치기 쉽다. 실습에서 사용자 한 명을 만들어 로그인시킨 뒤 지웠다. [26장](/study/keycloak/26-database-performance)의 테이블에서는 그 사람의 줄이 모두 사라졌지만, 이벤트 두 건은 아이디와 IP가 적힌 채 남아 있었다. 탈퇴한 사람의 기록은 보관 기간이 끝나야 지워진다. 기간을 정하지 않았다면 끝내 지워지지 않는다.

### 기간은 두 곳에 따로 정한다

사용자 이벤트의 기간은 1절의 `Expiration`이고, 관리 이벤트의 기간은 `Admin events settings`에 따로 있다. 하나만 적으면 다른 하나는 계속 쌓인다. 기간이 지난 것은 Keycloak이 15분마다 지운다.

얼마나 둘지는 용량과 쓰임을 함께 보고 정한다. 실습 DB에서 재 보니 이벤트 한 건은 500바이트 안팎이었다. 3천 명이 하루에 한 번 로그인하면 두 건씩 생기므로 30일에 90MB다. 부담스러운 양이 아니다. 같은 사람들이 여덟 시간 동안 5분마다 하는 토큰 갱신까지 저장하면 4.3GB가 된다. 1절에서 갱신이 처음 목록에서 빠져 있던 까닭이다.

그래서 가까운 일을 콘솔에서 바로 찾을 수 있게 DB에는 30일쯤 두고, 더 오래 둘 것은 4절처럼 바깥의 로그 저장소로 보낸다.

### 법이 정한 기간

한국에서 개인정보를 다룬다면 관리자 쪽 기록에는 정해진 기간이 있다. 개인정보보호위원회의 [개인정보의 안전성 확보조치 기준](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준) 제8조는 개인정보를 처리하는 시스템에 들어온 사람의 접속기록을 1년 이상 두라고 한다. 5만 명 이상의 개인정보를 처리하거나, 주민등록번호 같은 고유식별정보나 건강 정보 같은 민감정보를 다루면 2년 이상이다.

자기 정보를 보고 고치는 본인은 빼고 하는 말이다. 새싹농장이라면 제 계정만 보는 준호의 로그인이 아니라, 모두의 정보를 볼 수 있는 소라의 접속이 여기에 든다. 2026년 10월 31일부터는 직원이 아니라도 그런 권한을 받은 사람이면 마찬가지다.

접속기록에는 누가, 언제, 어디서 들어와 누구의 정보에 무슨 일을 했는지를 모두 적는다. 2026년 11월에 나온 [공식 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=12611)는 그 일에 수정과 삭제뿐 아니라 조회도 넣는다. 그런데 관리 이벤트에는 조회가 없고, 접근 로그에는 사람이 없다. 두 가지를 같은 기간만큼 함께 보관해야 서로 빈칸을 메운다(추론). 함부로 고치거나 지우지 못하게 두라는 조항도 있으므로, 콘솔에서 지울 수 있는 DB에만 두어서도 안 된다. 우리 서비스에 무엇이 해당하는지는 개인정보 담당자와 확인한다.

### 보는 사람과 지우는 사람

이벤트를 볼 사람에게는 `realm-management` 클라이언트의 `view-events` 역할만 준다. 이 역할로는 보기만 할 수 있다. 설정을 바꾸고 지울 수 있는 `manage-events`는 꼭 필요한 사람에게만 준다. 권한을 나누는 법은 [8장](/study/keycloak/08-roles-groups) 6절에 있다.

::: tip 핵심 정리
- 이벤트는 기본으로 저장되지 않는다. 사용자 이벤트와 관리 이벤트의 저장을 켜고 기간을 저마다 정한다.
- 사용자 이벤트는 누가 언제 들어왔는지, 관리 이벤트는 무엇을 바꿨는지 말해 준다. 열어 보기만 한 일과 바꾸기 전의 값은 남지 않는다.
- 관리자는 콘솔에서 이벤트를 지울 수 있고, 지운 일은 기록되지 않는다. 로그로 사본을 내보내 다른 곳에 모은다.
- 로그인 실패는 HTTP 상태가 아니라 `keycloak_user_events_total`로 센다. 느린 응답은 평균 대신 정한 시간 안에 끝난 비율로 본다.
- 알림은 몇 개만 두고, 울리면 무엇을 볼지 함께 정한다. 비율에는 건수를 함께 건다.
:::

::: details 확인 문제
1. 농장주 한 명이 "제 이메일이 저도 모르게 바뀌어 있다"고 신고했다. 사용자 이벤트와 관리 이벤트가 모두 켜져 있다. 어디부터 보겠는가? 원래 이메일은 어떻게 찾겠는가?
2. 로그인 실패 알림이 울렸다. 지표를 `error`별로 나눠 보니 `user_not_found`가 대부분이다. 무슨 일이 벌어지고 있을까? 이벤트에서 이어서 확인할 것 두 가지를 들어 보라.
3. 동료가 "토큰 갱신도 저장해 두면 조사할 때 좋지 않을까"라고 한다. 얻는 것과 잃는 것을 들어 답해 보라.

**답 가이드**
1. 두 목록을 모두 그 사용자의 ID로 찾는다. 계정 콘솔에서 바꿨다면 사용자 이벤트에 `UPDATE_PROFILE`이 있고, 그 안의 `previous_email`이 원래 이메일이다. 본인이 한 일이 아니라면 바로 앞의 `LOGIN`에서 IP를 본다. 관리자가 바꿨다면 관리 이벤트에 있고, 바꾼 사람과 IP가 함께 나온다. 여기에는 바꾼 뒤의 값만 있으므로 원래 이메일은 앞선 관리 이벤트의 `Representation`이나 DB 백업에서 찾는다.
2. 없는 아이디로 로그인을 시도하고 있다. 다른 서비스에서 새어 나간 목록을 돌리는 공격일 가능성이 크다. `LOGIN_ERROR`의 IP를 보고 막을 주소가 있는지 확인하고, 같은 IP에서 성공한 `LOGIN`이 있는지 찾는다. 있다면 그 계정의 세션을 끊고 비밀번호를 바꾸게 한다.
3. 훔친 리프레시 토큰이 언제까지, 어느 주소에서 쓰였는지 볼 수 있게 된다. 대신 사람마다 5분에 한 건씩 생겨 이벤트의 대부분을 차지하고, 접속 주소라는 개인정보도 그만큼 는다. 늘 켜 두기보다 보관 기간을 짧게 잡거나, 바깥 로그 저장소로만 보내는 편이 낫다.
:::

## 다음 챕터

[30장](/study/keycloak/30-upgrade)에서는 새 판으로 올린다. 여기서 만든 지표와 알림은 올린 뒤에 무엇이 달라졌는지 견주는 기준이 된다.
