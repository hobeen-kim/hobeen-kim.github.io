---
title: "SPI로 확장하기"
description: "로그인 기록을 보안 시스템으로 곧장 보내는 이벤트 리스너를 만든다. 받는 쪽이 느리거나 죽었을 때 로그인이 어떻게 되는지 재 보고, 판이 오를 때 확장이 조용히 고장 나는 모습도 확인한다."
date: 2026-12-22
tags: [Keycloak, SPI, 이벤트 리스너, 확장]
prev: /study/keycloak/19-theme
next: /study/keycloak/21-custom-authenticator
---

# SPI로 확장하기

::: info 학습 목표
- 요구를 듣고 설정이나 로그로 풀지, 확장을 만들지 고를 수 있다.
- 이벤트 리스너를 만들어 묶고, Keycloak에 넣어 동작을 확인할 수 있다.
- Factory와 Provider에 저마다 무엇을 둘지 정할 수 있다.
- 바깥 시스템이 느리거나 죽어도 로그인이 막히지 않게 확장을 짤 수 있다.
- 판을 올리기 전에 확장이 고장 나는 곳을 찾을 수 있다.
:::

::: tip 시작하기 전에
[2장](/study/keycloak/02-quickstart) 5절에서 띄운 실습 환경을 쓴다. 로그인할 때 Keycloak 안에서 일어나는 일은 [3장](/study/keycloak/03-core-concepts)에 있다. 코드를 묶으려면 Java 17 이상과 Maven이 필요하다.
:::

보안 담당자가 소라를 찾아왔다. "로그인에 실패한 기록이 제가 보는 시스템에 바로 떴으면 합니다. Keycloak에서 보내 줄 수 있나요?" 어려운 부탁 같지 않았는데, 관리 콘솔을 아무리 뒤져도 "이벤트를 이 주소로 보내라"는 칸이 없다. 지금까지는 있는 기능을 켜고 맞추면 됐다. 이번에는 없는 기능을 만들어 넣어야 한다.

## 1. 설정으로 안 되는 요구

코드를 쓰기 전에 정말 써야 하는지부터 따져 본다. Keycloak에 끼워 넣는 코드를 **확장**(extension)이라고 하는데, 하나를 넣으면 돌봐야 할 프로그램이 하나 는다. Keycloak의 판을 올릴 때마다 그것도 함께 확인해야 한다. 그러니 이미 있는 것으로 되는지 먼저 본다. 로그인 실패는 서버 로그에도 남는다. 로그를 이미 한곳에 모으고 있고 몇 초쯤 늦어도 괜찮다면, 모은 로그에서 골라 보내는 편이 낫다([29장](/study/keycloak/29-events-monitoring) 4절). 새싹농장에는 아직 로그를 모으는 곳이 없고, 보안 시스템은 HTTP로 JSON을 받는다. 그래서 Keycloak이 직접 보내게 만들기로 했다.

다행히 Keycloak의 소스를 고칠 필요는 없다. 벽에 콘센트가 있으면 벽을 뜯지 않고도 새 기구를 쓸 수 있듯이, Keycloak은 기능을 갈아 끼울 자리를 곳곳에 만들어 두었다. 이 자리를 **SPI**(Service Provider Interface)라고 하고, 거기에 꽂는 구현을 **Provider**라고 한다. 자리마다 갖춰야 할 메서드가 정해져 있어서, 모양만 맞추면 Keycloak이 때가 됐을 때 알아서 부른다.

![로그인의 네 단계마다 SPI라는 자리가 있고 User Storage, Authenticator, 매퍼, 이벤트 리스너가 꽂힌 모습](/images/study-keycloak/20-sockets-light.png)
![로그인의 네 단계마다 SPI라는 자리가 있고 User Storage, Authenticator, 매퍼, 이벤트 리스너가 꽂힌 모습](/images/study-keycloak/20-sockets-dark.png)

위의 네 칸은 3장에서 따라가 본 로그인의 순서다. 단계마다 자리가 있고, [9장](/study/keycloak/09-client-scope-mapper)의 매퍼처럼 처음부터 들어 있는 기능도 같은 자리에 꽂혀 있다. 우리가 만든 것은 그 옆에 나란히 꽂힌다. 오른쪽 아래의 파란 칸이 이 장에서 만들 이벤트 리스너이고, 왼쪽의 둘은 [21장](/study/keycloak/21-custom-authenticator)과 [22장](/study/keycloak/22-custom-user-storage)에서 만든다. 서버에 어떤 자리가 있고 무엇이 꽂혀 있는지는 `master` Realm의 첫 화면에서 `Provider info` 탭을 열면 모두 나온다.

