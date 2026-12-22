"""CH13 4절 훔친 코드를 끼워 넣어도 nonce가 달라 걸리는 과정 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("13-nonce", [
    ("x", "공격자의\n브라우저", "brown"),
    ("c", "새싹농장 웹\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("x", "c", "로그인 시작"),
    act("c", "nonce B를 만들어\n이 브라우저의 세션에 적는다", "blue"),
    ret("c", "x", "인가 서버로 가라 (nonce=B)"),
    msg("x", "a", "인가 요청 (nonce=B). 자기 계정으로 로그인한다"),
    ret("a", "x", "돌아가라 (공격자의 코드)"),
    msg("x", "c", "돌아오는 주소\n(훔친 민지의 코드)", "orange"),
    msg("c", "a", "토큰 요청 (민지의 코드)"),
    ret("a", "c", "민지의 ID 토큰\n(nonce=A)"),
    act("c", "세션에는 B, 토큰에는 A.\n다르므로 버린다", "blue"),
])
