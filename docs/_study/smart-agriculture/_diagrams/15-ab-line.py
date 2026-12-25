"""15장 2절: 기준선(AB선)과 나란한 선, 작업 폭과 겹침. 세로는 실제 비율이고 가로 100 m는 줄여 그렸다."""
from matplotlib.patches import Polygon

from _common import diagram, plt

M = 4.35                             # 세로 1 m가 차지하는 칸
WIDTH, STEP = 2.4 * M, 2.16 * M      # 작업 폭과 줄 사이(겹침 10퍼센트)
LEFT, RIGHT, TOP = 13, 91, 41        # 논의 왼쪽과 오른쪽 끝, 논둑
ROWS = 4


def draw(d):
    P, ax = d.P, d.ax

    def rect(x, y, w, h, color, z, **kw):
        ax.add_patch(plt.Rectangle((x, y), w, h, facecolor=P[color], zorder=z, **kw))

    bottom = TOP - WIDTH - (ROWS - 1) * STEP - 0.6
    rect(LEFT, bottom, RIGHT - LEFT, TOP - bottom, "green", 1, edgecolor=P["edge"], lw=1.4)
    center = [TOP - WIDTH / 2 - i * STEP for i in range(ROWS)]
    done = [(LEFT, RIGHT), (LEFT, RIGHT), (LEFT, 56)]                 # 셋째 줄은 가는 중이다
    for (a, b), y in zip(done, center):
        rect(a, y - WIDTH / 2, b - a, WIDTH, "brown", 2)
    for i, (a, b) in enumerate(done[1:], 1):                          # 앞줄과 겹친 띠
        rect(a, center[i] + WIDTH / 2 - (WIDTH - STEP), b - a, WIDTH - STEP, "orange", 3, alpha=0.75)
    for i, y in enumerate(center):
        ax.plot([LEFT, RIGHT], [y, y], color=P["accent"], lw=2.6 if i == 0 else 1.6,
                ls="-" if i == 0 else (0, (6, 4)), zorder=4)

    for x, name in ((LEFT, "A"), (RIGHT, "B")):
        ax.plot([x], [center[0]], "o", ms=17, color=P["accent"], zorder=6)
        ax.text(x, center[0], name, color=P["bg"], fontsize=12, fontweight="bold", ha="center", va="center", zorder=7)
    d.text(52, center[0] + 2.0, "기준선", size=12)
    d.text(27, center[3] + 2.0, "화면이 나란히 그어 준 선", size=11)

    y = center[2]                                                     # 트랙터와 로터리
    rect(53.4, y - WIDTH / 2, 2.6, WIDTH, "gray", 5, edgecolor=P["text"], lw=1.3)
    rect(57, y - 2.6, 9, 5.2, "blue", 5, edgecolor=P["text"], lw=1.3)
    for wx, wh in ((57.2, 1.7), (63.0, 1.2)):
        for side in (-1, 1):
            rect(wx, y + side * 3.3 - wh / 2, 3.2, wh, "text", 5)
    ax.add_patch(Polygon([(67.2, y - 1.3), (67.2, y + 1.3), (69.6, y)], facecolor=P["accent"], zorder=6))

    def span(x, y0, y1, label, ha):
        ax.annotate("", (x, y0), (x, y1), arrowprops=dict(arrowstyle="<|-|>", color=P["text"], lw=1.4, shrinkA=0, shrinkB=0), zorder=6)
        d.text(x + (1.3 if ha == "left" else -1.3), (y0 + y1) / 2, label, size=11, ha=ha)

    span(94.0, center[0], center[1], "줄 사이\n2.16 m", "left")
    span(10.2, center[1] - WIDTH / 2, center[1] + WIDTH / 2, "작업 폭\n2.4 m", "right")
    ax.annotate("겹친 자리 24 cm", (79, center[1] + WIDTH / 2 - (WIDTH - STEP) / 2), (79, center[1] - 1.4), color=P["text"], fontsize=11,
                ha="center", va="center", arrowprops=dict(arrowstyle="-|>", color=P["orange"], lw=1.6), zorder=7)


diagram("15-ab-line", draw, w=11, h=4.4, xmax=104, ymax=43)
