"""40장 5절: 번호의 차례로 읽다가 스무 건에서 멈추려 할 때, 옵티마이저의 셈과 실제로 읽은 자리 (light/dark PNG).

위의 세로줄은 고르게 흩어졌다고 본 모습(예시 자리), 아래는 결제된 주문이 실제로 있는 995,001번부터의 자리다.
543행은 보이도록 넓혀 그렸다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

X0, W, H = 2, 96, 5.2


def lane(d, y, title, read, ticks, note, note_x, ha):
    P = d.P
    d.text(X0, y + H + 2.3, title, size=11, ha="left")
    d.ax.add_patch(Rectangle((X0, y), W, H, facecolor=P["blue"], edgecolor="none", zorder=2))
    d.ax.add_patch(Rectangle((X0, y), read, H, facecolor=P["accent"], alpha=0.45, edgecolor="none", zorder=3))
    for t in ticks:
        d.ax.plot([X0 + t] * 2, [y + 0.9, y + H - 0.9], color=P["orange"], lw=2.0, zorder=5, solid_capstyle="butt")
    d.ax.add_patch(Rectangle((X0, y), W, H, facecolor="none", edgecolor=P["edge"], lw=1.1, zorder=4))
    d.text(note_x, y - 2.0, note, size=10.5, ha=ha)


def draw(d):
    P = d.P
    lane(d, 21.5, "옵티마이저의 셈: 고르게 흩어져 있다", 1.1, [0.6 + 3.31 * i for i in range(29)],
         "543행을 읽으면 스무 건이 찬다", X0, "left")
    lane(d, 5.0, "실제: 결제된 주문은 맨 끝에 몰려 있다", W * 0.996064, [W * (0.9953 + 0.0009 * i) for i in range(5)],
         "996,064행을 읽고 나서 찼다", X0 + W, "right")
    d.text(X0, 3.0, "1번 주문", size=9.5, color=P["dim"], ha="left")


diagram("40-limit-trap", draw, w=9.4, h=3.0, xmax=100, ymax=32)
