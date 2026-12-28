"""53장 1, 2절: A가 딸기 모종의 행을 10초 쥐고 있을 때, B가 무엇을 붙였느냐에 따라 얼마나 기다리고 무엇을 받는지 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

X0, X1, SEC = 30.0, 80.0, 5.0      # 0초와 10초의 자리, 1초의 폭. 축 한 단위는 0.1인치다
H = 3.6
ROWS = [
    ("FOR UPDATE", 10, "기다린다", "A가 남긴 재고를 읽는다", False),
    ("기다림을 3초로 줄임", 3, "기다린다", "1205", True),
    ("FOR UPDATE NOWAIT", 0, "", "3572", True),
    ("FOR UPDATE SKIP LOCKED", 0, "", "0행(없는 셈 친다)", False),
]


def draw(d):
    P = d.P
    top = 29.6
    d.text(X0 - 1.6, top + H / 2, "A의 트랜잭션", size=10.5, ha="right")
    d.ax.add_patch(Rectangle((X0, top), X1 - X0, H, facecolor=P["blue"], edgecolor=P["edge"], lw=1.2, zorder=3))
    d.text((X0 + X1) / 2, top + H / 2, "딸기 모종의 행을 쥐고 있다", size=10.5)
    d.text(X1 + 1.4, top + H / 2, "커밋", size=10.5, ha="left")
    d.ax.plot([X0, X0], [2.6, top], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)
    d.ax.plot([X1, X1], [2.6, top], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)
    y = 22.6
    for name, sec, label, end, bad in ROWS:
        d.text(X0 - 1.6, y + H / 2, name, size=10.5, ha="right")
        x = X0 + sec * SEC
        if sec:
            d.ax.add_patch(Rectangle((X0, y), sec * SEC, H, facecolor=P["brown"], edgecolor=P["edge"], lw=1.2, zorder=3))
            d.text((X0 + x) / 2, y + H / 2, label, size=10.5)
        d.ax.plot([x], [y + H / 2], marker="o", ms=9, color=P["orange"] if bad else P["accent"], zorder=6)
        d.text(x + 1.8, y + H / 2, end, size=10.5, ha="left")
        y -= 5.2
    d.arrow(X0, 2.6, X1 + 6, 2.6, color=P["edge"], lw=1.2)
    for s in (0, 3, 10):
        d.text(X0 + s * SEC, 0.9, f"{s}초", size=9.5, color=P["dim"])


diagram("53-four-waits", draw, w=10, h=3.45, xmax=100, ymax=34.5)
