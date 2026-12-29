"""20장 2절: maxSurge와 maxUnavailable에 따라 롤아웃 중의 파드 수가 움직이는 범위 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

# 설정 이름, 늘 받는 수, 모자라도 되는 수, 더 띄워도 되는 수
ROWS = [("maxSurge: 1\nmaxUnavailable: 0", 3, 0, 1, "3~4"),
        ("maxSurge: 1\nmaxUnavailable: 1", 2, 1, 1, "2~4"),
        ("maxSurge: 0\nmaxUnavailable: 1", 2, 1, 0, "2~3")]
X0, W, H, GAP = 27, 13.5, 7, 1.6


def slot(d, x, y, label, kind):
    P = d.P
    if kind == "keep":
        d.box(x, y, W, H, P["blue"])
    else:
        d.ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8,
                                      edgecolor=P["orange"] if kind == "miss" else P["accent"], facecolor=P["bg"],
                                      linestyle=(0, (4, 3))))
    d.text(x + W / 2, y + H / 2, label, size=9.5)


def draw(d):
    P = d.P
    for i, (name, keep, miss, extra, total) in enumerate(ROWS):
        y = 27 - i * 11.5
        d.text(13, y + H / 2, name, size=10)
        for n in range(keep + miss + extra):
            x = X0 + n * (W + GAP)
            if n < keep:
                slot(d, x, y, "늘 받는다", "keep")
            elif n < keep + miss:
                slot(d, x, y, "모자라도 된다", "miss")
            else:
                slot(d, x, y, "더 띄워도 된다", "extra")
        d.text(93.5, y + H / 2, total, size=12.5, color=P["accent"], weight="bold")
    line = X0 + 3 * (W + GAP) - GAP / 2
    d.ax.plot([line, line], [2, 36.3], color=P["dim"], lw=1.4, ls=":", zorder=1)
    d.text(line, 38.3, "적어 둔 수: 셋", size=10, color=P["dim"])
    d.text(93.5, 38.3, "파드 수", size=10, color=P["dim"])


diagram("20-surge-range", draw, w=10.5, h=4.3, ymax=41)
