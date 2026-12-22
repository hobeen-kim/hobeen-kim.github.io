---
title: "데이터베이스와 성능"
description: "민지 한 사람의 정보를 DB에서 직접 찾아보고, 로그인과 토큰 갱신이 DB와 CPU를 얼마나 쓰는지 따져 연결 수와 서버 크기를 정한다."
date: 2026-12-22
tags: [Keycloak, PostgreSQL, 성능, 커넥션 풀]
prev: /study/keycloak/25-kubernetes-operator
next: /study/keycloak/27-admin-api
---

# 데이터베이스와 성능

::: info 학습 목표
- 사용자 한 명의 비밀번호, 역할, 세션이 어느 테이블에 있는지 찾아볼 수 있다.
- Keycloak의 대수와 DB의 한도로 연결 수를 계산할 수 있다.
- 토큰 수명이 DB에 쓰는 양을 어떻게 바꾸는지 설명할 수 있다.
- 느린 로그인의 원인이 CPU, 연결 대기, 쿼리 가운데 어디인지 진단할 수 있다.
- 공식 수치로 필요한 CPU를 어림할 수 있다.
:::

::: tip 시작하기 전에
세션이 DB에 저장되는 까닭은 [24장](/study/keycloak/24-clustering)에 있다. 여기서는 그 대가가 얼마나 되는지 잰다. 예제는 2장에서 띄운 실습 서버와 PostgreSQL 18로 돌렸다.
:::

수확이 시작된 월요일 아침 6시, 작업자 3천 명이 한꺼번에 새싹농장 앱을 열었다. 로그인 화면이 몇 초씩 멈췄고, 소라는 DB 서버부터 두 배로 키우자고 했다. 로그인이 느리니 DB가 느린 것이라고 본 것이다.

맞는 처방인지 알려면 두 가지를 알아야 한다. 로그인할 때 Keycloak이 DB에서 무엇을 읽고 쓰는지, 그리고 DB 말고 또 어디에 시간을 쓰는지다. 먼저 DB를 열어 보자.

## 1. 민지 한 사람은 어느 테이블에 있나

Keycloak 26.8은 PostgreSQL에 테이블을 101개 만든다. 다 알 필요는 없다. 사용자 한 명을 따라가 보면 운영하면서 마주칠 테이블이 거의 다 나온다. 실습 DB에서 민지를 찾아본다.

```bash
docker compose exec db psql -U keycloak keycloak -c "
  select u.id, u.username, u.email, u.enabled
  from user_entity u join realm r on r.id = u.realm_id
  where r.name = 'saessak' and u.username = 'minji'"
```

```text
                  id                  | username |         email         | enabled
--------------------------------------+----------+-----------------------+---------
 0cce490b-bda0-46db-b3c6-c698740f1388 | minji    | minji@saessak.example | t
```

맨 앞의 긴 값이 민지의 ID이고, 토큰의 `sub`에 적히는 값이 바로 이것이다. 그런데 이 줄에는 비밀번호도 역할도 없다. 나머지 정보는 다른 테이블에 흩어져 있고, `user_id`라는 칸에 이 ID를 적어 민지의 것임을 나타낸다.

![user_entity의 ID를 가운데 두고 자격 증명, 역할과 그룹, 세션 테이블이 user_id로 이어진 관계도](/images/study-keycloak/26-user-tables-light.png)
![user_entity의 ID를 가운데 두고 자격 증명, 역할과 그룹, 세션 테이블이 user_id로 이어진 관계도](/images/study-keycloak/26-user-tables-dark.png)

화살표에 적힌 이름이 두 테이블을 잇는 칸이다. 대부분은 `user_id`로 바로 이어지고, 앱마다 한 줄씩 생기는 `offline_client_session`만 로그인 세션을 한 번 거친다.

테이블은 쓰이는 때에 따라 세 무리로 나뉜다. 위의 두 무리는 관리자나 본인이 무언가를 바꿀 때만 달라지고, 맨 아래 무리는 로그인할 때마다 늘어난다. 이 차이가 뒤에서 볼 성능 이야기의 바탕이다.

[7장](/study/keycloak/07-users-credentials)과 [8장](/study/keycloak/08-roles-groups)에서 한 대로 지역 코드를 주고 농장 두 곳의 그룹에 넣은 다음, 브라우저로 새싹농장 웹과 수확일지에 로그인하고 휴대폰 앱에는 오프라인 토큰을 내줬다. 그런 뒤에 민지에게 딸린 줄을 세어 보면 이렇다.

