"""CH17 1절 같은 프로그램이 객체였다가 주체가 되는 두 번의 접근 (light/dark PNG)."""
from _common import diagram

SIZE = 11
YMAX = 29
W, H, Y = 21, 8.6, 18.6
NODES = [
    (1.0, "민지의 브라우저", "", "gray"),
    (39.5, "주문 프로그램", "web", "blue"),
    (78.0, "주문 테이블", "db", "green"),
]
HOPS = [("첫 번째 접근", 0, 1, 11.8), ("두 번째 접근", 1, 2, 3.8)]


def draw(d):
    P, ax = d.P, d.ax
    cx = [x + W / 2 for x, *_ in NODES]
    row = Y + H / 2
    for (x, name, host, color), c in zip(NODES, cx):
        d.box(x, Y, W, H, P[color])
        d.text(c, Y + (5.7 if host else H / 2), name, size=SIZE, weight="bold")
        if host:
            d.text(c, Y + 2.7, host, size=SIZE - 0.5)
    for a, b in ((0, 1), (1, 2)):
        x1, x2 = NODES[a][0] + W, NODES[b][0]
        mid = (x1 + x2) / 2
        d.arrow(x1, row, mid - 3.9, row)
        d.arrow(mid + 3.9, row, x2, row)
        d.box(mid - 3.9, row - 2.3, 7.8, 4.6, P["bg"], ec=P["accent"], lw=2.0)
        d.text(mid, row, "검사", size=SIZE - 0.5, color=P["accent"], weight="bold")
    for label, a, b, y in HOPS:
        x1, x2 = cx[a], cx[b]
        ax.plot([x1 + 4.8, x2 - 4.8], [y, y], color=P["dim"], lw=1.3, zorder=1)
        d.text((x1 + x2) / 2, y + 1.9, label, size=SIZE - 0.5, color=P["dim"])
        for x, role in ((x1, "주체"), (x2, "객체")):
            d.box(x - 4.4, y - 2.1, 8.8, 4.2, P["chip"])
            d.text(x, y, role, size=SIZE - 0.5)


diagram("17-subject-object", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
