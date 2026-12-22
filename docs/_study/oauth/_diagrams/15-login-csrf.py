"""CH15 2절 공격자의 코드를 민지의 브라우저에 밀어 넣는 로그인 CSRF (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("15-login-csrf", [
    ("u", "브라우저\n(민지)", "gray"),
    ("x", "브라우저\n(공격자)", "brown"),
    ("c", "수확일지\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("x", "c", "로그인 누름"),
    ret("c", "x", "인가 서버로\n가라 (state)"),
    msg("x", "a", "공격자의 계정으로 로그인"),
    ret("a", "x", "돌아가는 주소 (공격자의 코드, state)"),
    act("x", "열지 않고\n주소만 챙긴다", "brown"),
    msg("x", "u", "링크를 보낸다", "orange"),
    msg("u", "c", "돌아가는 주소를 연다 (공격자의 코드, state)", "orange"),
    msg("c", "a", "토큰 요청\n(공격자의 코드)"),
    ret("a", "c", "공격자의\n토큰"),
    ret("c", "u", "공격자의 계정으로 로그인됨", "orange"),
])
