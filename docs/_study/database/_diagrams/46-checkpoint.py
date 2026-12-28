"""46장 5절: 체크포인트와 전원이 나간 때를 놓고 가린 다섯 트랜잭션의 회복 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

CK, CRASH = 37.0, 76.0
TXS = [  # 이름, 시작, 끝, 커밋했나, 할 일
    ("T1", 11, 29, True, "할 일 없음"),
    ("T2", 19, 53, True, "REDO"),
    ("T3", 46, 67, True, "REDO"),
    ("T4", 25, CRASH, False, "UNDO"),
    ("T5", 58, CRASH, False, "UNDO"),
]


def draw(d):
    P = d.P
    for i, (name, a, b, done, job) in enumerate(TXS):
        y = 25.6 - 5.0 * i
        d.text(6, y, name, size=11)
        d.ax.add_patch(Rectangle((a, y - 1.5), b - a, 3.0, facecolor=P["blue"] if done else P["bg"],
                                 edgecolor=P["accent"] if done else P["orange"], lw=1.8, zorder=3))
        if done:
            d.text(b + 1.0, y, "커밋", size=9, color=P["dim"], ha="left")
        d.text(80, y, job, size=11, color={"REDO": P["accent"], "UNDO": P["orange"]}.get(job, P["dim"]), ha="left")
    d.ax.plot([CK, CK], [3.2, 29.2], color=P["accent"], lw=2.0, ls=(0, (4, 3)), zorder=5)
    d.text(CK, 31.0, "체크포인트", size=10.5, color=P["accent"])
    d.ax.plot([CRASH, CRASH], [3.2, 29.2], color=P["orange"], lw=2.4, zorder=5)
    d.text(CRASH, 31.0, "전원이 나갔다", size=10.5, color=P["orange"])
    d.arrow(9, 1.8, 75.5, 1.8, color=P["dim"], lw=1.3)
    d.text(6, 1.8, "시간", size=9.5, color=P["dim"])


diagram("46-checkpoint", draw, w=10, h=3.3, xmax=100, ymax=33)
