"""28장 5절: 본문의 프로그램이 그린 언덕 밭(150 m x 100 m)의 길. 오메가와 세 번 꺾기."""
import math

from _common import diagram, plt

LONG, WIDE, W, R = 150, 100, 2.4, 4
Q = math.pi / 2


def arc(cx, cy, start, end, n=24):
    return [(cx + R * math.cos(start + (end - start) * i / n), cy + R * math.sin(start + (end - start) * i / n)) for i in range(n + 1)]


def omega(d):
    a = math.acos((2 * R + d) / (4 * R))
    h = math.sqrt(4 * R * R - (R + d / 2) ** 2)
    return arc(0, -R, Q, Q - a) + arc(h, d / 2, -Q - a, Q + a) + arc(0, d + R, a - Q, -Q), h + R


def fishtail(d):
    return arc(0, R, -Q, 0) + arc(0, d - R, 0, Q), R


def plan(turn):
    rings = math.ceil((turn(W)[1] + W / 2) / W)
    edge = rings * W
    rows = math.ceil((WIDE - 2 * edge) / W)
    gap = (WIDE - 2 * edge - W) / (rows - 1)
    shape = turn(gap)[0]
    lanes, turns = [], []
    for i in range(rows):
        y, right = edge + W / 2 + i * gap, i % 2 == 0
        lanes.append([(edge, y), (LONG - edge, y)])
        if i < rows - 1:
            turns.append([(LONG - edge + x if right else edge - x, y + dy) for x, dy in shape])
    loops = [[(e, e), (LONG - e, e), (LONG - e, WIDE - e), (e, WIDE - e), (e, e)] for e in (W / 2 + W * k for k in range(rings))]
    return rings, rows, edge, lanes, turns, loops


def draw(d):
    P, ax = d.P, d.ax
    k = 0.313
    for x0, turn, name in ((1.5, omega, "오메가"), (51.5, fishtail, "세 번 꺾기")):
        rings, rows, edge, lanes, turns, loops = plan(turn)
        y0 = 1.2

        def put(points):
            return zip(*((x0 + x * k, y0 + y * k) for x, y in points))

        ax.add_patch(plt.Rectangle((x0, y0), LONG * k, WIDE * k, facecolor=P["green"], edgecolor=P["edge"], lw=1.6, zorder=1))
        for line in loops:
            ax.plot(*put(line), color=P["violet"], lw=0.9, zorder=2)
        for line in lanes:
            ax.plot(*put(line), color=P["accent"], lw=1.1, zorder=3)
        for line in turns:
            ax.plot(*put(line), color=P["orange"], lw=1.1, zorder=4)
        d.text(x0 + LONG * k / 2, y0 + WIDE * k + 2.2, f"{name}: 머리땅 {rings}바퀴, 안쪽 {rows}줄", size=12.5, weight="bold")


diagram("28-program-path", draw, w=13, h=4.65, xmax=100, ymax=35.8)
