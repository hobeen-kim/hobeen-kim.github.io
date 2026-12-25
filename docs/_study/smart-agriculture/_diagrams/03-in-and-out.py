"""3장 1절: 콩이 마른 몸 1 g을 만드는 동안 드나드는 것. 화살표의 굵기는 많고 적음만 보인다(비율대로 그리지 않았다)."""
import numpy as np
from matplotlib.patches import Polygon

from _common import diagram, plt

GROUND = 14


def draw(d):
    P, ax = d.P, d.ax

    def leaf(x, y, length, angle):
        """(x, y)에서 angle(도) 쪽으로 뻗은 잎 한 장."""
        t = np.linspace(0, 1, 40)
        half = 0.30 * length * np.sin(np.pi * t ** 0.75)
        a = np.radians(angle)
        along = length * t
        up = np.c_[x + along * np.cos(a) - half * np.sin(a), y + along * np.sin(a) + half * np.cos(a)]
        down = np.c_[x + along * np.cos(a) + half * np.sin(a), y + along * np.sin(a) - half * np.cos(a)]
        ax.add_patch(Polygon(np.r_[up, down[::-1]], closed=True, facecolor=P["green"], edgecolor=P["edge"], lw=1.3, zorder=4))
        ax.plot([x, x + 0.86 * length * np.cos(a)], [y, y + 0.86 * length * np.sin(a)], color=P["edge"], lw=1.0, zorder=5)

    def fat(x1, y1, x2, y2, width=2.6, head=3.4):
        """굵은 화살표. 선의 굵기로 그리면 촉이 뭉개져서 도형으로 그린다."""
        a, b = np.array([x1, y1], float), np.array([x2, y2], float)
        u = (b - a) / np.hypot(*(b - a))
        n = np.array([-u[1], u[0]])
        neck = b - u * head * 1.25
        pts = [a + n * width / 2, neck + n * width / 2, neck + n * head * 0.95, b,
               neck - n * head * 0.95, neck - n * width / 2, a - n * width / 2]
        ax.add_patch(Polygon(pts, closed=True, facecolor=P["accent"], edgecolor="none", zorder=4))

    ax.add_patch(plt.Rectangle((1, 1), 98, GROUND - 1, facecolor=P["gray"], edgecolor="none", zorder=1))
    ax.plot([1, 99], [GROUND, GROUND], color=P["edge"], lw=1.2, zorder=2)
    d.text(2.5, 11.6, "흙", size=11, color=P["dim"], ha="left")

    cx = 46
    ax.plot([cx, cx], [GROUND, 39.5], color=P["edge"], lw=4.5, zorder=3, solid_capstyle="round")
    for dx, dy in ((-7.5, -7), (-3.5, -9.5), (3.5, -9.5), (7.5, -7)):          # 뿌리
        t = np.linspace(0, 1, 20)
        ax.plot(cx + dx * t, GROUND + dy * t ** 1.5, color=P["edge"], lw=2.0, zorder=3)
    for y, side in ((22, -1), (28.5, 1), (35, -1)):                            # 잎자루 하나에 잎이 석 장
        tip = (cx + side * 5.5, y + 3)
        ax.plot([cx, tip[0]], [y, tip[1]], color=P["edge"], lw=2.4, zorder=3)
        for turn in (62, 0, -62):
            leaf(*tip, 9.5 if turn == 0 else 8, (180 if side < 0 else 0) + side * turn)
    for turn in (150, 90, 30):
        leaf(cx, 39.5, 8.5, turn)

    d.arrow(17, 50.5, 30.5, 42.5, color=P["dim"], lw=2.0)
    d.text(15.5, 51.3, "햇빛", size=12, ha="right")
    d.arrow(16.5, 32, 29, 32, lw=2.6)
    d.text(15.5, 32, "이산화탄소\n1.5 g쯤", size=12, ha="right")
    fat(61, 38, 72.5, 48.5)
    d.text(75.5, 47, "물\n거의 모두 잎으로 날아간다", size=12, ha="left")
    fat(74, 7.2, 57, 7.2)
    d.text(75.5, 7.2, "물 650~740 g", size=12, ha="left")
    d.arrow(21, 7.2, 36.5, 7.2, lw=1.2)
    d.text(20, 7.2, "양분 0.05 g쯤", size=12, ha="right")
    d.text(75.5, 26.5, "몸에 남는 것\n마른 무게 1 g", size=12, ha="left")
    d.arrow(74, 26.5, 61, 29.5, color=P["dim"], lw=1.4)


diagram("03-in-and-out", draw, w=10.2, h=5.6, xmax=102, ymax=56)
