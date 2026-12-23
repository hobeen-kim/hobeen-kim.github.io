---
title: "웹 서버 보안 설정과 로그"
description: "설치한 그대로의 Apache에 바깥에서 말을 걸어 새는 것을 찾고 고친다. nginx, IIS, Tomcat, php.ini를 같은 눈으로 읽고, 접근 로그에서 진짜 주소를 가려낸다."
date: 2026-12-22
tags: [정보보안기사, 어플리케이션 보안, Apache, nginx, IIS, Tomcat, 접근 로그]
prev: /study/infosec-engineer/69-http-tls
next: /study/infosec-engineer/71-injection
---

# 웹 서버 보안 설정과 로그

::: info 학습 목표
- 웹 서버와 WAS가 나눠 맡는 일을 설명하고, 서버에서 도는 코드와 브라우저에서 도는 코드를 구분할 수 있다.
- `httpd.conf`에서 위험한 줄을 찾아 고치고, 같은 일을 하는 nginx, IIS, Tomcat의 설정을 고를 수 있다.
- `php.ini`와 업로드 폴더의 `.htaccess`를 읽고, 올린 파일이 실행되지 않게 고칠 수 있다.
- 접근 로그 한 줄을 칸마다 읽고, 프록시 뒤의 로그에서 믿을 수 있는 주소를 가려낼 수 있다.
- robots.txt로 할 수 있는 일과 없는 일을 구분하고, 드러난 관리자 페이지를 막는 설정을 쓸 수 있다.
:::

1장의 사건을 수습한 소라는 `web`을 처음부터 다시 점검하기로 했다. 주문 사이트는 탈 없이 돌고 있다. 그런데 사무실 밖에서 손님의 자리에 앉아 몇 가지를 물어보니, 서버가 하지 않아도 될 대답까지 했다.

```text
$ curl -sI http://www.saessak.example/ | grep Server
Server: Apache/2.4.62 (Rocky Linux)

$ curl -s -X TRACE -H 'Cookie: JSESSIONID=5F2A9C' http://www.saessak.example/
TRACE / HTTP/1.1
Host: www.saessak.example
User-Agent: curl/8.24.0
Accept: */*
Cookie: JSESSIONID=5F2A9C
```

첫 대답에는 프로그램의 이름과 판 번호, 운영체제까지 들어 있다. 둘째는 [69장](/study/infosec-engineer/69-http-tls)에서 본 TRACE 메서드로 물은 것인데, 보낸 쿠키가 고스란히 되돌아왔다. 마지막으로 사진을 모아 둔 `photo` 폴더를 브라우저로 열자 이런 화면이 나왔다.

```text
Index of /photo

Name                  Last modified      Size
Parent Directory                           -
lettuce.jpg           2026-12-18 09:13    60K
members-1221.xlsx     2026-12-21 10:40   715K
tomato.jpg            2026-12-18 09:12    47K
```

누군가 잠깐 올려 둔 회원 명단이 사진 사이에 끼어 있다. 소라가 무엇을 잘못 건드린 것은 아니다. Apache를 설치할 때 딸려 온 설정을 그대로 두었을 뿐이다. 그래서 이 세 대답이 설정의 어느 줄에서 나왔는지부터 찾아 고치고, 같은 눈으로 nginx, IIS, Tomcat, PHP의 설정을 읽는다. 그다음에는 이렇게 묻고 다닌 사람이 로그에 어떤 자국을 남기는지 본다.

살펴본 실기 서른두 회차에서 이 장의 내용으로 스무 문항이 나왔고, 그 가운데 일곱은 설정 파일이나 로그를 주고 읽거나 고치게 한 실무형이다. Apache의 설정과 출력은 실습 서버(록키 리눅스 9, Apache 2.4.62)에서 돌려 본 것이고, nginx와 IIS, Tomcat, PHP의 설정은 공식 문서를 따라 적었다.

## 1. 웹 서버와 WAS

민지의 브라우저가 주문 사이트에서 받아 오는 것은 두 종류다. 로고 그림이나 화면의 모양을 정한 CSS는 누가 열어도 똑같으므로, 디스크에 있는 파일을 그대로 보내면 된다. 주문 목록은 그럴 수 없다. 민지가 열면 민지의 주문이, 다른 농장주가 열면 그 사람의 주문이 나와야 하니 요청이 올 때마다 데이터베이스(DB)를 뒤져 화면을 새로 만든다. 앞의 것을 정적 콘텐츠, 뒤의 것을 동적 콘텐츠라고 부른다.

파일을 꺼내 보내는 일과 프로그램을 돌려 화면을 만드는 일은 성격이 달라서 맡는 프로그램도 따로 둔다. 파일을 내보내는 쪽이 **웹 서버**(web server)이고, 화면을 만드는 쪽이 **WAS**(Web Application Server, 웹 애플리케이션 서버)다. Apache, nginx, IIS가 웹 서버이고 Tomcat, WebLogic, JEUS가 WAS다.

![web 서버에서 Apache가 요청을 먼저 받아 파일은 꺼내 주고 주문 요청은 Tomcat과 db로 넘기는 그림](/images/study-infosec-engineer/70-web-was-light.png)
![web 서버에서 Apache가 요청을 먼저 받아 파일은 꺼내 주고 주문 요청은 Tomcat과 db로 넘기는 그림](/images/study-infosec-engineer/70-web-was-dark.png)

요청은 모두 웹 서버가 먼저 받는다. 1번처럼 파일을 달라는 요청이면 그 자리에서 꺼내 주고, 2번처럼 주문 목록을 달라는 요청이면 뒤의 WAS에 넘긴다. WAS가 `db`에서 주문을 읽어 만든 화면은 다시 웹 서버를 거쳐 돌아간다.

그림에서 Tomcat의 주소가 127.0.0.1인 것을 눈여겨보자. 그 서버 안에서만 통하는 주소라서, 바깥에서는 Tomcat에 바로 말을 걸 수 없다. 이렇게 앞에 하나를 세워 두면 암호화도 접근 제한도 로그도 그 한 곳에서 챙기면 된다. 대신 뒤에 있는 서버는 손님의 주소를 직접 보지 못하게 되는데, 이 문제는 5절에서 푼다.

### 어디에서 도는 코드인가

화면을 만드는 코드도 도는 곳이 둘로 갈린다. JSP, PHP, ASP로 쓴 코드는 서버에서 돌고, 브라우저는 그 결과로 나온 HTML, 곧 화면을 적은 글만 받는다. 그래서 브라우저의 소스 보기로는 PHP 코드가 한 줄도 보이지 않는다. HTML과 CSS, 그리고 HTML에 실려 온 자바스크립트는 브라우저가 받아서 처리한다.

여기서 보안의 규칙 둘이 나온다. 브라우저로 간 코드는 사용자가 읽고 고칠 수 있으므로, 자바스크립트로 한 검사는 서버에서 다시 해야 한다. 거꾸로 서버에서 도는 코드는 서버의 권한으로 일하므로, 남이 만든 코드가 서버에 올라오지 못하게 해야 한다. 업로드 폴더에 놓인 파일이 그림이면 웹 서버는 그대로 내보내고 말지만, 확장자가 `.php`면 실행한다. 4절에서 이 실행을 막는다.

## 2. Apache와 nginx 설정

Apache의 설정은 `/etc/httpd/conf/httpd.conf`에 있다. 데비안 계열에서는 `/etc/apache2/apache2.conf`다. 배포된 파일에서 주석을 걷어 내고 지금 볼 줄만 추렸다.

```apache
User apache
Group apache
DocumentRoot "/var/www/html"
<Directory />
    AllowOverride none
    Require all denied
</Directory>
<Directory "/var/www/html">
    Options Indexes FollowSymLinks
    AllowOverride None
    Require all granted
</Directory>

ErrorLog "logs/error_log"
CustomLog "logs/access_log" combined
```

줄 맨 앞의 낱말을 지시자(directive)라고 부른다. `User`와 `Group`은 요청을 처리하는 프로세스가 쓸 계정이다. Apache는 80번 포트를 열려고 root로 시작하지만, 손님의 요청은 권한이 거의 없는 `apache` 계정으로 처리한다. 그래야 웹 서버가 뚫려도 공격자가 얻는 것이 root가 아니다.

`DocumentRoot`는 웹 주소의 `/`에 해당하는 폴더다. 이어지는 `<Directory />`는 파일 시스템 전체를 `Require all denied`로 닫고, 그다음 블록이 `/var/www/html`만 다시 연다. [2장](/study/infosec-engineer/02-attacks-and-controls)의 안전한 기본값, 곧 모두 닫고 필요한 곳만 여는 방식이다. 여기까지는 나무랄 데가 없다.

