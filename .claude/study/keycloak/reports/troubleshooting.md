# 부록 "자주 만나는 오류" 보고

## 쓴 파일

- docs/_study/keycloak/appendix-troubleshooting.md (905줄, 묶음 15개, 항목 제목 113개). 그림은 넣지 않았다.
- 700줄 기준은 넘는다. 린트는 부록에 이 기준을 걸지 않고, 다른 스터디의 부록도 1,000줄 안팎이 많다. 처음부터 읽는 쪽이 아니라 문구로 찾아 들어오는 쪽이라 나누지 않았다. 나누면 한 번에 찾을 수 없게 된다.
- 차례는 `[[toc]]`가 아니라 손으로 적었다. `[[toc]]`는 문구 제목까지 모두 실어 백 줄이 넘는다. 묶음마다 `<a id="login-page"></a>` 같은 영문 앵커를 두고 그리로 링크했다. 블로그의 마크다운 엔진(`@vuepress/markdown`)으로 렌더링해 열다섯 개가 모두 이어지는 것을 확인했다. 브라우저에서 누르는 것은 사이트를 빌드한 뒤 한 번 볼 것.

## 실행해서 확인한 것

환경은 공용 실습 서버 26.8.4의 Realm `saessak-kc32`, 배포판 복제본의 `kc.sh … --dry-run`(서버를 띄우지 않는다), 같은 복제본의 `kcadm.sh`다. 화면 문구는 영어와 한국어를 따로 받았다.

### 다시 일으켜 글자까지 맞은 것

- 1절: `Invalid parameter: redirect_uri`, `Client not found.`, `Client disabled.`, `HTTPS required`(화면과 토큰 요청. `Require SSL`을 `All requests`로 바꿔 일으켰다), `Page not found`, `Realm does not exist`(대문자가 섞인 이름 포함), `Unable to find matching target resource method`, `Realm not enabled`, 흐름이 어긋났을 때의 400, SAML 네 문구
- 2절: `Missing parameter: code_challenge_method`, `Invalid scopes: …`, Standard flow와 Implicit flow가 꺼진 문구, `authentication_expired`, `login_required`, `access_denied`
- 3절: `Invalid username or password.`와 로그의 `error` 네 가지, `Account is disabled…`(비밀번호가 맞을 때만 나온다), 쿠키, 시간 초과, `Action expired…`, `Page has expired`, `Update Account Information`, OTP, `Cannot login, credential setup required.`, `Authentication requirements not fulfilled`, `minimum length`
- 4절: 클라이언트 인증, 인가 코드 여섯, 서비스 계정과 비밀번호 여섯, `grant_type` 셋, `Invalid origin`과 `OPTIONS`, 서명한 JWT 다섯, 기기 인증 셋, 토큰 교환 일곱(정책이 막는 것과 대리 로그인 토큰은 빼고)
- 5절: 표의 여섯, 재사용, `Session doesn't have required client`, 발급자, 다른 클라이언트의 토큰
- 6절: UserInfo 다섯, 인트로스펙션, 권한 판단 다섯
- 7절: 401, 403, 404, 409, 400의 대부분, `unknown_error` 둘, `Failed to update realm`, `kcadm.sh` 여섯, 자동 등록 둘, `invite-user`
- 8절: `Invalid redirect uri`, `Do you want to log out?`, `KC-SERVICES0057`
- 9절: 표의 다섯, `Failed to send email…`, 관리자 메일 넷, 만료된 링크와 이미 쓴 링크
- 10절: 바깥 로그인의 502 셋과 500 둘, 거절, `state`와 `code` 누락, `Account already exists`, 관리 역할 매퍼, LDAP 연결 시험의 `SocketReset`과 `UnknownHost`, 닿지 못한 LDAP의 로그인과 동기화, SCIM 404, 401, 403, 409
- 11절: 없는 테마의 로그, `Unknown event listener`
- 12절: `Key material…`, 없어진 옵션 둘, `Hostname v1 options…`, 빌드 옵션, 어긋난 옵션 다섯, DB 경고, `Changes detected…`
- 13절: `Likely misconfiguration detected.` 셋
- 14절: 내보내기 옵션의 문구 셋
- 15절: 선언하지 않은 속성, `Optional`에서 `Default`로, 필수 작업 이름, `{}`로 흐름 풀기, Passkey 스위치, 완전 잠금의 `DELETE`, `attributes`만 담은 `PUT`, `active`를 뺀 SCIM, `kc_idp_hint`, `Remember me`, 역할을 매단 스코프, LDAP 동기화 0명

