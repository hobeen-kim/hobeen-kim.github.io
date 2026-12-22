"""CH26 1절 비밀번호와 문자로 온 번호가 가짜 화면을 거쳐 넘어가는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret

sequence("26-relay", [
    ("u", "민지", "gray"),
    ("x", "가짜 로그인 화면\n(공격자)", "brown"),
    ("a", "인가 서버", "purple"),
], [
    msg("u", "x", "비밀번호를 넣는다"),
    msg("x", "a", "받은 비밀번호를 그대로 넣는다", "orange"),
    ret("a", "u", "문자로 번호를 보낸다"),
    msg("u", "x", "문자로 온 번호를 넣는다"),
    msg("x", "a", "받은 번호를 그대로 넣는다", "orange"),
    ret("a", "x", "로그인이 끝났다 (세션 쿠키)", "orange"),
])
