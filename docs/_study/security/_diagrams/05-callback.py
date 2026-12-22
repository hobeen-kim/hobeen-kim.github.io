"""지원 창구가 걸려 온 전화로 풀지 않고, 등록된 번호로 다시 거는 순서 (light/dark PNG)."""
from _common import sequence, msg, ret, act

sequence("05-callback", [
    ("x", "민지라고\n말하는 사람", "brown"),
    ("s", "지원 창구\n(소라)", "purple"),
    ("m", "민지\n(등록된 번호)", "gray"),
], [
    msg("x", "s", "인증을 풀어 달라고\n전화한다", "orange"),
    act("s", "풀지 않고 끊는다", "purple"),
    msg("s", "m", "등록된 번호로\n다시 건다"),
    ret("m", "s", "전화한 적이\n없다고 한다"),
    act("s", "요청을 멈추고 팀에 알린다", "purple"),
], w=9.0)
