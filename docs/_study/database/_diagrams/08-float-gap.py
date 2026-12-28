"""8장 3절: FLOAT가 담을 수 있는 수는 1억 2천만 근처에서 8씩 떨어져 있어, 넣은 값이 가까운 눈금으로 옮겨지는 모습 (light/dark PNG)."""
from _common import diagram

BASE = 123456776          # 왼쪽 끝 눈금
STEP, UNIT = 8, 3.3      # 눈금 사이의 차이, 1의 폭
X0 = 10.4


def at(value):
    return X0 + (value - BASE) * UNIT


def draw(d):
    P, ax = d.P, d.ax
    y = 7.0
    ax.plot([2, 98], [y, y], color=P["edge"], lw=1.4, zorder=1)
    for v in range(BASE, BASE + STEP * 3 + 1, STEP):
        x = at(v)
        ax.plot([x, x], [y - 1.5, y + 1.5], color=P["accent"], lw=2.4, zorder=3)
        d.text(x, y - 3.6, f"{v:,}", size=10)
    # 사이의 정수는 FLOAT에 자리가 없다
    for v in range(BASE - 2, BASE + STEP * 3 + 3):
        ax.plot([at(v)] * 2, [y - 0.45, y + 0.45], color=P["edge"], lw=0.9, zorder=2)

    put, got = 123456789, 123456792
    ax.plot([at(put)], [y], marker="o", ms=8, color=P["orange"], zorder=5)
    d.text(at(put) - 1.4, y + 6.2, f"넣은 값\n{put:,}", size=10, color=P["orange"], ha="right")
    d.path([(at(put), y + 1.2), (at(put), y + 6.2), (at(got), y + 6.2), (at(got), y + 1.8)], color=P["orange"], lw=1.6)
    d.text(at(got) + 1.6, y + 6.2, "저장된 값", size=10, color=P["accent"], ha="left")


diagram("08-float-gap", draw, w=10, h=1.7, xmax=100, ymax=17)
