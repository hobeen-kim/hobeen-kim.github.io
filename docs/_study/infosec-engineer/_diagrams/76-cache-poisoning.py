"""CH76 1절 캐시 포이즈닝: 번호를 맞힌 가짜 답이 재귀 서버의 캐시에 들어간다 (light/dark PNG)."""
from _common import act, msg, phase, ret, sequence

sequence("76-cache-poisoning", [
    ("m", "민지의 PC", "gray"),
    ("r", "통신사의\n재귀 서버", "blue"),
    ("x", "공격자", "brown"),
    ("n", "ns\n(새싹농장)", "blue"),
], [
    msg("r", "n", "www.saessak.example의 주소는? (번호 27534)"),
    msg("x", "r", "번호만 바꾼\n가짜 답을 쏟아 낸다", "orange"),
    act("r", "번호가 맞은 가짜 답을\n캐시에 넣는다", "brown"),
    ret("n", "r", "203.0.113.10 (번호 27534). 늦어서 버려진다"),
    phase("TTL이 끝날 때까지"),
    msg("m", "r", "www.saessak.example의\n주소는?"),
    ret("r", "m", "198.51.100.23", "orange"),
], w=10.5)
