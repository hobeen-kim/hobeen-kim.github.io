---
title: "훔친 비밀번호로 들어오기"
description: "쓰지 않던 VPN 계정 하나가 송유관을 멈춘 일에서 시작해, 이미 샌 비밀번호를 거절하고 로그인 실패를 세 가지로 세는 법을 Spring Security로 만들어 본다."
date: 2026-12-22
tags: [보안, 비밀번호, 크리덴셜 스터핑, 로그인]
prev: /study/security/05-social-engineering
next: /study/security/07-mfa-bypass-passkey
---

# 훔친 비밀번호로 들어오기

::: info 학습 목표
- 훔친 비밀번호가 오는 세 갈래를 구분하고, 저마다 우리 기록에 어떻게 보이는지 설명할 수 있다.
- 주소마다 세는 제한이 왜 모자란지 숫자로 설명하고, 계정과 전체를 함께 세게 고칠 수 있다.
- 이미 샌 비밀번호를 거절하는 검사를 Spring Security에 붙이고, 비밀번호가 밖으로 나가지 않는 까닭을 설명할 수 있다.
- 회사로 들어오는 문의 목록을 만들어, 없앨 문과 다중 인증을 걸 문을 고를 수 있다.
- 옛 비밀번호 규칙에서 버릴 것과 더할 것을 고를 수 있다.
:::

[앞 장](/study/security/05-social-engineering)의 공격자는 말을 걸어야 했다. 이번 공격자는 그럴 필요가 없다. 맞는 비밀번호를 이미 들고 와서 우리 로그인 화면에 적는다. 비밀번호나 키처럼 내가 나라는 것을 보이는 값을 **자격 증명**(credential)이라고 한다. 이것을 훔쳐 온 사람은 아무것도 부수지 않으므로, 기록에는 성공한 로그인 한 줄이 남을 뿐이다.

그 비밀번호는 어디서 왔고 왜 통했을까? 한 줄의 로그인이 나라를 시끄럽게 만든 사고부터 따라가 본다.

## 1. 쓰지 않던 VPN 계정 하나

