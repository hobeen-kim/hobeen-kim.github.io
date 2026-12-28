"""57장 1절: 9월 파티션을 버리면 레플리카도 따라 버리고, 월요일에 뜬 백업에는 남는다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

MONTHS = ("9월", "10월", "11월", "12월", "1월")
W, H = 5.6, 4.4


def store(d, x, y, fill, gone=False):
    """달마다 한 칸. gone이면 9월이 없다."""
    P = d.P
    for i, m in enumerate(MONTHS):
        lost = gone and i == 0
        d.ax.add_patch(Rectangle((x + i * W, y), W, H, facecolor=P["bg"] if lost else P[fill],
                                 edgecolor=P["orange"] if lost else P["edge"], lw=1.6 if lost else 1.1,
                                 ls=(0, (3, 3)) if lost else "-", zorder=4 if lost else 3))
        d.text(x + (i + 0.5) * W, y + H / 2 - 0.1, "없다" if lost else m, size=9.5, color=P["orange"] if lost else None)


def draw(d):
    P = d.P
    left, right = 15, 66
    d.text(left + 2.5 * W, 27.3, "월요일", size=11)
    d.text(right + 2.5 * W, 27.3, "화요일부터", size=11)
    d.ax.plot([52.5, 52.5], [1.5, 24.6], color=P["orange"], lw=1.8, ls=(0, (4, 3)), zorder=2)
    d.text(52.5, 26.0, "9월을 버린다", size=10, color=P["orange"])
    for y, name, fill, gone in ((19.4, "프라이머리", "purple", True), (11.4, "레플리카", "purple", True), (3.4, "백업", "green", False)):
        d.text(13, y + H / 2, name, size=10.5, ha="right")
        store(d, left, y, fill)
        d.arrow(left + 5 * W + 1.2, y + H / 2, right - 1.2, y + H / 2, color=P["edge"], lw=1.4)
        store(d, right, y, fill, gone=gone)


diagram("57-follow-or-stay", draw, w=10, h=2.9, xmax=100, ymax=29)
