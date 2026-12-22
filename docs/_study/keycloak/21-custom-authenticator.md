---
title: "커스텀 Authenticator 만들기"
description: "함께 쓰는 태블릿에서 남의 계정으로 들어가는 실수를 잡으려고, 로그인한 계정의 사번을 묻는 단계를 만들어 인증 흐름에 끼운다. 막혀야 할 사람이 정말 막히는지까지 시험한다."
date: 2026-12-22
tags: [Keycloak, Authenticator, 인증 흐름, 확장]
prev: /study/keycloak/20-spi
next: /study/keycloak/22-custom-user-storage
---

# 커스텀 Authenticator 만들기

::: info 학습 목표
- 로그인 단계를 직접 만들지, 있는 기능으로 풀지 고를 수 있다.
- 물음과 답이 서로 다른 요청에서 처리된다는 것을 알고, 입력을 지금 로그인하는 사람의 것과 견주는 단계를 만들 수 있다.
- 테마를 고치지 않고 확장 안에 화면과 문구를 담을 수 있다.
- 실행 조건, 빈 설정, 준비되지 않은 사용자에 따라 단계가 어떻게 끝날지 예측할 수 있다.
- 통과할 사람뿐 아니라 막혀야 할 사람까지 시험할 수 있다.
:::

::: tip 시작하기 전에
인증 흐름의 층과 실행 조건을 다룬 [14장](/study/keycloak/14-auth-flow), 확장을 만들어 올리는 법을 다룬 [20장](/study/keycloak/20-spi)을 먼저 읽는다. 5절에서는 [16장](/study/keycloak/16-mfa-passkey) 6절에서 만든 `farm-stepup` 흐름에 단계를 더한다. 그 뒤로 Realm을 다시 만들었으니 16장의 `farm_stepup.py`를 먼저 한 번 돌린다.
:::

민지네 농장의 창고에는 작업자들이 함께 쓰는 태블릿이 한 대 있다. 어느 날 준호가 비료를 준 기록이 앞사람의 이름으로 남았다. 브라우저가 앞사람의 아이디와 비밀번호를 기억했다가 로그인 화면에 채워 두었고, 준호는 보지 않고 단추를 눌렀다. 아이디도 비밀번호도 맞았으니 Keycloak은 할 일을 했다. 계정을 잘못 고른 것은 사람이다.

## 1. 무엇을 만들까

비밀번호 다음에 한 가지를 더 묻기로 했다. 명찰에 적힌 네 자리 사번이다. 앞사람의 계정은 `worker02`이고 사번은 2043, 준호의 사번은 2042다. 준호가 `worker02`의 계정으로 들어와 자기 사번을 넣으면, 계정과 번호가 어긋나서 걸린다.

### 사번은 비밀이 아니다

만들기 전에 이 단계가 무엇을 막지 못하는지부터 분명히 해 둔다. 사번은 명찰에 적혀 있어서 함께 일하는 사람이면 누구나 본다. `worker02`의 비밀번호를 훔친 사람에게 사번은 아무 걸림돌도 되지 않는다. 그러니 이것은 16장의 OTP나 Passkey를 대신하지 못한다. 잡아 주는 것은 계정을 잘못 고른 실수뿐이다.

실수를 줄이는 더 쉬운 방법도 있다. 태블릿의 브라우저가 비밀번호를 기억하지 않게 하고, 앱의 첫 화면에 들어온 사람의 이름을 크게 띄우고, 다 쓰면 로그아웃하게 한다. 대개는 여기서 멈춰도 된다. 새싹농장도 이것부터 했는데, 바쁜 철이 되자 남의 이름으로 남는 기록이 다시 생겼다. 그래서 로그인하는 길에 확인을 하나 넣기로 했다.

다른 요구였다면 여기서 한 번 더 멈췄을 것이다. 로그인에 무언가를 더하고 싶다는 요구는 대개 이미 있는 기능으로 풀린다.

| 하려는 일 | 먼저 볼 것 |
|---|---|
| 본인인지 더 확실하게 확인한다 | OTP, Passkey(16장) |
| 조건에 맞지 않는 사람을 막는다 | 조건과 `Deny access`(14장 5절) |
| 로그인할 때 한 번만 시킨다 | 필수 작업([7장](/study/keycloak/07-users-credentials) 5절) |
| 로그인했다고 다른 곳에 알린다 | 이벤트 리스너(20장) |

로그인할 때마다 그 사람에게만 맞는 답을 묻는 일은 이 표에 없다. 이럴 때 단계를 직접 만든다.

### 무엇과 견줄까

"맞는 사번이면 통과시킨다"고 적으면 다 된 것 같지만, 무엇에 맞아야 하는지가 빠져 있다. 처음에는 사번 목록에 있는 번호인지 찾아보는 코드를 짰다. 없는 번호인 9999는 막혔다. 그런데 `worker02`의 계정에서 준호의 2042를 넣자 그대로 앱에 들어갔다.

![2042를 사번 목록에서 찾으면 있는 번호라 들여보내고, worker02의 사번과 견주면 달라서 다시 묻는 모습](/images/study-keycloak/21-whose-number-light.png)
![2042를 사번 목록에서 찾으면 있는 번호라 들여보내고, worker02의 사번과 견주면 달라서 다시 묻는 모습](/images/study-keycloak/21-whose-number-dark.png)

실수한 준호가 넣는 번호는 지어낸 것이 아니라 자기 사번이다. 목록에는 반드시 있다. 잡으려던 바로 그 경우를 통과시키는 확인이었던 셈이다. 견줄 것은 목록이 아니라 지금 로그인하는 계정에 적힌 사번이다.

