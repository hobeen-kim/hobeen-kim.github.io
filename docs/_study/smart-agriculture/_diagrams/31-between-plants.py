"""31장 1절: 줄 사이와 포기 사이. 줄만 맞춘 괭이와 포기를 알아보는 괭이가 지나간 뒤의 밭을 위에서 본 모습."""
import numpy as np
from matplotlib.patches import Circle, Ellipse

from _common import diagram, plt

ROWS = (30.5, 13.5)                          # 작물이 선 줄의 높이
HALF = 3.4                                   # 포기 사이로 칠 띠의 반 폭
STEP, FIRST, COUNT = 8.6, 5.2, 5             # 포기의 간격, 첫 포기의 자리, 포기 수


def draw(d):
    P, ax = d.P, d.ax

    def weed(x, y, gone):
        if gone:                             # 뽑힌 자리는 옅은 점으로만 남긴다
            ax.add_patch(Circle((x, y), 0.32, facecolor=P["edge"], edgecolor="none", alpha=0.55, zorder=4))
            return
        for a in (90, 210, 330):
            t = np.radians(a)
            ax.plot([x, x + 1.15 * np.cos(t)], [y, y + 1.15 * np.sin(t)], color=P["orange"], lw=2.2, zorder=6, solid_capstyle="round")

    def plant(x, y):
        for a in range(0, 180, 45):
            ax.add_patch(Ellipse((x, y), 5.0, 1.9, angle=a, facecolor=P["green"], edgecolor=P["edge"], lw=1.0, zorder=5))
        ax.add_patch(Circle((x, y), 0.55, facecolor=P["accent"], edgecolor="none", zorder=7))

    def field(x0, robot):
        w = 45
        ax.add_patch(plt.Rectangle((x0, 4), w, 36, facecolor=P["chip"], edgecolor=P["edge"], lw=1.2, zorder=1))
        for r in ROWS:
            ax.add_patch(plt.Rectangle((x0, r - HALF), w, 2 * HALF, facecolor=P["brown"], edgecolor="none", zorder=2))
        rng = np.random.default_rng(7)       # 두 밭에 같은 풀을 심는다
        for y in (37.3, 24.4, 19.6, 6.9):    # 줄 사이의 풀: 둘 다 없앤다
            for x in x0 + 3 + np.arange(6) * 7.7 + rng.uniform(-1.4, 1.4, 6):
                weed(x, y + rng.uniform(-0.8, 0.8), True)
        for r in ROWS:
            for i in range(COUNT):
                plant(x0 + FIRST + i * STEP, r)
            for i in range(COUNT - 1):       # 포기 사이의 풀: 로봇만 거의 없앤다
                mid = x0 + FIRST + (i + 0.5) * STEP
                for dx, dy in ((-0.9, 1.0), (1.0, -1.1)):
                    gone = robot and not (r == ROWS[0] and i == 2 and dx < 0)
                    weed(mid + dx, r + dy, gone)
        return x0 + w / 2

    a = field(1.0, False)
    b = field(54.0, True)
    d.text(a, 43.6, "줄만 맞춘 괭이", size=13, weight="bold")
    d.text(b, 43.6, "포기를 알아보는 괭이", size=13, weight="bold")

    # 날이 지나간 길
    y = 22.0
    plate = dict(boxstyle="square,pad=0.25", fc=P["chip"], ec="none")
    d.arrow(2.5, y, 44.5, y, lw=2.4)
    d.text(a, y + 0.05, "괭이날이 곧게 지나간 길", size=10)
    ax.texts[-1].set_bbox(plate)
    xs = np.linspace(54.0 + FIRST - STEP * 0.46, 54.0 + FIRST + STEP * 4.28, 500)
    phase = (xs - (54.0 + FIRST)) / STEP
    ys = ROWS[1] + HALF + 1.4 - (HALF + 1.6) * np.clip(np.cos(2 * np.pi * (phase - 0.5)), 0, None) ** 0.8
    ax.plot(xs, ys, color=P["accent"], lw=2.4, zorder=8)
    d.arrow(xs[-4], ys[-4], xs[-1] + 0.45, ys[-1] - 1.2, lw=2.4)
    d.text(b, y + 0.6, "포기 앞에서 비켰다가 사이로 들어가는 날", size=10)
    ax.texts[-1].set_bbox(plate)

    # 두 띠의 이름
    d.text(50.0, ROWS[0], "포기\n사이", size=11, weight="bold")
    d.text(50.0, y, "줄\n사이", size=11, weight="bold")
    d.text(50.0, ROWS[1], "포기\n사이", size=11, weight="bold")

    # 풀의 표시
    weed(37.0, 1.6, False)
    d.text(38.7, 1.6, "남은 풀", size=10, ha="left")
    weed(51.5, 1.6, True)
    d.text(52.7, 1.6, "없앤 풀", size=10, ha="left")


diagram("31-between-plants", draw, w=11.5, h=5.4, xmax=100, ymax=46.5)
