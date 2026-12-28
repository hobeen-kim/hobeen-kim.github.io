"""25장 4절: 새 주문이 들어온 뒤 뷰는 바로 새 값을, 구체화된 뷰는 다음 새로 고침까지 옛 값을 보여 주는 시간표 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

LEFT, RIGHT = 25, 98.5
T1, T2, T3 = 36, 57, 84   # 새벽 3시, 오전 10시 15분, 다음 날 새벽 3시


def draw(d):
    P, ax = d.P, d.ax

    def span(x1, x2, y, s, fc, ec=None, lw=1.0, z=3):
        ax.add_patch(Rectangle((x1, y), x2 - x1, 4.4, facecolor=fc, edgecolor=ec or P["edge"], lw=lw, zorder=z))
        d.text((x1 + x2) / 2, y + 2.1, s, size=10.5)

    for x, s in ((T1, "새벽 3시\n새로 고침"), (T2, "오전 10시 15분\n새 주문 60,000원"), (T3, "다음 날 새벽 3시\n새로 고침")):
        ax.plot([x, x], [1.6, 17.6], color=P["dim"], lw=1.1, ls=(0, (4, 3)), zorder=5)
        d.text(x, 20.3, s, size=10)

    y1, y2 = 11.2, 3.2
    d.text(1, y1 + 3.2, "monthly_sales", size=10.5, ha="left")
    d.text(1, y1 + 0.9, "뷰", size=10, color=P["dim"], ha="left")
    d.text(1, y2 + 3.2, "monthly_saved", size=10.5, ha="left")
    d.text(1, y2 + 0.9, "구체화된 뷰", size=10, color=P["dim"], ha="left")

    span(LEFT, T2, y1, "487,500", P["gray"])
    span(T2, RIGHT, y1, "547,500", P["blue"])
    span(LEFT, T2, y2, "487,500", P["gray"])
    span(T3, RIGHT, y2, "547,500", P["blue"])
    span(T2, T3, y2, "487,500 (옛 값)", P["gray"], ec=P["orange"], lw=2.6, z=4)


diagram("25-stale-gap", draw, w=10, h=2.3, xmax=100, ymax=23)
