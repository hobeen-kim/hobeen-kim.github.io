"""21장 4절: 논에 묻은 구멍 뚫린 관. 물을 댄 날과 말라 가는 날. 세로 한 칸이 1 cm다(땅 위 10 cm부터 땅 밑 20 cm까지)."""
from matplotlib.patches import Ellipse

from _common import diagram, plt

ZERO, W, TW = 24, 36, 6              # 논바닥(0 cm)의 높이, 한 칸의 폭, 관의 폭


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z, ec=None, lw=1.2):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], edgecolor=P[ec] if ec else "none", lw=lw, zorder=z))

    def panel(x0, title, level):
        rect(x0, 1, W, ZERO - 1, "green", 1)
        if level > 0:
            rect(x0, ZERO, W, level, "chip", 1)
            ax.plot([x0, x0 + W], [ZERO + level] * 2, color=P["accent"], lw=2.4, zorder=2)
        ax.plot([x0, x0 + W], [ZERO, ZERO], color=P["edge"], lw=1.8, zorder=2)
        for x in (x0 + 5, x0 + 13, x0 + W - 5):                  # 벼
            for dx, h in ((-1.7, 10.5), (-0.6, 13), (0.6, 13.6), (1.6, 11)):
                ax.plot([x, x + dx * 0.45, x + dx], [ZERO, ZERO + h * 0.6, ZERO + h], color=P["accent"], lw=1.6, zorder=3)
        t = x0 + 19.5                                              # 관과 그 속의 물, 옆구리의 구멍
        rect(t, ZERO - 20, TW, 31.5, "gray", 4, ec="edge", lw=1.6)
        rect(t + 0.25, ZERO - 19.8, TW - 0.5, 19.8 + level, "chip", 5)
        ax.plot([t + 0.25, t + TW - 0.25], [ZERO + level] * 2, color=P["accent"], lw=2.4, zorder=6)
        for y in range(3, 20, 3):
            for x in (t, t + TW):
                ax.add_patch(Ellipse((x, ZERO - y), 0.85, 0.95, facecolor=P["bg"], edgecolor=P["edge"], lw=1.1, zorder=7))
        rect(t + TW / 2 - 0.3, ZERO - 19, 0.6, 35.5, "blue", 8, ec="edge", lw=1.0)
        d.box(t - 0.8, ZERO + 16.2, TW + 1.6, 4.0, P["blue"])
        d.text(x0 + W / 2, 47.4, title, size=12.5, weight="bold")
        return t

    left = panel(2, "물을 댄 날", 5)
    right = panel(42, "말라 가는 날", -15)
    d.text(left - 1.8, ZERO + 18.3, "계측기", size=10.5, ha="right")
    d.arrow(left - 4.2, ZERO - 10.5, left - 0.7, ZERO - 10.5, color=P["dim"], lw=1.4)
    d.text(left - 4.7, ZERO - 10.5, "구멍 뚫린 관", size=10.5, ha="right")

    edge = 42 + W
    for y, name, note in ((10, "+10 cm", "재는 범위의 위"), (5, "+5 cm", "물을 댄 높이"), (0, "0 cm", "논바닥"), (-15, "-15 cm", "여기서 다시 댄다"),
                          (-20, "-20 cm", "재는 범위의 아래")):
        strong = y in (5, -15)
        x1 = right + TW + 0.6 if y == -15 else edge + 0.3
        ax.plot([x1, edge + 2.2], [ZERO + y] * 2, color=P["accent" if strong else "edge"], lw=1.8 if strong else 1.2, ls=(0, (4, 3)), zorder=3)
        d.text(edge + 3, ZERO + y, name, size=10.5, ha="left", weight="bold" if strong else "normal")
        d.text(edge + 9.6, ZERO + y, note, size=10, ha="left", color=P["text"] if strong else P["dim"])


diagram("21-paddy-tube", draw, w=12, h=5.6, xmax=102, ymax=50)
