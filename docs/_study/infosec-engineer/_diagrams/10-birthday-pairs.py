"""CH10 3절 생일 역설: 여섯 사람 가운데 나를 정해 두고 견줄 때와 아무나 견줄 때 (light/dark PNG)."""
from itertools import combinations
from math import cos, pi, sin

from matplotlib.patches import Circle

from _common import diagram

W, YMAX = 10, 41
N, R = 6, 13.5
CY = 23.5


def draw(d):
    P, ax = d.P, d.ax

    def people(cx):
        return [(cx + R * sin(2 * pi * i / N), CY + R * cos(2 * pi * i / N)) for i in range(N)]

    def line(a, b):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=P["accent"], lw=1.8, zorder=0.5)

    left, right = people(25), people(75)
    mine, pairs = [(left[0], p) for p in left[1:]], list(combinations(right, 2))
    assert len(mine) == 5 and len(pairs) == N * (N - 1) // 2 == 15
    for a, b in mine + pairs:
        line(a, b)
    for spots, me in ((left, True), (right, False)):
        for i, (x, y) in enumerate(spots):
            hot = me and i == 0
            ax.add_patch(Circle((x, y), 3.1, facecolor=P["green" if hot else "gray"],
                                edgecolor=P["accent" if hot else "edge"], lw=2.4 if hot else 1.4, zorder=5))
            d.text(x, y, "나" if hot else "", size=12.5)
    d.text(25, 4, "나와 같은 사람 찾기: 5번 견준다", size=12)
    d.text(75, 4, "아무 두 사람 찾기: 15번 견준다", size=12)


diagram("10-birthday-pairs", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