그 사번은 사용자 속성 `employeeNumber`에 적어 둔다. 7장 1절에서 한 것처럼 `Realm settings`의 `User profile` 탭에서 선언하되, `Who can edit?`와 `Who can view?`에는 `Admin`만 체크한다. 본인이 고칠 수 있는 값으로는 본인을 확인할 수 없기 때문이다.

::: details 실습 준비: 사번 속성과 작업자 두 명
이 장의 코드는 한 묶음으로 받을 수 있다. 2장에서 만든 `auth-lab` 폴더에서 푼다. 확장의 소스는 `employee-number` 폴더에, 스크립트 둘은 `realm.py` 옆에 놓인다.

```bash
curl -O https://hobeen-kim.github.io/files/keycloak-ext/employee-number.zip
unzip employee-number.zip
python3 farm_workers.py
```

`farm_workers.py`는 사번 속성을 선언하고, 준호에게 2042를, 새로 만드는 `worker02`에게 2043을 준다. `worker03`에게는 일부러 사번을 주지 않는다. 두 사람의 비밀번호도 `1234`다. 15장에서 정한 `Minimum length`가 남아 있으면 이 비밀번호를 받아 주지 않아 400이 나온다. 그때는 정책을 잠시 지우고 다시 돌린다.

```python
from realm import admin_token, call

TOKEN, USERS = admin_token(), "/admin/realms/saessak/users"

# 사번 속성을 선언한다. 보는 것도 고치는 것도 관리자만 한다
profile = call("GET", f"{USERS}/profile", token=TOKEN)
if not any(a["name"] == "employeeNumber" for a in profile["attributes"]):
    profile["attributes"].append({
        "name": "employeeNumber",
        "displayName": "사번",
        "permissions": {"view": ["admin"], "edit": ["admin"]},
        "validations": {"pattern": {"pattern": "^[0-9]{4}$", "error-message": "네 자리 숫자로 적는다"}},
    })
    call("PUT", f"{USERS}/profile", profile, TOKEN)

# 준호에게 2042를 준다. 읽은 것을 통째로 돌려보내야 이메일과 이름이 남는다
junho = call("GET", f"{USERS}?username=junho&exact=true", token=TOKEN)[0]
junho.setdefault("attributes", {})["employeeNumber"] = ["2042"]
call("PUT", f"{USERS}/{junho['id']}", junho, TOKEN)

# 작업자를 둘 더 만든다. worker03에게는 사번을 주지 않는다
worker = call("GET", "/admin/realms/saessak/roles/worker", token=TOKEN)
for name, attributes in (("worker02", {"employeeNumber": ["2043"]}), ("worker03", {})):
    call("POST", USERS, {"username": name, "enabled": True, "email": f"{name}@saessak.example",
                         "firstName": name[-2:], "lastName": "작업자", "attributes": attributes,
                         "credentials": [{"type": "password", "value": "1234"}]}, TOKEN)
    user = call("GET", f"{USERS}?username={name}&exact=true", token=TOKEN)[0]
    call("POST", f"{USERS}/{user['id']}/role-mappings/realm", [worker], TOKEN)
```
:::

## 2. 물음과 답

사번을 묻고 답을 받는 일은 한 번에 끝나지 않는다. 화면을 내보내는 요청이 하나, 준호가 적은 번호가 돌아오는 요청이 하나다. 그래서 14장에서 본 Authenticator에도 메서드가 둘 있다.

![첫 요청에서 authenticate가 화면을 내주고, 답이 돌아온 다음 요청에서 action이 사번을 견주는 순서](/images/study-keycloak/21-question-answer-light.png)
![첫 요청에서 authenticate가 화면을 내주고, 답이 돌아온 다음 요청에서 action이 사번을 견주는 순서](/images/study-keycloak/21-question-answer-dark.png)

앞 단계가 끝나 차례가 오면 Keycloak은 `authenticate`를 부른다. 여기서는 화면만 내준다. 준호가 답을 보내오면 이번에는 `action`을 부른다. 번호를 견주는 일은 여기서 한다.

```java
@Override
public void authenticate(AuthenticationFlowContext context) {
    context.challenge(context.form().createForm("employee-number.ftl"));
}

@Override
public void action(AuthenticationFlowContext context) {
    String own = context.getUser().getFirstAttribute(NUMBER);
    String typed = context.getHttpRequest().getDecodedFormParameters().getFirst(NUMBER);

    if (typed != null && typed.strip().equals(own)) {
        context.success();
    } else {
        wrong(context);
    }
}
```

`context`는 지금 진행 중인 로그인 하나를 가리킨다. 누가 로그인하는지 물어볼 수도 있고, 이 단계가 어떻게 됐는지 알릴 수도 있다. `challenge`는 이 화면을 보이고 답을 기다리라는 뜻이고, `success`는 통과했으니 다음 단계로 가라는 뜻이다.

1절의 결론은 `context.getUser()`에 들어 있다. 비밀번호 단계가 이미 정해 놓은 사람을 꺼내고, 그 사람에게 적힌 사번과만 견준다. 입력받은 번호로 누군가를 찾는 코드는 어디에도 없다.

### 틀렸을 때

틀린 번호가 오면 세 가지를 한다. 기록을 남기고, 다시 묻고, 여러 번 틀리면 처음으로 돌려보낸다.

