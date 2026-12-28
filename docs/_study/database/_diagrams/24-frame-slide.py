"""24장 3절: 이동 평균의 프레임은 세 칸짜리로 내려가고, 누계의 프레임은 위가 고정된 채 늘어나는 모습 (light/dark PNG)."""
from matplotlib.patches import Polygon, Rectangle

from _common import diagram, cell, ROW_H

ROWS = [("7월", 311000), ("8월", 90000), ("9월", 640000), ("10월", 243000), ("11월", 225000), ("12월", 487500)]
W = (6.5, 10.5)


def panel(d, x, top, current, first, label, result):
    """현재 행이 current이고 first부터 current까지가 프레임인 작은 표."""
    P, w = d.P, sum(W)
    d.text(x + w / 2, top + 1.5, label, size=10)
    y = top
    for i, (month, sales) in enumerate(ROWS):
        y -= ROW_H
        inside = first <= i <= current
        for cx, cw, s in ((x, W[0], month), (x + W[0], W[1], str(sales))):
            cell(d, cx, y, cw, s, P["blue" if inside else "bg"], color=None if inside else P["dim"])
        if i == current:
            mid = y + ROW_H / 2
            d.ax.add_patch(Polygon([(x - 2.6, mid + 1.0), (x - 2.6, mid - 1.0), (x - 0.8, mid)],
                                   closed=True, facecolor=P["accent"], edgecolor="none", zorder=6))
    d.ax.add_patch(Rectangle((x, top - ROW_H * (current + 1)), w, ROW_H * (current - first + 1),
                             facecolor="none", edgecolor=P["accent"], linewidth=2.6, zorder=6))
    d.text(x + w / 2, top - ROW_H * len(ROWS) - 2.0, result, size=10.5)


def draw(d):
    P, top = d.P, 25.6
    xs = (4, 27, 57, 80)
    for x, current in zip(xs[:2], (3, 4)):
        frame = [s for _, s in ROWS[current - 2:current + 1]]
        panel(d, x, top, current, current - 2, f"{ROWS[current][0]} 행에서", f"평균 {round(sum(frame) / 3)}")
    for x, current in zip(xs[2:], (3, 4)):
        frame = [s for _, s in ROWS[:current + 1]]
        panel(d, x, top, current, 0, f"{ROWS[current][0]} 행에서", f"합 {sum(frame)}")
    d.text((xs[0] + xs[1] + sum(W)) / 2, top + 5.0, "석 달 평균: 앞의 두 행부터 지금 행까지", size=10.5)
    d.text((xs[2] + xs[3] + sum(W)) / 2, top + 5.0, "누계: 맨 앞 행부터 지금 행까지", size=10.5)
    mid = (xs[1] + sum(W) + xs[2]) / 2 - 0.8
    d.ax.plot([mid, mid], [1.0, top + 5.8], color=P["edge"], lw=1.0, zorder=1)


diagram("24-frame-slide", draw, w=10, h=3.2, xmax=100, ymax=32)
