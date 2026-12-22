"""CH15 4절 새싹농장이 내준 코드가 공격자의 인가 서버로 가는 mix-up (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("15-mixup", [
    ("u", "브라우저\n(민지)", "gray"),
    ("c", "수확일지\n(클라이언트)", "blue"),
    ("x", "공격자의\n인가 서버", "brown"),
    ("a", "새싹농장\n인가 서버", "purple"),
], [
    msg("u", "c", "공격자의 서비스로\n로그인 누름"),
    ret("c", "u", "공격자의 서버로\n가라 (state)"),
    msg("u", "x", "인가 요청 (state)"),
    ret("x", "u", "새싹농장으로 가라\n(수확일지의 client_id, state)", "orange"),
    msg("u", "a", "로그인하고 허락한다"),
    ret("a", "u", "수확일지로 돌아가라 (민지의 코드, state, iss)"),
    msg("u", "c", "민지의 코드,\nstate, iss"),
    act("c", "세션에는 공격자의 서버로\n보냈다고 적혀 있다", "blue"),
    msg("c", "x", "토큰 요청\n(민지의 코드)", "orange"),
])
