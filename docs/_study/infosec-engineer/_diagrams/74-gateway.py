"""CH74 3절 게이트웨이가 먼저 거르고 API가 나머지를 확인하는 구성 (light/dark PNG)."""
from _common import diagram


def draw(d):
    P = d.P
    d.box(1, 12, 13, 12, P["gray"])
    d.text(7.5, 18, "휴대폰 앱\n(민지)", size=12)
    d.box(23, 2, 30, 32, P["chip"], ec=P["accent"], lw=2.4)
    d.text(38, 30.4, "게이트웨이", size=13, weight="bold", color=P["accent"])
    for i, t in enumerate(("TLS를 푼다", "너무 잦지 않은가 (429)", "토큰이 맞는가 (401)", "누가 무엇을 불렀나 기록")):
        y = 22.4 - i * 6.3
        d.box(25, y, 26, 5.2, P["bg"])
        d.text(38, y + 2.6, t, size=11.5)
    d.box(60, 2, 24, 32, P["blue"])
    d.text(72, 30.4, "주문 API", size=13, weight="bold")
    for i, t in enumerate(("이 일을 해도 되나 (403)", "이 주문의 주인인가 (404)", "이 칸을 바꿔도 되나", "값이 맞는가 (400)")):
        y = 22.4 - i * 6.3
        d.box(61.5, y, 21, 5.2, P["bg"])
        d.text(72, y + 2.6, t, size=11)
    d.box(90, 12, 9, 12, P["green"])
    d.text(94.5, 18, "db", size=13)
    d.arrow(14.3, 18, 22.6, 18)
    d.arrow(53.4, 18, 59.6, 18)
    d.arrow(84.4, 18, 89.6, 18)


diagram("74-gateway", draw, w=12, h=4.3, ymax=36)
