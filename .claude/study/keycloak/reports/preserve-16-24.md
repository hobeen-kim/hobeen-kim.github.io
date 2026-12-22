# 옛 16, 17장과 19~24장에서 빠진 말 판정

- 견준 것: 옛 글 16, 17, 19~24장(커밋 `fbc133f16`)과 지금 글 1~31장, 부록. `preserve-keycloak.txt`의 목록(200건)에, 옛 글을 직접 읽고 찾은 한글로만 적힌 사실과 `review-09-16.md`, `review-17-24.md`의 "살릴 것"을 더했다
- 결과: 되살림 2묶음, 틀려서 뺌 45묶음, 나머지는 일부러 뺌이거나 다른 장으로 옮긴 것과 이름만 바뀐 것
- 자리는 지금 글의 "장, 절"이다. 맡지 않은 장에 되살릴 것은 없다

## 옛 16장 커스텀 Authenticator (새 21장)

- 사번을 확인한 뒤 부서를 속성에 저장하는 예제: **틀려서 뺌**. 넣은 사번이 로그인하는 사람의 것인지 견주지 않아 남의 부서가 토큰에 실렸다. 새 글은 무엇과 견줄지부터 정한다(21장 1절)
- "설정이 null일 걱정은 기본값이 없애 준다": **틀려서 뺌**. 저장하지 않으면 null이고 로그인이 모두 막힌다(21장 4절)
- `setError("missingEmployeeNumber")`만 있고 문구 파일이 없던 것: **틀려서 뺌**. 문구를 넣는 자리까지 21장 3절에 있다
- `forceChallenge`, `failure`, `attempted()`의 뜻: **틀려서 뺌**. 셋 다 실제와 달랐다. 새 글은 예제가 정말 부르는 `challenge`, `failureChallenge`, `success`만 이야기로 푼다(21장 2절)
- `ProviderConfigProperty`의 setter 이어 부르기: **틀려서 뺌**. setter가 값을 돌려주지 않는다
- `Requirement`의 표, 기본 흐름을 복사해 고치는 순서, `Conditional` 하위 흐름: 14장 1~4절로 옮김
- `org.keycloak.authentication`의 DEBUG 로그: 부록 "자주 만나는 오류"의 첫머리로 옮김
- 폼 없이 JSON으로 답하는 단계: 일부러 뺌. 비밀번호를 앱이 직접 받는 흐름(Direct access grants)에 쓰는 것이고, 새 스터디는 그 흐름을 닫으라고 한다(5장)
- `LoginFormsProvider`, `setAttribute`: 일부러 뺌. 예제에 필요한 `setError`와 `createForm`만 남겼다
- `EmployeeApiClient`, `employee-form.ftl`, HR API: 이름만 바뀜(`employee-number.ftl`, 사번 속성). 바깥 시스템을 부를 때의 시간 제한은 22장 6절에 있다
- 부서를 토큰에 싣는 매퍼: 9장 2절로 옮김

## 옛 17장 커스텀 User Storage (새 22장)

- `LegacyUserAdapter`(`AbstractUserAdapterFederatedStorage`)로 붙이기만 하는 예제: **틀려서 뺌**. 그대로 쓰면 로그인이 `Account is not fully set up`으로 막히고, 캐시가 비면 세션이 끊긴다. 새 글은 로그인할 때 하나씩 옮기는 저장소를 만든다(22장 2, 3절)
- `f:<providerId>:<externalId>`와 `sub`: 22장 1절에 있음. 가운데는 Factory의 ID가 아니라 이 연동의 ID라고 바로잡혀 있다
- `UserQueryProvider`를 빼도 로그인은 된다: 22장 2절에 있음
- `ImportedUserValidation`, `UserRegistrationProvider`, `OnUserCache`: 일부러 뺌. 옛 글은 `OnUserCache`를 캐시를 비우는 수단으로 적었는데 그런 것이 아니다
- `remove-imported-users`로 밖에서 지워진 사람을 정리한다: **틀려서 뺌**. 그 연동으로 가져온 사람을 모두 지우는 요청이다. 새 글은 `unlink-users`를 먼저 부르게 한다(22장 5절)
- "캐시된 사용자로 로그인을 허용한다": **틀려서 뺌**. 비밀번호 확인은 캐시에 남지 않는다(22장 4절)
- `USER_STORAGE_FAILURE`: **틀려서 뺌**. 26.8.4의 `EventType`에 없는 이름이다
- 캐시 정책의 이름들(`NO_CACHE`, `EVICT_DAILY`, `EVICT_WEEKLY`): 일부러 뺌. 실제로 고르는 `MAX_LIFESPAN`만 17장 5절과 22장 4절에 있다
- HikariCP 풀: 이름만 바뀜(서버에 이미 든 Agroal, 22장 6절). Realm마다 `init()`에서 만든다는 말은 **틀려서 뺌**
- Circuit Breaker, Resilience4j, JMX: 일부러 뺌. 22장 6절은 기다리는 시간에 끝을 두고 모르는 것을 없다고 답하지 않는 데까지만 다룬다
- 관리자 계정은 LDAP이나 회원 DB에 기대지 않게 따로 둔다: 17장 5절과 31장 4절로 옮김
- `firstResult`, `maxResults`, 회원 수를 상수로 돌려주기: 일부러 뺌. 목록 인터페이스를 만들지 않고, 틀린 수를 돌려주는 권고는 해롭다
- 한 번에 옮기기, 옛 해시 그대로 넣기: 22장 1절, 7장 3절, 26장 5절로 옮김

