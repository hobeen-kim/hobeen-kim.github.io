"""CH09 5절 폐기한 뒤 남은 액세스 토큰을 쓰면 (light/dark PNG)."""
from _common import sequence, msg, ret, act, phase

sequence("09-revoked-token", [
    ("x", "액세스 토큰을\n가진 쪽", "gray"),
    ("s", "스스로 확인하는\nAPI", "green"),
    ("q", "물어보는\nAPI", "green"),
    ("a", "인가 서버", "purple"),
], [
    phase("수확일지가 리프레시 토큰을 폐기한 뒤"),
    msg("x", "q", "남은 액세스 토큰으로 요청"),
    msg("q", "a", "이 토큰이 살아 있나"),
    ret("a", "q", "active: false"),
    ret("q", "x", "401"),
    msg("x", "s", "같은 토큰으로 요청"),
    act("s", "서명, 발급자, 대상, 만료를 본다\n어긋난 것이 없다", "green"),
    ret("s", "x", "200, 민지의 기록", "orange"),
])
