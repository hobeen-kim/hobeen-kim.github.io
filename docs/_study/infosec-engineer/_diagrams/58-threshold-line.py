"""CH58 2절 1분에 실패한 횟수 다섯 개에 기준 셋을 대 본 수직선 (light/dark PNG)."""
from matplotlib.patches import Ellipse

from _common import diagram

# (횟수, 주소, 공격인가)
ROWS = [(2, "192.168.30.11", False), (4, "198.51.100.91", True), (5, "192.168.30.25", False),
        (12, "192.168.20.30", False), (14, "198.51.100.23", True)]
CUTS = [3, 10, 13]
LEFT, RIGHT, MAX = 6.0, 95.0, 15.5
W, H, YMAX = 12, 3.7, 31
AXIS = 14.0


def at(n):
    return LEFT + (RIGHT - LEFT) * n / MAX


def draw(d):
    P, ax = d.P, d.ax
    ry = 1.5 * (W / 100) / (H / YMAX)
    ax.plot([LEFT, RIGHT], [AXIS, AXIS], color=P["edge"], lw=1.6, zorder=1)
    d.text(LEFT - 0.4, AXIS - 3.4, "0번", size=10, color=P["dim"])
    d.text(RIGHT + 1, AXIS - 3.4, "1분에 틀린 횟수", size=10, color=P["dim"], ha="right")
    for n, addr, attack in ROWS:
        x = at(n)
        ax.add_patch(Ellipse((x, AXIS), 3.0, 2 * ry, facecolor=P["brown" if attack else "blue"],
                             edgecolor=P["orange" if attack else "edge"], lw=2.2 if attack else 1.4, zorder=6))
        ax.text(x, AXIS - 0.1, str(n), fontsize=10.5, color=P["text"], ha="center", va="center", zorder=7)
        # 기준선 바로 옆의 점은 이름을 왼쪽 맞춤으로 밀어 선과 겹치지 않게 한다
        beside = n in (4, 14)
        y = AXIS - 4.8 if n in (4, 12) else AXIS + 4.8
        d.text(x - 1.8 if beside else x, y, f"{addr}\n{'공격' if attack else '정상'}", size=10,
               color=P["orange"] if attack else P["text"], ha="left" if beside else "center")
    for cut in CUTS:
        x = at(cut + 0.5)
        alarms = [r for r in ROWS if r[0] > cut]
        fp = sum(not r[2] for r in alarms)
        fn = sum(r[2] for r in ROWS if r[0] <= cut)
        ax.plot([x, x], [5.0, 23.6], color=P["accent"], lw=2.0, ls=(0, (4, 3)), zorder=2)
        d.text(x, 27.4, f"{cut}번 넘게", size=11.5, color=P["accent"], weight="bold")
        d.text(x, 2.6, f"오탐 {fp}, 미탐 {fn}", size=11)


diagram("58-threshold-line", draw, w=W, h=H, ymax=YMAX)
