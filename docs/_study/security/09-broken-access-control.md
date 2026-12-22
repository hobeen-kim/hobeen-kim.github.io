---
title: "남의 데이터가 열린다"
description: "주소의 번호를 바꾸면 남의 서류가 열리던 사고를 따라가며 로그인 확인과 권한 확인이 어떻게 다른지 가르고, 새싹농장 API를 고쳐 두 사람의 토큰으로 시험한다."
date: 2026-12-22
tags: [보안, 접근 제어, 권한, API]
prev: /study/security/08-secrets-and-leftover-access
next: /study/security/10-injection-rce
---

# 남의 데이터가 열린다

::: info 학습 목표
- 로그인 확인과 권한 확인이 저마다 답하는 물음을 구분해 설명할 수 있다.
- API 하나를 놓고 남의 자료, 관리자 기능, 감춰야 할 칸 가운데 무엇이 열릴 수 있는지 짚을 수 있다.
- 조회 조건에 보는 사람을 넣어 남의 자료가 나오지 않게 고칠 수 있다.
- 두 사람의 토큰으로 서로의 자료를 불러 보는 시험을 만들 수 있다.
:::

8장의 공격자는 남의 열쇠를 손에 넣고 들어왔다. 이번에는 열쇠가 필요 없는 사고다.

웹 서비스의 주소에는 흔히 번호가 들어 있다. 내 작업 기록이 `/worklogs/102`에 있다면 `/worklogs/101`에는 무엇이 있을까? 남의 기록이라면 열리지 않아야 한다. 그런데 그대로 나오는 서비스가 있다. 이때 공격자가 한 일은 숫자 하나를 고쳐 적은 것뿐이다.

## 1. 주소의 번호를 바꿨더니

미국의 퍼스트 아메리칸(First American)은 부동산 거래에 필요한 보험을 파는 회사다. 집 한 채가 팔릴 때마다 서류가 쌓이고, 그 안에는 주민등록번호 격인 사회보장번호나 계좌 정보처럼 남이 보면 안 되는 것도 섞여 있다. 거래에는 사는 사람과 파는 사람 말고도 중개인과 은행이 얽힌다. 그래서 2014년 10월, 회사는 사내 프로그램 이글프로(EaglePro)에 서류를 함께 보는 기능을 더했다. 직원이 서류를 고르면 프로그램이 링크를 만들어 상대에게 메일로 보내 주었다.

