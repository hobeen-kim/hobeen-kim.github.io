"""CH75 2절 www.saessak.example의 주소를 찾는 길: 재귀 질의와 반복 질의 (light/dark PNG)."""
from _common import msg, ret, sequence

sequence("75-dns-lookup", [
    ("m", "민지의 PC", "gray"),
    ("r", "통신사의\n재귀 서버", "blue"),
    ("o", "루트 서버", "blue"),
    ("t", "example을\n맡은 서버", "blue"),
    ("n", "ns\n(새싹농장)", "blue"),
], [
    msg("m", "r", "www의 주소를\n찾아 달라"),
    msg("r", "o", "www의 주소는?"),
    ret("o", "r", "example을\n맡은 서버로"),
    msg("r", "t", "www의 주소는?"),
    ret("t", "r", "saessak.example을 맡은 ns로"),
    msg("r", "n", "www의 주소는?"),
    ret("n", "r", "203.0.113.10 (3,600초 동안 기억해도 된다)"),
    ret("r", "m", "203.0.113.10"),
], w=11)
