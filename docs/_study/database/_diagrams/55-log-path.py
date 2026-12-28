"""55장 1, 2절: 쓰기는 프라이머리로, 보고서와 목록은 레플리카로 가고, 바뀐 것은 로그로 건너간다 (light/dark PNG)."""
from _common import badge, diagram


def draw(d):
    P = d.P
    d.box(1.5, 14.6, 14.5, 10.8, P["gray"])
    d.text(8.75, 20.0, "앱 서버", size=11)
    for y, name in ((22.6, "프라이머리"), (2.0, "레플리카")):
        d.box(37.0, y, 61.5, 15.4, P["purple"])
        d.text(39.0, y + 13.0, name, size=11, ha="left")
    d.box(41.0, 25.0, 17.5, 7.4, P["blue"])
    d.text(49.75, 28.7, "데이터", size=10.5)
    d.box(77.0, 25.0, 18.0, 7.4, P["brown"])
    d.text(86.0, 28.7, "바이너리 로그", size=10.5)
    d.box(41.0, 4.4, 17.5, 7.4, P["blue"])
    d.text(49.75, 8.1, "데이터", size=10.5)
    d.box(77.0, 4.4, 18.0, 7.4, P["brown"])
    d.text(86.0, 8.1, "릴레이 로그", size=10.5)

    d.arrow(16.4, 22.4, 40.6, 28.7)
    d.text(24.6, 28.6, "주문(쓰기)", size=10)
    d.arrow(40.6, 8.1, 16.4, 17.0, ls="--")
    d.text(24.0, 10.2, "보고서, 목록(읽기)", size=10)

    d.arrow(58.9, 28.7, 76.6, 28.7)
    badge(d, 61.4, 28.7, 1)
    d.text(68.6, 30.6, "적는다", size=9.5)
    d.arrow(86.0, 24.6, 86.0, 12.2)
    badge(d, 86.0, 21.0, 2)
    d.text(88.0, 20.0, "받아 적는다", size=9.5, ha="left")
    d.arrow(76.6, 8.1, 58.9, 8.1)
    badge(d, 74.1, 8.1, 3)
    d.text(66.6, 10.0, "따라 한다", size=9.5)


diagram("55-log-path", draw, w=10, h=4.0, xmax=100, ymax=40)