링크를 받은 사람은 가입하지 않고도 서류를 열 수 있었다. 편리한 대신, 링크는 여는 사람이 누구인지 묻지 않았고 언제까지 통하는지도 정해져 있지 않았다. 주소에는 서류의 번호가 그대로 보였다. 이 번호를 다른 번호로 바꾸면 [아무 상관 없는 거래의 서류가 열렸다](https://www.dfs.ny.gov/system/files/documents/2024/10/ea20231127_co_first_american.pdf).

회사는 이것을 스스로 먼저 찾아냈다. 2018년 12월, 보안팀이 늘 하던 모의해킹으로 이글프로를 공격자처럼 두드려 보다가 발견했다. 보고서는 되도록 빨리 고치라고 적었다. 그런데 그 안에는 이런 문장도 있었다. 이번에 열어 본 서류에는 개인정보가 없었지만 다른 서류에는 있을지 모르니 앱 담당자가 더 알아보라는 것이었다.

더 알아보는 일은 일어나지 않았다. 뉴욕주의 금융 감독 기관이 제재에 들어가며 낸 [문서](https://www.dfs.ny.gov/industry_guidance/enforcement_discipline/ea20200721_first_american_statement_notice)를 보면 까닭이 여럿 겹쳤다. 보안팀이 열어 본 서류는 열 건뿐이었다. 회사의 위험 평가에서 이글프로는 개인정보가 없는 앱으로 잘못 분류되어 있었다. 문제를 할 일 목록에 옮겨 적는 사이 심각한 정도까지 "낮음"으로 바뀌었다.

다섯 달 뒤인 2019년 5월, 한 기자가 같은 구멍을 찾아 회사에 연락하고 나서야 밖에서 들어오는 길이 닫혔다. 기자가 밝힌 바로는 8억 8,500만 건의 서류가 열려 있었다. 이것은 닿을 수 있던 양이다. 실제로 읽힌 양은 회사도 다 알지 못한다. 접속 기록이 마지막 열한 달 치만 남아 있었기 때문이다. 거기에만도 자동으로 훑는 프로그램들이 35만 건 넘게 열어 본 흔적이 있었다. 회사는 구멍을 막고 보안 절차를 고친 다음, 2023년에 감독 기관과 과징금 100만 달러에 합의했다.

![로그인도 만료도 없는 링크, 번호를 바꾸면 열리는 저장소, 고쳐지지 않은 다섯 달과 단계마다 끊을 수 있던 자리](/images/study-security/09-first-american-chain-light.png)
![로그인도 만료도 없는 링크, 번호를 바꾸면 열리는 저장소, 고쳐지지 않은 다섯 달과 단계마다 끊을 수 있던 자리](/images/study-security/09-first-american-chain-dark.png)

공격자가 확인된 사고가 아니어서 [2장](/study/security/02-attack-chain)에서 본 세 단계로 그렸다. 가운데 고리를 눈여겨보자. 직원이 고른 것은 서류 몇 장이었는데, 링크가 열 수 있던 것은 저장소 전체였다. 새싹농장이 기록을 바깥 사람과 나눈다면 링크 하나에 기록 하나만 묶고, 며칠 뒤에 끝나게 만든다.

마지막 고리는 보고서를 받은 사람의 자리에 앉아 보면 낯설지 않다. 개인정보가 없다는 앱이고, 보고서도 개인정보는 보지 못했다고 하고, 목록에는 급하지 않다고 적혀 있다. 할 일이 쌓여 있는데 이것부터 집어 들 까닭이 없다. "아직 모른다"가 "없다"로 읽힌 셈이다(추론). 그래서 새싹농장은 점검에서 나온 문제마다 고칠 날과 맡을 사람을 함께 적는다. 급해 보이지 않는 일도 그러면 잊히지는 않는다. 찾고도 고치지 못한 일은 [30장](/study/security/30-secure-by-design)에서 다시 다룬다.

## 2. 로그인만 확인하면

이글프로의 링크에 로그인을 붙였다면 막혔을까? 같은 생각을 먼저 해 본 회사가 있다. 운동 기구와 온라인 수업을 파는 펠로톤(Peloton)이다. 2021년 1월, 보안 회사의 연구자가 로그인하지 않아도 회원 정보를 내주는 API를 찾아 알렸다. 나이와 성별, 위치, 운동 기록이 나왔고, 비공개로 설정해 둔 회원도 예외가 아니었다.

두 주쯤 뒤 그 API에 로그인이 붙었다. 그런데 펠로톤에는 누구나 가입할 수 있다. 가입해서 로그인한 사람에게는 [남의 정보가 여전히 보였다](https://www.pentestpartners.com/security-blog/tour-de-peloton-exposed-user-data/). 석 달이 지나 기자가 대신 묻자 이레 안에 대부분 고쳐졌다. 연구자가 찾아낸 문제였고, 실제로 나쁘게 쓰였는지는 확인되지 않았다.

첫 수정은 "누구인가"를 물었다. 물어야 할 것이 하나 더 있었다. "이 사람이 이 자료를 봐도 되는가?" 앞의 물음에 답하는 일을 인증, 뒤의 물음에 답하는 일을 인가라고 한다([OAuth 스터디 3장](/study/oauth/03-authn-vs-authz)). 누가 무엇에 닿을 수 있는지를 정하고 지키게 하는 일은 통틀어 **접근 제어**(access control)라고 부른다.

![로그인만 묻는 API는 준호에게 민지의 기록을 내주고, 하나를 더 묻는 API는 그 앞에서 막는 모습](/images/study-security/09-two-questions-light.png)
![로그인만 묻는 API는 준호에게 민지의 기록을 내주고, 하나를 더 묻는 API는 그 앞에서 막는 모습](/images/study-security/09-two-questions-dark.png)

준호는 민지의 농장에서 일하는 작업자다. 새싹농장에 로그인하면 출입증 노릇을 하는 토큰을 받고, 앱은 요청마다 이 토큰을 함께 보낸다. 준호의 토큰은 진짜이므로 첫 물음은 언제나 통과한다. 그림의 윗줄처럼 물음이 하나뿐인 API라면, 준호가 민지의 기록 번호를 적어 보내도 그대로 내준다.

첫 물음은 프레임워크가 대신 물어 준다. 토큰이 진짜인지는 어느 서비스에서나 같은 방법으로 확인하기 때문이다. 둘째 물음은 그럴 수 없다. 101번 기록이 누구의 것이고 작업자에게 어디까지 보여 줄지는 새싹농장만 안다. 미국과 호주의 보안 기관이 함께 낸 [권고문](https://www.cisa.gov/news-events/cybersecurity-advisories/aa23-208a)도 이런 실수는 서비스마다 사정이 달라 라이브러리 하나로 막을 수 없다고 적었다.

더 곤란한 것은 빠뜨려도 티가 나지 않는다는 점이다. 준호의 화면에는 준호가 볼 수 있는 기록만 나오므로, 화면을 눌러 보는 시험은 늘 통과한다. 그만큼 흔한 실수이기도 하다. 비영리 단체 OWASP가 웹 앱의 위험에 순위를 매긴 [Top 10](https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/)에서 접근 제어 실패는 2021년판에 이어 2025년판에서도 1위다.

그렇다면 번호를 짐작할 수 없는 긴 값으로 바꾸면 되지 않을까? 도움은 된다. 번호를 차례로 훑을 수 없게 되기 때문이다. 앞의 권고문도 UUID 같은 무작위 값을 쓰라고 권하지만, 그것을 보안 기능으로 쓰지는 말라고 덧붙인다. 주소는 비밀로 남지 않는다. 메일로 전해지고, 로그에 적히고, 검색에 걸린다. 이글프로의 서류 가운데에도 보안팀이 Google 검색으로 찾아 연 것이 있었다. 문패를 떼면 집을 찾기 어려워질 뿐, 문이 잠기지는 않는다.

## 3. 세 갈래의 실수

둘째 물음이 빠지는 자리는 크게 셋이다. 새싹농장 API에서 하나씩 찾아보자.

첫째는 남의 자료다. 기록 하나를 여는 주소 `/worklogs/101`에서 번호만 바꾸면 남의 기록이 나온다. 이글프로가 여기에 든다. 2025년 말에는 미국의 복지 급여 대행사 나비아(Navia)에서도 누군가 API로 가입자 자료를 3주 넘게 읽어 갔다. 2018년 것까지 [270만 건](https://www.hca.wa.gov/about-hca/news/announcements/navia-notifies-hca-security-breach-affecting-pebb-and-sebb-members)이었다. 고객사 한 곳이 직원에게 보낸 통지서를 [전한 보도](https://www.theregister.com/security/2026/03/24/hackerone-slams-supplier-over-delayed-breach-notice/5229840)에 따르면, 자료마다 해야 할 권한 확인이 빠져 있었다.

둘째는 관리자 기능이다. 운영 담당 소라가 고객 문의를 처리할 때 쓰는 `/admin/worklogs/101`이 있다고 하자. 준호의 화면에는 이리로 가는 단추가 없다. 그래도 주소를 아는 사람이 직접 부르면 요청은 서버에 닿는다. 단추를 감추는 것은 화면이 하는 일이고, 막는 것은 서버가 해야 하는 일이다.

셋째는 감춰야 할 칸이다. 준호가 자기가 적은 102번 기록을 연다. 볼 자격이 있는 기록이다. 그런데 응답에 `ownerMemo`라는 칸이 함께 실려 온다. 농장주가 혼자 보려고 적어 둔 메모다. 화면에는 나오지 않지만 브라우저의 개발자 도구를 열면 그대로 보인다. 반대 방향도 있다. 기록을 고치는 요청에 적은 사람 칸을 끼워 보냈는데 그대로 저장된다면, 기록의 주인이 다른 사람으로 바뀐다.

셋을 나란히 적으면 이렇다.

| 갈래 | 새싹농장에서 | 빠진 물음 |
|---|---|---|
| 남의 자료 | `/worklogs/101` | 이 기록을 봐도 되나 |
| 관리자 기능 | `/admin/worklogs/101` | 이 기능을 써도 되나 |
| 감춰야 할 칸 | 응답 속 `ownerMemo` | 이 칸까지 봐도 되나 |

셋 다 로그인은 제대로 확인했는데 그다음 물음이 빠졌다. OWASP가 API만 따로 모은 [위험 목록](https://api-security.owasp.org/editions/2023/en/0x11-t10/)에서는 이 셋이 차례로 1번, 5번, 3번이다. 사고 보고서를 읽다 보면 첫째 갈래를 BOLA나 IDOR라고 적은 것을 자주 만난다. 둘 다 번호를 바꿔 남의 자료에 닿게 되는 실수를 가리킨다.

## 4. 코드로 막기

세 갈래가 다 들어 있는 작은 API를 만들어 돌려 보았다. Spring Boot 4.2.1과 Kotlin이고, 데이터베이스는 메모리에 두는 H2다. 101번은 민지가 적은 품삯 기록이고 102번은 준호가 적은 제초 기록이다. 지킬 규칙은 하나다. 기록은 적은 사람과 그 농장의 주인만 본다.

### 고치기 전

기록 하나를 여는 함수부터 본다.

```kotlin
@GetMapping("/worklogs/{id}")
fun get(@PathVariable id: Long): WorkLog =
    workLogs.findByIdOrNull(id) ?: throw ResponseStatusException(NOT_FOUND)
```

토큰 없이 부르면 401로 거절되니 로그인은 확인하고 있다. 그런데 이 함수는 누가 불렀는지를 한 번도 쓰지 않는다. 준호의 토큰으로 101번을 부르면 이렇게 나온다. 읽기 쉽게 줄만 나눴다.

```json
{ "id": 101,
  "farm": { "id": 1, "name": "민지네 농장", "owner": "minji" },
  "writer": "minji",
  "content": "9월 품삯을 계산했다",
  "ownerMemo": "다음 달부터 하루 줄인다" }
```

남의 기록이 나왔고, 농장주의 메모까지 딸려 왔다. 데이터베이스에서 꺼낸 것을 그대로 돌려주었기 때문이다.

### 조회 조건에 보는 사람을 넣는다

기록을 꺼낸 다음 주인인지 견주는 코드를 붙여도 막을 수는 있다. 하지만 함수마다 붙여야 하고, 하나를 잊어도 아무도 알려 주지 않는다. 그래서 꺼내는 질의 안에 보는 사람을 넣는다.

```kotlin
interface WorkLogRepository : Repository<WorkLog, Long> {

    @Query("""
        select w from WorkLog w
        where w.id = :id and (w.writer = :me or w.farm.owner = :me)
    """)
    fun findVisible(id: Long, me: String): WorkLog?
}
```

```kotlin
@GetMapping("/worklogs/{id}")
fun get(@PathVariable id: Long, me: Authentication): WorkLogView =
    workLogs.findVisible(id, me.name)?.toView()
        ?: throw ResponseStatusException(NOT_FOUND)
```

`me.name`은 토큰에 적힌 사용자 번호(`sub`)다. 보는 사람이 누구인지는 언제나 토큰에서 얻는다. 주소나 본문으로 받으면 그 값도 바꿔 보낼 수 있다. `JpaRepository`가 아니라 `Repository`를 물려받은 것도 일부러 그랬다. 여기에는 미리 만들어진 함수가 하나도 없어서, 주인을 묻지 않는 `findById`를 누가 무심코 쓰려 해도 컴파일이 되지 않는다.

![고치기 전에는 데이터베이스가 민지의 기록을 꺼내 주고, 고친 뒤에는 준호가 볼 수 있는 것이 없어 404가 되는 흐름](/images/study-security/09-before-after-light.png)
![고치기 전에는 데이터베이스가 민지의 기록을 꺼내 주고, 고친 뒤에는 준호가 볼 수 있는 것이 없어 404가 되는 흐름](/images/study-security/09-before-after-dark.png)

달라진 곳은 6번이다. 데이터베이스가 민지의 기록을 꺼내지 않으므로 API에는 돌려줄 것이 없다. 준호가 자기 기록인 102번을 부르면 전처럼 열리고, 농장주인 민지가 불러도 열린다. 여러 건을 내주는 목록도 같은 조건으로 뽑는다.

조건이 "내가 적은 것인가" 하나였다면 민지는 자기 농장에서 준호가 적은 기록을 보지 못했을 것이다. 물어야 할 것은 "내 것인가"가 아니라 이 사람과 이 자료가 어떤 사이인가다. 지금은 적은 사람과 농장주뿐이라 질의 한 줄로 끝난다. 작업반장, 함께 농사짓는 이웃 농장, 하루만 일하는 사람이 더해지면 조건은 금세 얽힌다. 그때는 관계를 따로 모아 두고 물어보는 방법이 있다. Google이 쓰는 방식은 [Zanzibar 스터디](/study/zanzibar/)에, 같은 생각을 옮긴 공개 도구를 쓰는 법은 [SpiceDB 스터디](/study/spicedb/)에 있다.

토큰에는 앱이 허락받은 범위인 스코프와 사용자의 역할도 들어 있다. 그것으로 거르는 일은 [OAuth 스터디 20장](/study/oauth/20-spring-resource-server)이 다룬다. 스코프와 역할은 작업 기록이라는 종류를 다뤄도 되는지까지만 답한다. 그 가운데 어느 기록인지는 여기처럼 따로 물어야 한다.

### 없다고 할까, 막았다고 할까

볼 수 없는 기록에는 무엇이라고 답할까? HTTP에는 막았다는 뜻의 403과 없다는 뜻의 404가 있다. 그런데 403은 있기는 하다는 말이기도 하다. 번호를 바꿔 가며 불러 보면 어느 번호에 기록이 있는지 알아낼 수 있다. 그래서 앞의 코드는 없는 번호와 똑같이 404로 답한다. HTTP 규격도 [감추고 싶으면 그렇게 답해도 된다](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.4)고 하고, GitHub도 볼 수 없는 비공개 저장소를 [없다고 답한다](https://docs.github.com/en/rest/using-the-rest-api/troubleshooting-the-rest-api).

403은 있다는 것을 이미 아는 사람에게 쓴다. 민지는 준호의 기록을 볼 수 있지만, 적은 사람이 아니므로 고칠 수는 없다고 하자. 이때 404로 답하면 방금 읽은 기록이 사라졌다는 말이 된다. 그래서 고치는 함수는 두 경우를 나눠 답한다.

```kotlin
@Transactional
@PutMapping("/worklogs/{id}")
fun update(
    @PathVariable id: Long, @RequestBody edit: WorkLogEdit, me: Authentication,
): WorkLogView {
    val log = workLogs.findVisible(id, me.name)
        ?: throw ResponseStatusException(NOT_FOUND)    // 볼 수 없는 기록
    if (log.writer != me.name)
        throw ResponseStatusException(FORBIDDEN)       // 보이지만 고칠 수는 없는 기록
    log.content = edit.content
    return log.toView()
}
```

볼 수 없으면 404, 보이지만 할 수 없으면 403이다. 고치는 함수도 읽을 때 쓴 `findVisible`을 그대로 지난다. 읽는 함수만 고치고 쓰는 함수를 잊는 일이 흔한데, 문을 하나로 모아 두면 잊기가 더 어렵다.

### 보여 줄 칸과 받을 칸을 따로 적는다

앞의 두 함수가 돌려주고 받는 모양은 이렇게 생겼다.

```kotlin
data class WorkLogView(val id: Long, val writer: String, val content: String)
data class WorkLogEdit(val content: String)
```

응답에는 보여 줄 칸만, 고치는 요청에는 고칠 수 있는 칸만 두었다. 준호의 토큰으로 102번을 다시 부르니 `ownerMemo`가 사라졌다. 고치는 요청에 `writer`를 끼워 보냈을 때도 받을 자리가 없어 그냥 버려졌다. 나중에 테이블에 칸이 늘어도 여기에 적지 않으면 나가지 않는다. 농장주에게 메모를 보여 줄 화면이 필요하면, 메모까지 담은 모양을 따로 만든다.

### 적지 않은 주소는 닫아 둔다

어느 주소에 누가 들어올 수 있는지는 한곳에 모아 적는다. 앞의 권고문은 이때 기본값을 거부로 두라고 한다.

```kotlin
authorizeHttpRequests {
    authorize("/worklogs/**", authenticated)
    authorize("/admin/**", hasRole("admin"))
    authorize("/error", permitAll)      // 오류를 답할 때 서버가 안에서 거치는 주소
    authorize(anyRequest, denyAll)      // 여기 적지 않은 주소는 닫혀 있다
}
```

마지막 줄이 그 기본값이다. 새 주소를 만들고 규칙을 깜빡하면 열리는 대신 닫힌다. 새는 것은 아무도 알려 주지 않지만, 안 열리는 것은 누군가 바로 알려 준다.

바로 윗줄의 `/error`는 잊기 쉽다. Spring Boot는 404 같은 오류를 답할 때 서버 안에서 이 주소로 요청을 한 번 더 보낸다. 이 줄을 빼고 서버를 띄워 보았더니, 앞에서 없는 번호와 똑같이 404로 답하게 한 것이 모두 403으로 바뀌어 나갔다.

관리자 기능은 여기서 한 걸음 더 나간다. 관리자 계정 하나로 모두의 자료가 열리기 때문이다. 역할을 확인하더라도 인터넷 어디서나 열리는 화면이라면, 그 계정의 비밀번호 하나가 모두의 자물쇠가 된다. 그래서 새싹농장은 소라가 쓰는 운영 화면을 고객이 쓰는 API에서 떼어 따로 띄운다. 회사의 망에서만 닿게 하고, 로그인에는 [7장](/study/security/07-mfa-bypass-passkey)의 Passkey를 쓴다. 이 문이 밖으로 열려 있던 사고를 6절에서 본다.

## 5. 시험으로 잡기

고쳤으니 끝일까? 석 달 뒤 누군가 새 주소를 만들면 같은 실수가 되살아날 수 있다. 화면을 눌러 보는 시험으로는 잡히지 않는다는 것도 2절에서 보았다. 그래서 준호의 토큰으로 민지의 것을 일부러 불러 보는 시험을 만든다. OWASP도 [두 사람을 만들어 서로의 것을 불러 보라](https://cheatsheetseries.owasp.org/cheatsheets/Insecure_Direct_Object_Reference_Prevention_Cheat_Sheet.html)고 권한다.

```kotlin
/** 번호를 받는 주소를 모두 얻는다. 사람이 적지 않고 서버에게 묻는다 */
fun addresses() = mapping.handlerMethods.keys.flatMap { info ->
    val methods = info.methodsCondition.methods.ifEmpty { setOf(RequestMethod.GET) }
    methods.flatMap { method -> info.patternValues.map { path -> "$method $path" } }
}.filter { "{" in it }

@ParameterizedTest(name = "{0}")
@MethodSource("addresses")
fun `준호의 토큰으로 민지의 기록을 부른다`(address: String) {
    val (method, path) = address.split(" ")
    val status = call(method, path.replace("{id}", "101"), "junho")
    assertTrue(status == 403 || status == 404, "열렸다: 응답 $status")
}
```

`mapping`은 Spring이 주소와 함수를 짝지어 둔 표다. 시험할 주소를 사람이 적지 않고 이 표에서 얻는 것이 요령이다. 누군가 번호를 받는 주소를 새로 만들면 그 주소도 저절로 시험에 들어온다. `call`은 그 사람의 토큰을 단 요청을 보내고 응답의 번호를 돌려주는 짧은 함수다.

::: details 시험의 나머지 코드
```kotlin
@SpringBootTest
@AutoConfigureMockMvc
@Transactional                                   // 시험이 고치고 지운 것은 시험마다 되돌린다
@TestInstance(TestInstance.Lifecycle.PER_CLASS)
class OtherPersonsRecordTest(
    @Autowired val mvc: MockMvc,
    @Autowired val mapping: RequestMappingHandlerMapping,
) {
    fun call(method: String, path: String, user: String): Int = mvc.perform(
        request(HttpMethod.valueOf(method), path)
            .with(jwt().jwt { it.subject(user) })
            .contentType(MediaType.APPLICATION_JSON)
            .content("""{"content":"고쳐 본다"}"""),
    ).andReturn().response.status

    // 본문의 addresses()와 두 시험이 여기에 들어간다
}
```

`jwt()`는 Spring Security가 시험용으로 주는 함수다. 서명과 만료는 확인하지 않고, 이 사람의 토큰이 왔다고 쳐 준다. 그래서 토큰을 내주는 서버 없이도 권한만 떼어 시험할 수 있다.
:::

고치기 전의 코드에 이 시험을 돌린 결과다. 필요한 글자만 남겼다.

```text
"DELETE /worklogs/{id}" FAILED       열렸다: 응답 204
"GET /admin/worklogs/{id}" FAILED    열렸다: 응답 200
"GET /worklogs/{id}" FAILED          열렸다: 응답 200
"PUT /worklogs/{id}" FAILED          열렸다: 응답 200
```

준호가 민지의 기록을 지울 수도 있었다. 고친 코드에서는 넷 모두 통과한다. 여기에 확인을 빠뜨린 새 주소 `/worklogs/{id}/photos`를 더해 보았다. 시험은 건드리지 않았는데 그 주소만 실패로 잡혔다. `{fieldId}`처럼 이름이 다른 번호를 받는 주소도 말없이 지나가지 않는다. 어느 번호로 부를지 시험에 적어 줄 때까지 실패한다.

그런데 이 시험만 있으면 아무에게도 열어 주지 않는 API도 통과한다. 볼 수 있는 사람에게는 열리는지도 함께 시험한다.

```kotlin
@Test
fun `볼 수 있는 사람에게는 열린다`() {
    assertEquals(200, call("GET", "/worklogs/102", "junho"))   // 적은 사람
    assertEquals(200, call("GET", "/worklogs/102", "minji"))   // 농장의 주인
}
```

이 시험이 보지 못하는 것도 있다. 번호가 주소가 아니라 본문에 들어 있는 요청, 여러 건을 한꺼번에 내주는 목록과 내려받기는 걸리지 않는다. 이런 것은 손으로 적어 보탠다.

시험은 우리가 아는 서버에만 걸 수 있다는 한계도 있다. 호주 통신사 옵터스(Optus)는 2022년에 고객 자료를 크게 잃었다. 규제 기관은 회사가 본 사이트의 권한 확인 오류를 고치면서, 쓰지 않고 남겨 둔 API에 있던 같은 오류는 놓쳤다고 [주장한다](https://www.itnews.com.au/news/optus-breach-allegedly-enabled-by-access-control-coding-error-608985). 회사는 법원에서 다투고 있다. 어느 쪽이 맞든 할 일은 분명하다. 인터넷에 열어 둔 주소의 목록을 한 장 만들고, 쓰지 않는 것은 내린다.

## 6. 알아채기

막지 못한 자리가 남아 있었다면, 누군가 훑고 간 흔적은 번호의 모양에 드러난다. 사람이 일하면서 여는 번호는 띄엄띄엄하고, 훑는 프로그램이 여는 번호는 줄지어 올라간다. 아래 그림은 그 모양을 보이려고 지어낸 값으로 그렸다.

![사람이 연 회원번호는 흩어져 있고, 차례로 훑은 회원번호는 한 줄로 올라가는 모습](/images/study-security/09-scan-pattern-light.png)
![사람이 연 회원번호는 흩어져 있고, 차례로 훑은 회원번호는 한 줄로 올라가는 모습](/images/study-security/09-scan-pattern-dark.png)

2025년 6월, 초등교사용 서비스를 운영하는 아이스크림미디어에서 오른쪽 그림 같은 일이 있었다. 누군가 관리자 페이지에 로그인해 회원번호를 하나씩 바꿔 가며 여덟 시간 동안 [46만 번쯤](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12700) 조회했다. 1초에 열여섯 번꼴이다. 약 45만 건이 나갔다. 관리자 페이지는 회사 밖에서도 열렸고 안전한 인증수단이 없었다. 신호가 없지는 않았는데 아홉 달 동안 대응이 없었다. 신호를 어떻게 읽을지는 [27장](/study/security/27-detection)의 이야기이고, 여기서는 읽을 만한 신호가 남게 만든다.

새싹농장은 거절한 요청도 남긴다. 밖으로는 없는 번호와 남의 번호에 똑같이 404로 답하지만, 우리 로그에는 둘을 나눠 적어야 한다. 4절에서 되풀이되던 조회를 함수 하나로 모으고 그 안에서 한 줄을 남겼다.

```kotlin
private fun visible(id: Long, me: Authentication): WorkLog =
    workLogs.findVisible(id, me.name) ?: run {
        if (workLogs.existsById(id)) audit.warn("denied worklog={} user={}", id, me.name)
        throw ResponseStatusException(NOT_FOUND)
    }
```

준호의 토큰으로 101번을 부르니 응답은 404인데 로그에는 `denied worklog=101 user=junho`가 찍혔다. 화면에는 남의 번호로 가는 단추가 없으니, 한 사람에게서 이런 줄이 몇 개만 쌓여도 들여다볼 까닭이 된다.

관리자 계정은 이 방법으로 잡히지 않는다. 무엇이든 볼 수 있어서 거절되는 일이 없기 때문이다. 이쪽은 양을 본다. 소라가 문의를 처리하며 하루에 여는 회원이 많아야 수십 명이라면, 한 시간에 백 명을 넘길 때 멈추고 까닭을 묻게 한다. 아이스크림미디어에서 이런 한도가 있었다면 첫 몇 초에 걸렸을 것이다(추론).

::: tip 오늘 할 수 있는 것
- 시험용 계정을 둘 만들고, 한쪽에서 연 주소를 다른 쪽에서 그대로 열어 본다. 보기만이 아니라 고치기와 지우기도 해 본다.
- `git grep -nE 'findById(OrNull)?\('`를 돌려, 주인을 묻지 않고 번호로만 꺼내는 자리를 모두 찾는다.
- 휴대폰의 와이파이를 끄고 운영 화면을 열어 본다. 로그인 화면이 뜬다면 그 문은 인터넷에 열려 있다.
:::

::: tip 핵심 정리
- 로그인은 "누구인가"에 답할 뿐이다. "이 사람이 이 자료를 봐도 되는가"는 자료마다, 요청마다 우리 서버가 따로 물어야 한다.
- 남의 자료, 관리자 기능, 감춰야 할 칸이 그 물음이 빠지는 세 자리다. 빠뜨려도 화면에서는 티가 나지 않는다.
- 꺼내는 질의에 보는 사람을 넣고, 보여 줄 칸을 따로 적고, 적지 않은 주소는 닫아 둔다. 볼 수 없는 것은 404로, 보이지만 할 수 없는 것은 403으로 답한다.
- 두 사람의 토큰으로 서로의 것을 부르는 시험을 두면, 나중에 생긴 주소에서 되살아난 실수도 잡힌다.
:::

::: details 확인 문제
1. 동료가 "`/invoices/2041`은 로그인해야 열리니 괜찮다"고 한다. 무엇을 되묻고, 어떻게 확인하겠는가?
2. 모의해킹 보고서에 "번호를 바꾸면 남의 문서가 열린다. 살펴본 문서에 개인정보는 없었다"고 적혀 있다. 이번 달 할 일은 이미 꽉 차 있다. 어떻게 하겠는가?
3. 준호가 볼 수 없는 기록의 번호로 지우기 요청을 보냈다. 무엇으로 답하고, 로그에는 무엇을 남기겠는가?

**답 가이드**
1. 로그인은 누구인지만 확인한다. 2041번 청구서를 이 사람이 봐도 되는지를 어디에서 묻는지 되묻는다. 확인은 계정 둘로 한다. 한 계정에서 연 주소를 다른 계정의 토큰으로 부르고, 열리면 조회 조건에 보는 사람을 넣는다. 고치기, 지우기, 내려받기도 같은 방법으로 불러 본다.
2. 살펴본 것에 없었다는 말은 나머지는 모른다는 뜻이다. 그 문서함에 무엇이 들어 있는지부터 본다. 개인정보가 하나라도 있으면 고칠 때까지 밖에서 들어오는 길을 닫거나 기능을 끈다. 없더라도 고칠 날과 맡을 사람을 적어 둔다.
3. 준호는 그 기록이 있는지도 알 까닭이 없으므로 404로 답한다. 로그에는 누가 몇 번 기록에 무엇을 하려다 거절됐는지를 남긴다. 없는 번호였는지 남의 번호였는지도 나눠 적어야, 나중에 번호를 훑은 사람을 가려낼 수 있다.
:::

## 다음 챕터

[입력이 명령이 될 때](/study/security/10-injection-rce)에서는 우리가 짠 코드가 자료를 잘못 내주는 데서 그치지 않고, 바깥에서 들어온 입력이 서버에게 명령을 내리게 되는 사고를 다룬다.
