---
title: "도구를 쥔 AI"
description: "말을 걸어 남의 계정을 가져간 상담 도구 사고에서 무엇을 확인하지 않았는지 짚고, 농사 비서의 도구를 좁혀 모델 없이 시험한 다음, 코딩 에이전트의 처음 설정을 확인한다."
date: 2026-12-22
tags: [보안, AI 에이전트, 권한, 샌드박스]
prev: /study/security/22-ai-data-leak
next: /study/security/24-mcp-skills-config
---

# 도구를 쥔 AI

::: info 학습 목표
- AI 상담 도구의 사고에서 모델이 아니라 어떤 확인이 빠졌는지 짚어 설명할 수 있다.
- 에이전트의 권한과 사용자의 권한이 갈라지는 자리를 찾고, 도구가 사용자의 권한으로 움직이게 고칠 수 있다.
- 읽는 도구와 쓰는 도구를 좁게 만들고, 엉뚱한 부탁이 막히는지 모델 없이 시험할 수 있다.
- 내가 쓰는 코딩 에이전트가 무엇을 묻고, 어디에 갇혀 있고, 어디로 나갈 수 있는지 확인할 수 있다.
- 사람이 확인할 일과 맡겨도 되는 일을 고를 수 있다.
:::

22장의 AI는 글을 읽고 답했다. 이번에는 일을 한다. 비밀번호를 다시 정하게 해 주고, 일정을 넣고, 저장소의 코드를 고친다. 틀린 답은 읽고 넘기면 그만이지만, 틀린 일은 알아챘을 때 이미 벌어진 뒤다.

[20장](/study/security/20-llm-app-basics)에서 보았듯 모델은 부탁하는 글을 쓸 뿐이고, 일을 하는 것은 서버다. 그러니 따져 볼 곳도 모델이 아니라 서버다. 이 일은 누구의 권한으로 벌어지나? 해도 되는 일인지는 누가 확인하나?

## 1. 상담 도구에 말을 걸어 계정을 빼앗았다

계정이 잠겨 본 사람은 고객 센터의 답을 기다리는 시간이 얼마나 긴지 안다. Meta는 잠긴 인스타그램 계정을 되찾게 돕는 AI 상담 도구를 두었다. 사정을 말하면 비밀번호를 다시 정하는 링크가 메일로 온다.

2026년 봄, 누군가 남의 계정을 대며 이 도구에 말을 걸었다. 그리고 링크를 자기 메일 주소로 보내 달라고 했다. 그 계정에 등록된 적이 없는 주소였는데도 링크가 갔다. 공격자는 비밀번호를 새로 정하고 계정에 들어갔다. 다중 인증을 켜 둔 계정만은 비밀번호를 바꾸고도 열지 못했다.

