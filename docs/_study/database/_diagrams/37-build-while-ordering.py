"""37장 5절: 0.01초마다 주문을 하나씩 넣으면서 100만 행에 인덱스를 만들 때, 주문이 들어간 때와 멈춘 때 (light/dark PNG).

시각은 두 DBMS에서 직접 잰 값이다. 0초가 인덱스를 만들기 시작한 때다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

X0, SX = 27.0, 11.4             # -1초의 x, 1초의 폭
START, END = -1.0, 5.2
LANES = [                       # 이름, 인덱스를 만든 시간, 주문이 멈춘 구간
    ("MySQL", 1.50, None),
    ("PostgreSQL", 1.62, (0.0, 1.63)),
    ("PostgreSQL\nCONCURRENTLY", 1.07, None),
    ("MySQL, 트랜잭션이\n열려 있을 때", 4.98, (0.01, 3.00)),
]


def x(sec):
    return X0 + (sec - START) * SX


def draw(d):
    P, ax = d.P, d.ax
    top = 37.0
    ax.plot([x(0), x(0)], [3.4, top + 1.0], color=P["edge"], lw=1.0, ls=(0, (4, 4)), zorder=1)
    for s in range(-1, 6):
        d.text(x(s), 1.5, f"{s}초", size=9.5, color=P["dim"])
    for i, (name, build, stop) in enumerate(LANES):
        y = top - 8.4 * (i + 1) + 2.0
        d.text(X0 - 2.0, y + 2.3, name, size=10.5, ha="right")
        # 위: 인덱스를 만드는 동안. 아래: 주문이 들어간 때
        ax.add_patch(Rectangle((x(0), y + 2.9), build * SX, 2.0, facecolor=P["green"], edgecolor=P["edge"], lw=1.0, zorder=3))
        for a, b in ([(START, END)] if stop is None else [(START, stop[0]), (stop[1], END)]):
            ax.add_patch(Rectangle((x(a), y), (b - a) * SX, 2.0, facecolor=P["blue"], edgecolor=P["edge"], lw=1.0, zorder=3))
        if stop:
            ax.add_patch(Rectangle((x(stop[0]), y), (stop[1] - stop[0]) * SX, 2.0, facecolor=P["bg"], edgecolor=P["orange"], lw=1.6, zorder=4))
            d.text(x(sum(stop) / 2), y + 0.9, f"{stop[1] - stop[0]:.1f}초 동안 멈췄다", size=9, color=P["text"])
    lx, ly = X0, top + 3.4
    ax.add_patch(Rectangle((lx, ly - 0.8), 2.6, 1.6, facecolor=P["green"], edgecolor=P["edge"], lw=1.0))
    d.text(lx + 3.6, ly - 0.1, "인덱스를 만드는 동안", size=10, ha="left")
    ax.add_patch(Rectangle((lx + 24, ly - 0.8), 2.6, 1.6, facecolor=P["blue"], edgecolor=P["edge"], lw=1.0))
    d.text(lx + 27.6, ly - 0.1, "주문이 들어간 때", size=10, ha="left")


diagram("37-build-while-ordering", draw, w=10, h=4.2, xmax=100, ymax=42)
