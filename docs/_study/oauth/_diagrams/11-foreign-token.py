"""CH11 2절 남의 토큰으로 로그인하는 과정 (light/dark PNG)."""
from _common import sequence, msg, ret, phase

sequence("11-foreign-token", [
    ("u", "브라우저\n(민지)", "gray"),
    ("x", "공격자의 앱", "brown"),
    ("c", "수확일지 서버", "blue"),
    ("a", "새싹농장\n(인가 서버, API)", "purple"),
], [
    msg("u", "x", "\"새싹농장 연결\" 누름"),
    msg("u", "a", "새싹농장 화면에서 로그인하고 허락한다"),
    ret("a", "x", "민지의 액세스 토큰"),
    phase("공격자가 수확일지에 로그인한다"),
    msg("x", "c", "로그인 요청\n(3번의 토큰)", "orange"),
    msg("c", "a", "이 토큰의 주인은 누구인가"),
    ret("a", "c", "민지"),
    ret("c", "x", "민지로 로그인됨", "orange"),
])
