"""24장 4절: 셋째 행의 누계에 RANGE는 같은 때의 넷째 행까지 더하고 ROWS는 셋째 행까지만 더하는 모습 (light/dark PNG)."""
from matplotlib.patches import Polygon, Rectangle

from _common import diagram, table, cell, ROW_H

ROWS = [("2026-07-06", "상추 모종", "40000"), ("2026-07-06", "모종삽", "6000"),
        ("2026-09-02", "상추 모종", "96000"), ("2026-09-02", "퇴비 20kg", "18000")]
CURRENT = 2


def adds(d, x, top, w, head, taken, total, hot=None):
    """누계에 더하는 값의 열. taken보다 뒤의 행은 비우고, hot 칸은 주황 테두리를 두른다."""
    P = d.P
    y = top - ROW_H
    cell(d, x, y, w, head, P["gray"], size=9.5)
    for i, (_, _, amount) in enumerate(ROWS):
        y -= ROW_H
        inside = i < taken
        cell(d, x, y, w, amount if inside else "더하지 않는다", P["blue" if inside else "bg"],
             color=None if inside else P["dim"], size=10 if inside else 9.5)
        if i == hot:
            d.ax.add_patch(Rectangle((x, y), w, ROW_H, facecolor="none", edgecolor=P["orange"], linewidth=2.6, zorder=6))
    y -= ROW_H + 1.0
    cell(d, x, y, w, total, P["bg"], size=10.5)
    return y + ROW_H / 2


def draw(d):
    P, top = d.P, 24.4
    ys = table(d, 5, top, "민지네 농장이 산 것", ("day", "name", "amount"), ROWS, (13, 12, 10))
    mid = ys[CURRENT]
    d.ax.add_patch(Polygon([(2.2, mid + 1.0), (2.2, mid - 1.0), (4.2, mid)], closed=True,
                           facecolor=P["accent"], edgecolor="none", zorder=6))
    d.text(50, top + 1.4, "셋째 행의 누계에 더하는 값", size=10.5, ha="left")
    ty = adds(d, 50, top, 22, "적지 않았을 때(RANGE)", 4, "160000", hot=3)
    adds(d, 75, top, 22, "ROWS로 적었을 때", 3, "142000")
    d.text(47.5, ty, "더하면", size=10, color=P["dim"], ha="right")


diagram("24-tie-total", draw, w=10, h=2.8, xmax=100, ymax=28)