세어 보니 26.8.4에는 자리가 139개 있었다. 그 가운데 바깥에 공개한 것은 여덟뿐이고, 나머지는 내부용(internal)이라 판이 오를 때 예고 없이 바뀔 수 있다. 이벤트 리스너도, 다음 장에서 만들 Authenticator도 내부용이다. 쓰지 말라는 뜻은 아니어서 [공식 개발 안내서](https://www.keycloak.org/docs/latest/server_development/index.html#_events)도 만드는 법을 예제와 함께 싣고 있다. 다만 판을 올릴 때마다 확인할 일이 따라오는데, 그 일은 7절에서 한다.

## 2. Keycloak의 이벤트

만들기 전에 무엇이 흘러나오는지부터 본다. Keycloak은 로그인, 로그아웃, 비밀번호 변경처럼 뜻있는 일이 생길 때마다 **이벤트**(event)를 한 건씩 만든다. 눈으로 보려면 저장을 켜야 한다. `Realm settings`의 `Events` 탭에서 `User events settings`를 열어 `Save events`를 켠다. 그런 다음 민지로 새싹농장 웹에 로그인하고 왼쪽 메뉴의 `Events`를 연다.

로그인은 한 번인데 줄은 둘이다. `LOGIN`은 민지의 로그인이 끝난 순간이고, `CODE_TO_TOKEN`은 새싹농장 웹이 인가 코드를 토큰으로 바꾼 순간이다. 비밀번호를 틀렸다면 `LOGIN_ERROR`가 남는다. 줄마다 누가 어느 앱에 어느 주소에서 들어왔는지 적혀 있고, 이것을 읽어 사건을 되짚는 법은 29장에서 다룬다. 지금 궁금한 것은 이 이벤트가 어디로 가느냐다.

이벤트가 생기면 Keycloak은 그 Realm에 등록된 **이벤트 리스너**(Event Listener)를 하나씩 불러 이벤트를 건네준다. 받아서 무엇을 할지는 리스너가 정한다. 처음부터 들어 있는 `jboss-logging`은 서버 로그에 적고, `email`은 계정 주인에게 메일을 보낸다. 우리는 받은 이벤트를 보안 시스템으로 보내는 리스너를 만들면 된다.

DB에 저장하는 것과 리스너에 건네는 것은 서로 상관이 없다. 방금 `Save events`를 켠 것은 눈으로 보려고 한 일이고, 꺼 두어도 리스너에는 이벤트가 빠짐없이 온다.

## 3. 이벤트를 밖으로 보내기

클래스는 둘이 필요하다. 하나는 이벤트를 받아 일을 하는 Provider다. 받은 이벤트를 JSON으로 바꿔 정해 둔 주소로 보낸다.

```java
package example.saessak;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.keycloak.events.Event;
import org.keycloak.events.EventListenerProvider;
import org.keycloak.events.admin.AdminEvent;
import org.keycloak.util.JsonSerialization;

public class EventForwarder implements EventListenerProvider {

    private final HttpClient http;
    private final URI target;

    EventForwarder(HttpClient http, URI target) {
        this.http = http;
        this.target = target;
    }

    @Override
    public void onEvent(Event event) {
        try {
            HttpRequest request = HttpRequest.newBuilder(target)
                    .header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(JsonSerialization.writeValueAsString(event)))
                    .build();
            http.send(request, HttpResponse.BodyHandlers.discarding());
        } catch (IOException e) {
            throw new UncheckedIOException(e);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    @Override
    public void onEvent(AdminEvent event, boolean includeRepresentation) {
        // 관리 이벤트는 보내지 않는다
    }

    @Override
    public void close() {
    }
}
```

`EventListenerProvider`가 이벤트 리스너라는 자리의 모양이다. 사용자가 한 일은 첫째 `onEvent`로 오고, 관리자가 콘솔이나 API로 바꾼 일은 둘째 `onEvent`로 온다. 부탁받은 것은 로그인 기록이라 둘째는 비워 두었다. 나중에 채운다면 `includeRepresentation`을 꼭 본다. `false`면 바뀐 내용을 남기지 않기로 한 Realm이라는 뜻인데, 실습에서 들여다보니 그때도 이벤트 안에는 내용이 들어 있었다. 이 값을 보지 않고 보내면 남기지 않기로 한 것까지 밖으로 나간다.

다른 하나는 이 일꾼을 만들어 내주는 클래스다. 이런 클래스를 **Factory**라고 부른다.

```java
package example.saessak;

import java.net.URI;
import java.net.http.HttpClient;
import org.keycloak.Config;
import org.keycloak.events.EventListenerProvider;
import org.keycloak.events.EventListenerProviderFactory;
import org.keycloak.models.KeycloakSession;
import org.keycloak.models.KeycloakSessionFactory;

public class EventForwarderFactory implements EventListenerProviderFactory {

    private HttpClient http;
    private URI target;

    @Override
    public String getId() {
        return "event-forwarder";
    }

    @Override
    public void init(Config.Scope config) {
        target = URI.create(config.get("url", "http://localhost:9999/events"));
        http = HttpClient.newHttpClient();
    }

    @Override
    public EventListenerProvider create(KeycloakSession session) {
        return new EventForwarder(http, target);
    }

    @Override
    public void postInit(KeycloakSessionFactory factory) {
    }

    @Override
    public void close() {
    }
}
```

`getId`가 돌려주는 이름은 콘솔의 목록에 그대로 나온다. `init`은 서버가 뜰 때 한 번 불려 설정을 읽는다. 보낼 주소를 코드에 박지 않고 `url`이라는 설정으로 뺐으니, 시험 서버와 운영 서버가 같은 파일을 쓰면서 주소만 달리할 수 있다. `create`는 이벤트를 건넬 요청이 생길 때마다 불려 `EventForwarder`를 새로 내준다. 일하는 클래스와 만드는 클래스를 왜 나눴는지는 5절에서 느린 서버를 만나 보면 드러난다.

## 4. 묶어서 올리기

### JAR 만들기

파일은 이렇게 놓는다.

```text
event-forwarder/
├── pom.xml
└── src/main/
    ├── java/example/saessak/
    │   ├── EventForwarder.java
    │   └── EventForwarderFactory.java
    └── resources/META-INF/services/
        └── org.keycloak.events.EventListenerProviderFactory
```

맨 아래 파일이 "여기 이벤트 리스너가 있다"고 Keycloak에 알려 준다. 파일 이름은 우리가 구현한 인터페이스이고, 안에는 그것을 구현한 클래스의 이름을 한 줄 적는다. 자바가 원래 갖고 있는 규칙이다. 파일 이름을 한 글자라도 틀리면 Keycloak은 오류도 내지 않고 지나치므로, 확장이 보이지 않을 때 가장 먼저 볼 곳이다.

```text
example.saessak.EventForwarderFactory
```

`pom.xml`은 Maven에게 무엇을 가져다 묶을지 알려 주는 파일이다.

::: details pom.xml
```xml
<project xmlns="http://maven.apache.org/POM/4.0.0">
  <modelVersion>4.0.0</modelVersion>
  <groupId>example.saessak</groupId>
  <artifactId>event-forwarder</artifactId>
  <version>1.0.0</version>

  <properties>
    <keycloak.version>26.8.4</keycloak.version>
    <maven.compiler.release>17</maven.compiler.release>
    <project.build.sourceEncoding>UTF-8</project.build.sourceEncoding>
  </properties>

  <dependencyManagement>
    <dependencies>
      <dependency>
        <groupId>org.keycloak</groupId>
        <artifactId>keycloak-parent</artifactId>
        <version>${keycloak.version}</version>
        <type>pom</type>
        <scope>import</scope>
      </dependency>
    </dependencies>
  </dependencyManagement>

  <dependencies>
    <dependency>
      <groupId>org.keycloak</groupId> <artifactId>keycloak-core</artifactId>
      <scope>provided</scope>
    </dependency>
    <dependency>
      <groupId>org.keycloak</groupId> <artifactId>keycloak-server-spi</artifactId>
      <scope>provided</scope>
    </dependency>
    <dependency>
      <groupId>org.keycloak</groupId> <artifactId>keycloak-server-spi-private</artifactId>
      <scope>provided</scope>
    </dependency>
    <dependency>
      <groupId>org.jboss.logging</groupId> <artifactId>jboss-logging</artifactId>
      <scope>provided</scope>
    </dependency>
  </dependencies>
</project>
```
:::

의존성마다 붙은 `provided`는 컴파일할 때만 쓰고 함께 묶지는 말라는 표시다. 이 라이브러리들은 서버에 이미 있다. 또 넣으면 6절에서 볼 충돌이 난다. 이제 묶는다.

```bash
mvn package
```

`target/event-forwarder-1.0.0.jar`가 생긴다. 우리 클래스 둘과 등록 파일만 들어 있어 크기가 5KB도 안 된다.

### 받는 쪽을 흉내 내기

보안 시스템 대신 파이썬 몇 줄로 받는 쪽을 흉내 낸다. 온 것을 화면에 찍고 잘 받았다고만 답한다. `compose.yaml` 옆에 `receiver.py`로 저장한다.

```python
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

class Receiver(BaseHTTPRequestHandler):
    def do_POST(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        print(body.decode(), flush=True)
        self.send_response(204)
        self.end_headers()

ThreadingHTTPServer(("", 9999), Receiver).serve_forever()
```

그 옆에 `providers` 폴더를 만들어 JAR를 복사하고 `compose.yaml`을 고친다. 있던 줄은 그대로 두고 아래의 것만 더한다. 19장에서 `volumes`를 이미 만들었다면 그 밑에 한 줄을 더하면 된다.

```yaml
  keycloak:
    environment:
      KC_SPI_EVENTS_LISTENER__EVENT_FORWARDER__URL: http://receiver:9999/events
    volumes:
      - ./providers:/opt/keycloak/providers
  receiver:
    image: python:3-alpine
    command: ["python", "/receiver.py"]
    volumes:
      - ./receiver.py:/receiver.py
```

긴 환경 변수는 `init`이 읽는 `url`이다. 명령줄에서는 `--spi-events-listener--event-forwarder--url`이라고 쓴다. SPI의 이름, `getId`가 돌려준 이름, 설정의 이름을 줄표 둘로 이은 것이고, 이것을 [23장](/study/keycloak/23-production-config) 2절의 규칙대로 환경 변수로 바꿨다.

`docker compose up -d`로 다시 띄우고 Keycloak의 로그를 보면 이런 줄이 있다.

```text
WARN  [org.keycloak.services] KC-SERVICES0047: event-forwarder (example.saessak.EventForwarderFactory) is implementing the internal SPI eventsListener. This SPI is internal and may change without notice
```

고장이 아니라 1절에서 본 이야기다. 내부용 자리에 꽂았으니 판이 오를 때 조심하라는 것이고, 확장이 제대로 읽혔다는 표시이기도 하다.

### 켜고 확인하기

읽혔다고 바로 일하지는 않는다. 어느 Realm에서 쓸지 골라야 한다. `Realm settings`의 `Events` 탭에서 `Event listeners`를 열고, 목록에서 `event-forwarder`를 더해 저장한다.

![Events 탭의 Event listeners에 jboss-logging과 새로 더한 event-forwarder가 나란히 있는 화면](/images/study-keycloak/20-event-listeners-light.png)
![Events 탭의 Event listeners에 jboss-logging과 새로 더한 event-forwarder가 나란히 있는 화면](/images/study-keycloak/20-event-listeners-dark.png)

민지로 로그인한 다음 `docker compose logs receiver`를 본다. 2절에서 본 대로 두 건이 와 있다. 그 가운데 `LOGIN`에서 필요한 줄만 남기면 이렇다.

```json
{
  "id": "11750c42-…",
  "time": 1797906341396,
  "type": "LOGIN",
  "realmName": "saessak",
  "clientId": "farm-web",
  "userId": "70175b03-…",
  "sessionId": "OtG0uI835bvbbnhAMUk5X_Lw",
  "ipAddress": "127.0.0.1",
  "details": { "username": "minji", "auth_method": "openid-connect", … }
}
```

비밀번호를 틀리면 `LOGIN_ERROR`가 오고, `error`에 `invalid_user_credentials`라는 까닭이 적혀 있다. 부탁받은 것이 이것이다.

### 이벤트에는 개인정보가 들어 있다

그런데 부탁받은 것보다 많은 것이 나갔다. `username`은 민지의 아이디이고, `ipAddress`는 민지가 접속한 곳이다. 비밀번호 찾기를 누르면 생기는 `SEND_RESET_PASSWORD`에는 이메일 주소까지 들어 있었다. 더 곤란한 것은 잘못 넣은 글자다. 아이디 칸에 비밀번호를 적는 실수를 흉내 내 보니, 그 비밀번호가 `LOGIN_ERROR`의 `username`에 담겨 그대로 나갔다.

그러니 골라서 보내야 한다. 먼저 종류를 고른다. 리스너에는 앱이 토큰을 갱신할 때마다 생기는 `REFRESH_TOKEN`까지 모두 오므로, 로그인과 로그아웃만 남긴다. 그다음은 칸이다. 사람은 아이디 대신 `userId`로 가리킨다. 이 값만 봐서는 누구인지 알 수 없고, 꼭 알아야 할 때 Keycloak에서 찾으면 된다. IP 주소는 보안 담당자가 꼭 봐야 하는 값이라 남긴다. 대신 받는 쪽에서도 얼마나 오래 둘지를 정한다(29장 6절). 5절에서 코드를 고칠 때 이것까지 함께 넣는다.

보내는 길도 살핀다. 실습에서는 `http://`로 보냈지만 운영에서는 `https://`로 보낸다. 주소를 아는 누군가가 가짜 기록을 밀어 넣지 못하게, 둘만 아는 값을 헤더에 실어 받는 쪽이 확인하게 한다. 이 확인은 이 장의 코드에 없으니 운영에 쓰려면 더한다.

### 운영 서버에 올리기

운영에서는 폴더를 잇는 대신 이미지에 JAR를 넣고 빌드한다. 23장 5절의 Dockerfile에 주석으로 남겨 둔 `COPY` 줄이 그 자리다. 거기 적힌 `saessak-spi.jar`를 방금 묶은 `event-forwarder-1.0.0.jar`로 바꾸고, 확장이 늘면 줄도 하나씩 늘린다. 보낼 주소는 빌드와 상관없으므로 띄울 때 환경 변수로 준다. JAR를 빌드보다 뒤에 넣고 `start --optimized`로 띄우면 서버는 이렇게 말하고 멈춘다.

```text
A provider JAR was updated since the last build, please rebuild for this to be fully utilized.
```

제대로 빌드했는데도 이 말이 나온다면 Docker가 파일의 시각을 바꿔 놓았을 수 있다. [공식 안내서](https://www.keycloak.org/server/containers)에 빌드 앞에 넣을 한 줄이 있다.

JAR를 아예 빠뜨리면 반대로 조용하다. 로그인은 그대로 되고 로그에만 한 줄이 남는다. 그래서 올린 다음에는 한 번 로그인해서 받는 쪽까지 왔는지 확인한다.

```text
ERROR [org.keycloak.events.EventBuilder] Event listeners [event-forwarder] registered, but provider not found
```

## 5. 로그인을 붙잡지 않기

보안 시스템이 점검에 들어간 날, "로그인이 안 돼요"라는 전화가 잇달아 왔다. Keycloak은 멀쩡하고 느려진 것은 보안 시스템뿐인데 왜 로그인이 안 될까? `receiver.py`의 `send_response` 앞에 `time.sleep(3)`을 넣어 3초 늦게 답하게 하고 로그인 한 번을 재 보았다. 비밀번호를 내는 데 3.06초, 이어서 앱이 토큰을 받는 데 3.08초가 걸렸다. 확장이 없을 때는 둘을 합쳐 0.04초면 끝나던 일이다. 받는 쪽이 아예 답하지 않게 하자 20초를 기다려도 로그인이 끝나지 않았다.

Keycloak은 로그인을 처리하다가 이벤트가 생기면 그 자리에서 `onEvent`를 부르고, 그것이 끝나야 다음 일로 넘어간다. 우리 코드가 보안 시스템의 답을 기다리는 동안 민지도 함께 기다린 것이다. 로그인 한 번에 이벤트가 둘이니 기다리는 것도 두 번이다.

남의 로그인까지 느려진다. 요청을 처리하는 동안 Keycloak은 DB 연결을 하나씩 쥐고 있기 때문이다. DB 연결을 다섯 개로 줄이고 열두 명이 한꺼번에 로그인하게 했더니, 이 리스너를 쓰지 않는 다른 Realm에서도 로그인 화면이 4.85초 만에 열렸다. 다섯 개를 모두 앞사람들이 쥔 채 보안 시스템의 답을 기다리고 있었던 것이다. 연결이 모자랄 때의 모습은 [26장](/study/keycloak/26-database-performance) 2절에 있다.

### 커밋이 끝난 뒤에 보내기

먼저 보내는 때를 고친다. 지금은 DB에 적은 것을 확정하기도 전에 보낸다. 확정하는 이 일을 커밋(commit)이라고 한다. 커밋이 마지막에 실패하면 일어나지 않은 일이 밖으로 나가 버린다. 사용자를 만드는 요청을 일부러 실패시켜 보니, 사용자는 저장되지 않았는데 만들었다는 이벤트는 이미 나간 뒤였다.

Keycloak에는 커밋 뒤에 할 일을 맡겨 두는 자리가 있다. 처음부터 들어 있는 `jboss-logging`도 거기에 맡긴다. `EventForwarder`에서는 생성자와 `onEvent`가 바뀌고, Factory는 `create`에서 받은 `session`을 함께 넘긴다.

```java
EventForwarder(KeycloakSession session, HttpClient http, URI target) {
    this.http = http;
    this.target = target;
    this.afterCommit = new EventListenerTransaction(null, this::send);
    session.getTransactionManager().enlistAfterCompletion(afterCommit);
}

@Override
public void onEvent(Event event) {
    afterCommit.addEvent(event);
}
```

`onEvent`는 이벤트를 모아 두기만 한다. 커밋이 끝나면 `send`가 불려 모아 둔 것을 보낸다. `send`는 앞에서 `onEvent`가 하던 일을 옮겨 놓은 것이다. 요청이 취소되면 모아 둔 이벤트도 버려진다. 기다리는 동안 DB 연결을 쥐고 있지도 않아서, 같은 실험에서 다른 Realm의 화면은 0.02초 만에 열렸다.

그런데 민지는 여전히 6초를 기다린다. 맡겨 둔 일까지 모두 끝나야 응답이 나가기 때문이다. 더 나빠진 것도 있다. 보안 시스템을 아예 꺼 두었더니 로그인이 500 오류로 끝났다. `onEvent`에서 난 오류는 Keycloak이 잡아 로그에만 적고 넘어가지만, 커밋 뒤에 난 오류는 잡아 주지 않는다. 민지의 세션은 이미 만들어졌는데 화면에는 오류가 나온다.

### 큐에 넣고 따로 보내기

기다리지 않으려면 보내는 일을 로그인에서 떼어 내야 한다. 커밋이 끝나면 보낼 것을 줄에 세워 두고 바로 돌아온다. 들어온 순서대로 꺼내 가는 이런 줄을 큐(queue)라고 한다. 보내는 일은 따로 띄운 스레드 하나가 큐에서 하나씩 꺼내며 맡는다.

그렇다면 큐와 스레드는 어디에 두어야 할까? `EventForwarder`에는 둘 수 없다. 요청이 끝나면 사라지기 때문이다.

![서버에 하나뿐인 Factory가 큐와 스레드를 갖고, 요청마다 생기는 Provider가 거기에 이벤트를 넣는 모습](/images/study-keycloak/20-factory-provider-light.png)
![서버에 하나뿐인 Factory가 큐와 스레드를 갖고, 요청마다 생기는 Provider가 거기에 이벤트를 넣는 모습](/images/study-keycloak/20-factory-provider-dark.png)

Factory는 서버가 뜰 때 하나 만들어져 끌 때까지 남는다. Provider는 요청마다 새로 생겼다가 그 요청과 함께 버려진다. 그래서 여러 요청이 나눠 쓰는 것은 Factory에 둔다. 3절에서 `HttpClient`를 Factory가 만든 까닭도 이것이다. 반대로 지금 로그인하는 사람처럼 요청마다 다른 값은 Factory에 두면 안 된다. 같은 순간에 로그인한 민지와 준호의 값이 섞인다.

큐와 스레드를 맡을 클래스를 `Outbox`라고 짓고 Factory가 하나 갖게 한다. 알맹이는 두 메서드다.

```java
void add(Object event) {
    if (!waiting.offer(event)) {
        LOG.warn("event queue is full, dropping one event");
    }
}

private void run() {
    try {
        while (true) {
            Object event = waiting.take();
            try {
                send(event);
            } catch (IOException | RuntimeException e) {
                LOG.warnf("could not forward one event: %s", e);
            }
        }
    } catch (InterruptedException e) {
        LOG.infof("stopped with %d events left", waiting.size());
    }
}
```

`add`는 로그인을 처리하던 스레드가 부른다. 큐가 가득 찼으면 기다리지 않고 버린다. 자리가 나기를 기다리면 로그인을 다시 붙잡게 되기 때문이다. `run`은 따로 띄운 스레드에서 돈다. 보내다 오류가 나면 로그에 적고 다음 것으로 넘어간다. `send`에는 답을 3초까지만 기다린다는 제한을 두었다. 제한이 없으면 답하지 않는 서버 하나에 스레드가 영영 묶인다.

::: details 고친 전체 코드
`EventForwarder.java`. 4절에서 정한 종류와 칸만 보낸다.

```java
package example.saessak;

import java.util.EnumSet;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.Set;
import org.keycloak.events.Event;
import org.keycloak.events.EventListenerProvider;
import org.keycloak.events.EventListenerTransaction;
import org.keycloak.events.EventType;
import org.keycloak.events.admin.AdminEvent;
import org.keycloak.models.KeycloakSession;

public class EventForwarder implements EventListenerProvider {

    private static final Set<EventType> WANTED =
            EnumSet.of(EventType.LOGIN, EventType.LOGIN_ERROR, EventType.LOGOUT);

    private final Outbox outbox;
    private final EventListenerTransaction afterCommit;

    EventForwarder(KeycloakSession session, Outbox outbox) {
        this.outbox = outbox;
        this.afterCommit = new EventListenerTransaction(null, this::forward);
        session.getTransactionManager().enlistAfterCompletion(afterCommit);
    }

    @Override
    public void onEvent(Event event) {
        if (WANTED.contains(event.getType())) {
            afterCommit.addEvent(event);
        }
    }

    @Override
    public void onEvent(AdminEvent event, boolean includeRepresentation) {
        // 관리 이벤트는 보내지 않는다
    }

    private void forward(Event event) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("id", event.getId());
        body.put("time", event.getTime());
        body.put("type", event.getType().name());
        body.put("client", event.getClientId());
        body.put("user", event.getUserId());
        body.put("ip", event.getIpAddress());
        body.put("error", event.getError());
        outbox.add(body);
    }

    @Override
    public void close() {
    }
}
```

`EventForwarderFactory.java`. 서버가 다 뜨면 스레드를 켜고, 서버를 끌 때 멈춘다.

```java
package example.saessak;

import java.net.URI;
import org.keycloak.Config;
import org.keycloak.events.EventListenerProvider;
import org.keycloak.events.EventListenerProviderFactory;
import org.keycloak.models.KeycloakSession;
import org.keycloak.models.KeycloakSessionFactory;

public class EventForwarderFactory implements EventListenerProviderFactory {

    private Outbox outbox;

    @Override
    public String getId() {
        return "event-forwarder";
    }

    @Override
    public void init(Config.Scope config) {
        URI target = URI.create(config.get("url", "http://localhost:9999/events"));
        outbox = new Outbox(target, config.getInt("queueSize", 1000));
    }

    @Override
    public void postInit(KeycloakSessionFactory factory) {
        outbox.start();
    }

    @Override
    public EventListenerProvider create(KeycloakSession session) {
        return new EventForwarder(session, outbox);
    }

    @Override
    public void close() {
        outbox.stop();
    }
}
```

`Outbox.java`

```java
package example.saessak;

import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.util.concurrent.ArrayBlockingQueue;
import java.util.concurrent.BlockingQueue;
import org.jboss.logging.Logger;
import org.keycloak.util.JsonSerialization;

/** 보낼 이벤트를 쌓아 두고, 스레드 하나가 차례로 보낸다. */
class Outbox {

    private static final Logger LOG = Logger.getLogger(Outbox.class);

    private final BlockingQueue<Object> waiting;
    private final HttpClient http = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(2)).build();
    private final URI target;
    private final Thread sender = new Thread(this::run, "event-forwarder");

    Outbox(URI target, int size) {
        this.target = target;
        this.waiting = new ArrayBlockingQueue<>(size);
    }

    void start() {
        sender.setDaemon(true);
        sender.start();
    }

    void add(Object event) {
        if (!waiting.offer(event)) {
            LOG.warn("event queue is full, dropping one event");
        }
    }

    private void run() {
        try {
            while (true) {
                Object event = waiting.take();
                try {
                    send(event);
                } catch (IOException | RuntimeException e) {
                    LOG.warnf("could not forward one event: %s", e);
                }
            }
        } catch (InterruptedException e) {
            LOG.infof("stopped with %d events left", waiting.size());
        }
    }

    private void send(Object event) throws IOException, InterruptedException {
        HttpRequest request = HttpRequest.newBuilder(target)
                .timeout(Duration.ofSeconds(3))
                .header("Content-Type", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(JsonSerialization.writeValueAsString(event)))
                .build();
        int status = http.send(request, HttpResponse.BodyHandlers.discarding()).statusCode();
        if (status >= 300) {
            throw new IOException("status " + status);
        }
    }

    void stop() {
        sender.interrupt();
    }
}
```
:::

다시 묶어 `providers`의 JAR를 바꾸고 `docker compose restart keycloak`으로 다시 띄운다. 준호가 비밀번호를 틀리자 받는 쪽에 이런 한 줄이 왔다. 준호를 가리키는 것은 ID뿐이고 아이디는 없다.

```json
{"id":"4fb4ca1d-…","time":1797909178492,"type":"LOGIN_ERROR","client":"farm-web","user":"09247353-…","ip":"127.0.0.1","error":"invalid_user_credentials"}
```

세 방법을 시간 순서로 놓으면 무엇이 달라졌는지 보인다.

![보안 시스템으로 보내는 일을 이벤트를 받은 자리에서, 커밋 뒤에, 큐에 넣고 따로 할 때 응답이 나가는 때를 견준 시간표](/images/study-keycloak/20-three-timings-light.png)
![보안 시스템으로 보내는 일을 이벤트를 받은 자리에서, 커밋 뒤에, 큐에 넣고 따로 할 때 응답이 나가는 때를 견준 시간표](/images/study-keycloak/20-three-timings-dark.png)

갈색 칸이 보안 시스템을 기다리는 시간이다. 위의 둘에서는 갈색이 끝나야 응답이 나간다. 셋째에서만 갈색이 로그인과 상관없이 뒤에서 흘러간다. 받는 쪽의 사정을 바꿔 가며 로그인 한 번에 걸린 시간을 재 보니 이렇게 갈렸다.

| 받는 쪽 | 이벤트를 받은 자리에서 | DB 커밋 뒤에 | 큐에 넣고 따로 |
|---|---:|---:|---:|
| 3초 늦게 답한다 | 6.14초 | 6.18초 | 0.09초 |
| 꺼져 있다 | 0.06초 | 500 오류 | 0.03초 |
| 답하지 않는다 | 끝나지 않음 | 끝나지 않음 | 0.04초 |

큐를 쓰면 보안 시스템이 어떻게 되든 민지는 느끼지 못한다. "끝나지 않음"은 15초 넘게 기다려도 응답이 없었다는 뜻이다.

### 그래도 잃는 것이 있다

빨라진 대신 모두 전해진다는 보장은 없어졌다. 큐가 가득 차면 버리고, 서버를 끄면 큐에 남아 있던 것도 사라진다. `--spi-events-listener--event-forwarder--queue-size=3`으로 큐를 세 칸으로 줄이고, 답하지 않는 서버를 상대로 여섯 번 로그인해 보았다. 두 건은 자리가 없어 버려졌고, 서버를 끌 때 두 건이 큐에 남아 있었다.

```text
WARN  [example.saessak.Outbox] event queue is full, dropping one event
INFO  [example.saessak.Outbox] stopped with 2 events left
```

하나도 빠뜨리면 안 되는 기록이라면 2절에서 켠 `Save events`가 짝이 된다. DB에도 같은 `id`로 남으므로, 받는 쪽이 하루에 한 번 Admin API로 이벤트를 읽어 와 맞춰 보면 빠진 것을 찾을 수 있다. 빨리 알리는 일은 확장이, 빠짐없이 남기는 일은 DB가 맡는 것이다.

## 6. 라이브러리가 부딪힐 때

몇 달 뒤 보안 시스템이 HTTP 대신 Kafka로 받겠다고 했다. Kafka는 이벤트를 쌓아 두고 여러 시스템에 나눠 주는 서버다. `pom.xml`에 `kafka-clients`를 더하고 코드를 고쳐 `mvn package`까지 잘 끝났는데, JAR를 넣자 서버가 아예 뜨지 않았다.

```text
java.lang.ClassNotFoundException: org.apache.kafka.common.serialization.Serializer
```

`mvn package`는 우리가 쓴 클래스만 JAR에 담는다. Kafka의 클래스는 거기에도 없고 Keycloak에도 없다. 그래서 라이브러리의 JAR까지 `providers` 폴더에 함께 넣어야 한다. 무엇이 필요한지는 Maven이 모아 준다.

```bash
mvn dependency:copy-dependencies -DincludeScope=runtime
```

`target/dependency`에 JAR 다섯 개가 모였다. 그대로 다 옮기기 전에 서버의 `lib/lib/main` 폴더와 견줘 본다. Keycloak이 쓰는 라이브러리가 모두 거기에 있고, 다섯 가운데 `slf4j-api`가 이미 들어 있다. 이것은 빼고 넷만 넣자 서버가 떴다.

이미 있는 것을 또 넣으면 어떻게 될까? JSON을 다루는 라이브러리인 Jackson의 옛 판을 일부러 넣어 보았다. 서버는 떴고 로그인도 됐다. 관리 콘솔이 부르는 API를 하나씩 불러 보니 클라이언트도, 인증 흐름도, 이벤트 설정도 멀쩡했다. 그런데 [27장](/study/keycloak/27-admin-api)에서 쓰는 `Workflows`만 500 오류를 냈다.

```text
java.lang.IncompatibleClassChangeError: Class com.fasterxml.jackson.databind.util.LRUMap does not implement the requested interface com.fasterxml.jackson.databind.util.LookupCache
```

![Workflows에 필요한 LRUMap은 providers의 옛 Jackson에서, LookupCache는 Keycloak의 새 Jackson에서 가져와 어긋나는 모습](/images/study-keycloak/20-one-classloader-light.png)
![Workflows에 필요한 LRUMap은 providers의 옛 Jackson에서, LookupCache는 Keycloak의 새 Jackson에서 가져와 어긋나는 모습](/images/study-keycloak/20-one-classloader-dark.png)

Keycloak은 자기 라이브러리와 `providers`의 JAR 사이에 칸막이를 두지 않는다. 필요한 클래스가 생기면 한 바구니에서 이름으로 찾고, 같은 이름이 둘이면 `providers`의 것을 먼저 집는다. `LRUMap`은 두 판에 다 있어서 옛것이 잡혔고, `LookupCache`는 옛 판에 없어서 새것이 잡혔다. 다른 판의 조각끼리 만나니 맞물리지 않는다. 이런 고장은 서버가 뜰 때가 아니라 그 클래스를 쓰는 메뉴를 누를 때 드러나서 찾기 어렵다.

그래서 라이브러리는 되도록 더하지 않는다. 이 장의 코드가 HTTP를 보낼 때 자바에 들어 있는 `java.net.http`를 쓴 까닭이다. 더해야 한다면 Keycloak에 있는 것은 `provided`로 적고, 없는 것만 옮긴다.

칸막이가 없다는 것은 보안에도 걸린다. 확장은 서버 안의 모든 것에 닿는다. DB 비밀번호도, 토큰에 서명하는 키도 읽을 수 있다. 인터넷에서 찾은 JAR라면 만든 곳과 소스를 확인하고, 믿을 수 없으면 넣지 않는다([공식 안내서](https://www.keycloak.org/server/configuration-provider)).

## 7. 판이 오를 때

이벤트 리스너는 내부용 자리라서 예고 없이 바뀔 수 있다고 했다. 바뀌면 무슨 일이 생길까? 26.0에 맞춰 묶은 다른 리스너를 다시 컴파일하지 않고 26.8.4에 넣어 보았다. 서버는 떴고 로그인도 됐다. 그런데 리스너가 하던 일은 하나도 되지 않았다. 까닭은 서버 로그에만 있었다. 긴 이름은 줄였다.

```text
java.lang.NoSuchMethodError: '…KeycloakModelUtils.runJobInTransactionWithResult(…, boolean, java.lang.String)'
```

이 리스너가 부르던 메서드의 모양이 그사이 달라진 것이다. 우리 확장이 이렇게 됐다면 보안 담당자의 화면은 그저 조용하고, 다들 실패한 로그인이 없다고 여길 것이다.

같은 소스를 새 판에 맞춰 컴파일하면 이런 고장이 서버에 넣기 전에 드러난다. `pom.xml`에 판 번호를 한 번만 적어 두었으므로 명령에서 바꿔 볼 수 있다.

```bash
mvn clean package -Dkeycloak.version=26.8.4
```

```text
[ERROR] … no suitable method found for runJobInTransactionWithResult(…)
```

그러니 판을 올릴 때는 확장도 늘 새 판으로 다시 컴파일한다. 컴파일이 됐다고 끝은 아니다. 메서드의 모양은 같은데 하는 일이 달라졌을 수도 있다. [30장](/study/keycloak/30-upgrade) 3절에서 시험 서버를 올릴 때 확장도 함께 넣고, 로그인해서 받는 쪽까지 오는지 본다. 판을 올릴 때마다 되풀이할 확인이라면 코드로 적어 둘 만하다. Keycloak이 자기 자신을 시험하는 데 쓰던 [Test Framework](https://github.com/keycloak/keycloak/tree/main/test-framework)가 26.6부터 정식으로 나와 있다.

다음 판에서 사라질 것은 지금 알아낼 수 있다. 컴파일할 때 폐기 예고를 보여 달라고 한다.

```bash
mvn clean compile -Dmaven.compiler.showDeprecation=true
```

Keycloak이 HTTP 요청을 보낼 때 쓰는 `SimpleHttp`를 옛 자리에서 가져다 쓴 확장에서는 이런 줄이 나왔다.

```text
[WARNING] … org.keycloak.broker.provider.util.SimpleHttp … has been deprecated
```

소스를 찾아가 보면 27에서 지운다고 적혀 있고, 대신 쓸 새 자리도 알려 준다. 27은 이렇게 예고해 둔 것을 한꺼번에 지우고, 안에 든 Jackson도 3으로 올린다고 [예고됐다](https://www.keycloak.org/2026/12/keycloak-27-breaking-changes). 26.8을 쓰는 동안 이 경고를 모두 없애 두면 그날 고칠 것이 줄어든다.

::: tip 핵심 정리
- 확장은 판을 올릴 때마다 돌봐야 한다. 설정이나 모은 로그로 풀리는지 먼저 본다.
- SPI는 기능을 끼우는 자리이고 Provider는 거기에 꽂는 구현이다. Factory는 서버에 하나, Provider는 요청마다 하나다.
- `onEvent`에서 바깥을 부르면 그만큼 로그인이 늦어진다. 커밋이 끝난 뒤 큐에 넣고, 보내는 일은 다른 스레드에 맡긴다.
- 이벤트에는 아이디, IP, 이메일이 들어 있다. 필요한 칸만 골라 보낸다.
- `providers`의 JAR는 서버의 라이브러리와 한데 섞인다. Keycloak에 있는 것은 `provided`로 적고 넣지 않는다.
- 새 판으로 다시 컴파일하고, 로그인해서 받는 쪽까지 오는지 확인한다.
:::

::: details 확인 문제
1. 마케팅 담당자가 "새로 가입한 사람은 한 명도 빠짐없이 고객 관리 시스템에 등록되게 해 달라"고 한다. 이 장의 확장에 `REGISTER` 이벤트를 더하면 충분한가?
2. 물려받은 이벤트 리스너가 있다. 평소에는 멀쩡한데 가끔 모든 Realm의 로그인이 함께 느려지고, 그때마다 DB 연결을 기다리는 요청이 늘어난다. 이 리스너의 어디를 보겠는가?
3. 26.7에서 26.8로 올린 뒤 로그인은 잘 되는데 보안 시스템에 아무것도 오지 않는다. 서버 로그에서 무엇을 찾고, 찾은 것에 따라 무엇을 하겠는가?

**답 가이드**
1. 충분하지 않다. 큐가 가득 차거나 서버가 꺼지면 빠지는 사람이 생긴다. 확장은 빨리 알리는 데 쓰고, `Save events`를 켜 둔 다음 Admin API로 읽은 이벤트와 맞춰 빠진 사람을 채운다. 하루쯤 늦어도 된다면 확장 없이 맞춰 보는 일만으로 끝난다. 이름이나 이메일까지 넘겨야 하는지도 먼저 묻는다.
2. `onEvent`에서 바깥 시스템을 바로 부르는지 본다. 그렇다면 상대가 느려질 때마다 요청이 DB 연결을 쥔 채 기다린다. 커밋 뒤로 옮기고 큐에 넣어 따로 보낸다. 그때까지 급하면 `Event listeners`에서 이 리스너를 뺀다.
3. `registered, but provider not found`가 있으면 새 이미지에 JAR를 넣지 않은 것이니 넣고 다시 빌드한다. `NoSuchMethodError`가 있으면 옛 판에 맞춰 묶은 JAR이므로 26.8로 다시 컴파일한다. 둘 다 없으면 `could not forward one event`를 찾아 받는 쪽을 본다.
:::

## 다음 챕터

이벤트 리스너는 일이 끝난 다음에 불린다. [21장](/study/keycloak/21-custom-authenticator)에서는 로그인이 끝나기 전에 끼어들어, 작업자의 사번을 확인하는 단계를 직접 만든다.
