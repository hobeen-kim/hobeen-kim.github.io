"""16장 5절: 주인을 지우는 세 방식. 번호는 사라지는 순서다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

ROWS = [("디플로이먼트", 27.5, "purple"), ("레플리카셋", 17, "purple"), ("파드 셋", 6.5, "blue")]
W, H = 19, 6.5
# 옵션, 왼쪽 x, 위에서부터 사라지는 순서(없으면 남는다), 명령이 끝나는 때
MODES = [
    ("background (기본)", 1.5, [1, 2, 3], "1 다음에 명령이 끝난다"),
    ("foreground", 35, [3, 2, 1], "3 다음에 명령이 끝난다"),
    ("orphan", 68.5, [1, None, None], "딸린 것은 남는다"),
]


def draw(d):
    P = d.P
    for title, x, order, end in MODES:
        d.box(x, 1.5, 30, 40.5, P["chip"])
        d.text(x + 15, 39.3, title, size=11.5)
        d.text(x + 15, 36.2, end, size=9.5, color=P["dim"])
        for (name, y, color), no in zip(ROWS, order):
            bx = x + 8.5
            if no is None:
                d.box(bx, y, W, H, P[color])
                d.text(bx + W / 2, y + H / 2, name, size=10)
                continue
            d.ax.add_patch(FancyBboxPatch((bx, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.6",
                                          linewidth=1.4, edgecolor=P["dim"], facecolor=P["bg"], linestyle=(0, (4, 3))))
            d.text(bx + W / 2, y + H / 2, name, size=10, color=P["dim"])
            d.ax.text(x + 4.2, y + H / 2, str(no), fontsize=10, color=P["bg"], ha="center", va="center",
                      fontweight="bold", zorder=8, bbox=dict(boxstyle="circle,pad=0.3", fc=P["accent"], ec="none"))
        if None not in order:
            down = order[0] == 1
            for top in (27.5, 17):
                y1, y2 = (top - 0.4, top - 3.6) if down else (top - 3.6, top - 0.4)
                d.arrow(x + 18, y1, x + 18, y2)


diagram("16-delete-order", draw, w=11, h=4.8, ymax=43.6)
