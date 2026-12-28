"""57장 2절: 덤프가 테이블을 차례로 읽는 동안 들어온 주문이 어디에 담기나 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

H = 4.6
TABLES = (("member", 19), ("order_item", 41), ("orders", 63), ("product", 85))
W, CUT = 13.5, 52


def lane(d, y, title, got, note, color):
    """got은 새 주문이 담긴 테이블."""
    P = d.P
    d.text(1, y + 6.8, title, size=10.5, ha="left")
    for name, cx in TABLES:
        hot = name in got
        d.ax.add_patch(Rectangle((cx - W / 2, y), W, H, facecolor=P["blue"], edgecolor=P["orange"] if hot else P["edge"],
                                 lw=2.2 if hot else 1.1, zorder=3))
        d.text(cx, y + H / 2, name, size=10)
    for (_, a), (_, b) in zip(TABLES, TABLES[1:]):
        d.arrow(a + W / 2 + 0.3, y + H / 2, b - W / 2 - 0.3, y + H / 2, color=P["edge"], lw=1.4)
    d.text(TABLES[1][1], y - 2.0, note[0], size=9.5, color=P[color])
    d.text(TABLES[2][1], y - 2.0, note[1], size=9.5, color=P[color])


def draw(d):
    P = d.P
    d.ax.plot([CUT, CUT], [1.6, 30.0], color=P["accent"], lw=1.8, ls=(0, (4, 3)), zorder=2)
    d.text(CUT, 31.6, "20419번 주문이 들어온다", size=10, color=P["accent"])
    lane(d, 19.0, "락 없이 차례로 읽으면", ("orders",), ("20419번이 없다", "20419번이 있다"), "orange")
    lane(d, 5.0, "스냅샷 하나로 읽으면", (), ("20419번이 없다", "20419번이 없다"), "dim")
    d.ax.plot([11, 11], [4.0, 10.6], color=P["accent"], lw=2.4, zorder=5)
    d.text(6.0, 7.3, "여기서\n찍는다", size=9.5, color=P["accent"])


diagram("57-one-moment", draw, w=10, h=3.3, xmax=100, ymax=33)
