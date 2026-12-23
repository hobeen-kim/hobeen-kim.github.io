"""CH12 4절 은닉서명: 내용을 가린 채 서명을 받고 벗긴다. n = 33, e = 3, d = 7 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

N, E, D = 33, 3, 7
BALLOT, MASK = 5, 2
HIDDEN = BALLOT * pow(MASK, E) % N
SIGNED = pow(HIDDEN, D, N)
OPENED = SIGNED * pow(MASK, -1, N) % N
assert (HIDDEN, SIGNED, pow(MASK, -1, N), OPENED) == (7, 28, 17, 14)
assert OPENED == pow(BALLOT, D, N) and pow(OPENED, E, N) == BALLOT

sequence("12-blind-signature", [
    ("m", "민지\n(조합원)", "gray"),
    ("c", "선거관리위원회\n(공개키 3, 개인키 7)", "purple"),
    ("b", "투표함", "green"),
], [
    act("m", "표 5에 2의 3제곱을 곱해\n가린다. 나머지 7", "gray"),
    msg("m", "c", "민지의 신원과 가린 표 7"),
    act("c", "투표권을 확인하고 서명한다\n7을 7제곱한 나머지 28", "purple"),
    ret("c", "m", "서명 28"),
    act("m", "2의 역원 17을 곱해\n벗긴다. 나머지 14", "gray"),
    phase("투표하는 날"),
    msg("m", "b", "이름은 적지 않고 표 5와 서명 14"),
    act("b", "14를 3제곱한 나머지 5\n표와 같으니 센다", "green"),
], w=9.5)
