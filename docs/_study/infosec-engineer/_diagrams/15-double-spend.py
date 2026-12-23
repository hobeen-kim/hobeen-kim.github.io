"""CH15 5절 이중 지불: 숨겨 이은 사슬이 더 길어지면 공개된 사슬이 버려진다 (light/dark PNG)."""
from _common import diagram

W, YMAX = 11.2, 34.5
BW, BH, GAP = 15.4, 8, 5
X0 = 1.5


def draw(d):
    P = d.P

    def x_of(i):
        return X0 + i * (BW + GAP)

    def block(i, y, s, color, ec=None, lw=1.3):
        d.box(x_of(i), y, BW, BH, P[color], ec=ec, lw=lw)
        d.text(x_of(i) + BW / 2, y + BH / 2, s, size=10.5)

    def link(i, y, color=None, ls="-"):
        d.arrow(x_of(i) + BW + 0.3, y + BH / 2, x_of(i + 1) - 0.3, y + BH / 2, color=color or P["edge"], ls=ls)

    top, bot = 21.5, 4.5
    mid = (top + bot) / 2
    block(0, mid, "블록 500", "blue")
    corner = x_of(0) + BW + GAP / 2
    d.path([(x_of(0) + BW + 0.3, mid + BH / 2), (corner, mid + BH / 2), (corner, top + BH / 2), (x_of(1) - 0.2, top + BH / 2)],
           color=P["edge"])
    d.path([(x_of(0) + BW + 0.3, mid + BH / 2), (corner, mid + BH / 2), (corner, bot + BH / 2), (x_of(1) - 0.2, bot + BH / 2)],
           color=P["orange"])
    for i, s in enumerate(("블록 501\n상추값을 보냄", "블록 502", "블록 503"), 1):
        block(i, top, s, "blue")
    for i, s in enumerate(("블록 501\n같은 돈을 자기에게", "블록 502", "블록 503", "블록 504"), 1):
        block(i, bot, s, "brown", ec=P["orange"], lw=1.6)
    for i in (1, 2):
        link(i, top)
    for i in (1, 2, 3):
        link(i, bot, color=P["orange"])
    d.text(x_of(1), top + BH + 2.3, "모두가 보고 있던 사슬", size=11, ha="left")
    d.text(x_of(1), bot - 2.4, "공격자가 숨겨 두고 이은 사슬: 한꺼번에 내놓으면 더 길다", size=11, ha="left", color=P["orange"])
    d.text(x_of(4) + BW / 2, top + BH / 2, "짧아서 버려진다", size=11, color=P["dim"])


diagram("15-double-spend", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
