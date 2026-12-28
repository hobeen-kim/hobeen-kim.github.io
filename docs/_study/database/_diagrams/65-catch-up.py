"""65장 6절: 통째로 복사한 다음 바뀐 것을 따라잡고, 몇 초만 멈추고 접속을 옮기는 시간표."""
from _common import badge, diagram


def draw(d):
    P = d.P
    y_old, y_copy, y_new = 26, 15, 4

    def bar(x1, x2, y, label, fill, ec=None):
        d.box(x1, y, x2 - x1, 6.4, P[fill], ec=ec)
        d.text((x1 + x2) / 2, y + 3.1, label, size=10.5)

    d.text(13, y_old + 3.2, "옛 데이터베이스", size=10.5, ha="right")
    d.text(13, y_copy + 3.2, "옮기는 도구", size=10.5, ha="right")
    d.text(13, y_new + 3.2, "새 데이터베이스", size=10.5, ha="right")
    for y in (y_old, y_copy, y_new):
        d.ax.plot([15, 99], [y - 1.6, y - 1.6], color=P["edge"], lw=0.8, ls=":", zorder=1)

    bar(16, 70, y_old, "주문을 받는다", "purple")
    bar(74, 99, y_old, "며칠 그대로 둔다", "chip")
    bar(18, 40, y_copy, "통째로 복사", "gray")
    bar(42, 71.5, y_copy, "바뀐 것을 로그로 따라잡기", "gray", ec=P["accent"])
    bar(74, 99, y_new, "주문을 받는다", "purple")

    d.ax.axvspan(70.4, 73.8, ymin=0.02, ymax=0.9, color=P["orange"], alpha=0.35, lw=0, zorder=0)
    d.text(72.1, 34.6, "몇 초 멈춤", size=10, color=P["orange"])
    badge(d, 18, y_copy + 6.4, 1)
    badge(d, 42, y_copy + 6.4, 2)
    badge(d, 72.1, 23.2, 3)
    badge(d, 74, y_new + 6.4, 4)


diagram("65-catch-up", draw, w=10.5, h=3.9, xmax=100, ymax=37)
