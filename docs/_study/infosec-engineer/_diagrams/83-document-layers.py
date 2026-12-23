"""CH83 4절 정책, 표준, 기준선, 지침, 절차의 층 (light/dark PNG)."""
from matplotlib.patches import FancyBboxPatch

from _common import diagram

SIZE = 11
YMAX = 34
MID = [("표준", "무엇으로, 어떤 값으로", False), ("기준선", "적어도 어디까지", False), ("지침", "어떻게 하면 좋은가", True)]


def draw(d):
    P, ax = d.P, d.ax

    def node(x, y, w, h, color, name, ask, dashed=False):
        ax.add_patch(FancyBboxPatch(
            (x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.6", linewidth=1.8 if dashed else 1.4,
            edgecolor=P["orange"] if dashed else P["edge"], facecolor=P[color], linestyle="--" if dashed else "-"))
        d.text(x + w / 2, y + h * 0.66, name, size=SIZE + 1, weight="bold")
        d.text(x + w / 2, y + h * 0.29, ask, size=SIZE - 0.5)

    node(22, 24.6, 36, 8.0, "purple", "정책", "무엇을 왜 지키나")
    for i, (name, ask, dashed) in enumerate(MID):
        node(2 + i * 26, 13.0, 24, 8.0, "bg" if dashed else "blue", name, ask, dashed)
    node(2, 1.4, 76, 8.0, "gray", "절차", "어떤 순서로 하나")

    for x in (14, 40, 66):
        ax.plot([x, x], [21.3, 24.3 if x == 40 else 22.9], color=P["dim"], lw=1.4, zorder=1)
        ax.plot([x, x], [9.7, 12.7], color=P["dim"], lw=1.4, zorder=1)
    ax.plot([14, 66], [22.9, 22.9], color=P["dim"], lw=1.4, zorder=1)
    d.text(73.6, 22.6, "권고", size=SIZE - 0.5, color=P["orange"], weight="bold")

    d.arrow(83.5, 2.0, 83.5, 32.2, color=P["dim"], lw=1.6, style="<|-|>")
    d.text(85.6, 29.4, "넓고 짧다\n드물게 바뀐다", size=SIZE - 0.5, ha="left")
    d.text(85.6, 4.8, "자세하다\n자주 바뀐다", size=SIZE - 0.5, ha="left")


diagram("83-document-layers", draw, w=9.6, h=YMAX * 0.108, ymax=YMAX)
