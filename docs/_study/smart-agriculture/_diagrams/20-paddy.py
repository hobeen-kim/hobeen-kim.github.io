"""20장 4절: 논의 물이 들고 나는 길. 물의 깊이는 크게 부풀려 그렸다."""
from _common import diagram, plt

GROUND, WATER, WEIR = 17, 27, 30.5   # 논바닥, 물의 겉, 물꼬의 턱


def rice(d, x):
    P, ax = d.P, d.ax
    for dx, h in ((-2.0, 11), (-0.8, 14), (0.6, 14.5), (1.9, 11.5)):
        ax.plot([x, x + dx * 0.45, x + dx], [GROUND, GROUND + h * 0.6, GROUND + h], color=P["accent"], lw=1.7, zorder=5)


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor="none", zorder=z))

    rect(8, 4, 84, GROUND - 4, "green", 1)
    rect(18, GROUND, 64, WATER - GROUND, "chip", 2)
    for x0, top in ((8, 35), (82, WEIR)):                       # 왼쪽 둑과 오른쪽 물꼬의 턱
        rect(x0, GROUND, 10, top - GROUND, "green", 3)
    ax.plot([8, 18, 18, 82, 82, 92], [35, 35, GROUND, GROUND, WEIR, WEIR], color=P["edge"], lw=1.6, zorder=4)
    ax.plot([18, 82], [WATER, WATER], color=P["accent"], lw=2.4, zorder=4)
    for x in (30, 41, 59, 70):
        rice(d, x)

    d.arrow(50, 47.5, 50, WATER + 1, lw=2.4)
    d.text(51.5, 45.6, "비", size=12, ha="left")
    d.arrow(5, 38.6, 21.5, 31.0, lw=2.4, rad=-0.18)
    d.text(3, 41.6, "대는 물", size=12, ha="left")
    d.arrow(65, WATER + 6, 65, 46, lw=2.4)
    d.text(66.5, 43.6, "잎과 수면에서 5 mm", size=12, ha="left")
    for x in (35.5, 64.5):
        d.arrow(x, GROUND - 0.6, x, 5.2, color=P["orange"], lw=2.4)
    d.text(50, 10.4, "바닥으로 새는 물 4~8 mm", size=12)
    d.arrow(80.5, WEIR + 1.6, 96, WEIR - 3.2, lw=2.0, ls="--", rad=-0.2)
    d.text(99, WEIR + 5.2, "턱을 넘는 물", size=11, ha="right")
    d.text(87, 23.8, "물꼬의 턱", size=10.5)
    ax.annotate("", (23.5, WATER), (23.5, GROUND), arrowprops=dict(arrowstyle="<->", color=P["dim"], lw=1.4), zorder=6)
    d.text(24.4, 21.8, "깊이", size=10.5, ha="left")


diagram("20-paddy", draw, w=10.5, h=5.2, xmax=100, ymax=50)
