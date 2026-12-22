# 옛 17~24장 재검토 (rv5)

2026-12-22, Keycloak 26.8.4(2026-12-21) 기준. 줄 번호는 고치기 전 원문의 것이다. 원문은 `{임시 폴더}/kc/old/keycloak/`에 있다. `docs/_study/keycloak/`의 21장과 23장은 10:14의 커밋(543670c1c)에서 급한 세 곳(아래 "가장 심각한 오류"의 1, 2, 3번)이 먼저 고쳐져 줄이 밀렸다.

새 장 번호는 `toc.md` 초안을 따른다. `guide.md`의 확정 번호로는 테마가 19장, SPI가 20장, Authenticator가 21장, User Storage가 22장이다.

## 읽는 법

근거에 붙인 표시는 셋이다.

- [실습] 26.8.4에 직접 돌려 본 결과. 공용 서버의 내 Realm(`saessak-rv5`)이나, 따로 띄웠던 같은 판의 서버에서 얻었다.
- [소스] 26.8.4 태그의 소스나 배포판 jar에서 확인했다.
- [문서] 공식 문서. 주소는 처음 나올 때 적고, 같은 문서는 이름만 쓴다.

직접 확인하지 못한 것은 "틀린 것"에 넣지 않고 장마다 "확인 필요"로 따로 적었다. 26.8.4 태그의 소스와 문서 원본은 `{임시 폴더}/kc/rv5/src/keycloak-26.8.4`에 있다(`docs/guides`, `docs/documentation`). 임시 폴더라 언제든 지워질 수 있다.

10:09에 처음 낸 뒤 실습 기록, 소스, 문서와 한 줄씩 다시 대조해 고쳤다. 앞의 판을 이미 읽었다면 아래가 달라졌다.

- 19장 6: `/lb-check`는 `stateless`나 `multi-site`를 켰을 때만 있다. 앞의 판은 이 조건을 빠뜨렸다.
- 21장의 SQL 표: 첫 로그인은 79문장, 24개 테이블이다. 앞의 판은 "80쯤, 26개"라고 잘못 적었다.
- 23장 184줄: 나눠 뽑은 사용자 파일은 순서와 상관없이 들어간다. 앞의 판은 이름이 순서를 정한다고 잘못 적었다.
- 20장의 위험한 샘플: `proxy.headers`가 없을 때 어긋나는 것은 이벤트의 IP다. 무차별 대입 방어까지 적은 것은 근거가 없어 뺐다.
- 24장 3의 시작 시간, 17장 2의 줄 번호를 바로잡았다.
- 새로 넣은 것: 17장 6의 하나씩 옮길 때의 함정 둘과 Passkey의 ID 길이, 24장 92줄의 이메일 리스너 기본값, 목차 의견 9번과 10번.

여러 장에 걸친 문제 넷을 먼저 적는다.

1. 스스로 26.0 기준이라고 하지만 24나 25보다 앞선 내용이 많다. 특히 세션 저장, 여러 지역 배치, 테마 기본값은 26.0에서도 이미 틀린 말이었다.
2. 같은 질문에 장마다 답이 다르다. 세션이 어디에 있나(19장 78줄, 21장 129줄과 147줄, 23장 66줄), KeycloakRealmImport가 안에서 무엇을 부르나(20장 226줄, 23장 170줄), 콘솔에서 바꾼 것을 누가 되돌리나(20장 325줄, 22장 395줄).
3. "릴리스 노트로 확인한다"며 독자에게 미룬 자리가 많다(19장 235줄, 20장 409줄과 411줄, 21장 167, 236, 300줄, 24장 180줄과 195줄). 아래에 실제 값을 적었으니 새 글에서는 값을 쓴다.
4. RTO, RPO, 알림 기준, 사용자 수별 권고처럼 출처 없는 숫자가 표로 굳어 있다. 새 글에서는 공식 수치로 바꾸거나 예시 값이라고 밝힌다.

---

## 17장 커스텀 User Storage (새 21장의 바탕)

26.8.4의 jar로 컴파일했다. 133~174줄의 `LegacyUserAdapter`와 181~254줄의 `LegacyUserStorageProvider`는 오류 없이 컴파일된다(글에 없는 `LegacyUser`, `LegacyUserRepository`, Factory는 만들어 넣었다). 그런데 배포해서 로그인하면 되지 않는다. 컴파일만 보고 통과시키면 안 되는 예제다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 133~174, 225~230 | 어댑터가 ID를 정하지 않고, `getUserById`는 ID에서 꺼낸 값으로 `repo.findById`(회원 DB의 기본 키)를 부른다 | 부모 클래스는 ID를 `f:{컴포넌트 ID}:{username}`으로 만든다. 그래서 `getUserById`가 "alice"를 기본 키로 찾다가 실패한다. 생성자에서 `storageId`를 회원 DB의 키로 정해야 한다 | [실습] 토큰의 `sub`가 `f:…:alice`로 나온다. 처음에는 캐시 덕에 되는 듯 보이지만 사용자 캐시를 비우면 리프레시가 `invalid_grant`(Session not active), UserInfo가 401이 된다. Admin API로 그 사용자를 열었을 때는 500이 났다(까닭은 따로 보지 않았다). 고친 뒤에는 `sub`가 `f:…:101`이고 캐시를 비워도 된다. [소스] `AbstractUserAdapterFederatedStorage.getId()` |
| 162~172 | `getEmail`, `getFirstName`, `getLastName`만 재정의한다 | 사용자 프로필은 속성 묶음(`getAttributes`)을 읽는다. 여기에 값이 없어 이메일과 이름이 빈 사용자로 보이고, 기본으로 켜진 필수 작업 `VERIFY_PROFILE`에 걸린다. `getFirstAttribute`, `getAttributeStream`, `getAttributes`도 재정의해야 한다 | [실습] 그대로 배포하면 password grant가 `Account is not fully set up`으로 실패한다. `VERIFY_PROFILE`을 꺼도 토큰에 `email`과 `preferred_username`이 빠진다. 재정의하면 둘 다 나온다 |
| 177 | ID는 `f:<providerId>:<externalId>` | 가운데는 Factory의 ID가 아니라 이 연결 설정(컴포넌트)의 UUID다. 뒤는 따로 정하지 않으면 username이다 | [실습], [소스] |
| 60~62 | Factory는 `ComponentFactory<T, ComponentModel>`과 `ProviderFactory<T>`를 잇는다 | `ComponentFactory<T, UserStorageProvider>` 하나를 잇는다 | [소스] `UserStorageProviderFactory` |
| 113 | `UserQueryProvider.UserQueryMethodsProvider`, "조건부 검색" | 안쪽 인터페이스가 아니라 따로 있는 `UserQueryMethodsProvider`다. 검색 메서드는 모두 여기에 있고, `UserQueryProvider`는 이것과 `UserCountMethodsProvider`를 합친 것이다 | [소스], [문서] https://www.keycloak.org/docs/latest/server_development/ |
| 76, 79~86 | Factory의 `init()`에서 Realm별로 풀을 만들어 둔다 | `init()`은 서버 설정만 받고 Realm의 연결 설정은 모른다. 코드도 `create()`에서 만든다. 변수 이름은 `poolByRealm`인데 열쇠는 컴포넌트 ID다. 콘솔에서 주소를 바꾸거나 연결을 지워도 옛 풀이 남는다(`onUpdate`, `preRemove`, `close` 처리가 없다) | [소스] |
| 117, 303 | `OnUserCache`로 캐시 직전에 속성을 덧붙인다, 선택적 무효화 | 사용자가 캐시에 들어갈 때 불리는 콜백이다. 함께 담아 둘 값은 `CachedUserModel.getCachedWith()`에 넣는다. 무효화 수단이 아니다 | [문서] server_development의 User caches |
| 303 | `remove-imported-users`로 밖에서 지워진 사용자를 정리한다 | 이 연결로 가져온 사용자를 전부 지우는 요청이다. 캐시를 비우는 요청은 `POST /admin/realms/{realm}/clear-user-cache`다 | [소스] `UserStorageProviderResource`, [실습] 204 |
| 316 | 장애 때 캐시된 UserModel로 로그인을 허용한다 | 비밀번호 확인은 캐시되지 않는다. 사용자가 캐시에 있어도 로그인할 때마다 회원 DB를 부른다. DB가 죽으면 비밀번호 로그인은 안 된다 | [실습] 두 번째 로그인에서도 `verifyPassword` 호출 |
| 343 | EventListener로 `USER_STORAGE_FAILURE` 이벤트를 추린다 | 그런 이벤트는 없다. 26.8.4의 `EventType` 어디에도 없다 | [소스] |
| 345 | `org.keycloak.storage`를 DEBUG로 두면 캐시 적중을 본다 | 그 로그는 `org.keycloak.models.cache.infinispan.UserCacheSession`이 TRACE로 낸다 | [소스] |
| 320 | 콘솔은 페이지당 100명을 요청한다 | 콘솔 표의 기본은 한 쪽에 10명이다. 100은 API의 `max` 기본값이다 | [소스] `KeycloakDataTable` |

고친 어댑터의 핵심은 아래와 같다. 이 코드로 로그인, 리프레시, 토큰의 이메일까지 확인했다.

```java
public LegacyUserAdapter(KeycloakSession session, RealmModel realm, ComponentModel model, LegacyUser source) {
    super(session, realm, model);
    this.source = source;
    this.storageId = new StorageId(model.getId(), source.id());   // 회원 DB의 키
}

private String own(String name) {
    return switch (name) {
        case UserModel.USERNAME -> getUsername();
        case UserModel.EMAIL -> getEmail();
        case UserModel.FIRST_NAME -> getFirstName();
        case UserModel.LAST_NAME -> getLastName();
        default -> null;
    };
}
@Override public String getFirstAttribute(String name) { String v = own(name); return v != null ? v : super.getFirstAttribute(name); }
@Override public Stream<String> getAttributeStream(String name) { String v = own(name); return v != null ? Stream.of(v) : super.getAttributeStream(name); }
// getAttributes()도 super의 결과에 네 값을 덮어쓴다
```

### 2. 낡은 것

- 112, 322줄: `searchForUserStream(realm, String, …)`은 폐기 예고됐다. `Map<String, String>`을 받는 메서드를 구현한다. [소스]
- 옛 글에는 없지만 새 코드를 쓸 때 지킬 것: 26.5부터 확장에서 `org.keycloak.credential.UserCredentialManager`를 직접 만들지 말라고 안내한다. `session.users().getUserCredentialManager(user)`를 쓴다. [문서] https://www.keycloak.org/docs/latest/upgrading/
- 주기 동기화를 쓴다면: 설정한 간격의 두 배로 돌던 문제가 26.8.2에서 고쳐졌다. [문서] upgrading

### 3. 근거가 없거나 지나친 것

- 299줄 "1ms 급", 313줄 "2~3초", 338줄 "몇 달이면 대부분 넘어온다"에 근거가 없다.
- 290줄 "매일 지정 시각 일괄 무효화": 그 시각에 한꺼번에 비우는 것이 아니라, 그 시각보다 먼저 담긴 항목을 다음에 읽을 때 버린다. 결과는 비슷하지만 회원 DB에 한꺼번에 몰리지 않는다는 점이 다르다. [소스] `CacheableStorageProviderModel.shouldInvalidate`
- 323줄 "백만 건이면 카운트를 상수로 돌려준다": 콘솔의 사용자 목록은 카운트를 부르지 않는다([소스] `UserDataTable`). 틀린 수를 돌려주게 하는 권고라 빼는 편이 낫다.