| 테이블 | 줄 수 | 담긴 것 |
|---|---:|---|
| `credential` | 1 | 비밀번호 |
| `federated_identity` | 0 | 이어 둔 소셜 계정이 없다 |
| `user_role_mapping` | 1 | 모두가 받는 기본 역할 묶음 |
| `user_group_membership` | 2 | 두 농장의 `owners` 그룹 |
| `user_attribute` | 1 | 지역 코드 `KR-47` |
| `user_consent` | 1 | 수확일지에 한 동의 |
| `offline_user_session` | 2 | 브라우저의 로그인, 앱의 로그인 |
| `offline_client_session` | 3 | 로그인한 앱 셋 |

민지가 카카오 계정을 이으면 `federated_identity`에, OTP를 등록하면 `credential`에 줄이 하나 는다. 비밀번호가 든 줄의 속은 7장 2절에서 이미 열어 봤다. 원래 글자는 없고 소금과 해시, 계산한 방식만 있었다. 로그인할 때마다 Keycloak이 그 계산을 한 번 되풀이한다는 것을 기억해 두자. 6절에서 다시 만난다.

그런데 이상한 점이 하나 있다. 민지는 농장주인데 `user_role_mapping`에 `farm-owner`가 없다. 그 역할은 그룹을 한 번 거쳐야 나온다.

```sql
select p.name as farm, g.name as "group", r.name as role
from user_group_membership m
join keycloak_group g on g.id = m.group_id
join keycloak_group p on p.id = g.parent_group
join group_role_mapping gr on gr.group_id = g.id
join keycloak_role r on r.id = gr.role_id
where m.user_id = '0cce490b-bda0-46db-b3c6-c698740f1388';
```

```text
   farm    | group  |    role
-----------+--------+------------
 east-farm | owners | farm-owner
 west-farm | owners | farm-owner
```

8장에서 역할을 사람이 아니라 그룹에 붙였으니, DB에서도 역할은 그룹에 달려 있다. 이처럼 한 사람의 사정을 알려면 테이블을 여럿 건너야 한다. 합성 역할까지 펼치면 더 길어진다. 콘솔과 Admin API는 이 길을 대신 따라가 답을 모아 준다.

### 보기만 하고 고치지 않는다

DB를 열 수 있게 되면 SQL로 바로 고치고 싶어진다. 두 가지 까닭으로 그러면 안 된다.

첫째, Keycloak은 한 번 읽은 사용자와 설정을 메모리에 두고 DB에 다시 묻지 않는다. Keycloak을 거쳐 바꾸면 메모리에 든 것도 함께 버리고 다른 서버에도 알리지만([24장](/study/keycloak/24-clustering) 2절), SQL로 바꾼 것은 알 길이 없다. DB에서 역할을 지워도 토큰에는 한동안 그 역할이 계속 담긴다(추론).

둘째, 딸린 줄이 저절로 지워지지 않는다. 이 DB의 외래 키 78개 가운데 부모를 지울 때 자식까지 지우도록 걸린 것은 5개뿐이고, 사용자 쪽에는 하나도 없다. 세션 테이블에는 외래 키조차 없다. 딸린 줄을 순서대로 지우는 일은 Keycloak이 맡는다. 시험 삼아 만든 사용자를 Admin API로 지웠더니 비밀번호, 역할, 그룹, 속성, 세션이 한꺼번에 사라졌다.

그래서 DB는 들여다보는 곳으로만 쓰고, 바꾸는 일은 관리 콘솔이나 [27장](/study/keycloak/27-admin-api)의 Admin API로 한다.

## 2. 연결 수 정하기

Keycloak은 DB가 필요해지면 연결을 하나 빌려 쓰고 돌려준다. 연결을 새로 맺는 데 시간이 들기 때문에, 맺어 둔 연결을 모아 놓고 돌려쓴다. 이 모음이 **커넥션 풀**(connection pool)이다. 원리는 [데이터베이스 스터디 22장](/study/database/22-connection-partition-replication)에 있으니, 여기서는 몇 개로 정할지만 본다.

기본값은 서버 한 대에 최대 100개다. 넉넉해 보이지만 받아 주는 쪽도 봐야 한다. PostgreSQL의 한도(`max_connections`)는 기본 100개이고, 그 가운데 3개는 DB 관리자 몫으로 남겨 둔다. 한 대를 더 늘려 세 대가 됐다고 하자. 저마다 100개까지 열겠다고 하면 300개다.

