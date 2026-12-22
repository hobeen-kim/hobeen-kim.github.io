"""CH17 4절 BFF로 로그인하는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("17-bff-login", [
    ("u", "브라우저\n(민지)", "gray"),
    ("b", "BFF\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    msg("u", "b", "로그인 주소로 이동"),
    act("b", "state와 code_verifier를 만들어\n이 브라우저의 것으로 적어 둔다", "blue"),
    ret("b", "u", "인가 서버로 가라\n(state, code_challenge)"),
    msg("u", "a", "인가 요청"),
    act("a", "민지에게 로그인을 받는다", "purple"),
    ret("a", "u", "BFF의 콜백으로 가라 (code, state)"),
    msg("u", "b", "콜백 (code, state)"),
    msg("b", "a", "토큰 요청\n(code, code_verifier, 시크릿)"),
    ret("a", "b", "액세스 토큰, 리프레시 토큰"),
    act("b", "토큰을 민지의 세션에 넣는다", "blue"),
    ret("b", "u", "첫 화면으로 가라\n+ 세션 쿠키"),
])
