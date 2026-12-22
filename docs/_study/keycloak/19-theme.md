---
title: "로그인 화면 꾸미기"
description: "기본 로그인 화면을 새싹농장의 색과 말로 바꾸고 메일까지 다듬는다. 운영 서버에서 옛 화면이 남는 까닭과, 복사한 템플릿이 판이 오를 때 잃는 것도 실습으로 확인한다."
date: 2026-12-22
tags: [Keycloak, 테마, 로그인 화면, 다국어]
prev: /study/keycloak/18-identity-brokering
next: /study/keycloak/20-spi
---

# 로그인 화면 꾸미기

::: info 학습 목표
- 바꾸고 싶은 것에 따라 콘솔 설정, CSS, 문구, 템플릿 가운데 어디를 고칠지 고를 수 있다.
- 파일 두 개로 테마를 만들어 로그인 화면의 색을 바꿀 수 있다.
- 템플릿을 복사한 테마가 판이 오를 때 무엇을 잃는지 설명하고, 무엇을 확인할지 정할 수 있다.
- 새 테마를 올렸는데 옛 모습이 보일 때 어디에 남은 것인지 찾을 수 있다.
:::

::: tip 시작하기 전에
[2장](/study/keycloak/02-quickstart) 5절에서 띄운 실습 환경을 쓴다. 로그인 화면에 단추가 늘어난 까닭은 [18장](/study/keycloak/18-identity-brokering)에 있다. 그 장 끝에서 Realm을 다시 만들었다면 단추가 없다. 4절에서 단추의 문구까지 고쳐 보려면 `Identity providers`에서 `Google`을 더한다. 화면만 볼 것이니 `Client ID`와 `Client Secret`에는 아무 글자나 적어도 된다.
:::

민지가 화면을 찍어 보내왔다. "새싹농장에 들어가려는데 시커먼 화면에서 비밀번호를 넣으라고 해요. 여기 넣어도 되나요?" 18장에서 단추를 더한 그 로그인 화면이다. 새싹농장 웹은 온통 연두색인데, 로그인을 누르는 순간 검은 배경에 파란 단추가 나온다. 다른 사이트로 잘못 왔다고 여길 만하다. 낯선 화면에 비밀번호를 넣지 않은 민지가 옳고, 고칠 쪽은 화면이다.

화면을 바꾸는 길은 여럿이다. 콘솔에서 몇 번 눌러 끝나는 것도 있고, 파일을 직접 만들어야 하는 것도 있다. 많이 고칠 수 있는 길일수록 나중에 Keycloak을 새 판으로 올릴 때 손이 많이 간다. 그래서 적게 고치는 길부터 가 보고, 모자랄 때만 다음으로 넘어가기로 했다.

## 1. 코드 없이 바꾸기

콘솔에서 바꿀 수 있는 것부터 찾아보자. 로그인 화면 맨 위에 나오는 이름은 `Realm settings`의 `General` 탭에 있는 `Display name`이다. 실습 Realm에는 "새싹농장"이라고 적어 두었고, 비워 두면 Realm의 이름인 `saessak`이 나온다. 그 아래의 문구도 콘솔에서 하나씩 고칠 수 있는데, 이것은 4절에서 한다.

