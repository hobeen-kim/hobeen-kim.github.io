"""10장 5절: runc, gVisor, Kata에서 앱과 서버의 커널 사이에 서는 것 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1.5, 2, 97, 7, P["gray"])
    d.text(50, 5.5, "서버의 커널", size=12)

    for x, name in ((3, "runc"), (36, "gVisor"), (69, "Kata")):
        d.box(x, 13.5, 28, 29, P["chip"])
        d.text(x + 14, 39.6, name, size=12.5)

    # runc: 앱이 서버의 커널에 바로 닿는다
    d.box(7, 29, 20, 7, P["blue"])
    d.text(17, 32.5, "앱", size=11)
    d.arrow(17, 28.6, 17, 9.5, color=P["orange"])
    d.text(18.3, 19.5, "시스템 콜", size=9.5, color=P["orange"], ha="left")

    # gVisor: Sentry가 받아 좁은 길로만 묻는다
    d.box(40, 29, 20, 7, P["blue"])
    d.text(50, 32.5, "앱", size=11)
    d.box(40, 16, 20, 7.5, P["purple"])
    d.text(50, 19.7, "Sentry", size=11.5)
    d.arrow(50, 28.6, 50, 23.9)
    d.text(51.3, 26.4, "시스템 콜", size=9.5, color=P["accent"], ha="left")
    d.arrow(50, 15.6, 50, 9.5, lw=1.1)
    d.text(51.3, 11.5, "몇 가지만", size=9.5, color=P["accent"], ha="left")

    # Kata: 가상 머신 안에 커널이 따로 있다
    d.box(71, 15, 24, 22.3, P["bg"], ec=P["accent"])
    d.box(73, 29, 20, 7, P["blue"])
    d.text(83, 32.5, "앱", size=11)
    d.box(73, 18.6, 20, 6.2, P["purple"])
    d.text(83, 21.7, "따로 둔 커널", size=11)
    d.text(83, 16.7, "가상 머신", size=9, color=P["dim"])
    d.arrow(83, 28.6, 83, 25.2)
    d.text(84.3, 26.9, "시스템 콜", size=9.5, color=P["accent"], ha="left")
    d.arrow(83, 14.6, 83, 9.5, lw=1.1)
    d.text(84.3, 11.5, "하이퍼바이저를 거쳐", size=9.5, color=P["accent"], ha="left")


diagram("10-three-walls", draw, w=11.5, h=5.4, ymax=44)
