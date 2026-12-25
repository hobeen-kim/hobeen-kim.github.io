"""5장 4절: 흙에 묻은 세 가지 센서가 저마다 재는 것."""
import numpy as np
from matplotlib.patches import Ellipse

from _common import diagram, plt

GROUND, BOTTOM = 31, 6.5             # 땅의 겉면과 그림에 담은 흙의 밑바닥
WIDTH = 30


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z=4, ec="edge", lw=1.2):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P[ec], lw=lw, zorder=z))

    def panel(x0, title, what):
        rect(x0, BOTTOM, WIDTH, GROUND - BOTTOM, "green", z=1)
        d.text(x0 + WIDTH / 2, 46.4, title, size=13, weight="bold")
        d.text(x0 + WIDTH / 2, 3, what, size=11)

    # 정전용량: 바늘 사이에 전기장을 건다
    x0 = 1.5
    cx = x0 + WIDTH / 2
    panel(x0, "정전용량 방식", "전기를 얼마나 머금나")
    ax.plot([cx, cx], [26, 38], color=P["edge"], lw=2.2, zorder=3)
    d.text(cx + 1.2, 35.5, "값을 보내는 선", size=9.5, color=P["dim"], ha="left")
    rect(cx - 5.5, 22.5, 11, 4.2, "blue")
    for nx in (cx - 3.6, cx + 2.9):
        rect(nx, 10.5, 0.7, 12, "gray")
    for y in (20, 17, 14, 11.5):                                    # 바늘 사이와 둘레의 전기장
        t = np.linspace(0, np.pi, 40)
        ax.plot(cx - 2.9 * np.cos(t), y - 0.9 * np.sin(t), color=P["accent"], lw=1.6, zorder=3)
    for side in (-1, 1):
        for r in (3.0, 5.2):
            t = np.linspace(-1.15, 1.15, 40)
            ax.plot(cx + side * (3.4 + r * np.cos(t) - r * 0.42), 15.8 + r * 1.05 * np.sin(t), color=P["accent"], lw=1.4, zorder=3)
    d.text(cx - 10.6, 24.6, "센서", size=10, ha="center")
    d.text(cx + 10.8, 11, "전기장", size=10, ha="center")

    # TDR: 막대를 따라 전파가 다녀온다
    x0 = 35
    cx = x0 + WIDTH / 2
    panel(x0, "TDR", "전파가 얼마나 늦게 돌아오나")
    ax.plot([cx, cx], [27, 38], color=P["edge"], lw=2.2, zorder=3)
    rect(cx - 5.5, 24.3, 11, 4.2, "blue")
    for nx in (cx - 4.3, cx + 3.6):
        rect(nx, 8.3, 0.7, 16, "gray")
    d.arrow(cx - 1.6, 23.6, cx - 1.6, 8.6, lw=2.0)
    d.arrow(cx + 1.6, 8.6, cx + 1.6, 23.6, lw=2.0, ls="--")
    d.text(cx - 10, 16.5, "보낸\n전파", size=10)
    d.text(cx + 10, 16.5, "되돌아온\n전파", size=10)

    # 장력계: 물이 찬 관과 도자기 컵
    x0 = 68.5
    cx = x0 + WIDTH / 2
    panel(x0, "장력계", "물을 얼마나 세게 빼앗기나")
    rect(cx - 1.5, 14, 3, 26.5, "chip")
    rect(cx - 1.9, 40.3, 3.8, 1.6, "gray")
    ax.add_patch(Ellipse((cx, 11.6), 4.4, 7.6, facecolor=P["gray"], edgecolor=P["text"], lw=1.4, zorder=5))
    ax.plot([cx + 1.5, cx + 4.4], [36.5, 36.5], color=P["edge"], lw=2.2, zorder=3)
    ax.add_patch(Ellipse((cx + 6.7, 36.5), 4.6, 4.7, facecolor=P["blue"], edgecolor=P["edge"], lw=1.4, zorder=5))
    ax.plot([cx + 6.7, cx + 7.7], [36.5, 38.2], color=P["text"], lw=1.6, zorder=6)
    d.text(cx + 9.6, 36.5, "계기", size=10, color=P["dim"], ha="left")
    d.text(cx - 2.6, 36.5, "물을 채운 관", size=9.5, color=P["dim"], ha="right")
    for side in (-1, 1):
        d.arrow(cx + side * 2.6, 11.6, cx + side * 7.6, 11.6, lw=2.0)
    d.text(cx - 9.4, 16.6, "흙이 물을\n빨아낸다", size=10)
    d.text(cx + 8.6, 16.6, "도자기 컵", size=10)


diagram("05-three-sensors", draw, w=11.5, h=5.6, xmax=100, ymax=49)
