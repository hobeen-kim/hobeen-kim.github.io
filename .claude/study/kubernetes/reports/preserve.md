# 옛 판에서 빠진 사실

`check_preserve.py kubernetes --base 0fd61190e18a11df1940c27ff358d9b301351962` (2026-12-28). 옛 장과 부록 쉰둘에서 뽑은 후보 1,574개 가운데 새 판에 없는 것이 379개다. 식별자 275개와 수치 5개를 장별로 모두 보았다. 링크 99개는 가리키던 문장이 새 글에 있는지로 판단했다.

## 되살린 것

- `imagePullSecrets`: 비공개 레지스트리에서 받을 때 꼭 부딪힌다. 21장 4절
- 파드 시큐리티 어드미션(Pod Security Admission)과 없어진 PodSecurityPolicy: 45장 4절
- 헬름의 `.Release.Name`과 `_helpers.tpl`: 남의 차트를 열면 바로 나온다. 53장
- Velero: 41장의 백업 이야기에 한 문장

## 말을 바꾼 것(빠지지 않았다)

- Copy-on-Write: 4장이 카피 온 라이트(copy-on-write)로 푼다. `BACKEND_SERVICE_HOST`: 35장이 `FARM_API_SERVICE_HOST`로 보인다. `OrderedReady`: 23장이 `podManagementPolicy`로 다룬다

## 일부러 뺀 것

- 스케줄러 플러그인의 이름(`NodeResourcesFit` 등), descheduler의 전략 이름, HPA와 VPA의 부품 이름(Recommender, Updater): 이름만 늘어놓은 목록이었다. 하는 일은 26, 27, 30장이 푼다
- 지표의 이름(`node_load1`, `kube_pod_status_phase` 등), Prometheus와 Loki의 설정, 알림 도구: 관측 스터디가 맡는다. 56장은 무엇을 지켜볼지까지만 다룬다
- 클러스터 여러 개를 다루는 제품(Rancher, Anthos, Fleet), 데이터베이스 오퍼레이터의 목록(Zalando, Strimzi의 종류들): 61장과 42장이 고르는 기준을 다룬다
- Helm의 함수 목록(Sprig)과 SemVer: 53장이 쓰는 것만 푼다
- 옛 예제의 이름과 값(`shop.example.com`, `mysql-0`, `alice` 등): 새싹농장의 앱 하나로 바꿨다
- DNS의 SRV 레코드: 앱이 직접 물어보는 일이 드물다. 도커 스웜, crun, `DOCKER_HOST`, Harbor: 이 스터디의 길에서 벗어난다
