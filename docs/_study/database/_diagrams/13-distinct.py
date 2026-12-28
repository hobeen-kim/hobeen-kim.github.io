"""13장 3절: 주문 13행이 DISTINCT에 적은 컬럼에 따라 5행이나 8행으로 줄어드는 모습 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

ORDERS = [("1041", ["done", "done"]),
          ("1042", ["done", "done", "done", "paid"]),
          ("1043", ["done", "done", "done"]),
          ("1044", ["canceled", "done", "shipping"]),
          ("1046", ["done"])]
W, H, STEP = 8.4, 3.2, 4.1
X_ROWS, X_ONE, X_PAIR = 8, 49, 70


def chip(d, x, y, s, fc):
    d.ax.add_patch(Rectangle((x, y), W, H, facecolor=fc, edgecolor=d.P["edge"], lw=1.0, zorder=2))
    d.text(x + W / 2, y + H / 2 - 0.1, s, size=9.5)


def draw(d):
    P = d.P
    top = 25.2
    for x, s in ((X_ROWS, "회원마다 모은 orders의 행"), (X_ONE, "DISTINCT member_id"), (X_PAIR, "DISTINCT member_id, status")):
        d.text(x, top + 1.4, s, size=10.5, ha="left")
    total = [0, 0, 0]
    y = top - 1.2 - H
    for no, states in ORDERS:
        d.text(X_ROWS - 1.4, y + H / 2 - 0.1, no, size=10, ha="right")
        for i, s in enumerate(states):
            chip(d, X_ROWS + i * (W + 0.7), y, s, P["blue"])
        chip(d, X_ONE, y, no, P["blue"])
        pairs = list(dict.fromkeys(states))
        for i, s in enumerate(pairs):
            chip(d, X_PAIR + i * (W + 0.7), y, s, P["blue"])
        for i, n in enumerate((len(states), 1, len(pairs))):
            total[i] += n
        y -= STEP
    line = y + STEP - 1.0
    for x, x2, n in ((X_ROWS, X_ROWS + 4 * (W + 0.7) - 0.7, total[0]), (X_ONE, X_ONE + W, total[1]), (X_PAIR, X_PAIR + 3 * (W + 0.7) - 0.7, total[2])):
        d.ax.plot([x, x2], [line, line], color=P["edge"], lw=1.0, zorder=1)
        d.text(x, line - 2.0, f"{n}행", size=10.5, color=P["accent"], ha="left")


diagram("13-distinct", draw, w=10, h=2.8, xmax=100, ymax=28)
