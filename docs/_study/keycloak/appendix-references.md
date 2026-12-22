---
title: "참고 자료"
description: "Keycloak 스터디의 본문이 인용한 공식 안내서, 릴리스 소식, 표준, 바깥 제품의 문서를 분야별로 모으고 저마다 무엇을 담았는지 한 문장으로 적은 목록이다."
date: 2026-12-22
tags: [Keycloak, 참고 자료]
glossary: false
prev: /study/keycloak/appendix-glossary
next: false
---

# 참고 자료

본문이 근거로 든 바깥 문서를 한곳에 모았다. 줄마다 무엇을 담은 문서인지 적고, 끝의 괄호에 그 문서를 인용한 장의 번호를 붙였다. 링크는 2026년 12월 22일에 확인했다.

::: details 이 페이지의 차례
[[toc]]
:::

## 1. Keycloak 공식 안내서

공식 문서는 두 갈래다. 주제를 통째로 묶은 두꺼운 문서가 있고, 할 일마다 한 쪽씩 나눈 짧은 안내서가 있다. 두꺼운 문서의 주소에 든 `latest`는 언제나 가장 새 판의 글을 보여 준다. 본문이 쓴 판의 글을 보려면 `latest`를 `26.8.4`로 바꾼다.

### 두껍게 묶은 문서

