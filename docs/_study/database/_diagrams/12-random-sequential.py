"""12장: 순차 I/O와 랜덤 I/O."""
from _common import diagram

N = 12
W = 7.0
GAP = 1.2
X0 = 22
CIRCLED = "①②③④⑤⑥"


def cx(i):
    return X0 + (i - 1) * (W + GAP) + W / 2


def strip(d, y, picked, fc_pick, order=None):
    P = d.P
    for i in range(1, N + 1):
        x = X0 + (i - 1) * (W + GAP)
        on = i in picked
        d.box(x, y, W, 7, fc_pick if on else P["chip"],
              ec=P["accent"] if on else P["edge"], lw=1.8 if on else 0.9)
        d.text(x + W / 2, y + 3.2, str(i), size=9.5, weight="bold" if on else "normal",
               color=P["text"] if on else P["dim"])
        if order and i in order:
            d.text(x + 1.5, y + 5.6, CIRCLED[order.index(i)], size=8.5,
                   color=P["orange"], weight="bold")


def draw(d):
    P = d.P
    # 순차
    d.text(10, 36.5, "순차 I/O", size=12, weight="bold")
    d.text(10, 32.8, "붙어 있는 페이지를", size=8.8, color=P["dim"])
    d.text(10, 30.2, "차례로 읽는다", size=8.8, color=P["dim"])
    strip(d, 31, {4, 5, 6, 7, 8, 9}, P["green"])
    d.arrow(cx(4) - 2, 40.6, cx(9) + 2, 40.6, color=P["accent"], lw=2.2)
    d.text((cx(4) + cx(9)) / 2, 43.8, "한 번 자리 잡고 이어서 읽는다", size=9.5,
           color=P["accent"], weight="bold")

    # 랜덤
    d.text(10, 14.5, "랜덤 I/O", size=12, weight="bold")
    d.text(10, 10.8, "흩어진 페이지를", size=8.8, color=P["dim"])
    d.text(10, 8.2, "하나씩 찾아 읽는다", size=8.8, color=P["dim"])
    order = [10, 2, 7, 12, 4]
    strip(d, 9, set(order), P["brown"], order=order)
    for k, (a, b) in enumerate(zip(order, order[1:])):
        dx = abs(cx(b) - cx(a))
        mag = min(0.5, 9.0 / dx)
        if k % 2 == 0:      # 아래로 휘는 화살표
            rad = mag if b > a else -mag
            d.arrow(cx(a), 8.5, cx(b), 8.5, color=P["orange"], lw=1.5, rad=rad)
        else:               # 위로 휘는 화살표
            rad = -mag if b > a else mag
            d.arrow(cx(a), 16.5, cx(b), 16.5, color=P["orange"], lw=1.5, rad=rad)
    d.text(70, 25.2, "읽을 때마다 자리를 옮긴다 (HDD: 헤드 이동 + 회전 대기)", size=9.5,
           color=P["orange"], weight="bold")


diagram("12-random-sequential", draw, w=12, h=4.8, xmax=120, ymax=48)
