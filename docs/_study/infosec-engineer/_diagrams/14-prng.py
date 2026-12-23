"""CH14 5절 의사난수 생성기: 짧은 진짜 난수(시드)에서 긴 수열을 계산해 낸다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.6, 34
Y = 14.5
BH = 8


def draw(d):
    P = d.P

    def node(x, s, color, w):
        d.box(x - w / 2, Y - BH / 2, w, BH, P[color])
        d.text(x, Y, s, size=11.5)

    d.box(24.5, 3.5, 47.5, 28.5, P["bg"], ec=P["accent"], lw=2.4)
    d.text(48.2, 6.5, "남이 알면 안 되는 곳", size=11.5)
    node(10.5, "잡음 모으기\n(진짜 난수)", "green", 18)
    node(33.5, "시드", "gray", 12)
    node(58, "내부 상태", "purple", 17)
    node(88.5, "난수로 쓸\n긴 수열", "blue", 18)
    d.arrow(19.5, Y, 27.5, Y, color=P["edge"])
    d.arrow(39.5, Y, 49.5, Y, color=P["edge"])
    d.arrow(66.5, Y, 79.5, Y)
    d.path([(62.5, Y + BH / 2), (62.5, 25), (53.5, 25), (53.5, Y + BH / 2)])
    d.text(58, 28, "다음 상태를 계산", size=11)


diagram("14-prng", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
