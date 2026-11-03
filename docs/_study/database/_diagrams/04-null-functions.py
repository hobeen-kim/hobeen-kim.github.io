"""4장: IFNULL과 COALESCE가 NULL을 만났을 때 값을 고르는 흐름."""
from matplotlib.patches import Polygon

from _common import diagram


def diamond(d, cx, cy, w, h, label):
    P = d.P
    pts = [(cx, cy + h / 2), (cx + w / 2, cy), (cx, cy - h / 2), (cx - w / 2, cy)]
    d.ax.add_patch(Polygon(pts, closed=True, facecolor=P["brown"], edgecolor=P["edge"],
                           linewidth=1.4, zorder=3))
    d.text(cx, cy, label, size=9.2)


def draw(d):
    P = d.P
    # COALESCE(phone, mobile, 'N/A')
    d.text(3, 47, "COALESCE(phone, mobile, 'N/A')", size=10.5, weight="bold", ha="left")
    y = 36
    d.box(3, y - 3.5, 12, 7, P["blue"])
    d.text(9, y, "phone", size=10)
    d.arrow(15.4, y, 18.6, y, lw=1.4)
    diamond(d, 25, y, 12, 9, "NULL?")
    d.arrow(31.2, y, 36.6, y, lw=1.4, color=P["orange"])
    d.text(34, y + 2.6, "예", size=9, color=P["orange"])
    d.box(37, y - 3.5, 12, 7, P["blue"])
    d.text(43, y, "mobile", size=10)
    d.arrow(49.4, y, 52.6, y, lw=1.4)
    diamond(d, 59, y, 12, 9, "NULL?")
    d.arrow(65.2, y, 70.6, y, lw=1.4, color=P["orange"])
    d.text(68, y + 2.6, "예", size=9, color=P["orange"])
    d.box(71, y - 3.5, 13, 7, P["gray"])
    d.text(77.5, y, "'N/A'", size=10)
    # 아니오 → 그 값을 돌려준다
    for cx, val in ((25, "phone 값"), (59, "mobile 값")):
        d.arrow(cx, y - 4.8, cx, 23.4, lw=1.4)
        d.text(cx + 1.2, 27.4, "아니오", size=9, color=P["accent"], ha="left")
        d.box(cx - 7, 17.5, 14, 5.6, P["green"])
        d.text(cx, 20.3, val, size=9.6)
    d.box(71, 17.5, 13, 5.6, P["green"])
    d.text(77.5, 20.3, "'N/A'", size=9.6)
    d.arrow(77.5, y - 3.9, 77.5, 23.4, lw=1.4)

    # IFNULL(bonus, 0)
    d.text(3, 11.2, "IFNULL(bonus, 0)", size=10.5, weight="bold", ha="left")
    y2 = 4.5
    d.box(25, y2 - 3, 12, 6, P["blue"])
    d.text(31, y2, "bonus", size=10)
    d.arrow(37.4, y2, 41.6, y2, lw=1.4)
    diamond(d, 48, y2, 12, 8, "NULL?")
    d.arrow(54.2, y2 + 1.2, 63.6, y2 + 2.6, lw=1.4, color=P["orange"])
    d.text(58.4, y2 + 4.2, "예", size=9, color=P["orange"])
    d.box(64, y2 + 0.4, 14, 5, P["green"])
    d.text(71, y2 + 2.9, "0", size=9.6)
    d.arrow(54.2, y2 - 1.2, 63.6, y2 - 2.6, lw=1.4)
    d.text(58.4, y2 - 4.6, "아니오", size=9, color=P["accent"])
    d.box(64, y2 - 5.4, 14, 5, P["green"])
    d.text(71, y2 - 2.9, "bonus 값", size=9.6)


def draw_wrap(d):
    d.ax.set_ylim(-2, 50)
    draw(d)


diagram("04-null-functions", draw_wrap, w=12, h=6.24, xmax=100, ymax=50)
