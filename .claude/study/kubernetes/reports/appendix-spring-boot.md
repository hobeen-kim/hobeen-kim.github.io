# 부록 appendix-spring-boot 보고

## 쓴 파일

- docs/_study/kubernetes/appendix-spring-boot.md (본문 420줄, 접힌 코드와 매니페스트를 빼면 307줄. 면접 질문 3, 확인 문제 없음)
- docs/_study/kubernetes/_diagrams/appendix-spring-boot-layers.py, -memory.py, -ports.py, -shutdown.py 와 light, dark PNG 여덟 장(모두 눈으로 확인)

## 실행해서 확인한 것

환경: 실습 도커 29.2.1, 실습 클러스터 1.37.0. Spring Boot 4.2.1, Gradle 9.9.4, Temurin 25.0.5(`eclipse-temurin:25-jre`, 우분투 26.04). 앱은 start.spring.io에서 받은 빈 프로젝트에 컨트롤러 하나(`/`, `/slow`, `/leak`)를 더했다. 지시에는 화면 하나였지만 메모리와 종료를 보이려고 farm-api에 있던 주소 둘을 옮겨 왔다.

- 1절 이미지: 인사말에 느낌표 하나를 더한 두 판을 `registry:3`에 올려 층의 크기를 매니페스트에서 읽었다. 통째 jar는 20,279,180바이트, 나눈 것은 2,962바이트가 새로 올라갔다. `dependencies` 층은 20,024,398바이트로 두 판이 같다. `spring-boot-loader`와 `snapshot-dependencies`는 빈 층이다.
- 1절 뜨는 시간(초, 세 번, 메모리 512m): 통째 1.6, 2.3, 3.8 / 나눈 것 1.4, 1.5, 4.2 / AOT 0.91, 0.94, 1.03. CPU 0.5개: 6.7, 8.9, 9.4 / 7.0, 8.0, 11.2 / 3.2, 3.5, 4.0. 본문은 가운데 값이다. `process running for`를 읽었다. 여럿이 쓰는 가상 머신이라 비율만 믿는다. AOT 층은 14.4MB다.
- 2절 힙과 GC: JDK 25와 27로 여덟 가지 한도를 모두 돌렸다. 사실 파일 3.6의 표와 같다.
- 2절 메모리 채우기: 한도 512Mi 파드에서 `/leak?mb=30`을 거듭 보냈다. 25% 245~280Mi, 60% 415~421Mi, 75% 511Mi에서 `OutOfMemoryError`, 85%는 `OOMKilled`(137). 75%를 채운 채 `/slow?s=2` 60개를 한꺼번에 보내면 두 번 다 죽었고, 60%는 449Mi로 버텼다. 붐빌 때 관리 포트까지 켠 앱을 25%로 다시 재니 335Mi(힙 밖 170Mi쯤)였다.
- 2절 `ExitOnOutOfMemoryError`: 종료 코드 3, 재시작 1.
- 3절: `spring-boot-starter-jdbc`와 PostgreSQL 드라이버를 넣은 확인용 이미지에 없는 호스트를 주고 세 주소를 물었다(503, 200, 200). 관리 포트 8081, `SERVER_TOMCAT_THREADS_MAX=2`, `/slow?s=20` 둘로 8081은 UP, `8080/readyz`와 `8080/`은 시간 초과, 20초 뒤 다시 200.
- 4절: preStop 5초, 유예 30초, `/slow?s=45`. 기본 30초는 30초 만에 137, 20초로 줄이면 25초 만에 143. 셸로 감싼 `ENTRYPOINT`는 1번이 `/bin/sh -c`이고 11초에 137, `exec`를 붙이면 곧바로 143.
- 5절: 글의 매니페스트를 다시 꺼내 넣었고 복제본 둘이 떴다. startup과 liveness 블록도 끼워 넣어 확인했다. `/tmp` 볼륨 없이 읽기 전용으로 띄우면 `Unable to create tempDir`로 죽는 것도 확인했다.

## 고친 사실과 근거

