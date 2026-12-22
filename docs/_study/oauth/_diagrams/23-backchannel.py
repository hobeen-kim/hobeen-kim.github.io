"""CH23 5절 back-channel logout이 다른 앱의 세션을 끝내는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("23-backchannel", [
    ("u", "브라우저\n(민지)", "gray"),
    ("f", "새싹농장 웹", "blue"),
    ("a", "인가 서버", "purple"),
    ("s", "밭 통계 사이트", "blue"),
], [
    msg("u", "f", "로그아웃 누름"),
    act("f", "자기 세션을 지운다", "blue"),
    ret("f", "u", "302 인가 서버의\n로그아웃 주소로"),
    msg("u", "a", "id_token_hint, 인가 서버의 쿠키"),
    act("a", "자기 세션을 끝낸다", "purple"),
    msg("a", "s", "POST\n로그아웃 토큰"),
    act("s", "토큰을 확인하고\nsid로 세션을 찾아 지운다", "blue"),
    ret("s", "a", "200"),
    ret("a", "u", "302 새싹농장 웹으로"),
    phase("밭 통계 사이트를 새로 고치면"),
    msg("u", "s", "통계를 달라 (앱의 쿠키)"),
    ret("s", "u", "세션이 없다. 302 인가 서버로"),
])