확인 필요: 고치지 않은 어댑터로 브라우저에서 로그인하면 프로필을 채우라는 화면이 나올 것이다. password grant로만 확인했다.

### 4. 처음 배우는 사람이 막힐 자리

- 50~65줄: Factory 코드가 없다. `getId()`, `getConfigProperties()`, `META-INF/services/org.keycloak.storage.UserStorageProviderFactory`, jar를 `providers/`에 넣고 `build`하기, 콘솔에서 연결 추가하기까지 이어지는 절차가 필요하다. 지금은 조각만 있다.
- 55줄 "Marker 인터페이스", 91줄 "Capability 인터페이스": 구현한 인터페이스를 보고 Keycloak이 맡길 일을 정한다는 뜻을 먼저 풀어야 한다.
- 176줄 federated storage: 무엇이 회원 DB에 있고 무엇이 Keycloak DB에 있는지 나눈 그림이 필요하다. 역할과 그룹은 `FED_USER_ROLE_MAPPING` 같은 별도 테이블에 들어간다.
- 235~249줄: `supportsCredentialType`, `isConfiguredFor`, `isValid`가 언제 차례로 불리는지 설명이 없다.
- 325~339줄 이관: "로컬로 복사한다"고만 하고 코드도 순서도 없다. 아래 6의 `sub` 문제 때문에 이 장에서 가장 중요한 결정인데 한 줄로 끝난다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 19줄의 제목은 "User Federation 대신"인데 46줄은 LDAP도 같은 SPI의 구현이라고 한다. 13장(새 17장)과 용어를 맞춘다. User Federation은 메뉴 이름이고 LDAP과 직접 만든 저장소가 모두 그 안에 들어간다.
- 21장 231, 232줄은 사용자가 많으면 커스텀 User Storage를 쓰라고 한다. 이 장의 용도(옮길 수 없는 회원 DB)와 맞지 않는다. 21장 쪽이 틀렸다.

### 6. 빠진 것

- 처음에 고를 길이 셋이라는 것. 그대로 붙이기, 로그인할 때 하나씩 옮기기, 한 번에 옮기기. 339줄에 한 번에 옮기기가 한 줄 있지만 고르는 기준이 없다. 한 번에 옮길 수 있으면 User Storage 없이 옛 해시를 읽는 `PasswordHashProvider`만 만들면 된다. [소스] `server-spi`의 `org.keycloak.credential.hash`
- 옮기면 `sub`가 바뀐다는 것. 붙이기만 하면 `sub`가 `f:…:101`이고, 로컬로 가져오면 Keycloak이 새 UUID를 만든다. 앱이 `sub`로 데이터를 묶어 두었으면 이관하는 날 끊긴다. 그래서 옮길 생각이면 처음부터 가져오기 방식으로 시작해야 한다. [문서] server_development의 Import implementation strategy가 "ID를 정하지 말고 Keycloak이 만들게 하라"고 한다.
- 하나씩 옮길 때의 함정 둘. 새 22장의 3절과 5절에 꼭 필요하다. 직접 돌려 보지는 않았고 소스와 문서로 확인했다.
  - 옛 비밀번호가 계속 통한다. 가져온 사용자라도 연결(`federationLink`)이 남아 있으면 Keycloak은 비밀번호를 회원 DB의 Provider에 먼저 묻고, 거기서 틀리면 로컬 해시로 확인한다. 둘 중 하나만 맞아도 로그인된다. 사용자가 Keycloak에서 비밀번호를 바꿔도 회원 DB의 옛 비밀번호로 로그인할 수 있다는 뜻이다. 옮긴 그 자리에서 사용자의 연결을 끊거나, 로컬 비밀번호가 있는 사용자에게는 Provider가 확인을 거절해야 한다. [소스] `org.keycloak.credential.UserCredentialManager.isValid`
  - 연결을 지우면 사용자도 지워진다. 콘솔에서 이 저장소를 삭제하면 그 연결로 가져온 사용자가 모두 함께 삭제된다. 먼저 `unlink-users`로 끊고 나서 지운다. 그때까지 한 번도 로그인하지 않은 사람은 로컬 비밀번호가 없으므로 비밀번호를 다시 정하게 해야 한다(추론). [소스] `JpaUserProvider.preRemove`, [문서] server_development의 Import implementation strategy
- 붙이기만 할 때 Passkey를 쓰려면 ID의 길이를 봐야 한다. WebAuthn은 사용자 ID를 64바이트까지만 받는데 `f:{UUID}:`만으로 39자를 쓴다. 문서는 연결의 ID를 22자짜리로 짧게 만들라고 한다(`KeycloakModelUtils.generateShortId()`). [문서] server_development의 Storage Ids
- 공식 문서가 나누는 두 방식(그때그때 읽기, 가져오기)과 주기 동기화(`ImportSynchronization`).
- 회원 DB 연결을 서버 설정으로 만드는 공식 방법(`--db-kind-<이름>` 등 추가 데이터소스 옵션). [문서] https://www.keycloak.org/server/db

### 7. 살릴 것

- 23~29줄의 "언제 필요한가" 표. 회원 테이블, 우리만의 해시, 회원과 직원이 다른 곳에 있을 때는 그대로 좋은 출발점이다.
- 120~127줄 Lookup과 Query의 구분. [실습] 목록 조회를 구현하지 않아도 로그인은 되고, 콘솔 검색에는 나오지 않는다.
- 256~275줄의 순서(찾기, 비밀번호 확인, 토큰). 실제 호출 순서와 맞다.
- 287~293줄의 캐시 정책 다섯 이름. 모두 맞다.
- 315줄 "관리자 계정은 로컬에 남긴다", 338줄 "로그인할 때 하나씩 옮긴다".

---

## 18장 테마 (새 22장의 바탕)

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 35 | 로그인 화면의 기본 테마는 `keycloak` | `keycloak.v2`. 26.0부터다 | [실습] 로그인 HTML이 `/login/keycloak.v2/css/styles.css`를 부른다. [문서] 26.0 릴리스 노트 |
| 36, 44 | 계정 콘솔의 기본은 `keycloak.v2`(React) | `keycloak.v3`. 24에서 기본이 됐고 v2는 25.0에서 없어졌다 | [실습] `serverinfo`의 테마 목록에 v3만 있다. [문서] 24.0, 25.0 릴리스 노트 |
| 88, 220 | `parent=keycloak` | 이렇게 만들면 옛 화면(PatternFly 3, 4)이 나온다. 지금 화면을 이어받으려면 `parent=keycloak.v2`와 `styles=css/styles.css css/brand.css`다. 옛 로그인 테마는 폐기 예고 상태다 | [실습] 두 테마를 그려 비교. [소스] `Profile`의 `LOGIN_V1` |
| 183~197 그림 | `mycorp`에서 `keycloak`을 거쳐 `keycloak/login/login.ftl`을 쓴다 | `keycloak` 로그인 테마에는 `.ftl`이 하나도 없다. CSS와 그림, 문구뿐이고 화면은 `base`에서 온다. 반면 `keycloak.v2`는 제 `login.ftl`을 갖고 `base`를 바로 잇는다. `keycloak.v2`가 `keycloak`을 잇는 것도 아니다 | [소스] 배포판의 `keycloak-themes` jar |
| 105, 257 | 언어 목록은 테마의 `locales`와 Realm 설정의 교집합 | 로그인 화면의 언어 목록은 Realm의 `Supported locales`만 따른다. 테마의 `locales`는 관리 콘솔에서 고를 수 있는 후보를 정할 뿐이다 | [실습] 테마 `en,ko,ja`, Realm `ko,en,fr`일 때 화면에 셋(en, fr, ko)이 나온다. [소스] `LocaleBean` |
| 109 | `spi-theme-default-cache-themes=false` | 그런 이름은 없다. `--spi-theme--cache-themes=false --spi-theme--cache-templates=false --spi-theme--static-max-age=-1`이다. `start-dev`는 셋 다 이렇게 되어 있다 | [문서] https://www.keycloak.org/ui-customization/themes, [소스] `application.properties` |
| 280 그림 | `GET /realms/myrealm/login?locale=ko` | 없는 주소다(404). 인가 요청에 `ui_locales=ko`를 붙이거나 브라우저의 `Accept-Language`로 고른다. `locale=ko`는 무시된다 | [실습] |
| 109 | Login, Account, Email을 Realm 단위로 고른다 | Admin도 고를 수 있고, 로그인 테마는 클라이언트마다 다르게 정할 수 있다 | [소스] `DefaultThemeSelectorProvider` |

### 2. 낡은 것

- 26.0: `footer.ftl` 하나로 로그인 화면의 바닥글을 넣는다. 공용 리소스 경로도 `vendor/…`로 바뀌었다.
- 26.5: 로그인 화면의 문구에 HTML과 HTML 엔티티를 쓸 수 없다(`termsText`만 예외).
- 26.6: `base` 테마는 콘솔에서 고를 수 없다.
- 26.7: FreeMarker가 2.3.32의 기본값으로 바뀌어 옛 문법에 기댄 템플릿이 달라질 수 있다. 로그인 화면의 단추 배치도 바뀌었다.
- 26.8: 소셜 로그인 단추를 새로 그렸다. `social-providers.ftl`이나 아이콘 CSS를 덮어쓴 테마는 깨질 수 있다.
- 모두 [문서] upgrading.

### 3. 근거가 없거나 지나친 것

- 224줄 "템플릿을 복사하지 않았으니 판이 올라도 그대로다": 템플릿은 그렇지만 CSS는 아니다. 부모의 클래스 이름이 PatternFly 3에서 5로 바뀐 것처럼 색과 배경 규칙이 맞지 않게 될 수 있다.
- 228줄 "한국어는 반드시 직접 다듬어야 한다": 한국어 번역이 들어 있다. 다만 다 되어 있지는 않다. 로그인 문구 526개 가운데 44개, 메일 문구 73개 가운데 5개가 한국어에 없어 Realm의 기본 언어나 영어로 나온다. [소스] 26.8.4의 테마 jar, `LocaleUtil.getParentLocale`
- 25~29줄의 "오버라이드 빈도"에 근거가 없다.

### 4. 처음 배우는 사람이 막힐 자리

- 138~158줄: `registrationLayout`이 `section` 값을 바꿔 가며 안쪽을 여러 번 부른다는 설명이 없다. 모르면 `<#if section = "header">`가 무슨 뜻인지 알 수 없다.
- 89줄 `import=common/keycloak`, 91줄 `${url.resourcesPath}`, 169줄 `rb`, 172줄 `auth`: 이름만 나온다.
- 117~136줄: FreeMarker 문법이 뜻 없이 늘어서 있다. 화면 하나를 고치며 필요한 것만 꺼내는 편이 낫다.
- 48줄: jar로 묶을 때 꼭 필요한 `META-INF/keycloak-themes.json`이 없다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 24장 404, 405줄은 테마 파일 경로와 템플릿이 옛 판에서 그대로 온다고 한다. 위 2와 어긋난다.

### 6. 빠진 것

- 코드 없이 문구만 바꾸는 길. `Realm settings`의 `Localization`에서 문구를 덮어쓸 수 있고 API로도 된다. [실습] `PUT /admin/realms/{realm}/localization/ko/loginAccountTitle`(`Content-Type: text/plain`) 뒤에 한국어 화면의 제목이 바뀌었다.
- 로고와 색을 고르는 Quick Theme. 아직 실험 기능이라 `--features=quick-theme`으로 켜야 한다. [문서] https://www.keycloak.org/ui-customization/quick-theme
- 판이 오를 때 덮어쓴 템플릿을 새 판의 원본과 견주는 절차. [문서] upgrading의 Migrating themes
- 메일 테마를 실제로 보내 확인하기(Mailpit), 어두운 화면(`darkMode`).

