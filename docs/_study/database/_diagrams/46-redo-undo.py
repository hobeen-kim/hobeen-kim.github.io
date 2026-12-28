"""46장 3절: 전원이 나간 순간까지 커밋한 선물은 REDO, 커밋하지 못한 이름 고치기는 UNDO (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

CRASH = 72.0


def draw(d):
    P = d.P
    rows = [(16.2, "준호의 이름 고치기", 27, CRASH, False, "UNDO", "한 일을 되돌린다"),
            (8.0, "민지네 농장의 선물", 42, 60, True, "REDO", "로그대로 다시 한다")]
    for y, name, a, b, done, job, why in rows:
        d.text(23, y, name, size=10.5, ha="right")
        d.ax.add_patch(Rectangle((a, y - 1.7), b - a, 3.4, facecolor=P["blue"] if done else P["bg"],
                                 edgecolor=P["accent"] if done else P["orange"], lw=2.0, zorder=3))
        d.text((a + b) / 2, y, "커밋했다" if done else "커밋하지 않았다", size=9.5)
        d.text(75.5, y + 1.3, job, size=11.5, color=P["accent"] if done else P["orange"], ha="left")
        d.text(75.5, y - 1.5, why, size=9.5, color=P["dim"], ha="left")
    d.ax.plot([CRASH, CRASH], [3.4, 20.6], color=P["orange"], lw=2.4, zorder=4)
    d.text(CRASH, 22.2, "전원이 나갔다", size=10.5, color=P["orange"])
    d.arrow(25, 2.4, 71.5, 2.4, color=P["dim"], lw=1.3)
    d.text(23, 2.4, "시간", size=9.5, color=P["dim"], ha="right")


diagram("46-redo-undo", draw, w=10, h=2.4, xmax=100, ymax=24)
