"""CH8 4절 디피-헬먼 키 교환: p = 23, g = 5 (light/dark PNG)."""
from _common import act, msg, note, sequence

P, G, A, B = 23, 5, 7, 8
PUB_A, PUB_B = pow(G, A, P), pow(G, B, P)
KEY = pow(PUB_B, A, P)
assert (PUB_A, PUB_B, KEY) == (17, 16, 18) and KEY == pow(PUB_A, B, P)

sequence("08-dh-exchange", [
    ("m", "민지\n(비밀값 7)", "gray"),
    ("j", "준호\n(비밀값 8)", "gray"),
], [
    note("m", "j", "모두에게 공개한 값: p = 23, g = 5"),
    msg("m", "j", "5를 7제곱해 23으로 나눈 나머지 17"),
    msg("j", "m", "5를 8제곱해 23으로 나눈 나머지 16"),
    act("m", "받은 16을 7제곱해\n23으로 나눈 나머지 18", "green"),
    act("j", "받은 17을 8제곱해\n23으로 나눈 나머지 18", "green"),
], w=8.4)