### 7. 살릴 것

- 50~80줄의 디렉터리 그림, 179줄 "바꿀 파일만 덮어쓴다"는 원칙.
- 142~158줄의 `login.ftl` 뼈대. [실습] 그대로 그려지고 로그인 폼이 나온다. 부모는 `keycloak.v2`로 바꿔 다시 확인한다.
- 241~251줄의 한국어 문구 예. [실습] 그대로 적용된다.
- 266줄의 `MessageFormat` 주의(중괄호), 270줄의 HTML과 텍스트 두 벌. 모든 문구가 `MessageFormat`을 지나므로 작은따옴표도 `''`로 두 번 적어야 한다고 더한다. [소스] `MessageFormatterMethod`

---

## 19장 클러스터링 (새 24장의 바탕)

여덟 장 가운데 가장 많이 틀렸다. 고쳐 쓰지 말고 버리고 새로 쓴다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 78, 366~368, 390 | 오프라인 세션만 DB에 있다. 노드가 모두 재시작하면 전원 로그아웃된다 | 26.0부터 일반 세션도 DB에 저장하는 것이 기본이다. 캐시는 사본이다. 로그인 실패 횟수도 26.8부터 DB에 있다 | [실습] 두 노드를 강제로 죽이고 한 대만 다시 띄웠더니 옛 리프레시 토큰이 그대로 통했다. 잠긴 사용자도 잠긴 채였다. [문서] 26.0, 26.8 upgrading |
| 14, 66~76 | 캐시는 5종 | 공식 표는 13개다. 실제 구성은 아래 표를 쓴다. `loginFailures`는 이제 만들지 않고 `clientSessions`가 빠져 있다 | [실습] 적용된 설정을 로그로 출력. [문서] https://www.keycloak.org/server/caching |
| 225~233 | `cache=ispn`에 `cache-remote-*`를 적어 외부 Infinispan에 붙인다 | 서버가 뜨지 않는다. 이 옵션은 `multi-site`나 `clusterless` 기능을 켰을 때만 쓴다 | [실습] `cache-remote-host available only when feature 'multi-site' or 'clusterless' is set` |
| 182, 215~219, 369, 391 | 26부터 외부 Infinispan을 권장한다. 세션을 지키려면 분리한다 | 한 지역에서 외부 Infinispan을 쓰는 구성은 지원된 적이 없다. 26.0은 그런 설정이면 시작을 거부했고 26.3에서 실험 기능마저 없앴다. 세션을 지키는 일은 DB가 한다 | [문서] 26.0 "External Infinispan in a single-site setup", 26.3 "Usage of remote stores…" |
| 288, 315~323, 393 | 두 지역은 Active/Passive가 권장이고 Active/Active는 권장하지 않는다 | Active/Passive는 23에서 미리 보기, 24에서 지원됐고, 26.0부터는 두 곳이 동시에 요청을 받는다. 그 구성(`multi-site`)도 26.8에서 폐기 예고됐다. 지금 권하는 것은 외부 Infinispan 없이 DB로 잇는 `stateless`(multi-cluster v2)다. 세 가지 이유(세션 ID가 겹친다 등)는 문서에 없다 | [문서] https://www.keycloak.org/high-availability/introduction |
| 288, 306, 311, 323, 330 | 지리적으로 떨어진 두 곳을 비동기로 복제한다 | 공식 구성은 Infinispan도 DB도 동기 복제이고, 같은 지역이나 그만큼 가까운 망이 전제다. v2는 커밋 지연 10ms 미만을 요구한다 | [문서] https://www.keycloak.org/high-availability/multi-cluster-v2/introduction |
| 355~362, 385, 394 | 기본값이 `DENY_READ_WRITES`라 다수 쪽만 쓰기를 한다 | Infinispan의 기본값은 `ALLOW_READ_WRITES`이고 Keycloak은 이 값을 건드리지 않는다. `DENY_READ_WRITES`도 다수결이 아니라 "사본이 모두 같은 쪽에 있을 때만" 허용하는 방식이다. Keycloak은 DB의 `JGROUPS_PING` 표로 갈라진 것을 알아채고, 작은 쪽(수가 같으면 주소 순서로 진 쪽) 노드가 스스로 준비되지 않음(`/health/ready` DOWN)이 된다 | [실습] 26.8.4의 Infinispan 16.0.15로 기본값 출력. [소스] `KEYCLOAK_JDBC_PING2.healthStatus()` |
| 62, 119 | 대부분 `owners=2`이고 세션이 많으면 이 값이 메모리를 좌우한다 | 세션 캐시 넷은 사본 1개, 노드마다 10,000개까지다. 사본 2개는 `authenticationSessions`와 `actionTokens`뿐이다 | [실습] |
| 153~155, 384 | 쿠버네티스에서는 `DNS_PING`이 표준이고 `--cache-stack=kubernetes` 빌드 옵션을 쓴다 | 26.1부터 기본은 `jdbc-ping`(DB로 서로를 찾는다)이고 `kubernetes` 스택은 26.3에서 폐기 예고됐다. `--cache-stack`은 25부터 실행할 때 주는 옵션이다 | [실습] 설정 없이 두 노드가 묶였다. [문서] 26.1, 26.3, 25.0 upgrading |
| 237~284, 386, 392 | 캐시마다 SYNC와 ASYNC를 고른다. 로그인 실패는 ASYNC | 분산 캐시와 복제 캐시는 모두 SYNC로 정해져 있다. 기본 캐시의 설정을 XML로 바꾸는 것은 지원되지 않고 `--cache-config-mutate=true`를 켜야 한다 | [실습] 출력된 설정, [문서] caching |
| 255, 256 | SYNC는 모든 노드가 같은 상태이고 지연이 노드 수에 비례한다 | 분산 캐시는 사본을 맡은 노드에만 쓴다. 노드가 늘어도 한 번 쓰는 데 드는 일은 늘지 않는다 | [소스] 사본 수 고정 |
| 53 | JGroups는 클러스터를 구성할 때만 켜진다 | 운영 모드(`start`)는 한 대여도 채널을 연다. `start-dev`만 로컬 캐시다 | [실습] 한 대만 띄운 로그에 `Starting JGroups channel … jdbc-ping` |
| 33, 68 | 세션을 DB에 매번 쓰지 않는다 | 로그인과 리프레시마다 세션 테이블에 쓴다. 대신 잃어도 되는 데이터라 비동기 커밋을 쓴다 | [실습] SQL 로그(21장 표), [문서] 26.7 upgrading |
| 76 | `actionTokens`는 이메일 확인 토큰을 보관한다 | 토큰은 서명된 값이라 보관하지 않는다. 이미 쓴 토큰과 한 번만 써야 하는 값의 기록이다. 취소한 액세스 토큰만은 26.0부터 DB에도 적어 두었다가 다시 켤 때 읽는다 | [문서] caching, 26.0 upgrading, [소스] |

26.8.4의 실제 캐시 구성이다. 새 24장 2절의 표로 써도 된다. [실습]

| 캐시 | 나누는 방식 | 사본 | 노드당 상한 | 원본 |
|---|---|---|---|---|
| `realms`, `users`, `authorization` | 노드마다 따로 | 없음 | 10,000 | DB |
| `keys`, `crl` | 노드마다 따로 | 없음 | 1,000 | 바깥에서 다시 받는다 |
| `work` | 모든 노드에 복제 | 전부 | 없음 | 없음. "이 값이 바뀌었으니 버려라"는 알림이다 |
| `sessions`, `clientSessions`, `offlineSessions`, `offlineClientSessions` | 나눠 갖기 | 1 | 10,000 | DB |
| `authenticationSessions`, `actionTokens` | 나눠 갖기 | 2 | 없음 | 메모리뿐(취소한 토큰의 기록만 DB에도 있다. `stateless`를 켜면 모두 DB) |

### 2. 낡은 것

- 157~173줄: 옛 프로토콜 이름이다. 지금 기본 스택은 `FD_SOCK2`, `VERIFY_SUSPECT2`, `FRAG4` 같은 새 이름을 쓴다. 노드 사이 통신은 26.2부터 저절로 TLS로 암호화되므로 직접 스택을 짤 일이 거의 없다.
- 49줄: 붙박이 연결(sticky session)은 26.6의 개선 뒤로 이득이 크지 않다고 안내한다. 쿠키에 노드 이름을 붙이는 기능은 26.8에서 폐기 예고됐다. 한편 패치 판을 무중단으로 올릴 때는 붙박이 연결을 권하므로 둘을 함께 설명한다.
- 180줄: 26.5부터 세션 캐시는 노드가 드나들 때 데이터를 옮기지 않는다. [실습] 출력된 설정에서 세션 캐시 넷은 `state-transfer enabled="false"`이고, 새 노드가 들어왔을 때 데이터를 옮긴 작업(`ISPN000973 … state-transfer-…`)은 `actionTokens`, `authenticationSessions`, `work`에만 찍혔다. `ISPN100002: Starting rebalance`는 세션 캐시 이름으로도 찍히므로, 그 줄만 보고 세션을 옮겼다고 읽으면 안 된다.
- 26.8: 노드 이름과 클러스터 이름을 정하는 옵션(`--cache-embedded-node-name`, `--cache-embedded-cluster-name`)이 생겼다. 같은 DB에 이름이 다른 클러스터가 붙으면 노드가 스스로 비정상이라고 알린다.

### 3. 근거가 없거나 지나친 것

- 325~331줄의 RTO, RPO. "5~30분"과 "수 초"에 근거가 없다. 공식 문서의 표는 노드나 한 지역이 죽어도 데이터 손실이 없고, 회복은 몇 초에서 몇 분(로드밸런서에 달렸다)이라고 적는다. 다만 DB가 갑자기 죽으면 1초 안쪽의 세션 기록은 잃을 수 있다. [문서] https://www.keycloak.org/high-availability/multi-cluster-v2/concepts
- 284줄 "대부분 실무에서는 전부 SYNC로 통일한다".

확인 필요: 374줄 "DB가 멈춰도 기존 세션 검증은 캐시로 계속된다". 시험하지 못했다.

### 4. 처음 배우는 사람이 막힐 자리

- 22줄: 첫 문단에 "인메모리 분산 데이터 그리드", 트랜잭션, 쿼리, 영속화가 한꺼번에 나온다. 새 장은 "한 대가 멈추면 무엇을 잃나"에서 시작하는 편이 낫다.
- 59줄의 JGroups와 디스커버리는 142줄에 가서야 설명한다. XSite(17줄)와 Hot Rod(186줄)는 끝까지 풀지 않는다.
- 캐시와 DB 가운데 어느 쪽이 원본인지 한 문장도 없다. 이 장을 이해하는 열쇠다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 21장 3절과 주제가 겹치고 답이 다르다. 새 글에서는 24장이 "어디에 있고 한 대가 죽으면 어떻게 되나", 26장이 "그래서 DB가 얼마나 바쁜가"를 맡는 것이 자연스럽다.
- 23장 311줄, 330~336줄과 20장 421줄의 XSite도 이 장의 틀린 전제에서 나왔다.

### 6. 빠진 것

