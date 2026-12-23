"""CH8 5절 디피-헬먼을 노린 중간자 공격: p = 23, g = 5, 공격자의 비밀값 3 (light/dark PNG)."""
from _common import act, msg, note, sequence

P, G, A, B, M = 23, 5, 7, 8, 3
PUB_A, PUB_B, PUB_M = (pow(G, x, P) for x in (A, B, M))
KEY_A, KEY_B = pow(PUB_M, A, P), pow(PUB_M, B, P)
assert (PUB_A, PUB_B, PUB_M, KEY_A, KEY_B) == (17, 16, 10, 14, 2)
assert KEY_A == pow(PUB_A, M, P) and KEY_B == pow(PUB_B, M, P)

sequence("08-mitm", [
    ("m", "민지\n(비밀값 7)", "gray"),
    ("x", "공격자\n(비밀값 3)", "brown"),
    ("j", "준호\n(비밀값 8)", "gray"),
], [
    msg("m", "x", "17"),
    msg("x", "j", "10 (민지인 척)", "orange"),
    msg("j", "x", "16"),
    msg("x", "m", "10 (준호인 척)", "orange"),
    act("m", "10을 7제곱한\n나머지 14", "green"),
    act("j", "10을 8제곱한\n나머지 2", "green"),
    act("x", "17을 3제곱한 나머지 14\n16을 3제곱한 나머지 2", "brown"),
    note("m", "x", "14로 암호화"),
    note("x", "j", "2로 암호화"),
], w=9.5)