```java
private void wrong(AuthenticationFlowContext context) {
    context.getEvent().user(context.getUser()).error("invalid_employee_number");

    AuthenticationSessionModel login = context.getAuthenticationSession();
    int tries = 1 + Integer.parseInt(Objects.requireNonNullElse(login.getAuthNote(TRIES), "0"));
    login.setAuthNote(TRIES, String.valueOf(tries));

    if (tries >= maxTries(context.getAuthenticatorConfig())) {
        context.resetFlow(() -> context.setForwardedInfoMessage("employeeNumberStartOver"));
        return;
    }
    Response again = context.form()
            .addError(new FormMessage(NUMBER, "employeeNumberWrong"))
            .createForm("employee-number.ftl");
    context.failureChallenge(AuthenticationFlowError.INVALID_CREDENTIALS, again);
}
```

첫 줄은 20장에서 본 이벤트를 만든다. `LOGIN_ERROR`에 `invalid_employee_number`라는 까닭이 붙어 남는다. 보안 시스템으로 보내는 리스너를 켜 두었다면 거기에도 간다.

다시 묻는 것은 맨 아래의 `failureChallenge`다. `challenge`처럼 화면을 내보내면서, 이 단계가 한 번 실패했다는 것까지 알린다.

가운데는 정해 둔 횟수만큼 틀렸을 때다. 몇 번까지 봐줄지는 `maxTries`가 돌려주는데, 지금은 3이라고 보고 읽는다. 콘솔에서 이 수를 바꿀 수 있게 하는 일은 4절에서 한다. 남의 계정에 들어온 사람은 자기 사번을 몇 번 넣어도 맞을 수가 없으니, 이 화면에 붙잡아 두지 않는다. `resetFlow`로 로그인을 처음부터 다시 시작하게 하고, 돌아간 화면에 안내를 띄운다.

### 몇 번 틀렸는지 적어 두는 곳

횟수를 세려면 요청이 끝나도 남는 자리가 필요하다. 클래스의 필드에는 적을 수 없다. 20장 5절에서 본 대로 Provider는 요청마다 새로 생기므로, 그림의 3번에 불린 것과 7번에 불린 것은 서로 다른 객체다. Factory에 적으면 남기는 하지만, 같은 때에 로그인하는 모든 사람의 횟수가 섞인다.

Keycloak은 로그인 하나가 끝날 때까지 그 브라우저의 진행 상황을 따로 적어 둔다. 이 기록을 **인증 세션**(authentication session)이라고 한다. 흐름의 어디까지 왔는지, 누구로 밝혀졌는지가 여기에 있다. 로그인을 마친 뒤에 생기는 [10장](/study/keycloak/10-sessions-tokens)의 사용자 세션과는 다른 것이고, 로그인이 끝나면 버려진다. `setAuthNote`는 여기에 쪽지를 붙이는 메서드다. 쪽지에는 글만 적을 수 있어서 횟수를 꺼낼 때 숫자로 바꿔 읽는다.

## 3. 화면 그리기