- 한 노드에서 설정을 바꾸면 다른 노드는 어떻게 아는가(`work` 캐시).
- 열어야 할 포트: 7800(데이터), 57800(죽음 감지). [문서] caching
- 제대로 묶였는지 보는 법: 로그의 `ISPN000094`에 적힌 노드 수, 지표 `vendor_cluster_size`, `JGROUPS_PING` 표.
- 로드밸런서가 볼 주소. `/health/ready`이고 관리 포트 9000에 있다. 공개 포트의 `/lb-check`는 `stateless`나 `multi-site`를 켰을 때만 있다([실습] 기본 설정에서는 404). 내려갈 때의 여유(`--shutdown-delay` 1초, `--shutdown-timeout` 10초)도 함께 다룬다. [문서] https://www.keycloak.org/server/reverseproxy
- 켜지는 동안의 응답. [실습] 두 노드를 강제로 죽인 뒤 다시 띄우자 DB에 남은 죽은 노드의 기록을 보고 묶이기를 2초씩 거듭 시도하느라 준비되는 데 37초가 걸렸다(평소 2~5초). 시도 한도는 10번이다([소스] JGroups의 `max_join_attempts`). 그동안 요청에는 503과 `Bootstrap in progress`가 나갔다.
- 로그인하던 중이던 사람은 모든 노드가 꺼지면 처음부터 다시 해야 한다는 것. [문서] upgrading

### 7. 살릴 것

- 55~62줄의 "언제 신경 써야 하나" 구성, 112~117줄 두 방식의 정의(예로 든 `owners` 값은 고친다), 144줄의 "먼저 떠 있는 노드가 누구인지 찾는다"는 설명.
- 337~353줄 갈라진 클러스터 그림. 결론만 위 표대로 바꾼다.

두 대로 하는 실험은 09:38~09:41에 여기까지 했다. 갈라진 클러스터에서 작은 쪽이 DOWN이 되는 모습은 보지 못했다.

---

## 20장 쿠버네티스와 Operator (새 25장의 바탕)

글의 YAML을 26.8.4의 CRD 스키마와 견줬다. `Keycloak`(93~140줄)과 `KeycloakRealmImport`(174~214줄)의 필드 이름과 타입은 `v2alpha1`, `v2beta1` 모두에 맞는다. 문제는 필드가 아니라 설명이다. 쿠버네티스에 올려 보지는 못했다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 216~226 그림과 글 | Operator가 Admin REST API로 Realm을 만든다 | `kc.sh import --override=false`를 돌리는 Job을 띄운다. 23장 170줄이 맞다 | [소스] `KeycloakRealmImportJobDependentResource`, [문서] https://www.keycloak.org/operator/realm-import |
| 172, 230, 426 | 최초 생성과 덮어쓰기를 처리한다, 동기화한다 | 새 Realm만 만든다. 이미 있으면 건너뛰고, 고치거나 지우지 않는다. 끝나면 CR을 지우라고 한다 | [문서] realm-import, [실습] 같은 명령이 `already exists. Import skipped` |
| 325, 371, 428 | 콘솔에서 바꾸면 Argo CD가 OutOfSync를 띄우고 `selfHeal`이 되돌린다. 콘솔이 읽기 전용이 된다 | Argo CD는 쿠버네티스 리소스만 견준다. 콘솔에서 바꾼 값은 Keycloak DB에 있고 CR은 그대로라 알아채지 못한다. CR을 다시 적용해도 있는 Realm은 바뀌지 않는다 | [문서] realm-import "Changes … performed directly on Keycloak are not synced back in the CR" |
| 379~383 | 이미지 태그를 바꾸면 롤링 업데이트한다. 패치는 안전하고 마이너(25에서 26)도 대부분 된다 | 기본 전략은 `RecreateOnImageChange`라 이미지를 바꾸면 모두 내렸다가 올린다. 멈춘다. `update.strategy: Auto`로 바꿔야 같은 마이너 안의 패치를 롤링한다. 마이너는 안 된다. 25에서 26은 메이저다. 패치도 예외가 있다. 26.8.2의 안내는 클라이언트 등록 정책이 바뀌었으니 롤링하지 말고 모두 내렸다가 올리라고 한다. 판정 도구는 26.8.1에서 26.8.4로 가는 롤링을 된다고 답하므로([실습]) 안내문을 따로 읽어야 한다 | [문서] https://www.keycloak.org/operator/rolling-updates, 26.8.2 upgrading. [소스] CRD 기본값 |
| 77~87 | `kubernetes.yml` 하나를 적용하면 CRD 둘이 등록된다 | 그 파일에는 CRD가 없다. 문서의 명령은 `kubectl apply -k 'github.com/keycloak/keycloak-k8s-resources/kubernetes?ref=26.8.4'`다. CRD는 넷이다(`keycloakoidcclients`, `keycloaksamlclients`가 늘었다) | [실습] 26.8.4 파일 확인. [문서] https://www.keycloak.org/operator/installation |
| 57~71 | OLM 구독을 `Automatic`으로, `community-operators`를 `olm`에서 | 공식 문서는 `Manual`을 강하게 권한다. 자동이면 Keycloak까지 따라 올라가고 DB가 바뀌어 되돌릴 수 없다. 순수 쿠버네티스의 카탈로그 이름은 `operatorhubio-catalog`(네임스페이스 `olm`)다 | [문서] installation, https://operatorhub.io/install/keycloak-operator.yaml |
| 209~213 | 그룹 이름을 `/engineering`, `/engineering/backend`로 쓴다 | 이름에 경로를 쓰면 이름이 정말 "/engineering"인 그룹이 생기고 경로가 `//engineering`이 된다. 이름은 `engineering`, 하위 그룹은 `backend`다 | [실습] 이 본문으로 Realm을 만들어 보니 `/engineering/backend`가 404 |
| 415 | HPA가 `instances`를 조작하지 못한다 | CR에 scale 하위 리소스가 있어 HPA가 `Keycloak` CR을 직접 가리킬 수 있다 | [소스] CRD의 `scale`, [문서] https://www.keycloak.org/getting-started/getting-started-scaling-and-tuning |
| 387, 402 | PDB를 두면 롤링 재시작 때도 언제나 둘은 살아 있다 | PDB는 노드를 비울 때처럼 쫓아내는 경우만 막는다. StatefulSet의 롤링 업데이트는 PDB에 묶이지 않는다 | [문서] https://kubernetes.io/docs/concepts/workloads/pods/disruptions/ |
| 155 | Operator가 `DNS_PING`을 설정한다 | 26.3부터 Operator도 `jdbc-ping`이다 | [문서] 26.3 upgrading, [소스] |
| 160~168 | `READY`, `STATUS` 열이 나오고 조건 문구가 보인다 | CRD에 출력 열이 없어 이름과 나이만 나온다. 상태는 조건 `Ready`, `HasErrors`, `RollingUpdate`, `RecreateUpdateUsed`로 본다 | [소스] CRD, `KeycloakStatusCondition` |
| 148 | `hostname.strict`는 Admin URL 강제 일치 | 요청 헤더에서 주소를 알아내지 않고 정해 둔 `hostname`만 쓴다는 뜻이다 | [문서] CRD 설명, https://www.keycloak.org/server/hostname |
| 51 | 루프를 초당 여러 번 돈다. 지운 Pod를 Operator가 다시 만든다 | 변화를 알림으로 받고, 그 밖에는 60초(진행 중이면 10초)마다 다시 본다. Pod를 되살리는 것은 StatefulSet이다 | [소스] `KeycloakController`, `application.properties` |
| 408 | 힙은 `container_memory_usage_bytes`로 보고 `-Xmx`를 75%로 준다 | 그 지표는 컨테이너 전체 메모리다. 힙은 `jvm_memory_used_bytes{area="heap"}`이다. 컨테이너에서는 힙이 이미 한도의 70%로 잡힌다 | [소스] `kc.sh`, [문서] https://www.keycloak.org/high-availability/single-cluster/concepts-memory-and-cpu-sizing |
| 409, 421 | `vendor_cache_*`가 많으면 외부 Infinispan으로, XSite 지연을 본다 | 19장의 틀린 전제다. 항목 수는 `vendor_statistics_approximate_entries_unique`이고, 답은 캐시 상한을 늘리는 것이다 | [실습], 19장 |

그대로 쓰면 위험한 샘플(93~140줄)이다.

- 3대에 `poolMaxSize: 100`이면 최대 300이라 PostgreSQL 기본 한도 100을 넘는다. 21장 88줄이 스스로 하지 말라고 한 계산이다. 공식 예시는 최소, 처음, 최대를 모두 30으로 둔다(3대면 90).
- 272~301줄처럼 Ingress에서 TLS를 풀면 `proxy.headers: xforwarded`가 필요하다. 없으면 이벤트에 남는 IP가 모두 Ingress의 것이 된다. 이 설정을 켤 때는 네트워크 정책으로 Ingress만 들어오게 한다. [문서] https://www.keycloak.org/operator/basic-deployment
- 294줄은 `/` 전체를 연다. 문서는 `/realms/`, `/resources/`, `/.well-known/`만 열고 `/admin/`과 `/realms/master/`는 안에서만 쓰라고 한다. [문서] https://www.keycloak.org/server/reverseproxy

### 2. 낡은 것

- 95, 176줄: `k8s.keycloak.org/v2alpha1`은 26.6부터 폐기 예고다. `v2beta1`을 쓴다. 필드는 같다.
- 78줄 `26.0.0`.
- 123, 280~283, 303줄의 ingress-nginx: 쿠버네티스 프로젝트가 2026년 3월로 유지보수를 끝냈다. 새 글의 본보기로 삼지 않는다. [문서] https://kubernetes.io/blog/2025/11/11/ingress-nginx-retirement/
- 202~204줄 `bearerOnly`: 26.7부터 폐기 예고. 흐름을 하나도 켜지 않은 클라이언트로 만든다.
- 클라이언트를 선언으로 관리하는 `KeycloakOIDCClient`, `KeycloakSAMLClient`가 생겼다. 26.8에서 미리 보기다. RealmImport와 달리 바꾸고 지우는 일까지 한다. 콘솔에서 바꾼 것을 알아채지는 못하고, 다음에 맞출 때 덮어쓴다. 이 글이 RealmImport에 기대한 일에 가장 가까운 것이 이것이다. [문서] https://www.keycloak.org/operator/managing-clients
- Operator가 `NetworkPolicy`, `ServiceMonitor`, 세 종류의 탐침을 스스로 만든다. 420줄처럼 따로 붙일 일이 없다.

### 3. 근거가 없거나 지나친 것

- 23~27줄의 추천 칸, 146줄 "최소 2, 권장 3", 236줄 "프로덕션에서는 보통 끈다".
- 410, 411줄 "p95가 500ms를 넘으면 늘린다", "상한에 닿으면 풀을 키운다": 공식 문서는 연결이 모자라면 풀보다 먼저 `--http-pool-max-threads`를 맞추고 느린 쿼리를 보라고 한다.
- 303줄: 502의 까닭이 요청 쿠키인지 응답 헤더인지 확인 필요.

### 4. 처음 배우는 사람이 막힐 자리

- Operator, CR, CRD, StatefulSet, reconcile이 1절에 한꺼번에 나온다. "사람이 하던 일을 대신하는 프로그램", "주문서"로 하나씩 풀 자리가 필요하다.
- 240~246줄: 문서의 이름은 passthrough, edge, reencrypt 셋이다. 글은 reencrypt를 "Edge (Re-encrypt)"라고 불러 edge의 한 종류로 읽힌다. 어디서 암호가 풀리는지 그림 하나가 필요하다.
- 364~371줄의 `prune`, `selfHeal`, OutOfSync는 뜻 없이 나온다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 22장 309~316줄은 "Operator가 Realm을 만들고 Terraform이 채운다"고 한다. 그런데 22장의 HCL은 `keycloak_realm`을 새로 만들라고 한다. 이미 있는 Realm이면 실패한다([실습] 같은 이름으로 만들면 409).
- 22장 395줄과 이 장 325줄은 같은 오해다.
- 24장 5절의 롤링 이야기와 겹치고 둘 다 틀렸다.

