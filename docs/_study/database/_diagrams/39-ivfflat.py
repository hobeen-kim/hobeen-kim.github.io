"""39장 4절: IVFFlat은 벡터를 목록으로 나누고 가까운 목록 몇 개만 뒤진다. 경계 너머의 이웃은 놓친다. 점은 예시다."""
import numpy as np

from _common import diagram

W, H = 88.0, 40.0
rng = np.random.default_rng(7)
PTS = np.column_stack([rng.uniform(1.5, W - 1.5, 150), rng.uniform(1.5, H - 1.5, 150)])
CENTERS = PTS[rng.choice(len(PTS), 9, replace=False)]
for _ in range(30):                                       # 가운데 점을 정하는 k-평균
    own = np.argmin(((PTS[:, None] - CENTERS[None]) ** 2).sum(2), axis=1)
    CENTERS = np.array([PTS[own == c].mean(0) for c in range(9)])
ASK = np.array((47.0, 24.0))
PROBE = np.argsort(((CENTERS - ASK) ** 2).sum(1))[:2]     # 뒤지는 목록 둘
TOP = np.argsort(((PTS - ASK) ** 2).sum(1))[:8]           # 진짜로 가까운 여덟


def draw(d):
    P, ax = d.P, d.ax
    x0, y0 = 1.0, 1.0
    gx, gy = np.meshgrid(np.linspace(0, W, 441), np.linspace(0, H, 201))
    cell = np.argmin((gx[..., None] - CENTERS[:, 0]) ** 2 + (gy[..., None] - CENTERS[:, 1]) ** 2, axis=2)
    probed = np.isin(cell, PROBE).astype(float)
    ax.contourf(gx + x0, gy + y0, probed, levels=[0.5, 1.5], colors=[P["green"]], zorder=1)
    for c in range(9):
        ax.contour(gx + x0, gy + y0, (cell == c).astype(float), levels=[0.5], colors=[P["edge"]], linewidths=0.9, zorder=2)
    ax.plot([x0, x0 + W, x0 + W, x0, x0], [y0, y0, y0 + H, y0 + H, y0], color=P["edge"], lw=1.2, zorder=3)
    found = missed = 0
    for i, (x, y) in enumerate(PTS):
        if i in TOP and own[i] in PROBE:
            color, size, found = P["accent"], 9, found + 1
        elif i in TOP:
            color, size, missed = P["orange"], 9, missed + 1
        else:
            color, size = P["edge"], 5
        ax.plot([x0 + x], [y0 + y], "o", ms=size, color=color, zorder=4)
    ax.plot(x0 + CENTERS[:, 0], y0 + CENTERS[:, 1], "+", ms=13, mew=2.0, color=P["text"], zorder=5)
    ax.plot([x0 + ASK[0]], [y0 + ASK[1]], "*", ms=18, color=P["orange"], zorder=6)
    lx = 91.5
    for y, mark, ms, color, label in ((33, "*", 14, P["orange"], "찾는 글"), (28, "+", 12, P["text"], "목록의 가운데"),
                                      (23, "o", 9, P["accent"], f"찾은 이웃 {found}"), (18, "o", 9, P["orange"], f"놓친 이웃 {missed}")):
        ax.plot([lx], [y], mark, ms=ms, mew=2.0 if mark == "+" else 1.0, color=color)
        d.text(lx + 2.2, y, label, size=10.5, ha="left")
    d.text(lx - 0.6, 3.0, "예시 자료", size=9, color=P["dim"], ha="left")


diagram("39-ivfflat", draw, w=10.8, h=4.2, xmax=108, ymax=42)
