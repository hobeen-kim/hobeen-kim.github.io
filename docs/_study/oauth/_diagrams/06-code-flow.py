"""CH06 2절 인가 코드 흐름 전체 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note, phase

sequence("06-code-flow", [
    ("u", "브라우저\n(민지)", "gray"),
    ("c", "수확일지\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
    ("r", "새싹농장 API", "green"),
], [
    msg("u", "c", "\"새싹농장 연결\" 누름"),
    ret("c", "u", "인가 서버 주소로 가라"),
    msg("u", "a", "인가 요청 (client_id, redirect_uri, scope, state)"),
    act("a", "민지에게 로그인과 동의를 받는다", "purple"),
    ret("a", "u", "redirect_uri로 가라 (code, state)"),
    msg("u", "c", "돌아오는 주소 (code, state)"),
    note("c", "a", "여기부터는 브라우저를 거치지 않는다"),
    msg("c", "a", "토큰 요청 (code)\n+ 클라이언트 인증"),
    ret("a", "c", "액세스 토큰"),
    phase("작업 기록이 필요할 때마다"),
    msg("c", "r", "작업 기록 요청 (액세스 토큰)"),
    ret("r", "c", "민지의 작업 기록"),
])
