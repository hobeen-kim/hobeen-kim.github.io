"""CH19 5절 토큰을 사람마다 하나 둘 때와 세션마다 하나 둘 때 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P

    def panel(x, title):
        d.box(x, 1.6, 46.5, 37, P["chip"])
        d.text(x + 23.2, 35.2, title, size=11.5)
        for y, name in ((20.6, "사무실 컴퓨터"), (6.0, "거실 노트북")):
            d.box(x + 2.5, y, 14, 9.4, P["gray"])
            d.text(x + 9.5, y + 4.7, name, size=10.2)

    panel(2, "사람마다 하나 (기본값)")
    d.box(29.5, 12.2, 16.5, 11.6, P["blue"], ec=P["orange"])
    d.text(37.7, 20.4, "민지의 토큰", size=10.8)
    d.text(37.7, 15.6, "나중에 로그인한\n쪽의 것만 남는다", size=9.6, color=P["orange"])
    d.arrow(19.2, 25.2, 28.8, 20.6, color=P["orange"], ls="--")
    d.arrow(19.2, 10.8, 28.8, 15.4)

    panel(51.5, "세션마다 하나")
    for y, name in ((20.6, "사무실 세션의 토큰"), (6.0, "거실 세션의 토큰")):
        d.box(78, y, 18, 9.4, P["blue"])
        d.text(87, y + 4.7, name, size=10.2)
        d.arrow(68.7, y + 4.7, 77.3, y + 4.7)


diagram("19-token-store", draw, w=10.5, h=4.1, ymax=40)
