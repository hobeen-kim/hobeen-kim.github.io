"""CH13 2절 새싹농장 API가 토큰을 바꿔 알림 서비스를 부르는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("13-exchange-flow", [
    ("w", "새싹농장 웹", "blue"),
    ("a", "새싹농장 API", "green"),
    ("k", "Keycloak", "purple"),
    ("n", "알림 서비스", "green"),
], [
    msg("w", "a", "준호에게 알리기\n+ 토큰(farm-api용)"),
    act("a", "토큰과 밭 주인을 확인", "green"),
    msg("a", "k", "토큰 교환 요청\nscope=notify.send"),
    act("k", "요청한 앱이 aud에 있나", "purple"),
    ret("k", "a", "새 토큰\n(farm-notify용)"),
    msg("a", "n", "알림 보내기 + 새 토큰"),
    act("n", "aud가 나인가\n누구의 일인가(sub)", "green"),
    ret("n", "a", "보냈다"),
    ret("a", "w", "알렸다"),
])
