"""22장 4절: 데몬셋의 롤아웃. 노드 하나의 옛 파드를 지우고 새 파드가 뜬 다음에 다음 노드로 간다 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

NODES = ["saessak-worker2", "saessak-control-plane", "saessak-worker"]
W, H, X0, STEP = 10.4, 6.4, 22, 11.2


def draw(d):
    P = d.P
    for r, name in enumerate(NODES):
        y = 21.5 - r * 9
        d.text(X0 - 2, y + H / 2, name, size=10, ha="right")
        for c in range(7):
            x = X0 + c * STEP
            if c == 2 * r + 1:
                d.ax.add_patch(FancyBboxPatch((x, y), W, H, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.6,
                                              edgecolor=P["orange"], facecolor=P["bg"], linestyle=(0, (4, 3))))
                d.text(x + W / 2, y + H / 2, "비어 있다", size=9.5, color=P["orange"])
            elif c <= 2 * r:
                d.box(x, y, W, H, P["gray"])
                d.text(x + W / 2, y + H / 2, "옛것", size=9.5)
            else:
                d.box(x, y, W, H, P["blue"], ec=P["accent"], lw=2)
                d.text(x + W / 2, y + H / 2, "새것", size=9.5)
    d.arrow(X0, 31, X0 + 7 * STEP - 1, 31, color=P["dim"], lw=1.4)
    d.text(X0 - 2, 31, "시간", size=10, color=P["dim"], ha="right")


diagram("22-rolling-order", draw, w=11, h=3.7, ymax=33.5)