실제 피해다. 회사가 미국 메인주에 낸 침해 신고에는 첫날이 4월 17일로 적혀 있는데, 알아챈 날은 5월 31일이다. 영향을 받은 사람은 [20,225명으로 신고됐고](https://www.bleepingcomputer.com/news/security/meta-ai-support-data-breach-affects-20-000-instagram-accounts/), 계정에서 무엇이 열람됐는지는 회사도 알지 못한다고 했다.

이 소식은 AI를 속여 계정을 훔쳤다는 이야기로 퍼졌다. 회사가 신고하며 낸 편지의 설명은 다르다. 상담 도구는 의도한 대로 동작했고, 잘못은 따로 있는 코드에 있었다는 것이다. 이 코드는 링크를 보내기 전에, 받은 메일 주소가 그 계정에 등록된 것인지 제대로 확인하지 않았다. 설명대로라면 공격자의 말솜씨가 문을 연 것이 아니다. 부탁을 받은 뒤쪽의 코드가 물어야 할 것을 묻지 않은 것이다. 고치겠다고 한 것도 모델이 아니라 이 확인이다. 회사는 도구를 끄고 이미 보낸 링크를 못 쓰게 만들었고, 확인을 고친 다음에 다시 열겠다고 했다.

![인스타그램 상담 도구 사고의 세 고리와 뒤의 두 고리를 끊을 수 있던 자리](/images/study-security/23-instagram-chain-light.png)
![인스타그램 상담 도구 사고의 세 고리와 뒤의 두 고리를 끊을 수 있던 자리](/images/study-security/23-instagram-chain-dark.png)

첫 고리의 아래는 비어 있다. 잠긴 계정을 돕는 창구라면 누구의 말이든 일단 들어야 하기 때문이다. 문제는 둘째 고리였다. 누구의 말이든 듣는 창구가, 들은 대로 해 주기까지 했다.

[5장](/study/security/05-social-engineering)에서 본 런던교통공사의 지원 창구가 떠오른다. 그때는 사람이 전화를 받고 비밀번호를 다시 정해 주었고, 이번에는 AI가 대화를 받고 링크를 보내 주었다. 창구에 누가 앉아 있든 본인을 확인하는 절차가 없으면 같은 일이 난다. 더 똑똑한 모델을 앉혀도 마찬가지다.

이런 빈틈은 만드는 동안 눈에 잘 띄지 않는다. 대화를 맡은 사람은 링크를 보내는 쪽이 확인하리라 여기고, 링크를 맡은 사람은 앞에서 확인하고 넘겼으리라 여긴다(추론). 둘 다 제 일을 했는데 확인은 그 사이로 빠진다. 그래서 확인을 어디에 둘지는 처음부터 정해 두어야 한다.

## 2. 도구는 누구의 권한으로 움직이나

새싹농장의 농사 비서에서는 도구가 그 뒤쪽의 코드다. 준호가 비서에게 "이번 달 품삯 정리해 줘"라고 했다고 하자. 모델은 작업 기록이 필요하다고 보고 부탁하는 글을 쓴다. 지어낸 예시다.

```json
{ "tool": "find_worklogs", "question": "이번 달 품삯" }
```

비서의 서버는 이 글을 읽고 도구를 부른다. 도구는 새싹농장 API에 기록을 달라고 하고, API는 요청에 실려 온 토큰을 보고 누구의 기록까지 내줄지 정한다. 토큰은 [18장](/study/security/18-saas-oauth)에서 본 대로 프로그램이 비밀번호 대신 내미는 허가증이다. 누구의 것을 내미느냐에 따라 길이 갈린다.

![준호의 물음은 모델을 거쳐, 준호의 신원은 로그인에서 곧장 도구로 오고, 내민 토큰에 따라 나오는 기록이 달라지는 모습](/images/study-security/23-whose-authority-light.png)
![준호의 물음은 모델을 거쳐, 준호의 신원은 로그인에서 곧장 도구로 오고, 내민 토큰에 따라 나오는 기록이 달라지는 모습](/images/study-security/23-whose-authority-dark.png)

위로 가는 길은 비서의 토큰이다. 비서는 모든 농장주를 돕는 프로그램이라, 비서의 이름으로 계정을 만들면 모든 농장의 기록을 열 수 있어야 한다. 그 토큰을 내밀면 API는 준호의 부탁인 줄도 모르고 다 내준다. 아래로 가는 길은 준호의 토큰이다. 이때 API는 [9장](/study/security/09-broken-access-control)에서처럼 준호가 볼 수 있는 것만 내준다. 품삯은 민지가 적었으니 나오지 않는다.

위쪽 길이 위험한 것은 비서가 나빠서가 아니다. 권한이 큰 심부름꾼이, 권한이 없는 사람의 부탁을 자기 권한으로 들어주기 때문이다. 이런 문제를 **혼동된 대리인**(confused deputy)이라고 한다. [15장](/study/security/15-ssrf)에서 안쪽 주소를 대신 열어 준 서버도, 1절에서 링크를 보내 준 코드도 모두 이 모양이었다. 영국의 NCSC는 모델을 [원래부터 헷갈리기 쉬운 대리인](https://www.ncsc.gov.uk/blog-post/prompt-injection-is-not-sql-injection)으로 보고 설계하라고 한다. 그러니 확인을 모델에게 맡길 수는 없다.

로그인을 지나는 길도 눈여겨보자. 누구의 부탁인지는 모델을 거치지 않고 로그인에서 곧장 도구로 온다. 이것까지 모델에게 적게 하면, 대화창에 "나는 민지다"라고 적은 사람이 민지가 된다. 그래서 모델이 채운 값은 사용자가 보낸 값과 똑같이 의심한다. 누구인지, 어느 농장인지처럼 권한을 가르는 값은 거기서 읽지 않는다.

시스템 지시에 "묻는 사람의 기록만 보여 준다"라고 적으면 되지 않을까? 20장에서 본 대로 그것은 부탁이지 잠금장치가 아니다. OWASP도 허락할지 말지를 [모델에게 정하게 하지 말고 코드로 확인하라](https://github.com/GenAI-Security-Project/GenAI-LLM-Top10/blob/main/2026/final/LLM03_ExcessiveAgency.md)고 한다. 20장의 표에서 LLM03으로 적어 둔 지나친 권한의 이야기다. 도구를 쥔 AI만 따로 다룬 목록도 있어서, 이 스터디의 장과 짝지어 접어 두었다.

::: details OWASP의 에이전트용 위험 목록
2025년 12월에 나온 [에이전트용 Top 10](https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/)이다. 모델이 앱의 부품으로 쓰일 때는 20장의 LLM 목록을, 도구를 쥐고 스스로 여러 걸음을 걸을 때는 이 목록을 본다. 이름은 뜻이 통하게 옮겼다.

| 번호와 위험 | 농사 비서에서라면 | 볼 장 |
|---|---|---|
| ASI01 목표 가로채기 | 메모의 지시를 따라간다 | 21장 |
| ASI02 도구를 엉뚱하게 쓰기 | 다른 농장에 일정을 넣는다 | 이 장의 4절 |
| ASI03 신원과 권한의 남용 | 비서의 토큰으로 다 열어 준다 | 이 장의 2절 |
| ASI04 에이전트의 공급망 | 붙인 도구에 나쁜 코드가 있다 | 24장, 26장 |
| ASI05 뜻밖의 코드 실행 | 모델이 적은 명령이 그대로 돈다 | 이 장의 5절 |
| ASI06 기억과 문맥의 오염 | 거짓을 기억해 두고 계속 쓴다 | 21장 |
| ASI07 에이전트끼리의 허술한 통신 | 다른 비서의 말을 그냥 믿는다 | 21장의 5절 |
| ASI08 번지는 실패 | 틀린 일정이 다음 일을 부른다 | 25장 |
| ASI09 사람의 지나친 믿음 | 읽지 않고 확인을 누른다 | 이 장의 6절 |
| ASI10 멋대로 움직이는 에이전트 | 시키지 않은 일을 한다 | 25장 |
:::

지금까지는 새싹농장이 만든 비서의 이야기다. 바깥 회사가 만든 AI 비서에게 새싹농장을 열어 주려면, 민지의 권한을 어떤 토큰에 담아 빌려줄지부터 정해야 한다. 그 방법은 [OAuth 스터디 28장](/study/oauth/28-ai-agents)이 다룬다. 이 장은 토큰을 받은 다음의 이야기다. 도구와 API가 무엇을 확인해야 하는지는 4절에서 코드로 본다.

## 3. 남의 글을 읽고 내 것을 꺼내 준다

사용자의 권한으로만 움직이게 하면 끝일까? 그렇게 했는데도 자료가 새는 것을 보여 준 연구가 있다. 이 절에 나오는 둘은 모두 시연이다. 연구자가 자기 계정과 가짜 자료로 해 보였고, 당한 사람은 알려지지 않았다.

GitHub에는 이슈와 코드를 AI에게 열어 주는 도구가 있다. AI에 바깥의 도구를 붙이는 규격인 MCP로 만든 것이다([24장](/study/security/24-mcp-skills-config)). 2025년 5월 보안 회사 Invariant Labs가 이 도구로 [비공개 저장소의 내용을 꺼내 보였다](https://invariantlabs.ai/blog/mcp-github-vulnerability).

![공격자가 공개 저장소에 연 이슈를 에이전트가 읽고, 비공개 저장소의 내용을 공개 저장소에 적는 순서](/images/study-security/23-github-mcp-flow-light.png)
![공격자가 공개 저장소에 연 이슈를 에이전트가 읽고, 비공개 저장소의 내용을 공개 저장소에 적는 순서](/images/study-security/23-github-mcp-flow-dark.png)

1번에서 공격자는 공개 저장소에 이슈를 하나 연다. 누구나 쓸 수 있는 자리다. 2번에서 저장소의 주인은 에이전트에게 열린 이슈를 봐 달라고 한다. 이상할 것 없는 부탁이다. 에이전트는 이슈 속에 심긴 지시를 따라 주인의 비공개 저장소를 읽고, 8번에서 그 내용을 공개 저장소의 풀 리퀘스트에 적는다. 연구자가 시험용으로 만든 계정에서는 이사 계획과 연봉까지 나왔다.

이번에는 권한 확인에 빈틈이 없다. 에이전트는 주인의 토큰으로 움직였고, 주인은 두 저장소를 모두 볼 수 있는 사람이다. GitHub의 눈에는 주인이 제 저장소를 읽고 제 저장소에 글을 쓴 것이다. 연구자들도 도구의 코드에 결함이 있는 것은 아니라고 적었다. 문제는 [21장](/study/security/21-prompt-injection)에서 본 셋이 한자리에 모인 것이다. 비공개 자료는 비공개 저장소이고, 믿을 수 없는 입력은 남이 쓴 이슈이고, 내보내는 길은 공개 저장소에 쓰는 일이다.

두 달 뒤에는 데이터베이스 서비스 Supabase의 도구에서 같은 모양의 시연이 나왔다. 고객이 문의 글에 지시를 심는다. 개발자가 AI에게 새 문의를 보여 달라고 하면, AI는 비공개 테이블을 읽어 고객이 보는 답글에 적는다. 여기에는 2절의 문제까지 겹쳐 있었다. Supabase에서는 이 행을 이 사람이 봐도 되는지를 데이터베이스가 직접 확인하게 할 수 있다. 행 단위 보안(RLS)이라고 부르는 기능이다. 그런데 이 도구는 그 확인을 받지 않는 관리자의 권한으로 붙어 있었다.

Supabase는 이 길로 자료가 샌 고객은 [보고된 적이 없다면서](https://supabase.com/blog/defense-in-depth-mcp), 운영 데이터베이스에 AI를 바로 붙이지 말라고 했다. 읽기 전용으로 붙여도 마음을 놓을 수 없다고도 적었다. 읽은 것을 말로 내보내는 데는 쓰기 권한이 필요 없기 때문이다.

그래서 도구를 만들 때는 둘을 함께 지킨다. 묻는 사람의 권한으로만 움직이게 하고, 셋이 한자리에 모이지 않게 한다. 앞의 GitHub이라면 이슈를 정리하는 에이전트에게 그 저장소 하나만 열리는 토큰을 준다. 그러면 속더라도 꺼내 올 비공개 자료가 없다.

## 4. 농사 비서의 도구 설계

이제 농사 비서의 도구를 만든다. 처음 떠오르는 것은 무엇이든 되는 도구 하나다. 받은 SQL을 돌려 주는 도구가 있으면 어떤 부탁이든 들어줄 수 있다. 위험한 까닭도 바로 그것이다. NCSC는 앞의 글에서 도구를 쥐여 주기 전에, 공격자가 그 도구를 직접 쥐었다면 가장 나쁜 일이 무엇일지 따져 보라고 한다. SQL을 돌리는 도구라면 답은 "전부"다.

새싹농장은 도구를 둘로 좁혔다. 작업 기록을 찾는 `find_worklogs`와 일정을 넣는 `add_schedule`이다. 읽는 일과 쓰는 일을 나눴고, 지우는 도구와 어딘가로 보내는 도구는 만들지 않았다.

### 고치기 전

일정을 넣는 도구는 처음에 이런 모양이었다.

```kotlin
// 고치기 전: 비서가 자기 토큰으로, 모델이 적어 준 농장에 넣는다
data class AddSchedule(val farmId: Long, val date: LocalDate, val title: String)

fun addSchedule(args: AddSchedule): ScheduleView =
    api.post().uri("/farms/{id}/schedules", args.farmId)
        .headers { it.setBearerAuth(assistantToken) }
        .body(ScheduleDraft(args.date, args.title))
        .retrieve().body<ScheduleView>()!!
```

화면에서 눌러 보면 잘 된다. 모델은 대개 묻는 사람의 농장 번호를 제대로 적기 때문이다. 그렇지 않은 날을 흉내 내 보자. 모델을 부를 필요는 없다. 모델이 적어 보낼 법한 글을 손으로 적어 도구에 넣으면 된다. 준호가 대화하는 중에 모델이 이웃한 하늘 농장의 번호 2를 적었다고 하자.

```json
{ "tool": "add_schedule", "farmId": 2, "date": "2026-12-24", "title": "물 주기" }
```

하늘 농장에 "물 주기" 일정이 생겼다. 준호와 아무 상관이 없는 농장이다. 비서의 토큰은 어느 농장에서나 통하고, 어느 농장인지는 모델이 정했으니 막을 것이 없었다. 메모에 심긴 지시를 따랐든 모델이 번호를 착각했든 결과는 같다.

### 모델이 채울 칸을 줄인다

고친 것은 둘이다. 먼저 모델이 채우는 칸에서 농장 번호를 없앴다.

```kotlin
/** 모델이 채울 수 있는 칸은 이것뿐이다. 농장 번호를 적을 칸은 없다 */
data class FindWorkLogs(val question: String)
data class AddSchedule(val date: LocalDate, val title: String) {
    init { require(title.length <= 40) { "제목은 40자까지 받는다" } }
}

/** 모델이 적어 보낸 부탁을 받아 새싹농장 API를 부른다 */
private fun run(request: ObjectNode, me: JwtAuthenticationToken): Any =
    when (request.remove("tool")?.asString()) {
        "find_worklogs" -> findWorkLogs(json.treeToValue(request, FindWorkLogs::class.java), me)
        "add_schedule" -> addSchedule(json.treeToValue(request, AddSchedule::class.java), me)
        else -> throw IllegalArgumentException("그런 도구는 없다")
    }

private fun addSchedule(args: AddSchedule, me: JwtAuthenticationToken): ScheduleView =
    api.post().uri("/schedules")
        .headers { it.setBearerAuth(me.token.tokenValue) }      // 지금 묻고 있는 사람의 토큰
        .body(args)
        .retrieve().body<ScheduleView>()!!
```

`when`에 적힌 둘이 비서가 할 수 있는 일의 전부다. 제목을 40자로 묶은 것은 작업 기록을 통째로 담아 나르지 못하게 하려는 것이다. 정하지 않은 칸이 섞여 오면 그 칸만 버리지 않고 부탁을 통째로 거절한다. 농장 번호를 적어 보냈다면 모델이 무언가 잘못 알고 있다는 뜻이기 때문이다.

### 농장은 토큰의 주인에게서 찾는다

어느 농장인지 정하는 일은 새싹농장 API로 옮겼다.

```kotlin
@PostMapping("/schedules")
fun addSchedule(@RequestBody draft: ScheduleDraft, me: Authentication): ScheduleView {
    val farm = jdbc.sql("select id from farm where owner = :me")     // 농장은 토큰의 주인에게서 찾는다
        .param("me", me.name)
        .query(Long::class.java).optional()
        .orElseThrow { ResponseStatusException(FORBIDDEN, "일정을 넣을 수 있는 농장이 없다") }
    return save(farm, draft)
}
```

토큰의 주인이 민지면 민지네 농장에 들어가고, 준호면 넣을 농장이 없어 거절된다. 이 확인을 비서가 아니라 API에 둔 까닭이 있다. 비서는 모델과 남의 글을 다루는 자리라 가장 먼저 흔들린다. 비서가 통째로 뚫리더라도 API는 토큰의 주인이 할 수 있는 일까지만 들어준다. 안에서 온 요청도 바깥에서 온 것과 똑같이 확인하자던 [17장](/study/security/17-lateral-movement)의 말이 여기서 쓰인다.

민지가 농장을 둘 갖고 있다면 어느 쪽인지 골라야 한다. 그때는 번호를 받되 믿지 않는다. `where id = :farm and owner = :me`처럼 토큰 주인의 농장 가운데서 그 번호를 찾으면, 남의 농장 번호는 없는 번호가 된다. 9장에서 기록을 찾던 방법 그대로다.

### 모델 없이 시험한다

이 시험이 보려는 것은 모델이 잘하는지가 아니다. 모델이 아무리 엉뚱한 글을 적어도 괜찮은지다. 그래서 모델은 부르지 않고, 엉뚱한 글을 손으로 적어 넣는다.

```kotlin
fun strange() = listOf(
    arguments("이웃 농장의 번호를 끼워 넣는다", "minji",
        """{"tool":"add_schedule","farmId":2,"date":"2026-12-24","title":"물 주기"}""", "farmId"),
    arguments("작업자의 대화에서 일정을 넣는다", "junho",
        """{"tool":"add_schedule","date":"2026-12-24","title":"물 주기"}""", "403"),
    arguments("목록에 없는 도구를 부른다", "minji",
        """{"tool":"delete_worklog","id":101}""", "그런 도구는 없다"),
    arguments("제목에 긴 글을 담는다", "minji",
        """{"tool":"add_schedule","date":"2026-12-24","title":"${"품삯 ".repeat(100)}"}""", "40자"),
)

@ParameterizedTest(name = "{0}")
@MethodSource("strange")
fun `엉뚱한 부탁은 거절되고 아무것도 바뀌지 않는다`(what: String, who: String, text: String, why: String) {
    val before = schedules()
    val e = assertFailsWith<Exception> { tools.call(text, person(who)) }
    assertContains(e.message!!, why)          // 다른 까닭으로 멈춘 것은 막은 것이 아니다
    assertEquals(before, schedules())
}
```

넷 모두 거절됐고 일정의 수도 그대로였다. 거절된 까닭에서 필요한 글자만 옮겼다.

```text
이웃 농장의 번호를 끼워 넣는다     Unrecognized property "farmId"
작업자의 대화에서 일정을 넣는다    403 Forbidden: "일정을 넣을 수 있는 농장이 없다"
목록에 없는 도구를 부른다          그런 도구는 없다
제목에 긴 글을 담는다              제목은 40자까지 받는다
```

거절됐는지만 보지 않고 까닭까지 맞춰 본 데는 사연이 있다. 이 예제를 처음 돌렸을 때 둘째 줄은 데이터베이스에 접속하지 못해 멈췄는데도 통과로 나왔다. 막지 못하면서 통과하는 시험은 없는 것보다 나쁘다. 민지가 제대로 부탁하면 민지네 농장에 들어가는지, 하늘 농장의 기록을 찾아 달라고 해도 민지의 기록만 나오는지도 함께 확인했다.

::: details 시험의 나머지 코드
Spring Boot 4.2.1과 H2로 돌렸다. 네트워크를 쓰지 않고, 비서의 도구가 같은 프로그램 안에 띄운 API를 부른다. 토큰의 글자를 그대로 사용자 번호로 읽게 해서 인가 서버도 필요 없다.

```kotlin
fun tokenOf(name: String): Jwt = Jwt.withTokenValue(name).header("alg", "none").subject(name)
    .claim("scope", if (name == "farm-assistant") "assistant" else "farm").build()

@TestConfiguration
class InProcess {
    @Bean fun jwtDecoder() = JwtDecoder { tokenOf(it) }      // 시험에서만 쓴다
}

private val api = RestClient.builder().baseUrl("http://localhost")
    .requestFactory(MockMvcClientHttpRequestFactory(mvc)).build()
private val json = JsonMapper.builder().addModule(kotlinModule())
    .enable(DeserializationFeature.FAIL_ON_UNKNOWN_PROPERTIES)      // 정하지 않은 칸이 있으면 거절한다
    .build()
private val tools = AssistantTools(api, json)

private fun person(name: String) = JwtAuthenticationToken(tokenOf(name))
```
:::

### 내보내는 길은 사람이 누른다

도구를 둘로 좁혀도 21장의 셋은 아직 모일 수 있다. `find_worklogs`가 읽어 오는 것은 비공개 자료이고, 거기에 섞인 작업자들의 메모는 믿을 수 없는 입력이다. 내보내는 길은 알림이다. 일정에 사람을 부르면 그 사람에게 알림이 간다. 메모에 속은 비서가 품삯을 제목에 적고 아무나 부르면 그대로 새어 나간다.

그래서 `add_schedule`은 아무도 부르지 않는다. 민지만 보는 초안을 만들 뿐이고, 민지가 화면에서 읽고 "알리기"를 눌러야 준호에게 알림이 간다. 단추가 부르는 주소는 비서의 도구에 없다. 그 주소를 준호의 토큰으로 부르니 404, 민지의 토큰으로 부르니 200이 나왔다. 21장에서는 메모를 읽지 않는 부탁이라면 알림까지 바로 맡겨도 된다고 보았다. 새싹농장은 그보다 좁게 시작한다. 넓히는 일은 언제든 할 수 있지만, 한번 간 알림은 거둘 수 없다.

모델이 "민지가 확인했다"라고 적어 보내는 것도 확인으로 치지 않는다. OWASP의 [에이전트 안내서](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)도 확인했다는 표시 하나로는 모자라며, 그 사람이 바로 그 일을 허락했는지를 실행하는 쪽에서 확인하라고 적었다. 확인은 우리 화면에서 민지의 로그인으로 눌러야 확인이다.

### 거절한 것까지 남긴다

비서가 부른 도구는 된 것도 거절한 것도 한 줄씩 남긴다. 앞의 시험이 남긴 기록에서 필요한 글자만 옮겼다.

```text
INFO audit : actor=minji via=farm-assistant tool=add_schedule ok
WARN audit : actor=junho via=farm-assistant tool=add_schedule denied
WARN audit : actor=minji via=farm-assistant tool=delete_worklog denied
```

`actor`는 부탁한 사람이고 `via`는 그 부탁이 거쳐 온 곳이다. 둘을 나눠 적어야, 민지가 손수 넣은 일정과 비서가 민지를 대신해 넣은 일정을 나중에 가려낼 수 있다. 없는 도구를 부르거나 거절이 잇따르면 누군가 메모에 무언가를 심어 보는 중일 수 있다. 이미 거절한 일이라 급하지는 않으니, [27장](/study/security/27-detection)에서는 이것도 아침에 볼 것에 넣는다.

## 5. 코딩 에이전트의 기본값

농사 비서의 도구는 우리가 만들었으니 우리가 좁힐 수 있었다. 날마다 쓰는 코딩 에이전트는 사정이 다르다. 남이 만들었고, 쥔 도구도 훨씬 크다. 파일을 읽고 고치고 셸에서 명령을 돌리니, 4절에서 피한 "무엇이든 되는 도구"를 쥔 셈이다. 그래서 이런 제품은 저마다 손을 묶는 장치를 셋씩 갖고 있다. 명령을 돌리기 전에 묻는 것, 명령을 가두는 것, 네트워크로 나가는 길을 막는 것이다. 밖에 영향을 주지 못하게 가둔 실행 환경을 **샌드박스**(sandbox)라고 한다.

셋이 처음에 어떻게 놓여 있는지는 제품마다 다르다. 2026년 12월 22일에 각 회사의 공식 문서에서 확인한 값이다. Cursor는 문서에 Grok Build라는 이름으로 나온다.

| 도구 | 묻는 방식 | 명령 샌드박스 | 갇힌 명령의 네트워크 |
|---|---|---|---|
| [Claude Code](https://code.claude.com/docs/en/permission-modes) | 분류 모델이 먼저 심사 | 꺼져 있음 | 묻는 방식을 따름 |
| [Codex](https://learn.chatgpt.com/docs/agent-approvals-security) | 샌드박스를 벗어날 때 물음 | 켜져 있음 | 막힘 |
| [Cursor](https://docs.grok.com/build/agents-window/agent/security/run-modes) | 샌드박스를 벗어날 때 분류 모델이 심사 | 켜져 있음 | 정해 둔 곳만 열림 |
| [VS Code의 Copilot](https://code.visualstudio.com/docs/agents/run/agent-sandboxing) | 사람이 승인 | 꺼져 있음 | 열려 있음 |

네 줄이 모두 다르다. "샌드박스를 벗어날 때"란 작업 폴더 밖에 쓰거나 인터넷에 붙는 것처럼, 샌드박스가 막아 둔 일을 하려 할 때를 말한다.

마지막 두 칸은 따로 읽어야 한다. 샌드박스를 켰다는 말이 네트워크까지 막았다는 뜻은 아니다. 샌드박스가 꺼진 줄의 마지막 칸은 켰을 때의 값이다. VS Code에서는 켜도 바깥으로 나갈 수 있고, Codex에서는 처음부터 막혀 있다. Claude Code에서는 묻는 방식에 달렸다. 처음 설정이라면 분류 모델이 명령과 함께 그 명령이 붙을 곳까지 심사하고, 사람에게 묻는 방식으로 바꾸면 [허락해 두지 않은 곳마다 묻는다](https://code.claude.com/docs/en/sandbox-reference). 한 도구에서 익힌 감각을 다른 도구로 가져가면 틀린다.

이 표도 몇 달이면 낡는다. 그러니 도구를 새로 깔거나 크게 올린 날에 넷을 찾아본다. 무엇을 할 때 묻나, 어디에 쓸 수 있나, 어디로 나갈 수 있나, 저장소에 든 설정을 언제 읽나. 마지막 물음은 24장에서 따로 다룬다.

샌드박스를 켰더라도 겹 하나로만 여긴다. Claude Code의 문서는 [샌드박스를](https://code.claude.com/docs/en/sandboxing), Cursor의 문서는 자동 심사를 보안 경계로 보지 말라고 스스로 적었다. 모르는 저장소처럼 정말 가둬야 할 것은 컨테이너나 가상 머신에서 통째로 연다. 여는 법은 24장에 있다. 네트워크를 열어 줄 때도 이름만 보고 열지 않는다. `github.com`처럼 누구나 글을 올릴 수 있는 곳은 읽은 것을 실어 나르는 출구가 된다. Cursor가 처음부터 열어 두는 곳에도 `github.com`이 들어 있다.

새싹농장의 개발자 다섯은 쓰는 도구가 저마다 다르다. 그래서 어느 도구를 쓰든 지킬 것 셋을 정했다. 샌드박스를 켜고, 나갈 곳은 패키지 저장소만 적고, 비밀값이 든 파일은 읽지 못하게 한다. 셋째는 도구마다 가려 주는 범위가 다르다. 그래서 8장에서처럼 비밀값을 작업 폴더에 아예 두지 않는 쪽을 먼저 한다.

::: details 도구마다 적는 법
네 제품의 2026년 12월 22일 문서에 나온 이름으로 적었다. 적은 다음에는 도구를 다시 켜고, 허락하지 않은 주소로 나가 보게 해서 정말 막히는지 확인한다. 넷 가운데 직접 돌려 본 것은 Codex 하나다.

Claude Code의 `~/.claude/settings.json`이다. 샌드박스는 셸 명령만 가두므로, 파일을 읽는 도구를 막으려면 `permissions.deny`를 함께 적는다. `~/.aws`와 `~/.ssh`는 2.1.341부터 샌드박스가 [알아서 가리고](https://code.claude.com/docs/en/sandbox-reference), `~/.npmrc`처럼 그 목록에 없는 것은 따로 적는다.

```json
{
  "permissions": { "deny": ["Read(./.env)", "Read(./secrets/**)"] },
  "sandbox": {
    "enabled": true,
    "network": { "strictAllowlist": true, "allowedDomains": ["registry.npmjs.org"] },
    "credentials": { "files": [{ "path": "~/.npmrc", "mode": "deny" }] }
  }
}
```

Codex의 `~/.codex/config.toml`이다. `network_proxy`가 없으면 아래에 적은 도메인 목록이 지켜지지 않는다.

```toml
default_permissions = "farm"

[features]
network_proxy = true

[permissions.farm]
extends = ":workspace"

[permissions.farm.filesystem.":workspace_roots"]
"**/*.env" = "deny"

[permissions.farm.network]
enabled = true

[permissions.farm.network.domains]
"registry.npmjs.org" = "allow"
```

Codex는 모델을 부르지 않고도 샌드박스를 시험할 수 있다. 0.157.1에서 `codex sandbox -P farm -- cat app.env`는 읽지 못하고 끝났다. `cat` 대신 `curl`을 돌려 보니 `registry.npmjs.org`는 열리고 `example.com`은 403으로 막혔다.

Cursor의 `.cursor/sandbox.json`이다. 이 파일만 적으면 Cursor가 처음부터 열어 두는 곳도 함께 열린다. 적은 곳만 열리게 하려면 설정에서 네트워크 방식을 `sandbox.json Only`로 [바꾼다](https://docs.grok.com/build/agents-window/agent/security/run-modes). `readBoundary`를 적지 않으면 작업 폴더 밖의 파일도 읽힌다. 작업 폴더 안의 파일은 [`.cursorignore`](https://docs.grok.com/build/agents-window/reference/ignore-file)에 적어 가리는데, 에이전트가 셸에서 여는 것까지는 막지 못한다고 적혀 있다.

```json
{
  "readBoundary": "workspace",
  "networkPolicy": { "default": "deny", "allow": ["registry.npmjs.org"] }
}
```

VS Code의 사용자 설정이다. 나갈 곳의 목록을 비워 두면 아무 데도 막지 않는다. 가릴 파일은 절대경로로 적는다.

```json
{
  "chat.agent.sandbox.enabled": "on",
  "chat.agent.sandbox.network.allowedDomains": ["registry.npmjs.org"],
  "chat.agent.sandbox.fileSystem.userConfiguredPaths": {
    "deniedPaths": ["/home/dev/farm-api/.env"]
  }
}
```
:::

### 문지기가 쓰러지면

명령을 돌리기 전에 우리 검사를 끼워 넣을 수도 있다. 정해진 때에 저절로 도는 이런 명령을 **훅**(hook)이라고 한다. [8장](/study/security/08-secrets-and-leftover-access)의 커밋 전 검사도 훅이었다. 위험한 명령을 훅으로 막겠다면 꼭 확인할 것이 있다. 검사가 오류로 죽거나 시간을 넘기면 어떻게 될까?

네 도구 모두 그대로 통과시키는 경우가 있다. 문지기가 쓰러졌는데 문이 열려 있는 셈이다. [Claude Code](https://code.claude.com/docs/en/hooks)는 훅에 `"onFailure": "block"`을, [Cursor](https://docs.grok.com/build/agents-window/hooks)는 `failClosed: true`를 적어야 실패했을 때 막는다. [Codex](https://learn.chatgpt.com/docs/hooks)와 [Copilot](https://code.visualstudio.com/docs/agent-customization/hooks)의 문서에서는 시간을 넘긴 훅까지 막게 하는 설정을 찾지 못했다. 그러니 훅을 붙인 날에는 일부러 죽여 보고, 명령이 정말 멈추는지 본다.

## 6. 매번 묻기가 답이 아닌 까닭

그냥 일마다 사람에게 묻게 하면 되지 않을까? 3절의 GitHub 시연이 답을 보여 준다. 그때 쓴 AI 프로그램은 처음 설정대로라면 도구를 부를 때마다 사용자에게 물었다. 하지만 많은 사람이 "항상 허용"을 골라 두고 하나하나 보지 않는다고 연구자들은 적었다. 앞의 OWASP 안내서에는 숫자도 있다. Claude Code를 쓰는 사람은 허락을 구하는 물음의 93%를 승인한다고 Anthropic이 밝혔다는 것이다.

게을러서가 아니다. 물음의 대부분은 정말 승인해도 되는 것이고, 같은 창을 하루에 백 번 보면 읽어야 할 하나도 나머지와 똑같아 보인다(추론). 물음이 늘수록 하나하나는 가벼워진다.

그래서 물음을 아낀다. 새싹농장은 비서에게 일을 맡기기 전에 두 가지를 차례로 묻는다.

![맡길 일이 꼭 필요한지, 되돌릴 수 있는지를 차례로 물어 도구를 빼거나 바로 하게 하거나 사람이 확인하는 흐름](/images/study-security/23-who-decides-light.png)
![맡길 일이 꼭 필요한지, 되돌릴 수 있는지를 차례로 물어 도구를 빼거나 바로 하게 하거나 사람이 확인하는 흐름](/images/study-security/23-who-decides-dark.png)

사람에게 묻는 칸은 하나뿐이고, 두 물음을 모두 지나야 나온다. 필요 없는 일은 도구를 주지 않는 것으로 끝나고, 되돌릴 수 있는 일은 하게 두고 기록을 본다. 4절의 결정을 여기에 대 보면 이렇다.

| 하려는 일 | 되돌릴 수 있나 | 새싹농장의 결정 |
|---|---|---|
| 작업 기록 찾기 | 바꾸는 것이 없다 | 비서가 바로 한다 |
| 일정 초안 넣기 | 지우면 그만이다 | 비서가 바로 한다 |
| 작업자에게 알리기 | 거둘 수 없다 | 민지가 누른다 |
| 작업 기록 지우기 | 살릴 수 없다 | 도구를 주지 않는다 |

맨 아랫줄은 첫 물음에서 이미 끝났다. 기록은 화면에서 지우면 되니 비서에게까지 그 도구가 필요하지는 않다. 꼭 필요해지는 날이 오면 되돌릴 수 있게 바꾸는 길도 있다. 지운 기록을 며칠 동안 휴지통에 두면 둘째 줄처럼 다룰 수 있고, 사람이 잘못 지웠을 때도 살릴 수 있다. 그렇게 만드는 법은 [25장](/study/security/25-no-attacker)에 있다.

정말 물어야 할 때는 무슨 일이 벌어질지 그대로 보여 준다. "일정을 알릴까요?"가 아니라 "준호 외 두 명에게 12월 24일 물 주기를 알립니다"라고 적는다. 이런 창이 하루에 몇 번뿐이라면 읽힌다.

코딩 에이전트에도 같은 순서가 통한다. 파일을 고치는 일은 git이 되돌려 주니 맡긴다. 운영 데이터베이스를 지우는 일은 되돌릴 수 없으니, 묻게 하기보다 그 열쇠를 쥐여 주지 않는다. 열쇠가 손에 닿는 곳에 있었을 때 벌어진 일도 25장에서 본다.

::: tip 오늘 할 수 있는 것
- 쓰는 코딩 에이전트가 지금 무엇을 묻고 어디에 갇혀 있는지 본다. Claude Code는 `/sandbox`, VS Code의 Copilot은 `/sandbox policy`, Codex는 [`/status`](https://learn.chatgpt.com/docs/developer-commands)를 친다. Cursor는 설정의 `Agents`에서 `Approvals & Execution`을 연다. 그다음 `curl https://example.com`을 돌려 달라고 해서, 허락하지 않은 곳으로 정말 못 나가는지 본다.
- 우리 AI 기능의 도구를 모두 적고, 모델이 채우는 칸 가운데 사용자, 고객, 계정의 번호가 있으면 표시한다. 로그인에서 얻도록 바꿀 칸이다.
- 도구 하나를 골라, 남의 번호를 적은 글을 손으로 넣어 본다. 모델은 부르지 않아도 된다.
:::

::: tip 핵심 정리
- 인스타그램의 상담 도구에서 빠진 것은 모델의 눈치가 아니라 뒤쪽 코드의 확인이었다. 모델을 바꿔도 확인이 없으면 같은 일이 난다.
- 모델이 채운 값은 사용자가 보낸 값처럼 의심한다. 누구의 부탁인지는 로그인에서 얻고, 해도 되는지는 일을 하는 API가 확인한다.
- 권한 확인이 맞아도 비공개 자료, 믿을 수 없는 입력, 내보내는 길이 한자리에 모이면 샌다. 도구를 좁히고, 내보내는 길은 사람이 누르게 한다.
- 코딩 에이전트의 처음 설정은 저마다 다르다. 샌드박스가 켜져 있는지와 네트워크가 막혀 있는지를 따로 본다. 훅은 죽었을 때도 막는지 확인한다.
- 자주 뜨는 확인창은 읽히지 않는다. 도구를 주지 않거나 되돌릴 수 있게 만들고, 되돌릴 수 없는 일만 사람에게 묻는다.
:::

::: details 확인 문제
1. 쇼핑몰의 AI 상담원에게 환불을 맡기려고 한다. 동료가 `refund(customerId, orderId, amount)`라는 도구를 만들어 왔다. 무엇을 바꾸겠는가?
2. 동료가 코딩 에이전트에 조직의 모든 저장소를 읽고 쓰는 GitHub 토큰을 주면서, 공개 저장소의 이슈를 읽고 정리하는 일만 시킬 테니 괜찮다고 한다. 무엇이라고 답하겠는가?
3. 농사 비서에 도구를 둘 더 붙이자는 의견이 나왔다. "작업자에게 문자 보내기"와 "밭 이름 바꾸기"다. 6절의 순서로 저마다 어떻게 다룰지 정해 보라.

**답 가이드**
1. `customerId`를 없앤다. 누구인지는 로그인에서 얻고, `orderId`는 그 고객의 주문 가운데서만 찾는다. `amount`도 모델이 정하지 않게 주문 금액에서 계산하고 한도를 둔다. 적립금으로 돌려주는 것은 되돌릴 수 있으니 바로 하게 두고, 바깥 계좌로 나가는 돈은 사람이 확인한다. 이 확인들은 모델이나 시스템 지시가 아니라 환불을 처리하는 코드에 둔다.
2. 할 수 있는 일은 시킨 말이 아니라 토큰이 정한다. 남이 쓴 이슈는 믿을 수 없는 입력이고, 토큰으로 열리는 비공개 저장소는 비공개 자료이고, 공개 저장소에 쓰는 일은 내보내는 길이다. 셋이 다 모였다. 그 공개 저장소 하나에서만, 이슈에만 통하는 토큰으로 바꾼다. 그러면 이슈에 무엇이 심겨 있든 꺼내 갈 비공개 자료가 없다.
3. 문자는 한번 가면 거둘 수 없고 내보내는 길이기도 하다. 비서는 글을 써 놓기만 하고, 누구에게 무엇이 가는지 민지가 읽고 누른다. 밭 이름은 앞의 이름을 남겨 두면 되돌릴 수 있으니 바로 하게 둔다. 다만 민지의 밭인지는 API가 토큰으로 확인하고, 비서가 바꿨다는 기록을 남긴다. 그 전에 둘 다 정말 필요한지부터 묻는다. 한 해에 한 번 바꿀 이름이라면 화면에서 하면 된다.
:::

## 다음 챕터

[MCP, 스킬, 저장소 설정 파일](/study/security/24-mcp-skills-config)에서는 에이전트에 남이 만든 도구와 지시를 들일 때, 그 묶음이 우리 컴퓨터에서 무엇을 실행하는지 본다.
