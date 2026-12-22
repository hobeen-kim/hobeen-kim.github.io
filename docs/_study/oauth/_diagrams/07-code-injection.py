"""CH07 5절 시크릿이 있는 서버를 거쳐 가는 코드 주입 (light/dark PNG)."""
from _common import sequence, msg, ret, act, note

sequence("07-code-injection", [
    ("u", "브라우저\n(민지)", "gray"),
    ("x", "브라우저\n(공격자)", "brown"),
    ("c", "수확일지\n(클라이언트)", "blue"),
    ("a", "인가 서버", "purple"),
], [
    ret("a", "u", "돌아가는 주소 (민지의 코드)"),
    note("u", "x", "쓰이지 않은 코드가\n공격자에게 새어 나간다"),
    msg("x", "c", "\"새싹농장 연결\"\n누름", "orange"),
    ret("c", "x", "인가 서버로\n가라 (state)"),
    msg("x", "a", "공격자의 계정으로 로그인", "orange"),
    ret("a", "x", "돌아가는 주소 (공격자의 코드, state)"),
    act("x", "주소의 코드만\n민지의 것으로 바꾼다", "brown"),
    msg("x", "c", "돌아가는 주소\n(민지의 코드, state)", "orange"),
    msg("c", "a", "토큰 요청\n(민지의 코드, 시크릿)"),
    ret("a", "c", "민지의\n액세스 토큰"),
    ret("c", "x", "민지의 작업 기록", "orange"),
])
