"""CH07 1절 같은 스킴을 등록한 앱이 코드를 가로채는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("07-intercept", [
    ("c", "새싹농장 앱\n(클라이언트)", "blue"),
    ("u", "브라우저\n(민지)", "gray"),
    ("x", "손전등 앱\n(공격자)", "brown"),
    ("a", "인가 서버", "purple"),
], [
    msg("c", "u", "인가 요청 주소를 연다"),
    msg("u", "a", "인가 요청 (client_id=farm-app)"),
    act("a", "민지의 로그인을 확인", "purple"),
    ret("a", "u", "saessak://callback으로 가라 (code)"),
    msg("u", "x", "같은 스킴을 등록한\n앱이 열린다 (code)", "orange"),
    msg("x", "a", "토큰 요청\n(code, client_id)", "orange"),
    ret("a", "x", "민지의\n액세스 토큰", "orange"),
])
