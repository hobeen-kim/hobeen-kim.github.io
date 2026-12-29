"""32장 3절: 라벨이 맞는 파드는 모두 목록에 적히고, 노드의 규칙은 준비된 것만 쓴다 (light/dark PNG)."""
from _common import diagram

ROWS = [("…-8s55b", "10.244.1.119", True), ("…-9mtkm", "10.244.2.81", True),
        ("…-dt4mg", "10.244.1.120", True), ("slow", "10.244.2.87", False)]
YS = [30, 22.5, 15, 7.5]


def draw(d):
    P = d.P
    d.text(14, 38, "app: farm-api 라벨이 붙은 파드", size=10.5)
    d.box(36, 2.5, 34, 33, P["green"])
    d.text(53, 38, "엔드포인트슬라이스", size=10.5)
    d.box(82, 10.5, 16.5, 25, P["chip"])
    d.text(90.2, 38, "노드마다의 규칙", size=10.5)
    for (name, ip, ready), y in zip(ROWS, YS):
        d.box(3, y - 2.8, 22, 5.6, P["blue"], ec=None if ready else P["orange"])
        d.text(14, y, name, size=10)
        d.arrow(25.5, y, 35.6, y, lw=1.5, color=None if ready else P["orange"])
        d.box(37.5, y - 2.6, 31, 5.2, P["bg"], ec=None if ready else P["orange"])
        d.text(39.3, y, ip, size=9.5, ha="left")
        d.text(67, y, f"ready: {'true' if ready else 'false'}", size=9.5, ha="right",
               color=None if ready else P["orange"])
        if ready:
            d.arrow(70.4, y, 81.6, y, lw=1.5)
            d.text(90.2, y, ip, size=9.5)


diagram("32-ready-list", draw, w=10, h=4.1, ymax=41)
