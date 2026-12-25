"""29장 3절: 검정기준이 장애물을 놓는 다섯 자리. 위에서 내려다본 모습이다."""
from matplotlib.patches import Circle

from _common import diagram, plt

M = 8.0                                            # 1 m를 그리는 길이
HALF = 1.2 * M                                     # 작업 폭 2.4 m의 절반
CY, R = 19.5, 2.35                                 # 기계의 한가운데, 장애물의 크기(보기 쉽게 키웠다)
X = 62.0                                           # 장애물이 놓인 줄


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z=3):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P["edge"], lw=1.3, zorder=z))

    ax.add_patch(plt.Rectangle((8, CY - HALF), 86, 2 * HALF, facecolor=P["green"], edgecolor="none", zorder=1))
    for s in (-1, 1):
        ax.plot([8, 94], [CY + s * HALF] * 2, color=P["edge"], lw=1.3, ls=(0, (5, 3)), zorder=2)
    # 로터리와 트랙터
    rect(12, CY - HALF, 5.4, 2 * HALF, "brown")
    rect(17.4, CY - 1.1, 2.6, 2.2, "gray")
    rect(20, CY - 3.9, 19, 7.8, "brown", 4)
    for wx, wl in ((21, 7.6), (33, 5.0)):
        for s in (-1, 1):
            rect(wx, CY + s * 5.4 - 1.3, wl, 2.6, "gray", 5)
    d.text(29.5, CY, "트랙터", size=11)
    d.ax.text(14.7, CY, "로터리", fontsize=10.5, color=P["text"], ha="center", va="center", rotation=90, zorder=6)
    d.arrow(41, CY, 52, CY, lw=2.4)
    d.text(46.5, CY + 2.6, "가는 쪽", size=10, color=P["dim"])

    off = {4: HALF + 1.0 + R, 2: HALF - R, 1: 0, 3: -HALF + R, 5: -HALF - 1.0 - R}
    for n, dy in off.items():
        stop = n <= 3
        ax.add_patch(Circle((X, CY + dy), R, facecolor=P["bg"], edgecolor=P["orange" if stop else "accent"], lw=2.6, zorder=6))
        ax.text(X, CY + dy, str(n), fontsize=12, color=P["text"], ha="center", va="center", fontweight="bold", zorder=7)
    d.text(67.5, CY, "1, 2, 3: 닿기 전에 선다", size=12, color=P["orange"], weight="bold", ha="left")
    for n in (4, 5):
        d.text(67.5, CY + off[n], f"{n}: 알아보되 서지 않고 간다", size=12, color=P["accent"], weight="bold", ha="left")

    ax.annotate("", (9.6, CY - HALF), (9.6, CY + HALF), arrowprops=dict(arrowstyle="<->", color=P["dim"], lw=1.3), zorder=6)
    d.text(7.4, CY + 1.6, "작업 폭", size=10, color=P["dim"], ha="right")
    d.text(7.4, CY - 1.6, "2.4 m", size=10, color=P["dim"], ha="right")


diagram("29-five-obstacles", draw, w=10, h=3.9, xmax=100, ymax=39)