### 6. 빠진 것

- 첫 관리자 비밀번호가 `<이름>-initial-admin` Secret에 들어 있다는 것.
- Realm 파일의 비밀을 `spec.placeholders`로 Secret에서 채우는 법. 231줄은 External Secrets나 SealedSecrets로 "감싸라"고 하는데, 그 도구들은 Secret을 만들 뿐 CR 안의 값을 가려 주지 않는다.
- 자원 기본값(요청 1700MiB, 한도 2GiB)과 공식 셈법(비밀번호 로그인 초당 15번에 1 vCPU, Pod 기본 1250MB).
- 직접 만든 이미지와 `startOptimized`, CR을 고칠 수 있는 사람은 네임스페이스 관리자와 같다는 보안 안내.

### 7. 살릴 것

- 29줄의 "원하는 상태와 지금 상태를 견준다"는 설명, 252~268줄의 cert-manager 예, 327~344줄의 overlay 구조, 389~400줄의 PDB(라벨 `app: keycloak`은 맞다. `app.kubernetes.io/instance`를 더하면 한 네임스페이스에 둘이 있어도 안전하다).
- 230줄의 결론, 곧 "운영 중인 Realm을 고칠 때는 Admin API나 Terraform을 쓴다"는 옳다. 까닭만 바꾼다.

---

## 21장 데이터베이스와 성능 (새 26장의 바탕)

실습 DB(PostgreSQL 18)의 스키마를 직접 봤다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 175~181 | 만료된 오프라인 세션을 세는 SQL. 많으면 SQL로 지운다 | `last_session_refresh`는 초 단위인데 1000을 곱한 값과 견준다. 그래서 모든 행이 만료로 나온다. 같은 테이블에 일반 세션(`offline_flag='0'`)도 있다. 이 조건으로 지우면 전원이 로그아웃된다. 지울 필요도 없다. 만료된 세션은 서버가 3분마다 지운다 | [실습] 36건 가운데 36건이 만료로 나왔다. 바르게 세면 0건이다. [소스] 정리 주기 180초 |
| 181 | `kc.sh` 관리자 API로 정리한다 | 그런 기능은 없다 | [실습] `kc.sh`의 명령 목록 |
| 133~141, 302 | 25까지 시작할 때 오프라인 세션을 모두 읽는 것이 기본이었다 | 24와 그 앞의 기본은 필요할 때 읽는 것이었다. 미리 읽기는 24에서 폐기 예고, 25.0에서 삭제됐다. 로그 예시도 지어낸 것이다 | [문서] 24.0, 25.0 upgrading |
| 145, 160~167 | 26의 세션 저장은 기본이 아니라서 켜야 한다. `preloadOfflineSessions=false`를 적는다 | 26.0부터 기본으로 켜져 있다. 적어 둔 옵션은 없는 이름이고, 넣으면 아무 말 없이 무시된다 | [실습] 옵션을 넣어도 경고 없이 떴다. [문서] 26.0 upgrading |
| 120~131 | 일반 세션은 메모리, 오프라인 세션만 DB. 오프라인은 명시적으로 거둘 때까지 간다 | 둘 다 `OFFLINE_USER_SESSION`에 있고 `OFFLINE_FLAG`로 나뉜다. 오프라인 세션도 30일 동안 쓰지 않으면 끝난다 | [실습] 일반 로그인 뒤 `offline_flag='0'` 행이 생긴다 |
| 32 그림 | `CLIENT_ROLE` 테이블 | 없다. 클라이언트 역할도 `KEYCLOAK_ROLE`에 있고 `CLIENT_ROLE`은 그 안의 참/거짓 열이다 | [실습] |
| 67 | 대부분을 `ON DELETE CASCADE`로 지운다 | 거꾸로다. 외래 키 78개 가운데 5개만 그렇고 사용자 쪽에는 하나도 없다. 지우는 순서는 서버 코드가 맡는다. 사용자를 SQL로 지우면 안 되는 까닭이기도 하다 | [실습] `pg_constraint` |
| 173 | 실제 테이블 이름은 대문자다 | PostgreSQL에는 소문자로 만들어진다. 큰따옴표로 감싼 대문자는 오류다 | [실습] `relation "OFFLINE_USER_SESSION" does not exist` |
| 193~197 | 인덱스 표 | 아래 표로 바꾼다. `IDX_USER_USERNAME`과 `IDX_USER_ROLE`은 없고, `IDX_USER_ATTRIBUTE`는 속성 검색용이 아니다 | [실습] `pg_indexes` |
| 201 | 속성 검색은 전체를 훑으니 `(NAME, VALUE, USER_ID)`를 더한다. `UserQueryProvider.searchByAttribute` | `IDX_USER_ATTRIBUTE_NAME (name, value)`가 이미 있다. 메서드 이름은 `searchForUserByUserAttributeStream`이다. 25.0은 직접 만든 속성 인덱스를 지워도 된다고 안내한다 | [실습], [소스], [문서] 25.0 upgrading |
| 202 | 그룹 멤버십 재귀 조회가 느리다 | 이 테이블에는 상하 관계가 없다(그것은 `KEYCLOAK_GROUP`에 있다). 기본 키가 `(group_id, user_id)`라 그룹으로 사람을 찾는 길도 인덱스를 탄다 | [실습] |
| 77, 78 | 풀의 처음 크기와 최소 크기의 기본은 1 | 처음 크기는 정해져 있지 않고 최소는 0이다. 최대 100은 맞다 | [소스] `DatabaseOptions`, Quarkus의 기본값 |
| 205~218 | 토큰 한 번에 테이블 5~6개를 읽는다 | 사용자, 역할, 클라이언트는 캐시에서 나온다. 두 번째 로그인부터는 세션 테이블 둘만 쓴다 | [실습] 아래 표 |
| 273 | `SELECT user0_.id` 모습이다 | 지금은 `ue1_0.ID`처럼 보인다 | [실습] |
| 299 | 토큰 발급이 늘 느리면 `USER_ENTITY` 인덱스를 본다 | 이 테이블은 대개 읽지도 않는다. 비밀번호 로그인에서 시간을 쓰는 곳은 해시를 셈하는 CPU다 | [실습], [문서] concepts-memory-and-cpu-sizing |
| 231, 232 | 백만 명이 넘으면 커스텀 User Storage, 천만이면 외부 DB | 근거가 없다. 공식 시험은 사용자 3천만, 초당 로그인 1천을 한 클러스터와 DB 하나로 처리했다 | [문서] https://www.keycloak.org/high-availability/single-cluster/introduction |

인덱스(26.8.4)다. [실습]

| 테이블 | 인덱스 | 쓰임 |
|---|---|---|
| `user_entity` | 유일 제약 `(realm_id, username)`, `(realm_id, email_constraint)`, `idx_user_email (email)` | 아이디나 이메일로 찾기 |
| `user_attribute` | `idx_user_attribute (user_id)` | 한 사람의 속성 모두 읽기 |
| `user_attribute` | `idx_user_attribute_name (name, value)` | 속성 값으로 사람 찾기 |
| `user_role_mapping` | `idx_user_role_mapping (user_id)` | 사람의 역할 |
| `offline_user_session` | `idx_user_session_expiration_created`, `idx_user_session_expiration_last_refresh` | 만료 정리. 197줄의 `IDX_OFFLINE_USS_BY_LAST_SESSION_REFRESH`는 25.0에서 생겼다가 26.5에서 없어졌다([소스] 변경 이력) |
| `event_entity` | `idx_event_time (realm_id, event_time)`, `idx_event_entity_user_id_type` | 이벤트 조회 |

로그인 한 번에 나간 SQL이다. password grant, 이벤트 저장은 끔, 개발 모드(`start-dev`, H2)에서 SQL 로그를 세었다. 새 26장에 실을 만하다. [실습]

| 언제 | 문장 수 | 테이블 |
|---|---|---|
| 서버를 켠 뒤 첫 로그인 | 79 | 클라이언트, 스코프, 사용자 등 24개. 스코프 쪽이 절반을 넘는다 |
| 같은 사용자의 두 번째 로그인 | 5 | `OFFLINE_USER_SESSION`, `OFFLINE_CLIENT_SESSION`만(조회 3, 추가 2) |
| 리프레시 | 6 | 같은 둘(조회 4, 갱신 2) |

### 2. 낡은 것

- 143줄 "26에서 도입": 25에서 미리 보기로 나왔고 26.0에서 기본이 됐다.
- 큰 테이블의 인덱스: 30만 행이 넘으면 업그레이드 때 만들지 않고 넘어가는데, 26.8부터는 켜진 뒤 뒤에서 저절로 만든다(PostgreSQL 등).

### 3. 근거가 없거나 지나친 것

- 89줄의 `× 0.8`, 226~232줄의 단계별 권고.
- 103줄 "상한에 닿으면 풀을 키우거나 PgBouncer": 공식 문서는 풀을 키우면 DB가 병목이 될 수 있다며, 요청 스레드 수(`http-pool-max-threads`)를 연결 수에 맞추고 캐시가 넘쳐 같은 데이터를 거듭 읽는지부터 보라고 한다. [문서] https://www.keycloak.org/observability/metrics-for-troubleshooting-database
- 203, 303줄 "이벤트가 쌓이면 로그인이 느려진다", "파티셔닝": 이벤트는 한 줄 넣을 뿐이고 로그인할 때 읽지 않는다. 이 테이블의 구조는 Keycloak이 관리하므로 파티션으로 바꾸라는 권고는 뺀다.
- 246줄 "환경별 Realm(dev, staging, prod)이 일반적": 한 서버의 Realm으로 환경을 나누면 업그레이드를 시험할 곳이 없다. 23장은 환경마다 서버가 따로라고 전제한다.

확인 필요: 90줄 PgBouncer. 공식 문서에 언급이 없다. 준비된 문장(prepared statement)과 트랜잭션 풀링이 부딪히지 않는지 확인하기 전에는 권하지 않는다.

### 4. 처음 배우는 사람이 막힐 자리

- 테이블 이름의 함정. `OFFLINE_`이 붙은 테이블에 일반 세션이 들어 있다는 말을 먼저 해야 한다.
- 71줄 Agroal, 92줄 이후의 지표: "연결을 미리 열어 두고 돌려쓰는 곳"이라는 설명과, 대기가 0이 아니면 무엇이 멈춰 있는 것인지가 필요하다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 3절이 19장과 겹치고 답이 다르다. 20장의 풀 크기 샘플(100)이 88줄의 계산과 어긋난다. 24장 195줄의 지표 식과도 겹친다.

### 6. 빠진 것

- 무엇이 먼저 닳는가. 공식 수치: 비밀번호 로그인 초당 15번에 1 vCPU, 리프레시나 클라이언트 자격 증명은 초당 120번에 1 vCPU, DB는 로그인, 로그아웃, 리프레시 초당 100번에 쓰기 1400 IOPS.
- 풀은 처음, 최소, 최대를 같은 값으로 두라는 공식 권고. 116줄은 최대만 다르게 뒀다. [문서] https://www.keycloak.org/high-availability/single-cluster/concepts-database-connections
- 느린 쿼리 기록이 들어 있다는 것(`--db-log-slow-queries-threshold`, 기본 10초), JPQL을 주석으로 남기는 `--db-debug-jpql`.
- 캐시 크기(`--cache-embedded-users-max-count` 등)와 클라이언트가 2,500개를 넘을 때의 공식 안내, 몰릴 때 넘치는 요청을 끊는 `--http-max-queued-requests`.
- 부하를 재는 공식 도구 https://github.com/keycloak/keycloak-benchmark

