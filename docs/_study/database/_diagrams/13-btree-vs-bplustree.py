"""13장: B-Tree와 B+Tree 구조 비교 (같은 키 10~90)."""
from _common import diagram
from matplotlib.lines import Line2D

CW, CH = 5.0, 4.6


def node(d, x, y, keys, fc, data=False, ec=None):
    P = d.P
    for i, k in enumerate(keys):
        cx = x + i * CW
        d.box(cx, y, CW, CH, fc, ec=ec, lw=1.2, r=0.01)
        d.text(cx + CW / 2, y + CH / 2, str(k), size=10, weight="bold")
        if data:
            d.box(cx + 0.6, y - 3.4, CW - 1.2, 2.8, P["orange"], ec=P["orange"], lw=0.6, r=0.005)
            d.text(cx + CW / 2, y - 2.0, "행", size=7.5, color=P["bg"], weight="bold")
    return x, x + len(keys) * CW


def line(d, x1, y1, x2, y2):
    d.ax.add_line(Line2D([x1, x2], [y1, y2], color=d.P["edge"], lw=1.2, zorder=2))


def draw(d):
    P = d.P
    # ---------- B-Tree ----------
    d.text(30, 50, "B-Tree", size=13, weight="bold")
    rx, _ = node(d, 25, 36, [30, 60], P["blue"], data=True)
    kids = [(5, [10, 20]), (25, [40, 50]), (42, [70, 80, 90])]
    ptr_x = [25, 25 + CW, 25 + 2 * CW]
    for (kx, keys), px in zip(kids, ptr_x):
        node(d, kx, 20, keys, P["green"], data=True)
        line(d, px, 32.6, kx + len(keys) * CW / 2, 24.6)
    d.text(30, 8.5, "모든 노드에 키와 행이 함께 있다", size=9.5, color=P["dim"])

    # ---------- B+Tree ----------
    d.text(90, 50, "B+Tree", size=13, weight="bold")
    node(d, 85, 36, [30, 60], P["blue"])
    d.text(97, 38.3, "키만", size=9, color=P["accent"], weight="bold", ha="left")
    leaves = [(61, [10, 20, 30]), (82.5, [40, 50, 60]), (104, [70, 80, 90])]
    ptr_x = [85, 85 + CW, 85 + 2 * CW]
    for (lx, keys), px in zip(leaves, ptr_x):
        node(d, lx, 20, keys, P["green"], data=True)
        line(d, px, 36, lx + len(keys) * CW / 2, 24.6)
    for (lx, keys), (nx, _) in zip(leaves, leaves[1:]):
        d.arrow(lx + len(keys) * CW + 0.3, 22.3, nx - 0.3, 22.3, color=P["accent"],
                style="<|-|>", lw=1.6)
    d.text(90, 8.5, "행은 리프에만, 리프끼리 서로 연결", size=9.5, color=P["dim"])
    d.text(90, 4.5, "30과 60은 루트에 이정표로 한 번, 리프에 실제 행으로 한 번 나온다",
           size=8.5, color=P["dim"])

    # 범례 칩
    d.box(2, 44.5, 4.4, 2.8, P["orange"], ec=P["orange"], lw=0.6, r=0.005)
    d.text(7.5, 45.9, "= 실제 행(또는 행 위치)", size=8.5, color=P["dim"], ha="left")


diagram("13-btree-vs-bplustree", draw, w=12, h=5.3, xmax=120, ymax=53)
