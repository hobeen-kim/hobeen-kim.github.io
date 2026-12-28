"""45장 6절: 네 농장이 한꺼번에 보낼 때, 1초 걸리는 문자를 트랜잭션 안에서 보낸 때와 커밋한 뒤에 보낸 때. 실제로 잰 값이다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

# (행을 쥔 때, 커밋한 때, 끝난 때). MySQL 8.4에서 네 세션을 같은 시각에 맞춰 놓고 쟀다. 문자는 SLEEP(1)로 흉내 냈다
INSIDE = [(0.001, 1.004), (1.004, 2.007), (2.007, 3.009), (3.010, 4.012)]
OUTSIDE = [(0.002, 1.003), (0.003, 1.004), (0.004, 1.005), (0.005, 1.006)]
X0, X1, T = 17.0, 97.0, 4.2


def at(s):
    return X0 + (X1 - X0) * s / T


def bar(d, y, a, b, fc, h=2.4):
    d.ax.add_patch(Rectangle((at(a), y), at(b) - at(a), h, facecolor=d.P[fc], edgecolor=d.P["edge"], lw=0.8, zorder=3))


def draw(d):
    P = d.P
    names = ["첫째 농장", "둘째 농장", "셋째 농장", "넷째 농장"]
    d.text(1, 37.0, "문자를 트랜잭션 안에서 보내면", size=10.5, ha="left")
    for i, (lock, end) in enumerate(INSIDE):
        y = 31.6 - 3.4 * i
        d.text(X0 - 1.4, y + 1.1, names[i], size=9.5, ha="right")
        if i:
            bar(d, y + 0.5, 0, lock, "orange", h=1.4)
        bar(d, y, lock, end, "blue")
    d.text(at(0.5), 31.6 + 1.1, "행을 쥐고 문자", size=9)
    d.text(at(1.5), 31.6 - 10.2 - 1.7, "앞의 선물이 끝나기를 기다린다", size=9.5, color=P["orange"])

    d.text(1, 16.8, "커밋한 다음에 문자를 보내면", size=10.5, ha="left")
    for i, (commit, end) in enumerate(OUTSIDE):
        y = 11.4 - 2.9 * i
        d.text(X0 - 1.4, y + 1.0, names[i], size=9.5, ha="right")
        bar(d, y, commit, end, "gray", h=2.1)
        d.ax.plot([at(commit)] * 2, [y, y + 2.1], color=P["accent"], lw=2.4, zorder=4)
    d.text(at(0.5), 11.4 + 1.0, "행을 놓고 문자", size=9)
    d.ax.text(at(1.1), 8.0, "행을 쥔 시간은 넷 다 0.01초가 안 된다", fontsize=9.5, color=P["accent"], ha="left", va="center",
              zorder=5, bbox=dict(boxstyle="square,pad=0.25", fc=P["bg"], ec="none"))

    d.ax.plot([X0, X1], [1.9 + 0.4, 1.9 + 0.4], color=P["edge"], lw=1.0, zorder=1)
    for s in range(0, 5):
        for lo, hi in ((2.3, 14.4), (20.6, 35.0)):
            d.ax.plot([at(s)] * 2, [lo, hi], color=P["edge"], lw=0.6, ls=(0, (2, 4)), zorder=0)
        d.text(at(s), 0.9, f"{s}초", size=9, color=P["dim"])


diagram("45-message-wait", draw, w=10, h=3.9, xmax=100, ymax=39)