공용 서버와 시험 서버의 로그에 이미 남아 있던 것을 그대로 옮긴 것: `Full scope allowed`, `Deprecated features…`, `shouldAttachRoute`, `Request received during bootstrapping…`, `Non-secure context detected…`(뒤에 붙는 말 가운데 `Please review whether this direct HTTP usage is expected.`만)

### 보고에서 옮긴 것

- 집필 보고와 본문: `Scopes […] not present…`, 대리 로그인 토큰의 교환, JWT Authorization Grant 셋, `Could not create user…`, `Could not create client: …`, `Can't reset password…`, `Could not add user role mappings!`, Terraform의 두 문구, 연결이 겹친 바깥 계정, `Email domain does not match…`, LDAP이 멈췄을 때의 400, `users failed sync!`, 템플릿 오류, `A provider JAR was updated…`, `registered, but provider not found`, `Failed to send type to …`, 클래스 오류 셋, `KC-SERVICES0047`, `hostname is not configured…`, `--optimized` 첫 시작, Docker 문구, 롤링 업데이트 셋, 들여오기 두 줄, `organization_id`, `ISPN000094`, `Slow query took`, `Bootstrap in progress…`, Spring의 `iss`와 `aud`, KOE 번호
- 오케스트레이터가 전한 셋: 이어 둔 폴더가 비는 것(11절과 15절), DB가 멈췄을 때(14절), 금지 목록 파일(7절). 파일이 없을 때의 500과 로그는 내 Realm에서도 같았다
- 검토 보고(review-09-16.md의 실습 값): `Cannot invoke "AuthenticatorConfigModel.getConfig()"…`, `missingEmployeeNumber`

### 소스나 문구 파일에서만 본 것

- Keycloak 소스: `Split-brain detected…`, `Possibly incorrect state of migration.`, `Local access required`, `Device code is expired`, `Session has expired. Login again with…`, `Non-secure context detected` 뒤에 붙는 말 둘
- 문구 파일: Passkey와 복구 코드의 문구, 금지 목록에 걸렸을 때의 문구 셋
- 다른 제품: 커넥션 풀 라이브러리의 `Sorry, acquisition timeout!`, PostgreSQL 18의 연결과 비밀번호 문구

### 찾기 시험

보고의 문구 가운데 다섯 개를 무작위로 뽑아 이 쪽에서 찾았다. `Could not add user role mappings!`, `Unrecognized field "phone"`, `Public client not allowed to retrieve service account`, `Policy 'Trusted Hosts' rejected…`, `Provided invalid required actions`다. 다섯 모두 걸린 줄에서 한두 문장 안에 뜻과 다음에 할 일이 나왔다. 그 전에 열다섯 개로 해 본 시험에서는 `{"error":"Could not find client"}`처럼 JSON째로 넣으면 걸리지 않았다. 그래서 도입부에 "JSON 응답이라면 따옴표 안의 문장만 넣는다"를 더했다.

## 고친 사실과 근거

본문과 다르게 쓴 것이나 본문에 없던 것이다. 다른 장은 고치지 않았다.

