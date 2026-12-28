"""14장 3절: 주문마다 CASE 셋이 1이나 0을 적고, SUM이 세로로 더해 한 행이 되는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import ROW_H, cell, diagram

ROWS = [("20418", "paid"), ("20417", "shipping"), ("20416", "done"), None, ("20409", "canceled"), None]
KINDS = [("done", ("done",)), ("canceled", ("canceled",)), ("active", ("paid", "shipping"))]
SUMS = (10, 1, 2)
XA, WA = 6, (11, 13)
XB, WB = 46, 13


def draw(d):
    P = d.P
    top = 32.0
    d.text(XA, top + 1.4, "orders 13행", size=10.5, ha="left")
    d.text(XB, top + 1.4, "CASE가 행마다 적은 수", size=10.5, ha="left")
    y = top - ROW_H
    for x, w, s in ((XA, WA[0], "id"), (XA + WA[0], WA[1], "status")):
        cell(d, x, y, w, s, P["gray"], size=9.5)
    for i, (s, _) in enumerate(KINDS):
        cell(d, XB + i * WB, y, WB, s, P["gray"], size=9.5)
    for row in ROWS:
        y -= ROW_H
        if row is None:
            for x, w in ((XA, sum(WA)), (XB, 3 * WB)):
                cell(d, x, y, w, "…", P["bg"], color=P["dim"])
            continue
        cell(d, XA, y, WA[0], row[0], P["blue"])
        cell(d, XA + WA[0], y, WA[1], row[1], P["blue"])
        d.arrow(XA + sum(WA) + 0.6, y + ROW_H / 2, XB - 0.4, y + ROW_H / 2, lw=1.3, color=P["edge"])
        for i, (_, match) in enumerate(KINDS):
            one = row[1] in match
            cell(d, XB + i * WB, y, WB, "1" if one else "0", P["blue"] if one else P["bg"], color=None if one else P["dim"], size=11 if one else 10)
    base = y - 2.6
    for i, n in enumerate(SUMS):
        x = XB + i * WB
        d.arrow(x + WB / 2, y - 0.1, x + WB / 2, base + 0.1, lw=1.7)
        d.ax.add_patch(Rectangle((x, base - ROW_H), WB, ROW_H, facecolor=P["blue"], edgecolor=P["accent"], lw=2.4, zorder=3))
        d.text(x + WB / 2, base - ROW_H / 2 - 0.1, str(n), size=11.5)
    d.text(XB - 1.6, base - ROW_H / 2 - 0.1, "SUM이 세로로 더한다", size=10, color=P["accent"], ha="right")


diagram("14-case-count", draw, w=10, h=3.5, xmax=100, ymax=35)
