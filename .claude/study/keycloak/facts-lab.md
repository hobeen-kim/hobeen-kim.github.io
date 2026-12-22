# 직접 돌려 얻은 실험 결과 (오케스트레이터, 2026-12-22, Keycloak 26.8.4)

컨테이너가 아니라 같은 배포판을 맥에서 직접 띄워 얻었다. DB는 PostgreSQL 18. 본문에 실을 때 노드 이름은 `node1`, `node2`로 바꾼다.

## 1. 운영 모드로 처음 띄우면 (23장)

`kc.sh start`만 치면 뜨지 않는다. 화면의 끝에 이렇게 나온다.

```text
WARNING: Usage of the default value for the db option in the production profile is deprecated. Please explicitly set the db instead.
Key material not provided to setup HTTPS. Please configure your keys/certificates, or if HTTPS access is not needed see the `http-enabled` option. If you meant to start the server in development mode, see the `start-dev` command.
```

`--db=dev-file --http-enabled=true`를 주고 hostname을 정하지 않으면 다음 경고가 나온다. hostname을 빼먹었을 때의 정확한 동작은 끝까지 확인하지 못했다(이미지를 다시 만드는 중에 멈췄다).

```text
WARNING: With HTTPS not enabled, `proxy-headers` unset, and `hostname-strict=false`, the server is running in an insecure context. Secure contexts are required for full functionality, including cross-origin cookies. Also if you are using a proxy, requests from the proxy to the server will fail CORS checks with 403s because the wrong origin will be determined. Make sure `proxy-headers` are configured properly.
```

- `kc.sh build --db=postgres --health-enabled=true --metrics-enabled=true`: 21초. 끝에 "Server configuration updated and persisted."가 나온다.
- 만든 뒤 `kc.sh start --optimized …`: 8~10초 만에 "started in"이 나온다. `start`를 `--optimized` 없이 하면 띄울 때마다 바뀐 설정이 있는지 보고 이미지를 다시 만든다("Changes detected in configuration. Updating the server image.").
- "started in"이 나왔다고 요청을 받을 준비가 된 것은 아니다. 빈 DB에 처음 붙었을 때 표를 만드는 약 15초 동안 `/health`의 `Keycloak Initialized`가 `DOWN`이었다. 준비됐는지는 `/health/ready`로 본다. 확인 항목은 `Graceful Shutdown`, `Keycloak database connections async health check`, `Keycloak cluster health check`, `Keycloak Initialized`다.
- 개발 모드로 맥에서 직접 띄우면 5초쯤 걸리고 `Listening on: http://localhost:8180`이 나온다(컨테이너에서는 0.0.0.0).

## 2. 두 대로 묶기 (24장)

같은 DB를 보는 두 노드를 옵션 두 개만 다르게 해서 띄웠다. 캐시나 노드 찾기에 관한 설정은 따로 하지 않았다.

```bash
kc.sh start --optimized --hostname=http://localhost:8281 --http-enabled=true \
  --http-port=8281 --http-management-port=9281 \
  --cache-embedded-network-bind-address=127.0.0.1 --cache-embedded-network-bind-port=7800
# 둘째 노드는 8282, 9282, 7801
```

한 컴퓨터에 두 대를 띄우느라 묶는 주소와 포트를 적은 것이고, 보통은 필요 없다. 로그에 묶인 모습이 나온다.

```text
ISPN000094: Received new cluster view for channel ISPN: [node1|1] (2) [node1, node2]
ISPN100010: Finished rebalance with members [node1, node2], topology id 5
```

서로를 찾은 방법은 DB의 `jgroups_ping` 표다. 노드마다 이름, 묶음 이름(ISPN), 주소와 포트(127.0.0.1:7800), 대표인지(t/f), 적은 시각이 한 줄씩 들어 있었다.

묶이는 캐시로 로그에 나온 것: sessions, offlineSessions, work (그 밖의 것은 facts.md의 목록을 본다).

## 3. 한 대를 갑자기 죽이면 (24장)

1. node1에서 민지로 로그인했다.
2. node2에 리프레시 토큰을 냈다: 200, 0.61초.
3. node1을 `kill -9`로 죽였다.
4. 바로 node2에 다시 냈다: 200, 1.68초. 그다음부터는 0.02~0.06초.

첫 요청이 1.7초쯤 늦은 것은 남은 노드가 빠진 노드를 알아채고 묶음을 다시 짜는 동안이다(추론. 로그의 시각과 맞는다). 로그인은 풀리지 않았다. 세션이 메모리만이 아니라 DB의 `offline_user_session` 표에도 있기 때문이다. 이 표에서 보통 세션은 `offline_flag`가 0, 오프라인 세션은 1이다. 이름이 offline이라 오프라인 세션만 들어 있을 것 같지만 그렇지 않다.

죽은 노드가 `jgroups_ping`에 남긴 줄은 바로 지워지지 않았고, 살아남은 node2가 대표로 바뀌었다.

## 4. 멈추지 않고 올릴 수 있는지 묻기 (30장)

지금 도는 서버에서 정보를 뽑고, 새 서버의 배포판으로 견준다. 최적화한 이미지라면 두 명령 모두 `--optimized`를 붙인다. 안 붙이면 그때 명령줄에 준 설정으로 견주게 되어 DB 종류가 다르다는 엉뚱한 답이 나온다.

```bash
kc.sh update-compatibility metadata --optimized --file=now.json     # 지금 판에서
kc.sh update-compatibility check --optimized --file=now.json        # 새 판에서
```

| 견준 것 | 결과 | 종료 코드 |
|---|---|---|
| 26.8.0에서 26.8.4로 | `[OK] Rolling Update is available.` | 0 |
| 26.7.2에서 26.8.4로 | `Rolling Update is not available. 'keycloak.version' is incompatible: 26.7.2 -> 26.8.4.` | 3 |

(26.8.0과 26.7.2는 뽑은 파일의 판 번호만 바꿔 견준 것이다. 실제로 그 판을 띄우지는 않았다.) 견주는 항목은 판, DB 종류, 노드 사이 암호화, 캐시 설정, 켜 둔 기능의 목록과 판이다. 기능마다 `ROLLING`, `ROLLING_NO_UPGRADE`, `SHUTDOWN` 가운데 하나가 정해져 있다. 예를 들어 `login-failures`, `persistent-user-sessions`, `multi-site`를 바꾸면 모두 멈췄다가 올려야 한다(`SHUTDOWN`).

## 5. 26.8.4에서 켜지고 꺼진 기능 (위 파일에서 뽑음)

켜져 있다: passkeys, organization, token-exchange-standard(v2), admin-fine-grained-authz(v2), dpop, recovery-codes, step-up-authentication, scim-api, workflows, client-secret-rotation, client-auth-federated, kubernetes-service-accounts, jwt-authorization-grant, update-email, persistent-user-sessions, rolling-updates(v2), user-event-metrics, log-mdc, par, ciba, device-flow, authorization, impersonation, kerberos, client-policies, opentelemetry

꺼져 있다: token-exchange(옛 방식), scripts, spiffe, multi-site, clusterless, stateless, resource-indicators, cimd, identity-assertion-jwt, client-admin-api(v2), quick-theme, declarative-ui, openapi, opentelemetry-metrics, opentelemetry-logs, transient-users, oid4vc 계열, docker, parameterized-scopes, authzen, ssf, ldap-metrics