### 7. 살릴 것

- 42~53줄의 테이블 표와 55~65줄의 "한 사람이 퍼져 있는 모습". `CREDENTIAL`의 해시는 `SECRET_DATA`에, 알고리즘과 반복 횟수는 `CREDENTIAL_DATA`에 있다고 더한다. 테이블 수(101개)는 "100개 가까운"과 맞다.
- 87, 88줄의 계산(대수 곱하기 풀 크기), 96~103줄의 `agroal_*` 지표 넷. [실습] 이름과 라벨이 맞다.
- 254~293줄의 PostgreSQL 진단 절차와 281줄의 로그 설정. [실습] 281줄은 그대로 동작한다.

---

## 22장 Admin REST API (새 27장의 바탕)

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 81~116 | `terraform-admin`을 만들고 역할을 주면 토큰으로 Admin API를 부를 수 있다 | 역할을 제대로 줘도 401이다. 26.8.2부터 토큰에 `kc-admin-api` 스코프와 그 `aud`가 있어야 한다. 직접 만든 클라이언트에는 이 클라이언트 스코프를 붙여야 한다(`admin-cli`에는 이미 있다) | [실습] 붙이기 전 `terraform plan`이 `/admin/serverinfo: 401`, 붙인 뒤 성공. [문서] 26.8.2 upgrading |
| 86~88 | `master`의 서비스 계정에 `acme` Realm의 `realm-management` 역할을 준다 | 줄 수 없다. 다른 Realm의 클라이언트 역할이라서다. `master`에 있는 클라이언트 `acme-realm`의 역할을 준다. 아니면 서비스 계정을 `acme` 안에 만들고 `realm-management` 역할을 준다 | [실습] 404 `Client not found` |
| 92, 99 | `realm-admin`이면 Realm 전체를 관리하기 편하다 | `realm-admin`은 Realm 안의 `realm-management`에만 있고 `master`의 `acme-realm`에는 없다. 259~272줄처럼 Realm을 새로 만들려면 `master`의 `create-realm` 역할이 필요하다 | [실습] 역할 목록 비교, 없으면 403 |
| 210~219 | 페이지를 넘기는 스크립트 | 토큰이 1분이면 만료되는데 처리하지 않는다. 401 응답은 `{"error": …}`이고 여기에 `jq length`를 하면 1이 나와 반복이 끝나지 않는다 | [실습] |
| 373~381 | `/health/ready`를 밖에서 부르고 토큰이 비었는지 본다 | 상태 주소는 관리 포트 9000에 있어 공개 주소에서는 404다. 토큰을 못 받으면 `jq -r`가 `null`을 돌려주므로 "비어 있지 않다"로 통과한다. `jq -er`을 쓴다 | [실습] |
| 402 | 401이 잦으면 역할을 다시 본다 | 역할이 모자라면 403이다. 401은 만료됐거나 `kc-admin-api`가 없는 토큰이다 | [실습] |
| 147, 200, 225 | `search`는 username 부분 일치, username과 이메일 부분 일치, username 앞부분 일치. 세 줄이 서로 다르다 | 아이디, 이메일, 이름, 성을 모두 본다. 기본은 앞부분 일치이고 `*inji*`는 가운데 일치, `"minji"`는 정확히 일치다. 반대로 `username=`은 가운데 일치가 기본이다 | [실습] `search=inji`는 0건, `username=inji`는 1건 |
| 173 | `GET /groups`는 그룹 트리 | 맨 위 그룹만 준다(`subGroups`는 비고 `subGroupCount`만 있다). 아래는 `/groups/{id}/children`으로 읽는다. `?search=`로 찾으면 그 그룹까지의 길을 채워 준다 | [실습] |
| 246 | `version = "최신 안정 버전 참조"` | `terraform init`이 실패한다. 지금 판은 5.11.0이다 | [실습] `Invalid version constraint` |
| 237 | `mrparkers/keycloak`은 2023년에 아카이브됐다 | 저장소가 Keycloak 조직으로 옮겨졌고(지금도 활발하다) 옛 이름의 마지막 판은 2024년 1월의 4.4.0이다. `keycloak/keycloak`이 공식이며 포크가 아니다 | GitHub 저장소와 Terraform Registry 확인 |
| 35 | OpenAPI 명세는 `services/src/main/java/org/keycloak/admin`에서 만든다 | 그런 폴더는 없다. 문서는 https://www.keycloak.org/docs-api/latest/rest-api/index.html, 명세는 같은 곳의 `openapi.json`이다 | [소스], 주소 확인 |
| 395 | Argo CD를 `selfHeal=false`로 두고 OutOfSync를 경고로 쓴다 | 20장과 같은 오해다. Argo CD는 Realm 안의 변경을 모른다 | 20장 |

### 2. 낡은 것

- 26.8.0: `view-clients`만으로는 시크릿이 보이지 않는다(`**********`). 읽으려면 `manage-clients`가 필요하다.
- 26.8.2: 매퍼를 만들고 고치려면 `manage-realm`이 필요하다(또는 Realm 설정에서 허용할 매퍼 종류를 정한다). Terraform 계정에 `manage-clients`만 주면 매퍼에서 막힌다.
- 26.8.3: Realm의 기본 클라이언트 스코프를 바꾸는 일도 `manage-realm`이 필요하다.
- 84줄 "Access Type: confidential": 옛 콘솔의 이름이다. 지금은 `Client authentication` 하나다. 86줄의 탭 이름은 `Service account roles`다.
- 56줄 `bearerOnly=true`: 폐기 예고.
- 클라이언트용 Admin API v2가 미리 보기로 나왔다. [문서] https://www.keycloak.org/admin-api/admin-api-v2
- 337, 338줄: `actions/checkout`은 v7, `hashicorp/setup-terraform`은 v4까지 나왔다.
- 400줄: 새 판의 Provider에는 상태 파일에 남지 않는 `client_secret_wo`가 있다. Terraform 1.11 이상이 필요하다(여기서는 스키마만 확인했다).

### 3. 근거가 없거나 지나친 것

- 224줄 "100~500이 현실적", 231줄 "초당 수백 요청이면 풀이 고갈된다", 324줄 "많은 팀이", 403줄 "작은 속성만 바꿔도 많이 재생성된다".

### 4. 처음 배우는 사람이 막힐 자리

- `realm-management`와 `acme-realm`의 관계. 이름이 다르지만 같은 권한을 안과 밖에서 가리킨다. 그림 하나가 필요하다.
- 140, 141줄: 경로의 `{id}`는 `clientId`가 아니라 내부 UUID다. 처음 쓰는 사람이 가장 먼저 막힌다. `clientId`로 찾아 `id`를 꺼내는 두 단계를 예로 보인다.
- 드리프트, 상태(state), plan이 뜻 없이 나온다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 서비스 계정 만들기는 4장(새 6장)과 겹친다. `kc-admin-api`를 어디서 처음 가르칠지 정해야 한다(아래 목차 의견).
- 309~316줄은 20장과 어긋난다(20장 5).

### 6. 빠진 것

- 사용자를 만들고 역할을 주는 처음부터 끝까지의 예. 만들면 본문 없이 201과 `Location`만 오므로 거기서 ID를 꺼낸다.
- 이미 있는 Realm을 Terraform으로 들여오는 법(`import`).
- 오류 코드 읽기: 401, 403, 404, 409.
- `logout-all`은 오프라인 세션까지 끊는다. [실습] 부른 뒤 두 종류의 세션이 모두 사라지고 오프라인 토큰도 `invalid_grant`가 됐다. 183줄에 한마디 더한다.

### 7. 살릴 것

- 126~186줄의 요청 표. 경로와 메서드는 맞다(그룹 설명만 고친다).
- 261~295줄의 HCL. [실습] 판 번호를 고치고 스코프와 `create-realm`을 주면 그대로 네 개가 만들어진다.
- 353~363줄의 plan, 리뷰, apply 흐름과 394줄의 주기적인 plan. [실습] 콘솔에서 값을 바꾼 뒤 `terraform plan -detailed-exitcode`가 2를 돌려주고 바뀐 줄을 보여 준다.
- 118줄 `master`의 토큰 수명 1분. 맞다.

---

## 23장 백업과 복구 (새 28장의 바탕)

독자가 그대로 따라 하면 데이터를 잃는 자리가 있다.

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 162~166 | `--override false`가 기본이라 있는 Realm은 건너뛴다 | 기본은 `true`다. 있는 Realm을 지우고 파일로 다시 만든다. 파일에 사용자가 없으면 사용자가 모두 사라진다 | [실습] 옵션 없이 돌리자 `already exists. Removing it before import`가 찍히고 minji, junho, sora가 사라졌다. `--override false`일 때만 건너뛴다. [문서] https://www.keycloak.org/server/importExport |
| 82~85 | `export --file … --users realm_file` | 실패한다. 파일 하나로 내보낼 때는 `--users`를 빼거나 `same_file`이어야 한다 | [실습] `Property '--users' can be used only when exporting to a directory, or value set to 'same_file'…` |
| 118 | `skip`이 기본 | `different_files`가 기본이고 파일마다 50명이다 | [실습] 명령 도움말, 옵션 없이 돌린 결과 |
| 149~153 | `start --import-realm --file …` | 뜨지 않는다. `--import-realm`은 `data/import` 폴더만 읽는다 | [실습] `Disabled option: '--file'` |
| 229, 369 | Realm JSON을 매일 내보내 Git에 커밋한다 | 이 파일에는 Realm의 서명 개인 키, 클라이언트 시크릿, 사용자 비밀번호 해시가 들어 있다. Git에 올리면 안 된다. 229줄의 "시크릿은 올리지 않는다"와도 어긋난다 | [실습] 내보낸 파일에 `rsa-generated`의 `privateKey`, `hmac`과 `aes`의 `secret`, 시크릿 원문, argon2 해시가 있었다 |
| 204~212, 393 | 옮길 때 바꿀 값의 표 | 서명 키가 빠졌다. 그대로 옮기면 개발 서버가 만든 토큰을 운영 API가 받아들인다. 217~225줄의 치환도 `rootUrl`, `baseUrl`, 로그아웃 뒤 주소(`post.logout.redirect.uris`)는 바꾸지 않는다 | [실습] |
| 58~68 | 세션(메모리)은 DB 덤프에 없다. `exportUsers=true` | 26.0부터 세션이 DB에 있으니 덤프에 들어간다. `exportUsers`라는 옵션은 없다(`--users`) | [실습] |
| 127~137 | Operator 환경에서는 partial-export로 받는다 | 시크릿이 모두 `**********`로 가려진다. 문서도 백업이나 이관에 쓰지 말라고 한다 | [실습], [문서] importExport |
| 112, 125 | 26에서는 멈추지 않고 export하고, 운영 중인 서버에 import한다 | export는 모든 노드를 멈추고 하라고 권한다(안 그러면 앞뒤가 맞는다는 보장이 없다). 덮어쓰는 import는 반드시 모든 노드를 멈춰야 한다. 캐시가 옛 값을 계속 내주기 때문이다. 떠 있는 서버의 컨테이너 안에서 돌리면 포트도 부딪힐 수 있다 | [문서] importExport |
| 308 | 설정을 망치면 최근 Realm JSON을 import한다 | Realm을 지웠다 다시 만드는 일이라 그 뒤에 가입한 사용자와 바뀐 비밀번호까지 잃는다. 클라이언트 하나를 되살리려면 Terraform이나 partial import다 | [실습] |
| 184 | `--users different_files`로 쪼갠 파일을 순서대로 import한다 | import에는 `--users`가 없다. `--dir`로 폴더를 주면 한 번에 읽는다. 순서를 맞출 필요도 없다. 대신 파일 이름(`{realm}-realm.json`, `{realm}-users-{번호}.json`)이 규칙과 다르면 읽지 않는다 | [실습] `farm-users-1.json`이 `farm-users-0.json`보다 먼저 들어갔다. [문서] importExport |
| 186 | 로그에 `User {username} imported` | 사용자마다가 아니라 파일마다 `Imported users from …-users-0.json`이 찍힌다 | [실습] |
| 185 | import하면 Infinispan 캐시가 부푼다 | import는 클러스터의 캐시에 붙지 않는다 | [문서] importExport |
| 175 | Operator CR은 자동으로 맞춘다 | 새 Realm을 한 번 만들 뿐이다 | 20장 |
| 311, 330~336 | Active/Passive, XSite로 세션이 이미 넘어가 있다 | 19장의 틀린 전제다. 세션은 동기 복제한 DB에 있다 | 19장 |