이 어긋남은 평소에 드러나지 않는다. 풀은 처음부터 다 채우지 않고 필요한 만큼만 연결을 늘린다. 한가할 때는 몇 개로 충분하다가, 로그인이 몰리는 아침에 세 대가 함께 늘리기 시작하고, 97개를 넘는 순간부터 DB가 새 연결을 거절한다. 가장 바쁜 때에 터지는 것이다.

그래서 연결 수는 미리 계산해 고정한다. 계산은 간단하다. 한꺼번에 떠 있을 수 있는 Keycloak의 대수에 풀의 크기를 곱하고, 백업이나 점검에 쓸 몫을 더한 값이 DB의 한도보다 작아야 한다.

![Keycloak 세 대가 스레드 50개로 요청을 받아 연결 풀 30개씩으로 PostgreSQL에 닿는 모습](/images/study-keycloak/26-connections-light.png)
![Keycloak 세 대가 스레드 50개로 요청을 받아 연결 풀 30개씩으로 PostgreSQL에 닿는 모습](/images/study-keycloak/26-connections-dark.png)

그림처럼 세 대가 30개씩 쓰면 90개라 한도 안에 든다. 다만 수정판을 올리느라 한 대씩 바꾸는 동안 네 대가 함께 뜬다면 120개가 된다. 그럴 계획이면 풀을 20개로 줄이거나 `max_connections`를 150으로 올린다.

