"""20장 3절: 콩 뿌리가 닿는 흙을 물통으로 본 그림. 세로 한 칸이 2 mm다."""
from _common import diagram, plt

X, W, Y0 = 36, 28, 9                 # 물통의 왼쪽, 폭, 바닥(콩이 쓸 물이 0인 곳)
FULL, HALF = Y0 + 24, Y0 + 12        # 48 mm와 24 mm


def leaf(d, x, y, s):
    """콩 한 포기."""
    P, ax = d.P, d.ax
    ax.plot([x, x], [y, y + 6 * s], color=P["accent"], lw=2.2, zorder=4)
    for dx, dy in ((-2.2, 3.4), (2.2, 4.4), (0, 6.8)):
        ax.plot([x, x + dx * s], [y + (dy - 1.4) * s, y + dy * s], color=P["accent"], lw=1.6, zorder=4)
        ax.add_patch(plt.matplotlib.patches.Ellipse((x + dx * s, y + dy * s), 3.0 * s, 2.4 * s, facecolor=P["green"], edgecolor=P["accent"], lw=1.4, zorder=5))


def draw(d):
    P, ax = d.P, d.ax
    ax.add_patch(plt.Rectangle((14, 3), 72, FULL - 3, facecolor=P["green"], edgecolor="none", zorder=1))
    ax.plot([14, 86], [FULL, FULL], color=P["edge"], lw=1.6, zorder=2)
    ax.add_patch(plt.Rectangle((X, Y0), W, FULL - Y0, facecolor=P["chip"], edgecolor="none", zorder=2))
    ax.plot([X, X, X + W, X + W], [FULL, Y0, Y0, FULL], color=P["accent"], lw=2.6, zorder=4, solid_joinstyle="miter")
    ax.plot([X, X + W], [HALF, HALF], color=P["accent"], lw=1.8, ls=(0, (5, 3)), zorder=4)
    for x in (42, 50, 58):
        leaf(d, x, FULL, 0.78)

    for y, mm, name in ((FULL, "48 mm", "가득"), (HALF, "24 mm", "물 줄 때"), (Y0, "0 mm", "바닥")):
        lift = 1.9 if y == FULL else 0                          # 땅의 선 위로 올려 겹치지 않게 한다
        d.text(X - 1.6, y + lift, mm, size=11.5, weight="bold", ha="right")
        d.text(X - 10.2, y + lift, name, size=10.5, ha="right")
    d.text(X + W / 2, (FULL + HALF) / 2, "목마르지 않고\n쓰는 물", size=10.5)
    d.text(X + W / 2, (HALF + Y0) / 2, "힘겹게\n빨아내는 물", size=10.5)

    d.arrow(24, 46.6, 36.5, 40.4, lw=2.4)
    d.text(22.6, 47.4, "비", size=12, ha="right")
    d.arrow(36, 48.4, 44.5, 42.8, lw=2.4)
    d.text(37.6, 48.9, "대는 물", size=12, ha="left")
    d.arrow(63, 41.5, 76, 47.2, lw=2.4)
    d.text(77.5, 47.4, "콩이 쓰는 물", size=12, ha="left")
    d.path([(X + W + 0.6, FULL - 2.2), (72, FULL - 2.2), (72, 5.2)], color=P["orange"], lw=2.4)
    d.text(74, 19.5, "48 mm를\n넘친 물은\n뿌리 아래로", size=10.5, ha="left")


diagram("20-bucket", draw, w=10, h=5.2, xmax=100, ymax=51)
