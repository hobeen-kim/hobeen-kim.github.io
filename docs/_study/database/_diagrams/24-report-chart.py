"""24장 5절: 달마다의 매출은 막대로, 석 달 평균은 선으로 그린 보고서의 그래프 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

MONTHS = ["7월", "8월", "9월", "10월", "11월", "12월"]
SALES = [311000, 90000, 640000, 243000, 225000, 487500]
AVG3 = [None, None, 347000, 324333, 369333, 318500]
BASE, UNIT = 4.6, 24.0 / 640000   # 바닥의 y, 1원의 높이
X0, STEP, BAR = 11, 13.6, 5.4


def draw(d):
    P, ax = d.P, d.ax
    xs = [X0 + STEP * i for i in range(6)]
    for x, month, s in zip(xs, MONTHS, SALES):
        ax.add_patch(Rectangle((x - BAR / 2, BASE), BAR, s * UNIT, facecolor=P["blue"], edgecolor=P["edge"], lw=1.0, zorder=2))
        d.text(x, BASE + s * UNIT + 1.3, f"{s:,}", size=10)
        d.text(x, BASE - 2.0, month, size=10.5)
    ax.plot([X0 - STEP / 2, xs[-1] + STEP / 2], [BASE, BASE], color=P["edge"], lw=1.0, zorder=3)

    pts = [(x, BASE + a * UNIT) for x, a in zip(xs, AVG3) if a]
    ax.plot(*zip(*pts), color=P["accent"], lw=2.4, marker="o", ms=8.5, mec=P["bg"], mew=1.6, zorder=5, solid_capstyle="round")
    d.text(pts[2][0], pts[2][1] + 1.9, "369,333", size=10)
    d.text(pts[3][0] + BAR / 2 + 1.2, pts[3][1], "318,500", size=10, ha="left")

    lx, ly = 47, BASE + 26.4
    ax.add_patch(Rectangle((lx, ly - 0.8), 2.6, 1.6, facecolor=P["blue"], edgecolor=P["edge"], lw=1.0, zorder=2))
    d.text(lx + 3.6, ly - 0.1, "그달의 매출", size=10, ha="left")
    ax.plot([lx + 16, lx + 19.8], [ly, ly], color=P["accent"], lw=2.4, zorder=5)
    d.text(lx + 20.8, ly - 0.1, "석 달 평균(9월부터)", size=10, ha="left")


diagram("24-report-chart", draw, w=9, h=3.4, xmax=90, ymax=34)