## 옛 19장 클러스터링 (새 24장)

- "노드가 모두 재시작하면 전원 로그아웃": **틀려서 뺌**. 26.0부터 세션은 DB에 있다. 24장 4절이 옛 글에 나오는 말이라고 짚는다
- 캐시 다섯 가지와 사본 수(`owners=2`): **틀려서 뺌**. 24장 2절의 표가 지금의 구성이다
- 외부 Infinispan 권장, `cache-remote-*`, Hot Rod: **틀려서 뺌**. 적힌 설정으로는 서버가 뜨지 않는다. 그때 나오는 문구는 부록 12절에 있다
- SYNC와 ASYNC를 캐시마다 고르기, `cache-config-file`: **틀려서 뺌**. 기본 캐시의 설정은 정해져 있고 바꾸는 것을 지원하지 않는다
- 떨어진 두 곳의 Active/Passive와 비동기 복제(XSite), RTO와 RPO의 숫자: **틀려서 뺌**. 공식 구성은 가까운 두 곳의 동기 복제다(24장 5절)
- `DENY_READ_WRITES`가 기본이라 다수 쪽만 쓴다: **틀려서 뺌**. Keycloak은 DB의 테이블로 알아채고 적은 쪽이 물러난다(24장 6절)
- `DNS_PING`이 표준, `--cache-stack=kubernetes`: **틀려서 뺌**. 기본은 `jdbc-ping`이다(24장 3절)
- Hazelcast, Redis, Memcached, Ehcache와의 비교, MPING, TCPPING, JGroups의 XML: 일부러 뺌. 고를 일이 없다
- 붙박이 연결(sticky session): 24장 4절로 옮김. 결론은 "붙이지 않는다"로 바뀌었다
- Patroni, Crunchy: 일부러 뺌(제품 이름). DB도 한 대가 죽었을 때 버텨야 한다는 말은 24장 6절에, 예비 DB는 28장 6절에 있다

## 옛 20장 쿠버네티스와 Operator (새 25장)

