"""CH47 2절 무한히 세기. C로 가는 회선이 끊긴 뒤 A와 B가 서로의 말을 믿고 홉 수를 올린다 (light/dark PNG)."""
from _common import act, msg, phase, sequence

sequence("47-count-to-infinity", [
    ("a", "라우터 A\n(C까지 2홉)", "gray"),
    ("b", "라우터 B\n(C까지 1홉)", "gray"),
    ("c", "라우터 C\n(목적지)", "blue"),
], [
    phase("B와 C 사이의 회선이 끊긴다"),
    msg("a", "b", "나는 C까지 2홉이다"),
    act("b", "2 + 1 = 3홉, A를 거친다", "brown"),
    msg("b", "a", "나는 C까지 3홉이다"),
    act("a", "3 + 1 = 4홉, B를 거친다", "brown"),
    msg("a", "b", "나는 C까지 4홉이다"),
    phase("되풀이하다가 16이 되면 닿을 수 없는 곳으로 친다"),
], w=9.5)