### 세 대답이 나온 줄

탈은 `Options` 한 줄에 있다. 이 지시자는 그 폴더에서 켤 기능을 고른다.

`Indexes`가 켜져 있으면, 폴더를 열었는데 첫 화면으로 쓸 파일이 없을 때 파일 목록을 만들어 보여 준다. 첫 화면의 이름은 `DirectoryIndex`가 정하고 보통 `index.html`이다. `photo` 폴더에는 이 파일이 없었다. 이렇게 목록이 드러나는 약점을 **디렉터리 인덱싱**(directory indexing)이라 하고, 디렉터리 리스팅이라고도 부른다. 점검할 때는 응답의 상태 코드가 200이고 화면이 `Index of`로 시작하는 것을 근거로 든다. 주소에 `../`를 넣어 다른 폴더의 파일을 꺼내는 경로 조작과 헷갈리기 쉬운데, 그것은 [72장](/study/infosec-engineer/72-web-attacks)에서 따로 본다.

`FollowSymLinks`는 심볼릭 링크를 따라간다. 시험 삼아 `photo` 폴더에 `/etc/passwd`를 가리키는 링크를 하나 두고 바깥에서 열었더니 계정 목록이 그대로 나왔다. `/etc`는 `<Directory />`가 닫아 둔 곳인데도 그랬다. Apache는 링크가 놓인 자리로 규칙을 고르고, 링크가 가리키는 자리의 규칙은 보지 않는다. 웹 폴더 안의 것만 내보낸다는 약속이 링크 하나로 깨진 것이다.