로고와 색을 넣는 칸은 콘솔에 없다. 대신 로고와 색을 고르면 파일로 만들어 주는 도구가 있다. 이름은 Quick Theme이고, 아직 실험 기능이라 켜야 나온다. `compose.yaml`에서 `keycloak`의 환경 변수에 `KC_FEATURES: quick-theme`을 더해 다시 띄우면 `Realm settings`의 `Themes` 탭 안에 `Quick Theme`이 생긴다. 로고 그림과 색을 고르면 옆의 미리 보기가 바로 바뀐다. 마음에 들면 `Download theme JAR`를 누른다. JAR는 자바에서 쓰는 압축 파일이고, 이 안에 방금 고른 로고와 색이 들어 있다. 받은 파일은 직접 서버에 넣어야 화면이 바뀐다. 넣는 법은 7절에 있다([공식 안내서](https://www.keycloak.org/ui-customization/quick-theme)).

이 도구를 쓰려고 운영 서버에서 실험 기능을 켤 필요는 없다. 실습 서버에서 받은 JAR를 이 기능이 꺼진 서버에 넣어 보았는데 그대로 통했다. 다만 두 가지가 미리 보기와 달랐다.

첫째, 고른 로고가 나오지 않고 "새싹농장"이라는 글자가 그대로 있었다. 이 도구는 `kc-logo-text`라는 이름이 붙은 자리에 로고를 그리는데, 새로 만든 Realm의 화면에는 그 자리가 없다. `General` 탭의 `HTML Display name`에 다음 한 줄을 넣자 글자가 로고로 바뀌었다.

```html
<div class="kc-logo-text"><span>새싹농장</span></div>
```

둘째, 카드 위쪽의 파란 띠는 색을 고르는 칸이 없어 파란색으로 남았다.

로고와 색만 급히 바꾸려면 여기까지로 충분하다. 띠의 색과 문구, 메일까지 손대려면 직접 만드는 편이 낫다. 시작은 어렵지 않다. 파일 두 개면 된다.

## 2. 테마의 짜임새

**테마**(theme)는 화면 한 벌을 그리는 데 쓰는 파일을 모아 둔 폴더다. CSS와 그림, 화면에 나오는 문구, HTML의 틀이 들어 있다. 어느 테마를 쓸지는 Realm마다 고른다. 새싹농장의 Realm만 초록으로 바꾸고 `master`의 화면은 그대로 둘 수 있다.

화면은 다섯 종류로 나뉘고, 테마 폴더 안도 종류마다 나뉜다.

- `login`: 로그인, 가입, 비밀번호 찾기처럼 로그인하는 길에 만나는 화면
- `email`: Keycloak이 보내는 메일
- `account`: 사용자가 자기 정보를 고치는 계정 콘솔
- `admin`: 관리 콘솔
- `welcome`: 서버 주소를 처음 열었을 때 나오는 화면

앞의 넷은 `Realm settings`의 `Themes` 탭에서 종류마다 따로 고른다. `login`은 앱마다 다르게 할 수도 있어서, `Clients`에서 앱을 열면 `Settings` 탭에 `Login theme`이 또 있다. 이 장에서는 민지가 만나는 `login`과 `email`을 만든다. 계정 콘솔과 관리 콘솔은 React로 짠 앱이라 고치는 법이 [따로 있다](https://www.keycloak.org/ui-customization/creating-your-own-console).

새싹농장의 테마는 이 장이 끝날 때 이런 모습이 된다.

```text
themes/
└── saessak/
    ├── login/
    │   ├── theme.properties                  부모와 CSS 목록
    │   ├── footer.ftl                        카드 아래의 안내 한 줄
    │   ├── resources/css/saessak.css         색
    │   ├── resources/img/logo.svg            로고
    │   └── messages/messages_ko.properties   문구
    └── email/
        ├── theme.properties
        ├── html/template.ftl                 메일의 틀
        ├── resources/img/logo.png
        └── messages/messages_ko.properties
```

`.ftl`로 끝나는 것이 앞에서 말한 HTML의 틀이고, 5절에서 열어 본다. 그런데 `login`에는 정작 입력란과 단추를 그리는 틀이 없다. 없는 파일은 부모에게서 빌려 오기 때문이다. 테마는 다른 테마를 부모로 삼을 수 있고, Keycloak은 필요한 파일을 우리 테마에서 먼저 찾는다. 없으면 부모에게 가고, 거기에도 없으면 부모의 부모에게 간다.

![CSS와 템플릿 파일을 saessak, keycloak.v2, base의 순서로 찾아 처음 나온 것을 쓰는 모습](/images/study-keycloak/19-theme-lookup-light.png)
![CSS와 템플릿 파일을 saessak, keycloak.v2, base의 순서로 찾아 처음 나온 것을 쓰는 모습](/images/study-keycloak/19-theme-lookup-dark.png)

`keycloak.v2`가 지금의 기본 로그인 테마이고, `base`는 모든 테마의 바탕이다. 그림의 `saessak`은 CSS 하나만 갖고 있지만 로그인 화면도 오류 화면도 빠짐없이 그려진다. 그러니 바꿀 파일만 넣으면 된다. 문구는 파일째가 아니라 한 줄씩 겹친다. 우리 파일에 네 줄만 적으면 나머지는 부모의 문구가 나온다.

인터넷에서 찾은 예제를 따라 할 때는 부모의 이름을 확인한다. `parent=keycloak`이라고 적은 것이 많은데, 26.0 전의 기본 테마라서 옛 모양의 화면이 나온다. 폐기도 예고돼 있으므로 `keycloak.v2`로 바꿔 적는다.

## 3. CSS만 바꾸기

### 파일 두 개로 시작하기

실습 환경의 Keycloak은 컨테이너 안에서 돈다. 내 컴퓨터에서 만든 파일이 그 안에서도 보이도록 폴더를 이어 준다. `compose.yaml` 옆에 `themes` 폴더를 만들고, `keycloak` 아래에 두 줄을 더한 다음 `docker compose up -d`로 다시 띄운다.

```yaml
  keycloak:
    volumes:
      - ./themes:/opt/keycloak/themes
```

이제 파일을 만든다. 첫 파일은 `themes/saessak/login/theme.properties`다. 부모가 누구이고 어떤 CSS를 부를지 적는다.

```properties
parent=keycloak.v2
styles=css/styles.css css/saessak.css
```

둘째 파일은 `themes/saessak/login/resources/css/saessak.css`다.

```css
:root {
  --keycloak-bg-logo-url: none;                 /* 뒤에 깔린 그림을 없앤다 */
  --keycloak-card-top-color: #2f7d4f;           /* 카드 위의 띠 */
  --pf-v5-global--primary-color--100: #2f7d4f;  /* 단추 */
  --pf-v5-global--primary-color--200: #1f5d39;  /* 마우스를 올린 단추 */
}
.login-pf body {
  background-color: #eaf3e6;
}
#kc-header-wrapper {
  color: #1f5d39 !important;
}
```

`Realm settings`의 `Themes` 탭에서 `Login theme`을 `saessak`으로 고르고 저장한다. Admin API로 한다면 `PUT /admin/realms/saessak`에 `{"loginTheme": "saessak"}`을 보낸다. 로그인 화면을 새로 고치면 이렇게 바뀌어 있다.

![검은 배경에 파란 단추가 있는 기본 로그인 화면과 연두 배경에 초록 단추로 바뀐 화면](/images/study-keycloak/19-first-theme-light.png)
![검은 배경에 파란 단추가 있는 기본 로그인 화면과 연두 배경에 초록 단추로 바뀐 화면](/images/study-keycloak/19-first-theme-dark.png)

로그인 화면만 바뀐 것이 아니다. 가입 화면과 비밀번호 찾기 화면의 단추도 함께 초록이 된다. 화면마다 색을 적는 대신 여러 화면이 함께 쓰는 변수를 바꿨기 때문이다. `--keycloak-`으로 시작하는 변수는 로그인 테마가 쓰고, `--pf-v5-`로 시작하는 변수는 PatternFly가 쓴다. PatternFly는 Keycloak이 화면의 모양을 맡긴 CSS 묶음이다. 변수로 되지 않는 바탕색과 제목만 자리를 짚어 고쳤다. 제목의 색에 `!important`를 붙인 것은 부모의 규칙에도 붙어 있어서다. 없으면 부모의 흰색이 이긴다.

`styles`에 부모의 `css/styles.css`를 함께 적은 데에도 까닭이 있다. 이 줄은 부모의 목록에 더하는 것이 아니라 목록을 통째로 갈아 끼운다. `css/saessak.css`만 적어 보니 제목이 왼쪽으로 밀리고 카드 위의 띠가 사라졌다. 우리 파일의 이름을 `styles.css`로 지어도 똑같이 된다. 이름이 같으면 우리 것이 먼저 나가고 부모의 것은 가려진다.

### 남은 파란색 찾기

오른쪽 화면에는 아직 파란 데가 둘 있다. 입력란 아래의 줄과, [7장](/study/keycloak/07-users-credentials)에서 켠 "비밀번호를 잊으셨나요?" 링크다. 어느 변수가 그 색을 정하는지는 브라우저의 개발자 도구로 찾는다. 파란 줄이 그려진 요소를 골라 색이 온 곳을 따라가면 변수의 이름이 나온다. 그렇게 찾은 둘을 `saessak.css`에 더하자 마저 초록이 됐다.

```css
:root {
  --pf-v5-global--primary-color--dark-100: #2f7d4f;  /* 입력란 아래의 줄 */
  --pf-v5-global--link--Color: #1f5d39;              /* 링크 */
}
```

### 어두운 화면에서는 반만 바뀐다

소라는 컴퓨터를 어두운 화면으로 쓴다. 소라가 연 로그인 화면은 아래 그림의 왼쪽과 같았다.

![어두운 화면에서 바탕은 연두, 단추는 파랑으로 남은 테마와 어두운 색까지 정해 고친 테마](/images/study-keycloak/19-dark-mode-light.png)
![어두운 화면에서 바탕은 연두, 단추는 파랑으로 남은 테마와 어두운 색까지 정해 고친 테마](/images/study-keycloak/19-dark-mode-dark.png)

카드는 검은색으로 바뀌었는데 바탕은 연두색 그대로이고, 단추는 도로 파란색이다. 방금 고친 링크는 검은 카드에 묻혀 거의 보이지 않는다. 기본 로그인 테마는 컴퓨터가 어두운 화면으로 설정돼 있으면 색을 바꿔 그린다. 우리가 적은 바탕색과 링크 색은 그때도 그대로 나온다. 단추는 어두운 화면에서 다른 변수를 쓰는데, 우리는 그 변수를 건드리지 않았다.

가장 쉬운 답은 `Themes` 탭의 `Dark mode`를 끄는 것이다. 그러면 누구에게나 밝은 화면만 나온다. 어두운 화면도 살리고 싶으면 그때 쓸 색을 `saessak.css`에 더한다. Keycloak은 어두운 화면을 그릴 때 페이지에 `pf-v5-theme-dark`라는 이름을 붙이므로, 그 이름 아래에 적은 색은 어두울 때만 쓰인다.

```css
.pf-v5-theme-dark {
  --pf-v5-global--primary-color--100: #7cc08f;  /* 테두리와 글자 */
  --pf-v5-global--primary-color--300: #2f7d4f;  /* 단추 */
  --pf-v5-global--link--Color: #7cc08f;         /* 링크 */
}
.pf-v5-theme-dark body {
  background-color: #16241b;
}
.pf-v5-theme-dark #kc-header-wrapper {
  color: #cfe8d4 !important;
}
```

그림의 오른쪽이 이 규칙을 더한 모습이다.

### 로고 넣기

로고는 `resources/img/logo.svg`에 두고, 이름 위에 그리도록 `saessak.css`에 한 묶음을 더한다. CSS에서 그림을 가리키는 주소는 CSS 파일이 있는 자리에서 센다.

```css
#kc-header-wrapper::before {
  content: "";
  display: block;
  height: 64px;
  background: url("../img/logo.svg") no-repeat center / contain;
}
```

"새싹농장"이라는 글자는 지우지 않았다. 화면을 소리로 듣는 사람에게는 그림 대신 이 글자가 읽힌다.

실습 서버는 파일을 요청마다 다시 읽는다. 저장하고 새로 고침만 하면서 색을 맞추면 된다. 운영 서버는 그렇지 않은데, 이것은 7절에서 직접 겪는다.

## 4. 글과 언어

색을 맞추고 나니 글이 눈에 들어온다. 18장에서 단추를 더한 화면을 다시 보면 한국어 사이에 영어가 끼어 있다. 로그인 단추 아래에 `or`가 있고, 그 밑의 단추에는 `Sign in with Google`과 `Sign in with 초록영농조합`이 적혀 있다.

Keycloak에는 한국어 번역이 들어 있지만 빈 곳이 있다. 26.8.4의 로그인 문구를 세어 보니 526개 가운데 44개가 한국어에 없었고, 그런 자리에는 영어가 나온다. 소셜 로그인 단추의 문구가 거기에 든다.

### 콘솔에서 한 줄만

문구 하나를 급히 고칠 때는 파일이 필요 없다. `Realm settings`의 `Localization` 탭에서 `Realm overrides`를 연다. 언어로 한국어를 고르고 `Add translation`을 누른 다음 `Key`에 `orLabel`, `Value`에 "또는"을 넣으면 곧바로 바뀐다.

`orLabel`이라는 이름은 옆의 `Effective message bundles`에서 찾았다. 테마와 종류와 언어를 고르고 `Has words`에 화면에서 본 글을 넣으면, 그 글이 든 문구의 이름이 나온다. 같은 일을 Admin API로 하면 다음과 같다.

```http
PUT /admin/realms/saessak/localization/ko/orLabel HTTP/1.1
Content-Type: text/plain

또는
```

같은 글이 여러 이름으로 나올 때는 조심한다. 비밀번호를 틀렸을 때의 "잘못된 사용자 이름 또는 비밀번호입니다."를 "아이디나 비밀번호가 맞지 않습니다."로 다듬으려고 찾아보니 이름이 셋이었다. 하나는 틀린 사람에게 보이는 `invalidUserMessage`이고, 나머지 `accountTemporarilyDisabledMessage`와 `accountPermanentlyDisabledMessage`는 계정이 잠긴 사람에게 보인다. [15장](/study/keycloak/15-password-policy) 3절에서 본 대로, 잠긴 것을 숨기려고 일부러 같게 맞춰 둔 글이다. 첫째 것만 고치자 잠긴 준호에게만 옛 문구가 나왔다. 없는 아이디는 잠기지 않으니, 이렇게 말이 갈리면 어느 아이디가 정말 있는지까지 드러난다. 잠긴 사람에게 따로 알려 주기로 정한 곳이 아니라면 셋을 모두 같은 말로 고친다.

### 테마에 담기

콘솔에서 넣은 문구는 테마에 적은 문구보다 앞선다. 편하지만 그 Realm의 모든 화면과 메일에 한꺼번에 걸리고, 시험 서버에서 고친 것을 운영 서버에 다시 쳐 넣어야 한다. 두고 쓸 문구는 테마에 담는 편이 낫고, [공식 안내서](https://www.keycloak.org/ui-customization/localization)도 그쪽을 권한다. 파일은 `themes/saessak/login/messages/messages_ko.properties`이고, 바꿀 줄만 적는다.

```properties
loginAccountTitle=새싹농장에 로그인
usernameOrEmail=아이디 또는 이메일
orLabel=또는
signInWithProvider={0} 계정으로 로그인
```

마지막 줄의 `{0}`은 값이 들어올 자리다. Keycloak이 단추마다 "Google"이나 "초록영농조합"을 끼워 넣는다. 받침이 있는 이름과 없는 이름이 섞이므로 "{0}로"라고 쓰지 않고 "계정으로"를 붙였다.

이 파일에서 걸려 넘어지기 쉬운 것은 작은따옴표다. 이름을 돋보이게 하려고 `'{0}' 계정으로 로그인`이라고 적자 모든 단추에 `{0} 계정으로 로그인`이 나왔다. 이 형식에서 작은따옴표는 "안의 글자를 그대로 내보내라"는 기호이기 때문이다. 따옴표를 화면에 보이려면 `''{0}''`처럼 두 번씩 적는다. 영어 문구의 `don't`도 `don''t`로 적어야 한다.

### 여러 언어를 함께

실습 Realm은 한국어만 쓰게 해 두어서, 영어 브라우저로 열어도 한국어가 나온다. 외국인 작업자가 들어온다면 `Localization` 탭의 `Supported locales`에 영어를 더한다. 그러면 카드 오른쪽 위에 언어를 고르는 칸이 생기고, 처음 온 사람에게는 브라우저의 언어로 나온다. 일본어처럼 더하지 않은 언어의 브라우저에는 `Default locale`인 한국어가 나온다. 작업자가 쓰는 언어를 앱이 이미 안다면 인가 요청에 `ui_locales=en`을 붙인다. 이 값은 브라우저의 언어보다 앞선다.

베트남어와 태국어처럼 번역이 이미 들어 있는 언어가 마흔이다. 캄보디아어처럼 목록에 없는 언어는 테마에 문구 파일을 만들고 `theme.properties`의 `locales`에 [함께 적는다](https://www.keycloak.org/ui-customization/localization). 로그인, 계정 콘솔, 메일의 테마에 모두 있어야 고를 수 있다.

## 5. 화면을 통째로 바꾸기

색과 글로는 안 되는 요구도 있다. 점검하는 날 입력란 위에 공지를 띄워 달라거나, 카드 아래에 문의할 곳을 적어 달라는 것이다. 화면에 없던 요소를 넣는 일이라 HTML의 틀을 고쳐야 한다.

이 틀을 **템플릿**(template)이라고 한다. 2절에서 본 `.ftl` 파일이 이것이다. 값이 들어갈 자리를 `${…}`로 비워 둔 HTML이라고 보면 된다. 요청이 올 때마다 서버가 빈자리를 채워 완성된 HTML을 내보낸다. 이 일을 하는 프로그램의 이름이 FreeMarker라서, 문법을 찾을 때는 이 이름으로 찾는다.

### 바닥글은 부담이 없다

카드 아래에 한 줄을 넣는 일이라면 `themes/saessak/login/footer.ftl` 하나로 된다. 부모의 `footer.ftl`은 테마를 만드는 사람이 채우라고 비워 둔 파일이라, 덮어도 잃을 것이 없다.

```html
<#macro content>
<p class="saessak-help">${msg("saessakHelp")}</p>
</#macro>
```

`msg`는 문구 파일에서 글을 찾아 오는 함수다. `messages_ko.properties`에 `saessakHelp=로그인이 안 되면 help@saessak.example로 알려 주세요.`를 더하면 모든 로그인 화면의 카드 아래쪽에 그 글이 나온다. 문구에 `<a>` 같은 태그를 섞으면 글자 그대로 찍히므로, 링크를 만들고 싶으면 태그는 `footer.ftl`에 적는다. 여백이 없어 글이 카드의 왼쪽 끝에 붙는 것은 `saessak.css`에서 고친다.

```css
.saessak-help {
  padding: 0 2rem 1.5rem;
  text-align: center;
}
```

### 로그인 화면의 틀을 고치기

입력란 위에 공지를 넣으려면 `login.ftl`을 고쳐야 한다. 부모의 파일을 우리 테마로 복사해 고친다. 원본은 서버에 들어 있는 테마 JAR 안에 있고, 같은 JAR를 Maven 저장소에서 판마다 받을 수 있다.

```bash
curl -O https://repo1.maven.org/maven2/org/keycloak/keycloak-themes/26.8.4/keycloak-themes-26.8.4.jar
unzip -p keycloak-themes-26.8.4.jar theme/keycloak.v2/login/login.ftl > themes/saessak/login/login.ftl
```

공식 안내서의 예는 `base`의 파일을 복사하라고 하지만, 우리 부모는 `keycloak.v2`이므로 거기 것을 복사한다. `base`의 것을 넣어 보니 입력란이 테두리만 남은 맨 모습으로 나왔다.

복사한 파일의 뼈대는 이렇다. 길어서 군데군데 줄였다.

```html
<#import "template.ftl" as layout>
…
<@layout.registrationLayout …; section>
    <#if section = "header">
        ${msg("loginAccountTitle")}
    <#elseif section = "form">
        <p class="saessak-notice">${msg("saessakNotice")}</p>
        <div id="kc-form">
            … 입력란과 단추 …
        </div>
    <#elseif section = "socialProviders">
        … 소셜 로그인 단추 …
    </#if>
</@layout.registrationLayout>
```

새로 넣은 것은 `saessak-notice`가 든 한 줄이다. 이 줄을 왜 하필 거기에 넣었는지는 `section`을 알아야 보인다. 배경과 카드처럼 모든 화면이 함께 쓰는 바깥 틀은 `template.ftl`이 그린다. `template.ftl`은 카드를 그리다가 제목 자리에 오면 `section`에 `header`를 넣어 `login.ftl`을 부르고, 입력란 자리에 오면 `form`을 넣어 또 부른다. 같은 파일이 부를 때마다 다른 조각을 내놓는 셈이다. 그래서 공지를 어느 `section` 아래에 적느냐가 화면에서의 자리를 정한다.

템플릿을 고칠 때는 실습 서버에서 꼭 열어 본다. 없는 값을 `${realm.farmName}`처럼 적어 보았더니 로그인 화면이 통째로 500 오류가 됐다. 아무도 로그인할 수 없다는 뜻이다. 무엇이 틀렸는지는 서버 로그에 줄 번호와 함께 남는다.

```text
==> realm.farmName  [in template "login.ftl" at line 10, column 11]
```

### 복사한 날에 멈춘 화면

템플릿을 덮은 값은 나중에 치른다. 26.0을 쓰던 2년 전에 `login.ftl`을 복사해 둔 테마가 있다고 하자. 그사이 서버는 26.8로 올라왔고, 이제 [16장](/study/keycloak/16-mfa-passkey)대로 Passkey를 켰다. 26.0.8의 `login.ftl`을 가져와 실제로 해 보니 이렇게 됐다.

![템플릿을 덮지 않은 테마에는 패스키 단추가 있고 26.0의 login.ftl을 복사한 테마에는 없는 모습](/images/study-keycloak/19-old-template-light.png)
![템플릿을 덮지 않은 테마에는 패스키 단추가 있고 26.0의 login.ftl을 복사한 테마에는 없는 모습](/images/study-keycloak/19-old-template-dark.png)

왼쪽에 있는 "패스키로 로그인"이 오른쪽에는 없다. 두 Realm의 설정은 똑같고, 콘솔에도 Passkey가 켜져 있다고 나온다. 서버 로그에는 아무 말이 없다.

![Keycloak의 login.ftl은 26.3에서 Passkey를 얻지만 26.0에서 복사한 파일은 26.8까지 그대로인 모습](/images/study-keycloak/19-template-freeze-light.png)
![Keycloak의 login.ftl은 26.3에서 Passkey를 얻지만 26.0에서 복사한 파일은 26.8까지 그대로인 모습](/images/study-keycloak/19-template-freeze-dark.png)

이 단추는 26.3의 `login.ftl`에 처음 들어갔다. 템플릿을 덮지 않은 테마는 판이 오를 때마다 새 `login.ftl`을 따라간다. 복사본은 복사한 날에 멈춰 있다. 서버가 단추에 쓸 값을 넘겨주어도 그릴 자리가 파일에 없으니 조용히 빠진다. 차라리 오류가 나면 알아챌 텐데, 이런 빠짐은 누군가 "Passkey가 안 보인다"고 말해 줄 때까지 드러나지 않는다.

그러니 템플릿을 덮었다면 판을 올릴 때마다 원본에서 무엇이 달라졌는지 본다. 옛 판과 새 판의 JAR를 위의 명령으로 받아 두 원본을 견준다.

```bash
diff <(unzip -p keycloak-themes-26.0.8.jar theme/keycloak.v2/login/login.ftl) \
     <(unzip -p keycloak-themes-26.8.4.jar theme/keycloak.v2/login/login.ftl)
```

달라진 곳이 있으면 옛 복사본을 손보기보다 새 원본을 다시 복사해 우리가 더한 줄만 옮기는 편이 빠르다. 바깥 틀인 `template.ftl`까지 덮었다면 일이 훨씬 커진다. 로그인하는 길의 모든 화면이 그 파일을 거치기 때문이다. 26.0과 26.8의 `template.ftl`을 견줘 보니, 3절의 `Dark mode`를 끄는 스위치와 조직을 바꾸는 단추가 모두 그사이에 들어간 것이었다.

다음 판인 27에서는 덮지 않은 사람도 살펴야 한다. 화면의 모양을 맡은 PatternFly가 5에서 6으로 올라가면서, 직접 만든 로그인 테마가 깨진다고 [예고됐다](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes). 3절에서 쓴 `--pf-v5-` 변수에도 5라는 숫자가 들어 있으니 CSS만 바꾼 테마도 함께 고쳐야 할 것이다(추론). [30장](/study/keycloak/30-upgrade)의 준비 목록에 테마가 있는 까닭이다.

덮은 것이 적을수록 판을 올리는 날이 가볍다. 지금까지 본 길을 그날 할 일로 줄 세우면 이렇다.

| 덮은 것 | 판이 오를 때 할 일 |
|---|---|
| CSS, `footer.ftl` | 화면을 열어 눈으로 본다 |
| 문구 | 이름이 바뀐 문구가 있는지 본다 |
| `login.ftl` 같은 화면 하나 | 새 원본에서 다시 만든다 |
| `template.ftl` | 다시 만들고 모든 화면을 연다 |

아래로 갈수록 판을 올릴 때마다 되풀이할 일이 늘어난다. 새싹농장은 공지를 입력란 위에 두려던 생각을 접고 `footer.ftl`로 옮긴 다음, 복사해 둔 `login.ftl`을 지웠다. 눈에는 조금 덜 띄지만 2년 뒤까지 돌볼 파일이 하나 줄었다.

## 6. 메일

로그인 화면을 다 고쳐도 남는 자리가 있다. [7장](/study/keycloak/07-users-credentials)에서 비밀번호를 잊은 민지가 받은 메일이다. 아래 그림의 왼쪽이 기본 메일이다.

![글자만 있는 기본 비밀번호 재설정 메일과 새싹농장의 로고와 말투로 바꾼 메일](/images/study-keycloak/19-mail-light.png)
![글자만 있는 기본 비밀번호 재설정 메일과 새싹농장의 로고와 말투로 바꾼 메일](/images/study-keycloak/19-mail-dark.png)

"자격 증명 재설정 링크"는 민지에게 낯선 말이고, 생김새만 봐서는 누가 보냈는지도 알기 어렵다. 오른쪽처럼 바꾸려면 `email` 폴더에 파일을 넣는다. `email/theme.properties`에는 부모만 적는다. 메일의 기본 테마는 이름에 `v2`가 붙지 않은 `keycloak`이다.

```properties
parent=keycloak
```

글은 `email/messages/messages_ko.properties`에 적는다. 메일 하나에 문구가 셋씩 있다. 차례로 제목, 글자만 있는 본문, HTML 본문이다.

```properties
passwordResetSubject=새싹농장 비밀번호 다시 정하기
passwordResetBody={2} 비밀번호를 다시 정해 달라는 요청을 받았습니다. 아래 주소에서 새 비밀번호를 정해 주세요.\n\n{0}\n\n이 주소는 {3} 동안만 열립니다. 요청하신 적이 없다면 이 메일을 무시하셔도 됩니다. 비밀번호는 바뀌지 않습니다.
passwordResetBodyHtml=<p>{2} 비밀번호를 다시 정해 달라는 요청을 받았습니다.</p><p><a href="{0}">새 비밀번호 정하기</a></p><p>이 링크는 {3} 동안만 열립니다. 요청하신 적이 없다면 이 메일을 무시하셔도 됩니다. 비밀번호는 바뀌지 않습니다.</p>
```

`{0}`에는 링크, `{2}`에는 1절의 `Display name`, `{3}`에는 링크가 살아 있는 시간이 들어온다. 본문이 두 벌인 것은 HTML 메일을 보지 않는 사람을 위해서다. 한쪽만 고치면 그 사람에게는 옛 글이 간다.

모든 메일을 감싸는 틀은 `email/html/template.ftl`이다. 5절에서는 바깥 틀을 덮으면 일이 커진다고 했지만 메일의 틀은 사정이 다르다. 부모의 원본이 일곱 줄뿐이라 놓칠 것이 거의 없고, 이 파일 하나로 이메일 확인과 조직 초대까지 모든 메일의 모습이 바뀐다.

```html
<#macro emailLayout>
<html lang="${locale.language}" dir="${(ltr)?then('ltr','rtl')}">
<head>
<style>
  body { margin: 0; padding: 24px; background: #eaf3e6; font-family: sans-serif; }
  .card { max-width: 480px; margin: 0 auto; padding: 24px; background: #fff; border-top: 4px solid #2f7d4f; }
  .card a { color: #1f5d39; font-weight: bold; }
</style>
</head>
<body>
  <div class="card">
    <img src="${url.resourcesUrl}/img/logo.png" alt="새싹농장" height="40">
    <#nested>
  </div>
</body>
</html>
</#macro>
```

`<#nested>` 자리에 메일마다 다른 본문이 들어온다. 그림의 주소에는 `url.resourcesUrl`을 쓴다. `https://`부터 시작하는 전체 주소라서 메일함에서도 그림을 찾아올 수 있다. 로고를 SVG가 아니라 PNG로 둔 것은 지메일이 [얼마 전까지 SVG를 보여 주지 않았기](https://www.caniemail.com/features/image-svg/) 때문이다.

`Themes` 탭의 `Email theme`을 `saessak`으로 고른 다음에는 반드시 보내 보고 확인한다. 로그인 화면에서 "비밀번호를 잊으셨나요?"를 누르고 `http://localhost:8025`를 열면 된다. 이 링크가 없다면 7장처럼 `Realm settings`의 `Login` 탭에서 `Forgot password`를 켠다. 처음에는 제목을 `{2} 비밀번호 다시 정하기`라고 적었는데, 메일함에 `{2}`가 글자 그대로 찍혀 왔다. 비밀번호를 찾는 메일의 제목에는 값이 들어오지 않아서 이름을 직접 적어야 했다. 보내 보지 않았다면 민지가 먼저 발견했을 것이다.

## 7. 올리기

실습에서는 폴더를 그대로 이어 썼지만, 운영 서버에는 JAR 하나로 묶어 올린다. 어느 서버에 어떤 테마가 있는지 파일 하나로 알 수 있고, 서버가 여럿이어도 똑같은 것을 넣을 수 있다. 묶을 폴더는 이렇게 생겼다.

```text
saessak-theme/
├── META-INF/keycloak-themes.json
└── theme/
    └── saessak/      지금까지 만든 폴더
```

실습의 폴더 이름은 `themes`였지만 JAR 안에서는 `theme`이다. `keycloak-themes.json`에는 이 안에 어떤 테마가 있고 어느 종류를 갖췄는지 적는다.

```json
{
  "themes": [
    { "name": "saessak", "types": ["login", "email"] }
  ]
}
```

JAR는 이름만 다른 zip 파일이라 `zip`으로 묶어도 된다.

```bash
cd saessak-theme
zip -r ../saessak-theme.jar META-INF theme
```

이 파일을 서버의 `providers` 폴더에 넣고 다시 빌드한다. [23장](/study/keycloak/23-production-config) 5절의 Dockerfile이라면 `kc.sh build`보다 앞에 한 줄을 더한다.

```dockerfile
COPY --chown=keycloak:keycloak --chmod=644 saessak-theme.jar /opt/keycloak/providers/
```

JAR를 빠뜨리고 띄워도 로그인이 막히지는 않는다. 기본 화면으로 돌아가고 로그에 까닭이 남는다. 화면이 갑자기 도로 검어졌다면 이 줄부터 찾는다.

```text
ERROR [org.keycloak.theme.DefaultThemeManager] Failed to find LOGIN theme saessak, using built-in themes
```

템플릿은 서버 안에서 코드를 실행할 수 있다. 어디서 왔는지 모르는 테마는 넣지 않는다([공식 안내서](https://www.keycloak.org/ui-customization/themes)).

### 올렸는데 옛 색이 나온다

테마를 올린 다음 날, 초록을 조금 진하게 바꿔 달라는 부탁이 왔다. CSS의 색을 고치는 김에 제목도 다듬어 서버에 넣었는데, 화면은 어제 그대로였다. 운영 모드(`start`)로 띄운 서버에서 같은 일을 하며 무엇이 언제 바뀌는지 적어 보았다.

| 고친 다음 한 일 | 제목 | 단추 색 |
|---|---|---|
| 화면만 새로 고쳤다 | 옛것 | 옛것 |
| 서버를 다시 시작했다 | 새것 | 옛것 |
| 압축본을 지우고 다시 시작했다 | 새것 | 새것 |

개발 모드는 파일을 요청마다 다시 읽지만, 운영 모드는 한 번 읽은 것을 담아 둔다. 담아 두는 자리가 둘이라서 결과가 이렇게 갈렸다. 문구와 템플릿은 서버의 메모리에 있어서 다시 시작하면 사라진다. CSS와 그림은 압축해서 서버의 `data/tmp/kc-gzip-cache` 폴더에 두는데, 이 폴더는 다시 시작해도 남는다. 셋째 줄에서 지운 압축본이 이것이다. 컨테이너를 새로 만들어 올리면 폴더도 새로 생기므로 이 걱정은 없다.

그래도 민지에게는 옛 색이 보일 수 있다. 담아 두는 자리가 하나 더 있기 때문이다. 민지의 브라우저다. CSS를 내줄 때의 응답을 보면 까닭이 나온다.

```http
GET /resources/w7ynj/login/saessak/css/saessak.css HTTP/1.1
```

```http
HTTP/1.1 200 OK
Cache-Control: max-age=2592000
Content-Type: text/css
```

2592000초, 곧 30일 동안은 다시 묻지 말고 갖고 있는 것을 쓰라는 말이다. 주소 가운데의 `w7ynj`는 Keycloak의 판이 바뀔 때 달라지는 꼬리표라서, 테마만 고쳐 올려서는 그대로다. 주소가 같으니 브라우저는 새 CSS가 나온 줄 모른다.

그래서 CSS를 고쳐 올릴 때는 파일 이름을 함께 바꾼다. `saessak.css`를 `saessak-2.css`로 바꾸고 `theme.properties`의 `styles`도 맞춘다. 로그인 화면의 HTML은 브라우저가 담아 두지 않으므로, 다음에 열 때 새 이름을 보고 곧바로 새 파일을 받아 간다. 실습에서도 이름을 바꾸자, 압축본을 지우지 않았는데도 새 색이 나왔다. 이름 하나를 바꾸는 것으로 서버의 압축본과 브라우저를 한꺼번에 지나간 것이다.

::: tip 핵심 정리
- 콘솔 설정, CSS, 문구, 템플릿의 순서로 해 본다. 뒤로 갈수록 판이 오를 때 손이 많이 간다.
- 테마는 없는 파일을 부모에게서 빌린다. `parent=keycloak.v2`와 CSS 하나로 시작하고, `styles`에는 부모의 `css/styles.css`도 함께 적는다.
- 어두운 화면의 색을 따로 정하거나 `Dark mode`를 끈다.
- 문구 파일에는 바꿀 줄만 적는다. 같은 글을 쓰는 문구가 여럿이면 함께 고친다. 메일은 보내 보고 확인한다.
- 복사한 템플릿은 복사한 날에 멈춘다. 새 기능의 단추가 오류도 없이 빠지므로, 판을 올릴 때마다 새 원본과 견준다.
- 운영 서버에 올린 CSS는 서버와 브라우저에 남는다. 고칠 때마다 파일 이름을 바꾼다.
:::

::: details 확인 문제
1. 디자이너가 시안을 보냈다. 바뀐 것은 배경색과 단추 색, "로그인" 단추의 글, 카드 아래의 문의 메일, 그리고 비밀번호 칸 바로 위의 안내 그림이다. 저마다 어디를 고치겠는가? 판을 올릴 때 가장 손이 가는 것은 무엇이고, 그것을 줄이려면 디자이너에게 무엇을 물어보겠는가?
2. 새 테마를 담은 이미지로 운영 서버를 모두 바꿨다. 소라에게는 새 색이 보이는데, 어제 로그인했던 민지에게는 옛 색이 보인다. 서버를 다시 시작하면 나아지겠는가?
3. 서버를 26.7에서 26.8로 올린 뒤 구글과 카카오 단추만 모양이 이상해졌다. 로그에는 오류가 없다. 어디부터 보겠는가?

**답 가이드**
1. 색은 CSS, 단추의 글은 문구 파일의 `doLogIn`, 문의 메일은 `footer.ftl`이다. 비밀번호 칸 위의 그림만 `login.ftl`을 복사해야 하고, 판을 올릴 때마다 새 원본에서 다시 만들어야 한다. 그림을 카드 위나 아래로 옮겨도 되는지 물어본다. 된다면 CSS나 `footer.ftl`로 끝난다.
2. 나아지지 않는다. 컨테이너를 새로 만들었으니 서버에는 새 CSS가 있고, 소라의 화면이 그 증거다. 옛것은 민지의 브라우저에 있고 길게는 30일 동안 남는다. CSS 파일의 이름을 바꿔 다시 올린다.
3. 우리 테마가 그 단추를 덮었는지 본다. `social-providers.ftl`이 있거나 단추의 아이콘을 짚는 CSS가 있으면 원인일 가능성이 크다. 26.8에서 이 단추들을 [새로 그렸다](https://www.keycloak.org/docs/latest/upgrading/index.html#migrating-to-26-8-0). 덮은 파일을 새 원본과 견줘 다시 만들거나, 꼭 필요하지 않다면 지운다.
:::

## 다음 챕터

화면은 파일을 갈아 끼우는 것으로 바꿀 수 있었다. [20장](/study/keycloak/20-spi)에서는 Keycloak이 하는 일 자체에 우리 코드를 끼워 넣는다.
