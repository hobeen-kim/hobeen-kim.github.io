"""CH13 1절 서명한 디피-헬먼에 끼어든 공격자: 8장의 값 p = 23, g = 5, 비밀값 7, 8, 3 (light/dark PNG)."""
from _common import act, msg, sequence

P, G = 23, 5
PUB_A, PUB_B, PUB_M = (pow(G, x, P) for x in (7, 8, 3))
assert (PUB_A, PUB_B, PUB_M) == (17, 16, 10)

sequence("13-signed-dh", [
    ("m", "민지\n(비밀값 7)", "gray"),
    ("x", "공격자\n(비밀값 3)", "brown"),
    ("j", "준호\n(비밀값 8)", "gray"),
], [
    msg("m", "x", "17"),
    msg("x", "j", "10 (민지인 척)", "orange"),
    act("j", "받은 10과 보낼 16을 묶어\n자기 개인키로 서명", "purple"),
    msg("j", "x", "16, (10, 16)의 서명,\n준호의 인증서"),
    msg("x", "m", "10 (준호인 척), (10, 16)의 서명,\n준호의 인증서", "orange"),
    act("m", "인증기관의 공개키로 인증서를 확인하고\n준호의 공개키를 꺼낸다", "green"),
    act("m", "보낸 17과 받은 10의 서명이 아니다\n통신을 끊는다", "green"),
], w=9.8)