- `proxy-buffer-size`를 빼먹으면 로그인 도중 502가 난다: **되살림**(부록 13절). 스터디 어디에도 없었다. 다만 옛 글은 까닭을 "로그인 쿠키가 큰 경우"라고만 적었고 검토도 응답과 요청 가운데 어느 쪽인지 확인하지 못했다. 내 Realm에서 재 보니 응답 쪽이다. 로그인 화면을 줄 때 앱의 요청을 담은 `KC_RESTART` 쿠키가 함께 나가는데, 이 응답의 헤더가 보통 2,109바이트, `state`가 1,000자면 3,847바이트, 1,500자면 4,736바이트였다. nginx의 기본 칸은 4KB나 8KB다([문서](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_buffer_size)). 그래서 "빼먹으면 502"가 아니라 "`state`를 길게 쓰는 앱에서만"으로 고쳐 적었다. 쿠키에 무엇이 담기는지는 `RestartLoginCookie.java`(26.8.4), 로그의 문구는 nginx의 `ngx_http_upstream.c`에서 확인했다. 502 자체를 일으켜 보지는 않았다(프록시를 새로 띄우지 않는다는 지침)
- `KeycloakRealmImport`가 덮어쓰고 맞춘다: **틀려서 뺌**. 처음 한 번뿐이다(25장 4절)
- Argo CD의 `selfHeal`이 콘솔의 변경을 되돌린다: **틀려서 뺌**. 쿠버네티스의 리소스만 견준다(25장 6절)
- 이미지를 바꾸면 롤링되고 마이너도 안전하다: **틀려서 뺌**(25장 7절, 30장 4절)
- OLM의 자동 승인: **틀려서 뺌**. 25장 2절이 수동 승인을 권한다
- HPA가 `instances`를 다루지 못한다: **틀려서 뺌**. `Keycloak` 리소스를 가리키면 된다(25장 5절)
- PDB를 두면 롤링 때도 둘은 산다: **틀려서 뺌**. 노드를 비울 때만 막는다(25장 5절)
- 그룹 이름을 `/engineering/backend`로 적기: **틀려서 뺌**. 이름과 경로는 다르다(8장 2절)
- `container_memory_usage_bytes`를 힙으로 보기, `-Xmx` 75%, `vendor_cache_*`: **틀려서 뺌**(25장 5절, 29장 3절)
- `poolMaxSize: 100`인 세 대, `/` 전체를 여는 Ingress: **틀려서 뺌**(25장 2, 3절, 26장 2절)
- Helm, `kubectl apply`와의 비교 표, CRD의 이름, Operator의 로그: 일부러 뺌. 도구를 고르는 이야기는 쿠버네티스 스터디 43장과 44장의 몫이다
- passthrough, edge, re-encrypt, cert-manager, PDB, 폴더 구조(`overlays`): 23장 4절, 25장 3, 5, 6절에 있음

## 옛 21장 데이터베이스와 성능 (새 26장)

- 만료된 오프라인 세션을 세고 지우는 SQL: **틀려서 뺌**. 초와 밀리초를 섞어 모든 세션이 만료로 나온다. 지울 일도 없다(26장 3절)
- "일반 세션은 메모리, 오프라인 세션만 DB", `preloadOfflineSessions`: **틀려서 뺌**(24장 4절, 26장 3절)
- `ON DELETE CASCADE`로 대부분 지워진다: **틀려서 뺌**. 26장 1절이 거꾸로라고 적는다
- 인덱스 표, 속성 검색 인덱스를 더하라는 권고: **틀려서 뺌**. 이미 있다(26장 4절)
- 백만 명이 넘으면 커스텀 User Storage, 이벤트 테이블의 파티션, `max_connections × 0.8`: **틀려서 뺌**. 근거가 없거나 공식 시험과 맞지 않는다
- PgBouncer: 일부러 뺌. 공식 문서에 말이 없고, 트랜잭션 풀링과 부딪히지 않는지 확인되지 않았다
- `persistent-user-sessions`라는 이름: 일부러 뺌. 26.0부터 기본이라 켤 일이 없다
- `pg_stat_statements`, `log_min_duration_statement`, Hibernate의 SQL 로그: 26장 4절과 DB 성능 최적화 스터디 1장으로 옮김. Keycloak 쪽 옵션은 `--db-log-slow-queries-threshold`와 `--db-debug-jpql`로 바뀌었다
- `db-pool-*`, `max_connections`, `agroal_awaiting_count`, 테이블의 표: 26장 1, 2절에 있음
- 지역이나 사업부로 Realm을 나누기: 4장 1절과 6절로 옮김

## 옛 22장 Admin REST API (새 27장)

- 풀 리퀘스트마다 `terraform plan`을 돌려 동료가 읽고, 합친 뒤에 적용한다: **되살림**(27장 5절). 새 글에는 밤마다 돌려 드리프트를 찾는 이야기만 있고, 바꾸기 전에 남이 읽는다는 말이 없었다. 한 문장으로 줄였다. GitHub Actions의 YAML은 도구마다 달라 일부러 뺌
- `master`에 `terraform-admin`을 만들어 `realm-management` 역할 주기: **틀려서 뺌**. 줄 수 없는 역할이고, `kc-admin-api` 스코프가 없으면 401이다(27장 2절)
- 401이 잦으면 역할을 본다, 공개 주소의 `/health/ready`를 부르는 점검 스크립트: **틀려서 뺌**(27장 2절, 23장 5절)
- 쪽을 넘기는 셸 스크립트: **틀려서 뺌**. 토큰이 끝나면 멈추지 않는다. 27장 4절이 같은 함정을 다룬다
- 작은 속성만 바꿔도 하위 리소스가 다시 만들어진다: 근거가 없어 일부러 뺌. 대신 27장 5절의 경고가 `destroy`의 수를 보라고 하고, 이번에 `terraform state rm`을 더했다
- 엔드포인트의 표(`logout-all`, `user-sessions`, `client-secret`): 일부러 뺌. 27장 1절은 콘솔이 보낸 요청을 베끼는 법과 공식 목록을 준다. 모두 로그아웃시키는 일은 10장 6절에 있다
- Rate Limit이 없다: 일부러 뺌. 넘친 요청을 끊는 `--http-max-queued-requests`가 26장 6절에 있다
- Swagger, S3와 KMS: 일부러 뺌(제품 이름). 상태 파일을 암호화되는 원격 저장소에 두라는 말은 27장 5절에 있다
- Operator는 서버, Terraform은 Realm 안: 25장 6절로 옮김

