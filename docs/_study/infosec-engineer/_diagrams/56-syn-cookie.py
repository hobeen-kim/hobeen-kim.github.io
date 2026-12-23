"""CH56 3절 SYN 쿠키: 속인 SYN과 진짜 손님의 SYN이 가는 길 (light/dark PNG)."""
from _common import act, msg, note, phase, ret, sequence

sequence("56-syn-cookie", [
    ("x", "공격자", "brown"),
    ("s", "web\n(SYN 쿠키를 쓴다)", "blue"),
    ("m", "민지", "gray"),
], [
    phase("출발지를 속인 SYN"),
    msg("x", "s", "SYN", "orange"),
    act("s", "쿠키를 계산해 보내고\n줄에는 적지 않는다", "blue"),
    note("x", "s", "답은 속인 주소로 가고 아무도 돌아오지 않는다"),
    phase("진짜 손님"),
    msg("m", "s", "SYN"),
    ret("s", "m", "SYN+ACK, 순서 번호 = 쿠키"),
    msg("m", "s", "ACK, 확인 번호 = 쿠키 + 1"),
    act("s", "다시 계산해 맞으면\n그때 자리를 만든다", "green"),
], w=9.8)
