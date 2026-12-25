"""32장 3절: 잎 백 장 가운데 둘이 병들었을 때, 95 %를 찾고 5 %를 헛짚는 모델이 울리는 알림."""
from matplotlib.patches import Ellipse

from _common import diagram, plt

SICK = {(2, 6), (7, 3)}                                        # 병든 잎 둘. 둘 다 알림이 울린다
FALSE = {(0, 2), (4, 8), (5, 1), (8, 7), (9, 4)}               # 헛알림 다섯(건강한 98장의 5 %)
STEP = 4.35


def draw(d):
    P, ax = d.P, d.ax

    def cell(x, y, kind, s=STEP * 0.86):
        fc = {"sick": "accent", "false": "orange", "ok": "green"}[kind]
        ax.add_patch(plt.Rectangle((x, y), s, s, facecolor=P[fc], edgecolor=P["edge"], lw=0.9, zorder=3))
        ink = P["bg"] if kind != "ok" else P["edge"]
        ax.add_patch(Ellipse((x + s / 2, y + s / 2), s * 0.72, s * 0.36, angle=35, facecolor="none", edgecolor=ink, lw=1.1, zorder=4))
        if kind == "sick":                                     # 병든 잎에만 반점을 찍는다
            for dx, dy in ((-0.13, -0.05), (0.03, 0.05), (0.15, 0.06)):
                ax.add_patch(Ellipse((x + s * (0.5 + dx), y + s * (0.5 + dy)), s * 0.11, s * 0.11, facecolor=P["bg"], edgecolor="none", zorder=5))

    x0, y0 = 5.0, 2.6
    for r in range(10):
        for c in range(10):
            kind = "sick" if (r, c) in SICK else "false" if (r, c) in FALSE else "ok"
            cell(x0 + c * STEP, y0 + (9 - r) * STEP, kind)

    x = 57.0
    for y, kind, name in ((33.5, "sick", "병든 잎에 울린 알림  2"), (22.5, "false", "건강한 잎에 울린 알림  5"), (11.5, "ok", "알림이 없는 건강한 잎  93")):
        cell(x, y - 2.5, kind, s=5.0)
        d.text(x + 7.6, y, name, size=13.5, ha="left")


diagram("32-hundred-leaves", draw, w=9.6, h=4.7, xmax=100, ymax=4.7 / 9.6 * 100)