코드가 부르는 `employee-number.ftl`은 [19장](/study/keycloak/19-theme) 5절에서 본 템플릿이다. 이번에는 테마 폴더에 넣지 않는다. 테마에 넣으면 확장과 테마를 언제나 짝지어 올려야 하고, 다른 테마를 쓰는 Realm에는 이 화면이 없다. 확장의 JAR 안에 `theme-resources`라는 폴더를 두면 어느 테마를 쓰든 Keycloak이 거기서도 [찾아 준다](https://www.keycloak.org/ui-customization/themes).

```html
<#import "template.ftl" as layout>
<#import "field.ftl" as field>
<#import "buttons.ftl" as buttons>
<@layout.registrationLayout displayMessage=!messagesPerField.existsError("employeeNumber"); section>
    <#if section = "header">
        ${msg("employeeNumberTitle")}
    <#elseif section = "form">
        <form action="${url.loginAction}" method="post">
            <@field.input name="employeeNumber" label=msg("employeeNumberLabel") autofocus=true />
            <@buttons.loginButton />
        </form>
    </#if>
</@layout.registrationLayout>
```

뼈대는 19장의 `login.ftl`과 같다. 바깥 틀은 `template.ftl`이 그리고, 우리는 제목 자리와 입력란 자리만 채운다. 답을 보낼 주소는 `url.loginAction`에 들어 있다. 입력란과 단추는 Keycloak의 로그인 화면이 쓰는 조각인 `field.ftl`과 `buttons.ftl`을 빌렸다. 틀린 칸을 빨갛게 표시하는 일과 19장에서 정한 색이 그 조각을 따라 저절로 들어온다.

화면에 나올 글은 `messages_ko.properties`에 적는다.

```properties
employeeNumberTitle=사번 확인
employeeNumberLabel=내 사번
employeeNumberWrong=위에 적힌 계정의 사번이 아닙니다. 내 계정이 맞는지 확인해 주세요.
employeeNumberStartOver=사번이 맞지 않아 처음으로 돌아왔습니다. 내 아이디로 로그인해 주세요.
```

`worker02`로 로그인한 자리에 준호의 2042를 넣으면 이렇게 나온다.

![worker02로 로그인한 자리에 2042를 넣어, 위에 적힌 계정의 사번이 아니라는 안내가 나온 사번 확인 화면](/images/study-keycloak/21-number-form-light.png)
![worker02로 로그인한 자리에 2042를 넣어, 위에 적힌 계정의 사번이 아니라는 안내가 나온 사번 확인 화면](/images/study-keycloak/21-number-form-dark.png)

위쪽에 지금 들어가려는 계정이 적혀 있다. 우리가 넣은 것이 아니라 바깥 틀이 그려 준 것인데, 이 화면에서 가장 쓸모 있는 한 줄이다. 준호는 여기서 자기 아이디가 아닌 것을 알아챈다. 오류 문구를 틀렸다는 말로 끝내지 않고 위의 계정을 보라고 적은 것도 이 때문이다. 옆의 둥근 화살표를 누르면 로그인 화면으로 돌아가 아이디를 다시 넣을 수 있다.

문구의 이름이 모두 `employeeNumber`로 시작하는 데에는 까닭이 있다. 확장의 문구는 테마의 문구와 한데 섞이고, 이름이 겹치면 테마의 것이 이긴다. 실습에서 테마의 `messages_ko.properties`에 `employeeNumberLabel=명찰에 적힌 번호`를 넣자 화면의 글이 바뀌었다. 말투를 다듬을 때 확장을 다시 묶지 않아도 되는 것은 편하지만, 이미 쓰이는 이름과 겹치면 뜻하지 않은 글이 나온다. 영어 문구는 `messages_en.properties`에 같은 이름으로 넣는다. 다른 언어에 빠진 글이 있을 때 Keycloak이 영어에서 찾기 때문이다.

조각을 빌린 데에는 조건이 하나 붙는다. `field.ftl`은 `keycloak.v2` 테마에 들어 있어서, 이 테마를 물려받지 않은 로그인 테마에서는 찾지 못한다. 로그인 테마를 `base`로 바꿔 보니 사번을 물을 차례에 500 오류가 났고 로그에 이런 줄이 남았다.

```text
Template not found for name "field.ftl".
```

27에서 로그인 화면의 모양을 맡은 PatternFly가 바뀐다는 예고도 이 조각에 걸린다. 판을 올릴 때 이 화면을 꼭 한 번 열어 본다([30장](/study/keycloak/30-upgrade) 6절).

## 4. 관리 콘솔에서 바꿀 수 있는 값

세 번이라는 숫자는 코드에 박아 두지 않고 콘솔에서 바꾸게 한다. 콘솔에 무엇을 보일지는 Factory가 정한다. 20장의 Factory와 뼈대가 같고 여기에 이런 메서드가 더 있다.

```java
@Override
public String getDisplayType() {
    return "사번 확인";
}

@Override
public boolean isConfigurable() {
    return true;
}

@Override
public List<ProviderConfigProperty> getConfigProperties() {
    return List.of(new ProviderConfigProperty(
            EmployeeNumberAuthenticator.MAX_TRIES, "몇 번까지 물을까",
            "이만큼 틀리면 로그인 화면으로 돌려보낸다. 1부터 9까지 적는다.",
            ProviderConfigProperty.INTEGER_TYPE, "3"));
}
```

`getDisplayType`은 흐름에 놓였을 때 보일 이름이다. `getConfigProperties`에 적은 것은 톱니를 눌렀을 때 입력란이 된다. 앞에서부터 저장할 이름, 입력란의 제목, 도움말, 값의 종류, 처음 값이다.

![저장한 것이 없는데도 몇 번까지 물을까 칸에 3이 이미 적혀 있는 사번 확인 단계의 설정 창](/images/study-keycloak/21-step-config-light.png)
![저장한 것이 없는데도 몇 번까지 물을까 칸에 3이 이미 적혀 있는 사번 확인 단계의 설정 창](/images/study-keycloak/21-step-config-dark.png)

이 창에 함정이 있다. 아직 아무것도 저장하지 않았는데 3이 적혀 있다. 처음 값은 입력란을 채워 줄 뿐이고, `Save`를 눌러야 저장된다. 창을 한 번도 열지 않고 흐름을 켰다면 이 단계에는 설정이 없다. 그때 `getAuthenticatorConfig()`가 돌려주는 것은 빈 설정이 아니라 `null`이다. 이것을 모르고 값을 바로 꺼내는 코드를 넣어 보니, 맞는 사번을 넣은 사람까지 모두 400 오류 화면에서 멈췄다. 로그에는 이렇게 남았다. 긴 이름은 줄였다.

```text
KC-SERVICES0013: Failed authentication: java.lang.NullPointerException: Cannot invoke
  "…getConfig()" because the return value of "…getAuthenticatorConfig()" is null
```

그래서 값을 꺼내는 일은 메서드 하나에 모으고, 없거나 이상한 값이면 3을 쓴다.

```java
static int maxTries(AuthenticatorConfigModel config) {
    String saved = config == null ? null : config.getConfig().get(MAX_TRIES);
    return saved != null && saved.matches("[1-9]") ? Integer.parseInt(saved) : 3;
}
```

숫자인지까지 보는 까닭은 저장할 때 아무도 검사하지 않기 때문이다. 값의 종류를 `INTEGER_TYPE`이라고 적어 두었는데도 Admin API로 `abc`를 보내자 그대로 저장됐다.

20장에서 `init`이 읽은 `url`은 서버를 띄울 때 정해져 모든 Realm이 함께 쓰는 값이었다. 여기서 정한 값은 흐름에 놓은 자리마다 따로 붙는다. 같은 단계를 두 흐름에 놓고 횟수를 다르게 둘 수 있다.

## 5. 흐름에 끼우기

### 올리고 자리 잡기

20장 4절과 똑같이 묶어서 올린다. 등록 파일의 이름은 이번에 구현한 `org.keycloak.authentication.AuthenticatorFactory`다. `pom.xml`에는 화면을 응답으로 내보낼 때 쓰는 `jakarta.ws.rs-api`를 `provided`로 더하고, 6절에서 쓸 시험 도구 둘을 `test`로 더했다.

```text
employee-number/
├── pom.xml
└── src/
    ├── main/
    │   ├── java/example/saessak/number/
    │   │   ├── EmployeeNumberAuthenticator.java
    │   │   └── EmployeeNumberAuthenticatorFactory.java
    │   └── resources/
    │       ├── META-INF/services/
    │       │   └── org.keycloak.authentication.AuthenticatorFactory
    │       └── theme-resources/
    │           ├── messages/
    │           │   ├── messages_en.properties
    │           │   └── messages_ko.properties
    │           └── templates/employee-number.ftl
    └── test/java/example/saessak/number/
        └── EmployeeNumberAuthenticatorTest.java
```

`mvn package`로 만든 `target/employee-number-1.0.0.jar`를 `providers`에 복사하고 `docker compose restart keycloak`으로 다시 띄운다. 로그에 `KC-SERVICES0047: employee-number …`가 보이면 제대로 읽힌 것이다.

::: details Authenticator와 Factory의 전체 코드
`EmployeeNumberAuthenticator.java`

```java
package example.saessak.number;

import jakarta.ws.rs.core.Response;
import java.util.Objects;
import org.keycloak.authentication.AuthenticationFlowContext;
import org.keycloak.authentication.AuthenticationFlowError;
import org.keycloak.authentication.Authenticator;
import org.keycloak.models.AuthenticatorConfigModel;
import org.keycloak.models.KeycloakSession;
import org.keycloak.models.RealmModel;
import org.keycloak.models.UserModel;
import org.keycloak.models.utils.FormMessage;
import org.keycloak.sessions.AuthenticationSessionModel;

public class EmployeeNumberAuthenticator implements Authenticator {

    static final String NUMBER = "employeeNumber";
    static final String MAX_TRIES = "maxTries";
    private static final String TRIES = "employee-number-tries";

    @Override
    public void authenticate(AuthenticationFlowContext context) {
        context.challenge(context.form().createForm("employee-number.ftl"));
    }

    @Override
    public void action(AuthenticationFlowContext context) {
        String own = context.getUser().getFirstAttribute(NUMBER);
        String typed = context.getHttpRequest().getDecodedFormParameters().getFirst(NUMBER);

        if (typed != null && typed.strip().equals(own)) {
            context.success();
        } else {
            wrong(context);
        }
    }

    private void wrong(AuthenticationFlowContext context) {
        context.getEvent().user(context.getUser()).error("invalid_employee_number");

        AuthenticationSessionModel login = context.getAuthenticationSession();
        int tries = 1 + Integer.parseInt(Objects.requireNonNullElse(login.getAuthNote(TRIES), "0"));
        login.setAuthNote(TRIES, String.valueOf(tries));

        if (tries >= maxTries(context.getAuthenticatorConfig())) {
            context.resetFlow(() -> context.setForwardedInfoMessage("employeeNumberStartOver"));
            return;
        }
        Response again = context.form()
                .addError(new FormMessage(NUMBER, "employeeNumberWrong"))
                .createForm("employee-number.ftl");
        context.failureChallenge(AuthenticationFlowError.INVALID_CREDENTIALS, again);
    }

    static int maxTries(AuthenticatorConfigModel config) {
        String saved = config == null ? null : config.getConfig().get(MAX_TRIES);
        return saved != null && saved.matches("[1-9]") ? Integer.parseInt(saved) : 3;
    }

    @Override
    public boolean requiresUser() {
        return true;
    }

    @Override
    public boolean configuredFor(KeycloakSession session, RealmModel realm, UserModel user) {
        return user.getFirstAttribute(NUMBER) != null;
    }

    @Override
    public void setRequiredActions(KeycloakSession session, RealmModel realm, UserModel user) {
    }

    @Override
    public void close() {
    }
}
```

`EmployeeNumberAuthenticatorFactory.java`

```java
package example.saessak.number;

import java.util.List;
import org.keycloak.Config;
import org.keycloak.authentication.Authenticator;
import org.keycloak.authentication.AuthenticatorFactory;
import org.keycloak.models.AuthenticationExecutionModel.Requirement;
import org.keycloak.models.KeycloakSession;
import org.keycloak.models.KeycloakSessionFactory;
import org.keycloak.provider.ProviderConfigProperty;

public class EmployeeNumberAuthenticatorFactory implements AuthenticatorFactory {

    @Override
    public String getId() {
        return "employee-number";
    }

    @Override
    public String getDisplayType() {
        return "사번 확인";
    }

    @Override
    public boolean isConfigurable() {
        return true;
    }

    @Override
    public List<ProviderConfigProperty> getConfigProperties() {
        return List.of(new ProviderConfigProperty(
                EmployeeNumberAuthenticator.MAX_TRIES, "몇 번까지 물을까",
                "이만큼 틀리면 로그인 화면으로 돌려보낸다. 1부터 9까지 적는다.",
                ProviderConfigProperty.INTEGER_TYPE, "3"));
    }

    @Override
    public String getHelpText() {
        return "로그인한 계정의 사번을 묻는다. 계정을 잘못 고른 실수를 잡을 뿐, 본인임을 증명하지는 않는다.";
    }

    @Override
    public Requirement[] getRequirementChoices() {
        return new Requirement[] {Requirement.REQUIRED, Requirement.DISABLED};
    }

    @Override
    public String getReferenceCategory() {
        return "employee-number";
    }

    @Override
    public boolean isUserSetupAllowed() {
        return false;
    }

    @Override
    public Authenticator create(KeycloakSession session) {
        return new EmployeeNumberAuthenticator();
    }

    @Override
    public void init(Config.Scope config) {
    }

    @Override
    public void postInit(KeycloakSessionFactory factory) {
    }

    @Override
    public void close() {
    }
}
```
:::

끼울 곳은 16장에서 Realm에 묶어 둔 `farm-stepup`의 `level 1`이다. 이 층에는 `Required`와 `Conditional`만 있으므로 14장 2절의 규칙대로 그 둘만 더한다. 맨 끝에 `worker number`라는 하위 흐름을 만들고, 그 안에 `Condition - user role`과 `사번 확인`을 넣는다. 조건의 `User role`에는 `worker`를 고른다.

![level 1의 맨 끝에 역할 조건과 사번 확인을 담은 worker number가 Conditional로 놓인 흐름 화면](/images/study-keycloak/21-flow-light.png)
![level 1의 맨 끝에 역할 조건과 사번 확인을 담은 worker number가 Conditional로 놓인 흐름 화면](/images/study-keycloak/21-flow-dark.png)

새로 넣은 줄은 모두 `Disabled`다. 안의 둘을 `Required`로 바꾼 다음 `worker number`를 맨 나중에 `Conditional`로 켠다. 이미 Realm에 묶인 흐름이라 바꾸는 순간 모두에게 걸리기 때문이다. 사람들이 쓰고 있는 Realm이라면 14장 5절처럼 복사본을 앱 하나에 묶어 먼저 시험한다. 16장을 건너뛰었다면 `browser`를 복사한 `farm-browser`에서 `farm-browser forms`의 맨 끝에 똑같이 넣으면 된다.

::: details 같은 단계를 Admin API로 넣기
1절에서 받은 `farm_number.py`다. `realm.py` 옆에서 `python3 farm_number.py`로 돌린다.

```python
from urllib.parse import quote
from realm import admin_token, call

TOKEN, AUTH = admin_token(), "/admin/realms/saessak/authentication"
FLOW, SUB = "farm-stepup", "worker number"


def post(path, body):
    call("POST", f"{AUTH}/{path}", body, TOKEN)


post("flows/level%201/executions/flow", {"alias": SUB, "type": "basic-flow"})
for step in ("conditional-user-role", "employee-number"):
    post(f"flows/{quote(SUB)}/executions/execution", {"provider": step})

rows = call("GET", f"{AUTH}/flows/{FLOW}/executions", token=TOKEN)
first = [row["displayName"] for row in rows].index(SUB)
sub, role, number = rows[first:first + 3]
post(f"executions/{role['id']}/config", {"alias": "is worker", "config": {"condUserRole": "worker"}})
post(f"executions/{number['id']}/config", {"alias": "three tries", "config": {"maxTries": "3"}})
# 안쪽을 다 맞춘 다음 하위 흐름을 켠다
for row, requirement in ((role, "REQUIRED"), (number, "REQUIRED"), (sub, "CONDITIONAL")):
    call("PUT", f"{AUTH}/flows/{FLOW}/executions", row | {"requirement": requirement}, TOKEN)
```
:::

네 사람으로 로그인해 보니 이렇게 갈렸다.

| 로그인한 계정 | 넣은 사번 | 결과 |
|---|---|---|
| 민지(농장주) | 묻지 않는다 | 들어간다 |
| 준호(사번 2042) | 2042 | 들어간다 |
| `worker02`(사번 2043) | 2042를 세 번 | 로그인 화면으로 돌아간다 |
| `worker03`(사번 없음) | 묻지 않는다 | 400으로 막힌다 |

셋째 줄이 창고에서 있었던 일이다. 돌아간 로그인 화면에는 "사번이 맞지 않아 처음으로 돌아왔습니다. 내 아이디로 로그인해 주세요."가 떠 있고, 준호는 거기서 자기 아이디를 넣는다.

### 사번이 없는 작업자

`worker03`은 맞는 비밀번호를 넣고도 "로그인할 수 없습니다. 자격 증명 설정이 필요합니다."를 만났다. 이 사람이 단계를 치를 준비가 됐는지는 `configuredFor`가 답한다.

```java
@Override
public boolean configuredFor(KeycloakSession session, RealmModel realm, UserModel user) {
    return user.getFirstAttribute(NUMBER) != null;
}
```

꼭 통과해야 하는 단계인데 준비가 안 됐으니 막은 것이다. OTP라면 14장 6절처럼 등록 화면을 띄웠겠지만, 사번은 본인이 정하는 값이 아니어서 그럴 수 없다.

막고 싶지 않다면 조건을 `Condition - user configured`로 바꾼다. 그러면 사번이 없는 작업자에게는 묻지 않고 들여보낸다. 새싹농장은 막는 쪽을 골랐다. 사번을 빠뜨린 작업자가 조용히 들어오면, 그 계정에는 확인이 없다는 것을 아무도 모르기 때문이다. 그 대신 작업자를 등록할 때 사번까지 넣는 것을 순서로 정했다.

한 가지는 조심한다. Factory의 `isUserSetupAllowed`는 준비가 안 된 사람을 일단 통과시키고 필수 작업으로 준비하게 할지를 정한다. 여기서 `true`를 돌려주고 시킬 일은 달지 않은 채 넣어 보니, `worker03`이 사번을 묻지도 않고 그냥 들어갔다. 시킬 일이 없다면 `false`로 둔다.

### Alternative로 놓으면

이번에는 OTP를 쓰는 작업자에게 편한 쪽을 고르게 하려고 `OTP Form` 옆에 `Alternative`로 놓았다고 하자.

![OTP 옆에 Alternative로 놓으면 사번만으로 로그인이 끝나고, 따로 Required로 놓으면 OTP와 사번을 모두 거치는 모습](/images/study-keycloak/21-beside-otp-light.png)
![OTP 옆에 Alternative로 놓으면 사번만으로 로그인이 끝나고, 따로 Required로 놓으면 OTP와 사번을 모두 거치는 모습](/images/study-keycloak/21-beside-otp-dark.png)

`Alternative`끼리는 하나만 통과하면 된다. 실습에서 OTP 화면의 "다른 방법을 시도하세요"를 눌러 사번을 고르자, 휴대폰을 꺼내지 않고 로그인이 끝났다. 누구나 아는 번호가 OTP를 대신해 버린 것이다.

이런 실수는 만드는 쪽에서 줄일 수 있다. 콘솔에서 고를 수 있는 실행 조건을 Factory가 정하기 때문이다.

```java
@Override
public Requirement[] getRequirementChoices() {
    return new Requirement[] {Requirement.REQUIRED, Requirement.DISABLED};
}
```

이제 콘솔에서 `사번 확인`에 고를 수 있는 것은 `Required`와 `Disabled`뿐이다. 완전히 막히는 것은 아니어서, Admin API로 `ALTERNATIVE`를 보내면 그대로 저장됐다. 흐름을 스크립트로 만든다면 이 값도 함께 확인한다.

### 틀린 횟수와 계정 잠금

[15장](/study/keycloak/15-password-policy) 3절의 계정 잠금은 틀린 비밀번호를 센다. 틀린 사번도 셀까? 잠그는 문턱을 3으로 낮추고 사번을 세 번 틀려 보니 센 횟수는 0이었다. Keycloak은 비밀번호, OTP, 복구 코드의 실패와 종류를 밝히지 않은 실패만 [센다](https://github.com/keycloak/keycloak/blob/26.8.4/services/src/main/java/org/keycloak/services/managers/DefaultBruteForceProtector.java). 종류는 Factory의 `getReferenceCategory`가 돌려주는 이름이고, 우리는 `employee-number`를 돌려주었다.

여기서는 세지 않는 편이 맞다. 셌다면 준호가 실수할 때마다 애꿎은 `worker02`가 잠긴다. 게다가 사번은 알아맞혀도 얻을 것이 없다.

문자로 보낸 번호처럼 알아맞히면 뚫리는 값이라면 반대로 꼭 세야 한다. 그때는 `getReferenceCategory`가 `null`을 돌려주게 하고, `action`의 맨 앞에서 이미 잠긴 계정인지 본다.

```java
if (context.getProtector().isTemporarilyDisabled(
        context.getSession(), context.getRealm(), context.getUser())) {
    context.resetFlow();
    return;
}
```

이 확인이 없으면 세는 것만으로는 소용이 없었다. 세 번 틀려 계정이 잠긴 뒤에도, 열려 있던 화면에 맞는 번호를 넣자 그대로 들어갔다.

### 앞사람이 로그아웃하지 않았다면

지금까지는 준호가 로그인 화면에서 시작했다. 앞사람이 로그인한 채로 태블릿을 두고 갔다면 어떻게 될까? 해 보니 사번을 묻지 않고 `worker02`로 들어갔다. 14장 1절에서 본 대로 쿠키가 있으면 흐름은 `Cookie`에서 끝난다. 우리 단계까지 내려오지 않으니, 단계를 아무리 잘 짜도 막을 수 없다.

이것은 앱이 막아야 한다. 함께 쓰는 태블릿에서 여는 앱이라면 로그인 요청에 `prompt=login`을 붙인다. 그러면 쿠키가 있어도 비밀번호와 사번을 다시 묻는다([4장](/study/keycloak/04-realm-organizations) 3절). 화면에 앞사람의 아이디가 적혀 나오더라도, 준호는 옆의 둥근 화살표를 눌러 자기 아이디로 바꿔 들어갈 수 있었다.

## 6. 시험하기

로그인을 맡은 코드는 맞는 사람이 통과하는지만 보아서는 모자란다. 1절에서 버린 코드도 준호의 계정에 2042를 넣으면 멀쩡하게 통과시킨다. 그래서 막혀야 할 사람이 막히는지를 함께 적어 둔다.

```java
/** worker02(사번 2043)로 로그인한 자리에 typed를 넣는다 */
private AuthenticationFlowContext typing(String typed) {
    AuthenticationFlowContext context = mock(AuthenticationFlowContext.class, RETURNS_DEEP_STUBS);
    when(context.getUser().getFirstAttribute("employeeNumber")).thenReturn("2043");
    when(context.getAuthenticationSession().getAuthNote(anyString())).thenReturn(null);
    when(context.getHttpRequest().getDecodedFormParameters())
            .thenReturn(new MultivaluedHashMap<>(Map.of("employeeNumber", typed)));
    new EmployeeNumberAuthenticator().action(context);
    return context;
}

@Test
void 자기_사번이면_통과한다() {
    verify(typing(" 2043 ")).success();
}

@Test
void 남의_사번은_실제로_있는_번호라도_막는다() {
    verify(typing("2042"), never()).success();
}
```

서버를 띄우지 않고 [Mockito](https://site.mockito.org/)로 `context`를 흉내 낸 다음, `success`가 불렸는지만 본다. `mvn package`를 칠 때마다 저절로 돌고, 하나라도 어긋나면 JAR가 만들어지지 않는다. 견주는 줄을 1절의 코드처럼 목록에서 찾게 바꿔 보니 첫째는 통과하고 둘째에서 멈췄다.

```text
[ERROR] Failures:
[ERROR]   EmployeeNumberAuthenticatorTest.남의_사번은_실제로_있는_번호라도_막는다:32
Never wanted here:
```

받은 묶음에는 설정이 `null`일 때 세 번까지 묻는지 보는 시험이 하나 더 있다.

### 서버에서 밟아 볼 것

흉내 낸 `context`로는 알 수 없는 것이 많다. 이 장에서 만난 고장 가운데 템플릿을 찾지 못한 500과 OTP를 건너뛴 길은 서버에 넣고 로그인해 보고서야 드러났다. 흐름을 고치거나 판을 올린 날에는 다음을 한 번씩 밟는다.

| 해 볼 일 | 나와야 하는 것 |
|---|---|
| 작업자가 자기 사번을 넣는다 | 앱으로 간다 |
| 작업자가 남의 사번을 세 번 넣는다 | 로그인 화면, `invalid_employee_number` 세 건 |
| 사번이 없는 작업자로 들어간다 | 자격 증명이 필요하다는 400 |
| 농장주와 운영 담당으로 들어간다 | 사번을 묻지 않는다 |
| 단계의 설정을 지우고 틀려 본다 | 세 번까지 묻는다 |
| 밭 넘기기를 누른다(16장 6절) | 사번 없이 Passkey나 OTP만 묻는다 |

되풀이할 일이 되면 이것도 코드로 적는다. 길은 둘이다. [Testcontainers의 Keycloak 모듈](https://github.com/dasniko/testcontainers-keycloak)은 Docker 컨테이너로 Keycloak을 띄우면서 방금 컴파일한 클래스를 넣어 준다. Keycloak이 스스로를 시험하는 데 쓰는 [Test Framework](https://github.com/keycloak/keycloak/blob/26.8.4/test-framework/docs/GETTING_STARTED.md)는 서버를 내려받아 띄우므로 Docker가 없어도 된다. 어느 쪽이든 시험 코드가 Realm을 만들고 로그인 화면을 넘기며 위의 표를 한 줄씩 밟는다. 이 장에서는 단위 시험과 손으로 밟아 보는 데까지만 했고, 두 도구는 돌려 보지 않았다(확인 필요).

::: tip 핵심 정리
- 로그인 단계는 있는 기능으로 풀리지 않을 때만 만든다. 사번처럼 누구나 아는 값은 실수를 잡을 뿐 본인을 증명하지 못한다.
- `authenticate`가 묻고 `action`이 답을 받는다. 둘은 다른 요청이므로 이어서 기억할 것은 인증 세션에 적는다.
- 입력은 `context.getUser()`가 가리키는 사람의 값과 견준다. 어딘가에 있는 값인지만 보면 남의 것으로도 통과한다.
- 콘솔에 처음 값이 보여도 저장하기 전에는 설정이 `null`이다.
- 비밀이 아닌 값을 묻는 단계는 `Alternative`로 두지 않는다. 고를 수 있는 실행 조건은 Factory에서 줄인다.
- 틀린 횟수가 계정 잠금에 들어가는지는 `getReferenceCategory`에 달렸다. 쿠키로 들어온 사람은 이 단계를 거치지 않는다.
:::

::: details 확인 문제
1. 동료가 이 장의 코드를 본떠, 문자로 보낸 여섯 자리 번호를 확인하는 단계를 만들었다. 번호는 `action`에서 제대로 견준다. 그대로 두면 안 되는 것은 무엇인가?
2. 새 단계를 흐름에 넣고 켰더니 맞는 답을 넣은 사람까지 모두 400을 만난다. 설정 창을 열어 보니 값이 제대로 적혀 있다. 무엇을 의심하고, 지금 당장 무엇을 하겠는가?
3. 창고의 태블릿에서 남의 이름으로 남은 기록이 또 나왔다. 그날의 이벤트에는 `invalid_employee_number`가 한 건도 없다. 어떤 일이 있었을까?

**답 가이드**
1. 틀린 횟수가 계정 잠금에 들어가지 않는다. `getReferenceCategory`가 `null`을 돌려주게 하고, `action`에서 잠긴 계정인지 먼저 본다. 처음으로 돌아가 다시 시작하면 또 세 번을 넣을 수 있으므로 이대로는 번호를 계속 짐작할 수 있다. 번호가 언제까지 통하는지, 한 번 쓴 번호를 버리는지도 정해야 한다. 그 전에 OTP나 Passkey로 풀 수 있는지부터 묻는다.
2. 보이는 값은 처음 값일 뿐 저장된 적이 없을 수 있다. 로그에 `getAuthenticatorConfig()`가 `null`이라는 줄이 있는지 본다. 급하면 그 창에서 `Alias`를 적고 `Save`를 누른다. 그다음 설정이 없을 때 쓸 값을 코드에 넣는다.
3. 사번을 묻는 데까지 오지 않았을 가능성이 크다. 앞사람이 로그아웃하지 않아 쿠키로 들어갔다면 그렇다. 태블릿의 앱이 `prompt=login`을 붙이는지 본다. 앞사람의 사번을 알고 일부러 넣었어도 기록은 남지 않는다. 사번은 비밀이 아니어서 이 단계로는 막을 수 없다.
:::

## 다음 챕터

이 장에서 로그인한 사람은 모두 Keycloak이 이미 아는 사람이었다. [22장](/study/keycloak/22-custom-user-storage)에서는 사람을 찾는 자리에 우리 코드를 끼워, Keycloak을 쓰기 전부터 있던 회원 DB의 회원을 비밀번호까지 옮겨 온다.
