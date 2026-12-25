"""27장 4절: 먼지와 지는 해를 앞에 둔 카메라, 라이다, 레이더가 저마다 보는 것."""
import numpy as np
from matplotlib.patches import Circle, Ellipse

from _common import diagram, plt

WIDTH, GROUND = 31, 9.5
EYE = (7.4, 19.5)                                  # 감지기의 자리(칸의 왼쪽 끝에서)
MAN = 26.2                                          # 사람이 선 자리


def draw(d):
    P, ax = d.P, d.ax
    rng = np.random.default_rng(27)

    def scene(x0, title, line):
        d.text(x0 + WIDTH / 2, 41.6, title, size=13.5, weight="bold")
        d.text(x0 + WIDTH / 2, 4.2, line, size=11.5)
        ax.plot([x0, x0 + WIDTH], [GROUND, GROUND], color=P["edge"], lw=1.6, zorder=2)
        # 기계의 앞머리와 감지기
        ax.add_patch(plt.Rectangle((x0 + 0.4, GROUND + 3.4), 6.6, 6.2, facecolor=P["brown"], edgecolor=P["edge"], lw=1.3, zorder=4))
        ax.add_patch(Ellipse((x0 + 3.4, GROUND + 3.1), 5.6, 6.2, facecolor=P["gray"], edgecolor=P["edge"], lw=1.4, zorder=5))
        ax.add_patch(plt.Rectangle((x0 + EYE[0] - 1.6, EYE[1] - 1.1), 1.8, 2.2, facecolor=P["blue"], edgecolor=P["edge"], lw=1.3, zorder=6))
        # 먼지구름
        n = 150
        r, t = np.sqrt(rng.random(n)), rng.random(n) * 2 * np.pi
        ax.add_patch(Ellipse((x0 + 16.2, 19.0), 7.4, 17.5, facecolor=P["chip"], edgecolor="none", zorder=1))
        ax.scatter(x0 + 16.2 + 3.7 * r * np.cos(t), 19.0 + 8.7 * r * np.sin(t), s=5, color=P["dim"], alpha=0.65, lw=0, zorder=2)
        # 사람
        x = x0 + MAN
        ax.add_patch(Ellipse((x, 22.6), 2.1, 2.5, facecolor=P["gray"], edgecolor=P["text"], lw=1.5, zorder=5))
        ax.plot([x, x], [21.3, 15.3], color=P["text"], lw=2.2, zorder=5)
        ax.plot([x - 1.7, x, x + 1.7], [18.0, 20.3, 18.0], color=P["text"], lw=2.0, zorder=5)
        ax.plot([x - 1.4, x, x + 1.4], [GROUND + 0.2, 15.3, GROUND + 0.2], color=P["text"], lw=2.0, zorder=5)

    # 카메라: 지는 해를 마주 본다
    x0 = 1.0
    scene(x0, "카메라", "무엇인지 알지만 빛에 약하다")
    ax.add_patch(Circle((x0 + 28.0, 32.2), 2.2, facecolor=P["orange"], edgecolor="none", zorder=3))
    for k in (0.0, 0.5, 1.0):
        d.arrow(x0 + 25.8, 31.8 - 2.2 * k, x0 + EYE[0] + 0.8, EYE[1] + 2.6 - 2.4 * k, color=P["orange"], lw=1.7)
    d.text(x0 + 21.4, 35.6, "낮게 깔린 해", size=10, color=P["dim"])
    d.text(x0 + 10.6, 30.6, "눈부심", size=11, color=P["orange"], weight="bold")

    # 라이다: 먼지의 앞면에서 되돌아온다
    x0 = 34.5
    scene(x0, "라이다", "모양이 또렷하지만 먼지에 막힌다")
    for y in np.linspace(12.6, 26.0, 7):
        edge = x0 + 16.2 - 3.7 * np.sqrt(max(1 - ((y - 19.0) / 8.75) ** 2, 0))
        ax.plot([x0 + EYE[0] + 0.3, edge], [EYE[1], y], color=P["accent"], lw=1.3, zorder=3)
        ax.add_patch(Ellipse((edge, y), 1.05, 1.15, facecolor=P["accent"], edgecolor="none", zorder=6))
    d.text(x0 + 12.4, 31.0, "여기에 벽이 있다", size=11, color=P["accent"], weight="bold")

    # 레이더: 먼지를 지나 사람에게 닿지만 흐릿하다
    x0 = 68.0
    scene(x0, "레이더", "먼지를 지나지만 흐릿하다")
    for r in np.arange(3.2, 16.9, 2.7):
        t = np.linspace(-0.36, 0.36, 40)
        ax.plot(x0 + EYE[0] + r * np.cos(t), EYE[1] - 1.4 + r * 1.05 * np.sin(t), color=P["accent"], lw=1.6, zorder=3)
    ax.add_patch(Ellipse((x0 + MAN, 17.4), 8.4, 17.0, facecolor="none", edgecolor=P["accent"], lw=2.0, ls=(0, (4, 3)), zorder=6))
    d.text(x0 + 20.8, 31.0, "저기에 무언가 있다", size=11, color=P["accent"], weight="bold")


diagram("27-three-eyes", draw, w=11.5, h=5.0, xmax=100, ymax=45)
