"""18장: 체크포인트와 장애 시점으로 본 트랜잭션별 회복 작업 (REDO / UNDO / 할 일 없음)."""
from matplotlib.lines import Line2D

from _common import diagram

CK, CRASH = 38.0, 78.0
TXS = [  # (이름, 시작, 끝, 커밋했나, 회복 작업)
    ("T1", 12.0, 30.0, True, "할 일 없음"),
    ("T2", 20.0, 55.0, True, "REDO"),
    ("T3", 45.0, 70.0, True, "REDO"),
    ("T4", 26.0, CRASH, False, "UNDO"),
    ("T5", 60.0, CRASH, False, "UNDO"),
]


def draw(d):
    P = d.P
    top, step = 40.0, 7.0
    # 체크포인트와 장애 세로선
    d.ax.plot([CK, CK], [5.5, 46.0], color=P["accent"], lw=1.8, ls=(0, (4, 3)), zorder=2)
    d.text(CK, 48.0, "체크포인트", size=11, color=P["accent"], weight="bold")
    d.ax.plot([CRASH, CRASH], [5.5, 46.0], color=P["orange"], lw=2.2, zorder=2)
    d.text(CRASH, 48.0, "장애", size=11, color=P["orange"], weight="bold")
    # 시간 축
    d.arrow(10.0, 3.0, 84.0, 3.0, color=P["dim"], lw=1.5)
    d.text(86.0, 3.0, "시간", size=10, color=P["dim"], ha="left")
    for i, (name, s, e, committed, job) in enumerate(TXS):
        y = top - i * step
        d.text(6.0, y, name, size=11, weight="bold")
        d.ax.plot([s, e], [y, y], color=P["orange"] if not committed else P["text"],
                  lw=6.0, solid_capstyle="butt", zorder=3, alpha=0.6 if not committed else 0.8)
        if committed:
            d.ax.plot([e], [y], marker="o", markersize=11, color=P["accent"], zorder=4)
        color = {"REDO": P["accent"], "UNDO": P["orange"]}.get(job, P["dim"])
        d.text(83.0, y, job, size=11, color=color, weight="bold", ha="left")
    d.legend([
        Line2D([], [], marker="o", color=P["accent"], ls="", markersize=9, label="커밋한 시점"),
        Line2D([], [], color=P["orange"], lw=6, alpha=0.6, label="장애 때까지 커밋 못 함"),
    ], loc="upper left", anchor=(0.0, 1.0), fontsize=9.5)


diagram("18-recovery-timeline", draw, w=12, h=5.0, xmax=100, ymax=51)
