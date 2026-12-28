"""48장 3절: READ COMMITTED는 SELECT마다 스냅샷을 새로 찍고, REPEATABLE READ는 첫 SELECT에서 한 번 찍는다 (light/dark PNG)."""
from matplotlib.patches import Rectangle

from _common import diagram

X0, X1, CUT = 23.0, 98.0, 47.0
TIMES = [34.0, 62.0, 86.0]
W, H = 15.0, 6.6


def photo(d, cx, y, title, value, real=True):
    P = d.P
    d.ax.add_patch(Rectangle((cx - W / 2, y), W, H, facecolor=P["chip"] if real else P["bg"],
                             edgecolor=P["accent"] if real else P["edge"], lw=2.2 if real else 1.2,
                             ls="-" if real else (0, (4, 3)), zorder=3))
    d.text(cx, y + H * 0.70, title, size=9.5, color=P["dim"])
    d.text(cx, y + H * 0.30, value, size=11.5)


def draw(d):
    P = d.P
    yb, y1, y2 = 26.5, 14.0, 2.0
    for x0, x1, fc, label in ((X0, CUT, "blue", "1,200원"), (CUT, X1, "green", "1,300원")):
        d.ax.add_patch(Rectangle((x0, yb), x1 - x0, 4.2, facecolor=P[fc], edgecolor=P["edge"], lw=1.0, zorder=3))
        d.text((x0 + x1) / 2, yb + 2.1, label, size=11)
    d.text(X0 - 1.6, yb + 2.1, "커밋된 값", size=10.5, ha="right")
    d.ax.plot([CUT, CUT], [1.0, 32.2], color=P["edge"], lw=1.1, ls=(0, (4, 3)), zorder=1)
    d.text(CUT, 33.4, "세션 B가 고치고 커밋", size=10, color=P["dim"])
    for i, cx in enumerate(TIMES):
        d.text(cx, 23.4, f"SELECT {i + 1}", size=10, color=P["dim"])
        photo(d, cx, y1, f"스냅샷 {i + 1}", "1,200원" if i == 0 else "1,300원")
    d.text(X0 - 1.6, y1 + H / 2, "READ COMMITTED", size=10.5, ha="right")
    photo(d, TIMES[0], y2, "스냅샷 1", "1,200원")
    for i in (1, 2):
        photo(d, TIMES[i], y2, "스냅샷 1을 본다", "1,200원", real=False)
        d.arrow(TIMES[i] - W / 2 - 0.3, y2 + H / 2, TIMES[i - 1] + W / 2 + 0.3, y2 + H / 2, lw=1.8)
    d.text(X0 - 1.6, y2 + H / 2, "REPEATABLE READ", size=10.5, ha="right")


diagram("48-snapshot-time", draw, w=10, h=3.5, xmax=100, ymax=35)
