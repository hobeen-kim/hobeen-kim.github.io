"""38장 3절: 길 하나에 나가는 문과 들어오는 문이 따로 있다 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(3, 7, 34, 20, P["chip"])
    d.box(63, 7, 34, 20, P["chip"])
    d.text(20, 30, "farm-web의 폴리시", size=10, color=P["dim"])
    d.text(80, 30, "farm-api의 폴리시", size=10, color=P["dim"])
    d.box(6, 12, 15, 10, P["blue"])
    d.text(13.5, 17, "farm-web", size=11)
    d.box(79, 12, 15, 10, P["blue"])
    d.text(86.5, 17, "farm-api", size=11)
    for x, s in ((34, "나가는 문\n(egress)"), (62.6, "들어오는 문\n(ingress)")):
        d.box(x, 10.5, 3.4, 13, P["green"], ec=P["accent"], lw=2)
        d.text(x + 1.7, 3, s, size=10)
    d.arrow(21.4, 17, 33.6, 17)
    d.arrow(37.8, 17, 62.2, 17)
    d.arrow(66.4, 17, 78.6, 17)
    d.text(50, 19.4, "10.244.1.89의 8080번으로", size=9.5, color=P["dim"])


diagram("38-two-doors", draw, w=9.5, h=3.2, ymax=32)