- [Server Administration Guide](https://www.keycloak.org/docs/latest/server_admin/index.html): Realm과 사용자부터 로그인 흐름, LDAP, 조직까지 관리 콘솔에서 하는 일을 거의 다 담았다. (4~10, 12, 14~18, 23, 27장)
- [Server Developer Guide](https://www.keycloak.org/docs/latest/server_development/index.html): 서비스 계정으로 Admin API를 부르는 예제와, 서버에 끼워 넣는 확장을 Java로 만드는 방법이 있다. (6, 20, 22장)
- [Keycloak Admin REST API](https://www.keycloak.org/docs-api/latest/rest-api/index.html): 관리 콘솔이 하는 일을 프로그램으로 할 때 부르는 주소와, 주소마다 보낼 수 있는 값의 목록이다. (27장)

### 서버를 띄우고 설정하기

- [Configuring Keycloak](https://www.keycloak.org/server/configuration): 설정 값을 명령줄, 환경 변수, 파일로 주는 방법과, 같은 값이 겹쳤을 때 무엇이 이기는지 적었다. (23장)
- [Running Keycloak in a container](https://www.keycloak.org/server/containers): 공식 이미지를 띄우는 방법과, 미리 빌드해 둔 이미지를 만드는 방법을 설명한다. (20, 23장, 자주 만나는 오류)
- [Configuring Keycloak for production](https://www.keycloak.org/server/configuration-production): 운영에 쓸 서버가 갖춰야 할 것을 처음부터 끝까지 훑는다. (25장)
- [Configuring the hostname (v2)](https://www.keycloak.org/server/hostname): 서버가 자기 주소를 무엇이라고 말할지 정하는 옵션과, 그것을 비워 두면 위험한 까닭을 설명한다. (23장)
- [Configuring a reverse proxy](https://www.keycloak.org/server/reverseproxy): 앞에 둔 프록시가 TLS를 푸는 세 방식을 견주고, 바깥에 열 경로와 막을 경로를 표로 알려 준다. (4, 23~25장)
- [HAProxy with TLS re-encrypt](https://www.keycloak.org/server/haproxy-reencrypt): HAProxy를 앞에 세우고 Keycloak까지 다시 암호화하는 설정의 완성된 예다. (23장)
- [Traefik with TLS re-encrypt](https://www.keycloak.org/server/traefik-reencrypt): 같은 구성을 Traefik으로 만든 예다. (23장)
- [Configuring TLS](https://www.keycloak.org/server/enabletls): HTTPS에 쓸 인증서를 서버에 넣는 방법과, 갱신한 파일을 다시 읽는 주기를 설명한다. (23장)
- [Configuring trusted certificates](https://www.keycloak.org/server/keycloak-truststore): LDAP 같은 바깥 서버와 암호화해 이을 때, 상대의 인증서를 Keycloak이 믿게 하는 방법을 설명한다. (17장)
- [Configuring the database](https://www.keycloak.org/server/db): 쓸 수 있는 데이터베이스와 그 판, 접속에 관한 설정을 적었다. (22, 26장)
- [Configuring distributed caches](https://www.keycloak.org/server/caching): 여러 대가 서로를 찾는 방법과, 세션과 로그인 실패 기록을 어느 캐시에 두는지 설명한다. (24장)
- [Configuring providers](https://www.keycloak.org/server/configuration-provider): 확장을 넣고, 빼고, 켜고 끄고, 값을 주는 방법을 설명한다. (20장)
- [Importing and exporting realms](https://www.keycloak.org/server/importExport): Realm을 JSON 파일로 내보내고 들여오는 명령과, 그것을 백업으로 쓰기 어려운 까닭을 적었다. (28장)
- [Bootstrapping and recovering an admin account](https://www.keycloak.org/server/bootstrap-admin-recovery): 첫 관리자를 만드는 방법과, 관리자 계정을 모두 잃었을 때 임시 계정으로 들어가는 방법을 설명한다. (4, 14장)

### 앱과 API 붙이기

- [Configuring and using token exchange](https://www.keycloak.org/securing-apps/token-exchange): 지금의 토큰 교환과 옛 방식을 견주고, 요청에 넣을 값과 아직 시험 단계인 위임을 설명한다. (13장)
- [JWT Authorization Grant](https://www.keycloak.org/securing-apps/jwt-authorization-grant): 다른 인증 서버가 서명한 JWT를 내고 우리 서버의 토큰을 받는 방법을 설명한다. (18장)
- [Keycloak policy enforcer](https://www.keycloak.org/securing-apps/policy-enforcer): Java 앱에 들어온 요청마다 Keycloak에 권한을 물어 주는 라이브러리의 설정을 설명한다. (11장)

### 쿠버네티스와 Operator

- [Keycloak Operator Installation](https://www.keycloak.org/operator/installation): 쿠버네티스에 Operator를 설치하는 여러 방법을 모았다. (25장)
- [Automating a realm import](https://www.keycloak.org/operator/realm-import): Realm을 파일로 만들어 넣는 리소스와, 이미 있는 Realm은 고치지 않는다는 한계를 적었다. (25장)
- [Managing Keycloak Clients](https://www.keycloak.org/operator/managing-clients) (미리 보기 기능): 클라이언트를 쿠버네티스의 리소스로 만들고 고치고 지우는 방법을 설명한다. (25장)
- [Avoiding downtime with rolling updates](https://www.keycloak.org/operator/rolling-updates): 이미지를 바꿀 때 서버를 모두 내리지 않고 한 대씩 바꾸게 하는 설정을 설명한다. (25장)

### 여러 대로 돌리기와 크기 정하기

- [Single-cluster deployments](https://www.keycloak.org/high-availability/single-cluster/introduction): 클러스터 하나로 운영하는 구성이 맞는 조건과, 어떤 환경에서 시험했는지 적었다. (24장)
- [Concepts for single-cluster deployments](https://www.keycloak.org/high-availability/single-cluster/concepts): 클러스터 하나가 어떤 장애를 견디고 그때 무엇을 잃을 수 있는지 설명한다. (24장)
- [Concepts for sizing CPU and memory resources](https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing): 초당 로그인 수로 CPU와 메모리를 어림하는 법을 실제로 셈한 예와 함께 보여 준다. (7, 25, 26장)
- [Concepts for database connection pools](https://www.keycloak.org/high-availability/single-cluster/concepts-database-connections): 데이터베이스 연결을 처음부터 정한 수만큼 맺어 두라고 권하는 까닭을 설명한다. (26장)
- [Concepts for configuring thread pools](https://www.keycloak.org/high-availability/single-cluster/concepts-threads): 요청을 처리하는 스레드의 수를 정하는 법과, 줄이 길어지면 돌려보내는 설정을 설명한다. (26장)
- [Deploying Keycloak across multiple availability-zones with the Operator](https://www.keycloak.org/high-availability/single-cluster/deploy-keycloak): 부하를 걸어 시험한 운영용 배치 파일의 예로, 연결 수를 비롯한 값이 실려 있다. (25, 26장)
- [Deploying CloudNativePG in multiple availability zones](https://www.keycloak.org/high-availability/single-cluster/deploy-cnpg): 쿠버네티스 안에 PostgreSQL을 여러 대로 꾸리는 예다. (25장)
- [Recovering a CloudNativePG cluster from an S3 backup](https://www.keycloak.org/high-availability/single-cluster/deploy-cnpg-recovery): 그렇게 꾸린 PostgreSQL을 백업에서 되살리는 순서와, 되살린 뒤 치울 것을 적었다. (28장)
- [Multi-cluster deployments (v2)](https://www.keycloak.org/high-availability/multi-cluster-v2/introduction): 서로 떨어진 두 클러스터를 이어 운영하는 구성의 전제와 한계를 적었다. (24장)
- [Scaling](https://www.keycloak.org/getting-started/getting-started-scaling-and-tuning): 서버를 키우거나 대수를 늘릴 때 살필 것을 짧게 정리했다. (25장)
- [Benchmark Guide for Keycloak Benchmark](https://www.keycloak.org/keycloak-benchmark/benchmark-guide/latest/): Keycloak 팀이 부하를 걸어 볼 때 쓰는 도구의 안내서다. (26장)

### 지켜보기

- [Tracking instance status with health checks](https://www.keycloak.org/observability/health): 서버가 다 떴는지, 요청을 받을 수 있는지 물어보는 주소를 설명한다. (23장)
- [Monitoring performance with Service Level Indicators](https://www.keycloak.org/observability/keycloak-service-level-indicators): 로그인이 잘되고 있는지 재는 지표 셋과, 목표를 어느 선에 둘지 보여 주는 예를 적었다. (29장)
- [Visualizing activities in dashboards](https://www.keycloak.org/observability/grafana-dashboards): 문제를 찾는 대시보드와 서버 크기를 정하는 대시보드를 Grafana에 들여오는 방법을 설명한다. (29장)
- [Database Metrics](https://www.keycloak.org/observability/metrics-for-troubleshooting-database): 데이터베이스 연결이 모자란지 보는 지표와, 연결을 늘리기 전에 먼저 해 볼 일을 적었다. (26장)
- [Root cause analysis with tracing](https://www.keycloak.org/observability/tracing): 요청 하나가 어디에서 시간을 썼는지 따라가는 추적을 켜는 방법을 설명한다. (29장)
- [Configuring logging](https://www.keycloak.org/server/logging): 로그를 어디에 어떤 모양으로 남길지, 무엇을 더 자세히 적을지 정하는 옵션을 모았다. (29장)

## 2. 테마와 화면

- [Working with themes](https://www.keycloak.org/ui-customization/themes): 테마의 종류와 폴더의 짜임, 만드는 순서를 설명한다. (19, 21장)
- [Customizing with Quick Theme](https://www.keycloak.org/ui-customization/quick-theme): 코드를 쓰지 않고 관리 콘솔에서 로고와 색을 골라 테마를 만드는 도구를 설명한다. (19장)
- [Localization](https://www.keycloak.org/ui-customization/localization): 화면과 메일의 문구를 바꾸고 언어를 더하는 방법을 설명한다. (19장)
- [Creating your own Console](https://www.keycloak.org/ui-customization/creating-your-own-console): React로 된 관리 콘솔과 계정 콘솔을 고쳐 만들 때 쓰는 패키지를 소개한다. (19장)
- [Can I email: SVG image format](https://www.caniemail.com/features/image-svg/): 메일 프로그램마다 SVG 그림을 보여 주는지, 언제부터 보여 주었는지 정리한 표다. (19장)

## 3. 릴리스와 업그레이드

새 판에서 무엇이 달라지고 언제까지 지원하는지 알려 주는 글이다. 판을 올릴 때는 업그레이드 안내부터 읽는다.

- [Keycloak Releases](https://github.com/keycloak/keycloak/blob/main/RELEASES.md): 판 번호를 붙이는 방법과, 어느 판에 수정판을 내 주는지 정한 정책이다. (1, 30장)
- [Release Notes](https://www.keycloak.org/docs/latest/release_notes/index.html): 판마다 새로 들어온 기능과 큰 변화를 모았다. (7장)
- [Upgrading Guide](https://www.keycloak.org/docs/latest/upgrading/index.html): 판을 올리는 순서와, 판마다 전과 다르게 동작하는 것을 모았다. (1, 2, 5~11, 14, 19, 26, 30장)
- [Upgrading Guide (nightly)](https://www.keycloak.org/docs/nightly/upgrading/index.html) (개발 중인 판): 아직 나오지 않은 27에서 달라질 것을 미리 볼 수 있다. (30장)
- [Breaking Changes in Keycloak 27: A Major Cleanup Release](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes) (2026년 12월): 2027년 3월에 나올 27에서 없어지는 기능과, 26.8을 지원하는 기한을 알린 글이다. (1, 7, 8, 13, 19, 20, 22, 23, 30장)
- [Checking if rolling updates are possible](https://www.keycloak.org/server/update-compatibility): 서버를 한 대씩 바꿔도 되는지 명령으로 미리 알아보는 방법을 설명한다. (30장)
- [Migrating to Quarkus distribution](https://www.keycloak.org/migration/migrating-to-quarkus): WildFly에서 돌던 옛 서버를 지금의 배포판으로 옮길 때 달라지는 것을 적었다. (30장)
- [Keycloak 26.4.0 released](https://www.keycloak.org/2025/09/keycloak-2640-released) (2025년 9월): Passkey를 정식으로 지원하기 시작한 판의 소식이다. (16장)
- [Java4Shell: What Keycloak admins need to do](https://www.keycloak.org/2026/11/java4shell-vulnerability-cve-2026-114938) (2026년 11월): Java가 Base64를 푸는 코드에서 나온 결함과, 내 서버가 걸리는지 확인하고 막는 방법을 알린 글이다. (30장)
- [Keycloak Node.js Adapter End-of-Life](https://www.keycloak.org/2026/12/node-js-connect-eol) (2026년 12월): Node.js 앱에 붙이던 공식 라이브러리의 지원이 끝났다고 알린 글이다. (11장)

## 4. 소스 코드와 예제, 시험 도구

공식 문서만으로 알 수 없어 코드를 보거나, 돌려 볼 예제와 시험 도구가 필요했던 자리다. 주소에 `main`이 든 것은 지금 개발 중인 코드라 볼 때마다 달라질 수 있다.

- [KEYCLOAK_JDBC_PING2.java](https://github.com/keycloak/keycloak/blob/26.8.4/model/infinispan/src/main/java/org/keycloak/jgroups/protocol/KEYCLOAK_JDBC_PING2.java) (26.8.4): 여러 대의 서버가 데이터베이스를 거쳐 서로를 찾고, 둘로 갈라진 것을 알아채는 코드다. (24장)
- [ResetCredentialEmail.java](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/authentication/authenticators/resetcred/ResetCredentialEmail.java) (26.8.4): 비밀번호 재설정 메일을 보내는 코드로, 없는 사용자에게도 같은 답을 주는 까닭이 주석에 있다. (7장)
- [DefaultBruteForceProtector.java](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/services/managers/DefaultBruteForceProtector.java) (26.8.4): 로그인 실패 가운데 어떤 것을 세어 계정을 잠글지 정하는 코드다. (21장)
- [DownscopeAssertionGrantEnforcerExecutor.java](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/services/clientpolicy/executor/DownscopeAssertionGrantEnforcerExecutor.java) (26.8.4): 토큰을 바꿀 때 원래 토큰에 없던 스코프를 빼 주는 클라이언트 정책의 코드다. (13장)
- [Spring 예제: rest-authz-resource-server](https://github.com/keycloak/keycloak-quickstarts/tree/main/spring/rest-authz-resource-server): Spring Boot로 만든 API가 요청을 받을 때마다 Keycloak에 권한을 묻는 공식 예제다. (11장)
- [Keycloak Test Framework](https://github.com/keycloak/keycloak/tree/main/test-framework): 직접 만든 확장을 시험할 때 Keycloak과 데이터베이스를 대신 띄워 주는 JUnit 도구와 사용법이다. (20장)
- [Keycloak Test Framework: Getting started](https://github.com/keycloak/keycloak/blob/26.8.4/test-framework/docs/GETTING_STARTED.md) (26.8.4): 그 도구로 첫 시험을 적고 돌리는 방법을 설명한다. (21장)
- [testcontainers-keycloak](https://github.com/dasniko/testcontainers-keycloak): 시험하는 동안 Docker 컨테이너로 Keycloak을 띄우고, 방금 컴파일한 확장도 넣어 주는 라이브러리다. (21장)
- [Mockito](https://site.mockito.org/): 서버를 띄우지 않고 자바 코드를 시험할 때, 필요한 객체를 흉내 내 주는 라이브러리다. (21장)
- [ModelToRepresentation.java](https://github.com/keycloak/keycloak/blob/26.8.4/server-spi-private/src/main/java/org/keycloak/models/utils/ModelToRepresentation.java) (26.8.4): Realm을 파일로 내보낼 때 무엇을 담고 무엇을 빼는지 정하는 코드다. (28장)
- [AgroalConnectionPoolConfigurationSupplier.java](https://github.com/agroal/agroal/blob/3.2.1/agroal-api/src/main/java/io/agroal/api/configuration/supplier/AgroalConnectionPoolConfigurationSupplier.java) (3.2.1): Keycloak에 든 커넥션 풀의 기본값이 적힌 코드로, 거절당한 연결을 1초 뒤에 한 번 더 해 본다. (22장)

## 5. 표준과 규격

로그인과 토큰의 표준은 [OAuth 스터디의 참고 자료](/study/oauth/appendix-references)에 더 많이 모아 두었다. 여기에는 이 스터디의 본문이 직접 든 것만 적었다. 괄호 안에는 나온 때와 상태를 적었다. 표준은 절차를 거쳐 정한 규격이고, 참고는 지켜야 할 의무가 없는 읽을거리다.

- [RFC 4524](https://www.rfc-editor.org/rfc/rfc4524.html) COSINE LDAP/X.500 Schema (2006년 6월, 표준): 이메일을 담는 `mail`을 비롯해 LDAP에 적는 속성의 이름과 번호를 정한다. (12장)
- [RFC 6238](https://www.rfc-editor.org/rfc/rfc6238.html) TOTP: Time-Based One-Time Password Algorithm (2011년 5월, 참고): 서버와 휴대폰 앱이 지금 시각에서 같은 번호를 계산해 내는 방법을 적었다. (16장)
- [RFC 7519](https://www.rfc-editor.org/rfc/rfc7519.html) JSON Web Token (JWT) (2015년 5월, 표준): JWT의 모양과, `aud`를 비롯한 기본 클레임을 정한다. (8장)
- [RFC 7523](https://www.rfc-editor.org/rfc/rfc7523.html) JWT Profile for OAuth 2.0 Client Authentication and Authorization Grants (2015년 5월, 표준): 서명한 JWT를 내서 토큰을 받거나 자기가 누구인지 증명하는 방법을 정한다. (18장)
- [RFC 7644](https://www.rfc-editor.org/rfc/rfc7644.html) SCIM: Protocol (2015년 9월, 표준): 다른 서비스에 사용자와 그룹을 만들고, 고치고, 끄는 API를 정한다. (17장)
- [User-Managed Access (UMA) 2.0 Grant for OAuth 2.0 Authorization](https://docs.kantarainitiative.org/uma/wg/rec-oauth-uma-grant-2.0.html) (2018년, Kantara Initiative): 자료의 주인이 다른 사람에게 자기 자료를 열어 줄 때 오가는 순서를 정한다. (11장)
- [Web Authentication Level 3](https://www.w3.org/TR/webauthn-3/) (2026년 8월, W3C 권고안): 웹 페이지가 브라우저를 거쳐 Passkey를 만들고 쓰는 방법을 정한다. (16장)
- [ISO 3166-2:KR](https://ko.wikipedia.org/wiki/ISO_3166-2:KR) (위키백과): 서울은 `KR-11`처럼 우리나라의 시와 도를 가리키는 국제 표준 코드의 목록이다. (7장)

## 6. 비밀번호와 개인정보

비밀번호를 얼마나 자주 바꾸게 할지, 접속기록을 얼마나 오래 둘지 정할 때 본문이 기댄 글이다.

### 지침과 규정

- [NIST SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html) (2025년 7월): 비밀번호와 다른 인증 수단을 어떻게 받고 지켜야 하는지 정한 미국 표준기술연구소의 지침이다. (15장)
- [개인정보의 안전성 확보조치 기준](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준) (2026년 7월 시행): 개인정보를 다루는 시스템의 인증 수단과 접속기록을 비롯해 지켜야 할 것을 정한 우리나라 고시다. (14, 15, 29, 31장)
- [개인정보의 안전성 확보조치 기준 안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS217&mCode=D010030000&nttId=12611) (2026년 11월, 개인정보보호위원회): 바로 위의 고시를 풀이한 안내서로, 이 쪽에서 PDF를 내려받는다. (29장)
- [개인정보의 기술적·관리적 보호조치 기준](https://www.law.go.kr/LSW/admRulInfoP.do?admRulSeq=2100000204678) (2023년 9월 폐지): 직원의 비밀번호를 반기에 한 번 이상 바꾸게 하던 옛 고시다. (15장)

### 조사와 자료

- [Time to rethink mandatory password changes](https://www.ftc.gov/policy/advocacy-research/tech-at-ftc/2016/03/time-rethink-mandatory-password-changes) (2016년 3월, 미국 연방거래위원회): 비밀번호를 정기적으로 바꾸게 하는 규칙이 오히려 해가 될 수 있는 까닭을 여러 연구를 들어 설명한 글이다. (15장)
- [How effective is multifactor authentication at deterring cyberattacks?](https://arxiv.org/abs/2305.00945) (2023년 5월): 마이크로소프트가 회사용 계정을 조사해 다중 인증이 위험을 얼마나 줄이는지 잰 논문이다. (16장)
- [Pwned Passwords](https://haveibeenpwned.com/Passwords): 어딘가에서 샌 적이 있는 비밀번호인지 알아볼 수 있는 곳이다. (15장)
- [SecLists: Common-Credentials](https://github.com/danielmiessler/SecLists/tree/master/Passwords/Common-Credentials): 보안 점검에 쓰려고 모은, 사람들이 흔히 쓰는 비밀번호의 목록이다. (15장)

## 7. 구글, 카카오, 네이버

로그인 화면을 내주는 회사들은 문서와 메뉴를 자주 고친다. 본문에 옮긴 값은 2026년 12월 22일에 확인한 것이니, 붙이기 전에 원문을 다시 본다.

- [구글: Using OAuth 2.0 for Web Server Applications](https://developers.google.com/identity/protocols/oauth2/web-server): 서버가 있는 앱이 구글에 등록하고 OAuth로 토큰을 받는 순서를 설명한다. (18장)
- [구글: 클라이언트 관리 화면](https://console.developers.google.com/auth/clients) (로그인해야 열린다): 클라이언트를 만들고 리다이렉트 URI를 적는 곳이다. (18장)
- [구글: Verify the Google ID token on your server side](https://developers.google.com/identity/gsi/web/guides/verify-google-id-token): 구글의 ID 토큰을 확인하는 방법과, 이메일의 주인이라고 믿어도 되는 경우를 적었다. (18장)
- [카카오 로그인: 설정하기](https://developers.kakao.com/docs/ko/kakaologin/prerequisite): 돌아올 주소, 클라이언트 시크릿, OpenID Connect를 켜는 방법을 알려 준다. (18장)
- [카카오 로그인: REST API](https://developers.kakao.com/docs/ko/kakaologin/rest-api): 로그인과 토큰, 사용자 정보의 요청과 응답을 적은 문서로, `email_verified`의 뜻도 여기에 있다. (18장)
- [카카오의 Discovery 문서](https://kauth.kakao.com/.well-known/openid-configuration) (JSON): Keycloak에 주소 하나만 넣으면 카카오의 나머지 주소를 스스로 알아내게 해 주는 문서다. (18장)
- [네이버 회원 프로필 조회 API 명세](https://developers.naver.com/docs/login/profile/profile.md): `response`로 감싸 오는 사용자 정보의 항목을 적은 문서다. (18장)

## 8. 회사 계정과 이을 때

LDAP과 Kerberos, SCIM을 다룬 17장이 인용한 문서다.

- [AuthServerAllowlist](https://chromeenterprise.google/policies/auth-server-allowlist/) (Chrome Enterprise): 회사 컴퓨터의 Chrome이 어느 서버에 로그인 증명을 내줄지 정하는 정책이다. (17장)
- [krb5.conf](https://web.mit.edu/kerberos/krb5-latest/doc/admin/conf_files/krb5_conf.html) (MIT Kerberos): Kerberos 설정 파일의 항목을 풀이한 문서로, 시계가 얼마나 어긋나도 되는지 `clockskew`에 적혀 있다. (17장)
- [Develop and plan provisioning for a SCIM endpoint](https://learn.microsoft.com/en-us/entra/identity/app-provisioning/use-scim-to-provision-users-and-groups) (Microsoft Entra ID): Entra ID가 계정을 만들고 끌 때 다른 서비스에 보내는 SCIM 요청의 실제 모양을 보여 준다. (17장)

## 9. 쿠버네티스, Terraform, PostgreSQL

Keycloak을 올려 두는 곳과, 설정과 자료를 맡는 바깥 도구의 문서다.

### 쿠버네티스

- [Configure Service Accounts for Pods](https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/): Pod에 서명한 토큰을 파일로 넣어 주고, 만료되기 전에 갈아 주는 방법을 설명한다. (6장)
- [Disruptions](https://kubernetes.io/docs/concepts/workloads/pods/disruptions/): Pod가 멈추는 여러 경우와, 한꺼번에 멈추지 않게 하는 설정이 어디까지 지켜지는지 설명한다. (25장)
- [Ingress NGINX Retirement: What You Need to Know](https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/) (2025년 11월): 널리 쓰이던 ingress-nginx의 유지보수를 2026년 3월에 끝낸다고 알린 글이다. (25장)
- [Sealed Secrets](https://github.com/bitnami/sealed-secrets): Secret을 암호로 잠가 Git에 올리고 클러스터 안에서만 풀리게 하는 도구다. (25장)
- [External Secrets](https://external-secrets.io/): 바깥의 비밀 저장소에 둔 값을 쿠버네티스의 Secret으로 가져오는 도구다. (25장)

### Terraform

- [Install Terraform](https://developer.hashicorp.com/terraform/install): 운영체제마다 Terraform을 설치하는 방법이다. (27장)
- [Keycloak Provider](https://registry.terraform.io/providers/keycloak/keycloak/latest) (Terraform Registry): Realm과 클라이언트를 Terraform 파일로 적을 때 쓸 수 있는 항목을 모은 문서다. (27장)
- [Manage sensitive data in your configuration](https://developer.hashicorp.com/terraform/language/manage-sensitive-data): 시크릿이 상태 파일에 남는 문제와, 남기지 않거나 안전하게 두는 방법을 설명한다. (27장)

### PostgreSQL

- [pg_dump](https://www.postgresql.org/docs/18/app-pgdump.html) (PostgreSQL 18): 데이터베이스를 파일로 떠 두는 명령의 설명서다. (28장)
- [pg_restore](https://www.postgresql.org/docs/18/app-pgrestore.html) (PostgreSQL 18): `pg_dump`로 뜬 파일을 데이터베이스에 되살리는 명령의 설명서다. (28장)
- [Continuous Archiving and Point-in-Time Recovery](https://www.postgresql.org/docs/18/continuous-archiving.html) (PostgreSQL 18): 변경 기록을 계속 모아 두었다가 원하는 시각의 모습으로 되돌리는 방법을 설명한다. (28장)
- [PostgreSQL JDBC Driver: Initializing the Driver](https://jdbc.postgresql.org/documentation/use/): 자바 프로그램이 PostgreSQL에 이을 때 주소 끝에 붙이는 값의 목록으로, 얼마나 기다릴지 정하는 값도 여기에 있다. (22장)
- [generic_keycloak_identity_provider.go](https://github.com/keycloak/terraform-provider-keycloak/blob/v5.11.0/provider/generic_keycloak_identity_provider.go) (5.11.0): 계정 중개를 Terraform으로 적을 때 빈칸에 들어가는 기본값을 볼 수 있는 코드다. (27장)

## 10. 브라우저와 앱 프레임워크

- [MDN: Using HTTP cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies): 쿠키가 언제 사라지고 어디로 보내지는지, 어떻게 지키는지 설명한다. (10장)
- [Chrome DevTools: WebAuthn](https://developer.chrome.com/docs/devtools/webauthn): 지문 인식기가 없는 컴퓨터에서 가상 인증기를 만들어 Passkey를 시험하는 방법을 설명한다. (16장)
- [nginx: ngx_http_core_module](https://nginx.org/en/docs/http/ngx_http_core_module.html): nginx의 기본 설정을 모은 문서로, 헤더 하나의 한도를 정하는 `large_client_header_buffers`가 여기에 있다. (9장)
- [Spring Boot: Common Application Properties](https://docs.spring.io/spring-boot/appendix/application-properties/index.html): Spring Boot의 설정을 모두 모은 목록으로, 헤더 크기의 한도와 기본값도 여기에 있다. (9장)
- [Using OpenID Connect (OIDC) and Keycloak to centralize authorization](https://quarkus.io/guides/security-keycloak-authorization) (Quarkus): Quarkus로 만든 앱이 권한 판단을 Keycloak에 맡기는 방법을 설명한다. (11장)
- [nginx: ngx_http_proxy_module](https://nginx.org/en/docs/http/ngx_http_proxy_module.html): 뒤의 서버가 보낸 응답을 받는 설정을 모은 문서로, 헤더를 받는 칸의 크기인 `proxy_buffer_size`가 여기에 있다. (부록)

## 11. 제품과 라이선스

### 가격

1장의 표에 나온 제품들의 가격 안내다. 조건이 자주 바뀌니 고르기 전에 다시 본다.

- [Auth0](https://auth0.com/pricing): 한 달에 로그인한 사람의 수에 따라 달라지는 요금과, 요금제마다 되는 기능을 보여 준다. (1장)
- [Amazon Cognito](https://aws.amazon.com/cognito/pricing/): 한 달에 로그인한 사람의 수로 값을 셈하는 예가 요금제마다 있다. (1장)
- [Okta](https://www.okta.com/pricing/): 직원 한 사람의 한 달 요금을 요금제마다 적었다. (1장)
- [Microsoft Entra ID](https://www.microsoft.com/en-us/security/microsoft-entra-pricing): 직원 한 사람의 한 달 요금과, P1과 P2의 차이를 보여 준다. (1장)
- [ZITADEL](https://zitadel.com/pricing): 맡겨 쓸 때의 요금을 하루에 로그인한 사람의 수로 안내하고, 직접 운영하는 길도 견준다. (1장)
- [Ory](https://www.ory.com/pricing): 맡겨 쓸 때와 직접 운영할 때의 요금제를 나란히 보여 준다. (1장)
- [authentik](https://goauthentik.io/pricing/): 공짜로 쓰는 오픈 소스 판과 돈을 내는 기업판의 차이를 보여 준다. (1장)

### 라이선스와 프로젝트

- [Apache License, Version 2.0](https://www.apache.org/licenses/LICENSE-2.0): Keycloak의 코드를 어떤 조건으로 쓰고 고치고 나눠 줄 수 있는지 정한 라이선스의 전문이다. (1장)
- [Linux Foundation: Trademarks](https://www.linuxfoundation.org/legal/trademarks): Keycloak을 비롯해 이 재단이 가진 상표의 목록이다. (1장)
- [CNCF: Keycloak](https://www.cncf.io/projects/keycloak/): Keycloak이 이 재단에 들어온 날과 지금의 단계를 볼 수 있다. (1장)
- [Red Hat build of Keycloak Life Cycle and Support Policies](https://access.redhat.com/support/policy/updates/red_hat_build_of_keycloak_notes): Red Hat이 제품으로 내놓는 판을 언제까지 지원하는지 정리했다. (1장)
