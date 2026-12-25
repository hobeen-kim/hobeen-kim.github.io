"""15장 3절: 비탈과 바퀴 골에서 지붕 위 안테나가 옆으로 밀리는 모습. 잘 보이도록 기울기를 두 배로 그렸다."""
import math

from matplotlib.patches import Ellipse, Polygon

from _common import diagram, plt

S = 11.6                             # 1 m가 차지하는 칸(가로와 세로가 같다)
HIGH, TRACK = 2.5, 1.5               # 안테나의 높이, 두 바퀴 사이 [m]
BASE = 10.5                          # 땅의 높이


def draw(d):
    P, ax = d.P, d.ax

    def tractor(cx, cy, tilt):
        """(cx, cy)는 두 바퀴가 닿은 자리의 한가운데. 시계 방향으로 tilt만큼 기운다."""
        c, s = math.cos(tilt), math.sin(tilt)

        def put(x, y):
            return cx + S * (x * c + y * s), cy + S * (-x * s + y * c)

        def shape(points, color, z, lw=1.4):
            ax.add_patch(Polygon([put(*p) for p in points], closed=True, facecolor=P[color], edgecolor=P["text"], lw=lw, zorder=z))

        def rect(x0, y0, x1, y1, color, z):
            shape([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], color, z)

        rect(-0.42, 0.55, 0.42, 1.35, "brown", 4)
        shape([(-0.62, 1.2), (0.62, 1.2), (0.70, 2.3), (-0.70, 2.3)], "blue", 5)
        rect(-0.82, 2.3, 0.82, 2.42, "brown", 6)
        for side in (-1, 1):
            rect(side * TRACK / 2 - 0.2, 0, side * TRACK / 2 + 0.2, 1.4, "gray", 7)
        x, y = put(0, HIGH)
        ax.add_patch(Ellipse((x, y), 4.4, 2.6, angle=-math.degrees(tilt), facecolor=P["accent"], edgecolor=P["text"], lw=1.4, zorder=8))
        return x, y

    def shift(cx, cy, ax_x, ax_y, label):
        ax.plot([ax_x, ax_x], [cy - 5.6, ax_y - 1.4], color=P["orange"], lw=2.0, ls=(0, (4, 3)), zorder=9)
        ax.plot([cx, cx], [cy - 5.6, cy + 2.6], color=P["accent"], lw=2.0, zorder=9)
        ax.annotate("", (cx, cy - 4.8), (ax_x, cy - 4.8), zorder=10,
                    arrowprops=dict(arrowstyle="<|-|>", color=P["text"], lw=1.4, shrinkA=0, shrinkB=0, mutation_scale=9))
        d.text((cx + ax_x) / 2, cy - 7.9, label, size=12, weight="bold")
        d.text(cx - 1.3, cy - 4.2, "바퀴의 한가운데", size=10.5, color=P["accent"], ha="right")
        d.text(ax_x + 1.3, cy - 4.2, "안테나 바로 아래", size=10.5, color=P["orange"], ha="left")

    def ground(points):
        ax.add_patch(Polygon(points + [(points[-1][0], 0.6), (points[0][0], 0.6)], closed=True, facecolor=P["green"], edgecolor="none", zorder=1))
        ax.plot(*zip(*points), color=P["edge"], lw=1.6, zorder=2)

    # 왼쪽: 5퍼센트 비탈. 그림에서는 10퍼센트로 그린다
    cx, cy, slope = 26, BASE + 1.5, 0.05 * 2
    ground([(2, cy + 24 * slope), (50, cy - 24 * slope)])
    x, y = tractor(cx, cy, math.atan(slope))
    shift(cx, cy, x, y, "12.5 cm")
    d.text(cx, 48.2, "5 % 비탈", size=12.5, weight="bold")

    # 오른쪽: 바퀴 하나가 10 cm 골에 빠졌다. 그림에서는 20 cm로 그린다
    cx, drop = 80, 0.10 * 2 * S
    left, right = cx - TRACK / 2 * S, cx + TRACK / 2 * S
    top = BASE + 2.4
    ground([(56, top), (right - 4.2, top), (right - 3.2, top - drop), (right + 3.6, top - drop), (right + 4.6, top), (104, top)])
    cy = top - drop / 2
    x, y = tractor(cx, cy, math.asin(drop / (right - left)))
    shift(cx, cy, x, y, "16.7 cm")
    d.text(cx, 48.2, "바퀴 하나가 10 cm 골에", size=12.5, weight="bold")

    d.text(43.6, 41.5, "안테나", size=11, ha="center")
    d.arrow(40.4, 41.3, 32.0, 41.0, lw=1.4)
    d.text(53, 48.2, "(기울기는 두 배로 그림)", size=9.5, color=P["dim"])


diagram("15-tilt", draw, w=10.6, h=5.0, xmax=106, ymax=50)
