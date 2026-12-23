"""CH42 1절 망의 모양 여섯: 버스, 링, 스타, 트리, 메시, 하이브리드 (light/dark PNG)."""
from itertools import combinations
from math import cos, pi, sin

from matplotlib.patches import Circle

from _common import diagram

W, YMAX = 10, 63
NODE = 1.9


def draw(d):
    P, ax = d.P, d.ax

    def pc(x, y):
        ax.add_patch(Circle((x, y), NODE, facecolor=P["gray"], edgecolor=P["edge"], lw=1.4, zorder=5))

    def hub(x, y, label="스위치"):
        d.box(x - 4.2, y - 1.9, 8.4, 3.8, P["blue"])
        ax.patches[-1].set_zorder(4)
        d.text(x, y, label, size=9.5)

    def wire(a, b, lw=1.8):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=P["accent"], lw=lw, zorder=2)

    def ring(cx, cy, r, n, turn=0.0):
        return [(cx + r * sin(2 * pi * i / n + turn), cy + r * cos(2 * pi * i / n + turn)) for i in range(n)]

    def panel(col, row, title):
        x, y = 1 + col * 33.2, 1 + row * 31.2
        d.box(x, y, 31.6, 29.6, P["chip"])
        d.text(x + 15.8, y + 26.4, title, size=12, weight="bold")
        return x + 15.8, y + 12.2

    # 버스형
    cx, cy = panel(0, 1, "버스형")
    wire((cx - 13, cy), (cx + 13, cy), lw=4)
    for i, dx in enumerate((-9.6, -3.2, 3.2, 9.6)):
        y = cy + (6.4 if i % 2 == 0 else -6.4)
        wire((cx + dx, cy), (cx + dx, y))
        pc(cx + dx, y)

    # 링형
    cx, cy = panel(1, 1, "링형")
    spots = ring(cx, cy - 0.4, 8.6, 5)
    for a, b in zip(spots, spots[1:] + spots[:1]):
        wire(a, b)
    for s in spots:
        pc(*s)

    # 스타형
    cx, cy = panel(2, 1, "스타형")
    for s in ring(cx, cy - 0.4, 9.2, 5):
        wire(s, (cx, cy - 0.4))
        pc(*s)
    hub(cx, cy - 0.4)

    # 트리형
    cx, cy = panel(0, 0, "트리형")
    top = (cx, cy + 7.6)
    for sx in (-8, 8):
        mid = (cx + sx, cy + 0.4)
        wire(top, mid)
        for lx in (-4, 4):
            leaf = (mid[0] + lx, cy - 7.4)
            wire(mid, leaf)
            pc(*leaf)
        hub(*mid)
    hub(*top)

    # 메시형
    cx, cy = panel(1, 0, "메시형")
    spots = ring(cx, cy, 9.6, 4, turn=pi / 4)
    pairs = list(combinations(spots, 2))
    assert len(pairs) == 6
    for a, b in pairs:
        wire(a, b)
    for s in spots:
        pc(*s)

    # 하이브리드형: 스위치 셋을 고리로 잇고 저마다 스타로 단말을 붙인다
    cx, cy = panel(2, 0, "하이브리드형")
    tops = [(cx, cy + 7), (cx - 8.4, cy - 2.2), (cx + 8.4, cy - 2.2)]
    for a, b in combinations(tops, 2):
        wire(a, b)
    for (x, y), leaves in zip(tops, [[(-9.2, 1.6), (9.2, 1.6)], [(-3.6, -6), (3.2, -6)], [(-3.2, -6), (3.6, -6)]]):
        for lx, ly in leaves:
            wire((x, y), (x + lx, y + ly))
            pc(x + lx, y + ly)
        hub(x, y)


diagram("42-topology", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