## 옛 23장 백업과 복구 (새 28장)

- `kc.sh import`는 있는 Realm을 건너뛰는 것이 기본: **틀려서 뺌**. 지우고 다시 만드는 것이 기본이다(28장 3절)
- `--users`의 기본값과 `realm_file`, `start --import-realm --file`: **틀려서 뺌**. 거절될 때의 문구는 부록 14절에 있다
- Realm 파일을 날마다 Git에 올리기: **틀려서 뺌**. 서명 키와 해시가 들어 있다(28장 3절)
- 설정을 망치면 Realm JSON을 들여오기: **틀려서 뺌**. 회원까지 잃는다. 하나만 되살리는 법은 28장 3절에 있다
- 두 곳의 XSite 페일오버 그림: **틀려서 뺌**(24장 5절)
- 옮길 때 바꿀 값의 표: 28장 4절로 옮김. 옛 표에 없던 서명 키가 맨 앞에 온다
- 사건마다의 RTO와 RPO, DR 계획서의 틀: 일부러 뺌. 숫자에 근거가 없다. 두 말의 뜻과 정하는 법은 28장 6절에 있다
- 랜섬웨어, 다른 리전에 복제: "운영 서버와 떨어진 곳, 다른 계정"으로 남음(28장 2절)
- `pg_dump`, `pg_basebackup`, WAL, pgBackRest, 되살려 보기: 28장 2, 5, 6절에 있음

## 옛 24장 모니터링과 업그레이드 (새 20, 29, 30장)

- `keycloak_logins_total` 같은 지표의 이름과 성공률 식: **틀려서 뺌**. Keycloak에 없는 이름이다. 실제 이름은 29장 3절에 있다
- `adminEventsDetailsEnabled`가 바꾸기 전과 뒤를 남긴다: **틀려서 뺌**. 바꾼 뒤의 값만 남는다(29장 2절)
- `Realm settings`의 Email 탭: **틀려서 뺌**. 서버 옵션으로 정한다(29장 5절)
- 메이저는 해마다 한두 번: **틀려서 뺌**(1장 4절, 30장 1절)
- 롤링과 블루/그린의 비교 표: **틀려서 뺌**. 같은 마이너 안의 패치만 롤링되고, 블루/그린은 되돌리는 길이 되지 못한다(30장 4, 5절)
- Liquibase의 로그 예시, `meta-inf/keycloak-themes.json`: **틀려서 뺌**(30장 3절, 19장)
- 이벤트를 보내는 Kafka 리스너: 20장 3~6절로 옮김. `onEvent`에서 바로 보내던 것을 커밋 뒤에 보내게 고쳤다
- `maskEmail`로 가리기: 일부러 뺌. 접속기록에는 누구인지가 남아야 하고(29장 6절), 20장 4절은 보낼 칸을 골라 줄이는 쪽을 택했다
- WORM, S3 Object Lock, 해시로 위조 막기: "Keycloak의 관리자가 손댈 수 없는 곳"과 "고치거나 지우지 못하게"로 남음(29장 4, 6절). 제품 기능의 이름은 일부러 뺌
- 7년 보존: 일부러 뺌. 근거가 없다. 한국의 1년과 2년은 29장 6절에 있다
- Splunk, ELK, Datadog: 일부러 뺌(제품 이름)
- `standalone.xml`에서 옮기기, `/auth` 주소, `javax`에서 `jakarta`로: 30장 7절에 있음. `jboss-cli.sh`, 시작 시간의 비교는 일부러 뺌
- 올린 뒤에 확인할 네 가지(로그인, 갱신, 서비스 계정, Admin API): 30장 3절에 있음

## 맡지 않은 장에 되살릴 것

- 없음. 옛 여덟 장에서 되살릴 만한 말은 27장과 부록에 모두 넣었다
