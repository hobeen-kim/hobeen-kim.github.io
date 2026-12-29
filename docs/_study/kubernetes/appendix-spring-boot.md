---
title: "Spring Boot 앱 올리기"
description: "farm-api를 자바와 스프링으로 만들었다면 본문의 어디가 달라지는지 모은다. 이미지의 층, 한도와 힙, 액추에이터의 프로브, 우아한 종료의 시간을 직접 재어 보고 매니페스트 한 벌로 묶는다."
date: 2026-12-24
tags: [쿠버네티스, Spring Boot, JVM, 액추에이터, 우아한 종료]
prev: /study/kubernetes/appendix-kubectl
next: /study/kubernetes/appendix-glossary
---

# Spring Boot 앱 올리기

## 면접 질문

::: details Q1. (기본) 자바 앱에서 `OutOfMemoryError`와 `OOMKilled`는 무엇이 다른가?
천장이 둘이고, 어느 쪽에 먼저 부딪혔느냐가 다르다. `OutOfMemoryError`는 JVM이 스스로 정한 힙의 최대 크기를 넘었을 때 앱 안에서 난다. 컨테이너는 살아 있고 앱 로그에 남는다. `OOMKilled`는 힙과 힙 밖을 더한 양이 컨테이너의 한도를 넘어 커널이 죽인 것이라, 로그에는 아무 말이 없고 `kubectl describe`의 `Last State`에만 나온다. 앞의 것은 힙을 늘리거나 새는 곳을 찾고, 뒤의 것은 힙의 비율을 낮추거나 한도를 늘린다.
:::

::: details Q2. (기본) 프로브에 `/actuator/health`를 적으면 왜 안 되는가?
그 주소는 데이터베이스처럼 앱이 기대는 것까지 모두 합쳐 답하기 때문이다. 데이터베이스가 잠깐 멈추면 503이 되고, liveness에 적어 두었다면 멀쩡한 앱이 모두 함께 다시 시작한다. 액추에이터에는 프로브용 주소가 따로 있다. `/actuator/health/liveness`와 `/actuator/health/readiness`는 앱 자신의 상태만 답한다.
:::

::: details Q3. (심화) 우아한 종료가 켜져 있는데도 파드를 내릴 때 요청이 끊긴다. 어디를 보는가?
세 가지를 차례로 본다. 첫째, 앱이 SIGTERM을 받았는가. `ENTRYPOINT`를 셸로 감쌌으면 셸이 1번이 되어 신호가 앱에 닿지 않는다. 둘째, 시간이 맞는가. 스프링은 하던 요청을 30초까지 기다리는데 쿠버네티스의 유예 시간도 30초이고, preStop이 그 앞을 떼어 쓴다. preStop과 스프링이 기다리는 시간을 더한 값이 유예 시간보다 작아야 한다. 셋째, 문을 닫은 뒤에 온 요청은 아닌가. 그것은 preStop의 `sleep`으로 막는다.
:::

::: info 이 부록을 볼 때
본문의 farm-api는 파이썬으로 만든 작은 서버다. 자바와 스프링으로 만든 앱을 올리면서 본문의 Dockerfile과 매니페스트를 그대로 옮겨도 되는지 궁금할 때 본다. 본문과 달라지는 것만 다루고, 다 합친 설정 한 벌은 5절에 있다.
:::

::: tip 시작하기 전에
[6장](/study/kubernetes/06-small-safe-images), [18장](/study/kubernetes/18-pod-lifecycle), [19장](/study/kubernetes/19-probes), [25장](/study/kubernetes/25-requests-limits)을 읽은 다음에 본다. 모두 Spring Boot 4.2와 JDK 25로 돌려 본 결과이고, 1절 끝의 `bootBuildImage`만 돌려 보지 않고 공식 문서를 따랐다.
:::

개발자가 농장의 작업 기록을 다루는 앱을 스프링 부트로 하나 더 만들었다. 이름은 spring-api다. 소라는 farm-api의 Dockerfile과 매니페스트를 베껴 이름만 바꿨고, 앱은 한 번에 떴다.

탈은 그다음부터 하나씩 나왔다. 인사말 한 글자를 고쳤는데 20MB가 새로 올라갔다. 한도를 512Mi나 주었는데 100MB 남짓에서 메모리가 모자란다고 했다. 앱이 아무 답도 못 하는데 프로브는 괜찮다고 했고, 새 판을 올릴 때는 하던 요청이 끊겼다. 넷 모두 자바와 스프링이 저마다 정해 둔 기본값이 컨테이너와 맞물리는 자리에서 생긴 일이다.

