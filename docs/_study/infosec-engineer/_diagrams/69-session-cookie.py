"""CH69 1절 로그인 뒤 세션과 쿠키가 다음 요청에서 사용자를 알아보게 하는 순서 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("69-session-cookie", [
    ("u", "브라우저\n(민지)", "gray"),
    ("w", "web\n(주문 사이트)", "blue"),
    ("s", "세션 저장소\n(서버 안)", "green"),
], [
    msg("u", "w", "POST /login\n아이디와 비밀번호"),
    msg("w", "s", "번호 8f41…을 만들어\n민지라고 적는다"),
    ret("w", "u", "303 See Other\nSet-Cookie: __Host-sid=8f41…"),
    act("u", "쿠키를 보관한다", "gray"),
    phase("다음 요청"),
    msg("u", "w", "GET /orders\nCookie: __Host-sid=8f41…"),
    msg("w", "s", "8f41…은 누구인가"),
    ret("s", "w", "민지"),
    ret("w", "u", "200 OK\n민지의 주문 목록"),
], w=9.5)
