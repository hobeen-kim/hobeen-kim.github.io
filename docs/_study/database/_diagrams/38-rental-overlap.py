"""38장 5절: 대여 열두 건을 시작한 순서로 세우고 3월 10일부터 사흘에 걸친 것을 찾는다. 시각은 실습 데이터의 실제 행이다."""
from datetime import datetime

from matplotlib.patches import Rectangle

from _common import diagram

ROWS = [("03-04 13:49", "03-07 17:26"), ("03-05 09:25", "03-06 12:32"), ("03-06 10:22", "03-07 14:02"),
        ("03-07 12:43", "03-08 13:32"), ("03-07 14:27", "03-10 17:12"), ("03-08 16:04", "03-09 17:02"),
        ("03-08 16:48", "03-11 21:42"), ("03-10 10:33", "03-11 14:18"), ("03-11 14:38", "03-14 17:28"),
        ("03-12 16:15", "03-13 17:18"), ("03-13 09:47", "03-14 13:04"), ("03-14 10:44", "03-15 14:34")]
NODES = [(0, 4, "3/4 ~ 3/8"), (4, 10, "3/7 ~ 3/14"), (10, 12, "3/13 ~ 3/15")]   # (첫 줄, 끝 줄, 묶음의 기간)
X0, DAY = 20.0, 5.0      # 3월 4일 0시의 자리와 하루의 폭
TOP, STEP, BAR = 33.6, 2.6, 1.7


def at(s):
    t = datetime.strptime("2026-" + s, "%Y-%m-%d %H:%M") if isinstance(s, str) else s
    return X0 + (t - datetime(2026, 3, 4)).total_seconds() / 86400 * DAY


def draw(d):
    P, ax = d.P, d.ax
    lo, hi = at(datetime(2026, 3, 10)), at(datetime(2026, 3, 13))
    bottom = TOP - STEP * len(ROWS)
    ax.add_patch(Rectangle((lo, bottom - 0.4), hi - lo, TOP - bottom + 1.0, facecolor=P["accent"], alpha=0.14, zorder=0))
    d.text((lo + hi) / 2, TOP + 4.6, "찾는 기간", size=10.5)
    for day in range(4, 17, 2):
        x = at(datetime(2026, 3, day))
        ax.plot([x, x], [bottom - 0.4, TOP + 0.6], color=P["edge"], lw=0.7, ls=(0, (2, 4)), zorder=0)
        d.text(x, TOP + 2.2, f"3/{day}", size=9.5, color=P["dim"])
    for i, (a, b) in enumerate(ROWS):
        y = TOP - STEP * (i + 1) + (STEP - BAR) / 2
        hit = at(a) < hi and at(b) > lo
        ax.add_patch(Rectangle((at(a), y), at(b) - at(a), BAR, facecolor=P["accent"] if hit else P["blue"],
                               edgecolor=P["edge"], lw=0.8, zorder=3))
    d.text(8.5, TOP + 2.2, "GiST의 묶음", size=10.5)
    for a, b, label in NODES:
        y1, y2 = TOP - STEP * b + 0.35, TOP - STEP * a - 0.35
        hot = a == 4
        d.box(1.5, y1, 14, y2 - y1, P["green"] if hot else P["bg"], ec=P["accent"] if hot else None, lw=2.4 if hot else 1.0)
        d.text(8.5, (y1 + y2) / 2, label, size=10, color=None if hot else P["dim"])
    x = 83.0
    y1, y2 = TOP - STEP * 10 + 0.4, TOP - 0.4
    ax.plot([x - 1, x, x, x - 1], [y2, y2, y1, y1], color=P["edge"], lw=1.6)
    d.text(x + 1.4, (y1 + y2) / 2, "B+Tree가\n지나는 곳", size=10.5, ha="left")


diagram("38-rental-overlap", draw, w=9.8, h=4.05, xmax=98, ymax=40.5)