30은 [공식 배치 예](https://www.keycloak.org/high-availability/single-cluster/deploy-keycloak)에서 가져온 값이다. 100보다 한참 적은데도 초당 요청 수백 건을 받을 수 있다고 적혀 있다. 요청의 대부분이 메모리에 있는 것만으로 끝나 DB까지 가지 않기 때문이다. 로그인처럼 DB에 적어야 하는 요청도 연결을 잠깐 쓰고 바로 돌려준다. 실습 서버를 여럿이 35분 동안 쓴 뒤에 봤더니 연결을 빌린 횟수는 19,924번인데, 한꺼번에 빌려 간 것은 많아야 4개였다.

수를 정했으면 처음 크기, 최소, 최대를 모두 같게 둔다.

```bash
kc.sh start --optimized \
  --db-pool-initial-size=30 --db-pool-min-size=30 --db-pool-max-size=30
```

이렇게 하면 뜰 때 30개를 모두 맺어 두므로 바쁜 순간에 연결을 새로 맺느라 기다리지 않는다. 연결마다 쌓이는 쿼리 준비 결과도 버리지 않고 다시 쓴다([공식 문서](https://www.keycloak.org/high-availability/single-cluster/concepts-database-connections)). 계산이 틀렸을 때 월요일 아침이 아니라 서버를 띄우는 날 바로 알게 되는 것도 이득이다.

### 기다리는 요청이 보일 때

요청 하나는 작업 스레드 하나가 맡아 처리한다. 작업 스레드는 CPU가 12개 이하면 최대 50개다. 스레드 50개가 연결 30개를 나눠 쓰므로, 한꺼번에 DB가 필요해지면 20개는 줄을 선다. 줄을 선 수는 지표 `agroal_awaiting_count`에 나온다. Agroal은 Keycloak이 쓰는 커넥션 풀의 이름이다.

이 값이 자주 0보다 커진다고 풀부터 키우면 줄이 DB 안으로 옮겨 갈 뿐이다. [공식 문서](https://www.keycloak.org/observability/metrics-for-troubleshooting-database)는 다른 둘을 먼저 권한다. 하나는 `--http-pool-max-threads`로 스레드를 연결 수에 맞추는 것이다. 어차피 줄을 설 요청이라면 DB 앞이 아니라 문 앞에서 기다리게 한다. 다른 하나는 캐시가 작아 같은 것을 거듭 읽고 있지 않은지 보는 것인데, 이것은 5절에서 다룬다.

## 3. 로그인할 때마다 DB에 적는 것

24장에서 서버를 죽여도 로그인이 풀리지 않는 것을 봤다. 세션을 DB에 적어 두기 때문이었고, 적는 데는 값이 든다. 민지의 세션을 꺼내 보자.

```sql
select s.user_session_id, s.offline_flag,
       to_timestamp(s.created_on)::timestamp(0) as created,
       string_agg(c.client_id, ', ') as clients
from offline_user_session s
join offline_client_session o
  on o.user_session_id = s.user_session_id and o.offline_flag = s.offline_flag
join client c on c.id = o.client_id
where s.user_id = '0cce490b-bda0-46db-b3c6-c698740f1388'
group by 1, 2, 3;
```

```text
     user_session_id      | offline_flag |       created       |         clients
--------------------------+--------------+---------------------+-------------------------
 Pw6kE0BDqNpCGObP-gGn6iNA | 0            | 2026-12-22 02:11:18 | harvest-diary, farm-web
 _U03VR7u2hLXgsGnjqHqjpND | 1            | 2026-12-22 02:11:19 | farm-app
```

테이블 이름에 `offline`이 붙어 있지만 브라우저의 보통 로그인도 여기에 있다. `offline_flag`가 0이면 보통 세션, 1이면 오프라인 세션이다. 로그인 한 번이 `offline_user_session`의 한 줄이고, 그 로그인으로 쓰는 앱마다 `offline_client_session`에 한 줄이 붙는다. [3장](/study/keycloak/03-core-concepts)에서 본 사용자 세션과 클라이언트 세션이 이 두 테이블에 있다.

### 로그인 한 번에 오가는 SQL

이 두 줄을 적느라 DB와 얼마나 오가는지, 개발 모드의 서버에 SQL 로그를 켜고 세어 봤다. 화면 없이 비밀번호로 토큰을 바로 받는 요청이고, 이벤트 저장은 껐다.

| 언제 | 읽기 | 쓰기 |
|---|---:|---:|
| 서버를 켠 뒤 첫 로그인 | 77 | 2 |
| 같은 사용자의 두 번째 로그인 | 3 | 2 |
| 토큰 갱신 | 4 | 2 |

첫 로그인이 읽은 77번은 클라이언트, 스코프, 매퍼, 사용자처럼 잘 바뀌지 않는 정보다. 한 번 읽으면 메모리에 두므로 두 번째 로그인은 세션 테이블 둘만 건드린다. 막 켠 서버가 느리다가 곧 빨라지는 까닭이 이것이고, 성능을 잴 때 처음 몇 분을 빼는 까닭도 같다.

읽기는 이렇게 줄어들지만 쓰기는 줄지 않는다. 로그인은 두 줄을 넣고, 갱신은 그 두 줄의 마지막 사용 시각을 고친다.

![로그인하면 세션 두 줄이 생기고, 5분마다 갱신하며 고쳐지고, 만료되면 Keycloak이 지우는 순서](/images/study-keycloak/26-session-life-light.png)
![로그인하면 세션 두 줄이 생기고, 5분마다 갱신하며 고쳐지고, 만료되면 Keycloak이 지우는 순서](/images/study-keycloak/26-session-life-dark.png)

그림의 5번이 가장 자주 일어난다. 액세스 토큰의 수명이 5분이라, 앱을 계속 쓰는 사람은 5분마다 한 번씩 갱신한다. 준호가 여덟 시간 일하면 로그인은 한 번이지만 갱신은 96번이다. DB에 쓰는 일은 거의 다 갱신에서 나온다.

작업자 3천 명이 모두 앱을 쓰고 있다면 갱신은 초당 10번이다. [공식 문서](https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing)는 로그인, 로그아웃, 갱신을 합쳐 초당 100번이면 DB에 쓰기 1,400 IOPS와 vCPU 0.35~0.7개를 잡으라고 한다. AWS의 Aurora PostgreSQL을 여러 가용 영역에 걸쳐 두고 잰 값이다. IOPS는 디스크가 1초에 읽거나 쓰는 횟수이고, vCPU는 클라우드에서 CPU를 빌리는 단위다. 새싹농장이라면 140 IOPS와 vCPU 0.07개라, 이 정도로 DB 서버를 두 배로 키울 일은 없다.

대신 토큰 수명을 바꿀 때는 이 계산을 다시 한다. 액세스 토큰을 5분에서 1분으로 줄이면 갱신이 다섯 배가 되고 DB에 쓰는 양도 다섯 배가 된다. 수명을 정하는 기준은 [10장](/study/keycloak/10-sessions-tokens)에 있다.

### 잃어도 되는 것은 덜 기다린다

DB는 보통 디스크에 다 적힌 것을 확인하고서야 "저장했다"고 답한다. PostgreSQL에서 Keycloak은 세션이나 이벤트만 바꾼 저장에는 이 확인을 기다리지 않는다([공식 문서](https://www.keycloak.org/server/db)). 그만큼 응답이 빨라지고, 대신 DB가 갑자기 죽으면 마지막 순간의 로그인이 사라질 수 있다. 그 사람은 다시 로그인하면 된다.

로그아웃은 예외다. 끊은 세션이 DB가 되살아나면서 함께 살아나면 안 되므로, 디스크에 적힌 것을 확인하고 나서 답한다.

### 만료된 세션은 스스로 치운다

토큰을 갱신하지 않은 채 30분이 지나면 세션이 만료된다. 그 줄은 언제 사라질까? 유휴 시간을 1분으로 줄인 Realm에 로그인해 두고 지켜봤다.

- 72초 뒤: 갱신을 요청하니 `400 Token is not active`로 거절됐다. 줄은 DB에 그대로 있었다.
- 413초 뒤: 두 줄이 모두 사라졌다.

만료된 세션은 그 순간부터 통하지 않고, 줄은 나중에 치워진다. Keycloak은 3분마다 돌며 만료된 지 3분이 넘은 줄을 지운다. 여러 대라면 Realm을 나눠 맡으므로 같은 일을 겹쳐 하지 않는다.

::: warning 세션을 SQL로 지우지 않는다
세션 테이블이 크다고 만료된 것을 직접 골라 지우려는 사람이 있다. 지금 로그인한 사람의 세션도 같은 테이블에 있다. 게다가 이 테이블의 시각은 이벤트와 달리 밀리초가 아니라 초라서, 단위를 헷갈리면 살아 있는 세션까지 모두 만료로 보인다. 그대로 지우면 전원이 로그아웃된다.
:::

치우는 일을 Keycloak이 하는데도 테이블이 계속 커진다면, 지울 줄이 남은 것이 아니라 살아 있는 줄이 많은 것이다. `offline_flag`별로 세어 보면 어느 쪽인지 보인다. 1이 많으면 오프라인 세션이 쌓이고 있다. 기본값으로 30일 동안 쓰지 않아야 끝나므로, 로그인할 때마다 `offline_access`를 요청하는 앱이 있으면 금세 불어난다. 그 앱이 정말 오프라인 토큰이 필요한지 [10장](/study/keycloak/10-sessions-tokens)의 기준으로 다시 본다.

## 4. 느린 요청 찾기

"로그인이 느리다"는 말만으로는 어디가 느린지 알 수 없다. 로그인 요청이 시간을 쓰는 곳은 크게 셋이다. 비밀번호 해시를 계산하는 CPU, 연결을 기다리는 줄, DB가 쿼리를 처리하는 시간이다. 앞의 둘은 지표로 바로 가려지므로 쿼리는 마지막에 의심한다.

| 느린 곳 | 보이는 모습 | 볼 절 |
|---|---|---|
| CPU | `process_cpu_usage`가 1에 가깝다 | 6절 |
| 연결을 기다리는 줄 | `agroal_awaiting_count`가 0보다 크다 | 2절 |
| 쿼리 | 둘 다 한가한데 느리다 | 이 절 |

지표를 모으고 그래프로 보는 법은 [29장](/study/keycloak/29-events-monitoring)에 있다.

쿼리가 느린 것 같으면 Keycloak에게 먼저 물어본다. Keycloak은 정해 둔 시간보다 오래 걸린 SQL을 로그에 남긴다. 다만 기본값이 10초라, 로그인을 3초씩 멈추게 하는 쿼리는 조용히 지나간다. 문제를 찾는 동안은 1초로 낮춘다.

```bash
kc.sh start --optimized --db-log-slow-queries-threshold=1000 --db-debug-jpql=true
```

로그의 `org.hibernate.SQL_SLOW`에 `Slow query took`으로 시작하는 줄이 나온다. 둘째 옵션은 SQL 앞에 Keycloak 코드의 어느 쿼리에서 나온 것인지 주석을 붙여 준다. DB 쪽 기록에도 이 주석이 보여서, 긴 SQL이 무슨 일을 하던 것인지 짐작하기 쉬워진다.

찾은 SQL이 왜 느린지는 DB에서 본다. `pg_stat_statements`로 시간을 많이 쓴 쿼리를 고르는 법은 [DB 성능 최적화 스터디 1장](/study/db-optimization/01-slow-query)에 있다. 그 쿼리를 DB가 어떤 순서로 처리하는지는 실행 계획에 나오고, 읽는 법은 [데이터베이스 스터디 14장](/study/database/14-execution-plan)에 있다.

### 인덱스를 더하기 전에

로그인에 쓰는 길에는 이미 인덱스가 있다. 26.8.4가 만든 것 가운데 자주 쓰이는 것만 옮기면 이렇다.

| 찾는 일 | 테이블 | 인덱스의 칸 |
|---|---|---|
| 아이디로 로그인 | `user_entity` | `realm_id`, `username` |
| 이메일로 로그인 | `user_entity` | `email` |
| 역할 읽기 | `user_role_mapping` | `user_id` |
| 한 사람의 세션 | `offline_user_session` | `user_id`, `realm_id` |
| 한 사람의 이벤트 | `event_entity` | `user_id`, `type`, `event_time` |

그러니 로그인이 느리다고 인덱스부터 더할 일은 드물다. 있어야 할 인덱스가 빠진 때는 있다. 판을 올릴 때 줄이 30만 개가 넘는 테이블에는 인덱스를 바로 만들지 않고 미룬다. 만드는 동안 서비스가 멈추기 때문이다. 26.8부터는 서버가 뜬 다음 스스로 만들지만([공식 문서](https://www.keycloak.org/docs/latest/upgrading/index.html#migrating-to-26-8-0)), 그 전 판은 만들 SQL을 로그에 적어 주기만 했다. 판을 올린 날부터 느려졌다면 그 로그를 찾아본다.

## 5. 사용자가 많아지면

사용자가 1만 명에서 백만 명이 돼도 로그인은 거의 느려지지 않는다. 느려지는 것은 검색이다.

실습 DB와 똑같은 테이블과 인덱스를 따로 만들어 사용자 5만 명을 넣고, DB가 민지 한 명을 찾으려고 몇 줄을 읽는지 실행 계획으로 봤다.

| Admin API 요청 | 읽은 줄 수 |
|---|---:|
| `GET /users?username=minji&exact=true` | 1 |
| `GET /users?search=minji` | 50,001 |

로그인은 첫째 줄과 같은 방법으로 사람을 찾는다. 아이디가 정확히 같은 사람을 인덱스로 찾으니 사용자가 늘어도 읽는 줄은 그대로다. `search`는 아이디, 이메일, 이름, 성 네 칸을 한꺼번에 뒤지고 앞부분만 같아도 맞는 것으로 본다. 이름과 성에는 인덱스가 없어서 Realm의 사용자를 처음부터 끝까지 읽는다. 관리 콘솔의 검색 칸이 보내는 요청도 이것이다.

사람이 콘솔에서 가끔 찾는 정도라면 괜찮다. 문제는 코드다. 회원 번호로 사용자를 찾는 배치가 `search`를 쓰면 사용자가 늘수록 함께 느려진다. 코드에서는 `exact=true`를 붙여 아이디나 이메일로 찾는다.

### 캐시를 키울 때

메모리에 두는 양에는 한도가 있다. 기본으로 서버마다 사용자는 `users` 캐시에, 클라이언트와 역할과 스코프는 `realms` 캐시에 1만 개씩 둔다. 하루에 5만 명이 쓰는 서비스라면 사용자 캐시가 넘친다. 넘치면 오래 안 쓴 것부터 버리고, 그 사람이 다시 오면 DB에서 또 읽는다.

키울 때가 됐는지는 지표 둘로 본다. `vendor_statistics_hit_ratio{cache="users"}`는 찾던 것이 메모리에 있던 비율이고, `vendor_statistics_evictions{cache="users"}`는 자리가 없어 버린 수다. 비율이 낮고 버린 수가 계속 는다면 `--cache-embedded-users-max-count`를 올린다. 비율만 낮고 버린 수는 그대로라면 막 켠 서버이거나 처음 오는 사람이 많은 것이라, 키워도 달라지지 않는다.

클라이언트가 아주 많을 때는 공식 문서에 계산법이 있다. 한꺼번에 쓰이는 클라이언트가 2,500개를 넘으면 `users`는 그 수의 두 배, `realms`는 네 배로 잡는다. 캐시가 커지면 메모리도 더 쓰므로 6절의 메모리도 함께 다시 본다.

### 한꺼번에 들여올 때

옛 시스템의 회원 백만 명을 비밀번호 원문과 함께 넣는다고 하자. Keycloak은 받은 비밀번호를 한 명씩 해시해야 한다. 해시는 일부러 느리게 만든 계산이라, 6절의 공식 수치로 어림하면 vCPU 하나로 열여덟 시간 반이 걸린다. DB에 넣는 시간은 빼고 계산하는 데만 드는 시간이다.

그래서 많이 옮길 때는 옛 해시를 그대로 넣고 다음 로그인 때 바꾸게 한다. 방법은 [7장](/study/keycloak/07-users-credentials) 3절에 있다.

## 6. 부하 재 보기

이제 소라의 제안으로 돌아간다. 로그인이 몰릴 때 먼저 닳는 것은 무엇일까? [25장](/study/keycloak/25-kubernetes-operator) 5절에서 Pod의 크기를 정할 때 쓴 [공식 수치](https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing)를 다시 꺼내 보면 답이 나온다. vCPU 하나가 1초에 맡는 것은 비밀번호 로그인이면 15번, 토큰 갱신이면 120번이었다.

로그인 한 번이 갱신 여덟 번만큼 CPU를 쓰는 셈이다. 비밀번호 해시 때문이다. 훔친 해시를 풀기 어렵게 하려고 일부러 무겁게 만든 계산을 로그인할 때마다 되풀이한다. 실습 서버에서도 차이는 비슷했다. 열두 번씩 재 보니 비밀번호를 내는 요청은 가운뎃값이 31밀리초, 갱신은 4밀리초였다.

이 수로 월요일 아침을 계산해 보자. 갱신은 3절에서 본 초당 10번이다.

| 3천 명이 몰린 시간 | 초당 로그인 | 필요한 vCPU | 여유를 더하면 |
|---|---:|---:|---:|
| 10분 | 5 | 0.4 | 1.0 |
| 1분 | 50 | 3.4 | 8.5 |

여유는 공식 문서를 따라 150%를 더 얹었다. 갑자기 몰리거나 한 대가 빠졌을 때를 위한 몫이다. 같은 3천 명인데도 10분에 나눠 오느냐 1분에 몰리느냐에 따라 여덟 배가 차이 난다. 서버의 크기를 정하는 것은 사용자 수가 아니라 가장 붐비는 1분이다.

DB는 어떨까? 가장 붐비는 1분에 DB가 받는 것은 초당 로그인 50번과 갱신 10번이다. 3절의 수치로 계산하면 vCPU 0.4개쯤이면 된다. 그러니 키울 것은 DB가 아니라 Keycloak의 CPU였다. 한 대를 키워도 되고 대수를 늘려도 된다. 대수를 늘린다면 2절의 연결 수를 다시 계산한다.

해시를 가볍게 바꾸면 CPU가 덜 들지만, 그만큼 훔친 해시를 풀기도 쉬워지므로 성능 때문에 손대지 않는다. 비밀번호를 쓰지 않는 로그인은 이 계산에서 빠진다. 소셜 로그인이나 Passkey를 쓰는 사람이 많으면 필요한 CPU는 표보다 적다(추론).

### 메모리는 두 값이 있다

메모리는 공식 자료끼리도 값이 다르다. 25장에서 본 것처럼 Operator는 비워 두면 요청 1,700MiB에 한도 2GiB를 넣는다. 크기를 정하는 문서는 더 작게 잡는다. 세션 1만 개를 캐시에 둔 서버 한 대가 1,250MB를 쓰니 한도를 1,360MB로 두라고 한다. 처음에는 넉넉한 쪽으로 두고, 며칠 동안의 실제 사용량을 보며 줄인다.

### 직접 재기

공식 수치는 출발점이다. 스스로 넣은 확장, LDAP처럼 느린 바깥 시스템, DB까지의 거리는 저마다 다르므로 결국 재 봐야 한다. Keycloak 팀이 쓰는 도구가 [keycloak-benchmark](https://www.keycloak.org/keycloak-benchmark/benchmark-guide/latest/)로 공개돼 있다. 로그인 화면을 열고, 비밀번호를 내고, 토큰을 받고, 갱신하는 흐름을 그대로 흉내 낸다. 3천 명 가운데 초당 다섯 명씩 10분 동안 들어오게 하려면 이렇게 부른다.

```bash
bin/kcb.sh --scenario=keycloak.scenario.authentication.AuthorizationCode \
  --server-url=https://auth-test.saessak.example \
  --realm-name=realm-0 --users-per-realm=3000 \
  --users-per-sec=5 --refresh-token-count=8 --refresh-token-period=2 \
  --measurement=600
```

`realm-0`은 시험용 Realm의 이름이다. 함께 나오는 dataset 모듈을 시험 서버에 넣으면 이런 이름의 Realm과 사용자, 클라이언트를 원하는 만큼 만들어 준다.

재는 순서는 이렇다.

1. 운영과 크기가 같은 시험 서버와 DB를 따로 띄운다. 운영 서버에 부하를 걸지 않는다.
2. 사용자와 클라이언트를 실제만큼 만든다. 한 명으로만 재면 늘 캐시에서 찾으므로 실제보다 좋게 나온다.
3. 몇 분 돌려 캐시를 채운 다음부터 잰다.
4. 초당 사용자 수를 조금씩 올리며 4절의 세 지표를 본다. 가장 먼저 한계에 닿는 것이 다음에 늘릴 것이다.

한계를 넘긴 뒤의 모습도 정해 둔다. Keycloak은 기본으로 처리하지 못한 요청을 끝없이 줄 세운다. 기다리던 사람은 화면을 닫고 다시 누르고, 줄은 더 길어진다. `--http-max-queued-requests=1000`처럼 줄의 길이를 정하면 넘친 요청에는 바로 503을 준다. 초당 200건을 처리하는 서버라면 맨 뒤의 사람도 5초쯤 기다리면 된다([공식 문서](https://www.keycloak.org/high-availability/single-cluster/concepts-threads)).

::: tip 핵심 정리
- 사용자의 정보는 `user_entity`의 ID로 이어진 여러 테이블에 나뉘어 있다. DB는 들여다보기만 하고, 바꾸는 일은 콘솔이나 Admin API로 한다.
- 연결 수는 한꺼번에 뜨는 대수에 풀 크기를 곱해 DB의 한도와 견준다. 처음, 최소, 최대를 같게 둔다.
- 로그인과 갱신은 저마다 DB의 두 줄을 쓴다. 대부분은 갱신에서 나오므로 토큰 수명을 줄이면 쓰는 양이 는다.
- 만료된 세션은 Keycloak이 3분마다 치운다. SQL로 지우지 않는다.
- 로그인이 몰릴 때 먼저 닳는 것은 대개 비밀번호 해시를 계산하는 CPU다. 크기는 사용자 수가 아니라 가장 붐비는 1분으로 정한다.
:::

::: details 확인 문제
1. Keycloak 두 대를 기본 설정으로 띄웠고 PostgreSQL의 `max_connections`도 기본값이다. 평소에는 멀쩡한데 월요일 아침마다 일부 요청이 DB 연결 오류로 실패한다. 왜 월요일 아침에만 그럴까? 무엇을 바꾸겠는가?
2. 보안 담당자가 액세스 토큰의 수명을 5분에서 1분으로 줄이자고 한다. 작업자 3천 명이 앱을 계속 쓰고 있을 때 DB와 CPU에는 무엇이 얼마나 달라지는가?
3. 서버를 다시 띄운 직후 로그인이 느렸는데 10분 뒤에는 괜찮아졌다. 동료가 느린 쿼리에 인덱스를 더하자고 한다. 뭐라고 답하겠는가?

**답 가이드**
1. 풀은 필요할 때만 늘어나므로 한가할 때는 문제가 드러나지 않는다. 몰리는 아침에 두 대가 함께 연결을 늘리다가 DB가 받아 주는 97개를 넘긴다. 대수에 풀 크기를 곱한 값이 한도 안에 들도록 풀을 줄이고(예: 30), 처음과 최소와 최대를 같게 둔다. 그러면 계산이 틀렸을 때 서버를 띄우는 날 알 수 있다.
2. 갱신이 초당 10번에서 50번으로 는다. DB에 쓰는 양은 공식 수치로 140 IOPS에서 700 IOPS가 되고, Keycloak의 CPU는 갱신에만 vCPU 0.4개쯤을 쓴다. 감당할 수 있는 양이지만 공짜는 아니므로, 얻는 것과 견줘 정한다.
3. 막 켠 서버는 캐시가 비어 있어 클라이언트와 스코프까지 모두 DB에서 읽는다. 실습에서는 첫 로그인이 79번, 두 번째가 5번이었다. 저절로 나아지는 일이니 인덱스를 더할 까닭이 없다. 재 보려면 몇 분 데운 뒤에 잰다.
:::

## 다음 챕터

[27장](/study/keycloak/27-admin-api)에서는 콘솔에서 하던 일을 Admin API와 Terraform으로 옮긴다. 이 장에서 미뤄 둔 "SQL 대신 쓸 것"이 거기에 있다.