2021년 5월 7일 새벽 5시 무렵, 미국의 송유관 회사 콜로니얼 파이프라인에서 한 직원이 화면에 뜬 몸값 요구서를 발견했다. 미국 동부가 쓰는 연료의 절반 가까이를 나르는 회사다. 잠긴 것은 사무용 컴퓨터가 모인 망이었지만, 송유관을 움직이는 망까지 번질까 봐 회사는 [스스로 관을 세웠다](https://www.govinfo.gov/content/pkg/CHRG-117hhrg45085/html/CHRG-117hhrg45085.htm). 5시 55분에 시작해 6시 10분에는 8,900km가 모두 멈췄고, 닷새 뒤인 12일 저녁에야 다시 흐르기 시작했다. 몸값으로는 440만 달러를 냈다.

공격자는 여드레 전인 4월 29일에 이미 들어와 있었다. 직원 한 사람의 아이디와 비밀번호로 VPN에 로그인한 것이 가장 이른 흔적이다. [2장](/study/security/02-attack-chain)의 골프존처럼 이번에도 비밀번호만으로 열리는 VPN이 문이 됐는데, 사정은 조금 다르다. 평소에 쓰던 VPN은 비밀번호에 더해 일회용 번호를 물었다. 뚫린 것은 회사가 더는 쓰지 않는다고 여기던 옛 설정이었다. 회사는 때마다 **모의해킹**(penetration test)을 받았다. 허락을 받은 사람이 공격자처럼 뚫어 보는 점검이고, 모의 침투라고도 한다. 대표는 상원 청문회에서, 그 점검에서도 이 문은 [나오지 않았다고](https://www.govinfo.gov/content/pkg/CHRG-117shrg46569/html/CHRG-117shrg46569.htm) 말했다. 알고도 닫지 않은 것이 아니라, 아직 열려 있는 줄 몰랐던 것이다.

비밀번호가 허술하지도 않았다. 대표는 `Colonial123` 같은 것이 아니라 복잡한 비밀번호였다고 했고, 조사를 맡은 보안 회사 Mandiant도 길이와 문자 종류를 두루 갖췄다고 증언했다. 문제는 그 비밀번호를 쓴 곳이 하나가 아니었다는 데 있었다. 똑같은 비밀번호가 다른 웹사이트에서 샌 비밀번호 가운데 들어 있었다. 공격자가 거기서 얻었는지는 확인하지 못했지만 그럴 수 있다고 [Mandiant는 증언했다](https://www.govinfo.gov/content/pkg/CHRG-117hhrg45085/html/CHRG-117hhrg45085.htm).

![콜로니얼 파이프라인 사고의 세 단계와 단계마다 끊을 자리](/images/study-security/06-colonial-chain-light.png)
![콜로니얼 파이프라인 사고의 세 단계와 단계마다 끊을 자리](/images/study-security/06-colonial-chain-dark.png)

들어온 뒤의 여드레는 증언에 자세히 나오지 않는다. 대표가 말한 것은 공유 드라이브의 자료를 빼냈다는 데까지다. 둘째와 셋째 고리에 적은 방지책도 증언에 있던 것이 아니라 골프존에서 본 것을 옮겨 놓은 것이다(추론). 그 방법은 [17장](/study/security/17-lateral-movement)이 자세히 다루니 여기서는 첫 고리만 들여다보자.

이 고리가 이어지려면 세 가지가 겹쳐야 했다. 비밀번호가 다른 곳에서 샜고, 잊힌 문이 열려 있었고, 그 문이 비밀번호 하나만 물었다. 하나라도 빠졌다면 4월 29일의 로그인은 실패로 남았을 것이다(추론). 이 셋을 없애는 법은 4절과 5절에서 본다. 그 전에 비밀번호가 어디서 오고 얼마나 몰려오는지부터 알아 두자.

## 2. 비밀번호는 어디서 오나

직원이 알려 준 적도, 회사가 흘린 적도 없는데 공격자는 맞는 비밀번호를 안다. 비밀번호가 새어 나와 공격자의 손에 들어가는 길은 크게 셋이다.

![샌 목록, 감염된 컴퓨터, 흔한 비밀번호가 로그인 화면으로 모이고 기록에는 성공한 로그인만 남는 모습](/images/study-security/06-password-sources-light.png)
![샌 목록, 감염된 컴퓨터, 흔한 비밀번호가 로그인 화면으로 모이고 기록에는 성공한 로그인만 남는 모습](/images/study-security/06-password-sources-dark.png)

첫째는 다른 사이트에서 샌 것을 돌려 쓰는 길이다. 어느 쇼핑몰이 뚫려 이메일과 비밀번호가 샜다고 하자. 같은 비밀번호를 여러 곳에 쓰는 사람이 많으니, 공격자는 그 목록을 다른 서비스의 로그인 화면에 하나씩 넣어 본다. 이것을 **크리덴셜 스터핑**(credential stuffing)이라고 한다.

유전자 검사 회사 23andMe는 2023년에 다섯 달 넘게 이 공격을 받았다. 뚫린 계정마다 유전자 친척을 찾아 주는 기능으로 이어진 다른 사람의 자료까지 딸려 나가, 영국에서만 155,592명이 피해를 입었다. 비밀번호를 돌려 쓴 것은 고객이지만, 영국의 개인정보 감독 기관은 회사에 [231만 파운드의 벌금](https://cy.ico.org.uk/media2/kclbljpo/23andme-penalty-notice.pdf)을 물렸다. 다중 인증을 켤 수 있게만 해 두어 실제로 켠 고객이 0.2%뿐이었고, 이미 샌 비밀번호를 제대로 걸러 내지도 못했다는 것이다.

둘째는 컴퓨터에서 통째로 꺼내 가는 길이다. **정보 탈취 악성코드**(infostealer)는 감염된 컴퓨터의 브라우저에 저장된 비밀번호를 한꺼번에 가져간다. 로그인된 상태를 기억하는 세션도 함께 가져가는데, 그것으로 무엇을 할 수 있는지는 [7장](/study/security/07-mfa-bypass-passkey)에서 본다. 이렇게 모은 로그인 정보는 [3장](/study/security/03-who-and-why)에서 본 것처럼 상품이 되어 팔린다.

2024년 봄에는 자료를 저장하고 분석하는 서비스 Snowflake를 쓰던 회사들에서 자료가 잇달아 샜다. Mandiant의 [조사](https://cloud.google.com/blog/topics/threat-intelligence/unc5537-snowflake-data-theft-extortion)에 따르면 Snowflake가 뚫린 것이 아니었다. 이런 악성코드가 모아 둔 비밀번호로 고객의 계정이 열린 것이다. 자료가 새었을지 모른다는 연락을 받은 조직이 165곳쯤이고, 가장 오래된 감염은 2020년 11월로 거슬러 올라간다. 몇 해 전에 훔친 비밀번호가 그대로 통했고, 다중 인증은 꺼져 있었다. 게임과 불법 복제 프로그램을 받던 외주 인력의 컴퓨터가 감염된 경우도 여럿이었다.

이 악성코드는 흔하다. Microsoft는 한 종류에만 두 달 사이 [39만 4천 대](https://blogs.microsoft.com/on-the-issues/2025/05/21/microsoft-leads-global-action-against-favored-cybercrime-tool/)가 넘는 Windows 컴퓨터가 감염된 것을 보았다고 밝혔다. 막는 길은 5장과 겹친다. 업무에 쓰는 컴퓨터에서 모르는 프로그램을 실행하지 않고, 회사 계정에는 회사 기기로만 들어가고, 회사 비밀번호를 개인 브라우저에 저장하지 않는다. 감염이 의심되면 비밀번호는 다른 깨끗한 기기에서 바꾼다. 감염된 컴퓨터에서 바꾸면 새 비밀번호도 그 자리에서 나간다.

셋째는 찍어서 맞히는 길이다. 계정 하나에 비밀번호를 수없이 넣으면 금세 잠기므로 거꾸로 한다. 누구나 쓸 만한 비밀번호 몇 개를 많은 계정에 하나씩 넣어 본다. 이것을 비밀번호 스프레이(password spraying)라고 부른다. 2023년 말 Microsoft의 회사 메일이 새어 나간 사고도 [여기서 시작됐다](https://www.microsoft.com/en-us/security/blog/2024/01/25/midnight-blizzard-guidance-for-responders-on-nation-state-attack/). 다중 인증이 없는 오래된 시험용 계정이 흔한 비밀번호에 열렸고, 공격자는 시도 횟수를 아주 낮게 잡아 잠금에 걸리지 않았다.

뚫린 계정 하나만 보면 셋 다 성공한 로그인 한 줄이다. 모든 계정의 기록을 펼쳐 놓으면 모양이 갈린다.

| 비밀번호가 온 길 | 계정 하나에 넣는 횟수 | 열리는 계정 | 전체 기록에 남는 것 |
|---|---|---|---|
| 다른 사이트에서 샌 것 | 한두 번 | 비밀번호를 돌려 쓴 계정 | 한꺼번에 몰린 실패 |
| 정보 탈취 악성코드 | 한 번 | 그 컴퓨터에 저장된 계정 | 실패 없는 성공 한 줄 |
| 흔한 비밀번호 | 몇 번 | 흔한 비밀번호를 쓴 계정 | 드문드문 이어진 실패 |

"다섯 번 틀리면 잠근다"는 오래된 규칙은 한 계정을 붙들고 늘어지는 공격을 막으려고 만든 것이다. 위의 셋은 계정마다 두어 번이면 끝나니 이 규칙에 걸리지 않는다. 그러면 계정 말고 접속한 IP 주소를 세면 될까? 이 장에서 주소라고만 적은 것은 IP 주소다.

## 3. 1초에 131번

2025년 3월, 교통카드 회사 티머니의 웹사이트에 열사흘 동안 로그인 시도가 쏟아졌다. 개인정보보호위원회의 [조사](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=11777)로는 로그인 시도가 모두 1,226만 번이 넘고, 가장 몰린 1초에는 131번이었다. 하루 평균 시도 횟수가 평소의 68배였다. 그 끝에 회원 51,691명의 계정에 로그인이 돼 이름과 연락처가 샜고, 그 가운데 4,131명의 계정에서는 마일리지 1,400만 원어치쯤이 빠져나갔다. 넣어 본 비밀번호는 다른 곳에서 훔쳐 온 것이었다.

시도가 들어온 주소는 9,647개였다. 여기서 셈을 해 보자. 1,226만 번을 9,647개로 나누고 다시 13일로 나누면, 주소 하나가 하루에 100번이 조금 안 되게 시도한 셈이다. 한 시간에 네 번꼴이다. 비밀번호를 잊어 이것저것 넣어 보는 사람도 그보다는 자주 틀린다.

물론 고르게 나눈 평균이니 실제로는 시끄러운 주소와 조용한 주소가 섞여 있었을 것이다(추론). 위원회도 특정 주소에서 시도가 대량으로 되풀이된 것을 놓쳤다고 지적했다. 그러니 주소마다 세는 제한이 쓸모없지는 않다. 시끄러운 주소는 걸린다. 다만 조용한 나머지는 그대로 지나간다.

![주소 하나에서 온 천 번은 주소마다 세면 막히지만, 천 개에 흩은 천 번은 전체를 세야 보이는 모습](/images/study-security/06-spread-attempts-light.png)
![주소 하나에서 온 천 번은 주소마다 세면 막히지만, 천 개에 흩은 천 번은 전체를 세야 보이는 모습](/images/study-security/06-spread-attempts-dark.png)

오른쪽 그림이 그대로 벌어진 곳이 2절의 23andMe다. 이 회사는 주소마다 세는 제한을 이미 두고 있었다. 그런데 공격자가 수천 개의 주소를 바꿔 가며 들어와 제한이 움직이지 않았다고 회사는 [감독 기관에 설명했다](https://cy.ico.org.uk/media2/kclbljpo/23andme-penalty-notice.pdf). 신호는 전체에 있었다. 평소 이 회사의 로그인은 성공과 실패가 80 대 20이었는데, 공격이 심하던 때에는 70 대 30까지 기울었다. 주소를 아무리 흩어도 이 비율은 숨길 수 없다. 감독 기관은 회사가 이 변화를 알아채지 못했다고 지적했다.

한 곳이 알아챘는데 옆집은 모르는 일도 있다. GS리테일은 2025년 1월 4일에 편의점 GS25의 웹사이트에서 같은 공격을 알아챘다. 홈쇼핑 GS SHOP에서도 공격이 [이어지고 있다는 것](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12425)은 2월에야 알았다. GS25를 공격한 주소 가운데 327개가 GS SHOP에도 나타났다. 위원회는 이 회사의 보안 운영이 둘로 나뉘어 있었다는 점도 함께 지적했다. 새싹농장에도 로그인하는 곳이 웹과 휴대폰 앱, 운영 화면으로 나뉘어 있다. 세는 일은 한곳에서 하고, 한 곳이 알아채면 나머지도 함께 막아야 한다.

## 4. 막는 법: 우리 로그인 화면

새싹농장의 로그인 화면을 Spring Security로 만들었다고 하고 세 겹을 붙여 본다. 이미 샌 비밀번호를 받지 않고, 실패를 세 가지로 세고, 맞는 비밀번호에도 하나를 더 묻는다. 로그인을 Keycloak에 맡겼다면 코드 대신 설정으로 하는데, 그 방법은 Keycloak 스터디의 [15장](/study/keycloak/15-password-policy)에 있다. 예제는 Spring Boot 4.2.1과 Spring Security 7.2.1에서 돌려 보았다.

### 이미 샌 비밀번호를 받지 않는다

여러 사고에서 샌 비밀번호를 모아 두고, 어떤 비밀번호가 거기 있는지 대답해 주는 서비스가 있다. [Have I Been Pwned](https://haveibeenpwned.com/Passwords)가 그런 곳이고 이 기능은 무료다. Spring Security에는 여기에 묻는 검사기가 들어 있어 빈으로 등록하면 된다.

```kotlin
@Bean
fun compromisedPasswordChecker(): CompromisedPasswordChecker {
    val requests = SimpleClientHttpRequestFactory().apply {
        setConnectTimeout(Duration.ofSeconds(1))
        setReadTimeout(Duration.ofSeconds(2))
    }
    val client = RestClient.builder()
        .baseUrl("https://api.pwnedpasswords.com/range/")
        .requestFactory(requests)
        .build()
    return HaveIBeenPwnedRestApiPasswordChecker().apply { setRestClient(client) }
}
```

가입하거나 비밀번호를 바꿀 때는 저장하기 전에 물어본다.

```kotlin
@PostMapping("/signup")
fun signup(@RequestParam email: String, @RequestParam password: String): ResponseEntity<String> {
    if (checker.check(password).isCompromised) {
        return ResponseEntity.badRequest().body("다른 곳에서 이미 샌 비밀번호다. 다른 것을 정한다")
    }
    // 길이를 확인하고 해시로 바꿔 저장한다(생략)
    return ResponseEntity.ok("가입했다")
}
```

비밀번호를 남의 서비스에 보낸다니 꺼림칙하다. 무엇이 나가는지 직접 보자. 누구나 아는 `password`를 넣고, 앱이 보낸 요청과 받은 응답을 찍었다. 2026년 12월 22일의 결과다.

```text
요청: GET https://api.pwnedpasswords.com/range/5BAA6
응답: 200, 1978줄
맞는 줄: 1E4C9B93F3F0682250B6CF8331B7EE68FD8:52373976
판단: 유출된 비밀번호 = true
```

나간 것은 `5BAA6` 다섯 글자뿐이다. 앱은 비밀번호를 SHA-1 해시로 바꾼 다음, 마흔 글자 가운데 앞의 다섯 글자만 보낸다. 서비스는 그 다섯 글자로 시작하는 유출 해시를 모두 돌려주고, 그 안에 내 것이 있는지는 앱이 스스로 견준다.

![앱이 해시의 앞 다섯 글자만 보내고 돌아온 목록을 자기 쪽에서 견주는 순서](/images/study-security/06-prefix-check-light.png)
![앱이 해시의 앞 다섯 글자만 보내고 돌아온 목록을 자기 쪽에서 견주는 순서](/images/study-security/06-prefix-check-dark.png)

서비스가 보기에는 1,978개 가운데 어느 것을 물었는지, 그 안에 있기나 했는지 알 수 없다. 맞는 줄 끝의 숫자는 그 비밀번호가 유출 자료에 나온 횟수로, `password`는 5,200만 번이 넘는다. 여기에 쓰인 SHA-1은 목록에서 찾기 위한 이름표일 뿐이다. 우리 데이터베이스에 저장할 때는 [4장](/study/security/04-hash-encryption-signature)에서 본 느린 해시를 쓴다.

이 빈을 등록하면 로그인할 때도 같은 검사를 한다. 이미 가입한 사람의 비밀번호는 해시로만 남아 있어 우리도 모르니, 그 사람이 로그인하며 적는 순간이 검사할 유일한 때이기 때문이다. `password`를 쓰는 계정으로 로그인해 보니 비밀번호가 맞는데도 `CompromisedPasswordException`이 나며 실패했다. 이때 그 자리에서 새 비밀번호를 받으면 안 된다. 맞는 비밀번호를 적은 사람이 민지인지, 민지의 비밀번호를 주운 공격자인지 알 수 없다. 5장에서처럼 등록된 메일로 재설정 링크를 보낸다.

확인 서비스가 멈추면 어떻게 될까? 닿지 않는 서버로 바꿔 시험해 보니, 검사기는 오류를 기록에 남기고 유출되지 않았다고 답했다. 남의 서비스가 멈췄다고 우리 로그인까지 멈추지는 않는 것이다. 다만 대답이 늦으면 로그인도 그만큼 늦어지므로 위의 코드처럼 시간 제한을 걸어 둔다.

### 실패를 세 가지로 센다

3절에서 보았듯 하나만 세면 빠져나갈 구멍이 있다. 그래서 같은 실패를 계정으로, 주소로, 전체로 세 번 센다. 먼저 이름마다 실패를 세는 작은 부품을 만든다. 횟수는 메모리에 담아 두는 라이브러리 Caffeine에 맡긴다. 스프링에 들어 있지 않으니 `com.github.ben-manes.caffeine:caffeine`을 의존성에 더한다.

```kotlin
/** 이름마다 정해진 시간 동안 실패한 횟수를 센다. 이 서버의 메모리에만 있다 */
class FailureCounter(val limit: Int, window: Duration) {
    private val counts = Caffeine.newBuilder()
        .expireAfterWrite(window)   // 첫 실패에서 이만큼 지나면 잊는다
        .maximumSize(100_000)       // 이름을 마구 지어내도 메모리가 넘치지 않는다
        .build<String, AtomicInteger>()

    fun add(name: String): Int = counts.get(name) { AtomicInteger() }.incrementAndGet()
    fun isFull(name: String) = (counts.getIfPresent(name)?.get() ?: 0) >= limit
    fun clear(name: String) = counts.invalidate(name)
}
```

Spring Security는 로그인이 성공하거나 실패할 때마다 이벤트를 낸다. 그 이벤트를 받아서 센다.

```kotlin
@Component
class LoginGuard {
    private val log = LoggerFactory.getLogger(javaClass)
    private val byAccount = FailureCounter(limit = 10, window = Duration.ofMinutes(15))
    private val byAddress = FailureCounter(limit = 50, window = Duration.ofMinutes(15))
    private val overall = FailureCounter(limit = 300, window = Duration.ofMinutes(1))

    fun isBlocked(account: String, address: String) =
        byAccount.isFull(normalize(account)) || byAddress.isFull(address)

    @EventListener
    fun onFailure(event: AuthenticationFailureBadCredentialsEvent) {
        val details = event.authentication.details as WebAuthenticationDetails
        byAccount.add(normalize(event.authentication.name))
        byAddress.add(details.remoteAddress)
        if (overall.add("all") == overall.limit) {
            log.warn("로그인 실패가 1분에 {}번을 넘었다", overall.limit)
        }
    }

    @EventListener
    fun onSuccess(event: AuthenticationSuccessEvent) =
        byAccount.clear(normalize(event.authentication.name))

    // " Minji"와 "minji"를 다른 계정으로 세면 한도를 피할 수 있다
    private fun normalize(account: String) = account.trim().lowercase()
}
```

막는 일은 비밀번호를 견주기 전에 한다. 로그인을 처리하는 필터 앞에 하나를 더 세워, 한도를 넘긴 계정이나 주소면 요청이 너무 많다는 뜻의 429로 돌려보낸다.

```kotlin
class LoginGuardFilter(private val guard: LoginGuard) : OncePerRequestFilter() {
    private val login = PathPatternRequestMatcher.withDefaults().matcher(HttpMethod.POST, "/login")

    override fun shouldNotFilter(request: HttpServletRequest) = !login.matches(request)

    override fun doFilterInternal(
        request: HttpServletRequest, response: HttpServletResponse, chain: FilterChain,
    ) {
        val account = request.getParameter("username") ?: ""
        if (guard.isBlocked(account, request.remoteAddr)) {
            response.status = 429   // sendError(429)로 쓰면 로그인 화면으로 보내져 429가 사라진다
        } else {
            chain.doFilter(request, response)
        }
    }
}
```

필터는 `SecurityFilterChain`을 만드는 `http { }` 안에 한 줄로 끼운다.

```kotlin
addFilterBefore<UsernamePasswordAuthenticationFilter>(LoginGuardFilter(guard))
```

세 가지 공격을 흉내 내 시험해 보았다. 로그는 필요한 부분만 남겼다.

```text
계정 하나에 비밀번호 60개   11번째부터 막힘
주소 하나에서 계정 60개     51번째부터 막힘
주소 400개에서 계정 400개   막힌 것 없음
WARN farm.LoginGuard : 로그인 실패가 1분에 300번을 넘었다
```

셋째 줄이 티머니의 공격을 작게 옮긴 것이다. 계정마다 한 번, 주소마다 한 번이니 앞의 두 한도는 끝내 움직이지 않았다. 전체를 세던 쪽만 300번째에서 소리를 냈다.

그런데 전체가 한도를 넘었다고 문을 닫지는 않는다. 닫아 버리면 공격자는 로그인 실패를 쏟아붓는 것만으로 모든 농장주를 쫓아낼 수 있다. 대신 사람을 부르고 문턱을 높인다. 불려 온 사람은 그동안 성공한 로그인부터 뽑는다. 처음 보는 기기에서 성공한 것이 있으면 이미 뚫린 계정일 수 있으니, 세션을 끊고 비밀번호를 다시 정하게 한다. 그리고 경보가 울리는 동안에는 처음 보는 기기에서 온 로그인에 메일로 보낸 번호를 한 번 더 묻는다.

처음 보는 기기인지는 [쿠키로 알아본다](https://community.owasp.org/Slow_Down_Online_Guessing_Attacks_with_Device_Cookies). 로그인에 성공한 브라우저에 누구의 것인지 적고 서명한 값을 하나 남겨 둔다. 그 값이 없거나 다른 회원의 것이면 처음 보는 기기로 친다. 휴대폰을 새로 산 농장주도 여기에 걸리지만 메일로 온 번호를 넣으면 된다. 메일까지 열지는 못하는 공격자는 거기서 멈춘다(추론). 이 값은 로그인 기록에도 함께 적는다. 그래야 불려 온 사람이 처음 보는 기기의 로그인만 뽑아낼 수 있다.

계정의 한도를 15분 뒤에 풀어 주는 까닭은 문을 닫지 않는 까닭과 같다. 이름만 알면 누구나 일부러 틀려서 남의 계정을 잠글 수 있기 때문이다. 주소의 한도가 더 넉넉한 것은 사무실이나 통신사의 여러 사람이 주소 하나를 함께 쓰는 일이 많아서다. 10과 50과 300은 예시 값이다. 우리 서비스에서 평소 얼마나 틀리는지를 재고 그 위로 잡는다.

지금까지의 셈은 서버 한 대의 메모리에 있다. 서버가 세 대면 로드 밸런서가 시도를 나눠 보내므로 저마다 3분의 1만 보고, 계정의 한도 10번은 사실상 30번이 된다. 서버를 다시 띄우면 셈도 0으로 돌아간다. 그래서 여러 대로 늘릴 때는 `FailureCounter`의 안쪽을 Redis처럼 함께 쓰는 저장소로 바꾼다. 그때는 저장소가 멈추면 로그인을 막을지 통과시킬지도 정해야 한다. 새싹농장은 통과시키고 바로 알리는 쪽을 골랐다.

### 주소를 제대로 읽고 있나

주소를 세기 전에 확인할 것이 있다. 앱이 로드 밸런서 뒤에 있으면 앱의 눈에는 모든 요청이 로드 밸런서에서 온 것으로 보인다. 그대로 세면 공격자 하나 때문에 모두가 막힌다. 진짜 주소는 로드 밸런서가 `X-Forwarded-For` 헤더에 적어 주는데, 요청을 보낸 사람도 이 헤더를 지어낼 수 있다.

공격자가 `192.0.2.1`을 지어내 적고, 로드 밸런서가 그 뒤에 진짜 주소 `203.0.113.9`를 붙인 요청을 흉내 내 보냈다. Spring Boot에는 이 헤더를 누가 읽을지 정하는 `strategy`라는 설정이 있다. 그 값을 바꿔 가며 앱이 읽은 주소를 적으면 이렇다.

| `strategy`의 값 | 앱이 읽은 주소 |
|---|---|
| 없음 | 바로 앞에 있는 로드 밸런서의 주소 |
| `framework` | 공격자가 지어낸 `192.0.2.1` |
| `web-server` | 진짜로 접속한 `203.0.113.9` |

`framework`는 맨 앞에 적힌 것을 믿으므로, 요청마다 주소를 지어내면 한도를 피할 수 있다. `web-server`는 [맨 뒤에서부터 거꾸로 읽으며](https://tomcat.apache.org/tomcat-11.0-doc/api/org/apache/catalina/valves/RemoteIpValve.html) 우리 쪽 장비의 주소를 건너뛰고, 처음 나온 바깥 주소에서 멈춘다. 로드 밸런서가 붙인 것이 바로 그 주소이니 앞에 무엇을 지어내 적어도 속지 않는다. 그래서 `web-server`를 쓴다.

```yaml
server:
  request:
    header:
      forwarded:
        strategy: web-server   # 4.1까지는 server.forward-headers-strategy: native
```

쿠버네티스에서는 따로 적지 않아도 [이 값이 기본](https://docs.spring.io/spring-boot/how-to/webserver.html)이다. 그래도 앱 앞에 무엇이 서 있느냐에 따라 달라지므로, 운영 환경에서 앱이 읽은 주소를 한 번은 찍어 본다.

### 맞는 비밀번호에도 하나를 더 묻는다

앞의 두 겹을 지나온 공격자는 맞는 비밀번호를 들고 있다. 샌 지 얼마 안 돼 목록에 없는 것일 수도 있고, 감염된 컴퓨터에서 꺼낸 것일 수도 있다. 이때 남는 것은 비밀번호 말고 다른 것을 더 확인하는 다중 인증이다. Spring Security 7에서는 필요한 확인을 적어 두면, 하나가 빠진 사람을 그 확인을 하는 화면으로 알아서 보낸다.

```kotlin
@Configuration
@EnableMultiFactorAuthentication(authorities = [
    FactorGrantedAuthority.PASSWORD_AUTHORITY,
    FactorGrantedAuthority.OTT_AUTHORITY,   // 메일로 보낸 일회용 링크
])
class MfaConfig
```

`http` 설정에 `oneTimeTokenLogin { }`을 더하고, 만들어진 링크를 메일로 보내는 빈도 등록한다. 그런 다음 비밀번호만 맞힌 상태로 밭 목록을 열어 보았다.

```text
비밀번호가 맞았다: 302 /
비밀번호만으로 /fields: 302 /login?factor.type=ott&factor.reason=missing
```

로그인은 됐지만 화면은 열리지 않고 두 번째 확인으로 보내졌다. 메일 링크는 시작하기 쉬워서 고른 것이다. 5장에서 본 가짜 화면까지 막으려면 이 자리에 Passkey를 넣는데, 그 까닭은 7장에서 본다.

로그인한 뒤에도 값나가는 일 앞에서는 한 번 더 묻는다. 티머니에서 빠져나간 마일리지는 로그인한 다음 선물하기로 보낸 것이었다. 위원회도 개인정보가 든 화면을 열 때 추가 인증을 두면 도움이 된다고 적었다.

## 5. 막는 법: 직원이 쓰는 계정

손님이 쓰는 로그인 화면을 손봤으니 우리 쪽을 볼 차례다. 콜로니얼의 문은 직원이 쓰는 문이었고, 회사가 닫힌 줄 알던 문이었다. 2장을 마치며 우리는 밖에서 들어오는 문을 모두 적고, 비밀번호만으로 열리는 것에 표시했다. 콜로니얼의 일을 알고 나면 그 목록에 칸이 하나 더 필요하다. 마지막으로 쓴 때다.

새싹농장의 목록에 그 칸을 더하니 이렇게 됐다. 지어낸 예시다.

| 문 | 마지막으로 쓴 때 | 다중 인증 | 정한 일 |
|---|---|---|---|
| AWS, 메일 | 오늘 | 켠 사람만 | 의무로 건다 |
| 운영 화면 | 오늘 | 없음 | 이번 주에 건다 |
| 도메인 등록 업체 | 지난해 | 없음 | 건다 |
| 시연용 서버 | 여덟 달 전 | 없음 | 없앤다 |
| 옛 VPN | 모름 | 없음 | 없앤다 |

아래의 두 줄이 가장 위험하다. 아무도 쓰지 않는 문은 불편해하는 사람이 없어서, 다중 인증을 걸 때도 비밀번호를 바꿀 때도 빠진다. 2절에서 본 Microsoft의 시험용 계정도 그런 문이었다.

더 곤란한 것은 목록에 없는 문이다. 기억으로만 적으면 콜로니얼에서처럼 닫힌 줄 아는 문이 빠지므로, 문이 남긴 흔적에서 거꾸로 찾는다. 회사 도메인의 DNS 설정을 열어 `vpn`이나 `admin`, `test` 같은 이름이 어디를 가리키는지 보고, 클라우드에서 인터넷에 열린 서버와 로드 밸런서를 뽑는다. AWS의 사용자는 [자격 증명 보고서](https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_getting-report.html)로 한꺼번에 본다. 비밀번호로 콘솔에 들어올 수 있는데 다중 인증이 없는 사용자만 남겨 보자.

```bash
aws iam generate-credential-report
aws iam get-credential-report --query Content --output text | base64 -d > report.csv
# 넷째 칸은 비밀번호가 있는지, 여덟째 칸은 다중 인증이 있는지다
awk -F, 'tolower($4) != "false" && tolower($8) == "false" { print $1, $5 }' report.csv
```

지어낸 보고서로 마지막 줄을 돌려 보면 이름과 마지막으로 로그인한 때가 나온다.

```text
demo-2024 2024-04-18T05:44:00+00:00
```

두 해 넘게 아무도 들어오지 않은 시연용 계정이다. 이런 것은 다중 인증을 거는 대신 없앤다. 목록에 `<root_account>`가 있으면 그것부터 다중 인증을 건다. AWS 계정에서 무엇이든 할 수 있는 루트 사용자가 비밀번호만으로 열린다는 뜻이다. 루트는 넷째 칸이 `true`가 아니라 `not_supported`로 나오기도 해서, 위의 명령은 `false`인 줄만 뺐다. 같은 보고서로 오래된 접속키를 찾는 법은 [8장](/study/security/08-secrets-and-leftover-access)에 있다.

남긴 문에는 모두 다중 인증을 건다. 고를 수 있다면 5장에서 본 Passkey가 먼저다. 컴퓨터에 꽂는 작은 장치로 같은 일을 하는 보안 키도 좋다. 둘은 7장에서 자세히 본다. 저마다 알아서 켜라고 하면 23andMe의 0.2%처럼 되므로 의무로 건다. GitHub은 코드를 올리는 계정에 2단계 인증을 이미 요구하지만 문자로 받는 번호도 인정한다. 문자는 도중에 가로채이기도 하고, 가짜 화면에 적어 주면 그대로 넘어간다. 조직의 `Authentication security`에서는 문자처럼 약한 방식을 [받지 않도록 고를 수 있다](https://docs.github.com/en/organizations/keeping-your-organization-secure/managing-two-factor-authentication-for-your-organization/requiring-two-factor-authentication-in-your-organization). 조건에 맞지 않는 외부 협력자는 그 순간 조직에서 빠지므로 미리 알린다. 소라가 쓰는 운영 화면처럼 개인정보를 다루는 문에는 법이 정한 것도 있다. 여러 번 틀리면 막아야 하고, 밖에서 들어올 때는 일회용 번호 같은 [안전한 인증 수단](https://www.law.go.kr/행정규칙/개인정보의안전성확보조치기준)을 함께 써야 한다.

직원의 이메일 주소가 이미 샌 목록에 있는지도 본다. Have I Been Pwned의 [대시보드](https://haveibeenpwned.com/DomainSearch)에 회사 도메인을 등록하면 어느 유출에 누구의 이메일 주소가 들어 있는지 알려 준다. 샌 이메일 주소가 열 개까지인 도메인은 [무료](https://haveibeenpwned.com/Subscription)라 일곱 명짜리 회사에는 넉넉하다. 이름이 나온 사람을 나무랄 일은 아니다. 뚫린 것은 그 사람이 쓰던 사이트다.

이렇게 해도 훔친 비밀번호로 들어온 로그인은 성공으로 남는다. 그러니 로그인 한 줄이 아니라 모양을 본다. 실패가 평소의 몇 배로 늘 때, 성공과 실패의 비율이 기울 때, 몇 달 조용하던 계정이 들어올 때가 그렇다. 처음 보는 기기에서 로그인했을 때는 본인에게 바로 알린다. 내가 아니라고 말해 줄 수 있는 사람은 본인뿐이다. 무엇으로 밤에 사람을 깨울지는 [27장](/study/security/27-detection) 4절에서 고른다.

## 6. 비밀번호 규칙이 바뀌었다

새싹농장의 가입 화면에는 오래된 규칙이 적혀 있다. 여덟 자 이상, 대문자와 숫자와 특수문자를 섞을 것, 90일마다 바꿀 것. 어디서나 보던 규칙이지만 지금의 지침은 대부분 반대로 말한다. 미국 국립표준기술연구소(NIST)가 2025년 7월에 고쳐 낸 [SP 800-63B-4](https://pages.nist.gov/800-63-4/sp800-63b.html)를 옛 상식과 나란히 놓으면 이렇다.

| 예전 상식 | 지금 지침 |
|---|---|
| 여덟 자면 된다 | 비밀번호만 쓰면 15자 이상, 다중 인증과 함께면 8자 이상 |
| 대문자, 숫자, 특수문자를 섞게 한다 | 섞으라고 강요하지 않는다 |
| 90일마다 바꾸게 한다 | 샜다는 증거가 있을 때만 바꾸게 한다 |
| 붙여 넣기를 막는다 | 비밀번호 관리자와 붙여 넣기를 허락한다 |
| 힌트와 보안 질문을 둔다 | 두지 않는다 |
| 샌 것인지 따로 보지 않는다 | 이미 샜거나 흔한 비밀번호를 거절한다 |

까닭은 사람이 규칙에 맞추는 방식에 있다. `password`를 쓰려던 사람에게 대문자와 숫자를 요구하면 `Password1`이 나오고, 기호까지 요구하면 `Password1!`이 나온다고 지침은 설명한다. 규칙은 지켰지만 공격자의 목록에도 똑같이 들어 있다. 자주 바꾸게 하는 것도 마찬가지다. 개인정보보호위원회가 2026년 11월에 고쳐 낸 [안내서](https://pipc.go.kr/np/cop/bbs/selectBoardArticle.do?bbsId=BS074&mCode=C020010000&nttId=12609)도 너무 자주 바꾸면 기억하기 쉬운 단순한 비밀번호를 쓰게 될 수 있다고 적었다.

콜로니얼의 비밀번호는 옛 규칙으로 보면 흠잡을 데가 없었다. 그런데도 다른 곳에서 이미 샌 비밀번호였다. 그래서 지금의 규칙은 복잡함 대신 두 가지를 묻는다. 충분히 긴가, 그리고 다른 곳에서 샌 적이 없는가.

새싹농장은 가입 화면을 이렇게 고쳤다. 열다섯 자 이상이면 무엇이든 받고, 4절의 검사로 이미 샌 것만 거절한다. 정기 변경은 없애고, 샌 것이 확인된 사람에게만 바꾸게 한다. 직원에게는 비밀번호 관리자를 나눠 주어 외울 것을 하나로 줄였다. 사이트마다 다른 비밀번호를 쓰라는 말은 외워야 하는 동안에는 지킬 수 없는 부탁이기 때문이다.

::: tip 오늘 할 수 있는 것
- Have I Been Pwned의 대시보드에 회사 도메인을 등록한다. 이메일 주소가 나온 사람부터 비밀번호를 바꾸고 다중 인증을 켠다.
- AWS의 자격 증명 보고서에서 다중 인증 없이 콘솔에 들어올 수 있는 사용자를 뽑는다. 루트가 나오면 그것부터 다중 인증을 걸고, 나머지 가운데 석 달 넘게 들어오지 않은 사용자는 없앤다.
- 지난 일주일의 로그인 성공과 실패를 세어 평소의 비율을 적어 둔다. 경보의 기준은 여기서 나온다.
:::

::: tip 핵심 정리
- 훔친 비밀번호로 들어온 로그인은 성공으로 남는다. 복잡한 비밀번호도 두 곳에서 쓰면 한 곳이 샐 때 함께 샌다.
- 주소마다 세는 제한은 시끄러운 공격만 막는다. 계정과 전체를 함께 세고, 전체가 움직이면 사람을 부르고 문턱을 높인다.
- 이미 샌 비밀번호는 가입할 때와 로그인할 때 거절한다. 밖으로 나가는 것은 해시의 앞 다섯 글자뿐이다.
- 안 쓰는 문은 잠그는 것이 아니라 없앤다. 남긴 문에는 다중 인증을 의무로 건다.
:::

::: details 확인 문제
1. 로그인 실패가 평소의 스무 배로 늘었다. 주소마다 1분에 다섯 번까지만 받고 있는데 막힌 주소는 하나도 없다. 무슨 일이 벌어지고 있다고 보고, 무엇부터 하겠는가?
2. 보안 점검에서 "비밀번호를 90일마다 바꾸고 특수문자를 넣게 하라"는 의견이 나왔다. 무엇이라고 답하겠는가?
3. 민지가 로그인했더니 이미 샌 비밀번호라는 결과가 나왔다. 그 화면에서 바로 새 비밀번호를 받으면 무엇이 문제인가?

**답 가이드**
1. 샌 비밀번호를 많은 주소에 흩어서 넣어 보는 공격으로 본다. 주소의 한도를 더 조이면 사무실처럼 주소를 함께 쓰는 사람만 막힌다. 먼저 실패가 몰린 동안 처음 보는 기기에서 성공한 로그인을 찾는다. 이미 뚫린 계정일 수 있기 때문이다. 그 계정들의 세션을 끊고 비밀번호를 다시 정하게 한다. 그다음 낯선 기기의 로그인에 확인을 하나 더 묻고, 같은 계정을 쓰는 다른 서비스도 함께 살핀다.
2. 지금 지침은 둘 다 강요하지 말라고 한다. 섞게 하면 뻔한 모양이 나오고, 자주 바꾸게 하면 단순해진다. 대신 길이를 열다섯 자로 늘리고, 이미 샌 비밀번호를 거절하고, 다중 인증을 건다. 바꾸게 하는 것은 샜다는 증거가 있을 때다.
3. 맞는 비밀번호를 적었다고 민지라는 보장이 없다. 이미 샌 비밀번호이니 공격자도 알고 있을 수 있다. 그 자리에서 새 비밀번호를 받으면 계정이 공격자에게 넘어갈 수 있다. 등록된 메일로 재설정 링크를 보내고, 그때까지 열려 있던 세션을 끊는다.
:::

## 다음 챕터

[다중 인증을 넘는 법과 Passkey](/study/security/07-mfa-bypass-passkey)에서는 이 장에서 여러 번 답으로 나온 다중 인증이 어떻게 뚫리는지, 뚫리지 않는 방식은 무엇이 다른지 본다.
