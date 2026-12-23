"""CH8 1절, 2절 필요한 키의 수: 다섯 사람이 짝마다 키를 둘 때와 키 배포 센터를 둘 때 (light/dark PNG)."""
from itertools import combinations
from math import cos, pi, sin

from matplotlib.patches import Circle

from _common import diagram

W, YMAX = 10, 41
N, R = 5, 13.5
CY = 23.5


def draw(d):
    P, ax = d.P, d.ax

    def people(cx):
        return [(cx + R * sin(2 * pi * i / N), CY + R * cos(2 * pi * i / N)) for i in range(N)]

    def person(x, y, i):
        ax.add_patch(Circle((x, y), 3.1, facecolor=P["gray"], edgecolor=P["edge"], lw=1.4, zorder=5))
        d.text(x, y, str(i + 1), size=12.5)

    def key(a, b):
        ax.plot([a[0], b[0]], [a[1], b[1]], color=P["accent"], lw=1.8, zorder=0.5)

    left, right = people(25), people(75)
    pairs = list(combinations(left, 2))
    assert len(pairs) == N * (N - 1) // 2 == 10
    for a, b in pairs:
        key(a, b)
    for spot in right:
        key(spot, (75, CY))
    d.box(68.5, CY - 3.2, 13, 6.4, P["purple"])
    d.text(75, CY, "키 배포 센터", size=11)
    for spots in (left, right):
        for i, (x, y) in enumerate(spots):
            person(x, y, i)
    d.text(25, 4, "짝마다 키를 두면 10개", size=12)
    d.text(75, 4, "센터와만 키를 두면 5개", size=12)


diagram("08-key-count", draw, w=W, h=W * YMAX / 100, ymax=YMAX)
