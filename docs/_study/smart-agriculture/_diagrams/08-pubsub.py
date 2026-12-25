"""8장 2절: 센서 여섯이 받는 곳 넷에 저마다 보낼 때(24가닥)와 브로커 한 곳에 부칠 때(10가닥)."""
from matplotlib.patches import Circle

from _common import diagram

SENSORS = [f"{h}동 {w}" for h in (1, 2, 3) for w in ("온도", "습도")]
READERS = [("민지의 화면", "gray"), ("준호의 화면", "gray"), ("기록", "purple"), ("알림", "purple")]


def draw(d):
    P, ax = d.P, d.ax

    def panel(x0, title, broker):
        left, right = x0 + 10.5, x0 + 33
        sy = [37 - 6.2 * i for i in range(6)]
        ry = [34.6 - 8.6 * i for i in range(4)]
        d.text(x0 + 22, 44.6, title, size=12.5, weight="bold")
        for name, y in zip(SENSORS, sy):
            ax.add_patch(Circle((left, y), 0.95, facecolor=P["blue"], edgecolor=P["text"], lw=1.4, zorder=6))
            d.text(left - 2, y, name, size=10, ha="right")
        for (name, color), y in zip(READERS, ry):
            d.box(right, y - 2.3, 11.5, 4.6, P[color])
            d.text(right + 5.75, y, name, size=10)
        if broker:
            cx, cy = x0 + 21.8, 21.6
            for y in sy:
                ax.plot([left + 1, cx - 4.1], [y, cy + (y - cy) * 0.2], color=P["accent"], lw=1.6, zorder=2)
            for y in ry:
                d.arrow(cx + 3.9, cy + (y - cy) * 0.2, right - 0.1, y, lw=1.6)
            d.box(cx - 4, cy - 4.6, 8, 9.2, P["purple"])
            d.text(cx, cy, "브로커", size=11.5)
        else:
            for y in sy:
                for r in ry:
                    ax.plot([left + 1, right - 0.3], [y, r], color=P["orange"], lw=1.1, alpha=0.9, zorder=2)

    panel(1, "저마다 보내면 24가닥", False)
    panel(53, "한 곳에 부치면 10가닥", True)
    ax.plot([49.6, 49.6], [3, 46], color=P["edge"], lw=1.0, ls=":", zorder=1)


diagram("08-pubsub", draw, w=11.5, h=5.0, xmax=100, ymax=47)
