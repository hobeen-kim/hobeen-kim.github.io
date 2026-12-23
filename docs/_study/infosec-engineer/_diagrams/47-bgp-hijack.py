"""CH47 4절 BGP 하이재킹. 남의 /21 안의 /24를 알려 더 긴 프리픽스로 통신을 끌어간다 (light/dark PNG)."""
from _common import diagram

SIZE = 10.5


def draw(d):
    P = d.P

    def cloud(x, y, w, h, title, sub, fc, ec=None):
        d.box(x, y, w, h, fc, ec=ec)
        d.text(x + w / 2, y + h / 2 + 1.7, title, size=SIZE)
        d.text(x + w / 2, y + h / 2 - 1.7, sub, size=SIZE - 1, color=P["dim"])

    cloud(1, 16.5, 14, 8.6, "이용자", "브라우저", P["gray"])
    cloud(27, 15.4, 22, 10.8, "이용자의 통신사", "AS 64500", P["chip"])
    cloud(70, 29.4, 28, 9.6, "대역의 주인", "AS 64501", P["blue"])
    cloud(70, 2.6, 28, 9.6, "공격자가 쥔 망", "AS 64511", P["brown"])

    # 알림(점선): 두 AS가 통신사에 알리는 대역
    d.arrow(69.4, 34.2, 47, 26.8, color=P["edge"], ls="--", lw=1.6)
    d.arrow(69.4, 7.4, 47, 14.8, color=P["orange"], ls="--", lw=1.6)
    d.text(56, 34.0, "/21 전체를 알린다", size=SIZE - 0.5, ha="center")
    d.text(56, 7.0, "그 안의 /24 하나를 알린다", size=SIZE - 0.5, ha="center")

    # 통신: 더 긴 프리픽스로 간다
    d.arrow(15.6, 20.8, 26.4, 20.8, color=P["accent"], lw=2.4)
    d.path([(49.6, 20.8), (84, 20.8), (84, 13.0)], color=P["orange"], lw=2.8)
    d.text(67, 23.4, "/24가 더 길다. 이쪽으로 보낸다", size=SIZE - 0.5, color=P["orange"])


diagram("47-bgp-hijack", draw, w=10.4, h=4.3, ymax=41.5)
