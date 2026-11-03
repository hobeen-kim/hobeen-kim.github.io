"""21장 그림: 락 없이 두 요청이 같은 재고를 읽고 쓰는 갱신 손실(Lost Update)."""
from _common import diagram


def lane(d, x, name, fc):
    P = d.P
    d.box(x - 9, 41.5, 18, 5.5, fc)
    d.text(x, 44.25, name, size=11)
    d.ax.plot([x, x], [10, 41.3], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)


def label(d, x, y, s, color, size=10):
    d.ax.text(x, y, s, fontsize=size, color=color, ha="center", va="center", zorder=6,
              bbox=dict(facecolor=d.P["bg"], edgecolor="none", pad=1.2))


def draw(d):
    P = d.P
    xa, xdb, xb = 12, 50, 88
    lane(d, xa, "요청 A (주문 1)", P["blue"])
    lane(d, xdb, "데이터베이스", P["green"])
    lane(d, xb, "요청 B (주문 2)", P["blue"])
    steps = [
        (36, xa, "① SELECT stock: 10을 읽음", "재고 10", False),
        (29, xb, "② SELECT stock: 10을 읽음", "재고 10", False),
        (22, xa, "③ UPDATE stock = 9 (10 - 1)", "재고 9", False),
        (15, xb, "④ UPDATE stock = 9 (10 - 1)", "재고 9", True),
    ]
    for y, x, text, value, bad in steps:
        end = xdb - 5.2 if x < xdb else xdb + 5.2
        color = P["orange"] if bad else P["accent"]
        d.arrow(x, y, end, y, color=color)
        label(d, (x + end) / 2, y + 2.0, text, color)
        d.box(xdb - 5, y - 2, 10, 4, P["brown"] if bad else P["chip"],
              ec=P["orange"] if bad else P["edge"], lw=1.8 if bad else 1.2)
        d.text(xdb, y, value, size=10.5)
    d.box(20, 2.5, 60, 5.5, P["brown"], ec=P["orange"], lw=1.6)
    d.text(50, 5.25, "주문은 2건 성공, 재고는 10에서 9로 1만 줄었다", size=11)


diagram("21-lost-update", draw, w=12, h=5.0, xmax=100, ymax=48)
