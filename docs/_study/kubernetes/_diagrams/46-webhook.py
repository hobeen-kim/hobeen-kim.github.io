"""46장 4절: API 서버가 웹훅 서버에게 묻고, 답이 없으면 failurePolicy대로 한다 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("46-webhook", [
    ("u", "개발자", "gray"),
    ("a", "API 서버", "purple"),
    ("w", "웹훅 서버\n(파드)", "blue"),
    ("c", "사내 달력", "gray"),
], [
    msg("u", "a", "디플로이먼트 만들기"),
    msg("a", "w", "이것을 저장해도 되나"),
    msg("w", "c", "지금 배포해도 되나"),
    ret("c", "w", "쉬는 시간"),
    ret("w", "a", "allowed: false", "orange"),
    ret("a", "u", "거절", "orange"),
    phase("웹훅 서버가 죽은 뒤"),
    msg("u", "a", "디플로이먼트 만들기"),
    msg("a", "w", "이것을 저장해도 되나", "orange"),
    act("a", "답이 없으면\nfailurePolicy대로", "purple"),
    ret("a", "u", "Fail이면 거절\nIgnore면 통과"),
], w=10)