::: details 따라 해 보려면: 실험에 쓴 앱
[start.spring.io](https://start.spring.io)에서 Gradle, Java 25, Spring Web, Spring Boot Actuator를 고르고 패키지 이름을 `example.saessak`으로 해서 받는다. 거기에 컨트롤러 하나를 더했다. `/slow`와 `/leak`은 farm-api에 있던 것과 같은 일을 한다.

```java
package example.saessak;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

@RestController
class FarmController {

    private final List<byte[]> held = new ArrayList<>();

    @GetMapping("/")
    Map<String, String> hello() {
        return Map.of("message", "안녕하세요, 새싹농장입니다");
    }

    @GetMapping("/slow")
    String slow(@RequestParam int s) throws InterruptedException {
        Thread.sleep(s * 1000L);
        return "slept " + s + "\n";
    }

    @GetMapping("/leak")
    synchronized String leak(@RequestParam int mb) {
        held.add(new byte[mb * 1024 * 1024]);
        return "held " + held.stream().mapToInt(b -> b.length >> 20).sum() + "MB\n";
    }
}
```
:::

## 1. 한 글자를 고쳤는데 20MB가 오간다

스프링 부트로 지으면 jar 파일 하나가 나온다. 그 안에 우리 코드와 라이브러리가 모두 들어 있어서, 서버에 복사해 `java -jar`로 띄우기에는 편하다. 이미지로 만들 때도 이 파일 하나만 넣으면 돌기는 한다.

```dockerfile
FROM eclipse-temurin:25-jre
WORKDIR /app
COPY build/libs/*.jar app.jar
ENTRYPOINT ["java", "-jar", "app.jar"]
```

그런데 이미지는 층 단위로 오가고, 층은 한 글자만 달라도 통째로 새 층이 된다([4장](/study/kubernetes/04-image-layers)). 인사말 끝에 느낌표를 붙여 다시 굽고 레지스트리에 올려 보니 20.3MB짜리 층이 새로 올라갔다. 우리 코드는 그 가운데 3KB이고, 나머지는 어제와 똑같은 라이브러리다. 라이브러리가 더 많은 앱이라면 새 판을 낼 때마다 노드마다 그만큼을 다시 받는다.

[5장](/study/kubernetes/05-dockerfile)에서 `requirements.txt`를 `app.py`보다 먼저 넣은 까닭이 이것이었다. 드물게 바뀌는 라이브러리와 자주 바뀌는 코드를 다른 층에 둔다. 자바에서는 이미 한 덩어리로 묶여 나온 jar를 풀어야 하는데, 푸는 도구가 그 jar 안에 들어 있다. 6장의 두 방을 빌려, 짓는 방에서 jar를 풀고 쓰는 방으로 나눠 옮긴다.

```dockerfile
FROM eclipse-temurin:25-jre AS build
WORKDIR /build
COPY build/libs/*.jar app.jar
RUN java -Djarmode=tools -jar app.jar extract --layers --destination out

FROM eclipse-temurin:25-jre
WORKDIR /app
COPY --from=build /build/out/dependencies/ ./
COPY --from=build /build/out/spring-boot-loader/ ./
COPY --from=build /build/out/snapshot-dependencies/ ./
COPY --from=build /build/out/application/ ./
USER 10001:10001
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
```

`-Djarmode=tools`를 주면 앱이 뜨는 대신 jar를 다루는 도구가 뜬다. `extract --layers`는 내용물을 [폴더 넷으로](https://docs.spring.io/spring-boot/reference/packaging/container-images/efficient-images.html) 나눠 푸는데, 드물게 바뀌는 것부터 적은 차례가 곧 `COPY`의 차례다. 이 앱에서는 가운데 둘이 비어 있었다. 개발 중인(SNAPSHOT) 라이브러리를 쓰지 않았고, 이렇게 푼 앱은 jar 속의 jar를 읽어 주던 로더도 필요 없기 때문이다. 그래도 나중에 생길 수 있으니 줄은 남겨 둔다.

```bash
./gradlew bootJar
docker build -t spring-api:1.0 .
docker history spring-api:1.0
```

```text
CREATED BY                                      SIZE
…
COPY /build/out/application/ ./ # buildkit      16.4kB
COPY /build/out/snapshot-dependencies/ ./ # …   4.1kB
COPY /build/out/spring-boot-loader/ ./ # bui…   4.1kB
COPY /build/out/dependencies/ ./ # buildkit     22.3MB
…
```

`bootJar` 대신 `build`로 지으면 이름이 `-plain.jar`로 끝나는 파일이 [하나 더 생겨](https://docs.spring.io/spring-boot/gradle-plugin/packaging.html) `*.jar`에 둘이 걸린다. 이제 느낌표를 붙여 다시 올리면 라이브러리의 층은 `Layer already exists`로 넘어가고 맨 위의 층만 오간다.

![jar를 통째로 넣은 이미지는 20.3MB 층을, 층으로 나눈 이미지는 3KB 층만 다시 보내는 모습](/images/study-kubernetes/appendix-spring-boot-layers-light.png)
![jar를 통째로 넣은 이미지는 20.3MB 층을, 층으로 나눈 이미지는 3KB 층만 다시 보내는 모습](/images/study-kubernetes/appendix-spring-boot-layers-dark.png)

숫자는 압축해서 주고받는 크기다. 인터넷의 글에는 `-Djarmode=layertools`라고 적힌 것이 많은데, 그 옵션은 [4.1에서 없어졌다](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-4.1-Release-Notes).

바탕 이미지는 컴파일러가 든 `jdk`가 아니라 `jre`면 된다. 우분투 바탕이라 셸은 있지만 `curl`과 `wget`은 없어서, 파드 안에 들어가 자기에게 요청을 보내 보는 일은 할 수 없다. 이 부록에서도 요청은 18장의 `client`처럼 farm-api 이미지로 띄운 다른 파드에서 보냈다.

### 뜨는 시간 줄이기

자바 앱은 뜰 때마다 클래스 수천 개를 읽고 확인하고 이어 붙인다. 뜰 때마다 똑같이 되풀이하는 일이니 한 번 해 둔 결과를 파일로 남기면 다음부터 건너뛸 수 있다. 이 파일이 [AOT 캐시](https://docs.spring.io/spring-boot/reference/packaging/aot-cache.html)이고 Java 25부터 쓴다. AOT는 미리(ahead of time) 해 둔다는 말이다. 쓰는 방의 `USER` 앞에 한 줄을 넣고 `ENTRYPOINT`에 옵션 하나를 더한다.

```dockerfile
RUN java -XX:AOTCacheOutput=app.aot -Dspring.context.exit=onRefresh -jar app.jar
# … USER와 EXPOSE는 같다
ENTRYPOINT ["java", "-XX:AOTCache=app.aot", "-jar", "app.jar"]
```

굽는 동안 앱을 한 번 띄웠다가 준비가 끝나는 자리에서 멈추고, 그때까지 한 일을 `app.aot`에 적는다. 뜨는 데 걸린 시간을 세 번씩 재어 가운데 값을 적었다.

| 이미지 | CPU 한도 없음(초) | CPU 한도 500m(초) |
|---|---:|---:|
| jar를 통째로 | 2.3 | 8.9 |
| 층으로 나눠서 | 1.5 | 8.0 |
| AOT 캐시까지 | 0.9 | 3.5 |

캐시는 뜨는 시간을 절반 언저리로 줄였다. 화면 하나짜리 앱이 이 정도이니 진짜 앱은 모든 칸이 몇 배로 길어진다. 옆으로도 읽어 보자. 자바는 뜨는 동안 CPU를 몰아 쓰므로 한도를 500m으로 걸면 네다섯 배 늦어진다. 25장에서 CPU 한도를 적지 않기로 한 까닭이 하나 더 늘었다.

치르는 값도 있다. 캐시는 코드가 바뀔 때마다 새로 만들어져서, 새 판마다 14MB짜리 층이 다시 오간다. 굽는 동안 앱이 한 번 뜨므로, 그때 데이터베이스에 접속하려 들지 않게 [설정을 따로 줘야](https://docs.spring.io/spring-boot/how-to/aot-cache.html) 할 수도 있다. 몰려오는 접속에 맞춰 파드를 급히 늘려야 하는 앱이라면 값을 치를 만하다.

Dockerfile을 쓰지 않는 길도 있다. `./gradlew bootBuildImage`는 층까지 나눈 이미지를 [알아서 만들어 준다](https://docs.spring.io/spring-boot/gradle-plugin/packaging-oci-image.html). 만들어진 이미지에는 셸이 없다. 힙의 크기도 띄울 때 스스로 셈하는데, 코드 캐시(기계어로 옮긴 코드를 두는 곳) 240MB와 스레드 250개 몫의 250MB를 [먼저 떼어 놓는다](https://paketo.io/docs/reference/java-reference/#memory-calculator). 한도가 512Mi인 파드에서는 힙에 남는 것이 거의 없으니, 작은 파드에 올릴 때는 이 셈부터 확인한다.

## 2. 한도는 512Mi인데 100MB에서 모자란다

자바가 객체를 담아 두는 메모리를 **힙**(heap)이라고 한다. JVM은 뜰 때 힙을 어디까지 키울지 정하고, 도는 동안에는 그 천장을 바꾸지 않는다. 아무것도 적지 않으면 컨테이너의 한도를 읽어 [그 4분의 1](https://docs.oracle.com/en/java/javase/25/docs/specs/man/java.html)로 잡는다.

```bash
docker run --rm -m 512m eclipse-temurin:25-jre java -XX:+PrintFlagsFinal -version | grep ' MaxHeapSize'
```

```text
   size_t MaxHeapSize                              = 134217728                                 {product} {ergonomic}
```

512Mi를 주었는데 힙은 128Mi까지다. 한도를 512Mi로 적은 파드에 `/leak?mb=30`을 거듭 보내 보면 이 천장이 드러난다.

```text
held 30MB
held 60MB
held 90MB
wget: server returned error: HTTP/1.1 500
```

앱의 로그에는 `java.lang.OutOfMemoryError: Java heap space`가 남았다. 그때 파드가 쓰던 메모리는 245Mi였다. 한도의 절반이 비어 있는데 앱은 모자란다고 한 것이다.

천장의 높이는 `-XX:MaxRAMPercentage`로 정한다. 이 옵션을 `JAVA_TOOL_OPTIONS`라는 환경 변수에 적으면 JVM이 스스로 읽으므로, 이미지를 다시 굽지 않고 매니페스트에서 바꿀 수 있다. 비율을 올려 가며 같은 일을 되풀이했다.

| 힙의 비율 | 힙의 천장 | 쥔 양 | 30MB를 더 달라고 하면 |
|---|---:|---:|---|
| 25% (기본) | 128Mi | 90MB | `OutOfMemoryError` |
| 60% | 308Mi | 240MB | `OutOfMemoryError` |
| 75% | 384Mi | 330MB | `OutOfMemoryError` |
| 85% | 435Mi | 330MB | `OOMKilled` |

쥔 양이 천장에 닿기도 전에 모자란다고 하는 것은 힙이 안에서 새 객체를 두는 곳과 오래된 객체를 두는 곳으로 나뉘어 있어서다. 남은 자리를 다 합치면 30MB가 넘어도, 어느 한 곳에 30MB짜리가 통째로 들어갈 자리가 없으면 거절한다.

마지막 줄만 다르다. 85%에서는 앱이 오류를 낼 틈도 없이 컨테이너가 137로 죽었고, 로그에는 아무 말도 없었다. 까닭은 힙이 메모리의 전부가 아니라는 데 있다. JVM은 읽어 들인 클래스, 기계어로 옮겨 둔 코드, 스레드마다 하나씩 있는 스택, 네트워크 버퍼를 힙 밖에 둔다.

![한도 512Mi에서 힙 25%와 60%는 힙 밖까지 더해도 들어가지만 85%는 한도를 넘는 모습](/images/study-kubernetes/appendix-spring-boot-memory-light.png)
![한도 512Mi에서 힙 25%와 60%는 힙 밖까지 더해도 들어가지만 85%는 한도를 넘는 모습](/images/study-kubernetes/appendix-spring-boot-memory-dark.png)

힙 밖은 이 작은 앱에서 110Mi쯤이었다. 60%에서는 둘을 더해도 94Mi가 남고, 85%에서는 힙이 다 차기도 전에 한도를 넘는다. 그러니 두 오류는 부딪힌 천장이 다르다. `OutOfMemoryError`는 JVM이 정한 천장이라 앱의 로그에 남고, `OOMKilled`는 25장에서 본 커널의 천장이라 `describe`의 `Last State`에만 남는다. 앞의 것이 나면 힙을 늘리거나 새는 곳을 찾고, 뒤의 것이 나면 비율을 낮추거나 한도를 늘린다.

### 비율 정하기

표에서 75%는 버틴 것처럼 보이지만 그때 파드의 메모리는 511Mi였다. 그대로 두고 답하는 데 2초가 걸리는 요청 60개를 한꺼번에 보내자, 스레드가 늘면서 컨테이너가 죽었다. 60%에서 똑같이 해 보니 449Mi까지 올랐다가 60개에 모두 답했다. 힙 밖도 늘 같지는 않아서, 클러스터가 붐비던 때에 다시 재니 170Mi까지 나온 적이 있다.

그래서 비율은 거꾸로 셈한다. 가장 바쁠 때 힙 밖이 얼마나 되는지 재고, 거기에 여유를 얹어 한도에서 뺀 나머지를 힙에 준다. 힙 밖은 한도를 두 배로 늘려도 두 배가 되지 않으므로, 한도가 작을수록 비율을 낮게 잡아야 한다. 글쓴이라면 512Mi에서는 60, 2Gi에서는 75로 시작해 며칠 재어 보고 고친다. 메모리의 요청과 한도를 같게 적는 것은 25장과 같다.

`OutOfMemoryError`가 난 다음도 정해 두어야 한다. 앱은 죽지 않고 그 요청에만 500으로 답한다. 어느 스레드가 이 오류를 맞았느냐에 따라 반쯤 망가진 채 계속 돌 수도 있다. `-XX:+ExitOnOutOfMemoryError`를 함께 적으면 JVM이 그 자리에서 스스로 끝나고 kubelet이 새로 띄운다. 해 보니 종료 코드는 3이고, `kubectl logs --previous`의 끝에 까닭이 남았다.

```text
Terminating due to java.lang.OutOfMemoryError: Java heap space
```

### 한도가 GC도 고른다

다 쓴 객체를 힙에서 치우는 일을 가비지 컬렉션, 줄여서 GC라고 한다. JVM에는 GC가 여러 벌 들어 있고, 어느 것을 쓸지 적지 않으면 한도를 보고 스스로 고른다.

| 메모리와 CPU 한도 | 힙의 천장 | JDK 25가 고른 GC |
|---|---:|---|
| 512Mi, 1개 | 128Mi | Serial |
| 1791Mi, 2개 | 448Mi | Serial |
| 1792Mi, 2개 | 448Mi | G1 |
| 2Gi, 1개 | 512Mi | Serial |
| 2Gi, 2개 | 512Mi | G1 |

CPU가 둘보다 적거나 메모리가 1792Mi보다 적으면 Serial을 고른다. Serial은 앱을 모두 멈춰 세우고 스레드 하나로 치우고, G1은 힙을 잘게 나눠 조금씩 치운다. 그런데 JDK 27로 같은 다섯 줄을 돌려 보니 모두 G1이었다. G1이 작은 힙에서도 Serial에 뒤지지 않게 되어 [어디서나 기본으로 삼은 것](https://openjdk.org/jeps/523)이다. 매니페스트를 한 글자도 고치지 않아도 바탕 이미지의 판을 올리면 GC가 바뀌니, 그때는 메모리를 다시 잰다. 전처럼 쓰려면 `-XX:+UseSerialGC`를 적는다.

CPU 한도를 적지 않은 파드에서는 JVM이 노드의 CPU를 모두 제 것으로 센다. 요청을 200m으로 적은 파드에서도 4개로 보였다. CPU가 64개인 노드라면 GC와 공용 스레드 풀의 스레드를 그 수에 맞춰 띄우고, 힙 밖의 메모리도 함께 는다. 큰 노드에 올린다면 `-XX:ActiveProcessorCount=2`처럼 셈할 수를 정해 준다.

## 3. 앱은 먹통인데 프로브는 괜찮다고 한다

farm-api는 프로브가 물어볼 `/healthz`와 `/readyz`를 개발자가 직접 만들었다. 스프링 부트에서는 만들 필요가 없다. 앱의 상태를 HTTP로 알려 주는 덧붙이인 액추에이터(Actuator)를 넣으면 `/actuator/health/liveness`와 `/actuator/health/readiness`가 [저절로 생긴다](https://docs.spring.io/spring-boot/reference/actuator/endpoints.html#actuator.endpoints.kubernetes-probes). readiness는 앱이 뜨면서 할 일을 모두 마쳐야 200으로 답한다.

이름이 비슷한 주소가 하나 더 있어서 헷갈리기 쉽다. 뒤에 아무것도 붙지 않은 `/actuator/health`는 앱이 기대는 것까지 모두 합친 답이다. 앱에 PostgreSQL 드라이버를 넣고, 있지도 않은 데이터베이스를 가리키게 한 다음 셋에게 물어보았다.

| 물은 주소 | 답 |
|---|---:|
| `/actuator/health` | 503 |
| `/actuator/health/liveness` | 200 |
| `/actuator/health/readiness` | 200 |

첫 줄을 liveness에 적으면 [19장](/study/kubernetes/19-probes)의 6절에서 본 일이 그대로 벌어진다. 데이터베이스가 멈추면 앱에는 아무 탈이 없는데도 모든 파드가 함께 다시 시작한다. 그래서 프로브에는 뒤의 두 주소를 적는다. 여기에도 데이터베이스를 끼워 넣는 설정이 있지만 스프링 부트는 기본으로 넣지 않고, 이 스터디도 19장에서 같은 답을 골랐다.

### 다른 포트에서 물으면

액추에이터에는 지표처럼 밖에 보이고 싶지 않은 주소도 있다. 그래서 `management.server.port: 8081`로 액추에이터만 다른 포트에 내놓는 앱이 많다. 이러면 8081에서 듣는 웹 서버(톰캣)가 하나 더 뜨고, 요청을 처리할 스레드도 따로 갖는다.

톰캣은 요청 하나에 스레드 하나를 쓰고, 기본으로 200개까지 둔다. 데이터베이스가 느려져 8080의 200개가 모두 답을 기다리고 있다면 새 요청은 받아 줄 스레드가 없다. 이 모습을 보려고 스레드를 두 개로 줄이고 `/slow?s=20`을 두 번 보내 둘 다 묶었다. 그런 다음 두 포트에 물었다.

```text
8081/actuator/health/readiness
{"status":"UP"}

8080/
wget: download timed out
```

![손님이 오는 8080은 스레드가 모두 묶여 답이 없는데, kubelet이 묻는 8081은 UP이라고 답하는 모습](/images/study-kubernetes/appendix-spring-boot-ports-light.png)
![손님이 오는 8080은 스레드가 모두 묶여 답이 없는데, kubelet이 묻는 8081은 UP이라고 답하는 모습](/images/study-kubernetes/appendix-spring-boot-ports-dark.png)

kubelet은 한가한 쪽에 물어보고 준비됐다고 믿는다. 서비스는 답할 수 없는 파드로 요청을 계속 보낸다. 프로브는 손님이 들어오는 문에서 물어야 한다. `management.endpoint.health.probes.add-additional-paths`를 `true`로 두면 8080에도 `/livez`와 `/readyz`가 생긴다. 스레드가 묶인 채로 `8080/readyz`를 부르니 이번에는 손님과 똑같이 답을 받지 못했고, 스레드가 풀리자 다시 200이 왔다. farm-api와 주소가 같으므로 매니페스트의 `readinessProbe`도 고칠 것이 없다.

### startup은 liveness와 함께

프로브는 readiness 하나로 시작한다. 뜨는 데 1분이 걸리는 앱이라도 readiness만 있으면 startup은 [필요 없다](https://docs.spring.io/spring-boot/reference/actuator/endpoints.html#actuator.endpoints.kubernetes-probes). 다 뜰 때까지 준비되지 않은 것으로 보일 뿐 아무도 죽이지 않기 때문이다.

startup이 필요해지는 것은 liveness를 더할 때다. liveness의 기본값은 30초쯤 만에 고장으로 판정하는데, 1절에서 보았듯 스프링 앱이 뜨는 시간은 CPU 사정에 따라 몇 배씩 달라진다. 노트북에서 10초에 뜨던 앱이 붐비는 노드에서 30초를 넘기는 날, 앱은 뜨기도 전에 죽기를 되풀이한다. 그러니 다시 시작하면 나아지는 고장이 있어 liveness를 두기로 했다면 둘을 한 묶음으로 적는다.

```yaml
          startupProbe:
            httpGet:
              path: /livez
              port: 8080
            periodSeconds: 2
            failureThreshold: 60    # 뜨는 데 2분까지 기다린다
          livenessProbe:
            httpGet:
              path: /livez
              port: 8080
            timeoutSeconds: 3
            failureThreshold: 6     # 1분쯤 답이 없어야 다시 띄운다
```

liveness의 숫자를 기본값보다 늘린 까닭도 스레드에 있다. 8080에서 물으면 접속이 몰려 스레드가 잠깐 다 찼을 때도 답이 늦어진다. 바쁜 것을 멈춘 것으로 알고 다시 띄우면 남은 파드가 더 바빠진다.

## 4. 기다려 준다더니 끊겼다

18장에서 farm-api는 SIGTERM을 받으면 하던 요청을 마치고 끝나도록 짜여 있었다. 스프링 부트는 [3.4부터](https://github.com/spring-projects/spring-boot/wiki/Spring-Boot-3.4-Release-Notes) 이 우아한 종료가 켜진 채로 나온다. 하던 요청이 끝나기를 기다리되, `spring.lifecycle.timeout-per-shutdown-phase`에 적힌 시간까지만 기다린다. 기본값은 30초다.

쿠버네티스의 유예 시간도 30초이니 손댈 것이 없어 보인다. 그런데 유예 시간은 preStop이 시작할 때부터 흐른다. preStop의 `sleep`으로 5초를 쓰면 앱에게 남는 것은 25초다. 답하는 데 45초가 걸리는 요청을 보내 놓고, preStop이 5초인 파드를 지워 보았다.

| 스프링이 기다리는 시간 | 끝나기까지(초) | 종료 코드 |
|---|---:|---:|
| 30초 (기본) | 30 | 137 |
| 20초 | 25 | 143 |

![스프링이 30초를 기다리면 유예 시간이 먼저 끝나 137로, 20초를 기다리면 그 전에 스스로 143으로 끝나는 모습](/images/study-kubernetes/appendix-spring-boot-shutdown-light.png)
![스프링이 30초를 기다리면 유예 시간이 먼저 끝나 137로, 20초를 기다리면 그 전에 스스로 143으로 끝나는 모습](/images/study-kubernetes/appendix-spring-boot-shutdown-dark.png)

45초짜리 요청은 어느 쪽에서도 살아남지 못했다. 달라지는 것은 앱이 마무리를 할 수 있느냐다. 위쪽의 로그는 기다리기 시작했다는 줄에서 끊겨 있다. 아래쪽은 요청이 남아 있어 그만 기다린다는 줄을 남겼고, 데이터베이스 연결을 돌려주는 것과 같은 나머지 정리도 할 수 있다.

```text
… Commencing graceful shutdown. Waiting for active requests to complete
… Graceful shutdown aborted with one or more requests still active
```

그래서 preStop과 스프링이 기다리는 시간을 더한 값이 유예 시간보다 작아야 한다. 5초와 20초에 유예 시간 30초면 정리할 틈이 5초 남는다. 더 오래 걸리는 요청이 있는 앱이라면 스프링 쪽만 늘리지 말고 `terminationGracePeriodSeconds`도 함께 늘린다.

종료 코드 143에는 놀라지 않아도 된다. 128에 SIGTERM의 번호 15를 더한 값이다. farm-api는 정리를 마치고 0으로 끝났지만, JVM은 정리를 잘 마쳐도 SIGTERM으로 끝났다는 표시를 남긴다. 새 판을 올리는 동안 `kubectl get pods`에 옛 파드가 잠깐 `Error`로 보이는 것도 이 숫자 때문이다.

### 셸이 앞에 서 있으면

시간을 맞춰도 신호가 앱에 닿지 않으면 소용이 없다. 자바 앱의 Dockerfile에서는 이런 줄을 자주 본다.

```dockerfile
ENTRYPOINT java $JAVA_OPTS -jar app.jar
```

힙의 크기 같은 옵션을 밖에서 넣으려고 변수를 쓴 것인데, 변수를 풀려면 셸이 있어야 하니 1번 프로세스가 셸이 된다. 5장에서 본 그 모양이다. 이렇게 구운 이미지와 1절의 이미지를 `docker stop`으로 꺼 보았다.

| 1번 프로세스 | 끝나기까지 | 종료 코드 |
|---|---:|---:|
| `/bin/sh -c java …` | 11초 | 137 |
| `java -jar app.jar` | 1초 안 | 143 |

셸을 앞세운 쪽의 로그에는 `Commencing graceful shutdown`이 아예 없다. 신호는 셸에서 멈췄고, 앱은 끝난다는 것을 모른 채 강제로 꺼졌다. 쿠버네티스에서는 파드를 내릴 때마다 유예 시간 30초를 꽉 채운다. 남이 만든 이미지가 이런지는 로그의 아무 줄이나 보면 안다. 스프링의 로그는 `INFO` 다음에 프로세스 번호를 찍는다.

```text
2026-12-28T13:37:20.816Z  INFO 7 --- [spring-api] … Started SaessakApplication in 3.704 seconds …
```

7이면 앞에 누가 있고, 1이면 앱이 신호를 직접 받는다. 옵션은 2절의 `JAVA_TOOL_OPTIONS`로 넣으면 JVM이 스스로 읽으니 셸이 필요 없다. `JAVA_OPTS`는 관습으로 쓰는 이름일 뿐 JVM이 알아보지 못한다. 시작 스크립트가 꼭 있어야 한다면 5장에서처럼 마지막 줄을 `exec java …`로 적는다.

## 5. 한 벌로 모으기

네 절에서 정한 것을 한자리에 놓는다. Dockerfile은 1절의 것을 그대로 쓴다. 앱이 어디서 돌든 같은 값은 앱 안의 `application.yaml`에 적는다.

```yaml
# src/main/resources/application.yaml
spring:
  application:
    name: spring-api
  lifecycle:
    timeout-per-shutdown-phase: 20s     # preStop 5초를 더해도 30초 안
management:
  server:
    port: 8081                          # 액추에이터는 밖에 안 보이는 포트로
  endpoint:
    health:
      probes:
        add-additional-paths: true      # 8080에 /livez와 /readyz를 만든다
```

매니페스트는 본문의 `farm-api.yaml`에서 출발한다. 이름을 빼고 달라진 곳은 이렇다. 자바는 뜰 때 CPU를 많이 쓰므로 요청을 200m으로 올렸고, 메모리는 요청과 한도를 모두 512Mi로 잡았다. 힙의 비율은 컨피그맵에서 환경 변수로 들어간다. 끝내는 시간은 4절에서 맞춘 대로 preStop 5초와 유예 시간 30초다. 나머지 하나는 `/tmp`에 붙인 빈 볼륨이다. [45장](/study/kubernetes/45-pod-security)대로 파일을 고치지 못하게 잠그면 톰캣이 임시 폴더를 만들지 못해 `Unable to create tempDir`라는 오류를 내고 뜨지 않기 때문이다.

::: details spring-api.yaml 전체
```yaml
# spring-api.yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: spring-config
data:
  JAVA_TOOL_OPTIONS: -XX:MaxRAMPercentage=60 -XX:+ExitOnOutOfMemoryError
  SPRING_DATASOURCE_URL: jdbc:postgresql://farm-db:5432/farm
---
apiVersion: apps/v1
kind: Deployment
metadata:
  name: spring-api
spec:
  replicas: 2
  selector:
    matchLabels:
      app: spring-api
  template:
    metadata:
      labels:
        app: spring-api
    spec:
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 30     # 5초 + 20초보다 길게
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: api
          image: spring-api:1.0
          envFrom:
            - configMapRef:
                name: spring-config
          resources:
            requests:
              cpu: 200m
              memory: 512Mi
            limits:
              memory: 512Mi
          readinessProbe:
            httpGet:
              path: /readyz
              port: 8080                    # 손님이 오는 포트에 묻는다
            periodSeconds: 3
          lifecycle:
            preStop:
              sleep:
                seconds: 5
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            capabilities:
              drop: [ALL]
          volumeMounts:
            - name: tmp
              mountPath: /tmp               # 톰캣이 임시 폴더를 만든다
      volumes:
        - name: tmp
          emptyDir: {}
---
apiVersion: v1
kind: Service
metadata:
  name: spring-api
spec:
  selector:
    app: spring-api
  ports:
    - port: 80
      targetPort: 8080
```
:::

컨피그맵의 `SPRING_DATASOURCE_URL`은 데이터베이스를 붙일 때의 모양을 보이려고 적은 것이고, 실험용 앱은 이 값을 읽지 않는다. 실제로 붙이는 날에는 [62장](/study/kubernetes/62-capstone)의 네트워크 폴리시에 spring-api가 지날 길도 열어야 한다. `application.yaml`을 더했으니 다시 지어 굽고, 노드에 넣은 다음 띄운다.

```bash
./gradlew bootJar
docker build -t spring-api:1.0 .
kind load docker-image spring-api:1.0 --name saessak

kubectl apply -f spring-api.yaml
kubectl rollout status deployment/spring-api
kubectl logs deployment/spring-api
```

```text
…
deployment "spring-api" successfully rolled out

Picked up JAVA_TOOL_OPTIONS: -XX:MaxRAMPercentage=60 -XX:+ExitOnOutOfMemoryError
…
… INFO 1 --- [spring-api] … Tomcat started on port 8080 (http) with context path '/'
… INFO 1 --- [spring-api] … Tomcat started on port 8081 (http) with context path '/'
… INFO 1 --- [spring-api] … Started SaessakApplication in 5.772 seconds …
```

이 몇 줄만 보아도 앞의 절들이 제자리에 있는지 안다. 첫 줄은 힙의 비율이 들어갔다는 뜻이고, `INFO 1`은 앱이 신호를 직접 받는다는 뜻이다. 톰캣은 두 포트에서 하나씩 떴다. 뜨는 데 6초 가까이 걸렸지만, readiness가 있으니 그동안 요청은 오지 않는다.

### 설정을 밖에서 넣기

컨피그맵의 `SPRING_DATASOURCE_URL`은 스프링의 설정 `spring.datasource.url`이다. 셸에서 쓰는 환경 변수는 이름에 점과 붙임표를 넣을 수 없어서, 스프링은 [정해진 규칙](https://docs.spring.io/spring-boot/reference/features/external-config.html#features.external-config.typesafe-configuration-properties.relaxed-binding.environment-variables)으로 둘을 잇는다. 점은 밑줄로 바꾸고, 붙임표는 지우고, 모두 대문자로 적는다. 4절의 `spring.lifecycle.timeout-per-shutdown-phase`라면 `SPRING_LIFECYCLE_TIMEOUTPERSHUTDOWNPHASE`가 된다. 같은 설정이 양쪽에 있으면 환경 변수가 `application.yaml`을 이긴다. 그래서 앱 안에는 기본값을 두고, 곳마다 다른 값만 컨피그맵으로 덮는다. 비밀번호는 [21장](/study/kubernetes/21-configmap-secret)에서처럼 시크릿에서 꺼내 `SPRING_DATASOURCE_PASSWORD`로 넣는다.

데이터베이스를 붙였다면 셈할 것이 하나 더 있다. 스프링 부트의 커넥션 풀은 파드마다 연결을 열 개씩 맺어 둔다. 파드가 둘이면 스무 개이고, HPA가 열로 늘리면 백 개가 되어 PostgreSQL이 기본으로 받아 주는 수에 닿는다. 풀의 크기에 파드의 가장 많은 수를 곱해 보고 정한다. 풀 하나를 몇으로 잡을지는 데이터베이스 스터디의 [커넥션 풀](/study/database/54-connection-pool)에 있다.

::: tip 핵심 정리
- 이미지는 `-Djarmode=tools`로 jar를 풀어 라이브러리와 우리 코드를 다른 층에 넣는다. 한 글자를 고쳤을 때 오가는 양이 20MB에서 3KB로 줄었다.
- 힙은 적지 않으면 한도의 4분의 1이다. 힙 밖이 쓰는 양을 재서 한도에서 빼고, 나머지를 `-XX:MaxRAMPercentage`로 준다. 작은 컨테이너일수록 비율을 낮춘다.
- `OutOfMemoryError`는 힙의 천장이라 로그에 남고, `OOMKilled`는 컨테이너의 한도라 `Last State`에만 남는다.
- 프로브는 `/actuator/health`가 아니라 readiness와 liveness의 주소에, 관리 포트가 아니라 손님이 오는 포트에 묻는다.
- preStop과 스프링이 기다리는 시간을 더한 값이 유예 시간보다 작아야 한다. `ENTRYPOINT`는 대괄호로 적고, 옵션은 `JAVA_TOOL_OPTIONS`로 넣는다.
:::

## 다음 챕터

[용어 사전](/study/kubernetes/appendix-glossary)은 본문에 나온 말의 뜻을 한 문장씩 모은 것이다. 읽다가 막힌 낱말이 있을 때 찾아본다.
