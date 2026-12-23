"""CH34 2절 TCP Wrapper가 두 파일을 보는 차례 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    top, h = 20, 11
    mid = top + h / 2
    d.box(1, top, 12, h, P["gray"])
    d.text(7, mid, "접속", size=12)
    for x, name in ((23, "hosts.allow"), (55, "hosts.deny")):
        d.box(x, top, 21, h, P["blue"])
        d.text(x + 10.5, mid, f"{name}에\n맞는 줄이 있나", size=11.5)
    d.box(87, top, 12, h, P["chip"], ec=P["accent"], lw=2.4)
    d.text(93, mid, "허용", size=12.5)

    d.arrow(13.3, mid, 22.7, mid)
    d.arrow(44.3, mid, 54.7, mid)
    d.arrow(76.3, mid, 86.7, mid)
    for x in (49.5, 81.5):
        d.text(x, mid + 2.4, "없다", size=11, color=P["dim"])

    for x, label, ec in ((33.5, "허용", "accent"), (65.5, "거부", "orange")):
        color = P[ec]
        d.arrow(x, top - 0.3, x, 11.6, color=color)
        d.text(x + 1.6, 15.8, "있다", size=11, color=P["dim"], ha="left")
        d.box(x - 6, 3, 12, 8.2, P["chip"], ec=color, lw=2.4)
        d.text(x, 7.1, label, size=12.5)


diagram("34-tcp-wrapper", draw, w=11, h=3.7, ymax=34)
