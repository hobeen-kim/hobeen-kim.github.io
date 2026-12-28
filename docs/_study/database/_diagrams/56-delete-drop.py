"""56장 1절: 9월 치를 행마다 지운 뒤와 파티션째 버린 뒤. 네모 하나가 행 여럿을 뜻한다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

MONTHS = ("9월", "10월", "11월", "12월")
SIZE, STEP = 1.9, 2.5


def rows(d, x, y, cols, lines, empty=False):
    """행을 뜻하는 네모를 cols x lines로 놓는다. empty면 지운 자리다."""
    P = d.P
    for r in range(lines):
        for c in range(cols):
            d.ax.add_patch(Rectangle(
                (x + c * STEP, y - r * STEP), SIZE, SIZE, facecolor=P["bg"] if empty else P["blue"],
                edgecolor=P["edge"], lw=0.9, ls=(0, (2, 2)) if empty else "-", zorder=3))


def draw(d):
    P = d.P
    d.text(23.5, 33.6, "행마다 지우기 (DELETE)", size=11.5)
    d.text(75, 33.6, "파티션째 버리기 (DROP PARTITION)", size=11.5)

    # 왼쪽: 파일 하나. 9월이 있던 자리는 비지만 파일은 그대로다
    d.box(1, 8.6, 45, 21.2, P["chip"], ec=P["edge"], lw=1.2)
    d.ax.patches[-1].set_zorder(0.5)
    for i, m in enumerate(MONTHS):
        x = 3 + i * 10.8
        d.text(x + 4.6, 27.4, m, size=10, color=P["dim"] if i == 0 else None)
        rows(d, x, 22.8, 4, 6, empty=i == 0)
    d.text(23.5, 5.2, "파일 하나, 크기는 그대로", size=10.5, color=P["dim"])

    # 오른쪽: 파티션마다 파일 하나. 9월의 파일만 없어진다
    for i, m in enumerate(MONTHS):
        x = 51.6 + i * 12
        gone = i == 0
        d.ax.add_patch(Rectangle((x, 8.6), 11, 21.2, facecolor="none" if gone else P["chip"],
                                 edgecolor=P["edge"], lw=1.2, ls=(0, (4, 3)) if gone else "-", zorder=1))
        d.text(x + 5.5, 27.4, m, size=10, color=P["dim"] if gone else None)
        if gone:
            d.text(x + 5.5, 17.2, "파일이\n없다", size=10, color=P["dim"])
        else:
            rows(d, x + 0.8, 22.8, 4, 6)
    d.text(75, 5.2, "파티션마다 파일 하나, 9월 것만 사라진다", size=10.5, color=P["dim"])

    d.ax.plot([48.8, 48.8], [3.4, 35], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)


diagram("56-delete-drop", draw, w=10, h=3.6, xmax=100, ymax=36)
