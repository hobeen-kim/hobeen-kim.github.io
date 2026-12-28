"""63장 5절: 민지가 배송지를 고친 뒤 민지와 배송 담당이 읽는 주소. 약속 셋을 견준다 (light/dark PNG)."""
from matplotlib.patches import Ellipse

from _common import diagram

TIMES = (39, 54, 86)                    # 읽는 때
WRITE, ARRIVE = 30, 70                  # 고친 때, 다른 서버에도 닿은 때
ROWS = [
    ("강한 일관성", ("새", "새", "새"), ("새", "새", "새")),
    ("내가 쓴 것 읽기", ("새", "새", "새"), ("옛", "옛", "새")),
    ("최종 일관성", ("옛", "옛", "새"), ("옛", "옛", "새")),
]


def draw(d):
    P, ax = d.P, d.ax
    for x, label in ((WRITE, "민지가 배송지를 고쳤다"), (ARRIVE, "다른 서버에도 닿았다")):
        ax.plot([x, x], [2, 45.6], color=P["accent"], lw=1.4, ls=(0, (4, 3)), zorder=2)
        d.text(x, 47.4, label, size=10)
    y = 40.4
    for name, *seen in ROWS:
        d.box(1, y - 9.8, 98, 13.0, P["chip"], lw=1.0)
        d.text(3, y - 3.3, name, size=10.5, ha="left")
        for who, values in zip(("민지", "배송 담당"), seen):
            d.text(27.5, y, who, size=9.5, ha="right", color=P["dim"])
            ax.plot([WRITE + 0.8, 97], [y, y], color=P["edge"], lw=1.0, zorder=2)
            for x, v in zip(TIMES, values):
                old = v == "옛"
                ax.add_patch(Ellipse((x, y), 5.6, 4.8, facecolor=P["bg"] if old else P["blue"],
                                     edgecolor=P["orange"] if old else P["accent"], lw=1.8, zorder=3))
                d.text(x, y - 0.1, v, size=10, color=P["orange"] if old else None)
            y -= 6.6
        y -= 1.6


diagram("63-who-reads", draw, w=9.4, h=4.6, xmax=100, ymax=49.5)
