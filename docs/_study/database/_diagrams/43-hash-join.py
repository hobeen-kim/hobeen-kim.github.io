"""43장 2절: 회원 여섯을 번호를 4로 나눈 나머지에 따라 바구니에 담고, 주문마다 바구니 하나만 들여다보는 해시 조인 (light/dark PNG).

작은 가게 shop의 회원 여섯과 최근 주문 셋이다. 따라간 길과 들여다본 바구니는 청록이다.
"""
from matplotlib.patches import Rectangle

from _common import ROW_H, badge, diagram, table

TOP = 28.6
MEMBER = [("1041", "언덕농원"), ("1042", "민지네 농장"), ("1043", "초록영농조합"),
          ("1044", "햇살농협"), ("1045", "들꽃마을"), ("1046", "바람골농장")]
ORDERS = [("20418", "1042"), ("20417", "1044"), ("20416", "1046")]
BX, BW, BH, GAP = 40, 25, 5.2, 1.0   # 바구니의 왼쪽, 너비, 높이, 사이


def draw(d):
    P = d.P
    d.text(1, TOP + 4.6, "1. 담기", size=11.5, ha="left")
    d.text(99, TOP + 4.6, "2. 찾기", size=11.5, ha="right")
    my = table(d, 1, TOP, "member", ("id", "name"), MEMBER, (7, 14))
    oy = table(d, 82.4, TOP, "orders", ("id", "member_id"), ORDERS, (7, 9.6))
    d.text(BX + BW / 2, TOP + 1.4, "번호를 4로 나눈 나머지", size=10.5)

    used = {int(no) % 4 for _, no in ORDERS}
    by = {}
    for b in range(4):
        y = TOP - ROW_H * 0.2 - (b + 1) * BH - b * GAP
        by[b] = y + BH / 2
        d.ax.add_patch(Rectangle((BX, y), BW, BH, facecolor=P["chip"], edgecolor=P["edge"], lw=1.0, zorder=2))
        if b in used:
            d.ax.add_patch(Rectangle((BX, y), BW, BH, facecolor=P["accent"], alpha=0.38, edgecolor="none", zorder=3))
            d.ax.add_patch(Rectangle((BX, y), BW, BH, facecolor="none", edgecolor=P["accent"], lw=2.2, zorder=6))
        d.ax.plot([BX + 4, BX + 4], [y, y + BH], color=P["edge"], lw=1.0, zorder=5)
        d.text(BX + 2, by[b], str(b), size=11.5)
        inside = [f"{no} {name}" for no, name in MEMBER if int(no) % 4 == b]
        for k, s in enumerate(inside):
            d.text(BX + 5.2, by[b] + (0 if len(inside) == 1 else 1.25 - 2.5 * k), s, size=10, ha="left")

    for i, (no, _) in enumerate(MEMBER):
        d.arrow(22.3, my[i], BX - 0.2, by[int(no) % 4], color=P["edge"], lw=1.3)
    for n, (_, no) in enumerate(ORDERS):
        d.arrow(82.0, oy[n], BX + BW + 0.3, by[int(no) % 4], lw=1.9)
        badge(d, 80.4, oy[n] + (0.1 if n else 0.2), n + 1)


diagram("43-hash-join", draw, w=10, h=3.45, xmax=100, ymax=34.5)