1. **10장 1절의 예시 응답을 고쳐야 한다.** 점심을 먹고 온 민지의 갱신이 `Session not active`로 거절된다고 실려 있는데, 유휴 시간이 끝난 갱신은 `Token is not active`다. 리프레시 토큰의 만료가 유휴 시간과 같게 나오기 때문이다(유휴 6초로 줄이고 8초 뒤에 갱신해 확인). `Session not active`는 토큰이 살아 있는데 세션이 없어졌을 때 나온다. 26장 3절과 28장 5절은 `Token is not active`로 맞게 적혀 있어 지금은 장끼리 어긋난다.
2. 어느 장에도 없던 문구: `HTTPS required`, `Unable to find matching target resource method`, `Realm not enabled`, `authentication_expired`. 특히 `HTTPS required`는 서버를 바깥에 처음 띄운 사람이 먼저 만날 화면이다. 23장에 한 줄 넣을 만하다.
3. 시크릿이 틀린 요청은 인가 코드를 쓰지 않는다. 시크릿을 고쳐 같은 코드를 다시 내니 200이었다. `redirect_uri`, PKCE, 클라이언트가 틀린 요청은 코드를 써 버린다.
4. 시크릿에 `+`나 `%`가 있으면 `Authorization` 헤더에서 퍼센트로 바꿔 적어야 한다. `:`, `@`, `/`, `=`, `&`는 그대로도 통했다. 본문으로 보낼 때는 상관없다.
5. 틀린 시크릿은 `unauthorized_client`, 없거나 꺼진 클라이언트는 `invalid_client`다. `error_description`은 같다.
6. 7장 5절의 표에 없는 값이 둘 더 있다: `user_disabled`(꺼진 계정과 완전히 잠긴 계정), `invalid_email`(메일 주소 없음). `email_send_failed`와 `slow_down`의 `type`은 `SEND_RESET_PASSWORD_ERROR`다. `RESET_PASSWORD_ERROR`로 찾아도 걸리므로 본문이 틀린 것은 아니다.
7. LDAP에 닿지 못할 때 처음 오는 사람은 400이 아니라 틀린 비밀번호 문구를 본다(로그는 `user_not_found`). 동기화도 오류 없이 0명으로 끝난다. 17장 5절에는 전에 들어온 사람의 400만 있다.
8. 흐름이 어긋난 400과 정말로 틀린 비밀번호는 문구가 같지만 화면의 제목이 다르다. 앞은 `We are sorry...`, 뒤는 로그인 화면 그대로다.
9. 금지 목록에 걸렸을 때의 한국어 문구는 둘이다. 전해 받은 "허용되지 않은 비밀번호입니다."는 관리 콘솔과 Admin API의 것이고, 로그인 화면은 "비밀번호가 블랙리스트에 포함되어 있습니다."다. 둘 다 실었다.
10. `Stale token`은 `Not before`뿐 아니라 교체를 켠 Realm에서 두 번 앞선 토큰을 냈을 때도 나오고, 그 앱의 세션도 끊긴다.
11. 24장 4절의 `The option shouldAttachRoute is deprecated`는 실제 문구에서 이름이 백틱으로 싸여 있다. 문구를 복사한 사람은 24장에서 찾지 못한다. 부록에는 실제 글자대로 실었다.

## 본문에서 빼고 부록에만 남긴 것

위 2번의 넷과 `Unsupported grant_type`, `Missing form parameter: grant_type`, 405, `Auth error: Found different client_id…`, `Missing state parameter…`, `Unknown event listener`, `Session has expired…`, `Non-secure context detected`, `Local access required`, PostgreSQL의 연결 문구, 내보내기 옵션의 문구

## 확인하지 못한 사실

- **21, 22장의 문구는 비어 있다.** 끝낼 때까지 reports/21-22.md가 없었다. 검토 보고에 있던 확장 문구 둘만 11절과 15절에 넣고 21장을 링크했다. 보고가 나오면 11절의 `This SPI is internal…` 앞에 같은 꼴로 더하면 된다.
- 위의 "소스나 문구 파일에서만 본 것"은 직접 일으키지 못했다.
- `HTTPS required`가 공인 주소의 HTTP에서 나오는 것은 공식 문서의 설명이다. 실습에서는 조건을 `All requests`로 바꿔 일으켰다.
- 본문에 "확인 필요"로 남긴 자리는 없다.

## 사전에 넣을 용어

- SSH 터널(부록 1절): 내 컴퓨터의 포트를 먼 서버의 포트에 암호화해 잇는 방법. 바깥에 열지 않은 화면을 `localhost`로 볼 수 있다.
- 나머지 용어는 모두 본문의 장에서 이미 풀었다.

## 남긴 린트 항목과 이유

ERROR는 없다. 남은 WARN은 모두 아직 없는 쪽을 가리켜서 난 것이고, 그 쪽이 생기면 사라진다. 쓰는 동안 넷에서 셋으로 줄었다.

- chain: 앞뒤 쪽(31장, 용어 사전) 가운데 아직 없는 것
- link 둘: 21장(`21-custom-authenticator`)

## 뒷정리

- Realm `saessak-kc32`를 지웠다. 공용 Mailpit에서는 내 시험이 보낸 메일 다섯 통만 골라 지웠다.
- 임시 폴더 `{임시 폴더}/kc/w32`에 시험 스크립트와 배포판 복제본이 남아 있다. 지워도 된다.
