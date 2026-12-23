"""CH32 3절 같은 사람이 실행해도 SetUID 프로그램만 shadow에 쓰는 까닭 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 15, 17, 10, P["gray"])
    d.text(9.5, 20, "준호의 셸\nUID 1000", size=12)

    d.box(32, 27, 28, 11, P["blue"])
    d.text(46, 32.5, "편집기\n실제 UID 1000\n유효 UID 1000", size=11.5)
    d.box(32, 2, 28, 11, P["blue"], ec=P["accent"], lw=2.2)
    d.text(46, 7.5, "passwd (SetUID, 소유자 root)\n실제 UID 1000\n유효 UID 0", size=11.5)

    d.box(80, 15, 19, 10, P["green"])
    d.text(89.5, 20, "/etc/shadow\nroot만 쓴다", size=12)

    d.arrow(18.4, 22.5, 31.6, 31)
    d.text(23.4, 29.6, "실행", size=11, color=P["dim"])
    d.arrow(18.4, 17.5, 31.6, 9)
    d.text(23.4, 10.6, "실행", size=11, color=P["dim"])

    d.arrow(60.4, 31, 79.6, 22.8, color=P["orange"], ls="--")
    d.text(72, 30.4, "거부", size=12, color=P["orange"])
    d.arrow(60.4, 9, 79.6, 17.2)
    d.text(72.6, 9.6, "허용", size=12, color=P["accent"])


diagram("32-setuid-flow", draw, w=11, h=4.4, ymax=40)
