"""22장 1절: 우드의 1909년 실험. 유리와 암염으로 덮은 두 상자에 같은 볕을 쬔다."""
import numpy as np

from _common import diagram, plt

W, BASE, TOP = 27, 6, 25                      # 상자의 폭, 밑면, 덮개의 높이


def draw(d):
    P, ax = d.P, d.ax

    def wave(x, y0, y1, color):               # 긴 적외선을 물결선으로 그린다
        y = np.linspace(y0, y1, 120)
        ax.plot(x + 0.55 * np.sin((y - y0) * 2.6), y, color=color, lw=1.8, zorder=5)

    d.text(50, 46.6, "햇빛", size=12, weight="bold")
    ax.add_patch(plt.Rectangle((12, 37.4), 76, 1.7, facecolor=P["blue"], edgecolor=P["edge"], lw=1.2, zorder=3))
    d.text(89.2, 38.2, "먼저 거르는\n유리", size=10, color=P["dim"], ha="left")

    for x0, cover, name in ((13, "blue", "유리로 덮은 상자"), (60, "chip", "암염으로 덮은 상자")):
        cx = x0 + W / 2
        for dx in (-8, 0, 8):
            d.arrow(cx + dx, 45.0, cx + dx, TOP + 2.4, color=P["orange"], lw=1.7)
        ax.add_patch(plt.Rectangle((x0, BASE), W, TOP - BASE, facecolor=P["gray"], edgecolor=P["text"], lw=2.6, zorder=2))
        ax.add_patch(plt.Rectangle((x0 - 1, TOP), W + 2, 1.7, facecolor=P[cover], edgecolor=P["edge"], lw=1.4, zorder=4))
        d.text(cx, BASE + 5.0, "55 °C쯤", size=16, weight="bold")
        d.text(cx, 2.6, name, size=12)

    for x in (17, 36):                        # 유리는 막고, 암염은 통과시킨다
        wave(x, 17.5, TOP - 0.3, P["accent"])
    for x in (64, 83):
        wave(x, 17.5, 33.6, P["accent"])
        d.arrow(x, 32.9, x, 35.8, lw=1.8)
    d.text(26.5, 19.8, "긴 적외선이 막힌다", size=10.5)
    d.text(73.5, 19.8, "긴 적외선이 나간다", size=10.5)
    d.arrow(43.2, BASE + 5.0, 56.8, BASE + 5.0, color=P["dim"], lw=1.4, style="<|-|>")
    d.text(50, BASE + 8.0, "차이 1 °C 미만", size=11)


diagram("22-two-boxes", draw, w=10.6, h=5.2, ymax=48.5)