- 사실 파일은 Spring Boot 문서의 예를 따라 바탕을 `bellsoft/liberica-openjre-debian:25-cds`로 적었다. 부록은 `eclipse-temurin:25-jre`를 쓴다. 메모리 실험과 같은 이미지이고, AOT 캐시도 이 이미지로 잘 만들어졌다.
- `USER 10001:10001`로 구워도 쿠버네티스에서는 그룹이 0이다. 도커에서는 gid 10001, 파드에서는 `/proc/1/status`의 `Gid`가 0이었다. 부록에는 쓰지 않았다(아래 "다른 장").
- 문서는 붙임표를 지운 `SPRING_LIFECYCLE_TIMEOUTPERSHUTDOWNPHASE`만 말하지만, 4.2.1에서는 붙임표를 밑줄로 바꾼 `…_TIMEOUT_PER_SHUTDOWN_PHASE`도 들었다. 본문에는 문서의 규칙만 썼다.
- `management.endpoint.health.probes.enabled`의 기본값은 3.5 문서에서 false, 지금 문서에서 true다.
- 우아한 종료의 기본값 `graceful`(3.4부터)과 30초, `layertools`가 없어진 판(4.1), JEP 523을 공식 문서에서 다시 확인했다.

## 본문에서 빼고 부록에만 남긴 것

없음

## 확인하지 못한 사실

- `bootBuildImage`는 돌려 보지 않았다. 빌더 이미지가 커서 받지 않았고, "시작하기 전에" 상자에 밝혔다. 힙 셈은 Paketo 문서의 것이다.
- 힙의 비율 60과 75는 이 작은 앱의 실험에서 잡은 글쓴이의 권고다. 본문에도 그렇게 적었다.
- 롤아웃하는 동안 실패한 요청 세기(18장의 `load.py`)는 세 번 해 보았으나 클러스터가 붐벼 결과를 얻지 못했다. 본문에 그런 주장은 없다.
- 실무 앱에서 힙 밖이 얼마나 되는지는 재지 않았다.

## 사전에 넣을 용어

- 힙(heap): 자바가 객체를 담아 두는 메모리. JVM이 뜰 때 최대 크기를 정한다. (부록 appendix-spring-boot)
- 가비지 컬렉션(GC): 다 쓴 객체를 힙에서 치우는 일. (부록 appendix-spring-boot)
- 액추에이터(Actuator): 스프링 부트 앱의 상태를 HTTP로 알려 주는 덧붙이. (부록 appendix-spring-boot)
- AOT 캐시: 앱이 뜨면서 하는 클래스 읽기와 확인을 미리 해 둔 파일. (부록 appendix-spring-boot)

## 다른 장이 맞춰야 하는 것

- 새로 정한 이름: 앱과 디플로이먼트와 서비스 `spring-api`, 이미지 `spring-api:1.0`, 컨피그맵 `spring-config`, 파일 `spring-api.yaml`, 패키지 `example.saessak`, 관리 포트 8081.
- 6장 4절: "그룹까지 바꾸려면 `USER 10001:10001`로 적는다"는 도커에서만 맞다. 실습 클러스터에서는 그룹이 0으로 돌았다. 파드에서 그룹까지 바꾸려면 `runAsUser`와 `runAsGroup`을 함께 적어야 한다. 45장이 한 문장으로 받아 주면 좋다.
- 45장: 파드 `securityContext`에 `runAsGroup`만 적고 `runAsUser`를 빼면 `user group "10001" is specified without user`로 샌드박스가 만들어지지 않는다(1.37.0, containerd 2.3.4).
- 6, 19, 25장이 이 부록에 넘긴 약속(층과 메모리, 프로브, 한도와 힙)은 모두 지켰다. 18장에는 이 부록을 가리키는 링크가 없다. 4절 "하던 요청은 끝까지"에 한 문장을 걸 만하다.
- appendix-glossary: 부록 끝의 "다음 챕터"가 용어 사전을 한 문장씩 모은 쪽이라고 소개한다.

## 남긴 린트 항목과 이유

ERROR 0, WARN 0.

## 치운 것과 남은 것

- 네임스페이스 `spring`, 컨테이너, 받은 자바 이미지, 노드에 넣은 이미지를 지웠다.
- 실습 도커의 빌드 캐시는 여럿이 함께 쓰는 것이라 두었다.
- 앱의 소스와 실험 기록은 {임시 폴더}/lab/work/spring 에 있다(89MB).
- 2026-12-28 23:01(한국 시각)쯤 가상 머신의 부하가 190까지 올라 컨트롤러 매니저가 한 번 다시 시작했고, 23:04에 제자리로 돌아왔다. 내 롤아웃과 부하 시험도 그때 돌고 있었다. 그 사이에 얻은 다른 장의 출력이 이상하면 다시 얻는다. 이 부록의 출력은 모두 그 전에 얻은 것이다.
