"""CH02 2절 로그인부터 로그아웃까지 세션이 하는 일 (light/dark PNG)."""
from _common import sequence, msg, ret, phase

sequence("02-session-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("w", "새싹농장 웹", "blue"),
    ("s", "세션 저장소\n(장부)", "chip"),
], [
    msg("u", "w", "로그인 (아이디, 비밀번호)"),
    msg("w", "s", "적는다: Zx8Qm3… = 민지"),
    ret("w", "u", "Set-Cookie: SESSION=Zx8Qm3…"),
    phase("다음 요청"),
    msg("u", "w", "내 밭 보기\nCookie: SESSION=Zx8Qm3…"),
    msg("w", "s", "찾는다: Zx8Qm3…"),
    ret("s", "w", "민지"),
    ret("w", "u", "민지의 밭 목록"),
    phase("로그아웃"),
    msg("u", "w", "로그아웃\nCookie: SESSION=Zx8Qm3…"),
    msg("w", "s", "지운다: Zx8Qm3…"),
    ret("w", "u", "쿠키도 버리게 한다 (Max-Age=0)"),
])