### 2. 낡은 것

- 231줄: 자리 표시자를 배포 도구로 바꾸라고 하는데, import가 `${환경변수}`를 스스로 바꿔 준다. 시작할 때 import는 전부터, `import` 명령은 26.0부터다. Operator는 `spec.placeholders`로 넣는다.

### 3. 근거가 없거나 지나친 것

- 304~312줄의 RTO, RPO 숫자, 279줄 "압도적으로 빠르다", 178줄 "Operator CR이 장기 관리에 적합하다"(20장과 어긋난다).

### 4. 처음 배우는 사람이 막힐 자리

- 16줄에서 RTO, RPO, PITR이 나오고 뜻은 281줄과 301줄에 있다.
- 논리 백업과 물리 백업(254, 255줄), WAL(283줄)은 이름만 나온다. "내용을 SQL로 적어 두기"와 "파일을 통째로 베끼기"로 풀 자리다.
- 무엇을 잃으면 곤란한지가 없다. 표가 DB와 JSON의 비교로 바로 들어간다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 170줄(RealmImport는 import를 감싼 것)이 20장 226줄과 어긋난다. 이 장이 맞다.
- 189~244줄 환경 옮기기는 22장의 Terraform과 목적이 겹친다. 어느 쪽을 권하는지 한 군데서 정해야 한다.

### 6. 빠진 것

- DB 말고 지켜야 할 것: `providers/`의 확장, 테마, 서버 설정과 환경 변수, TLS 인증서.
- export에 담기지 않는 것: 이벤트, 세션, 워크플로 상태, 취소된 토큰. [문서] importExport
- 되살린 뒤 확인할 것. 같은 판의 서버로 띄우기, 운영 DB를 시험 서버에 되살리면 메일 서버와 바깥 IdP 설정도 그대로 따라온다는 것(추론: 시험하다 진짜 사용자에게 메일이 갈 수 있다).
- 덤프 파일 자체를 암호화하고 볼 사람을 정하기. 안에 해시와 개인 키가 있다.

### 7. 살릴 것

- 21~28줄 "무엇을 백업하려는가"로 두 갈래를 나누는 시작, 104~110줄의 파일 이름([실습] 맞다), 216~225줄의 `jq` 치환([실습] redirect URI에는 그대로 동작한다).
- 236~244줄의 점검표에 서명 키를 더해 쓴다.
- 258~287줄의 `pg_dump`, `pg_basebackup`, PITR 비교와 291, 386줄 "되살려 보지 않은 백업은 백업이 아니다".

---

## 24장 모니터링과 업그레이드 (새 19, 29, 30장의 바탕)

98~125줄의 리스너 코드는 26.8.4에서 컴파일된다(Kafka 클래스는 빈 껍데기로 대신했다).

### 1. 틀린 것

| 줄 | 글 | 맞는 내용 | 근거 |
|---|---|---|---|
| 180~192 | 26의 지표 이름이라며 `keycloak_logins_total`, `keycloak_login_attempts_total`, `keycloak_failed_login_attempts_total` | Keycloak에 없다. 남이 만든 확장(aerogear의 keycloak-metrics-spi)의 이름이다. 실제는 `keycloak_user_events_total{realm, event, error, …}` 하나이고, 빌드 옵션 `--event-metrics-user-enabled=true`를 켜야 나온다. 실패는 `event="login"`에 `error`가 비어 있지 않은 것이다 | [실습] 켜기 전에는 0줄, 켠 뒤 `…{error="invalid_user_credentials",event="login",realm="farm"} 1.0`. [문서] https://www.keycloak.org/observability/event-metrics |
| 187~189 | `http_server_requests_seconds_bucket`으로 p95 | 기본으로는 합과 개수만 나온다. `--http-metrics-histograms-enabled=true`나 `--http-metrics-slos`가 있어야 구간이 생긴다 | [실습] |
| 173, 197~199 | `vendor_jgrp_*`, `cache_hits_total` | `vendor_jgroups_*`(운영 모드에서만 나온다), `vendor_statistics_hits`와 `vendor_statistics_misses`(적중률은 `vendor_statistics_hit_ratio`). 라벨 `cache`로 캐시를 고른다. 이름이 비슷한 `cache_gets_total{result="hit"}`도 있지만 Infinispan 캐시가 아니라 `userAgent` 같은 작은 내부 캐시의 것이다 | [실습] |
| 195 | `agroal_active_count / agroal_max_used_count`가 포화도 | 분모는 지금까지 동시에 쓴 최댓값이다. 풀의 상한은 지표에 없으니 설정값으로 나눈다 | [실습], 21장 100줄 |
| 210 | 사용자 단위 실패율로 무차별 대입을 잡는다 | 지표에 사용자 라벨이 없다. 잠금 이벤트(`USER_DISABLED_BY_TEMPORARY_LOCKOUT` 등)를 본다 | [실습], [소스] |
| 64, 223, 423 | `adminEventsDetailsEnabled`는 바꾸기 전과 뒤를 남긴다 | 관리자가 보낸 JSON, 곧 바꾼 뒤의 값만 남는다. 바꾸기 전은 앞선 기록과 견줘야 안다 | [실습] 이름을 바꾼 기록에 새 값만 있다. [문서] server_admin |
| 63 | `eventsExpiration` 뒤에 이벤트가 지워진다 | 사용자 이벤트만이다. 관리 이벤트는 Realm 속성 `adminEventsExpiration`을 따로 정하지 않으면 계속 쌓인다 | [소스] `JpaEventStoreProvider`, 콘솔 코드 |
| 31, 89, 138 | 기본은 꺼짐. `jboss-logging`을 켜면 이벤트가 로그 파일에 남는다 | 꺼져 있는 것은 DB 저장이다. `jboss-logging`은 처음부터 켜져 있고 실패만 WARN으로 찍는다. 성공은 DEBUG라 보이지 않는다. 감사 기록으로 쓰려면 `--spi-events-listener--jboss-logging--success-level=info`가 필요하다 | [실습] 아무것도 켜지 않은 Realm의 로그에 LOGIN_ERROR만 있다. [소스] |
| 92 | `Realm Settings`의 `Events`에 Email 탭이 있다 | 없다. 보낼 이벤트는 서버 옵션(`--spi-events-listener--email--include-events` 등)으로 정한다. 이메일이 확인된 사용자에게만 간다. 아무것도 정하지 않으면 로그인 실패(`LOGIN_ERROR`)도 보낼 이벤트에 들어 있어, 켜기만 하면 비밀번호를 틀릴 때마다 메일이 간다 | [소스] `EmailEventListenerProviderFactory`, [문서] server_admin |
| 74 그림 | 이메일 리스너는 관리자 알림 | 그 일을 겪은 사용자 본인에게 간다. 90줄이 맞다 | [소스] `EmailEventListenerProvider` |
| 231 | 이벤트의 `details`에 IP와 User-Agent가 있다 | IP는 `ipAddress`라는 따로 있는 칸이고 User-Agent는 기록하지 않는다. 필요하면 접근 로그를 켠다 | [실습] |
| 108, 148 | `acks=all`이나 `linger.ms`면 `send()`가 멈춘다 | `send()`는 버퍼에 넣고 바로 돌아온다. 버퍼가 차거나 서버 정보를 아직 못 받았을 때 `max.block.ms`까지 기다린다. 카프카가 죽으면 로그인이 멈추는 까닭이 이것이다 | Kafka 소스 `ProducerConfig`의 `max.block.ms` 설명 |
| 270 | 메이저는 해마다 한두 번 | 마이너가 해마다 네 번쯤, 메이저는 2~3년에 한 번이다. 26.0이 2024년 10월, 26.8이 2026년 10월이다. 고쳐 주는 판은 가장 새 마이너뿐이다(새 메이저가 나오면 앞 메이저의 마지막 마이너를 여섯 달 더 고친다) | [문서] 저장소의 `RELEASES.md`, GitHub 릴리스 날짜 |
| 286, 303, 307 | 롤링으로 올린다. 22 이후 마이너는 대부분 안정적이다 | 롤링이 되는 것은 같은 마이너 안의 패치뿐이다(26.6부터 기본). 마이너와 메이저는 모두 내리고 올린다 | [실습] `kc.sh update-compatibility check`가 26.8.1에서 26.8.4는 가능, 26.7.5와 25.0.6에서는 `Rolling Update is not available`(종료 코드 3). [문서] https://www.keycloak.org/server/update-compatibility |
| 304 | 블루/그린은 즉시 되돌릴 수 있다 | 새 판이 DB를 바꾸면 옛 판은 그 DB를 쓰지 못한다. DB까지 복제해 두고 그 사이의 쓰기를 막은 경우에만 맞는 말이다. 공식 답은 백업에서 되살리기다(323줄이 맞다) | [문서] upgrading의 Preparing for an upgrade |
| 315~319 | Liquibase 로그 예시 | 지어낸 것이다. 실제 줄은 `Initializing database schema. Using changelog META-INF/jpa-changelog-master.xml`이다 | [실습] |
| 342, 390~398, 406 | 확장은 의존성을 맞춰 다시 빌드하는 정도다 | 22에서 `javax.*`가 `jakarta.*`로 바뀌었다. REST나 JPA를 쓰는 확장은 코드를 고쳐야 한다 | [문서] 22.0 upgrading |
| 404 | `meta-inf/keycloak-themes.json` | `META-INF/keycloak-themes.json`이다. 대소문자를 가리는 시스템에서 찾지 못한다 | [소스] |
| 34 | `Events`의 Login Events | 지금 이름은 `User events`와 `Admin events`다 | [소스] 콘솔 코드 |

### 2. 낡은 것

- 55줄 `UPDATE_PASSWORD`: 26.0부터 폐기 예고. `UPDATE_CREDENTIAL`로 모았다.
- 83줄 "기본 제공 Listener는 두 개": 26.8의 서버 정보에는 Workflows가 쓰는 `workflow-event-listener`까지 셋이 나온다. [실습]
- 312줄: 큰 테이블의 인덱스는 넘어갔다가 뒤에서 만든다(21장 2).
- 405줄: 템플릿이 그대로 동작한다는 말은 맞지 않는다(18장 2).
- 163줄: 관리 포트의 분리는 25부터라 맞다. 켜지는 동안에도 포트가 열린다는 것(26.6)을 더한다. 로드밸런서는 `/health/ready`를 봐야 한다.

