"""CH07 4절 PKCE를 끼워 넣은 흐름과 가로챈 앱의 실패 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("07-pkce-flow", [
    ("c", "새싹농장 앱\n(클라이언트)", "blue"),
    ("u", "브라우저\n(민지)", "gray"),
    ("x", "손전등 앱\n(공격자)", "brown"),
    ("a", "인가 서버", "purple"),
], [
    act("c", "verifier를 만들고\nchallenge를 계산", "blue"),
    msg("c", "u", "인가 요청 주소를 연다\n(challenge)"),
    msg("u", "a", "인가 요청 (challenge)"),
    act("a", "로그인을 확인하고 코드에\nchallenge를 적어 둔다", "purple"),
    ret("a", "u", "saessak://callback으로 가라 (code)"),
    msg("u", "c", "code"),
    msg("c", "a", "토큰 요청 (code, verifier)"),
    act("a", "verifier를 해시해\nchallenge와 비교", "purple"),
    ret("a", "c", "액세스 토큰"),
    phase("코드가 손전등 앱으로 갔다면"),
    msg("x", "a", "토큰 요청\n(code)", "orange"),
    ret("a", "x", "400\ninvalid_grant"),
])
