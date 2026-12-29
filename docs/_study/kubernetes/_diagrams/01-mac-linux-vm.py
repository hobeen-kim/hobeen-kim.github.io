"""01장 5절: 리눅스 서버와 맥에서 컨테이너가 놓이는 자리 (light/dark PNG)."""
from _common import diagram


def containers(d, x, y, w):
    gap = 2
    cw = (w - 2 * gap) / 3
    for i in range(3):
        cx = x + i * (cw + gap)
        d.box(cx, y, cw, 6.6, d.P["blue"])
        d.text(cx + cw / 2, y + 3.3, "컨테이너", size=9.5)


def draw(d):
    P = d.P
    d.text(23, 40.8, "리눅스 서버", size=12)
    d.box(3, 1.5, 40, 6, P["gray"])
    d.text(23, 4.5, "하드웨어", size=10)
    d.box(3, 9.2, 40, 6, P["gray"], ec=P["accent"], lw=2.6)
    d.text(23, 12.2, "리눅스 커널", size=10.5)
    containers(d, 3, 17.2, 40)

    d.text(75, 40.8, "맥", size=12)
    d.box(53, 1.5, 44, 6, P["gray"])
    d.text(75, 4.5, "하드웨어", size=10)
    d.box(53, 9.2, 44, 6, P["gray"])
    d.text(75, 12.2, "맥의 커널(Darwin)", size=10.5)
    d.box(53, 17.2, 44, 20.8, P["chip"])
    d.text(75, 35.4, "도커가 켜 둔 리눅스 가상 머신", size=10, color=P["dim"])
    d.box(55, 18.9, 40, 6, P["gray"], ec=P["accent"], lw=2.6)
    d.text(75, 21.9, "리눅스 커널", size=10.5)
    containers(d, 55, 26.4, 40)


diagram("01-mac-linux-vm", draw, w=10.5, h=4.5, ymax=43)
