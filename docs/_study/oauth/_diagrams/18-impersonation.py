"""CH18 2절 손전등 앱이 새싹농장 앱의 이름으로 로그인을 시작하는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("18-impersonation", [
    ("x", "손전등 앱\n(공격자)", "brown"),
    ("u", "시스템 브라우저\n(민지)", "gray"),
    ("a", "인가 서버", "purple"),
], [
    act("x", "자기 verifier를 만든다", "brown"),
    msg("x", "u", "client_id=farm-app으로\n인가 요청 주소를 연다", "orange"),
    msg("u", "a", "인가 요청과\n민지의 로그인 쿠키"),
    ret("a", "u", "화면 없이\nsaessak://callback으로 가라 (code)"),
    msg("u", "x", "같은 스킴을 등록한\n앱이 열린다 (code)", "orange"),
    msg("x", "a", "토큰 요청 (code, 자기 verifier)", "orange"),
    ret("a", "x", "민지의 액세스 토큰", "orange"),
])
