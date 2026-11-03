"""20장 그림: 공유 락(S 락)과 배타 락(X 락)이 서로를 막는 모습."""
from matplotlib.lines import Line2D

from _common import diagram


def panel(d, x0, title, row_fc, lock_label, items):
    P = d.P
    d.text(x0 + 24, 45.5, title, size=12.5, weight="bold")
    # 잠기는 행
    d.box(x0 + 31, 15, 16, 14, row_fc, lw=1.8)
    d.text(x0 + 39, 24.6, "행 id = 7", size=12, weight="bold")
    d.text(x0 + 39, 19.4, lock_label, size=10.5, color=P["dim"])
    ys = [36, 22, 8]
    for (name, label, ok), y in zip(items, ys):
        d.box(x0 + 1.5, y - 3.5, 12, 7, P["blue"])
        d.text(x0 + 7.5, y, name, size=12, weight="bold")
        color = P["accent"] if ok else P["orange"]
        d.arrow(x0 + 13.8, y, x0 + 30.6, 22, color=color, ls="-" if ok else "--")
        ty = y + 2.6 if y >= 22 else y - 2.6
        d.text(x0 + 14.8, ty, label, size=10.5, color=color, ha="left")


def draw(d):
    P = d.P
    panel(d, 0, "(가) S 락이 걸려 있을 때", P["green"], "S 락: T1, T2", [
        ("T1", "S 락 획득", True),
        ("T2", "S 락 획득", True),
        ("T3", "X 락 요청: 대기", False),
    ])
    panel(d, 52, "(나) X 락이 걸려 있을 때", P["brown"], "X 락: T1", [
        ("T1", "X 락 획득", True),
        ("T2", "S 락 요청: 대기", False),
        ("T3", "X 락 요청: 대기", False),
    ])
    d.ax.plot([50, 50], [3, 47], color=P["edge"], lw=0.8, ls=":")
    d.legend([
        Line2D([0], [0], color=P["accent"], lw=2, label="락을 얻음"),
        Line2D([0], [0], color=P["orange"], lw=2, ls="--", label="락이 풀리기를 기다림"),
    ], loc="lower right", anchor=(0.995, 0.0), fontsize=9.5)


diagram("20-lock-compat", draw, w=12, h=5.2, xmax=100, ymax=49)