### 3. 근거가 없거나 지나친 것

- 204~210줄의 기준값. 공식 예시는 "인증 요청의 95%가 250ms 안", "서버 오류 0.1% 미만"이다. [문서] https://www.keycloak.org/observability/keycloak-service-level-indicators
- 348~355, 412줄 "중간 판을 거친다": 옮기는 코드가 1.2.0부터 26.8.3까지 모두 들어 있어([소스] `DefaultMigrationManager`) 곧장 올릴 수 있다. 문서가 중간 판을 권한 경우는 하나다. 26.0으로 가면서 로그인을 유지하고 싶으면 25를 먼저 거치라고 했다.
- 258줄 "7년", 339줄 시작 시간. 최적화한 26.8.4를 운영 모드로 띄워 보니 `started in`까지 2.4초에서 11.9초로 그때그때 달랐고, 그 뒤에도 준비가 덜 끝나 503이 나오는 때가 있었다. 시작 시간은 로그의 `started in`이 아니라 `/health/ready`로 잰다. [실습]

### 4. 처음 배우는 사람이 막힐 자리

- SIEM(75줄), PromQL(182줄), `histogram_quantile`, WORM(265줄)이 뜻 없이 나온다. PromQL은 "1분 동안 늘어난 수"처럼 말로 먼저 읽어 준다.
- 142~148줄: 리스너가 느리면 로그인이 느려진다는 결론만 있다. 같은 요청 안에서 차례로 불린다는 그림이 필요하다.
- 417줄 "동시 가동 불가, 블루/그린 설계"는 서로 반대되는 말이다.

### 5. 다른 장과 겹치거나 어긋나는 것

- 20장 6절과 업그레이드 설명이 겹치고 둘 다 틀렸다. 새 글에서는 30장이 규칙을 정하고 25장은 그 규칙을 Operator에서 켜는 법만 쓴다.
- 19, 212줄이 가리키는 OAuth 스터디 19장은 새 OAuth 스터디의 번호로 바꿔야 한다.

### 6. 빠진 것

- 리스너는 트랜잭션이 끝난 뒤에 보내야 한다는 것. 예제는 `onEvent`에서 바로 보내므로 나중에 취소된 일까지 나간다. 기본 리스너들(`jboss-logging`, `email`)은 `EventListenerTransaction`을 `enlistAfterCompletion`으로 등록한다. [소스]
- 공식 Grafana 대시보드. https://github.com/keycloak/keycloak-grafana-dashboard
- 추적(OpenTelemetry), JSON 로그, 접근 로그. 436줄은 관찰의 네 기둥에 Traces를 넣지만 본문에는 없다.
- 업그레이드 안내를 읽는 법. 패치 판에도 깨지는 변경이 있다. 26.8.2의 Admin API 401이 좋은 예다.
- WildFly에서 올 때 가장 크게 걸리는 것. 주소에서 `/auth`가 빠져 `iss`와 모든 앱의 설정이 바뀐다(`--http-relative-path=/auth`로 남길 수 있다). 옛 어댑터도 없어졌다. [문서] https://www.keycloak.org/migration/migrating-to-quarkus

### 7. 살릴 것

- 27~34줄의 두 이벤트 비교, 42~61줄의 요청([실습] 그대로 204), 98~125줄의 리스너 뼈대(6의 첫 항목을 고쳐서), 144~146줄의 원칙(기다리지 않기, 넘치면 버리기).
- 222~227줄의 누가, 무엇을, 언제, 어디서, 결과. 252~256줄의 보존 단계 표.
- 152줄 관리 포트 9000을 밖에 열지 않는다. 맞다.
- 293~297줄의 순서와 올린 뒤 확인할 것(로그인, 리프레시, 서비스 계정, Admin API).
- 360~386줄 XML과 `keycloak.conf`의 대조.

---

## 새 목차에 대한 의견

`toc.md`의 19~31장과 그때의 `guide.md`를 보고 적었다. 배우는 데 차이가 나는 것만 골랐고, 1~8번은 지금의 `guide.md`(10:11)에 모두 반영돼 있다. 까닭을 남기려고 그대로 둔다. 번호는 `toc.md` 초안의 것이다. 9번과 10번은 고친 뒤의 `guide.md`를 보고 더한 것이다.

1. 21장의 고르기를 1절에서 끝낸다. 지금은 2절에서 붙이는 코드를 만들고 5절에서 "조금씩 옮겨 오기"를 한다. 그러면 5절에서 사용자 ID가 바뀌어 `sub`로 묶어 둔 앱 데이터가 끊긴다. 1절에서 "붙이기, 하나씩 옮기기, 한 번에 옮기기"를 고르게 하고, 코드는 하나씩 옮기기(처음부터 로컬에 가져오기)로 쓰는 편이 낫다. 한 번에 옮기기는 7장 3절의 해시 이야기로 보낸다.
2. 지표를 켜는 일은 23장으로 당긴다. 24장(클러스터가 묶였나), 25장(탐침), 26장(연결 대기)이 모두 지표와 상태 주소를 쓰는데 켜는 법은 29장에 있다. `--health-enabled`, `--metrics-enabled`, `--event-metrics-user-enabled`는 빌드할 때 정하는 옵션이라 23장 5절 이미지 만들기와도 맞는다. 29장은 읽는 법을 맡는다.
3. `kc-admin-api` 스코프는 6장 3절에서 처음 가르치고 27장 2절에서 다시 쓴다. 빠지면 6장의 실습부터 401이 난다. `realm-management`와 `{realm}-realm`의 구분도 같은 자리에 둔다.
4. 25장 6절(저장소로 관리하기)의 범위를 쿠버네티스 리소스로 못박는다. Realm 안의 설정은 27장의 Terraform이 맡고, 콘솔에서 바꾼 것은 Argo CD가 모른다고 써야 한다. 옛 글이 가장 크게 오해한 자리라 다시 틀리기 쉽다.
5. 환경 옮기기의 답을 하나로 한다. 공유 결정 11(설정은 코드로)과 12(export는 설정을 옮기는 용도)가 28장 4절에서 부딪힌다. "되풀이해서 옮길 때는 Terraform, 새 환경을 처음 만들 때만 export"로 정하면 27장과 28장이 맞물린다.
6. 업그레이드 규칙은 30장이 정한다. 25장 7절이 먼저 나오므로 거기서는 "패치만 멈추지 않고 올릴 수 있다"는 한 문장과 `update.strategy`만 쓰고 까닭은 30장으로 보낸다.
7. 24장 4절과 26장 3절의 경계. 24장은 "한 대가 죽어도 로그인이 풀리지 않는 까닭", 26장은 "그 대신 DB에 쓰는 양"으로 나눈다.
8. 빠진 주제 하나: 사용자의 생애 주기를 저절로 처리하는 Workflows(초대 메일, 오래 안 쓴 계정 정리). 26.8에서 기본으로 켜져 있다([소스] `Profile`). 27장에서 짧게라도 다루면 독자가 배치와 Admin API로 직접 만드는 일을 줄인다.
9. 확정 22장의 3절과 5절에 함정 둘을 넣는다. 연결이 남아 있는 동안은 회원 DB의 옛 비밀번호가 계속 통하고, 연결을 지우면 가져온 사용자까지 지워진다(17장 6). 3절은 "맞으면 Keycloak의 해시로 바꿔 저장하고, 그 자리에서 그 사용자의 연결을 끊는다"까지, 5절은 "남은 사용자를 끊고(`unlink-users`) 나서 저장소를 지운다"까지 써야 안전하다.
10. 확정 23장 5절과 24장 6절에서 로드밸런서가 볼 주소를 못박는다. `/health/ready`는 관리 포트에 있고 `/lb-check`는 기본 설정에서 404다(19장 6). 둘을 섞어 쓰면 독자가 켜지는 중인 서버로 요청을 보낸다.

부록의 오류 모음에 넣을 실제 문구다. 모두 [실습]에서 나왔다.

- `cache-remote-host available only when feature 'multi-site' or 'clusterless' is set`
- `Property '--users' can be used only when exporting to a directory, or value set to 'same_file' when exporting to a file.`
- `Disabled option: '--file'`
- `Account is not fully set up`
- `Bootstrap in progress. Retry in 12 seconds.`(503)
- Admin API의 `HTTP 401 Unauthorized`(역할은 있는데 `kc-admin-api`가 없을 때)
- `The following build time options have values that differ from what is persisted …`(빌드 옵션을 `start --optimized`에 줬을 때)

## 확인하지 못한 것

- 갈라진 클러스터에서 작은 쪽이 DOWN이 되는 모습, DB가 멈췄을 때의 동작(19장).
- Operator를 실제 쿠버네티스에 올린 결과(20장). CRD와 소스로만 봤다.
- PgBouncer와 함께 쓰기(21장).
- 고치지 않은 17장 어댑터의 브라우저 로그인 화면.

## 실험 뒷정리

실험하려고 띄운 `study-rv5-db`와 맥의 Keycloak은 모두 멈추고 지웠고, Realm `saessak-rv5`도 지웠다. `study-rv5-db`는 09:37부터 09:53까지 메모리 50MB 남짓을 썼다. 임시 폴더 `{임시 폴더}/kc/rv5`(1GB)는 삭제 명령이 훅에 막혀 남아 있다. 소스와 문서 원본이 필요 없으면 지워도 된다.

---

## 가장 심각한 오류 10개

1. 23장 162~166줄: `kc.sh import`가 있는 Realm을 건너뛰는 것이 기본이라고 적었다. 실제 기본은 지우고 다시 만들기라, 따라 하면 사용자가 모두 사라진다.
2. 21장 175~181줄: 만료 세션을 고르는 SQL이 초와 밀리초를 섞어 모든 세션을 만료로 본다. 일반 세션도 같은 테이블에 있어 그 결과로 지우면 전원이 로그아웃된다.
3. 23장 369줄: Realm JSON을 매일 Git에 커밋하라고 한다. 그 파일에는 토큰 서명 개인 키, 클라이언트 시크릿, 비밀번호 해시가 들어 있다.
4. 22장 81~116줄: 자동화 계정을 만드는 절차가 통하지 않는다. 역할은 404로 줄 수 없고, 바르게 줘도 26.8.2부터는 `kc-admin-api` 스코프가 없어 401이다.
5. 20장 230, 325, 371줄: KeycloakRealmImport가 덮어쓰고 Argo CD가 콘솔의 변경을 되돌린다고 한다. 둘 다 하지 않는다.
6. 19장 78줄과 21장 160줄: 세션이 메모리에만 있어 모두 재시작하면 전원 로그아웃된다고 한다. 26.0부터 DB 저장이 기본이고 실제로 로그인이 유지된다.
7. 20장 379~383줄과 24장 286~307줄: 이미지만 바꾸면 롤링되고 마이너도 안전하며 블루/그린은 바로 되돌릴 수 있다고 한다. 패치만 되고, 기본 전략은 멈추며, DB는 되돌아가지 않는다.
8. 19장 182~323줄: 외부 Infinispan과 Active/Passive 비동기 복제를 권한다. 적힌 설정으로는 서버가 뜨지 않고, 공식 구성은 동기 복제에 두 곳이 함께 요청을 받는다.
9. 17장 133~254줄: 예제 코드가 컴파일은 되지만 로그인이 `Account is not fully set up`으로 막히고, 캐시가 비면 세션이 끊긴다.
10. 24장 180~200줄: 로그인 성공률과 실패 급증의 PromQL이 Keycloak에 없는 지표를 쓴다. 알림을 걸어도 영영 울리지 않는다.
