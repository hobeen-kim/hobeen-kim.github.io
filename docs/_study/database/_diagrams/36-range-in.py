"""36장 3절: 회원 번호를 범위로 물으면 다섯 회원의 항목을 모두 읽고, 하나씩 짚으면 12월 자리만 읽는다 (light/dark PNG).

칸의 폭은 회원마다의 주문 수(1,923, 721, 588, 501, 423)에 맞췄다. 12월 자리는 2.6%뿐이라 보이도록 넓혀 그렸다.
청록으로 칠한 곳이 읽은 자리다.
"""
from matplotlib.patches import Rectangle

from _common import diagram

COUNT = [1923, 721, 588, 501, 423]
DEC = [48, 24, 8, 16, 12]
X0, WIDTH, GAP, H = 1, 80, 0.7, 5.0


def blocks():
    unit = (WIDTH - GAP * 4) / sum(COUNT)
    x, out = X0, []
    for n, dec in zip(COUNT, DEC):
        w = n * unit
        out.append((x, w, max(1.1, dec * unit * 1.6)))
        x += w + GAP
    return out


def draw(d):
    P = d.P
    for y, cond, all_read, n in ((19.2, "member_id <= 5", True, "4,156"), (4.4, "member_id IN (1, 2, 3, 4, 5)", False, "108")):
        d.text(X0, y + H + (2.2 if all_read else 4.6), cond, size=11, ha="left")
        for i, (x, w, dec) in enumerate(blocks()):
            d.ax.add_patch(Rectangle((x, y), w, H, facecolor=P["green"], edgecolor="none", zorder=2))
            if all_read:
                d.ax.add_patch(Rectangle((x, y), w, H, facecolor=P["accent"], alpha=0.42, edgecolor="none", zorder=3))
            d.ax.add_patch(Rectangle((x + w - dec, y), dec, H, facecolor=P["accent"], edgecolor="none", zorder=4))
            d.ax.add_patch(Rectangle((x, y), w, H, facecolor="none", edgecolor=P["edge"], lw=1.1, zorder=5))
            d.text(x + (w - dec) / 2, y + H / 2 - 0.1, f"{i + 1}번 회원", size=10)
            if not all_read:
                d.arrow(x + w - dec / 2, y + H + 3.4, x + w - dec / 2, y + H + 0.2, lw=1.8)
        if all_read:
            first, last = blocks()[0], blocks()[-1]
            d.arrow(first[0], y - 1.7, last[0] + last[1], y - 1.7, lw=1.8)
        d.text(X0 + WIDTH + 2.0, y + H / 2 - 0.1, f"읽은 항목 {n}", size=10.5, ha="left")
    x, w, dec = blocks()[0]
    d.text(x + w - dec / 2, 1.9, "12월", size=9.5, color=P["dim"])


diagram("36-range-in", draw, w=10, h=2.9, xmax=100, ymax=29)