나머지 두 대답은 오히려 적지 않아서 나왔다. 서버의 이름과 판을 얼마나 알려 줄지는 `ServerTokens`가, TRACE를 받을지는 `TraceEnable`이 정하는데, 적지 않으면 [다 알려 주고(Full) 받아 주는(on) 쪽](https://httpd.apache.org/docs/2.4/mod/core.html)이 기본값이다. TRACE는 받은 요청을 그대로 되돌려 주는 점검용 메서드다. 스크립트가 읽지 못하게 막아 둔 쿠키도 응답의 본문에 실려 나오므로, 예전에는 이것으로 쿠키를 훔치는 공격이 있었다. 요즘 브라우저는 스크립트가 TRACE를 보내지 못하게 하지만, 쓰지 않는 메서드를 열어 둘 까닭은 없다.

어떤 메서드가 열려 있는지는 OPTIONS로 물으면 된다. 이 서버는 응답의 `Allow` 칸에 `GET,POST,OPTIONS,HEAD,TRACE`라고 답했다.

### 고친 설정

소라는 네 줄을 새로 적고 `/var/www/html` 블록을 고쳤다.

```apache
ServerTokens Prod
ServerSignature Off
TraceEnable off
LimitRequestBody 5242880

<Directory "/var/www/html">
    Options -Indexes -FollowSymLinks
    AllowOverride None
    <Limit GET POST>
        Require all granted
    </Limit>
    <LimitExcept GET POST>
        Require all denied
    </LimitExcept>
</Directory>
```

`ServerTokens Prod`는 응답에서 판 번호를 빼고, `ServerSignature Off`는 오류 화면 아래에 붙는 서버 정보를 뺀다. `ServerTokens`와 `TraceEnable`은 `<Directory>` 안에 적으면 문법 오류가 나므로 밖에 적는다. `LimitRequestBody`는 요청에 실을 수 있는 본문의 크기를 바이트로 정한다. 5242880은 5MB이고, 큰 파일을 잇달아 보내 디스크를 채우는 일을 막는다. `<Limit>`은 적은 메서드에, `<LimitExcept>`는 적지 않은 메서드에 규칙을 건다. GET을 적으면 머리글만 달라는 HEAD도 함께 들어간다.

바깥에서 같은 것을 다시 물어, 고치기 전과 견줘 보았다.

| 바깥에서 물은 것 | 고치기 전 | 고친 뒤 |
|---|---|---|
| `photo` 폴더 | 200, 파일 목록 | 403 |
| `/etc/passwd`로 가는 링크 | 200, 계정 목록 | 403 |
| TRACE | 200, 요청이 되돌아옴 | 405 |
| OPTIONS | 200, 메서드 목록 | 403 |
| 6MB를 실은 POST | 200 | 413 |
| `Server` 칸 | 판 번호와 운영체제 | `Apache` |
| `photo/tomato.jpg` | 200 | 200 |

`Prod`로 해도 `Apache`라는 이름은 남는다. 그보다 눈여겨볼 것은 마지막 줄이다. 목록은 사라졌지만 파일의 이름을 아는 사람은 여전히 연다. 목록을 끄는 것은 이름을 감출 뿐 파일을 지키지 않는다. 회원 명단은 웹 폴더에서 치워야 끝난다.

고칠 때 걸리기 쉬운 곳이 셋 있다. 첫째, `Options Indexes -FollowSymLinks`처럼 부호가 있는 것과 없는 것을 섞으면 문법 오류가 난다. 붙이려면 모두 붙인다. 둘째, TRACE는 `<Limit TRACE>`로 막을 수 없다. 역시 오류가 나면서 `TraceEnable`을 보라고 알려 준다. 이 둘은 설정을 고친 뒤 `httpd -t`로 문법을 확인하면 잡힌다.

셋째는 오류도 나지 않아 더 위험하다. `<LimitExcept>` 블록만 더하고 바깥에 있던 `Require all granted`를 그대로 두었더니, 막았다고 여긴 OPTIONS가 200으로 통과했다. 나란히 놓인 `Require`는 하나만 맞아도 들여보내기 때문이다. 위의 설정이 허용하는 줄까지 `<Limit>` 안으로 옮긴 까닭이 이것이다.

설정을 읽는 문제에는 연결의 시간을 정하는 지시자도 나온다. `Timeout`은 요청과 응답을 기다려 주는 시간으로 기본값이 60초이고, `KeepAliveTimeout`은 한 요청을 마친 연결을 다음 요청을 위해 열어 두는 시간으로 5초다. `MaxKeepAliveRequests`는 한 연결로 처리할 요청의 수이고 100이 기본이다. 요청을 일부러 느리게 보내 연결을 다 차지하는 공격([57장](/study/infosec-engineer/57-ddos))을 받을 때 이 값들을 손본다. `ErrorDocument 404 /error/404.html`은 오류 화면을 우리 것으로 바꿔 서버의 정보가 새지 않게 한다.

::: warning 교재와 지금이 다른 것
Apache 2.2까지는 접근 제한을 `Order`, `Allow`, `Deny`로 적었다. 2.4(2012년)부터는 `Require`로 바뀌었고, 옛 문법은 호환 모듈이 있을 때만 듣는다. 그래도 읽을 줄은 알아야 한다.

```apache
Order deny,allow
Deny from all
Allow from 192.168.30.0/24
```

`Order`에서 뒤에 적힌 쪽이 이긴다. 두 규칙에 모두 걸리는 사무실 주소는 뒤에 적힌 allow를 따라 통과한다. 둘 다 걸리지 않는 주소도 뒤에 적힌 쪽을 따른다. 지금 문법으로는 `Require ip 192.168.30.0/24` 한 줄이다. 시험에서 설정을 새로 쓰라고 하면 `Require`로, 옛 설정을 읽으라고 하면 이 규칙으로 답한다.
:::

### nginx에서는

nginx의 설정 파일은 `/etc/nginx/nginx.conf`다. 블록의 모양은 달라도 막을 것은 같으므로, 지금까지 고친 것만 옮겨 적어 본다.

```nginx
server {
    server_tokens off;
    autoindex off;
    disable_symlinks on;
    client_max_body_size 5m;
    location / {
        limit_except GET POST { deny all; }
    }
    location /manage/ {
        allow 192.168.30.0/24;
        deny all;
    }
}
```

`location`은 주소의 앞부분으로 규칙을 나눈다. 둘째 블록은 1장의 사건 뒤에 사무실에서만 열리게 한 주문 관리 화면이다. 그 안의 `allow`와 `deny`는 위에서부터 견줘 처음 맞는 줄을 따르므로, 사무실만 열고 나머지를 닫으려면 이 차례로 적는다. 파일 목록은 적지 않아도 꺼져 있지만, 판 번호를 알려 주는 [`server_tokens`](https://nginx.org/en/docs/http/ngx_http_core_module.html)는 켜져 있는 것이 기본이라 직접 꺼야 한다.

이름은 달라도 하는 일은 하나씩 짝이 맞는다.

| 하는 일 | Apache | nginx |
|---|---|---|
| 파일 목록 끄기 | `Options -Indexes` | `autoindex off` |
| 링크 따라가지 않기 | `Options -FollowSymLinks` | `disable_symlinks on` |
| 판 번호 감추기 | `ServerTokens Prod` | `server_tokens off` |
| 본문의 크기 제한 | `LimitRequestBody` | `client_max_body_size` |
| 메서드 제한 | `<LimitExcept>` | `limit_except` |
| 주소로 막기 | `Require ip` | `allow`, `deny` |
| 오류 화면 바꾸기 | `ErrorDocument` | `error_page` |

본문의 크기는 적지 않으면 Apache가 1GB, nginx가 1MB까지 받고, 넘으면 둘 다 413으로 답한다. nginx에는 4절에서 볼 `.htaccess`가 없다.

## 3. IIS와 Tomcat 설정

### IIS

윈도우의 웹 서버인 IIS(Internet Information Services)는 설정을 XML로 적는다. 사이트의 폴더에 `web.config`를 두면 그 사이트에만 적용된다.

```xml
<configuration>
  <system.webServer>
    <directoryBrowse enabled="false" />
    <security>
      <requestFiltering removeServerHeader="true">
        <requestLimits maxAllowedContentLength="5242880" />
        <verbs allowUnlisted="false">
          <add verb="GET" allowed="true" />
          <add verb="HEAD" allowed="true" />
          <add verb="POST" allowed="true" />
        </verbs>
      </requestFiltering>
    </security>
  </system.webServer>
</configuration>
```

이름만 다를 뿐 2절에서 본 것들이다. `directoryBrowse`가 파일 목록이고 [기본값이 꺼짐](https://learn.microsoft.com/en-us/iis/configuration/system.webserver/directorybrowse)이다. `maxAllowedContentLength`는 본문의 크기로, 적지 않으면 30,000,000바이트까지 받는다. `verbs`는 여기 적은 메서드만 통과시킨다. `removeServerHeader`는 응답에서 `Server` 칸을 통째로 뺀다. 이름을 남기는 Apache의 `Prod`보다 한 걸음 더 나간 셈이다.

`removeServerHeader`는 [윈도우 서버 1709판](https://learn.microsoft.com/en-us/iis/configuration/system.webserver/security/requestfiltering/)부터 듣는다. 그보다 앞선 서버에서는 URL Rewrite 모듈의 [아웃바운드 규칙](https://learn.microsoft.com/en-us/iis/extensions/url-rewrite-module/modifying-http-response-headers)을 쓴다. 바깥으로 나가는 응답을 고치는 규칙으로, `RESPONSE_SERVER`라는 이름의 값을 빈 글자로 바꾸면 `Server` 칸이 사라진다.

IIS에서 하나 더 볼 것은 스크립트 매핑이다. 확장자와 그것을 처리할 프로그램을 짝지은 표인데, 옛 IIS에는 아무도 쓰지 않는 짝이 잔뜩 남아 있었고 그 프로그램들의 버그가 서버를 뚫는 길이 됐다. 지금의 IIS는 이 표를 처리기 매핑이라고 부른다. `.htr`, `.idc`, `.printer`, `.ida`, `.idq`, `.shtml` 같은 짝이 있으면 거기서 지운다. ASP에서 상위 폴더를 뜻하는 `..`를 쓰지 못하게 하는 값은 `enableParentPaths="false"`다.

### Tomcat

Tomcat의 설정은 `conf` 폴더의 세 파일로 나뉜다. `server.xml`은 서버 전체를, `web.xml`은 모든 앱의 기본값을, `tomcat-users.xml`은 관리 화면에 들어올 계정을 적는다. 여러 곳에 흩어진 줄 가운데 점검할 것만 모았다.

```xml
<!-- server.xml -->
<Server port="-1" shutdown="SHUTDOWN">
<Connector address="127.0.0.1" port="8080" protocol="HTTP/1.1" />
<Valve className="org.apache.catalina.valves.ErrorReportValve"
       showReport="false" showServerInfo="false" />

<!-- web.xml의 기본 서블릿 -->
<init-param><param-name>listings</param-name><param-value>false</param-value></init-param>
<init-param><param-name>readonly</param-name><param-value>true</param-value></init-param>
```

첫 줄의 `port`는 종료 명령을 받는 포트다. -1로 두면 닫힌다. 둘째 줄은 1절의 그림처럼 같은 서버 안에서만 부를 수 있게 한다. 셋째 줄은 오류 화면에 코드의 위치와 판 번호가 찍히지 않게 하는데, 적지 않으면 둘 다 보인다.

`listings`와 `readonly`는 처음부터 이 값이므로 누가 바꿔 놓지 않았는지 본다. `listings`가 true면 파일 목록이 보인다. `readonly`는 더 위험하다. [false로 바꾸면](https://tomcat.apache.org/tomcat-11.0-doc/security-howto.html) 아무나 PUT으로 파일을 올리고 DELETE로 지울 수 있다.

Tomcat에는 브라우저에서 앱을 올리고 내리는 관리 화면인 Manager가 딸려 있다. 여기에 들어온 사람은 자기 프로그램을 서버에 올려 돌릴 수 있어서, 공격자가 먼저 찾는 곳이다. 처음 설치하면 들어올 수 있는 계정이 하나도 없고, 화면도 그 서버 안에서만 열린다. 그러니 바깥에서 Manager가 열린다면 누군가 계정을 만들고 주소 제한을 푼 것이다. 꼭 써야 하면 강한 비밀번호를 정하고, `RemoteCIDRValve`의 `allow`에 사무실의 주소만 적는다. 계정이 든 `tomcat-users.xml`은 권한을 600 이하로 둔다.

8009번 포트의 AJP는 웹 서버와 Tomcat을 잇는 옛 프로토콜이다. 암호화하지 않으므로 쓰지 않으면 `server.xml`에서 지우고, 쓰더라도 믿는 망 안에서만 열어 둔다. IIS든 Tomcat이든 점검할 것은 같고 고칠 값의 이름만 다르다.

| 점검할 것 | IIS | Tomcat |
|---|---|---|
| 파일 목록 | `directoryBrowse` | `listings` |
| 판 번호 감추기 | `removeServerHeader` | `showServerInfo` |
| 파일을 바꾸는 메서드 | `verbs` | `readonly` |
| 본문의 크기 | `maxAllowedContentLength` | `maxPostSize` |
| 관리 화면 | 접속할 주소 제한 | Manager의 `allow` |

## 4. php.ini와 업로드 디렉터리

고객이 밭 사진을 올리는 게시판은 PHP로 만들었다. PHP로 짠 프로그램이 어디까지 할 수 있는지는 `php.ini`가 정한다.

```ini
display_errors = Off
log_errors = On
expose_php = Off
allow_url_fopen = Off
allow_url_include = Off
disable_functions = exec,system,passthru,shell_exec,popen,proc_open
open_basedir = /var/www/html:/var/lib/php/session
session.cookie_httponly = On
session.use_strict_mode = On
```

처음 세 줄은 말수를 줄인다. `display_errors`가 켜져 있으면 오류가 난 파일의 경로나 SQL이 손님의 화면에 찍히므로, 끄고 로그에만 남긴다. `expose_php`는 응답에 `X-Powered-By: PHP/8.4` 같은 칸을 붙인다. 운영 서버에 쓰라고 배포하는 [설정 파일](https://github.com/php/php-src/blob/PHP-8.6/php.ini-production)에서도 켜져 있어 직접 꺼야 한다.

다음 두 줄은 바깥의 것을 끌어들이지 못하게 한다. `allow_url_fopen`은 `http://`로 시작하는 주소를 파일처럼 여는 기능이고, `allow_url_include`는 그렇게 가져온 것을 코드로 실행하는 기능이다. 뒤의 것이 켜져 있으면 [71장](/study/infosec-engineer/71-injection)의 원격 파일 포함 공격이 통한다.

`disable_functions`는 운영체제의 명령을 실행하는 함수를 못 쓰게 하고, `open_basedir`는 PHP가 열 수 있는 폴더를 좁힌다. 다만 PHP의 설명서는 `open_basedir`를 [보조 그물](https://www.php.net/manual/en/ini.core.php)로만 여기라고 한다. 마지막 두 줄은 세션을 훔치거나 남이 정한 세션을 쓰게 하는 공격을 막는 값으로, 72장에서 다시 만난다.

교재와 옛 점검표에는 `register_globals`와 `safe_mode`, `magic_quotes_gpc`도 나온다. 모두 PHP 5.4(2012년)에서 없어졌으니, 이름을 보면 옛 설정이라고 읽으면 된다.

### 올린 파일이 실행되지 않게

사진만 올리라고 만든 폴더에 누군가 `.php` 파일을 올리고 그 주소를 열면, 서버는 1절에서 본 대로 그것을 실행한다. 그래서 업로드 폴더에서는 실행을 꺼 둔다. 실기에서 두 번 물은 모양은 그 폴더에 둔 `.htaccess`다. `.htaccess`는 폴더마다 하나씩 둘 수 있는 작은 설정 파일로, `httpd.conf`를 고칠 권한이 없는 사람이 자기 폴더의 설정만 바꿀 때 쓴다.

```apache
<FilesMatch "\.(php|phtml|jsp|cgi)$">
    Require all denied
</FilesMatch>
AddType text/plain .php .phtml .jsp
```

`<FilesMatch>`는 이름이 이 모양으로 끝나는 파일에만 규칙을 건다. 그런 파일은 누가 열어도 403으로 거절한다. `AddType`은 그 확장자를 실행할 것이 아니라 보통 글로 다루라는 뜻으로 넣은 줄이다. 옛 시험의 설정에는 거부하는 줄이 `Order allow,deny`와 `Deny from all`로 적혀 있다.

그런데 이 파일을 두었다고 안심하기는 이르다. 실습 서버에서 `.php`로 끝나는 파일이 실행되게 해 놓고, 막는 방법을 바꿔 가며 업로드 폴더의 `a.php`를 바깥에서 열어 보았다.

| 막은 방법 | `a.php`를 열면 |
|---|---|
| `.htaccess`에서 거부, `AllowOverride None` | 실행된다 |
| `.htaccess`에서 거부, `AllowOverride AuthConfig` | 403 |
| `.htaccess`에 `AddType`만, `AllowOverride FileInfo` | 실행된다 |
| `httpd.conf`에서 거부 | 403 |

첫 줄에서는 서버가 `.htaccess`를 읽지도 않았다. `AllowOverride`는 `.htaccess`로 바꿀 수 있는 것의 범위인데, 배포된 값이 `None`이다. `Require`를 쓰게 하려면 `AuthConfig`를, `AddType`을 쓰게 하려면 `FileInfo`를 허락해야 한다. 셋째 줄에서는 읽고도 막지 못했다. `AddType`은 파일의 종류를 바꿀 뿐이라, `SetHandler`나 `AddHandler`로 이어 둔 실행은 그대로 남는다. PHP의 [설치 안내](https://www.php.net/manual/en/install.unix.apache2.php)가 권하는 것이 바로 그 `SetHandler`이므로, 믿을 것은 거부하는 줄이다.

적는 자리도 `httpd.conf`가 낫다. 주 설정을 고칠 수 있으면 거기에 적으라는 것이 Apache의 [공식 안내](https://httpd.apache.org/docs/2.4/howto/htaccess.html)이고, 업로드 폴더에는 까닭이 하나 더 있다. 남이 파일을 넣는 곳이라, 공격자가 허용하는 규칙을 적은 `.htaccess`를 올려 버릴 수 있다. 실습 서버에서 그렇게 해 보니 `httpd.conf`의 거부까지 뒤집혔다. 그래서 `AllowOverride None`과 함께 적는다.

```apache
<Directory "/var/www/html/upload">
    AllowOverride None
    <FilesMatch "(?i)\.(php|phtml|jsp|cgi)$">
        Require all denied
    </FilesMatch>
</Directory>
```

`(?i)`는 대문자와 소문자를 가리지 말라는 표시다. 이것이 없을 때는 `b.PHP`가 거부를 빠져나가 실행됐다. 올린 파일을 아예 웹 폴더 밖에 두면 이런 걱정이 줄어드는데, 그렇게 하는 코드는 72장에서 쓴다.

### robots.txt는 부탁일 뿐이다

검색 엔진은 로봇을 보내 사이트의 쪽을 모아 간다. 무엇을 가져가고 무엇은 두라고 알려 주는 파일이 `robots.txt`이고, 언제나 사이트의 맨 위에 둔다.

```text
User-agent: *
Disallow: /cart/
Disallow: /manage/
Allow: /
```

`User-agent`에는 누구에게 하는 말인지를 적는다. `*`는 모든 로봇이다. `Disallow`는 가져가지 말라는 경로, `Allow`는 가져가도 되는 경로다. `/manage/`는 `Disallow: /manage/`와 `Allow: /`에 모두 맞지만, 더 길게 맞는 줄을 따르므로 가져가지 않는다. `Disallow: /`라고만 적으면 사이트 전체를 두고 가라는 말이고, `Disallow:` 뒤를 비우면 막는 것이 없다는 말이다.

이 파일은 부탁이지 자물쇠가 아니다. 착한 로봇은 따르지만, 따르지 않아도 막히지 않는다. [표준](https://www.rfc-editor.org/rfc/rfc9309.html)도 접근을 허락하고 막는 수단이 아니라고 못 박았다. 게다가 누구나 열어 볼 수 있다. 위의 파일은 검색 결과에서 `/manage/`를 빼려다가, 주문 관리 화면이 거기 있다고 공격자에게 알려 준 꼴이다. 감추고 싶은 주소는 여기에 적지 말고 들어오지 못하게 막는다. 그 설정은 6절에 있다.

## 5. 접근 로그 읽기

[35장](/study/infosec-engineer/35-logs)에서 서버의 로그를 읽었듯이, 웹 서버도 저만의 로그를 남긴다. Apache는 이것을 둘로 나눈다. 요청이 하나 올 때마다 한 줄씩 적는 접근 로그(`access_log`)와, 탈이 났을 때 까닭을 적는 오류 로그(`error_log`)다. 록키 리눅스에서는 `/var/log/httpd`에, 데비안 계열에서는 `/var/log/apache2`에 있다.

접근 로그의 모양은 `LogFormat`으로 정하고 이름을 붙여 둔다. 배포된 설정에는 `common`과 `combined`의 두 벌이 있고, 2절의 `CustomLog` 줄이 `combined`를 골랐다.

```apache
LogFormat "%h %l %u %t \"%r\" %>s %b \"%{Referer}i\" \"%{User-Agent}i\"" combined
```

퍼센트로 시작하는 기호 하나가 로그의 칸 하나다. 민지가 주문을 열어 본 줄을 칸마다 떼어 놓으면 이렇게 된다.

![접근 로그 한 줄을 주소, identd, 인증 이름, 시각, 요청줄, 상태, 크기, Referer, User-Agent로 나눈 그림](/images/study-infosec-engineer/70-access-log-line-light.png)
![접근 로그 한 줄을 주소, identd, 인증 이름, 시각, 요청줄, 상태, 크기, Referer, User-Agent로 나눈 그림](/images/study-infosec-engineer/70-access-log-line-dark.png)

침입을 살필 때는 테두리를 두른 가운데 줄부터 본다. 무엇을 달라고 했고, 어떻게 답했고, 얼마나 보냈는지가 여기 있다. 실기에서 칸의 이름을 물은 적이 있으니 아홉 칸을 차례까지 익혀 둔다.

| 칸 | 기호 | 뜻 |
|---|---|---|
| 1 | `%h` | 클라이언트의 주소 |
| 2 | `%l` | identd가 알려 준 이름 |
| 3 | `%u` | HTTP 인증을 한 이름 |
| 4 | `%t` | 시각과 시간대 |
| 5 | `%r` | 요청줄(메서드, 주소, 판) |
| 6 | `%>s` | 마지막 상태 코드 |
| 7 | `%b` | 보낸 본문의 바이트. 없으면 `-` |
| 8 | `%{Referer}i` | 바로 앞에 보던 쪽 |
| 9 | `%{User-Agent}i` | 브라우저의 종류 |

`common`은 일곱째 칸까지고, 여덟째와 아홉째를 더한 것이 `combined`다. 이 두 칸은 브라우저가 적어 보낸 말이라 마음대로 꾸밀 수 있다. 둘째 칸의 identd는 접속한 사람의 계정을 알려 주던 옛 서비스인데, 지금은 쓰는 곳이 드물어 `-`만 남는다. 셋째 칸의 이름은 HTTP 인증을 거친 사람에게만 생긴다. 로그인 화면에서 아이디를 넣고 들어온 사람은 민지의 줄처럼 `-`로 남는다. 그리고 POST로 보낸 본문은 어느 칸에도 없다. 로그인을 시도한 주소는 남아도 어떤 비밀번호를 넣었는지는 남지 않는다.

### 주소를 더듬은 자국

이제 여러 줄을 이어서 읽어 보자. 어느 새벽에 남은 줄이다.

```text
198.51.100.23 - - [22/Dec/2026:02:11:46 +0900] "GET /admin/ HTTP/1.1" 404 196 "-" "curl/8.24.0"
198.51.100.23 - - [22/Dec/2026:02:11:47 +0900] "GET /administrator/ HTTP/1.1" 404 196 "-" "curl/8.24.0"
198.51.100.23 - - [22/Dec/2026:02:11:47 +0900] "GET /manager/html HTTP/1.1" 404 196 "-" "curl/8.24.0"
198.51.100.23 - - [22/Dec/2026:02:11:48 +0900] "GET /phpmyadmin/ HTTP/1.1" 404 196 "-" "curl/8.24.0"
198.51.100.23 - - [22/Dec/2026:02:11:48 +0900] "GET /backup.zip HTTP/1.1" 404 196 "-" "curl/8.24.0"
198.51.100.23 - - [22/Dec/2026:02:11:49 +0900] "GET /manage/ HTTP/1.1" 403 199 "-" "curl/8.24.0"
```

한 줄만 보면 주소를 잘못 친 손님 같다. 하지만 같은 곳에서 1초에 두 번씩, 관리자 화면과 백업 파일에 흔히 붙이는 이름을 차례로 부르고 있다. 숨은 경로를 더듬은 것이다. 앞의 다섯은 404, 곧 없는 주소였다. 마지막 줄은 다르다. 403은 들어오지는 못했지만 거기에 무엇이 있다는 것은 알려 준 대답이다.

같은 시각의 오류 로그에는 `client denied by server configuration`이라는 말과 함께 막은 폴더의 경로가 남는다. 접근 로그가 무엇이라고 답했는지를 적는다면, 오류 로그는 왜 그렇게 답했는지를 적는다.

### 프록시 뒤에서는 모두 같은 주소다

남의 요청을 대신 전해 주는 서버를 프록시(proxy)라고 한다. 이름은 누구를 대신하느냐에 따라 갈린다. 직원들의 요청을 모아 바깥으로 대신 내보내면 **포워드 프록시**(forward proxy)이고, 바깥에서 온 요청을 받아 안쪽 서버에 대신 전하면 **리버스 프록시**(reverse proxy)다. 1절의 Apache는 Tomcat 앞에서 리버스 프록시 노릇을 하고 있다.

그러면 뒤의 서버에는 누구의 주소가 남을까? 실습 서버에 Apache를 하나 더 띄워 WAS의 자리에 놓고, 바깥에서 요청을 보냈다. 뒤의 서버에 남은 줄이다.

```text
127.0.0.1 - - [22/Dec/2026:16:36:06 +0900] "GET /orders?id=20418 HTTP/1.1" 200 7 "-" "curl/8.24.0"
```

누가 보냈든 앞의 Apache가 전해 준 것이라 모두 127.0.0.1이다. 이대로는 공격이 와도 어디서 왔는지 알 길이 없다. 그래서 프록시는 자기가 본 주소를 `X-Forwarded-For`라는 머리글에 적어 함께 넘긴다. 문제는 이 머리글을 손님도 적어 보낼 수 있다는 것이다.

![공격자가 꾸민 X-Forwarded-For에 프록시가 자기가 본 주소를 덧붙여 뒤의 서버로 넘기는 흐름](/images/study-infosec-engineer/70-xff-light.png)
![공격자가 꾸민 X-Forwarded-For에 프록시가 자기가 본 주소를 덧붙여 뒤의 서버로 넘기는 흐름](/images/study-infosec-engineer/70-xff-dark.png)

2번에서 프록시는 이미 적힌 값을 지우지 않고 그 오른쪽에 덧붙인다. 그래서 뒤의 서버가 받은 값은 둘이 된다. 이 가운데 내 프록시가 직접 본 것은 오른쪽 끝 하나이고, 왼쪽은 손님이 지어낸 것일 수 있다.

왼쪽을 믿으면 무슨 일이 생기는지 보려고, 이 머리글이 192.168.30으로 시작하면 관리 화면을 열어 주는 설정을 뒤의 서버에 걸었다. 바깥에서 그냥 열면 403이었는데, 머리글에 192.168.30.11을 적어 보내자 200으로 열렸다. 사무실에서 왔다고 말로만 댄 사람을 들여보낸 것이다.

바르게 하려면 어느 프록시의 말을 믿을지 정해 준다. Apache에서는 [`mod_remoteip`](https://httpd.apache.org/docs/2.4/mod/mod_remoteip.html)가 이 일을 한다.

```apache
RemoteIPHeader X-Forwarded-For
RemoteIPInternalProxy 127.0.0.1
```

127.0.0.1에서 넘어온 요청일 때만 이 머리글을 보고, 오른쪽부터 읽어 내 프록시가 아닌 첫 주소를 손님으로 삼으라는 뜻이다. 고친 뒤에 같은 요청을 다시 보내니 로그의 `%h` 자리에 198.51.100.23이 남았고, 주소를 꾸민 요청도 403으로 막혔다. 바로 앞에 선 프록시의 주소까지 남기려면 `LogFormat`에 [`%{c}a`](https://httpd.apache.org/docs/2.4/mod/mod_log_config.html)를 더한다. nginx에서는 `set_real_ip_from`과 `real_ip_header`가, Tomcat에서는 `RemoteIpValve`가 같은 일을 한다.

### IIS의 로그는 시각이 다르다

IIS의 로그는 `%SystemDrive%\inetpub\logs\LogFiles`에 W3C 확장 형식으로 쌓인다. 칸의 차례를 `#Fields` 줄에 적어 두므로 그 줄부터 본다. 다음은 윈도우 서버 `file`의 문서 목록 화면에 남은 것이다.

```text
#Fields: date time s-ip cs-method cs-uri-stem cs-uri-query s-port cs-username c-ip cs(User-Agent) cs(Referer) sc-status sc-substatus sc-win32-status time-taken
2026-12-22 01:15:02 192.168.20.20 GET /docs/list.aspx id=7 80 - 192.168.30.11 Mozilla/5.0 - 200 0 0 46
```

이름의 앞에 붙은 `c`는 클라이언트, `s`는 서버를 뜻한다. `c-ip`가 접속해 온 소라의 PC이고 `s-ip`가 서버다. `cs`는 클라이언트가 서버로 보낸 것, `sc`는 서버가 클라이언트로 돌려준 것이라서 상태 코드는 `sc-status`에 있다.

조심할 것은 시각이다. 이 형식은 언제나 [세계 표준시(UTC)로 적는다](https://learn.microsoft.com/en-us/iis/configuration/system.applicationhost/sites/sitedefaults/logfile/). 01시 15분은 우리 시각으로 아홉 시간을 더한 10시 15분이다. 이 차이를 잊고 Apache의 로그와 나란히 놓으면 사건의 앞뒤가 뒤집힌다.

## 6. 점검 항목

### 관리자 페이지 노출

1장의 사고에서 공격자는 `admin`의 비밀번호로 주문 관리 화면에 들어왔다. 비밀번호가 샌 것도 문제지만, 그 화면이 인터넷 어디서나 열렸기 때문에 새어 나간 비밀번호를 쓸 수 있었다. 이렇게 짐작하기 쉬운 주소나 포트로 관리자 화면이 누구에게나 열리는 약점을 **관리자 페이지 노출**이라고 한다. 5절의 새벽 손님이 부른 것과 같은 흔한 이름(`/admin`, `/manager`)과 흔한 포트(8080번)를 바깥에서 열어 보면 확인할 수 있다.

가장 먼저 할 일은 들어올 수 있는 주소를 좁히는 것이다. 사건 뒤에 소라가 건 설정이 이것이다.

```apache
<Location "/manage">
    Require ip 192.168.30.0/24
</Location>
```

이제 바깥에서 열면 403이 나온다. 여기에 비밀번호 말고 휴대폰까지 확인하는 다중 인증([18장](/study/infosec-engineer/18-user-authentication))을 붙인다. 짐작하기 어려운 이름으로 바꾸는 것도 도움이 되지만 그것만으로는 모자란다. 이름은 링크나 로그, robots.txt로 언젠가 드러나므로, 앞의 둘을 해 놓고 더하는 덤이다.

### 항목으로 모아 보기

주요정보통신기반시설의 상세가이드(2026년판)는 웹 서버의 점검을 `WEB-`로 시작하는 스물여섯 항목으로 묶었다. 이 장에서 고친 것은 그 가운데 열세 항목에 걸린다.

| 점검할 것 | 고치는 값 | 항목 |
|---|---|---|
| 관리자 계정과 비밀번호 | 처음 이름과 쉬운 값 바꾸기 | WEB-01, 02 |
| 비밀번호 파일의 권한 | 600 이하 | WEB-03 |
| 파일 목록 | `Options -Indexes` | WEB-04 |
| 상위 폴더 접근 | `enableParentPaths="false"` | WEB-06 |
| 필요 없는 파일 | 예제와 백업 지우기 | WEB-07 |
| 올리고 내려받는 크기 | `LimitRequestBody` | WEB-08 |
| 프로세스의 권한 | 전용 계정(`User apache`) | WEB-09 |
| 링크 따라가기 | `Options -FollowSymLinks` | WEB-12 |
| 쓰지 않는 스크립트 매핑 | 처리기 매핑에서 지우기 | WEB-15 |
| 머리글의 정보 | `ServerTokens Prod` | WEB-16 |
| 오류 화면 | `ErrorDocument` | WEB-22 |
| 업로드 폴더 | 따로 두고 실행 막기 | WEB-24 |

답안에는 번호보다 무엇을 어떤 값으로 고치는지를 쓴다. 제도와 점검 주기는 [90장](/study/infosec-engineer/90-management-certification)에 있다.

::: warning 교재와 지금이 다른 것
교재와 2025년까지의 기출은 웹 서버의 점검을 유닉스 항목으로 부른다. 디렉터리 리스팅이 U-35, 프로세스의 권한이 U-36, 상위 디렉터리 접근이 U-37, 불필요한 파일이 U-38, 링크 사용 금지가 U-39, 파일을 올리고 내려받는 크기의 제한이 U-40이다. 2025년 12월 24일에 기준이 바뀌면서 이 여섯은 차례로 WEB-04, 09, 06, 07, 12, 08이 됐다. 설정의 내용은 그대로다.
:::

::: tip 핵심 정리
- 설치한 그대로의 Apache는 파일 목록과 판 번호와 TRACE를 내준다. `Options -Indexes -FollowSymLinks`, `ServerTokens Prod`, `TraceEnable off`로 닫는다.
- 나란히 놓인 `Require`는 하나만 맞아도 통과시킨다. `<LimitExcept>`로 메서드를 막을 때는 바깥에 허용하는 줄을 남기지 않는다.
- PHP와 JSP는 서버에서, 자바스크립트는 브라우저에서 돈다. 그래서 업로드 폴더에서는 실행을 막고, 브라우저에서 한 검사는 서버에서 다시 한다.
- 실행을 막는 규칙은 `httpd.conf`에 `AllowOverride None`과 함께 적는다. `AddType`만으로는 막지 못한다.
- robots.txt는 로봇에게 하는 부탁이다. 숨길 주소를 적으면 도리어 알려 주는 셈이 된다.
- 접근 로그의 칸은 주소, identd, 인증 이름, 시각, 요청줄, 상태 코드, 크기, Referer, User-Agent의 차례다. POST의 본문은 남지 않는다.
- `X-Forwarded-For`는 내 프록시가 덧붙인 오른쪽부터 믿는다. IIS의 로그는 UTC라서 아홉 시간을 더한다.
:::

## 문제로 확인하기

### 기출문제

::: quiz 기출 2021년 1회 필기
어느 출판사의 웹 서버에 남은 접근 로그 한 줄이다. 바르게 읽은 것은?

```text
198.51.100.140 - - [15/Dec/2026:08:30:41 +0900] "POST /login HTTP/1.1" 302 - "https://book.example/login" "Mozilla/5.0"
```

1. 요청줄을 보면 사용자가 넣은 아이디와 비밀번호를 알 수 있다
2. 셋째 칸이 `-`이므로 로그인에 실패한 요청이다
3. 서버는 본문 없이 다른 주소로 가라고 답했다
4. `https://book.example/login`은 서버가 보내려는 다음 주소다

답: 3

상태 코드 302는 다른 주소로 가라는 대답이고, 크기 칸이 `-`이면 본문을 보내지 않았다는 뜻이다. 로그인한 다음 첫 화면으로 보내는 사이트에서 흔히 보는 줄이다.

POST의 본문은 로그에 남지 않으므로 1번은 알 수 없다. 2번의 셋째 칸은 HTTP 인증을 한 이름이라, 로그인 화면으로 들어온 사람은 성공해도 `-`로 남는다. 헷갈리기 쉬운 것은 4번이다. 여덟째 칸은 Referer, 곧 손님이 바로 앞에 보던 쪽이다. 서버가 보내려는 주소는 응답의 `Location` 칸에 있고 이 로그에는 나오지 않는다(5절).
:::

::: quiz 기출 2023년 1회 필기
어느 병원의 `https://www.hospital.example/robots.txt`를 열어 보니 다음과 같았다. 맞는 설명은?

```text
User-agent: *
Disallow: /backup/
Allow: /
```

1. 누가 `/backup/`을 열어도 서버가 403으로 거절한다
2. 이 파일은 `/backup/` 폴더 안에 두어야 듣는다
3. 이름이 별표(`*`)인 로봇 하나에게만 하는 말이다
4. `/backup/`이라는 경로가 있다는 것을 누구나 알 수 있다

답: 4

`robots.txt`는 검색 로봇에게 가져가지 말라고 부탁하는 글이고, 누구나 열어 볼 수 있다. 감추려던 경로를 도리어 알려 준 셈이다.

부탁일 뿐이라 1번처럼 막아 주는 힘이 없다. 막으려면 `Require`로 주소를 제한하거나 인증을 건다. 파일은 언제나 사이트의 맨 위에 두고, `*`는 모든 로봇을 뜻한다(4절).
:::

::: quiz 기출 2021년 1회 필기
화물 회사의 WAS는 리버스 프록시(10.20.0.5) 뒤에 있다. 이 프록시는 받은 `X-Forwarded-For`를 지우지 않고 자기가 본 주소를 덧붙인다. WAS가 받은 요청에 다음 머리글이 있었다. 손님의 주소로 믿을 수 있는 것은?

```text
X-Forwarded-For: 10.20.30.77, 198.51.100.140
```

1. 10.20.0.5. WAS에 직접 접속해 온 주소이기 때문이다
2. 198.51.100.140. 프록시가 직접 보고 덧붙인 주소이기 때문이다
3. 10.20.30.77. 가장 먼저 적힌 주소이기 때문이다
4. 두 주소 모두. 손님이 회사 망을 거쳐 나왔기 때문이다

답: 2

프록시는 오른쪽에 덧붙이므로 오른쪽 끝이 내 프록시가 직접 본 주소다. 그 왼쪽은 손님이 처음부터 적어 보낸 것일 수 있다. 회사 안의 주소인 척하려고 꾸민 값으로 보인다.

1번은 프록시의 주소다. WAS의 로그에는 모든 요청이 이 주소로 남기 때문에 `X-Forwarded-For`를 보는 것이다. 3번처럼 왼쪽을 믿으면, 회사 주소만 받는 화면을 바깥사람이 말 한 줄로 연다(5절).
:::

::: quiz 기출 2023년 1회 필기
출판사의 웹 서버에서 `/covers/`를 열자 상태 코드 200과 함께 `Index of /covers`라는 파일 목록이 나왔다. 관리자가 `Options`에서 `Indexes`를 빼고 서버를 다시 시작했다. 약점의 이름과 고친 뒤의 모습을 맞게 적은 것은?

1. 디렉터리 인덱싱. 목록은 막히지만 이름을 아는 파일은 열린다
2. 디렉터리 인덱싱. 목록과 그 폴더의 파일이 모두 막힌다
3. 경로 조작. 목록은 막히지만 이름을 아는 파일은 열린다
4. 경로 조작. 목록과 그 폴더의 파일이 모두 막힌다

답: 1

첫 화면 파일이 없을 때 목록이 보이는 약점이 디렉터리 인덱싱이다. `Indexes`를 빼면 목록 대신 403이 나온다. 그러나 이것은 목록을 만들지 않게 할 뿐이라, 파일의 이름을 아는 사람은 그 주소로 그대로 연다. 보여서는 안 될 파일은 웹 폴더에서 치워야 한다.

경로 조작은 `../` 같은 것으로 정해진 폴더 밖의 파일을 꺼내는 공격이다. 목록이 보인 것과는 다른 약점이다(2절).
:::

::: quiz 기출 2024년 4회 실기 단답형 3점
웹 서버가 어떤 메서드를 받아 주는지 물을 때는 (ㄱ) 메서드를 보내고 응답의 (ㄴ) 칸을 본다. 그 칸에 TRACE가 있어 Apache에서 끄려고 한다. `httpd.conf`에 `(ㄷ) off`를 적으면 된다. 빈칸에 들어갈 말을 적어라.

답: ㄱ = OPTIONS / ㄴ = Allow / ㄷ = TraceEnable

OPTIONS의 응답에는 `Allow: GET,POST,OPTIONS,HEAD,TRACE`처럼 받아 주는 메서드가 나온다. TRACE는 받은 요청을 쿠키까지 그대로 되돌려 주므로 꺼 둔다.

다른 메서드처럼 `<Limit TRACE>`로 막으려고 하면 문법 오류가 난다. TRACE만은 `TraceEnable`로 끈다(2절).
:::

::: quiz 기출 2023년 4회 실기 단답형 3점
Apache의 결합 형식(combined) 로그에서 다섯째 칸은 메서드와 주소와 HTTP의 판이 든 (ㄱ)이다. 여섯째 칸은 서버가 요청을 어떻게 처리했는지를 세 자리 수로 적은 (ㄴ)이다. 일곱째 칸이 보낸 크기이고, 여덟째 칸인 (ㄷ)에는 손님이 바로 앞에 보던 쪽의 주소가 적힌다. 빈칸에 들어갈 말을 적어라.

답: ㄱ = 요청줄 | 요청 라인 | 요청행 | request line | %r / ㄴ = 상태 코드 | 응답 코드 | HTTP 상태 코드 | status code | %>s / ㄷ = Referer | Referrer | 리퍼러 | 레퍼러 | 참조 주소

`"GET /orders?id=20418 HTTP/1.1"`이 요청줄, `200`이 상태 코드다. 마지막 아홉째 칸은 브라우저의 종류인 User-Agent다. 앞의 일곱 칸까지만 적는 형식은 `common`이다.

여덟째와 아홉째 칸은 손님의 브라우저가 적어 보낸 말이다. 꾸밀 수 있으므로 이 두 칸만 보고 판단하지 않는다(5절).
:::

::: quiz 기출 2021년 1회 실기 실무형 16점
어느 병원의 `httpd.conf`에서 뽑은 것이다. 바깥에서 알 필요가 없는 것을 내주는 설정이 네 가지 있다. 저마다 무엇이 새는지와 고친 줄을 쓰라.

```apache
ServerRoot "/etc/httpd"
Listen 80
User apache
Group apache
ServerTokens Full
TraceEnable on
DocumentRoot "/var/www/html"
<Directory "/var/www/html">
    Options Indexes FollowSymLinks
    AllowOverride None
    Require all granted
</Directory>
ErrorLog "logs/error_log"
CustomLog "logs/access_log" combined
```

답: 서술

1. `ServerTokens Full`: 응답의 `Server` 칸에 판 번호와 운영체제, 모듈의 이름까지 실려 나가, 공격자가 그 판의 취약점을 찾기 쉬워진다. `ServerTokens Prod`로 고친다.
2. `TraceEnable on`: TRACE 요청을 받으면 쿠키가 든 머리글까지 그대로 되돌려 준다. `TraceEnable off`로 고친다.
3. `Options`의 `Indexes`: 첫 화면 파일이 없는 폴더를 열면 파일 목록이 보인다(디렉터리 인덱싱). `Options -Indexes`로 고친다.
4. `Options`의 `FollowSymLinks`: 심볼릭 링크를 따라가므로 링크 하나로 웹 폴더 밖의 파일이 나간다. `Options -FollowSymLinks`로 고친다.

채점 기준(4점씩)

- `ServerTokens`: 판 번호 같은 서버의 정보가 샌다는 것과 `Prod`를 썼다.
- `TraceEnable`: 요청을 그대로 되돌려 준다는 것과 `off`를 썼다.
- `Indexes`: 파일 목록이 보인다는 것과, `Indexes`를 빼거나 앞에 `-`를 붙인 줄을 썼다.
- `FollowSymLinks`: 웹 폴더 밖의 파일이 보일 수 있다는 것과, 그것을 빼거나 앞에 `-`를 붙인 줄을 썼다.

기준마다 새는 것이 2점, 고친 줄이 2점이다. 셋째와 넷째는 `Options -Indexes -FollowSymLinks` 한 줄로 적어도 된다. 하나에만 `-`를 붙이면 문법 오류라서 그 기준의 고친 줄은 점수가 없다. `User`와 `Group`이 전용 계정인 것은 바른 설정이므로 꼽지 않는다.
:::

::: quiz 기출 2022년 1회 실기 실무형 16점
중고 책을 파는 사이트에서 회원이 책 사진을 올리는 폴더에 다음 `.htaccess`를 두었다. 서버는 Apache 2.4이고, `httpd.conf`에는 이 폴더가 `AllowOverride None`으로 되어 있다. 물음에 답하라.

```apache
<FilesMatch "\.(php|phtml|jsp)$">
    Order allow,deny
    Deny from all
</FilesMatch>
AddType text/plain .php .phtml .jsp
```

1. `<FilesMatch>` 블록이 하려는 일을 쓰라.
2. `AddType` 줄이 하려는 일과, 이 줄만으로는 모자란 까닭을 쓰라.
3. 지금 서버에서는 이 파일이 아무 힘도 쓰지 못한다. 까닭을 쓰라.
4. 같은 일을 하도록 `httpd.conf`의 `<Directory>` 블록에 적을 설정을 Apache 2.4의 문법으로 쓰라. 폴더는 `/var/www/html/upload`다.

답: 서술

1. 이름이 `.php`, `.phtml`, `.jsp`로 끝나는 파일은 누가 요청해도 거부한다. 올라온 스크립트를 바깥에서 불러 실행하지 못하게 하려는 것이다.
2. 그 확장자를 실행할 것이 아니라 보통 글로 다루게 하려는 줄이다. 파일의 종류만 바꾸므로, `SetHandler`나 `AddHandler`로 실행을 이어 둔 서버에서는 그대로 실행된다.
3. `AllowOverride None`이면 서버가 `.htaccess`를 읽지 않는다.
4. 다음과 같이 적는다.

```apache
<Directory "/var/www/html/upload">
    AllowOverride None
    <FilesMatch "(?i)\.(php|phtml|jsp)$">
        Require all denied
    </FilesMatch>
</Directory>
```

채점 기준(4점씩)

- 1번: 스크립트 확장자의 파일에 바깥에서 접근하는 것을 거부한다고 썼다. 업로드를 막는다고 쓰면 2점이다. 올리는 것은 되고 여는 것이 막힌다.
- 2번: 실행 대신 글로 다루게 한다는 뜻과, 이어 둔 실행은 막지 못한다는 까닭을 썼다. 뜻만 쓰면 2점이다.
- 3번: `AllowOverride None`이라 `.htaccess`를 읽지 않는다고 썼다.
- 4번: `<FilesMatch>` 안에 `Require all denied`를 썼다. `Order`와 `Deny`로 쓰면 2점이다. `(?i)`는 없어도 깎지 않는다.
:::

### 예상 문제

::: quiz 예상 필기
관리자가 GET과 POST만 받으려고 다음과 같이 설정했다. `TraceEnable`은 꺼 두었다. 바깥에서 OPTIONS 요청을 보내면 어떻게 되는가?

```apache
<Directory "/var/www/html">
    Options -Indexes -FollowSymLinks
    AllowOverride None
    Require all granted
    <LimitExcept GET POST>
        Require all denied
    </LimitExcept>
</Directory>
```

1. `<LimitExcept>`에 걸려 403으로 거절된다
2. 바깥의 `Require all granted`에 맞아 그대로 통과한다
3. `TraceEnable`이 꺼져 있어 405로 거절된다
4. `<LimitExcept>`를 쓸 수 없는 자리라 서버가 시작되지 않는다

답: 2

나란히 놓인 `Require`는 하나만 맞아도 통과시킨다. OPTIONS는 `<LimitExcept>`의 거부에도 걸리지만, 바깥의 `Require all granted`에 이미 맞았으므로 들어온다. 허용하는 줄을 `<Limit GET POST>` 안으로 옮겨야 관리자의 뜻대로 된다.

설정이 그럴듯해 보여 1번을 고르기 쉽다. 문법도 맞아서 `httpd -t`는 아무 말도 하지 않는다. 그래서 고친 뒤에는 바깥에서 실제로 요청을 보내 확인한다. `TraceEnable`은 TRACE에만 듣는다(2절).
:::

::: quiz 예상 필기
PHP로 만든 사이트를 점검해 네 가지 문제를 찾고 `php.ini`에서 고칠 줄을 짝지었다. **잘못** 짝지은 것은?

1. 응답에 `X-Powered-By: PHP/8.3.15`가 붙는다. `expose_php = Off`
2. 오류가 난 파일의 경로가 화면에 찍힌다. `display_errors = Off`
3. 스크립트가 세션 쿠키를 읽을 수 있다. `session.cookie_httponly = On`
4. 바깥 주소의 코드를 가져와 실행한다. `log_errors = On`

답: 4

바깥 주소의 코드를 `include`로 가져와 실행하는 기능은 `allow_url_include`다. 이것을 끈다. `log_errors`는 오류를 로그에 남기는 값이라 실행을 막는 것과 관계가 없다.

`log_errors`는 2번과 짝을 이룬다. 화면에는 감추고 로그에는 남겨야 고칠 수 있다. 1번의 `expose_php`는 운영용으로 배포되는 파일에서도 켜져 있어 직접 꺼야 한다(4절).
:::

::: quiz 예상 필기
윈도우 서버의 IIS 로그(W3C 형식)에서 오류가 난 줄을 찾았다. 앞에 있는 Apache 프록시의 접근 로그는 시각 끝에 `+0900`이 붙어 있다. 같은 요청을 Apache의 로그에서 찾으려면 어느 시각을 보아야 하는가?

```text
2026-12-22 17:40:05 10.20.0.8 GET /report.aspx id=31 80 - 10.20.0.5 Mozilla/5.0 - 500 0 0 212
```

1. 22일 08시 40분 05초
2. 22일 17시 40분 05초
3. 23일 02시 40분 05초
4. 23일 08시 40분 05초

답: 3

IIS의 W3C 로그는 언제나 세계 표준시(UTC)로 적는다. `+0900`은 세계 표준시보다 아홉 시간 빠르다는 뜻이므로 17시 40분에 아홉 시간을 더한 26시 40분, 곧 다음 날 02시 40분이다.

1번은 거꾸로 아홉 시간을 뺀 것이다. 자정을 넘기면 날짜까지 바뀌므로, 로그 파일도 다음 날의 것을 열어야 한다(5절).
:::

::: quiz 예상 실기 단답형 3점
Apache를 쓰던 회사가 nginx로 옮긴다. Apache의 `Options -Indexes`는 nginx에서 `(ㄱ) off`로, `ServerTokens Prod`는 `(ㄴ) off`로 적는다. `LimitRequestBody 5242880`은 `(ㄷ) 5m`으로 적는다. 빈칸에 들어갈 지시자를 적어라.

답: ㄱ = autoindex / ㄴ = server_tokens / ㄷ = client_max_body_size

`autoindex`는 적지 않아도 꺼져 있지만 `server_tokens`는 켜져 있는 것이 기본이라 꼭 적어야 한다. `client_max_body_size`의 기본값은 1MB이고, 넘으면 413으로 답한다.

nginx에는 `.htaccess`가 없다. 폴더마다 따로 두었던 규칙도 `location` 블록으로 옮겨 적어야 한다(2절).
:::

::: quiz 예상 실기 서술형 12점
어느 물류 회사의 `robots.txt`에 `Disallow: /admin-console/`이라는 줄이 있다. 이 주소는 인터넷 어디서나 열리고, 아이디와 비밀번호만 맞으면 들어갈 수 있다. 물음에 답하라.

1. `robots.txt`에 이 줄을 적은 것이 왜 문제인지 두 가지로 쓰라.
2. 관리자 화면이 인터넷에 열려 있으면 어떤 공격을 받을 수 있는지 한 가지와 그 까닭을 쓰라.
3. 이 화면을 지키는 방법을 두 가지 쓰라. 하나는 Apache 2.4의 설정으로 쓰고, 사무실의 주소는 10.20.30.0/24라고 한다.

답: 서술

1. `robots.txt`는 누구나 열어 볼 수 있고 로봇에게 하는 부탁일 뿐이라 접근을 막지 못한다. 숨기려던 관리자 화면의 주소를 공격자에게 알려 준 셈이다.
2. 비밀번호를 끝없이 넣어 보는 무차별 대입이나, 다른 곳에서 샌 비밀번호를 넣어 보는 공격을 받는다. 누구나 화면에 닿을 수 있고 확인하는 것이 비밀번호 하나뿐이기 때문이다.
3. 첫째, 사무실에서만 열리게 한다. `<Location "/admin-console">` 안에 `Require ip 10.20.30.0/24`를 적는다. 둘째, 비밀번호에 일회용 번호를 더하는 다중 인증을 붙인다.

채점 기준(4점씩)

- 1번: 누구나 볼 수 있어 주소를 알려 준다는 것과, 막는 힘이 없다는 것을 모두 썼다. 하나만 쓰면 2점이다.
- 2번: 공격 하나와 그 까닭을 썼다. 공격의 이름만 쓰면 2점이다.
- 3번: `Require ip`로 주소를 제한하는 설정과 다른 방법 하나를 썼다. 방법 하나에 2점이다. 로그인 횟수 제한, 별도의 포트나 망으로 옮기기도 맞다.

`robots.txt`에서 그 줄을 지우는 것만으로는 지키는 방법이 되지 않는다. 주소를 광고하지 않게 될 뿐 화면은 여전히 열려 있다. 주소의 이름을 바꾸는 것도 덤이라서 이것만 쓰면 점수가 없다.
:::

::: quiz 예상 실기 실무형 16점
어느 병원의 WAS는 같은 서버 안의 Apache 프록시 뒤에 있다. WAS의 로그 형식은 `%h "%{X-Forwarded-For}i" %t "%r" %>s %b`이고, `/console/`은 `X-Forwarded-For`가 사무실의 대역인 `10.20.30.`으로 시작할 때만 열리게 해 두었다. 새벽에 남은 로그를 보고 물음에 답하라.

```text
127.0.0.1 "198.51.100.140" [19/Dec/2026:03:02:10 +0900] "GET /admin/ HTTP/1.1" 404 196
127.0.0.1 "198.51.100.140" [19/Dec/2026:03:02:10 +0900] "GET /manager/html HTTP/1.1" 404 196
127.0.0.1 "198.51.100.140" [19/Dec/2026:03:02:11 +0900] "GET /console/ HTTP/1.1" 403 199
127.0.0.1 "10.20.30.15, 198.51.100.140" [19/Dec/2026:03:05:44 +0900] "GET /console/ HTTP/1.1" 200 4312
127.0.0.1 "10.20.30.15, 198.51.100.140" [19/Dec/2026:03:06:02 +0900] "POST /console/notice HTTP/1.1" 302 -
```

1. 앞의 세 줄에서 공격자가 한 일과, 셋째 줄에서 알아낸 것을 쓰라.
2. 넷째 줄에서 응답이 200으로 바뀐 까닭을 쓰라.
3. 이 요청을 보낸 진짜 주소와 그렇게 본 근거를 쓰라.
4. WAS가 진짜 주소로 판단하게 고치는 방법을 쓰라.

답: 서술

1. 관리자 화면에 흔히 쓰는 이름을 차례로 불러 숨은 경로를 더듬었다. `/console/`은 404가 아니라 403이므로, 막혀 있을 뿐 그 주소에 화면이 있다는 것을 알아냈다.
2. `X-Forwarded-For`에 사무실의 주소인 10.20.30.15를 꾸며 적어 보냈다. 값이 `10.20.30.`으로 시작하기만 하면 여는 설정이라 통과했다.
3. 198.51.100.140이다. 프록시는 자기가 직접 본 주소를 오른쪽에 덧붙이므로 오른쪽 끝의 값이 진짜다. 앞의 세 줄과 주소가 같다는 것도 근거가 된다.
4. 믿을 프록시를 127.0.0.1로 정하고 그 프록시가 덧붙인 오른쪽 주소를 손님의 주소로 쓰게 한다. Apache라면 `mod_remoteip`의 `RemoteIPHeader`와 `RemoteIPInternalProxy`를, Tomcat이라면 `RemoteIpValve`를 쓴다. 그런 다음 그 주소로 `/console/`을 제한한다.

채점 기준(4점씩)

- 1번: 흔한 이름으로 경로를 더듬었다는 것과, 403에서 화면이 있다는 것을 알았다는 것을 썼다. 하나만 쓰면 2점이다.
- 2번: 머리글을 꾸몄다는 것과, 앞부분만 보고 여는 설정이라는 까닭을 썼다. 하나만 쓰면 2점이다.
- 3번: 주소와 근거를 모두 맞게 썼다. 주소만 맞으면 2점이다.
- 4번: 믿을 프록시를 정하고 그것이 덧붙인 주소를 쓴다고 썼다. 설정의 이름을 몰라도 방법이 맞으면 3점이다.

다섯째 줄의 POST가 무엇을 바꿨는지는 이 로그로 알 수 없다. 본문이 남지 않기 때문이다. 화면의 변경 이력과 오류 로그를 함께 본다.
:::

## 다음 챕터

[인젝션 공격](/study/infosec-engineer/71-injection)에서는 로그에 남은 이상한 검색어 하나에서 시작해, 입력이 명령으로 읽히는 까닭과 막는 코드를 본다.
